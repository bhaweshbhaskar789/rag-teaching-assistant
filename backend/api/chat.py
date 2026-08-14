from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.rag_service import answer_question


router = APIRouter(
    prefix="/api",
    tags=["Chat"]
)


class ChatRequest(BaseModel):

    question: str


@router.post("/chat")
def chat(request: ChatRequest):

    question = request.question.strip()


    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )


    try:

        result = answer_question(
            question
        )

        return result


    except Exception as error:

        print(
            "RAG ERROR:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )