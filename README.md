# Hotel Booking Analytics

## Proje Hakkında

Hotel Booking Analytics, otel rezervasyonlarının iptal edilme durumunu makine öğrenmesi kullanarak tahmin eden ve bu süreci PostgreSQL veritabanı ile bütünleştiren bir analiz ve karar destek projesidir.

Projede Kaggle üzerinde yayımlanan **Hotel Booking Demand** veri seti kullanılmıştır. Rezervasyon verileri PostgreSQL üzerinde saklanmış, SQL kullanılarak temizlenmiş ve makine öğrenmesi modellerinin eğitimi ile tahmin süreçlerinde kullanılmıştır.

Sistem; PostgreSQL veritabanı, FastAPI backend ve Streamlit frontend bileşenlerinden oluşmaktadır. Docker Compose kullanılarak uygulamanın servisleri birlikte çalıştırılabilmektedir.

## Kullanılan Teknolojiler

- Python
- PostgreSQL 17
- Docker ve Docker Compose
- FastAPI
- Streamlit
- scikit-learn
- Pandas
- SQLAlchemy
- uv
- Joblib

## Projenin Özellikleri

- Otel rezervasyon verilerinin PostgreSQL veritabanında saklanması
- SQL View kullanılarak veri temizleme
- Birincil anahtar, yabancı anahtar ve CHECK kısıtlarıyla veri bütünlüğünün sağlanması
- JSONB veri tipiyle esnek veri saklama
- Rezervasyon verilerinden yeni özelliklerin oluşturulması
- İşlenmiş rezervasyon verilerinin ayrı bir tabloda saklanması
- Dummy Classifier, Logistic Regression ve Random Forest modellerinin karşılaştırılması
- Rezervasyon iptal tahmini yapılması
- Tahmin sonuçlarının PostgreSQL veritabanına kaydedilmesi
- FastAPI üzerinden veri erişimi ve tahmin işlemlerinin gerçekleştirilmesi
- Streamlit üzerinden analiz ve tahmin ekranlarının sunulması
- Docker Compose ile PostgreSQL, API ve Dashboard servislerinin birlikte çalıştırılması

## Sistem Mimarisi

Projenin temel veri akışı aşağıdaki şekildedir:

1. Hotel Booking Demand veri seti PostgreSQL veritabanına aktarılır.
2. SQL sorguları ve View kullanılarak veriler temizlenir.
3. Temizlenmiş verilerden yeni özellikler oluşturulur.
4. Makine öğrenmesi modelleri eğitilir ve karşılaştırılır.
5. Seçilen model rezervasyon iptal tahmini üretir.
6. FastAPI tahmin işlemlerini yönetir.
7. Tahmin sonuçları PostgreSQL veritabanına kaydedilir.
8. Streamlit arayüzü üzerinden analiz ve tahmin sonuçları görüntülenir.

### Veritabanı Tabloları

| Tablo / Görünüm | Açıklama |
|---|---|
| `hotel_bookings` | Ham rezervasyon verileri |
| `bookings_clean` | Temizlenmiş rezervasyon verilerini sunan SQL View |
| `bookings_processed` | Türetilmiş özellikleri içeren işlenmiş rezervasyon tablosu |
| `model_runs` | Model çalıştırma ve kayıt bilgileri |
| `predictions` | Tahmin sonuçları |

## Veri Seti

Projede Kaggle üzerinde yayımlanan Hotel Booking Demand veri seti kullanılmıştır.

Veri setine aşağıdaki bağlantıdan ulaşılabilir:

https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand

Ham veri seti `hotel_bookings.csv` dosyasından oluşmaktadır.

Docker kurulumunda CSV dosyası PostgreSQL'e otomatik olarak aktarılır. Veri temizleme işlemleri SQL View aracılığıyla gerçekleştirilir.

### Veri İşleme Sonuçları

| Veri aşaması | Kayıt sayısı |
|---|---:|
| Ham rezervasyon verisi (`hotel_bookings`) | 119.390 |
| Temizlenmiş veri (`bookings_clean`) | 118.986 |
| İşlenmiş veri (`bookings_processed`) | 118.986 |

Temizleme aşamasında yetişkin sayısı sıfırdan büyük ve ADR değeri sıfır veya daha yüksek olan kayıtlar tutulmuştur.

İşlenmiş veri tablosunda toplam misafir sayısı, toplam konaklama gecesi, varış ayı, varış yılı ve aile rezervasyonu bilgisi gibi türetilmiş özellikler saklanmaktadır.

## Kurulum

### Gereksinimler

Projeyi çalıştırmak için aşağıdaki yazılımların kurulu olması gerekir:

- Git
- Docker Desktop
- Docker Compose

### 1. Projeyi indirme

```bash
git clone https://github.com/aylinserefli/veri-bilimi.git
cd veri-bilimi
```

### 2. Ortam değişkenlerini ayarlama

Projenin ana klasöründe `.env` isimli bir dosya oluşturun.

Dosyanın içeriği:

```env
DB_NAME=veri_bilimi
DB_HOST=db
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=BURAYA_GUCLU_BIR_SIFRE_YAZIN
```

