# User Action Logging System

## Overview

The FastAPI blog API now includes a comprehensive user action logging system that tracks important user activities such as logins, admin actions, post creation, and comment creation. This system follows the same architectural patterns used throughout the application (Repository pattern, Dependency Injection, Service Layer).

## Architecture

### Database Model
- **UserActionLog**: SQLAlchemy model that stores user actions
  - `user_id`: Foreign key to User table
  - `action`: String identifier for the action type
  - `details`: Optional detailed description of the action
  - `ip_address`: Client IP address (if available)
  - `user_agent`: Browser/client user agent string
  - `created_at`: Timestamp of when the action occurred

### Components

#### 1. Repository Layer (crud.py)
- `create_user_action_log()`: Creates a new log entry
- `get_user_action_logs()`: Retrieves logs with optional filtering
- `get_recent_user_logs()`: Gets recent logs for a specific user

#### 2. Service Layer (logging_service.py)
- `LoggingService` class: Handles business logic for logging
- `log_user_action()`: Async method to log user actions with request context
- `get_user_logs()`: Retrieve logs with filtering options
- `get_recent_logs_for_user()`: Get recent logs for a user

#### 3. Dependency Injection
- `get_logging_service()`: FastAPI dependency that provides LoggingService instance

## Logged Actions

The system currently logs the following user actions:

### Authentication
- `user_login`: When a user successfully logs in
- `user_register`: When a user registers (future enhancement)

### Content Creation
- `create_post`: When a user creates a blog post
- `create_comment`: When a user creates a comment

### Administrative Actions
- `admin_list_users`: When an admin lists all users

## API Endpoints

### GET /users/logs
Retrieves user action logs. Regular users can only see their own logs, admins can see all logs.

**Query Parameters:**
- `user_id` (optional): Filter by specific user ID (admin only)
- `action` (optional): Filter by action type
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Maximum results (default: 50, max: 200)

**Response:** Array of log entries with user info, action details, and timestamps

### GET /users/admin/users
Admin-only endpoint to list all users. Requires admin privileges and logs the action.

## Usage Examples

### Logging in Route Handlers
```python
@router.post("/login")
async def login(
    request: Request,
    # ... other dependencies
    logging_service: LoggingService = Depends(get_logging_service)
):
    # Authenticate user
    # ...

    # Log the successful login
    await logging_service.log_user_action(
        user=current_user,
        action="user_login",
        details=f"User {current_user.username} logged in",
        request=request
    )

    return {"access_token": token, "token_type": "bearer"}
```

### Retrieving Logs
```python
# Get all logs for current user
logs = logging_service.get_user_logs(user_id=current_user.id)

# Get recent logs for a user
recent_logs = logging_service.get_recent_logs_for_user(user_id, limit=5)

# Get logs by action type
login_logs = logging_service.get_user_logs(action="user_login")
```

## Security Considerations

- **IP Address Logging**: Client IP addresses are logged for security auditing
- **User Agent Tracking**: Browser/client information is stored for forensics
- **Permission Checks**: Regular users can only access their own logs
- **Admin Oversight**: Admins can view all logs for system monitoring

## Future Enhancements

Potential additions to the logging system:
- Failed login attempts
- Password changes
- Account deletions
- Post/comment edits and deletions
- Rate limiting violations
- API usage metrics
- Log retention policies
- Log export functionality

## Database Schema

```sql
CREATE TABLE user_action_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    action VARCHAR NOT NULL,
    details TEXT,
    ip_address VARCHAR,
    user_agent TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
```