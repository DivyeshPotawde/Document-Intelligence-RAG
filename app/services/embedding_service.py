
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.config import GEMINI_API_KEY


embeddings_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2",
    google_api_key=GEMINI_API_KEY,
    output_dimensionality=768
)


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Generate Gemini embeddings for a list of text chunks.
    """

    if not texts:
        return []

    vectors = embeddings_model.embed_documents(texts)

    return vectors


def generate_query_embedding(question: str) -> list[float]:
    """Generate an embedding for a user's question."""

    return embeddings_model.embed_query(question)
