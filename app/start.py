"""
start.py: Launcher for 7amada AI Application
Simple script to start the FastAPI server without needing uvicorn command line
"""

import sys
import os
from pathlib import Path
import subprocess

# Get the directory where this script is located
app_dir = Path(__file__).parent
parent_dir = app_dir.parent

# Change to app directory
os.chdir(app_dir)

def is_venv_active():
    """Check if running from virtual environment"""
    return hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)

def get_venv_python():
    """Get the path to the virtual environment's Python executable"""
    venv_path = parent_dir / ".venv"
    
    if sys.platform == "win32":
        python_exe = venv_path / "Scripts" / "python.exe"
    else:
        python_exe = venv_path / "bin" / "python"
    
    return python_exe if python_exe.exists() else None

def run_with_venv():
    """Run this script again using the virtual environment's Python"""
    venv_python = get_venv_python()
    
    if venv_python:
        print("🔄 Activating virtual environment and restarting...")
        print()
        # Re-run this script with the venv Python
        subprocess.run([str(venv_python), str(Path(__file__))], check=False)
        sys.exit(0)
    else:
        print("❌ Virtual environment not found!")
        print(f"Expected location: {parent_dir / '.venv'}")
        sys.exit(1)

def main():
    """
    Start the 7amada AI application server
    """
    # Check if running from venv, if not, restart with venv
    if not is_venv_active():
        run_with_venv()
        return
    
    # Now we're in the venv, import and run uvicorn
    try:
        import uvicorn
    except ImportError:
        print("❌ uvicorn not installed. Installing dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "fastapi", "uvicorn", "pydantic", "requests"], check=False)
        import uvicorn
    
    print("=" * 70)
    print("🚀 Starting 7amada AI Application...")
    print("=" * 70)
    print()
    print("📍 Application will be available at: http://127.0.0.1:8000/")
    print("📊 API Documentation: http://127.0.0.1:8000/docs")
    print("🔧 Alternative API Docs: http://127.0.0.1:8000/redoc")
    print()
    print("Press CTRL+C to stop the server")
    print("=" * 70)
    print()
    
    try:
        # Start the uvicorn server
        uvicorn.run(
            "main:app",
            host="127.0.0.1",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n" + "=" * 70)
        print("👋 7amada AI has been shut down gracefully")
        print("=" * 70)
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
