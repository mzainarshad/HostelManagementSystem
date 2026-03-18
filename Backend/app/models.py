from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, ForeignKey, Text, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.config import Base

class Admin(Base):
    __tablename__ = "admins"
    
    admin_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    password = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

class Room(Base):
    __tablename__ = "rooms"
    
    room_number = Column(String(20), primary_key=True, index=True)
    floor_number = Column(Integer, nullable=False)
    capacity = Column(Integer, nullable=False)
    price = Column(Integer, nullable=False)
    has_wifi = Column(Boolean, default=False)
    has_ac = Column(Boolean, default=False)
    has_cooler = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    
    beds = relationship("Bed", back_populates="room", cascade="all, delete-orphan")
    students = relationship("Student", back_populates="room")

class Bed(Base):
    __tablename__ = "beds"
    
    bed_id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(20), ForeignKey("rooms.room_number", ondelete="CASCADE"), nullable=False)
    bed_number = Column(String(10), nullable=False)
    is_occupied = Column(Boolean, default=False)
    
    room = relationship("Room", back_populates="beds")
    students = relationship("Student", back_populates="bed")

class Student(Base):
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint("status IN ('active', 'inactive')", name="check_status"),
        CheckConstraint("fee_status IN ('paid', 'pending')", name="check_fee_status"),
    )
    
    id = Column(String(15), primary_key=True, index=True)
    profile_pic = Column(Text)
    name = Column(String(150), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    room_number = Column(String(20), ForeignKey("rooms.room_number"))
    bed_id = Column(Integer, ForeignKey("beds.bed_id"))
    status = Column(String(20), default="active")
    fee_status = Column(String(20), default="pending")
    created_at = Column(DateTime, server_default=func.now())
    
    room = relationship("Room", back_populates="students")
    bed = relationship("Bed", back_populates="students")
    payments = relationship("Payment", back_populates="student", cascade="all, delete-orphan")

class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint("status IN ('paid', 'pending', 'overdue')", name="check_payment_status"),
    )
    
    payment_id = Column(Integer, primary_key=True, index=True)
    id = Column(String(15), ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    amount = Column(Integer, nullable=False)
    submit_date = Column(Date)
    due_date = Column(Date)
    status = Column(String(20))
    receipt = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    
    student = relationship("Student", back_populates="payments")