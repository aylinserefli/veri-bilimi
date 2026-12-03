import pandas as pd

from veri_bilimi.data_loader import load_data


def run_eda():
    df = load_data()

    # 1. Genel veri bilgileri
    print("\n--- GENEL VERI BILGILERI ---")
    print("Rezervasyon sayisi:", len(df))
    print("Sutun sayisi:", len(df.columns))
    print("Eksik deger:", df.isnull().sum().sum())
    print("Tekrarlanan ID:", df["id"].duplicated().sum())

    # 2. Sayisal verilerin istatistikleri
    print("\n--- SAYISAL ISTATISTIKLER ---")
    print(df.describe().round(2).to_string())

    # 3. Genel iptal orani
    print("\n--- GENEL IPTAL ORANI ---")
    print(df["is_canceled"].value_counts())
    print("Iptal orani (%):", round(df["is_canceled"].mean() * 100, 2))

    # 4. Otel turune gore iptal orani
    print("\n--- OTEL TURUNE GORE IPTAL ORANI (%) ---")
    print(df.groupby("hotel")["is_canceled"].mean().mul(100).round(2))

    # 5. Iptal durumuna gore ortalama bekleme suresi
    print("\n--- ORTALAMA LEAD TIME ---")
    print(df.groupby("is_canceled")["lead_time"].mean().round(2))

    # 6. Depozito turune gore iptal orani
    print("\n--- DEPOZITO TURUNE GORE IPTAL ORANI (%) ---")
    print(df.groupby("deposit_type")["is_canceled"].mean().mul(100).round(2))

    # 7. En fazla rezervasyon gelen 10 ulke
    print("\n--- EN FAZLA REZERVASYON GELEN ULKELER ---")
    print(df["country"].value_counts().head(10))

    # 8. Aylara gore rezervasyon sayisi
    df["arrival_date"] = pd.to_datetime(df["arrival_date"])
    df["arrival_month"] = df["arrival_date"].dt.month

    print("\n--- AYLARA GORE REZERVASYON SAYISI ---")
    print(df.groupby("arrival_month").size())

    # 9. Musteri turune gore iptal orani
    print("\n--- MUSTERI TURUNE GORE IPTAL ORANI (%) ---")
    print(df.groupby("customer_type")["is_canceled"].mean().mul(100).round(2))

    # 10. Anormal deger kontrolleri
    print("\n--- ANORMAL DEGER KONTROLLERI ---")
    print("Negatif fiyat:", (df["adr"] < 0).sum())
    print("Negatif lead time:", (df["lead_time"] < 0).sum())
    print("Negatif yetiskin sayisi:", (df["adults"] < 0).sum())


if __name__ == "__main__":
    run_eda()
