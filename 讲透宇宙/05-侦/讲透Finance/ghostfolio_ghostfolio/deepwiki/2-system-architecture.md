<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [apps/api/src/app/account/account.controller.ts](apps/api/src/app/account/account.controller.ts)
- [apps/api/src/app/account/account.module.ts](apps/api/src/app/account/account.module.ts)
- [apps/api/src/app/account/account.service.ts](apps/api/src/app/account/account.service.ts)
- [apps/api/src/app/admin/admin.module.ts](apps/api/src/app/admin/admin.module.ts)
- [apps/api/src/app/app.module.ts](apps/api/src/app/app.module.ts)
- [apps/api/src/app/cache/cache.module.ts](apps/api/src/app/cache/cache.module.ts)
- [apps/api/src/app/endpoints/assets/assets.module.ts](apps/api/src/app/endpoints/assets/assets.module.ts)
- [apps/api/src/app/info/info.module.ts](apps/api/src/app/info/info.module.ts)
- [apps/api/src/app/info/info.service.ts](apps/api/src/app/info/info.service.ts)
- [apps/api/src/app/portfolio/portfolio.module.ts](apps/api/src/app/portfolio/portfolio.module.ts)
- [apps/api/src/assets/site.webmanifest](apps/api/src/assets/site.webmanifest)
- [apps/api/src/environments/environment.prod.ts](apps/api/src/environments/environment.prod.ts)
- [apps/api/src/environments/environment.ts](apps/api/src/environments/environment.ts)
- [apps/api/src/events/asset-profile-changed.event.ts](apps/api/src/events/asset-profile-changed.event.ts)
- [apps/api/src/events/asset-profile-changed.listener.ts](apps/api/src/events/asset-profile-changed.listener.ts)
- [apps/api/src/events/portfolio-changed.listener.ts](apps/api/src/events/portfolio-changed.listener.ts)
- [apps/api/src/interceptors/redact-values-in-response/redact-values-in-response.interceptor.ts](apps/api/src/interceptors/redact-values-in-response/redact-values-in-response.interceptor.ts)
- [apps/api/src/interceptors/transform-data-source-in-request/transform-data-source-in-request.interceptor.ts](apps/api/src/interceptors/transform-data-source-in-request/transform-data-source-in-request.interceptor.ts)
- [apps/api/src/interceptors/transform-data-source-in-response/transform-data-source-in-response.interceptor.ts](apps/api/src/interceptors/transform-data-source-in-response/transform-data-source-in-response.interceptor.ts)
- [apps/api/src/main.ts](apps/api/src/main.ts)
- [apps/api/src/services/configuration/configuration.service.ts](apps/api/src/services/configuration/configuration.service.ts)
- [apps/api/src/services/data-provider/data-enhancer/data-enhancer.service.ts](apps/api/src/services/data-provider/data-enhancer/data-enhancer.service.ts)
- [apps/api/src/services/data-provider/interfaces/data-enhancer.interface.ts](apps/api/src/services/data-provider/interfaces/data-enhancer.interface.ts)
- [apps/api/src/services/interfaces/environment.interface.ts](apps/api/src/services/interfaces/environment.interface.ts)
- [apps/client/src/app/pages/blog/blog-page.routes.ts](apps/client/src/app/pages/blog/blog-page.routes.ts)
- [libs/common/src/lib/config.ts](libs/common/src/lib/config.ts)
- [libs/common/src/lib/interfaces/info-item.interface.ts](libs/common/src/lib/interfaces/info-item.interface.ts)
- [libs/common/src/lib/interfaces/responses/data-provider-ghostfolio-asset-profile-response.interface.ts](libs/common/src/lib/interfaces/responses/data-provider-ghostfolio-asset-profile-response.interface.ts)
- [libs/common/src/lib/interfaces/simplewebauthn.interface.ts](libs/common/src/lib/interfaces/simplewebauthn.interface.ts)
- [libs/common/src/lib/interfaces/user.interface.ts](libs/common/src/lib/interfaces/user.interface.ts)
- [libs/common/src/lib/permissions.ts](libs/common/src/lib/permissions.ts)
- [libs/common/src/lib/types/user-with-settings.type.ts](libs/common/src/lib/types/user-with-settings.type.ts)
- [libs/ui/src/lib/entity-logo/entity-logo.component.html](libs/ui/src/lib/entity-logo/entity-logo.component.html)
- [nx.json](nx.json)

</details>



## Purpose and Scope

