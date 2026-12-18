from fastapi import (FastAPI, status, HTTPException)
from fastapi.responses import JSONResponse
import os
from contextlib import asynccontextmanager, closing

import psycopg
from psycopg.rows import dict_row
from supabase import create_client, Client
from dotenv import load_dotenv

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL environment variable is not configured")


def get_connection():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)
    
tasks = [
    {"id": 1, "title": "learn FastAPI", "completed": False},
    {"id": 2, "title": "build a Task API", "completed": False},
    {"id": 3, "title": "test API endpoints", "completed": True},
]

def init_db():
    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    done BOOLEAN NOT NULL DEFAULT FALSE
                )
            """)

            cursor.execute("SELECT COUNT(*) FROM tasks")
            task_count = cursor.fetchone()["count"]

            if task_count == 0:
                example_tasks = [
                    ("learn FastAPI", False),
                    ("build a Task API", False),
                    ("test API endpoints", True),
                ]

                cursor.executemany(
                    """
                    INSERT INTO tasks (title, done)
                    VALUES (%s, %s)
                    """,
                    example_tasks
                )

        connection.commit()

@app.get("/")
def hello():
    """Test endpoint to check if API is running"""
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": "/tasks",
    }

@app.get("/health")
def health():
    """Health check endpoint"""
    return {
        "status": "ok",
    }

@app.post("/tasks/", status_code=status.HTTP_201_CREATED)
def create_task(data: dict):
    title = data.get("title")

    if not title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title is required and cannot be empty"
        )

    done = data.get("done", False)

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO tasks (title, done)
                VALUES (%s, %s)
                RETURNING *
                """,
                (title, done)
            )

            row = cursor.fetchone()

        connection.commit()

    return {
        "id": row["id"],
        "title": row["title"],
        "done": row["done"]
    }


@app.get("/tasks")
def get_all_tasks():
    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM tasks")
            rows = cursor.fetchall()

            tasks = [
                {
                    "id": row["id"],
                    "title": row["title"],
                    "done": row["done"],
                }
                for row in rows
            ]

    return tasks

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM tasks WHERE id = %s",
                (task_id,)
            )

            row = cursor.fetchone()

            if row is None:
                return JSONResponse(
                    status_code=status.HTTP_404_NOT_FOUND,
                    content={"error": "Task not found"}
                )

            task = {
                "id": row["id"],
                "title": row["title"],
                "done": row["done"],
            }

    return task

@app.put("/tasks/{task_id}")
def update_task(task_id: int, data: dict):
    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM tasks WHERE id = %s",
                (task_id,)
            )

            row = cursor.fetchone()

            if row is None:
                return JSONResponse(
                    status_code=status.HTTP_404_NOT_FOUND,
                    content={"error": "Task not found"}
                )

            title = data.get("title")
            done = data.get("done")

            updated_title = title if title is not None else row["title"]
            updated_done = done if done is not None else row["done"]

            cursor.execute(
                """
                UPDATE tasks
                SET title = %s, done = %s
                WHERE id = %s
                RETURNING *
                """,
                (updated_title, updated_done, task_id)
            )

            updated_task = cursor.fetchone()

        connection.commit()

    return {
        "id": updated_task["id"],
        "title": updated_task["title"],
        "done": updated_task["done"]
    }

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM tasks WHERE id = %s",
                (task_id,)
            )

            if cursor.rowcount == 0:
                return JSONResponse(
                    status_code=status.HTTP_404_NOT_FOUND,
                    content={"error": "Task not found"}
                )

        connection.commit()

    return None