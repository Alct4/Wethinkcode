"""
Integration tests for blog API
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import get_db, Base

# Setup test database
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

# ============= FIXTURES =============

@pytest.fixture(autouse=True)
def reset_db():
    """Reset database before each test"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield

@pytest.fixture
def test_user():
    """Create a test user and return credentials"""
    response = client.post(
        "/users/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123"
        }
    )
    assert response.status_code == 201
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpass123"
    }

@pytest.fixture
def test_token(test_user):
    """Get authentication token for test user"""
    response = client.post(
        "/users/login",
        json={
            "username": test_user["username"],
            "password": test_user["password"]
        }
    )
    assert response.status_code == 200
    return response.json()["access_token"]

@pytest.fixture
def auth_headers(test_token):
    """Return authorization headers with token"""
    return {"Authorization": f"Bearer {test_token}"}

# ============= USER TESTS =============

def test_register_user():
    """Test user registration"""
    response = client.post(
        "/users/register",
        json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "newuser@example.com"
    assert "hashed_password" not in data

def test_register_duplicate_username(test_user):
    """Test registration with duplicate username"""
    response = client.post(
        "/users/register",
        json={
            "username": test_user["username"],
            "email": "different@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]

def test_register_invalid_email():
    """Test registration with invalid email"""
    response = client.post(
        "/users/register",
        json={
            "username": "user",
            "email": "invalid-email",
            "password": "password123"
        }
    )
    assert response.status_code == 422

def test_register_short_password():
    """Test registration with short password"""
    response = client.post(
        "/users/register",
        json={
            "username": "user",
            "email": "user@example.com",
            "password": "short"
        }
    )
    assert response.status_code == 422

def test_login_success(test_user):
    """Test successful login"""
    response = client.post(
        "/users/login",
        json={
            "username": test_user["username"],
            "password": test_user["password"]
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_wrong_password(test_user):
    """Test login with wrong password"""
    response = client.post(
        "/users/login",
        json={
            "username": test_user["username"],
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401

def test_get_current_user(auth_headers):
    """Test getting current user info"""
    response = client.get("/users/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"

def test_get_current_user_no_token():
    """Test getting current user without token"""
    response = client.get("/users/me")
    assert response.status_code == 403

# ============= BLOG POST TESTS =============

def test_create_post(auth_headers):
    """Test creating a blog post"""
    response = client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "My First Post",
            "content": "This is the content of my first blog post",
            "is_published": True
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "My First Post"
    assert data["content"] == "This is the content of my first blog post"
    assert data["is_published"] is True

def test_create_post_without_auth():
    """Test creating post without authentication"""
    response = client.post(
        "/posts",
        json={
            "title": "My First Post",
            "content": "This is the content of my first blog post"
        }
    )
    assert response.status_code == 403

def test_create_post_invalid_title(auth_headers):
    """Test creating post with invalid title"""
    response = client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "ab",  # Too short
            "content": "This is the content of my first blog post"
        }
    )
    assert response.status_code == 422

def test_list_posts(auth_headers):
    """Test listing blog posts"""
    # Create two posts
    client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Post 1",
            "content": "Content for post 1 with enough characters"
        }
    )
    client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Post 2",
            "content": "Content for post 2 with enough characters"
        }
    )
    
    response = client.get("/posts")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "Post 1"
    assert data[1]["title"] == "Post 2"

def test_get_post(auth_headers):
    """Test getting a specific post"""
    # Create post
    create_response = client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Test Post",
            "content": "Content for test post with enough characters"
        }
    )
    post_id = create_response.json()["id"]
    
    # Get post
    response = client.get(f"/posts/{post_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Post"

def test_get_nonexistent_post():
    """Test getting nonexistent post"""
    response = client.get("/posts/999")
    assert response.status_code == 404

def test_update_post(auth_headers):
    """Test updating a post"""
    # Create post
    create_response = client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Original Title",
            "content": "Original content with enough characters"
        }
    )
    post_id = create_response.json()["id"]
    
    # Update post
    response = client.put(
        f"/posts/{post_id}",
        headers=auth_headers,
        json={
            "title": "Updated Title",
            "content": "Updated content with enough characters"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"

def test_update_post_not_author(auth_headers):
    """Test updating post by non-author"""
    # Create post by test user
    create_response = client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Original Title",
            "content": "Original content with enough characters"
        }
    )
    post_id = create_response.json()["id"]
    
    # Create another user and try to update
    client.post(
        "/users/register",
        json={
            "username": "otheruser",
            "email": "other@example.com",
            "password": "password123"
        }
    )
    other_token_response = client.post(
        "/users/login",
        json={
            "username": "otheruser",
            "password": "password123"
        }
    )
    other_headers = {"Authorization": f"Bearer {other_token_response.json()['access_token']}"}
    
    # Try to update
    response = client.put(
        f"/posts/{post_id}",
        headers=other_headers,
        json={"title": "Hacked Title"}
    )
    assert response.status_code == 403

