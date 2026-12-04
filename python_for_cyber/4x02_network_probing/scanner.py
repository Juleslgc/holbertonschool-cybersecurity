#!/usr/bin/env python3

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

from utils import randomize_ports, apply_delay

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

    ports = randomize_ports(ports, SCAN_RANDOM)

    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = {}

        for port in ports:
            apply_delay(SCAN_DELAY)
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
                    f"[+] Port {port}: {service} ({banner}) {vuln}"
                )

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
