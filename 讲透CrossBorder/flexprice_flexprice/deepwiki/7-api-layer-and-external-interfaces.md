<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 7 API Layer and External Interfaces · fetched 2026-11-17 -->

# API Layer and External Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [cmd/server/main.go](cmd/server/main.go)
- [docs/swagger/docs.go](docs/swagger/docs.go)
- [docs/swagger/swagger-3-0.json](docs/swagger/swagger-3-0.json)
- [docs/swagger/swagger.json](docs/swagger/swagger.json)
- [docs/swagger/swagger.yaml](docs/swagger/swagger.yaml)
- [internal/api/router.go](internal/api/router.go)

</details>



## Purpose and Scope

The API Layer serves as the HTTP interface for FlexPrice, implementing a RESTful API using the Gin web framework. This layer is responsible for:

- **Request Routing**: Mapping HTTP requests to appropriate handler functions via `NewRouter` [internal/api/router.go:79-90]().
- **Authentication & Authorization**: Validating API keys, session tokens, and permissions using `AuthenticateMiddleware`, `GuestAuthenticateMiddleware`, and `RequirePermission` [internal/api/router.go:124-128](), [internal/api/router.go:142]().
- **Request Validation**: Binding and validating incoming request payloads using DTOs and struct-level validation via `validator.NewValidator` [cmd/server/main.go:83-84]().
- **Multi-Tenancy & Security**: Extracting context, applying request IDs, DB writer pinning, tracing (`otelgin`), Pyroscope profiling, and security headers [internal/api/router.go:99-122]().
- **API Documentation**: Serving OpenAPI specifications generated from code annotations [cmd/server/main.go:57-70](), [docs/swagger/docs.go:7-23]().
- **SDK Generation & External Interfaces**: Supporting automated client library generation for multiple languages via Speakeasy and integrating with external SaaS providers.

The API layer acts as a thin adapter, translating HTTP semantics into domain service calls while ensuring strict isolation between tenants and environments.

