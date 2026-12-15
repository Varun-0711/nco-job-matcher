"""Start Streamlit once the local job matcher is ready."""
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

import requests

from local_config import API_BASE_URL, HOST, UI_PORT


def wait_for_backend():
    # The first run after a model change re-encodes the entire catalog.
    deadline = time.monotonic() + 900
    print(f"Waiting for {API_BASE_URL} ...", flush=True)
    while time.monotonic() < deadline:
        try:
            response = requests.get(f"{API_BASE_URL}/health", timeout=2)
            if response.ok and response.json().get("semantic_matcher_loaded"):
                return
        except requests.RequestException:
            pass
        time.sleep(1)
    sys.exit("Backend did not start. Check the NCO Backend window for errors.")


if __name__ == "__main__":
    wait_for_backend()
    url = f"http://{HOST}:{UI_PORT}"
    try:
        health = requests.get(url + "/_stcore/health", timeout=2)
        if health.ok and health.text.strip() == "ok":
            print(f"Streamlit already running at {url}")
            webbrowser.open(url)
            sys.exit(0)
    except requests.RequestException:
        pass
    print(f"Opening {url}", flush=True)
    sys.exit(subprocess.call([
        sys.executable, "-m", "streamlit", "run", str(Path(__file__).with_name("main.py")),
        "--server.port", str(UI_PORT), "--server.address", HOST,
    ]))
