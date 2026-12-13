import sqlite3
from contextlib import closing
from pathlib import Path

from .models import TodoItem, TodoItemIn


class TodoDB:
    def __init__(self, db_path: str | Path = "todos.sqlite3") -> None:
        self.path = db_path
        with closing(sqlite3.connect(self.path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS todos (
                    todo_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    completed INTEGER NOT NULL
                )
            """)

    def find_todo(self, todo_id: int) -> TodoItem | None:
        with closing(sqlite3.connect(self.path)) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM todos WHERE todo_id = ?", (todo_id,)).fetchone()
        return TodoItem(**dict(row)) if row else None

    def add_todo(self, item: TodoItemIn) -> TodoItem:
        with closing(sqlite3.connect(self.path)) as conn, conn:
            cursor = conn.execute(
                "INSERT INTO todos (name, description, completed) VALUES (?, ?, ?)",
                (item.name, item.description, item.completed),
            )
            todo_id = cursor.lastrowid
            assert todo_id is not None
        return TodoItem(todo_id=todo_id, **item.model_dump())

    def update_todo(self, todo_id: int, item: TodoItemIn) -> TodoItem | None:
        with closing(sqlite3.connect(self.path)) as conn, conn:
            cursor = conn.execute(
                "UPDATE todos SET name = ?, description = ?, completed = ? WHERE todo_id = ?",
                (item.name, item.description, item.completed, todo_id),
            )
            if not cursor.rowcount:
                return None
        return TodoItem(todo_id=todo_id, **item.model_dump())

    def remove_todo(self, todo_id: int) -> int | None:
        with closing(sqlite3.connect(self.path)) as conn, conn:
            cursor = conn.execute("DELETE FROM todos WHERE todo_id = ?", (todo_id,))
            return todo_id if cursor.rowcount else None
