# backend/app/api/v1/endpoints/ativos.py

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)
from sqlalchemy.orm import Session
from typing import List

from app.db import models, session
from app import schemas
# You'll need a service to handle the compiler interaction
from app.services import p4_compiler

router = APIRouter()

@router.post("/ativos/create", response_model=schemas.AtivoCreate)
async def create_ativo(
        ativo: schemas.AtivoCreate,
        db: Session = Depends(session.get_db)
):
    """
    Create a new Ativo entry in the database.
    """

    #verify if ativo with the same name already exists
    if db.query(models.Ativos).filter(models.Ativos.nome == ativo.nome).first():
        raise HTTPException(status_code=400, detail="Ativo with this name already exists.")

    #verify if ativo with the same endereco_ip already exists
    if db.query(models.Ativos).filter(models.Ativos.endereco_ip == ativo.endereco_ip).first():
        raise HTTPException(status_code=400, detail="Ativo with this endereco_ip already exists.")


    #verify if ativo has proper JSON format in info_adicional
    if ativo.info_adicional:
        try:
            import json
            json.loads(ativo.info_adicional)
        except ValueError as e:
            raise HTTPException(status_code=400, detail="info_adicional must be a valid JSON string.")

    db_ativo = models.Ativos(
        nome=ativo.nome,
        endereco_ip=ativo.endereco_ip,
        porta_grpc=ativo.porta_grpc,
        device_id=ativo.device_id,
        arquitetura=ativo.arquitetura,
        status=ativo.status,
        localizacao=ativo.localizacao,
        ultima_verificacao=ativo.ultima_verificacao,
        info_adicional=ativo.info_adicional
    )
    db.add(db_ativo)
    db.commit()
    db.refresh(db_ativo)
    return db_ativo


@router.get("/ativos", response_model=List[schemas.ProgramaP4])
def list_ativos(db: Session = Depends(session.get_db)):
    """
    List all Ativos in the database.
    """
    ativos = db.query(models.Ativos).all()
    return ativos

