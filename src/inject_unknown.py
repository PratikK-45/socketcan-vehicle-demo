import argparse
import time

import can

import can_config as cfg


def main():
    parser = argparse.ArgumentParser(description="Inject an unknown CAN frame")
    parser.add_argument("--count", type=int, default=5)
    parser.add_argument("--interval", type=float, default=1.0)
    args = parser.parse_args()

    bus = can.interface.Bus(**cfg.bus_kwargs())
    print(f"[Injector] Sending {args.count} unknown frame(s) with ID "
          f"0x{cfg.ID_UNKNOWN:03X} on {cfg.BUSTYPE}:{cfg.CHANNEL}")
    try:
        for i in range(args.count):
            msg = can.Message(arbitration_id=cfg.ID_UNKNOWN,
                                data=[0xDE, 0xAD, 0xBE, 0xEF],
                                is_extended_id=False)
            bus.send(msg)
            print(f"[Injector] sent frame {i + 1}/{args.count}")
            time.sleep(args.interval)
    finally:
        bus.shutdown()


if __name__ == "__main__":
    main()
