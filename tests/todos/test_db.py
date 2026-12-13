from fastapi_todos.todos.db import TodoDB
from fastapi_todos.todos.models import TodoItem, TodoItemIn


def test_db_operations(tmp_path):
    db_file = tmp_path / "test_db.sqlite3"
    todo_db = TodoDB(db_path=str(db_file))

    todo_item = TodoItemIn(name="test", description="Todo Item Test", completed=False)

    new_todo = todo_db.add_todo(todo_item)
    assert new_todo == TodoItem(
        todo_id=1, name="test", description="Todo Item Test", completed=False
    )
    stored_todo = todo_db.find_todo(1)
    assert stored_todo == TodoItem(
        todo_id=1, name="test", description="Todo Item Test", completed=False
    )
    assert todo_db.find_todo(10000) is None

    stored_todo = todo_db.update_todo(
        stored_todo.todo_id,
        TodoItemIn(
            name=stored_todo.name,
            description=stored_todo.description,
            completed=True,
        ),
    )

    stored_todo = todo_db.find_todo(1)

    assert stored_todo == TodoItem(
        todo_id=1, name="test", description="Todo Item Test", completed=True
    )

    deleted_item_id = todo_db.remove_todo(stored_todo.todo_id)
    assert deleted_item_id == stored_todo.todo_id
    assert todo_db.find_todo(1) is None
