import pandas as pd
import pytest
from pydantic import ValidationError

from veri_bilimi.feature_engineering import create_features
from veri_bilimi.schemas import PredictionRequest


def valid_request(**changes):
    data = {
        "hotel": "City Hotel",
        "lead_time": 30,
        "adults": 2,
        "children": 0,
        "babies": 0,
        "stays_in_weekend_nights": 1,
        "stays_in_week_nights": 2,
        "arrival_date": "2026-12-20",
        "previous_cancellations": 0,
        "previous_bookings_not_canceled": 0,
        "is_repeated_guest": 0,
        "meal": "BB",
        "country": "PRT",
        "market_segment": "Online TA",
        "distribution_channel": "TA/TO",
        "reserved_room_type": "A",
    }
    data.update(changes)
    return data


def test_create_features():
    df = pd.DataFrame(
        {
            "arrival_date": ["2026-12-20"],
            "adults": [2],
            "children": [1],
            "babies": [0],
            "stays_in_weekend_nights": [1],
            "stays_in_week_nights": [2],
        }
    )
    row = create_features(df).iloc[0]

    assert row["total_guests"] == 3
    assert row["total_nights"] == 3
    assert row["arrival_month"] == 12
    assert row["is_family"] == 1


def test_valid_request_is_accepted():
    assert PredictionRequest(**valid_request()).adults == 2


def test_zero_adults_is_rejected():
    with pytest.raises(ValidationError):
        PredictionRequest(**valid_request(adults=0))


def test_unknown_hotel_is_rejected():
    with pytest.raises(ValidationError):
        PredictionRequest(**valid_request(hotel="xyz"))
