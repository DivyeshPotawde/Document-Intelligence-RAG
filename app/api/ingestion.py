
import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.database.mongodb import database
from app.services.pdf_service import extract_pdf_pages
from app.services.chunking_service import chunk_pdf_pages
from app.services.embedding_service import generate_embeddings
from app.services.vector_store_service import (
    calculate_file_hash,
    store_chunks
)

router = APIRouter()

collection = database["document_chunks"]
UPLOAD_DIR = Path("storage/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/ingest")
def ingest_pdf(file: UploadFile = File(...)):

    # 1. Validate file type
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # 2. Save uploaded PDF with a unique temporary name
    file_path = UPLOAD_DIR / f"{uuid.uuid4().hex}.pdf"

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 3. Calculate SHA-256 hash
        document_hash = calculate_file_hash(str(file_path))

        # 4. Check whether this document already exists
        existing_document = collection.find_one(
            {"document_hash": document_hash},
            {"_id": 1}
        )

        if existing_document:
            file_path.unlink(missing_ok=True)

            return {
                "message": "Document already exists.",
                "duplicate": True
            }

        # 5. Extract PDF text
        pages = extract_pdf_pages(str(file_path))

        if not pages:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF."
            )

        # 6. Split text into chunks
        chunks = chunk_pdf_pages(
            pages,
            chunk_size=500,
            chunk_overlap=50
        )

        # 7. Generate embeddings
        texts = [chunk["text"] for chunk in chunks]
        vectors = generate_embeddings(texts)

        # 8. Store chunks, vectors and metadata
        stored_count = store_chunks(
            str(file_path),
            chunks,
            vectors,
            document_name=file.filename
        )

        return {
            "message": "PDF ingested successfully.",
            "document_name": file.filename,
            "total_pages": len(pages),
            "total_chunks": len(chunks),
            "total_embeddings": len(vectors),
            "stored_records": stored_count,
            "duplicate": False
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"PDF ingestion failed: {str(e)}"
        )

    finally:
        file.file.close()
