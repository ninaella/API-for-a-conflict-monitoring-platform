from fastapi import FastAPI
from app.routes.auth import router as auth_router
from app.routes.conflict import router as conflict_router
from app.core.database import engine
from app.models import user, conflict_data, feedback

# Create database tables
user.Base.metadata.create_all(bind=engine)
conflict_data.Base.metadata.create_all(bind=engine)
feedback.Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="Conflict Monitoring API",
    description="API for monitoring conflict data with JWT authentication",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Include routers
app.include_router(auth_router)
app.include_router(conflict_router)

@app.get("/")
def root():
    return {
        "message": "Conflict Monitoring API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "authentication": "/auth",
            "conflict_data": "/conflictdata"
        }
    }