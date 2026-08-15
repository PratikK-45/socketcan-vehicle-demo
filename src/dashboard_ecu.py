import argparse
import os
import time

import can

import can_config as cfg


def build_filters(mode: str):
    if mode == "all":
        return None
    if mode == "speed":
        return [{"can_id": cfg.ID_SPEED, "can_mask": 0x7FF, "extended": False}]
    if mode == "rpm":
        return [{"can_id": cfg.ID_RPM, "can_mask": 0x7FF, "extended": False}]
    raise ValueError(f"Unknown filter mode: {mode}")


def render(speed, rpm, temp, last_speed_ts, timeout, unknown_count, filter_mode):
    os.system("clear" if os.name == "posix" else "cls")
    print("--------------------------------")
    print(" Vehicle Dashboard")
    print(f" (filter mode: {filter_mode})")
    print("--------------------------------")
    print(f" Speed       : {speed if speed is not None else '--':>6} km/h" if speed is None
          else f" Speed       : {speed:6.1f} km/h")
    print(f" Engine RPM  : {rpm if rpm is not None else '--':>6} rpm" if rpm is None
          else f" Engine RPM  : {rpm:6.0f} rpm")
    print(f" Temperature : {temp if temp is not None else '--':>6} C" if temp is None
          else f" Temperature : {temp:6.1f} C")
    print("--------------------------------")
    if unknown_count:
        print(f" Unknown frames observed: {unknown_count}")
    if last_speed_ts is not None and (time.time() - last_speed_ts) > timeout:
        print(" *** WARNING: Vehicle ECU Offline ***")
    print("--------------------------------")


def main():
    parser = argparse.ArgumentParser(description="Dashboard ECU - SocketCAN receiver/display")
    parser.add_argument("--filter", choices=["all", "speed", "rpm"], default="all")
    parser.add_argument("--timeout", type=float, default=3.0)
    args = parser.parse_args()

    can_filters = build_filters(args.filter)
    bus = can.interface.Bus(can_filters=can_filters, **cfg.bus_kwargs())

    speed = rpm = temp = None
    last_speed_ts = None
    unknown_count = 0
    last_render = 0.0

    print(f"[Dashboard ECU] Listening on {cfg.BUSTYPE}:{cfg.CHANNEL} (filter={args.filter})")
    try:
        while True:
            msg = bus.recv(timeout=0.5)
            if msg is not None:
                if msg.arbitration_id == cfg.ID_SPEED:
                    speed = cfg.decode_speed(msg.data)
                    last_speed_ts = time.time()
                elif msg.arbitration_id == cfg.ID_RPM:
                    rpm = cfg.decode_rpm(msg.data)
                elif msg.arbitration_id == cfg.ID_TEMP:
                    temp = cfg.decode_temp(msg.data)
                else:
                    unknown_count += 1

            if time.time() - last_render > 0.2:
                render(speed, rpm, temp, last_speed_ts, args.timeout, unknown_count, args.filter)
                last_render = time.time()
    except KeyboardInterrupt:
        print("\n[Dashboard ECU] Stopped by user.")
    finally:
        bus.shutdown()


if __name__ == "__main__":
    main()
