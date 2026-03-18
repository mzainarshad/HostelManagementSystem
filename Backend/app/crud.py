from sqlalchemy.orm import Session
from sqlalchemy import func, or_, Integer
from app import models, schemas
import bcrypt
# Admin CRUD
def create_admin(db: Session, admin: schemas.AdminCreate):
    # Check if admin already exists
    existing = db.query(models.Admin).filter(models.Admin.username == admin.username).first()
    if existing:
        return None
    
    hashed_password = bcrypt.hashpw(admin.password.encode('utf-8'), bcrypt.gensalt())
    db_admin = models.Admin(
        username=admin.username,
        password=hashed_password.decode('utf-8')
    )
    db.add(db_admin)
    db.commit()
    db.refresh(db_admin)
    return db_admin

def verify_admin(db: Session, admin: schemas.AdminLogin):
    db_admin = db.query(models.Admin).filter(models.Admin.username == admin.username).first()
    if not db_admin:
        return None
    
    try:
        # Check if password matches
        if bcrypt.checkpw(admin.password.encode('utf-8'), db_admin.password.encode('utf-8')):
            return db_admin
    except (ValueError, AttributeError):
        # Password hash is invalid, return None
        return None
    
    return None

# Dashboard CRUD
def get_dashboard_stats(db: Session):
    total_students = db.query(models.Student).filter(models.Student.status == "active").count()
    
    total_rooms = db.query(models.Room).count()
    occupied_rooms = db.query(models.Room).join(models.Student).filter(models.Student.status == "active").distinct().count()
    available_rooms = total_rooms - occupied_rooms
    
    pending_payments = db.query(models.Payment).filter(
        or_(models.Payment.status == "pending", models.Payment.status == "overdue")
    ).count()
    
    available_beds = db.query(models.Bed).filter(models.Bed.is_occupied == False).count()
    
    return {
        "total_students": total_students,
        "available_rooms": available_rooms,
        "pending_payments": pending_payments,
        "available_beds": available_beds
    }

# Room CRUD
def create_room(db: Session, room: schemas.RoomCreate):
    db_room = models.Room(**room.dict())
    db.add(db_room)
    db.commit()
    db.refresh(db_room)
    
    # Create beds for the room based on capacity
    for i in range(1, room.capacity + 1):
        bed = models.Bed(
            room_number=room.room_number,
            bed_number=str(i),
            is_occupied=False
        )
        db.add(bed)
    db.commit()
    
    return db_room

def get_rooms(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Room).offset(skip).limit(limit).all()

def get_room(db: Session, room_number: str):
    return db.query(models.Room).filter(models.Room.room_number == room_number).first()

def update_room(db: Session, room_number: str, room: schemas.RoomUpdate):
    db_room = db.query(models.Room).filter(models.Room.room_number == room_number).first()
    if db_room:
        for key, value in room.dict(exclude_unset=True).items():
            setattr(db_room, key, value)
        db.commit()
        db.refresh(db_room)
    return db_room

def delete_room(db: Session, room_number: str):
    db_room = db.query(models.Room).filter(models.Room.room_number == room_number).first()
    if db_room:
        db.delete(db_room)
        db.commit()
        return True
    return False

def get_room_stats(db: Session):
    total_rooms = db.query(models.Room).count()
    occupied_rooms = db.query(models.Room).join(models.Student).filter(models.Student.status == "active").distinct().count()
    available_rooms = total_rooms - occupied_rooms
    full_rooms = db.query(models.Room).join(models.Bed).group_by(models.Room.room_number).having(
        func.sum(func.cast(models.Bed.is_occupied, Integer)) == models.Room.capacity
    ).count()
    
    return {
        "total_rooms": total_rooms,
        "available_rooms": available_rooms,
        "full_rooms": full_rooms
    }

# Bed CRUD
def create_bed(db: Session, bed: schemas.BedCreate):
    db_bed = models.Bed(**bed.dict())
    db.add(db_bed)
    db.commit()
    db.refresh(db_bed)
    return db_bed

def get_beds(db: Session, room_number: str = None, skip: int = 0, limit: int = 100):
    query = db.query(models.Bed)
    if room_number:
        query = query.filter(models.Bed.room_number == room_number)
    return query.offset(skip).limit(limit).all()

def update_bed(db: Session, bed_id: int, bed: schemas.BedUpdate):
    db_bed = db.query(models.Bed).filter(models.Bed.bed_id == bed_id).first()
    if db_bed:
        for key, value in bed.dict(exclude_unset=True).items():
            setattr(db_bed, key, value)
        db.commit()
        db.refresh(db_bed)
    return db_bed

def delete_bed(db: Session, bed_id: int):
    db_bed = db.query(models.Bed).filter(models.Bed.bed_id == bed_id).first()
    if db_bed:
        db.delete(db_bed)
        db.commit()
        return True
    return False

