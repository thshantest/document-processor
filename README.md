# Document Processing API

A backend application built with **Python, FastAPI, SQLAlchemy, and MariaDB** to upload, validate, process, and retrieve PDF documents.

The application extracts text from PDF files, stores document metadata and extracted content in a relational database, and provides REST APIs for document management.

## Key Features

- PDF document upload through REST APIs.
- PDF validation using PyMuPDF.
- Text extraction from PDF documents.
- File size validation (maximum 10 MB).
- Handling of blank, corrupted, and password-protected PDFs.
- Unique filenames using UUID.
- Document metadata and extracted text stored in MariaDB.
- Document listing and retrieval.
- Search documents by filename or extracted text.
- Status-based filtering.
- Pagination support.
- SQLAlchemy ORM with repository and service layers.
- Pydantic request and response validation.
- Automated tests using Pytest.
- Code quality checks using Pylint and Ruff.
- Dockerized application and database.
- Persistent storage using Docker volumes.
- Automated CI pipeline using GitHub Actions.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.14 |
| Backend Framework | FastAPI |
| Database | MariaDB 10.11 |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| PDF Processing | PyMuPDF |
| Database Driver | PyMySQL |
| Testing | Pytest, HTTPX |
| Code Quality | Pylint, Ruff |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| API Documentation | Swagger UI |

## Architecture

The application follows a layered architecture:

- **API Layer:** Handles HTTP requests and responses.
- **Schema Layer:** Validates request data and structures responses.
- **Service Layer:** Coordinates document processing and business logic.
- **Repository Layer:** Handles database operations.
- **Processor Layer:** Validates PDF files and extracts text.
- **Database Layer:** Manages SQLAlchemy connections and sessions.

### Docker Architecture

The application runs using Docker Compose with two services:

**1. FastAPI API**
- Container: `document-processor`
- Port: `8000`
- Handles PDF uploads, validation, text extraction, and retrieval.
- Includes an HTTP health check.

**2. MariaDB**
- Container: `document-processor-db`
- Image: `mariadb:10.11`
- Internal port: `3306`
- Host port: `3307`
- Stores document metadata and extracted text.
- Includes a database health check.

### Persistent Storage

- `document_uploads`: Stores uploaded PDF files.
- `document_db_data`: Stores MariaDB database files.

Both volumes preserve data across container restarts and container recreation.

## Project Structure

```text
document-processor/
├── app/
│   ├── api/
│   │   └── routes/
│   ├── core/
│   ├── db/
│   ├── models/
│   ├── processors/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── tests/
├── uploads/
├── .github/
│   └── workflows/
│       └── ci.yml
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.14+
- Docker Desktop
- Git

### Clone the Repository

```bash
git clone https://github.com/thshantest/document-processor.git
cd document-processor
```

### Configure Environment Variables

Create a `.env` file in the project root.

Configure the following variables:

```env
DB_HOST=db
DB_PORT=3306
DB_USER=document_user
DB_PASSWORD=your_database_password
DB_NAME=document_processing_db

MYSQL_ROOT_PASSWORD=your_root_password
MYSQL_DATABASE=document_processing_db
MYSQL_USER=document_user
MYSQL_PASSWORD=your_database_password
```

Use your own secure passwords. Do not commit `.env` to Git.

## Running with Docker

Build and start the application:

```bash
docker compose up -d --build
```

Check running containers:

```bash
docker compose ps
```

View API logs:

```bash
docker logs document-processor
```

Stop the application:

```bash
docker compose down
```

Persistent volumes are retained when using `docker compose down`.

## API Documentation

Once the application is running, access:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/documents/upload` | Upload and process a PDF |
| GET | `/api/v1/documents/` | List documents |
| GET | `/api/v1/documents/{document_id}` | Retrieve a document |
| GET | `/health` | Application health check |

The document listing endpoint supports search, status filtering, and pagination.

## Running Tests

Run the automated test suite:

```bash
pytest -v
```

Run code quality checks:

```bash
python -m pylint --source-roots=. app
ruff check app tests
ruff format --check app tests
```

## CI/CD Pipeline

GitHub Actions automatically runs the following checks on pushes and pull requests targeting the `main` branch:

1. Pylint code analysis.
2. Ruff lint checks.
3. Ruff formatting validation.
4. Pytest automated tests.
5. Docker image build.

## Future Enhancements

- OCR support for scanned PDFs.
- Background document processing.
- Authentication and authorization.
- Cloud object storage integration.
- LLM-based document summarization.
- Retrieval-Augmented Generation (RAG).
- AI-powered document question answering.

---

**Repository:** https://github.com/thshantest/document-processor
