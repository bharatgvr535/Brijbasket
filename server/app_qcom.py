import os
from datetime import datetime
import uuid
import razorpay
import os
from werkzeug.utils import secure_filename
from PIL import Image
import os
from functools import wraps
from flask import session, redirect
from redis_client import set_order_status, delete_order_status
from datetime import datetime
from werkzeug.utils import secure_filename
import firebase_init
from firebase_admin import messaging
from redis_client import redis_client
from flask import current_app
from werkzeug.security import generate_password_hash
from utils.barcode import detect_barcode_type





import oracledb
from dotenv import load_dotenv
from flask import (
    Flask, request, jsonify,
    render_template, redirect, session
)


from redis_client import (
    get_cache,
    set_cache,
    delete_cache,
    REDIS_KEY_HERO_THEME,
    REDIS_KEY_FESTIVALS
)



UPLOAD_FOLDER = "static/uploads/products"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

CATEGORY_UPLOAD_FOLDER = "static/uploads/categories"
os.makedirs(CATEGORY_UPLOAD_FOLDER, exist_ok=True)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CATEGORY_ICON_FOLDER = os.path.join(
    BASE_DIR,
    "static",
    "icons",
    "categories"
)

# Safety: ensure folder exists
os.makedirs(CATEGORY_ICON_FOLDER, exist_ok=True)


def save_category_image(file, category_id, prefix="cat"):
    final_name = f"{prefix}_{category_id}.webp"
    final_path = os.path.join(CATEGORY_UPLOAD_FOLDER, final_name)

    img = Image.open(file)

    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    img.save(final_path, "WEBP", quality=85)

    return final_name


def release_reserved_stock_from_cart(cur, cart):
    """
    Releases RESERVED_STOCK for expired carts.
    - Handles base + variant
    - Never touches SYSTEM_STOCK
    - Never allows negative reserved stock
    - Uses existing DB cursor (atomic)
    """

    for item in cart:
        qty = int(item["qty"])
        product_id = int(item["id"])
        variant_id = item.get("variant_id")

        # --------------------
        # VARIANT
        # --------------------
        if variant_id:
            cur.execute("""
                UPDATE QCOM_PRODUCT_OPTION_VALUES
                SET reserved_stock = GREATEST(NVL(reserved_stock,0) - :qty, 0)
                WHERE id = :id
            """, {
                "qty": qty,
                "id": int(variant_id)
            })

        # --------------------
        # BASE PRODUCT
        # --------------------
        cur.execute("""
            UPDATE QCOM_PRODUCTS
            SET reserved_stock = GREATEST(NVL(reserved_stock,0) - :qty, 0)
            WHERE id = :id
        """, {
            "qty": qty,
            "id": product_id
        })





from werkzeug.security import check_password_hash

# ==================================================
# Environment & App Init
# ==================================================
load_dotenv()

from flask import Flask
from datetime import timedelta
import os

app = Flask(__name__)

# ONE single secret key — never change this
app.config["SECRET_KEY"] = os.getenv(
    "FLASK_SECRET_KEY",
    "qcom-prod-secret-key"
)

app.config.update(
    SESSION_PERMANENT=True,
    PERMANENT_SESSION_LIFETIME=timedelta(days=365 * 10),  # 10 years
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=True   # keep TRUE since you use HTTPS
)


from firebase_init import init_firebase
from firebase_admin import messaging

def push_to_user(user_id, title, body, data=None):


    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT fcm_token FROM QCOM_USER_DEVICES WHERE user_id = :1", [user_id])
    tokens = [r[0] for r in cur.fetchall()]

    cur.close()
    conn.close()

    if not tokens:
        print("PUSH: No tokens for user", user_id)
        return

    for token in tokens:
        try:
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data={k: str(v) for k, v in (data or {}).items()},
                token=token
            )

            resp = messaging.send(message)
            print("PUSH SENT:", user_id, resp)

        except Exception as e:
            print("PUSH FAILED:", user_id, e)




# ==================================================
# Oracle ADB (THICK MODE)
# ==================================================
os.environ["TNS_ADMIN"] = os.getenv("ADB_WALLET_PATH")
oracledb.init_oracle_client()

def get_db_connection():
    return oracledb.connect(
        user=os.getenv("ADB_USER"),
        password=os.getenv("ADB_PASSWORD"),
        dsn=os.getenv("ADB_DSN")
    )




def resize_image(
    input_path,
    output_path,
    max_size=(900, 900),
    quality=75
):
    """
    Resize image, maintain aspect ratio,
    convert to WEBP and compress
    """
    try:
        with Image.open(input_path) as img:
            img = img.convert("RGB")
            img.thumbnail(max_size, Image.LANCZOS)
            img.save(
                output_path,
                "WEBP",
                quality=quality,
                method=6
            )
        return True
    except Exception as e:
        print("Image resize error:", e)
        return False

# ==================================================
# QCOM – ORDER STATUS CONSTANTS
# ==================================================
QCOM_ORDER_STATUSES = [
    "PLACED",
    "CONFIRMED",
    "PACKED",
    "OUT_FOR_DELIVERY",
    "DELIVERED",
    "CANCELLED"
]
def qcom_login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "qcom_user" not in session:
            return redirect("/qcom/products")
        return f(*args, **kwargs)
    return decorated_function


def get_available_hero_themes():
    base_path = os.path.join("static", "qcom", "hero-themes")

    if not os.path.exists(base_path):
        return []

    themes = []
    for name in os.listdir(base_path):
        theme_dir = os.path.join(base_path, name)

        if not os.path.isdir(theme_dir):
            continue

        css_file = os.path.join(theme_dir, "theme.css")
        js_file  = os.path.join(theme_dir, "theme.js")

        if os.path.exists(css_file):
            themes.append({
                "key": name,
                "has_js": os.path.exists(js_file)
            })

    return themes


@app.context_processor
def inject_qcom_user():
    user = session.get("qcom_user")
    if not user:
        return {}

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT name, mobile
        FROM QCOM_USERS
        WHERE id = :1
    """, [user["user_id"]])

    row = cur.fetchone()
    cur.close()
    conn.close()

    return {
        "qcom_user_name": row[0],
        "qcom_user_mobile": row[1]
    }

def validate_and_reprice_cart(cart):
    conn = get_db_connection()
    cur = conn.cursor()

    server_items_total = 0
    validated_cart = []

    try:
        for item in cart:
            product_id = int(item["id"])
            qty = int(item["qty"])
            variant_id = item.get("variant_id")

            # -----------------------------
            # BASE PRODUCT + OFFER LOGIC
            # -----------------------------
            cur.execute("""
                SELECT
                    price,
                    offer_active,
                    offer_type,
                    offer_value
                FROM QCOM_PRODUCTS
                WHERE id = :1
                  AND is_active = 1
            """, [product_id])

            prow = cur.fetchone()
            if not prow:
                raise Exception(f"Invalid or inactive product {product_id}")

            base_price = float(prow[0])
            offer_active = prow[1]
            offer_type = prow[2]
            offer_value = float(prow[3]) if prow[3] else 0.0

            final_unit_price = base_price

            # -----------------------------
            # APPLY OFFER (IF ACTIVE)
            # -----------------------------
            if offer_active == 'Y' and offer_value > 0:
                if offer_type == 'PERCENT':
                    final_unit_price = base_price * (1 - (offer_value / 100))
                elif offer_type == 'FLAT':
                    final_unit_price = base_price - offer_value

                # Safety floor
                final_unit_price = max(final_unit_price, 0)

            final_unit_price = round(final_unit_price, 2)

            # -----------------------------
            # VARIANT PRICE (OVERRIDES ALL)
            # -----------------------------
            if variant_id:
                cur.execute("""
                    SELECT price
                    FROM QCOM_PRODUCT_OPTION_VALUES
                    WHERE id = :1
                """, [int(variant_id)])

                vrow = cur.fetchone()
                if not vrow:
                    raise Exception(f"Invalid variant {variant_id}")

                final_unit_price = round(float(vrow[0]), 2)

            # -----------------------------
            # TOTAL CALC
            # -----------------------------
            line_total = round(final_unit_price * qty, 2)
            server_items_total += line_total

            # -----------------------------
            # TRUSTED ITEM SNAPSHOT
            # -----------------------------
            validated_item = dict(item)

            validated_item["final_price"] = final_unit_price
            validated_item["server_unit_price"] = final_unit_price
            validated_item["server_line_total"] = line_total

            if variant_id:
                validated_item["variant_price"] = final_unit_price

            validated_cart.append(validated_item)

        return validated_cart, round(server_items_total, 2)

    finally:
        cur.close()
        conn.close()


def inventory_lookup_logic(barcode):
    conn = get_db_connection()
    cur = conn.cursor()

    # ===== VARIANT =====
    cur.execute("""
        SELECT
            ov.id,
            ov.option_value,
            ov.sku_code,
            NVL(ov.system_stock,0),
            NVL(ov.reserved_stock,0),
            p.name
        FROM QCOM_PRODUCT_OPTION_VALUES ov
        JOIN QCOM_PRODUCT_OPTIONS o ON o.id = ov.option_id
        JOIN QCOM_PRODUCTS p ON p.id = o.product_id
        WHERE ov.barcode = :1
          AND ov.is_active = 'Y'
    """, [barcode])

    row = cur.fetchone()

    if row:
        cur.close()
        conn.close()
        return {
            "type": "variant",
            "id": row[0],
            "name": f"{row[5]} - {row[1]}",
            "sku": row[2],
            "stock": int(row[4])  # reserved stock for keeper
        }

    # ===== BASE PRODUCT =====
    cur.execute("""
        SELECT
            id,
            name,
            sku_code,
            NVL(system_stock,0),
            NVL(reserved_stock,0)
        FROM QCOM_PRODUCTS
        WHERE barcode = :1
          AND is_active = 1
    """, [barcode])

    row = cur.fetchone()

    cur.close()
    conn.close()

    if row:
        return {
            "type": "product",
            "id": row[0],
            "name": row[1],
            "sku": row[2],
            "stock": int(row[4])  # reserved stock
        }

    return None



# If in future we open more store, remove this section and update with commented
@app.route("/")
def home():
    # TEMP: Auto-select single active store (281502)
    DEFAULT_STORE_ID = 3

    # Set cookie or session flag if needed later (optional)
    return redirect(f"/qcom/set-default-store/{DEFAULT_STORE_ID}")


@app.route("/qcom/set-default-store/<int:store_id>")
def set_default_store(store_id):
    # This route exists ONLY for single-store phase

    # Just redirect to products
    # Frontend will still use localStorage, so we inject via JS page
    return render_template("qcom/set_store.html", store_id=store_id)

# If in future we open more store, remove this section and update with commented

#@app.route("/")
#def home():
    # Main Quick Commerce UI
 #   return render_template("qcom/home.html")




@app.route("/qcom/login", methods=["POST"])
def qcom_login():
    data = request.json or {}
    mobile = data.get("mobile")
    password = data.get("password")

    if not mobile or not password:
        return jsonify({
            "status": "error",
            "message": "Missing credentials"
        }), 400

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, mobile
        FROM QCOM_USERS
        WHERE mobile = :1
          AND password = :2
          AND is_active = 'Y'
    """, [mobile, password])

    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        return jsonify({
            "status": "error",
            "message": "Invalid credentials"
        }), 401

    # 🔐 PERMANENT SESSION (KEY LINE)
    session.permanent = True
    session["qcom_user"] = {
        "user_id": row[0],
        "mobile": row[1]
    }

    return jsonify({
        "status": "success",
        "user_id": row[0]
    })


@app.route("/qcom/check-login")
def qcom_check_login():
    user = session.get("qcom_user")
    if not user:
        return jsonify({"logged_in": False})

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT name FROM QCOM_USERS WHERE id = :1",
        [user["user_id"]]
    )
    row = cur.fetchone()
    cur.close()
    conn.close()

    return jsonify({
        "logged_in": True,
        "name": row[0] if row else ""
    })


@app.route("/keeper/login", methods=["GET", "POST"])
def keeper_login():

    if request.method == "GET":
        return render_template("keeper/login.html")

    username = request.form.get("username")
    password = request.form.get("password")

    if not username or not password:
        return render_template("keeper/login.html", error="Enter credentials")

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT id, password_hash
            FROM QCOM_KEEPERS
            WHERE username = :1
              AND is_active = 1
        """, [username])

        row = cur.fetchone()

        if not row:
            return render_template("keeper/login.html", error="Invalid credentials")

        keeper_id = row[0]
        stored_hash = row[1]

        if not check_password_hash(stored_hash, password):
            return render_template("keeper/login.html", error="Invalid credentials")

        # ✅ Login success
        session.clear()
        session["role"] = "keeper"
        session["keeper_id"] = keeper_id
        session["keeper_username"] = username

        return redirect("/keeper/inventory")

    finally:
        cur.close()
        conn.close()



from firebase_admin import auth

@app.route("/qcom/login/otp", methods=["POST"])
def qcom_login_otp():
    data = request.json or {}
    id_token = data.get("token")
    mobile = data.get("mobile")

    if not id_token or not mobile:
        return jsonify({
            "status": "error",
            "message": "Invalid request"
        }), 400

    # 🔐 Verify Firebase OTP
    try:
        auth.verify_id_token(id_token)
    except Exception:
        return jsonify({
            "status": "error",
            "message": "OTP verification failed"
        }), 401

    conn = get_db_connection()
    cur = conn.cursor()

    # Check user
    cur.execute("""
        SELECT id
        FROM QCOM_USERS
        WHERE mobile = :1
          AND is_active = 'Y'
    """, [mobile])

    row = cur.fetchone()

    if not row:
        # Create user
        cur.execute("""
            INSERT INTO QCOM_USERS (mobile, is_active, created_at)
            VALUES (:1, 'Y', SYSDATE)
        """, [mobile])

        cur.execute("""
            SELECT id
            FROM QCOM_USERS
            WHERE mobile = :1
        """, [mobile])

        user_id = cur.fetchone()[0]
        conn.commit()
    else:
        user_id = row[0]

    cur.close()
    conn.close()

    # 🔐 PERMANENT SESSION (KEY LINE)
    session.permanent = True
    session["qcom_user"] = {
        "user_id": user_id,
        "mobile": mobile
    }

    return jsonify({
        "status": "success",
        "user_id": user_id
    })




@app.route("/qcom/logout")
def qcom_logout():
    session.clear()
    return redirect("/qcom/products")


@app.route("/qcom/account")
@qcom_login_required
def qcom_account():
    user_id = session["qcom_user"]["user_id"]

    conn = get_db_connection()
    cur = conn.cursor()

    # ---------------------------
    # User basic details
    # ---------------------------
    cur.execute("""
        SELECT mobile, name, email
        FROM QCOM_USERS
        WHERE id = :1
    """, [user_id])
    user = cur.fetchone()

    # ---------------------------
    # User addresses (NEW STRUCTURE)
    # ---------------------------
    cur.execute("""
        SELECT
            a.recipient_name,
            a.house_details,
            ar.area_name,
            a.city,
            a.pincode
        FROM QCOM_ADDRESSES a
        LEFT JOIN QCOM_AREAS ar ON ar.area_id = a.area_id
        WHERE a.user_id = :1
        ORDER BY a.created_at DESC
    """, [user_id])

    addresses = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "qcom/account.html",
        user=user,
        addresses=addresses
    )




@app.route("/qcom/profile", methods=["GET", "POST"])
@qcom_login_required
def qcom_profile():
    user_id = session["qcom_user"]["user_id"]
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")

        cur.execute("""
            UPDATE QCOM_USERS
            SET name = :1, email = :2
            WHERE id = :3
        """, [name, email, user_id])
        conn.commit()

    cur.execute("""
        SELECT mobile, name, email
        FROM QCOM_USERS
        WHERE id = :1
    """, [user_id])

    user = cur.fetchone()
    cur.close()
    conn.close()

    return render_template("qcom/profile.html", user=user)

@app.route("/qcom/addresses")
@qcom_login_required
def qcom_addresses():
    user_id = session["qcom_user"]["user_id"]

    conn = get_db_connection()
    cur = conn.cursor()

    # User addresses
    cur.execute("""
        SELECT
            a.id,
            a.recipient_name,
            a.house_details,
            ar.area_name,
            a.city,
            a.pincode,
            a.mobile,
            a.area_id
        FROM QCOM_ADDRESSES a
        LEFT JOIN QCOM_AREAS ar ON ar.area_id = a.area_id
        WHERE a.user_id = :1
        ORDER BY a.created_at DESC
    """, [user_id])
    addresses = cur.fetchall()

    # Areas for dropdown
    cur.execute("""
        SELECT area_id, area_name
        FROM QCOM_AREAS
        ORDER BY area_name
    """)
    areas = cur.fetchall()

    # Pincodes for dropdown
    cur.execute("""
        SELECT DISTINCT pincode
        FROM QCOM_AREAS
        ORDER BY pincode
    """)
    pincodes = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "qcom/addresses.html",
        addresses=addresses,
        areas=areas,
        pincodes=pincodes
    )




@app.route("/qcom/addresses/add", methods=["POST"])
@qcom_login_required
def qcom_add_address():
    user_id = session["qcom_user"]["user_id"]

    recipient_name = request.form.get("recipient_name")
    mobile = request.form.get("mobile")
    house_details = request.form.get("house_details")
    area_id = request.form.get("area_id")
    city = request.form.get("city")
    pincode = request.form.get("pincode")

    if not all([recipient_name, mobile, house_details, area_id, city, pincode]):
        return "All fields are required", 400

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # Insert Address with mobile
        cur.execute("""
            INSERT INTO QCOM_ADDRESSES
            (
                user_id,
                recipient_name,
                mobile,
                house_details,
                area_id,
                city,
                pincode,
                created_at
            )
            VALUES
            (
                :1, :2, :3, :4, :5, :6, :7, SYSDATE
            )
        """, [user_id, recipient_name, mobile, house_details, area_id, city, pincode])

        # Bootstrap profile name (first address only)
        cur.execute("SELECT name FROM QCOM_USERS WHERE id = :1", [user_id])
        row = cur.fetchone()
        current_name = row[0] if row else None

        if not current_name or current_name.strip() == "":
            cur.execute("""
                UPDATE QCOM_USERS
                SET name = :1
                WHERE id = :2
            """, [recipient_name.strip(), user_id])

        conn.commit()

    except Exception as e:
        conn.rollback()
        return f"Database error: {str(e)}", 500

    finally:
        cur.close()
        conn.close()

    return redirect("/qcom/addresses")



@app.route("/qcom/addresses/edit/<int:address_id>", methods=["POST"])
@qcom_login_required
def qcom_edit_address(address_id):
    user_id = session["qcom_user"]["user_id"]

    recipient_name = request.form.get("recipient_name")
    mobile = request.form.get("mobile")
    house_details = request.form.get("house_details")
    area_id = request.form.get("area_id")
    city = request.form.get("city")
    pincode = request.form.get("pincode")

    if not all([recipient_name, mobile, house_details, area_id, city, pincode]):
        return "All fields are required", 400

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            UPDATE QCOM_ADDRESSES
            SET
                recipient_name = :1,
                mobile = :2,
                house_details = :3,
                area_id = :4,
                city = :5,
                pincode = :6
            WHERE id = :7
              AND user_id = :8
        """, [
            recipient_name.strip(),
            mobile.strip(),
            house_details.strip(),
            area_id,
            city.strip(),
            pincode.strip(),
            address_id,
            user_id
        ])

        if cur.rowcount == 0:
            conn.rollback()
            return "Address not found or unauthorized", 404

        conn.commit()

    except Exception as e:
        conn.rollback()
        return f"Database error: {str(e)}", 500

    finally:
        cur.close()
        conn.close()

    return redirect("/qcom/addresses")


