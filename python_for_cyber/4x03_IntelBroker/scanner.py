#!/usr/bin/env python3

import xml.etree.ElementTree as ET
import asyncio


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
