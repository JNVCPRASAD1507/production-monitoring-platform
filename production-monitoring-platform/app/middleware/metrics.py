

import time

from starlette.requests import Request

from app.monitoring.prometheus import (
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION,
)


async def metrics_middleware(
    request: Request,
    call_next,
):

    # Avoid measuring Prometheus scraping itself
    if request.url.path == "/metrics":
        return await call_next(request)

    start_time = time.perf_counter()

    status_code = "500"

    try:
        response = await call_next(request)

        status_code = str(response.status_code)

        return response

    finally:

        duration = time.perf_counter() - start_time

        route = request.scope.get("route")

        endpoint = (
            route.path
            if route is not None
            else "unmatched"
        )

        HTTP_REQUESTS_TOTAL.labels(
            method=request.method,
            endpoint=endpoint,
            status_code=status_code,
        ).inc()

        HTTP_REQUEST_DURATION.labels(
            method=request.method,
            endpoint=endpoint,
        ).observe(duration)

