#!/usr/bin/env python
"""
Entry point for WhatsApp NPCI Chatbot
Handles startup and initialization
"""
import asyncio
import sys
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.main import app
from app.database import init_db
from seed_db import seed_database
from app.config import settings

logger = logging.getLogger(__name__)


async def main():
    """Main entry point"""
    print(f"WhatsApp NPCI Chatbot - {settings.environment.upper()}")
    print(f"Database: {settings.db_host}:{settings.db_port}/{settings.db_name}")
    print(f"Log Level: {settings.log_level}")
    
    # Initialize database
    try:
        await init_db()
        print("✓ Database initialized")
    except Exception as e:
        print(f"✗ Failed to initialize database: {e}")
        sys.exit(1)
    
    # Seed database if development
    if settings.environment == "development":
        try:
            await seed_database()
            print("✓ Database seeded")
        except Exception as e:
            print(f"⚠ Database seeding skipped: {e}")


if __name__ == "__main__":
    import uvicorn
    
    asyncio.run(main())
    
    # Start server
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.environment == "development",
        log_level=settings.log_level.lower(),
    )
