# Task 1 — Understanding SocketCAN

## What is SocketCAN?

SocketCAN is the Linux kernel's native subsystem for CAN (Controller Area Network) communication. It implements CAN as a networking protocol family (`PF_CAN`), exposed to applications through standard BSD-style sockets (`AF_CAN`, `SOCK_RAW`). It has been part of the mainline Linux kernel for years and is the standard, vendor-neutral way to talk to CAN hardware — physical or virtual — on Linux.

## Why is CAN treated as a network interface in Linux?

SocketCAN represents each CAN bus as a network interface (`can0`, `vcan0`, ...), the same way Ethernet or Wi-Fi adapters appear as `eth0` or `wlan0`. This lets CAN reuse the entire existing Linux networking stack instead of a bespoke device-driver model:

- Interfaces are managed with the standard `ip link` tool.
- Multiple processes can open independent sockets on the same interface simultaneously.
- Standard sniffing/diagnostic tooling (`candump`, similar in spirit to `tcpdump`) works unmodified.
- Kernel-level packet filtering (`setsockopt` with `CAN_RAW_FILTER`) is available for free.

## How is SocketCAN different from vendor-specific CAN APIs?

A vendor-specific CAN API (e.g. a proprietary SDK bundled with a USB-CAN adapter) typically exposes a single handle to one device, tied to that vendor's driver and library, and often only one open connection at a time. SocketCAN instead abstracts the hardware behind the common network-interface model: any SocketCAN-compliant driver (PEAK, Kvaser, Vector, USB2CAN, or the virtual `vcan` driver) presents the same socket interface to applications. Code written against SocketCAN is portable across hardware vendors and even runs unmodified against a virtual interface with no hardware at all.

## What advantages does this architecture provide?

- **Hardware independence** — the same application code targets real or virtual CAN interfaces, enabling development and testing before hardware is available.
- **Native multi-process sharing** — any number of processes can bind to the same interface and each receives an independent copy of every frame, with no custom message-broker needed.
- **Kernel-level filtering** — CAN ID/mask filters are applied inside the kernel, before a frame is even copied to user space, which is cheaper than filtering in the application.
- **Reuse of standard Linux tooling** — `ip link`, `candump`/`cansend`, Wireshark, and mature language bindings (e.g. `python-can`) all work without any vendor SDK.
