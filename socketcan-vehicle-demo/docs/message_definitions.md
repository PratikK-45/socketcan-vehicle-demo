# CAN Message Definition Document

## Frame Structure Reference (Classical CAN 2.0A/B)

| Field | Description |
|---|---|
| Identifier (CAN ID) | 11-bit (Standard) or 29-bit (Extended) — sets message priority; lower numeric value = higher bus priority via arbitration |
| RTR | Remote Transmission Request bit |
| IDE | Identifier Extension bit (0 = standard, 1 = extended) |
| DLC | Data Length Code — number of data bytes (0–8 for classical CAN, 0–64 for CAN FD) |
| Data | Payload bytes carrying the encoded signal(s) |
| CRC / ACK / EOF | Error checking, acknowledgement and end-of-frame fields (handled by the CAN controller, not the application) |

This project uses **Standard (11-bit) identifiers** for all messages.

## Message Table

| CAN ID | Message | DLC | Byte Layout | Encoding |
|---|---|---|---|---|
| `0x100` | Vehicle Speed | 2 | Bytes 0–1: uint16, little-endian | raw × 0.1 = km/h (range 0–120 km/h → raw 0–1200) |
| `0x101` | Engine RPM | 2 | Bytes 0–1: uint16, little-endian | raw × 1 = rpm (range 800–5000) |
| `0x102` | Coolant Temperature | 1 | Byte 0: uint8 | raw − 40 = °C (range 20–120 °C → raw 60–160) |
| `0x1FF` | Unknown/Test Frame | 4 | Arbitrary test payload `DE AD BE EF` | Not defined in the system — used for Challenge 3 |
| `0x200` | CAN FD Status Frame | 32 | Bytes 0–1: Speed (uint16), Bytes 2–3: RPM (uint16), Byte 4: Temp (uint8, offset −40), Bytes 5–31: reserved/padding | Packs all three signals into a single FD frame |

## Signal Mapping Detail

### Vehicle Speed (`0x100`)
- Physical range: 0–120 km/h
- Resolution: 0.1 km/h/bit
- Raw range: 0–1200 (0x0000–0x04B0)
- Formula: `physical = raw × 0.1`

### Engine RPM (`0x101`)
- Physical range: 800–5000 rpm
- Resolution: 1 rpm/bit
- Raw range: 800–5000 (0x0320–0x1388)
- Formula: `physical = raw`

### Coolant Temperature (`0x102`)
- Physical range: 20–120 °C
- Resolution: 1 °C/bit
- Offset: −40 (common automotive convention, e.g. SAE J1939)
- Raw range: 60–160 (0x3C–0xA0)
- Formula: `physical = raw − 40`

## Standard vs. Extended Identifiers

| | Standard (11-bit) | Extended (29-bit) |
|---|---|---|
| ID range | 0–2047 (0x000–0x7FF) | 0–536,870,911 |
| IDE bit | 0 | 1 |
| Typical use | Most automotive/industrial CAN networks | Systems needing many more unique IDs (e.g. J1939 heavy-duty vehicle networks) |

This project uses Standard IDs since 5 message types comfortably fit within the 11-bit space, and it keeps frames marginally shorter on the wire.
