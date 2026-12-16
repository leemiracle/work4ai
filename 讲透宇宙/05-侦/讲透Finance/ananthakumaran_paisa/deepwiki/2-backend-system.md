<!-- source: DeepWiki mcp.deepwiki.com · repo ananthakumaran/paisa · page 2 Backend System · fetched 2026-11-12 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/init.go](cmd/init.go)
- [cmd/root.go](cmd/root.go)
- [cmd/serve.go](cmd/serve.go)
- [cmd/update.go](cmd/update.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/accounting/accounting.go](internal/accounting/accounting.go)
- [internal/model/model.go](internal/model/model.go)
- [internal/model/posting/posting.go](internal/model/posting/posting.go)
- [internal/model/price/price.go](internal/model/price/price.go)
- [internal/prediction/tf_idf.go](internal/prediction/tf_idf.go)
- [internal/query/posting.go](internal/query/posting.go)
- [internal/server/liabilities/balance.go](internal/server/liabilities/balance.go)
- [internal/server/liabilities/interest.go](internal/server/liabilities/interest.go)
- [internal/server/schedule_al.go](internal/server/schedule_al.go)
- [internal/server/server.go](internal/server/server.go)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/app.d.ts](src/app.d.ts)
- [src/app.scss](src/app.scss)
- [src/lib/components/Navbar.svelte](src/lib/components/Navbar.svelte)
- [src/lib/utils.ts](src/lib/utils.ts)
- [src/routes/+layout.svelte](src/routes/+layout.svelte)
- [src/routes/+layout.ts](src/routes/+layout.ts)
- [src/store.ts](src/store.ts)

</details>



The Backend System of Paisa is a robust Go-based server implementation that provides core functionality for the personal finance application. It handles ledger file processing, financial calculations, data persistence via SQLite, and exposes a REST API to the frontend.

