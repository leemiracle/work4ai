<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Authentication API · fetched 2026-11-12 -->

# Authentication API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routers/auth.py
- backend/app/core/dependencies.py
- backend/app/core/security.py

</details>



This document describes the Authentication API of the Arboris backend, focusing on the REST endpoints, request/response schemas, and the supporting code entities that implement user registration, login, token management, and OAuth integration. It covers the API router, service layer, and security mechanisms involved in authentication.

For details on password hashing, JWT token creation/validation, and authentication middleware, see [Security and Authentication](#4.1.2).  
For information about dependency injection and how authentication is enforced on endpoints, see [Dependency Injection](#4.1.3).

---

## Purpose and Scope

This page documents:

- The `/api/auth` API endpoints for user authentication and registration.
- Email-based verification code flow.
- OAuth login via Linux.do.
- JWT-based session management.
- The main code entities and their relationships.

It does **not** cover user authorization logic, admin APIs, or the underlying database models. For those, see [Admin API](#4.3.4) and [Database Models](#4.2.1).

---

## High-Level Authentication Flow

The following diagram shows the main actors and code entities involved in the authentication process, from the frontend to the backend, and how they map to code constructs.

### Diagram: "Authentication Flow and Code Entities"

```mermaid
sequenceDiagram
    participant "User"
    participant "Frontend"
    participant "APIRouter:/api/auth [auth.py]"
    participant "AuthService [auth_service.py]"
    participant "AsyncSession [db/session.py]"
    participant "UserRepository [repositories/user_repository.py]"
    participant "Email (SMTP)"
    participant "LinuxdoOAuth"
    participant "JWT (core/security.py)"

    "User"->>"Frontend": "Register/Login"
    "Frontend"->>"APIRouter:/api/auth": "POST /users, /token, /send-code"
    "APIRouter:/api/auth"->>"AuthService": "register_user(), authenticate_user(), send_verification_code()"
    "AuthService"->>"AsyncSession": "DB access"
    "AuthService"->>"UserRepository": "get_by_username(), create()"
    "AuthService"->>"Email (SMTP)": "send_verification_code()"
    "APIRouter:/api/auth"->>"JWT (core/security.py)": "create_access_token(), decode_access_token()"
    "Frontend"->>"APIRouter:/api/auth": "GET /linuxdo/login, /linuxdo/register"
    "APIRouter:/api/auth"->>"LinuxdoOAuth": "OAuth flow"
    "LinuxdoOAuth"->>"APIRouter:/api/auth": "OAuth callback"
    "APIRouter:/api/auth"->>"JWT (core/security.py)": "Issue JWT"
    "APIRouter:/api/auth"->>"Frontend": "Return JWT"
```
Sources:  
- [backend/app/api/routers/auth.py:1-107]()
- [backend/app/core/security.py:1-59]()
- [backend/app/core/dependencies.py:1-34]()

---

## API Endpoints

The authentication API is implemented in `backend/app/api/routers/auth.py` as a FastAPI `APIRouter` with the prefix `/api/auth`. The following table summarizes the main endpoints:

| Endpoint                       | Method | Purpose                                 | Request Body / Params         | Response Model      |
|---------------------------------|--------|-----------------------------------------|------------------------------|---------------------|
| `/api/auth/send-code`           | POST   | Send email verification code            | `email` (query param)        | 204 No Content      |
| `/api/auth/options`             | GET    | Get authentication options              | None                         | `AuthOptions`       |
| `/api/auth/users`               | POST   | Register new user                       | `UserRegistration`           | `User`              |
| `/api/auth/token`               | POST   | Login and obtain JWT token              | `OAuth2PasswordRequestForm`  | `Token`             |
| `/api/auth/users/me`            | GET    | Get current authenticated user info     | JWT in Authorization header  | `User`              |
| `/api/auth/linuxdo/login`       | GET    | Start Linux.do OAuth login              | None                         | Redirect            |
| `/api/auth/linuxdo/register`    | GET    | Linux.do OAuth callback (register/login)| `code` (query param)         | HTML (redirects)    |

Sources:  
- [backend/app/api/routers/auth.py:19-107]()

---

## Endpoint Details

### 1. Send Verification Code

- **Route:** `POST /api/auth/send-code`
- **Purpose:** Sends a verification code to the specified email address for registration or password reset.
- **Handler:** `send_verification_code(email: str, service: AuthService)`
- **Implementation:** Delegates to `AuthService.send_verification_code(email)`.

Sources:  
- [backend/app/api/routers/auth.py:26-30]()

---

### 2. Get Authentication Options

- **Route:** `GET /api/auth/options`
- **Purpose:** Returns authentication feature flags (e.g., whether registration or OAuth is enabled).
- **Handler:** `read_auth_options(service: AuthService)`
- **Response Model:** `AuthOptions`

Sources:  
- [backend/app/api/routers/auth.py:32-37]()

---

### 3. Register User

- **Route:** `POST /api/auth/users`
- **Purpose:** Registers a new user with email, username, and password.
- **Handler:** `register_user(payload: UserRegistration, service: AuthService)`
- **Response Model:** `User`

Sources:  
- [backend/app/api/routers/auth.py:39-44]()

---

### 4. Login (Obtain JWT Token)

- **Route:** `POST /api/auth/token`
- **Purpose:** Authenticates a user and returns a JWT access token.
- **Handler:** `login(form_data: OAuth2PasswordRequestForm, service: AuthService)`
- **Response Model:** `Token`
- **Notes:** Also indicates if the user must change their password.

Sources:  
- [backend/app/api/routers/auth.py:46-53]()

---

### 5. Get Current User

- **Route:** `GET /api/auth/users/me`
- **Purpose:** Returns the current authenticated user's information.
- **Handler:** `read_current_user(current_user: UserInDB)`
- **Dependency:** Uses `get_current_user` to extract user from JWT.

Sources:  
- [backend/app/api/routers/auth.py:55-59]()
- [backend/app/core/dependencies.py:14-28]()

---

### 6. Linux.do OAuth Login

- **Route:** `GET /api/auth/linuxdo/login`
- **Purpose:** Initiates OAuth login with Linux.do.
- **Handler:** `login_with_linuxdo(service: AuthService)`
- **Behavior:** Redirects to Linux.do authorization URL.

Sources:  
- [backend/app/api/routers/auth.py:61-81]()

---

### 7. Linux.do OAuth Callback

- **Route:** `GET /api/auth/linuxdo/register`
- **Purpose:** Handles the OAuth callback from Linux.do, registers/logs in the user, and issues a JWT.
- **Handler:** `register_with_linuxdo(code: str, service: AuthService)`
- **Behavior:** Returns an HTML page with a script that stores the JWT in localStorage and redirects to `/`.

Sources:  
- [backend/app/api/routers/auth.py:83-107]()

---

## JWT Token Management

JWT tokens are used for stateless session management. The following functions in `core/security.py` are responsible for token creation and validation:

- `create_access_token(subject: str, expires_delta: Optional[timedelta], extra_claims: Optional[Dict]) -> str`
- `decode_access_token(token: str) -> Dict[str, Any>`

These functions use the secret key and algorithm defined in the application settings.

### Diagram: "JWT Token Lifecycle in Code Entities"

```mermaid
flowchart TD
    "login [auth.py]" -->|"calls"| "AuthService.create_access_token()"
    "AuthService.create_access_token()" -->|"calls"| "create_access_token() [core/security.py]"
    "create_access_token() [core/security.py]" -->|"returns"| "JWT string"
    "JWT string" -->|"sent to"| "Frontend"
    "Frontend" -->|"sends JWT in Authorization header"| "Protected API Endpoints"
    "Protected API Endpoints" -->|"Depends(get_current_user)"| "get_current_user() [core/dependencies.py]"
    "get_current_user() [core/dependencies.py]" -->|"calls"| "decode_access_token() [core/security.py]"
    "decode_access_token() [core/security.py]" -->|"returns"| "payload (user info)"
```
Sources:  
- [backend/app/api/routers/auth.py:46-53]()
- [backend/app/core/security.py:24-59]()
- [backend/app/core/dependencies.py:14-28]()

---

## Dependency Injection and User Extraction

Authentication is enforced on protected endpoints using FastAPI's dependency injection. The main dependency is `get_current_user`, which:

- Extracts the JWT from the `Authorization` header.
- Decodes and validates the token.
- Loads the user from the database.
- Returns a `UserInDB` schema.

This is implemented in `core/dependencies.py`.

Sources:  
- [backend/app/core/dependencies.py:14-28]()

---

## OAuth Integration (Linux.do)

The authentication API supports OAuth login via Linux.do. The flow is as follows:

1. The frontend redirects the user to `/api/auth/linuxdo/login`.
2. The backend constructs the Linux.do authorization URL and redirects the user.
3. After user authorization, Linux.do redirects back to `/api/auth/linuxdo/register?code=...`.
4. The backend exchanges the code for user info, registers/logs in the user, and issues a JWT.
5. The JWT is stored in the browser and the user is redirected to the main app.

Sources:  
- [backend/app/api/routers/auth.py:61-107]()

---

## Key Code Entities

| Entity / Function                  | File / Location                        | Role                                      |
|-------------------------------------|----------------------------------------|-------------------------------------------|
| `APIRouter(prefix="/api/auth")`     | `api/routers/auth.py`                  | Defines authentication endpoints          |
| `AuthService`                       | `services/auth_service.py`             | Business logic for authentication         |
| `get_current_user`                  | `core/dependencies.py`                 | Extracts user from JWT for endpoints      |
| `create_access_token`               | `core/security.py`                     | Issues JWT tokens                         |
| `decode_access_token`               | `core/security.py`                     | Validates and decodes JWT tokens          |
| `OAuth2PasswordBearer`              | `core/dependencies.py`                 | FastAPI security scheme for JWT           |

Sources:  
- [backend/app/api/routers/auth.py:1-107]()
- [backend/app/core/security.py:1-59]()
- [backend/app/core/dependencies.py:1-34]()

---

## Summary Table: Endpoint to Code Mapping

| Endpoint                        | Handler Function (auth.py)         | Service Method (auth_service.py)         |
|----------------------------------|------------------------------------|------------------------------------------|
| `/send-code`                    | `send_verification_code`           | `send_verification_code`                 |
| `/options`                      | `read_auth_options`                | `get_auth_options`                       |
| `/users`                        | `register_user`                    | `register_user`                          |
| `/token`                        | `login`                            | `authenticate_user`, `create_access_token`|
| `/users/me`                     | `read_current_user`                | (uses `get_current_user` dependency)     |
| `/linuxdo/login`                | `login_with_linuxdo`               | `is_linuxdo_login_enabled`, config access|
| `/linuxdo/register`             | `register_with_linuxdo`            | `handle_linuxdo_callback`                |

Sources:  
- [backend/app/api/routers/auth.py:1-107]()

---

## Related Pages

- For password hashing, JWT internals, and authentication middleware, see [Security and Authentication](#4.1.2).
- For dependency injection patterns, see [Dependency Injection](#4.1.3).
- For user and admin management endpoints, see [Admin API](#4.3.4).

---

---

