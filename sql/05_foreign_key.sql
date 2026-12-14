-- bookings_processed.booking_id artik ham tablodaki rezervasyona baglidir.
-- Boylece olmayan bir rezervasyon icin ozellik kaydi eklenemez ve
-- bir rezervasyon silinirse ona ait ozellik kaydi da otomatik silinir.
-- Not: Bir kez calistirilir. Zaten varsa "already exists" hatasi verir.
ALTER TABLE public.bookings_processed
    ADD CONSTRAINT fk_bookings_processed_booking
    FOREIGN KEY (booking_id)
    REFERENCES public.hotel_bookings (id)
    ON DELETE CASCADE;
