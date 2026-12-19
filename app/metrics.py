import time

from fastapi import Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)

REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "path"],
)


KNOWN_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}


def _method_label(request: Request) -> str:
    """Clients can send any method string; collapse unknown ones so they cannot
    create an unbounded number of metric series."""
    method = request.method.upper()
    return method if method in KNOWN_METHODS else "OTHER"


def _route_template(request: Request) -> str:
    """Use the route pattern (/tasks/{task_id}) instead of the raw URL so that
    IDs and other user input never become metric labels."""
    route = request.scope.get("route")
    if route is not None and hasattr(route, "path"):
        return route.path
    return "unmatched"


async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        path = _route_template(request)
        if path != "/metrics":
            elapsed = time.perf_counter() - start
            method = _method_label(request)
            REQUEST_COUNT.labels(method, path, str(status)).inc()
            REQUEST_DURATION.labels(method, path).observe(elapsed)


def metrics_endpoint() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
