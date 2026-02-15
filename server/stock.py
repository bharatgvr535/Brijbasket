def release_reserved_stock_from_cart(cur, cart):
    """
    Releases RESERVED_STOCK for expired carts.
    - Handles base + variant
    - Never touches SYSTEM_STOCK
    - Prevents negative reserved stock
    """

    for item in cart:
        qty = int(item["qty"])
        product_id = int(item["id"])
        variant_id = item.get("variant_id")

        # ----------------------------
        # VARIANT
        # ----------------------------
        if variant_id:
            cur.execute("""
                UPDATE QCOM_PRODUCT_OPTION_VALUES
                SET reserved_stock = GREATEST(NVL(reserved_stock,0) - :qty, 0)
                WHERE id = :id
            """, {
                "qty": qty,
                "id": int(variant_id)
            })

        # ----------------------------
        # BASE PRODUCT
        # ----------------------------
        cur.execute("""
            UPDATE QCOM_PRODUCTS
            SET reserved_stock = GREATEST(NVL(reserved_stock,0) - :qty, 0)
            WHERE id = :id
        """, {
            "qty": qty,
            "id": product_id
        })
