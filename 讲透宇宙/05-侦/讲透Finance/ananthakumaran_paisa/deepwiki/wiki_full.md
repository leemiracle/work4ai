# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/blog/posts/localization.md](docs/blog/posts/localization.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/images/logo.svg](docs/images/logo.svg)
- [docs/index.md](docs/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [internal/scraper/stock/alphavantage.go](internal/scraper/stock/alphavantage.go)
- [internal/server/server.go](internal/server/server.go)
- [mkdocs.yml](mkdocs.yml)
- [overrides/main.html](overrides/main.html)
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



Paisa is a personal finance management application built on the principles of plain text accounting, using ledger-style formats (Ledger, HLedger, and Beancount). It provides a modern web interface for tracking personal finances, enabling users to manage investments, expenses, budgets, and other financial activities while keeping financial data in easily versioned plain text files [README.md:5-8]().

This page provides a technical overview of the Paisa system architecture, key components, and data flows. For specific details, see [Key Features](#1.1) or [Architecture Overview](#1.2).

## System Architecture

```mermaid
graph TD
    subgraph "Frontend Space"
        WebUI["Web UI (Svelte/Vite)"]
        SvelteStore["svelte/store"]
    end
    
    subgraph "Backend Space (internal/server)"
        GinEngine["gin.Engine (internal/server/server.go)"]
        SyncHandler["Sync()"]
        ConfigHandler["config.GetConfig()"]
    end
    
    subgraph "External Integration"
        PriceProviders["Price Providers (internal/scraper)"]
        LedgerCLI["Ledger/HLedger/Beancount CLI"]
    end
    
    subgraph "Storage"
        JournalFiles["Journal Files (.ledger)"]
        GormDB["gorm.DB (SQLite)"]
    end
    
    WebUI --> GinEngine
    GinEngine --> SyncHandler
    SyncHandler --> LedgerCLI
    LedgerCLI --> JournalFiles
    SyncHandler --> GormDB
    ConfigHandler --> GinEngine
    GinEngine --> PriceProviders
```

Sources: [internal/server/server.go:31-41](), [package.json:8-12](), [src/store.ts:1-15]()

Paisa uses a client-server architecture. The backend is written in Go using the `gin` framework [internal/server/server.go:34](), serving a frontend built with Svelte and Vite [package.json:8-9](). The system uses SQLite (via GORM) as a high-performance cache for data parsed from plain-text journal files [internal/server/server.go:31-93]().

## Primary Data Flow

```mermaid
flowchart LR
    subgraph "Natural Language / User Input"
        Edit["User Edits Ledger File"]
    end

    subgraph "Code Entity Space"
        API["POST /api/editor/save"]
        Sync["SyncHandler (internal/server/server.go)"]
        DB[("gorm.DB (SQLite)")]
        UI["Svelte Components"]
    end
    
    Edit --> API
    API --> Sync
    Sync --> DB
    DB --> UI
```

Sources: [internal/server/server.go:97-110](), [internal/server/server.go:239-247](), [src/lib/utils.ts:109-112]()

The primary data flow starts with user modifications to ledger files. These changes are synchronized via the `/api/sync` endpoint [internal/server/server.go:97](), which updates the local SQLite database. The frontend then retrieves this structured data via various GET endpoints (e.g., `/api/dashboard`, `/api/networth`) [internal/server/server.go:112-118]().

## Core Components

### Frontend System
The frontend is a SvelteKit application [package.json:73]() styled with Bulma and DaisyUI [src/app.scss:30-115](). It utilizes D3.js for complex financial visualizations [src/lib/utils.ts:4]().

- **Navbar**: Manages application routing and state-dependent visibility of features like Tax Harvesting or Credit Card tracking [src/lib/components/Navbar.svelte:51-147]().
- **State Management**: Uses Svelte stores to manage global state such as `editorState`, `loading` status, and date ranges [src/store.ts:55-81]().
- **Utility Layer**: Defines core TypeScript interfaces for financial entities like `Posting`, `Transaction`, and `IncomeStatement` [src/lib/utils.ts:33-64]().

For details, see [Key Features](#1.1).

### Backend System
The Go backend handles API requests, file system operations, and external data scraping.

- **Server**: Orchestrates API routes for everything from ledger editing to portfolio allocation [internal/server/server.go:51-237]().
- **Configuration**: Managed via `internal/config`, supporting a `readonly` mode for demo environments [internal/server/server.go:65-68]().
- **Price Engine**: Fetches market data through various providers [internal/server/server.go:174-176]().

For details, see [Architecture Overview](#1.2).

## Data Model

The system operates on several key TypeScript interfaces that mirror the backend's data structures:

| Entity | Purpose | Key Fields |
| :--- | :--- | :--- |
| `Transaction` | A single financial event | `date`, `payee`, `postings` [src/lib/utils.ts:98-107]() |
| `Posting` | A single entry in an account | `account`, `amount`, `commodity`, `market_amount` [src/lib/utils.ts:33-51]() |
| `Price` | Market value of a commodity | `commodity_id`, `value`, `date` [src/lib/utils.ts:114-121]() |
| `Networth` | Snapshot of wealth over time | `investmentAmount`, `gainAmount`, `balanceAmount` [src/lib/utils.ts:123-131]() |

## Authentication and Security
Paisa includes a token-based authentication middleware [internal/server/server.go:41](). It supports a `readonly` configuration to prevent modifications in public demo instances [internal/server/server.go:86-89](). Data privacy is a core tenet; financial data remains local to the user's system [README.md:5-8]().

Sources: [internal/server/server.go:31-150](), [src/lib/utils.ts:1-100](), [package.json:1-64]()

---
*This is a high-level overview. For deeper technical details, please refer to the child pages listed in the sidebar.*

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/blog/posts/localization.md](docs/blog/posts/localization.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/tutorial.md](docs/getting-started/tutorial.md)
- [docs/images/logo.svg](docs/images/logo.svg)
- [docs/index.md](docs/index.md)
- [docs/lexer/ledger.py](docs/lexer/ledger.py)
- [docs/reference/accounts.md](docs/reference/accounts.md)
- [docs/reference/journal.md](docs/reference/journal.md)
- [docs/reference/ledger-cli.md](docs/reference/ledger-cli.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [internal/scraper/stock/alphavantage.go](internal/scraper/stock/alphavantage.go)
- [internal/server/server.go](internal/server/server.go)
- [mkdocs.yml](mkdocs.yml)
- [overrides/main.html](overrides/main.html)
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



This document provides an overview of the key features available in Paisa, a personal finance management application built on ledger-style plain text accounting. It outlines the main capabilities and functionalities that make Paisa a comprehensive tool for managing personal finances.

## Feature Overview

Paisa provides a modern web-based frontend to plain text accounting data stored in ledger-compatible formats. It combines the data integrity and ownership benefits of plain text accounting with rich visualizations and analytical tools.

```mermaid
flowchart TD
    subgraph "Personal Finance Management"
        Dashboard["Dashboard\nGetDashboard()"]
        
        subgraph "Tracking & Analysis"
            CashFlow["Cash Flow Analysis\nGetCashFlow()"]
            Expenses["Expense Tracking\nGetExpense()"]
            Income["Income Tracking\nGetIncome()"]
            Assets["Asset Management\nassets.GetBalance()"]
            Liabilities["Liability Management\nliabilities.GetBalance()"]
        end
        
        subgraph "Planning & Goals"
            Budget["Budgeting\nGetBudget()"]
            Goals["Financial Goals\ngoal.GetSummary()"]
            NetWorth["Net Worth Tracking\nGetNetworth()"]
        end
        
        subgraph "Journal Management"
            Ledger["Ledger Management\nGetLedger()"]
            Import["Data Import\n/api/import"]
            Editor["Journal Editor\nGetFiles()"]
        end
        
        subgraph "Special Features"
            CreditCards["Credit Card Tracking\n/api/credit_cards"]
            Tax["Tax Analysis\nGetCapitalGains()"]
            PriceTracking["Price Tracking\nGetPrices()"]
        end
    end
    
    Dashboard --> CashFlow
    Dashboard --> Expenses
    Dashboard --> Income
    Dashboard --> Assets
    Dashboard --> Liabilities
    Dashboard --> Budget
    Dashboard --> Goals
    Dashboard --> NetWorth
    Dashboard --> Ledger
```

Sources: [src/lib/components/Navbar.svelte:51-152](), [internal/server/server.go:112-234]()

## Financial Data Management

Paisa builds on the foundation of double-entry accounting using plain text ledger files. It supports multiple ledger-compatible formats and provides tools for managing transactions and accounts.

### Ledger Integration

Paisa works with ledger-compatible text files that store financial transactions in a human-readable format. The system parses these files to build a structured database for analysis while preserving the original text files as the source of truth.

```mermaid
flowchart LR
    subgraph "Input Sources"
        LedgerFiles["Ledger Files\n(.ledger)"]
        ImportTools["Import Tools\n(CSV/PDF/XLSX)"]
    end

    subgraph "Data Processing"
        Sync["Sync API\n/api/sync"]
        SQLiteDB["SQLite DB\n(GORM)"]
        PriceSync["Price Providers\nPriceProvider interface"]
    end

    subgraph "User Interface"
        WebUI["Web UI\nSvelte + Navbar"]
        DataViz["D3.js Visualizations\n(D3.ts)"]
    end

    LedgerFiles --> Sync
    ImportTools --> LedgerFiles
    Sync --> SQLiteDB
    PriceSync --> SQLiteDB
    SQLiteDB --> WebUI
    WebUI --> DataViz
```

Sources: [internal/server/server.go:97-110](), [src/lib/utils.ts:26-31](), [package.json:41-63]()

### Transaction Management

Paisa provides comprehensive tools for viewing, analyzing, and managing transactions:

| Feature | Description |
|---------|-------------|
| Journal Editor | Built-in editor for modifying ledger files with syntax highlighting and validation via CodeMirror [src/store.ts:15-29]() |
| Balanced Postings | View of transactions showing both sides of a double-entry posting [src/lib/utils.ts:109-112]() |
| Import Functionality | Flexible system for handling bank statements and external data [src/lib/components/Navbar.svelte:110]() |
| Transaction Search | Query language support for finding specific entries [package.json:6]() |
| Price Management | Track and delete price cache for various commodities [internal/server/server.go:163-176]() |

Sources: [internal/server/server.go:198-203](), [src/lib/utils.ts:98-107]()

## Financial Analysis Features

### Dashboard

The dashboard provides a high-level overview of your financial situation with key metrics and visualizations. It is the entry point for the application, consolidating networth, budget, and goal data [internal/server/server.go:112-114]().

### Expense Tracking

Paisa offers detailed expense analysis with multiple views:

- **Monthly View**: Visualize expenses by month using date range selectors [src/lib/components/Navbar.svelte:78]().
- **Yearly View**: Analyze expense patterns across financial years [src/lib/components/Navbar.svelte:79]().
- **Budgeting**: Compare actual expenses against budgeted amounts defined in the ledger [internal/server/server.go:141-143]().

### Asset Management

Extensive tools for tracking and analyzing investments and assets:

- **Balance**: Current market value of assets [internal/server/server.go:120-122]().
- **Gain Analysis**: Calculate realized and unrealized gains including XIRR metrics [src/lib/utils.ts:133-145]().
- **Portfolio Allocation**: Visualize composition by security type, industry, and rating [src/lib/utils.ts:206-221]().
- **Investment Tracking**: Detailed timeline of investment networth [src/lib/utils.ts:123-131]().

### Income Tracking

Monitor income sources and trends:

- **Income View**: Aggregated view of all income postings [internal/server/server.go:134-136]().
- **Yearly Cards**: Summaries of net income, savings rate, and gross income [src/lib/utils.ts:241-261]().

### Cash Flow Analysis

Comprehensive cash flow visualization and analysis:

- **Income Statement**: Standard financial reporting showing P&L and balance changes [src/lib/utils.ts:53-64]().
- **Cash Flow Timeline**: Daily or monthly tracking of income vs expenses [src/lib/utils.ts:66-75]().
- **Recurring Transactions**: Identification of scheduled transactions and their status (Cleared, Past due, etc.) [src/lib/components/Navbar.svelte:30-35]().

## Planning Features

### Financial Goals

Track progress toward financial objectives:

- **Retirement Goals**: Planning for long-term financial independence [src/lib/components/Navbar.svelte:123]().
- **Savings Goals**: Tracking specific targets with target amounts and dates [src/lib/components/Navbar.svelte:123]().

### Net Worth Tracking

Track overall financial position over time:

- **Networth API**: Returns a timeline of investment, withdrawal, and gain amounts [src/lib/utils.ts:123-131]().
- **Timeline**: Visualized across customizable date ranges [src/store.ts:65-77]().

## Special Features

### Credit Card Management

Specialized tools for tracking credit card usage, including statement cycles and repayments [src/lib/components/Navbar.svelte:100]().

### Tax Analysis

Tools specifically designed for tax planning and reporting, particularly for the Indian financial context:

- **Capital Gains**: Detailed breakdown of short-term and long-term gains [src/lib/utils.ts:277-309]().
- **Tax Harvesting**: Identification of units available for tax-efficient selling [src/lib/utils.ts:284-303]().
- **Schedule AL**: Assets and Liabilities reporting for tax filings [src/lib/components/Navbar.svelte:138-142]().

### Sheets

A notepad-style calculator that integrates with ledger data. It allows users to perform complex financial calculations using a custom grammar and interactive results [package.json:6](), [src/store.ts:31-53]().

## Data Visualization

Paisa leverages D3.js to provide rich, interactive visualizations of financial data:

```mermaid
flowchart TD
    subgraph "Data Processing"
        RawData["API Data\n(JSON)"]
        D3Scale["D3 Scales\n(d3.scaleTime)"]
    end

    subgraph "Visualization Components"
        LineChart["Line Charts\n(Networth/Cashflow)"]
        Sankey["Sankey Diagrams\n(Money Flow)"]
        PieChart["Pie Charts\n(Allocation)"]
        Calendar["Calendar View\n(Expenses)"]
    end

    RawData --> D3Scale
    D3Scale --> LineChart
    D3Scale --> Sankey
    D3Scale --> PieChart
    D3Scale --> Calendar
```

Sources: [package.json:41-44](), [src/lib/utils.ts:4](), [src/app.scss:329-350]()

## User Interface

Paisa offers a modern, responsive web interface:

- **Responsive Design**: Built using Bulma CSS and custom SCSS [src/app.scss:30]().
- **Theme Support**: Includes both light and dark modes [src/store.ts:79]().
- **Navigation**: Deeply nested navigation for quick access to specialized reports [src/lib/components/Navbar.svelte:51-128]().
- **Obscure Mode**: Feature to hide sensitive financial figures in the UI [src/lib/utils.ts:8](), [src/lib/components/Navbar.svelte:196-202]().

Sources: [src/app.scss](), [src/lib/components/Navbar.svelte]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/root.go](cmd/root.go)
- [cmd/serve.go](cmd/serve.go)
- [cmd/update.go](cmd/update.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/ledger/ledger.go](internal/ledger/ledger.go)
- [internal/ledger/ledger_test.go](internal/ledger/ledger_test.go)
- [internal/model/model.go](internal/model/model.go)
- [internal/model/price/price.go](internal/model/price/price.go)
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
- [tests/fixture/inr-beancount/main.beancount](tests/fixture/inr-beancount/main.beancount)
- [tests/fixture/inr-hledger/main.ledger](tests/fixture/inr-hledger/main.ledger)
- [tests/fixture/inr/files.json](tests/fixture/inr/files.json)
- [tests/fixture/inr/income.json](tests/fixture/inr/income.json)
- [tests/fixture/inr/main.ledger](tests/fixture/inr/main.ledger)

</details>



This document provides a technical overview of Paisa's architecture - explaining the major components, their interactions, and data flows. It covers both frontend and backend systems, storage mechanisms, and integration points.

## System Architecture

Paisa is designed as a modern web application with a Go backend and a Svelte/TypeScript frontend. The system follows a client-server architecture where the frontend communicates with the backend through REST APIs.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        WebUI["Web UI (Svelte/TypeScript)"]
        Desktop["Desktop App (Wails)"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Backend (Go)"
        Server["Go Server (gin Framework)"]
        Router["API Router"]
        Config["Configuration System"]
        Sync["Data Synchronization"]
    end
    
    subgraph "Data Processing"
        LedgerParser["Ledger Parser"]
        PriceService["Price Service"]
        ModelService["Financial Models"]
    end
    
    subgraph "Storage"
        SQLite[(SQLite Database)]
        JournalFiles["Ledger Journal Files"]
    end
    
    subgraph "External Integration"
        PriceProviders["Price Providers"]
        LedgerCLI["Ledger/HLedger/Beancount CLI"]
    end
    
    WebUI --> Router
    Desktop --> Router
    CLI --> Server
    
    Router --> LedgerParser
    Router --> PriceService
    Router --> ModelService
    
    Server --> Router
    Server --> Config
    Server --> Sync
    
    Sync --> LedgerParser
    LedgerParser --> LedgerCLI
    LedgerCLI --> JournalFiles
    
    ModelService --> SQLite
    PriceService --> PriceProviders
    Sync --> SQLite

    PriceService --> SQLite
    LedgerParser --> SQLite
```

Sources:
- [internal/server/server.go:31-383]()
- [package.json:1-114]()
- [go.mod:1-84]()
- [internal/model/model.go:1-138]()

## Core Components

### Backend Components

The backend is written in Go and built around the Gin web framework [internal/server/server.go:34](). It provides a RESTful API for the frontend and handles data synchronization, processing, and storage.

#### Server and API Endpoints

The server exposes a comprehensive set of API endpoints for different financial functionalities:

```mermaid
classDiagram
    class Server {
        +Build(db, enableCompression)
        +TokenAuthMiddleware()
    }
    
    class APIEndpoints {
        +GET /api/dashboard
        +GET /api/networth
        +GET /api/assets/balance
        +GET /api/investment
        +GET /api/gain
        +GET /api/income
        +GET /api/expense
        +GET /api/budget
        +GET /api/cash_flow
        +GET /api/transaction
        +GET /api/price
        +GET /api/ledger
        +POST /api/sync
    }
    
    class SyncService {
        +SyncJournal(db)
        +SyncCommodities(db)
        +SyncPortfolios(db)
    }
    
    Server --> APIEndpoints : defines
    APIEndpoints --> SyncService : uses
```

Sources:
- [internal/server/server.go:31-250]()
- [internal/model/model.go:36-138]()

#### Data Models

The system uses a set of structured data models to represent financial information. These are defined in TypeScript for the frontend and mirrored in Go for the backend storage.

| Model | Description | Key Fields |
|-------|-------------|------------|
| `Posting` | Individual financial entry | `account`, `amount`, `date`, `commodity` |
| `Transaction` | Group of related postings | `postings`, `date`, `payee` |
| `Price` | Commodity price information | `commodity_name`, `value`, `date` |
| `Networth` | Net worth calculations | `balanceAmount`, `gainAmount` |
| `IncomeStatement` | Summary of income and expenses | `income`, `expenses`, `tax`, `pnl` |

Sources:
- [src/lib/utils.ts:33-51]()
- [src/lib/utils.ts:98-107]()
- [src/lib/utils.ts:114-121]()
- [src/lib/utils.ts:123-131]()
- [src/lib/utils.ts:53-64]()

### Frontend Components

The frontend is built with Svelte and TypeScript, providing an interactive user interface for financial data visualization and management. The `Navbar` component defines the primary navigation structure [src/lib/components/Navbar.svelte:51-151]().

```mermaid
flowchart TD
    subgraph "Frontend Structure"
        App["App Container"]
        Navbar["Navigation (Navbar.svelte)"]
        
        subgraph "Financial Views"
            Dashboard["Dashboard"]
            Assets["Assets Management"]
            Expenses["Expense Tracking"]
            Income["Income Analysis"]
            Cashflow["Cash Flow"]
            Ledger["Ledger Editor"]
        end
        
        subgraph "Shared Components"
            Charts["D3.js Visualizations"]
            DataTable["Tabulator Tables"]
            Forms["Input Forms"]
            Store["Svelte Stores (store.ts)"]
        end
    end
    
    App --> Navbar
    Navbar --> Dashboard
    Navbar --> Assets
    Navbar --> Expenses
    Navbar --> Income
    Navbar --> Cashflow
    Navbar --> Ledger
    
    Dashboard --> Charts
    Dashboard --> DataTable
    Assets --> Charts
    Expenses --> Charts
    Income --> Charts
    Cashflow --> Charts
    
    Dashboard --> Store
    Assets --> Store
    Ledger --> Store
```

Sources:
- [src/lib/components/Navbar.svelte:51-151]()
- [src/store.ts:55-81]()
- [package.json:41-59]()

## Data Flow

The diagram below illustrates how data flows through the system, from the plain text ledger files to the user interface:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Frontend (Svelte)"
    participant API as "API Endpoints (server.go)"
    participant Ledger as "Ledger Interface (ledger.go)"
    participant DB as "SQLite Database (GORM)"
    participant Files as "Journal Files"
    
    User->>Files: Edit journal transactions
    
    Note over API, DB: Sync Process (SyncJournal)
    
    API->>Ledger: Parse(journalPath)
    Ledger->>Files: Read via CLI (ledger/hledger/beancount)
    Ledger-->>API: Return []*posting.Posting
    API->>DB: UpsertAll(db, postings)
    
    Note over User, UI: Request Flow
    
    User->>UI: Request financial view
    UI->>API: GET /api/dashboard
    API->>DB: Query via GORM
    DB-->>API: Data results
    API-->>UI: JSON response
    UI->>User: Render D3 charts
```

Sources:
- [internal/server/server.go:97-110]()
- [internal/model/model.go:36-67]()
- [internal/ledger/ledger.go:36-56]()

## Storage Architecture

Paisa uses a dual storage approach: plain text ledger files serve as the source of truth for financial transactions, while SQLite provides efficient querying and analysis capabilities. The `Ledger` interface abstracts the specific tool used (Ledger CLI, HLedger, or Beancount) [internal/ledger/ledger.go:36-56]().

```mermaid
flowchart TD
    subgraph "Storage System"
        JournalFiles["Journal Files (.ledger, .beancount)"]
        SQLite[(SQLite Database)]
    end
    
    subgraph "Data Access"
        ModelAccess["Model Layer (internal/model)"]
        LedgerCLI["LedgerCLI / HLedgerCLI / Beancount"]
    end
    
    subgraph "Sync Logic"
        SyncJournal["SyncJournal()"]
        SyncCommodities["SyncCommodities()"]
    end
    
    JournalFiles -->|Read via| LedgerCLI
    LedgerCLI -->|Parsed into| SyncJournal
    SyncJournal -->|Upsert| SQLite
    
    SyncCommodities -->|Scrape Price| SQLite
    
    SQLite -->|Query via GORM| ModelAccess
```

Sources:
- [internal/model/model.go:25-34]()
- [internal/model/model.go:36-67]()
- [internal/ledger/ledger.go:42-56]()

## Authentication and Security

Paisa implements a token-based authentication system for API access via the `TokenAuthMiddleware` [internal/server/server.go:41]().

```mermaid
sequenceDiagram
    participant Client
    participant Server as "TokenAuthMiddleware"
    participant Throttler as "throttled/v2"
    
    Client->>Server: Request + Authorization Header
    Server->>Throttler: Check Rate Limit
    
    alt Under Limit
        Server->>Server: Verify SHA256 Token
        alt Valid
            Server-->>Client: 200 OK
        else Invalid
            Server-->>Client: 401 Unauthorized
        end
    else Over Limit
        Server-->>Client: 429 Too Many Requests
    end
```

Sources:
- [internal/server/server.go:41]()
- [go.mod:22]()
- [src/lib/utils.ts:1]()

## Technical Stack

| Layer | Technologies |
|-------|--------------|
| **Frontend** | Svelte 4, TypeScript, Vite [package.json:102, 109]() |
| **Backend** | Go 1.24, Gin Framework [go.mod:3, 10]() |
| **Database** | SQLite via GORM [go.mod:26-27]() |
| **Visualization** | D3.js, Tabulator [package.json:41, 59]() |
| **Styling** | Bulma, Sass, DaisyUI [package.json:32, 89, 101]() |
| **Parsing** | Lezer (for sheets/search) [package.json:6, 70]() |

Sources:
- [package.json:17-112]()
- [go.mod:1-28]()
- [src/app.scss:21-31]()

---

# Page: Backend System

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

# Page: Ledger Processing

# Ledger Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/root.go](cmd/root.go)
- [cmd/serve.go](cmd/serve.go)
- [cmd/update.go](cmd/update.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/binary/embed.go](internal/binary/embed.go)
- [internal/binary/ledger](internal/binary/ledger)
- [internal/ledger/ledger.go](internal/ledger/ledger.go)
- [internal/ledger/ledger_test.go](internal/ledger/ledger_test.go)
- [internal/model/model.go](internal/model/model.go)
- [internal/model/price/price.go](internal/model/price/price.go)
- [ledger.nix](ledger.nix)
- [tests/fixture/inr-beancount/main.beancount](tests/fixture/inr-beancount/main.beancount)
- [tests/fixture/inr-hledger/main.ledger](tests/fixture/inr-hledger/main.ledger)
- [tests/fixture/inr/files.json](tests/fixture/inr/files.json)
- [tests/fixture/inr/income.json](tests/fixture/inr/income.json)
- [tests/fixture/inr/main.ledger](tests/fixture/inr/main.ledger)

</details>



This page documents how Paisa integrates with ledger-like command-line accounting tools (Ledger, HLedger, and Beancount) to process financial transaction data. The ledger processing system is responsible for validating ledger files, parsing transactions, extracting price information, and converting this data into Paisa's internal format for financial analysis and visualization.

## Architecture Overview

Paisa uses a flexible architecture to support multiple ledger formats through a common interface.

Titled: Ledger Interface and Implementation Strategy
```mermaid
classDiagram
    class "Ledger" {
        <<interface>>
        ValidateFile(journalPath string) ([]LedgerFileError, string, error)
        Parse(journalPath string, prices []price.Price) ([]*posting.Posting, error)
        Prices(journalPath string) ([]price.Price, error)
    }
    
    class "LedgerCLI" {
        ValidateFile(journalPath string)
        Parse(journalPath string, _prices []price.Price)
        Prices(journalPath string)
    }
    
    class "HLedgerCLI" {
        ValidateFile(journalPath string)
        Parse(journalPath string, prices []price.Price)
        Prices(journalPath string)
    }
    
    class "Beancount" {
        ValidateFile(journalPath string)
        Parse(journalPath string, prices []price.Price)
        Prices(journalPath string)
    }
    
    class "Cli() function" {
        internal/ledger/ledger.go
    }
    
    "Ledger" <|-- "LedgerCLI" : implements
    "Ledger" <|-- "HLedgerCLI" : implements
    "Ledger" <|-- "Beancount" : implements
    "Cli() function" ..> "Ledger" : selects implementation
```
Sources: [internal/ledger/ledger.go:36-56]()

The architecture is built around the `Ledger` interface [internal/ledger/ledger.go:36-40]() which defines three key methods:
- `ValidateFile`: Validates the journal file for errors.
- `Parse`: Extracts transactions (`posting.Posting`) from the journal file.
- `Prices`: Retrieves price information (`price.Price`) from the journal file.

The `Cli()` function selects the appropriate implementation based on the configuration setting in `config.GetConfig().LedgerCli` [internal/ledger/ledger.go:46-56]().

## Processing Flow

The ledger processing flow follows several distinct steps, from file validation to database storage, coordinated primarily by `model.SyncJournal`.

Titled: Journal Synchronization Data Flow
```mermaid
sequenceDiagram
    participant "Client" as C
    participant "model.SyncJournal()" as SJ
    participant "ledger.Cli()" as LC
    participant "Implementation<br>(LedgerCLI, HLedgerCLI, Beancount)" as Impl
    participant "External CLI Tool<br>(ledger, hledger, bean-*)" as Ext
    participant "Database" as DB

    C->>SJ: Request sync
    SJ->>LC: Get ledger implementation
    LC->>SJ: Return appropriate implementation
    
    SJ->>Impl: ValidateFile(journalPath)
    Impl->>Ext: Execute CLI validation command
    Ext-->>Impl: Return validation result
    Impl-->>SJ: Return validation errors (if any)
    
    SJ->>Impl: Prices(journalPath)
    Impl->>Ext: Execute CLI prices command
    Ext-->>Impl: Return price data
    Impl-->>SJ: Return parsed Price objects
    SJ->>DB: price.UpsertAllByType()
    
    SJ->>Impl: Parse(journalPath, prices)
    Impl->>Ext: Execute CLI parsing command
    Ext-->>Impl: Return transaction data
    Impl-->>SJ: Return parsed Posting objects
    SJ->>DB: posting.UpsertAll()
    
    SJ-->>C: Return success/failure
```
Sources: [internal/model/model.go:36-68](), [internal/ledger/ledger.go:58-125](), [internal/ledger/ledger.go:220-418]()

### Validation Process

Before processing transactions, Paisa validates the ledger file to ensure it's free of errors:

1.  The implementation's `ValidateFile` method is called with the journal path [internal/model/model.go:40]().
2.  The method executes the appropriate CLI command. For example, `LedgerCLI` runs `ledger balance` with the `--pedantic` flag if strict mode is enabled [internal/ledger/ledger.go:68-72]().
3.  If there are errors, they are parsed from the command output using regular expressions [internal/ledger/ledger.go:77-84]().
4.  Errors are returned as `LedgerFileError` objects [internal/ledger/ledger.go:29-34]() containing line numbers and error messages.

Sources: [internal/ledger/ledger.go:58-86](), [internal/ledger/ledger.go:127-168](), [internal/ledger/ledger.go:220-260]()

### Price Extraction

Prices are extracted from the ledger file and stored in the database:

1.  The implementation's `Prices` method is called [internal/model/model.go:54]().
2.  The method executes the appropriate CLI command. `HLedgerCLI` uses `hledger prices` with inferred market prices and costs [internal/ledger/ledger.go:208-211]().
3.  The output is parsed to extract price information. `LedgerCLI` uses a custom `pricesdb` format string [internal/ledger/ledger.go:118]().
4.  Prices are returned as `price.Price` objects and stored using `price.UpsertAllByType` [internal/model/model.go:59]().

Sources: [internal/ledger/ledger.go:109-125](), [internal/ledger/ledger.go:189-218](), [internal/model/model.go:54-59]()

### Transaction Parsing

Transactions (postings) are extracted from the ledger file:

1.  The implementation's `Parse` method is called [internal/model/model.go:61]().
2.  The method executes the appropriate CLI command with formatting options. `Beancount` uses `bean-query` to select specific columns as CSV [internal/ledger/ledger.go:377-384]().
3.  Transactions are returned as `posting.Posting` objects and stored using `posting.UpsertAll` [internal/model/model.go:65]().

`LedgerCLI` also explicitly parses budget transactions by appending `--budget` to the command arguments [internal/ledger/ledger.go:97-100]().

Sources: [internal/ledger/ledger.go:88-107](), [internal/ledger/ledger.go:170-188](), [internal/ledger/ledger.go:262-400]()

## Implementation Details

### Ledger CLI
The `LedgerCLI` implementation interacts with the standard Ledger CLI tool. It relies on `binary.LedgerBinaryPath()` to find the executable, which may be an embedded binary [internal/binary/embed.go:45-77](). It uses the CSV output format for parsing transactions [internal/ledger/ledger.go:555]().

### HLedger CLI
The `HLedgerCLI` implementation works with the HLedger tool. It uses JSON output for transactions (`--auto print -Ojson`) which provides structured data [internal/ledger/ledger.go:754-760]().

### Beancount
The `Beancount` implementation uses `bean-check` for validation [internal/ledger/ledger.go:223-229]() and `bean-query` for data extraction [internal/ledger/ledger.go:377]().

## Price and Currency Handling

Titled: Price Lookup and Normalization
```mermaid
flowchart TD
    subgraph "Price Collection"
        A["ledger.Prices()"]
        B["parseLedgerPrices()"]
        C["price.UpsertAllByType()"]
    end
    
    subgraph "Price Application"
        D["ledger.Parse()"]
        E["lookupPrice()"]
        F["applyPrice()"]
        G["posting.Posting"]
    end
    
    A --> B
    B --> C
    D --> E
    E --> F
    F --> G
    
    C -.->|"Stored in DB"| E
```
Sources: [internal/ledger/ledger.go:445-536](), [internal/ledger/ledger.go:906-929](), [internal/model/model.go:54-65]()

The system handles prices through several mechanisms:
1.  **Price Extraction**: Extracted from ledger files via tool-specific commands [internal/ledger/ledger.go:109-125]().
2.  **Price Normalization**: `parseLedgerPrices` and `parseHLedgerPrices` convert tool output into `price.Price` structs [internal/ledger/ledger.go:906-960]().
3.  **Currency Conversion**: During parsing, the system can use `lookupPrice` [internal/ledger/ledger.go:445]() to find the most recent price for a commodity relative to a target date, enabling unified reporting in the `config.DefaultCurrency()` [internal/ledger/ledger.go:124]().

## Error Handling

Paisa provides detailed feedback for ledger syntax or balance errors.

Titled: Error Parsing Logic
```mermaid
flowchart TD
    A["ValidateFile()"]
    B["utils.Exec()"]
    C["Capture stderr"]
    D["Regexp Match"]
    E["LedgerFileError"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```
Sources: [internal/ledger/ledger.go:58-86](), [internal/ledger/ledger.go:145-165]()

Each implementation has specific error parsing logic:
-   **LedgerCLI**: Uses a multi-line regex to capture "While parsing file... line X" errors [internal/ledger/ledger.go:77-84]().
-   **HLedgerCLI**: Parses errors in the format `hledger: Error: ...:LINE` [internal/ledger/ledger.go:145-165]().
-   **Beancount**: Parses errors from `bean-check` using the format `file:LINE: message` [internal/ledger/ledger.go:245-255]().

## Summary

The ledger processing system provides a unified interface for working with different ledger formats, validating journal files, and extracting transaction and price data into a consistent internal format [internal/model/posting/posting.go](). This integration allows Paisa to provide a modern web interface while leveraging the robust accounting engines of established CLI tools.

Sources: [internal/ledger/ledger.go](), [internal/model/model.go:36-68]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/config.md](docs/reference/config.md)
- [docs/reference/credit-cards.md](docs/reference/credit-cards.md)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/schema.json](internal/config/schema.json)
- [internal/generator/config.go](internal/generator/config.go)
- [src/dark.scss](src/dark.scss)
- [src/lib/components/CreditCardCard.svelte](src/lib/components/CreditCardCard.svelte)
- [src/routes/(app)/liabilities/credit_cards/[slug]/+page.svelte](src/routes/(app)/liabilities/credit_cards/[slug]/+page.svelte)

</details>



This document details the configuration management system in Paisa, a personal finance management application. The configuration system governs how the application loads, validates, and accesses user-defined settings that control application behavior across various features.

## Overview

Paisa uses a YAML-based configuration system with schema validation to ensure configuration integrity. The system provides sensible defaults while allowing extensive customization for features like financial tracking, commodities, goals, account management, and more.

### Configuration Search Order and Data Flow
The diagram below illustrates how the system resolves the configuration file location and propagates it to internal components.

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigFile[["paisa.yaml"]]
        SchemaValidation["JSON Schema\nValidation"]
        ConfigObj["Config Object"]
        DefaultValues["Default Values"]
    end

    subgraph "Configuration Sources"
        EnvVar["PAISA_CONFIG\nEnvironment Variable"]
        CmdFlag["--config\nCommand Line Flag"]
        CurrentDir["Current Working\nDirectory"]
        UserDocsDir["User Documents\nFolder"]
    end

    subgraph "Application Components"
        JournalProcessing["Journal Processing"]
        Database["SQLite Database"]
        PriceTracking["Price & Market Data"]
        UIComponents["UI & Visualization"]
        FinancialAnalysis["Financial Analysis"]
    end

    EnvVar -->|"Search Order: 1"| ConfigFile
    CmdFlag -->|"Search Order: 2"| ConfigFile
    CurrentDir -->|"Search Order: 3"| ConfigFile
    UserDocsDir -->|"Search Order: 4"| ConfigFile
    
    ConfigFile --> SchemaValidation
    DefaultValues --> ConfigObj
    SchemaValidation --> ConfigObj
    
    ConfigObj --> JournalProcessing
    ConfigObj --> Database
    ConfigObj --> PriceTracking
    ConfigObj --> UIComponents
    ConfigObj --> FinancialAnalysis
```

Sources: [internal/config/config.go:161-186](), [docs/reference/config.md:1-21]()

## Configuration File Location

Paisa follows a predefined search sequence to locate the configuration file:

1. `PAISA_CONFIG` environment variable path.
2. Path specified via `--config` command-line flag.
3. `paisa.yaml` in the current working directory.
4. `paisa/paisa.yaml` inside the user's Documents folder.

If no configuration file exists, Paisa creates a default one in the user's Documents folder under `paisa/paisa.yaml`. The default configuration is tuned for Indian users; users from other countries will likely need to modify settings like `default_currency` and `locale`.

Sources: [docs/reference/config.md:7-20]()

## Configuration Structure

The configuration system is built around the `Config` struct, which contains all configurable options for the application.

### Entity Relationship Diagram
This diagram maps the Go types defined in `internal/config/config.go` to their relationships.

```mermaid
classDiagram
    class Config {
        +JournalPath string
        +DBPath string
        +SheetsDirectory string
        +Readonly bool
        +LedgerCli string
        +DefaultCurrency string
        +DisplayPrecision int
        +AmountAlignmentColumn int
        +Locale string
        +TimeZone string
        +FinancialYearStartingMonth time.Month
        +WeekStartingDay time.Weekday
        +Strict BoolType
        +Budget Budget
        +ScheduleALs[] ScheduleAL
        +AllocationTargets[] AllocationTarget
        +Commodities[] Commodity
        +ImportTemplates[] ImportTemplate
        +Accounts[] Account
        +Goals Goals
        +UserAccounts[] UserAccount
        +CreditCards[] CreditCard
    }
    
    class Budget {
        +Rollover BoolType
    }
    
    class Goals {
        +Retirement[] RetirementGoal
        +Savings[] SavingsGoal
    }
    
    class RetirementGoal {
        +Name string
        +Icon string
        +SWR float64
        +Expenses[] string
        +Savings[] string
        +YearlyExpenses float64
        +Priority int
    }
    
    class SavingsGoal {
        +Name string
        +Icon string
        +Target float64
        +TargetDate string
        +Rate float64
        +PaymentPerPeriod float64
        +Accounts[] string
        +Priority int
    }
    
    class Commodity {
        +Name string
        +Type CommodityType
        +Price Price
        +Harvest int
        +TaxCategory TaxCategoryType
    }
    
    class Price {
        +Provider string
        +Code string
    }

    class CreditCard {
        +Account string
        +CreditLimit int
        +StatementEndDay int
        +DueDay int
        +Network string
        +Number string
        +ExpirationDate string
    }
    
    Config -- Budget
    Config -- Goals
    Config *-- "0..*" Commodity
    Config *-- "0..*" Account
    Config *-- "0..*" CreditCard
    Goals *-- "0..*" RetirementGoal
    Goals *-- "0..*" SavingsGoal
    Commodity -- Price
```

Sources: [internal/config/config.go:22-160]()

## Configuration Loading and Validation

Paisa employs a robust configuration loading and validation process:

1. The YAML configuration file is read and parsed.
2. The configuration is validated against a JSON schema.
3. Default values are merged for any unspecified options using `mergo`.
4. The validated configuration is stored as a global object.

The validation ensures that:
- Required fields are present.
- Values are of correct types and within allowed ranges.
- Lists of items have unique identifiers where required (e.g., account names).

```mermaid
sequenceDiagram
    participant App as "Paisa Application"
    participant File as "Configuration File"
    participant Schema as "JSON Schema"
    participant Defaults as "Default Config"
    participant Memory as "In-Memory Config"
    
    App->>App: Start
    App->>File: Locate config file
    File-->>App: Raw YAML content
    App->>Schema: Validate configuration
    Schema-->>App: Validation result
    
    alt Invalid Configuration
        App->>App: Log fatal error
    else Valid Configuration
        App->>App: Parse YAML
        App->>Defaults: Merge with defaults (mergo)
        App->>Memory: Store config in memory
        Memory-->>App: Configuration ready
    end
    
    App->>App: Continue initialization
```

Sources: [internal/config/config.go:16-20](), [internal/config/config.go:279-338](), [internal/config/config.go:239-250]()

## Schema-Based Validation

Paisa uses JSON Schema Draft 2020 for validating the configuration. This provides several benefits:

1. Strict type checking and value validation.
2. Clear error messages for configuration problems.
3. Self-documenting configuration options via the `schema.json` file.
4. Support for custom validation extensions like `itemsUniqueProperties`.

The `itemsUniqueProperties` extension ensures uniqueness of certain properties in array items (such as account names or commodity identifiers) to prevent duplicate definitions.

Sources: [internal/config/config.go:188-233](), [internal/config/schema.json:1-10]()

## Core Configuration Options

The table below lists the primary configuration options defined in the `Config` struct and `schema.json`:

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `journal_path` | string | Path to the ledger journal file | *Required* |
| `db_path` | string | Path to the SQLite database | *Required* |
| `sheets_directory` | string | Path to the sheets directory | Same as journal directory |
| `ledger_cli` | string | Ledger client to use (ledger, hledger, beancount) | `"ledger"` |
| `default_currency` | string | Default currency for transactions | `"INR"` |
| `display_precision` | integer | Decimal places to show in UI | `0` |
| `locale` | string | Number formatting locale | `"en-IN"` |
| `time_zone` | string | Timezone for date handling | System timezone |
| `financial_year_starting_month` | integer | First month of financial year (1-12) | `4` |
| `week_starting_day` | integer | First day of week (0=Sunday) | `0` |

Sources: [internal/config/config.go:128-141](), [internal/config/config.go:166-186](), [docs/reference/config.md:33-96](), [internal/config/schema.json:7-50]()

## Default Configuration

Paisa provides sensible defaults via the `defaultConfig` variable. These are optimized for Indian users, but easily overridden.

```go
var defaultConfig = Config{
	Readonly:                   false,
	LedgerCli:                  "ledger",
	DefaultCurrency:            "INR",
	DisplayPrecision:           0,
	AmountAlignmentColumn:      52,
	Locale:                     "en-IN",
	TimeZone:                   "",
	Budget:                     Budget{Rollover: Yes},
	FinancialYearStartingMonth: 4,
	Strict:                     No,
	WeekStartingDay:            0,
    // ... empty slices for collections
}
```

Sources: [internal/config/config.go:166-186]()

## Feature-Specific Configuration

### Commodity Configuration
Commodities represent financial instruments like mutual funds, stocks, and metals. The `Commodity` struct links a name to a `Price` provider (e.g., `in-mfapi`) and a `TaxCategory` (e.g., `equity65`).

Sources: [internal/config/config.go:59-65](), [internal/generator/config.go:123-159]()

### Goals Configuration
Goals help track financial targets. `RetirementGoal` uses a Safe Withdrawal Rate (`SWR`) and a list of expense/savings accounts. `SavingsGoal` tracks a `Target` amount and `TargetDate`.

Sources: [internal/config/config.go:77-101](), [docs/reference/config.md:112-170]()

### Credit Card Configuration
The `CreditCard` struct enables tracking of credit limits, statement cycles, and payment due dates.
- `statement_end_day`: The day the bill is generated.
- `due_day`: The payment deadline.
- `account`: The ledger account representing the card liability.

Sources: [internal/config/config.go:118-126](), [docs/reference/credit-cards.md:5-21]()

## Integration with External Tools

The configuration system is tightly integrated with Paisa's ledger processing features. It defines how Paisa interacts with CLI tools and how financial data is processed.

```mermaid
flowchart TD
    subgraph "Configuration System"
        Config[["Config Object"]]
    end

    subgraph "Ledger Processing"
        LedgerCLI[["ledger/hledger/beancount CLI"]]
        JournalFile[["Journal File"]]
        Parser[["Transaction Parser"]]
    end

    subgraph "Financial Analysis"
        FY[["Financial Year Functions"]]
        Currencies[["Currency Handling"]]
        Accounts[["Account Matching"]]
    end

    Config -->|"ledger_cli"| LedgerCLI
    Config -->|"journal_path"| JournalFile
    Config -->|"strict"| Parser
    Config -->|"financial_year_starting_month"| FY
    Config -->|"default_currency"| Currencies
    Config -->|"accounts"| Accounts
```

Sources: [internal/config/config.go:128-160](), [docs/reference/config.md:22-31]()

## Configuration Management Interface

Paisa provides a web-based interface for editing configuration settings. This UI is driven by the `schema.json` file.
- **Frontend Components**: Components like `CreditCardCard.svelte` consume the configuration data (e.g., `creditCard.creditLimit`, `creditCard.expirationDate`) to render the dashboard.
- **API Access**: The backend serves configuration data and provides endpoints (e.g., `/api/credit_cards/:account`) that return summaries based on the active `Config`.

Sources: [src/lib/components/CreditCardCard.svelte:15-107](), [src/routes/(app)/liabilities/credit_cards/[slug]/+page.svelte:44-51](), [internal/config/schema.json:1-100]()

---

# Page: Data Model

# Data Model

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
- [internal/model/cii/cii.go](internal/model/cii/cii.go)
- [internal/model/model.go](internal/model/model.go)
- [internal/model/mutualfund/scheme/scheme.go](internal/model/mutualfund/scheme/scheme.go)
- [internal/model/nps/scheme/scheme.go](internal/model/nps/scheme/scheme.go)
- [internal/model/posting/posting.go](internal/model/posting/posting.go)
- [internal/model/price/price.go](internal/model/price/price.go)
- [internal/model/transaction/transaction.go](internal/model/transaction/transaction.go)
- [internal/prediction/tf_idf.go](internal/prediction/tf_idf.go)
- [internal/query/posting.go](internal/query/posting.go)
- [internal/server/liabilities/balance.go](internal/server/liabilities/balance.go)
- [internal/server/liabilities/interest.go](internal/server/liabilities/interest.go)
- [internal/server/recurring.go](internal/server/recurring.go)
- [internal/server/schedule_al.go](internal/server/schedule_al.go)
- [src/lib/transaction_sequence.ts](src/lib/transaction_sequence.ts)
- [src/lib/transaction_tag.ts](src/lib/transaction_tag.ts)

</details>



This document describes the core data structures in Paisa and how they are organized to represent financial information. It covers both backend Go models and frontend TypeScript interfaces that shape how financial data is stored, processed, and displayed.

## Overview

Paisa's data model is built around the principles of double-entry bookkeeping. The application imports transaction data from plain text files, processes and stores it in a structured SQLite database using GORM, and exposes it through a REST API.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserJournal["User's Ledger File"]
        MarketInfo["Market Price History"]
        TaxData["Cost Inflation Index"]
    end

    subgraph "Code Entity Space (Backend)"
        SyncJournal["model.SyncJournal()"]
        SyncCommodities["model.SyncCommodities()"]
        SyncCII["model.SyncCII()"]
        
        PostingModel["posting.Posting"]
        PriceModel["price.Price"]
        CIIModel["cii.CII"]
        
        SQLite[(internal/utils.OpenDB)]
    end

    UserJournal --> SyncJournal
    MarketInfo --> SyncCommodities
    TaxData --> SyncCII

    SyncJournal --> PostingModel
    SyncCommodities --> PriceModel
    SyncCII --> CIIModel

    PostingModel --> SQLite
    PriceModel --> SQLite
    CIIModel --> SQLite
```

Sources: [internal/model/model.go:36-115](), [internal/utils/utils.go:1-50]()

## Core Data Entities

The foundation of Paisa's data model consists of several key entities implemented as Go structs with GORM tags for database persistence.

### Posting

A `Posting` represents an individual entry within a transaction. It records the movement of value to or from a specific account. Unlike a simple "transaction" in many apps, a single financial event in Paisa consists of multiple postings that balance each other.

Key attributes:
- **Account**: The hierarchical account name (e.g., `Assets:Checking`).
- **Amount**: The total value in the base currency.
- **Quantity**: The number of units (for commodities like stocks or mutual funds).
- **Forecast**: A boolean indicating if the posting is a future projection.

```mermaid
classDiagram
    class Posting {
        +uint ID
        +string TransactionID
        +time.Time Date
        +string Payee
        +string Account
        +string Commodity
        +decimal.Decimal Quantity
        +decimal.Decimal Amount
        +string Status
        +bool Forecast
        +string Note
        +Price() decimal.Decimal
        +Behaviours() string[]
    }
```

Sources: [internal/model/posting/posting.go:26-49](), [internal/model/posting/posting.go:66-71]()

### Price

The `Price` entity tracks historical pricing information for commodities. This data is used to calculate the market value of assets that are not held in the base currency.

```mermaid
classDiagram
    class Price {
        +uint ID
        +time.Time Date
        +config.CommodityType CommodityType
        +string CommodityID
        +string CommodityName
        +decimal.Decimal Value
    }
```

Sources: [internal/model/price/price.go:14-21]()

### Account Behaviours

Paisa uses an internal classification system called "Behaviours" to map arbitrary account names to standard financial categories for reporting. This is determined by the `Behaviours()` function in the posting model.

| Category | Mapping Rule (Prefix) | Internal Constant |
| :--- | :--- | :--- |
| Assets | `Assets` | `ASSETS` |
| Cash | `Assets:Checking` | `ASSETS_CASH` |
| Interest Income | `Income:Interest` | `INCOME_INTEREST` |
| Dividend Income | `Income:Dividend` | `INCOME_DIVIDEND` |
| Capital Gains | `Income:Capital Gains` | `INCOME_CAPITAL_GAINS` |
| Expenses | `Expenses` | `EXPENSES` |
| Taxes | `Expenses:Tax` | `EXPENSES_TAXES` |

Sources: [internal/model/posting/posting.go:13-24](), [internal/model/posting/posting.go:138-180]()

## Data Flow and Synchronization

Data enters the system through synchronization functions defined in `internal/model/model.go`. These functions act as the bridge between external data (files/APIs) and the internal database.

```mermaid
sequenceDiagram
    participant CLI as cmd/update.go
    participant Model as internal/model/model.go
    participant Ledger as internal/ledger
    participant DB as SQLite (GORM)

    CLI->>Model: SyncJournal(db)
    Model->>Ledger: Cli().Parse(path)
    Ledger-->>Model: []posting.Posting
    Model->>DB: posting.UpsertAll(db, postings)
    
    CLI->>Model: SyncCommodities(db)
    Model->>Model: scraper.GetPrices()
    Model->>DB: price.UpsertAllByTypeNameAndID(...)
```

Sources: [internal/model/model.go:36-68](), [internal/model/model.go:70-93](), [cmd/update.go:14-44]()

## Querying and Analysis

Paisa provides a fluent query interface in `internal/query` to filter and retrieve postings from the database. This layer handles complex logic like date ranges, account prefix matching, and forecast inclusion.

### Query Operations
- `AccountPrefix(account ...string)`: Filters postings belonging to a specific account hierarchy [internal/query/posting.go:85-98]().
- `LastNMonths(n int)`: Filters postings within a rolling window of months [internal/query/posting.go:60-66]().
- `Forecast()`: Toggles the inclusion of projected transactions [internal/query/posting.go:29-32]().

### Accounting Logic
The `internal/accounting` package implements financial algorithms over the raw data models:
- **FIFO (First-In-First-Out)**: Used to track the cost basis of asset sales [internal/accounting/accounting.go:77-118]().
- **RunningBalance**: Calculates the daily balance of an account or commodity over time, factoring in market prices [internal/accounting/accounting.go:153-188]().

Sources: [internal/query/posting.go:14-153](), [internal/accounting/accounting.go:1-231]()

## Recurring Transactions and Schedules

For future planning, Paisa models recurring transactions. In the frontend, these are represented as `TransactionSequence` objects which are enriched with schedules.

```mermaid
classDiagram
    class TransactionSequence {
        +string key
        +string period
        +Transaction[] transactions
        +TransactionSchedule[] schedules
        +number interval
    }
    class TransactionSchedule {
        +dayjs.Dayjs scheduled
        +dayjs.Dayjs actual
        +Transaction transaction
        +number amount
    }
    TransactionSequence "1" -- "*" TransactionSchedule : generates
```

The system uses `cron` expressions (via `@datasert/cronjs-parser`) to project future dates for recurring transactions based on the `tag_period` found in the ledger file [src/lib/transaction_sequence.ts:86-141]().

Sources: [src/lib/transaction_sequence.ts:1-211](), [internal/model/posting/posting.go:37-37]()

## Database Persistence

Paisa uses GORM's `AutoMigrate` feature to maintain the SQLite schema. The database is initialized during the `serve` or `update` commands.

| Table | Model Class | Purpose |
| :--- | :--- | :--- |
| `postings` | `posting.Posting` | Transaction entries from journal |
| `prices` | `price.Price` | Historical commodity prices |
| `portfolios` | `portfolio.Portfolio` | Asset allocation details |
| `schemes` | `mutualfundModel.Scheme` | Metadata for mutual funds |
| `ciis` | `cii.CII` | Cost Inflation Index for tax calculations |
| `caches` | `cache.Cache` | Generic key-value cache for scrapers |

Sources: [internal/model/model.go:25-34](), [cmd/serve.go:19-21](), [internal/utils/utils.go:18-21]()

---

# Page: Price and Market Data

# Price and Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cache/cache.go](internal/cache/cache.go)
- [internal/model/cache/cache.go](internal/model/cache/cache.go)
- [internal/model/price/provider.go](internal/model/price/provider.go)
- [internal/scraper/india/cii.go](internal/scraper/india/cii.go)
- [internal/scraper/metal/provider.go](internal/scraper/metal/provider.go)
- [internal/scraper/mutualfund/nav.go](internal/scraper/mutualfund/nav.go)
- [internal/scraper/mutualfund/portfolio.go](internal/scraper/mutualfund/portfolio.go)
- [internal/scraper/mutualfund/provider.go](internal/scraper/mutualfund/provider.go)
- [internal/scraper/nps/nav.go](internal/scraper/nps/nav.go)
- [internal/scraper/nps/provider.go](internal/scraper/nps/provider.go)
- [internal/scraper/nps/scheme.go](internal/scraper/nps/scheme.go)
- [internal/scraper/scraper.go](internal/scraper/scraper.go)
- [internal/scraper/stock/yahoo.go](internal/scraper/stock/yahoo.go)
- [internal/server/doctor.go](internal/server/doctor.go)
- [internal/server/price.go](internal/server/price.go)
- [internal/server/sync.go](internal/server/sync.go)
- [internal/service/interest.go](internal/service/interest.go)
- [internal/service/market.go](internal/service/market.go)
- [internal/service/xirr.go](internal/service/xirr.go)
- [internal/taxation/tax.go](internal/taxation/tax.go)

</details>



The Price and Market Data system in Paisa is responsible for fetching, storing, retrieving, and utilizing price information for various financial instruments tracked in the user's ledger files. This system enables Paisa to calculate current market values, track investment performance, analyze portfolio compositions, and validate transaction data.

## System Overview

The price and market data functionality encompasses several interrelated components that work together to provide a comprehensive price tracking system.

```mermaid
flowchart TD
    subgraph "Price and Market Data System"
        PC["priceCache (service/market.go)"]
        PS["market.go service functions"]
        PP["price.PriceProvider interface"]
        PCM["commodity.go model"]
        PM["portfolio.go model"]
    end

    subgraph "External Systems"
        ES["External Price APIs (Yahoo, mfapi, finbodhi)"]
        DB["SQLite Database (GORM)"]
        LA["Ledger Files"]
    end

    subgraph "API Endpoints"
        AP["server/price.go handlers"]
        SY["server/sync.go handlers"]
    end

    subgraph "Validation"
        DR["server/doctor.go rules"]
    end

    PCM --> PS: "uses"
    PS --> PC: "manages"
    PS --> DB: "reads/writes"
    PP --> ES: "fetches prices"
    PP --> DB: "stores prices"
    PM --> DB: "reads/writes"
    AP --> PS: "uses"
    AP --> PP: "uses"
    SY --> PCM: "triggers SyncCommodities"
    DR --> PS: "uses GetUnitPrice"
    LA --> PS: "uses price data"
```

Sources: [internal/service/market.go:1-160](), [internal/server/doctor.go:1-215](), [internal/server/sync.go:16-45]()

## Data Model

The price system uses two primary data structures: `Price` and `Portfolio`.

```mermaid
classDiagram
    class Price {
        +ID: uint
        +Date: time.Time
        +CommodityType: CommodityType
        +CommodityID: string
        +CommodityName: string
        +Value: decimal.Decimal
    }

    class Portfolio {
        +ID: uint
        +CommodityType: CommodityType
        +ParentCommodityID: string
        +SecurityID: string
        +SecurityName: string
        +SecurityType: string
        +SecurityRating: string
        +SecurityIndustry: string
        +Percentage: decimal.Decimal
    }

    class PriceProvider {
        <<interface>>
        +Code() string
        +GetPrices(code, name) []*Price
        +AutoComplete(db, field, filter) []AutoCompleteItem
    }

    PriceProvider ..> Price : "produces"
```

Sources: [internal/model/price/price.go:1-76](), [internal/model/portfolio/portfolio.go:1-61](), [internal/model/price/provider.go:1-30]()

### Price
The `Price` structure represents the value of a commodity at a specific date. It includes a `CommodityType` (e.g., `MutualFund`, `Stock`, `Metal`, `NPS`) and a `CommodityID` which is the external identifier used by providers [internal/model/price/price.go:8-16]().

### Portfolio
The `Portfolio` structure stores the component holdings of instruments like mutual funds, including metadata like `SecurityRating` and `SecurityIndustry` [internal/model/portfolio/portfolio.go:8-21]().

## Price Retrieval and Caching

Paisa implements an efficient caching system using a B-tree data structure for quick price lookups. The cache `pcache` stores two B-trees: `pricesTree` for external provider data and `postingPricesTree` for prices extracted from the ledger [internal/service/market.go:19-25]().

```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "service.GetUnitPrice()"
    participant PC as "pcache (priceCache struct)"
    participant DB as "Database (GORM)"
    
    C->>S: "GetUnitPrice(commodity, date)"
    S->>PC: "pcache.Do(loadPriceCache)"
    
    alt "Cache initialized"
        PC-->>S: "Return from pricesTree/postingPricesTree"
    else "Cache not initialized"
        S->>DB: "Load prices where type != Unknown"
        S->>DB: "Load postings for Unknown types"
        DB-->>S: "Return prices/postings"
        S->>PC: "Initialize B-Trees"
        PC-->>S: "Return price from cache"
    end
    
    S-->>C: "Return price.Price"
```

Sources: [internal/service/market.go:19-72](), [internal/service/market.go:74-93]()

When requesting a price for a specific date, the system uses `utils.BTreeDescendFirstLessOrEqual` to find the most recent price that is less than or equal to the requested date [internal/service/market.go:82-91]().

## Price Synchronization and Scrapers

The system refreshes price data through the `SyncCommodities` function [internal/server/sync.go:27-30](). Paisa includes specialized scrapers for different financial markets:

*   **Mutual Funds**: Fetches NAV data from `api.mfapi.in` [internal/scraper/mutualfund/nav.go:18-61]().
*   **NPS (National Pension System)**: Fetches fund NAVs from `nps.finbodhi.com` [internal/scraper/nps/nav.go:17-56]().
*   **Metals**: Fetches gold and silver prices (IBJA India) from `india.finbodhi.com` [internal/scraper/metal/provider.go:52-92]().
*   **Stocks**: Uses Yahoo Finance via the stock scraper.
*   **CII (Cost Inflation Index)**: Fetches Indian tax inflation indices for capital gains calculation [internal/scraper/india/cii.go:13-47]().

## Portfolio Information

For mutual funds, Paisa fetches detailed portfolio composition. This data is retrieved from `mutualfund.finbodhi.com` using a POST request containing a SQL-like query to extract security names, ISINs, and percentages [internal/scraper/mutualfund/portfolio.go:17-84]().

This data enables:
*   Security-level breakdown of fund holdings.
*   Industry sector and credit rating analysis [internal/scraper/mutualfund/portfolio.go:72-81]().

## Market Value and Performance Calculation

Price data is fundamental to calculating market value and performance metrics like XIRR (Extended Internal Rate of Return).

### Market Price Calculation
The `GetMarketPrice` function converts a posting's quantity to its value in the default currency based on the provided date [internal/service/market.go:128-139]().

### XIRR Calculation
The `XIRR` function generates a series of cashflows by negating transaction amounts and adding the current market value as a final positive cashflow [internal/service/xirr.go:13-33](). It uses a specialized `cache.Lookup` to avoid re-calculating expensive IRR values for the same set of cashflows [internal/model/cache/cache.go:29-66]().

```go
func XIRR(db *gorm.DB, ps []posting.Posting) decimal.Decimal {
    // ... calculate marketAmount
    cashflows := lo.Map(ps, func(p posting.Posting, _ int) xirr.Cashflow {
        // ... format cashflows
    })
    cashflows = append(cashflows, xirr.Cashflow{Date: today, Amount: marketAmount})
    return cache.Lookup(db, cashflows, func() decimal.Decimal {
        return xirr.XIRR(cashflows)
    })
}
```

Sources: [internal/service/xirr.go:13-33](), [internal/model/cache/cache.go:29-66]()

## Data Validation

The "Doctor" system uses price data to validate the ledger [internal/server/doctor.go:85-95]():

1.  **ruleExchangePriceMissing**: Ensures that every non-currency commodity has a price mapping to the default currency [internal/server/doctor.go:133-146]().
2.  **ruleJournalPriceMismatch**: Warns if the price explicitly defined in a journal entry (e.g., `10 UNIT @ 100 USD`) deviates significantly from the price fetched from external providers for that date [internal/server/doctor.go:148-164]().

## API Endpoints

| Endpoint | Function | Description |
|----------|----------|-------------|
| `POST /api/sync` | `Sync` | Triggers journal, price, and portfolio synchronization [internal/server/sync.go:16-45](). |
| `GET /api/prices` | `GetPrices` | Retrieves stored prices from the database. |
| `POST /api/clear-price-cache` | `ClearPriceCache` | Resets the in-memory B-tree caches [internal/service/market.go:70-72](). |

Sources: [internal/server/sync.go:1-45](), [internal/service/market.go:70-72]()

---

# Page: Financial Analysis

# Financial Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/model/commodity/commodity.go](internal/model/commodity/commodity.go)
- [internal/server/allocation.go](internal/server/allocation.go)
- [internal/server/assets/balance.go](internal/server/assets/balance.go)
- [internal/server/budget.go](internal/server/budget.go)
- [internal/server/capital_gain.go](internal/server/capital_gain.go)
- [internal/server/dashboard.go](internal/server/dashboard.go)
- [internal/server/gain.go](internal/server/gain.go)
- [internal/server/harvest.go](internal/server/harvest.go)
- [internal/server/income.go](internal/server/income.go)
- [internal/server/investment.go](internal/server/investment.go)
- [internal/server/ledger.go](internal/server/ledger.go)
- [internal/server/networth.go](internal/server/networth.go)
- [src/lib/components/BalanceCard.svelte](src/lib/components/BalanceCard.svelte)
- [src/lib/components/CapitalGainCard.svelte](src/lib/components/CapitalGainCard.svelte)
- [src/lib/components/CapitalGainDetailCard.svelte](src/lib/components/CapitalGainDetailCard.svelte)
- [src/lib/harvest.ts](src/lib/harvest.ts)
- [src/routes/(app)/assets/allocation/+page.svelte](src/routes/(app)/assets/allocation/+page.svelte)
- [tests/fixture/eur-hledger/allocation.json](tests/fixture/eur-hledger/allocation.json)
- [tests/fixture/eur-hledger/dashboard.json](tests/fixture/eur-hledger/dashboard.json)
- [tests/fixture/eur-hledger/gain.json](tests/fixture/eur-hledger/gain.json)
- [tests/fixture/eur/allocation.json](tests/fixture/eur/allocation.json)
- [tests/fixture/eur/dashboard.json](tests/fixture/eur/dashboard.json)
- [tests/fixture/eur/gain.json](tests/fixture/eur/gain.json)

</details>



This document describes the Financial Analysis subsystem of Paisa, which provides comprehensive investment tracking, portfolio analysis, gain calculations, and tax optimization tools. It processes ledger posting data to generate metrics and visualizations regarding investments, returns, portfolio allocations, and tax efficiency.

## System Overview

The Financial Analysis subsystem transforms raw ledger transaction data into financial metrics through specialized server-side modules.

```mermaid
flowchart TD
    subgraph "Data Sources"
        ledger["Ledger Postings (SQLite via GORM)"]
        prices["Market Price Data (Price Store)"]
    end

    subgraph "Financial Analysis Modules"
        investment["internal/server/investment.go"]
        gain["internal/server/gain.go"]
        allocation["internal/server/allocation.go"]
        harvest["internal/server/harvest.go"]
        income["internal/server/income.go"]
    end

    subgraph "Frontend Entities"
        Svelte["Svelte Components"]
        D3["D3.js Visualizations"]
    end

    ledger --> investment
    ledger --> gain
    ledger --> allocation
    ledger --> harvest
    ledger --> income
    
    prices --> gain
    prices --> allocation
    prices --> harvest
    
    investment --> Svelte
    gain --> Svelte
    allocation --> D3
    harvest --> Svelte
    income --> Svelte
```

Sources: [internal/server/investment.go:1-123](), [internal/server/gain.go:1-66](), [internal/server/allocation.go:1-51](), [internal/server/harvest.go:1-79](), [internal/server/income.go:1-125]()

## Key Components

### Investment Tracking

The investment tracking component analyzes asset accounts (excluding checking accounts) to calculate performance metrics and yearly summaries.

```mermaid
classDiagram
    class InvestmentYearlyCard {
        +time.Time StartDate
        +time.Time EndDate
        +[]Posting Postings
        +decimal.Decimal GrossSalaryIncome
        +decimal.Decimal NetIncome
        +decimal.Decimal NetInvestment
        +decimal.Decimal SavingsRate
    }
    
    class InvestmentServer {
        +GetInvestment(db)
        +computeInvestmentYearlyCard(start, assets, expenses, incomes)
    }
    
    InvestmentServer ..> InvestmentYearlyCard : generates
```

This component filters asset postings and excludes stock splits via `service.IsStockSplit` [internal/server/investment.go:43](). It calculates the `SavingsRate` using the formula: `(NetInvestment / NetIncome) * 100` [internal/server/investment.go:105-106]().

Sources: [internal/server/investment.go:18-123]()

### Gain Calculation and Networth

The gain calculation module measures performance via XIRR and tracks networth timelines.

- **Networth Computation**: The `computeNetworthTimeline` function iterates daily from the first posting to today [internal/server/networth.go:110](). It aggregates investments, withdrawals, and market balances using `service.GetMarketPrice` [internal/server/networth.go:127]().
- **XIRR**: Returns are calculated using the `service.XIRR` function [internal/server/gain.go:44]().
- **Breakdown**: The system groups postings by account and calculates metrics for each [internal/server/gain.go:35-40]().

Sources: [internal/server/gain.go:18-66](), [internal/server/networth.go:15-177]()

### Portfolio Allocation and Targets

The allocation system tracks how assets are distributed across accounts and compares them against user-defined targets.

- **Aggregation**: `computeAggregate` calculates the current balance for account hierarchies [internal/server/allocation.go:140-156]().
- **Targets**: `computeAllocationTargets` reads user configuration from `config.GetConfig().AllocationTargets` and calculates the deviation from the target percentage [internal/server/allocation.go:117-130]().
- **Timeline**: `computeAggregateTimeline` provides a historical view of market value distribution [internal/server/allocation.go:53-113]().

Sources: [internal/server/allocation.go:20-157]()

### Tax Harvesting and Capital Gains

Paisa identifies tax-saving opportunities and tracks realized gains for tax reporting.

- **Harvesting**: `GetHarvest` filters commodities with a defined harvest period [internal/server/harvest.go:42-44](). It uses `accounting.FIFO` to identify specific lots and calculates potential tax savings using `taxation.Calculate` [internal/server/harvest.go:54-64]().
- **Capital Gains**: Realized gains are tracked per Financial Year (`FY`). The `computeCapitalGains` function matches sales against purchases using a FIFO queue [internal/server/capital_gain.go:52-81]().

Sources: [internal/server/harvest.go:20-79](), [internal/server/capital_gain.go:16-96]()

## Asset Breakdown Logic

The `AssetBreakdown` structure provides a unified view of an asset's health, including its total investment, market value, and returns.

| Field | Logic | Code Reference |
|-------|-------|----------------|
| `InvestmentAmount` | Sum of positive postings (excluding checking/interest/splits) | [internal/server/assets/balance.go:80-86]() |
| `WithdrawalAmount` | Sum of negative postings (excluding interest/splits) | [internal/server/assets/balance.go:87-93]() |
| `MarketAmount` | Current market value of units held | [internal/server/assets/balance.go:97]() |
| `AbsoluteReturn` | `(MarketAmount - NetInvestment) / InvestmentAmount` | [internal/server/assets/balance.go:111-114]() |

Sources: [internal/server/assets/balance.go:18-125]()

## API Endpoints

The following server-side functions handle the financial analysis requests:

| Route | Function | Description |
|-------|----------|-------------|
| `/api/investment` | `GetInvestment` | Returns yearly investment summary cards |
| `/api/gain` | `GetGain` | Returns XIRR and networth for all asset accounts |
| `/api/gain/:account` | `GetAccountGain` | Returns timeline and portfolio allocation for one account |
| `/api/allocation` | `GetAllocation` | Returns current and historical asset allocation |
| `/api/harvest` | `GetHarvest` | Returns tax-harvesting opportunities based on FIFO lots |
| `/api/income` | `GetIncome` | Returns monthly income and yearly tax metrics |
| `/api/budget` | `GetBudget` | Returns budget vs actual expense tracking |

Sources: [internal/server/investment.go:31](), [internal/server/gain.go:32-50](), [internal/server/allocation.go:39](), [internal/server/harvest.go:41](), [internal/server/income.go:34](), [internal/server/budget.go:36]()

---

# Page: Frontend System

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/server/cash_flow.go](internal/server/cash_flow.go)
- [internal/server/expense.go](internal/server/expense.go)
- [internal/server/server.go](internal/server/server.go)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/app.d.ts](src/app.d.ts)
- [src/app.scss](src/app.scss)
- [src/lib/allocation.ts](src/lib/allocation.ts)
- [src/lib/cash_flow.ts](src/lib/cash_flow.ts)
- [src/lib/colors.ts](src/lib/colors.ts)
- [src/lib/components/Navbar.svelte](src/lib/components/Navbar.svelte)
- [src/lib/components/PostingCard.svelte](src/lib/components/PostingCard.svelte)
- [src/lib/components/PostingNote.svelte](src/lib/components/PostingNote.svelte)
- [src/lib/components/Postings.svelte](src/lib/components/Postings.svelte)
- [src/lib/components/Transaction.svelte](src/lib/components/Transaction.svelte)
- [src/lib/components/TransactionCard.svelte](src/lib/components/TransactionCard.svelte)
- [src/lib/components/TransactionNote.svelte](src/lib/components/TransactionNote.svelte)
- [src/lib/expense.ts](src/lib/expense.ts)
- [src/lib/expense/monthly.ts](src/lib/expense/monthly.ts)
- [src/lib/expense/yearly.ts](src/lib/expense/yearly.ts)
- [src/lib/income.ts](src/lib/income.ts)
- [src/lib/investment.ts](src/lib/investment.ts)
- [src/lib/posting.ts](src/lib/posting.ts)
- [src/lib/repayment.ts](src/lib/repayment.ts)
- [src/lib/utils.ts](src/lib/utils.ts)
- [src/routes/+layout.svelte](src/routes/+layout.svelte)
- [src/routes/+layout.ts](src/routes/+layout.ts)
- [src/store.ts](src/store.ts)
- [svelte.config.js](svelte.config.js)

