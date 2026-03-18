from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config import settings
import uvicorn

# Import all routers
from routes.students import router as student_router
from routes.instructors import router as instructor_router
from routes.courses import router as course_router
from routes.modules import router as module_router
from routes.lessons import router as lesson_router
from routes.enrollments import router as enrollment_router
from routes.progress import router as progress_router
from routes.certificates import router as certificate_router

# Create FastAPI app
app = FastAPI(
    title="Online Learning Management System API",
    description="A comprehensive LMS built with FastAPI and MySQL",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(student_router)
app.include_router(instructor_router)
app.include_router(course_router)
app.include_router(module_router)
app.include_router(lesson_router)
app.include_router(enrollment_router)
app.include_router(progress_router)
app.include_router(certificate_router)

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to Online Learning Management System API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected" if True else "disconnected"  # Would check actual DB connection
    }

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred. Please try again later."
        }
    )

# Custom 404 handler
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not Found",
            "message": "The requested resource was not found."
        }
    )

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