@app.route("/qcom/addresses/delete/<int:address_id>", methods=["POST"])
@qcom_login_required
def qcom_delete_address(address_id):
    user_id = session["qcom_user"]["user_id"]

    conn = get_db_connection()
    cur = conn.cursor()

    # User-safe delete
    cur.execute("""
        DELETE FROM QCOM_ADDRESSES
        WHERE id = :1
          AND user_id = :2
    """, [address_id, user_id])

    conn.commit()
    cur.close()
    conn.close()

    return redirect("/qcom/addresses")





@app.route("/qcom/checkout")
@qcom_login_required
def qcom_checkout():
    user_id = session["qcom_user"]["user_id"]

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            a.id,
            a.recipient_name,
            a.mobile,
            a.house_details,
            ar.area_name,
            a.city,
            a.pincode
        FROM QCOM_ADDRESSES a
        LEFT JOIN QCOM_AREAS ar ON ar.area_id = a.area_id
        WHERE a.user_id = :1
        ORDER BY a.created_at DESC
    """, [user_id])

    addresses = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "qcom/checkout.html",
        addresses=addresses
    )



@app.route("/qcom/orders")
@qcom_login_required
def qcom_orders():
    user_id = session["qcom_user"]["user_id"]

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            order_id,
            total_amount,
            status,
            TO_CHAR(created_at, 'DD-MON-YYYY HH24:MI'),
            delivery_name,
            delivery_address,
            delivery_city,
            delivery_pincode
        FROM QCOM_ORDERS
        WHERE user_id = :1
        ORDER BY created_at DESC
    """, [user_id])

    orders = cur.fetchall()
    cur.close()
    conn.close()

    return render_template("qcom/orders.html", orders=orders)


# ==================================================
# QCOM – ACTIVE (UNDELIVERED) ORDERS FOR LIVE TRACKING
# ==================================================
@app.route("/qcom/api/active-orders")
@qcom_login_required
def qcom_active_orders():
    user_id = session["qcom_user"]["user_id"]

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            order_id,
            status,
            TO_CHAR(created_at, 'DD-MON-YYYY HH24:MI'),
            delivery_name,
            delivery_address,
            delivery_city,
            delivery_pincode
        FROM QCOM_ORDERS
        WHERE user_id = :1
          AND status NOT IN ('DELIVERED', 'CANCELLED')
        ORDER BY created_at DESC
    """, [user_id])

    orders = [
        {
            "order_id": r[0],
            "status": r[1],
            "created_at": r[2],
            "name": r[3],
            "address": r[4],
            "city": r[5],
            "pincode": r[6]
        }
        for r in cur.fetchall()
    ]

    cur.close()
    conn.close()

    return jsonify(orders)





@app.route("/qcom/help")
def qcom_help():
    return render_template("qcom/help.html")



# ==================================================
# ADMIN AUTH
# ==================================================

@app.route("/admin/login", methods=["GET", "POST"])
def qcom_admin_login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id, name, password_hash
            FROM QCOM_ADMIN_USERS
            WHERE LOWER(email) = LOWER(:1)
              AND is_active = 1
        """, [email])

        row = cur.fetchone()

        cur.close()
        conn.close()

        if row and check_password_hash(row[2], password):
            session.clear()  # 🔒 prevent stale session issues

            session["is_qcom_admin"] = True
            session["qcom_admin_id"] = row[0]

            # 🔑 IMPORTANT: unified name key
            session["admin_name"] = row[1]

            return redirect("/admin/dashboard")

        return render_template(
            "admin/admin_login.html",
            error="Invalid email or password"
        )

    return render_template("admin/admin_login.html")


@app.route("/admin/logout")
def qcom_admin_logout():
    session.clear()
    return redirect("/admin/login")


@app.route("/qcom/delete-account", methods=["POST"])
@qcom_login_required
def qcom_delete_account():

    user_id = session["qcom_user"]["user_id"]

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # 1️⃣ Delete addresses
        cur.execute("""
            DELETE FROM QCOM_ADDRESSES
            WHERE user_id = :1
        """, [user_id])

        # 2️⃣ Anonymize user
        cur.execute("""
            UPDATE QCOM_USERS
            SET
                name = NULL,
                email = NULL,
                mobile = 'DELETED_' || id,
                is_active = 'N',
                deleted_at = SYSDATE
            WHERE id = :1
        """, [user_id])

        conn.commit()

        # 3️⃣ Clear session
        session.clear()

        return jsonify({"status": "success"})

    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error"}), 500

    finally:
        cur.close()
        conn.close()



@app.route("/admin/dashboard")
def qcom_admin_dashboard():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    return render_template(
        "admin/admin_dashboard.html",
        admin_name=session.get("qcom_admin_name")
    )

