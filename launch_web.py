#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Launch Script for Viral AI Video Automation Web Interface

Quick launcher to start the FastAPI web server.
"""

import sys
import os
from pathlib import Path

# Add src to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

if __name__ == "__main__":
    try:
        import uvicorn
        from src.web.app import app
        
        print("Starting Viral AI Video Automation Web Interface")
        print("Dashboard will be available at: http://localhost:8000")
        print("API documentation: http://localhost:8000/docs")
        print("Note: Make sure to configure your API keys in config/config.yaml")
        print("\n" + "="*60)
        
        # Run the FastAPI server
        uvicorn.run(
            "src.web.app:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
        
    except ImportError as e:
        print("Missing dependencies. Please install them:")
        print("pip install -r requirements.txt")
        print("\nError: {}".format(e))
        sys.exit(1)
        
    except KeyboardInterrupt:
        print("\nShutting down web interface...")
        sys.exit(0)
        
    except Exception as e:
        print(f"Error starting web interface: {e}")
        sys.exit(1)
