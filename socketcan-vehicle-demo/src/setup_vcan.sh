#!/bin/bash
set -e

IFACE=${CAN_CHANNEL:-vcan0}

sudo modprobe vcan

if ip link show "$IFACE" > /dev/null 2>&1; then
    sudo ip link set "$IFACE" down
    sudo ip link delete "$IFACE" 2>/dev/null || true
fi

sudo ip link add dev "$IFACE" type vcan

if [ "$1" == "--fd" ]; then
    sudo ip link set "$IFACE" mtu 72
fi

sudo ip link set up "$IFACE"

ip -details link show "$IFACE"
