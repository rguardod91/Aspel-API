import sys
import json
from loguru import logger
from sqlalchemy import insert, Table, Column, Integer, String, MetaData
from app.infrastructure.database import engine

metadata = MetaData()

# Mapeo EXACTO a la tabla SQL que creaste (sin Module ni Function físicos)
logs_table = Table(
    "ApplicationLogs", metadata,
    Column("Id", Integer, primary_key=True),
    Column("Level", String),
    Column("Message", String),
    Column("Exception", String),
    Column("Properties", String)
)

def sql_server_sink(message):
    """
    Sink de Loguru para SQL Server.
    Empaqueta los metadatos dinámicamente en el campo JSON.
    """
    try:
        record = message.record
        
        # Unificamos los campos extra, el módulo y la función en un solo diccionario JSON
        properties = record.get("extra", {}).copy()
        properties["module"] = record["module"]
        properties["function"] = record["function"]
        
        log_entry = {
            "Level": record["level"].name,
            "Message": record["message"],
            "Exception": str(record["exception"]) if record["exception"] else None,
            "Properties": json.dumps(properties)
        }

        with engine.begin() as conn:
            conn.execute(insert(logs_table).values(**log_entry))
            
    except Exception as e:
        # Falla ruidosa en consola si la base de datos rechaza el log
        error_msg = f"\n{'='*50}\n❌ CRÍTICO: FALLO AL GUARDAR LOG EN BD\nError: {e}\n{'='*50}\n"
        print(error_msg, file=sys.stderr)

def setup_logging():
    logger.remove()

    # Consola: Formato legible para desarrollo
    logger.add(
        sys.stdout, 
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{module}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level="INFO"
    )

    # Base de Datos: Inserción estructurada y asíncrona (enqueue=True)
    logger.add(
        sql_server_sink, 
        level="INFO", 
        serialize=False,
        enqueue=True 
    )
    
    return logger