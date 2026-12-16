<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 1 Overview · fetched 2026-11-12 -->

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

