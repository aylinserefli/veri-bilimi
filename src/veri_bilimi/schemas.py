from pydantic import BaseModel, Field


class ProcessedBooking(BaseModel):
    booking_id: int = Field(gt=0)
    total_guests: int = Field(ge=0)
    total_nights: int = Field(ge=0)
    arrival_month: int = Field(ge=1, le=12)
    arrival_year: int = Field(ge=1900, le=2100)
    is_family: int = Field(ge=0, le=1)
