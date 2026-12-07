from pymongo import MongoClient
from app.config import Settings
from app.database import create_client, get_database

def test_create_client():
    settings = Settings()
    client = create_client(settings)

    try:
        assert isinstance(client, MongoClient)
    finally:
        client.close()



def test_get_database():
    settings = Settings(mongodb_database = "test_database")
    client = create_client(settings)

    try:
        database = get_database(client, settings)
        assert database.name == "test_database"
    finally:
        client.close()