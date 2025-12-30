from .utils import *


def test_admin(test_todo, client):
    response = client.get("/admin/todos")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [
        {
            "completed": False,
            "description": "This is a test",
            "id": 1,
            "owner_id": 1,
            "priority": 5,
            "title": "Test",
        },
    ]


def test_delete_todo_admin(test_todo, client):
    response = client.delete("/admin/todos/delete/1")
    db = TestSession()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model is None
    assert response.status_code == status.HTTP_200_OK
