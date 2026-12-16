<!-- source: DeepWiki mcp.deepwiki.com · repo Billionmail/BillionMail · page 8 API Reference · fetched 2026-11-17 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/api/batch_mail/v1/api_mail.go](core/api/batch_mail/v1/api_mail.go)
- [core/api/rbac/v1/auth.go](core/api/rbac/v1/auth.go)
- [core/go.mod](core/go.mod)
- [core/go.sum](core/go.sum)
- [core/internal/cmd/cmd.go](core/internal/cmd/cmd.go)
- [core/internal/consts/consts.go](core/internal/consts/consts.go)
- [core/internal/controller/batch_mail/batch_mail_v1_api_mail_batch_send.go](core/internal/controller/batch_mail/batch_mail_v1_api_mail_batch_send.go)
- [core/internal/controller/batch_mail/batch_mail_v1_api_mail_send.go](core/internal/controller/batch_mail/batch_mail_v1_api_mail_send.go)
- [core/internal/controller/batch_mail/batch_mail_v1_api_overview_stats.go](core/internal/controller/batch_mail/batch_mail_v1_api_overview_stats.go)
- [core/internal/controller/batch_mail/batch_mail_v1_api_templates_create.go](core/internal/controller/batch_mail/batch_mail_v1_api_templates_create.go)
- [core/internal/controller/batch_mail/batch_mail_v1_api_templates_delete.go](core/internal/controller/batch_mail/batch_mail_v1_api_templates_delete.go)
- [core/internal/controller/batch_mail/batch_mail_v1_api_templates_list.go](core/internal/controller/batch_mail/batch_mail_v1_api_templates_list.go)
- [core/internal/controller/batch_mail/batch_mail_v1_api_templates_update.go](core/internal/controller/batch_mail/batch_mail_v1_api_templates_update.go)
- [core/internal/controller/mail_services/mail_services_v1_get_mail_forward_list.go](core/internal/controller/mail_services/mail_services_v1_get_mail_forward_list.go)
- [core/internal/controller/rbac/rbac_v1_auth.go](core/internal/controller/rbac/rbac_v1_auth.go)
- [core/internal/controller/rbac/rbac_v1_get_validate_code.go](core/internal/controller/rbac/rbac_v1_get_validate_code.go)
- [core/internal/controller/settings/settings_v1_set_ip_whitelist.go](core/internal/controller/settings/settings_v1_set_ip_whitelist.go)
- [core/internal/model/entity/batch_mail.go](core/internal/model/entity/batch_mail.go)
- [core/internal/service/contact/contact.go](core/internal/service/contact/contact.go)
- [core/internal/service/database_initialization/batch_mail.go](core/internal/service/database_initialization/batch_mail.go)
- [core/internal/service/dockerapi/dockerapi.go](core/internal/service/dockerapi/dockerapi.go)
- [core/internal/service/phpfpm/phpfpm.go](core/internal/service/phpfpm/phpfpm.go)
- [core/internal/service/public/common.go](core/internal/service/public/common.go)
- [core/internal/service/rbac/jwt.go](core/internal/service/rbac/jwt.go)
- [core/main.go](core/main.go)

</details>



This document provides complete API reference documentation for programmatic integration with BillionMail. It covers authentication mechanisms, batch mail sending endpoints, and management APIs.

