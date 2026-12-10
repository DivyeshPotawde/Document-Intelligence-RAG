
import hashlib
from datetime import datetime, timezone

from pymongo import UpdateOne
from app.database.mongodb import database


collection = database["document_chunks"]

#hasing-sha-256
def calculate_file_hash(pdf_path: str) -> str:
    """Generate a unique SHA-256 fingerprint for the PDF."""

    sha256 = hashlib.sha256()

    with open(pdf_path, "rb") as pdf_file:
        for block in iter(lambda: pdf_file.read(4096), b""):
            sha256.update(block)

    return sha256.hexdigest()


def store_chunks(
    pdf_path: str,
    chunks: list[dict],
    vectors: list[list[float]],
    document_name: str = None
) -> int:
    """Store chunks, embeddings and metadata in MongoDB."""

    if len(chunks) != len(vectors):
        raise ValueError("Chunks and embeddings count do not match.")

    if not chunks:
        return 0

    document_hash = calculate_file_hash(pdf_path)
    document_name = document_name or pdf_path.split("/")[-1].split("\\")[-1]
    operations = []

    for chunk, vector in zip(chunks, vectors):

        record_id = f"{document_hash}_{chunk['chunk_id']}"

        document = {
            "document_name": document_name,
            "document_hash": document_hash,
            "chunk_id": chunk["chunk_id"],
            "page_number": chunk["page_number"],
            "chunk_index": chunk["chunk_index"],
            "text": chunk["text"],
            "embedding": vector,
            "created_at": datetime.now(timezone.utc)
        }

        operations.append(
            UpdateOne(
                {"_id": record_id},
                {"$set": document},
                upsert=True
            )
        )

    result = collection.bulk_write(operations)

    return result.upserted_count + result.modified_count
