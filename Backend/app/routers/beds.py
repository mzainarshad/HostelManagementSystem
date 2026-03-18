from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app import schemas, crud
from app.config import get_db

router = APIRouter(prefix="/beds", tags=["Beds"])

@router.post("/", response_model=schemas.BedResponse)
def create_bed(bed: schemas.BedCreate, db: Session = Depends(get_db)):
    return crud.create_bed(db, bed)

@router.get("/", response_model=List[schemas.BedResponse])
def get_beds(
    skip: int = 0,
    limit: int = 100,
    room_number: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return crud.get_beds(db, room_number, skip, limit)

@router.put("/{bed_id}", response_model=schemas.BedResponse)
def update_bed(bed_id: int, bed: schemas.BedUpdate, db: Session = Depends(get_db)):
    db_bed = crud.update_bed(db, bed_id, bed)
    if not db_bed:
        raise HTTPException(status_code=404, detail="Bed not found")
    return db_bed

@router.delete("/{bed_id}")
def delete_bed(bed_id: int, db: Session = Depends(get_db)):
    if not crud.delete_bed(db, bed_id):
        raise HTTPException(status_code=404, detail="Bed not found")
    return {"message": "Bed deleted successfully"}