"""Backend API layer: HTTP routes only; all persistence goes through the repository."""

from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from backend import repository
from database.db import init_db

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


def create_app():
    init_db()
    app = Flask(__name__, static_folder=None)

    @app.get("/api/tasks")
    def list_tasks():
        return jsonify(repository.get_all_tasks())

    @app.get("/api/tasks/<int:task_id>")
    def read_task(task_id):
        task = repository.get_task(task_id)
        if task is None:
            return jsonify({"error": "Task not found"}), 404
        return jsonify(task)

    @app.post("/api/tasks")
    def add_task():
        data = request.get_json(silent=True) or {}
        title = str(data.get("title", "")).strip()
        if not title:
            return jsonify({"error": "Title is required"}), 400
        return jsonify(repository.create_task(title)), 201

    @app.put("/api/tasks/<int:task_id>")
    def edit_task(task_id):
        if repository.get_task(task_id) is None:
            return jsonify({"error": "Task not found"}), 404
        data = request.get_json(silent=True) or {}
        title = str(data.get("title", "")).strip()
        if not title:
            return jsonify({"error": "Title is required"}), 400
        completed = bool(data.get("completed", False))
        return jsonify(repository.update_task(task_id, title, completed))

    @app.patch("/api/tasks/<int:task_id>/complete")
    def complete_task(task_id):
        if repository.get_task(task_id) is None:
            return jsonify({"error": "Task not found"}), 404
        data = request.get_json(silent=True) or {}
        completed = bool(data.get("completed", True))
        return jsonify(repository.set_completed(task_id, completed))

    @app.delete("/api/tasks/<int:task_id>")
    def remove_task(task_id):
        if not repository.delete_task(task_id):
            return jsonify({"error": "Task not found"}), 404
        return "", 204

    @app.get("/")
    def serve_index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/<path:filename>")
    def serve_static(filename):
        return send_from_directory(FRONTEND_DIR, filename)

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000, debug=True)
