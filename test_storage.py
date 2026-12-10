
from app.services.pdf_service import extract_pdf_pages
from app.services.chunking_service import chunk_pdf_pages
from app.services.embedding_service import generate_embeddings
from app.services.vector_store_service import store_chunks
from app.database.mongodb import database, check_connection

pdf_path = "storage/uploads/kiro.pdf"

try:
    # 1. Check MongoDB
    if not check_connection():
        raise Exception("MongoDB is not connected")

    # 2. Extract PDF
    pages = extract_pdf_pages(pdf_path)

    # 3. Create chunks
    chunks = chunk_pdf_pages(
        pages,
        chunk_size=500,
        chunk_overlap=50
    )

    # 4. Generate embeddings
    texts = [chunk["text"] for chunk in chunks]
    vectors = generate_embeddings(texts)

    # 5. Store in MongoDB
    stored_count = store_chunks(
        pdf_path,
        chunks,
        vectors
    )

    print("Storage completed successfully!")
    print("Total chunks:", len(chunks))
    print("Total embeddings:", len(vectors))
    print("New or updated records:", stored_count)

    print(
        "Total records in MongoDB:",
        database["document_chunks"].count_documents({})
    )

except Exception as e:
    print("Storage failed:", e)
