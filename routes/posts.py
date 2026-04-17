"""
Blog post CRUD endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import User
from schemas import (
    BlogPostCreate,
    BlogPostUpdate,
    BlogPostResponse,
    BlogPostDetail
)
from crud import (
    create_blog_post,
    get_blog_post,
    get_blog_posts,
    get_user_blog_posts,
    update_blog_post,
    delete_blog_post,
    search_blog_posts
)
from auth import get_current_active_user
from logging_service import get_logging_service, LoggingService

router = APIRouter(
    prefix="/posts",
    tags=["posts"]
)

@router.post("", response_model=BlogPostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    post: BlogPostCreate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    logging_service: LoggingService = Depends(get_logging_service)
):
    """
    Create a new blog post
    
    Requires authentication. Post is associated with current user as author.
    
    - **title**: Post title (3-200 characters)
    - **content**: Post content (minimum 10 characters)
    - **is_published**: Whether post is publicly visible
    """
    db_post = create_blog_post(db, post, current_user.id)
    
    # Log the post creation
    await logging_service.log_user_action(
        user=current_user,
        action="create_post",
        details=f"Created post '{post.title}' (ID: {db_post.id})",
        request=request
    )
    
    return db_post

@router.get("", response_model=List[BlogPostResponse])
async def list_posts(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get all published blog posts with pagination
    
    - **skip**: Number of posts to skip (default: 0)
    - **limit**: Maximum posts to return (default: 10, max: 100)
    """
    posts = get_blog_posts(db, skip=skip, limit=limit)
    return posts

@router.get("/search", response_model=List[BlogPostResponse])
async def search_posts(
    q: str = Query(..., min_length=1, description="Search query"),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Search blog posts by title or content
    
    - **q**: Search query (searches in title and content)
    - **skip**: Number of results to skip
    - **limit**: Maximum results to return
    """
    posts = search_blog_posts(db, q, skip=skip, limit=limit)
    return posts

@router.get("/user/{user_id}", response_model=List[BlogPostResponse])
async def get_user_posts(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get all blog posts by a specific user
    
    - **user_id**: ID of the author
    - **skip**: Number of posts to skip
    - **limit**: Maximum posts to return
    """
    posts = get_user_blog_posts(db, user_id, skip=skip, limit=limit)
    if not posts and skip == 0:
        # User might not exist, but we still return empty list for consistency
        pass
    return posts

@router.get("/{post_id}", response_model=BlogPostDetail)
async def get_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific blog post with details and comments
    
    - **post_id**: ID of the blog post
    """
    post = get_blog_post(db, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    if not post.is_published:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    return post

@router.put("/{post_id}", response_model=BlogPostResponse)
async def update_post(
    post_id: int,
    post_update: BlogPostUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update a blog post (only the author can update)
    
    - **post_id**: ID of the blog post
    - **title**: New title (optional)
    - **content**: New content (optional)
    - **is_published**: Publish status (optional)
    """
    db_post = update_blog_post(db, post_id, post_update, current_user.id)
    if not db_post:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own posts"
        )
    return db_post

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a blog post (only the author can delete)
    
    - **post_id**: ID of the blog post
    """
    success = delete_blog_post(db, post_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own posts"
        )
    return None
