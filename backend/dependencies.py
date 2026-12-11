import logging
from typing import TypedDict

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from backend.auth import decode_access_token
from backend.database import get_db
from backend.models import User


logger = logging.getLogger(__name__)


class CurrentUser(TypedDict):
    id: int
    username: str
    email: str


security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_db),
) -> CurrentUser:

    token = credentials.credentials
    payload = decode_access_token(token)

    if not payload or not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user = session.query(User).filter(User.username == payload["sub"]).first()

        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
        }

    except SQLAlchemyError:
        logger.exception("Database error while retrieving authenticated user")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication could not be completed. Please try again.",
        )
