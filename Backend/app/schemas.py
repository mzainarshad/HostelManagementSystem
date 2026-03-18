from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date

# Admin Schemas
class AdminCreate(BaseModel):
    username: str
    password: str

class AdminLogin(BaseModel):
    username: str
    password: str

class AdminResponse(BaseModel):
    admin_id: int
    username: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Room Schemas
class RoomCreate(BaseModel):
    room_number: str
    floor_number: int
    capacity: int
    price: int
    has_wifi: bool = False
    has_ac: bool = False
    has_cooler: bool = False

class RoomUpdate(BaseModel):
    floor_number: Optional[int] = None
    capacity: Optional[int] = None
    price: Optional[int] = None
    has_wifi: Optional[bool] = None
    has_ac: Optional[bool] = None
    has_cooler: Optional[bool] = None

class RoomResponse(BaseModel):
    room_number: str
    floor_number: int
    capacity: int
    price: int
    has_wifi: bool
    has_ac: bool
    has_cooler: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Bed Schemas
class BedCreate(BaseModel):
    room_number: str
    bed_number: str

class BedUpdate(BaseModel):
    bed_number: Optional[str] = None
    is_occupied: Optional[bool] = None

class BedResponse(BaseModel):
    bed_id: int
    room_number: str
    bed_number: str
    is_occupied: bool
    
    class Config:
        from_attributes = True

# Student Schemas
class StudentCreate(BaseModel):
    id: str
    name: str
    phone: str
    profile_pic: Optional[str] = None
    room_number: Optional[str] = None
    bed_id: Optional[int] = None
    status: str = "active"
    fee_status: str = "pending"

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    profile_pic: Optional[str] = None
    room_number: Optional[str] = None
    bed_id: Optional[int] = None
    status: Optional[str] = None
    fee_status: Optional[str] = None

class StudentResponse(BaseModel):
    id: str
    profile_pic: Optional[str]
    name: str
    phone: str
    room_number: Optional[str]
    bed_id: Optional[int]
    status: str
    fee_status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Payment Schemas
class PaymentCreate(BaseModel):
    id: str  # This is the student's ID (CNIC)
    amount: int
    submit_date: Optional[date] = None
    due_date: Optional[date] = None
    status: str
    receipt: Optional[str] = None

class PaymentUpdate(BaseModel):
    amount: Optional[int] = None
    submit_date: Optional[date] = None
    due_date: Optional[date] = None
    status: Optional[str] = None
    receipt: Optional[str] = None

class PaymentResponse(BaseModel):
    payment_id: int
    id: str  # This is the student's ID (CNIC)
    amount: int
    submit_date: Optional[date]
    due_date: Optional[date]
    status: str
    receipt: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Dashboard Schemas
class DashboardStats(BaseModel):
    total_students: int
    available_rooms: int
    pending_payments: int
    available_beds: int