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
        self.processors = {
            scapy_all.TCP: TCPProcessor(),
            scapy_all.UDP: UDPProcessor(),
            scapy_all.ICMP: ICMPProcessor()
        }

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
                for layer, processor in self.processors.items():
                    if packet.haslayer(layer):
                        processor.process(packet)
                        break
        if self.verbose:
            hexdump(packet)


class PacketProcessor:
    def process(self, packet):
        raise NotImplementedError(
            "Subclasses must implement process()")


class TCPProcessor(PacketProcessor):
    def process(self, packet):
        ip = packet[scapy_all.IP]
        tcp = packet[scapy_all.TCP]

        src = getattr(ip, "src", "?")
        dst = getattr(ip, "dst", "?")
        sport = getattr(tcp, "sport", "?")
        dport = getattr(tcp, "dport", "?")
        flags = getattr(tcp, "flags", "?")

        print(
            f"[TCP] {src}:{sport} -> {dst}:{dport} "
            f"| Flags: {flags}")


class UDPProcessor(PacketProcessor):
    def process(self, packet):
        ip = packet[scapy_all.IP]

        src = getattr(ip, "src", "?")
        dst = getattr(ip, "dst", "?")

        print(f"[UDP] {src} -> {dst}")


class ICMPProcessor(PacketProcessor):
    def process(self, packet):
        ip = packet[scapy_all.IP]

        src = getattr(ip, "src", "?")
        dst = getattr(ip, "dst", "?")

        print(f"[ICMP] {src} -> {dst}")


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
