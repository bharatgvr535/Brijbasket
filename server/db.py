import os
import oracledb
from dotenv import load_dotenv

# Load environment variables once
load_dotenv()

# Absolute path to Oracle Instant Client
ORACLE_CLIENT_LIB = "/home/ubuntu/sqlplus/instantclient_23_8"

# --------------------------------------------------
# Safe Oracle client initialization (version-proof)
# --------------------------------------------------
try:
    # Newer versions
    thin = oracledb.is_thin_mode()
except AttributeError:
    # Older versions fallback
    thin = True

if thin:
    # Only initialize thick mode if running in thin mode
    oracledb.init_oracle_client(lib_dir=ORACLE_CLIENT_LIB)

# --------------------------------------------------
# Shared DB connection function
# --------------------------------------------------
def get_db_connection():
    return oracledb.connect(
        user=os.getenv("ADB_USER"),
        password=os.getenv("ADB_PASSWORD"),
        dsn=os.getenv("ADB_DSN"),
    )
