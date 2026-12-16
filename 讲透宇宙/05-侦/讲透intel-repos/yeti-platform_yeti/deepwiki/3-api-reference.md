<!-- source: DeepWiki mcp.deepwiki.com · repo yeti-platform/yeti · page 3 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/events/__init__.py](core/events/__init__.py)
- [core/events/producer.py](core/events/producer.py)
- [core/logger.py](core/logger.py)
- [core/schemas/user.py](core/schemas/user.py)
- [core/web/apiv2/auth.py](core/web/apiv2/auth.py)
- [core/web/apiv2/bloom.py](core/web/apiv2/bloom.py)
- [core/web/apiv2/system.py](core/web/apiv2/system.py)
- [core/web/apiv2/users.py](core/web/apiv2/users.py)
- [core/web/webapp.py](core/web/webapp.py)
- [tests/apiv2/auth.py](tests/apiv2/auth.py)
- [tests/apiv2/bloom.py](tests/apiv2/bloom.py)
- [tests/apiv2/graph.py](tests/apiv2/graph.py)
- [tests/apiv2/system.py](tests/apiv2/system.py)
- [tests/apiv2/tags.py](tests/apiv2/tags.py)
- [tests/apiv2/tasks.py](tests/apiv2/tasks.py)
- [tests/apiv2/templates.py](tests/apiv2/templates.py)
- [tests/apiv2/users.py](tests/apiv2/users.py)
- [tests/core_tests/events.py](tests/core_tests/events.py)
- [tests/schemas/user.py](tests/schemas/user.py)
- [yeti.conf.sample](yeti.conf.sample)
- [yetictl/cli.py](yetictl/cli.py)

</details>



This document provides a comprehensive reference for the YETI Platform's REST API. The API enables programmatic access to YETI's threat intelligence data and functionality, allowing integration with other security tools and automation of threat intelligence workflows.

## API Structure and Base URL

All API endpoints are accessible under the base path `/api/v2`. The API is organized into logical modules that correspond to YETI's core data types and functionalities.

```mermaid
graph TD
    Client["Client"] -->|"HTTP Requests"| API["YETI API (/api/v2)"]
    
    API --> Auth["/auth"]
    API --> Audit["/audit"]
    API --> Observables["/observables"]
    API --> Entities["/entities"]
    API --> Indicators["/indicators"]
    API --> Tags["/tags"]
    API --> DFIQ["/dfiq"]
    API --> Tasks["/tasks"]
    API --> Graph["/graph"]
    API --> Bloom["/bloom"]
    API --> Templates["/templates"]
    API --> Users["/users"]
    API --> Groups["/groups"]
    API --> RBAC["/rbac"]
    API --> System["/system"]
    API --> Import["/import_data"]
    
    subgraph "Authentication Required"
        Observables
        Entities
        Indicators
        Tags
        DFIQ
        Tasks
        Graph
        Bloom
        Templates
        Users
        Groups
        RBAC
        Import
    end
```

Sources: [core/web/webapp.py:10-27](), [core/web/webapp.py:39-134]()

## Authentication Methods

YETI provides multiple authentication mechanisms to support different use cases:

```mermaid
graph TD
    Client["Client"] --> Login["Authentication"]
    Login -->|"Username/Password"| LocalAuth["/api/v2/auth/token"]
    Login -->|"OpenID Connect"| OIDCAuth["/api/v2/auth/oidc-login"]
    Login -->|"API Key"| APIKeyAuth["/api/v2/auth/api-token"]
    
    LocalAuth --> Token["JWT Token"]
    OIDCAuth --> Token
    APIKeyAuth --> Token
    
    Token --> AuthRequest["Authenticated Request"]
    AuthRequest -->|"Authorization: Bearer TOKEN"| API["YETI API"]
    AuthRequest -->|"Cookie: yeti_session=TOKEN"| API
```

### Local Authentication

Local authentication uses username and password stored in the YETI database.

```
POST /api/v2/auth/token
```
Request body:
```json
{
  "username": "your_username",
  "password": "your_password"
}
```
Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

