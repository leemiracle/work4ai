<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · page 3 API and Resource Management · fetched 2026-11-13 -->

# API and Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/@n8n/api-types/src/dto/variables/__tests__/variable-write-public.dto.test.ts](packages/@n8n/api-types/src/dto/variables/__tests__/variable-write-public.dto.test.ts)
- [packages/@n8n/api-types/src/dto/variables/variable-write-public.dto.ts](packages/@n8n/api-types/src/dto/variables/variable-write-public.dto.ts)
- [packages/cli/src/abstract-server.ts](packages/cli/src/abstract-server.ts)
- [packages/cli/src/modules/mcp/__tests__/mcp-api-key.service.integration.test.ts](packages/cli/src/modules/mcp/__tests__/mcp-api-key.service.integration.test.ts)
- [packages/cli/src/modules/mcp/__tests__/mcp-api-key.service.public-api-disabled.integration.test.ts](packages/cli/src/modules/mcp/__tests__/mcp-api-key.service.public-api-disabled.integration.test.ts)
- [packages/cli/src/modules/token-exchange/services/__tests__/scoped-jwt.strategy.integration.test.ts](packages/cli/src/modules/token-exchange/services/__tests__/scoped-jwt.strategy.integration.test.ts)
- [packages/cli/src/modules/token-exchange/services/__tests__/scoped-jwt.strategy.test.ts](packages/cli/src/modules/token-exchange/services/__tests__/scoped-jwt.strategy.test.ts)
- [packages/cli/src/modules/token-exchange/services/scoped-jwt.strategy.ts](packages/cli/src/modules/token-exchange/services/scoped-jwt.strategy.ts)
- [packages/cli/src/public-api/__tests__/swagger-spec.test.ts](packages/cli/src/public-api/__tests__/swagger-spec.test.ts)
- [packages/cli/src/public-api/index.ts](packages/cli/src/public-api/index.ts)
- [packages/cli/src/public-api/swagger-spec.ts](packages/cli/src/public-api/swagger-spec.ts)
- [packages/cli/src/public-api/v1/controllers/variables.public.controller.ts](packages/cli/src/public-api/v1/controllers/variables.public.controller.ts)
- [packages/cli/src/public-api/v1/handlers/variables/spec/paths/deleteVariable.generated.yml](packages/cli/src/public-api/v1/handlers/variables/spec/paths/deleteVariable.generated.yml)
- [packages/cli/src/public-api/v1/handlers/variables/spec/paths/updateVariable.generated.yml](packages/cli/src/public-api/v1/handlers/variables/spec/paths/updateVariable.generated.yml)
- [packages/cli/src/scaling/__tests__/worker-server.test.ts](packages/cli/src/scaling/__tests__/worker-server.test.ts)
- [packages/cli/src/scaling/worker-server.ts](packages/cli/src/scaling/worker-server.ts)
- [packages/cli/src/server.ts](packages/cli/src/server.ts)
- [packages/cli/src/services/__tests__/api-key-auth.strategy.integration.test.ts](packages/cli/src/services/__tests__/api-key-auth.strategy.integration.test.ts)
- [packages/cli/src/services/__tests__/public-api-key.service.integration.test.ts](packages/cli/src/services/__tests__/public-api-key.service.integration.test.ts)
- [packages/cli/src/services/__tests__/public-api-key.service.test.ts](packages/cli/src/services/__tests__/public-api-key.service.test.ts)
- [packages/cli/src/services/__tests__/session-cookie-auth.strategy.integration.test.ts](packages/cli/src/services/__tests__/session-cookie-auth.strategy.integration.test.ts)
- [packages/cli/src/services/api-key-auth.strategy.ts](packages/cli/src/services/api-key-auth.strategy.ts)
- [packages/cli/src/services/session-cookie-auth.strategy.ts](packages/cli/src/services/session-cookie-auth.strategy.ts)
- [packages/cli/src/utils/health-endpoint.util.ts](packages/cli/src/utils/health-endpoint.util.ts)
- [packages/cli/test/integration/policy/workflow-start.policy.test.ts](packages/cli/test/integration/policy/workflow-start.policy.test.ts)
- [packages/cli/test/integration/public-api/variables.test.ts](packages/cli/test/integration/public-api/variables.test.ts)
- [packages/cli/test/integration/shared/types.ts](packages/cli/test/integration/shared/types.ts)
- [packages/cli/test/integration/shared/utils/test-server.ts](packages/cli/test/integration/shared/utils/test-server.ts)
- [packages/cli/test/unit/utils/health-endpoint.util.test.ts](packages/cli/test/unit/utils/health-endpoint.util.test.ts)
- [packages/frontend/editor-ui/src/app/composables/useBackendStatus.spec.ts](packages/frontend/editor-ui/src/app/composables/useBackendStatus.spec.ts)
- [packages/frontend/editor-ui/src/app/composables/useBackendStatus.ts](packages/frontend/editor-ui/src/app/composables/useBackendStatus.ts)