For details, see:
- [API Router and Endpoint Organization](#7.1)
- [Authentication and Authorization](#7.2)
- [Data Transfer Objects and Validation](#7.3)
- [External System Integrations](#7.4)
- [OpenAPI Documentation and Specification](#7.5)
- [SDK Generation and Publishing](#7.6)
- [AI-Assisted Pricing Configuration](#7.7)

Sources: [internal/api/router.go:79-166](), [cmd/server/main.go:57-84](), [docs/swagger/docs.go:7-23]()

---

## API Architecture Overview

The API layer follows a structured flow where requests pass through a standardized middleware pipeline before reaching resource-specific handlers defined in the `Handlers` struct [internal/api/router.go:19-77]().

### Request Lifecycle Diagram

```mermaid
graph TB
    Client["HTTP Client"]
    Router["api.NewRouter()<br/>*gin.Engine"]
    
    subgraph "Middleware Pipeline"
        RequestID["middleware.RequestIDMiddleware"]
        Logging["middleware.LoggingMiddleware"]
        Tracing["middleware.TracingMiddleware"]
        Auth["middleware.AuthenticateMiddleware"]
        EnvAccess["middleware.EnvAccessMiddleware"]
    end
    
    subgraph "api.Handlers (v1)"
        InvoiceHandler["v1.InvoiceHandler"]
        EventsHandler["v1.EventsHandler"]
        SubscriptionHandler["v1.SubscriptionHandler"]
        OtherHandlers["... 70+ Handlers"]
    end
    
    subgraph "DTO & Validation"
        DTO["v1.CreateWalletRequest"]
        Validator["validator.ValidateRequest"]
    end
    
    subgraph "Service Layer"
        DomainService["service.WalletService"]
    end
    
    Client -->|"HTTP Request"| Router
    Router --> RequestID
    RequestID --> Logging
    Logging --> Tracing
    Tracing --> Auth
    Auth --> EnvAccess
    
    EnvAccess --> InvoiceHandler
    InvoiceHandler --> DTO
    DTO --> Validator
    Validator --> DomainService
```

**Diagram: Request Flow from HTTP to Service Layer**

Sources: [internal/api/router.go:79-122](), [internal/api/router.go:19-77]()

### Code Entity Mapping

The following diagram maps the logical API components to their specific code definitions within the FlexPrice codebase.

```mermaid
classDiagram
    class GinRouter {
        <<internal/api/router.go>>
        +NewRouter()
        +Handlers handlers
    }
    class Middleware {
        <<internal/rest/middleware/auth.go>>
        +AuthenticateMiddleware()
        +GuestAuthenticateMiddleware()
    }
    class Handlers {
        <<internal/api/router.go>>
        +AuthHandler
        +SubscriptionHandler
        +AIPricingHandler
        +CustomerPortalHandler
        +InvoiceHandler
        +CheckoutSessionHandler
        +WalletHandler
    }
    class Configuration {
        <<internal/config/config.go>>
        +DeploymentConfig
        +ServerConfig
        +AuthConfig
        +GeminiConfig
    }

    GinRouter --> Middleware : "Uses"
    GinRouter --> Handlers : "Routes to"
    GinRouter --> Configuration : "Injected with"
```

**Diagram: API Layer Code Entities**

Sources: [internal/api/router.go:19-77](), [internal/config/config.go:24-75](), [cmd/server/main.go:87]()

---

## API Router and Endpoint Organization (#7.1)

The Gin router is organized into functional groups to apply middleware selectively and segregate traffic by access level. Public routes handle unauthenticated entry points like signup, login, and SAML metadata/callbacks [internal/api/router.go:142-166](), while private routes handle authenticated operational APIs.

For details, see [API Router and Endpoint Organization](#7.1).

Sources: [internal/api/router.go:79-166]()

---

## Authentication and Authorization (#7.2)

FlexPrice implements a multi-tiered security model combining API key/JWT validation with RBAC permissions and environment access controls [internal/api/router.go:124-128](). Enterprise authentication additionally supports SAML SSO workflows through dedicated metadata, login, and ACS routes [internal/api/router.go:158-164]().

For details, see [Authentication and Authorization](#7.2).

Sources: [internal/api/router.go:124-128](), [internal/api/router.go:158-164]()

---

## Data Transfer Objects and Validation (#7.3)

API interactions are strictly typed using Data Transfer Objects (DTOs) bound from JSON requests. Validation is enforced using struct-level validation rules via the validator package [cmd/server/main.go:84](), transforming incoming data into domain-ready structs via conversion methods.

For details, see [Data Transfer Objects and Validation](#7.3).

Sources: [cmd/server/main.go:84]()

---

## External System Integrations (#7.4)

FlexPrice communicates with external systems for billing, payments, and CRM functionality via dedicated handlers (`ConnectionHandler`, `MarketplaceHandler`, `IntegrationHandler`) [internal/api/router.go:29-30](), [internal/api/router.go:55](). These handlers manage external sync, marketplace reporting, and webhooks.

For details, see [External System Integrations](#7.4).

Sources: [internal/api/router.go:29-30](), [internal/api/router.go:55]()

---

## OpenAPI Documentation and Specification (#7.5)

API specifications are maintained via Swaggo annotations on `cmd/server/main.go` [cmd/server/main.go:57-70]() and exported to Swagger 2.0 (`docs/swagger/swagger.json`) [docs/swagger/swagger.json:1-19]() and OpenAPI 3.0 (`docs/swagger/swagger-3-0.json`) [docs/swagger/swagger-3-0.json:1-24]() formats using Makefile targets (`make swagger`) [Makefile:13-51]().

For details, see [OpenAPI Documentation and Specification](#7.5).

Sources: [cmd/server/main.go:57-70](), [docs/swagger/swagger.json:1-19](), [docs/swagger/swagger-3-0.json:1-24](), [Makefile:13-51]()

---

## SDK Generation and Publishing (#7.6)

Client SDKs are automatically generated and published for multiple programming languages (Go, Python, TypeScript, and MCP) utilizing the Speakeasy workflow driven by the OpenAPI 3.0 specification [docs/swagger/swagger-3-0.json:1-24](), [.gitignore:88-111]().

For details, see [SDK Generation and Publishing](#7.6).

Sources: [docs/swagger/swagger-3-0.json:1-24](), [.gitignore:88-111]()

---

## AI-Assisted Pricing Configuration (#7.7)

FlexPrice features an AI pricing assistant powered by `AIPricingHandler` [internal/api/router.go:75]() and `GeminiPricingService`, which proxies requests to Google Gemini LLMs to parse natural-language pricing requirements into structured JSON schemas.

For details, see [AI-Assisted Pricing Configuration](#7.7).

Sources: [internal/api/router.go:75]()

---

