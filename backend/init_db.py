"""
Database initialization script
Run this to create all tables
"""

import logging
from database.db import init_db

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    try:
        logger.info("Initializing database...")
        init_db()
        logger.info("✓ Database initialized successfully!")
        logger.info("All tables created:")
        logger.info("  - mothers")
        logger.info("  - symptoms")
        logger.info("  - alerts")
        logger.info("  - visits")
    except Exception as e:
        logger.error(f"❌ Error initializing database: {str(e)}")
        exit(1)
