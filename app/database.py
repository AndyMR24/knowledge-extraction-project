from pymongo import MongoClient
from pymongo.database import Database
from app.config import Settings

def create_client(settings: Settings | None = None) -> MongoClient:
    if settings is None:
        settings = Settings()

    return MongoClient(settings.mongodb_uri, tz_aware=True)



def get_database(client: MongoClient, settings: Settings | None = None) -> Database:
    if settings is None:
        settings = Settings()

    return client[settings.mongodb_database]