from fastapi import FastAPI
import psycopg2
import pandas as pd
import os

app = FastAPI()

@app.get("/")
def root():
    return {"status": "API is running 🚀"}

@app.get("/outlet")
def get_data():
    try:
        # CONNECT DB (WAJIB pakai SSL untuk Supabase)
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT")),  # 🔥 harus int
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS"),
            sslmode="require"
        )

        query = """
        SELECT *
        FROM vw_outlet_active_daily
        WHERE tanggal = CURRENT_DATE - INTERVAL '1 day'
        """

        df = pd.read_sql(query, conn)

        # HANDLE NaN → biar JSON ga error
        df = df.where(pd.notnull(df), None)

        # CLOSE CONNECTION
        conn.close()

        return df.to_dict(orient="records")

    except Exception as e:
        # BIAR ERROR KELIATAN DI API
        return {"error": str(e)}