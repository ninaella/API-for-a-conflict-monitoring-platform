# Conflict Monitoring API

A RESTful API for monitoring conflict data across regions with JWT authentication and role-based access control.

## Quick Start
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up environment
cp .env.example .env
# Edit .env and add a secure SECRET_KEY

# 3. Load data
python load_data.py

# 4. Create admin user (optional)
python create_admin.py

# 5. Run server
uvicorn app.main:app --reload

# 6. Test API
# Open: http://localhost:8000/docs
```

**Test Credentials:**
- Regular user: Register via `/auth/register`
- Admin user: `username: admin, password: admin123`

## Features

- **JWT Authentication** - Secure token-based authentication
- **Role-Based Access** - Admin and user roles with different permissions
- **Paginated Endpoints** - Efficient data retrieval with customizable pagination
- **Multi-Country Support** - Query multiple countries in a single request
- **Risk Score Calculation** - Automated risk score averaging per country
- **User Feedback System** - Authenticated users can submit feedback
- **Admin Controls** - Secure deletion of conflict data entries

## Tech Stack

- **FastAPI** - Modern, fast web framework
- **SQLAlchemy** - SQL toolkit and ORM
- **SQLite** - Lightweight database (easily switchable to PostgreSQL)
- **JWT (python-jose)** - JSON Web Tokens for authentication
- **Bcrypt (passlib)** - Secure password hashing
- **Pandas** - CSV data processing
- **Uvicorn** - ASGI server

## Prerequisites

- Python 3.11+ 
- pip (Python package manager)

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/ninaella/API-for-a-conflict-monitoring-platform.git
cd conflict-api
```

### 2. Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the project root:
```env
DATABASE_URL=sqlite:///./conflict_data.db
SECRET_KEY=your-super-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secure SECRET_KEY:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 5. Load sample data
```bash
python load_data.py
```

This will create the database and load 3,528 conflict records from the CSV file.

## Running the Application
```bash
uvicorn app.main:app --reload
```

The API will be available at: **http://localhost:8000**

Interactive API documentation: **http://localhost:8000/docs**

## API Endpoints

### Authentication

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "username": "testuser",
  "email": "test@example.com",
  "password": "securepassword"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "username": "testuser",
  "password": "securepassword"
}

Response: {
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

### Conflict Data

#### Get Paginated Conflict Data
```http
GET /conflictdata/?page=1&page_size=20
```

Returns 20 countries per page by default. Efficiently handles large datasets.

#### Get Country Details
```http
GET /conflictdata/Kenya
```

Supports multiple countries:
```http
GET /conflictdata/Kenya,Uganda,Tanzania
```

#### Get Country Risk Score
```http
GET /conflictdata/Algeria/riskscore
```

Returns average risk score across all admin1 regions for the specified country.

#### Submit User Feedback (Authenticated)
```http
POST /conflictdata/Nairobi/userfeedback?feedback_text=Your feedback here
Authorization: Bearer <your_token>
```

Feedback must be 10-500 characters.

#### Delete Entry (Admin Only)
```http
DELETE /conflictdata/?country=Algeria&admin1=Adrar
Authorization: Bearer <admin_token>
```

Only users with `is_admin=True` can delete entries.

## Error Responses

### 400 Bad Request
Invalid input data or validation error.
```json
{
  "detail": "Username already registered"
}
```

Or for validation errors:
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```

### 401 Unauthorized
Missing or invalid authentication token.
```json
{
  "detail": "Could not validate credentials"
}
```

**Cause:** No token provided or token expired.  
**Solution:** Login again to get a fresh token.

### 403 Forbidden
User lacks required permissions.
```json
{
  "detail": "Admin access required"
}
```

**Cause:** Regular user attempting admin-only action (e.g., DELETE).  
**Solution:** Login with admin credentials.

### 404 Not Found
Requested resource doesn't exist.
```json
{
  "detail": "Country 'InvalidCountry' not found"
}
```

Or:
```json
{
  "detail": "Admin1 region 'InvalidRegion' not found"
}
```

### 422 Unprocessable Entity
Request validation failed.
```json
{
  "detail": [
    {
      "loc": ["query", "feedback_text"],
      "msg": "ensure this value has at least 10 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```

### 500 Internal Server Error
Server-side error.
```json
{
  "detail": "Internal Server Error"
}
```

