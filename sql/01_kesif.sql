-- Satır sayısı (119.390 olmalı)
SELECT COUNT(*) FROM hotel_bookings;

-- İptal dağılımı
SELECT is_canceled, COUNT(*) AS adet
FROM hotel_bookings
GROUP BY is_canceled;

-- Otel türüne göre iptal yüzdesi
SELECT hotel AS otel_adi,
       COUNT(*) AS toplam,
       ROUND(AVG(is_canceled) * 100, 1) AS iptal_yuzdesi
FROM hotel_bookings
GROUP BY hotel;

-- Depozito türüne göre iptal yüzdesi
SELECT deposit_type,
       COUNT(*) AS toplam,
       ROUND(AVG(is_canceled) * 100, 1) AS iptal_yuzdesi
FROM hotel_bookings
GROUP BY deposit_type
ORDER BY iptal_yuzdesi DESC;

-- Non Refund içinde pazar segmentine göre iptal yüzdesi
SELECT market_segment AS hangi_kitle,
       COUNT(*) AS toplam,
       ROUND(AVG(is_canceled) * 100, 1) AS iptal_yuzdesi
FROM hotel_bookings
WHERE deposit_type = 'Non Refund'
GROUP BY market_segment
ORDER BY toplam DESC;

-- Boş değer kontrolü (gerçek NULL ve 'NULL' metni ayrı sayılır)
SELECT
  COUNT(*) FILTER (WHERE children IS NULL) AS cocuk_gercek,
  COUNT(*) FILTER (WHERE country IS NULL) AS ulke_gercek,
  COUNT(*) FILTER (WHERE country = 'NULL') AS ulke_metin,
  COUNT(*) FILTER (WHERE agent IS NULL) AS acente_gercek,
  COUNT(*) FILTER (WHERE agent = 'NULL') AS acente_metin,
  COUNT(*) FILTER (WHERE company IS NULL) AS sirket_gercek,
  COUNT(*) FILTER (WHERE company = 'NULL') AS sirket_metin
FROM hotel_bookings;