For information about the frontend application that consumes these APIs, see [Frontend Application](#7). For details on the underlying email sending infrastructure, see [Email Sending Pipeline](#4.5).

## API Architecture Overview

BillionMail exposes two primary API surfaces:

1. **Batch Mail API** - External API for programmatic email sending using API keys
2. **Management API** - Authenticated endpoints for system administration using JWT tokens

```mermaid
graph TB
    subgraph "API Clients"
        ExtClient["External Applications"]
        WebUI["Web UI SPA"]
    end
    
    subgraph "API Gateway - core/internal/cmd/cmd.go"
        HTTPServer["HTTP Server<br/>GoFrame ghttp.Server"]
        SafePath["SafePath Middleware<br/>cmd.go:159-206"]
        IPWhitelist["IP Whitelist Middleware<br/>middleware.IPWhitelist"]
    end
    
    subgraph "Authentication Layer"
        JWTMiddleware["JWT Middleware<br/>rbac.JWT().JWTAuthMiddleware"]
        APIKeyAuth["API Key Validation<br/>getApiTemplateByKey()"]
        SessionMgr["Session Management<br/>Redis-backed"]
    end
    
    subgraph "API Endpoints"
        AuthAPI["Authentication API<br/>/api/login, /api/logout"]
        BatchMailAPI["Batch Mail API<br/>/api/batch_mail/api/*"]
        DomainsAPI["Domains API<br/>/api/domains/*"]
        RelayAPI["Relay API<br/>/api/relay/*"]
        ContactAPI["Contact API<br/>/api/contact/*"]
        TemplateAPI["Template API<br/>/api/email_template/*"]
    end
    
    subgraph "Controllers"
        RBACCtrl["rbac.ControllerV1"]
        BatchMailCtrl["batch_mail.ControllerV1"]
        DomainsCtrl["domains.ControllerV1"]
    end
    
    subgraph "Services"
        JWTService["rbac.JWTService<br/>Token generation/validation"]
        MailService["mail_service.EmailSender"]
        ContactService["contact.Service"]
    end
    
    subgraph "Data Layer"
        PostgreSQL[("PostgreSQL<br/>api_templates<br/>api_mail_logs<br/>api_ip_whitelist")]
        Redis[("Redis<br/>JWT blacklist<br/>Session cache")]
    end
    
    ExtClient -->|"API Key"| HTTPServer
    WebUI -->|"JWT Token"| HTTPServer
    
    HTTPServer --> SafePath
    SafePath --> IPWhitelist
    IPWhitelist --> JWTMiddleware
    
    JWTMiddleware -->|"Exempt"| BatchMailAPI
    JWTMiddleware -->|"Exempt"| AuthAPI
    JWTMiddleware -->|"Required"| DomainsAPI
    JWTMiddleware -->|"Required"| RelayAPI
    JWTMiddleware -->|"Required"| ContactAPI
    JWTMiddleware -->|"Required"| TemplateAPI
    
    BatchMailAPI --> APIKeyAuth
    APIKeyAuth --> BatchMailCtrl
    
    AuthAPI --> RBACCtrl
    DomainsAPI --> DomainsCtrl
    
    RBACCtrl --> JWTService
    BatchMailCtrl --> MailService
    
    JWTService --> Redis
    MailService --> PostgreSQL
    ContactService --> PostgreSQL
    
    APIKeyAuth --> PostgreSQL
```

**Sources:** [core/internal/cmd/cmd.go:52-469](), [core/internal/service/rbac/jwt.go:188-261]()

## Authentication

BillionMail supports two authentication mechanisms depending on the use case:

| Mechanism | Use Case | Token Location | Expiry |
|-----------|----------|----------------|--------|
| JWT Token | Web UI & Management API | `Authorization` header | 24 hours (configurable) |
| API Key | Batch Mail API | `x-api-key` header | Never (unless configured) |

### JWT Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as "/api/login"
    participant JWT as "rbac.JWTService"
    participant DB as "PostgreSQL"
    participant Redis
    
    Client->>API: POST /api/login<br/>{username, password}
    API->>DB: Verify credentials
    DB-->>API: Account details
    API->>DB: Get account roles
    DB-->>API: Role list
    API->>JWT: GenerateToken(accountId, username, roles)
    JWT->>JWT: Create JWTCustomClaims<br/>ExpiresAt: now + AccessExpiry
    JWT-->>API: token, expiryTime
    API->>JWT: GenerateRefreshToken()
    JWT-->>API: refreshToken
    API->>Redis: Cache roles (20s TTL)
    API-->>Client: {token, refreshToken, ttl, accountInfo}
    
    Note over Client,Redis: Subsequent Requests
    
    Client->>API: GET /api/domains/list<br/>Authorization: Bearer <token>
    API->>JWT: ParseToken(tokenString)
    JWT->>JWT: Verify signature & expiry
    JWT->>Redis: Check JWT blacklist
    Redis-->>JWT: Not blacklisted
    JWT-->>API: JWTCustomClaims
    API->>Redis: Get cached roles
    Redis-->>API: Role list
    API-->>Client: Response data
```

**Sources:** [core/internal/controller/rbac/rbac_v1_auth.go:17-138](), [core/internal/service/rbac/jwt.go:59-82]()

#### Login Endpoint

**Endpoint:** `POST /api/login`

**Request Body:**
```json
{
  "username": "admin",
  "password": "securepassword",
  "validate_code_id": "optional-captcha-id",
  "validate_code": "optional-captcha-value"
}
```

**Response:**
```json
{
  "success": true,
  "code": 0,
  "msg": "Login successful",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "ttl": 86400,
    "accountInfo": {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "status": 1,
      "lang": "en"
    }
  }
}
```

**Implementation Details:**
- Login attempts are tracked per client IP in Redis cache
- After 5 failed attempts, CAPTCHA validation is required
- After exceeding max retries, account is blocked for 300 seconds
- Successful login clears retry counter

**Sources:** [core/internal/controller/rbac/rbac_v1_auth.go:17-138](), [core/api/rbac/v1/auth.go:9-32]()

#### JWT Token Structure

The `JWTCustomClaims` structure [core/internal/service/rbac/jwt.go:20-26]() contains:

```go
type JWTCustomClaims struct {
    AccountId int64    // Account identifier
    Username  string   // Username
    Roles     []string // List of role names
    ApiToken  bool     // Whether this is an API token (never expires)
    jwt.RegisteredClaims
}
```

#### Logout Endpoint

**Endpoint:** `POST /api/logout`

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "success": true,
  "code": 0,
  "msg": "Logout successful"
}
```

