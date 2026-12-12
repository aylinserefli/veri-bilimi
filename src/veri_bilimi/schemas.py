from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class ProcessedBooking(BaseModel):
    booking_id: int = Field(gt=0)
    total_guests: int = Field(ge=0)
    total_nights: int = Field(ge=0)
    arrival_month: int = Field(ge=1, le=12)
    arrival_year: int = Field(ge=1900, le=2100)
    is_family: int = Field(ge=0, le=1)


class PredictionRequest(BaseModel):
    hotel: Literal["City Hotel", "Resort Hotel"]
    lead_time: int = Field(ge=0)

    adults: int = Field(ge=1)
    children: int = Field(ge=0)
    babies: int = Field(ge=0)

    stays_in_weekend_nights: int = Field(ge=0)
    stays_in_week_nights: int = Field(ge=0)

    arrival_date: date

    previous_cancellations: int = Field(ge=0)
    previous_bookings_not_canceled: int = Field(ge=0)

    is_repeated_guest: int = Field(ge=0, le=1)

    meal: Literal["BB", "FB", "HB", "SC", "Undefined"]
    country: str = Field(min_length=2, max_length=3)
    market_segment: Literal[
        "Aviation",
        "Complementary",
        "Corporate",
        "Direct",
        "Groups",
        "Offline TA/TO",
        "Online TA",
        "Undefined",
    ]
    distribution_channel: Literal[
        "Corporate",
        "Direct",
        "GDS",
        "TA/TO",
        "Undefined",
    ]
    reserved_room_type: Literal["A", "B", "C", "D", "E", "F", "G", "H", "L", "P"]
