
from app.services.pdf_service import extract_pdf_pages

pdf_path = "storage/uploads/kiro.pdf"

try:
    pages = extract_pdf_pages(pdf_path)

    print("PDF extracted successfully!")
    print("Total pages:", len(pages))

    for page in pages[:2]:
        print("\nPage Number:", page["page_number"])
        print("Extracted Text:")
        print(page["text"][:500])

except Exception as e:
    print("Error:", e)
