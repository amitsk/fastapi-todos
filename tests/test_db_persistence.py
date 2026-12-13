from fastapi_todos.todos.db import TodoDB
from fastapi_todos.todos.models import TodoItemIn


def test_changes_survive_reopening(tmp_path):
    path = tmp_path / "todos.sqlite3"
    created = TodoDB(path).add_todo(TodoItemIn(name="before"))
    assert TodoDB(path).find_todo(created.todo_id) == created
    updated = TodoDB(path).update_todo(created.todo_id, TodoItemIn(name="after", completed=True))
    assert updated is not None
    assert TodoDB(path).find_todo(created.todo_id) == updated
    TodoDB(path).remove_todo(created.todo_id)
    assert TodoDB(path).find_todo(created.todo_id) is None
    assert TodoDB(path).add_todo(TodoItemIn(name="new")).todo_id > created.todo_id
