#!/usr/bin/env python3

from scapy.all import sniff
import argparse


def packet_handler(packet):
    from scapy.all import IP, TCP, UDP, ICMP
    if packet.haslayer(IP):
        src = packet[IP].src
        dst = packet[IP].dst
        if packet.haslayer(TCP):
            proto = "TCP"
            sport = packet[TCP].sport
            dport = packet[TCP].dport
            flags = packet[TCP].flags
            print(f"[{proto}] {src}:{sport} -> {dst}:{dport} | Flags: {flags}")
        elif packet.haslayer(UDP):
            proto = "UDP"
            print(f"[{proto}] {src} -> {dst}")
        elif packet.haslayer(ICMP):
            proto = "ICMP"
            print(f"[{proto}] {src} -> {dst}")


def main():
    parser = argparse.ArgumentParser(description="Network Packet Sniffer")

    parser.add_argument(
        "-i", "--interface",
        help="Interface to sniff on",
        type=str,
        default=None
    )

    parser.add_argument(
        "-f", "--filter",
        help="BPF filter string",
        type=str,
        default=None
    )

    args = parser.parse_args()

    try:
        sniff(
            iface=args.interface,
            filter=args.filter,
            prn=packet_handler,
            chainCC=True)
    except KeyboardInterrupt:
        print("\n[INFO] Stopping capture...")


if __name__ == "__main__":
    main()
