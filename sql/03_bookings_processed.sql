CREATE TABLE IF NOT EXISTS public.bookings_processed (
    booking_id INTEGER PRIMARY KEY,
    total_guests INTEGER NOT NULL,
    total_nights INTEGER NOT NULL,
    arrival_month INTEGER NOT NULL,
    arrival_year INTEGER NOT NULL,
    is_family INTEGER NOT NULL,

    CHECK (total_guests >= 0),
    CHECK (total_nights >= 0),
    CHECK (arrival_month BETWEEN 1 AND 12),
    CHECK (arrival_year BETWEEN 1900 AND 2100),
    CHECK (is_family IN (0, 1))
);