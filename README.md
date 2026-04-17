# FastAPI Blog Application

A complete RESTful blog API built with FastAPI featuring user authentication, blog posts, comments, and search functionality.

## Features

- **User Management**
  - User registration with email validation
  - JWT-based authentication
  - Secure password hashing with bcrypt

- **Blog Posts**
  - Create, read, update, delete (CRUD) operations
  - Publish/unpublish posts
  - Track creation and update timestamps
  - Only authors can modify their posts

- **Comments**
  - Add comments to blog posts
  - Update and delete comments
  - Authors and post owners can delete comments
  - Comment threads with full author information

- **Search**
  - Full-text search in post titles and content
  - Pagination support for all list endpoints
  - Flexible query parameters

- **User Action Logging**
  - Comprehensive logging of user activities (logins, post creation, comments, admin actions)
  - IP address and user agent tracking for security auditing
  - Admin access to view all logs, users can view their own logs
  - Follows the same architectural patterns as the rest of the application

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

1. Clone or navigate to the project:
```bash
cd fastapi-blog-api
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Create `.env` file from `.env.example`:
```bash
cp .env.example .env
```

## Running the Application

Start the development server:
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### API Documentation

- **Interactive API docs (Swagger UI):** http://localhost:8000/docs
- **Alternative API docs (ReDoc):** http://localhost:8000/redoc

## API Endpoints

### User Endpoints

#### Register User
```
POST /users/register
```
Register a new user account

**Request body:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "secure_password_123"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "is_active": true,
  "created_at": "2024-04-17T10:30:00"
}
```

#### Login
```
POST /users/login
```
Authenticate and receive JWT token

**Request body:**
```json
{
  "username": "john_doe",
  "password": "secure_password_123"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Get Current User
```
GET /users/me
Authorization: Bearer {token}
```
Get information about the authenticated user

### Blog Post Endpoints

#### Create Post
```
POST /posts
Authorization: Bearer {token}
```
Create a new blog post

**Request body:**
```json
{
  "title": "Getting Started with FastAPI",
  "content": "FastAPI is a modern web framework for building APIs with Python...",
  "is_published": true
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "title": "Getting Started with FastAPI",
  "content": "FastAPI is a modern web framework...",
  "author_id": 1,
  "created_at": "2024-04-17T10:30:00",
  "updated_at": "2024-04-17T10:30:00",
  "is_published": true
}
```

#### List Posts
```
GET /posts?skip=0&limit=10
```
Get all published blog posts

**Query parameters:**
- `skip` (integer): Number of posts to skip (default: 0)
- `limit` (integer): Maximum posts to return (default: 10, max: 100)

#### Get Post Details
```
GET /posts/{post_id}
```
Get a specific post with all comments

**Response:**
```json
{
  "id": 1,
  "title": "Getting Started with FastAPI",
  "content": "FastAPI is a modern web framework...",
  "author_id": 1,
  "author": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "is_active": true,
    "created_at": "2024-04-17T10:30:00"
  },
  "created_at": "2024-04-17T10:30:00",
  "updated_at": "2024-04-17T10:30:00",
  "is_published": true,
  "comments": [...]
}
```

#### Update Post
```
PUT /posts/{post_id}
Authorization: Bearer {token}
```
Update a blog post (only author can update)

**Request body:**
```json
{
  "title": "Updated Title",
  "content": "Updated content...",
  "is_published": true
}
```

#### Delete Post
```
DELETE /posts/{post_id}
Authorization: Bearer {token}
```
Delete a blog post (only author can delete)

**Response:** `204 No Content`

#### Search Posts
```
GET /posts/search?q=python&skip=0&limit=10
```
Search blog posts by title or content

**Query parameters:**
- `q` (string, required): Search query
- `skip` (integer): Number of results to skip
- `limit` (integer): Maximum results to return

#### Get User Posts
```
GET /posts/user/{user_id}?skip=0&limit=10
```
Get all posts by a specific user

### Comment Endpoints

#### Create Comment
```
POST /posts/{post_id}/comments
Authorization: Bearer {token}
```
Add a comment to a blog post

**Request body:**
```json
{
  "content": "Great article! Very helpful."
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "content": "Great article! Very helpful.",
  "author_id": 1,
  "post_id": 1,
  "created_at": "2024-04-17T10:35:00",
  "updated_at": "2024-04-17T10:35:00"
}
```

#### Get Post Comments
```
GET /posts/{post_id}/comments?skip=0&limit=20
```
Get all comments on a specific post

#### Get Comment Details
```
GET /posts/{post_id}/comments/{comment_id}
```
Get a specific comment with author information

#### Update Comment
```
PUT /posts/{post_id}/comments/{comment_id}
Authorization: Bearer {token}
```
Update a comment (only author can update)

**Request body:**
```json
{
  "content": "Updated comment text"
}
```

#### Delete Comment
```
DELETE /posts/{post_id}/comments/{comment_id}
Authorization: Bearer {token}
```
Delete a comment (author or post owner can delete)

**Response:** `204 No Content`

### Logging Endpoints

#### Get User Logs
```
GET /users/logs?user_id=1&action=user_login&skip=0&limit=50
Authorization: Bearer {token}
```
Get user action logs. Regular users can only see their own logs, admins can see all logs.

**Query parameters:**
- `user_id` (integer, optional): Filter by user ID (admin only)
- `action` (string, optional): Filter by action type (e.g., "user_login", "create_post")
- `skip` (integer): Pagination offset (default: 0)
- `limit` (integer): Maximum results (default: 50, max: 200)

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "user_id": 1,
    "action": "user_login",
    "details": "User john_doe logged in",
    "ip_address": "192.168.1.100",
    "user_agent": "Mozilla/5.0...",
    "created_at": "2024-04-17T10:30:00"
  }
]
```

