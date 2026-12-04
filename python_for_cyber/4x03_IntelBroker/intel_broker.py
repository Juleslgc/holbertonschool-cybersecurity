#!/usr/bin/env python3

import requests


def query_virustotal(ip: str) -> dict:
    try:
        if not ip:
            return {"[Error]": "No IP present"}
        response = requests.get(ip, timeout=5)

        if response.status_code == 200:
            playload = response.json()
            if isinstance(playload, dict):
                return playload
            return {"[Error]":
                    "The server returned JSON that is not an object."}
        return {"[Error]": f"HTTP status: {response.status_code}"}

    except requests.exceptions.ConnectionError as err:
        return {"[Error]": f"Connection error: {err}"}


if __name__ == "__main__":
    mock_url = "http://localhost:5000/virustotal/8.8.8.8"
    print(query_virustotal(mock_url))
