# SocketCAN Vehicle Demo

Software-only demonstration of CAN / CAN FD communication on Linux using **SocketCAN** — no physical CAN hardware required. Three nodes (Vehicle ECU, Dashboard ECU, Logger ECU) communicate over a virtual CAN interface.

```
        +----------------+
        |  Vehicle ECU   |
        +----------------+
                 |
            SocketCAN (vcan0)
                 |
      +----------+----------+
      |                     |
+----------------+   +----------------+
| Dashboard ECU  |   |   Logger ECU   |
+----------------+   +----------------+
```

Full diagram and explanation: [`docs/task2_architecture.md`](docs/task2_architecture.md)

## Repository structure

```
socketcan-vehicle-demo/
├── README.md                          <- you are here
├── requirements.txt
├── src/
│   ├── can_config.py                  Shared CAN IDs + signal encode/decode
│   ├── vehicle_ecu.py                 Transmits Speed / RPM / Coolant Temp
│   ├── dashboard_ecu.py               Receives, decodes, displays; filtering + diagnostics
│   ├── logger_ecu.py                  Logs all traffic to CSV
│   ├── inject_unknown.py              Challenge 3: sends an undefined CAN ID
│   ├── canfd_vehicle_ecu.py           Challenge 6: CAN FD transmitter
│   ├── canfd_dashboard_ecu.py         Challenge 6: CAN FD receiver
│   └── setup_vcan.sh                  Creates the vcan0 interface
├── docs/
│   ├── task1_socketcan_overview.md    Task 1 deliverable
│   ├── task2_architecture.md          Task 2 deliverable (+ diagram)
│   ├── architecture_diagram.png
│   ├── message_definitions.md         Task 3 deliverable
│   ├── challenge_findings.md          Findings for Challenges 1–7
│   └── SocketCAN_Technical_Report.docx  Full technical report
└── logs/                              Logger ECU CSV output goes here
```

## Requirements

- Linux (native, or WSL2 on Windows)
- Python 3.8+
- `python-can`, `msgpack` (see `requirements.txt`)
- Optional: `can-utils` for `candump`/`cansend`

## Setup

```bash
git clone <this-repo-url>
cd socketcan-vehicle-demo
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Create the virtual CAN interface (native Linux)

```bash
cd src
chmod +x setup_vcan.sh
sudo ./setup_vcan.sh
ip link show vcan0
```

### WSL2 users — read this first

Some WSL2 kernels do not ship the `vcan` kernel module (`modprobe: FATAL: Module vcan not found`). If that happens, use the UDP-multicast fallback instead — it needs no kernel module, works across separate terminals exactly like SocketCAN would, and every script in this repo supports it out of the box:

```bash
export CAN_BUSTYPE=udp_multicast
export CAN_CHANNEL=239.0.0.1
```

Export these two lines in **every terminal** before running any node. All commands below are otherwise identical.

## Running the system

Open three terminals (all inside `src/`, venv activated, and — on WSL2 without `vcan` — the two `export` lines above run in each one).

```bash
# Terminal 1 — Vehicle ECU
python3 vehicle_ecu.py --rate 10

# Terminal 2 — Dashboard ECU
python3 dashboard_ecu.py

# Terminal 3 — Logger ECU
python3 logger_ecu.py --outfile ../logs/can_log.csv
```

## Running the learning challenges

| Challenge | Command |
|---|---|
| 1. Traffic observation | Run all three nodes above together and watch the Dashboard keep updating while the Logger is active |
| 2. Message filtering | `python3 dashboard_ecu.py --filter speed` or `python3 dashboard_ecu.py --filter rpm` |
| 3. Unknown message | `python3 inject_unknown.py` in a 4th terminal, while Dashboard/Logger run |
| 4. Transmission rate study | `python3 vehicle_ecu.py --rate 1` then `python3 vehicle_ecu.py --rate 200` |
| 5. Node failure | With all three running, `Ctrl+C` only the Vehicle ECU and watch the Dashboard |
| 6. CAN FD | `sudo ./setup_vcan.sh --fd`, then `python3 canfd_vehicle_ecu.py` and `python3 canfd_dashboard_ecu.py` |
| 7. Diagnostics | Built into `dashboard_ecu.py`; shows `WARNING: Vehicle ECU Offline` if no Speed frame arrives within `--timeout` seconds (default 3) |

Documented results for every challenge: [`docs/challenge_findings.md`](docs/challenge_findings.md)

## CAN message definitions

| CAN ID | Message | DLC | Encoding | Range |
|---|---|---|---|---|
| `0x100` | Vehicle Speed | 2 | uint16 LE, ×0.1 km/h | 0–120 km/h |
| `0x101` | Engine RPM | 2 | uint16 LE, ×1 rpm | 800–5000 rpm |
| `0x102` | Coolant Temperature | 1 | uint8, −40 offset | 20–120 °C |
| `0x1FF` | Unknown/Test Frame | 4 | n/a (Challenge 3) | n/a |
| `0x200` | CAN FD Status Frame | 32 | Speed+RPM+Temp packed | n/a |

Full byte-level layout: [`docs/message_definitions.md`](docs/message_definitions.md)
