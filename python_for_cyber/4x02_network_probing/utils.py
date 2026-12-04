#!/usr/bin/env python3

import time
import random


def randomize_ports(ports: list, enabled: bool) -> list:
    if enabled:
        print("Scanning ports randomly...")
        random.shuffle(ports)
    return ports


def apply_delay(delay: float):
    if delay > 0:
        print(f"[DEBUG] Sleeping {delay}s before next packet...")
        time.sleep(delay)