**Note:** Check server logs for details.
```

---

## Optional: Streamline If You Want

If you feel it's too long, you can simplify by:


## Authentication Flow

1. Register a new user via `/auth/register`
2. Login via `/auth/login` to receive a JWT token
3. Include token in subsequent requests:
```
   Authorization: Bearer <your_token>
```

## Creating an Admin User

Run the `create_admin.py` script:
```bash
python create_admin.py
```

This creates an admin user:
- Username: `admin`
- Password: `admin123`
- Admin privileges: `True`

**Change these credentials in production!**

## Database Schema

### Users Table
- `id`: Primary key
- `username`: Unique username
- `email`: Unique email
- `hashed_password`: Bcrypt hashed password
- `is_admin`: Boolean flag for admin access

### Conflict Data Table
- `id`: Primary key
- `country`: Country name (indexed)
- `admin1`: Administrative region (indexed)
- `population`: Population count (nullable)
- `events`: Number of conflict events
- `score`: Risk score (1-3)
- Composite index on `(country, admin1)` for efficient queries

### User Feedback Table
- `id`: Primary key
- `admin1`: Region reference
- `user_id`: Foreign key to users table
- `feedback_text`: Feedback content (10-500 chars)
- `created_at`: Timestamp

## Design Decisions

### Why SQLite?
- Zero configuration required
- Perfect for development and demonstration
- Easy migration to PostgreSQL for production
- Single file database (portable)

### Efficient Pagination
Uses subquery approach to avoid N+1 queries:
1. Select distinct countries with offset/limit
2. Fetch all data for those countries in one query
3. Return comprehensive results without performance issues

### JWT Authentication
- Stateless authentication suitable for APIs
- Tokens expire after 30 minutes (configurable)
- Secure password hashing with bcrypt

### Composite Indexing
Database index on `(country, admin1)` combination improves:
- Country-specific queries
- Admin1 lookups
- Delete operations

## Testing

### Using Swagger UI

1. Navigate to http://localhost:8000/docs
2. Test endpoints interactively
3. Use "Authorize" button to add JWT token

### Manual Testing Flow
```bash
# 1. Register user
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"test123"}'

# 2. Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test123"}'

# 3. Get conflict data
curl http://localhost:8000/conflictdata/

# 4. Submit feedback (use token from login)
curl -X POST "http://localhost:8000/conflictdata/Nairobi/userfeedback?feedback_text=Test%20feedback" \
  -H "Authorization: YOUR_TOKEN_HERE"
```

## Project Structure
```
conflict-api/
├── app/
│   ├── core/
│   │   ├── database.py       # Database configuration
│   │   └── security.py       # JWT & password utilities
│   ├── models/
│   │   ├── user.py          # User model
│   │   ├── conflict_data.py # Conflict data model
│   │   └── feedback.py      # Feedback model
│   ├── routes/
│   │   ├── auth.py          # Authentication endpoints
│   │   └── conflict.py      # Conflict data endpoints
│   ├── schemas/
│   │   ├── user.py          # Pydantic schemas for users
│   │   └── conflict.py      # Pydantic schemas for conflict data
│   └── main.py              # FastAPI application
├── load_data.py             # CSV data loader script
├── create_admin.py          # Admin user creation script
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables
├── .gitignore              # Git ignore file
└── README.md               # This file
```

## Deployment

### Option 1: Docker
```bash
docker build -t conflict-api .
docker run -p 8000:8000 conflict-api
```

### Option 2: Railway/Render/Heroku

1. Add `Procfile`:
```
   web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

2. Set environment variables in platform dashboard

3. Deploy via Git integration

### PostgreSQL Migration

To switch from SQLite to PostgreSQL:

1. Update `.env`:
```env
   DATABASE_URL=postgresql://user:password@localhost:5432/conflict_db
```

2. Remove SQLite-specific connection args in `database.py`:
```python
   engine = create_engine(DATABASE_URL)  # Remove connect_args
```

3. Run migrations:
```bash
   python load_data.py
```

## Security Considerations

- Passwords are hashed with bcrypt (never stored in plaintext)
- JWT tokens expire after 30 minutes
- Admin-only endpoints protected with role checks
- SQL injection prevented via SQLAlchemy ORM
- Input validation via Pydantic schemas



