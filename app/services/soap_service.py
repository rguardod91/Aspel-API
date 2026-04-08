from lxml import etree
from app.services.xml_engine import parse_invoice_xml
from app.repository.invoice_repository import InvoiceRepository
from app.infrastructure.logger_config import logger

class SoapInvoiceService:
    def __init__(self, repository: InvoiceRepository):
        self.repository = repository

    async def handle_soap_request(self, soap_body: bytes) -> int:
        """
        Extrae el contenido del Body de un sobre SOAP y procesa la factura.
        """
        try:
            tree = etree.fromstring(soap_body)
            # Namespace estándar para SOAP 1.1 o 1.2
            namespaces = {'soap': 'http://schemas.xmlsoap.org/soap/envelope/'}
            
            # Buscamos el contenido dentro del Body (asumiendo que el XML de la factura viene ahí)
            # En una implementación SOAP estricta, buscaríamos el nodo específico del contrato
            invoice_xml_node = tree.xpath('//soap:Body/*', namespaces=namespaces)[0]
            invoice_xml_str = etree.tostring(invoice_xml_node, encoding='unicode')

            # Parsear el XML interno (CFDI 4.0)
            invoice_dto = parse_invoice_xml(invoice_xml_str)
            
            # Persistir
            return self.repository.save_invoice(invoice_dto)

        except Exception as e:
            logger.error(f"Error procesando sobre SOAP: {str(e)}")
            raise ValueError("El formato del sobre SOAP o el XML interno es inválido")