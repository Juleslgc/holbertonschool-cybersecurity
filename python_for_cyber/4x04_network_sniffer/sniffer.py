#!/usr/bin/env python3

from scapy.all import sniff, IP, TCP, UDP, ICMP


def packet_handler(packet):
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


if __name__ == "__main__":
    try:
        sniff(prn=packet_handler, chainCC=True)
    except KeyboardInterrupt:
        print("\n[INFO] Stopping capture...")