# Student CRUD
def create_student(db: Session, student: schemas.StudentCreate):
    db_student = models.Student(**student.dict())
    db.add(db_student)
    
    # Update bed occupancy
    if student.bed_id:
        db_bed = db.query(models.Bed).filter(models.Bed.bed_id == student.bed_id).first()
        if db_bed:
            db_bed.is_occupied = True
    
    db.commit()
    db.refresh(db_student)
    return db_student

def get_students(db: Session, skip: int = 0, limit: int = 100, search: str = None, status: str = None, fee_status: str = None):
    query = db.query(models.Student)
    
    if search:
        query = query.filter(
            or_(
                models.Student.name.ilike(f"%{search}%"),
                models.Student.id.ilike(f"%{search}%"),
                models.Student.phone.ilike(f"%{search}%")
            )
        )
    
    if status:
        query = query.filter(models.Student.status == status)
    
    if fee_status:
        query = query.filter(models.Student.fee_status == fee_status)
    
    return query.offset(skip).limit(limit).all()

def get_student(db: Session, student_id: str):
    return db.query(models.Student).filter(models.Student.id == student_id).first()

def update_student(db: Session, student_id: str, student: schemas.StudentUpdate):
    db_student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if db_student:
        # Handle bed changes
        old_bed_id = db_student.bed_id
        new_bed_id = student.bed_id
        
        if old_bed_id != new_bed_id:
            # Free old bed
            if old_bed_id:
                old_bed = db.query(models.Bed).filter(models.Bed.bed_id == old_bed_id).first()
                if old_bed:
                    old_bed.is_occupied = False
            
            # Occupy new bed
            if new_bed_id:
                new_bed = db.query(models.Bed).filter(models.Bed.bed_id == new_bed_id).first()
                if new_bed:
                    new_bed.is_occupied = True
        
        for key, value in student.dict(exclude_unset=True).items():
            setattr(db_student, key, value)
        
        db.commit()
        db.refresh(db_student)
    return db_student

def delete_student(db: Session, student_id: str):
    db_student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if db_student:
        # Free the bed
        if db_student.bed_id:
            db_bed = db.query(models.Bed).filter(models.Bed.bed_id == db_student.bed_id).first()
            if db_bed:
                db_bed.is_occupied = False
        
        db.delete(db_student)
        db.commit()
        return True
    return False

# Payment CRUD
def create_payment(db: Session, payment: schemas.PaymentCreate):
    db_payment = models.Payment(**payment.dict())
    db.add(db_payment)
    
    # Update student fee status
    if payment.status == "paid":
        db_student = db.query(models.Student).filter(models.Student.id == payment.id).first()
        if db_student:
            db_student.fee_status = "paid"
    
    db.commit()
    db.refresh(db_payment)
    return db_payment

def get_payments(db: Session, skip: int = 0, limit: int = 100, search: str = None, status: str = None):
    query = db.query(models.Payment).join(models.Student)
    
    if search:
        query = query.filter(
            or_(
                models.Student.name.ilike(f"%{search}%"),
                models.Student.id.ilike(f"%{search}%")
            )
        )
    
    if status:
        query = query.filter(models.Payment.status == status)
    
    return query.offset(skip).limit(limit).all()

def get_payment(db: Session, payment_id: int):
    return db.query(models.Payment).filter(models.Payment.payment_id == payment_id).first()

def update_payment(db: Session, payment_id: int, payment: schemas.PaymentUpdate):
    db_payment = db.query(models.Payment).filter(models.Payment.payment_id == payment_id).first()
    if db_payment:
        old_status = db_payment.status
        
        for key, value in payment.dict(exclude_unset=True).items():
            setattr(db_payment, key, value)
        
        # Update student fee status
        new_status = db_payment.status
        if old_status != new_status and new_status == "paid":
            db_student = db.query(models.Student).filter(models.Student.id == db_payment.id).first()
            if db_student:
                db_student.fee_status = "paid"
        
        db.commit()
        db.refresh(db_payment)
    return db_payment

def delete_payment(db: Session, payment_id: int):
    db_payment = db.query(models.Payment).filter(models.Payment.payment_id == payment_id).first()
    if db_payment:
        db.delete(db_payment)
        db.commit()
        return True
    return False

def get_payment_stats(db: Session):
    total_revenue = db.query(func.sum(models.Payment.amount)).filter(models.Payment.status == "paid").scalar() or 0
    collected = db.query(func.sum(models.Payment.amount)).filter(models.Payment.status == "paid").scalar() or 0
    pending = db.query(func.sum(models.Payment.amount)).filter(models.Payment.status == "pending").scalar() or 0
    overdue = db.query(func.sum(models.Payment.amount)).filter(models.Payment.status == "overdue").scalar() or 0
    
    return {
        "total_revenue": total_revenue,
        "collected": collected,
        "pending": pending,
        "overdue": overdue
    }