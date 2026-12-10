
from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_pdf_pages(
    pages: list[dict],
    chunk_size: int = 500,
    chunk_overlap: int = 50
) -> list[dict]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " ", ""]
    )

    all_chunks = []

    for page in pages:

        page_number = page["page_number"]
        page_text = page["text"]

        chunks = splitter.split_text(page_text)

        for index, chunk_text in enumerate(chunks):

            all_chunks.append({
                "chunk_id": f"page_{page_number}_chunk_{index}",
                "page_number": page_number,
                "chunk_index": index,
                "text": chunk_text
            })

    return all_chunks