#### Admin: List Users
```
GET /users/admin/users?skip=0&limit=10
Authorization: Bearer {token}
```
List all users (admin only). This action is logged for security auditing.

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "is_active": true,
    "created_at": "2024-04-17T10:30:00"
  }
]
```

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. After logging in:

1. Receive an `access_token` from `/users/login`
2. Include it in subsequent requests as: `Authorization: Bearer {token}`
3. Token expires after 30 minutes (configurable in `.env`)

Example:
```bash
curl -H "Authorization: Bearer YOUR_TOKEN_HERE" http://localhost:8000/users/me
```

## Error Responses

The API returns consistent error responses:

```json
{
  "detail": "Error message describing what went wrong"
}
```

Common HTTP status codes:
- `200 OK` - Successful request
- `201 Created` - Resource successfully created
- `204 No Content` - Successful deletion
- `400 Bad Request` - Invalid input data
- `401 Unauthorized` - Missing or invalid authentication
- `403 Forbidden` - Access denied (e.g., editing someone else's post)
- `404 Not Found` - Resource not found
- `422 Unprocessable Entity` - Validation error

## Running Tests

Run the integration tests:

```bash
pytest test_integration.py -v
```

Test coverage includes:
- User registration and authentication
- CRUD operations for posts and comments
- Authorization checks (only authors can modify)
- Search functionality
- Error handling and validation

## Project Structure

```
fastapi-blog-api/
├── main.py                 # Main FastAPI application
├── database.py            # Database configuration and session
├── models.py              # SQLAlchemy models (User, BlogPost, Comment, UserActionLog)
├── schemas.py             # Pydantic request/response schemas
├── auth.py                # Authentication utilities (JWT, password hashing)
├── crud.py                # Database CRUD operations
├── logging_service.py     # User action logging service
├── routes/
│   ├── users.py           # User registration, login, and logging endpoints
│   ├── posts.py           # Blog post CRUD endpoints
│   └── comments.py        # Comment endpoints
├── test_integration.py    # Integration tests
├── test_logging.py        # Simple logging system test
├── LOGGING_SYSTEM.md      # Detailed logging system documentation
├── requirements.txt       # Python dependencies
└── .env.example          # Environment variables template
```

## Configuration

Edit `.env` to customize:

```env
# Database
DATABASE_URL=sqlite:///./blog.db

# Security
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### Using PostgreSQL

To use PostgreSQL instead of SQLite:

1. Install psycopg2: `pip install psycopg2-binary`
2. Update DATABASE_URL in `.env`:
```env
DATABASE_URL=postgresql://user:password@localhost/blog_db
```

## Usage Examples

### Complete Workflow Example

```bash
# 1. Register a new user
curl -X POST http://localhost:8000/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "blogger",
    "email": "blogger@example.com",
    "password": "secure123"
  }'

# 2. Login to get token
TOKEN=$(curl -X POST http://localhost:8000/users/login \
  -H "Content-Type: application/json" \
  -d '{"username": "blogger", "password": "secure123"}' \
  | jq -r '.access_token')

# 3. Create a blog post
curl -X POST http://localhost:8000/posts \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My First Post",
    "content": "This is my first blog post with detailed content",
    "is_published": true
  }'

# 4. List all posts
curl http://localhost:8000/posts

# 5. Search posts
curl "http://localhost:8000/posts/search?q=first"

# 6. Get post details
curl http://localhost:8000/posts/1

# 7. Add a comment
curl -X POST http://localhost:8000/posts/1/comments \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content": "Great post!"}'

# 8. Get comments
curl http://localhost:8000/posts/1/comments
```

## Performance Considerations

- Database queries are indexed on frequently searched fields (username, email, post title)
- Pagination is enforced on list endpoints to prevent memory issues
- SQLite is suitable for development; use PostgreSQL for production
- Consider adding caching for frequently accessed posts

## Security Considerations

- **Passwords**: Hashed using bcrypt (never stored in plain text)
- **Tokens**: JWT tokens with expiration (default: 30 minutes)
- **Validation**: All inputs validated using Pydantic models
- **Authorization**: Users can only modify their own posts and comments
- **CORS**: Currently allows all origins (restrict in production)

**For Production:**
1. Change SECRET_KEY to a strong random value
2. Set database connection string to production database
3. Configure CORS to allow only trusted domains
4. Use HTTPS/SSL
5. Add rate limiting
6. Add request logging and monitoring

## Dependencies

- **FastAPI**: Modern web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI
- **SQLAlchemy**: ORM for database operations
- **Pydantic**: Data validation using Python type hints
- **python-jose**: JWT token handling
- **passlib**: Password hashing utilities
- **pytest**: Testing framework
- **httpx**: HTTP client for testing

## License

MIT License - feel free to use this project for learning and development.

## Support

For issues or questions:
1. Check the API documentation at `/docs`
2. Review the code comments for implementation details
3. Check test cases for usage examples
4. Refer to FastAPI documentation: https://fastapi.tiangolo.com/
