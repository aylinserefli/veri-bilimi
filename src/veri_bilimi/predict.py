import hashlib
import json
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from veri_bilimi.feature_engineering import create_features
from veri_bilimi.preprocessing import FEATURES

PROJECT_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = PROJECT_DIR / "models" / "best_model.joblib"
METADATA_PATH = PROJECT_DIR / "models" / "model_metadata.json"


@lru_cache(maxsize=1)
def load_model():
    model = joblib.load(MODEL_PATH)

    with METADATA_PATH.open(encoding="utf-8") as file:
        metadata = json.load(file)

    with MODEL_PATH.open("rb") as file:
        model_key = hashlib.file_digest(file, "sha256").hexdigest()

    return model, metadata, model_key


def predict_booking(booking_data):
    model, metadata, model_key = load_model()

    df = pd.DataFrame([booking_data])

    df = create_features(df)

    X = df[FEATURES]

    prediction = int(model.predict(X)[0])

    probability = float(model.predict_proba(X)[0][1])

    if probability >= 0.70:
        risk_level = "Yuksek"
    elif probability >= 0.30:
        risk_level = "Orta"
    else:
        risk_level = "Dusuk"

    return {
        "model_key": model_key,
        "model": metadata["best_model"],
        "prediction": prediction,
        "cancellation_probability": probability,
        "risk_level": risk_level,
        "result": ("Iptal edilebilir" if prediction == 1 else "Iptal beklenmiyor"),
    }
