"""Launch both the Flask backend API (port 5000) and Vite frontend (port 5173) together."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import time

ROOT_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = ROOT_DIR / "frontend"


def main() -> int:
    npm_cmd = "npm.cmd" if os.name == "nt" else "npm"

    print("Starting Flask backend API on http://127.0.0.1:5000 ...", flush=True)
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "backend.app"],
        cwd=str(ROOT_DIR),
    )

    print("Starting Vite React frontend on http://localhost:5173 ...", flush=True)
    frontend_proc = subprocess.Popen(
        [npm_cmd, "run", "dev"],
        cwd=str(FRONTEND_DIR),
    )

    print("\nApplication running! Open http://localhost:5173 in your browser.")
    print("Press Ctrl+C to stop both servers.\n", flush=True)

    try:
        while True:
            if backend_proc.poll() is not None:
                print("Backend process exited.", file=sys.stderr)
                return backend_proc.returncode or 1
            if frontend_proc.poll() is not None:
                print("Frontend process exited.", file=sys.stderr)
                return frontend_proc.returncode or 1
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping servers...")
    finally:
        for proc in (frontend_proc, backend_proc):
            if proc.poll() is None:
                proc.terminate()
        for proc in (frontend_proc, backend_proc):
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
