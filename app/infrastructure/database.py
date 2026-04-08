from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings # Importación vital para la arquitectura

# Usamos la URL validada por Pydantic desde el .env
engine = create_engine(
    settings.DATABASE_URL, 
    pool_pre_ping=True, 
    echo=False,
    # Aumentamos el timeout para evitar el error de Login Timeout en SQLEXPRESS
    connect_args={'timeout': 30} 
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """
    Dependency Injection para FastAPI. 
    Garantiza que la conexión se cierre después de cada request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()