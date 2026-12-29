from fastapi import (
    APIRouter,
    Depends,
    status
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.core.security import (
    create_access_token,
    create_refresh_token
)

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    LoginResponse,
    RefreshRequest,
    AccessTokenResponse
)

from app.services.auth_service import (
    register_user,
    authenticate_user,
    refresh_access_token
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):

    return register_user(db, request)


@router.post(
    "/login",
    response_model=LoginResponse
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):

    user = authenticate_user(db, request)

    return LoginResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
        user=UserResponse.model_validate(user)
    )


@router.post(
    "/refresh",
    response_model=AccessTokenResponse
)
def refresh(
    request: RefreshRequest,
    db: Session = Depends(get_db)
):

    access_token = refresh_access_token(
        db,
        request.refresh_token
    )

    return AccessTokenResponse(
        access_token=access_token
    )