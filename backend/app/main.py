from fastapi import FastAPI
from app.routers import chat
from app.routers import demo

from fastapi.exceptions import RequestValidationError

from starlette.exceptions import HTTPException

from app.core.exceptions import (
    http_exception_handler,
    validation_exception_handler,
    global_exception_handler
)

from app.core.config import settings

from app.routers import health, auth, users, knowledge_bases

from app.routers import health, auth, users, knowledge_bases, documents

app = FastAPI(
    title=settings.app_name,
    description="AI-Powered Knowledge Assistant",
    version=settings.app_version,
    debug=settings.debug,
)

app.add_exception_handler(
    HTTPException,
    http_exception_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.add_exception_handler(
    Exception,
    global_exception_handler
)


app.include_router(health.router)

app.include_router(auth.router, prefix=settings.api_prefix)

app.include_router(users.router, prefix=settings.api_prefix)

app.include_router(knowledge_bases.router, prefix=settings.api_prefix)

app.include_router(documents.router, prefix=settings.api_prefix)

app.include_router(chat.router, prefix=settings.api_prefix)

app.include_router(demo.router,prefix=settings.api_prefix)


@app.get("/")
def root():

    return {"message": f"Welcome to {settings.app_name}"}
