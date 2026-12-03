from typing import Annotated

from fastapi import Body, FastAPI, Query
from sqlalchemy import text

from veri_bilimi.db import engine
from veri_bilimi.prediction_api import router
from veri_bilimi.schemas import ProcessedBooking

app = FastAPI(
    title="Hotel Booking API",
    description="Otel rezervasyon analizi ve iptal tahmin sistemi",
    version="1.0.0",
)


@app.get("/")
def home():
    return {"message": "Hotel Booking API"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/bookings")
def get_bookings(
    limit: int = Query(default=10, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
):
    query = text("""
        SELECT *
        FROM public.bookings_clean
        ORDER BY id
        LIMIT :limit
        OFFSET :offset
    """)

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {"limit": limit, "offset": offset},
        )

        bookings = [dict(row) for row in result.mappings()]

    return {
        "count": len(bookings),
        "limit": limit,
        "offset": offset,
        "data": bookings,
    }


@app.post("/bookings/processed")
def save_processed_bookings(
    bookings: Annotated[
        list[ProcessedBooking],
        Body(min_length=1, max_length=1000),
    ],
):
    query = text("""
        INSERT INTO public.bookings_processed (
            booking_id,
            total_guests,
            total_nights,
            arrival_month,
            arrival_year,
            is_family
        )
        VALUES (
            :booking_id,
            :total_guests,
            :total_nights,
            :arrival_month,
            :arrival_year,
            :is_family
        )
        ON CONFLICT (booking_id)
        DO UPDATE SET
            total_guests = EXCLUDED.total_guests,
            total_nights = EXCLUDED.total_nights,
            arrival_month = EXCLUDED.arrival_month,
            arrival_year = EXCLUDED.arrival_year,
            is_family = EXCLUDED.is_family
    """)

    records = [booking.model_dump() for booking in bookings]

    with engine.begin() as connection:
        connection.execute(query, records)

    return {
        "message": "Veriler basariyla kaydedildi",
        "count": len(records),
    }


@app.get("/bookings/processed/count")
def get_processed_count():
    query = text("""
        SELECT COUNT(*)
        FROM public.bookings_processed
    """)

    with engine.connect() as connection:
        count = connection.execute(query).scalar()

    return {"count": count}


app.include_router(router)
