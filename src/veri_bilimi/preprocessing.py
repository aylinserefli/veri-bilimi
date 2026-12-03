from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from veri_bilimi.api_client import load_data_from_api
from veri_bilimi.feature_engineering import create_features

TARGET = "is_canceled"

NUMERIC_FEATURES = [
    "lead_time",
    "adults",
    "children",
    "babies",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "is_repeated_guest",
    "total_guests",
    "total_nights",
    "is_family",
]

CATEGORICAL_FEATURES = [
    "hotel",
    "meal",
    "country",
    "market_segment",
    "distribution_channel",
    "reserved_room_type",
    "arrival_month",
]

FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def prepare_data():
    df = load_data_from_api()
    df = create_features(df)

    # Gecersiz negatif degerleri kontrol et
    df = df[
        (df["lead_time"] >= 0) & (df["total_guests"] > 0) & (df["total_nights"] >= 0)
    ].copy()

    X = df[FEATURES].copy()
    y = df[TARGET].astype(int)

    return X, y


def split_data(X, y):
    return train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )


def create_preprocessor():
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                StandardScaler(),
                NUMERIC_FEATURES,
            ),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES,
            ),
        ]
    )

    return preprocessor


if __name__ == "__main__":
    print("Makine ogrenmesi icin veri hazirlaniyor.")

    X, y = prepare_data()

    X_train, X_test, y_train, y_test = split_data(X, y)

    print("\nToplam veri boyutu:", X.shape)
    print("Egitim verisi:", X_train.shape)
    print("Test verisi:", X_test.shape)

    print("\nKullanilan ozellikler:")
    print(FEATURES)

    print("\nHedef degisken dagilimi:")
    print(y.value_counts())

    print("\nEgitim verisi sinif dagilimi:")
    print(y_train.value_counts(normalize=True))

    print("\nTest verisi sinif dagilimi:")
    print(y_test.value_counts(normalize=True))

    print("\nEksik deger sayisi:")
    print(X.isnull().sum().sum())

    print("\nVeri hazirlama tamamlandi.")
