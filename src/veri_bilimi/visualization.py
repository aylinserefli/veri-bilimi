from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from veri_bilimi.data_loader import load_data


def run_visualization():
    df = load_data()

    output_dir = Path("reports/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    sns.set_theme(style="whitegrid")

    # 1. Genel iptal dagilimi
    plt.figure(figsize=(8, 5))
    sns.countplot(data=df, x="is_canceled")
    plt.title("Reservation Cancellation Distribution")
    plt.xlabel("Cancellation Status")
    plt.ylabel("Reservation Count")
    plt.xticks([0, 1], ["Not Canceled", "Canceled"])
    plt.tight_layout()
    plt.savefig(output_dir / "01_cancellation.png", dpi=150)
    plt.close()

    # 2. Otel turune gore iptal orani
    hotel_rates = df.groupby("hotel")["is_canceled"].mean() * 100

    plt.figure(figsize=(8, 5))
    hotel_rates.plot(kind="bar")
    plt.title("Cancellation Rate by Hotel Type")
    plt.xlabel("Hotel Type")
    plt.ylabel("Cancellation Rate (%)")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(output_dir / "02_hotel_type.png", dpi=150)
    plt.close()

    # 3. Lead time ve iptal iliskisi
    plt.figure(figsize=(8, 5))
    sns.boxplot(data=df, x="is_canceled", y="lead_time")
    plt.title("Lead Time by Cancellation Status")
    plt.xlabel("Cancellation Status")
    plt.ylabel("Lead Time (Days)")
    plt.xticks([0, 1], ["Not Canceled", "Canceled"])
    plt.tight_layout()
    plt.savefig(output_dir / "03_lead_time.png", dpi=150)
    plt.close()

    # 4. Aylara gore rezervasyon sayisi
    df["arrival_date"] = pd.to_datetime(df["arrival_date"])
    df["arrival_month"] = df["arrival_date"].dt.month

    monthly_bookings = df.groupby("arrival_month").size()

    plt.figure(figsize=(10, 5))
    monthly_bookings.plot(kind="bar")
    plt.title("Monthly Reservation Distribution")
    plt.xlabel("Arrival Month")
    plt.ylabel("Reservation Count")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(output_dir / "04_monthly_bookings.png", dpi=150)
    plt.close()

    # 5. Depozito turune gore iptal orani
    deposit_rates = df.groupby("deposit_type")["is_canceled"].mean() * 100

    plt.figure(figsize=(8, 5))
    deposit_rates.plot(kind="bar")
    plt.title("Cancellation Rate by Deposit Type")
    plt.xlabel("Deposit Type")
    plt.ylabel("Cancellation Rate (%)")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(output_dir / "05_deposit_type.png", dpi=150)
    plt.close()

    # 6. Sayisal degiskenlerin korelasyonu
    numeric_df = df.select_dtypes(include="number")
    numeric_df = numeric_df.drop(columns=["id", "agent", "arrival_month"])

    plt.figure(figsize=(16, 12))
    sns.heatmap(
        numeric_df.corr(),
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
    )
    plt.title("Correlation Matrix")
    plt.tight_layout()
    plt.savefig(output_dir / "06_correlation.png", dpi=150)
    plt.close()

    print("6 grafik basariyla olusturuldu.")
    print("Kayit konumu:", output_dir.resolve())


if __name__ == "__main__":
    run_visualization()
