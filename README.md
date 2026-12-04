# Taskly — Simple To-Do List

A minimal to-do application with a clear separation between frontend, backend API, and database. It runs entirely on a local server.

## Features

- Add a task
- View all tasks (with All / Active / Completed filters)
- Edit a task title
- Delete a task
- Mark a task as complete or active

## Architecture

```
MIS_HW3_TRY3/
├── frontend/            # Presentation layer (HTML, CSS, JavaScript)
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── backend/             # Application/API layer (Flask)
│   ├── app.py           # HTTP routes, validation, serves frontend
│   └── repository.py    # Data access functions (only module using the DB)
├── database/            # Data layer (SQLite)
│   ├── db.py            # Connection + schema initialization
│   ├── schema.sql       # tasks table definition
│   └── todo.db          # Created automatically on first run (ignored by Git)
├── run.py               # Local server entry point
└── requirements.txt
```

The browser only talks to the Flask API over HTTP. The backend never renders database rows directly; it calls `repository.py`, which is the only place SQL is executed. The SQLite file is created automatically on first run.

## Run locally

Requires Python 3.9+.

```powershell
# 1. Install dependency
python -m pip install -r requirements.txt

# 2. Start the local server
python run.py
```

Open <http://localhost:5000> in a browser. The server binds to `0.0.0.0:5000`, so it can also be reached from another device on the same network using this machine's IP address.

## API endpoints

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| GET | `/api/tasks` | List all tasks |
| GET | `/api/tasks/<id>` | Get one task |
| POST | `/api/tasks` | Create a task (`{"title": "..."}`) |
| PUT | `/api/tasks/<id>` | Edit title/completion (`{"title": "...", "completed": false}`) |
| PATCH | `/api/tasks/<id>/complete` | Set completion (`{"completed": true}`) |
| DELETE | `/api/tasks/<id>` | Delete a task |
