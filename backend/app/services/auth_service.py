
from sqlalchemy import select

from sqlalchemy.orm import Session

from sqlalchemy.exc import IntegrityError

from fastapi import HTTPException, status

from app.models.user import User

import uuid
import jwt

from app.core.security import (
    create_access_token,
    decode_token
)

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest
)

from app.core.security import (
    hash_password,
    verify_password
)


# Used to reduce timing differences for unknown emails.
DUMMY_PASSWORD_HASH = hash_password(
    "contextly-dummy-password"
)


def get_user_by_email(
    db: Session,
    email: str
) -> User | None:

    statement = select(User).where(
        User.email == email
    )

    return db.execute(
        statement
    ).scalar_one_or_none()


def register_user(
    db: Session,
    request: RegisterRequest
) -> User:

    email = str(request.email).lower()

    existing_user = get_user_by_email(
        db,
        email
    )

    if existing_user:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered"
        )

    user = User(
        name=request.name.strip(),
        email=email,
        password_hash=hash_password(
            request.password
        )
    )

    try:

        db.add(user)

        db.commit()

    except IntegrityError as exc:

        db.rollback()

        if get_user_by_email(db, email):

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered"
            ) from exc

        raise

    db.refresh(user)

    return user


def authenticate_user(
    db: Session,
    request: LoginRequest
) -> User:

    email = str(request.email).lower()

    user = get_user_by_email(
        db,
        email
    )

    stored_hash = (
        user.password_hash
        if user is not None
        else DUMMY_PASSWORD_HASH
    )

    password_valid = verify_password(
        request.password,
        stored_hash
    )

    if user is None or not password_valid:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    return user


def refresh_access_token(
    db: Session,
    refresh_token: str
) -> str:

    unauthorized_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired refresh token"
    )

    try:

        payload = decode_token(
            token=refresh_token,
            expected_type="refresh"
        )

        user_id = uuid.UUID(payload["sub"])

    except (
        jwt.InvalidTokenError,
        ValueError,
        TypeError
    ):

        raise unauthorized_exception

    user = db.get(User, user_id)

    if user is None:

        raise unauthorized_exception

    return create_access_token(user.id)