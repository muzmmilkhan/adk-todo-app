import os
import sqlite3
from pathlib import Path
from typing import Optional
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="Todo App")
BASE_DIR = Path(__file__).resolve().parent


@app.get("/", response_class=FileResponse)
def index():
    return FileResponse(BASE_DIR / "static" / "index.html", media_type="text/html")


def get_db():
    """Get a database connection using DB_PATH env var, defaulting to todos.db."""
    db_path = BASE_DIR / os.environ.get("DB_PATH", "todos.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            completed BOOLEAN NOT NULL DEFAULT 0
        )
    """)
    conn.commit()
    return conn


class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


@app.get("/todos")
def list_todos():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM todos")
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "id": row["id"],
            "title": row["title"],
            "description": row["description"],
            "completed": bool(row["completed"]),
        }
        for row in rows
    ]


@app.get("/todos/{todo_id}")
def get_todo(todo_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, description, completed FROM todos WHERE id = ?",
        (todo_id,),
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            "id": row["id"],
            "title": row["title"],
            "description": row["description"],
            "completed": bool(row["completed"]),
        }
    raise HTTPException(status_code=404, detail="Todo not found")


@app.post("/todos", status_code=201)
def create_todo(todo: TodoCreate):
    new_id = str(uuid4())
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO todos (id, title, description, completed) VALUES (?, ?, ?, ?)",
        (new_id, todo.title, todo.description, 0),
    )
    conn.commit()
    conn.close()
    return {
        "id": new_id,
        "title": todo.title,
        "description": todo.description,
        "completed": False,
    }


@app.put("/todos/{todo_id}")
def update_todo(todo_id: str, todo_update: TodoUpdate):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, description, completed FROM todos WHERE id = ?",
        (todo_id,),
    )
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    title = todo_update.title if todo_update.title is not None else row["title"]
    description = (
        todo_update.description
        if todo_update.description is not None
        else row["description"]
    )
    completed = (
        todo_update.completed
        if todo_update.completed is not None
        else bool(row["completed"])
    )

    cursor.execute(
        "UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?",
        (title, description, int(completed), todo_id),
    )
    conn.commit()
    conn.close()
    return {
        "id": todo_id,
        "title": title,
        "description": description,
        "completed": completed,
    }


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    return {"message": "Todo deleted successfully"}


@app.patch("/todos/{id}/toggle")
def toggle_todo(id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, description, completed FROM todos WHERE id = ?",
        (id,),
    )
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    new_completed = not bool(row["completed"])
    cursor.execute(
        "UPDATE todos SET completed = ? WHERE id = ?",
        (int(new_completed), id),
    )
    conn.commit()
    conn.close()
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": new_completed,
    }

