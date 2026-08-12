#!/usr/bin/env python3
"""
Script to run the FastAPI backend server
"""
import uvicorn
import os
import sys

if __name__ == "__main__":
    print("Starting NCO Job Matching FastAPI Backend...")
    print("Server will run on: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)

    try:
        uvicorn.run(
            "backend:app",
            host="127.0.0.1",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\nShutting down backend server...")
    except Exception as e:
        print(f"Error starting backend: {e}")
        sys.exit(1)
