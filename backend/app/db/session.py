# backend/app/db/session.py

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Load environment variables from the .env file in the project root
# The path is relative to where the script is run (the project root)
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("No DATABASE_URL set for the database connection")

# The engine is the entry point to the database.
# It's configured with the DB URL and handles connection pooling.
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# SessionLocal is a factory for creating new Session objects.
# It's not the session itself, but a class that will create sessions.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is a factory for declarative model classes.
# Our ORM models in models.py will inherit from this class.
Base = declarative_base()


# FastAPI Dependency for database sessions
def get_db():
    """
    A generator function that yields a new SQLAlchemy Session
    for each incoming request and ensures it's closed afterward.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()