This document provides a high-level overview of Ghostfolio's system architecture, describing the three-tier structure (frontend, backend, data layer), core technology stack, module organization, and key design patterns. For detailed information about specific layers, see:
- Backend implementation details: [Backend (API) Architecture](#2.1)
- Frontend implementation details: [Frontend (Client) Architecture](#2.2)
- Database schema and entities: [Database Schema](#2.3)

For information about specific subsystems such as subscription management, portfolio calculations, or data acquisition, refer to their dedicated sections in the wiki.

## Three-Tier Architecture Overview

Ghostfolio follows a modern three-tier web application architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Client Tier"
        Angular["Angular Frontend<br/>apps/client<br/>Port 3333"]
        Components["Angular Components<br/>GfAppComponent<br/>GfHeaderComponent<br/>GfPortfolioComponent"]
        Services["Client Services<br/>DataService<br/>UserService"]
    end
    
    subgraph "Application Tier"
        NestJS["NestJS Backend<br/>apps/api<br/>Port 3333"]
        Controllers["Controllers<br/>PortfolioController<br/>AccountController<br/>UserController<br/>ActivitiesController"]
        BusinessServices["Business Services<br/>PortfolioService<br/>AccountService<br/>UserService<br/>SubscriptionService"]
        Infrastructure["Infrastructure<br/>ConfigurationService<br/>DataProviderService<br/>PrismaService<br/>RedisCacheService"]
    end
    
    subgraph "Data Tier"
        PostgreSQL["PostgreSQL Database"]
        Redis["Redis Cache & Queues"]
        Prisma["Prisma ORM<br/>prisma/schema.prisma"]
    end
    
    Angular --> |HTTP/REST API| NestJS
    Components --> Services
    Services --> |API Calls| Controllers
    Controllers --> BusinessServices
    BusinessServices --> Infrastructure
    Infrastructure --> Prisma
    Prisma --> PostgreSQL
    Infrastructure --> Redis
    
    BusinessServices --> |Events| EventEmitter["EventEmitter2<br/>Event System"]
    BusinessServices --> |Jobs| BullQueue["Bull Queue<br/>Background Jobs"]
    BullQueue --> Redis
```

**Sources:**
- [apps/api/src/main.ts:25-116]()
- [apps/api/src/app/app.module.ts:63-180]()
- [apps/api/src/app/account/account.controller.ts:45-54]()

## Technology Stack

### Backend Stack

| Component | Technology | Purpose | Configuration |
|-----------|------------|---------|---------------|
| **Framework** | NestJS | Backend application framework | [apps/api/src/app/app.module.ts:63-175]() |
| **API** | REST | HTTP API with URI versioning | [apps/api/src/main.ts:45-48]() |
| **ORM** | Prisma | Database access layer | [apps/api/src/app/app.module.ts:129]() |
| **Cache** | Redis | Caching and queue backend | [apps/api/src/app/app.module.ts:100-107]() |
| **Queue** | Bull | Background job processing | [apps/api/src/app/app.module.ts:100-107]() |
| **Events** | EventEmitter2 | Event-driven communication | [apps/api/src/app/app.module.ts:114]() |

### Frontend Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Framework** | Angular | Frontend application framework |
| **Build System** | Nx | Monorepo build orchestration | [nx.json:1-131]() |

**Sources:**
- [apps/api/src/app/app.module.ts:1-180]()
- [nx.json:1-131]()

## Application Structure

### Monorepo Organization

```mermaid
graph TB
    Root["ghostfolio/<br/>Nx Workspace"]
    
    Root --> Apps["apps/"]
    Root --> Libs["libs/"]
    
    Apps --> API["api/<br/>NestJS Backend"]
    Apps --> Client["client/<br/>Angular Frontend"]
    
    Libs --> Common["common/<br/>Shared Types & Config"]
    Libs --> UI["ui/<br/>Shared UI Components"]
    
    API --> APIModules["Modules:<br/>PortfolioModule<br/>AccountModule<br/>UserModule<br/>SubscriptionModule"]
    
    Common --> Config["config.ts<br/>permissions.ts"]
```

**Sources:**
- [nx.json:1-131]()
- [apps/api/src/app/app.module.ts:63-175]()
- [libs/common/src/lib/config.ts:1-225]()

### Backend Module Organization

The backend is organized into feature modules following NestJS conventions:

```mermaid
graph LR
    subgraph "Core Modules"
        AppModule["AppModule<br/>apps/api/src/app/app.module.ts"]
    end
    
    subgraph "Feature Modules"
        PortfolioMod["PortfolioModule"]
        AccountMod["AccountModule"]
        UserMod["UserModule"]
        SubscriptionMod["SubscriptionModule"]
        AuthMod["AuthModule"]
    end
    
    subgraph "Infrastructure Modules"
        ConfigMod["ConfigurationModule"]
        PrismaMod["PrismaModule"]
        DataProviderMod["DataProviderModule"]
        RedisCacheMod["RedisCacheModule"]
        QueueMod["DataGatheringQueueModule"]
    end
    
    AppModule --> PortfolioMod
    AppModule --> AccountMod
    AppModule --> UserMod
    AppModule --> SubscriptionMod
    AppModule --> AuthMod
    
    AppModule --> ConfigMod
    AppModule --> PrismaMod
    AppModule --> DataProviderMod
    AppModule --> RedisCacheMod
    AppModule --> QueueMod
```

**Sources:**
- [apps/api/src/app/app.module.ts:63-175]()

## Key Architectural Patterns

### 1. Layered Service Architecture

The backend implements a clear layered architecture:

```mermaid
graph TB
    subgraph "Presentation Layer"
        Controllers["Controllers<br/>AccountController<br/>PortfolioController"]
        Interceptors["Interceptors<br/>RedactValuesInResponseInterceptor<br/>TransformDataSourceInRequestInterceptor"]
    end
    
    subgraph "Business Logic Layer"
        Services["Services<br/>AccountService<br/>PortfolioService<br/>UserService"]
    end
    
    subgraph "Data Access Layer"
        Repositories["Data Services<br/>PrismaService<br/>RedisCacheService"]
        External["External Services<br/>DataProviderService<br/>ExchangeRateDataService"]
    end
    
    Controllers --> Interceptors
    Controllers --> Services
    Services --> Repositories
    Services --> External
```

**Sources:**
- [apps/api/src/app/account/account.controller.ts:45-54]()
- [apps/api/src/app/account/account.service.ts:25-31]()

### 2. Dependency Injection

NestJS's dependency injection system is used throughout:

```typescript
// Example from AccountController
@Controller('account')
export class AccountController {
  public constructor(
    private readonly accountBalanceService: AccountBalanceService,
    private readonly accountService: AccountService,
    private readonly apiService: ApiService,
    private readonly impersonationService: ImpersonationService,
    private readonly portfolioService: PortfolioService,
    @Inject(REQUEST) private readonly request: RequestWithUser
  ) {}
}
```

**Sources:**
- [apps/api/src/app/account/account.controller.ts:47-54]()
- [apps/api/src/app/info/info.service.ts:33-42]()

### 3. Event-Driven Architecture

The system uses events to decouple components, specifically for portfolio updates:

```mermaid
graph LR
    subgraph "Event Publishers"
        AccountService["AccountService"]
    end
    
    subgraph "Event Bus"
        EventEmitter["EventEmitter2"]
    end
    
    subgraph "Events"
        PortfolioChanged["PortfolioChangedEvent"]
    end
    
    AccountService -->|emit| EventEmitter
    EventEmitter -->|dispatch| PortfolioChanged
```

**Sources:**
- [apps/api/src/app/account/account.service.ts:115-120]()
- [apps/api/src/app/account/account.service.ts:132-137]()

### 4. Background Job Processing

Background tasks are handled via Bull queues:

```mermaid
graph TB
    subgraph "Queue Infrastructure"
        Bull["Bull Queue"]
        DataQueue["DATA_GATHERING_QUEUE"]
        SnapshotQueue["PORTFOLIO_SNAPSHOT_COMPUTATION_QUEUE"]
    end
    
    subgraph "Job Names"
        GatherProfile["GATHER_ASSET_PROFILE"]
        GatherMarketData["GATHER_HISTORICAL_MARKET_DATA"]
    end
    
    DataQueue --> GatherProfile
    DataQueue --> GatherMarketData
```

**Sources:**
- [libs/common/src/lib/config.ts:65-73]()
- [libs/common/src/lib/config.ts:167-178]()

### 5. API Versioning

The API supports versioning for backward compatibility:

```typescript
// apps/api/src/main.ts
app.enableVersioning({
  defaultVersion: '1',
  type: VersioningType.URI
});
```

**Sources:**
- [apps/api/src/main.ts:45-48]()

## Configuration Management

### Environment-Based Configuration

Configuration is managed through the `ConfigurationService` which reads from environment variables using `envalid`:

| Configuration Area | Key Environment Variables | Purpose |
|-------------------|---------------------------|---------|
| **Database** | `REDIS_HOST`, `REDIS_PORT` | Redis connection for cache/queues |
| **Security** | `ACCESS_TOKEN_SALT`, `JWT_SECRET_KEY` | Authentication security |
| **Features** | `ENABLE_FEATURE_SUBSCRIPTION`, `ENABLE_FEATURE_STATISTICS` | Feature toggles |
| **Data Providers** | `API_KEY_COINGECKO_PRO`, `API_KEY_ALPHA_VANTAGE` | External API access |

**Sources:**
- [apps/api/src/services/interfaces/environment.interface.ts:1-62]()
- [apps/api/src/services/configuration/configuration.service.ts:23-112]()

## Authentication and Authorization

The system uses JWT-based authentication with role-based permissions:

```mermaid
graph TB
    subgraph "Permission Flow"
        User["User with Role"] --> RolePerms["getPermissions(Role)"]
        RolePerms --> Check["hasPermission(permissions.xyz)"]
    end
    
    subgraph "Roles"
        Admin["ADMIN"]
        UserRole["USER"]
        Demo["DEMO"]
    end
```

**Sources:**
- [libs/common/src/lib/permissions.ts:68-155]()
- [apps/api/src/app/account/account.controller.ts:57-58]()

## Internationalization (i18n)

The system supports multiple languages with both client-side and server-side logic:
- **Language detection**: Based on `accept-language` header.
- **Middleware**: `HtmlTemplateMiddleware` handles template processing.
- **Redirection**: Automatically redirects to language-specific routes (e.g., `/en`).

**Sources:**
- [apps/api/src/app/app.module.ts:145-161]()
- [apps/api/src/app/app.module.ts:178]()

---

