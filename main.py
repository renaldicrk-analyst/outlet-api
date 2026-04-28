from fastapi import FastAPI
import psycopg2
import pandas as pd
import os
import requests

app = FastAPI()


@app.get("/")
def root():
    return {"status": "API is running 🚀"}


# 🔥 FUNCTION KIRIM KE TEAMS
def send_to_teams(message: str):
    try:
        tenant_id = os.getenv("TENANT_ID")
        client_id = os.getenv("CLIENT_ID")
        client_secret = os.getenv("CLIENT_SECRET")
        team_id = os.getenv("TEAM_ID")
        channel_id = os.getenv("CHANNEL_ID")

        # 🔑 GET TOKEN
        token_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"

        token_data = {
            "client_id": client_id,
            "client_secret": client_secret,
            "scope": "https://graph.microsoft.com/.default",
            "grant_type": "client_credentials"
        }

        token_res = requests.post(token_url, data=token_data)
        token_json = token_res.json()

        access_token = token_json.get("access_token")

        if not access_token:
            return {
                "error": "failed_get_token",
                "detail": token_json
            }

        # 📤 POST MESSAGE
        post_url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels/{channel_id}/messages"

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        payload = {
            "body": {
                "contentType": "html",
                "content": message
            }
        }

        res = requests.post(post_url, headers=headers, json=payload)

        return {
            "status_code": res.status_code,
            "response": res.text
        }

    except Exception as e:
        return {"error": str(e)}


@app.get("/outlet")
def get_data():
    conn = None
    try:
        # VALIDASI ENV
        required_env = [
            "DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASS",
            "TENANT_ID", "CLIENT_ID", "CLIENT_SECRET", "TEAM_ID", "CHANNEL_ID"
        ]

        for env in required_env:
            if not os.getenv(env):
                return {"error": f"{env} not set"}

        # CONNECT DB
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

        # HANDLE NaN
        df = df.astype(object)
        df = df.where(pd.notnull(df), None)

        result = df.to_dict(orient="records")

        # 🔥 KIRIM KE TEAMS (test 1 row dulu)
        if result:
            row = result[0]

            message = f"""
<b>Daily Active Outlet Report</b><br><br>

<b>Tanggal:</b> {row['tanggal']}<br>
<b>SPV:</b> {row['spv']}<br><br>

<b>Outlet Aktif:</b> {row['outlet_aktif']}<br>
<b>Total Outlet:</b> {row['jumlah_outlet']}<br>
<b>Tidak Aktif:</b> {row['jumlah_tidak_aktif']}<br><br>

<b>List Outlet Tidak Aktif:</b><br>
{row['list_outlet_tidak_aktif']}
"""

            send_result = send_to_teams(message)

        else:
            send_result = {"info": "no data"}

        return {
            "data": result,
            "teams_response": send_result
        }

    except Exception as e:
        return {"error": str(e)}

    finally:
        if conn:
            conn.close()