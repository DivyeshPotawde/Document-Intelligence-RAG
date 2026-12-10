
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.rag_service import generate_answer

router = APIRouter()


class QueryRequest(BaseModel):
    question: str
    top_k: int = 3


@router.post("/query")
def query_document(request: QueryRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        response = generate_answer(
            question=request.question,
            top_k=request.top_k
        )

        return response

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Query failed: {str(e)}"
        )
