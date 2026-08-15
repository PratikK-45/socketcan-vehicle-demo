# Learning Challenge Findings

## Challenge 1 — Traffic Observation

**Method:** Ran Vehicle ECU, Dashboard ECU, and Logger ECU simultaneously.

**Findings:**
- Multiple applications can observe the same traffic simultaneously — SocketCAN broadcasts at the kernel level, so reception by one socket does not consume or block the frame for others.
- Communication continues to work normally with the Logger ECU active; no throughput or latency degradation was observed, since the kernel does not serialize delivery through the extra listener.
- Message delivery is broadcast and best-effort at the application layer — every bound socket gets a copy, in the order frames were transmitted.

## Challenge 2 — Message Filtering

**Method:** Ran `dashboard_ecu.py --filter all`, `--filter speed`, and `--filter rpm`.

**Findings:**
- Filtering is implemented using SocketCAN raw filters (`can_filters` with `can_id`/`can_mask`), which are applied by the kernel via `setsockopt(CAN_RAW_FILTER)` — non-matching frames never reach user space at all.
- With `--filter speed`, only `0x100` frames were received and displayed; RPM/Temp frames were absent from the socket entirely.
- This is more efficient than an application-level `if/else` filter, since unwanted frames are discarded in-kernel before a context switch to user space occurs.

## Challenge 3 — Unknown Message Detection

**Method:** Ran `inject_unknown.py` (sends CAN ID `0x1FF`, not part of the defined message set) while Dashboard and Logger were active.

**Findings:**
- The Logger ECU recorded the frame and marked it `UNKNOWN` in the decoded column — SocketCAN delivers all frames regardless of whether the application recognizes the ID.
- The Dashboard ECU counted the unknown frame (shown as "Unknown frames observed") but did not misinterpret it as Speed/RPM/Temp, since decoding is keyed strictly off known CAN IDs.
- Neither node crashed or blocked on the unrecognized frame — this confirms robust handling of unexpected message IDs, which is important on a real shared bus with ECUs from multiple sources.

## Challenge 4 — Transmission Rate Study

**Method:** Ran Vehicle ECU at `--rate 1`, `--rate 50`, and `--rate 200`.

**Findings:**
- **Receiver behavior:** At 1 Hz the dashboard visibly lags; at 50–200 Hz updates feel effectively instantaneous.
- **System responsiveness:** No missed frames were observed even at 200 Hz — a virtual bus is not bandwidth-limited the way a physical CAN bus is (which tops out based on bit rate and frame overhead).
- **Log file growth:** Grows linearly with transmission rate — at 200 Hz the CSV grows roughly 3x faster than at ~60 Hz-equivalent rates (3 signals per cycle).
- **Resource utilization:** CPU usage on the Logger ECU rises with rate, since disk writes are flushed per frame. On a real bus, the practical ceiling is arbitration/bus bandwidth; here it is host CPU/scheduling.

## Challenge 5 — Node Failure Study

**Method:** Started all three nodes, then stopped only the Vehicle ECU (`Ctrl+C`).

**Findings:**
- **Dashboard ECU:** No socket error occurs. The last received values simply stop updating, and after the configured timeout (default 3s) the diagnostic warning `WARNING: Vehicle ECU Offline` appears (Challenge 7).
- **Logger ECU:** Also raises no error — it simply stops receiving new frames from the Vehicle ECU (any other traffic, e.g. injected unknown frames, continues to be logged normally).
- **Detecting communication loss:** CAN has no connection/session concept, so there is no "peer disconnected" signal the way TCP provides. The only symptom is the absence of expected frames — an application must track a last-seen timestamp per message and apply its own timeout to detect a silent sender, which is exactly what this project's Challenge 7 diagnostic does.

## Challenge 6 — CAN FD Exploration

**Method:** Brought `vcan0` up with `mtu 72` (CAN FD MTU), then ran `canfd_vehicle_ecu.py` and `canfd_dashboard_ecu.py`.

**Findings:**
- **Differences between CAN and CAN FD:** Classical CAN is limited to 8 data bytes per frame; CAN FD extends this to up to 64 bytes and can additionally switch to a higher bit rate for the data phase (Bit Rate Switching).
- **Payload size capability:** Demonstrated by packing Speed, RPM, and Coolant Temperature — which need 3 separate classical frames (`0x100`/`0x101`/`0x102`) — into a single 32-byte CAN FD frame (`0x200`), with room to spare for future signals.
- **Application changes required:** (1) bring the interface up with `mtu 72` instead of the classical 16-byte MTU; (2) open the bus/socket in FD mode (`fd=True` in python-can); (3) set `is_fd=True` (and optionally `bitrate_switch=True`) on transmitted messages; (4) receivers can check `msg.is_fd` to confirm a frame arrived via the FD path.
- **Benefits demonstrated:** The same information that required 3 separate arbitrations and CRC/ACK cycles under classical CAN was delivered in a single frame under CAN FD, reducing bus overhead and leaving payload margin for additional signals without a protocol redesign.
- CAN FD communication was confirmed successful: the FD dashboard received frames with `is_fd=True` and correctly decoded all three packed signals.

## Challenge 7 — Basic Diagnostics

**Method:** Built into `dashboard_ecu.py` — tracks the timestamp of the last received Speed (`0x100`) frame and compares it against a configurable `--timeout` (default 3 seconds).

**Findings:**
- When no Speed frame arrives within the timeout window, the dashboard displays `*** WARNING: Vehicle ECU Offline ***` beneath the last known values.
- Verified directly against Challenge 5: stopping the Vehicle ECU reliably triggered the warning within one timeout period, and the warning cleared automatically once the Vehicle ECU was restarted and a new Speed frame arrived.
- This simple last-seen-timestamp approach is a minimal but realistic stand-in for the kind of missing-message diagnostics used in real automotive ECUs (e.g. AUTOSAR E2E / signal supervision timeouts).
