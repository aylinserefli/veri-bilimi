from datetime import date

from pydantic import BaseModel, Field


class ProcessedBooking(BaseModel):
    booking_id: int = Field(gt=0)
    total_guests: int = Field(ge=0)
    total_nights: int = Field(ge=0)
    arrival_month: int = Field(ge=1, le=12)
    arrival_year: int = Field(ge=1900, le=2100)
    is_family: int = Field(ge=0, le=1)


class PredictionRequest(BaseModel):
    hotel: str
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

    meal: str
    country: str
    market_segment: str
    distribution_channel: str
    reserved_room_type: str