**Implementation:** Adds the token to a Redis blacklist with TTL equal to remaining token lifetime.

**Sources:** [core/internal/controller/rbac/rbac_v1_auth.go:141-169](), [core/internal/service/rbac/jwt.go:165-173]()

#### Refresh Token Endpoint

**Endpoint:** `POST /api/refresh-token`

**Request Body:**
```json
{
  "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response:**
```json
{
  "success": true,
  "code": 0,
  "msg": "Token refreshed successfully",
  "data": {
    "token": "new-access-token",
    "refreshToken": "new-refresh-token",
    "ttl": 604800
  }
}
```

**Sources:** [core/internal/controller/rbac/rbac_v1_auth.go:172-205]()

### API Key Authentication

API keys are used for the Batch Mail API to allow external applications to send emails without requiring interactive login.

```mermaid
graph LR
    subgraph "API Key Creation"
        Admin["Administrator"] --> WebUI["Web UI"]
        WebUI --> CreateAPI["POST /api/batch_mail/api/create"]
        CreateAPI --> GenKey["generateApiKey()<br/>32 random bytes"]
        GenKey --> DBInsert["Insert api_templates"]
    end
    
    subgraph "API Key Usage"
        ExtApp["External Application"] --> SendReq["POST /api/batch_mail/api/send<br/>x-api-key: <key>"]
        SendReq --> Validate["getApiTemplateByKey()"]
        Validate --> CheckDB["Query api_templates<br/>WHERE api_key=? AND active=1"]
        CheckDB --> CheckIP["CheckClientIP()"]
        CheckIP --> IPWhitelist["Query api_ip_whitelist"]
        IPWhitelist --> Process["Process email send"]
    end
    
    DBInsert -.-> CheckDB
