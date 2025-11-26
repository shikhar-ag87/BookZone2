"""
FastAPI main application for BookZone Library Management System.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="A comprehensive library management system with FastAPI and Supabase",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from routers import auth, users, books, copies, loans, reservations, fines, analytics

# Register routers with API prefix
app.include_router(auth.router, prefix=f"{settings.api_v1_prefix}/auth", tags=["Authentication"])
app.include_router(users.router, prefix=f"{settings.api_v1_prefix}/users", tags=["Users"])
app.include_router(books.router, prefix=f"{settings.api_v1_prefix}/books", tags=["Books"])
app.include_router(copies.router, prefix=f"{settings.api_v1_prefix}/copies", tags=["Copies"])
app.include_router(loans.router, prefix=f"{settings.api_v1_prefix}/loans", tags=["Loans"])
app.include_router(reservations.router, prefix=f"{settings.api_v1_prefix}/reservations", tags=["Reservations"])
app.include_router(fines.router, prefix=f"{settings.api_v1_prefix}/fines", tags=["Fines"])
app.include_router(analytics.router, prefix=f"{settings.api_v1_prefix}/analytics", tags=["Analytics"])


@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "BookZone Library Management System API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": settings.app_env
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
