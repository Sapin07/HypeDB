"""Aplica backend/db/*.sql em ordem numa transação. --reset apaga o schema public antes."""
import sys
from pathlib import Path

import psycopg
from app.core.config import settings

SQL_DIR = Path(__file__).resolve().parents[2] / "db"

with psycopg.connect(settings.conninfo) as conn:
    if "--reset" in sys.argv:
        print(">> Apagando schema public")
        conn.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
    for f in sorted(SQL_DIR.glob("*.sql")):
        print(f">> {f.name}")
        conn.execute(f.read_text(encoding="utf-8"))
print(">> Banco pronto")
