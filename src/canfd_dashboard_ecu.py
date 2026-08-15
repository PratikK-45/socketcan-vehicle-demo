import struct

import can

import can_config as cfg


def main():
    bus = can.interface.Bus(**cfg.bus_kwargs(fd=True))
    print(f"[Dashboard ECU / FD] Listening on {cfg.BUSTYPE}:{cfg.FD_CHANNEL}")
    try:
        while True:
            msg = bus.recv(timeout=1.0)
            if msg is None or msg.arbitration_id != cfg.ID_FD_STATUS:
                continue
            raw_speed, raw_rpm, raw_temp = struct.unpack("<HHB", msg.data[0:5])
            speed = round(raw_speed * cfg.SPEED_SCALE, 1)
            rpm = raw_rpm
            temp = raw_temp + cfg.TEMP_OFFSET
            print(f"[Dashboard ECU / FD] RX  is_fd={msg.is_fd}  "
                  f"payload={msg.dlc}B  Speed={speed} km/h  RPM={rpm}  Temp={temp} C")
    except KeyboardInterrupt:
        print("\n[Dashboard ECU / FD] Stopped by user.")
    finally:
        bus.shutdown()


if __name__ == "__main__":
    main()
