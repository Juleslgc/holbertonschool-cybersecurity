#!/usr/bin/env python3

from scapy.all import sniff, IP, TCP, UDP, ICMP
import argparse
from scapy.utils import PcapWriter

writer = None


def packet_handler(packet):
    global writer

    if writer is not None:
        writer.write(packet)

    # from scapy.all import IP, TCP, UDP, ICMP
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
    global writer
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

    parser.add_argument(
        "--write",
        help="Write packets to a PCAP file",
        default=None
    )

    args = parser.parse_args()
    if args.write:
        writer = PcapWriter(args.write, append=True, sync=False)

    try:
        sniff(
            iface=args.interface,
            filter=args.filter,
            prn=packet_handler,
            chainCC=True)
    except KeyboardInterrupt:
        print("\n[INFO] Stopping capture...")
    finally:
        if writer is not None:
            writer.close()


if __name__ == "__main__":
    main()
