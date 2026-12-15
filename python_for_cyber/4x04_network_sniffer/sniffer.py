#!/usr/bin/env python3

import scapy.all as scapy_all
from scapy.all import hexdump
import argparse

writer = None


def packet_handler(packet, verbose=False):
    global writer

    if writer is not None:
        writer.write(packet)

    if hasattr(packet, "haslayer"):
        if packet.haslayer(scapy_all.IP):
            src = packet[scapy_all.IP].src
            dst = packet[scapy_all.IP].dst
            if packet.haslayer(scapy_all.TCP):
                proto = "TCP"
                sport = packet[scapy_all.TCP].sport
                dport = packet[scapy_all.TCP].dport
                flags = packet[scapy_all.TCP].flags
                print
                (f"[{proto}] {src}:{sport} -> {dst}:{dport} | Flags: {flags}")
            elif packet.haslayer(scapy_all.UDP):
                proto = "UDP"
                print(f"[{proto}] {src} -> {dst}")
            elif packet.haslayer(scapy_all.ICMP):
                proto = "ICMP"
                print(f"[{proto}] {src} -> {dst}")
    if verbose:
        hexdump(packet)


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

    parser.add_argument(
        "-v", "--verbose",
        help="Display packet hex dump",
        action="store_true"
    )

    args = parser.parse_args()
    if args.write:
        writer = scapy_all.utils.PcapWriter(
            args.write, append=True, sync=False)

    try:
        scapy_all.sniff(
            iface=args.interface,
            filter=args.filter,
            prn=lambda packet: packet_handler(packet, args.verbose),
            chainCC=True)
    except KeyboardInterrupt:
        print("\n[INFO] Stopping capture...")
    finally:
        if writer is not None:
            writer.close()


if __name__ == "__main__":
    main()
