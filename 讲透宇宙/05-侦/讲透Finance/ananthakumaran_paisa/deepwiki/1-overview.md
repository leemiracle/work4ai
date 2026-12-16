<!-- source: DeepWiki mcp.deepwiki.com · repo ananthakumaran/paisa · page 1 Overview · fetched 2026-11-12 -->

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

