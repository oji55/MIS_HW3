# Taskly — Simple To-Do List

A small to-do application split into three independently containerized components: a static frontend, a backend REST API, and a PostgreSQL database.

## Features

- Add a task
- View all tasks (All / Active / Completed filters)
- Edit a task title
- Delete a task
- Mark a task complete or active

## Architecture

```
Browser
   |
   | http://localhost:8081
   v
+---------------------------+        /api/*         +---------------------------+
| frontend container        | -------------------> | backend container         |
| Nginx :80                 |                      | Flask + Gunicorn :5000    |
| index.html / styles.css   |                      | backend/app.py            |
| app.js                    |                      | backend/repository.py     |
+---------------------------+                      +-------------+-------------+
                                                                  | SQL
                                                                  v
                                                   +---------------------------+
                                                   | db container              |
                                                   | PostgreSQL 16             |
                                                   | schema_postgres.sql       |
                                                   | named volume: db-data     |
                                                   +---------------------------+
```

Each component has its own Dockerfile and runs as a separate service in `docker-compose.yml` on a private bridge network. The backend contains no frontend files; the frontend contains no application logic beyond calling the API. The database is a separate PostgreSQL service with persistent storage.

```
MIS_HW3_TRY3/
├── frontend/
│   ├── Dockerfile          # Nginx image for static UI
│   ├── nginx.conf          # Serves UI and proxies /api to backend
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── backend/
│   ├── Dockerfile          # Flask/Gunicorn API image
│   ├── app.py              # Routes and validation only
│   └── repository.py       # Only module that executes SQL
├── database/
│   ├── Dockerfile          # PostgreSQL image with schema init
│   ├── schema_postgres.sql
│   ├── db.py               # Connection selection (SQLite or PostgreSQL)
│   └── schema.sql          # SQLite schema for local dev
├── docker-compose.yml      # Three-service local deployment
├── requirements.txt
└── run.py                  # Backend-only local dev entry point
```

## Run the full stack locally (Docker)

Requires Docker Desktop / Docker Engine with Compose.

```powershell
docker compose up --build
```

Open <http://localhost:8081>. The Nginx container serves the UI and forwards API calls to the backend container, which reads and writes the PostgreSQL container.

Useful commands:

```powershell
docker compose ps               # Show running containers
docker compose logs -f          # Follow all logs
docker compose down             # Stop containers, keep database volume
docker compose down -v          # Stop containers and delete database volume
```

## Local development without Docker (API only)

```powershell
python -m pip install -r requirements.txt
python run.py
```

This runs only the backend API on <http://localhost:5000> using a local SQLite file (`database/todo.db`, ignored by Git). Run the full stack with Docker to get the frontend as its own container.

## API endpoints

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| GET | `/health` | Backend health check |
| GET | `/api/tasks` | List all tasks |
| GET | `/api/tasks/<id>` | Get one task |
| POST | `/api/tasks` | Create a task (`{"title": "..."}`) |
| PUT | `/api/tasks/<id>` | Edit (`{"title": "...", "completed": false}`) |
| PATCH | `/api/tasks/<id>/complete` | Set completion (`{"completed": true}`) |
| DELETE | `/api/tasks/<id>` | Delete a task |
