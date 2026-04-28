from fastapi import FastAPI
import psycopg2
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()  # 🔥 ini penting

app = FastAPI()

print("DB_HOST:", os.getenv("DB_HOST"))
print("DB_PORT:", os.getenv("DB_PORT"))
print("DB_NAME:", os.getenv("DB_NAME"))

@app.get("/outlet")
def get_data():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS")
    )

    query = """
    SELECT *
    FROM vw_outlet_active_daily
    WHERE tanggal = CURRENT_DATE-INTERVAL '1 day'
    """

    df = pd.read_sql(query, conn)
    return df.to_dict(orient="records")