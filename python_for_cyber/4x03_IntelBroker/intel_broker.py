#!/usr/bin/env python3

import requests
import subprocess
import xml.etree.ElementTree as ET
import argparse


def query_virustotal(ip: str) -> dict:
    try:
        if not ip:
            return {"error": "No IP present"}
        response = requests.get(
            f"http://localhost:5000/virustotal/{ip}",
            timeout=5)

        if response.status_code == 200:
            playload = response.json()
            return playload

        return {"error": f"HTTP status: {response.status_code}"}

    except requests.exceptions.ConnectionError as err:
        return {"error": f"Connection error: {err}"}


def query_abuseipdb(ip: str) -> dict:
    try:
        if not ip:
            return {"error": "No IP present"}
        response = requests.get(
            f"http://localhost:5000/abuseipdb/{ip}",
            timeout=5)

        if response.status_code == 200:
            playload = response.json()
            return playload

        return {"error": f"HTTP status: {response.status_code}"}

    except requests.exceptions.ConnectionError as err:
        return {"error": f"Connection error: {err}"}


def run_nmap(ip: str) -> str:
    if not ip:
        return {"error": "No IP present"}

    result = subprocess.run(
        ["nmap", "-p", "22,80", ip, "-oX", "-"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Nmap failed: {result.stderr}"
        )

    return result.stdout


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
                 nmap_ports=None):
        self.ip = ip
        self.vt_data = vt_data if vt_data is not None else {}
        self.abuse_data = abuse_data if abuse_data is not None else {}
        self.nmap_ports = nmap_ports if nmap_ports is not None else []


def main():
    parser = argparse.ArgumentParser(
        description="Intel Broker - Target Dossier"
    )

    parser.add_argument(
        "ip",
        help="Target IP address"
        )
    args = parser.parse_args()

    dossier = TargetDossier(ip=args.ip)

    # VirusTotal
    dossier.vt_data = query_virustotal(dossier.ip)

    # AbuseIPDB
    dossier.abuse_data = query_abuseipdb(dossier.ip)

    # Nmap
    xml_data = run_nmap(dossier.ip)
    dossier.nmap_ports = parse_nmap_xml(xml_data)

    # Summary
    print("\n===== TARGET DOSSIER =====")
    print("IP:", dossier.ip)
    print("VirusTotal:", dossier.vt_data)
    print("AbuseIPDB:", dossier.abuse_data)
    print("Open ports:", dossier.nmap_ports)
    print("===========================")


if __name__ == "__main__":
    main()
