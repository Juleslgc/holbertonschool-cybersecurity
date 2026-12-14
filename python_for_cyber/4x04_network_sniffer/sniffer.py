#!/usr/bin/env python3

from scapy.all import sniff
import argparse
from scapy.utils import PcapWriter

writer = None


def packet_handler(packet):
    from scapy.all import scapy
    global writer

    if writer is not None:
        writer.write(packet)

    if packet.haslayer(scapy.IP):
        src = packet[scapy.IP].src
        dst = packet[scapy.IP].dst
        if packet.haslayer(scapy.TCP):
            proto = "TCP"
            sport = packet[scapy.TCP].sport
            dport = packet[scapy.TCP].dport
            flags = packet[scapy.TCP].flags
            print(f"[{proto}] {src}:{sport} -> {dst}:{dport} | Flags: {flags}")
        elif packet.haslayer(scapy.UDP):
            proto = "UDP"
            print(f"[{proto}] {src} -> {dst}")
        elif packet.haslayer(scapy.ICMP):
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
