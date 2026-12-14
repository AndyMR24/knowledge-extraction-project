import io
from pathlib import Path
import fastapi
import pytest
from app.document_storage import validate_file_extension, sanitize_filename, get_unique_filepath, store_uploaded_file

@pytest.mark.parametrize("filename, expected", [
    ("notes.txt", True),
    ("notes.pdf", True),
    ("notes.PDF", True),
    ("notes.docx", False),
    ("notes", False),
    ("notes.", False),
])

def test_validate_file_extension(filename, expected):
    assert validate_file_extension(filename) == expected

@pytest.mark.parametrize("filename, expected", [
    ("notes.txt", "notes.txt"),
    ("folder/notes.txt", "notes.txt"),
    (r"folder\notes.txt", "notes.txt"),
    ("../../notes.txt", "notes.txt"),
    (r"C:\temp\notes.pdf", "notes.pdf"),
    ("notes.PDF", "notes.PDF"),
    ("report.final.pdf", "report.final.pdf"),
    ("", "")
])

def test_sanitize_filename(filename, expected):
    assert sanitize_filename(filename) == expected



def test_get_unique_filepath_from_unused_filename(tmp_path):
    directory = tmp_path
    filename = "notes.txt"

    assert get_unique_filepath(filename, directory) == directory / filename

def test_get_unique_filepath_from_existing_filename(tmp_path):
    filename1 = "notes.txt"
    file_path = tmp_path / filename1

    file_path.write_text("Hello, World!", encoding="utf-8")

    filename2 = "notes.final.txt"
    file_path = tmp_path / filename2

    file_path.write_text("Hello Again!", encoding="utf-8")

    assert get_unique_filepath(filename1, tmp_path) == tmp_path / "notes (1).txt"

    assert get_unique_filepath(filename2, tmp_path) == tmp_path / "notes.final (1).txt"

def test_get_unique_filepath_from_existing_filenames(tmp_path):
    filename1 = "notes.txt"
    file_path = tmp_path / filename1

    file_path.write_text("Hello, World!", encoding="utf-8")

    filename2 = get_unique_filepath(filename1, tmp_path).name
    file_path = tmp_path / filename2

    file_path.write_text("Hello Again!", encoding="utf-8")

    assert get_unique_filepath(filename1, tmp_path) == tmp_path / "notes (2).txt"

def test_get_unique_filepath_from_existing_directory(tmp_path):
    filename = "notes.txt"
    
    (tmp_path / filename).mkdir()

    assert get_unique_filepath(filename, tmp_path) == tmp_path / "notes (1).txt"



def test_store_uploaded_file(tmp_path):
    file = io.BytesIO(b"Hello, World!")
    upload_file = fastapi.UploadFile(file, filename="notes.txt")

    file_path = store_uploaded_file(upload_file, tmp_path)

    assert isinstance(file_path, Path)
    assert file_path.exists()

    with open(file_path, "rb") as f:
        assert f.read() == b"Hello, World!"

@pytest.mark.parametrize("filename", [
    (""),
    ("   "),
    (None)
])

def test_store_uploaded_file_with_missing_name(tmp_path, filename):
    file = io.BytesIO(b"Hello, World!")
    upload_file = fastapi.UploadFile(file, filename=filename)

    with pytest.raises(ValueError):
        store_uploaded_file(upload_file, tmp_path)

def test_store_uploaded_file_with_explicit_missing_name(tmp_path):
    file = io.BytesIO(b"Hello, World!")
    upload_file = fastapi.UploadFile(file)

    with pytest.raises(ValueError):
        store_uploaded_file(upload_file, tmp_path)

def test_store_uploaded_file_with_invalid_extension(tmp_path):
    file = io.BytesIO(b"Hello, World!")
    upload_file = fastapi.UploadFile(file, filename="notes.docx")

    with pytest.raises(ValueError):
        store_uploaded_file(upload_file, tmp_path)

def test_store_uploaded_file_with_existing_filename(tmp_path):
    original_file = io.BytesIO(b"Original")
    original_upload_file = fastapi.UploadFile(original_file, filename="notes.txt")
    original_path = store_uploaded_file(original_upload_file, tmp_path)

    file = io.BytesIO(b"New Content")
    upload_file = fastapi.UploadFile(file, filename="notes.txt")
    path = store_uploaded_file(upload_file, tmp_path)

    assert original_path.exists()
    assert path.exists()
    assert original_path.name == "notes.txt"
    assert path.name == "notes (1).txt"

    with open(original_path, "rb") as f:
        assert f.read() == b"Original"

    with open(path, "rb") as f:
        assert f.read() == b"New Content"

def test_store_uploaded_file_with_path_like_name(tmp_path):
    file1 = io.BytesIO(b"Hello, World!")
    upload_file1 = fastapi.UploadFile(file1, filename="../../notes.txt")

    file_path1 = store_uploaded_file(upload_file1, tmp_path)

    assert (tmp_path / file_path1.name).exists()
    assert file_path1.parent == tmp_path

    file2 = io.BytesIO(b"Hello, World!")
    upload_file2 = fastapi.UploadFile(file2, filename=r"C:\temp\notes.txt")

    file_path2 = store_uploaded_file(upload_file2, tmp_path)

    assert (tmp_path / file_path2.name).exists()
    assert file_path2.parent == tmp_path