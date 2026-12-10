
import pymupdf

pdf_path = "storage/uploads/47b9382dc169468e8e8c5073f9c1fd65.pdf"

doc = pymupdf.open(pdf_path)

for page_number, page in enumerate(doc, start=1):
    print("\n" + "=" * 60)
    print(f"PAGE {page_number}")
    print("=" * 60)
    print(page.get_text())

doc.close()
