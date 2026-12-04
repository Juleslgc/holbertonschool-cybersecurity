#!/usr/bin/env python3

import argparse
import scanner
import reporter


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


def main():
    print("NetProbe v1.0 initialized...")

    args = parse_args()
    start_port, end_port = args.ports

    scanner.SCAN_DELAY = args.delay
    scanner.SCAN_RANDOM = args.random
    scanner.LOCAL_IP = args.interface

    if scanner.LOCAL_IP:
        print(f"[INFO] Scanning from source IP: {scanner.LOCAL_IP}")

    hostname = scanner.reverse_dns(args.target)
    host = f"{args.target} {hostname}"

    print(f"Target: {args.target} {hostname}")

    results = scanner.scan_ports(
        args.target,
        start_port,
        end_port
    )

    results.insert(0, {"Target": host})

    if args.output:
        reporter.save_report(results, args.output)


if __name__ == "__main__":
    main()
