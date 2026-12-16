<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 1 Overview · fetched 2026-11-13 -->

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

