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

INSERT INTO public.bookings_processed (
    booking_id,
    total_guests,
    total_nights,
    arrival_month,
    arrival_year,
    is_family
)
SELECT
    id,
    COALESCE(adults, 0) + COALESCE(children, 0) + COALESCE(babies, 0),
    COALESCE(stays_in_weekend_nights, 0) + COALESCE(stays_in_week_nights, 0),
    EXTRACT(MONTH FROM arrival_date)::INTEGER,
    EXTRACT(YEAR FROM arrival_date)::INTEGER,
    CASE
        WHEN COALESCE(children, 0) + COALESCE(babies, 0) > 0 THEN 1
        ELSE 0
    END
FROM public.bookings_clean
WHERE arrival_date IS NOT NULL
ON CONFLICT (booking_id) DO UPDATE SET
    total_guests = EXCLUDED.total_guests,
    total_nights = EXCLUDED.total_nights,
    arrival_month = EXCLUDED.arrival_month,
    arrival_year = EXCLUDED.arrival_year,
    is_family = EXCLUDED.is_family;
