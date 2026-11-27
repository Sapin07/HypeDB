import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).parent
BACK = ROOT / "backend"
FRONT = ROOT / "frontend"
VENV = BACK / ".venv"

IS_WIN = os.name == "nt"
PY = VENV / ("Scripts/python.exe" if IS_WIN else "bin/python")
NPM = "npm.cmd" if IS_WIN else "npm"


def run(cmd, cwd=ROOT):
    subprocess.run(cmd, cwd=cwd, check=True)


def setup():
    """Instala dependências do back (venv + pip) e do front (npm)"""
    if not PY.exists():
        print(">> Criando venv em backend/.venv")
        venv.create(VENV, with_pip=True)
    print(">> Instalando dependências do backend")
    run([str(PY), "-m", "pip", "install", "-r", "requirements.txt"], cwd=BACK)
    print(">> Instalando dependências do frontend")
    run([NPM, "install"], cwd=FRONT)


def back():
    """Sobe a API (FastAPI)."""
    run([str(PY), "-m", "app.main"], cwd=BACK)


def front():
    """Sobe o frontend (npm run dev)."""
    run([NPM, "run", "dev"], cwd=FRONT)


def db():
    """Cria o schema (backend/db/*.sql). Use `db --reset` para apagar e recriar"""
    run([str(PY), "-m", "app.scripts.init_db", *sys.argv[2:]], cwd=BACK)


def seed():
    """Popula o banco com dados fictícios (rode depois de `db --reset`)."""
    run([str(PY), "-m", "app.scripts.seed"], cwd=BACK)


def dev():
    """Sobe back e front juntos. Ctrl+C encerra os dois."""
    procs = [
        subprocess.Popen([str(PY), "-m", "app.main"], cwd=BACK),
        subprocess.Popen([NPM, "run", "dev"], cwd=FRONT),
    ]
    try:
        for p in procs:
            p.wait()
    except KeyboardInterrupt:
        pass
    finally:
        for p in procs:
            if p.poll() is None:
                p.terminate()


TASKS = {"setup": setup, "db": db, "seed": seed, "dev": dev, "back": back, "front": front}

if __name__ == "__main__":
    nome = sys.argv[1] if len(sys.argv) > 1 else None
    if nome not in TASKS:
        sys.exit("Uso: python tasks.py [" + " | ".join(TASKS) + "]")
    TASKS[nome]()