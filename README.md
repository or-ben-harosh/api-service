# API Service

A production-ready REST API service built with **FastAPI**, featuring user authentication, session management, and automatic interactive API documentation.

## Overview

This is a complete API service implementation featuring:

- **FastAPI Framework**: Modern, high-performance Python web framework
- **Interactive API Docs**: Automatic Swagger UI at `/docs` and ReDoc at `/redoc`
- **User Management**: Registration, authentication, and profile management
- **Session Management**: Token-based authentication with automatic expiration
- **Security**: Password hashing, email validation, and protected endpoints
- **Data Validation**: Pydantic models for request/response validation
- **Logging**: Structured logging for monitoring and debugging
- **Configuration**: Environment-based configuration for different deployments
- **Docker Support**: Containerized deployment with Docker and Docker Compose

## Quick Start

### Option 1: Direct Execution

```bash
# Install dependencies
pip install -r requirements.txt

# Run the service
python main.py

# Or use uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8080 --reload
```

### Option 2: Using Start Script

```bash
# Run the startup script (creates venv, installs deps, starts service)
./start.sh
```

### Option 3: Docker

```bash
# Using Docker Compose
docker-compose up -d

# Or build and run manually
docker build -t api-service .
docker run -p 8080:8080 api-service
```

The service will start on `http://localhost:8080` (or port 8080 if you set PORT=8080)

## 📚 Interactive API Documentation

Once the service is running, access the interactive documentation:

- **Swagger UI**: http://localhost:8080/docs
- **ReDoc**: http://localhost:8080/redoc

These provide:

- Complete API reference with all endpoints
- Try-it-out functionality to test endpoints directly
- Request/response schemas
- Authentication support

## API Documentation

> **Note:** The root endpoint (`/`) automatically redirects to `/docs` for easy access to the interactive documentation.

### Health Check

Check if the service is running:

```bash
GET /health
```

**Response:**

```json
{
  "status": "healthy",
  "service": "api-service",
  "version": "1.0.0"
}
```

### User Registration

Create a new user account:

```bash
POST /api/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securePassword123",
  "name": "John Doe"
}
```

**Response:**

```json
{
  "message": "User registered successfully",
  "user_id": 1
}
```

### User Login

Authenticate and receive a session token:

```bash
POST /api/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response:**

```json
{
  "message": "Login successful",
  "token": "a1b2c3d4e5f6...",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "John Doe"
  }
}
```

### Get Profile (Protected)

Retrieve the authenticated user's profile:

```bash
GET /api/profile
Authorization: Bearer <your-token>
```

**Response:**

```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "John Doe",
  "created_at": "2025-12-09T10:30:00"
}
```

### Update Profile (Protected)

Update user information:

```bash
PUT /api/profile
Authorization: Bearer <your-token>
Content-Type: application/json

{
  "name": "Jane Doe"
}
```

**Response:**

```json
{
  "message": "Profile updated successfully",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "Jane Doe"
  }
}
```

### List Users (Protected)

Get a list of all registered users:

```bash
GET /api/users
Authorization: Bearer <your-token>
```

**Response:**

```json
{
  "users": [
    {
      "id": 1,
      "email": "user@example.com",
      "name": "John Doe",
      "created_at": "2025-12-09T10:30:00"
    }
  ],
  "count": 1
}
```

### Logout (Protected)

Invalidate the current session:

```bash
POST /api/logout
Authorization: Bearer <your-token>
```

**Response:**

```json
{
  "message": "Logout successful"
}
```

## Configuration

The service can be configured using environment variables:

| Variable               | Default                               | Description                          |
| ---------------------- | ------------------------------------- | ------------------------------------ |
| `SECRET_KEY`           | `dev-secret-key-change-in-production` | Flask secret key                     |
| `HOST`                 | `0.0.0.0`                             | Server host                          |
| `PORT`                 | `8080`                                | Server port                          |
| `DEBUG`                | `True`                                | Debug mode                           |
| `FLASK_ENV`            | `development`                         | Environment (development/production) |
| `SESSION_EXPIRY_HOURS` | `24`                                  | Session expiration time              |
| `MIN_PASSWORD_LENGTH`  | `8`                                   | Minimum password length              |
| `LOG_LEVEL`            | `INFO`                                | Logging level                        |

### Setting Environment Variables

Create a `.env` file (not tracked in git):

```bash
SECRET_KEY=your-production-secret-key
FLASK_ENV=production
DEBUG=False
LOG_LEVEL=WARNING
```

## Project Structure

```
api-service2/
├── main.py              # FastAPI application and API endpoints
├── schemas.py           # Pydantic models for request/response validation
├── auth.py              # Authentication utilities (hashing, tokens, validation)
├── models.py            # Data models (User, Session)
├── database.py          # In-memory database implementation
├── config.py            # Configuration management
├── requirements.txt     # Python dependencies
├── Dockerfile           # Docker container definition
├── docker-compose.yml   # Docker Compose configuration
├── start.sh             # Startup script
├── .gitignore           # Git ignore patterns
├── .dockerignore        # Docker ignore patterns
└── README.md            # This file
```

## Architecture

### Components

- **FastAPI**: Modern, high-performance web framework with automatic API docs
- **Pydantic**: Data validation using Python type hints
- **Uvicorn**: Lightning-fast ASGI server
- **In-Memory Database**: Dictionary-based storage with thread safety
- **Token-Based Auth**: SHA-256 session tokens with expiration
- **Password Security**: SHA-256 hashing for passwords
- **Structured Logging**: Comprehensive logging with timestamps

### Request Flow

1. Client sends request to endpoint
2. For protected endpoints, `require_auth` decorator validates token
3. Business logic executes (database operations, validation)
4. Response returned as JSON

### Session Management

- Sessions created on login with unique tokens
- Tokens expire after 24 hours (configurable)
- Expired sessions automatically cleaned up
- Logout invalidates session immediately

## Example Usage

### Register and Login Flow

```bash
# 1. Register a new user
curl -X POST http://localhost:8080/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "password": "securePassword123",
    "name": "Alice Smith"
  }'

