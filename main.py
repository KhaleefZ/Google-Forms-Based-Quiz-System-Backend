from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn

from app.core.config import settings
from app.core.database import connect_to_mongo, close_mongo_connection
from app.api.quizzes import router as quiz_router
from app.api.auth import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()


# Create FastAPI app
app = FastAPI(
    title="Google Forms Quiz System API",
    description="""
    A FastAPI backend for creating and managing quizzes using Google Forms.
    
    ## Features
    
    * **Quiz Creation**: Parse structured text into multiple choice questions
    * **Google Forms Integration**: Automatically create Google Forms from quizzes
    * **Email Notifications**: Send quiz links via email when approved
    * **Status Management**: Manage quiz lifecycle (draft → approved)
    * **MongoDB Storage**: Persistent storage with MongoDB
    
    ## Workflow
    
    1. **Create Quiz**: POST structured quiz text to `/quizzes/`
    2. **Review & Edit**: Use GET and PUT endpoints to review and modify drafts
    3. **Approve Quiz**: POST to `/quizzes/{id}/approve` to create form and send emails
    4. **Manage**: List, view, and delete quizzes as needed
    
    ## Quiz Text Formats
    
    The system supports multiple quiz text formats. Use `/quizzes/formats/samples` to see examples.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"}
    )


# Include routers
app.include_router(quiz_router)
app.include_router(auth_router)


# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Google Forms Quiz System API",
        "version": "1.0.0"
    }


# Socket.io support status endpoint
@app.get("/api/socket-status", tags=["websocket"])
async def socket_status():
    """WebSocket/Socket.io support status"""
    return {
        "socketSupported": False,  # Currently no Socket.io implementation
        "message": "Socket.io not implemented. Using HTTP-only mode.",
        "fallbackMode": True
    }


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Google Forms Quiz System API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json",
        "health": "/health"
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )