import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status

from backend.schemas import ChatRequest, ChatResponse
from backend.dependencies import get_current_user, CurrentUser
from backend.rate_limiter import limiter
from src.graph import ask_agent


router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/chat", response_model=ChatResponse)
@limiter.limit("20/minute")
def chat(
    request: Request,
    chat_data: ChatRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    logger.info(
        "Chat request received from user: %s",
        current_user["username"],
    )

    try:
        answer = ask_agent(chat_data.question)

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Agent returned an empty or invalid response")

        logger.info(
            "Chat request completed for user: %s",
            current_user["username"],
        )

        return ChatResponse(answer=answer)

    except Exception:
        logger.exception(
            "Chat request failed for user: %s",
            current_user["username"],
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The assistant could not process your request. Please try again.",
        )
