import os

import pandas as pd
import requests

BASE_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

def load_data_from_api():
    all_bookings = []
    limit = 1000
    offset = 0

    while True:
        response = requests.get(
            f"{BASE_URL}/bookings",
            params={
                "limit": limit,
                "offset": offset,
            },
            timeout=30,
        )

        response.raise_for_status()

        result = response.json()
        bookings = result["data"]

        if not bookings:
            break

        all_bookings.extend(bookings)
        offset += len(bookings)

        print(f"Alinan kayit sayisi: {len(all_bookings)}")

        if len(bookings) < limit:
            break

    return pd.DataFrame(all_bookings)


if __name__ == "__main__":
    df = load_data_from_api()

    print("\nIlk 5 kayit:")
    print(df.head())

    print("\nVeri setinin boyutu:")
    print(df.shape)

    print("\nEksik deger sayisi:")
    print(df.isnull().sum().sum())

    print("\nTekrarlanan ID sayisi:")
    print(df["id"].duplicated().sum())
