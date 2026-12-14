#!/usr/bin/env python3

from scapy.all import sniff


def packet_handler(packet):
    print(packet.summary())


sniff(count=5, prn=packet_handler)
