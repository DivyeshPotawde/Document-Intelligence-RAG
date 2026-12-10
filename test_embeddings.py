
from app.services.pdf_service import extract_pdf_pages
from app.services.chunking_service import chunk_pdf_pages
from app.services.embedding_service import generate_embeddings

# Step 1: Extract PDF
pages = extract_pdf_pages("storage/uploads/kiro.pdf")

# Step 2: Create chunks
chunks = chunk_pdf_pages(
    pages,
    chunk_size=500,
    chunk_overlap=50
)

# Step 3: Extract chunk text
texts = [chunk["text"] for chunk in chunks]

# Step 4: Generate embeddings
vectors = generate_embeddings(texts)

print("Total chunks:", len(chunks))
print("Total embeddings:", len(vectors))

if vectors:
    print("Vector dimensions:", len(vectors[0]))
    print("First 5 values:", vectors[0][:5])
    print("Embedding generation successful!")
