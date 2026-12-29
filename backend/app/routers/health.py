from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy import text

from sqlalchemy.orm import Session

from sqlalchemy.exc import SQLAlchemyError

from app.core.database import get_db


router = APIRouter(
    tags=["Health"]
)


@router.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "contextly-backend"
    }


@router.get("/health/db")
def database_health_check(
    db: Session = Depends(get_db)
):

    try:

        result = db.execute(
            text("SELECT 1")
        ).scalar_one()

        return {
            "status": "healthy",
            "database": "PostgreSQL",
            "result": result
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )