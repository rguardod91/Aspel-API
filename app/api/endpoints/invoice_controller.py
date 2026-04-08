from fastapi import APIRouter, Request, Depends, HTTPException, Response, Path
from sqlalchemy.orm import Session
from typing import Any

# Infraestructura y Seguridad
from app.infrastructure.database import get_db
from app.core.security import get_current_user

# Esquemas y Servicios
from app.schemas.invoice_schema import InvoiceResponse
from app.repository.invoice_repository import InvoiceRepository
from app.services.soap_service import SoapInvoiceService
from app.services.invoice_query_service import InvoiceQueryService

# Definición de Routers Independientes para evitar colisiones
soap_router = APIRouter(prefix="/soap", tags=["SOAP Services"])
invoice_router = APIRouter(prefix="/invoices", tags=["Invoices"])

# --- ENDPOINTS SOAP ---

@soap_router.post("/ingest", status_code=201)
async def receive_soap_invoice(
    request: Request, 
    db: Session = Depends(get_db),
    user: str = Depends(get_current_user)
) -> Response:
    """
    Recibe un sobre SOAP con el XML de la factura.
    Valida la estructura, persiste en SQL Server 2019 y retorna un XML de respuesta.
    """
    body = await request.body()
    if not body:
        raise HTTPException(status_code=400, detail="Cuerpo de petición vacío")

    repo = InvoiceRepository(db)
    service = SoapInvoiceService(repo)
    
    try:
        invoice_id = await service.handle_soap_request(body)
        
        # Estándar SOAP Response
        soap_response = f"""<?xml version="1.0" encoding="UTF-8"?>
        <soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
            <soap:Body>
                <IngestResponse>
                    <Status>Success</Status>
                    <InvoiceId>{invoice_id}</InvoiceId>
                </IngestResponse>
            </soap:Body>
        </soap:Envelope>"""
        
        return Response(content=soap_response, media_type="text/xml")

    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception:
        # El Middleware de Observabilidad ya registra el stack trace detallado en la BD
        raise HTTPException(status_code=500, detail="Error interno en el procesamiento de la factura")

# --- ENDPOINTS JSON ---

@invoice_router.get("/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    invoice_id: int = Path(..., gt=0, description="ID único de la factura en el sistema"),
    db: Session = Depends(get_db),
    token_data: dict = Depends(get_current_user)
) -> Any:
    """
    Retorna la factura y sus conceptos en formato JSON estructurado.
    Requiere un token JWT con vida útil máxima de 30 segundos.
    """
    repo = InvoiceRepository(db)
    service = InvoiceQueryService(repo)
    
    return await service.get_invoice_details(invoice_id)