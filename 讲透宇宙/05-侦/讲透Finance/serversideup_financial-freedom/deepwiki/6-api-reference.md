<!-- source: DeepWiki mcp.deepwiki.com · repo serversideup/financial-freedom · page 6 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Middleware/TrustProxies.php](app/Http/Middleware/TrustProxies.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [routes/api.php](routes/api.php)

</details>



This document provides a comprehensive overview of the Financial Freedom API system, including the available endpoints, authentication mechanisms, and integration options. The API enables programmatic access to the application's data and functionality for both internal and external client applications.

For information about specific web routes and their controllers, see [Web Routes](#6.1). For detailed information about user authentication implementation, see [Authentication](#6.2).

## API Architecture Overview

Financial Freedom implements a RESTful API using Laravel's routing system with Laravel Sanctum for authentication. The API is designed to provide secure, authenticated access to the application's core functionality.

### API Structure Diagram

```mermaid
graph TD
    Client["Client Application"] --> |"HTTP Request"| APIRoutes["routes/api.php Routes"]
    APIRoutes --> |"auth:sanctum Middleware"| Sanctum["Laravel\Sanctum\Sanctum"]
    Sanctum --> |"Valid Token"| UserEndpoint["GET /api/user Handler"]
    Sanctum --> |"Invalid Token"| Error["401 Unauthorized Response"]
    UserEndpoint --> |"$request->user()"| User["App\Models\User"]
    User --> |"Query"| DB["Database users Table"]
    UserEndpoint --> |"JSON Response"| Client
```

Sources: [routes/api.php:17-19](), [composer.json:13]()

The API currently exposes a limited set of endpoints but is designed to be extensible as the application evolves. All API routes are defined in the `routes/api.php` file and are automatically prefixed with `/api` by Laravel's route service provider.

## Authentication

Financial Freedom uses Laravel Sanctum for API authentication. Sanctum provides a lightweight token-based authentication system suitable for:

- Single Page Applications (SPAs)
- Mobile applications
- Third-party API integrations

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant LoginRoute as "POST /login (AuthController)"
    participant Sanctum as "Laravel\Sanctum\HasApiTokens"
    participant User as "App\Models\User"
    participant DB as "personal_access_tokens Table"
    
    Client->>LoginRoute: POST credentials
    LoginRoute->>User: Attempt to authenticate
    User->>DB: Query user record
    DB->>User: Return user data
    User->>Sanctum: createToken() method
    Sanctum->>DB: Store new token
    DB->>Sanctum: Confirmation
    Sanctum->>LoginRoute: Return token
    LoginRoute->>Client: Return token in response
    
    Note over Client,LoginRoute: For subsequent requests
    
    Client->>APIRoutes: Request with "Authorization: Bearer {token}"
    APIRoutes->>Sanctum: Verify token via middleware
    Sanctum->>DB: Check token validity
    DB->>Sanctum: Token information
    Sanctum->>APIRoutes: Authenticate request
    APIRoutes->>Client: Return requested data
```

Sources: [routes/api.php:17](), [composer.json:13]()

To authenticate, clients must obtain a token by logging in with valid credentials. This token must then be included in the `Authorization` header of subsequent requests using the Bearer token scheme.

## Available Endpoints

Currently, the Financial Freedom API provides the following endpoint:

| Endpoint | Method | Description | Authentication |
|----------|--------|-------------|---------------|
| `/api/user` | GET | Returns the authenticated user's information | Required |

Sources: [routes/api.php:17-19]()

### User Endpoint

The user endpoint retrieves information about the currently authenticated user:

```
GET /api/user
```

**Headers:**
```
Authorization: Bearer {your-token}
```

**Example Response:**
```json
{
  "id": 1,
  "name": "Example User",
  "email": "user@example.com",
  "created_at": "2023-01-01T00:00:00.000000Z",
  "updated_at": "2023-01-01T00:00:00.000000Z"
}
```

This endpoint is protected by the `auth:sanctum` middleware which ensures that only requests with valid authentication tokens can access the data.

Sources: [routes/api.php:17-19]()

## API and Frontend Integration

The Financial Freedom application uses Inertia.js to create a seamless single-page application experience. While most internal interactions use Inertia.js, the API provides an alternative access path, particularly useful for external integrations.

```mermaid
graph TD
    subgraph "Frontend"
        VueComponents["Vue.js Components"]
        InertiaJS["inertiajs/inertia-vue3"]
    end
    
    subgraph "Backend Routes"
        WebRoutes["routes/web.php"]
        APIRoutes["routes/api.php"]
    end
    
    subgraph "Application Logic"
        Controllers["App\Http\Controllers\*"]
        Models["App\Models\*"]
        DB["Database Tables"]
    end
    
    VueComponents --> InertiaJS
    InertiaJS --> WebRoutes
    ExternalApp["External Application"] --> APIRoutes
    
    WebRoutes --> Controllers
    APIRoutes --> Controllers
    Controllers --> Models
    Models --> DB
```

Sources: [composer.json:10-17](), [routes/api.php:1-19]()

## Security Considerations

The API implements several security measures:

1. **Token Authentication**: All endpoints are protected using Laravel Sanctum's token authentication.
2. **HTTPS**: The API should always be accessed over HTTPS in production environments.
3. **Proxy Support**: The application is configured to work correctly when deployed behind load balancers or proxies.

Sources: [app/Http/Middleware/TrustProxies.php:22-27]()

## Planned API Extensions

The Financial Freedom API is designed to be expanded in future releases. Anticipated endpoints include:

| Resource | Methods | Description |
|----------|---------|-------------|
| Accounts | GET, POST, PUT, DELETE | Manage financial accounts |
| Transactions | GET, POST, PUT, DELETE | Record and manage financial transactions |
| Categories | GET, POST, PUT, DELETE | Manage transaction categories |
| Reports | GET | Generate financial reports and analytics |

These endpoints will follow RESTful principles and will be documented in this reference as they become available.

## Error Handling

API responses follow standard HTTP status codes:

| Status Code | Description |
|-------------|-------------|
| 200 | Successful request |
| 400 | Bad request (invalid input) |
| 401 | Unauthorized (invalid or missing authentication) |
| 403 | Forbidden (authenticated but insufficient permissions) |
| 404 | Resource not found |
| 422 | Validation error |
| 500 | Server error |

Error responses include a message field with details about the error.

## Related Documentation

- For specific routes and controllers, see [Web Routes](#6.1)
- For detailed authentication information, see [Authentication](#6.2)
- For information about core features, see [Core Features](#5)

---

