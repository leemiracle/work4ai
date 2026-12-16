<!-- source: DeepWiki mcp.deepwiki.com · repo GreaterWMS/GreaterWMS · page 2 Backend System · fetched 2026-11-17 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [greaterwms/__init__.py](greaterwms/__init__.py)
- [greaterwms/asgi.py](greaterwms/asgi.py)
- [greaterwms/settings.py](greaterwms/settings.py)
- [greaterwms/urls.py](greaterwms/urls.py)
- [greaterwms/views.py](greaterwms/views.py)
- [requirements.txt](requirements.txt)
- [utils/auth.py](utils/auth.py)
- [utils/throttle.py](utils/throttle.py)

</details>



This document provides a technical overview of the Django-based backend system that powers GreaterWMS. It covers the architecture, key components, request handling flow, and other technical aspects of the backend implementation. For information about the frontend system, see [Frontend System](#3).

## Core Architecture

The GreaterWMS backend is built on Django and Django REST Framework (DRF), using an ASGI-compatible server to handle both HTTP requests and WebSocket connections. The system follows a modular architecture with distinct components for business logic, data access, and API endpoints.

```mermaid
graph TB
    subgraph "Client Request Flow"
        Client["Client Request"]
        RESTful["RESTful API"]
        WebSockets["WebSockets"]
        Auth["Authentication Layer"]
        Throttle["Rate Limiting"]
        BusinessModules["Business Modules"]
        Database[(Database)]
    end

    Client --> RESTful
    Client --> WebSockets
    RESTful --> Auth
    WebSockets --> Auth
    Auth --> Throttle
    Throttle --> BusinessModules
    BusinessModules --> Database
```

Sources: [greaterwms/settings.py:176-193](), [greaterwms/asgi.py:11-18](), [utils/auth.py:4-20]()

## Django Application Setup

The backend system consists of multiple Django applications, each responsible for a specific business domain or system function. The system uses Django 4.1.2 with numerous installed applications to provide warehouse management functionality.

```mermaid
graph TB
    subgraph "Core System Setup"
        Django["Django 4.1.2"]
        DRF["Django REST Framework"]
        ASGI["ASGI Handler"]
        Database[(SQLite Database)]
    end

    subgraph "Business Modules"
        direction LR
        Goods["Goods Management"]
        Stock["Stock Management"]
        ASN["Inbound (ASN)"]
        DN["Outbound (DN)"]
        Warehouse["Warehouse Management"]
        CycleCount["Cycle Count"]
        User["User Management"]
    end

    subgraph "Support Modules"
        direction LR
        Upload["Upload Center"]
        Payment["Payment Processing"]
        Scanner["Scanner Integration"]
        Dashboard["Dashboard"]
    end

    Django --> DRF
    Django --> ASGI
    Django --> Database
    Django --> Business["Business Modules"]
    Django --> Support["Support Modules"]
    Business --> Goods
    Business --> Stock
    Business --> ASN
    Business --> DN
    Business --> Warehouse
    Business --> CycleCount
    Business --> User
    Support --> Upload
    Support --> Payment
    Support --> Scanner
    Support --> Dashboard
```

Sources: [greaterwms/settings.py:23-65](), [greaterwms/urls.py:15-56]()

## Application and URL Structure

The system follows a modular URL structure, with each module having its own URL namespace. All API endpoints are organized by business function, making the system easy to extend and maintain.

| Module | Purpose | URL Prefix |
|--------|---------|------------|
| ASN | Inbound management | `/asn/` |
| DN | Outbound management | `/dn/` |
| Stock | Inventory management | `/stock/` |
| Goods | Product management | `/goods/` |
| Binset | Storage location management | `/binset/` |
| Warehouse | Warehouse configuration | `/warehouse/` |
| Staff | Staff management | `/staff/` |
| Customer | Customer management | `/customer/` |
| Supplier | Supplier management | `/supplier/` |
| Authentication | User login/registration | `/login/`, `/register/` |
| File Operations | File uploads | `/uploadfile/` |

Sources: [greaterwms/urls.py:15-56]()

## Request Handling Flow

When a request reaches the system, it passes through several layers before reaching the business logic and returning a response. This architecture ensures security, performance, and maintainability.

```mermaid
sequenceDiagram
    participant Client
    participant ASGI as "ASGI Server"
    participant URL as "URL Dispatcher"
    participant Auth as "Authentication"
    participant Throttle as "Rate Limiting"
    participant View as "View Logic"
    participant Model as "Database Models"
    
    Client->>ASGI: HTTP/WebSocket Request
    ASGI->>URL: Route Request
    URL->>Auth: Validate Token
    
    alt Invalid Token
        Auth-->>Client: 401 Unauthorized
    else Valid Token
        Auth->>Throttle: Check Rate Limits
        
        alt Rate Limit Exceeded
            Throttle-->>Client: 429 Too Many Requests
        else Within Rate Limits
            Throttle->>View: Process Request
            View->>Model: Data Operations
            Model-->>View: Return Data
            View-->>Client: HTTP Response
        end
    end
```

Sources: [greaterwms/asgi.py:11-18](), [utils/auth.py:4-20](), [utils/throttle.py:9-150]()

## Authentication System

The system uses a token-based authentication mechanism. Each request must include a token in the HTTP headers, which is validated against the user database. This approach secures all API endpoints while allowing for stateless operation.

```mermaid
graph TB
    subgraph "Authentication Flow"
        Request["Incoming Request"]
        TokenCheck{"Token Present?"}
        UserCheck{"User Exists?"}
        Auth["Authorize Request"]
        Reject["Reject Request"]
    end
    
    Request --> TokenCheck
    TokenCheck -->|Yes| UserCheck
    TokenCheck -->|No| Reject
    UserCheck -->|Yes| Auth
    UserCheck -->|No| Reject
```

Sources: [utils/auth.py:4-20](), [greaterwms/settings.py:190]()

The key implementation is in the `Authtication` class which extracts the token from the request header, validates it against the database, and either allows the request to proceed or raises an exception.

## Rate Limiting

To prevent API abuse and ensure system stability, GreaterWMS implements a comprehensive rate limiting system. Different HTTP methods have different throttling limits that can be configured.

| HTTP Method | Default Limit | Configuration Setting |
|-------------|---------------|----------------------|
| GET | 500 requests | `GET_THROTTLE` |
| POST | 500 requests | `POST_THROTTLE` |
| PUT | 500 requests | `PUT_THROTTLE` |
| PATCH | 500 requests | `PATCH_THROTTLE` |
| DELETE | 500 requests | `DELETE_THROTTLE` |

Sources: [utils/throttle.py:9-150](), [greaterwms/settings.py:350-354]()

## REST API Configuration

The REST API is configured using Django REST Framework with custom settings for authentication, permissions, throttling, and content negotiation. The system also generates interactive API documentation using drf-spectacular.

```mermaid
graph TB
    subgraph "REST Framework Configuration"
        DRF["Django REST Framework"]
        Auth["Custom Authentication"]
        Throttle["Throttling"]
        Permission["Permissions"]
        Parser["Request Parsers"]
        Renderer["Response Renderers"]
    end
    
    DRF --> Auth
    DRF --> Throttle
    DRF --> Permission
    DRF --> Parser
    DRF --> Renderer
    
    subgraph "API Documentation"
        Spectacular["drf-spectacular"]
        Swagger["Swagger UI"]
        Redoc["ReDoc"]
    end
    
    DRF --> Spectacular
    Spectacular --> Swagger
    Spectacular --> Redoc
```

Sources: [greaterwms/settings.py:172-242](), [greaterwms/urls.py:58-63]()

## Database Configuration

The system uses SQLite as the default database, but can be configured to use other databases supported by Django (PostgreSQL, MySQL, etc.). The database models are defined across multiple Django applications, each handling a specific business domain.

Sources: [greaterwms/settings.py:103-111]()

## WebSocket Support

In addition to REST API endpoints, the system supports WebSocket connections for real-time communication. WebSocket handling is implemented using the Django Channels (Daphne) ASGI server.

```mermaid
graph TB
    subgraph "WebSocket Handling"
        WSClient["WebSocket Client"]
        ASGIServer["ASGI Server (Daphne)"]
        WSHandler["WebSocket Handler"]
        Django["Django Application"]
    end
    
    WSClient --> ASGIServer
    ASGIServer --> WSHandler
    WSHandler --> Django
```

Sources: [greaterwms/asgi.py:4-18]()

## Internationalization Support

The system includes support for internationalization (i18n), with templates for different languages. The backend renders files with language-specific content for goods, suppliers, and customers.

Sources: [greaterwms/__init__.py:25-65](), [greaterwms/settings.py:137-145]()

## Static and Media File Handling

The backend system manages both static files (CSS, JavaScript, etc.) and media files (uploaded documents, images, etc.). Static files are served directly by the application in development and can be configured for production deployment with a web server like Nginx.

Sources: [greaterwms/settings.py:149-158](), [greaterwms/views.py:7-47]()

## Logging System

A comprehensive logging system is configured to track application activities and errors. Logs are stored in rotating files with different levels (INFO, ERROR) and formats.

```mermaid
graph TB
    subgraph "Logging Configuration"
        Logger["Django Logger"]
        ConsoleHandler["Console Handler"]
        FileHandler["File Handler"]
        ErrorHandler["Error Handler"]
        LogFiles[("Log Files")]
    end
    
    Logger --> ConsoleHandler
    Logger --> FileHandler
    Logger --> ErrorHandler
    FileHandler --> LogFiles
    ErrorHandler --> LogFiles
```

Sources: [greaterwms/settings.py:244-312]()

## Cross-Origin Resource Sharing (CORS)

The system is configured to allow cross-origin requests from any domain, which is essential for frontend applications running on different domains or ports. This is implemented using the django-cors-headers package.

Sources: [greaterwms/settings.py:314-344]()

## API Documentation

The system provides comprehensive API documentation through Swagger UI and ReDoc interfaces. These interfaces are generated automatically from the API endpoints and are accessible through specific URL paths.

| Documentation Type | URL Path |
|-------------------|----------|
| API Schema | `/api/` |
| Swagger UI | `/api/debug/` |
| ReDoc | `/api/docs/` |

Sources: [greaterwms/urls.py:58-63](), [greaterwms/settings.py:160-170]()

## Development and Deployment

The backend system is designed to work in both development and production environments. In development, Django's built-in server can be used, while production deployments typically use an ASGI server like Daphne behind a reverse proxy like Nginx.

Sources: [greaterwms/asgi.py:4-18](), [greaterwms/settings.py:15-16]()

---

