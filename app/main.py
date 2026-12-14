from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import Settings
from app.database import create_client, get_database
from app.document_router import document_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()

    settings.documents_dir.mkdir(parents=True, exist_ok=True)
    
    client = create_client(settings)

    try:
        # Make them available to other parts of the application
        app.state.mongo_client = client
        app.state.database = get_database(client, settings)
        app.state.directory = settings.documents_dir

        yield
    finally:
        client.close()

app = FastAPI(lifespan = lifespan)

app.include_router(document_router)

@app.get("/health")
async def health():
    return {"status": "Ok"}