# TaskFlow

Plan your work, meet your deadlines and see what is overdue at a glance.

TaskFlow is a Cloud Computing course group project by Isam Zia and Hooria Khan. The app is deliberately small, because the project is mainly about how it is tested, packaged and deployed.

> **Status:** the app is live at <https://taskflow-isam-hooria.azurewebsites.net>. The pipelines are not built yet, so new versions are deployed by hand for now.

## Features

- **Accounts:** register, log in and log out, with passwords stored as hashes.
- **Tasks:** create, edit, delete and complete tasks, each with a title, due date and priority. The list can be filtered by priority. Users see only their own tasks.
- **Dashboard:** counts of open, done and overdue tasks.
- **Health check:** `/health` returns the app's status and running version.

## Built with

Python 3.13, Flask, SQLite and gunicorn. Tests use pytest, and linting uses Ruff.

## Setup

You need Git and Python 3.13 or later. These commands are for macOS and Linux.

```bash
git clone https://github.com/isamzia11/Task-Flow.git
cd Task-Flow
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

Copy the example settings, then replace the placeholders in `.env`:

```bash
cp .env.example .env
```

| Setting | Purpose |
| --- | --- |
| `SECRET_KEY` | Long random value that Flask uses to sign login sessions |
| `DATABASE_PATH` | Where the SQLite database file is stored |

`.env` is ignored by Git. Never commit real values.

Start the app, then open <http://localhost:8000>:

```bash
flask --app app run --port 8000
```

## Run with Docker

You need Docker, but not Python. Build the image, giving it a version:

```bash
docker build --platform linux/amd64 --build-arg APP_VERSION=local -t taskflow:local .
```

`--platform linux/amd64` matches Azure. Without it, a Mac with an Apple chip builds an ARM image, which our Azure plan cannot run.

Start a container, then open <http://localhost:8000>:

```bash
docker run -d --platform linux/amd64 --name taskflow -p 8000:8000 \
  -e SECRET_KEY="$(openssl rand -hex 32)" \
  -v taskflow-data:/app/instance \
  taskflow:local
```

The `taskflow-data` volume keeps the database when the container is removed. A new `SECRET_KEY` logs everyone out.

Check that the expected version is running, and read the logs:

```bash
WAIT=2 bash scripts/verify.sh http://localhost:8000 local
docker logs taskflow
```

Stop and remove the container:

```bash
docker stop taskflow && docker rm taskflow
```

## Checks

Run both before every commit:

```bash
ruff check .
pytest
```

## Deployment

The app runs as a Docker container on Azure App Service, with images stored on Docker Hub. See [Azure setup](docs/azure-setup.md) for the commands and the reasons behind them. See [Monitoring](docs/monitoring.md) for the logs, charts, alert and common errors.

Planned pipelines:

- **Jenkins** will deploy every merge to `main`.
- **GitHub Actions** will test every push and pull request, and deploy every version tag.

## Contributing

Every change goes through an issue, a branch and a pull request reviewed by the other person. Nothing is committed directly to `main`.
