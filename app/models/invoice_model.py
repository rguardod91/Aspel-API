from sqlalchemy import Column, Integer, String, Numeric, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.infrastructure.database import Base
from datetime import datetime

class Invoice(Base):
    __tablename__ = "Invoices"

    id = Column(Integer, primary_key=True, index=True)
    version = Column(String(10), nullable=False)
    serie = Column(String(20))
    folio = Column(String(50), nullable=False)
    fecha = Column(DateTime, nullable=False)
    subtotal = Column(Numeric(18, 4), nullable=False)
    moneda = Column(String(10), nullable=False)
    total = Column(Numeric(18, 4), nullable=False)
    
    # Datos de Identidad
    emisor_rfc = Column(String(15), index=True)
    emisor_nombre = Column(String(255))
    receptor_rfc = Column(String(15), index=True)
    receptor_nombre = Column(String(255))
    
    # Auditoría y Almacenamiento
    xml_content = Column(Text, nullable=False) # Almacena el XML completo
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relaciones
    conceptos = relationship("InvoiceConcept", back_populates="invoice", cascade="all, delete-orphan")

class InvoiceConcept(Base):
    __tablename__ = "InvoiceConcepts"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("Invoices.id"))
    clave_prod_serv = Column(String(20))
    cantidad = Column(Numeric(18, 4))
    descripcion = Column(String(500))
    valor_unitario = Column(Numeric(18, 4))
    importe = Column(Numeric(18, 4))

    invoice = relationship("Invoice", back_populates="conceptos")