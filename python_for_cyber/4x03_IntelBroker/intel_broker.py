#!/usr/bin/env python3

import argparse
import aiohttp
import asyncio
import json
from datetime import datetime, timezone
from api_client import (query_virustotal, query_abuseipdb, query_shodan)
from scanner import run_nmap, parse_nmap_xml
from models import TargetDossier


async def gather_intel(ip, verbose=False):
    semaphore = asyncio.Semaphore(5)

    async def limited_task(coroutine):
        async with semaphore:
            return await coroutine

    if verbose:
        print("[+] Querying VirusTotal...")
        print("[+] Querying AbuseIPDB...")
        print("[+] Querying Shodan...")
        print("[+] Starting Nmap scan...")

    async with aiohttp.ClientSession() as session:

        vt_data, abuse_data, shodan_data, xml_data = await asyncio.gather(
            limited_task(query_virustotal(session, ip)),
            limited_task(query_abuseipdb(session, ip)),
            limited_task(query_shodan(session, ip)),
            limited_task(run_nmap(ip)))

    dossier = TargetDossier(
        ip=ip,
        vt_data=vt_data,
        abuse_data=abuse_data,
        shodan_data=shodan_data,
        nmap_ports=parse_nmap_xml(xml_data)
    )

    if verbose:
        print("[+] Nmap finished.")

    return dossier


async def main():
    parser = argparse.ArgumentParser(
        description="Intel Broker - Target Dossier"
    )

    parser.add_argument(
        "ip",
        help="Target IP address"
        )

    parser.add_argument(
        "--output", "-o",
        required=True,
        help="Output JSON report file"
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Display detailed progress messages"
    )

    args = parser.parse_args()

    dossier = await gather_intel(args.ip, args.verbose)

    report = {
        "target": dossier.ip,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "intelligence": {
            "virustotal": dossier.vt_data,
            "abuseipdb": dossier.abuse_data,
            "shodan": dossier.shodan_data,
            "nmap": dossier.nmap_ports
        }
    }

    with open(args.output, "w", encoding="utf-8") as json_file:
        json.dump(report, json_file, indent=4, ensure_ascii=False)

    if args.verbose:
        print("[SUCCESS] Report generated.")

    # Summary
    print("\n===== TARGET DOSSIER =====")
    print("IP:", dossier.ip)
    print("VirusTotal:", dossier.vt_data)
    print("AbuseIPDB:", dossier.abuse_data)
    print("Shodan:", dossier.shodan_data)
    print("Open ports:", dossier.nmap_ports)
    print("===========================")


if __name__ == "__main__":
    asyncio.run(main())
