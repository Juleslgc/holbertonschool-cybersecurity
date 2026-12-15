#!/usr/bin/env python3
"""Network packet sniffer with asynchronous packet processing."""

import scapy.all as scapy_all
import argparse
from queue import Queue
from threading import Thread, Event


class Sniffer:
    """Capture, queue, and process network packets."""
    def __init__(self, interface, filter_str, output_file, search_string=None):
        """Initialize the sniffer configuration and processors."""
        self.interface = interface
        self.filter_str = filter_str
        self.output_file = output_file
        self.writer = None
        self.verbose = False
        self.processors = {}
        self.protocol_names = {}
        self.stats = {
            "TCP": 0,
            "UDP": 0,
            "ICMP": 0
        }
        self.packet_queue = Queue()
        self.stop_event = Event()

        for protocol, processor in [
            ("TCP", TCPProcessor),
            ("UDP", UDPProcessor),
            ("ICMP", ICMPProcessor)
        ]:
            layer = getattr(scapy_all, protocol, None)

            if layer is not None:
                self.processors[layer] = processor(search_string)
                self.protocol_names[layer] = protocol

        if self.output_file:
            self.writer = scapy_all.PcapWriter(
                self.output_file,
                append=True,
                sync=False
            )

    def start(self):
        """Start capture and packet-processing threads."""
        processor_thread = Thread(
            target=self._process_queue
        )

        capture_thread = Thread(
            target=self._capture_packets
        )

        processor_thread.start()
        capture_thread.start()

        try:
            capture_thread.join()
        except KeyboardInterrupt:
            print("\n[INFO] Stopping capture...")
            self.stop_event.set()
            capture_thread.join()

        finally:
            self.packet_queue.put(None)
            processor_thread.join()

            if self.writer is not None:
                self.writer.close()

            self.print_stats()

    def _process_packet(self, packet):
        """Write, inspect, and display a captured packet."""
        if self.writer is not None:
            self.writer.write(packet)

        if hasattr(packet, "haslayer"):
            if packet.haslayer(scapy_all.IP):
                for layer, processor in self.processors.items():
                    if packet.haslayer(layer):
                        protocol = self.protocol_names[layer]
                        self.stats[protocol] += 1
                        processor.process(packet)
                        break
        if self.verbose:
            scapy_all.hexdump(packet)

    def print_stats(self):
        """Display the number of packets processed per protocol."""
        print("\n--- Packet Statistics ---")

        for protocol, count in self.stats.items():
            print(f"{count} {protocol}")

    def _queue_packet(self, packet):
        """Add a captured packet to the processing queue."""
        self.packet_queue.put(packet)

    def _process_queue(self):
        """Retrieve and process packets from the queue."""
        while True:
            packet = self.packet_queue.get()

            try:
                if packet is None:
                    break

                self._process_packet(packet)
            finally:
                self.packet_queue.task_done()

    def _capture_packets(self):
        """Capture packets and send them to the queue."""
        while not self.stop_event.is_set():
            scapy_all.sniff(
                iface=self.interface,
                filter=self.filter_str,
                prn=self._queue_packet,
                store=False,
                timeout=1
            )


class PacketProcessor:
    """Base class for network packet processors."""
    def __init__(self, search_string=None):
        """Initialize the optional payload search string."""
        self.search_string = search_string

    def process(self, packet):
        """Process a packet. Subclasses must implement this method."""
        raise NotImplementedError(
            "Subclasses must implement process()")

    def search_payload(self, packet):
        """Search the packet's raw payload for a given string."""
        if not self.search_string:
            return

        if packet.haslayer(scapy_all.Raw):
            raw = packet[scapy_all.Raw]

            try:
                payload = bytes(raw.load).decode(
                    "utf-8",
                    errors="ignore"
                )
            except (AttributeError, TypeError, ValueError):
                return

            if self.search_string in payload:
                print("[ALERT] Payload Match found!")


class TCPProcessor(PacketProcessor):
    """Process TCP packets."""
    def process(self, packet):
        """Display TCP source, destination, ports, and flags."""
        self.search_payload(packet)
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
    """Process UDP packets."""
    def process(self, packet):
        """Display UDP source and destination IP addresses."""
        self.search_payload(packet)
        ip = packet[scapy_all.IP]

        src = getattr(ip, "src", "?")
        dst = getattr(ip, "dst", "?")

        print(f"[UDP] {src} -> {dst}")


class ICMPProcessor(PacketProcessor):
    """Process ICMP packets."""
    def process(self, packet):
        """Display ICMP source and destination IP addresses."""
        self.search_payload(packet)
        ip = packet[scapy_all.IP]

        src = getattr(ip, "src", "?")
        dst = getattr(ip, "dst", "?")

        print(f"[ICMP] {src} -> {dst}")


def main():
    """Parse command-line arguments and start the sniffer."""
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

    parser.add_argument(
        "-s", "--search",
        help="Search for a string in packet payload",
        type=str,
        default=None
    )

    args = parser.parse_args()

    sniffer = Sniffer(
        args.interface,
        args.filter,
        args.write,
        args.search
    )
    sniffer.verbose = args.verbose
    sniffer.start()


if __name__ == "__main__":
    main()
