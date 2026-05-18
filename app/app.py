"""
Task Manager Web Application
============================
A Flask-based web application that demonstrates an automated CI/CD pipeline.
This is the application that gets continuously integrated, tested, built,
and deployed by the GitHub Actions pipeline.

Features:
 - REST API endpoints (Create, Read, Update, Delete tasks)
 - Simple web UI to interact with tasks
 - SQLite database with SQLAlchemy ORM
 - Health check endpoint for monitoring & deployment verification

Project: Automated CI/CD Pipeline for Cloud-Based Web Application Deployment
"""

import os
from flask import Flask, jsonify, request, render_template, abort
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


# ---------------------------------------------------------------------------
# Application factory & configuration
# ---------------------------------------------------------------------------
app = Flask(__name__)

# Database configuration
# SQLite is used because it is lightweight & file-based -- perfect for demos.
# In production this would be PostgreSQL / MySQL etc.
basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", f"sqlite:///{os.path.join(basedir, 'tasks.db')}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ---------------------------------------------------------------------------
# Database Model  (this is the schema)
# ---------------------------------------------------------------------------
class Task(db.Model):
    """A single task in the To-Do list."""

    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(500), default="")
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        """Convert the Task object to a JSON-serialisable dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# Create tables when the application starts
with app.app_context():
    db.create_all()


# ---------------------------------------------------------------------------
# Web UI Route
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    """Render the home page with the list of tasks."""
    tasks = Task.query.order_by(Task.id).all()
    return render_template("index.html", tasks=[t.to_dict() for t in tasks])


# ---------------------------------------------------------------------------
# Health Check Endpoint  (used by CI/CD pipeline & monitoring tools)
# ---------------------------------------------------------------------------
@app.route("/health")
def health():
    """Return the application's health status."""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }), 200


# ---------------------------------------------------------------------------
# REST API Endpoints
# ---------------------------------------------------------------------------
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    """Return all tasks as JSON."""
    tasks = Task.query.order_by(Task.id).all()
    return jsonify([t.to_dict() for t in tasks]), 200


@app.route("/api/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    """Return a single task by its ID."""
    task = Task.query.get(task_id)
    if task is None:
        abort(404, description="Task not found")
    return jsonify(task.to_dict()), 200


@app.route("/api/tasks", methods=["POST"])
def add_task():
    """Create a new task. Expects JSON body with 'title' (required)."""
    data = request.get_json()
    if not data or "title" not in data or not data["title"].strip():
        abort(400, description="Title is required")

    task = Task(
        title=data["title"].strip(),
        description=data.get("description", "").strip()
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    """Update an existing task."""
    task = Task.query.get(task_id)
    if task is None:
        abort(404, description="Task not found")

    data = request.get_json() or {}
    task.title = data.get("title", task.title)
    task.description = data.get("description", task.description)
    task.completed = data.get("completed", task.completed)
    db.session.commit()
    return jsonify(task.to_dict()), 200


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Delete a task by its ID."""
    task = Task.query.get(task_id)
    if task is None:
        abort(404, description="Task not found")
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted successfully"}), 200


# ---------------------------------------------------------------------------
# Error Handlers
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not Found", "message": str(error)}), 404


@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": "Bad Request", "message": str(error)}), 400


# ---------------------------------------------------------------------------
# Application Entry Point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # host=0.0.0.0 so the container is reachable from outside Docker
    app.run(host="0.0.0.0", port=5000, debug=False)
