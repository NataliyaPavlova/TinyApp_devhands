# middleware_cpu.py
import time
from fastapi import Request
import logging

logger = logging.getLogger(__name__)


async def cpu_time_middleware(request: Request, call_next):
    start = time.process_time()
    response = await call_next(request)
    cpu_time = time.process_time() - start
    response.headers["X-CPU-Time"] = f"{cpu_time:.6f}"
    logger.info(f"✅ CPU time for {request.url.path}: {cpu_time:.6f}s")
    return response
