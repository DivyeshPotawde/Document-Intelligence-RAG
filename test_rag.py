
from app.services.rag_service import generate_answer

question = "How do I configure MFA in Kiro?"

try:
    result = generate_answer(question)

    print("\nUSER QUESTION:")
    print(question)

    print("\nGENERATED ANSWER:")
    print(result["answer"])

    print("\nSOURCE PAGES:")
    print(result["sources"])

except Exception as e:
    print("RAG Error:", e)