# 2. Login to get token
TOKEN=$(curl -X POST http://localhost:8080/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "password": "securePassword123"
  }' | jq -r '.token')

# 3. Get profile using token
curl -X GET http://localhost:8080/api/profile \
  -H "Authorization: Bearer $TOKEN"

# 4. Update profile
curl -X PUT http://localhost:8080/api/profile \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Johnson"}'

# 5. List all users
curl -X GET http://localhost:8080/api/users \
  -H "Authorization: Bearer $TOKEN"

# 6. Logout
curl -X POST http://localhost:8080/api/logout \
  -H "Authorization: Bearer $TOKEN"
```

## Development

### Running in Development Mode

```bash
export FLASK_ENV=development
export DEBUG=True
python main.py

# Or with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8080
```

### Testing Endpoints

Use any of these tools:

- **Swagger UI** (Built-in): http://localhost:8080/docs - Interactive testing in browser
- **curl**: Command-line HTTP client
- **Postman**: GUI API testing tool
- **HTTPie**: User-friendly command-line HTTP client

Example with HTTPie:

```bash
# Register
http POST localhost:8080/api/register email=test@example.com password=test123456 name="Test User"

# Login
http POST localhost:8080/api/login email=test@example.com password=test123456

# Get profile (with token from login)
http GET localhost:8080/api/profile Authorization:"Bearer YOUR_TOKEN_HERE"
```

**Recommended**: Use the built-in Swagger UI at `/docs` for the easiest testing experience!

## Production Considerations

While this service is production-ready in structure, consider these enhancements for production use:

### Security

- Use **bcrypt** or **argon2** instead of SHA-256 for password hashing
- Implement **rate limiting** to prevent abuse
- Add **CORS** configuration for web clients
- Use **HTTPS** with proper SSL certificates
- Implement **input sanitization** and validation middleware
- Add **SQL injection** protection if using SQL database

### Database

- Replace in-memory storage with **PostgreSQL**, **MySQL**, or **MongoDB**
- Implement **database migrations** (e.g., Alembic for SQLAlchemy)
- Add **connection pooling** for performance
- Implement **backup and recovery** procedures

### Monitoring & Operations

- Add **metrics collection** (Prometheus, StatsD)
- Implement **health checks** for dependencies
- Add **request tracing** (OpenTelemetry)
- Set up **error tracking** (Sentry, Rollbar)
- Configure **log aggregation** (ELK stack, CloudWatch)

### Performance

- Add **caching** (Redis, Memcached)
- Implement **pagination** for list endpoints
- Add **database indexing** for query optimization
- Use **async workers** for background tasks (Celery)

### Testing

- Add **unit tests** for business logic
- Add **integration tests** for API endpoints
- Implement **load testing** (Locust, JMeter)
- Set up **CI/CD pipelines** (GitHub Actions, GitLab CI)

## License

This is a sample/mock service for testing and development purposes.

## Support

For issues or questions, refer to the project documentation or contact the development team.
