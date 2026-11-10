# HypeDB

> É preciso Python, NodeJs e um PostgreSQL instalado local ou via Docker (não responsabiliso por windows)

## comandos

```bash
python tasks.py 
```

## Setup

```bash
cp .env.example .env
python tasks.py setup
```

Isso cria o ambiente virtual do backend, instala o `backend/requirements.txt` e
roda `npm install` no frontend.

## Banco

- **Docker:** `docker compose up -d --wait` (recomendo docker btw mas da pra rodar local e só ajustar as envs para conectar)

## Comandos

| Comando | O que faz |
|---|---|
| `python tasks.py db` | cria o schema no banco (`backend/db/*.sql`); `db --reset` apaga tudo e recria |
| `python tasks.py dev` | sobe backend e frontend juntos |
| `python tasks.py back` | sobe só a API (http://localhost:8000, docs em `/docs`) |
| `python tasks.py front` | sobe só o frontend (http://localhost:5173) |

> No Windows (comece a usar sistema de verdade), se `python` não for reconhecido, use `py tasks.py ...`.