For information about how ledger files are processed in detail, see [Ledger Processing](#2.1). For configuration options, see [Configuration System](#2.2).

## Server Architecture

The backend uses a layered architecture to maintain separation of concerns and promote modularity.

```mermaid
graph TD
    subgraph "Client"
        Frontend["Svelte Frontend"]
    end
    
    subgraph "HTTP Layer"
        GinRouter["Gin Router"]
        Middleware["Middleware Chain"]
        APIEndpoints["API Endpoints"]
    end
    
    subgraph "Service Layer"
        AccountingService["internal/accounting"]
        LedgerService["internal/ledger"]
        PriceService["internal/model/price"]
        ConfigService["internal/config"]
        SyncService["internal/model.SyncJournal"]
    end
    
    subgraph "Data Layer"
        SQLiteDB["GORM SQLite DB"]
        LedgerFiles["Plain Text Ledger"]
        Cache["internal/model/cache"]
    end
    
    Frontend --> GinRouter
    GinRouter --> Middleware
    Middleware --> APIEndpoints
    APIEndpoints --> AccountingService
    APIEndpoints --> LedgerService
    APIEndpoints --> PriceService
    APIEndpoints --> ConfigService
    APIEndpoints --> SyncService
    AccountingService --> SQLiteDB
    LedgerService --> LedgerFiles
    PriceService --> SQLiteDB
    PriceService --> Cache
    ConfigService --> LedgerFiles
    SyncService --> LedgerFiles
    SyncService --> SQLiteDB
```

Sources: [internal/server/server.go:31-383](), [internal/model/model.go:25-34]()

## Server Implementation

The server is built using the Gin framework with the main initialization in the `Build` function [internal/server/server.go:31-41](). This function configures middleware, sets up routes, and returns a configured router instance.

### Core Components

- **Router**: The Gin router handles HTTP request routing [internal/server/server.go:34-34]().
- **Middleware**: Chain of request processors including GZIP compression [internal/server/server.go:36-37](), Token Authentication [internal/server/server.go:41-41](), and logging.
- **API Handlers**: Functions that process API requests and return JSON responses.
- **Static File Serving**: Serves the frontend static files from the `web.Static` embedded filesystem [internal/server/server.go:47-49]().

Sources: [internal/server/server.go:31-50](), [go.mod:10-10]()

## Authentication System

Paisa implements a token-based authentication system with rate limiting to prevent abuse.

```mermaid
sequenceDiagram
    participant Client
    participant Middleware as "TokenAuthMiddleware"
    participant RateLimiter as "throttled.RateLimiter"
    participant Store as "memstore.MemStore"
    participant Handler
    
    Client->>Middleware: Request with X-Auth header
    Middleware->>RateLimiter: RateLimit(key, 1)
    RateLimiter->>Store: Get/Update state
    
    alt Rate limit exceeded
        Middleware-->>Client: 429 Too Many Requests
    else Rate limit ok
        Middleware->>Middleware: subtle.ConstantTimeCompare
        alt Invalid credentials
            Middleware-->>Client: 401 Unauthorized
        else Valid credentials
            Middleware->>Handler: Next()
        end
    end
```

The authentication mechanism is implemented in `TokenAuthMiddleware` [internal/server/server.go:395-444]() which uses the `throttled` package for rate limiting and `subtle.ConstantTimeCompare` for secure credential validation.

Sources: [internal/server/server.go:395-444](), [go.mod:22-22]()

## API Endpoints

The backend exposes a comprehensive set of RESTful endpoints organized by functionality in `internal/server/server.go`.

### API Endpoint Categories

| Category | Description | Example Endpoints |
|----------|-------------|-------------------|
| Configuration | Manage app settings | `/api/config` [internal/server/server.go:55-83](), `/api/init` [internal/server/server.go:85-95]() |
| Assets | Investment tracking | `/api/assets/balance` [internal/server/server.go:120-122](), `/api/networth` [internal/server/server.go:116-118]() |
| Liabilities | Debt tracking | `/api/liabilities/balance` [internal/server/server.go:223-225](), `/api/liabilities/interest` [internal/server/server.go:219-221]() |
| Ledger | Journal operations | `/api/ledger` [internal/server/server.go:160-162](), `/api/editor/files` [internal/server/server.go:235-237]() |
| Analysis | Financial insights | `/api/gain` [internal/server/server.go:127-133](), `/api/harvest` [internal/server/server.go:204-206]() |

Sources: [internal/server/server.go:51-376]()

## Data Model

The backend operates on several key data structures that model financial concepts, shared with the frontend via TypeScript interfaces in `src/lib/utils.ts`.

### Core Entities

- **Posting**: Represents a single entry in an account [src/lib/utils.ts:33-51]().
- **Transaction**: A group of balanced postings [src/lib/utils.ts:98-107]().
- **Price**: Historical value of a commodity [src/lib/utils.ts:114-121]().
- **Networth**: Aggregated financial position at a point in time [src/lib/utils.ts:123-131]().

Sources: [src/lib/utils.ts:33-131](), [internal/model/posting/posting.go:1-10]()

## Synchronization

The backend includes a synchronization system that ensures consistency between ledger files, the database, and price data.

```mermaid
graph TD
    subgraph "SyncRequest"
        Journal[".Journal"]
        Prices[".Prices"]
        Portfolios[".Portfolios"]
    end
    
    subgraph "internal/model"
        SyncJournal["SyncJournal()"]
        SyncCommodities["SyncCommodities()"]
        SyncPortfolios["SyncPortfolios()"]
    end

    Journal --> SyncJournal
    Prices --> SyncCommodities
    Portfolios --> SyncPortfolios

    SyncJournal --> LedgerCli["ledger.Cli().Parse"]
    SyncCommodities --> Scrapers["scraper.GetProviderByCode"]
    SyncPortfolios --> MFScraper["mutualfund.GetPortfolio"]
```

The `Sync` function [internal/server/server.go:446-466]() orchestrates the update of the SQLite database by calling domain-specific sync functions in `internal/model/model.go` [internal/model/model.go:36-138]().

Sources: [internal/server/server.go:97-110](), [internal/model/model.go:36-138]()

## Further Reading

- [Ledger Processing](#2.1) — Detailed parsing and validation of plain text accounting files.
- [Configuration System](#2.2) — Management of `paisa.yaml` and global settings.
- [Data Model](#2.3) — In-depth look at GORM models and SQLite schema.
- [Price and Market Data](#2.4) — Scrapers and historical price management.
- [Financial Analysis](#2.5) — Algorithms for XIRR, Capital Gains, and Portfolio Allocation.

---