```

**API Key Properties:**
- 64-character hexadecimal string (32 random bytes)
- Stored in `api_templates` table
- Can be associated with IP whitelist
- Can have expiration time (optional)
- Linked to specific email template and group

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_api_templates_create.go:18-24](), [core/internal/controller/batch_mail/batch_mail_v1_api_mail_send.go:135-143]()

## Batch Mail API

The Batch Mail API enables external applications to send emails programmatically using pre-configured templates and API keys. This is the primary integration point for applications that need to send transactional or marketing emails.

### API Template Management

Before using the Batch Mail API, administrators must create API templates through the web interface. Each template defines:

- Email template to use
- Subject line
- Sender address and name
- Contact group association
- Tracking settings (open/click)
- Unsubscribe options
- IP whitelist (optional)

#### Create API Template

**Endpoint:** `POST /api/batch_mail/api/create`

**Headers:** `Authorization: Bearer <jwt-token>`

**Request Body:**
```json
{
  "api_name": "Newsletter API",
  "template_id": 5,
  "group_id": 10,
  "subject": "Welcome to {{.Subscriber.Attribs.company}}",
  "addresser": "newsletter@example.com",
  "full_name": "Newsletter Team",
  "unsubscribe": 1,
  "track_open": 1,
  "track_click": 1,
  "active": 1,
  "expire_time": 0,
  "ip_whitelist": ["203.0.113.10", "203.0.113.11"]
}
```

**Response:**
```json
{
  "success": true,
  "code": 0,
  "msg": "Create API successfully"
}
```

**Implementation:** The system generates a 64-character API key using [core/internal/controller/batch_mail/batch_mail_v1_api_templates_create.go:18-24]().

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_api_templates_create.go:26-114](), [core/api/batch_mail/v1/api_mail.go:93-113]()

#### Update API Template

**Endpoint:** `POST /api/batch_mail/api/update`

**Headers:** `Authorization: Bearer <jwt-token>`

**Request Body:**
```json
{
  "id": 3,
  "api_name": "Updated Newsletter API",
  "template_id": 5,
  "group_id": 10,
  "subject": "Welcome!",
  "addresser": "news@example.com",
  "full_name": "News Team",
  "unsubscribe": 1,
  "track_open": 1,
  "track_click": 1,
  "active": 1,
  "expire_time": 0,
  "reset_key": false,
  "ip_whitelist": ["203.0.113.10"]
}
```

**Response:**
```json
{
  "success": true,
  "code": 0,
  "msg": "Update API successfully"
}
```

**Note:** Set `reset_key: true` to generate a new API key.

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_api_templates_update.go:16-118](), [core/api/batch_mail/v1/api_mail.go:115-137]()

#### List API Templates

**Endpoint:** `GET /api/batch_mail/api/list`

**Headers:** `Authorization: Bearer <jwt-token>`

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page
- `keyword` (string): Search in API name
- `active` (int): Filter by active status (-1 for all, 0 for inactive, 1 for active)
- `start_time` (int): Unix timestamp for statistics filtering
- `end_time` (int): Unix timestamp for statistics filtering

**Response:**
```json
{
  "success": true,
  "code": 0,
  "msg": "Get API list successfully",
  "data": {
    "total": 5,
    "list": [
      {
        "id": 3,
        "api_key": "a1b2c3d4e5f6...",
        "api_name": "Newsletter API",
        "template_id": 5,
        "group_id": 10,
        "subject": "Welcome!",
        "addresser": "newsletter@example.com",
        "full_name": "Newsletter Team",
        "unsubscribe": 1,
        "track_open": 1,
        "track_click": 1,
        "active": 1,
        "create_time": 1672531200,
        "update_time": 1672531200,
        "send_count": 1500,
        "success_count": 1485,
        "fail_count": 15,
        "open_rate": 45.2,
        "click_rate": 12.8,
        "delivery_rate": 99.0,
        "bounce_rate": 1.0,
        "ip_whitelist": ["203.0.113.10", "203.0.113.11"],
        "server_addresser": "https://mail.example.com/api/batch_mail/api/send"
      }
    ]
  }
}
```

**Statistics Calculation:** The endpoint aggregates data from `api_mail_logs`, `mailstat_send_mails`, `mailstat_opened`, and `mailstat_clicked` tables.

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_api_templates_list.go:11-146](), [core/api/batch_mail/v1/api_mail.go:37-69]()

#### Delete API Template

**Endpoint:** `POST /api/batch_mail/api/delete`

**Headers:** `Authorization: Bearer <jwt-token>`

**Request Body:**
```json
{
  "id": 3
}
```

**Response:**
```json
{
  "success": true,
  "code": 0,
  "msg": "Delete API successfully"
}
```

**Note:** This also deletes all associated `api_mail_logs` records in a transaction.

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_api_templates_delete.go:14-57]()

### Sending Emails via API

#### Single Email Send

**Endpoint:** `POST /api/batch_mail/api/send`

**Headers:** `x-api-key: <api-key>`

**Request Body:**
```json
{
  "addresser": "newsletter@example.com",
  "recipient": "user@example.com",
  "attribs": {
    "first_name": "John",
    "last_name": "Doe",
    "company": "Acme Inc",
    "custom_field": "value"
  }
}
```

**Response:**
```json
{
  "success": true,
  "code": 0,
  "msg": "Email sent successfully"
}
```

**Error Codes:**
- `1001`: Invalid API key
- `1002`: IP not allowed
- `1003`: Invalid recipient
- `1004`: Email template does not exist
- `1005`: Failed to record email log

**Processing Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant API as "ApiMailSend()"
    participant Auth as "getApiTemplateByKey()"
    participant IPCheck as "CheckClientIP()"
    participant Contact as "contact.AddContactToGroup()"
    participant Queue as "recordApiMailLog()"
    participant Timer as "Background Timer"
    participant Sender as "mail_service.EmailSender"
    
    Client->>API: POST /api/batch_mail/api/send
    API->>Auth: Validate API key
    Auth->>Auth: Query api_templates
    Auth-->>API: ApiTemplate
    API->>IPCheck: Check client IP
    IPCheck->>IPCheck: Query api_ip_whitelist
    IPCheck-->>API: IP allowed
    API->>Contact: Add/update contact in group
    Contact-->>API: Contact created
    API->>Queue: Record to api_mail_logs (status=0)
    Queue->>Queue: Generate message_id
    Queue-->>API: Logged
    API-->>Client: Success response
    
    Note over Timer,Sender: Asynchronous Processing
    
    Timer->>Queue: Fetch pending emails (status=0)
    Queue-->>Timer: Email records
    Timer->>Sender: Send emails
    Sender->>Sender: Template rendering<br/>Link tracking<br/>SMTP send
    Sender-->>Timer: Success/Failure
    Timer->>Queue: Update status to 2 (sent) or 3 (failed)
```

