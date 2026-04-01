from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import Base, engine
from app.routers import auth_router, users_router, records_router, dashboard_router
from app.models import User, FinancialRecord  # Import models to register them


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Create database tables on startup
    Base.metadata.create_all(bind=engine)
    yield
    # Cleanup on shutdown (if needed)


app = FastAPI(
    title="Finance Data Processing API",
    description="""
    A backend API for finance dashboard system with role-based access control.

    ## Features
    - User authentication with JWT tokens
    - Role-based access control (Viewer, Analyst, Admin)
    - Financial records management (CRUD operations)
    - Dashboard analytics and summaries
    - Filtering and pagination support

    ## Roles
    - **Viewer**: Can view dashboard data and records
    - **Analyst**: Can view records and access detailed insights/analytics
    - **Admin**: Full access - can create, update, delete records and manage users
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred. Please try again later."}
    )


# Include routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(records_router)
app.include_router(dashboard_router)


@app.get("/", tags=["Health"])
async def root():
    """API root endpoint."""
    return {
        "message": "Finance Data Processing API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
