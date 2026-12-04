#!/usr/bin/env python3

import json


def save_report(results: list, filename: str):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print(f"Results saved to {filename}")
