import os

HOST = "127.0.0.1"
API_PORT = int(os.getenv("NCO_API_PORT", "8100"))
UI_PORT = int(os.getenv("NCO_UI_PORT", "8502"))
API_BASE_URL = f"http://{HOST}:{API_PORT}"
