# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.dev](.env.dev)
- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [apps/api/project.json](apps/api/project.json)
- [apps/api/src/app/subscription/subscription.controller.ts](apps/api/src/app/subscription/subscription.controller.ts)
- [apps/api/src/app/subscription/subscription.service.ts](apps/api/src/app/subscription/subscription.service.ts)
- [apps/client/project.json](apps/client/project.json)
- [apps/client/src/app/pages/faq/overview/faq-overview-page.html](apps/client/src/app/pages/faq/overview/faq-overview-page.html)
- [apps/client/src/app/pages/faq/saas/saas-page.html](apps/client/src/app/pages/faq/saas/saas-page.html)
- [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html](apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html)
- [apps/client/src/app/pages/features/features-page.component.ts](apps/client/src/app/pages/features/features-page.component.ts)
- [apps/client/src/app/pages/features/features-page.html](apps/client/src/app/pages/features/features-page.html)
- [apps/client/src/app/pages/landing/landing-page.component.ts](apps/client/src/app/pages/landing/landing-page.component.ts)
- [apps/client/src/app/pages/landing/landing-page.html](apps/client/src/app/pages/landing/landing-page.html)
- [apps/client/src/app/pages/landing/landing-page.scss](apps/client/src/app/pages/landing/landing-page.scss)
- [apps/client/src/app/pages/register/register-page.scss](apps/client/src/app/pages/register/register-page.scss)
- [apps/client/src/assets/images/logo-openalternative.svg](apps/client/src/assets/images/logo-openalternative.svg)
- [apps/client/src/assets/images/logo-selfh-st.svg](apps/client/src/assets/images/logo-selfh-st.svg)
- [apps/client/src/index.html](apps/client/src/index.html)
- [docker/docker-compose.build.yml](docker/docker-compose.build.yml)
- [docker/docker-compose.dev.yml](docker/docker-compose.dev.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [libs/common/project.json](libs/common/project.json)
- [libs/common/src/lib/helper.ts](libs/common/src/lib/helper.ts)
- [libs/common/src/lib/interfaces/responses/create-stripe-checkout-session-response.interface.ts](libs/common/src/lib/interfaces/responses/create-stripe-checkout-session-response.interface.ts)
- [libs/ui/project.json](libs/ui/project.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to Ghostfolio, an open source wealth management application. It covers the project's purpose, high-level architecture, technology stack, core features, and deployment model. This overview is intended to orient new developers and technical stakeholders to the system's fundamental structure and design principles.

For detailed information about specific subsystems, refer to:
- System architecture details: [System Architecture](#2)
- Subscription and payment processing: [Subscription and Payment System](#3)
- Portfolio calculation and management: [Portfolio Management](#4)
- Market data acquisition: [Data Acquisition System](#5)
- Deployment and infrastructure: [Deployment](#11)

**Sources:** [README.md:1-337](), [package.json:1-143]()

## What is Ghostfolio?

Ghostfolio is an open source wealth management software built with modern web technology. The application empowers users to track stocks, ETFs, and cryptocurrencies across multiple accounts and platforms, enabling data-driven investment decisions [README.md:18-19](). The software is designed for personal use in continuous operation, with a strong emphasis on privacy, data ownership, and minimalism [README.md:32-45]().

The system supports both self-hosted deployment and a managed cloud offering (Ghostfolio Premium). Revenue from the Premium service covers operational costs for hosting infrastructure and professional data providers, funding ongoing development [README.md:26-30]().

**Key Value Propositions:**
- Multi-platform portfolio tracking (stocks, ETFs, cryptocurrencies) [README.md:48-49]()
- Portfolio performance calculation (ROAI) across multiple timeframes [README.md:50]()
- Static analysis to identify potential risks in your portfolio [README.md:52]()
- Privacy and data ownership [README.md:39]()
- Progressive Web App (PWA) with a mobile-first design [README.md:56]()

**Sources:** [README.md:1-60]()

## System Architecture Overview

Ghostfolio follows a **three-tier architecture** pattern with clear separation between presentation, business logic, and data persistence layers.

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "Presentation Layer (Angular Client)"
        [GfLandingPageComponent]
        [GfValueComponent]
        [GfActivitiesTableComponent]
    end
    
    subgraph "Logic Layer (NestJS API)"
        [PortfolioService]
        [SubscriptionService]
        [DataProviderService]
        [ConfigurationService]
    end
    
    subgraph "Data Layer"
        [PrismaService]
        [PostgreSQL_DB]
        [Redis_Cache]
    end
    
    subgraph "External"
        [Stripe_API]
        [Yahoo_Finance]
        [CoinGecko]
    end
    
    [GfLandingPageComponent] --> [PortfolioService]
    [PortfolioService] --> [PrismaService]
    [PrismaService] --> [PostgreSQL_DB]
    [SubscriptionService] --> [Stripe_API]
    [DataProviderService] --> [Yahoo_Finance]
    [DataProviderService] --> [Redis_Cache]
```

**Architecture Diagram: Component Interaction**

The system is organized into three distinct layers:

1.  **Presentation Layer**: An Angular frontend [README.md:73]() organized as a set of components (e.g., `GfLandingPageComponent` [apps/client/src/app/pages/landing/landing-page.component.ts:42]()) using Angular Material [README.md:74]().
2.  **Business Logic Layer**: A NestJS backend [README.md:70]() providing RESTful services like `SubscriptionService` [apps/api/src/app/subscription/subscription.service.ts:26]() for payment flows and `PortfolioService` for calculations.
3.  **Data Layer**: Uses PostgreSQL as the primary database with Prisma ORM [README.md:70]() and Redis for caching and job queues [README.md:70]().

**Sources:** [README.md:64-74](), [apps/api/src/app/subscription/subscription.service.ts:25-42]()

## Technology Stack

Ghostfolio is a modern TypeScript application organized as an Nx monorepo workspace [README.md:66]().

### Frontend Technologies

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| Framework | Angular 21.2.7 | UI Framework [package.json:58]() |
| UI Library | Angular Material 21.2.5 | Material Design components [package.json:64]() |
| Mobile | Ionic 8.8.1 | Mobile-first UI elements [package.json:75]() |
| Charts | Chart.js 4.5.1 | Data visualization [package.json:97]() |
| Language | TypeScript 5.9.2 | Type-safe development [package.json:162]() |

### Backend Technologies

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| Framework | NestJS 11.1.14 | Modular backend [package.json:79-81]() |
| Database | PostgreSQL | Relational storage [README.md:70]() |
| ORM | Prisma 6.19.3 | Type-safe DB access [package.json:89]() |
| Cache/Queue | Redis / Bull 4.16.5 | Caching and background jobs [package.json:96]() |
| Auth | Passport / JWT | Authentication [package.json:83-84, 130]() |

**Sources:** [package.json:1-163](), [README.md:64-75]()

## Core Features

Ghostfolio provides comprehensive wealth management capabilities:

### Portfolio & Activity Management
- **Transaction Tracking**: Support for `BUY`, `SELL`, `DIVIDEND`, `INTEREST`, `FEE`, and `LIABILITY` activity types [libs/common/src/lib/helper.ts:160-162]().
- **Performance**: ROAI calculations for various timeframes (Today, YTD, 1Y, etc.) [README.md:50]().
- **Multi-Account**: Grouping of activities across different accounts and platforms [README.md:49]().

### Data Acquisition
- **Market Data**: Integration with Yahoo Finance, CoinGecko, and manual entry [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html:139-154]().
- **Currency Support**: Automatic management of exchange rates and support for manual currency additions [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html:45-67]().

### User Experience
- **Internationalization**: Support for 12+ locales including `en`, `de`, `es`, `fr`, `it`, `zh`, etc [apps/client/project.json:8-56]().
- **PWA**: Progressive Web App support for mobile devices [README.md:56]().
- **UI Modes**: Dark Mode and Zen Mode for focused analysis [README.md:54-55]().

**Sources:** [README.md:46-57](), [apps/client/project.json:8-56](), [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html:139-154]()

## Deployment Model

Ghostfolio is designed for flexibility, supporting both cloud and self-hosted environments.

```mermaid
graph LR
    subgraph "Build Pipeline"
        [Source_Code] --> [Docker_Build]
        [Docker_Build] --> [Multi_Arch_Images]
    end
    
    subgraph "Deployment"
        [Multi_Arch_Images] --> [Docker_Hub]
        [Docker_Hub] --> [Self_Hosting]
        [Docker_Hub] --> [Ghostfolio_Premium]
    end
    
    subgraph "Infrastructure"
        [Self_Hosting] --> [PostgreSQL_Container]
        [Self_Hosting] --> [Redis_Container]
        [Self_Hosting] --> [App_Container]
    end
```

**Deployment Architecture Diagram**

### Self-Hosting
Ghostfolio provides official container images on Docker Hub for `amd64`, `arm/v7`, and `arm64` [README.md:78](). The `Dockerfile` uses a multi-stage build to optimize the final image size [Dockerfile:1-66]().

### Configuration
System behavior is controlled via environment variables [README.md:86-121]().
- `DATABASE_URL`: Connection string for PostgreSQL [README.md:93]().
- `JWT_SECRET_KEY`: Secret for token signing [README.md:96]().
- `ENABLE_FEATURE_SUBSCRIPTION`: Toggle for the subscription system [apps/api/src/app/subscription/subscription.service.ts:34]().

**Sources:** [Dockerfile:1-67](), [README.md:76-121](), [apps/api/src/app/subscription/subscription.service.ts:34-41]()

## Data Flow: Market Data Retrieval

The following sequence describes how market data is fetched and cached.

```mermaid
sequenceDiagram
    participant C as Client (Angular)
    participant A as API (NestJS)
    participant D as DataProviderService
    participant R as Redis
    participant E as External API (Yahoo/CoinGecko)

    C->>A: Request Portfolio Details
    A->>D: Get Latest Quotes
    D->>R: Check Cache
    alt Cache Hit
        R-->>D: Return Price
    else Cache Miss
        D->>E: Fetch Price
        E-->>D: Market Data
        D->>R: Store in Cache (TTL)
    end
    D-->>A: Aggregated Data
    A-->>C: JSON Response
```

**Sequence Diagram: Market Data Flow**

**Sources:** [README.md:70-71](), [apps/api/src/app/subscription/subscription.service.ts:25-42]()

---

# Page: System Architecture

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

# Page: Backend (API) Architecture

# Backend (API) Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/account/account.controller.ts](apps/api/src/app/account/account.controller.ts)
- [apps/api/src/app/account/account.module.ts](apps/api/src/app/account/account.module.ts)
- [apps/api/src/app/account/account.service.ts](apps/api/src/app/account/account.service.ts)
- [apps/api/src/app/admin/admin.module.ts](apps/api/src/app/admin/admin.module.ts)
- [apps/api/src/app/app.module.ts](apps/api/src/app/app.module.ts)
- [apps/api/src/app/auth/auth.module.ts](apps/api/src/app/auth/auth.module.ts)
- [apps/api/src/app/cache/cache.module.ts](apps/api/src/app/cache/cache.module.ts)
- [apps/api/src/app/info/info.controller.ts](apps/api/src/app/info/info.controller.ts)
- [apps/api/src/app/info/info.module.ts](apps/api/src/app/info/info.module.ts)
- [apps/api/src/app/info/info.service.ts](apps/api/src/app/info/info.service.ts)
- [apps/api/src/app/portfolio/portfolio.module.ts](apps/api/src/app/portfolio/portfolio.module.ts)
- [apps/api/src/app/subscription/subscription.module.ts](apps/api/src/app/subscription/subscription.module.ts)
- [apps/api/src/app/user/user.module.ts](apps/api/src/app/user/user.module.ts)
- [apps/api/src/main.ts](apps/api/src/main.ts)
- [apps/api/src/services/configuration/configuration.service.ts](apps/api/src/services/configuration/configuration.service.ts)
- [apps/api/src/services/data-provider/data-enhancer/data-enhancer.service.ts](apps/api/src/services/data-provider/data-enhancer/data-enhancer.service.ts)
- [apps/api/src/services/data-provider/interfaces/data-enhancer.interface.ts](apps/api/src/services/data-provider/interfaces/data-enhancer.interface.ts)
- [apps/api/src/services/interfaces/environment.interface.ts](apps/api/src/services/interfaces/environment.interface.ts)
- [apps/api/src/services/interfaces/interfaces.ts](apps/api/src/services/interfaces/interfaces.ts)
- [apps/api/src/services/tag/tag.service.ts](apps/api/src/services/tag/tag.service.ts)
- [apps/client/src/main.ts](apps/client/src/main.ts)
- [libs/common/src/lib/config.ts](libs/common/src/lib/config.ts)
- [libs/common/src/lib/interfaces/info-item.interface.ts](libs/common/src/lib/interfaces/info-item.interface.ts)
- [libs/common/src/lib/interfaces/responses/info-response.interface.ts](libs/common/src/lib/interfaces/responses/info-response.interface.ts)
- [libs/common/src/lib/interfaces/user.interface.ts](libs/common/src/lib/interfaces/user.interface.ts)
- [libs/common/src/lib/permissions.ts](libs/common/src/lib/permissions.ts)
- [libs/common/src/lib/types/user-with-settings.type.ts](libs/common/src/lib/types/user-with-settings.type.ts)

</details>



## Purpose and Scope

This document describes the NestJS-based backend API architecture of Ghostfolio, including module organization, service layer patterns, dependency injection, request processing flow, and infrastructure components. For database schema details, see [Database Schema](2.3). For specific business logic like subscription management, see [Subscription and Payment System](3).

---

## Overview

The Ghostfolio backend is built on **NestJS**, a progressive Node.js framework that provides a structured approach to server-side applications. The backend follows a **three-layer architecture**:
1.  **Controller Layer**: Handles HTTP requests, routing, and input validation.
2.  **Service Layer**: Orchestrates business logic and domain rules.
3.  **Infrastructure Layer**: Manages data persistence (Prisma), caching (Redis), and external integrations.

**Sources:** [apps/api/src/main.ts:25-42](), [apps/api/src/app/app.module.ts:63-175]()

---

## Module Organization

Ghostfolio follows a feature-based module structure. The `AppModule` serves as the root, importing specialized feature modules and global infrastructure modules.

### Module Dependency Graph

```mermaid
graph TB
    AppModule["AppModule<br/>apps/api/src/app/app.module.ts"]
    
    subgraph "Feature Modules"
        PortfolioModule["PortfolioModule"]
        ActivitiesModule["ActivitiesModule"]
        AccountModule["AccountModule"]
        UserModule["UserModule"]
        SubscriptionModule["SubscriptionModule"]
        AdminModule["AdminModule"]
        ImportModule["ImportModule"]
        InfoModule["InfoModule"]
    end
    
    subgraph "Infrastructure Modules"
        ConfigurationModule["ConfigurationModule"]
        PrismaModule["PrismaModule"]
        RedisCacheModule["RedisCacheModule"]
        DataProviderModule["DataProviderModule"]
        ExchangeRateDataModule["ExchangeRateDataModule"]
        QueueModule["DataGatheringQueueModule<br/>(Bull Queue)"]
    end
    
    AppModule --> PortfolioModule
    AppModule --> ActivitiesModule
    AppModule --> AccountModule
    AppModule --> UserModule
    AppModule --> SubscriptionModule
    AppModule --> AdminModule
    AppModule --> ImportModule
    AppModule --> InfoModule
    
    AppModule --> ConfigurationModule
    AppModule --> PrismaModule
    AppModule --> RedisCacheModule
    
    PortfolioModule --> ActivitiesModule
    PortfolioModule --> AccountModule
    PortfolioModule --> DataProviderModule
    PortfolioModule --> ExchangeRateDataModule
    
    ActivitiesModule --> PrismaModule
    
    SubscriptionModule --> PrismaModule
    SubscriptionModule --> ConfigurationModule
    
    DataProviderModule --> RedisCacheModule
    DataProviderModule --> ConfigurationModule
```

**Sources:** [apps/api/src/app/app.module.ts:63-175](), [apps/api/src/app/portfolio/portfolio.module.ts:32-65]()

---

## Controller Layer Architecture

Controllers define the API surface area. They use decorators for routing, authentication guards, and response interceptors.

### Request Handling Pattern

```mermaid
graph LR
    Request["HTTP Request"]
    
    subgraph "NestJS Request Pipeline"
        Guard["AuthGuard('jwt')<br/>HasPermissionGuard"]
        Interceptor["RedactValuesInResponseInterceptor<br/>TransformDataSourceInRequestInterceptor"]
        Controller["AccountController<br/>apps/api/src/app/account/account.controller.ts"]
    end
    
    subgraph "Controller Methods"
        GetAll["getAllAccounts()<br/>line 89"]
        GetById["getAccountById()<br/>line 114"]
        Create["createAccount()<br/>line 151"]
    end
    
    subgraph "Services"
        AccountService["AccountService"]
        PortfolioService["PortfolioService"]
        ImpersonationService["ImpersonationService"]
    end
    
    Request --> Guard
    Guard --> Interceptor
    Interceptor --> Controller
    Controller --> GetAll
    Controller --> GetById
    Controller --> Create
    
    GetAll --> ImpersonationService
    GetAll --> PortfolioService
    GetById --> PortfolioService
    Create --> AccountService
```

**Sources:** [apps/api/src/app/account/account.controller.ts:45-54](), [apps/api/src/app/account/account.controller.ts:85-109]()

### Key Controller Responsibilities

| Responsibility | Implementation | Example |
|---|---|---|
| **Route Definition** | `@Controller()` and `@Get()`, `@Post()`, etc. | [apps/api/src/app/account/account.controller.ts:45-46]() |
| **Authentication** | `@UseGuards(AuthGuard('jwt'))` | [apps/api/src/app/account/account.controller.ts:58]() |
| **Authorization** | `@HasPermission(permissions.deleteAccount)` | [apps/api/src/app/account/account.controller.ts:57]() |
| **Data Redaction** | `@UseInterceptors(RedactValuesInResponseInterceptor)` | [apps/api/src/app/account/account.controller.ts:87]() |
| **Impersonation** | `ImpersonationService.validateImpersonationId` | [apps/api/src/app/account/account.controller.ts:95-96]() |

**Sources:** [apps/api/src/app/account/account.controller.ts:56-109](), [libs/common/src/lib/permissions.ts:5-66]()

---

## Service Layer Architecture

The service layer implements business logic. Services are `Injectable` classes that often interact with `PrismaService` for database operations or other domain services.

### Core Service Implementation Patterns

#### 1. Dependency Injection
Services use constructor-based injection to access other services and the current request context.

```typescript
@Injectable()
export class AccountService {
  public constructor(
    private readonly accountBalanceService: AccountBalanceService,
    private readonly eventEmitter: EventEmitter2,
    private readonly exchangeRateDataService: ExchangeRateDataService,
    private readonly prismaService: PrismaService
  ) {}
}
```
**Sources:** [apps/api/src/app/account/account.service.ts:25-31]()

#### 2. Event-Driven Logic
Ghostfolio uses `EventEmitter2` to decouple core actions (like creating an account) from side effects (like recalculating portfolio snapshots).

```typescript
this.eventEmitter.emit(
  PortfolioChangedEvent.getName(),
  new PortfolioChangedEvent({ userId: account.userId })
);
```
**Sources:** [apps/api/src/app/account/account.service.ts:115-120]()

#### 3. Orchestration and Aggregation
High-level services like `InfoService` aggregate data from multiple domain services to provide comprehensive responses.

```mermaid
graph TD
    InfoService["InfoService<br/>apps/api/src/app/info/info.service.ts"]
    
    subgraph "Domain Dependencies"
        BenchmarkService["BenchmarkService"]
        ExchangeRateDataService["ExchangeRateDataService"]
        PropertyService["PropertyService"]
        SubscriptionService["SubscriptionService"]
        UserService["UserService"]
    end
    
    InfoService --> BenchmarkService
    InfoService --> ExchangeRateDataService
    InfoService --> PropertyService
    InfoService --> SubscriptionService
    InfoService --> UserService
```
**Sources:** [apps/api/src/app/info/info.service.ts:30-42](), [apps/api/src/app/info/info.service.ts:98-110]()

---

## Infrastructure and Configuration

### Configuration System
The `ConfigurationService` uses `envalid` to validate and provide type-safe access to environment variables.

*   **File Path:** [apps/api/src/services/configuration/configuration.service.ts]()
*   **Key Environment Variables:** `JWT_SECRET_KEY`, `REDIS_HOST`, `DATABASE_URL`, `STRIPE_SECRET_KEY`.
*   **Default Values:** Defined in [libs/common/src/lib/config.ts]().

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:22-113](), [apps/api/src/services/interfaces/environment.interface.ts:1-62]()

### Database Integration
Ghostfolio uses Prisma as its ORM. The `PrismaService` is a wrapper around `PrismaClient` that is injected into domain services.

```typescript
// Example of Prisma usage in AccountService
public async deleteAccount(where: Prisma.AccountWhereUniqueInput): Promise<Account> {
  return this.prismaService.account.delete({ where });
}
```
**Sources:** [apps/api/src/app/account/account.service.ts:125-130](), [apps/api/src/app/app.module.ts:129]()

### Caching Strategy
The `RedisCacheService` provides a centralized interface for Redis-based caching, used for market data, statistics, and user sessions.

**Sources:** [apps/api/src/app/redis-cache/redis-cache.service.ts](), [apps/api/src/app/info/info.service.ts:192]()

---

## Global Middleware and Request Lifecycle

The API entry point `main.ts` configures global behavior:

1.  **CORS**: Enabled for frontend-backend communication.
2.  **Versioning**: URI-based versioning (defaulting to `v1`).
3.  **Global Prefix**: All API routes are prefixed with `/api`.
4.  **Validation Pipe**: Enforces DTO validation globally.
5.  **Body Parser**: Increased limit (10MB) for activity imports.
6.  **Security**: `helmet` is used when subscription features are enabled to set CSP headers for Stripe integration.

**Sources:** [apps/api/src/main.ts:44-91]()

---

## Permissions and Authorization

The system uses a role-based permission model. Permissions are defined in a central configuration and checked via guards.

| Role | Core Permissions |
|---|---|
| **ADMIN** | `accessAdminControl`, `createMarketData`, `deleteUser`, `impersonateAllUsers` |
| **USER** | `createActivity`, `createAccount`, `readWatchlist`, `updateUserSettings` |
| **DEMO** | `accessAssistant`, `readWatchlist` |

**Sources:** [libs/common/src/lib/permissions.ts:5-155]()

---

## Background Processing (Queues)

Ghostfolio utilizes Bull (Redis-backed) for asynchronous background jobs:
*   **DATA_GATHERING_QUEUE**: For fetching asset profiles and historical market data.
*   **PORTFOLIO_SNAPSHOT_COMPUTATION_QUEUE**: For heavy portfolio performance calculations.
*   **STATISTICS_GATHERING_QUEUE**: For periodic system statistics updates.

**Sources:** [libs/common/src/lib/config.ts:65-79](), [apps/api/src/app/app.module.ts:100-107]()

---

# Page: Frontend (Client) Architecture

# Frontend (Client) Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/client/src/app/app.component.html](apps/client/src/app/app.component.html)
- [apps/client/src/app/app.component.scss](apps/client/src/app/app.component.scss)
- [apps/client/src/app/app.component.ts](apps/client/src/app/app.component.ts)
- [apps/client/src/app/components/header/header.component.html](apps/client/src/app/components/header/header.component.html)
- [apps/client/src/app/components/header/header.component.ts](apps/client/src/app/components/header/header.component.ts)
- [apps/client/src/app/core/auth.guard.ts](apps/client/src/app/core/auth.guard.ts)
- [apps/client/src/app/core/http-response.interceptor.ts](apps/client/src/app/core/http-response.interceptor.ts)
- [apps/client/src/app/pages/auth/auth-page.component.ts](apps/client/src/app/pages/auth/auth-page.component.ts)
- [apps/client/src/app/pages/faq/overview/faq-overview-page.component.ts](apps/client/src/app/pages/faq/overview/faq-overview-page.component.ts)
- [apps/client/src/app/pages/faq/saas/saas-page.component.ts](apps/client/src/app/pages/faq/saas/saas-page.component.ts)
- [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.component.ts](apps/client/src/app/pages/faq/self-hosting/self-hosting-page.component.ts)
- [apps/client/src/app/services/settings-storage.service.ts](apps/client/src/app/services/settings-storage.service.ts)
- [apps/client/src/app/services/token-storage.service.ts](apps/client/src/app/services/token-storage.service.ts)
- [apps/client/src/styles.scss](apps/client/src/styles.scss)
- [libs/common/eslint.config.cjs](libs/common/eslint.config.cjs)
- [libs/common/src/lib/class-transformer.ts](libs/common/src/lib/class-transformer.ts)
- [libs/common/src/lib/interfaces/user-settings.interface.ts](libs/common/src/lib/interfaces/user-settings.interface.ts)
- [libs/common/src/lib/routes/interfaces/internal-route.interface.ts](libs/common/src/lib/routes/interfaces/internal-route.interface.ts)
- [libs/common/src/lib/routes/routes.ts](libs/common/src/lib/routes/routes.ts)
- [libs/common/src/lib/types/index.ts](libs/common/src/lib/types/index.ts)
- [libs/common/src/lib/utils/form.util.ts](libs/common/src/lib/utils/form.util.ts)
- [libs/common/src/lib/utils/index.ts](libs/common/src/lib/utils/index.ts)
- [libs/common/src/lib/validators/is-currency-code.ts](libs/common/src/lib/validators/is-currency-code.ts)
- [libs/common/tsconfig.json](libs/common/tsconfig.json)
- [libs/ui/src/lib/value/value.component.html](libs/ui/src/lib/value/value.component.html)
- [libs/ui/src/lib/value/value.component.stories.ts](libs/ui/src/lib/value/value.component.stories.ts)
- [libs/ui/src/lib/value/value.component.ts](libs/ui/src/lib/value/value.component.ts)

</details>



## Purpose and Scope

This document details the architecture of Ghostfolio's Angular-based client application. It describes the component structure, routing system, state management, and user interface organization. For information about the backend API architecture, see [API Architecture](2.1).

## High-Level Overview

Ghostfolio's client is built using Angular and follows a component-based architecture pattern. The application employs lazy-loaded modules for efficient loading, route-based navigation, and reactive state management through services and observables.

```mermaid
graph TD
    subgraph "Client Application [apps/client]"
        AppComponent["GfAppComponent (Shell)"]
        Router["Angular Router"]
        Services["Core Services"]
        Pages["Lazy-loaded Page Modules"]
        Components["Shared Components"]
        Guards["AuthGuard"]
    end
    
    subgraph "Backend [apps/api]"
        API["NestJS API"]
    end
    
    User["User"] --> AppComponent
    AppComponent --> Router
    Router --> Pages
    Pages --> Components
    Pages --> Services
    Components --> Services
    Router --> Guards
    Services <--> API
    Guards --> Services
```

**Client Application Structure Diagram**

Sources:
- [apps/client/src/app/app.component.ts:50-80]()
- [apps/client/src/app/core/auth.guard.ts:16-109]()

## Application Shell

The application shell is defined by the `GfAppComponent`, which acts as the container for the entire application. It provides:

1.  **Header**: `GfHeaderComponent` manages primary navigation and the Assistant [apps/client/src/app/app.component.html:30-42]().
2.  **Main Content**: `<router-outlet>` handles the rendering of page-level components [apps/client/src/app/app.component.html:46]().
3.  **Footer**: `GfFooterComponent` is displayed conditionally based on the route [apps/client/src/app/app.component.html:49-53]().
4.  **Global Dialogs**: Orchestrates system-wide overlays like the `GfHoldingDetailDialogComponent` [apps/client/src/app/app.component.ts:91-95]().

```mermaid
graph TD
    subgraph "GfAppComponent [apps/client/src/app/app.component.ts]"
        Header["GfHeaderComponent"]
        Main["router-outlet"]
        Footer["GfFooterComponent"]
        InfoMsg["info-message-container"]
    end
    
    subgraph "GfHeaderComponent [apps/client/src/app/components/header/header.component.ts]"
        Nav["Navigation Links"]
        UserMenu["Account Menu"]
        Assistant["GfAssistantComponent"]
    end
    
    subgraph "GfAssistantComponent [libs/ui/src/lib/assistant/assistant.component.ts]"
        Filters["Filter Controls"]
        DateRange["Date Range Selector"]
    end
    
    Header --> Nav
    Header --> UserMenu
    Header --> Assistant
    Assistant --> Filters
    Assistant --> DateRange
```

**Application Shell Structure Diagram**

Sources:
- [apps/client/src/app/app.component.html:1-53]()
- [apps/client/src/app/components/header/header.component.html:1-163]()

## Routing Architecture

Ghostfolio uses Angular's routing system with path definitions centralized in the `@ghostfolio/common` library to ensure consistency between the client and backend metadata.

| Route Path | Code Entity | Description |
| :--- | :--- | :--- |
| `/home` | `internalRoutes.home` | Dashboard and overview [libs/common/src/lib/routes/routes.ts:83-114]() |
| `/portfolio` | `internalRoutes.portfolio` | Activities, allocations, and analysis [libs/common/src/lib/routes/routes.ts:121-152]() |
| `/admin` | `internalRoutes.adminControl` | System administration and job monitoring [libs/common/src/lib/routes/routes.ts:36-65]() |
| `/zen` | `internalRoutes.zen` | Minimalist view mode [libs/common/src/lib/routes/routes.ts:159-171]() |

The `GfAppComponent` listens to `NavigationEnd` events to dynamically toggle UI elements like the footer and permission-based filters [apps/client/src/app/app.component.ts:117-186]().

Sources:
- [libs/common/src/lib/routes/routes.ts:18-271]()
- [apps/client/src/app/app.component.ts:117-186]()

## Authentication and Access Control

The `AuthGuard` is the primary gatekeeper for route access. It performs the following logic:
1.  **UTM Tracking**: Persists `utm_source` to `SettingsStorageService` [apps/client/src/app/core/auth.guard.ts:25-29]().
2.  **User Fetching**: Calls `UserService.get()` to retrieve the current session [apps/client/src/app/core/auth.guard.ts:32-33]().
3.  **Language Sync**: If the user's saved language differs from the document locale, it updates the setting and reloads the app [apps/client/src/app/core/auth.guard.ts:65-79]().
4.  **View Mode Redirection**: Automatically redirects between `/home` and `/zen` based on the user's `viewMode` setting [apps/client/src/app/core/auth.guard.ts:81-103]().

Sources:
- [apps/client/src/app/core/auth.guard.ts:16-108]()
- [apps/client/src/app/core/http-response.interceptor.ts:113-121]()

## State Management Patterns

Ghostfolio utilizes a decentralized state management pattern powered by Angular Services and RxJS.

### Key Services
-   **UserService**: Manages the current `User` object, including permissions and settings [apps/client/src/app/services/user/user.service.ts]().
-   **ImpersonationStorageService**: Tracks whether an admin is viewing the app as another user [apps/client/src/app/services/impersonation-storage.service.ts]().
-   **TokenStorageService**: Handles JWT persistence in `localStorage` [apps/client/src/app/services/token-storage.service.ts]().

### Data Flow
The application uses an `HttpResponseInterceptor` to handle global state changes triggered by API responses, such as clearing tokens on `401 Unauthorized` or displaying error snacks on `500 Internal Server Error` [apps/client/src/app/core/http-response.interceptor.ts:50-124]().

```mermaid
sequenceDiagram
    participant UI as Component
    participant US as UserService
    participant DS as DataService
    participant RI as HttpResponseInterceptor
    participant API as Backend API
    
    UI->>US: get()
    US->>DS: fetchUser()
    DS->>API: GET /api/v1/user
    API-->>RI: 401 Unauthorized
    RI->>US: signOut()
    US->>UI: Redirect to /auth
```

Sources:
- [apps/client/src/app/core/http-response.interceptor.ts:28-127]()
- [apps/client/src/app/app.component.ts:110-115]()

## UI Component Library

Ghostfolio features a shared UI library (`libs/ui`) containing reusable presentation components.

### GfValueComponent
A critical component for displaying financial data consistently.
-   **Formatting**: Handles currency, percentages, and dates using `Intl.NumberFormat` [libs/ui/src/lib/value/value.component.ts:102-146]().
-   **Colorization**: Automatically applies `text-success` or `text-danger` classes based on numeric signs [libs/ui/src/lib/value/value.component.html:33-40]().
-   **Privacy**: Supports masking values with `*****` when data is null or restricted [libs/ui/src/lib/value/value.component.html:49-53]().

### Theming
The application styles are managed via SCSS variables and CSS custom properties defined in `apps/client/src/styles.scss`. The `GfAppComponent` initializes the theme (light/dark) by interacting with the `DOCUMENT` and checking user preferences [apps/client/src/app/app.component.ts:83]().

Sources:
- [libs/ui/src/lib/value/value.component.ts:35-196]()
- [libs/ui/src/lib/value/value.component.html:1-128]()
- [apps/client/src/styles.scss:7-160]()

## Internationalization (i18n)

The frontend uses Angular's built-in i18n support combined with XLIFF files.
-   **Route Translation**: Routes are translated using the `$localize` tag [libs/common/src/lib/routes/routes.ts:176-177]().
-   **Runtime Switching**: The `AuthGuard` ensures the application locale matches the user's `language` setting [apps/client/src/app/core/auth.guard.ts:65-79]().

Sources:
- [libs/common/src/lib/routes/routes.ts:7-16]()
- [apps/client/src/app/core/auth.guard.ts:65-79]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/account-balance/account-balance.controller.ts](apps/api/src/app/account-balance/account-balance.controller.ts)
- [apps/api/src/app/account-balance/account-balance.module.ts](apps/api/src/app/account-balance/account-balance.module.ts)
- [apps/api/src/app/account-balance/account-balance.service.ts](apps/api/src/app/account-balance/account-balance.service.ts)
- [apps/api/src/app/endpoints/public/public.controller.ts](apps/api/src/app/endpoints/public/public.controller.ts)
- [apps/api/src/app/import/import-data.dto.ts](apps/api/src/app/import/import-data.dto.ts)
- [apps/api/src/app/import/import.controller.ts](apps/api/src/app/import/import.controller.ts)
- [apps/api/src/app/import/import.module.ts](apps/api/src/app/import/import.module.ts)
- [apps/api/src/app/import/import.service.ts](apps/api/src/app/import/import.service.ts)
- [apps/api/src/app/user/user.controller.ts](apps/api/src/app/user/user.controller.ts)
- [apps/api/src/app/user/user.service.ts](apps/api/src/app/user/user.service.ts)
- [apps/client/src/app/pages/i18n/i18n-page.html](apps/client/src/app/pages/i18n/i18n-page.html)
- [apps/client/src/app/pages/public/public-page.component.ts](apps/client/src/app/pages/public/public-page.component.ts)
- [libs/common/src/lib/interfaces/portfolio-details.interface.ts](libs/common/src/lib/interfaces/portfolio-details.interface.ts)
- [libs/common/src/lib/interfaces/portfolio-position.interface.ts](libs/common/src/lib/interfaces/portfolio-position.interface.ts)
- [libs/common/src/lib/interfaces/responses/public-portfolio-response.interface.ts](libs/common/src/lib/interfaces/responses/public-portfolio-response.interface.ts)
- [libs/ui/src/lib/account-balances/account-balances.component.scss](libs/ui/src/lib/account-balances/account-balances.component.scss)
- [libs/ui/src/lib/holdings-table/holdings-table.component.stories.ts](libs/ui/src/lib/holdings-table/holdings-table.component.stories.ts)
- [libs/ui/src/lib/mocks/holdings.ts](libs/ui/src/lib/mocks/holdings.ts)
- [libs/ui/src/lib/treemap-chart/treemap-chart.component.stories.ts](libs/ui/src/lib/treemap-chart/treemap-chart.component.stories.ts)
- [prisma/schema.prisma](prisma/schema.prisma)

</details>



## Purpose and Scope

This document describes the PostgreSQL database schema for Ghostfolio, defined using Prisma ORM. It covers the core entities (`User`, `Account`, `Order`, `SymbolProfile`), their relationships, and the data model that supports portfolio tracking, activity management, and subscription functionality.

The schema is defined in [prisma/schema.prisma:1-361]() and accessed throughout the application via Prisma Client, which is instantiated through `PrismaService`.

---

## Core Entity Overview

The database schema consists of models organized around portfolio management:

| Model | Purpose | Key Relationships |
|-------|---------|-------------------|
| `User` | User account and authentication | Root of data hierarchy [prisma/schema.prisma:261-288]() |
| `Account` | Financial accounts (e.g., brokerage, bank) | Belongs to `User`, has many `Orders` [prisma/schema.prisma:29-51]() |
| `Order` | Investment activities (buy, sell, dividend) | Belongs to `User`, `Account`, `SymbolProfile` [prisma/schema.prisma:137-163]() |
| `SymbolProfile` | Asset profiles (stocks, ETFs, crypto) | Has many `Orders`, belongs to optional `User` [prisma/schema.prisma:186-224]() |
| `Subscription` | Premium subscription tracking | Belongs to `User` [prisma/schema.prisma:238-248]() |
| `Settings` | User preferences and configuration | One-to-one with `User` [prisma/schema.prisma:179-184]() |
| `Tag` | Custom labels for activities | Many-to-many with `Order` [prisma/schema.prisma:249-259]() |
| `Platform` | Trading platforms (e.g., Interactive Brokers) | Has many `Accounts` [prisma/schema.prisma:165-172]() |
| `MarketData` | Historical price data | Keyed by `dataSource`, `symbol`, `date` [prisma/schema.prisma:119-135]() |
| `AccountBalance` | Account balance history | Belongs to `Account` [prisma/schema.prisma:53-66]() |

**Sources:** [prisma/schema.prisma:1-361]()

---

## Entity Relationship Diagram

This diagram illustrates the core data model and how user-specific entities relate to global market data.

```mermaid
erDiagram
    User ||--o{ Account : "owns"
    User ||--o{ Order : "creates"
    User ||--o{ Subscription : "has"
    User ||--o{ Tag : "creates"
    User ||--|| Settings : "has"
    User ||--|| Analytics : "has"
    User ||--o{ Access : "grants"
    User ||--o{ Access : "receives"
    User ||--o{ ApiKey : "owns"
    User ||--o{ AuthDevice : "registers"
    User ||--o{ SymbolProfile : "creates custom"
    User }o--o{ SymbolProfile : "watches (watchlist)"
    
    Account ||--o{ Order : "contains"
    Account }o--|| Platform : "uses"
    Account ||--o{ AccountBalance : "has history"
    Account ||--|| User : "belongs to"
    
    Order }o--|| SymbolProfile : "references"
    Order }o--|| Account : "in"
    Order }o--o{ Tag : "tagged with"
    Order ||--|| User : "owned by"
    
    SymbolProfile ||--o{ Order : "used in"
    SymbolProfile ||--o| SymbolProfileOverrides : "has custom data"
    
    Platform ||--o{ Account : "hosts"
    
    Tag }o--o{ Order : "tags"
    Tag }o--|| User : "created by"
    
    MarketData
    Property
    AssetProfileResolution
```

**Sources:** [prisma/schema.prisma:12-288]()

---

## Detailed Entity Descriptions

### User Model

The `User` model is the root entity for all user-specific data in the system.

```prisma
model User {
  id            String          @id @default(uuid())
  accessToken   String?
  provider      Provider        @default(ANONYMOUS)
  role          Role            @default(USER)
  thirdPartyId  String?
  createdAt     DateTime        @default(now())
  updatedAt     DateTime        @updatedAt
  
  // Relationships
  accounts      Account[]
  activities    Order[]
  settings      Settings?
  subscriptions Subscription[]
  tags          Tag[]
  accessesGive  Access[]        @relation("accessGive")
  accessesGet   Access[]        @relation("accessGet")
  apiKeys       ApiKey[]
  analytics     Analytics?
  authDevices   AuthDevice[]
  watchlist     SymbolProfile[] @relation("UserWatchlist")
  SymbolProfile SymbolProfile[]
}
```

**Key Fields:**
- `accessToken`: Hashed token for anonymous user authentication [apps/api/src/app/user/user.service.ts:72-83]().
- `provider`: Authentication provider (ANONYMOUS, GOOGLE, INTERNET_IDENTITY, OIDC).
- `role`: User role (USER, ADMIN, DEMO, INACTIVE) [prisma/schema.prisma:341-346]().

**Sources:** [prisma/schema.prisma:261-288](), [apps/api/src/app/user/user.service.ts:99-164]()

### Account Model

The `Account` model represents financial accounts where assets are held.

```prisma
model Account {
  id         String           @default(uuid())
  userId     String
  name       String?
  balance    Float            @default(0)
  currency   String?
  comment    String?
  isExcluded Boolean          @default(false)
  platformId String?
  createdAt  DateTime         @default(now())
  updatedAt  DateTime         @updatedAt
  
  // Relationships
  user       User             @relation(fields: [userId], onDelete: Cascade, references: [id])
  platform   Platform?        @relation(fields: [platformId], references: [id])
  activities Order[]
  balances   AccountBalance[]
  
  @@id([id, userId])
}
```

**Key Fields:**
- `balance`: Current cash balance in account currency [prisma/schema.prisma:31]().
- `isExcluded`: Whether to exclude from analysis (e.g., hidden accounts) [prisma/schema.prisma:37]().

**Composite Key:** Uses `[id, userId]` to ensure uniqueness per user [prisma/schema.prisma:45]().

**Sources:** [prisma/schema.prisma:29-51]()

### Order Model

The `Order` model (referred to as "Activity" in the UI) represents all portfolio activities.

```prisma
model Order {
  id              String        @id @default(uuid())
  userId          String
  accountId       String?
  accountUserId   String?
  symbolProfileId String
  date            DateTime
  type            Type
  quantity        Float
  unitPrice       Float
  fee             Float
  currency        String?
  comment         String?
  isDraft         Boolean       @default(false)
  createdAt       DateTime      @default(now())
  updatedAt       DateTime      @updatedAt
  
  // Relationships
  user            User          @relation(fields: [userId], onDelete: Cascade, references: [id])
  account         Account?      @relation(fields: [accountId, accountUserId], references: [id, userId])
  SymbolProfile   SymbolProfile @relation(fields: [symbolProfileId], references: [id])
  tags            Tag[]
}
```

**Key Fields:**
- `type`: Activity type (BUY, SELL, DIVIDEND, FEE, INTEREST, LIABILITY) [prisma/schema.prisma:348-355]().
- `quantity`: Number of shares/units.
- `unitPrice`: Price per unit in activity currency.
- `isDraft`: Flag for future or pending transactions [prisma/schema.prisma:147]().

**Sources:** [prisma/schema.prisma:137-163]()

### SymbolProfile Model

The `SymbolProfile` model stores asset information for stocks, ETFs, cryptocurrencies, and other securities.

```prisma
model SymbolProfile {
  id                     String                  @id @default(uuid())
  symbol                 String
  dataSource             DataSource
  name                   String?
  currency               String
  assetClass             AssetClass?
  assetSubClass          AssetSubClass?
  isin                   String?
  cusip                  String?
  figi                   String?
  figiComposite          String?
  figiShareClass         String?
  url                    String?
  comment                String?
  isActive               Boolean                 @default(true)
  userId                 String?
  countries              Json?
  holdings               Json?                   @default("[]")
  sectors                Json?
  symbolMapping          Json?
  scraperConfiguration   Json?
  createdAt              DateTime                @default(now())
  updatedAt              DateTime                @updatedAt
  
  // Relationships
  activities             Order[]
  user                   User?                   @relation(fields: [userId], onDelete: Cascade, references: [id])
  watchedBy              User[]                  @relation("UserWatchlist")
  SymbolProfileOverrides SymbolProfileOverrides?
  
  @@unique([dataSource, symbol])
}
```

**Key Fields:**
- `symbol`: Ticker symbol (e.g., AAPL).
- `dataSource`: Data provider (YAHOO, COINGECKO, etc.) [prisma/schema.prisma:317-327]().
- `assetClass`: High-level classification (EQUITY, LIQUIDITY, etc.) [prisma/schema.prisma:295-302]().
- `userId`: If present, this is a private asset profile created by a specific user [prisma/schema.prisma:211]().

**Sources:** [prisma/schema.prisma:186-224]()

---

## Data Flow: Code to Database

The following diagram bridges the Gap between the `ImportService` logic and the persistence layer.

```mermaid
graph TD
    subgraph "Code Entity Space (ImportService)"
        Import["ImportService.import()"]
        ImportDividends["ImportService.getDividends()"]
        Mapping["accountIdMapping / assetProfileSymbolMapping"]
    end

    subgraph "Database Entity Space (PostgreSQL)"
        DB_User["User Model"]
        DB_Account["Account Model"]
        DB_Order["Order Model"]
        DB_Profile["SymbolProfile Model"]
        DB_Balance["AccountBalance Model"]
    end

    Import -->|resolves| Mapping
    Import -->|writes| DB_Account
    Import -->|writes| DB_Order
    ImportDividends -->|reads| DB_Profile
    ImportDividends -->|queries| DB_Balance
    Mapping -.->|references| DB_User
    DB_Order -->|belongsTo| DB_Account
    DB_Order -->|references| DB_Profile
```

**Sources:** [apps/api/src/app/import/import.service.ts:176-200](), [apps/api/src/app/import/import.service.ts:59-113]()

---

## Key Relationships and Cascading Behavior

### Cascading Deletes
- **User → Everything**: When a `User` is deleted, their `Accounts`, `Orders`, `Subscriptions`, `Tags`, `Settings`, `Analytics`, `ApiKey`, and `AuthDevice` records are automatically removed via `onDelete: Cascade` [prisma/schema.prisma:42, 74, 86, 113, 154, 182, 210, 246, 256]().
- **Account → Balance**: Deleting an `Account` removes all associated `AccountBalance` history [prisma/schema.prisma:54]().

### Cross-Entity References
- **Order to Account**: An `Order` references an `Account` using a composite foreign key `[accountId, accountUserId]` to ensure data integrity (an order must belong to an account owned by the same user) [prisma/schema.prisma:138]().
- **Watchlist**: Implemented as an implicit many-to-many relationship between `User` and `SymbolProfile` named `UserWatchlist` [prisma/schema.prisma:212, 287]().

---

## Enumerations

Ghostfolio uses several enums to enforce data consistency:

| Enum | Values | Source |
|------|--------|--------|
| `Type` | `BUY`, `SELL`, `DIVIDEND`, `FEE`, `INTEREST`, `LIABILITY` | [prisma/schema.prisma:348-355]() |
| `DataSource` | `ALPHA_VANTAGE`, `COINGECKO`, `EOD_HISTORICAL_DATA`, `FINANCIAL_MODELING_PREP`, `GHOSTFOLIO`, `GOOGLE_SHEETS`, `MANUAL`, `RAPID_API`, `YAHOO` | [prisma/schema.prisma:317-327]() |
| `AssetClass` | `ALTERNATIVE_INVESTMENT`, `COMMODITY`, `EQUITY`, `FIXED_INCOME`, `LIQUIDITY`, `REAL_ESTATE` | [prisma/schema.prisma:295-302]() |
| `Role` | `ADMIN`, `DEMO`, `INACTIVE`, `USER` | [prisma/schema.prisma:341-346]() |

---

## Database Indexing Strategy

To support performant portfolio analysis, the schema includes several indexes:

- **Market Price Lookups**: `MarketData` is indexed by `[dataSource, symbol]` and `date` for fast historical price retrieval [prisma/schema.prisma:130-131]().
- **Portfolio Queries**: `Order` is indexed by `userId`, `accountId`, and `date` to speed up portfolio aggregation [prisma/schema.prisma:158-162]().
- **Asset Discovery**: `SymbolProfile` is indexed by `symbol`, `isin`, `name`, and `assetClass` [prisma/schema.prisma:216-223]().

**Sources:** [prisma/schema.prisma:1-361]()

---

# Page: Subscription and Payment System

# Subscription and Payment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/api/src/app/subscription/subscription.controller.ts](apps/api/src/app/subscription/subscription.controller.ts)
- [apps/api/src/app/subscription/subscription.service.ts](apps/api/src/app/subscription/subscription.service.ts)
- [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts](apps/client/src/app/components/user-account-membership/user-account-membership.component.ts)
- [apps/client/src/app/components/user-account-membership/user-account-membership.html](apps/client/src/app/components/user-account-membership/user-account-membership.html)
- [apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.component.ts](apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.component.ts)
- [apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.html](apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.html)
- [apps/client/src/app/pages/blog/2023/03/1000-stars-on-github/1000-stars-on-github-page.component.ts](apps/client/src/app/pages/blog/2023/03/1000-stars-on-github/1000-stars-on-github-page.component.ts)
- [apps/client/src/app/pages/blog/2023/05/unlock-your-financial-potential-with-ghostfolio/unlock-your-financial-potential-with-ghostfolio-page.component.ts](apps/client/src/app/pages/blog/2023/05/unlock-your-financial-potential-with-ghostfolio/unlock-your-financial-potential-with-ghostfolio-page.component.ts)
- [apps/client/src/app/pages/blog/2023/07/exploring-the-path-to-fire/exploring-the-path-to-fire-page.component.ts](apps/client/src/app/pages/blog/2023/07/exploring-the-path-to-fire/exploring-the-path-to-fire-page.component.ts)
- [apps/client/src/app/pages/blog/2023/11/black-week-2023/black-week-2023-page.component.ts](apps/client/src/app/pages/blog/2023/11/black-week-2023/black-week-2023-page.component.ts)
- [apps/client/src/app/pages/blog/2024/11/black-weeks-2024/black-weeks-2024-page.component.ts](apps/client/src/app/pages/blog/2024/11/black-weeks-2024/black-weeks-2024-page.component.ts)
- [apps/client/src/app/pages/pricing/pricing-page.component.ts](apps/client/src/app/pages/pricing/pricing-page.component.ts)
- [apps/client/src/app/pages/pricing/pricing-page.html](apps/client/src/app/pages/pricing/pricing-page.html)
- [apps/client/src/app/pages/pricing/pricing-page.scss](apps/client/src/app/pages/pricing/pricing-page.scss)
- [libs/common/src/lib/interfaces/responses/create-stripe-checkout-session-response.interface.ts](libs/common/src/lib/interfaces/responses/create-stripe-checkout-session-response.interface.ts)
- [libs/common/src/lib/interfaces/subscription-offer.interface.ts](libs/common/src/lib/interfaces/subscription-offer.interface.ts)
- [libs/ui/src/lib/logo/logo.component.html](libs/ui/src/lib/logo/logo.component.html)
- [libs/ui/src/lib/logo/logo.component.scss](libs/ui/src/lib/logo/logo.component.scss)
- [libs/ui/src/lib/logo/logo.component.stories.ts](libs/ui/src/lib/logo/logo.component.stories.ts)
- [libs/ui/src/lib/logo/logo.component.ts](libs/ui/src/lib/logo/logo.component.ts)
- [libs/ui/src/lib/membership-card/index.ts](libs/ui/src/lib/membership-card/index.ts)
- [libs/ui/src/lib/membership-card/membership-card.component.html](libs/ui/src/lib/membership-card/membership-card.component.html)
- [libs/ui/src/lib/membership-card/membership-card.component.scss](libs/ui/src/lib/membership-card/membership-card.component.scss)
- [libs/ui/src/lib/membership-card/membership-card.component.stories.ts](libs/ui/src/lib/membership-card/membership-card.component.stories.ts)
- [libs/ui/src/lib/membership-card/membership-card.component.ts](libs/ui/src/lib/membership-card/membership-card.component.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



The subscription system in Ghostfolio manages the transition between free and paid tiers for the cloud-hosted SaaS offering. It handles Stripe integration, automated payment flows, coupon redemption, and dynamic feature gating based on the user's active subscription status.

## Overview

Ghostfolio uses a tiered model to balance its Open Source roots with the operational costs of the cloud offering. The system is built around three primary tiers:

1.  **Open Source (OSS)**: Self-hosted instances where all features are available by default.
2.  **Basic**: The default free tier for cloud users with limited feature access. [apps/client/src/app/pages/pricing/pricing-page.html:102-151]()
3.  **Premium**: The paid tier for cloud users, providing full access to advanced analytics, professional data providers, and API keys. [apps/api/src/app/subscription/subscription.service.ts:193-196]()

### System Interaction Diagram

This diagram maps the high-level subscription flow to specific code entities within the NestJS backend and Angular frontend.

```mermaid
graph TD
    subgraph "Frontend (Angular)"
        Pricing["GfPricingPageComponent"]
        Membership["GfUserAccountMembershipComponent"]
        DataSvc["DataService (UI)"]
    end

    subgraph "Backend (NestJS)"
        SubCtrl["SubscriptionController"]
        SubSvc["SubscriptionService"]
        Prisma["PrismaService (Database)"]
    end

    subgraph "External"
        StripeAPI["Stripe API"]
    end

    Pricing -- "onCheckout()" --> DataSvc
    Membership -- "onRedeemCoupon()" --> DataSvc
    DataSvc -- "POST /subscription/stripe/checkout-session" --> SubCtrl
    DataSvc -- "POST /subscription/redeem-coupon" --> SubCtrl
    
    SubCtrl -- "createStripeCheckoutSession()" --> SubSvc
    SubCtrl -- "redeemCoupon()" --> SubSvc
    
    SubSvc -- "sessions.create()" --> StripeAPI
    SubSvc -- "subscription.create()" --> Prisma
    
    StripeAPI -- "Redirect Callback" --> SubCtrl
    SubCtrl -- "createSubscriptionViaStripe()" --> SubSvc
```

**Sources:**
*   [apps/api/src/app/subscription/subscription.controller.ts:35-135]()
*   [apps/api/src/app/subscription/subscription.service.ts:26-228]()
*   [apps/client/src/app/pages/pricing/pricing-page.component.ts:50-170]()
*   [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts:42-213]()

---

## Stripe Payment Integration

Ghostfolio integrates with Stripe to handle secure checkout sessions. The `SubscriptionService` initializes the Stripe SDK using the `STRIPE_SECRET_KEY` and handles the creation of hosted checkout pages.

*   **Checkout Flow**: Users are redirected to a Stripe-hosted UI to complete their purchase. [apps/api/src/app/subscription/subscription.service.ts:64-104]()
*   **Callback Handling**: After successful payment, Stripe redirects the user back to the `stripe/callback` endpoint, which triggers the final subscription creation in the database. [apps/api/src/app/subscription/subscription.controller.ts:94-113]()

For technical details on session configuration and webhook security, see **[Stripe Payment Integration](#3.1)**.

**Sources:**
*   [apps/api/src/app/subscription/subscription.service.ts:35-42]()
*   [apps/api/src/app/subscription/subscription.controller.ts:115-134]()

---

## Subscription Tiers and Offers

Subscription logic is driven by "Offers," which define the price, duration, and potential bonuses (like duration extensions).

### Offer Types
The system dynamically calculates which offer to show a user based on their account age and current status:
*   **Default**: Standard pricing for new users. [apps/api/src/app/subscription/subscription.service.ts:198-200]()
*   **Renewal**: Discounted or specific pricing for existing subscribers. [apps/api/src/app/subscription/subscription.service.ts:176]()
*   **Early Bird**: Special offers for users who joined before specific milestones (e.g., 2023, 2024). [apps/api/src/app/subscription/subscription.service.ts:178-184]()

### Pricing Logic
Pricing and coupon configurations are stored as JSON blobs in the `Property` table via `PropertyService`, keyed by `PROPERTY_STRIPE_CONFIG`. [apps/api/src/app/subscription/subscription.service.ts:53-56]()

For details on how features are gated and how specific offers are structured, see **[Subscription Tiers and Offers](#3.2)**.

**Sources:**
*   [apps/api/src/app/subscription/subscription.service.ts:164-207]()
*   [libs/common/src/lib/interfaces/subscription-offer.interface.ts:1-12]()

---

## Coupon Redemption

Ghostfolio supports a standalone coupon system that allows users to bypass Stripe for specific promotions or trials.

*   **Redemption Process**: Users enter a code in the Membership UI. [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts:163-212]()
*   **Backend Validation**: The `SubscriptionController` validates the code against `PROPERTY_COUPONS`. If valid, it creates a subscription with a price of `0` and deletes the single-use coupon. [apps/api/src/app/subscription/subscription.controller.ts:43-92]()

### Coupon Data Structure

| Entity | Role | Source |
| :--- | :--- | :--- |
| `Coupon` Interface | Defines `code`, `duration`, and `id`. | `libs/common/src/lib/interfaces/coupon.interface.ts` |
| `redeem-coupon` API | Validates and applies the coupon to a `userId`. | [apps/api/src/app/subscription/subscription.controller.ts:43-92]() |
| `PropertyService` | Stores the list of valid coupons in the database. | [apps/api/src/app/subscription/subscription.controller.ts:54-55]() |

**Sources:**
*   [apps/api/src/app/subscription/subscription.controller.ts:43-92]()
*   [apps/client/src/app/components/user-account-membership/user-account-membership.html:60-70]()

---

## Feature Gating and Permissions

Access to specific components (like the FIRE Calculator or advanced allocations) is controlled by the user's `SubscriptionType`.

```mermaid
graph LR
    subgraph "Subscription State"
        User["User Object"]
        Sub["subscription.type"]
    end

    subgraph "Feature Gating"
        Basic["Basic Tier"]
        Premium["Premium Tier"]
    end

    subgraph "UI Access"
        LimitUI["Limited Transactions/Summary"]
        FullUI["FIRE Calc, Benchmarks, API Keys"]
    end

    User --> Sub
    Sub -- "Basic" --> Basic
    Sub -- "Premium" --> Premium
    
    Basic --> LimitUI
    Premium --> FullUI
```

**Sources:**
*   [apps/client/src/app/pages/pricing/pricing-page.html:121-148]()
*   [apps/api/src/app/subscription/subscription.service.ts:190-196]()
*   [apps/client/src/app/components/user-account-membership/user-account-membership.html:12-23]()

---

# Page: Stripe Payment Integration

# Stripe Payment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/api/src/app/subscription/subscription.controller.ts](apps/api/src/app/subscription/subscription.controller.ts)
- [apps/api/src/app/subscription/subscription.service.ts](apps/api/src/app/subscription/subscription.service.ts)
- [apps/client/src/app/components/subscription-interstitial-dialog/interfaces/interfaces.ts](apps/client/src/app/components/subscription-interstitial-dialog/interfaces/interfaces.ts)
- [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.component.ts](apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.component.ts)
- [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.html](apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.html)
- [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.scss](apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.scss)
- [apps/client/src/app/services/user/user.service.ts](apps/client/src/app/services/user/user.service.ts)
- [libs/common/src/lib/interfaces/responses/create-stripe-checkout-session-response.interface.ts](libs/common/src/lib/interfaces/responses/create-stripe-checkout-session-response.interface.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This document details the Stripe payment integration used in Ghostfolio's subscription system. It covers the technical implementation of Stripe checkout sessions, payment callback handling, and subscription creation workflows. For information about subscription tiers, offers, and pricing logic, see [Subscription Tiers and Offers](3.2). For the broader subscription system architecture and coupon redemption, see [Subscription and Payment System](3).

---

## System Overview

Ghostfolio integrates with Stripe to process premium subscription payments. The integration uses Stripe's Checkout Sessions API for hosted payment pages and implements a callback-based flow to create subscriptions after successful payment. The system stores subscription offer metadata in Stripe session metadata to ensure accurate subscription creation after payment completion.

**Sources:** [apps/api/src/app/subscription/subscription.service.ts:1-228]()

---

## Stripe Client Initialization

The `SubscriptionService` class initializes the Stripe client during construction when the `ENABLE_FEATURE_SUBSCRIPTION` feature flag is enabled.

```mermaid
graph TB
    Constructor["SubscriptionService<br/>Constructor"]
    ConfigService["ConfigurationService"]
    FeatureFlag{"ENABLE_FEATURE_SUBSCRIPTION<br/>enabled?"}
    InitStripe["Initialize Stripe client<br/>with STRIPE_SECRET_KEY"]
    StripeInstance["stripe: Stripe<br/>API version: 2026-02-25.clover"]
    Skip["Skip initialization"]
    
    Constructor --> ConfigService
    ConfigService --> FeatureFlag
    FeatureFlag -->|Yes| InitStripe
    FeatureFlag -->|No| Skip
    InitStripe --> StripeInstance
```

**Sources:** [apps/api/src/app/subscription/subscription.service.ts:29-42]()

The Stripe client is configured with:
- **Secret Key**: Retrieved from `STRIPE_SECRET_KEY` environment variable [apps/api/src/app/subscription/subscription.service.ts:36-36]().
- **API Version**: Fixed at `2026-02-25.clover` for consistency [apps/api/src/app/subscription/subscription.service.ts:38-38]().

| Configuration | Value | Source |
|--------------|--------|--------|
| Stripe Package Version | `20.4.1` | [package.json:137]() |
| API Version | `2026-02-25.clover` | [apps/api/src/app/subscription/subscription.service.ts:38]() |

---

## Checkout Session Creation Flow

The checkout session creation flow involves the frontend request, the backend controller, and the Stripe API.

```mermaid
sequenceDiagram
    participant Client as "Frontend<br/>(Angular)"
    participant Controller as "SubscriptionController<br/>POST /subscription/stripe/checkout-session"
    participant Service as "SubscriptionService<br/>createStripeCheckoutSession()"
    participant PropertySvc as "PropertyService<br/>getByKey()"
    participant Stripe as "Stripe API<br/>checkout.sessions.create()"
    
    Client->>Controller: POST {priceId, couponId?}
    Controller->>Service: createStripeCheckoutSession({priceId, couponId, user})
    Service->>PropertySvc: getByKey(PROPERTY_STRIPE_CONFIG)
    PropertySvc-->>Service: subscriptionOffers
    Service->>Service: Find offer by priceId
    Service->>Stripe: checkout.sessions.create(params)
    Note over Service,Stripe: Includes metadata with<br/>subscriptionOffer JSON
    Stripe-->>Service: {url: sessionUrl}
    Service-->>Controller: {sessionUrl}
    Controller-->>Client: {sessionUrl}
    Client->>Stripe: Redirect to session.url
```

**Sources:** [apps/api/src/app/subscription/subscription.controller.ts:115-135](), [apps/api/src/app/subscription/subscription.service.ts:44-105]()

### Controller Endpoint

The `POST /subscription/stripe/checkout-session` endpoint is protected by JWT authentication and permission guards [apps/api/src/app/subscription/subscription.controller.ts:116-116](). It accepts:

```typescript
{
  priceId: string;      // Stripe Price ID
  couponId?: string;    // Optional Stripe Coupon ID
}
```

**Sources:** [apps/api/src/app/subscription/subscription.controller.ts:117-119]()

### Session Configuration Parameters

The `createStripeCheckoutSession()` method constructs a `Stripe.Checkout.SessionCreateParams` object [apps/api/src/app/subscription/subscription.service.ts:64-88]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `cancel_url` | `{ROOT_URL}/{language}/account` | Redirect destination if user cancels |
| `client_reference_id` | `user.id` | User ID for subscription association |
| `line_items` | `[{price: priceId, quantity: 1}]` | Single subscription item |
| `locale` | User's language or `DEFAULT_LANGUAGE_CODE` | Checkout page localization |
| `metadata.subscriptionOffer` | JSON string of offer details | Persisted for callback processing |
| `mode` | `'payment'` | One-time payment mode |
| `payment_method_types` | `['card']` | Card payments only |
| `success_url` | `/api/v1/subscription/stripe/callback?checkoutSessionId={CHECKOUT_SESSION_ID}` | Callback endpoint with session ID |

**Sources:** [apps/api/src/app/subscription/subscription.service.ts:64-88]()

---

## Payment Callback Flow

After successful payment, Stripe redirects the user to the `success_url` with the checkout session ID.

```mermaid
sequenceDiagram
    participant Stripe as "Stripe Checkout"
    participant Browser as "User Browser"
    participant Callback as "SubscriptionController<br/>GET /subscription/stripe/callback"
    participant Service as "SubscriptionService<br/>createSubscriptionViaStripe()"
    participant StripeAPI as "Stripe API<br/>sessions.retrieve()"
    participant CreateSub as "SubscriptionService<br/>createSubscription()"
    participant DB as "PrismaService<br/>subscription.create()"
    
    Stripe->>Browser: Redirect to success_url
    Browser->>Callback: GET ?checkoutSessionId=xxx
    Callback->>Service: createSubscriptionViaStripe(sessionId)
    Service->>StripeAPI: checkout.sessions.retrieve(sessionId)
    StripeAPI-->>Service: Session object with metadata
    Service->>Service: Parse metadata.subscriptionOffer
    Service->>CreateSub: createSubscription({userId, price, durationExtension})
    CreateSub->>DB: INSERT INTO Subscription
    DB-->>CreateSub: Subscription created
    CreateSub-->>Service: Success
    Service-->>Callback: userId
    Callback->>Browser: Redirect to /en/account/membership
```

**Sources:** [apps/api/src/app/subscription/subscription.controller.ts:94-113](), [apps/api/src/app/subscription/subscription.service.ts:137-162]()

### Session Retrieval and Processing

The `createSubscriptionViaStripe()` method [apps/api/src/app/subscription/subscription.service.ts:137-162]():

1. **Retrieves the session** from Stripe using `stripe.checkout.sessions.retrieve(aCheckoutSessionId)` [apps/api/src/app/subscription/subscription.service.ts:142-142]().
2. **Parses metadata**: Extracts `subscriptionOffer` JSON from session metadata [apps/api/src/app/subscription/subscription.service.ts:144-146]().
3. **Extracts duration extension**: If present in the offer, uses for extended subscriptions [apps/api/src/app/subscription/subscription.service.ts:149-149]().
4. **Calculates price**: Uses `session.amount_total / 100` (converts cents to currency units) [apps/api/src/app/subscription/subscription.service.ts:154-154]().
5. **Creates subscription**: Calls `createSubscription()` with user ID from `client_reference_id` [apps/api/src/app/subscription/subscription.service.ts:152-156]().

---

## Subscription Creation

The `createSubscription()` method calculates the expiration date and persists the record.

```mermaid
graph TB
    Input["Input Parameters:<br/>userId, price, duration, durationExtension?"]
    CalcExpiry["Calculate expiresAt:<br/>new Date() + ms(duration)"]
    AddExtension{"durationExtension<br/>provided?"}
    ExtendExpiry["expiresAt += ms(durationExtension)"]
    CreateRecord["Prisma: Create Subscription Record"]
    DB[("PostgreSQL<br/>Subscription table")]
    
    Input --> CalcExpiry
    CalcExpiry --> AddExtension
    AddExtension -->|Yes| ExtendExpiry
    AddExtension -->|No| CreateRecord
    ExtendExpiry --> CreateRecord
    CreateRecord --> DB
```

**Sources:** [apps/api/src/app/subscription/subscription.service.ts:107-135]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `userId` | `string` | Required | User identifier |
| `price` | `number` | Required | Subscription price |
| `duration` | `StringValue` | `'1 year'` | Base subscription duration |
| `durationExtension` | `StringValue` | `undefined` | Optional additional duration |

**Sources:** [apps/api/src/app/subscription/subscription.service.ts:113-117]()

---

## Subscription Interstitial Dialog

Ghostfolio features an interstitial dialog to encourage users to upgrade to Premium. This is triggered based on user permissions.

```mermaid
graph TD
    UserService["UserService.fetchUser()"]
    CheckPerm["hasPermission(enableSubscriptionInterstitial)"]
    OpenDialog["MatDialog.open(GfSubscriptionInterstitialDialogComponent)"]
    DialogUI["GfSubscriptionInterstitialDialogComponent"]
    SkipTimer["Skip button delay (5s)"]
    UpgradeLink["Upgrade Plan -> /pricing"]

    UserService --> CheckPerm
    CheckPerm -->|True| OpenDialog
    OpenDialog --> DialogUI
    DialogUI --> SkipTimer
    DialogUI --> UpgradeLink
```

**Sources:** [apps/client/src/app/services/user/user.service.ts:146-169](), [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.component.ts:47-88]()

### Behavior
- **Permission-Gated**: Only shown if the user has the `enableSubscriptionInterstitial` permission [apps/client/src/app/services/user/user.service.ts:147-151]().
- **Skip Delay**: The "Skip" button is disabled for 5 seconds to ensure visibility of the offer [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.component.ts:48-52]().
- **Variants**: The dialog displays one of four random marketing variants to test effectiveness [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.component.ts:49-64]().

**Sources:** [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.component.ts:47-88](), [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.html:1-198]()

---

## Integration Points

The Stripe payment integration connects with several other system components:

| Component | Purpose | Usage |
|-----------|---------|-------|
| `ConfigurationService` | Environment configuration | `STRIPE_SECRET_KEY`, `ROOT_URL`, `ENABLE_FEATURE_SUBSCRIPTION` [apps/api/src/app/subscription/subscription.service.ts:34-40]() |
| `PropertyService` | Dynamic configuration storage | Retrieve subscription offers from `PROPERTY_STRIPE_CONFIG` [apps/api/src/app/subscription/subscription.service.ts:56-56]() |
| `PrismaService` | Database access | Create subscription records in PostgreSQL [apps/api/src/app/subscription/subscription.service.ts:124-134]() |
| `Stripe` (npm package) | Stripe API client | All Stripe API operations [apps/api/src/app/subscription/subscription.service.ts:23-23]() |

**Sources:** [apps/api/src/app/subscription/subscription.service.ts:26-33]()

---

# Page: Subscription Tiers and Offers

# Subscription Tiers and Offers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts](apps/client/src/app/components/user-account-membership/user-account-membership.component.ts)
- [apps/client/src/app/components/user-account-membership/user-account-membership.html](apps/client/src/app/components/user-account-membership/user-account-membership.html)
- [apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.component.ts](apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.component.ts)
- [apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.html](apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.html)
- [apps/client/src/app/pages/blog/2023/03/1000-stars-on-github/1000-stars-on-github-page.component.ts](apps/client/src/app/pages/blog/2023/03/1000-stars-on-github/1000-stars-on-github-page.component.ts)
- [apps/client/src/app/pages/blog/2023/05/unlock-your-financial-potential-with-ghostfolio/unlock-your-financial-potential-with-ghostfolio-page.component.ts](apps/client/src/app/pages/blog/2023/05/unlock-your-financial-potential-with-ghostfolio/unlock-your-financial-potential-with-ghostfolio-page.component.ts)
- [apps/client/src/app/pages/blog/2023/07/exploring-the-path-to-fire/exploring-the-path-to-fire-page.component.ts](apps/client/src/app/pages/blog/2023/07/exploring-the-path-to-fire/exploring-the-path-to-fire-page.component.ts)
- [apps/client/src/app/pages/blog/2023/11/black-week-2023/black-week-2023-page.component.ts](apps/client/src/app/pages/blog/2023/11/black-week-2023/black-week-2023-page.component.ts)
- [apps/client/src/app/pages/blog/2024/11/black-weeks-2024/black-weeks-2024-page.component.ts](apps/client/src/app/pages/blog/2024/11/black-weeks-2024/black-weeks-2024-page.component.ts)
- [apps/client/src/app/pages/pricing/pricing-page.component.ts](apps/client/src/app/pages/pricing/pricing-page.component.ts)
- [apps/client/src/app/pages/pricing/pricing-page.html](apps/client/src/app/pages/pricing/pricing-page.html)
- [apps/client/src/app/pages/pricing/pricing-page.scss](apps/client/src/app/pages/pricing/pricing-page.scss)
- [libs/common/src/lib/interfaces/subscription-offer.interface.ts](libs/common/src/lib/interfaces/subscription-offer.interface.ts)
- [libs/ui/src/lib/logo/logo.component.html](libs/ui/src/lib/logo/logo.component.html)
- [libs/ui/src/lib/logo/logo.component.scss](libs/ui/src/lib/logo/logo.component.scss)
- [libs/ui/src/lib/logo/logo.component.stories.ts](libs/ui/src/lib/logo/logo.component.stories.ts)
- [libs/ui/src/lib/logo/logo.component.ts](libs/ui/src/lib/logo/logo.component.ts)
- [libs/ui/src/lib/membership-card/index.ts](libs/ui/src/lib/membership-card/index.ts)
- [libs/ui/src/lib/membership-card/membership-card.component.html](libs/ui/src/lib/membership-card/membership-card.component.html)
- [libs/ui/src/lib/membership-card/membership-card.component.scss](libs/ui/src/lib/membership-card/membership-card.component.scss)
- [libs/ui/src/lib/membership-card/membership-card.component.stories.ts](libs/ui/src/lib/membership-card/membership-card.component.stories.ts)
- [libs/ui/src/lib/membership-card/membership-card.component.ts](libs/ui/src/lib/membership-card/membership-card.component.ts)

</details>



## Purpose and Scope

This document describes the subscription tier system and various subscription offer types in Ghostfolio. It covers how subscription offers are defined, stored, and presented to users based on their account history and feature gating. For details on the Stripe payment integration and checkout flow, see [Stripe Payment Integration](3.1).

## Overview

Ghostfolio differentiates between **Open Source** (self-hosted), **Basic** (free cloud), and **Premium** (paid cloud) tiers. The system presents different subscription offers to users based on their subscription history and account age, including special early-bird pricing and duration extensions.

**Sources:** [apps/client/src/app/pages/pricing/pricing-page.html:20-151](), [libs/common/src/lib/interfaces/subscription-offer.interface.ts:3-11]()

## Subscription Tiers

The application logic distinguishes between three primary modes of operation, often reflected in the UI via the `GfMembershipCardComponent` [libs/ui/src/lib/membership-card/membership-card.component.ts:1-55]().

| Tier | Type | Description |
|------|------|-------------|
| **Open Source** | Self-Hosted | For tech-savvy investors running Ghostfolio on their own infrastructure. Includes unlimited transactions and accounts [apps/client/src/app/pages/pricing/pricing-page.html:24-85](). |
| **Basic** | `Basic` | Free tier of the managed Ghostfolio cloud offering. Includes unlimited transactions and accounts but limited advanced analytics [apps/client/src/app/pages/pricing/pricing-page.html:111-151](). |
| **Premium** | `Premium` | Paid tier with full feature access, including professional data providers and advanced portfolio allocations [apps/client/src/app/pages/pricing/pricing-page.html:160-200](). |

### Feature Gating UI
The `GfPricingPageComponent` uses permissions to determine if a user can upgrade or create accounts. It fetches subscription offer details such as `price`, `coupon`, and `durationExtension` from the `DataService` [apps/client/src/app/pages/pricing/pricing-page.component.ts:111-147]().

**Sources:** [apps/client/src/app/pages/pricing/pricing-page.component.ts:111-147](), [apps/client/src/app/pages/pricing/pricing-page.html:20-200]()

## Offer Types and Logic

Subscription offers are structured to support renewals, discounts, and promotional periods (e.g., Black Friday).

### Subscription Offer Structure
The `SubscriptionOffer` interface defines the properties of a deal presented to the user:
- `price`: The numeric cost of the subscription [libs/common/src/lib/interfaces/subscription-offer.interface.ts:9]().
- `priceId`: The Stripe-specific identifier for the price [libs/common/src/lib/interfaces/subscription-offer.interface.ts:10]().
- `couponId`: Optional Stripe coupon ID for discounts [libs/common/src/lib/interfaces/subscription-offer.interface.ts:5]().
- `durationExtension`: A string (e.g., "1 month") representing bonus time added to the standard term [libs/common/src/lib/interfaces/subscription-offer.interface.ts:6]().
- `isRenewal`: Boolean indicating if the offer is for an existing subscriber [libs/common/src/lib/interfaces/subscription-offer.interface.ts:7]().

### UI Implementation of Offers
The `GfUserAccountMembershipComponent` dynamically displays offer details. If a `durationExtension` is present, it shows a "Limited Offer!" badge [apps/client/src/app/components/user-account-membership/user-account-membership.html:36-48]().

**Sources:** [libs/common/src/lib/interfaces/subscription-offer.interface.ts:3-11](), [apps/client/src/app/components/user-account-membership/user-account-membership.html:12-49]()

## Pricing Logic and Data Flow

The frontend coordinates with the backend via the `DataService` to fetch current offers and initiate the checkout process.

### Code Entity Space to Natural Language Space

The following diagram maps UI components and services to the subscription business logic.

```mermaid
graph TD
    subgraph "UI Layer"
        PricingPage["GfPricingPageComponent"]
        MembershipCard["GfMembershipCardComponent"]
        AccountMembership["GfUserAccountMembershipComponent"]
    end

    subgraph "Service Layer"
        DataService["DataService (UI)"]
        UserService["UserService (Client)"]
    end

    subgraph "Data Entities"
        SubOffer["SubscriptionOffer Interface"]
        UserObj["User Object (with Subscription)"]
    end

    PricingPage -->|"fetchInfo()"| DataService
    AccountMembership -->|"stateChanged"| UserService
    UserService -->|"contains"| UserObj
    DataService -->|"returns"| SubOffer
    AccountMembership -->|"onCheckout()"| DataService
```

**Sources:** [apps/client/src/app/pages/pricing/pricing-page.component.ts:96-147](), [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts:58-105](), [libs/common/src/lib/interfaces/subscription-offer.interface.ts:3-11]()

### Checkout and Redemption Flow

The system supports two ways to acquire Premium: Stripe Checkout and Coupon Redemption.

1.  **Stripe Checkout**: The `onCheckout()` function in `GfPricingPageComponent` or `GfUserAccountMembershipComponent` calls `dataService.createStripeCheckoutSession` with a `priceId` and `couponId`. It then redirects the browser to the `sessionUrl` returned by the API [apps/client/src/app/pages/pricing/pricing-page.component.ts:150-169]().
2.  **Coupon Redemption**: The `onRedeemCoupon()` function in `GfUserAccountMembershipComponent` prompts the user for a code and calls `dataService.redeemCoupon(couponCode)`. Upon success, it triggers a page reload to refresh the user state [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts:163-212]().

```mermaid
sequenceDiagram
    participant User
    participant Component as GfUserAccountMembershipComponent
    participant DS as DataService
    participant API as Backend API

    User->>Component: Clicks "Redeem Coupon"
    Component->>User: Prompt for Code
    User->>Component: Enters "SAVE75"
    Component->>DS: redeemCoupon("SAVE75")
    DS->>API: POST /api/v1/subscription/redeem-coupon
    API-->>DS: Success
    DS-->>Component: Observable Complete
    Component->>User: Show Success SnackBar
    Component->>User: window.location.reload()
```

**Sources:** [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts:107-126](), [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts:163-212]()

## Promotional Campaigns

Ghostfolio has a history of seasonal promotions, such as Black Friday deals. These are implemented as dedicated blog pages that link directly to the pricing page with specific context or pre-applied logic.

*   **Black Friday 2022**: Offered 75% off the Premium annual plan [apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.html:16-28]().
*   **Black Weeks 2024**: Continued the tradition of seasonal discounts to fund ongoing development and professional data providers [apps/client/src/app/pages/pricing/pricing-page.html:7-11]().

**Sources:** [apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.html:1-55](), [apps/client/src/app/pages/pricing/pricing-page.html:5-18]()

---

# Page: Portfolio Management

# Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/activities/activities.controller.ts](apps/api/src/app/activities/activities.controller.ts)
- [apps/api/src/app/activities/activities.service.ts](apps/api/src/app/activities/activities.service.ts)
- [apps/api/src/app/export/export.controller.ts](apps/api/src/app/export/export.controller.ts)
- [apps/api/src/app/export/export.module.ts](apps/api/src/app/export/export.module.ts)
- [apps/api/src/app/export/export.service.ts](apps/api/src/app/export/export.service.ts)
- [apps/api/src/app/portfolio/portfolio.controller.ts](apps/api/src/app/portfolio/portfolio.controller.ts)
- [apps/api/src/app/portfolio/portfolio.service.ts](apps/api/src/app/portfolio/portfolio.service.ts)
- [apps/client/src/app/components/home-holdings/home-holdings.component.ts](apps/client/src/app/components/home-holdings/home-holdings.component.ts)
- [apps/client/src/app/components/home-overview/home-overview.component.ts](apps/client/src/app/components/home-overview/home-overview.component.ts)
- [apps/client/src/app/components/home-overview/home-overview.html](apps/client/src/app/components/home-overview/home-overview.html)
- [apps/client/src/app/components/home-overview/home-overview.scss](apps/client/src/app/components/home-overview/home-overview.scss)
- [apps/client/src/app/components/portfolio-performance/portfolio-performance.component.html](apps/client/src/app/components/portfolio-performance/portfolio-performance.component.html)
- [apps/client/src/app/components/portfolio-performance/portfolio-performance.component.scss](apps/client/src/app/components/portfolio-performance/portfolio-performance.component.scss)
- [apps/client/src/app/components/portfolio-performance/portfolio-performance.component.ts](apps/client/src/app/components/portfolio-performance/portfolio-performance.component.ts)
- [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts](apps/client/src/app/pages/portfolio/activities/activities-page.component.ts)
- [apps/client/src/app/pages/portfolio/activities/activities-page.html](apps/client/src/app/pages/portfolio/activities/activities-page.html)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts](apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.html](apps/client/src/app/pages/portfolio/allocations/allocations-page.html)
- [apps/client/src/app/pages/public/public-page.html](apps/client/src/app/pages/public/public-page.html)
- [libs/common/src/lib/interfaces/index.ts](libs/common/src/lib/interfaces/index.ts)
- [libs/common/src/lib/interfaces/portfolio-performance.interface.ts](libs/common/src/lib/interfaces/portfolio-performance.interface.ts)
- [libs/ui/src/lib/activities-table/activities-table.component.html](libs/ui/src/lib/activities-table/activities-table.component.html)
- [libs/ui/src/lib/activities-table/activities-table.component.ts](libs/ui/src/lib/activities-table/activities-table.component.ts)
- [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts](libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts)
- [libs/ui/src/lib/services/data.service.ts](libs/ui/src/lib/services/data.service.ts)
- [prisma/migrations/20260321200654_added_index_for_type_to_order/migration.sql](prisma/migrations/20260321200654_added_index_for_type_to_order/migration.sql)

</details>



## Purpose and Scope

This page documents the core portfolio management system in Ghostfolio, which is responsible for aggregating, calculating, and presenting portfolio data to users. This includes holdings, accounts, platforms, performance metrics, and market allocations.

**Scope**: This page covers the `PortfolioService` orchestration layer, REST API endpoints, data aggregation logic, and frontend integration. For detailed information on:
- Performance calculation algorithms, see [Performance Calculation](#4.3)
- Activity/transaction management, see [Activities and Transactions](#4.2)
- Portfolio visualization components, see [Portfolio Visualization](#4.4)
- Data acquisition and market data, see [Data Acquisition System](#5)

---

## Architecture Overview

The portfolio management system follows a layered architecture where `PortfolioService` acts as the central orchestrator, coordinating multiple specialized services to aggregate and compute portfolio data.

```mermaid
graph TB
    subgraph "API Layer"
        PC["PortfolioController<br/>/api/v1/portfolio/*"]
    end
    
    subgraph "Orchestration Layer"
        PS["PortfolioService<br/>apps/api/src/app/portfolio/portfolio.service.ts"]
    end
    
    subgraph "Business Services"
        OS["ActivitiesService<br/>Activity Data"]
        AS["AccountService<br/>Account & Cash Data"]
        DPS["DataProviderService<br/>Market Prices"]
        ERDS["ExchangeRateDataService<br/>Currency Conversion"]
        SPS["SymbolProfileService<br/>Asset Metadata"]
        BS["BenchmarkService<br/>Market Benchmarks"]
        RS["RulesService<br/>X-Ray Analysis"]
    end
    
    subgraph "Calculation Engine"
        PCF["PortfolioCalculatorFactory"]
        CALC["PortfolioCalculator<br/>Performance Metrics"]
    end
    
    subgraph "Data Layer"
        DB[("PostgreSQL<br/>Prisma ORM")]
    end
    
    PC --> PS
    PS --> OS
    PS --> AS
    PS --> DPS
    PS --> ERDS
    PS --> SPS
    PS --> BS
    PS --> RS
    
    PS --> PCF
    PCF --> CALC
    
    OS --> DB
    AS --> DB
    SPS --> DB
```

**Sources**: [apps/api/src/app/portfolio/portfolio.service.ts:105-119](), [apps/api/src/app/portfolio/portfolio.controller.ts:65-72]()

---

## Core Service: PortfolioService

The `PortfolioService` class is the heart of portfolio management, located at [apps/api/src/app/portfolio/portfolio.service.ts:104-119](). It provides methods for retrieving portfolio details, holdings, accounts, investments, and performance data.

### Key Dependencies

| Service | Purpose | Injected At |
|---------|---------|-------------|
| `ActivitiesService` | Retrieve activities/transactions | [line 108]() |
| `AccountService` | Account and balance data | [line 107]() |
| `DataProviderService` | Current market prices | [line 111]() |
| `ExchangeRateDataService` | Currency conversion | [line 112]() |
| `SymbolProfileService` | Asset profile metadata | [line 117]() |
| `PortfolioCalculatorFactory` | Create calculator instances | [line 110]() |
| `RulesService` | X-Ray portfolio analysis | [line 116]() |

**Sources**: [apps/api/src/app/portfolio/portfolio.service.ts:105-119]()

---

## Data Models

### Database Entities

The portfolio system relies on several core Prisma entities defined in the schema.

```mermaid
erDiagram
    "User" ||--o{ "Order" : owns
    "User" ||--o{ "Account" : owns
    
    "Order" ||--|| "SymbolProfile" : references
    "Order" }o--|| "Account" : "belongs to"
    "Order" }o--o{ "Tag" : "has many"
    
    "Account" ||--o{ "AccountBalance" : has
    "Account" }o--|| "Platform" : "links to"
    
    "Order" {
        string id PK
        string userId FK
        string accountId FK
        string symbolProfileId FK
        DateTime date
        float quantity
        float unitPrice
        float fee
        ActivityType type
        string currency
        boolean isDraft
    }
    
    "Account" {
        string id PK
        string userId FK
        string platformId FK
        string name
        float balance
        string currency
        boolean isExcluded
    }
```

**Sources**: [apps/api/src/app/portfolio/portfolio.service.ts:69-79](), [libs/common/src/lib/interfaces/index.ts:100-150]()

### Portfolio Aggregation Structures

The `PortfolioDetails` interface represents the complete aggregated portfolio state returned to clients.

| Field | Type | Description |
|-------|------|-------------|
| `accounts` | `Record<string, AccountWithValue>` | Accounts with values in base currency |
| `holdings` | `Record<string, PortfolioPosition>` | Positions keyed by symbol |
| `platforms` | `Record<string, PlatformWithValue>` | Platform aggregations |
| `summary` | `PortfolioSummary` | Overall portfolio metrics |

**PortfolioPosition Structure**:
- Financial metrics: `investment`, `valueInBaseCurrency`, `grossPerformance`, `netPerformance`
- Asset classification: `assetClass`, `assetSubClass`, `currency`
- Metadata: `name`, `symbol`, `dataSource`, `tags[]`

**Sources**: [libs/common/src/lib/interfaces/index.ts:125-145](), [apps/api/src/app/portfolio/portfolio.controller.ts:21-28]()

---

## Portfolio Details Endpoint

The primary endpoint for retrieving complete portfolio data is `GET /portfolio/details`.

### REST API Flow

```mermaid
sequenceDiagram
    participant Client as Frontend Client
    participant PC as PortfolioController
    participant PS as PortfolioService
    participant AS as ActivitiesService
    participant PCF as PortfolioCalculatorFactory
    participant CALC as PortfolioCalculator
    participant DPS as DataProviderService
    
    Client->>PC: GET /portfolio/details?range=max
    
    PC->>PS: getDetails({filters, dateRange, userId})
    
    PS->>AS: getActivities({filters, userId})
    AS-->>PS: activities[]
    
    PS->>PCF: createCalculator({activities})
    PCF-->>PS: calculator instance
    
    PS->>CALC: getSnapshot()
    CALC-->>PS: {positions, currentValueInBaseCurrency}
    
    PS->>DPS: getSymbolProfiles(identifiers)
    DPS-->>PS: symbolProfiles[]
    
    PS-->>PC: PortfolioDetails{accounts, holdings, platforms, summary}
    
    PC->>PC: Apply permission filters
    PC-->>Client: JSON response
```

**Sources**: [apps/api/src/app/portfolio/portfolio.controller.ts:74-122](), [apps/api/src/app/portfolio/portfolio.service.ts:465-754]()

---

## Activities and Transactions

Activities represent individual financial events (Buy, Sell, Dividend, Interest) that form the basis of the portfolio.

- **Management**: Handled by `ActivitiesService` for CRUD operations and data retrieval.
- **Import/Export**: Supports bulk operations via `GfImportActivitiesDialogComponent` and `ExportService`.
- **UI**: Displayed using the `GfActivitiesTableComponent`, which supports sorting, filtering, and pagination.

For details, see [Activities and Transactions](#4.2).

**Sources**: [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:137-171](), [libs/ui/src/lib/activities-table/activities-table.component.ts:105-136]()

---

## Performance Calculation

Ghostfolio uses a dedicated `PortfolioCalculator` to process historical activities and compute performance metrics like TWR (Time-Weighted Return) or MWR (Money-Weighted Return).

- **Snapshotting**: Generates a state of holdings for any given point in time.
- **Currency Effect**: Calculates the impact of exchange rate fluctuations on portfolio value.
- **Historical Tracking**: Provides time-series data for net worth and performance charts.

For details, see [Performance Calculation](#4.3).

**Sources**: [apps/api/src/app/portfolio/portfolio.service.ts:979-1078](), [apps/client/src/app/components/home-overview/home-overview.component.ts:114-150]()

---

## Portfolio Visualization

The frontend provides various ways to visualize portfolio data through the `Allocations` and `Activities` pages.

- **Proportion Charts**: `GfPortfolioProportionChartComponent` displays distributions by platform, currency, asset class, and sector.
- **Geographic View**: `GfWorldMapChartComponent` visualizes country-level exposure.
- **Performance Charts**: `GfLineChartComponent` shows net worth and performance trends.

For details, see [Portfolio Visualization](#4.4).

**Sources**: [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:146-189](), [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:64-116]()

---

## Export System

The `ExportService` allows users to export their entire portfolio data, including accounts, activities, custom asset profiles, and market data.

- **Data Aggregation**: Collects data from `ActivitiesService`, `AccountService`, and `MarketDataService`.
- **Format**: Produces a comprehensive JSON structure including metadata and user settings.
- **Custom Profiles**: Includes user-defined `SymbolProfile` entities and their associated historical market prices.

**Sources**: [apps/api/src/app/export/export.service.ts:25-256]()

---

# Page: Portfolio Service and Data Flow

# Portfolio Service and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btceur-in-base-currency-eur.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btceur-in-base-currency-eur.spec.ts)
- [apps/api/src/app/portfolio/current-rate.service.mock.ts](apps/api/src/app/portfolio/current-rate.service.mock.ts)
- [apps/api/src/app/portfolio/current-rate.service.spec.ts](apps/api/src/app/portfolio/current-rate.service.spec.ts)
- [apps/api/src/app/portfolio/current-rate.service.ts](apps/api/src/app/portfolio/current-rate.service.ts)
- [apps/api/src/app/portfolio/interfaces/get-value-object.interface.ts](apps/api/src/app/portfolio/interfaces/get-value-object.interface.ts)
- [apps/api/src/app/portfolio/portfolio.controller.ts](apps/api/src/app/portfolio/portfolio.controller.ts)
- [apps/api/src/app/portfolio/portfolio.service.ts](apps/api/src/app/portfolio/portfolio.service.ts)
- [apps/api/src/services/data-provider/data-provider.module.ts](apps/api/src/services/data-provider/data-provider.module.ts)
- [apps/api/src/services/exchange-rate-data/exchange-rate-data.service.mock.ts](apps/api/src/services/exchange-rate-data/exchange-rate-data.service.mock.ts)
- [apps/api/src/services/exchange-rate-data/exchange-rate-data.service.ts](apps/api/src/services/exchange-rate-data/exchange-rate-data.service.ts)
- [apps/api/src/services/market-data/market-data.service.ts](apps/api/src/services/market-data/market-data.service.ts)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts](apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.html](apps/client/src/app/pages/portfolio/allocations/allocations-page.html)
- [apps/client/src/app/pages/public/public-page.html](apps/client/src/app/pages/public/public-page.html)
- [libs/common/src/lib/interfaces/index.ts](libs/common/src/lib/interfaces/index.ts)
- [libs/common/src/lib/interfaces/portfolio-details.interface.ts](libs/common/src/lib/interfaces/portfolio-details.interface.ts)
- [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts](libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts)

</details>



## Purpose and Scope

This document describes the `PortfolioService` and its data flow patterns, explaining how portfolio data is retrieved, calculated, and aggregated across the Ghostfolio application. The `PortfolioService` is the central orchestrator for portfolio-related operations, coordinating multiple backend services to provide portfolio details, holdings, performance metrics, and analysis.

For information about individual activity/transaction management, see **4.2 Activities and Transactions**. For portfolio calculation logic, see **4.3 Performance Calculation**. For frontend visualization components, see **4.4 Portfolio Visualization**.

---

## Architecture Overview

The `PortfolioService` acts as an orchestration layer that coordinates data from multiple sources to provide comprehensive portfolio information. It delegates to specialized services for data retrieval and uses a factory pattern to instantiate calculators.

### PortfolioService Core Responsibilities

```mermaid
graph TB
    subgraph "API Layer"
        PC["PortfolioController<br/>apps/api/src/app/portfolio/portfolio.controller.ts"]
    end
    
    subgraph "Service Orchestration Layer"
        PS["PortfolioService<br/>getDetails()<br/>getHoldings()<br/>getHolding()<br/>getPerformance()<br/>getInvestments()"]
    end
    
    subgraph "Data Services"
        AS["AccountService<br/>accounts()"]
        ABS["AccountBalanceService<br/>getAccountBalanceItems()"]
        ACTS["ActivitiesService<br/>getActivities()"]
        DPS["DataProviderService<br/>getQuotes()<br/>getHistorical()"]
        ERS["ExchangeRateDataService<br/>getExchangeRatesByCurrency()"]
        SPS["SymbolProfileService<br/>getSymbolProfiles()"]
    end
    
    subgraph "Calculation Layer"
        PCF["PortfolioCalculatorFactory<br/>createCalculator()"]
        Calc["PortfolioCalculator<br/>getSnapshot()<br/>getPerformance()"]
    end
    
    subgraph "Database"
        DB[("PostgreSQL<br/>PrismaClient")]
    end
    
    PC --> PS
    PS --> ACTS
    PS --> AS
    PS --> ABS
    PS --> DPS
    PS --> ERS
    PS --> SPS
    PS --> PCF
    PCF --> Calc
    
    ACTS --> DB
    AS --> DB
    SPS --> DB
    
    style PS fill:#e1f5ff
    style PC fill:#fff4e1
```

**Diagram: PortfolioService Architecture**

Sources: [apps/api/src/app/portfolio/portfolio.service.ts:104-119](), [apps/api/src/app/portfolio/portfolio.controller.ts:64-72]()

---

## Service Dependencies

The `PortfolioService` is injected with multiple dependencies that provide specific functionality:

| Dependency | Purpose | Key Methods Used |
|------------|---------|------------------|
| `AccountBalanceService` | Account balance history | `getAccountBalanceItems()` |
| `AccountService` | Cash details and account info | `accounts()` |
| `ActivitiesService` | Activity/Order retrieval | `getActivities()`, `getLatestActivity()` |
| `BenchmarkService` | Benchmark comparisons | `calculateChangeInPercentage()` |
| `PortfolioCalculatorFactory` | Calculator instance creation | `createCalculator()` |
| `DataProviderService` | Market data quotes | `getQuotes()`, `getHistorical()` |
| `ExchangeRateDataService` | Currency conversions | `getExchangeRatesByCurrency()`, `toCurrency()` |
| `I18nService` | Translations for reports | `getTranslation()` |
| `RulesService` | X-Ray rule evaluation | `evaluate()` |
| `SymbolProfileService` | Asset profile data | `getSymbolProfiles()` |
| `UserService` | User data and settings | `user()` |

Sources: [apps/api/src/app/portfolio/portfolio.service.ts:105-119]()

---

## Core Data Flow: Portfolio Details

The `getDetails()` method is the primary entry point for the main portfolio dashboard, orchestrating data retrieval and aggregation.

### High-Level Flow

```mermaid
sequenceDiagram
    participant Client as "Frontend<br/>GfAllocationsPageComponent"
    participant Ctrl as "PortfolioController<br/>getDetails()"
    participant PS as "PortfolioService<br/>getDetails()"
    participant ACTS as "ActivitiesService"
    participant AS as "AccountService"
    participant DPS as "DataProviderService"
    participant PCF as "PortfolioCalculatorFactory"
    participant Calc as "PortfolioCalculator"
    
    Client->>Ctrl: GET /api/v1/portfolio/details
    Ctrl->>PS: getDetails({filters, userId})
    
    par Parallel Data Gathering
        PS->>ACTS: getActivities()
        ACTS-->>PS: {activities}
        
        PS->>AS: accounts()
        AS-->>PS: {accounts}
    end
    
    PS->>PCF: createCalculator({activities, filters})
    PCF-->>PS: calculator instance
    
    PS->>Calc: getSnapshot()
    Calc-->>PS: {positions, currentValueInBaseCurrency}
    
    PS->>DPS: getQuotes() for positions
    DPS-->>PS: Current market prices
    
    PS->>PS: Aggregate holdings by:<br/>- symbol<br/>- account<br/>- platform<br/>- markets
    
    PS-->>Ctrl: PortfolioDetails
    Ctrl-->>Client: JSON response
```

**Diagram: Portfolio Details Data Flow**

Sources: [apps/api/src/app/portfolio/portfolio.service.ts:170-182](), [apps/api/src/app/portfolio/portfolio.controller.ts:74-123](), [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:222-227]()

### Method Signature and Parameters

The `getDetails()` method accepts the following parameters:

```typescript
getDetails({
  dateRange = 'max',
  filters,
  impersonationId,
  userId,
  withExcludedAccounts = false,
  withMarkets = false,
  withSummary = false
})
```

Sources: [apps/api/src/app/portfolio/portfolio.service.ts:170-182]()

---

## Market Data Acquisition

The `CurrentRateService` is used to fetch both historical and real-time price data, interacting with the `DataProviderService` and `MarketDataService`.

```mermaid
graph TD
    subgraph "CurrentRateService"
        CRS_GV["getValues(params)"]
    end
    
    subgraph "Data Sources"
        DPS["DataProviderService<br/>getQuotes()"]
        MDS["MarketDataService<br/>getRange()"]
    end
    
    CRS_GV -->|Check if includes today| DPS
    CRS_GV -->|Fetch historical| MDS
    
    subgraph "Fallback Logic"
        LA["ActivitiesService<br/>getLatestActivity()"]
    end
    
    CRS_GV -.->|If quote missing| LA
```

**Diagram: Market Data Flow (Natural Language to Code Space)**

Sources: [apps/api/src/app/portfolio/current-rate.service.ts:35-110](), [apps/api/src/app/portfolio/current-rate.service.ts:131-143]()

### Step-by-Step Data Acquisition

1.  **Check Date Range**: If the requested range includes today, `CurrentRateService` calls `DataProviderService.getQuotes()` [apps/api/src/app/portfolio/current-rate.service.ts:50-54]().
2.  **Fetch Historical**: It then queries `MarketDataService.getRange()` for stored historical prices [apps/api/src/app/portfolio/current-rate.service.ts:95-100]().
3.  **Fallback**: If a real-time quote is missing, it attempts to fall back to the unit price of the latest activity via `ActivitiesService.getLatestActivity()` [apps/api/src/app/portfolio/current-rate.service.ts:131-143]().

---

## Currency and Exchange Rates

The `ExchangeRateDataService` manages currency conversions, which are critical for aggregating multi-currency portfolios into a single base currency.

### Exchange Rate Initialization
During startup or scheduled jobs, the service:
1.  Prepares currency pairs based on user holdings [apps/api/src/services/exchange-rate-data/exchange-rate-data.service.ts:138-161]().
2.  Fetches historical rates via `DataProviderService.getHistorical()` [apps/api/src/services/exchange-rate-data/exchange-rate-data.service.ts:164-169]().
3.  Calculates inverse rates and indirect rates (via base currency) for missing pairs [apps/api/src/services/exchange-rate-data/exchange-rate-data.service.ts:190-220]().

Sources: [apps/api/src/services/exchange-rate-data/exchange-rate-data.service.ts:32-221]()

---

## Permission-Based Data Redaction

The `PortfolioController` applies redaction logic to ensure users only see data they are authorized for, especially during impersonation or restricted views.

```typescript
if (
  hasReadRestrictedAccessPermission({
    impersonationId,
    user: this.request.user
  }) ||
  isRestrictedView(this.request.user)
) {
  // Convert absolute values to percentages
  for (const [, portfolioPosition] of Object.entries(holdings)) {
    portfolioPosition.investment = portfolioPosition.investment / totalInvestment;
    portfolioPosition.valueInPercentage = portfolioPosition.valueInBaseCurrency / totalValue;
  }
  
  // Nullify sensitive fields in summary
  portfolioSummary = nullifyValuesInObject(summary, [
    'cash',
    'currentNetWorth',
    'fees',
    // ...
  ]);
}
```

Sources: [apps/api/src/app/portfolio/portfolio.controller.ts:131-210]()

---

## Frontend Visualization Flow

On the client side, the `GfAllocationsPageComponent` consumes the `PortfolioDetails` object to render various allocation charts.

1.  **Fetch**: Calls `DataService.fetchPortfolioDetails()` [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:222-227]().
2.  **Initialize**: Sets up data for `GfPortfolioProportionChartComponent` [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:177]().
3.  **Render**: The HTML template uses the `portfolioDetails` to pass data to child components [apps/client/src/app/pages/portfolio/allocations/allocations-page.html:21-22]().

### Allocation Categories
- **By Platform**: Aggregated by account platform [apps/client/src/app/pages/portfolio/allocations/allocations-page.html:46-53]().
- **By Asset Class**: Grouped by `assetClassLabel` and `assetSubClassLabel` [apps/client/src/app/pages/portfolio/allocations/allocations-page.html:90-97]().
- **By Sector/Continent**: Extracted from the `EnhancedSymbolProfile` [apps/client/src/app/pages/portfolio/allocations/allocations-page.html:135-167]().

Sources: [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:170-182](), [apps/client/src/app/pages/portfolio/allocations/allocations-page.html:1-200]()

---

## Summary of Key Interfaces

| Interface | File | Description |
|-----------|------|-------------|
| `PortfolioDetails` | `libs/common/src/lib/interfaces/portfolio-details.interface.ts` | Main structure containing holdings, accounts, platforms, and summary. |
| `PortfolioPosition` | `libs/common/src/lib/interfaces/portfolio-position.interface.ts` | Data for a single symbol holding within the portfolio. |
| `PortfolioSummary` | `libs/common/src/lib/interfaces/portfolio-summary.interface.ts` | Aggregate metrics like net worth, performance, and cash. |

Sources: [libs/common/src/lib/interfaces/portfolio-details.interface.ts:7-43](), [libs/common/src/lib/interfaces/index.ts:32-36]()

---

# Page: Activities and Transactions

# Activities and Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/activities/activities.controller.ts](apps/api/src/app/activities/activities.controller.ts)
- [apps/api/src/app/activities/activities.service.ts](apps/api/src/app/activities/activities.service.ts)
- [apps/api/src/app/export/export.controller.ts](apps/api/src/app/export/export.controller.ts)
- [apps/api/src/app/export/export.module.ts](apps/api/src/app/export/export.module.ts)
- [apps/api/src/app/export/export.service.ts](apps/api/src/app/export/export.service.ts)
- [apps/client/src/app/components/admin-overview/admin-overview.scss](apps/client/src/app/components/admin-overview/admin-overview.scss)
- [apps/client/src/app/components/admin-users/admin-users.scss](apps/client/src/app/components/admin-users/admin-users.scss)
- [apps/client/src/app/pages/accounts/create-or-update-account-dialog/create-or-update-account-dialog.component.ts](apps/client/src/app/pages/accounts/create-or-update-account-dialog/create-or-update-account-dialog.component.ts)
- [apps/client/src/app/pages/accounts/create-or-update-account-dialog/create-or-update-account-dialog.html](apps/client/src/app/pages/accounts/create-or-update-account-dialog/create-or-update-account-dialog.html)
- [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts](apps/client/src/app/pages/portfolio/activities/activities-page.component.ts)
- [apps/client/src/app/pages/portfolio/activities/activities-page.html](apps/client/src/app/pages/portfolio/activities/activities-page.html)
- [apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.component.ts](apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.component.ts)
- [apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.html](apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.html)
- [apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.scss](apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.scss)
- [apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/interfaces/interfaces.ts](apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/interfaces/interfaces.ts)
- [apps/client/src/app/pages/portfolio/activities/import-activities-dialog/import-activities-dialog.component.ts](apps/client/src/app/pages/portfolio/activities/import-activities-dialog/import-activities-dialog.component.ts)
- [apps/client/src/app/pages/portfolio/activities/import-activities-dialog/import-activities-dialog.html](apps/client/src/app/pages/portfolio/activities/import-activities-dialog/import-activities-dialog.html)
- [apps/client/src/app/pages/portfolio/activities/import-activities-dialog/import-activities-dialog.scss](apps/client/src/app/pages/portfolio/activities/import-activities-dialog/import-activities-dialog.scss)
- [apps/client/src/app/pages/portfolio/activities/import-activities-dialog/interfaces/interfaces.ts](apps/client/src/app/pages/portfolio/activities/import-activities-dialog/interfaces/interfaces.ts)
- [apps/client/src/app/services/import-activities.service.ts](apps/client/src/app/services/import-activities.service.ts)
- [apps/client/src/styles/table.scss](apps/client/src/styles/table.scss)
- [libs/common/src/lib/dtos/create-asset-profile.dto.ts](libs/common/src/lib/dtos/create-asset-profile.dto.ts)
- [libs/common/src/lib/interfaces/responses/export-response.interface.ts](libs/common/src/lib/interfaces/responses/export-response.interface.ts)
- [libs/ui/src/lib/activities-filter/activities-filter.component.html](libs/ui/src/lib/activities-filter/activities-filter.component.html)
- [libs/ui/src/lib/activities-filter/activities-filter.component.scss](libs/ui/src/lib/activities-filter/activities-filter.component.scss)
- [libs/ui/src/lib/activities-filter/activities-filter.component.ts](libs/ui/src/lib/activities-filter/activities-filter.component.ts)
- [libs/ui/src/lib/activities-table/activities-table.component.html](libs/ui/src/lib/activities-table/activities-table.component.html)
- [libs/ui/src/lib/activities-table/activities-table.component.scss](libs/ui/src/lib/activities-table/activities-table.component.scss)
- [libs/ui/src/lib/activities-table/activities-table.component.ts](libs/ui/src/lib/activities-table/activities-table.component.ts)
- [libs/ui/src/lib/holdings-table/holdings-table.component.scss](libs/ui/src/lib/holdings-table/holdings-table.component.scss)
- [libs/ui/src/lib/services/data.service.ts](libs/ui/src/lib/services/data.service.ts)
- [prisma/migrations/20260321200654_added_index_for_type_to_order/migration.sql](prisma/migrations/20260321200654_added_index_for_type_to_order/migration.sql)
- [test/import/ok/500-activities.json](test/import/ok/500-activities.json)
- [test/import/ok/derived-currency.json](test/import/ok/derived-currency.json)
- [test/import/ok/penthouse-apartment.json](test/import/ok/penthouse-apartment.json)
- [test/import/ok/sample.json](test/import/ok/sample.json)
- [test/import/ok/vti-buy-long-history.json](test/import/ok/vti-buy-long-history.json)
- [test/import/ok/without-accounts.json](test/import/ok/without-accounts.json)

</details>



## Purpose and Scope

This document describes the activities and transactions system in Ghostfolio, which manages all user financial activities including buy/sell orders, dividends, fees, interest, and liabilities. Activities (represented by the `Order` entity in the database) form the foundation of portfolio tracking and performance calculation.

For information about how activities are used in portfolio performance calculations, see [Performance Calculation](#4.3). For details on portfolio data flow and orchestration, see [Portfolio Service and Data Flow](#4.1).

---

## Activity Data Model

Activities are stored in the `Order` table with relationships to `Account`, `SymbolProfile`, and `Tag` entities.

### Order Entity Structure

```mermaid
erDiagram
    "Order" {
        string id PK
        datetime date
        float quantity
        float unitPrice
        float fee
        string currency
        Type type
        boolean isDraft
        string comment
        string accountId FK
        string symbolProfileId FK
        string userId FK
        datetime createdAt
        datetime updatedAt
    }
    
    "Account" {
        string id PK
        string name
        string currency
        float balance
        boolean isExcluded
    }
    
    "SymbolProfile" {
        string id PK
        string symbol
        DataSource dataSource
        string name
        string currency
        AssetClass assetClass
        AssetSubClass assetSubClass
    }
    
    "Tag" {
        string id PK
        string name
        string userId FK
    }
    
    "User" {
        string id PK
    }
    
    "Order" ||--o| "Account" : "belongs to"
    "Order" ||--|| "SymbolProfile" : "references"
    "Order" }o--o{ "Tag" : "tagged with"
    "Order" ||--|| "User" : "owned by"
    "Account" ||--|| "User" : "owned by"
```

**Sources:** [prisma/schema.prisma:137-162]()

---

## Activity Types and States

### Activity Types

The system supports transaction types defined in the `Type` enum in the Prisma schema:

| Type | Description | UI Label / Translation |
|------|-------------|------------------------|
| `BUY` | Purchase of an asset | Stocks, ETFs, bonds, etc. |
| `SELL` | Sale of an asset | Stocks, ETFs, bonds, etc. |
| `DIVIDEND` | Corporate earnings distribution | Distribution of corporate earnings |
| `INTEREST` | Revenue for lending money | Revenue for lending out money |
| `FEE` | Transaction or account fee | One-time fee, annual account fees |
| `LIABILITY` | Debt or obligation | Mortgages, personal loans, etc. |
| `VALUABLE` | High-value items | Luxury items, real estate |

**Sources:** [prisma/schema.prisma:348-355](), [apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.html:20-75]()

### Activity States

Activities can be in two states:

- **Active** (`isDraft: false`): Included in portfolio calculations.
- **Draft** (`isDraft: true`): Visualized with a "Draft" badge in the UI. Users can export drafts as ICS files.

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.html:167-169](), [libs/ui/src/lib/activities-table/activities-table.component.html:69-80]()

---

## CRUD Operations

### Activity Management (Frontend)

The `GfActivitiesPageComponent` orchestrates activity operations by interacting with the `DataService` and managing dialog states.

```mermaid
graph TD
    subgraph "GfActivitiesPageComponent"
        APC["GfActivitiesPageComponent"]
        FA["fetchActivities()"]
        OCD["openCreateActivityDialog()"]
        OUD["openUpdateActivityDialog()"]
        DA["onDeleteActivities()"]
    end

    subgraph "Dialogs"
        CAD["GfCreateOrUpdateActivityDialogComponent"]
        IAD["GfImportActivitiesDialogComponent"]
    end

    subgraph "Data Layer"
        DS["DataService"]
    end

    APC --> FA
    FA --> DS
    APC --> OCD
    APC --> OUD
    APC --> DA
    DA --> DS
    OCD --> CAD
    OUD --> CAD
    APC --> IAD
```

**Key Interactions:**
- **Initialization**: Fetches activities on `ngOnInit` using `DataService.fetchActivities` with filters and pagination [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:137-171]().
- **Deep Linking**: Uses `ActivatedRoute` to open create or edit dialogs based on query parameters like `createDialog` or `activityId` [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:83-109]().
- **Cloning**: The `onCloneActivity` method opens the create dialog pre-populated with an existing activity's data [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:189-191]().

**Sources:** [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:56-245]()

### Creating and Updating Activities

The `GfCreateOrUpdateActivityDialogComponent` handles the form logic for individual transactions.

- **Form Groups**: Uses `FormBuilder` to create a `FormGroup` containing fields like `accountId`, `assetClass`, `quantity`, `unitPrice`, and `tags` [apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.component.ts:177-210]().
- **Symbol Autocomplete**: Integrates `GfSymbolAutocompleteComponent` for searching assets [apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.html:121-125]().
- **Account Balance**: Provides a checkbox `updateAccountBalance` to optionally adjust the cash balance of the linked account upon transaction creation [apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.html:107-109]().

**Sources:** [apps/client/src/app/pages/portfolio/activities/create-or-update-activity-dialog/create-or-update-activity-dialog.component.ts:80-210]()

---

## Import and Export

### Import System

Ghostfolio supports importing activities via CSV and JSON files.

```mermaid
sequenceDiagram
    participant UI as GfImportActivitiesDialogComponent
    participant IAS as ImportActivitiesService
    participant API as Backend API

    UI->>UI: onFilesDropped()
    UI->>IAS: importCsv(fileContent)
    IAS->>IAS: csvToJson(content)
    IAS->>IAS: parseCurrency/parseDate/parseQuantity()
    IAS->>API: postImport(activities, isDryRun)
    API-->>IAS: activitiesWithValidationErrors
    IAS-->>UI: activitiesDataSource
    UI->>IAS: importSelectedActivities(selectedRows)
    IAS->>API: postImport(selectedActivities)
```

**Key Components:**
- **ImportActivitiesService**: Contains logic for mapping CSV headers (e.g., `qty`, `shares` to `quantity`) and parsing different data formats [apps/client/src/app/services/import-activities.service.ts:22-79]().
- **Manual Data Sources**: If a `MANUAL` data source is detected during CSV import, the service creates a synthetic asset profile [apps/client/src/app/services/import-activities.service.ts:81-103]().
- **Dividend Import**: A specialized flow allows users to select a holding and fetch historical dividends to import as activities [apps/client/src/app/pages/portfolio/activities/import-activities-dialog/import-activities-dialog.component.ts:130-165]().

**Sources:** [apps/client/src/app/services/import-activities.service.ts:21-209](), [apps/client/src/app/pages/portfolio/activities/import-activities-dialog/import-activities-dialog.component.ts:84-203]()

### Export System

The `ExportService` on the backend aggregates user data into a standardized `ExportResponse`.

- **Scope**: Includes accounts, activities, custom asset profiles (including their historical market data), platforms, and tags [apps/api/src/app/export/export.service.ts:25-37]().
- **Market Data**: For custom asset profiles created by the user, it fetches all associated `marketDataItems` to ensure portability [apps/api/src/app/export/export.service.ts:133-148]().
- **Client Trigger**: The frontend uses `downloadAsFile` to save the JSON payload received from the API [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:253-264]().

**Sources:** [apps/api/src/app/export/export.service.ts:17-256](), [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:253-264]()

---

## Activities Table UI

The `GfActivitiesTableComponent` provides a centralized, feature-rich view of transactions.

### Component Configuration

| Feature | Implementation Detail |
| :--- | :--- |
| **Data Source** | `MatTableDataSource<Activity>` passed as a required input [libs/ui/src/lib/activities-table/activities-table.component.ts:147-149]() |
| **Selection** | `SelectionModel<Activity>` manages multi-row selection for bulk deletion or export [libs/ui/src/lib/activities-table/activities-table.component.ts:144]() |
| **Dynamic Columns** | Computed based on inputs like `showAccountColumn` and `showCheckbox` [libs/ui/src/lib/activities-table/activities-table.component.ts:154-192]() |
| **Status Icons** | Displays `alert-circle-outline` with tooltips if an activity has validation errors during import [libs/ui/src/lib/activities-table/activities-table.component.html:133-146]() |

### Column Definitions (Partial)

- **nameWithSymbol**: Displays the asset name, symbol, and a "Draft" badge if applicable [libs/ui/src/lib/activities-table/activities-table.component.html:159-183]().
- **valueInBaseCurrency**: Used primarily on mobile devices to show the transaction value converted to the user's primary currency [libs/ui/src/lib/activities-table/activities-table.component.html:283-296]().
- **actions**: Provides a menu for editing, cloning, or deleting individual rows [libs/ui/src/lib/activities-table/activities-table.component.html:335-400]().

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:78-222](), [libs/ui/src/lib/activities-table/activities-table.component.html:1-401]()

---

## Filtering System

The `GfActivitiesFilterComponent` allows users to filter the activities list by various criteria.

- **Grouped Filters**: Filters are categorized by type (e.g., Account, Asset Class, Tag) using `lodash.groupBy` [libs/ui/src/lib/activities-filter/activities-filter.component.ts:133-156]().
- **Chips UI**: Selected filters are displayed as removable chips using `MatChipsModule` [libs/ui/src/lib/activities-filter/activities-filter.component.ts:27]().
- **Autocomplete**: Provides a search input with autocomplete suggestions for available filter values [libs/ui/src/lib/activities-filter/activities-filter.component.ts:119-131]().

**Sources:** [libs/ui/src/lib/activities-filter/activities-filter.component.ts:38-183]()

---

# Page: Performance Calculation

# Performance Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/portfolio/calculator/mwr/portfolio-calculator.ts](apps/api/src/app/portfolio/calculator/mwr/portfolio-calculator.ts)
- [apps/api/src/app/portfolio/calculator/portfolio-calculator-test-utils.ts](apps/api/src/app/portfolio/calculator/portfolio-calculator-test-utils.ts)
- [apps/api/src/app/portfolio/calculator/portfolio-calculator.factory.ts](apps/api/src/app/portfolio/calculator/portfolio-calculator.factory.ts)
- [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts](apps/api/src/app/portfolio/calculator/portfolio-calculator.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-buy.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-buy.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell-in-two-activities.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell-in-two-activities.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btceur.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btceur.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd-buy-and-sell-partially.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd-buy-and-sell-partially.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd-short.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd-short.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-cash.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-cash.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-googl-buy.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-googl-buy.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-msft-buy-with-dividend.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-msft-buy-with-dividend.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell-partially.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell-partially.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-valuable.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-valuable.spec.ts)
- [apps/api/src/app/portfolio/calculator/twr/portfolio-calculator.ts](apps/api/src/app/portfolio/calculator/twr/portfolio-calculator.ts)
- [apps/api/src/app/portfolio/interfaces/portfolio-order.interface.ts](apps/api/src/app/portfolio/interfaces/portfolio-order.interface.ts)
- [apps/api/src/app/portfolio/interfaces/transaction-point-symbol.interface.ts](apps/api/src/app/portfolio/interfaces/transaction-point-symbol.interface.ts)
- [apps/api/src/middlewares/bull-board-auth.middleware.ts](apps/api/src/middlewares/bull-board-auth.middleware.ts)
- [apps/api/src/services/cron/cron.module.ts](apps/api/src/services/cron/cron.module.ts)
- [apps/api/src/services/cron/cron.service.ts](apps/api/src/services/cron/cron.service.ts)
- [apps/api/src/services/queues/data-gathering/data-gathering.module.ts](apps/api/src/services/queues/data-gathering/data-gathering.module.ts)
- [apps/api/src/services/queues/data-gathering/data-gathering.processor.ts](apps/api/src/services/queues/data-gathering/data-gathering.processor.ts)
- [apps/api/src/services/queues/data-gathering/data-gathering.service.ts](apps/api/src/services/queues/data-gathering/data-gathering.service.ts)
- [apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.module.ts](apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.module.ts)
- [apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.processor.ts](apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.processor.ts)
- [apps/client/proxy.conf.json](apps/client/proxy.conf.json)
- [libs/common/src/lib/models/portfolio-snapshot.ts](libs/common/src/lib/models/portfolio-snapshot.ts)
- [libs/common/src/lib/models/timeline-position.ts](libs/common/src/lib/models/timeline-position.ts)
- [test/import/not-ok/invalid-type.json](test/import/not-ok/invalid-type.json)
- [test/import/ok/btcusd-short.json](test/import/ok/btcusd-short.json)

</details>



This page documents the technical implementation of the `PortfolioCalculator`, historical data processing, and performance metrics computation within Ghostfolio. The system is designed to handle multi-currency portfolios, account for fees and dividends, and provide time-series data for visualization.

## Architecture Overview

The performance calculation engine is built around the `PortfolioCalculator` abstract class and its specialized implementations. It orchestrates data from activities (orders) and historical market prices to generate a comprehensive snapshot of a user's financial status.

```mermaid
flowchart TD
    subgraph "Data Input"
        A["ActivitiesService (Orders)"]
        B["AccountBalanceService (Cash)"]
        C["CurrentRateService (Market Data)"]
    end

    subgraph "Processing Layer"
        D["PortfolioSnapshotProcessor (Bull Job)"]
        E["PortfolioCalculatorFactory"]
        F["PortfolioCalculator Implementation"]
    end

    subgraph "Output"
        G["PortfolioSnapshot (Object)"]
        H["Redis Cache"]
    end

    A & B --> D
    D --> E
    E --> F
    F -- "computeSnapshot()" --> G
    G --> H
```

Sources:
- [apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.processor.ts:49-73]()
- [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts:62-172]()

## PortfolioCalculator Core Logic

The `PortfolioCalculator` is an abstract class located at `apps/api/src/app/portfolio/calculator/portfolio-calculator.ts`. It serves as the base for different calculation methodologies, primarily ROAI (Return on Average Investment) and TWR (Time-Weighted Return).

### Initialization and Data Flow
Upon instantiation, the calculator performs the following steps:
1.  **Date Range Determination**: It identifies the date of the first activity to set the `startDate` [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts:113-117]().
2.  **Activity Normalization**: Activities are mapped into `PortfolioOrder` interfaces, converting fees and prices into `Big.js` objects for precision [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts:119-152]().
3.  **Transaction Point Computation**: The `computeTransactionPoints()` method identifies every day where a change in holdings occurred (buy, sell, dividend, etc.) [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts:169]().

### The computeSnapshot Method
This is the primary entry point for generating performance data. It filters transaction points within the requested range and prepares data gathering items for historical price fetching [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts:179-206]().

Sources:
- [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts:62-172]()
- [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts:179-206]()

## Calculation Methodologies

Ghostfolio supports multiple calculation types, managed by the `PortfolioCalculatorFactory`.

### ROAI (Return on Average Investment)
The default calculation type. It focuses on the performance relative to the capital actually deployed over time.
- **Logic**: It tracks `totalInvestment` and `netWorth` daily.
- **Precision**: Uses `big.js` to avoid floating-point errors in financial math [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts:43]().

### TWR (Time-Weighted Return)
Implemented in `TwrPortfolioCalculator`, this method eliminates the distorting effects of cash inflows and outflows.
- **Implementation**: Inherits from `PortfolioCalculator` and overrides `getPerformanceCalculationType()` to return `PerformanceCalculationType.TWR` [apps/api/src/app/portfolio/calculator/twr/portfolio-calculator.ts:9-16]().

### Entity Association Map

| Code Entity | System Role | File Path |
| :--- | :--- | :--- |
| `PortfolioCalculator` | Base class for all performance logic | `apps/api/src/app/portfolio/calculator/portfolio-calculator.ts` |
| `PortfolioCalculatorFactory` | Instantiates the correct calculator based on user settings | `apps/api/src/app/portfolio/calculator/portfolio-calculator.factory.ts` |
| `PortfolioSnapshotProcessor` | Background job that triggers calculations | `apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.processor.ts` |
| `PortfolioSnapshot` | The resulting data structure containing metrics and history | `libs/common/src/lib/models/portfolio-snapshot.ts` |

Sources:
- [apps/api/src/app/portfolio/calculator/twr/portfolio-calculator.ts:9-29]()
- [apps/api/src/app/portfolio/calculator/portfolio-calculator.factory.ts:1-134]()

## Performance Metrics Computation

The calculator computes several key metrics for each position and for the overall portfolio:

### Key Position Metrics
For every asset in the portfolio, the calculator determines:
- **Net Performance**: Market Value - (Investment + Fees) [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell.spec.ts:159-162]().
- **Currency Effect**: The difference between performance in the asset's local currency and the user's base currency [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btceur.spec.ts:158-171]().
- **Time-Weighted Investment**: Used for ROAI to weight the capital by duration of holding [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell-partially.spec.ts:173-176]().

### Historical Data Points
The `historicalData` array in the `PortfolioSnapshot` provides a daily time-series of:
- `netWorth`: Total value of all assets + cash.
- `totalInvestment`: Cumulative capital put into the portfolio.
- `netPerformanceInPercentage`: The return percentage for that specific day relative to the start.

```mermaid
classDiagram
    class PortfolioSnapshot {
        +Big currentValueInBaseCurrency
        +Big totalInvestment
        +Big totalFeesWithCurrencyEffect
        +Position[] positions
        +HistoricalDataItem[] historicalData
    }
    class Position {
        +string symbol
        +Big quantity
        +Big averagePrice
        +Big netPerformance
        +Big timeWeightedInvestment
    }
    PortfolioSnapshot "1" -- "*" Position : contains
```

Sources:
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell.spec.ts:137-188]()
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy.spec.ts:131-183]()

## Background Processing (Bull Queue)

Calculations are resource-intensive and are therefore handled asynchronously via Bull MQ.

1.  **Trigger**: `PortfolioSnapshotProcessor` receives a job with `userId` and `filters` [apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.processor.ts:40-41]().
2.  **Execution**: The processor fetches all necessary activities and account balances [apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.processor.ts:49-62]().
3.  **Caching**: Once `computeSnapshot()` finishes, the result is serialized and stored in Redis with a TTL defined by `CACHE_QUOTES_TTL` [apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.processor.ts:83-100]().

Sources:
- [apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.processor.ts:21-112]()
- [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts:17-20]()

## Data Acquisition for Calculations

The calculator relies on the `DataGatheringService` to ensure historical market prices are available for the required date ranges.

- **gatherSymbolForDate**: Fetches a specific price for a symbol on a given date to fill gaps in the timeline [apps/api/src/services/queues/data-gathering/data-gathering.service.ts:116-152]().
- **Historical Data Backfill**: When a new activity is added, the system triggers a job to gather historical data for that symbol from the date of the first activity [apps/api/src/services/queues/data-gathering/data-gathering.service.ts:88-94]().

Sources:
- [apps/api/src/services/queues/data-gathering/data-gathering.service.ts:36-152]()
- [apps/api/src/app/portfolio/calculator/portfolio-calculator.ts:204-206]()

---

# Page: Portfolio Visualization

# Portfolio Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/endpoints/benchmarks/benchmarks.controller.ts](apps/api/src/app/endpoints/benchmarks/benchmarks.controller.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator.ts)
- [apps/api/src/app/portfolio/portfolio.controller.ts](apps/api/src/app/portfolio/portfolio.controller.ts)
- [apps/api/src/app/portfolio/portfolio.service.ts](apps/api/src/app/portfolio/portfolio.service.ts)
- [apps/api/src/helper/object.helper.spec.ts](apps/api/src/helper/object.helper.spec.ts)
- [apps/client/src/app/components/benchmark-comparator/benchmark-comparator.component.html](apps/client/src/app/components/benchmark-comparator/benchmark-comparator.component.html)
- [apps/client/src/app/components/benchmark-comparator/benchmark-comparator.component.ts](apps/client/src/app/components/benchmark-comparator/benchmark-comparator.component.ts)
- [apps/client/src/app/components/home-holdings/home-holdings.component.ts](apps/client/src/app/components/home-holdings/home-holdings.component.ts)
- [apps/client/src/app/components/home-holdings/home-holdings.html](apps/client/src/app/components/home-holdings/home-holdings.html)
- [apps/client/src/app/components/home-overview/home-overview.component.ts](apps/client/src/app/components/home-overview/home-overview.component.ts)
- [apps/client/src/app/components/home-overview/home-overview.html](apps/client/src/app/components/home-overview/home-overview.html)
- [apps/client/src/app/components/home-overview/home-overview.scss](apps/client/src/app/components/home-overview/home-overview.scss)
- [apps/client/src/app/components/home-summary/home-summary.component.ts](apps/client/src/app/components/home-summary/home-summary.component.ts)
- [apps/client/src/app/components/home-summary/home-summary.html](apps/client/src/app/components/home-summary/home-summary.html)
- [apps/client/src/app/components/investment-chart/investment-chart.component.scss](apps/client/src/app/components/investment-chart/investment-chart.component.scss)
- [apps/client/src/app/components/investment-chart/investment-chart.component.ts](apps/client/src/app/components/investment-chart/investment-chart.component.ts)
- [apps/client/src/app/components/portfolio-performance/portfolio-performance.component.html](apps/client/src/app/components/portfolio-performance/portfolio-performance.component.html)
- [apps/client/src/app/components/portfolio-performance/portfolio-performance.component.scss](apps/client/src/app/components/portfolio-performance/portfolio-performance.component.scss)
- [apps/client/src/app/components/portfolio-performance/portfolio-performance.component.ts](apps/client/src/app/components/portfolio-performance/portfolio-performance.component.ts)
- [apps/client/src/app/components/portfolio-summary/portfolio-summary.component.html](apps/client/src/app/components/portfolio-summary/portfolio-summary.component.html)
- [apps/client/src/app/components/portfolio-summary/portfolio-summary.component.ts](apps/client/src/app/components/portfolio-summary/portfolio-summary.component.ts)
- [apps/client/src/app/pages/accounts/accounts-page.scss](apps/client/src/app/pages/accounts/accounts-page.scss)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts](apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.html](apps/client/src/app/pages/portfolio/allocations/allocations-page.html)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.scss](apps/client/src/app/pages/portfolio/allocations/allocations-page.scss)
- [apps/client/src/app/pages/portfolio/analysis/analysis-page.component.ts](apps/client/src/app/pages/portfolio/analysis/analysis-page.component.ts)
- [apps/client/src/app/pages/portfolio/analysis/analysis-page.html](apps/client/src/app/pages/portfolio/analysis/analysis-page.html)
- [apps/client/src/app/pages/portfolio/analysis/analysis-page.scss](apps/client/src/app/pages/portfolio/analysis/analysis-page.scss)
- [apps/client/src/app/pages/public/public-page.html](apps/client/src/app/pages/public/public-page.html)
- [libs/common/src/lib/calculation-helper.ts](libs/common/src/lib/calculation-helper.ts)
- [libs/common/src/lib/chart-helper.ts](libs/common/src/lib/chart-helper.ts)
- [libs/common/src/lib/interfaces/holding-with-parents.interface.ts](libs/common/src/lib/interfaces/holding-with-parents.interface.ts)
- [libs/common/src/lib/interfaces/index.ts](libs/common/src/lib/interfaces/index.ts)
- [libs/common/src/lib/interfaces/portfolio-performance.interface.ts](libs/common/src/lib/interfaces/portfolio-performance.interface.ts)
- [libs/common/src/lib/interfaces/portfolio-summary.interface.ts](libs/common/src/lib/interfaces/portfolio-summary.interface.ts)
- [libs/ui/src/lib/holdings-table/holdings-table.component.html](libs/ui/src/lib/holdings-table/holdings-table.component.html)
- [libs/ui/src/lib/holdings-table/holdings-table.component.ts](libs/ui/src/lib/holdings-table/holdings-table.component.ts)
- [libs/ui/src/lib/line-chart/line-chart.component.ts](libs/ui/src/lib/line-chart/line-chart.component.ts)
- [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts](libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts)
- [libs/ui/src/lib/premium-indicator/premium-indicator.component.html](libs/ui/src/lib/premium-indicator/premium-indicator.component.html)
- [libs/ui/src/lib/premium-indicator/premium-indicator.component.ts](libs/ui/src/lib/premium-indicator/premium-indicator.component.ts)
- [libs/ui/src/lib/top-holdings/top-holdings.component.html](libs/ui/src/lib/top-holdings/top-holdings.component.html)
- [libs/ui/src/lib/top-holdings/top-holdings.component.scss](libs/ui/src/lib/top-holdings/top-holdings.component.scss)
- [libs/ui/src/lib/top-holdings/top-holdings.component.ts](libs/ui/src/lib/top-holdings/top-holdings.component.ts)
- [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts](libs/ui/src/lib/treemap-chart/treemap-chart.component.ts)

</details>



## Purpose and Scope

This document describes the frontend visualization system for portfolio data in Ghostfolio. It covers how portfolio holdings, allocations, and performance metrics are transformed into visual charts and maps displayed to users. The page focuses on the **allocations page** (`GfAllocationsPageComponent`), the **analysis page** (`GfAnalysisPageComponent`), and the reusable visualization components like the **portfolio proportion chart** (`GfPortfolioProportionChartComponent`) and **investment chart** (`GfInvestmentChartComponent`).

For information about how portfolio data is fetched and aggregated on the backend, see [Portfolio Service and Data Flow](). For performance calculation logic, see [Performance Calculation]().

---

## Allocations Page Architecture

The `GfAllocationsPageComponent` is the primary page for visualizing portfolio allocations across multiple dimensions. It fetches portfolio details from the backend and transforms the data into multiple chart visualizations.

### Component Structure

```mermaid
graph TB
    AllocationsPage["GfAllocationsPageComponent"]
    DataService["DataService"]
    UserService["UserService"]
    PortfolioDetails["PortfolioDetails Interface"]
    
    subgraph "UI Components"
        ProportionChart["GfPortfolioProportionChartComponent"]
        WorldMap["GfWorldMapChartComponent"]
        TopHoldings["GfTopHoldingsComponent"]
        Value["GfValueComponent"]
    end
    
    subgraph "Data Structures"
        Accounts["accounts: {id, name, value}"]
        Holdings["holdings: {symbol, assetClass, currency, value}"]
        Countries["countries: {code, name, value}"]
        Sectors["sectors: {name, value}"]
        Markets["markets: {id, valueInPercentage}"]
    end
    
    AllocationsPage --> DataService
    AllocationsPage --> UserService
    DataService --> PortfolioDetails
    
    AllocationsPage --> ProportionChart
    AllocationsPage --> WorldMap
    AllocationsPage --> TopHoldings
    AllocationsPage --> Value
    
    PortfolioDetails --> Accounts
    PortfolioDetails --> Holdings
    PortfolioDetails --> Countries
    PortfolioDetails --> Sectors
    PortfolioDetails --> Markets
    
    Accounts --> ProportionChart
    Holdings --> ProportionChart
    Countries --> ProportionChart
    Countries --> WorldMap
    Sectors --> ProportionChart
```

**Sources:** [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:61-136](), [apps/client/src/app/pages/portfolio/allocations/allocations-page.html:1-357]()

### Component Lifecycle

The allocations page follows this initialization sequence:

```mermaid
sequenceDiagram
    participant User
    participant Component as GfAllocationsPageComponent
    participant UserService
    participant DataService
    participant Backend as PortfolioController
    
    User->>Component: Navigate to /allocations
    Component->>UserService: Subscribe to stateChanged
    UserService-->>Component: User state with settings
    Component->>DataService: fetchPortfolioDetails(filters, withMarkets: true)
    DataService->>Backend: GET /portfolio/details
    Backend-->>DataService: PortfolioDetails
    DataService-->>Component: PortfolioDetails
    Component->>Component: initializeAllocationsData()
    Component->>Component: Transform holdings to charts data
    Component->>Component: Calculate continents/countries
    Component->>Component: Extract sectors
    Component->>Component: Build topHoldings
    Component-->>User: Render charts
```

**Sources:** [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:156-186](), [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:222-227](), [apps/api/src/app/portfolio/portfolio.controller.ts:79-122]()

---

## Analysis and Performance Visualization

The `GfAnalysisPageComponent` focuses on historical performance, benchmark comparison, and investment trends.

### Performance Data Flow

The component visualizes performance through several key metrics and charts:
- **Benchmark Comparator**: Compares portfolio performance against a selected benchmark (e.g., S&P 500) using `GfBenchmarkComparatorComponent`.
- **Investment Chart**: Visualizes total amount invested vs. portfolio value over time using `GfInvestmentChartComponent`.
- **Performance Summaries**: Displays "Absolute Asset Performance" and "Net Performance" using `GfValueComponent`.

**Sources:** [apps/client/src/app/pages/portfolio/analysis/analysis-page.component.ts:66-102](), [apps/client/src/app/pages/portfolio/analysis/analysis-page.html:143-205]()

### Investment Chart Implementation

The `GfInvestmentChartComponent` uses **Chart.js** to render a combined bar and line chart.

| Feature | Code Entity | Implementation |
|---------|-------------|----------------|
| **Primary Data** | `historicalDataItems` | Renders the "Total Amount" line [apps/client/src/app/components/investment-chart/investment-chart.component.ts:136-156]() |
| **Benchmark** | `benchmarkDataItems` | Renders the benchmark or cumulative investment line [apps/client/src/app/components/investment-chart/investment-chart.component.ts:119-135]() |
| **Future Projection** | `isInFuture()` | Renders future data points with dashed lines [apps/client/src/app/components/investment-chart/investment-chart.component.ts:149-154]() |
| **Savings Rate** | `annotationPlugin` | Draws a horizontal line representing the user's savings rate [apps/client/src/app/components/investment-chart/investment-chart.component.ts:192-215]() |

**Sources:** [apps/client/src/app/components/investment-chart/investment-chart.component.ts:110-158]()

---

## Portfolio Proportion Chart Component

The `GfPortfolioProportionChartComponent` is a reusable doughnut chart component built on Chart.js. It accepts generic data and renders proportional breakdowns with configurable keys.

### Chart Data Processing

The `initialize()` method transforms input data into Chart.js format:

```mermaid
graph TB
    InputData["Input: data {symbol: {name, value}}"]
    Keys["Input: keys[] e.g., ['currency']"]
    
    InputData --> GroupBy["Group by keys[0]"]
    Keys --> GroupBy
    
    GroupBy --> Aggregate["Aggregate values by group"]
    Aggregate --> Sort["Sort by value descending"]
    
    Sort --> MaxItems{maxItems?}
    MaxItems -->|Yes| Surplus["Move surplus to OTHER_KEY"]
    MaxItems -->|No| Keep["Keep all items"]
    
    Surplus --> ColorMap["Assign colors from palette"]
    Keep --> ColorMap
    
    ColorMap --> SubCategory{keys[1]?}
    SubCategory -->|Yes| TwoRing["Create two-ring doughnut"]
    SubCategory -->|No| OneRing["Create single-ring doughnut"]
    
    TwoRing --> ChartData["ChartConfiguration data"]
    OneRing --> ChartData
```

**Sources:** [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:117-230]()

### Multi-Level Grouping

When two keys are provided (e.g., `['assetClassLabel', 'assetSubClassLabel']`), the chart renders a two-ring doughnut with the inner ring showing subcategories. The inner ring colors are generated by lightening the outer ring color progressively.

**Sources:** [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:132-191](), [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:267-287]()

---

## Visualization Types and Feature Gating

Ghostfolio uses subscription-based gating for advanced visualizations.

### Visualization Matrix

| Visualization | Component | Data Source | Access Tier |
|---------------|-----------|-------------|-------------|
| **Platform Proportion** | `GfPortfolioProportionChartComponent` | `platforms` | Basic |
| **Currency Breakdown** | `GfPortfolioProportionChartComponent` | `holdings` | Premium |
| **Asset Class** | `GfPortfolioProportionChartComponent` | `holdings` | Premium |
| **Sector Allocation** | `GfPortfolioProportionChartComponent` | `sectors` | Premium |
| **World Map** | `GfWorldMapChartComponent` | `countries` | Premium |
| **AI Analysis Prompt** | `onCopyPromptToClipboard` | `ApiService.fetchPrompt` | Premium |

**Sources:** [apps/client/src/app/pages/portfolio/allocations/allocations-page.html:57-145](), [apps/client/src/app/pages/portfolio/analysis/analysis-page.html:47-70]()

### Restricted View Logic

When a user is in "Restricted View" or an impersonation session is active, the `PortfolioController` transforms absolute values into percentages before sending them to the frontend.

```typescript
// apps/api/src/app/portfolio/portfolio.controller.ts
if (isRestrictedView(this.request.user)) {
  for (const [, portfolioPosition] of Object.entries(holdings)) {
    portfolioPosition.investment = portfolioPosition.investment / totalInvestment;
    portfolioPosition.valueInPercentage = portfolioPosition.valueInBaseCurrency / totalValue;
  }
}
```

**Sources:** [apps/api/src/app/portfolio/portfolio.controller.ts:135-162]()

---

## Interactive Features

### Detail Dialogs
Charts often support click events to drill down into specific data:
- **Account Chart**: Clicking a segment calls `onAccountChartClicked()`, which navigates with `accountDetailDialog=true` [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:191-197]().
- **Holding Chart**: Clicking a symbol calls `onSymbolChartClicked()`, opening the holding detail dialog [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:199-205]().

### AI Integration
The Analysis page includes experimental features to copy portfolio data as prompts for AI tools (e.g., ChatGPT, Claude). This is handled by `onCopyPromptToClipboard()`, which fetches a pre-formatted prompt from the backend.

**Sources:** [apps/client/src/app/pages/portfolio/analysis/analysis-page.component.ts:182-205](), [apps/client/src/app/pages/portfolio/analysis/analysis-page.html:22-72]()

---

# Page: Data Acquisition System

# Data Acquisition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/redis-cache/redis-cache.module.ts](apps/api/src/app/redis-cache/redis-cache.module.ts)
- [apps/api/src/app/redis-cache/redis-cache.service.ts](apps/api/src/app/redis-cache/redis-cache.service.ts)
- [apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts](apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts)
- [apps/api/src/services/data-provider/coingecko/coingecko.service.ts](apps/api/src/services/data-provider/coingecko/coingecko.service.ts)
- [apps/api/src/services/data-provider/data-provider.service.ts](apps/api/src/services/data-provider/data-provider.service.ts)
- [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts](apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts)
- [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts](apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts)
- [apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts](apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts)
- [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts](apps/api/src/services/data-provider/interfaces/data-provider.interface.ts)
- [apps/api/src/services/data-provider/manual/manual.service.ts](apps/api/src/services/data-provider/manual/manual.service.ts)
- [apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts](apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts)
- [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts](apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts)

</details>



The Data Acquisition System in Ghostfolio is responsible for retrieving financial market data from various external providers and making it available throughout the application in a standardized format. This system handles historical pricing, current quotes, asset profiles, dividends, and search functionality through a unified interface, regardless of the underlying data source.

For detailed information on the orchestration and individual source implementations, see the following child pages:
*   [Data Provider Architecture](#5.1) — Explains `DataProviderService` orchestration, the common interface, caching strategy, and data source routing.
*   [Market Data Sources](#5.2) — Documents individual data provider implementations such as Yahoo Finance, Financial Modeling Prep, EOD, and CoinGecko.

## System Overview

The Data Acquisition System provides market data for portfolio calculations, asset lookups, and dashboard visualizations. It implements an abstraction layer over multiple data providers and handles caching, fallbacks, and standardization of data formats.

**System Architecture Diagram**

```mermaid
flowchart TD
    subgraph DataAcquisitionSystem["Data Acquisition System"]
        DPS["DataProviderService<br/>(data-provider.service.ts)"]
        DPS --> |"@Inject('DataProviderInterfaces')"| Implementations["Provider Implementations"]
        DPS --> |"RedisCacheService"| RedisCache["Redis Cache<br/>(quote caching)"]
        DPS --> |"MarketDataService"| MarketDataDB[("MarketData Table<br/>(PostgreSQL)")]
        
        subgraph Implementations["DataProviderInterface Implementations"]
            DPI["<<interface>><br/>DataProviderInterface"]
            YFS["YahooFinanceService"]
            EODS["EodHistoricalDataService"]
            CGS["CoinGeckoService"]
            FMPS["FinancialModelingPrepService"]
            MS["ManualService"]
            GS["GoogleSheetsService"]
            RAS["RapidApiService"]
            AVS["AlphaVantageService"]
        end
    end
    
    subgraph ExternalAPIs["External Data Sources"]
        YahooAPI["Yahoo Finance API<br/>(yahoo-finance2 lib)"]
        EODAPI["EOD Historical Data API<br/>(REST)"]
        CoinGeckoAPI["CoinGecko API<br/>(REST)"]
        FMPAPI["Financial Modeling Prep API<br/>(REST)"]
        ManualData["Manual/Scraped Data<br/>(cheerio/jsonpath)"]
        GoogleAPI["Google Sheets API<br/>(google-spreadsheet lib)"]
        RapidAPI["Rapid API<br/>(Fear & Greed Index)"]
        AlphaAPI["Alpha Vantage API<br/>(alphavantage lib)"]
    end
    
    YFS --> YahooAPI
    EODS --> EODAPI
    CGS --> CoinGeckoAPI
    FMPS --> FMPAPI
    MS --> ManualData
    GS --> GoogleAPI
    RAS --> RapidAPI
    AVS --> AlphaAPI
    
    subgraph Consumers["System Consumers"]
        PortfolioService["PortfolioService"]
        SymbolService["SymbolService"]
        DataGatheringService["DataGatheringService"]
        AdminService["AdminService"]
    end
    
    PortfolioService --> DPS
    SymbolService --> DPS
    DataGatheringService --> DPS
    AdminService --> DPS
```

Sources: [apps/api/src/services/data-provider/data-provider.service.ts:42-53](), [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts:11-52](), [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:43-51](), [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:36-45]()

## Architecture and Components

The system is built around the central `DataProviderService` and a common `DataProviderInterface` that all providers must implement. This design enables seamless switching between providers and adding new ones with minimal changes to the rest of the application.

**Core Interface and Service Class Diagram**

```mermaid
classDiagram
    class DataProviderService {
        -dataProviderInterfaces: DataProviderInterface[]
        -dataProviderMapping: Map~string,string~
        -redisCacheService: RedisCacheService
        -marketDataService: MarketDataService
        -prismaService: PrismaService
        -propertyService: PropertyService
        +onModuleInit() void
        +getQuotes(params) Promise
        +getHistorical(params) Promise
        +getDividends(params) Promise
        +getAssetProfiles(items) Promise
        +search(params) Promise~LookupResponse~
        +getDataProvider(providerName) DataProviderInterface
        +getDataSources() Promise~DataSource[]~
        +checkQuote(dataSource) Promise~boolean~
    }
    
    class DataProviderInterface {
        <<interface>>
        +canHandle(symbol: string) boolean
        +getAssetProfile(params) Promise~Partial~SymbolProfile~~
        +getHistorical(params) Promise~Object~
        +getQuotes(params) Promise~Object~
        +getDividends(params) Promise~Object~
        +search(params) Promise~LookupResponse~
        +getName() DataSource
        +getDataProviderInfo() DataProviderInfo
        +getMaxNumberOfSymbolsPerRequest?() number
        +getTestSymbol() string
    }
    
    class YahooFinanceService {
        -yahooFinance: YahooFinance
        +getAssetProfile(params) Promise
        +getHistorical(params) Promise
        +getQuotes(params) Promise
        +getName() DataSource.YAHOO
    }
    
    class EodHistoricalDataService {
        -apiKey: string
        +getAssetProfile(params) Promise
        +getHistorical(params) Promise
        +getQuotes(params) Promise
        +getName() DataSource.EOD_HISTORICAL_DATA
    }
    
    DataProviderService --> "*" DataProviderInterface : "@Inject('DataProviderInterfaces')"
    DataProviderInterface <|.. YahooFinanceService : implements
    DataProviderInterface <|.. EodHistoricalDataService : implements
```

Sources: [apps/api/src/services/data-provider/data-provider.service.ts:42-53](), [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts:11-52](), [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:43-51](), [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:36-45]()

## Data Provider Interface

The `DataProviderInterface` defines the standard contract for all financial data retrieval in Ghostfolio.

### Key Interface Methods

| Method | Purpose | Parameters | Return Type |
|--------|---------|------------|-------------|
| `getAssetProfile` | Retrieves detailed asset info (name, currency, class) | `GetAssetProfileParams` | `Promise<Partial<SymbolProfile>>` |
| `getHistorical` | Fetches historical price data for date range | `GetHistoricalParams` | `Promise<{[symbol: string]: {[date: string]: DataProviderHistoricalResponse}}>` |
| `getQuotes` | Retrieves current market prices for symbols | `GetQuotesParams` | `Promise<{[symbol: string]: DataProviderResponse}>` |
| `getDividends` | Gets dividend payment history | `GetDividendsParams` | `Promise<{[date: string]: DataProviderHistoricalResponse}>` |
| `search` | Searches for symbols matching query | `GetSearchParams` | `Promise<LookupResponse>` |
| `getName` | Returns the `DataSource` enum identifier | none | `DataSource` |

For more details on the interface and orchestration, see [Data Provider Architecture](#5.1).

Sources: [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts:11-52]()

## Market Data Sources

Ghostfolio supports a wide range of data providers, each specialized for different asset classes or regions.

| Provider | Type | Key Features |
|----------|------|--------------|
| **Yahoo Finance** | General | Default provider; handles stocks, ETFs, indices, and crypto. [yahoo-finance.service.ts:43]() |
| **Financial Modeling Prep** | Premium | Detailed asset profiles, sectors, and top holdings for ETFs. [financial-modeling-prep.service.ts:47]() |
| **EOD Historical Data** | Premium | Reliable historical data and dividends. [eod-historical-data.service.ts:36]() |
| **CoinGecko** | Crypto | Specialized for comprehensive cryptocurrency data. [coingecko.service.ts:30]() |
| **Manual** | Custom | Supports web scraping and static price overrides. [manual.service.ts:32]() |
| **Google Sheets** | Custom | Allows fetching prices directly from user-managed spreadsheets. [google-sheets.service.ts:26]() |
| **Rapid API** | Niche | Used specifically for the Fear & Greed Index. [rapid-api.service.ts:27]() |
| **Alpha Vantage** | General | Alternative source for stocks and crypto. [alpha-vantage.service.ts:27]() |

For implementation details of these sources, see [Market Data Sources](#5.2).

## Caching and Performance

To minimize external API calls and improve performance, the system employs a robust caching strategy using `RedisCacheService`.

*   **Quote Caching**: Real-time quotes are cached in Redis with a configurable TTL (defaulting to `CACHE_TTL`). [apps/api/src/app/redis-cache/redis-cache.service.ts:73-75]()
*   **Historical Data**: Historical data is persisted in the `MarketData` database table, serving as a permanent cache for past prices.
*   **Batching**: The `DataProviderService` chunks requests based on the provider's `getMaxNumberOfSymbolsPerRequest` limit to optimize network traffic. [apps/api/src/services/data-provider/data-provider.service.ts:174-176]() (interface method)

Sources: [apps/api/src/app/redis-cache/redis-cache.service.ts:12-32](), [apps/api/src/services/data-provider/data-provider.service.ts:42-53]()

---

# Page: Data Provider Architecture

# Data Provider Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/exchange-rate/exchange-rate.controller.ts](apps/api/src/app/exchange-rate/exchange-rate.controller.ts)
- [apps/api/src/app/exchange-rate/exchange-rate.service.ts](apps/api/src/app/exchange-rate/exchange-rate.service.ts)
- [apps/api/src/app/logo/logo.controller.ts](apps/api/src/app/logo/logo.controller.ts)
- [apps/api/src/app/logo/logo.module.ts](apps/api/src/app/logo/logo.module.ts)
- [apps/api/src/app/logo/logo.service.ts](apps/api/src/app/logo/logo.service.ts)
- [apps/api/src/app/redis-cache/redis-cache.module.ts](apps/api/src/app/redis-cache/redis-cache.module.ts)
- [apps/api/src/app/redis-cache/redis-cache.service.ts](apps/api/src/app/redis-cache/redis-cache.service.ts)
- [apps/api/src/app/symbol/symbol.controller.ts](apps/api/src/app/symbol/symbol.controller.ts)
- [apps/api/src/app/symbol/symbol.service.ts](apps/api/src/app/symbol/symbol.service.ts)
- [apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts](apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts)
- [apps/api/src/services/data-provider/coingecko/coingecko.service.ts](apps/api/src/services/data-provider/coingecko/coingecko.service.ts)
- [apps/api/src/services/data-provider/data-enhancer/openfigi/openfigi.service.ts](apps/api/src/services/data-provider/data-enhancer/openfigi/openfigi.service.ts)
- [apps/api/src/services/data-provider/data-enhancer/trackinsight/trackinsight.service.ts](apps/api/src/services/data-provider/data-enhancer/trackinsight/trackinsight.service.ts)
- [apps/api/src/services/data-provider/data-enhancer/yahoo-finance/yahoo-finance.service.spec.ts](apps/api/src/services/data-provider/data-enhancer/yahoo-finance/yahoo-finance.service.spec.ts)
- [apps/api/src/services/data-provider/data-enhancer/yahoo-finance/yahoo-finance.service.ts](apps/api/src/services/data-provider/data-enhancer/yahoo-finance/yahoo-finance.service.ts)
- [apps/api/src/services/data-provider/data-provider.service.ts](apps/api/src/services/data-provider/data-provider.service.ts)
- [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts](apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts)
- [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts](apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts)
- [apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts](apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts)
- [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts](apps/api/src/services/data-provider/interfaces/data-provider.interface.ts)
- [apps/api/src/services/data-provider/manual/manual.service.ts](apps/api/src/services/data-provider/manual/manual.service.ts)
- [apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts](apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts)
- [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts](apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts)

</details>



This document explains the data provider architecture in Ghostfolio, focusing on how `DataProviderService` orchestrates multiple data sources, implements caching strategies, and routes requests to appropriate providers. The architecture abstracts external financial data APIs behind a common interface while supporting multiple providers with different capabilities and subscription constraints.

## Architecture Overview

The data acquisition system is built on a provider-agnostic core that manages selection, caching, and batching logic.

1.  **DataProviderService**: The central orchestrator that manages provider selection, caching coordination, and request parallelization [apps/api/src/services/data-provider/data-provider.service.ts:42-53]().
2.  **DataProviderInterface**: A standard contract implemented by all external data connectors [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts:43-86]().
3.  **Concrete Providers**: Individual services for specific APIs (e.g., `YahooFinanceService`, `CoinGeckoService`, `EodHistoricalDataService`).
4.  **Data Enhancers**: Specialized services that enrich basic asset profiles with additional metadata like sectors and holdings [apps/api/src/services/data-provider/data-enhancer/yahoo-finance/yahoo-finance.service.ts:25-32]().

**Code Entity Space Mapping**

The following diagram bridges system concepts to specific classes and files in the codebase.

```mermaid
graph TB
    subgraph "Orchestration & Logic"
        DPS["DataProviderService<br/>(data-provider.service.ts)"]
        MDS["MarketDataService<br/>(market-data.service.ts)"]
        RCS["RedisCacheService<br/>(redis-cache.service.ts)"]
    end
    
    subgraph "Provider Implementations"
        YFS["YahooFinanceService<br/>(yahoo-finance.service.ts)"]
        EOD["EodHistoricalDataService<br/>(eod-historical-data.service.ts)"]
        FMP["FinancialModelingPrepService<br/>(financial-modeling-prep.service.ts)"]
        CGS["CoinGeckoService<br/>(coingecko.service.ts)"]
        MS["ManualService<br/>(manual.service.ts)"]
    end
    
    subgraph "Enhancement Layer"
        YFE["YahooFinanceDataEnhancerService"]
        TIE["TrackinsightDataEnhancerService"]
    end

    DPS --> RCS
    DPS --> MDS
    DPS -- "calls" --> YFS
    DPS -- "calls" --> EOD
    
    YFS -- "uses" --> YFE
    EOD -- "uses" --> TIE
```

Sources: [apps/api/src/services/data-provider/data-provider.service.ts:42-53](), [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:43-51](), [apps/api/src/services/data-provider/data-enhancer/yahoo-finance/yahoo-finance.service.ts:25-32]()

## DataProviderInterface

All providers must implement the `DataProviderInterface` to ensure consistency in how the orchestrator interacts with external APIs.

| Method | Description | Implementation Example |
| :--- | :--- | :--- |
| `getQuotes` | Fetches current market prices for a list of symbols. | [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:182-236]() |
| `getHistorical` | Retrieves historical price data for a date range. | [apps/api/src/services/data-provider/coingecko/coingecko.service.ts:106-158]() |
| `getAssetProfile` | Gets metadata like asset class, currency, and name. | [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts:74-221]() |
| `getDividends` | Fetches historical dividend payments. | [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:88-139]() |
| `search` | Performs symbol lookup based on a string query. | [apps/api/src/services/data-provider/manual/manual.service.ts:227-251]() |
| `getMaxNumberOfSymbolsPerRequest` | Defines batch size limits for the API. | [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:174-176]() |

Sources: [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts:43-86]()

## DataProviderService Orchestration

The `DataProviderService` acts as a facade, handling complex logic such as cache lookups, batching, and subscription gating before delegating to specific providers.

### Request Flow for Quotes

When `getQuotes` is called, the service follows this execution path:

1.  **Cache Lookup**: Checks Redis for existing quotes using `getQuoteKey` [apps/api/src/services/data-provider/data-provider.service.ts:424-439]().
2.  **Grouping**: Remaining symbols are grouped by their assigned `DataSource` [apps/api/src/services/data-provider/data-provider.service.ts:454-456]().
3.  **Subscription Check**: If feature flags are enabled, it verifies if the user has permissions for premium data sources [apps/api/src/services/data-provider/data-provider.service.ts:470-484]().
4.  **Batching**: Symbols are chunked based on the provider's `getMaxNumberOfSymbolsPerRequest` [apps/api/src/services/data-provider/data-provider.service.ts:485-494]().
5.  **Execution**: Parallel requests are dispatched to providers [apps/api/src/services/data-provider/data-provider.service.ts:506-512]().
6.  **Persistence**: New data is cached in Redis and upserted into the PostgreSQL `MarketData` table [apps/api/src/services/data-provider/data-provider.service.ts:523-591]().

**Orchestration Sequence**

```mermaid
sequenceDiagram
    participant App as "SymbolService"
    participant DPS as "DataProviderService"
    participant RCS as "RedisCacheService"
    participant Provider as "YahooFinanceService"
    participant DB as "Prisma/PostgreSQL"

    App->>DPS: getQuotes({items})
    DPS->>RCS: get(quoteKey)
    alt Cache Miss
        DPS->>Provider: getQuotes({symbols})
        Provider-->>DPS: DataProviderResponse
        DPS->>RCS: set(quoteKey, data, TTL)
        DPS->>DB: marketData.upsert()
    else Cache Hit
        RCS-->>DPS: data
    end
    DPS-->>App: quotes
```

Sources: [apps/api/src/services/data-provider/data-provider.service.ts:389-610](), [apps/api/src/app/symbol/symbol.service.ts:30-33]()

## Data Source Routing

The system supports dynamic routing and mapping of data sources. This allows administrators to redirect requests from one provider to another (e.g., redirecting all Yahoo requests to EOD Historical Data).

-   **Mapping**: Loaded from the database via `PropertyService` during module initialization [apps/api/src/services/data-provider/data-provider.service.ts:55-60]().
-   **Resolution**: The `getDataProvider` method resolves the final interface to use, checking for any active mappings first [apps/api/src/services/data-provider/data-provider.service.ts:138-161]().

Sources: [apps/api/src/services/data-provider/data-provider.service.ts:138-161]()

## Caching Strategy

Ghostfolio utilizes a multi-layered caching strategy to minimize API costs and latency.

### Redis Cache (L1)
Used for short-term storage of real-time quotes.
-   **Key Generation**: `quote-{dataSource}:{symbol}` [apps/api/src/app/redis-cache/redis-cache.service.ts:73-75]().
-   **TTL**: Managed via the `CACHE_QUOTES_TTL` configuration [apps/api/src/services/data-provider/data-provider.service.ts:529]().

### Database Persistence (L2)
Intraday and historical data are persisted to the `MarketData` table.
-   **Persistence Logic**: Only quotes with an `open` market state are persisted as `INTRADAY` records [apps/api/src/services/data-provider/data-provider.service.ts:571-591]().
-   **Historical Retrieval**: Historical queries primarily target the database using `getHistorical` [apps/api/src/services/data-provider/data-provider.service.ts:210-274](). If data is missing, `getHistoricalRaw` triggers an external API fetch [apps/api/src/services/data-provider/data-provider.service.ts:276-281]().

Sources: [apps/api/src/services/data-provider/data-provider.service.ts:523-530](), [apps/api/src/app/redis-cache/redis-cache.service.ts:73-75]()

## Provider Implementation Details

### Yahoo Finance
Uses the `yahoo-finance2` library. It includes a fallback mechanism: if the standard `quote` method fails, it attempts to retrieve data via `quoteSummary` [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:198-209]().

### Manual / Scraper Service
The `ManualService` allows users to define custom scrapers.
-   **Instant Mode**: If a scraper is set to `instant`, the price is scraped in real-time during the `getQuotes` call [apps/api/src/services/data-provider/manual/manual.service.ts:163-192]().
-   **Selector Logic**: Uses `cheerio` to parse HTML from a target URL based on a user-provided CSS selector [apps/api/src/services/data-provider/manual/manual.service.ts:28-32]().

### CoinGecko
Tailored for cryptocurrencies. It maps symbols to a base currency (defaulting to USD) and handles specific CoinGecko IDs [apps/api/src/services/data-provider/coingecko/coingecko.service.ts:171-200]().

### Rapid API
Used primarily for synthetic data like the "Fear and Greed Index" [apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts:105-121]().

Sources: [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:198-209](), [apps/api/src/services/data-provider/manual/manual.service.ts:163-192](), [apps/api/src/services/data-provider/coingecko/coingecko.service.ts:171-200]()

---

# Page: Market Data Sources

# Market Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/endpoints/data-providers/ghostfolio/get-dividends.dto.ts](apps/api/src/app/endpoints/data-providers/ghostfolio/get-dividends.dto.ts)
- [apps/api/src/app/endpoints/data-providers/ghostfolio/ghostfolio.controller.ts](apps/api/src/app/endpoints/data-providers/ghostfolio/ghostfolio.controller.ts)
- [apps/api/src/app/endpoints/data-providers/ghostfolio/ghostfolio.service.ts](apps/api/src/app/endpoints/data-providers/ghostfolio/ghostfolio.service.ts)
- [apps/api/src/app/endpoints/market-data/market-data.controller.ts](apps/api/src/app/endpoints/market-data/market-data.controller.ts)
- [apps/api/src/app/endpoints/market-data/market-data.module.ts](apps/api/src/app/endpoints/market-data/market-data.module.ts)
- [apps/api/src/assets/cryptocurrencies/cryptocurrencies.json](apps/api/src/assets/cryptocurrencies/cryptocurrencies.json)
- [apps/api/src/assets/cryptocurrencies/custom.json](apps/api/src/assets/cryptocurrencies/custom.json)
- [apps/api/src/services/cryptocurrency/cryptocurrency.module.ts](apps/api/src/services/cryptocurrency/cryptocurrency.module.ts)
- [apps/api/src/services/cryptocurrency/cryptocurrency.service.ts](apps/api/src/services/cryptocurrency/cryptocurrency.service.ts)
- [apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts](apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts)
- [apps/api/src/services/data-provider/coingecko/coingecko.service.ts](apps/api/src/services/data-provider/coingecko/coingecko.service.ts)
- [apps/api/src/services/data-provider/data-provider.service.ts](apps/api/src/services/data-provider/data-provider.service.ts)
- [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts](apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts)
- [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts](apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts)
- [apps/api/src/services/data-provider/ghostfolio/ghostfolio.service.ts](apps/api/src/services/data-provider/ghostfolio/ghostfolio.service.ts)
- [apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts](apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts)
- [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts](apps/api/src/services/data-provider/interfaces/data-provider.interface.ts)
- [apps/api/src/services/data-provider/manual/manual.service.ts](apps/api/src/services/data-provider/manual/manual.service.ts)
- [apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts](apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts)
- [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts](apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts)
- [apps/client/src/app/pages/api/api-page.component.ts](apps/client/src/app/pages/api/api-page.component.ts)
- [apps/client/src/app/pages/api/api-page.html](apps/client/src/app/pages/api/api-page.html)
- [libs/common/src/lib/interfaces/responses/dividends-response.interface.ts](libs/common/src/lib/interfaces/responses/dividends-response.interface.ts)
- [prisma/migrations/20250915163323_added_asset_profile_resolution/migration.sql](prisma/migrations/20250915163323_added_asset_profile_resolution/migration.sql)

</details>



This document describes the individual market data provider implementations in Ghostfolio. These providers fetch real-time quotes, historical prices, asset profiles, and search functionality from external APIs. For information about how these providers are orchestrated and selected, see [Data Provider Architecture (5.1)]().

Each data provider implements the `DataProviderInterface` contract and integrates with a specific external market data API. The system supports multiple providers to ensure data availability, cost optimization, and asset class coverage (stocks, ETFs, cryptocurrencies, etc.).

**Sources:** [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts:1-86]()

---

## Data Provider Interface

All market data sources implement the `DataProviderInterface`, which defines the core operations required for market data acquisition:

```typescript
export interface DataProviderInterface {
  canHandle(symbol: string): boolean;
  getAssetProfile({ symbol }: GetAssetProfileParams): Promise<Partial<SymbolProfile>>;
  getDataProviderInfo(): DataProviderInfo;
  getDividends(params: GetDividendsParams): Promise<{ [date: string]: DataProviderHistoricalResponse }>;
  getHistorical(params: GetHistoricalParams): Promise<{ [symbol: string]: { [date: string]: DataProviderHistoricalResponse } }>;
  getMaxNumberOfSymbolsPerRequest?(): number;
  getName(): DataSource;
  getQuotes(params: GetQuotesParams): Promise<{ [symbol: string]: DataProviderResponse }>;
  getTestSymbol(): string;
  search(params: GetSearchParams): Promise<LookupResponse>;
}
```

**Sources:** [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts:11-52]()

---

## Provider Comparison

The following table summarizes the available data providers and their characteristics:

| Provider | DataSource Enum | Premium | Test Symbol | Max Symbols/Request | Primary Use Case |
|----------|----------------|---------|-------------|---------------------|------------------|
| **Yahoo Finance** | `YAHOO` | No | `AAPL` | 50 | General stocks, ETFs, indices, cryptocurrencies |
| **Financial Modeling Prep** | `FINANCIAL_MODELING_PREP` | Yes | `AAPL` | 20 | ETF holdings, sector data, detailed profiles |
| **EOD Historical Data** | `EOD_HISTORICAL_DATA` | Yes | `AAPL.US` | 20 | International markets, exchange-specific symbols |
| **CoinGecko** | `COINGECKO` | No | `bitcoin` | 50 | Cryptocurrency data |
| **Manual** | `MANUAL` | No | `undefined` | N/A | Custom assets with user-defined or scraped prices |
| **Alpha Vantage** | `ALPHA_VANTAGE` | No | `undefined` | N/A | Legacy cryptocurrency support |
| **Rapid API** | `RAPID_API` | No | `undefined` | N/A | Fear & Greed Index |
| **Google Sheets** | `GOOGLE_SHEETS` | No | `INDEXSP:.INX` | N/A | Custom data from spreadsheets |

**Sources:** 
- [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:63-69]()
- [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts:499-501]()
- [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:79-86]()
- [apps/api/src/services/data-provider/coingecko/coingecko.service.ts:93-100]()

---

## Data Provider Class Diagram

This diagram maps the natural language names of providers to their corresponding NestJS service implementations and external endpoints.

```mermaid
classDiagram
    class DataProviderInterface {
        <<interface>>
        +canHandle(symbol: string) boolean
        +getAssetProfile(params) SymbolProfile
        +getDataProviderInfo() DataProviderInfo
        +getDividends(params) HistoricalResponse
        +getHistorical(params) HistoricalResponse
        +getMaxNumberOfSymbolsPerRequest() number
        +getName() DataSource
        +getQuotes(params) DataProviderResponse
        +getTestSymbol() string
        +search(params) LookupResponse
    }
    
    class YahooFinanceService {
        -yahooFinance: YahooFinance
        -cryptocurrencyService: CryptocurrencyService
        -yahooFinanceDataEnhancerService
        +getName() YAHOO
        +getQuotes() QuoteResponseArray
    }
    
    class FinancialModelingPrepService {
        -apiKey: string
        -URL: financialmodelingprep.com
        +getName() FINANCIAL_MODELING_PREP
        -parseAssetClass(profile) AssetClass
    }
    
    class EodHistoricalDataService {
        -apiKey: string
        -URL: eodhistoricaldata.com/api
        +getName() EOD_HISTORICAL_DATA
        -convertToEodSymbol(symbol) string
    }
    
    class CoinGeckoService {
        -apiUrl: string
        -headers: HeadersInit
        +getName() COINGECKO
        +getHistorical() market_chart
    }
    
    class ManualService {
        -prismaService: PrismaService
        -symbolProfileService: SymbolProfileService
        +getName() MANUAL
        -scrape(scraperConfig) number
    }
    
    class AlphaVantageService {
        -alphaVantage: Alphavantage
        +getName() ALPHA_VANTAGE
    }
    
    class RapidApiService {
        +getName() RAPID_API
        -getFearAndGreedIndex() FGI
    }
    
    class GoogleSheetsService {
        +getName() GOOGLE_SHEETS
        -getSheet(sheetId, symbol) Sheet
    }
    
    DataProviderInterface <|.. YahooFinanceService
    DataProviderInterface <|.. FinancialModelingPrepService
    DataProviderInterface <|.. EodHistoricalDataService
    DataProviderInterface <|.. CoinGeckoService
    DataProviderInterface <|.. ManualService
    DataProviderInterface <|.. AlphaVantageService
    DataProviderInterface <|.. RapidApiService
    DataProviderInterface <|.. GoogleSheetsService
```

**Sources:** 
- [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:42-51]()
- [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts:46-62]()
- [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:35-45]()
- [apps/api/src/services/data-provider/coingecko/coingecko.service.ts:29-36]()

---

## Yahoo Finance Service

`YahooFinanceService` is the primary free data provider. It uses the `yahoo-finance2` library to fetch data from Yahoo Finance.

### Implementation Details

- **Symbol Transformation:** Uses `YahooFinanceDataEnhancerService` to convert Ghostfolio symbols to Yahoo-compatible tickers (e.g., adding suffixes for specific exchanges or handling cryptocurrency formats) [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:191-193]().
- **Quote Logic:** Attempts to use the `quote()` method first. If it fails, it falls back to `quoteSummary()` to retrieve price data [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:198-208]().
- **Historical Data:** Fetches historical prices and dividends via the `chart()` method [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:83-94](), [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:132-142]().
- **Market State:** Detects if the market is open based on the `marketState` property or if the asset is a cryptocurrency (which is always 'open') [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:221-225]().

**Sources:** [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:42-236]()

---

## Financial Modeling Prep Service

`FinancialModelingPrepService` is a premium provider used for detailed asset profiles, especially for ETFs and mutual funds.

### ETF Data Flow

This diagram describes the sequence of API calls made by `FinancialModelingPrepService` to construct a complete `SymbolProfile` for an ETF.

```mermaid
sequenceDiagram
    participant FMPS as "FinancialModelingPrepService"
    participant API as "FMP API (v3)"
    
    FMPS->>API: GET /profile?symbol={symbol}
    API-->>FMPS: Asset Profile (Name, Currency)
    
    alt is ETF or Mutual Fund
        FMPS->>API: GET /etf/country-weightings?symbol={symbol}
        API-->>FMPS: Country Allocations
        
        FMPS->>API: GET /etf/holdings?symbol={symbol}
        API-->>FMPS: List of Holdings
        
        FMPS->>API: GET /etf/sector-weightings?symbol={symbol}
        API-->>FMPS: Sector Allocations
    end
    
    FMPS->>FMPS: parseAssetClass()
    FMPS-->>FMPS: return SymbolProfile
```

### Key Features
- **Holdings & Sectors:** Aggregates top 10 holdings and sector weights for ETFs [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts:181-190](), [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts:211-218]().
- **Batch Quotes:** Efficiently fetches multiple quotes using the batch endpoint [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts:418-426]().
- **ISIN Search:** Supports searching for assets by ISIN [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts:515-520]().

**Sources:** [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts:74-218]()

---

## EOD Historical Data Service

`EodHistoricalDataService` provides broad international coverage and historical data.

- **Symbol Format:** Uses exchange-specific suffixes (e.g., `AAPL.US`). It handles British Pence (`GBp`) by converting to `GBX` for compatibility with the EOD API [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:353-361]().
- **Real-time Data:** Fetches quotes via the `/real-time/` endpoint. It correctly handles both single-object and array responses from the API [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:226-241]().
- **Asset Mapping:** Maps EOD asset types (e.g., 'common stock', 'etf') to Ghostfolio internal `AssetClass` and `AssetSubClass` enums [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:473-510]().

**Sources:** [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:205-280]()

---

## CoinGecko Service

`CoinGeckoService` is dedicated to cryptocurrency data.

- **API Tiers:** Supports both the free (demo) API and the paid Pro API via environment variables `API_KEY_COINGECKO_DEMO` and `API_KEY_COINGECKO_PRO` [apps/api/src/services/data-provider/coingecko/coingecko.service.ts:39-51]().
- **Historical Range:** Uses the `/market_chart/range` endpoint with Unix timestamps to fetch historical price data [apps/api/src/services/data-provider/coingecko/coingecko.service.ts:115-127]().
- **Default Currency:** Typically converts all prices to the system's `DEFAULT_CURRENCY` (usually USD) [apps/api/src/services/data-provider/coingecko/coingecko.service.ts:181-190]().

**Sources:** [apps/api/src/services/data-provider/coingecko/coingecko.service.ts:30-216]()

---

## Manual & Scraper Service

`ManualService` allows users to provide data for assets that are not available through standard providers.

- **Scraping Engine:** Uses `cheerio` for HTML parsing and `jsonpath` for JSON data extraction from arbitrary URLs [apps/api/src/services/data-provider/manual/manual.service.ts:28-29](), [apps/api/src/services/data-provider/manual/manual.service.ts:285-300]().
- **Instant Mode:** If `mode: 'instant'` is set in the `scraperConfiguration`, the service scrapes the live price during the quote request [apps/api/src/services/data-provider/manual/manual.service.ts:163-171]().
- **Fallback Logic:** If scraping fails or is not configured, it falls back to the latest price stored in the `MarketData` table [apps/api/src/services/data-provider/manual/manual.service.ts:200-205]().

**Sources:** [apps/api/src/services/data-provider/manual/manual.service.ts:134-215]()

---

## Other Data Sources

### Alpha Vantage
Used primarily as a secondary source for cryptocurrency historical data. It requires an API key and uses the `alphavantage` npm package [apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts:27-40]().

### Rapid API
Used specifically to fetch the **Fear & Greed Index** (FGI) for both crypto and stocks. It targets the `fear-and-greed-index.p.rapidapi.com` host [apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts:145-152]().

### Google Sheets
Allows users to maintain their own price lists in a Google Spreadsheet. It uses `google-spreadsheet` and requires a service account for authentication [apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts:201-208]().

**Sources:** 
- [apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts:75-83]()
- [apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts:63-78]()
- [apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts:64-88]()

---

# Page: User Management

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/auth/auth.controller.ts](apps/api/src/app/auth/auth.controller.ts)
- [apps/api/src/app/auth/auth.service.ts](apps/api/src/app/auth/auth.service.ts)
- [apps/api/src/app/auth/web-auth.service.ts](apps/api/src/app/auth/web-auth.service.ts)
- [apps/api/src/app/import/import-data.dto.ts](apps/api/src/app/import/import-data.dto.ts)
- [apps/api/src/app/import/import.controller.ts](apps/api/src/app/import/import.controller.ts)
- [apps/api/src/app/import/import.module.ts](apps/api/src/app/import/import.module.ts)
- [apps/api/src/app/import/import.service.ts](apps/api/src/app/import/import.service.ts)
- [apps/api/src/app/user/user.controller.ts](apps/api/src/app/user/user.controller.ts)
- [apps/api/src/app/user/user.service.ts](apps/api/src/app/user/user.service.ts)
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.component.ts](apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.component.ts)
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.html](apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.html)
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.scss](apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.scss)
- [apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.component.ts](apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.component.ts)
- [apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.html](apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.html)
- [apps/client/src/app/components/user-account-access/user-account-access.component.ts](apps/client/src/app/components/user-account-access/user-account-access.component.ts)
- [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts](apps/client/src/app/components/user-account-settings/user-account-settings.component.ts)
- [apps/client/src/app/components/user-account-settings/user-account-settings.html](apps/client/src/app/components/user-account-settings/user-account-settings.html)
- [apps/client/src/app/pages/i18n/i18n-page.html](apps/client/src/app/pages/i18n/i18n-page.html)
- [apps/client/src/app/pages/register/register-page.component.ts](apps/client/src/app/pages/register/register-page.component.ts)
- [apps/client/src/app/pages/register/register-page.html](apps/client/src/app/pages/register/register-page.html)
- [apps/client/src/app/services/web-authn.service.ts](apps/client/src/app/services/web-authn.service.ts)
- [prisma/schema.prisma](prisma/schema.prisma)

</details>



## Purpose and Scope

The User Management system in Ghostfolio handles user authentication, authorization, profile management, settings, preferences, and permissions. It defines how users interact with the application, controls access to features based on roles and subscription status, and manages user data and preferences throughout the application lifecycle. This document covers the core user model, authentication methods, permission system, user settings, and how the UI adapts based on user state.

For details specifically about authentication and authorization mechanisms, see [Authentication and Authorization](#6.1).

For information about the user service and settings management, see [User Service and Settings](#6.2).

## User Model and Data Structure

### Core User Entity Model

The User model is central to Ghostfolio's user management system, connecting to various other entities defined in the Prisma schema:

```mermaid
classDiagram
    User "1" --> "1" Settings : has
    User "1" --> "n" Account : owns
    User "1" --> "n" Access : grants/receives
    User "1" --> "1" Analytics : tracks
    User "1" --> "n" Order : performs
    User "1" --> "n" AuthDevice : registers
    
    class User {
        id: String
        accessToken: String
        role: Role
        createdAt: DateTime
        updatedAt: DateTime
    }
    
    class Settings {
        userId: String
        settings: Json
    }
    
    class Account {
        id: String
        userId: String
        name: String
        currency: String
    }
    
    class Access {
        id: String
        userId: String
        granteeUserId: String
        permissions: AccessPermission[]
    }
    
    class Analytics {
        userId: String
        activityCount: Int
        lastRequestAt: DateTime
    }
```

Sources:
- [prisma/schema.prisma:12-27]()
- [prisma/schema.prisma:29-51]()
- [prisma/schema.prisma:68-79]()
- [prisma/schema.prisma:179-184]()
- [apps/api/src/app/user/user.service.ts:35-46]()

### User Settings Structure

Ghostfolio provides extensive user settings that control display preferences, financial parameters, and localization. These are managed via `UserController` and stored in the `Settings` model.

Sources:
- [apps/api/src/app/user/user.controller.ts:153-193]()
- [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts:157-179]()

## User Service Implementation

The `UserService` is the core backend service for user management, handling everything from CRUD operations to security token generation.

```mermaid
flowchart TD
    US[UserService] --> PS[PrismaService]
    US --> CS[ConfigurationService]
    US --> SS[SubscriptionService]
    
    subgraph "Key Methods"
        US_Get[getUser]
        US_Create[createUser]
        US_Token[generateAccessToken]
        US_Setting[updateUserSetting]
    end
    
    US_Get --> |"fetch"| PS
    US_Token --> |"salt"| CS
    US_Setting --> |"emit"| PortfolioChangedEvent
```

Sources:
- [apps/api/src/app/user/user.service.ts:55-66]()
- [apps/api/src/app/user/user.service.ts:85-97]()
- [apps/api/src/app/user/user.service.ts:99-107]()

The `UserService` provides several key functionalities:
1.  **Authentication**: Generates and validates hashed access tokens using `createAccessToken` [apps/api/src/app/user/user.service.ts:72-83]().
2.  **Profile Retrieval**: `getUser` aggregates account counts, activity history, and subscription status [apps/api/src/app/user/user.service.ts:99-164]().
3.  **Settings Management**: `updateUserSetting` merges incoming changes into the user's JSON settings object [apps/api/src/app/user/user.controller.ts:176-180]().

## Permissions System

The permissions system controls access to features based on user role (e.g., `ADMIN`, `USER`, `DEMO`) and subscription status.

-   **Role-Based Access**: Defined in `permissions.ts` and enforced via `HasPermissionGuard` [apps/api/src/app/user/user.controller.ts:1-2]().
-   **Feature Gating**: Certain actions, like high-volume imports, are restricted based on `SubscriptionType` [apps/api/src/app/import/import.controller.ts:60-70]().
-   **Portfolio Sharing**: The `Access` model allows users to grant specific permissions (like `READ_RESTRICTED`) to other users [prisma/schema.prisma:12-27]().

Sources:
- [apps/api/src/app/user/user.service.ts:41-44]()
- [apps/api/src/app/import/import.controller.ts:41-42]()

## Client-Side User Management

On the frontend, user state is managed by the client-side `UserService`. Components like `GfUserAccountSettingsComponent` allow users to modify their profiles.

-   **Settings UI**: Users can change `baseCurrency`, `language`, and `locale` [apps/client/src/app/components/user-account-settings/user-account-settings.html:12-164]().
-   **Security**: Users can generate new security tokens or delete their accounts, which requires validating the current token [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts:181-207]().
-   **Access Management**: The `GfUserAccountAccessComponent` handles the UI for granting portfolio access to other users [apps/client/src/app/components/user-account-access/user-account-access.component.ts:55-123]().

Sources:
- [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts:69-112]()
- [apps/client/src/app/components/user-account-access/user-account-access.component.ts:1-35]()

## Authentication Flow

Ghostfolio supports multiple authentication methods including Security Tokens (Access Tokens), Google OAuth, and OpenID Connect.

```mermaid
sequenceDiagram
    participant U as User
    participant C as Angular Client
    participant A as NestJS API (UserController)
    participant S as UserService
    
    U->>C: Enter Security Token
    C->>A: POST /user/access-token (validate)
    A->>S: validateAccessToken(token, userId)
    S->>S: createAccessToken(token, salt)
    A-->>C: JWT Auth Token
    C->>C: TokenStorageService.saveToken()
```

Sources:
- [apps/api/src/app/user/user.controller.ts:130-151]()
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.html:6-26]()
- [apps/client/src/app/pages/register/register-page.component.ts:80-104]()

For details on the implementation of these flows, see [Authentication and Authorization](#6.1).

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/app.module.ts](apps/api/src/app/app.module.ts)
- [apps/api/src/app/auth/auth.controller.ts](apps/api/src/app/auth/auth.controller.ts)
- [apps/api/src/app/auth/auth.service.ts](apps/api/src/app/auth/auth.service.ts)
- [apps/api/src/app/auth/web-auth.service.ts](apps/api/src/app/auth/web-auth.service.ts)
- [apps/api/src/app/info/info.service.ts](apps/api/src/app/info/info.service.ts)
- [apps/api/src/main.ts](apps/api/src/main.ts)
- [apps/api/src/services/configuration/configuration.service.ts](apps/api/src/services/configuration/configuration.service.ts)
- [apps/api/src/services/interfaces/environment.interface.ts](apps/api/src/services/interfaces/environment.interface.ts)
- [apps/client/src/app/app.component.html](apps/client/src/app/app.component.html)
- [apps/client/src/app/app.component.ts](apps/client/src/app/app.component.ts)
- [apps/client/src/app/components/header/header.component.html](apps/client/src/app/components/header/header.component.html)
- [apps/client/src/app/components/header/header.component.ts](apps/client/src/app/components/header/header.component.ts)
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.component.ts](apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.component.ts)
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.html](apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.html)
- [apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.scss](apps/client/src/app/components/login-with-access-token-dialog/login-with-access-token-dialog.scss)
- [apps/client/src/app/core/auth.guard.ts](apps/client/src/app/core/auth.guard.ts)
- [apps/client/src/app/core/http-response.interceptor.ts](apps/client/src/app/core/http-response.interceptor.ts)
- [apps/client/src/app/pages/auth/auth-page.component.ts](apps/client/src/app/pages/auth/auth-page.component.ts)
- [apps/client/src/app/pages/faq/overview/faq-overview-page.component.ts](apps/client/src/app/pages/faq/overview/faq-overview-page.component.ts)
- [apps/client/src/app/pages/faq/saas/saas-page.component.ts](apps/client/src/app/pages/faq/saas/saas-page.component.ts)
- [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.component.ts](apps/client/src/app/pages/faq/self-hosting/self-hosting-page.component.ts)
- [apps/client/src/app/pages/register/register-page.component.ts](apps/client/src/app/pages/register/register-page.component.ts)
- [apps/client/src/app/pages/register/register-page.html](apps/client/src/app/pages/register/register-page.html)
- [apps/client/src/app/services/settings-storage.service.ts](apps/client/src/app/services/settings-storage.service.ts)
- [apps/client/src/app/services/token-storage.service.ts](apps/client/src/app/services/token-storage.service.ts)
- [apps/client/src/app/services/web-authn.service.ts](apps/client/src/app/services/web-authn.service.ts)
- [libs/common/src/lib/config.ts](libs/common/src/lib/config.ts)
- [libs/common/src/lib/permissions.ts](libs/common/src/lib/permissions.ts)
- [libs/common/src/lib/routes/routes.ts](libs/common/src/lib/routes/routes.ts)

</details>



## Purpose and Scope

This document describes the authentication and authorization mechanisms in Ghostfolio. Authentication verifies user identity through multiple methods (JWT tokens, Google OAuth, OIDC), while authorization controls access to features and resources through a role-based permission system. 

For information about user account management and settings, see [User Service and Settings](#6.2). For subscription-based feature access, see [Subscription and Payment System](#3).

---

## Authentication Methods

Ghostfolio supports three authentication methods, each controlled by feature flags:

| Authentication Method | Feature Flag | Environment Variables | Description |
|----------------------|--------------|----------------------|-------------|
| JWT Token (default) | `ENABLE_FEATURE_AUTH_TOKEN` | `JWT_SECRET_KEY`, `ACCESS_TOKEN_SALT` | Token-based authentication using JSON Web Tokens |
| Google OAuth | `ENABLE_FEATURE_AUTH_GOOGLE` | `GOOGLE_CLIENT_ID`, `GOOGLE_SECRET` | OAuth 2.0 authentication via Google |
| OpenID Connect (OIDC) | `ENABLE_FEATURE_AUTH_OIDC` | `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET`, `OIDC_ISSUER`, etc. | Standards-based authentication using OIDC providers |

**Sources:** [apps/api/src/services/interfaces/environment.interface.ts:1-62](), [apps/api/src/services/configuration/configuration.service.ts:22-111]()

### Feature Flag Configuration

Feature flags are loaded at startup and determine which authentication methods are available to users. The `ConfigurationService` validates and loads these flags from environment variables:

```typescript
// Feature flags from configuration
ENABLE_FEATURE_AUTH_GOOGLE: bool({ default: false })
ENABLE_FEATURE_AUTH_OIDC: bool({ default: false })
ENABLE_FEATURE_AUTH_TOKEN: bool({ default: true })
```

When enabled, these flags expose corresponding global permissions that inform the frontend which authentication methods to display:

- `permissions.enableAuthGoogle` - Google OAuth login button
- `permissions.enableAuthOidc` - OIDC login button  
- `permissions.enableAuthToken` - Access token authentication

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:43-45](), [libs/common/src/lib/permissions.ts:31-33]()

### JWT Token Authentication

JWT token authentication is the default method. The system uses:

- **JWT_SECRET_KEY**: Secret key for signing tokens
- **ACCESS_TOKEN_SALT**: Salt for access token generation
- **Authorization Header**: Tokens are transmitted via the `Authorization` HTTP header

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant AuthGuard["AuthGuard<br/>(auth.guard.ts)"]
    participant UserService["UserService"]
    participant API["Backend API"]
    
    User->>Frontend: "Navigate to protected route"
    Frontend->>AuthGuard: "canActivate()"
    AuthGuard->>UserService: "get()"
    UserService->>API: "GET /api/user<br/>Header: Authorization: Bearer {token}"
    
    alt "Valid Token"
        API-->>UserService: "User data"
        UserService-->>AuthGuard: "User object"
        AuthGuard->>AuthGuard: "Check route permissions"
        AuthGuard-->>Frontend: "Allow navigation"
    else "Invalid/Missing Token"
        API-->>UserService: "401 Unauthorized"
        UserService-->>AuthGuard: "Error"
        AuthGuard->>Frontend: "Navigate to /start"
    end
```

**Sources:** [apps/client/src/app/core/auth.guard.ts:24-108](), [libs/common/src/lib/config.ts:222]()

---

## Authorization Model

Authorization in Ghostfolio uses a role-based permission system with three user roles and granular permissions.

### User Roles

The system defines three distinct roles with different permission sets:

| Role | Description | Key Capabilities |
|------|-------------|------------------|
| `ADMIN` | Full system access | Create/update/delete all resources, access admin controls, manage users, impersonate users |
| `USER` | Standard authenticated user | Manage own portfolio, accounts, orders, create own tags, limited to own data |
| `DEMO` | Limited demonstration access | Read-only access, can create user account, restricted features |

**Sources:** [libs/common/src/lib/permissions.ts:66-151]()

### Permission System

The `permissions` object defines granular permission strings for all system actions. The `getPermissions()` function maps roles to permission arrays:

```typescript
// Example permissions by role
ADMIN: [
  'accessAdminControl',
  'createAccount', 'createOrder', 'createPlatform', 'createTag',
  'deleteAccount', 'deleteOrder', 'deletePlatform', 'deleteUser',
  'updateAccount', 'updateOrder', 'updateMarketData',
  'impersonateAllUsers', // Admin-only
  ...
]

USER: [
  'createAccount', 'createOrder', 'createOwnTag',
  'deleteAccount', 'deleteOrder', 'deleteAuthDevice',
  'updateAccount', 'updateOrder', 'updateUserSettings',
  // No deleteUser, deletePlatform, impersonateAllUsers
  ...
]

DEMO: [
  'createUserAccount',
  'readAiPrompt',
  'readWatchlist',
  // Very limited permissions
]
```

**Permission Categories:**

- **Access Control**: `accessAdminControl`, `accessAssistant`, `accessHoldingsChart`
- **Create Operations**: `createAccount`, `createOrder`, `createMarketData`, `createPlatform`, `createTag`
- **Read Operations**: `readMarketData`, `readPlatforms`, `readTags`, `readWatchlist`
- **Update Operations**: `updateAccount`, `updateOrder`, `updateMarketData`, `updateUserSettings`
- **Delete Operations**: `deleteAccount`, `deleteOrder`, `deleteUser`, `deletePlatform`
- **Feature Flags**: `enableAuthGoogle`, `enableSubscription`, `enableStatistics`
- **Special Permissions**: `impersonateAllUsers`, `reportDataGlitch`, `toggleReadOnlyMode`

**Sources:** [libs/common/src/lib/permissions.ts:5-64](), [libs/common/src/lib/permissions.ts:66-151]()

### Global Permissions

Global permissions are system-wide feature flags exposed to the frontend through the `/api/info` endpoint. These are computed in `InfoService.get()` based on feature flag configuration:

```typescript
// Example: InfoService builds globalPermissions array
const globalPermissions: string[] = [];

if (this.configurationService.get('ENABLE_FEATURE_AUTH_GOOGLE')) {
  globalPermissions.push(permissions.enableAuthGoogle);
}

if (this.configurationService.get('ENABLE_FEATURE_SUBSCRIPTION')) {
  globalPermissions.push(permissions.enableSubscription);
}

// Frontend receives this in InfoItem response
return {
  globalPermissions,
  // ... other info
};
```

**Sources:** [apps/api/src/app/info/info.service.ts:48-137]()

### Permission Filtering by Platform

Permissions are filtered based on the platform (iOS, Android Trusted Web Activity) to hide unavailable features:

```typescript
function filterGlobalPermissions(
  aGlobalPermissions: string[],
  aUtmSource: 'ios' | 'trusted-web-activity'
) {
  if (aUtmSource === 'ios') {
    // Remove Google Auth, OIDC, and Subscription on iOS
    return globalPermissions.filter((permission) => {
      return (
        permission !== permissions.enableAuthGoogle &&
        permission !== permissions.enableAuthOidc &&
        permission !== permissions.enableSubscription
      );
    });
  } else if (aUtmSource === 'trusted-web-activity') {
    // Remove Subscription on TWA
    return globalPermissions.filter((permission) => {
      return permission !== permissions.enableSubscription;
    });
  }
  
  return globalPermissions;
}
```

**Sources:** [libs/common/src/lib/permissions.ts:153-174]()

---

## Route Protection with AuthGuard

### AuthGuard Implementation

The `AuthGuard` service protects routes by verifying authentication status before allowing navigation. It implements Angular's route guard interface and executes before each route activation.

```mermaid
graph TD
    Route["Route Activation Request"]
    AG["AuthGuard.canActivate()"]
    CheckUTM["Check utm_source parameter"]
    GetUser["UserService.get()"]
    
    Authenticated{"User<br/>Authenticated?"}
    PublicRoute{"Is Public<br/>Route?"}
    CheckLang{"Language<br/>Mismatch?"}
    CheckViewMode{"Check View<br/>Mode Routing"}
    
    RedirectStart["Navigate to<br/>/start"]
    RedirectDemo["Navigate to<br/>/demo (iOS)"]
    RedirectRegister["Navigate to<br/>/register (TWA)"]
    RedirectHome["Navigate to<br/>home or zen"]
    UpdateLang["Update Language<br/>& Reload"]
    AllowRoute["Allow Route<br/>Navigation"]
    
    Route --> AG
    AG --> CheckUTM
    CheckUTM --> GetUser
    
    GetUser --> Authenticated
    
    Authenticated -- No --> PublicRoute
    PublicRoute -- Yes --> AllowRoute
    PublicRoute -- No --> CheckUTM
    CheckUTM -- "utm_source=ios" --> RedirectDemo
    CheckUTM -- "utm_source=trusted-web-activity" --> RedirectRegister
    CheckUTM -- Other --> RedirectStart
    
    Authenticated -- Yes --> CheckLang
    CheckLang -- Yes --> UpdateLang
    CheckLang -- No --> CheckViewMode
    
    CheckViewMode -- "/start" --> RedirectHome
    CheckViewMode -- "View Mode<br/>Conflict" --> RedirectHome
    CheckViewMode -- OK --> AllowRoute
```

**Sources:** [apps/client/src/app/core/auth.guard.ts:1-109]()

### Authentication Flow Details

The `AuthGuard` implements complex logic to handle various scenarios:

**1. UTM Source Handling**

The guard captures `utm_source` query parameters to track platform origin and adjust behavior:

```typescript
canActivate(route: ActivatedRouteSnapshot, state: RouterStateSnapshot) {
  const utmSource = route.queryParams?.utm_source;
  
  if (utmSource) {
    this.settingsStorageService.setSetting('utm_source', utmSource);
  }
  
  // Different handling for iOS and TWA
  if (utmSource === 'ios') {
    this.router.navigate(publicRoutes.demo.routerLink);
  } else if (utmSource === 'trusted-web-activity') {
    this.router.navigate(publicRoutes.register.routerLink);
  }
}
```

**2. Public Route Detection**

Public routes are allowed without authentication by checking if the requested URL matches any defined public route:

```typescript
if (
  Object.values(publicRoutes)
    .map(({ path }) => `/${path}`)
    .some((publicPageRoute) => {
      const [, url] = decodeURIComponent(state.url).split('/');
      return `/${url}` === publicPageRoute;
    })
) {
  resolve(true); // Allow navigation
  return EMPTY;
}
```

**3. Language Preference Synchronization**

When a user's saved language preference differs from the current page language, the guard updates the preference and reloads:

```typescript
const userLanguage = user?.settings?.language;

if (userLanguage && document.documentElement.lang !== userLanguage) {
  this.dataService
    .putUserSetting({ language: document.documentElement.lang })
    .subscribe(() => {
      this.userService.reset(); // Changed from remove() to reset()
      setTimeout(() => {
        window.location.reload();
      }, 300);
    });
}
```

**4. View Mode Routing**

The system supports two view modes (`DEFAULT` and `ZEN`), and the guard ensures users are routed to the correct home page:

```typescript
if (
  state.url.startsWith(`/${internalRoutes.home.path}`) &&
  user.settings.viewMode === 'ZEN'
) {
  this.router.navigate(internalRoutes.zen.routerLink);
  resolve(false);
} else if (
  state.url.startsWith(`/${internalRoutes.zen.path}`) &&
  user.settings.viewMode === 'DEFAULT'
) {
  this.router.navigate(internalRoutes.home.routerLink);
  resolve(false);
}
```

**Sources:** [apps/client/src/app/core/auth.guard.ts:24-108]()

---

## Permission Checking

### Helper Functions

The system provides utility functions for permission and role checking throughout the application:

**1. `hasPermission(permissions, permission)`**

Checks if a permission exists in a permission array:

```typescript
export function hasPermission(
  aPermissions: string[] = [],
  aPermission: string
) {
  return aPermissions.includes(aPermission);
}
```

**2. `hasRole(user, role)`**

Checks if a user has a specific role:

```typescript
export function hasRole(aUser: UserWithSettings, aRole: Role) {
  return aUser?.role === aRole;
}
```

**3. `isRestrictedView(user)`**

Checks if the user has enabled restricted view mode:

```typescript
export function isRestrictedView(aUser: UserWithSettings) {
  if (!aUser) {
    return true;
  }
  
  return aUser?.settings?.settings?.isRestrictedView ?? false;
}
```

**Sources:** [libs/common/src/lib/permissions.ts:176-211]()

### Frontend Permission Usage

The frontend uses permissions to conditionally render UI elements and control feature access:

**Example: Blog Page with Subscription Check**

```html
@if (hasPermissionForSubscription) {
  <mat-card appearance="outlined" class="mb-3">
    <!-- Premium content -->
  </mat-card>
}
```

The component checks whether subscription features are enabled by evaluating the `permissions.enableSubscription` flag from global permissions.

**Sources:** [apps/client/src/app/components/header/header.component.html:92-112]()

**Example: Login Dialog Configuration**

The login dialog receives permission flags to show appropriate authentication options:

```typescript
interface LoginWithAccessTokenDialogParams {
  accessToken: string;
  hasPermissionToUseAuthGoogle: boolean;
  hasPermissionToUseAuthOidc: boolean;
  hasPermissionToUseAuthToken: boolean;
  title: string;
}
```

**Sources:** [apps/client/src/app/components/login-with-access-token-dialog/interfaces/interfaces.ts:1-7]()

---

## Impersonation System

Administrators can impersonate other users to view their data and troubleshoot issues. The impersonation system uses HTTP headers to maintain the impersonation context.

### Impersonation Header

The `HEADER_KEY_IMPERSONATION` constant defines the HTTP header used for impersonation:

```typescript
export const HEADER_KEY_IMPERSONATION = 'Impersonation-Id';
```

When impersonating, the admin's request includes this header with the target user's ID, allowing the backend to serve data from the impersonated user's perspective while maintaining the admin's authentication.

**Sources:** [libs/common/src/lib/config.ts:220]()

### Restricted Access Permissions

When impersonating, access grants may have restricted permissions. The `hasReadRestrictedAccessPermission()` function checks if the current impersonation has the `READ_RESTRICTED` permission:

```typescript
export function hasReadRestrictedAccessPermission({
  impersonationId,
  user
}: {
  impersonationId: string;
  user: UserWithSettings;
}) {
  if (!impersonationId) {
    return false;
  }
  
  const access = user.accessesGet?.find(({ id }) => {
    return id === impersonationId;
  });
  
  return access?.permissions?.includes('READ_RESTRICTED') ?? true;
}
```

This ensures that even when impersonating, certain sensitive data can be hidden based on the access grant's permission level.

**Sources:** [libs/common/src/lib/permissions.ts:183-203]()

---

## Authentication and Authorization Configuration

### Environment Variables

The following environment variables configure the authentication and authorization system:

| Variable | Type | Default | Purpose |
|----------|------|---------|---------|
| `JWT_SECRET_KEY` | string | **required** | Secret key for signing JWT tokens |
| `ACCESS_TOKEN_SALT` | string | **required** | Salt for generating access tokens |
| `ENABLE_FEATURE_AUTH_TOKEN` | boolean | `true` | Enable JWT token authentication |
| `ENABLE_FEATURE_AUTH_GOOGLE` | boolean | `false` | Enable Google OAuth authentication |
| `ENABLE_FEATURE_AUTH_OIDC` | boolean | `false` | Enable OpenID Connect authentication |
| `GOOGLE_CLIENT_ID` | string | `'dummyClientId'` | Google OAuth client ID |
| `GOOGLE_SECRET` | string | `'dummySecret'` | Google OAuth client secret |
| `OIDC_CLIENT_ID` | string | **conditional** | OIDC client identifier |
| `OIDC_CLIENT_SECRET` | string | **conditional** | OIDC client secret |
| `OIDC_ISSUER` | string | **conditional** | OIDC issuer URL |
| `OIDC_AUTHORIZATION_URL` | string | `''` | OIDC authorization endpoint |
| `OIDC_TOKEN_URL` | string | `''` | OIDC token endpoint |
| `OIDC_USER_INFO_URL` | string | `''` | OIDC user info endpoint |
| `OIDC_CALLBACK_URL` | string | `''` | OIDC callback URL |
| `OIDC_SCOPE` | array | `['openid']` | OIDC scopes to request |

**Sources:** [apps/api/src/services/interfaces/environment.interface.ts:1-62](), [apps/api/src/services/configuration/configuration.service.ts:22-111]()

### HTTP Headers

The system uses standard and custom HTTP headers for authentication and special features:

| Header | Constant | Purpose |
|--------|----------|---------|
| `Authorization` | `HEADER_KEY_TOKEN` | Carries JWT bearer token for authentication |
| `Impersonation-Id` | `HEADER_KEY_IMPERSONATION` | User ID being impersonated by admin |
| `Timezone` | `HEADER_KEY_TIMEZONE` | User's timezone for date calculations |

**Sources:** [libs/common/src/lib/config.ts:220-222]()

### Security Middleware

When subscription features are enabled, the application configures Helmet security middleware with specific CSP rules for Stripe integration:

```typescript
if (configService.get<string>('ENABLE_FEATURE_SUBSCRIPTION') === 'true') {
  app.use((req: Request, res: Response, next: NextFunction) => {
    helmet({
      contentSecurityPolicy: {
        directives: {
          connectSrc: ["'self'", 'https://js.stripe.com'],
          frameSrc: ["'self'", 'https://js.stripe.com'],
          scriptSrc: ["'self'", "'unsafe-inline'", 'https://js.stripe.com'],
          scriptSrcAttr: ["'self'", "'unsafe-inline'"],
          styleSrc: ["'self'", "'unsafe-inline'"]
        }
      },
      crossOriginOpenerPolicy: false // For Internet Identity
    })(req, res, next);
  });
}
```

**Sources:** [apps/api/src/main.ts:73-90]()

---

## System Architecture Diagram

```mermaid
graph TD
    subgraph "Frontend - Angular"
        Routes["Angular Routes"]
        AuthGuardComponent["AuthGuard<br/>(auth.guard.ts)"]
        UserServiceFE["UserService<br/>(Frontend)"]
        DataServiceFE["DataService"]
        SettingsStorage["SettingsStorageService"]
        Components["UI Components<br/>(Check permissions)"]
    end
    
    subgraph "Backend - NestJS"
        APIEndpoints["API Endpoints"]
        AuthModule["AuthModule"]
        UserServiceBE["UserService<br/>(Backend)"]
        InfoService["InfoService<br/>(Builds globalPermissions)"]
        ConfigService["ConfigurationService<br/>(Loads feature flags)"]
        JWTService["JwtService"]
    end
    
    subgraph "Configuration"
        EnvVars["Environment Variables<br/>JWT_SECRET_KEY<br/>ENABLE_FEATURE_AUTH_*<br/>GOOGLE_CLIENT_ID<br/>OIDC_*"]
    end
    
    subgraph "Authorization Logic"
        PermissionsLib["permissions object<br/>(permissions.ts)"]
        GetPermissions["getPermissions(role)<br/>Returns permission array"]
        HasPermission["hasPermission()<br/>hasRole()<br/>isRestrictedView()"]
    end
    
    subgraph "Database"
        DB[("PostgreSQL<br/>(User, Role, Settings)")]
    end
    
    Routes --> AuthGuardComponent
    AuthGuardComponent --> UserServiceFE
    UserServiceFE --> DataServiceFE
    DataServiceFE -->|"GET /api/user<br/>Header: Authorization"| APIEndpoints
    
    APIEndpoints --> AuthModule
    AuthModule --> JWTService
    JWTService -->|Validates token| UserServiceBE
    UserServiceBE --> DB
    
    APIEndpoints -->|"GET /api/info"| InfoService
    InfoService --> ConfigService
    ConfigService --> EnvVars
    InfoService -->|"Uses"| PermissionsLib
    InfoService -->|Returns globalPermissions| DataServiceFE
    
    UserServiceBE -->|Returns user with role| GetPermissions
    GetPermissions -->|Returns permissions array| PermissionsLib
    
    Components -->|Check permissions| HasPermission
    HasPermission --> PermissionsLib
    
    AuthGuardComponent --> SettingsStorage
```

**Sources:** [apps/client/src/app/core/auth.guard.ts:1-109](), [apps/api/src/app/info/info.service.ts:48-137](), [libs/common/src/lib/permissions.ts:1-212](), [apps/api/src/services/configuration/configuration.service.ts:1-118]()

---

# Page: User Service and Settings

# User Service and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/import/import-data.dto.ts](apps/api/src/app/import/import-data.dto.ts)
- [apps/api/src/app/import/import.controller.ts](apps/api/src/app/import/import.controller.ts)
- [apps/api/src/app/import/import.module.ts](apps/api/src/app/import/import.module.ts)
- [apps/api/src/app/import/import.service.ts](apps/api/src/app/import/import.service.ts)
- [apps/api/src/app/user/user.controller.ts](apps/api/src/app/user/user.controller.ts)
- [apps/api/src/app/user/user.service.ts](apps/api/src/app/user/user.service.ts)
- [apps/client/src/app/components/subscription-interstitial-dialog/interfaces/interfaces.ts](apps/client/src/app/components/subscription-interstitial-dialog/interfaces/interfaces.ts)
- [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.component.ts](apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.component.ts)
- [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.html](apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.html)
- [apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.scss](apps/client/src/app/components/subscription-interstitial-dialog/subscription-interstitial-dialog.scss)
- [apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.component.ts](apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.component.ts)
- [apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.html](apps/client/src/app/components/user-account-access/create-or-update-access-dialog/create-or-update-access-dialog.html)
- [apps/client/src/app/components/user-account-access/user-account-access.component.ts](apps/client/src/app/components/user-account-access/user-account-access.component.ts)
- [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts](apps/client/src/app/components/user-account-settings/user-account-settings.component.ts)
- [apps/client/src/app/components/user-account-settings/user-account-settings.html](apps/client/src/app/components/user-account-settings/user-account-settings.html)
- [apps/client/src/app/pages/i18n/i18n-page.html](apps/client/src/app/pages/i18n/i18n-page.html)
- [apps/client/src/app/pages/user-account/user-account-page.component.ts](apps/client/src/app/pages/user-account/user-account-page.component.ts)
- [apps/client/src/app/pages/user-account/user-account-page.html](apps/client/src/app/pages/user-account/user-account-page.html)
- [apps/client/src/app/pages/user-account/user-account-page.scss](apps/client/src/app/pages/user-account/user-account-page.scss)
- [apps/client/src/app/services/user/user.service.ts](apps/client/src/app/services/user/user.service.ts)
- [libs/common/src/lib/interfaces/user-settings.interface.ts](libs/common/src/lib/interfaces/user-settings.interface.ts)
- [libs/common/src/lib/types/index.ts](libs/common/src/lib/types/index.ts)
- [prisma/schema.prisma](prisma/schema.prisma)

</details>



## Purpose and Scope

This document describes the **UserService** and user settings management system in Ghostfolio. The UserService is responsible for fetching and caching user data, managing user-specific filters, and coordinating the display of subscription upgrade prompts. This page covers the reactive state management of user data, the UserSettings interface structure, filter extraction logic, and the subscription interstitial dialog system.

For authentication and authorization mechanisms (JWT, OAuth, AuthGuard), see [Authentication and Authorization](). For admin-specific user management features, see [Admin Controls]().

---

## UserService Architecture (Frontend)

The frontend `UserService` class at [apps/client/src/app/services/user/user.service.ts:24-185]() extends `ObservableStore<UserStoreState>` to provide reactive state management for the currently authenticated user. It serves as the single source of truth for user data in the Angular frontend.

### State Management with ObservableStore

The service uses action types defined in `UserStoreActions` ([apps/client/src/app/services/user/user-store.actions.ts]()) to track state changes:
- `Initialize` - Initial state setup [apps/client/src/app/services/user/user.service.ts:36-36]()
- `GetUser` - User data fetched from API [apps/client/src/app/services/user/user.service.ts:144-144]()
- `RemoveUser` - User logged out [apps/client/src/app/services/user/user.service.ts:100-100]()

### User Data Fetching and Caching

The `get()` method implements a caching strategy to minimize API calls [apps/client/src/app/services/user/user.service.ts:41-51](). Date parsing occurs at [apps/client/src/app/services/user/user.service.ts:136-142]() to convert ISO string dates into JavaScript `Date` objects for properties like `dateOfFirstActivity` and `settings.retirementDate`.

### Filter Management

The UserService provides methods to extract and query active filters from user settings at [apps/client/src/app/services/user/user.service.ts:53-93]().

**Sources:** [apps/client/src/app/services/user/user.service.ts:24-185]()

---

## UserService and Controller (Backend)

The backend `UserService` handles business logic for user creation, setting updates, and data retrieval.

### Key Backend Functions

| Function | File:Line | Description |
|----------|-----------|-------------|
| `getUser` | [apps/api/src/app/user/user.service.ts:99-216]() | Orchestrates retrieval of user settings, accounts, activity counts, and access permissions. |
| `updateUserSetting` | [apps/api/src/app/user/user.service.ts:326-357]() | Updates JSON settings in the database and emits `PortfolioChangedEvent` if currency changes. |
| `generateAccessToken` | [apps/api/src/app/user/user.service.ts:85-97]() | Generates a new raw security token and its hashed version for DB storage. |
| `deleteUser` | [apps/api/src/app/user/user.service.ts:233-255]() | Cascading deletion of user data from Prisma. |

**Sources:** [apps/api/src/app/user/user.service.ts:56-357]()

### User Controller Endpoints

The `UserController` at [apps/api/src/app/user/user.controller.ts:47-233]() exposes REST endpoints:

- `GET /user`: Retrieves current user data, supporting impersonation via `HEADER_KEY_IMPERSONATION` [apps/api/src/app/user/user.controller.ts:113-128]().
- `PUT /user/setting`: Updates user preferences. It includes a bypass for `DEMO` users to change benchmarks/date ranges without full permissions [apps/api/src/app/user/user.controller.ts:153-193]().
- `POST /user/access-token`: Rotates the security token [apps/api/src/app/user/user.controller.ts:99-111]().

**Sources:** [apps/api/src/app/user/user.controller.ts:47-233]()

---

## User Settings and Interface

The `UserSettings` interface at [libs/common/src/lib/interfaces/user-settings.interface.ts:12-36]() defines all user-configurable preferences.

### Settings Data Flow

```mermaid
graph TD
    subgraph "Frontend Space"
        SettingsUI["GfUserAccountSettingsComponent"]
        SettingsUI -- "onChangeUserSetting()" --> DataService["DataService.putUserSetting()"]
    end

    subgraph "Backend API Space"
        DataService -- "HTTP PUT /api/v1/user/setting" --> UserController["UserController.updateUserSetting()"]
        UserController -- "validate permissions" --> UserService_BE["UserService.updateUserSetting()"]
    end

    subgraph "Data Layer"
        UserService_BE -- "prisma.settings.upsert()" --> Prisma["Prisma Client"]
        Prisma -- "update Json field" --> SettingsTable["Settings Table (PostgreSQL)"]
    end

    Sources["Sources: [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts:157-179](), [apps/api/src/app/user/user.controller.ts:153-193](), [apps/api/src/app/user/user.service.ts:326-357]()"]
```

**Sources:** [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts:157-179](), [apps/api/src/app/user/user.controller.ts:153-193](), [apps/api/src/app/user/user.service.ts:326-357]()

### Settings Categories

| Category | Properties | Purpose |
|----------|-----------|---------|
| **Financial Planning** | `annualInterestRate`, `emergencyFund`, `retirementDate` | FIRE calculator and retirement planning inputs |
| **Display** | `baseCurrency`, `colorScheme`, `viewMode`, `holdingsViewMode` | Visual presentation and default views |
| **Localization** | `language`, `locale` | UI language and number/date formatting |
| **Filters** | `filters.accounts`, `filters.tags`, etc. | Active portfolio filters stored as arrays |

**Sources:** [libs/common/src/lib/interfaces/user-settings.interface.ts:12-36]()

---

## Account Access Management

Ghostfolio allows users to grant access to their portfolios to other users or create public aliases.

### Implementation Details

The `GfUserAccountAccessComponent` handles the UI for managing access [apps/client/src/app/components/user-account-access/user-account-access.component.ts:55-123](). 

- **Security Token**: Users must use their security token (access token) to perform sensitive actions like deleting their own account [apps/client/src/app/components/user-account-settings/user-account-settings.component.ts:182-207]() or generating a new token [apps/client/src/app/components/user-account-access/user-account-access.component.ts:142-174]().
- **Access Logic**: Access is stored in the `Access` model in [prisma/schema.prisma:12-27](), linking a `granteeUserId` to a `userId` with specific `AccessPermission` levels.

```mermaid
classDiagram
    class User {
        String id
        String accessToken
        Role role
    }
    class Access {
        String id
        String alias
        String userId
        String granteeUserId
        AccessPermission[] permissions
    }
    User "1" -- "*" Access : accessGive
    User "1" -- "*" Access : accessGet
    
    link User "prisma/schema.prisma:226-276"
    link Access "prisma/schema.prisma:12-27"
```

**Sources:** [prisma/schema.prisma:12-27](), [apps/client/src/app/components/user-account-access/user-account-access.component.ts:55-174]()

---

## Subscription Interstitial Dialog

The subscription interstitial dialog prompts free-tier users to upgrade. It is triggered in the `UserService.fetchUser` method if the user has the `enableSubscriptionInterstitial` permission [apps/client/src/app/services/user/user.service.ts:146-169]().

### Trigger Logic
1. `fetchUser()` calls the API [apps/client/src/app/services/user/user.service.ts:134]().
2. The response includes a `permissions` array [apps/client/src/app/services/user/user.service.ts:135]().
3. `hasPermission` checks for `permissions.enableSubscriptionInterstitial` [apps/client/src/app/services/user/user.service.ts:147-151]().
4. If true, `MatDialog` opens `GfSubscriptionInterstitialDialogComponent` [apps/client/src/app/services/user/user.service.ts:152-163]().

**Sources:** [apps/client/src/app/services/user/user.service.ts:133-175]()

---

# Page: Admin Controls

# Admin Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/activities/activities.module.ts](apps/api/src/app/activities/activities.module.ts)
- [apps/api/src/app/admin/admin.controller.ts](apps/api/src/app/admin/admin.controller.ts)
- [apps/api/src/app/admin/admin.service.ts](apps/api/src/app/admin/admin.service.ts)
- [apps/api/src/app/admin/queue/queue.controller.ts](apps/api/src/app/admin/queue/queue.controller.ts)
- [apps/api/src/app/admin/queue/queue.module.ts](apps/api/src/app/admin/queue/queue.module.ts)
- [apps/api/src/app/admin/queue/queue.service.ts](apps/api/src/app/admin/queue/queue.service.ts)
- [apps/api/src/app/app.controller.ts](apps/api/src/app/app.controller.ts)
- [apps/api/src/app/cache/cache.controller.ts](apps/api/src/app/cache/cache.controller.ts)
- [apps/api/src/app/platform/platform.controller.ts](apps/api/src/app/platform/platform.controller.ts)
- [apps/api/src/app/platform/platform.service.ts](apps/api/src/app/platform/platform.service.ts)
- [apps/api/src/events/events.module.ts](apps/api/src/events/events.module.ts)
- [apps/api/src/services/symbol-profile/symbol-profile.service.ts](apps/api/src/services/symbol-profile/symbol-profile.service.ts)
- [apps/client/src/app/components/admin-jobs/admin-jobs.component.ts](apps/client/src/app/components/admin-jobs/admin-jobs.component.ts)
- [apps/client/src/app/components/admin-jobs/admin-jobs.html](apps/client/src/app/components/admin-jobs/admin-jobs.html)
- [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts](apps/client/src/app/components/admin-market-data/admin-market-data.component.ts)
- [apps/client/src/app/components/admin-market-data/admin-market-data.html](apps/client/src/app/components/admin-market-data/admin-market-data.html)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.scss](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.scss)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html)
- [apps/client/src/app/components/admin-overview/admin-overview.component.ts](apps/client/src/app/components/admin-overview/admin-overview.component.ts)
- [apps/client/src/app/components/admin-overview/admin-overview.html](apps/client/src/app/components/admin-overview/admin-overview.html)
- [apps/client/src/app/components/admin-platform/admin-platform.component.html](apps/client/src/app/components/admin-platform/admin-platform.component.html)
- [apps/client/src/app/components/admin-platform/admin-platform.component.ts](apps/client/src/app/components/admin-platform/admin-platform.component.ts)
- [apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.component.ts](apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.component.ts)
- [apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.html](apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.html)
- [apps/client/src/app/components/admin-settings/admin-settings.component.html](apps/client/src/app/components/admin-settings/admin-settings.component.html)
- [apps/client/src/app/components/admin-settings/admin-settings.component.scss](apps/client/src/app/components/admin-settings/admin-settings.component.scss)
- [apps/client/src/app/components/admin-settings/admin-settings.component.ts](apps/client/src/app/components/admin-settings/admin-settings.component.ts)
- [apps/client/src/app/components/admin-tag/admin-tag.component.html](apps/client/src/app/components/admin-tag/admin-tag.component.html)
- [apps/client/src/app/components/admin-tag/admin-tag.component.ts](apps/client/src/app/components/admin-tag/admin-tag.component.ts)
- [apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.component.ts](apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.component.ts)
- [apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.html](apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.html)
- [apps/client/src/app/components/admin-users/admin-users.component.ts](apps/client/src/app/components/admin-users/admin-users.component.ts)
- [apps/client/src/app/components/admin-users/admin-users.html](apps/client/src/app/components/admin-users/admin-users.html)
- [apps/client/src/app/components/user-detail-dialog/interfaces/interfaces.ts](apps/client/src/app/components/user-detail-dialog/interfaces/interfaces.ts)
- [apps/client/src/app/components/user-detail-dialog/user-detail-dialog.component.scss](apps/client/src/app/components/user-detail-dialog/user-detail-dialog.component.scss)
- [apps/client/src/app/components/user-detail-dialog/user-detail-dialog.component.ts](apps/client/src/app/components/user-detail-dialog/user-detail-dialog.component.ts)
- [apps/client/src/app/components/user-detail-dialog/user-detail-dialog.html](apps/client/src/app/components/user-detail-dialog/user-detail-dialog.html)
- [libs/common/src/lib/helper.spec.ts](libs/common/src/lib/helper.spec.ts)
- [libs/common/src/lib/interfaces/admin-data.interface.ts](libs/common/src/lib/interfaces/admin-data.interface.ts)
- [libs/common/src/lib/interfaces/admin-jobs.interface.ts](libs/common/src/lib/interfaces/admin-jobs.interface.ts)
- [libs/common/src/lib/interfaces/admin-market-data.interface.ts](libs/common/src/lib/interfaces/admin-market-data.interface.ts)
- [libs/common/src/lib/interfaces/admin-user.interface.ts](libs/common/src/lib/interfaces/admin-user.interface.ts)
- [libs/common/src/lib/interfaces/responses/admin-user-response.interface.ts](libs/common/src/lib/interfaces/responses/admin-user-response.interface.ts)
- [libs/common/src/lib/interfaces/responses/admin-users-response.interface.ts](libs/common/src/lib/interfaces/responses/admin-users-response.interface.ts)
- [libs/common/src/lib/interfaces/scraper-configuration.interface.ts](libs/common/src/lib/interfaces/scraper-configuration.interface.ts)

</details>



This document covers the administrative functionality within Ghostfolio that allows system administrators to manage various aspects of the application. The Admin Controls provide interfaces for user management, market data administration, system settings configuration, and maintenance operations.

The Admin Controls are accessible only to users with the appropriate permissions and serve as the central management console for Ghostfolio administrators.

## Architecture Overview

The Admin Controls system consists of several components working together to provide comprehensive administrative capabilities, with a focus on market data management, asset profile administration, and data gathering operations.

### Component Architecture

```mermaid
graph TD
    subgraph "Frontend Components"
        GfAdminMarketDataComponent["GfAdminMarketDataComponent"]
        GfAssetProfileDialogComponent["GfAssetProfileDialogComponent"]
        GfCreateAssetProfileDialogComponent["GfCreateAssetProfileDialogComponent"]
        GfAdminOverviewComponent["GfAdminOverviewComponent"]
        GfAdminUsersComponent["GfAdminUsersComponent"]
    end

    subgraph "Frontend Services"
        AdminService_UI["AdminService<br/>(libs/ui/services)"]
        AdminMarketDataService["AdminMarketDataService"]
        DataService["DataService"]
    end

    subgraph "API Endpoints"
        AdminController["AdminController<br/>/api/v1/admin"]
        GET_admin["/admin"]
        GET_market_data["/admin/market-data"]
        POST_gather["/admin/gather"]
        POST_profile_data["/admin/gather/profile-data"]
        PATCH_profile_data["/admin/market-data/:dataSource/:symbol"]
        DELETE_profile_data["/admin/market-data/:dataSource/:symbol"]
    end

    subgraph "Backend Services"
        AdminService_Backend["AdminService<br/>(apps/api/admin)"]
        SymbolProfileService["SymbolProfileService"]
        MarketDataService["MarketDataService"]
        DataGatheringService["DataGatheringService"]
        DataProviderService["DataProviderService"]
        PropertyService["PropertyService"]
    end

    subgraph "Database Tables"
        SymbolProfile["SymbolProfile"]
        MarketData["MarketData"]
        Property["Property"]
        Order["Order (activities)"]
    end

    GfAdminMarketDataComponent --> AdminService_UI
    GfAssetProfileDialogComponent --> AdminService_UI
    GfAssetProfileDialogComponent --> AdminMarketDataService
    AdminService_UI --> AdminController

    AdminController --> GET_admin
    AdminController --> GET_market_data
    AdminController --> POST_gather
    AdminController --> POST_profile_data
    AdminController --> PATCH_profile_data
    AdminController --> DELETE_profile_data

    GET_admin --> AdminService_Backend
    GET_market_data --> AdminService_Backend
    POST_gather --> DataGatheringService
    POST_profile_data --> DataGatheringService
    PATCH_profile_data --> AdminService_Backend
    DELETE_profile_data --> AdminService_Backend

    AdminService_Backend --> SymbolProfileService
    AdminService_Backend --> MarketDataService
    AdminService_Backend --> DataGatheringService
    AdminService_Backend --> DataProviderService
    AdminService_Backend --> PropertyService

    SymbolProfileService --> SymbolProfile
    MarketDataService --> MarketData
    PropertyService --> Property
    AdminService_Backend --> Order
```

Sources:
- [apps/api/src/app/admin/admin.service.ts:55-67]()
- [apps/api/src/app/admin/admin.controller.ts:59-68]()
- [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:168-179]()
- [apps/client/src/app/components/admin-overview/admin-overview.component.ts:95-103]()

## Market Data Management

The Admin Market Data interface allows administrators to view, filter, and manage asset profiles and their associated market data. It provides a high-level view of all symbols tracked by the system, including their activity counts and historical data density.

For details, see [Market Data Management](#7.1).

### Key Management Features
*   **Asset Profile Editing**: Modify metadata, scraper configurations, and asset classifications.
*   **Scraper Testing**: Test `MANUAL` data source scrapers directly from the admin UI [apps/api/src/app/admin/admin.controller.ts:241-264]().
*   **Historical Data Editor**: Manually correct or import historical price points [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:126-130]().

Sources:
- [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:104-148]()
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:150-176]()

## Data Gathering Jobs

Ghostfolio relies on background jobs to fetch and update market data from various providers. Administrators can trigger these jobs manually or monitor their execution.

For details, see [Data Gathering Jobs](#7.2).

### Job Types
*   **Historical Data**: Fetching price history for specific date ranges [apps/api/src/app/admin/admin.controller.ts:164-186]().
*   **Profile Data**: Updating asset metadata like sectors and countries via the `GATHER_ASSET_PROFILE_PROCESS_JOB_NAME` [apps/api/src/app/admin/admin.controller.ts:118-141]().
*   **Maintenance**: Synchronizing the demo user account or flushing system caches [apps/api/src/app/admin/admin.controller.ts:77-82]().

Sources:
- [apps/api/src/app/admin/admin.controller.ts:84-115]()
- [apps/api/src/app/admin/admin.service.ts:112-136]()

## User and Platform Administration

Beyond market data, the admin controls allow for system-wide user management and platform configuration.

### User Analytics
The `AdminService` calculates engagement metrics and tracks user activity, including daily API request counts for users with subscriptions [apps/api/src/app/admin/admin.service.ts:832-933](). Administrators can impersonate users for troubleshooting or manage subscription coupons [apps/client/src/app/components/admin-overview/admin-overview.component.ts:172-181]().

### System Properties
Administrators can toggle global flags such as:
*   `PROPERTY_IS_USER_SIGNUP_ENABLED`: Enable/disable new user registrations [apps/client/src/app/components/admin-overview/admin-overview.html:37-48]().
*   `PROPERTY_IS_READ_ONLY_MODE`: Put the entire instance into a read-only state [apps/client/src/app/components/admin-overview/admin-overview.html:49-61]().
*   `PROPERTY_SYSTEM_MESSAGE`: Broadcast messages to all users [apps/client/src/app/components/admin-overview/admin-overview.html:73-102]().

Sources:
- [apps/api/src/app/admin/admin.service.ts:512-540]()
- [apps/client/src/app/components/admin-users/admin-users.component.ts:117-137]()
- [apps/client/src/app/components/admin-overview/admin-overview.component.ts:213-218]()

## Permission System

Access to the Admin Controls is strictly guarded by the `permissions.accessAdminControl` permission [apps/api/src/app/admin/admin.controller.ts:71](). This is enforced via the `HasPermissionGuard` on the backend and route guards on the frontend.

### Permission Mapping
| Permission | Target Functionality |
|------------|----------------------|
| `accessAdminControl` | Access to the Admin dashboard and market data table |
| `syncDemoUserAccount` | Ability to reset/sync the demo account [apps/api/src/app/admin/admin.controller.ts:78]() |
| `impersonateAllUsers` | Administrative user impersonation [apps/client/src/app/components/admin-users/admin-users.component.ts:150-153]() |

Sources:
- [apps/api/src/app/admin/admin.controller.ts:1-52]()
- [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:14-15]()

---

# Page: Market Data Management

# Market Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/admin/admin.controller.ts](apps/api/src/app/admin/admin.controller.ts)
- [apps/api/src/app/admin/admin.service.ts](apps/api/src/app/admin/admin.service.ts)
- [apps/api/src/services/symbol-profile/symbol-profile.service.ts](apps/api/src/services/symbol-profile/symbol-profile.service.ts)
- [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts](apps/client/src/app/components/admin-market-data/admin-market-data.component.ts)
- [apps/client/src/app/components/admin-market-data/admin-market-data.html](apps/client/src/app/components/admin-market-data/admin-market-data.html)
- [apps/client/src/app/components/admin-market-data/admin-market-data.service.ts](apps/client/src/app/components/admin-market-data/admin-market-data.service.ts)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.scss](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.scss)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html)
- [apps/client/src/app/components/admin-market-data/create-asset-profile-dialog/create-asset-profile-dialog.component.ts](apps/client/src/app/components/admin-market-data/create-asset-profile-dialog/create-asset-profile-dialog.component.ts)
- [apps/client/src/app/components/admin-market-data/create-asset-profile-dialog/create-asset-profile-dialog.html](apps/client/src/app/components/admin-market-data/create-asset-profile-dialog/create-asset-profile-dialog.html)
- [apps/client/src/app/components/admin-market-data/create-asset-profile-dialog/interfaces/interfaces.ts](apps/client/src/app/components/admin-market-data/create-asset-profile-dialog/interfaces/interfaces.ts)
- [libs/common/src/lib/helper.spec.ts](libs/common/src/lib/helper.spec.ts)
- [libs/common/src/lib/interfaces/admin-data.interface.ts](libs/common/src/lib/interfaces/admin-data.interface.ts)
- [libs/common/src/lib/interfaces/admin-market-data.interface.ts](libs/common/src/lib/interfaces/admin-market-data.interface.ts)
- [libs/common/src/lib/interfaces/scraper-configuration.interface.ts](libs/common/src/lib/interfaces/scraper-configuration.interface.ts)
- [libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor-dialog/historical-market-data-editor-dialog.component.ts](libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor-dialog/historical-market-data-editor-dialog.component.ts)
- [libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor-dialog/historical-market-data-editor-dialog.html](libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor-dialog/historical-market-data-editor-dialog.html)
- [libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor-dialog/interfaces/interfaces.ts](libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor-dialog/interfaces/interfaces.ts)
- [libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor.component.html](libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor.component.html)
- [libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor.component.spec.ts](libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor.component.spec.ts)
- [libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor.component.ts](libs/ui/src/lib/historical-market-data-editor/historical-market-data-editor.component.ts)

</details>



## Purpose and Scope

This document covers the administrative interface for managing market data and asset profiles in Ghostfolio. It describes the market data table, asset profile editing, scraper configuration, and testing tools available to administrators. For information about background data gathering and job scheduling, see [Data Gathering Jobs](7.2). For details on the data provider architecture that supplies market data, see [Data Provider Architecture](5.1).

---

## Overview

The Market Data Management system provides administrators with tools to:

- View and filter all asset profiles (symbol profiles) in the system.
- Create new asset profiles (manual, currency, or from data providers).
- Edit asset profile metadata (name, asset class, countries, sectors).
- Configure custom scrapers for manual data sources.
- Test scraper configurations.
- Trigger data gathering operations for individual or multiple assets.
- Delete unused asset profiles.

The system consists of a frontend table interface (`GfAdminMarketDataComponent`) and an asset profile editor dialog (`GfAssetProfileDialogComponent`), backed by the `AdminService` on both frontend and backend.

**Sources:** [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:1-98](), [apps/api/src/app/admin/admin.service.ts:56-67]()

---

## System Architecture

### Component Structure

```mermaid
graph TB
    subgraph "Frontend Components"
        MarketDataComponent["GfAdminMarketDataComponent<br/>admin-market-data.component.ts"]
        AssetProfileDialog["GfAssetProfileDialogComponent<br/>asset-profile-dialog.component.ts"]
        CreateAssetDialog["GfCreateAssetProfileDialogComponent<br/>create-asset-profile-dialog.component.ts"]
        ActivitiesFilter["GfActivitiesFilterComponent"]
    end
    
    subgraph "Frontend Services"
        AdminClientService["AdminService<br/>libs/ui/services/admin.service.ts"]
        MarketDataService["AdminMarketDataService<br/>admin-market-data.service.ts"]
        DataService["DataService"]
    end
    
    subgraph "Backend API"
        AdminController["AdminController<br/>admin.controller.ts"]
        AdminBackendService["AdminService<br/>admin.service.ts"]
        SymbolProfileService["SymbolProfileService<br/>symbol-profile.service.ts"]
        DataGatheringService["DataGatheringService"]
    end
    
    subgraph "Data Layer"
        PrismaService["PrismaService"]
        SymbolProfileTable[("SymbolProfile Table")]
    end
    
    MarketDataComponent --> ActivitiesFilter
    MarketDataComponent --> AssetProfileDialog
    MarketDataComponent --> CreateAssetDialog
    MarketDataComponent --> AdminClientService
    MarketDataComponent --> MarketDataService
    
    AssetProfileDialog --> AdminClientService
    AssetProfileDialog --> DataService
    
    AdminClientService --> AdminController
    
    AdminController --> AdminBackendService
    AdminController --> DataGatheringService
    
    AdminBackendService --> SymbolProfileService
    AdminBackendService --> DataProviderService["DataProviderService"]
    
    SymbolProfileService --> PrismaService
    PrismaService --> SymbolProfileTable
```

**Sources:** [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:168-179](), [apps/api/src/app/admin/admin.service.ts:56-67](), [apps/api/src/app/admin/admin.controller.ts:60-68]()

---

## Market Data Table

### Table Component

The `GfAdminMarketDataComponent` displays a paginated, sortable table of all asset profiles in the system.

**Key Features:**

| Feature | Description |
|---------|-------------|
| Pagination | Default page size of 50 items, controlled by `MatPaginator` [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:163](). |
| Sorting | Client-side sorting on symbol, asset class, activities count, etc. [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:101](). |
| Filtering | Multi-criteria filtering via `GfActivitiesFilterComponent` [apps/client/src/app/components/admin-market-data/admin-market-data.html:4-9](). |
| Selection | Bulk selection for delete operations via `SelectionModel` [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:164](). |
| Row Actions | Edit, delete, and data gathering actions per row [apps/client/src/app/components/admin-market-data/admin-market-data.html:207](). |

**Displayed Columns:**
The columns are initialized in the constructor and include status, name, data source, asset classification, price, activity counts, and sector/country counts [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:187-208]().

**Sources:** [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:99-208](), [apps/client/src/app/components/admin-market-data/admin-market-data.html:15-346]()

### Filtering System

The filtering system supports multiple filter types defined in `allFilters` [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:104-148]():

| Filter Type | Description |
|-------------|-------------|
| `ASSET_SUB_CLASS` | Filter by asset sub class (ETF, STOCK, etc.). |
| `DATA_SOURCE` | Filter by data source provider. |
| `PRESET_ID` | Pre-configured filters (BENCHMARKS, CURRENCIES, ETF_WITHOUT_COUNTRIES, NO_ACTIVITIES). |

Filters are processed by `AdminService.getMarketData()` on the backend, which builds a Prisma `where` clause based on the `presetId` or specific filters [apps/api/src/app/admin/admin.service.ts:193-262]().

**Sources:** [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:104-148](), [apps/api/src/app/admin/admin.service.ts:193-262]()

---

## Asset Profile Management

### Asset Profile Dialog

The `GfAssetProfileDialogComponent` provides a comprehensive interface for viewing and editing asset profile details. It consists of multiple tabs, primarily **Overview** and **Historical Data** [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html:111-115]().

**Dialog Data:**
The dialog receives `AssetProfileDialogParams` containing the `dataSource` and `symbol` [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:126-130]().

**Sources:** [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:126-176](), [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html:106-115]()

### Profile Overview Tab

The overview tab displays and allows editing of fields via `assetProfileForm` [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:150-176]():

| Field | Description |
|-------|-------------|
| `name` | Required display name. |
| `assetClass` / `assetSubClass` | Classification selectors. |
| `countries` / `sectors` | JSON fields for allocation data. |
| `symbolMapping` | JSON field for mapping to other data sources. |
| `isActive` | Toggle for background data gathering. |
| `scraperConfiguration` | Group for manual web scraping settings. |

**Sources:** [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:150-176](), [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html:116-562]()

### Profile Update Flow

```mermaid
sequenceDiagram
    participant UI as GfAssetProfileDialogComponent
    participant AdminSvc as AdminService (Backend)
    participant SymbolSvc as SymbolProfileService
    participant Prisma as PrismaService

    UI->>AdminSvc: patchAssetProfileData({dataSource, symbol}, updates)
    AdminSvc->>SymbolSvc: updateSymbolProfile({dataSource, symbol}, updates)
    SymbolSvc->>Prisma: symbolProfile.update({where, data})
    Prisma-->>SymbolSvc: Updated Profile
    SymbolSvc-->>AdminSvc: EnhancedSymbolProfile
    AdminSvc-->>UI: Response
```

**Sources:** [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:473-565](), [apps/api/src/app/admin/admin.service.ts:542-662](), [apps/api/src/services/symbol-profile/symbol-profile.service.ts:147-183]()

---

## Scraper Configuration

For `MANUAL` data sources, administrators can configure web scrapers to fetch prices from external URLs.

### Scraper Testing Flow

The `onTestMarketData` function in the dialog triggers a test of the scraper configuration [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:629-679]().

```mermaid
sequenceDiagram
    participant Admin as GfAssetProfileDialogComponent
    participant API as AdminController
    participant ManualSvc as ManualService
    
    Admin->>API: POST /admin/market-data/:dataSource/:symbol/test
    API->>ManualSvc: test(scraperConfiguration)
    ManualSvc-->>API: { price: number }
    API-->>Admin: Result Alert
```

**Sources:** [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:629-679](), [apps/api/src/app/admin/admin.controller.ts:242-264]()

---

## Data Operations

### Asset Profile Creation

Profiles are created via `GfCreateAssetProfileDialogComponent`. It supports three modes:
1. **Auto**: Searches for a symbol via data providers [apps/client/src/app/components/admin-market-data/create-asset-profile-dialog/create-asset-profile-dialog.component.ts:119-125]().
2. **Currency**: Adds a new custom currency and triggers exchange rate gathering [apps/client/src/app/components/admin-market-data/create-asset-profile-dialog/create-asset-profile-dialog.component.ts:126-152]().
3. **Manual**: Creates a profile with a `G_` prefix for manual entry [apps/client/src/app/components/admin-market-data/create-asset-profile-dialog/create-asset-profile-dialog.component.ts:153-159]().

**Sources:** [apps/client/src/app/components/admin-market-data/create-asset-profile-dialog/create-asset-profile-dialog.component.ts:118-160](), [apps/api/src/app/admin/admin.service.ts:69-110]()

### Manual Data Gathering

Administrators can trigger various gathering jobs via `AdminController`:

| Endpoint | Method | Action |
|----------|--------|--------|
| `/admin/gather` | `POST` | Gather 7 days of data for all active assets [apps/api/src/app/admin/admin.controller.ts:85-89](). |
| `/admin/gather/max` | `POST` | Gather maximum history for all active assets [apps/api/src/app/admin/admin.controller.ts:92-116](). |
| `/admin/gather/profile-data` | `POST` | Refresh metadata for all active assets [apps/api/src/app/admin/admin.controller.ts:119-141](). |
| `/admin/gather/:dataSource/:symbol` | `POST` | Gather data for a specific symbol and range [apps/api/src/app/admin/admin.controller.ts:164-186](). |

**Sources:** [apps/api/src/app/admin/admin.controller.ts:84-210]()

### Profile Deletion

Deletion is handled by `AdminMarketDataService.deleteAssetProfile` [apps/client/src/app/components/admin-market-data/admin-market-data.service.ts:25-39]().
The system enforces strict rules before allowing deletion via `hasPermissionToDeleteAssetProfile` [apps/client/src/app/components/admin-market-data/admin-market-data.service.ts:72-89]():
- `activitiesCount` must be 0.
- `watchedByCount` must be 0.
- Asset must not be a benchmark.
- Asset must not be a root or derived currency.

**Sources:** [apps/client/src/app/components/admin-market-data/admin-market-data.service.ts:25-89](), [apps/api/src/app/admin/admin.service.ts:112-136]()

---

# Page: Data Gathering Jobs

# Data Gathering Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/activities/activities.module.ts](apps/api/src/app/activities/activities.module.ts)
- [apps/api/src/app/admin/admin.controller.ts](apps/api/src/app/admin/admin.controller.ts)
- [apps/api/src/app/admin/admin.service.ts](apps/api/src/app/admin/admin.service.ts)
- [apps/api/src/app/admin/queue/queue.controller.ts](apps/api/src/app/admin/queue/queue.controller.ts)
- [apps/api/src/app/admin/queue/queue.module.ts](apps/api/src/app/admin/queue/queue.module.ts)
- [apps/api/src/app/admin/queue/queue.service.ts](apps/api/src/app/admin/queue/queue.service.ts)
- [apps/api/src/app/app.controller.ts](apps/api/src/app/app.controller.ts)
- [apps/api/src/app/cache/cache.controller.ts](apps/api/src/app/cache/cache.controller.ts)
- [apps/api/src/app/platform/platform.controller.ts](apps/api/src/app/platform/platform.controller.ts)
- [apps/api/src/app/platform/platform.service.ts](apps/api/src/app/platform/platform.service.ts)
- [apps/api/src/events/events.module.ts](apps/api/src/events/events.module.ts)
- [apps/api/src/middlewares/bull-board-auth.middleware.ts](apps/api/src/middlewares/bull-board-auth.middleware.ts)
- [apps/api/src/services/cron/cron.module.ts](apps/api/src/services/cron/cron.module.ts)
- [apps/api/src/services/cron/cron.service.ts](apps/api/src/services/cron/cron.service.ts)
- [apps/api/src/services/queues/data-gathering/data-gathering.module.ts](apps/api/src/services/queues/data-gathering/data-gathering.module.ts)
- [apps/api/src/services/queues/data-gathering/data-gathering.processor.ts](apps/api/src/services/queues/data-gathering/data-gathering.processor.ts)
- [apps/api/src/services/queues/data-gathering/data-gathering.service.ts](apps/api/src/services/queues/data-gathering/data-gathering.service.ts)
- [apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.module.ts](apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.module.ts)
- [apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.processor.ts](apps/api/src/services/queues/portfolio-snapshot/portfolio-snapshot.processor.ts)
- [apps/api/src/services/symbol-profile/symbol-profile.service.ts](apps/api/src/services/symbol-profile/symbol-profile.service.ts)
- [apps/client/proxy.conf.json](apps/client/proxy.conf.json)
- [apps/client/src/app/components/admin-jobs/admin-jobs.component.ts](apps/client/src/app/components/admin-jobs/admin-jobs.component.ts)
- [apps/client/src/app/components/admin-jobs/admin-jobs.html](apps/client/src/app/components/admin-jobs/admin-jobs.html)
- [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts](apps/client/src/app/components/admin-market-data/admin-market-data.component.ts)
- [apps/client/src/app/components/admin-market-data/admin-market-data.html](apps/client/src/app/components/admin-market-data/admin-market-data.html)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.scss](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.scss)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html)
- [apps/client/src/app/components/admin-overview/admin-overview.component.ts](apps/client/src/app/components/admin-overview/admin-overview.component.ts)
- [apps/client/src/app/components/admin-overview/admin-overview.html](apps/client/src/app/components/admin-overview/admin-overview.html)
- [apps/client/src/app/components/admin-platform/admin-platform.component.html](apps/client/src/app/components/admin-platform/admin-platform.component.html)
- [apps/client/src/app/components/admin-platform/admin-platform.component.ts](apps/client/src/app/components/admin-platform/admin-platform.component.ts)
- [apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.component.ts](apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.component.ts)
- [apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.html](apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.html)
- [apps/client/src/app/components/admin-settings/admin-settings.component.html](apps/client/src/app/components/admin-settings/admin-settings.component.html)
- [apps/client/src/app/components/admin-settings/admin-settings.component.scss](apps/client/src/app/components/admin-settings/admin-settings.component.scss)
- [apps/client/src/app/components/admin-settings/admin-settings.component.ts](apps/client/src/app/components/admin-settings/admin-settings.component.ts)
- [apps/client/src/app/components/admin-tag/admin-tag.component.html](apps/client/src/app/components/admin-tag/admin-tag.component.html)
- [apps/client/src/app/components/admin-tag/admin-tag.component.ts](apps/client/src/app/components/admin-tag/admin-tag.component.ts)
- [apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.component.ts](apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.component.ts)
- [apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.html](apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.html)
- [libs/common/src/lib/helper.spec.ts](libs/common/src/lib/helper.spec.ts)
- [libs/common/src/lib/interfaces/admin-data.interface.ts](libs/common/src/lib/interfaces/admin-data.interface.ts)
- [libs/common/src/lib/interfaces/admin-jobs.interface.ts](libs/common/src/lib/interfaces/admin-jobs.interface.ts)
- [libs/common/src/lib/interfaces/admin-market-data.interface.ts](libs/common/src/lib/interfaces/admin-market-data.interface.ts)
- [libs/common/src/lib/interfaces/scraper-configuration.interface.ts](libs/common/src/lib/interfaces/scraper-configuration.interface.ts)

</details>



## Purpose and Scope

This document describes the background data gathering system in Ghostfolio, which handles asynchronous collection of market data and asset profile information. The system uses a queue-based architecture to schedule and process jobs that fetch historical market prices, current quotes, and asset metadata from external data providers.

For information about the data provider architecture and market data sources, see [Data Provider Architecture](5.1) and [Market Data Sources](5.2). For admin UI controls related to market data management, see [Market Data Management](7.1).

## Overview

The data gathering system operates as a background job processing system that:

1.  **Collects historical market data** - Fetches price history for assets from external data providers.
2.  **Updates asset profiles** - Gathers and refreshes metadata (name, sectors, countries, etc.) for tracked assets.
3.  **Handles bulk operations** - Processes multiple assets in parallel with priority-based scheduling.
4.  **Supports manual triggers** - Allows administrators to initiate data collection on-demand via the Admin UI.

The system is built on NestJS and uses Bull Queue (backed by Redis) to process jobs asynchronously.

**Sources:** [apps/api/src/app/admin/admin.controller.ts:60-68](), [apps/api/src/app/admin/admin.service.ts:56-67]()

## Data Gathering Job Flow

The following diagram bridges the Natural Language Space (Admin actions) to the Code Entity Space (Controllers, Services, and Queues).

### Natural Language to Code Entity Mapping: Data Gathering

```mermaid
graph TB
    subgraph "Natural Language Space"
        Admin["Admin User"]
        Action1["Triggers 'Gather Max'"]
        Action2["Triggers 'Gather Profile'"]
    end

    subgraph "Code Entity Space (API)"
        AdminController["AdminController"]
        DGS["DataGatheringService"]
        Queue["Bull Queue (Redis)"]
        Processor["DataGatheringProcessor"]
        DPS["DataProviderService"]
    end

    subgraph "Data Layer"
        Prisma["PrismaService"]
        DB[("PostgreSQL")]
    end

    Admin --> Action1
    Admin --> Action2

    Action1 -->|"POST /admin/gather/max"| AdminController
    Action2 -->|"POST /admin/gather/profile-data"| AdminController

    AdminController -->|"gatherMax()"| DGS
    AdminController -->|"addJobsToQueue()"| DGS

    DGS -->|"addJobToQueue()"| Queue
    Queue -->|"Process Job"| Processor
    Processor -->|"fetch data"| DPS
    Processor -->|"update record"| Prisma
    Prisma --> DB
```

**Sources:** [apps/api/src/app/admin/admin.controller.ts:91-141](), [apps/api/src/services/queues/data-gathering/data-gathering.service.ts:1-50](), [apps/api/src/services/queues/data-gathering/data-gathering.processor.ts:1-50]()

## Job Types and Triggers

### Job Types

The system defines specific job names and configurations for the background queue:

| Job Type | Name | Purpose |
| :--- | :--- | :--- |
| **Profile Data Job** | `GATHER_ASSET_PROFILE_PROCESS_JOB_NAME` | Fetches asset metadata (name, ISIN, sectors, countries). |
| **Historical Data Job** | `GATHER_HISTORICAL_MARKET_DATA` | Fetches historical price data for specified date ranges. |
| **Portfolio Job** | `PORTFOLIO` | Generates portfolio snapshots. |

**Sources:** [apps/api/src/app/admin/admin.controller.ts:12-14](), [apps/client/src/app/components/admin-jobs/admin-jobs.html:60-66]()

### Admin-Triggered Operations

#### 1. Gather Recent Historical Data (7 Days)
Initiated via `AdminController.gather7Days()`. It processes the last 7 days of market data for active assets.
*   **Endpoint:** `POST /admin/gather`
*   **Sources:** [apps/api/src/app/admin/admin.controller.ts:84-89]()

#### 2. Gather All Historical Data (Max)
Retrieves all active asset identifiers and queues jobs with `MEDIUM` priority.
*   **Endpoint:** `POST /admin/gather/max`
*   **Priority:** `DATA_GATHERING_QUEUE_PRIORITY_MEDIUM`
*   **Sources:** [apps/api/src/app/admin/admin.controller.ts:91-116]()

#### 3. Gather Profile Data (Bulk)
Queues metadata refresh jobs for all active assets.
*   **Endpoint:** `POST /admin/gather/profile-data`
*   **Job ID:** Generated via `getAssetProfileIdentifier({ dataSource, symbol })`.
*   **Sources:** [apps/api/src/app/admin/admin.controller.ts:118-141]()

#### 4. Gather Profile Data (Single Asset)
Triggered from the `GfAssetProfileDialogComponent`. It uses `HIGH` priority to ensure immediate processing.
*   **Endpoint:** `POST /admin/gather/profile-data/:dataSource/:symbol`
*   **Priority:** `DATA_GATHERING_QUEUE_PRIORITY_HIGH`
*   **Sources:** [apps/api/src/app/admin/admin.controller.ts:143-162](), [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:425-433]()

## Queue System Architecture

The queue system is managed by `DataGatheringService` and monitored via an admin dashboard (Bull Board).

### Queue Monitoring Interface mapping

```mermaid
graph LR
    subgraph "UI Component"
        JobsComp["GfAdminJobsComponent"]
        JobsHTML["admin-jobs.html"]
    end

    subgraph "Queue Entities"
        JobId["element.id"]
        JobType["element.name"]
        JobStatus["element.state"]
        JobPriority["element.opts.priority"]
    end

    JobsComp --> JobsHTML
    JobsHTML -->|"Displays"| JobId
    JobsHTML -->|"Maps 'GATHER_ASSET_PROFILE'"| JobType
    JobsHTML -->|"Icons for 'completed', 'failed', etc"| JobStatus
    JobsHTML -->|"Icons for HIGH, MEDIUM, LOW"| JobPriority
```

**Sources:** [apps/client/src/app/components/admin-jobs/admin-jobs.html:36-188](), [apps/client/src/app/components/admin-jobs/admin-jobs.component.ts:1-100]()

### Queue Priorities

The system uses constants to define job urgency:

| Priority | Constant | Use Case |
| :--- | :--- | :--- |
| **High** | `DATA_GATHERING_QUEUE_PRIORITY_HIGH` | Single asset updates requested by admin. |
| **Medium** | `DATA_GATHERING_QUEUE_PRIORITY_MEDIUM` | Bulk gather operations (e.g., Gather Max). |
| **Low** | `DATA_GATHERING_QUEUE_PRIORITY_LOW` | Routine background maintenance. |

**Sources:** [apps/api/src/app/admin/admin.controller.ts:10-14](), [apps/client/src/app/components/admin-jobs/admin-jobs.html:108-118]()

## Profile Data Collection

The `SymbolProfileService` is responsible for persisting the gathered data into the database.

### Profile Update Logic
When a profile job is processed, the system updates the `SymbolProfile` entity. This includes mapping sectors, countries, and scraper configurations.

```typescript
// Example of the update call in SymbolProfileService
public updateSymbolProfile(
  { dataSource, symbol }: AssetProfileIdentifier,
  { assetClass, assetSubClass, comment, countries, ... }: Prisma.SymbolProfileUpdateInput
) {
  return this.prismaService.symbolProfile.update({
    data: { assetClass, assetSubClass, ... },
    where: { dataSource_symbol: { dataSource, symbol } }
  });
}
```

**Sources:** [apps/api/src/services/symbol-profile/symbol-profile.service.ts:147-183]()

### Active Profile Identification
The `DataGatheringService` filters assets that are eligible for background updates based on the `isActive` property and whether they have associated activities.

**Sources:** [apps/api/src/app/admin/admin.controller.ts:95-96](), [apps/api/src/services/symbol-profile/symbol-profile.service.ts:38-70]()

## Admin UI Controls

### Global Settings
The `GfAdminOverviewComponent` allows global toggling of the data gathering system via the `PROPERTY_IS_DATA_GATHERING_ENABLED` property.

*   **File:** [apps/client/src/app/components/admin-overview/admin-overview.component.ts:213-218]()
*   **Template:** [apps/client/src/app/components/admin-overview/admin-overview.html:62-72]()

### Asset-Specific Controls
In the `GfAssetProfileDialogComponent`, administrators can:
1.  **Trigger Gather:** Manually start historical or profile data collection [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html:23-67]().
2.  **Toggle Activity:** Enable or disable gathering for a specific symbol using the `isActive` toggle [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html:590-598]().
3.  **Configure Scraper:** Define custom `scraperConfiguration` for `MANUAL` data sources [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:161-172]().

**Sources:** [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:126-190](), [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html:1-100]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/eslint.config.cjs](apps/api/eslint.config.cjs)
- [apps/api/src/app/auth/google.strategy.ts](apps/api/src/app/auth/google.strategy.ts)
- [apps/api/src/services/i18n/i18n.service.ts](apps/api/src/services/i18n/i18n.service.ts)
- [apps/client/eslint.config.cjs](apps/client/eslint.config.cjs)
- [apps/client/src/app/core/module-preload.service.ts](apps/client/src/app/core/module-preload.service.ts)
- [apps/client/src/locales/messages.ca.xlf](apps/client/src/locales/messages.ca.xlf)
- [apps/client/src/locales/messages.de.xlf](apps/client/src/locales/messages.de.xlf)
- [apps/client/src/locales/messages.es.xlf](apps/client/src/locales/messages.es.xlf)
- [apps/client/src/locales/messages.fr.xlf](apps/client/src/locales/messages.fr.xlf)
- [apps/client/src/locales/messages.it.xlf](apps/client/src/locales/messages.it.xlf)
- [apps/client/src/locales/messages.ko.xlf](apps/client/src/locales/messages.ko.xlf)
- [apps/client/src/locales/messages.nl.xlf](apps/client/src/locales/messages.nl.xlf)
- [apps/client/src/locales/messages.pl.xlf](apps/client/src/locales/messages.pl.xlf)
- [apps/client/src/locales/messages.pt.xlf](apps/client/src/locales/messages.pt.xlf)
- [apps/client/src/locales/messages.tr.xlf](apps/client/src/locales/messages.tr.xlf)
- [apps/client/src/locales/messages.uk.xlf](apps/client/src/locales/messages.uk.xlf)
- [apps/client/src/locales/messages.xlf](apps/client/src/locales/messages.xlf)
- [apps/client/src/locales/messages.zh.xlf](apps/client/src/locales/messages.zh.xlf)
- [eslint.config.cjs](eslint.config.cjs)
- [libs/ui/eslint.config.cjs](libs/ui/eslint.config.cjs)

</details>



This document explains Ghostfolio's internationalization (i18n) system, which enables the application to support multiple languages. The i18n functionality allows users to interact with Ghostfolio in their preferred language, enhancing accessibility and user experience across different regions.

## Overview

Ghostfolio implements internationalization through Angular's built-in i18n capabilities, using the XML Localization Interchange File Format (XLIFF) to manage translations. The system extracts translatable strings from the source code, stores them in XLF files, and provides localized content via server-side metadata injection and client-side rendering.

```mermaid
flowchart TD
    subgraph "Internationalization System"
        A["Source Code\n(English Text)"] --> B["Extraction Process"]
        B --> C["messages.xlf\n(Source File)"]
        C --> D["Translation Process"]
        D --> E["Language-Specific XLF Files\n(messages.xx.xlf)"]
        E --> F["Angular i18n Runtime"]
        F --> G["Localized UI"]
    end
```

Sources:
- [apps/client/src/locales/messages.xlf:1-4]()
- [apps/client/src/locales/messages.de.xlf:1-3]()
- [apps/client/src/locales/messages.it.xlf:1-4]()
- [apps/client/src/locales/messages.es.xlf:1-5]()

## Translation File Structure

Ghostfolio uses XLF version 1.2 files to store translations. Each language has its own translation file following the naming convention `messages.[language-code].xlf`. The source strings are in English and stored in `messages.xlf`.

### XLF File Format

```mermaid
classDiagram
    class "XLF_File" {
        version="1.2"
        xmlns="urn:oasis:names:tc:xliff:document:1.2"
    }
    class "file_Element" {
        source-language="en"
        target-language="xx"
        datatype="plaintext"
        original="ng2.template"
    }
    class "trans-unit_Element" {
        id: String
        datatype="html"
        source: String
        target: String
        context-group: ContextGroup[]
    }
    class "ContextGroup" {
        purpose="location"
        context-type="sourcefile": String
        context-type="linenumber": Number
    }
    
    "XLF_File" --> "file_Element"
    "file_Element" --> "trans-unit_Element" : "contains"
    "trans-unit_Element" --> "ContextGroup" : "has"
```

Each `trans-unit` element represents a translatable string and contains a unique identifier, the source text, and the translated text. The `context-group` provides traceability back to the specific component or template file.

**Example: Spanish Translation Mapping**
In `apps/client/src/locales/messages.es.xlf`, the string "Create Account" is mapped to "Crear una cuenta" and associated with multiple UI locations:
- `apps/client/src/app/app.component.html` [apps/client/src/locales/messages.es.xlf:9]()
- `apps/client/src/app/pages/register/register-page.html` [apps/client/src/locales/messages.es.xlf:13]()

Sources:
- [apps/client/src/locales/messages.xlf:1-5]()
- [apps/client/src/locales/messages.es.xlf:5-24]()
- [apps/client/src/locales/messages.de.xlf:4-23]()

## Supported Languages

Ghostfolio supports over 11 languages. The following table lists the core language files:

| Language Code | Language Name | Translation File |
|---------------|---------------|------------------|
| en            | English       | `messages.xlf` |
| de            | German        | `messages.de.xlf` |
| it            | Italian       | `messages.it.xlf` |
| es            | Spanish       | `messages.es.xlf` |
| nl            | Dutch         | `messages.nl.xlf` |
| fr            | French        | `messages.fr.xlf` |
| pt            | Portuguese    | `messages.pt.xlf` |
| tr            | Turkish       | `messages.tr.xlf` |
| pl            | Polish        | `messages.pl.xlf` |
| zh            | Chinese       | `messages.zh.xlf` |
| ca            | Catalan       | `messages.ca.xlf` |
| uk            | Ukrainian     | `messages.uk.xlf` |
| ko            | Korean        | `messages.ko.xlf` |

Sources:
- [apps/client/src/locales/messages.de.xlf:2]()
- [apps/client/src/locales/messages.it.xlf:3]()
- [apps/client/src/locales/messages.es.xlf:3]()
- [apps/client/src/locales/messages.nl.xlf:2]()
- [apps/client/src/locales/messages.fr.xlf:2]()
- [apps/client/src/locales/messages.pt.xlf:2]()
- [apps/client/src/locales/messages.tr.xlf:2]()
- [apps/client/src/locales/messages.pl.xlf:2]()
- [apps/client/src/locales/messages.zh.xlf:3]()
- [apps/client/src/locales/messages.ca.xlf:2]()
- [apps/client/src/locales/messages.uk.xlf:2]()

## Implementation Details

### Server-Side Metadata and i18n Service
The backend utilizes `I18nService` to handle localized strings and metadata injection. This is critical for SEO and ensuring the initial HTML payload contains the correct language context.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        Service["I18nService"]
        Strategy["GoogleStrategy"]
    end
    subgraph "Natural Language Space"
        Locale["User Locale (e.g., 'de-CH')"]
        UI["Localized Interface"]
    end
    Locale --> Service
    Service --> UI
    Strategy -- "Determines Locale" --> Service
```

The `GoogleStrategy` in the authentication layer often interacts with user profile data to determine the preferred language during OAuth flows [apps/api/src/app/auth/google.strategy.ts:1-35]().

### Localized Routing
Ghostfolio supports localized URL paths. These are defined in `libs/common/src/lib/routes/routes.ts` and mapped in the XLF files using specific IDs like `routes.about`, `routes.faq`, and `routes.pricing`.

**Example Route Translation (Turkish):**
- Source: `about` [apps/client/src/locales/messages.tr.xlf:5]()
- Target: `hakkinda` [apps/client/src/locales/messages.tr.xlf:6]()

Sources:
- [libs/common/src/lib/routes/routes.ts:176-285]()
- [apps/client/src/locales/messages.tr.xlf:4-135]()
- [apps/client/src/locales/messages.pl.xlf:4-135]()

### Code-to-Translation Mapping

The following diagram bridges the gap between the code definitions (Routes) and their localized representations in the XLIFF files.

```mermaid
sequenceDiagram
    participant R as "libs/common/src/lib/routes/routes.ts"
    participant X as "apps/client/src/locales/messages.xlf"
    participant L as "Language XLF (e.g. messages.de.xlf)"
    
    R->>X: Defines Route ID (e.g. "routes.markets")
    X->>L: Provides English Source ("markets")
    L->>L: Translates to Target ("märkte")
```

Sources:
- [libs/common/src/lib/routes/routes.ts:259-260]()
- [apps/client/src/locales/messages.xlf:81-92]()
- [apps/client/src/locales/messages.de.xlf:105-124]()

## Best Practices for Developers

1.  **Mark Strings in Templates**: Use the `i18n` attribute in Angular templates.
2.  **Provide Context**: Use the `i18n="meaning|description@@id"` syntax to help translators understand the usage [apps/client/src/locales/messages.xlf:7]().
3.  **Kebab-Case for Routes**: When translating routes, ensure the target string follows the `kebab-case` convention as noted in the XLF files [apps/client/src/locales/messages.xlf:39]().
4.  **Handle State**: Ensure the `<target>` element has the `state="translated"` attribute once a translation is verified [apps/client/src/locales/messages.es.xlf:7]().

Sources:
- [apps/client/src/locales/messages.xlf:7]()
- [apps/client/src/locales/messages.xlf:39]()
- [apps/client/src/locales/messages.es.xlf:7]()

## Conclusion

The internationalization system in Ghostfolio is a comprehensive implementation involving Angular's i18n framework, a structured XLIFF translation workflow, and backend services to manage user-specific locales. This architecture ensures that Ghostfolio remains accessible and user-friendly for a diverse global user base.

---

# Page: UI Component Library

# UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/activities/activities.controller.ts](apps/api/src/app/activities/activities.controller.ts)
- [apps/api/src/app/activities/activities.service.ts](apps/api/src/app/activities/activities.service.ts)
- [apps/api/src/app/endpoints/benchmarks/benchmarks.controller.ts](apps/api/src/app/endpoints/benchmarks/benchmarks.controller.ts)
- [apps/api/src/app/export/export.controller.ts](apps/api/src/app/export/export.controller.ts)
- [apps/api/src/app/export/export.module.ts](apps/api/src/app/export/export.module.ts)
- [apps/api/src/app/export/export.service.ts](apps/api/src/app/export/export.service.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator.ts)
- [apps/client/src/app/components/home-holdings/home-holdings.html](apps/client/src/app/components/home-holdings/home-holdings.html)
- [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts](apps/client/src/app/pages/portfolio/activities/activities-page.component.ts)
- [apps/client/src/app/pages/portfolio/activities/activities-page.html](apps/client/src/app/pages/portfolio/activities/activities-page.html)
- [libs/common/src/lib/calculation-helper.ts](libs/common/src/lib/calculation-helper.ts)
- [libs/common/src/lib/interfaces/holding-with-parents.interface.ts](libs/common/src/lib/interfaces/holding-with-parents.interface.ts)
- [libs/ui/.storybook/preview.js](libs/ui/.storybook/preview.js)
- [libs/ui/.storybook/tsconfig.json](libs/ui/.storybook/tsconfig.json)
- [libs/ui/src/lib/activities-table/activities-table.component.html](libs/ui/src/lib/activities-table/activities-table.component.html)
- [libs/ui/src/lib/activities-table/activities-table.component.ts](libs/ui/src/lib/activities-table/activities-table.component.ts)
- [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.component.ts](libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.component.ts)
- [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.html](libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.html)
- [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.scss](libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.scss)
- [libs/ui/src/lib/assistant/assistant.component.ts](libs/ui/src/lib/assistant/assistant.component.ts)
- [libs/ui/src/lib/assistant/assistant.html](libs/ui/src/lib/assistant/assistant.html)
- [libs/ui/src/lib/assistant/assistant.scss](libs/ui/src/lib/assistant/assistant.scss)
- [libs/ui/src/lib/assistant/enums/search-mode.ts](libs/ui/src/lib/assistant/enums/search-mode.ts)
- [libs/ui/src/lib/assistant/interfaces/interfaces.ts](libs/ui/src/lib/assistant/interfaces/interfaces.ts)
- [libs/ui/src/lib/fire-calculator/fire-calculator.component.stories.ts](libs/ui/src/lib/fire-calculator/fire-calculator.component.stories.ts)
- [libs/ui/src/lib/holdings-table/holdings-table.component.html](libs/ui/src/lib/holdings-table/holdings-table.component.html)
- [libs/ui/src/lib/holdings-table/holdings-table.component.ts](libs/ui/src/lib/holdings-table/holdings-table.component.ts)
- [libs/ui/src/lib/line-chart/line-chart.component.stories.ts](libs/ui/src/lib/line-chart/line-chart.component.stories.ts)
- [libs/ui/src/lib/no-transactions-info/no-transactions-info.component.stories.ts](libs/ui/src/lib/no-transactions-info/no-transactions-info.component.stories.ts)
- [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.stories.ts](libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.stories.ts)
- [libs/ui/src/lib/premium-indicator/premium-indicator.component.stories.ts](libs/ui/src/lib/premium-indicator/premium-indicator.component.stories.ts)
- [libs/ui/src/lib/services/data.service.ts](libs/ui/src/lib/services/data.service.ts)
- [libs/ui/src/lib/top-holdings/top-holdings.component.html](libs/ui/src/lib/top-holdings/top-holdings.component.html)
- [libs/ui/src/lib/top-holdings/top-holdings.component.scss](libs/ui/src/lib/top-holdings/top-holdings.component.scss)
- [libs/ui/src/lib/top-holdings/top-holdings.component.ts](libs/ui/src/lib/top-holdings/top-holdings.component.ts)
- [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts](libs/ui/src/lib/treemap-chart/treemap-chart.component.ts)
- [libs/ui/src/lib/trend-indicator/trend-indicator.component.stories.ts](libs/ui/src/lib/trend-indicator/trend-indicator.component.stories.ts)
- [prisma/migrations/20260321200654_added_index_for_type_to_order/migration.sql](prisma/migrations/20260321200654_added_index_for_type_to_order/migration.sql)

</details>



This page documents the reusable UI components in the Ghostfolio application, focusing on tables, charts, and dialogs. These components are located in the `libs/ui` directory and are used throughout both the client and public-facing pages to provide consistent, feature-rich user interfaces.

For information about the overall client architecture, see [Frontend (Client) Architecture](#2.2).

## Component Library Overview

Ghostfolio's UI component library consists of standalone Angular components that encapsulate complex functionality for data display and user interaction. The library is organized into several categories:

```mermaid
graph TB
    subgraph "UI Component Library Structure"
        ComponentLibrary["libs/ui Component Library"]
        
        ComponentLibrary --> DataDisplay["Data Display Components"]
        ComponentLibrary --> DataEntry["Data Entry & Dialogs"]
        ComponentLibrary --> Navigation["Navigation Components"]
        ComponentLibrary --> Visualization["Visualization Components"]
        
        DataDisplay --> ActivitiesTable["GfActivitiesTableComponent<br/>Transaction list with CRUD"]
        DataDisplay --> HoldingsTable["GfHoldingsTableComponent<br/>Portfolio holdings"]
        DataDisplay --> ValueComponent["GfValueComponent<br/>Formatted values"]
        
        DataEntry --> CreateActivityDialog["GfCreateOrUpdateActivityDialogComponent"]
        DataEntry --> ImportDialog["GfImportActivitiesDialogComponent"]
        
        Navigation --> HeaderComponent["GfHeaderComponent<br/>Main navigation bar"]
        Navigation --> AssistantComponent["GfAssistantComponent<br/>Filter assistant"]
        
        Visualization --> ProportionChart["GfPortfolioProportionChartComponent<br/>Doughnut charts"]
        Visualization --> TreemapChart["GfTreemapChartComponent<br/>Performance visualization"]
        Visualization --> WorldMapChart["GfWorldMapChartComponent<br/>Geographic visualization"]
    end
```

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:78-104](), [libs/ui/src/lib/holdings-table/holdings-table.component.ts:29-45](), [libs/ui/src/lib/assistant/assistant.component.ts:69-87]()

## Activities Table Component

The `GfActivitiesTableComponent` is a comprehensive data table for displaying and managing portfolio activities (transactions). It is used extensively in the Activities page and other contexts where transaction data needs to be displayed and manipulated.

```mermaid
graph TB
    subgraph "GfActivitiesTableComponent Architecture"
        Component["GfActivitiesTableComponent<br/>libs/ui/src/lib/activities-table"]
        
        Component --> DataSource["MatTableDataSource&lt;Activity&gt;<br/>input.required&lt;dataSource&gt;"]
        Component --> Permissions["Permission Inputs"]
        Component --> Actions["User Actions"]
        Component --> Display["Display Features"]
        
        Permissions --> CreatePermission["@Input() hasPermissionToCreateActivity"]
        Permissions --> DeletePermission["@Input() hasPermissionToDeleteActivity"]
        Permissions --> ExportPermission["@Input() hasPermissionToExportActivities"]
        
        Actions --> ActivityClicked["@Output() activityClicked"]
        Actions --> ActivityDeleted["@Output() activityDeleted"]
        Actions --> ActivityToUpdate["@Output() activityToUpdate"]
        Actions --> Import["@Output() import"]
        Actions --> Export["@Output() export"]
        
        Display --> Columns["displayedColumns (computed)"]
        Display --> Selection["SelectionModel&lt;Activity&gt;"]
        Display --> Pagination["MatPaginator"]
        Display --> Sorting["MatSort"]
        
        Columns --> IconCol["icon"]
        Columns --> NameCol["nameWithSymbol"]
        Columns --> TypeCol["type"]
        Columns --> DateCol["date"]
        Columns --> QuantityCol["quantity"]
        Columns --> ValueCol["value, currency"]
        Columns --> AccountCol["account"]
        Columns --> ActionsCol["actions menu"]
    end
```

### Key Features

The Activities Table provides the following functionality:

1. **Column Display:** Configurable columns including icon, name, type, date, quantity, unit price, fee, value, currency, account, and actions.
2. **Sorting:** Server-side sorting on type, date, quantity, unit price, and fee columns [libs/ui/src/lib/activities-table/activities-table.component.html:101-109]().
3. **Pagination:** Server-side pagination with configurable page size via `MatPaginator` [libs/ui/src/lib/activities-table/activities-table.component.ts:137]().
4. **Selection:** Row selection with checkbox support for bulk operations [libs/ui/src/lib/activities-table/activities-table.component.ts:144]().
5. **CRUD Operations:** View, edit, clone, and delete individual activities [libs/ui/src/lib/activities-table/activities-table.component.ts:123-135]().
6. **Bulk Operations:** Export activities, delete multiple activities, export drafts as ICS [libs/ui/src/lib/activities-table/activities-table.component.html:45-95]().
7. **Draft Indication:** Visual badge for draft activities (future transactions) [libs/ui/src/lib/activities-table/activities-table.component.html:167-169]().
8. **Error Display:** Shows import errors with tooltip messages using `alert-circle-outline` [libs/ui/src/lib/activities-table/activities-table.component.html:136-145]().

For details, see [Activities Table Component](#9.1).

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:105-223](), [libs/ui/src/lib/activities-table/activities-table.component.html:1-213](), [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:137-171]()

## Chart Components

Ghostfolio uses several chart components for portfolio visualization, built on top of Chart.js with custom styling and theming support.

### Treemap Chart

The `GfTreemapChartComponent` visualizes portfolio performance using a treemap where box size represents allocation and color represents performance.

- **Performance Calculation:** Uses `getAnnualizedPerformancePercent` to determine the color intensity [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:171-181]().
- **Color Logic:** Performance is color-coded using `OpenColor` (green for positive, red for negative) with varying shades based on the range of performance [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:89-160]().
- **Interactivity:** Emits `treemapChartClicked` with `AssetProfileIdentifier` when a segment is selected [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:63]().

### Holdings Table

The `GfHoldingsTableComponent` displays current portfolio positions with allocation and performance metrics.

- **Reactive Data:** Uses Angular `effect` to update `MatTableDataSource` data when the `holdings` input changes [libs/ui/src/lib/holdings-table/holdings-table.component.ts:92-94]().
- **Column Management:** `displayedColumns` are computed based on user permissions for quantities and values [libs/ui/src/lib/holdings-table/holdings-table.component.ts:61-80]().

For details, see [Chart Components](#9.2).

**Sources:** [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:53-72](), [libs/ui/src/lib/holdings-table/holdings-table.component.ts:46-124](), [apps/client/src/app/components/home-holdings/home-holdings.html:35-52]()

## Header and Navigation

The navigation structure is managed by the `GfHeaderComponent`, which includes the main menu and the `GfAssistantComponent`.

### Assistant Component

The `GfAssistantComponent` acts as a global search and filter interface.

```mermaid
graph LR
    subgraph "Assistant Search Flow"
        Input["Search Input<br/>searchFormControl"] --> Search["Search Logic<br/>switchMap"]
        Search --> Results["SearchResults"]
        
        Results --> QuickLinks["Quick Links"]
        Results --> Accounts["Accounts"]
        Results --> Holdings["Holdings"]
        Results --> AssetProfiles["Asset Profiles (Admin)"]
    end
```

- **Global Search:** Searches across accounts, holdings, and asset profiles using `Fuse` [libs/ui/src/lib/assistant/assistant.component.ts:36]().
- **Portfolio Filtering:** Includes `GfPortfolioFilterFormComponent` to manage account, asset class, and tag filters [libs/ui/src/lib/assistant/assistant.component.ts:117-124]().
- **Date Range:** Provides a `dateRangeFormControl` for global portfolio timeframes [libs/ui/src/lib/assistant/assistant.component.ts:106]().

For details, see [Header and Navigation](#9.3).

**Sources:** [libs/ui/src/lib/assistant/assistant.component.ts:88-132](), [libs/ui/src/lib/assistant/assistant.html:6-165]()

## Data Export and Utilities

Ghostfolio provides robust data export capabilities via the `ExportService`.

- **Export Scope:** Supports exporting accounts, activities, custom asset profiles (including market data), and tags [apps/api/src/app/export/export.service.ts:168-254]().
- **Market Data:** For custom asset profiles, it fetches historical market price items to include in the export [apps/api/src/app/export/export.service.ts:133-148]().
- **ICS Service:** The `IcsService` is used in the frontend to export draft activities as calendar events [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:276-286]().

**Sources:** [apps/api/src/app/export/export.service.ts:25-37](), [apps/api/src/app/export/export.controller.ts:34-61](), [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:1-15]()

## UI Best Practices

1. **Permission Gating:** UI components strictly respect permissions (e.g., `hasPermissionToCreateActivity`) passed down from parent pages [apps/client/src/app/pages/portfolio/activities/activities-page.html:9-13]().
2. **Skeleton Loading:** Use `NgxSkeletonLoaderModule` to provide visual feedback during data fetching [libs/ui/src/lib/holdings-table/holdings-table.component.html:198-207]().
3. **Responsive Design:** Components adapt based on `deviceType` (mobile vs desktop) [libs/ui/src/lib/activities-table/activities-table.component.ts:107]().
4. **Standalone Components:** Most UI components are defined as `standalone: true` for modularity and easier testing.

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:78-80](), [libs/ui/src/lib/holdings-table/holdings-table.component.ts:29-31]()

---

# Page: Activities Table Component

# Activities Table Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/activities/activities.controller.ts](apps/api/src/app/activities/activities.controller.ts)
- [apps/api/src/app/activities/activities.service.ts](apps/api/src/app/activities/activities.service.ts)
- [apps/api/src/app/export/export.controller.ts](apps/api/src/app/export/export.controller.ts)
- [apps/api/src/app/export/export.module.ts](apps/api/src/app/export/export.module.ts)
- [apps/api/src/app/export/export.service.ts](apps/api/src/app/export/export.service.ts)
- [apps/client/src/app/components/admin-overview/admin-overview.scss](apps/client/src/app/components/admin-overview/admin-overview.scss)
- [apps/client/src/app/components/admin-users/admin-users.scss](apps/client/src/app/components/admin-users/admin-users.scss)
- [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts](apps/client/src/app/pages/portfolio/activities/activities-page.component.ts)
- [apps/client/src/app/pages/portfolio/activities/activities-page.html](apps/client/src/app/pages/portfolio/activities/activities-page.html)
- [apps/client/src/styles/table.scss](apps/client/src/styles/table.scss)
- [libs/common/src/lib/interfaces/lookup-item.interface.ts](libs/common/src/lib/interfaces/lookup-item.interface.ts)
- [libs/ui/src/lib/activities-filter/activities-filter.component.html](libs/ui/src/lib/activities-filter/activities-filter.component.html)
- [libs/ui/src/lib/activities-filter/activities-filter.component.scss](libs/ui/src/lib/activities-filter/activities-filter.component.scss)
- [libs/ui/src/lib/activities-filter/activities-filter.component.ts](libs/ui/src/lib/activities-filter/activities-filter.component.ts)
- [libs/ui/src/lib/activities-table/activities-table.component.html](libs/ui/src/lib/activities-table/activities-table.component.html)
- [libs/ui/src/lib/activities-table/activities-table.component.scss](libs/ui/src/lib/activities-table/activities-table.component.scss)
- [libs/ui/src/lib/activities-table/activities-table.component.ts](libs/ui/src/lib/activities-table/activities-table.component.ts)
- [libs/ui/src/lib/activity-type/activity-type.component.html](libs/ui/src/lib/activity-type/activity-type.component.html)
- [libs/ui/src/lib/activity-type/activity-type.component.scss](libs/ui/src/lib/activity-type/activity-type.component.scss)
- [libs/ui/src/lib/activity-type/activity-type.component.ts](libs/ui/src/lib/activity-type/activity-type.component.ts)
- [libs/ui/src/lib/activity-type/index.ts](libs/ui/src/lib/activity-type/index.ts)
- [libs/ui/src/lib/currency-selector/currency-selector.component.html](libs/ui/src/lib/currency-selector/currency-selector.component.html)
- [libs/ui/src/lib/currency-selector/currency-selector.component.ts](libs/ui/src/lib/currency-selector/currency-selector.component.ts)
- [libs/ui/src/lib/holdings-table/holdings-table.component.scss](libs/ui/src/lib/holdings-table/holdings-table.component.scss)
- [libs/ui/src/lib/services/data.service.ts](libs/ui/src/lib/services/data.service.ts)
- [libs/ui/src/lib/symbol-autocomplete/symbol-autocomplete.component.html](libs/ui/src/lib/symbol-autocomplete/symbol-autocomplete.component.html)
- [libs/ui/src/lib/symbol-autocomplete/symbol-autocomplete.component.ts](libs/ui/src/lib/symbol-autocomplete/symbol-autocomplete.component.ts)
- [prisma/migrations/20260321200654_added_index_for_type_to_order/migration.sql](prisma/migrations/20260321200654_added_index_for_type_to_order/migration.sql)

</details>



## Purpose and Scope

The `GfActivitiesTableComponent` is a reusable Angular UI component that displays and manages financial activities (transactions/orders) in a tabular format. This component provides comprehensive functionality for viewing, sorting, filtering, selecting, importing, exporting, and performing CRUD operations on activities.

This document covers the technical implementation of the Activities Table Component itself. For information about the overall portfolio management system, see [Portfolio Management](). For details about activity creation and editing, see [Activities and Transactions]().

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:78-104](), [libs/ui/src/lib/activities-table/activities-table.component.html:100-109]()

## Component Overview

The `GfActivitiesTableComponent` is located at `libs/ui/src/lib/activities-table/` and serves as a presentation component that delegates business logic to parent components. It implements the `OnInit` and `AfterViewInit` lifecycle hooks.

### Key Characteristics

| Characteristic | Value |
|---------------|-------|
| **Selector** | `gf-activities-table` |
| **Change Detection** | `ChangeDetectionStrategy.OnPush` |
| **Primary Data Structure** | `MatTableDataSource<Activity>` |
| **Default Page Size** | `DEFAULT_PAGE_SIZE` (from `@ghostfolio/common/config`) |
| **Selection Model** | `SelectionModel<Activity>` with multi-select support |

The component is designed to be framework-agnostic at the business logic level, relying on its parent to handle data fetching and state management.

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:78-105](), [libs/ui/src/lib/activities-table/activities-table.component.ts:116-121](), [libs/ui/src/lib/activities-table/activities-table.component.ts:144-149]()

## Component Architecture

```mermaid
graph TB
    subgraph "GfActivitiesTableComponent"
        Template["activities-table.component.html"]
        Component["activities-table.component.ts"]
        
        subgraph "Component Properties"
            Inputs["@Input Properties<br/>- dataSource: input.required<br/>- pageSize, pageIndex<br/>- sortColumn, sortDirection<br/>- hasPermission* flags<br/>- showActions, showCheckbox"]
            Outputs["@Output Events<br/>- activityClicked<br/>- activityDeleted<br/>- activitiesDeleted<br/>- export, import<br/>- pageChanged, sortChanged<br/>- selectedActivities"]
            ViewChildren["@ViewChild References<br/>- paginator: MatPaginator<br/>- sort: MatSort"]
        end
        
        subgraph "State Management"
            SelectionModel["selectedRows: SelectionModel<Activity>"]
            LoadingState["isLoading: computed"]
            ErrorState["hasErrors: boolean"]
        end
        
        subgraph "UI Dependencies"
            MatTable["MatTableModule"]
            MatPaginator2["MatPaginatorModule"]
            MatSort2["MatSortModule"]
            MatCheckbox["MatCheckboxModule"]
            MatMenu["MatMenuModule"]
        end
        
        subgraph "Child Components"
            ActivityType["GfActivityTypeComponent"]
            EntityLogo["GfEntityLogoComponent"]
            ValueComp["GfValueComponent"]
            NoTransactions["GfNoTransactionsInfoComponent"]
        end
    end
    
    subgraph "Parent Component"
        ActivitiesPage["GfActivitiesPageComponent"]
        DataService["DataService"]
    end
    
    NotificationService["NotificationService"]
    
    ActivitiesPage -->|"Provides dataSource"| Component
    ActivitiesPage -->|"Handles events"| Component
    DataService -->|"Fetches activities"| ActivitiesPage
    
    Component -->|"Uses"| SelectionModel
    Component -->|"Injects"| NotificationService
    Template -->|"Renders"| MatTable
    Template -->|"Displays"| ActivityType
    Template -->|"Displays"| EntityLogo
    Template -->|"Displays"| ValueComp
```

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:105-152](), [libs/ui/src/lib/activities-table/activities-table.component.ts:194-196](), [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:43-56]()

## Data Flow

The Activities Table Component follows a unidirectional data flow pattern where data flows down from parent to component via `@Input` and Angular `input` signals, and events flow up via `@Output` event emitters.

```mermaid
sequenceDiagram
    participant User
    participant ActivitiesPage as "GfActivitiesPageComponent"
    participant ActivitiesTable as "GfActivitiesTableComponent"
    participant DataService
    participant Backend as "Backend API"
    
    User->>ActivitiesPage: "Navigate to Activities"
    ActivitiesPage->>DataService: "fetchActivities({filters, skip, take, sort})"
    DataService->>Backend: "GET /api/v1/activities"
    Backend-->>DataService: "{activities, count}"
    DataService-->>ActivitiesPage: "Activities data"
    ActivitiesPage->>ActivitiesTable: "[dataSource] = new MatTableDataSource(activities)"
    ActivitiesTable-->>User: "Display activities table"
    
    User->>ActivitiesTable: "Sort by column"
    ActivitiesTable->>ActivitiesPage: "(sortChanged) emit Sort"
    ActivitiesPage->>DataService: "fetchActivities() with new sort"
    DataService-->>ActivitiesPage: "Sorted activities"
    ActivitiesPage->>ActivitiesTable: "[dataSource] = updated data"
    
    User->>ActivitiesTable: "Click pagination"
    ActivitiesTable->>ActivitiesPage: "(pageChanged) emit PageEvent"
    ActivitiesPage->>DataService: "fetchActivities() with new skip"
    DataService-->>ActivitiesPage: "Paginated activities"
    ActivitiesPage->>ActivitiesTable: "[dataSource] = updated data"
```

**Sources:** [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:137-171](), [libs/ui/src/lib/activities-table/activities-table.component.ts:123-136](), [libs/ui/src/lib/services/data.service.ts:211-263]()

## Table Structure and Columns

The table is implemented using Angular Material's `mat-table` directive with sorting and pagination capabilities. Columns are conditionally displayed based on component inputs and responsive breakpoints.

### Column Configuration

The component defines a `displayedColumns` computed signal that is dynamically adjusted based on configuration inputs:

```mermaid
graph LR
    subgraph "Column Definitions"
        Select["select<br/>(checkbox)"]
        ImportStatus["importStatus<br/>(error icon)"]
        Icon["icon<br/>(logo)"]
        Name["nameWithSymbol<br/>(name + symbol)"]
        Type["type<br/>(activity type)"]
        Date["date<br/>(sortable)"]
        Quantity["quantity"]
        UnitPrice["unitPrice"]
        Fee["fee"]
        Value["value"]
        Currency["currency"]
        ValueBase["valueInBaseCurrency"]
        Account["account<br/>(conditional)"]
        Comment["comment"]
        Actions["actions<br/>(sticky)"]
    end
    
    Select --> ImportStatus
    ImportStatus --> Icon
    Icon --> Name
    Name --> Type
    Type --> Date
    Date --> Quantity
    Quantity --> UnitPrice
    UnitPrice --> Fee
    Fee --> Value
    Value --> Currency
    Currency --> ValueBase
    ValueBase --> Account
    Account --> Comment
    Comment --> Actions
```

**Conditional Column Display Logic:**

| Column | Display Condition |
|--------|------------------|
| `select`, `importStatus` | `showCheckbox() === true` |
| `nameWithSymbol` | `showNameColumn() === true` |
| `account` | `showAccountColumn() === true` |

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:154-192](), [libs/ui/src/lib/activities-table/activities-table.component.html:101-110]()

### Sticky Columns

The table uses Material's sticky positioning for optimal usability:

- **Sticky Left:** `select` column ([line 110]()) and `icon` column ([line 148]())
- **Sticky Right:** `actions` column (defined in template)

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.html:110](), [libs/ui/src/lib/activities-table/activities-table.component.html:148]()

## Selection Model

The component implements a multi-select checkbox pattern using Angular CDK's `SelectionModel`.

### Selection Implementation

The `SelectionModel` is initialized with multi-select enabled:

```typescript
public selectedRows = new SelectionModel<Activity>(true, []);
```

**Key Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `toggleAllRows()` | Selects/deselects all rows | [libs/ui/src/lib/activities-table/activities-table.component.ts:400-410]() |
| `areAllRowsSelected()` | Checks if all rows are selected | [libs/ui/src/lib/activities-table/activities-table.component.ts:282-286]() |
| `selectedRows.toggle(element)` | Toggles individual row selection | [libs/ui/src/lib/activities-table/activities-table.component.html:127]() |

**Error Handling:** Rows with errors cannot be selected. The checkbox is disabled when `element.error` exists.

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:144](), [libs/ui/src/lib/activities-table/activities-table.component.html:112-130]()

## Import/Export Features

The Activities Table Component provides comprehensive import/export functionality for activities data.

### Export Operations

```mermaid
graph TB
    User["User Action"]
    
    User -->|"Click Export Activities"| ExportAll["onExport()"]
    User -->|"Click Export Drafts as ICS"| ExportDrafts["onExportDrafts()"]
    
    ExportAll -->|"emit export event"| Parent1["Parent: onExport()"]
    ExportDrafts -->|"emit exportDrafts<br/>with activity IDs"| Parent2["Parent: onExportDrafts()"]
    
    Parent1 --> DataService1["DataService.fetchExport()"]
    Parent2 --> IcsService["IcsService.transformActivitiesToIcsContent()"]
```

**Export Features:**

| Feature | Component Method | Parent Handler |
|---------|-----------------|----------------|
| Export All Activities | `onExport()` | `onExport()` |
| Export All Drafts | `onExportDrafts()` | `onExportDrafts(activityIds)` |

**Draft Detection:** The component tracks `hasDrafts` by filtering `dataSource().data` for activities where `isDraft === true`.

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:358-376](), [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:206-248]()

### Import Operations

The component provides two import entry points:

1. **Import Activities** (`onImport()`): Opens a dialog for importing activities.
2. **Import Dividends** (`onImportDividends()`): Specialized dialog for importing dividend data.

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:378-384](), [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:250-301]()

## CRUD Operations

The Activities Table Component emits events for all CRUD operations, delegating actual API calls to the parent component.

### Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant Table as "GfActivitiesTableComponent"
    participant Parent as "GfActivitiesPageComponent"
    participant DataService
    participant API as "Backend API"
    
    rect rgb(240, 240, 240)
        note over User,API: Update Operation
        User->>Table: "Click Edit from row menu"
        Table->>Parent: "(activityToUpdate) emit activity"
        Parent->>DataService: "putOrder(activity)"
        DataService->>API: "PUT /api/v1/activities/{id}"
    end
    
    rect rgb(240, 240, 240)
        note over User,API: Delete Operation
        User->>Table: "Click Delete"
        Table->>Table: "NotificationService.confirm()"
        Table->>Parent: "(activityDeleted) emit activityId"
        Parent->>DataService: "deleteActivity(id)"
    end
```

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:331-356](), [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:355-403]()

## Permissions and Access Control

The component implements a comprehensive permission system that controls UI visibility and operation availability.

### Permission Inputs

| Input Property | Controls |
|----------------|----------|
| `hasPermissionToCreateActivity` | Import button visibility |
| `hasPermissionToDeleteActivity` | Delete menu item enablement |
| `hasPermissionToExportActivities` | Export menu items visibility |
| `hasPermissionToOpenDetails` | Ability to click rows to view holding details |

### Activity Click Logic

The `canClickActivity()` method determines whether a row can be clicked to view details based on activity type and exclusion status.

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:109-113](), [libs/ui/src/lib/activities-table/activities-table.component.ts:288-304]()

## Integration with Activities Page

The `GfActivitiesPageComponent` serves as the container component that manages state and orchestrates interactions.

### Parent Component Responsibilities

- **Data Fetching:** Calls `DataService.fetchActivities()` with filters, pagination, and sorting.
- **Dialog Management:** Opens `GfCreateOrUpdateActivityDialogComponent` and `GfImportActivitiesDialogComponent`.
- **Navigation:** Handles query parameters for deep-linking into create/edit dialogs.

**Sources:** [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:83-109](), [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:137-171]()

---

# Page: Chart Components

# Chart Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/endpoints/benchmarks/benchmarks.controller.ts](apps/api/src/app/endpoints/benchmarks/benchmarks.controller.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator.ts)
- [apps/api/src/app/portfolio/portfolio.controller.ts](apps/api/src/app/portfolio/portfolio.controller.ts)
- [apps/api/src/app/portfolio/portfolio.service.ts](apps/api/src/app/portfolio/portfolio.service.ts)
- [apps/client/src/app/components/benchmark-comparator/benchmark-comparator.component.html](apps/client/src/app/components/benchmark-comparator/benchmark-comparator.component.html)
- [apps/client/src/app/components/benchmark-comparator/benchmark-comparator.component.ts](apps/client/src/app/components/benchmark-comparator/benchmark-comparator.component.ts)
- [apps/client/src/app/components/fear-and-greed-index/fear-and-greed-index.component.ts](apps/client/src/app/components/fear-and-greed-index/fear-and-greed-index.component.ts)
- [apps/client/src/app/components/home-holdings/home-holdings.html](apps/client/src/app/components/home-holdings/home-holdings.html)
- [apps/client/src/app/components/home-market/home-market.component.ts](apps/client/src/app/components/home-market/home-market.component.ts)
- [apps/client/src/app/components/home-market/home-market.html](apps/client/src/app/components/home-market/home-market.html)
- [apps/client/src/app/components/investment-chart/investment-chart.component.ts](apps/client/src/app/components/investment-chart/investment-chart.component.ts)
- [apps/client/src/app/components/markets/markets.component.ts](apps/client/src/app/components/markets/markets.component.ts)
- [apps/client/src/app/components/markets/markets.html](apps/client/src/app/components/markets/markets.html)
- [apps/client/src/app/pages/home/home-page.routes.ts](apps/client/src/app/pages/home/home-page.routes.ts)
- [apps/client/src/app/pages/i18n/i18n-page.component.ts](apps/client/src/app/pages/i18n/i18n-page.component.ts)
- [apps/client/src/app/pages/markets/markets-page.component.ts](apps/client/src/app/pages/markets/markets-page.component.ts)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts](apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.html](apps/client/src/app/pages/portfolio/allocations/allocations-page.html)
- [apps/client/src/app/pages/portfolio/analysis/analysis-page.component.ts](apps/client/src/app/pages/portfolio/analysis/analysis-page.component.ts)
- [apps/client/src/app/pages/portfolio/analysis/analysis-page.html](apps/client/src/app/pages/portfolio/analysis/analysis-page.html)
- [apps/client/src/app/pages/public/public-page.html](apps/client/src/app/pages/public/public-page.html)
- [libs/common/src/lib/calculation-helper.ts](libs/common/src/lib/calculation-helper.ts)
- [libs/common/src/lib/chart-helper.ts](libs/common/src/lib/chart-helper.ts)
- [libs/common/src/lib/interfaces/benchmark.interface.ts](libs/common/src/lib/interfaces/benchmark.interface.ts)
- [libs/common/src/lib/interfaces/holding-with-parents.interface.ts](libs/common/src/lib/interfaces/holding-with-parents.interface.ts)
- [libs/common/src/lib/interfaces/index.ts](libs/common/src/lib/interfaces/index.ts)
- [libs/ui/.storybook/preview.js](libs/ui/.storybook/preview.js)
- [libs/ui/.storybook/tsconfig.json](libs/ui/.storybook/tsconfig.json)
- [libs/ui/src/lib/benchmark/benchmark-detail-dialog/interfaces/interfaces.ts](libs/ui/src/lib/benchmark/benchmark-detail-dialog/interfaces/interfaces.ts)
- [libs/ui/src/lib/benchmark/benchmark.component.html](libs/ui/src/lib/benchmark/benchmark.component.html)
- [libs/ui/src/lib/benchmark/benchmark.component.ts](libs/ui/src/lib/benchmark/benchmark.component.ts)
- [libs/ui/src/lib/fire-calculator/fire-calculator.component.stories.ts](libs/ui/src/lib/fire-calculator/fire-calculator.component.stories.ts)
- [libs/ui/src/lib/holdings-table/holdings-table.component.html](libs/ui/src/lib/holdings-table/holdings-table.component.html)
- [libs/ui/src/lib/holdings-table/holdings-table.component.ts](libs/ui/src/lib/holdings-table/holdings-table.component.ts)
- [libs/ui/src/lib/line-chart/line-chart.component.stories.ts](libs/ui/src/lib/line-chart/line-chart.component.stories.ts)
- [libs/ui/src/lib/line-chart/line-chart.component.ts](libs/ui/src/lib/line-chart/line-chart.component.ts)
- [libs/ui/src/lib/no-transactions-info/no-transactions-info.component.stories.ts](libs/ui/src/lib/no-transactions-info/no-transactions-info.component.stories.ts)
- [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.stories.ts](libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.stories.ts)
- [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts](libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts)
- [libs/ui/src/lib/premium-indicator/premium-indicator.component.stories.ts](libs/ui/src/lib/premium-indicator/premium-indicator.component.stories.ts)
- [libs/ui/src/lib/top-holdings/top-holdings.component.html](libs/ui/src/lib/top-holdings/top-holdings.component.html)
- [libs/ui/src/lib/top-holdings/top-holdings.component.scss](libs/ui/src/lib/top-holdings/top-holdings.component.scss)
- [libs/ui/src/lib/top-holdings/top-holdings.component.ts](libs/ui/src/lib/top-holdings/top-holdings.component.ts)
- [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts](libs/ui/src/lib/treemap-chart/treemap-chart.component.ts)
- [libs/ui/src/lib/trend-indicator/trend-indicator.component.stories.ts](libs/ui/src/lib/trend-indicator/trend-indicator.component.stories.ts)

</details>



## Purpose and Scope

This document describes the chart components used throughout Ghostfolio to visualize portfolio data. It covers the `GfPortfolioProportionChartComponent` (doughnut chart), `GfWorldMapChartComponent` (geographical visualization), `GfInvestmentChartComponent` (line/bar performance), `GfTreemapChartComponent` (hierarchical performance), and their integration patterns with parent pages.

---

## Overview

Ghostfolio uses a set of reusable chart components to visualize portfolio allocations and performance across multiple dimensions. These charts appear primarily on the **Allocations Page** (`GfAllocationsPageComponent`), **Analysis Page** (`GfAnalysisPageComponent`), and **Public Portfolio Page** (`GfPublicPageComponent`).

The chart components are built using:
- **Chart.js** library for rendering doughnut, bar, and line charts [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:24-33]().
- **chartjs-chart-treemap** for hierarchical performance visualizations [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:31]().
- **chartjs-plugin-datalabels** for label overlays [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:34]().
- **Open-color** palette for consistent color schemes [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:38]().

**Sources:** [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:1-64](), [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:46-60]()

---

## Portfolio Proportion Chart Component

### Component Architecture

The `GfPortfolioProportionChartComponent` is a doughnut chart component that displays proportional breakdowns of portfolio data. It supports single-level and two-level hierarchical visualizations (outer and inner rings).

```mermaid
graph TB
    subgraph "GfPortfolioProportionChartComponent (UI Component Space)"
        Init["ngAfterViewInit()"]
        Change["ngOnChanges()"]
        Initialize["initialize()"]
        ChartInstance["Chart<'doughnut'>"]
    end
    
    subgraph "Data Transformation (Code Entity Space)"
        InputData["@Input() data"]
        Keys["@Input() keys: string[]"]
        Aggregation["Key-Based Aggregation Logic"]
        Sort["Sort & Limit (maxItems)"]
        ColorMap["Color Assignment (OpenColor)"]
    end
    
    subgraph "Output Events"
        Click["proportionChartClicked.emit()"]
    end
    
    InputData --> Change
    Keys --> Initialize
    Change --> Initialize
    Init --> Initialize
    Initialize --> Aggregation
    Aggregation --> Sort
    Sort --> ColorMap
    ColorMap --> ChartInstance
    ChartInstance -- "User Interaction" --> Click
```

**Sources:** [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:64-116]()

### Data Transformation Logic

The component performs several data transformations in the `initialize()` method:

1.  **Key-Based Aggregation**: When `keys` are provided (e.g., `['assetClassLabel', 'assetSubClassLabel']`), the component aggregates data by those properties to create hierarchical rings [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:132-191]().
2.  **Percentage Normalization**: If `isInPercentage` is true, it ensures the total adds to 100%, allocating the remainder to `UNKNOWN_KEY` if necessary [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:201-223]().
3.  **Limiting and Sorting**: Items are sorted by value descending. If `maxItems` is exceeded, remaining items are grouped into an `OTHER` category [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:225-255]().

**Sources:** [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:117-255]()

---

## Investment Chart Component

The `GfInvestmentChartComponent` visualizes portfolio value evolution and benchmark comparisons using a combination of line and bar charts.

### Key Features
- **Performance vs. Benchmark**: Overlays portfolio value (line) with benchmark/investment data (bar or line) [apps/client/src/app/components/investment-chart/investment-chart.component.ts:110-158]().
- **Future Projection**: Uses dashed lines to indicate data points in the future relative to the current date [apps/client/src/app/components/investment-chart/investment-chart.component.ts:126-133]().
- **Savings Rate Annotation**: Displays a horizontal line representing the user's savings rate using `chartjs-plugin-annotation` [apps/client/src/app/components/investment-chart/investment-chart.component.ts:192-215]().

**Sources:** [apps/client/src/app/components/investment-chart/investment-chart.component.ts:57-215]()

---

## Treemap Chart Component

The `GfTreemapChartComponent` provides a hierarchical view of portfolio holdings where the size of the rectangle represents the position value and the color represents performance.

### Performance Coloring Logic
Colors are assigned based on annualized net performance percent [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:165-181]():
- **Positive Performance**: Shades of green from `OpenColor` [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:101-129]().
- **Negative Performance**: Shades of red from `OpenColor` [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:130-159]().
- **Neutral/Zero**: Gray [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:94-99]().

**Sources:** [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:53-160]()

---

## Chart Data Flow Architecture

This diagram bridges the frontend component layer with the data structures provided by the API.

```mermaid
graph LR
    subgraph "API Data (PortfolioService)"
        Details["PortfolioDetails"]
        Holdings["PortfolioPosition[]"]
        Summary["PortfolioSummary"]
    end

    subgraph "Allocations Page (Controller Space)"
        Page["GfAllocationsPageComponent"]
        InitData["initializeAllocationsData()"]
    end

    subgraph "Chart Components (UI Entity Space)"
        PropChart["GfPortfolioProportionChartComponent"]
        WorldMap["GfWorldMapChartComponent"]
        TreeMap["GfTreemapChartComponent"]
        InvestChart["GfInvestmentChartComponent"]
    end

    Details --> Page
    Page --> InitData
    InitData -- "Aggregated by Sector/Continent" --> PropChart
    InitData -- "Aggregated by Country ISO" --> WorldMap
    Holdings -- "Direct Position Data" --> TreeMap
    Summary -- "Performance History" --> InvestChart
```

**Sources:** [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:170-182](), [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:308-558]()

---

## Integration Patterns

### Allocations Page Data Preparation
The `GfAllocationsPageComponent` aggregates raw `PortfolioPosition` data into specific structures required by each chart:
- **Countries/Continents**: Aggregated using weighted values for ETFs that hold assets across multiple regions [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:357-407]().
- **Sectors**: Summed by sector name [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:431-458]().
- **Top Holdings**: Aggregated by security name across all accounts and platforms [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:409-430]().

**Sources:** [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:308-558]()

### Interaction and Navigation
Charts emit events when slices or elements are clicked, allowing for drill-down navigation:
- `onSymbolChartClicked`: Navigates to the holding detail view using query parameters `dataSource` and `symbol` [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:199-205]().
- `onAccountChartClicked`: Navigates to the account detail view using `accountId` [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:191-197]().

**Sources:** [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts:189-205]()

---

## Technical Configuration Summary

| Component | Chart Type | Library | Key Inputs |
| :--- | :--- | :--- | :--- |
| `GfPortfolioProportionChartComponent` | `doughnut` | `chart.js` | `data`, `keys`, `maxItems` |
| `GfInvestmentChartComponent` | `bar` / `line` | `chart.js` | `historicalDataItems`, `benchmarkDataItems` |
| `GfTreemapChartComponent` | `treemap` | `chartjs-chart-treemap` | `holdings`, `dateRange` |
| `GfWorldMapChartComponent` | SVG Map | Custom | `countries`, `format` |

**Sources:** [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:64-81](), [apps/client/src/app/components/investment-chart/investment-chart.component.ts:57-67](), [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:53-61]()

---

# Page: Header and Navigation

# Header and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/client/src/app/app.component.html](apps/client/src/app/app.component.html)
- [apps/client/src/app/app.component.ts](apps/client/src/app/app.component.ts)
- [apps/client/src/app/components/header/header.component.html](apps/client/src/app/components/header/header.component.html)
- [apps/client/src/app/components/header/header.component.scss](apps/client/src/app/components/header/header.component.scss)
- [apps/client/src/app/components/header/header.component.ts](apps/client/src/app/components/header/header.component.ts)
- [apps/client/src/app/core/auth.guard.ts](apps/client/src/app/core/auth.guard.ts)
- [apps/client/src/app/pages/faq/overview/faq-overview-page.component.ts](apps/client/src/app/pages/faq/overview/faq-overview-page.component.ts)
- [apps/client/src/app/pages/faq/saas/saas-page.component.ts](apps/client/src/app/pages/faq/saas/saas-page.component.ts)
- [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.component.ts](apps/client/src/app/pages/faq/self-hosting/self-hosting-page.component.ts)
- [libs/common/src/lib/routes/routes.ts](libs/common/src/lib/routes/routes.ts)
- [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.component.ts](libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.component.ts)
- [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.html](libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.html)
- [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.scss](libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.scss)
- [libs/ui/src/lib/assistant/assistant.component.ts](libs/ui/src/lib/assistant/assistant.component.ts)
- [libs/ui/src/lib/assistant/assistant.html](libs/ui/src/lib/assistant/assistant.html)
- [libs/ui/src/lib/assistant/assistant.scss](libs/ui/src/lib/assistant/assistant.scss)
- [libs/ui/src/lib/assistant/enums/search-mode.ts](libs/ui/src/lib/assistant/enums/search-mode.ts)
- [libs/ui/src/lib/assistant/interfaces/interfaces.ts](libs/ui/src/lib/assistant/interfaces/interfaces.ts)

</details>



This page documents the header and navigation system in Ghostfolio, including the `GfHeaderComponent`, navigation structure, user menu, assistant/filter menu, and responsive design patterns. For general frontend architecture, see [2.2](). For authentication and route protection, see [6.1]().

## Purpose and Structure

The header component (`GfHeaderComponent`) provides the primary navigation interface for Ghostfolio. It displays different navigation items based on user authentication status, subscription tier, and permissions. The header is managed by the root `GfAppComponent` and includes:

- Logo and branding via `GfLogoComponent` [apps/client/src/app/components/header/header.component.ts:17]()
- Main navigation links based on `internalRoutes` and `publicRoutes` [libs/common/src/lib/routes/routes.ts:18-250]()
- Assistant menu (filters and settings) via `GfAssistantComponent` [libs/ui/src/lib/assistant/assistant.component.ts:88]()
- User account menu with impersonation support [apps/client/src/app/components/header/header.component.html:183-331]()
- Responsive mobile menu switching between `menu-outline` and `close-outline` [apps/client/src/app/components/header/header.component.html:180]()

### Navigation Hierarchy

```mermaid
graph TB
    subgraph "GfAppComponent [apps/client/src/app/app.component.ts]"
        AppHeader["<header>"]
        InfoMessage["Info Message Banner [Line 3-28]"]
        GfHeader["<gf-header> [Line 30-42]"]
        RouterOutlet["<router-outlet> [Line 46]"]
    end
    
    subgraph "GfHeaderComponent [apps/client/src/app/components/header/header.component.ts]"
        Toolbar["<mat-toolbar>"]
        Logo["<gf-logo>"]
        NavLinks["Navigation Links [Line 15-125]"]
        AssistantBtn["Assistant Button [Line 128-140]"]
        AccountBtn["Account Menu Button [Line 165-182]"]
    end
    
    subgraph "Menus"
        AssistantMenu["GfAssistantComponent [libs/ui/src/lib/assistant/assistant.component.ts]"]
        AccountMenu["mat-menu #accountMenu [Line 183]"]
    end
    
    AppHeader --> InfoMessage
    AppHeader --> GfHeader
    GfHeader --> Toolbar
    Toolbar --> Logo
    Toolbar --> NavLinks
    Toolbar --> AssistantBtn
    Toolbar --> AccountBtn
    
    AssistantBtn --> AssistantMenu
    AccountBtn --> AccountMenu
    
    NavLinks -.authenticated.-> AuthNav["Overview (home)<br/>Portfolio<br/>Accounts<br/>Admin Control<br/>Resources<br/>Pricing<br/>About"]
    NavLinks -.unauthenticated.-> UnauthNav["Features<br/>About<br/>Pricing<br/>Markets<br/>GitHub"]
```

**Sources:**
- [apps/client/src/app/app.component.html:1-53]()
- [apps/client/src/app/components/header/header.component.html:1-440]()
- [libs/common/src/lib/routes/routes.ts:18-172]()

## Component Architecture

### GfHeaderComponent

The header component is defined in `GfHeaderComponent` and receives its state through input properties from `GfAppComponent`. It uses `ChangeDetectionStrategy.OnPush` for performance [apps/client/src/app/components/header/header.component.ts:57]().

| Input Property | Type | Description |
|---------------|------|-------------|
| `currentRoute` | `string` | Active route path for highlighting [Line 92] |
| `deviceType` | `string` | Device type from `DeviceDetectorService` [Line 93] |
| `hasPermissionToChangeDateRange` | `boolean` | Whether user can change date range filter [Line 94] |
| `hasPermissionToChangeFilters` | `boolean` | Whether user can modify portfolio filters [Line 95] |
| `hasPromotion` | `boolean` | Whether to show promotion badge on Pricing [Line 96] |
| `hasTabs` | `boolean` | Whether current page has tabs [Line 97] |
| `info` | `InfoItem` | Global application info [Line 98] |
| `pageTitle` | `string` | Title to display (mobile only) [Line 99] |
| `user` | `User` | Current user object [Line 100] |

**Output Events:**
- `signOut` - Emitted when user initiates sign-out via `onSignOut()` [apps/client/src/app/components/header/header.component.ts:102]().

**Sources:**
- [apps/client/src/app/components/header/header.component.ts:75-164]()
- [apps/client/src/app/app.component.ts:51-108]()

## Navigation States

### Authenticated User Navigation

When a user is logged in (`user` is truthy), the header displays primary routes defined in `internalRoutes` [libs/common/src/lib/routes/routes.ts:18]():

1. **Logo** - Links to `['/']` and calls `onLogoClick()` [apps/client/src/app/components/header/header.component.html:9]().
2. **Main Navigation Links** (desktop only):
   - **Overview**: `internalRoutes.home.path` [Line 23]
   - **Portfolio**: `routerLinkPortfolio` [Line 43]
   - **Accounts**: `routerLinkAccounts` [Line 58]
   - **Admin Control**: Only if `hasPermissionToAccessAdminControl` [Line 61]
   - **Resources**: `routerLinkResources` [Line 88]
   - **Pricing**: Only if `user.subscription.type === 'Basic'` [Line 92]
   - **About**: `routerLinkAbout` [Line 123]

### Unauthenticated User Navigation

When no user is logged in, the header switches to public routes [apps/client/src/app/components/header/header.component.html:334]():

- **Features**: `routerLinkFeatures` [Line 354]
- **About**: `routerLinkAbout` [Line 372]
- **Pricing**: If `hasPermissionForSubscription` [Line 384]
- **Markets**: If `hasPermissionToAccessFearAndGreedIndex` [Line 406]
- **GitHub**: Icon link to Ghostfolio repository [Line 418]

**Sources:**
- [apps/client/src/app/components/header/header.component.html:2-438]()
- [libs/common/src/lib/routes/routes.ts:174-250]()

## Account Menu and Impersonation

The account menu is a `mat-menu` triggered by the person icon or hamburger menu [apps/client/src/app/components/header/header.component.html:183]().

### Impersonation Feature

Impersonation allows administrative or shared access users to view other accounts. It is managed via `ImpersonationStorageService` [apps/client/src/app/services/impersonation-storage.service.ts]().

```mermaid
sequenceDiagram
    participant U as User
    participant H as GfHeaderComponent
    participant S as ImpersonationStorageService
    participant W as Window
    
    U->>H: Click Impersonate Account [Line 203]
    H->>S: setId(accountId) [Line 217]
    S-->>H: Emit onChangeHasImpersonation [Line 149]
    H->>W: location.reload() [Line 221]
```

**Key Method:**
- `impersonateAccount(aId: string)` [apps/client/src/app/components/header/header.component.ts:214-222](): Sets the impersonation ID in storage and reloads the application to force a fresh data fetch under the new context.

**Sources:**
- [apps/client/src/app/components/header/header.component.ts:148-154]()
- [apps/client/src/app/components/header/header.component.html:202-236]()

## Assistant Component

The `GfAssistantComponent` provides a unified search and filter interface. It is accessible via the header or the `/` hotkey [apps/client/src/app/components/header/header.component.ts:77-90]().

### Search Functionality

The assistant uses `Fuse.js` for client-side fuzzy searching across accounts, holdings, and quick links [libs/ui/src/lib/assistant/assistant.component.ts:36]().

```mermaid
graph LR
    Input["searchFormControl [libs/ui/src/lib/assistant/assistant.component.ts:125]"] --> Debounce["debounceTime(300) [Line 220]"]
    Debounce --> Search["Fuse Search Logic [Line 222]"]
    Search --> Results["searchResults [Line 126]"]
    Results --> UI["GfAssistantListItemComponent [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.component.ts]"]
```

### Search Modes

Defined in `SearchMode` enum [libs/ui/src/lib/assistant/enums/search-mode.ts]():
- `ACCOUNT`: Links to account details via query params `accountDetailDialog` [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.component.ts:56]().
- `ASSET_PROFILE`: Links to admin market data via `assetProfileDialog` [Line 63]().
- `HOLDING`: Opens `holdingDetailDialog` [Line 72]().
- `QUICK_LINK`: Direct navigation to internal routes [Line 79]().

### Portfolio Filtering

The assistant hosts the `GfPortfolioFilterFormComponent` [libs/ui/src/lib/assistant/assistant.component.ts:58]().
- **Date Range**: Handled by `dateRangeFormControl` [Line 106]().
- **Filters**: Emits `filtersChanged` output [Line 136]().

**Sources:**
- [libs/ui/src/lib/assistant/assistant.component.ts:88-233]()
- [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.component.ts:54-83]()
- [libs/ui/src/lib/assistant/assistant.html:1-166]()

## Route Management and Guards

### AuthGuard Logic

The `AuthGuard` handles complex redirection logic based on user settings like `viewMode` [apps/client/src/app/core/auth.guard.ts:16]().

- **ZEN Mode**: If `user.settings.viewMode === 'ZEN'`, requests to `/home` are redirected to `/zen` [Line 81-86]().
- **Language Sync**: If the browser language differs from `user.settings.language`, it updates settings and reloads [Line 65-79]().

### Route Metadata

Routes are defined with localized titles and assistant exclusion rules in `internalRoutes` and `publicRoutes` [libs/common/src/lib/routes/routes.ts:18-250]().

**Sources:**
- [apps/client/src/app/core/auth.guard.ts:24-108]()
- [libs/common/src/lib/routes/routes.ts:18-250]()

## Responsive Implementation

`GfAppComponent` calculates UI states based on the current route and device type [apps/client/src/app/app.component.ts:117-201]():

- **`hasTabs`**: Set to `true` for main internal pages on non-mobile devices [Line 162-171]().
- **`showFooter`**: Only enabled for specific landing and public pages [Line 173-185]().
- **`hasPermissionToChangeFilters`**: Dynamic flag based on current URL segments (e.g., `/portfolio/activities`) [Line 141-160]().

**Sources:**
- [apps/client/src/app/app.component.ts:107-185]()
- [apps/client/src/app/components/header/header.component.scss:1-71]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/app.module.ts](apps/api/src/app/app.module.ts)
- [apps/api/src/app/info/info.service.ts](apps/api/src/app/info/info.service.ts)
- [apps/api/src/main.ts](apps/api/src/main.ts)
- [apps/api/src/services/configuration/configuration.service.ts](apps/api/src/services/configuration/configuration.service.ts)
- [apps/api/src/services/interfaces/environment.interface.ts](apps/api/src/services/interfaces/environment.interface.ts)
- [apps/api/src/services/interfaces/interfaces.ts](apps/api/src/services/interfaces/interfaces.ts)
- [libs/common/src/lib/config.ts](libs/common/src/lib/config.ts)
- [libs/common/src/lib/permissions.ts](libs/common/src/lib/permissions.ts)

</details>



The Configuration System in Ghostfolio manages all environment-based settings, feature flags, and application parameters. The system is built around the `ConfigurationService` which validates, parses, and provides type-safe access to environment variables throughout the application. This centralized approach ensures consistent configuration management across the NestJS backend.

For information about the permissions system that uses configuration to determine feature access, see [Permissions and Feature Flags](#10.2). For deployment-specific configuration, see [Docker Infrastructure](#11.1).

## Overview

The configuration system follows a three-stage pipeline: environment variable definition → validation and parsing → consumption by services. The `ConfigurationService` serves as the single source of truth for all configuration values, using the `envalid` library to enforce type safety and provide default values.

### Configuration Flow Diagram

```mermaid
graph TB
    subgraph "Input Layer"
        ProcessEnv["process.env<br/>(Runtime Environment Variables)"]
    end
    
    subgraph "Validation Layer: ConfigurationService"
        CleanEnv["cleanEnv()<br/>envalid validation"]
        EnvConfig["environmentConfiguration<br/>Type: Environment"]
        GetMethod["get<K>(key: K): Environment[K]"]
        
        ProcessEnv -->|"Raw strings"| CleanEnv
        CleanEnv -->|"Validated & typed"| EnvConfig
        EnvConfig --> GetMethod
    end
    
    subgraph "Consumption Layer"
        InfoService["InfoService<br/>Feature flags"]
        AppModule["AppModule<br/>Module factories"]
        Main["main.ts<br/>Bootstrap config"]
    end
    
    GetMethod -->|"Type-safe access"| InfoService
    GetMethod -->|"Async providers"| AppModule
    GetMethod -->|"Port/Host config"| Main
```

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:19-118](), [apps/api/src/main.ts:25-42](), [apps/api/src/app/app.module.ts:100-107]()

## ConfigurationService Architecture

The `ConfigurationService` is a singleton NestJS service that initializes configuration on application startup. It uses the `envalid` library to perform validation and type coercion of environment variables into a structured `Environment` interface.

### Core Implementation

The service implements a constructor that executes `cleanEnv` and a public `get` method for retrieving values:

[apps/api/src/services/configuration/configuration.service.ts:19-118]()

The `Environment` interface defines the expected keys and their types, ranging from API keys to feature flags:

[apps/api/src/services/interfaces/environment.interface.ts:3-62]()

### Configuration Entity Mapping

This diagram bridges the natural language configuration concepts to the specific code entities used in the validation process.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Var["Environment Variable"]
        Type["Data Type"]
        Req["Requirement Rule"]
    end

    subgraph "Code Entity Space"
        EnvKey["Environment Interface Key"]
        Validator["envalid Validator (str, bool, num)"]
        RequiredWhen["requiredWhen Callback"]
    end

    Var --- EnvKey
    Type --- Validator
    Req --- RequiredWhen

    style EnvKey font-family:monospace
    style Validator font-family:monospace
    style RequiredWhen font-family:monospace
```

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:15-112](), [apps/api/src/services/interfaces/environment.interface.ts:3-62]()

## Feature Flags and Permissions

Ghostfolio uses configuration-driven feature flags to toggle major application capabilities. These are typically prefixed with `ENABLE_FEATURE_` in the environment.

### Feature Flag Integration

The `InfoService` acts as the bridge between the backend configuration and the frontend's awareness of available features. It maps configuration flags to specific permissions that are sent to the client:

[apps/api/src/app/info/info.service.ts:50-96]()

| Configuration Key | Permission Granted | Feature |
|-------------------|-------------------|---------|
| `ENABLE_FEATURE_AUTH_GOOGLE` | `permissions.enableAuthGoogle` | Google OAuth |
| `ENABLE_FEATURE_AUTH_OIDC` | `permissions.enableAuthOidc` | OpenID Connect |
| `ENABLE_FEATURE_SUBSCRIPTION` | `permissions.enableSubscription` | Stripe Payments |
| `ENABLE_FEATURE_STATISTICS` | `permissions.enableStatistics` | Public Stats |

**Sources:** [apps/api/src/app/info/info.service.ts:50-96](), [libs/common/src/lib/permissions.ts:5-66]()

## Environment Configuration

Ghostfolio supports a wide array of variables for infrastructure, data providers, and performance tuning.

### Infrastructure Defaults
The system defines sensible defaults in both the service and a shared config file to allow for zero-config local development where possible.

[libs/common/src/lib/config.ts:80-90]()

| Variable | Default Value | Source |
|----------|---------------|--------|
| `PORT` | `3333` | `DEFAULT_PORT` |
| `HOST` | `0.0.0.0` | `DEFAULT_HOST` |
| `REDIS_PORT` | `6379` | `ConfigurationService` |
| `CACHE_TTL` | `1` (No Cache) | `CACHE_TTL_NO_CACHE` |

**Sources:** [libs/common/src/lib/config.ts:80-90](), [apps/api/src/services/configuration/configuration.service.ts:33-112]()

For a complete list of all environment variables, their purposes, and default values, see [Environment Configuration](#10.1).

## Permissions and Feature Flags

Access control in Ghostfolio is a combination of static roles and dynamic feature flags. While roles like `ADMIN`, `USER`, and `DEMO` define what a user *can* do, feature flags define what the *system* allows.

### Permission Mapping logic
The `getPermissions` function defines the baseline capabilities for each role:

[libs/common/src/lib/permissions.ts:68-155]()

For a deep dive into the permissions system, role-based access control, and feature flag management, see [Permissions and Feature Flags](#10.2).

**Sources:** [libs/common/src/lib/permissions.ts:68-155]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.dev](.env.dev)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [apps/api/src/app/app.module.ts](apps/api/src/app/app.module.ts)
- [apps/api/src/app/endpoints/assets/assets.module.ts](apps/api/src/app/endpoints/assets/assets.module.ts)
- [apps/api/src/app/info/info.service.ts](apps/api/src/app/info/info.service.ts)
- [apps/api/src/assets/site.webmanifest](apps/api/src/assets/site.webmanifest)
- [apps/api/src/environments/environment.prod.ts](apps/api/src/environments/environment.prod.ts)
- [apps/api/src/environments/environment.ts](apps/api/src/environments/environment.ts)
- [apps/api/src/main.ts](apps/api/src/main.ts)
- [apps/api/src/services/configuration/configuration.service.ts](apps/api/src/services/configuration/configuration.service.ts)
- [apps/api/src/services/interfaces/environment.interface.ts](apps/api/src/services/interfaces/environment.interface.ts)
- [apps/client/src/app/pages/faq/overview/faq-overview-page.html](apps/client/src/app/pages/faq/overview/faq-overview-page.html)
- [apps/client/src/app/pages/faq/saas/saas-page.html](apps/client/src/app/pages/faq/saas/saas-page.html)
- [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html](apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html)
- [docker/docker-compose.build.yml](docker/docker-compose.build.yml)
- [docker/docker-compose.dev.yml](docker/docker-compose.dev.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [libs/common/src/lib/config.ts](libs/common/src/lib/config.ts)
- [libs/common/src/lib/permissions.ts](libs/common/src/lib/permissions.ts)
- [nx.json](nx.json)

</details>



This document describes the environment configuration system in Ghostfolio, including all available environment variables, their purposes, validation mechanisms, and default values. The configuration system controls application behavior, feature enablement, external service integration, and infrastructure settings.

For information about feature flags and permissions management, see [Permissions and Feature Flags](#10.2). For deployment setup, see [Docker Infrastructure](#11.1).

## Overview of the Configuration System

Ghostfolio uses a centralized configuration management system implemented in the `ConfigurationService` class. The system validates environment variables at application startup using the `envalid` library, ensuring type safety and proper defaults. Configuration is loaded from environment files (`.env`) and exposed through a type-safe interface.

```mermaid
graph TB
    EnvFile[".env File<br/>Environment Variables"]
    EnvDev[".env.dev<br/>Development Overrides"]
    ProcessEnv["process.env<br/>Runtime Environment"]
    
    subgraph "Configuration Module"
        ConfigService["ConfigurationService<br/>apps/api/src/services/configuration/configuration.service.ts"]
        EnvInterface["Environment Interface<br/>apps/api/src/services/interfaces/environment.interface.ts"]
        Envalid["envalid Library<br/>Validation & Type Coercion"]
    end
    
    subgraph "Default Values"
        CommonConfig["libs/common/src/lib/config.ts<br/>DEFAULT_* Constants"]
    end
    
    subgraph "Application Layers"
        InfoService["InfoService"]
        RedisCacheModule["RedisCacheModule"]
        SubscriptionService["SubscriptionService"]
        DataProviderService["DataProviderService"]
        AuthServices["Authentication Services"]
    end
    
    EnvFile --> ProcessEnv
    EnvDev --> ProcessEnv
    ProcessEnv --> ConfigService
    
    ConfigService --> Envalid
    EnvInterface --> ConfigService
    CommonConfig --> ConfigService
    
    Envalid --> ConfigService
    
    ConfigService --> InfoService
    ConfigService --> RedisCacheModule
    ConfigService --> SubscriptionService
    ConfigService --> DataProviderService
    ConfigService --> AuthServices
```

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:1-118](), [apps/api/src/services/interfaces/environment.interface.ts:1-62](), [libs/common/src/lib/config.ts:1-225]()

## ConfigurationService Architecture

The `ConfigurationService` class serves as the single source of truth for all configuration values throughout the application. It performs validation, type coercion, and provides a type-safe accessor method.

```mermaid
graph LR
    subgraph "ConfigurationService Class"
        Constructor["constructor()<br/>Validates process.env"]
        GetMethod["get<K>(key: K)<br/>Type-safe accessor"]
        EnvConfig["environmentConfiguration<br/>Private validated config"]
    end
    
    subgraph "Validation Schema"
        StringVars["str() validators<br/>ACCESS_TOKEN_SALT<br/>JWT_SECRET_KEY<br/>API keys"]
        BoolVars["bool() validators<br/>ENABLE_FEATURE_*<br/>Feature flags"]
        NumVars["num() validators<br/>PORT<br/>CACHE_TTL<br/>Timeouts"]
        JsonVars["json() validators<br/>DATA_SOURCES<br/>OIDC_SCOPE"]
        UrlVars["url() validators<br/>ROOT_URL"]
        HostVars["host() validators<br/>HOST"]
        PortVars["port() validators<br/>PORT<br/>REDIS_PORT"]
    end
    
    Constructor --> StringVars
    Constructor --> BoolVars
    Constructor --> NumVars
    Constructor --> JsonVars
    Constructor --> UrlVars
    Constructor --> HostVars
    Constructor --> PortVars
    
    StringVars --> EnvConfig
    BoolVars --> EnvConfig
    NumVars --> EnvConfig
    JsonVars --> EnvConfig
    UrlVars --> EnvConfig
    HostVars --> EnvConfig
    PortVars --> EnvConfig
    
    EnvConfig --> GetMethod
```

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:19-118]()

### Type Safety and Validation

The `Environment` interface [apps/api/src/services/interfaces/environment.interface.ts:3-62]() defines all configuration keys with their TypeScript types. The `cleanEnv` function from `envalid` validates each variable at startup [apps/api/src/services/configuration/configuration.service.ts:23-112](), throwing an error if required variables are missing or invalid.

The `get<K extends keyof Environment>(key: K)` method [apps/api/src/services/configuration/configuration.service.ts:115-117]() provides type-safe access to configuration values, ensuring that the return type matches the declared type in the `Environment` interface.

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:115-117](), [apps/api/src/services/interfaces/environment.interface.ts:3-62]()

## Required Environment Variables

The following environment variables are required for Ghostfolio to start. The application will fail to initialize if these are not provided.

| Variable | Type | Purpose | Example |
|----------|------|---------|---------|
| `ACCESS_TOKEN_SALT` | `string` | Salt for hashing access tokens | Random 32+ character string |
| `DATABASE_URL` | `string` | PostgreSQL connection URL | `postgresql://user:pass@host:5432/db?sslmode=prefer` |
| `JWT_SECRET_KEY` | `string` | Secret for signing JWT tokens | Random 32+ character string |
| `REDIS_HOST` | `string` | Redis server hostname | `localhost` or `redis` |
| `REDIS_PORT` | `number` | Redis server port | `6379` |
| `REDIS_PASSWORD` | `string` | Redis authentication password | Any secure password |
| `POSTGRES_DB` | `string` | PostgreSQL database name | `ghostfolio-db` |
| `POSTGRES_USER` | `string` | PostgreSQL username | `user` |
| `POSTGRES_PASSWORD` | `string` | PostgreSQL password | Any secure password |

**Sources:** [README.md:90-106](), [apps/api/src/services/configuration/configuration.service.ts:24-102]()

### Example .env Configuration

The `.env.example` file provides a template for required variables:

```
COMPOSE_PROJECT_NAME=ghostfolio

# CACHE
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=<INSERT_REDIS_PASSWORD>

# POSTGRES
POSTGRES_DB=ghostfolio-db
POSTGRES_USER=user
POSTGRES_PASSWORD=<INSERT_POSTGRES_PASSWORD>

# VARIOUS
ACCESS_TOKEN_SALT=<INSERT_RANDOM_STRING>
DATABASE_URL=postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/${POSTGRES_DB}?connect_timeout=300&sslmode=prefer
JWT_SECRET_KEY=<INSERT_RANDOM_STRING>
```

**Sources:** [README.md:93-106](), [.env.example:1-17]()

## Database Configuration Variables

### PostgreSQL Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `DATABASE_URL` | `string` | Required | Full PostgreSQL connection URL including credentials, host, port, database name, and connection parameters |
| `POSTGRES_DB` | `string` | Required | Database name for PostgreSQL |
| `POSTGRES_USER` | `string` | Required | Username for PostgreSQL authentication |
| `POSTGRES_PASSWORD` | `string` | Required | Password for PostgreSQL authentication |

The `DATABASE_URL` typically uses the format: `postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@${HOST}:${PORT}/${POSTGRES_DB}?connect_timeout=300&sslmode=prefer`

**Sources:** [README.md:93-101](), [.env.example:8-15]()

## Cache Configuration Variables

### Redis Settings

Redis is used for caching market data, user sessions, and queue management (via Bull).

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `REDIS_HOST` | `string` | `localhost` | Hostname or IP address of Redis server |
| `REDIS_PORT` | `number` | `6379` | Port number for Redis server |
| `REDIS_PASSWORD` | `string` | `''` (empty) | Authentication password for Redis |
| `REDIS_DB` | `number` | `0` | Redis database index to use |
| `CACHE_TTL` | `number` | `1` ms | Default cache time-to-live in milliseconds |
| `CACHE_QUOTES_TTL` | `number` | `60000` ms | Cache TTL specifically for market quotes |

The `AppModule` constructs the Redis connection for Bull using these variables [apps/api/src/app/app.module.ts:100-107]().

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:34-35,99-102](), [apps/api/src/services/interfaces/environment.interface.ts:14-15,51-54](), [apps/api/src/app/app.module.ts:100-107](), [README.md:102-106]()

## Application Settings

### Server Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `HOST` | `string` | `0.0.0.0` | Network interface to bind the server to |
| `PORT` | `number` | `3333` | Port number for the HTTP server |
| `ROOT_URL` | `string` | (env-specific) | Base URL for generating external links and callbacks |
| `REQUEST_TIMEOUT` | `number` | `3000` ms | Timeout for external HTTP requests to data providers |

The `HOST` and `PORT` variables default to `DEFAULT_HOST` and `DEFAULT_PORT` constants defined in [libs/common/src/lib/config.ts:82,85]().

**Sources:** [README.md:95,98](), [apps/api/src/services/configuration/configuration.service.ts:59,86,103-106](), [libs/common/src/lib/config.ts:82,85]()

### Logging Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `LOG_LEVELS` | `string[]` | (env-specific) | Array of log levels to enable: `["debug", "error", "log", "warn"]` |

The `bootstrap` function in `main.ts` parses this variable to configure the NestJS logger [apps/api/src/main.ts:28-42]().

**Sources:** [README.md:97](), [apps/api/src/main.ts:28-42]()

## Authentication Configuration

### JWT Authentication

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `JWT_SECRET_KEY` | `string` | Required | Secret key for signing and verifying JWT tokens |
| `ACCESS_TOKEN_SALT` | `string` | Required | Salt for hashing user access tokens |

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:24,60](), [README.md:90,96]()

### Google OAuth

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `GOOGLE_CLIENT_ID` | `string` | `dummyClientId` | OAuth client ID from Google Console |
| `GOOGLE_SECRET` | `string` | `dummySecret` | OAuth client secret from Google Console |
| `ENABLE_FEATURE_AUTH_GOOGLE` | `boolean` | `false` | Enable Google OAuth authentication |

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:44,54-55]()

### OpenID Connect (OIDC)

When `ENABLE_FEATURE_AUTH_OIDC` is enabled, several variables become required:

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ENABLE_FEATURE_AUTH_OIDC` | `boolean` | `false` | Enable OIDC authentication |
| `OIDC_ISSUER` | `string` | Required when enabled | OIDC issuer URL for discovery |
| `OIDC_CLIENT_ID` | `string` | Required when enabled | OIDC client identifier |
| `OIDC_CLIENT_SECRET` | `string` | Required when enabled | OIDC client secret |
| `OIDC_CALLBACK_URL` | `string` | `''` | Callback URL for OIDC flow |
| `OIDC_SCOPE` | `string[]` | `["openid"]` | Scopes to request from OIDC provider |
| `OIDC_AUTHORIZATION_URL` | `string` | `''` | Manual override for authorization endpoint |
| `OIDC_TOKEN_URL` | `string` | `''` | Manual override for token endpoint |
| `OIDC_USER_INFO_URL` | `string` | `''` | Manual override for user info endpoint |

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:45,63-85](), [apps/api/src/services/interfaces/environment.interface.ts:21,38-45]()

### Token Authentication

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ENABLE_FEATURE_AUTH_TOKEN` | `boolean` | `true` | Enable access token-based authentication |

This is checked by `InfoService` to set global permissions [apps/api/src/app/info/info.service.ts:58-60]().

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:46](), [apps/api/src/app/info/info.service.ts:58-60]()

## API Keys for External Services

Ghostfolio integrates with multiple external data providers.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `API_KEY_COINGECKO_DEMO` | `string` | `''` | CoinGecko Demo API key |
| `API_KEY_COINGECKO_PRO` | `string` | `''` | CoinGecko Pro API key |
| `API_KEY_ALPHA_VANTAGE` | `string` | `''` | Alpha Vantage API key |
| `API_KEY_EOD_HISTORICAL_DATA` | `string` | `''` | EOD Historical Data API key |
| `API_KEY_FINANCIAL_MODELING_PREP` | `string` | `''` | Financial Modeling Prep API key |
| `API_KEY_OPEN_FIGI` | `string` | `''` | OpenFIGI API key |
| `API_KEY_RAPID_API` | `string` | `''` | RapidAPI key |

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:25-32](), [README.md:91-92]()

## Feature Flags

Feature flags enable or disable major functionality areas.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ENABLE_FEATURE_BULL_BOARD` | `boolean` | `false` | Enable Bull Board UI for queue monitoring |
| `ENABLE_FEATURE_FEAR_AND_GREED_INDEX` | `boolean` | `false` | Enable Fear and Greed Index display |
| `ENABLE_FEATURE_READ_ONLY_MODE` | `boolean` | `false` | Enable the ability to put the app in read-only mode |
| `ENABLE_FEATURE_STATISTICS` | `boolean` | `false` | Enable usage statistics gathering |
| `ENABLE_FEATURE_SUBSCRIPTION` | `boolean` | `false` | Enable Stripe subscription system |
| `ENABLE_FEATURE_SYSTEM_MESSAGE` | `boolean` | `false` | Enable admin system messages |

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:47-53](), [apps/api/src/app/info/info.service.ts:50-96]()

## Data Source Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `DATA_SOURCES` | `string[]` | `["COINGECKO", "MANUAL", "YAHOO"]` | Array of enabled data source providers |
| `DATA_SOURCE_EXCHANGE_RATES` | `string` | `YAHOO` | Data source for currency exchange rates |
| `DATA_SOURCE_IMPORT` | `string` | `YAHOO` | Default data source when importing activities |

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:36-40]()

## Performance and Queue Configuration

Background job processing is configurable via concurrency and timeout settings:

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `PROCESSOR_GATHER_ASSET_PROFILE_CONCURRENCY` | `number` | `1` | Concurrency for asset profile gathering |
| `PROCESSOR_GATHER_HISTORICAL_MARKET_DATA_CONCURRENCY` | `number` | `1` | Concurrency for historical data gathering |
| `PROCESSOR_PORTFOLIO_SNAPSHOT_COMPUTATION_CONCURRENCY` | `number` | `1` | Concurrency for portfolio snapshots |
| `PROCESSOR_PORTFOLIO_SNAPSHOT_COMPUTATION_TIMEOUT` | `number` | `30000` ms | Timeout for snapshot jobs |

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:87-98](), [libs/common/src/lib/config.ts:86-89]()

## Configuration Loading Flow

```mermaid
sequenceDiagram
    participant FS as "File System (.env)"
    participant Docker as "Docker Compose"
    participant ProcessEnv as "process.env"
    participant ConfigService as "ConfigurationService"
    participant App as "Application Modules"
    
    Docker->>FS: Load env_file
    FS-->>Docker: Key-Value Pairs
    Docker->>ProcessEnv: Inject Variables
    ConfigService->>ProcessEnv: cleanEnv() Validation
    ConfigService-->>App: Typed Configuration
```

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:23-113](), [docker/docker-compose.yml:12-13]()

### Docker Integration

The Docker Compose configuration [docker/docker-compose.yml:12-13]() loads variables from the `.env` file. The `Dockerfile` exposes the application on the configured `PORT` [Dockerfile:64]().

**Sources:** [docker/docker-compose.yml:12-13](), [Dockerfile:64]()

## Security Considerations

### Sensitive Variables

The following variables contain sensitive data and should be kept secure:

- `ACCESS_TOKEN_SALT`
- `JWT_SECRET_KEY`
- `DATABASE_URL` / `POSTGRES_PASSWORD`
- `REDIS_PASSWORD`
- `STRIPE_SECRET_KEY`
- `OIDC_CLIENT_SECRET`

**Sources:** [apps/api/src/services/configuration/configuration.service.ts:24,60,107](), [.env.example:1-17]()

---

# Page: Permissions and Feature Flags

# Permissions and Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/app.module.ts](apps/api/src/app/app.module.ts)
- [apps/api/src/app/import/import-data.dto.ts](apps/api/src/app/import/import-data.dto.ts)
- [apps/api/src/app/import/import.controller.ts](apps/api/src/app/import/import.controller.ts)
- [apps/api/src/app/import/import.module.ts](apps/api/src/app/import/import.module.ts)
- [apps/api/src/app/import/import.service.ts](apps/api/src/app/import/import.service.ts)
- [apps/api/src/app/info/info.service.ts](apps/api/src/app/info/info.service.ts)
- [apps/api/src/app/user/user.controller.ts](apps/api/src/app/user/user.controller.ts)
- [apps/api/src/app/user/user.service.ts](apps/api/src/app/user/user.service.ts)
- [apps/api/src/main.ts](apps/api/src/main.ts)
- [apps/api/src/models/rule.ts](apps/api/src/models/rule.ts)
- [apps/api/src/models/rules/account-cluster-risk/current-investment.ts](apps/api/src/models/rules/account-cluster-risk/current-investment.ts)
- [apps/api/src/models/rules/account-cluster-risk/single-account.ts](apps/api/src/models/rules/account-cluster-risk/single-account.ts)
- [apps/api/src/models/rules/asset-class-cluster-risk/equity.ts](apps/api/src/models/rules/asset-class-cluster-risk/equity.ts)
- [apps/api/src/models/rules/asset-class-cluster-risk/fixed-income.ts](apps/api/src/models/rules/asset-class-cluster-risk/fixed-income.ts)
- [apps/api/src/models/rules/currency-cluster-risk/base-currency-current-investment.ts](apps/api/src/models/rules/currency-cluster-risk/base-currency-current-investment.ts)
- [apps/api/src/models/rules/currency-cluster-risk/current-investment.ts](apps/api/src/models/rules/currency-cluster-risk/current-investment.ts)
- [apps/api/src/models/rules/economic-market-cluster-risk/developed-markets.ts](apps/api/src/models/rules/economic-market-cluster-risk/developed-markets.ts)
- [apps/api/src/models/rules/economic-market-cluster-risk/emerging-markets.ts](apps/api/src/models/rules/economic-market-cluster-risk/emerging-markets.ts)
- [apps/api/src/models/rules/emergency-fund/emergency-fund-setup.ts](apps/api/src/models/rules/emergency-fund/emergency-fund-setup.ts)
- [apps/api/src/models/rules/liquidity/buying-power.ts](apps/api/src/models/rules/liquidity/buying-power.ts)
- [apps/api/src/models/rules/regional-market-cluster-risk/asia-pacific.ts](apps/api/src/models/rules/regional-market-cluster-risk/asia-pacific.ts)
- [apps/api/src/models/rules/regional-market-cluster-risk/emerging-markets.ts](apps/api/src/models/rules/regional-market-cluster-risk/emerging-markets.ts)
- [apps/api/src/models/rules/regional-market-cluster-risk/europe.ts](apps/api/src/models/rules/regional-market-cluster-risk/europe.ts)
- [apps/api/src/models/rules/regional-market-cluster-risk/japan.ts](apps/api/src/models/rules/regional-market-cluster-risk/japan.ts)
- [apps/api/src/models/rules/regional-market-cluster-risk/north-america.ts](apps/api/src/models/rules/regional-market-cluster-risk/north-america.ts)
- [apps/api/src/services/configuration/configuration.service.ts](apps/api/src/services/configuration/configuration.service.ts)
- [apps/api/src/services/interfaces/environment.interface.ts](apps/api/src/services/interfaces/environment.interface.ts)
- [apps/client/src/app/pages/i18n/i18n-page.html](apps/client/src/app/pages/i18n/i18n-page.html)
- [libs/common/src/lib/config.ts](libs/common/src/lib/config.ts)
- [libs/common/src/lib/permissions.ts](libs/common/src/lib/permissions.ts)
- [prisma/schema.prisma](prisma/schema.prisma)

</details>



## Overview
Ghostfolio employs a robust permissions and feature flag system to manage access control and application capabilities. The system is built on three pillars: Role-Based Access Control (RBAC) via the `Role` enum, granular permission constants, and environment-driven feature flags managed by the `ConfigurationService`. This ensures that features can be toggled globally via environment variables while user actions remain restricted by their assigned roles.

---

## Role-Based Access Control (RBAC)

Ghostfolio categorizes users into three primary roles defined in the Prisma schema: `ADMIN`, `USER`, and `DEMO` [[prisma/schema.prisma:500-500]]().

### Role Hierarchy and Permissions Mapping
The mapping between roles and specific functional permissions is centralized in `libs/common/src/lib/permissions.ts`.

| Role | Description | Key Permissions |
| :--- | :--- | :--- |
| **`ADMIN`** | Full system access. | `accessAdminControl`, `impersonateAllUsers`, `deleteUser`, `updateMarketData`, `createPlatform` [[libs/common/src/lib/permissions.ts:70-111]]() |
| **`USER`** | Standard authenticated user. | `createActivity`, `createAccount`, `readWatchlist`, `updateUserSettings`, `createAccess` [[libs/common/src/lib/permissions.ts:122-150]]() |
| **`DEMO`** | Restricted read-only access. | `accessAssistant`, `accessHoldingsChart`, `readAiPrompt`, `createUserAccount` [[libs/common/src/lib/permissions.ts:113-120]]() |

### Permission Verification Flow
The system uses several helper functions to evaluate access at runtime:
*   **`hasPermission`**: Checks if a specific permission string exists in a user's permission array [[libs/common/src/lib/permissions.ts:180-185]]().
*   **`getPermissions`**: A switch-case function that returns the hardcoded array of permissions for a given `Role` [[libs/common/src/lib/permissions.ts:68-155]]().
*   **`hasRole`**: Simple check to verify if a user matches a specific `Role` [[libs/common/src/lib/permissions.ts:205-207]]().

### Code Entity Relationship: Roles to Permissions
The following diagram bridges the natural language roles to the code constants and logic used for authorization.

**Title: Authorization Logic Flow**
```mermaid
graph TD
    subgraph "Data Layer (Prisma)"
        UserEntity["User Model"]
        UserRole["User.role (ADMIN | USER | DEMO)"]
    end

    subgraph "Logic Layer (libs/common/permissions.ts)"
        GetPerms["getPermissions(role)"]
        PermConstants["permissions Object (60+ keys)"]
        HasPermFn["hasPermission(userPerms, 'createActivity')"]
    end

    subgraph "Guard Layer (NestJS)"
        HasPermGuard["HasPermissionGuard"]
        HasPermDecorator["@HasPermission(permissions.deleteUser)"]
    end

    UserEntity --> UserRole
    UserRole --> GetPerms
    PermConstants --> GetPerms
    GetPerms --> HasPermFn
    HasPermDecorator --> HasPermGuard
    HasPermGuard --> HasPermFn
```
**Sources:** [libs/common/src/lib/permissions.ts:5-155](), [prisma/schema.prisma:500-500](), [apps/api/src/app/user/user.controller.ts:75-76]()

---

## Feature Flags Management

Feature flags are boolean toggles controlled primarily via environment variables. They allow the application to enable or disable entire modules (like Subscriptions or Google Auth) without code changes.

### Configuration Service
The `ConfigurationService` uses `envalid` to parse and validate these flags during application bootstrap [[apps/api/src/services/configuration/configuration.service.ts:22-113]]().

| Environment Variable | Default | Permission/Feature Impact |
| :--- | :--- | :--- |
| `ENABLE_FEATURE_SUBSCRIPTION` | `false` | Enables Stripe integration and premium tier gating [[apps/api/src/services/configuration/configuration.service.ts:52-52]]() |
| `ENABLE_FEATURE_AUTH_GOOGLE` | `false` | Controls visibility of Google OAuth in `InfoService` [[apps/api/src/app/info/info.service.ts:50-52]]() |
| `ENABLE_FEATURE_READ_ONLY_MODE`| `false` | Toggles global system-wide read-only state [[apps/api/src/app/info/info.service.ts:75-79]]() |
| `ENABLE_FEATURE_STATISTICS` | `false` | Controls public statistics gathering and display [[apps/api/src/app/info/info.service.ts:81-83]]() |

### Feature-to-Permission Promotion
Ghostfolio "promotes" feature flags into a `globalPermissions` array via the `InfoService`. This allows the frontend to receive a unified list of what the system supports [[apps/api/src/app/info/info.service.ts:44-127]]().

**Title: Feature Flag Promotion to Global Permissions**
```mermaid
sequenceDiagram
    participant Env as "Environment (.env)"
    participant Config as "ConfigurationService"
    participant Info as "InfoService"
    participant API as "InfoController (/api/v1/info)"

    Env->>Config: ENABLE_FEATURE_SUBSCRIPTION=true
    Info->>Config: get('ENABLE_FEATURE_SUBSCRIPTION')
    Config-->>Info: true
    Info->>Info: globalPermissions.push(permissions.enableSubscription)
    Info->>API: return InfoItem { globalPermissions }
    API-->>Client: { "globalPermissions": ["enableSubscription", ...] }
```
**Sources:** [apps/api/src/app/info/info.service.ts:85-92](), [apps/api/src/services/configuration/configuration.service.ts:52-52]()

---

## Access Control Implementation

### API Security (NestJS)
Route protection is implemented using a combination of `AuthGuard('jwt')` and a custom `HasPermissionGuard`.

1.  **Impersonation**: Administrators can act on behalf of other users. The `ImpersonationService` validates the `Impersonation-Id` header [[apps/api/src/app/user/user.controller.ts:118-121]]().
2.  **Granular Checks**: Methods like `deleteUser` check for specific permissions using the `@HasPermission` decorator [[apps/api/src/app/user/user.controller.ts:75-76]]().
3.  **Data Redaction**: The `RedactValuesInResponseInterceptor` hides sensitive financial data based on user settings or restricted views [[apps/api/src/app/user/user.controller.ts:115-115]]().

### Import Gating
Permissions and feature flags intersect in the `ImportController`. The number of activities a user can import is restricted based on the `ENABLE_FEATURE_SUBSCRIPTION` flag and the user's `SubscriptionType` [[apps/api/src/app/import/import.controller.ts:60-70]]().

```typescript
// Logic in ImportController
let maxActivitiesToImport = this.configurationService.get('MAX_ACTIVITIES_TO_IMPORT');

if (this.configurationService.get('ENABLE_FEATURE_SUBSCRIPTION') && 
    this.request.user.subscription.type === SubscriptionType.Premium) {
  maxActivitiesToImport = Number.MAX_SAFE_INTEGER;
}
```
**Sources:** [apps/api/src/app/import/import.controller.ts:60-70]()

---

## Platform-Specific Overrides
Ghostfolio adjusts permissions dynamically based on the client platform (e.g., iOS or Android TWA) via `filterGlobalPermissions`. This is primarily used to comply with App Store policies regarding subscriptions and external auth [[libs/common/src/lib/permissions.ts:157-178]]().

*   **iOS**: Filters out `enableAuthGoogle`, `enableAuthOidc`, and `enableSubscription` [[libs/common/src/lib/permissions.ts:163-170]]().
*   **Trusted Web Activity**: Filters out `enableSubscription` [[libs/common/src/lib/permissions.ts:171-175]]().

**Sources:** [libs/common/src/lib/permissions.ts:157-178]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.dev](.env.dev)
- [.env.example](.env.example)
- [.github/workflows/build-code.yml](.github/workflows/build-code.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.nvmrc](.nvmrc)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [apps/client/localhost.cert](apps/client/localhost.cert)
- [apps/client/localhost.pem](apps/client/localhost.pem)
- [apps/client/src/app/pages/faq/overview/faq-overview-page.html](apps/client/src/app/pages/faq/overview/faq-overview-page.html)
- [apps/client/src/app/pages/faq/saas/saas-page.html](apps/client/src/app/pages/faq/saas/saas-page.html)
- [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html](apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html)
- [docker/docker-compose.build.yml](docker/docker-compose.build.yml)
- [docker/docker-compose.dev.yml](docker/docker-compose.dev.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)

</details>



This document provides comprehensive guidance on deploying Ghostfolio in production environments. It covers Docker-based deployment methods, configuration options, and environment setup requirements. For information about local development setup, see [CI/CD Pipeline](#11.2).

## Overview of Deployment Architecture

Ghostfolio follows a containerized deployment model, with the application packaged as a Docker image that includes both the NestJS API backend and the Angular client frontend. The system depends on PostgreSQL for database storage and Redis for caching and background processing queues.

```mermaid
graph TD
    subgraph "Ghostfolio_Docker_Container"["Ghostfolio Docker Container"]
        API["NestJS API (apps/api)"]
        Client["Angular Client (apps/client)"]
        Entrypoint["entrypoint.sh"]
    end

    subgraph "External_Dependencies"["External Dependencies"]
        PostgreSQL[("PostgreSQL Database (gf-postgres)")]
        Redis[("Redis Cache (gf-redis)")]
    end

    subgraph "Data_Providers"["Data Providers"]
        YahooFinance["YAHOO"]
        CoinGecko["COINGECKO"]
        ManualData["MANUAL"]
    end

    User["User Browser"] --> Client
    Client --> API
    API --> PostgreSQL
    API --> Redis
    Entrypoint -->|"1. prisma migrate deploy"| PostgreSQL
    Entrypoint -->|"2. prisma db seed"| PostgreSQL
    Entrypoint -->|"3. node main"| API
    API --> YahooFinance
    API --> CoinGecko
    API --> ManualData
```

Sources: [Dockerfile:61-66](), [docker/entrypoint.sh:1-13](), [README.md:68-74](), [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html:142-152]()

## Docker Deployment Options

Ghostfolio provides official Docker images on [Docker Hub](https://hub.docker.com/r/ghostfolio/ghostfolio) that support multiple architectures: `linux/amd64`, `linux/arm/v7`, and `linux/arm64`.

### Running with Docker Compose

The simplest method to deploy Ghostfolio is using the provided Docker Compose configurations. For a detailed breakdown of the multi-container orchestration and health checks, see [Docker Infrastructure](#11.1).

#### Option 1: Using pre-built images from Docker Hub

```bash
# Create and populate .env file
cp .env.example .env
# Edit .env with your configuration

# Start the services
docker compose -f docker/docker-compose.yml up -d
```

#### Option 2: Building the image locally

```bash
# Build the image using the build configuration
docker compose -f docker/docker-compose.build.yml build

# Start the services
docker compose -f docker/docker-compose.build.yml up -d
```

#### Docker Compose Service Architecture

```mermaid
graph TB
    subgraph "Docker_Compose_Stack"["Docker Compose Stack"]
        GF["ghostfolio (Service)\nImage: ghostfolio/ghostfolio:latest\nPort: 3333:3333"]
        PG["postgres (Service)\nImage: postgres:15-alpine\nContainer: gf-postgres"]
        RD["redis (Service)\nImage: redis:alpine\nContainer: gf-redis"]
    end
    
    GF -->|"depends_on: service_healthy"| PG
    GF -->|"depends_on: service_healthy"| RD
    
    GF -->|"Health check: curl /api/v1/health"| GF
    PG -->|"Health check: pg_isready"| PG
    RD -->|"Health check: redis-cli ping"| RD
    
    Env[".env file"] -.-> GF
    Env -.-> PG
    Env -.-> RD
```

Sources: [docker/docker-compose.yml:1-73](), [docker/docker-compose.build.yml:1-21](), [README.md:78-84]()

## Docker Image Architecture

The Ghostfolio Docker image uses a multi-stage build process to create an optimized production image based on `node:22-slim`. It compiles the Nx workspace and prepares the `dist` artifacts for the NestJS API and Angular frontend.

```mermaid
flowchart TD
    subgraph "Dockerfile_Build_Stages"["Dockerfile Build Stages"]
        Builder["builder stage (node:22-slim)\nNX_DAEMON=false"]
        Final["final stage (node:22-slim)\nNODE_ENV=production"]
        
        Builder -->|"npm install"| Deps["node_modules"]
        Deps -->|"npm run build:production"| Artifacts["dist/apps/api\ndist/apps/client"]
        Artifacts -->|"COPY --from=builder"| Final
        Final -->|"CMD"| Entry["/ghostfolio/entrypoint.sh"]
    end
```

Sources: [Dockerfile:1-66](), [README.md:66-74]()

## Entrypoint Process

When the container starts, `entrypoint.sh` handles database readiness and initialization. This ensures that the PostgreSQL schema is up-to-date before the NestJS server begins accepting traffic.

1.  **Migrations**: Runs `npx prisma migrate deploy` to apply schema changes.
2.  **Seeding**: Runs `npx prisma db seed` to populate initial data.
3.  **Startup**: Executes `node main` to start the API server.

Sources: [docker/entrypoint.sh:1-13](), [Dockerfile:66]()

## Configuration via Environment Variables

Ghostfolio is configured primarily through environment variables. These control database connections, security salts, and feature flags.

### Core Variables

| Variable | Description | Source |
|----------|-------------|--------|
| `ACCESS_TOKEN_SALT` | Salt for access tokens | [README.md:90]() |
| `DATABASE_URL` | Prisma connection string | [README.md:93]() |
| `JWT_SECRET_KEY` | Secret for JSON Web Tokens | [README.md:96]() |
| `REDIS_PASSWORD` | Password for Redis auth | [docker/docker-compose.yml:66]() |

For a complete list of all supported variables and their default values, see [Environment Configuration](#10.1).

## Deployment Targets

Beyond standard Docker deployments, Ghostfolio is supported on several home server ecosystems:

*   **CasaOS**: Community-maintained via Big Bear Tech World.
*   **Home Assistant**: Available as an add-on.
*   **Umbrel / Unraid**: Community-supported app store entries.

Sources: [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html:29-41]()

## CI/CD and Automation

The project utilizes GitHub Actions for automated testing and image publishing.
*   **Code Validation**: Every PR triggers `npm run lint` and `npm test`.
*   **Image Publishing**: Pushes to `main` or new tags trigger multi-arch builds for Docker Hub.

For details on the pipeline configuration, see [CI/CD Pipeline](#11.2).

Sources: [.github/workflows/build-code.yml:1-43](), [.github/workflows/docker-image.yml:1-51]()

---

# Page: Docker Infrastructure

# Docker Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.dev](.env.dev)
- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [apps/api/src/app/redis-cache/redis-cache.module.ts](apps/api/src/app/redis-cache/redis-cache.module.ts)
- [apps/api/src/app/redis-cache/redis-cache.service.ts](apps/api/src/app/redis-cache/redis-cache.service.ts)
- [apps/client/src/app/pages/faq/overview/faq-overview-page.html](apps/client/src/app/pages/faq/overview/faq-overview-page.html)
- [apps/client/src/app/pages/faq/saas/saas-page.html](apps/client/src/app/pages/faq/saas/saas-page.html)
- [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html](apps/client/src/app/pages/faq/self-hosting/self-hosting-page.html)
- [docker/docker-compose.build.yml](docker/docker-compose.build.yml)
- [docker/docker-compose.dev.yml](docker/docker-compose.dev.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)

</details>



## Purpose and Scope

This document details the Docker-based deployment infrastructure for Ghostfolio, including the multi-stage `Dockerfile` build process, Docker Compose orchestration configurations, container startup sequences, health check mechanisms, and security hardening measures. It covers the containerized architecture with three services (`ghostfolio`, `postgres`, and `redis`) and their inter-dependencies.

For information about CI/CD pipelines and automated Docker image builds, see [CI/CD Pipeline](#11.2). For environment variable configuration details beyond Docker-specific settings, see [Environment Configuration](#10.1).

## Container Architecture

Ghostfolio's Docker infrastructure consists of three containerized services orchestrated by Docker Compose. The following diagram shows the service topology and dependencies:

Title: Ghostfolio Docker Orchestration Topology
```mermaid
graph TB
    subgraph DockerComposeStack["Docker Compose Stack (name: ghostfolio)"]
        subgraph GhostfolioContainer["ghostfolio container"]
            GhostfolioApp["ghostfolio/ghostfolio:latest<br/>Port: 3333<br/>Node.js 22"]
            Entrypoint["entrypoint.sh<br/>- prisma migrate deploy<br/>- prisma db seed<br/>- node main"]
        end
        
        subgraph PostgresContainer["postgres container (gf-postgres)"]
            PostgresDB["postgres:15-alpine<br/>Port: 5432<br/>Volume: postgres:/var/lib/postgresql/data"]
        end
        
        subgraph RedisContainer["redis container (gf-redis)"]
            RedisCache["redis:alpine<br/>Port: 6379<br/>Command: redis-server --requirepass"]
        end
    end
    
    User["External Users<br/>HTTPS/HTTP"] -->|"Port 3333"| GhostfolioApp
    
    GhostfolioApp -->|"depends_on: service_healthy"| PostgresDB
    GhostfolioApp -->|"depends_on: service_healthy"| RedisCache
    
    GhostfolioApp -->|"DATABASE_URL connection"| PostgresDB
    GhostfolioApp -->|"REDIS_HOST/PORT/PASSWORD"| RedisCache
    
    Entrypoint -->|"Database migrations"| PostgresDB
    
    GhostfolioApp -.->|"Health check:<br/>curl /api/v1/health"| GhostfolioApp
    PostgresDB -.->|"Health check:<br/>pg_isready"| PostgresDB
    RedisCache -.->|"Health check:<br/>redis-cli ping"| RedisCache
```

The `ghostfolio` service depends on both `postgres` and `redis` with health check conditions, ensuring proper startup ordering [docker/docker-compose.yml:16-20](). All services use `restart: unless-stopped` for automatic recovery and security hardening through capability dropping [docker/docker-compose.yml:6-11]().

**Sources:** [docker/docker-compose.yml:1-76](), [Dockerfile:52-66]()

## Multi-Stage Dockerfile Build Process

The `Dockerfile` implements a two-stage build pattern to minimize the final image size and separate build-time dependencies from runtime requirements.

### Stage 1: Builder

Title: Dockerfile Multi-Stage Build: Builder Logic
```mermaid
graph LR
    BuilderStage["builder stage<br/>node:22-slim"]
    
    BuilderStage --> InstallBuildDeps["apt-get update & install<br/>g++, git, make, openssl, python3"]
    InstallBuildDeps --> CopyBasicFiles["COPY package.json<br/>COPY package-lock.json<br/>COPY prisma/schema.prisma"]
    CopyBasicFiles --> NpmInstall["npm install"]
    NpmInstall --> CopySourceCode["COPY apps/ libs/"]
    CopySourceCode --> NxBuild["npm run build:production<br/>NX_DAEMON=false"]
    NxBuild --> DistPrep["WORKDIR dist/apps/api<br/>npm install<br/>npm run database:generate-typings"]
```

The builder stage performs the following operations:

1.  **Base Image Setup**: Uses `node:22-slim` with platform argument support for multi-architecture builds [Dockerfile:1]().
2.  **Build Dependencies**: Installs `g++`, `git`, `make`, `openssl`, and `python3` for native module compilation [Dockerfile:6-12]().
3.  **Dependency Installation**: Copies minimal files first to leverage Docker layer caching, then runs `npm install` [Dockerfile:16-23]().
4.  **Application Build**: Executes production build with `NX_DAEMON=false` [Dockerfile:34]().
5.  **Distribution Preparation**: Prepares `dist/apps/api` with production dependencies and generates Prisma typings [Dockerfile:37-49]().

### Stage 2: Runtime

The runtime stage creates a minimal production image:

| Operation | Description | File Reference |
| :--- | :--- | :--- |
| Base Image | `node:22-slim` with production environment | [Dockerfile:52-54]() |
| Runtime Dependencies | `curl` for health checks, `openssl` for cryptography | [Dockerfile:56-59]() |
| Artifact Copy | Copies built application from `builder` stage | [Dockerfile:61]() |
| Entrypoint Script | Copies `entrypoint.sh` for container initialization | [Dockerfile:62]() |
| User Configuration | Runs as non-root `node` user | [Dockerfile:65]() |
| Port Exposure | Exposes port from `PORT` environment variable (default 3333) | [Dockerfile:64]() |

**Sources:** [Dockerfile:1-67]()

## Docker Compose Configurations

Ghostfolio provides three Docker Compose configurations for different use cases:

### Production Configuration (docker-compose.yml)

Title: Production Service Security and Health Logic
```mermaid
graph TB
    subgraph Services["Services in docker-compose.yml"]
        GhostfolioService["ghostfolio service<br/>Image: ghostfolio/ghostfolio:latest"]
        PostgresService["postgres service<br/>Image: postgres:15-alpine"]
        RedisService["redis service<br/>Image: redis:alpine"]
    end
    
    subgraph SecurityConfig["Security Configuration"]
        CapDrop["cap_drop: ALL"]
        SecurityOpt["security_opt:<br/>no-new-privileges:true"]
        PostgresCaps["postgres cap_add:<br/>CHOWN, SETGID, SETUID, etc."]
    end
    
    subgraph HealthChecks["Health Check Configuration"]
        GhostfolioHealth["curl -f /api/v1/health"]
        PostgresHealth["pg_isready -d DB -U USER"]
        RedisHealth["redis-cli ping"]
    end
    
    GhostfolioService --> CapDrop
    GhostfolioService --> SecurityOpt
    GhostfolioService --> GhostfolioHealth
    
    PostgresService --> CapDrop
    PostgresService --> PostgresCaps
    PostgresService --> SecurityOpt
    PostgresService --> PostgresHealth
    
    RedisService --> CapDrop
    RedisService --> SecurityOpt
    RedisService --> RedisHealth
```

#### Service Configurations

*   **ghostfolio service**: Uses the official image and depends on healthy database/cache [docker/docker-compose.yml:3-25]().
*   **postgres service**: Uses `postgres:15-alpine` with a named volume for persistence [docker/docker-compose.yml:27-50]().
*   **redis service**: Uses `redis:alpine`, password-protected via `--requirepass` [docker/docker-compose.yml:52-72]().

### Build Configuration (docker-compose.build.yml)

The build variant extends the production configuration to build images locally [docker/docker-compose.build.yml:1-24](). It uses the parent directory as the build context and tags the image as `ghostfolio/ghostfolio:local` [docker/docker-compose.build.yml:4-5]().

### Development Configuration (docker-compose.dev.yml)

The development variant provides only database and cache services [docker/docker-compose.dev.yml:1-21](). It maps standard ports (`5432` for Postgres, `6379` for Redis) to the host to allow local application development against containerized dependencies [docker/docker-compose.dev.yml:9-17]().

**Sources:** [docker/docker-compose.yml:1-76](), [docker/docker-compose.build.yml:1-24](), [docker/docker-compose.dev.yml:1-21]()

## Container Startup and Initialization

The `entrypoint.sh` script orchestrates the container initialization sequence:

Title: Container Entrypoint Lifecycle
```mermaid
graph TD
    Start["Container Start<br/>CMD: entrypoint.sh"]
    
    Start --> Migration["npx prisma migrate deploy<br/>Apply database migrations"]
    Migration --> Seed["npx prisma db seed<br/>Initialize default data"]
    Seed --> StartServer["exec node main<br/>Start NestJS application"]
    
    StartServer --> APIReady["API Server Ready<br/>Port 3333"]
```

1.  **Database Migrations**: `npx prisma migrate deploy` applies pending schema changes [docker/entrypoint.sh:6]().
2.  **Database Seeding**: `npx prisma db seed` populates initial data [docker/entrypoint.sh:9]().
3.  **Server Start**: `exec node main` replaces the shell process with the Node.js application for proper signal handling [docker/entrypoint.sh:12]().

**Sources:** [docker/entrypoint.sh:1-13]()

## Health Check Configuration

Each service implements health checks to ensure proper startup ordering and availability monitoring:

*   **Ghostfolio Application**: Checks the internal health endpoint `http://localhost:3333/api/v1/health` via `curl` [docker/docker-compose.yml:22]().
*   **PostgreSQL**: Uses `pg_isready` with the configured `POSTGRES_DB` and `POSTGRES_USER` [docker/docker-compose.yml:44-45]().
*   **Redis**: Uses `redis-cli` with the `REDIS_PASSWORD` to verify connectivity [docker/docker-compose.yml:68-69]().

The application's `RedisCacheService` also includes an internal `isHealthy()` method that performs a test `set` and `get` operation to verify cache availability [apps/api/src/app/redis-cache/redis-cache.service.ts:77-112]().

**Sources:** [docker/docker-compose.yml:21-72](), [apps/api/src/app/redis-cache/redis-cache.service.ts:77-112]()

## Security Configuration

All services implement defense-in-depth security measures:

1.  **Capability Management**: Services drop `ALL` capabilities by default [docker/docker-compose.yml:8-9](). Postgres adds specific required capabilities like `CHOWN` and `SETUID` [docker/docker-compose.yml:33-38]().
2.  **Privilege Restriction**: `no-new-privileges:true` is set for all containers to prevent escalation [docker/docker-compose.yml:11, 40, 60]().
3.  **Non-root User**: The Ghostfolio application runs as the `node` user [Dockerfile:65](). Redis runs as user `999:1000` [docker/docker-compose.yml:56]().

**Sources:** [docker/docker-compose.yml:8-60](), [Dockerfile:65]()

## Environment Variables

The Docker infrastructure requires environment variables sourced from `.env` files.

| Variable | Description | Source |
| :--- | :--- | :--- |
| `DATABASE_URL` | Connection string for Postgres | [.env.example:15]() |
| `REDIS_HOST` | Hostname for Redis service | [.env.example:4]() |
| `REDIS_PASSWORD` | Password for Redis authentication | [.env.example:6]() |
| `JWT_SECRET_KEY` | Secret for JSON Web Tokens | [.env.example:16]() |

The `RedisCacheModule` uses these variables to configure the Redis store via `createKeyv` [apps/api/src/app/redis-cache/redis-cache.module.ts:16-29]().

**Sources:** [.env.example:1-17](), [apps/api/src/app/redis-cache/redis-cache.module.ts:13-35]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-code.yml](.github/workflows/build-code.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.gitignore](.gitignore)
- [.nvmrc](.nvmrc)
- [.prettierignore](.prettierignore)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [apps/api/src/app/endpoints/assets/assets.module.ts](apps/api/src/app/endpoints/assets/assets.module.ts)
- [apps/api/src/assets/site.webmanifest](apps/api/src/assets/site.webmanifest)
- [apps/api/src/environments/environment.prod.ts](apps/api/src/environments/environment.prod.ts)
- [apps/api/src/environments/environment.ts](apps/api/src/environments/environment.ts)
- [apps/client/localhost.cert](apps/client/localhost.cert)
- [apps/client/localhost.pem](apps/client/localhost.pem)
- [nx.json](nx.json)

</details>



## Purpose and Scope

This document describes Ghostfolio's Continuous Integration and Continuous Deployment (CI/CD) pipeline, which automates code quality checks, testing, building, and Docker image publication. The pipeline is implemented using GitHub Actions and produces multi-architecture Docker images published to Docker Hub.

For information about running the built Docker images and local deployment setup, see **11.1 Docker Infrastructure**. For details about the application's configuration system, see **10. Configuration System**.

## Overview

The CI/CD pipeline consists of two primary GitHub Actions workflows that automate different stages of the software delivery process:

### Pipeline Workflow Architecture

```mermaid
graph TB
    subgraph "Code Repository"
        PR["Pull Request"]
        Tag["Git Tag<br/>(e.g., 1.2.3)"]
        Dispatch["workflow_dispatch"]
    end
    
    subgraph "GitHub Actions"
        BuildWorkflow["build-code.yml<br/>Code Quality & Build"]
        DockerWorkflow["docker-image.yml<br/>Docker Image CD"]
    end
    
    subgraph "Build Stages"
        Lint["npm run lint"]
        Format["npm run format:check"]
        Test["npm test"]
        Build["npm run build:production"]
    end
    
    subgraph "Docker Build Stages"
        QEMU["Setup QEMU"]
        Buildx["Setup Buildx"]
        MultiArch["Build and Push<br/>linux/amd64, linux/arm/v7, linux/arm64"]
    end
    
    subgraph "Artifact Registry"
        DockerHub["Docker Hub<br/>ghostfolio/ghostfolio"]
    end
    
    PR -->|triggers| BuildWorkflow
    Dispatch -->|triggers| BuildWorkflow
    Tag -->|triggers| DockerWorkflow
    PR -->|triggers main branch| DockerWorkflow
    
    BuildWorkflow --> Lint
    BuildWorkflow --> Format
    BuildWorkflow --> Test
    BuildWorkflow --> Build
    
    DockerWorkflow --> QEMU
    DockerWorkflow --> Buildx
    DockerWorkflow --> MultiArch
    
    MultiArch -->|push on tag| DockerHub
```

**Sources:** [.github/workflows/build-code.yml:1-6](), [.github/workflows/docker-image.yml:1-10]()

## GitHub Actions Workflows

### Build Code Workflow

The `build-code.yml` workflow ensures code quality and correctness on every pull request. It runs a comprehensive suite of checks before any code is merged.

**Trigger Conditions:**
- Pull requests to any branch [.github/workflows/build-code.yml:4]()
- Manual workflow dispatch [.github/workflows/build-code.yml:5]()

**Workflow Steps:**

| Step | Command | Purpose |
|------|---------|---------|
| Checkout | `actions/checkout@v4` | Fetch repository code with full history [.github/workflows/build-code.yml:18-21]() |
| Setup Node.js | `actions/setup-node@v4` | Install Node.js 22.22.1 with npm cache [.github/workflows/build-code.yml:23-27]() |
| Install Dependencies | `npm ci` | Clean install of all dependencies [.github/workflows/build-code.yml:29-30]() |
| Lint | `npm run lint` | Check code style and potential errors [.github/workflows/build-code.yml:32-33]() |
| Format Check | `npm run format:check` | Verify code formatting compliance [.github/workflows/build-code.yml:35-36]() |
| Test | `npm test` | Execute unit and integration tests [.github/workflows/build-code.yml:38-39]() |
| Build | `npm run build:production` | Compile application for production [.github/workflows/build-code.yml:41-42]() |

The workflow uses a matrix strategy to support testing against Node.js version 22.22.1 [.github/workflows/build-code.yml:13-16](), aligning with the project's requirement for Node.js `>=22.18.0` [DEVELOPMENT.md:8]().

**Sources:** [.github/workflows/build-code.yml:1-43](), [DEVELOPMENT.md:8]()

### Docker Image Workflow

The `docker-image.yml` workflow builds and publishes multi-architecture Docker images to Docker Hub. This workflow implements the continuous deployment aspect of the pipeline.

**Trigger Conditions:**
- Git tags matching semantic versioning pattern `*.*.*` [.github/workflows/docker-image.yml:4-6]()
- Pull requests to the `main` branch [.github/workflows/docker-image.yml:7-9]()

**Version Tagging Strategy:**
The workflow uses `docker/metadata-action@v4` to automatically generate Docker image tags from Git tags [.github/workflows/docker-image.yml:18-26]():
- `type=semver,pattern={{major}}` (e.g., `ghostfolio/ghostfolio:2`)
- `type=semver,pattern={{version}}` (e.g., `ghostfolio/ghostfolio:2.1.0`)

**Multi-architecture Support:**
The Docker build process supports three target architectures [.github/workflows/docker-image.yml:45]():
- `linux/amd64`
- `linux/arm/v7`
- `linux/arm64`

This is achieved using **QEMU** [.github/workflows/docker-image.yml:27-28]() and **Docker Buildx** [.github/workflows/docker-image.yml:30-32]().

**Authentication:**
Docker Hub authentication is performed using repository secrets `DOCKER_HUB_USERNAME` and `DOCKER_HUB_ACCESS_TOKEN` [.github/workflows/docker-image.yml:34-39](). Authentication and image pushing are skipped for pull request events [.github/workflows/docker-image.yml:35](), [.github/workflows/docker-image.yml:46]().

**Sources:** [.github/workflows/docker-image.yml:1-51]()

## Development Setup and Environment

The repository provides a structured path for local development that mirrors the CI/CD environment requirements.

### Local Development Flow

```mermaid
graph LR
    subgraph "Environment Setup"
        Env["cp .env.dev .env"]
        Install["npm install"]
        DockerDev["docker compose -f<br/>docker/docker-compose.dev.yml up -d"]
    end
    
    subgraph "Database Initialization"
        DBSetup["npm run database:setup"]
        DBPush["npm run database:push"]
    end
    
    subgraph "Application Services"
        Server["npm run start:server"]
        Client["npm run start:client"]
        Storybook["npm run start:storybook"]
    end
    
    Env --> Install
    Install --> DockerDev
    DockerDev --> DBSetup
    DBSetup --> Server
    DBSetup --> Client
    Client --> Storybook
    DBPush -.-> DBSetup
```

**Sources:** [DEVELOPMENT.md:10-43]()

### Build and Test Commands

The following commands are utilized both locally and within GitHub Actions:

- **Testing:** `npm test` [DEVELOPMENT.md:55](). This triggers Jest as configured in `nx.json` [.nx.json:93-105]().
- **Linting:** `npm run lint` [.github/workflows/build-code.yml:33]().
- **Production Build:** `npm run build:production` [.github/workflows/build-code.yml:42]().
- **Database Synchronization:** `npm run database:push` [DEVELOPMENT.md:50](). This is used to keep the Prisma schema in sync with the local database during prototyping [DEVELOPMENT.md:103-107]().

**Sources:** [DEVELOPMENT.md:50-55](), [.github/workflows/build-code.yml:33-42](), [nx.json:93-105]()

## Build Configuration (Nx)

Ghostfolio uses Nx for build orchestration and caching. The `nx.json` file defines target defaults and caching behavior for CI/CD efficiency.

### Nx Target Configuration

| Target | Cache | Inputs |
|--------|-------|--------|
| `build` | Yes | `production`, `^production` [.nx.json:71-75]() |
| `test` | Yes | `default`, `^production`, `jest.preset.js` [.nx.json:93-95]() |
| `lint` | Yes | N/A [.nx.json:90-92]() |
| `e2e` | Yes | `default`, `^production` [.nx.json:76-79]() |

The `production` named input excludes test files, stories, and configuration files like `eslint.config.cjs` and `jest.config.ts` to ensure that changes to tests do not invalidate production build caches [.nx.json:114-125]().

**Sources:** [nx.json:70-126]()

## Environment-Specific Builds

The application utilizes environment files to distinguish between development and production builds.

- **Development:** Uses `apps/api/src/environments/environment.ts`, where `production` is `false` and the `rootUrl` points to `https://${DEFAULT_HOST}:4200` [apps/api/src/environments/environment.ts:3-7]().
- **Production:** Uses `apps/api/src/environments/environment.prod.ts`, where `production` is `true`. The version is dynamically injected from `process.env.npm_package_version` [apps/api/src/environments/environment.prod.ts:3-7]().

**Sources:** [apps/api/src/environments/environment.ts:1-7](), [apps/api/src/environments/environment.prod.ts:1-8]()

## SSL for Local Development

To maintain parity with production-like environments (HTTPS), developers can generate local certificates for the client:

```bash
openssl req -x509 -newkey rsa:2048 -nodes -keyout apps/client/localhost.pem -out apps/client/localhost.cert -days 365 \
  -subj "/C=CH/ST=State/L=City/O=Organization/OU=Unit/CN=localhost"
```

These certificates are used by the Angular dev server to serve the application over HTTPS at `https://localhost:4200`.

**Sources:** [DEVELOPMENT.md:115-123](), [apps/client/localhost.cert:1-20](), [apps/client/localhost.pem:1-28]()

---

# Page: Routing and SEO

# Routing and SEO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/endpoints/sitemap/sitemap.controller.ts](apps/api/src/app/endpoints/sitemap/sitemap.controller.ts)
- [apps/api/src/app/endpoints/sitemap/sitemap.module.ts](apps/api/src/app/endpoints/sitemap/sitemap.module.ts)
- [apps/api/src/app/endpoints/sitemap/sitemap.service.ts](apps/api/src/app/endpoints/sitemap/sitemap.service.ts)
- [apps/api/src/assets/sitemap.xml](apps/api/src/assets/sitemap.xml)
- [apps/api/src/middlewares/html-template.middleware.ts](apps/api/src/middlewares/html-template.middleware.ts)
- [apps/client/src/app/app.component.html](apps/client/src/app/app.component.html)
- [apps/client/src/app/app.component.ts](apps/client/src/app/app.component.ts)
- [apps/client/src/app/components/header/header.component.html](apps/client/src/app/components/header/header.component.html)
- [apps/client/src/app/components/header/header.component.ts](apps/client/src/app/components/header/header.component.ts)
- [apps/client/src/app/core/auth.guard.ts](apps/client/src/app/core/auth.guard.ts)
- [apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.component.ts](apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.component.ts)
- [apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.html](apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.html)
- [apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.scss](apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.scss)
- [apps/client/src/app/pages/blog/2025/09/hacktoberfest-2025/hacktoberfest-2025-page.component.ts](apps/client/src/app/pages/blog/2025/09/hacktoberfest-2025/hacktoberfest-2025-page.component.ts)
- [apps/client/src/app/pages/blog/2025/09/hacktoberfest-2025/hacktoberfest-2025-page.html](apps/client/src/app/pages/blog/2025/09/hacktoberfest-2025/hacktoberfest-2025-page.html)
- [apps/client/src/app/pages/blog/2025/11/black-weeks-2025/black-weeks-2025-page.component.ts](apps/client/src/app/pages/blog/2025/11/black-weeks-2025/black-weeks-2025-page.component.ts)
- [apps/client/src/app/pages/blog/2025/11/black-weeks-2025/black-weeks-2025-page.html](apps/client/src/app/pages/blog/2025/11/black-weeks-2025/black-weeks-2025-page.html)
- [apps/client/src/app/pages/blog/blog-page.html](apps/client/src/app/pages/blog/blog-page.html)
- [apps/client/src/app/pages/faq/overview/faq-overview-page.component.ts](apps/client/src/app/pages/faq/overview/faq-overview-page.component.ts)
- [apps/client/src/app/pages/faq/saas/saas-page.component.ts](apps/client/src/app/pages/faq/saas/saas-page.component.ts)
- [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.component.ts](apps/client/src/app/pages/faq/self-hosting/self-hosting-page.component.ts)
- [apps/client/src/app/pages/resources/resources-page.component.ts](apps/client/src/app/pages/resources/resources-page.component.ts)
- [apps/client/src/app/pages/resources/resources-page.html](apps/client/src/app/pages/resources/resources-page.html)
- [apps/client/src/app/pages/resources/resources-page.scss](apps/client/src/app/pages/resources/resources-page.scss)
- [apps/client/src/assets/images/blog/black-weeks-2025.jpg](apps/client/src/assets/images/blog/black-weeks-2025.jpg)
- [apps/client/src/assets/images/blog/hacktoberfest-2025.png](apps/client/src/assets/images/blog/hacktoberfest-2025.png)
- [apps/client/src/assets/privacy-policy.md](apps/client/src/assets/privacy-policy.md)
- [apps/client/src/assets/robots.txt](apps/client/src/assets/robots.txt)
- [libs/common/src/lib/routes/routes.ts](libs/common/src/lib/routes/routes.ts)

</details>



This document provides a technical overview of Ghostfolio's routing architecture and Search Engine Optimization (SEO) implementation. It covers Angular routing, `AuthGuard` route protection, backend routing configuration, HTML template middleware for SEO metadata injection, and multi-language support.

## Overview

Ghostfolio implements a comprehensive routing system that spans both the Angular frontend and NestJS backend. The system handles:

- Client-side Angular routing with lazy-loaded modules.
- Route protection and redirection logic via `AuthGuard`.
- Multi-language URL support with localized routes defined in a shared configuration.
- Backend static file serving with automatic language detection via headers.
- Server-side HTML template middleware for dynamic SEO metadata injection.
- Sitemap generation for search engine crawlers.

The routing architecture is designed to support SEO best practices while providing a seamless single-page application experience.

**Architecture Overview**

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Browser Request"]
        AngularRouter["Angular Router"]
        AuthGuard["AuthGuard [apps/client/src/app/core/auth.guard.ts]"]
        Components["Route Components"]
    end
    
    subgraph "Backend Layer"
        ExpressServer["Express Server"]
        ServeStatic["ServeStaticModule"]
        HtmlMiddleware["HtmlTemplateMiddleware [apps/api/src/middlewares/html-template.middleware.ts]"]
    end
    
    Browser -->|"GET /"| ExpressServer
    ExpressServer -->|"301 redirect"| Browser
    Browser -->|"GET /en"| ServeStatic
    ServeStatic -->|"index.html"| HtmlMiddleware
    HtmlMiddleware -->|"Inject metadata"| Browser
    Browser -->|"Load Angular"| AngularRouter
    AngularRouter -->|"canActivate"| AuthGuard
    AuthGuard -->|"Authorized"| Components
    AuthGuard -->|"Unauthorized"| AngularRouter
```

Sources: [apps/api/src/middlewares/html-template.middleware.ts:1-175](), [apps/client/src/app/core/auth.guard.ts:1-110](), [apps/client/src/app/app.component.ts:117-125]()

## Backend Routing Configuration

The backend routing configuration is handled by the NestJS application and includes several key components for serving the Angular application and handling language-based routing.

### Global Prefix and Route Exclusions

The NestJS application configures a global API prefix of `/api`, with specific exclusions for non-API routes. This ensures that API endpoints are versioned and separated from static content.

### Static File Serving with Language Detection

The `ServeStaticModule` is configured to serve the Angular client application from the `client` directory. When a user visits the root path `/`, the server reads the `Accept-Language` header, extracts the primary language code, and validates it against `SUPPORTED_LANGUAGE_CODES`. If valid, it returns a `301 Moved Permanently` redirect to the appropriate language path (e.g., `/en`, `/de`).

### API Versioning

The application enables URI-based API versioning, allowing for versioned API endpoints like `/api/v1/portfolio` while maintaining backward compatibility.

## AuthGuard Route Protection

The `AuthGuard` class implements Angular's `CanActivate` interface to protect routes and manage user authentication flow. It is located at [apps/client/src/app/core/auth.guard.ts:16-109]().

### Route Protection Flow

**AuthGuard Decision Tree**

```mermaid
graph TB
    Start["AuthGuard.canActivate()"] --> FetchUser["UserService.get()"]
    
    FetchUser -->|Success| CheckLang["Check user language<br/>vs document.lang"]
    FetchUser -->|Error| CheckUTM["Check utm_source"]
    
    CheckUTM -->|"ios"| RedirectDemo["Navigate to /demo"]
    CheckUTM -->|"trusted-web-activity"| RedirectRegister["Navigate to /register"]
    CheckUTM -->|"Other"| CheckPublic["Check if publicRoute"]
    
    CheckPublic -->|"Yes"| Allow["resolve(true)"]
    CheckPublic -->|"No"| CheckStart["state.url === '/start'?"]
    
    CheckStart -->|"Yes"| Allow
    CheckStart -->|"No"| RedirectStart["Navigate to /start"]
    
    CheckLang -->|"Mismatch"| UpdateLang["putUserSetting()<br/>reload page"]
    CheckLang -->|"Match"| CheckHome["state.url starts with /home?"]
    
    CheckHome -->|"Yes + ZEN mode"| RedirectZen["Navigate to /zen"]
    CheckHome -->|"No"| CheckStartAuth["state.url starts with /start?"]
    
    CheckStartAuth -->|"Yes + ZEN mode"| RedirectZen
    CheckStartAuth -->|"Yes + DEFAULT mode"| RedirectHome["Navigate to /home"]
    CheckStartAuth -->|"No"| CheckZen["state.url starts with /zen?"]
    
    CheckZen -->|"Yes + DEFAULT mode"| RedirectHome
    CheckZen -->|"No"| Allow
```

Sources: [apps/client/src/app/core/auth.guard.ts:24-108](), [libs/common/src/lib/routes/routes.ts:18-270]()

### Key Guard Behaviors

*   **UTM Source Handling**: The guard captures `utm_source` query parameters and stores them via `SettingsStorageService` [apps/client/src/app/core/auth.guard.ts:25-29]().
*   **Public Route Access**: Access is allowed to routes defined in `publicRoutes` without authentication [apps/client/src/app/core/auth.guard.ts:42-53]().
*   **Language Synchronization**: If an authenticated user's language setting differs from the current document language, the guard updates the setting and reloads the page [apps/client/src/app/core/auth.guard.ts:65-79]().
*   **View Mode Routing**: The guard enforces routing based on the user's `viewMode` (e.g., redirecting `/home` to `/zen` if the user prefers Zen mode) [apps/client/src/app/core/auth.guard.ts:80-103]().

## HTML Template Middleware for SEO

The `HtmlTemplateMiddleware` class is a NestJS middleware that dynamicallly injects SEO metadata into the HTML template before serving it to the client.

### Metadata Injection Logic

The middleware intercepts page requests (excluding API and static file requests) and performs the following:

1.  **Language Resolution**: Determines the `languageCode` from the URL path [apps/api/src/middlewares/html-template.middleware.ts:115-120]().
2.  **Template Retrieval**: Fetches the pre-loaded `index.html` for that language from `indexHtmlMap` [apps/api/src/middlewares/html-template.middleware.ts:134]().
3.  **Metadata Interpolation**: Uses `I18nService` to fetch translations for `metaDescription`, `metaKeywords`, and `slogan`. It also checks a local `locales` map for path-specific metadata (like blog post titles and images) [apps/api/src/middlewares/html-template.middleware.ts:139-155]().

**HtmlTemplateMiddleware Metadata Mapping**

| Path Example | Feature Graphic | Title Source |
| :--- | :--- | :--- |
| `/en/blog/2023/09/ghostfolio-2` | `assets/images/blog/ghostfolio-2.jpg` | `Announcing Ghostfolio 2.0 - Ghostfolio` |
| `/en/blog/2025/11/black-weeks-2025` | `assets/images/blog/black-weeks-2025.jpg` | `Black Weeks 2025 - Ghostfolio` |
| Default | `assets/cover.png` | `Ghostfolio - [Slogan Translation]` |

Sources: [apps/api/src/middlewares/html-template.middleware.ts:18-87](), [apps/api/src/middlewares/html-template.middleware.ts:134-155]()

## Sitemap and Robots.txt

Ghostfolio automates sitemap generation to ensure search engines can discover all public pages and blog posts.

### Sitemap Generation

The `SitemapService` [apps/api/src/app/endpoints/sitemap/sitemap.service.ts:11-242]() aggregates URLs from:
1.  **Public Routes**: All routes defined in `publicRoutes` across all supported languages [apps/api/src/app/endpoints/sitemap/sitemap.service.ts:184-199]().
2.  **Blog Posts**: A hardcoded list of blog post paths [apps/api/src/app/endpoints/sitemap/sitemap.service.ts:20-137]().
3.  **Personal Finance Tools**: Dynamic routes generated from the `personalFinanceTools` configuration [apps/api/src/app/endpoints/sitemap/sitemap.service.ts:139-182]().

The final XML is generated using a template located at [apps/api/src/assets/sitemap.xml:1-10]().

### Robots.txt

A `robots.txt` file is provided to guide crawlers, typically pointing to the sitemap location.

Sources: [apps/api/src/app/endpoints/sitemap/sitemap.service.ts:1-242](), [apps/api/src/assets/sitemap.xml:1-10]()

## Multi-language Routing

Ghostfolio supports 11 languages, with routing logic shared between the frontend and backend.

### Localized Route Definitions

Routes are defined in `libs/common/src/lib/routes/routes.ts` using Angular's `$localize` for path segments. This allows for URLs like `/en/about` and `/de/ueber-uns`.

```typescript
export const publicRoutes = {
  about: {
    path: $localize`:kebab-case@@routes.about:about`,
    routerLink: ['/' + $localize`:kebab-case@@routes.about:about`],
    // ...
  }
}
```

### Language Synchronization in Client

The `GfAppComponent` monitors route changes and updates UI state such as `currentRoute` and `currentSubRoute`. It also determines whether to show filters or date range pickers based on the active route [apps/client/src/app/app.component.ts:117-160]().

**Route State Management**

```mermaid
graph LR
    subgraph "GfAppComponent [apps/client/src/app/app.component.ts]"
        RouterEvents["router.events (NavigationEnd)"]
        ParseURL["router.parseUrl()"]
        UpdateState["Update currentRoute & currentSubRoute"]
        Permissions["Update hasPermissionToChangeFilters"]
    end

    RouterEvents --> ParseURL
    ParseURL --> UpdateState
    UpdateState --> Permissions
```

Sources: [libs/common/src/lib/routes/routes.ts:174-270](), [apps/client/src/app/app.component.ts:117-160]()

---

# Page: Utility Functions and Helpers

# Utility Functions and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/project.json](apps/api/project.json)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-buy.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-buy.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell-in-two-activities.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell-in-two-activities.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btceur.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btceur.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd-buy-and-sell-partially.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd-buy-and-sell-partially.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-googl-buy.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-googl-buy.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-msft-buy-with-dividend.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-msft-buy-with-dividend.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell-partially.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell-partially.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-valuable.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-valuable.spec.ts)
- [apps/api/src/helper/object.helper.ts](apps/api/src/helper/object.helper.ts)
- [apps/client/project.json](apps/client/project.json)
- [apps/client/src/app/pages/features/features-page.html](apps/client/src/app/pages/features/features-page.html)
- [apps/client/tsconfig.json](apps/client/tsconfig.json)
- [libs/common/eslint.config.cjs](libs/common/eslint.config.cjs)
- [libs/common/project.json](libs/common/project.json)
- [libs/common/src/lib/class-transformer.ts](libs/common/src/lib/class-transformer.ts)
- [libs/common/src/lib/dtos/create-asset-profile.dto.ts](libs/common/src/lib/dtos/create-asset-profile.dto.ts)
- [libs/common/src/lib/helper.ts](libs/common/src/lib/helper.ts)
- [libs/common/src/lib/interfaces/responses/export-response.interface.ts](libs/common/src/lib/interfaces/responses/export-response.interface.ts)
- [libs/common/src/lib/routes/interfaces/internal-route.interface.ts](libs/common/src/lib/routes/interfaces/internal-route.interface.ts)
- [libs/common/src/lib/utils/form.util.ts](libs/common/src/lib/utils/form.util.ts)
- [libs/common/src/lib/utils/index.ts](libs/common/src/lib/utils/index.ts)
- [libs/common/src/lib/validators/is-currency-code.ts](libs/common/src/lib/validators/is-currency-code.ts)
- [libs/common/tsconfig.json](libs/common/tsconfig.json)
- [libs/ui/project.json](libs/ui/project.json)
- [libs/ui/src/lib/no-transactions-info/no-transactions-info.component.html](libs/ui/src/lib/no-transactions-info/no-transactions-info.component.html)
- [libs/ui/src/lib/no-transactions-info/no-transactions-info.component.scss](libs/ui/src/lib/no-transactions-info/no-transactions-info.component.scss)
- [libs/ui/src/lib/no-transactions-info/no-transactions-info.component.ts](libs/ui/src/lib/no-transactions-info/no-transactions-info.component.ts)
- [libs/ui/src/lib/shared/abstract-mat-form-field.ts](libs/ui/src/lib/shared/abstract-mat-form-field.ts)
- [libs/ui/tsconfig.json](libs/ui/tsconfig.json)
- [test/import/ok/500-activities.json](test/import/ok/500-activities.json)
- [test/import/ok/derived-currency.json](test/import/ok/derived-currency.json)
- [test/import/ok/penthouse-apartment.json](test/import/ok/penthouse-apartment.json)
- [test/import/ok/sample.json](test/import/ok/sample.json)
- [test/import/ok/vti-buy-long-history.json](test/import/ok/vti-buy-long-history.json)
- [test/import/ok/without-accounts.json](test/import/ok/without-accounts.json)
- [tsconfig.base.json](tsconfig.base.json)

</details>



## Purpose and Scope

This document covers the common utility functions, helper methods, and shared type definitions used throughout the Ghostfolio codebase. These utilities provide reusable functionality for date/time handling, number formatting, currency operations, data transformation, and UI display logic.

For information about configuration and environment variables, see [Configuration System](#10). For details about data provider architecture and market data processing, see [Data Acquisition System](#5).

**Sources:** [libs/common/src/lib/helper.ts]()

---

## Overview of Utility Modules

The utility layer provides cross-cutting functionality used by both frontend and backend components. The primary utility file is located at [libs/common/src/lib/helper.ts]() and contains over 40 exported functions organized into functional categories.

### Utility Function Categories

```mermaid
graph TB
    HelperLib["libs/common/src/lib/helper.ts<br/>Main Utility Library"]
    
    subgraph "Date & Time"
        DateUtils["Date Utilities"]
        parseDate["parseDate()"]
        getToday["getToday()"]
        getYesterday["getYesterday()"]
        getUtc["getUtc()"]
        resetHours["resetHours()"]
        getStartOfUtcDate["getStartOfUtcDate()"]
        getDateFormatString["getDateFormatString()"]
        getDateFnsLocale["getDateFnsLocale()"]
    end
    
    subgraph "Number & Currency"
        NumUtils["Number/Currency Utilities"]
        extractNumberFromString["extractNumberFromString()"]
        getNumberFormatDecimal["getNumberFormatDecimal()"]
        getNumberFormatGroup["getNumberFormatGroup()"]
        isCurrency["isCurrency()"]
        isDerivedCurrency["isDerivedCurrency()"]
        isRootCurrency["isRootCurrency()"]
        getCurrencyFromSymbol["getCurrencyFromSymbol()"]
    end
    
    subgraph "Data Transformation"
        DataTransform["Data Transformation"]
        encodeDataSource["encodeDataSource()"]
        decodeDataSource["decodeDataSource()"]
        getAssetProfileIdentifier["getAssetProfileIdentifier()"]
        parseSymbol["parseSymbol()"]
        prettifySymbol["prettifySymbol()"]
        groupBy["groupBy()"]
    end
    
    subgraph "Calculation"
        CalcUtils["Calculation Utilities"]
        calculateMovingAverage["calculateMovingAverage()"]
        calculateBenchmarkTrend["calculateBenchmarkTrend()"]
        getSum["getSum()"]
    end
    
    subgraph "UI & Display"
        UIUtils["UI Utilities"]
        getBackgroundColor["getBackgroundColor()"]
        getTextColor["getTextColor()"]
        getCssVariable["getCssVariable()"]
        getEmojiFlag["getEmojiFlag()"]
        resolveFearAndGreedIndex["resolveFearAndGreedIndex()"]
        resolveMarketCondition["resolveMarketCondition()"]
        downloadAsFile["downloadAsFile()"]
    end
    
    subgraph "String Operations"
        StrUtils["String Utilities"]
        capitalize["capitalize()"]
        interpolate["interpolate()"]
    end
    
    HelperLib --> DateUtils
    HelperLib --> NumUtils
    HelperLib --> DataTransform
    HelperLib --> CalcUtils
    HelperLib --> UIUtils
    HelperLib --> StrUtils
    
    DateUtils --> parseDate
    DateUtils --> getToday
    DateUtils --> getYesterday
    DateUtils --> getUtc
    DateUtils --> resetHours
    DateUtils --> getStartOfUtcDate
    DateUtils --> getDateFormatString
    DateUtils --> getDateFnsLocale
    
    NumUtils --> extractNumberFromString
    NumUtils --> getNumberFormatDecimal
    NumUtils --> getNumberFormatGroup
    NumUtils --> isCurrency
    NumUtils --> isDerivedCurrency
    NumUtils --> isRootCurrency
    NumUtils --> getCurrencyFromSymbol
    
    DataTransform --> encodeDataSource
    DataTransform --> decodeDataSource
    DataTransform --> getAssetProfileIdentifier
    DataTransform --> parseSymbol
    DataTransform --> prettifySymbol
    DataTransform --> groupBy
    
    CalcUtils --> calculateMovingAverage
    CalcUtils --> calculateBenchmarkTrend
    CalcUtils --> getSum
    
    UIUtils --> getBackgroundColor
    UIUtils --> getTextColor
    UIUtils --> getCssVariable
    UIUtils --> getEmojiFlag
    UIUtils --> resolveFearAndGreedIndex
    UIUtils --> resolveMarketCondition
    UIUtils --> downloadAsFile
    
    StrUtils --> capitalize
    StrUtils --> interpolate
```

**Sources:** [libs/common/src/lib/helper.ts:1-451]()

---

## Date and Time Utilities

The date utilities provide consistent date handling across the application, with special emphasis on UTC conversion and internationalization support.

### Date Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `DATE_FORMAT` | `'yyyy-MM-dd'` | Standard date format for ISO 8601 dates |
| `DATE_FORMAT_MONTHLY` | `'MMMM yyyy'` | Monthly display format (e.g., "January 2024") |
| `DATE_FORMAT_YEARLY` | `'yyyy'` | Yearly display format |

**Sources:** [libs/common/src/lib/helper.ts:39-41]()

### Core Date Functions

#### `parseDate(date: string): Date`

Parses date strings in multiple formats and converts them to Date objects. Supports the following formats:

- `dd-MM-yyyy`
- `dd/MM/yyyy`
- `dd.MM.yyyy`
- `yyyy-MM-dd`
- `yyyy/MM/dd`
- `yyyy.MM.dd`
- `yyyyMMdd` (compact format)

The function automatically transforms compact 8-digit format (`yyyyMMdd`) into a parseable format by detecting the pattern with regex and inserting delimiters.

**Sources:** [libs/common/src/lib/helper.ts:371-403]()

#### `getToday(): Date`

Returns the current date at UTC midnight (00:00:00.000), ensuring consistent date comparisons across time zones.

**Implementation:** Extracts year, month, and day from the current date and creates a UTC Date object with hours/minutes/seconds set to zero.

**Sources:** [libs/common/src/lib/helper.ts:291-297]()

#### `getYesterday(): Date`

Returns yesterday's date at UTC midnight by calling `getToday()` and subtracting 1 day using `date-fns`'s `subDays` function.

**Sources:** [libs/common/src/lib/helper.ts:311-317]()

#### `getUtc(aDateString: string): Date`

Converts a date string in `yyyy-MM-dd` format to a UTC Date object. Splits the string and manually constructs a UTC date to avoid timezone conversion issues.

**Sources:** [libs/common/src/lib/helper.ts:299-309]()

#### `resetHours(aDate: Date): Date`

Resets the time portion of a date to UTC midnight while preserving the date. Similar to `getStartOfUtcDate()` but works with any input date.

**Sources:** [libs/common/src/lib/helper.ts:418-424]()

#### `getStartOfUtcDate(aDate: Date): Date`

Sets the UTC hours, minutes, seconds, and milliseconds to zero for a given date. Mutates the input date object and returns it.

**Sources:** [libs/common/src/lib/helper.ts:290-294]()

### Internationalization Date Utilities

#### `getDateFnsLocale(aLanguageCode: string): Locale | undefined`

Maps language codes to `date-fns` locale objects for internationalized date formatting. Supports 11 languages:

| Language Code | Locale | Language |
|---------------|--------|----------|
| `ca` | `ca` | Catalan |
| `de` | `de` | German |
| `es` | `es` | Spanish |
| `fr` | `fr` | French |
| `it` | `it` | Italian |
| `ko` | `ko` | Korean |
| `nl` | `nl` | Dutch |
| `pl` | `pl` | Polish |
| `pt` | `pt` | Portuguese |
| `tr` | `tr` | Turkish |
| `uk` | `uk` | Ukrainian |
| `zh` | `zhCN` | Chinese (Simplified) |

**Sources:** [libs/common/src/lib/helper.ts:191-217]()

#### `getDateFormatString(aLocale?: string): string`

Generates a locale-specific date format string (e.g., `dd/MM/yyyy` for UK, `MM/dd/yyyy` for US) by using `Intl.DateTimeFormat` to determine the locale's date component order.

**Sources:** [libs/common/src/lib/helper.ts:220-239]()

#### `getDateWithTimeFormatString(aLocale?: string): string`

Extends `getDateFormatString()` by appending time format `, HH:mm:ss` to create a combined date-time format string.

**Sources:** [libs/common/src/lib/helper.ts:241-243]()

### Date Processing Flow

```mermaid
flowchart TB
    Input["User Input<br/>'2024-01-15' or '15/01/2024'"]
    
    parseDate["parseDate()"]
    CheckLength{"String length<br/>== 8?"}
    TransformCompact["Transform yyyyMMdd<br/>to yyyy-MM-dd"]
    DetectFormat["Detect format using<br/>isMatch() from date-fns"]
    ParseWithFormat["parse(date, format)"]
    ParseISO["parseISO(date)"]
    
    Output["Date Object<br/>2024-01-15T00:00:00Z"]
    
    UTCConversion["UTC Conversion"]
    getUtc["getUtc()"]
    resetHours["resetHours()"]
    getStartOfUtcDate["getStartOfUtcDate()"]
    
    Formatting["Date Formatting"]
    getDateFormatString["getDateFormatString(locale)"]
    getDateFnsLocale["getDateFnsLocale(langCode)"]
    
    Input --> parseDate
    parseDate --> CheckLength
    CheckLength -->|Yes| TransformCompact
    CheckLength -->|No| DetectFormat
    TransformCompact --> DetectFormat
    DetectFormat -->|Format found| ParseWithFormat
    DetectFormat -->|No format| ParseISO
    ParseWithFormat --> Output
    ParseISO --> Output
    
    Output --> UTCConversion
    UTCConversion --> getUtc
    UTCConversion --> resetHours
    UTCConversion --> getStartOfUtcDate
    
    Output --> Formatting
    Formatting --> getDateFormatString
    Formatting --> getDateFnsLocale
```

**Sources:** [libs/common/src/lib/helper.ts:371-403](), [libs/common/src/lib/helper.ts:191-243](), [libs/common/src/lib/helper.ts:290-294]()

---

## Number and Currency Utilities

These utilities handle number parsing, formatting, and currency validation with internationalization support.

### Number Parsing

#### `extractNumberFromString({ locale, value }): number`

Parses numeric values from strings with locale-specific formatting using the `@internationalized/number` library's `NumberParser`. Handles:

- Different decimal separators (`.` vs `,`)
- Different group separators (`,` vs `.` vs `'` vs space)
- Currency symbols and other non-numeric characters

The function removes non-numeric characters (except international formatting characters) before parsing.

**Sources:** [libs/common/src/lib/helper.ts:141-158]()

### Number Formatting

#### `getNumberFormatDecimal(aLocale?: string): string`

Returns the decimal separator character for a given locale by formatting `9999.99` and extracting the decimal part using `Intl.NumberFormat`. Returns `.` for US locale, `,` for most European locales.

**Sources:** [libs/common/src/lib/helper.ts:271-277]()

#### `getNumberFormatGroup(aLocale = getLocale()): string`

Returns the thousands separator character for a given locale. Returns `,` for US locale, `.` for German, `'` for Swiss, or space for some other locales.

**Sources:** [libs/common/src/lib/helper.ts:279-287]()

#### `getLocale(): string`

Returns the user's browser locale using `navigator.language`, falling back to the application's default locale constant.

**Sources:** [libs/common/src/lib/helper.ts:257-259]()

### Currency Validation

#### `isCurrency(aCurrency: string): boolean`

Validates whether a string represents a valid currency code. Returns `true` if the currency is:
- A valid ISO 4217 currency code (e.g., `USD`, `EUR`, `GBP`)
- A derived currency (custom currency types specific to Ghostfolio)

Uses `class-validator`'s `isISO4217CurrencyCode()` for standard currency validation.

**Sources:** [libs/common/src/lib/validators/is-currency-code.ts:1-10]()

#### `isDerivedCurrency(aCurrency: string): boolean`

Checks if a currency is a Ghostfolio-specific derived currency. Currently includes:
- `USX` (US Dollar proxy)
- Currencies defined in the `DERIVED_CURRENCIES` configuration array

**Sources:** [libs/common/src/lib/helper.ts:351-359]()

#### `isRootCurrency(aCurrency: string): boolean`

Determines if a currency is a root currency that other derived currencies are based on. Returns `true` if:
- The currency is `USD`
- The currency is a root currency for any defined derived currency

**Sources:** [libs/common/src/lib/helper.ts:361-369]()

#### `getCurrencyFromSymbol(aSymbol = ''): string`

Extracts the currency portion from a symbol by removing the `DEFAULT_CURRENCY` prefix. Used for parsing currency-prefixed asset symbols.

**Sources:** [libs/common/src/lib/helper.ts:187-189]()

### Number and Currency Processing Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        UserInput["User Input<br/>'1,234.56' or '1.234,56'"]
        LocaleDetection["getLocale()"]
        extractNumberFromString["extractNumberFromString()"]
        NumberParser["@internationalized/number<br/>NumberParser"]
    end
    
    subgraph "Formatting"
        FormatDecimal["getNumberFormatDecimal()"]
        FormatGroup["getNumberFormatGroup()"]
        IntlAPI["Intl.NumberFormat API"]
    end
    
    subgraph "Currency Validation"
        CurrencyCheck["isCurrency()"]
        ISO4217Check["isISO4217CurrencyCode()"]
        DerivedCheck["isDerivedCurrency()"]
        RootCheck["isRootCurrency()"]
        DERIVED_CURRENCIES["DERIVED_CURRENCIES config"]
    end
    
    UserInput --> extractNumberFromString
    LocaleDetection --> extractNumberFromString
    extractNumberFromString --> NumberParser
    NumberParser --> ParsedNumber["Parsed Number<br/>1234.56"]
    
    LocaleDetection --> FormatDecimal
    LocaleDetection --> FormatGroup
    FormatDecimal --> IntlAPI
    FormatGroup --> IntlAPI
    IntlAPI --> FormattedOutput["Locale-specific Format<br/>'.' or ','"]
    
    CurrencyString["Currency Code<br/>'USD' or 'USX'"] --> CurrencyCheck
    CurrencyCheck --> ISO4217Check
    CurrencyCheck --> DerivedCheck
    DerivedCheck --> DERIVED_CURRENCIES
    RootCheck --> DERIVED_CURRENCIES
```

**Sources:** [libs/common/src/lib/helper.ts:141-158](), [libs/common/src/lib/helper.ts:257-287](), [libs/common/src/lib/validators/is-currency-code.ts:1-10](), [libs/common/src/lib/helper.ts:351-369]()

---

## Data Transformation Utilities

These utilities handle data encoding, symbol parsing, and object transformations used throughout the application.

### Data Source Encoding

#### `encodeDataSource(aDataSource: DataSource): string | undefined`

Encodes a data source enum value to a hexadecimal string representation using Buffer encoding. Returns `undefined` if the input is falsy.

**Use case:** Used for URL-safe representation of data sources in API endpoints and routing.

**Sources:** [libs/common/src/lib/helper.ts:133-139]()

#### `decodeDataSource(encodedDataSource: string): string | undefined`

Decodes a hexadecimal string back to the original data source string. Returns `undefined` if the input is falsy.

**Sources:** [libs/common/src/lib/helper.ts:100-106]()

### Asset Profile Identification

#### `getAssetProfileIdentifier({ dataSource, symbol }): string`

Creates a unique identifier for an asset profile by combining the data source and symbol with a hyphen separator (e.g., `YAHOO-AAPL` or `MANUAL-CUSTOM_ASSET`).

This identifier format is used consistently across the application for:
- Caching market data
- Lookup keys in maps and indexes
- API endpoint parameters

**Sources:** [libs/common/src/lib/helper.ts:164-169]()

#### `parseSymbol({ dataSource, symbol }): { ticker: string, exchange?: string }`

Parses a symbol string into its ticker and exchange components. Symbols may be formatted as `TICKER.EXCHANGE` (e.g., `VOW3.DE` for Volkswagen on Deutsche Börse).

Special handling for Yahoo Finance: If no exchange is specified and the data source is `YAHOO`, defaults to `US` exchange.

**Sources:** [libs/common/src/lib/helper.ts:405-412]()

#### `prettifySymbol(aSymbol: string): string`

Removes the Ghostfolio scraper API symbol prefix from symbols to display clean ticker names to users. The prefix is defined in `ghostfolioScraperApiSymbolPrefix` configuration.

**Sources:** [libs/common/src/lib/helper.ts:414-416]()

### Generic Data Transformations

#### `groupBy<T, K>(key: K, arr: T[]): Map<T[K], T[]>`

Generic utility function that groups an array of objects by a specified key property. Returns a `Map` where keys are the unique values of the grouping property and values are arrays of objects sharing that key.

**Example use cases:**
- Grouping transactions by account
- Grouping holdings by asset class
- Grouping activities by date

**Sources:** [libs/common/src/lib/helper.ts:319-331]()

#### `getAllActivityTypes(): ActivityType[]`

Returns an array of all possible activity types from the Prisma `ActivityType` enum using `Object.values()`.

**Sources:** [libs/common/src/lib/helper.ts:160-162]()

### Data Transformation Pipeline

```mermaid
flowchart TB
    subgraph "Symbol Processing"
        RawSymbol["Raw Symbol<br/>'AAPL' or 'VOW3.DE'"]
        parseSymbol["parseSymbol()"]
        TickerExchange["{ ticker: 'VOW3',<br/>exchange: 'DE' }"]
        
        ScraperSymbol["Scraper Symbol<br/>'gf-CUSTOM_ASSET'"]
        prettifySymbol["prettifySymbol()"]
        CleanSymbol["Clean Symbol<br/>'CUSTOM_ASSET'"]
    end
    
    subgraph "Asset Identification"
        DataSource["DataSource: 'YAHOO'"]
        Symbol["Symbol: 'AAPL'"]
        getAssetProfileIdentifier["getAssetProfileIdentifier()"]
        Identifier["Asset Profile ID<br/>'YAHOO-AAPL'"]
    end
    
    subgraph "Data Source Encoding"
        SourceEnum["DataSource Enum<br/>'YAHOO'"]
        encodeDataSource["encodeDataSource()"]
        HexEncoded["Hex String<br/>'59414...'"]
        URLParam["URL Parameter<br/>?dataSource=59414..."]
        
        decodeDataSource["decodeDataSource()"]
    end
    
    subgraph "Array Grouping"
        TransactionArray["Transaction[]"]
        groupBy["groupBy('accountId', arr)"]
        GroupedMap["Map<<br/>accountId → Transaction[]<br/>>"]
    end
    
    RawSymbol --> parseSymbol
    parseSymbol --> TickerExchange
    
    ScraperSymbol --> prettifySymbol
    prettifySymbol --> CleanSymbol
    
    DataSource --> getAssetProfileIdentifier
    Symbol --> getAssetProfileIdentifier
    getAssetProfileIdentifier --> Identifier
    
    SourceEnum --> encodeDataSource
    encodeDataSource --> HexEncoded
    HexEncoded --> URLParam
    HexEncoded --> decodeDataSource
    decodeDataSource --> SourceEnum
    
    TransactionArray --> groupBy
    groupBy --> GroupedMap
```

**Sources:** [libs/common/src/lib/helper.ts:100-106](), [libs/common/src/lib/helper.ts:133-139](), [libs/common/src/lib/helper.ts:164-169](), [libs/common/src/lib/helper.ts:319-331](), [libs/common/src/lib/helper.ts:405-416]()

---

## Calculation Utilities

Mathematical and financial calculation utilities for portfolio analysis and performance metrics.

### Statistical Calculations

#### `calculateMovingAverage({ days, prices }): number`

Calculates a simple moving average (SMA) over a specified number of days using the `Big.js` library for precise decimal arithmetic.

**Parameters:**
- `days`: Number of periods for the moving average
- `prices`: Array of `Big` numbers representing prices

**Implementation:** Sums all prices using `reduce()`, divides by the number of days, and returns the result as a number.

**Sources:** [libs/common/src/lib/helper.ts:82-94]()

#### `getSum(aArray: Big[]): Big`

Sums an array of `Big` numbers using precise decimal arithmetic. Returns `Big(0)` for empty or undefined arrays.

**Use case:** Aggregating portfolio values, calculating total investments, summing transaction amounts.

**Sources:** [libs/common/src/lib/helper.ts:296-302]()

### Benchmark Analysis

#### `calculateBenchmarkTrend({ days, historicalData }): BenchmarkTrend`

Analyzes historical market data to determine trend direction by comparing recent and past period moving averages.

**Return values:**
- `'UP'`: Recent period average > past period average
- `'DOWN'`: Recent period average < past period average
- `'NEUTRAL'`: Averages are equal
- `'UNKNOWN'`: Insufficient data (less than 2 × `days` data points)

**Algorithm:**
1. Check if there are at least `2 × days` data points
2. Calculate moving average for most recent `days` period
3. Calculate moving average for the previous `days` period (days ago to 2×days ago)
4. Compare the two averages to determine trend

**Sources:** [libs/common/src/lib/helper.ts:43-79]()

### Calculation Flow Diagram

```mermaid
flowchart TB
    subgraph "Benchmark Trend Analysis"
        HistoricalData["MarketData[]<br/>Historical prices"]
        calculateBenchmarkTrend["calculateBenchmarkTrend()"]
        CheckData{"Enough data?<br/>(>= 2 × days)"}
        
        RecentPeriod["Extract recent<br/>days prices"]
        PastPeriod["Extract past<br/>days prices"]
        
        CalcRecent["calculateMovingAverage()<br/>Recent period"]
        CalcPast["calculateMovingAverage()<br/>Past period"]
        
        Compare{"Compare<br/>averages"}
        
        TrendUp["'UP'"]
        TrendDown["'DOWN'"]
        TrendNeutral["'NEUTRAL'"]
        TrendUnknown["'UNKNOWN'"]
    end
    
    subgraph "Sum Calculation"
        BigArray["Big[] Array<br/>[10.5, 20.3, 15.7]"]
        getSum["getSum()"]
        CheckEmpty{"Array empty<br/>or undefined?"}
        ReduceSum["reduce() with<br/>plus() operation"]
        ResultSum["Big(46.5)"]
        ZeroSum["Big(0)"]
    end
    
    HistoricalData --> calculateBenchmarkTrend
    calculateBenchmarkTrend --> CheckData
    CheckData -->|No| TrendUnknown
    CheckData -->|Yes| RecentPeriod
    CheckData -->|Yes| PastPeriod
    
    RecentPeriod --> CalcRecent
    PastPeriod --> CalcPast
    
    CalcRecent --> Compare
    CalcPast --> Compare
    
    Compare -->|Recent > Past| TrendUp
    Compare -->|Recent < Past| TrendDown
    Compare -->|Recent = Past| TrendNeutral
    
    BigArray --> getSum
    getSum --> CheckEmpty
    CheckEmpty -->|Yes| ZeroSum
    CheckEmpty -->|No| ReduceSum
    ReduceSum --> ResultSum
```

**Sources:** [libs/common/src/lib/helper.ts:43-94](), [libs/common/src/lib/helper.ts:296-302]()

---

## UI and Display Utilities

Utilities for user interface rendering, color scheme management, and display formatting.

### Color Scheme Utilities

#### `getBackgroundColor(aColorScheme: ColorScheme): string`

Returns the appropriate background color based on the user's color scheme preference. Checks:
1. Explicit color scheme parameter (`'DARK'` or `'LIGHT'`)
2. System preference via `window.matchMedia('(prefers-color-scheme: dark)')`

Returns the CSS variable value for `--dark-background` or `--light-background`.

**Sources:** [libs/common/src/lib/helper.ts:171-178]()

#### `getTextColor(aColorScheme: ColorScheme): string`

Returns the appropriate text color for the given color scheme. Follows the same logic as `getBackgroundColor()` but returns `--light-primary-text` or `--dark-primary-text`.

Returns color in RGB format as comma-separated values (e.g., `"255, 255, 255"`).

**Sources:** [libs/common/src/lib/helper.ts:304-315]()

#### `getCssVariable(aCssVariable: string): string`

Retrieves the computed value of a CSS custom property (CSS variable) from the document's root element using `getComputedStyle()`.

**Sources:** [libs/common/src/lib/helper.ts:180-184]()

### Display Formatting

#### `getEmojiFlag(aCountryCode: string): string`

Converts an ISO 3166-1 alpha-2 country code (e.g., `US`, `GB`, `DE`) to its corresponding emoji flag representation using Unicode regional indicator symbols.

**Implementation:** Converts each character to uppercase and adds 127397 to its character code to get the regional indicator symbol.

**Example:** `'US'` → `'🇺🇸'`, `'DE'` → `'🇩🇪'`

**Sources:** [libs/common/src/lib/helper.ts:245-254]()

#### `capitalize(aString: string): string`

Capitalizes the first character of a string and converts the rest to lowercase.

**Example:** `'HELLO WORLD'` → `'Hello world'`

**Sources:** [libs/common/src/lib/helper.ts:96-98]()

### Market Indicators

#### `resolveFearAndGreedIndex(aValue: number): object`

Maps a numeric Fear and Greed Index value (0-100) to a descriptive object with emoji, key, and text:

| Value Range | Key | Text | Emoji |
|-------------|-----|------|-------|
| 0-25 | `EXTREME_FEAR` | Extreme Fear | 🥵 |
| 26-45 | `FEAR` | Fear | 😨 |
| 46-55 | `NEUTRAL` | Neutral | 😐 |
| 56-74 | `GREED` | Greed | 😜 |
| 75-100 | `EXTREME_GREED` | Extreme Greed | 🤪 |

**Sources:** [libs/common/src/lib/helper.ts:426-438]()

#### `resolveMarketCondition(aMarketCondition): object`

Returns an emoji representation for market conditions:

| Condition | Emoji |
|-----------|-------|
| `ALL_TIME_HIGH` | 🎉 |
| `BEAR_MARKET` | 🐻 |
| Other | `undefined` |

**Sources:** [libs/common/src/lib/helper.ts:440-450]()

### File Downloads

#### `downloadAsFile({ content, contentType, fileName, format }): void`

Triggers a browser download for dynamically generated content. Creates a temporary anchor element with a Blob URL to initiate the download.

**Parameters:**
- `content`: The data to download (any type)
- `contentType`: MIME type (default: `'text/plain'`)
- `fileName`: Name for the downloaded file
- `format`: Either `'json'` (auto-stringify with formatting) or `'string'`

**Use cases:** Exporting portfolio data, downloading transaction CSVs, saving reports.

**Sources:** [libs/common/src/lib/helper.ts:108-131]()

### String Manipulation

#### `interpolate(template: string, context: any): string`

Performs template string interpolation by replacing placeholders in the format `${path.to.property}` with values from a context object.

**Example:**
```typescript
const template = "Hello ${user.name}, your balance is ${account.balance}";
const context = { user: { name: "Alice" }, account: { balance: 1000 } };
interpolate(template, context); // "Hello Alice, your balance is 1000"
```

**Implementation:** Uses regex to find placeholders, splits the property path by dots, and traverses the context object using `reduce()`.

**Sources:** [libs/common/src/lib/helper.ts:333-341]()

### UI Utility Integration

```mermaid
flowchart TB
    subgraph "Color Scheme Management"
        UserPref["User Preference<br/>ColorScheme"]
        SystemPref["System Preference<br/>prefers-color-scheme"]
        
        getBackgroundColor["getBackgroundColor()"]
        getTextColor["getTextColor()"]
        getCssVariable["getCssVariable()"]
        
        CSSVars["CSS Variables<br/>--dark-background<br/>--light-primary-text"]
        
        ComputedColor["Computed Color<br/>RGB Values"]
    end
    
    subgraph "Display Formatting"
        CountryCode["Country Code<br/>'US'"]
        getEmojiFlag["getEmojiFlag()"]
        FlagEmoji["Emoji Flag<br/>'🇺🇸'"]
        
        FearValue["Fear Index<br/>75"]
        resolveFearAndGreedIndex["resolveFearAndGreedIndex()"]
        FearResult["{emoji: '🤪',<br/>text: 'Extreme Greed'}"]
        
        MarketCond["Market Condition<br/>'BEAR_MARKET'"]
        resolveMarketCondition["resolveMarketCondition()"]
        ConditionEmoji["{emoji: '🐻'}"]
    end
    
    subgraph "File Operations"
        ContentData["Content Data<br/>{portfolio: {...}}"]
        downloadAsFile["downloadAsFile()"]
        BlobCreation["Create Blob"]
        TempURL["Create Object URL"]
        TriggerDownload["Trigger Download"]
    end
    
    subgraph "String Operations"
        Template["Template String<br/>'Hello \${name}'"]
        Context["Context Object<br/>{name: 'Alice'}"]
        interpolate["interpolate()"]
        InterpolatedStr["'Hello Alice'"]
        
        RawString["'hELLO WORLD'"]
        capitalize["capitalize()"]
        CapitalizedStr["'Hello world'"]
    end
    
    UserPref --> getBackgroundColor
    SystemPref --> getBackgroundColor
    UserPref --> getTextColor
    SystemPref --> getTextColor
    
    getBackgroundColor --> getCssVariable
    getTextColor --> getCssVariable
    getCssVariable --> CSSVars
    CSSVars --> ComputedColor
    
    CountryCode --> getEmojiFlag
    getEmojiFlag --> FlagEmoji
    
    FearValue --> resolveFearAndGreedIndex
    resolveFearAndGreedIndex --> FearResult
    
    MarketCond --> resolveMarketCondition
    resolveMarketCondition --> ConditionEmoji
    
    ContentData --> downloadAsFile
    downloadAsFile --> BlobCreation
    BlobCreation --> TempURL
    TempURL --> TriggerDownload
    
    Template --> interpolate
    Context --> interpolate
    interpolate --> InterpolatedStr
    
    RawString --> capitalize
    capitalize --> CapitalizedStr
```

**Sources:** [libs/common/src/lib/helper.ts:96-98](), [libs/common/src/lib/helper.ts:108-131](), [libs/common/src/lib/helper.ts:171-184](), [libs/common/src/lib/helper.ts:245-254](), [libs/common/src/lib/helper.ts:304-315](), [libs/common/src/lib/helper.ts:333-341](), [libs/common/src/lib/helper.ts:426-450]()

---

## Type Definitions and Interfaces

Ghostfolio uses TypeScript extensively for type safety. Common types are centralized in the `libs/common/src/lib/types/` directory.

### Core Type Exports

The main type index at [libs/common/src/lib/types/index.ts]() exports the following type definitions:

| Type | Purpose |
|------|---------|
| `AccessType` | Access control types (VIEW, READ, WRITE) |
| `AccessWithGranteeUser` | Access records with associated user information |
| `AccountWithPlatform` | Account entity joined with platform details |
| `AccountWithValue` | Account entity with computed value |
| `AiPromptMode` | AI assistant prompt types |
| `BenchmarkTrend` | Trend direction: `'UP'`, `'DOWN'`, `'NEUTRAL'`, `'UNKNOWN'` |
| `ColorScheme` | UI color theme: `'DARK'`, `'LIGHT'` |
| `DateRange` | Date range presets (1d, 1w, 1m, ytd, 1y, 5y, max) |
| `FearAndGreedIndexMode` | Fear and Greed Index display modes |
| `Granularity` | Data granularity: day, month, year |
| `GroupBy` | Portfolio grouping options |
| `HoldingType` | Asset holding classification |
| `HoldingsViewMode` | Holdings display mode |
| `Market` | Market/exchange identifiers |
| `MarketAdvanced` | Extended market information |
| `MarketDataPreset` | Market data source presets |
| `MarketState` | Market open/closed state |
| `OrderWithAccount` | Order entity with account relationship |
| `RequestWithUser` | HTTP request with authenticated user |
| `SubscriptionOfferKey` | Subscription tier identifiers |
| `UserWithSettings` | User entity with settings object |
| `ViewMode` | UI view mode (default, zen) |

**Sources:** [libs/common/src/lib/types/index.ts:1-48]()

### User Settings Interface

The `UserSettings` interface defines all user-configurable preferences:

```typescript
interface UserSettings {
  annualInterestRate?: number;
  baseCurrency?: string;
  benchmark?: string;
  colorScheme?: ColorScheme;
  dateRange?: DateRange;
  emergencyFund?: number;
  'filters.accounts'?: string[];
  'filters.assetClasses'?: AssetClass[];
  'filters.dataSource'?: string;
  'filters.symbol'?: string;
  'filters.tags'?: string[];
  holdingsViewMode?: HoldingsViewMode;
  isExperimentalFeatures?: boolean;
  isRestrictedView?: boolean;
  language?: string;
  locale?: string;
  performanceCalculationType?: PerformanceCalculationType;
  projectedTotalAmount?: number;
  retirementDate?: string;
  safeWithdrawalRate?: number;
  savingsRate?: number;
  viewMode?: ViewMode;
  xRayRules?: XRayRulesSettings;
}
```

**Key features:**
- Nested filter properties using dot notation (e.g., `'filters.accounts'`)
- Financial planning fields (emergency fund, retirement date, savings rate)
- UI customization (color scheme, view mode, locale)
- Performance calculation preferences

**Sources:** [libs/common/src/lib/interfaces/user-settings.interface.ts:1-37]()

### User Service Helper Methods

The `UserService` provides helper methods for working with user settings and filters.

#### `getFilters(): Filter[]`

Extracts active filters from user settings and converts them to a standardized `Filter` array format. Processes the following filter types:

- `filters.accounts`: Account-based filtering
- `filters.assetClasses`: Asset class filtering
- `filters.dataSource`: Data source filtering
- `filters.symbol`: Symbol-specific filtering
- `filters.tags`: Tag-based filtering

Each filter is converted to an object with `{ id, type }` structure.

**Sources:** [apps/client/src/app/services/user/user.service.ts:50-90]()

#### `hasFilters(): boolean`

Returns `true` if the user has any active filters configured, `false` otherwise. Simply checks if `getFilters()` returns a non-empty array.

**Sources:** [apps/client/src/app/services/user/user.service.ts:92-94]()

### Type System Integration

```mermaid
graph TB
    subgraph "Type Definitions"
        TypeIndex["libs/common/src/lib/types/<br/>index.ts"]
        
        CoreTypes["Core Types<br/>ColorScheme, DateRange,<br/>ViewMode, Granularity"]
        
        EntityTypes["Entity Types<br/>AccountWithValue,<br/>OrderWithAccount,<br/>UserWithSettings"]
        
        MarketTypes["Market Types<br/>Market, MarketState,<br/>MarketDataPreset"]
        
        UITypes["UI Types<br/>HoldingsViewMode,<br/>BenchmarkTrend"]
    end
    
    subgraph "Interfaces"
        UserSettings["UserSettings<br/>Interface"]
        
        FilterSettings["Filter Settings<br/>filters.accounts<br/>filters.assetClasses<br/>filters.tags"]
        
        UISettings["UI Settings<br/>colorScheme<br/>viewMode<br/>language"]
        
        FinancialSettings["Financial Settings<br/>emergencyFund<br/>savingsRate<br/>retirementDate"]
    end
    
    subgraph "Service Layer"
        UserService["UserService"]
        
        getFilters["getFilters()"]
        hasFilters["hasFilters()"]
        
        FilterArray["Filter[]<br/>{id, type}"]
    end
    
    TypeIndex --> CoreTypes
    TypeIndex --> EntityTypes
    TypeIndex --> MarketTypes
    TypeIndex --> UITypes
    
    UserSettings --> FilterSettings
    UserSettings --> UISettings
    UserSettings --> FinancialSettings
    
    UserService --> getFilters
    UserService --> hasFilters
    
    FilterSettings --> getFilters
    getFilters --> FilterArray
    
    hasFilters --> FilterArray
    
    CoreTypes -.used by.-> UserSettings
    UITypes -.used by.-> UserSettings
```

**Sources:** [libs/common/src/lib/types/index.ts:1-48](), [libs/common/src/lib/interfaces/user-settings.interface.ts:1-37](), [apps/client/src/app/services/user/user.service.ts:50-94]()

---

## Usage Patterns and Best Practices

### Date Handling Best Practices

1.  **Always use UTC functions** for date comparisons and storage to avoid timezone issues:
    *   Use `getToday()`, `getYesterday()`, `getUtc()` instead of `new Date()`
    *   Use `resetHours()` or `getStartOfUtcDate()` to normalize dates

2.  **Parse dates flexibly** with `parseDate()` which handles multiple formats automatically

3.  **Format dates with locale awareness** using `getDateFormatString()` and `getDateFnsLocale()`

### Number and Currency Best Practices

1.  **Use `Big.js` for financial calculations** to avoid floating-point precision errors
    *   All calculation utilities (`calculateMovingAverage()`, `getSum()`) use `Big` internally

2.  **Extract numbers from user input** with `extractNumberFromString()` to handle international formats

3.  **Validate currencies** with `isCurrency()` before processing

### Data Transformation Best Practices

1.  **Create consistent identifiers** using `getAssetProfileIdentifier()` for asset lookups

2.  **Encode/decode data sources** for URL parameters using `encodeDataSource()` and `decodeDataSource()`

3.  **Group data efficiently** with the generic `groupBy()` function instead of manual loops

### UI Utility Best Practices

1.  **Respect user color scheme preferences** by using `getBackgroundColor()` and `getTextColor()` instead of hardcoded colors

2.  **Display international content** using emoji flags with `getEmojiFlag()` and locale-specific formatting

3.  **Provide visual feedback** for market conditions using `resolveFearAndGreedIndex()` and `resolveMarketCondition()`

### Type Safety Best Practices

1.  **Import types from centralized location** (`libs/common/src/lib/types/`) for consistency

2.  **Use TypeScript interfaces** for all data structures, especially `UserSettings`

3.  **Leverage type checking** to catch errors at compile time rather than runtime

**Sources:** [libs/common/src/lib/helper.ts:1-451](), [libs/common/src/lib/types/index.ts:1-48](), [libs/common/src/lib/interfaces/user-settings.interface.ts:1-37]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/api/src/app/app.module.ts](apps/api/src/app/app.module.ts)
- [apps/api/src/app/import/import-data.dto.ts](apps/api/src/app/import/import-data.dto.ts)
- [apps/api/src/app/import/import.controller.ts](apps/api/src/app/import/import.controller.ts)
- [apps/api/src/app/import/import.module.ts](apps/api/src/app/import/import.module.ts)
- [apps/api/src/app/import/import.service.ts](apps/api/src/app/import/import.service.ts)
- [apps/api/src/app/info/info.service.ts](apps/api/src/app/info/info.service.ts)
- [apps/api/src/app/portfolio/portfolio.controller.ts](apps/api/src/app/portfolio/portfolio.controller.ts)
- [apps/api/src/app/portfolio/portfolio.service.ts](apps/api/src/app/portfolio/portfolio.service.ts)
- [apps/api/src/app/subscription/subscription.controller.ts](apps/api/src/app/subscription/subscription.controller.ts)
- [apps/api/src/app/subscription/subscription.service.ts](apps/api/src/app/subscription/subscription.service.ts)
- [apps/api/src/app/user/user.controller.ts](apps/api/src/app/user/user.controller.ts)
- [apps/api/src/app/user/user.service.ts](apps/api/src/app/user/user.service.ts)
- [apps/api/src/main.ts](apps/api/src/main.ts)
- [apps/api/src/models/rule.ts](apps/api/src/models/rule.ts)
- [apps/api/src/models/rules/account-cluster-risk/current-investment.ts](apps/api/src/models/rules/account-cluster-risk/current-investment.ts)
- [apps/api/src/models/rules/account-cluster-risk/single-account.ts](apps/api/src/models/rules/account-cluster-risk/single-account.ts)
- [apps/api/src/models/rules/currency-cluster-risk/base-currency-current-investment.ts](apps/api/src/models/rules/currency-cluster-risk/base-currency-current-investment.ts)
- [apps/api/src/models/rules/currency-cluster-risk/current-investment.ts](apps/api/src/models/rules/currency-cluster-risk/current-investment.ts)
- [apps/api/src/models/rules/emergency-fund/emergency-fund-setup.ts](apps/api/src/models/rules/emergency-fund/emergency-fund-setup.ts)
- [apps/api/src/services/configuration/configuration.service.ts](apps/api/src/services/configuration/configuration.service.ts)
- [apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts](apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts)
- [apps/api/src/services/data-provider/coingecko/coingecko.service.ts](apps/api/src/services/data-provider/coingecko/coingecko.service.ts)
- [apps/api/src/services/data-provider/data-provider.service.ts](apps/api/src/services/data-provider/data-provider.service.ts)
- [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts](apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts)
- [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts](apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts)
- [apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts](apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts)
- [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts](apps/api/src/services/data-provider/interfaces/data-provider.interface.ts)
- [apps/api/src/services/data-provider/manual/manual.service.ts](apps/api/src/services/data-provider/manual/manual.service.ts)
- [apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts](apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts)
- [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts](apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts)
- [apps/api/src/services/interfaces/environment.interface.ts](apps/api/src/services/interfaces/environment.interface.ts)
- [apps/client/src/app/pages/i18n/i18n-page.html](apps/client/src/app/pages/i18n/i18n-page.html)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts](apps/client/src/app/pages/portfolio/allocations/allocations-page.component.ts)
- [apps/client/src/app/pages/portfolio/allocations/allocations-page.html](apps/client/src/app/pages/portfolio/allocations/allocations-page.html)
- [apps/client/src/app/pages/public/public-page.html](apps/client/src/app/pages/public/public-page.html)
- [apps/client/src/locales/messages.ca.xlf](apps/client/src/locales/messages.ca.xlf)
- [apps/client/src/locales/messages.de.xlf](apps/client/src/locales/messages.de.xlf)
- [apps/client/src/locales/messages.es.xlf](apps/client/src/locales/messages.es.xlf)
- [apps/client/src/locales/messages.fr.xlf](apps/client/src/locales/messages.fr.xlf)
- [apps/client/src/locales/messages.it.xlf](apps/client/src/locales/messages.it.xlf)
- [apps/client/src/locales/messages.nl.xlf](apps/client/src/locales/messages.nl.xlf)
- [apps/client/src/locales/messages.pl.xlf](apps/client/src/locales/messages.pl.xlf)
- [apps/client/src/locales/messages.pt.xlf](apps/client/src/locales/messages.pt.xlf)
- [apps/client/src/locales/messages.tr.xlf](apps/client/src/locales/messages.tr.xlf)
- [apps/client/src/locales/messages.xlf](apps/client/src/locales/messages.xlf)
- [apps/client/src/locales/messages.zh.xlf](apps/client/src/locales/messages.zh.xlf)
- [libs/common/src/lib/config.ts](libs/common/src/lib/config.ts)
- [libs/common/src/lib/interfaces/index.ts](libs/common/src/lib/interfaces/index.ts)
- [libs/common/src/lib/interfaces/responses/create-stripe-checkout-session-response.interface.ts](libs/common/src/lib/interfaces/responses/create-stripe-checkout-session-response.interface.ts)
- [libs/common/src/lib/permissions.ts](libs/common/src/lib/permissions.ts)
- [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts](libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [prisma/schema.prisma](prisma/schema.prisma)

</details>



This page defines key terms, jargon, abbreviations, and domain-specific concepts used within the Ghostfolio codebase. Understanding these terms is crucial for new engineers to quickly grasp the system's functionality and architecture.

## Core Concepts

### Activity
An `Activity` represents a transaction or event related to an asset in a user's portfolio. This includes buying, selling, dividends, interest, and other financial operations. The `activities` table in the database stores these records.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:71-79](), [libs/common/src/lib/interfaces/index.ts:40-40]()

### Account
An `Account` is a container for a user's assets, often representing a brokerage account, bank account, or other financial holding. Each activity is associated with an account.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:71-79]()

### Asset Class
A broad category of investments with similar characteristics, such as `Equity`, `Fixed Income`, `Real Estate`, or `Cryptocurrency`. Ghostfolio uses these classifications for portfolio analysis and risk assessment.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:71-79]()

### Asset Sub Class
A more granular classification within an `Asset Class`. For example, within `Equity`, sub-classes could include `Stock`, `ETF`, or `Mutual Fund`. The system also supports `loan` as an asset sub-class.
Sources: [CHANGELOG.md:23-23](), [apps/api/src/app/portfolio/portfolio.service.ts:71-79]()

### Symbol Profile
A `SymbolProfile` contains metadata about a specific financial instrument (e.g., a stock, ETF, or cryptocurrency). This includes its symbol, name, currency, asset class, and the data source from which its market data is retrieved.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:166-167]()

### Data Provider
A `DataProvider` is an external service or API that provides market data (e.g., historical prices, real-time quotes) for financial instruments. Ghostfolio integrates with several data providers like Yahoo Finance, Financial Modeling Prep, EOD Historical Data, CoinGecko, and Alpha Vantage.
Sources: [apps/api/src/services/data-provider/data-provider.service.ts:1-1](), [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:1-1](), [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts:1-1](), [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:1-1](), [apps/api/src/services/data-provider/coingecko/coingecko.service.ts:1-1](), [apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts:1-1]()

### Portfolio
A `Portfolio` represents a collection of a user's financial assets and accounts. The `PortfolioService` is responsible for aggregating and calculating various metrics related to a user's portfolio.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:104-119]()

### Portfolio Calculator
The `PortfolioCalculator` is a component responsible for performing complex calculations on portfolio data, such as performance, returns, and risk metrics. It processes historical data to derive these insights.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:92-92]()

### Filter
`Filter` objects are used throughout the application to narrow down data displayed to the user, such as filtering activities by account, data source, or symbol.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:126-126]()

### I18n (Internationalization)
I18n refers to the process of adapting the application to different languages and regions. Ghostfolio uses XLIFF files (e.g., `messages.es.xlf`, `messages.de.xlf`, `messages.nl.xlf`, `messages.it.xlf`, `messages.pt.xlf`, `messages.fr.xlf`, `messages.tr.xlf`, `messages.pl.xlf`, `messages.ca.xlf`, `messages.zh.xlf`) for translations.
Sources: [apps/client/src/locales/messages.es.xlf:1-1](), [apps/client/src/locales/messages.de.xlf:1-1](), [apps/client/src/locales/messages.nl.xlf:1-1](), [apps/client/src/locales/messages.it.xlf:1-1](), [apps/client/src/locales/messages.pt.xlf:1-1](), [apps/client/src/locales/messages.fr.xlf:1-1](), [apps/client/src/locales/messages.tr.xlf:1-1](), [apps/client/src/locales/messages.pl.xlf:1-1](), [apps/client/src/locales/messages.ca.xlf:1-1](), [apps/client/src/locales/messages.zh.xlf:1-1]()

### Prisma
Prisma is an open-source ORM (Object-Relational Mapper) used by Ghostfolio for database access. It generates a type-safe client for interacting with the database.
Sources: [package.json:20-20](), [package.json:89-89]()

### NestJS
NestJS is a progressive Node.js framework for building efficient, reliable, and scalable server-side applications. Ghostfolio's backend API is built with NestJS.
Sources: [package.json:77-87]()

### Angular
Angular is a platform and framework for building single-page client applications using HTML and TypeScript. Ghostfolio's frontend is built with Angular.
Sources: [package.json:58-68]()

## System Components and Services

### `PortfolioService`
The central service in the backend for managing and calculating portfolio-related data. It orchestrates interactions with other services like `AccountService`, `ActivitiesService`, `DataProviderService`, and `SymbolProfileService`.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:104-119]()

### `DataProviderService`
A service responsible for fetching market data from various external data providers. It abstracts the different provider implementations and includes caching mechanisms.
Sources: [apps/api/src/services/data-provider/data-provider.service.ts:1-1]()

### `SymbolProfileService`
Manages the creation, retrieval, and updating of `SymbolProfile` entities. It's crucial for ensuring accurate metadata for all tracked assets.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:117-117]()

### `UserService`
Handles user-related operations, including authentication, authorization, and managing user settings.
Sources: [apps/api/src/app/user/user.service.ts:1-1]()

### `SubscriptionService`
Manages user subscriptions, integrating with payment providers like Stripe, handling different subscription tiers, and managing feature access based on subscription status.
Sources: [apps/api/src/app/subscription/subscription.service.ts:1-1]()

### `ImportService`
Facilitates the import of financial data (e.g., activities, accounts) from external sources, often in CSV format.
Sources: [apps/api/src/app/import/import.service.ts:1-1]()

### `ConfigurationService`
Provides access to application configuration, including environment variables and feature flags, allowing for dynamic behavior based on deployment settings.
Sources: [apps/api/src/services/configuration/configuration.service.ts:1-1]()

### `Bull Dashboard`
An experimental integration for monitoring and managing background jobs processed by Bull queues, providing a detailed view of job status and progress.
Sources: [CHANGELOG.md:116-117]()

## Data Flow and Interactions

The following diagram illustrates the high-level interaction between core backend services when a user requests portfolio data.

```mermaid
graph TD
    A[Client Request: GET /api/v1/portfolio/details] --> B{PortfolioController.getDetails()};
    B --> C[PortfolioService.getDetails()];
    C --> D[AccountService.accounts()];
    C --> E[ActivitiesService.getActivities()];
    C --> F[SymbolProfileService.getSymbolProfiles()];
    F --> G[DataProviderService.getMarketData()];
    G --> H[External Data Providers];
    C --> I[PortfolioCalculator.calculate()];
    I --> J[RulesService.evaluateRules()];
    J --> K[Various Risk/Liquidity Rules];
    C --> L[ExchangeRateDataService.getExchangeRates()];
    L --> M[External Exchange Rate API];
    C --> N[UserService.getUserSettings()];
    N --> O[User Database];
    C --> P[I18nService.translate()];
    P --> Q[Localization Files];
    C --> R[ImpersonationService.getImpersonatedUser()];
    R --> S[User Database];
    C --> T[Construct PortfolioDetails Response];
    T --> U[Return Response to Client];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#fcf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#fcf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#fcf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
    style O fill:#fcf,stroke:#333,stroke-width:2px
    style P fill:#bbf,stroke:#333,stroke-width:2px
    style Q fill:#fcf,stroke:#333,stroke-width:2px
    style R fill:#bbf,stroke:#333,stroke-width:2px
    style S fill:#fcf,stroke:#333,stroke-width:2px
    style T fill:#bbf,stroke:#333,stroke-width:2px
    style U fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [apps/api/src/app/portfolio/portfolio.controller.ts:1-1](), [apps/api/src/app/portfolio/portfolio.service.ts:104-119]()

## Frontend Components

### `GfActivitiesTableComponent`
A reusable Angular component for displaying and managing a list of activities (transactions). It supports CRUD operations and filtering.
Sources: [apps/client/src/locales/messages.es.xlf:64-71]()

### `GfHeaderComponent`
The main header component of the application, typically containing navigation, user menu, and potentially the Assistant component.
Sources: [apps/client/src/app/app.component.html:13-13]()

### `PortfolioProportionChartComponent`
A UI component responsible for visualizing portfolio allocations, such as by asset class, currency, or platform.
Sources: [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.ts:1-1]()

## Backend Modules and Libraries

### `@nestjs/bull`
Integration for using Bull, a Redis-backed queue for Node.js, to manage background jobs.
Sources: [package.json:77-77]()

### `@prisma/client`
The generated Prisma client for interacting with the database.
Sources: [package.json:89-89]()

### `yahoo-finance2`
A Node.js library used by the `YahooFinanceService` to fetch financial data from Yahoo Finance.
Sources: [package.json:141-141]()

### `stripe`
The official Stripe Node.js library for integrating with the Stripe payment processing platform.
Sources: [package.json:137-137]()

## Development and Build Tools

### `Nx`
A monorepo tool used to manage and build Ghostfolio's multiple applications (client, API, UI library) and libraries.
Sources: [package.json:13-13]()

### `Prisma Studio`
A graphical user interface for browsing and editing data in the database, useful for development and debugging.
Sources: [package.json:21-21]()

### `webpack-bundle-analyzer`
A tool used to visualize the size of webpack output files, helping to optimize frontend bundle sizes.
Sources: [package.json:163-163]()

### `husky`
A tool that allows running Git hooks (e.g., pre-commit, pre-push) to enforce code quality and standards.
Sources: [package.json:38-38]()

## Environment Variables

### `DEFAULT_CURRENCY`
A constant defining the default currency used throughout the application, typically `USD`.
Sources: [libs/common/src/lib/config.ts:38-38]()

### `TAG_ID_EMERGENCY_FUND`
A specific tag ID used to identify assets designated as part of an emergency fund, allowing for special handling in portfolio analysis.
Sources: [libs/common/src/lib/config.ts:39-39]()

### `TAG_ID_EXCLUDE_FROM_ANALYSIS`
A tag ID used to mark assets that should be excluded from certain portfolio analysis calculations.
Sources: [libs/common/src/lib/config.ts:40-40]()

## Domain-Specific Rules and Models

### `AccountClusterRiskCurrentInvestment`
A rule model used in portfolio analysis to assess the risk associated with the concentration of investments within a single account.
Sources: [apps/api/src/models/rules/account-cluster-risk/current-investment.ts:1-1]()

### `CurrencyClusterRiskCurrentInvestment`
A rule model for evaluating the risk of over-exposure to a single currency within the current investment portfolio.
Sources: [apps/api/src/models/rules/currency-cluster-risk/current-investment.ts:1-1]()

### `EmergencyFundSetup`
A rule model to check if a user has adequately set up an emergency fund based on predefined criteria.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:15-15]()

### `BuyingPower`
A rule model that calculates the available capital a user has for new investments, considering cash balances and other liquid assets.
Sources: [apps/api/src/app/portfolio/portfolio.service.ts:17-17]()

## Internationalization Workflow

The following diagram illustrates the workflow for managing internationalization (i18n) in Ghostfolio.

```mermaid
graph TD
    A[Developer writes HTML/TS with i18n keys] --> B{Angular i18n Extraction};
    B --> C[Generate messages.xlf (Source Language)];
    C --> D[Translation Team translates messages.xlf];
    D --> E[Generate messages.de.xlf, messages.es.xlf, etc.];
    E --> F[Build Process];
    F --> G[Angular CLI builds app for each locale];
    G --> H[User accesses app in chosen language];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [apps/client/src/locales/messages.es.xlf:1-1](), [apps/client/src/locales/messages.de.xlf:1-1](), [apps/client/src/locales/messages.nl.xlf:1-1](), [apps/client/src/locales/messages.it.xlf:1-1](), [apps/client/src/locales/messages.pt.xlf:1-1](), [apps/client/src/locales/messages.fr.xlf:1-1](), [apps/client/src/locales/messages.tr.xlf:1-1](), [apps/client/src/locales/messages.pl.xlf:1-1](), [apps/client/src/locales/messages.ca.xlf:1-1](), [apps/client/src/locales/messages.zh.xlf:1-1](), [apps/client/src/locales/messages.xlf:1-1]()