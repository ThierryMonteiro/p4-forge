# backend/app/main.py

from fastapi import FastAPI
from app.api.v1.endpoints import ativos, programs

# Create the main FastAPI application instance
app = FastAPI(title="P4-Forge API")

# Include the router for switch-related endpoints
#app.include_router(switches.router, prefix="/api/v1", tags=["Switches"])

# Include the router for program-related endpoints
app.include_router(programs.router, prefix="/api/v1", tags=["P4 Programs"])
app.include_router(ativos.router, prefix="/api/v1", tags=["Ativos"])

@app.get("/")
def read_root():
    """
    A simple root endpoint to confirm the API is running.
    """
    return {"message": "Welcome to the P4-Forge API"}