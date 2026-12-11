#!/usr/bin/env python3

import requests
import subprocess
import xml.etree.ElementTree as ET
import argparse
import aiohttp
import asyncio
import json
from datetime import datetime, timezone


CACHE_FILE = "cache.json"
CACHE_TTL = 3600


def load_cache():
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_cache(cache):
    with open(CACHE_FILE, "w", encoding="utf-8") as file:
        json.dump(cache, file, indent=4)


def get_cached_data(ip, service):
    cache = load_cache()

    entry = cache.get(ip, {}).get(service)

    if entry is None:
        return False, None

    age = datetime.now(timezone.utc).isoformat() - entry["timestamp"]

    if 0 <= age < CACHE_TTL:
        return True, entry["data"]

    return False, None


async def query_virustotal(session, ip: str) -> dict:
    url = f"http://localhost:5000/virustotal/{ip}"
    return await fetch_api(session, url, ip, "virustotal")


async def query_abuseipdb(session, ip: str) -> dict:
    url = f"http://localhost:5000/abuseipdb/{ip}"
    return await fetch_api(session, url, ip, "abuseipdb")


async def query_shodan(session, ip: str) -> dict:
    url = f"http://localhost:5000/shodan/{ip}"
    return await fetch_api(session, url, ip, "shodan")


async def run_nmap(ip: str) -> str:
    if not ip:
        raise ValueError("No IP present")

    process = await asyncio.create_subprocess_exec(
        "nmap",
        "-p", "22,80",
        ip,
        "-oX", "-",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    stdout, stderr = await process.communicate()

    if process.returncode != 0:
        raise RuntimeError(
            f"Nmap failed: {stderr.decode()}"
        )

    return stdout.decode()


def parse_nmap_xml(xml_data: str) -> list:
    root = ET.fromstring(xml_data)

    open_ports = []

    for port in root.findall(".//host/ports/port"):
        port_id = int(port.get("portid"))
        state_element = port.find("state")

        if state_element is not None:
            state = state_element.get("state")

            if state == "open":
                open_ports.append(port_id)

    return open_ports


class TargetDossier:
    def __init__(self,
                 ip="",
                 vt_data=None,
                 abuse_data=None,
                 nmap_ports=None,
                 shodan_data=None):
        self.ip = ip
        self.vt_data = vt_data if vt_data is not None else {}
        self.abuse_data = abuse_data if abuse_data is not None else {}
        self.nmap_ports = nmap_ports if nmap_ports is not None else []
        self.shodan_data = shodan_data if shodan_data is not None else {}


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


async def fetch_api(session, url, ip, service):
    cache_hit, cached_data = get_cached_data(ip, service)

    if cache_hit:
        print(f"[CACHE HIT] {service} - {ip}")
        return cached_data

    try:
        async with session.get(url, timeout=5) as response:

            if response.status != 200:
                print(f"[ERROR] {service}: HTTP {response.status}")
                return {"error": "Unavailable"}

            data = await response.json()

            # Save API response in cache
            cache = load_cache()

            if ip not in cache:
                cache[ip] = {}

            cache[ip][service] = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "data": data
            }

            save_cache(cache)
            return data

    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
        return {"error": f"{err}"}


if __name__ == "__main__":
    asyncio.run(main())
