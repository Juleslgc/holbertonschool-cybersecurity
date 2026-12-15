#!/usr/bin/env python3

import scapy.all as scapy_all
from scapy.all import hexdump
import argparse


class Sniffer:
    def __init__(self, interface, filter_str, output_file):
        self.interface = interface
        self.filter_str = filter_str
        self.output_file = output_file
        self.writer = None
        self.verbose = False

        if self.output_file:
            self.writer = scapy_all.PcapWriter(
                self.output_file,
                append=True,
                sync=False
            )

    def start(self):
        try:
            scapy_all.sniff(
                iface=self.interface,
                filter=self.filter_str,
                prn=self._process_packet,
                chainCC=True)
        except KeyboardInterrupt:
            print("\n[INFO] Stopping capture...")
        finally:
            if self.writer is not None:
                self.writer.close()

    def _process_packet(self, packet):
        if self.writer is not None:
            self.writer.write(packet)

        if hasattr(packet, "haslayer"):
            if packet.haslayer(scapy_all.IP):
                src = packet[scapy_all.IP].src
                dst = packet[scapy_all.IP].dst
                if packet.haslayer(scapy_all.TCP):
                    proto = "TCP"
                    tcp = packet[scapy_all.TCP]
                    sport = getattr(tcp, "sport", None)
                    dport = getattr(tcp, "dport", None)
                    flags = getattr(tcp, "flags", None)
                    print(
                        f"[{proto}] {src}:{sport} -> {dst}:{dport} "
                        f"| Flags: {flags}")
                elif packet.haslayer(scapy_all.UDP):
                    proto = "UDP"
                    print(f"[{proto}] {src} -> {dst}")
                elif packet.haslayer(scapy_all.ICMP):
                    proto = "ICMP"
                    print(f"[{proto}] {src} -> {dst}")
        if self.verbose:
            hexdump(packet)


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

    sniffer = Sniffer(
        args.interface,
        args.filter,
        args.write
    )
    sniffer.verbose = args.verbose
    sniffer.start()


if __name__ == "__main__":
    main()
