from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from app.exceptions import MissingNameError, UnsupportedFileTypeError
from app.models import Document
from app.service import register_document

document_router = APIRouter(prefix="/documents", tags=["documents"])

@document_router.post("/", status_code=201, response_model=Document)
def register_document_endpoint(
    req: Request,
    uploaded_file: UploadFile = File(...)
) -> Document:
    
    directory = req.app.state.directory
    database = req.app.state.database

    try:
        return register_document(uploaded_file, directory=directory, database=database)
    except MissingNameError as e:
        raise HTTPException(400, detail=str(e))
    except UnsupportedFileTypeError as e:
        raise HTTPException(415, detail=str(e))