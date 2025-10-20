import os
from dotenv import load_dotenv
import psycopg2

DB_NAME = "online_store"
DB_USER = "postgres"
DB_PASSWORD = "12345"
DB_HOST = "localhost"
DB_PORT = "5432"

try:
    conn = psycopg2.connect(
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    print("✅ Подключение к базе данных успешно!")
except psycopg2.OperationalError as e:
    print("❌ Ошибка подключения:", e)

cur = conn.cursor()
cur.execute("SELECT table_name FROM information_schema.table WHERE table_schema='public';")
tables = cur.fetchall()
print("Tables:", tables)
cur.close()
conn.close()