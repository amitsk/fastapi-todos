import multiprocessing
from concurrent.futures import ProcessPoolExecutor

from fastapi_todos.todos.db import TodoDB
from fastapi_todos.todos.models import TodoItemIn


def _write_and_read(path, index):
    db = TodoDB(path)
    item = db.add_todo(TodoItemIn(name=f"todo-{index}"))
    assert db.find_todo(item.todo_id) == item
    return item.todo_id


def test_every_concurrent_write_is_retained(tmp_path):
    path = tmp_path / "todos.sqlite3"
    with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context("spawn")) as pool:
        ids = list(pool.map(_write_and_read, [path] * 40, range(40)))
    assert len(set(ids)) == 40
    db = TodoDB(path)
    for index, todo_id in enumerate(ids):
        assert db.find_todo(todo_id).name == f"todo-{index}"