**Key Implementation Details:**

1. **Contact Management:** If `group_id` is specified in the API template, recipients are added to that group. Otherwise, a dedicated group `api_group_{api_id}` is created [core/internal/controller/batch_mail/batch_mail_v1_api_mail_send.go:66-84]().

2. **Message ID Generation:** Each email gets a unique message ID before queuing [core/internal/controller/batch_mail/batch_mail_v1_api_mail_send.go:107-114]().

3. **Queue-Based Processing:** Emails are queued in `api_mail_logs` with `status=0` and processed asynchronously by background timers (see [Background Services](#9)).

4. **Custom Attributes:** The `attribs` field is stored as JSONB and used for template personalization.

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_api_mail_send.go:20-101](), [core/api/batch_mail/v1/api_mail.go:149-160]()

#### Batch Email Send

**Endpoint:** `POST /api/batch_mail/api/batch_send`

**Headers:** `x-api-key: <api-key>`

**Request Body:**
```json
{
  "addresser": "newsletter@example.com",
  "recipients": [
    "user1@example.com",
    "user2@example.com",
    "user3@example.com"
  ],
  "attribs": {
    "campaign": "spring-sale",
    "discount": "20%"
  }
}
```

**Response:**
```json
{
  "success": true,
  "code": 0,
  "msg": "Batch email send request accepted, 3 emails queued"
}
```

**Implementation:** Processes up to 1000 recipients at a time using batch inserts to `api_mail_logs` [core/internal/controller/batch_mail/batch_mail_v1_api_mail_batch_send.go:130-142]().

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_api_mail_batch_send.go:17-146](), [core/api/batch_mail/v1/api_mail.go:162-173]()

### API Statistics

#### Overview Statistics

**Endpoint:** `GET /api/batch_mail/api/overview_stats`

**Headers:** `Authorization: Bearer <jwt-token>`

**Query Parameters:**
- `start_time` (int): Unix timestamp
- `end_time` (int): Unix timestamp

**Response:**
```json
{
  "success": true,
  "code": 0,
  "msg": "Statistics successful",
  "data": {
    "total_send": 15000,
    "avg_delivery_rate": 98.5,
    "avg_open_rate": 42.3,
    "avg_click_rate": 11.2,
    "avg_bounce_rate": 1.5
  }
}
```

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_api_overview_stats.go:12-105](), [core/api/batch_mail/v1/api_mail.go:71-91]()

