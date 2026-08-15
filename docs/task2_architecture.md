# Task 2 — CAN Network Discovery

## How Linux enables CAN communication without physical hardware

The `vcan` (virtual CAN) kernel driver creates a CAN network interface that behaves exactly like a real one from an application's point of view, but has no physical bus, transceiver, or controller behind it. It is created with:

```bash
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set up vcan0
```

Any frame transmitted on `vcan0` is immediately looped back out to every other socket bound to that interface by the kernel — this is what allows fully software-only, multi-node CAN development and testing.

## Available CAN interface types

| Type | Description |
|---|---|
| `can0`, `can1`, ... | Real hardware CAN interfaces (USB-CAN adapters, on-board controllers) |
| `vcan0` | Virtual CAN — software-only, no hardware, ideal for development/testing |
| `slcan0` | Serial-line CAN, for adapters that speak a serial CAN protocol |

## How applications connect to a CAN network

An application opens a raw socket in the `AF_CAN` protocol family, binds it to the interface name (e.g. `vcan0`), and can then `send()`/`recv()` CAN frames directly — no IP address or connection handshake is involved, since CAN is a broadcast bus protocol, not a point-to-point one. In this project, the `python-can` library wraps this socket handling behind a simple `can.interface.Bus` object.

## How multiple applications communicate simultaneously

Every process that binds a socket to `vcan0` receives its own independent copy of every frame transmitted on that interface — the kernel does the fan-out. There is no central broker process and no application-level publish/subscribe logic required. This is exactly how this project's three nodes work: the Vehicle ECU transmits, and the Dashboard ECU and Logger ECU each separately receive the full traffic stream.

## Architecture Diagram

![SocketCAN architecture](architecture_diagram.png)

- **Vehicle ECU** opens a `SOCK_RAW`/`CAN_RAW` socket and transmits frames.
- The **Linux kernel (SocketCAN)** treats `vcan0` as a broadcast medium and copies every frame to all bound sockets.
- **Dashboard ECU** and **Logger ECU** each open their own independent socket and `recv()` the full traffic stream, completely decoupled from one another.
