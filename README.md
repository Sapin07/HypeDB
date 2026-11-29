# HypeDB

> É preciso Python 3.11+, Node.js e Docker (ou um PostgreSQL local, se preferir sofrer). Não me responsabilizamos por Windows.

## Setup rápido

```bash
cp .env.example .env
python tasks.py setup            # venv + pip + npm install
docker compose up -d --wait       # sobe o Postgres
python tasks.py db               # cria o schema
python tasks.py seed             # dados fictícios
python tasks.py dev              # back + front juntos
```

Depois é só abrir http://localhost:5173 (front) ou http://localhost:8000/docs (API).

> Caso "python" não esteja funcionando tente `py tasks.py ...` ou até mesmo `python3 tasks.py ...`.

## Setup (detalhado)

```bash
cp .env.example .env
python3 tasks.py setup
```

Isso cria o ambiente virtual do backend, instala o `backend/requirements.txt` e
roda `npm install` no frontend.

## Banco

- **Docker (recomendo, btw):** `docker compose up -d --wait`
- **Postgres local:** Crie o banco e ajuste as variáveis no `.env` para conectar.

## Comandos

| Comando | O que faz |
|---|---|
| `python3 tasks.py setup` | Cria o venv, instala as dependências do back e do front |
| `python3 tasks.py db` | Cria o schema no banco (`backend/db/*.sql`); `db --reset` apaga tudo e recria |
| `python3 tasks.py seed` | Popula o banco com dados fictícios (rode depois do `db --reset`) |
| `python3 tasks.py dev` | Sobe backend e frontend juntos (Ctrl+C encerra os dois) |
| `python3 tasks.py back` | Sobe só a API (http://localhost:8000, docs em `/docs`) |
| `python3 tasks.py front` | Sobe só o frontend (http://localhost:5173) |