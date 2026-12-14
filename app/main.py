"""Main module for initializing the Document Processing FastAPI application."""

from fastapi import FastAPI

from app.api.routes.documents import router as documents_router

app = FastAPI(
    title="Document Processing App",
    description="API for uploading and processing PDF documents",
    version="1.0.0",
)

app.include_router(documents_router, prefix="/api/v1")


@app.get("/")
def home():
    """Return the welcome message and application status."""
    return {"message": "Welcome to document processing app!", "status": "success"}


@app.get("/health")
def health_check():
    """Return the application's health status."""
    return {"status": "healthy"}


# @app.get("/health/db")
# def db_check(db:Session =  Depends(get_db)):
#     db.execute(text("SELECT 1"))
#     return {
#         "status": "connected",
#         "database": "MySQL"
#     }
