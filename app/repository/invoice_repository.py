import time
from typing import Optional
from sqlalchemy.orm import Session, joinedload

# Infraestructura y Modelos
from app.models.invoice_model import Invoice, InvoiceConcept
from app.schemas.invoice_schema import InvoiceCreate
from app.infrastructure.logger_config import logger

class InvoiceRepository:
    def __init__(self, db: Session):
        self.db = db

    def save_invoice(self, invoice_data: InvoiceCreate) -> int:
        """
        Persiste una factura y sus conceptos en una transacción atómica.
        Registra el tiempo de ejecución para monitoreo de rendimiento.
        """
        start_db_time = time.perf_counter()
        try:
            # Mapeo de Cabecera
            new_invoice = Invoice(
                version=invoice_data.version,
                serie=invoice_data.serie,
                folio=invoice_data.folio,
                fecha=invoice_data.fecha,
                subtotal=invoice_data.subtotal,
                moneda=invoice_data.moneda,
                total=invoice_data.total,
                emisor_rfc=invoice_data.emisor_rfc,
                emisor_nombre=invoice_data.emisor_nombre,
                receptor_rfc=invoice_data.receptor_rfc,
                receptor_nombre=invoice_data.receptor_nombre,
                xml_content=invoice_data.xml_raw
            )

            # Mapeo de Conceptos (Relación 1:N)
            for concepto in invoice_data.conceptos:
                db_concepto = InvoiceConcept(
                    clave_prod_serv=concepto.clave_prod_serv,
                    cantidad=concepto.cantidad,
                    descripcion=concepto.descripcion,
                    valor_unitario=concepto.valor_unitario,
                    importe=concepto.importe
                )
                new_invoice.conceptos.append(db_concepto)

            self.db.add(new_invoice)
            self.db.commit()
            self.db.refresh(new_invoice)
            
            # Observabilidad: Latencia de persistencia
            db_duration = time.perf_counter() - start_db_time
            logger.info(
                "Invoice persisted to SQL Server", 
                extra={
                    "db_time_ms": round(db_duration * 1000, 2),
                    "invoice_folio": invoice_data.folio,
                    "invoice_id": new_invoice.id
                }
            )
            
            return new_invoice.id
        except Exception as e:
            self.db.rollback()
            logger.error(
                "Fallo crítico en persistencia SQL",
                extra={"error_detail": str(e)}
            )
            raise e

    def get_by_id(self, invoice_id: int) -> Optional[Invoice]:
        """
        Obtiene una factura mediante Eager Loading para optimizar la consulta.
        Implementa trazabilidad de lectura.
        """
        start_db_time = time.perf_counter()
        try:
            result = (
                self.db.query(Invoice)
                .options(joinedload(Invoice.conceptos))
                .filter(Invoice.id == invoice_id)
                .first()
            )
            
            db_duration = time.perf_counter() - start_db_time
            logger.info(
                "Consulta de lectura finalizada", 
                extra={
                    "db_time_ms": round(db_duration * 1000, 2), 
                    "invoice_id": invoice_id
                }
            )
            return result
        except Exception as e:
            logger.error(
                "Error en consulta de base de datos",
                extra={"error_detail": str(e), "invoice_id": invoice_id}
            )
            raise e