#!/usr/bin/env python3
"""
Main entry point for the Book Education Information Agent.
Starts the FastAPI server.
"""
import sys
import os
import logging

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from observability.metrics import setup_logging


def main():
    """Start the API server."""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    import uvicorn
    
    logger.info("=" * 60)
    logger.info("📚 Book Education Information Agent")
    logger.info(f"   Environment: {config.APP_ENV}")
    logger.info(f"   API: http://{config.APP_HOST}:{config.APP_PORT}")
    logger.info(f"   Docs: http://{config.APP_HOST}:{config.APP_PORT}/docs")
    logger.info(f"   CopilotKit: http://{config.APP_HOST}:{config.APP_PORT}/copilotkit")
    logger.info(f"   Frontend: {config.FRONTEND_URL}")
    logger.info("=" * 60)
    
    uvicorn.run(
        "agent.api:app",
        host=config.APP_HOST,
        port=config.APP_PORT,
        reload=config.APP_ENV == "development",
        log_level=config.LOG_LEVEL.lower(),
    )


if __name__ == "__main__":
    main()
