import argparse
import struct
import time

import can

import can_config as cfg
from vehicle_ecu import VehicleState


def build_fd_payload(speed, rpm, temp) -> bytes:
    header = struct.pack("<HHB", int(speed / cfg.SPEED_SCALE), int(rpm),
                          int(temp - cfg.TEMP_OFFSET))
    padding = bytes(32 - len(header))
    return header + padding


def main():
    parser = argparse.ArgumentParser(description="Vehicle ECU - CAN FD transmitter")
    parser.add_argument("--rate", type=float, default=10.0)
    args = parser.parse_args()

    period = 1.0 / args.rate
    bus = can.interface.Bus(**cfg.bus_kwargs(fd=True))
    state = VehicleState()

    print(f"[Vehicle ECU / FD] Starting on {cfg.BUSTYPE}:{cfg.FD_CHANNEL} "
          f"(CAN FD, 32-byte payload) at {args.rate} Hz")
    try:
        while True:
            speed, rpm, temp = state.step(period)
            payload = build_fd_payload(speed, rpm, temp)
            msg = can.Message(arbitration_id=cfg.ID_FD_STATUS, data=payload,
                                is_extended_id=False, is_fd=True, bitrate_switch=True)
            bus.send(msg)
            print(f"[Vehicle ECU / FD] TX 0x{cfg.ID_FD_STATUS:03X} "
                  f"len={len(payload)}B  Speed={speed:.1f} RPM={rpm:.0f} Temp={temp:.1f}",
                  end="\r")
            time.sleep(period)
    except KeyboardInterrupt:
        print("\n[Vehicle ECU / FD] Stopped by user.")
    finally:
        bus.shutdown()


if __name__ == "__main__":
    main()