`DB_PASSWORD` alanına kendi belirlediğiniz güçlü veritabanı şifresini yazın.

`.env` dosyası gizli bilgiler içerdiği için GitHub'a yüklenmemelidir.

### 3. Docker Compose ile sistemi başlatma

Docker Desktop'ın çalıştığından emin olduktan sonra proje ana klasöründe aşağıdaki komutu çalıştırın:

```bash
docker compose up -d --build
```

Bu komut:

- PostgreSQL veritabanını başlatır.
- CSV veri setini ilk veritabanı kurulumunda aktarır.
- SQL kurulum dosyalarını çalıştırır.
- FastAPI servisini başlatır.
- Streamlit Dashboard servisini başlatır.

### 4. Servisleri kontrol etme

Servislerin durumunu kontrol etmek için:

```bash
docker compose ps
```

PostgreSQL servisinin `healthy`, API ve Dashboard servislerinin `Up` durumunda olması beklenir.

### 5. Uygulamaya erişme

Servisler başarıyla başladıktan sonra aşağıdaki adresler kullanılabilir:

| Servis | Adres |
|---|---|
| Streamlit Dashboard | http://localhost:8501 |
| FastAPI | http://localhost:8000 |
| FastAPI Swagger UI | http://localhost:8000/docs |
| API sağlık kontrolü | http://localhost:8000/health |

### 6. Sistemi durdurma

Servisleri durdurmak için:

```bash
docker compose down
```

Veritabanı verilerini içeren Docker volume'unu korumak için bu komut yeterlidir.

Veritabanı volume'unu da silmek istenirse:

```bash
docker compose down -v
```

**Uyarı:** `-v` parametresi veritabanındaki kalıcı verileri siler.

## Yerel Geliştirme Ortamı

Uygulamayı Docker dışında geliştirmek isteyenler için Python bağımlılıkları `uv` ile kurulabilir.

```bash
uv sync
```

API sunucusunu başlatmak için:

```bash
uv run uvicorn veri_bilimi.api:app --reload --port 8000
```

Streamlit arayüzünü başlatmak için:

```bash
uv run streamlit run dashboard.py
```

Yerel geliştirme ortamında `.env` dosyasındaki veritabanı bağlantı ayarları kullanılan PostgreSQL yapılandırmasıyla uyumlu olmalıdır.

## Makine Öğrenmesi Modeli

Projede üç farklı sınıflandırma yaklaşımı karşılaştırılmıştır:

- Dummy Classifier
- Logistic Regression
- Random Forest

Doğrulama F1 skoruna göre Random Forest modeli seçilmiştir.

### Model Performansı

| Senaryo | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Tekrarlar dahil (118.986 satır) | 0,797 | 0,846 | 0,554 | 0,670 | 0,884 |
| Tekrarlar silinmiş (78.173 satır) | 0,750 | 0,730 | 0,228 | 0,348 | 0,800 |

Veri setinde yaklaşık %34 oranında birebir tekrar eden kayıt bulunmaktadır. Tekrarlı kayıtların model performansını etkileyebileceği görülmüştür. Tekrarlar çıkarıldığında ROC-AUC ve F1 değerlerinde düşüş yaşanmıştır.

Model olasılıkları ayrıca kalibre edilmemiştir. Bu nedenle tahmin ekranında gösterilen olasılık değerleri kalibre edilmiş kesin olasılıklar olarak değerlendirilmemelidir.

Eğitim sonucunda seçilen model `models/best_model.joblib`, model bilgileri ise `models/model_metadata.json` dosyasına kaydedilir.

## API Uç Noktaları

| HTTP Metodu | Endpoint | Açıklama |
|---|---|---|
| GET | `/` | API ana sayfası |
| GET | `/health` | Servis sağlık kontrolü |
| GET | `/bookings` | Rezervasyon kayıtlarını listeler |
| POST | `/bookings/processed` | Türetilmiş özellikleri kaydeder |
| GET | `/bookings/processed/count` | İşlenmiş kayıt sayısını döndürür |
| GET | `/models` | Model bilgilerini getirir |
| POST | `/models/register` | Model bilgilerini veritabanına kaydeder |
| POST | `/predict` | Rezervasyon iptal tahmini yapar |
| GET | `/predictions` | Geçmiş tahminleri listeler |

API uç noktaları Swagger arayüzü üzerinden test edilebilir:

http://localhost:8000/docs

## Proje Klasör Yapısı

```text
veri-bilimi/
│
├── dashboard.py
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── pyproject.toml
├── uv.lock
├── README.md
│
├── data/
│   └── otel_veri_seti/
│
├── docker_dosyalari/
│   └── docker/
│       └── init.sql
│
├── models/
│   ├── best_model.joblib
│   └── model_metadata.json
│
├── reports/
│
├── sql/
│   ├── 00_id_ekle.sql
│   ├── 01_kesif.sql
│   ├── 02_view_clean.sql
│   ├── 03_bookings_processed.sql
│   ├── 04_model_and_predictions.sql
│   └── 05_foreign_key.sql
│
├── src/
│   └── veri_bilimi/
│
├── tests/
│
├── docs/
│
└── postman/
    └── collections/
```

## Geliştirici

Aylin Şerefli
