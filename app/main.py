from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import Settings
from app.database import create_client, get_database

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()
    client = create_client(settings)

    try:
        # Attach the client and database so that other parts of the application can also access MongoDB through this client if needed
        app.state.mongo_client = client
        app.state.database = get_database(client, settings)

        yield
    finally:
        client.close()

app = FastAPI(lifespan = lifespan)

@app.get("/health")
async def health():
    return {"status": "Ok"}