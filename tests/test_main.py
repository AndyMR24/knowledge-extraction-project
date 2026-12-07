from unittest.mock import MagicMock, patch
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pymongo import MongoClient
from pymongo.database import Database
from app.main import app

def test_app_instance():
    assert isinstance(app, FastAPI)



def test_health_response():
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "Ok"}



def test_lifespan():
    with TestClient(app) as client:
        response = client.get("/health")

        # Remember to keep the assertions within the scope of the with block so that the application is running when checking
        assert isinstance(app.state.mongo_client, MongoClient)
        assert isinstance(app.state.database, Database)



def test_lifespan_closes_client():
    mock_client = MagicMock()

    # Replace the create_client function with another which returns a mock client
    with patch("app.main.create_client", return_value=mock_client):
        with TestClient(app):
            pass

    mock_client.close.assert_called_once()