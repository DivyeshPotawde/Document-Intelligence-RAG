
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.llm import llm
from app.services.retrieval_service import retrieve_relevant_chunks


prompt = ChatPromptTemplate.from_template("""
You are a helpful document assistant.

Answer the user's question using ONLY the provided context.

Rules:
1. Do not use outside knowledge.
2. If the answer is not available in the context,
   clearly say: "This information is not available in the document."
3. Keep the answer simple and clear.
4. Mention the relevant source page in your answer
   using this format: [Page X].
5. Never invent information or page numbers.

Context:
{context}

User Question:
{question}

Answer:
""")

rag_chain = prompt | llm | StrOutputParser()


def generate_answer(question: str, top_k: int = 3) -> dict:
    # Step 1: Retrieve relevant chunks
    retrieved_chunks = retrieve_relevant_chunks(
        question,
        top_k=top_k
    )

    # Step 2: Handle empty retrieval
    if not 
    
    :
        return {
            "answer": "This information is not available in the document.",
            "sources": []
        }

    # Step 3: Prepare context with page numbers
    context = "\n\n".join(
        f"[Page {chunk['page_number']}]\n{chunk['text']}"
        for chunk in retrieved_chunks
    )

    # Step 4: Generate answer using Groq      #invoke
    answer = rag_chain.invoke({
        "context": context,
        "question": question
    })

    # Step 5: Collect source pages
    sources = sorted({
        chunk["page_number"]
        for chunk in retrieved_chunks
    })

    return {
        "answer": answer,
        "sources": sources
    }
