import os
from datetime import timedelta, datetime, timezone

from fastapi import APIRouter, HTTPException, Request
from fastapi.params import Depends
from jose import jwt, JWTError
from pydantic import BaseModel, Field
from typing import Annotated
from starlette import status


from TodoApp.models import Users
from passlib.context import CryptContext
from TodoApp.database import db_dependency
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from fastapi.templating import Jinja2Templates

router = APIRouter(tags=["auth"], prefix="/auth")

SECRET_KEY = "e5e8270fdb617225aa40301896496cecfeed24ae91dc2f32c224c367e4a88365e0074533a658cdd01c6838cdb856972a3cbf1a7c456789dbd364b6da13c9e94e"
ALGORITHM = "HS256"

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")


templates = Jinja2Templates(directory="TodoApp/templates")

###Pages


@router.get("/login_page")
def rendef_login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.get("/register")
def rendef_register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


### endpoints ###


def authenticate_user(username: str, password: str, db):
    user = (
        db.query(Users)
        .filter(
            Users.username == username,
        )
        .first()
    )
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user


def create_access_token(
    username: str, user_id: int, role: str, expires_delta: timedelta
):
    encode = {"username": username, "user_id": user_id, "role": role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({"exp": expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(token: str = Depends(oauth2_bearer)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("username")
        user_id: int = payload.get("user_id")
        role: str = payload.get("role")
        if username is None or user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
            )
        return {"username": username, "user_id": user_id, "role": role}
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )


class Token(BaseModel):
    access_token: str
    token_type: str


class CreateUserRequest(BaseModel):
    email: str
    username: str
    first_name: str
    last_name: str
    password: str
    role: str
    phone_number: str


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def get_auth(
    db: db_dependency,
    create_user_request: CreateUserRequest,
):
    user = Users(
        email=create_user_request.email,
        username=create_user_request.username,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        hashed_password=bcrypt_context.hash(create_user_request.password),
        role=create_user_request.role,
        is_active=True,
        phone_number=create_user_request.phone_number,
    )
    db.add(user)
    db.commit()
    return user


@router.get("/list")
async def get_users(db: db_dependency):
    users = db.query(Users).all()
    return users


@router.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: db_dependency,
):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )

    token = create_access_token(
        user.username, user.id, user.role, timedelta(minutes=20)
    )
    return {"access_token": token, "token_type": "bearer"}
