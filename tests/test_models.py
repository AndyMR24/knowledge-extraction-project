from datetime import datetime, timezone
import pytest
from bson import ObjectId
from pydantic import BaseModel, ValidationError
from app.models import (
    ProcessingStatus,
    PyObjectId,
    Document,
    TextChunk,
    ExtractionRun,
    ConceptCandidate,
    PredicateCandidate,
    RelationshipCandidate
)

@pytest.fixture
def s():
    return "656f1a2b3c4d5e6f78901234"

class ObjectIdTestModel(BaseModel):
    model_id: PyObjectId   

def test_pydantic_accepts_string_ids(s):
    model = ObjectIdTestModel(model_id=s) # type: ignore[reportArgumentType]

    assert isinstance(model.model_id, PyObjectId)
    assert str(model.model_id) == s

def test_pydantic_accepts_object_ids(s):
    object_id = PyObjectId(s)
    model = ObjectIdTestModel(model_id=object_id) # type: ignore[reportArgumentType]

    assert isinstance(model.model_id, PyObjectId)
    assert str(model.model_id) == s

def test_pydantic_rejects_invalid_string_id():
    with pytest.raises(ValidationError):
        ObjectIdTestModel(model_id="not_a_valid_id") # type: ignore[reportArgumentType]

def test_pydantic_rejects_invalid_int_id():
    with pytest.raises(ValidationError):
        ObjectIdTestModel(model_id=1) # type: ignore[reportArgumentType]

def test_model_id_becomes_string(s):
    object_id = ObjectId(s)

    model_string = ObjectIdTestModel(model_id=s) # type: ignore[reportArgumentType]
    model_object_id = ObjectIdTestModel(model_id=object_id) # type: ignore[reportArgumentType]

    model_string_dict= model_string.model_dump(mode="json")
    model_object_id_dict = model_object_id.model_dump(mode="json")

    assert model_string_dict["model_id"] == s
    assert model_object_id_dict["model_id"] == s



@pytest.fixture
def filename():
    return "file.pdf"

@pytest.fixture
def local_filepath():
    return "documents/file.pdf"

def test_create_document(s, filename, local_filepath):
    document_id = PyObjectId(s)
    status = ProcessingStatus.PROCESSED
    
    document = Document(
        document_id=document_id,
        filename=filename,
        local_filepath=local_filepath,
        status=status
    )

    assert isinstance(document, Document)
    assert document.document_id == document_id
    assert document.filename == filename
    assert document.local_filepath == local_filepath
    assert document.status == status
    assert isinstance(document.registered_at, datetime)
    assert document.registered_at.tzinfo == timezone.utc

    document = Document(
        filename=filename,
        local_filepath=local_filepath,
    )

    assert isinstance(document, Document)
    assert document.document_id is None
    assert document.filename == filename
    assert document.local_filepath == local_filepath
    assert document.status == ProcessingStatus.PENDING
    assert isinstance(document.registered_at, datetime)
    assert document.registered_at.tzinfo == timezone.utc

def test_create_document_with_custom_status_as_str(filename, local_filepath):
    document = Document(
        filename=filename,
        local_filepath=local_filepath,
        status="processing" # type: ignore[reportArgumentType]
    ) 

    assert document.status == ProcessingStatus.PROCESSING

def test_create_document_with_invalid_status(filename, local_filepath):
    with pytest.raises(ValidationError):
        Document(
            filename=filename,
            local_filepath=local_filepath,
            status="done" # type: ignore[reportArgumentType]
        )



