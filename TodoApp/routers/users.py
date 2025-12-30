from typing import List

from fastapi import FastAPI, Body, Path, Query, HTTPException, Depends, APIRouter
from pydantic import BaseModel, Field
from typing import Annotated

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette import status
from TodoApp.database import engine, Base, SessionLocal
from TodoApp.database import db_dependency
from TodoApp.models import Todos, Users
from TodoApp.routers.auth import get_current_user, bcrypt_context

router = APIRouter(tags=["user"], prefix="/users")

user_dependency = Annotated[dict, Depends(get_current_user)]


@router.get("/me", status_code=status.HTTP_200_OK)
async def get_user(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    user = db.query(Users).filter(Users.id == user.get("user_id")).first()
    return user


class UserVerification(BaseModel):
    password: str
    new_password: str


@router.put("/update", status_code=status.HTTP_200_OK)
async def update_user(
    user: user_dependency, db: db_dependency, user_verification: UserVerification
):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    user_model = db.query(Users).filter(Users.id == user.get("user_id")).first()
    if not bcrypt_context.verify(
        user_verification.password, user_model.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect Password"
        )

    user_model.hashed_password = bcrypt_context.hash(user_verification.new_password)
    db.add(user_model)
    db.commit()

    return {"data": "Password Updated", "status": status.HTTP_200_OK}


class UserPhoneNumber(BaseModel):
    new_phone_number: str


@router.put("/update/phone_number", status_code=status.HTTP_200_OK)
async def update_user_phone_number(
    user: user_dependency, db: db_dependency, user_phone_number: UserPhoneNumber
):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    try:
        user_model = db.query(Users).filter(Users.id == user.get("user_id")).first()
        user_model.phone_number = user_phone_number.new_phone_number
        db.add(user_model)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone Number already exists",
        )
    return {"data": "Phone Number Updated", "status": status.HTTP_200_OK}