# ==================================================
# QCOM – STORES
# ==================================================
@app.route("/qcom/stores")
def qcom_get_stores():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, name, pincode
        FROM QCOM_STORES
        WHERE is_active = 1
        ORDER BY name
    """)

    stores = [
        {"id": r[0], "name": r[1], "pincode": r[2]}
        for r in cur.fetchall()
    ]

    cur.close()
    conn.close()
    return jsonify(stores)




from datetime import datetime

# ==================================================
# QCOM – ORDER CREATION (FINAL)
# - NO STOCK MUTATION HERE
# - Checkout reserves stock elsewhere
# - Payment does NOT affect physical stock
# - Keeper packing is the ONLY place that reduces SYSTEM_STOCK
# ==================================================

def create_qcom_order(order_data, payment_method, payment_id):

    if "qcom_user" not in session:
        raise Exception("Login required to place order")

    user_id = session["qcom_user"]["user_id"]

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # --------------------------------------------------
        # 1. Read SNAPSHOT from order_data (NOT DB)
        # --------------------------------------------------
        delivery_name = order_data["delivery_name"]
        delivery_mobile = order_data["delivery_mobile"]
        account_mobile = order_data["account_mobile"]
        delivery_address = order_data["delivery_address"]
        delivery_city = order_data["delivery_city"]
        delivery_pincode = order_data["delivery_pincode"]

        # --------------------------------------------------
        # 2. Generate ORDER_ID
        # --------------------------------------------------
        cur.execute("SELECT QCOM_ORDERS_SEQ.NEXTVAL FROM dual")
        order_id = cur.fetchone()[0]

        # --------------------------------------------------
        # 3. INSERT ORDER (IMMUTABLE SNAPSHOT)
        # --------------------------------------------------
        cur.execute("""
            INSERT INTO QCOM_ORDERS
            (
                order_id,
                store_id,
                user_id,
                total_amount,
                payment_method,
                payment_id,
                status,
                created_at,
                delivery_name,
                delivery_mobile,
                account_mobile,
                delivery_address,
                delivery_city,
                delivery_pincode
            )
            VALUES
            (
                :1, :2, :3, :4, :5, :6,
                'PLACED', SYSDATE,
                :7, :8, :9, :10, :11, :12
            )
        """, [
            order_id,
            order_data["store_id"],
            user_id,
            order_data["grand_total"],
            payment_method,
            payment_id,
            delivery_name,
            delivery_mobile,
            account_mobile,
            delivery_address,
            delivery_city,
            delivery_pincode
        ])

        # --------------------------------------------------
        # 4. INSERT ITEMS (unchanged)
        # --------------------------------------------------
        for item in order_data["cart"]:

            product_id = int(item["id"])
            variant_id = item.get("variant_id")
            qty = int(item["qty"])

            cur.execute("""
                SELECT price, offer_active, offer_type, offer_value
                FROM QCOM_PRODUCTS
                WHERE id = :1
            """, [product_id])

            prow = cur.fetchone()
            if not prow:
                raise Exception("Invalid product during order")

            base_price = float(prow[0])
            final_price = base_price

            if prow[1] == 'Y' and prow[2] and prow[3]:
                if prow[2] == "PERCENT":
                    final_price = base_price * (1 - float(prow[3]) / 100)
                elif prow[2] == "FLAT":
                    final_price = base_price - float(prow[3])

            final_price = round(max(final_price, 0), 2)

            variant_label = None
            variant_price = None

            if variant_id:
                cur.execute("""
                    SELECT option_value, price
                    FROM QCOM_PRODUCT_OPTION_VALUES
                    WHERE id = :1
                """, [int(variant_id)])

                vrow = cur.fetchone()
                if not vrow:
                    raise Exception("Invalid variant during order")

                variant_label = vrow[0]
                variant_price = round(float(vrow[1]), 2)
                final_price = variant_price

            cur.execute("""
                INSERT INTO QCOM_ORDER_ITEMS
                (
                    id,
                    order_id,
                    product_id,
                    variant_id,
                    variant_label,
                    variant_price,
                    quantity,
                    price
                )
                VALUES
                (
                    QCOM_ORDER_ITEMS_SEQ.NEXTVAL,
                    :1, :2, :3, :4, :5, :6, :7
                )
            """, [
                order_id,
                product_id,
                variant_id,
                variant_label,
                variant_price,
                qty,
                final_price
            ])

        conn.commit()
        return f"QC{order_id:06d}"

    except Exception:
        conn.rollback()
        raise

    finally:
        cur.close()
        conn.close()




# ==================================================
# QCOM – PAYMENT VERIFY
# ==================================================
import json

@app.route("/qcom/verify_payment", methods=["POST"])
def qcom_verify_payment():
    conn = None
    cur = None

    try:
        data = request.json
        client_cart = data.get("cart")

        if "qcom_user" not in session:
            return jsonify({"status": "error", "message": "Login required"}), 401

        user_id = session["qcom_user"]["user_id"]

        # -------------------------------
        # SERVER AUTHORITY (PRICE VALIDATION)
        # -------------------------------
        validated_cart, server_items_total = validate_and_reprice_cart(client_cart)

        conn = get_db_connection()
        cur = conn.cursor()

        # ==================================================
        # 🔴 FETCH DELIVERY SNAPSHOT (FIX FOR COD FAILURE)
        # SAME AS RAZORPAY FLOW
        # ==================================================
        cur.execute("""
            SELECT
                a.recipient_name,
                a.mobile,
                a.house_details,
                ar.area_name,
                a.city,
                a.pincode,
                u.mobile
            FROM QCOM_ADDRESSES a
            LEFT JOIN QCOM_AREAS ar ON ar.area_id = a.area_id
            JOIN QCOM_USERS u ON u.id = a.user_id
            WHERE a.id = :1 AND a.user_id = :2
        """, [int(data.get("address_id")), user_id])

        addr = cur.fetchone()
        if not addr:
            raise Exception("Invalid delivery address")

        delivery_snapshot = {
            "delivery_name": addr[0],
            "delivery_mobile": addr[1],
            "delivery_address": f"{addr[2]}, {addr[3]}",
            "delivery_city": addr[4],
            "delivery_pincode": addr[5],
            "account_mobile": addr[6]
        }

        # ==================================================
        # BUILD ORDER DATA (NOW COMPLETE)
        # ==================================================
        order_data = {
            "store_id": data.get("store_id"),
            "address_id": data.get("address_id"),
            "cart": validated_cart,
            "items_total": server_items_total,
            "gst": data.get("gst"),
            "delivery_charge": data.get("delivery_charge"),
            "grand_total": data.get("grand_total"),

            # REQUIRED IMMUTABLE SNAPSHOT
            **delivery_snapshot
        }

        # ==================================================
        # RESERVE STOCK FOR COD
        # ==================================================
        for item in validated_cart:
            product_id = int(item["id"])
            qty = int(item["qty"])
            variant_id = item.get("variant_id")

            # -------- VARIANT --------
            if variant_id:
                cur.execute("""
                    UPDATE QCOM_PRODUCT_OPTION_VALUES
                    SET RESERVED_STOCK = NVL(RESERVED_STOCK,0) + :qty
                    WHERE id = :id
                      AND (NVL(SYSTEM_STOCK,0) - NVL(RESERVED_STOCK,0)) >= :qty
                """, {
                    "id": int(variant_id),
                    "qty": qty
                })

                if cur.rowcount == 0:
                    raise Exception("Variant out of stock")

            # -------- BASE PRODUCT --------
            cur.execute("""
                UPDATE QCOM_PRODUCTS
                SET RESERVED_STOCK = NVL(RESERVED_STOCK,0) + :qty
                WHERE id = :id
                  AND (NVL(SYSTEM_STOCK,0) - NVL(RESERVED_STOCK,0)) >= :qty
            """, {
                "id": product_id,
                "qty": qty
            })

            if cur.rowcount == 0:
                raise Exception("Product out of stock")

        # ==================================================
        # CREATE ORDER (NOW SAFE)
        # ==================================================
        order_no = create_qcom_order(
            order_data=order_data,
            payment_method="COD",
            payment_id="COD"
        )

        conn.commit()

        return jsonify({
            "status": "success",
            "order_no": order_no
        })

    except Exception as e:
        if conn:
            conn.rollback()

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 409

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()



@app.route("/qcom/create-order-intent", methods=["POST"])
def qcom_create_order_intent():
    data = request.json

    # Save intent in session (same pattern as ecommerce)
    session["qcom_order_intent"] = data

    return jsonify({
        "order_id": str(uuid.uuid4()),
        "order_no": "QC-TEMP",
        "amount": data["grand_total"]
    })



# reuse same keys as ecommerce
razorpay_client = razorpay.Client(
    auth=(
        os.getenv("RAZORPAY_KEY_ID"),
        os.getenv("RAZORPAY_KEY_SECRET")
    )
)

from datetime import datetime
import uuid
import json
import os

@app.route("/qcom/create-razorpay-order", methods=["POST"])
def qcom_create_razorpay_order():

    if "qcom_user" not in session:
        return jsonify({"status": "error", "message": "Login required"}), 401

    data = request.json
    user_id = session["qcom_user"]["user_id"]

    client_cart = data.get("cart")
    if not client_cart:
        return jsonify({"status": "error", "message": "Cart is empty"}), 400

    # ==================================================
    # SERVER PRICE VALIDATION
    # ==================================================
    try:
        validated_cart, server_items_total = validate_and_reprice_cart(client_cart)
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Pricing validation failed: {str(e)}"
        }), 400

    client_items_total = float(data.get("items_total", 0))
    if abs(server_items_total - client_items_total) > 0.5:
        return jsonify({
            "status": "error",
            "message": "Prices have changed. Please refresh your cart."
        }), 400

    # ==================================================
    # TOTAL CALCULATION
    # ==================================================
    try:
        server_gst = round(server_items_total * 0.18, 2)
        server_delivery = float(data.get("delivery_charge", 0))
        server_grand_total = round(server_items_total + server_gst + server_delivery, 2)
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Total calculation failed: {str(e)}"
        }), 400

    # ==================================================
    # Razorpay keys
    # ==================================================
    key_id = os.getenv("RAZORPAY_KEY_ID")
    key_secret = os.getenv("RAZORPAY_KEY_SECRET")

    if not key_id or not key_secret:
        return jsonify({
            "status": "error",
            "message": "Payment gateway configuration error"
        }), 500

    attempt_id = uuid.uuid4().hex
    pending_key = f"qcom:pending_order:{attempt_id}"

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # ==================================================
        # STEP 1 — FETCH DELIVERY SNAPSHOT (CRITICAL FIX)
        # ==================================================
        cur.execute("""
            SELECT
                a.recipient_name,
                a.mobile,
                a.house_details,
                ar.area_name,
                a.city,
                a.pincode,
                u.mobile
            FROM QCOM_ADDRESSES a
            LEFT JOIN QCOM_AREAS ar ON ar.area_id = a.area_id
            JOIN QCOM_USERS u ON u.id = a.user_id
            WHERE a.id = :1 AND a.user_id = :2
        """, [int(data.get("address_id")), user_id])

        addr = cur.fetchone()
        if not addr:
            raise Exception("Invalid delivery address")

        delivery_snapshot = {
            "delivery_name": addr[0],
            "delivery_mobile": addr[1],
            "delivery_address": f"{addr[2]}, {addr[3]}",
            "delivery_city": addr[4],
            "delivery_pincode": addr[5],
            "account_mobile": addr[6]
        }

        # ==================================================
        # STEP 2 — RESERVE STOCK
        # ==================================================
        for item in validated_cart:
            product_id = int(item["id"])
            qty = int(item["qty"])
            variant_id = item.get("variant_id")

            if variant_id:
                cur.execute("""
                    UPDATE QCOM_PRODUCT_OPTION_VALUES
                    SET RESERVED_STOCK = NVL(RESERVED_STOCK,0) + :qty
                    WHERE id = :id
                      AND (NVL(SYSTEM_STOCK,0) - NVL(RESERVED_STOCK,0)) >= :qty
                """, {"id": int(variant_id), "qty": qty})

                if cur.rowcount == 0:
                    raise Exception("Variant out of stock while reserving")

            cur.execute("""
                UPDATE QCOM_PRODUCTS
                SET RESERVED_STOCK = NVL(RESERVED_STOCK,0) + :qty
                WHERE id = :id
                  AND (NVL(SYSTEM_STOCK,0) - NVL(RESERVED_STOCK,0)) >= :qty
            """, {"id": product_id, "qty": qty})

            if cur.rowcount == 0:
                raise Exception("Product out of stock while reserving")

        conn.commit()

        # ==================================================
        # STEP 3 — SAVE SNAPSHOT TO REDIS
        # ==================================================
        pending_order = {
            "attempt_id": attempt_id,
            "user_id": user_id,
            "store_id": data.get("store_id"),
            "address_id": data.get("address_id"),
            "cart": validated_cart,
            "items_total": server_items_total,
            "gst": server_gst,
            "delivery_charge": server_delivery,
            "grand_total": server_grand_total,
            "payment_method": data.get("payment_method"),
            "created_at": datetime.utcnow().isoformat(),

            # 🔒 IMMUTABLE DELIVERY DATA
            **delivery_snapshot
        }

        redis_client.set(pending_key, json.dumps(pending_order), ex=600)

        # ==================================================
        # STEP 4 — RECORD PAYMENT ATTEMPT
        # ==================================================
        cur.execute("""
            INSERT INTO QCOM_PAYMENT_ATTEMPTS
            (
                attempt_id,
                user_id,
                store_id,
                amount,
                status,
                pending_key,
                order_snapshot,
                created_at
            )
            VALUES
            (
                :1, :2, :3, :4,
                'PENDING',
                :5,
                :6,
                SYSDATE
            )
        """, [
            attempt_id,
            user_id,
            int(data.get("store_id")),
            float(server_grand_total),
            pending_key,
            json.dumps(pending_order)
        ])

        conn.commit()

    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error", "message": str(e)}), 409

    finally:
        cur.close()
        conn.close()

    # ==================================================
    # STEP 5 — CREATE RAZORPAY ORDER
    # ==================================================
    amount_paise = int(round(server_grand_total * 100))

    try:
        razorpay_order = razorpay_client.order.create({
            "amount": amount_paise,
            "currency": "INR",
            "payment_capture": 1
        })
    except Exception:
        release_reserved_stock_from_cart(validated_cart)
        return jsonify({
            "status": "error",
            "message": "Unable to create payment order. Please try again."
        }), 400

    return jsonify({
        "razorpay_order_id": razorpay_order["id"],
        "amount": amount_paise,
        "currency": "INR",
        "key": key_id,
        "pending_key": pending_key,
        "attempt_id": attempt_id
    })


from redis_client import get_pending_order, delete_pending_order
from flask import request, jsonify
import json

@app.route("/qcom/verify-razorpay-payment", methods=["POST"])
def qcom_verify_razorpay_payment():
    data = request.json

    razorpay_payment_id = data.get("razorpay_payment_id")
    pending_key = data.get("pending_key")
    attempt_id = data.get("attempt_id")

    # -------------------------------
    # Idempotency
    # -------------------------------
    if redis_client.get(f"qcom:payment:{razorpay_payment_id}"):
        return jsonify({"status": "failed", "message": "Duplicate payment"}), 400

    raw = redis_client.get(pending_key)
    if not raw:
        return jsonify({"status": "failed", "message": "Order expired"}), 400

    order_data = json.loads(raw)

    # Inject session (legacy dependency)
    session["qcom_user"] = {
        "user_id": order_data["user_id"]
    }

    # -------------------------------
    # Create final order (NO STOCK)
    # -------------------------------
    order_no = create_qcom_order(
        order_data=order_data,
        payment_method="RAZORPAY",
        payment_id=razorpay_payment_id
    )

    # -------------------------------
    # Mark payment success
    # -------------------------------
    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            UPDATE QCOM_PAYMENT_ATTEMPTS
            SET status = 'SUCCESS',
                razorpay_payment_id = :1,
                updated_at = SYSDATE
            WHERE attempt_id = :2
        """, [
            razorpay_payment_id,
            attempt_id
        ])

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cur.close()
        conn.close()

    # -------------------------------
    # Final bookkeeping
    # -------------------------------
    redis_client.set(
        f"qcom:payment:{razorpay_payment_id}",
        "1",
        ex=86400
    )
    redis_client.delete(pending_key)

    return jsonify({
        "status": "success",
        "order_no": order_no
    })



@app.route("/admin/qcom/orders")
def admin_qcom_orders():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    conn = get_db_connection()
    cur = conn.cursor()

    # -----------------------------
    # Final Orders (Business Orders)
    # -----------------------------
    cur.execute("""
        SELECT
            order_id,
            store_id,
            email,
            total_amount,
            payment_method,
            status,
            TO_CHAR(created_at, 'DD-MON-YYYY HH24:MI')
        FROM QCOM_ORDERS
        WHERE status != 'DELIVERED'
        ORDER BY created_at DESC
    """)
    orders = cur.fetchall()

    # =============================
    # Payment Attempts Pagination
    # =============================
    page = int(request.args.get("pay_page", 1))
    per_page = 25
    offset = (page - 1) * per_page

    # ---- Total Count ----
    cur.execute("""
        SELECT COUNT(*)
        FROM QCOM_PAYMENT_ATTEMPTS
    """)
    total_attempts = cur.fetchone()[0]
    total_pages = (total_attempts + per_page - 1) // per_page

    # ---- Paginated Data ----
    cur.execute("""
        SELECT
            p.attempt_id,
            u.name,
            u.mobile,
            p.store_id,
            p.amount,
            p.status,
            p.razorpay_order_id,
            p.razorpay_payment_id,
            TO_CHAR(p.created_at, 'DD-MON-YYYY HH24:MI'),
            TO_CHAR(p.updated_at, 'DD-MON-YYYY HH24:MI')
        FROM QCOM_PAYMENT_ATTEMPTS p
        LEFT JOIN QCOM_USERS u
            ON u.id = p.user_id
        ORDER BY p.created_at DESC
        OFFSET :offset ROWS FETCH NEXT :limit ROWS ONLY
    """, {
        "offset": offset,
        "limit": per_page
    })

    payment_attempts = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "admin/admin_orders.html",
        orders=orders,
        payment_attempts=payment_attempts,
        pay_page=page,
        pay_total_pages=total_pages
    )



@app.route("/qcom/orders/<int:order_id>")
@qcom_login_required
def qcom_order_detail(order_id):
    user_id = session["qcom_user"]["user_id"]

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # -------------------------------------------------
        # Fetch Order (WITH DELIVERY + ACCOUNT MOBILE)
        # -------------------------------------------------
        cur.execute("""
            SELECT
                order_id,                           -- 0
                total_amount,                       -- 1
                payment_method,                     -- 2
                payment_id,                         -- 3
                status,                             -- 4
                TO_CHAR(created_at, 'DD-MON-YYYY HH24:MI'), -- 5
                delivery_name,                      -- 6
                delivery_mobile,                    -- 7   NEW
                account_mobile,                     -- 8   NEW
                delivery_address,                   -- 9
                delivery_city,                      -- 10
                delivery_pincode                    -- 11
            FROM QCOM_ORDERS
            WHERE order_id = :1
              AND user_id = :2
        """, [order_id, user_id])

        order = cur.fetchone()

        if not order:
            return "Order not found", 404

        # -------------------------------------------------
        # Fetch Order Items (same image logic)
        # -------------------------------------------------
        cur.execute("""
            SELECT
                p.name,
                (
                    SELECT i.image_path
                    FROM QCOM_PRODUCT_IMAGES i
                    WHERE i.product_id = p.id
                    ORDER BY i.id
                    FETCH FIRST 1 ROWS ONLY
                ) AS image,
                oi.quantity,
                oi.price,
                (oi.quantity * oi.price) AS line_total
            FROM QCOM_ORDER_ITEMS oi
            JOIN QCOM_PRODUCTS p ON p.id = oi.product_id
            WHERE oi.order_id = :1
            ORDER BY oi.id
        """, [order_id])

        items = cur.fetchall()

        return render_template(
            "qcom/order_detail.html",
            order=order,
            items=items
        )

    finally:
        cur.close()
        conn.close()




# ==================================================
# ADMIN – QCOM ORDER DETAILS (WITH DELIVERY CONTACT)
# ==================================================
@app.route("/admin/qcom/orders/<int:order_id>")
def admin_qcom_order_details(order_id):
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    conn = get_db_connection()
    cur = conn.cursor()

    # ---------- ORDER HEADER ----------
    cur.execute("""
        SELECT
            order_id,              -- 0
            store_id,              -- 1
            email,                 -- 2
            total_amount,          -- 3
            payment_method,        -- 4
            payment_id,            -- 5
            status,                -- 6
            TO_CHAR(created_at, 'DD-MON-YYYY HH24:MI'), -- 7
            delivery_name,         -- 8
            delivery_mobile,       -- 9
            account_mobile,        -- 10
            delivery_address,      -- 11
            delivery_city,         -- 12
            delivery_pincode       -- 13
        FROM QCOM_ORDERS
        WHERE order_id = :1
    """, [order_id])

    order = cur.fetchone()
    if not order:
        cur.close()
        conn.close()
        return "Order not found", 404

    # ---------- ITEMS ----------
    cur.execute("""
        SELECT
            p.name,
            oi.variant_label,
            oi.quantity,
            oi.price,
            (oi.quantity * oi.price) AS line_total
        FROM QCOM_ORDER_ITEMS oi
        JOIN QCOM_PRODUCTS p ON p.id = oi.product_id
        WHERE oi.order_id = :1
        ORDER BY oi.id
    """, [order_id])

    items = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "admin/admin_order_details.html",   # use your correct filename
        order=order,
        items=items
    )