</details>



The Paisa frontend system is a modern web application built with Svelte and TypeScript that provides an intuitive interface for personal finance management. It communicates with the Go backend (see [Backend System](#2)) through a RESTful API to fetch, display, and manipulate ledger data, while offering rich visualizations, interactive components, and responsive design.

## Architecture Overview

The frontend uses a component-based architecture with reactive state management and SvelteKit for routing.

### High-Level Architecture

```mermaid
graph TD
    User["User"] -->|"interacts with"| UI["UI Components"]
    UI -->|"composed in"| Routes["Routes (SvelteKit)"]
    UI -->|"use"| Stores["Svelte Stores (src/store.ts)"]
    UI -->|"request data via"| Ajax["ajax() (src/lib/utils.ts)"]
    Ajax -->|"communicates with"| Backend["Backend API (internal/server/server.go)"]
    UI -->|"use"| D3["D3.js Visualizations"]
    UI -->|"styled with"| Bulma["Bulma CSS (src/app.scss)"]
    Stores -->|"persisted via"| LocalStorage["Local Storage (persisted_store.ts)"]
```

The frontend codebase follows a clear structure:
- `/src/routes/*` - SvelteKit routes defining application pages [src/routes/+layout.ts:1-8]()
- `/src/lib/components/*` - Reusable UI components [src/lib/components/Navbar.svelte:1-187]()
- `/src/lib/utils.ts` - Type definitions and core utility functions [src/lib/utils.ts:14-320]()
- `/src/store.ts` - Global state management using Svelte stores [src/store.ts:1-147]()
- `/src/app.scss` - Global styling based on Bulma CSS framework [src/app.scss:1-60]()

Sources: [src/lib/utils.ts:1-320](), [src/app.scss:1-60](), [package.json:1-115](), [src/store.ts:1-147](), [src/routes/+layout.ts:1-8]()

## Core Technologies

The frontend leverages several key technologies:

| Technology | Purpose | Source |
|------------|---------|--------|
| Svelte 4.x | Component framework | [package.json:102]() |
| SvelteKit 2.x | Routing and SSR | [package.json:73]() |
| TypeScript | Type safety | [package.json:108]() |
| D3.js | Data visualization | [package.json:41]() |
| Bulma CSS | UI styling framework | [package.json:32]() |
| Tabulator | Interactive data tables | [package.json:59]() |
| CodeMirror 6 | Code editing | [package.json:38]() |

Sources: [package.json:17-112]()

## Component System

The frontend is built from composable Svelte components that encapsulate specific functionality.

### Component Hierarchy

```mermaid
graph TD
    App["App Root (+layout.svelte)"] --> Navbar["Navbar.svelte"]
    App --> PageContent["Page Content (+page.svelte)"]
    
    Navbar --> Actions["Actions.svelte"]
    Navbar --> DateRange["DateRange.svelte"]
    Navbar --> ThemeSwitcher["ThemeSwitcher.svelte"]
    Navbar --> MonthPicker["MonthPicker.svelte"]
    
    subgraph "Financial Components"
        Transaction["Transaction.svelte"]
        Postings["Postings.svelte"]
        TransactionCard["TransactionCard.svelte"]
        PostingCard["PostingCard.svelte"]
    end
```

Key components include:
- **Navbar**: Main navigation system with hierarchical menu structure for Assets, Liabilities, and Ledger [src/lib/components/Navbar.svelte:51-128]().
- **Actions**: Dropdown menu for global actions like syncing and obscuring numbers [src/lib/components/Navbar.svelte:3]().
- **Transaction & Postings**: Specialized components for displaying ledger entries [src/lib/components/Transaction.svelte:1-5](), [src/lib/components/Postings.svelte:1-5]().

For details, see [Core Components](#3.1).

Sources: [src/lib/components/Navbar.svelte:1-187](), [src/lib/utils.ts:33-107]()

## State Management

Paisa uses Svelte's built-in store mechanism for reactive state management, allowing components to stay in sync with financial data and user preferences.

### Store Types

```mermaid
graph TD
    Stores["State Management (src/store.ts)"] --> SessionStores["Session Stores"]
    Stores --> PersistedStores["Persisted Stores (src/persisted_store.ts)"]
    
    SessionStores --> Month["month (YYYY-MM)"]
    SessionStores --> Year["year (Financial Year)"]
    SessionStores --> Loading["loading (Boolean)"]
    SessionStores --> EditorState["editorState (Object)"]
    
    PersistedStores --> Obscure["obscure (Privacy mode)"]
    PersistedStores --> Depth["cashflowExpenseDepth"]
```

Key stores include:
- `month`: Current month selection (YYYY-MM format) [src/store.ts:58]().
- `year`: Current financial year selection [src/store.ts:59]().
- `loading`: Tracks active API requests to show progress indicators [src/store.ts:81]().
- `obscure`: A privacy toggle that hides sensitive financial numbers across the UI [src/lib/components/Navbar.svelte:10]().

Sources: [src/store.ts:54-147](), [src/lib/components/Navbar.svelte:4-15]()

## Navigation System

The navigation system is defined as a hierarchical structure of links, often requiring specific context like a `monthPicker` or `financialYearPicker` [src/lib/components/Navbar.svelte:51-144]().

- **Cash Flow**: Includes Income Statement and Monthly/Yearly views [src/lib/components/Navbar.svelte:56-72]().
- **Assets**: Covers Balance, Networth, Investment, and Gain analysis [src/lib/components/Navbar.svelte:84-93]().
- **Liabilities**: Tracks Credit Cards, Repayment, and Interest [src/lib/components/Navbar.svelte:96-103]().
- **Ledger**: Tools for Import, Editor, and Transaction management [src/lib/components/Navbar.svelte:107-115]().

Sources: [src/lib/components/Navbar.svelte:51-152]()

## Data Visualization

Paisa extensively uses D3.js for rich data visualizations. The system includes logic for rendering complex financial charts:
- **Allocation Targets**: Treemaps and bar charts for portfolio balancing [src/lib/allocation.ts:22-224]().
- **Investment Timelines**: Monthly and yearly stacked bar charts showing credit/debit flows [src/lib/investment.ts:24-196]().
- **Networth Tracking**: Historical balance and gain visualizations [src/lib/utils.ts:123-131]().

For details, see [Data Visualization](#3.2).

Sources: [src/lib/allocation.ts:1-237](), [src/lib/investment.ts:1-260]()

## Specialized Systems

The frontend includes several specialized modules for advanced financial management:

- **Editor System**: A CodeMirror-based ledger editor with real-time error tracking and autocomplete [src/store.ts:15-29](). For details, see [Editor System](#3.3).
- **Data Import**: Mechanisms for processing external financial data into ledger format. For details, see [Data Import](#3.4).
- **Goals and Planning**: Features for retirement and savings goal tracking [src/app.d.ts:17-26](). For details, see [Goals and Planning](#3.5).

Sources: [src/store.ts:15-56](), [src/app.d.ts:17-43]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/server/cash_flow.go](internal/server/cash_flow.go)
- [internal/server/expense.go](internal/server/expense.go)
- [src/common.scss](src/common.scss)
- [src/lib/budget.ts](src/lib/budget.ts)
- [src/lib/cash_flow.ts](src/lib/cash_flow.ts)
- [src/lib/colors.ts](src/lib/colors.ts)
- [src/lib/components/AssetsBalance.svelte](src/lib/components/AssetsBalance.svelte)
- [src/lib/components/BudgetCard.svelte](src/lib/components/BudgetCard.svelte)
- [src/lib/components/DiffViewModal.svelte](src/lib/components/DiffViewModal.svelte)
- [src/lib/components/GoalSummaryCard.svelte](src/lib/components/GoalSummaryCard.svelte)
- [src/lib/components/InputRange.svelte](src/lib/components/InputRange.svelte)
- [src/lib/components/Modal.svelte](src/lib/components/Modal.svelte)
- [src/lib/components/PostingCard.svelte](src/lib/components/PostingCard.svelte)
- [src/lib/components/PostingNote.svelte](src/lib/components/PostingNote.svelte)
- [src/lib/components/Postings.svelte](src/lib/components/Postings.svelte)
- [src/lib/components/Table.svelte](src/lib/components/Table.svelte)
- [src/lib/components/Transaction.svelte](src/lib/components/Transaction.svelte)
- [src/lib/components/TransactionCard.svelte](src/lib/components/TransactionCard.svelte)
- [src/lib/components/TransactionNote.svelte](src/lib/components/TransactionNote.svelte)
- [src/lib/components/UpcomingCard.svelte](src/lib/components/UpcomingCard.svelte)
- [src/lib/icon.ts](src/lib/icon.ts)
- [src/lib/posting.ts](src/lib/posting.ts)
- [src/lib/table_formatters.ts](src/lib/table_formatters.ts)
- [src/persisted_store.ts](src/persisted_store.ts)
- [src/routes/(app)/liabilities/balance/+page.svelte](src/routes/(app)/liabilities/balance/+page.svelte)
- [tailwind.config.js](tailwind.config.js)
- [tests/fixture/eur-hledger/expense.json](tests/fixture/eur-hledger/expense.json)
- [tests/fixture/eur/expense.json](tests/fixture/eur/expense.json)

</details>



This page documents the core UI components and frontend functionality of Paisa's web interface. It covers the Svelte-based UI architecture, component organization, and the data visualization components that power the user experience.

## Component Architecture

The Paisa frontend is built using Svelte and TypeScript. The application uses Tailwind CSS for utility-based styling and Bulma for structural components, with custom styling defined in `src/common.scss` [src/common.scss:1-25]().

### Component Hierarchy and Natural Language Mapping

The following diagram bridges the visual "Natural Language" features users see with the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Visual UI Space (Natural Language)"
        V1["Monthly Cash Flow Chart"]
        V2["Budget Progress Bar"]
        V3["Financial Goal Card"]
        V4["Transaction List"]
        V5["Upcoming Bill Tracker"]
        V6["Asset Balance Table"]
    end

    subgraph "Code Entity Space (Svelte/TS)"
        C1["renderMonthlyFlow()"]
        C2["BudgetCard.svelte"]
        C3["GoalSummaryCard.svelte"]
        C4["TransactionCard.svelte"]
        C5["UpcomingCard.svelte"]
        C6["AssetsBalance.svelte"]
    end

    V1 --- C1
    V2 --- C2
    V3 --- C3
    V4 --- C4
    V5 --- C5
    V6 --- C6
```

Sources: [src/lib/cash_flow.ts:26-32](), [src/lib/components/BudgetCard.svelte:1-10](), [src/lib/components/GoalSummaryCard.svelte:1-12](), [src/lib/components/TransactionCard.svelte:1-15](), [src/lib/components/UpcomingCard.svelte:1-10](), [src/lib/components/AssetsBalance.svelte:1-15]()

## Visual Data Components

Paisa relies on specialized components to render complex financial data. These components often combine Svelte logic with D3.js for rendering.

### 1. Cash Flow Visualization
The `renderMonthlyFlow` function uses D3 to create a stacked bar chart representing income vs. expenses, including taxes, investments, and liabilities [src/lib/cash_flow.ts:26-102]().

- **Data Flow**: It accepts an array of `CashFlow` objects and calculates positions for income (including negative investments) and expenses (including taxes and positive investments) [src/lib/cash_flow.ts:94-102]().
- **Styling**: Uses a custom `texture` for tax bars to distinguish them from standard expenses [src/lib/cash_flow.ts:48-55]().
- **Interactivity**: Implements tippy.js tooltips to show granular details on hover [src/lib/cash_flow.ts:231-236]().

### 2. Budget Tracking
The `BudgetCard.svelte` component visualizes budget vs. actual spending [src/lib/components/BudgetCard.svelte:41-88]().
- **Logic**: It calculates `available` or `overspent` amounts and applies color coding (`success`, `info`, or `danger`) based on the status [src/lib/components/BudgetCard.svelte:15-23]().
- **Chart**: Invokes `renderBudget` via a Svelte action to draw a sparkline-style bar within the card [src/lib/components/BudgetCard.svelte:25-28]().

### 3. Transaction Rendering
Transactions are handled by `TransactionCard.svelte` and `Postings.svelte`.
- **TransactionCard**: Displays the payee, date, and a list of postings [src/lib/components/TransactionCard.svelte:22-50]().
- **Postings**: Formats individual account entries. If a posting uses a non-default currency, it displays the quantity and conversion rate [src/lib/components/Postings.svelte:6-14]().

Sources: [src/lib/cash_flow.ts:94-102](), [src/lib/components/BudgetCard.svelte:15-23](), [src/lib/components/TransactionCard.svelte:22-50](), [src/lib/components/Postings.svelte:6-14]()

## Icon and Color System

Paisa uses a sophisticated icon and color mapping system to make financial data recognizable at a glance.

### Icon Mapping Logic
The system maps account names to icons using a combination of manual configuration and a keyword-based stemmer [src/lib/icon.ts:71-84]().

```mermaid
graph LR
    A["Account Name (e.g., 'Expenses:Food')"] --> B{"User Configured?"}
    B -- "Yes" --> C["Return Custom Icon"]
    B -- "No" --> D["Split by ':' and take Last Part"]
    D --> E["Apply Stemmer (e.g., 'food')"]
    E --> F{"Lookup in ICON_LOOKUP"}
    F -- "Found" --> G["Return Glyph"]
    F -- "Not Found" --> H["Recurse to Parent Account"]
```

Sources: [src/lib/icon.ts:37-64](), [src/lib/icon.ts:71-84]()

### Color Palette
The application defines a central `COLORS` object in `src/lib/colors.ts` that maps financial concepts to specific hex codes [src/lib/colors.ts:301-319](). It includes:
- **Financial Status**: `gain`, `loss`, `warn`, `danger` [src/lib/colors.ts:302-306]().
- **Account Types**: `assets` (lightblue), `expenses` (red), `income` (green) [src/lib/colors.ts:317-319]().

## Backend Integration for Components

The frontend components are powered by specific backend logic that aggregates data into the structures expected by the UI.

| Frontend Component | Backend Source / Entity | Key Function |
|-------------------|-------------------------|--------------|
| `renderMonthlyFlow` | `internal/server/cash_flow.go` | `GetCashFlow` |
| `BudgetCard` | `internal/server/budget.go` | `GetBudget` |
| `AssetsBalance` | `internal/server/asset.go` | `GetAsset` |
| `Graph` (Sankey) | `internal/server/expense.go` | `computeHierarchyGraph` [internal/server/expense.go:87]() |

### Expense Graph Implementation
The `computeHierarchyGraph` function in the backend prepares the data for the Sankey diagrams seen in the expense view [internal/server/expense.go:87-123]().
1. **Node Creation**: It creates nodes for every account level (e.g., `Expenses`, `Expenses:Food`) [internal/server/expense.go:125-141]().
2. **Link Calculation**: It iterates through transactions, identifying "from" (negative amount) and "to" (positive amount) postings to build links between accounts [internal/server/expense.go:99-117]().
3. **Hierarchy Propagation**: The `addLink` function ensures that value flows are correctly attributed up the account hierarchy [internal/server/expense.go:143-169]().

Sources: [internal/server/expense.go:87-169](), [src/lib/cash_flow.ts:14-15]()

## Summary of Key Interfaces

| Interface | File | Description |
|-----------|------|-------------|
| `GoalSummary` | `src/lib/utils.ts` | Data structure for savings and retirement goals [src/lib/components/GoalSummaryCard.svelte:3]() |
| `AccountBudget` | `src/lib/utils.ts` | Contains forecast, actual, and rollover data for a single account [src/lib/components/BudgetCard.svelte:5]() |
| `Posting` | `src/lib/utils.ts` | Represents a single entry in a ledger transaction [src/lib/components/TransactionCard.svelte:8]() |
| `AssetBreakdown` | `src/lib/utils.ts` | Aggregated investment data including XIRR and market value [src/lib/components/AssetsBalance.svelte:2]() |

Sources: [src/lib/components/GoalSummaryCard.svelte:3](), [src/lib/components/BudgetCard.svelte:5](), [src/lib/components/TransactionCard.svelte:8](), [src/lib/components/AssetsBalance.svelte:2]()

---

# Page: Data Visualization

# Data Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/model/portfolio/portfolio.go](internal/model/portfolio/portfolio.go)
- [internal/server/portfolio.go](internal/server/portfolio.go)
- [src/lib/allocation.ts](src/lib/allocation.ts)
- [src/lib/components/Logo.svelte](src/lib/components/Logo.svelte)
- [src/lib/components/RecurringCard.svelte](src/lib/components/RecurringCard.svelte)
- [src/lib/components/Spinner.svelte](src/lib/components/Spinner.svelte)
- [src/lib/expense.ts](src/lib/expense.ts)
- [src/lib/expense/monthly.ts](src/lib/expense/monthly.ts)
- [src/lib/expense/yearly.ts](src/lib/expense/yearly.ts)
- [src/lib/gain.ts](src/lib/gain.ts)
- [src/lib/income.ts](src/lib/income.ts)
- [src/lib/income_statement.ts](src/lib/income_statement.ts)
- [src/lib/investment.ts](src/lib/investment.ts)
- [src/lib/liabilities/interest.ts](src/lib/liabilities/interest.ts)
- [src/lib/networth.ts](src/lib/networth.ts)
- [src/lib/portfolio.ts](src/lib/portfolio.ts)
- [src/lib/recurring.ts](src/lib/recurring.ts)
- [src/lib/repayment.ts](src/lib/repayment.ts)
- [svelte.config.js](svelte.config.js)

</details>



The Data Visualization system in Paisa is responsible for transforming financial data into visual representations that help users understand their financial status, trends, and patterns. This page documents the core visualization architecture, rendering components, and patterns used throughout the application.

For information about the financial analysis that generates the data being visualized, see [Financial Analysis](#2.5). For information about the UI components that contain these visualizations, see [Core Components](#3.1).

## Core Visualization Architecture

Paisa uses D3.js as its primary visualization library, with custom wrapper functions to standardize charts across the application.

### Visualization Flow

```mermaid
flowchart TD
    BD["Backend Data Sources"] --> API["API Endpoints"]
    API --> DT["Data Transformation Functions"]
    DT --> VR["Visualization Renderer Functions"]
    
    VR --> TL["Timeline Charts"]
    VR --> BK["Breakdown Charts"]
    VR --> TM["Treemaps"]
    VR --> CL["Calendars"]
    
    U["Utility Functions"]:::utilNode --> VR
    CS["Color Schemes"]:::utilNode --> VR
    LG["Legend Generation"]:::utilNode --> VR
    TT["Tooltip Formatting"]:::utilNode --> VR
    
    TL --> UI["UI Components"]
    BK --> UI
    TM --> UI
    CL --> UI
    
    classDef utilNode stroke-dasharray: 5 5;
```

Sources: [src/lib/portfolio.ts:43-54](), [src/lib/allocation.ts:22-38](), [src/lib/utils.ts]()

### Key Components

1.  **D3.js Integration**: All visualization modules import D3.js for data binding, DOM manipulation, and scale functions [src/lib/portfolio.ts:1-1](), [src/lib/allocation.ts:1-1]().
2.  **Utility Functions**: Standard formatting and helper functions like `formatCurrency`, `tooltip`, and `rem` for consistent visualization appearance [src/lib/utils.ts]().
3.  **Color Management**: Consistent color schemes across different visualizations using `COLORS` and `generateColorScheme` [src/lib/colors.ts](), [src/lib/allocation.ts:19-20]().
4.  **Responsive Rendering**: Visualizations calculate width based on the parent element's client width [src/lib/portfolio.ts:59-63](), [src/lib/allocation.ts:35-36]().

### Component Interaction

```mermaid
sequenceDiagram
    participant UI as "Svelte UI Component"
    participant Store as "Svelte Store"
    participant RenderFn as "Renderer Function"
    participant D3 as "D3.js"
    participant DOM as "SVG/HTML DOM"
    
    UI->>+RenderFn: Call with selector & data
    RenderFn->>D3: Select DOM element
    D3->>DOM: Create/Update SVG structure
    RenderFn->>D3: Bind data & define scales
    D3->>DOM: Generate visual elements
    RenderFn->>Store: Update legend data
    RenderFn-->>-UI: Return control function
    
    Note over UI,DOM: After initial render
    
    Store->>UI: State change notification
    UI->>RenderFn: Call control function
    RenderFn->>D3: Update visualization
    D3->>DOM: Transition to new state
```

Sources: [src/lib/expense/monthly.ts:131-140](), [src/lib/expense/yearly.ts:153-157]()

## Visualization Types

### Portfolio Visualization System

The portfolio visualization system renders investment breakdowns by security type, rating, and individual holdings.

```mermaid
flowchart TD
    PD["Portfolio Data"] --> FB["filterCommodityBreakdowns()"]
    FB --> RPB["renderPortfolioBreakdown()"]
    
    RPB --> SVG["SVG Element Creation"]
    RPB --> SC["Scale Configuration"]
    RPB --> AX["Axis Rendering"]
    
    SVG --> BR["Bar Rendering"]
    SVG --> TX["Text Elements"]
    SVG --> PT["Partition/Treemap"]
    
    PT --> RP["renderPartition()"]
    
    RP --> ST["d3.stratify()"]
    RP --> HR["Hierarchy Processing"]
    RP --> TR["Treemap Rendering"]
    
    BR --> TT["Tooltip Binding"]
    TX --> FT["Formatted Text"]
    TR --> TT
```

Sources: [src/lib/portfolio.ts:17-42](), [src/lib/portfolio.ts:44-54](), [src/lib/portfolio.ts:288-295]()

The portfolio visualization system consists of:

1.  **Data Filtering**: `filterCommodityBreakdowns` allows filtering portfolio data by selected commodities [src/lib/portfolio.ts:17-42]().
2.  **Main Renderer**: `renderPortfolioBreakdown` creates the primary bar chart visualization [src/lib/portfolio.ts:44-286]().
3.  **Hierarchical Visualization**: `renderPartition` (often called within portfolio/allocation contexts) creates treemaps for nested data [src/lib/portfolio.ts:288-368]().

### Asset Allocation Visualization

Asset allocation charts compare current holdings against predefined targets.

```mermaid
flowchart TD
    AD["Allocation Data"] --> RAT["renderAllocationTarget()"]
    AD --> RA["renderAllocation()"]
    
    RAT --> BT["Bar + Target Indicator"]
    RAT --> TMO["Treemap Overlay"]
    
    RA --> RP["renderPartition()"]
    RP --> CT["Category Treemap"]
    RP --> VT["Value Treemap"]
```

Sources: [src/lib/allocation.ts:22-25](), [src/lib/allocation.ts:226-229]()

The asset allocation visualization system includes:

1.  **Target Allocation**: `renderAllocationTarget` shows actual allocation compared to targets using a combination of bar charts and target indicators [src/lib/allocation.ts:22-224]().
2.  **Partitioned View**: `renderAllocation` creates treemap and partition visualizations for category and value breakdowns [src/lib/allocation.ts:226-237]().

### Expense Visualization

Expense visualization comprises multiple components for showing spending patterns:

1.  **Calendar View**: `renderCalendar` creates daily expense visualizations using pie charts inside a calendar grid [src/lib/expense/monthly.ts:24-124]().
2.  **Timeline**: `renderMonthlyExpensesTimeline` shows expense trends over time with stacked bar charts [src/lib/expense/monthly.ts:131-415]().
3.  **Yearly Analysis**: `renderYearlyExpensesTimeline` provides a high-level view of expenses across financial years [src/lib/expense/yearly.ts:153-248]().

Sources: [src/lib/expense/monthly.ts:24-124](), [src/lib/expense/monthly.ts:131-415](), [src/lib/expense/yearly.ts:153-248]()

### Income and Investment Visualization

1.  **Income Timeline**: `renderIncomeTimeline` visualizes income streams over time using stacked bars [src/lib/income.ts:22-175]().
2.  **Investment Timeline**: `renderMonthlyInvestmentTimeline` tracks investment flows, differentiating between credits and debits [src/lib/investment.ts:24-196]().
3.  **Gain Overview**: `renderOverview` in `gain.ts` provides a complex visualization of investment performance, including XIRR and gain/loss bars [src/lib/gain.ts:33-222]().

Sources: [src/lib/income.ts:22-175](), [src/lib/investment.ts:24-196](), [src/lib/gain.ts:33-222]()

### Net Worth and Liabilities

1.  **Net Worth Chart**: `renderNetworth` uses area and line charts to show net worth vs. net investment over time [src/lib/networth.ts:25-250]().
2.  **Interest Overview**: `renderOverview` in `interest.ts` visualizes loan balances, repayments, and interest accrued [src/lib/liabilities/interest.ts:63-228]().

Sources: [src/lib/networth.ts:25-250](), [src/lib/liabilities/interest.ts:63-228]()

## Visualization Components and Patterns

### Data Transformation Patterns

Most visualization modules follow these data transformation steps:

1.  **Grouping**: Group raw data by relevant dimensions (date, category, account) using `_.groupBy` [src/lib/investment.ts:51-51](), [src/lib/expense/monthly.ts:174-174]().
2.  **Aggregation**: Sum values within groups using `_.sum` or `_.sumBy` [src/lib/investment.ts:70-75](), [src/lib/income.ts:43-43]().
3.  **Default Values**: Apply default values (zeroes) for complete data structure to ensure smooth transitions [src/lib/investment.ts:44-47](), [src/lib/expense/monthly.ts:155-158]().
4.  **Formatting**: Format values for display using utility functions like `formatCurrency` [src/lib/utils.ts]().

Sources: [src/lib/investment.ts:44-75](), [src/lib/expense/monthly.ts:155-174](), [src/lib/income.ts:40-52]()

### Color Management

The application uses consistent color schemes across visualizations:

1.  **Base Colors**: Defined in `src/lib/colors.ts`.
2.  **Dynamic Generation**: `generateColorScheme` creates color scales for variable categories [src/lib/colors.ts](), [src/lib/investment.ts:124-124]().
3.  **Preference Handling**: `getColorPreference` is used to select appropriate color ranges for dark/light modes [src/lib/portfolio.ts:119-119]().

Sources: [src/lib/colors.ts](), [src/lib/portfolio.ts:119-119](), [src/lib/investment.ts:124-124]()

### Legend and Tooltip Implementation

1.  **Legend Generation**: Visualizations return a `Legend[]` array containing labels, colors, and shapes [src/lib/portfolio.ts:125-131](), [src/lib/investment.ts:191-195]().
2.  **Tooltip Formatting**: The `tooltip` utility creates HTML content for Tippy.js tooltips, often displaying detailed breakdowns of a specific data point [src/lib/investment.ts:164-176](), [src/lib/expense/monthly.ts:49-65]().

Sources: [src/lib/portfolio.ts:125-131](), [src/lib/investment.ts:164-195](), [src/lib/expense/monthly.ts:49-65]()

## Backend Data Integration

The visualization system integrates with backend data through structured Go models and API handlers.

### Portfolio Data Flow

```mermaid
flowchart LR
    DB[(SQLite DB)]-->PM["Portfolio Model"]
    PM-->PQ["Portfolio Query"]
    PQ-->PS["Portfolio Service"]
    PS-->PE["Portfolio Endpoint"]
    
    COM["Commodity Models"]-->PS
    
    PE-->FE["Frontend API Client"]
    FE-->PV["Portfolio Visualizations"]
    
    subgraph Backend
        DB
        PM["portfolio.Portfolio struct"]
        PQ["portfolio.GetPortfolios()"]
        PS["server.GetPortfolioAllocation()"]
        PE["/api/portfolio endpoint"]
        COM["commodity.FindByName()"]
    end
    
    subgraph Frontend
        FE
        PV["renderPortfolioBreakdown()"]
    end
```

Sources: [internal/server/portfolio.go:60-69](), [internal/server/portfolio.go:143-158](), [src/lib/portfolio.ts:44-286]()

The backend provides structured portfolio data via `GetPortfolioAllocation` [internal/server/portfolio.go:60-69](), which calculates aggregates based on dimensions like `SecurityType`, `Rating`, and `Industry` [internal/server/portfolio.go:92-140](). This data is then consumed by `renderPortfolioBreakdown` in the frontend [src/lib/portfolio.ts:44-54]().

## Responsiveness and State Management

The visualization system handles responsiveness and state changes:

1.  **Container-Based Sizing**: Visualizations adapt to their container size using `clientWidth` [src/lib/portfolio.ts:61-61](), [src/lib/allocation.ts:35-35]().
2.  **Transitions**: D3 transitions are used to animate changes when data is updated [src/lib/portfolio.ts:145-145](), [src/lib/portfolio.ts:199-199]().
3.  **State Integration**: Svelte stores (like `groupsStore` and `monthStore`) are passed to renderers to allow bidirectional updates between the UI and the chart [src/lib/expense/monthly.ts:131-135]().

Sources: [src/lib/portfolio.ts:61-145](), [src/lib/allocation.ts:35-35](), [src/lib/expense/monthly.ts:131-135]()

---

# Page: Editor System

# Editor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/server/editor.go](internal/server/editor.go)
- [internal/server/sheet.go](internal/server/sheet.go)
- [internal/utils/utils.go](internal/utils/utils.go)
- [src/lib/components/SearchQuery.svelte](src/lib/components/SearchQuery.svelte)
- [src/lib/editor.ts](src/lib/editor.ts)
- [src/lib/parser.ts](src/lib/parser.ts)
- [src/lib/search/parser/cases.txt](src/lib/search/parser/cases.txt)
- [src/lib/search/parser/highlight.js](src/lib/search/parser/highlight.js)
- [src/lib/search_query_editor.ts](src/lib/search_query_editor.ts)
- [src/lib/sheet.ts](src/lib/sheet.ts)
- [src/lib/sheet/cases.txt](src/lib/sheet/cases.txt)
- [src/lib/sheet/functions.ts](src/lib/sheet/functions.ts)
- [src/lib/sheet/highlight.js](src/lib/sheet/highlight.js)
- [src/lib/sheet/interpreter.ts](src/lib/sheet/interpreter.ts)
- [src/lib/sheet/language.grammar](src/lib/sheet/language.grammar)
- [src/lib/sheet/language.ts](src/lib/sheet/language.ts)
- [src/lib/sheet/parser.js](src/lib/sheet/parser.js)
- [src/lib/sheet/parser.terms.js](src/lib/sheet/parser.terms.js)
- [src/routes/(app)/ledger/editor/[slug]/+page.svelte](src/routes/(app)/ledger/editor/[slug]/+page.svelte)
- [src/routes/(app)/ledger/price/+page.svelte](src/routes/(app)/ledger/price/+page.svelte)
- [src/routes/(app)/more/sheets/[slug]/+page.svelte](src/routes/(app)/more/sheets/[slug]/+page.svelte)

</details>



The Editor System in Paisa provides a rich text editing experience for working with financial data files. This system includes specialized editors for ledger files, computational sheets, and search queries, each with tailored functionality for their specific use cases.

## Architecture Overview

The Editor System consists of several specialized editors built on top of the CodeMirror editor framework. Each editor type is customized with specific language support, validation, and autocompletion tailored to its purpose.

```mermaid
flowchart TD
    subgraph "Frontend Editor Components"
        LE["EditorView (Ledger)"]
        SE["EditorView (Sheet)"]
        SQE["EditorView (Search)"]
        DE["MergeView (Diff)"]
    end

    subgraph "Core Editor Services"
        CS["basicSetup"]
        LS["StreamLanguage / sheetLanguage"]
        LC["linter()"]
        AC["autocompletion()"]
        BP["Backup Service"]
    end

    subgraph "Backend API"
        FO["SaveFile / GetFiles"]
        VL["ValidateFile / validateFile"]
        SY["Sync()"]
    end

    LE --> CS
    SE --> CS
    SQE --> CS
    DE --> CS

    CS --> LS
    CS --> LC
    CS --> AC

    LE --> |"POST /api/editor/validate"| VL
    LE --> |"POST /api/editor/save"| FO
    SE --> |"POST /api/sheets/save"| FO
    
    FO --> SY
```

Sources: [src/lib/editor.ts:1-171](), [src/lib/sheet.ts:1-186](), [src/lib/search_query_editor.ts:1-696](), [internal/server/editor.go:1-199]()

## Editor Types

Paisa implements three distinct editor types, each serving different purposes:

| Editor Function | File Path | Primary Use Case |
| :--- | :--- | :--- |
| `createEditor` | [src/lib/editor.ts:65-113]() | Editing `.ledger` or journal files with CLI-backed validation. |
| `createDiffEditor` | [src/lib/editor.ts:48-63]() | Read-only comparison between current content and backups. |
| `createEditor` (Sheet) | [src/lib/sheet.ts:89-186]() | Computational sheets using a custom expression language. |
| `createEditor` (Query) | [src/lib/search_query_editor.ts:634-696]() | Building complex transaction filters. |

### Ledger File Editor

The Ledger File Editor is the primary interface for managing plain text accounting files. It uses a `StreamLanguage` definition to provide syntax highlighting for ledger directives.

#### Implementation Details
The editor is initialized in `src/lib/editor.ts` and used in the ledger editor route [src/routes/(app)/ledger/editor/[slug]/+page.svelte:165-172](). It includes a `linter` that performs an asynchronous POST request to `/api/editor/validate` [src/lib/editor.ts:24-34]().

**Key Functions:**
- `updateContent`: Replaces the entire document while attempting to preserve the cursor's line and column position [src/lib/editor.ts:140-152]().
- `moveToLine`: Scrolls the view to a specific line number and optionally sets the cursor [src/lib/editor.ts:123-138]().
- `pretty`: Formats the ledger content using the journal formatter [src/routes/(app)/ledger/editor/[slug]/+page.svelte:113-118]().

Sources: [src/lib/editor.ts:65-113](), [src/lib/parser.ts:23-151](), [src/routes/(app)/ledger/editor/[slug]/+page.svelte:1-216]()

### Sheet Editor

The Sheet Editor provides a computational environment. It parses text into an Abstract Syntax Tree (AST) and evaluates it against financial data.

#### Evaluation Data Flow
The editor uses a custom `sheetLanguage` parser [src/lib/sheet.ts:16-30](). Evaluation is triggered via a `linter` extension that runs every 300ms [src/lib/sheet.ts:134-144]().

```mermaid
flowchart LR
    subgraph "Evaluation Pipeline"
        Doc["editor.state.doc"]
        Parser["skip_comment.parse()"]
        AST["buildAST()"]
        Env["Environment"]
        Eval["AST.evaluate(env)"]
        Store["sheetEditorState"]
    end

    Doc --> Parser
    Parser --> AST
    AST --> Eval
    Env --> Eval
    Eval --> Store
```

**Financial Functions:**
The interpreter provides a scope containing financial primitives:
- `cost()`: Sums the `amount` of postings [src/lib/sheet/functions.ts:8-13]().
- `balance()`: Sums the `market_amount` of postings [src/lib/sheet/functions.ts:15-20]().
- `fifo()`: Calculates available lots using First-In-First-Out logic [src/lib/sheet/functions.ts:35-73]().

Sources: [src/lib/sheet.ts:89-186](), [src/lib/sheet/interpreter.ts:15-86](), [src/lib/sheet/functions.ts:1-83]()

### Search Query Editor

The Search Query Editor handles the custom Paisa query language. It maps syntax nodes to `TransactionPredicate` functions.

**Query AST Entities:**
- `ConditionAST`: Represents a triple like `account = Assets` [src/lib/search_query_editor.ts:161-171]().
- `BooleanBinaryAST`: Handles `AND`/`OR` logic [src/lib/search_query_editor.ts:226-236]().
- `DateValueAST`: Parses date strings like `[2024/01]` into `DateRange` objects [src/lib/search_query_editor.ts:99-106]().

Sources: [src/lib/search_query_editor.ts:23-250](), [src/lib/search_query_editor.ts:634-696]()

## Server-side Editor Support

The Go backend handles file persistence, backups, and external validation via the ledger CLI.

### File Persistence and Backups
When `SaveFile` is called, the system:
1. Validates the content [internal/server/editor.go:73-76]().
2. Checks if the file exists and determines permissions [internal/server/editor.go:95-107]().
3. Creates a backup file with a timestamped suffix [internal/server/editor.go:87-118]().
4. Writes the new content and triggers a database `Sync` [internal/server/editor.go:121-127]().

```go
// Backup naming convention
backupPath := filePath + ".backup." + time.Now().Format("2006-01-02-15-04-05.000")
```

### External Validation
The `validateFile` function [internal/server/editor.go:137-156]() writes content to a temporary file and invokes `ledger.Cli().ValidateFile()`. This allows Paisa to leverage the underlying ledger engine for strict syntax and balance checking.

Sources: [internal/server/editor.go:72-130](), [internal/server/editor.go:137-156]()

## Editor State Management

Paisa uses Svelte stores to track editor health and document status across the UI.

| Store | Properties Tracked | File |
| :--- | :--- | :--- |
| `editorState` | `hasUnsavedChanges`, `undoDepth`, `redoDepth`, `errors` | [src/lib/editor.ts:99-107]() |
| `sheetEditorState` | `pendingEval`, `evalDuration`, `results`, `currentLine` | [src/lib/sheet.ts:162-180]() |

Sources: [src/lib/editor.ts:11-22](), [src/lib/sheet.ts:14-18]()

---

# Page: Data Import

# Data Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/import.md](docs/reference/import.md)
- [fixture/import/HDFC Account Statement/statement.ledger](fixture/import/HDFC Account Statement/statement.ledger)
- [fixture/import/Kuvera Transactions/report.ledger](fixture/import/Kuvera Transactions/report.ledger)
- [fixture/import/Paytm/statement.csv](fixture/import/Paytm/statement.csv)
- [fixture/import/Paytm/statement.ledger](fixture/import/Paytm/statement.ledger)
- [fixture/import/SBI Account Statement/statement.ledger](fixture/import/SBI Account Statement/statement.ledger)
- [fixture/import/Value Research/transactions.ledger](fixture/import/Value Research/transactions.ledger)
- [fixture/import/Value Research/transactions.xls](fixture/import/Value Research/transactions.xls)
- [internal/model/template/template.go](internal/model/template/template.go)
- [internal/model/template/templates/Consolidated Account Statement.handlebars](internal/model/template/templates/Consolidated Account Statement.handlebars)
- [internal/model/template/templates/HDFC Account Statement XLS.handlebars](internal/model/template/templates/HDFC Account Statement XLS.handlebars)
- [internal/model/template/templates/HDFC Account Statement.handlebars](internal/model/template/templates/HDFC Account Statement.handlebars)
- [internal/model/template/templates/ICICI Credit Card Statement.handlebars](internal/model/template/templates/ICICI Credit Card Statement.handlebars)
- [internal/model/template/templates/IDFC First Credit Card Pdf.handlebars](internal/model/template/templates/IDFC First Credit Card Pdf.handlebars)
- [internal/model/template/templates/Kuvera Transactions.handlebars](internal/model/template/templates/Kuvera Transactions.handlebars)
- [internal/model/template/templates/Mint.handlebars](internal/model/template/templates/Mint.handlebars)
- [internal/model/template/templates/Paytm.handlebars](internal/model/template/templates/Paytm.handlebars)
- [internal/model/template/templates/SBI Account Statement.handlebars](internal/model/template/templates/SBI Account Statement.handlebars)
- [internal/model/template/templates/Value Research.handlebars](internal/model/template/templates/Value Research.handlebars)
- [src/lib/components/JsonSchemaForm.svelte](src/lib/components/JsonSchemaForm.svelte)
- [src/lib/handlebars_parser.ts](src/lib/handlebars_parser.ts)
- [src/lib/import.test.ts](src/lib/import.test.ts)
- [src/lib/pdf.ts](src/lib/pdf.ts)
- [src/lib/spreadsheet.ts](src/lib/spreadsheet.ts)
- [src/lib/template_editor.ts](src/lib/template_editor.ts)
- [src/lib/template_helpers.ts](src/lib/template_helpers.ts)
- [vite.config.js](vite.config.js)

</details>



This document explains how to import financial data from external sources into Paisa. It covers the file import feature that allows conversion of CSV, TXT, XLS, XLSX, and PDF files into ledger-format transactions using customizable templates.

## Overview of the Import System

Paisa provides a flexible system for importing financial data from various external sources, including bank statements, credit card statements, and investment reports. The import mechanism consists of three key components:

1.  **File Parsing** - Handles various file formats and converts them to a uniform internal representation.
2.  **Template Processing** - Uses Handlebars templates to transform parsed data into ledger transactions.
3.  **Helper Functions** - Provides utility functions for data manipulation and account prediction.

### Data Import Flow

```mermaid
flowchart TD
    subgraph "Input Files"
        CSV["CSV/TXT Files"]
        Excel["XLS/XLSX Files"]
        PDF["PDF Files"]
    end

    subgraph "Import Processing [src/lib/spreadsheet.ts]"
        Parse["parse() function"]
        Transform["asRows() function"]
        Template["render() function"]
    end

    subgraph "Output"
        LedgerFile["Ledger Transactions"]
    end

    CSV --> Parse
    Excel --> Parse
    PDF --> |"Experimental"| PDFParser["pdf2array() [src/lib/pdf.ts]"]
    PDFParser --> Parse
    
    Parse --> |"Standardized Data"| Transform
    Transform --> |"Row Objects"| Template
    Template --> |"Handlebars Output"| LedgerFile
```

Sources: [src/lib/spreadsheet.ts:13-68](), [src/lib/pdf.ts:59-152](), [docs/reference/import.md:5-32]()

## Import Interface Components

The import interface consists of three main components:

1.  **File Preview** - Shows the content of the uploaded file in a tabular format.
2.  **Ledger Preview** - Displays the generated ledger transactions after template application.
3.  **Template Editor** - Provides a code editor to customize the conversion template.

```mermaid
flowchart LR
    subgraph "Import Page Interface"
        FilePreview["File Preview"]
        TemplateEditor["Template Editor [src/lib/template_editor.ts]"]
        LedgerPreview["Ledger Preview"]
    end

    User["User"] --> |"1. Drag & Drop"| FilePreview
    User --> |"2. Edit Handlebars"| TemplateEditor
    FilePreview --> |"ROW/SHEET Data"| Processor["Handlebars.compile()"]
    TemplateEditor --> |"Template Logic"| Processor
    Processor --> |"Generated Ledger"| LedgerPreview
```

Sources: [docs/reference/import.md:15-21](), [src/lib/template_editor.ts:56-87]()

## File Parsing System

Paisa supports multiple file formats and uses different parsing strategies for each type. The entry point is the `parse` function in `src/lib/spreadsheet.ts`.

| File Type | Library / Function | Implementation Detail |
| :--- | :--- | :--- |
| **CSV/TXT** | `PapaParse` | Uses `delimitersToGuess` to handle varied formats [src/lib/spreadsheet.ts:70-83](). |
| **XLSX/XLS** | `xlsx` & `xlsx-populate` | Supports password-protected files via `XlsxPopulate` [src/lib/spreadsheet.ts:85-128](). |
| **PDF** | `pdfjs-dist` | Custom `pdf2array` logic for row/cell reconstruction [src/lib/pdf.ts:59-152](). |

### PDF Row Reconstruction
PDF import is experimental. Since PDF is a presentation format, Paisa must reconstruct a table structure by:
1.  Extracting text items with `x, y` coordinates [src/lib/pdf.ts:86-95]().
2.  Sorting items by Y-coordinate with a tolerance (`yTolerance`) to group them into rows [src/lib/pdf.ts:104-114]().
3.  Merging adjacent text items into single cells if they fall within `WORD_SPACE_TOLERANCE` [src/lib/pdf.ts:34-51]().

Sources: [src/lib/spreadsheet.ts:13-24](), [src/lib/pdf.ts:1-152]()

## Template System

The template system uses Handlebars to define how file rows should be converted to ledger transactions.

### Template Data Objects
Templates have access to:
*   `ROW`: The current row being processed. Columns are alphabetic (`ROW.A`, `ROW.B`).
*   `SHEET`: The entire file content as an array of rows.
*   `index`: The current row number, accessible via `ROW.index`.

### Code Entity Association

```mermaid
classDiagram
    class SpreadsheetLib {
        +parse(File) Result
        +asRows(Result) Array
        +render(rows, template) string
    }
    class TemplateHelpers {
        +predictAccount()
        +amount()
        +date()
        +isDate()
    }
    class TemplateEditor {
        +createEditor()
        +lint()
    }
    SpreadsheetLib ..> TemplateHelpers : uses helpers during render
    TemplateEditor ..> SpreadsheetLib : calls render on change
```

Sources: [src/lib/spreadsheet.ts:26-36](), [docs/reference/import.md:66-153](), [src/lib/template_helpers.ts:98-175]()

## Template Helpers

Paisa provides numerous helper functions in `src/lib/template_helpers.ts` to facilitate data transformation.

### Account Prediction
The `predictAccount` helper uses a TF-IDF algorithm to suggest accounts based on historical ledger data.
*   **Tokenization**: Splits strings and removes `STOP_WORDS` like "growth", "direct", "plan" [src/lib/template_helpers.ts:7-20]().
*   **Similarity**: Uses `compute-cosine-similarity` to compare the current row against existing transactions in the `accountTfIdf` store [src/lib/template_helpers.ts:56-75]().
*   **Logic**: If a match is found above a certain threshold, it returns the matched account name; otherwise, it returns a name with an `Unknown` suffix [src/lib/template_helpers.ts:126-156]().

### Common Helpers
*   **`amount(str, options)`**: Cleans currency symbols and parentheses (e.g., `(100)` to `-100`) [src/lib/template_helpers.ts:160-163]().
*   **`date(str, format)`**: Parses a string using `dayjs` and returns `YYYY/MM/DD` [src/lib/template_helpers.ts:164-166]().
*   **`isDate(str, format)`**: Validates if a cell matches a specific date pattern [src/lib/template_helpers.ts:120-125]().
*   **`regexpMatch(str, regexp, options)`**: Extracts data using regex groups [src/lib/template_helpers.ts:198-209]().

Sources: [src/lib/template_helpers.ts:1-251](), [docs/reference/import.md:155-332]()

## Template Management

Templates are written in Handlebars and can be edited in the UI using a CodeMirror-based editor.

### Editor Features
*   **Syntax Highlighting**: Custom parser for Handlebars keywords and Paisa helpers [src/lib/handlebars_parser.ts:1-58]().
*   **Linting**: Real-time validation using `Handlebars.parse()` to catch syntax errors [src/lib/template_editor.ts:32-54]().
*   **Built-in Templates**: Paisa includes pre-defined templates for various banks (e.g., HDFC, SBI, ICICI) and platforms like Paytm or Kuvera [internal/model/template/templates/]().

### Example Template (HDFC Account Statement)
```handlebars
{{#if (isDate ROW.A "DD/MM/YY")}}
  {{date ROW.A "DD/MM/YY"}} {{ROW.B}}
  {{#if (eq (trim ROW.E) "0.00")}}
    {{predictAccount prefix="Expenses"}}      {{trim ROW.D}} INR
    Assets:Checking:HDFC
  {{else}}
    Assets:Checking:HDFC                      {{trim ROW.E}} INR
    {{predictAccount prefix="Income"}}
  {{/if}}
{{/if}}
```
[internal/model/template/templates/HDFC Account Statement.handlebars:1-11]()

Sources: [src/lib/template_editor.ts:1-94](), [docs/reference/import.md:52-58]()

---

# Page: Goals and Planning

# Goals and Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/goals/index.md](docs/reference/goals/index.md)
- [docs/reference/goals/savings.md](docs/reference/goals/savings.md)
- [internal/server/goal/goal.go](internal/server/goal/goal.go)
- [internal/server/goal/retirement.go](internal/server/goal/retirement.go)
- [internal/server/goal/savings.go](internal/server/goal/savings.go)
- [src/lib/budget.ts](src/lib/budget.ts)
- [src/lib/components/Actions.svelte](src/lib/components/Actions.svelte)
- [src/lib/components/BudgetCard.svelte](src/lib/components/BudgetCard.svelte)
- [src/lib/components/GoalSummaryCard.svelte](src/lib/components/GoalSummaryCard.svelte)
- [src/lib/components/LevelItem.svelte](src/lib/components/LevelItem.svelte)
- [src/lib/goals.ts](src/lib/goals.ts)
- [src/routes/(app)/+page.svelte](src/routes/(app)/+page.svelte)
- [src/routes/(app)/cash_flow/yearly/+page.svelte](src/routes/(app)/cash_flow/yearly/+page.svelte)
- [src/routes/(app)/expense/monthly/+page.svelte](src/routes/(app)/expense/monthly/+page.svelte)
- [src/routes/(app)/more/goals/retirement/[slug]/+page.svelte](src/routes/(app)/more/goals/retirement/[slug]/+page.svelte)
- [src/routes/(app)/more/goals/savings/[slug]/+page.svelte](src/routes/(app)/more/goals/savings/[slug]/+page.svelte)

</details>



This document describes the financial goals and planning functionality within Paisa. The system enables users to track progress towards savings targets and retirement planning through goal setting, automated forecasting, and visualization tools.

## Overview

The goals system allows users to define long-term financial objectives and track their progress. Paisa supports two primary goal types:

1.  **Savings Goals**: For specific financial targets with amounts and optional target dates.
2.  **Retirement Goals**: For tracking retirement readiness based on yearly expenses and safe withdrawal rates (SWR).

Both goal types integrate with Paisa's ledger data to automatically track progress based on actual account balances.

### System Architecture

The following diagram bridges the natural language concepts to the specific code entities responsible for the goals system.

```mermaid
flowchart TD
    subgraph "Frontend Components (Svelte)"
        GSC["GoalSummaryCard.svelte"]
        SGD["savings/[slug]/+page.svelte"]
        RGD["retirement/[slug]/+page.svelte"]
        GLIB["lib/goals.ts"]
    end

    subgraph "Backend Entities (Go)"
        GSV["goal/goal.go"]
        SVG["goal/savings.go"]
        RTG["goal/retirement.go"]
        ACC["accounting/balance.go"]
    end

    subgraph "Data Flow"
        API["/api/dashboard"]
        APIS["/api/goals/savings/:name"]
        APIR["/api/goals/retirement/:name"]
    end

    GSC -- "requests" --> API
    API -- "calls" --> GSV
    GSV -- "summarizes" --> SVG
    GSV -- "summarizes" --> RTG

    SGD -- "requests" --> APIS
    RGD -- "requests" --> APIR

    SVG -- "queries" --> ACC
    RTG -- "queries" --> ACC
```

Sources: [src/routes/(app)/+page.svelte:32-78](), [internal/server/goal/goal.go:1-51](), [src/lib/goals.ts:1-90]()

## Goal Types and Configuration

Paisa supports two distinct goal types, each with their own configuration parameters and calculation methods.

### Savings Goals

Savings goals track progress toward specific monetary targets, such as a home down payment or emergency fund.

*   **Current Progress**: Calculated using `accounting.CurrentBalance` from specified accounts [internal/server/goal/savings.go:17-17]().
*   **Investment Total**: Tracks the cost basis using `accounting.CostBalance` [internal/server/goal/savings.go:35-35]().
*   **Gain/Loss**: The difference between current value and investment cost [internal/server/goal/savings.go:48-48]().

### Retirement Goals

Retirement goals focus on financial independence.

*   **Target Calculation**: Target is calculated as `YearlyExpenses / (SWR / 100)` [internal/server/goal/retirement.go:25-25]().
*   **Expense Averaging**: If `YearlyExpenses` is not provided, `calculateAverageExpense` computes the average of the last two years of expenses from the ledger [internal/server/goal/retirement.go:38-44]().

### Data Models

The following diagram illustrates the relationship between the configuration and the summary model.

```mermaid
classDiagram
    class GoalSummary {
        +String Type
        +String Name
        +String Id
        +String Icon
        +Decimal Current
        +Decimal Target
        +String TargetDate
        +Int Priority
    }
    
    class SavingsGoal {
        +String Name
        +Float Target
        +String TargetDate
        +Float Rate
        +String[] Accounts
    }
    
    class RetirementGoal {
        +String Name
        +Float YearlyExpenses
        +Float SWR
        +String[] Savings
    }
    
    GoalSummary <.. SavingsGoal : getSavingsSummary()
    GoalSummary <.. RetirementGoal : getRetirementSummary()
```

Sources: [internal/server/goal/goal.go:13-22](), [internal/server/goal/savings.go:15-29](), [internal/server/goal/retirement.go:16-36]()

## Forecasting and Projection System

The frontend provides sophisticated forecasting to predict when goals will be achieved.

### Forecasting Methods

The system uses two primary strategies in `src/lib/goals.ts`:

1.  **Financial Projections (`project` function)**:
    *   Used when a target date and expected rate of return are specified [src/lib/goals.ts:58-90]().
    *   Utilizes the `financial` library to calculate future values (`financial.fv`) [src/lib/goals.ts:84-84]().
2.  **ARIMA Modeling (`forecast` function)**:
    *   Used for time-series forecasting when historical patterns are the primary guide [src/lib/goals.ts:92-105]().
    *   Attempts multiple configurations (p, d, q) to find a fit that reaches the target [src/lib/goals.ts:93-104]().

### Calculation Utilities

The `solvePMTOrNper` function determines the monthly investment needed or the date the goal will be reached [src/lib/goals.ts:26-56]().

*   **PMT**: If a target date is valid, it solves for the monthly payment [src/lib/goals.ts:44-44]().
*   **NPER**: If a monthly payment is provided, it solves for the number of periods (months) until completion [src/lib/goals.ts:50-52]().

Sources: [src/lib/goals.ts:26-144]()

## Visualization Components

The frontend utilizes D3.js and Svelte components to render financial data.

### Progress and Timelines

*   **`renderProgress`**: A D3-based function that draws the historical savings line, the forecast area (including error margins), and milestones [src/lib/goals.ts:160-240]().
*   **`renderInvestmentTimeline`**: Visualizes monthly contributions over time [src/lib/goals.ts:21-21]().
*   **`GoalSummaryCard.svelte`**: A dashboard component showing a progress bar and high-level metrics [src/lib/components/GoalSummaryCard.svelte:1-75]().

### Detail Pages

Detailed views are handled by specific routes that aggregate API data and trigger rendering:

*   **Retirement Detail**: Fetches data from `/api/goals/retirement/:name` and calculates progress relative to yearly expenses [src/routes/(app)/more/goals/retirement/[slug]/+page.svelte:63-78]().
*   **Savings Detail**: Fetches data from `/api/goals/savings/:name` and invokes `solvePMTOrNper` to show the monthly investment needed [src/routes/(app)/more/goals/savings/[slug]/+page.svelte:77-95]().

```mermaid
flowchart TD
    subgraph "D3 Rendering (lib/goals.ts)"
        RP["renderProgress()"]
        RIT["renderInvestmentTimeline()"]
    end

    subgraph "Svelte Components"
        GSC["GoalSummaryCard.svelte"]
        PWB["ProgressWithBreakpoints.svelte"]
    end

    subgraph "Logic"
        ARIMA["arima/async"]
        FIN["financial"]
    end

    RP --> ARIMA
    RP --> FIN
    RIT --> FIN
    GSC --> PWB
```

Sources: [src/lib/goals.ts:160-240](), [src/routes/(app)/more/goals/savings/[slug]/+page.svelte:97-112](), [src/lib/components/GoalSummaryCard.svelte:34-75]()

## Backend Implementation Details

The backend handlers in `internal/server/goal/` process ledger data into a format suitable for the frontend.

### Savings Detail Logic

The `getSavingsDetail` function performs the following steps:
1.  Queries all assets matching the goal's account globs [internal/server/goal/savings.go:32-32]().
2.  Populates market prices for assets [internal/server/goal/savings.go:33-33]().
3.  Calculates `savingsTimeline` using `accounting.RunningBalance` [internal/server/goal/savings.go:49-49]().
4.  Calculates XIRR using `service.XIRR` [internal/server/goal/savings.go:54-54]().

### Retirement Detail Logic

The `getRetirementDetail` function follows a similar flow:
1.  Filters savings accounts [internal/server/goal/retirement.go:47-47]().
2.  Calculates yearly expenses (either from config or historical average) [internal/server/goal/retirement.go:55-58]().
3.  Returns a breakdown of balances and the running timeline [internal/server/goal/retirement.go:62-75]().

Sources: [internal/server/goal/savings.go:31-58](), [internal/server/goal/retirement.go:46-76]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [flake.lock](flake.lock)
- [flake/default.nix](flake/default.nix)
- [flake/node-env.nix](flake/node-env.nix)
- [flake/node-package.nix](flake/node-package.nix)
- [flake/override.nix](flake/override.nix)
- [shell.nix](shell.nix)
- [src/happydom.ts](src/happydom.ts)

</details>



## Purpose and Scope

This guide provides comprehensive instructions for developers who want to contribute to the Paisa personal finance manager. It covers setting up a development environment, building from source, testing, and the release process. For information about deploying Paisa in various environments, see the [Deployment Guide](#5).

## Development Environment Setup

Paisa is a full-stack application with a Go backend and a Svelte/TypeScript frontend. The project supports development through two primary methods: using Nix (recommended) or manual setup.

### Using Nix (Recommended)

Nix provides a consistent development environment across platforms.

```mermaid
flowchart TD
    A["Install Nix"] --> B["Clone Repository"]
    B --> C["nix develop"]
    C --> D["Development Shell"]
    D --> E1["make develop"]
    D --> E2["make test"]
    D --> E3["make install"]
```

1. Install [Nix](https://nixos.org/download.html)
2. Clone the repository: `git clone https://github.com/ananthakumaran/paisa`
3. Enter the development shell: `nix develop`

The development shell, defined in `shell.nix`, provides all required dependencies:
- **Go**: 1.24 [shell.nix:5]()
- **Node.js**: 22 [shell.nix:9]()
- **JavaScript Runtime**: Bun [shell.nix:11]()
- **Databases**: SQLite [shell.nix:8]()
- **Accounting Tools**: Ledger and HLedger [shell.nix:19-20]()
- **Documentation**: MkDocs with Material theme [shell.nix:15]()

Sources: [shell.nix:1-29](), [flake.lock:1-75]()

### Manual Setup

If you prefer not to use Nix:

1. Install Go 1.24 or later
2. Install Node.js 22.x
3. Install SQLite
4. Install Ledger or HLedger
5. Install dependencies:
   ```bash
   npm install
   go mod download
   ```

## Build System

Paisa uses a `Makefile` to orchestrate the build process between the Go backend and Svelte frontend. For details, see [Build System](#4.1).

```mermaid
flowchart TD
    subgraph "Frontend"
        F1["TypeScript/Svelte Source"]
        F2["npm run build"]
        F3["Static Assets"]
    end
    
    subgraph "Backend"
        B1["Go Source"]
        B2["go build"]
        B3["paisa Binary"]
    end
    
    subgraph "Desktop App"
        D1["Wails"]
        D2["wails build"]
        D3["Desktop Binary"]
    end
    
    F1 --> F2
    F2 --> F3
    B1 --> B2
    B2 --> B3
    F3 --> B2
    B3 --> D1
    D1 --> D2
    D2 --> D3
```

### Core Build Commands

- **Full Install**: `make install` builds the JS assets, the Go binary, and installs it to the Go path [Makefile:61-64]().
- **JS Build**: `make jsbuild` runs `npm run build` to compile Svelte components [Makefile:45-46]().
- **Windows Cross-Compilation**: The project supports building for Windows using MinGW [Makefile:51-52]().

Sources: [Makefile:45-64]()

## Development Workflow

### Running in Development Mode

The most efficient way to develop locally is using `make develop` [Makefile:4-5](). This command uses `concurrently` to run:
1. `make serve`: A backend watcher using `nodemon` that restarts the Go server on file changes [Makefile:7-8]().
2. `npm run dev`: The Svelte development server with hot module replacement.

For debugging with deterministic data, `make debug` starts the server with a fixed "now" date of `2022-02-07` [Makefile:10-14]().

### Development Components

```mermaid
graph TD
    subgraph "Development Environment"
        GO["go run . serve (port 3000)"]
        JS["npm run dev (port 8080)"]
        DEV["Developer"]
    end
    
    DEV -->|"Code Changes"| GO
    DEV -->|"Code Changes"| JS
    JS -->|"API Requests"| GO
    DEV -->|"http://localhost:8080"| JS
```

Sources: [Makefile:4-15]()

## Testing

Paisa uses a multi-layered testing approach. For details, see [Testing](#4.3).

### Running Tests

To run the full suite:
```bash
make test
```
This command executes `jsbuild`, followed by `jstest`, and finally `go test ./...` [Makefile:48-49]().

### Frontend Testing
JavaScript tests are executed using `bun test` [Makefile:40-41](). A custom `happydom.ts` is used to provide a DOM environment for Svelte component testing [src/happydom.ts:1-4]().

### Test Fixtures
Paisa relies on transaction fixtures. The command `make fixture/main.transactions.json` automates the generation of test data by initializing a temporary ledger, running a local server, and capturing the API output [Makefile:66-72]().

Sources: [Makefile:36-49](), [Makefile:66-72](), [src/happydom.ts:1-4]()

## Release Process

The release process involves building binaries for multiple platforms and publishing Docker images. For details, see [Release Process](#4.2).

### Deployment and Distribution
- **Demo Deployment**: The `make deploy` command builds a demo Docker image and deploys it to Fly.io [Makefile:55-59]().
- **Nix Packages**: Frontend dependencies are managed via `node2nix`, which generates `flake/node-package.nix` and `flake/node-env.nix` to ensure reproducible builds within the Nix ecosystem [Makefile:78-84]().

Sources: [Makefile:55-59](), [flake/node-package.nix:1-15](), [flake/node-env.nix:1-25]()

## Documentation

The documentation system uses MkDocs. For details, see [Documentation System](#6).

- **Local Preview**: `make docs` serves the documentation at `0.0.0.0:8000` [Makefile:19-20]().
- **Production Build**: `make publish` uses a Nix environment to build the final static documentation site [Makefile:25-26]().

Sources: [Makefile:19-26]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-app.yml](.github/workflows/linux-app.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [cmd/version.go](cmd/version.go)
- [desktop/build/linux/DEBIAN/control](desktop/build/linux/DEBIAN/control)
- [desktop/main.go](desktop/main.go)
- [desktop/wails.json](desktop/wails.json)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [flake/default.nix](flake/default.nix)
- [flake/node-env.nix](flake/node-env.nix)
- [flake/node-package.nix](flake/node-package.nix)
- [flake/override.nix](flake/override.nix)
- [shell.nix](shell.nix)
- [src/happydom.ts](src/happydom.ts)
- [src/routes/(app)/more/about/+page.svelte](src/routes/(app)/more/about/+page.svelte)

</details>



This document explains the build system of Paisa, providing guidance on how to build the application from source code for various platforms. It covers the development environment setup, build processes for different platforms, and continuous integration/deployment workflows.

## Overview

Paisa uses a mixed-language build system, with Go for the backend and Node.js (npm) for the frontend. The build process combines these components to create deployable applications in multiple formats:

- CLI (Command Line Interface) binaries
- Desktop applications (Windows, macOS, Linux) via Wails
- Docker images

### Build Pipeline Logic

```mermaid
graph TD
    subgraph "Source Entities"
        GoSrc["cmd/, internal/"]
        JSSrc["src/"]
        Assets["static/"]
    end

    subgraph "Build Phase 1: Frontend"
        NPM["npm run build"]
    end

    subgraph "Build Phase 2: Backend"
        GoBuild["go build"]
        WailsBuild["wails build"]
    end

    subgraph "Final Artifacts"
        CLI["paisa (CLI)"]
        App["Paisa.app / Paisa.exe / .deb"]
    end

    JSSrc --> NPM
    Assets --> NPM
    NPM --> |"Compiled Assets"| GoBuild
    NPM --> |"Compiled Assets"| WailsBuild
    GoSrc --> GoBuild
    GoSrc --> WailsBuild
    
    GoBuild --> CLI
    WailsBuild --> App
```

Sources: [Makefile:4-64](), [flake.nix:22-47](), [desktop/main.go:48-74]()

## Development Environment

### Prerequisites

To build Paisa, you need:

- **Go**: 1.24.2 or later [flake.nix:24](), [shell.nix:5]()
- **Node.js**: Version 22 [flake.nix:29](), [shell.nix:9]()
- **SQLite3**: Development libraries [shell.nix:8]()
- **Bun**: For running frontend tests [Makefile:41](), [shell.nix:11]()

### Nix Development Shell

Paisa provides a Nix development shell for reproducible builds with all dependencies. The shell is defined in `shell.nix` and integrated into the `flake.nix` outputs.

```mermaid
flowchart LR
    subgraph "Code Entities in shell.nix"
        GoPkg["pkgs.go_1_24"]
        NodePkg["pkgs.nodejs_22"]
        BunPkg["pkgs.bun"]
        WailsPkg["pkgs.wails"]
        HledgerPkg["hledger.hledger"]
    end

    Developer --> |"nix develop"| DevEnv["Reproducible Shell"]
    DevEnv --> GoPkg
    DevEnv --> NodePkg
    DevEnv --> BunPkg
    DevEnv --> WailsPkg
    DevEnv --> HledgerPkg
```

Sources: [shell.nix:1-28](), [flake.nix:17-20]()

To enter the development shell:
```bash
nix develop
```

## Build Process

### Frontend Build
The frontend is built using standard npm scripts. This compiles the Svelte components and TypeScript logic.
```bash
npm install
npm run build
```
Sources: [Makefile:46](), [.github/workflows/linux-app.yml:28-29]()

### Backend Build
The Go backend is built using `go build`. It requires `CGO_ENABLED=1` because it links against SQLite.
```bash
CGO_ENABLED=1 go build
```
Sources: [Makefile:63](), [flake.nix:34]()

### Combined Installation
The `install` target in the `Makefile` automates the sequential build of the frontend followed by the backend.
```bash
make install
```
Sources: [Makefile:61-64]()

## Platform-Specific Builds

### Desktop Applications
Desktop applications are built using **Wails** (v2). The build process involves embedding a ledger binary into the application package.

1. **Linux (.deb)**:
   - Requires `libgtk-3-dev` and `libwebkit2gtk-4.0-dev` [.github/workflows/linux-app.yml:27]().
   - The build uses `wails build -tags webkit2_40` [.github/workflows/linux-app.yml:35]().
   - Packaging is handled via `dpkg --build` using metadata in `desktop/build/linux/DEBIAN/control` [.github/workflows/linux-app.yml:38]().

2. **Windows**:
   - Can be cross-compiled from Linux using `x86_64-w64-mingw32-gcc` [Makefile:52]().

Sources: [desktop/main.go:48-74](), [desktop/wails.json:1-18](), [.github/workflows/linux-app.yml:26-40]()

## Version Management

The version number `0.7.4` is hardcoded across several system boundaries and must be synchronized during the release process.

| Code Entity / File | Usage |
|:---|:---|
| `versionCmd` in [cmd/version.go:12]() | CLI `paisa version` output |
| `packages.default` in [flake.nix:25]() | Nix package metadata |
| `desktop/wails.json:14()` | Wails application metadata |
| `DEBIAN/control:2()` | Linux package manager version |
| `mac.AboutInfo` in [desktop/main.go:64]() | macOS "About" dialog |
| `+page.svelte:46()` | UI "About" page display |

Sources: [cmd/version.go:12](), [flake.nix:25](), [desktop/wails.json:14](), [desktop/build/linux/DEBIAN/control:2](), [desktop/main.go:64](), [src/routes/(app)/more/about/+page.svelte:46]()

## Development Utilities

The `Makefile` contains several targets for local development and debugging:

- **`make develop`**: Runs both the Go backend (via `make serve`) and the JS frontend (via `npm run dev`) concurrently [Makefile:4-5]().
- **`make serve`**: Uses `nodemon` to watch for `.go` and `.json` file changes and restart the server [Makefile:7-8]().
- **`make debug`**: Similar to develop but sets a specific "now" date (`2022-02-07`) for deterministic financial views [Makefile:10-14]().
- **`make test`**: Runs the full test suite, including `jsbuild`, `jstest` (using Bun), and `go test` [Makefile:48-49]().
- **`make lint`**: Runs `prettier`, `npm run check`, and `gofmt` to ensure code quality [Makefile:31-34]().

Sources: [Makefile:4-49]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/linux-cli.yml](.github/workflows/linux-cli.yml)
- [.github/workflows/mac.yml](.github/workflows/mac.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.all](Dockerfile.all)
- [Dockerfile.beancount](Dockerfile.beancount)
- [Dockerfile.demo](Dockerfile.demo)
- [Dockerfile.hledger](Dockerfile.hledger)
- [ledger.rb](ledger.rb)

</details>



This document outlines the technical implementation of the Paisa release process, detailing how software artifacts are built, packaged, and distributed across multiple platforms using GitHub Actions and Docker.

## Version Management

Paisa maintains version synchronization across the CLI, desktop application, and web interface. The release process is typically triggered by pushing a git tag.

### Build Artifact Matrix

The following table maps target platforms to their respective CI workflows and output binaries:

| Platform | Workflow | Primary Commands | Output Artifact |
|----------|----------|------------------|-----------------|
| **Linux CLI** | `linux-cli.yml` | `npm run build`, `go build` | `paisa-cli-linux-amd64` |
| **macOS** | `mac.yml` | `wails build`, `create-dmg` | `paisa-app-macos-amd64.dmg` |
| **Windows** | `windows.yml` | `wails build -nsis` | `paisa-app-windows-amd64.exe` |
| **Docker** | `docker.yml` | `docker buildx build` | `ananthakumaran/paisa:tag` |

Sources: [.github/workflows/linux-cli.yml:1-11](), [.github/workflows/mac.yml:1-11](), [.github/workflows/windows.yml:1-11](), [.github/workflows/docker.yml:1-11]()

## Release Workflow Implementation

The release process transitions from source code to multi-platform distribution through a series of automated steps.

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Source Control"
        TAG["Git Tag push '*'"]
    end

    subgraph "CI Build Pipeline"
        direction TB
        L_CLI["linux-cli-binary job"]
        MAC["mac-binary job"]
        WIN["windows-binary job"]
        DOC["docker job"]
    end

    subgraph "Distribution"
        GH_REL["softprops/action-gh-release"]
        DOCK_HUB["Docker Hub"]
    end

    TAG --> L_CLI & MAC & WIN & DOC
    L_CLI --> GH_REL
    MAC --> GH_REL
    WIN --> GH_REL
    DOC --> DOCK_HUB
```

Sources: [.github/workflows/linux-cli.yml:7-11](), [.github/workflows/mac.yml:7-11](), [.github/workflows/windows.yml:7-11](), [.github/workflows/docker.yml:6-9]()

## Platform Specific Build Details

### CLI and Backend Compilation
The backend build process requires embedding the web frontend and external binary dependencies.

1.  **Frontend Build**: Web assets are generated using `npm run build` [.github/workflows/linux-cli.yml:29]().
2.  **Ledger Integration**: For the Linux CLI, the `ledger` binary is built via Nix and placed into `internal/binary/ledger` before the final Go build [.github/workflows/linux-cli.yml:30-31]().
3.  **Go Compilation**: The final binary is produced using `go build` [.github/workflows/linux-cli.yml:32]().

Sources: [.github/workflows/linux-cli.yml:26-33]()

### Desktop Application Packaging
The desktop versions utilize the [Wails](https://wails.io/) framework to bundle the Svelte frontend and Go backend.

*   **macOS**: Uses `brew` to install `sqlite3` and `create-dmg` [.github/workflows/mac.yml:23](). It compiles `ledger` from source via `ledger.rb` [.github/workflows/mac.yml:24](). The final DMG is created using `create-dmg` [.github/workflows/mac.yml:33]().
*   **Windows**: Uses `choco` to install `nsis` and `sqlite` [.github/workflows/windows.yml:23-25](). It downloads a pre-built `ledger.exe` [.github/workflows/windows.yml:28](). The installer is generated using `wails build -nsis` [.github/workflows/windows.yml:35]().

Sources: [.github/workflows/mac.yml:23-33](), [.github/workflows/windows.yml:23-37]()

## Docker Release Architecture

Paisa releases a suite of Docker images to accommodate different plain-text accounting engines.

### Docker Image Hierarchy

```mermaid
graph TD
    subgraph "Multi-Stage Build (Dockerfile)"
        WEB["node:22-alpine3.21 (web)"] -- "npm run build" --> STATIC["web/static"]
        GO["golang:1.24-alpine3.21 (go)"] -- "CGO_ENABLED=1 go build" --> BIN["paisa binary"]
        STATIC --> GO
        BIN --> BASE["ananthakumaran/paisa:vX.Y.Z"]
    end

    subgraph "Variants (Dockerfile.xxx)"
        BASE --> HL["paisa:vX.Y.Z-hledger"]
        BASE --> BN["paisa:vX.Y.Z-beancount"]
        BASE --> ALL["paisa:vX.Y.Z-all"]
    end
```

Sources: [Dockerfile:1-22](), [Dockerfile.hledger:1-3](), [Dockerfile.beancount:1-3](), [Dockerfile.all:1-3]()

### Build and Push Strategy
The `docker.yml` workflow uses `docker/build-push-action` to build for `linux/amd64` and `linux/arm64` platforms [.github/workflows/docker.yml:27]().

*   **Base Image**: Built using `Dockerfile` [.github/workflows/docker.yml:28]().
*   **Hledger Variant**: Built using `Dockerfile.hledger` with suffix `-hledger` [.github/workflows/docker.yml:39-44]().
*   **Beancount Variant**: Built using `Dockerfile.beancount` with suffix `-beancount` [.github/workflows/docker.yml:55-60]().
*   **All-in-one Variant**: Built using `Dockerfile.all` with suffix `-all` [.github/workflows/docker.yml:71-76]().

Sources: [.github/workflows/docker.yml:20-80]()

## Documentation Deployment

Documentation is managed as a separate lifecycle, triggered by tags or `docs/*` branches [.github/workflows/docs.yml:4-9](). It uses `make publish` to generate the static site and `JamesIves/github-pages-deploy-action` to push the results to the `gh-pages` branch [.github/workflows/docs.yml:20-24]().

Sources: [.github/workflows/docs.yml:1-26]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [fixture/formatted.ledger](fixture/formatted.ledger)
- [fixture/unformatted.ledger](fixture/unformatted.ledger)
- [internal/server/credit_card.go](internal/server/credit_card.go)
- [src/lib/journal.ts](src/lib/journal.ts)
- [tests/fixture/eur-hledger/config.json](tests/fixture/eur-hledger/config.json)
- [tests/fixture/eur/config.json](tests/fixture/eur/config.json)
- [tests/fixture/inr-beancount/allocation.json](tests/fixture/inr-beancount/allocation.json)
- [tests/fixture/inr-beancount/assets_balance.json](tests/fixture/inr-beancount/assets_balance.json)
- [tests/fixture/inr-beancount/config.json](tests/fixture/inr-beancount/config.json)
- [tests/fixture/inr-beancount/dashboard.json](tests/fixture/inr-beancount/dashboard.json)
- [tests/fixture/inr-beancount/expense.json](tests/fixture/inr-beancount/expense.json)
- [tests/fixture/inr-beancount/files.json](tests/fixture/inr-beancount/files.json)
- [tests/fixture/inr-beancount/gain.json](tests/fixture/inr-beancount/gain.json)
- [tests/fixture/inr-beancount/income.json](tests/fixture/inr-beancount/income.json)
- [tests/fixture/inr-beancount/investment.json](tests/fixture/inr-beancount/investment.json)
- [tests/fixture/inr-beancount/ledger.json](tests/fixture/inr-beancount/ledger.json)
- [tests/fixture/inr-beancount/networth.json](tests/fixture/inr-beancount/networth.json)
- [tests/fixture/inr-beancount/transaction.json](tests/fixture/inr-beancount/transaction.json)
- [tests/fixture/inr-hledger/config.json](tests/fixture/inr-hledger/config.json)
- [tests/fixture/inr/allocation.json](tests/fixture/inr/allocation.json)
- [tests/fixture/inr/assets_balance.json](tests/fixture/inr/assets_balance.json)
- [tests/fixture/inr/budget.json](tests/fixture/inr/budget.json)
- [tests/fixture/inr/cash_flow.json](tests/fixture/inr/cash_flow.json)
- [tests/fixture/inr/config.json](tests/fixture/inr/config.json)
- [tests/fixture/inr/dashboard.json](tests/fixture/inr/dashboard.json)
- [tests/fixture/inr/expense.json](tests/fixture/inr/expense.json)
- [tests/fixture/inr/gain.json](tests/fixture/inr/gain.json)
- [tests/fixture/inr/investment.json](tests/fixture/inr/investment.json)
- [tests/fixture/inr/ledger.json](tests/fixture/inr/ledger.json)
- [tests/fixture/inr/networth.json](tests/fixture/inr/networth.json)
- [tests/fixture/inr/transaction.json](tests/fixture/inr/transaction.json)
- [tests/regression.test.ts](tests/regression.test.ts)

</details>



This document outlines the testing framework and approach used in Paisa. It explains the implementation of regression tests, the structure of test fixtures, and the automation pipeline.

## Overview of Testing Approach

Paisa utilizes a fixture-based regression testing approach that validates the application's ability to correctly process and analyze financial data across various backend engines (`ledger`, `hledger`, and `beancount`). The testing framework ensures that financial calculations, data transformations, and API outputs remain consistent as the codebase evolves.

```mermaid
flowchart TD
    subgraph "Testing Framework [tests/]"
        RegTest["regression.test.ts"]
        Fixtures["JSON Fixtures"]
    end
    
    subgraph "System Under Test"
        Backend["Go Backend Server"]
        Parser["Ledger/Beancount Parser"]
        Calc["Financial Calculators"]
    end
    
    subgraph "CI Pipeline [.github/workflows/]"
        Work["test.yml"]
    end
    
    Fixtures --> RegTest
    RegTest --> Backend
    Backend --> Parser
    Parser --> Calc
    Calc --> Backend
    Backend -- "API Response" --> RegTest
    RegTest -- "Assert Equality" --> Fixtures
    Work --> RegTest
```

Sources: `tests/regression.test.ts` (), `.github/workflows/test.yml` ()

## Test Fixtures

Paisa uses a comprehensive set of JSON fixtures that represent the expected outputs from processing ledger files. These fixtures contain pre-calculated results for various financial views and reports that the application generates.

### Fixture Organization

The test fixtures are organized by ledger format and currency in the `tests/fixture/` directory:
*   `inr/`: Standard Ledger format with Indian Rupee [tests/fixture/inr/config.json:1-42]().
*   `inr-beancount/`: Beancount format with Indian Rupee [tests/fixture/inr-beancount/config.json:1-44]().
*   `inr-hledger/`: HLedger format with Indian Rupee [tests/fixture/inr-hledger/config.json:1-42]().
*   `eur/`: Standard Ledger format with Euro [tests/fixture/eur/config.json:1-35]().

### Core Fixture Components

Each fixture directory contains a `config.json` that defines the test environment, including the `ledger_cli` to use and the `journal_path` [tests/fixture/inr-beancount/config.json:16-21]().

| Fixture File | Purpose | Code Entity Association |
|--------------|---------|-------------------------|
| `files.json` | Raw ledger file content | `main.beancount` or `main.ledger` |
| `dashboard.json` | Dashboard summary data | `DashboardResponse` |
| `gain.json` | Investment gain & XIRR | `GainBreakdown` |
| `allocation.json` | Asset allocation timeline | `AllocationResponse` |
| `expense.json` | Expense tracking & Sankey graph | `ExpenseResponse` |

Sources: `tests/fixture/inr-beancount/files.json` (), `tests/fixture/inr-beancount/dashboard.json` (), `tests/fixture/inr-beancount/gain.json` (), `tests/fixture/inr-beancount/allocation.json` ()

## Data Flow and Implementation

The testing process bridges the gap between raw ledger text and structured financial analysis.

```mermaid
sequenceDiagram
    participant JS as "tests/regression.test.ts"
    participant Srv as "internal/server"
    participant Lib as "src/lib/journal.ts"
    
    JS->>Srv: Start Server with fixture config
    Note over JS,Srv: Load tests/fixture/inr-beancount/config.json
    Srv->>Srv: Parse main.beancount
    Srv->>Srv: Calculate XIRR & Networth
    Srv-->>JS: Return JSON Response
    JS->>JS: Compare against gain.json, networth.json, etc.
    
    Note over JS,Lib: Frontend Formatting Test
    JS->>Lib: format(raw_ledger_text)
    Lib-->>JS: formatted_text
    JS->>JS: Compare against fixture/formatted.ledger
```

Sources: `tests/regression.test.ts` (), `src/lib/journal.ts:8-17` (), `tests/fixture/inr-beancount/gain.json:86` ()

### Investment and Gain Calculations
The `gain.json` fixture is critical for verifying the `XIRR` (Extended Internal Rate of Return) and net investment calculations. For example, it tracks `investmentAmount`, `withdrawalAmount`, and `gainAmount` per account [tests/fixture/inr-beancount/gain.json:77-85]().

### Frontend Formatting Logic
The system also tests the ledger formatting logic in `src/lib/journal.ts`. The `formatLine` function aligns amounts based on the `amount_alignment_column` configuration (defaulting to 52) [src/lib/journal.ts:26-30](). It uses regex to identify accounts and amounts for precise padding [src/lib/journal.ts:44-59]().

Sources: `src/lib/journal.ts:26-70` (), `tests/fixture/inr-beancount/gain.json:1-226` ()

## Automation Pipeline

Paisa uses GitHub Actions for continuous integration. The test suite is executed on every push and pull request.

**Pipeline Steps:**
1.  **Environment Setup**: Uses `nixbuild/nix-quick-install-action` to provide a reproducible environment with all ledger dependencies (`ledger`, `hledger`, `beancount`) [.github/workflows/test.yml:12-13]().
2.  **Dependency Installation**: Runs `npm install` [.github/workflows/test.yml:18]().
3.  **Linting**: Executes `make lint` to ensure code quality [.github/workflows/test.yml:19]().
4.  **Test Execution**: Runs `make test`, which triggers the Vitest-based regression suite [.github/workflows/test.yml:20]().

Sources: `.github/workflows/test.yml:1-21` ()

## Writing New Tests

To add a new test case:
1.  **Create Fixture**: Add a new directory in `tests/fixture/`.
2.  **Define Configuration**: Create a `config.json` specifying the currency and ledger engine [tests/fixture/inr-beancount/config.json:1-44]().
3.  **Add Data**: Create a `main.ledger` or `main.beancount` file.
4.  **Generate Expected Results**: Run the application and save the API responses as JSON files (e.g., `dashboard.json`, `gain.json`).
5.  **Update Regression Suite**: Ensure `tests/regression.test.ts` includes the new fixture directory in its iteration loop.

Sources: `tests/regression.test.ts` (), `tests/fixture/inr-beancount/files.json:24-31` ()

---

# Page: Deployment Guide

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux-cli.yml](.github/workflows/linux-cli.yml)
- [.github/workflows/mac.yml](.github/workflows/mac.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.all](Dockerfile.all)
- [Dockerfile.beancount](Dockerfile.beancount)
- [Dockerfile.demo](Dockerfile.demo)
- [Dockerfile.hledger](Dockerfile.hledger)
- [fly.toml](fly.toml)

</details>



This guide provides high-level instructions for deploying and running Paisa, a personal finance management application built on ledger-style plain text accounting. Paisa can be deployed as a containerized service, a native desktop application, or a standalone CLI tool.

## Deployment Options Overview

Paisa supports multiple deployment targets to accommodate different user workflows, ranging from local desktop usage to remote server hosting.

### System Mapping: Deployment to Code Entities

The following diagram maps deployment concepts to the specific code entities and build configurations used in the Paisa repository.

```mermaid
graph TD
    subgraph "Build & Deployment Space"
        Dockerfile["Dockerfile"]
        Wails["desktop/main.go (Wails)"]
        CLI["paisa (Binary)"]
    end

    subgraph "Code Entity Space"
        Serve["cmd.serve"]
        Init["cmd.init"]
        Update["cmd.update"]
        DesktopApp["desktop.App"]
    end

    subgraph "Natural Language Space"
        Docker["Docker Deployment"]
        Desktop["Desktop Application"]
        Terminal["CLI Usage"]
    end

    Docker --> Dockerfile
    Dockerfile -- "executes" --> Serve
    
    Desktop --> Wails
    Wails -- "wraps" --> DesktopApp
    
    Terminal --> CLI
    CLI -- "provides" --> Init
    CLI -- "provides" --> Update
    CLI -- "provides" --> Serve

```

Sources: [Dockerfile:22-22](), [desktop/main.go:1-79](), [.github/workflows/linux-cli.yml:32-33]()

## Docker Deployment

Docker is the recommended method for deploying Paisa as a persistent web service. The project provides several Dockerfile variants to support different plain text accounting backends.

*   **Standard Image**: Includes the core Paisa application and `ledger`. [Dockerfile:1-23]()
*   **Tool-Specific Images**: Specialized images are available for `hledger` and `beancount` users. [Dockerfile.hledger:1-8](), [Dockerfile.beancount:1-8]()
*   **All-in-One**: A comprehensive image containing all supported accounting tools. [Dockerfile.all:1-8]()

For detailed setup instructions, including volume mounting and environment variables, see **[Docker Deployment](#5.1)**.

## Desktop Application

For users who prefer a traditional application experience, Paisa is packaged as a native desktop app for Windows, macOS, and Linux. This version leverages the **Wails** framework to embed the Go backend and Svelte frontend into a single executable.

### Platform Support and Build Artifacts

| Platform | Build Tool / Format | CI Workflow |
| :--- | :--- | :--- |
| **Windows** | NSIS Installer (`.exe`) | [.github/workflows/windows.yml:1-46]() |
| **macOS** | DMG Disk Image (`.dmg`) | [.github/workflows/mac.yml:1-44]() |
| **Linux** | AppImage / Binary | [.github/workflows/linux-cli.yml:1-42]() |

The desktop application automates the lifecycle of the Paisa server, making it ideal for local-only financial tracking. For details, see **[Desktop Application](#5.2)**.

## CLI and Manual Deployment

Paisa can be run directly from the command line. This is useful for automation or custom server setups where Docker is not available.

### Core CLI Workflow
The `paisa` binary provides several subcommands to manage the application lifecycle:

1.  `paisa init`: Generates a default `paisa.yaml` configuration. [Dockerfile.demo:21-21]()
2.  `paisa update`: Synchronizes the internal database with the ledger files. [Dockerfile.demo:21-21]()
3.  `paisa serve`: Starts the web server on the configured port (default 7500). [Dockerfile:21-22]()

### Configuration
The application behavior is controlled via `paisa.yaml`. For example, the demo environment enables `readonly` mode to prevent modifications. [Dockerfile.demo:21-21]()

## Deployment Pipeline Architecture

The following diagram illustrates how the source code is transformed into various deployment artifacts via GitHub Actions.

```mermaid
flowchart LR
    subgraph "Source"
        GO["Go Backend"]
        WEB["Svelte Frontend"]
    end

    subgraph "CI/CD Pipelines"
        D_WF[".github/workflows/docker.yml"]
        W_WF[".github/workflows/windows.yml"]
        M_WF[".github/workflows/mac.yml"]
        L_WF[".github/workflows/linux-cli.yml"]
    end

    subgraph "Artifacts"
        D_IMG["Docker Images"]
        W_EXE["Windows Installer"]
        M_DMG["macOS DMG"]
        L_BIN["Linux Binary"]
    end

    GO & WEB --> D_WF & W_WF & M_WF & L_WF
    D_WF --> D_IMG
    W_WF --> W_EXE
    M_WF --> M_DMG
    L_WF --> L_BIN
```

Sources: [.github/workflows/docker.yml:1-80](), [.github/workflows/windows.yml:1-46](), [.github/workflows/mac.yml:1-44](), [.github/workflows/linux-cli.yml:1-42]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux-cli.yml](.github/workflows/linux-cli.yml)
- [.github/workflows/mac.yml](.github/workflows/mac.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.all](Dockerfile.all)
- [Dockerfile.beancount](Dockerfile.beancount)
- [Dockerfile.demo](Dockerfile.demo)
- [Dockerfile.hledger](Dockerfile.hledger)
- [fly.toml](fly.toml)

</details>



This page documents how to deploy the Paisa personal finance manager using Docker containers. Docker provides a consistent and isolated environment for running Paisa, simplifying dependency management and deployment across different platforms.

## Available Docker Images

Paisa provides several official Docker images to support different ledger formats. The automated build pipeline generates these variants to ensure compatibility with various plain-text accounting tools.

| Image Tag | Description | Base Image / Dependencies |
|-----------|-------------|---------------------------|
| `ananthakumaran/paisa:latest` | Standard image with Ledger support | Alpine 3.21, `ledger` [Dockerfile:17-18]() |
| `ananthakumaran/paisa:latest-hledger` | Image with HLedger support | Adds `hledger` [Dockerfile.hledger:3]() |
| `ananthakumaran/paisa:latest-beancount` | Image with Beancount support | Adds `beancount` [Dockerfile.beancount:3]() |
| `ananthakumaran/paisa:latest-all` | Image with all supported formats | Adds `hledger`, `beancount` [Dockerfile.all:3]() |

The release process uses GitHub Actions to push these images to Docker Hub for both `linux/amd64` and `linux/arm64` architectures [.github/workflows/docker.yml:27-75]().

## Docker Image Architecture

The Paisa Docker image is constructed using a three-stage build process to ensure the final artifact is lean and contains only necessary runtime dependencies.

```mermaid
flowchart TD
    subgraph "Build Stage: node:22-alpine3.21" [web]
        direction TB
        W1["npm install"]
        W2["npm run build"]
        W1 --> W2
    end

    subgraph "Build Stage: golang:1.24-alpine3.21" [go]
        direction TB
        G1["go mod download"]
        G2["Copy web/static"]
        G3["CGO_ENABLED=1 go build"]
        G1 --> G2
        G2 --> G3
    end

    subgraph "Final Stage: alpine:3.21" [runtime]
        direction TB
        R1["apk add ca-certificates ledger tzdata"]
        R2["COPY --from=go /usr/bin/paisa"]
        R3["EXPOSE 7500"]
        R4["CMD ['paisa', 'serve']"]
    end

    W2 -- "static assets" --> G2
    G3 -- "compiled binary" --> R2
```
Sources: [Dockerfile:1-22]()

## Data Flow and Persistence

When running in a container, Paisa interacts with the host filesystem via volume mounts to persist financial data and configuration.

```mermaid
flowchart LR
    subgraph "Host System"
        HostDir["/path/to/local/data"]
        Journal["main.ledger"]
    end

    subgraph "Paisa Container"
        PaisaBin["paisa serve"]
        Config["/root/paisa.yaml"]
        DB["/root/paisa.db"]
    end

    HostDir -- "Mounts to /root" --> PaisaBin
    Journal -- "Referenced in" --> Config
    PaisaBin -- "Reads/Writes" --> DB
    PaisaBin -- "Reads" --> Config
```
Sources: [Dockerfile:19-22](), [.dockerignore:1-7]()

## Basic Usage

To pull and run the standard Paisa Docker image:

```bash
# Pull the latest image
docker pull ananthakumaran/paisa:latest

# Run Paisa, mounting a local directory for configuration and data
docker run -p 7500:7500 -v /path/to/local/data:/root ananthakumaran/paisa:latest
```

This will start the Paisa server on port 7500, accessible at `http://localhost:7500` [Dockerfile:21-22]().

## Volume Mounting Options

When deploying Paisa with Docker, the following paths within the `/root/` directory are significant:

| Container Path | Purpose | Persistence Needed |
|----------------|---------|-------------------|
| `/root/paisa.yaml` | Main configuration file | Yes |
| `/root/paisa.db` | SQLite database for prices and metadata | Yes |
| `/root/*.ledger` | Your journal files | Yes |

Note: The `.dockerignore` file explicitly excludes local `paisa.db` and `paisa.yaml` from the build context to prevent local development data from being baked into images [.dockerignore:1-2]().

## First-Time Setup

If you're starting from scratch, you can initialize a environment using the Paisa CLI inside the container:

```bash
# Create directory for data
mkdir -p ~/paisa-data

# Run initialization
docker run --rm -v ~/paisa-data:/root ananthakumaran/paisa:latest paisa init
```

### Demo Environment
A specialized `Dockerfile.demo` exists for demonstration purposes. It initializes a environment, updates prices, and sets the application to `readonly` mode using `yq` [Dockerfile.demo:21]().

```bash
docker run -p 7500:7500 ananthakumaran/paisa:demo
```
Sources: [Dockerfile.demo:1-24]()

## Docker Compose Deployment

For production deployments, a Docker Compose setup is recommended. This example uses the `latest-all` image to support Ledger, HLedger, and Beancount simultaneously.

```yaml
version: '3.8'
services:
  paisa:
    image: ananthakumaran/paisa:latest-all
    restart: unless-stopped
    ports:
      - "7500:7500"
    volumes:
      - ./my-finance-data:/root
    environment:
      - PAISA_DISABLE_LOG_FILE=true
```
Sources: [Dockerfile.all:1-8](), [Dockerfile.demo:22]()

## Advanced Configuration

### Environment Variables
Paisa supports configuration via environment variables. For example, `PAISA_DISABLE_LOG_FILE=true` prevents the application from writing logs to a file, which is often preferred in Docker environments where logs are handled by the container engine [Dockerfile.demo:22]().

### Cloud Deployment (Fly.io)
The repository includes a `fly.toml` for deployment to Fly.io. It defines an internal port of 7500 and configures standard HTTP/HTTPS handlers [fly.toml:12-30]().

## Build Process Details

The Docker build pipeline is integrated with GitHub Actions. It utilizes `docker/setup-buildx-action` to support multi-platform builds [.github/workflows/docker.yml:15-27]().

1. **Base**: Starts from `alpine:3.21` [Dockerfile:17]().
2. **Dependencies**: Installs `ca-certificates`, `ledger`, and `tzdata` [Dockerfile:18]().
3. **Execution**: The entrypoint is the `paisa` binary with the `serve` argument [Dockerfile:22]().

Sources: [Dockerfile:1-23](), [.github/workflows/docker.yml:1-80]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/workflows/linux-app.yml](.github/workflows/linux-app.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [cmd/version.go](cmd/version.go)
- [desktop/Makefile](desktop/Makefile)
- [desktop/build/linux/DEBIAN/control](desktop/build/linux/DEBIAN/control)
- [desktop/build/linux/usr/local/bin/.gitkeep](desktop/build/linux/usr/local/bin/.gitkeep)
- [desktop/build/linux/usr/share/applications/paisa.desktop](desktop/build/linux/usr/share/applications/paisa.desktop)
- [desktop/build/linux/usr/share/icons/hicolor/512x512/apps/paisa.png](desktop/build/linux/usr/share/icons/hicolor/512x512/apps/paisa.png)
- [desktop/main.go](desktop/main.go)
- [desktop/wails.json](desktop/wails.json)
- [flake.nix](flake.nix)
- [src/routes/(app)/more/about/+page.svelte](src/routes/(app)/more/about/+page.svelte)

</details>



Paisa's Desktop Application provides a standalone, native experience for users who prefer not to run a separate server. It packages all the functionality of the web-based Paisa financial management system into a self-contained desktop application, making it easier to install and use for personal finance management on desktop computers.

## Architecture

The desktop application is built using the [Wails](https://wails.io/) framework, which allows creating desktop applications with Go and web technologies. This architecture embeds both the frontend UI and backend server components into a single executable.

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph "PaisaDesktopApp [desktop/main.go]"
        direction LR
        WailsRuntime["wails.Run()"]
        WebView["WebView Component"]
        GoBackend["Go Backend [desktop/app.go]"]
    end
    
    subgraph "Frontend [src/]"
        SvelteFrontend["Svelte Frontend"]
        D3Visualizations["D3.js Visualizations"]
        UIComponents["Web UI Components"]
    end
    
    subgraph "Backend [internal/server/]"
        ServerAPI["server.Build()"]
        DatabaseAccess["app.db"]
        LedgerParser["Ledger Parser"]
    end
    
    subgraph "Resources"
        LedgerCLI["internal/binary/ledger"]
        Database["paisa.db"]
    end
    
    User(("User")) --> WailsRuntime
    WailsRuntime --> WebView
    WailsRuntime --> GoBackend
    WebView --> SvelteFrontend
    SvelteFrontend --> D3Visualizations
    SvelteFrontend --> UIComponents
    GoBackend --> ServerAPI
    ServerAPI --> DatabaseAccess
    ServerAPI --> LedgerParser
    LedgerParser --> LedgerCLI
```

Sources: [desktop/main.go:48-74](), [desktop/main.go:7-17](), [.github/workflows/linux-app.yml:30-31]()

### Main Application Components

The desktop application structure consists of:

1.  **Wails Runtime**: Manages the native window and communication between Go and JavaScript [desktop/main.go:48-74]().
2.  **WebView Component**: Renders the Svelte frontend interface.
3.  **Go Backend**: Houses the same server functionality as the web version, integrated via `server.Build()` [desktop/main.go:50-52]().
4.  **Embedded Resources**: Contains the application icon and the Ledger binary [desktop/main.go:19-20](), [.github/workflows/linux-app.yml:31]().

## Implementation Details

The main entry point for the desktop application is in `desktop/main.go`, where the Wails application is configured and launched.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant MainGo as "desktop/main.go"
    participant App as "NewApp()"
    participant Wails as "wails.Run()"
    participant Server as "server.Build()"
    participant UI as "Svelte Frontend"

    MainGo->>App: Initialize App Struct
    MainGo->>MainGo: InitLogger(true, &logger.Hook{})
    MainGo->>Wails: Start with options.App
    Wails->>Server: assetserver.Handler = server.Build(&app.db, false).Handler()
    Wails->>UI: Load Assets
    UI->>Server: HTTP API Requests
```

Sources: [desktop/main.go:22-79](), [desktop/main.go:41-47](), [desktop/main.go:50-52]()

### Platform Configuration

The desktop application includes specific configurations for different platforms:

*   **Linux**: Configurable GPU policy for WebView rendering to address compatibility issues [desktop/main.go:24-37]().
*   **macOS**: Custom "About" information including version, copyright, and icon [desktop/main.go:61-67]().
*   **Common**: The application starts in a maximized state with a default context menu enabled [desktop/main.go:58-59]().

## Linux GPU Policy Configuration

On Linux, users can configure GPU acceleration through the `PAISA_GPU_POLICY` environment variable to handle specific hardware rendering issues:

| Value | Description |
|-------|-------------|
| `never` | Never use GPU acceleration (default) [desktop/main.go:25-31]() |
| `always` | Always use GPU acceleration [desktop/main.go:28-29]() |
| `ondemand` | Use GPU acceleration on demand [desktop/main.go:32-33]() |

Sources: [desktop/main.go:24-37]()

## External Link Handling

The desktop application includes special handling for external links. In a browser environment, it uses `window.open`, but within the Wails runtime, it invokes the native browser via `window.runtime.BrowserOpenURL`.

```typescript
function externalLink(url: string) {
  if (window.runtime) {
    window.runtime.BrowserOpenURL(url);
  } else {
    window.open(url, "_blank");
  }
}
```

Sources: [src/routes/(app)/more/about/+page.svelte:29-35]()

## Packaging and Distribution

The desktop application is distributed in platform-specific formats. The build process is automated via GitHub Actions.

| Platform | Package Format | Build Tool |
|----------|---------------|------------|
| Linux    | `.deb` package | `dpkg --build` [ .github/workflows/linux-app.yml:38]() |
| macOS    | `.dmg` image   | `create-dmg` [desktop/Makefile:12]() |

### Linux Package Metadata

The Linux version is distributed as a Debian package with the following control configuration:

```text
Package: paisa
Version: 0.7.4
Section: misc
Priority: optional
Architecture: amd64
Maintainer: Anantha Kumaran <ananthakumaran@gmail.com>
Homepage: https://paisa.fyi
Description: Personal finance manager
```

Sources: [desktop/build/linux/DEBIAN/control:1-9]()

## Build Process

The build process for the Linux desktop application involves several critical steps to ensure all dependencies are correctly bundled:

1.  **System Dependencies**: Installation of `sqlite3`, `libgtk-3-dev`, and `libwebkit2gtk-4.0-dev` [.github/workflows/linux-app.yml:27]().
2.  **Frontend Build**: Execution of `npm run build` to compile Svelte components [.github/workflows/linux-app.yml:29]().
3.  **Ledger Integration**: Building the ledger binary using Nix and copying it to `internal/binary/ledger` [.github/workflows/linux-app.yml:30-31]().
4.  **Wails Compilation**: Running `wails build -tags webkit2_40` to produce the final binary [.github/workflows/linux-app.yml:35]().

Sources: [.github/workflows/linux-app.yml:26-40](), [desktop/Makefile:6-7]()

## Application Metadata

The Wails configuration defines the application's identity and versioning:

| Field | Value |
|-------|-------|
| Name | Paisa [desktop/wails.json:3]() |
| Version | 0.7.4 [desktop/wails.json:14]() |
| Author | Anantha Kumaran [desktop/wails.json:8]() |
| Copyright | Copyright © 2022 - 2025 Anantha Kumaran [desktop/wails.json:15]() |

Sources: [desktop/wails.json:1-18](), [cmd/version.go:12]()

## Version History

The desktop application was first introduced in version 0.5.2 (September 22, 2023) [CHANGELOG.md:142-144](). A Linux application (.deb package) followed in version 0.5.3 [CHANGELOG.md:122-125](). The current stable version is 0.7.4 [cmd/version.go:12]().

Sources: [CHANGELOG.md:3](), [CHANGELOG.md:122-144](), [cmd/version.go:12]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs/blog/posts/localization.md](docs/blog/posts/localization.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/tutorial.md](docs/getting-started/tutorial.md)
- [docs/images/logo.svg](docs/images/logo.svg)
- [docs/index.md](docs/index.md)
- [docs/lexer/hook.py](docs/lexer/hook.py)
- [docs/lexer/ledger.py](docs/lexer/ledger.py)
- [docs/lexer/query.py](docs/lexer/query.py)
- [docs/lexer/sheet.py](docs/lexer/sheet.py)
- [docs/manifesto.md](docs/manifesto.md)
- [docs/reference/accounts.md](docs/reference/accounts.md)
- [docs/reference/allocation-targets.md](docs/reference/allocation-targets.md)
- [docs/reference/analysis.md](docs/reference/analysis.md)
- [docs/reference/budget.md](docs/reference/budget.md)
- [docs/reference/bulk-edit.md](docs/reference/bulk-edit.md)
- [docs/reference/commodities.md](docs/reference/commodities.md)
- [docs/reference/journal.md](docs/reference/journal.md)
- [docs/reference/ledger-cli.md](docs/reference/ledger-cli.md)
- [docs/reference/recurring.md](docs/reference/recurring.md)
- [docs/reference/sheets.md](docs/reference/sheets.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [internal/scraper/stock/alphavantage.go](internal/scraper/stock/alphavantage.go)
- [mkdocs.yml](mkdocs.yml)
- [overrides/main.html](overrides/main.html)

</details>



The Paisa project uses a documentation framework built on **MkDocs** to create a comprehensive user-facing documentation website. This document describes the architecture, configuration, and processes involved in building and maintaining the Paisa documentation system.

## Documentation Architecture

The documentation system follows a static site generation model where Markdown files are processed through MkDocs to produce HTML documentation.

### Components Flow

```mermaid
flowchart TD
    markdown["Markdown Files\n(docs/*.md)"] --> mkdocs["MkDocs Build Engine"]
    config["Configuration\n(mkdocs.yml)"] --> mkdocs
    assets["Assets\n(CSS/JS/Images)"] --> mkdocs
    extensions["Markdown Extensions\n(pymdownx.*)"] --> mkdocs
    mkdocs --> site["Static HTML Site"]
    site --> deployment["GitHub Pages Deployment"]
    
    subgraph "Content Authors"
        markdown
    end
    
    subgraph "Build Process"
        mkdocs["mkdocs-material"]
        config["mkdocs.yml"]
        extensions["pymdownx extensions"]
        assets["extra.css / extra.js"]
    end
    
    subgraph "Distribution"
        site
        deployment["gh-pages branch"]
    end
```

Sources: [mkdocs.yml:1-168](), [.github/workflows/docs.yml:1-26]()

### File Structure

```mermaid
flowchart TD
    root["Project Root"] --> docs["docs/"]
    root --> config["mkdocs.yml"]
    root --> ci[".github/workflows/docs.yml"]
    
    docs --> index["index.md"]
    docs --> getting["getting-started/"]
    docs --> reference["reference/"]
    docs --> blog["blog/"]
    docs --> styles["stylesheets/extra.css"]
    docs --> images["images/"]
    docs --> lexer["lexer/"]
    
    getting --> installation["installation.md"]
    getting --> tutorial["tutorial.md"]
    
    reference --> accounts["accounts.md"]
    reference --> commodities["commodities.md"]
    reference --> journal["journal.md"]
    reference --> sheets["sheets.md"]
    
    lexer --> hook["hook.py"]
```

Sources: [mkdocs.yml:7-42](), [docs/index.md:1-100](), [docs/stylesheets/extra.css:1-32]()

## MkDocs Configuration

The documentation system is configured through the `mkdocs.yml` file, which defines all aspects of how the site is generated.

### Site Information
The project metadata, including the site name, URL, and repository links, are defined at the root of the configuration.
[mkdocs.yml:1-6]()

### Navigation Structure
The navigation menu is defined hierarchically in the `nav` section. It organizes content into logical sections such as "Getting Started", "Reference", and "Blog".
[mkdocs.yml:7-42]()

For details on the content of these sections, see [User Documentation](#6.1).

### Theme Configuration
Paisa uses the `material` theme with extensive customizations. It supports both light (`default`) and dark (`slate`) palettes, toggled via the UI.
[mkdocs.yml:43-64]()

### Markdown Extensions
To support technical documentation needs, several extensions are enabled:
- **Footnotes**: For citations and references. [mkdocs.yml:83]()
- **Admonition**: For tips, warnings, and examples. [mkdocs.yml:96]()
- **Superfences**: For Mermaid diagram support. [mkdocs.yml:107-110]()
- **Custom Lexer**: A Python hook at `docs/lexer/hook.py` is used to provide syntax highlighting for Ledger-specific files. [mkdocs.yml:168]()

## Document Structure and Authoring

### Front Matter
Documentation pages use YAML front matter to control page-level settings, such as hiding the table of contents or setting SEO descriptions.
[docs/index.md:1-6](), [docs/reference/accounts.md:1-3]()

### Content Formatting Features
- **Tabbed Content**: Used extensively for platform-specific installation steps (Linux, Mac, Windows). [docs/getting-started/installation.md:14-47]()
- **Mermaid Diagrams**: Used to visualize financial data flows, such as account hierarchy. [docs/reference/accounts.md:39-46]()
- **Mathematical Expressions**: Supported via sheets documentation for financial calculations. [docs/reference/sheets.md:27-39]()

## Styling and Custom Components

### CSS Variables
The documentation employs CSS variables in `docs/stylesheets/extra.css` to ensure consistent coloring for different account types (Assets, Expenses, etc.) across the site.
[docs/stylesheets/extra.css:17-32]()

### Feature Highlights
The home page (`index.md`) uses custom HTML classes like `hero` and `feature-card` to create a modern landing page experience.
[docs/index.md:8-12](), [docs/stylesheets/extra.css:56-92]()

## Build and Deployment Process

### Continuous Integration
Documentation is automatically built and deployed using GitHub Actions. The workflow is triggered on pushes to `docs/*` branches or new tags.
[.github/workflows/docs.yml:1-10]()

### Build Pipeline
The pipeline uses **Nix** to ensure a reproducible build environment. The static site is generated via `make publish` and deployed to the `gh-pages` branch.
[.github/workflows/docs.yml:16-26]()

For details on the automation steps, see [Documentation Build Pipeline](#6.2).

## Sub-pages

### [User Documentation](#6.1)
Overview of the user-facing documentation structure, including the Tutorial, Reference guides for Accounts and Commodities, and the FAQ.

### [Documentation Build Pipeline](#6.2)
Detailed explanation of how the MkDocs-based site is built using Nix, customized with Python hooks, and deployed via GitHub Actions.

Sources: [mkdocs.yml:1-168](), [.github/workflows/docs.yml:1-26](), [docs/stylesheets/extra.css:1-32]()

---

# Page: User Documentation

# User Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/blog/posts/localization.md](docs/blog/posts/localization.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/tutorial.md](docs/getting-started/tutorial.md)
- [docs/images/logo.svg](docs/images/logo.svg)
- [docs/index.md](docs/index.md)
- [docs/lexer/hook.py](docs/lexer/hook.py)
- [docs/lexer/ledger.py](docs/lexer/ledger.py)
- [docs/lexer/query.py](docs/lexer/query.py)
- [docs/lexer/sheet.py](docs/lexer/sheet.py)
- [docs/manifesto.md](docs/manifesto.md)
- [docs/reference/accounts.md](docs/reference/accounts.md)
- [docs/reference/allocation-targets.md](docs/reference/allocation-targets.md)
- [docs/reference/analysis.md](docs/reference/analysis.md)
- [docs/reference/budget.md](docs/reference/budget.md)
- [docs/reference/bulk-edit.md](docs/reference/bulk-edit.md)
- [docs/reference/commodities.md](docs/reference/commodities.md)
- [docs/reference/journal.md](docs/reference/journal.md)
- [docs/reference/ledger-cli.md](docs/reference/ledger-cli.md)
- [docs/reference/recurring.md](docs/reference/recurring.md)
- [docs/reference/sheets.md](docs/reference/sheets.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [internal/scraper/stock/alphavantage.go](internal/scraper/stock/alphavantage.go)
- [mkdocs.yml](mkdocs.yml)
- [overrides/main.html](overrides/main.html)

</details>



The **User Documentation** section provides a comprehensive overview of how users interact with Paisa, the underlying data structures they manage, and the reference material for configuring the system. Paisa is a personal finance manager built on top of the `ledger` double-entry accounting tool, utilizing plain text files for both financial records and application configuration [docs/index.md:77-79]().

## Documentation Structure

The user-facing documentation is organized into three primary tracks: **Getting Started**, **Reference**, and **Planning/Analysis**.

| Category | Description | Key Files |
| :--- | :--- | :--- |
| **Getting Started** | Installation guides for Desktop and CLI, and a core tutorial on Ledger concepts. | `installation.md`, `tutorial.md` |
| **Reference** | Detailed guides on accounts, commodities, journal syntax, and specific features like budgets. | `accounts.md`, `commodities.md`, `journal.md`, `config.md` |
| **Analysis** | Documentation for advanced features like retirement planning, tax harvesting, and "Sheets". | `sheets.md`, `retirement.md`, `analysis.md` |

**Sources:** [mkdocs.yml:9-37]()

## Data Flow: From Journal to UI

Paisa operates by parsing plain text `.ledger` files. The data flow begins with user input in the `Editor` and moves through the `ledger-cli` (embedded in the Paisa binary) before being visualized in the Svelte-based frontend.

### Information Architecture Diagram
This diagram bridges the **Natural Language Space** (User Concepts) to the **Code Entity Space** (Configuration and Documentation).

```mermaid
graph TD
    subgraph "User Interface Space"
        UI_Editor["Editor Component"]
        UI_Dashboard["Balance/Assets Dashboard"]
        UI_Config["Configuration Page"]
    end

    subgraph "Data Entity Space (Files)"
        MainLedger["main.ledger (Journal)"]
        PaisaYaml["paisa.yaml (Config)"]
    end

    subgraph "Logic & External Space"
        LedgerBinary["Embedded ledger-cli"]
        PriceProviders["Price Scrapers (Yahoo/AlphaVantage)"]
    end

    UI_Editor -- "Writes Transactions" --> MainLedger
    MainLedger -- "Parsed by" --> LedgerBinary
    LedgerBinary -- "Returns JSON" --> UI_Dashboard
    UI_Config -- "Updates" --> PaisaYaml
    PaisaYaml -- "Configures" --> PriceProviders
    PriceProviders -- "Fetches P-Entries" --> MainLedger
```
**Sources:** [docs/getting-started/tutorial.md:30-40](), [docs/reference/commodities.md:31-48](), [docs/index.md:77-85](), [mkdocs.yml:12-37]()

## Core Reference Modules

### 1. Account Hierarchy
Paisa enforces a standard naming convention to enable automated reporting and visualization. Accounts must fall under one of five top-level categories [docs/reference/accounts.md:20-26]().

*   **Assets**: Money you own (e.g., `Assets:Checking`, `Assets:Equity:NIFTY`).
*   **Liabilities**: Money you owe (e.g., `Liabilities:CreditCard`).
*   **Income**: Sources of money (e.g., `Income:Salary`).
*   **Expenses**: Money spent (e.g., `Expenses:Food`).
*   **Equity**: Balancing accounts (e.g., `Equity:OpeningBalance`).

**Sources:** [docs/reference/accounts.md:5-46]()

### 2. Commodity and Price Tracking
Paisa tracks non-currency assets (Mutual Funds, Stocks, Gold) as commodities. It integrates with external providers to fetch current market valuations.

| Provider | Type | Implementation Detail |
| :--- | :--- | :--- |
| `in-mfapi` | Mutual Funds (India) | Uses scheme codes [docs/reference/commodities.md:59-60]() |
| `com-yahoo` | Global Stocks | Uses Yahoo Finance tickers [docs/reference/commodities.md:81-82]() |
| `co-alphavantage` | Global Assets | Requires API Key in config [docs/reference/commodities.md:106-107]() |
| `com-purifiedbytes-nps` | NPS (India) | Tracks National Pension Scheme [docs/reference/commodities.md:131-132]() |

**Sources:** [docs/reference/commodities.md:49-160]()

### 3. Recurring Transactions
Paisa identifies recurring patterns using metadata tags. This allows the system to project upcoming expenses or income.

```mermaid
graph LR
    subgraph "Ledger Metadata Syntax"
        T["Transaction"]
        M["; Recurring: Name"]
        P["; Period: Cron Expression"]
    end

    subgraph "System Logic"
        Parser["Paisa Metadata Parser"]
        Schedule["Upcoming Schedule List"]
    end

    T --> M
    M --> P
    P -- "Input to" --> Parser
    Parser -- "Generates" --> Schedule
```
**Sources:** [docs/reference/recurring.md:11-43](), [docs/reference/recurring.md:84-105]()

## Advanced Functional Analysis: Sheets

"Sheets" is a specialized notepad calculator within Paisa that allows users to perform complex financial queries against their ledger data using a custom syntax [docs/reference/sheets.md:10-12]().

### Key Sheet Functions
*   `cost(q)`: Sum of the cost of postings [docs/reference/sheets.md:269-271]().
*   `balance(q)`: Sum of current market value [docs/reference/sheets.md:273-275]().
*   `fifo(q)`: Performs First-In-First-Out adjustment on commodity lots [docs/reference/sheets.md:277-280]().
*   `negate(q)`: Inverts amounts for liability/income analysis [docs/reference/sheets.md:304-306]().

**Sources:** [docs/reference/sheets.md:263-309]()

## Configuration and Localization
Paisa is localized via the `paisa.yaml` file. Key settings include:
*   `locale`: Controls number formatting (e.g., `en-IN` vs `en-US`) [docs/blog/posts/localization.md:29-33]().
*   `default_currency`: The base currency for all aggregate reports [docs/blog/posts/localization.md:35-40]().
*   `commodity directive`: Used in the journal to define custom decimal/thousand separators for specific currencies [docs/blog/posts/localization.md:57-64]().

**Sources:** [docs/blog/posts/localization.md:18-70](), [docs/reference/config.md:1-20]()

---

# Page: Documentation Build Pipeline

# Documentation Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs/blog/index.md](docs/blog/index.md)
- [docs/blog/posts/localization.md](docs/blog/posts/localization.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/images/logo.svg](docs/images/logo.svg)
- [docs/index.md](docs/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [internal/scraper/stock/alphavantage.go](internal/scraper/stock/alphavantage.go)
- [mkdocs.yml](mkdocs.yml)
- [overrides/.icons/paisa/logo.svg](overrides/.icons/paisa/logo.svg)
- [overrides/main.html](overrides/main.html)
- [overrides/partials/comments.html](overrides/partials/comments.html)

</details>



The Paisa documentation system is a static site generated from Markdown files using **MkDocs** with the **Material for MkDocs** theme. It includes custom extensions for financial data rendering, automated deployment via GitHub Actions, and localized UI previews.

## Build System Architecture

The pipeline transforms raw Markdown content located in the `docs/` directory into a production-ready static website. The process is managed by a `Makefile` and orchestrated through GitHub Actions.

### Documentation Components Overview

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Generator** | MkDocs | Core static site generation engine [mkdocs.yml:45]() |
| **Theme** | Material for MkDocs | UI/UX framework and layout [mkdocs.yml:45]() |
| **Custom Logic** | Python Hooks | Custom lexers and pre-processors [mkdocs.yml:167-168]() |
| **Styling** | CSS Variables | Financial-specific color schemes [docs/stylesheets/extra.css:1-32]() |
| **Deployment** | GitHub Actions | Automated build and push to `gh-pages` branch [.github/workflows/docs.yml:21-25]() |

### Data Flow Diagram

The following diagram illustrates how source files are processed by the MkDocs pipeline into the final site.

**Documentation Build Flow**
```mermaid
graph TD
    subgraph "Source Space"
        MD["Markdown Files (*.md)"]
        CSS["extra.css"]
        JS["extra.js"]
        Hook["docs/lexer/hook.py"]
    end

    subgraph "MkDocs Engine"
        Config["mkdocs.yml"]
        MD_Ext["Markdown Extensions"]
        Theme["Material Theme Overrides"]
    end

    subgraph "Output Space"
        Site["/site directory (HTML/JS/CSS)"]
    end

    MD --> Config
    Hook --> Config
    CSS --> Config
    JS --> Config
    Config --> MD_Ext
    MD_Ext --> Theme
    Theme --> Site
```
Sources: [mkdocs.yml:1-168](), [.github/workflows/docs.yml:11-26]()

## Customizations and Extensions

Paisa heavily customizes the standard MkDocs build to support ledger-specific syntax and specialized UI components.

### 1. Custom Lexer and Hooks
The build utilizes a Python hook located at `docs/lexer/hook.py` to extend the processing capabilities of MkDocs [mkdocs.yml:168](). This allows the documentation to handle specialized financial notation or custom code blocks.

### 2. Markdown Extensions
The pipeline enables several advanced extensions to improve technical readability:
*   **Superfences**: Used for rendering **Mermaid** diagrams [mkdocs.yml:107-112]().
*   **Snippets**: Allows embedding reusable code fragments across different pages [mkdocs.yml:93]().
*   **Admonitions**: Provides styled callouts (tips, warnings) [mkdocs.yml:96]().
*   **PyMdown Extensions**: Used for keys, task lists, and advanced code highlighting [mkdocs.yml:82-101]().

### 3. Visual Styling
Custom styles in `docs/stylesheets/extra.css` define specific colors for financial entities (Assets, Expenses, Liabilities, Equity, Income) to maintain visual consistency with the Paisa application UI [docs/stylesheets/extra.css:22-32]().

**Entity Styling Mapping**
| Code Entity | CSS Variable | Hex Value |
| :--- | :--- | :--- |
| `Assets` | `--account-color-asset` | `#00b0ff` [docs/stylesheets/extra.css:23]() |
| `Expenses` | `--account-color-expense` | `#ff1744` [docs/stylesheets/extra.css:25]() |
| `Liabilities` | `--account-color-liability` | `#ffab00` [docs/stylesheets/extra.css:27]() |
| `Income` | `--account-color-income` | `#aeea00` [docs/stylesheets/extra.css:31]() |

Sources: [mkdocs.yml:79-112](), [docs/stylesheets/extra.css:1-32]()

## Deployment Pipeline

The documentation is automatically built and deployed whenever changes are pushed to specific branches or tags.

### GitHub Actions Workflow
The workflow defined in `.github/workflows/docs.yml` automates the publishing process:

1.  **Trigger**: Triggers on pushes to `docs/*` branches or any version tags [ .github/workflows/docs.yml:3-9]().
2.  **Environment**: Uses `ubuntu-latest` and sets up **Nix** to manage build dependencies [.github/workflows/docs.yml:13-18]().
3.  **Build**: Executes `make publish` to generate the static site [.github/workflows/docs.yml:20]().
4.  **Deploy**: Uses `JamesIves/github-pages-deploy-action` to push the contents of the `/site` directory to the `gh-pages` branch [.github/workflows/docs.yml:21-25]().

### Code-to-Pipeline Mapping

**Deployment Execution Logic**
```mermaid
sequenceDiagram
    participant Git as "GitHub Repository"
    participant Action as "GitHub Action (Docs)"
    participant Nix as "Nix Shell"
    participant MkDocs as "MkDocs (make publish)"
    participant GHPages as "gh-pages branch"

    Git->>Action: Push to docs/* or tags
    Action->>Nix: install-nix-action [.github/workflows/docs.yml:16]
    Action->>MkDocs: run: make publish [.github/workflows/docs.yml:20]
    MkDocs->>MkDocs: Generate HTML into /site
    Action->>GHPages: Deploy /site folder [.github/workflows/docs.yml:25]
```
Sources: [.github/workflows/docs.yml:1-26]()

## UI Components and Overrides

The build pipeline includes custom HTML templates in the `overrides/` directory to inject additional functionality:

*   **Main Template**: `overrides/main.html` extends the base theme to include custom favicons and an announcement bar for "FinBodhi" [overrides/main.html:1-14]().
*   **Comments System**: `overrides/partials/comments.html` integrates **Giscus**, allowing users to comment on documentation pages using GitHub Discussions [overrides/partials/comments.html:4-19](). It includes logic to synchronize the Giscus theme (light/dark) with the documentation palette [overrides/partials/comments.html:22-55]().
*   **Custom Icons**: The site uses custom SVG icons, including the Paisa logo, located in `overrides/.icons/paisa/logo.svg` [mkdocs.yml:48]().

Sources: [mkdocs.yml:44](), [overrides/main.html:1-14](), [overrides/partials/comments.html:1-57]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/init.go](cmd/init.go)
- [cmd/root.go](cmd/root.go)
- [cmd/serve.go](cmd/serve.go)
- [cmd/update.go](cmd/update.go)
- [docs/reference/config.md](docs/reference/config.md)
- [docs/reference/credit-cards.md](docs/reference/credit-cards.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/accounting/accounting.go](internal/accounting/accounting.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/schema.json](internal/config/schema.json)
- [internal/ledger/ledger.go](internal/ledger/ledger.go)
- [internal/ledger/ledger_test.go](internal/ledger/ledger_test.go)
- [internal/model/commodity/commodity.go](internal/model/commodity/commodity.go)
- [internal/model/model.go](internal/model/model.go)
- [internal/model/posting/posting.go](internal/model/posting/posting.go)
- [internal/model/price/price.go](internal/model/price/price.go)
- [internal/prediction/tf_idf.go](internal/prediction/tf_idf.go)
- [internal/query/posting.go](internal/query/posting.go)
- [internal/scraper/india/cii.go](internal/scraper/india/cii.go)
- [internal/scraper/metal/provider.go](internal/scraper/metal/provider.go)
- [internal/scraper/mutualfund/nav.go](internal/scraper/mutualfund/nav.go)
- [internal/scraper/mutualfund/portfolio.go](internal/scraper/mutualfund/portfolio.go)
- [internal/scraper/nps/nav.go](internal/scraper/nps/nav.go)
- [internal/scraper/nps/scheme.go](internal/scraper/nps/scheme.go)
- [internal/server/capital_gain.go](internal/server/capital_gain.go)
- [internal/server/harvest.go](internal/server/harvest.go)
- [internal/server/liabilities/balance.go](internal/server/liabilities/balance.go)
- [internal/server/liabilities/interest.go](internal/server/liabilities/interest.go)
- [internal/server/schedule_al.go](internal/server/schedule_al.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/taxation/tax.go](internal/taxation/tax.go)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/app.d.ts](src/app.d.ts)
- [src/app.scss](src/app.scss)
- [src/lib/components/CapitalGainCard.svelte](src/lib/components/CapitalGainCard.svelte)
- [src/lib/components/CapitalGainDetailCard.svelte](src/lib/components/CapitalGainDetailCard.svelte)
- [src/lib/components/Navbar.svelte](src/lib/components/Navbar.svelte)
- [src/lib/harvest.ts](src/lib/harvest.ts)
- [src/lib/utils.ts](src/lib/utils.ts)
- [src/routes/+layout.svelte](src/routes/+layout.svelte)
- [src/routes/+layout.ts](src/routes/+layout.ts)
- [src/store.ts](src/store.ts)
- [tests/fixture/inr-beancount/main.beancount](tests/fixture/inr-beancount/main.beancount)
- [tests/fixture/inr-hledger/main.ledger](tests/fixture/inr-hledger/main.ledger)
- [tests/fixture/inr/files.json](tests/fixture/inr/files.json)
- [tests/fixture/inr/income.json](tests/fixture/inr/income.json)
- [tests/fixture/inr/main.ledger](tests/fixture/inr/main.ledger)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used in Paisa. It provides a bridge between financial concepts and their technical implementation within the Go backend and Svelte frontend.

## Core Accounting Concepts

### Journal
The plain-text file (typically `.ledger`, `.hledger`, or `.beancount`) that serves as the single source of truth for all financial transactions.
*   **Implementation**: Paisa supports multiple CLI backends to parse these files. The `Ledger` interface defines the contract for validation and parsing [internal/ledger/ledger.go:36-40]().
*   **Data Flow**: The backend monitors the journal path defined in the configuration [internal/config/config.go:129](), parses it into `Posting` objects, and stores them in a local SQLite database [internal/model/model.go:61-65]().

### Posting
A single entry within a transaction that affects a specific account. A transaction must have at least two postings to remain balanced.
*   **Go Entity**: `posting.Posting` struct [internal/model/posting/posting.go]().
*   **Frontend Entity**: `Posting` interface [src/lib/utils.ts:33-51]().
*   **Key Fields**: `account`, `commodity`, `quantity`, and `amount` [src/lib/utils.ts:37-40]().

### Commodity
Any tradable asset, including currencies (USD, INR), stocks, mutual funds, or metals.
*   **Types**: Defined in the backend as `MutualFund`, `NPS`, `Stock`, `Metal`, or `Unknown` [internal/config/config.go:34-40]().
*   **Price Fetching**: Paisa uses "Scrapers" or "Providers" to fetch historical prices for commodities [internal/model/model.go:70-93]().

---

## Technical Jargon & Abbreviations

### CII (Cost Inflation Index)
A tool used to calculate the inflation-adjusted cost of assets, primarily for long-term capital gains tax calculations in India.
*   **Implementation**: Fetched via `SyncCII` [internal/model/model.go:105-115]() and stored in the `cii.CII` model [internal/model/model.go:32]().

### XIRR (Extended Internal Rate of Return)
A method used to calculate the returns on investments where there are multiple transactions happening at different points in time.
*   **Frontend Reference**: Included in the `Gain` and `AccountGain` interfaces [src/lib/utils.ts:136,143]().

### TF-IDF (Term Frequency-Inverse Document Frequency)
A numerical statistic used in Paisa's prediction engine to suggest account names during manual entry or import.
*   **Implementation**: Handled in `internal/prediction/tf_idf.go` and represented in the frontend by the `AccountTfIdf` interface [src/lib/utils.ts:160-166]().

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Transaction Flow
This diagram illustrates how a transaction described in "Natural Language" (the Journal file) is transformed into internal code structures.

```mermaid
graph TD
    subgraph "Natural Language Space (Journal File)"
        A["'2023-10-01 * Grocery Store'"]
        B["'Expenses:Groceries  50 USD'"]
        C["'Assets:Checking'"]
    end

    subgraph "Code Entity Space (Backend/Database)"
        D["ledger.LedgerCLI.Parse()"]
        E["posting.Posting (Struct)"]
        F["internal/model/posting.UpsertAll()"]
        G[("SQLite: postings table")]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
```
**Sources:** [internal/ledger/ledger.go:88-107](), [internal/model/model.go:61-65](), [internal/model/posting/posting.go]()

### Data Flow: Price Synchronization
Mapping the process of updating market values from external providers to the internal data model.

```mermaid
graph LR
    subgraph "External Providers"
        P1["Mutual Fund API"]
        P2["NPS Scraper"]
    end

    subgraph "Code Entity Space"
        S["internal/model.SyncCommodities()"]
        PR["scraper.PriceProvider"]
        M["price.Price (Model)"]
        DB[("SQLite: prices table")]
    end

    P1 --> PR
    P2 --> PR
    PR --> S
    S --> M
    M --> DB
```
**Sources:** [internal/model/model.go:70-93](), [internal/config/config.go:54-57](), [internal/model/price/price.go]()

---

## Glossary Table

| Term | Context | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **Balanced Posting** | Frontend | A pair of postings (from/to) representing a complete movement of funds. | [src/lib/utils.ts:109-112]() |
| **Harvesting** | Taxation | The practice of selling an asset that has an unrealized loss/gain to offset taxes. | [src/lib/utils.ts:293-303]() |
| **SWR** | Goals | Safe Withdrawal Rate; used in retirement planning. | [internal/config/config.go:85]() |
| **Strict Mode** | Configuration | If enabled, the ledger CLI performs additional pedantic checks. | [internal/ledger/ledger.go:68-70]() |
| **Portfolio Allocation** | Assets | The distribution of investments across different security types, industries, or ratings. | [src/lib/utils.ts:206-212]() |
| **Income Statement** | Cash Flow | A summary of income, expenses, and profits over a specific period. | [src/lib/utils.ts:53-64]() |

**Sources:** [src/lib/utils.ts:1-318](), [internal/config/config.go:1-186](), [internal/ledger/ledger.go:1-246]()