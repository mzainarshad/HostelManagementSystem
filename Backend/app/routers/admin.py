from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from app import schemas, crud
from app.config import get_db

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.post("/register", response_model=schemas.AdminResponse)
def register_admin(admin: schemas.AdminCreate, db: Session = Depends(get_db)):
    db_admin = crud.create_admin(db, admin)
    if not db_admin:
        raise HTTPException(status_code=400, detail="Username already exists")
    return db_admin

@router.post("/login", response_model=schemas.AdminResponse)
def login_admin(admin: schemas.AdminLogin, db: Session = Depends(get_db)):
    db_admin = crud.verify_admin(db, admin)
    if not db_admin:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return db_admin

@router.get("/dashboard", response_model=schemas.DashboardStats)
def get_dashboard(db: Session = Depends(get_db)):
    return crud.get_dashboard_stats(db)