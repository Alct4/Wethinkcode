"""
Comment endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import User
from schemas import CommentCreate, CommentUpdate, CommentResponse, CommentDetail
from crud import (
    get_blog_post,
    create_comment,
    get_comment,
    get_post_comments,
    update_comment,
    delete_comment
)
from auth import get_current_active_user
from logging_service import get_logging_service, LoggingService

router = APIRouter(
    prefix="/posts/{post_id}/comments",
    tags=["comments"]
)

@router.post("", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
async def create_post_comment(
    post_id: int,
    comment: CommentCreate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    logging_service: LoggingService = Depends(get_logging_service)
):
    """
    Create a comment on a blog post
    
    Requires authentication. Comment is associated with current user as author.
    
    - **post_id**: ID of the blog post
    - **content**: Comment content (1-1000 characters)
    """
    # Verify post exists
    post = get_blog_post(db, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    db_comment = create_comment(db, comment, post_id, current_user.id)
    
    # Log the comment creation
    await logging_service.log_user_action(
        user=current_user,
        action="create_comment",
        details=f"Created comment on post '{post.title}' (Comment ID: {db_comment.id})",
        request=request
    )
    
    return db_comment

@router.get("", response_model=List[CommentResponse])
async def get_post_comments_list(
    post_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get all comments on a blog post
    
    - **post_id**: ID of the blog post
    - **skip**: Number of comments to skip
    - **limit**: Maximum comments to return
    """
    # Verify post exists
    post = get_blog_post(db, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    comments = get_post_comments(db, post_id, skip=skip, limit=limit)
    return comments

@router.get("/{comment_id}", response_model=CommentDetail)
async def get_post_comment(
    post_id: int,
    comment_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific comment with author details
    
    - **post_id**: ID of the blog post
    - **comment_id**: ID of the comment
    """
    # Verify post exists
    post = get_blog_post(db, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    comment = get_comment(db, comment_id)
    if not comment or comment.post_id != post_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    return comment

@router.put("/{comment_id}", response_model=CommentResponse)
async def update_post_comment(
    post_id: int,
    comment_id: int,
    comment_update: CommentUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update a comment (only the author can update)
    
    - **post_id**: ID of the blog post
    - **comment_id**: ID of the comment
    - **content**: New comment content
    """
    # Verify post exists
    post = get_blog_post(db, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Verify comment exists and belongs to post
    db_comment = get_comment(db, comment_id)
    if not db_comment or db_comment.post_id != post_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    
    updated_comment = update_comment(db, comment_id, comment_update, current_user.id)
    if not updated_comment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own comments"
        )
    return updated_comment

@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post_comment(
    post_id: int,
    comment_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a comment (author of comment or post can delete)
    
    - **post_id**: ID of the blog post
    - **comment_id**: ID of the comment
    """
    # Verify post exists
    post = get_blog_post(db, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Verify comment exists and belongs to post
    db_comment = get_comment(db, comment_id)
    if not db_comment or db_comment.post_id != post_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    
    success = delete_comment(db, comment_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own comments or comments on your posts"
        )
    return None
