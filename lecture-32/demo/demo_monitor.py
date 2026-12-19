from time import perf_counter
from fastapi import FastAPI, Response
from prometheus_client import (
    Counter, Gauge, Histogram, generate_latest,
    CONTENT_TYPE_LATEST,
)
app = FastAPI()
requests = Counter("demo_http_requests_total",
                   "Completed requests", ["status"])
active = Gauge("demo_http_in_progress", "Active requests")
duration = Histogram("demo_http_duration_seconds",
                     "Request processing time")
@app.get("/demo")
def demo(fail: bool = False):
    start = perf_counter()
    with active.track_inprogress():
        status = 503 if fail else 200
        requests.labels(status=str(status)).inc()
        duration.observe(perf_counter() - start)
        return Response(status_code=status)
@app.get("/metrics")
def metrics():
    return Response(generate_latest(),
                    media_type=CONTENT_TYPE_LATEST)
