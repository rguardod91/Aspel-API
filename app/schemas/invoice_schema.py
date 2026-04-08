from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime

class ConceptBase(BaseModel):
    # from_attributes es OBLIGATORIO para leer desde SQLAlchemy
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    clave_prod_serv: str = Field(alias="ClaveProdServ")
    cantidad: float = Field(alias="Cantidad")
    
    # Marcamos ClaveUnidad como Optional porque no se guardó en BD
    clave_unidad: Optional[str] = Field(default=None, alias="ClaveUnidad")
    
    descripcion: str = Field(alias="Descripcion")
    valor_unitario: float = Field(alias="ValorUnitario")
    importe: float = Field(alias="Importe")
    objeto_imp: Optional[str] = Field(default=None, alias="ObjetoImp")

class InvoiceCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)
    
    version: str
    serie: Optional[str] = None
    folio: str
    fecha: datetime
    subtotal: float
    moneda: str
    total: float
    
    # Campos que fallaron: los hacemos opcionales para la respuesta JSON
    metodo_pago: Optional[str] = Field(default=None, alias="MetodoPago")
    lugar_expedicion: Optional[str] = Field(default=None, alias="LugarExpedicion")
    
    emisor_rfc: str
    emisor_nombre: str
    receptor_rfc: str
    receptor_nombre: str
    
    # Renombramos xml_raw a xml_content para que coincida EXACTAMENTE
    # con el nombre de la columna en tu modelo Invoice (SQLAlchemy)
    xml_content: str = Field(alias="xml_raw")
    
    conceptos: List[ConceptBase]

class InvoiceResponse(InvoiceCreate):
    """
    Respuesta final enviada al cliente.
    Hereda toda la estructura validada.
    """
    id: int