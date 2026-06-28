import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv


load_dotenv()


def get_connection():
    """
    PostgreSQL veritabanı bağlantısı oluşturur.
    RealDictCursor sayesinde sonuçlar sözlük/dictionary formatında gelir.
    Örnek:
    row["ad"], row["soyad"]
    """
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        database=os.getenv("DB_NAME", "dershane_otomasyon"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        cursor_factory=RealDictCursor
    )