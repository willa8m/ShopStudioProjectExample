from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from sqladmin import Admin

from app.admin.views import (
    CartAdmin,
    CartItemAdmin,
    CategoryAdmin,
    OrderAdmin,
    OrderItemAdmin,
    ProductAdmin,
    UserAdmin,
)
from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.errors import AppError
from app.core.metrics import metrics_middleware
from app.core.responses import error_response
from app.db.seed import seed_database
from app.db.session import SessionLocal, engine

settings = get_settings()

app = FastAPI(title=settings.app_name)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.middleware("http")(metrics_middleware)
app.mount("/uploads", StaticFiles(directory=settings.upload_dir, check_dir=False), name="uploads")
app.include_router(api_router, prefix=settings.api_v1_prefix)

admin = Admin(app, engine)
for view in (UserAdmin, ProductAdmin, CategoryAdmin, CartAdmin, CartItemAdmin, OrderAdmin, OrderItemAdmin):
    admin.add_view(view)


@app.on_event("startup")
def startup() -> None:
    if settings.environment == "local":
        with SessionLocal() as db:
            seed_database(db)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next) -> Response:
    request.state.request_id = request.headers.get("X-Request-ID", f"req_{uuid4().hex[:12]}")
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> Response:
    return error_response(
        code=exc.code,
        message=exc.message,
        status_code=exc.status_code,
        details=exc.details,
        request_id=getattr(request.state, "request_id", None),
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> Response:
    first = exc.errors()[0] if exc.errors() else {}
    return error_response(
        code="VALIDATION_ERROR",
        message=str(first.get("msg", "Validation error")),
        status_code=422,
        details={"field": ".".join(str(part) for part in first.get("loc", []))},
        request_id=getattr(request.state, "request_id", None),
    )
