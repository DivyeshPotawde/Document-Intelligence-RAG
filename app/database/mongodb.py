
from pymongo import MongoClient
from app.config import MONGODB_URI, DATABASE_NAME

client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=10000
)

database = client[DATABASE_NAME]


def check_connection():
    try:
        client.admin.command("ping")
        return True
    except Exception as e:
        print(f"MongoDB connection error: {e}")
        return False


def close_connection():
    client.close()
