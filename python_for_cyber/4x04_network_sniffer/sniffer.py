#!/usr/bin/env python3

from scapy.all import sniff, IP, TCP, UDP, ICMP


def packet_handler(packet):
    if packet.haslayer(IP):
        src = packet[IP].src
        sport = packet[IP].sport
        dst = packet[IP].dst
        dport = packet[IP].dport
        if packet.haslayer(TCP):
            proto = "TCP"
            flags = packet[TCP].flags
            print(f"[{proto}] {src}:{sport} -> {dst}:{dport} | Flags: {flags}")
        elif packet.haslayer(UDP):
            proto = "UDP"
            print(f"[{proto}] {src}:{sport} -> {dst}:{dport}")
        elif packet.haslayer(ICMP):
            proto = "ICMP"
            print(f"[{proto}] {src}:{sport} -> {dst}:{dport}")


sniff(count=5, prn=packet_handler)
