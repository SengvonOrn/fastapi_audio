import os
import ssl
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import routes
from app.routes import auth, song_route

load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Music Streaming API",
    description="API for uploading and managing songs",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api")
app.include_router(song_route.router, prefix="/api")

# Root endpoint
@app.get("/")
def read_root():
    return {
        "message": "Welcome to Music Streaming API",
        "version": "1.0.0",
        "docs": "/docs"
    }

# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Music Streaming API"
    }



if __name__ == "__main__":
    import uvicorn
    
    load_dotenv()
    
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", 8000))
    
    uvicorn.run(
        "app.main:app",  # ← Notice app.main instead of just main
        host=host,
        port=port,
        reload=True
    )