import io
from unittest.mock import patch
from bson import ObjectId
import fastapi
from pymongo.errors import PyMongoError
import pytest
from app.service import register_document

def test_register_document(tmp_path, mongodb_database):
    filename = "notes.txt"
    file = io.BytesIO(b"Hello, World!")
    upload_file = fastapi.UploadFile(file, filename=filename)

    document = register_document(upload_file, tmp_path, mongodb_database)

    assert isinstance(document.document_id, ObjectId)

    with open(document.local_filepath, "rb") as f:
        assert f.read() == b"Hello, World!"

    assert mongodb_database["documents"].find_one({"_id": document.document_id}) is not None

def test_exception_propagation(tmp_path, mongodb_database):
    filename = "notes.txt"
    file = io.BytesIO(b"Hello, World!")
    upload_file = fastapi.UploadFile(file, filename=filename)

    with patch("app.service.insert_document") as failure_function:
        failure_function.side_effect = PyMongoError("Insertion failed")

        with pytest.raises(PyMongoError):
            register_document(upload_file, tmp_path, mongodb_database)

    assert (tmp_path / filename).exists()