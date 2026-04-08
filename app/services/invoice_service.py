from fastapi import HTTPException, status
from app.repository.invoice_repository import InvoiceRepository
from app.schemas.invoice_schema import InvoiceResponse

class InvoiceService:
    def __init__(self, repository: InvoiceRepository):
        self.repository = repository

    def get_invoice(self, invoice_id: int) -> InvoiceResponse:
        """
        Recupera una factura por su ID interno.
        La serialización a InvoiceResponse es manejada automáticamente por Pydantic en el Router.
        """
        db_invoice = self.repository.get_by_id(invoice_id)
        
        if not db_invoice:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Factura con ID {invoice_id} no encontrada en el sistema."
            )
            
        return db_invoice