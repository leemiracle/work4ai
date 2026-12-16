<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Dependency Injection · fetched 2026-11-12 -->

# Dependency Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/core/dependencies.py
- backend/app/db/session.py

</details>



## Purpose and Scope

This document explains FastAPI's dependency injection patterns used throughout the Arboris backend for authentication and database session management. It covers the core dependency functions defined in the `core` and `db` modules that provide reusable components for API endpoints.

For details on the security mechanisms (password hashing, JWT tokens) used within these dependencies, see [Security and Authentication](#4.1.2). For information on API endpoint implementation that uses these dependencies, see [API Routers](#4.3).

## Overview

FastAPI's dependency injection system uses the `Depends()` function to declare reusable components that can be injected into endpoint handlers. Arboris uses this pattern primarily for:

1. **Database Session Management** - Providing scoped database sessions to endpoints
2. **Authentication** - Extracting and validating user credentials from requests
3. **Authorization** - Enforcing role-based access control

Dependencies can be composed, where one dependency relies on another, creating a dependency chain that FastAPI resolves automatically.

**Sources:** [backend/app/core/dependencies.py:1-34]()

## Database Session Dependency

### `get_session` Function

The `get_session` function is an async generator that provides a scoped `AsyncSession` instance to API endpoints. It ensures proper session lifecycle management using context managers.

```mermaid
flowchart TD
    Endpoint["API Endpoint Handler"]
    GetSession["get_session()"]
    AsyncSessionLocal["AsyncSessionLocal"]
    Engine["engine (SQLAlchemy)"]
    Database[("Database\n(SQLite/MySQL)")]
    
    Endpoint -->|"Depends(get_session)"| GetSession
    GetSession -->|"creates session via"| AsyncSessionLocal
    AsyncSessionLocal -->|"bound to"| Engine
    Engine -->|"connects to"| Database
    GetSession -.->|"yields session"| Endpoint
    GetSession -.->|"cleanup on exit"| AsyncSessionLocal
```

**Dependency Generator Pattern**

The function uses the async generator pattern with `yield` [backend/app/db/session.py:27-30]():

| Component | Description |
|-----------|-------------|
| **Entry Point** | `async def get_session() -> AsyncGenerator[AsyncSession, None]` |
| **Context Manager** | `async with AsyncSessionLocal() as session:` |
| **Yield** | Provides session to endpoint handler |
| **Cleanup** | Automatic session cleanup when context exits |

The session factory `AsyncSessionLocal` is configured with `expire_on_commit=False` [backend/app/db/session.py:24]() to allow returning model objects from endpoints without triggering lazy loading errors.

**Engine Configuration**

The database engine is configured differently based on the database backend [backend/app/db/session.py:9-20]():

```mermaid
graph LR
    Settings["settings.is_sqlite_backend"]
    SQLiteConfig["SQLite Config\nNullPool\ncheck_same_thread=False"]
    MySQLConfig["MySQL Config\npool_pre_ping=True\npool_recycle=3600"]
    Engine["create_async_engine"]
    
    Settings -->|"True"| SQLiteConfig
    Settings -->|"False"| MySQLConfig
    SQLiteConfig --> Engine
    MySQLConfig --> Engine
```

**Sources:** [backend/app/db/session.py:1-31]()

## Authentication Dependencies

### OAuth2 Password Bearer Scheme

The `oauth2_scheme` object implements the OAuth2 password bearer flow for token extraction [backend/app/core/dependencies.py:11]():

```python
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")
```

This configures FastAPI to:
- Look for the `Authorization: Bearer <token>` header in requests
- Direct unauthenticated requests to `/api/auth/token` for documentation purposes
- Raise `401 Unauthorized` if the header is missing

**Sources:** [backend/app/core/dependencies.py:1-11]()

### Current User Dependency

The `get_current_user` function extracts and validates user identity from JWT tokens [backend/app/core/dependencies.py:14-27]():

```mermaid
sequenceDiagram
    participant Endpoint
    participant get_current_user
    participant oauth2_scheme
    participant decode_access_token
    participant UserRepository
    participant AuthService
    participant Database
    
    Endpoint->>get_current_user: Depends()
    get_current_user->>oauth2_scheme: extract token
    oauth2_scheme-->>get_current_user: JWT token string
    get_current_user->>decode_access_token: validate token
    decode_access_token-->>get_current_user: payload {"sub": username}
    get_current_user->>UserRepository: get_by_username(username)
    UserRepository->>Database: SELECT query
    Database-->>UserRepository: User model
    UserRepository-->>get_current_user: user or None
    alt user not found
        get_current_user-->>Endpoint: HTTPException 401
    else user found
        get_current_user->>AuthService: requires_password_reset(user)
        AuthService-->>get_current_user: bool
        get_current_user->>get_current_user: create UserInDB schema
        get_current_user-->>Endpoint: UserInDB
    end
```

**Dependency Chain**

The function composes multiple dependencies [backend/app/core/dependencies.py:14-16]():

| Parameter | Type | Dependency | Purpose |
|-----------|------|------------|---------|
| `token` | `str` | `Depends(oauth2_scheme)` | JWT token from Authorization header |
| `session` | `AsyncSession` | `Depends(get_session)` | Database session for user lookup |

**Execution Flow**

1. **Token Decoding** - Calls `decode_access_token` from security module to extract username [backend/app/core/dependencies.py:18-19]()
2. **User Lookup** - Creates `UserRepository` and queries database [backend/app/core/dependencies.py:20-21]()
3. **Validation** - Raises `HTTP_401_UNAUTHORIZED` if user not found [backend/app/core/dependencies.py:22-23]()
4. **Password Reset Check** - Uses `AuthService` to check if password reset required [backend/app/core/dependencies.py:24-26]()
5. **Schema Return** - Returns validated `UserInDB` schema with all user data [backend/app/core/dependencies.py:25-27]()

**Sources:** [backend/app/core/dependencies.py:14-27](), [backend/app/core/security.py:5](), [backend/app/repositories/user_repository.py]()

### Admin Authorization Dependency

The `get_current_admin` function implements role-based access control for administrative endpoints [backend/app/core/dependencies.py:30-33]():

```mermaid
flowchart LR
    Endpoint["Admin API Endpoint"]
    GetAdmin["get_current_admin"]
    GetUser["get_current_user"]
    CheckRole{"is_admin == True?"}
    ReturnUser["Return UserInDB"]
    Raise403["HTTPException\nHTTP_403_FORBIDDEN"]
    
    Endpoint -->|"Depends(get_current_admin)"| GetAdmin
    GetAdmin -->|"Depends(get_current_user)"| GetUser
    GetUser -->|"UserInDB"| GetAdmin
    GetAdmin --> CheckRole
    CheckRole -->|"Yes"| ReturnUser
    CheckRole -->|"No"| Raise403
    ReturnUser --> Endpoint
```

**Function Signature**

```python
async def get_current_admin(
    current_user: UserInDB = Depends(get_current_user)
) -> UserInDB
```

This dependency:
- **Composes** with `get_current_user`, so authentication is automatically verified first
- **Checks** the `is_admin` flag on the user model [backend/app/core/dependencies.py:31]()
- **Raises** `HTTP_403_FORBIDDEN` if user lacks admin privileges [backend/app/core/dependencies.py:32]()
- **Returns** the same `UserInDB` object if authorized [backend/app/core/dependencies.py:33]()

**Sources:** [backend/app/core/dependencies.py:30-33]()

## Dependency Composition and Chains

FastAPI resolves dependency chains automatically. The following diagram maps how dependencies compose in Arboris:

```mermaid
graph TD
    EndpointPublic["Public Endpoint"]
    EndpointAuth["Authenticated Endpoint"]
    EndpointAdmin["Admin Endpoint"]
    
    GetSession["get_session()"]
    OAuth2["oauth2_scheme"]
    GetUser["get_current_user()"]
    GetAdmin["get_current_admin()"]
    
    DecodeToken["decode_access_token()"]
    UserRepo["UserRepository"]
    AuthService["AuthService"]
    
    AsyncSessionLocal["AsyncSessionLocal"]
    Engine["engine"]
    
    EndpointPublic -->|"Depends()"| GetSession
    EndpointAuth -->|"Depends()"| GetUser
    EndpointAdmin -->|"Depends()"| GetAdmin
    
    GetSession --> AsyncSessionLocal
    AsyncSessionLocal --> Engine
    
    GetUser -->|"Depends()"| OAuth2
    GetUser -->|"Depends()"| GetSession
    GetUser --> DecodeToken
    GetUser --> UserRepo
    GetUser --> AuthService
    
    GetAdmin -->|"Depends()"| GetUser
    
    UserRepo --> GetSession
    AuthService --> GetSession
```

### Dependency Resolution Order

When an endpoint uses `Depends(get_current_admin)`, FastAPI executes:

1. `oauth2_scheme` - Extracts token from header
2. `get_session` - Creates database session (shared across all dependencies)
3. `decode_access_token` - Validates JWT token signature and expiration
4. `UserRepository` - Instantiates with session from step 2
5. `get_current_user` - Queries database, builds `UserInDB` schema
6. `get_current_admin` - Validates admin role

**Session Sharing**

FastAPI's dependency cache ensures `get_session` is called only once per request, even when multiple dependencies require it [backend/app/core/dependencies.py:16](), [backend/app/core/dependencies.py:24](). This prevents multiple database connections and ensures transaction consistency.

**Sources:** [backend/app/core/dependencies.py:1-34](), [backend/app/db/session.py:27-30]()

## Usage Patterns in API Routers

Dependencies are injected into router endpoint functions using the `Depends()` function in parameter annotations. Here are common patterns:

### Database-Only Endpoints

Endpoints that need database access but no authentication:

```python
@router.get("/public-data")
async def get_public_data(
    session: AsyncSession = Depends(get_session)
):
    # session available for queries
```

### Authenticated Endpoints

Endpoints requiring user authentication:

```python
@router.get("/user-profile")
async def get_profile(
    current_user: UserInDB = Depends(get_current_user)
):
    # current_user.username, current_user.id available
    # session automatically managed within get_current_user
```

### Admin Endpoints

Endpoints restricted to administrators:

```python
@router.delete("/admin/delete-user/{user_id}")
async def delete_user(
    user_id: int,
    current_admin: UserInDB = Depends(get_current_admin),
    session: AsyncSession = Depends(get_session)
):
    # current_admin.is_admin verified
    # explicit session for business logic
```

### Code Entity Mapping

The following table maps dependency functions to their usage locations:

| Dependency Function | Defined In | Used In Router Modules |
|---------------------|------------|------------------------|
| `get_session` | [backend/app/db/session.py:27-30]() | All routers requiring database access |
| `oauth2_scheme` | [backend/app/core/dependencies.py:11]() | Internal to `get_current_user` |
| `get_current_user` | [backend/app/core/dependencies.py:14-27]() | `auth.py`, `novels.py`, `writer.py`, `llm_config.py`, `updates.py` |
| `get_current_admin` | [backend/app/core/dependencies.py:30-33]() | `admin.py` router exclusively |

**Sources:** [backend/app/core/dependencies.py:1-34](), [backend/app/db/session.py:27-30]()

## Error Handling

Dependencies raise specific HTTP exceptions that FastAPI automatically converts to HTTP responses:

| Exception | Status Code | Raised By | Condition |
|-----------|-------------|-----------|-----------|
| `HTTPException` | 401 Unauthorized | `oauth2_scheme` | Missing or malformed Authorization header |
| `HTTPException` | 401 Unauthorized | `decode_access_token` | Invalid JWT signature or expired token |
| `HTTPException` | 401 Unauthorized | `get_current_user` | User not found or disabled [backend/app/core/dependencies.py:23]() |
| `HTTPException` | 403 Forbidden | `get_current_admin` | User lacks admin privileges [backend/app/core/dependencies.py:32]() |

These exceptions propagate to the FastAPI exception handler, which returns appropriate JSON error responses to clients.

**Sources:** [backend/app/core/dependencies.py:22-23](), [backend/app/core/dependencies.py:31-32]()

---

