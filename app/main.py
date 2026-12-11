from fastapi import FastAPI, Depends
#from app.db.database import get_db
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.models.document import Document
from app.db.database import Base, engine
from app.api.routes.documents import router as documents_router

app = FastAPI(
            title="Document Processing App",
            description="API for uploading and processing PDF documents",
            version="1.0.0")

app.include_router(documents_router, prefix="/api/v1")

@app.get("/")
def home():
    return {
        "message": "Welcome to document processing app!",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

# @app.get("/health/db")
# def db_check(db:Session =  Depends(get_db)):
#     db.execute(text("SELECT 1"))
#     return {
#         "status": "connected",
#         "database": "MySQL"
#     }