The endpoint also sets a `yeti_session` cookie with the token value for browser-based authentication.

### OIDC Authentication

When configured, YETI supports OpenID Connect for authentication, allowing integration with external identity providers.

```
GET /api/v2/auth/oidc-login
```
This endpoint redirects to the configured identity provider for authentication.

```
POST /api/v2/auth/oidc-callback-token
```
Used for programmatic OIDC authentication, where you provide the ID token obtained from the identity provider.

### API Key Authentication

For automation and integration with other tools, YETI supports API key authentication.

```
POST /api/v2/auth/api-token
```
Headers:
```
x-yeti-apikey: YOUR_API_KEY
```
Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

Sources: [core/web/apiv2/auth.py:47-63](), [core/web/apiv2/auth.py:238-268](), [core/web/apiv2/auth.py:271-316](), [core/schemas/user.py:81-98]()

## Using Authentication Tokens

Once you have obtained a token, you can use it in subsequent requests in either of the following ways:

1. **Authorization Header**:
   ```
   Authorization: Bearer YOUR_JWT_TOKEN
   ```

2. **Cookie** (Browser Sessions):
   ```
   Cookie: yeti_session=YOUR_JWT_TOKEN
   ```

All API endpoints except for `/api/v2/auth` and `/api/v2/system/config` require authentication.

Sources: [core/web/webapp.py:43-134](), [core/web/apiv2/auth.py:71-101]()

## Role-Based Access Control

YETI implements role-based access control (RBAC) to manage permissions. The system can be configured to enable or disable RBAC through the configuration file.

```mermaid
graph TD
    User["User"] -->|"has"| GlobalRole["Global Role"]
    User -->|"belongs to"| Group["Group"]
    Group -->|"has permissions on"| Objects["YETI Objects"]
    
    subgraph "Role Types"
        Reader["Reader (Read-only)"]
        Writer["Writer (Create/Edit)"]
        Owner["Owner (Full Control)"]
        Admin["Admin (System Admin)"]
    end
```

When RBAC is enabled, permissions are checked at the API level, with endpoints requiring specific user roles to access resources.

Sources: [core/web/apiv2/auth.py:114-130](), [core/schemas/user.py:122-144](), [yeti.conf.sample:46-61]()

## API Endpoints Overview

### Observables API

Endpoints for managing observables (atomic threat intelligence data like IPs, domains, hashes).

```
/api/v2/observables
```

### Entities API

Endpoints for managing entities (higher-level threat intelligence concepts like threat actors, malware).

```
/api/v2/entities
```

### Indicators API

Endpoints for managing indicators (patterns that identify potential threats, like YARA rules, regex).

```
/api/v2/indicators
```

### Graph API

The Graph API allows you to query and manipulate the relationships between objects in YETI.

```
/api/v2/graph
```

Key endpoints include:

- `/api/v2/graph/search` - Search for neighbors in the graph
- `/api/v2/graph/add` - Add a relationship between objects
- `/api/v2/graph/match` - Match observables against the database

Example for graph search:

```json
{
  "source": "observable--c34a5684a8cc40259cc0d8da61b13db7",
  "hops": 2,
  "graph": "links",
  "direction": "any",
  "include_original": true
}
```

Sources: [tests/apiv2/graph.py:44-84](), [tests/apiv2/graph.py:199-242](), [tests/apiv2/graph.py:286-319]()

### DFIQ API

API for Digital Forensics Intelligence Quotient objects.

```
/api/v2/dfiq
```

### Tasks API

Endpoints for managing and executing tasks, including feeds, analytics, and exports.

```
/api/v2/tasks
```

Key endpoints include:

- `/api/v2/tasks/search` - Search for tasks
- `/api/v2/tasks/{task_name}/toggle` - Enable or disable a task
- `/api/v2/tasks/{task_name}/run` - Run a task, optionally with parameters

Example for running a task with parameters:

```json
{
  "params": {
    "value": "test"
  }
}
```

Sources: [tests/apiv2/tasks.py:45-83](), [tests/apiv2/tasks.py:110-125]()

