# TaskFlow

A simple way to keep track of your tasks.
Plan your work, meet your deadlines and see what is overdue at a glance.

TaskFlow is a Cloud Computing course group project by Isam Zia and Hooria Khan. The app is deliberately small, because the project is mainly about how it is tested, packaged and deployed.

> **Status:** project setup. The app and its pipelines are not built yet, so everything under "Planned features" and "Planned deployment" is still to come.

## Planned features

- **Accounts:** register, log in and log out, with passwords stored as hashes.
- **Tasks:** create, edit, delete and complete tasks, each with a title, due date and priority. Users see only their own tasks.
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

Instructions for running the app will be added once it is built.

## Checks

Run both before every commit:

```bash
ruff check .
pytest
```

Until the first tests are added, pytest reports "no tests ran" and exits with code 5.

## Planned deployment

The app will run as a Docker container on Azure App Service, with images stored on Docker Hub.

- **Jenkins** will deploy every merge to `main`.
- **GitHub Actions** will test every push and pull request, and deploy every version tag.

## Contributing

Every change goes through an issue, a branch and a pull request reviewed by the other person. Nothing is committed directly to `main`.
