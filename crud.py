"""
CRUD operations for database models
"""
from sqlalchemy.orm import Session
from sqlalchemy import or_
from models import User, BlogPost, Comment, UserActionLog

# ============= USER CRUD =============

def create_user(db: Session, user: UserRegister) -> User:
    """Create a new user"""
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password)
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_username(db: Session, username: str) -> User | None:
    """Get user by username"""
    return db.query(User).filter(User.username == username).first()

def get_user_by_id(db: Session, user_id: int) -> User | None:
    """Get user by ID"""
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_email(db: Session, email: str) -> User | None:
    """Get user by email"""
    return db.query(User).filter(User.email == email).first()

def authenticate_user(db: Session, username: str, password: str) -> User | None:
    """Authenticate user by username and password"""
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

# ============= BLOG POST CRUD =============

def create_blog_post(db: Session, post: BlogPostCreate, author_id: int) -> BlogPost:
    """Create a new blog post"""
    db_post = BlogPost(
        title=post.title,
        content=post.content,
        author_id=author_id,
        is_published=post.is_published
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

def get_blog_post(db: Session, post_id: int) -> BlogPost | None:
    """Get a blog post by ID"""
    return db.query(BlogPost).filter(BlogPost.id == post_id).first()

def get_blog_posts(db: Session, skip: int = 0, limit: int = 10) -> list[BlogPost]:
    """Get all published blog posts with pagination"""
    return db.query(BlogPost).filter(
        BlogPost.is_published == True
    ).offset(skip).limit(limit).all()

def get_user_blog_posts(db: Session, author_id: int, skip: int = 0, limit: int = 10) -> list[BlogPost]:
    """Get all blog posts by a specific author"""
    return db.query(BlogPost).filter(
        BlogPost.author_id == author_id
    ).offset(skip).limit(limit).all()

def update_blog_post(
    db: Session,
    post_id: int,
    post_update: BlogPostUpdate,
    author_id: int
) -> BlogPost | None:
    """Update a blog post (only by author)"""
    db_post = db.query(BlogPost).filter(BlogPost.id == post_id).first()
    if not db_post or db_post.author_id != author_id:
        return None
    
    if post_update.title is not None:
        db_post.title = post_update.title
    if post_update.content is not None:
        db_post.content = post_update.content
    if post_update.is_published is not None:
        db_post.is_published = post_update.is_published
    
    db.commit()
    db.refresh(db_post)
    return db_post

def delete_blog_post(db: Session, post_id: int, author_id: int) -> bool:
    """Delete a blog post (only by author)"""
    db_post = db.query(BlogPost).filter(BlogPost.id == post_id).first()
    if not db_post or db_post.author_id != author_id:
        return False
    
    db.delete(db_post)
    db.commit()
    return True

def search_blog_posts(db: Session, query: str, skip: int = 0, limit: int = 10) -> list[BlogPost]:
    """Search blog posts by title or content"""
    search_term = f"%{query}%"
    return db.query(BlogPost).filter(
        BlogPost.is_published == True,
        or_(
            BlogPost.title.ilike(search_term),
            BlogPost.content.ilike(search_term)
        )
    ).offset(skip).limit(limit).all()

# ============= COMMENT CRUD =============

def create_comment(
    db: Session,
    comment: CommentCreate,
    post_id: int,
    author_id: int
) -> Comment | None:
    """Create a comment on a blog post"""
    # Verify post exists
    post = get_blog_post(db, post_id)
    if not post:
        return None
    
    db_comment = Comment(
        content=comment.content,
        post_id=post_id,
        author_id=author_id
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment

def get_comment(db: Session, comment_id: int) -> Comment | None:
    """Get a comment by ID"""
    return db.query(Comment).filter(Comment.id == comment_id).first()

def get_post_comments(db: Session, post_id: int, skip: int = 0, limit: int = 10) -> list[Comment]:
    """Get all comments on a blog post"""
    return db.query(Comment).filter(
        Comment.post_id == post_id
    ).order_by(Comment.created_at.desc()).offset(skip).limit(limit).all()

def update_comment(
    db: Session,
    comment_id: int,
    comment_update: CommentUpdate,
    author_id: int
) -> Comment | None:
    """Update a comment (only by author)"""
    db_comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not db_comment or db_comment.author_id != author_id:
        return None
    
    db_comment.content = comment_update.content
    db.commit()
    db.refresh(db_comment)
    return db_comment

def delete_comment(db: Session, comment_id: int, author_id: int) -> bool:
    """Delete a comment (only by author or post author)"""
    db_comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not db_comment:
        return False
    
    # Check if user is comment author or post author
    if db_comment.author_id != author_id and db_comment.post.author_id != author_id:
        return False
    
    db.delete(db_comment)
    db.commit()
    return True

# ============= LOGGING CRUD =============

def create_user_action_log(
    db: Session,
    user_id: int,
    action: str,
    details: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> UserActionLog:
    """Create a user action log entry"""
    db_log = UserActionLog(
        user_id=user_id,
        action=action,
        details=details,
        ip_address=ip_address,
        user_agent=user_agent
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

def get_user_action_logs(
    db: Session,
    user_id: int | None = None,
    action: str | None = None,
    skip: int = 0,
    limit: int = 100
) -> list[UserActionLog]:
    """Get user action logs with optional filtering"""
    query = db.query(UserActionLog)
    if user_id:
        query = query.filter(UserActionLog.user_id == user_id)
    if action:
        query = query.filter(UserActionLog.action == action)
    
    return query.order_by(UserActionLog.created_at.desc()).offset(skip).limit(limit).all()

def get_recent_user_logs(db: Session, user_id: int, limit: int = 10) -> list[UserActionLog]:
    """Get recent logs for a specific user"""
    return db.query(UserActionLog).filter(
        UserActionLog.user_id == user_id
    ).order_by(UserActionLog.created_at.desc()).limit(limit).all()
