<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 11 Integrations and Extensions · fetched 2026-11-17 -->

# Integrations and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugins/integration-ai/src/index.ts](packages/plugins/integration-ai/src/index.ts)
- [packages/plugins/integration-ai/src/lib/integration-ai.controller.ts](packages/plugins/integration-ai/src/lib/integration-ai.controller.ts)
- [packages/plugins/integration-ai/src/lib/integration-ai.module.ts](packages/plugins/integration-ai/src/lib/integration-ai.module.ts)
- [packages/plugins/integration-ai/src/lib/integration-ai.plugin.ts](packages/plugins/integration-ai/src/lib/integration-ai.plugin.ts)

</details>



## Purpose and Scope

This document explains the plugin architecture and integration capabilities of the Ever Gauzy platform. It covers how the system extends core functionality through a plugin-based architecture, integrates with external services, and provides AI-powered features. The plugin system allows modular addition of features without modifying core packages, while integrations connect the platform to third-party services for authentication, analytics, job search, and automation.

For implementation details of specific integration types, see:
- Plugin architecture and loading mechanisms: [Plugin Architecture and Loading](#11.1)
- External service integrations (GitHub, Upwork, Hubstaff, etc.): [Third-Party Service Integrations](#11.2)
- Analytics and monitoring tools (Sentry, PostHog, OpenTelemetry): [Analytics and Monitoring Integrations](#11.3)
- AI capabilities and job matching: [Gauzy AI and Job Search Integration](#11.4)

---

## Plugin System Architecture

The Ever Gauzy platform implements a plugin-based architecture that allows extending core functionality without modifying the base codebase. Plugins are self-contained modules located in `packages/plugins/` that implement lifecycle interfaces and register with the core application during bootstrap.

### Plugin Structure

```mermaid
graph TB
    subgraph "Plugin Package Structure"
        PluginRoot["packages/plugins/integration-ai/"]
        PluginIndex["src/index.ts<br/>Public API"]
        PluginClass["src/lib/integration-ai.plugin.ts<br/>IntegrationAIPlugin"]
        PluginModule["src/lib/integration-ai.module.ts<br/>IntegrationAIModule"]
        PluginController["src/lib/integration-ai.controller.ts<br/>IntegrationAIController"]
        PluginService["src/lib/integration-ai.service.ts<br/>IntegrationAIService"]
        
        PluginRoot --> PluginIndex
        PluginIndex --> PluginClass
        PluginIndex --> PluginModule
        PluginModule --> PluginController
        PluginModule --> PluginService
    end
    
    subgraph "Core Plugin System"
        PluginDecorator["@Plugin()<br/>Decorator"]
        PluginInterfaces["IOnPluginBootstrap<br/>IOnPluginDestroy"]
        GauzyCorePlugin["@gauzy/plugin<br/>Base Infrastructure"]
    end
    
    subgraph "NestJS Integration"
        AppModule["apps/api/src/app/app.module.ts"]
        DynamicModules["Dynamic Module Loading"]
        NestContainer["NestJS Module Container"]
    end
    
    PluginClass -.implements.-> PluginInterfaces
    PluginClass -.decorated by.-> PluginDecorator
    PluginClass --> PluginModule
    
    PluginDecorator --> GauzyCorePlugin
    PluginInterfaces --> GauzyCorePlugin
    
    AppModule --> DynamicModules
    DynamicModules --> PluginModule
    PluginModule --> NestContainer
```

**Sources**: [packages/plugins/integration-ai/src/index.ts:1-7](), [packages/plugins/integration-ai/src/lib/integration-ai.plugin.ts:1-32](), [packages/plugins/integration-ai/src/lib/integration-ai.module.ts:1-53]()

### Plugin Lifecycle

Plugins implement lifecycle interfaces that are invoked during application startup and shutdown. The `IOnPluginBootstrap` interface provides a hook for initialization logic, while `IOnPluginDestroy` allows cleanup operations.

| Lifecycle Hook | Interface | When Called | Purpose |
|----------------|-----------|-------------|---------|
| `onPluginBootstrap()` | `IOnPluginBootstrap` | Application startup | Initialize plugin resources, register services, configure integrations |
| `onPluginDestroy()` | `IOnPluginDestroy` | Application shutdown | Clean up resources, close connections, persist state |

**Example: IntegrationAIPlugin Lifecycle Implementation**

The `IntegrationAIPlugin` demonstrates the basic plugin structure:

```typescript
@Plugin({
    imports: [IntegrationAIModule]
})
export class IntegrationAIPlugin implements IOnPluginBootstrap, IOnPluginDestroy {
    onPluginBootstrap(): void | Promise<void> {
        // Called during plugin initialization
    }
    
    onPluginDestroy(): void | Promise<void> {
        // Called during plugin shutdown
    }
}
```

The `@Plugin()` decorator registers the plugin with the core system and specifies the NestJS module to import. The module contains all controllers, services, and providers required by the plugin.

**Sources**: [packages/plugins/integration-ai/src/lib/integration-ai.plugin.ts:5-31]()

---

## Integration Module Pattern

Integration plugins follow a consistent module pattern that includes controllers for HTTP endpoints, services for business logic, middleware for request processing, and event subscribers for reacting to system events.

### Integration Module Components

```mermaid
graph LR
    subgraph "IntegrationAIModule"
        Controller["IntegrationAIController<br/>/integration/ai"]
        Service["IntegrationAIService<br/>CRUD Operations"]
        AnalysisService["IntegrationAIAnalysisService<br/>AI Analysis"]
        Middleware["IntegrationAIMiddleware<br/>Request Processing"]
        EventSubscriber["IntegrationAIEventSubscriber<br/>Event Handling"]
    end
    
    subgraph "Core Modules"
        IntegrationTenantModule["IntegrationTenantModule<br/>Tenant Association"]
        IntegrationModule["IntegrationModule<br/>Base Integration"]
        RolePermissionModule["RolePermissionModule<br/>Access Control"]
        PluginCommonModule["PluginCommonModule<br/>Shared Utilities"]
    end
    
    subgraph "Guards"
        TenantPermissionGuard["TenantPermissionGuard<br/>Multi-tenant Access"]
        PermissionGuard["PermissionGuard<br/>Action Authorization"]
    end
    
    Controller --> Service
    Controller --> TenantPermissionGuard
    Controller --> PermissionGuard
    Service --> IntegrationTenantModule
    Service --> IntegrationModule
    Middleware --> Service
    EventSubscriber --> AnalysisService
    
    IntegrationAIModule --> RolePermissionModule
    IntegrationAIModule --> IntegrationTenantModule
    IntegrationAIModule --> PluginCommonModule
```

**Sources**: [packages/plugins/integration-ai/src/lib/integration-ai.module.ts:1-53]()

### Module Configuration

The `IntegrationAIModule` demonstrates how plugins configure themselves:

**Imports**: Core dependencies required by the plugin
- `RolePermissionModule` - Permission checking
- `IntegrationTenantModule` - Multi-tenant integration management
- `IntegrationModule` - Base integration functionality
- `GauzyAIModule.forRoot()` - AI service configuration
- `PluginCommonModule` - Shared plugin utilities
- `CqrsModule` - Command/Query pattern support

**Providers**: Services and utilities specific to this integration
- `IntegrationAIService` - Main integration service
- `IntegrationAIAnalysisService` - AI analysis operations
- `IntegrationAIMiddleware` - Request processing middleware
- `IntegrationAIEventSubscriber` - Event handling

**Controllers**: HTTP endpoint handlers
- `IntegrationAIController` - REST API at `/integration/ai`

**Sources**: [packages/plugins/integration-ai/src/lib/integration-ai.module.ts:11-27]()

---

## Middleware and Route Protection

Integration plugins use middleware to intercept requests and apply integration-specific logic before controllers handle them. The middleware pattern allows authentication, validation, and transformation of requests.

### Middleware Registration

```mermaid
graph TB
    subgraph "HTTP Request Flow"
        Request["HTTP Request"]
        IntegrationAIMiddleware["IntegrationAIMiddleware"]
        Controller["Route Controller"]
    end
    
    subgraph "Protected Routes"
        EmployeeJob["/employee-job<br/>GET"]
        JobApply["/employee-job/apply<br/>POST"]
        JobUpdate["/employee-job/updateApplied<br/>POST"]
        JobHide["/employee-job/hide<br/>POST"]
        JobPreProcess["/employee-job/pre-process<br/>POST"]
        JobApplication["/employee-job/application/:id<br/>GET"]
        GenerateProposal["/employee-job/generate-proposal/:id<br/>POST"]
        JobStatistics["/employee-job/statistics<br/>GET"]
        JobSearchStatus["/employee-job/:id/job-search-status<br/>PUT"]
        JobPreset["/job-preset<br/>POST, GET"]
        JobCriterion["/job-preset/employee/:id/criterion<br/>POST"]
        Screenshot["/timesheet/screenshot<br/>POST"]
    end
    
    Request --> IntegrationAIMiddleware
    IntegrationAIMiddleware --> EmployeeJob
    IntegrationAIMiddleware --> JobApply
    IntegrationAIMiddleware --> JobUpdate
    IntegrationAIMiddleware --> JobHide
    IntegrationAIMiddleware --> JobPreProcess
    IntegrationAIMiddleware --> JobApplication
    IntegrationAIMiddleware --> GenerateProposal
    IntegrationAIMiddleware --> JobStatistics
    IntegrationAIMiddleware --> JobSearchStatus
    IntegrationAIMiddleware --> JobPreset
    IntegrationAIMiddleware --> JobCriterion
    IntegrationAIMiddleware --> Screenshot
    
    EmployeeJob --> Controller
    JobApply --> Controller
    JobUpdate --> Controller
```

The `IntegrationAIMiddleware` is applied to specific routes that require AI integration functionality. This includes job search endpoints (`/employee-job/*`), job preset management (`/job-preset`), and screenshot analysis (`/timesheet/screenshot`).

**Sources**: [packages/plugins/integration-ai/src/lib/integration-ai.module.ts:33-51]()

---

## Integration Controller Pattern

Integration controllers expose REST API endpoints for managing integration configuration and triggering integration operations. They enforce permission-based access control using NestJS guards.

### Controller Structure

```mermaid
graph LR
    subgraph "IntegrationAIController"
        CreateEndpoint["POST /integration/ai<br/>create()"]
        UpdateEndpoint["PUT /integration/ai/:id<br/>update()"]
    end
    
    subgraph "Guards"
        TenantPermissionGuard["@UseGuards(TenantPermissionGuard)"]
        PermissionGuard["@UseGuards(PermissionGuard)"]
        CreatePermission["@Permissions(INTEGRATION_ADD)"]
        UpdatePermission["@Permissions(INTEGRATION_EDIT)"]
    end
    
    subgraph "Service Layer"
        IntegrationAIService["IntegrationAIService<br/>create(), update()"]
    end
    
    subgraph "Data Models"
        CreateInput["IIntegrationAICreateInput"]
        UpdateInput["IIntegrationTenantUpdateInput"]
        IntegrationTenant["IIntegrationTenant"]
    end
    
    CreateEndpoint --> CreatePermission
    UpdateEndpoint --> UpdatePermission
    CreatePermission --> TenantPermissionGuard
    UpdatePermission --> TenantPermissionGuard
    TenantPermissionGuard --> PermissionGuard
    
    CreateEndpoint --> IntegrationAIService
    UpdateEndpoint --> IntegrationAIService
    
    CreateInput --> CreateEndpoint
    UpdateInput --> UpdateEndpoint
    IntegrationAIService --> IntegrationTenant
```

**Sources**: [packages/plugins/integration-ai/src/lib/integration-ai.controller.ts:1-64]()

### Permission Requirements

Integration endpoints require specific permissions defined in `PermissionsEnum`:

| Endpoint | HTTP Method | Permission Required | Purpose |
|----------|-------------|-------------------|---------|
| `/integration/ai` | POST | `INTEGRATION_ADD` | Create new AI integration for tenant |
| `/integration/ai/:id` | PUT | `INTEGRATION_EDIT` | Update existing AI integration configuration |

Both endpoints enforce multi-tenant isolation through `TenantPermissionGuard`, ensuring users can only access integrations within their tenant scope.

**Sources**: [packages/plugins/integration-ai/src/lib/integration-ai.controller.ts:14-16,33-34,55-56]()

### Integration Data Models

**Create Input** (`IIntegrationAICreateInput`):
Used when creating a new integration, contains configuration settings specific to the integration type.

**Update Input** (`IIntegrationTenantUpdateInput`):
Used when updating integration settings, includes tenant ID and updated configuration values.

**Integration Tenant** (`IIntegrationTenant`):
Returned entity representing the association between an integration and a tenant, including configuration, status, and metadata.

**Sources**: [packages/plugins/integration-ai/src/lib/integration-ai.controller.ts:3-9,35-36,59-61]()

---

## Multi-Tenant Integration Management

Integrations are tenant-aware, meaning each tenant (organization) can configure their own integration settings independently. This allows different organizations using the same Gauzy instance to have separate API keys, configurations, and enabled features.

### Integration Tenant Relationship

```mermaid
erDiagram
    Tenant ||--o{ IntegrationTenant : "has many"
    Integration ||--o{ IntegrationTenant : "has many"
    Organization ||--o{ IntegrationTenant : "configured for"
    
    Tenant {
        uuid id
        string name
    }
    
    Integration {
        uuid id
        string name
        string provider
    }
    
    IntegrationTenant {
        uuid id
        uuid tenantId
        uuid organizationId
        uuid integrationId
        boolean isActive
        json settings
    }
    
    Organization {
        uuid id
        uuid tenantId
        string name
    }
```

The `IntegrationTenant` entity bridges the gap between integrations and tenants:
- **Tenant Isolation**: Each tenant has their own integration configurations
- **Organization Scoping**: Integrations can be enabled at the organization level
- **Settings Storage**: Integration-specific configuration (API keys, options) stored as JSON
- **Status Management**: Integrations can be activated/deactivated per tenant

**Sources**: [packages/plugins/integration-ai/src/lib/integration-ai.controller.ts:6,35,60]()

---

## Integration Service Responsibilities

Integration services handle the business logic for managing integrations, including CRUD operations, configuration validation, and interaction with external APIs.

### Service Architecture

```mermaid
graph TB
    subgraph "IntegrationAIService"
        CreateMethod["create(input: IIntegrationAICreateInput)"]
        UpdateMethod["update(id: ID, input: IIntegrationTenantUpdateInput)"]
        ValidateConfig["validateConfiguration()"]
        TestConnection["testConnection()"]
    end
    
    subgraph "Dependencies"
        IntegrationTenantModule["IntegrationTenantModule"]
        IntegrationModule["IntegrationModule"]
        GauzyAIModule["GauzyAIModule"]
    end
    
    subgraph "Database Layer"
        IntegrationTenantRepository["IntegrationTenant Repository"]
        IntegrationRepository["Integration Repository"]
    end
    
    subgraph "External Service"
        GauzyAIAPI["Gauzy AI GraphQL API"]
    end
    
    CreateMethod --> ValidateConfig
    CreateMethod --> IntegrationTenantRepository
    UpdateMethod --> ValidateConfig
    UpdateMethod --> IntegrationTenantRepository
    TestConnection --> GauzyAIAPI
    
    IntegrationAIService --> IntegrationTenantModule
    IntegrationAIService --> IntegrationModule
    IntegrationAIService --> GauzyAIModule
```

**Typical Service Responsibilities**:
1. **Configuration Management**: Validate and store integration settings
2. **Connection Testing**: Verify credentials and connectivity to external services
3. **Token Management**: Handle OAuth tokens, refresh tokens, and API keys
4. **Error Handling**: Gracefully handle external service failures
5. **Audit Logging**: Track integration usage and modifications

**Sources**: [packages/plugins/integration-ai/src/lib/integration-ai.controller.ts:18,36,61]()

---

## Plugin Loading and Discovery

The plugin system automatically discovers and loads plugins during application bootstrap. The API server scans the `packages/plugins/` directory and registers all plugins decorated with `@Plugin()`.

### Plugin Registration Flow

```mermaid
sequenceDiagram
    participant AppBootstrap as "apps/api/src/main.ts"
    participant PluginSystem as "@gauzy/plugin<br/>Plugin System"
    participant PluginDiscovery as "Plugin Discovery"
    participant IntegrationAIPlugin as "IntegrationAIPlugin"
    participant IntegrationAIModule as "IntegrationAIModule"
    participant NestContainer as "NestJS Container"
    
    AppBootstrap->>PluginSystem: bootstrap()
    PluginSystem->>PluginDiscovery: scanPluginDirectory()
    PluginDiscovery->>PluginDiscovery: Find @Plugin() classes
    PluginDiscovery-->>IntegrationAIPlugin: Discover
    
    PluginSystem->>IntegrationAIPlugin: new IntegrationAIPlugin()
    PluginSystem->>IntegrationAIPlugin: onPluginBootstrap()
    IntegrationAIPlugin->>IntegrationAIPlugin: Log bootstrap message
    
    PluginSystem->>IntegrationAIModule: Import module
    IntegrationAIModule->>IntegrationAIModule: configure(consumer)
    IntegrationAIModule->>NestContainer: Register middleware
    IntegrationAIModule->>NestContainer: Register controllers
    IntegrationAIModule->>NestContainer: Register providers
    
    NestContainer-->>PluginSystem: Module ready
    PluginSystem-->>AppBootstrap: Plugin loaded
```

**Sources**: [packages/plugins/integration-ai/src/lib/integration-ai.plugin.ts:8-31](), [packages/plugins/integration-ai/src/lib/integration-ai.module.ts:28-51]()

---

## Common Integration Patterns

### Pattern 1: OAuth Integration

Many integrations use OAuth 2.0 for authentication. The typical flow:

1. User initiates OAuth flow from UI
2. Redirect to external service authorization page
3. Callback with authorization code
4. Exchange code for access/refresh tokens
5. Store tokens in `IntegrationTenant.settings`
6. Use tokens for API calls

### Pattern 2: API Key Integration

Simpler integrations use API keys:

1. User enters API key in settings UI
2. Frontend posts to `/integration/:type`
3. Backend validates key by test API call
4. Store encrypted key in `IntegrationTenant.settings`
5. Use key in request headers for external API calls

### Pattern 3: Webhook Integration

For receiving events from external services:

1. Plugin registers webhook endpoint during bootstrap
2. Generate unique webhook URL with security token
3. Register URL with external service
4. Validate incoming webhook signatures
5. Process webhook payload and update internal state
6. Return 200 OK to acknowledge receipt

### Pattern 4: Polling Integration

For services without webhooks:

1. Plugin schedules periodic job (using `@nestjs/schedule`)
2. Job queries external API for changes
3. Compare with local state to detect updates
4. Process new/changed records
5. Update sync timestamp

**Sources**: General pattern knowledge from architecture diagrams

---

## Integration Configuration Storage

Integration settings are stored as JSON in the `IntegrationTenant.settings` field, allowing flexible per-tenant configuration without schema changes.

### Settings Structure Example

```json
{
  "apiKey": "encrypted_value",
  "apiSecret": "encrypted_value",
  "webhookUrl": "https://api.gauzy.co/webhook/abc123",
  "enabled": true,
  "features": {
    "jobMatching": true,
    "proposalGeneration": true,
    "screenshotAnalysis": false
  },
  "syncInterval": 300,
  "lastSyncAt": "2024-01-15T10:30:00Z"
}
```

**Configuration Best Practices**:
- **Encryption**: Sensitive values (API keys, tokens) are encrypted at rest
- **Validation**: Settings are validated against a schema during creation/update
- **Defaults**: Plugins provide default settings for optional configuration
- **Migration**: Settings schema versioning allows backward compatibility

---

## Summary

The Ever Gauzy integration system provides a flexible, secure, and scalable architecture for extending platform functionality:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| Plugin Decorator | Register plugins with core system | `@Plugin()` decorator from `@gauzy/plugin` |
| Plugin Lifecycle | Initialize and cleanup plugin resources | `IOnPluginBootstrap`, `IOnPluginDestroy` interfaces |
| Integration Module | NestJS module containing integration logic | `packages/plugins/*/src/lib/*.module.ts` |
| Integration Controller | REST endpoints for configuration | `packages/plugins/*/src/lib/*.controller.ts` |
| Integration Service | Business logic and external API calls | `packages/plugins/*/src/lib/*.service.ts` |
| Integration Middleware | Request processing and validation | `packages/plugins/*/src/lib/*.middleware.ts` |
| Multi-Tenant Support | Isolated configuration per tenant | `IntegrationTenant` entity, guards |

For detailed documentation on specific integration types, refer to the subsections:
- [Plugin Architecture and Loading](#11.1) - Plugin system internals
- [Third-Party Service Integrations](#11.2) - External service connections
- [Analytics and Monitoring Integrations](#11.3) - Telemetry and error tracking
- [Gauzy AI and Job Search Integration](#11.4) - AI-powered features

**Sources**: [packages/plugins/integration-ai/src/index.ts:1-7](), [packages/plugins/integration-ai/src/lib/integration-ai.plugin.ts:1-32](), [packages/plugins/integration-ai/src/lib/integration-ai.module.ts:1-53](), [packages/plugins/integration-ai/src/lib/integration-ai.controller.ts:1-64]()

---

