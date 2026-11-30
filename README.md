# HypeDB

> É preciso Python 3.13+, Node.js 22 (LTS) e Docker.

## Setup rápido

```bash
cp .env.example .env
python tasks.py setup            # venv + pip + npm install
docker compose up -d --wait       # sobe o Postgres
python tasks.py db --reset       # cria o schema (do zero)
python tasks.py seed             # dados fictícios
python tasks.py dev              # back + front juntos
```

Depois é só abrir http://localhost:5173 (front) ou http://localhost:8000/docs (API).

> Caso "python" não esteja funcionando tente `py tasks.py ...` ou até mesmo `python3 tasks.py ...`.

> Aviso: Use sempre `db --reset` antes do `seed`. Assim dá pra repetir o processo quantas vezes quiser, sem erro de "já existe".

## Passo a passo (pra quem vai corrigir com carinho)

Escolha o seu sistema. Os dois caminhos fazem exatamente a mesma coisa, só mudam os comandos.

### O que precisa estar instalado

| Ferramenta | Versão | Pra quê |
|---|---|---|
| Python | 3.13 ou mais novo | back-end e o `tasks.py` |
| Node.js | 22 (LTS) | front-end |
| Docker (com Compose) | qualquer recente | Postgres 16 |

Pra conferir, rode `git --version`, `python3 --version` (no Windows, `py --version`), `node --version` e `docker compose version`.

## A seguir, um guia para instalação, separador por SO escolhido:

### Linux (Ubuntu, ou no WSL, é tudo igual)

**1. Instale o que faltar**

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip
# Node 22: https://nodejs.org (ou nvm: nvm install 22)
# Docker: https://docs.docker.com/engine/install/
```

> O `python3-venv` é obrigatório no Ubuntu/Debian. Sem ele, o `setup` falha ao criar o ambiente virtual.

**2. Clone e entre na pasta**

```bash
git clone https://github.com/Sapin07/HypeDB.git
cd HypeDB
```

**3. Configure e instale as dependências**

```bash
cp .env.example .env
python3 tasks.py setup
```

**4. Suba o banco e popule**

```bash
docker compose up -d --wait
python3 tasks.py db --reset
python3 tasks.py seed
```

**5. Rode a aplicação**

```bash
python3 tasks.py dev
```

### Windows (Comece a usar sistema de verdade)

**1. Instale o que faltar** (se já tiver, pule)

```powershell
winget install Git.Git
winget install Python.Python.3.13
winget install OpenJS.NodeJS.LTS
winget install Docker.DockerDesktop
```

Feche e abra o PowerShell depois de instalar. **Abra o Docker Desktop e espere ele ficar "Running"** antes de continuar; sem isso o banco não sobe.

**2. Clone e entre na pasta**

```powershell
git clone https://github.com/Sapin07/HypeDB.git
cd HypeDB
```

**3. Configure e instale as dependências**

```powershell
Copy-Item .env.example .env
python tasks.py setup
```

**4. Suba o banco e popule**

```powershell
docker compose up -d --wait
python tasks.py db --reset
python tasks.py seed
```

**5. Rode a aplicação**

```powershell
python tasks.py dev
```

> Se `python` não for reconhecido, tente `py tasks.py ...`.

## Setup (detalhado)

```bash
cp .env.example .env
python tasks.py setup
```

Isso cria o ambiente virtual do backend, instala o `backend/requirements.txt` e
roda `npm install` no frontend.

## Banco

- **Docker (recomendo, btw):** `docker compose up -d --wait`
- **Postgres local:** Crie o banco e ajuste as variáveis no `.env` para conectar.

## Comandos

| Comando | O que faz |
|---|---|
| `python tasks.py setup` | Cria o venv, instala as dependências do back e do front |
| `python tasks.py db` | Cria o schema no banco (`backend/db/*.sql`); `db --reset` apaga tudo e recria |
| `python tasks.py seed` | Popula o banco com dados fictícios (rode depois do `db --reset`) |
| `python tasks.py dev` | Sobe backend e frontend juntos (Ctrl+C encerra os dois) |
| `python tasks.py back` | Sobe só a API (http://localhost:8000, docs em `/docs`) |
| `python tasks.py front` | Sobe só o frontend (http://localhost:5173) |
