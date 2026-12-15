"""Registra il PID effettivo anche con il launcher .venv di Windows."""
import os
import sys
from pathlib import Path
import uvicorn

if __name__ == "__main__":
    pid = Path(__file__).resolve().parents[2] / ".run" / "backend.pid"
    pid.write_text(str(os.getpid()), encoding="ascii")
    uvicorn.run("app.main:app", host="127.0.0.1", port=int(sys.argv[1]) if len(sys.argv)>1 else 8000, access_log=False)
