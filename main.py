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
    conn = None
    try:
        # VALIDASI ENV (biar jelas kalau ada yg kosong)
        required_env = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASS"]
        for env in required_env:
            if not os.getenv(env):
                return {"error": f"{env} not set"}

        # CONNECT DB (WAJIB SSL buat Supabase)
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT")),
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

        # HANDLE NaN (INI YANG BIKIN ERROR KEMARIN)
        df = df.astype(object)
        df = df.where(pd.notnull(df), None)

        return df.to_dict(orient="records")

    except Exception as e:
        # BIAR ERROR KELIATAN DI API (penting buat debug Railway)
        return {
            "error": str(e)
        }

    finally:
        # PASTIIN CONNECTION KE CLOSE
        if conn:
            conn.close()