from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

from veri_bilimi.api_client import BASE_URL, load_data_from_api

PROJECT_DIR = Path(__file__).resolve().parent
FIGURES_DIR = PROJECT_DIR / "reports" / "figures"

st.set_page_config(
    page_title="Hotel Analytics",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

COLORS = ["#3182BD", "#E67E22"]


# API BAGLANTISI


def api_get(endpoint, params=None):
    response = requests.get(
        f"{BASE_URL}{endpoint}",
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def api_post(endpoint, data):
    response = requests.post(
        f"{BASE_URL}{endpoint}",
        json=data,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=1800, show_spinner=False)
def get_bookings():
    df = load_data_from_api()

    df["arrival_date"] = pd.to_datetime(df["arrival_date"])

    df["arrival_month"] = df["arrival_date"].dt.month

    df["status"] = df["is_canceled"].map({0: "Iptal edilmedi", 1: "Iptal edildi"})

    return df


def show_image(filename):
    path = FIGURES_DIR / filename

    if path.exists():
        st.image(str(path))


# SOL MENU

st.sidebar.title("Hotel Analytics")
st.sidebar.caption("Booking Cancellation Prediction")

page = st.sidebar.radio(
    "Navigasyon",
    [
        "Genel Bakis",
        "Veri Analizi",
        "Rezervasyonlar",
        "Model Performansi",
        "Iptal Tahmini",
        "Tahmin Gecmisi",
    ],
)

st.sidebar.divider()

try:
    health = api_get("/health")

    if health.get("status") == "ok":
        st.sidebar.success("API aktif")

except requests.RequestException:
    st.sidebar.error("API baglantisi yok")
    st.error("FastAPI sunucusunu kontrol edin.")
    st.stop()


if st.sidebar.button("Verileri Yenile"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.caption("Python | PostgreSQL | FastAPI | Scikit-learn")


# 1. GENEL BAKIS


def dashboard_page():
    st.title("Rezervasyon Dashboard")
    st.caption("Otel rezervasyonlarinin genel analizi")

    with st.spinner("Rezervasyon verileri aliniyor..."):
        df = get_bookings()

    total = len(df)
    canceled = int(df["is_canceled"].sum())
    not_canceled = total - canceled
    cancellation_rate = df["is_canceled"].mean() * 100

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Toplam Rezervasyon", f"{total:,}")
    c2.metric("Iptal Edilen", f"{canceled:,}")
    c3.metric("Iptal Edilmeyen", f"{not_canceled:,}")
    c4.metric("Iptal Orani", f"%{cancellation_rate:.2f}")

    st.divider()

    left, right = st.columns(2)

    with left:
        status_counts = (
            df["status"].value_counts().rename_axis("status").reset_index(name="count")
        )

        fig = px.pie(
            status_counts,
            names="status",
            values="count",
            hole=0.55,
            title="Rezervasyon Durumlari",
            color_discrete_sequence=COLORS,
        )

        st.plotly_chart(fig)

    with right:
        hotel_rates = (
            df.groupby("hotel")["is_canceled"]
            .mean()
            .mul(100)
            .reset_index(name="cancellation_rate")
        )

        fig = px.bar(
            hotel_rates,
            x="hotel",
            y="cancellation_rate",
            color="hotel",
            title="Otel Turune Gore Iptal Orani (%)",
            color_discrete_sequence=COLORS,
        )

        st.plotly_chart(fig)

    monthly = df.groupby("arrival_month").size().reset_index(name="bookings")

    fig = px.bar(
        monthly,
        x="arrival_month",
        y="bookings",
        title="Aylara Gore Rezervasyon Sayisi",
        color_discrete_sequence=[COLORS[0]],
    )

    st.plotly_chart(fig)

    st.caption("Aylik toplamlar farkli yillarin rezervasyonlarini birlikte gosterir.")
    st.caption("Temmuz ve Agustos 3 yili, diger aylar 2 yili kapsar.")


# 2. VERI ANALIZI


def analysis_page():
    st.title("Kesifsel Veri Analizi")
    st.caption("Interaktif rezervasyon analizleri")

    with st.spinner("Veriler hazirlaniyor..."):
        df = get_bookings()

    hotels = st.multiselect(
        "Otel Turu",
        options=sorted(df["hotel"].unique()),
        default=sorted(df["hotel"].unique()),
    )

    filtered = df[df["hotel"].isin(hotels)]

    if filtered.empty:
        st.warning("Lutfen en az bir otel secin.")
        return

    c1, c2 = st.columns(2)

    with c1:
        fig = px.box(
            filtered,
            x="status",
            y="lead_time",
            color="status",
            title="Lead Time ve Iptal Durumu",
            color_discrete_sequence=COLORS,
        )

        st.plotly_chart(fig)

    with c2:
        deposit = (
            filtered.groupby("deposit_type")["is_canceled"]
            .mean()
            .mul(100)
            .reset_index(name="rate")
        )

        fig = px.bar(
            deposit,
            x="deposit_type",
            y="rate",
            title="Depozito Turune Gore Iptal Orani (%)",
            color="deposit_type",
        )

        st.plotly_chart(fig)

    countries = (
        filtered["country"]
        .value_counts()
        .head(10)
        .rename_axis("country")
        .reset_index(name="bookings")
    )

    fig = px.bar(
        countries,
        x="country",
        y="bookings",
        title="En Fazla Rezervasyon Yapan 10 Ulke",
        color_discrete_sequence=[COLORS[0]],
    )

    st.plotly_chart(fig)

    customer = (
        filtered.groupby("customer_type")["is_canceled"]
        .mean()
        .mul(100)
        .reset_index(name="rate")
    )

    fig = px.bar(
        customer,
        x="customer_type",
        y="rate",
        title="Musteri Turune Gore Iptal Orani (%)",
        color="customer_type",
    )

    st.plotly_chart(fig)

    st.subheader("Korelasyon Matrisi")

    numeric = filtered.select_dtypes(include="number")

    numeric = numeric.drop(
        columns=["id", "agent", "arrival_month"],
        errors="ignore",
    )

    fig = px.imshow(
        numeric.corr(),
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
    )

    fig.update_layout(height=650)

    st.plotly_chart(fig)


# 3. REZERVASYONLAR


def bookings_page():
    st.title("Rezervasyonlar")

    with st.spinner("Rezervasyonlar aliniyor..."):
        df = get_bookings()

    c1, c2, c3 = st.columns(3)

    with c1:
        hotel = st.selectbox(
            "Otel",
            ["Tum Oteller"] + sorted(df["hotel"].unique().tolist()),
        )

    with c2:
        status = st.selectbox(
            "Rezervasyon Durumu",
            [
                "Tumu",
                "Iptal Edildi",
                "Iptal Edilmedi",
            ],
        )

    with c3:
        country = st.selectbox(
            "Ulke",
            ["Tum Ulkeler"] + sorted(df["country"].unique().tolist()),
        )

    filtered = df.copy()

    if hotel != "Tum Oteller":
        filtered = filtered[filtered["hotel"] == hotel]

    if status == "Iptal Edildi":
        filtered = filtered[filtered["is_canceled"] == 1]

    if status == "Iptal Edilmedi":
        filtered = filtered[filtered["is_canceled"] == 0]

    if country != "Tum Ulkeler":
        filtered = filtered[filtered["country"] == country]

    search = st.text_input("Rezervasyon ID ile ara")

    if search.strip():
        filtered = filtered[filtered["id"].astype(str) == search.strip()]

    st.metric("Filtrelenen Rezervasyon", len(filtered))

    page_size = 100

    max_page = max(
        1,
        (len(filtered) + page_size - 1) // page_size,
    )

    page_number = st.number_input(
        "Sayfa",
        min_value=1,
        max_value=max_page,
        value=1,
        step=1,
    )

    start = (page_number - 1) * page_size

    st.dataframe(
        filtered.iloc[start : start + page_size],
        hide_index=True,
        height=450,
    )

    st.caption(f"Sayfa {page_number} / {max_page}")

    st.download_button(
        label="Filtrelenen Verileri CSV Indir",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_bookings.csv",
        mime="text/csv",
    )


# 4. MODEL PERFORMANSI


def models_page():
    st.title("Makine Ogrenmesi Performansi")

    metadata = api_get("/models")
    metrics = metadata["test_metrics"]

    st.success(f"Secilen Model: {metadata['best_model']}")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Accuracy", f"{metrics['accuracy']:.2%}")
    c2.metric("Precision", f"{metrics['precision']:.2%}")
    c3.metric("Recall", f"{metrics['recall']:.2%}")
    c4.metric("F1-Score", f"{metrics['f1_score']:.2%}")
    c5.metric("ROC-AUC", f"{metrics['roc_auc']:.2%}")

    st.divider()

    st.subheader("Model Karsilastirmasi")

    comparison = pd.DataFrame(metadata["validation_results"])

    st.dataframe(
        comparison.style.format(
            {
                "accuracy": "{:.2%}",
                "precision": "{:.2%}",
                "recall": "{:.2%}",
                "f1_score": "{:.2%}",
                "roc_auc": "{:.2%}",
            }
        ),
        hide_index=True,
    )

    fig = px.bar(
        comparison,
        x="model",
        y=[
            "accuracy",
            "precision",
            "recall",
            "f1_score",
            "roc_auc",
        ],
        barmode="group",
        title="Validation Performans Karsilastirmasi",
    )

    st.plotly_chart(fig)

    st.subheader("Confusion Matrix")

    c1, c2 = st.columns(2)

    with c1:
        show_image("confusion_matrix_logistic_regression_validation.png")

    with c2:
        show_image("confusion_matrix_random_forest_validation.png")

    st.subheader("Nihai Test Sonucu")

    model_filename = metadata["best_model"].lower().replace(" ", "_")

    show_image(f"confusion_matrix_{model_filename}_test.png")

    st.info(
        "Model gecmis rezervasyon verileriyle egitilmistir. "
        "Tahminler kesin sonuc degildir."
    )
    st.warning(
        "Veride birebir tekrar eden kayitlar vardir. "
        "Bu nedenle test skorlari gercekten biraz iyimser olabilir."
    )


# 5. IPTAL TAHMINI


def prediction_page():
    st.title("Rezervasyon Iptal Tahmini")

    st.caption("Yeni rezervasyon bilgilerini girerek iptal riskini hesaplayin.")

    with st.spinner("Rezervasyon secenekleri hazirlaniyor..."):
        df = get_bookings()

    def options(column):
        return sorted(df[column].dropna().astype(str).unique().tolist())

    with st.form("prediction_form"):
        st.subheader("Rezervasyon Bilgileri")

        c1, c2 = st.columns(2)

        with c1:
            hotel = st.selectbox("Otel Turu", options("hotel"))

            lead_time = st.number_input(
                "Rezervasyon ile Varis Arasindaki Gun",
                min_value=0,
                value=30,
            )

            arrival_date = st.date_input(
                "Varis Tarihi",
                value=date.today(),
            )

            adults = st.number_input(
                "Yetiskin Sayisi",
                min_value=1,
                value=2,
            )

            children = st.number_input(
                "Cocuk Sayisi",
                min_value=0,
                value=0,
            )

            babies = st.number_input(
                "Bebek Sayisi",
                min_value=0,
                value=0,
            )

            country = st.selectbox(
                "Ulke Kodu",
                options("country"),
            )

            meal = st.selectbox(
                "Yemek Paketi",
                options("meal"),
            )

        with c2:
            weekend_nights = st.number_input(
                "Hafta Sonu Gece Sayisi",
                min_value=0,
                value=2,
            )

            week_nights = st.number_input(
                "Hafta Ici Gece Sayisi",
                min_value=0,
                value=3,
            )

            previous_cancellations = st.number_input(
                "Onceki Iptal Sayisi",
                min_value=0,
                value=0,
            )

            previous_not_canceled = st.number_input(
                "Onceki Iptal Edilmeyen Rezervasyonlar",
                min_value=0,
                value=0,
            )

            repeated_guest = st.selectbox(
                "Tekrar Gelen Musteri",
                ["Hayir", "Evet"],
            )

            market_segment = st.selectbox(
                "Pazar Segmenti",
                options("market_segment"),
            )

            distribution_channel = st.selectbox(
                "Dagitim Kanali",
                options("distribution_channel"),
            )

            room_type = st.selectbox(
                "Oda Turu",
                options("reserved_room_type"),
            )

        submitted = st.form_submit_button(
            "Iptal Riskini Hesapla",
            type="primary",
        )

    if submitted:
        payload = {
            "hotel": hotel,
            "lead_time": int(lead_time),
            "adults": int(adults),
            "children": int(children),
            "babies": int(babies),
            "stays_in_weekend_nights": int(weekend_nights),
            "stays_in_week_nights": int(week_nights),
            "arrival_date": arrival_date.isoformat(),
            "previous_cancellations": int(previous_cancellations),
            "previous_bookings_not_canceled": int(previous_not_canceled),
            "is_repeated_guest": int(repeated_guest == "Evet"),
            "meal": meal,
            "country": country,
            "market_segment": market_segment,
            "distribution_channel": distribution_channel,
            "reserved_room_type": room_type,
        }

        with st.spinner("Tahmin hesaplaniyor..."):
            result = api_post("/predict", payload)

        probability = result["cancellation_probability"]

        st.divider()
        st.subheader("Tahmin Sonucu")

        c1, c2, c3 = st.columns(3)

        c1.metric("Iptal Olasiligi", f"{probability:.2%}")
        c2.metric("Risk Seviyesi", result["risk_level"])
        c3.metric("Model", result["model"])

        st.progress(float(probability))

        if result["prediction"] == 1:
            st.error("Rezervasyonun iptal edilmesi bekleniyor.")
        else:
            st.success("Rezervasyonun iptal edilmesi beklenmiyor.")

        st.caption("Bu sonuc model tahminidir, kesin bilgi degildir.")

        st.info(f"Tahmin PostgreSQL'e kaydedildi. Tahmin ID: {result['prediction_id']}")


# 6. TAHMIN GECMISI


def history_page():
    st.title("Tahmin Gecmisi")

    limit = st.selectbox(
        "Gosterilecek Kayit Sayisi",
        [10, 20, 50, 100],
        index=1,
    )

    result = api_get(
        "/predictions",
        params={"limit": limit},
    )

    if not result["data"]:
        st.info("Henuz kaydedilmis tahmin bulunmuyor.")
        return

    df = pd.json_normalize(result["data"])

    df["cancellation_probability"] = (df["cancellation_probability"] * 100).round(2)

    df["prediction"] = df["prediction"].map(
        {0: "Iptal beklenmiyor", 1: "Iptal edilebilir"}
    )

    st.metric("Gosterilen Tahmin", len(df))

    columns = [
        "prediction_id",
        "model_name",
        "input_data.hotel",
        "input_data.country",
        "prediction",
        "cancellation_probability",
        "created_at",
    ]

    available = [column for column in columns if column in df.columns]

    st.dataframe(
        df[available],
        hide_index=True,
    )

    with st.expander("Tum Tahmin Detaylari"):
        st.dataframe(df, hide_index=True)


# SAYFA YONLENDIRME

pages = {
    "Genel Bakis": dashboard_page,
    "Veri Analizi": analysis_page,
    "Rezervasyonlar": bookings_page,
    "Model Performansi": models_page,
    "Iptal Tahmini": prediction_page,
    "Tahmin Gecmisi": history_page,
}

try:
    pages[page]()

except requests.RequestException as error:
    st.error(f"API istegi basarisiz: {error}")
    st.info("FastAPI ve PostgreSQL baglantisini kontrol edin.")

except Exception as error:  # noqa: BLE001
    st.error(f"Islem sirasinda hata olustu: {error}")
