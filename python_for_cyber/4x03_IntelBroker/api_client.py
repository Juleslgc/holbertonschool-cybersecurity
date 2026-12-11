#!/usr/bin/env python3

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
