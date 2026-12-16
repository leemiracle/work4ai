<!-- source: DeepWiki mcp.deepwiki.com · repo kresusapp/kresus · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to Kresus, an open-source self-hosted personal finance manager. It covers the system's core purpose, features, and architectural components to help developers and users understand how Kresus operates as a complete financial management solution.

For detailed information about specific subsystems, see [System Architecture](#2) for technical architecture details, [Backend System](#4) for server-side components, and [Frontend System](#5) for client-side implementation.

## What is Kresus

Kresus is an open-source personal finance manager that allows users to safely track their banking history, monitor overall balance, and categorize expenses using tags. Originally forked from `cozy-pfm`, Kresus has evolved into a comprehensive self-hosted financial management system that prioritizes user privacy and data ownership.

The application operates as a web-based platform where users can:
- Connect to multiple bank accounts through automated synchronization
- Import and categorize financial transactions
- Set up budgets and spending rules
- Generate financial reports and analytics
- Manage recurring transactions and alerts

Sources: [README.md:1-43]()

## Core Architecture Overview

Kresus follows a modern full-stack architecture with clear separation between client and server components. The system integrates with external banking services while maintaining user data sovereignty through self-hosting.

### System Components

```mermaid
graph TB
    subgraph "Client Application"
        ReactApp["client/main.tsx<br/>React Application"]
        ReduxStore["Redux Store<br/>State Management"]
        UIComponents["UI Components<br/>Account/Transaction Views"]
    end
    
    subgraph "Server Application"
        KresusServer["bin/kresus.js<br/>Main Server Entry"]
        APIRoutes["routes.ts<br/>REST API Routes"]
        AccountManager["accounts-manager.ts<br/>Business Logic"]
    end
    
    subgraph "Data Layer"
        TypeORMEntities["TypeORM Entities<br/>accounts.ts, transactions.ts"]
        Database[("Database<br/>PostgreSQL/SQLite")]
    end
    
    subgraph "External Integration"
        WoobFramework["Woob Framework<br/>Bank Connectors"]
        BankAPIs["Bank APIs<br/>Financial Data"]
    end
    
    ReactApp --> ReduxStore
    ReduxStore --> UIComponents
    ReactApp --> APIRoutes
    
    KresusServer --> APIRoutes
    APIRoutes --> AccountManager
    AccountManager --> TypeORMEntities
    TypeORMEntities --> Database
    
    AccountManager --> WoobFramework
    WoobFramework --> BankAPIs
```

Sources: High-level architecture diagrams, [README.md:1-43]()

## Data Flow Architecture

The following diagram illustrates how data flows through the system from user actions to bank synchronization:

### Transaction Synchronization Flow

```mermaid
sequenceDiagram
    participant UI as "React UI Components"
    participant Redux as "Redux Store"
    participant API as "routes.ts API"
    participant Manager as "accounts-manager.ts"
    participant Woob as "Woob Framework"
    participant Bank as "Bank APIs"
    participant ORM as "TypeORM Entities"
    participant DB as "Database"
    
    UI->>Redux: "Dispatch syncAccounts action"
    Redux->>API: "POST /api/accesses/poll"
    API->>Manager: "accountsManager.syncAccounts()"
    Manager->>Woob: "Fetch account data"
    Woob->>Bank: "Connect to bank API"
    Bank-->>Woob: "Account/transaction data"
    Woob-->>Manager: "Normalized financial data"
    Manager->>ORM: "Store via TypeORM entities"
    ORM->>DB: "Persist to database"
    DB-->>ORM: "Confirmation"
    ORM-->>Manager: "Updated entities"
    Manager-->>API: "Response data"
    API-->>Redux: "JSON response"
    Redux-->>UI: "Update UI state"
```

Sources: High-level architecture diagrams

## Technology Stack

Kresus is built using modern web technologies optimized for financial data management:

| Component | Technology | Purpose |
|-----------|------------|---------|
| Frontend | React + TypeScript | User interface and interaction |
| State Management | Redux | Client-side data flow |
| Backend | Node.js + Express | Server-side API and business logic |
| Database | TypeORM + PostgreSQL/SQLite | Data persistence and modeling |
| Bank Integration | Woob Framework (Python) | External financial service connectivity |
| Build System | Webpack + TypeScript Compiler | Asset bundling and compilation |
| Deployment | Docker | Containerized deployment |
| Internationalization | JSON locale files | Multi-language support |

Sources: High-level architecture diagrams, [README.md:1-43]()

## Key Features

### Financial Account Management
- Automated synchronization with bank accounts through `accounts-manager.ts`
- Support for multiple financial institutions via `shared/banks.json` metadata
- Account balance tracking and transaction history

### Transaction Processing
- Automatic transaction categorization and tagging
- Rule-based transaction processing
- Manual transaction creation and editing
- Recurring transaction management

### Budget and Analytics
- Budget planning and tracking
- Spending category management
- Financial reporting and analytics
- Custom rules and alerts

### Data Security and Privacy
- Self-hosted deployment for data sovereignty
- Secure bank credential management
- Local data storage with no third-party data sharing

Sources: [README.md:4-6](), High-level architecture diagrams

## Development and Deployment

Kresus supports multiple deployment scenarios through its comprehensive build system:

- **Development**: Local development server with hot reloading
- **Docker**: Containerized deployment with `support/docker/` configurations
- **Self-hosted**: Direct installation on personal servers
- **Build System**: Webpack-based asset compilation in `scripts/webpack/`

For detailed setup instructions, see [Getting Started](#3) and [Docker Deployment](#7.1).

Sources: High-level architecture diagrams, [README.md:13-16]()

---

