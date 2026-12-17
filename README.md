# FastAPI Todo App

A SQLite-backed todo API with a responsive browser UI built with plain HTML, CSS, and JavaScript.

## Features

- Create, list, view, update, and delete todos. Each todo has a server-generated ID, a title, an optional description, and a `completed` flag that defaults to `false`.
- Toggle completion with one request. The UI shows completed todos with a strikethrough and includes status filters and a progress bar.
- Persist todos across restarts using Python's built-in `sqlite3` module.

## Setup

From the project directory, using Python 3.10 or later:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` instead.

## Run the app

```sh
python -m uvicorn app:app --port 8001
```

Open [the todo app](http://127.0.0.1:8001/) or [the interactive API docs](http://127.0.0.1:8001/docs). The database defaults to `todos.db` next to `app.py` and is created on first API use. Set `DB_PATH` to use a different database file; relative paths are resolved from the directory containing `app.py`.

## API endpoints

| Method | Path | Behavior |
| --- | --- | --- |
| `GET` | `/` | Serve the browser UI. |
| `GET` | `/todos` | List all todos. |
| `POST` | `/todos` | Create a todo from a JSON `title` and optional `description`; returns `201`. |
| `GET` | `/todos/{id}` | Return one todo. |
| `PUT` | `/todos/{id}` | Update `title`, `description`, or `completed` and return the updated todo. Omitted fields are unchanged. |
| `PATCH` | `/todos/{id}/toggle` | Flip `completed` and return the updated todo. No request body is needed. |
| `DELETE` | `/todos/{id}` | Delete one todo and return a confirmation. |

Todo endpoints that take an ID return `404` if the todo does not exist.

## Run the tests

```sh
python -m pytest -q
```

The tests use FastAPI's `TestClient`; no running server is needed. Each test gets a fresh temporary SQLite database and does not touch `todos.db`.
