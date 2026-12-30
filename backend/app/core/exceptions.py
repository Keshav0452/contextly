import logging

from fastapi import Request

from fastapi.responses import JSONResponse

from fastapi.exceptions import RequestValidationError

from starlette.exceptions import HTTPException


logger = logging.getLogger(__name__)


async def http_exception_handler(
    request: Request,
    exc: HTTPException
):

    return JSONResponse(
        status_code=exc.status_code,

        headers=exc.headers,

        content={
            "success": False,
            "error": {
                "code": exc.status_code,
                "message": exc.detail
            }
        }
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):

    errors = []

    for error in exc.errors():

        errors.append({
            "field": ".".join(
                str(item)
                for item in error["loc"]
            ),
            "message": error["msg"]
        })

    return JSONResponse(
        status_code=422,

        content={
            "success": False,
            "error": {
                "code": 422,
                "message": "Validation failed",
                "details": errors
            }
        }
    )


async def global_exception_handler(
    request: Request,
    exc: Exception
):

    logger.error(
        "Unhandled error on %s %s",
        request.method,
        request.url.path,
        exc_info=exc
    )

    return JSONResponse(
        status_code=500,

        content={
            "success": False,
            "error": {
                "code": 500,
                "message": "Internal server error"
            }
        }
    )