#!/usr/bin/env python3

import requests
import subprocess
import xml.etree.ElementTree as ET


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


if __name__ == "__main__":
    print(query_virustotal("1.2.3.4"))
    print(query_abuseipdb("1.2.3.4"))
    print(run_nmap("1.2.3.4"))
    xml_data = run_nmap("1.2.3.4")
    print(parse_nmap_xml(xml_data))
