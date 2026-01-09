from fastapi import FastAPI
from app.routes.auth import router as auth_router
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
    version="1.0.0"
)

# Include routers
app.include_router(auth_router)

@app.get("/")
def root():
    return {
        "message": "Conflict Monitoring API",
        "docs": "/docs",
        "version": "1.0.0"
    }