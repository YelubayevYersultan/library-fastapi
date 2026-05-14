from sqlalchemy.orm import Session
from models import User, Book, BookInstance, Author, BookStatus
from sqlalchemy import select,func, or_
from sqlalchemy.exc import IntegrityError


def create_user(db: Session, name: str, email: str) -> User:
    """
    Создает нового пользователя в системе.
    Если email уже занят, выбрасывает исключение IntegrityError.
    """
    try:
        new_user = User(name=name, email=email)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except IntegrityError:
        db.rollback()
        raise ValueError("Пользователь с таким email уже существует")


def get_all_books(db:Session):
    """Возвращает список всех книг из базы данных"""
    return db.query(Book).all()


def borrow_book(db: Session, user_id: int, book_id: int):
    user = db.get(User, user_id)
    if not user:
        return None

    available_book = db.execute(
        select(BookInstance).filter(
            BookInstance.book_id == book_id,
            BookInstance.status == BookStatus.AVAILABLE
        )
    ).scalar()

    if not available_book:
        return "out_of_stock"

    available_book.status = BookStatus.BORROWED
    available_book.user_id = user_id

    db.commit()
    db.refresh(available_book)
    return available_book


def return_book(db: Session, instance_id: int):
    instance = db.get(BookInstance, instance_id)

    if not instance:
        return None

    instance.status = BookStatus.AVAILABLE
    instance.user_id = None

    db.commit()
    db.refresh(instance)
    return instance


def add_new_book(db: Session, title: str, author_ids: list[int], count: int = 1):
    """
    Title : Название книги
    author_ids: Список ID авторов, которые уже есть в базе
    count: Количество физических экземпляров для создания
    """
    try:
        new_book = Book(title=title)
        authors = db.execute(select(Author).filter(Author.id.in_(author_ids))).scalars().all()
        new_book.authors = authors
        db.add(new_book)
        db.flush()

        for i in range(count):
            new_instance = BookInstance(
                inventory_code=f"INV-{new_book.id}-{i+1}", # Генерируем уникальный код
                book_id=new_book.id,
                status=BookStatus.AVAILABLE
            )
            db.add(new_instance)
        db.commit()
        db.refresh(new_book)
        return new_book

    except Exception as e:
        db.rollback()
        print(f"Ошибка при добавлении: {e}")
        return None


def get_books_with_availability(db: Session):
    """
    Возвращает список книг и количество свободных экземпляров для каждой.
    """
    availability_query = db.query(
        BookInstance.book_id,
        func.count(BookInstance.id).label("available_count")
    ).filter(
        BookInstance.status == BookStatus.AVAILABLE
    ).group_by(BookInstance.book_id).subquery()

    # 2. Объединяем таблицу Book с нашим подсчетом
    results = db.query(
        Book,
        func.coalesce(availability_query.c.available_count, 0).label("total_available")
    ).outerjoin(
        availability_query, Book.id == availability_query.c.book_id
    ).all()

    output = []
    for book, count in results:
        output.append({
            "id": book.id,
            "title": book.title,
            "available_copies": count
        })

    return output


def search_books(db: Session, query: str):
    """Ищет книги, где в названии или в имени автора есть искомая строка"""
    search_pattern = f"%{query}%"

    statement = (
        select(Book)
        .join(Book.authors)
        .filter(
            or_(
                Book.title.ilike(search_pattern),
                Author.full_name.ilike(search_pattern)
            )
        )
        .distinct()
    )

    return db.execute(statement).scalars().all()


def get_borrowed_report(db: Session):
    """Возвращает все экземпляры, которые сейчас выданы, вместе с именами юзеров"""
    statement = (
        select(BookInstance)
        .filter(BookInstance.status == BookStatus.BORROWED)
        .join(BookInstance.book_info) # Чтобы получить название книги
        .join(BookInstance.current_borrower) # Чтобы получить имя юзера
    )

    results = db.execute(statement).scalars().all()

    report = []
    for inst in results:
        report.append({
            "user": inst.current_borrower.name,
            "book": inst.book_info.title,
            "inventory_code": inst.inventory_code
        })

    return report


def delete_book_safe(db: Session, book_id: int):
    """Удаляет книгу и все её экземпляры, только если ни один не выдан"""
    book = db.get(Book, book_id)
    if not book:
        return None

    borrowed_check = db.execute(
        select(BookInstance).filter(
            BookInstance.book_id == book_id,
            BookInstance.status == BookStatus.BORROWED
        )
    ).first()

    if borrowed_check:
        return "has_borrowed_instances"

    db.delete(book)
    db.commit()
    return True