# ==================================================
# ADMIN – UPDATE QCOM ORDER STATUS (REDIS + PUSH)
# ==================================================
@app.route("/admin/qcom/orders/<int:order_id>/status", methods=["POST"])
def admin_update_qcom_order_status(order_id):

    print("STATUS ROUTE HIT", order_id)

    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    new_status = request.form.get("status")

    if new_status not in QCOM_ORDER_STATUSES:
        return "Invalid status", 400

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # --------------------------------------------------
        # 1. Update Oracle DB (SOURCE OF TRUTH)
        # --------------------------------------------------
        cur.execute("""
            UPDATE QCOM_ORDERS
            SET status = :1
            WHERE order_id = :2
        """, [new_status, order_id])

        # --------------------------------------------------
        # 2. Fetch user_id (DB ONLY)
        # --------------------------------------------------
        cur.execute("""
            SELECT user_id
            FROM QCOM_ORDERS
            WHERE order_id = :1
        """, [order_id])

        row = cur.fetchone()
        if not row:
            raise Exception("Order not found")

        user_id = row[0]

        # IMPORTANT — COMMIT FIRST
        conn.commit()

    except Exception as e:
        conn.rollback()
        print("Admin DB status update error:", e)
        return "Status update failed", 500

    finally:
        cur.close()
        conn.close()

    # --------------------------------------------------
    # 3. Redis update (BEST EFFORT — DO NOT FAIL REQUEST)
    # --------------------------------------------------
    try:
        if new_status == "DELIVERED":
            delete_order_status(order_id)
        else:
            set_order_status(
                order_id,
                {
                    "order_id": order_id,
                    "user_id": user_id,
                    "status": new_status,
                    "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                },
                ttl=7200
            )
    except Exception as re:
        print("Redis update failed for order", order_id, ":", re)

    # --------------------------------------------------
    # 4. Push Notification (NON-BLOCKING)
    # --------------------------------------------------
    try:

        STATUS_MESSAGES = {
            "CONFIRMED": "Your order has been confirmed ✅",
            "PACKED": "Your order is packed 📦",
            "OUT_FOR_DELIVERY": "Rider is on the way 🛵",
            "DELIVERED": "Order delivered successfully 🎉",
            "CANCELLED": "Your order was cancelled ❌"
        }

        if new_status in STATUS_MESSAGES:
            push_to_user(
                user_id,
                f"Order QC{order_id:06d}",
                STATUS_MESSAGES[new_status],
                {
                    "type": "order_status",
                    "order_id": str(order_id),
                    "status": new_status
                }
            )

    except Exception as e:
        print("Push error (STATUS):", e)

    return redirect(f"/admin/qcom/orders/{order_id}")


# ==================================================
# QCOM – PRODUCTS API (CATEGORY + FESTIVAL SUPPORT)
# ==================================================
@app.route("/qcom/api/products/<int:store_id>")
def qcom_api_products(store_id):
    category_id = request.args.get("category_id")
    festival_id = request.args.get("festival_id")
    limit = request.args.get("limit", 12, type=int)
    MAX_LIMIT = 12
    limit = min(limit, MAX_LIMIT)

    randomize = request.args.get("random")

    conn = get_db_connection()
    cur = conn.cursor()

    # ----------------------------------------
    # BASE QUERY (🔥 NEW STOCK CALCULATION)
    # ----------------------------------------
    query = """
        SELECT
            p.id,
            p.name,
            p.price,

            -- 🔑 LIVE AVAILABLE STOCK
            (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) AS stock_qty,

            p.offer_active,
            p.offer_type,
            p.offer_value,
            p.offer_label,
            (
                SELECT i.image_path
                FROM QCOM_PRODUCT_IMAGES i
                WHERE i.product_id = p.id
                ORDER BY i.id
                FETCH FIRST 1 ROWS ONLY
            ) AS image
        FROM QCOM_PRODUCTS p
        WHERE p.is_active = 1
          AND p.store_id = :store_id
    """

    params = {"store_id": store_id}

    # ----------------------------------------
    # FESTIVAL FILTER (PRIORITY)
    # ----------------------------------------
    if festival_id:
        query += """
            AND EXISTS (
                SELECT 1
                FROM QCOM_FESTIVAL_PRODUCTS fp
                WHERE fp.product_id = p.id
                  AND fp.festival_id = :festival_id
                  AND fp.is_active = 'Y'
            )
        """
        params["festival_id"] = festival_id

    # ----------------------------------------
    # CATEGORY FILTER
    # ----------------------------------------
    elif category_id:
        query += " AND p.category_id = :category_id"
        params["category_id"] = category_id

    # ----------------------------------------
    # ORDERING
    # ----------------------------------------
    if randomize:
        query += " ORDER BY DBMS_RANDOM.VALUE"
    else:
        query += " ORDER BY p.created_at DESC"

    # ----------------------------------------
    # LIMIT
    # ----------------------------------------
    if limit:
        query += f" FETCH FIRST {limit} ROWS ONLY"

    cur.execute(query, params)
    rows = cur.fetchall()

    products = []

    for r in rows:
        original_price = float(r[2])
        final_price = original_price

        offer_active = r[4]
        offer_type = r[5]
        offer_value = r[6]

        if offer_active == "Y" and offer_type and offer_value:
            offer_value = float(offer_value)
            if offer_type == "PERCENT":
                final_price = original_price * (1 - offer_value / 100)
            elif offer_type == "FLAT":
                final_price = original_price - offer_value

        final_price = round(max(final_price, 0), 2)

        products.append({
            "id": r[0],
            "name": r[1],
            "price": round(original_price, 2),
            "final_price": final_price,

            # 🔑 CALCULATED AVAILABLE STOCK
            "stock_qty": int(r[3]),

            "offer_active": offer_active,
            "offer_type": offer_type,
            "offer_value": offer_value,
            "offer_label": r[7],
            "image": r[8]
        })

    cur.close()
    conn.close()

    return jsonify(products)



@app.route("/qcom/product/<int:product_id>")
def qcom_product_detail(product_id):
    conn = get_db_connection()
    cur = conn.cursor()

    # --------------------------------------------------
    # MAIN PRODUCT
    # --------------------------------------------------
    cur.execute("""
        SELECT
            id,
            name,
            description,
            price,
            (NVL(system_stock,0) - NVL(reserved_stock,0)) AS stock_qty,
            category_id,
            offer_active,
            offer_type,
            offer_value,
            offer_label
        FROM QCOM_PRODUCTS
        WHERE id = :1
          AND is_active = 1
    """, [product_id])

    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        return redirect("/qcom/products")

    description = row[2].read() if row[2] else ""

    original_price = float(row[3])
    final_price = original_price

    if row[6] == 'Y' and row[7] and row[8]:
        if row[7] == "PERCENT":
            final_price = original_price * (1 - float(row[8]) / 100)
        elif row[7] == "FLAT":
            final_price = original_price - float(row[8])

    final_price = max(final_price, 0)
    category_id = row[5]

    # --------------------------------------------------
    # PRODUCT IMAGES
    # --------------------------------------------------
    cur.execute("""
        SELECT image_path
        FROM QCOM_PRODUCT_IMAGES
        WHERE product_id = :1
        ORDER BY id
    """, [product_id])
    images = [r[0] for r in cur.fetchall()]

    # --------------------------------------------------
    # PRODUCT META
    # --------------------------------------------------
    cur.execute("""
        SELECT meta_key, meta_value
        FROM QCOM_PRODUCT_META
        WHERE product_id = :1
          AND is_active = 'Y'
        ORDER BY id
    """, [product_id])
    product_meta = [{"key": r[0], "value": r[1]} for r in cur.fetchall()]

    # --------------------------------------------------
    # VARIANTS
    # --------------------------------------------------
    cur.execute("""
        SELECT
            o.option_name,
            ov.id,
            ov.option_value,
            ov.price,
            (NVL(ov.system_stock,0) - NVL(ov.reserved_stock,0)) AS stock_qty
        FROM QCOM_PRODUCT_OPTIONS o
        JOIN QCOM_PRODUCT_OPTION_VALUES ov
          ON o.id = ov.option_id
        WHERE o.product_id = :1
          AND o.is_active = 'Y'
          AND ov.is_active = 'Y'
        ORDER BY ov.id
    """, [product_id])

    variant_rows = cur.fetchall()
    option_name = variant_rows[0][0] if variant_rows else None

    variants = [{
        "id": f"BASE-{row[0]}",
        "label": row[1],
        "price": round(final_price, 2),
        "stock_qty": int(row[4]),
        "is_base": True
    }]

    for r in variant_rows:
        variants.append({
            "id": r[1],
            "label": r[2],
            "price": float(r[3]),
            "stock_qty": int(r[4]),
            "is_base": False
        })

    # --------------------------------------------------
    # 🔥 FBT PRODUCTS (FIXED STOCK)
    # --------------------------------------------------
    cur.execute("""
        SELECT
            p.id,
            p.name,
            p.price,
            (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) AS stock_qty,
            p.offer_active,
            p.offer_type,
            p.offer_value,
            (
                SELECT i.image_path
                FROM QCOM_PRODUCT_IMAGES i
                WHERE i.product_id = p.id
                FETCH FIRST 1 ROWS ONLY
            ) AS image
        FROM QCOM_PRODUCT_BUNDLES b
        JOIN QCOM_PRODUCTS p
            ON p.id = b.related_id
        WHERE b.product_id = :1
          AND b.is_active = 'Y'
          AND p.is_active = 1
    """, [product_id])

    related_products = []
    for r in cur.fetchall():
        base_price = float(r[2])
        final = base_price

        if r[4] == 'Y' and r[5] and r[6]:
            if r[5] == "PERCENT":
                final = base_price * (1 - float(r[6]) / 100)
            elif r[5] == "FLAT":
                final = base_price - float(r[6])

        related_products.append({
            "id": r[0],
            "name": r[1],
            "price": round(base_price, 2),
            "final_price": round(max(final, 0), 2),
            "image": r[7],
            "stock_qty": int(r[3])  # 🔴 critical fix
        })

    # --------------------------------------------------
    # SIMILAR PRODUCTS (unchanged)
    # --------------------------------------------------
    cur.execute("""
        SELECT
            p.id, p.name, p.price,
            p.offer_active, p.offer_type, p.offer_value,
            (
                SELECT i.image_path
                FROM QCOM_PRODUCT_IMAGES i
                WHERE i.product_id = p.id
                FETCH FIRST 1 ROWS ONLY
            ) AS image
        FROM QCOM_PRODUCTS p
        WHERE p.category_id = :category_id
          AND p.id != :product_id
          AND p.is_active = 1
        ORDER BY DBMS_RANDOM.VALUE
        FETCH FIRST 6 ROWS ONLY
    """, {"category_id": category_id, "product_id": product_id})

    similar_products = []
    for r in cur.fetchall():
        base_price = float(r[2])
        final = base_price
        if r[3] == 'Y' and r[4] and r[5]:
            if r[4] == "PERCENT":
                final = base_price * (1 - float(r[5]) / 100)
            elif r[4] == "FLAT":
                final = base_price - float(r[5])

        similar_products.append({
            "id": r[0],
            "name": r[1],
            "price": round(base_price, 2),
            "final_price": round(max(final, 0), 2),
            "image": r[6]
        })

    cur.close()
    conn.close()

    return render_template(
        "qcom/product_detail.html",
        product={
            "id": row[0],
            "name": row[1],
            "description": description,
            "price": round(original_price, 2),
            "final_price": round(final_price, 2),
            "stock_qty": int(row[4]),
            "offer_active": row[6],
            "offer_type": row[7],
            "offer_value": row[8],
            "offer_label": row[9],
            "images": images
        },
        product_meta=product_meta,
        related_products=related_products,
        similar_products=similar_products,
        option_name=option_name,
        variants=variants
    )




@app.route("/qcom/products")
def qcom_products_page():
    return render_template("qcom/products.html")




@app.route("/qcom/cart")
def qcom_cart_page():
    return render_template("qcom/cart.html")


@app.route("/qcom/checkout")
def qcom_checkout_page():
    return render_template("qcom/checkout.html")


@app.route("/qcom/order-success")
def qcom_order_success_page():
    order_no = request.args.get("order")
    if not order_no:
        return redirect("/")
    return render_template(
        "qcom/order_success.html",
        order_no=order_no
    )




# ==================================================
# ADMIN – PRODUCTS LIST (PHYSICAL STOCK VIEW)
# ==================================================
@app.route("/admin/products")
def qcom_admin_products():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    search = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)

    per_page = 20
    offset = (page - 1) * per_page

    LOW_STOCK_THRESHOLD = 10

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        base_where = "WHERE 1=1"
        params = {}

        if search:
            base_where += " AND LOWER(p.name) LIKE :search"
            params["search"] = f"%{search.lower()}%"

        # -----------------------------
        # TOTAL COUNT
        # -----------------------------
        cur.execute(f"""
            SELECT COUNT(*)
            FROM QCOM_PRODUCTS p
            {base_where}
        """, params)

        total_count = cur.fetchone()[0]
        total_pages = max(1, (total_count + per_page - 1) // per_page)

        # -----------------------------
        # PAGED PRODUCTS
        # -----------------------------
        cur.execute(f"""
            SELECT
                p.id,
                p.store_id,
                p.name,
                c.name AS category_name,
                p.price,
                p.is_active,
                NVL(p.system_stock,0),
                NVL(p.reserved_stock,0),
                p.sku_code,
                p.barcode
            FROM QCOM_PRODUCTS p
            LEFT JOIN QCOM_CATEGORIES c
                ON c.id = p.category_id
            {base_where}
            ORDER BY p.created_at DESC
            OFFSET :offset ROWS FETCH NEXT :limit ROWS ONLY
        """, {
            **params,
            "offset": offset,
            "limit": per_page
        })

        rows = cur.fetchall()
        products = []

        for r in rows:
            product_id = r[0]

            base_system_stock = int(r[6] or 0)
            base_reserved_stock = int(r[7] or 0)
            base_available_stock = base_system_stock - base_reserved_stock

            # -----------------------------
            # FETCH VARIANTS
            # -----------------------------
            cur.execute("""
                SELECT
                    ov.id,
                    ov.option_value,
                    ov.price,
                    NVL(ov.system_stock,0),
                    NVL(ov.reserved_stock,0),
                    ov.sku_code,
                    ov.barcode
                FROM QCOM_PRODUCT_OPTIONS o
                JOIN QCOM_PRODUCT_OPTION_VALUES ov
                  ON o.id = ov.option_id
                WHERE o.product_id = :1
                  AND o.is_active = 'Y'
                  AND ov.is_active = 'Y'
                ORDER BY ov.id
            """, [product_id])

            variant_rows = cur.fetchall()

            variants = []
            has_low_stock = False

            for v in variant_rows:
                v_system = int(v[3] or 0)
                v_reserved = int(v[4] or 0)

                if v_system < LOW_STOCK_THRESHOLD:
                    has_low_stock = True

                variants.append({
                    "id": v[0],
                    "label": v[1],
                    "price": float(v[2] or 0),
                    "system_stock": v_system,
                    "reserved_stock": v_reserved,
                    "available_stock": v_system - v_reserved,
                    "sku_code": v[5],
                    "barcode": v[6],
                    "is_low": v_system < LOW_STOCK_THRESHOLD
                })

            # -----------------------------
            # TOTAL PHYSICAL STOCK
            # -----------------------------
            if variants:
                actual_stock = sum(v["system_stock"] for v in variants)
            else:
                actual_stock = base_system_stock
                if actual_stock < LOW_STOCK_THRESHOLD:
                    has_low_stock = True

            products.append({
                "id": r[0],
                "store_id": r[1],
                "name": r[2],
                "category": r[3],
                "price": float(r[4] or 0),
                "is_active": r[5],

                "base_system_stock": base_system_stock,
                "base_reserved_stock": base_reserved_stock,
                "base_available_stock": base_available_stock,

                "base_sku": r[8],
                "base_barcode": r[9],

                "actual_stock": actual_stock,

                "variants": variants,
                "has_variants": True if variants else False,
                "has_low_stock": has_low_stock
            })

        return render_template(
            "admin/admin_products.html",
            products=products,
            admin_name=session.get("admin_name"),
            search=search,
            page=page,
            total_pages=total_pages,
            total_count=total_count
        )

    finally:
        cur.close()
        conn.close()


@app.route("/admin/products/add", methods=["GET", "POST"])
def qcom_admin_add_product():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    prefill_barcode = request.args.get("barcode")
    conn = get_db_connection()
    cur = conn.cursor()

    # --------------------------------------------------
    # Load ACTIVE PARENT CATEGORIES
    # --------------------------------------------------
    cur.execute("""
        SELECT id, name
        FROM QCOM_CATEGORIES
        WHERE parent_id IS NULL
          AND is_active = 'Y'
        ORDER BY name
    """)
    categories = cur.fetchall()

    # --------------------------------------------------
    # Load ACTIVE FESTIVALS
    # --------------------------------------------------
    cur.execute("""
        SELECT id, name
        FROM QCOM_FESTIVALS
        WHERE is_active = 'Y'
        ORDER BY created_at DESC
    """)
    festivals = cur.fetchall()

    # ==================================================
    # POST – SAVE BASE PRODUCT
    # ==================================================
    if request.method == "POST":
        try:
            store_id = request.form.get("store_id")
            category_id = request.form.get("category_id")
            subcategory_id = request.form.get("subcategory_id")

            name = request.form.get("name")
            description = request.form.get("description")
            price = float(request.form.get("price") or 0)

            physical_stock = int(request.form.get("stock_qty") or 0)

            brand_name = request.form.get("brand_name", "").strip()
            festival_ids = request.form.getlist("festival_ids")

            sku_code = request.form.get("sku_code")
            barcode = request.form.get("barcode")

            # ---------------- VALIDATION ----------------
            if not store_id:
                raise Exception("Store ID is required")

            if not category_id:
                raise Exception("Please select a category")

            if not subcategory_id:
                raise Exception("Please select a subcategory")

            if not brand_name:
                raise Exception("Please enter a brand name")

            if not barcode:
                raise Exception("Barcode is required for base product")

            # ==================================================
            # DUPLICATE BARCODE CHECK – PRODUCTS
            # ==================================================
            cur.execute("""
                SELECT id, name
                FROM QCOM_PRODUCTS
                WHERE barcode = :1
            """, [barcode])

            existing = cur.fetchone()
            if existing:
                raise Exception(f"Barcode already used by product: {existing[1]} (ID {existing[0]})")

            # ==================================================
            # DUPLICATE BARCODE CHECK – VARIANTS (if exists)
            # ==================================================
            try:
                cur.execute("""
                    SELECT pov.id, p.name
                    FROM QCOM_PRODUCT_OPTION_VALUES pov
                    JOIN QCOM_PRODUCTS p ON p.id = pov.product_id
                    WHERE pov.barcode = :1
                """, [barcode])

                existing_variant = cur.fetchone()
                if existing_variant:
                    raise Exception(f"Barcode already used in variant of product: {existing_variant[1]}")
            except:
                # In case variant table doesn't yet have barcode column
                pass

            # ---------------- BRAND: FIND OR CREATE ----------------
            cur.execute("""
                SELECT id
                FROM QCOM_BRANDS
                WHERE LOWER(name) = LOWER(:1)
            """, [brand_name])

            row = cur.fetchone()
            if row:
                brand_id = row[0]
            else:
                cur.execute("SELECT NVL(MAX(id),0)+1 FROM QCOM_BRANDS")
                brand_id = cur.fetchone()[0]

                brand_slug = brand_name.lower().replace(" ", "-")
                cur.execute("""
                    INSERT INTO QCOM_BRANDS
                    (id, name, slug, is_active, created_at)
                    VALUES (:1, :2, :3, 'Y', SYSDATE)
                """, [brand_id, brand_name, brand_slug])

            # ---------------- GENERATE PRODUCT ID ----------------
            cur.execute("SELECT NVL(MAX(id),0)+1 FROM QCOM_PRODUCTS")
            product_id = cur.fetchone()[0]

            # ---------------- INSERT PRODUCT ----------------
            cur.execute("""
                INSERT INTO QCOM_PRODUCTS
                (
                    id, store_id, name, description,
                    category_id, subcategory_id, brand_id,
                    price,
                    sku_code, barcode,
                    system_stock, reserved_stock, available_stock,
                    warehouse_location,
                    is_active, created_at
                )
                VALUES
                (
                    :1, :2, :3, :4,
                    :5, :6, :7,
                    :8,
                    :9, :10,
                    :11, 0, :12,
                    NULL,
                    1, SYSDATE
                )
            """, [
                product_id, store_id, name, description,
                category_id, subcategory_id, brand_id,
                price, sku_code, barcode,
                physical_stock, physical_stock
            ])

            # ---------------- META ----------------
            meta_keys = request.form.getlist("meta_key[]")
            meta_values = request.form.getlist("meta_value[]")

            for key, value in zip(meta_keys, meta_values):
                if not key.strip() or not value.strip():
                    continue

                cur.execute("""
                    INSERT INTO QCOM_PRODUCT_META
                    (id, product_id, meta_key, meta_value, is_active, created_at)
                    VALUES
                    ((SELECT NVL(MAX(id),0)+1 FROM QCOM_PRODUCT_META),
                     :1, :2, :3, 'Y', SYSDATE)
                """, [product_id, key.strip(), value.strip()])

            # ---------------- FESTIVAL ----------------
            for fid in festival_ids:
                cur.execute("""
                    INSERT INTO QCOM_FESTIVAL_PRODUCTS
                    (id, product_id, festival_id, is_active, created_at)
                    VALUES
                    ((SELECT NVL(MAX(id),0)+1 FROM QCOM_FESTIVAL_PRODUCTS),
                     :1, :2, 'Y', SYSDATE)
                """, [product_id, fid])

            # ---------------- IMAGES ----------------
            thumbnail = request.files.get("thumbnail")
            gallery_images = request.files.getlist("gallery_images")

            def save_image(img, is_primary=False):
                original = secure_filename(img.filename)
                temp_path = os.path.join(UPLOAD_FOLDER, f"tmp_{product_id}_{original}")
                img.save(temp_path)

                final_name = f"p{product_id}_{os.path.splitext(original)[0]}.webp"
                final_path = os.path.join(UPLOAD_FOLDER, final_name)

                if resize_image(temp_path, final_path):
                    os.remove(temp_path)
                else:
                    final_name = original

                cur.execute("""
                    INSERT INTO QCOM_PRODUCT_IMAGES
                    (id, product_id, image_path, is_primary, created_at)
                    VALUES
                    (QCOM_PRODUCT_IMAGES_SEQ.NEXTVAL, :1, :2, :3, SYSDATE)
                """, [product_id, final_name, 'Y' if is_primary else 'N'])

            if not thumbnail or not thumbnail.filename:
                raise Exception("Thumbnail image is required")

            save_image(thumbnail, True)

            for img in gallery_images:
                if img and img.filename:
                    save_image(img, False)

            conn.commit()
            return redirect("/admin/products")

        except Exception as e:
            conn.rollback()

            msg = str(e)
            if "UK_QCOM_PRODUCTS_BARCODE" in msg:
                msg = "This barcode already exists. Please scan another product."

            return render_template(
                "admin/admin_add_product.html",
                categories=categories,
                festivals=festivals,
                error=msg
            )

        finally:
            cur.close()
            conn.close()

    # GET
    cur.close()
    conn.close()

    return render_template(
        "admin/admin_add_product.html",
        categories=categories,
        festivals=festivals,
        prefill_barcode=prefill_barcode
    )


# ==================================================
# ADMIN – ADD / MANAGE VARIANTS (BASE PRODUCT STAYS SELLABLE)
# ==================================================
@app.route("/admin/products/<int:product_id>/variants", methods=["GET", "POST"])
def qcom_admin_product_variants(product_id):
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # -----------------------------
        # LOAD PRODUCT
        # -----------------------------
        cur.execute("""
            SELECT id, name
            FROM QCOM_PRODUCTS
            WHERE id = :1
        """, [product_id])

        product = cur.fetchone()
        if not product:
            raise Exception("Product not found")

        # -----------------------------
        # POST – SAVE VARIANTS
        # -----------------------------
        if request.method == "POST":
            option_name = request.form.get("option_name", "").strip()

            values = request.form.getlist("variant_value[]")
            prices = request.form.getlist("variant_price[]")
            stocks = request.form.getlist("variant_stock[]")
            skus = request.form.getlist("variant_sku[]")
            barcodes = request.form.getlist("variant_barcode[]")

            if not option_name:
                raise Exception("Option name is required")

            # -----------------------------
            # CREATE PRODUCT OPTION
            # -----------------------------
            cur.execute("""
                SELECT NVL(MAX(id),0)+1
                FROM QCOM_PRODUCT_OPTIONS
            """)
            option_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO QCOM_PRODUCT_OPTIONS
                (
                    id, product_id, option_name,
                    is_active, created_at
                )
                VALUES
                (
                    :1, :2, :3,
                    'Y', SYSDATE
                )
            """, [option_id, product_id, option_name])

            # -----------------------------
            # INSERT VARIANT VALUES
            # -----------------------------
            for v, p, s, sku, bc in zip(values, prices, stocks, skus, barcodes):
                if not v or not bc:
                    continue  # barcode mandatory for sellable SKU

                s = int(s or 0)
                p = float(p or 0)

                cur.execute("""
                    SELECT NVL(MAX(id),0)+1
                    FROM QCOM_PRODUCT_OPTION_VALUES
                """)
                val_id = cur.fetchone()[0]

                cur.execute("""
                    INSERT INTO QCOM_PRODUCT_OPTION_VALUES
                    (
                        id, option_id, option_value,
                        price,

                        system_stock,
                        reserved_stock,
                        available_stock,

                        sku_code,
                        barcode,

                        is_active,
                        created_at
                    )
                    VALUES
                    (
                        :1, :2, :3,
                        :4,

                        :5,
                        0,
                        :6,

                        :7,
                        :8,

                        'Y',
                        SYSDATE
                    )
                """, [
                    val_id,
                    option_id,
                    v,
                    p,
                    s,      # system_stock
                    s,      # available_stock
                    sku,
                    bc
                ])

            conn.commit()
            return redirect("/admin/products")

        # -----------------------------
        # GET – LOAD PAGE
        # -----------------------------
        return render_template(
            "admin/admin_product_variants.html",
            product_id=product[0],
            product_name=product[1]
        )

    except Exception as e:
        conn.rollback()
        return render_template(
            "admin/admin_product_variants.html",
            product_id=product_id,
            error=str(e)
        )

    finally:
        cur.close()
        conn.close()



# ==================================================
# QCOM – PRODUCT SEARCH API (WITH OFFERS + CORRECT STOCK + BASE AS VARIANT)
# ==================================================
@app.route("/qcom/api/products/search")
def qcom_search_products():
    query = request.args.get("q", "").strip().lower()
    store_id = request.args.get("store_id")

    if not query or not store_id:
        return jsonify([])

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT
                p.id,
                p.name,
                p.price AS original_price,

                CASE
                    WHEN p.offer_active = 'Y' AND p.offer_type = 'PERCENT'
                        THEN ROUND(p.price - (p.price * p.offer_value / 100), 2)
                    WHEN p.offer_active = 'Y' AND p.offer_type = 'FLAT'
                        THEN p.price - p.offer_value
                    ELSE p.price
                END AS final_price,

                p.offer_active,
                p.offer_type,
                p.offer_value,

                -- 🔑 CALCULATED AVAILABLE STOCK
                (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) AS calculated_stock,

                (
                    SELECT i.image_path
                    FROM QCOM_PRODUCT_IMAGES i
                    WHERE i.product_id = p.id
                    ORDER BY i.id
                    FETCH FIRST 1 ROWS ONLY
                ) AS image

            FROM QCOM_PRODUCTS p
            WHERE p.is_active = 1
              AND p.store_id = :store_id
              AND (
                    LOWER(p.name) LIKE :search
                 OR LOWER(p.description) LIKE :search
              )

            ORDER BY
                CASE
                    WHEN LOWER(p.name) LIKE :exact THEN 1
                    ELSE 2
                END,
                p.created_at DESC
        """, {
            "store_id": store_id,
            "search": f"%{query}%",
            "exact": f"{query}%"
        })

        rows = cur.fetchall()

        products = []

        for r in rows:
            product_id = r[0]
            calculated_stock = int(r[7] or 0)

            # -----------------------------
            # 🔑 FETCH VARIANTS PER PRODUCT (WITH CORRECT STOCK)
            # -----------------------------
            cur.execute("""
                SELECT
                    ov.id,
                    ov.option_value,
                    ov.price,

                    -- 🔑 VARIANT AVAILABLE STOCK
                    (NVL(ov.system_stock,0) - NVL(ov.reserved_stock,0)) AS calculated_stock

                FROM QCOM_PRODUCT_OPTIONS o
                JOIN QCOM_PRODUCT_OPTION_VALUES ov
                  ON o.id = ov.option_id
                WHERE o.product_id = :1
                  AND o.is_active = 'Y'
                  AND ov.is_active = 'Y'
                ORDER BY ov.id
            """, [product_id])

            variant_rows = cur.fetchall()

            # ===============================
            # ✅ BASE + VARIANTS (UNIFIED)
            # ===============================
            variants = []

            # ✅ BASE PRODUCT AS FIRST OPTION
            variants.append({
                "id": f"BASE-{product_id}",
                "label": r[1],  
                "price": float(r[3]),          # final_price
                "stock_qty": calculated_stock,
                "is_base": True
            })

            # ✅ REAL VARIANTS
            for v in variant_rows:
                variants.append({
                    "id": v[0],
                    "label": v[1],
                    "price": float(v[2]),
                    "stock_qty": int(v[3] or 0),
                    "is_base": False
                })

            products.append({
                "id": product_id,
                "name": r[1],
                "original_price": float(r[2]),
                "final_price": float(r[3]),
                "offer_active": r[4],
                "offer_type": r[5],
                "offer_value": r[6],

                # 🔑 BASE STOCK
                "stock_qty": calculated_stock,

                "image": r[8],

                # 🔑 VARIANTS (NOW INCLUDES BASE)
                "variants": variants
            })

        return jsonify(products)

    finally:
        cur.close()
        conn.close()


