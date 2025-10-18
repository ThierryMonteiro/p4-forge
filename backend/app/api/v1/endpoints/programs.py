# backend/app/api/v1/endpoints/programs.py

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

@router.post("/programs/upload/", response_model=schemas.ProgramaP4)
async def upload_p4_program(
        p4_file: UploadFile = File(...),
        name: str = Form(...),
        description: str = Form(None),
        autor: str = Form(None),
        db: Session = Depends(session.get_db)
):
    """
    Upload a P4 file, save it to the database, and trigger compilation.
    """
    # Read the content of the uploaded file
    p4_code = await p4_file.read()

    # Create the new program entry in the database
    new_program = models.ProgramaP4(
        nome=name,

        nome_do_arquivo=p4_file.filename,
        descricao=description,
        criado_por=autor,
        codigo_fonte=p4_code.decode("utf-8") # Store code as a string
    )
    db.add(new_program)
    db.commit()
    db.refresh(new_program)

    # Here you would trigger the async compilation process
    # For now, we can just return the created program
    # In a later step, p4_compiler.compile_program(new_program.id) could be called

    return new_program

@router.get("/programs/", response_model=List[schemas.ProgramaP4])
def list_p4_programs(db: Session = Depends(session.get_db)):
    """
    List all uploaded P4 programs.
    """
    programs = db.query(models.ProgramaP4).all()
    return programs