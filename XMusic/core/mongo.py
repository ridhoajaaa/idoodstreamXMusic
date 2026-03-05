from pymongo import AsyncMongoClient
import config

# Standar 2026: PyMongo Async Client
# Gunakan tlsAllowInvalidCertificates untuk stabilitas koneksi di Docker
client = AsyncMongoClient(
    config.MONGO_DB_URL or "mongodb://mongo:27017",
    tlsAllowInvalidCertificates=True 
)

# Nama Database
db = client.idoodstreamxmusicv2

# --- DEFINISIKAN COLLECTIONS (WAJIB AGAR TIDAK IMPORT ERROR) ---
welcome_db = db.welcome
imposter_db = db.imposter
sudo_db = db.sudoers
# ---------------------------------------------------------------