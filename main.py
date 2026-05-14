from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base
import crud, schemas, models

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Library API")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/users/",
          response_model=schemas.UserResponse,
          status_code=status.HTTP_201_CREATED,
          tags=["Users"])
def create_user(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Регистрация нового пользователя в системе библиотеки.
    """
    db_user = db.query(models.User).filter(models.User.email == user_data.email).first()
    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Пользователь с таким email уже зарегистрирован"
        )

    return crud.create_user(db=db, name=user_data.name, email=user_data.email)


@app.get("/books/",
         response_model=list[schemas.BookResponse],
         tags=["Books"])
def read_all_books(db: Session = Depends(get_db)):
    """
    Получить полный список книг.
    Возвращает ID, название и список авторов для каждой книги.
    """
    books = crud.get_all_books(db)
    return books


@app.get("/books/search",
         response_model=list[schemas.BookResponse],
         tags=["Books"])
def search_books_endpoint(q: str, db: Session = Depends(get_db)):
    """
    Поиск книг по названию или имени автора.
    Пример: /books/search?q=Пушкин
    """
    if len(q) < 2:
        raise HTTPException(status_code=400, detail="Поисковый запрос должен содержать минимум 2 символа")

    books = crud.search_books(db, query=q)
    return books


@app.get("/books/availability",
         response_model=list[schemas.BookAvailabilityResponse],
         tags=["Books"])
def get_all_books_availability(db: Session = Depends(get_db)):
    """
    Получить список всех книг с количеством свободных экземпляров.
    Полезно для главной страницы библиотеки.
    """
    return crud.get_books_with_availability(db)


@app.get("/reports/borrowed",
         response_model=list[schemas.BorrowedReport],
         tags=["Reports"])
def get_borrowed_report_endpoint(db: Session = Depends(get_db)):
    """
    Получить список всех выданных книг и пользователей, которые их держат.
    """
    return crud.get_borrowed_report(db)

# --- УПРАВЛЕНИЕ КНИГАМИ ---


@app.post("/books/",
          response_model=schemas.BookResponse,
          status_code=status.HTTP_201_CREATED,
          tags=["Books"])
def create_book_endpoint(book_in: schemas.BookCreate, db: Session = Depends(get_db)):
    """
    Добавление новой книги и автоматическое создание её физических экземпляров.
    """
    new_book = crud.add_new_book(
        db=db,
        title=book_in.title,
        author_ids=book_in.author_ids,
        count=book_in.count
    )

    if new_book is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не удалось создать книгу. Проверьте правильность ID авторов."
        )

    return new_book


@app.post("/books/{book_id}/borrow/{user_id}",
          response_model=schemas.BookInstanceResponse,
          status_code=status.HTTP_200_OK)
def borrow_book_endpoint(book_id: int, user_id: int, db: Session = Depends(get_db)):
    """
    Эндпоинт для выдачи книги:
    1. Ищет пользователя (если нет — 404)
    2. Ищет свободный экземпляр книги (если нет — 400)
    3. Привязывает книгу к пользователю
    """
    result = crud.borrow_book(db=db, user_id=user_id, book_id=book_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if result == "out_of_stock":
        raise HTTPException(status_code=400, detail="Нет свободных книг")

    return result


@app.post("/books/return/{instance_id}",
          response_model=schemas.BookInstanceResponse,
          status_code=status.HTTP_200_OK)
def return_book_endpoint(instance_id: int, db: Session = Depends(get_db)):
    """
    Возврат книги в библиотеку.
    Меняет статус экземпляра на AVAILABLE и убирает привязку к пользователю.
    """
    result = crud.return_book(db=db, instance_id=instance_id)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Экземпляр книги с таким ID не найден"
        )

    return result


@app.delete("/books/{book_id}", status_code=status.HTTP_200_OK)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    result = crud.delete_book_safe(db, book_id=book_id)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Книга не найдена"
        )

    if result == "has_borrowed_instances":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя удалить книгу: есть экземпляры, которые еще не вернули в библиотеку"
        )
    return {"status": "success", "message": f"Книга с ID {book_id} и все её копии удалены"}
