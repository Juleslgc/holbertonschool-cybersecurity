#!/usr/bin/env python3

import requests


def query_virustotal(ip: str) -> dict:
    try:
        if not ip:
            return {}
        response = requests.get(ip, timeout=5)

        if response.status_code == 200:
            playload = response.json()
            if isinstance(playload, dict):
                return playload
            return {}
        return {}

    except requests.exceptions.ConnectionError as err:
        return {}


if __name__ == "__main__":
    mock_url = "http://localhost:5000/virustotal/8.8.8.8"
    print(query_virustotal(mock_url))
