#!/usr/bin/env python3
"""
gen_data.py

Generate fake user-level data for fraud detection.

- Platforms: Android / iOS
- Android versions: 10, 11, 12, 12L, 13, 14, 15, 16
- iOS versions: 13, 14, 15, 16, 17, 18, 26
- UA channels: Organic / Paid
- Countries: ISO-3166-1 alpha-2 (via pycountry; fallback list if pycountry not installed)
- Label: is_fraud is random (coin toss)

Usage:
  python gen_data.py --out fake_users.csv --n 5000 --seed 42
"""
import csv
import random
import argparse
from typing import Dict, List

PLATFORMS = ["Android", "iOS"]
ANDROID_VERSIONS = ["10", "11", "12", "12L", "13", "14", "15", "16"]
IOS_VERSIONS = ["13", "14", "15", "16", "17", "18", "26"]
UA_CHANNELS = ["Organic", "Paid"]

# Countries (ISO-2)
try:
    import pycountry
    COUNTRIES: List[str] = [c.alpha_2 for c in pycountry.countries]
except Exception:
    COUNTRIES = [
        "US","CA","GB","FR","DE","IN","VN","ID","BR","MX",
        "JP","KR","SG","AU","NZ","RU","ZA","EG","TR","NL"
    ]

def generate_row(rng: random.Random) -> Dict[str, object]:
    platform = rng.choice(PLATFORMS)
    os_version = rng.choice(ANDROID_VERSIONS if platform == "Android" else IOS_VERSIONS)
    ua_channel = rng.choice(UA_CHANNELS)
    country = rng.choice(COUNTRIES)

    # Random label (coin toss); use --fraud-rate to bias if desired
    is_fraud = rng.choice([0, 1])

    return {
        "platform": platform,
        "os_version": os_version,
        "ua_channel": ua_channel,
        "country": country,
        "is_fraud": is_fraud,
    }

def generate_csv(path: str, n: int, seed: int) -> None:
    rng = random.Random(seed)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "platform","os_version","ua_channel","country","is_fraud"
            ],
        )
        writer.writeheader()
        for _ in range(n):
            writer.writerow(generate_row(rng))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="fake_users.csv", help="Output CSV path")
    p.add_argument("--n", type=int, default=5000, help="Rows to generate")
    p.add_argument("--seed", type=int, default=42, help="Random seed")
    args = p.parse_args()

    generate_csv(args.out, args.n, args.seed)
    print(f"Wrote {args.n} rows to {args.out} "
          f"(countries={len(COUNTRIES)}, platforms={PLATFORMS}, ua={UA_CHANNELS})")