@app.route("/admin/products/edit/<int:product_id>", methods=["GET", "POST"])
def qcom_admin_edit_product(product_id):
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    conn = get_db_connection()
    cur = conn.cursor()

    # ----------------------------
    # Load parent categories
    # ----------------------------
    cur.execute("""
        SELECT id, name
        FROM QCOM_CATEGORIES
        WHERE parent_id IS NULL
          AND is_active = 'Y'
        ORDER BY name
    """)
    categories = cur.fetchall()

    # ----------------------------
    # Load products for FBT
    # ----------------------------
    cur.execute("""
        SELECT id, name
        FROM QCOM_PRODUCTS
        WHERE is_active = 1
          AND id != :1
        ORDER BY name
    """, [product_id])
    all_products = cur.fetchall()

    # ==================================================
    # POST — UPDATE BASE PRODUCT ONLY
    # ==================================================
    if request.method == "POST":
        try:
            name = request.form.get("name")
            description = request.form.get("description")
            price = float(request.form.get("price") or 0)

            # 🔑 ADMIN PHYSICAL STOCK INPUT
            physical_stock = int(request.form.get("stock_qty") or 0)

            category_id = request.form.get("category_id")
            subcategory_id = request.form.get("subcategory_id")

            offer_active = 'Y' if request.form.get("offer_active") else 'N'
            offer_type = request.form.get("offer_type") or None
            offer_value = request.form.get("offer_value") or None
            offer_label = request.form.get("offer_label") or None

            related_products = request.form.getlist("related_products")

            # ----------------------------
            # Update BASE PRODUCT ONLY
            # ----------------------------
            cur.execute("""
                UPDATE QCOM_PRODUCTS
                SET
                    name = :1,
                    description = :2,
                    price = :3,
                    system_stock = :4,
                    category_id = :5,
                    subcategory_id = :6,
                    offer_active = :7,
                    offer_type = :8,
                    offer_value = :9,
                    offer_label = :10,
                    last_stock_update = SYSDATE
                WHERE id = :11
            """, [
                name,
                description,
                price,
                physical_stock,
                category_id,
                subcategory_id,
                offer_active,
                offer_type,
                offer_value,
                offer_label,
                product_id
            ])

            # ----------------------------
            # Replace FBT (safe)
            # ----------------------------
            cur.execute("""
                DELETE FROM QCOM_PRODUCT_BUNDLES
                WHERE product_id = :1
            """, [product_id])

            for rid in related_products:
                if str(rid) == str(product_id):
                    continue

                cur.execute("""
                    INSERT INTO QCOM_PRODUCT_BUNDLES
                    (
                        id, product_id, related_id,
                        created_at, is_active
                    )
                    VALUES
                    (
                        QCOM_PRODUCT_BUNDLES_SEQ.NEXTVAL,
                        :1, :2, SYSDATE, 'Y'
                    )
                """, [product_id, rid])

            conn.commit()
            return redirect("/admin/products")

        except Exception:
            conn.rollback()
            raise

    # ==================================================
    # GET — LOAD BASE PRODUCT + VARIANTS (VIEW ONLY)
    # ==================================================
    cur.execute("""
        SELECT
            name,
            description,
            price,
            NVL(system_stock,0),
            NVL(reserved_stock,0),
            category_id,
            subcategory_id,
            offer_active,
            offer_type,
            offer_value,
            offer_label
        FROM QCOM_PRODUCTS
        WHERE id = :1
    """, [product_id])

    row = cur.fetchone()

    base_system = int(row[3] or 0)
    base_reserved = int(row[4] or 0)
    base_physical = base_system - base_reserved

    description = row[1].read() if row[1] else ""

    # Subcategories
    cur.execute("""
        SELECT id, name
        FROM QCOM_CATEGORIES
        WHERE parent_id = :1
          AND is_active = 'Y'
        ORDER BY name
    """, [row[5]])
    subcategories = cur.fetchall()

    # FBT
    cur.execute("""
        SELECT related_id
        FROM QCOM_PRODUCT_BUNDLES
        WHERE product_id = :1
          AND is_active = 'Y'
    """, [product_id])
    selected_related = [r[0] for r in cur.fetchall()]

    # Images
    cur.execute("""
        SELECT image_path
        FROM QCOM_PRODUCT_IMAGES
        WHERE product_id = :1
        ORDER BY is_primary DESC, id
    """, [product_id])
    images = [r[0] for r in cur.fetchall()]

    # Variants (VIEW ONLY — NO MODIFICATION)
    cur.execute("""
        SELECT
            o.option_name,
            ov.id,
            ov.option_value,
            ov.price,
            NVL(ov.system_stock,0),
            NVL(ov.reserved_stock,0),
            ov.sku_code,
            ov.barcode
        FROM QCOM_PRODUCT_OPTIONS o
        JOIN QCOM_PRODUCT_OPTION_VALUES ov
          ON o.id = ov.option_id
        WHERE o.product_id = :1
          AND o.is_active = 'Y'
          AND ov.is_active = 'Y'
        ORDER BY ov.id
    """, [product_id])

    variant_rows = cur.fetchall()
    option_name = variant_rows[0][0] if variant_rows else ""

    variants = []
    for r in variant_rows:
        physical = int(r[4] or 0) - int(r[5] or 0)
        variants.append({
            "id": r[1],
            "value": r[2],
            "price": r[3],
            "stock": physical,
            "sku": r[6],
            "barcode": r[7]
        })

    cur.close()
    conn.close()

    return render_template(
        "admin/admin_edit_product.html",
        product={
            "id": product_id,
            "name": row[0],
            "description": description,
            "price": row[2],
            "stock_qty": base_physical,
            "category_id": row[5],
            "subcategory_id": row[6],
            "offer_active": row[7],
            "offer_type": row[8],
            "offer_value": row[9],
            "offer_label": row[10],
            "images": images
        },
        categories=categories,
        subcategories=subcategories,
        all_products=all_products,
        selected_related=selected_related,
        option_name=option_name,
        variants=variants
    )





