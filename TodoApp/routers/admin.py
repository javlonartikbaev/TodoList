from typing import List

from fastapi import FastAPI, Body, Path, Query, HTTPException, Depends, APIRouter
from pydantic import BaseModel, Field
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status
from TodoApp.database import engine, Base, SessionLocal
from TodoApp.database import db_dependency
from TodoApp.models import Todos
from TodoApp.routers.auth import get_current_user

router = APIRouter(tags=["admin"], prefix="/admin")

user_dependency = Annotated[dict, Depends(get_current_user)]


@router.get("/todos", status_code=status.HTTP_200_OK)
async def get_todos(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not authenticated",
        )
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User doesn't have enough privileges",
        )
    todos = db.query(Todos).all()
    return todos


@router.delete("/todos/delete/{todo_id}", status_code=status.HTTP_200_OK)
async def delete_todo(user: user_dependency, todo_id: int, db: db_dependency):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not authenticated",
        )
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User doesn't have enough privileges",
        )
    deleted = db.query(Todos).filter(Todos.id == todo_id).delete()
    db.commit()
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Something went wrong",
        )
    return {"message": "Todo Deleted", "status": status.HTTP_204_NO_CONTENT}
