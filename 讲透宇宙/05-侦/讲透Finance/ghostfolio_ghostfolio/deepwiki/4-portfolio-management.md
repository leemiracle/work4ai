<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 4 Portfolio Management · fetched 2026-11-12 -->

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

