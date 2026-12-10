
import pymupdf


def extract_pdf_pages(pdf_path: str) -> list[dict]:
    """
    Extract text from a PDF page by page.
    Returns page number and extracted text.
    """

    extracted_pages = []

    try:
        with pymupdf.open(pdf_path) as pdf:

            if len(pdf) == 0:
                raise ValueError("PDF is empty.")

            for page_number, page in enumerate(pdf, start=1):

                text = page.get_text("text").strip()

                if text:
                    extracted_pages.append({
                        "page_number": page_number,
                        "text": text
                    })

        return extracted_pages

    except Exception as e:
        raise ValueError(f"PDF extraction failed: {e}") from e
