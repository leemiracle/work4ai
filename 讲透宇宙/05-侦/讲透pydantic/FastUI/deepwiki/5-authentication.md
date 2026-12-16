<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/FastUI · page 5 Authentication · fetched 2026-11-25 -->

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/auth.py](demo/auth.py)
- [demo/auth_user.py](demo/auth_user.py)
- [src/python-fastui/fastui/auth/__init__.py](src/python-fastui/fastui/auth/__init__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of FastUI's authentication architecture, helpers, and integration patterns. FastUI offers built-in primitives for handling authentication redirects, exceptions, and third-party OAuth flows like GitHub, alongside patterns for token management on the frontend and backend. 

Because this is a parent page, it keeps details high-level. For comprehensive technical breakdowns and implementations, please refer to the child pages:
- [Auth Backends & Shared Helpers](#5.1) — Detailed look at `fastui.auth` shared token helpers and the GitHub OAuth provider implementation.
- [Authentication Example](#5.2) — Detailed walkthrough of implementing password and GitHub authentication in the FastUI demo application.

---

## Auth Backends & Shared Helpers

FastUI organizes its server-side authentication support within the `fastui.auth` package [src/python-fastui/fastui/auth/__init__.py:1-12](). This package exposes shared error definitions, redirection mechanisms, and OAuth clients designed to integrate cleanly with FastAPI dependency injection.

Key components provided by the auth subsystem include exception handling utilities like `fastapi_auth_exception_handling`, control flow exceptions like `AuthRedirect` and `AuthError`, and external identity providers such as `GitHubAuthProvider`. These helpers enable backend routes to seamlessly challenge unauthenticated requests or exchange authorization codes for user sessions without tightly coupling the UI framework to a specific database or auth provider.

For full technical details, see [Auth Backends & Shared Helpers](#5.1).

### Diagram: Auth Module Architecture

```mermaid
graph TD
    A["FastAPI Request"] --> B["fastapi_auth_exception_handling"]
    B --> C["AuthRedirect"]
    B --> D["AuthError"]
    
    E["GitHub OAuth Callback"] --> F["GitHubAuthProvider"]
    F --> G["GitHubExchange"]
    F --> H["GithubUser"]
    F --> I["GitHubEmail"]
```
*Sources: [src/python-fastui/fastui/auth/__init__.py:1-12]()*

---

## Authentication Example & Patterns

Authentication flows in FastUI leverage custom event types such as `AuthEvent` and `GoToEvent` to control the client session state and router navigation. For instance, upon successful credential verification or code exchange, the server fires an `AuthEvent` containing a session token (such as a JWT) to update client storage, subsequently redirecting the user to a protected profile view [demo/auth.py:116-169]().

In the demo application, user identity is managed via a dataclass (`User`) that handles token encoding and extraction from request authorization headers [demo/auth_user.py:14-50](). Protected routes use FastAPI dependencies like `User.from_request` to enforce session validity, throwing an `AuthRedirect` if the user is unauthenticated [demo/auth_user.py:24-31]().

For a complete step-by-step implementation guide, see [Authentication Example](#5.2).

### Diagram: Authentication Flow and Entities

```mermaid
graph TD
    UserClient["Client Browser"] -->|POST /api/auth/login| LoginRoute["login_form_post()"]
    LoginRoute -->|Encodes JWT| UserClass["User.encode_token()"]
    LoginRoute -->|Fires AuthEvent| AuthEvt["AuthEvent(token, url)"]
    
    ProtectedClient["Client Browser"] -->|GET /api/auth/profile| ProfileRoute["profile()"]
    ProfileRoute -->|Depends| UserReq["User.from_request()"]
    UserReq -->|Decodes Token| JwtDecode["jwt.decode()"]
    JwtDecode -->|Invalid/Expired| AuthRed["AuthRedirect(/auth/login)"]
```
*Sources: [demo/auth.py:116-169](), [demo/auth_user.py:14-50]()*

---

