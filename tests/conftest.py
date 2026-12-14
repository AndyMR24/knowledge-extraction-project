import pytest
from app.database import create_client

@pytest.fixture
def mongodb_database():
    database_name = "test_database"
    client = create_client()

    try:
        database = client[database_name]

        yield database
    finally:
        try:
            client.drop_database(database_name)
        finally:
            client.close()