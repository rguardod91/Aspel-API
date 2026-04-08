from lxml import etree
from datetime import datetime
from app.schemas.invoice_schema import InvoiceCreate, ConceptBase

def parse_invoice_xml(xml_string: str) -> InvoiceCreate:
    # Namespace CFDI 4.0
    ns = {'cfdi': 'http://www.sat.gob.mx/cfd/4'}
    tree = etree.fromstring(xml_string.encode('utf-8'))
    
    conceptos_list = []
    for c in tree.xpath('//cfdi:Concepto', namespaces=ns):
        # Mapeo explícito usando los nombres exactos de los atributos del XML
        conceptos_list.append(ConceptBase(
            ClaveProdServ=c.get('ClaveProdServ'),
            Cantidad=float(c.get('Cantidad') or 0),
            ClaveUnidad=c.get('ClaveUnidad'),
            Descripcion=c.get('Descripcion'),
            ValorUnitario=float(c.get('ValorUnitario') or 0),
            Importe=float(c.get('Importe') or 0),
            ObjetoImp=c.get('ObjetoImp')
        ))

    # Extracción de cabecera con validación de existencia de nodos
    emisor = tree.find('cfdi:Emisor', ns)
    receptor = tree.find('cfdi:Receptor', ns)

    return InvoiceCreate(
        version=tree.get('Version'),
        serie=tree.get('Serie'),
        folio=tree.get('Folio'),
        fecha=datetime.fromisoformat(tree.get('Fecha')),
        subtotal=float(tree.get('SubTotal') or 0),
        moneda=tree.get('Moneda'),
        total=float(tree.get('Total') or 0),
        MetodoPago=tree.get('MetodoPago'),
        LugarExpedicion=tree.get('LugarExpedicion'),
        emisor_rfc=emisor.get('Rfc') if emisor is not None else "N/A",
        emisor_nombre=emisor.get('Nombre') if emisor is not None else "N/A",
        receptor_rfc=receptor.get('Rfc') if receptor is not None else "N/A",
        receptor_nombre=receptor.get('Nombre') if receptor is not None else "N/A",
        conceptos=conceptos_list,
        xml_raw=xml_string
    )