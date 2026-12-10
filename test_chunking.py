
from app.services.pdf_service import extract_pdf_pages
from app.services.chunking_service import chunk_pdf_pages

pdf_path = "storage/uploads/kiro.pdf"

pages = extract_pdf_pages(pdf_path)

chunks = chunk_pdf_pages(
    pages,
    chunk_size=500,
    chunk_overlap=50
)

print("Total PDF Pages:", len(pages))
print("Total Chunks:", len(chunks))

for chunk in chunks[:5]:
    print("\nChunk ID:", chunk["chunk_id"])
    print("Page:", chunk["page_number"])
    print("Content:", chunk["text"][:200])
