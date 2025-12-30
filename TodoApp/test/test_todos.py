from TodoApp.test.utils import *


def test_read_all_todos(test_todo, client):
    response = client.get("/todos")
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


def test_read_one_todo(test_todo, client):
    response = client.get("/todos/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "completed": False,
        "description": "This is a test",
        "id": 1,
        "owner_id": 1,
        "priority": 5,
        "title": "Test",
    }


def test_read_one_todo_not_found(client):
    response = client.get("/todos/11111")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo with id 11111 not found"}


def test_create_todo(test_todo, client):
    request_data = {
        "title": "Test New",
        "description": "This is a test New",
        "priority": 5,
        "completed": False,
    }
    response = client.post("/todos/create", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED

    db = TestSession()
    model = db.query(Todos).filter(Todos.id == 2).first()
    assert model.title == "Test New"


def test_update_todo(test_todo, client):
    request_data = {
        "title": "Test Updated",
        "description": "This is a test Updated",
        "priority": 5,
        "completed": False,
    }
    response = client.put("/todos/update/1", json=request_data)

    assert response.status_code == status.HTTP_200_OK
    db = TestSession()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model.title == "Test Updated"
    assert model.description == "This is a test Updated"
    assert model.priority == 5
    assert model.completed is False


def test_delete_todo(test_todo, client):
    response = client.delete("/todos/delete/1")
    assert response.status_code == status.HTTP_200_OK
    db = TestSession()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model is None
