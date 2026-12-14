# Kaydee's FastAPI Task API

A RESTful Task Management API built with **Python, FastAPI, PostgreSQL, and Docker**. Supports full CRUD operations with persistent PostgreSQL storage.

## Features

- Create, retrieve, update, and delete tasks.
- PostgreSQL database integration using Psycopg 3.
- Automatic database table initialization.
- Automatic sample data seeding when the database is empty.
- Dockerized FastAPI and PostgreSQL services.
- Persistent database storage using Docker named volumes.
- Interactive API documentation through Swagger UI.

## Requirements

- Docker Desktop
- Git

## Installation and Running

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd task-crud
```

Build and start the application:

```bash
docker compose up --build -d
```

Open Swagger UI:

**http://127.0.0.1:8000/docs**

The API is now ready to use.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health status |
| GET | `/tasks` | Retrieve all tasks |
| GET | `/tasks/{task_id}` | Retrieve a specific task |
| POST | `/tasks/` | Create a task |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

## Example Requests

### Create a task

```bash
curl -i -X POST http://127.0.0.1:8000/tasks/ \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"Learn PostgreSQL\",\"done\":false}"
```

### Retrieve all tasks

```bash
curl -i http://127.0.0.1:8000/tasks
```

### Update a task

```bash
curl -i -X PUT http://127.0.0.1:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"Master PostgreSQL\",\"done\":true}"
```

### Delete a task

```bash
curl -i -X DELETE http://127.0.0.1:8000/tasks/1
```

## Environment Configuration

The `.env.example` file provides the environment variable configuration for running the application directly outside Docker.

Copy it to `.env` and configure your database connection:

```env
DATABASE_URL=postgresql://postgres:dev@localhost:5433/tasks
```

The Docker Compose configuration supplies the API container with its own database connection using the Docker service hostname `db`.

Never commit your actual `.env` file.

## Docker Commands

Start the application:

```bash
docker compose up --build -d
```

View running containers:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs api
```

Stop containers:

```bash
docker compose down
```

The PostgreSQL database uses a named Docker volume, so database records persist when containers are stopped or recreated. Do not use `docker compose down -v` if you want to preserve the database.

## Technology Stack

- Python 3.12
- FastAPI
- Uvicorn
- PostgreSQL 16
- Psycopg 3
- Docker
- Docker Compose

## Project Structure

```text
task-crud/
├── main.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .gitignore
├── .env.example
└── README.md
```

## Development Notes

This project was developed as part of the FLYRANK Backend Internship Track, progressing from an in-memory task application to SQLite persistence and finally PostgreSQL containerization.

## Swagger UI Preview

![Swagger UI Screenshot](swagger.png)

## Database Viewer Preview (no data anymore)
![DB Screenshot](db_screenshot.png)