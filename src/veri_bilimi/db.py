import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text

load_dotenv()

db_name = os.getenv("DB_NAME")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")

missing = [
    name
    for name, value in {
        "DB_NAME": db_name,
        "DB_HOST": db_host,
        "DB_PORT": db_port,
        "DB_USER": db_user,
        "DB_PASSWORD": db_password,
    }.items()
    if not value
]

if missing:
    raise RuntimeError(f".env dosyasinda eksik degiskenler: {', '.join(missing)}")

url = URL.create(
    drivername="postgresql+psycopg",
    username=db_user,
    password=db_password,
    host=db_host,
    port=int(db_port),
    database=db_name,
)

engine = create_engine(url, pool_pre_ping=True)

if __name__ == "__main__":
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("Veritabani baglantisi basarili:", result.scalar())