def test_delete_post(auth_headers):
    """Test deleting a post"""
    # Create post
    create_response = client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "To Delete",
            "content": "This post will be deleted with enough characters"
        }
    )
    post_id = create_response.json()["id"]
    
    # Delete post
    response = client.delete(f"/posts/{post_id}", headers=auth_headers)
    assert response.status_code == 204
    
    # Verify deletion
    response = client.get(f"/posts/{post_id}")
    assert response.status_code == 404

def test_search_posts(auth_headers):
    """Test searching blog posts"""
    # Create posts
    client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Python Tips and Tricks",
            "content": "Learn Python programming with these tips"
        }
    )
    client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "JavaScript Basics",
            "content": "Introduction to JavaScript programming"
        }
    )
    client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Python Advanced Concepts",
            "content": "Deep dive into Python advanced topics"
        }
    )
    
    # Search for Python posts
    response = client.get("/posts/search?q=Python")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all("Python" in post["title"] for post in data)

# ============= COMMENT TESTS =============

def test_create_comment(auth_headers):
    """Test creating a comment"""
    # Create post
    post_response = client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Post with Comments",
            "content": "This post will have comments added to it"
        }
    )
    post_id = post_response.json()["id"]
    
    # Create comment
    response = client.post(
        f"/posts/{post_id}/comments",
        headers=auth_headers,
        json={
            "content": "Great post!"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "Great post!"
    assert data["post_id"] == post_id

def test_create_comment_on_nonexistent_post(auth_headers):
    """Test creating comment on nonexistent post"""
    response = client.post(
        "/posts/999/comments",
        headers=auth_headers,
        json={"content": "Comment"}
    )
    assert response.status_code == 404

def test_get_post_comments(auth_headers):
    """Test getting comments on a post"""
    # Create post
    post_response = client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Post with Comments",
            "content": "This post will have comments"
        }
    )
    post_id = post_response.json()["id"]
    
    # Create multiple comments
    client.post(
        f"/posts/{post_id}/comments",
        headers=auth_headers,
        json={"content": "Comment 1"}
    )
    client.post(
        f"/posts/{post_id}/comments",
        headers=auth_headers,
        json={"content": "Comment 2"}
    )
    
    # Get comments
    response = client.get(f"/posts/{post_id}/comments")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

def test_update_comment(auth_headers):
    """Test updating a comment"""
    # Create post and comment
    post_response = client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Post",
            "content": "Post content with enough characters"
        }
    )
    post_id = post_response.json()["id"]
    
    comment_response = client.post(
        f"/posts/{post_id}/comments",
        headers=auth_headers,
        json={"content": "Original comment"}
    )
    comment_id = comment_response.json()["id"]
    
    # Update comment
    response = client.put(
        f"/posts/{post_id}/comments/{comment_id}",
        headers=auth_headers,
        json={"content": "Updated comment"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "Updated comment"

def test_delete_comment(auth_headers):
    """Test deleting a comment"""
    # Create post and comment
    post_response = client.post(
        "/posts",
        headers=auth_headers,
        json={
            "title": "Post",
            "content": "Post content with enough characters"
        }
    )
    post_id = post_response.json()["id"]
    
    comment_response = client.post(
        f"/posts/{post_id}/comments",
        headers=auth_headers,
        json={"content": "Comment to delete"}
    )
    comment_id = comment_response.json()["id"]
    
    # Delete comment
    response = client.delete(
        f"/posts/{post_id}/comments/{comment_id}",
        headers=auth_headers
    )
    assert response.status_code == 204
    
    # Verify deletion
    response = client.get(f"/posts/{post_id}/comments/{comment_id}")
    assert response.status_code == 404

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
