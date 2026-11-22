-- Her rezervasyona benzersiz kimlik ekler.
-- Not: Bir kez çalıştırılır. Zaten ekliyse "already exists" hatası verir.
ALTER TABLE hotel_bookings ADD COLUMN id SERIAL PRIMARY KEY;