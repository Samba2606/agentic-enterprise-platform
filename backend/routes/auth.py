import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    status,
)
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User
from backend.schemas import RegisterRequest, LoginRequest, TokenResponse
from backend.auth import (
    hash_password,
    verify_password,
    create_access_token,
)
from backend.rate_limiter import limiter


router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(
    request: RegisterRequest,
    session: Session = Depends(get_db),
):
    try:
        existing_user = (
            session.query(User)
            .filter((User.username == request.username) | (User.email == request.email))
            .first()
        )

        if existing_user:
            logger.warning("Registration rejected: account already exists")
            raise HTTPException(
                status_code=409,
                detail="Username or email already registered",
            )

        user = User(
            username=request.username,
            email=request.email,
            hashed_password=hash_password(request.password),
        )

        session.add(user)
        session.commit()

        logger.info("User registration successful: %s", user.username)

        return {"message": "User registered successfully"}

    except IntegrityError:
        session.rollback()
        logger.warning("Registration rejected: duplicate account")

        raise HTTPException(
            status_code=409,
            detail="Username or email already registered",
        )

    except SQLAlchemyError:
        session.rollback()
        logger.exception("Database error during registration")

        raise HTTPException(
            status_code=500,
            detail="Registration could not be completed. Please try again.",
        )


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
def login(
    request: Request,
    login_data: LoginRequest,
    session: Session = Depends(get_db),
):
    try:
        user = session.query(User).filter(User.username == login_data.username).first()

        if (
            not user
            or not verify_password(
                login_data.password,
                user.hashed_password,
            )
            or not user.is_active
        ):
            logger.warning(
                "Login failed for username: %s",
                login_data.username,
            )

            raise HTTPException(
                status_code=401,
                detail="Invalid username or password",
            )

        token = create_access_token({"sub": user.username})

        logger.info("Login successful for user: %s", user.username)

        return {
            "access_token": token,
            "token_type": "bearer",
        }

    except SQLAlchemyError:
        logger.exception("Database error during login")

        raise HTTPException(
            status_code=500,
            detail="Login could not be completed. Please try again.",
        )
