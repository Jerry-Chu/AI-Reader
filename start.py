"""快速启动脚本"""
import os, sys, webbrowser, time

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
sys.path.insert(0, BASE)

# Check deps
try:
    from pypdf import PdfReader
    import fastapi
    import chromadb
    import sentence_transformers
    import uvicorn
except ImportError as e:
    print(f"[ERROR] Missing dependency: {e}")
    print("Run: pip install -r requirements.txt")
    sys.exit(1)

print("=" * 50)
print("  AI Reader V1.0")
print("  Starting server...")
print("=" * 50)
print(f"  Open: http://localhost:8000")
print("=" * 50)

# Open browser after a short delay
def open_browser():
    time.sleep(2)
    webbrowser.open("http://localhost:8000")

import threading
threading.Thread(target=open_browser, daemon=True).start()

# Start server
import uvicorn
uvicorn.run("app.main:app", host="127.0.0.1", port=8000, log_level="info")
