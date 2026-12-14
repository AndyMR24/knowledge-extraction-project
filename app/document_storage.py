from pathlib import Path
from fastapi import UploadFile
from app.exceptions import MissingNameError, UnsupportedFileTypeError

def validate_file_extension(filename: str) -> bool:
    path = Path(filename)
    extension = path.suffix

    return extension.lower() in (".txt", ".pdf")



def sanitize_filename(filename: str) -> str:
    return Path(filename).name



def get_unique_filepath(filename: str, directory: str | Path) -> Path:
    name = Path(filename)
    directory = Path(directory)

    initial_path = directory / filename

    i = 1

    while initial_path.exists():
        new_filename = name.stem + f" ({i})" + name.suffix
        initial_path = directory / new_filename
        i += 1

    return initial_path



def store_uploaded_file(uploaded_file: UploadFile, directory: str | Path) -> Path:
    filename = uploaded_file.filename

    if filename is None or filename.strip() == "":
        raise MissingNameError("The uploaded file does not have a name")

    if validate_file_extension(filename) is False:
        raise UnsupportedFileTypeError("The file extension is not supported")

    sanitized_filename = sanitize_filename(filename)

    file_path = get_unique_filepath(sanitized_filename, directory)

    with open(file_path, "wb") as file:
        while True:
            # 1 MiB = 1,048,576 bytes
            chunk = uploaded_file.file.read(1048576)

            if chunk == b"":
                break
            
            file.write(chunk)

    return file_path