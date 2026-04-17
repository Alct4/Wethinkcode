# FastAPI Blog API Design Patterns and Architecture

## 1. Repository Pattern

The `Repository` pattern is a data access layer abstraction.

- `Repository(Generic[T])` encapsulates database operations for any model type.
- It defines reusable database methods such as:
  - `get_by_id`
  - `list`
- `UserRepository` extends `Repository[User]` and adds user-specific queries:
  - `get_by_username`

### Why this structure is beneficial
- **Separation of concerns**: route handlers and services do not need raw database queries.
- **Reusability**: shared CRUD logic is written once.
- **Testability**: repositories can be mocked or replaced with fakes.
- **Maintainability**: changes to data access happen in one place.

---

## 2. Purpose of `Generic[T]`

`Generic[T]` makes the repository type-safe and reusable.

- `T = TypeVar('T', bound=Base)` means the repository works with any SQLAlchemy model class.
- `Repository(Generic[T])` lets the class handle any model type while preserving correct return types.
- Example:
  - `Repository[User]` returns `User`
  - `Repository[BlogPost]` would return `BlogPost`

### Maintainability advantages
- **One shared implementation** for multiple models.
- **Stronger typing** for IDE hints and static analysis.
- **Cleaner code** with less duplication.
- **Easier extension** for new repositories.

---

## 3. Dependency Injection in FastAPI

FastAPI uses `Depends(...)` to inject dependencies automatically.

### Dependency layers in this code
1. `get_db`
   - Provides an `AsyncSession`
   - Ensures the database session is created and closed cleanly
2. `oauth2_scheme`
   - Extracts bearer token from `Authorization` header
3. `get_current_user`
   - Depends on `token: str = Depends(oauth2_scheme)` and `db: AsyncSession = Depends(get_db)`.
   - Validates JWT and loads the current user.
   - Returns the authenticated `User`.
4. Route handlers
   - `login` depends on `get_db`
   - `read_users_me` depends on `get_current_user`
   - `list_users` depends on both `get_db` and `get_current_user`

### Why this is good
- **Modularity**: each layer has one responsibility
- **Reuse**: authentication logic is reused across endpoints
- **Simpler routes**: endpoints receive ready-to-use objects
- **Automatic cleanup**: session lifecycle is managed by FastAPI

---

## 4. Role-Based Access Control

The code implements RBAC with the decorator `@requires_role("admin")`.

### How it works
- `requires_role(role)` returns a decorator.
- The decorator wraps the endpoint in `wrapper`.
- `wrapper` injects `current_user` via `Depends(get_current_user)`.
- It checks permissions:
  - if `role == "admin"` and `current_user.is_superuser` is `False`, it raises `403 Forbidden`

### Example
- `@app.get("/admin/users/")`
- The decorator ensures only admin users can access this route.

### Benefits
- **Declarative authorization**: permission rules are obvious at the route definition
- **Centralized logic**: access checks are not repeated inside every endpoint
- **Safe enforcement**: unauthorized access is blocked before route body executes

---

## Overall Design Benefits

- **Clean architecture**: data access, authentication, and route logic are separated
- **Scalable code**: new models and repositories can be added easily
- **Clear dependencies**: FastAPI’s DI makes the flow explicit
- **Secure behavior**: auth and role checks are centralized and reusable

This design makes the application easier to maintain, test, and extend.
