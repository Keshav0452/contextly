import uuid
import jwt

from fastapi import (
    Depends,
    HTTPException,
    status
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.core.security import decode_token

from app.models.user import User


bearer_scheme = HTTPBearer(
    auto_error=False
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None
        = Depends(bearer_scheme),

    db: Session = Depends(get_db)

) -> User:

    unauthorized_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:

        raise unauthorized_exception

    try:

        payload = decode_token(
            token=credentials.credentials,
            expected_type="access"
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

    return user