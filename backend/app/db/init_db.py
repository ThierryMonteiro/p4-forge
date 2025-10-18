import logging
from .session import engine, SessionLocal
from . import models

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db() -> None:
    # The import of models here is crucial.
    # It ensures that all models inheriting from Base are known to SQLAlchemy
    # before we call create_all.
    logger.info("Creating database tables...")
    try:
        models.Base.metadata.create_all(bind=engine)
        logger.info("Tables created successfully. ✨")
    except Exception as e:
        logger.error(f"Error creating tables: {e}")
        raise

if __name__ == "__main__":
    init_db()