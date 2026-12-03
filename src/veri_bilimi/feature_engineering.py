import pandas as pd
import requests

from veri_bilimi.api_client import BASE_URL, load_data_from_api


def create_features(df):
    df = df.copy()

    df["arrival_date"] = pd.to_datetime(df["arrival_date"])

    df["total_guests"] = df["adults"] + df["children"] + df["babies"]

    df["total_nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]

    df["arrival_month"] = df["arrival_date"].dt.month
    df["arrival_year"] = df["arrival_date"].dt.year

    df["is_family"] = ((df["children"] > 0) | (df["babies"] > 0)).astype(int)

    return df


def save_processed_data(df):
    columns = [
        "id",
        "total_guests",
        "total_nights",
        "arrival_month",
        "arrival_year",
        "is_family",
    ]

    processed = df[columns].copy()
    processed = processed.rename(columns={"id": "booking_id"})

    records = processed.to_dict(orient="records")

    batch_size = 1000
    saved_count = 0

    with requests.Session() as session:
        for start in range(0, len(records), batch_size):
            batch = records[start : start + batch_size]

            response = session.post(
                f"{BASE_URL}/bookings/processed",
                json=batch,
                timeout=60,
            )

            response.raise_for_status()

            saved_count += response.json()["count"]

            print(f"Kaydedilen kayit sayisi: {saved_count}")

    return saved_count


if __name__ == "__main__":
    print("Veri isleme baslatildi.", flush=True)

    df = load_data_from_api()
    df = create_features(df)

    print("\nYeni veri setinin boyutu:")
    print(df.shape)

    print("\nOlusturulan yeni ozellikler:")
    print(
        df[
            [
                "total_guests",
                "total_nights",
                "arrival_month",
                "arrival_year",
                "is_family",
            ]
        ].head()
    )

    saved_count = save_processed_data(df)

    print(f"\nToplam kaydedilen kayit: {saved_count}")
    print("Islem tamamlandi.")