</details>



This page provides a high-level overview of the REST API architecture, resource management patterns, and authentication/authorization mechanisms in n8n. It describes how HTTP requests are processed through controllers and services, managing core resources such as workflows, executions, credentials, and users. As a parent page, it introduces the core architectural concepts and links to detailed child pages for each subdomain.

The REST API and backend service layers are implemented primarily within `packages/cli/src/` alongside shared packages like `@n8n/api-types` for data transfer objects (`[packages/@n8n/api-types/src/dto/variables/variable-write-public.dto.ts:1-25]()`) and `@n8n/permissions` for role and scope-based authorization.

| Subtopic | Child Page | Key Code Artifacts |
|----------|------------|-------------------|
| Workflows API and Service Layer | [3.1] | `WorkflowsController`, `WorkflowService`, `WorkflowRepository`, `WorkflowPublishedVersion` |
| Credentials API and Security | [3.2] | `CredentialsController`, `CredentialsService`, `CredentialsHelper`, OAuth modules |
| Execution Management API | [3.3] | `ExecutionService`, `ExecutionRepository`, `WaitTracker`, redaction modules |
| User Management and Authentication | [3.4] | `UsersController`, `AuthService`, local/LDAP/SAML/OIDC handlers, `AuthStrategyRegistry` |
| Project-Based Authorization and Sharing | [3.5] | `ProjectService`, `@n8n/permissions`, scope validation utilities |
| Dynamic Credentials and External Secrets | [3.6] | `ExternalSecretsService`, `SecretProviderManager` (Vault, AWS, 1Password) |
| Source Control and Environment Management | [3.7] | `SourceControlService`, `VariablesService`, CLI tools |
| Public API, DTOs and OpenAPI Specification | [3.8] | `PublicApiControllerRegistry`, OpenAPI specs, `@n8n/api-types` DTOs, `ApiKeyAuthStrategy` |

---

## API Architecture Overview

n8n's REST API is built on top of Express.js inside `AbstractServer` (`[packages/cli/src/abstract-server.ts:33-118]()`) following a structured controller-service-repository pattern. Incoming HTTP requests are intercepted by authentication strategies like `ApiKeyAuthStrategy` (`[packages/cli/src/services/api-key-auth.strategy.ts:21-74]()`), query parsers, and policy enforcement guards before reaching controller methods registered via `Server` (`[packages/cli/src/server.ts:35-80]`).

### Diagram: API Request Routing and Execution Pipeline
```mermaid
graph TB
    subgraph "Transport Layer"
        HTTPRequest["HTTP Request<br/>POST /api/v1/workflows"]
        AbstractServer["AbstractServer<br/>packages/cli/src/abstract-server.ts"]
    end
    subgraph "API Controller & Validation"
        Controller["WorkflowsController<br/>packages/cli/src/workflows/workflows.controller.ts"]
        ApiKeyAuth["ApiKeyAuthStrategy<br/>packages/cli/src/services/api-key-auth.strategy.ts"]
    end
    subgraph "Business & Persistence"
        WorkflowService["WorkflowService<br/>packages/@n8n/backend-services/"]
        WorkflowRepo["ApiKeyRepository<br/>packages/@n8n/db/"]
    end

    HTTPRequest --> AbstractServer
    AbstractServer --> ApiKeyAuth
    ApiKeyAuth --> Controller
    Controller --> WorkflowService
    WorkflowService --> WorkflowRepo
```
Sources: [packages/cli/src/abstract-server.ts:33-118](), [packages/cli/src/services/api-key-auth.strategy.ts:21-111]()

---

## Controller Architecture and Decorators

Controllers utilize class and method decorators to declare endpoints, request validation rules, and permission requirements. Public API routing is managed via `PublicApiControllerRegistry` (`[packages/cli/src/public-api/index.ts:123-127]()`), which dynamically loads annotated controllers and exposes OpenAPI documentation (`[packages/cli/src/public-api/index.ts:76-121]()`).

