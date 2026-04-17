"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List

# ============= USER SCHEMAS =============

class UserRegister(BaseModel):
    """Schema for user registration"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)

class UserLogin(BaseModel):
    """Schema for user login"""
    username: str
    password: str

class UserResponse(BaseModel):
    """Schema for user response"""
    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserWithPosts(UserResponse):
    """Schema for user with their posts"""
    posts: List["BlogPostResponse"] = []

# ============= BLOG POST SCHEMAS =============

class BlogPostCreate(BaseModel):
    """Schema for creating a blog post"""
    title: str = Field(..., min_length=3, max_length=200)
    content: str = Field(..., min_length=10)
    is_published: bool = True

class BlogPostUpdate(BaseModel):
    """Schema for updating a blog post"""
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    content: Optional[str] = Field(None, min_length=10)
    is_published: Optional[bool] = None

class BlogPostResponse(BaseModel):
    """Schema for blog post response"""
    id: int
    title: str
    content: str
    author_id: int
    created_at: datetime
    updated_at: datetime
    is_published: bool
    
    class Config:
        from_attributes = True

class BlogPostDetail(BlogPostResponse):
    """Schema for detailed blog post with author info"""
    author: UserResponse
    comments: List["CommentResponse"] = []

# ============= COMMENT SCHEMAS =============

class CommentCreate(BaseModel):
    """Schema for creating a comment"""
    content: str = Field(..., min_length=1, max_length=1000)

class CommentUpdate(BaseModel):
    """Schema for updating a comment"""
    content: str = Field(..., min_length=1, max_length=1000)

class CommentResponse(BaseModel):
    """Schema for comment response"""
    id: int
    content: str
    author_id: int
    post_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class CommentDetail(CommentResponse):
    """Schema for detailed comment with author info"""
    author: UserResponse

# ============= TOKEN SCHEMAS =============

class Token(BaseModel):
    """Schema for authentication token response"""
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    """Schema for token data"""
    username: Optional[str] = None

# Update forward references
BlogPostResponse.update_forward_refs()
BlogPostDetail.update_forward_refs()
UserWithPosts.update_forward_refs()
CommentDetail.update_forward_refs()
