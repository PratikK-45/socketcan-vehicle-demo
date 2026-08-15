import os

BUSTYPE = os.environ.get("CAN_BUSTYPE", "socketcan")
CHANNEL = os.environ.get("CAN_CHANNEL", "vcan0")
BITRATE = int(os.environ.get("CAN_BITRATE", "500000"))

FD_CHANNEL = os.environ.get("CAN_FD_CHANNEL", CHANNEL)
FD_BITRATE = int(os.environ.get("CAN_FD_BITRATE", "500000"))
FD_DATA_BITRATE = int(os.environ.get("CAN_FD_DATA_BITRATE", "2000000"))


def bus_kwargs(fd: bool = False):
    kwargs = {"interface": BUSTYPE, "channel": FD_CHANNEL if fd else CHANNEL}
    if fd:
        kwargs["fd"] = True
    return kwargs


ID_SPEED = 0x100
ID_RPM = 0x101
ID_TEMP = 0x102
ID_UNKNOWN = 0x1FF
ID_FD_STATUS = 0x200

SPEED_SCALE = 0.1
SPEED_RANGE = (0, 120)

RPM_SCALE = 1
RPM_RANGE = (800, 5000)

TEMP_OFFSET = -40
TEMP_RANGE = (20, 120)


def encode_speed(speed_kmh: float) -> bytes:
    raw = int(round(speed_kmh / SPEED_SCALE))
    return raw.to_bytes(2, byteorder="little", signed=False)


def decode_speed(data: bytes) -> float:
    raw = int.from_bytes(data[0:2], byteorder="little", signed=False)
    return round(raw * SPEED_SCALE, 1)


def encode_rpm(rpm: float) -> bytes:
    raw = int(round(rpm / RPM_SCALE))
    return raw.to_bytes(2, byteorder="little", signed=False)


def decode_rpm(data: bytes) -> int:
    return int.from_bytes(data[0:2], byteorder="little", signed=False)


def encode_temp(temp_c: float) -> bytes:
    raw = int(round(temp_c - TEMP_OFFSET))
    raw = max(0, min(255, raw))
    return raw.to_bytes(1, byteorder="little", signed=False)


def decode_temp(data: bytes) -> int:
    return data[0] + TEMP_OFFSET


MESSAGE_NAMES = {
    ID_SPEED: "Vehicle Speed",
    ID_RPM: "Engine RPM",
    ID_TEMP: "Coolant Temperature",
    ID_UNKNOWN: "Unknown/Test Frame",
    ID_FD_STATUS: "CAN FD Status Frame",
}
