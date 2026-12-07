import firebase_admin
from firebase_admin import credentials, db

# Chemin vers le compte de service Firebase
CREDENTIALS_PATH = "firebase-service-account.json"

# URL de Firebase Realtime Database
DATABASE_URL = "https://miot-76327-default-rtdb.firebaseio.com"

# Initialisation de Firebase
cred = credentials.Certificate(CREDENTIALS_PATH)

firebase_admin.initialize_app(cred, {
    "databaseURL": DATABASE_URL
})

# Référence à la racine de la base
database = db.reference("/")

print("Firebase Realtime Database connected successfully!")
