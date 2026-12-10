
from app.database.mongodb import database
from app.services.embedding_service import generate_query_embedding


collection = database["document_chunks"]


def retrieve_relevant_chunks(
    question: str,
    top_k: int = 3
) -> list[dict]:

    # 1. Convert question into vector
    query_vector = generate_query_embedding(question)

    # 2. Search MongoDB Vector Index
    pipeline = [
        {
            "$vectorSearch": {
                "index": "vector_index",
                "path": "embedding",
                "queryVector": query_vector,
                "numCandidates": 100,
                "limit": top_k
            }
        },
        {
            "$project": {
                "_id": 0,
                "document_name": 1,
                "chunk_id": 1,
                "page_number": 1,
                "text": 1,
                "score": {
                    "$meta": "vectorSearchScore"
                }
            }
        }
    ]

    # 3. Execute search
    results = list(collection.aggregate(pipeline))

    return results
