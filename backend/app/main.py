import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.routes.enquiries import limiter as enquiry_limiter
from app.routes.enquiries import router as enquiries_router
from app.routes.health import router as health_router

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Jumbo Lifting Solutions API", version="1.0.0")
app.state.limiter = enquiry_limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.exception_handler(RequestValidationError)
async def validation_error_response(_request: Request, _exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": "Please check the submitted fields."})


@app.middleware("http")
async def hide_unexpected_errors(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        logger.exception("Unhandled request error path=%s", request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Something went wrong. Please try again."})


app.include_router(health_router)
app.include_router(enquiries_router)
