<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Security and Authentication · fetched 2026-11-12 -->

# Security and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/core/dependencies.py
- backend/app/core/security.py

</details>



This document describes the security and authentication mechanisms implemented in the Arboris backend. It covers password hashing, JWT token creation and validation, and the authentication middleware that protects API endpoints. The focus is on the core modules and code constructs that enforce user identity, session management, and access control.

For information about API endpoints related to authentication (such as registration, login, and OAuth flows), see [Authentication API](#4.3.1). For details on dependency injection patterns used for authentication, see [Dependency Injection](#4.1.3).

---

## Purpose and Scope

This page documents:

- How user credentials are securely handled (password hashing and verification)
- How JWT access tokens are created, validated, and decoded
- The authentication middleware and dependencies that enforce user and admin access
- The main code entities and files responsible for these security features

It does **not** cover API endpoint definitions, OAuth provider integration details, or frontend authentication flows.

---

## Security Architecture Overview

The Arboris backend uses a layered security model:

- Passwords are never stored in plaintext; they are hashed using a secure algorithm.
- Authentication is stateless and based on JWT (JSON Web Token) access tokens.
- FastAPI dependency injection is used to enforce authentication and authorization on protected routes.
- Admin-only routes require an additional privilege check.

### Diagram: Security and Authentication Flow in Code

```mermaid
flowchart TD
    subgraph "User Request"
        A["HTTP Request (with JWT Bearer token)"]
    end
    subgraph "FastAPI Dependency Layer"
        B["Depends(get_current_user)"]
        C["Depends(get_current_admin)"]
    end
    subgraph "Token Handling"
        D["decode_access_token(token)"]
        E["UserRepository.get_by_username"]
        F["AuthService.requires_password_reset"]
    end
    subgraph "Password Handling"
        G["hash_password"]
        H["verify_password"]
    end
    subgraph "JWT Management"
        I["create_access_token"]
    end

    A --> B
    B --> D
    D --> E
    E --> F
    B --> C
    G -.-> I
    H -.-> D
```

**Sources:**  
- [backend/app/core/security.py:14-59]()
- [backend/app/core/dependencies.py:11-34]()

---

## Password Hashing and Verification

Passwords are never stored or transmitted in plaintext. The backend uses the `passlib` library with the `bcrypt` algorithm for password hashing and verification.

| Function Name      | Purpose                                      | File/Line                                 |
|--------------------|----------------------------------------------|-------------------------------------------|
| `hash_password`    | Hashes a plaintext password                  | [backend/app/core/security.py:14-17]()    |
| `verify_password`  | Verifies a plaintext password against a hash | [backend/app/core/security.py:19-22]()    |

### Diagram: Password Hashing and Verification

```mermaid
flowchart TD
    A["User submits password"]
    B["hash_password(password)"]
    C["Store hashed_password in DB"]
    D["verify_password(plain_password, hashed_password)"]
    E["Authentication Success/Failure"]

    A --> B --> C
    A --> D --> E
```

**Sources:**  
- [backend/app/core/security.py:14-22]()

---

## JWT Access Token Management

JWTs are used for stateless authentication. The backend issues JWTs upon successful login, and validates them on each protected request.

| Function Name         | Purpose                                               | File/Line                                 |
|-----------------------|-------------------------------------------------------|-------------------------------------------|
| `create_access_token` | Creates a JWT with subject, expiry, and extra claims  | [backend/app/core/security.py:24-42]()    |
| `decode_access_token` | Decodes and validates a JWT, raises on failure        | [backend/app/core/security.py:44-59]()    |

### Diagram: JWT Token Lifecycle

```mermaid
sequenceDiagram
    participant "AuthService"
    participant "create_access_token"
    participant "User"
    participant "decode_access_token"
    participant "get_current_user"

    "AuthService"->>"create_access_token": Generate JWT (on login)
    "create_access_token"->>"User": Return JWT
    "User"->>"get_current_user": Send JWT in Authorization header
    "get_current_user"->>"decode_access_token": Validate and decode JWT
    "decode_access_token"->>"get_current_user": Return payload or raise error
```

**Sources:**  
- [backend/app/core/security.py:24-59]()
- [backend/app/core/dependencies.py:14-27]()

---

## Authentication Middleware and Dependencies

Authentication and authorization are enforced using FastAPI dependencies:

- `oauth2_scheme` extracts the Bearer token from the request.
- `get_current_user` decodes the token, loads the user from the database, and attaches user info to the request context.
- `get_current_admin` checks if the user has admin privileges.

| Dependency Function    | Purpose                                         | File/Line                                 |
|------------------------|-------------------------------------------------|-------------------------------------------|
| `oauth2_scheme`        | Extracts Bearer token from request              | [backend/app/core/dependencies.py:11]()   |
| `get_current_user`     | Validates JWT, loads user, checks status        | [backend/app/core/dependencies.py:14-27]()|
| `get_current_admin`    | Ensures user is admin                           | [backend/app/core/dependencies.py:30-33]()|

### Diagram: Dependency Injection for Authentication

```mermaid
flowchart TD
    A["Depends(oauth2_scheme)"]
    B["get_current_user"]
    C["decode_access_token"]
    D["UserRepository.get_by_username"]
    E["AuthService.requires_password_reset"]
    F["get_current_admin"]

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
```

**Sources:**  
- [backend/app/core/dependencies.py:11-34]()
- [backend/app/core/security.py:44-59]()

---

## Key Code Entities and Their Roles

| Code Entity / Symbol                | Role                                                                 |
|-------------------------------------|----------------------------------------------------------------------|
| `hash_password` / `verify_password` | Password hashing and verification                                    |
| `create_access_token`               | JWT creation                                                         |
| `decode_access_token`               | JWT decoding and validation                                          |
| `oauth2_scheme`                     | FastAPI OAuth2 Bearer token extractor                                |
| `get_current_user`                  | Dependency: validates token, loads user, attaches to request context |
| `get_current_admin`                 | Dependency: checks for admin privilege                               |

**Sources:**  
- [backend/app/core/security.py:14-59]()
- [backend/app/core/dependencies.py:11-34]()

---

## Summary Table: Security-Related Functions

| Function / Symbol         | Description                                  | Used In                                 |
|---------------------------|----------------------------------------------|-----------------------------------------|
| `hash_password`           | Hashes user passwords                        | User registration, password change      |
| `verify_password`         | Verifies password during login               | Login                                   |
| `create_access_token`     | Issues JWT tokens                            | Login, token refresh                    |
| `decode_access_token`     | Validates and decodes JWT tokens             | All protected endpoints                 |
| `get_current_user`        | Loads and validates current user             | API route dependencies                  |
| `get_current_admin`       | Checks for admin privileges                  | Admin-only API route dependencies       |

**Sources:**  
- [backend/app/core/security.py:14-59]()
- [backend/app/core/dependencies.py:11-34]()

---

## Security System in Context

The security and authentication system is a core part of the Arboris backend, providing the foundation for user identity, access control, and session management. It is tightly integrated with the API routers and service layer, and is essential for protecting sensitive operations and data.

For further details on how these dependencies are injected into API routes, see [Dependency Injection](#4.1.3). For API-level documentation, see [Authentication API](#4.3.1).

**Sources:**  
- [backend/app/core/security.py:14-59]()
- [backend/app/core/dependencies.py:11-34]()

---

