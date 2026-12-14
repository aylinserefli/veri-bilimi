\set ON_ERROR_STOP on
CREATE TABLE hotel_bookings (
    hotel TEXT,
    is_canceled INTEGER,
    lead_time INTEGER,
    arrival_date_year INTEGER,
    arrival_date_month TEXT,
    arrival_date_week_number INTEGER,
    arrival_date_day_of_month INTEGER,
    stays_in_weekend_nights INTEGER,
    stays_in_week_nights INTEGER,
    adults INTEGER,
    children INTEGER,
    babies INTEGER,
    meal TEXT,
    country TEXT,
    market_segment TEXT,
    distribution_channel TEXT,
    is_repeated_guest INTEGER,
    previous_cancellations INTEGER,
    previous_bookings_not_canceled INTEGER,
    reserved_room_type TEXT,
    assigned_room_type TEXT,
    booking_changes INTEGER,
    deposit_type TEXT,
    agent TEXT,
    company TEXT,
    days_in_waiting_list INTEGER,
    customer_type TEXT,
    adr DOUBLE PRECISION,
    required_car_parking_spaces INTEGER,
    total_of_special_requests INTEGER,
    reservation_status TEXT,
    reservation_status_date TEXT
);

\copy hotel_bookings FROM '/data/hotel_bookings.csv' WITH (FORMAT csv, HEADER true, NULL 'NA')
\i /sql/00_id_ekle.sql
\i /sql/02_view_clean.sql
\i /sql/03_bookings_processed.sql
\i /sql/04_model_and_predictions.sql
\i /sql/05_foreign_key.sql
