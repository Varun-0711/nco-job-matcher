#!/usr/bin/env python3
"""
Script to run the FastAPI backend server
"""
import uvicorn
import requests
from local_config import HOST, API_PORT, API_BASE_URL
import sys

if __name__ == "__main__":
    try:
        if requests.get(API_BASE_URL + "/", timeout=2).json().get("message") == "NCO Job Matching API":
            print(f"Backend already running at {API_BASE_URL}")
            sys.exit(0)
    except (requests.RequestException, AttributeError):
        pass

    print("Starting NCO Job Matching FastAPI Backend...")
    print(f"Server will run on: {API_BASE_URL}")
    print(f"API Documentation: {API_BASE_URL}/docs")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)

    try:
        uvicorn.run(
            "backend:app",
            host=HOST,
            port=API_PORT,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\nShutting down backend server...")
    except Exception as e:
        print(f"Error starting backend: {e}")
        sys.exit(1)
