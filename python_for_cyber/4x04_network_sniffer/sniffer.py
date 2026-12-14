#!/usr/bin/env python3

from scapy.all import sniff, IP, TCP, UDP, ICMP


def packet_handler(packet):
    if packet.haslayer(IP):
        srcport = f"{packet[IP].src}:{packet[IP].sport}"
        dstport = f"{packet[IP].dst}:{packet[IP].dport}"
        if packet.haslayer(TCP):
            proto = "TCP"
            flags = packet[TCP].flags
            print(f"[{proto}] {srcport} -> {dstport} | Flags: {flags}")
        elif packet.haslayer(UDP):
            proto = "UDP"
            print(f"[{proto}] {srcport} -> {dstport}")
        elif packet.haslayer(ICMP):
            proto = "ICMP"
            print(f"[{proto}] {srcport} -> {dstport}")


sniff(count=5, prn=packet_handler)
