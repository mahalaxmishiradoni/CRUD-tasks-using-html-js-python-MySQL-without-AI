import hashlib
import os
import re
import secrets
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

import mysql.connector
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Response, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from mysql.connector import MySQLConnection
from mysql.connector.errors import IntegrityError


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="Simple Users CRUD API")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


class UserCreate(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailId: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class UserUpdate(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailId: str = Field(min_length=3, max_length=255)
    password: str | None = Field(default=None, min_length=1, max_length=128)


def validate_email(email: str) -> None:
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Enter a valid email address.",
        )


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.scrypt(
        password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1
    )
    return f"scrypt${salt.hex()}${password_hash.hex()}"


@contextmanager
def get_connection() -> Iterator[MySQLConnection]:
    connection = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "crud_python"),
    )
    try:
        yield connection
    finally:
        connection.close()


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/users/new", include_in_schema=False)
def new_user_page() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "form.html")


@app.get("/users/{user_id}/edit", include_in_schema=False)
def edit_user_page(user_id: int) -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "form.html")


@app.get("/api/users")
def list_users() -> list[dict]:
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, firstname, lastname, emailId FROM users ORDER BY id DESC"
        )
        return cursor.fetchall()


@app.get("/api/users/{user_id}")
def get_user(user_id: int) -> dict:
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, firstname, lastname, emailId FROM users WHERE id = %s",
            (user_id,),
        )
        user = cursor.fetchone()
        if user is None:
            raise HTTPException(status_code=404, detail="User not found.")
        return user


@app.post("/api/users", status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate) -> dict:
    validate_email(user.emailId)
    try:
        with get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO users (firstname, lastname, emailId, password)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    user.firstname.strip(),
                    user.lastname.strip(),
                    user.emailId.strip(),
                    hash_password(user.password),
                ),
            )
            connection.commit()
            user_id = cursor.lastrowid
            return {
                "id": user_id,
                "firstname": user.firstname.strip(),
                "lastname": user.lastname.strip(),
                "emailId": user.emailId.strip(),
            }
    except IntegrityError as error:
        if error.errno == 1062:
            raise HTTPException(
                status_code=409, detail="That email address is already in use."
            ) from error
        raise


@app.put("/api/users/{user_id}")
def update_user(user_id: int, user: UserUpdate) -> dict:
    validate_email(user.emailId)
    try:
        with get_connection() as connection:
            cursor = connection.cursor()
            if user.password:
                cursor.execute(
                    """
                    UPDATE users
                    SET firstname = %s, lastname = %s, emailId = %s, password = %s
                    WHERE id = %s
                    """,
                    (
                        user.firstname.strip(),
                        user.lastname.strip(),
                        user.emailId.strip(),
                        hash_password(user.password),
                        user_id,
                    ),
                )
            else:
                cursor.execute(
                    """
                    UPDATE users
                    SET firstname = %s, lastname = %s, emailId = %s
                    WHERE id = %s
                    """,
                    (
                        user.firstname.strip(),
                        user.lastname.strip(),
                        user.emailId.strip(),
                        user_id,
                    ),
                )

            if cursor.rowcount == 0:
                cursor.execute("SELECT id FROM users WHERE id = %s", (user_id,))
                if cursor.fetchone() is None:
                    raise HTTPException(status_code=404, detail="User not found.")

            connection.commit()
            return {
                "id": user_id,
                "firstname": user.firstname.strip(),
                "lastname": user.lastname.strip(),
                "emailId": user.emailId.strip(),
            }
    except IntegrityError as error:
        if error.errno == 1062:
            raise HTTPException(
                status_code=409, detail="That email address is already in use."
            ) from error
        raise


@app.delete("/api/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int) -> Response:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found.")
        connection.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
