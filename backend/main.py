from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
import sys
from pathlib import Path

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

# Add parent directory to path for ai module
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import routers
from api import sms, mothers, alerts, explainability, analytics
from database.db import init_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="MOMCARE API",
    description="AI-powered pregnancy risk prediction system with SHAP explainability",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database and explainability on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database and load explainability model on startup"""
    try:
        logger.info("Initializing database...")
        init_db()
        logger.info("✓ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Error initializing database: {str(e)}")
        # Continue anyway - might be first time setup
        pass
    
    # Load explainability model
    try:
        logger.info("Loading risk model for explainability...")
        explainability.load_explainer()
        logger.info("✓ Explainability model loaded successfully")
    except Exception as e:
        logger.warning(f"⚠️  Could not load explainability model: {str(e)}")
        logger.info("   Run 'python train_risk_model.py' to train the model")

# Include routers
app.include_router(sms.router, prefix="/api/sms", tags=["SMS"])
app.include_router(mothers.router, prefix="/api/mothers", tags=["Mothers"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["Alerts"])
app.include_router(explainability.router, tags=["Explainability"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])

@app.get("/")
def read_root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "MOMCARE API",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    """Health check for monitoring"""
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
