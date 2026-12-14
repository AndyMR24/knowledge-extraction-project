from datetime import datetime, timedelta
from app.database import create_client
from app.models import Document, ProcessingStatus
from app.repository import insert_document

def test_mongodb_connection():
    client = create_client()

    try:
        response = client.admin.command("ping")

        assert response["ok"] == 1.0
    finally:
        client.close()



def test_insert_document(tmp_path, mongodb_database):
    filename = "notes.txt"
    local_filepath = str(tmp_path / filename)

    document = Document(
        filename=filename,
        local_filepath=local_filepath,
    )

    res = insert_document(document, mongodb_database)

    assert res.inserted_id is not None

    table_document = mongodb_database["documents"].find_one({"_id": res.inserted_id})

    assert table_document is not None
    assert table_document["filename"] == filename
    assert table_document["local_filepath"] == local_filepath
    assert table_document["status"] == ProcessingStatus.PENDING
    assert isinstance(table_document["registered_at"], datetime)
    assert table_document["registered_at"].tzinfo is not None
    assert table_document["registered_at"].utcoffset() == timedelta(0)
    assert table_document["_id"] == res.inserted_id
    assert "document_id" not in table_document.keys()