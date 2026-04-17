"""
Logging service for user actions
"""
from sqlalchemy.orm import Session
from fastapi import Request, Depends
from crud import create_user_action_log, get_user_action_logs, get_recent_user_logs
from models import User
from database import get_db

class LoggingService:
    """Service for logging user actions"""

    def __init__(self, db: Session):
        self.db = db

    async def log_user_action(
        self,
        user: User,
        action: str,
        details: str | None = None,
        request: Request | None = None
    ) -> None:
        """Log a user action"""
        ip_address = None
        user_agent = None

        if request:
            # Get client IP address
            ip_address = request.client.host if request.client else None
            # Get user agent
            user_agent = request.headers.get("user-agent")

        create_user_action_log(
            db=self.db,
            user_id=user.id,
            action=action,
            details=details,
            ip_address=ip_address,
            user_agent=user_agent
        )

    def get_user_logs(self, user_id: int | None = None, action: str | None = None, skip: int = 0, limit: int = 100):
        """Get user action logs"""
        return get_user_action_logs(self.db, user_id=user_id, action=action, skip=skip, limit=limit)

    def get_recent_logs_for_user(self, user_id: int, limit: int = 10):
        """Get recent logs for a specific user"""
        return get_recent_user_logs(self.db, user_id, limit=limit)

# Dependency to get logging service
def get_logging_service(db: Session = Depends(get_db)) -> LoggingService:
    """Dependency to get logging service"""
    return LoggingService(db)