
from pymongo import MongoClient
from config import MONGO_URI

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
db = client["ecommerce_monitoring"]
files_collection = db["uploaded_files"]


def get_uploaded_files():
    files = files_collection.find(
        {},
        {"_id": 0}
    ).sort("uploaded_at", -1)

    return list(files)
