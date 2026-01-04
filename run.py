#!/usr/bin/env python3
"""
Production-ready startup script for the Digital Facial Recognition Attendance System
"""
import uvicorn
import os
import sys
from pathlib import Path

if __name__ == "__main__":
    # Get configuration from environment variables or use defaults
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    reload = os.getenv("DEBUG", "False").lower() == "true"
    log_level = os.getenv("LOG_LEVEL", "info").lower()
    
    # Display access information
    print("\n" + "="*60)
    print("🚀 Digital Facial Recognition Attendance System")
    print("="*60)
    print(f"📡 Server running on: http://{host}:{port}")
    print(f"🌐 Access in browser: http://localhost:{port}")
    print(f"📚 API Documentation: http://localhost:{port}/api/docs")
    print(f"❤️  Health Check: http://localhost:{port}/health")
    print("="*60 + "\n")
    
    # Run the application
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level=log_level,
        access_log=True,
        workers=1  # For production with multiple workers, use gunicorn
    )

