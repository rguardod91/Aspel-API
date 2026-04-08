import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger
import json

class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()
        
        # El ID de correlación ayuda a trazar el log en ambientes distribuidos (QA Azure)
        correlation_id = request.headers.get("X-Correlation-ID", str(time.time()))
        
        try:
            response = await call_next(request)
            process_time = time.perf_counter() - start_time
            
            # Estructura detallada para SQL Server 2019
            log_data = {
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "total_duration_ms": round(process_time * 1000, 2),
                "correlation_id": correlation_id
            }

            logger.info(
                f"Request {request.method} {request.url.path} completed in {process_time:.4f}s",
                extra=log_data
            )
            
            response.headers["X-Process-Time"] = str(process_time)
            return response

        except Exception as e:
            # Captura de errores estructurada directa a la DB de Logs
            process_time = time.perf_counter() - start_time
            logger.error(
                f"Request failed: {str(e)}",
                extra={
                    "path": request.url.path,
                    "total_duration_ms": round(process_time * 1000, 2),
                    "exception_type": type(e).__name__
                }
            )
            raise e