import time
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from prometheus_client import Counter, Histogram

REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)
REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "path"],
)
ORDERS_CREATED = Counter("orders_created_total", "Orders created total")
CART_MERGE_TOTAL = Counter("cart_merge_total", "Cart merges total")
PRODUCT_CACHE_HIT = Counter("product_cache_hit_total", "Product cache hits total")
PRODUCT_CACHE_MISS = Counter("product_cache_miss_total", "Product cache misses total")


async def metrics_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    started_at = time.perf_counter()
    response = await call_next(request)
    path = request.scope.get("route").path if request.scope.get("route") else request.url.path
    REQUESTS_TOTAL.labels(request.method, path, str(response.status_code)).inc()
    REQUEST_DURATION.labels(request.method, path).observe(time.perf_counter() - started_at)
    return response
