import logging
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from .db import TodoDB
from .models import TodoItem, TodoItemIn

logger = logging.getLogger(__name__)

todos_router = APIRouter()
db = TodoDB()
TodoID = Annotated[int, Path(ge=1, le=2**63 - 1)]


@todos_router.get("/{todo_id}")
def get_todo(todo_id: TodoID) -> TodoItem:
    todo_item = db.find_todo(todo_id=todo_id)
    if not todo_item:
        logger.warning("Todo item not found %s", todo_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="TODO not found")
    return todo_item


@todos_router.post("/", status_code=status.HTTP_201_CREATED)
def create_todo(item: TodoItemIn) -> TodoItem:
    logger.info("Creating Todo")
    return db.add_todo(item)


@todos_router.put("/{todo_id}")
def update_todo(todo_id: TodoID, item: TodoItemIn) -> TodoItem:
    logger.info("Updating Todo %s", todo_id)
    todo_item = db.update_todo(todo_id, item)
    if not todo_item:
        logger.warning("Todo not found %s", todo_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="TODO not found")
    return todo_item


@todos_router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: TodoID):
    todo_item_id = db.remove_todo(todo_id)
    if not todo_item_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="TODO not found")
