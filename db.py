import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

_client: MongoClient = None

def get_client() -> MongoClient:
    global _client
    if _client is None:
        uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
        _client = MongoClient(uri)
    return _client

def get_db():
    client = get_client()
    db_name = os.getenv("MONGO_DB", "resume_filter")
    return client[db_name]
