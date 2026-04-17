# Admin Endpoint Request Flow

This document traces the full request flow for the `/admin/users/` endpoint in the provided FastAPI code snippet.

## Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Uvicorn
    participant FastAPI
    participant TimingMiddleware
    participant get_db
    participant oauth2_scheme
    participant get_current_user
    participant UserRepository
    participant RequiresRoleWrapper
    participant list_users
    participant Database
    participant Response

    Client->>Uvicorn: GET /admin/users/ + Authorization: Bearer <token>
    Uvicorn->>FastAPI: pass request
    FastAPI->>TimingMiddleware: invoke middleware
    TimingMiddleware->>TimingMiddleware: record start time
    TimingMiddleware->>FastAPI: call_next(request)
    FastAPI->>RequiresRoleWrapper: resolve endpoint wrapper
    RequiresRoleWrapper->>get_current_user: Depends(get_current_user)
    get_current_user->>oauth2_scheme: Depends(oauth2_scheme)
    oauth2_scheme-->>get_current_user: token
    get_current_user->>get_db: Depends(get_db)
    get_db->>Database: open AsyncSession
    get_db-->>get_current_user: session
    get_current_user->>jwt: decode token
    jwt-->>get_current_user: payload
    get_current_user->>UserRepository: get_by_username(db, username)
    UserRepository->>Database: SELECT user WHERE username=...
    Database-->>UserRepository: user row
    UserRepository-->>get_current_user: User instance
    get_current_user-->>RequiresRoleWrapper: current_user
    RequiresRoleWrapper->>RequiresRoleWrapper: check is_superuser
    alt user is admin
        RequiresRoleWrapper->>list_users: call endpoint
        list_users->>UserRepository: list(db, skip, limit)
        UserRepository->>Database: SELECT users
        Database-->>UserRepository: user list
        UserRepository-->>list_users: users
        list_users-->>TimingMiddleware: response body
    else not admin
        RequiresRoleWrapper-->>TimingMiddleware: raise 403 Forbidden
    end
    TimingMiddleware->>TimingMiddleware: calculate process_time
    TimingMiddleware->>Response: set X-Process-Time header
    TimingMiddleware-->>FastAPI: return response
    FastAPI-->>Uvicorn: send response
    Uvicorn-->>Client: HTTP 200/403 response
    get_db->>Database: close session
```

## Step-by-Step Request Flow

1. **Client sends request** to `GET /admin/users/` with `Authorization: Bearer <token>`.
2. **Uvicorn receives the request** and forwards it to FastAPI.
3. **FastAPI enters middleware chain**.
4. **TimingMiddleware executes**:
   - records request start time
   - calls `call_next(request)` to continue processing
5. **FastAPI selects the endpoint** for `/admin/users/`.
   - the endpoint is the wrapped function returned by `@requires_role("admin")`
6. **FastAPI resolves dependencies for the wrapper**.
   - `current_user: User = Depends(get_current_user)` is required by the wrapper
7. **`get_current_user` starts execution**.
8. **`oauth2_scheme` resolves the token** from the `Authorization` header.
9. **`get_db` provides an `AsyncSession`** for the request.
   - the session is created and yielded
   - it will be closed later after response processing
10. **JWT verification occurs** in `get_current_user`:
    - token is decoded using `jwt.decode(token, SECRET_KEY, algorithms=["HS256"])`
    - `sub` claim is extracted as the username
    - if verification fails, a `401 Unauthorized` exception is raised
11. **`UserRepository.get_by_username` is called** with the database session:
    - this queries the database for the user by username
    - if the user does not exist, `401 Unauthorized` is raised
12. **`get_current_user` returns the authenticated user**.
13. **`requires_role("admin")` wrapper checks authorization**:
    - if `current_user.is_superuser` is false, it raises `403 Forbidden`
    - if true, it continues to call the original endpoint
14. **`list_users` runs** if authorization passes.
    - it receives `skip`, `limit`, `db`, and `current_user`
    - it creates a `UserRepository(User)`
    - it calls `user_repo.list(db, skip=skip, limit=limit)`
15. **`UserRepository.list` queries the database** for users.
16. **Result is returned** from `list_users` as the response body.
17. **TimingMiddleware resumes**:
    - calculates elapsed request time
    - sets `X-Process-Time` response header
18. **The response is returned** to the client.
19. **`get_db` closes the database session** in its cleanup block.

## All Middleware, Dependencies, and Calls

### Middleware
- `TimingMiddleware` (measures request duration and adds response header)
- (No other middleware is shown in the snippet)

### Dependencies
- `Depends(get_current_user)` inside the `requires_role` wrapper
- `get_current_user` depends on:
  - `oauth2_scheme` (extract token)
  - `get_db` (provide AsyncSession)
- `list_users` depends on:
  - `db: AsyncSession = Depends(get_db)`
  - `current_user: User = Depends(get_current_user)`

### Function Call Chain
1. `TimingMiddleware.__call__`
2. `RequiresRoleWrapper` (wrapper produced by `requires_role("admin")`)
3. `get_current_user`
4. `oauth2_scheme`
5. `get_db`
6. `jwt.decode`
7. `UserRepository.get_by_username`
8. `UserRepository.list`
9. `list_users`

## Authentication and Authorization Breakdown

### Authentication
- The bearer token is extracted by `oauth2_scheme`.
- `jwt.decode` verifies the token using `SECRET_KEY` and `HS256`.
- The `sub` claim is read as the username.
- The database is queried to load the corresponding `User`.
- If the user is missing, authentication fails with `401`.

### Authorization
- After authentication, the `requires_role("admin")` wrapper checks `current_user.is_superuser`.
- If the user is not a superuser, the request fails with `403 Forbidden`.
- If the user is a superuser, the endpoint executes normally.

## Notes
- The route is protected at two levels:
  1. authentication via `get_current_user`
  2. authorization via `requires_role("admin")`
- The database session is reused for both authentication and the endpoint query.
- The `X-Process-Time` header is always added by middleware, even when the request fails.
