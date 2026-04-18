from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import blogs
from app.database import engine, Base
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Charliblog Microservice",
    description="A modular blog microservice with JWT authentication",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(blogs.router)

@app.get("/")
def read_root():
    return {"status": "healthy", "service": "blog-service"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8001))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
