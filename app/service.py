from pathlib import Path
from fastapi import UploadFile
from pymongo.database import Database
from app.document_storage import store_uploaded_file
from app.models import Document
from app.repository import insert_document

def register_document(uploaded_file: UploadFile, directory: str | Path, database: Database) -> Document:
    file_path = store_uploaded_file(uploaded_file, directory)

    document = Document(
        filename=file_path.name,
        local_filepath=str(file_path),
    )

    res = insert_document(document, database)

    document.document_id = res.inserted_id

    return document