# ==================================================
# ADMIN – SOFT DELETE PRODUCT (RECOMMENDED)
# ==================================================
@app.route("/admin/products/delete/<int:product_id>")
def qcom_admin_delete_product(product_id):
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # -----------------------------
        # SOFT DELETE PRODUCT
        # -----------------------------
        cur.execute("""
            UPDATE QCOM_PRODUCTS
            SET is_active = 0
            WHERE id = :1
        """, [product_id])

        conn.commit()
        return redirect("/admin/products")

    except Exception as e:
        conn.rollback()
        raise e

    finally:
        cur.close()
        conn.close()


# ==================================================
# ADMIN – MANAGE CATEGORIES
# ==================================================
@app.route("/admin/categories")
def admin_categories():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            id,
            name,
            is_active,
            image_path
        FROM QCOM_CATEGORIES
        ORDER BY name
    """)

    categories = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "admin/admin_categories.html",
        categories=categories
    )


# ==================================================
# ADMIN – ADD CATEGORY (SVG ICON)
# ==================================================
@app.route("/admin/categories/add", methods=["POST"])
def admin_add_category():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    name = request.form.get("name", "").strip()
    icon = request.files.get("image")   # SVG file

    if not name or not icon or icon.filename == "":
        return redirect("/admin/categories")

    # ✅ Allow only SVG
    if not icon.filename.lower().endswith(".svg"):
        return "Only SVG icons are allowed for categories", 400

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # Generate category ID
        cur.execute("SELECT NVL(MAX(id),0)+1 FROM QCOM_CATEGORIES")
        category_id = cur.fetchone()[0]

        # Save SVG icon
        icon_name = secure_filename(icon.filename)
        final_path = os.path.join(CATEGORY_ICON_FOLDER, icon_name)
        icon.save(final_path)

        # Insert category
        cur.execute("""
            INSERT INTO QCOM_CATEGORIES (id, name, image_path, is_active, created_at)
            VALUES (:1, :2, :3, 'Y', SYSDATE)
        """, [category_id, name, icon_name])

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cur.close()
        conn.close()

    return redirect("/admin/categories")


# ==================================================
# ADMIN – EDIT CATEGORY (VIEW)
# ==================================================
@app.route("/admin/categories/edit/<int:category_id>")
def admin_edit_category(category_id):
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            id,
            name,
            is_active,
            image_path
        FROM QCOM_CATEGORIES
        WHERE id = :1
    """, [category_id])

    category = cur.fetchone()
    cur.close()
    conn.close()

    if not category:
        return "Category not found", 404

    return render_template(
        "admin/admin_edit_category.html",
        category=category
    )


# ==================================================
# ADMIN – UPDATE CATEGORY (SVG ICON)
# ==================================================
@app.route("/admin/categories/update/<int:category_id>", methods=["POST"])
def admin_update_category(category_id):
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    name = request.form.get("name")
    is_active = request.form.get("is_active")
    icon = request.files.get("image")  # SVG

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        if icon and icon.filename:
            if not icon.filename.lower().endswith(".svg"):
                return "Only SVG icons are allowed for categories", 400

            icon_name = secure_filename(icon.filename)
            final_path = os.path.join(CATEGORY_ICON_FOLDER, icon_name)
            icon.save(final_path)

            cur.execute("""
                UPDATE QCOM_CATEGORIES
                SET
                    name = :1,
                    is_active = :2,
                    image_path = :3
                WHERE id = :4
            """, [name, is_active, icon_name, category_id])

        else:
            cur.execute("""
                UPDATE QCOM_CATEGORIES
                SET
                    name = :1,
                    is_active = :2
                WHERE id = :3
            """, [name, is_active, category_id])

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cur.close()
        conn.close()

    return redirect("/admin/categories")





@app.route("/qcom/api/categories")
def qcom_api_categories():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            id,
            name,
            image_path
        FROM QCOM_CATEGORIES
        WHERE parent_id IS NULL
          AND is_active = 'Y'
        ORDER BY name
    """)

    categories = []
    for r in cur.fetchall():
        categories.append({
            "id": r[0],
            "name": r[1],
            "image": r[2]   # ⬅️ keep exactly as-is
        })

    cur.close()
    conn.close()

    return jsonify(categories)



@app.route("/qcom/api/festivals")
def qcom_api_festivals():
    try:
        cached = get_cache(REDIS_KEY_FESTIVALS)
        if cached:
            return jsonify(cached)
    except Exception as re:
        print("Redis festivals read failed:", re)

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, name, image
        FROM QCOM_FESTIVALS
        WHERE is_active = 'Y'
        ORDER BY created_at DESC
    """)

    data = [{
        "id": r[0],
        "name": r[1],
        "image": r[2]
    } for r in cur.fetchall()]

    cur.close()
    conn.close()

    try:
        set_cache(REDIS_KEY_FESTIVALS, data, ttl=600)
    except Exception as re:
        print("Redis festivals write failed:", re)

    return jsonify(data)

@app.route("/admin/subcategories", methods=["GET", "POST"])
def admin_subcategories():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form.get("name")
        parent_id = request.form.get("parent_id")
        is_active = 'Y' if request.form.get("is_active") else 'N'
        image = request.files.get("image")

        # ----------------------------
        # Generate ID first
        # ----------------------------
        cur.execute("SELECT QCOM_CATEGORIES_SEQ.NEXTVAL FROM dual")
        category_id = cur.fetchone()[0]

        image_path = None
        if image and image.filename:
            image_path = save_category_image(image, category_id)

        cur.execute("""
            INSERT INTO QCOM_CATEGORIES (
                id,
                name,
                parent_id,
                is_active,
                image_path
            )
            VALUES (
                :1, :2, :3, :4, :5
            )
        """, [
            category_id,
            name,
            parent_id,
            is_active,
            image_path
        ])

        conn.commit()
        return redirect("/admin/subcategories")

    # ----------------------------
    # Parent Categories
    # ----------------------------
    cur.execute("""
        SELECT id, name
        FROM QCOM_CATEGORIES
        WHERE parent_id IS NULL
          AND is_active = 'Y'
        ORDER BY name
    """)
    parent_categories = cur.fetchall()

    # ----------------------------
    # Existing Subcategories
    # ----------------------------
    cur.execute("""
        SELECT
            c.id,
            c.name,
            c.is_active,
            p.name AS parent_name,
            c.image_path
        FROM QCOM_CATEGORIES c
        JOIN QCOM_CATEGORIES p ON c.parent_id = p.id
        ORDER BY p.name, c.name
    """)
    subcategories = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "admin/admin_subcategories.html",
        parent_categories=parent_categories,
        subcategories=subcategories
    )


@app.route("/admin/api/subcategories/<int:category_id>")
def admin_get_subcategories(category_id):
    if not session.get("is_qcom_admin"):
        return jsonify([])

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, name
        FROM QCOM_CATEGORIES
        WHERE parent_id = :1
          AND is_active = 'Y'
        ORDER BY name
    """, [category_id])

    rows = cur.fetchall()

    cur.close()
    conn.close()

    return jsonify([
        {"id": r[0], "name": r[1]} for r in rows
    ])


@app.route("/admin/subcategories/delete/<int:subcategory_id>", methods=["POST"])
def admin_delete_subcategory(subcategory_id):
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM QCOM_CATEGORIES
        WHERE id = :1
          AND parent_id IS NOT NULL
    """, [subcategory_id])

    conn.commit()
    cur.close()
    conn.close()

    return redirect("/admin/subcategories")




@app.route("/qcom/subcategory/<int:subcategory_id>")
def qcom_subcategory_products(subcategory_id):
    conn = get_db_connection()
    cur = conn.cursor()

    # ----------------------------
    # Subcategory info
    # ----------------------------
    cur.execute("""
        SELECT name
        FROM QCOM_CATEGORIES
        WHERE id = :1
    """, [subcategory_id])
    subcat = cur.fetchone()

    # ----------------------------
    # Products with OFFER + NEW STOCK LOGIC
    # ----------------------------
    cur.execute("""
        SELECT
            p.id,
            p.name,
            p.price,

            -- 🔑 CALCULATED AVAILABLE STOCK
            (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) AS stock_qty,

            p.offer_active,
            p.offer_type,
            p.offer_value,
            p.offer_label,
            (
                SELECT i.image_path
                FROM QCOM_PRODUCT_IMAGES i
                WHERE i.product_id = p.id
                FETCH FIRST 1 ROW ONLY
            ) AS image
        FROM QCOM_PRODUCTS p
        WHERE p.subcategory_id = :1
          AND p.is_active = 1
        ORDER BY p.created_at DESC
    """, [subcategory_id])

    products = []

    for r in cur.fetchall():
        price = float(r[2])
        final_price = price

        if r[4] == 'Y':  # offer_active
            if r[5] == 'PERCENT':
                final_price = round(price - (price * float(r[6]) / 100), 2)
            elif r[5] == 'FLAT':
                final_price = round(price - float(r[6]), 2)

        products.append({
            "id": r[0],
            "name": r[1],
            "price": price,
            "final_price": final_price,

            # 🔑 CORRECT CUSTOMER STOCK
            "stock_qty": int(r[3] or 0),

            "offer_active": r[4],
            "offer_type": r[5],
            "offer_value": r[6],
            "offer_label": r[7],
            "image": r[8]
        })

    cur.close()
    conn.close()

    return render_template(
        "qcom/subcategory_products.html",
        subcategory=subcat[0] if subcat else "",
        products=products
    )



@app.route("/qcom/api/category-tree")
def qcom_category_tree():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, name, image_path
        FROM QCOM_CATEGORIES
        WHERE parent_id IS NULL
          AND is_active = 'Y'
        ORDER BY name
    """)
    categories = cur.fetchall()

    data = []

    for cat_id, cat_name, cat_icon in categories:

        # Resolve parent category icon (SVG)
        if cat_icon and cat_icon.lower().endswith(".svg"):
            icon_url = f"/static/icons/categories/{cat_icon}"
        else:
            icon_url = "/static/icons/categories/default.svg"

        # Fetch subcategories
        cur.execute("""
            SELECT id, name, image_path
            FROM QCOM_CATEGORIES
            WHERE parent_id = :1
              AND is_active = 'Y'
            ORDER BY name
        """, [cat_id])

        subs = cur.fetchall()

        data.append({
            "id": cat_id,
            "name": cat_name,
            "icon": icon_url,
            "subcategories": [
                {
                    "id": s[0],
                    "name": s[1],
                    "image": (
                        f"/static/uploads/categories/{s[2]}"
                        if s[2] else "/static/icons/categories/default.svg"
                    )
                }
                for s in subs
            ]
        })

    cur.close()
    conn.close()

    return jsonify(data)


@app.route("/qcom/categories")
def qcom_categories_page():
    return render_template("qcom/categories.html")



# ==================================================
# ADMIN – FESTIVALS LIST
# ==================================================
@app.route("/admin/festivals")
def admin_festivals():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, name, image, is_active
        FROM QCOM_FESTIVALS
        ORDER BY created_at DESC
    """)
    festivals = cur.fetchall()

    # 🔑 Dynamic themes from filesystem
    hero_themes = get_available_hero_themes()

    # Current active theme
    cur.execute("""
        SELECT value
        FROM QCOM_SITE_SETTINGS
        WHERE key = 'active_hero_theme'
    """)
    row = cur.fetchone()
    active_theme = row[0] if row else None

    cur.close()
    conn.close()

    return render_template(
        "admin/admin_festivals.html",
        festivals=festivals,
        hero_themes=hero_themes,
        active_theme=active_theme
    )



# ==================================================
# ADMIN – ADD FESTIVAL
# ==================================================
@app.route("/admin/festivals/add", methods=["POST"])
def admin_add_festival():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    name = request.form.get("name").strip()
    image = request.files.get("image")

    if not name or not image:
        return redirect("/admin/festivals")

    filename = secure_filename(image.filename)
    festival_image = f"festival_{name.lower().replace(' ', '_')}.webp"

    save_path = os.path.join("static/uploads/festivals", festival_image)
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    resize_image(image, save_path)

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO QCOM_FESTIVALS (id, name, image, is_active, created_at)
        VALUES ((SELECT NVL(MAX(id),0)+1 FROM QCOM_FESTIVALS), :1, :2, 'Y', SYSDATE)
    """, [name, festival_image])

    conn.commit()
    cur.close()
    conn.close()

    # --------------------------------------------------
    # 🔑 Invalidate festivals cache (BEST EFFORT)
    # --------------------------------------------------
    try:
        delete_cache(REDIS_KEY_FESTIVALS)
    except Exception as re:
        print("Redis festivals invalidate failed (add):", re)

    return redirect("/admin/festivals")


# ==================================================
# ADMIN – UPDATE FESTIVAL
# ==================================================
@app.route("/admin/festivals/update/<int:festival_id>", methods=["POST"])
def admin_update_festival(festival_id):
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    name = request.form.get("name")
    is_active = request.form.get("is_active")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE QCOM_FESTIVALS
        SET
            name = :1,
            is_active = :2
        WHERE id = :3
    """, [name, is_active, festival_id])

    conn.commit()
    cur.close()
    conn.close()

    # --------------------------------------------------
    # 🔑 Invalidate festivals cache (BEST EFFORT)
    # --------------------------------------------------
    try:
        delete_cache(REDIS_KEY_FESTIVALS)
    except Exception as re:
        print("Redis festivals invalidate failed (update):", re)

    return redirect("/admin/festivals")


