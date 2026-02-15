#!/usr/bin/env python3

import sys
from datetime import datetime

from db import get_db_connection

# ==============================
# CONFIG (CLEAR & EXPLICIT)
# ==============================
RETENTION_PENDING_HOURS = 24
RETENTION_SUCCESS_DAYS  = 7

def main():
    print("=" * 60)
    print("[QCOM CLEANUP] Start:", datetime.now().isoformat())

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # -------------------------------------------------
        # 1?? Cleanup PENDING + EXPIRED (> 24 hours)
        # -------------------------------------------------
        cur.execute("""
            SELECT COUNT(*)
            FROM QCOM_PAYMENT_ATTEMPTS
            WHERE status IN ('PENDING', 'EXPIRED')
              AND created_at < SYSDATE - (:hrs / 24)
        """, {"hrs": RETENTION_PENDING_HOURS})

        pending_expired_count = cur.fetchone()[0]
        print(f"[QCOM CLEANUP] PENDING/EXPIRED eligible: {pending_expired_count}")

        if pending_expired_count > 0:
            cur.execute("""
                DELETE FROM QCOM_PAYMENT_ATTEMPTS
                WHERE status IN ('PENDING', 'EXPIRED')
                  AND created_at < SYSDATE - (:hrs / 24)
            """, {"hrs": RETENTION_PENDING_HOURS})

            print(f"[QCOM CLEANUP] Deleted PENDING/EXPIRED: {cur.rowcount}")

        # -------------------------------------------------
        # 2?? Cleanup SUCCESS (> 7 days)
        # -------------------------------------------------
        cur.execute("""
            SELECT COUNT(*)
            FROM QCOM_PAYMENT_ATTEMPTS
            WHERE status = 'SUCCESS'
              AND created_at < SYSDATE - :days
        """, {"days": RETENTION_SUCCESS_DAYS})

        success_count = cur.fetchone()[0]
        print(f"[QCOM CLEANUP] SUCCESS eligible: {success_count}")

        if success_count > 0:
            cur.execute("""
                DELETE FROM QCOM_PAYMENT_ATTEMPTS
                WHERE status = 'SUCCESS'
                  AND created_at < SYSDATE - :days
            """, {"days": RETENTION_SUCCESS_DAYS})

            print(f"[QCOM CLEANUP] Deleted SUCCESS: {cur.rowcount}")

        conn.commit()

    except Exception as e:
        conn.rollback()
        print("[QCOM CLEANUP] ERROR:", str(e))
        sys.exit(1)

    finally:
        cur.close()
        conn.close()

    print("[QCOM CLEANUP] End:", datetime.now().isoformat())
    print("=" * 60)


if __name__ == "__main__":
    main()
