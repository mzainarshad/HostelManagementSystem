from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import engine, Base
from app.routers import admin, students, rooms, beds, payments

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Hostel Management System API", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change this to your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(admin.router)
app.include_router(students.router)
app.include_router(rooms.router)
app.include_router(beds.router)
app.include_router(payments.router)

@app.get("/")
def root():
    return {"message": "Welcome to Hostel Management System API"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)