-- Temizlenmiş görünüm. Ham tablo (hotel_bookings) değişmez.
-- Dışarıda bırakılanlar: company (%94 boş), reservation_status ve
-- reservation_status_date (veri sızıntısı), rezervasyon sonrası sütunlar.
DROP VIEW IF EXISTS bookings_clean;

CREATE VIEW bookings_clean AS
SELECT
  id,
  hotel,
  is_canceled,
  lead_time,
  TO_DATE(arrival_date_year || '-' || arrival_date_month || '-' || arrival_date_day_of_month,
          'YYYY-FMMonth-FMDD') AS arrival_date,
  stays_in_weekend_nights,
  stays_in_week_nights,
  adults,
  COALESCE(children, 0) AS children,
  babies,
  meal,
  COALESCE(NULLIF(country, 'NULL'), 'Unknown') AS country,
  market_segment,
  distribution_channel,
  is_repeated_guest,
  previous_cancellations,
  previous_bookings_not_canceled,
  reserved_room_type,
  deposit_type,
  COALESCE(CAST(NULLIF(agent, 'NULL') AS integer), 0) AS agent,
  customer_type,
  adr,
  required_car_parking_spaces,
  total_of_special_requests
FROM hotel_bookings
WHERE adults > 0
  AND adr >= 0;