from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AuthenticationError(RuntimeError):
    pass


class DependencyUnavailableError(RuntimeError):
    pass


class RepositoryError(RuntimeError):
    pass


ERROR_CODES = {
    401: "AUTHENTICATION_REQUIRED", 403: "FORBIDDEN", 404: "NOT_FOUND",
    413: "REQUEST_TOO_LARGE", 422: "VALIDATION_ERROR", 429: "RATE_LIMITED",
    502: "UPSTREAM_ERROR", 503: "SERVICE_UNAVAILABLE", 504: "UPSTREAM_TIMEOUT",
}


def error_response(request: Request, status: int, code: str, message: str,
                   headers: dict | None = None) -> JSONResponse:
    return JSONResponse(status_code=status, headers=headers, content={
        "error": {"code": code, "message": message, "request_id": request.state.request_id}
    })


async def request_id_middleware(request: Request, call_next):
    request.state.request_id = str(uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


async def handle_http_error(request: Request, exc: HTTPException) -> JSONResponse:
    message = exc.detail if isinstance(exc.detail, str) else "Request failed."
    return error_response(request, exc.status_code, ERROR_CODES.get(exc.status_code, "REQUEST_ERROR"),
                          message, exc.headers)


async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    return error_response(request, 422, "VALIDATION_ERROR", "Request data is invalid.")


async def handle_dependency_error(request: Request, exc: DependencyUnavailableError) -> JSONResponse:
    return error_response(request, 503, "SERVICE_UNAVAILABLE", str(exc))


async def handle_repository_error(request: Request, exc: RepositoryError) -> JSONResponse:
    return error_response(request, 503, "DATABASE_ERROR", "A database operation failed.")


def install_exception_handlers(app: FastAPI) -> None:
    app.middleware("http")(request_id_middleware)
    app.add_exception_handler(HTTPException, handle_http_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(DependencyUnavailableError, handle_dependency_error)
    app.add_exception_handler(RepositoryError, handle_repository_error)
