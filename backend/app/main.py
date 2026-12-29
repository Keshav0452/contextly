from fastapi import FastAPI

from app.core.config import settings

from app.routers import health, auth, users


app = FastAPI(
    title=settings.app_name,
    description="AI-Powered Knowledge Assistant",
    version=settings.app_version,
    debug=settings.debug
)


app.include_router(health.router)

app.include_router(
    auth.router,
    prefix=settings.api_prefix
)

app.include_router(
    users.router,
    prefix=settings.api_prefix
)


@app.get("/")
def root():

    return {
        "message": f"Welcome to {settings.app_name}"
    }