# Library Management System

A robust Backend API for managing a library's books and authors. Built with **FastAPI**, **PostgreSQL**, and **Docker**, featuring automated testing and logging.

## 🚀 Features

*   **CRUD Operations**: Full management of Books and Authors.
*   **Complex Relationships**: Many-to-Many relationships between books and authors.
*   **Search Engine**: Advanced filtering for books by title or author name.
*   **Containerized**: Fully Dockerized environment for easy deployment.
*   **Automated Testing**: Unit tests implemented with `pytest` using an isolated database.

## 🛠 Tech Stack

*   **Framework**: FastAPI
*   **Database**: PostgreSQL
*   **ORM**: SQLAlchemy
*   **Environment**: Docker & Docker Compose
*   **Testing**: Pytest & HTTPX
*   **Language**: Python 3.12+

## 📦 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone [https://github.com/YelubayevYersultan/library-fastapi.git](https://github.com/YelubayevYersultan/library-fastapi.git)
   cd library-fastapi

2.  **Set up environment variables**:
    Create a `.env` file in the root directory (refer to `.env.example`):
    ```env
    DATABASE_URL=postgresql://user:password@db:5432/library_db
    ```

3.  **Run with Docker Compose**:
    ```bash
    docker-compose up --build
    ```
    The API will be available at `http://localhost:8000`.

4.  **Interactive API Docs**:
    Go to `http://localhost:8000/docs` to explore the Swagger UI.

## 🧪 Testing

The project uses `pytest` for automated testing. To ensure data integrity, tests run against an isolated SQLite database.

Run tests using the following command:
```bash
python -m pytest