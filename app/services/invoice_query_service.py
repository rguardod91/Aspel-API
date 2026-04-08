import asyncio
from fastapi import HTTPException, status
from app.repository.invoice_repository import InvoiceRepository
from app.schemas.invoice_schema import InvoiceResponse

class InvoiceQueryService:
    def __init__(self, repository: InvoiceRepository):
        self.repository = repository

    async def get_invoice_details(self, invoice_id: int) -> InvoiceResponse:

        # Ejecución segura en un hilo secundario (Non-blocking I/O)
        invoice_db = await asyncio.to_thread(self.repository.get_by_id, invoice_id)
        
        if not invoice_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail=f"Factura con ID {invoice_id} no encontrada"
            )

        # La conversión de Modelo SQLAlchemy a DTO Pydantic 
        # se realiza mediante la configuración from_attributes=True del esquema
        return InvoiceResponse.model_validate(invoice_db)