def test_create_text_chunk(s):
    chunk_id = PyObjectId(s)
    document_id = PyObjectId(s)
    chunk_index = 0
    text = "A bit of text"

    text_chunk = TextChunk(
        chunk_id=chunk_id,
        document_id=document_id,
        chunk_index=chunk_index,
        text=text
    )

    assert isinstance(text_chunk, TextChunk)
    assert text_chunk.chunk_id == chunk_id
    assert text_chunk.document_id == document_id
    assert text_chunk.chunk_index == chunk_index
    assert text_chunk.text == text

    text_chunk = TextChunk(
        document_id=document_id,
        chunk_index=chunk_index,
        text=text
    )

    assert isinstance(text_chunk, TextChunk)
    assert text_chunk.chunk_id is None
    assert text_chunk.document_id == document_id
    assert text_chunk.chunk_index == chunk_index
    assert text_chunk.text == text

def test_create_text_chunk_with_missing_required_fields(s):
    document_id = PyObjectId(s)
    chunk_index = 0
    text = "A bit of text"

    with pytest.raises(ValidationError):
        TextChunk(
            document_id=None, # type: ignore[reportArgumentType]
            chunk_index=chunk_index,
            text=text
        )

    with pytest.raises(ValidationError):
        TextChunk(
            document_id=document_id,
            chunk_index=None, # type: ignore[reportArgumentType]
            text=text
        )

    with pytest.raises(ValidationError):
        TextChunk(
            document_id=document_id,
            chunk_index=chunk_index,
            text=None # type: ignore[reportArgumentType]
        )    

def test_create_text_chunk_with_negative_chunk_index(s):
    document_id = PyObjectId(s)
    text = "A bit of text"

    with pytest.raises(ValidationError):
        TextChunk(
            document_id=document_id,
            chunk_index=-1,
            text=text
        )



def test_create_extraction_run(s):
    run_id = PyObjectId(s)
    document_id = PyObjectId(s)
    model = "model_1"
    prompt = "prompt_1"
    status = ProcessingStatus.PROCESSED

    extraction_run = ExtractionRun(
        document_id=document_id,
        model=model
    )

    assert isinstance(extraction_run, ExtractionRun)
    assert extraction_run.run_id is None
    assert extraction_run.document_id == document_id
    assert extraction_run.model == model
    assert extraction_run.prompt is None
    assert extraction_run.status == ProcessingStatus.PENDING
    assert isinstance(extraction_run.started_at, datetime)
    assert extraction_run.started_at.tzinfo == timezone.utc
    assert extraction_run.completed_at is None

    extraction_run = ExtractionRun(
        run_id=run_id,
        document_id=document_id,
        model=model,
        prompt=prompt,
        status=status
    )

    assert isinstance(extraction_run, ExtractionRun)
    assert extraction_run.run_id == run_id
    assert extraction_run.document_id == document_id
    assert extraction_run.model == model
    assert extraction_run.prompt == prompt
    assert extraction_run.status == ProcessingStatus.PROCESSED
    assert isinstance(extraction_run.started_at, datetime)
    assert extraction_run.started_at.tzinfo == timezone.utc
    assert extraction_run.completed_at is None

def test_create_extraction_run_with_missing_required_fields(s):
    document_id = PyObjectId(s)
    model = "model_1"

    with pytest.raises(ValidationError):
        ExtractionRun(
            document_id=None, # type: ignore[reportArgumentType]
            model=model
        )

    with pytest.raises(ValidationError):
        ExtractionRun(
            document_id=document_id,
            model=None # type: ignore[reportArgumentType]
        )

def test_create_extraction_run_with_invalid_status(s):
    document_id = PyObjectId(s)
    model = "model_1"
    status = "invalid_status"

    with pytest.raises(ValidationError):
        ExtractionRun(
            document_id=document_id,
            model=model,
            status=status # type: ignore[reportArgumentType]
        )



def test_create_concept_candidate(s):
    candidate_id = PyObjectId(s)
    title = "Thesis"
    content = "Graduation project"
    run_id = PyObjectId(s)

    candidate = ConceptCandidate(
        title=title,
        run_id=run_id
    )

    assert isinstance(candidate, ConceptCandidate)
    assert candidate.candidate_id is None
    assert candidate.title == title
    assert candidate.content is None
    assert candidate.run_id == run_id

    candidate = ConceptCandidate(
        candidate_id=candidate_id,
        title=title,
        content=content,
        run_id=run_id
    )

    assert isinstance(candidate, ConceptCandidate)
    assert candidate.candidate_id == candidate_id
    assert candidate.title == title
    assert candidate.content == content
    assert candidate.run_id == run_id

