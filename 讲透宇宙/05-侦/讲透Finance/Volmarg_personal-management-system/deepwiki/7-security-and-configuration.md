<!-- source: DeepWiki mcp.deepwiki.com · repo Volmarg/personal-management-system · page 7 Security and Configuration · fetched 2026-11-12 -->

# Security and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [config/services.yaml](config/services.yaml)
- [src/Controller/Core/ConfigLoaders.php](src/Controller/Core/ConfigLoaders.php)
- [src/Controller/Core/Env.php](src/Controller/Core/Env.php)
- [src/Listeners/OnKernelRequestListener.php](src/Listeners/OnKernelRequestListener.php)
- [src/Security/LoginFormAuthenticator.php](src/Security/LoginFormAuthenticator.php)
- [src/Services/ConfigLoaders/ConfigLoaderSession.php](src/Services/ConfigLoaders/ConfigLoaderSession.php)
- [src/Services/ConfigLoaders/ConfigLoaderSystem.php](src/Services/ConfigLoaders/ConfigLoaderSystem.php)
- [src/Services/External/NotifierProxyLoggerService.php](src/Services/External/NotifierProxyLoggerService.php)
- [src/Services/Session/ExpirableSessionsService.php](src/Services/Session/ExpirableSessionsService.php)
- [src/assets/translations/en/modules.en.yaml](src/assets/translations/en/modules.en.yaml)
- [translations/messages.en.yaml](translations/messages.en.yaml)

</details>



