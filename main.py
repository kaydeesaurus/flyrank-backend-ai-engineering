from fastapi import (FastAPI, status, HTTPException)
from fastapi.responses import JSONResponse
from pathlib import Path
from contextlib import asynccontextmanager, closing

import sqlite3

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "tasks.db"

def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection
    
tasks = [
    {"id": 1, "title": "learn FastAPI", "completed": False},
    {"id": 2, "title": "build a Task API", "completed": False},
    {"id": 3, "title": "test API endpoints", "completed": True},
]

def init_db():
    with sqlite3.connect(DATABASE_PATH) as connection:

        #create the tasks table if it doesn't exist
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
            )
        """)

        #check whether table already contains tasks
        cursor = connection.execute("SELECT COUNT(*) FROM tasks")

        task_count = cursor.fetchone()[0]

        #insert example tasks only if table is empty
        if task_count == 0:
            example_tasks = [
                ("learn FastAPI", False),
                ("build a Task API", False),
                ("test API endpoints", True),
            ]

            connection.executemany("INSERT INTO tasks (title, done) VALUES (?, ?)", example_tasks)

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

@app.post("/tasks/", status_code = status.HTTP_201_CREATED)
def create_task(data: dict):
    title = data.get("title")

    if not title:
        raise HTTPException(status_code = status.HTTP_400_BAD_REQUEST, detail = "Title is required and cannot be empty")

    done = data.get("done", False)

    with closing(get_connection()) as connection:
        cursor = connection.execute(
            """
            INSERT INTO tasks (title, done)
            VALUES (?, ?)
            """,
            (title, done)
        )
        connection.commit()

        task_id = cursor.lastrowid

    task = {
        "id": task_id,
        "title": title,
        "done": done,
    }

    return task


@app.get("/tasks")
def get_all_tasks():
    #Get all tasks from the db
    with closing(get_connection()) as connection:
        cursor = connection.execute("SELECT * FROM tasks")
        rows = cursor.fetchall()

        tasks = [
            {
                "id": row["id"],
                "title": row["title"],
                "done": bool(row["done"]),
            }
            for row in rows
        ]
    return tasks

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    with closing(get_connection()) as connection:
        cursor = connection.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()

        if row is None:
            return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"error": "Task not found"})
        
        task = {
            "id": row["id"],
            "title": row["title"],
            "done": bool(row["done"]),
        }

    return task

@app.put("/tasks/{task_id}")
def update_task(task_id: int, data: dict):
    """Update a task's title and/or completion status (done)"""
    task = next((task for task in tasks if task["id"] == task_id), None)
    if task is None:
        raise HTTPException(status_code=404, detail="Task {task_id} not found")

    title = data.get("title")
    done = data.get("done")

    if title is not None: task["title"] = title
    if done is not None: task["done"] = done

    return task

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    """Delete a task by its ID"""
    task = next((task for task in tasks if task["id"] == task_id), None)
    if task is None:
        raise HTTPException(status_code=404, detail="Task {task_id} not found")

    tasks.remove(task)
    return