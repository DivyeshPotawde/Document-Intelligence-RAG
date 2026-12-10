
import os
from dotenv import load_dotenv
from urllib.parse import quote_plus

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

MONGO_USERNAME = os.getenv("MONGO_USERNAME")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD")
MONGO_CLUSTER_URL = os.getenv("MONGO_CLUSTER_URL")

DATABASE_NAME = os.getenv(
    "DATABASE_NAME",
    "document_intelligence"
)

MONGODB_URI = (
    f"mongodb+srv://{quote_plus(MONGO_USERNAME)}:"
    f"{quote_plus(MONGO_PASSWORD)}"
    f"@{MONGO_CLUSTER_URL}/?appName=rag-cluster"
)