This page provides a comprehensive overview of the security features and configuration options in the Personal Management System (PMS). It covers authentication, session management, request validation, resource protection, and configuration settings. For specific information about the System Lock feature, see [System Lock](#7.1), and for detailed authentication processes, see [Authentication](#7.2).

## Security Architecture Overview

The PMS employs a multi-layered security approach to protect sensitive user data. Each request goes through several security checks before accessing protected resources.

```mermaid
graph TD
    A["HTTP Request"] --> B["Request Validation"]
    B --> C["IP Restriction Check"]
    C --> D["Authentication Check"]
    D --> E["Session Expiration Check"]
    E --> F["Resource Lock Check"]
    F --> G["Protected Resource Access"]
    
    subgraph "Request Validation"
        B1["Log Request Details"]
        B2["Validate HTTP Method"]
        B3["Check CSRF Token"]
    end
    
    subgraph "Session Management"
        E1["Check User Login Session"]
        E2["Check System Lock Session"]
        E3["Extend/Expire Sessions"]
    end
```

Sources:
- [src/Listeners/OnKernelRequestListener.php:32-374]()
- [src/Security/LoginFormAuthenticator.php:28-151]()
- [src/Services/Session/ExpirableSessionsService.php:25-214]()

## Authentication System

Authentication is handled by Symfony's Guard authentication system through the `LoginFormAuthenticator` class. This system provides secure user authentication with CSRF protection and password encoding.

### Login Process

```mermaid
sequenceDiagram
    participant User
    participant LoginForm
    participant "LoginFormAuthenticator" as Auth
    participant "UserRepository" as Repo
    participant "PasswordEncoder" as Encoder
    participant "ExpirableSessionsService" as Session
    
    User->>LoginForm: Submit credentials (username/password)
    LoginForm->>Auth: getCredentials()
    Auth->>Auth: Validate CSRF token
    Auth->>Repo: findOneBy(username)
    Repo-->>Auth: User entity
    Auth->>Encoder: isPasswordValid(user, password)
    Encoder-->>Auth: Boolean result
    Auth->>Session: addSessionLifetime(USER_LOGIN_LIFETIME)
    Auth-->>User: Redirect to dashboard
```

The authentication process is handled by these key components:

| Component | Purpose |
|-----------|---------|
| `LoginFormAuthenticator` | Validates login attempts and creates user sessions |
| `UserPasswordEncoderInterface` | Securely hashes and verifies passwords |
| `ExpirableSessionsService` | Manages session lifetimes and expirations |

Sources:
- [src/Security/LoginFormAuthenticator.php:28-151]()
- [config/services.yaml:65-68]()

## Session Management

The PMS implements a custom session management system through the `ExpirableSessionsService` class. This service manages session expirations, ensuring that inactive users are automatically logged out and system unlocks are automatically revoked.

### Session Lifetimes

```mermaid
graph TD
    A["Request"] --> B["OnKernelRequestListener"]
    B --> C["handleSessionsLifetimes()"]
    C --> D["ExpirableSessionsService.handleSessionExpiration()"]
    D --> E["unsetExpiredSessionsKeysLifetimesAndRefreshRemaining()"]
    E --> F{"Session expired?"}
    F -- "Yes" --> G["Remove session data"]
    F -- "No" --> H["Extend session lifetime"]
    G --> I["removeExpiredSessionsKeysFromSession()"]
    
    B --> J["handleLogoutUserOnExpiredLoginSession()"]
    B --> K["handleTurnLockOffOnExpiredUnlockSession()"]
```

The system defines two primary session lifetimes in the `.env` file:

| Setting | Default | Purpose |
|---------|---------|---------|
| `APP_USER_LOGIN_SESSION_LIFETIME` | 1800 seconds (30 min) | Time before inactive users are logged out |
| `APP_SYSTEM_LOCK_SESSION_LIFETIME` | 900 seconds (15 min) | Time before system lock is reactivated |

Sources:
- [src/Services/Session/ExpirableSessionsService.php:25-214]()
- [src/Listeners/OnKernelRequestListener.php:216-286]()
- [.env:27-28]()

## Request Validation and Logging

Every request to the PMS is intercepted by the `OnKernelRequestListener` class, which provides several security features:

1. **Request Logging**: Every request is logged with URL, method, data, IP, and headers
2. **Method Validation**: Only GET and POST methods are allowed by default
3. **IP Restrictions**: Access can be restricted to specific IP addresses

### Request Processing Pipeline

```mermaid
graph TD
    A["HTTP Request"] --> B["onRequest()"]
    B --> C["handleSessionsLifetimes()"]
    C --> D["handleLogoutUserOnExpiredLoginSession()"]
    D --> E["handleTurnLockOffOnExpiredUnlockSession()"]
    E --> F["logRequest()"]
    F --> G["blockRequestTypes()"]
    G --> H["blockIp()"]
    H --> I["handleAnnotations()"]
```

The system records detailed information about each request for security auditing:

| Logged Information | Description |
|-------------------|-------------|
| Request URL | The full URL that was accessed |
| Request Method | HTTP method (GET, POST, etc.) |
| GET/POST Data | Data sent with the request (serialized as JSON) |
| IP Address | Client IP address |
| Request Content | Raw request body |
| Request Headers | HTTP headers (serialized as JSON) |

Sources:
- [src/Listeners/OnKernelRequestListener.php:106-209]()

## IP Access Restriction

The PMS can be configured to only allow access from specific IP addresses, providing an additional layer of security.

```mermaid
graph TD
    A["Request"] --> B["blockIp()"]
    B --> C{"IP restrictions enabled?"}
    C -- "No" --> D["Continue request"]
    C -- "Yes" --> E{"IP in allowed list?"}
    E -- "Yes" --> D
    E -- "No" --> F["Block request"]
    F --> G["Log attempt"]
    F --> H["Throw SecurityException"]
```

This feature is configured in the `.env` file:

```
APP_IPS_ACCESS_RESTRICTION="[]"  # Example: ["127.0.0.1","192.168.10.1"]
```

Sources:
- [src/Listeners/OnKernelRequestListener.php:183-209]()
- [.env:29]()

## Resource Protection with ModuleAnnotation

The PMS uses annotations to protect entire modules or specific resources. The `ModuleAnnotation` is checked during request processing to determine if a user can access a particular resource.

```mermaid
graph TD
    A["Request"] --> B["handleAnnotations()"]
    B --> C["handleResourceLockAnnotation()"]
    C --> D["getClassForCalledUrl()"]
    D --> E["getClassAnnotation()"]
    E --> F{"Module locked?"}
    F -- "Yes" --> G["Redirect to dashboard"]
    F -- "No" --> H["Continue request"]
```

Sources:
- [src/Listeners/OnKernelRequestListener.php:294-372]()

## Configuration System

The PMS uses a hierarchical configuration system that loads settings from various sources. This system is organized around specialized ConfigLoader classes.

### Configuration Loading Architecture

```mermaid
graph TD
    A[".env File"] --> B["Environment Variables"]
    B --> C["ConfigLoaders"]
    
    subgraph "ConfigLoaders"
        C1["ConfigLoaderSecurity"]
        C2["ConfigLoaderSession"]
        C3["ConfigLoaderSystem"]
    end
    
    C1 --> D1["Security Settings"]
    C2 --> D2["Session Settings"]
    C3 --> D3["System Settings"]
    
    D1 --> E["Application Services"]
    D2 --> E
    D3 --> E
```

The configuration system is built around these key components:

| Component | Purpose |
|-----------|---------|
| `ConfigLoaderSecurity` | Loads security settings like IP restrictions |
| `ConfigLoaderSession` | Manages session configuration like lifetime values |
| `ConfigLoaderSystem` | Handles system-wide settings |
| `Env` class | Direct access to environment variables |

Sources:
- [src/Controller/Core/ConfigLoaders.php:12-62]()
- [src/Controller/Core/Env.php:10-173]()
- [src/Services/ConfigLoaders/ConfigLoaderSession.php:5-37]()
- [src/Services/ConfigLoaders/ConfigLoaderSecurity.php]()
- [src/Services/ConfigLoaders/ConfigLoaderSystem.php:5-27]()

## Security-Related Environment Variables

The `.env` file contains several crucial security settings that can be adjusted:

| Variable | Purpose | Default |
|----------|---------|---------|
| `APP_USER_LOGIN_SESSION_LIFETIME` | User session timeout in seconds | 1800 (30 min) |
| `APP_SYSTEM_LOCK_SESSION_LIFETIME` | System lock timeout in seconds | 900 (15 min) |
| `APP_IPS_ACCESS_RESTRICTION` | List of allowed IP addresses | `[]` (no restriction) |
| `APP_SECRET` | Secret key for JWT tokens | Random string |
| `APP_DEBUG` | Enables debug information | `false` (production) |
| `APP_EMERGENCY_EMAILS_RECEIVER_EMAIL` | Email to send emergency alerts | User-defined |

Sources:
- [.env:6-39]()

## External Notification System

The PMS can send notifications about security events through the NotifierProxyLogger service, which supports both email and Discord notifications.

```mermaid
graph LR
    A["PMS"] --> B["NotifierProxyLoggerService"]
    B --> C["NotifierProxyLoggerBridge"]
    C --> D["External NPL Service"]
    
    E["Schedule Events"] --> B
    F["Security Events"] --> B
    
    subgraph "Notification Types"
        G["Email Notifications"]
        H["Discord Notifications"]
    end
    
    D --> G
    D --> H
```

Sources:
- [src/Services/External/NotifierProxyLoggerService.php:24-109]()
- [config/services.yaml:73-95]()

## Summary

The PMS implements a robust multi-layered security architecture with:

1. Form-based authentication with CSRF protection
2. Expirable session management
3. Request validation and logging
4. IP access restrictions
5. Resource protection through the System Lock feature
6. Configurable security settings
7. External notification capabilities

All these features work together to provide a secure environment for handling sensitive personal data while maintaining flexibility through configuration options.

---