## Management API Endpoints

Management APIs are used by the web UI for system administration. All management endpoints require JWT authentication via the `Authorization: Bearer <token>` header.

### Common Response Format

All API responses follow the `StandardRes` structure:

```go
type StandardRes struct {
    Success bool        `json:"success"`
    Code    int         `json:"code"`
    Msg     string      `json:"msg"`
    Data    interface{} `json:"data,omitempty"`
}
```

**Standard Response Codes:**

| Code | Meaning |
|------|---------|
| 0/200 | Success |
| 401 | Not authenticated |
| 402 | Invalid credentials |
| 403 | No permission |
| 404 | Resource not found |
| 412 | Parameter error |
| 500 | Server error |

**Sources:** [core/internal/service/public/common.go:75-151]()

### Domain Management API

For complete domain management documentation, see [Domain Management API](#8.3).

**Key Endpoints:**
- `GET /api/domains/list` - List all domains
- `POST /api/domains/add` - Add new domain
- `POST /api/domains/delete` - Delete domain
- `POST /api/domains/update` - Update domain settings
- `GET /api/domains/dns_records` - Get DNS records for domain

### Contact Management API

**Key Endpoints:**
- `GET /api/contact/groups` - List contact groups
- `POST /api/contact/group/create` - Create contact group
- `GET /api/contact/list` - List contacts with pagination
- `POST /api/contact/import` - Import contacts from CSV/file
- `POST /api/contact/tag/create` - Create tags for segmentation

### Email Template API

**Key Endpoints:**
- `GET /api/email_template/list` - List email templates
- `POST /api/email_template/create` - Create new template
- `POST /api/email_template/update` - Update template
- `POST /api/email_template/delete` - Delete template

### Campaign (Task) API

**Key Endpoints:**
- `GET /api/batch_mail/tasks` - List email campaigns
- `POST /api/batch_mail/create_task` - Create new campaign
- `POST /api/batch_mail/pause_task` - Pause campaign
- `POST /api/batch_mail/resume_task` - Resume campaign
- `GET /api/batch_mail/task_stats` - Get campaign statistics

## Request Lifecycle

```mermaid
graph TB
    subgraph "1. Request Reception"
        Client["Client Request"] --> Server["ghttp.Server"]
        Server --> SafePath["SafePath Hook Check<br/>cmd.go:160-201"]
    end
    
    subgraph "2. Security Checks"
        SafePath --> IPWhitelist["IP Whitelist<br/>middleware.IPWhitelist"]
        IPWhitelist --> SessionCheck["Session Check<br/>safe_path_pass"]
    end
    
    subgraph "3. Route Matching"
        SessionCheck --> Router["Route Matcher"]
        Router --> BatchMailRoute{"/api/batch_mail/api/*"}
        Router --> MgmtRoute{"/api/*"}
    end
    
    subgraph "4. Authentication"
        BatchMailRoute -->|"Exempted"| APIKeyAuth["API Key Validation"]
        MgmtRoute --> JWTAuth["JWT Middleware<br/>jwt.go:188-261"]
        JWTAuth --> ParseToken["ParseToken()"]
        ParseToken --> CheckBlacklist["Check JWT Blacklist<br/>Redis"]
        CheckBlacklist --> LoadRoles["Load Account Roles<br/>20s cache"]
    end
    
    subgraph "5. Controller Execution"
        APIKeyAuth --> BatchMailCtrl["batch_mail.ControllerV1"]
        LoadRoles --> DomainsCtrl["domains.ControllerV1"]
        LoadRoles --> OtherCtrls["Other Controllers"]
    end
    
    subgraph "6. Service Layer"
        BatchMailCtrl --> Services["Service Layer"]
        DomainsCtrl --> Services
        OtherCtrls --> Services
        Services --> Validation["Input Validation"]
        Validation --> BusinessLogic["Business Logic"]
    end
    
    subgraph "7. Data Access"
        BusinessLogic --> DB[("PostgreSQL")]
        BusinessLogic --> Cache[("Redis")]
        BusinessLogic --> External["External Services<br/>Docker, Postfix, etc."]
    end
    
    subgraph "8. Response"
        DB --> Response["Format Response"]
        Cache --> Response
        External --> Response
        Response --> Middleware["Response Middleware<br/>HandleApiResponse"]
        Middleware --> Client
    end
```

**Sources:** [core/internal/cmd/cmd.go:52-469](), [core/internal/service/rbac/jwt.go:188-261](), [core/internal/service/middlewares/response.go]()

## Error Handling

### API Error Response Format

```json
{
  "success": false,
  "code": 1002,
  "msg": "IP not allowed"
}
```

### Batch Mail API Specific Error Codes

| Code | Error | Description |
|------|-------|-------------|
| 1001 | Invalid API Key | API key not found or inactive |
| 1002 | IP Not Allowed | Client IP not in whitelist |
| 1003 | Invalid Recipient | Recipient email format invalid or empty |
| 1004 | Template Not Found | Email template does not exist |
| 1005 | Queue Error | Failed to queue email for sending |

**Sources:** [core/internal/controller/batch_mail/batch_mail_v1_api_mail_send.go:20-101]()

### Standard HTTP Status Codes

BillionMail APIs return appropriate HTTP status codes:

- `200 OK` - Successful request
- `401 Unauthorized` - Missing or invalid JWT token
- `403 Forbidden` - Valid token but insufficient permissions
- `404 Not Found` - Resource does not exist
- `412 Precondition Failed` - Validation error
- `500 Internal Server Error` - Server-side error

## Rate Limiting & Security

### IP Whitelist

API templates can restrict access to specific IP addresses. The system checks client IPs against the `api_ip_whitelist` table [core/internal/controller/batch_mail/batch_mail_v1_api_mail_send.go:145-165]().

**Configuration:**
- Set `ip_whitelist` array when creating/updating API template
- Empty whitelist = all IPs allowed
- Non-empty whitelist = only listed IPs allowed

### SafePath Security

The SafePath mechanism [core/internal/cmd/cmd.go:162-201]() requires users to visit a secret URL before accessing the system:

1. Environment variable `SafePath` defines the secret URL path
2. On first visit to `/{SafePath}`, session flag `safe_path_pass` is set
3. Subsequent API requests check this session flag
4. API token requests (with `ApiToken: true` in claims) bypass this check

### JWT Blacklisting

Logged-out tokens are blacklisted in Redis with keys prefixed `JWT_BLACK_LIST:` [core/internal/service/rbac/jwt.go:165-186]().

**Implementation:**
- Key: `JWT_BLACK_LIST:{token_id}`
- TTL: Remaining time until token expiration
- Checked on every authenticated request

## Code Examples

### cURL Examples

#### Login
```bash
curl -X POST https://mail.example.com/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "password123"
  }'
```

#### Send Email via API Key
```bash
curl -X POST https://mail.example.com/api/batch_mail/api/send \
  -H "x-api-key: a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0e1f2" \
  -H "Content-Type: application/json" \
  -d '{
    "recipient": "user@example.com",
    "attribs": {
      "first_name": "John",
      "company": "Acme Inc"
    }
  }'
```

#### Batch Send
```bash
curl -X POST https://mail.example.com/api/batch_mail/api/batch_send \
  -H "x-api-key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "recipients": [
      "user1@example.com",
      "user2@example.com",
      "user3@example.com"
    ],
    "attribs": {
      "campaign": "newsletter",
      "month": "January"
    }
  }'
```

#### List Domains (JWT)
```bash
curl -X GET https://mail.example.com/api/domains/list \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### Python Example

```python
import requests
import json

# Batch Mail API Client
class BillionMailClient:
    def __init__(self, api_key, base_url):
        self.api_key = api_key
        self.base_url = base_url
    
    def send_email(self, recipient, attribs=None):
        url = f"{self.base_url}/api/batch_mail/api/send"
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        data = {
            "recipient": recipient,
            "attribs": attribs or {}
        }
        response = requests.post(url, headers=headers, json=data)
        return response.json()
    
    def batch_send(self, recipients, attribs=None):
        url = f"{self.base_url}/api/batch_mail/api/batch_send"
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        data = {
            "recipients": recipients,
            "attribs": attribs or {}
        }
        response = requests.post(url, headers=headers, json=data)
        return response.json()

# Usage
client = BillionMailClient(
    api_key="your-api-key-here",
    base_url="https://mail.example.com"
)

# Send single email
result = client.send_email(
    recipient="user@example.com",
    attribs={
        "first_name": "John",
        "company": "Acme Inc"
    }
)
print(result)

# Batch send
result = client.batch_send(
    recipients=["user1@example.com", "user2@example.com"],
    attribs={"campaign": "welcome"}
)
print(result)
```

### JavaScript/Node.js Example

```javascript
const axios = require('axios');

class BillionMailClient {
  constructor(apiKey, baseUrl) {
    this.apiKey = apiKey;
    this.baseUrl = baseUrl;
  }

  async sendEmail(recipient, attribs = {}) {
    try {
      const response = await axios.post(
        `${this.baseUrl}/api/batch_mail/api/send`,
        {
          recipient: recipient,
          attribs: attribs
        },
        {
          headers: {
            'x-api-key': this.apiKey,
            'Content-Type': 'application/json'
          }
        }
      );
      return response.data;
    } catch (error) {
      console.error('Error sending email:', error.response?.data || error.message);
      throw error;
    }
  }

  async batchSend(recipients, attribs = {}) {
    try {
      const response = await axios.post(
        `${this.baseUrl}/api/batch_mail/api/batch_send`,
        {
          recipients: recipients,
          attribs: attribs
        },
        {
          headers: {
            'x-api-key': this.apiKey,
            'Content-Type': 'application/json'
          }
        }
      );
      return response.data;
    } catch (error) {
      console.error('Error batch sending:', error.response?.data || error.message);
      throw error;
    }
  }
}

// Usage
const client = new BillionMailClient(
  'your-api-key-here',
  'https://mail.example.com'
);

// Send single email
client.sendEmail('user@example.com', {
  first_name: 'John',
  company: 'Acme Inc'
}).then(result => console.log(result));

// Batch send
client.batchSend(
  ['user1@example.com', 'user2@example.com'],
  { campaign: 'welcome' }
).then(result => console.log(result));
```

## Database Schema for API System

The Batch Mail API relies on three main tables:

```mermaid
erDiagram
    api_templates ||--o{ api_mail_logs : "has"
    api_templates ||--o{ api_ip_whitelist : "has"
    api_templates }o--|| email_templates : "uses"
    api_templates }o--o| bm_contact_groups : "associated_with"
    
    api_templates {
        int id PK
        varchar api_key UK
        varchar api_name
        int template_id FK
        int group_id FK
        text subject
        varchar addresser
        varchar full_name
        smallint unsubscribe
        smallint track_open
        smallint track_click
        smallint active
        int create_time
        int update_time
        int expire_time
        int last_key_update_time
    }
    
    api_mail_logs {
        int id PK
        int api_id FK
        varchar recipient
        text message_id
        varchar addresser
        smallint status
        text error_message
        jsonb attribs
        int send_time
        int create_time
    }
    
    api_ip_whitelist {
        int id PK
        int api_id FK
        varchar ip
        int create_time
    }
    
    email_templates {
        int id PK
        varchar temp_name
        text content
        text render
        int create_time
    }
    
    bm_contact_groups {
        int id PK
        varchar name
        text description
        int create_time
    }
```

**Status Values in api_mail_logs:**
- `0`: Pending/queued
- `2`: Successfully sent
- `3`: Failed to send

**Sources:** [core/internal/service/database_initialization/batch_mail.go:131-170](), [core/internal/model/entity/batch_mail.go:154-180]()

## API Documentation Generation

BillionMail can optionally generate OpenAPI/Swagger documentation when enabled:

**Configuration:** Set `API_DOC_ENABLED` option to `true` in database [core/internal/cmd/cmd.go:441-450]()

**Endpoints:**
- `/api.json` - OpenAPI JSON specification
- `/swagger` - Swagger UI interface

The documentation is auto-generated from GoFrame tags in API structs [core/api/batch_mail/v1/api_mail.go]().

**Sources:** [core/internal/cmd/cmd.go:441-462]()

---

