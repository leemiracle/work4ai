<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 8 Authentication · fetched 2026-11-19 -->

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/auth/__init__.py](backend/chainlit/auth/__init__.py)
- [backend/chainlit/auth/cookie.py](backend/chainlit/auth/cookie.py)
- [backend/tests/auth/__init__.py](backend/tests/auth/__init__.py)
- [backend/tests/auth/test_cookie.py](backend/tests/auth/test_cookie.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Chainlit's authentication architecture, which manages user identity and secure session lifecycles. The system is designed to be pluggable, supporting OAuth providers, password-based credentials, and custom header-based authentication.

As a parent page, this section introduces the core concepts and links to detailed child pages:
- **[OAuth Authentication](#8.1)**: Implementation details for `OAuthProvider` classes, supported third-party providers, and the complete OAuth authorization code flow.
- **[Password and JWT Authentication](#8.2)**: Guide to `@cl.password_auth_callback`, JSON Web Token (JWT) encoding/decoding, and cookie-based sessions.
- **[Custom Authentication](#8.3)**: Documentation for `@cl.header_auth_callback`, custom auth logic, and `GenericOAuthProvider`.
- **[Authorization and Permissions](#8.4)**: Access control patterns, thread ownership validation via `is_thread_author`, and the `@cl.on_shared_thread_view` callback.

## Authentication Architecture Overview

Chainlit's authentication system bridges external identity providers and internal session management. When authentication is enabled, Chainlit uses JSON Web Tokens stored in HTTP-only cookies to maintain state across requests.

### Code Entity Relationship: Auth & Session
The following diagram illustrates how authentication entities in the codebase interact with core session management and the data layer.

```mermaid
graph TD
    subgraph "chainlit.auth"
        authenticate_user["authenticate_user()"] --> decode_jwt["decode_jwt()"]
        get_current_user["get_current_user()"] --> authenticate_user
    end

    subgraph "chainlit.auth.cookie"
        OAuth2PasswordBearerWithCookie["OAuth2PasswordBearerWithCookie"] --> get_token_from_cookies["get_token_from_cookies()"]
        set_auth_cookie["set_auth_cookie()"] --> Response_set_cookie["Response.set_cookie()"]
        clear_auth_cookie["clear_auth_cookie()"] --> Response_delete_cookie["Response.delete_cookie()"]
    end

    subgraph "chainlit.data"
        get_data_layer["get_data_layer()"] --> BaseDataLayer["BaseDataLayer"]
        BaseDataLayer --> get_user["get_user()"]
        BaseDataLayer --> create_user["create_user()"]
    end

    authenticate_user -- "Fetch/Create" --> BaseDataLayer
    OAuth2PasswordBearerWithCookie -- "Extract Token" --> authenticate_user
    get_current_user -- "Depends" --> reuseable_oauth["reuseable_oauth"]
    reuseable_oauth -- "is" --> OAuth2PasswordBearerWithCookie
```
**Sources:** [backend/chainlit/auth/__init__.py:18-90](), [backend/chainlit/auth/cookie.py:37-81](), [backend/chainlit/auth/jwt.py:1-40](), [backend/chainlit/data/__init__.py:1-20]()

## Authentication Mechanisms

Chainlit determines if login is required by inspecting the configuration callbacks and environment variables via `require_login()` [backend/chainlit/auth/__init__.py:32-38](). 

### 1. OAuth Authentication
Chainlit supports popular identity providers using the `OAuthProvider` abstraction [backend/chainlit/oauth_providers.py:15-50](). 
*   **Details:** For provider configuration, redirect endpoints, and flow execution, see [OAuth Authentication](#8.1).

### 2. Password and JWT Authentication
For username/password credentials, developers implement `@cl.password_auth_callback` [backend/chainlit/callbacks.py:65-83](). Validated users receive a signed JWT generated via `create_jwt()` [backend/chainlit/auth/jwt.py:19-35]().
*   **Details:** For callback implementation, token encoding, and validation rules, see [Password and JWT Authentication](#8.2).

### 3. Custom Authentication
Environments utilizing proxy-based authentication (such as Cloudflare Access or AWS ALB) can ingest identity headers using `@cl.header_auth_callback` [backend/chainlit/callbacks.py:86-105]().
*   **Details:** For custom header parsing and generic OAuth providers, see [Custom Authentication](#8.3).

## Identity Persistence

When a user successfully authenticates via a token, `authenticate_user()` resolves or creates a persistent record if a data layer is configured [backend/chainlit/auth/__init__.py:58-81]().

```mermaid
sequenceDiagram
    participant Auth as "authenticate_user()"
    participant DL as "BaseDataLayer"
    participant DB as "Database"

    Auth->>Auth: decode_jwt(token)
    Auth->>DL: get_user(user.identifier)
    DL->>DB: Query User
    alt User Not Found
        Auth->>DL: create_user(user)
        DL->>DB: Insert User
    end
    Auth-->>Auth: Return PersistedUser
```
**Sources:** [backend/chainlit/auth/__init__.py:58-81](), [backend/chainlit/user.py:5-15]()

## Cookie Management

The `chainlit.auth.cookie` module handles browser cookie persistence, security attributes, and large token chunking [backend/chainlit/auth/cookie.py:1-209](). Because JWTs can occasionally exceed standard cookie size limits, tokens longer than 3,000 characters are automatically split across numbered cookies (`access_token_0`, `access_token_1`, etc.) and reconstructed upon retrieval [backend/chainlit/auth/cookie.py:121-169]().

```mermaid
graph TD
    subgraph "CookieManagement"
        A[Request] --> B["get_token_from_cookies()"]
        B --> C[Token]
        D[Response] --> E["set_auth_cookie()"]
        E --> F["access_token or access_token_i"]
        D --> G["clear_auth_cookie()"]
        G --> H[Delete Cookies]
        D --> I["set_oauth_state_cookie()"]
        I --> J["oauth_state"]
        A --> K["validate_oauth_state_cookie()"]
        K --> L[State Validation]
    end

    subgraph "CookieSecurity"
        F -- "HttpOnly" --> Sec1[HttpOnly]
        F -- "Secure" --> Sec2[Secure]
        F -- "SameSite" --> Sec3["SameSite=lax/strict/none"]
        F -- "Path" --> Sec4["Path=_cookie_path"]
    end
```
**Sources:** [backend/chainlit/auth/cookie.py:37-169](), [backend/tests/auth/test_cookie.py:47-135]()

## Configuration and Secrets

Authentication requires a shared secret key to sign and verify JWT tokens. This requirement is enforced by `ensure_jwt_secret()` [backend/chainlit/auth/__init__.py:21-25]().

| Environment Variable / Setting | Description | Default / Source |
| :--- | :--- | :--- |
| `CHAINLIT_AUTH_SECRET` | Secret key used for JWT signing and verification | [backend/chainlit/auth/jwt.py:10-17]() |
| `CHAINLIT_AUTH_COOKIE_NAME` | Base name for authentication cookies | `access_token` [backend/chainlit/auth/cookie.py:35]() |
| `CHAINLIT_STATE_COOKIE_LIFETIME` | Expiration window for OAuth state verification cookies | `180` seconds [backend/chainlit/auth/cookie.py:32]() |
| `CHAINLIT_COOKIE_SAMESITE` | SameSite cookie policy (`lax`, `strict`, or `none`) | `lax` [backend/chainlit/auth/cookie.py:15-18]() |
| `CHAINLIT_ROOT_PATH` | Base path used for cookie path restrictions | `/` [backend/chainlit/auth/cookie.py:28-31]() |

**Sources:** [backend/chainlit/auth/jwt.py:10-17](), [backend/chainlit/auth/cookie.py:12-35](), [backend/tests/auth/test_cookie.py:137-163]()

---

