#!/usr/bin/env python3
"""
Script to run the Streamlit frontend
"""
import streamlit as st
import subprocess
import sys
import os

if __name__ == "__main__":
    print("Starting NCO Job Matching Streamlit Frontend...")
    print("Frontend will run on: http://localhost:8501")
    print("Make sure the FastAPI backend is running on port 8000")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)

    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "main.py",
            "--server.port", "8501",
            "--server.address", "127.0.0.1"
        ])
    except KeyboardInterrupt:
        print("\nShutting down frontend server...")
    except Exception as e:
        print(f"Error starting frontend: {e}")
        sys.exit(1)
