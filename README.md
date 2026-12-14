# Knowledge Extraction Engine

A local, single-user Python backend for extracting structured knowledge from personal documents. The project is being developed incrementally, starting with the application foundation, document ingestion, and text extraction before adding LLM-based semantic extraction.

## Current Status

**Completed:**
- Milestone 1 — Project Foundation and Initial Data Modeling.
- Milestone 2 — Document Ingestion and Text Extraction.

Implemented so far:
- FastAPI application with a `/health` endpoint.
- Configuration using Pydantic Settings, including environment-variable overrides.
- MongoDB client and database helpers.
- FastAPI lifespan management for database initialization, document directory creation, and cleanup.
- Initial Pydantic models for documents, text chunks, extraction runs, concept candidates, predicate candidates, and relationship candidates.
- Custom MongoDB `ObjectId` validation and JSON serialization, with JSON Schema support.
- TXT and PDF text extraction.
- File validation for supported extensions (`.txt` and `.pdf`).
- Filename sanitization and collision handling to avoid overwriting existing files.
- Local storage of uploaded documents.
- MongoDB persistence of document metadata.
- A service layer coordinating file storage and document registration.
- A `POST /documents/` endpoint for uploading and registering documents.
- Specific exceptions for missing filenames and unsupported file types.
- Tests for configuration, database helpers, application lifecycle, model validation, ObjectId handling, serialization, text extraction, file storage, repository operations, and service behavior.

The current ingestion flow stores original documents locally and records their metadata in MongoDB. PDF and TXT text extraction is implemented, but text chunking, LLM-based semantic extraction, candidate review, and export functionality remain future milestones.

## Requirements

- Python version supported by `pyproject.toml`.
- [uv](https://docs.astral.sh/uv/) for dependency and environment management.
- MongoDB Community Server installed and running locally.

## Setup

Run the following commands from the project root.

### 1. Install dependencies

```bash
uv sync
```

### 2. Start MongoDB

Make sure your local MongoDB server is running before starting the application.

The default configuration uses:

- **MongoDB URI:** `mongodb://localhost:27017/`
- **Database name:** `my_knowledge`

These settings can be overridden using environment variables.

## Configuration

Application settings are defined in `app/config.py`.

| Environment variable | Default value |
|---|---|
| `APP_NAME` | `knowledge-extraction-engine` |
| `DOCUMENTS_DIR` | `data/documents/` inside the project |
| `MONGODB_URI` | `mongodb://localhost:27017/` |
| `MONGODB_DATABASE` | `my_knowledge` |

For example, in PowerShell:

```powershell
$env:MONGODB_URI = "mongodb://localhost:27017/"
$env:MONGODB_DATABASE = "my_knowledge"
```

The `DOCUMENTS_DIR` setting specifies where original uploaded documents are stored. The application creates this directory during startup if it does not already exist.

## Run the Application

From the project root, execute:

```bash
uv run uvicorn app.main:app --reload
```

The application will be available at:

- **Health endpoint:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- **Interactive API documentation:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

The health endpoint currently returns the application's basic health status.

### Upload a Document

Use the interactive API documentation at `/docs` to test the document upload endpoint.

Send a `POST` request to `/documents/` with a supported `.txt` or `.pdf` file.

When the upload succeeds:
1. The original file is saved in `DOCUMENTS_DIR`.
2. If a file with the same name already exists, a numbered suffix is added to avoid overwriting it (for example, `notes (1).txt`).
3. A document record is inserted into MongoDB.
4. The API returns the registered document's metadata, including its generated ID, filename, local file path, processing status, and registration timestamp.

New documents initially have the `pending` processing status.

### Error Handling

The storage layer validates uploaded filenames and supported file extensions. Specific exceptions are used for missing filenames and unsupported file types.

The API layer translates these known failures into HTTP responses. Unsupported file types return `415 Unsupported Media Type`; missing filenames return `400 Bad Request`.

Unexpected errors are not converted into client errors by a broad exception handler and are allowed to propagate to FastAPI's default server-error handling.

If a file is successfully saved locally but its MongoDB insertion fails, the local file is deliberately preserved. This allows for potential recovery or retry without requiring the user to upload the file again.

## Text Extraction

The application supports extracting text from TXT and PDF documents.

- **TXT:** The file's text is returned as a single extracted section without a page number.
- **PDF:** Text is extracted page by page, with page numbers starting at 1.
- **Empty content:** Empty extracted sections are allowed because some PDF pages may contain no extractable text. Text chunks will require non-empty content when chunking is implemented.
- **Extraction errors:** Errors raised by the PDF extraction library are allowed to propagate rather than being silently ignored.

Scanned PDFs requiring OCR are not supported.

## Run the Tests

Execute the test suite from the project root:

```bash
uv run pytest
```

The tests cover the implemented application foundation, models, extraction, storage, repository, and service functionality. The document upload endpoint has also been manually tested through Swagger UI.

Some edge cases, including uploading a request without a filename, have not necessarily been verified through an automated endpoint test.

## Project Structure

The project separates application code, tests, and local document storage. The structure currently includes the following main components:

```text
knowledge-extraction-engine/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── document_storage.py
│   ├── document_router.py
│   ├── repository.py
│   ├── service.py
│   └── exceptions.py
├── tests/
├── data/
│   └── documents/
├── pyproject.toml
├── uv.lock
└── README.md
```

The structure may evolve as additional functionality is introduced.

## Known Limitations and Design Decisions

- **Filename sanitization:** The current implementation uses `Path(filename).name`. Its behavior depends on the operating system's path conventions. In particular, Windows-style backslashes may not be treated as path separators when running on POSIX systems, and POSIX-style forward slashes may not be handled as expected when running on Windows. Platform-independent filename normalization is deferred.
- **File and database consistency:** Files are stored locally, while metadata is stored in MongoDB. These operations are not transactional. If saving the file succeeds but inserting its database record fails, the file remains on disk and may need to be recovered or registered later.
- **Synchronous processing:** Document storage and text extraction are designed for manageable documents and are not implemented as background jobs.
- **No OCR:** Text embedded only in scanned PDF images cannot currently be extracted.
- **No chunking yet:** Extracted text is not yet divided into overlapping chunks for semantic extraction.

## Planned Functionality

Future milestones will progressively add:

- Text chunking with configurable chunk sizes and overlap.
- Persistence of extracted text chunks in MongoDB.
- LLM-based extraction of concepts, predicates, and relationships.
- Evidence linking extracted candidates to their source passages.
- Review of candidate extractions before approval.
- Export of approved knowledge in a structured format for integration with the Personal Knowledge Graph.
