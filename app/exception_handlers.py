from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import ForbiddenError, NotFoundError, UnprocessableEntityError


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    async def not_found_handler(_request: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": exc.detail})

    @app.exception_handler(ForbiddenError)
    async def forbidden_handler(_request: Request, exc: ForbiddenError) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": exc.detail})

    @app.exception_handler(UnprocessableEntityError)
    async def unprocessable_handler(
        _request: Request,
        exc: UnprocessableEntityError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": exc.detail})
