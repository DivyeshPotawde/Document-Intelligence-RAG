
from fastapi import FastAPI

from app.api.ingestion import router as ingestion_router
from app.api.query import router as query_router

app = FastAPI(
    title="Document Intelligence RAG API",
    description="PDF ingestion and retrieval system",
    version="1.0.0"
)

app.include_router(
    ingestion_router,
    prefix="/api",
    tags=["Document Ingestion"]
)

app.include_router(
    query_router,
    prefix="/api",
    tags=["Document Query"]
)


@app.get("/")
def root():
    return {
        "message": "Document Intelligence RAG API is running!"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
