import enum
from typing import List, Optional
from sqlalchemy import String, Table, Column, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


book_authors = Table(
    "book_authors",
    Base.metadata,
    Column("author_id", ForeignKey("authors.id"), primary_key=True),
    Column("book_id", ForeignKey("books.id"), primary_key=True),
)


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    borrowed_instances: Mapped[List["BookInstance"]] = relationship(back_populates="current_borrower")

    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}')>"


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    books: Mapped[List["Book"]] = relationship(secondary=book_authors, back_populates="authors")

    def __repr__(self):
        return f"<Author(name='{self.full_name}')>"


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    authors: Mapped[List["Author"]] = relationship(secondary=book_authors, back_populates="books")
    instances: Mapped[List["BookInstance"]] = relationship(back_populates="book_info")


class BookStatus(enum.Enum):
    AVAILABLE = "available"
    BORROWED = "borrowed"
    RESERVED = "reserved"
    MAINTENANCE = "maintenance"
    LOST = "lost"


class BookInstance(Base):
    __tablename__ = "book_instances"

    id: Mapped[int] = mapped_column(primary_key=True)
    inventory_code: Mapped[str] = mapped_column(String(50), unique=True)
    status: Mapped[BookStatus] = mapped_column(Enum(BookStatus), default=BookStatus.AVAILABLE)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    book_info: Mapped["Book"] = relationship(back_populates="instances")
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    current_borrower: Mapped[Optional["User"]] = relationship(back_populates="borrowed_instances")