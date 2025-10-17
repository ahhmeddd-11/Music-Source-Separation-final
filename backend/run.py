#!/usr/bin/env python3
"""
Simple script to run the FastAPI server with proper configuration
"""

import uvicorn
from main import app

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="localhost",
        port=8000,
        reload=True,  # Enable auto-reload for development
        log_level="info"
    )
