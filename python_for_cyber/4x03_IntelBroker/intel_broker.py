#!/usr/bin/env python3

import requests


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


if __name__ == "__main__":
    print(query_virustotal("1.2.3.4"))
    print(query_abuseipdb("1.2.3.4"))
