import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path


ROOT = Path(__file__).resolve().parent
WEB_UI = ROOT / "web_ui"
API_URL = "http://127.0.0.1:8000/api/health"
UI_URL = "http://127.0.0.1:5173"


def wait_for_url(url, process, timeout=90):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("A UI service stopped before becoming ready.")
        try:
            with urllib.request.urlopen(url, timeout=1):
                return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.5)
    raise RuntimeError(f"Timed out while waiting for {url}.")


def run_terminal():
    python = ROOT / ".venv" / "Scripts" / "python.exe"
    if not python.exists():
        python = Path(sys.executable)
    subprocess.run([str(python), str(ROOT / "ai_assistance.py")], cwd=ROOT)


def run_browser():
    if not shutil.which("npm"):
        raise RuntimeError("Node.js and npm are required for the React UI.")

    if not (WEB_UI / "node_modules").exists():
        print("Installing React UI dependencies...")
        subprocess.run("npm install", cwd=WEB_UI, check=True, shell=True)

    python = ROOT / ".venv" / "Scripts" / "python.exe"
    if not python.exists():
        python = Path(sys.executable)

    processes = []
    try:
        api = subprocess.Popen(
            [
                str(python), "-m", "uvicorn", "web_api:app",
                "--host", "127.0.0.1", "--port", "8000",
            ],
            cwd=ROOT,
        )
        processes.append(api)
        wait_for_url(API_URL, api)

        ui = subprocess.Popen(
            [
                "cmd.exe", "/c", "npm", "run", "dev", "--",
                "--host", "127.0.0.1", "--strictPort",
            ],
            cwd=WEB_UI,
        )
        processes.append(ui)
        wait_for_url(UI_URL, ui)

        webbrowser.open(UI_URL)
        print(f"Browser UI is running at {UI_URL}. Press Ctrl+C to stop.")
        while all(process.poll() is None for process in processes):
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping browser UI...")
    finally:
        for process in reversed(processes):
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()


def main():
    print("Choose how to run the assistant:")
    print("1. Terminal")
    print("2. Browser UI (React)")
    choice = input("Enter 1 or 2: ").strip()

    if choice == "1":
        run_terminal()
    elif choice == "2":
        run_browser()
    else:
        print("Invalid choice. Run start.py again and select 1 or 2.")
        raise SystemExit(2)


if __name__ == "__main__":
    main()
