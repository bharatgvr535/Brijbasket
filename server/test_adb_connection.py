import os
import oracledb
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_db_connection():
    return oracledb.connect(
        user=os.getenv("ADB_USER"),
        password=os.getenv("ADB_PASSWORD"),
        dsn=os.getenv("ADB_DSN"),
        config_dir=os.getenv("ADB_WALLET_PATH"),
        wallet_location=os.getenv("ADB_WALLET_PATH"),
        wallet_password=os.getenv("ADB_PASSWORD")
    )

if __name__ == "__main__":
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        print("? Successfully connected to Oracle ADB")

        cur.execute("SELECT table_name FROM user_tables FETCH FIRST 10 ROWS ONLY")
        for row in cur:
            print(row[0])

        cur.close()
        conn.close()

    except Exception as e:
        print("? Failed to connect:", e)
