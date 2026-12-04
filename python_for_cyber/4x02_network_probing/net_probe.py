#!/usr/bin/env python3

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse
import json
import time
import random

SCAN_DELAY = 0
SCAN_RANDOM = False
LOCAL_IP = None


def check_port(ip: str, port: int) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)
    try:
        if LOCAL_IP:
            s.bind((LOCAL_IP, 0))

        s.connect((ip, port))
        return True
    except (TimeoutError, ConnectionRefusedError, OSError):
        return False
    finally:
        s.close()


def ping_sweep(subnet: str) -> list:
    live_ips = []

    for hosts in range(1, 255):
        ip = f'{subnet}.{hosts}'
        if check_port(ip, 80):
            live_ips.append(ip)

    return live_ips


def get_banner(ip: str, port: int) -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)

    try:
        if LOCAL_IP:
            s.bind((LOCAL_IP, 0))

        s.connect((ip, port))
        if port in (80, 443):
            s.sendall(f"GET / HTTP/1.1\r\nHost: {ip}\r\n\r\n".encode())
        else:
            s.sendall(b"HEAD / HTTP/1.0\r\n\r\n")
        banner = s.recv(4096).decode(errors="ignore")

        for line in banner.split("\r\n"):
            if line.lower().startswith("server:"):
                return line.split(":", 1)[1].strip()

        return "Unknown"
    except (OSError, socket.gaierror):
        return "Unknown"
    finally:
        s.close()


def scan_ports(ip: str, start_port: int, end_port: int) -> list:
    list_port = []
    print(f"Scanning {ip} from {start_port} to {end_port}")
    ports = list(range(start_port, end_port + 1))

    if SCAN_RANDOM:
        print("Scanning ports randomly...")
        random.shuffle(ports)
    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = {}
        for port in ports:
            if SCAN_DELAY > 0:
                print(f"[DEBUG] Sleeping {SCAN_DELAY}s before next packet...")
                time.sleep(SCAN_DELAY)
            futures[executor.submit(check_port, ip, port)] = port
        for future in as_completed(futures):
            port = futures[future]
            if future.result():
                banner = get_banner(ip, port)
                vuln = check_vulnerability(banner)
                list_port.append({
                    'port': port,
                    'state': 'open',
                    'service': banner,
                    'Vulnerability': "YES" if vuln else "NO"
                })
                if port == 80:
                    service = "HTTP"
                elif port == 443:
                    service = "HTTPS"
                else:
                    service = banner
                print(
                    f"[+] Port {port}: {service} ({banner}) {vuln}")
    return list_port


def guess_service(port: int) -> str:
    services = {
        21: "FTP",
        22: "SSH",
        80: "HTTP",
        443: "HTTPS",
        3306: "MySQL"
    }
    return services.get(port, "Unknown")


def get_service_info(ip: str, port: int) -> str:
    banner = get_banner(ip, port)

    if not banner:
        return f"{guess_service(port)} (Guessed)"

    return banner


def check_vulnerability(banner: str) -> str:
    bad_sign = ["vsftpd 2.3.4", "apache 2.2.8"]
    for sign in bad_sign:
        if sign in banner.lower():
            return ("[VULNERABLE]")
    return ""


def parse_args():
    parser = argparse.ArgumentParser(description="NetProbe - Network Scanner")

    parser.add_argument(
        "-t", "--target",
        required=True,
        help="Target IP address"
    )

    parser.add_argument(
        "-p", "--ports",
        type=valid_port_range,
        default="1-1000",
        help="Port range (example: 1-1000)"
    )

    parser.add_argument(
        "-o", "--output",
        help="Output JSON file"
    )

    parser.add_argument(
        "-d", "--delay",
        type=float,
        default=0.0,
        help="Delay in seconds between scan attempts"
    )

    parser.add_argument(
        "-r", "--random",
        action="store_true",
        help="Scan ports in random order"
    )

    parser.add_argument(
        "-i", "--interface",
        type=str,
        default=None,
        help="Local interface IP address to use as source"
    )

    return parser.parse_args()


def valid_port_range(value) -> int:
    try:
        start_port = int(value.split("-")[0])
        end_port = int(value.split("-")[1])

        if start_port < 1 or end_port > 65535 or start_port > end_port:
            raise ValueError

        return start_port, end_port

    except (ValueError, IndexError):
        raise argparse.ArgumentTypeError(
            "Use the format START-END (example: 1-22)"
        )


def scan_udp(ip: str, port: int) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(2)
    try:
        s.sendto(b"", (ip, port))
        s.recvfrom(1024)
        return f'{True} (Open/Filtered)'

    except socket.timeout:
        return f'{True} (Open/Filtered)'

    except OSError as e:
        if isinstance(e, ConnectionRefusedError):
            return False
        return False

    finally:
        s.close()


def reverse_dns(ip: str) -> str:
    try:
        return socket.gethostbyaddr(ip)[0]
    except (socket.herror, socket.gaierror):
        return "Unknown"


def main():
    global SCAN_DELAY, SCAN_RANDOM, LOCAL_IP
    print("NetProbe v1.0 initialized...")
    args = parse_args()
    start_port, end_port = args.ports
    SCAN_DELAY = args.delay
    SCAN_RANDOM = args.random
    LOCAL_IP = args.interface

    if LOCAL_IP:
        print(f"[INFO] Scanning from source IP: {LOCAL_IP}")

    hostname = reverse_dns(args.target)
    host = f"{args.target} {hostname}"
    print(f"Target: {args.target} {hostname}")

    results = scan_ports(args.target, start_port, end_port)
    results.insert(0, {"Target": host})

    if args.output:
        with open(args.output, "w", encoding="utf-8") as file:
            json.dump(results, file, indent=4)

        print(f"Results saved to {args.output}")


if __name__ == "__main__":
    main()
