import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

DB_PATH = Path(__file__).with_name("business.db")
STATUS_LABELS = {
    "todo": "未着手",
    "doing": "進行中",
    "done": "完了",
}


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(get_db_connection()) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                project_id INTEGER,
                assignee TEXT,
                due_date TEXT,
                status TEXT NOT NULL CHECK(status IN ('todo','doing','done')) DEFAULT 'todo',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(project_id) REFERENCES projects(id)
            );
            """
        )
        conn.commit()


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev"

    @app.route("/")
    def dashboard():
        with closing(get_db_connection()) as conn:
            stats = {
                "projects": conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0],
                "tasks": conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0],
                "todo": conn.execute("SELECT COUNT(*) FROM tasks WHERE status='todo'").fetchone()[0],
                "doing": conn.execute("SELECT COUNT(*) FROM tasks WHERE status='doing'").fetchone()[0],
                "done": conn.execute("SELECT COUNT(*) FROM tasks WHERE status='done'").fetchone()[0],
            }
            latest_tasks = conn.execute(
                """
                SELECT t.*, p.name AS project_name
                FROM tasks t
                LEFT JOIN projects p ON p.id = t.project_id
                ORDER BY t.created_at DESC
                LIMIT 10
                """
            ).fetchall()

        return render_template(
            "dashboard.html",
            stats=stats,
            latest_tasks=latest_tasks,
            status_labels=STATUS_LABELS,
        )

    @app.route("/projects", methods=["GET", "POST"])
    def projects():
        error = None
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            if not name:
                error = "プロジェクト名は必須です。"
            else:
                with closing(get_db_connection()) as conn:
                    conn.execute("INSERT INTO projects(name) VALUES (?)", (name,))
                    conn.commit()
                return redirect(url_for("projects"))

        with closing(get_db_connection()) as conn:
            rows = conn.execute("SELECT * FROM projects ORDER BY created_at DESC").fetchall()
        return render_template("projects.html", projects=rows, error=error)

    @app.route("/tasks", methods=["GET", "POST"])
    def tasks():
        error = None
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            project_id = request.form.get("project_id") or None
            assignee = request.form.get("assignee", "").strip()
            due_date = request.form.get("due_date") or None
            status = request.form.get("status", "todo")

            if not title:
                error = "タスクタイトルは必須です。"
            elif status not in STATUS_LABELS:
                error = "不正な状態です。"
            else:
                with closing(get_db_connection()) as conn:
                    conn.execute(
                        """
                        INSERT INTO tasks(title, description, project_id, assignee, due_date, status)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (title, description, project_id, assignee, due_date, status),
                    )
                    conn.commit()
                return redirect(url_for("tasks"))

        with closing(get_db_connection()) as conn:
            project_rows = conn.execute("SELECT * FROM projects ORDER BY name").fetchall()
            task_rows = conn.execute(
                """
                SELECT t.*, p.name AS project_name
                FROM tasks t
                LEFT JOIN projects p ON p.id = t.project_id
                ORDER BY t.created_at DESC
                """
            ).fetchall()

        return render_template(
            "tasks.html",
            tasks=task_rows,
            projects=project_rows,
            status_labels=STATUS_LABELS,
            error=error,
        )

    @app.post("/tasks/<int:task_id>/status")
    def update_task_status(task_id: int):
        status = request.form.get("status", "")
        if status in STATUS_LABELS:
            with closing(get_db_connection()) as conn:
                conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
                conn.commit()
        return redirect(url_for("tasks"))

    return app


if __name__ == "__main__":
    init_db()
    create_app().run(debug=True, host="0.0.0.0", port=5000)
