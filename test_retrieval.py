
from app.services.retrieval_service import retrieve_relevant_chunks

question = "How do I configure MFA in Kiro?"

try:
    results = retrieve_relevant_chunks(question, top_k=3)

    print("User Question:", question)
    print("\nRetrieved Chunks:", len(results))

    for result in results:
        print("\nPage:", result["page_number"])
        print("Chunk ID:", result["chunk_id"])
        print("Similarity Score:", result["score"])
        print("Content:", result["text"][:300])

except Exception as e:
    print("Retrieval failed:", e)