### Diagram: Controller Decorator Resolution to Code Entities
```mermaid
graph LR
    subgraph "Routing & Registry"
        Registry["PublicApiControllerRegistry<br/>packages/cli/src/public-api/public-api-controller.registry.ts"]
        Router["express.Router<br/>packages/cli/src/public-api/index.ts"]
    end
    subgraph "Authentication & Policy"
        AuthRegistry["AuthStrategyRegistry<br/>packages/cli/src/services/api-key-auth.strategy.ts"]
        ApiKeyStrat["ApiKeyAuthStrategy<br/>packages/cli/src/services/api-key-auth.strategy.ts"]
    end
    subgraph "Controller Implementation"
        Controller["WorkflowsController<br/>packages/cli/src/workflows/workflows.controller.ts"]
    end

    Registry --> Router
    Router --> AuthRegistry
    AuthRegistry --> ApiKeyStrat
    ApiKeyStrat --> Controller
```
Sources: [packages/cli/src/public-api/index.ts:76-127](), [packages/cli/src/services/api-key-auth.strategy.ts:21-111]()

---

## Subdomain Overviews

### 3.1 Workflows API and Service Layer
Workflows represent the primary automation construct in n8n. The API and service layer provide CRUD operations, version control, folder organization, activation/deactivation toggles, and workflow validation. For details, see [Workflows API and Service Layer](#3.1).

Sources: [packages/cli/src/server.ts:74-75](), [packages/cli/test/integration/shared/types.ts:1-69]()

### 3.2 Credentials API and Security
Credentials manage sensitive authentication parameters. The credential service handles secure encryption at rest, schema inspection, validation testing, and OAuth flows. For details, see [Credentials API and Security](#3.2).

Sources: [packages/cli/src/server.ts:63-64](), [packages/cli/test/integration/shared/types.ts:22-28]()

### 3.3 Execution Management API
Executions record workflow histories, tracking status, node outputs, and payload data. The execution API supports listing, retrieval, retry, cancellation, deletion, and data redaction policies. For details, see [Execution Management API](#3.3).

Sources: [packages/cli/src/server.ts:66](), [packages/cli/test/integration/shared/types.ts:41]()

### 3.4 User Management and Authentication
User accounts, authentication cookies, JWT handling via `JwtService` (`[packages/cli/src/services/api-key-auth.strategy.ts:25]()`), multi-factor authentication (MFA), password resets, and integrations with identity providers (LDAP, SAML, OIDC) are managed in this layer using `AuthStrategyRegistry` (`[packages/cli/test/integration/shared/utils/test-server.ts:182-192]()`). For details, see [User Management and Authentication](#3.4).

Sources: [packages/cli/src/server.ts:37-57](), [packages/cli/test/integration/shared/utils/test-server.ts:182-192]()

### 3.5 Project-Based Authorization and Sharing
Access control relies on global roles and project memberships defined in `@n8n/permissions`. Scopes govern resource operations across personal and team spaces. For details, see [Project-Based Authorization and Sharing](#3.5).

Sources: [packages/cli/src/server.ts:51](), [packages/cli/test/integration/shared/types.ts:46]()

### 3.6 Dynamic Credentials and External Secrets
External secret providers (Vault, AWS Secrets Manager, 1Password) integrate dynamically to resolve credentials at runtime. For details, see [Dynamic Credentials and External Secrets](#3.6).

Sources: [packages/cli/test/integration/shared/types.ts:38]()

### 3.7 Source Control and Environment Management
Git-based integration enables automated import/export of workflows, variables, and configuration state across promotion environments. For details, see [Source Control and Environment Management](#3.7).

Sources: [packages/cli/test/integration/shared/types.ts:30]()

### 3.8 Public API, DTOs and OpenAPI Specification
The `/api/v1` public API is built on decorator-driven controllers, TypeScript DTOs from `@n8n/api-types`, API key scopes verified by `ApiKeyAuthStrategy` (`[packages/cli/src/services/api-key-auth.strategy.ts:21-74]()`), and automatic OpenAPI spec generation via `createLazySwaggerMiddleware` (`[packages/cli/src/public-api/index.ts:76-121]()`). For details, see [Public API, DTOs and OpenAPI Specification](#3.8).

Sources: [packages/cli/src/public-api/index.ts:1-127](), [packages/cli/src/services/api-key-auth.strategy.ts:21-74]()

---

