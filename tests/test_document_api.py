"""Integration tests for document API endpoints."""

import pymupdf


def create_pdf(text: str) -> bytes:
    """Generate a PDF containing sample text."""
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((50, 50), text)

    pdf_content = document.tobytes()
    document.close()

    return pdf_content


def test_upload_document(client):
    """Verify that a valid PDF can be uploaded successfully."""
    pdf_content = create_pdf("Integration testing with FastAPI")

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "integration_test.pdf",
                pdf_content,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["filename"] == "integration_test.pdf"
    assert response_data["status"] == "processed"
    assert "Integration testing with FastAPI" in response_data["extracted_text"]
    assert response_data["document_id"] is not None


def test_list_documents(client):
    """Verify that uploaded documents appear in the listing."""
    pdf_content = create_pdf("Document listing integration test")

    client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "listing_test.pdf",
                pdf_content,
                "application/pdf",
            )
        },
    )

    response = client.get("/api/v1/documents/")

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["total_documents"] == 1
    assert len(response_data["documents"]) == 1
    assert response_data["documents"][0]["filename"] == "listing_test.pdf"


def test_get_document_by_id(client):
    """Verify that document details can be retrieved by ID."""
    pdf_content = create_pdf("Document details integration test")

    upload_response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "details_test.pdf",
                pdf_content,
                "application/pdf",
            )
        },
    )

    document_id = upload_response.json()["document_id"]

    response = client.get(f"/api/v1/documents/{document_id}")

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["id"] == document_id
    assert response_data["filename"] == "details_test.pdf"
    assert "Document details integration test" in response_data["extracted_text"]


def test_upload_invalid_file_format(client):
    """Verify that unsupported file formats are rejected."""
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"This is a text file.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400


def test_upload_blank_pdf(client):
    """Verify that blank PDFs are rejected."""
    pdf_content = create_pdf("")

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "blank.pdf",
                pdf_content,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400


def test_get_nonexistent_document(client):
    """Verify that requesting a nonexistent document returns 404."""
    response = client.get("/api/v1/documents/999999")

    assert response.status_code == 404


def test_upload_oversized_pdf(client):
    """Verify that PDFs exceeding the size limit are rejected."""
    oversized_content = b"%PDF-" + (b"A" * (10 * 1024 * 1024))

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "oversized.pdf",
                oversized_content,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 413


def test_upload_without_file(client):
    """Verify that uploading without a file returns 422."""
    response = client.post("/api/v1/documents/upload")

    assert response.status_code == 422
