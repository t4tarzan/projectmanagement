# Project Management API

A robust and scalable project management API built with FastAPI, SQLAlchemy, and PostgreSQL. This API provides a complete backend solution for managing projects, tasks, users, and more with proper authentication and authorization.

## ✨ Features

- **User Management**
  - User registration and authentication (JWT tokens)
  - Role-based access control (Admin, Project Admin, Member)
  - User profile management

- **Project Management**
  - Create, read, update, and delete projects
  - Project member management with different roles
  - Project activity tracking

- **Task Management**
  - Create tasks with priorities and statuses
  - Assign tasks to team members
  - Add labels and comments to tasks
  - Filter and search tasks

- **API Features**
  - RESTful API design
  - JWT Authentication
  - Request validation
  - Rate limiting (coming soon)
  - Comprehensive error handling

## 🚀 Tech Stack

- **Backend Framework**: FastAPI
- **Database**: SQLAlchemy ORM with PostgreSQL/SQLite
- **Authentication**: JWT (JSON Web Tokens)
- **Data Validation**: Pydantic
- **Testing**: Pytest
- **Containerization**: Docker (coming soon)
- **Documentation**: OpenAPI (Swagger UI and ReDoc)

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL (for production) or SQLite (for development)
- pip (Python package manager)
- virtualenv (recommended)

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd project-management
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Setup**:
   - Copy `.env.example` to `.env`
   - Update the values in `.env` as needed (see [Configuration](#-configuration) section)

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the root directory with the following variables:

```ini
# Application
DEBUG=True
LOG_LEVEL=INFO

# Server
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

# Database
DATABASE_URL=sqlite:///./sql_app.db  # For development
# DATABASE_URL=postgresql://user:password@localhost:5432/project_management  # For production

# Security
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key
JWT_REFRESH_SECRET_KEY=your-refresh-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7 days
REFRESH_TOKEN_EXPIRE_DAYS=30

# CORS (comma-separated list of allowed origins)
BACKEND_CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# First Superuser (change these in production!)
FIRST_SUPERUSER=admin@example.com
FIRST_SUPERUSER_PASSWORD=admin123
```

## 🗄️ Database Setup

### SQLite (Development)

SQLite is pre-configured for development. The database file will be created automatically when you first run the application.

### PostgreSQL (Production)

1. Install PostgreSQL if not already installed
2. Create a new database:
   ```sql
   CREATE DATABASE project_management;
   CREATE USER your_username WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE project_management TO your_username;
   ```
3. Update the `DATABASE_URL` in `.env`:
   ```
   DATABASE_URL=postgresql://your_username:your_password@localhost:5432/project_management
   ```

## 🚀 Running the Application

1. **Initialize the database**:
   ```bash
   python -m app.db.init_db
   ```

2. **Start the development server**:
   ```bash
   uvicorn app.main:app --reload
   ```

3. The API will be available at:
   - API Documentation (Swagger UI): http://localhost:8000/docs
   - Alternative Documentation (ReDoc): http://localhost:8000/redoc
   - API Base URL: http://localhost:8000/api/v1

## 🔐 Authentication

The API uses JWT (JSON Web Tokens) for authentication. To authenticate your requests:

1. Obtain an access token by making a POST request to `/api/v1/auth/login/access-token` with your email and password.
2. Include the token in the `Authorization` header of subsequent requests:
   ```
   Authorization: Bearer your_access_token_here
   ```

## 📚 API Documentation

Once the application is running, you can access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Testing

To run the test suite:

```bash
pytest
```

## 🧩 Project Structure

```
project-management/
├── app/
│   ├── api/                 # API routes
│   │   └── v1/              # API version 1
│   │       ├── endpoints/   # API endpoints
│   │       └── api.py       # API router
│   ├── core/                # Core functionality
│   │   ├── config.py        # Application configuration
│   │   └── security.py      # Security utilities
│   ├── crud/                # Database operations
│   ├── db/                  # Database configuration
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic models
│   └── main.py              # Application entry point
├── tests/                   # Test files
├── .env.example             # Example environment variables
├── .gitignore
├── requirements.txt         # Project dependencies
└── README.md               # This file
```

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - The web framework used
- [SQLAlchemy](https://www.sqlalchemy.org/) - The ORM used
- [Pydantic](https://pydantic-docs.helpmanual.io/) - Data validation
- [JWT](https://jwt.io/) - For authentication
   alembic upgrade head
   ```

## Running the Application

### Backend (FastAPI)
```bash
uvicorn app.main:app --reload
```

### Frontend (Streamlit)
```bash
streamlit run app/streamlit_app.py
```

## Development

### Code Formatting
```bash
black .
isort .
```

### Running Tests
```bash
pytest
```

## API Documentation

Once the FastAPI server is running, you can access the interactive API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## License

This project is licensed under the MIT License.
