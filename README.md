# HypeDB

> É preciso postgresql python e NodeJs instalado local

## comandos

```bash
python tasks.py 
```

## Setup

```bash
python tasks.py setup
```

Isso cria o ambiente virtual do backend, instala o `backend/requirements.txt` e
roda `npm install` no frontend.

## Comandos

| Comando | O que faz |
|---|---|
| `python tasks.py dev` | sobe backend e frontend juntos |
| `python tasks.py back` | sobe só a API (http://localhost:8000, docs em `/docs`) |
| `python tasks.py front` | sobe só o frontend (http://localhost:5173) |
| `python tasks.py build` | build de produção do frontend |

> No Windows, se `python` não for reconhecido, use `py tasks.py ...`.