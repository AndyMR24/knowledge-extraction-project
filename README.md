# Knowledge Extraction Engine

A local, single-user Python backend for extracting structured knowledge from personal documents. The project is being developed incrementally, starting with the application foundation, MongoDB integration, and initial data models.

## Current Status

**Completed:** Milestone 1 — Project Foundation and Initial Data Modeling.

Implemented so far:
- FastAPI application with a `/health` endpoint.
- Configuration using Pydantic Settings, including environment-variable overrides.
- MongoDB client and database helpers.
- FastAPI lifespan management for database initialization and cleanup.
- Initial Pydantic models for documents, text chunks, extraction runs, concept candidates, predicate candidates, and relationship candidates.
- Tests for configuration, database helpers, application lifecycle, model validation, ObjectId handling, and serialization.

Document processing, LLM-based semantic extraction, candidate review, and export functionality will be implemented in later milestones.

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

The `DOCUMENTS_DIR` setting specifies where original documents will be stored. Document ingestion will be implemented in a later milestone.

## Run the Application

From the project root, execute:

```bash
uv run uvicorn app.main:app --reload
```

The application will be available at:

- **Health endpoint:** http://127.0.0.1:8000/health
- **Interactive API documentation:** http://127.0.0.1:8000/docs

The health endpoint currently returns the application's basic health status.

## Run the Tests

Execute the test suite from the project root:

```bash
uv run pytest
```

## Project Structure

The project currently separates application code, tests, and local document storage.

```text
knowledge-extraction-engine/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   └── models.py
├── tests/
├── data/
│   └── documents/
├── pyproject.toml
├── uv.lock
└── README.md
```

The structure will evolve as additional functionality is introduced.

## Planned Functionality

Future milestones will progressively add:

- PDF and TXT document ingestion and text extraction.
- Text chunking and persistence in MongoDB.
- LLM-based extraction of concepts, predicates, and relationships.
- Evidence linking extracted candidates to their source passages.
- Review of candidate extractions before approval.
- Export of approved knowledge in a structured format.
