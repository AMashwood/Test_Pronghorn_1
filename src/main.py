from fastapi import FastAPI, Depends
from routers import profiles
from utils.logger import logger
from services import auth

app = FastAPI(
    title="Data Profile Generator API",
    description="API for ingesting CSVs and generating data profiles.",
    version="1.0.0"
)

# Include routers
app.include_router(profiles.router)
app.include_router(profiles.profiles_router)

@app.get("/health", tags=["Health"])
async def health_check():
    logger.info("Health check requested.")
    return {"status": "healthy", "message": "Data Profile Generator is running!"}

@app.on_event("startup")
async def startup_event():
    logger.info("Application startup complete.")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutdown complete.")

