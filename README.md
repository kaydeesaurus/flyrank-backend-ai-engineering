# Kaydee's FastAPI Task API

A simple RESTful Task Management API built with Python, FastAPI, and SQLite. It supports full CRUD (Create, Read, Update, Delete) operations with persistent data storage.

## Installation and Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd <your-project-folder>
```

### 2. Create and activate a virtual environment

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the server

```bash
uvicorn main:app --reload
```

Once running, access:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **API Root:** http://127.0.0.1:8000/
- **Health Check:** http://127.0.0.1:8000/health

The SQLite database (`tasks.db`) and its table are initialized automatically when the application starts. Example tasks are inserted when the table is empty.

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Root check returning API name and version |
| `GET` | `/health` | Health check endpoint |
| `GET` | `/tasks` | Retrieve all tasks |
| `GET` | `/tasks/{task_id}` | Retrieve a single task by ID |
| `POST` | `/tasks/` | Create a new task |
| `PUT` | `/tasks/{task_id}` | Update a task's title or status |
| `DELETE` | `/tasks/{task_id}` | Delete a task by ID |

## Example Requests

### Retrieve all tasks

```bash
curl http://127.0.0.1:8000/tasks
```

Example response:

```json
[
  {
    "id": 1,
    "title": "learn FastAPI",
    "done": false
  },
  {
    "id": 2,
    "title": "build a Task API",
    "done": false
  },
  {
    "id": 3,
    "title": "test API endpoints",
    "done": true
  }
]
```

### Create a task

```bash
curl -X POST http://127.0.0.1:8000/tasks/ \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"Learn SQLite\",\"done\":false}"
```

## Database

This project uses SQLite for persistent task storage.

- Database file: `tasks.db`
- Table: `tasks`
- Columns:
  - `id`: Integer primary key
  - `title`: Task title
  - `done`: Completion status (Boolean represented as an integer in SQLite)

Task data persists across application restarts.

## Swagger UI Preview

![Swagger UI Screenshot](swagger.png)

## Database Viewer Preview (no data anymore)
![DB Screenshot](db_screenshot.png)