@app.route("/admin/hero-theme/update", methods=["POST"])
def admin_update_hero_theme():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    theme = request.form.get("theme")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        MERGE INTO QCOM_SITE_SETTINGS s
        USING (SELECT 'active_hero_theme' k FROM dual) d
        ON (s.key = d.k)
        WHEN MATCHED THEN
            UPDATE SET
                value = :1,
                updated_at = SYSTIMESTAMP
        WHEN NOT MATCHED THEN
            INSERT (key, value, updated_at)
            VALUES ('active_hero_theme', :1, SYSTIMESTAMP)
    """, [theme])

    conn.commit()
    cur.close()
    conn.close()

    # --------------------------------------------------
    # 🔑 Redis write-through (BEST EFFORT)
    # --------------------------------------------------
    try:
        payload = {
            "theme": theme,
            "css": f"/static/qcom/hero-themes/{theme}/theme.css",
            "js": f"/static/qcom/hero-themes/{theme}/theme.js",
            "updated_at": datetime.utcnow().isoformat()
        }
        set_cache(REDIS_KEY_HERO_THEME, payload)
    except Exception as re:
        print("Redis hero theme update failed:", re)

    return redirect("/admin/festivals")


@app.route("/qcom/api/hero-theme")
def qcom_api_hero_theme():
    # --------------------------------------------------
    # 1. Redis first (FAST PATH)
    # --------------------------------------------------
    try:
        cached = get_cache(REDIS_KEY_HERO_THEME)
        if cached:
            return jsonify(cached)
    except Exception as re:
        print("Redis hero theme read failed:", re)

    # --------------------------------------------------
    # 2. DB fallback
    # --------------------------------------------------
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT value, updated_at
        FROM QCOM_SITE_SETTINGS
        WHERE key = 'active_hero_theme'
    """)

    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        return jsonify({})

    theme, updated_at = row

    payload = {
        "theme": theme,
        "css": f"/static/qcom/hero-themes/{theme}/theme.css",
        "js": f"/static/qcom/hero-themes/{theme}/theme.js",
        "updated_at": updated_at.isoformat()
    }

    # --------------------------------------------------
    # 3. Redis write-through (BEST EFFORT)
    # --------------------------------------------------
    try:
        set_cache(REDIS_KEY_HERO_THEME, payload, ttl=3600)
    except Exception as re:
        print("Redis hero theme write failed:", re)

    return jsonify(payload)

@app.route("/qcom/api/recommended/<int:store_id>")
def qcom_api_recommended(store_id):
    user_id = session.get("user_id")
    LIMIT = 9

    conn = get_db_connection()
    cur = conn.cursor()

    products = []
    added_ids = set()

    # =================================================
    # 1️⃣ From purchase history (category affinity)
    # =================================================
    if user_id:
        cur.execute("""
            SELECT DISTINCT
                p.id,
                p.name,
                p.price,

                -- 🔑 CALCULATED AVAILABLE STOCK
                (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) AS stock_qty,

                p.offer_active,
                p.offer_type,
                p.offer_value,
                p.offer_label,
                (
                    SELECT i.image_path
                    FROM QCOM_PRODUCT_IMAGES i
                    WHERE i.product_id = p.id
                    FETCH FIRST 1 ROW ONLY
                ) AS image
            FROM QCOM_ORDER_ITEMS oi
            JOIN QCOM_PRODUCTS p ON p.id = oi.product_id
            JOIN QCOM_ORDERS o ON o.order_id = oi.order_id
            WHERE o.user_id = :user_id
              AND p.store_id = :store_id
              AND p.is_active = 1
              AND (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) > 0
            ORDER BY o.created_at DESC
            FETCH FIRST 4 ROWS ONLY
        """, {"user_id": user_id, "store_id": store_id})

        rows = cur.fetchall()
    else:
        rows = []

    # =================================================
    # 2️⃣ Search-based recommendations
    # =================================================
    if user_id and len(rows) < LIMIT:
        cur.execute("""
            SELECT DISTINCT
                p.id,
                p.name,
                p.price,

                -- 🔑 CALCULATED AVAILABLE STOCK
                (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) AS stock_qty,

                p.offer_active,
                p.offer_type,
                p.offer_value,
                p.offer_label,
                (
                    SELECT i.image_path
                    FROM QCOM_PRODUCT_IMAGES i
                    WHERE i.product_id = p.id
                    FETCH FIRST 1 ROW ONLY
                ) AS image
            FROM QCOM_USER_SEARCH_LOG s
            JOIN QCOM_PRODUCTS p
              ON LOWER(p.name) LIKE '%' || LOWER(s.keyword) || '%'
            WHERE s.user_id = :user_id
              AND p.store_id = :store_id
              AND p.is_active = 1
              AND (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) > 0
            ORDER BY s.searched_at DESC
            FETCH FIRST 4 ROWS ONLY
        """, {"user_id": user_id, "store_id": store_id})

        rows += cur.fetchall()

    # =================================================
    # 3️⃣ Random fallback
    # =================================================
    if len(rows) < LIMIT:
        cur.execute("""
            SELECT
                p.id,
                p.name,
                p.price,

                -- 🔑 CALCULATED AVAILABLE STOCK
                (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) AS stock_qty,

                p.offer_active,
                p.offer_type,
                p.offer_value,
                p.offer_label,
                (
                    SELECT i.image_path
                    FROM QCOM_PRODUCT_IMAGES i
                    WHERE i.product_id = p.id
                    FETCH FIRST 1 ROW ONLY
                ) AS image
            FROM QCOM_PRODUCTS p
            WHERE p.store_id = :store_id
              AND p.is_active = 1
              AND (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) > 0
            ORDER BY DBMS_RANDOM.VALUE
            FETCH FIRST :limit ROWS ONLY
        """, {"store_id": store_id, "limit": LIMIT})

        rows += cur.fetchall()

    # =================================================
    # BUILD RESPONSE + PRICE CALCULATION
    # =================================================
    for r in rows:
        if r[0] in added_ids:
            continue

        original_price = float(r[2])
        final_price = original_price

        if r[4] == "Y" and r[5] and r[6]:
            if r[5] == "PERCENT":
                final_price = original_price * (1 - float(r[6]) / 100)
            elif r[5] == "FLAT":
                final_price = original_price - float(r[6])

        final_price = round(max(final_price, 0), 2)

        products.append({
            "id": r[0],
            "name": r[1],
            "price": round(original_price, 2),
            "final_price": final_price,

            # 🔑 CORRECT CUSTOMER STOCK
            "stock_qty": int(r[3] or 0),

            "offer_active": r[4],
            "offer_type": r[5],
            "offer_value": r[6],
            "offer_label": r[7],
            "image": r[8]
        })

        added_ids.add(r[0])

        if len(products) >= LIMIT:
            break

    cur.close()
    conn.close()

    return jsonify(products)



@app.route("/qcom/api/cart-recommended/<int:store_id>", methods=["POST"])
def qcom_api_cart_recommended(store_id):
    data = request.get_json() or {}
    product_ids = data.get("product_ids", [])

    LIMIT = 15

    if not product_ids:
        return jsonify([])

    conn = get_db_connection()
    cur = conn.cursor()

    products = []
    added_ids = set(product_ids)

    # =================================================
    # 1️⃣ Categories of cart products
    # =================================================
    cur.execute("""
        SELECT DISTINCT category_id
        FROM QCOM_PRODUCTS
        WHERE id IN ({})
    """.format(",".join(map(str, product_ids))))

    category_ids = [r[0] for r in cur.fetchall()]
    rows = []

    # =================================================
    # 2️⃣ Same category products
    # =================================================
    if category_ids:
        cur.execute(f"""
            SELECT
                p.id,
                p.name,
                p.price,

                -- 🔑 CALCULATED AVAILABLE STOCK
                (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) AS stock_qty,

                p.offer_active,
                p.offer_type,
                p.offer_value,
                p.offer_label,
                (
                    SELECT i.image_path
                    FROM QCOM_PRODUCT_IMAGES i
                    WHERE i.product_id = p.id
                    FETCH FIRST 1 ROW ONLY
                ) AS image
            FROM QCOM_PRODUCTS p
            WHERE p.store_id = :store_id
              AND p.category_id IN ({",".join(map(str, category_ids))})
              AND p.is_active = 1
              AND (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) > 0
            ORDER BY DBMS_RANDOM.VALUE
            FETCH FIRST 8 ROWS ONLY
        """, {"store_id": store_id})

        rows.extend(cur.fetchall())

    # =================================================
    # 3️⃣ Complementary fallback
    # =================================================
    if len(rows) < LIMIT:
        cur.execute(f"""
            SELECT
                p.id,
                p.name,
                p.price,

                -- 🔑 CALCULATED AVAILABLE STOCK
                (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) AS stock_qty,

                p.offer_active,
                p.offer_type,
                p.offer_value,
                p.offer_label,
                (
                    SELECT i.image_path
                    FROM QCOM_PRODUCT_IMAGES i
                    WHERE i.product_id = p.id
                    FETCH FIRST 1 ROW ONLY
                ) AS image
            FROM QCOM_PRODUCTS p
            WHERE p.store_id = :store_id
              AND p.category_id NOT IN ({",".join(map(str, category_ids))})
              AND p.is_active = 1
              AND (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) > 0
            ORDER BY DBMS_RANDOM.VALUE
            FETCH FIRST 8 ROWS ONLY
        """, {"store_id": store_id})

        rows.extend(cur.fetchall())

    # =================================================
    # 4️⃣ Build response (✅ FILENAME ONLY)
    # =================================================
    for r in rows:
        if r[0] in added_ids:
            continue

        original_price = float(r[2])
        final_price = original_price

        if r[4] == "Y" and r[5] and r[6]:
            if r[5] == "PERCENT":
                final_price = original_price * (1 - float(r[6]) / 100)
            elif r[5] == "FLAT":
                final_price = original_price - float(r[6])

        # ✅ extract filename only
        image_name = None
        if r[8]:
            image_name = r[8].strip().split("/")[-1]

        products.append({
            "id": r[0],
            "name": r[1],
            "price": round(original_price, 2),
            "final_price": round(max(final_price, 0), 2),

            # 🔑 CORRECT CUSTOMER STOCK
            "stock_qty": int(r[3] or 0),

            "offer_active": r[4],
            "offer_type": r[5],
            "offer_value": r[6], 
            "offer_label": r[7],
            "image": image_name
        })

        added_ids.add(r[0])

        if len(products) >= LIMIT:
            break

    cur.close()
    conn.close()

    return jsonify(products)


@app.route("/qcom/api/top-offers")
def qcom_top_offers():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            p.id,
            p.name,
            p.price,
            p.offer_type,
            p.offer_value,
            p.offer_label,
            (
                SELECT i.image_path
                FROM QCOM_PRODUCT_IMAGES i
                WHERE i.product_id = p.id
                FETCH FIRST 1 ROW ONLY
            ) AS image
        FROM QCOM_PRODUCTS p
        WHERE p.is_active = 1
          AND p.offer_active = 'Y'
    """)

    products = []

    for r in cur.fetchall():
        price = float(r[2])

        # ----------------------------
        # Normalize offer to percentage
        # ----------------------------
        if r[3] == "PERCENT":
            offer_pct = float(r[4])
            final_price = round(price * (1 - offer_pct / 100), 2)

        elif r[3] == "FLAT":
            offer_pct = round((float(r[4]) / price) * 100, 2)
            final_price = round(price - float(r[4]), 2)

        else:
            continue

        products.append({
            "id": r[0],
            "name": r[1],
            "price": price,
            "final_price": final_price,
            "offer_pct": offer_pct,
            "offer_label": r[5],
            "image": r[6]
        })

    # ----------------------------
    # Sort by highest discount
    # ----------------------------
    products.sort(key=lambda x: x["offer_pct"], reverse=True)

    cur.close()
    conn.close()

    return jsonify(products[:16])



@app.route("/qcom/offers")
def qcom_offers():
    discount = request.args.get("discount", type=int)

    conn = get_db_connection()
    cur = conn.cursor()

    sql = """
        SELECT
            p.id,
            p.name,
            p.price,
            p.offer_type,
            p.offer_value,
            p.offer_label,
            p.subcategory_id,
            sc.name AS subcategory_name,

            -- 🔑 CALCULATED AVAILABLE STOCK
            (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) AS stock_qty,

            (
                SELECT image_path
                FROM QCOM_PRODUCT_IMAGES
                WHERE product_id = p.id
                ORDER BY id
                FETCH FIRST 1 ROWS ONLY
            ) AS image
        FROM QCOM_PRODUCTS p
        JOIN QCOM_CATEGORIES sc
            ON sc.id = p.subcategory_id
        WHERE p.is_active = 1
          AND p.offer_active = 'Y'
          AND sc.is_active = 'Y'

          -- 🔑 ONLY SHOW AVAILABLE PRODUCTS
          AND (NVL(p.system_stock,0) - NVL(p.reserved_stock,0)) > 0

        ORDER BY sc.name
    """

    cur.execute(sql)

    # ----------------------------
    # Helper: discount bucketing
    # ----------------------------
    def get_discount_bucket(pct):
        """
        1–10   -> 10
        11–20  -> 20
        21–30  -> 30
        31–40  -> 40
        etc
        """
        if not pct or pct <= 0:
            return None

        return int(((pct - 1) // 10 + 1) * 10)

    # ===============================
    # BUILD RESPONSE STRUCTURE
    # ===============================
    subcategories = {}
    sidebar_subcats = []

    for r in cur.fetchall():
        price = float(r[2])
        offer_type = r[3]
        offer_value = r[4]

        # ----------------------------
        # Normalize to effective %
        # ----------------------------
        offer_pct = 0
        offer_price = price

        if offer_type == "PERCENT" and offer_value:
            offer_pct = float(offer_value)
            offer_price = round(price - (price * offer_pct / 100), 2)

        elif offer_type == "FLAT" and offer_value:
            offer_pct = round((float(offer_value) / price) * 100, 2)
            offer_price = max(price - float(offer_value), 0)

        # ----------------------------
        # Bucket logic (range filter)
        # ----------------------------
        discount_bucket = get_discount_bucket(offer_pct)

        # 🔑 APPLY RANGE FILTER HERE
        if discount:
            if discount_bucket != discount:
                continue

        subcat_id = r[6]
        subcat_name = r[7]

        if subcat_id not in subcategories:
            subcategories[subcat_id] = {
                "id": subcat_id,
                "name": subcat_name,
                "products": []
            }
            sidebar_subcats.append({
                "id": subcat_id,
                "name": subcat_name
            })

        subcategories[subcat_id]["products"].append({
            "id": r[0],
            "name": r[1],
            "price": price,
            "offer_price": offer_price,
            "offer_type": offer_type,
            "offer_value": offer_value,
            "offer_label": r[5],
            "offer_pct": offer_pct,               # real %
            "discount_bucket": discount_bucket,   # 10/20/30

            # 🔑 CORRECT CUSTOMER STOCK
            "stock_qty": int(r[8] or 0),

            "image": r[9]
        })

    cur.close()
    conn.close()

    return render_template(
        "qcom/offers.html",
        subcategories=subcategories.values(),
        sidebar_subcats=sidebar_subcats
    )


@app.route("/admin/brands/search")
def admin_brand_search():
    if not session.get("is_qcom_admin"):
        return jsonify([])

    q = request.args.get("q", "").lower()

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT name
        FROM QCOM_BRANDS
        WHERE LOWER(name) LIKE :1
          AND is_active = 'Y'
        ORDER BY name
    """, [f"%{q}%"])

    brands = [{"name": r[0]} for r in cur.fetchall()]

    cur.close()
    conn.close()

    return jsonify(brands)