### Templates API

API for managing and rendering templates for reports and exports.

```
/api/v2/templates
```

Key endpoints include:

- `/api/v2/templates/search` - Search for templates
- `/api/v2/templates/render` - Render a template with specified data

Sources: [tests/apiv2/templates.py:50-55](), [tests/apiv2/templates.py:75-112]()

### Users API

API for user management (admin functionality).

```
/api/v2/users
```

Key endpoints include:

- `/api/v2/users/search` - Search for users
- `/api/v2/users/toggle` - Enable/disable a user or toggle admin status
- `/api/v2/users/new-api-key` - Generate a new API key for a user
- `/api/v2/users/reset-password` - Reset a user's password

Sources: [core/web/apiv2/users.py:110-295](), [tests/apiv2/users.py:42-56](), [tests/apiv2/users.py:78-101]()

### System API

API for system-level configuration and status.

```
/api/v2/system
```

Key endpoints include:

- `/api/v2/system/config` - Get system configuration
- `/api/v2/system/workers` - Get worker status

Sources: [core/web/apiv2/system.py:36-95](), [tests/apiv2/system.py:19-25]()

### Bloom API

API for checking observables against bloom filters.

```
/api/v2/bloom
```

Key endpoints include:

- `/api/v2/bloom/search` - Check values against bloom filters
- `/api/v2/bloom/search/raw` - Check raw data against bloom filters

Sources: [core/web/apiv2/bloom.py:34-88](), [tests/apiv2/bloom.py:37-77]()

## Common Request/Response Patterns

### Pagination

Most list/search endpoints support pagination with the following parameters:

```json
{
  "page": 0,  // Zero-based page number 
  "count": 50 // Number of items per page
}
```

Sources: [tests/apiv2/templates.py:57-74](), [tests/apiv2/users.py:55-76]()

### Filtering

Most search endpoints support filtering with field-specific parameters:

```json
{
  "name": "search_term",
  "page": 0,
  "count": 50
}
```

More complex filtering is available in graph queries:

```json
{
  "filter": [
    {"key": "value", "value": "test", "operator": "=~"}
  ]
}
```

Sources: [tests/apiv2/graph.py:244-263](), [tests/apiv2/graph.py:265-283]()

### Error Handling

Error responses follow a standard format:

```json
{
  "detail": "Error message"
}
```

Common HTTP status codes:

- `200 OK`: Request successful
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Authentication required or failed
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error

Sources: [core/web/apiv2/auth.py:76-94](), [core/web/apiv2/users.py:116-122](), [tests/apiv2/graph.py:83-121]()

## Audit Logging

YETI implements comprehensive audit logging of API activity. All API requests (except sensitive endpoints) are logged, including:

- Path and method
- Username making the request
- Client IP address
- Status code
- Request body (with sensitive data redacted)

These logs are stored both in the configured log file and in the ArangoDB database for later analysis.

```mermaid
graph LR
    APIRequest["API Request"] -->|"Middleware"| LogHandler["Log Handler"]
    LogHandler -->|"Console Output"| Console["Console"]
    LogHandler -->|"JSON Format"| File["Audit Log File"]
    LogHandler -->|"Store in DB"| ArangoDB["ArangoDB (AuditLog)"]
```

Sources: [core/web/webapp.py:138-196](), [core/logger.py:17-176](), [yeti.conf.sample:9-11]()

## Command-Line API Access

In addition to the HTTP API, YETI provides a command-line interface (`yetictl`) that can perform certain API operations directly:

- User management
- Task execution
- Database migrations

Example of creating a user via CLI:

```bash
yetictl create_user username password --admin
```

Sources: [yetictl/cli.py:26-44](), [yetictl/cli.py:118-144]()

## Configuration

API behavior can be customized through the YETI configuration file, including:

- Authentication methods (local/OIDC)
- Secret key for JWT signing
- Token expiration times
- RBAC settings
- Audit logging configuration

Sources: [core/web/apiv2/auth.py:22-34](), [yeti.conf.sample:19-62]()

---

