import os
import requests

BACKEND_HOST = os.getenv("BACKEND_HOST", "localhost")
BACKEND_PORT = os.getenv("BACKEND_PORT", "8000")
BASE_URL = f"http://{BACKEND_HOST}:{BACKEND_PORT}"

def upload_pdf(file):
    files = {"file": (file.name, file, "application/pdf")}
    res = requests.post(f"{BASE_URL}/upload", files=files, timeout=180)
    res.raise_for_status()
    return res.json()

def query_support(question: str, k: int = 5):
    payload = {"query": question, "k": k}
    res = requests.post(f"{BASE_URL}/query", json=payload, timeout=180)
    res.raise_for_status()
    return res.json()
