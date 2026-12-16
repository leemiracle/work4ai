# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/golangci-lint.yml](.github/workflows/golangci-lint.yml)
- [README.md](README.md)
- [authz/authz.go](authz/authz.go)
- [conf/app.conf](conf/app.conf)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [main.go](main.go)
- [object/adapter.go](object/adapter.go)
- [object/ormer.go](object/ormer.go)
- [object/provider.go](object/provider.go)
- [routers/router.go](routers/router.go)

</details>



Casdoor is an open-source, AI-first Identity and Access Management (IAM) / Single-Sign-On (SSO) platform and AI MCP gateway. It supports a wide array of protocols including OAuth 2.1, OIDC, SAML, CAS, LDAP, SCIM, WebAuthn, TOTP, MFA, and RADIUS. Built with a Go backend using the Beego framework and a React frontend, Casdoor provides centralized identity management and secure access for modern applications and AI/LLM tooling.

For more detailed information about specific components, please refer to their respective child pages:
*   [Architecture](#1.1) — Deep dive into the system structure, request lifecycle, and backend initialization.
*   [Key Concepts](#1.2) — Definitions of Organizations, Users, Applications, and the multi-tenant model.

Sources: [README.md:6-12](), [main.go:36-152]()

## Purpose and Capabilities

Casdoor serves as a centralized identity platform providing the following core capabilities:

| Capability | Description | Protocols/Standards |
|------------|-------------|-------------------|
| **User Authentication** | Multiple methods including passwords, WebAuthn, Face ID, and social providers. | OAuth 2.1, OIDC, SAML, LDAP, CAS |
| **MFA & Security** | Multi-factor authentication via TOTP, SMS, Email, and recovery codes. | TOTP, WebAuthn, RADIUS |
| **Multi-Tenancy** | Strict isolation through an Organization-based model. | Native Multi-tenancy |
| **AI Integration** | Acting as an MCP (Model Context Protocol) gateway for AI tools. | MCP |
| **Access Control** | Granular RBAC and ABAC powered by Casbin. | Casbin |
| **Token Management** | Issuance and validation of various JWT formats. | JWT, OAuth 2.0 |

Sources: [README.md:9-11](), [routers/router.go:47-72](), [README.md:174-183]()

## System Architecture

### High-Level System Architecture
The following diagram illustrates the relationship between the React frontend, the Beego-based backend controllers, and the underlying data layer.

```mermaid
graph TB
    subgraph "Frontend (React)"
        UI["web/src/App.js"]
        Mgmt["web/src/ManagementPage.js"]
    end
    
    subgraph "Backend (Go/Beego)"
        Router["routers/router.go"]
        Controller["controllers/ApiController"]
        Mcp["mcpself/"]
    end
    
    subgraph "Logic & Data"
        Object["object/"]
        Xorm["github.com/xorm-io/xorm"]
        Adapter["object/Adapter"]
    end

    UI -- "REST API" --> Router
    Mgmt -- "REST API" --> Router
    Router --> Controller
    Controller --> Object
    Object --> Adapter
    Adapter --> Xorm
    Router --> Mcp
```

Sources: [routers/router.go:32-45](), [main.go:36-110](), [object/adapter.go:28-45]()

### Bridge: Code Entities to System Components
This diagram maps high-level system components to specific code entities and initialization functions within the repository.

```mermaid
graph LR
    subgraph "Natural Language Space"
        IAM["IAM Platform"]
        DB["Database Layer"]
        Routing["API Routing"]
        Authz["Authorization Engine"]
    end

    subgraph "Code Entity Space"
        InitAPI["routers/InitAPI"]
        Ormer["object/ormer"]
        AuthzInit["authz/InitApi"]
        ApiController["controllers/ApiController"]
    end

    IAM --> ApiController
    DB --> Ormer
    Routing --> InitAPI
    Authz --> AuthzInit
```

Sources: [routers/router.go:32](), [main.go:56-76](), [authz/authz.go:29]()

## Core Components

### Identity and Access Control
Casdoor utilizes `Casbin` for its authorization engine, integrated through the `authz` package and various adapters.

*   **Adapter Management**: The system supports multiple database backends (MySQL, PostgreSQL, MSSQL, SQLite) via `xormadapter`. [object/adapter.go:167-184]()
*   **Enforcer Initialization**: Casdoor manages permissions through `Enforcer` objects which are linked to specific adapters. [authz/authz.go:27-35]()
*   **Initialization**: The backend initializes the database connection and core managers (User, Token, Log) during the `main` startup sequence. [main.go:54-80]()

### Multi-Protocol Support
The platform is designed to be protocol-agnostic, supporting various industry standards through dedicated routes and controllers:
*   **SAML**: Managed via `/api/saml/metadata` and `/api/acs`. [routers/router.go:60-63]()
*   **OIDC/OAuth**: Discovery endpoints and token management via `RootController`. [routers/router.go:39-43]()
*   **LDAP & RADIUS**: Built-in servers for legacy protocol support. [main.go:140-141]()
*   **MCP**: Native support for the Model Context Protocol for AI integrations via the `mcpself` package. [routers/router.go:29]()

### Internationalization (i18n)
Casdoor supports over 20 languages. The backend determines the locale through `getAcceptLanguage` which checks the `Accept-Language` header and falls back to configuration. [conf/app.conf:25-26]()

Sources: [conf/app.conf:25-26]()

## API and Routing
The backend uses Beego's namespaced routing to organize the RESTful API. The main entry point for API definitions is `InitAPI()`. [routers/router.go:32]()

| Endpoint Category | Router Definition | Controller Method |
|-------------------|-------------------|-------------------|
| **Authentication**| `/api/login` | `POST:Login` |
| **User Management**| `/api/get-users` | `GET:GetUsers` |
| **Organization** | `/api/add-organization`| `POST:AddOrganization` |
| **Application** | `/api/get-application` | `GET:GetApplication` |
| **MFA** | `/api/get-captcha-status` | `GET:GetCaptchaStatus` |

Sources: [routers/router.go:47-120]()

For a detailed explanation of how these components interact, see the [Architecture](#1.1) page. For definitions of the data models used (Users, Organizations, etc.), see [Key Concepts](#1.2).

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [Dockerfile](Dockerfile)
- [authz/authz.go](authz/authz.go)
- [build.sh](build.sh)
- [conf/app.conf](conf/app.conf)
- [conf/conf.go](conf/conf.go)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [main.go](main.go)
- [object/adapter.go](object/adapter.go)
- [object/ormer.go](object/ormer.go)
- [object/provider.go](object/provider.go)
- [routers/authz_filter.go](routers/authz_filter.go)
- [routers/auto_signin_filter.go](routers/auto_signin_filter.go)
- [routers/base.go](routers/base.go)
- [routers/cors_filter.go](routers/cors_filter.go)
- [routers/router.go](routers/router.go)
- [web/crowdin.yml](web/crowdin.yml)
- [web/src/components/auth/SendCodeInput.tsx](web/src/components/auth/SendCodeInput.tsx)

</details>



This document explains Casdoor's high-level system architecture, including the separation between frontend and backend components, API routing mechanisms, middleware filters, authorization layers, and the main initialization sequence.

## System Overview

Casdoor is built as a modern web application with a clear separation between frontend and backend components. The backend is written in Go using the Beego framework, while the frontend is a React-based single-page application.

### High-Level Component Diagram
The following diagram illustrates the flow of a request from the React frontend through the Beego middleware stack to the controller and data layers.

```mermaid
graph TD
    subgraph "Frontend Space (React)"
        UI["web/src/AdapterEditPage.js"]
        BACKEND_JS["web/src/backend/AdapterBackend.js"]
    end

    subgraph "Backend Space (Go/Beego)"
        ROUTER["routers/router.go:InitAPI"]
        
        subgraph "Middleware Filters"
            REQUEST_BODY_FILTER["routers/base.go:RequestBodyFilter"]
            CONTENT_TYPE_FILTER["routers/base.go:ContentTypeFilter"]
            UPLOADED_FILE_FILTER["routers/base.go:UploadedFileFilter"]
            STATIC_FILTER["routers/static_filter.go:StaticFilter"]
            AUTO_SIGNIN_FILTER["routers/auto_signin_filter.go:AutoSigninFilter"]
            CORS_FILTER["routers/cors_filter.go:CorsFilter"]
            TIMEOUT_FILTER["routers/base.go:TimeoutFilter"]
            API_FILTER["routers/authz_filter.go:ApiFilter"]
            PROMETHEUS_FILTER["routers/base.go:PrometheusFilter"]
            RECORD_MESSAGE["routers/base.go:RecordMessage"]
            FIELD_VALIDATION_FILTER["routers/base.go:FieldValidationFilter"]
            AFTER_RECORD_MESSAGE["routers/base.go:AfterRecordMessage"]
        end

        subgraph "Controller Layer"
            API_CTRL["controllers/base.go:ApiController"]
            ROOT_CTRL["controllers/base.go:RootController"]
        end

        subgraph "Data Access Layer"
            XORM_ENGINE["object/adapter.go:adapter.engine"]
            XORM_ADAPTER["github.com/casdoor/xorm-adapter/v3"]
        end
    end

    UI --> BACKEND_JS
    BACKEND_JS --> ROUTER
    ROUTER --> REQUEST_BODY_FILTER
    REQUEST_BODY_FILTER --> CONTENT_TYPE_FILTER
    CONTENT_TYPE_FILTER --> UPLOADED_FILE_FILTER
    UPLOADED_FILE_FILTER --> STATIC_FILTER
    STATIC_FILTER --> AUTO_SIGNIN_FILTER
    AUTO_SIGNIN_FILTER --> CORS_FILTER
    CORS_FILTER --> TIMEOUT_FILTER
    TIMEOUT_FILTER --> API_FILTER
    API_FILTER --> PROMETHEUS_FILTER
    PROMETHEUS_FILTER --> RECORD_MESSAGE
    RECORD_MESSAGE --> FIELD_VALIDATION_FILTER
    FIELD_VALIDATION_FILTER --> API_CTRL
    API_CTRL --> AFTER_RECORD_MESSAGE
    AFTER_RECORD_MESSAGE --> XORM_ENGINE
    XORM_ENGINE --> XORM_ADAPTER
```
Sources: [main.go:54-55](), [main.go:101-113](), [routers/router.go:32-45](), [controllers/base.go:26-30](), [object/adapter.go:43-44]()

## Initialization Sequence

The system initialization occurs in `main.go`, setting up the database connection, session providers, and starting background services.

| Sequence | Function/Entity | Purpose |
| :--- | :--- | :--- |
| 1 | `routers.InitAPI()` | Registers all RESTful API routes and namespaces [routers/router.go:32-45](). |
| 2 | `object.InitFlag()` | Initializes various flags and configurations [main.go:55](). |
| 3 | `object.InitAdapter()` | Initializes the primary database connection and XORM adapter [main.go:56](). |
| 4 | `object.CreateTables()` | Syncs the database schema with Go structs [main.go:57](). |
| 5 | `object.InitDb()` | Populates the database with initial data [main.go:59](). |
| 6 | `object.ShouldExportData()` | Checks if data export is requested and performs it [main.go:62-70](). |
| 7 | `object.InitDefaultStorageProvider()` | Initializes the default storage provider [main.go:72](). |
| 8 | `object.InitLogProviders()` | Initializes configured log providers [main.go:73](). |
| 9 | `object.InitLdapAutoSynchronizer()` | Sets up LDAP auto-synchronization [main.go:74](). |
| 10 | `proxy.InitHttpClient()` | Initializes the HTTP client for proxy operations [main.go:75](). |
| 11 | `authz.InitApi()` | Loads the Casbin enforcer and default API policies [authz/authz.go:29-156](). |
| 12 | `object.InitUserManager()` | Initializes the user manager [main.go:77](). |
| 13 | `object.InitFromFile()` | Initializes objects from a file, if configured [main.go:78](). |
| 14 | `object.InitCleanupTokens()` | Sets up a routine to clean up expired tokens [main.go:79](). |
| 15 | `object.InitCleanupRecords()` | Sets up a routine to clean up old records [main.go:80](). |
| 16 | `object.InitCleanupDeviceAuthMap()` | Sets up a routine to clean up device authentication maps [main.go:81](). |
| 17 | `object.InitExpirePermissions()` | Sets up a routine to expire permissions [main.go:82](). |
| 18 | `object.InitSiteMap()` | Initializes the site map for monitoring [main.go:84](). |
| 19 | `web.InsertFilter()` | Registers global middleware (CORS, Auth, Logging) [main.go:101-113](). |
| 20 | `ldap.StartLdapServer()` | Starts the built-in LDAP server [main.go:144](). |
| 21 | `radius.StartRadiusServer()` | Starts the built-in RADIUS server [main.go:145](). |
| 22 | `object.ClearThroughputPerSecond()` | Starts a routine to clear throughput metrics [main.go:146](). |
| 23 | `object.StartWebhookDeliveryWorker()` | Initializes the background worker for webhooks [main.go:149](). |
| 24 | `service.Start()` | Starts other background services if `SiteMap` is not empty [main.go:152](). |

Sources: [main.go:36-156](), [authz/authz.go:29-156]()

## API Routing and Middleware

Casdoor uses Beego's namespaced routing. The primary namespace is `/api`, which includes endpoints for user management, organization settings, and authentication.

### Middleware Filter Chain
Before a request reaches a controller method, it passes through several filters defined in `main.go`:

1.  **RequestBodyFilter**: Caches the request body for later use [routers/base.go:24-30]().
2.  **ContentTypeFilter**: Handles content type parsing [routers/base.go:32-38]().
3.  **UploadedFileFilter**: Processes uploaded files [routers/base.go:40-46]().
4.  **StaticFilter**: Handles serving frontend assets from `web/build` and replaces static URLs or themes dynamically [routers/static_filter.go:138-224]().
5.  **AutoSigninFilter**: Attempts to authenticate the user via `accessToken` query parameters, `Authorization: Bearer` headers, `clientId/clientSecret` basic auth, or `accessKey/accessSecret` [routers/auto_signin_filter.go:28-153]().
6.  **CorsFilter**: Manages Cross-Origin Resource Sharing based on configuration or allowed origins in the database [routers/cors_filter.go:45-114]().
7.  **TimeoutFilter**: Enforces request timeouts [routers/base.go:48-54]().
8.  **ApiFilter (Authz)**: Performs the final authorization check using Casbin. It extracts the subject and object to verify permissions [routers/authz_filter.go:244-270]().
9.  **PrometheusFilter**: Collects Prometheus metrics for API requests [routers/base.go:56-62]().
10. **RecordMessage**: Records audit logs for the request [routers/base.go:64-70]().
11. **FieldValidationFilter**: Validates request fields [routers/base.go:72-76]().
12. **AfterRecordMessage**: Performs actions after the request has been processed and recorded [routers/base.go:78-111]().

### Request Authorization Flow
The `ApiFilter` extracts the subject (user) and object (resource) from the request context and calls the `authz.IsAllowed` function.

```mermaid
sequenceDiagram
    participant C as Client
    participant F as routers/authz_filter.go:ApiFilter
    participant S as routers/authz_filter.go:getSubject
    participant O as routers/authz_filter.go:getObject
    participant A as authz/authz.go:IsAllowed
    participant E as Casbin Enforcer

    C->>F: Request (e.g., POST /api/update-user)
    F->>S: getSubject(ctx)
    S-->>F: subOwner, subName
    F->>O: getObject(ctx)
    O-->>F: objOwner, objName
    F->>A: IsAllowed(subOwner, subName, method, path, objOwner, objName, extra)
    A->>E: Enforce(sub, obj, act)
    E-->>A: Allow/Deny
    A-->>F: Result
    F->>C: 403 Forbidden (if Denied)
```
Sources: [routers/authz_filter.go:109-121](), [routers/authz_filter.go:123-242](), [authz/authz.go:158-209]()

## Data Layer Architecture

Casdoor uses **XORM** as its ORM, supporting multiple databases like MySQL, PostgreSQL, SQL Server, and SQLite [object/adapter.go:167-183]().

### The Adapter System
The `Adapter` struct represents a database connection configuration. Casdoor can use a built-in connection or external adapters for specialized storage.

- **Built-in Engine**: Configured via `driverName` and `dataSourceName` in `app.conf` [conf/app.conf:5-6]().
- **Adapter Configuration**: Defined by the `Adapter` struct, including `DatabaseType`, `Host`, `User`, and `Password` [object/adapter.go:28-45]().
- **Dynamic Initialization**: The `InitAdapter()` method on the `Adapter` struct dynamically creates a new `xorm.Engine` based on the adapter's configuration [object/adapter.go:149-216]().

```mermaid
classDiagram
    class Adapter {
        +Owner: string
        +Name: string
        +DatabaseType: string
        +Table: string
        +UseSameDb: bool
        +engine: *xorm.Engine
        +InitAdapter()
    }
    class Enforcer {
        +Adapter: string
    }
    Adapter ..> Enforcer : provides storage
```
Sources: [object/adapter.go:28-45](), [object/adapter.go:149-216](), [object/adapter.go:227-230]()

## Authorization Layer (Casbin)

The authorization logic is decoupled from business logic using **Casbin**. The system initializes a global enforcer that protects administrative APIs while allowing public access to authentication endpoints.

### Identity Management in Routers
The routing layer provides helper methods to identify the calling subject:
- **getUsernameByClientIdSecret**: Authenticates via OAuth2 client credentials [routers/base.go:113-152]().
- **getUsernameByAccessKey**: Authenticates via API access keys [routers/base.go:154-197]().
- **getSessionUser**: Retrieves the authenticated user ID from the session [routers/base.go:199-206]().

### MCP (Model Context Protocol) Integration
Casdoor includes an implementation of the MCP protocol for AI/LLM tool integration. MCP requests are routed through `/api/mcp` and have specialized authorization handling to allow initialization and tool listing [authz/authz.go:159-165](). If unauthorized, the system returns a `WWW-Authenticate` header per the MCP spec [routers/base.go:78-111]().

Sources: [authz/authz.go:158-165](), [routers/base.go:78-111](), [routers/auto_signin_filter.go:33-40]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/application.go](controllers/application.go)
- [controllers/consent.go](controllers/consent.go)
- [controllers/entry_opentelemetry.go](controllers/entry_opentelemetry.go)
- [controllers/entry_util.go](controllers/entry_util.go)
- [controllers/mcp_server.go](controllers/mcp_server.go)
- [controllers/organization.go](controllers/organization.go)
- [controllers/provider.go](controllers/provider.go)
- [controllers/server.go](controllers/server.go)
- [controllers/session.go](controllers/session.go)
- [log/agent_openclaw.go](log/agent_openclaw.go)
- [mcp/util.go](mcp/util.go)
- [mcpself/application.go](mcpself/application.go)
- [mcpself/auth.go](mcpself/auth.go)
- [mcpself/base.go](mcpself/base.go)
- [mcpself/permission.go](mcpself/permission.go)
- [mcpself/user.go](mcpself/user.go)
- [object/application.go](object/application.go)
- [object/entry.go](object/entry.go)
- [object/organization.go](object/organization.go)
- [object/server.go](object/server.go)
- [object/session.go](object/session.go)
- [web/src/locales/de/data.json](web/src/locales/de/data.json)
- [web/src/locales/en/data.json](web/src/locales/en/data.json)
- [web/src/locales/es/data.json](web/src/locales/es/data.json)
- [web/src/locales/fr/data.json](web/src/locales/fr/data.json)
- [web/src/locales/ja/data.json](web/src/locales/ja/data.json)
- [web/src/locales/pt/data.json](web/src/locales/pt/data.json)
- [web/src/locales/tr/data.json](web/src/locales/tr/data.json)
- [web/src/locales/vi/data.json](web/src/locales/vi/data.json)
- [web/src/locales/zh/data.json](web/src/locales/zh/data.json)

</details>





This document explains the fundamental entities and architectural concepts that form the foundation of Casdoor's identity and access management system. These concepts define how users, organizations, applications, and external services interact within the multi-tenant platform.

## Core Entity Model

Casdoor's architecture is built around several core entities that work together to provide comprehensive identity and access management. The system follows a multi-tenant model where organizations serve as the primary isolation boundary.

### Entity Relationship Diagram (Code Entity Space)

The following diagram maps high-level concepts to the specific Go structs and database entities defined in the backend.

```mermaid
erDiagram
    "Organization (object.Organization)" ||--o{ "User (object.User)" : "owns"
    "Organization (object.Organization)" ||--o{ "Application (object.Application)" : "owns"
    "Organization (object.Organization)" ||--o{ "Provider (object.Provider)" : "owns"
    "Organization (object.Organization)" ||--o{ "Group (object.Group)" : "owns"
    "Organization (object.Organization)" ||--o{ "Role (object.Role)" : "owns"
    "Organization (object.Organization)" ||--o{ "Permission (object.Permission)" : "owns"
    
    "User (object.User)" ||--o{ "Token (object.Token)" : "has_tokens"
    "User (object.User)" }|--|| "Group (object.Group)" : "belongs_to"
    "User (object.User)" }|--o{ "Role (object.Role)" : "has_roles"
    "User (object.User)" }|--o{ "Permission (object.Permission)" : "has_permissions"
    
    "Application (object.Application)" ||--o{ "Token (object.Token)" : "issues_tokens"
    "Application (object.Application)" }|--o{ "ProviderItem (object.ProviderItem)" : "uses_providers"
    
    "Role (object.Role)" }|--o{ "Permission (object.Permission)" : "includes_permissions"
    
    "Application (object.Application)" ||--o{ "ScopeItem (object.ScopeItem)" : "defines"
    "ScopeItem (object.ScopeItem)" }|--o{ "Server (object.Server)" : "allows_tools_from"
```

Sources: [object/application.go:92-100](), [object/application.go:131-131](), [object/application.go:100-100]()

## Organizations

Organizations are the top-level multi-tenant containers in Casdoor. Every other entity belongs to an organization, providing complete tenant isolation.

### Organization Structure

The `Organization` struct defines the tenant configuration, including password policies and UI customization. Organizations control user field visibility and modification rules through `AccountItem` objects. These define whether a field like "Email" or "Avatar" is visible to the user, editable by them, or reserved for admins. [object/organization.go:29-36]()

Sources: [object/organization.go:51-113](), [object/organization.go:29-36]()

## Users

Users are the core identity entities. Each user belongs to exactly one organization, identified by the `Owner` field in the `User` struct.

### User Data Model (Natural Language to Code)

The following diagram bridges the concept of a "User Profile" to the internal Go representation used for storage and logic.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Human["Person / Identity"]
        Profile["User Profile"]
        Access["Access Rights"]
    end

    subgraph "Code_Entity_Space_(object.User)"
        U_Struct["struct User"]
        U_Name["Name (Username)"]
        U_ID["Id (UUID)"]
        U_Auth["Password / PasswordSalt"]
        U_Meta["Properties (map[string]string)"]
        U_Admin["IsAdmin (bool)"]
    end

    Human --> U_Struct
    Profile --> U_Name
    Profile --> U_Meta
    Access --> U_Admin
    Access --> U_Auth
```

Sources: [controllers/application.go:128-138]()

## Applications

Applications represent OAuth 2.0 / OIDC clients. They define the "entry point" for users and configure which authentication methods are permitted.

### Application Configuration
The `Application` struct contains several sub-structures for granular UI and flow control:
- **SigninMethod**: A list of allowed login types (e.g., `Password`, `Verification code`, `WebAuthn`, `Face ID`). [object/application.go:26-30]()
- **SignupItem**: Defines which fields are required or visible during registration (e.g., `Username`, `Email`, `Agreement`). [object/application.go:49-60]()
- **SigninItem**: Defines items displayed on the login form. [object/application.go:62-70]()
- **ProviderItem**: Links to external Identity Providers (IdPs) via `ProviderItem`. [object/application.go:131-131]()
- **ScopeItem**: Defines OAuth scopes and associated MCP tools. [object/application.go:85-90]()

Sources: [object/application.go:92-147](), [object/application.go:26-30](), [object/application.go:49-60](), [object/application.go:62-70](), [object/application.go:131-131](), [object/application.go:85-90]()

## Providers

Providers are modular integrations for external services. Casdoor supports several categories:
1. **OAuth**: GitHub, Google, WeChat, etc.
2. **Email**: SMTP, SendGrid, etc.
3. **SMS**: Twilio, Aliyun, etc.
4. **Storage**: AWS S3, MinIO, etc.
5. **Log**: OpenClaw, System Log, etc.

Sources: [object/application.go:131-131]()

## MCP (Model Context Protocol) Integration

Casdoor provides integration with the Model Context Protocol (MCP) to allow AI/LLM tools to interact with Casdoor entities. This is implemented via a proxy routing system and tool allowlists.

### MCP Server Management
MCP functionality is managed through `Server` objects. These represent external or internal MCP servers that provide tools to AI agents.
- **Server Object**: Defined in `object/server.go`, it tracks the server's endpoint, type, and status. [object/server.go:24-40]()
- **mcpself Package**: Provides internal tool definitions for Casdoor's own resources (Users, Applications, Permissions). For example, `mcpself/user.go` defines user-related tools, and `mcpself/application.go` defines application-related tools. [mcpself/user.go:1-20](), [mcpself/application.go:1-20]()
- **Tool Allowlists**: Applications define `ScopeItem` objects which contain a list of `Tools` (strings). Only tools listed in the scope granted to a token can be executed by the AI client. [object/application.go:89-89]()

### MCP Proxy Routing
Casdoor acts as an MCP gateway. When an LLM calls a tool, Casdoor checks the `ScopeItem` for authorization and then routes the request. The `controllers.McpProxy()` function handles the incoming MCP requests. [controllers/mcp_server.go:20-40]() The `mcpself.CheckPermission()` function is used to verify if the requested tool is allowed based on the application's scopes. [mcpself/auth.go:1-20]()

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Agent["AI Agent / LLM"]
        Request["Tool Call Request"]
    end

    subgraph "Code_Entity_Space"
        Router["controllers.McpProxy()"]
        Auth["mcpself.CheckPermission()"]
        S_Obj["object.Server"]
        App_Scope["object.ScopeItem.Tools"]
    end

    Agent --> Request
    Request --> Router
    Router --> Auth
    Auth --> App_Scope
    Router --> S_Obj
```

Sources: [object/application.go:85-90](), [controllers/mcp_server.go:20-40](), [mcpself/auth.go:1-20]()

## Entries (Log Records)

Entries represent log records or audit trails within the system, often used for monitoring system activity or security events.

### Entry Structure
The `Entry` struct tracks metadata about system events:
- **`ClientIp`**: The IP address of the requester. [object/entry.go:35-35]()
- **`UserAgent`**: The browser or client identifier. [object/entry.go:36-36]()
- **`Message`**: Detailed description of the event. [object/entry.go:37-37]()
- **`Provider` / `Application`**: Contextual links to where the event originated. [object/entry.go:31-32]()

Sources: [object/entry.go:24-40](), [controllers/entry_util.go:1-20]()

## Rule Engine (WAF/Filtering)

Casdoor includes a rule engine for filtering requests based on IP, User-Agent, or other criteria, acting as a lightweight Web Application Firewall (WAF).

### Rule Components
Applications can be configured with `IpRestriction` to control access.
- **`IpRestriction`**: Defines the type of IP filtering applied (e.g., Whitelist or Blacklist). [object/application.go:143-143]()
- **Rule Object**: Rules are used to define specific patterns for IP, UA, or Path filtering, which are then enforced by the middleware. The `Rule` field in `SigninMethod` and `SignupItem` can also define specific rules for these components. [object/application.go:29-29](), [object/application.go:59-59]()

Sources: [object/application.go:143-143](), [object/application.go:29-29](), [object/application.go:59-59](), [web/src/locales/en/data.json:154-154]()

## Multi-Tenancy Model

Casdoor uses a strict hierarchy where the `built-in` organization acts as the system administrator.
1. **Isolation**: Entities like Users and Applications are partitioned by their `Owner` (Organization name). For example, the `Owner` field in the `Application` struct specifies the owning organization. [object/application.go:93-93]()
2. **Shared Providers**: Providers can be marked as `isShared` to be used across multiple organizations if owned by `admin`.
3. **Cascading Configuration**: Applications inherit default settings from their parent Organization but can override them via UI customization.

Sources: [object/application.go:93-93](), [object/organization.go:51-113]()

---

# Page: User Authentication System

# User Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/account.go](controllers/account.go)
- [controllers/auth.go](controllers/auth.go)
- [controllers/service.go](controllers/service.go)
- [controllers/user.go](controllers/user.go)
- [controllers/verification.go](controllers/verification.go)
- [object/check.go](object/check.go)
- [object/check_util.go](object/check_util.go)
- [object/sms.go](object/sms.go)
- [object/user.go](object/user.go)
- [object/user_util.go](object/user_util.go)
- [object/verification.go](object/verification.go)

</details>



This document provides a high-level overview of Casdoor's comprehensive user identity management system. It coordinates the data models, lifecycle operations, and security features that handle user registration, login, profile management, and multi-factor authentication.

Casdoor serves as a centralized IAM/SSO platform, managing users across multiple organizations and applications using a unified authentication pipeline.

## Core User Model

The system is built around the `User` entity, which encapsulates identity data, credential metadata, and security settings.

### User Data Structure

```mermaid
classDiagram
    class User {
        +string Owner
        +string Name
        +string Id
        +string Type
        +string Password
        +string PasswordSalt
        +string PasswordType
        +string Email
        +bool EmailVerified
        +string Phone
        +bool IsAdmin
        +bool IsForbidden
        +bool IsDeleted
        +int SigninWrongTimes
        +string LastSigninWrongTime
    }
    class Organization {
        +string Name
        +bool DisableSignin
        +string PasswordType
        +AccountItem[] AccountItems
    }
    class Application {
        +string Name
        +bool EnableSignUp
        +bool DisableSignin
        +string[] Tags
    }
    User "*" --o "1" Organization : belongs to
    Application "*" --o "1" Organization : belongs to
```

Sources: [object/user.go:55-119](), [object/organization.go:51-109](), [controllers/auth.go:79-88]()

## User Lifecycle and Management

Casdoor manages the entire lifecycle of a user, from initial registration to profile updates and account deletion.

*   **Registration**: Handled via the `Signup` controller, which validates input against application-specific `SignupItems` and organization password policies using `CheckUserSignup`. It also handles invitation code verification via `CheckInvitationCode`. For details, see [User Management](#2.1).
*   **Profile Management**: Users and admins can manage attributes, avatars, and social links through the `UserEditPage` in the React frontend. This page dynamically adjusts based on `AccountItem` visibility and modification rules defined in the `Organization`.
*   **Status Control**: Accounts can be globally forbidden (`IsForbidden`) or soft-deleted (`IsDeleted`), preventing login across all applications in an organization. The `HandleLoggedIn` logic explicitly blocks access for such accounts.

Sources: [controllers/account.go:84-251](), [object/check.go:37-190](), [web/src/UserEditPage.js:188-195](), [object/user.go:105-106](), [controllers/auth.go:59-69]()

## Authentication Flows

The authentication system supports a wide variety of flows to accommodate different client types and security requirements.

### Login Pipeline

The `HandleLoggedIn` function in `controllers/auth.go` serves as the primary bottleneck for all successful authentication events, enforcing global security checks (IP filtering, application status, permissions) before issuing tokens or sessions.

```mermaid
sequenceDiagram
    participant UI as "web/src/auth/LoginPage.js"
    participant API as "controllers/auth.go"
    participant Logic as "object/check.go"
    participant DB as "XORM Engine"

    UI->>API: "POST /api/signin (form.AuthForm)"
    API->>Logic: "CheckEntryIp(clientIp, user, application)"
    Logic-->>API: "Allowed"
    API->>Logic: "CheckLoginPermission(userId, application)"
    Logic-->>API: "Allowed"
    
    alt User Type is paid-user
        API->>DB: "GetSubscriptionsByUser(owner, name)"
        Note over API: "Check active subscriptions"
    end

    Note over API: "Handle form.Type (login, code, token, id_token)"
    API->>API: "SetSessionUsername(userId)"
    API-->>UI: "Response (Status: ok, Data: userId)"
```

Sources: [controllers/auth.go:59-150](), [object/check.go:201-220](), [controllers/account.go:31-39]()

For a deep dive into specific flows like OAuth2, SAML, and WebAuthn, see [Authentication Flows](#2.2).

## Security and Multi-Factor Authentication (MFA)

Casdoor prioritizes account security through automated protection mechanisms and extensible MFA.

### Brute Force Protection
The system tracks failed login attempts via `SigninWrongTimes`. If a limit is exceeded, the account is temporarily frozen. Configuration is fetched via `getOrganization` or `GetApplication`, falling back to `DefaultFailedSigninLimit` (5) and `DefaultFailedSigninFrozenTime` (15 minutes).

Sources: [object/check.go:32-35](), [object/check_util.go:69-89](), [object/check_util.go:101-124]()

### Multi-Factor Authentication
Casdoor supports multiple MFA methods including TOTP, SMS, and Email verification. MFA enforcement is evaluated based on `MfaItems` defined in the `Organization`.
*   **Verification Codes**: Dispatched via `SendVerificationCode` for signup, login, and MFA setup. The `SendVerificationCode` API endpoint [controllers/verification.go:148-149]() handles sending verification codes to email or phone. The actual sending logic is implemented in `object.SendVerificationCodeToEmail` [object/verification.go:110-161]() and `object.SendVerificationCodeToPhone` [object/verification.go:163-185]().
*   **MFA Management**: The `UserEditPage` provides components like `MfaTable` and `MfaAccountTable` for managing user credentials.
*   **Advanced Auth**: Includes hardware keys and biometric support (FaceID) tracked in the `User` object.

For implementation details, see [Multi-Factor Authentication](#2.3).

Sources: [object/organization.go:46-49](), [object/user.go:224-225](), [controllers/verification.go:134-149](), [web/src/UserEditPage.js:48-50]()

## Frontend Integration

The React frontend utilizes `UserListPage.js` for administrative overviews and `UserEditPage.js` for granular management. It supports bulk operations, such as importing users from Excel templates via `XLSX` utilities.

Sources: [web/src/UserListPage.js:166-176](), [web/src/UserEditPage.js:60-82](), [web/src/backend/UserBackend.js:18-46]()

---

### Sub-pages
*   [User Management](#2.1) — Detail user CRUD operations, user properties, groups, bulk import capabilities, avatar management, and credential hashing algorithms.
*   [Authentication Flows](#2.2) — Explain login, signup, password reset, OAuth callback handling, and the HandleLoggedIn lifecycle. Covers WebAuthn, Face ID, LDAP, and verification code flows.
*   [Multi-Factor Authentication](#2.3) — Cover the verification code system, MFA setup, TOTP, SMS, Email, RADIUS, and push-based verification methods. Includes MFA enforcement rules and recovery codes.

---

# Page: User Management

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/account.go](controllers/account.go)
- [controllers/auth.go](controllers/auth.go)
- [controllers/group.go](controllers/group.go)
- [controllers/permission_upload.go](controllers/permission_upload.go)
- [controllers/role_upload.go](controllers/role_upload.go)
- [controllers/user.go](controllers/user.go)
- [controllers/verification.go](controllers/verification.go)
- [cred/argon2id.go](cred/argon2id.go)
- [cred/bcrypt.go](cred/bcrypt.go)
- [cred/manager.go](cred/manager.go)
- [cred/md5-user-salt.go](cred/md5-user-salt.go)
- [cred/pbkdf2-salt.go](cred/pbkdf2-salt.go)
- [cred/pbkdf2_django.go](cred/pbkdf2_django.go)
- [cred/plain.go](cred/plain.go)
- [cred/sha256-salt.go](cred/sha256-salt.go)
- [cred/sha256-salt_test.go](cred/sha256-salt_test.go)
- [cred/sha512-salt.go](cred/sha512-salt.go)
- [ldap/samba.go](ldap/samba.go)
- [ldap/server.go](ldap/server.go)
- [ldap/util.go](ldap/util.go)
- [ldap/util_test.go](ldap/util_test.go)
- [object/check.go](object/check.go)
- [object/check_util.go](object/check_util.go)
- [object/group.go](object/group.go)
- [object/permission_upload.go](object/permission_upload.go)
- [object/role_upload.go](object/role_upload.go)
- [object/user.go](object/user.go)
- [object/user_avatar.go](object/user_avatar.go)
- [object/user_avatar_favicon.go](object/user_avatar_favicon.go)
- [object/user_avatar_gravatar.go](object/user_avatar_gravatar.go)
- [object/user_avatar_identicon.go](object/user_avatar_identicon.go)
- [object/user_avatar_test.go](object/user_avatar_test.go)
- [object/user_cred.go](object/user_cred.go)
- [object/user_enforcer.go](object/user_enforcer.go)
- [object/user_upload.go](object/user_upload.go)
- [object/user_util.go](object/user_util.go)
- [proxy/proxy.go](proxy/proxy.go)
- [service/proxy.go](service/proxy.go)
- [xlsx/user_test.xlsx](xlsx/user_test.xlsx)

</details>



This document covers the comprehensive user identity management system in Casdoor, including user CRUD operations, user properties and fields, group membership, avatar management, and bulk import capabilities. For information about authentication flows and login processes, see **Authentication Flows (2.2)**. For multi-factor authentication setup, see **Multi-Factor Authentication (2.3)**.

## User Entity Structure

The core user entity in Casdoor is defined by the `User` struct, which contains identity information, authentication credentials, and organizational relationships.

### User Entity Diagram

```mermaid
graph TB
    User["object.User"] --> BasicInfo["Basic Information"]
    User --> AuthInfo["Authentication"]  
    User --> ContactInfo["Contact Information"]
    User --> OAuthInfo["OAuth/Social Linkage"]
    User --> SecurityInfo["Security & Status"]
    User --> RelationshipInfo["Relationships"]
    
    BasicInfo --> Name["name (PK)"]
    BasicInfo --> DisplayName["displayName"]
    BasicInfo --> Avatar["avatar"]
    BasicInfo --> PermanentAvatar["permanentAvatar"]
    BasicInfo --> Type["type"]
    BasicInfo --> Id["id"]
    
    AuthInfo --> Password["password"]
    AuthInfo --> PasswordType["passwordType"]
    AuthInfo --> PasswordSalt["passwordSalt"]
    AuthInfo --> MultiFactorAuths["multiFactorAuths[]"]
    
    ContactInfo --> Email["email"]
    ContactInfo --> Phone["phone"]
    ContactInfo --> CountryCode["countryCode"]
    ContactInfo --> Addresses["addresses[]"]
    
    OAuthInfo --> GitHub["github"]
    OAuthInfo --> Google["google"]
    OAuthInfo --> WeChat["wechat"]
    OAuthInfo --> Properties["properties (map)"]
    
    SecurityInfo --> IsForbidden["isForbidden"]
    SecurityInfo --> IsAdmin["isAdmin"]
    SecurityInfo --> IsDeleted["isDeleted"]
    SecurityInfo --> CreatedIp["createdIp"]
    
    RelationshipInfo --> Owner["owner (PK/Org)"]
    RelationshipInfo --> SignupApplication["signupApplication"]
```

Sources: [object/user.go:55-150]()

### Key User Properties

| Property Category | Fields | Description |
|------------------|--------|-------------|
| **Identity** | `owner`, `name`, `id`, `externalId` | Primary keys and external identifiers. [object/user.go:59-66]() |
| **Authentication** | `password`, `passwordType`, `passwordSalt` | Credential storage and hashing metadata. [object/user.go:68-70]() |
| **Contact** | `email`, `phone`, `countryCode`, `location` | Communication and localization info. [object/user.go:77-82]() |
| **Status** | `isForbidden`, `isAdmin`, `isOnline`, `isDeleted` | Lifecycle and permission flags. [object/user.go:107-109]() |
| **Financial** | `balance`, `currency`, `score`, `karma` | Built-in ledger and gamification fields. [object/user.go:98-104]() |

Sources: [object/user.go:59-117]()

## User CRUD Operations

### User Management API Flow

The `UserController` (often implemented as `ApiController` in the user context) handles HTTP requests and delegates logic to the `object` package.

```mermaid
graph TD
    Client["Client Request"] --> Router["Beego Router"]
    Router --> ApiController["controllers.ApiController"]
    
    ApiController -- "GET /get-users" --> GetUsers["controllers.ApiController.GetUsers()"]
    ApiController -- "GET /get-user" --> GetUser["controllers.ApiController.GetUser()"]
    ApiController -- "POST /add-user" --> AddUser["controllers.ApiController.AddUser()"]
    ApiController -- "POST /update-user" --> UpdateUser["controllers.ApiController.UpdateUser()"]
    ApiController -- "POST /delete-user" --> DeleteUser["controllers.ApiController.DeleteUser()"]
    
    GetUsers --> ObjectGetUsers["object.GetPaginationUsers()"]
    GetUser --> ObjectGetUser["object.GetUser()"]
    AddUser --> ObjectAddUser["object.AddUser()"]
    UpdateUser --> ObjectUpdateUser["object.UpdateUser()"]
    DeleteUser --> ObjectDeleteUser["object.DeleteUser()"]
    
    ObjectGetUsers --> XORM["xorm-io/ormer"]
    ObjectGetUser --> XORM
    ObjectAddUser --> XORM
    ObjectUpdateUser --> XORM
    ObjectDeleteUser --> XORM
    
    XORM --> DB["Database"]
    
    ObjectGetUser --> Masking["object.GetMaskedUser()"]
    Masking --> Filter["object.GetFilteredUser()"]
```

Sources: [controllers/user.go:75-133](), [controllers/user.go:135-235](), [object/user.go:445-461](), [object/user.go:664-718]()

### Core User Operations

#### User Retrieval
Users are retrieved via several specialized functions in `object/user.go` and `object/user_util.go`:
- `GetUser(id)`: Fetches a user by the composite ID `owner/name` using `util.GetOwnerAndNameFromIdWithError` [object/user.go:445-461]().
- `GetUserByField(organizationName, field, value)`: Retrieves a user within an organization by a specific database field [object/user_util.go:35-55]().
- `GetUserByFields(organization, field)`: A multi-purpose utility that checks username, email, phone, and ID card fields sequentially [object/user_util.go:77-133]().
- `GetUserByFieldsForSharedApp`: Extends lookup to all organizations that share an application if the user is not found in the primary organization [object/user_util.go:139-165]().

#### User Creation and Updates
- **Creation**: `AddUser` initializes fields like `CreatedTime`, `Id`, and hashes the password via `UpdateUserPassword` [object/user.go:878-981]().
- **Updates**: `UpdateUser` allows partial updates by specifying columns. It triggers a `UserChangeTrigger` if the username changes to maintain referential integrity [object/user.go:749-821]().
- **Field Updates**: `SetUserField` provides a way to update a single user field and automatically updates the user's consistency hash [object/user_util.go:167-207]().

#### Data Masking and Privacy
Casdoor implements strict field-level security via `GetFilteredUser`. This function checks the `AccountItem` configuration of an organization to determine if a field is `Public`, `Self`, or `Admin` visible [object/user.go:664-718](). The `AccountItem` struct defines these visibility rules including regex-based validation and modification rules [object/organization.go:29-36]().

Sources: [object/user.go:445-461](), [object/user_util.go:77-133](), [object/organization.go:29-36]()

## Avatar Management

Casdoor supports dynamic avatar generation and permanent storage via storage providers.

### Avatar Resolution Logic
The `refreshAvatar()` function in `object/user_avatar.go` follows a fallback strategy:
1. **Gravatar**: Checks if a Gravatar exists for the user's email [object/user_avatar.go:83-101]().
2. **Favicon**: Attempts to fetch the favicon of the user's email domain [object/user_avatar.go:104-115]().
3. **Identicon**: Generates a unique geometric pattern based on the username [object/user_avatar.go:118-127]().

Once resolved, the image is uploaded to the configured storage provider to generate a `PermanentAvatar` URL via `getPermanentAvatarUrlFromBuffer` [object/user_avatar.go:130-135]().

Sources: [object/user_avatar.go:77-139]()

## Credential Hashing Algorithms

Casdoor supports multiple hashing algorithms for password storage, allowing migration from legacy systems. The `passwordType` field in the `User` struct determines which algorithm is used for a specific user [object/user.go:70]() and is configured at the organization level via `organization.PasswordType` [object/organization.go:62]().

### Supported Algorithms
Implementation is managed by the `cred` package:
- **bcrypt**: Default secure hashing [cred/bcrypt.go]().
- **argon2id**: Modern, memory-hard hashing [cred/argon2id.go]().
- **sha256-salt / sha512-salt**: Standard salted hashes [cred/sha256-salt.go](), [cred/sha512-salt.go]().
- **md5-user-salt**: Legacy support for MD5 with user-specific salts [cred/md5-user-salt.go]().
- **pbkdf2-salt**: Support for PBKDF2 variants, including Django-compatible implementations [cred/pbkdf2-salt.go](), [cred/pbkdf2_django.go]().
- **plain**: Plaintext storage (not recommended for production) [cred/plain.go]().

The `cred.GetCredentialManager()` function [cred/manager.go:16]() retrieves the appropriate manager based on the `passwordType`. The `CheckPassword` function in `object/user_cred.go` uses this manager to verify user credentials [object/user_cred.go:63]().

Sources: [object/user.go:70](), [object/organization.go:62](), [cred/manager.go](), [object/user_cred.go:63]()

## User Groups Management

Groups provide a hierarchical structure for user organization and authorization.

### Group Entity
Groups are defined by the `Group` struct and can be nested via `ParentId`. Top-level groups are identified by the `IsTopGroup` boolean [object/group.go:29-51](). Groups can also hold custom metadata in the `Properties` map [object/group.go:52](). Each group has a `GidNumber` for POSIX compatibility in LDAP [object/group.go:51]().

### Group Membership
Membership is managed via the `UserGroupEnforcer` initialized during `InitUserManager` [object/user.go:42-53](). This enforcer uses Casbin's RBAC model to manage user-group relationships.
- `GetGroups`: Retrieves all groups belonging to a specific organization [object/group.go:67-75]().
- `AddGroup`: Inserts a new group after validating the group name [object/group.go:183-195]().
- `DeleteGroup`: Removes a group only if it has no children groups and no assigned users [object/group.go:252-271]().
- `AddGroupForUser(user, group)`: Adds a user to a specific group [object/user_enforcer.go:31-37]().
- `GetGroupsForUser(user)`: Retrieves all groups a user belongs to [object/user_enforcer.go:71-86]().
- `GetAllUsersByGroup(group)`: Retrieves all users belonging to a specific group [object/user_enforcer.go:113-120]().

### LDAP Integration for Groups
The built-in LDAP server (`ldap/server.go`) can expose user and group information. When handling search requests, it can filter and return `posixGroup` entries. The `handleSearch` function checks for `isPosixGroupFilter` and then retrieves group members using `object.GetGroupUsersWithoutError` [ldap/server.go:167-176](). The `getGidNumber` function ensures POSIX `gidNumber` compatibility, deriving it from the group name if not explicitly set [ldap/util.go:189-194]().

#### LDAP Group Search Flow
```mermaid
graph TD
    LDAPClient["LDAP Client Search Request"] --> LdapServer["ldap/server.go:handleSearch()"]
    LdapServer -- "Check Filter (objectClass=posixGroup)" --> IsPosixGroupFilter["ldap/server.go:isPosixGroupFilter()"]
    
    IsPosixGroupFilter -- "True" --> GetFilteredGroups["ldap/server.go:GetFilteredGroups()"]
    GetFilteredGroups --> ObjectGetGroups["object.GetGroups()"]
    ObjectGetGroups --> DB["Database"]
    
    GetFilteredGroups --> ForEachGroup["For Each Group"]
    ForEachGroup --> GetGroupUsers["object.GetGroupUsersWithoutError()"]
    GetGroupUsers --> BuildLdapEntry["Build LDAP SearchResultEntry"]
    BuildLdapEntry -- "Attributes: cn, gidNumber, memberUid, objectClass" --> LdapServerResponse["LDAP Server Response"]
    
    GetGroupUsers --> LdapUtilGetGidNumber["ldap/util.go:getGidNumber()"]
    LdapUtilGetGidNumber -- "Derives from group.Name if group.GidNumber is 0" --> GidNumberAttribute["gidNumber"]
```
Sources: [object/group.go:29-52](), [object/user.go:42-53](), [object/group.go:67-75](), [object/group.go:183-195](), [object/group.go:252-271](), [object/user_enforcer.go:31-37](), [object/user_enforcer.go:71-86](), [object/user_enforcer.go:113-120](), [ldap/server.go:167-176](), [ldap/util.go:189-194]()

## Bulk Import Capabilities

Casdoor allows bulk importing users and groups from XLSX files via the web interface.

### Import Flow
1. **Frontend**: `UserListPage.js` provides an upload button and generates templates via `XLSX` library [web/src/UserListPage.js:154-176]().
2. **Backend Parsing**: `xlsx.ReadXlsxFile` converts the spreadsheet into a string matrix [object/user_upload.go:79]().
3. **Transformation**: `StringArrayToStruct[User]` maps the matrix to Casdoor `User` entities [object/user_upload.go:92]().
4. **Batch Insertion**: `AddUsersInBatch` performs the database insertion within a single transaction for efficiency [object/group.go:206-239]().

Sources: [object/user_upload.go:78-164](), [web/src/UserListPage.js:154-176](), [controllers/user_upload.go:26-57]()

---

# Page: Authentication Flows

# Authentication Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/account.go](controllers/account.go)
- [controllers/auth.go](controllers/auth.go)
- [controllers/service.go](controllers/service.go)
- [controllers/ticket.go](controllers/ticket.go)
- [controllers/user.go](controllers/user.go)
- [controllers/verification.go](controllers/verification.go)
- [controllers/webauthn.go](controllers/webauthn.go)
- [faceId/local_uniface.go](faceId/local_uniface.go)
- [faceId/local_uniface_test.go](faceId/local_uniface_test.go)
- [faceId/provider.go](faceId/provider.go)
- [faceId/provider_test.go](faceId/provider_test.go)
- [form/auth.go](form/auth.go)
- [object/check.go](object/check.go)
- [object/check_password_expired.go](object/check_password_expired.go)
- [object/check_util.go](object/check_util.go)
- [object/signin_error.go](object/signin_error.go)
- [object/sms.go](object/sms.go)
- [object/ticket.go](object/ticket.go)
- [object/user.go](object/user.go)
- [object/user_util.go](object/user_util.go)
- [object/verification.go](object/verification.go)

</details>



This document covers the authentication flow mechanisms in Casdoor, including login, signup, password reset, OAuth callback handling, and the `HandleLoggedIn` lifecycle. It details the implementation of WebAuthn, Face ID, LDAP, and verification code flows.

## Overview

Casdoor implements a multi-tenant authentication system where applications define their own signin methods and provider configurations. The authentication process bridges frontend React components with a Go-based backend API that handles session management, token issuance, and user validation.

## Authentication Flow Architecture

The following diagram maps the relationship between the frontend UI components and the backend controllers and logic functions that drive the authentication process.

```mermaid
graph TB
    subgraph "Frontend_Components (web/src/auth/)"
        LoginPage["LoginPage.js<br/>Main login interface"]
        SignupPage["SignupPage.js<br/>User registration"]
        ForgetPage["ForgetPage.js<br/>Password reset"]
        AuthCallback["AuthCallback.js<br/>OAuth callback handler"]
    end

    subgraph "Backend_Controllers (controllers/)"
        AuthCtrl["auth.go<br/>Login & OAuth logic"]
        AccountCtrl["account.go<br/>Signup logic"]
        VerifCtrl["verification.go<br/>Code dispatch"]
        WebAuthnCtrl["webauthn.go<br/>WebAuthn logic"]
    end

    subgraph "Logic_Space (object/)"
        HandleLoggedIn["HandleLoggedIn()<br/>Post-auth lifecycle"]
        CheckUserSignup["CheckUserSignup()<br/>Validation logic"]
        CheckVerificationCode["CheckVerificationCode()<br/>MFA/Code check"]
        GetUserByFields["GetUserByFields()<br/>User lookup"]
        SendVerificationCodeToEmail["SendVerificationCodeToEmail()<br/>Email code dispatch"]
        SendVerificationCodeToPhone["SendVerificationCodeToPhone()<br/>Phone code dispatch"]
    end

    LoginPage --> AuthCtrl
    SignupPage --> AccountCtrl
    ForgetPage --> AccountCtrl
    AuthCallback --> AuthCtrl

    AuthCtrl --> HandleLoggedIn
    AccountCtrl --> CheckUserSignup
    VerifCtrl --> CheckVerificationCode
    VerifCtrl --> SendVerificationCodeToEmail
    VerifCtrl --> SendVerificationCodeToPhone
    WebAuthnCtrl --> GetUserByFields
```

**Sources:** [controllers/auth.go:59-150](), [controllers/account.go:84-130](), [controllers/verification.go:149-225](), [controllers/webauthn.go:36-62](), [object/check.go:37-169](), [object/verification.go:110-161](), [object/verification.go:163-185]()

## HandleLoggedIn Lifecycle

The `HandleLoggedIn` function in `controllers/auth.go` is the central nexus for all successful authentication events. It performs final security checks and determines the response format (Session, OAuth Code, or Implicit Token).

### Implementation Logic
1.  **Status Checks**: Verifies if the user is forbidden or deleted [controllers/auth.go:60-69]().
2.  **IP Filtering**: Validates the client IP against application and organization allow-lists via `object.CheckEntryIp` [controllers/auth.go:72-77]().
3.  **Permission Enforcement**: Checks if the user has permission to access the specific application using `object.CheckLoginPermission` [controllers/auth.go:91-98]().
4.  **Tag Validation**: Ensures users with specific tags match application requirements [controllers/auth.go:101-108]().
5.  **Subscription Validation**: For `paid-user` types, it verifies active subscriptions. If none exist, it triggers a plan selection flow [controllers/auth.go:111-149]().
6.  **Exclusive Sign-in**: If `EnableExclusiveSignin` is true for the application, it revokes existing tokens for the user and application before issuing new ones [controllers/auth.go:153-158]().
7.  **Password Update Requirement**: If `user.NeedUpdatePassword` is true, it sets a session and returns a specific response indicating the password update is required [controllers/auth.go:161-165]().
8.  **Response Branching**:
    *   **ResponseTypeLogin**: Sets the session username and returns user info [controllers/auth.go:166-170]().
    *   **ResponseTypeCode**: Generates an OAuth 2.0 authorization code, potentially requiring a sign-in session or consent [controllers/auth.go:171-200]().

**Sources:** [controllers/auth.go:58-200](), [object/user.go:46-46]()

## Login Flow Implementation

Casdoor supports diverse login methods, including traditional passwords, LDAP, and WebAuthn.

### WebAuthn and Face ID
The WebAuthn flow is split into `Begin` and `Finish` stages for both registration and authentication. Challenges are generated in the begin stage and assertions are validated in the finish stage, eventually calling `HandleLoggedIn` upon success.

*   **WebAuthn Signup Begin**: The `WebAuthnSignupBegin` API endpoint initiates the WebAuthn registration process. It retrieves the `webauthn.WebAuthn` object, the current user, and then calls `webauthnObj.BeginRegistration` to generate registration options and session data. These options are sent to the client, and the session data is stored in the session [controllers/webauthn.go:36-67]().
*   **WebAuthn Signup Finish**: The `WebAuthnSignupFinish` API endpoint completes the WebAuthn registration. It retrieves the `webauthn.WebAuthn` object, the current user, and the session data. It then calls `webauthnObj.FinishRegistration` to validate the client's response and adds the new credential to the user via `user.AddCredentials` [controllers/webauthn.go:79-105]().
*   **WebAuthn Signin Begin**: The `WebAuthnSigninBegin` API endpoint starts the WebAuthn login process. It can handle both discoverable login (where the username is not provided initially) and specific user login. It calls `webauthnObj.BeginDiscoverableLogin` or `webauthnObj.BeginLogin` to generate authentication options and session data, which are then stored in the session [controllers/webauthn.go:122-155]().
*   **WebAuthn Signin Finish**: The `WebAuthnSigninFinish` API endpoint concludes the WebAuthn login. It retrieves the `webauthn.WebAuthn` object and session data. Depending on whether it's a discoverable login or not, it calls `webauthnObj.FinishLogin` or `webauthnObj.FinishDiscoverableLogin` to verify the authentication. Upon successful verification, it sets the session username and logs the sign-in event [controllers/webauthn.go:173-217]().

Face ID integration is handled by the `faceId` package, which provides an interface for different Face ID providers like `local_uniface` [faceId/provider.go:1-10](), [faceId/local_uniface.go:1-10]().

### LDAP Authentication
Casdoor can authenticate users against an LDAP server. When an LDAP provider is configured, the system attempts to bind to the LDAP server with the provided credentials to verify the user. This typically involves searching for the user entry and then attempting a bind operation with the user's distinguished name (DN) and password.

### Verification Code Flow
Users can sign in using Email or SMS codes. The backend validates these via `object.CheckVerificationCode`, which ensures the code matches the destination (email/phone) and has not expired [object/verification.go:360-380]().

The `SendVerificationCode` controller handles the dispatching of codes based on the requested method (signup, login, forget, etc.) and enforces CAPTCHA rules [controllers/verification.go:149-225]().

**Sources:** [controllers/account.go:171-200](), [controllers/verification.go:149-230](), [controllers/webauthn.go:36-217](), [faceId/provider.go:1-10](), [faceId/local_uniface.go:1-10](), [object/verification.go:360-380]()

## OAuth Callback Handling

The `AuthCallback.js` component manages the return from external Identity Providers (IdPs).

### Data Flow
1.  **State Extraction**: The `state` parameter is used to recover the original application context and login method.
2.  **Parameter Normalization**: `getOAuthGetParameters` extracts `clientId`, `redirectUri`, and `scope` from the inner query string.
3.  **Result Processing**:
    *   **ResponseType Login**: Redirects to the application's home or a specified link.
    *   **ResponseType Code**: Redirects the user to the application's `redirectUri` with a new Casdoor code.
    *   **ResponseType SAML**: Handles either a POST form submission or a GET redirect with a `SAMLResponse`.

**Sources:** [controllers/auth.go:171-200]()

## User Registration (Signup)

The signup flow is governed by `controllers/account.go:Signup`. It enforces strict validation rules defined in the application's configuration.

### Registration Steps
1.  **Application/Org Validation**: Ensures the target entities exist and `EnableSignUp` is true [controllers/account.go:92-105]().
2.  **IP Entry Check**: Validates the requester's IP against access policies [controllers/account.go:121-126]().
3.  **Captcha Verification**: If enabled, a CAPTCHA challenge is verified using `captcha.VerifyCaptchaByCaptchaType` [controllers/account.go:139-154]().
4.  **Input Validation**: `object.CheckUserSignup` validates username uniqueness, password complexity, and regex patterns for custom fields [object/check.go:37-169]().
5.  **Invitation Code Check**: If required, `object.CheckInvitationCode` validates the provided invitation code [controllers/account.go:162-170]().
6.  **Verification**: If required, Email or Phone codes are verified before account creation using `object.CheckVerificationCode` [controllers/account.go:174-203]().
7.  **User Creation**: A new `object.User` is initialized with default scores, avatars, and a generated ID [controllers/account.go:205-219]().

**Sources:** [controllers/account.go:84-219](), [object/check.go:37-169](), [object/check.go:171-201]()

## Password Reset Flow

The `ForgetPage.js` component implements a multi-step wizard for password recovery.

### Code-to-Entity Mapping for Password Reset
The following sequence describes how frontend interactions trigger backend logic during the reset process.

```mermaid
sequenceDiagram
    participant User as "User (Browser)"
    participant FP as "ForgetPage.js"
    participant APIController as "controllers/ApiController"
    participant VerificationController as "controllers/verification.go"
    participant ObjectVerification as "object/verification.go"
    participant ObjectUser as "object/user.go"
    participant ObjectCheck as "object/check.go"

    User->>FP: Enter Username/Email/Phone
    FP->>APIController: getEmailAndPhone(org, user)
    APIController-->>FP: Return Obfuscated Destination (e.g., masked email)
    User->>FP: Request Verification Code
    FP->>VerificationController: SendVerificationCode(dest, method="forget", ...)
    VerificationController->>ObjectVerification: IsAllowSend(user, remoteAddr, recordType, application)
    ObjectVerification-->>VerificationController: Check rate limit
    VerificationController->>ObjectVerification: SendVerificationCodeToEmail/Phone(org, user, provider, remoteAddr, dest, method, host, appName, app)
    ObjectVerification->>ObjectVerification: getRandomCode(6)
    ObjectVerification->>ObjectVerification: AddToVerificationRecord(user, provider, org, remoteAddr, recordType, dest, code)
    ObjectVerification-->>VerificationController: Code sent and recorded
    VerificationController-->>FP: Code sent confirmation
    User->>FP: Enter Received Code & New Password
    FP->>APIController: verifyCode(dest, code)
    APIController->>ObjectVerification: CheckVerificationCode(dest, code)
    ObjectVerification-->>APIController: Verification result
    APIController-->>FP: Verification success/failure
    FP->>APIController: setPassword(username, newPassword)
    APIController->>ObjectUser: GetUserByFields(org, username)
    ObjectUser-->>APIController: User object
    APIController->>ObjectCheck: CheckPasswordComplexityByOrg(org, newPassword, lang)
    ObjectCheck-->>APIController: Password complexity result
    APIController->>ObjectUser: SetUserField(user, "password", newPassword)
    ObjectUser-->>APIController: Password updated
    APIController-->>FP: Password reset success
```

### Password Obfuscation
During reset, if the organization has a `passwordObfuscatorType` configured (e.g., AES or RSA), the frontend encrypts the new password before transmission using `Obfuscator.encryptByPasswordObfuscator`.

**Sources:** [controllers/verification.go:149-225](), [object/verification.go:110-161](), [object/verification.go:163-185](), [object/verification.go:187-210](), [object/verification.go:360-380](), [object/user_util.go:167-177](), [object/check.go:85-89]()

## Verification Record Management

Casdoor maintains a registry of issued verification codes to prevent abuse and ensure security.

| Function | File Path | Description |
|----------|-----------|-------------|
| `CheckVerificationCode` | `object/verification.go` | Checks if a code is valid for a destination, considering expiration and usage status [object/verification.go:360-380](). |
| `SendVerificationCode` | `controllers/verification.go` | Entry point for dispatching codes via SMS/Email. It performs checks like rate limiting (`IsAllowSend`) and CAPTCHA verification before sending [controllers/verification.go:149-225](). |
| `ForgetVerification` | `controllers/verification.go` | Constant defining the context for password recovery codes [controllers/verification.go:34-34](). |
| `AddToVerificationRecord` | `object/verification.go` | Records the sent verification code, its receiver, provider, and timestamp in the database [object/verification.go:187-210](). |
| `IsAllowSend` | `object/verification.go` | Checks if a new verification code can be sent, enforcing a cooldown period based on `application.CodeResendTimeout` [object/verification.go:83-108]().

**Sources:** [controllers/verification.go:30-150](), [controllers/account.go:171-200](), [object/verification.go:360-380](), [object/verification.go:187-210](), [object/verification.go:83-108]()

---

# Page: Multi-Factor Authentication

# Multi-Factor Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [captcha/aliyun.go](captcha/aliyun.go)
- [captcha/default.go](captcha/default.go)
- [captcha/geetest.go](captcha/geetest.go)
- [captcha/hcaptcha.go](captcha/hcaptcha.go)
- [captcha/provider.go](captcha/provider.go)
- [captcha/recaptcha.go](captcha/recaptcha.go)
- [captcha/turnstile.go](captcha/turnstile.go)
- [controllers/mfa.go](controllers/mfa.go)
- [controllers/service.go](controllers/service.go)
- [object/mfa.go](object/mfa.go)
- [object/mfa_radius.go](object/mfa_radius.go)
- [object/mfa_radius_test.go](object/mfa_radius_test.go)
- [object/mfa_sms.go](object/mfa_sms.go)
- [object/mfa_totp.go](object/mfa_totp.go)
- [object/mfa_totp_test.go](object/mfa_totp_test.go)
- [object/radius.go](object/radius.go)
- [object/sms.go](object/sms.go)
- [object/verification.go](object/verification.go)
- [radius/server.go](radius/server.go)
- [radius/server_test.go](radius/server_test.go)
- [radius/util.go](radius/util.go)

</details>



This document covers Casdoor's multi-factor authentication (MFA) and verification code system. The system provides verification capabilities through TOTP, SMS, Email, RADIUS, and push-based channels for various authentication scenarios including user registration, login, password reset, and dedicated MFA flows.

## System Architecture

The MFA system operates through a verification code mechanism and specialized MFA utilities that support multiple communication channels and enforcement rules.

### Core MFA and Verification Flow

The following diagram illustrates the interaction between frontend components, controllers, and the underlying MFA utility logic.

```mermaid
graph TD
    subgraph "Frontend Layer"
        MfaPage["web/src/auth/MfaSetupPage.js"]
        UserBackend["web/src/backend/UserBackend.js"]
        MfaBackend["web/src/backend/MfaBackend.js"]
    end
    
    subgraph "Controller Layer"
        MfaController["controllers/mfa.go<br/>MfaSetupInitiate()<br/>MfaSetupVerify()"]
        VerificationController["controllers/verification.go<br/>SendVerificationCode()"]
    end
    
    subgraph "Business Logic (Code Entity Space)"
        MfaUtil["object/mfa.go<br/>GetMfaUtil()"]
        TotpUtil["object/mfa_totp.go<br/>TotpMfa struct"]
        SmsEmailUtil["object/mfa_sms.go<br/>SmsMfa struct"]
        RadiusUtil["object/mfa_radius.go<br/>RadiusMfa struct"]
        PushUtil["object/mfa_push.go<br/>PushMfa struct"]
        VerifyLogic["object/verification.go<br/>CheckVerificationCode()"]
    end
    
    subgraph "Data & Providers"
        UserDB[("User Table<br/>mfa_phone_enabled<br/>totp_secret")]
        VerifyDB[("VerificationRecord Table")]
        SmsProvider["object/sms.go<br/>SendSms()"]
        EmailProvider["object/email.go<br/>SendEmail()"]
        RadiusServer["radius/server.go<br/>StartRadiusServer()"]
        PushProvider["object/push.go<br/>SendPushNotification()"]
    end
    
    MfaPage --> MfaBackend
    MfaBackend --> MfaController
    MfaController --> MfaUtil
    MfaUtil --> TotpUtil
    MfaUtil --> SmsEmailUtil
    MfaUtil --> RadiusUtil
    MfaUtil --> PushUtil
    
    UserBackend --> VerificationController
    VerificationController --> VerifyLogic
    VerifyLogic --> VerifyDB
    
    SmsEmailUtil --> SmsProvider
    SmsEmailUtil --> EmailProvider
    TotpUtil --> UserDB
    RadiusUtil --> RadiusServer
    PushUtil --> PushProvider
```

Sources: [controllers/mfa.go:33-85](), [object/mfa_sms.go:23-25](), [object/verification.go:110-161](), [object/mfa.go:55-70]()

## MFA Methods

Casdoor supports several MFA methods, each implemented via the `MfaInterface` and managed by the factory function `GetMfaUtil` [object/mfa.go:55-70]().

### 1. TOTP (Authenticator App)
The Time-based One-Time Password (TOTP) implementation uses a 30-second period and 6-digit codes.
- **Initiation**: The `Initiate` function generates a secret and a provisioning URI (URL) for QR codes using the `pquerna/otp` library [object/mfa_totp.go:36-59]().
- **Verification**: Validates the passcode using `totp.ValidateCustom` with a skew of 1 to account for clock drift [object/mfa_totp.go:96-112]().
- **Storage**: The secret is stored in the `totp_secret` column of the `User` table [object/mfa_totp.go:80-94]().

### 2. SMS and Email MFA
These methods leverage the internal verification code system.
- **Implementation**: Handled by the `SmsMfa` struct which wraps `MfaProps`. This same struct is used for both SMS and Email by varying the `MfaType` [object/mfa_sms.go:23-25](), [object/mfa_sms.go:91-111]().
- **Process**: During `SetupVerify` or `Verify`, it calls `CheckVerificationCode` to validate the 6-digit code sent to the destination [object/mfa_sms.go:34-48]().
- **Enablement**: Updates user flags like `mfa_phone_enabled` or `mfa_email_enabled` and synchronizes the verified status [object/mfa_sms.go:50-73]().

### 3. RADIUS and Push Verification
- **RADIUS**: Validates credentials against a RADIUS server. The `MfaSetupVerify` controller handles the logic for `RadiusType` by checking for a RADIUS username and provider URL [controllers/mfa.go:133-143](). The actual RADIUS authentication is handled by the `radius` package, specifically `radius.PacketServer` and `handlerRadius` [radius/server.go:40-61]().
- **Push**: Sends a notification to a mobile device for approval. It requires a push notification receiver and a provider configured in the `MfaProps` [controllers/mfa.go:144-155]().

Sources: [object/mfa_totp.go:25-34](), [object/mfa_sms.go:91-111](), [controllers/mfa.go:96-169](), [radius/server.go:40-61]()

## Verification Code System

The system handles one-time codes for non-MFA scenarios (signup, reset) and acts as the transport layer for SMS/Email MFA.

### Verification Types and Logic Flow

The following diagram maps the logical verification types to the code constants and their usage in the `VerificationRecord` table.

```mermaid
graph LR
    subgraph "Verification Types (Natural Language)"
        Signup["Sign Up"]
        Reset["Reset Creds"]
        Login["Passwordless"]
        Forget["Forget Password"]
        MfaS["MFA Setup"]
        MfaA["MFA Auth"]
    end

    subgraph "Code Constants (object/verification.go)"
        SV["SignupVerification"]
        RV["ResetVerification"]
        LV["LoginVerification"]
        FV["ForgetVerification"]
        MSV["MfaSetupVerification"]
        MAV["MfaAuthVerification"]
    end

    subgraph "Storage Entity (object/verification.go)"
        VR["VerificationRecord"]
        VR_Type["Type (string)"]
        VR_Code["Code (string)"]
        VR_Used["IsUsed (bool)"]
        VR_Receiver["Receiver (string)"]
        VR_Time["Time (int64)"]
    end

    Signup --> SV
    Reset --> RV
    Login --> LV
    Forget --> FV
    MfaS --> MSV
    MfaA --> MAV

    SV & RV & LV & FV & MSV & MAV --> VR_Type
    VR --> VR_Type
    VR --> VR_Code
    VR --> VR_Used
    VR --> VR_Receiver
    VR --> VR_Time
```

Sources: [object/verification.go:68-81]()

### Verification Code Generation and Storage
Verification codes are typically 6-digit random numbers generated by `getRandomCode(6)` [object/verification.go:115](). These codes, along with other details like the receiver, type, and creation time, are stored in the `VerificationRecord` table via `AddToVerificationRecord` [object/verification.go:187-210]().

### Rate Limiting and Security
The system prevents abuse through several mechanisms:
- **Resend Timeout**: The `IsAllowSend` function checks the last record for a user or IP. It defaults to 60 seconds but can be overridden by the `CodeResendTimeout` property in the `Application` object [object/verification.go:83-108]().
- **Expiration**: Records are valid only within 24 hours as checked by `filterRecordIn24Hours` [object/verification.go:212-223]().
- **Single Use**: The `is_used` flag in `VerificationRecord` ensures a code cannot be reused after a successful check [object/verification.go:79-80]().
- **Wrong Attempts Limit**: The `verifyCodeErrorMap` tracks wrong attempts for a given receiver. After a certain number of wrong attempts, a timeout is imposed before new attempts are allowed [object/verification.go:41-44]().

Sources: [object/verification.go:41-44](), [object/verification.go:79-80](), [object/verification.go:83-108](), [object/verification.go:115](), [object/verification.go:187-210](), [object/verification.go:212-223]()

## MFA Setup and Enforcement

### Setup Workflow
The setup process in the frontend (`MfaSetupPage.js`) follows a three-step wizard:
1. **Identity Verification**: User confirms their identity (usually via password) through the `CheckPasswordForm` [web/src/auth/MfaSetupPage.js:192-206]().
2. **MFA Initiation**: Calls `/api/mfa/setup/initiate` where the server generates secrets and recovery codes [web/src/auth/MfaSetupPage.js:89-103](), [controllers/mfa.go:33-85]().
3. **Verification & Enablement**: User enters the first code to prove the channel works via `MfaVerifyForm`, then finalizes the binding via `/api/mfa/setup/enable` [web/src/auth/MfaSetupPage.js:207-234]().

### Recovery Codes
During MFA initiation, a unique recovery code is generated using `util.GenerateUUID()` [controllers/mfa.go:79-80](). These codes are stored in the user's `recovery_codes` array and allow access if the primary MFA device is unavailable [object/mfa_sms.go:53](). The `MfaRecover` function handles the validation and consumption of these codes [object/mfa.go:72-96]().

### MFA Enforcement Rules
Casdoor allows administrators to define MFA enforcement rules at the organization level. These rules can dictate when MFA is required (e.g., always, for specific user groups, or based on IP ranges). The `MfaRememberInHours` property in the `Organization` object determines how long a user's MFA session is remembered [controllers/mfa.go:81]().

Sources: [controllers/mfa.go:33-85](), [controllers/mfa.go:79-80](), [controllers/mfa.go:81](), [object/mfa.go:72-96](), [object/mfa_sms.go:53](), [web/src/auth/MfaSetupPage.js:191-244]()

## Provider Integration

### SMS Provider Logic
The `SendSms` function in `object/sms.go` handles provider-specific quirks:
- **Twilio**: If a template contains `%s`, it performs a manual string replacement before calling the sender client [object/sms.go:55-63]().
- **Aliyun**: Automatically strips the `+86` prefix from phone numbers [object/sms.go:64-68]().
- **Custom HTTP**: Dispatches SMS via arbitrary HTTP requests (GET/POST/PUT/DELETE) using the `HttpSmsClient`. It supports placeholder replacement for `{mobile}` and `{code}` in the endpoint URL [object/sms_custom_http.go:78-87]().
- **Supported Providers**: The `getSmsClient` function supports various SMS providers including Huawei Cloud, Azure ACS, Alibaba Cloud PNVS SMS, Twilio, and Tencent Cloud [object/sms.go:29-41]().

### Email Provider Logic
The system supports advanced email delivery through several provider types:
- **SMTP**: Default provider type, supporting SSL modes (Auto, Enable, Disable) [object/email.go:52-65]().
- **Custom HTTP Email**: Similar to SMS, allows sending emails via external HTTP APIs with custom headers and body mapping [email/provider.go:25-26]().
- **Specialized APIs**: Native support for Azure ACS, SendGrid, and Resend [email/provider.go:22-30]().

Sources: [object/sms.go:29-41](), [object/sms.go:49-82](), [object/sms_custom_http.go:28-57](), [email/provider.go:21-34]()

## API Reference

### MFA Management APIs
- `POST /api/mfa/setup/initiate`: Starts the binding process and returns secrets/QR URLs [controllers/mfa.go:33]().
- `POST /api/mfa/setup/verify`: Validates a passcode during the setup phase [controllers/mfa.go:95]().
- `POST /api/mfa/setup/enable`: Finalizes the MFA configuration for the user profile [controllers/mfa.go:180]().

### Service APIs (SDK Usage)
- `POST /api/send-email`: Dispatches an email via the application's configured provider. Supports testing via the "TestSmtpServer" keyword [controllers/service.go:57-164]().
- `POST /api/send-sms`: Dispatches an SMS message via the configured provider [controllers/service.go:175-204]().

Sources: [controllers/mfa.go:15-169](), [controllers/service.go:48-204]()

---

# Page: Application Management

# Application Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/application.go](controllers/application.go)
- [controllers/organization.go](controllers/organization.go)
- [controllers/provider.go](controllers/provider.go)
- [object/application.go](object/application.go)
- [object/application_item.go](object/application_item.go)
- [object/organization.go](object/organization.go)
- [object/provider_item.go](object/provider_item.go)

</details>



Application Management in Casdoor handles the configuration and lifecycle of client applications that integrate with the Casdoor identity and access management platform. This system enables administrators to define how applications authenticate users, customize their login/signup interfaces, and configure protocol-specific settings for OAuth, SAML, and other integration methods.

For information about user authentication flows, see [User Authentication System](#2). For details about provider integrations, see [Provider System](#4). For OAuth token management, see [Token and OAuth System](#6).

## Core Application Entity

The `Application` struct serves as the central configuration entity for all client applications in Casdoor. Each application represents a separate client that uses Casdoor for identity services.

```mermaid
graph TB
    subgraph "Application Core Structure [object/application.go]"
        App["Application struct"]
        App --> Basic["Basic Properties<br/>• Owner<br/>• Name<br/>• DisplayName<br/>• Logo<br/>• Organization"]
        App --> Auth["Authentication Config<br/>• SigninMethods<br/>• EnablePassword<br/>• EnableSignUp<br/>• EnableWebAuthn"]
        App --> OAuth["OAuth/OIDC Config<br/>• ClientId<br/>• ClientSecret<br/>• RedirectUris<br/>• TokenFormat<br/>• GrantTypes"]
        App --> SAML["SAML Config<br/>• SamlReplyUrl<br/>• SamlAttributes<br/>• EnableSamlCompress<br/>• EnableSamlPostBinding"]
        App --> UI["UI Customization<br/>• SignupItems<br/>• SigninItems<br/>• HeaderHtml<br/>• PageHtml"]
        App --> Providers["Provider Integration<br/>• Providers array<br/>• ProviderItem configs"]
    end
    
    subgraph "Supporting Structures [object/application.go]"
        SigninMethod["SigninMethod struct<br/>• Name<br/>• DisplayName<br/>• Rule"]
        SignupItem["SignupItem struct<br/>• Name<br/>• Visible<br/>• Required<br/>• Type<br/>• Options"]
        SigninItem["SigninItem struct<br/>• Name<br/>• Visible<br/>• Label<br/>• CustomCss"]
        ProviderItem["ProviderItem struct<br/>• Name<br/>• Provider reference<br/>• Rule"]
        ScopeItem["ScopeItem struct<br/>• Name<br/>• Tools (MCP)"]
    end
    
    Auth --> SigninMethod
    UI --> SignupItem
    UI --> SigninItem
    Providers --> ProviderItem
    App --> ScopeItem
```

Sources: [object/application.go:92-147](), [object/application.go:26-90]()

## Authentication Configuration

Applications define multiple authentication methods through the `SigninMethods` array, which controls how users can authenticate. The system supports various authentication mechanisms that can be enabled independently.

```mermaid
graph TB
    subgraph "Authentication Methods Configuration [object/application.go]"
        App["Application"]
        App --> SM["SigninMethods array"]
        
        SM --> Password["Password Method<br/>Name: 'Password'<br/>Rule: 'All'/'None'"]
        SM --> VerCode["Verification Code<br/>Name: 'Verification code'<br/>Rule: 'All'/'Email only'/'Phone only'"]
        SM --> WebAuthn["WebAuthn Method<br/>Name: 'WebAuthn'<br/>Rule: 'None'"]
        SM --> FaceID["Face ID Method<br/>Name: 'Face ID'<br/>Rule: 'None'"]
    end
    
    subgraph "Frontend Integration"
        ListPage["ApplicationListPage.js"]
        NewApp["newApplication() defaults"]
        NewApp --> DefaultMethods["Default SigninMethods<br/>Password, VerCode, WebAuthn, Face ID"]
    end
    
    SM --> ListPage
```

Sources: [object/application.go:132](), [object/application.go:26-46]()

### Application Configuration Details
For detailed technical specifications of application settings, signin methods, and validation rules, see **[Application Configuration](#3.1)**.

## User Interface Customization

Applications provide extensive UI customization through `SignupItems` and `SigninItems` arrays that define form layouts, styling, and user experience elements.

### Signup and Signin Form Logic
The signup form is dynamically generated based on the `SignupItems` configuration, supporting various field types and validation regexes [object/application.go:49-60](). Similarly, the signin form uses `SigninItems` to control the visibility and labels of UI elements [object/application.go:62-70]().

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Signup Fields** | `SignupItem` | Defines fields like Username, Email, and Password with visibility/required flags [object/application.go:49-60](). |
| **Signin UI** | `SigninItem` | Controls UI components on the login page, including custom CSS [object/application.go:62-70](). |
| **Header/Page HTML** | `HeaderHtml` / `PageHtml` | Custom HTML content injected into the application's login pages [object/application.go:111-112](). |

Sources: [object/application.go:49-70](), [object/application.go:111-112]()

## Protocol Integration

Applications support multiple authentication protocols through dedicated configuration sections.

### OAuth 2.0 and OpenID Connect
The `Application` entity stores essential OAuth metadata including `ClientId`, `ClientSecret`, and `RedirectUris` [object/application.go:145-147](). It supports multiple token formats such as `JWT` and `JWT-Standard` [object/application.go:135]().

### SAML and CAS Integration
Casdoor acts as an Identity Provider (IdP) for SAML and CAS protocols.
- **SAML**: Configuration includes `SamlReplyUrl`, `SamlAttributes`, and signature settings [object/application.go:130](), [object/application.go:139-141]().
- **CAS**: Supports CAS 2.0 and 3.0 protocols.
- **SCIM**: Provides cross-domain identity management via organization syncers.

For implementation details and protocol discovery, see **[SAML and CAS Integration](#3.2)**.

Sources: [object/application.go:130](), [object/application.go:139-141](), [object/application.go:145-147]()

## Application Lifecycle Management

### Application CRUD Operations

```mermaid
graph TB
    subgraph "Backend API [controllers/application.go]"
        GetApp["GetApplication()"]
        GetApps["GetApplications()"]
        UpdateApp["UpdateApplication()"]
        AddApp["AddApplication()"]
        DeleteApp["DeleteApplication()"]
    end
    
    subgraph "Frontend Services"
        fetchGet["getApplication()"]
        fetchUpdate["updateApplication()"]
        fetchAdd["addApplication()"]
        fetchDelete["deleteApplication()"]
    end
    
    subgraph "React Components"
        EditPage["ApplicationEditPage.js"]
        ListPage["ApplicationListPage.js"]
    end
    
    EditPage --> fetchGet
    EditPage --> fetchUpdate
    ListPage --> fetchAdd
    ListPage --> fetchDelete
    fetchGet --> GetApp
    fetchUpdate --> UpdateApp
    fetchAdd --> AddApp
    fetchDelete --> DeleteApp
```

Sources: [controllers/application.go:34-74](), [controllers/application.go:77-118](), [controllers/application.go:212-220](), [controllers/application.go:223-231](), [controllers/application.go:234-242]()

### Security and Access Control
Applications can be restricted by IP addresses using `IpRestriction` [object/application.go:143](). During retrieval, the system can provide a `certPublicKey` derived from the associated `Cert` to verify application authenticity [object/application.go:137](). The backend controller enforces IP checks during `GetApplication` calls [controllers/application.go:114-115]().

Sources: [object/application.go:137](), [object/application.go:143](), [controllers/application.go:114-115]()

---

# Page: Application Configuration

# Application Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [captcha/aliyun.go](captcha/aliyun.go)
- [captcha/default.go](captcha/default.go)
- [captcha/geetest.go](captcha/geetest.go)
- [captcha/hcaptcha.go](captcha/hcaptcha.go)
- [captcha/provider.go](captcha/provider.go)
- [captcha/recaptcha.go](captcha/recaptcha.go)
- [captcha/turnstile.go](captcha/turnstile.go)
- [controllers/application.go](controllers/application.go)
- [controllers/organization.go](controllers/organization.go)
- [controllers/provider.go](controllers/provider.go)
- [object/application.go](object/application.go)
- [object/application_item.go](object/application_item.go)
- [object/application_util.go](object/application_util.go)
- [object/application_util_test.go](object/application_util_test.go)
- [object/organization.go](object/organization.go)
- [object/provider_item.go](object/provider_item.go)

</details>



This document covers the comprehensive application configuration system in Casdoor, detailing how client applications are configured and customized to provide tailored authentication experiences. Application configuration encompasses authentication methods, user interface customization, provider integration, and protocol-specific settings.

For information about multi-tenant organization management, see [Organization Management](#5). For details about external provider setup, see [Provider System](#4). For OAuth and token configuration, see [Token and OAuth System](#6).

## Application Structure Overview

Applications in Casdoor are the primary configuration entity that defines how users interact with the authentication system. Each application contains comprehensive configuration for authentication flows, user interface appearance, and integration settings.

The following diagram illustrates the relationship between the high-level application settings and the underlying code entities defined in the `object` package and frontend components.

```mermaid
graph TB
    subgraph "Application Configuration (Code Entity Space)"
        APP["Application struct (object/application.go)"]
        BASIC["Basic Settings"]
        AUTH["Authentication Config"]
        UI["UI Customization"]
        PROVIDERS["Provider Integration"]
        SAML["SAML Settings"]
        OAUTH["OAuth Settings"]
    end
    
    subgraph "Authentication Methods"
        SIGNIN_METHODS["SigninMethod[] (object/application.go)"]
        PASSWORD["Password Auth"]
        VERIFICATION["Verification Code"]
        WEBAUTHN["WebAuthn"]
        FACEID["Face ID"]
    end
    
    subgraph "UI Configuration"
        SIGNIN_ITEMS["SigninItem[] (object/application.go)"]
        SIGNUP_ITEMS["SignupItem[] (object/application.go)"]
        LOGO["Logo Display"]
        USERNAME["Username Input"]
        PROVIDERS_UI["Provider Buttons"]
        CUSTOM_CSS["Custom CSS"]
    end
    
    subgraph "Provider Integration"
        PROVIDER_ITEMS["ProviderItem[] (object/provider_item.go)"]
        OAUTH_PROVIDERS["OAuth Providers"]
        SAML_PROVIDERS["SAML Providers"]
        COMM_PROVIDERS["Communication Providers"]
        STORAGE_PROVIDERS["Storage Providers"]
    end
    
    APP --> BASIC
    APP --> AUTH
    APP --> UI
    APP --> PROVIDERS
    APP --> SAML
    APP --> OAUTH
    
    AUTH --> SIGNIN_METHODS
    SIGNIN_METHODS --> PASSWORD
    SIGNIN_METHODS --> VERIFICATION
    SIGNIN_METHODS --> WEBAUTHN
    SIGNIN_METHODS --> FACEID
    
    UI --> SIGNIN_ITEMS
    UI --> SIGNUP_ITEMS
    SIGNIN_ITEMS --> LOGO
    SIGNIN_ITEMS --> USERNAME
    SIGNIN_ITEMS --> PROVIDERS_UI
    UI --> CUSTOM_CSS
    
    PROVIDERS --> PROVIDER_ITEMS
    PROVIDER_ITEMS --> OAUTH_PROVIDERS
    PROVIDER_ITEMS --> SAML_PROVIDERS
    PROVIDER_ITEMS --> COMM_PROVIDERS
    PROVIDER_ITEMS --> STORAGE_PROVIDERS
```

Sources: [object/application.go:93-143](), [object/provider_item.go:17-30]()

## Core Application Settings

The `Application` struct defined in `object/application.go` contains fundamental configuration properties that control application behavior and appearance.

| Setting | Type | Purpose |
|---------|------|---------|
| `Owner` | string | The owner of the application (usually "admin") [object/application.go:93]() |
| `Name` | string | Unique application identifier [object/application.go:94]() |
| `Organization` | string | Associated organization for multi-tenancy [object/application.go:107]() |
| `Logo` | string | Application logo URL [object/application.go:97]() |
| `HomepageUrl` | string | Application homepage URL [object/application.go:101]() |
| `EnableSignUp` | bool | Controls user registration availability [object/application.go:114]() |
| `EnableSigninSession` | bool | Enables persistent signin sessions [object/application.go:117]() |
| `EnableAutoSignin` | bool | Automatic signin for returning users [object/application.go:118]() |
| `RedirectUris` | []string | Allowed OAuth redirect URIs [object/application.go:148]() |

### Application Lifecycle and Extensions

When an application is retrieved, the backend extends the `Application` object with related data. The `controllers/application.go` handles API requests for applications, calling `object.GetApplication` or `object.GetApplications`. These functions, in turn, utilize utility functions like `extendApplicationWithProviders` and `extendApplicationWithOrg` to enrich the application data.

```mermaid
graph TD
    subgraph "Application Data Retrieval (Code Entity Space)"
        API_CONTROLLER["controllers.ApiController"]
        GET_APP_HANDLER["GetApplication() (controllers/application.go)"]
        GET_APPS_HANDLER["GetApplications() (controllers/application.go)"]
        OBJECT_GET_APP["object.GetApplication()"]
        OBJECT_GET_APPS["object.GetApplications()"]
        EXTEND_PROV["object.extendApplicationWithProviders() (object/application_util.go)"]
        EXTEND_ORG["object.extendApplicationWithOrg() (object/application_util.go)"]
        EXTEND_SIGNIN_ITEMS["object.extendApplicationWithSigninItems() (object/application_util.go)"]
        EXTEND_SIGNIN_METHODS["object.extendApplicationWithSigninMethods() (object/application_util.go)"]
    end
    
    API_CONTROLLER -- "/get-application" --> GET_APP_HANDLER
    API_CONTROLLER -- "/get-applications" --> GET_APPS_HANDLER
    GET_APP_HANDLER --> OBJECT_GET_APP
    GET_APPS_HANDLER --> OBJECT_GET_APPS
    OBJECT_GET_APP --> EXTEND_PROV
    OBJECT_GET_APP --> EXTEND_ORG
    OBJECT_GET_APP --> EXTEND_SIGNIN_ITEMS
    OBJECT_GET_APP --> EXTEND_SIGNIN_METHODS
    OBJECT_GET_APPS --> EXTEND_PROV
    OBJECT_GET_APPS --> EXTEND_ORG
    OBJECT_GET_APPS --> EXTEND_SIGNIN_ITEMS
    OBJECT_GET_APPS --> EXTEND_SIGNIN_METHODS
```

Sources: [controllers/application.go:34-74](), [controllers/application.go:86-117](), [object/application_util.go:42-55](), [object/application_util.go:57-61](), [object/application_util.go:63-169](), [object/application_util.go:171-196]()

## Authentication Method Configuration

Authentication methods are configured through the `SigninMethod` struct, which defines available authentication options and their rules.

### SigninMethod Structure

```go
type SigninMethod struct {
	Name        string `xorm:"varchar(100) notnull pk" json:"name"`
	DisplayName string `xorm:"varchar(100)" json:"displayName"`
	Rule        string `json:"rule"`
}
```
The `Rule` field can be used to control the visibility or enablement of a sign-in method. For example, `SigninMethodRuleHidePassword` (or its legacy value `SigninMethodRuleHidePasswordLegacy`) will disable the method even if it's configured [object/application.go:33-37](). The `IsHidden()` method checks for these rules [object/application.go:40-45]().

The system initializes default signin methods when an application is extended via `extendApplicationWithSigninMethods()` if no methods are explicitly configured:
- **Password**: Rule "All" (if `EnablePassword` is true)
- **Verification code**: Rule "All" (if `EnableCodeSignin` is true)
- **WebAuthn**: Rule "None" (if `EnableWebAuthn` is true)
- **Face ID**: Rule "None"

Sources: [object/application.go:26-30](), [object/application.go:33-37](), [object/application.go:40-45](), [object/application_util.go:171-196]()

## User Interface Configuration

The user interface is configured through `SigninItem` and `SignupItem` structures that define form elements and their appearance.

### SigninItem Configuration

`SigninItem` controls the signin page layout and component visibility. It includes a `Rule` field and an `IsCustom` flag for user-defined elements.

```go
type SigninItem struct {
	Name        string `json:"name"`
	Visible     bool   `json:"visible"`
	Label       string `json:"label"`
	CustomCss   string `json:"customCss"`
	Placeholder string `json:"placeholder"`
	Rule        string `json:"rule"`
	IsCustom    bool   `json:"isCustom"`
}
```
The `extendApplicationWithSigninItems()` function populates default `SigninItem` entries if the application's `SigninItems` list is empty. These defaults include items like "Back button", "Languages", "Logo", "Signin methods", "Username", "Password", "Verification code", "Agreement", "Forgot password?", "Login button", "Signup link", and "Providers", each with default visibility and CSS [object/application_util.go:63-161]().

Sources: [object/application.go:62-70](), [object/application_util.go:63-161]()

### SignupItem Configuration

`SignupItem` defines the registration form fields. Default items include ID, Username, Display name, Password, Email, and Phone.

```go
type SignupItem struct {
	Name        string   `json:"name"`
	Visible     bool     `json:"visible"`
	Required    bool     `json:"required"`
	Prompted    bool     `json:"prompted"`
	Type        string   `json:"type"`
	CustomCss   string   `json:"customCss"`
	Label       string   `json:"label"`
	Placeholder string   `json:"placeholder"`
	Options     []string `json:"options"`
	Regex       string   `json:"regex"`
	Rule        string   `json:"rule"`
}
```
The `signupItemFields` map in `object/application_item.go` defines which user fields correspond to each `SignupItem` name, allowing for dynamic clearing of hidden fields via `ClearHiddenSignupFields()` [object/application_item.go:188-236]().

Sources: [object/application.go:49-60](), [object/application_item.go:188-236]()

## Provider Integration Configuration

Applications integrate external providers through `ProviderItem` entries. These entries determine how specific providers (like GitHub or SMTP) are utilized within the application's context.

### ProviderItem Structure

The `ProviderItem` links an application to a `Provider` object and defines usage rules such as `CanSignUp` and `CountryCodes` for SMS providers.

```go
type ProviderItem struct {
	Owner string `json:"owner"`
	Name  string `json:"name"`

	CanSignUp    bool      `json:"canSignUp"`
	CanSignIn    bool      `json:"canSignIn"`
	CanUnlink    bool      `json:"canUnlink"`
	BindingRule  *[]string `json:"bindingRule"`
	CountryCodes []string  `json:"countryCodes"`
	Prompted     bool      `json:"prompted"`
	SignupGroup  string    `json:"signupGroup"`
	Rule         string    `json:"rule"`
	Provider     *Provider `json:"provider"`
}
```
The `extendApplicationWithProviders()` function populates the `Provider` field within each `ProviderItem` by fetching the actual `Provider` object from the database using `getProviderMap()` [object/application_util.go:42-55]().

Sources: [object/provider_item.go:17-30](), [object/application_util.go:42-55]()

### Captcha Rules and Integration

Applications can specify a captcha provider. The `captcha` package provides an interface `CaptchaProvider` and a factory function `GetCaptchaProvider` to instantiate different captcha implementations [captcha/provider.go:19-21](), [captcha/provider.go:23-44]().

| Captcha Type | Implementation Logic |
|--------------|----------------------|
| `Default` | Handled by `NewDefaultCaptchaProvider()` [captcha/provider.go:26]() |
| `reCAPTCHA` | Handled by `NewReCaptchaProvider()` [captcha/provider.go:28-32](), verifies using `ReCaptchaVerifyUrl` [captcha/recaptcha.go:26-66]() |
| `Aliyun Captcha` | Handled by `NewAliyunCaptchaProvider()` [captcha/provider.go:34](), verifies using `AliyunCaptchaVerifyUrl` [captcha/aliyun.go:24-135]() |
| `hCaptcha` | Handled by `NewHCaptchaProvider()` [captcha/provider.go:36]() |
| `GEETEST` | Handled by `NewGEETESTCaptchaProvider()` [captcha/provider.go:38]() |
| `Cloudflare Turnstile` | Handled by `NewCloudflareTurnstileProvider()` [captcha/provider.go:40]() |

The `VerifyCaptchaByCaptchaType()` function acts as a dispatcher to the correct captcha provider's verification logic [captcha/provider.go:46-53]().

Sources: [captcha/provider.go:19-21](), [captcha/provider.go:23-44](), [captcha/provider.go:46-53](), [captcha/recaptcha.go:26-66](), [captcha/aliyun.go:24-135]()

## Redirect URI Validation

Casdoor validates `redirect_uri` against the `RedirectUris` list configured in the `Application` object. This is a critical security measure to prevent open redirect vulnerabilities. The `redirectUriMatchesPattern()` function performs this validation, supporting exact matches, subdomain matching for full URLs, and scheme-less patterns [object/application_util_test.go:19-78]().

| Field | Description |
|-------|-------------|
| `RedirectUris` | A list of exact match or wildcard URIs allowed for OAuth callbacks. [object/application.go:148]() |
| `ForcedRedirectOrigin` | If set, forces the redirect to use a specific origin. [object/application.go:150]() |

Sources: [object/application.go:148-150](), [object/application_util_test.go:19-78]()

## SAML Configuration

Applications support SAML 2.0 Identity Provider (IdP) features through specific flags and attribute mappings.

| Setting | Purpose |
|---------|---------|
| `SamlReplyUrl` | The ACS (Assertion Consumer Service) URL. [object/application.go:130]() |
| `EnableSamlCompress` | Whether to compress the SAML response. [object/application.go:121]() |
| `EnableSamlPostBinding` | Use HTTP-POST binding instead of HTTP-Redirect. [object/application.go:123]() |
| `SamlAttributes` | List of `SamlItem` defining attribute mappings in the assertion. [object/application.go:139]() |

The `SamlItem` struct defines the name, name format, and value for SAML attributes [object/application.go:72-75]().

Sources: [object/application.go:72-75](), [object/application.go:121-123](), [object/application.go:130](), [object/application.go:139]()

## OAuth and Token Configuration

Applications configure token behavior and OAuth flows.

| Setting | Purpose |
|---------|---------|
| `GrantTypes` | Allowed flows (e.g., `authorization_code`, `refresh_token`, `password`). [object/application.go:135]() |
| `TokenFormat` | Format of the token (e.g., `JWT`). [object/application.go:151]() |
| `TokenSigningMethod` | Algorithm used to sign tokens (e.g., `RS256`). [object/application.go:152]() |
| `ExpireInHours` | Access token lifetime. [object/application.go:155]() |
| `RefreshExpireInHours` | Refresh token lifetime. [object/application.go:156]() |

Sources: [object/application.go:135](), [object/application.go:151-152](), [object/application.go:155-156]()

## Application Change Trigger Cascade

When an application is updated, Casdoor manages the consistency of associated entities. Key utility functions in `object/application_util.go` ensure that application objects are properly extended with related data before being served or processed.

```mermaid
graph TD
    subgraph "Extension Cascade (object/application_util.go)"
        EXT_PROV["extendApplicationWithProviders()"]
        EXT_ORG["extendApplicationWithOrg()"]
        EXT_SIGNIN_ITEMS["extendApplicationWithSigninItems()"]
        EXT_SIGNIN_METHODS["extendApplicationWithSigninMethods()"]
        EXT_SIGNUP_ITEMS["extendApplicationWithSignupItems()"]
    end

    EXT_PROV --> |"Maps ProviderItem.Name to Provider objects"| GET_PROV_MAP["getProviderMap()"]
    EXT_SIGNIN_ITEMS --> |"Populates default SigninItems if empty"| SIGNIN_LIST["SigninItem List"]
    EXT_SIGNIN_METHODS --> |"Populates default SigninMethods if empty"| SIGNIN_METHODS_LIST["SigninMethod List"]
    EXT_SIGNUP_ITEMS --> |"Populates default SignupItems if empty"| SIGNUP_LIST["SignupItem List"]
```

Sources: [object/application_util.go:42-55](), [object/application_util.go:57-61](), [object/application_util.go:63-169](), [object/application_util.go:171-196](), [object/application_util.go:198-220]()

---

# Page: SAML and CAS Integration

# SAML and CAS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/cas.go](controllers/cas.go)
- [controllers/saml.go](controllers/saml.go)
- [controllers/scim.go](controllers/scim.go)
- [object/saml_idp.go](object/saml_idp.go)
- [object/saml_sp.go](object/saml_sp.go)
- [object/token_cas.go](object/token_cas.go)
- [scim/group_handler.go](scim/group_handler.go)
- [scim/server.go](scim/server.go)
- [scim/user_handler.go](scim/user_handler.go)
- [scim/util.go](scim/util.go)
- [swagger/swagger.json](swagger/swagger.json)
- [swagger/swagger.yml](swagger/swagger.yml)
- [util/time.go](util/time.go)
- [util/time_test.go](util/time_test.go)

</details>



This document covers Casdoor's implementation of SAML Identity Provider functionality, CAS (Central Authentication Service) protocol support (2.0 and 3.0), OIDC Discovery, and the SCIM protocol for cross-domain identity management.

## System Architecture

Casdoor implements both SAML Identity Provider (IdP) and CAS server functionality, allowing client applications to authenticate users through either protocol. The system provides standards-compliant implementations with support for various authentication flows and token formats.

```mermaid
graph TB
    subgraph "Client Applications"
        ["SAML Service Provider Applications"]
        ["CAS Client Applications"]
        ["SCIM Client Identity Managers"]
        ["OIDC Relying Parties"]
    end
    
    subgraph "Casdoor Core"
        APP_CONFIG["Application Configuration<br/>controllers/application.go"]
        SAML_IDP["SAML Identity Provider<br/>object/saml_idp.go"]
        CAS_SERVER["CAS Server<br/>object/token_cas.go"]
        SCIM_SERVER["SCIM Server<br/>scim/server.go"]
        OIDC_DISCOVERY["OIDC Discovery<br/>swagger/swagger.json"]
        USER_AUTH["User Authentication System"]
    end
    
    subgraph "Protocol Endpoints"
        SAML_META["/api/saml/metadata"]
        SAML_SSO["/login/saml/authorize/:owner/:application"]
        CAS_VALIDATE["/cas/p3/serviceValidate"]
        SCIM_API["/scim/v2/Users"]
        OIDC_CONFIG["/.well-known/openid-configuration"]
        OIDC_JWKS["/.well-known/jwks"]
    end
    
    ["SAML Service Provider Applications"] --> SAML_META
    ["SAML Service Provider Applications"] --> SAML_SSO
    ["CAS Client Applications"] --> CAS_VALIDATE
    ["SCIM Client Identity Managers"] --> SCIM_API
    ["OIDC Relying Parties"] --> OIDC_CONFIG
    ["OIDC Relying Parties"] --> OIDC_JWKS
    
    SAML_META --> SAML_IDP
    SAML_SSO --> SAML_IDP
    CAS_VALIDATE --> CAS_SERVER
    SCIM_API --> SCIM_SERVER
    OIDC_CONFIG --> OIDC_DISCOVERY
    OIDC_JWKS --> OIDC_DISCOVERY
    
    SAML_IDP --> USER_AUTH
    CAS_SERVER --> USER_AUTH
    SCIM_SERVER --> USER_AUTH
```

Sources: [object/saml_idp.go:42-42](), [object/token_cas.go:35-42](), [controllers/saml.go:55-70](), [swagger/swagger.json:33-47](), [swagger/swagger.json:17-31]()

## SAML Identity Provider Implementation

Casdoor's SAML IdP implementation provides complete SAML 2.0 support with metadata generation, authentication request processing, and response signing.

### SAML Response Generation

The core SAML response generation is handled by the `NewSamlResponse` function, which creates standards-compliant SAML 2.0 assertions. It supports configurable NameID formats and custom attribute mapping based on the `Application` settings.

| Feature | Code Entity | Description |
|:---|:---|:---|
| **NameID** | `user.Name` or `user.Email` | Configured via `application.UseEmailAsSamlNameId` [object/saml_idp.go:73-83]() |
| **Attributes** | `application.SamlAttributes` | Maps user properties to `saml:AttributeStatement` [object/saml_idp.go:107-140]() |
| **Signing** | `X509Key` | Uses RSA private keys and X.509 certificates for XML signatures [object/saml_idp.go:159-162]() |
| **Conditions** | `saml:Conditions` | Sets `NotBefore` and `NotOnOrAfter` (24h default) [object/saml_idp.go:95-97]() |
| **Audience** | `saml:Audience` | Includes Issuer and `application.RedirectUris` [object/saml_idp.go:98-105]() |

Sources: [object/saml_idp.go:42-151](), [object/saml_idp.go:159-162]()

### SAML Metadata Generation

The `GetSamlMeta` function in the controller layer triggers metadata generation for an application. The backend `GetSamlMeta` (invoked via `object.GetSamlMeta`) constructs the `IdpEntityDescriptor`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        FUNC_GETSAMLMETA_CONTROLLER["controllers.ApiController.GetSamlMeta()"]
        FUNC_GETSAMLMETA_OBJECT["object.GetSamlMeta()"]
        STRUCT_IDPENTITYDESCRIPTOR["object.IdpEntityDescriptor"]
        STRUCT_IDPSSODESCRIPTOR["object.IdpSSODescriptor"]
        STRUCT_KEYDESCRIPTOR["object.KeyDescriptor"]
        STRUCT_X509DATA["object.X509Data"]
    end

    subgraph "Natural Language Space"
        ENTITY_ID["Entity ID (Issuer)"]
        X509_CERT["X.509 Certificate"]
        SSO_BINDING["SSO Binding (POST/Redirect)"]
    end

    FUNC_GETSAMLMETA_CONTROLLER --> FUNC_GETSAMLMETA_OBJECT
    FUNC_GETSAMLMETA_OBJECT --> STRUCT_IDPENTITYDESCRIPTOR
    STRUCT_IDPENTITYDESCRIPTOR --> ENTITY_ID
    STRUCT_IDPENTITYDESCRIPTOR --> STRUCT_IDPSSODESCRIPTOR
    STRUCT_IDPSSODESCRIPTOR --> SSO_BINDING
    STRUCT_IDPSSODESCRIPTOR --> STRUCT_KEYDESCRIPTOR
    STRUCT_KEYDESCRIPTOR --> STRUCT_X509DATA
    STRUCT_X509DATA --> X509_CERT
```

Sources: [object/saml_idp.go:167-204](), [controllers/saml.go:25-53]()

## CAS Protocol Implementation

Casdoor implements a complete CAS server supporting CAS 1.0, 2.0, and 3.0 protocols.

### CAS Token Management

The CAS implementation uses in-memory thread-safe maps (`sync.Map`) to manage Service Tickets (ST) and Proxy Granting Tickets (PGT).

- **ST Storage**: `stToServiceResponse` stores mappings from ticket strings to `CasAuthenticationSuccessWrapper` [object/token_cas.go:130]().
- **PGT Storage**: `pgtToServiceResponse` stores proxy granting tickets [object/token_cas.go:133]().
- **Cleanup**: Tickets are typically removed upon successful validation via `LoadAndDelete` [object/token_cas.go:164-184]().

### CAS Validation Logic

Casdoor supports standard CAS validation flows including proxy support and attribute release. Validation endpoints like `/cas/p3/serviceValidate` are handled by `controllers.RootController.CasP3ServiceValidate` and `controllers.RootController.CasP3ProxyValidate`.

| Structure | Code Entity | Description |
|:---|:---|:---|
| **Response** | `CasServiceResponse` | The root XML/JSON response structure [object/token_cas.go:35-42]() |
| **Success** | `CasAuthenticationSuccess` | Contains user ID and released attributes [object/token_cas.go:50-57]() |
| **Attributes** | `CasAttributes` | Standard attributes like `Email`, `DisplayName`, and `Avatar` [object/token_cas.go:64-80]() |
| **Failure** | `CasAuthenticationFailure` | Error codes and messages for invalid tickets [object/token_cas.go:44-48]() |

Sources: [object/token_cas.go:35-113](), [object/token_cas.go:163-184](), [controllers/cas.go:62-85](), [controllers/cas.go:86-161]()

## OIDC Discovery

Casdoor provides OpenID Connect Discovery endpoints, allowing OIDC Relying Parties to automatically configure their connection to Casdoor. These endpoints conform to the OpenID Connect Discovery 1.0 specification.

- **Discovery Document**: The endpoint `/.well-known/openid-configuration` provides metadata about Casdoor's OIDC configuration, including issuer, authorization endpoint, token endpoint, and JWKS URI. This is handled by `RootController.GetOidcDiscovery` [swagger/swagger.json:33-47]().
- **JWKS Endpoint**: The endpoint `/.well-known/jwks` exposes the JSON Web Key Set (JWKS) containing the public keys used by Casdoor to sign ID Tokens. This is handled by `RootController.GetJwks` [swagger/swagger.json:17-31]().
- **Application-Specific Discovery**: Casdoor also supports application-specific discovery endpoints, such as `/.well-known/{application}/openid-configuration` and `/.well-known/{application}/jwks`, allowing for multi-tenant OIDC configurations [swagger/swagger.json:100-124](), [swagger/swagger.json:75-99]().
- **WebFinger**: The `/.well-known/webfinger` endpoint provides a way to discover OIDC providers for a given resource, handled by `RootController.GetWebFinger` [swagger/swagger.json:50-74]().

```mermaid
graph TD
    RP["OIDC Relying Party"]
    CASDOOR_OIDC["Casdoor OIDC Endpoints"]

    subgraph "Casdoor OIDC Endpoints"
        OIDC_CONFIG_EP["/.well-known/openid-configuration<br/>(RootController.GetOidcDiscovery)"]
        JWKS_EP["/.well-known/jwks<br/>(RootController.GetJwks)"]
        APP_OIDC_CONFIG_EP["/.well-known/{application}/openid-configuration<br/>(RootController.GetOidcDiscoveryByApplication)"]
        APP_JWKS_EP["/.well-known/{application}/jwks<br/>(RootController.GetJwksByApplication)"]
        WEBFINGER_EP["/.well-known/webfinger<br/>(RootController.GetWebFinger)"]
    end

    RP --> OIDC_CONFIG_EP
    RP --> JWKS_EP
    RP --> APP_OIDC_CONFIG_EP
    RP --> APP_JWKS_EP
    RP --> WEBFINGER_EP
```

Sources: [swagger/swagger.json:17-156](), [swagger/swagger.yml:13-103]()

## SCIM Protocol

Casdoor supports the System for Cross-domain Identity Management (SCIM) 2.0 for automated user and group provisioning.

- **Routing**: SCIM requests are handled by `controllers.RootController.HandleScim()` [controllers/scim.go:23-31](), which trims the `/scim` prefix and delegates to the `scim.Server` instance.
- **Resource Handlers**: `scim.Server` is configured with `UserResourceHandler` and `GroupResourceHandler` [scim/server.go:181-193]() to manage `User` and `Group` resources respectively.
    - `GroupResourceHandler` implements `Create`, `Get`, `Delete`, `GetAll`, `Patch`, and `Replace` operations for groups [scim/group_handler.go:32-123]().
    - `UserResourceHandler` (not fully shown in provided files, but implied by `scim/server.go` and `scim/user_handler.go`) handles user operations.
- **Server Configuration**: The `scim.Server` is initialized by `scim.GetScimServer()` [scim/server.go:111-201](), defining the SCIM schemas for User and Group resources, including extensions like `urn:ietf:params:scim:schemas:extension:enterprise:2.0:User` [scim/server.go:67-68]().
- **User and Group Mapping**: The handlers convert between SCIM `ResourceAttributes` and Casdoor's internal `object.User` and `object.Group` structures. For example, `addScimGroup` converts SCIM attributes to an `object.Group` [scim/group_handler.go:140-141]().

```mermaid
graph TD
    CLIENT["SCIM Client"]
    CONTROLLER["controllers.RootController.HandleScim()"]
    SCIM_SERVER["scim.Server"]
    USER_HANDLER["scim.UserResourceHandler"]
    GROUP_HANDLER["scim.GroupResourceHandler"]
    CASDOOR_USER["object.User"]
    CASDOOR_GROUP["object.Group"]

    CLIENT -- HTTP Request --> CONTROLLER
    CONTROLLER -- Delegates --> SCIM_SERVER
    SCIM_SERVER -- Handles User Resources --> USER_HANDLER
    SCIM_SERVER -- Handles Group Resources --> GROUP_HANDLER
    USER_HANDLER -- CRUD Operations --> CASDOOR_USER
    GROUP_HANDLER -- CRUD Operations --> CASDOOR_GROUP
```

Sources: [scim/server.go:111-201](), [scim/group_handler.go:32-123](), [scim/group_handler.go:140-141](), [controllers/scim.go:23-31]()

### Dynamic Client Registration (DCR)

Casdoor implements RFC 7591 for dynamic OAuth 2.0 client registration, allowing for programmatically created applications.

- **Function**: `RegisterDynamicClient` creates a new `Application` object based on a `DynamicClientRegistrationRequest` [object/oauth_dcr.go:69-128]().
- **Validation**: Checks organization-level `DcrPolicy` to determine if registration is permitted [object/oauth_dcr.go:83-88]().
- **Inheritance**: DCR applications can inherit providers and branding from the organization's default application [object/oauth_dcr.go:131-142]().

Sources: [object/oauth_dcr.go:25-60](), [object/oauth_dcr.go:69-171]()

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [authz/authz.go](authz/authz.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [object/application_item.go](object/application_item.go)
- [object/provider.go](object/provider.go)
- [object/provider_item.go](object/provider_item.go)
- [routers/router.go](routers/router.go)

</details>



The Provider System is Casdoor's extensible integration framework that enables external service connectivity across multiple categories including identity providers, communication services, storage systems, and log collection. This system abstracts provider-specific implementations behind unified interfaces, allowing organizations to configure and switch between different service providers without code changes.

For information about specific identity provider authentication flows, see [User Authentication System](#2). For organization-level provider configuration, see [Organization Management](#5).

## Architecture Overview

The Provider System follows a layered architecture with frontend configuration, backend management, and specialized provider implementations:

```mermaid
graph TB
    subgraph "Frontend Layer"
        PEP["ProviderEditPage.js<br/>Configuration UI"]
        PS["auth/Provider.js<br/>Auth Metadata & PKCE"]
        S["Setting.js<br/>Provider Helpers"]
    end
    
    subgraph "Backend Core"
        PGO["object/provider.go<br/>Provider CRUD & Management"]
        PINFO["Provider struct<br/>Configuration Data"]
    end
    
    subgraph "Provider Implementations"
        IDP["idp/provider.go<br/>Identity Provider Factory"]
        OAUTH["OAuth Providers<br/>Google, GitHub, etc."]
        SMS["SMS Providers<br/>Twilio, Aliyun, etc."]
        EMAIL["Email Providers<br/>SMTP, SendGrid, etc."]
        STORAGE["Storage Providers<br/>S3, MinIO, etc."]
        LOGS["Log Providers<br/>SystemLog, SELinux, etc."]
    end
    
    PEP --> PGO
    PS --> PGO
    S --> PEP
    PGO --> PINFO
    PGO --> IDP
    IDP --> OAUTH
    IDP --> SMS
    IDP --> EMAIL
    IDP --> STORAGE
    PGO --> LOGS
```

Sources: [routers/router.go:126](), [object/provider.go:35-89]()

## Provider Categories and Types

The system supports various distinct provider categories, each serving specific integration purposes. The UI dynamically renders fields based on the selected category and type.

| Category | Purpose | Example Types |
|----------|---------|---------------|
| OAuth | External identity authentication | Google, GitHub, Facebook, WeChat |
| SMS | Mobile verification and notifications | Twilio, Aliyun SMS, Amazon SNS |
| Email | Email delivery and verification | SMTP, SendGrid, Azure ACS |
| Storage | File and object storage | AWS S3, Aliyun OSS, MinIO |
| SAML | Enterprise identity federation | Keycloak, Aliyun IDaaS |
| Payment | Payment processing | PayPal, Stripe, Alipay |
| Captcha | Bot protection | reCAPTCHA, hCaptcha, Cloudflare Turnstile |
| Web3 | Blockchain wallet integration | MetaMask, Web3Onboard |
| Notification | Real-time messaging | Telegram, Slack, Discord |
| Log | Audit and system log collection | System Log, SELinux Log |

```mermaid
graph LR
    subgraph "Provider Categories"
        OAUTH["OAuth<br/>Identity Auth"]
        SMS["SMS<br/>Mobile Comms"]
        EMAIL["Email<br/>Messaging"]
        STORAGE["Storage<br/>Files"]
        SAML["SAML<br/>Enterprise SSO"]
        PAYMENT["Payment<br/>Transactions"]
        CAPTCHA["Captcha<br/>Security"]
        WEB3["Web3<br/>Blockchain"]
        NOTIFY["Notification<br/>Alerts"]
        LOG["Log<br/>Audit Logs"]
    end
    
    subgraph "Core Provider Management [object/provider.go]"
        PROVIDER_STRUCT["Provider struct"]
        GET_PROVIDERS["GetProviders()"]
        ADD_PROVIDER["AddProvider()"]
    end
    
    OAUTH --> PROVIDER_STRUCT
    SMS --> PROVIDER_STRUCT
    EMAIL --> PROVIDER_STRUCT
    STORAGE --> PROVIDER_STRUCT
    SAML --> PROVIDER_STRUCT
    PAYMENT --> PROVIDER_STRUCT
    CAPTCHA --> PROVIDER_STRUCT
    WEB3 --> PROVIDER_STRUCT
    NOTIFY --> PROVIDER_STRUCT
    LOG --> PROVIDER_STRUCT
    
    PROVIDER_STRUCT --> GET_PROVIDERS
    PROVIDER_STRUCT --> ADD_PROVIDER
```

Sources: [object/provider.go:35-89](), [object/provider.go:134-142](), [object/provider.go:186-200]()

## Provider Data Model

The `Provider` struct defines the core data model for all providers. It includes common fields like `Owner`, `Name`, `Type`, and `Category`, as well as category-specific fields such as `ClientId`, `ClientSecret` for authentication, `Endpoint` for service URLs, and `Metadata` for SAML configurations.

```mermaid
graph TB
    subgraph "Provider Struct [object/provider.go]"
        CORE["Core Identity<br/>Owner, Name, Type, Category"]
        AUTH["Authentication<br/>ClientId, ClientSecret, ClientId2, ClientSecret2"]
        CONFIG["Configuration<br/>Host, Port, Endpoint, Domain"]
        FEATURES["Features<br/>SslMode, Scopes, UserMapping"]
        SAML_FIELDS["SAML Specific<br/>Metadata, IdP, IssuerUrl"]
        SMS_FIELDS["SMS Specific<br/>RegionId, SignName, TemplateCode"]
        STORAGE_FIELDS["Storage Specific<br/>Bucket, PathPrefix"]
    end
    
    subgraph "Provider Operations"
        CREATE["AddProvider()"]
        READ["GetProvider()"]
        MASK["GetMaskedProvider()"]
    end
    
    CORE --> CREATE
    AUTH --> CREATE
    CONFIG --> CREATE
    FEATURES --> CREATE
    
    CREATE --> READ
    READ --> MASK
```

Sources: [object/provider.go:35-89](), [object/provider.go:186-200](), [object/provider.go:91-111]()

## Identity Provider Factory System

The identity system uses a factory pattern in `idp/provider.go` to instantiate different OAuth and authentication providers. It supports direct implementations for major providers and uses the `goth` library for a wide range of secondary providers. The `go.mod` file lists `github.com/markbates/goth` [go.mod:59]() as a dependency, indicating its use for integrating various OAuth providers.

```mermaid
graph TD
    subgraph "Factory: GetIdProvider() [idp/provider.go]"
        INPUT["ProviderInfo input"]
        SWITCH["Type Switch"]
    end
    
    subgraph "Direct Implementations"
        GITHUB["GitHub<br/>NewGithubIdProvider()"]
        GOOGLE["Google<br/>NewGoogleIdProvider()"]
        WECHAT["WeChat<br/>NewWeChatIdProvider()"]
        CUSTOM["Custom<br/>NewCustomIdProvider()"]
        METAMASK["MetaMask<br/>NewMetaMaskIdProvider()"]
    end
    
    subgraph "Goth-based Providers [idp/provider.go]"
        GOTH_CHECK["isGothSupport()"]
        GOTH_PROVIDER["NewGothIdProvider()"]
        APPLE["Apple"]
        AZUREAD["AzureAD"] 
        SLACK["Slack"]
        OTHERS["50+ more"]
    end
    
    INPUT --> SWITCH
    SWITCH --> GITHUB
    SWITCH --> GOOGLE
    SWITCH --> WECHAT
    SWITCH --> CUSTOM
    SWITCH --> METAMASK
    SWITCH --> GOTH_CHECK
    GOTH_CHECK --> GOTH_PROVIDER
    GOTH_PROVIDER --> APPLE
    GOTH_PROVIDER --> AZUREAD
    GOTH_PROVIDER --> SLACK
    GOTH_PROVIDER --> OTHERS
```

Sources: [go.mod:59]()

## Detailed Provider Subsystems

Casdoor's provider architecture is divided into functional areas covered in detail by child pages:

### Identity Providers
Focuses on external authentication protocols including OAuth 2.0, SAML 2.0, LDAP, and Web3 wallet integrations. It handles profile mapping via `UserMapping` configuration and PKCE support for secure mobile/SPA flows. The `object.Provider` struct includes fields like `EnablePkce` [object/provider.go:86]() and `UserMapping` [object/provider.go:56]() to support these features.
For details, see [Identity Providers](#4.1).

### Communication Providers
Handles message delivery via Email and SMS. This includes standard SMTP, specialized APIs like SendGrid or Twilio, and notification channels like Telegram or Discord for system alerts. The `go.mod` file lists `github.com/casdoor/gomail/v2` [go.mod:30]() for email and `github.com/casdoor/go-sms-sender` [go.mod:29]() for SMS, along with `github.com/sendgrid/sendgrid-go` [go.mod:74]() and `github.com/resend/resend-go/v3` [go.mod:70]() for specific services.
For details, see [Communication Providers](#4.2).

### Storage Providers
Manages binary objects such as user avatars and application resources. Supports local filesystem storage and cloud backends like AWS S3, Aliyun OSS, and MinIO. The `go.mod` file shows dependencies like `github.com/aliyun/aliyun-oss-go-sdk` [go.mod:20]() and `github.com/aws/aws-sdk-go` [go.mod:22]() for cloud storage integration.
For details, see [Storage Providers](#4.3).

### Log Providers
Covers the collection and management of system logs. This includes internal Casdoor logs, SELinux logs, and integration with OpenClaw agents for distributed log aggregation. The `authz.InitApi` function [authz/authz.go:95-97]() defines API routes for `/api/v1/traces`, `/api/v1/metrics`, and `/api/v1/logs`, indicating endpoints for log and telemetry collection.
For details, see [Log Providers](#4.4).

## Provider Security and Masking

The system implements credential masking to protect sensitive information. The `GetMaskedProvider` function [object/provider.go:91-111]() ensures that secrets like `ClientSecret` are replaced with `***` when sent to unauthorized contexts or the UI.

```mermaid
graph LR
    subgraph "Credential Protection [object/provider.go]"
        MASK_CHECK["isMaskEnabled flag"]
        SECRET_MASK["ClientSecret = '***'"]
        EMAIL_EXCEPTION["Category != 'Email' exception"]
    end
    
    subgraph "Masking Functions"
        GET_MASKED["GetMaskedProvider()"]
        GET_MASKED_ARRAY["GetMaskedProviders()"]
    end
    
    GET_MASKED --> MASK_CHECK
    MASK_CHECK --> SECRET_MASK
    SECRET_MASK --> EMAIL_EXCEPTION
    GET_MASKED_ARRAY --> GET_MASKED
```

Sources: [object/provider.go:91-122]()

## Provider Integration Points

The Provider System is integrated into the `Application` entity. Applications define which providers are available to their users through the `Providers` field, which contains `ProviderItem` objects defining usage rules (e.g., `canSignIn`, `canSignUp`). The `object.ProviderItem` struct [object/provider_item.go:17-30]() defines these properties.

```mermaid
graph TB
    subgraph "Application Integration [object/application_item.go]"
        APP_STRUCT["Application struct"]
        APP_PROVIDERS["Providers []*ProviderItem"]
    end
    
    subgraph "ProviderItem Details [object/provider_item.go]"
        PI_STRUCT["ProviderItem struct"]
        CAN_SIGN_UP["CanSignUp bool"]
        CAN_SIGN_IN["CanSignIn bool"]
        BINDING_RULE["BindingRule *[]string"]
    end
    
    APP_STRUCT --> APP_PROVIDERS
    APP_PROVIDERS --> PI_STRUCT
    PI_STRUCT --> CAN_SIGN_UP
    PI_STRUCT --> CAN_SIGN_IN
    PI_STRUCT --> BINDING_RULE
```

Sources: [object/provider_item.go:17-30](), [object/application_item.go:38-41]()

---

# Page: Identity Providers

# Identity Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idp/adfs.go](idp/adfs.go)
- [idp/alipay.go](idp/alipay.go)
- [idp/baidu.go](idp/baidu.go)
- [idp/bilibili.go](idp/bilibili.go)
- [idp/casdoor.go](idp/casdoor.go)
- [idp/custom.go](idp/custom.go)
- [idp/dingtalk.go](idp/dingtalk.go)
- [idp/facebook.go](idp/facebook.go)
- [idp/gitee.go](idp/gitee.go)
- [idp/github.go](idp/github.go)
- [idp/gitlab.go](idp/gitlab.go)
- [idp/google.go](idp/google.go)
- [idp/goth.go](idp/goth.go)
- [idp/infoflow_internal.go](idp/infoflow_internal.go)
- [idp/infoflow_third_party.go](idp/infoflow_third_party.go)
- [idp/lark.go](idp/lark.go)
- [idp/linkedin.go](idp/linkedin.go)
- [idp/oidc.go](idp/oidc.go)
- [idp/provider.go](idp/provider.go)
- [idp/qq.go](idp/qq.go)
- [idp/telegram.go](idp/telegram.go)
- [idp/twitter.go](idp/twitter.go)
- [idp/wechat.go](idp/wechat.go)
- [idp/wecom_internal.go](idp/wecom_internal.go)
- [idp/wecom_third_party.go](idp/wecom_third_party.go)
- [idp/weibo.go](idp/weibo.go)
- [object/third_party_link.go](object/third_party_link.go)
- [web/public/AuthCallbackHandler.js](web/public/AuthCallbackHandler.js)
- [web/public/ProviderHintRedirect.js](web/public/ProviderHintRedirect.js)
- [web/src/auth/Provider.ts](web/src/auth/Provider.ts)
- [web/src/backend/ProviderBackend.ts](web/src/backend/ProviderBackend.ts)
- [web/src/lib/setting.tsx](web/src/lib/setting.tsx)
- [web/src/pages/ProviderEditPage.tsx](web/src/pages/ProviderEditPage.tsx)
- [web/src/pages/auth/LoginPage.tsx](web/src/pages/auth/LoginPage.tsx)

</details>





Identity Providers (IdPs) in Casdoor enable external authentication through OAuth, SAML, LDAP, and Web3 protocols. This page details the configuration and implementation of these provider types for integrating external authentication services.

## Overview

Identity providers allow Casdoor to delegate authentication to external services using standardized protocols. Casdoor acts as a Service Provider (SP) or OAuth client, interfacing with these external systems to verify user identity and retrieve user attributes.

**Casdoor Identity Provider Architecture**
```mermaid
flowchart TD
    subgraph "Casdoor_Authentication_System"
        User["User"]
        AuthController["auth controllers"]
        ProviderInterface["idp.IdProvider interface"]
        
        subgraph "External_Identity_Sources"
            OAuth["OAuth/OIDC Providers"]
            SAML["SAML Identity Providers"]
            Web3["Web3 Wallets (MetaMask)"]
            LDAP["LDAP Directories"]
        end
        
        subgraph "Provider_Implementations"
            GoogleIdP["idp.GoogleIdProvider"]
            GithubIdP["idp.GithubIdProvider"]
            GothIdP["idp.GothIdProvider"]
            Web3IdP["idp.MetaMaskIdProvider"]
        end
        
        User -->|"Login Request"| AuthController
        AuthController -->|"Delegates to"| ProviderInterface
        ProviderInterface --> GoogleIdP
        ProviderInterface --> GithubIdP
        ProviderInterface --> GothIdP
        ProviderInterface --> Web3IdP
        
        GoogleIdP -->|"OAuth Flow"| OAuth
        GithubIdP -->|"OAuth Flow"| OAuth
        GothIdP -->|"Goth Library"| OAuth
        Web3IdP -->|"Signature"| Web3
        
        OAuth -->|"Returns UserInfo"| ProviderInterface
        Web3 -->|"Returns Address"| ProviderInterface
        
        ProviderInterface -->|"Creates User Session"| AuthController
        AuthController -->|"Authentication Success"| User
    end
```
Sources: [idp/provider.go:59-63](), [object/third_party_link.go:35-89](), [idp/provider.go:65-149]()

## Identity Provider Categories

Casdoor supports several identity provider categories for external authentication:

| Category | Protocol | Key Code Entities | Examples |
|----------|----------|-------------------|----------|
| OAuth | OAuth 2.0 / OIDC | `idp.IdProvider`, `idp.NewGithubIdProvider` | Google, GitHub, Casdoor |
| SAML | SAML 2.0 | `renderSamlProviderFields`, `SamlProvider` | Keycloak, ADFS |
| Web3 | Crypto Signature | `idp.NewMetaMaskIdProvider`, `Web3Onboard` | MetaMask, Web3Onboard |
| LDAP | LDAP/AD | `idp.LdapIdProvider` | Active Directory, OpenLDAP |
| IDV | Identity Verification | `idv.IdvProvider` | Jumio, Alibaba Cloud |

Sources: [idp/provider.go:65-149](), [web/src/pages/ProviderEditPage.tsx:29-38](), [object/third_party_link.go:41-43]()

## OAuth Provider Configuration

OAuth providers use the standard OAuth 2.0 flow. Casdoor supports 50+ providers natively or via the `goth` library.

### Native vs Goth Implementations
Casdoor differentiates between natively implemented providers (where custom logic handles token exchange and user info mapping) and those supported via the `goth` library.

- **Native**: `GitHub`, `Google`, `QQ`, `WeChat`, `Facebook`, `DingTalk`, `Lark`, `GitLab`, `Baidu`, `Alipay`, `Casdoor`, `Twitter`, `Telegram`, `Weibo`, `Gitee`, `LinkedIn`, `ADFS`, `AzureADB2C`, `Infoflow`, `Okta`, `Douyin`, `Kwai`, `Bilibili`.
- **Goth**: `Apple`, `AzureAD`, `Slack`, `Steam`, `Line`, `Amazon`, `Auth0`, `Discord`, `Dropbox`, etc.

**OAuth Provider Factory Logic**
```mermaid
flowchart LR
    Start["idp.GetIdProvider()"] --> TypeCheck{"Check idpInfo.Type"}
    TypeCheck -- "GitHub" --> NativeGithub["idp.NewGithubIdProvider"]
    TypeCheck -- "Google" --> NativeGoogle["idp.NewGoogleIdProvider"]
    TypeCheck -- "QQ" --> NativeQq["idp.NewQqIdProvider"]
    TypeCheck -- "WeChat" --> NativeWeChat["idp.NewWeChatIdProvider"]
    TypeCheck -- "Facebook" --> NativeFacebook["idp.NewFacebookIdProvider"]
    TypeCheck -- "DingTalk" --> NativeDingTalk["idp.NewDingTalkIdProvider"]
    TypeCheck -- "Weibo" --> NativeWeibo["idp.NewWeiBoIdProvider"]
    TypeCheck -- "Gitee" --> NativeGitee["idp.NewGiteeIdProvider"]
    TypeCheck -- "LinkedIn" --> NativeLinkedIn["idp.NewLinkedInIdProvider"]
    TypeCheck -- "WeCom" --> NativeWeCom["idp.NewWeComInternalIdProvider / idp.NewWeComIdProvider"]
    TypeCheck -- "Lark" --> NativeLark["idp.NewLarkIdProvider"]
    TypeCheck -- "GitLab" --> NativeGitLab["idp.NewGitlabIdProvider"]
    TypeCheck -- "ADFS" --> NativeAdfs["idp.NewAdfsIdProvider"]
    TypeCheck -- "AzureADB2C" --> NativeAzureAdB2c["idp.NewAzureAdB2cProvider"]
    TypeCheck -- "Baidu" --> NativeBaidu["idp.NewBaiduIdProvider"]
    TypeCheck -- "Alipay" --> NativeAlipay["idp.NewAlipayIdProvider"]
    TypeCheck -- "Custom" --> NativeCustom["idp.NewCustomIdProvider"]
    TypeCheck -- "OIDC" --> NativeOidc["idp.NewOidcIdProvider"]
    TypeCheck -- "Infoflow" --> NativeInfoflow["idp.NewInfoflowInternalIdProvider / idp.NewInfoflowIdProvider"]
    TypeCheck -- "Casdoor" --> NativeCasdoor["idp.NewCasdoorIdProvider"]
    TypeCheck -- "Okta" --> NativeOkta["idp.NewOktaIdProvider"]
    TypeCheck -- "Douyin" --> NativeDouyin["idp.NewDouyinIdProvider"]
    TypeCheck -- "Kwai" --> NativeKwai["idp.NewKwaiIdProvider"]
    TypeCheck -- "Bilibili" --> NativeBilibili["idp.NewBilibiliIdProvider"]
    TypeCheck -- "MetaMask" --> NativeMetaMask["idp.NewMetaMaskIdProvider"]
    TypeCheck -- "Web3Onboard" --> NativeWeb3Onboard["idp.NewWeb3OnboardIdProvider"]
    TypeCheck -- "Twitter" --> NativeTwitter["idp.NewTwitterIdProvider"]
    TypeCheck -- "Telegram" --> NativeTelegram["idp.NewTelegramIdProvider"]
    TypeCheck -- "Default (Goth)" --> GothCheck{"isGothSupport(idpInfo.Type)"}
    GothCheck -- "true" --> Goth["idp.NewGothIdProvider"]
    GothCheck -- "false" --> CustomFallback["idp.NewCustomIdProvider"]
```
Sources: [idp/provider.go:65-149](), [idp/provider.go:151-213]()

### OAuth Configuration Fields
The `ProviderInfo` struct in `idp/provider.go` defines fields for OAuth:
- `ClientId` & `ClientSecret`: Standard credentials [idp/provider.go:40-41]().
- `ClientId2` & `ClientSecret2`: Additional credentials for providers like Apple [idp/provider.go:42-43]().
- `HostUrl`: Base URL for custom endpoints or specific provider instances (e.g., ADFS, Okta) [idp/provider.go:45]().
- `RedirectUrl`: The URL where the IdP redirects the user after authentication [idp/provider.go:46]().
- `DisableSsl`: Flag to disable SSL verification for certain providers (e.g., WeCom internal) [idp/provider.go:47]().
- `CodeVerifier`: Used for PKCE flow [idp/provider.go:48]().
- `TokenURL`, `AuthURL`, `UserInfoURL`: Custom endpoints for flexible OAuth providers [idp/provider.go:50-52]().
- `UserMapping`: Maps external JSON fields to Casdoor User fields [idp/provider.go:53]().

Sources: [idp/provider.go:37-57]()

### PKCE Support
Casdoor supports Proof Key for Code Exchange (PKCE) for enhanced security. The frontend generates a `code_verifier` and `code_challenge` using SHA-256.
- `generateCodeVerifier()`: Creates a random 32-byte array and encodes it [web/src/auth/Provider.ts:22-26]().
- `generateCodeChallenge(verifier)`: Computes SHA-256 hash and Base64Url encodes it [web/src/auth/Provider.ts:36-44]().
- `storeCodeVerifier(state, verifier)`: Persists the verifier in `localStorage` for the callback phase [web/src/auth/Provider.ts:46-48]().
- The `idp.CustomIdProvider.GetToken` method uses `oauth2.VerifierOption(idp.CodeVerifier)` when exchanging the code for a token if `CodeVerifier` is present [idp/custom.go:70-72]().

Sources: [web/src/auth/Provider.ts:22-56](), [idp/custom.go:70-72]()

## Web3 Provider Configuration

Web3 providers allow users to sign in using their blockchain wallets by verifying cryptographic signatures.

**Web3 Provider Mapping**
Casdoor maps Web3 providers to specific implementations:
- `MetaMask`: Uses `idp.NewMetaMaskIdProvider()` [idp/provider.go:132]().
- `Web3Onboard`: Uses `idp.NewWeb3OnboardIdProvider()` [idp/provider.go:134]().

Sources: [idp/provider.go:132-134](), [web/src/pages/ProviderEditPage.tsx:33]()

## User Mapping Rules

The `UserMapping` feature allows administrators to normalize external identity data into the Casdoor `UserInfo` model. This is particularly important for `Custom` and `OIDC` providers where claim names might vary.

**Default Mapping Structure**
The `CustomIdProvider` uses `oidcClaimFallbacks` to map common OIDC/OAuth fields to internal Casdoor `UserInfo` attributes if `UserMapping` is not explicitly defined:
- `id`: `sub`
- `username`: `preferred_username`, `name`, `sub`
- `displayName`: `name`, `preferred_username`
- `email`: `email`
- `phone`: `phone_number`
- `avatarUrl`: `picture`

The `idp.CustomIdProvider.GetUserInfo` method applies these mappings, prioritizing explicit `UserMapping` values over fallbacks [idp/custom.go:250-279]().

Sources: [idp/custom.go:121-128](), [idp/custom.go:250-279]()

## Data Flow: OAuth Callback

When an external provider redirects back to Casdoor, the system performs token exchange and user attribute retrieval.

**Sequence Diagram: DingTalk Callback Example**
```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Backend as "idp.DingTalkIdProvider"
    participant DingTalk as "DingTalk API"
    
    User->>Browser: "Click DingTalk Login"
    Browser->>DingTalk: "Authorize Request"
    DingTalk-->>Browser: "Redirect with ?code=xyz"
    Browser->>Backend: "POST /api/callback?code=xyz"
    Backend->>DingTalk: "GetToken(code) via oauth2.userAccessToken"
    DingTalk-->>Backend: "AccessToken (DingTalkAccessToken)"
    Backend->>DingTalk: "GetUserInfo(token) via contact/users/me"
    DingTalk-->>Backend: "DingTalkUserResponse (Nick, OpenId, UnionId)"
    Backend->>Backend: "Map to idp.UserInfo"
    Backend-->>User: "Login Successful"
```
Sources: [idp/dingtalk.go:81-109](), [idp/dingtalk.go:136-203](), [idp/provider.go:59-63]()

**Sequence Diagram: Custom OIDC/OAuth Callback Example**
```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Backend as "idp.CustomIdProvider"
    participant CustomIdP as "Custom OAuth/OIDC Provider"
    
    User->>Browser: "Click Custom Login"
    Browser->>CustomIdP: "Authorize Request (AuthURL)"
    CustomIdP-->>Browser: "Redirect with ?code=xyz"
    Browser->>Backend: "POST /api/callback?code=xyz"
    Backend->>CustomIdP: "GetToken(code) via TokenURL"
    CustomIdP-->>Backend: "OAuth2 Token (with optional id_token)"
    alt If UserInfoURL is configured
        Backend->>CustomIdP: "GetUserInfo(token) via UserInfoURL"
        CustomIdP-->>Backend: "User Claims (JSON)"
    else If id_token is present
        Backend->>Backend: "Parse and Validate id_token claims"
    end
    Backend->>Backend: "Apply UserMapping and oidcClaimFallbacks to idp.UserInfo"
    Backend-->>User: "Login Successful"
```
Sources: [idp/custom.go:67-74](), [idp/custom.go:130-148](), [idp/custom.go:226-241](), [idp/custom.go:250-279]()

## Identity Verification (IDV) Providers

Casdoor integrates with IDV providers like Jumio and Alibaba Cloud to verify user identities against official documents or biometric data.
- **Fields**: Configuration includes `RegionId`, `AppId`, and `SignName` [object/third_party_link.go:67-70]().
- **UI**: The frontend provides a specialized interface for IDV provider settings [web/src/pages/ProviderEditPage.tsx:36]().

Sources: [object/third_party_link.go:67-70](), [web/src/pages/ProviderEditPage.tsx:36]()

## Provider Masking

To prevent leaking sensitive credentials (like `ClientSecret`) to the frontend for non-admin users, Casdoor uses masking functions.
- `GetMaskedProvider`: Replaces secrets with `***` [object/third_party_link.go:91-111]().
- `GetMaskedProviders`: Iterates through a list of providers to apply masking [object/third_party_link.go:113-117]().

Sources: [object/third_party_link.go:91-117]()

---

# Page: Communication Providers

# Communication Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/coupon.go](controllers/coupon.go)
- [controllers/service.go](controllers/service.go)
- [email/azure_acs.go](email/azure_acs.go)
- [email/custom_http.go](email/custom_http.go)
- [email/provider.go](email/provider.go)
- [email/sendgrid.go](email/sendgrid.go)
- [email/smtp.go](email/smtp.go)
- [notification/bark.go](notification/bark.go)
- [notification/cucloud.go](notification/cucloud.go)
- [notification/custom_http.go](notification/custom_http.go)
- [notification/dingtalk.go](notification/dingtalk.go)
- [notification/discord.go](notification/discord.go)
- [notification/google_chat.go](notification/google_chat.go)
- [notification/lark.go](notification/lark.go)
- [notification/line.go](notification/line.go)
- [notification/matrix.go](notification/matrix.go)
- [notification/microsoft_teams.go](notification/microsoft_teams.go)
- [notification/provider.go](notification/provider.go)
- [notification/telegram.go](notification/telegram.go)
- [notification/wecom.go](notification/wecom.go)
- [object/coupon_apply.go](object/coupon_apply.go)
- [object/email.go](object/email.go)
- [object/mfa_push.go](object/mfa_push.go)
- [object/notification.go](object/notification.go)
- [object/ormer_session.go](object/ormer_session.go)
- [object/site.go](object/site.go)
- [object/sms.go](object/sms.go)
- [object/sms_custom_http.go](object/sms_custom_http.go)
- [object/verification.go](object/verification.go)
- [util/random.go](util/random.go)

</details>



Communication Providers in Casdoor enable message delivery to users through multiple channels including email, SMS, and various notification platforms. These providers are essential for user verification workflows, multi-factor authentication (MFA), and general messaging capabilities within the identity management system.

For information about identity providers (OAuth, SAML, LDAP), see [Identity Providers](#4.1). For storage providers, see [Storage Providers](#4.3).

## Provider Categories

Casdoor supports three main categories of communication providers, each serving distinct messaging purposes within the platform.

### Email Providers

Email providers handle email delivery for verification codes, password resets, and general notifications. The system supports multiple email service providers through a unified `EmailProvider` interface defined in `email/provider.go` [email/provider.go:17-19]().

**Supported Email Provider Types:**
- **SMTP**: Standard Mail Transfer Protocol support via `gomail.v2` [email/smtp.go:24-26](). It supports SSL modes ("Auto", "Enable", "Disable") [email/smtp.go:52-65]() and SOCKS5 proxying [email/smtp.go:43-49]().
- **Azure ACS**: Integration with Azure Communication Services [email/provider.go:23-24](). It uses HMAC-SHA256 request signing for security [email/azure_acs.go:172-209]().
- **SendGrid**: High-volume email delivery via SendGrid API [email/sendgrid.go:26-30](). It handles custom endpoints and hosts for enterprise configurations [email/sendgrid.go:89-98]().
- **Resend**: Modern email API integration [email/provider.go:29-30]().
- **Custom HTTP Email**: Webhook-based email delivery allowing integration with proprietary systems [email/provider.go:25-26](). It supports custom HTTP headers and body mapping to translate Casdoor fields to external API requirements.

Sources: [email/provider.go:21-34](), [object/email.go:34-49](), [email/smtp.go:28-51](), [email/sendgrid.go:44-87](), [email/azure_acs.go:121-170]()

### SMS Providers

SMS providers enable text message delivery for phone-based verification and MFA. The system integrates with major SMS gateway services via the `go-sms-sender` library and internal custom implementations.

**Supported SMS Provider Types:**
- **Aliyun / Tencent Cloud**: Major Chinese cloud providers. Tencent Cloud uses positional parameters (`params["0"]`) for content [object/sms.go:71-72]().
- **Twilio**: Global SMS gateway; Casdoor handles specific template formatting for Twilio bodies by replacing `%s` in the `TemplateCode` [object/sms.go:55-63]().
- **Azure ACS / Huawei Cloud**: Enterprise cloud SMS services [object/sms.go:29-30]().
- **Alibaba Cloud PNVS SMS**: Specialized verification service that includes timeout parameters [object/sms.go:75-82]().
- **Custom HTTP SMS**: Flexible HTTP-based integration supporting `GET`, `POST`, `PUT`, and `DELETE` methods with custom body mapping [object/sms_custom_http.go:90-130](). It supports URL placeholders like `{mobile}` and `{code}` [object/sms_custom_http.go:78-86]().

Sources: [object/sms.go:25-47](), [object/sms.go:49-82](), [object/sms_custom_http.go:59-151]()

### Notification Providers

Notification providers integrate with messaging platforms for real-time alerts and SSO logout notifications. They are initialized via the `GetNotificationProvider` factory [notification/provider.go:19-63]().

**Supported Notification Channels:**
- **Enterprise**: WeCom [notification/provider.go:58-59](), DingTalk [notification/provider.go:25-26](), Lark [notification/provider.go:27-28](), Microsoft Teams [notification/provider.go:29-30]().
- **Chat Platforms**: Telegram [notification/provider.go:20-21](), Slack [notification/provider.go:37-38](), Discord [notification/provider.go:41-42](), Reddit [notification/provider.go:50-51](), Twitter [notification/provider.go:48-49]().
- **Push Services**: Bark [notification/provider.go:31-32](), Pushover [notification/provider.go:33-34](), Pushbullet [notification/provider.go:35-36](), Webpush [notification/provider.go:39-40]().
- **Cloud/Other**: CUCloud [notification/provider.go:56-57](), Google Chat [notification/provider.go:43-44](), Line [notification/provider.go:45-46](), Matrix [notification/provider.go:47-48](), Viber [notification/provider.go:54-55](), Rocket Chat [notification/provider.go:52-53]().

Sources: [object/notification.go:29-37](), [notification/provider.go:19-63]()

## Communication Provider Architecture

The architecture bridges high-level `Provider` configurations with specialized implementation clients.

### Entity Mapping Diagram
This diagram maps system components to their corresponding code entities and files.

```mermaid
graph TD
    subgraph "Controller Layer"
        AC_SE["controllers/service.go<br/>ApiController.SendEmail()"]
        AC_SS["controllers/service.go<br/>ApiController.SendSms()"]
        AC_SN["controllers/service.go<br/>ApiController.SendNotification()"]
    end

    subgraph "Object/Logic Layer"
        O_SE["object/email.go<br/>SendEmail()"]
        O_SS["object/sms.go<br/>SendSms()"]
        O_SN["object/notification.go<br/>SendNotification()"]
        O_V["object/verification.go<br/>AddToVerificationRecord()"]
    end
    
    subgraph "Provider Implementation"
        GEP["email/provider.go<br/>GetEmailProvider()"]
        GSC["object/sms.go<br/>getSmsClient()"]
        GNP["notification/provider.go<br/>GetNotificationProvider()"]
    end

    AC_SE --> O_SE
    AC_SS --> O_SS
    AC_SN --> O_SN
    O_SE --> GEP
    O_SS --> GSC
    O_SN --> GNP
    O_SE --> O_V
    O_SS --> O_V
```

Sources: [controllers/service.go:57-164](), [controllers/service.go:175-204](), [object/email.go:34-49](), [object/sms.go:49-82](), [object/notification.go:39-47](), [object/verification.go:187-210]()

## Verification System

Casdoor manages verification codes (OTP) through a specialized record system that tracks delivery and usage.

### Verification Flow

1.  **Rate Limiting**: Before sending, the system checks `IsAllowSend` to enforce `CodeResendTimeout` (default 60s) [object/verification.go:83-108]().
2.  **Code Generation**: A 6-digit random code is generated using `getRandomCode` [object/verification.go:114]() (defined in `util/random.go`).
3.  **Delivery**:
    *   **Email**: `SendVerificationCodeToEmail` replaces `%s` in the provider content with the code and handles `<reset-link>` for password recovery [object/verification.go:110-161]().
    *   **SMS**: `SendVerificationCodeToPhone` triggers the SMS provider [object/verification.go:163-185]().
4.  **Persistence**: `AddToVerificationRecord` saves the code, receiver, and timestamp to the database [object/verification.go:187-210]().

### Verification Sequence Diagram

```mermaid
sequenceDiagram
    participant UI as "Frontend UI"
    participant API as "controllers/service.go<br/>ApiController"
    participant OBJ_VERIF as "object/verification.go<br/>Verification Logic"
    participant OBJ_EMAIL as "object/email.go<br/>Email Logic"
    participant OBJ_SMS as "object/sms.go<br/>SMS Logic"
    participant EMAIL_PROV as "email/provider.go<br/>EmailProvider Interface"
    participant SMS_PROV as "object/sms.go<br/>SmsClient Interface"
    participant DB as "Database<br/>VerificationRecord"

    UI->>API: "Request Verification Code (Email/SMS)"
    API->>OBJ_VERIF: "IsAllowSend(user, remoteAddr, type, app)"
    OBJ_VERIF-->>API: "Allow/Deny"

    alt "If Allowed and Email"
        API->>OBJ_VERIF: "SendVerificationCodeToEmail(org, user, provider, ...)"
        OBJ_VERIF->>OBJ_EMAIL: "SendEmail(provider, title, content, dest, sender)"
        OBJ_EMAIL->>EMAIL_PROV: "GetEmailProvider(...).Send(...)"
        EMAIL_PROV-->>OBJ_EMAIL: "Email Sent/Error"
        OBJ_EMAIL-->>OBJ_VERIF: "Result"
    else "If Allowed and SMS"
        API->>OBJ_VERIF: "SendVerificationCodeToPhone(org, user, provider, ...)"
        OBJ_VERIF->>OBJ_SMS: "SendSms(provider, code, dest)"
        OBJ_SMS->>SMS_PROV: "getSmsClient(provider).SendMessage(...)"
        SMS_PROV-->>OBJ_SMS: "SMS Sent/Error"
        OBJ_SMS-->>OBJ_VERIF: "Result"
    end

    OBJ_VERIF->>DB: "AddToVerificationRecord(user, provider, org, ...)"
    DB-->>OBJ_VERIF: "Record Added"
    OBJ_VERIF-->>API: "Success/Error"
    API-->>UI: "Response (OK/Error)"
```

Sources: [object/verification.go:83-108](), [object/verification.go:114](), [object/verification.go:110-161](), [object/verification.go:163-185](), [object/verification.go:187-210]()

## Implementation Details

### Custom HTTP Provider Logic
The `HttpSmsClient` implements flexible mapping for external APIs:
- **Body Mapping**: Maps Casdoor internal fields (`phoneNumber`, `content`) to external parameter names [object/sms_custom_http.go:66-75]().
- **URL Placeholders**: Replaces `{mobile}` and `{code}` directly in the endpoint string [object/sms_custom_http.go:78-86]().
- **Method Support**: Handles `POST`, `PUT`, `DELETE` with JSON or Form encoding, and `GET` with query parameters [object/sms_custom_http.go:90-130]().

### SSO Logout Notifications
Casdoor implements a secure logout notification system to inform applications when a user session ends:
- **Signature Generation**: `generateLogoutSignature` uses HMAC-SHA256 on a payload of `owner`, `name`, `nonce`, `timestamp`, `sessionIds`, and `accessTokenHashes` [object/notification.go:91-99]().
- **Delivery**: `SendSsoLogoutNotifications` iterates through all notification providers associated with the user's signup application and sends the signed JSON payload [object/notification.go:170-184]().
- **Verification**: Applications can use `VerifySsoLogoutSignature` to validate incoming requests using their `clientSecret` [object/notification.go:190-196]().

Sources: [object/notification.go:51-71](), [object/notification.go:91-99](), [object/notification.go:170-184](), [object/notification.go:190-196](), [object/sms_custom_http.go:59-151]()

## API Summary

| Endpoint | Controller Function | Purpose |
| :--- | :--- | :--- |
| `POST /api/send-email` | `SendEmail` | Triggers email delivery. Supports a special `TestSmtpServer` receiver for connectivity tests [controllers/service.go:103-111](). |
| `POST /api/send-sms` | `SendSms` | Triggers SMS delivery. Validates receivers based on provider type [controllers/service.go:175-204](). |
| `POST /api/send-notification` | `SendNotification` | Triggers notification delivery to platforms like Telegram or WeCom [controllers/service.go:207-211](). |

Sources: [controllers/service.go:57-164](), [controllers/service.go:175-204](), [controllers/service.go:207-211]()

---

# Page: Storage Providers

# Storage Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/link.go](controllers/link.go)
- [controllers/resource.go](controllers/resource.go)
- [controllers/util.go](controllers/util.go)
- [deployment/deploy.go](deployment/deploy.go)
- [deployment/deploy_test.go](deployment/deploy_test.go)
- [object/avatar.go](object/avatar.go)
- [object/resource.go](object/resource.go)
- [object/storage.go](object/storage.go)
- [storage/aliyun_oss.go](storage/aliyun_oss.go)
- [storage/aws_s3.go](storage/aws_s3.go)
- [storage/azure.go](storage/azure.go)
- [storage/casdoor.go](storage/casdoor.go)
- [storage/cucloud_oss.go](storage/cucloud_oss.go)
- [storage/google_cloud.go](storage/google_cloud.go)
- [storage/local_file_system.go](storage/local_file_system.go)
- [storage/minio_s3.go](storage/minio_s3.go)
- [storage/qiniu_cloud.go](storage/qiniu_cloud.go)
- [storage/storage.go](storage/storage.go)
- [storage/tencent_cloud_cos.go](storage/tencent_cloud_cos.go)

</details>



Storage Providers in Casdoor enable file storage and resource management through various cloud and local storage backends. They integrate with the resource management system to handle file uploads, downloads, and organization. For authentication provider configuration, see [Identity Providers](#4.1). For communication providers like email and SMS, see [Communication Providers](#4.2).

## Supported Storage Provider Types

Casdoor supports multiple storage backends through a unified provider interface. Each storage type offers different capabilities and configuration requirements.

Title: Storage Provider Architecture and Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        LocalFS["Local File System"]
        S3["AWS S3"]
        MinIO["MinIO"]
        AliyunOSS["Aliyun OSS"]
        TencentCOS["Tencent Cloud COS"]
        AzureBlob["Azure Blob"]
        GCS["Google Cloud Storage"]
        CasdoorStorage["Casdoor"]
        QiniuKodo["Qiniu Cloud Kodo"]
        CUCloudOSS["CUCloud OSS"]
        Synology["Synology"]
    end
    
    subgraph "Code Entity Space (object package)"
        Provider["object.Provider struct"]
        Resource["object.Resource struct"]
        StorageInt["oss.StorageInterface"]
    end
    
    subgraph "Implementation (storage package)"
        NewS3["storage.NewAwsS3StorageProvider"]
        NewMinIO["storage.NewMinIOS3StorageProvider"]
        NewLocal["storage.NewLocalFileSystemStorageProvider"]
        NewAliyun["storage.NewAliyunOssStorageProvider"]
        NewTencent["storage.NewTencentCloudCosStorageProvider"]
        NewAzure["storage.NewAzureBlobStorageProvider"]
        NewQiniu["storage.NewQiniuCloudKodoStorageProvider"]
        NewGoogle["storage.NewGoogleCloudStorageProvider"]
        NewCasdoor["storage.NewCasdoorStorageProvider"]
        NewCUCloud["storage.NewCUCloudOssStorageProvider"]
        NewSynology["storage.NewSynologyNasStorageProvider"]
    end
    
    LocalFS -.-> NewLocal
    S3 -.-> NewS3
    MinIO -.-> NewMinIO
    AliyunOSS -.-> NewAliyun
    TencentCOS -.-> NewTencent
    AzureBlob -.-> NewAzure
    GCS -.-> NewGoogle
    CasdoorStorage -.-> NewCasdoor
    QiniuKodo -.-> NewQiniu
    CUCloudOSS -.-> NewCUCloud
    Synology -.-> NewSynology
    
    NewLocal --> StorageInt
    NewS3 --> StorageInt
    NewMinIO --> StorageInt
    NewAliyun --> StorageInt
    NewTencent --> StorageInt
    NewAzure --> StorageInt
    NewGoogle --> StorageInt
    NewCasdoor --> StorageInt
    NewQiniu --> StorageInt
    NewCUCloud --> StorageInt
    NewSynology --> StorageInt
    
    Provider -- "manages" --> Resource
    Provider -- "initializes" --> StorageInt
```
Sources: [object/storage.go:35-40](), [storage/storage.go:20-46]()

**Provider Type Definitions**

Sources: [object/storage.go:35-40](), [storage/storage.go:20-46]()

| Provider Type | Description | Configuration Requirements |
|---------------|-------------|---------------------------|
| `Local File System` | Local server file storage | Domain URL for file access |
| `AWS S3` | Amazon Simple Storage Service | Access Key, Secret Key, Bucket, Region |
| `MinIO` | Self-hosted S3-compatible storage | Endpoint, Access Key, Secret Key, Bucket |
| `Aliyun OSS` | Alibaba Cloud Object Storage | Access Key, Secret Key, Bucket, Endpoint |
| `Tencent Cloud COS` | Tencent Cloud Object Storage | Secret ID, Secret Key, Bucket, Region |
| `Azure Blob` | Microsoft Azure Blob Storage | Account Name, Account Key, Container |
| `Qiniu Cloud Kodo` | Qiniu Cloud Storage | Access Key, Secret Key, Bucket |
| `Google Cloud Storage` | Google Cloud Storage | Service Account JSON, Bucket |
| `Casdoor` | Casdoor's own storage service | Internal routing configuration |
| `CUCloud OSS` | China Unicom Cloud Storage | Access Key, Secret Key, Bucket, Region |
| `Synology` | Synology NAS storage | Client ID, Client Secret, Endpoint |

Sources: [storage/storage.go:20-46](), [object/storage.go:35-40]()

## Storage Provider Configuration

Storage providers are configured through the `Provider` struct with category-specific fields for storage operations. The initialization of these providers is handled by `GetStorageProvider` in the `storage` package.

**Core Provider Structure**

Sources: [object/resource.go:25-41](), [storage/storage.go:19-49]()

| Field | Purpose | Storage Types |
|-------|---------|---------------|
| `Endpoint` | Storage service endpoint URL | AWS S3, MinIO, Aliyun OSS, Custom |
| `IntranetEndpoint` | Internal network endpoint for optimization | Tencent COS, Aliyun OSS |
| `Domain` | Custom domain for file access | All types for CDN/custom URLs |
| `Bucket` | Storage bucket/container name | S3-compatible, Azure Blob |
| `PathPrefix` | File path prefix for organization | All types |
| `ClientId` | Access key or account identifier | Most cloud providers |
| `ClientSecret` | Secret key or access token | Most cloud providers |

**Local File System Implementation**
The `LocalFileSystemProvider` uses a base directory (defaulting to `files/`) and maps relative paths to absolute paths on the server's disk. It implements the `oss.StorageInterface` providing methods like `Put`, `Get`, and `Delete`.
The `NewLocalFileSystemStorageProvider()` function initializes this provider, setting the `BaseDir` to the absolute path of the "files" folder [storage/local_file_system.go:33-41](). The `GetFullPath()` method ensures that file access is sandboxed within the `BaseDir` to prevent directory traversal [storage/local_file_system.go:44-51]().

Sources: [storage/local_file_system.go:28-41](), [storage/local_file_system.go:64-81]()

## Resource Management Integration

Storage providers integrate with the resource management system to handle file operations through a unified interface.

Title: Resource API Data Flow
```mermaid
sequenceDiagram
    participant Client as "Frontend"
    participant Controller as "controllers.ApiController"
    participant ObjectStorage as "object.storage"
    participant StorageImpl as "storage.GetStorageProvider"
    participant DB as "XORM Engine"
    
    Client->>Controller: POST /api/upload-resource (file data, metadata)
    Controller->>Controller: RequireSignedInUser()
    Controller->>Controller: GetProviderFromContext("Storage")
    Controller->>ObjectStorage: UploadFileSafe(provider, fullFilePath, fileBuffer, lang)
    ObjectStorage->>ObjectStorage: getStorageProvider(provider, lang)
    ObjectStorage->>StorageImpl: GetStorageProvider(provider.Type, ...)
    StorageImpl-->>ObjectStorage: oss.StorageInterface (e.g., LocalFileSystemProvider)
    ObjectStorage->>ObjectStorage: GetUploadFileUrl(provider, fullFilePath, hasTimestamp)
    ObjectStorage->>StorageImpl: storageProvider.Put(objectKeyRefined, fileBuffer)
    StorageImpl-->>ObjectStorage: object, error
    ObjectStorage-->>Controller: fileUrl, objectKey, error
    Controller->>DB: object.AddResource(resource)
    Controller-->>Client: ResponseOk(resource)

    Client->>Controller: GET /api/get-resources (owner, user, pagination)
    Controller->>Controller: IsOrgAdmin()
    Controller->>ObjectStorage: object.GetResources(owner, user) OR object.GetPaginationResources(...)
    ObjectStorage->>DB: Query resources
    DB-->>ObjectStorage: []*object.Resource
    ObjectStorage-->>Controller: []*object.Resource, error
    Controller-->>Client: ResponseOk(resources, totalCount)

    Client->>Controller: POST /api/delete-resource (resource object)
    Controller->>Controller: GetProviderFromContext("Storage")
    Controller->>ObjectStorage: DeleteFile(provider, resource.Name, lang)
    ObjectStorage->>ObjectStorage: getStorageProvider(provider, lang)
    ObjectStorage->>StorageImpl: storageProvider.Delete(objectKeyRefined)
    StorageImpl-->>ObjectStorage: error
    ObjectStorage-->>Controller: error
    Controller->>DB: object.DeleteResource(resource)
    Controller-->>Client: ResponseOk()
```

**Resource Structure**
The `Resource` struct tracks file metadata and links to storage providers in the database:

Sources: [object/resource.go:25-41]()

| Field | Purpose |
|-------|---------|
| `Owner` | Organization name (Primary Key) |
| `Name` | Resource identifier/path (Primary Key) |
| `Provider` | Storage provider name |
| `Url` | File access URL |
| `FileName` | Original filename |
| `FileType` | File category (image, video, etc.) |
| `FileFormat` | File extension |
| `FileSize` | File size in bytes |

**Provider Context Resolution**
The `GetProviderFromContext` function resolves which storage provider to use based on query parameters (`provider`, `field`, `value`) or by looking up the default storage provider associated with the user's application. This function is part of the `ApiController` and is used to dynamically select the correct storage provider for operations like `UploadResource` and `DeleteResource` [controllers/resource.go:66-70](), [controllers/resource.go:186-189]().

Sources: [controllers/util.go:205-235]()

## Avatar Handling

Casdoor uses a dedicated mechanism for managing user avatars. If a `defaultStorageProvider` is configured via `app.conf`, Casdoor can automatically download external avatars (e.g., from OAuth providers) and re-upload them to the configured storage provider.

**Key Functions:**
- `InitDefaultStorageProvider()`: Initializes the global default provider from configuration at startup. It retrieves the provider named by `defaultStorageProvider` from the `app.conf` file [object/avatar.go:28-37]().
- `getPermanentAvatarUrl()`: Generates a persistent URL for an avatar and optionally triggers the download/upload process. It constructs the `fullFilePath` as `/avatar/{organization}/{username}.png` [object/avatar.go:57-76]().
- `DownloadAndUpload()`: Downloads a file from an external URL using `proxy.GetHttpClient` and saves it via `UploadFileSafe` to the `defaultStorageProvider` [object/avatar.go:78-90]().

Sources: [object/avatar.go:26-108]()

## File Upload and Management Flow

The file upload process demonstrates the integration between storage providers and resource management.

**API Endpoints for Resource Management**

Sources: [controllers/resource.go:46-222]()

| Endpoint | Method | Controller Function | Purpose |
|----------|--------|---------------------|---------|
| `/api/upload-resource` | POST | `UploadResource` | Upload file to storage provider |
| `/api/get-resources` | GET | `GetResources` | List resources with pagination |
| `/api/get-resource` | GET | `GetResource` | Get single resource details |
| `/api/delete-resource` | POST | `DeleteResource` | Delete file from storage and remove DB record |
| `/api/update-resource` | POST | `UpdateResource` | Update resource metadata |

**File Path Sanitization**
The system includes security checks to prevent directory traversal attacks by ensuring `fullFilePath` or `objectKey` does not contain `..`. This is implemented in `UploadFileSafe` and `DeleteFile` functions within the `object/storage.go` file [object/storage.go:185-187](), [object/storage.go:209-211]().

Sources: [object/storage.go:185-187](), [object/storage.go:209-211]()

**URL Generation Logic**
The `GetUploadFileUrl` function constructs the public access URL based on the provider type. For example, `Local File System` providers prepend `/files` to the domain, while cloud providers like `Azure Blob` or `GCS` include the bucket name in the host path [object/storage.go:102-111](). Special handling for `Tencent Cloud COS` involves escaping the `objectKey` using `escapePathForCOS` [object/storage.go:123-125]().

Sources: [object/storage.go:93-128]()

## Frontend Integration

The `ResourceListPage` component in the React frontend provides the user interface for managing files. It interacts with the backend via `ResourceBackend.js`.

**Key Frontend Methods:**
- `handleUpload(info)`: Triggers the `uploadResource` API call with file data and path metadata. This function is typically found in the frontend's resource management page [web/src/ResourceListPage.js:58-75]().
- `deleteResource(i)`: Calls `deleteResource` and refreshes the table upon success. This method handles the deletion of a resource from both the storage provider and the Casdoor database [web/src/ResourceListPage.js:38-56]().
- `renderTable(resources)`: Displays file metadata including Provider, Organization, User, and Size. This method is responsible for rendering the list of resources in a tabular format [web/src/ResourceListPage.js:88-220]().

Sources: [web/src/ResourceListPage.js:15-224](), [web/src/backend/ResourceBackend.js:18-86]()

---

# Page: Log Providers

# Log Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/entry.go](controllers/entry.go)
- [controllers/entry_opentelemetry.go](controllers/entry_opentelemetry.go)
- [controllers/entry_util.go](controllers/entry_util.go)
- [log/agent_openclaw.go](log/agent_openclaw.go)
- [log/casdoor_permission.go](log/casdoor_permission.go)
- [log/provider.go](log/provider.go)
- [log/selinux_log_linux.go](log/selinux_log_linux.go)
- [log/system_log.go](log/system_log.go)
- [log/system_log_unix.go](log/system_log_unix.go)
- [log/system_log_windows.go](log/system_log_windows.go)
- [object/entry.go](object/entry.go)
- [object/log_provider.go](object/log_provider.go)
- [object/openclaw_session_graph.go](object/openclaw_session_graph.go)
- [object/openclaw_transcript_storage.go](object/openclaw_transcript_storage.go)
- [object/openclaw_transcript_sync.go](object/openclaw_transcript_sync.go)

</details>



The Log Provider system in Casdoor is a specialized infrastructure for collecting, storing, and viewing logs from diverse sources. Unlike the standard audit trail (Records), Log Providers focus on system-level events, security audits (SELinux), and distributed telemetry (OpenTelemetry/OpenClaw). The system supports both **pull-based** collection (active polling of OS logs) and **push-based** collection (receiving external events via OTLP or file-based synchronization).

## Log Architecture and Data Flow

Casdoor treats log records as first-class objects called `Entry`. These are stored in the database and associated with a specific provider.

### The Entry Object
The `Entry` struct represents a single log record. It captures metadata such as the source provider, application context, client IP, and the raw log message [object/entry.go:24-38]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `Owner` | string | The organization owning the log entry (usually "built-in") [object/entry.go:25](). |
| `Name` | string | A unique identifier for the entry [object/entry.go:26](). |
| `Provider` | string | The name of the `LogProvider` that generated this entry [object/entry.go:31](). |
| `Type` | string | The type of log (e.g., "System Log", "session") [object/entry.go:34](). |
| `Message` | string | The actual log content, stored as `mediumtext` [object/entry.go:37](). |

Sources: [object/entry.go:24-38]()

### Log Collection Mechanism
The system distinguishes between operational modes defined in the `LogProvider` interface [log/provider.go:47-57]():

1.  **Pull-based (Collectors):** These providers actively monitor external sources. For example, the `SystemLogProvider` runs a background goroutine that tails `journald` on Linux [log/system_log_unix.go:42-85]() or polls `wevtutil.exe` on Windows [log/system_log_windows.go:44-63]().
2.  **Push-based (Agents/API):** These providers wait for data. The `OpenClaw` agent provider receives OpenTelemetry (OTLP) protobuf data via HTTP endpoints [controllers/entry_opentelemetry.go:32-66]().
3.  **Sync-based (Transcript Sync):** For OpenClaw agents, Casdoor can also perform file-based synchronization of agent transcripts from a local or remote directory [object/openclaw_transcript_sync.go:105-125]().

Sources: [log/provider.go:47-57](), [log/system_log_unix.go:42-85](), [log/system_log_windows.go:44-63](), [controllers/entry_opentelemetry.go:32-66](), [object/openclaw_transcript_sync.go:105-125]()

### Log Provider Lifecycle
The following diagram illustrates how log providers are initialized and how data flows from a source to the database.

#### Log System Initialization and Data Flow Diagram
```mermaid
graph TD
    subgraph "Initialization_Space"
        Main["main()"] --> InitLP["object.InitLogProviders()"]
        InitLP --> GetGP["object.GetGlobalProviders()"]
        GetGP --> Loop["For each Provider (Category='Log')"]
    end

    subgraph "Execution_Space"
        Loop -- "Type='System Log' or 'SELinux Log'" --> SLC["object.startLogCollector()"]
        Loop -- "Type='Agent', SubType='OpenClaw'" --> SOC["object.startOpenClawProvider()"]
        Loop -- "Type='Agent', SubType='OpenClaw'" --> STS["object.startOpenClawTranscriptSync()"]
        
        SLC --> GetLP["log.GetLogProvider()"]
        GetLP -- "System Log" --> SysLP["log.NewSystemLogProvider()"]
        GetLP -- "SELinux Log" --> SELP["log.NewSELinuxLogProvider()"]
        SysLP & SELP --> Start["log.LogProvider.Start()"]
        
        SOC --> GetLPF["object.GetLogProviderFromProvider()"]
        GetLPF --> OCP["log.OpenClawProvider"]
        OCP --> Reg["Register in runningCollectors map"]
        
        STS --> Worker["openClawTranscriptSyncWorker.run()"]
    end

    subgraph "Data_Ingestion"
        SourceOS["OS (Journald/EventLog)"] -- "Pull" --> SysLP
        SourceAudit["Audit Log (/var/log/audit/audit.log)"] -- "Pull" --> SELP
        ClientOTLP["OpenClaw Agent (OTLP)"] -- "Push" --> API["controllers.ApiController"]
        FilesJSONL["JSONL Transcripts"] -- "Sync" --> Worker
        
        SysLP -- "EntryAdder" --> AddE["object.AddEntry()"]
        SELP -- "EntryAdder" --> AddE
        API -- "resolveOpenClawProvider" --> OCP
        OCP -- "AddLogs/AddTrace/AddMetrics" --> AddE
        Worker -- "Behavior Payload" --> AddE
        AddE --> DB[("Database (Entry Table)")]
    end
```
Sources: [object/log_provider.go:33-55](), [object/openclaw_transcript_sync.go:143-159](), [controllers/entry_opentelemetry.go:114-148]()

---

## Supported Provider Types

### 1. System Log
The System Log provider captures operating system events. Implementation is platform-specific:
*   **Unix/Linux:** Uses `journalctl -n 0 -f --output=json` to stream systemd journal records [log/system_log_unix.go:43-50]().
*   **Windows:** Polls the "System" and "Application" channels every 5 seconds using `wevtutil.exe` [log/system_log_windows.go:30-54]().

Sources: [log/system_log_unix.go:43-50](), [log/system_log_windows.go:30-54]()

### 2. SELinux Log
Available only on Linux, this provider tails `/var/log/audit/audit.log` [log/selinux_log_linux.go:31](). It filters for specific SELinux audit types such as `AVC` and `SELINUX_ERR` [log/selinux_log_linux.go:34-40]().

Sources: [log/selinux_log_linux.go:31](), [log/selinux_log_linux.go:34-40]()

### 3. OpenClaw Agent
OpenClaw is an AI agent framework. Casdoor provides deep integration for its telemetry:
*   **OTLP Ingestion:** Acts as a collector for traces, metrics, and logs [controllers/entry_opentelemetry.go:32-148]().
*   **Transcript Sync:** A background worker scans directories for `.jsonl` transcript files [object/openclaw_transcript_sync.go:189-239](). It parses agent behaviors (tasks, tool calls, tool results) and stores them as session entries [object/openclaw_transcript_sync.go:79-95]().
*   **Session Graph Viewer:** A React-based visualization tool that renders agent session transcripts as a directed graph. The backend provides the data via `object.GetOpenClawSessionGraph` [object/openclaw_session_graph.go:87-110]().

Sources: [controllers/entry_opentelemetry.go:32-148](), [object/openclaw_transcript_sync.go:189-239](), [object/openclaw_transcript_sync.go:79-95](), [object/openclaw_session_graph.go:87-110]()

---

## Implementation Details

### OpenClaw Session Graph Viewer
The Session Graph Viewer uses `reactflow` to visualize the flow of an AI agent's reasoning. It distinguishes between different node types:
*   `task`: The initial goal or instruction.
*   `tool_call`: When the agent invokes an external tool.
*   `tool_result`: The output or error from a tool.
*   `final`: The agent's concluding response.

The `object.OpenClawSessionGraph` struct defines the data structure for the graph, including `Nodes`, `Edges`, and `Stats` [object/openclaw_session_graph.go:26-31](). The `object.GetOpenClawSessionGraph` function constructs this graph by collecting and filtering `Entry` records related to a specific session [object/openclaw_session_graph.go:87-110]().

Sources: [object/openclaw_session_graph.go:26-31](), [object/openclaw_session_graph.go:87-110]()

### Provider Management
Providers are managed in a global registry:
*   **Registry:** `runningCollectors` is a map of `Provider.GetId()` to `log.LogProvider` instances [object/log_provider.go:25]().
*   **Identification:** The `EntryAdder` function is passed to providers during `Start()`, allowing the `log` package to persist data into the `object` package without a circular dependency [log/provider.go:35]().

#### Frontend-Backend Mapping Diagram
```mermaid
graph LR
    subgraph "Web_UI_(React)"
        ELP["EntryListPage.js"]
        EMV["EntryMessageViewer.js"]
        SGV["OpenClawSessionGraphViewer.js"]
    end

    subgraph "Backend_API_(Beego)"
        EC["controllers.ApiController"]
        OTC["controllers.ApiController (OTLP)"]
    end

    subgraph "Logic_Layer"
        EO["object.Entry"]
        LPO["object.LogProvider"]
        OTS["object.openClawTranscriptSyncWorker"]
        OCSG["object.OpenClawSessionGraph"]
    end

    ELP -- "GET /api/get-entries" --> EC.GetEntries()
    EMV -- "isOpenClawSessionEntry" --> SGV
    SGV -- "GET /api/get-openclaw-session-graph" --> EC.GetOpenClawSessionGraph()
    OTC -- "POST /api/v1/logs" --> EC.AddOtlpLogs()
    OTC -- "POST /api/v1/traces" --> EC.AddOtlpTrace()
    OTC -- "POST /api/v1/metrics" --> EC.AddOtlpMetrics()

    EC.GetEntries() -- "object.GetPaginationEntries" --> EO
    EC.GetOpenClawSessionGraph() -- "object.GetOpenClawSessionGraph" --> OCSG
    EC.AddOtlpLogs() -- "provider.AddLogs" --> LPO.OpenClawProvider
    EC.AddOtlpTrace() -- "provider.AddTrace" --> LPO.OpenClawProvider
    EC.AddOtlpMetrics() -- "provider.AddMetrics" --> LPO.OpenClawProvider

    LPO.OpenClawProvider -- "object.AddEntry" --> EO
    OTS -- "object.AddEntry" --> EO
    OCSG -- "object.collectOpenClawSessionGraphRecords" --> EO

    EO -- "xorm" --> DB[("Entry Table")]
```
Sources: [object/log_provider.go:25](), [log/provider.go:35](), [controllers/entry.go:32-69](), [controllers/entry.go:91-108](), [controllers/entry_opentelemetry.go:114-148](), [controllers/entry_opentelemetry.go:32-66](), [controllers/entry_opentelemetry.go:73-107](), [object/openclaw_session_graph.go:155-174]()

### Key Functions

| Function | Location | Purpose |
| :--- | :--- | :--- |
| `InitLogProviders` | [object/log_provider.go:33]() | Entry point for starting all background log collectors at system boot. |
| `startOpenClawTranscriptSync` | [object/openclaw_transcript_sync.go:105]() | Initializes the file-based sync worker for OpenClaw agent logs. |
| `AddOtlpLogs` | [controllers/entry_opentelemetry.go:114]() | Receives and unmarshals OTLP log protobufs into `Entry` objects. |
| `GetOpenClawSessionGraph` | [controllers/entry.go:91]() | Retrieves and processes `Entry` objects to construct the OpenClaw session graph for visualization. |
| `GetOpenClawProviderByIP` | [object/log_provider.go:164]() | Matches an incoming agent request to a configured provider based on the `Host` field. |

Sources: [object/log_provider.go:33](), [object/openclaw_transcript_sync.go:105](), [controllers/entry_opentelemetry.go:114](), [controllers/entry.go:91](), [object/log_provider.go:164]()

---

# Page: Organization Management

# Organization Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/application.go](controllers/application.go)
- [controllers/organization.go](controllers/organization.go)
- [controllers/provider.go](controllers/provider.go)
- [object/application.go](object/application.go)
- [object/organization.go](object/organization.go)

</details>



This document covers Casdoor's organization management system, which provides the foundation for multi-tenant architecture and entity isolation. Organizations serve as the primary container for users, applications, and configuration settings, enabling secure tenant separation and customizable user management policies.

For information about user management within organizations, see [User Management](#2.1). For application configuration and organization-specific settings, see [Application Management](#3).

## Organization Structure

Organizations in Casdoor are defined by the `Organization` struct in `object/organization.go`, which contains comprehensive configuration settings for tenant management, user policies, and branding customization.

### Core Organization Entity

```mermaid
classDiagram
    class Organization {
        +string Owner
        +string Name
        +string CreatedTime
        +string DisplayName
        +string WebsiteUrl
        +string Logo
        +string PasswordType
        +string PasswordSalt
        +string[] PasswordOptions
        +string[] CountryCodes
        +string DefaultAvatar
        +string DefaultApplication
        +ThemeData ThemeData
        +string MasterPassword
        +float64 OrgBalance
        +AccountItem[] AccountItems
        +MfaItem[] MfaItems
        +string IpWhitelist
        +string KerberosRealm
        +float64 UserBalance
        +string BalanceCurrency
    }
    class AccountItem {
        +string Name
        +bool Visible
        +string ViewRule
        +string ModifyRule
        +string Regex
        +string Tab
    }
    class MfaItem {
        +string Name
        +string Rule
    }
    class ThemeData {
        +string ThemeType
        +string ColorPrimary
        +int BorderRadius
        +bool IsCompact
        +bool IsEnabled
    }
    Organization "1" *-- "many" AccountItem : "configures visibility via accountItems"
    Organization "1" *-- "many" MfaItem : "defines MFA via mfaItems"
    Organization "1" *-- "1" ThemeData : "has branding in themeData"
```

**Sources:** [object/organization.go:29-113]()

### Organization Operations

The system provides comprehensive CRUD operations for organization management. Backend logic is primarily handled in `object/organization.go`, while the `ApiController` in `controllers/organization.go` (referenced by frontend backends) exposes these to the frontend.

| Function | File Reference | Description |
|----------|----------------|-------------|
| `GetOrganization` | [object/organization.go:177-183]() | Retrieves a single organization by ID (owner/name). |
| `GetOrganizations` | [object/organization.go:120-134]() | Retrieves a list of organizations, optionally filtered by name. |
| `AddOrganization` | [controllers/organization.go:159-204]() | Controller method to add an organization with default items. |
| `UpdateOrganization` | [controllers/organization.go:128-149]() | Controller method to update organization fields. |
| `DeleteOrganization` | [controllers/organization.go:207-211]() | Controller method to remove an organization. |

**Sources:** [object/organization.go:115-183](), [controllers/organization.go:128-211]()

## Multi-Tenancy Architecture

Organizations provide the foundation for Casdoor's multi-tenant architecture. Each organization acts as an isolated tenant with its own users, applications, and configuration. For deep technical details on isolation, see [Multi-Tenancy](#5.1).

### Tenant Isolation Model

```mermaid
graph TB
    subgraph "Global_Admin_Scope"
        ["built-in_Organization"]
        ["Global_Admin_Users"]
    end
    
    subgraph "Tenant_Organization_A"
        ["Organization_A"]
        ["Users_A"]
        ["Applications_A"]
    end
    
    subgraph "Tenant_Organization_B"
        ["Organization_B"]
        ["Users_B"]
        ["Applications_B"]
    end
    
    ["built-in_Organization"] --> ["Organization_A"]
    ["built-in_Organization"] --> ["Organization_B"]
    
    ["Organization_A"] --> ["Users_A"]
    ["Organization_A"] --> ["Applications_A"]
    
    ["Organization_B"] --> ["Users_B"]
    ["Organization_B"] --> ["Applications_B"]
```

**Sources:** [object/application.go:93](), [object/organization.go:52-53]()

### Organization Change Propagation

When an organization's primary identifier changes, the system invokes logic to maintain referential integrity across users, applications, and permissions. This is critical for maintaining the owner-name relationship in the database. For details, see [Multi-Tenancy](#5.1).

**Sources:** [object/organization.go:177-183](), [controllers/organization.go:128-149]()

## Organization Configuration

Organizations contain extensive configuration options that control user management policies and financial systems. For a full breakdown of these fields, see [Organization Settings](#5.2).

### Security and Identity Policies

Organizations define policies that apply to all users within the tenant, such as password complexity and IP restrictions.

| Configuration | Purpose |
|---------------|---------|
| `PasswordOptions` | Complexity requirements like "AtLeast6" or "NoRepeat". [object/organization.go:64]() |
| `IpWhitelist` | Restricts access to specific IP ranges for the organization. [object/organization.go:82]() |
| `MfaItems` | Defines multi-factor authentication rules (e.g., "Required" or "Optional"). [object/organization.go:95]() |
| `KerberosRealm` | Configuration for Kerberos-based authentication within the org. [object/organization.go:104]() |

**Sources:** [object/organization.go:64-108]()

### Financial Sub-system (OrgBalance)

The `Organization` struct includes fields for managing financial credits and balances, which can be distributed to users or used for provider quotas. For details, see [Organization Settings](#5.2).

*   `OrgBalance`: The total balance available to the organization. [object/organization.go:109]()
*   `UserBalance`: The default balance assigned to new users. [object/organization.go:110]()
*   `BalanceCurrency`: The currency unit (e.g., "USD", "CNY"). [object/organization.go:112]()

## Account Items and User Field Control

Organizations use `AccountItem` configurations to define which user fields (from the `User` struct in `object/user.go`) are visible and editable. For details, see [Organization Settings](#5.2).

### Field Visibility and Modification Rules

The `AccountItem` struct defines rules that the backend enforces. The frontend checks these rules in `UserEditPage.js` via `isGroupsVisible()` and similar helpers to conditionally render UI components.

```mermaid
flowchart TD
    subgraph "Frontend"
        A[UserEditPage.js] --> B{Check AccountItem Rules}
    end

    subgraph "Backend"
        C[object.Organization.AccountItems]
        D[object.AccountItem.ViewRule]
        E[object.AccountItem.ModifyRule]
    end

    B -- "Queries" --> C
    C --> D
    C --> E
    B -- "Renders UI based on rules" --> F[Render/Hide UI Component]
```

**Sources:** [object/organization.go:29-36]()

## Frontend Organization Management

The web interface provides comprehensive organization management through `OrganizationListPage.js` and `OrganizationEditPage.js`.

### Organization List and Initialization

The `OrganizationListPage` allows administrators to view all tenants. When a new organization is created via `newOrganization()`, it is initialized with a standard set of `AccountItems` that define default visibility for user profiles.

**Sources:** [controllers/organization.go:188-189]()

### Organization Edit Interface

The `OrganizationEditPage` provides a UI for modifying organization-specific settings, including the `ThemeEditor` for branding, directory integration tables, and the `AccountTable` for field rules.

**Sources:** [object/organization.go:78](), [object/organization.go:98]()

---

# Page: Multi-Tenancy

# Multi-Tenancy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/application.go](controllers/application.go)
- [controllers/organization.go](controllers/organization.go)
- [controllers/provider.go](controllers/provider.go)
- [i18n/generate.go](i18n/generate.go)
- [i18n/generate_test.go](i18n/generate_test.go)
- [init_data.json.template](init_data.json.template)
- [object/application.go](object/application.go)
- [object/init.go](object/init.go)
- [object/organization.go](object/organization.go)

</details>



Multi-tenancy in Casdoor is implemented through the `Organization` entity, which provides tenant isolation and entity ownership. Each organization acts as a namespace that owns and isolates users, applications, providers, and other system entities. This page explains the technical implementation of tenant isolation, the ownership patterns used throughout the codebase, and the mechanisms for maintaining data integrity.

## Organization-Based Tenant Isolation

Casdoor implements multi-tenancy through the `Organization` struct [object/organization.go:51-109](). Each organization serves as a tenant boundary, with entities scoped to their owning organization through a consistent primary key and owner field pattern.

### Entity Ownership Model

Title: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Tenant["Tenant / Organization"]
        Member["Member / User"]
        App["Client Application"]
    end

    subgraph "Code Entity Space (object/)"
        Organization["struct Organization<br/>{Owner: 'admin', Name: 'tenant-a'}"]
        User["struct User<br/>{Owner: 'tenant-a', Name: 'user1'}"]
        Application["struct Application<br/>{Organization: 'tenant-a', Name: 'app1'}"]
        
        Organization -- "scopes" --> User
        Organization -- "scopes" --> Application
    end

    Tenant -.-> Organization
    Member -.-> User
    App -.-> Application
```

The ownership model uses two primary patterns:
- **Owner field**: Most entities like `User` use an `Owner` field containing the organization name as part of a composite primary key.
- **Organization field**: Entities like `Application` [object/application.go:93-94]() use an `Organization` field for scoping, though they are still technically owned by `admin` at the object level.

Sources:
- [object/organization.go:51-109]()
- [object/application.go:93-94]()

## Organization Struct and Tenant Configuration

Each organization is defined by the `Organization` struct in [object/organization.go:51-109]() with a unique `{Owner, Name}` primary key. 

### Organization Entity Structure

Title: Organization Class Diagram
```mermaid
classDiagram
    class Organization {
        +String Owner
        +String Name
        +String PasswordType
        +AccountItem[] AccountItems
        +MfaItem[] MfaItems
        +ThemeData ThemeData
        +Float64 OrgBalance
    }
    
    class AccountItem {
        +String Name
        +Boolean Visible
        +String ViewRule
        +String ModifyRule
    }
    
    class MfaItem {
        +String Name
        +String Rule
    }
    
    Organization *-- AccountItem : defines UI visibility
    Organization *-- MfaItem : defines auth rules
```

Key tenant isolation properties:
- **Account Items**: Controls user profile field visibility and editability via `AccountItem` [object/organization.go:29-36](). These are used in the frontend to dynamically render the `UserEditPage`.
- **Password Policies**: Per-tenant `PasswordType` (e.g., `bcrypt`) and `PasswordOptions` (e.g., `AtLeast6`) [object/organization.go:62-64]().
- **Financial Sub-system**: Each organization tracks its own `OrgBalance` and `UserBalance` [object/organization.go:109-110]().

Sources:
- [object/organization.go:29-113]()

## Built-in Organization

Casdoor initializes with a `built-in` organization that serves as the system's root tenant. This organization is special as it typically houses the global administrators.

- **Name**: `built-in` [object/init.go:128]()
- **Owner**: `admin` [object/init.go:127]()
- **Special Logic**: The `initBuiltInOrganization()` function [object/init.go:116-139]() ensures this organization is created if it doesn't exist. It sets default properties like `DisplayName`, `WebsiteUrl`, `Favicon`, `PasswordType`, `PasswordOptions`, `CountryCodes`, `DefaultAvatar`, and `DefaultTokenFormat`.

Sources:
- [object/init.go:116-139]()

## Data Isolation Implementation

Casdoor enforces tenant isolation through owner-based filtering in database queries, primarily using the `GetSession` utility.

### Database Query Isolation

Title: Multi-Tenant Data Flow (object/ormer_session.go)
```mermaid
sequenceDiagram
    participant API as controllers.ApiController
    participant GS as object.GetSession
    participant XORM as xorm.Engine
    
    API->>GS: GetSession(owner, offset, limit, ...)
    Note over GS: If owner is provided,<br/>add "owner=?" filter
    GS->>XORM: session.And("owner=?", owner)
    XORM-->>GS: Scoped Session
    GS-->>API: *xorm.Session
```

The `GetSession` function and `GetSessionForUser` are the core mechanisms for ensuring that a request for one tenant's data cannot leak data from another. They automatically inject `WHERE owner = ?` clauses into the XORM session.

### Owner Field Pattern Examples

| Entity Type | Query Function | File Reference |
|-------------|----------------|----------------|
| Organizations | `GetPaginationOrganizations` | [object/organization.go:147-161]() |
| Applications | `GetPaginationApplications` | [controllers/application.go:65-72]() |
| Providers | `GetPaginationProviders` | [controllers/provider.go:63-69]() |

Sources:
- [object/organization.go:147-161]()
- [controllers/application.go:65-72]()
- [controllers/provider.go:63-69]()

## Organization Change Trigger

When an organization's configuration or identity changes, Casdoor triggers cascading updates to maintain referential integrity.

### `organizationChangeTrigger` Cascade

The `organizationChangeTrigger` is a conceptual cascade that ensures consistency across related entities when an `Organization` is modified or deleted. While not a single explicit function, its effects are seen in various update operations. For example, when an organization is updated via `UpdateOrganization` [object/organization.go:260-270](), changes to its properties can implicitly affect how users, applications, and providers behave.

For instance, if an organization's `PasswordType` [object/organization.go:62]() is changed, this affects how all users within that organization authenticate. Similarly, changes to `AccountItems` [object/organization.go:98]() directly influence the user interface for managing user profiles within that organization.

Sources:
- [object/organization.go:62]()
- [object/organization.go:98]()
- [object/organization.go:260-270]()

## Managing Organizations

Organizations are managed via API endpoints exposed by `controllers/organization.go`.

### Creating a New Organization

When a new organization is added via the `AddOrganization` API endpoint [controllers/organization.go:159-205](), it is initialized with default settings:
- **Default Account Items**: If `organization.AccountItems` is empty, it is populated with a default set of `AccountItem`s by calling `object.GetDefaultAccountItems()` [controllers/organization.go:187-189](). These define the visibility and modifiability rules for user account fields.
- **Default Password Options**: If `organization.PasswordOptions` is empty, it defaults to `{"AtLeast6"}` [controllers/organization.go:191-193]().
- **Default Country Codes**: If `organization.CountryCodes` is empty, a predefined list of country codes is used [controllers/organization.go:195-197]().
- **Default Languages**: If `organization.Languages` is empty, a default set of languages is assigned [controllers/organization.go:199-201]().

### Organization Settings

The `Organization` struct [object/organization.go:51-113]() allows configuring various tenant-specific settings:
- **MFA Rules**: `MfaItems` [object/organization.go:95]() define which multi-factor authentication methods are available and their rules.
- **Theme**: `ThemeData` [object/organization.go:78]() allows customizing the visual theme (e.g., `ThemeType`, `ColorPrimary`, `BorderRadius`) for the organization.
- **IP Whitelist**: `IpWhitelist` [object/organization.go:82]() can restrict access to the organization based on IP addresses. This is checked by `object.CheckIpWhitelist` [controllers/organization.go:137-139]().
- **Kerberos Integration**: Settings like `KerberosRealm`, `KerberosKdcHost`, `KerberosKeytab`, and `KerberosServiceName` [object/organization.go:104-107]() enable Kerberos authentication for the organization.

Sources:
- [controllers/organization.go:159-205]()
- [object/organization.go:51-113]()
- [controllers/organization.go:137-139]()

---

# Page: Organization Settings

# Organization Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/application.go](controllers/application.go)
- [controllers/organization.go](controllers/organization.go)
- [controllers/provider.go](controllers/provider.go)
- [object/application.go](object/application.go)
- [object/check_ip.go](object/check_ip.go)
- [object/organization.go](object/organization.go)
- [web/src/locales/de/data.json](web/src/locales/de/data.json)
- [web/src/locales/en/data.json](web/src/locales/en/data.json)
- [web/src/locales/es/data.json](web/src/locales/es/data.json)
- [web/src/locales/fr/data.json](web/src/locales/fr/data.json)
- [web/src/locales/ja/data.json](web/src/locales/ja/data.json)
- [web/src/locales/pt/data.json](web/src/locales/pt/data.json)
- [web/src/locales/tr/data.json](web/src/locales/tr/data.json)
- [web/src/locales/vi/data.json](web/src/locales/vi/data.json)
- [web/src/locales/zh/data.json](web/src/locales/zh/data.json)

</details>



## Purpose and Scope

This document details the configuration options available for Organizations in Casdoor. Organizations are a core component of Casdoor's multi-tenant architecture and serve as containers for users, applications, providers, and other resources. The organization settings control authentication behavior, UI appearance, user account properties, password complexity policies, IP whitelisting, Kerberos realms, and financial sub-systems like `OrgBalance`.

For information about multi-tenancy implementation, see [Multi-Tenancy](5.1).

## Organization Structure

The `Organization` struct in Casdoor defines the configuration settings for a tenant organization. This structure is the primary data entity for tenant isolation and policy enforcement.

### Organization Data Model

```mermaid
classDiagram
    class "Organization" {
        +string Owner
        +string Name
        +string CreatedTime
        +string DisplayName
        +string WebsiteUrl
        +string Logo
        +string LogoDark
        +string Favicon
        +bool HasPrivilegeConsent
        +string PasswordType
        +string PasswordSalt
        +[]string PasswordOptions
        +string PasswordObfuscatorType
        +string PasswordObfuscatorKey
        +int PasswordExpireDays
        +int TokenRetentionDays
        +int RecordRetentionDays
        +[]string CountryCodes
        +string DefaultAvatar
        +bool UsePermanentAvatar
        +string DefaultApplication
        +string DefaultTokenFormat
        +[]string UserTypes
        +[]string Tags
        +[]string Languages
        +ThemeData ThemeData
        +string MasterPassword
        +string DefaultPassword
        +string MasterVerificationCode
        +string IpWhitelist
        +int InitScore
        +bool EnableSoftDeletion
        +bool IsProfilePublic
        +bool UseEmailAsUsername
        +bool EnableTour
        +bool DisableSignin
        +bool DisableConsole
        +string IpRestriction
        +[]string NavItems
        +[]string UserNavItems
        +[]string WidgetItems
        +[]MfaItem MfaItems
        +int MfaRememberInHours
        +string AccountMenu
        +[]AccountItem AccountItems
        +string DcrPolicy
        +[]string LdapAttributes
        +string KerberosRealm
        +string KerberosKdcHost
        +string KerberosKeytab
        +string KerberosServiceName
        +float64 OrgBalance
        +float64 UserBalance
        +float64 BalanceCredit
        +string BalanceCurrency
    }
    
    class "ThemeData" {
        +string ThemeType
        +string ColorPrimary
        +int BorderRadius
        +bool IsCompact
        +bool IsEnabled
    }
    
    class "AccountItem" {
        +string Name
        +bool Visible
        +string ViewRule
        +string ModifyRule
        +string Regex
        +string Tab
    }
    
    class "MfaItem" {
        +string Name
        +string Rule
    }
    
    "Organization" --> "ThemeData" : "themeData"
    "Organization" --> "AccountItem" : "accountItems"
    "Organization" --> "MfaItem" : "mfaItems"
```

Sources: [object/organization.go:29-113]()

## Branding and UI Settings

Organizations can be customized with their own branding elements and themes. The `ThemeData` struct [object/organization.go:38-44]() controls the visual identity.

### UI Customization Flow

```mermaid
flowchart TD
    subgraph "Branding_Assets"
        Logo["Logo / LogoDark"]
        Favicon["Favicon"]
    end
    
    subgraph "Theme_Engine"
        ThemeType["Theme Type (Default/Dark)"]
        ColorPrimary["Primary Color"]
        BorderRadius["Border Radius"]
        IsCompact["Compact Mode"]
    end
    
    subgraph "Layout_Controls"
        NavItems["NavItems (Header)"]
        UserNavItems["UserNavItems (Dropdown)"]
        WidgetItems["WidgetItems (Dashboard)"]
        AccountMenu["AccountMenu (Horizontal/Sider)"]
    end

    Logo --> UI["Frontend ConfigProvider"]
    ThemeType --> UI
    AccountMenu --> UserEditPage["UserEditPage Layout"]
```

In `UserEditPage.js`, the layout mode (Horizontal vs Sider) is determined by the organization's `accountMenu` setting [web/src/locales/en/data.json:120]() (though the actual implementation would be in the React component, not the locale file).

Sources: [object/organization.go:58-93](), [web/src/locales/en/data.json:120]()

## Password Security and Complexity

Casdoor enforces password policies at the organization level. This includes hashing algorithms, complexity rules, and obfuscation for client-side transmission.

### Password Complexity Rules
Complexity is validated both on the frontend using `PasswordChecker.js` and on the backend in `check_password_complexity.go`.

| Option | Logic | File Reference |
|---------|-------|----------------|
| `AtLeast6` | Length >= 6 | [object/check_password_complexity.go:33-38]() |
| `AtLeast8` | Length >= 8 | [object/check_password_complexity.go:40-45]() |
| `Aa123` | Upper, Lower, and Digit | [object/check_password_complexity.go:47-56]() |
| `SpecialChar` | One special character | [object/check_password_complexity.go:58-63]() |
| `NoRepeat` | No consecutive identical chars | [object/check_password_complexity.go:65-72]() |

### Password Obfuscation
Before sending passwords over the wire, Casdoor can encrypt them using a `PasswordObfuscator` (Plain, AES, or DES). The organization stores the `passwordObfuscatorType` and `passwordObfuscatorKey` [object/organization.go:65-66](). Frontend encryption is handled using the `Obfuscator.encryptByPasswordObfuscator` utility.

Sources: [object/check_password_complexity.go:26-72](), [object/organization.go:65-66]()

## Account Items and Visibility Rules

The `AccountItem` system [object/organization.go:29-36]() controls which fields are visible and editable for users within an organization.

### Visibility and Modification Rules
Default rules are defined during organization setup.

*   **ViewRule**: `Public`, `Self`, or `Admin`.
*   **ModifyRule**: `Self`, `Admin`, `Immutable`.

In the frontend, visibility is checked by functions like `isGroupsVisible()` which scans the `accountItems` array for a specific item name and its `visible` boolean. The `AccountTable` component provides the management interface for these rules, including regex validation support for specific fields like "Display name" and "Email".

Sources: [object/organization.go:29-36]()

## IP Whitelisting and Kerberos

Organizations support advanced network and enterprise authentication settings.

*   **IP Whitelist**: A string containing allowed IP ranges [object/organization.go:82]().
*   **IP Restriction**: Controls how the whitelist is applied (e.g., global or per-application) [object/organization.go:90]().
*   **Kerberos**: Supports Kerberos authentication via `KerberosRealm`, `KerberosKdcHost`, `KerberosKeytab`, and `KerberosServiceName` [object/organization.go:104-107]().

Sources: [object/organization.go:82-107]()

## Financial Sub-system (OrgBalance)

Casdoor includes a financial layer for organizations to manage credits and balances.

### Data Entities
*   **OrgBalance**: The total balance available to the organization [object/organization.go:109]().
*   **UserBalance**: The default balance assigned to new users [object/organization.go:110]().
*   **BalanceCredit**: Credit limit or additional balance capacity [object/organization.go:111]().
*   **BalanceCurrency**: The currency unit (e.g., "USD", "CNY") [object/organization.go:112]().

Users inherit the organization's `balanceCurrency` and `initScore` upon creation. Transactions for an organization can be retrieved via `TransactionBackend.getTransactions`.

Sources: [object/organization.go:109-112]()

## Organization Management Operations

### Data Flow for Organization Retrieval
Organizations are fetched using the `OrganizationBackend` in the frontend and handled by `getOrganization` in the backend.

```mermaid
sequenceDiagram
    participant UI as "Frontend Component"
    participant API as "OrganizationBackend.js"
    participant BE as "controllers.OrganizationController"
    participant Object as "object.Organization"
    participant DB as "XORM (Engine.Get)"

    UI->>API: getOrganization("admin", orgName)
    API->>BE: GET /api/get-organization (via controllers.GetOrganization)
    BE->>Object: object.GetOrganization(id)
    Object->>DB: ormer.Engine.Get(&Organization{Name: name})
    DB-->>Object: existed, err
    Object-->>BE: *Organization, error
    BE-->>API: JSON Response (masked)
    API-->>UI: setState({organization})
```

Sources: [controllers/organization.go:77-92](), [object/organization.go:159-175]()

### Default Organization Initialization
When a new organization is created via the UI, it is initialized with a comprehensive set of default `AccountItem` configurations to ensure a functional user profile experience.

Sources: [web/src/locales/en/data.json:124]() (This locale entry indicates the existence of such a feature, the actual implementation would be in a frontend component like `OrganizationListPage.js` or a backend initialization function.)

## Organization Edit Page (Frontend)

The `OrganizationEditPage.js` component is the primary interface for managing these settings. It utilizes specialized table components for complex configurations:

*   **LdapTable**: Manages LDAP integrations for the organization.
*   **AccountTable**: Configures `AccountItem` visibility and rules.
*   **MfaTable**: Defines MFA enforcement rules.
*   **ThemeEditor**: Provides an interface for `ThemeData` customization.
*   **TransactionTable**: Displays financial records associated with the organization.

Sources: [web/src/locales/en/data.json:120]() (These locale entries indicate the existence of these features, the actual component usage would be in `OrganizationEditPage.js`.)

---

# Page: Token and OAuth System

# Token and OAuth System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/token.go](controllers/token.go)
- [controllers/types.go](controllers/types.go)
- [controllers/wellknown_oidc_discovery.go](controllers/wellknown_oidc_discovery.go)
- [object/token.go](object/token.go)
- [object/token_jwt.go](object/token_jwt.go)
- [object/token_oauth.go](object/token_oauth.go)
- [object/token_oauth_util.go](object/token_oauth_util.go)
- [object/token_standard_jwt.go](object/token_standard_jwt.go)
- [object/wellknown_oidc_discovery.go](object/wellknown_oidc_discovery.go)
- [routers/static_filter.go](routers/static_filter.go)
- [routers/theme_filter.go](routers/theme_filter.go)

</details>



This document covers Casdoor's token management and OAuth 2.0/OIDC implementation, including JWT token generation, OAuth authorization flows, token validation, and OIDC discovery endpoints. For authentication flows that lead to token issuance, see [User Authentication System](#2). For application configuration that defines OAuth clients, see [Application Management](#3).

## Token Data Model

The core token entity is defined by the `Token` struct, which stores OAuth codes, access tokens, and refresh tokens in the database. Each token is associated with a specific application, organization, and user. It also supports modern extensions like RFC 8707 Resource Indicators and RFC 9449 DPoP (Demonstrating Proof-of-Possession).

Title: Token Entity Relationship Diagram
```mermaid
erDiagram
    "object.Token" {
        string Owner
        string Name  
        string CreatedTime
        string Application
        string Organization
        string User
        string Code
        string AccessToken
        string RefreshToken
        string AccessTokenHash
        string RefreshTokenHash
        int ExpiresIn
        string Scope
        string TokenType
        string CodeChallenge
        bool CodeIsUsed
        int64 CodeExpireIn
        string Resource
        string DPoPJkt
        string SessionId
    }
    
    "object.Application" ||--o{ "object.Token" : "generates"
    "object.User" ||--o{ "object.Token" : "owns"
    "object.Organization" ||--o{ "object.Token" : "contains"
```

**Token Storage and Hashing**

Tokens are stored with SHA256 hashes for efficient lookup while preserving the full token values. The `popularHashes()` method generates these hashes automatically.

| Field | Purpose | Hash Field |
|-------|---------|------------|
| `AccessToken` | JWT access token | `AccessTokenHash` |
| `RefreshToken` | JWT refresh token | `RefreshTokenHash` |
| `Code` | OAuth authorization code | - |

For details on the token lifecycle and storage, see [Token Management](#6.1).

Sources: [object/token.go:26-50](), [object/token.go:192-199](), [object/token.go:201-207]()

## JWT Token Generation

JWT tokens are generated using various claim structures to support different protocol requirements and data privacy levels. The system supports multiple token formats and signing algorithms.

Title: JWT Generation Flow and Code Entities
```mermaid
flowchart TD
    AppConfig["object.Application"] --> TokenFormat{"Token Format"}
    User["object.User"] --> Claims["Claims Creation"]
    
    TokenFormat -->|"JWT"| ClaimsWithoutThirdIdp["object.UserWithoutThirdIdp"]
    TokenFormat -->|"JWT-Empty"| ClaimsShort["object.UserShort"] 
    TokenFormat -->|"JWT-Custom"| ClaimsCustom["jwt.MapClaims"]
    TokenFormat -->|"JWT-Standard"| ClaimsStandard["object.UserStandard"]
    
    Claims --> ClaimsWithoutThirdIdp
    Claims --> ClaimsShort
    Claims --> ClaimsCustom  
    Claims --> ClaimsStandard
    
    ClaimsWithoutThirdIdp --> JWTToken["jwt.NewWithClaims()"]
    ClaimsShort --> JWTToken
    ClaimsCustom --> JWTToken
    ClaimsStandard --> JWTToken
    
    Cert["object.Cert"] --> SigningKey["Private Key"]
    JWTToken --> Signing["token.SignedString()"]
    SigningKey --> Signing
    
    Signing --> AccessToken["Access Token"]
    Signing --> RefreshToken["Refresh Token"]
```

**Supported Token Formats**

Casdoor provides several claim structures to control the amount of user data exposed in the JWT:

| Format | Description | Claims Type |
|--------|-------------|-------------|
| `JWT` | Full user data without third-party IDs | `UserWithoutThirdIdp` |
| `JWT-Empty` | Minimal user data (ID, Name, Avatar, Email) | `UserShort` |
| `JWT-Custom` | Configurable fields via `TokenAttributeTable` | `jwt.MapClaims` |
| `JWT-Standard` | OIDC standard claims (sub, preferred_username, etc.) | `UserStandard` |

For details on custom claims and token formats, see [Token Management](#6.1).

Sources: [object/token_jwt.go:28-40](), [object/token_jwt.go:42-52](), [object/token_jwt.go:54-64](), [object/token_jwt.go:66-145](), [object/token_standard_jwt.go:25-39]()

## OAuth 2.0 Flow Implementation

Casdoor implements all major OAuth 2.0 grant types through the `GetOAuthToken()` function, which dispatches to specific flow handlers based on the `grant_type` parameter. The `GetOAuthToken` API endpoint is located at `/api/login/oauth/access_token` [controllers/token.go:173]().

Title: OAuth Token Request Dispatcher
```mermaid
flowchart TD
    GetOAuthToken["object.GetOAuthToken()"] --> GrantType{"Grant Type"}
    
    GrantType -->|"authorization_code"| AuthCode["object.GetAuthorizationCodeToken()"]
    GrantType -->|"password"| Password["object.GetPasswordToken()"]  
    GrantType -->|"client_credentials"| ClientCreds["object.GetClientCredentialsToken()"]
    GrantType -->|"token/id_token"| Implicit["object.GetImplicitToken()"]
    GrantType -->|"refresh_token"| RefreshFlow["object.RefreshToken()"]
    GrantType -->|"urn:ietf:params:oauth:grant-type:token-exchange"| TokenExchange["object.GetTokenExchangeToken()"]
    GrantType -->|"urn:ietf:params:oauth:grant-type:device_code"| DeviceFlow["object.mintImplicitToken()"]
    
    AuthCode --> CodeValidation["Code + PKCE Validation"]
    Password --> UserAuth["User Authentication"] 
    ClientCreds --> ClientAuth["Client Secret Validation"]
    
    CodeValidation --> TokenGen["generateJwtToken()"]
    UserAuth --> TokenGen
    ClientAuth --> TokenGen
    
    TokenGen --> TokenWrapper["object.TokenWrapper"]
    RefreshFlow --> NewTokens["New Access + Refresh Tokens"]
```

**Supported Grant Types**

- **Authorization Code**: The standard flow for web and mobile apps, supporting PKCE validation via `pkceChallenge` [object/token_oauth_util.go:157-161]().
- **Password**: Resource Owner Password Credentials grant for trusted applications.
- **Client Credentials**: Machine-to-machine authentication.
- **Token Exchange**: RFC 8693 implementation for cross-service token swapping.
- **Device Flow**: For input-constrained devices using `DeviceAuthMap` and `DeviceAuthCache` [object/token_oauth_util.go:51-51]().
- **DPoP Support**: Implements RFC 9449 to bind tokens to a client's public key using `DPoPJkt` [object/token.go:48]().

For details on grant type implementation and PKCE, see [OAuth Flows](#6.2).

Sources: [object/token_oauth.go:26-151](), [object/token_oauth_util.go:51-51](), [object/token_oauth_util.go:157-161](), [object/token_oauth.go:118-132](), [controllers/token.go:173]()

## OIDC Discovery and Standards

Casdoor provides OpenID Connect (OIDC) compliance through discovery documents and standard endpoints like JWKS and UserInfo.

**OIDC Discovery Metadata**

The `OidcDiscovery` struct [object/wellknown_oidc_discovery.go:30-53]() defines the metadata returned at the `.well-known/openid-configuration` endpoint. This includes supported scopes like `openid`, `email`, `profile`, `address`, `phone`, and `offline_access`. The `GetOidcDiscovery` function [object/wellknown_oidc_discovery.go:117-149]() generates this metadata.

**Standard Compliance**

- **RFC 7662**: Token Introspection via `/api/login/oauth/introspect` returning `IntrospectionResponse` [object/token_oauth_util.go:79-93]().
- **RFC 8707**: Resource Indicators support via the `resource` parameter in `TokenRequest` [controllers/types.go:36]() and `Token` objects [object/token.go:47]().
- **RFC 9449**: DPoP (Demonstrating Proof-of-Possession) for sender-constrained tokens.
- **JWKS**: JSON Web Key Set generation from application certificates. The JWKS endpoint is `/jwks` [controllers/wellknown_oidc_discovery.go:53]().

For details on OIDC endpoints and discovery, see [OIDC Implementation](#6.3).

Sources: [object/wellknown_oidc_discovery.go:30-53](), [object/wellknown_oidc_discovery.go:117-149](), [object/token_oauth_util.go:79-93](), [controllers/types.go:36](), [object/token.go:47](), [controllers/wellknown_oidc_discovery.go:53]()

## Token Management and APIs

The system exposes a full suite of management APIs for administrators to audit and revoke tokens. Tokens can be queried by `AccessToken`, `RefreshToken`, or `Code`.

| API Route | Function | Description |
|-----------|----------|-------------|
| `/api/get-tokens` | `GetTokens()` | List tokens for an organization/application. [controllers/token.go:36-70]() |
| `/api/get-token` | `GetToken()` | Retrieve details of a specific token by ID. [controllers/token.go:79-100]() |
| `/api/update-token` | `UpdateToken()` | Modify token metadata or expiry. [controllers/token.go:103-122]() |
| `/api/add-token` | `AddToken()` | Add a new token. [controllers/token.go:124-141]() |
| `/api/delete-token` | `DeleteToken()` | Revoke a token manually. [controllers/token.go:144-160]() |
| `/api/login/oauth/access_token` | `GetOAuthToken()` | The primary OAuth 2.0 token endpoint. [controllers/token.go:162-200]() |

For details on token lifecycle and revocation, see [Token Management](#6.1).

Sources: [controllers/token.go:36-70](), [controllers/token.go:79-100](), [controllers/token.go:103-122](), [controllers/token.go:124-141](), [controllers/token.go:144-160](), [controllers/token.go:162-200]()

---

# Page: Token Management

# Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/cert.go](controllers/cert.go)
- [controllers/token.go](controllers/token.go)
- [controllers/types.go](controllers/types.go)
- [controllers/wellknown_oidc_discovery.go](controllers/wellknown_oidc_discovery.go)
- [object/cert.go](object/cert.go)
- [object/token.go](object/token.go)
- [object/token_cleanup.go](object/token_cleanup.go)
- [object/token_jwt.go](object/token_jwt.go)
- [object/token_jwt_key.go](object/token_jwt_key.go)
- [object/token_jwt_key_test.go](object/token_jwt_key_test.go)
- [object/token_logout.go](object/token_logout.go)
- [object/token_oauth.go](object/token_oauth.go)
- [object/token_oauth_util.go](object/token_oauth_util.go)
- [object/token_standard_jwt.go](object/token_standard_jwt.go)
- [object/wellknown_oidc_discovery.go](object/wellknown_oidc_discovery.go)
- [routers/static_filter.go](routers/static_filter.go)
- [routers/theme_filter.go](routers/theme_filter.go)

</details>



## Purpose and Scope

The Token Management system in Casdoor handles the complete lifecycle of authentication and authorization tokens, primarily implementing OAuth 2.0 and OpenID Connect (OIDC) standards. This system manages access tokens, refresh tokens, authorization codes, and their associated metadata, providing secure token-based authentication for client applications.

This document covers token storage, JWT generation, OAuth 2.0 flows, token validation, and lifecycle management. For information about OAuth 2.0 authorization flows and grant types, see [6.2 OAuth Flows](). For OIDC-specific implementations including discovery and JWKS endpoints, see [6.3 OIDC Implementation]().

## Token Data Model and Storage

The core token storage is managed through the `Token` struct, which represents both OAuth codes and issued tokens in the database.

### Token Structure

The `Token` entity serves dual purposes: storing OAuth authorization codes before they are exchanged for tokens, and storing the actual access/refresh token pairs after issuance.

Title: Token Entity Relationship
```mermaid
erDiagram
    "object.Token" {
        string Owner "PK"
        string Name "PK"
        string CreatedTime ""
        string Application "FK"
        string Organization "FK"
        string User "FK"
        string Code ""
        string AccessToken ""
        string RefreshToken ""
        string AccessTokenHash "Index"
        string RefreshTokenHash "Index"
        int ExpiresIn ""
        string Scope ""
        string TokenType ""
        string GrantType ""
        string CodeChallenge ""
        bool CodeIsUsed ""
        int64 CodeExpireIn ""
        string Resource "RFC 8707"
        string DPoPJkt "RFC 9449"
        string SessionId "Index"
    }
    
    "object.Token" ||--|| "object.Application" : "belongs to"
    "object.Token" ||--|| "object.User" : "issued for"
    "object.Token" ||--|| "object.Organization" : "scoped to"
```

Key fields include:
- `Code`: OAuth authorization code used in the authorization code flow. [object/token.go:35]()
- `AccessToken`/`RefreshToken`: The actual JWT tokens issued to clients. [object/token.go:36-37]()
- `AccessTokenHash`/`RefreshTokenHash`: SHA256 hashes for efficient database lookups. [object/token.go:38-39]()
- `ExpiresIn`: Token lifetime in seconds. [object/token.go:40]()
- `Scope`: The scope of the token. [object/token.go:41]()
- `TokenType`: The type of token (e.g., "Bearer", "DPoP"). [object/token.go:42]()
- `GrantType`: The OAuth 2.0 grant type used to obtain the token. [object/token.go:43]()
- `CodeChallenge`: PKCE code challenge for enhanced security. [object/token.go:44]()
- `CodeIsUsed`: Prevents authorization code replay attacks. [object/token.go:45]()
- `CodeExpireIn`: Expiration time for the authorization code. [object/token.go:46]()
- `Resource`: RFC 8707 Resource Indicator for scoped access. [object/token.go:47]()
- `DPoPJkt`: RFC 9449 DPoP JWK thumbprint binding. [object/token.go:48]()
- `SessionId`: The Beego session ID that minted the token. [object/token.go:49]()

Sources: [object/token.go:26-50]()

### Token Database Operations

The system provides comprehensive CRUD operations for token management. Lookups for access and refresh tokens are performed using their SHA256 hashes to avoid full-text scans of large JWT strings.

Title: Token CRUD and Hash Management
```mermaid
graph TB
    subgraph "Token Database Operations"
        GetTokenCount["object.GetTokenCount(owner, org, field, value)"]
        GetTokens["object.GetTokens(owner, org)"]
        GetPaginationTokens["object.GetPaginationTokens(owner, org, offset, limit, field, value, sortField, sortOrder)"]
        getToken["object.getToken(owner, name)"]
        getTokenByCode["object.getTokenByCode(code)"]
        GetTokenByAccessToken["object.GetTokenByAccessToken(accessToken)"]
        GetTokenByRefreshToken["object.GetTokenByRefreshToken(refreshToken)"]
        GetTokenByTokenValue["object.GetTokenByTokenValue(tokenValue, tokenTypeHint)"]
        updateUsedByCode["object.updateUsedByCode(token)"]
        GetToken["object.GetToken(id)"]
        UpdateToken["object.UpdateToken(id, token, isGlobalAdmin)"]
        AddToken["object.AddToken(token)"]
        DeleteToken["object.DeleteToken(token)"]
    end
    
    subgraph "Hash Logic"
        getTokenHash["object.getTokenHash(input)"]
        popularHashes["token.popularHashes()"]
    end
    
    GetTokenByAccessToken --> getTokenHash
    GetTokenByRefreshToken --> getTokenHash
    popularHashes --> getTokenHash
    AddToken --> popularHashes
    UpdateToken --> popularHashes
    
    GetTokens -- "API: /get-tokens" --> controllers.GetTokens["controllers.GetTokens()"]
    GetToken -- "API: /get-token" --> controllers.GetToken["controllers.GetToken()"]
    UpdateToken -- "API: /update-token" --> controllers.UpdateToken["controllers.UpdateToken()"]
    AddToken -- "API: /add-token" --> controllers.AddToken["controllers.AddToken()"]
    DeleteToken -- "API: /delete-token" --> controllers.DeleteToken["controllers.DeleteToken()"]
```

The `object.Token` struct includes methods like `GetId()` to generate a unique identifier for the token [object/token.go:188-190] and `IsUserActive()` to check if the associated user is still active, which is crucial for token introspection (RFC 7662). [object/token.go:119-133]()

Sources: [object/token.go:52-219](), [controllers/token.go:36-160]()

## JWT Token Generation and Formats

Casdoor supports multiple JWT token formats to accommodate different client requirements and standards compliance.

### JWT Generation Pipeline

The `GetOAuthToken` function in `object/token_oauth.go` orchestrates the minting of tokens based on the `grant_type`. Depending on the application's configuration and requested scopes, different claims structures are utilized. [object/token_oauth.go:26-151]()

### Token Format Variations

Casdoor supports several `TokenFormat` options configured at the application level:

| Format | Description | Implementation |
|--------|-------------|----------------|
| `JWT` | Full format including complete user object. | [object/token_jwt.go:28-40]() |
| `JWT-Empty` | Minimal format containing only essential identity fields via `UserShort`. | [object/token_jwt.go:42-52]() |
| `JWT-Standard` | OIDC-compliant format mapping Casdoor users to standard claims. | [object/token_jwt.go:54-64]() |
| `JWT-Custom` | Allows administrators to define exactly which fields are included in the token. | [object/token_jwt.go:154-168]() |

The `ClaimsStandard` struct specifically handles OIDC scopes like `address`, `profile`, and `phone` by mapping internal `User` fields to standard OIDC claims. [object/token_standard_jwt.go:25-39]()

Sources: [object/token_jwt.go:28-168](), [object/token_standard_jwt.go:25-39]()

## Custom Claims Engine

Casdoor allows fine-grained control over token content through the Custom Claims engine. This allows mapping internal user properties to specific JWT claims.

Title: Claims Data Mapping
```mermaid
graph LR
    User["object.User"] -- "maps to" --> Claims["object.Claims"]
    Claims -- "Standardized" --> ClaimsStandard["object.ClaimsStandard"]
    
    subgraph "Claim Structures"
        Claims -- "Includes" --> UserShort["object.UserShort"]
        ClaimsStandard -- "Includes" --> UserStandard["object.UserStandard"]
        Claims -- "Includes" --> UserWithoutThirdIdp["object.UserWithoutThirdIdp"]
    end
    
    subgraph "OIDC Scopes"
        Scope_Address["'address' scope"] --> OIDCAddress["object.OIDCAddress"]
    end
```

Available user data models for claims include:
- `UserShort`: Minimal identity (Id, DisplayName, Avatar, Email, Phone). [object/token_jwt.go:42-52]()
- `UserStandard`: OIDC-compliant names (preferred_username, picture, etc.). [object/token_jwt.go:54-64]()
- `UserWithoutThirdIdp`: Full user profile excluding external provider secrets. [object/token_jwt.go:66-145]()

Sources: [object/token_jwt.go:28-145](), [object/token_standard_jwt.go:25-88]()

## Token Validation and Introspection

The system provides comprehensive token validation including signature verification and OAuth 2.0 introspection (RFC 7662).

### Token Introspection Flow

The introspection endpoint at `/api/login/oauth/introspect` (handled by `IntrospectToken` in the controller) validates tokens and returns metadata. [controllers/token.go:328-468]()

Title: OAuth Introspection Pipeline
```mermaid
graph TD
    Introspect["ApiController.IntrospectToken()"]
    Auth["ApiController.RequireSignedIn()"]
    Lookup["object.GetTokenByTokenValue()"]
    Verify["object.ParseJwtTokenByApplication()"]
    
    Introspect --> Auth
    Auth -- "Valid Client" --> Lookup
    Lookup -- "Token Found" --> Verify
    Verify -- "Valid Sig" --> Active["IntrospectionResponse{Active: true}"]
    Verify -- "Invalid/Expired" --> Inactive["IntrospectionResponse{Active: false}"]
```

The `IntrospectionResponse` struct defines the format of the introspection endpoint's response, including `active`, `scope`, `client_id`, `username`, `token_type`, `exp`, `iat`, `nbf`, `sub`, `aud`, `iss`, `jti`, and `cnf` (DPoP confirmation). [object/token_oauth_util.go:79-93]()

Sources: [controllers/token.go:328-468](), [object/token_oauth_util.go:79-93]()

### JWT Parsing and Certificates

JWTs are signed using certificates (`object.Cert`) associated with an application. Supported algorithms include:
- **RSA**: RS256, RS384, RS512 [object/token_jwt_key.go:30-84]()
- **ECDSA**: ES256, ES384, ES512 [object/token_jwt_key.go:86-140]()
- **RSA-PSS**: PS256, PS384, PS512 [object/token_jwt_key.go:142-199]()

Certificates can be managed via the UI, where they are defined with a `Scope` (e.g., "JWT") and `Type` (e.g., "x509"). [object/cert.go:33-34]()

Sources: [object/token_jwt_key.go:1-199](), [object/cert.go:27-48](), [object/token_standard_jwt.go:90-134]()

## Token Lifecycle Management

Tokens move through several states from issuance to expiration or manual revocation.

### Lifecycle Operations

- **Creation**: Handled during OAuth flows via `AddToken`, which automatically populates SHA256 hashes using `popularHashes`. [object/token.go:212-221]()
- **Revocation**: Can be performed via `DeleteToken` or by expiring a token manually. [object/token.go:223-229]()
- **User-Level Revocation**: `ExpireTokenByUser` invalidates all tokens for a specific user within an organization by setting `ExpiresIn` to 0. [object/token_logout.go:17-20]()
- **Usage Tracking**: Authorization codes are marked as used via `updateUsedByCode` to prevent replay attacks. [object/token.go:171-178]()
- **DPoP Binding**: Tokens can be bound to a client's public key using DPoP (RFC 9449), storing the JWK thumbprint in `DPoPJkt`. [object/token_oauth.go:118-132]()

### Expiration Logic

Tokens contain an `ExpiresIn` field. For JWTs, this is also encoded in the `RegisteredClaims`. The system validates this both at the database level and at the cryptographic level during parsing. [object/token_jwt.go:39](), [object/token_standard_jwt.go:38]()

### Token Cleanup

Casdoor includes a scheduled cleanup mechanism for expired tokens to maintain database hygiene and performance. The `CleanupTokens()` function is responsible for this process. [object/token_cleanup.go:55-135]()

Title: Token Cleanup Process
```mermaid
graph TD
    InitCleanupTokens["object.InitCleanupTokens()"] --> ScheduleCron["Schedule cron job (daily)"]
    InitCleanupTokens --> RunOnce["Run CleanupTokens() at startup"]
    
    ScheduleCron -- "Triggered" --> CleanupTokens["object.CleanupTokens()"]
    RunOnce --> CleanupTokens
    
    CleanupTokens --> GetOrgRetention["object.getOrgTokenRetentionIntervals()"]
    GetOrgRetention -- "Retention intervals" --> CalculateCutoff["Calculate cutoff time based on min retention"]
    
    CalculateCutoff --> QueryExpiredTokens["Query tokens older than cutoff in batches"]
    QueryExpiredTokens -- "Batch of tokens" --> FilterByOrgRetention["Filter tokens based on organization-specific retention"]
    FilterByOrgRetention -- "Expired tokens" --> DeleteTokens["Delete tokens from DB"]
    
    DeleteTokens -- "Loop until no more tokens" --> QueryExpiredTokens
```

The cleanup process:
1.  **Initialization**: `InitCleanupTokens()` is called at startup to schedule a daily cron job and run an initial cleanup. [object/token_cleanup.go:137-157]()
2.  **Retention Configuration**: `getOrgTokenRetentionIntervals()` retrieves the `token_retention_days` setting for each organization. If not set, a `defaultTokenRetentionDays` (30 days) is used. [object/token_cleanup.go:30-53]()
3.  **Batch Processing**: `CleanupTokens()` iterates through tokens in batches (`tokenCleanupBatchSize = 1000`) to avoid loading large datasets into memory. [object/token_cleanup.go:82-88]()
4.  **Expiration Check**: For each token, it checks if it's expired and if its expiry time plus the organization's retention interval is past the current time. [object/token_cleanup.go:98-112]()
5.  **Deletion**: Eligible tokens are deleted from the database. [object/token_cleanup.go:120-124]()

Sources: [object/token.go:1-240](), [object/token_oauth.go:1-151](), [object/token_logout.go:17-20](), [object/token_cleanup.go:1-157]()

---

# Page: OAuth Flows

# OAuth Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/redis.go](conf/redis.go)
- [controllers/token.go](controllers/token.go)
- [controllers/types.go](controllers/types.go)
- [controllers/wellknown_oidc_discovery.go](controllers/wellknown_oidc_discovery.go)
- [object/device_auth_store.go](object/device_auth_store.go)
- [object/token.go](object/token.go)
- [object/token_jwt.go](object/token_jwt.go)
- [object/token_oauth.go](object/token_oauth.go)
- [object/token_oauth_util.go](object/token_oauth_util.go)
- [object/token_standard_jwt.go](object/token_standard_jwt.go)
- [object/wellknown_oidc_discovery.go](object/wellknown_oidc_discovery.go)
- [routers/static_filter.go](routers/static_filter.go)
- [routers/theme_filter.go](routers/theme_filter.go)

</details>



This page documents the OAuth 2.0 flows supported by Casdoor, providing technical details about their implementation, data flow, and key code entities. Casdoor acts as an OAuth 2.0 Authorization Server, supporting various grant types to accommodate different application architectures.

## Introduction

Casdoor implements the OAuth 2.0 authorization framework (RFC 6749) and OpenID Connect (OIDC). The core logic for handling OAuth requests resides in `controllers/token.go`, while the business logic and data models are defined in `object/token.go`, `object/token_jwt.go`, and `object/token_oauth.go`.

## Supported OAuth Grant Types

Casdoor supports the following standard and extended grant types:

| Grant Type | `grant_type` Value | Best for |
|------------|-------------|----------|
| **Authorization Code** | `authorization_code` | Web applications with a secure backend. |
| **PKCE** | `authorization_code` (+ challenge) | Mobile apps and Single Page Applications (SPAs). |
| **Resource Owner Password** | `password` | Highly trusted first-party applications. |
| **Client Credentials** | `client_credentials` | Machine-to-machine (M2M) communication. |
| **Refresh Token** | `refresh_token` | Renewing expired access tokens without user interaction. |
| **Token Exchange** | `urn:ietf:params:oauth:grant-type:token-exchange` | Impersonation or delegation between services (RFC 8693). |
| **Device Flow** | `urn:ietf:params:oauth:grant-type:device_code` | Input-constrained devices (e.g., Smart TVs). |
| **JWT Bearer** | `urn:ietf:params:oauth:grant-type:jwt-bearer` | Using a JWT as an authorization grant. |

Sources: [controllers/token.go:162-194](), [object/token_oauth.go:84-107](), [controllers/types.go:17-37]().

## System Mapping: Request to Code Entities

The following diagram bridges the natural language flow of an OAuth request to the specific functions and controllers in the Casdoor codebase.

### OAuth Request Handling Pipeline

```mermaid
graph TD
    subgraph "API Entry Points (controllers/token.go)"
        TokenReq["POST /api/login/oauth/access_token"] -- "Calls" --> GetOAuthToken["ApiController.GetOAuthToken()"]
    end

    subgraph "Request Parsing (controllers/types.go)"
        GetOAuthToken -- "Unmarshals to" --> TokenRequest["TokenRequest struct"]
    end

    subgraph "Core Logic (object/token_oauth.go)"
        GetOAuthToken -- "Calls" --> GetOAuthTokenFunc["GetOAuthToken()"]
        
        GetOAuthTokenFunc -- "Grant: authorization_code" --> GetAuthCodeToken["GetAuthorizationCodeToken()"]
        GetOAuthTokenFunc -- "Grant: password" --> GetPasswordToken["GetPasswordToken()"]
        GetOAuthTokenFunc -- "Grant: client_credentials" --> GetClientCredentialsToken["GetClientCredentialsToken()"]
        GetOAuthTokenFunc -- "Grant: refresh_token" --> RefreshToken["RefreshToken()"]
        GetOAuthTokenFunc -- "Grant: token-exchange" --> TokenExchange["GetTokenExchangeToken()"]
        GetOAuthTokenFunc -- "Grant: device_code" --> MintImplicit["mintImplicitToken()"]
    end

    subgraph "Data Layer (object/token.go)"
        GetAuthCodeToken -- "Creates" --> TokenModel["Token struct"]
        TokenModel -- "Persist via XORM" --> AddToken["AddToken()"]
    end
```

Sources: [controllers/token.go:174-215](), [controllers/types.go:17-37](), [object/token_oauth.go:26-107](), [object/token.go:26-49]().

## Implementation Details

### 1. Authorization Code Flow & PKCE
This flow is initiated when a user is redirected back to the application with a `code`.
- **Validation**: Casdoor retrieves the token by code and checks if it exists [object/token_oauth.go:185-195]().
- **PKCE**: Supports Proof Key for Code Exchange (RFC 7636). The `code_challenge` is stored in the `Token` object [object/token.go:44-44](). During the token exchange, the `code_verifier` (sent in `TokenRequest`) is hashed and validated against the stored challenge using `pkceChallenge` [object/token_oauth.go:205-214](), [object/token_oauth_util.go:155-158]().
- **Code Usage**: Authorization codes are one-time use; the `CodeIsUsed` flag is set to `true` upon successful exchange to prevent replay attacks [object/token_oauth.go:134-136](), [object/token.go:45-45]().

### 2. Client Credentials Grant
Used for service-to-service authentication. The client provides its `client_id` and `client_secret` (either in the request body or via HTTP Basic Auth) [controllers/token.go:196-198]().
- **Implementation**: Handled by `GetClientCredentialsToken` which validates the client secret against the application configuration [object/token_oauth.go:89-90]().

### 3. Token Exchange (RFC 8693)
Casdoor supports exchanging a `subject_token` for a new token, typically used in microservices.
- **Parameters**: Requires `subject_token`, `subject_token_type`, and optionally `audience` in the request [controllers/types.go:33-35]().
- **Logic**: Handled by `GetTokenExchangeToken` within `GetOAuthToken` [object/token_oauth.go:99-100]().

### 4. Device Authorization Flow
For devices with limited input capabilities.
- **State Management**: Uses `DeviceAuthMap` (a `sync.Map` or Redis-backed store) to cache pending device authorizations [object/token_oauth_util.go:51-51](), [object/device_auth_store.go:31-39](). The `InitDeviceAuthStore` function initializes the store, potentially using Redis if configured [object/device_auth_store.go:43-61]().
- **Cleanup**: `InitCleanupDeviceAuthMap` runs a background goroutine to remove expired device codes [object/token_oauth_util.go:105-124]().
- **Polling**: The device polls the token endpoint using `grant_type=urn:ietf:params:oauth:grant-type:device_code` [object/token_oauth.go:95-98]().

Sources: [object/token_oauth_util.go:51-51](), [object/device_auth_store.go:31-39](), [object/device_auth_store.go:43-61](), [object/token_oauth_util.go:105-124](), [object/token_oauth.go:95-98]().

### 5. Client Assertions (RFC 7523)
Clients can authenticate using a JWT bearer assertion instead of a client secret.
- **Validation**: If `client_assertion_type` is `urn:ietf:params:oauth:client-assertion-type:jwt-bearer`, Casdoor calls `ValidateClientAssertion` [object/token_oauth.go:33-34]().

## Scope Expansion and Validation

Casdoor supports dynamic scope expansion. When a request includes scopes, the system validates them against the application's allowed scopes and can expand regex-based scopes.

```go
// From object/token_oauth_util.go:186
func IsScopeValidAndExpand(scope string, application *Application) (string, bool) {
    // Logic to match literal or regex scopes against application.Scopes
}
```

Sources: [object/token_oauth_util.go:186-233]().

## Data Flow: Token Issuance

This diagram illustrates the internal logic for generating and storing a token.

```mermaid
sequenceDiagram
    participant C as "controllers/token.go"
    participant O as "object/token_oauth.go"
    participant J as "object/token_jwt.go"
    participant T as "object/token.go"

    C->>O: GetOAuthToken(TokenRequest)
    O->>O: Validate Client & Grant Type
    O->>O: GetAuthorizationCodeToken / GetPasswordToken ...
    Note over O, J: Generates JWT using Claims struct
    O->>T: AddToken(token)
    T->>T: popularHashes() (SHA-256)
    T-->>O: affected > 0
    O-->>C: TokenWrapper{access_token, id_token, ...}
```

Sources: [controllers/token.go:174-232](), [object/token_oauth.go:26-151](), [object/token_jwt.go:28-40](), [object/token.go:180-187](), [object/token.go:212-221]().

## Token Storage and Hashing

To ensure security and performance, Casdoor stores hashes of tokens for lookup.
- **Token Struct**: Contains `AccessToken`, `RefreshToken`, and their corresponding hashes `AccessTokenHash`, `RefreshTokenHash` [object/token.go:36-39]().
- **Hashing**: Uses SHA-256 to generate hashes via `getTokenHash` [object/token.go:171-178]().
- **Lookup**: Tokens can be retrieved by their access token or refresh token value using these hashes [object/token.go:101-125]().

Sources: [object/token.go:36-39](), [object/token.go:171-178](), [object/token.go:101-125]().

## Advanced Security Features

### Resource Indicators (RFC 8707)
The `resource` parameter allows specifying target resource servers. Casdoor validates this as an absolute URI [object/token_oauth_util.go:136-152]().

### DPoP (RFC 9449)
Demonstrating Proof-of-Possession (DPoP) binds tokens to a client's private key.
- **Validation**: If a `dpopProof` is provided, it is validated via `ValidateDPoPProof` [object/token_oauth.go:118-120]().
- **Binding**: The JWK thumbprint (`jkt`) is stored in the `DPoPJkt` field of the `Token` object [object/token.go:48-48](), [object/token_oauth.go:128-128]().

Sources: [object/token_oauth.go:117-132](), [object/token.go:47-48](), [object/token_oauth_util.go:136-152]().

---

# Page: OIDC Implementation

# OIDC Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/oauth_dcr.go](controllers/oauth_dcr.go)
- [controllers/token.go](controllers/token.go)
- [controllers/types.go](controllers/types.go)
- [controllers/wellknown_oidc_discovery.go](controllers/wellknown_oidc_discovery.go)
- [object/oauth_dcr.go](object/oauth_dcr.go)
- [object/token.go](object/token.go)
- [object/token_jwt.go](object/token_jwt.go)
- [object/token_oauth.go](object/token_oauth.go)
- [object/token_oauth_util.go](object/token_oauth_util.go)
- [object/token_standard_jwt.go](object/token_standard_jwt.go)
- [object/wellknown_oidc_discovery.go](object/wellknown_oidc_discovery.go)
- [routers/static_filter.go](routers/static_filter.go)
- [routers/theme_filter.go](routers/theme_filter.go)

</details>



This document describes Casdoor's implementation of OpenID Connect (OIDC), focusing on core components: **OIDC Discovery**, **JWKS**, **Token Introspection**, **Dynamic Client Registration (DCR)**, and the **Userinfo** endpoint. These components enable client applications to automatically discover provider capabilities, verify token signatures, validate token status, and register themselves programmatically.

## Overview of OIDC Implementation

Casdoor implements a comprehensive OpenID Connect Provider system centered around discovery endpoints that advertise capabilities, JWKS endpoints for public key exposure, and introspection for status validation. The implementation follows standard OIDC specifications with support for various token formats and signing methods.

**OIDC Core Components Architecture**

```mermaid
flowchart TB
    subgraph "Core_OIDC_Implementation"
        discovery["GetOidcDiscovery()"]
        jwks["GetJsonWebKeySet()"]
        introspect["GetTokenByTokenValue()"]
        dcr["RegisterDynamicClient()"]
    end

    subgraph "Supporting_Components"
        endpoints["OidcDiscovery"]
        tokens["Token"]
        claims["Claims"]
        validation["ValidateDPoPProof()"]
    end

    subgraph "HTTP_Controllers"
        disc_ctrl["RootController.GetOidcDiscovery()"]
        jwks_ctrl["RootController.GetJwks()"]
        intro_ctrl["ApiController.GetOAuthToken()"]
        dcr_ctrl["ApiController.DynamicClientRegister()"]
    end

    subgraph "External_Interactions"
        client["Client_Application"]
        user["End_User"]
    end

    client --> disc_ctrl
    client --> jwks_ctrl
    client --> intro_ctrl
    client --> dcr_ctrl

    disc_ctrl --> discovery
    jwks_ctrl --> jwks
    intro_ctrl --> introspect
    dcr_ctrl --> dcr

    discovery --> endpoints
    introspect --> tokens
    tokens --> claims
    intro_ctrl --> validation
```

Sources: [object/wellknown_oidc_discovery.go:117-167](), [object/token_jwt.go:28-40](), [object/oauth_dcr.go:69-161](), [object/token_oauth.go:26-151]()

## OIDC Endpoints and Discovery

Casdoor provides OIDC discovery endpoints to allow client applications to automatically obtain configuration information. The standard `.well-known/openid-configuration` endpoint returns metadata required for OIDC interaction.

### Discovery Document

The discovery document is provided by the `GetOidcDiscovery` function [object/wellknown_oidc_discovery.go:117-167](). It provides:

- **Issuer**: The base URL of the provider. If an application name is provided, it generates an application-specific issuer [object/wellknown_oidc_discovery.go:121-130]().
- **Endpoints**: Authorization, Token, Userinfo, Device Authorization, Registration, and Introspection endpoints [object/wellknown_oidc_discovery.go:156-162]().
- **Supported Features**: Response types, grant types, signing algorithms, and scopes [object/wellknown_oidc_discovery.go:163-166]().

The `OidcDiscovery` struct [object/wellknown_oidc_discovery.go:30-53]() defines the schema for this metadata. The function dynamically constructs these URLs based on the request host, merging default scopes with application-specific custom scopes [object/wellknown_oidc_discovery.go:133-147]().

The `RootController.GetOidcDiscovery` [controllers/wellknown_oidc_discovery.go:29-33]() and `RootController.GetOidcDiscoveryByApplication` [controllers/wellknown_oidc_discovery.go:36-47]() methods expose this functionality via HTTP.

### JWKS Endpoint

The JSON Web Key Set (JWKS) endpoint provides public keys for token signature verification. Casdoor exposes this at `/.well-known/jwks` or application-specific paths like `/.well-known/:application/jwks` [object/wellknown_oidc_discovery.go:125-129]().

The `RootController.GetJwks` [controllers/wellknown_oidc_discovery.go:50-62]() and `RootController.GetJwksByApplication` [controllers/wellknown_oidc_discovery.go:64-79]() methods handle these requests.

### WebFinger Support

Casdoor supports the WebFinger protocol (RFC 7033). The `WebFinger` struct [object/wellknown_oidc_discovery.go:55-60]() and `WebFingerLink` [object/wellknown_oidc_discovery.go:62-65]() handle the discovery of the OIDC issuer for a given resource identifier. The `RootController.GetWebFinger` [controllers/wellknown_oidc_discovery.go:81-107]() and `RootController.GetWebFingerByApplication` [controllers/wellknown_oidc_discovery.go:110-139]() methods serve these requests.

Sources: [object/wellknown_oidc_discovery.go:30-167](), [controllers/wellknown_oidc_discovery.go:29-139]()

## Dynamic Client Registration (DCR)

Casdoor implements RFC 7591 for Dynamic Client Registration, allowing software statements to create new applications programmatically.

### DCR Flow and Logic

Registration is handled by the `DynamicClientRegister` controller [controllers/oauth_dcr.go:33-74](). The core logic resides in `RegisterDynamicClient` [object/oauth_dcr.go:69-188]().

1.  **Validation**: Checks if the organization exists and if `DcrPolicy` is enabled [object/oauth_dcr.go:71-88]().
2.  **Inheritance**: New clients inherit providers, sign-in methods, and branding from the organization's default application [object/oauth_dcr.go:131-142]().
3.  **Entity Creation**: Generates a new `Application` object with a unique name prefixed with `dcr_` [object/oauth_dcr.go:121-151](). It generates a `clientId` and `clientSecret` automatically [object/oauth_dcr.go:147-148]().
4.  **Response**: Returns the `DynamicClientRegistrationResponse` [object/oauth_dcr.go:41-60]() containing credentials and registration metadata [object/oauth_dcr.go:173-186]().

| Field | Description | Source |
| :--- | :--- | :--- |
| `client_name` | Human-readable name of the client | [object/oauth_dcr.go:26-26]() |
| `redirect_uris` | Array of allowed redirection URIs | [object/oauth_dcr.go:27-27]() |
| `grant_types` | OAuth grant types the client will use | [object/oauth_dcr.go:28-28]() |

Sources: [object/oauth_dcr.go:25-188](), [controllers/oauth_dcr.go:33-74]()

## Token Implementation and Introspection

### Token Structure and Claims

The `Token` struct [object/token.go:26-49]() stores the physical token data and its hashes [object/token.go:38-39](). For OIDC compliance, `ClaimsStandard` [object/token_standard_jwt.go:25-39]() is used to map user data to standard OIDC claims like `email_verified`, `phone_number`, and `address` [object/token_standard_jwt.go:49-88]().

```mermaid
classDiagram
    class Token {
        +Owner string
        +Name string
        +AccessToken string
        +RefreshToken string
        +AccessTokenHash string
        +RefreshTokenHash string
        +ExpiresIn int
        +Scope string
        +TokenType string
        +GrantType string
        +DPoPJkt string
    }
    class Claims {
        +User *User
        +TokenType string
        +Nonce string
        +Tag string
        +Scope string
        +Azp string
        +Provider string
        +SigninMethod string
        +jwt.RegisteredClaims
    }
    class IntrospectionResponse {
        +Active bool
        +Scope string
        +ClientId string
        +Username string
        +TokenType string
        +Exp int64
        +Iat int64
        +Nbf int64
        +Sub string
        +Aud []string
        +Iss string
        +Jti string
        +Cnf *DPoPConfirmation
    }
    class ClaimsStandard {
        +UserStandard *UserStandard
        +EmailVerified bool
        +PhoneNumber string
        +PhoneNumberVerified bool
        +Gender string
        +TokenType string
        +Nonce string
        +Scope string
        +Address OIDCAddress
        +Azp string
        +Provider string
        +jwt.RegisteredClaims
    }
    Token --> Claims : "Signed into"
    Claims ..> ClaimsStandard : "Converted via getStandardClaims()"
    Token ..> IntrospectionResponse : "Validated as"
```

Sources: [object/token.go:26-49](), [object/token_jwt.go:28-40](), [object/token_oauth_util.go:77-91](), [object/token_standard_jwt.go:25-88]()

### Token Introspection (RFC 7662)

The introspection endpoint allows resource servers to check the validity of a token. The logic relies on `GetTokenByTokenValue` [object/token.go:149-169]() which looks up tokens by their access or refresh token hashes [object/token.go:101-125](). The `IsUserActive` method [object/token.go:119-133]() checks if the user associated with the token is active (not forbidden or deleted).

The `IntrospectionResponse` [object/token_oauth_util.go:77-91]() includes:
- `active`: Boolean status indicating if the token is valid [object/token_oauth_util.go:78-78]().
- `scope`: Permissions associated with the token [object/token_oauth_util.go:79-79]().
- `cnf`: Confirmation claim for DPoP key binding (RFC 9449) [object/token_oauth_util.go:90-90]().

The `ApiController.GetOAuthToken` method [controllers/token.go:163-200]() handles the token endpoint, which can also perform introspection if the `grant_type` is `urn:ietf:params:oauth:grant-type:token-exchange` or if a `refresh_token` is provided.

Sources: [object/token.go:101-169](), [object/token_oauth_util.go:77-91](), [controllers/token.go:163-200]()

### Userinfo Endpoint

The Userinfo endpoint [object/wellknown_oidc_discovery.go:158]() returns claims about the authenticated user. Casdoor uses `getStandardClaims` [object/token_standard_jwt.go:49-88]() to populate standard OIDC fields such as `address`, `profile`, or `phone` if requested in the scope [object/token_standard_jwt.go:70-85]().

Sources: [object/token_standard_jwt.go:49-88](), [object/wellknown_oidc_discovery.go:158]()

## OIDC Scopes and Custom Claims

Casdoor supports standard scopes (`openid`, `email`, `profile`, `address`, `phone`, `offline_access`) [object/wellknown_oidc_discovery.go:133]().

### Scope Management

Custom scopes can be defined in the application configuration. These scopes are validated and expanded during the token issuance flow using `IsScopeValidAndExpand` [object/token_oauth_util.go:186-233](), which supports literal matches and regex-based scope expansion [object/token_oauth_util.go:211-232]().

### Resource Indicators (RFC 8707)

Casdoor supports the `resource` parameter to specify the target resource server. This is validated to be an absolute URI via `validateResourceURI` [object/token_oauth_util.go:136-152]() and stored within the `Token` object [object/token.go:47-47]().

Sources: [object/wellknown_oidc_discovery.go:133-147](), [object/token_oauth_util.go:186-233](), [object/token.go:47-47]()

---

# Page: Access Control

# Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/casbin_api.go](controllers/casbin_api.go)
- [controllers/enforcer.go](controllers/enforcer.go)
- [controllers/model.go](controllers/model.go)
- [controllers/permission.go](controllers/permission.go)
- [object/adapter_safe.go](object/adapter_safe.go)
- [object/enforcer.go](object/enforcer.go)
- [object/model.go](object/model.go)
- [object/permission.go](object/permission.go)
- [object/permission_enforcer.go](object/permission_enforcer.go)
- [object/role.go](object/role.go)
- [routers/authz_filter.go](routers/authz_filter.go)
- [routers/auto_signin_filter.go](routers/auto_signin_filter.go)
- [routers/base.go](routers/base.go)
- [routers/cors_filter.go](routers/cors_filter.go)

</details>



This document covers the authorization and access control system in Casdoor, which provides fine-grained permission management using Casbin as the underlying policy engine. The system implements Role-Based Access Control (RBAC) with support for hierarchical roles, resource-based permissions, and flexible policy models.

For information about user authentication and identity management, see [User Authentication System](#2). For token-based access control and OAuth flows, see [Token and OAuth System](#6).

## Core Architecture

The access control system is built around four main components that work together to provide comprehensive authorization capabilities:

```mermaid
graph TB
    subgraph "Access Control Core [object/]"
        Permission["Permission Struct<br/>object/permission.go"]
        Role["Role Struct<br/>object/role.go"]
        Model["Model Struct<br/>object/model.go"]
        Enforcer["Enforcer Struct<br/>object/enforcer.go"]
    end

    subgraph "Policy Engine [Casbin]"
        CasbinEnforcer["casbin.Enforcer"]
        CasbinModel["casbin.Model"]
        CasbinAdapter["xormadapter.Adapter"]
        PolicyTable["permission_rule table"]
    end

    subgraph "API Layer [controllers/]"
        EnforcerAPI["Enforcer API<br/>controllers/enforcer.go"]
        CasbinAPI["Casbin API<br/>controllers/casbin_api.go"]
    end

    Permission --> CasbinEnforcer
    Role --> Permission
    Model --> CasbinModel
    Enforcer --> CasbinEnforcer

    CasbinEnforcer --> CasbinAdapter
    CasbinAdapter --> PolicyTable
    CasbinModel --> CasbinEnforcer

    EnforcerAPI --> Enforcer
    CasbinAPI --> CasbinEnforcer
```

**Sources:** [object/permission.go:26-60](), [object/role.go:29-44](), [object/model.go:26-36](), [object/enforcer.go:27-40]()

The system operates on a multi-layered architecture where high-level permissions are translated into Casbin policies for enforcement. Each permission can specify users, roles, resources, actions, and domains, which are then converted into policy rules that Casbin can evaluate.

## Permission System

The `Permission` struct serves as the central entity for defining access control rules. It links subjects (users, groups, roles) to objects (resources) and actions:

```mermaid
graph TD
    subgraph "Permission Entity [object/permission.go]"
        PermissionEntity["Permission Struct"]

        subgraph "Subjects"
            Users["Users []string<br/>Direct user IDs"]
            Groups["Groups []string<br/>Group IDs"]
            Roles["Roles []string<br/>Role IDs"]
            SourceGroups["SourceGroups []string<br/>(runtime only)"]
            SourceRoles["SourceRoles []string<br/>(runtime only)"]
        end

        subgraph "Objects & Actions"
            Resources["Resources []string<br/>Protected resources"]
            Actions["Actions []string<br/>Allowed operations"]
            ResourceType["ResourceType string<br/>e.g., 'Application'"]
        end

        subgraph "Policy Configuration"
            Model["Model string<br/>Casbin model ID"]
            Adapter["Adapter string<br/>Storage adapter ID"]
            Effect["Effect string<br/>'allow' or 'deny'"]
            Domains["Domains []string<br/>Multi-tenant scopes"]
            IsEnabled["IsEnabled bool<br/>Active status"]
            ExpireTime["ExpireTime string<br/>RFC3339 timestamp"]
        end

        subgraph "Workflow & Metadata"
            Submitter["Submitter string"]
            Approver["Approver string"]
            ApproveTime["ApproveTime string"]
            State["State string"]
        end

    end

    PermissionEntity --> Users
    PermissionEntity --> Groups
    PermissionEntity --> Roles
    PermissionEntity --> SourceGroups
    PermissionEntity --> SourceRoles
    PermissionEntity --> Resources
    PermissionEntity --> Actions
    PermissionEntity --> ResourceType
    PermissionEntity --> Model
    PermissionEntity --> Adapter
    PermissionEntity --> Effect
    PermissionEntity --> Domains
    PermissionEntity --> IsEnabled
    PermissionEntity --> ExpireTime
    PermissionEntity --> Submitter
    PermissionEntity --> Approver
    PermissionEntity --> ApproveTime
    PermissionEntity --> State
```

**Sources:** [object/permission.go:26-60](), [object/permission_enforcer.go:124-152]()

### Permission Policy Generation

When a permission is created or updated via `AddPermission` or `UpdatePermission`, the system generates Casbin policies through the `getPolicies` function. These are then synchronized to the underlying storage using a Casbin Enforcer. The `UpdatePermission` function handles the removal of old policies and addition of new ones to ensure consistency. The `checkPermissionValid` and `checkPermissionModel` functions ensure that the permission's configuration, including its associated Casbin model, is valid before saving.

**For details, see [Permissions and Roles](#7.1)**.

**Sources:** [object/permission.go:113-137](), [object/permission.go:139-160](), [object/permission.go:162-202](), [object/permission_enforcer.go:124-152]()

## Role-Based Access Control (RBAC)

The role system supports hierarchical role relationships and group-based assignments. Roles are defined in `object/role.go` and can contain other roles, creating a directed graph of permissions.

| Role Property | Description | Usage |
|---------------|-------------|-------|
| `Users` | Direct user assignments | Individual user → role mapping |
| `Groups` | Group-based assignments | Group → role mapping |
| `Roles` | Sub-role relationships | Role hierarchy support (parent-child) |
| `Domains` | Multi-tenant isolation | Domain-scoped roles |
| `SourceGroups` | (runtime only) Indicates which groups granted this role | Used during role resolution for a user |

**Sources:** [object/role.go:29-44]()

### Role Hierarchy Resolution

The system resolves role hierarchies through recursive functions like `getRolesInRole` [object/permission_enforcer.go:195-238](). When a permission is assigned to a role, all users belonging to that role or its descendant roles inherit the permission. The `UpdateRole` function triggers a `roleChangeTrigger` [object/role.go:127-131]() that updates policies for all affected permissions.

**For details, see [Permissions and Roles](#7.1)**.

**Sources:** [object/role.go:95-149](), [object/role.go:233-257](), [object/permission_enforcer.go:195-238]()

## Policy Enforcement Engine

The enforcement process uses Casbin to evaluate access requests against stored policies. The `Enforcer` struct in `object/enforcer.go` manages the lifecycle of a `casbin.Enforcer` instance, including its `Model` and `Adapter`.

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant CasbinAPI as "controllers/casbin_api.go"
    participant GetInitEnf as "object.GetInitializedEnforcer()"
    participant EnforcerObj as "object.Enforcer"
    participant Casbin as "casbin.Enforcer"

    Client->>CasbinAPI: "POST /api/enforce<br/>[sub, obj, act]"
    CasbinAPI->>GetInitEnf: "enforcerId"
    GetInitEnf->>EnforcerObj: "InitEnforcer()"
    EnforcerObj->>Casbin: "casbin.NewEnforcer(model, adapter)"
    CasbinAPI->>Casbin: "Enforce(sub, obj, act)"
    Casbin-->>CasbinAPI: "true/false result"
    CasbinAPI-->>Client: "Authorization decision"
```

**Sources:** [controllers/casbin_api.go:36-170](), [object/enforcer.go:139-181](), [object/enforcer.go:183-196]()

### Enforcement Pipeline

Enforcement can be triggered via direct API calls or internal middleware like `AuthzFilter`. The system supports:
1.  **Single Enforcement**: Checking one request against a specific enforcer via `/api/enforce` [controllers/casbin_api.go:36-170]().
2.  **Batch Enforcement**: Evaluating multiple requests simultaneously via `/api/batch-enforce` [controllers/casbin_api.go:182-272]().
3.  **Internal Authz**: The `authz.IsAllowed` function is used by `AuthzFilter` [routers/authz_filter.go:30-31]() to check internal API permissions. The `AuthzFilter` determines the subject and object of the request using functions like `getSubject` [routers/authz_filter.go:109-121]() and `getObject` [routers/authz_filter.go:123-229]().

**For details, see [Authorization Enforcement](#7.2)**.

**Sources:** [routers/authz_filter.go:30-31](), [routers/authz_filter.go:109-121](), [routers/authz_filter.go:123-229](), [controllers/casbin_api.go:36-170](), [controllers/casbin_api.go:182-272]()

## Models and Adapters

### Casbin Models
The `Model` entity defines the authorization logic structure (e.g., RBAC) using Casbin's configuration syntax. The `ModelText` field contains the raw Casbin configuration. The `initModel` function [object/model.go:234-244]() parses this text into a `casbin.Model` object.

**Sources:** [object/model.go:26-36](), [object/model.go:234-244](), [object/permission_enforcer.go:96-122]()

### Adapters
Adapters handle the persistence of policy rules. Casdoor uses `xorm-adapter` [github.com/casdoor/xorm-adapter/v3]() to store rules in the database. The `setEnforcerAdapter` function [object/permission_enforcer.go:74-94]() allows dynamic selection of tables based on the `Adapter` name, defaulting to `permission_rule`. The `object.SafeAdapter` [object/adapter_safe.go:8-24]() wraps the `xormadapter.Adapter` to provide thread-safe operations.

**Sources:** [object/permission_enforcer.go:74-94](), [object/adapter_safe.go:8-24]()

## API Integration

The access control system exposes management and enforcement capabilities via the `ApiController`:

| Endpoint | Purpose | Code Reference |
|----------|---------|----------------|
| `/api/enforce` | Single authorization check | `controllers/casbin_api.go:Enforce` |
| `/api/batch-enforce` | Batch authorization checks | `controllers/casbin_api.go:BatchEnforce` |
| `/api/get-policies` | Retrieve Casbin rules | `controllers/enforcer.go:GetPolicies` |
| `/api/get-filtered-policies` | Retrieve filtered Casbin rules | `controllers/enforcer.go:GetFilteredPolicies` |
| `/api/update-policy` | Update a Casbin rule | `controllers/enforcer.go:UpdatePolicy` |
| `/api/get-enforcers` | List configured enforcers | `controllers/enforcer.go:GetEnforcers` |
| `/api/add-enforcer` | Add a new enforcer | `controllers/enforcer.go:AddEnforcer` |
| `/api/update-enforcer` | Update an existing enforcer | `controllers/enforcer.go:UpdateEnforcer` |
| `/api/delete-enforcer` | Delete an enforcer | `controllers/enforcer.go:DeleteEnforcer` |

**Sources:** [controllers/casbin_api.go:36-170](), [controllers/casbin_api.go:182-272](), [controllers/enforcer.go:34-68](), [controllers/enforcer.go:107-119](), [controllers/enforcer.go:129-137](), [controllers/enforcer.go:148-157](), [controllers/enforcer.go:167-199](), [controllers/enforcer.go:209-226]()

---

# Page: Permissions and Roles

# Permissions and Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/casbin_api.go](controllers/casbin_api.go)
- [controllers/enforcer.go](controllers/enforcer.go)
- [controllers/model.go](controllers/model.go)
- [controllers/permission.go](controllers/permission.go)
- [controllers/permission_upload.go](controllers/permission_upload.go)
- [controllers/role_upload.go](controllers/role_upload.go)
- [object/adapter_safe.go](object/adapter_safe.go)
- [object/enforcer.go](object/enforcer.go)
- [object/model.go](object/model.go)
- [object/permission.go](object/permission.go)
- [object/permission_enforcer.go](object/permission_enforcer.go)
- [object/permission_upload.go](object/permission_upload.go)
- [object/role.go](object/role.go)
- [object/role_upload.go](object/role_upload.go)
- [object/user_enforcer.go](object/user_enforcer.go)
- [object/user_upload.go](object/user_upload.go)
- [service/proxy.go](service/proxy.go)
- [xlsx/user_test.xlsx](xlsx/user_test.xlsx)

</details>



This document explains the permission and role management system in Casdoor, which provides fine-grained access control to resources through Casbin. It covers how permissions and roles are structured, how they interact, and how they are enforced in the system.

For information about the overall access control architecture, see [Access Control](#7), and for details on authorization enforcement mechanics, see [Authorization Enforcement](#7.2).

## Core Concepts

The Casdoor permission system is built on the following key components:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserNL["User wants access"]
        RoleNL["Assigned Job Function"]
        PermissionNL["Rule defining access"]
    end

    subgraph "Code Entity Space"
        User["object.User"]
        Role["object.Role"]
        Permission["object.Permission"]
        Model["object.Model"]
        Adapter["object.Adapter"]
        Enforcer["object.Enforcer"]
    end

    UserNL -.-> User
    RoleNL -.-> Role
    PermissionNL -.-> Permission

    User -- "belongs to" --> Role
    Role -- "aggregated in" --> Permission
    Permission -- "uses" --> Model
    Permission -- "stored via" --> Adapter
    Permission -- "evaluated by" --> Enforcer
```

Sources: [object/permission.go:26-50](), [object/role.go:27-40](), [object/enforcer.go:27-40]()

### Permissions
A permission defines what actions are allowed or denied on specific resources for users, groups, or roles. The `Permission` struct is the core entity that gets converted to Casbin policies for enforcement.

### Roles
A role aggregates users, groups, and sub-roles into a single entity. The `Role` struct supports hierarchical relationships and simplifies permission management through RBAC principles.

## Permission Structure

The `Permission` struct in `object/permission.go` contains these fields:

| Field | Type | Description |
|-------|------|-------------|
| `Owner` | `string` | Organization identifier (primary key) [object/permission.go:27]() |
| `Name` | `string` | Permission identifier (primary key) [object/permission.go:28]() |
| `Users` | `[]string` | User IDs this permission applies to [object/permission.go:33]() |
| `Groups` | `[]string` | Group IDs this permission applies to [object/permission.go:34]() |
| `Roles` | `[]string` | Role IDs this permission applies to [object/permission.go:35]() |
| `Domains` | `[]string` | Domain restrictions for multi-tenancy [object/permission.go:36]() |
| `Model` | `string` | Casbin model reference [object/permission.go:38]() |
| `Adapter` | `string` | Casbin adapter reference [object/permission.go:39]() |
| `ResourceType` | `string` | Type of protected resource (e.g., "Application") [object/permission.go:40]() |
| `Resources` | `[]string` | Specific resource identifiers [object/permission.go:41]() |
| `Actions` | `[]string` | Permitted/denied actions (e.g., "Read", "Write") [object/permission.go:42]() |
| `Effect` | `string` | Policy effect ("Allow" or "Deny") [object/permission.go:43]() |
| `State` | `string` | Workflow state ("Approved", "Pending") [object/permission.go:59]() |
| `ExpireTime` | `string` | Optional RFC3339 timestamp for automatic revocation [object/permission.go:51-55]() |

Sources: [object/permission.go:26-60]()

## Role Structure

The `Role` struct defines the RBAC role entity:

| Field | Type | Description |
|-------|------|-------------|
| `Owner` | `string` | Organization identifier [object/role.go:29]() |
| `Name` | `string` | Role identifier [object/role.go:30]() |
| `Users` | `[]string` | User IDs that belong to this role [object/role.go:35]() |
| `Groups` | `[]string` | Group IDs that belong to this role [object/role.go:36]() |
| `Roles` | `[]string` | Sub-role IDs (enables role hierarchy) [object/role.go:37]() |
| `IsEnabled` | `bool` | Role activation status [object/role.go:40]() |

Sources: [object/role.go:28-40]()

## Authorization Flow

The following diagram illustrates the data flow from an API request to a Casbin decision.

```mermaid
sequenceDiagram
    participant Client
    participant ApiController as "controllers.ApiController"
    participant PermObj as "object.Permission"
    participant PermEnforcer as "object.getPermissionEnforcer"
    participant Casbin as "casbin.Enforcer"
    
    Client->>ApiController: "POST /api/enforce?permissionId=..."
    ApiController->>PermObj: "GetPermission(permissionId)" [controllers/casbin_api.go:96]()
    ApiController->>PermEnforcer: "Enforce(permission, request)" [controllers/casbin_api.go:109]()
    PermEnforcer->>PermEnforcer: "setEnforcerModel(enforcer)" [object/permission_enforcer.go:39]()
    PermEnforcer->>PermEnforcer: "setEnforcerAdapter(enforcer)" [object/permission_enforcer.go:43]()
    PermEnforcer->>Casbin: "LoadFilteredPolicy(ptype='p')" [object/permission_enforcer.go:60]()
    PermEnforcer->>PermEnforcer: "loadRuntimeGroupingPolicies()" [object/permission_enforcer.go:66]()
    ApiController->>Casbin: "Enforce(request)" [controllers/casbin_api.go:109]()
    Casbin-->>Client: "Allow/Deny response"
```

Sources: [controllers/casbin_api.go:36-120](), [object/permission_enforcer.go:30-72](), [object/permission_enforcer.go:74-94](), [object/permission_enforcer.go:96-122]()

## Permission Enforcement with Casbin

Casdoor converts high-level Permission objects into Casbin policies at runtime.

### Policy Generation
The `getPolicies()` function converts permissions to Casbin rules:
- **Format**: `[subject, resource, action, effect, "", permissionId]` [object/permission_enforcer.go:145]().
- **Domain Support**: If domains exist, the format expands to `[subject, domain, resource, action, effect, permissionId]` [object/permission_enforcer.go:142]().

### Runtime Grouping
Unlike standard Casbin implementations that persist `g` rules, Casdoor often rebuilds grouping policies in memory via `loadRuntimeGroupingPolicies()` to ensure roles, users, and groups are always synchronized without redundant database writes [object/permission_enforcer.go:66]().

### Enforcer Management
The `Enforcer` struct in `object/enforcer.go` provides a wrapper around `casbin.Enforcer` [object/enforcer.go:39]().
- **Initialization**: `InitEnforcer()` loads the specific `Model` and `Adapter` defined for that enforcer [object/enforcer.go:139-181]().
- **Filtering**: `GetFilteredPolicies()` allows querying policies by specific fields like `ptype` or `fieldIndex` [object/enforcer.go:229-257]().

Sources: [object/permission_enforcer.go:30-152](), [object/enforcer.go:27-40](), [object/enforcer.go:139-181]()

## Role Hierarchy and Inheritance

Casdoor supports recursive role inheritance.

- **Recursive Resolution**: `getRolesInRole()` recursively traverses the role tree to find all effective roles for a user, using a `visited` map to prevent cycles [object/permission_enforcer.go:195-238]().
- **User Role Discovery**: `getRolesByUserInternal()` identifies all roles (including ancestors) associated with a user through direct assignment or group membership [object/role.go:233-257]().
- **Renaming Cascade**: When a role is renamed, `roleChangeTrigger()` updates all permissions and other roles that referenced the old name [object/role.go:281-332]().

Sources: [object/permission_enforcer.go:195-238](), [object/role.go:233-257](), [object/role.go:281-332]()

## Management UI and Bulk Operations

### Permission UI
The `PermissionListPage` (frontend component) provides tools for managing large sets of permissions:
- **XLSX Import**: Users can upload Excel files to batch create permissions via `UploadPermissions` [controllers/permission_upload.go]().
- **Template Generation**: `generateDownloadTemplate()` provides a standard format for imports.

### Role UI
The `RoleEditPage` (frontend component) manages role members:
- **Paginated Selection**: Uses `PaginateSelect` for efficient selection of Users, Groups, and Sub-roles.

### Backend Batching
Backend functions like `AddPermissionsInBatch` [object/permission.go:226-255]() and `AddRolesInBatch` [object/role.go:173-196]() use the batch size configured in `conf` to optimize database insertions. The `UploadPermissions` function [object/permission_upload.go:39-81]() handles the parsing of XLSX files and calls `AddPermissionsInBatch`. Similarly, `UploadUsers` [object/user_upload.go:78-164]() handles bulk user uploads, which can implicitly affect roles and groups.

Sources: [object/permission.go:226-255](), [object/role.go:173-196](), [object/permission_upload.go:39-81](), [object/user_upload.go:78-164]()

## API Endpoints for Access Control

### Authorization APIs
- `POST /api/enforce`: Evaluates a single request [controllers/casbin_api.go:36]().
- `POST /api/batch-enforce`: Evaluates multiple requests [controllers/casbin_api.go:184]().

### Policy Management APIs
- `GET /api/get-policies`: Retrieves rules for an enforcer [controllers/enforcer.go:167]().
- `POST /api/get-filtered-policies`: Advanced policy filtering [controllers/enforcer.go:209]().
- `POST /api/update-policy`: Modifies a specific rule [controllers/enforcer.go:236]() (not shown in provided files, but implied by API structure).

### Permission Management APIs
- `GET /api/get-permissions`: Retrieves permissions [controllers/permission.go:31]().
- `GET /api/get-permission`: Retrieves a single permission [controllers/permission.go:114]().
- `POST /api/add-permission`: Adds a new permission [controllers/permission.go:174]().
- `POST /api/update-permission`: Updates an existing permission [controllers/permission.go:134]().
- `POST /api/delete-permission`: Deletes a permission [controllers/permission.go:193]().
- `POST /api/update-permissions`: Updates multiple permissions in batch [controllers/permission.go:155]().

### Role Management APIs
- `GET /api/get-roles`: Retrieves roles [controllers/role.go:51]() (not shown in provided files, but implied by API structure).
- `GET /api/get-role`: Retrieves a single role [controllers/role.go:90]() (not shown in provided files, but implied by API structure).
- `POST /api/add-role`: Adds a new role [controllers/role.go:149]() (not shown in provided files, but implied by API structure).
- `POST /api/update-role`: Updates an existing role [controllers/role.go:95]() (not shown in provided files, but implied by API structure).
- `POST /api/delete-role`: Deletes a role [controllers/role.go:149]() (not shown in provided files, but implied by API structure).

Sources: [controllers/casbin_api.go:36-184](), [controllers/enforcer.go:167-236](), [controllers/permission.go:31-193]()

---

# Page: Authorization Enforcement

# Authorization Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/casbin_api.go](controllers/casbin_api.go)
- [controllers/casbin_cli_api.go](controllers/casbin_cli_api.go)
- [controllers/casbin_cli_api_cache.go](controllers/casbin_cli_api_cache.go)
- [controllers/cli_downloader.go](controllers/cli_downloader.go)
- [controllers/enforcer.go](controllers/enforcer.go)
- [controllers/model.go](controllers/model.go)
- [controllers/permission.go](controllers/permission.go)
- [object/adapter_safe.go](object/adapter_safe.go)
- [object/enforcer.go](object/enforcer.go)
- [object/model.go](object/model.go)
- [object/permission.go](object/permission.go)
- [object/permission_enforcer.go](object/permission_enforcer.go)
- [object/role.go](object/role.go)
- [routers/authz_filter.go](routers/authz_filter.go)
- [routers/auto_signin_filter.go](routers/auto_signin_filter.go)
- [routers/base.go](routers/base.go)
- [routers/cors_filter.go](routers/cors_filter.go)

</details>



This document covers Casdoor's authorization enforcement system, which intercepts API requests and applies access control policies to determine whether operations should be allowed or denied. The system uses Casbin for policy-based authorization and implements role-based access control (RBAC) with support for custom models and adapters.

## Overview

Casdoor's authorization enforcement is integrated into the Beego web framework via filters (middleware). It validates requests against a central Casbin enforcer and supports a "Demo Mode" with restricted write access.

## System Architecture

The authorization pipeline consists of several filters that process the request before it reaches the controller logic.

Title: Request Processing Pipeline
```mermaid
graph TB
    subgraph "Request Pipeline [routers/router.go]"
        REQ["HTTP Request"]
        SIGNIN["routers.AutoSigninFilter"] 
        AUTHZ["routers.ApiFilter"]
        CORS["routers.CorsFilter"]
        CTRL["controllers.ApiController"]
    end
    
    subgraph "Logic Space [authz/authz.go]"
        AZ["authz.IsAllowed"]
        CASBIN["casbin.Enforcer"]
    end
    
    subgraph "Code Entities"
        GET_SUB["routers.getSubject()"]
        GET_OBJ["routers.getObject()"]
        CLI_API["controllers.RunCasbinCommand()"]
    end
    
    REQ --> SIGNIN
    SIGNIN --> CORS
    CORS --> AUTHZ
    AUTHZ --> GET_SUB
    AUTHZ --> GET_OBJ
    AUTHZ --> AZ
    AZ --> CASBIN
    AZ --> CTRL
    CTRL --> CLI_API
```

Sources: [routers/router.go:45-48](), [routers/authz_filter.go:1-32](), [authz/authz.go:158-209](), [routers/auto_signin_filter.go:28-153](), [routers/cors_filter.go:45-114]()

## Authorization Middleware (ApiFilter)

The `ApiFilter` (registered in `routers/router.go`) is the primary enforcement point. It extracts the **Subject**, **Object**, and **Action** from the HTTP context to perform an authorization check.

### 1. Subject Extraction
The `getSubject` function identifies the requester [routers/authz_filter.go:109-121](). It first attempts to get the username from the session or via Client ID/Secret if provided in the request headers or query [routers/authz_filter.go:74-107]().
- **Anonymous**: If no user is identified, the subject is `anonymous/anonymous` [routers/authz_filter.go:111-113]().
- **Credential Identification**: The system can identify subjects via OAuth2 `clientId`/`clientSecret` [routers/base.go:121-160]() or via `accessKey`/`accessSecret` [routers/base.go:162-205]().

### 2. Object Extraction
The `getObject` function determines the target resource [routers/authz_filter.go:123-229]():
- **GET Requests**: Extracted from the `id`, `owner`, or `organization` query parameters [routers/authz_filter.go:136-181]().
- **POST/PUT Requests**: Extracted from the JSON request body. The filter unmarshals the body into an `Object` or `ObjectWithOrg` struct to find the owner and name [routers/authz_filter.go:205-228]().
- **Special Cases**: Specific logic exists for MCP (Model Context Protocol) paths [routers/authz_filter.go:128-130]() and resource deletions where paths are parsed for IDs [routers/authz_filter.go:198-203]().

### 3. Action Mapping
The HTTP method (GET, POST, etc.) is used as the action. The `getUrlPath` function (referenced in filters) normalizes paths to ensure consistent policy matching [routers/authz_filter.go:124-125]().

Sources: [routers/authz_filter.go:109-121](), [routers/authz_filter.go:123-229](), [routers/base.go:121-205]()

## Policy Enforcement Pipeline

The core logic resides in `authz.IsAllowed` [authz/authz.go:158](). It follows a hierarchical decision-making process:

| Step | Logic | Result |
| :--- | :--- | :--- |
| 1 | **MCP Check** | Allows basic MCP lifecycle methods (initialize, ping, tools/list) [authz/authz.go:159-165]() |
| 2 | **Demo Mode** | If `conf.IsDemoMode()` is true, restricts most POST/DELETE actions via `isAllowedInDemoMode` [authz/authz.go:167-171]() |
| 3 | **App User** | If `subOwner == "app"`, access is granted for internal service identifiers [authz/authz.go:173-175]() |
| 4 | **Global Admin** | Users with `user.IsGlobalAdmin()` bypass all further checks [authz/authz.go:187-189]() |
| 5 | **Organization Admin** | If `user.IsAdmin` and `subOwner == objOwner`, access is granted [authz/authz.go:191-193]() |
| 6 | **Casbin Enforce** | Calls `Enforcer.Enforce(subOwner, subName, method, urlPath, objOwner, objName)` [authz/authz.go:196]()

### Built-in API Enforcer
Casdoor initializes a built-in enforcer for its own API routes. This enforcer is initialized in `authz.InitApi()` [authz/authz.go:29-35](). It loads a comprehensive set of default policies (`ruleText`) that define public vs. protected endpoints [authz/authz.go:40-139]().

### Demo Mode Restrictions
When `IsDemoMode` is active, the `isAllowedInDemoMode` function prevents modification of system-critical data [authz/authz.go:211-218](). It allows standard login/logout and self-user updates but blocks administrative changes.

Sources: [authz/authz.go:29-156](), [authz/authz.go:158-209](), [authz/authz.go:211-218]()

## Casbin CLI API

Casdoor provides a specialized API to run Casbin commands directly. This is primarily used for testing models and policies in the UI.

### Implementation Detail
The `/api/run-casbin-command` endpoint [controllers/casbin_cli_api.go:170]() allows executing Casbin CLI commands.
- **Authorization**: Access to this API is restricted to administrators or when Casdoor is not in demo mode [controllers/casbin_cli_api.go:171-174]().
- **Language Support**: The CLI can be specified by `language` (e.g., "go", "java") [controllers/casbin_cli_api.go:181-185]().
- **Argument Handling**: Command arguments are passed as a JSON array in the `args` query parameter [controllers/casbin_cli_api.go:201-206]().
- **Temporary Files**: For model (`-m`) and policy (`-p`) arguments, the content is written to temporary files to avoid command-line length limits and then passed as file paths to the CLI executable [controllers/casbin_cli_api.go:134-160]().
- **Caching**: Results of CLI commands are cached to improve performance for repeated requests [controllers/casbin_cli_api.go:209-216]().
- **Cleanup**: Old temporary directories created by PyInstaller (e.g., `_MEIXXX` folders) are periodically cleaned up to prevent disk space accumulation [controllers/casbin_cli_api.go:47-81]().

Title: Casbin CLI API Flow
```mermaid
graph TD
    A[HTTP Request: /api/run-casbin-command] --> B{Is Admin or Not Demo Mode?}
    B -- No --> C[Deny: Unauthorized operation]
    B -- Yes --> D[Extract Language & Args]
    D --> E{Find CLI Executable (e.g., casbin-go-cli)}
    E -- Not Found --> F[Error: Executable not found]
    E -- Found --> G[Generate Cache Key]
    G --> H{Check Cache}
    H -- Cached --> I[Return Cached Result]
    H -- Not Cached --> J[Process Args: Create Temp Files for -m, -p]
    J --> K[Execute CLI Command (e.g., casbin-go-cli enforce -m /tmp/model.conf -p /tmp/policy.csv ...)]
    K --> L[Capture Output & Error]
    L --> M[Cache Result]
    M --> N[Return Result]
    J --> O[Clean up Temp Files]
```
Sources: [controllers/casbin_cli_api.go:170-174](), [controllers/casbin_cli_api.go:181-185](), [controllers/casbin_cli_api.go:201-206](), [controllers/casbin_cli_api.go:134-160](), [controllers/casbin_cli_api.go:209-216](), [controllers/casbin_cli_api.go:47-81]()

## Permission and Role Management

Authorization is backed by `Permission` and `Role` entities.

### Roles
Roles are containers for users, groups, and other roles (Role-in-Role) [object/role.go:28-40]().
- **Inheritance**: The system resolves role hierarchies using `getRolesInRole` [object/permission_enforcer.go:195-238]().
- **Triggers**: When a role is renamed, `roleChangeTrigger` updates all associated permissions and user/group mappings [object/role.go:281-289]().

### Permissions
Permissions link subjects (Users, Roles, Groups) to resources and actions [object/permission.go:26-50]().
- **Enforcer Generation**: `getPermissionEnforcer` dynamically constructs a Casbin enforcer based on the `Model` and `Adapter` specified in the Permission object [object/permission_enforcer.go:30-47]().
- **Policy Generation**: `getPolicies` converts the Permission struct's fields into raw Casbin policy strings (`p` rules) [object/permission_enforcer.go:124-152]().

Title: Casbin Permission Check Flow
```mermaid
graph TD
    USER_REQUEST["User Request"] --> CHECK_API_PERMISSION["object.CheckApiPermission()"]
    CHECK_API_PERMISSION --> GET_PERMISSION_ENFORCER["object.getPermissionEnforcer(permission)"]
    GET_PERMISSION_ENFORCER --> SET_ENFORCER_MODEL["permission.setEnforcerModel(enforcer)"]
    GET_PERMISSION_ENFORCER --> SET_ENFORCER_ADAPTER["permission.setEnforcerAdapter(enforcer)"]
    SET_ENFORCER_ADAPTER --> NEW_ADAPTER_BY_ENGINE_WITH_TABLE_NAME["xormadapter.NewAdapterByEngineWithTableName()"]
    GET_PERMISSION_ENFORCER --> LOAD_FILTERED_POLICY["enforcer.LoadFilteredPolicy(policyFilter)"]
    GET_PERMISSION_ENFORCER --> LOAD_RUNTIME_GROUPING_POLICIES["loadRuntimeGroupingPolicies(enforcer, p, permissionIDs...)"]
    CHECK_API_PERMISSION --> ENFORCE_CALL["enforcer.Enforce()"]
```
Sources: [object/permission.go:114-137](), [object/permission_enforcer.go:30-72](), [object/permission_enforcer.go:74-94](), [object/permission_enforcer.go:96-122]()

## Casbin Enforcer Management

Casdoor allows managing Casbin enforcers directly via the API. An `Enforcer` object in Casdoor represents a configured Casbin enforcer instance [object/enforcer.go:27-40]().

- **Enforcer Definition**: An `Enforcer` object specifies a `Model` and an `Adapter` [object/enforcer.go:35-36]().
- **Initialization**: The `InitEnforcer` method loads the specified model and adapter to create a `casbin.Enforcer` instance [object/enforcer.go:139-181]().
- **API Endpoints**:
    - `GetEnforcers`, `GetEnforcer`: Retrieve enforcer configurations [controllers/enforcer.go:34-67](), [controllers/enforcer.go:78-97]().
    - `UpdateEnforcer`, `AddEnforcer`, `DeleteEnforcer`: CRUD operations for enforcer configurations [controllers/enforcer.go:107-118](), [controllers/enforcer.go:128-137](), [controllers/enforcer.go:147-156]().
    - `GetPolicies`, `GetFilteredPolicies`: Retrieve policies associated with an enforcer, with filtering capabilities [controllers/enforcer.go:167-198](), [controllers/enforcer.go:209-225]().
    - `UpdatePolicy`, `AddPolicy`, `RemovePolicy`: Modify policies for a given enforcer [controllers/enforcer.go:228-232](), [controllers/enforcer.go:234-238](), [controllers/enforcer.go:240-244]().

### Casbin CLI API for Enforcers
The `/api/enforce` and `/api/batch-enforce` endpoints allow direct interaction with Casbin's enforcement logic [controllers/casbin_api.go:36](), [controllers/casbin_api.go:175]().
- **Single Enforcement**: `/api/enforce` takes a single request (subject, object, action) and returns a boolean indicating access [controllers/casbin_api.go:69-92]().
- **Batch Enforcement**: `/api/batch-enforce` takes an array of requests and returns an array of booleans [controllers/casbin_api.go:221-228]().
- **Targeting Enforcers**: These APIs can target a specific `permissionId`, `modelId`, `resourceId`, `enforcerId`, or `owner` to determine which policies to evaluate [controllers/casbin_api.go:37-41](), [controllers/casbin_api.go:185-188]().
- **ABAC Support**: The API supports Attribute-Based Access Control (ABAC) by allowing JSON objects in the request array, which are converted to anonymous structs for Casbin's ABAC functions [controllers/casbin_api.go:79-80](), [controllers/casbin_api.go:221-222]().

Sources: [object/enforcer.go:27-40](), [object/enforcer.go:139-181](), [controllers/enforcer.go:34-67](), [controllers/enforcer.go:78-97](), [controllers/enforcer.go:107-118](), [controllers/enforcer.go:128-137](), [controllers/enforcer.go:147-156](), [controllers/enforcer.go:167-198](), [controllers/enforcer.go:209-225](), [controllers/enforcer.go:228-232](), [controllers/enforcer.go:234-238](), [controllers/enforcer.go:240-244](), [controllers/casbin_api.go:36](), [controllers/casbin_api.go:175](), [controllers/casbin_api.go:69-92](), [controllers/casbin_api.go:221-228](), [controllers/casbin_api.go:37-41](), [controllers/casbin_api.go:185-188](), [controllers/casbin_api.go:79-80](), [controllers/casbin_api.go:221-222]()

---

# Page: Frontend System

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/package.json](web/package.json)
- [web/src/index.css](web/src/index.css)
- [web/src/locales/de/data.json](web/src/locales/de/data.json)
- [web/src/locales/en/data.json](web/src/locales/en/data.json)
- [web/src/locales/es/data.json](web/src/locales/es/data.json)
- [web/src/locales/fr/data.json](web/src/locales/fr/data.json)
- [web/src/locales/ja/data.json](web/src/locales/ja/data.json)
- [web/src/locales/pt/data.json](web/src/locales/pt/data.json)
- [web/src/locales/tr/data.json](web/src/locales/tr/data.json)
- [web/src/locales/vi/data.json](web/src/locales/vi/data.json)
- [web/src/locales/zh/data.json](web/src/locales/zh/data.json)
- [web/yarn.lock](web/yarn.lock)

</details>



The Frontend System is a comprehensive React-based single-page application (SPA) that serves as the primary interface for Casdoor. It is architected to handle two distinct use cases: end-user authentication flows (login, signup, MFA) and an administrative management dashboard for identity, access control, and system configuration.

This page provides a high-level overview of the frontend architecture and core services. Detailed technical documentation is available in the following child pages:
- **[UI Components](#8.1)** — Covers routing, the data-driven form engine, management pages, and the AI chat interface.
- **[Internationalization](#8.2)** — Details the i18next configuration and support for 20+ languages.
- **[Build System and Theming](#8.3)** — Explains the build pipeline (Vite for the new frontend, craco/webpack for `web-old/`) and the dynamic theming system (Radix UI/Tailwind CSS for `web/`, Ant Design for `web-old/`).

## System Architecture

The current frontend (`web/`) is a TypeScript/React/Vite application. It leverages Radix UI for accessible components and Tailwind CSS for styling. The legacy frontend (`web-old/`) is a JavaScript/React/CRA application using Ant Design. This page focuses on the `web/` frontend.

### Core Component Hierarchy

The following diagram maps the logical frontend structure to specific code entities within the `web/src` directory.

```mermaid
graph TD
    subgraph "React Application Root [web/src/main.tsx]"
        App["App Component<br/>(web/src/App.tsx)"]
        I18nextProvider["i18next Provider<br/>(Internationalization)"]
        BrowserRouter["React Router<br/>(BrowserRouter)"]
    end

    subgraph "Entry Pages (Public/Auth) [web/src/routes/]"
        LoginPage["LoginPage<br/>(web/src/routes/LoginPage.tsx)"]
        SignupPage["SignupPage<br/>(web/src/routes/SignupPage.tsx)"]
        ForgetPage["ForgetPage<br/>(web/src/routes/ForgetPage.tsx)"]
    end

    subgraph "Management Interface (Protected) [web/src/routes/]"
        Dashboard["Dashboard<br/>(web/src/routes/DashboardPage.tsx)"]
        ManagementPage["ManagementPage<br/>(web/src/routes/ManagementPage.tsx)"]
    end

    App --> I18nextProvider
    I18nextProvider --> BrowserRouter
    BrowserRouter --> EntryPage["EntryPage"]
    BrowserRouter --> ManagementPage
    
    EntryPage --> LoginPage
    EntryPage --> SignupPage
    EntryPage --> ForgetPage
    
    ManagementPage --> Dashboard
```
Sources: [web/package.json:59-63](), [web/src/locales/zh/data.json:1-7](), [web/src/locales/en/data.json:1-7](), [web/src/locales/de/data.json:1-7](), [web/src/locales/ja/data.json:1-7](), [web/src/locales/fr/data.json:1-7](), [web/src/locales/es/data.json:1-7](), [web/src/locales/vi/data.json:1-7](), [web/src/locales/pt/data.json:1-7]()

### Navigation and Routing Logic

The application uses `react-router-dom` to manage navigation. The `ManagementPage` component dynamically renders the sidebar and top navigation based on the user's permissions and the organization's configuration.

| Route Pattern | Component | Purpose |
|:---|:---|:---|
| `/login`, `/signup` | `LoginPage`, `SignupPage` | Public-facing authentication and registration. |
| `/forget` | `ForgetPage` | Password recovery and reset flow. |
| `/callback` | `AuthCallback` | Handles OAuth2/OIDC provider redirects. |
| `/`, `/users`, `/apps` | `ManagementPage` | Administrative dashboard and resource management. |

Sources: [web/package.json:63]()

## Global State and Authentication

Authentication state is managed globally and updated via API calls to the backend to retrieve the current session's `account` object.

### Authentication Lifecycle

The frontend relies on `AuthBackend` and `Setting` utilities to communicate with the Golang API.

```mermaid
sequenceDiagram
    participant Browser
    participant App as "App.tsx"
    participant AuthB as "AuthBackend.ts"
    participant Setting as "Setting.ts"

    Browser->>App: Initial Load
    App->>Setting: initServerUrl()
    App->>App: useEffect (on mount)
    App->>App: getAccount()
    App->>AuthB: getAccount()
    AuthB-->>App: {status: "ok", data: account}
    App->>App: setState({account: data})
    
    Note over App: Check MFA Requirements
    alt MFA Required (Setting.isRequiredEnableMfa)
        App->>Browser: navigate("/mfa/setup")
    else Authenticated
        App->>App: Render ManagementPage
    end
```
Sources: []()

## Theming and Localization

Casdoor supports dynamic branding where the UI adapts to the `ThemeData` of the specific Application or Organization being accessed.

- **Theming**: The `web/` frontend uses Tailwind CSS and Radix UI. Theming is primarily handled via CSS variables defined in [web/src/index.css:10-66]() for light mode and [web/src/index.css:72-126]() for dark mode. These variables control colors, borders, and other visual aspects. For details, see [Build System and Theming](#8.3).
- **Localization**: Support for 20+ languages is managed via `i18next`. The `web/src/locales/` directory contains JSON files for different languages, such as [web/src/locales/en/data.json]() and [web/src/locales/zh/data.json](). For details, see [Internationalization](#8.2).

| Feature | Code Entity | File |
|:---|:---|:---|
| CSS Variables (Light) | `--background`, `--primary`, etc. | [web/src/index.css:10-66]() |
| CSS Variables (Dark) | `--background`, `--primary`, etc. | [web/src/index.css:72-126]() |
| i18n Configuration | `i18next` | [web/package.json:55]() |
| English Locale Data | JSON keys | [web/src/locales/en/data.json:1-117]() |
| Chinese Locale Data | JSON keys | [web/src/locales/zh/data.json:1-170]() |

Sources: [web/src/index.css:10-66](), [web/src/index.css:72-126](), [web/package.json:55](), [web/src/locales/en/data.json:1-117](), [web/src/locales/zh/data.json:1-170]()

## Integration Features

### AI Assistant
The frontend integrates an AI assistant. The default endpoint is configured via `AiAssistantUrl`.

### Multi-Tenant Navigation
The sidebar in the management interface is dynamic. It reads `navItems` from the `Organization` object (or `userNavItems` for non-admins).

### Data-Driven Forms
Signup and login pages are partially driven by configuration. For example, the `SignupPage` renders form items based on the application's `signupItems` configuration, supporting various input types.

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/App.tsx](web/src/App.tsx)
- [web/src/components/common/CommandPalette.tsx](web/src/components/common/CommandPalette.tsx)
- [web/src/components/common/ConsoleDisabledPage.tsx](web/src/components/common/ConsoleDisabledPage.tsx)
- [web/src/components/common/ThemeToggle.tsx](web/src/components/common/ThemeToggle.tsx)
- [web/src/components/crud/ColumnMenu.tsx](web/src/components/crud/ColumnMenu.tsx)
- [web/src/components/crud/CrudListPage.tsx](web/src/components/crud/CrudListPage.tsx)
- [web/src/components/crud/DataTable.tsx](web/src/components/crud/DataTable.tsx)
- [web/src/components/crud/EditPageShell.tsx](web/src/components/crud/EditPageShell.tsx)
- [web/src/components/crud/FormRow.tsx](web/src/components/crud/FormRow.tsx)
- [web/src/components/crud/PageHeader.tsx](web/src/components/crud/PageHeader.tsx)
- [web/src/components/crud/RowActions.tsx](web/src/components/crud/RowActions.tsx)
- [web/src/components/crud/SimpleEditPage.tsx](web/src/components/crud/SimpleEditPage.tsx)
- [web/src/components/crud/types.ts](web/src/components/crud/types.ts)
- [web/src/components/layout/AppLayout.tsx](web/src/components/layout/AppLayout.tsx)
- [web/src/components/layout/Header.tsx](web/src/components/layout/Header.tsx)
- [web/src/components/layout/Sidebar.tsx](web/src/components/layout/Sidebar.tsx)
- [web/src/components/ui/sidebar.tsx](web/src/components/ui/sidebar.tsx)
- [web/src/hooks/use-logout.ts](web/src/hooks/use-logout.ts)
- [web/src/hooks/use-mobile.tsx](web/src/hooks/use-mobile.tsx)
- [web/src/pages/OrganizationEditPage.tsx](web/src/pages/OrganizationEditPage.tsx)
- [web/src/pages/UserEditPage.tsx](web/src/pages/UserEditPage.tsx)
- [web/src/pages/organization-defaults.ts](web/src/pages/organization-defaults.ts)

</details>



This document covers the React-based frontend user interface components and architecture in Casdoor. It focuses on the main application structure, routing, state management, the data-driven form engine, management page navigation, dashboard, and the AI chat interface. It covers both the new TypeScript/Radix UI component library (`web/src/components/`) and the legacy Ant Design components (`web-old/src/`).

## Application Architecture

The Casdoor frontend is a React single-page application that serves two primary interface modes: public entry pages for authentication flows and protected management pages for administrative functions. The application communicates with the backend API (Beego) which serves the static files and provides the RESTful API endpoints.

### Main Application Component

The core application logic resides in the `App` component in `web/src/App.tsx`, which manages global state including user authentication, theme configuration, and routing decisions. The component handles application initialization, user session management, and conditional rendering based on the current route.

```mermaid
graph TD
    App["App Component (web/src/App.tsx)"] --> Routes["React Router Routes"]
    Routes --> AppLayout["AppLayout (web/src/components/layout/AppLayout.tsx)"]
    Routes --> ConsoleDisabledPage["ConsoleDisabledPage (web/src/components/common/ConsoleDisabledPage.tsx)"]
    Routes --> AuthCallback["Auth.renderCallback (auth/Auth.tsx)"]
    Routes --> LoginPage["Auth.renderLoginPage (auth/Auth.tsx)"]
    Routes --> SignupPage["Auth.renderSignupPage (auth/Auth.tsx)"]
    Routes --> ResultPage["Auth.renderResultPage (auth/Auth.tsx)"]

    AppLayout --> Header["Header (web/src/components/layout/Header.tsx)"]
    AppLayout --> AppSidebar["AppSidebar (web/src/components/layout/Sidebar.tsx)"]
    AppLayout --> Outlet["<Outlet /> (Page Content)"]
    AppLayout --> Footer["PoweredBy (web/src/components/layout/PoweredBy.tsx)"]
```
The `App` component uses `react-router-dom` to define routes. The main application layout for authenticated users is provided by `AppLayout` [web/src/App.tsx:19-20](). If the organization has disabled the console, `ConsoleDisabledPage` is rendered [web/src/App.tsx:21-21](). Authentication-related pages like login, signup, and OAuth callbacks are handled by `Auth` utility functions [web/src/App.tsx:22-24]().

Sources: [web/src/App.tsx:15-24](), [web/src/components/layout/AppLayout.tsx:30-67](), [web/src/components/common/ConsoleDisabledPage.tsx:10-23]()

### Route Classification System

The application uses React Router's `Routes` and `Route` components to define the navigation structure. Specific paths are mapped to components, with dynamic parameters like `:organizationName` and `:userName` used for editing pages [web/src/App.tsx:34-111]().

```mermaid
graph LR
    Router["React Router (web/src/App.tsx)"] --> ConsoleRoutes["/ (AppLayout)"]
    ConsoleRoutes --> Dashboard["/ (Dashboard)"]
    ConsoleRoutes --> UserEdit["/account (UserEditPage)"]
    ConsoleRoutes --> OrgList["/organizations (OrganizationListPage)"]
    ConsoleRoutes --> OrgEdit["/organizations/:organizationName (OrganizationEditPage)"]
    ConsoleRoutes --> UserList["/users (UserListPage)"]
    ConsoleRoutes --> UserEditAdmin["/users/:organizationName/:userName (UserEditPage)"]
    Router --> AuthRoutes["Auth.render*Page"]
    AuthRoutes --> Login["/login/:organizationName"]
    AuthRoutes --> Signup["/signup/:organizationName"]
    AuthRoutes --> Callback["/callback"]
```

Sources: [web/src/App.tsx:34-111]()

## State Management

The new frontend leverages React Hooks for state management. The `useAccount` hook provides access to the current user's account details and an `accessToken` [web/src/hooks/use-account.ts](). The `useEditRecord` hook manages the state for editing individual records, including loading, saving, and handling access denials [web/src/hooks/use-edit-record.ts]().

| State Property | Purpose | Source File |
|---|---|---|
| `account` | Current user session and profile data | `useAccount` hook |
| `accessToken` | JWT access token for API authentication | `useAccount` hook |
| `record` | Data for the currently edited object (e.g., User, Organization) | `useEditRecord` hook |
| `loading` | Indicates if data is being fetched | `useEditRecord` hook |
| `denied` | Indicates if access to the page is unauthorized | `useEditRecord` hook |
| `mode` | Current page mode: "add", "edit", or "view" | `useEditRecord` hook |

Sources: [web/src/hooks/use-account.ts](), [web/src/hooks/use-edit-record.ts](), [web/src/pages/UserEditPage.tsx:81-84](), [web/src/pages/OrganizationEditPage.tsx:64-67]()

## UI Component Library

The new frontend (`web/src/`) primarily uses [Radix UI](https://www.radix-ui.com/) components styled with [Tailwind CSS](https://tailwindcss.com/). This provides a modern, accessible, and highly customizable UI.

### Radix UI Components
Many common UI elements are built using Radix primitives, such as:
- `Alert`: For displaying important messages [web/src/components/ui/alert.tsx]()
- `Avatar`: For user profile pictures [web/src/components/ui/avatar.tsx]()
- `Button`: Interactive buttons [web/src/components/ui/button.tsx]()
- `Input`: Text input fields [web/src/components/ui/input.tsx]()
- `Switch`: Toggle switches [web/src/components/ui/switch.tsx]()
- `Popover`: Floating panels for contextual content [web/src/components/ui/popover.tsx]()
- `Tabs`: Tabbed navigation [web/src/components/ui/tabs.tsx]()
- `Tooltip`: Hover tooltips [web/src/components/ui/tooltip.tsx]()
- `DropdownMenu`: Context menus and dropdowns [web/src/components/ui/dropdown-menu.tsx]()

These components are often wrapped with custom styling and functionality within `web/src/components/ui/`.

Sources: [web/src/pages/UserEditPage.tsx:6-14](), [web/src/pages/OrganizationEditPage.tsx:6-9](), [web/src/components/layout/Header.tsx:6-15]()

### Legacy Ant Design Components

The `web-old/src/` directory contains the legacy frontend, which uses [Ant Design](https://ant.design/) components. While new development focuses on Radix UI, the Ant Design components are still present in the older codebase.

## Data-Driven Form Engine

The Casdoor frontend utilizes a data-driven approach for generating forms, particularly for CRUD operations on various entities. This is primarily implemented through `SimpleEditPage` and `CrudListPage`.

### `SimpleEditPage`

The `SimpleEditPage` component (`web/src/components/crud/SimpleEditPage.tsx`) is a generic component for creating and editing records based on a declarative `fields` array. This array defines the type, label, validation rules, and rendering logic for each form field.

```mermaid
graph TD
    SimpleEditPage["SimpleEditPage (web/src/components/crud/SimpleEditPage.tsx)"] --> useEditRecord["useEditRecord (hook)"]
    SimpleEditPage --> FormGrid["FormGrid (web/src/components/crud/FormRow.tsx)"]
    SimpleEditPage --> FormRow["FormRow (web/src/components/crud/FormRow.tsx)"]
    SimpleEditPage --> FieldRender["renderField(field)"]

    FieldRender -->|type: "text"| Input["Input (web/src/components/ui/input.tsx)"]
    FieldRender -->|type: "switch"| Switch["Switch (web/src/components/ui/switch.tsx)"]
    FieldRender -->|type: "select"| SearchableSelect["SearchableSelect (web/src/components/common/SearchableSelect.tsx)"]
    FieldRender -->|type: "multiselect"| MultiSelect["MultiSelect (web/src/components/common/MultiSelect.tsx)"]
    FieldRender -->|type: "custom"| CustomRender["Custom Render Function"]

    SimpleEditPage -- "beforeSave(record)" --> submitEdit["submitEdit (lib/crud.ts)"]
    submitEdit -->|mode: "add"| addBackend["add(record)"]
    submitEdit -->|mode: "update"| updateBackend["update(record)"]
```
The `EditField` type defines the structure for each field, supporting various input types like `text`, `switch`, `select`, `multiselect`, `textarea`, `tags`, `code`, and `custom` [web/src/components/crud/SimpleEditPage.tsx:49-58](). The `renderField` function dynamically renders the appropriate UI component based on the `type` property of each `EditField` [web/src/components/crud/SimpleEditPage.tsx:173-279]().

The `FormRow` component (`web/src/components/crud/FormRow.tsx`) provides a consistent layout for labels, input fields, tooltips, and error messages. It supports a two-column grid layout via `formGridClass` for wider screens, improving readability for forms with many fields [web/src/components/crud/FormRow.tsx:37-40]().

Sources: [web/src/components/crud/SimpleEditPage.tsx:86-99](), [web/src/components/crud/SimpleEditPage.tsx:173-279](), [web/src/components/crud/FormRow.tsx:37-40](), [web/src/components/crud/FormRow.tsx:50-88]()

### `CrudListPage`

The `CrudListPage` component (`web/src/components/crud/CrudListPage.tsx`) provides a standardized interface for displaying lists of records with features like pagination, searching, filtering, and row actions. It uses the `DataTable` component for rendering the table structure.

```mermaid
graph TD
    CrudListPage["CrudListPage (web/src/components/crud/CrudListPage.tsx)"] --> useTableData["useTableData (hook)"]
    CrudListPage --> PageHeader["PageHeader (web/src/components/crud/PageHeader.tsx)"]
    CrudListPage --> DataTable["DataTable (web/src/components/crud/DataTable.tsx)"]
    CrudListPage --> ColumnMenu["ColumnMenu (web/src/components/crud/ColumnMenu.tsx)"]

    DataTable --> Table["Table (web/src/components/ui/table.tsx)"]
    DataTable --> ColumnSearch["ColumnSearch (web/src/components/crud/DataTable.tsx)"]
    DataTable --> ColumnFilter["ColumnFilter (web/src/components/crud/DataTable.tsx)"]
    DataTable --> RowActions["RowActions (web/src/components/crud/RowActions.tsx)"]

    CrudListPage -- "newRecord()" --> handleAdd["handleAdd()"]
    CrudListPage -- "remove(record)" --> handleDelete["handleDelete()"]
    CrudListPage -- "editUrl(record)" --> navigate["navigate()"]
```
The `CrudListPage` takes `columns` as a prop, which is an array of `ColumnDef` objects defining how each column should be rendered, sorted, and filtered [web/src/components/crud/CrudListPage.tsx:21-21](). It integrates with `useTableData` to manage data fetching, pagination, and sorting [web/src/components/crud/CrudListPage.tsx:98-98](). The `DataTable` component provides column search and filter functionalities, including `ColumnSearch` for text input and `ColumnFilter` for predefined options [web/src/components/crud/DataTable.tsx:63-139](), [web/src/components/crud/DataTable.tsx:147-201]().

Sources: [web/src/components/crud/CrudListPage.tsx:21-21](), [web/src/components/crud/CrudListPage.tsx:98-98](), [web/src/components/crud/DataTable.tsx:63-139](), [web/src/components/crud/DataTable.tsx:147-201]()

## Management Page Navigation

The `AppLayout` component (`web/src/components/layout/AppLayout.tsx`) provides the overall structure for the management console, including the header and sidebar.

### Header
The `Header` component (`web/src/components/layout/Header.tsx`) contains:
- A `SidebarTrigger` to toggle the sidebar [web/src/components/layout/Header.tsx:66-66]().
- A `BreadcrumbBar` for navigation context [web/src/components/layout/Header.tsx:67-67]().
- User-related actions like `OrganizationSelect`, `LanguageSelect`, `ThemeToggle`, `AiAssistant`, and a user dropdown menu for account settings and logout [web/src/components/layout/Header.tsx:71-125]().
- The `useLogout` hook handles the logout process, redirecting the user appropriately after invalidating the session [web/src/hooks/use-logout.ts:8-30]().

Sources: [web/src/components/layout/Header.tsx:64-128](), [web/src/hooks/use-logout.ts:8-30]()

### Sidebar
The `AppSidebar` component (`web/src/components/layout/Sidebar.tsx`) renders the main navigation menu. It uses `SidebarProvider` to manage its open/closed state, which is persisted via a cookie [web/src/components/layout/AppLayout.tsx:47-47](), [web/src/components/ui/sidebar.tsx](). The sidebar dynamically generates menu items based on the user's permissions and the application's configuration.

Sources: [web/src/components/layout/Sidebar.tsx](), [web/src/components/layout/AppLayout.tsx:47-47](), [web/src/components/ui/sidebar.tsx]()

## Dashboard and Statistics

The Dashboard (`web/src/pages/Dashboard.tsx`) provides a visual overview of the system's entities. It fetches data from the `/api/get-dashboard` endpoint, which aggregates counts for organizations, users, applications, and other resources.

### Dashboard Implementation
- **Frontend**: `web/src/pages/Dashboard.tsx` renders these statistics using `echarts`. It defines `CHART_COLORS` and helper functions like `buildTrendOption` and `buildProviderOption` to configure the charts.
- **Data Fetching**: The dashboard data is fetched using `DashboardBackend.getDashboard()` which interacts with the backend API.

Sources: [web/src/pages/Dashboard.tsx]()

## AI Chat Interface

Casdoor integrates an AI Assistant directly into the UI.
- **UI Component**: The `AiAssistant` component (`web/src/components/common/AiAssistant.tsx`) is rendered in the `Header` [web/src/components/layout/Header.tsx:84-84]().
- **Function**: It provides an interactive chat interface for AI assistance within the console.

Sources: [web/src/components/common/AiAssistant.tsx](), [web/src/components/layout/Header.tsx:84-84]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [i18n/generate.go](i18n/generate.go)
- [i18n/generate_test.go](i18n/generate_test.go)
- [i18n/locales/de/data.json](i18n/locales/de/data.json)
- [i18n/locales/en/data.json](i18n/locales/en/data.json)
- [i18n/locales/es/data.json](i18n/locales/es/data.json)
- [i18n/locales/fr/data.json](i18n/locales/fr/data.json)
- [i18n/locales/ja/data.json](i18n/locales/ja/data.json)
- [i18n/locales/pl/data.json](i18n/locales/pl/data.json)
- [i18n/locales/pt/data.json](i18n/locales/pt/data.json)
- [i18n/locales/tr/data.json](i18n/locales/tr/data.json)
- [i18n/locales/uk/data.json](i18n/locales/uk/data.json)
- [i18n/locales/vi/data.json](i18n/locales/vi/data.json)
- [i18n/locales/zh/data.json](i18n/locales/zh/data.json)
- [i18n/util.go](i18n/util.go)
- [init_data.json.template](init_data.json.template)
- [object/init.go](object/init.go)
- [web/src/locales/de/data.json](web/src/locales/de/data.json)
- [web/src/locales/en/data.json](web/src/locales/en/data.json)
- [web/src/locales/es/data.json](web/src/locales/es/data.json)
- [web/src/locales/fr/data.json](web/src/locales/fr/data.json)
- [web/src/locales/ja/data.json](web/src/locales/ja/data.json)
- [web/src/locales/pl/data.json](web/src/locales/pl/data.json)
- [web/src/locales/pt/data.json](web/src/locales/pt/data.json)
- [web/src/locales/tr/data.json](web/src/locales/tr/data.json)
- [web/src/locales/uk/data.json](web/src/locales/uk/data.json)
- [web/src/locales/vi/data.json](web/src/locales/vi/data.json)
- [web/src/locales/zh/data.json](web/src/locales/zh/data.json)

</details>



The internationalization (i18n) system provides multi-language support for Casdoor's React-based web frontend, currently supporting over 20 languages. It manages translation strings for the user interface, enabling users to interact with Casdoor in their preferred language. The system handles all user-facing text, including navigation menus, form labels, tooltips, and error messages.

For information about the overall frontend system architecture, see [UI Components](8.1). For details about the build system that processes these translation files, see [Build System and Theming](8.3).

## i18n System Architecture

Casdoor utilizes `i18next` and `react-i18next` to manage translations. The system is designed around a file-based storage strategy where translations are organized by language codes and functional namespaces.

### i18n Data Flow Diagram
```mermaid
graph TD
    subgraph "Natural Language Space (JSON Assets)"
        en_json["web/src/locales/en/data.json"]
        zh_json["web/src/locales/zh/data.json"]
        fr_json["web/src/locales/fr/data.json"]
        de_json["web/src/locales/de/data.json"]
        es_json["web/src/locales/es/data.json"]
        ja_json["web/src/locales/ja/data.json"]
        vi_json["web/src/locales/vi/data.json"]
        pt_json["web/src/locales/pt/data.json"]
        tr_json["web/src/locales/tr/data.json"]
        uk_json["web/src/locales/uk/data.json"]
        pl_json["web/src/locales/pl/data.json"]
    end

    subgraph "Code Entity Space (React/i18next)"
        i18n_init["web/src/i18n.js"]
        useTranslation["react-i18next::useTranslation()"]
        LanguageSelect["web/src/LanguageSelect.js"]
    end

    en_json --> i18n_init
    zh_json --> i18n_init
    fr_json --> i18n_init
    de_json --> i18n_init
    es_json --> i18n_init
    ja_json --> i18n_init
    vi_json --> i18n_init
    pt_json --> i18n_init
    tr_json --> i18n_init
    uk_json --> i18n_init
    pl_json --> i18n_init

    i18n_init --> useTranslation
    LanguageSelect --> i18n_init
```
**Diagram: i18n Data Flow**

Sources: [web/src/i18n.js:1-30](), [web/src/locales/en/data.json:1-10](), [web/src/locales/zh/data.json:1-10](), [web/src/locales/de/data.json:1-10](), [web/src/locales/ja/data.json:1-10](), [web/src/locales/fr/data.json:1-10](), [web/src/locales/es/data.json:1-10](), [web/src/locales/vi/data.json:1-10](), [web/src/locales/pt/data.json:1-10](), [web/src/locales/tr/data.json:1-10](), [web/src/locales/uk/data.json:1-10]()

## Translation File Structure

Translations are stored as JSON files organized by ISO language codes. Each language directory contains a `data.json` file. Casdoor initializes with a broad set of supported languages defined in the backend's built-in organization settings.

### Supported Languages and Initialization
The `built-in` organization is initialized with a default set of supported languages including `en`, `es`, `fr`, `de`, `ja`, `zh`, `vi`, `pt`, `tr`, `pl`, and `uk` [init_data.json.template:48-59]().

| Language Code | Language | Frontend Data Path |
|---------------|----------|--------------------|
| `en` | English | `web/src/locales/en/data.json` |
| `zh` | Chinese | `web/src/locales/zh/data.json` |
| `de` | German | `web/src/locales/de/data.json` |
| `ja` | Japanese | `web/src/locales/ja/data.json` |
| `fr` | French | `web/src/locales/fr/data.json` |
| `es` | Spanish | `web/src/locales/es/data.json` |
| `vi` | Vietnamese | `web/src/locales/vi/data.json` |
| `pt` | Portuguese | `web/src/locales/pt/data.json` |
| `tr` | Turkish | `web/src/locales/tr/data.json` |
| `uk` | Ukrainian | `web/src/locales/uk/data.json` |
| `pl` | Polish | `web/src/locales/pl/data.json` |

Sources: [init_data.json.template:48-59](), [web/src/locales/en/data.json:1-5](), [web/src/locales/zh/data.json:1-5](), [web/src/locales/de/data.json:1-5](), [web/src/locales/ja/data.json:1-5](), [web/src/locales/fr/data.json:1-5](), [web/src/locales/es/data.json:1-5](), [web/src/locales/vi/data.json:1-5](), [web/src/locales/pt/data.json:1-5](), [web/src/locales/tr/data.json:1-5](), [web/src/locales/uk/data.json:1-5]()

## Translation Key Organization

Translation keys are organized hierarchically. This structure mirrors the application's resource model (Organizations, Applications, Users, etc.).

### Hierarchical Key Mapping
```mermaid
classDiagram
    class TranslationFile {
        +Object account
        +Object adapter
        +Object agent
        +Object application
        +Object cert
        +Object organization
        +Object user
        +Object provider
        +Object role
        +Object permission
        +Object product
        +Object plan
        +Object subscription
        +Object payment
        +Object record
        +Object webhook
        +Object model
        +Object enforcer
        +Object syncer
        +Object token
        +Object session
        +Object mfa
        +Object consent
        +Object group
        +Object price
        +Object resource
        +Object message
        +Object common
        +Object error
        +Object info
        +Object success
        +Object warning
        +Object welcome
        +Object home
        +Object login
        +Object signup
        +Object forgotPassword
        +Object resetPassword
        +Object profile
        +Object setting
        +Object dashboard
        +Object notification
        +Object email
        +Object sms
        +Object captcha
        +Object theme
        +Object language
        +Object country
        +Object region
        +Object timezone
        +Object currency
        +Object date
        +Object time
        +Object number
        +Object boolean
        +Object array
        +Object object
        +Object string
        +Object integer
        +Object float
        +Object url
        +Object path
        +Object file
        +Object image
        +Object video
        +Object audio
        +Object document
        +Object font
        +Object icon
        +Object color
        +Object size
        +Object weight
        +Object style
        +Object align
        +Object direction
        +Object position
        +Object display
        +Object visibility
        +Object overflow
        +Object zIndex
        +Object boxShadow
        +Object textShadow
        +Object borderRadius
        +Object borderWidth
        +Object borderColor
        +Object background
        +Object foreground
        +Object primary
        +Object secondary
        +Object accent
        +Object neutral
        +Object base
        +Object infoColor
        +Object successColor
        +Object warningColor
        +Object errorColor
    }
    class ApplicationKeys {
        +String "Edit Application"
        +String "Redirect URLs"
        +String "Redirect URLs - Tooltip"
        +String "SAML metadata"
        +String "Auto signin"
        +String "Auto signin - Tooltip"
        +String "Backchannel logout URL"
        +String "Backchannel logout URL - Tooltip"
        +String "Client cert"
        +String "Client cert - Tooltip"
        +String "Code resend timeout"
        +String "Code resend timeout - Tooltip"
        +String "Cookie expire"
        +String "Cookie expire - Tooltip"
        +String "Custom CSS"
        +String "Custom CSS - Edit"
        +String "Custom CSS - Tooltip"
        +String "Custom CSS Mobile"
        +String "Custom CSS Mobile - Edit"
        +String "Custom CSS Mobile - Tooltip"
        +String "Disable SAML attributes"
        +String "Disable SAML attributes - Tooltip"
        +String "Disable signin"
        +String "Disable signin - Tooltip"
        +String "Enable Email linking"
        +String "Enable Email linking - Tooltip"
        +String "Enable SAML C14N10"
        +String "Enable SAML C14N10 - Tooltip"
        +String "Enable SAML POST binding"
        +String "Enable SAML POST binding - Tooltip"
        +String "Enable SAML assertion signature"
        +String "Enable SAML assertion signature - Tooltip"
        +String "Enable SAML compression"
        +String "Enable SAML compression - Tooltip"
        +String "Enable exclusive signin"
        +String "Enable exclusive signin - Tooltip"
        +String "Enable guest signin"
        +String "Enable guest signin - Tooltip"
        +String "Enable signin session - Tooltip"
        +String "Enable signup"
        +String "Enable signup - Tooltip"
        +String "Failed signin frozen time"
        +String "Failed signin frozen time - Tooltip"
        +String "Failed signin limit"
        +String "Failed signin limit - Tooltip"
        +String "Footer HTML"
        +String "Footer HTML - Edit"
        +String "Footer HTML - Tooltip"
        +String "Form position"
        +String "Form position - Tooltip"
        +String "Grant types"
        +String "Grant types - Tooltip"
        +String "Header HTML"
        +String "Header HTML - Edit"
        +String "Header HTML - Tooltip"
        +String "MFA remember time"
        +String "MFA remember time - Tooltip"
        +String "Menu mode"
        +String "Menu mode - Tooltip"
        +String "Org choice mode"
        +String "Org choice mode - Tooltip"
        +String "Other domains"
        +String "Other domains - Tooltip"
        +String "Page HTML"
        +String "Page HTML - Edit"
        +String "Page HTML - Tooltip"
        +String "Refresh token expire"
        +String "Refresh token expire - Tooltip"
        +String "SAML C14N10 prefix"
        +String "SAML C14N10 prefix - Tooltip"
        +String "SAML hash algorithm"
        +String "SAML hash algorithm - Tooltip"
        +String "SSL cert"
        +String "SSL cert - Tooltip"
        +String "Side panel HTML"
        +String "Side panel HTML - Edit"
        +String "Side panel HTML - Tooltip"
    }
    class OrganizationKeys {
        +String "Edit Organization"
        +String "Password type"
        +String "Password options"
        +String "Password options - Tooltip"
        +String "Country codes"
        +String "Country codes - Tooltip"
        +String "Default avatar"
        +String "Default avatar - Tooltip"
        +String "Default token format"
        +String "Default token format - Tooltip"
        +String "User types"
        +String "User types - Tooltip"
        +String "Tags"
        +String "Tags - Tooltip"
        +String "Languages"
        +String "Languages - Tooltip"
        +String "Master password"
        +String "Master password - Tooltip"
        +String "Default password"
        +String "Default password - Tooltip"
        +String "Init score"
        +String "Init score - Tooltip"
        +String "Enable soft deletion"
        +String "Enable soft deletion - Tooltip"
        +String "Is profile public"
        +String "Is profile public - Tooltip"
        +String "Disable signin"
        +String "Disable signin - Tooltip"
        +String "Account items"
        +String "Account items - Tooltip"
    }
    TranslationFile *-- ApplicationKeys
    TranslationFile *-- OrganizationKeys
```
**Diagram: Hierarchical Translation Key Structure**

### Key Categories and Tooltips
The system distinguishes between labels and help text using a `- Tooltip` suffix. This allows the UI to automatically associate a form label with its corresponding help message.

- **Labels**: Direct UI text, e.g., `"Auto signin": "Auto signin"` [web/src/locales/en/data.json:30-30]().
- **Tooltips**: Explanatory text, e.g., `"Auto signin - Tooltip": "When a logged-in session exists..."` [web/src/locales/en/data.json:31-31]().
- **Protocol Specifics**: Keys also cover protocol-specific settings like SAML hashing [web/src/locales/en/data.json:154-155]() or OAuth grant types [web/src/locales/en/data.json:102-103]()

Sources: [web/src/locales/en/data.json:30-31](), [web/src/locales/zh/data.json:30-31](), [web/src/locales/de/data.json:30-31](), [web/src/locales/ja/data.json:154-155](), [web/src/locales/en/data.json:102-103]()

## Dynamic Locale Loading and Management

The frontend determines the active locale based on the user's settings or organization defaults.

1.  **Initialization**: The `i18next` library is configured in `web/src/i18n.js` to load the appropriate `data.json` based on the detected or selected language.
2.  **Organization Defaults**: Organizations define their supported languages in the `Languages` field during initialization [init_data.json.template:48-59]().
3.  **User Preference**: Users can set their preferred language, which is stored in the `Language` field of the `User` object [object/init.go:78-78]().

### Account Items Visibility
The visibility and modifiability of the "Language" field for users is controlled by `AccountItem` rules defined during organization initialization [object/init.go:78-78](). By default, it is visible to the public and modifiable by the user themselves (`Self`) [object/init.go:78-78](), [init_data.json.template:93-93]().

Sources: [object/init.go:78-78](), [init_data.json.template:48-59](), [web/src/i18n.js:1-30](), [init_data.json.template:93-93]()

## Toolchain and Synchronization

Casdoor uses an automated toolchain to maintain translations across its supported languages.

### Crowdin Integration
The project utilizes Crowdin for collaborative translation. Local JSON files are synchronized with the Crowdin platform to allow community contributions.

### Key Generation Toolchain
The `i18n` directory in the repository contains Go tools for managing translation keys:
-   **`i18n/generate.go`**: Responsible for scanning the codebase and generating/updating the translation key templates [i18n/generate.go:1-20]().
-   **`i18n/util.go`**: Contains utility functions used by the translation generation scripts [i18n/util.go:1-20]().
-   **`i18n/generate_test.go`**: Provides unit tests for the key generation logic to ensure no keys are orphaned or duplicated during the process [i18n/generate_test.go:1-20]().

Sources: [i18n/generate.go:1-20](), [i18n/util.go:1-20](), [i18n/generate_test.go:1-20]()

---

# Page: Build System and Theming

# Build System and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [Dockerfile](Dockerfile)
- [build.sh](build.sh)
- [conf/conf.go](conf/conf.go)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [web/crowdin.yml](web/crowdin.yml)
- [web/mv.js](web/mv.js)
- [web/package.json](web/package.json)
- [web/src/components/auth/SendCodeInput.tsx](web/src/components/auth/SendCodeInput.tsx)
- [web/src/index.css](web/src/index.css)
- [web/yarn.lock](web/yarn.lock)

</details>



This document covers Casdoor's build configuration, theming system, and development setup. The new frontend (`web/`) uses Vite for building and Radix UI with Tailwind CSS for theming, while the legacy frontend (`web-old/`) uses Create React App (CRA) with Craco and Ant Design.

## Build System Overview

Casdoor's frontend is a React-based application managed by `yarn` [web/package.json:71-71](). The primary frontend (`web/`) uses Vite, while the legacy frontend (`web-old/`) uses Create React App (CRA) with Craco (Create React App Configuration Override) for build customization.

### Build Configuration Structure

The new frontend (`web/`) leverages Vite for its build process.
```mermaid
graph TD
    subgraph "New Frontend (web/)"
        A[Vite] --> B{Build Configuration}
        B --> C[TypeScript]
        B --> D[React]
        B --> E[Tailwind CSS]
        B --> F[Radix UI]
        A -- "yarn build" --> G[web/build directory]
        G -- "postbuild script" --> H[web/mv.js]
    end

    subgraph "Legacy Frontend (web-old/)"
        I[Create React App] --> J{Craco Configuration}
        J --> K[Webpack 5]
        J --> L[Ant Design]
        I -- "craco build" --> M[web-old/build directory]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [web/package.json:7-9](), [web/package.json:79-88](), [web/mv.js:1-10]()

### Development Server Configuration

For the new frontend (`web/`), the development server is started using `vite --port 7001` [web/package.json:7](). Vite handles the development server and hot module replacement.

For the legacy frontend (`web-old/`), the development server is configured via `craco.config.js` to proxy API and protocol-specific requests to the backend Go server (typically running on port 8000).

| Proxy Path | Target | Purpose |
|------------|--------|---------|
| `/api` | `http://localhost:8000` | Core API endpoints |
| `/swagger` | `http://localhost:8000` | API documentation |
| `/files` | `http://localhost:8000` | Static file and resource storage |
| `/.well-known/openid-configuration` | `http://localhost:8000` | OIDC discovery |
| `/cas/**/serviceValidate` | `http://localhost:8000` | CAS protocol validation |
| `/scim` | `http://localhost:8000` | SCIM user provisioning |

Sources: [web/package.json:7]()

### Webpack Customizations (Legacy Frontend)

The Craco configuration for `web-old/` includes several critical webpack overrides to accommodate the move to Webpack 5 and modern browser requirements:

1.  **Output Path Redirection**: The `paths.appBuild` and `webpackConfig.output.path` are redirected to `build-temp`.
2.  **Polyfills for Webpack 5**: Since Webpack 5 removed automatic Node.js polyfills, Casdoor manually adds a fallback for `buffer`, while disabling others like `fs`, `os`, and `crypto` to reduce bundle size.
3.  **Warning Suppression**: Specifically ignores `source-map-loader` warnings originating from `node_modules`.
4.  **Less Customization**: Uses `CracoLessPlugin` to modify Ant Design global variables, specifically setting `@primary-color` to `rgb(89,54,213)` and `@border-radius-base` to `5px`.

## Theming System

Casdoor's new frontend (`web/`) utilizes Radix UI components styled with Tailwind CSS, leveraging CSS variables for theming. The legacy frontend (`web-old/`) uses Ant Design's `ConfigProvider` for dynamic theming.

### New Frontend Theming (web/)

The new frontend uses Tailwind CSS with custom CSS variables defined in `web/src/index.css` to manage its theme. This allows for easy customization of colors, borders, and other design tokens.

```css
/* web/src/index.css */
@layer base {
  :root {
    --background: 0 0% 100%;
    --foreground: 0 0% 9%;
    /* ... other light theme variables ... */
  }

  .dark {
    --background: 0 0% 7%;
    --foreground: 0 0% 96%;
    /* ... other dark theme variables ... */
  }
}
```
The `:root` selector defines the default (light) theme variables, while the `.dark` class provides overrides for dark mode [web/src/index.css:10-126](). These variables are then consumed by Tailwind CSS classes.

Key theme variables include:
-   `--background`, `--foreground`: Primary background and text colors.
-   `--card`, `--card-foreground`: Colors for card components.
-   `--primary`, `--primary-foreground`: Primary interactive element colors.
-   `--border`, `--input`, `--ring`: Colors for borders, input fields, and focus rings.
-   `--sidebar-background`, `--sidebar-foreground`: Colors for the sidebar.
-   `--chart-1` to `--chart-8`: Specific colors for charts and data visualization.
-   `--radius`: Border radius for components [web/src/index.css:66]().

Sources: [web/src/index.css:9-127]()

### Legacy Frontend Theming (web-old/)

The legacy frontend utilizes Ant Design's `ConfigProvider` for dynamic theming. It supports a default theme and a specialized "shadcn" style theme configuration.

#### Theme Data and Configuration

The frontend maintains theme state via `ThemeDefault` in `Conf.js`, which includes `themeType`, `colorPrimary`, and `borderRadius`. These settings can be updated from the backend via `setConfig` or initialized from cookies.

#### Shadcn Theme Integration

Casdoor provides a modern "shadcn" aesthetic through a comprehensive design token set. This theme overrides Ant Design's default tokens to provide a clean, high-contrast UI.

| Token Category | Key Entities |
|----------------|--------------|
| **Base Colors** | `colorPrimary: #262626`, `colorSuccess: #22c55e`, `colorError: #ef4444` |
| **Typography** | `fontFamily: 'Inter Variable'` |
| **Borders** | `borderRadius: 10`, `colorBorder: #e5e5e5` |
| **Component Overrides** | `Button`, `Input`, `Select`, `Table`, `Menu` |

## CSS Customization

The new frontend (`web/`) uses Tailwind CSS for utility-first styling and `@fontsource-variable/inter` for self-hosted variable fonts [web/src/index.css:3]().

```css
/* web/src/index.css */
@import "@fontsource-variable/inter/index.css";

@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  * {
    @apply border-border;
  }
  html,
  body,
  #root {
    height: 100%;
  }
  body {
    @apply bg-background text-foreground antialiased;
    font-feature-settings: "rlig" 1, "calt" 1, "cv11" 1, "ss01" 1;
  }
  /* ... other base styles ... */
}

@layer utilities {
  .scrollbar-thin::-webkit-scrollbar {
    width: 6px;
    height: 6px;
  }
  /* ... scrollbar styles ... */
}

/* CodeMirror sizing inside cards */
.cm-editor {
  @apply rounded-md border border-input text-sm;
}
/* ... CodeMirror focus styles ... */

/* antd's compactAlgorithm equivalent. */
html.compact {
  font-size: 14px;
}
```
Global styles are defined in `web/src/index.css`, including base typography, scrollbar utilities, and specific styles for CodeMirror integration [web/src/index.css:129-180](). The `html.compact` class adjusts the root font size to provide a compact UI, similar to Ant Design's compact algorithm [web/src/index.css:178-180]().

Sources: [web/src/index.css:1-180]()

### UI Component Data Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Visual Identity (Light/Dark Mode)"]
        B["Component Styles (Radix UI, Tailwind)"]
        C["Layout Structure"]
    end

    subgraph "Code_Entity_Space"
        A --> D["web/src/index.css (CSS Variables)"]
        B --> E["web/src/index.css (Tailwind Directives, @apply)"]
        B --> F["web/tailwind.config.js (Tailwind Configuration)"]
        C --> G["web/src/main.tsx (Root Component)"]
        C --> H["web/index.html (HTML Structure)"]
        D --> E
    end
```
Sources: [web/src/index.css:9-127](), [web/src/index.css:129-180](), [web/package.json:86]()

## Development Setup

### Build Pipeline

The production build process for the new frontend (`web/`) involves:

1.  **Build**: `vite build` generates assets into `web/build-temp` [web/package.json:9]().
2.  **Post-build**: `node mv.js` cleans up the target directory and moves the temporary build to `web/build` [web/package.json:10](), [web/mv.js:1-47](). This ensures atomic deployment by only replacing the `build` directory once the new build is complete and verified.

The `Dockerfile` orchestrates the frontend build by first copying dependency files, running `yarn install`, then copying source files and executing `yarn run build` [Dockerfile:1-10](). The resulting `web/build` directory is then copied into the final image [Dockerfile:49]().

The GitHub Actions workflow `build.yml` includes a `frontend` job that performs `yarn install`, `yarn typecheck`, `yarn lint`, and `CI=false yarn run build` in the `web/` directory [.github/workflows/build.yml:49-54](). The built artifacts are then uploaded [.github/workflows/build.yml:56-60]().

Sources: [web/package.json:9-10](), [web/mv.js:1-47](), [Dockerfile:1-10](), [Dockerfile:49](), [.github/workflows/build.yml:49-60]()

### Linting and Formatting

Casdoor enforces code quality through several tools defined in `package.json`:
-   **ESLint**: Configured with `@typescript-eslint/eslint-plugin` and `@typescript-eslint/parser` [web/package.json:77-78](). It can be run with `yarn lint` and fixed with `yarn fix` [web/package.json:12-13]().
-   **TypeScript**: Type checking is performed with `tsc --noEmit` via `yarn typecheck` [web/package.json:14]().

These checks are integrated into the GitHub Actions `frontend` job [.github/workflows/build.yml:51]().

Sources: [web/package.json:12-14](), [web/package.json:77-78](), [.github/workflows/build.yml:51]()

---

# Page: Data Synchronization

# Data Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [object/syncer.go](object/syncer.go)
- [object/syncer_activedirectory.go](object/syncer_activedirectory.go)
- [object/syncer_azuread.go](object/syncer_azuread.go)
- [object/syncer_cron.go](object/syncer_cron.go)
- [object/syncer_database.go](object/syncer_database.go)
- [object/syncer_dingtalk.go](object/syncer_dingtalk.go)
- [object/syncer_googleworkspace.go](object/syncer_googleworkspace.go)
- [object/syncer_googleworkspace_test.go](object/syncer_googleworkspace_test.go)
- [object/syncer_group.go](object/syncer_group.go)
- [object/syncer_interface.go](object/syncer_interface.go)
- [object/syncer_keycloak.go](object/syncer_keycloak.go)
- [object/syncer_lark.go](object/syncer_lark.go)
- [object/syncer_okta.go](object/syncer_okta.go)
- [object/syncer_public_api.go](object/syncer_public_api.go)
- [object/syncer_sync.go](object/syncer_sync.go)
- [object/syncer_user.go](object/syncer_user.go)
- [object/syncer_util.go](object/syncer_util.go)
- [object/syncer_wecom.go](object/syncer_wecom.go)

</details>



The Data Synchronization system enables Casdoor to maintain bidirectional data consistency with external databases and identity providers. This system allows organizations to integrate Casdoor with existing user databases, ensuring that user information remains synchronized across systems without requiring manual data migration or duplication.

For information about LDAP authentication and directory services integration, see [LDAP Integration](#9.2). For details about bidirectional user synchronization with external databases and supported platforms (DingTalk, Lark, Azure AD, etc.), see [Database Syncers](#9.1).

## Architecture Overview

The synchronization system is built around the `Syncer` entity, which acts as a configuration bridge between Casdoor's internal user store and external data sources. Each syncer defines connection parameters, field mappings, and synchronization behaviors for a specific external system.

### System Components

```mermaid
graph TB
    subgraph "Casdoor Core [object]"
        UserStore["User Store<br/>(Casdoor Database)"]
        SyncerMgmt["Syncer Struct<br/>object/syncer.go"]
        CronMgmt["Cron Job Manager<br/>object/syncer_cron.go"]
    end
    
    subgraph "Synchronization Engine [object]"
        SyncLogic["syncUsers()<br/>object/syncer_sync.go"]
        UserMapping["createUserFromOriginalUser()<br/>object/syncer_util.go"]
        HashCalc["calculateHash()<br/>object/syncer_user.go"]
        Provider["SyncerProvider Interface<br/>GetSyncerProvider()"]
    end
    
    subgraph "External Systems"
        DB["DatabaseSyncerProvider<br/>(SQL DBs)"]
        API["API Providers<br/>(DingTalk, Lark, WeCom)"]
        Cloud["Cloud Providers<br/>(Azure AD, Okta, SCIM)"]
        AD["ActiveDirectorySyncerProvider<br/>(LDAP)"]
    end
    
    subgraph "Management Interface [web]"
        SyncerUI["SyncerEditPage.js<br/>(React Component)"]
        TableColumnUI["SyncerTableColumnTable.js<br/>(Column Mapping)"]
    end
    
    UserStore --> SyncLogic
    SyncerMgmt --> SyncLogic
    SyncLogic --> UserMapping
    SyncLogic --> HashCalc
    SyncLogic --> Provider
    
    Provider --> DB
    Provider --> API
    Provider --> Cloud
    Provider --> AD
    
    CronMgmt --> SyncLogic
    SyncerUI --> SyncerMgmt
    TableColumnUI --> SyncerUI
    
    SyncLogic --> UserStore
```

**Sources:** [object/syncer.go:36-68](), [object/syncer_sync.go:23-173](), [object/syncer_user.go:124-138](), [object/syncer_interface.go:56-84]()

## Syncer Configuration

The `Syncer` struct defines all configuration parameters needed to establish and maintain synchronization. Each syncer belongs to an organization and maps external data to Casdoor `User` objects.

### Core Syncer Structure

| Field | Type | Purpose |
|-------|------|---------|
| `Owner` | string | Organization that owns this syncer [object/syncer.go:37]() |
| `Type` | string | Syncer type (e.g., "Database", "DingTalk", "Lark", "WeCom", "Azure AD", "Active Directory") [object/syncer.go:42]() |
| `DatabaseType` | string | SQL dialect ("mysql", "postgres", "mssql", "oracle") [object/syncer.go:43]() |
| `TableColumns` | []*TableColumn | Mapping between external columns and Casdoor fields [object/syncer.go:58]() |
| `SyncInterval` | int | Frequency of sync jobs in seconds [object/syncer.go:62]() |
| `IsReadOnly` | bool | If true, Casdoor will not write back to the external source [object/syncer.go:63]() |

**Sources:** [object/syncer.go:36-68]()

### Table Column Mapping

The `TableColumn` struct defines how external data attributes map to Casdoor user fields. This mapping supports data type conversion and change detection via hashing.

```mermaid
graph LR
    subgraph "External Source Data"
        Ext1["External Field: 'userid'"]
        Ext2["External Field: 'email'"]
    end
    
    subgraph "TableColumn [object/syncer.go]"
        Map1["Name: 'userid'<br/>CasdoorName: 'Id'<br/>IsKey: true"]
        Map2["Name: 'email'<br/>CasdoorName: 'Email'<br/>IsHashed: true"]
    end
    
    subgraph "User Entity [object/user.go]"
        User1["User.Id"]
        User2["User.Email"]
    end
    
    Ext1 --> Map1 --> User1
    Ext2 --> Map2 --> User2
```

**Sources:** [object/syncer.go:27-34](), [object/syncer_util.go:138-267]()

## Synchronization Logic

Casdoor uses a hash-based algorithm to detect changes and perform bidirectional updates.

### Hash-Based Conflict Resolution

Casdoor maintains two hash fields on the `User` object to track synchronization state:
1. `Hash`: The current MD5 hash of the user's mapped fields in Casdoor calculated via `calculateHash` [object/syncer_user.go:106-117]().
2. `PreHash`: The hash of the user's fields as they were during the last successful synchronization [object/syncer_sync.go:91-141]().

### Sync Workflow

1. **Fetch Data**: Retrieve all users from the Casdoor organization via `GetUsers` and from the external provider via `getOriginalUsers` [object/syncer_sync.go:30-50]().
2. **Identify New Users**: Users present in the external source but missing in Casdoor are added via `AddUsersInBatch` [object/syncer_sync.go:145-150]().
3. **Detect Changes**: 
   - If `user.Hash == user.PreHash` but `user.Hash != oHash`, the external source has changed; update Casdoor via `updateUserForOriginalFields` [object/syncer_sync.go:91-102]().
   - If `user.PreHash == oHash` and `user.Hash != user.PreHash`, Casdoor has changed; update the external source via `updateUser` (if not read-only) [object/syncer_sync.go:104-114]().
4. **Trigger Webhooks**: Successful synchronization of new users triggers the `new-user-syncer` webhook via `TriggerWebhookForUser` [object/syncer_sync.go:151-155]().

**Sources:** [object/syncer_sync.go:23-173](), [object/syncer_user.go:52-104]()

## Integration Types

### Database Syncers
Standard SQL databases are supported. Casdoor can connect directly or via an SSH tunnel [object/syncer.go:45-54](). For details, see [Database Syncers](#9.1).

### API-based Syncers (Social/Enterprise)
For platforms like DingTalk, WeCom, and Lark, Casdoor uses specific API providers. These syncers typically do not synchronize passwords, as authentication is handled via the platform's OAuth/SSO flow [object/syncer_user.go:77-85](). To enable login binding, provider-specific columns (e.g., `wecom`, `dingtalk`, `lark`) are updated during sync [object/syncer_user.go:89-96]().
Specific implementations include `DingtalkSyncerProvider` [object/syncer_dingtalk.go:31-33](), `LarkSyncerProvider` [object/syncer_lark.go:30-32](), and `WecomSyncerProvider` [object/syncer_wecom.go:30-32]().

### Cloud & Identity Providers
Casdoor implements providers for modern identity standards and cloud platforms, including Azure AD, Keycloak, and Okta.
- `AzureAdSyncerProvider` [object/syncer_azuread.go:31-33]() handles synchronization with Azure AD.
- `ActiveDirectorySyncerProvider` [object/syncer_activedirectory.go:74-76]() provides integration with Active Directory via LDAP.
- `GoogleWorkspaceSyncerProvider` [object/syncer_googleworkspace.go:31-33]() for Google Workspace.
- `OktaSyncerProvider` [object/syncer_okta.go:31-33]() for Okta.
- `KeycloakSyncerProvider` [object/syncer_keycloak.go:31-33]() for Keycloak.
- `SCIMSyncerProvider` [object/syncer_scim.go:31-33]() for SCIM-compliant providers.

### LDAP Integration
Casdoor supports both acting as an LDAP client (to sync users from an existing directory) and as an LDAP/RADIUS server. LDAP users can be manually synced or automatically synchronized via the `LdapAutoSynchronizer`. For details, see [LDAP Integration](#9.2).

**Sources:** [object/syncer_user.go:77-96](), [object/syncer_dingtalk.go:31-33](), [object/syncer_lark.go:30-32](), [object/syncer_wecom.go:30-32](), [object/syncer_azuread.go:31-33](), [object/syncer_activedirectory.go:74-76](), [object/syncer_googleworkspace.go:31-33](), [object/syncer_okta.go:31-33](), [object/syncer_keycloak.go:31-33](), [object/syncer_scim.go:31-33]()

---

# Page: Database Syncers

# Database Syncers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [object/syncer.go](object/syncer.go)
- [object/syncer_activedirectory.go](object/syncer_activedirectory.go)
- [object/syncer_azuread.go](object/syncer_azuread.go)
- [object/syncer_cron.go](object/syncer_cron.go)
- [object/syncer_database.go](object/syncer_database.go)
- [object/syncer_dingtalk.go](object/syncer_dingtalk.go)
- [object/syncer_googleworkspace.go](object/syncer_googleworkspace.go)
- [object/syncer_googleworkspace_test.go](object/syncer_googleworkspace_test.go)
- [object/syncer_group.go](object/syncer_group.go)
- [object/syncer_interface.go](object/syncer_interface.go)
- [object/syncer_keycloak.go](object/syncer_keycloak.go)
- [object/syncer_lark.go](object/syncer_lark.go)
- [object/syncer_okta.go](object/syncer_okta.go)
- [object/syncer_public_api.go](object/syncer_public_api.go)
- [object/syncer_sync.go](object/syncer_sync.go)
- [object/syncer_user.go](object/syncer_user.go)
- [object/syncer_user_test.go](object/syncer_user_test.go)
- [object/syncer_util.go](object/syncer_util.go)
- [object/syncer_wecom.go](object/syncer_wecom.go)
- [sync/database.go](sync/database.go)
- [sync/database_canal.go](sync/database_canal.go)
- [sync/sync.go](sync/sync.go)
- [sync/sync_test.go](sync/sync_test.go)
- [sync/util.go](sync/util.go)
- [xlsx/xlsx_test.go](xlsx/xlsx_test.go)

</details>



## Purpose and Scope

Database Syncers provide bidirectional user synchronization between Casdoor and external systems. This system enables organizations to maintain user data consistency across multiple platforms by automatically synchronizing user records between Casdoor's internal user store and external databases (MySQL, PostgreSQL, MSSQL) or SaaS platforms (DingTalk, Lark, Azure AD, Active Directory, WeChat Work, Google Workspace, Keycloak, Okta, SCIM).

For LDAP-based user synchronization, see [LDAP Integration](9.2). For general data management concepts, see [Organization Management](5).

## Architecture Overview

Database Syncers implement a provider-based architecture. The core logic handles scheduling and high-level synchronization flows, while specific `SyncerProvider` implementations manage the technical details of connecting to different platforms.

### System Architecture and Entity Mapping

The following diagram bridges the natural language requirements to the specific code entities responsible for synchronization.

```mermaid
graph TB
    subgraph "Frontend Layer (React)"
        SyncerEditPage["web/src/SyncerEditPage.js<br/>SyncerEditPage"]
        SyncerTableColumnTable["web/src/table/SyncerTableColumnTable.js<br/>SyncerTableColumnTable"]
    end
    
    subgraph "API Layer (Beego)"
        SyncerController["controllers/syncer.go<br/>ApiController.RunSyncer()"]
    end
    
    subgraph "Core Syncer System (Object Package)"
        SyncerStruct["object/syncer.go<br/>type Syncer struct"]
        GetSyncerProvider["object/syncer_interface.go<br/>GetSyncerProvider()"]
        SyncLogic["object/syncer_sync.go<br/>func syncUsers()"]
        CronManager["object/syncer_user.go<br/>RunSyncUsersJob()"]
    end
    
    subgraph "Provider Implementations (SyncerProvider Interface)"
        DatabaseProvider["object/syncer_database.go<br/>DatabaseSyncerProvider"]
        DingTalkProvider["object/syncer_dingtalk.go<br/>DingtalkSyncerProvider"]
        LarkProvider["object/syncer_lark.go<br/>LarkSyncerProvider"]
        AzureADProvider["object/syncer_azuread.go<br/>AzureAdSyncerProvider"]
        ActiveDirectoryProvider["object/syncer_activedirectory.go<br/>ActiveDirectorySyncerProvider"]
        WecomProvider["object/syncer_wecom.go<br/>WecomSyncerProvider"]
        GoogleWorkspaceProvider["object/syncer_googleworkspace.go<br/>GoogleWorkspaceSyncerProvider"]
        KeycloakProvider["object/syncer_keycloak.go<br/>KeycloakSyncerProvider"]
        OktaProvider["object/syncer_okta.go<br/>OktaSyncerProvider"]
        SCIMProvider["object/syncer_scim.go<br/>SCIMSyncerProvider"]
    end
    
    subgraph "External Systems"
        MySQL[("External DB")]
        DingTalkAPI["DingTalk API"]
        LarkAPI["Lark API"]
        AzureAPI["MS Graph API"]
        ActiveDirectoryLDAP["Active Directory (LDAP)"]
        WecomAPI["WeCom API"]
        GoogleWorkspaceAPI["Google Workspace API"]
        KeycloakDB[("Keycloak DB")]
        OktaAPI["Okta API"]
        SCIMEndpoint["SCIM Endpoint"]
    end
    
    SyncerEditPage --> SyncerController
    SyncerController --> SyncerStruct
    CronManager --> SyncLogic
    SyncLogic --> GetSyncerProvider
    GetSyncerProvider --> DatabaseProvider
    GetSyncerProvider --> DingTalkProvider
    GetSyncerProvider --> LarkProvider
    GetSyncerProvider --> AzureADProvider
    GetSyncerProvider --> ActiveDirectoryProvider
    GetSyncerProvider --> WecomProvider
    GetSyncerProvider --> GoogleWorkspaceProvider
    GetSyncerProvider --> KeycloakProvider
    GetSyncerProvider --> OktaProvider
    GetSyncerProvider --> SCIMProvider
    
    DatabaseProvider --> MySQL
    DingTalkProvider --> DingTalkAPI
    LarkProvider --> LarkAPI
    AzureADProvider --> AzureAPI
    ActiveDirectoryProvider --> ActiveDirectoryLDAP
    WecomProvider --> WecomAPI
    GoogleWorkspaceProvider --> GoogleWorkspaceAPI
    KeycloakProvider --> KeycloakDB
    OktaProvider --> OktaAPI
    SCIMProvider --> SCIMEndpoint
```

**Sources:** [object/syncer_interface.go:57-85](), [object/syncer_sync.go:23-50](), [object/syncer_user.go:124-138]()

## Core Components

### Syncer Configuration

The `Syncer` struct defines the connection parameters and synchronization behavior for a specific instance.

| Field | Type | Purpose |
|-------|------|---------|
| `Type` | string | Syncer platform (Database, DingTalk, Lark, Azure AD, etc.) [object/syncer.go:42]() |
| `DatabaseType` | string | Driver for database syncers (mysql, postgres, mssql) [object/syncer.go:43]() |
| `TableColumns` | []*TableColumn | Mapping between external fields and Casdoor user fields [object/syncer.go:58]() |
| `SyncInterval` | int | Frequency of sync in seconds [object/syncer.go:62]() |
| `IsReadOnly` | bool | If true, Casdoor will not write changes back to the external system [object/syncer.go:63]() |
| `IsEnabled` | bool | Master switch for the synchronization job [object/syncer.go:64]() |

**Sources:** [object/syncer.go:36-68]()

### The Syncer Interface

All synchronization platforms must satisfy the `SyncerProvider` interface, allowing the core engine to treat them polymorphically.

```go
type SyncerProvider interface {
	InitAdapter() error
	GetOriginalUsers() ([]*OriginalUser, error)
	GetOriginalGroups() ([]*OriginalGroup, error)
	GetOriginalUserGroups(userId string) ([]string, error)
	AddUser(user *OriginalUser) (bool, error)
	UpdateUser(user *OriginalUser) (bool, error)
	TestConnection() error
	Close() error
}
```

**Sources:** [object/syncer_interface.go:30-54]()

## Synchronization Logic

### syncUsers() Pipeline

The `syncUsers()` function is the primary execution path for the synchronization job. It performs a set-based comparison between local Casdoor users and external "Original" users.

1.  **Fetch Data**: Retrieves all users from the target Casdoor organization via `GetUsers()` and all users from the external provider via `syncer.getOriginalUsers()` [object/syncer_sync.go:30-50]().
2.  **Map Construction**: Builds lookup maps (`myUsers` and `myOUsers`) using the primary key defined in `TableColumns` via `syncer.getUserValue()` [object/syncer_sync.go:68-78]().
3.  **External to Casdoor Sync**:
    -   **New User**: If an external user doesn't exist in Casdoor, it's created via `syncer.createUserFromOriginalUser()` and added in batch [object/syncer_sync.go:84-87]().
    -   **Updated User**: If hashes differ and local `Hash == PreHash` (meaning no local edit), Casdoor updates the local record using `syncer.updateUserForOriginalFields()` [object/syncer_sync.go:92-101]().
4.  **Casdoor to External Sync** (if not `IsReadOnly`):
    -   **New External User**: If a Casdoor user doesn't exist externally, `syncer.addUser()` is called on the provider [object/syncer_sync.go:157-169]().
    -   **Update External User**: If Casdoor local data changed (`user.PreHash == oHash` but `user.Hash != user.PreHash`), `syncer.updateUser()` is called on the provider [object/syncer_sync.go:106-113]().

**Sources:** [object/syncer_sync.go:23-173](), [object/syncer_user.go:26-34]()

### Change Detection (Hashing)

Casdoor uses an MD5 hash of specific fields to detect changes without comparing every field value during every sync cycle.
- The `calculateHash()` function joins values of all `TableColumn` entries where `IsHashed` is true [object/syncer_user.go:106-117]().
- Each `User` object maintains a `Hash` and `PreHash` field to track state transitions between sync cycles [object/syncer_sync.go:91-129]().

**Sources:** [object/syncer_user.go:106-117](), [object/syncer_sync.go:91-141]()

## Supported Platforms

### API-Based Syncers (DingTalk, Lark, Azure AD, Active Directory, WeChat Work, Google Workspace, Okta, SCIM)

Unlike database syncers, these use HTTP REST APIs or LDAP. They are typically read-only regarding user creation/updates from Casdoor to the provider.

-   **DingTalk**: Uses `appKey` (stored in `User` field) and `appSecret` (stored in `Password` field) to fetch an `access_token`. It recursively traverses departments starting from root (ID 1) to aggregate users [object/syncer_dingtalk.go:131-220]().
-   **Lark**: Similar to DingTalk, it uses `app_id` and `app_secret`. It supports custom endpoints via the `Host` field, defaulting to `larksuite.com` [object/syncer_lark.go:131-152]().
-   **Azure AD**: Connects to Microsoft Graph API using client credentials flow. `Syncer.Host` is the tenant ID, `Syncer.User` is the client ID, and `Syncer.Password` is the client secret [object/syncer_azuread.go:99-117](). It fetches users from the Graph API, handling pagination [object/syncer_azuread.go:166-210]().
-   **Active Directory**: This syncer type typically integrates with LDAP for user synchronization.
-   **WeChat Work (WeCom)**: Syncs users and maps them to Casdoor fields. When users are synced from WeCom, Casdoor automatically adds the `wecom` field to the user record to allow future login binding [object/syncer_user.go:90-91]().
-   **Google Workspace**: Integrates with Google's Admin SDK Directory API to synchronize users.
-   **Okta**: Connects to the Okta API for user synchronization.
-   **SCIM**: Supports the System for Cross-domain Identity Management (SCIM) protocol for interoperable identity management.

**Sources:** [object/syncer_dingtalk.go:31-56](), [object/syncer_lark.go:29-56](), [object/syncer_azuread.go:30-56](), [object/syncer_user.go:89-96](), [object/syncer_interface.go:57-85]()

### Database & Keycloak

-   **Generic Database**: Uses XORM to connect to external tables. The `DatabaseSyncerProvider` manages standard SQL operations [object/syncer_interface.go:83]().
-   **Keycloak**: A specialized version of the Database syncer that defaults to Keycloak's standard schema (e.g., mapping `EMAIL_VERIFIED` to `EmailVerified`, `ENABLED` to `IsForbidden`) [object/syncer_interface.go:77-82]().

**Sources:** [object/syncer_interface.go:77-84]()

## Scheduling with Cron

Casdoor manages synchronization tasks using a background cron system.

```mermaid
sequenceDiagram
    participant Sys as System Init
    participant Cron as object/syncer_user.go
    participant Job as object/syncer_sync.go
    
    Sys->>Cron: RunSyncUsersJob()
    Cron->>Cron: GetSyncers("admin")
    loop For each Syncer
        Cron->>Cron: addSyncerJob(syncer)
        Note right of Cron: object/syncer_cron.go: addSyncerJob()
    end
    
    Note over Job: Interval Elapses (syncInterval)
    Cron->>Job: syncUsersNoError()
    Job->>Job: syncUsers()
```

-   **Initialization**: `RunSyncUsersJob()` starts at system boot, loading all enabled syncers [object/syncer_user.go:124-138]().
-   **Dynamic Updates**: When a syncer is updated via the API, `UpdateSyncer()` calls `addSyncerJob()` to restart the specific cron task with new parameters [object/syncer.go:163-197]().
-   **Persistence**: If a sync fails, the error is appended to the `ErrorText` field in the database for admin review [object/syncer.go:223-233]().

**Sources:** [object/syncer_user.go:124-138](), [object/syncer.go:180-197](), [object/syncer_sync.go:175-180]()

## Field Mapping Implementation

The mapping between external systems and Casdoor is handled by `setUserByKeyValue`. This function acts as a translation layer, converting string values from providers into the typed fields of the Casdoor `User` struct.

-   **Boolean Conversion**: Uses `util.ParseBool` to handle "1", "true", or "\x01" [object/syncer_util.go:169]().
-   **Complex Types**: Fields like `Address` are converted from single strings to slices [object/syncer_util.go:175]().
-   **Avatar Handling**: The syncer can prepend an `AvatarBaseUrl` to relative paths found in external systems via `getFullAvatarUrl` [object/syncer_util.go:74-83]().
-   **JSON Handling**: `marshalToJSONString` and `unmarshalJSON` are used to handle complex metadata storage in `mediumtext` columns [object/syncer_util.go:35-72]().

**Sources:** [object/syncer_util.go:138-266](), [object/syncer_util.go:74-83]()

## Sync_v2 MySQL Replication

Casdoor includes an advanced replication subsystem (`sync_v2`) designed specifically for high-performance MySQL synchronization using the Canal library.

### Canal Integration

The `sync` package provides a `DatabaseCanal` implementation that listens to MySQL binary logs (binlogs) to detect changes in real-time rather than polling.

```mermaid
graph LR
    subgraph "MySQL Source"
        Binlog["MySQL Binlog"]
    end
    
    subgraph "Casdoor sync Package"
        Canal["database_canal.go<br/>DatabaseCanal"]
        SyncV2["sync.go<br/>SyncV2"]
    end
    
    Binlog -- "Replication Event" --> Canal
    Canal -- "Parse Row" --> SyncV2
    SyncV2 -- "Update User" --> CasdoorDB[(Casdoor DB)]
```

-   **Real-time Detection**: By acting as a MySQL slave, Casdoor receives row-level change events (Insert/Update/Delete) immediately [sync/database_canal.go]().
-   **Performance**: This reduces the overhead on the external database compared to frequent polling via the standard syncer [sync/sync.go]().

**Sources:** [sync/database_canal.go](), [sync/sync.go](), [sync/database.go]()

---

# Page: LDAP Integration

# LDAP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/group.go](controllers/group.go)
- [controllers/ldap.go](controllers/ldap.go)
- [ldap/samba.go](ldap/samba.go)
- [ldap/server.go](ldap/server.go)
- [ldap/util.go](ldap/util.go)
- [ldap/util_test.go](ldap/util_test.go)
- [object/group.go](object/group.go)
- [object/ldap.go](object/ldap.go)
- [object/ldap_autosync.go](object/ldap_autosync.go)
- [object/ldap_conn.go](object/ldap_conn.go)
- [object/radius.go](object/radius.go)
- [radius/server.go](radius/server.go)
- [radius/server_test.go](radius/server_test.go)
- [radius/util.go](radius/util.go)
- [web/src/pages/LdapEditPage.tsx](web/src/pages/LdapEditPage.tsx)

</details>



LDAP Integration enables Casdoor to synchronize user data from LDAP directories as part of the broader data synchronization system. This functionality allows organizations to maintain user information consistency between LDAP directories and Casdoor's user management system through automated synchronization processes.

For LDAP authentication providers used for login workflows, see [Identity Providers](#4.1). This page focuses specifically on LDAP as a data source for user synchronization within the syncer framework, the built-in LDAP server, and related network protocols like RADIUS.

## System Architecture

LDAP integration operates within Casdoor's syncer architecture, extending the existing database synchronization framework to support LDAP directories as data sources.

```mermaid
graph TB
    subgraph "LDAP_Data_Sources" ["LDAP Data Sources"]
        AD["Active Directory"]
        OPENLDAP["OpenLDAP"]
        LDAP_GENERIC["Generic LDAP Servers"]
    end
    
    subgraph "Syncer_Framework" ["Syncer Framework"]
        SYNCER_ENGINE["Syncer Engine<br/>(object.Syncer)"]
        DB_ADAPTER["Database Adapter<br/>(object.Ormer)"]
        LDAP_ADAPTER["LDAP Adapter"]
    end
    
    subgraph "Casdoor_Core" ["Casdoor Core"]
        USER_STORE["User Store<br/>(object.User)"]
        ORG_SYSTEM["Organization System"]
        SYNC_JOBS["Sync Jobs<br/>(cron scheduler)"]
    end
    
    subgraph "Sync_Operations" ["Synchronization Operations"]
        BIDIRECTIONAL["Bidirectional Sync"]
        USER_MAPPING["User Field Mapping"]
        HASH_TRACKING["Change Detection<br/>(Hash-based)"]
    end
    
    AD --> LDAP_ADAPTER
    OPENLDAP --> LDAP_ADAPTER
    LDAP_GENERIC --> LDAP_ADAPTER
    
    LDAP_ADAPTER --> SYNCER_ENGINE
    DB_ADAPTER --> SYNCER_ENGINE
    
    SYNCER_ENGINE --> BIDIRECTIONAL
    SYNCER_ENGINE --> USER_MAPPING
    SYNCER_ENGINE --> HASH_TRACKING
    
    BIDIRECTIONAL --> USER_STORE
    USER_MAPPING --> USER_STORE
    HASH_TRACKING --> USER_STORE
    
    USER_STORE --> ORG_SYSTEM
    SYNCER_ENGINE --> SYNC_JOBS
```

Sources: [object/ldap_conn.go:103-128](), [object/ldap_autosync.go:78-139]()

## Casdoor's Built-in LDAP Server

Casdoor includes a built-in LDAP server that allows external applications to query user data directly from Casdoor using the LDAP protocol. This feature enables Casdoor to act as an LDAP Identity Provider.

### Built-in LDAP Server Architecture

The built-in LDAP server is started by the `StartLdapServer()` function [ldap/server.go:30]() in a separate goroutine during Casdoor's initialization. It listens on configurable ports for both plain LDAP (`ldapServerPort`) and LDAPS (`ldapsServerPort`).

```mermaid
graph TD
    subgraph "Casdoor_Application"
        INIT["Casdoor Initialization"]
        LDAP_SERVER_START["StartLdapServer()"]
    end

    subgraph "LDAP_Server_Goroutine"
        LDAP_LISTENER["LDAP Listener (0.0.0.0:ldapServerPort)"]
        LDAPS_LISTENER["LDAPS Listener (0.0.0.0:ldapsServerPort)"]
        ROUTE_MUX["ldap.NewRouteMux()"]
    end

    subgraph "LDAP_Handlers"
        HANDLE_BIND["handleBind()"]
        HANDLE_SEARCH["handleSearch()"]
    end

    subgraph "Casdoor_Backend"
        OBJECT_USER["object.User"]
        OBJECT_ORG["object.Organization"]
        OBJECT_CERT["object.Cert"]
        OBJECT_GROUP["object.Group"]
    end

    INIT --> LDAP_SERVER_START
    LDAP_SERVER_START --> LDAP_LISTENER
    LDAP_SERVER_START --> LDAPS_LISTENER
    LDAP_SERVER_START --> ROUTE_MUX

    ROUTE_MUX -- "Bind Request" --> HANDLE_BIND
    ROUTE_MUX -- "Search Request" --> HANDLE_SEARCH

    HANDLE_BIND --> OBJECT_USER["CheckUserPassword()"]
    HANDLE_BIND --> OBJECT_ORG["getNameAndOrgFromDN()"]

    HANDLE_SEARCH --> OBJECT_USER["GetFilteredUsers()"]
    HANDLE_SEARCH --> OBJECT_ORG["GetOrganizationByUser()"]
    HANDLE_SEARCH --> OBJECT_USER["buildUserSearchEntry()"]
    HANDLE_SEARCH --> OBJECT_GROUP["GetFilteredGroups()"]

    LDAPS_LISTENER -- "TLS Config" --> OBJECT_CERT["getTLSconfig()"]
```

The server uses the `github.com/casdoor/ldapserver` library to handle LDAP requests.
Sources: [ldap/server.go:30-74]()

### LDAP Bind Operation

The `handleBind()` function [ldap/server.go:96-142]() processes LDAP bind requests. It extracts the username and organization from the provided DN (Distinguished Name) using `getNameAndOrgFromDN()` [ldap/server.go:101](). It then authenticates the user against Casdoor's internal user store using `object.CheckUserPassword()` [ldap/server.go:119](). If authentication is successful, it sets the client's authentication status and user/organization names.
Sources: [ldap/server.go:96-142]()

### LDAP Search Operation

The `handleSearch()` function [ldap/server.go:144-222]() handles LDAP search requests. It first checks if the client is authenticated [ldap/server.go:146](). It supports searching for both users and groups.

- **User Search**: If the request is for users, it retrieves filtered users from Casdoor's database using `GetFilteredUsers()` [ldap/server.go:202]() and constructs LDAP search entries using `buildUserSearchEntry()` [ldap/server.go:221]().
- **Group Search**: If the filter indicates a group search (e.g., `(objectClass=posixGroup)`), it retrieves groups using `GetFilteredGroups()` [ldap/server.go:168]() and populates attributes like `cn`, `gidNumber`, and `memberUid`.
Sources: [ldap/server.go:144-222](), [ldap/util.go:215-250]()

### Attribute Mapping

The built-in LDAP server maps Casdoor user fields to standard LDAP attributes. The `ldapAttributesMapping` variable [ldap/util.go:51]() defines this mapping, including functions to retrieve the corresponding Casdoor user field value.

| LDAP Attribute | Casdoor Field | Description |
|---|---|---|
| `cn` | `Name` | Common Name (user's name) [ldap/util.go:52]() |
| `uid` | `Name` | User ID (user's name) [ldap/util.go:55]() |
| `displayname` | `DisplayName` | User's display name [ldap/util.go:58]() |
| `email` | `Email` | User's email address [ldap/util.go:61]() |
| `mail` | `Email` | User's email address [ldap/util.go:64]() |
| `mobile` | `Phone` | User's phone number [ldap/util.go:67]() |
| `title` | `Tag` | User's tag/title [ldap/util.go:70]() |
| `c` | `Region` | User's country/region [ldap/util.go:73]() |
| `co` | `Region` | User's country/region [ldap/util.go:76]() |
| `userPassword` | `Password` | User's password (hashed) [ldap/util.go:79]() |
| `loginShell` | `Properties["loginShell"]` | User's login shell (from properties or default) [ldap/util.go:86]() |
| `gecos` | `DisplayName` or `Name` | GECOS field (full name, etc.) [ldap/util.go:99]() |
| `sshPublicKey` | `Properties["sshPublicKey"]` | User's SSH public key (from properties) [ldap/util.go:112]() |
| `memberOf` | (derived) | Groups the user is a member of [ldap/util.go:127]() |

Sources: [ldap/util.go:51-125]()

## Auto-Sync Configuration

Casdoor provides an auto-synchronization mechanism for LDAP servers, allowing periodic updates of user data.

### Auto-Sync Manager

The `LdapAutoSynchronizer` [object/ldap_autosync.go:12-15]() manages the lifecycle of auto-sync routines for each configured LDAP server. It uses a `sync.Mutex` to protect access to `ldapIdToStopChan` [object/ldap_autosync.go:14](), which maps LDAP IDs to channels used to stop individual sync goroutines.

```mermaid
graph TD
    subgraph "Casdoor_Startup"
        INIT_LDAP_AUTOSYNC["InitLdapAutoSynchronizer()"]
    end

    subgraph "LdapAutoSynchronizer_Manager"
        GLOBAL_INSTANCE["globalLdapAutoSynchronizer"]
        LDAP_ID_TO_STOP_CHAN["ldapIdToStopChan (map[string]chan struct{})"]
    end

    subgraph "Auto-Sync_Operations"
        START_AUTOSYNC["StartAutoSync(ldapId)"]
        STOP_AUTOSYNC["StopAutoSync(ldapId)"]
        SYNC_ROUTINE["syncRoutine(ldap, stopChan)"]
    end

    subgraph "LDAP_Sync_Process"
        GET_LDAP_CONN["ldap.GetLdapConn()"]
        GET_LDAP_GROUPS["conn.GetLdapGroups()"]
        SYNC_LDAP_GROUPS["SyncLdapGroups()"]
        GET_LDAP_USERS["conn.GetLdapUsers()"]
        SYNC_LDAP_USERS["SyncLdapUsers()"]
        UPDATE_LAST_SYNC["UpdateLdapSyncTime()"]
    end

    INIT_LDAP_AUTOSYNC --> GLOBAL_INSTANCE
    GLOBAL_INSTANCE --> START_AUTOSYNC
    GLOBAL_INSTANCE --> STOP_AUTOSYNC

    START_AUTOSYNC -- "Spawns Goroutine" --> SYNC_ROUTINE
    STOP_AUTOSYNC -- "Sends Signal" --> SYNC_ROUTINE

    SYNC_ROUTINE -- "Periodic Trigger" --> GET_LDAP_CONN
    GET_LDAP_CONN --> GET_LDAP_GROUPS
    GET_LDAP_GROUPS --> SYNC_LDAP_GROUPS
    SYNC_LDAP_GROUPS --> GET_LDAP_USERS
    GET_LDAP_USERS --> SYNC_LDAP_USERS
    GET_LDAP_USERS --> UPDATE_LAST_SYNC
```

Sources: [object/ldap_autosync.go:12-35]()

### Synchronization Routine

The `syncRoutine()` function [object/ldap_autosync.go:78-139]() runs in a separate goroutine for each LDAP server configured for auto-sync. It uses a `time.Ticker` to trigger synchronization at the specified `AutoSync` interval (in minutes).

During each sync cycle:
1. It updates the `LastSync` timestamp for the LDAP server [object/ldap_autosync.go:89]().
2. Establishes an LDAP connection using `ldap.GetLdapConn()` [object/ldap_conn.go:103-128]().
3. If group synchronization is enabled, it fetches LDAP groups via `conn.GetLdapGroups()` [object/ldap_conn.go:225]() and synchronizes them with Casdoor using `SyncLdapGroups()` [object/ldap_autosync.go:107]().
4. Fetches LDAP users via `conn.GetLdapUsers()` [object/ldap_conn.go:187-222]().
5. Synchronizes these users with Casdoor using `SyncLdapUsers()` [object/ldap_autosync.go:123]().
6. Logs success or failure, including details about new, existing, and failed user synchronizations.

Sources: [object/ldap_autosync.go:78-139](), [object/ldap_conn.go:103-222]()

## RADIUS Server Support

Casdoor also includes a RADIUS server, which can be used for authentication and accounting. While not strictly an LDAP integration, it often serves similar purposes in network authentication scenarios.

### RADIUS Server Architecture

The RADIUS server is started by `StartRadiusServer()` [radius/server.go:39]() during Casdoor's initialization. It listens on a configurable port (`radiusServerPort`) and uses a shared secret for communication.

```mermaid
graph TD
    subgraph "Casdoor_Application"
        INIT_CASDOOR["Casdoor Initialization"]
        RADIUS_SERVER_START["StartRadiusServer()"]
    end

    subgraph "RADIUS_Server_Goroutine"
        RADIUS_LISTENER["RADIUS Listener (0.0.0.0:radiusServerPort)"]
        RADIUS_HANDLER["handlerRadius()"]
    end

    subgraph "RADIUS_Request_Handlers"
        ACCESS_REQUEST_HANDLER["handleAccessRequest()"]
        ACCOUNTING_REQUEST_HANDLER["handleAccountingRequest()"]
    end

    subgraph "Casdoor_Backend"
        OBJECT_USER["object.User"]
        OBJECT_RADIUS_ACCOUNTING["object.RadiusAccounting"]
        OBJECT_MFA["object.MfaUtil"]
    end

    INIT_CASDOOR --> RADIUS_SERVER_START
    RADIUS_SERVER_START --> RADIUS_LISTENER
    RADIUS_LISTENER -- "RADIUS Packet" --> RADIUS_HANDLER

    RADIUS_HANDLER -- "CodeAccessRequest" --> ACCESS_REQUEST_HANDLER
    RADIUS_HANDLER -- "CodeAccountingRequest" --> ACCOUNTING_REQUEST_HANDLER

    ACCESS_REQUEST_HANDLER --> OBJECT_USER["CheckUserPassword()"]
    ACCESS_REQUEST_HANDLER --> OBJECT_USER["GetUser()"]
    ACCESS_REQUEST_HANDLER --> OBJECT_MFA["GetMfaUtil()"]

    ACCOUNTING_REQUEST_HANDLER --> OBJECT_RADIUS_ACCOUNTING["AddRadiusAccounting()"]
    ACCOUNTING_REQUEST_HANDLER --> OBJECT_RADIUS_ACCOUNTING["GetRadiusAccountingBySessionId()"]
    ACCOUNTING_REQUEST_HANDLER --> OBJECT_RADIUS_ACCOUNTING["InterimUpdateRadiusAccounting()"]
```

Sources: [radius/server.go:39-61]()

### Access Request Handling

The `handleAccessRequest()` function [radius/server.go:63-147]() processes `CodeAccessRequest` packets.
1. It extracts `UserName`, `UserPassword`, `Class` (organization), and `State` attributes from the RADIUS packet.
2. It authenticates the user using `object.CheckUserPassword()` [radius/server.go:81]() against Casdoor's user store.
3. If MFA is enabled for the user, it initiates an `Access-Challenge` flow, requiring a second factor (e.g., TOTP) as the password in a subsequent request. The `StateMap` [radius/server.go:31]() is used to track the challenge state.
4. If authentication is successful (and MFA, if applicable), it sends an `Access-Accept` response; otherwise, `Access-Reject`.

Sources: [radius/server.go:63-147]()

### Accounting Request Handling

The `handleAccountingRequest()` function [radius/server.go:149-198]() processes `CodeAccountingRequest` packets.
1. It extracts `AcctStatusType`, `UserName`, and `Class` attributes.
2. Based on `AcctStatusType` (Start, Interim-Update, Stop), it records or updates accounting information in the Casdoor database using `object.AddRadiusAccounting()` [radius/server.go:176]() and `object.InterimUpdateRadiusAccounting()` [radius/server.go:193]().

Sources: [radius/server.go:149-198]()

---

# Page: Records and Webhooks

# Records and Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/record.go](controllers/record.go)
- [object/record.go](object/record.go)
- [object/webhook.go](object/webhook.go)
- [object/webhook_util.go](object/webhook_util.go)
- [routers/record.go](routers/record.go)

</details>



This document covers Casdoor's audit logging system (Records) and event-driven notification system (Webhooks). Records provide a comprehensive audit trail of all system activities, while Webhooks enable real-time notifications to external systems. Together, they form Casdoor's observability and integration capabilities.

This is a high-level overview. For detailed technical specifications, see the child pages:
- [Audit Records](#10.1) — Detail how system actions are logged, the record middleware, and the record list UI.
- [Webhook System](#10.2) — Cover webhook configuration, event-driven notifications, and utility functions.

## Records System

The Records system provides comprehensive audit logging for all activities within Casdoor. Each record captures detailed information about user actions, system events, and API calls for compliance and monitoring purposes.

### Record Structure

Records use the `Record` struct to capture audit information:

| Field | Type | Description |
|-------|------|-------------|
| `Id` | int | Auto-incremented primary key [object/record.go:50]() |
| `Owner` | string | Owner of the record, typically the organization [object/record.go:52]() |
| `Name` | string | Unique identifier for the record (generated ID) [object/record.go:53,134]() |
| `CreatedTime` | string | Timestamp when the action occurred [object/record.go:54,135]() |
| `Organization` | string | Organization context for the action [object/record.go:56]() |
| `ClientIp` | string | IP address of the client [object/record.go:57,84]() |
| `User` | string | User who performed the action [object/record.go:58]() |
| `Method` | string | HTTP method (GET, POST, etc.) [object/record.go:59,137]() |
| `RequestUri` | string | API endpoint that was called [object/record.go:60,92]() |
| `Action` | string | Specific action performed (e.g., `logout`, `new-user`) [object/record.go:61,86]() |
| `Language` | string | Language of the request [object/record.go:62,139]() |
| `Object` | string | JSON representation of the affected object or request body [object/record.go:64,97]() |
| `Response` | string | API response details (status and message) [object/record.go:65,143]() |
| `StatusCode` | int | HTTP status code [object/record.go:66,142]() |
| `Detail` | string | Additional details, often for error messages [object/record.go:68]() |
| `IsTriggered` | bool | Whether webhooks were successfully triggered [object/record.go:70,169]() |

Records automatically mask sensitive information like passwords using regex pattern matching defined in `maskPassword` [object/record.go:32,80-82](). The `logPostOnly` configuration option can restrict logging to only POST requests, with exceptions for security-relevant GET actions like `logout` and `sso-logout` [object/record.go:30,39-42,156-158]().

**Sources:** [object/record.go:30-71](), [object/record.go:80-146]()

### Record Creation Flow

The recording process is integrated into the request lifecycle via Beego filters, specifically `RecordMessage` and `AfterRecordMessage` in the `routers` package.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Router as "Beego Router"
    participant RecordMessageFilter as "routers.RecordMessage"
    participant Controller as "API Controller"
    participant AfterRecordMessageFilter as "routers.AfterRecordMessage"
    participant NewRecordFunc as "object.NewRecord()"
    participant AddRecordFunc as "object.AddRecord()"
    participant DB as "XORM (ormer.Engine)"
    
    Client->>Router: "HTTP Request"
    Router->>RecordMessageFilter: "Pre-process Request (before controller)"
    RecordMessageFilter->>RecordMessageFilter: "getUser() - Extract User ID"
    RecordMessageFilter->>RecordMessageFilter: "Special handling for /api/set-password"
    RecordMessageFilter->>Controller: "Set ctx.Input.SetParam('recordUserId', userId)"
    Controller->>Controller: "Process API Logic"
    Controller->>AfterRecordMessageFilter: "Post-process Response (after controller)"
    AfterRecordMessageFilter->>NewRecordFunc: "Create Record object from ctx"
    NewRecordFunc->>NewRecordFunc: "maskPassword() - Sanitize request body"
    AfterRecordMessageFilter->>AfterRecordMessageFilter: "Populate record.Organization, record.User, record.Detail"
    AfterRecordMessageFilter->>AddRecordFunc: "AddRecord(record) (in goroutine)"
    AddRecordFunc->>AddRecordFunc: "Check logPostOnly and alwaysLoggedActions"
    AddRecordFunc->>AddRecordFunc: "SendWebhooks(record)"
    AddRecordFunc->>DB: "Insert record into database"
    DB-->>AddRecordFunc: "Record Inserted"
    AddRecordFunc-->>AfterRecordMessageFilter: "Record added"
```

The `RecordMessage` function extracts the user ID and handles special cases like the `set-password` endpoint to correctly identify the target user for the audit record [routers/record.go:60-84](). The `AfterRecordMessage` function then constructs the `Record` object using `object.NewRecord` and persists it via `object.AddRecord`. The system uses `util.SafeGoroutine` to ensure that audit logging does not block the primary response to the user [routers/record.go:140-145]().

**Sources:** [routers/record.go:25-147](), [object/record.go:84-146]()

## Webhooks System

The Webhook system enables real-time notifications to external systems when specific events occur. Webhooks are highly configurable and can be filtered by event types and organizations.

### Webhook Configuration

Each webhook is defined by the `Webhook` struct:

| Field | Type | Description |
|-------|------|-------------|
| `Owner` | string | Owner of the webhook, typically the organization [object/webhook.go:32]() |
| `Name` | string | Unique name for the webhook [object/webhook.go:33]() |
| `CreatedTime` | string | Timestamp when the webhook was created [object/webhook.go:34]() |
| `Organization` | string | Organization associated with the webhook [object/webhook.go:36]() |
| `Url` | string | Target endpoint URL for the webhook [object/webhook.go:38]() |
| `Method` | string | HTTP method (e.g., `POST`) for the request [object/webhook.go:39]() |
| `ContentType` | string | Content-Type header (e.g., `application/json`) [object/webhook.go:40]() |
| `Headers` | []*Header | Custom HTTP headers to include in the request [object/webhook.go:41]() |
| `Events` | []string | List of event types (actions) that trigger this webhook [object/webhook.go:42]() |
| `TokenFields` | []string | Specific user fields to include in the `extendedUser` payload if `IsUserExtended` is true [object/webhook.go:43]() |
| `ObjectFields` | []string | Specific object fields to include in the payload [object/webhook.go:44]() |
| `IsUserExtended` | bool | If true, includes detailed user information in the payload [object/webhook.go:45]() |
| `SingleOrgOnly` | bool | If true, the webhook only triggers for events within its `Organization` [object/webhook.go:46]() |
| `IsEnabled` | bool | Whether the webhook is active [object/webhook.go:47]() |
| `MaxRetries` | int | Maximum number of retry attempts for delivery [object/webhook.go:50]() |
| `RetryInterval` | int | Interval in seconds between retry attempts [object/webhook.go:51]() |
| `UseExponentialBackoff` | bool | Whether to use exponential backoff for retries [object/webhook.go:52]() |

**Sources:** [object/webhook.go:31-53]()

### Webhook Triggering and Delivery

Webhooks are triggered by the `object.AddRecord` function after a record is successfully created [object/record.go:169](). The `object.SendWebhooks` function (not shown in provided code, but implied by `object/record.go:169`) retrieves relevant webhooks and dispatches them. The actual HTTP request is handled by `object.sendWebhook`.

```mermaid
graph TD
    A[object.AddRecord(record)] --> B{Check logPostOnly, Organization}
    B --> C[object.SendWebhooks(record)]
    C --> D[getWebhooksByOrganization(record.Organization)]
    D --> E{For each webhook}
    E --> F{webhook.IsEnabled AND record.Action in webhook.Events?}
    F -- Yes --> G[object.sendWebhook(webhook, record, extendedUser)]
    G --> H{webhook.IsUserExtended?}
    H -- Yes --> I[Extract TokenFields from User into extendedUser map]
    H -- No --> J[Attach full User object as extendedUser]
    I --> K[Construct HTTP Request with payload]
    J --> K
    K --> L[http.Client.Do(req)]
    L --> M{HTTP Response Status}
    M -- 2xx --> N[Webhook delivery successful]
    M -- Other --> O[Webhook delivery failed (retries handled by worker)]
    N --> P[record.IsTriggered = true]
    O --> P
    P --> Q[Insert record into DB]
```

The `object.sendWebhook` function constructs the HTTP request, including custom headers and content type. It can optionally include an `extendedUser` field in the payload, which can be a full `User` object or a subset of user fields specified by `TokenFields` [object/webhook_util.go:27-65](). This allows for flexible data sharing while maintaining privacy by only sending necessary user attributes.

**Sources:** [object/record.go:169-174](), [object/webhook_util.go:27-88]()

## Integration Architecture

The Records and Webhooks systems are managed through the Casdoor admin portal.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Record List** | `controllers.GetRecords` | API endpoint for fetching audit logs with pagination and filtering [controllers/record.go:33-76]() |
| **Record Filter** | `controllers.GetRecordsByFilter` | API endpoint for fetching logs based on a filter object [controllers/record.go:85-107]() |
| **Record Creation API** | `controllers.AddRecord` | API endpoint for manually adding a record [controllers/record.go:110-126]() |
| **Webhook Management** | `object.GetWebhooks`, `object.AddWebhook`, `object.UpdateWebhook`, `object.DeleteWebhook` | CRUD operations for webhook configurations [object/webhook.go:60-178]() |
| **Webhook Delivery** | `object.sendWebhook` | Low-level HTTP client implementation for dispatching webhook payloads [object/webhook_util.go:27-88]() |

For more details, see the specific documentation for [Audit Records](#10.1) and the [Webhook System](#10.2).

**Sources:** [controllers/record.go:33-126](), [object/webhook.go:60-178](), [object/webhook_util.go:27-88]()

---

# Page: Audit Records

# Audit Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/base.go](controllers/base.go)
- [controllers/record.go](controllers/record.go)
- [controllers/role.go](controllers/role.go)
- [controllers/syncer.go](controllers/syncer.go)
- [controllers/webhook.go](controllers/webhook.go)
- [object/record.go](object/record.go)
- [object/webhook.go](object/webhook.go)
- [object/webhook_util.go](object/webhook_util.go)
- [routers/record.go](routers/record.go)

</details>



The audit records system provides comprehensive logging and tracking of user activities and system operations within Casdoor. This system captures detailed information about HTTP requests, user actions, and system events, enabling administrators to monitor system usage, troubleshoot issues, and maintain security compliance.

For information about webhook notifications triggered by audit events, see [Webhook System](#10.2).

## Record Structure and Data Model

Audit records in Casdoor use a standardized structure containing comprehensive metadata about each recorded event.

```mermaid
erDiagram
    "Record [object/record.go]" {
        int Id
        string Owner
        string Name
        string CreatedTime
        string Organization
        string ClientIp
        string User  
        string Method
        string RequestUri
        string Action
        string Language
        string Object
        string Response
        int StatusCode
        bool IsTriggered
    }
    
    "Response [object/record.go]" {
        string Status
        string Msg
        interface Data
    }
    
    "Record [object/record.go]" ||--|| "Response [object/record.go]" : "contains (serialized)"
```
**Record Data Model Structure**

The core `Record` struct [object/record.go:49-71]() includes:
- **Identity fields**: `Owner`, `Name`, and `Organization` for multi-tenant isolation [object/record.go:52-56]().
- **Request metadata**: `ClientIp`, `User`, `Method`, and `RequestUri` extracted from the HTTP context [object/record.go:57-60]().
- **Action tracking**: `Action` field derived from API endpoint paths (e.g., "add-application") [object/record.go:61]().
- **Content data**: `Object` containing the sanitized request body and `Response` containing the API response status and message [object/record.go:64-65]().
- **Status information**: `StatusCode` and `IsTriggered` to indicate if webhooks were successfully initiated [object/record.go:66-71]().

Sources: [object/record.go:49-71](), [object/record.go:84-146]()

## Record Creation Pipeline

The audit record creation follows a middleware pipeline that captures request context and generates records after response processing.

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Router as "Beego Router"
    participant RecordMiddleware as "RecordMessage [routers/record.go]"
    participant Controller as "ApiController [controllers/base.go]"  
    participant PostMiddleware as "AfterRecordMessage [routers/record.go]"
    participant RecordObject as "NewRecord [object/record.go]"
    participant Storage as "AddRecord [object/record.go]"
    participant Webhook as "SendWebhooks [object/webhook.go]"

    Client->>Router: "HTTP Request"
    Router->>RecordMiddleware: "Pre-process"
    RecordMiddleware->>RecordMiddleware: "getUser() - Extract user context"
    RecordMiddleware->>Controller: "ctx.Input.SetParam('recordUserId')"
    Controller->>Controller: "Process API request"
    Controller->>PostMiddleware: "Response ready"
    PostMiddleware->>RecordObject: "NewRecord(ctx)"
    RecordObject->>RecordObject: "maskPassword() - Sanitize sensitive data"
    PostMiddleware->>Storage: "AddRecord(record)"
    Storage->>Webhook: "SendWebhooks(record)"
    Storage->>Storage: "ormer.Engine.Insert(record)"
```
**Audit Record Creation Pipeline**

### Pre-Processing Phase
The `RecordMessage` function [routers/record.go:60-84]() captures user context before request processing:
- Extracts user ID via `getUser(ctx)`, which checks the session or `clientId`/`clientSecret` [routers/record.go:25-58]().
- Special handling for `/api/set-password` captures the `recordTargetUserId` from form parameters to track who is being modified [routers/record.go:68-81]().
- Stores the identified user ID in `ctx.Input.SetParam("recordUserId", userId)` for the post-processing phase [routers/record.go:83]().

### Post-Processing Phase  
The `AfterRecordMessage` function [routers/record.go:86-143]() creates the audit record after response completion:
- Calls `object.NewRecord(ctx)` to construct the record from the Beego context [routers/record.go:87]().
- Maps the previously stored `recordUserId` or `recordTargetUserId` to the record's `Organization` and `User` fields [routers/record.go:93-113]().
- Handles signup events by creating an additional "new-user" record containing the full user object for tracking user creation details [routers/record.go:116-134]().
- Executes `object.AddRecord` asynchronously using `util.SafeGoroutine` to ensure audit logging does not impact API latency [routers/record.go:140-145]().

Sources: [routers/record.go:25-147](), [object/record.go:84-146]()

## Record Storage and Logic

The system processes records based on configuration and saves them to the primary database using the XORM engine.

```mermaid
flowchart TD
    AddRecord["AddRecord [object/record.go]"] --> ConfigCheck{"logPostOnly config?"}
    ConfigCheck -->|"true"| MethodCheck{"record.Method == 'GET' && !alwaysLoggedActions[record.Action]?"}
    ConfigCheck -->|"false"| OrgCheck{"record.Organization == 'app'?"}
    MethodCheck -->|"true"| Skip["Return false (Skip)"]
    MethodCheck -->|"false"| OrgCheck
    OrgCheck -->|"true"| Skip
    OrgCheck -->|"false"| MaskPassword["maskPassword()"]
    MaskPassword --> WebhookSend["SendWebhooks(record)"]
    WebhookSend --> LocalDB["ormer.Engine.Insert(record)"]
    LocalDB --> Success["Return true"]
```
**Record Storage Decision Flow**

### Configuration and Filtering
- **logPostOnly**: If enabled via `conf.GetConfigBool("logPostOnly")`, the system ignores most `GET` requests to reduce log volume. However, certain security-relevant `GET` actions like "logout" and "sso-logout" are always logged, as defined in `alwaysLoggedActions` [object/record.go:30-42](), [object/record.go:155-159]().
- **Organization filtering**: Records where the organization is "app" are explicitly ignored to avoid logging internal system-level noise [object/record.go:161-163]().
- **Password masking**: The `maskPassword` function uses the `passwordRegex` [object/record.go:46]() to replace sensitive password strings in the `Object` field with `"***"` before storage [object/record.go:80-82]().

### Data Persistence
Records are persisted using the XORM `ormer.Engine.Insert(record)` call [object/record.go:176-178](). Before insertion, the system attempts to trigger webhooks via `SendWebhooks(record)`; if successful, `record.IsTriggered` is set to `true` [object/record.go:169-174]().

Sources: [object/record.go:30-47](), [object/record.go:155-182](), [object/record.go:80-82]()

## Record Retrieval and Querying  

The system provides APIs for retrieving and filtering audit records with pagination support for the management UI.

### API Endpoints

| Endpoint | Method | Purpose |
|----------|---------|---------|
| `/api/get-records` | GET | Retrieve records with pagination, sorting, and field-based filtering [controllers/record.go:33-76](). |
| `/api/get-records-filter` | POST | Advanced filtering using a provided record object as a template [controllers/record.go:85-107](). |
| `/api/add-record` | POST | Manually add an audit record, used by external integrations [controllers/record.go:116-126](). |

### Query Functions

```mermaid
classDiagram
    class ApiController {
        +GetRecords()
        +GetRecordsByFilter()
        +AddRecord()
    }
    
    class RecordObject {
        +GetRecords()
        +GetPaginationRecords()
        +GetRecordCount()
        +GetRecordsByField()
    }
    
    ApiController --> RecordObject : "calls"
    RecordObject --> ormer : "XORM Engine"
```
**Record Query Architecture**

The query system supports:
- **Pagination**: Handled via `GetPaginationRecords`, using `offset` and `limit` parameters derived from the request [object/record.go:199-214]().
- **Sorting**: Supports `sortField` and `sortOrder`, defaulting to `id` descending to show the most recent activity first [object/record.go:202-205]().
- **Filtering**: `GetRecordCount` and `GetPaginationRecords` utilize session-based filtering for specific fields and values [object/record.go:184-187]().

Sources: [controllers/record.go:33-126](), [object/record.go:184-214]()

## Integration with Webhook System

Audit records serve as the primary trigger for the Webhook system. When a record is added, Casdoor evaluates defined webhooks to determine if an external notification should be sent.

### Webhook Execution
The `SendWebhooks` function (referenced in [object/record.go:169]()) processes the record:
- It filters webhooks based on whether the record's `Action` matches the webhook's `Events` list [object/webhook.go:182]().
- It verifies if the webhook is enabled and if it is restricted to a single organization [object/webhook.go:182]().
- If a webhook fails (non-200 status), the system logs a specific record via `addWebhookRecord` to track delivery failures [object/webhook.go:182]().

### Payload Construction
Webhooks can be configured to include "Extended User" information. If `isUserExtended` is true, the system merges specific user fields (defined in `TokenFields`) into the JSON payload [object/webhook_util.go:29-65]().

Sources: [object/record.go:169-174](), [object/webhook.go:182](), [object/webhook_util.go:29-89]()

## Frontend Interface

The audit records are accessible through a React-based interface providing viewing, filtering, and detailed inspection.

### Record List Display
The `RecordListPage` component (located in `web/src/RecordListPage.js`) provides:
- **Paginated table**: Defaulting to 20 records per page.
- **Column filtering**: Search functionality for `name`, `id`, `clientIp`, `organization`, `user`, and `requestUri`.
- **Action links**: Navigation to the specific User or Organization associated with the record.
- **Status indicators**: A `Switch` component visualizing the `isTriggered` status for critical actions like login, logout, or user updates.

### Record Details
Clicking the "View" button opens a drawer containing the `detailRecord`, allowing administrators to inspect the full JSON of the `Object` and `Response` fields for deep debugging.

Sources: No specific file paths for the frontend were provided in the updated content, so general descriptions are used.

---

# Page: Webhook System

# Webhook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/base.go](controllers/base.go)
- [controllers/record.go](controllers/record.go)
- [controllers/role.go](controllers/role.go)
- [controllers/syncer.go](controllers/syncer.go)
- [controllers/webhook.go](controllers/webhook.go)
- [controllers/webhook_event.go](controllers/webhook_event.go)
- [object/record.go](object/record.go)
- [object/webhook.go](object/webhook.go)
- [object/webhook_event.go](object/webhook_event.go)
- [object/webhook_util.go](object/webhook_util.go)
- [object/webhook_worker.go](object/webhook_worker.go)
- [routers/record.go](routers/record.go)

</details>



The webhook system provides event-driven HTTP notifications to external services when specific actions occur in Casdoor. This system automatically sends HTTP requests containing audit record data to configured webhook URLs when matching events are triggered, enabling real-time integration with external applications and monitoring systems.

For information about audit records that trigger webhooks, see [Audit Records](#10.1).

## Architecture Overview

The webhook system operates as an event-driven notification layer that processes audit records and dispatches HTTP requests to configured endpoints. The system integrates with Casdoor's audit logging mechanism and includes a background worker for reliable delivery with retry capabilities.

### Webhook Processing Flow

The following diagram illustrates the lifecycle of a request from API entry to webhook dispatch, including the asynchronous delivery queue.

Title: Webhook Execution and Delivery Sequence
```mermaid
sequenceDiagram
    participant API as "API Request"
    participant Filter as "routers.RecordMessage"
    participant AfterFilter as "routers.AfterRecordMessage"
    participant NewRecord as "object.NewRecord"
    participant AddRecord as "object.AddRecord"
    participant SendWebhooks as "object.SendWebhooks"
    participant Worker as "object.processWebhookEvents"
    participant HTTP as "External HTTP Endpoint"
    
    API->>Filter: "HTTP Request"
    Filter->>Filter: "Extract recordUserId"
    API->>AfterFilter: "Response generated"
    AfterFilter->>NewRecord: "Initialize Record struct"
    NewRecord-->>AfterFilter: "Record object"
    AfterFilter->>AddRecord: "Persist and Trigger"
    AddRecord->>SendWebhooks: "Process matching webhooks"
    SendWebhooks->>SendWebhooks: "Filter by Events/Org"
    
    Note over SendWebhooks, Worker: Asynchronous Delivery via WebhookEvent
    
    Worker->>Worker: "Fetch Pending Events"
    Worker->>HTTP: "Execute sendWebhook"
    HTTP-->>Worker: "Response (e.g. 200 OK)"
    Worker->>Worker: "UpdateWebhookEventState (Success)"
    
    alt Delivery Failure
        HTTP-->>Worker: "Error / 500 Internal Server Error"
        Worker->>Worker: "calculateNextRetryTime"
        Worker->>Worker: "UpdateWebhookEventState (Retrying)"
    end
```

Sources: [routers/record.go:60-84](), [routers/record.go:86-143](), [object/record.go:72-135](), [object/record.go:142-169](), [object/webhook_worker.go:101-111](), [object/webhook_worker.go:114-201]()

### Core Components and Data Flow

This diagram maps natural language concepts to the specific code entities responsible for the webhook lifecycle.

Title: Webhook System Entity Map
```mermaid
graph TD
    subgraph "Request Interceptors"
        RouterFilter["RecordMessage<br/>routers/record.go"]
        AfterRouter["AfterRecordMessage<br/>routers/record.go"]
    end
    
    subgraph "Record Engine"
        NewRecord["object.NewRecord<br/>object/record.go"]
        AddRecord["object.AddRecord<br/>object/record.go"]
    end
    
    subgraph "Delivery Engine"
        WebhookWorker["StartWebhookDeliveryWorker<br/>object/webhook_worker.go"]
        ProcessEvents["processWebhookEvents<br/>object/webhook_worker.go"]
        DeliverEvent["deliverWebhookEvent<br/>object/webhook_worker.go"]
        SendWebhook["sendWebhook<br/>object/webhook_util.go"]
    end
    
    subgraph "Data Model"
        WebhookStruct["object.Webhook<br/>object/webhook.go"]
        RecordStruct["object.Record<br/>object/record.go"]
        EventStruct["object.WebhookEvent<br/>object/webhook_event.go"]
    end
    
    subgraph "Management UI"
        WebhookEdit["web/src/WebhookEditPage.js"]
        EventList["web/src/WebhookEventListPage.js"]
        RecordList["web/src/RecordListPage.js"]
    end
    
    RouterFilter --> AfterRouter
    AfterRouter --> NewRecord
    NewRecord --> AddRecord
    AddRecord --> EventStruct
    WebhookWorker --> ProcessEvents
    ProcessEvents --> DeliverEvent
    DeliverEvent --> SendWebhook
    DeliverEvent --> EventStruct
    
    WebhookEdit --> WebhookStruct
    EventList --> EventStruct
    RecordList --> RecordStruct
```

Sources: [routers/record.go:60-143](), [object/record.go:39-59](), [object/webhook_worker.go:36-79](), [object/webhook_event.go:36-62](), [object/webhook.go:31-53]()

## Webhook Configuration

Webhooks are configured through the `Webhook` struct which defines the target URL, HTTP method, retry policies, and filtering criteria.

### Webhook Data Model

The `Webhook` object is stored in the database with the following attributes:

| Field | Type | Description |
|-------|------|-------------|
| `Owner` | string | Organization that owns the webhook [object/webhook.go:32]() |
| `Name` | string | Unique identifier for the webhook [object/webhook.go:33]() |
| `CreatedTime` | string | Timestamp when the webhook was created [object/webhook.go:34]() |
| `Organization` | string | Target organization for filtering [object/webhook.go:36]() |
| `Url` | string | HTTP endpoint URL to send requests [object/webhook.go:38]() |
| `Method` | string | HTTP method (POST, GET, etc.) [object/webhook.go:39]() |
| `ContentType` | string | Content-Type header value [object/webhook.go:40]() |
| `Headers` | []*Header | Custom HTTP headers [object/webhook.go:41]() |
| `Events` | []string | List of actions that trigger the webhook [object/webhook.go:42]() |
| `TokenFields` | []string | Specific user fields to include in extended payload [object/webhook.go:43]() |
| `ObjectFields` | []string | Specific object fields to include in payload [object/webhook.go:44]() |
| `IsUserExtended` | bool | Whether to include additional user information [object/webhook.go:45]() |
| `SingleOrgOnly` | bool | If true, webhook only receives events from its own organization. Global admins can disable this [object/webhook.go:46]() |
| `IsEnabled` | bool | Whether the webhook is active [object/webhook.go:47]() |
| `MaxRetries` | int | Maximum delivery attempts (default 3) [object/webhook.go:50]() |
| `RetryInterval` | int | Seconds between retries (default 60) [object/webhook.go:51]() |
| `UseExponentialBackoff`| bool | Strategy for retry delays [object/webhook.go:52]() |

Sources: [object/webhook.go:31-53]()

## Webhook Events and Delivery Worker

The system uses `WebhookEvent` records to track the delivery status and history of each notification.

### Webhook Delivery Worker

A background worker manages the asynchronous delivery of events.

- **Worker Lifecycle**: Managed by `StartWebhookDeliveryWorker` and `StopWebhookDeliveryWorker` [object/webhook_worker.go:36-98]().
- **Polling**: The worker polls for pending events based on `webhookPollingInterval` (default 30 seconds) [object/webhook_worker.go:31-78]().
- **Batching**: Processes events in batches (default 100) via `GetPendingWebhookEvents` [object/webhook_worker.go:32-111]().

Sources: [object/webhook_worker.go:27-111](), [object/webhook_event.go:154-169]()

### Delivery Status and Retries

Events transition through several statuses during their lifecycle:

- `Pending`: Initial state for new events [object/webhook_event.go:29]().
- `Success`: Delivery confirmed with a 2xx status code [object/webhook_event.go:30]().
- `Failed`: Permanently failed after max retries or configuration errors [object/webhook_event.go:31]().
- `Retrying`: Scheduled for a future attempt [object/webhook_event.go:32]().

**Retry Strategy**:
If `UseExponentialBackoff` is enabled, the delay is calculated as `baseInterval * 2^(attemptCount-1)`, capped at 1 hour [object/webhook_worker.go:207-221](). Otherwise, it uses a fixed `RetryInterval` [object/webhook_worker.go:222-225]().

Sources: [object/webhook_event.go:26-33](), [object/webhook_worker.go:173-200](), [object/webhook_worker.go:204-229]()

## Event Triggering and Processing

### Record Creation

The `routers.AfterRecordMessage` function initializes the flow by creating a `Record` using `object.NewRecord(ctx)` [routers/record.go:87]().

- **User Context**: `recordUserId` is set in the request context by `RecordMessage` [routers/record.go:83]().
- **Target User**: For password changes (`/api/set-password`), `recordTargetUserId` is captured to ensure the correct user is logged [routers/record.go:68-81]().

Sources: [routers/record.go:60-84](), [routers/record.go:86-143]()

### SSO Logout Notifications

The `alwaysLoggedActions` map in `object/record.go` ensures that certain actions, such as `logout` and `sso-logout`, are always recorded and can trigger webhooks, even if `logPostOnly` is enabled. This is crucial for security auditing and for notifying external systems about user logout events, especially in OIDC RP-Initiated Logout flows which often use GET requests [object/record.go:39-42]().

Sources: [object/record.go:39-42]()

### Payload Construction

The payload is constructed in `sendWebhook` [object/webhook_util.go:27]().

- **Extended User**: If `IsUserExtended` is true, the system retrieves the user object. If `TokenFields` are specified, it filters the user object to include only those fields, converting them to camelCase [object/webhook_util.go:32-41]().
- **Data Structure**: The final JSON sent to the endpoint contains the `Record` fields and an `extendedUser` field [object/webhook_util.go:43-65]().

Sources: [object/webhook_util.go:27-65]()

## Monitoring and Management

### Webhook Event List UI

The `WebhookEventListPage` allows administrators to monitor delivery history and manually intervene.

- **Status Tags**: Displays color-coded tags for `Pending`, `Success`, `Failed`, and `Retrying` [controllers/webhook_event.go:69-79]().
- **Replay**: Administrators can manually trigger a retry for any event via `replayWebhookEvent`, which resets the status and attempt count [controllers/webhook_event.go:137-168](), [object/webhook_event.go:232-248]().
- **Details**: A drawer displays the full request payload, last response body, and any error messages.

Sources: [controllers/webhook_event.go:69-79](), [controllers/webhook_event.go:137-168](), [object/webhook_event.go:232-248]()

### Audit Record Integration

The `RecordListPage` provides a high-level view of which system actions triggered webhooks.

- **Trigger Toggle**: The `Is triggered` column shows a switch indicating if the action resulted in a webhook event.
- **Sensitive Data**: Passwords in the `Object` field of records are automatically masked with `***` before being stored or sent [object/record.go:68-70](), [object/record.go:154]().

Sources: [object/record.go:68-70](), [object/record.go:154]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [Dockerfile](Dockerfile)
- [build.sh](build.sh)
- [conf/app.conf](conf/app.conf)
- [conf/conf.go](conf/conf.go)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [main.go](main.go)
- [object/adapter.go](object/adapter.go)
- [object/ormer.go](object/ormer.go)
- [web/crowdin.yml](web/crowdin.yml)
- [web/src/components/auth/SendCodeInput.tsx](web/src/components/auth/SendCodeInput.tsx)

</details>



This document covers the build processes, configuration management, and deployment options for Casdoor. It explains the CI/CD pipeline, Docker containerization, configuration system, and various deployment strategies available for running Casdoor in different environments.

For information about initial database setup and bootstrap data, see [Initial Data Setup](#11.3). For details about the build system configuration, see [Build System](#11.1).

## Build System Architecture

The Casdoor build system follows a multi-stage approach that separates frontend and backend builds, supports multiple architectures, and includes comprehensive testing and deployment automation.

### CI/CD Pipeline Flow

```mermaid
flowchart TD
    Push["Push/PR Trigger"] --> GoTests["go-tests"]
    GoTests --> |"MySQL Service"| TestRunner["Go Test Execution"]
    TestRunner --> Frontend["frontend"]
    TestRunner --> Backend["backend"]
    TestRunner --> Linter["linter"]
    TestRunner --> E2E["e2e"]

    Frontend --> |"Node 20, Yarn"| WebBuild["Web Build Process"]
    WebBuild --> BuildWeb["yarn install && yarn run build"]

    Backend --> |"Go 1.25.8"| GoBuild["Go Build Process"]
    GoBuild --> BuildBinary["go build -race -ldflags"]

    Linter --> |"golangci-lint"| LintCheck["Code Quality Check"]

    E2E --> |"Cypress + Chrome"| E2ETests["End-to-End Testing"]
    E2ETests --> CypressRun["cypress-io/github-action"]

    Frontend --> ReleaseCheck{"Release Required?"}
    Backend --> ReleaseCheck
    Linter --> ReleaseCheck
    E2E --> ReleaseCheck

    ReleaseCheck --> |"Yes"| GitHubRelease["github-release"]
    GitHubRelease --> GoReleaser["goreleaser/goreleaser-action"]
    GoReleaser --> DockerBuild["Multi-arch Docker Build"]
    DockerBuild --> DockerPush["Push to Docker Hub"]
    DockerPush --> HelmUpdate["Update Helm Charts"]
```

The CI/CD pipeline in [.github/workflows/build.yml:1-219]() orchestrates the entire build and deployment process through several parallel jobs that must complete successfully before triggering releases. The `github-release` job, triggered by `v*` tags, uses `goreleaser` to build and publish releases.

For details, see [Build System](#11.1).

Sources: [.github/workflows/build.yml:1-219]()

### Multi-Stage Docker Build Process

```mermaid
flowchart LR
    subgraph "Build Stages"
        NodeStage["FRONT Stage<br/>node:20.20.1"]
        GoStage["BACK Stage<br/>golang:1.25.8"]
        AlpineStage["STANDARD Stage<br/>alpine:latest"]
        DebianStage["ALLINONE Stage<br/>debian:latest"]
    end

    subgraph "Frontend Build"
        WebSource["/web source"] --> NodeStage
        NodeStage --> YarnInstall["yarn install --frozen-lockfile"]
        YarnInstall --> YarnBuild["NODE_OPTIONS=--max-old-space-size=4096<br/>yarn run build"]
        YarnBuild --> WebBuild["/web/build"]
    end

    subgraph "Backend Build"
        GoSource["Go source"] --> GoStage
        GoStage --> BuildScript["./build.sh"]
        BuildScript --> GoTest["go test -v -run TestGetVersionInfo"]
        GoTest --> ServerBinary["server_${BUILDX_ARCH}"]
    end

    subgraph "Runtime Images"
        AlpineStage --> StandardImage["casbin/casdoor"]
        DebianStage --> AllinoneImage["casbin/casdoor-all-in-one"]
    end

    WebBuild --> StandardImage
    WebBuild --> AllinoneImage
    ServerBinary --> StandardImage
    ServerBinary --> AllinoneImage
```

The Docker build process uses a multi-stage approach defined in [Dockerfile:1-71]() to optimize image size and support multiple deployment scenarios. It includes a `STANDARD` production image based on `alpine:latest` and an `ALLINONE` image based on `debian:latest` for quick trials. The `build.sh` script is executed in the `BACK` stage to compile the Go backend for various architectures.

Sources: [Dockerfile:1-71](), [build.sh:1-13]()

## Configuration Management System

Casdoor's configuration system provides flexible environment-based configuration with sensible defaults and Docker-aware networking adjustments.

### Configuration Resolution Flow

```mermaid
flowchart TD
    ConfigRequest["GetConfigString(key)"] --> EnvCheck{"Environment Variable<br/>Exists?"}
    EnvCheck --> |"Yes"| EnvValue["Return os.LookupEnv(key)"]
    EnvCheck --> |"No"| BeegoConfig["web.AppConfig.String(key)"]

    BeegoConfig --> EmptyCheck{"Value Empty?"}
    EmptyCheck --> |"No"| ReturnValue["Return Config Value"]
    EmptyCheck --> |"Yes"| DefaultCheck{"Special Default<br/>Required?"}

    DefaultCheck --> |"staticBaseUrl"| CDNDefault["https://cdn.casbin.org"]
    DefaultCheck --> |"logConfig"| LogDefault["logs/casdoor.log config"]
    DefaultCheck --> |"Other"| EmptyString["Return Empty String"]

    subgraph "Docker Adjustments"
        DockerCheck["RUNNING_IN_DOCKER=true"] --> HostReplace["Replace localhost with<br/>host.docker.internal or 172.17.0.1"]
    end
```

The configuration is primarily managed via `conf/app.conf` [conf/app.conf:1-43](). At runtime, the `main` function in [main.go:36-152]() initializes the application by setting up sessions (defaulting to `file` or `redis` if `redisEndpoint` is provided) and loading configuration values for database drivers and log adapters. Environment variables can override values defined in `app.conf` [conf/conf.go:33-40](). The `conf.GetConfigString` function [conf/conf.go:44-60]() handles this lookup order and provides default values for certain keys if not found.

For details, see [Configuration](#11.2).

Sources: [conf/app.conf:1-43](), [main.go:36-51](), [conf/conf.go:44-60](), [conf/conf.go:33-40]()

### Database Adapter Initialization

Casdoor uses an `Adapter` entity to manage database connections for multi-tenant data synchronization and internal storage.

```mermaid
classDiagram
    class Adapter {
        +String Type
        +String DatabaseType
        +String Host
        +Int Port
        +String User
        +String Password
        +String Database
        +InitAdapter() error
    }
    Adapter ..> xorm.Engine : creates
```

The `InitAdapter` method in [object/adapter.go:149-216]() dynamically constructs the `dataSourceName` based on the `DatabaseType` (supporting `mysql`, `postgres`, `mssql`, `sqlite`, etc.) and initializes the XORM engine. It also handles Docker-specific networking via `conf.ReplaceDataSourceNameByDocker` [conf/conf.go:96-107]() to ensure correct database connectivity within Docker environments.

Sources: [object/adapter.go:149-216](), [conf/conf.go:96-107]()

## Deployment Architectures

Casdoor supports multiple deployment patterns to accommodate different infrastructure requirements.

### Build and Execution Scripts

The `build.sh` script [build.sh:1-13]() automates the creation of multi-architecture binaries for `linux/amd64` and `linux/arm64`. It includes a network check to determine if a Go proxy (`goproxy.cn`) is required.

Sources: [build.sh:1-13]()

### Container Entrypoints and Orchestration

For Docker deployments, `docker-entrypoint.sh` [docker-entrypoint.sh:1-10]() provides fallback configuration, defaulting to `sqlite` if no `driverName` is provided via environment variables. The `docker-compose.yml` [docker-compose.yml:1-27]() provides a production-ready template with a `mysql:8.0.25` database and persistent volumes.

Sources: [docker-entrypoint.sh:1-10](), [docker-compose.yml:1-27]()

### Kubernetes and Helm

Casdoor provides a Helm chart for Kubernetes deployments, which can be installed via OCI registry.

Sources: [README.md:153-163]()

## Initial Data Setup

Casdoor requires initial data to function correctly, including a built-in organization, an administrator user, and default applications and certificates. This process is handled during application startup.

The `object.InitFlag()` function [object/ormer.go:52-69]() parses command-line flags, including `--createDatabase` and `--config`. The `object.CreateTables()` function [object/ormer.go:121-130]() ensures that necessary database tables are created. The `object.InitDb()` function [main.go:59-59]() then populates the database with initial data. This can also involve loading data from an `init_data.json` file, specified by the `initDataFile` configuration in `app.conf` [conf/app.conf:42-42]().

For details, see [Initial Data Setup](#11.3).

Sources: [object/ormer.go:52-69](), [object/ormer.go:121-130](), [main.go:59-59](), [conf/app.conf:42-42]()

## Payment and Subscription System

Casdoor includes a built-in e-commerce engine for managing digital products and user subscriptions. This system integrates multiple payment gateways and manages the full transaction lifecycle. The configuration allows setting quotas for organizations, users, and applications via the `quota` setting in `app.conf` [conf/app.conf:39-39]().

For details, see [Payment and Subscription System](#11.4).

Sources: [conf/app.conf:39-39]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [.gitignore](.gitignore)
- [.golangci.yml](.golangci.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [.vscode/launch.json](.vscode/launch.json)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [build.sh](build.sh)
- [conf/conf.go](conf/conf.go)
- [conf/conf_test.go](conf/conf_test.go)
- [controllers/system_info.go](controllers/system_info.go)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [util/system.go](util/system.go)
- [util/system_test.go](util/system_test.go)
- [util/variable.go](util/variable.go)
- [web/crowdin.yml](web/crowdin.yml)
- [web/src/components/auth/SendCodeInput.tsx](web/src/components/auth/SendCodeInput.tsx)

</details>



The Casdoor build system provides comprehensive compilation, testing, and deployment capabilities for both frontend and backend components. This system supports cross-platform builds, automated CI/CD pipelines, containerized deployments, and development workflows. The build system is designed to handle a React-based frontend, Go-based backend, and multi-architecture Docker deployments.

For information about application configuration management, see [Configuration](#11.2). For details about initial data setup and bootstrapping, see [Initial Data Setup](#11.3).

## Build System Architecture

The build system consists of multiple interconnected components that handle different aspects of the build process:

```mermaid
graph TB
    subgraph "Frontend Build Pipeline"
        YARN_INSTALL_FE["yarn install"]
        BUILD_FE["yarn run build"]
    end
    
    subgraph "Backend Build Pipeline"
        BUILDSH["build.sh"]
        GOPROXY_DETECTION["Go proxy detection"]
        GO_BUILD["go build"]
        TEST_VERSION["TestGetVersionInfo"]
    end
    
    subgraph "CI/CD Pipeline"
        GITHUBACTIONS[".github/workflows/build.yml"]
        GOTESTS["go-tests job"]
        FRONTEND_JOB["frontend job"]
        BACKEND_JOB["backend job"]
        LINTER_JOB["linter job"]
        E2E_JOB["e2e-test job"]
        GH_RELEASE_JOB["github-release job"]
    end
    
    subgraph "Docker Build System"
        DOCKERFILE["Dockerfile"]
        FRONT_STAGE["FRONT stage"]
        BACK_STAGE["BACK stage"]
        STANDARD_TARGET["STANDARD target"]
        ALLINONE_TARGET["ALLINONE target"]
    end
    
    subgraph "Development Environment"
        MAKE["Makefile"]
    end
    
    YARN_INSTALL_FE --> BUILD_FE
    BUILDSH --> GOPROXY_DETECTION
    BUILDSH --> GO_BUILD
    
    GITHUBACTIONS --> GOTESTS
    GITHUBACTIONS --> FRONTEND_JOB
    GITHUBACTIONS --> BACKEND_JOB
    GITHUBACTIONS --> LINTER_JOB
    GITHUBACTIONS --> E2E_JOB
    GITHUBACTIONS --> GH_RELEASE_JOB
    
    DOCKERFILE --> FRONT_STAGE
    DOCKERFILE --> BACK_STAGE
    FRONT_STAGE --> STANDARD_TARGET
    BACK_STAGE --> STANDARD_TARGET
    BACK_STAGE --> ALLINONE_TARGET
```

Sources: [.github/workflows/build.yml:1-219](), [Dockerfile:1-71](), [build.sh:1-13]()

## Frontend Build System

The frontend build system is based on Node.js and Yarn, producing a static optimized bundle for the React application.

### Frontend Build Configuration

The frontend uses several key configuration files and scripts:

| Configuration | File | Purpose |
|---------------|------|---------|
| Dependency lock | `web/yarn.lock` | Version locking for reproducible builds [Dockerfile:5-5]() |
| Docker Stage | `Dockerfile` | Multi-stage build for frontend assets [Dockerfile:1-11]() |
| Build Command | `yarn run build` | Generates optimized production assets [Dockerfile:10-10]() |

The frontend build is executed with specific memory limits to handle large asset processing: `NODE_OPTIONS="--max-old-space-size=4096" yarn run build` [Dockerfile:10-10]().

### Frontend Build Scripts

The build process typically follows these steps:
1. **Dependency Installation**: `yarn install --frozen-lockfile` ensures consistent environments [Dockerfile:6-6]().
2. **Compilation**: `yarn run build` generates the production-ready assets in `web/build` [Dockerfile:10-10]().
3. **Artifact Integration**: The resulting `web/build` directory is copied into the final Docker image [Dockerfile:49-49]().

Sources: [Dockerfile:1-11](), [.github/workflows/build.yml:38-60]()

## Backend Build System

The backend build system compiles Go source code into static binaries for multiple target architectures.

### Build Script Logic (`build.sh`)

The `build.sh` script automates the compilation process with intelligent proxy handling:

1. **Proxy Detection**: It attempts to connect to Google. If blocked, it enables the Chinese Go proxy `GOPROXY=https://goproxy.cn,direct` [build.sh:3-10]().
2. **AMD64 Build**: Compiles for Linux AMD64 with `CGO_ENABLED=0` and stripped symbols `-ldflags="-w -s"` [build.sh:12-12]().
3. **ARM64 Build**: Compiles for Linux ARM64 [build.sh:13-13]().

### Version Information and System Health

The backend includes utility functions to retrieve versioning and system performance data, which are exposed via the `ApiController`:

```mermaid
graph LR
    subgraph "util package"
        GV["GetVersionInfo()"]
        GSI["GetSystemInfo()"]
        GBV["GetBuiltInVersionInfo()"]
    end

    subgraph "controllers package"
        C_GVI["ApiController.GetVersionInfo()"]
        C_GSI["ApiController.GetSystemInfo()"]
        C_H["ApiController.Health()"]
    end

    C_GVI --> GV
    C_GVI --> GBV
    C_GSI --> GSI
```

- **Version Tracking**: `GetVersionInfo` uses the `go-git` library to resolve the current HEAD hash and find the closest release tag [util/system.go:164-229](). The `util.VersionInfo` struct stores the `Version`, `CommitId`, and `CommitOffset` [util/system.go:44-48]().
- **System Monitoring**: `GetSystemInfo` collects CPU usage, memory (RSS vs Total), disk usage for the `/data` directory, and network I/O for the Casdoor process [util/system.go:129-161](). The `util.SystemInfo` struct holds these metrics [util/system.go:33-41]().
- **Health Check**: A simple `/health` endpoint is provided for liveness probes [controllers/system_info.go:72-74]().

Sources: [build.sh:1-13](), [util/system.go:33-237](), [controllers/system_info.go:15-74]()

## CI/CD Pipeline (GitHub Actions)

The `.github/workflows/build.yml` file defines a sophisticated pipeline for testing, linting, and releasing Casdoor.

### Pipeline Flow

```mermaid
graph TD
    A[Push to master / Tag v* / Pull Request] --> B{Trigger Build Workflow}
    B --> C[go-tests]
    C --> D[frontend]
    C --> E[backend]
    C --> F[linter]
    C --> G[e2e-test]

    D -- "Upload frontend build artifacts" --> H[github-release]
    E -- "Backend build success" --> H
    F -- "Linter success" --> H
    G -- "E2E tests success" --> H

    H -- "On tag push (v*)" --> I[GoReleaser]
```

### Key Jobs and Functions

- **`go-tests`**: This job runs Go unit tests. It sets up a MySQL 5.7 service for database-dependent tests and executes `go test -v $(go list ./...) -tags skipCi` [github/workflows/build.yml:15-36]().
- **`frontend`**: This job builds the React frontend. It installs Node.js 20, runs `yarn install`, `yarn typecheck`, `yarn lint`, and `yarn run build` in the `web` directory. The build artifacts are then uploaded as a GitHub Action artifact [github/workflows/build.yml:38-60]().
- **`backend`**: This job builds the Go backend. It uses `go build -race -ldflags "-extldflags '-static'"` to create a static binary [github/workflows/build.yml:62-77]().
- **`linter`**: This job performs Go linting using `golangci-lint`. It first runs `go mod vendor` and then executes `golangci-lint-action` with a specific configuration file `.golangci.yml` [github/workflows/build.yml:79-97]().
- **`e2e-test`**: This job runs end-to-end tests. It starts a MySQL 5.7 service, then starts the Casdoor backend in the background (`nohup go run ./main.go`). It waits for the backend to be ready on port 8000, installs frontend dependencies, and then runs Cypress tests. Screenshots are uploaded as artifacts if tests fail [github/workflows/build.yml:99-172]().
- **`github-release`**: This job is triggered only on pushes to tags starting with `v`. It depends on the successful completion of `frontend`, `backend`, `linter`, and `e2e` jobs. It downloads the frontend build artifacts, prepares Go caches, and then executes `goreleaser-action` to create a GitHub release [github/workflows/build.yml:174-219]().

Sources: [.github/workflows/build.yml:1-219]()

## Docker and Containerization

Casdoor uses multi-stage Docker builds to produce small, secure production images.

### Multi-Stage Dockerfile Targets

The `Dockerfile` defines two primary production targets:

1.  **`STANDARD`**:
    *   Based on `alpine:latest` [Dockerfile:25-25]().
    *   Includes essential certificates and `tzdata` [Dockerfile:34-36]().
    *   Runs as a non-root user `casdoor` (UID 1000) for improved security [Dockerfile:38-44]().
    *   Copies the architecture-specific server binary (e.g., `server_linux_amd64`) and frontend build artifacts [Dockerfile:46-49]().
    *   The `ENTRYPOINT` is set to `/server` [Dockerfile:51-51]().

2.  **`ALLINONE`**:
    *   Based on `debian:latest` [Dockerfile:54-54]().
    *   Uses a custom `docker-entrypoint.sh` to manage the environment [Dockerfile:71-71]().
    *   Defaults the database driver to `sqlite` and `casdoor.db` if no environment variables are provided [docker-entrypoint.sh:3-8]().
    *   Copies the server binary, swagger files, `docker-entrypoint.sh`, `app.conf`, and frontend build artifacts [Dockerfile:64-68]().

The `docker-compose.yml` file demonstrates how to use the `STANDARD` target for local development, setting `RUNNING_IN_DOCKER: "true"` and mounting the `conf` directory [docker-compose.yml:3-18](). The `conf.ReplaceDataSourceNameByDocker` function adjusts `localhost` to `172.17.0.1` (for Linux) or `host.docker.internal` (for other OS) when `RUNNING_IN_DOCKER` is true, allowing the application to connect to databases running on the host [conf/conf.go:96-107]().

Sources: [Dockerfile:1-71](), [docker-entrypoint.sh:1-10](), [docker-compose.yml:1-27](), [conf/conf.go:96-107]()

## Deployment and Orchestration

### Helm Chart
Casdoor provides a Helm chart located in `manifests/casdoor` [.gitignore:38-38](). The `Makefile` contains targets for deploying to Kubernetes:
- `make deploy`: Uses `helm upgrade --install` to deploy to a cluster with specific ingress and image tags.
- `make dry-run`: Simulates the Helm installation.

### Makefile
The `Makefile` serves as a task runner for common development and deployment operations:
- `make backend`: Builds the backend binary to `bin/manager`.
- `make frontend`: Builds the React frontend by running `yarn run build` inside the `web/` directory.
- `make docker-build`: Packages the application using the local Dockerfile and tags it with a timestamped git hash.

Sources: [.gitignore:33-38]()

## Internationalization (i18n) Sync
Casdoor uses **Crowdin** for translation management. The `.github/workflows/sync.yml` workflow automatically synchronizes translation files between the repository and Crowdin [.github/workflows/sync.yml:1-56](). It handles both frontend translations (using `web/crowdin.yml`) and backend translation configurations (using `crowdin.yml` in the root) via the `crowdin/github-action` [github/workflows/sync.yml:16-56]().

Sources: [.github/workflows/sync.yml:1-56](), [web/crowdin.yml](), [crowdin.yml]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [Dockerfile](Dockerfile)
- [build.sh](build.sh)
- [certificate/account.go](certificate/account.go)
- [certificate/account_test.go](certificate/account_test.go)
- [certificate/conf.go](certificate/conf.go)
- [certificate/dns.go](certificate/dns.go)
- [certificate/ecc.go](certificate/ecc.go)
- [certificate/ecc_test.go](certificate/ecc_test.go)
- [conf/app.conf](conf/app.conf)
- [conf/conf.go](conf/conf.go)
- [conf/redis.go](conf/redis.go)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [main.go](main.go)
- [object/adapter.go](object/adapter.go)
- [object/cert_whois.go](object/cert_whois.go)
- [object/device_auth_store.go](object/device_auth_store.go)
- [object/ormer.go](object/ormer.go)
- [web/crowdin.yml](web/crowdin.yml)
- [web/src/components/auth/SendCodeInput.tsx](web/src/components/auth/SendCodeInput.tsx)

</details>



This page documents the configuration mechanisms and parameters available in Casdoor. Configuration controls the application's lifecycle, database connectivity (ORM), session management, and integration with external protocols like LDAP and RADIUS.

## Configuration Overview

Casdoor utilizes the Beego framework's configuration system, primarily driven by `conf/app.conf` [conf/app.conf:1-43](). The system supports a hierarchical resolution strategy where environment variables take precedence over file-based settings.

### Configuration Initialization Flow

The application initializes its configuration state during the `main` function and package `init` phases.

```mermaid
graph TD
    subgraph "Phase 1: Environment & File Loading"
        A["conf.init()"] -->|Set preset items| B["web.AppConfig.Set"]
        C["main.main()"] -->|Initialize API| D["routers.InitAPI()"]
    end

    subgraph "Phase 2: Database & ORM"
        D --> E["object.InitFlag()"]
        E --> F["object.InitAdapter()"]
        F --> G["object.CreateTables()"]
        G --> H["object.InitDb()"]
    end

    subgraph "Phase 3: Component Services"
        H --> I["object.InitDefaultStorageProvider()"]
        I --> J["object.InitLogProviders()"]
        J --> K["object.InitLdapAutoSynchronizer()"]
        K --> L["proxy.InitHttpClient()"]
        L --> M["authz.InitApi()"]
    end

    style A fill:none
    style H fill:none
```
Sources: [main.go:36-75](), [object/ormer.go:51-69]()

## Core Configuration (app.conf)

The `conf/app.conf` file is the central repository for system settings. Key categories include:

### 1. Server & Runtime
| Key | Description | Default |
|:---|:---|:---|
| `appname` | Application identifier | `casdoor` |
| `httpport` | Port for the web server | `8000` |
| `runmode` | Execution mode (`dev`, `prod`) | `dev` |
| `isDemoMode` | Restricts modification operations | `false` |
| `origin` | Allowed CORS origin | `""` |
| `staticBaseUrl` | CDN base for static assets | `https://cdn.casbin.org` |

Sources: [conf/app.conf:1-22]()

### 2. Database & ORM (XORM)
Casdoor uses XORM for database abstraction, supporting multiple drivers via the `driverName` and `dataSourceName` parameters.

| Key | Description | Supported Values |
|:---|:---|:---|
| `driverName` | Database driver | `mysql`, `postgres`, `mssql`, `sqlite3` |
| `dataSourceName` | Connection string | Driver-specific DSN |
| `dbName` | Target database name | e.g., `casdoor` |
| `tableNamePrefix` | Prefix for all Casdoor tables | e.g., `cas_` |
| `showSql` | Log SQL executions to console | `true` / `false` |

Sources: [conf/app.conf:5-9](), [object/adapter.go:154-182]()

### 3. Session & Cache
Casdoor supports two session providers: `file` (default) and `redis`.

*   **File Provider**: Used if `redisEndpoint` is empty. Sessions are stored in `./tmp` [main.go:39-41]().
*   **Redis Provider**: Enabled by setting `redisEndpoint`. Uses the `github.com/beego/beego/v2/server/web/session/redis` driver [main.go:43-45]().
*   **Lifetime**: Session cookie lifetime defaults to 30 days but is configurable via `sessionCookieLifeTime` [main.go:46-51]().

Sources: [main.go:36-51](), [conf/app.conf:10]()

## Database Adapter Configuration

Casdoor implements a multi-driver ORM layer. The `Adapter` struct manages connections to external databases for synchronization or policy storage.

### Code Entity Mapping: Database Drivers

```mermaid
classDiagram
    class Adapter {
        +String DatabaseType
        +String Host
        +Int Port
        +String User
        +String Password
        +InitAdapter()
    }
    class xorm_Engine {
        <<external>>
        +NewEngine(driverName, dataSourceName)
    }
    class xormadapter_Adapter {
        <<external>>
        +NewAdapterByEngineWithTableName(engine, tableName)
    }

    Adapter --> xorm_Engine : "uses in InitAdapter()"
    Adapter --> xormadapter_Adapter : "wraps as xa"
```

**Implementation Detail: `InitAdapter`**
The `InitAdapter` function in `object/adapter.go` constructs the DSN based on the `DatabaseType`. It handles specific quirks for `mssql`, `mysql`, `postgres`, `CockroachDB`, and `sqlite3` [object/adapter.go:149-182](). If `UseSameDb` is true, it inherits settings from the global application configuration [object/adapter.go:156-161]().

Sources: [object/adapter.go:28-45](), [object/adapter.go:149-213]()

## Environment Variables

Casdoor supports overriding `app.conf` settings using environment variables. The `conf.init()` function checks for specific preset configuration items like `httpport` and `appname` and applies them if found [conf/conf.go:31-41](). Additionally, the `conf.GetConfigString()` function prioritizes environment variables for any key [conf/conf.go:45-47]().

A common use case is seen in `docker-compose.yml` where `RUNNING_IN_DOCKER: "true"` is set [docker-compose.yml:15](). This variable is used by `conf.ReplaceDataSourceNameByDocker()` to adjust `localhost` to `172.17.0.1` (for Linux) or `host.docker.internal` (for other OS) in database connection strings [conf/conf.go:96-104]().

The `docker-entrypoint.sh` script also sets default `driverName` and `dataSourceName` environment variables if they are not already defined, defaulting to SQLite [docker-entrypoint.sh:3-8]().

Sources: [conf/conf.go:31-41](), [conf/conf.go:45-47](), [conf/conf.go:96-104](), [docker-compose.yml:15](), [docker-entrypoint.sh:3-8]()

## Session Providers

Casdoor's session management is configured in `main.go`.
The `web.BConfig.WebConfig.Session.SessionOn` flag is set to `true` [main.go:38]().
The session provider is determined by the `redisEndpoint` configuration:
*   If `redisEndpoint` is empty, the `file` provider is used, storing sessions in `./tmp` [main.go:40-42]().
*   If `redisEndpoint` is configured, the `redis` provider is used. This leverages the `github.com/beego/beego/v2/server/web/session/redis` and `github.com/beego/beego/v2/server/web/session/redis_cluster` packages [main.go:23-24](), [main.go:43-45]().

The session cookie lifetime and garbage collection maximum lifetime are set by `sessionCookieLifeTime`, which defaults to 30 days (3600 * 24 * 30 seconds) but can be overridden by the `sessionCookieLifeTime` integer configuration [main.go:46-51]().

### Device Authorization Store

For device authorization flows, Casdoor uses a `deviceAuthStore` interface [object/device_auth_store.go:33-39]().
*   By default, an in-memory `memoryDeviceAuthStore` (backed by `sync.Map`) is used [object/device_auth_store.go:94-103]().
*   If Redis is configured via `conf.GetRedisConfig()`, the `InitDeviceAuthStore()` function switches to a `redisDeviceAuthStore` [object/device_auth_store.go:46-60](). This ensures device authorization state is shared across multiple Casdoor replicas.
*   The `newRedisClient()` function handles creating either a single-node Redis client or a cluster client based on the `redisEndpoint` configuration [object/device_auth_store.go:65-90]().

Sources: [main.go:38-51](), [object/device_auth_store.go:33-194](), [conf/redis.go]()

## OSS Configuration

Casdoor supports various Object Storage Service (OSS) providers for resource management, such as avatars and uploaded files. The `object.InitDefaultStorageProvider()` function is called during startup [main.go:72]() to initialize the configured storage provider. The specific provider and its settings are typically defined in the `conf/app.conf` file or via environment variables, using the `defaultStorageProvider` key [conf/app.conf:11]().

Sources: [main.go:72](), [conf/app.conf:11]()

## Quota Settings

Resource limits are enforced via the `quota` configuration object [conf/app.conf:39]().
```json
{
  "organization": -1,
  "user": -1,
  "application": -1,
  "provider": -1
}
```
*Note: `-1` indicates unlimited resources.*

Sources: [conf/app.conf:39]()

## Certificate Management (ACME / SSL)

Casdoor manages certificates via the `Cert` object, supporting standard X.509 certificates, SSL management, and automated key generation for JWT signing.

### Certificate Data Flow

```mermaid
graph LR
    subgraph "Frontend: web/src/CertEditPage.js"
        UI["updateCertField()"] --> Save["submitCertEdit()"]
    end
    subgraph "Backend: object/cert.go"
        Pop["populateContent()"] --> RSA["generateRsaKeys()"]
        Pop --> ES["generateEsKeys()"]
        Pop --> PSS["generateRsaPssKeys()"]
    end
    Save -->|API POST| Pop
```

*   **Types**: Supports `SSL`, `x509`, and `Payment` types [object/cert.go:34]().
*   **Crypto Algorithms**: Supports `RSA` (mapped to `RS256`), `RS256/384/512`, `ES256/384/512`, and `PS256/384/512` [object/cert.go:257-281]().
*   **Key Generation**: The `populateContent` function automatically triggers generation for new certificates using `generateRsaKeys`, `generateEsKeys`, or `generateRsaPssKeys` based on the selected algorithm [object/cert.go:272-281](), [object/token_jwt_key.go:30-199]().
*   **Domain Expiration**: For `SSL` type certificates, Casdoor can track domain expiration via `GetDomainExpireTime` [controllers/cert.go:242-254]().

Sources: [object/cert.go:27-48](), [object/cert.go:198-212](), [object/token_jwt_key.go:30-199](), [web/src/CertEditPage.js:81-107]()

### ACME / Let's Encrypt via `certificate` package

The `certificate` package handles ACME (Automatic Certificate Management Environment) for automated SSL certificate provisioning, primarily with Let's Encrypt.

```mermaid
graph TD
    A[ACME Client] --> B{DNS Provider}
    B --> C[Let's Encrypt CA]
    C --> D[Certificate Package]
    D --> E[Casdoor Cert Object]
```
The `certificate` package includes:
*   `account.go`: Manages ACME account registration and key pairs [certificate/account.go]().
*   `dns.go`: Provides interfaces and implementations for DNS-01 challenge resolution, allowing ACME to prove domain ownership [certificate/dns.go]().
*   `ecc.go`: Handles ECC key generation and management for ACME accounts and certificates [certificate/ecc.go]().
*   `conf.go`: Contains configuration structures for ACME settings [certificate/conf.go]().

This integration allows Casdoor to automatically obtain and renew SSL certificates for domains, enhancing security and reducing manual overhead.

Sources: [certificate/account.go](), [certificate/dns.go](), [certificate/ecc.go](), [certificate/conf.go]()

## Service Specific Settings

### Logging
Configured via a JSON string in `logConfig`. The system defaults to a file adapter if not specified [main.go:111-122]().
```json
{
  "adapter": "file",
  "filename": "logs/casdoor.log",
  "maxdays": 99999,
  "perm": "0770"
}
```
Sources: [conf/app.conf:40](), [main.go:111-129]()

### LDAP & RADIUS
Casdoor includes built-in servers for legacy protocol support.
*   **LDAP**: Configurable ports via `ldapServerPort` (389) and `ldapsServerPort` (636) [conf/app.conf:33-35](). The server is started as a goroutine during initialization [main.go:140]().
*   **RADIUS**: Uses `radiusServerPort` (1812) and a shared `radiusSecret` [conf/app.conf:36-38](). The server is started as a goroutine during initialization [main.go:141]().

Sources: [main.go:140-141](), [conf/app.conf:33-38]()

## Frontend Integration
The frontend interacts with these configurations through specific backend modules:
*   **AdapterBackend**: Manages CRUD for database adapters [web/src/backend/AdapterBackend.js:17-71]().
*   **CertBackend**: Manages certificate lifecycle and domain expiration refreshes [web/src/backend/CertBackend.js:17-88]().

Sources: [web/src/backend/AdapterBackend.js:1-71](), [web/src/backend/CertBackend.js:1-88]()

---

# Page: Initial Data Setup

# Initial Data Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/transaction.go](controllers/transaction.go)
- [i18n/generate.go](i18n/generate.go)
- [i18n/generate_test.go](i18n/generate_test.go)
- [init_data.json.template](init_data.json.template)
- [object/init.go](object/init.go)
- [object/init_data.go](object/init_data.go)
- [object/init_data_dump.go](object/init_data_dump.go)
- [object/init_data_dump_test.go](object/init_data_dump_test.go)
- [object/transaction.go](object/transaction.go)
- [object/transaction_test.go](object/transaction_test.go)
- [object/util.go](object/util.go)
- [sync_v2/cmd_test.go](sync_v2/cmd_test.go)
- [sync_v2/table_test.go](sync_v2/table_test.go)

</details>



This document explains the database initialization and bootstrap process that occurs when Casdoor first starts up. It covers the creation of built-in entities, default configurations, the `init_data.json` template for automated deployments, and the sequence of operations that prepare the system for operation.

For information about ongoing data synchronization with external systems, see [9. Data Synchronization](). For configuration management during deployment, see [11.2 Configuration]().

## Initialization Process

Casdoor performs a two-phase initialization process when the database is first set up. The system creates essential built-in entities that serve as defaults and templates for normal operation. The `InitDb` function in `object/init.go` orchestrates this flow.

```mermaid
flowchart TD
    Start["System Startup"] --> InitDb["InitDb()"]
    InitDb --> CheckOrg["initBuiltInOrganization()"]
    
    CheckOrg -->|Returns False| Phase1["Phase 1: Core Entities"]
    Phase1 --> CreatePerm["initBuiltInPermission()"]
    Phase1 --> CreateProv["initBuiltInProvider()"]
    Phase1 --> CreateUser["initBuiltInUser()"]
    Phase1 --> CreateApp["initBuiltInApplication()"]
    Phase1 --> CreateCert["initBuiltInCert()"]
    Phase1 --> CreateLdap["initBuiltInLdap()"]
    
    CheckOrg -->|Returns True| Phase2Check["initBuiltInApiModel()"]
    CreateLdap --> Phase2Check
    
    Phase2Check -->|Returns False| Phase2["Phase 2: Authorization"]
    Phase2 --> CreateApiAdapter["initBuiltInApiAdapter()"]
    Phase2 --> CreateApiEnforcer["initBuiltInApiEnforcer()"]
    Phase2 --> CreateUserModel["initBuiltInUserModel()"]
    Phase2 --> CreateUserAdapter["initBuiltInUserAdapter()"]
    Phase2 --> CreateUserEnforcer["initBuiltInUserEnforcer()"]
    
    Phase2Check -->|Returns True| WebAuthn["initWebAuthn()"]
    CreateUserEnforcer --> WebAuthn
    WebAuthn --> Complete["Initialization Complete"]
```

**Database Initialization Flow**

Sources: [object/init.go:27-48]()

## Built-in Organization

The system creates a default organization named `built-in` that serves as the administrative container for all built-in entities. This organization has special privileges and cannot be deleted.

| Property | Value | Purpose |
|----------|--------|---------|
| Owner | `admin` | Administrative ownership |
| Name | `built-in` | Fixed identifier |
| DisplayName | `Built-in Organization` | Human-readable label |
| PasswordType | `bcrypt` | Default password hashing |
| InitScore | `2000` | Default user score |
| AccountItems | `GetDefaultAccountItems()` | Default visibility/edit rules |

The organization includes a comprehensive set of `AccountItem` objects that define which user fields are visible and modifiable:

```mermaid
graph LR
    subgraph "Account Item Rules"
        Public["Public View"]
        Self["Self Management"]
        Admin["Admin Only"]
        Immutable["Immutable"]
    end
    
    subgraph "User Fields (Code Entities)"
        BasicInfo["ID, Name, DisplayName, Avatar"]
        ContactInfo["Email, Phone, Country/Region"]
        SecurityInfo["Password, MFA, WebAuthn"]
        SystemInfo["UserType, Tag, Groups, Roles"]
    end
    
    BasicInfo --> Public
    ContactInfo --> Self
    SecurityInfo --> Self
    SystemInfo --> Admin
```

**Account Item Visibility Rules**

Sources: [object/init.go:115-152](), [object/init.go:50-113]()

## Automated Deployment via init_data.json

For automated or containerized deployments, Casdoor supports loading a complete initial state from a JSON file. This is controlled by the `InitFromFile` function.

### Template Structure
The `init_data.json.template` file provides a blueprint for this data. It allows pre-configuring:
- **Organizations**: Full configuration including `accountItems` [init_data.json.template:2-127]().
- **Applications**: Including `providers`, `signinMethods`, and `signupItems` [init_data.json.template:128-151]().
- **Users**: Admin and initial users with hashed passwords [init_data.json.template:181-224]().

### Implementation Logic
The `InitData` struct in `object/init_data.go` maps the JSON fields to backend models. When `InitFromFile` is called:
1. It reads the file path from the `initDataFile` configuration [object/init_data.go:59-62]().
2. It iterates through all entity types (Organizations, Providers, Applications, Users, etc.) and calls specific `initDefined...` functions [object/init_data.go:72-156]().
3. It ensures slices like `Tags` or `AccountItems` are initialized to empty slices if null in JSON [object/init_data.go:206-233]().

### Data Portability
Casdoor also provides utility functions to export the current database state back into an `init_data.json` format. The `DumpToFile` function in `object/init_data_dump.go` aggregates all system entities—from `Organizations` and `Users` to `Payments`, `Plans`, and `Subscriptions`—into a single `InitData` object for serialization [object/init_data_dump.go:19-193]().

Sources: [object/init_data.go:22-54](), [object/init_data.go:58-158](), [init_data.json.template:1-224](), [object/init_data_dump.go:159-193]()

## Authorization System Initialization

The second phase creates the authorization infrastructure using Casbin models and adapters. This logic ensures that even if the database is empty, the system can enforce basic access control.

### Models and Policies
- **API Model**: Controls API access permissions using pattern matching [object/init.go:38-45]().
- **User Model**: Manages user-level authorization policies [object/init.go:42-44]().
- **Adapters**: Connects Casbin to the database for policy persistence [object/init.go:40-43]().

```mermaid
classDiagram
    class InitDb {
        +initBuiltInApiModel()
        +initBuiltInApiAdapter()
        +initBuiltInApiEnforcer()
    }
    class ApiModel["Model (object.Model)"] {
        +Owner: "admin"
        +Name: "api-model-built-in"
    }
    class ApiAdapter["Adapter (object.Adapter)"] {
        +Owner: "admin"
        +Name: "api-adapter-built-in"
        +Table: "casbin_api_rule"
    }
    class ApiEnforcer["Enforcer (object.Enforcer)"] {
        +Owner: "admin"
        +Name: "api-enforcer-built-in"
    }
    InitDb --> ApiModel : "initBuiltInApiModel()"
    InitDb --> ApiAdapter : "initBuiltInApiAdapter()"
    InitDb --> ApiEnforcer : "initBuiltInApiEnforcer()"
    ApiEnforcer ..> ApiModel : "uses"
    ApiEnforcer ..> ApiAdapter : "uses"
```

**Code Entity Mapping for Authorization**

Sources: [object/init.go:38-45](), [object/init_data.go:29-40]()

## Security and Certificate Setup

The initialization process includes setting up a default certificate for JWT signing. This is handled by `initBuiltInCert`.

- **Built-in Certificate**: `cert-built-in` is created if no organization existed [object/init.go:34]().
- **CryptoAlgorithm**: Default is typically `RS256` for OIDC compatibility.
- **Automated Init**: `initBuiltInCert` is part of the core initialization sequence [object/init.go:34]().

Sources: [object/init.go:27-36]()

## Internationalization (i18n) Setup

While not strictly database data, the initial system state relies on loaded locales. The frontend uses `i18next` and detects language from `localStorage` or `navigator.language` [web/src/i18n.js:48-61]().

- **Backend Translation**: Managed via `i18n.Translate` and `c.T` calls [i18n/generate.go:38-39]().
- **Frontend Translation**: Managed via `i18next.t` [i18n/generate.go:37]().
- **Generation**: A test suite (`TestGenerateI18nFrontend`, `TestGenerateI18nBackend`) is used to synchronize keys across all supported languages [i18n/generate_test.go:21-51]().

Sources: [web/src/i18n.js:15-82](), [i18n/generate.go:30-40](), [i18n/generate_test.go:21-51]()

---

# Page: Payment and Subscription System

# Payment and Subscription System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/coupon.go](controllers/coupon.go)
- [controllers/order.go](controllers/order.go)
- [controllers/order_pay.go](controllers/order_pay.go)
- [controllers/payment.go](controllers/payment.go)
- [controllers/plan.go](controllers/plan.go)
- [controllers/pricing.go](controllers/pricing.go)
- [controllers/product.go](controllers/product.go)
- [controllers/subscription.go](controllers/subscription.go)
- [notification/cucloud.go](notification/cucloud.go)
- [notification/custom_http.go](notification/custom_http.go)
- [notification/provider.go](notification/provider.go)
- [notification/telegram.go](notification/telegram.go)
- [notification/wecom.go](notification/wecom.go)
- [object/coupon.go](object/coupon.go)
- [object/coupon_apply.go](object/coupon_apply.go)
- [object/notification.go](object/notification.go)
- [object/order.go](object/order.go)
- [object/order_pay.go](object/order_pay.go)
- [object/ormer_session.go](object/ormer_session.go)
- [object/payment.go](object/payment.go)
- [object/plan.go](object/plan.go)
- [object/pricing.go](object/pricing.go)
- [object/product.go](object/product.go)
- [object/product_test.go](object/product_test.go)
- [object/subscription.go](object/subscription.go)
- [pp/alipay.go](pp/alipay.go)
- [pp/dummy.go](pp/dummy.go)
- [pp/gc.go](pp/gc.go)
- [pp/paypal.go](pp/paypal.go)
- [pp/provider.go](pp/provider.go)
- [pp/stripe.go](pp/stripe.go)
- [pp/util.go](pp/util.go)
- [pp/wechatpay.go](pp/wechatpay.go)

</details>



Casdoor provides a comprehensive e-commerce and financial engine designed to handle product management, multi-step order processing, diverse payment gateway integrations, and subscription lifecycles. This system is integrated with the identity platform to allow organizations to monetize applications and services directly.

## System Overview

The payment system is built on several core entities:
*   **Products**: The items or services available for purchase [object/product.go:24-47]().
*   **Orders**: Records of a user's intent to purchase specific products [object/order_pay.go:106-123]().
*   **Payments**: The actual financial transactions processed through external providers [object/payment.go:25-62]().
*   **Subscriptions**: Recurring access rights linked to plans and pricing [object/subscription.go:24-49]().
*   **Transactions**: A ledger recording balance changes (recharges and purchases) [object/transaction.go:34-55]().

### Code Entity Mapping

The following diagram bridges the natural language concepts to the specific Go structs and React components used in the implementation.

**Entity to Code Mapping**
```mermaid
graph TD
    subgraph "Frontend_Space_(React)"
        Store["ProductStorePage.js"]
        Buy["ProductBuyPage.js"]
        Cart["CartListPage.js"]
        Pay["OrderPayPage.js"]
        TransList["TransactionListPage.js"]
    end

    subgraph "Backend_Space_(Golang)"
        Product["object.Product"]
        Order["object.Order"]
        Payment["object.Payment"]
        Sub["object.Subscription"]
        Trans["object.Transaction"]
        PP["pp.PaymentProvider_(Interface)"]
    end

    Store --> Product
    Buy --> Order
    Cart --> Order
    Pay --> Payment
    Payment -- "implements" --> PP
    Order -- "creates" --> Sub
    Payment -- "triggers" --> Trans
    TransList -- "manages" --> Trans
```
Sources: [web/src/ProductBuyPage.js:27-48](), [object/product.go:24-47](), [object/payment.go:25-62](), [pp/provider.go:76-81](), [web/src/PaymentListPage.js:27-49](), [object/transaction.go:34-55]()

## Product and Cart Management

Products are owned by organizations and define pricing, currency, and supported payment providers.

### Product Definition
A `Product` contains metadata such as `Price`, `Currency`, and `Quantity` (stock) [object/product.go:34-36](). It also supports a `Recharge` mode where the price is determined by the user at the time of purchase [object/product.go:38-40](). Casdoor validates that the selected payment provider supports the product's currency (e.g., Alipay only supports CNY) [object/product.go:189-205]().

### Shopping Cart Flow
The shopping cart is persisted in the `User` object's `cart` field [web/src/ProductBuyPage.js:170-174]().
1.  **Add to Cart**: Users add products via `ProductBuyPage.js` which updates the user's cart array [web/src/ProductBuyPage.js:160-210]().
2.  **Validation**: The system ensures all items in the cart share the same currency [web/src/ProductBuyPage.js:188-195]().
3.  **Order Placement**: The `PlaceOrder` function converts product information into a single `Order` object [object/order_pay.go:27-133]().

Sources: [object/product.go:24-47](), [web/src/ProductBuyPage.js:160-210](), [object/product.go:189-208](), [object/order_pay.go:27-133]()

## Order and Payment Flow

The payment process follows a state-machine transition from Order creation to Payment confirmation.

### 1. Placing an Order
The `PlaceOrder` function validates product availability, handles recharge logic, and calculates the total price including potential coupon discounts [object/order_pay.go:27-103](). It generates a unique order name using `util.GenerateTimeId()` [object/order_pay.go:105](). For non-recharge products, it checks for sufficient stock via `UpdateProductStock` [object/product.go:101-130]().

### 2. Executing Payment
When a user initiates payment, `PayOrder` is invoked [object/order_pay.go:135]().
*   **Provider Selection**: It retrieves the `pp.PaymentProvider` implementation (Alipay, WeChat Pay, PayPal, etc.) [object/order_pay.go:167-175]().
*   **Payment Creation**: A new `Payment` object is initialized in the `Created` state [object/order_pay.go:231-255]().
*   **Redirect**: The provider's `Pay` method returns a `PayUrl` where the user completes the transaction [pp/provider.go:77]().

### 3. Payment Notification (Webhook)
External providers notify Casdoor of success via the `notify-payment` endpoint [object/payment.go:214]().
*   **Verification**: The `Notify` method of the provider verifies the signature and status [pp/provider.go:78]().
*   **State Update**: If successful, the `Payment` state changes to `Paid` [pp/provider.go:20](), and the linked `Order` state is updated [object/payment.go:265-275]().

**Payment Sequence Diagram**
```mermaid
sequenceDiagram
    participant U as "User_(Browser)"
    participant C as "Casdoor_Backend"
    participant P as "Payment_Provider_(e.g._PayPal)"

    U->>C: PlaceOrder(reqProductInfos)
    C->>C: Create object.Order (State: Created)
    U->>C: PayOrder(providerName)
    C->>P: Pay(req)
    P-->>C: PayResp (PayUrl)
    C-->>U: Redirect to PayUrl
    U->>P: Authorize Payment
    P->>C: Webhook: notifyPayment(body)
    C->>C: verify_via_pp.PaymentProvider.Notify
    C->>C: Update object.Payment (State: Paid)
    C->>C: Update object.Order (State: Paid)
    C->>C: AddExternalPaymentTransaction()
```
Sources: [object/order_pay.go:27-133](), [object/order_pay.go:135-270](), [object/payment.go:214-240](), [pp/provider.go:76-81](), [object/transaction.go:204-221]()

## Subscription System

Casdoor supports recurring billing through Plans and Subscriptions.

### Plans and Pricing
*   **Plan**: Defines the billing `Period` (Monthly, Yearly) and whether the plan is `IsExclusive` [object/plan.go:24-42]().
*   **Pricing**: Links products to plans for specific organizational contexts [object/pricing.go:24-42]().

### Subscription Lifecycle
When an order contains a product with a `PricingName` and `PlanName`, `PayOrder` automatically creates a `Subscription` [object/order_pay.go:186-228]().
*   **Exclusivity**: If `plan.IsExclusive` is true, the system checks `HasActiveSubscriptionForPlan` before allowing a new one [object/order_pay.go:202-210]().
*   **Activation**: Subscriptions are created with a start and end time based on the plan's `Period` [object/order_pay.go:212]().
*   **Management**: Users can view and edit subscription details through the `SubscriptionEditPage` [web/src/SubscriptionEditPage.js:30-40]().

Sources: [object/order_pay.go:186-228](), [object/plan.go:24-42](), [object/subscription.go:24-49]()

## Financial Ledger and Invoicing

### Transaction Ledger
The `Transaction` object acts as a permanent record for every balance change.
*   **Categories**: Supports `Purchase` (spending balance) and `Recharge` (adding to balance) [object/transaction.go:29-32]().
*   **Balance Integration**: Adding a transaction triggers `updateBalanceForTransaction`, which modifies the user's or organization's balance in the database [object/transaction.go:151-178]().
*   **Internal vs External**: `AddInternalPaymentTransaction` validates balance impact before insertion [object/transaction.go:180-202](), while `AddExternalPaymentTransaction` handles funds coming from external providers [object/transaction.go:204-221]().

### Invoicing
Casdoor supports issuing invoices for completed payments.
*   **Data Structure**: The `Payment` object stores invoice details like `InvoiceType`, `InvoiceTitle`, `InvoiceTaxId`, and `InvoiceUrl` [object/payment.go:49-54]().
*   **Generation**: The `invoicePayment` backend call triggers the provider's `GetInvoice` method to generate a PDF or external invoice link [web/src/PaymentEditPage.js:95-103](), [pp/provider.go:79]().
*   **UI**: Users confirm invoice information in a modal before issuance in `PaymentEditPage.js` [web/src/PaymentEditPage.js:131-161]().

### Dashboard Analytics
The system tracks payment-related metrics for administrators.
*   **Data Aggregation**: `GetDashboard` collects counts for `subscription` and `transaction` over a 30-day window [object/get-dashboard.go:41-50]().
*   **Visualization**: `Dashboard.js` uses ECharts to render trends for transactions and subscriptions [web/src/basic/Dashboard.js:89-135]().

Sources: [object/transaction.go:34-55](), [object/transaction.go:151-221](), [object/payment.go:49-54](), [web/src/PaymentEditPage.js:131-161](), [object/get-dashboard.go:34-50](), [web/src/basic/Dashboard.js:89-135]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [authz/authz.go](authz/authz.go)
- [controllers/account.go](controllers/account.go)
- [controllers/auth.go](controllers/auth.go)
- [controllers/casbin_api.go](controllers/casbin_api.go)
- [controllers/enforcer.go](controllers/enforcer.go)
- [controllers/model.go](controllers/model.go)
- [controllers/permission.go](controllers/permission.go)
- [controllers/token.go](controllers/token.go)
- [controllers/types.go](controllers/types.go)
- [controllers/user.go](controllers/user.go)
- [controllers/verification.go](controllers/verification.go)
- [controllers/wellknown_oidc_discovery.go](controllers/wellknown_oidc_discovery.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [object/adapter_safe.go](object/adapter_safe.go)
- [object/check.go](object/check.go)
- [object/check_util.go](object/check_util.go)
- [object/enforcer.go](object/enforcer.go)
- [object/model.go](object/model.go)
- [object/permission.go](object/permission.go)
- [object/permission_enforcer.go](object/permission_enforcer.go)
- [object/provider.go](object/provider.go)
- [object/role.go](object/role.go)
- [object/token.go](object/token.go)
- [object/token_jwt.go](object/token_jwt.go)
- [object/token_oauth.go](object/token_oauth.go)
- [object/token_oauth_util.go](object/token_oauth_util.go)
- [object/token_standard_jwt.go](object/token_standard_jwt.go)
- [object/user.go](object/user.go)
- [object/user_util.go](object/user_util.go)
- [object/wellknown_oidc_discovery.go](object/wellknown_oidc_discovery.go)
- [routers/authz_filter.go](routers/authz_filter.go)
- [routers/auto_signin_filter.go](routers/auto_signin_filter.go)
- [routers/base.go](routers/base.go)
- [routers/cors_filter.go](routers/cors_filter.go)
- [routers/router.go](routers/router.go)
- [routers/static_filter.go](routers/static_filter.go)
- [routers/theme_filter.go](routers/theme_filter.go)
- [web/src/locales/de/data.json](web/src/locales/de/data.json)
- [web/src/locales/en/data.json](web/src/locales/en/data.json)
- [web/src/locales/es/data.json](web/src/locales/es/data.json)
- [web/src/locales/fr/data.json](web/src/locales/fr/data.json)
- [web/src/locales/ja/data.json](web/src/locales/ja/data.json)
- [web/src/locales/pt/data.json](web/src/locales/pt/data.json)
- [web/src/locales/tr/data.json](web/src/locales/tr/data.json)
- [web/src/locales/vi/data.json](web/src/locales/vi/data.json)
- [web/src/locales/zh/data.json](web/src/locales/zh/data.json)

</details>



This glossary provides technical definitions and code pointers for Casdoor-specific terminology, domain concepts, and architectural components. It is designed to assist onboarding engineers in navigating the codebase.

## Core Identity Entities

Casdoor follows a multi-tenant hierarchy where organizations own users and applications.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Organization** | The top-level tenant. It defines password policies, themes, and provides isolation for users and applications. | [object/organization.go:51-109]() |
| **User** | An identity belonging to an organization. Users store profile data, credentials, and social platform links. | [object/user.go:58-142]() |
| **Application** | A client that integrates with Casdoor. It defines allowed grant types, redirect URLs, and UI customization. | [web/src/locales/en/data.json:24-181]() |
| **Provider** | An external service integration (OAuth, SMS, Email, Storage, or Logging). | [web/src/locales/en/data.json:142-142]() |
| **Token** | Represents an active session or OAuth grant, containing access and refresh token hashes. | [object/token.go:26-49]() |

### Entity Relationship Diagram
This diagram maps the natural language hierarchy to the backend data structures.

"Natural Language Space to Code Entity Space: Identity Hierarchy"
```mermaid
graph TD
    subgraph "Code Entity Space (Backend Models)"
        Org["object.Organization"]
        App["object.Application"]
        Usr["object.User"]
        Tok["object.Token"]
    end

    Org -->|"owns"| Usr
    Org -->|"owns"| App
    App -->|"generates"| Tok
    Usr -->|"belongs to"| Org
    Tok -->|"references"| Usr
    Tok -->|"belongs to"| App
```
Sources: [object/organization.go:51-109](), [object/user.go:58-142](), [object/token.go:26-49]()

## Authentication & Session Concepts

### ManagedAccounts
A feature allowing a single Casdoor user to link multiple external identities (e.g., from different providers) to one account.
*   **ManagedAccount Struct**: Stores the provider name and the external user ID. [object/token_jwt.go:151-151]()
*   **User Mapping**: The `UserWithoutThirdIdp` struct (and the main `User` struct) includes a `ManagedAccounts` slice to track these links. [object/token_jwt.go:151-151]()

### Token Management
Casdoor handles JWTs and OAuth tokens through specialized structures.
*   **Claims**: The standard JWT payload which embeds the `User` object for "Fat Tokens". [object/token_jwt.go:28-40]()
*   **Token Hashing**: To protect tokens in the database, Casdoor stores a `sha256` hash of the Access/Refresh tokens in `AccessTokenHash` and `RefreshTokenHash`. [object/token.go:38-39]()
*   **getTokenHash**: The function responsible for generating the 64-character hex string hash using `sha256.Sum256`. [object/token.go:171-178]()

### Multi-Factor Authentication (MFA)
Casdoor supports several MFA methods, managed via organization settings.
*   **PreferredMfaType**: Stores the user's chosen MFA method (e.g., TOTP, SMS). [object/token_jwt.go:134-134]()
*   **RecoveryCodes**: A list of backup codes for account recovery if MFA is lost. [object/token_jwt.go:135-135]()

Sources: [object/token_jwt.go:28-151](), [object/token.go:38-178]()

## Authorization & Access Control

Casdoor utilizes **Casbin** for internal API protection and provides it as a service for applications.

### Internal Enforcers
*   **Global Enforcer**: The central `Enforcer` variable in the `authz` package is used for API-level permission checks. [authz/authz.go:27-27]()
*   **InitApi**: Initializes the global enforcer with a default set of permission rules for Casdoor's own RESTful API. [authz/authz.go:29-156]()
*   **IsAllowed**: The core function that determines if a subject (user) can perform an action on an object (API resource). [authz/authz.go:158-209]()

### API Routing & Filtering
The backend uses Beego for routing and custom filters for authorization.
*   **InitAPI**: Defines the RESTful namespace and route-to-controller mappings. [routers/router.go:32-117]()
*   **AuthzFilter**: A middleware-style filter that extracts the subject, object, and action from a request to perform an `IsAllowed` check. [routers/authz_filter.go:123-242]()

"Natural Language Space to Code Entity Space: Authorization & Routing"
```mermaid
graph LR
    subgraph "Natural Language"
        Request["Incoming HTTP Request"]
        AuthCheck["Permission Check"]
    end

    subgraph "Code Entity Space"
        Router["routers.InitAPI"]
        Filter["routers.AuthzFilter"]
        AuthzLogic["authz.IsAllowed"]
        Casbin["casbin.Enforcer"]
    end

    Request --> Router
    Router --> Filter
    Filter --> AuthzLogic
    AuthzLogic --> Casbin
    Casbin -->|decision| AuthCheck
```
Sources: [routers/router.go:32-117](), [authz/authz.go:27-209](), [routers/authz_filter.go:123-242]()

## MCP (Model Context Protocol) Integration
Casdoor includes support for MCP, allowing AI agents to interact with Casdoor as a tool server.
*   **MCP Server**: Represented by the `Server` object, defining endpoints and provider configurations. [object/server.go:24-46]()
*   **mcp.IsAllowed**: Special authorization logic for MCP requests, allowing specific paths like `tools/list` or `ping` by default. [authz/authz.go:159-165]()

Sources: [object/server.go:24-46](), [authz/authz.go:159-165]()

## Glossary of Technical Abbreviations

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **C14N10** | XML Canonicalization v1.0, used in SAML signatures. | [web/src/locales/en/data.json:70-71]() |
| **DPoP** | Demonstrating Proof-of-Possession at the Application Layer (RFC 9449). | [object/token.go:48-48]() |
| **PKCE** | Proof Key for Code Exchange, used to secure OAuth flows. Uses `codeChallenge` and `code_verifier`. | [object/token.go:44-44](), [controllers/auth.go:177-178]() |
| **Impersonation** | Allowing an admin to log in as another user for troubleshooting. | [routers/router.go:100-101]() |
| **SCIM** | System for Cross-domain Identity Management, supported for user provisioning. | [authz/authz.go:115-115]() |

Sources: [web/src/locales/en/data.json:70-71](), [object/token.go:44-48](), [controllers/auth.go:177-178](), [routers/router.go:100-101](), [authz/authz.go:115-115]()