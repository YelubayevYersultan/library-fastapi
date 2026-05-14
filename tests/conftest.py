import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app, get_db
from database import Base
from fastapi.testclient import TestClient
from models import User, Author, BookStatus, BookInstance, Book


SQLALCHEMY_DATABASE_URL = "sqlite:///./test_db.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            db_session.close()

    app.dependency_overrides[get_db] = override_get_db
    from fastapi.testclient import TestClient
    yield TestClient(app)
    del app.dependency_overrides[get_db]


@pytest.fixture
def seed_library(db_session):
    # 1. Создаем авторов
    tolstoy = Author(full_name="Лев Толстой")
    pushkin = Author(full_name="Александр Пушкин")

    # 2. Создаем книгу и СРАЗУ связываем с авторами (Many-to-Many)
    # Мы просто добавляем объекты в список, SQLAlchemy сама заполнит book_authors
    war_and_peace = Book(title="Война и мир", authors=[tolstoy])
    multi_author_book = Book(title="Сборник классиков", authors=[tolstoy, pushkin])

    # 3. Создаем конкретные экземпляры книг (BookInstance)
    # У одной книги "Война и мир" может быть 2 физические копии
    instance1 = BookInstance(
        inventory_code="INV001",
        status=BookStatus.AVAILABLE,
        book_info=war_and_peace
    )
    instance2 = BookInstance(
        inventory_code="INV002",
        status=BookStatus.BORROWED,
        book_info=war_and_peace
    )

    # 4. Создаем пользователя
    reader = User(name="Иван Иванов", email="ivan@example.com")

    # Привязываем один экземпляр к пользователю
    instance2.current_borrower = reader

    # Добавляем всё в сессию (достаточно добавить "верхние" объекты,
    # связанные подтянутся сами, если настроены relationship)
    db_session.add_all([tolstoy, pushkin, war_and_peace, multi_author_book, reader])
    db_session.commit()

    return {
        "authors": [tolstoy, pushkin],
        "books": [war_and_peace, multi_author_book],
        "instances": [instance1, instance2],
        "user": reader
    }