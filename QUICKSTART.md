# Quick Start Guide

Get the FastAPI Blog API running in minutes!

## 30-Second Setup

```bash
# 1. Navigate to project
cd fastapi-blog-api

# 2. Create virtual environment
python -m venv venv

# 3. Activate it (Windows)
venv\Scripts\activate
# Or (macOS/Linux)
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the server
uvicorn main:app --reload
```

Visit: **http://localhost:8000/docs**

## First Steps

### 1. Register a User

Open **http://localhost:8000/docs** and find the `POST /users/register` endpoint.

Click "Try it out" and enter:
```json
{
  "username": "yourname",
  "email": "your@email.com",
  "password": "securepassword123"
}
```

Click "Execute"

### 2. Login

Find `POST /users/login` and enter your credentials:
```json
{
  "username": "yourname",
  "password": "securepassword123"
}
```

Copy the `access_token` from the response.

### 3. Authorize

Click the "Authorize" button at the top of the docs page.

Paste your token in the format: `Bearer YOUR_TOKEN_HERE`

Click "Authorize" and "Close"

### 4. Create a Blog Post

Find `POST /posts` and click "Try it out":
```json
{
  "title": "My First Blog Post",
  "content": "This is the content of my first blog post. It needs to be at least 10 characters long.",
  "is_published": true
}
```

### 5. List All Posts

Find `GET /posts` and click "Execute"

### 6. Search Posts

Find `GET /posts/search` and enter a search term in the query parameter:
```
q: first
```

### 7. Add a Comment

Find `POST /posts/{post_id}/comments` and enter:
- `post_id`: 1 (or the ID of your post)
- Body:
```json
{
  "content": "Great post!"
}
```

### 8. View Comments

Find `GET /posts/{post_id}/comments` with `post_id: 1`

## Common Tasks

### Get Full Post Details
```
GET /posts/1
```
Returns post with author info and all comments

### Update Your Post
```
PUT /posts/1
```
Change title, content, or publication status

### Delete Your Post
```
DELETE /posts/1
```

### Update a Comment
```
PUT /posts/1/comments/1
```
Only you (the comment author) can update

### Delete a Comment
```
DELETE /posts/1/comments/1
```
You or the post author can delete

### Search Full-Text
```
GET /posts/search?q=fastapi&limit=20
```

### Get Posts by Author
```
GET /posts/user/1
```

## Using with cURL

```bash
# Register
curl -X POST http://localhost:8000/users/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user","email":"user@test.com","password":"pass123"}'

# Login
curl -X POST http://localhost:8000/users/login \
  -H "Content-Type: application/json" \
  -d '{"username":"user","password":"pass123"}'

# Copy token from response, then:

# Create post (replace TOKEN)
curl -X POST http://localhost:8000/posts \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Hello","content":"Hello World with enough content"}'

# List posts
curl http://localhost:8000/posts

# Search
curl "http://localhost:8000/posts/search?q=hello"
```

## Troubleshooting

### Port Already in Use
```bash
# Use different port
uvicorn main:app --reload --port 8001
```

### Database Already Exists
```bash
# Delete and recreate
rm blog.db
```

### Import Errors
Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Token Not Working
- Tokens expire after 30 minutes
- Re-login to get a new token
- Include `Bearer ` before the token

## File Structure

```
fastapi-blog-api/
├── main.py              ← Start here
├── database.py          ← Database setup
├── models.py            ← Data models
├── schemas.py           ← Validation schemas
├── auth.py              ← Authentication
├── crud.py              ← Database operations
├── routes/
│   ├── users.py         ← Auth endpoints
│   ├── posts.py         ← Post endpoints
│   └── comments.py      ← Comment endpoints
└── README.md            ← Full documentation
```

## Next Steps

1. **Read the full README.md** for complete API documentation
2. **Run tests**: `pytest test_integration.py -v`
3. **Explore endpoints** in http://localhost:8000/docs
4. **Check error handling** by trying invalid inputs
5. **Try authorization** by attempting to edit others' posts (should fail)

## API Base URL

- Development: `http://localhost:8000`
- Production: Configure with your domain

## API Documentation

Two documentation styles available:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Performance Tips

- Use `limit` parameter to control pagination
- Search is indexed on post title and content
- Comments load with their author information
- Database uses SQLite (fast for development)

## Key Concepts

1. **Authentication**: Register → Login → Get Token → Use Token
2. **Authorization**: Only authors can modify their own posts/comments
3. **REST**: GET (read), POST (create), PUT (update), DELETE (remove)
4. **Pagination**: Use `skip` and `limit` for large datasets
5. **Search**: Full-text search on post title and content

Happy blogging! 🚀
