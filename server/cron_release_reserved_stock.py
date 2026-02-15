#!/usr/bin/env python3

import json
from datetime import datetime

from db import get_db_connection
from stock import release_reserved_stock_from_cart

EXPIRY_MINUTES = 60   # 1 hour


def main():
    print("[CRON] Starting expired reservation cleanup")

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # ==================================================
        # Select ONLY expired PENDING payment attempts
        # ==================================================
        cur.execute("""
            SELECT
                attempt_id,
                order_snapshot
            FROM QCOM_PAYMENT_ATTEMPTS
            WHERE status = 'PENDING'
              AND created_at < SYSDATE - (:mins / 1440)
            FOR UPDATE SKIP LOCKED
        """, {
            "mins": EXPIRY_MINUTES
        })

        rows = cur.fetchall()
        print(f"[CRON] Found {len(rows)} expired PENDING attempts")

        for attempt_id, order_snapshot_lob in rows:
            try:
                # --------------------------------------------------
                # Load order snapshot safely (CLOB / VARCHAR)
                # --------------------------------------------------
                snapshot_str = (
                    order_snapshot_lob.read()
                    if hasattr(order_snapshot_lob, "read")
                    else order_snapshot_lob
                )

                order_data = json.loads(snapshot_str)
                cart = order_data.get("cart", [])

                print(f"[CRON] Releasing reserved stock for attempt {attempt_id}")

                # --------------------------------------------------
                # Release reserved stock (BASE + VARIANT)
                # --------------------------------------------------
                release_reserved_stock_from_cart(cur, cart)

                # --------------------------------------------------
                # Mark attempt as EXPIRED
                # --------------------------------------------------
                cur.execute("""
                    UPDATE QCOM_PAYMENT_ATTEMPTS
                    SET
                        status = 'EXPIRED',
                        updated_at = SYSDATE
                    WHERE attempt_id = :id
                """, {
                    "id": attempt_id
                })

                conn.commit()
                print(f"[CRON] Successfully released stock for {attempt_id}")

            except Exception as e:
                conn.rollback()
                print(f"[CRON][ERROR] Failed attempt {attempt_id}: {e}")

        print("[CRON] Reservation cleanup completed")

    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
