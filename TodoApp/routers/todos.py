from typing import List

from fastapi import (
    FastAPI,
    Body,
    Path,
    Query,
    HTTPException,
    Depends,
    APIRouter,
    Request,
)
from pydantic import BaseModel, Field
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status
from TodoApp.database import engine, Base, SessionLocal
from TodoApp.database import db_dependency
from TodoApp.models import Todos
from TodoApp.routers.auth import get_current_user
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse

router = APIRouter(tags=["todos"], prefix="/todos")

user_dependency = Annotated[dict, Depends(get_current_user)]

templates = Jinja2Templates(directory="TodoApp/templates")


def redirect_to_login():
    redirect_response = RedirectResponse(
        url="/auth/login_page", status_code=status.HTTP_302_FOUND
    )
    redirect_response.delete_cookie(key="access_token")
    return redirect_response


## pages
@router.get("/todo-page")
async def todo_page(request: Request, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        print(user)
        if user is None:
            return redirect_to_login()
        todos = db.query(Todos).filter(Todos.owner_id == user.get("user_id")).all()
        print(todos)
        return templates.TemplateResponse(
            "todo.html", {"request": request, "todos": todos, "user": user}
        )
    except:
        return redirect_to_login()


@router.get("/add-todo-page")
async def render_todo_page(request: Request, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        if user is None:
            return redirect_to_login()

        return templates.TemplateResponse(
            "add-todo.html", {"request": request, "user": user}
        )
    except:
        return redirect_to_login()


@router.get("/edit-todo-page/{todo_id}")
async def edit_todo_page(request: Request, db: db_dependency, todo_id: int):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        todo = db.query(Todos).filter(Todos.id == todo_id).first()

        if user is None:
            return redirect_to_login()
        return templates.TemplateResponse(
            "edit-todo.html", {"request": request, "user": user, "todo": todo}
        )
    except:
        return redirect_to_login()


### EndPoints
class TodoRequest(BaseModel):
    title: str = Field(min_length=1, max_length=50)
    description: str = Field(min_length=1, max_length=500)
    priority: int = Field(gt=0, lt=6)
    completed: bool = Field(default=False)


@router.get("/", status_code=status.HTTP_200_OK)
async def get_todos(current_user: user_dependency, db: db_dependency):
    if current_user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return db.query(Todos).filter(Todos.owner_id == current_user.get("user_id")).all()


@router.get("/{todo_id}", status_code=status.HTTP_200_OK)
async def get_todo(
    current_user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)
):
    if current_user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    data = (
        db.query(Todos)
        .filter(Todos.id == todo_id)
        .filter(Todos.owner_id == current_user.get("user_id"))
        .first()
    )
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found",
        )
    return data


@router.post("/create", status_code=status.HTTP_201_CREATED)
async def create_todo(
    current_user: user_dependency, db: db_dependency, todo_request: TodoRequest
):

    if current_user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    todo_model = Todos(
        **todo_request.model_dump(), owner_id=current_user.get("user_id")
    )
    db.add(todo_model)
    db.commit()
    return {"message": "Todo Created", "status": status.HTTP_201_CREATED}


@router.put("/update/{todo_id}", status_code=status.HTTP_200_OK)
async def update_todo(
    current_user: user_dependency,
    db: db_dependency,
    todo_request: TodoRequest,
    todo_id: int = Path(gt=0),
):
    if current_user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    todo_model = (
        db.query(Todos)
        .filter(Todos.id == todo_id)
        .filter(Todos.owner_id == current_user.get("user_id"))
        .first()
    )
    if not todo_model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    todo_model.title = todo_request.title
    todo_model.description = todo_request.description
    todo_model.priority = todo_request.priority
    todo_model.completed = todo_request.completed
    db.add(todo_model)
    db.commit()
    return {"message": "Todo updated", "status": status.HTTP_200_OK}


@router.delete("/delete/{todo_id}", status_code=status.HTTP_200_OK)
async def delete_todo(
    current_user: user_dependency,
    db: db_dependency,
    todo_id: int = Path(gt=0),
):
    if current_user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    # todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
    # if not todo_model:
    #     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    deleted = (
        db.query(Todos)
        .filter(Todos.id == todo_id)
        .filter(Todos.owner_id == current_user.get("user_id"))
        .delete()
    )
    db.commit()
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return {"message": "Todo Deleted", "status": status.HTTP_204_NO_CONTENT}
