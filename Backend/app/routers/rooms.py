from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app import schemas, crud
from app.config import get_db

router = APIRouter(prefix="/rooms", tags=["Rooms"])

@router.post("/", response_model=schemas.RoomResponse)
def create_room(room: schemas.RoomCreate, db: Session = Depends(get_db)):
    return crud.create_room(db, room)

@router.get("/stats")
def get_room_stats(db: Session = Depends(get_db)):
    return crud.get_room_stats(db)

@router.get("/", response_model=List[schemas.RoomResponse])
def get_rooms(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_rooms(db, skip, limit)

@router.get("/{room_number}", response_model=schemas.RoomResponse)
def get_room(room_number: str, db: Session = Depends(get_db)):
    db_room = crud.get_room(db, room_number)
    if not db_room:
        raise HTTPException(status_code=404, detail="Room not found")
    return db_room

@router.put("/{room_number}", response_model=schemas.RoomResponse)
def update_room(room_number: str, room: schemas.RoomUpdate, db: Session = Depends(get_db)):
    db_room = crud.update_room(db, room_number, room)
    if not db_room:
        raise HTTPException(status_code=404, detail="Room not found")
    return db_room

@router.delete("/{room_number}")
def delete_room(room_number: str, db: Session = Depends(get_db)):
    if not crud.delete_room(db, room_number):
        raise HTTPException(status_code=404, detail="Room not found")
    return {"message": "Room deleted successfully"}