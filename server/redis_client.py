import redis
import json

# -----------------------------------------
# Redis Connection (Singleton)
# -----------------------------------------
redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)

# ==================================================
# EXISTING ORDER STATUS FUNCTIONS (UNCHANGED)
# ==================================================

def set_order_status(order_id, data, ttl=7200):
    redis_client.set(
        f"qcom:order:{order_id}",
        json.dumps(data),
        ex=ttl
    )

def get_order_status(order_id):
    value = redis_client.get(f"qcom:order:{order_id}")
    return json.loads(value) if value else None

def delete_order_status(order_id):
    redis_client.delete(f"qcom:order:{order_id}")

# ==================================================
# NEW: GENERIC CACHE HELPERS (FOR THEMES, FESTIVALS)
# ==================================================

def get_cache(key):
    value = redis_client.get(key)
    return json.loads(value) if value else None

def set_cache(key, data, ttl=None):
    if ttl:
        redis_client.set(key, json.dumps(data), ex=ttl)
    else:
        redis_client.set(key, json.dumps(data))

def delete_cache(key):
    redis_client.delete(key)

# ==================================================
# REDIS KEYS (NAMESPACE SAFE)
# ==================================================


REDIS_KEY_HERO_THEME = "qcom:hero_theme"
REDIS_KEY_FESTIVALS = "qcom:festivals"


import uuid

PENDING_ORDER_TTL = 900  # 15 minutes

def save_pending_order(data, ttl=PENDING_ORDER_TTL):
    key = f"qcom:pending_order:{uuid.uuid4().hex}"
    redis_client.set(key, json.dumps(data), ex=ttl)
    return key

def get_pending_order(key):
    value = redis_client.get(key)
    return json.loads(value) if value else None

def delete_pending_order(key):
    redis_client.delete(key)

