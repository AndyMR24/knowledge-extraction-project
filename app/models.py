from typing import Annotated
from enum import Enum
from bson import ObjectId
from datetime import datetime, timezone
from bson.errors import InvalidId
from pydantic import BaseModel, Field, StringConstraints
from pydantic_core import core_schema

class ProcessingStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"



NonEmptyString = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1)
]



# Make sure the correct exception is raised
def validate_ids(value):
    if value is None:
        raise ValueError("ObjectId cannot be None")

    try:
        return PyObjectId(value)
    except TypeError:
        raise ValueError("Invalid ObjectId type")
    except InvalidId:
        raise ValueError("Invalid ObjectId")

class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        return core_schema.no_info_plain_validator_function(
            validate_ids,
            serialization = core_schema.plain_serializer_function_ser_schema(
                str,
                when_used="json"
            )
        )



class Document(BaseModel):
    document_id: PyObjectId | None = None
    filename: NonEmptyString
    local_filepath: NonEmptyString
    status: ProcessingStatus = ProcessingStatus.PENDING
    registered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))



class TextChunk(BaseModel):
    chunk_id: PyObjectId | None = None
    document_id: PyObjectId
    chunk_index: int = Field(ge=0)
    text: NonEmptyString



class ExtractionRun(BaseModel):
    run_id: PyObjectId | None = None
    document_id: PyObjectId
    model: NonEmptyString
    prompt: str | None = None
    status: ProcessingStatus = ProcessingStatus.PENDING
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None



class ConceptCandidate(BaseModel):
    candidate_id: PyObjectId | None = None
    title: NonEmptyString
    content: str | None = None
    run_id: PyObjectId



class PredicateCandidate(BaseModel):
    predicate_id: PyObjectId | None = None
    name: str | None = None
    bidirectional: bool = True
    run_id: PyObjectId



class RelationshipCandidate(BaseModel):
    relationship_id: PyObjectId | None = None
    subject_id: PyObjectId
    predicate_id: PyObjectId
    object_id: PyObjectId
    run_id: PyObjectId