def test_create_concept_candidate_with_missing_required_fields(s):
    title = "Thesis"
    run_id = PyObjectId(s)
    
    with pytest.raises(ValidationError):
        ConceptCandidate(
            title=None, # type: ignore[reportArgumentType]
            run_id=run_id
        )

    with pytest.raises(ValidationError):
        ConceptCandidate(
            title=title,
            run_id=None # type: ignore[reportArgumentType]
        )



def test_create_predicate_candidate(s):
    predicate_id = PyObjectId(s)
    name = "isA"
    bidirectional = False
    run_id = PyObjectId(s)

    candidate = PredicateCandidate(
        predicate_id=predicate_id,
        name=name,
        bidirectional=bidirectional,
        run_id=run_id
    )

    assert isinstance(candidate, PredicateCandidate)
    assert candidate.predicate_id == predicate_id
    assert candidate.name == name
    assert candidate.bidirectional == bidirectional
    assert candidate.run_id == run_id

    candidate = PredicateCandidate(
        run_id=run_id
    )

    assert isinstance(candidate, PredicateCandidate)
    assert candidate.predicate_id is None
    assert candidate.name is None
    assert candidate.bidirectional
    assert candidate.run_id == run_id



def test_create_predicate_candidate_with_missing_required_fields():
    with pytest.raises(ValidationError):
        PredicateCandidate(
            run_id=None # type: ignore[reportArgumentType]
        )



def test_create_relationship_candidate(s):
    relationship_id = PyObjectId(s)
    subject_id = PyObjectId(s)
    predicate_id = PyObjectId(s)
    object_id = PyObjectId(s)
    run_id = PyObjectId(s)

    candidate = RelationshipCandidate(
        relationship_id=relationship_id,
        subject_id=subject_id,
        predicate_id=predicate_id,
        object_id=object_id,
        run_id=run_id
    )

    assert isinstance(candidate, RelationshipCandidate)
    assert candidate.relationship_id == relationship_id
    assert candidate.subject_id == subject_id
    assert candidate.predicate_id == predicate_id
    assert candidate.object_id == object_id
    assert candidate.run_id == run_id

    candidate = RelationshipCandidate(
        subject_id=subject_id,
        predicate_id=predicate_id,
        object_id=object_id,
        run_id=run_id
    )

    assert isinstance(candidate, RelationshipCandidate)
    assert candidate.relationship_id is None
    assert candidate.subject_id == subject_id
    assert candidate.predicate_id == predicate_id
    assert candidate.object_id == object_id
    assert candidate.run_id == run_id

def test_create_relationship_candidate_with_missing_required_fields(s):
    subject_id = PyObjectId(s)
    predicate_id = PyObjectId(s)
    object_id = PyObjectId(s)
    run_id = PyObjectId(s)

    with pytest.raises(ValidationError):
        RelationshipCandidate(
            subject_id=None, # type: ignore[reportArgumentType]
            predicate_id=predicate_id,
            object_id=object_id,
            run_id=run_id
        )

    with pytest.raises(ValidationError):
        RelationshipCandidate(
            subject_id=subject_id,
            predicate_id=None, # type: ignore[reportArgumentType]
            object_id=object_id,
            run_id=run_id
        )

    with pytest.raises(ValidationError):
        RelationshipCandidate(
            subject_id=subject_id,
            predicate_id=predicate_id,
            object_id=None, # type: ignore[reportArgumentType]
            run_id=run_id
        )

    with pytest.raises(ValidationError):
        RelationshipCandidate(
            subject_id=subject_id,
            predicate_id=predicate_id,
            object_id=object_id,
            run_id=None # type: ignore[reportArgumentType]
        )