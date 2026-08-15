import argparse
import csv
import os
import time

import can

import can_config as cfg

DECODERS = {
    cfg.ID_SPEED: lambda d: f"Speed={cfg.decode_speed(d)}km/h",
    cfg.ID_RPM: lambda d: f"RPM={cfg.decode_rpm(d)}",
    cfg.ID_TEMP: lambda d: f"Temp={cfg.decode_temp(d)}C",
}


def decode(msg: can.Message) -> str:
    fn = DECODERS.get(msg.arbitration_id)
    if fn:
        try:
            return fn(bytes(msg.data))
        except Exception:
            return "decode-error"
    return "UNKNOWN"


def main():
    parser = argparse.ArgumentParser(description="Logger ECU - SocketCAN traffic logger")
    parser.add_argument("--outfile", default="logs/can_log.csv")
    parser.add_argument("--duration", type=float, default=None)
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.outfile) or ".", exist_ok=True)
    bus = can.interface.Bus(**cfg.bus_kwargs())

    print(f"[Logger ECU] Listening on {cfg.BUSTYPE}:{cfg.CHANNEL}, writing to {args.outfile}")
    count = 0
    start = time.time()

    with open(args.outfile, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "can_id_hex", "message_name", "dlc", "data_hex", "decoded"])
        f.flush()
        try:
            while True:
                msg = bus.recv(timeout=0.5)
                if msg is not None:
                    name = cfg.MESSAGE_NAMES.get(msg.arbitration_id, "Unknown")
                    row = [
                        f"{time.time():.6f}",
                        f"0x{msg.arbitration_id:03X}",
                        name,
                        msg.dlc,
                        bytes(msg.data).hex(),
                        decode(msg),
                    ]
                    writer.writerow(row)
                    f.flush()
                    count += 1
                    print(f"[Logger ECU] logged {count} frames "
                          f"(last: {row[1]} {name})", end="\r")

                if args.duration is not None and (time.time() - start) >= args.duration:
                    print()
                    break
        except KeyboardInterrupt:
            print("\n[Logger ECU] Stopped by user.")
        finally:
            bus.shutdown()
            print(f"[Logger ECU] Total frames logged: {count} -> {args.outfile}")


if __name__ == "__main__":
    main()
