from pymongo.database import Database
from pymongo.results import InsertOneResult
from app.models import Document


def insert_document(document: Document, database: Database) -> InsertOneResult:
    document_dict = document.model_dump(exclude_none=True)
    my_col = database["documents"]

    return my_col.insert_one(document_dict)