from models import Book


def test_create_user_success(client):
    response = client.post("/users/", json={"name": "Alice", "email": "alice@test.com"})
    assert response.status_code == 201
    assert response.json()["email"] == "alice@test.com"


def test_create_user_duplicate_email(client, seed_library):
    existing_email = seed_library["user"].email
    response = client.post("/users/", json={"name": "Fake", "email": existing_email})
    assert response.status_code == 400
    assert "уже зарегистрирован" in response.json()["detail"]


def test_read_all_books(client, seed_library):
    response = client.get("/books/")
    assert response.status_code == 200
    assert len(response.json()) >= 2


def test_search_books_valid(client, seed_library):
    response = client.get("/books/search", params={"q": "Война"})
    assert response.status_code == 200
    assert response.json()[0]["title"] == "Война и мир"


def test_search_books_too_short(client):
    response = client.get("/books/search", params={"q": "я"})
    assert response.status_code == 400
    assert "минимум 2 символа" in response.json()["detail"]


def test_get_availability(client, seed_library):
    response = client.get("/books/availability")
    assert response.status_code == 200
    data = response.json()
    assert any(item["title"] == "Война и мир" for item in data)


def test_borrowed_report(client, seed_library):
    response = client.get("/reports/borrowed")
    assert response.status_code == 200
    assert len(response.json()) > 0


def test_borrow_book_success(client, seed_library):
    book_id = seed_library["books"][0].id
    user_id = seed_library["user"].id

    response = client.post(f"/books/{book_id}/borrow/{user_id}")
    assert response.status_code == 200
    assert response.json()["status"] == "borrowed"


def test_borrow_book_out_of_stock(client, db_session):
    # Создаем книгу без экземпляров (или все заняты)
    new_book = Book(title="Дефицитная книга")
    db_session.add(new_book)
    db_session.commit()

    response = client.post(f"/books/{new_book.id}/borrow/1")
    assert response.status_code in [400, 404]


def test_return_book_success(client, seed_library):
    instance_id = seed_library["instances"][1].id

    response = client.post(f"/books/return/{instance_id}")
    assert response.status_code == 200
    assert response.json()["status"] == "available"


def test_delete_book_fail_if_borrowed(client, seed_library):

    book_id = seed_library["books"][0].id
    response = client.delete(f"/books/{book_id}")

    assert response.status_code == 400
    assert "еще не вернули" in response.json()["detail"]


def test_delete_book_success(client, db_session):
    new_book = Book(title="Лишняя книга")
    db_session.add(new_book)
    db_session.commit()

    response = client.delete(f"/books/{new_book.id}")
    assert response.status_code == 200
    assert response.json()["status"] == "success"