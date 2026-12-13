from fastapi import (FastAPI, status, HTTPException)
from pathlib import Path
from contextlib import asynccontextmanager

import sqlite3

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "tasks.db"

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
    """Create a new task"""
    title = data.get("title")

    if not title:
        raise HTTPException(status_code = status.HTTP_400_BAD_REQUEST, detail = "Title is required and cannot be empty")

    task_id = len(tasks) + 1
    completed = data.get("done", False)

    task = {"id": task_id, "title": title, "done": completed}
    tasks.append(task)

    return task


@app.get("/tasks")
def get_all_tasks():
    """Get all tasks"""
    return tasks

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    task = next((task for task in tasks if task["id"] == task_id), None)
    if task is None:
        raise HTTPException(status_code=404, detail="Task {task_id} not found")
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