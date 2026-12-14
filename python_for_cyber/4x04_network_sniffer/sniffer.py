#!/usr/bin/env python3

from scapy.all import sniff, IP, TCP, UDP, ICMP


def packet_handler(packet):
    if packet.haslayer(IP):
        if packet.haslayer(TCP):
            proto = "TCP"
        elif packet.haslayer(UDP):
            proto = "UDP"
        elif packet.haslayer(ICMP):
            proto = "ICMP"

        print(f"[{proto}] {packet[IP].src} -> {packet[IP].dst}")


sniff(count=5, prn=packet_handler)
