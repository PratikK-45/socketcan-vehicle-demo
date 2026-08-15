import argparse
import math
import random
import time

import can

import can_config as cfg


class VehicleState:
    def __init__(self):
        self.speed = 40.0
        self.rpm = 1500.0
        self.temp = 60.0
        self.t = 0.0

    def step(self, dt: float):
        self.t += dt
        self.speed += random.uniform(-1.5, 1.5) * dt + 0.3 * math.sin(self.t / 7.0)
        self.speed = min(max(self.speed, cfg.SPEED_RANGE[0]), cfg.SPEED_RANGE[1])

        target_rpm = 900 + self.speed * 30
        self.rpm += (target_rpm - self.rpm) * 0.2 + random.uniform(-40, 40)
        self.rpm = min(max(self.rpm, cfg.RPM_RANGE[0]), cfg.RPM_RANGE[1])

        target_temp = 90.0
        self.temp += (target_temp - self.temp) * 0.01 * dt + random.uniform(-0.05, 0.05)
        self.temp = min(max(self.temp, cfg.TEMP_RANGE[0]), cfg.TEMP_RANGE[1])

        return self.speed, self.rpm, self.temp


def main():
    parser = argparse.ArgumentParser(description="Vehicle ECU - SocketCAN transmitter")
    parser.add_argument("--rate", type=float, default=10.0)
    parser.add_argument("--duration", type=float, default=None)
    args = parser.parse_args()

    period = 1.0 / args.rate
    bus = can.interface.Bus(**cfg.bus_kwargs())
    state = VehicleState()

    print(f"[Vehicle ECU] Starting on {cfg.BUSTYPE}:{cfg.CHANNEL} at {args.rate} Hz "
          f"(period={period*1000:.1f} ms). Press Ctrl+C to stop.")

    start = time.time()
    sent = 0
    try:
        while True:
            speed, rpm, temp = state.step(period)

            msgs = [
                can.Message(arbitration_id=cfg.ID_SPEED, data=cfg.encode_speed(speed),
                             is_extended_id=False),
                can.Message(arbitration_id=cfg.ID_RPM, data=cfg.encode_rpm(rpm),
                             is_extended_id=False),
                can.Message(arbitration_id=cfg.ID_TEMP, data=cfg.encode_temp(temp),
                             is_extended_id=False),
            ]
            for m in msgs:
                bus.send(m)
                sent += 1

            print(f"[Vehicle ECU] TX  Speed={speed:6.1f} km/h  RPM={rpm:6.0f}  "
                  f"Temp={temp:5.1f} C   (frames sent: {sent})", end="\r")

            if args.duration is not None and (time.time() - start) >= args.duration:
                print()
                break

            time.sleep(period)
    except KeyboardInterrupt:
        print("\n[Vehicle ECU] Stopped by user.")
    finally:
        bus.shutdown()


if __name__ == "__main__":
    main()
