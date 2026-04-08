import time
from fastapi import FastAPI, Request
from app.core.config import settings
from app.api.endpoints.auth import auth_router
from app.api.api_v1 import soap_router, invoice_router

# Importación vital: Traemos tanto el logger como la función de inicialización
from app.infrastructure.logger_config import setup_logging, logger

# 1. Inicialización Crítica de la Infraestructura de Logs
setup_logging()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# 2. Middleware de Observabilidad (Alto Nivel)
@app.middleware("http")
async def observability_middleware(request: Request, call_next):
    start_time = time.perf_counter()
    
    response = await call_next(request)
    
    process_time = time.perf_counter() - start_time
    
    logger.info(
        f"HTTP {request.method} {request.url.path} completed",
        extra={
            "http_method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "latency_ms": round(process_time * 1000, 2),
            "module": "middleware",
            "function": "observability"
        }
    )
    
    return response

# 3. Inclusión de Routers (Arquitectura Hexagonal y REST)
# Definimos el prefijo del recurso a nivel de aplicación para no acoplar el router
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(soap_router, prefix=settings.API_V1_STR)

# Inyectamos el segmento "/invoices" para que la ruta final sea /api/v1/invoices/{id}
app.include_router(invoice_router, prefix=f"{settings.API_V1_STR}/invoices")

@app.get("/health", tags=["Infrastructure"])
async def health_check():
    return {
        "status": "operational",
        "environment": settings.ENVIRONMENT,
        "version": settings.VERSION
    }

# 4. Log de Arranque (Prueba de Humo)
logger.info(
    "Sistema inicializado correctamente y conectado a base de datos", 
    extra={
        "sistema": "Aspel", 
        "version": settings.VERSION,
        "module": "main",
        "function": "startup"
    }
)