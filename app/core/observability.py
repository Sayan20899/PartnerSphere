import time, logging
from fastapi import Request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

REQUESTS = Counter("partnersphere_http_requests_total","HTTP requests",["method","path","status"])
LATENCY = Histogram("partnersphere_http_request_duration_seconds","HTTP request duration",["method","path"])
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("partnersphere")
async def metrics_endpoint():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
async def metrics_middleware(request: Request, call_next):
    start=time.perf_counter()
    response=await call_next(request)
    path=request.url.path
    REQUESTS.labels(request.method,path,str(response.status_code)).inc()
    LATENCY.labels(request.method,path).observe(time.perf_counter()-start)
    return response
