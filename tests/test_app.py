from pathlib import Path

import app as business_app


def setup_test_db(tmp_path, monkeypatch):
    test_db = tmp_path / "test_business.db"
    monkeypatch.setattr(business_app, "DB_PATH", test_db)
    business_app.init_db()
    return business_app.create_app().test_client()


def test_dashboard_loads(tmp_path, monkeypatch):
    client = setup_test_db(tmp_path, monkeypatch)
    response = client.get("/")
    assert response.status_code == 200
    assert "ダッシュボード" in response.get_data(as_text=True)


def test_project_creation(tmp_path, monkeypatch):
    client = setup_test_db(tmp_path, monkeypatch)
    response = client.post("/projects", data={"name": "導入案件"}, follow_redirects=True)
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "導入案件" in body


def test_task_creation_and_status_update(tmp_path, monkeypatch):
    client = setup_test_db(tmp_path, monkeypatch)

    client.post("/projects", data={"name": "A社案件"}, follow_redirects=True)
    response = client.post(
        "/tasks",
        data={
            "title": "要件ヒアリング",
            "description": "初回MTG",
            "project_id": "1",
            "assignee": "田中",
            "due_date": "2026-03-01",
            "status": "todo",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "要件ヒアリング" in body

    response = client.post("/tasks/1/status", data={"status": "done"}, follow_redirects=True)
    body = response.get_data(as_text=True)
    assert "完了" in body
