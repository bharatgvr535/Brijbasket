import firebase_admin
from firebase_admin import credentials

def init_firebase():
    if not firebase_admin._apps:
        cred = credentials.Certificate(
            "/home/ubuntu/quickCom/firebase_service_account.json"
        )
        firebase_admin.initialize_app(cred)

# ?? initialize immediately when module imports
init_firebase()