@app.route("/qcom/api/offer-filters")
def qcom_offer_filters():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT offer_value
        FROM QCOM_PRODUCTS
        WHERE offer_active = 'Y'
          AND offer_type = 'PERCENT'
        ORDER BY offer_value DESC
    """)

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return jsonify([r[0] for r in rows])


@app.route("/qcom/terms")
def qcom_terms():
    return render_template("qcom/terms.html")

@app.route("/privacy-policy")
def privacy_policy():
    return render_template("qcom/privacy_policy.html")



@app.route("/admin/api/inventory/lookup", methods=["POST"])
def admin_inventory_lookup():
    if not session.get("is_qcom_admin"):
        return {"error": "Unauthorized"}, 401

    barcode = request.json.get("barcode")

    barcode_type = detect_barcode_type(barcode)
    if not barcode_type:
        return {"error": "Invalid barcode scan. Please scan again"}, 400

    conn = get_db_connection()
    cur = conn.cursor()

    # =========================================================
    # VARIANT LOOKUP
    # =========================================================
    cur.execute("""
        SELECT
            ov.id,                         -- 0
            ov.option_value,               -- 1
            ov.sku_code,                   -- 2
            NVL(ov.system_stock,0),        -- 3
            NVL(ov.reserved_stock,0),      -- 4
            p.name,                        -- 5
            NVL(ov.price,0)                -- 6  <-- ADDED
        FROM QCOM_PRODUCT_OPTION_VALUES ov
        JOIN QCOM_PRODUCT_OPTIONS o ON o.id = ov.option_id
        JOIN QCOM_PRODUCTS p ON p.id = o.product_id
        WHERE ov.barcode = :1
          AND ov.is_active = 'Y'
    """, [barcode])

    row = cur.fetchone()

    if row:
        cur.close()
        conn.close()

        return {
            "type": "variant",
            "id": row[0],
            "name": f"{row[5]} - {row[1]}",
            "sku": row[2],
            "price": float(row[6] or 0),
            "stock": int(row[3] or 0)
        }

    # =========================================================
    # BASE PRODUCT LOOKUP
    # =========================================================
    cur.execute("""
        SELECT
            id,                        -- 0
            name,                      -- 1
            sku_code,                  -- 2
            NVL(system_stock,0),       -- 3
            NVL(price,0)               -- 4  <-- ADDED
        FROM QCOM_PRODUCTS
        WHERE barcode = :1
          AND is_active = 1
    """, [barcode])

    row = cur.fetchone()

    cur.close()
    conn.close()

    if row:
        return {
            "type": "product",
            "id": row[0],
            "name": row[1],
            "sku": row[2],
            "price": float(row[4] or 0),
            "stock": int(row[3] or 0)
        }

    return {"error": "Barcode not found"}, 404




@app.route("/admin/api/inventory/adjust", methods=["POST"])
def admin_inventory_adjust():
    if not session.get("is_qcom_admin"):
        return {"error": "Unauthorized"}, 401

    item_type = request.json.get("type")  # "variant" or "product"
    item_id = request.json.get("id")
    qty = int(request.json.get("qty", 0))  # can be + or -

    if not item_type or not item_id or qty == 0:
        return {"error": "Invalid request"}, 400

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # ================= VARIANT =================
        if item_type == "variant":

            cur.execute("""
                UPDATE QCOM_PRODUCT_OPTION_VALUES
                SET
                    system_stock = system_stock + :qty,
                    last_stock_update = SYSDATE
                WHERE id = :id
                  AND (NVL(system_stock,0) + :qty) >= 0
                  AND (NVL(system_stock,0) + :qty) >= NVL(reserved_stock,0)
            """, {
                "qty": qty,
                "id": item_id
            })

        # ================= BASE PRODUCT =================
        else:

            cur.execute("""
                UPDATE QCOM_PRODUCTS
                SET
                    system_stock = system_stock + :qty,
                    last_stock_update = SYSDATE
                WHERE id = :id
                  AND (NVL(system_stock,0) + :qty) >= 0
                  AND (NVL(system_stock,0) + :qty) >= NVL(reserved_stock,0)
            """, {
                "qty": qty,
                "id": item_id
            })

        if cur.rowcount == 0:
            raise Exception("Invalid stock adjustment. Check reserved stock constraints.")

        # ================= INVENTORY LOG =================
        if item_type == "variant":
            cur.execute("""
                INSERT INTO QCOM_INVENTORY_TXNS
                (
                    id,
                    option_value_id,
                    qty,
                    txn_type,
                    reference,
                    created_at
                )
                VALUES
                (
                    QCOM_INVENTORY_TXNS_SEQ.NEXTVAL,
                    :id,
                    :qty,
                    CASE WHEN :qty > 0 THEN 'IN' ELSE 'ADJUSTMENT' END,
                    'ADMIN_ADJUST',
                    SYSDATE
                )
            """, {
                "id": item_id,
                "qty": qty
            })
        else:
            cur.execute("""
                INSERT INTO QCOM_INVENTORY_TXNS
                (
                    id,
                    product_id,
                    qty,
                    txn_type,
                    reference,
                    created_at
                )
                VALUES
                (
                    QCOM_INVENTORY_TXNS_SEQ.NEXTVAL,
                    :id,
                    :qty,
                    CASE WHEN :qty > 0 THEN 'IN' ELSE 'ADJUSTMENT' END,
                    'ADMIN_ADJUST',
                    SYSDATE
                )
            """, {
                "id": item_id,
                "qty": qty
            })

        conn.commit()
        return {"status": "ok"}

    except Exception as e:
        conn.rollback()
        return {"error": str(e)}, 409

    finally:
        cur.close()
        conn.close()



@app.route("/admin/inventory")
def admin_inventory_page():
    if not session.get("is_qcom_admin"):
        return redirect("/admin/login")

    return render_template("admin/inventory.html")



@app.route("/admin/api/inventory/update-identifiers", methods=["POST"])
def admin_inventory_update_identifiers():
    if not session.get("is_qcom_admin"):
        return {"error": "Unauthorized"}, 401

    data = request.json
    item_type = data.get("type")   # variant / product
    item_id = data.get("id")
    sku = data.get("sku")
    barcode = data.get("barcode")
    price = data.get("price")

    # ---------- VALIDATION ----------
    if not item_type or not item_id or not barcode:
        return {"error": "Invalid request"}, 400

    try:
        price = float(price) if price is not None else None
    except:
        return {"error": "Invalid price"}, 400

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # =========================================================
        # 🔐 DUPLICATE BARCODE VALIDATION (CROSS-TABLE SAFE)
        # =========================================================

        # Check PRODUCTS table
        cur.execute("""
            SELECT COUNT(*)
            FROM QCOM_PRODUCTS
            WHERE barcode = :barcode
              AND id != :id
        """, {
            "barcode": barcode,
            "id": item_id if item_type == "product" else -1
        })
        product_count = cur.fetchone()[0]

        # Check VARIANTS table
        cur.execute("""
            SELECT COUNT(*)
            FROM QCOM_PRODUCT_OPTION_VALUES
            WHERE barcode = :barcode
              AND id != :id
        """, {
            "barcode": barcode,
            "id": item_id if item_type == "variant" else -1
        })
        variant_count = cur.fetchone()[0]

        if product_count > 0 or variant_count > 0:
            return {"error": "Barcode already exists in system"}, 409

        # =========================================================
        # UPDATE IDENTIFIERS + PRICE
        # =========================================================

        if item_type == "variant":
            cur.execute("""
                UPDATE QCOM_PRODUCT_OPTION_VALUES
                SET
                    sku_code = :sku,
                    barcode  = :barcode,
                    price    = :price
                WHERE id = :id
            """, {
                "sku": sku,
                "barcode": barcode,
                "price": price,
                "id": item_id
            })

        else:  # BASE PRODUCT
            cur.execute("""
                UPDATE QCOM_PRODUCTS
                SET
                    sku_code = :sku,
                    barcode  = :barcode,
                    price    = :price
                WHERE id = :id
            """, {
                "sku": sku,
                "barcode": barcode,
                "price": price,
                "id": item_id
            })

        if cur.rowcount == 0:
            raise Exception("Identifier update failed")

        conn.commit()
        return {"status": "ok"}

    except Exception as e:
        conn.rollback()
        print("IDENTIFIER UPDATE ERROR:", e)
        return {"error": str(e)}, 500

    finally:
        cur.close()
        conn.close()


@app.route("/keeper/inventory")
def keeper_inventory_page():
    if session.get("role") != "keeper":
        return redirect("/keeper/login")

    return render_template("keeper/inventorykeeper.html")


@app.route("/keeper/logout")
def keeper_logout():
    session.clear()
    return redirect("/keeper/login")


@app.route("/keeper/api/inventory/dispatch", methods=["POST"])
def keeper_inventory_dispatch():
    if session.get("role") != "keeper":
        return {"error": "Unauthorized"}, 401

    item_type = request.json.get("type")
    item_id = request.json.get("id")
    qty = abs(int(request.json.get("qty", 0)))  # always positive

    if not item_type or not item_id or qty == 0:
        return {"error": "Invalid request"}, 400

    conn = get_db_connection()
    cur = conn.cursor()

    try:

        # ================= VARIANT =================
        if item_type == "variant":
            cur.execute("""
                UPDATE QCOM_PRODUCT_OPTION_VALUES
                SET
                    reserved_stock = reserved_stock - :qty,
                    system_stock   = system_stock - :qty,
                    last_stock_update = SYSDATE
                WHERE id = :id
                  AND NVL(reserved_stock,0) >= :qty
            """, {
                "qty": qty,
                "id": item_id
            })

        # ================= BASE PRODUCT =================
        else:
            cur.execute("""
                UPDATE QCOM_PRODUCTS
                SET
                    reserved_stock = reserved_stock - :qty,
                    system_stock   = system_stock - :qty,
                    last_stock_update = SYSDATE
                WHERE id = :id
                  AND NVL(reserved_stock,0) >= :qty
            """, {
                "qty": qty,
                "id": item_id
            })

        if cur.rowcount == 0:
            raise Exception("Insufficient reserved stock")

        # ================= INVENTORY LOG =================
        if item_type == "variant":
            cur.execute("""
                INSERT INTO QCOM_INVENTORY_TXNS
                (
                    id,
                    option_value_id,
                    qty,
                    txn_type,
                    reference,
                    created_at
                )
                VALUES
                (
                    QCOM_INVENTORY_TXNS_SEQ.NEXTVAL,
                    :id,
                    -:qty,
                    'OUT',
                    'DISPATCH',
                    SYSDATE
                )
            """, {
                "id": item_id,
                "qty": qty
            })
        else:
            cur.execute("""
                INSERT INTO QCOM_INVENTORY_TXNS
                (
                    id,
                    product_id,
                    qty,
                    txn_type,
                    reference,
                    created_at
                )
                VALUES
                (
                    QCOM_INVENTORY_TXNS_SEQ.NEXTVAL,
                    :id,
                    -:qty,
                    'OUT',
                    'DISPATCH',
                    SYSDATE
                )
            """, {
                "id": item_id,
                "qty": qty
            })

        conn.commit()
        return {"status": "ok"}

    except Exception as e:
        conn.rollback()
        return {"error": str(e)}, 409

    finally:
        cur.close()
        conn.close()


@app.route("/keeper/api/inventory/lookup", methods=["POST"])
def keeper_inventory_lookup():
    if session.get("role") != "keeper":
        return {"error": "Unauthorized"}, 401

    barcode = request.json.get("barcode")

    barcode_type = detect_barcode_type(barcode)
    if not barcode_type:
        return {"error": "Scan failed. Barcode unreadable"}, 400

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # ================= VARIANT =================
        cur.execute("""
            SELECT
                ov.id,
                ov.option_value,
                ov.sku_code,
                NVL(ov.system_stock,0)   AS system_stock,
                NVL(ov.reserved_stock,0) AS reserved_stock,
                p.name,
                ov.price
            FROM QCOM_PRODUCT_OPTION_VALUES ov
            JOIN QCOM_PRODUCT_OPTIONS o ON o.id = ov.option_id
            JOIN QCOM_PRODUCTS p ON p.id = o.product_id
            WHERE ov.barcode = :1
              AND ov.is_active = 'Y'
        """, [barcode])

        row = cur.fetchone()

        if row:
            return {
                "type": "variant",
                "id": row[0],
                "name": f"{row[5]} - {row[1]}",
                "sku": row[2],
                "system_stock": int(row[3] or 0),
                "reserved_stock": int(row[4] or 0)
            }

        # ================= BASE PRODUCT =================
        cur.execute("""
            SELECT
                id,
                name,
                sku_code,
                NVL(system_stock,0),
                price,
                NVL(reserved_stock,0)
            FROM QCOM_PRODUCTS
            WHERE barcode = :1
              AND is_active = 1
        """, [barcode])

        row = cur.fetchone()

        if row:
            return {
                "type": "product",
                "id": row[0],
                "name": row[1],
                "sku": row[2],
                "system_stock": int(row[3] or 0),
                "reserved_stock": int(row[4] or 0)
            }

        return {"error": "Barcode not found"}, 404

    finally:
        cur.close()
        conn.close()




@app.route("/qcom/validate-cart-stock", methods=["POST"])
@qcom_login_required
def validate_cart_stock():
    data = request.json
    cart = data.get("cart", [])

    conn = get_db_connection()
    cur = conn.cursor()

    issues = []

    try:
        for item in cart:
            product_id = int(item["id"])
            qty = int(item["qty"])
            variant_id = item.get("variant_id")

            if variant_id:
                cur.execute("""
                    SELECT NVL(SYSTEM_STOCK,0) - NVL(RESERVED_STOCK,0)
                    FROM QCOM_PRODUCT_OPTION_VALUES
                    WHERE id = :1
                """, [int(variant_id)])
            else:
                cur.execute("""
                    SELECT NVL(SYSTEM_STOCK,0) - NVL(RESERVED_STOCK,0)
                    FROM QCOM_PRODUCTS
                    WHERE id = :1
                """, [product_id])

            row = cur.fetchone()
            available = row[0] if row else 0

            if available < qty:
                issues.append({
                    "id": product_id,
                    "variant_id": variant_id,
                    "requested_qty": qty,
                    "available_qty": max(available, 0)
                })

        if issues:
            return jsonify({
                "status": "blocked",
                "issues": issues
            }), 409

        return jsonify({"status": "ok"})

    finally:
        cur.close()
        conn.close()



@app.route("/qcom/save-device-token", methods=["POST"])
def save_device_token():

    data = request.get_json(silent=True)
    if not data:
        return {"error": "invalid_json"}, 400

    user_id = data.get("user_id")
    token = data.get("token")

    if not user_id or not token:
        return {"error": "missing_fields"}, 400

    conn = get_db_connection()
    cur = conn.cursor()

    # Remove old tokens of same user (device refresh case)
    cur.execute("""
        DELETE FROM QCOM_USER_DEVICES
        WHERE user_id = :1
    """, [user_id])

    # Insert new token
    cur.execute("""
        INSERT INTO QCOM_USER_DEVICES (user_id, fcm_token)
        VALUES (:1, :2)
    """, [user_id, token])

    conn.commit()
    cur.close()
    conn.close()

    return {"status": "saved"}

@app.route("/qcom/")
@app.route("/qcom")
def qcom_home():
    return redirect("/qcom/products")




if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)



