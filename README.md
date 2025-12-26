# User Management API

A RESTful API for user management with complete CRUD operations built with FastAPI and PostgreSQL.

## Prerequisites

- Python 3.13+
- PostgreSQL 12+

## Installation & Setup

### 1. Clone Repository
```bash
git clone https://github.com/MatiasFigueroaContreras/user_management_api.git
cd user_management_api
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:
```bash
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=users_db
```

Or copy from template:
```bash
cp .env.example .env
```

Then update the values with your PostgreSQL credentials.

### 5. Set Up Database

Ensure PostgreSQL is running and create the database specified in your `.env` file.

### 6. Run Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

- **Swagger**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Running Tests

Before running tests, ensure the test database is configured:

### Configure Test Database

Create a `.env.test` file in the project root with PostgreSQL test credentials:
```env
TEST_DB_USER=postgres
TEST_DB_PASSWORD=password
TEST_DB_HOST=localhost
TEST_DB_PORT=5432
TEST_DB_NAME=test_users_db
```

### Run All Tests
```bash
pytest
```

### Run Unit Tests Only
```bash
pytest tests/unit/ -v
```

### Run Integration Tests Only
```bash
pytest tests/integration/ -v
```

### Run Tests with Coverage
```bash
pytest --cov=app --cov-report=html
```

## API Examples

### 1. Create a New User
```bash
curl -X POST "http://localhost:8000/api/v1/users" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "juan_perez",
    "email": "juan.perez@example.com",
    "first_name": "Juan",
    "last_name": "Perez",
    "role": "user",
    "active": true
  }'

# Or inline:
curl -X POST "http://localhost:8000/api/v1/users" -H "Content-Type: application/json" -d "{\"username\":\"juan_perez\",\"email\":\"juan.perez@example.com\",\"first_name\":\"Juan\",\"last_name\":\"Perez\",\"role\":\"user\",\"active\":true}"
```

### 2. Get All Users
```bash
curl "http://localhost:8000/api/v1/users?skip=0&limit=10"
```

### 3. Get User by ID
```bash
curl "http://localhost:8000/api/v1/users/1"
```

### 4. Update User
```bash
curl -X PATCH "http://localhost:8000/api/v1/users/1" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Daniel",
    "role": "admin"
  }'

# Or inline:
curl -X PATCH "http://localhost:8000/api/v1/users/1" -H "Content-Type: application/json" -d "{\"first_name\":\"Daniel\",\"role\":\"admin\"}"
```

### 5. Delete User
```bash
curl -X DELETE "http://localhost:8000/api/v1/users/1"
```
