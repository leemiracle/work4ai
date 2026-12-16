# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document explains Kresus's high-level system architecture, including the client-server separation, build system components, application entry points, and inter-component communication patterns. For specific implementation details of the backend API layer, see [API Controllers](#4.1). For frontend component architecture, see [Frontend System](#5).

## System Overview

Kresus follows a traditional client-server architecture with clear separation between frontend and backend concerns. The system integrates with external banking services through the Woob framework and provides a web-based interface for personal finance management.

### Core Architecture

```mermaid
graph TB
    subgraph "Client Application"
        MAIN_JS["client/main.js<br/>React Entry Point"]
        REDUX_STORE["Redux Store<br/>State Management"]
        UI_COMPONENTS["React Components<br/>User Interface"]
    end
    
    subgraph "Server Application" 
        KRESUS_BIN["bin/kresus.js<br/>Server Entry Point"]
        EXPRESS_APP["Express Application<br/>HTTP Server"]
        API_ROUTES["API Controllers<br/>REST Endpoints"]
        BUSINESS_LOGIC["Business Logic<br/>Account Management"]
    end
    
    subgraph "Data Layer"
        TYPEORM["TypeORM<br/>Database ORM"]
        DATABASE[("Database<br/>PostgreSQL/SQLite")]
    end
    
    subgraph "External Integration"
        WOOB_FRAMEWORK["Woob Framework<br/>Bank Connectors"]
        BANK_APIS["Banking APIs<br/>Financial Data"]
    end
    
    subgraph "Build System"
        WEBPACK_CONFIG["Webpack Config<br/>Client Bundling"]
        TYPESCRIPT_COMPILER["TypeScript Compiler<br/>Server Compilation"]
        BUILD_SCRIPTS["scripts/build/<br/>Build Orchestration"]
    end
    
    MAIN_JS --> REDUX_STORE
    REDUX_STORE --> UI_COMPONENTS
    UI_COMPONENTS --> API_ROUTES
    
    KRESUS_BIN --> EXPRESS_APP
    EXPRESS_APP --> API_ROUTES
    API_ROUTES --> BUSINESS_LOGIC
    BUSINESS_LOGIC --> TYPEORM
    TYPEORM --> DATABASE
    
    BUSINESS_LOGIC --> WOOB_FRAMEWORK
    WOOB_FRAMEWORK --> BANK_APIS
    
    BUILD_SCRIPTS --> WEBPACK_CONFIG
    BUILD_SCRIPTS --> TYPESCRIPT_COMPILER
    WEBPACK_CONFIG --> MAIN_JS
    TYPESCRIPT_COMPILER --> KRESUS_BIN
```

Sources: [package.json:13](), [package.json:133](), [package.json:128]()

## Application Entry Points

Kresus has two primary entry points corresponding to the client and server applications.

### Server Entry Point

The server application starts through `bin/kresus.js`, which serves as both a CLI tool and HTTP server launcher. This entry point handles configuration loading, database initialization, and Express server startup.

```mermaid
graph TD
    CLI_START["npm start / yarn start"]
    KRESUS_BIN["bin/kresus.js"]
    CONFIG_LOAD["Configuration Loading<br/>config.ini Processing"]
    DB_INIT["Database Initialization<br/>TypeORM Setup"]
    EXPRESS_START["Express Server Start<br/>HTTP Listener"]
    
    CLI_START --> KRESUS_BIN
    KRESUS_BIN --> CONFIG_LOAD
    CONFIG_LOAD --> DB_INIT
    DB_INIT --> EXPRESS_START
```

### Client Entry Point

The client application entry point is `client/main.js`, which initializes the React application, Redux store, and renders the user interface.

```mermaid
graph TD
    BROWSER_LOAD["Browser Page Load"]
    MAIN_JS["client/main.js"]
    REACT_INIT["React Application<br/>Component Tree"]
    REDUX_INIT["Redux Store<br/>State Initialization"]
    DOM_RENDER["DOM Rendering<br/>User Interface"]
    
    BROWSER_LOAD --> MAIN_JS
    MAIN_JS --> REACT_INIT
    MAIN_JS --> REDUX_INIT
    REACT_INIT --> DOM_RENDER
    REDUX_INIT --> DOM_RENDER
```

Sources: [package.json:128](), [package.json:13]()

## Client-Server Communication

The frontend and backend communicate through a REST API with JSON payloads. The client uses HTTP requests to interact with server endpoints for data synchronization and user actions.

### Request/Response Flow

```mermaid
sequenceDiagram
    participant CLIENT as "client/main.js"
    participant REDUX as "Redux Store"
    participant HTTP as "HTTP Client"
    participant EXPRESS as "Express Server"
    participant CONTROLLER as "API Controllers"
    participant BUSINESS as "Business Logic"
    participant DB as "TypeORM + Database"
    
    CLIENT->>REDUX: "Dispatch Action"
    REDUX->>HTTP: "API Request"
    HTTP->>EXPRESS: "HTTP Request"
    EXPRESS->>CONTROLLER: "Route Handler"
    CONTROLLER->>BUSINESS: "Service Call"
    BUSINESS->>DB: "Data Query/Update"
    DB-->>BUSINESS: "Result Set"
    BUSINESS-->>CONTROLLER: "Processed Data"
    CONTROLLER-->>EXPRESS: "JSON Response"
    EXPRESS-->>HTTP: "HTTP Response"
    HTTP-->>REDUX: "Update State"
    REDUX-->>CLIENT: "Re-render UI"
```

Sources: [package.json:16](), [package.json:30](), [package.json:33]()

## Build System Architecture

Kresus uses a multi-stage build system that handles both client-side bundling and server-side compilation separately.

### Build Pipeline Components

| Component | Purpose | Technology | Scripts |
|-----------|---------|------------|---------|
| Client Bundling | Bundle React/TypeScript for browser | Webpack + Vite | `build:dev`, `build:prod` |
| Server Compilation | Compile TypeScript for Node.js | TypeScript Compiler | `build:server` |
| Development Mode | Watch files and rebuild | Concurrently | `dev`, `tsdev` |
| Production Build | Optimized builds for deployment | Shell Scripts | `build:ci`, `build:prod` |

### Build Script Organization

```mermaid
graph TB
    subgraph "Build Scripts Directory"
        BUILD_DIR["scripts/build/"]
        CI_SH["ci.sh<br/>CI Pipeline Build"]
        DEV_SH["dev.sh<br/>Development Build"]
        PROD_SH["prod.sh<br/>Production Build"]
        SERVER_SH["server.sh<br/>Server Compilation"]
    end
    
    subgraph "Package.json Scripts"
        NPM_BUILD["npm run build"]
        NPM_DEV["npm run dev"]
        NPM_PROD["npm run build:prod"]
        NPM_SERVER["npm run build:server"]
    end
    
    subgraph "Build Tools"
        WEBPACK["Webpack<br/>Client Bundling"]
        TSC["TypeScript Compiler<br/>Server Build"]
        VITE["Vite<br/>Development Server"]
    end
    
    NPM_BUILD --> DEV_SH
    NPM_DEV --> DEV_SH
    NPM_PROD --> PROD_SH
    NPM_SERVER --> SERVER_SH
    
    DEV_SH --> WEBPACK
    DEV_SH --> VITE
    PROD_SH --> WEBPACK
    SERVER_SH --> TSC
    CI_SH --> WEBPACK
    CI_SH --> TSC
```

Sources: [package.json:102-127](), [package.json:92-96]()

## Technology Stack

Kresus integrates multiple technologies across its architecture layers.

### Core Dependencies

| Layer | Technology | Purpose | Package |
|-------|------------|---------|---------|
| Backend Runtime | Node.js | Server execution environment | `>=16` |
| Web Framework | Express | HTTP server and routing | `express@^4.18.2` |
| Database ORM | TypeORM | Object-relational mapping | `typeorm@0.3.12` |
| Frontend Framework | React | User interface components | `react@^18.2.0` |
| State Management | Redux Toolkit | Client state management | `@reduxjs/toolkit@^2.3.0` |
| Build Tool | Webpack + Vite | Module bundling and development | `vite@^3.2.2` |
| Language | TypeScript | Type-safe JavaScript | `typescript@^5.6` |

### External Integrations

```mermaid
graph LR
    subgraph "Kresus Core"
        BUSINESS_LOGIC["Business Logic<br/>Account Management"]
    end
    
    subgraph "Database Options"
        POSTGRESQL[("PostgreSQL<br/>pg@^8.4.1")]
        SQLITE[("SQLite<br/>sqlite3@^5.1.2")]
    end
    
    subgraph "Bank Integration"
        WOOB["Woob Framework<br/>Python Bank Modules"]
        BANKS_JSON["shared/banks.json<br/>Bank Metadata"]
    end
    
    subgraph "Communication"
        EMAIL["Email Service<br/>nodemailer@^6.7.5"]
        HTTP_CLIENT["HTTP Client<br/>whatwg-fetch@^3.6.2"]
    end
    
    BUSINESS_LOGIC --> POSTGRESQL
    BUSINESS_LOGIC --> SQLITE
    BUSINESS_LOGIC --> WOOB
    WOOB --> BANKS_JSON
    BUSINESS_LOGIC --> EMAIL
    BUSINESS_LOGIC --> HTTP_CLIENT
```

Sources: [package.json:14-30](), [package.json:4-5](), [package.json:88](), [package.json:27]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/kresus.js](bin/kresus.js)
- [config.example.ini](config.example.ini)

</details>



This document provides a comprehensive guide for installing, configuring, and initially setting up Kresus. It covers the CLI interface, configuration file setup, server orchestration, and user management to get a functional Kresus instance running.

For information about the overall system architecture, see [System Architecture](#2). For deployment strategies and production setup, see [Deployment](#7).

## Overview

Kresus uses a CLI-based setup process centered around the `bin/kresus.js` entry point. The system requires proper configuration through INI files or environment variables, database setup, and user management before the web server can be started.

## CLI Command Structure

The Kresus CLI provides several commands for system management:

```mermaid
graph TD
    CLI["bin/kresus.js<br/>Main CLI Entry"]
    
    CLI --> HELP["help / -h / --help<br/>Display usage"]
    CLI --> CONFIG["--config / -c<br/>Specify config file"]
    CLI --> SERVER["(default)<br/>Start server"]
    CLI --> CREATE_CONFIG["create:config<br/>Generate config template"]
    CLI --> CREATE_USER["create:user<br/>Add new user"]
    CLI --> DELETE_USER["delete:user<br/>Remove user"]
    
    CONFIG --> SERVER
    CREATE_USER --> ADMIN_FLAG["--admin<br/>Create admin user"]
    
    SERVER --> VALIDATE_CONFIG["readConfigFromFile()<br/>Parse and validate INI"]
    SERVER --> SETUP_SECURITY["File permissions<br/>Security setup"]
    SERVER --> START_SERVER["runServer()<br/>Launch application"]
```

**Sources:** [bin/kresus.js:11-21](), [bin/kresus.js:154-216]()

## Configuration Setup

### Creating a Configuration File

Generate a sample configuration file using the CLI:

```bash
./bin/kresus.js create:config > config.ini
```

This command outputs a complete configuration template with all available options and documentation.

**Sources:** [bin/kresus.js:208-210]()

### Configuration File Structure

The configuration follows INI format with several main sections:

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `[kresus]` | Core application settings | `datadir`, `port`, `host`, `userid` |
| `[woob]` | Bank integration settings | `srcdir`, `sources_list` |
| `[email]` | Email notification setup | `transport`, `host`, `user`, `password` |
| `[notifications]` | Push notification config | `appriseApiBaseUrl` |
| `[logs]` | Logging configuration | `log_file` |
| `[db]` | Database connection | `type`, `host`, `username`, `password` |

**Sources:** [config.example.ini:5-272]()

### Essential Configuration Options

```ini
[kresus]
datadir=/home/user/.kresus
port=9876
host=127.0.0.1

[db]
type=postgres
host=localhost
port=5432
username=kresus
password=secretpassword
name=kresus
```

**Sources:** [config.example.ini:6-24](), [config.example.ini:201-271]()

## Server Startup Process

The server startup involves several initialization steps:

```mermaid
sequenceDiagram
    participant CLI as "bin/kresus.js"
    participant Config as "configurator"
    participant Security as "File System"
    participant Server as "Server Module"
    participant DB as "Database"
    
    CLI->>Config: "readConfigFromFile()"
    Config->>Config: "Parse INI format"
    Config->>Config: "Validate file permissions"
    
    CLI->>Config: "configurator.apply()"
    Config->>Config: "Set process.kresus.*"
    
    CLI->>Security: "Check datadir exists"
    Security->>Security: "Create if missing"
    Security->>Security: "recursiveChmod()"
    Security->>Security: "Set umask 0o0077"
    
    CLI->>Server: "require('server')"
    Server->>DB: "Initialize connection"
    Server->>Server: "Start HTTP listener"
```

**Sources:** [bin/kresus.js:111-136](), [bin/kresus.js:56-106](), [bin/kresus.js:225-229]()

### Security and File Permissions

Kresus implements strict file security during startup:

- Configuration files must have restrictive permissions (readable by owner and group only)
- Data directory is automatically secured with `0o0077` umask
- All files in data directory are recursively set to user-only read/write permissions

**Sources:** [bin/kresus.js:73-79](), [bin/kresus.js:120-132](), [bin/kresus.js:38-54]()

## User Management

### Creating Users

Create a new user with the CLI:

```bash
./bin/kresus.js --config config.ini create:user john_doe
```

Create an administrator user:

```bash
./bin/kresus.js --config config.ini create:user admin_user --admin
```

**Sources:** [bin/kresus.js:179-195](), [bin/kresus.js:138-144]()

### User Management Flow

```mermaid
graph TD
    CMD["create:user command"]
    
    CMD --> PARSE["Parse login parameter"]
    PARSE --> ADMIN_CHECK["Check --admin flag"]
    ADMIN_CHECK --> CLI_MODULE["require('server/cli')"]
    CLI_MODULE --> CREATE["cli.createUser(login, admin)"]
    CREATE --> DB_USER["Insert user record"]
    
    DELETE_CMD["delete:user command"] --> DELETE_PARSE["Parse login parameter"]
    DELETE_PARSE --> DELETE_CLI["cli.deleteUser(login)"]
    DELETE_CLI --> DB_DELETE["Remove user record"]
    
    CREATE --> ERROR_HANDLE["Catch errors"]
    DELETE_CLI --> ERROR_HANDLE
    ERROR_HANDLE --> EXIT["process.exit(-1)"]
```

**Sources:** [bin/kresus.js:179-195](), [bin/kresus.js:196-207](), [bin/kresus.js:138-151]()

## Database Configuration

### Supported Database Types

Kresus supports two database backends:

- **PostgreSQL** (recommended): Full production support with proper migrations
- **SQLite**: Development only, limited migration support

### PostgreSQL Setup Example

```ini
[db]
type=postgres
host=localhost
port=5432
username=kresus
password=your_password
name=kresus
log=error
```

### SQLite Setup Example (Development Only)

```ini
[db]
type=sqlite
sqlite_path=/path/to/kresus.db
log=error
```

**Sources:** [config.example.ini:201-232](), [config.example.ini:226-232](), [config.example.ini:234-270]()

## Environment Variable Override

All configuration options can be overridden using environment variables with the `KRESUS_` prefix:

| Config Option | Environment Variable |
|---------------|---------------------|
| `datadir` | `KRESUS_DIR` |
| `port` | `PORT` |
| `host` | `HOST` |
| `db.type` | `KRESUS_DB_TYPE` |
| `db.host` | `KRESUS_DB_HOST` |
| `woob.srcdir` | `KRESUS_WOOB_DIR` |

**Sources:** [config.example.ini:11](), [config.example.ini:30](), [config.example.ini:37](), [config.example.ini:210]()

## Starting Kresus

### Basic Server Start

```bash
./bin/kresus.js --config /path/to/config.ini
```

### With Environment Variables

```bash
export KRESUS_DB_TYPE=postgres
export KRESUS_DB_HOST=localhost
export PORT=9876
./bin/kresus.js
```

### Development Mode

```bash
export NODE_ENV=development
./bin/kresus.js --config config.ini
```

**Sources:** [bin/kresus.js:170-178](), [bin/kresus.js:218-223]()

## Verification and Next Steps

Once Kresus starts successfully:

1. **Access the web interface** at `http://localhost:9876` (or your configured host/port)
2. **Check the data directory** for proper file creation and permissions
3. **Verify database connectivity** through the web interface
4. **Configure bank connections** using the Woob integration

For detailed information about configuring bank integrations, see [Bank Integration](#4.6). For frontend usage and UI components, see [Frontend System](#5).

**Sources:** [bin/kresus.js:133-136]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/controllers/accesses.ts](server/controllers/accesses.ts)
- [server/controllers/accounts.ts](server/controllers/accounts.ts)
- [server/controllers/all.ts](server/controllers/all.ts)
- [server/controllers/budgets.ts](server/controllers/budgets.ts)
- [server/controllers/routes.ts](server/controllers/routes.ts)
- [server/lib/accounts-manager.ts](server/lib/accounts-manager.ts)
- [tests/fixtures/checking.ofx](tests/fixtures/checking.ofx)
- [tests/server/import.js](tests/server/import.js)

</details>



## Purpose and Scope

The Backend System encompasses the server-side architecture of Kresus, including the REST API layer, business logic, and external service integrations. This document covers the Node.js/Express server implementation that handles user requests, manages financial data, and coordinates with external banking providers.

For information about the data models and database schema, see [Data Models](#4.3). For details about client-side architecture and state management, see [Frontend System](#5).

## Architecture Overview

The backend is organized in a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "HTTP Layer"
        EXPRESS["Express Server"]
        ROUTES["routes.ts<br/>Route Definitions"]
    end
    
    subgraph "Controller Layer"
        ALL_CTRL["all.ts<br/>Data Import/Export"]
        ACCESS_CTRL["accesses.ts<br/>Bank Access Management"]
        ACCOUNT_CTRL["accounts.ts<br/>Account Operations"]
        BUDGET_CTRL["budgets.ts<br/>Budget Management"]
    end
    
    subgraph "Business Logic Layer"
        ACCOUNT_MGR["accounts-manager.ts<br/>AccountManager Class"]
        ASYNC_QUEUE["AsyncQueue<br/>Operation Serialization"]
        SESSION_MGR["SessionManager<br/>2FA Handling"]
    end
    
    subgraph "External Integration"
        WOOB_PROVIDER["getProvider()<br/>Bank Providers"]
        BANK_VENDORS["bank-vendors.ts<br/>Bank Metadata"]
    end
    
    subgraph "Data Layer"
        TYPEORM["TypeORM Models"]
        DATABASE[("Database")]
    end
    
    EXPRESS --> ROUTES
    ROUTES --> ALL_CTRL
    ROUTES --> ACCESS_CTRL
    ROUTES --> ACCOUNT_CTRL
    ROUTES --> BUDGET_CTRL
    
    ALL_CTRL --> TYPEORM
    ACCESS_CTRL --> ACCOUNT_MGR
    ACCOUNT_CTRL --> ACCOUNT_MGR
    
    ACCOUNT_MGR --> ASYNC_QUEUE
    ACCOUNT_MGR --> SESSION_MGR
    ACCOUNT_MGR --> WOOB_PROVIDER
    ACCOUNT_MGR --> BANK_VENDORS
    
    TYPEORM --> DATABASE
    WOOB_PROVIDER --> DATABASE
```

The system processes requests through a clear request-response pipeline where controllers validate input, delegate to business logic, and return formatted responses.

Sources: [server/controllers/routes.ts:1-243](), [server/lib/accounts-manager.ts:1-50](), [server/controllers/all.ts:1-100]()

## API Layer Architecture

The REST API is built using Express.js with a systematic approach to route definition and request handling:

```mermaid
graph LR
    subgraph "Route System"
        ROUTES_DEF["RoutesDescriptor<br/>routes.ts:49"]
        NAMESPACE["api namespace<br/>routes.ts:21"]
    end
    
    subgraph "Request Types"
        IDENT_REQ["IdentifiedRequest<br/>routes.ts:23"]
        PRELOAD_REQ["PreloadedRequest<br/>routes.ts:30"]
    end
    
    subgraph "Controllers"
        ACCESSES["accesses.ts<br/>Access CRUD"]
        ACCOUNTS["accounts.ts<br/>Account CRUD"]
        ALL["all.ts<br/>Data Operations"]
        BUDGETS["budgets.ts<br/>Budget Operations"]
    end
    
    ROUTES_DEF --> IDENT_REQ
    IDENT_REQ --> PRELOAD_REQ
    PRELOAD_REQ --> ACCESSES
    PRELOAD_REQ --> ACCOUNTS
    PRELOAD_REQ --> ALL
    PRELOAD_REQ --> BUDGETS
```

### Key API Endpoints

| Endpoint | Method | Controller Function | Purpose |
|----------|--------|-------------------|---------|
| `/api/all` | GET | `all.all` | Load all user data |
| `/api/all/export` | POST | `all.export_` | Export encrypted backup |
| `/api/accesses` | POST | `accesses.create` | Create bank access |
| `/api/accesses/poll` | GET | `accesses.poll` | Poll all accounts |
| `/api/accesses/:id/fetch/transactions` | POST | `accesses.fetchTransactions` | Fetch latest transactions |

The request handling follows a consistent pattern using `IdentifiedRequest` and `PreloadedRequest` interfaces that ensure user authentication and resource preloading.

Sources: [server/controllers/routes.ts:51-235](), [server/controllers/accesses.ts:19-37](), [server/controllers/all.ts:197-207]()

## Business Logic Layer

The core business logic is centralized in the `AccountManager` class, which coordinates all financial data operations:

```mermaid
graph TB
    subgraph "AccountManager Class"
        SYNC_ACCOUNTS["syncAccounts()<br/>accounts-manager.ts:496"]
        SYNC_TRANSACTIONS["syncTransactions()<br/>accounts-manager.ts:582"]
        RESYNC_BALANCE["resyncAccountBalance()<br/>accounts-manager.ts:455"]
    end
    
    subgraph "Supporting Components"
        ASYNC_QUEUE["AsyncQueue<br/>Operation Serialization"]
        GLOBAL_CONTEXT["GLOBAL_CONTEXT<br/>Session Management"]
        SESSION_MGR["SessionManager<br/>2FA Handling"]
    end
    
    subgraph "External Providers"
        POLL_ACCOUNTS["pollAccounts()<br/>accounts-manager.ts:183"]
        POLL_TRANSACTIONS["pollTransactions()<br/>accounts-manager.ts:389"]
        GET_PROVIDER["getProvider(access)"]
    end
    
    SYNC_ACCOUNTS --> ASYNC_QUEUE
    SYNC_TRANSACTIONS --> ASYNC_QUEUE
    RESYNC_BALANCE --> ASYNC_QUEUE
    
    SYNC_ACCOUNTS --> POLL_ACCOUNTS
    SYNC_TRANSACTIONS --> POLL_TRANSACTIONS
    
    POLL_ACCOUNTS --> GLOBAL_CONTEXT
    POLL_TRANSACTIONS --> GLOBAL_CONTEXT
    GLOBAL_CONTEXT --> SESSION_MGR
    
    POLL_ACCOUNTS --> GET_PROVIDER
    POLL_TRANSACTIONS --> GET_PROVIDER
```

### Account Synchronization Process

The `syncAccounts` method implements sophisticated account matching and merging logic:

1. **Poll External Accounts**: Fetches account data from bank providers
2. **Diff Analysis**: Uses `diffAccounts()` to identify new, existing, and orphaned accounts
3. **Perfect Matches**: Updates existing accounts with latest balances
4. **New Accounts**: Creates accounts for unknown provider accounts
5. **Orphan Handling**: Marks database accounts not found at provider as orphaned
6. **Auto-Merge**: Optionally merges duplicate candidates based on settings

Sources: [server/lib/accounts-manager.ts:496-580](), [server/lib/accounts-manager.ts:183-245]()

## Data Flow Architecture

Request processing follows a consistent pattern through the backend layers:

```mermaid
sequenceDiagram
    participant CLIENT as "Client Request"
    participant ROUTE as "routes.ts"
    participant CTRL as "Controller"
    participant MGR as "AccountManager"
    participant PROVIDER as "External Provider"
    participant DB as "Database"
    
    CLIENT->>ROUTE: "POST /api/accesses/:id/fetch/transactions"
    ROUTE->>CTRL: "accesses.fetchTransactions()"
    CTRL->>MGR: "syncTransactions(userId, access, ...)"
    MGR->>PROVIDER: "pollTransactions()"
    PROVIDER-->>MGR: "ProviderTransaction[]"
    MGR->>DB: "Transaction.bulkCreate()"
    DB-->>MGR: "Created transactions"
    MGR-->>CTRL: "AccountsAndTransactions"
    CTRL-->>ROUTE: "JSON response"
    ROUTE-->>CLIENT: "HTTP 200 + data"
    
    Note over MGR,PROVIDER: "Handles 2FA with UserActionResponse"
    Note over MGR,DB: "Applies deduplication and rule engine"
```

### Error Handling and Retries

The system implements robust error handling with automatic retries for transient failures:

- **Connection Errors**: Automatically retried up to `MAX_PROVIDER_RETRIES` times
- **User Actions**: 2FA requests return `UserActionResponse` objects
- **Status Tracking**: Provider fetch status stored in `Access.fetchStatus`

Sources: [server/lib/accounts-manager.ts:146-179](), [server/controllers/accesses.ts:232-305]()

## Data Import/Export System

The `all.ts` controller provides comprehensive data management capabilities:

```mermaid
graph TB
    subgraph "Export System"
        GET_ALL_DATA["getAllData()<br/>all.ts:110"]
        EXPORT_FUNC["export_()<br/>all.ts:251"]
        ENCRYPT_DATA["encryptData()<br/>all.ts:212"]
    end
    
    subgraph "Import System"
        IMPORT_DATA["importData()<br/>all.ts:363"]
        APPLY_RENAMINGS["applyRenamings()<br/>all.ts:302"]
        PARSE_DATE["parseDate()<br/>all.ts:320"]
    end
    
    subgraph "Data Types"
        ALL_DATA["AllData interface<br/>all.ts:70"]
        ACCESS_REMAP["AccessRemapping<br/>all.ts:345"]
        STARTUP_TASKS["STARTUP_TASKS<br/>all.ts:92"]
    end
    
    GET_ALL_DATA --> ALL_DATA
    EXPORT_FUNC --> GET_ALL_DATA
    EXPORT_FUNC --> ENCRYPT_DATA
    
    IMPORT_DATA --> APPLY_RENAMINGS
    IMPORT_DATA --> PARSE_DATE
    IMPORT_DATA --> ACCESS_REMAP
    IMPORT_DATA --> STARTUP_TASKS
```

### Import Processing Pipeline

The import system handles complex data migration scenarios:

1. **Schema Migration**: Applies field renamings for backward compatibility
2. **Access Matching**: Matches imported accesses against existing credentials
3. **Account Deduplication**: Uses `diffAccount()` to identify duplicate accounts
4. **Transaction Processing**: Implements sophisticated duplicate detection
5. **Relationship Mapping**: Maintains referential integrity during ID remapping

Sources: [server/controllers/all.ts:363-468](), [server/controllers/all.ts:302-318](), [server/controllers/all.ts:110-195]()

## External Provider Integration

The backend integrates with external banking services through a provider abstraction:

```mermaid
graph LR
    subgraph "Provider Interface"
        GET_PROVIDER["getProvider(access)"]
        FETCH_ACCOUNTS["fetchAccounts()"]
        FETCH_TRANSACTIONS["fetchTransactions()"]
    end
    
    subgraph "Provider Types"
        WOOB_PROVIDER["Woob Provider"]
        MANUAL_PROVIDER["Manual Provider"]
        OFX_PROVIDER["OFX Provider"]
    end
    
    subgraph "Data Normalization"
        NORMALIZE_ACCOUNT["normalizeAccount()<br/>accounts-manager.ts:80"]
        NORMALIZE_TRANSACTION["normalizeTransaction()<br/>accounts-manager.ts:315"]
    end
    
    GET_PROVIDER --> WOOB_PROVIDER
    GET_PROVIDER --> MANUAL_PROVIDER
    GET_PROVIDER --> OFX_PROVIDER
    
    FETCH_ACCOUNTS --> NORMALIZE_ACCOUNT
    FETCH_TRANSACTIONS --> NORMALIZE_TRANSACTION
```

### Provider Response Handling

Providers return either data values or user action requests for 2FA scenarios:

- **Value Response**: `{ kind: 'value', value: T[] }`
- **User Action Response**: `{ kind: 'user_action', ...actionData }`

The system gracefully handles both response types, storing session state for multi-step authentication flows.

Sources: [server/lib/accounts-manager.ts:76-106](), [server/lib/accounts-manager.ts:315-387](), [server/controllers/accesses.ts:87-92]()

---

# Page: API Controllers

# API Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/controllers/accesses.ts](server/controllers/accesses.ts)
- [server/controllers/accounts.ts](server/controllers/accounts.ts)
- [server/controllers/all.ts](server/controllers/all.ts)
- [server/controllers/budgets.ts](server/controllers/budgets.ts)
- [server/controllers/routes.ts](server/controllers/routes.ts)
- [server/lib/accounts-manager.ts](server/lib/accounts-manager.ts)
- [tests/fixtures/checking.ofx](tests/fixtures/checking.ofx)
- [tests/server/import.js](tests/server/import.js)

</details>



The API Controllers layer provides REST endpoints for Kresus's financial data management operations. This layer acts as the interface between the client application and the server's business logic, handling HTTP requests, input validation, authentication, and response formatting.

For information about the underlying business logic that these controllers orchestrate, see [Account Management](#4.2). For details about the data models these controllers operate on, see [Data Models](#4.3).

## Architecture Overview

The API controllers follow a standardized REST architecture with clear separation of concerns. Each controller module handles a specific domain of functionality and delegates business logic to dedicated manager classes.

### Controller Request Flow

```mermaid
sequenceDiagram
    participant C as "Client"
    participant R as "Router"
    participant CTRL as "Controller"
    participant MGR as "Business Manager"
    participant DB as "Database"
    
    C->>R: "HTTP Request"
    R->>R: "Route Matching"
    R->>CTRL: "preload*()" 
    CTRL->>DB: "Load Entity"
    DB-->>CTRL: "Entity Data"
    CTRL->>R: "Call next()"
    R->>CTRL: "handler(req, res)"
    CTRL->>CTRL: "Validate Input"
    CTRL->>MGR: "Business Logic Call"
    MGR->>DB: "Data Operations"
    DB-->>MGR: "Results"
    MGR-->>CTRL: "Response Data"
    CTRL->>C: "JSON Response"
```

Sources: [server/controllers/routes.ts:36-49](), [server/controllers/accesses.ts:20-37](), [server/controllers/accounts.ts:16-38]()

### Core Controller Structure

```mermaid
graph TD
    routes.ts["routes.ts<br/>Route Definitions"] --> all.ts["all.ts<br/>Global Data Operations"]
    routes.ts --> accesses.ts["accesses.ts<br/>Bank Access Management"]
    routes.ts --> accounts.ts["accounts.ts<br/>Account Operations"]
    routes.ts --> transactions.ts["transactions.ts<br/>Transaction Management"]
    routes.ts --> budgets.ts["budgets.ts<br/>Budget Operations"]
    routes.ts --> categories.ts["categories.ts<br/>Category Management"]
    routes.ts --> alerts.ts["alerts.ts<br/>Alert Management"]
    routes.ts --> settings.ts["settings.ts<br/>Settings Management"]
    routes.ts --> rules.ts["rules.ts<br/>Transaction Rules"]
    
    all.ts --> accounts-manager["accounts-manager.ts<br/>Business Logic"]
    accesses.ts --> accounts-manager
    accounts.ts --> accounts-manager
    
    all.ts --> models["TypeORM Models"]
    accesses.ts --> models
    accounts.ts --> models
```

Sources: [server/controllers/routes.ts:51-235](), [server/controllers/all.ts:1-50](), [server/controllers/accesses.ts:1-20]()

## Route Structure and HTTP Methods

The API uses a REST-compliant structure with standardized HTTP methods and consistent URL patterns.

| Route Pattern | Controller | Methods | Purpose |
|---------------|------------|---------|---------|
| `/api/all/` | `all.ts` | GET, POST | Retrieve all user data, import data |
| `/api/all/export` | `all.ts` | POST | Export user data |
| `/api/accesses` | `accesses.ts` | POST | Create new bank access |
| `/api/accesses/:accessId` | `accesses.ts` | PUT, DELETE | Update/delete access |
| `/api/accesses/:accessId/fetch/accounts` | `accesses.ts` | POST, PUT | Fetch accounts and transactions |
| `/api/accounts/:accountId` | `accounts.ts` | PUT, DELETE | Update/delete account |
| `/api/transactions/:transactionId` | `transactions.ts` | PUT, DELETE | Update/delete transaction |
| `/api/budgets/:viewId/:year/:month` | `budgets.ts` | GET | Get budgets by timeframe |

Sources: [server/controllers/routes.ts:52-235]()

### Request Types and Preloading

The system uses two main request interface types:

```typescript
interface IdentifiedRequest<T> extends express.Request {
    user: { id: number };
    preloaded?: { [key: string]: T };
}

interface PreloadedRequest<T> extends IdentifiedRequest<T> {
    preloaded: { [key: string]: T };
}
```

Many routes use parameter-based preloading to load entities before the main handler executes:

```mermaid
graph LR
    Request["HTTP Request"] --> param["preload*(req, res, next, id)"]
    param --> validate["Validate Entity Exists"]
    validate --> attach["Attach to req.preloaded"]
    attach --> handler["Main Handler Function"]
```

Sources: [server/controllers/routes.ts:23-34](), [server/controllers/accesses.ts:20-37](), [server/controllers/accounts.ts:16-38]()

## Core Controllers

### All Controller - Global Data Operations

The `all.ts` controller handles system-wide data operations including data export, import, and initial application loading.

#### Key Functions

| Function | Purpose | Response |
|----------|---------|----------|
| `all()` | Load all user data for application initialization | Complete user dataset |
| `export_()` | Export user data with optional encryption | JSON or encrypted blob |
| `importData()` | Import data from JSON with conflict resolution | Import statistics |
| `importOFX()` | Import OFX bank statement files | Created transactions |

#### Data Export/Import Flow

```mermaid
flowchart TD
    start["Export Request"] --> encrypt{"Encryption<br/>Requested?"}
    encrypt -->|Yes| validate["Validate Passphrase<br/>Strength"]
    encrypt -->|No| getData["getAllData()"]
    validate --> salt{"Salt<br/>Available?"}
    salt -->|No| error["KError: No Salt"]
    salt -->|Yes| getData
    getData --> clean["cleanData()"]
    clean --> encryptData{"Encrypt?"}
    encryptData -->|Yes| encrypted["encryptData()<br/>AES-256-CTR"]
    encryptData -->|No| plain["Plain JSON"]
    encrypted --> response["Base64 Response"]
    plain --> response
```

The import process includes sophisticated conflict resolution:

```mermaid
flowchart TD
    import["Import Request"] --> parse["Parse JSON Data"]
    parse --> accesses["Import Accesses<br/>Match by credentials"]
    accesses --> accounts["Import Accounts<br/>diffAccounts()"]
    accounts --> categories["Import Categories<br/>Match by label"]
    categories --> transactions["Import Transactions<br/>diffTransactions()"]
    transactions --> rules["Import Transaction Rules<br/>Deduplicate by hash"]
    rules --> settings["Import Settings<br/>Update existing"]
```

Sources: [server/controllers/all.ts:197-207](), [server/controllers/all.ts:251-298](), [server/controllers/all.ts:363-468](), [server/controllers/all.ts:705-815]()

### Access Controller - Bank Connection Management

The `accesses.ts` controller manages bank access credentials and orchestrates account/transaction synchronization.

#### Bank Access Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Creating: "POST /api/accesses"
    Creating --> UserAction: "2FA Required"
    Creating --> Active: "Success"
    UserAction --> Active: "Complete 2FA"
    UserAction --> Failed: "Timeout/Error"
    Active --> Polling: "Sync Accounts/Transactions"
    Polling --> Active: "Success"
    Polling --> Error: "Provider Error"
    Active --> Updating: "PUT /api/accesses/:id"
    Updating --> Active: "Success"
    Active --> Deleting: "DELETE /api/accesses/:id"
    Deleting --> [*]: "Cleanup Complete"
    Failed --> [*]: "Cleanup Incomplete Access"
```

#### Key Operations

| Function | Purpose | Business Logic |
|----------|---------|----------------|
| `create()` | Create new bank access with 2FA support | `accounts-manager.syncAccounts()` |
| `fetchAccountsAndTransactions()` | Full sync of accounts and transactions | `accounts-manager.syncAccounts()` + `syncTransactions()` |
| `fetchTransactions()` | Transaction-only sync with balance update | `accounts-manager.syncTransactions()` |
| `poll()` | Automated polling of all accesses | `fullPoll()` |
| `updateAndFetchAccounts()` | Update credentials and sync | Update + sync operations |

#### Two-Factor Authentication Handling

The system handles complex 2FA flows where bank providers require additional user input:

```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "Controller"
    participant AM as "AccountManager"
    participant P as "Provider"
    
    U->>C: "POST /api/accesses (credentials)"
    C->>AM: "syncAccounts()"
    AM->>P: "fetchAccounts()"
    P-->>AM: "UserActionResponse"
    AM-->>C: "user_action kind"
    C-->>U: "200 + UserActionResponse"
    
    U->>C: "POST /api/accesses (userActionFields)"
    C->>AM: "syncAccounts(userActionFields)"
    AM->>P: "fetchAccounts(userActionFields)"
    P-->>AM: "Account data"
    AM-->>C: "Success + accounts"
    C-->>U: "201 + account data"
```

Sources: [server/controllers/accesses.ts:93-205](), [server/controllers/accesses.ts:232-305](), [server/controllers/accesses.ts:324-338]()

### Account Controller - Individual Account Management

The `accounts.ts` controller handles operations on individual bank accounts including updates, deletion, and balance synchronization.

#### Account Operations

| Function | Purpose | Validation |
|----------|---------|------------|
| `update()` | Update account properties | `hasForbiddenField()` check |
| `destroy()` | Delete account and cleanup | Demo mode check |
| `resyncBalance()` | Refresh account balance | User action support |
| `mergeInto()` | Merge duplicate accounts | Same access validation |

#### Account Deletion Cascade

```mermaid
flowchart TD
    delete["DELETE /api/accounts/:id"] --> demo{"Demo Mode?"}
    demo -->|Yes| error["KError 400"]
    demo -->|No| destroy["destroyWithTransactions()"]
    destroy --> account["Delete Account"]
    account --> fixup["fixupDefaultAccount()"]
    fixup --> views["destroyViewsWithoutAccounts()"]
    views --> check{"Other Accounts<br/>in Access?"}
    check -->|No| access["Delete Access"]
    check -->|Yes| done["Complete"]
    access --> done
```

Sources: [server/controllers/accounts.ts:81-96](), [server/controllers/accounts.ts:122-135](), [server/controllers/accounts.ts:65-77]()

## Error Handling and Response Patterns

All controllers use consistent error handling patterns with the `asyncErr` helper function:

```typescript
export async function controllerFunction(req: Request, res: Response) {
    try {
        // Controller logic
        res.status(200).json(result);
    } catch (err) {
        asyncErr(res, err, 'when performing operation');
    }
}
```

### Response Status Codes

| Status Code | Usage | Example Operations |
|-------------|-------|-------------------|
| 200 | Success with data | GET operations, successful updates |
| 201 | Created successfully | POST operations creating new entities |
| 204 | Success, no content | DELETE operations |
| 400 | Bad request/validation error | Invalid input parameters |
| 403 | Forbidden | Demo mode restrictions, disabled access |
| 404 | Entity not found | Invalid IDs in URL parameters |
| 500 | Server error | Provider errors, database failures |

Sources: [server/controllers/accesses.ts:59](), [server/controllers/accesses.ts:223](), [server/controllers/accounts.ts:115](), [server/helpers/index.ts:asyncErr]()

## Input Validation

Controllers use the shared validation system to ensure request data integrity:

```typescript
const error = hasForbiddenField(params, ['allowedField1', 'allowedField2']) ||
              hasMissingField(params, ['requiredField1', 'requiredField2']);
if (error) {
    throw new KError(`validation error: ${error}`, 400);
}
```

### User Action Fields Extraction

Many controllers support continuing operations after user action responses (like 2FA):

```typescript
export function extractUserActionFields(body: Record<string, string>) {
    const fields = (body.userActionFields || null) as Record<string, string> | null;
    delete body.userActionFields;
    return fields;
}
```

Sources: [server/controllers/accesses.ts:87-91](), [server/shared/validators.ts:hasForbiddenField](), [server/shared/validators.ts:hasMissingField]()

## Integration with Business Logic

Controllers maintain clean separation by delegating complex operations to business logic managers:

```mermaid
graph TB
    subgraph "Controller Layer"
        AC["accesses.ts"]
        ACC["accounts.ts"] 
        ALL["all.ts"]
    end
    
    subgraph "Business Logic"
        AM["accounts-manager.ts"]
        PM["poller.ts"]
        RM["rule-engine.ts"]
    end
    
    subgraph "Data Layer"
        M["TypeORM Models"]
        DB["Database"]
    end
    
    AC --> AM
    ACC --> AM
    ALL --> AM
    AM --> M
    M --> DB
    AC --> PM
    ALL --> RM
```

This architecture ensures controllers remain focused on HTTP concerns while complex business logic is properly encapsulated in dedicated manager classes.

Sources: [server/controllers/accesses.ts:5](), [server/lib/accounts-manager.ts:1-50](), [server/controllers/all.ts:5-20]()

---

# Page: Account Management

# Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shared/errors.json](shared/errors.json)

</details>



## Purpose and Scope

This document covers the core business logic for managing financial accounts in Kresus, including account synchronization, transaction polling, error handling, and integration with external bank providers through the Woob framework. The account management system serves as the bridge between the API layer and external financial institutions, handling the complex workflows required for automated data retrieval and user interaction management.

For information about the REST API endpoints that expose account management functionality, see [API Controllers](#4.1). For details about the data models used to persist account information, see [Data Models](#4.3). For specifics about bank provider integration and metadata, see [Bank Integration](#4.6).

## Core Account Management Architecture

The account management system is centered around the business logic layer that orchestrates communication between the application, external bank providers, and the database. The primary component is the accounts manager, which handles synchronization workflows and manages the complexities of bank authentication and data retrieval.

```mermaid
graph TB
    subgraph "API_Layer" ["API Layer"]
        ACCESS_CTRL["accesses.ts<br/>Access Controller"]
        ACCOUNT_CTRL["accounts.ts<br/>Account Controller"]
    end
    
    subgraph "Business_Logic" ["Business Logic Core"]
        ACC_MGR["accounts-manager.ts<br/>Core Account Manager"]
        WOOB_INT["Woob Integration<br/>Bank Communication"]
        ERROR_MGR["Error Handler<br/>User Action Management"]
    end
    
    subgraph "External_Services" ["External Services"]
        WOOB["Woob Framework<br/>Python Bank Modules"]
        BANK_APIS["Bank APIs<br/>Financial Institutions"]
    end
    
    subgraph "Data_Layer" ["Data Persistence"]
        ACCOUNT_ENTITY["Account Entity<br/>TypeORM Model"]
        TRANSACTION_ENTITY["Transaction Entity<br/>TypeORM Model"]
        ACCESS_ENTITY["Access Entity<br/>TypeORM Model"]
    end
    
    ACCESS_CTRL --> ACC_MGR
    ACCOUNT_CTRL --> ACC_MGR
    
    ACC_MGR --> WOOB_INT
    ACC_MGR --> ERROR_MGR
    ACC_MGR --> ACCOUNT_ENTITY
    ACC_MGR --> TRANSACTION_ENTITY
    ACC_MGR --> ACCESS_ENTITY
    
    WOOB_INT --> WOOB
    WOOB --> BANK_APIS
    
    ERROR_MGR --> ACCESS_CTRL
    ERROR_MGR --> ACCOUNT_CTRL
```

Sources: Architecture diagrams, [shared/errors.json:1-21]()

## Account Synchronization Process

The account synchronization process manages the complex workflow of connecting to external bank providers, handling authentication challenges, and updating local data. This process must handle various scenarios including two-factor authentication, expired credentials, and network connectivity issues.

```mermaid
sequenceDiagram
    participant API as "API Controller"
    participant MGR as "accounts-manager.ts"
    participant WOOB as "Woob Framework"
    participant BANK as "Bank API"
    participant DB as "Database"
    participant USER as "User Interface"
    
    API->>MGR: "syncAccounts(accessId)"
    MGR->>WOOB: "fetchAccountData(credentials)"
    WOOB->>BANK: "authenticate(username, password)"
    
    alt Authentication Success
        BANK-->>WOOB: "account_data"
        WOOB-->>MGR: "normalized_accounts"
        MGR->>DB: "updateAccounts(accounts)"
        MGR->>DB: "insertTransactions(transactions)"
        DB-->>MGR: "success"
        MGR-->>API: "sync_complete"
    else Requires 2FA
        BANK-->>WOOB: "WAIT_FOR_2FA"
        WOOB-->>MGR: "UserActionResponse"
        MGR-->>API: "WAIT_FOR_2FA error"
        API-->>USER: "show_2fa_modal"
        USER->>API: "submit_2fa_code"
        API->>MGR: "continueSync(userInput)"
        MGR->>WOOB: "submitUserAction(2fa_code)"
        WOOB->>BANK: "verify_2fa(code)"
    else Connection Error
        BANK-->>WOOB: "CONNECTION_ERROR"
        WOOB-->>MGR: "ConnectionException"
        MGR-->>API: "CONNECTION_ERROR"
    else Invalid Credentials
        BANK-->>WOOB: "INVALID_PASSWORD"
        WOOB-->>MGR: "AuthenticationException"
        MGR-->>API: "INVALID_PASSWORD"
    end
```

Sources: Architecture diagrams, [shared/errors.json:2-19]()

## Error Handling and User Interactions

The account management system implements comprehensive error handling to manage various failure scenarios that can occur during bank communication. Each error type requires specific handling and may trigger different user interaction workflows.

| Error Type | Code | Description | User Action Required |
|------------|------|-------------|---------------------|
| Two-Factor Authentication | `WAIT_FOR_2FA` | Bank requires additional authentication | User must provide 2FA code |
| Invalid Password | `INVALID_PASSWORD` | Credentials are incorrect or expired | User must update credentials |
| Action Needed | `ACTION_NEEDED` | Bank requires user action on their website | User must visit bank website |
| Browser Question | `BROWSER_QUESTION` | Interactive question from bank | User must respond to security question |
| Expired Password | `EXPIRED_PASSWORD` | Password needs to be changed | User must update password |
| Connection Error | `CONNECTION_ERROR` | Network or service unavailable | Automatic retry or user notification |
| No Accounts | `NO_ACCOUNTS` | No accounts found for this access | Configuration issue |
| Disabled Access | `DISABLED_ACCESS` | Access has been disabled | Administrative action required |

```mermaid
flowchart TD
    START["Start Account Sync"]
    CONNECT["Connect to Bank"]
    SUCCESS["Sync Complete"]
    
    ERROR_CHECK{"Check Error Type"}
    
    WAIT_2FA["WAIT_FOR_2FA<br/>Show 2FA Modal"]
    INVALID_PASS["INVALID_PASSWORD<br/>Request New Credentials"]
    ACTION_NEEDED["ACTION_NEEDED<br/>Direct to Bank Website"]
    BROWSER_Q["BROWSER_QUESTION<br/>Show Security Question"]
    CONNECTION_ERR["CONNECTION_ERROR<br/>Schedule Retry"]
    
    USER_INPUT["Collect User Input"]
    RETRY["Retry Connection"]
    
    START --> CONNECT
    CONNECT --> ERROR_CHECK
    
    ERROR_CHECK -->|"No Error"| SUCCESS
    ERROR_CHECK -->|"WAIT_FOR_2FA"| WAIT_2FA
    ERROR_CHECK -->|"INVALID_PASSWORD"| INVALID_PASS
    ERROR_CHECK -->|"ACTION_NEEDED"| ACTION_NEEDED
    ERROR_CHECK -->|"BROWSER_QUESTION"| BROWSER_Q
    ERROR_CHECK -->|"CONNECTION_ERROR"| CONNECTION_ERR
    
    WAIT_2FA --> USER_INPUT
    INVALID_PASS --> USER_INPUT
    BROWSER_Q --> USER_INPUT
    
    USER_INPUT --> RETRY
    RETRY --> ERROR_CHECK
    
    CONNECTION_ERR --> SUCCESS
    ACTION_NEEDED --> SUCCESS
```

Sources: [shared/errors.json:1-21]()

## Integration with External Services

The account management system relies heavily on the Woob framework for communication with external bank providers. This integration abstracts the complexity of individual bank APIs and provides a standardized interface for account and transaction data retrieval.

```mermaid
graph LR
    subgraph "Kresus_System" ["Kresus Account Management"]
        ACC_MGR["accounts-manager.ts<br/>Business Logic"]
        BANK_META["banks.json<br/>Bank Metadata"]
        ERROR_MAP["errors.json<br/>Error Mapping"]
    end
    
    subgraph "Woob_Framework" ["Woob Integration Layer"]
        WOOB_CORE["Woob Core<br/>Python Framework"]
        BANK_MODULES["Bank Modules<br/>Provider-Specific Logic"]
        NORMALIZATION["Data Normalization<br/>Standard Format"]
    end
    
    subgraph "External_Banks" ["Financial Institutions"]
        BANK_A["Bank A API<br/>REST/SOAP"]
        BANK_B["Bank B API<br/>Screen Scraping"]
        BANK_C["Bank C API<br/>Open Banking"]
    end
    
    ACC_MGR --> WOOB_CORE
    BANK_META --> WOOB_CORE
    ERROR_MAP --> ACC_MGR
    
    WOOB_CORE --> BANK_MODULES
    BANK_MODULES --> NORMALIZATION
    
    BANK_MODULES --> BANK_A
    BANK_MODULES --> BANK_B
    BANK_MODULES --> BANK_C
    
    NORMALIZATION --> ACC_MGR
```

Sources: Architecture diagrams, [shared/errors.json:1-21]()

The account management system handles the translation between Kresus's internal data models and the external Woob framework, managing error conditions and user interaction requirements that arise during the communication process. Error codes from `shared/errors.json` are used to standardize error handling across different bank providers and provide consistent user experiences regardless of the underlying bank API variations.

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/models/entities/access-fields.ts](server/models/entities/access-fields.ts)
- [server/models/entities/accesses.ts](server/models/entities/accesses.ts)
- [server/models/entities/accounts.ts](server/models/entities/accounts.ts)
- [server/models/entities/alerts.ts](server/models/entities/alerts.ts)
- [server/models/entities/budgets.ts](server/models/entities/budgets.ts)
- [server/models/entities/categories.ts](server/models/entities/categories.ts)
- [server/models/entities/settings.ts](server/models/entities/settings.ts)
- [server/models/entities/transactions.ts](server/models/entities/transactions.ts)
- [server/models/migrations/7.ts](server/models/migrations/7.ts)
- [tests/database/budgets.js](tests/database/budgets.js)

</details>



This document describes the TypeORM entities that form the core data model of the Kresus personal finance management system. These entities define the database schema for users, bank connections, accounts, transactions, and related financial data.

For information about database migrations and schema evolution, see [Database Schema](#4.4). For details about the ORM setup and repository patterns, see [Database Utilities](#4.5).

## Overview

The Kresus data model is built around a multi-tenant architecture where each `User` entity serves as the root for all financial data. The system maintains strict data isolation between users through foreign key relationships and user-scoped queries across all entities.

The core data flow follows this hierarchy: Users create bank Accesses (connections), which contain Accounts, which generate Transactions. Additional entities like Categories, Budgets, Alerts, and Settings provide classification, planning, and notification capabilities.

Sources: [server/models/entities/accounts.ts:49-54](), [server/models/entities/transactions.ts:44-49](), [server/models/entities/accesses.ts:33-38]()

## Entity Relationship Model

```mermaid
erDiagram
    User ||--o{ Access : "owns"
    User ||--o{ Account : "owns"
    User ||--o{ Transaction : "owns"
    User ||--o{ Category : "owns" 
    User ||--o{ Budget : "owns"
    User ||--o{ Alert : "owns"
    User ||--o{ Setting : "owns"
    User ||--o{ AccessField : "owns"
    
    Access ||--o{ Account : "contains"
    Access ||--o{ AccessField : "has"
    Account ||--o{ Transaction : "generates"
    Account ||--o{ Alert : "monitors"
    Category ||--o{ Transaction : "categorizes"
    Category ||--o{ Budget : "plans"
    View ||--o{ Budget : "scopes"
    
    User {
        int id PK
    }
    
    Access {
        int id PK
        int userId FK
        string vendorId
        string login
        string password
        string fetchStatus
        string customLabel
        string session
        boolean excludeFromPoll
    }
    
    Account {
        int id PK
        int userId FK
        int accessId FK
        string vendorAccountId
        string type
        datetime importDate
        numeric initialBalance
        datetime lastCheckDate
        string label
        string customLabel
        string iban
        string currency
        boolean excludeFromBalance
        numeric balance
        boolean isOrphan
        numeric gracePeriod
    }
    
    Transaction {
        int id PK
        int userId FK
        int accountId FK
        int categoryId FK
        string type
        string label
        string rawLabel
        string customLabel
        datetime date
        datetime importDate
        datetime budgetDate
        datetime debitDate
        numeric amount
        boolean createdByUser
        boolean isUserDefinedType
        boolean isRecurrentTransaction
    }
    
    Category {
        int id PK
        int userId FK
        string label
        string color
    }
    
    Budget {
        int id PK
        int userId FK
        int viewId FK
        int categoryId FK
        numeric threshold
        int year
        int month
    }
    
    Alert {
        int id PK
        int userId FK
        int accountId FK
        string type
        string frequency
        numeric limit
        string order
        datetime lastTriggeredDate
    }
    
    AccessField {
        int id PK
        int userId FK
        int accessId FK
        string name
        string value
    }
    
    Setting {
        int id PK
        int userId FK
        string key
        string value
    }
```

Sources: [server/models/entities/accounts.ts:31-250](), [server/models/entities/transactions.ts:26-266](), [server/models/entities/accesses.ts:19-182]()

## Core Financial Entities

### Access Entity

The `Access` entity represents connections to external banking providers through the Woob framework. Each access contains authentication credentials and maintains session state for bank communication.

| Field | Type | Purpose |
|-------|------|---------|
| `vendorId` | string | External bank provider UUID identifier |
| `login` | string | User's bank login credentials |
| `password` | string | Encrypted bank password (nullable) |
| `fetchStatus` | string | Status of last sync attempt |
| `session` | string | Serialized session data for bank communication |
| `excludeFromPoll` | boolean | Skip automatic polling if requires interaction |

Key methods include `canBePolled()` for determining sync eligibility and `getLabel()` for display purposes.

Sources: [server/models/entities/accesses.ts:40-69](), [server/models/entities/accesses.ts:90-103]()

### Account Entity  

The `Account` entity represents individual bank accounts within an access. Accounts track balances, metadata, and serve as containers for transactions.

| Field | Type | Purpose |
|-------|------|---------|
| `vendorAccountId` | string | Bank-provided account identifier |
| `type` | string | Account type or `UNKNOWN_ACCOUNT_TYPE` |
| `initialBalance` | number | Balance at import time |
| `balance` | number | Current computed balance |
| `currency` | string | Account currency code |
| `iban` | string | International bank account number |
| `excludeFromBalance` | boolean | Exclude from access balance calculations |
| `gracePeriod` | number | Days to wait before importing recent transactions |

The entity provides balance computation methods `computeBalance()` and `computeOutstandingSum()` for financial calculations.

Sources: [server/models/entities/accounts.ts:64-118](), [server/models/entities/accounts.ts:122-152]()

### Transaction Entity

The `Transaction` entity represents individual financial transactions with comprehensive metadata for categorization and analysis.

| Field | Type | Purpose |
|-------|------|---------|
| `amount` | number | Transaction amount (negative for debits) |
| `label` | string | Short transaction description |
| `rawLabel` | string | Original bank-provided description |
| `customLabel` | string | User-defined description override |
| `date` | Date | Transaction processing date |
| `debitDate` | Date | Actual debit/credit date |
| `budgetDate` | Date | Date for budget calculations |
| `type` | string | Transaction type or `UNKNOWN_TRANSACTION_TYPE` |
| `createdByUser` | boolean | Manual vs. imported transaction |
| `isRecurrentTransaction` | boolean | Created by recurring transaction system |

Sources: [server/models/entities/transactions.ts:75-127]()

## Classification and Planning Entities

### Category Entity

Categories provide transaction classification with visual coding through color assignments.

```mermaid
graph TD
    Transaction["Transaction Entity"] --> Category["Category Entity"]
    Category --> Budget["Budget Entity"]
    Category --> CategoryProperties["Category Properties"]
    
    CategoryProperties --> Label["label: string"]
    CategoryProperties --> Color["color: string (hex RGB)"]
    
    Budget --> BudgetThreshold["threshold: number"]
    Budget --> BudgetPeriod["year/month: int"]
```

Sources: [server/models/entities/categories.ts:29-35]()

### Budget Entity

The `Budget` entity enables financial planning by setting spending thresholds per category and time period. A unique constraint prevents duplicate budgets for the same category/period combination.

| Field | Type | Purpose |
|-------|------|---------|
| `categoryId` | number | Target category for budget |
| `viewId` | number | Account view scope |
| `threshold` | number | Spending limit amount |
| `year` | number | Budget year |
| `month` | number | Budget month (1-12) |

The unique constraint `['userId', 'viewId', 'year', 'month', 'categoryId']` ensures one budget per category per month.

Sources: [server/models/entities/budgets.ts:20-67](), [server/models/migrations/7.ts:9-32]()

## Notification and Configuration Entities

### Alert Entity

Alerts provide automated monitoring of account balances and transaction patterns with configurable thresholds and frequencies.

| Alert Type | Fields Used | Purpose |
|------------|-------------|---------|
| `balance` | `limit`, `order` | Monitor account balance thresholds |
| `transaction` | `limit`, `order` | Detect transactions above/below amounts |
| `report` | `frequency` | Periodic account summaries |

Methods `testBalance()` and `testTransaction()` evaluate trigger conditions, while formatting methods generate localized notification messages.

Sources: [server/models/entities/alerts.ts:38-56](), [server/models/entities/alerts.ts:60-81]()

### Setting Entity

The `Setting` entity manages user preferences and configuration through key-value pairs. It integrates with a default settings system and provides type-safe accessors.

Key methods include:
- `findOrCreateDefault()` - Gets setting with fallback to defaults
- `findOrCreateDefaultBooleanValue()` - Type-safe boolean settings
- `updateByKey()` - Updates setting values

Sources: [server/models/entities/settings.ts:36-40](), [server/models/entities/settings.ts:110-128]()

## Repository Pattern Implementation

All entities follow a consistent repository pattern with static methods for database operations:

```mermaid
graph LR
    Entity["Entity Class"] --> StaticRepo["Static Repository Pattern"]
    StaticRepo --> CRUD["CRUD Operations"]
    StaticRepo --> Query["Specialized Queries"]
    
    CRUD --> Create["create()"]
    CRUD --> Find["find() / all()"]
    CRUD --> Update["update()"]
    CRUD --> Destroy["destroy()"]
    
    Query --> ByUser["User-scoped queries"]
    Query --> ByRelation["Relationship queries"]
    Query --> Business["Business logic queries"]
```

Each entity implements user-scoped operations ensuring data isolation, with methods like `Account.byAccess()`, `Transaction.byAccount()`, and `Budget.byCategory()` providing relationship-based queries.

Sources: [server/models/entities/accounts.ts:183-249](), [server/models/entities/transactions.ts:185-254](), [server/models/entities/budgets.ts:88-187]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/client/banks-store.js](tests/client/banks-store.js)

</details>



This document explains the database schema structure, migration system, and client-side data store management in Kresus. It covers how financial data is organized in the database, how schema changes are managed over time, and how this data is synchronized with the client-side Redux store.

For information about TypeORM entities and data models, see [Data Models](#4.3). For database utilities and ORM configuration, see [Database Utilities](#4.5). For client-side state management details, see [State Management](#5.1).

## Database Schema Overview

Kresus uses a relational database schema with the following core entities that represent financial data:

### Core Entity Relationships

```mermaid
erDiagram
    Access ||--o{ Account : "contains"
    Account ||--o{ Transaction : "has"
    User ||--o{ Access : "owns"
    Category ||--o{ Transaction : "categorizes"
    Budget ||--o{ Category : "tracks"
    
    Access {
        int id PK
        string vendorId
        boolean enabled
        string login
        string label
        json customFields
        boolean excludeFromPoll
    }
    
    Account {
        int id PK
        int accessId FK
        string vendorAccountId
        datetime lastCheckDate
        decimal initialBalance
        decimal balance
        string label
    }
    
    Transaction {
        int id PK
        int accountId FK
        decimal amount
        string type
        string rawLabel
        string label
        datetime date
        int categoryId FK
    }
    
    User {
        int id PK
        string login
        string password
    }
    
    Category {
        int id PK
        string label
        string color
    }
    
    Budget {
        int id PK
        int categoryId FK
        decimal amount
        datetime year
        datetime month
    }
```

Sources: [tests/client/banks-store.js:44-92]()

### Entity Properties and Constraints

The database schema enforces several key constraints and relationships:

| Entity | Key Properties | Constraints |
|--------|---------------|-------------|
| `Access` | `vendorId`, `login`, `customFields` | Unique per user, references bank provider |
| `Account` | `vendorAccountId`, `initialBalance`, `balance` | Must belong to an Access |
| `Transaction` | `amount`, `date`, `rawLabel`, `label` | Must belong to an Account |
| `Category` | `label`, `color` | User-defined transaction categorization |
| `Budget` | `amount`, `year`, `month` | Monthly budget tracking per category |

## Client-Side Store Structure

The client-side Redux store mirrors the database structure but uses a normalized format for efficient access:

### Store Schema Structure

```mermaid
graph TB
    subgraph "BanksStore State"
        accessIds["accessIds: number[]"]
        accessMap["accessMap: Map&lt;id, Access&gt;"]
        accountMap["accountMap: Map&lt;id, Account&gt;"]
        transactionMap["transactionMap: Map&lt;id, Transaction&gt;"]
        banks["banks: BankMetadata[]"]
        defaultCurrency["defaultCurrency: string"]
        defaultAccountId["defaultAccountId: number | null"]
        alerts["alerts: Alert[]"]
    end
    
    subgraph "Access Entity"
        accessFields["id: number<br/>vendorId: string<br/>enabled: boolean<br/>login: string<br/>label: string<br/>customFields: CustomField[]<br/>excludeFromPoll: boolean<br/>accountIds: number[]"]
    end
    
    subgraph "Account Entity"
        accountFields["id: number<br/>accessId: number<br/>vendorAccountId: string<br/>lastCheckDate: Date<br/>initialBalance: number<br/>balance: number<br/>label: string<br/>transactionIds: number[]"]
    end
    
    subgraph "Transaction Entity"
        transactionFields["id: number<br/>accountId: number<br/>amount: number<br/>type: string<br/>rawLabel: string<br/>label: string<br/>date: Date"]
    end
    
    accessMap --> accessFields
    accountMap --> accountFields
    transactionMap --> transactionFields
```

Sources: [tests/client/banks-store.js:33-42](), [tests/client/banks-store.js:107-124]()

### Store Data Access Patterns

The client-side store provides selector functions for efficient data access:

| Selector Function | Purpose | Implementation |
|------------------|---------|----------------|
| `accessById(state, id)` | Retrieve access by ID | Direct map lookup |
| `accountById(state, id)` | Retrieve account by ID | Direct map lookup |
| `transactionById(state, id)` | Retrieve transaction by ID | Direct map lookup |
| `getAccessIds(state)` | Get all access IDs | Return accessIds array |
| `transactionIdsByAccountId(state, accountId)` | Get transaction IDs for account | Account transactionIds property |

## Data Relationships and Integrity

### Hierarchical Data Structure

```mermaid
graph TD
    User["User"] --> Access1["Access (Bank 1)"]
    User --> Access2["Access (Bank 2)"]
    
    Access1 --> Account1["Account 1.1"]
    Access1 --> Account2["Account 1.2"]
    Access2 --> Account3["Account 2.1"]
    
    Account1 --> Txn1["Transaction 1.1.1"]
    Account1 --> Txn2["Transaction 1.1.2"]
    Account2 --> Txn3["Transaction 1.2.1"]
    Account3 --> Txn4["Transaction 2.1.1"]
    
    Txn1 --> Cat1["Category: Food"]
    Txn2 --> Cat2["Category: Transport"]
    Txn3 --> Cat1
    Txn4 --> Cat3["Category: Entertainment"]
```

Sources: [tests/client/banks-store.js:254-275](), [tests/client/banks-store.js:300-314]()

### Store Mutation Operations

The client-side store supports atomic operations for maintaining data consistency:

| Operation | Scope | Side Effects |
|-----------|-------|-------------|
| `addAccesses()` | Creates new bank connections | Initializes empty accountIds array |
| `removeAccess()` | Deletes bank connection | Cascades to delete all accounts and transactions |
| `addAccounts()` | Creates/updates accounts | Updates parent access accountIds, adds transaction data |
| `removeAccount()` | Deletes account | Removes from access accountIds, deletes all transactions |
| `addTransactions()` | Creates transactions | Updates account transactionIds array |
| `removeTransaction()` | Deletes transaction | Removes from account transactionIds |

Sources: [tests/client/banks-store.js:25-31](), [tests/client/banks-store.js:318-379]()

## Schema Migration and Evolution

### Migration Strategy

The database schema evolves through TypeORM migrations that handle:

- **Schema Changes**: Adding/removing columns, indexes, and constraints
- **Data Transformations**: Converting existing data to new formats
- **Relationship Updates**: Modifying foreign key constraints and relationships

### Client-Store Synchronization

Data flows from the database to the client store through a structured process:

```mermaid
sequenceDiagram
    participant DB as "Database (TypeORM)"
    participant API as "API Controllers"
    participant Store as "Redux Store"
    participant UI as "UI Components"
    
    DB->>API: "Query entities via repositories"
    API->>API: "Transform to JSON format"
    API->>Store: "Dispatch action with data"
    Store->>Store: "Normalize into maps (accessMap, accountMap, etc.)"
    Store->>UI: "Provide data via selectors"
    
    Note over Store: "Store maintains referential integrity<br/>through ID-based relationships"
    
    UI->>Store: "Dispatch mutation action"
    Store->>API: "HTTP request to update"
    API->>DB: "Update via TypeORM entities"
    DB-->>API: "Confirmation"
    API-->>Store: "Updated data response"
    Store-->>UI: "State update triggers re-render"
```

Sources: [tests/client/banks-store.js:17-23](), [tests/client/banks-store.js:126-141]()

### Data Consistency Rules

The store enforces several consistency rules during mutations:

1. **Cascade Deletions**: Removing an access deletes all associated accounts and transactions
2. **Reference Integrity**: Account creation requires valid access ID
3. **Balance Preservation**: Adding/removing transactions doesn't automatically update account balances
4. **ID Uniqueness**: Each entity maintains unique IDs within its collection

Sources: [tests/client/banks-store.js:333-338](), [tests/client/banks-store.js:363-379]()

---

# Page: Database Utilities

# Database Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/models/entities/transaction-rule.ts](server/models/entities/transaction-rule.ts)
- [server/models/entities/users.ts](server/models/entities/users.ts)
- [server/models/entities/view-accounts.ts](server/models/entities/view-accounts.ts)
- [server/models/entities/views.ts](server/models/entities/views.ts)
- [server/models/helpers.ts](server/models/helpers.ts)
- [server/models/index.ts](server/models/index.ts)
- [server/models/migrations/23.ts](server/models/migrations/23.ts)
- [server/models/subscribers/accounts-subscriber.ts](server/models/subscribers/accounts-subscriber.ts)
- [tests/database/views.js](tests/database/views.js)

</details>



## Purpose and Scope

This document covers the database utilities layer that provides ORM setup, repository patterns, data source configuration, and database helper functions. These utilities handle database abstraction, performance optimizations, and cross-database compatibility for the Kresus backend system.

For information about the actual data models and entities, see [Data Models](#4.3). For database schema and migrations, see [Database Schema](#4.4).

## ORM Configuration and Data Source Setup

The database utilities provide a centralized configuration system that supports multiple database types including SQLite, PostgreSQL, MySQL, and MariaDB.

### Database Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        makeOrmConfig["makeOrmConfig()"]
        processKresus["process.kresus.*"]
        dbTypes["Database Types:<br/>sqlite | postgres | mysql | mariadb"]
    end
    
    subgraph "ORM Setup Layer"
        setupOrm["setupOrm()"]
        dataSource["DataSource"]
        migrationConfig["Migration Config"]
        entityConfig["Entity Config"]
    end
    
    subgraph "Access Layer"
        getRepository["getRepository()"]
        getManager["getManager()"]
        initModels["initModels()"]
    end
    
    subgraph "Database Systems"
        sqlite["SQLite Database"]
        postgres["PostgreSQL Database"] 
        mysql["MySQL/MariaDB Database"]
    end
    
    processKresus --> makeOrmConfig
    dbTypes --> makeOrmConfig
    makeOrmConfig --> setupOrm
    setupOrm --> dataSource
    setupOrm --> migrationConfig
    setupOrm --> entityConfig
    
    dataSource --> getRepository
    dataSource --> getManager
    setupOrm --> initModels
    
    dataSource --> sqlite
    dataSource --> postgres
    dataSource --> mysql
```

Sources: [server/models/index.ts:50-93](), [server/models/index.ts:95-121]()

The `makeOrmConfig()` function creates database-specific configurations by reading from `process.kresus` environment variables. It handles connection parameters differently for file-based databases (SQLite) versus network databases (PostgreSQL, MySQL, MariaDB).

### Data Source Initialization

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Setup as "setupOrm()"
    participant DS as "DataSource"
    participant DB as "Database"
    participant UM as "User Management"
    
    App->>Setup: Initialize ORM
    Setup->>DS: new DataSource(config)
    Setup->>DS: initialize()
    DS->>DB: Connect & run migrations
    DB-->>DS: Connection established
    DS-->>Setup: Ready
    Setup-->>App: DataSource instance
    
    App->>UM: initModels()
    UM->>DB: Check/create default user
    UM-->>App: User ID set in process.kresus
```

Sources: [server/models/index.ts:95-121](), [server/models/index.ts:137-171]()

The `setupOrm()` function configures automatic migration execution, entity discovery, and transaction modes. The `initModels()` function handles user management setup, either using a provided user ID or creating a default administrative user.

## Repository Pattern Implementation

Each entity in Kresus implements a consistent repository pattern using TypeORM repositories with static method wrappers.

### Repository Pattern Architecture

```mermaid
graph TB
    subgraph "Entity Layer"
        User["User Entity"]
        Account["Account Entity"] 
        Transaction["Transaction Entity"]
        View["View Entity"]
    end
    
    subgraph "Repository Layer"
        UserRepo["User.REPO<br/>Repository&lt;User&gt;"]
        AccountRepo["Account.REPO<br/>Repository&lt;Account&gt;"]
        TransactionRepo["Transaction.REPO<br/>Repository&lt;Transaction&gt;"]
        ViewRepo["View.REPO<br/>Repository&lt;View&gt;"]
    end
    
    subgraph "Static Methods"
        UserMethods["User.create()<br/>User.find()<br/>User.all()<br/>User.destroy()"]
        AccountMethods["Account.create()<br/>Account.find()<br/>Account.all()<br/>Account.destroy()"]
        ViewMethods["View.create()<br/>View.find()<br/>View.all()<br/>View.destroy()"]
    end
    
    subgraph "Database Access"
        getRepository["getRepository()"]
        TypeORM["TypeORM DataSource"]
    end
    
    User --> UserRepo
    Account --> AccountRepo
    Transaction --> TransactionRepo
    View --> ViewRepo
    
    UserRepo --> UserMethods
    AccountRepo --> AccountMethods
    ViewRepo --> ViewMethods
    
    UserRepo --> getRepository
    AccountRepo --> getRepository
    ViewRepo --> getRepository
    
    getRepository --> TypeORM
```

Sources: [server/models/entities/users.ts:7-14](), [server/models/entities/views.ts:21-28](), [server/models/index.ts:123-128]()

Each entity maintains a static `REPO` field that lazily initializes a TypeORM repository through the `getRepository()` function. The repository is then accessed through a private static `repo()` method.

### Common Repository Operations

The entities implement standard CRUD operations with consistent method signatures:

| Operation | Method Signature | Purpose |
|-----------|------------------|---------|
| Create | `static async create(userId: number, attributes: Partial<Entity>)` | Insert new entity |
| Find | `static async find(userId: number, entityId: number)` | Find single entity |
| Exists | `static async exists(userId: number, entityId: number)` | Check existence |
| All | `static async all(userId: number)` | Find all entities for user |
| Destroy | `static async destroy(userId: number, entityId: number)` | Delete entity |
| Update | `static async update(userId: number, entityId: number, fields: Partial<Entity>)` | Update entity |

Sources: [server/models/entities/users.ts:29-48](), [server/models/entities/views.ts:60-152](), [server/models/entities/transaction-rule.ts:71-139]()

## Database Helper Functions

The helper functions provide database abstraction, performance optimizations, and utility functions for migrations and data operations.

### Bulk Operations and Performance Optimization

```mermaid
graph LR
    subgraph "Bulk Operations"
        bulkInsert["bulkInsert()"]
        bulkDelete["bulkDelete()"]
        batchSplitting["Batch Splitting Logic"]
    end
    
    subgraph "Database Constraints"
        sqliteLimit["SQLite: 999 variables<br/>Batch size: 50"]
        postgresLimit["PostgreSQL: 64K features<br/>Batch size: 1000"]
        mysqlLimit["MySQL/MariaDB<br/>Batch size: 1000"]
    end
    
    subgraph "Repository Operations"
        repoInsert["repository.insert()"]
        repoDelete["repository.delete()"]
    end
    
    bulkInsert --> batchSplitting
    bulkDelete --> batchSplitting
    batchSplitting --> sqliteLimit
    batchSplitting --> postgresLimit
    batchSplitting --> mysqlLimit
    
    batchSplitting --> repoInsert
    batchSplitting --> repoDelete
```

Sources: [server/models/helpers.ts:122-146](), [server/models/helpers.ts:148-168]()

The `bulkInsert()` and `bulkDelete()` functions handle database-specific limitations by splitting large operations into smaller batches. SQLite uses a conservative batch size of 50 entities due to its 999-variable limit, while PostgreSQL and MySQL use 1000 entities per batch.

### Column Type Utilities

```mermaid
graph TB
    subgraph "Type Transformers"
        ForceNumericColumn["ForceNumericColumn"]
        numericTo["to(data)"]
        numericFrom["from(data)"]
    end
    
    subgraph "Date Handling"
        DatetimeType["DatetimeType = Date"]
        datetimeType["datetimeType(queryRunner)"]
        normalizeType["queryRunner.connection.driver.normalizeType()"]
    end
    
    subgraph "Migration Helpers"
        idColumn["idColumn()"]
        foreignKey["foreignKey()"]
        foreignKeyUserId["foreignKeyUserId()"]
    end
    
    subgraph "Database Types"
        postgres["PostgreSQL<br/>(returns strings for numerics)"]
        sqlite["SQLite"]
        mysql["MySQL/MariaDB"]
    end
    
    ForceNumericColumn --> numericTo
    ForceNumericColumn --> numericFrom
    numericFrom --> postgres
    
    DatetimeType --> datetimeType
    datetimeType --> normalizeType
    normalizeType --> sqlite
    normalizeType --> postgres
    normalizeType --> mysql
    
    idColumn --> foreignKey
    foreignKey --> foreignKeyUserId
```

Sources: [server/models/helpers.ts:80-99](), [server/models/helpers.ts:104-109](), [server/models/helpers.ts:170-201]()

The `ForceNumericColumn` transformer handles PostgreSQL's quirk of returning numeric types as strings by converting them back to numbers. The datetime utilities provide cross-database date handling, while migration helpers create consistent column and foreign key definitions.

## Transaction Data Merging

The utilities include sophisticated logic for merging transaction data when duplicates are detected during bank synchronization.

### Transaction Merge Logic

```mermaid
flowchart TD
    mergeWith["mergeWith(target, other)"]
    
    importDate["Always update importDate"]
    
    categoryCheck{"Target has category?"}
    categoryUpdate["Update categoryId from other"]
    
    typeCheck{"Target has type?"}
    typeUpdate["Update type & isUserDefinedType"]
    
    labelCheck{"Target has customLabel?"}
    labelUpdate["Update customLabel or use label if other.createdByUser"]
    
    budgetCheck{"Target has budgetDate?"}
    budgetUpdate["Update budgetDate"]
    
    debitCheck{"Target has debitDate?"}
    debitUpdate["Update debitDate"]
    
    userCreatedCheck{"Target createdByUser && !other.createdByUser?"}
    userCreatedUpdate["Set createdByUser = false"]
    
    recurringCheck{"Target isRecurrentTransaction && !other.isRecurrentTransaction?"}
    recurringUpdate["Set isRecurrentTransaction = false"]
    
    mergeWith --> importDate
    mergeWith --> categoryCheck
    categoryCheck -->|No| categoryUpdate
    categoryCheck -->|Yes| typeCheck
    
    typeCheck -->|No| typeUpdate
    typeCheck -->|Yes| labelCheck
    
    labelCheck -->|No| labelUpdate
    labelCheck -->|Yes| budgetCheck
    
    budgetCheck -->|No| budgetUpdate
    budgetCheck -->|Yes| debitCheck
    
    debitCheck -->|No| debitUpdate
    debitCheck -->|Yes| userCreatedCheck
    
    userCreatedCheck -->|Yes| userCreatedUpdate
    userCreatedCheck -->|No| recurringCheck
    
    recurringCheck -->|Yes| recurringUpdate
```

Sources: [server/models/helpers.ts:23-75]()

The `mergeWith()` function implements a priority system where user-defined data takes precedence over bank-provided data, and real transactions override provisional or recurring transactions.

## Entity Lifecycle Management

Database utilities support entity lifecycle through TypeORM subscribers and cascading operations.

### Account Lifecycle with View Management

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Account as "Account Entity"
    participant Subscriber as "AccountsSubscriber"
    participant View as "View Entity"
    participant ViewAccount as "ViewAccount Entity"
    
    App->>Account: Create new account
    Account->>Subscriber: afterInsert event
    Subscriber->>View: create(userId, account data)
    View->>ViewAccount: create account link
    
    App->>Account: Update account label
    Account->>Subscriber: afterUpdate event
    Subscriber->>View: Update associated views
    
    App->>Account: Delete account
    Account->>ViewAccount: CASCADE delete links
    ViewAccount->>View: Check for empty views
    View->>View: destroyViewsWithoutAccounts()
```

Sources: [server/models/subscribers/accounts-subscriber.ts:14-30](), [server/models/subscribers/accounts-subscriber.ts:32-49](), [server/models/entities/views.ts:105-125]()

The `AccountsSubscriber` automatically creates and maintains view relationships when accounts are created or updated. The `destroyViewsWithoutAccounts()` method cleans up orphaned views after account deletions.

---

# Page: Bank Integration

# Bank Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/banks_list_generator.py](scripts/banks_list_generator.py)
- [scripts/ci/python.sh](scripts/ci/python.sh)
- [scripts/js/banks.js](scripts/js/banks.js)
- [scripts/js/locales.js](scripts/js/locales.js)
- [server/providers/woob/py/fakemodules/fakewoobbank/__init__.py](server/providers/woob/py/fakemodules/fakewoobbank/__init__.py)
- [shared/banks.json](shared/banks.json)

</details>



## Purpose and Scope

This document explains Kresus's bank integration system, which enables connectivity to hundreds of financial institutions through automated data synchronization. The system consists of bank metadata management, the Woob framework integration, and automated bank list generation processes.

For information about the core account synchronization logic, see [Account Management](#4.2). For details about the REST API endpoints that expose bank functionality, see [API Controllers](#4.1).

## Bank Metadata System

The bank integration system centers around the `shared/banks.json` file, which contains structured metadata for all supported financial institutions. This file serves as the definitive registry of available banks and their configuration requirements.

### Bank Configuration Structure

Each bank entry in the metadata follows a standardized schema:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Human-readable bank name |
| `uuid` | string | Unique identifier for the bank |
| `backend` | string | Backend type (typically "woob") |
| `deprecated` | boolean | Whether the bank module is deprecated |
| `customFields` | array | Additional configuration fields required |
| `noCredentials` | boolean | Whether login credentials are required |

The `customFields` array defines bank-specific configuration requirements such as website selection, authentication types, or additional security parameters. For example, BNP Paribas requires `digital_key`, `rotating_password`, and `website` selection fields [shared/banks.json:178-224]().

```mermaid
graph TB
    subgraph "Bank Metadata Structure"
        BANKS_JSON["shared/banks.json<br/>Bank Registry"]
        
        subgraph "Bank Entry"
            NAME["name: 'Bank Name'"]
            UUID["uuid: 'bankid'"]
            BACKEND["backend: 'woob'"]
            FIELDS["customFields: []"]
        end
        
        subgraph "Custom Field Types"
            TEXT_FIELD["type: 'text'<br/>Simple input"]
            PASSWORD_FIELD["type: 'password'<br/>Masked input"]
            SELECT_FIELD["type: 'select'<br/>Dropdown options"]
        end
        
        BANKS_JSON --> NAME
        BANKS_JSON --> UUID
        BANKS_JSON --> BACKEND
        BANKS_JSON --> FIELDS
        
        FIELDS --> TEXT_FIELD
        FIELDS --> PASSWORD_FIELD
        FIELDS --> SELECT_FIELD
    end
    
    style BANKS_JSON fill:#e1f5fe
    style FIELDS fill:#f3e5f5
```

**Sources:** [shared/banks.json:1-50](), [shared/banks.json:22-35]()

## Woob Framework Integration

Kresus integrates with the Woob framework to provide bank connectivity. Woob is a Python-based framework that implements bank-specific modules for data extraction from financial institutions.

### Backend Types

The system supports multiple backend types:

- **woob**: Standard Woob modules for real bank connectivity
- **manual**: User-managed accounts without automated sync
- **demo**: Test banks for development and demonstration

Most production bank integrations use the "woob" backend, which delegates to specific Woob modules identified by the bank's `uuid` [shared/banks.json:3]().

```mermaid
sequenceDiagram
    participant KG as "banks_list_generator.py"
    participant WB as "WoobBase"
    participant WM as "Woob Modules"
    participant BJ as "banks.json"
    
    KG->>WB: Initialize module manager
    KG->>WM: Discover bank modules
    WM-->>KG: Return module list
    KG->>WM: Extract module config
    WM-->>KG: Return field definitions
    KG->>KG: Format to Kresus schema
    KG->>BJ: Write bank metadata
    
    Note over KG,BJ: Automated Generation Process
```

**Sources:** [scripts/banks_list_generator.py:20-24](), [scripts/banks_list_generator.py:268-298]()

## Bank List Generation Process

The `scripts/banks_list_generator.py` script automatically generates the `banks.json` file by discovering and processing Woob modules. This ensures the bank list stays synchronized with available Woob modules.

### Generation Workflow

The generation process follows these steps:

1. **Module Discovery**: Scan Woob modules directory for bank modules
2. **Capability Filtering**: Only include modules with `CapBank` capability
3. **Configuration Processing**: Extract login, password, and custom fields
4. **Format Conversion**: Transform Woob config to Kresus schema
5. **Validation**: Ensure required fields are present
6. **Output Generation**: Write formatted JSON to banks.json

```mermaid
graph TD
    subgraph "Generation Components"
        WOOB_DIR["WOOB_DIR<br/>Environment Variable"]
        GENERATOR["banks_list_generator.py<br/>Main Script"]
        MODULE_MGR["ModuleManager<br/>Woob Interface"]
        
        subgraph "Module Processing"
            DISCOVERY["Module Discovery<br/>iter_existing_module_names()"]
            FILTERING["Capability Filtering<br/>has_caps('CapBank')"]
            CONFIG_EXTRACT["Config Extraction<br/>module.config.items()"]
            FORMAT_CONV["Format Conversion<br/>format_kresus()"]
        end
        
        subgraph "Module Categories"
            WOOB_MODULES["Woob Modules<br/>Real Banks"]
            FAKE_MODULES["Fake Modules<br/>Testing"]
            MANUAL_MODULES["Manual Modules<br/>User-managed"]
            DEPRECATED["Deprecated Modules<br/>Legacy Support"]
        end
        
        OUTPUT["shared/banks.json<br/>Generated Output"]
    end
    
    WOOB_DIR --> GENERATOR
    GENERATOR --> MODULE_MGR
    MODULE_MGR --> DISCOVERY
    DISCOVERY --> FILTERING
    FILTERING --> CONFIG_EXTRACT
    CONFIG_EXTRACT --> FORMAT_CONV
    
    FORMAT_CONV --> WOOB_MODULES
    FORMAT_CONV --> FAKE_MODULES
    FORMAT_CONV --> MANUAL_MODULES
    FORMAT_CONV --> DEPRECATED
    
    WOOB_MODULES --> OUTPUT
    FAKE_MODULES --> OUTPUT
    MANUAL_MODULES --> OUTPUT
    DEPRECATED --> OUTPUT
    
    style GENERATOR fill:#e1f5fe
    style OUTPUT fill:#c8e6c9
```

**Sources:** [scripts/banks_list_generator.py:263-298](), [scripts/banks_list_generator.py:320-322](), [scripts/banks_list_generator.py:349-379]()

### Module Categories and Processing

The generator handles several categories of modules:

**Woob Modules**: Real bank modules discovered from the Woob framework. These are filtered to exclude deprecated or internal-only modules defined in `IGNORE_MODULE_LIST` [scripts/banks_list_generator.py:91-98]().

**Fake Modules**: Testing modules located in `server/providers/woob/py/fakemodules` for development and testing purposes [scripts/banks_list_generator.py:355-367]().

**Manual Modules**: User-managed accounts that don't require external connectivity, supporting different currencies [scripts/banks_list_generator.py:100-118]().

**Deprecated Modules**: Legacy bank modules maintained for backward compatibility, allowing users to access historical transaction data [scripts/banks_list_generator.py:35-87]().

## Custom Fields and Configuration

Banks often require additional configuration beyond standard login credentials. The system handles these through custom fields that define bank-specific parameters.

### Field Types and Processing

The generator processes different field types from Woob module configurations:

| Field Type | Woob Source | Kresus Output |
|------------|-------------|---------------|
| Text | `Value` without choices | `{"type": "text"}` |
| Password | `ValueBackendPassword` or masked Value | `{"type": "password"}` |
| Select | `Value` with choices | `{"type": "select", "values": [...]}` |

Custom fields can be marked as optional and may include default values. Fields like `secret` and `birthday` receive placeholder keys for internationalization [scripts/banks_list_generator.py:129](), [scripts/banks_list_generator.py:251-252]().

```mermaid
graph TB
    subgraph "Custom Field Processing"
        WOOB_CONFIG["Woob Module Config<br/>module.config.items()"]
        
        subgraph "Field Types"
            VALUE["Value<br/>Basic field"]
            VALUE_PASS["ValueBackendPassword<br/>Sensitive field"]
            VALUE_TRANS["ValueTransient<br/>Temporary field"]
        end
        
        subgraph "Processing Logic"
            TYPE_CHECK["Type Detection"]
            CHOICE_CHECK["Choices Available?"]
            OPTIONAL_CHECK["Required Field?"]
            PLACEHOLDER["Placeholder Assignment"]
        end
        
        subgraph "Output Fields"
            TEXT_OUT["type: 'text'"]
            PASS_OUT["type: 'password'"]
            SELECT_OUT["type: 'select'<br/>values: [...]"]
        end
        
        WOOB_CONFIG --> VALUE
        WOOB_CONFIG --> VALUE_PASS
        WOOB_CONFIG --> VALUE_TRANS
        
        VALUE --> TYPE_CHECK
        VALUE_PASS --> TYPE_CHECK
        VALUE_TRANS --> TYPE_CHECK
        
        TYPE_CHECK --> CHOICE_CHECK
        CHOICE_CHECK --> OPTIONAL_CHECK
        OPTIONAL_CHECK --> PLACEHOLDER
        
        PLACEHOLDER --> TEXT_OUT
        PLACEHOLDER --> PASS_OUT
        PLACEHOLDER --> SELECT_OUT
    end
    
    style WOOB_CONFIG fill:#e1f5fe
    style TYPE_CHECK fill:#f3e5f5
```

**Sources:** [scripts/banks_list_generator.py:202-260](), [scripts/banks_list_generator.py:227-244]()

## Validation and Quality Assurance

The bank integration system includes comprehensive validation to ensure data integrity and completeness.

### Bank Metadata Validation

The `scripts/js/banks.js` script performs multiple validation checks:

**Logo Validation**: Ensures every bank has a corresponding logo file in `client/static/images/banks/` and no orphaned logo files exist [scripts/js/banks.js:18-50]().

**Translation Validation**: Verifies that all custom field names and placeholder keys have corresponding translations in locale files [scripts/js/banks.js:81-111]().

**Field Consistency**: Checks that custom field definitions are properly structured and reference valid translation keys [scripts/js/banks.js:29-45]().

```mermaid
graph LR
    subgraph "Validation Pipeline"
        BANKS_JSON["banks.json<br/>Source Data"]
        
        subgraph "Validation Checks"
            LOGO_CHECK["Logo Validation<br/>banks.js:18-50"]
            TRANS_CHECK["Translation Check<br/>banks.js:81-111"]
            FIELD_CHECK["Field Validation<br/>banks.js:29-45"]
        end
        
        subgraph "Validation Targets"
            LOGO_DIR["client/static/images/banks/<br/>Logo Files"]
            LOCALE_DIR["shared/locales/<br/>Translation Files"]
            FIELD_KEYS["Custom Field Keys<br/>Placeholder References"]
        end
        
        RESULT["Validation Result<br/>Pass/Fail"]
    end
    
    BANKS_JSON --> LOGO_CHECK
    BANKS_JSON --> TRANS_CHECK
    BANKS_JSON --> FIELD_CHECK
    
    LOGO_CHECK --> LOGO_DIR
    TRANS_CHECK --> LOCALE_DIR
    FIELD_CHECK --> FIELD_KEYS
    
    LOGO_DIR --> RESULT
    LOCALE_DIR --> RESULT
    FIELD_KEYS --> RESULT
    
    style BANKS_JSON fill:#e1f5fe
    style RESULT fill:#c8e6c9
```

**Sources:** [scripts/js/banks.js:18-50](), [scripts/js/banks.js:53-79](), [scripts/js/banks.js:81-111]()

### Continuous Integration

The validation process integrates with the CI pipeline through Python code formatting checks and automated bank list generation. The `scripts/ci/python.sh` script ensures Python code quality using Black formatter [scripts/ci/python.sh:8-14]().

## Integration with Account Management

The bank metadata system integrates with Kresus's account management through the business logic layer. When users configure bank access, the system:

1. **Bank Selection**: Frontend presents available banks from `banks.json`
2. **Field Generation**: Custom fields are dynamically generated based on bank metadata
3. **Configuration Validation**: User inputs are validated against field requirements
4. **Woob Integration**: Bank credentials and configuration are passed to appropriate Woob modules
5. **Account Synchronization**: The account manager coordinates with Woob for data retrieval

This integration ensures that bank-specific requirements are properly handled while maintaining a consistent user experience across different financial institutions.

**Sources:** [shared/banks.json:1-50](), [scripts/banks_list_generator.py:176-260](), [scripts/js/banks.js:1-115]()

---

# Page: Frontend System

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/components/accesses/edit-access.tsx](client/components/accesses/edit-access.tsx)
- [client/components/budget/index.tsx](client/components/budget/index.tsx)
- [client/components/budget/item.tsx](client/components/budget/item.tsx)
- [client/helpers/index.ts](client/helpers/index.ts)
- [client/models.ts](client/models.ts)
- [client/store/backend.tsx](client/store/backend.tsx)
- [client/store/banks.ts](client/store/banks.ts)
- [client/store/budgets.ts](client/store/budgets.ts)
- [client/store/categories.ts](client/store/categories.ts)
- [client/store/helpers.ts](client/store/helpers.ts)
- [client/store/index.ts](client/store/index.ts)
- [client/store/rules.ts](client/store/rules.ts)
- [client/store/settings.ts](client/store/settings.ts)
- [client/store/ui.ts](client/store/ui.ts)

</details>



## Purpose and Scope

This document covers the React-based frontend system of Kresus, including its Redux state management architecture, component structure, API communication layer, and core UI subsystems. The frontend serves as the client-side application that users interact with to manage their personal finances.

For backend API implementation details, see [API Controllers](#4.1). For data models and persistence, see [Data Models](#4.3). For specific UI features like transaction management and reports, see [Transaction Management](#5.3) and [Reports & Analytics](#5.4).

## Architecture Overview

The frontend follows a modern React architecture with Redux Toolkit for state management and a centralized API layer for backend communication.

### Frontend Application Structure

```mermaid
graph TB
    subgraph "React Application Layer"
        MAIN["main.tsx<br/>Application Entry"]
        ROUTER["React Router<br/>URL Navigation"]
        COMPONENTS["UI Components<br/>Feature Modules"]
    end
    
    subgraph "State Management Layer"
        STORE["store/index.ts<br/>Redux Store"]
        BANKS["store/banks.ts<br/>BanksStore"]
        CATEGORIES["store/categories.ts<br/>CategoriesStore"] 
        SETTINGS["store/settings.ts<br/>SettingsStore"]
        UI["store/ui.ts<br/>UiStore"]
        BUDGETS["store/budgets.ts<br/>BudgetsStore"]
        RULES["store/rules.ts<br/>RulesStore"]
    end
    
    subgraph "Data & Communication Layer"
        BACKEND["store/backend.tsx<br/>HTTP Client"]
        MODELS["models.ts<br/>TypeScript Models"]
        HELPERS["helpers/index.ts<br/>Utility Functions"]
    end
    
    subgraph "External"
        API["Backend API<br/>Express Server"]
    end
    
    MAIN --> ROUTER
    ROUTER --> COMPONENTS
    COMPONENTS --> STORE
    
    STORE --> BANKS
    STORE --> CATEGORIES
    STORE --> SETTINGS
    STORE --> UI
    STORE --> BUDGETS
    STORE --> RULES
    
    BANKS --> BACKEND
    CATEGORIES --> BACKEND
    SETTINGS --> BACKEND
    BUDGETS --> BACKEND
    RULES --> BACKEND
    
    BACKEND --> API
    COMPONENTS --> MODELS
    COMPONENTS --> HELPERS
```

Sources: [client/store/index.ts:1-101](), [client/store/banks.ts:1-100](), [client/models.ts:1-100](), [client/helpers/index.ts:1-100]()

## State Management System

The frontend uses Redux Toolkit with a slice-based architecture where each domain has its own store slice with async thunks for API operations.

### Redux Store Configuration

```mermaid
graph TD
    subgraph "Redux Store Configuration"
        CONFIGURE["configureStore<br/>reduxStore"]
        MIDDLEWARE["Middleware Pipeline"]
        LOGGER["redux-logger"]
        RESET["resetStateMiddleware"]
    end
    
    subgraph "Store Slices"
        BANKS_SLICE["banks: BankStore.reducer"]
        BUDGETS_SLICE["budgets: BudgetStore.reducer"]
        CATEGORIES_SLICE["categories: CategoryStore.reducer"]
        INSTANCE_SLICE["instance: InstanceStore.reducer"]
        RULES_SLICE["rules: RulesStore.reducer"]
        SETTINGS_SLICE["settings: SettingsStore.reducer"]
        VIEWS_SLICE["views: ViewStore.reducer"]
        UI_SLICE["ui: UiStore.reducer"]
    end
    
    subgraph "Reset Actions"
        RESET_GLOBAL["resetGlobalState"]
        IMPORT_INSTANCE["GlobalStore.importInstance.fulfilled"]
        ENABLE_DEMO["GlobalStore.enableDemo.fulfilled"]
    end
    
    CONFIGURE --> MIDDLEWARE
    MIDDLEWARE --> LOGGER
    MIDDLEWARE --> RESET
    
    CONFIGURE --> BANKS_SLICE
    CONFIGURE --> BUDGETS_SLICE
    CONFIGURE --> CATEGORIES_SLICE
    CONFIGURE --> INSTANCE_SLICE
    CONFIGURE --> RULES_SLICE
    CONFIGURE --> SETTINGS_SLICE
    CONFIGURE --> VIEWS_SLICE
    CONFIGURE --> UI_SLICE
    
    RESET --> RESET_GLOBAL
    RESET --> IMPORT_INSTANCE
    RESET --> ENABLE_DEMO
```

The store configuration provides type-safe hooks `useKresusState` and `useKresusDispatch` for components to interact with the Redux state.

Sources: [client/store/index.ts:56-74](), [client/store/index.ts:82-86](), [client/store/index.ts:25-53]()

### Banks Store - Core Financial Data

The `BankState` manages all financial entities and their relationships:

```mermaid
graph LR
    subgraph "BankState Structure"
        BANKS["banks: Bank[]<br/>Static Bank Metadata"]
        ACCESS_IDS["accessIds: number[]<br/>Ordered Access List"]
        ACCESS_MAP["accessMap: Record<number, Access><br/>Access Details"]
        ACCOUNT_MAP["accountMap: Record<number, Account><br/>Account Details"]
        TRANSACTION_MAP["transactionMap: Record<number, Transaction><br/>Transaction Details"]
        ALERTS["alerts: Alert[]<br/>User Alerts"]
        CURRENT_ACCOUNT["currentAccountId: number | null"]
        DEFAULT_ACCOUNT["defaultAccountId: number | null"]
        CURRENCY["defaultCurrency: string"]
        TYPES["transactionTypes: Type[]"]
        RECURRING["recurringTransactionsMap: Record<number, RecurringTransaction[]>"]
    end
    
    ACCESS_MAP --> ACCOUNT_MAP
    ACCOUNT_MAP --> TRANSACTION_MAP
    CURRENT_ACCOUNT --> ACCOUNT_MAP
    DEFAULT_ACCOUNT --> ACCOUNT_MAP
    RECURRING --> ACCOUNT_MAP
```

Sources: [client/store/banks.ts:57-82](), [client/models.ts:63-99](), [client/models.ts:199-250](), [client/models.ts:305-347]()

## Component Architecture

Components are organized by feature domains with shared UI components providing common functionality.

### Key Component Categories

| Category | Purpose | Example Components |
|----------|---------|-------------------|
| **Budget Management** | Budget planning and tracking | `BudgetsList`, `BudgetListItem` |
| **Access Management** | Bank access configuration | `EditAccess`, `NewAccessForm` |
| **Transaction Views** | Transaction display and editing | Transaction lists, forms |
| **Settings** | Application configuration | Settings panels |
| **UI Components** | Reusable interface elements | `Form`, `Switch`, `AmountInput` |

### Budget Component Example

```mermaid
graph TD
    subgraph "Budget Component Hierarchy"
        BUDGET_INDEX["components/budget/index.tsx<br/>BudgetsList"]
        BUDGET_ITEM["components/budget/item.tsx<br/>BudgetListItem"]
        UNCATEGORIZED["UncategorizedTransactionsItem"]
        PREFS_POPOVER["PrefsPopover"]
    end
    
    subgraph "Store Integration"
        BUDGETS_STORE["BudgetsStore.fetchFromYearAndMonth"]
        CATEGORIES_STORE["CategoriesStore.allButNone"]
        SETTINGS_STORE["SettingsStore.getBool"]
        UI_STORE["UiStore.setSearchFields"]
    end
    
    subgraph "UI Components"
        FORM["Form"]
        SWITCH["Switch"]
        AMOUNT_INPUT["AmountInput"]
        POPOVER["Popover"]
    end
    
    BUDGET_INDEX --> BUDGET_ITEM
    BUDGET_INDEX --> UNCATEGORIZED
    BUDGET_INDEX --> PREFS_POPOVER
    
    BUDGET_INDEX --> BUDGETS_STORE
    BUDGET_INDEX --> CATEGORIES_STORE
    BUDGET_INDEX --> SETTINGS_STORE
    BUDGET_INDEX --> UI_STORE
    
    BUDGET_ITEM --> AMOUNT_INPUT
    PREFS_POPOVER --> FORM
    PREFS_POPOVER --> SWITCH
    PREFS_POPOVER --> POPOVER
```

Sources: [client/components/budget/index.tsx:142-424](), [client/components/budget/item.tsx:144-315](), [client/store/budgets.ts:54-72]()

## API Communication Layer

The frontend communicates with the backend through a centralized HTTP client that provides type-safe API methods.

### Backend Client Architecture

```mermaid
graph TD
    subgraph "HTTP Client (backend.tsx)"
        REQUEST["Request Class<br/>Fluent API Builder"]
        METHODS["HTTP Methods<br/>GET, POST, PUT, DELETE"]
        JSON_HANDLING["JSON Serialization<br/>Error Handling"]
    end
    
    subgraph "API Endpoints"
        ALL_API["'/api/all'<br/>init, importInstance, exportInstance"]
        ACCESSES_API["'/api/accesses'<br/>createAccess, updateAccess, deleteAccess"]
        ACCOUNTS_API["'/api/accounts'<br/>updateAccount, deleteAccount, resyncBalance"]
        TRANSACTIONS_API["'/api/transactions'<br/>createTransaction, updateTransaction, deleteTransaction"]
        CATEGORIES_API["'/api/categories'<br/>addCategory, updateCategory, deleteCategory"]
        BUDGETS_API["'/api/budgets'<br/>fetchBudgets, updateBudget"]
        SETTINGS_API["'/api/settings'<br/>saveSetting"]
        RULES_API["'/api/rules'<br/>loadRules, createRule, updateRule, deleteRule"]
    end
    
    subgraph "Store Integration"
        ASYNC_THUNKS["Redux Async Thunks<br/>createAsyncThunk"]
        ERROR_HANDLING["Error Boundaries<br/>User Notifications"]
    end
    
    REQUEST --> METHODS
    METHODS --> JSON_HANDLING
    
    REQUEST --> ALL_API
    REQUEST --> ACCESSES_API
    REQUEST --> ACCOUNTS_API
    REQUEST --> TRANSACTIONS_API
    REQUEST --> CATEGORIES_API
    REQUEST --> BUDGETS_API
    REQUEST --> SETTINGS_API
    REQUEST --> RULES_API
    
    ALL_API --> ASYNC_THUNKS
    ACCESSES_API --> ASYNC_THUNKS
    ACCOUNTS_API --> ASYNC_THUNKS
    
    ASYNC_THUNKS --> ERROR_HANDLING
```

The `Request` class provides a fluent API for building HTTP requests with automatic JSON handling and error processing.

Sources: [client/store/backend.tsx:21-139](), [client/store/backend.tsx:142-467](), [client/store/banks.ts:90-128]()

## Async Operations and User Actions

The system handles complex async operations including user interactions for 2FA and other authentication flows.

### User Action Flow

```mermaid
sequenceDiagram
    participant Component
    participant Store
    participant Backend
    participant API
    participant UserAction
    
    Component->>Store: dispatch(runAccountsSync)
    Store->>Backend: getNewAccounts(accessId)
    Backend->>API: POST /api/accesses/fetch/accounts
    
    alt Requires User Action
        API-->>Backend: UserActionResponse
        Backend-->>Store: { kind: 'user_action', actionKind: 'browser_question' }
        Store->>UserAction: maybeGetUserAction()
        UserAction->>Component: UiStore.requestUserAction()
        Component-->>UserAction: User provides 2FA code
        UserAction-->>Store: FinishUserActionFields
        Store->>Backend: getNewAccounts(accessId, userActionFields)
        Backend->>API: POST /api/accesses/fetch/accounts + userActionFields
    end
    
    API-->>Backend: { accounts, newTransactions }
    Backend-->>Store: SyncResult
    Store-->>Component: Updated state
```

Sources: [client/store/banks.ts:569-610](), [client/store/banks.ts:208-225](), [client/store/ui.ts:99-125]()

## Type System and Models

The frontend uses TypeScript models that mirror backend entities with validation and helper functions.

### Core Model Hierarchy

```mermaid
graph TD
    subgraph "Financial Models"
        BANK["Bank<br/>Static bank metadata"]
        ACCESS["Access<br/>Bank connection"]
        ACCOUNT["Account<br/>Bank account"]
        TRANSACTION["Transaction<br/>Financial transaction"]
    end
    
    subgraph "Configuration Models"
        CATEGORY["Category<br/>Transaction categorization"]
        BUDGET["Budget<br/>Monthly budget limits"]
        ALERT["Alert<br/>Notification rules"]
        RULE["Rule<br/>Transaction automation"]
        SETTING["Setting<br/>Application config"]
    end
    
    subgraph "Helper Types"
        PARTIAL_TRANSACTION["PartialTransaction<br/>Transaction creation"]
        CUSTOM_FIELD["AccessCustomField<br/>Bank-specific fields"]
        SEARCH_FIELDS["SearchFields<br/>Transaction filtering"]
    end
    
    BANK --> ACCESS
    ACCESS --> ACCOUNT
    ACCOUNT --> TRANSACTION
    TRANSACTION --> CATEGORY
    ACCOUNT --> BUDGET
    ACCOUNT --> ALERT
    TRANSACTION --> RULE
    
    TRANSACTION --> PARTIAL_TRANSACTION
    ACCESS --> CUSTOM_FIELD
```

Each model includes validation functions (`createValidX`, `assertValidX`) and helper methods for data transformation.

Sources: [client/models.ts:164-197](), [client/models.ts:252-303](), [client/models.ts:349-380](), [client/models.ts:407-416]()

## Internationalization and Theming

The frontend supports multiple languages and themes through a global translation system and CSS theming.

### Translation System

The `translate` function (`$t`) provides localized strings throughout the application:

```javascript
// Usage examples from the codebase
$t('client.budget.category')           // "Category"
$t('client.budget.threshold_help')     // Help text for thresholds
$t('client.general.network_error')     // Network error message
```

Theme switching is handled through CSS classes and CSS custom properties, with themes cached for performance.

Sources: [client/helpers/index.ts:302-314](), [client/helpers/index.ts:224-285](), [client/store/ui.ts:40-51]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/components/accesses/edit-access.tsx](client/components/accesses/edit-access.tsx)
- [client/components/budget/index.tsx](client/components/budget/index.tsx)
- [client/components/budget/item.tsx](client/components/budget/item.tsx)
- [client/helpers/index.ts](client/helpers/index.ts)
- [client/models.ts](client/models.ts)
- [client/store/backend.tsx](client/store/backend.tsx)
- [client/store/banks.ts](client/store/banks.ts)
- [client/store/budgets.ts](client/store/budgets.ts)
- [client/store/categories.ts](client/store/categories.ts)
- [client/store/helpers.ts](client/store/helpers.ts)
- [client/store/index.ts](client/store/index.ts)
- [client/store/rules.ts](client/store/rules.ts)
- [client/store/settings.ts](client/store/settings.ts)
- [client/store/ui.ts](client/store/ui.ts)

</details>



This page documents the Redux-based state management system in the Kresus client application. It covers the store architecture, state slices, async operations, and data flow patterns used to manage financial data, user interface state, and backend synchronization.

For information about the backend API endpoints that the state management system communicates with, see [API Controllers](#4.1). For details about the data models used in state management, see [Data Models](#4.3).

## Store Architecture

Kresus uses Redux Toolkit to manage client-side state through a modular slice-based architecture. The main store is configured in `client/store/index.ts` and combines multiple domain-specific slices.

### Redux Store Configuration

```mermaid
graph TB
    subgraph "Redux Store"
        Store["reduxStore<br/>(configureStore)"]
        
        subgraph "State Slices"
            Banks["banks<br/>(BankStore.reducer)"]
            Categories["categories<br/>(CategoryStore.reducer)"]
            Budgets["budgets<br/>(BudgetStore.reducer)"]
            Settings["settings<br/>(SettingsStore.reducer)"]
            UI["ui<br/>(UiStore.reducer)"]
            Rules["rules<br/>(RulesStore.reducer)"]
            Views["views<br/>(ViewStore.reducer)"]
            Instance["instance<br/>(InstanceStore.reducer)"]
        end
        
        subgraph "Middleware"
            Logger["redux-logger"]
            ResetMiddleware["resetStateMiddleware"]
            DefaultMiddleware["Redux Toolkit defaults"]
        end
    end
    
    subgraph "Global Operations"
        ResetAction["resetGlobalState"]
        ImportInstance["GlobalStore.importInstance"]
        EnableDemo["GlobalStore.enableDemo"]
    end
    
    Store --> Banks
    Store --> Categories
    Store --> Budgets
    Store --> Settings
    Store --> UI
    Store --> Rules
    Store --> Views
    Store --> Instance
    
    Store --> Logger
    Store --> ResetMiddleware
    Store --> DefaultMiddleware
    
    ResetAction --> ResetMiddleware
    ImportInstance --> ResetMiddleware
    EnableDemo --> ResetMiddleware
```

Sources: [client/store/index.ts:56-74](), [client/store/index.ts:25-34](), [client/store/index.ts:38-53]()

### Store State Structure

| Slice | State Type | Purpose |
|-------|------------|---------|
| `banks` | `BankState` | Financial data, accounts, transactions, accesses |
| `categories` | `CategoryState` | Transaction categorization |
| `budgets` | `BudgetState` | Budget planning and tracking |
| `settings` | `SettingState` | Application configuration |
| `ui` | `UiState` | Interface state, search filters, responsive layout |
| `rules` | `RuleState` | Transaction processing rules |
| `views` | `ViewState` | Account grouping and views |
| `instance` | `InstanceState` | Application instance data |

Sources: [client/store/index.ts:76](), [client/store/banks.ts:57-82](), [client/store/categories.ts:19-22]()

## Core State Slices

### Banks Store - Primary Financial Data

The banks store manages the core financial data and is the most complex slice in the system.

```mermaid
graph TB
    subgraph "BankState Structure"
        BankState["BankState"]
        
        subgraph "Bank Metadata"
            Banks["banks: Bank[]<br/>(static bank descriptors)"]
            TransactionTypes["transactionTypes: Type[]"]
            DefaultCurrency["defaultCurrency: string"]
        end
        
        subgraph "Access Management"
            AccessIds["accessIds: number[]"]
            AccessMap["accessMap: Record<number, Access>"]
        end
        
        subgraph "Account Data"
            AccountMap["accountMap: Record<number, Account>"]
            CurrentAccountId["currentAccountId: number | null"]
            DefaultAccountId["defaultAccountId: number | null"]
        end
        
        subgraph "Transaction Data"
            TransactionMap["transactionMap: Record<number, Transaction>"]
            RecurringTransactions["recurringTransactionsMap<br/>Record<number, RecurringTransaction[]>"]
        end
        
        subgraph "Alerts & Settings"
            Alerts["alerts: Alert[]"]
            OngoingLimit["isOngoingLimitedToCurrentMonth: boolean"]
        end
    end
    
    BankState --> Banks
    BankState --> TransactionTypes
    BankState --> DefaultCurrency
    BankState --> AccessIds
    BankState --> AccessMap
    BankState --> AccountMap
    BankState --> CurrentAccountId
    BankState --> DefaultAccountId
    BankState --> TransactionMap
    BankState --> RecurringTransactions
    BankState --> Alerts
    BankState --> OngoingLimit
```

Sources: [client/store/banks.ts:57-82](), [client/store/banks.ts:930-1007]()

### Key Async Operations in Banks Store

The banks store provides numerous async thunks for financial operations:

| Operation | Purpose | User Action Support |
|-----------|---------|-------------------|
| `createAccess` | Add new bank connection | ✓ (2FA, credentials) |
| `runAccountsSync` | Sync account data | ✓ |
| `runTransactionsSync` | Fetch new transactions | ✓ |
| `updateAndFetchAccess` | Update access credentials and sync | ✓ |
| `setTransactionCategory` | Categorize transactions | - |
| `createTransaction` | Add manual transactions | - |
| `mergeTransactions` | Merge duplicate transactions | - |

Sources: [client/store/banks.ts:90-97](), [client/store/banks.ts:208-225](), [client/store/banks.ts:304-331]()

### Categories Store - Transaction Classification

```mermaid
graph LR
    subgraph "Category Operations"
        CreateCategory["create<br/>(async thunk)"]
        UpdateCategory["update<br/>(async thunk)"]
        DeleteCategory["destroy<br/>(async thunk)"]
        BatchDestroy["batchDestroy<br/>(batch API)"]
        CreateDefault["createDefault<br/>(default categories)"]
    end
    
    subgraph "CategoryState"
        CategoryMap["map: Record<number, Category>"]
        CategoryItems["items: Category[]<br/>(sorted by label)"]
        NoneCategory["NONE_CATEGORY<br/>(id: -1)"]
    end
    
    CreateCategory --> CategoryMap
    UpdateCategory --> CategoryMap
    DeleteCategory --> CategoryMap
    BatchDestroy --> CategoryMap
    CreateDefault --> CategoryMap
    
    CategoryMap --> CategoryItems
    NoneCategory --> CategoryItems
```

Sources: [client/store/categories.ts:63-69](), [client/store/categories.ts:85-92](), [client/store/categories.ts:19-22]()

### UI Store - Interface State Management

```mermaid
graph TB
    subgraph "UiState Components"
        SearchFields["search: SearchFields<br/>(filters, keywords, dates)"]
        DisplaySearch["displaySearchDetails: boolean"]
        ScreenSize["isSmallScreen: boolean"]
        MenuState["isMenuHidden: boolean"]
        DemoMode["isDemoMode: boolean"]
        Processing["processingReason: string | null"]
        UserAction["userActionRequested<br/>(2FA, credentials)"]
    end
    
    subgraph "Search Functionality"
        Keywords["keywords: string[]"]
        Categories["categoryIds: number[]"]
        TransactionType["type: string"]
        AmountRange["amountLow/High: number | null"]
        DateRange["dateLow/High: Date | null"]
    end
    
    SearchFields --> Keywords
    SearchFields --> Categories
    SearchFields --> TransactionType
    SearchFields --> AmountRange
    SearchFields --> DateRange
```

Sources: [client/store/ui.ts:13-21](), [client/store/ui.ts:30-38](), [client/store/ui.ts:54-65]()

## Backend Integration and Async Operations

### API Communication Layer

The backend store provides a centralized HTTP interface for all server communication:

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Store as "Redux Store"
    participant Thunk as "Async Thunk"
    participant Backend as "backend.ts"
    participant Server as "Kresus Server"
    
    Component->>Store: dispatch(asyncThunk(params))
    Store->>Thunk: execute thunk
    Thunk->>Backend: API call (Request class)
    Backend->>Server: HTTP request
    Server-->>Backend: JSON response
    Backend-->>Thunk: parsed data
    Thunk->>Store: fulfill/reject action
    Store-->>Component: updated state
    
    Note over Thunk,Backend: Error handling,<br/>user actions (2FA)
```

Sources: [client/store/backend.tsx:21-139](), [client/store/banks.ts:569-609]()

### User Action Flow (2FA and Credentials)

```mermaid
graph TB
    subgraph "User Action Handling"
        AsyncOp["Async Operation<br/>(sync, create access)"]
        UserActionCheck["maybeGetUserAction()"]
        UserActionModal["UI Modal Request"]
        UserResponse["User Input<br/>(2FA code, etc)"]
        RetryOperation["Retry with UserActionFields"]
    end
    
    subgraph "User Action Types"
        DecoupledValidation["decoupled_validation<br/>(SMS, email codes)"]
        BrowserQuestion["browser_question<br/>(form fields)"]
    end
    
    AsyncOp --> UserActionCheck
    UserActionCheck --> UserActionModal
    UserActionModal --> UserResponse
    UserResponse --> RetryOperation
    
    UserActionCheck --> DecoupledValidation
    UserActionCheck --> BrowserQuestion
```

Sources: [client/store/banks.ts:569-609](), [client/store/ui.ts:100-125]()

### Request Class API Pattern

The backend uses a fluent `Request` class for HTTP operations:

```typescript
// Example usage pattern
const request = new Request('api/transactions')
    .post()
    .json({ amount: 100, label: 'Test' })
    .run();
```

| Method | Purpose |
|--------|---------|
| `post()`, `put()`, `delete()` | HTTP method |
| `json(object)` | JSON body |
| `text(string)` | Plain text body |
| `options(object)` | Additional fetch options |
| `run()` | Execute and return Promise |

Sources: [client/store/backend.tsx:21-139]()

## State Reset and Global Operations

### Global State Reset Mechanism

```mermaid
graph LR
    subgraph "Reset Triggers"
        ResetGlobal["resetGlobalState"]
        ImportInstance["GlobalStore.importInstance.fulfilled"]
        EnableDemo["GlobalStore.enableDemo.fulfilled"]
    end
    
    subgraph "Reset Middleware"
        Listener["resetStateMiddleware"]
        Matcher["isAnyOf matcher"]
    end
    
    subgraph "Store Reset"
        StoreLoop["forEach storesToReset"]
        DispatchReset["dispatch(store.actions.reset)"]
    end
    
    ResetGlobal --> Listener
    ImportInstance --> Listener
    EnableDemo --> Listener
    
    Listener --> Matcher
    Matcher --> StoreLoop
    StoreLoop --> DispatchReset
```

Sources: [client/store/index.ts:38-53](), [client/store/index.ts:25-34]()

### Stores Subject to Reset

The following stores implement reset reducers and are reset during global operations:

- `CategoryStore` - Clears all categories
- `BudgetStore` - Clears all budgets  
- `SettingsStore` - Resets to new settings
- `UiStore` - Resets interface state
- `BankStore` - Resets all financial data
- `RulesStore` - Clears transaction rules
- `InstanceStore` - Resets instance data
- `ViewStore` - Clears account views

Sources: [client/store/index.ts:25-34](), [client/store/helpers.ts:7-11]()

## Data Flow Patterns

### Transaction Management Flow

```mermaid
sequenceDiagram
    participant UI as "Transaction UI"
    participant BankStore as "Banks Store"
    participant Backend as "Backend API"
    participant Server as "Server"
    
    UI->>BankStore: setTransactionCategory(id, categoryId)
    BankStore->>Backend: setCategoryForTransaction()
    Backend->>Server: PUT /api/transactions/:id
    Server-->>Backend: updated transaction
    Backend-->>BankStore: action.fulfilled
    BankStore->>BankStore: update transactionMap
    BankStore-->>UI: state updated
    
    Note over UI,Server: Similar flow for:<br/>setTransactionType,<br/>setTransactionCustomLabel,<br/>createTransaction
```

Sources: [client/store/banks.ts:90-127](), [client/store/backend.tsx:285-293]()

### Account Synchronization Flow

```mermaid
graph TB
    subgraph "Sync Operations"
        RunAccountsSync["runAccountsSync<br/>(accounts + transactions)"]
        RunTransactionsSync["runTransactionsSync<br/>(transactions only)"]
    end
    
    subgraph "Server Communication"
        GetNewAccounts["backend.getNewAccounts()"]
        GetNewTransactions["backend.getNewTransactions()"]
        UserActionHandling["User Action Support<br/>(2FA, credentials)"]
    end
    
    subgraph "State Updates"
        FinishSync["finishSync()<br/>(state mutator)"]
        AddAccounts["addAccounts()"]
        AddTransactions["addTransactions()"]
        UpdateFetchStatus["updateAccessFetchStatus()"]
    end
    
    RunAccountsSync --> GetNewAccounts
    RunTransactionsSync --> GetNewTransactions
    GetNewAccounts --> UserActionHandling
    GetNewTransactions --> UserActionHandling
    
    GetNewAccounts --> FinishSync
    GetNewTransactions --> FinishSync
    FinishSync --> AddAccounts
    FinishSync --> AddTransactions
    FinishSync --> UpdateFetchStatus
```

Sources: [client/store/banks.ts:208-225](), [client/store/banks.ts:613-625](), [client/store/banks.ts:718-767]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/components/accesses/edit-account.tsx](client/components/accesses/edit-account.tsx)
- [client/components/settings/customization/index.tsx](client/components/settings/customization/index.tsx)
- [client/components/ui/account-select.tsx](client/components/ui/account-select.tsx)
- [client/components/ui/loading-button.tsx](client/components/ui/loading-button.tsx)
- [shared/locales/en.json](shared/locales/en.json)
- [shared/locales/es.json](shared/locales/es.json)
- [shared/locales/fr.json](shared/locales/fr.json)
- [shared/locales/tr.json](shared/locales/tr.json)

</details>



This document covers the core user interface components and patterns used in the Kresus frontend system. It focuses on reusable UI components, form patterns, localization systems, and account management interfaces that provide the interactive user experience.

For information about backend data handling and API integration, see [State Management](#5.1). For transaction-specific UI components, see [Transaction Management](#5.3). For reporting and analytics interfaces, see [Reports & Analytics](#5.4).

## Component Architecture Overview

The Kresus frontend employs a React-based component architecture with TypeScript, utilizing Redux for state management and a comprehensive localization system. Components are organized into reusable UI elements, form controls, and domain-specific interfaces.

```mermaid
graph TB
    subgraph "UI Component Hierarchy"
        App["React Application"]
        
        subgraph "Core UI Components"
            Form["Form Components"]
            Switch["Switch"]
            LoadingButton["LoadingButton"]
            DisplayIf["DisplayIf"]
            Popconfirm["Popconfirm"]
        end
        
        subgraph "Specialized Components"
            AccountSelect["AccountSelector"]
            AnyAccountSelect["AnyAccountSelector"]
            CustomLabelForm["CustomLabelForm"]
            GracePeriodForm["GracePeriodForm"]
            SetBalanceForm["SetBalanceForm"]
        end
        
        subgraph "Localization System"
            TranslateFn["translate ($t)"]
            LocaleFiles["shared/locales/*.json"]
            LocaleSelector["LocaleSelector"]
        end
        
        subgraph "State Integration"
            KresusState["useKresusState"]
            KresusDispatch["useKresusDispatch"]
            BanksStore["BanksStore"]
            SettingsStore["SettingsStore"]
        end
    end
    
    App --> Form
    App --> AccountSelect
    Form --> Switch
    Form --> LoadingButton
    Form --> DisplayIf
    
    CustomLabelForm --> Form
    GracePeriodForm --> Form
    SetBalanceForm --> Form
    
    AccountSelect --> AnyAccountSelect
    
    TranslateFn --> LocaleFiles
    LocaleSelector --> SettingsStore
    
    CustomLabelForm --> KresusState
    CustomLabelForm --> KresusDispatch
    AccountSelect --> BanksStore
```

Sources: [client/components/ui/account-select.tsx:1-155](), [client/components/ui/loading-button.tsx:1-44](), [client/components/accesses/edit-account.tsx:1-403](), [client/components/settings/customization/index.tsx:1-136]()

## Localization System

The Kresus application implements a comprehensive internationalization system supporting multiple languages through JSON-based locale files and a translation function.

```mermaid
graph LR
    subgraph "Translation Architecture"
        TranslateFunction["$t() function"]
        
        subgraph "Locale Files"
            FrenchLocale["shared/locales/fr.json"]
            EnglishLocale["shared/locales/en.json"]
            SpanishLocale["shared/locales/es.json"]
            TurkishLocale["shared/locales/tr.json"]
        end
        
        subgraph "Translation Keys Structure"
            ClientKeys["client.*"]
            GeneralKeys["client.general.*"]
            MenuKeys["client.menu.*"]
            SettingsKeys["client.settings.*"]
            AccessKeys["client.accesses.*"]
        end
        
        subgraph "UI Components"
            LocaleSelector["LocaleSelector"]
            FormLabels["Form Labels"]
            ButtonTexts["Button Texts"]
            ErrorMessages["Error Messages"]
        end
    end
    
    TranslateFunction --> FrenchLocale
    TranslateFunction --> EnglishLocale
    TranslateFunction --> SpanishLocale
    TranslateFunction --> TurkishLocale
    
    ClientKeys --> GeneralKeys
    ClientKeys --> MenuKeys
    ClientKeys --> SettingsKeys
    ClientKeys --> AccessKeys
    
    LocaleSelector --> TranslateFunction
    FormLabels --> TranslateFunction
    ButtonTexts --> TranslateFunction
    ErrorMessages --> TranslateFunction
```

### Translation Key Patterns

| Key Pattern | Purpose | Example |
|-------------|---------|---------|
| `client.general.*` | Common UI elements | `client.general.save`, `client.general.cancel` |
| `client.menu.*` | Navigation elements | `client.menu.accesses`, `client.menu.transactions` |
| `client.settings.*` | Settings interface | `client.settings.custom_label` |
| `client.accesses.*` | Account management | `client.accesses.edit_account_form_title` |
| `client.form-row.*` | Form components | `client.form-row.optional` |

The translation function `$t()` is imported and used throughout components to provide localized text. Components access translations using dot-notation keys that correspond to the nested JSON structure in locale files.

Sources: [shared/locales/fr.json:1-1000](), [shared/locales/en.json:1-1000](), [shared/locales/es.json:1-500](), [shared/locales/tr.json:1-500](), [client/components/settings/customization/index.tsx:81-83]()

## Core UI Components

### Form Components

The form system provides structured input layouts with labels, help text, and validation feedback. The `Form` component serves as a container with specialized input wrappers.

```mermaid
graph TB
    subgraph "Form Component Structure"
        FormComponent["Form"]
        FormInput["Form.Input"]
        FormToolbar["Form.Toolbar"]
        
        subgraph "Input Types"
            TextInput["UncontrolledTextInput"]
            AmountInput["AmountInput"]
            SwitchComponent["Switch"]
            SelectComponent["select elements"]
        end
        
        subgraph "Form Properties"
            LabelProp["label"]
            HelpProp["help"]
            OptionalProp["optional"]
            InlineProp["inline"]
            SubProp["sub"]
        end
    end
    
    FormComponent --> FormInput
    FormComponent --> FormToolbar
    
    FormInput --> TextInput
    FormInput --> AmountInput
    FormInput --> SwitchComponent
    FormInput --> SelectComponent
    
    FormInput --> LabelProp
    FormInput --> HelpProp
    FormInput --> OptionalProp
    FormInput --> InlineProp
    FormInput --> SubProp
```

Form inputs support various configuration options:
- `label`: Displayed label text
- `help`: Additional help text displayed below the input
- `optional`: Indicates optional fields
- `inline`: Controls layout orientation
- `sub`: Additional content displayed alongside the input

Sources: [client/components/accesses/edit-account.tsx:62-84](), [client/components/accesses/edit-account.tsx:109-117](), [client/components/settings/customization/index.tsx:69-130]()

### Interactive Components

#### LoadingButton

The `LoadingButton` component provides visual feedback during asynchronous operations with loading states and disabled states.

```mermaid
graph LR
    subgraph "LoadingButton States"
        IdleState["Idle State"]
        LoadingState["Loading State"]
        DisabledState["Disabled State"]
        
        subgraph "Visual Elements"
            ButtonText["Button Text"]
            SpinnerIcon["fa-spinner icon"]
            ButtonClasses["CSS Classes"]
        end
    end
    
    IdleState --> LoadingState
    LoadingState --> IdleState
    LoadingState --> SpinnerIcon
    IdleState --> ButtonText
    LoadingState --> ButtonText
    DisabledState --> ButtonText
```

The component accepts these key properties:
- `isLoading`: Controls spinner visibility and button state
- `disabled`: Additional disable control independent of loading
- `onClick`: Async callback function
- `className`: Additional CSS classes
- `label`: Button text content

Sources: [client/components/ui/loading-button.tsx:6-43](), [client/components/accesses/edit-account.tsx:72-81]()

#### Switch Component

The `Switch` component provides toggle functionality with accessibility support through ARIA labels and change callbacks.

Sources: [client/components/settings/customization/index.tsx:89-94](), [client/components/accesses/edit-account.tsx:328-333]()

## Account Management Components

### Account Selection Interface

The account selection system provides dropdown interfaces for choosing accounts across different contexts with filtering and access control.

```mermaid
graph TB
    subgraph "Account Selection Components"
        AnyAccountSelector["AnyAccountSelector"]
        AccountSelector["AccountSelector"]
        
        subgraph "Selection Options"
            AccessFilter["accessId filter"]
            ExcludeFilter["exclude array"]
            IncludeNone["includeNone option"]
            HideAccessLabel["hideAccessLabel"]
        end
        
        subgraph "Data Sources"
            BanksStore["BanksStore.accountById"]
            AccessStore["BanksStore.accessById"]
            AccountList["accounts array"]
        end
        
        subgraph "Display Logic"
            LabelGeneration["displayLabel() + access prefix"]
            OptionGeneration["option elements"]
            NoneOption["None option"]
        end
    end
    
    AnyAccountSelector --> AccountSelector
    AnyAccountSelector --> AccessFilter
    AnyAccountSelector --> ExcludeFilter
    
    AccountSelector --> IncludeNone
    AccountSelector --> HideAccessLabel
    AccountSelector --> AccountList
    
    AccountSelector --> BanksStore
    AccountSelector --> AccessStore
    AccountSelector --> LabelGeneration
    
    LabelGeneration --> OptionGeneration
    IncludeNone --> NoneOption
```

The `AnyAccountSelector` component filters accounts based on:
- `accessId`: Limits selection to specific access
- `exclude`: Array of account IDs to exclude
- `includeNone`: Adds "None" option with value -1

The component generates account labels combining access names and account names, with configurable prefixes based on context.

Sources: [client/components/ui/account-select.tsx:29-154](), [client/components/accesses/edit-account.tsx:347-354](), [client/components/settings/customization/index.tsx:74-79]()

### Account Editing Interface

The account editing interface provides comprehensive account management through specialized form components that handle different aspects of account configuration.

```mermaid
graph TB
    subgraph "Account Editing Components"
        EditAccountMain["Edit Account Main Component"]
        
        subgraph "Form Sections"
            CustomLabelForm["CustomLabelForm"]
            GracePeriodForm["GracePeriodForm"]
            SetBalanceForm["SetBalanceForm"]
            MergeSection["Account Merge Section"]
            DangerZone["Danger Zone"]
        end
        
        subgraph "Actions"
            UpdateAccount["updateAccount callback"]
            DeleteAccount["onDeleteAccount"]
            SyncAccount["SyncAccount component"]
            MergeValidate["handleMergeValidate"]
        end
        
        subgraph "State Management"
            AccountState["account state"]
            AccessState["access state"]
            MergeTargetState["mergeTargetAccountId"]
            LoadingState["isMergingAccounts"]
        end
    end
    
    EditAccountMain --> CustomLabelForm
    EditAccountMain --> GracePeriodForm
    EditAccountMain --> SetBalanceForm
    EditAccountMain --> MergeSection
    EditAccountMain --> DangerZone
    
    CustomLabelForm --> UpdateAccount
    GracePeriodForm --> UpdateAccount
    SetBalanceForm --> UpdateAccount
    
    MergeSection --> MergeValidate
    DangerZone --> DeleteAccount
    DangerZone --> SyncAccount
    
    UpdateAccount --> AccountState
    MergeValidate --> MergeTargetState
    MergeValidate --> LoadingState
```

#### Custom Label Management

The `CustomLabelForm` component allows users to set personalized names for accounts, providing an `UncontrolledTextInput` that submits changes through the `saveCustomLabel` callback using the `updateAccount` pattern.

#### Grace Period Configuration

The `GracePeriodForm` handles import delay settings, allowing users to configure how many days to wait before importing transactions. It maintains temporary state and validates numeric input before applying changes.

#### Balance Setting

The `SetBalanceForm` appears conditionally for disabled accesses or orphan accounts, providing manual balance override capability through an `AmountInput` component with sign control.

Sources: [client/components/accesses/edit-account.tsx:86-117](), [client/components/accesses/edit-account.tsx:36-84](), [client/components/accesses/edit-account.tsx:148-179](), [client/components/accesses/edit-account.tsx:339-369]()

## Integration Patterns

### State Integration

Components integrate with the Redux store through standardized hooks that provide type-safe access to application state and dispatch functions.

```mermaid
graph LR
    subgraph "State Integration Pattern"
        Component["React Component"]
        
        subgraph "Hooks"
            UseKresusState["useKresusState"]
            UseKresusDispatch["useKresusDispatch"]
        end
        
        subgraph "Store Modules"
            BanksStore["BanksStore"]
            SettingsStore["SettingsStore"]
            UiStore["UiStore"]
        end
        
        subgraph "Actions"
            UpdateActions["update actions"]
            DeleteActions["delete actions"]
            SyncActions["sync actions"]
        end
    end
    
    Component --> UseKresusState
    Component --> UseKresusDispatch
    
    UseKresusState --> BanksStore
    UseKresusState --> SettingsStore
    UseKresusState --> UiStore
    
    UseKresusDispatch --> UpdateActions
    UseKresusDispatch --> DeleteActions
    UseKresusDispatch --> SyncActions
```

### Error Handling

Components use custom hooks for error handling:
- `useNotifyError`: Wraps callbacks with error notification
- `useSyncError`: Handles synchronization-specific errors
- `notify.success` and `notify.error`: User feedback functions

### Form Submission Patterns

Form components follow consistent patterns:
1. Maintain local state for temporary values
2. Validate input before submission
3. Use loading states during async operations
4. Provide user feedback on completion
5. Reset or update state based on results

Sources: [client/components/accesses/edit-account.tsx:24-30](), [client/components/accesses/edit-account.tsx:91-108](), [client/components/settings/customization/index.tsx:32-65]()

---

# Page: Transaction Management

# Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/components/accesses/accesses.css](client/components/accesses/accesses.css)
- [client/components/duplicates/index.tsx](client/components/duplicates/index.tsx)
- [client/components/recurring-transactions/account-recurring-transactions-list.tsx](client/components/recurring-transactions/account-recurring-transactions-list.tsx)
- [client/components/recurring-transactions/edit-recurring-transaction.tsx](client/components/recurring-transactions/edit-recurring-transaction.tsx)
- [client/components/recurring-transactions/form.tsx](client/components/recurring-transactions/form.tsx)
- [client/components/recurring-transactions/index.tsx](client/components/recurring-transactions/index.tsx)
- [client/components/recurring-transactions/new-recurring-transaction.tsx](client/components/recurring-transactions/new-recurring-transaction.tsx)
- [client/components/recurring-transactions/recurring-transaction-item.tsx](client/components/recurring-transactions/recurring-transaction-item.tsx)
- [client/components/transactions/create.tsx](client/components/transactions/create.tsx)
- [client/components/transactions/details.tsx](client/components/transactions/details.tsx)
- [client/main.tsx](client/main.tsx)
- [client/urls.ts](client/urls.ts)

</details>



This document covers the client-side transaction management functionality in Kresus, including transaction creation, editing, recurring transactions, and duplicate detection. It focuses on the React components, user workflows, and state management patterns for transaction-related operations.

For backend transaction processing and API endpoints, see [API Controllers](#4.1). For database transaction models and persistence, see [Data Models](#4.3).

## Overview

The transaction management system provides comprehensive functionality for handling financial transactions through several key components:

- **Transaction Creation**: Manual transaction entry with form validation
- **Transaction Details**: Viewing and editing individual transaction properties  
- **Recurring Transactions**: Automated transaction templates and scheduling
- **Duplicate Management**: Detection and merging of duplicate transactions

The system follows a Redux-based architecture with dedicated UI components for each workflow, integrated with the broader account and category management systems.

## Component Architecture

```mermaid
graph TB
    subgraph "Transaction Management Components"
        CreateTransaction["CreateTransaction<br/>create.tsx"]
        TransactionDetails["TransactionDetails<br/>details.tsx"]
        
        subgraph "Recurring Transactions"
            RTIndex["RecurringTransactions<br/>index.tsx"]
            RTList["AccountRecurringTransactionsList<br/>account-recurring-transactions-list.tsx"]
            RTNew["NewRecurringTransaction<br/>new-recurring-transaction.tsx"]
            RTEdit["EditRecurringTransaction<br/>edit-recurring-transaction.tsx"]
            RTForm["SharedForm<br/>form.tsx"]
            RTItem["RecurringTransactionItem<br/>recurring-transaction-item.tsx"]
        end
        
        subgraph "Duplicate Management"
            Duplicates["Duplicates<br/>duplicates/index.tsx"]
            DuplicateItem["Pair<br/>duplicates/item.tsx"]
            MergeAll["MergeAll<br/>duplicates/merge-all.tsx"]
        end
    end
    
    subgraph "Shared Components"
        CategorySelect["CategorySelect<br/>reports/category-select.tsx"]
        TypeSelect["TypeSelect<br/>reports/type-select.tsx"]
        AmountInput["AmountInput<br/>ui/amount-input.tsx"]
        DatePicker["ValidatedDatePicker<br/>ui/validated-date-picker.tsx"]
    end
    
    subgraph "State Management"
        BanksStore["BanksStore<br/>store/banks"]
        Redux["Redux Store<br/>store/index"]
    end
    
    CreateTransaction --> CategorySelect
    CreateTransaction --> TypeSelect
    CreateTransaction --> AmountInput
    CreateTransaction --> DatePicker
    CreateTransaction --> BanksStore
    
    TransactionDetails --> CategorySelect
    TransactionDetails --> TypeSelect
    TransactionDetails --> BanksStore
    
    RTNew --> RTForm
    RTEdit --> RTForm
    RTForm --> TypeSelect
    RTForm --> AmountInput
    
    RTList --> RTItem
    RTIndex --> RTList
    RTIndex --> RTNew
    RTIndex --> RTEdit
    
    Duplicates --> DuplicateItem
    Duplicates --> MergeAll
    
    BanksStore --> Redux
```

**Sources:** [client/components/transactions/create.tsx:1-155](), [client/components/transactions/details.tsx:1-204](), [client/components/recurring-transactions/index.tsx:1-29](), [client/components/duplicates/index.tsx:1-257]()

## Transaction Creation

The `CreateTransaction` component provides a form interface for manually creating new transactions with comprehensive validation and user experience features.

### Create Transaction Workflow

```mermaid
sequenceDiagram
    participant User as "User"
    participant CreateTx as "CreateTransaction"
    participant BanksStore as "BanksStore" 
    participant API as "Backend API"
    participant History as "React Router"
    
    User->>CreateTx: "Navigate to /create"
    CreateTx->>CreateTx: "Initialize form state"
    Note over CreateTx: "Set tomorrow as default date"
    
    User->>CreateTx: "Fill form fields"
    Note over User,CreateTx: "Amount, Label, Date, Category, Type, Account"
    
    User->>CreateTx: "Submit form"
    CreateTx->>CreateTx: "Validate required fields"
    
    alt Valid Form Data
        CreateTx->>BanksStore: "dispatch(createTransaction)"
        BanksStore->>API: "POST /api/transactions"
        API-->>BanksStore: "Transaction created"
        BanksStore-->>CreateTx: "Success response"
        CreateTx->>History: "Push to reports URL"
    else Invalid Form Data
        CreateTx->>User: "Display validation errors"
    end
    
    alt API Error
        API-->>BanksStore: "Error response"
        BanksStore-->>CreateTx: "Error thrown"
        CreateTx->>User: "Display error notification"
    end
```

### Form State Management

The create transaction component manages form state using React hooks with proper validation:

| Field | State Hook | Validation | Default Value |
|-------|------------|------------|---------------|
| `date` | `useState<Date>` | Required, not null | Tomorrow |
| `label` | `useState<string>` | Required, non-empty | null |
| `amount` | `useState<number>` | Required, valid number | null |
| `categoryId` | `useState<number>` | Optional | `NONE_CATEGORY_ID` |
| `type` | `useState<string>` | Required | `UNKNOWN_TRANSACTION_TYPE` |
| `accountId` | `useState<number>` | Required | First account ID |

The form submission is controlled by the `allowSubmit` computed value: [client/components/transactions/create.tsx:73]()

```typescript
const allowSubmit = date && label && label.trim().length && amount && !Number.isNaN(amount);
```

**Sources:** [client/components/transactions/create.tsx:27-155](), [client/urls.ts:39-44]()

## Transaction Details and Editing

The `TransactionDetails` component provides comprehensive transaction viewing and editing capabilities with inline form controls and related actions.

### Transaction Details Features

```mermaid
graph LR
    subgraph "Transaction Details View"
        RawLabel["Raw Label<br/>(Read-only)"]
        CustomLabel["Custom Label<br/>(Editable)"]
        Date["Date<br/>(Editable)"]
        Amount["Amount<br/>(Read-only)"]
        Category["Category<br/>(Editable + Rule Creation)"]
        Type["Type<br/>(Editable)"]
        BudgetDate["Budget Date<br/>(Editable)"]
    end
    
    subgraph "Related Actions"
        CreateRule["Create Categorization Rule<br/>rulesUrl.predefinedNew"]
        CreateRecurring["Create Recurring Transaction<br/>newAccountRecurringTransaction"]
        DeleteTx["Delete Transaction<br/>BanksStore.deleteTransaction"]
    end
    
    subgraph "Navigation"
        BackToReports["Back to Reports<br/>reports.url(driver)"]
        DuplicatesLink["Duplicates Warning<br/>duplicates.url(driver)"]
    end
    
    CustomLabel --> CreateRule
    Date --> CreateRecurring
    Amount --> CreateRecurring
    Type --> CreateRecurring
    
    Category --> CreateRule
    DeleteTx --> BackToReports
    DeleteTx --> DuplicatesLink
```

### Editable Components Integration

The transaction details view uses several specialized editable components:

- **Label Editing**: `Label` component with `forceEditMode={true}` [client/components/transactions/details.tsx:88]()
- **Date Editing**: `DateComponent` for transaction date modification [client/components/transactions/details.tsx:92]()
- **Category Selection**: `CategorySelect` with rule creation integration [client/components/transactions/details.tsx:115]()
- **Type Selection**: `TransactionTypeSelect` for transaction type [client/components/transactions/details.tsx:119-122]()
- **Budget Date**: `BudgetDateComponent` for budget period assignment [client/components/transactions/details.tsx:129]()

**Sources:** [client/components/transactions/details.tsx:26-204](), [client/urls.ts:39-44]()

## Recurring Transactions

The recurring transactions system enables users to create template transactions that occur on predictable schedules, with comprehensive CRUD operations and flexible scheduling options.

### Recurring Transaction Architecture

```mermaid
graph TB
    subgraph "Routing Layer"
        RTRouter["RecurringTransactions Router<br/>index.tsx"]
    end
    
    subgraph "List Management"
        RTListAll["List (All Accounts)<br/>list.tsx"]
        RTListAccount["AccountRecurringTransactionsList<br/>account-recurring-transactions-list.tsx"]
        RTItem["RecurringTransactionItem<br/>recurring-transaction-item.tsx"]
    end
    
    subgraph "CRUD Operations"
        RTNew["NewRecurringTransaction<br/>new-recurring-transaction.tsx"]
        RTEdit["EditRecurringTransaction<br/>edit-recurring-transaction.tsx"]
        RTForm["SharedForm<br/>form.tsx"]
    end
    
    subgraph "State Management"
        BanksStoreRT["BanksStore Recurring<br/>getRecurringTransactionsByAccountId<br/>createRecurringTransaction<br/>updateRecurringTransaction<br/>deleteRecurringTransaction"]
    end
    
    RTRouter --> RTListAll
    RTRouter --> RTListAccount
    RTRouter --> RTNew
    RTRouter --> RTEdit
    
    RTListAccount --> RTItem
    RTItem --> RTEdit
    RTItem --> BanksStoreRT
    
    RTNew --> RTForm
    RTEdit --> RTForm
    RTForm --> BanksStoreRT
    
    RTListAccount --> RTNew
```

### Recurring Transaction Data Model

The recurring transaction form manages complex scheduling data:

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| `label` | `string` | Transaction description | Required, non-empty |
| `type` | `string` | Transaction type | Defaults to `UNKNOWN_TRANSACTION_TYPE` |
| `amount` | `number` | Transaction amount | Required, valid number |
| `dayOfMonth` | `number` | Day of month (1-31) | Required, 1-31 range |
| `listOfMonths` | `string` | Month selection | "all" or "1;3;5" format |

### Month Selection Logic

The recurring transaction form implements sophisticated month selection: [client/components/recurring-transactions/form.tsx:49-64]()

```typescript
let predefinedListOfMonths: MultiSelectOptionProps[] = [];
if (initialValues.listOfMonths) {
    if (initialValues.listOfMonths === 'all') {
        predefinedListOfMonths = monthsList;
    } else {
        predefinedListOfMonths = initialValues.listOfMonths
            .split(';')
            .map(v => monthsList.find(m => m.value === parseInt(v, 10)))
            .filter(m => typeof m !== 'undefined') as MultiSelectOptionProps[];
    }
}
```

**Sources:** [client/components/recurring-transactions/form.tsx:1-189](), [client/components/recurring-transactions/new-recurring-transaction.tsx:1-96](), [client/components/recurring-transactions/account-recurring-transactions-list.tsx:1-108]()

## Duplicate Transaction Management

The duplicate detection system automatically identifies potential duplicate transactions and provides tools for merging or managing them.

### Duplicate Detection Algorithm

```mermaid
flowchart TD
    Start["Start Duplicate Detection"] --> GetTransactions["Get Transactions by Account<br/>BanksStore.transactionIdsByAccountId"]
    GetTransactions --> SortByAmount["Sort Transactions by Amount<br/>O(n log n)"]
    SortByAmount --> CompareLoop["Compare Adjacent Transactions<br/>Same Amount"]
    
    CompareLoop --> CheckAmount{"Amount Match?"}
    CheckAmount -->|No| NextTransaction["Move to Next"]
    CheckAmount -->|Yes| CheckDateDiff["Calculate Date Difference<br/>Math.abs(tr.date - next.date)"]
    
    CheckDateDiff --> CheckThreshold{"Date Diff <= Threshold?"}
    CheckThreshold -->|No| NextTransaction
    CheckThreshold -->|Yes| CheckImportDate{"Different Import Dates?"}
    
    CheckImportDate -->|No| NextTransaction
    CheckImportDate -->|Yes| AddToPairs["Add to Duplicate Pairs<br/>similar.push([tr, next])"]
    
    AddToPairs --> NextTransaction
    NextTransaction --> MoreTransactions{"More Transactions?"}
    MoreTransactions -->|Yes| CompareLoop
    MoreTransactions -->|No| ApplyFilters["Apply Custom Field Filters<br/>ignoreDifferentCustomFields"]
    
    ApplyFilters --> SortByImportDate["Sort by Latest Import Date"]
    SortByImportDate --> Return["Return Duplicate Pairs"]
```

### Duplicate Detection Configuration

The system uses configurable thresholds and filtering options:

| Setting | Purpose | Default | Options |
|---------|---------|---------|---------|
| `DUPLICATE_THRESHOLD` | Time window for duplicates | 24 hours | 24, 48, 72, 96, 168, 336 hours |
| `DUPLICATE_IGNORE_DIFFERENT_CUSTOM_FIELDS` | Filter by custom fields | true | boolean |

The threshold suite provides preset values: [client/components/duplicates/index.tsx:127-128]()

```typescript
const THRESHOLDS_SUITE = [24, 24 * 2, 24 * 3, 24 * 4, 24 * 7, 24 * 14];
```

### Duplicate Filtering Logic

Advanced filtering considers transaction metadata: [client/components/duplicates/index.tsx:109-122]()

```typescript
if (ignoreDifferentCustomFields) {
    similar = similar.filter(([tr, next]) => {
        return (
            (!tr.customLabel || !next.customLabel || tr.customLabel === next.customLabel) &&
            (tr.type === UNKNOWN_TRANSACTION_TYPE ||
                next.type === UNKNOWN_TRANSACTION_TYPE ||
                tr.type === next.type) &&
            (tr.categoryId === NONE_CATEGORY_ID ||
                next.categoryId === NONE_CATEGORY_ID ||
                tr.categoryId === next.categoryId)
        );
    });
}
```

**Sources:** [client/components/duplicates/index.tsx:42-125](), [client/components/duplicates/index.tsx:144-249]()

## State Management Integration

Transaction management integrates with the Redux store through `BanksStore` actions and selectors, providing consistent state updates across all transaction operations.

### Key Store Actions

| Action | Purpose | Parameters | Side Effects |
|--------|---------|------------|--------------|
| `createTransaction` | Create new transaction | Transaction data object | Updates transaction list, triggers re-render |
| `deleteTransaction` | Remove transaction | `transactionId: number` | Removes from store, updates balances |
| `createRecurringTransaction` | Create recurring template | Account ID + recurring data | Adds to recurring list |
| `updateRecurringTransaction` | Modify recurring template | Updated recurring object | Updates recurring list |
| `deleteRecurringTransaction` | Remove recurring template | Recurring transaction object | Removes from recurring list |

### State Selectors

The system uses optimized selectors for data retrieval: [client/components/duplicates/index.tsx:90-96]()

```typescript
const findRedundantPairsIds = createSelector(
    (state: GlobalState, currentAccountId: number) =>
        BanksStore.transactionIdsByAccountId(state.banks, currentAccountId),
    (state: GlobalState) => SettingsStore.get(state.settings, DUPLICATE_THRESHOLD),
    (transactionIds: number[], threshold: string) =>
        findRedundantPairsIdsNoFields(transactionIds, threshold)
);
```

**Sources:** [client/store/banks](), [client/components/transactions/create.tsx:52-71](), [client/components/duplicates/index.tsx:90-96]()

---

# Page: Reports & Analytics

# Reports & Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/components/categories/delete-form.tsx](client/components/categories/delete-form.tsx)
- [client/components/categories/form.tsx](client/components/categories/form.tsx)
- [client/components/categories/item.tsx](client/components/categories/item.tsx)
- [client/components/categories/list.tsx](client/components/categories/list.tsx)
- [client/components/reports/index.tsx](client/components/reports/index.tsx)
- [client/components/reports/item.tsx](client/components/reports/item.tsx)
- [client/components/reports/reports.css](client/components/reports/reports.css)
- [client/components/ui/button-link.tsx](client/components/ui/button-link.tsx)
- [client/components/ui/discovery-message.tsx](client/components/ui/discovery-message.tsx)
- [client/components/ui/display-if.tsx](client/components/ui/display-if.tsx)
- [client/components/ui/swipeable-table.css](client/components/ui/swipeable-table.css)
- [client/components/ui/use-swipe.tsx](client/components/ui/use-swipe.tsx)

</details>



The Reports & Analytics system provides comprehensive transaction reporting, filtering, and analysis capabilities within the Kresus application. This system enables users to view, search, and analyze their financial transactions through an interactive interface that supports both desktop and mobile experiences. For transaction creation and editing workflows, see [Transaction Management](#5.3).

## Overview

The reports system centers around the `Reports` component, which orchestrates transaction display, filtering, search functionality, and summary calculations. The system is designed for performance with infinite scrolling and responsive design patterns that adapt to different screen sizes.

**Core Reports Architecture**

```mermaid
graph TB
    subgraph "Reports System"
        Reports["Reports Component<br/>client/components/reports/index.tsx"]
        SearchComponent["SearchComponent<br/>reports/search"]
        BulkEditComponent["BulkEditComponent<br/>reports/bulkedit"]
        TransactionItem["TransactionItem<br/>reports/item.tsx"]
        SwipeableTransactionItem["SwipeableTransactionItem<br/>reports/item.tsx"]
    end
    
    subgraph "UI Infrastructure"
        InfiniteList["InfiniteList<br/>ui/infinite-list"]
        SwipeDetection["useTableRowSwipeDetection<br/>ui/use-swipe.tsx"]
        DisplayIf["DisplayIf Components<br/>ui/display-if.tsx"]
    end
    
    subgraph "State Management"
        BanksStore["BanksStore<br/>store/banks"]
        UiStore["UiStore<br/>store/ui"]
        SettingsStore["SettingsStore<br/>store/settings"]
    end
    
    subgraph "Data Processing"
        FilterLogic["Transaction Filtering<br/>filteredTransactionIds"]
        SummaryCalculations["Summary Calculations<br/>computeTotal, computeMinMax"]
        DateSeparators["Month/Year Separators<br/>filteredTransactionsItems"]
    end
    
    Reports --> SearchComponent
    Reports --> BulkEditComponent
    Reports --> TransactionItem
    Reports --> SwipeableTransactionItem
    Reports --> InfiniteList
    
    SwipeableTransactionItem --> SwipeDetection
    Reports --> DisplayIf
    
    Reports --> BanksStore
    Reports --> UiStore
    Reports --> SettingsStore
    
    Reports --> FilterLogic
    Reports --> SummaryCalculations
    Reports --> DateSeparators
    
    FilterLogic --> BanksStore
    SummaryCalculations --> BanksStore
```

Sources: [client/components/reports/index.tsx:1-608](), [client/components/reports/item.tsx:1-243](), [client/components/ui/use-swipe.tsx:1-241]()

## Transaction Display System

The transaction display system uses an infinite scrolling mechanism to efficiently render large numbers of transactions while maintaining responsive performance.

**Transaction Display Data Flow**

```mermaid
sequenceDiagram
    participant Driver as "Driver Context"
    participant Reports as "Reports Component"
    participant BanksStore as "BanksStore"
    participant InfiniteList as "InfiniteList"
    participant TransactionItem as "TransactionItem"
    
    Driver->>Reports: "getTransactionsIds(state)"
    Reports->>BanksStore: "transactionById(state.banks, id)"
    Reports->>Reports: "Filter & sort transactions"
    Reports->>Reports: "Insert month/year separators"
    Reports->>InfiniteList: "Render visible items"
    InfiniteList->>TransactionItem: "renderItems(items, low, high)"
    TransactionItem->>BanksStore: "Get transaction details"
    TransactionItem-->>Reports: "Rendered transaction row"
```

Sources: [client/components/reports/index.tsx:82-200](), [client/components/ui/infinite-list.tsx]()

### Transaction Item Rendering

The system renders two types of transaction items based on screen size:

| Component | Usage | Key Features |
|-----------|-------|--------------|
| `TransactionItem` | Desktop/tablet view | Full column display, inline editing, bulk edit checkboxes |
| `SwipeableTransactionItem` | Mobile view | Touch gestures, swipe actions for details/delete |

**Transaction Item Components**

```mermaid
graph LR
    subgraph "Transaction Rendering"
        TransactionItem["TransactionItem<br/>Ref-based component"]
        SwipeableTransactionItem["SwipeableTransactionItem<br/>Touch-enabled wrapper"]
        BudgetIcon["BudgetIcon<br/>Budget date indicator"]
        LabelComponent["LabelComponent<br/>Editable transaction label"]
        TypeSelect["TransactionTypeSelect<br/>Editable type dropdown"]
        CategorySelect["CategorySelect<br/>Editable category dropdown"]
    end
    
    subgraph "Mobile Interactions"
        SwipeDetection["useTableRowSwipeDetection<br/>Touch gesture handling"]
        SwipeActions["Swipe Actions<br/>Delete & Details"]
    end
    
    SwipeableTransactionItem --> TransactionItem
    SwipeableTransactionItem --> SwipeDetection
    SwipeDetection --> SwipeActions
    
    TransactionItem --> BudgetIcon
    TransactionItem --> LabelComponent
    TransactionItem --> TypeSelect
    TransactionItem --> CategorySelect
```

Sources: [client/components/reports/item.tsx:53-214](), [client/components/reports/item.tsx:216-242](), [client/components/ui/use-swipe.tsx:182-240]()

### Infinite Scrolling Implementation

The infinite scrolling system optimizes performance by rendering only visible transactions plus a ballast buffer:

- **Container ID**: `content-container` [client/components/reports/index.tsx:36]()
- **Item Height**: Calculated based on screen size via `getTransactionHeight()` [client/components/reports/index.tsx:30-32]()
- **Ballast Items**: `NUM_ITEM_BALLAST = 10` for smooth scrolling [client/components/reports/index.tsx:35]()

## Search and Filtering System

The search system provides comprehensive filtering capabilities across multiple transaction attributes with real-time updates.

**Search Filter Architecture**

```mermaid
graph TB
    subgraph "Search Interface"
        SearchButton["SearchButton<br/>Toggle search panel"]
        SearchComponent["SearchComponent<br/>Filter form inputs"]
        SearchFields["Search Fields<br/>UiStore.getSearchFields"]
    end
    
    subgraph "Filter Processing"
        FilterLogic["Filter Logic<br/>filteredTransactionIds calculation"]
        CategoryFilter["Category Filter<br/>search.categoryIds"]
        TypeFilter["Type Filter<br/>search.type"]
        AmountFilter["Amount Range<br/>search.amountLow/High"]
        DateFilter["Date Range<br/>search.dateLow/High"]
        KeywordFilter["Keyword Search<br/>search.keywords"]
    end
    
    subgraph "Text Matching"
        LocaleContains["localeContains()<br/>Normalized text search"]
        LabelSearch["Label Matching<br/>customLabel, label, rawLabel"]
    end
    
    SearchButton --> SearchComponent
    SearchComponent --> SearchFields
    SearchFields --> FilterLogic
    
    FilterLogic --> CategoryFilter
    FilterLogic --> TypeFilter
    FilterLogic --> AmountFilter
    FilterLogic --> DateFilter
    FilterLogic --> KeywordFilter
    
    KeywordFilter --> LocaleContains
    LocaleContains --> LabelSearch
```

Sources: [client/components/reports/index.tsx:84-135](), [client/components/reports/index.tsx:521-548](), [client/components/reports/search.tsx]()

### Filter Criteria

The filtering system supports the following criteria:

| Filter Type | Implementation | Location |
|-------------|----------------|-----------|
| **Category** | `search.categoryIds.includes(t.categoryId)` | [client/components/reports/index.tsx:98-100]() |
| **Transaction Type** | `t.type !== search.type` | [client/components/reports/index.tsx:101-103]() |
| **Amount Range** | `t.amount < search.amountLow` / `t.amount > search.amountHigh` | [client/components/reports/index.tsx:104-109]() |
| **Date Range** | `t.date < search.dateLow` / `t.date > search.dateHigh` | [client/components/reports/index.tsx:110-115]() |
| **Keywords** | `localeContains()` with normalized text matching | [client/components/reports/index.tsx:116-131]() |

### Text Search Implementation

The keyword search uses a sophisticated text matching algorithm that:

1. **Normalizes** text using Unicode NFKC normalization
2. **Searches** across `customLabel`, `label`, and `rawLabel` fields  
3. **Handles** locale-specific character comparisons
4. **Skips** word boundaries when partial matches fail

Sources: [client/components/reports/index.tsx:521-548]()

## Summary Calculations

The reports system provides real-time financial summaries based on filtered transactions.

**Summary Calculation Pipeline**

```mermaid
graph LR
    subgraph "Input Data"
        FilteredIds["filteredTransactionIds<br/>Array of transaction IDs"]
        WellTransactionIds["wellTransactionIds<br/>Current month or filtered"]
    end
    
    subgraph "Calculation Functions"
        ComputeTotal["computeTotal()<br/>Sum with filter function"]
        ComputeMinMax["computeMinMax()<br/>Amount range calculation"]
        FilterThisMonth["filterTransactionsThisMonth()<br/>Current month filter"]
    end
    
    subgraph "Summary Values"
        PositiveSum["positiveSumNum<br/>Income total"]
        NegativeSum["negativeSumNum<br/>Expense total"]
        WellSum["wellSumNum<br/>Net total"]
        MinMaxAmounts["minAmount, maxAmount<br/>Range for search inputs"]
    end
    
    FilteredIds --> ComputeTotal
    FilteredIds --> ComputeMinMax
    FilteredIds --> FilterThisMonth
    
    ComputeTotal --> PositiveSum
    ComputeTotal --> NegativeSum
    ComputeTotal --> WellSum
    ComputeMinMax --> MinMaxAmounts
    
    FilterThisMonth --> WellTransactionIds
```

Sources: [client/components/reports/index.tsx:144-150](), [client/components/reports/index.tsx:566-606]()

### Calculation Functions

The system uses several utility functions for financial calculations:

- **`computeTotal()`**: Sums transaction amounts with a filter predicate [client/components/reports/index.tsx:588-606]()
- **`computeMinMax()`**: Determines amount range for UI controls [client/components/reports/index.tsx:566-586]()
- **`filterTransactionsThisMonth()`**: Filters to current month transactions [client/components/reports/index.tsx:551-564]()

## Mobile Swipe Interactions

The mobile interface provides intuitive swipe gestures for common transaction actions.

**Swipe Gesture System**

```mermaid
graph TB
    subgraph "Swipe Detection"
        SwipeHook["useTableRowSwipeDetection<br/>Touch event handler"]
        TouchStart["onTouchStart<br/>Initialize swipe state"]
        TouchMove["onTouchMove<br/>Track delta movement"]
        TouchEnd["onTouchEnd<br/>Execute action"]
    end
    
    subgraph "Swipe Actions"
        SwipeLeft["Swipe Left<br/>Delete transaction"]
        SwipeRight["Swipe Right<br/>View details"]
        SwipeThreshold["meaningfulSwipeThreshold<br/>50px minimum"]
    end
    
    subgraph "Visual Feedback"
        SwipedClass["'swiped' CSS class<br/>Visual state"]
        EffectiveClass["'swiped-effective' CSS class<br/>Action preview"]
        CellTranslation["td.style.translate<br/>Cell movement"]
    end
    
    SwipeHook --> TouchStart
    TouchStart --> TouchMove
    TouchMove --> TouchEnd
    
    TouchEnd --> SwipeLeft
    TouchEnd --> SwipeRight
    SwipeLeft --> SwipeThreshold
    SwipeRight --> SwipeThreshold
    
    TouchMove --> SwipedClass
    TouchMove --> EffectiveClass
    TouchMove --> CellTranslation
```

Sources: [client/components/ui/use-swipe.tsx:182-240](), [client/components/ui/swipeable-table.css:1-75]()

### Swipe Configuration

| Parameter | Value | Purpose |
|-----------|--------|---------|
| **Action Width** | `100px` | Width of swipe action areas |
| **Threshold** | `50px` | Minimum swipe distance for action |
| **Left Action** | Delete transaction | Destructive action with red styling |
| **Right Action** | View details | Navigation action with blue styling |

Sources: [client/components/ui/use-swipe.tsx:174-177](), [client/components/ui/swipeable-table.css:59-69]()

## Bulk Edit System

The bulk edit system allows users to perform batch operations on multiple transactions simultaneously.

**Bulk Edit Architecture**

```mermaid
graph LR
    subgraph "Bulk Edit State"
        BulkEditMode["inBulkEditMode<br/>Boolean toggle state"]
        SelectedSet["bulkEditSelectedSet<br/>Set of transaction IDs"]
        FilteredSelected["filteredSelectedTransactions<br/>Filtered selection"]
    end
    
    subgraph "Selection Controls"
        BulkEditButton["BulkEditButton<br/>Mode toggle"]
        SelectAllCheckbox["Select All Checkbox<br/>toggleAllBulkItems"]
        IndividualCheckbox["Individual Checkboxes<br/>toggleBulkItem"]
    end
    
    subgraph "Edit Operations"
        BulkEditComponent["BulkEditComponent<br/>Operation interface"]
        ApplyButton["Apply Changes<br/>Batch update"]
    end
    
    BulkEditButton --> BulkEditMode
    BulkEditMode --> SelectedSet
    SelectedSet --> FilteredSelected
    
    SelectAllCheckbox --> SelectedSet
    IndividualCheckbox --> SelectedSet
    
    FilteredSelected --> BulkEditComponent
    BulkEditComponent --> ApplyButton
```

Sources: [client/components/reports/index.tsx:219-271](), [client/components/reports/bulkedit.tsx]()

### Selection Management

The bulk edit selection system maintains consistency between the selected transaction set and the currently displayed transactions:

- **State Synchronization**: Filters selected IDs against currently visible transactions [client/components/reports/index.tsx:230-239]()
- **All Selection Logic**: Toggles between selecting all visible transactions or none [client/components/reports/index.tsx:250-255]()
- **Individual Toggle**: Adds/removes individual transactions from selection [client/components/reports/index.tsx:257-271]()

## Account Balance Display

The account summary section provides key financial metrics and synchronization status.

**Account Summary Components**

```mermaid
graph TB
    subgraph "Balance Display"
        MainBalance["Main Balance<br/>Current account balance"]
        LastCheckDate["Last Check Date<br/>Sync timestamp"]
        OutstandingSum["Outstanding Sum<br/>Future transactions"]
        FutureBalance["Future Balance<br/>Projected balance"]
    end
    
    subgraph "Data Sources"
        DriverBalance["driver.getBalance(state)<br/>Current balance"]
        DriverLastCheck["driver.getLastCheckDate(state)<br/>Last sync time"]
        DriverOutstanding["driver.getOutstandingSum(state)<br/>Pending amounts"]
        SettingsLimit["LIMIT_ONGOING_TO_CURRENT_MONTH<br/>Time scope setting"]
    end
    
    subgraph "Sync Controls"
        SyncButton["SyncButton<br/>Manual sync trigger"]
        SingleAccount["Single Account Mode<br/>Conditional display"]
    end
    
    MainBalance --> DriverBalance
    LastCheckDate --> DriverLastCheck
    OutstandingSum --> DriverOutstanding
    OutstandingSum --> SettingsLimit
    FutureBalance --> DriverBalance
    FutureBalance --> DriverOutstanding
    
    SyncButton --> SingleAccount
```

Sources: [client/components/reports/index.tsx:331-367](), [client/components/reports/index.tsx:371-403]()

### Balance Calculation Logic

The balance display adapts based on user settings:

- **Current Balance**: Retrieved from driver context [client/components/reports/index.tsx:332]()
- **Outstanding Sum**: Future-dated transactions, optionally limited to current month [client/components/reports/index.tsx:355-367]()
- **Future Balance**: Sum of current balance and outstanding amounts [client/components/reports/index.tsx:398]()

Sources: [client/components/reports/index.tsx:331-367](), [shared/settings.ts]()

---

# Page: Budget Management

# Budget Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/components/ui/validated-date-picker.tsx](client/components/ui/validated-date-picker.tsx)

</details>



This document covers the budget planning and category management features in the Kresus frontend system. The budget management module provides users with tools to plan expenses, track spending against budgets, and organize transactions into meaningful categories. For transaction-related operations, see [Transaction Management](#5.3). For data reporting and analytics, see [Reports & Analytics](#5.4).

## Overview

The budget management system consists of two main components: budget planning functionality and category management. These work together to help users organize their financial data and track spending patterns. The system integrates with the transaction management module to automatically categorize expenses and compare actual spending against planned budgets.

```mermaid
graph TB
    subgraph "Budget Management Components"
        BudgetUI["Budget Planning UI"]
        CategoryUI["Category Management UI"]
        BudgetForm["Budget Creation Forms"]
        CategoryForm["Category Creation Forms"]
    end
    
    subgraph "State Management"
        CategoriesStore["CategoriesStore"]
        BudgetStore["Budget State"]
        UIStore["UI State"]
    end
    
    subgraph "Backend Integration"
        BudgetAPI["Budget API Endpoints"]
        CategoryAPI["Category API Endpoints"]
        TransactionAPI["Transaction API"]
    end
    
    subgraph "Data Models"
        BudgetEntity["Budget Entity"]
        CategoryEntity["Category Entity"]
        TransactionEntity["Transaction Entity"]
    end
    
    BudgetUI --> BudgetForm
    CategoryUI --> CategoryForm
    BudgetUI --> CategoriesStore
    CategoryUI --> CategoriesStore
    
    CategoriesStore --> CategoryAPI
    BudgetStore --> BudgetAPI
    
    BudgetAPI --> BudgetEntity
    CategoryAPI --> CategoryEntity
    CategoryAPI --> TransactionEntity
    
    BudgetForm --> BudgetStore
    CategoryForm --> CategoriesStore
```

Sources: Architecture diagrams, client-side component structure analysis

## Category Management System

Categories serve as the foundation for budget planning by organizing transactions into meaningful groups. The category management system allows users to create, edit, and delete categories, as well as assign default categories for automatic transaction classification.

### Category Data Flow

```mermaid
sequenceDiagram
    participant User as "User Interface"
    participant CategoryUI as "Category Components"
    participant Store as "CategoriesStore"
    participant API as "Category API"
    participant DB as "Database"
    
    User->>CategoryUI: "Create/Edit Category"
    CategoryUI->>Store: "Dispatch Category Action"
    Store->>API: "POST /api/categories"
    API->>DB: "Insert/Update Category"
    DB-->>API: "Category Data"
    API-->>Store: "Updated Category List"
    Store-->>CategoryUI: "State Update"
    CategoryUI-->>User: "UI Refresh"
    
    Note over User,DB: Category Assignment to Transaction
    User->>CategoryUI: "Assign Category to Transaction"
    CategoryUI->>Store: "Update Transaction Category"
    Store->>API: "PUT /api/transactions/:id"
    API->>DB: "Update Transaction.category_id"
```

Sources: State management patterns, API integration architecture

## Budget Planning Interface

The budget planning interface provides tools for creating periodic budgets, setting spending limits for categories, and tracking actual vs. planned expenses. Budgets can be configured for different time periods and automatically reset based on user preferences.

### Budget Creation Workflow

```mermaid
graph LR
    subgraph "Budget Creation Process"
        StartBudget["Budget Creation Form"]
        DatePicker["ValidatedDatePicker"]
        CategorySelector["Category Selection"]
        AmountInput["Amount Input"]
        PeriodSelector["Period Configuration"]
    end
    
    subgraph "Validation Layer"
        DateValidation["Date Validation"]
        AmountValidation["Amount Validation"]
        CategoryValidation["Category Validation"]
    end
    
    subgraph "State Updates"
        BudgetState["Budget State Update"]
        CategoryState["Category State Update"]
        UIState["UI State Update"]
    end
    
    StartBudget --> DatePicker
    StartBudget --> CategorySelector
    StartBudget --> AmountInput
    StartBudget --> PeriodSelector
    
    DatePicker --> DateValidation
    AmountInput --> AmountValidation
    CategorySelector --> CategoryValidation
    
    DateValidation --> BudgetState
    AmountValidation --> BudgetState
    CategoryValidation --> CategoryState
    
    BudgetState --> UIState
```

Sources: [client/components/ui/validated-date-picker.tsx:1-67]()

## UI Components Architecture

### Form Components

The budget management system utilizes several reusable form components for data input and validation. The `ValidatedDatePicker` component provides date selection with built-in validation for budget period configuration.

| Component | Purpose | Key Features |
|-----------|---------|-------------|
| `ValidatedDatePicker` | Date input with validation | Clearable dates, validation state display |
| `BudgetForm` | Budget creation/editing | Amount input, category selection, period config |
| `CategoryForm` | Category management | Name input, color selection, parent category |
| `BudgetList` | Budget display | Progress bars, spending tracking |

The `ValidatedDatePicker` component [client/components/ui/validated-date-picker.tsx:28-62]() demonstrates the validation pattern used throughout the budget forms:

- **State Management**: Tracks validation state internally [client/components/ui/validated-date-picker.tsx:29]()
- **Callback Handling**: Notifies parent components of valid selections [client/components/ui/validated-date-picker.tsx:33-39]()
- **Imperative API**: Provides programmatic clearing functionality [client/components/ui/validated-date-picker.tsx:41-49]()
- **Visual Feedback**: Applies CSS classes based on validation state [client/components/ui/validated-date-picker.tsx:51-52]()

Sources: [client/components/ui/validated-date-picker.tsx:1-67]()

### State Management Integration

```mermaid
graph TB
    subgraph "Component Layer"
        BudgetComponents["Budget UI Components"]
        CategoryComponents["Category UI Components"]
        FormComponents["Form Components"]
    end
    
    subgraph "Store Layer"
        CategoriesStore["CategoriesStore"]
        BudgetActions["Budget Actions"]
        AsyncActions["Async Action Creators"]
    end
    
    subgraph "API Layer"
        BackendAPI["Backend API Client"]
        BudgetEndpoints["/api/budgets/*"]
        CategoryEndpoints["/api/categories/*"]
    end
    
    BudgetComponents --> BudgetActions
    CategoryComponents --> CategoriesStore
    FormComponents --> BudgetActions
    FormComponents --> CategoriesStore
    
    BudgetActions --> AsyncActions
    CategoriesStore --> AsyncActions
    
    AsyncActions --> BackendAPI
    BackendAPI --> BudgetEndpoints
    BackendAPI --> CategoryEndpoints
```

Sources: Redux architecture patterns, [client/components/ui/validated-date-picker.tsx:33-39]()

## Integration with Transaction System

The budget management system integrates closely with transaction management to provide automatic categorization and budget tracking. When transactions are imported or manually entered, they can be automatically assigned to categories based on rules or manual user selection.

### Category Assignment Flow

```mermaid
graph LR
    subgraph "Transaction Processing"
        NewTransaction["New Transaction"]
        RuleEngine["Categorization Rules"]
        ManualAssignment["Manual Category Assignment"]
    end
    
    subgraph "Budget Impact"
        BudgetCalculation["Budget Calculation"]
        SpendingTracking["Spending Tracking"]
        BudgetAlerts["Budget Alerts"]
    end
    
    subgraph "UI Updates"
        TransactionList["Transaction List Update"]
        BudgetDisplay["Budget Progress Update"]
        CategorySummary["Category Summary Update"]
    end
    
    NewTransaction --> RuleEngine
    NewTransaction --> ManualAssignment
    
    RuleEngine --> BudgetCalculation
    ManualAssignment --> BudgetCalculation
    
    BudgetCalculation --> SpendingTracking
    SpendingTracking --> BudgetAlerts
    
    BudgetCalculation --> TransactionList
    SpendingTracking --> BudgetDisplay
    BudgetAlerts --> CategorySummary
```

Sources: Transaction-budget integration patterns, state management architecture

## Data Persistence and Synchronization

Budget and category data is persisted through the backend API and synchronized with the client-side store. The system maintains consistency between local state and server data through optimistic updates and error handling.

The budget management system follows the same data flow patterns as other modules in the application, using TypeORM entities on the backend and Redux state management on the frontend. Changes are immediately reflected in the UI with proper error handling for network failures or validation errors.

Sources: [client/components/ui/validated-date-picker.tsx:1-67](), overall system architecture

---

# Page: File Management

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/components/ui/file-input.tsx](client/components/ui/file-input.tsx)

</details>



This document covers the frontend file management system in Kresus, including file input components, data import/export user interface patterns, and file handling workflows. The file management system enables users to import financial data from external sources and export their existing data for backup or migration purposes.

For backend data processing and API endpoints related to import/export, see [API Controllers](#4.1). For data model specifications that define import/export formats, see [Data Models](#4.3).

## Overview

The file management system in Kresus provides a user-friendly interface for handling file-based operations, primarily focused on importing and exporting financial data. The system is built around reusable React components that handle file selection, validation, and processing workflows.

## File Input Component

The core of the file management system is the `FileInput` component, which provides a standardized interface for file selection across the application.

### Component Architecture

```mermaid
graph TD
    FileInput["FileInput Component"] --> FileReader["Browser FileReader API"]
    FileInput --> Label["Browse Button Label"]
    FileInput --> Output["File Name Display"]
    FileInput --> OnChange["onChange Callback"]
    
    FileReader --> ReadAsText["readAsText()"]
    ReadAsText --> OnChangeProps["props.onChange(content)"]
    
    Label --> Internationalization["$t('client.general.browse')"]
    Output --> FileLabel["fileLabel State"]
    
    Clear["clear() Method"] --> Reset["Reset Input & Label"]
    Clear --> NoFileSelected["$t('client.general.no_file_selected')"]
```

**Component Interface and State Management**

The `FileInput` component implements a controlled input pattern with the following key characteristics:

| Property | Type | Purpose |
|----------|------|---------|
| `onChange` | `(result: string \| null) => void` | Callback receiving file content as text |
| `clear()` | Method via ref | Programmatically reset the input |

The component maintains internal state for the file label display and uses a ref-based API for external control:

- **File Reading**: Uses `FileReader.readAsText()` to convert selected files to string content [client/components/ui/file-input.tsx:41-45]()
- **State Management**: Tracks selected file name and provides visual feedback [client/components/ui/file-input.tsx:22-46]()
- **Internationalization**: Uses the `$t()` helper for localized text labels [client/components/ui/file-input.tsx:22-54]()

**Sources:** [client/components/ui/file-input.tsx:1-63]()

### File Processing Workflow

```mermaid
sequenceDiagram
    participant User
    participant FileInput["FileInput Component"]
    participant FileReader["FileReader API"]
    participant Parent["Parent Component"]
    participant Backend["Import/Export API"]
    
    User->>FileInput: "Select File"
    FileInput->>FileReader: "fileReader.readAsText(file)"
    FileReader->>FileInput: "onload callback"
    FileInput->>Parent: "onChange(fileContent)"
    Parent->>Backend: "Process file data"
    Backend->>Parent: "Import/export result"
    Parent->>FileInput: "clear() if successful"
    FileInput->>User: "Reset to 'No file selected'"
```

The file processing follows a standardized pattern:

1. **File Selection**: User clicks the styled "Browse" button to open the file dialog
2. **Content Reading**: Selected file is read as text using the browser's `FileReader` API
3. **Callback Execution**: File content is passed to the parent component via the `onChange` callback
4. **Processing**: Parent component handles validation and server communication
5. **Reset**: Input can be programmatically cleared using the exposed `clear()` method

**Sources:** [client/components/ui/file-input.tsx:38-49]()

## File Handling Patterns

### Reusable File Input Design

The `FileInput` component follows several key design patterns that make it suitable for various file handling scenarios:

**Forwarded Ref Pattern**: The component uses `forwardRef` and `useImperativeHandle` to expose control methods to parent components [client/components/ui/file-input.tsx:21-34](). This allows parent components to programmatically clear the input after successful operations.

**Controlled Component Pattern**: While the file input itself is uncontrolled (due to browser security restrictions), the component provides controlled-like behavior through callbacks and external reset methods.

**Accessibility and UX**: The component uses semantic HTML with proper `<label>` and `<output>` elements, ensuring screen reader compatibility and clear user feedback [client/components/ui/file-input.tsx:52-58]().

### Integration with Import/Export Features

```mermaid
graph LR
    subgraph "UI Layer"
        ImportModal["Import Modal"]
        ExportModal["Export Modal"]
        FileInput["FileInput Component"]
    end
    
    subgraph "Processing Layer"
        Validation["File Validation"]
        DataTransform["Data Transformation"]
        APICall["API Request"]
    end
    
    subgraph "Backend"
        ImportAPI["/api/all/import"]
        ExportAPI["/api/all/export"]
        DataStorage["Database"]
    end
    
    ImportModal --> FileInput
    ExportModal --> FileInput
    FileInput --> Validation
    Validation --> DataTransform
    DataTransform --> APICall
    APICall --> ImportAPI
    APICall --> ExportAPI
    ImportAPI --> DataStorage
    ExportAPI --> DataStorage
```

The file management system integrates with the broader import/export functionality through:

- **Modal-based Workflows**: Import and export operations typically use modal dialogs containing `FileInput` components
- **Validation Layer**: File content is validated before being sent to the backend
- **Error Handling**: Failed operations can trigger the `clear()` method to reset the input state
- **Progress Feedback**: The file name display provides immediate feedback about the selected file

**Sources:** [client/components/ui/file-input.tsx:21-62]()

## Technical Implementation Details

### Browser API Integration

The component leverages browser-native APIs for file handling:

- **File API**: Uses `HTMLInputElement.files` to access selected files [client/components/ui/file-input.tsx:40]()
- **FileReader API**: Reads file content asynchronously as text [client/components/ui/file-input.tsx:41-45]()
- **Event Handling**: Responds to `change` events on the file input [client/components/ui/file-input.tsx:38-49]()

### State Management Strategy

The component implements a minimal state approach:

```typescript
const [fileLabel, setFileLabel] = useState($t('client.general.no_file_selected'));
```

This single state variable manages the display label, transitioning between:
- Default "No file selected" message
- Selected file name
- Reset state after clearing

**Sources:** [client/components/ui/file-input.tsx:22-32]()

### TypeScript Interface Design

The component defines clear TypeScript interfaces for type safety:

- **Props Interface**: Defines the required `onChange` callback with proper typing
- **Ref Interface**: Exposes the `clear()` method through a dedicated interface
- **Event Typing**: Uses proper React event types for file input handling

This approach ensures type safety while maintaining flexibility for different use cases throughout the application.

**Sources:** [client/components/ui/file-input.tsx:12-19]()

---

# Page: Styling & Theming

# Styling & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/css/base.css](client/css/base.css)
- [client/css/layout.css](client/css/layout.css)
- [tests/client/helpers.js](tests/client/helpers.js)

</details>



This document covers the CSS architecture, theming system, and visual design implementation in the Kresus frontend. It explains how styles are organized, the layout system, responsive design patterns, and the theming approach used throughout the React application.

For information about UI components and their behavior, see [User Interface Components](#5.2). For responsive patterns in specific feature areas, see [Reports & Analytics](#5.4) and [Budget Management](#5.5).

## CSS Architecture Overview

The Kresus frontend uses a modular CSS architecture with a well-defined import hierarchy. The styling system is organized around a base CSS file that imports specialized stylesheets in a specific order to ensure proper cascading and theme application.

### CSS Import Structure

```mermaid
graph TD
    BASE["base.css<br/>Main Entry Point"] --> STRUCTURE["structure.css<br/>Global Rules & Reset"]
    BASE --> SPRITE["sprite.css<br/>Icon Sprites"]
    BASE --> UI_DIR["ui/ Directory<br/>Component Styles"]
    BASE --> HELPERS["helpers.css<br/>Utility Classes"]
    BASE --> LAYOUT["layout.css<br/>Layout & Positioning"]
    BASE --> FONTS["fonts.css<br/>Typography"]
    BASE --> ICONS["icons.css<br/>Icon Definitions"]
    BASE --> FORMS["forms.css<br/>Form Controls"]
    BASE --> THEME["theme.css<br/>Color Schemes"]
    
    UI_DIR --> BUTTONS["buttons.css<br/>Button Components"]
    UI_DIR --> TABLES["tables.css<br/>Table Styling"]
    UI_DIR --> ALERTS["alerts.css<br/>Alert Messages"]
    UI_DIR --> INPUT_ADDON["input-with-addon.css<br/>Input Groups"]
    UI_DIR --> BUTTON_GROUP["buttons-group.css<br/>Button Groups"]
    UI_DIR --> LABEL["label-component.css<br/>Label Styling"]
    UI_DIR --> TABS["tabs.css<br/>Tab Components"]
    UI_DIR --> BEFORE_LOAD["before-load.css<br/>Loading States"]
    UI_DIR --> A11Y["accessibility.css<br/>Accessibility Styles"]
    UI_DIR --> TOOLTIPS["tooltips.css<br/>Tooltip Styling"]
```

The import order in [client/css/base.css:11-34]() ensures that global styles are loaded first, followed by component-specific styles, and finally theme overrides. This hierarchy allows for proper CSS cascading and theme customization.

**Sources:** [client/css/base.css:1-35]()

## Layout System

The layout system implements a responsive, flexible design using CSS Flexbox for the main application structure. The layout consists of a fixed header, collapsible sidebar navigation, and a flexible content area.

### Application Layout Structure

```mermaid
graph TD
    HTML["html<br/>Document Root"] --> BODY["body<br/>App Container"]
    BODY --> HEADER["header<br/>40px Fixed Height"]
    BODY --> MAIN["main<br/>calc(100vh - 40px)"]
    
    HEADER --> MENU_TOGGLE["button.menu-toggle<br/>Mobile Menu Button"]
    HEADER --> SECTION_TITLE[".section-title<br/>Page Title"]
    HEADER --> DEMO_DISABLE[".disable-demo-mode<br/>Demo Mode Toggle"]
    HEADER --> SETTINGS_DROPDOWN[".settings-dropdown<br/>Settings Menu"]
    
    MAIN --> NAV["nav<br/>320px Sidebar"]
    MAIN --> CONTENT_CONTAINER["#content-container<br/>Flexible Content Area"]
    
    NAV --> NAV_ITEMS["Navigation Items<br/>Account Lists"]
    CONTENT_CONTAINER --> CONTENT[".content<br/>max-width: min(100%, 100ch)"]
    
    CONTENT --> PAGE_CONTENT["Page Components<br/>Forms, Tables, Reports"]
```

**Sources:** [client/css/layout.css:68-285]()

### Typography System

The layout implements a consistent typography hierarchy with semantic heading levels and responsive sizing:

| Element | Font Size | Font Weight | Margin |
|---------|-----------|-------------|--------|
| `h1` | 36px | 500 | 20px top/bottom |
| `h2` | 30px | 500 | 20px top/bottom |
| `h3` | 24px | 500 | 20px top/bottom |
| `h4` | 18px | 500 | 10px top/bottom |
| `h5` | 14px | 500 | 10px top/bottom |
| `h6` | 12px | 500 | 10px top/bottom |

**Sources:** [client/css/layout.css:1-52]()

### Responsive Design Patterns

The layout system implements responsive breakpoints to optimize the user experience across different screen sizes:

#### Desktop Layout (> 620px + 320px sidebar)
- Sidebar remains visible alongside content
- Content max-width of `min(100%, 100ch)` for optimal reading
- Fixed header with visible controls

#### Mobile Layout (≤ 620px)
- Sidebar overlays content with `position: absolute`
- Content expands to full width with reduced padding
- Menu toggle button controls sidebar visibility

```mermaid
graph LR
    DESKTOP["Desktop Layout<br/>≥ 940px"] --> SIDEBAR_VISIBLE["nav: 320px fixed width<br/>content: flex remaining"]
    MOBILE["Mobile Layout<br/>≤ 620px"] --> SIDEBAR_OVERLAY["nav: position absolute<br/>content: 100% width"]
    
    SIDEBAR_VISIBLE --> MENU_TOGGLE_HIDDEN[".menu-toggle<br/>sidebar control"]
    SIDEBAR_OVERLAY --> MENU_TOGGLE_VISIBLE[".menu-toggle<br/>overlay trigger"]
    
    DESKTOP --> FLUID_OPTION["body.fluid<br/>max-width: 1600px"]
    MOBILE --> FLUID_MOBILE["body.fluid<br/>full width mobile"]
```

The responsive behavior is controlled through media queries at [client/css/layout.css:144-153]() and [client/css/layout.css:224-254]().

**Sources:** [client/css/layout.css:114-254]()

## Navigation and Sidebar Styling

The sidebar navigation uses a flexible layout system that adapts to content and provides smooth transitions:

### Sidebar Behavior
- Fixed width of 320px in desktop mode
- Smooth slide transition with `transition: margin-left 0.25s ease-in-out`
- Hidden state achieved with `margin-left: -320px`
- Z-index layering for proper overlay behavior

### Navigation Content Structure
- Bank access groups with totals (`.bank-total-accesses`)
- Account listings with amount display
- Version information positioned at bottom using flexbox

**Sources:** [client/css/layout.css:126-195]()

## File Input Styling

The layout system includes specialized styling for file input components used in data import/export functionality:

```css
span.file-input {
    max-width: 100vw;
    word-break: keep-all;
    white-space: nowrap;
    overflow-x: hidden;
    text-overflow: ellipsis;
}
```

File inputs are hidden using absolute positioning and replaced with custom styled elements for better user experience.

**Sources:** [client/css/layout.css:264-276]()

## Theming Architecture

The theming system in Kresus is implemented through CSS custom properties and a modular approach that separates structural styles from visual themes. The theme file is imported last in the cascade to allow for proper override behavior.

### Theme Integration Points

The base CSS architecture loads the theme file as the final import at [client/css/base.css:34](), ensuring theme styles can override component defaults while maintaining the structural integrity of the layout system.

### Accessibility and Theme Support

The UI directory includes dedicated accessibility styles at [client/css/ui/accessibility.css]() that work in conjunction with the theming system to ensure proper contrast and usability across different visual themes.

**Sources:** [client/css/base.css:34]()

## Layout Utilities and Helpers

The layout system is supplemented by utility classes defined in `helpers.css` that provide common styling patterns and layout helpers used throughout the application components.

### Content Container Behavior
- Default content width constraint: `max-width: min(100%, 100ch)`
- Fluid layout option: `max-width: 1600px` when `body.fluid` class is applied
- Minimum width constraints to prevent layout collapse on narrow screens

### Loading and State Management
- Loading message centering: `.content > .loading-message`
- Consistent content padding and margin patterns
- Overflow handling for long content and horizontal scrolling prevention

**Sources:** [client/css/layout.css:197-223](), [client/css/base.css:26]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.yml](.eslintrc.yml)
- [client/.eslintrc.yml](client/.eslintrc.yml)
- [server/models/entities/.eslintrc.yml](server/models/entities/.eslintrc.yml)

</details>



This document covers the development tools, code quality standards, and development best practices used in the Kresus codebase. It focuses on the automated code quality enforcement, formatting standards, and the development workflow that ensures consistent code across the project.

For information about deployment and containerization practices, see [Docker Deployment](#7.1). For details about code quality rules and enforcement, see [Code Quality](#6.1).

## Overview

The Kresus development workflow is built around automated code quality enforcement using ESLint and Prettier, with TypeScript for type safety. The project maintains separate configurations for different parts of the codebase (client, server, entities) while ensuring consistent standards across the entire application.

## Code Quality Architecture

The code quality system is structured hierarchically with a main configuration that is extended by specialized configurations for different parts of the codebase.

### ESLint Configuration Hierarchy

```mermaid
graph TD
    ROOT[".eslintrc.yml<br/>Main Configuration"]
    CLIENT["client/.eslintrc.yml<br/>React Extensions"]
    ENTITIES["server/models/entities/.eslintrc.yml<br/>Entity Overrides"]
    
    ROOT --> CLIENT
    ROOT --> ENTITIES
    
    subgraph "Root Rules"
        PRETTIER["prettier/prettier<br/>Code Formatting"]
        TS_RULES["@typescript-eslint/*<br/>TypeScript Rules"]
        IMPORT["import/*<br/>Import Validation"]
    end
    
    subgraph "Client Extensions"
        REACT["react/*<br/>React Component Rules"]
        REACT_HOOKS["react-hooks/*<br/>Hooks Validation"]
        JSX["react/jsx-*<br/>JSX Formatting"]
    end
    
    subgraph "Entity Overrides"
        NO_CYCLE["import/no-cycle: 0<br/>Allow Cyclic Imports"]
        NO_CAP["new-cap: 0<br/>Allow Decorators"]
    end
    
    ROOT --> PRETTIER
    ROOT --> TS_RULES
    ROOT --> IMPORT
    
    CLIENT --> REACT
    CLIENT --> REACT_HOOKS
    CLIENT --> JSX
    
    ENTITIES --> NO_CYCLE
    ENTITIES --> NO_CAP
```

Sources: [.eslintrc.yml:1-655](), [client/.eslintrc.yml:1-157](), [server/models/entities/.eslintrc.yml:1-9]()

### Development Tool Integration

```mermaid
graph LR
    DEV["Developer<br/>Writing Code"]
    
    subgraph "Quality Checks"
        ESLINT["ESLint<br/>Code Analysis"]
        PRETTIER["Prettier<br/>Code Formatting"]
        TS_CHECK["TypeScript<br/>Type Checking"]
    end
    
    subgraph "Configuration Files"
        ESLINT_MAIN[".eslintrc.yml<br/>Main Rules"]
        ESLINT_CLIENT["client/.eslintrc.yml<br/>React Rules"]
        ESLINT_ENTITY["entities/.eslintrc.yml<br/>Entity Rules"]
        TS_CONFIG["tsconfig.json<br/>TypeScript Config"]
    end
    
    DEV --> ESLINT
    DEV --> PRETTIER
    DEV --> TS_CHECK
    
    ESLINT --> ESLINT_MAIN
    ESLINT --> ESLINT_CLIENT
    ESLINT --> ESLINT_ENTITY
    
    TS_CHECK --> TS_CONFIG
    
    PRETTIER --> ESLINT_MAIN
```

Sources: [.eslintrc.yml:48-56](), [.eslintrc.yml:26-34]()

## Code Formatting Standards

### Prettier Configuration

The project uses Prettier for consistent code formatting with the following standards:

| Setting | Value | Purpose |
|---------|-------|---------|
| `printWidth` | 100 | Maximum line length |
| `tabWidth` | 4 | Indentation size |
| `singleQuote` | true | Use single quotes |
| `bracketSameLine` | true | Closing brackets on same line |
| `arrowParens` | "avoid" | Minimal arrow function parentheses |

Sources: [.eslintrc.yml:49-56]()

### ESLint Formatting Rules

Key formatting rules enforced by ESLint:

- **Indentation**: 4 spaces with special handling for switch cases [.eslintrc.yml:365-368]()
- **Line endings**: Unix-style line endings [.eslintrc.yml:379-381]()
- **Quotes**: Single quotes with escape avoidance [.eslintrc.yml:476-479]()
- **Semicolons**: Always required [.eslintrc.yml:485-487]()
- **Trailing spaces**: Not allowed [.eslintrc.yml:447-448]()

Sources: [.eslintrc.yml:320-516]()

## TypeScript Configuration

### TypeScript ESLint Rules

The project uses specific TypeScript rules for enhanced code quality:

```mermaid
graph TD
    TS_CONFIG["TypeScript Configuration"]
    
    subgraph "Core Rules"
        NO_UNUSED["@typescript-eslint/no-unused-vars<br/>Disabled (0)"]
        NO_FLOATING["@typescript-eslint/no-floating-promises<br/>Error (2)"]
        EXPLICIT_TYPES["@typescript-eslint/explicit-module-boundary-types<br/>Disabled (0)"]
        NO_SHADOW["@typescript-eslint/no-shadow<br/>Error (2)"]
        NO_USE_BEFORE["@typescript-eslint/no-use-before-define<br/>Error (2)"]
    end
    
    subgraph "File Patterns"
        TS_FILES["**/*.ts, **/*.tsx<br/>TypeScript Files"]
        TEST_FILES["tests/**/*<br/>Test Files"]
        SERVER_JS["server/**/*.js<br/>Legacy JavaScript"]
    end
    
    TS_CONFIG --> NO_UNUSED
    TS_CONFIG --> NO_FLOATING
    TS_CONFIG --> EXPLICIT_TYPES
    TS_CONFIG --> NO_SHADOW
    TS_CONFIG --> NO_USE_BEFORE
    
    TS_FILES --> TS_CONFIG
    TEST_FILES --> TS_CONFIG
    SERVER_JS --> TS_CONFIG
```

Sources: [.eslintrc.yml:26-42](), [.eslintrc.yml:282-295]()

### Parser Configuration

TypeScript parsing is configured with:
- ECMAScript 2018 features [.eslintrc.yml:23](), [.eslintrc.yml:28]()
- Module source type [.eslintrc.yml:24](), [.eslintrc.yml:29]()
- Project references to both main and client tsconfig files [.eslintrc.yml:30]()

Sources: [.eslintrc.yml:21-30]()

## React Development Standards

### React ESLint Configuration

The client-side code extends the main configuration with React-specific rules:

| Rule Category | Key Rules | Purpose |
|---------------|-----------|---------|
| **Component Rules** | `react/prefer-stateless-function` | Enforce functional components |
| **JSX Rules** | `react/jsx-boolean-value: always` | Explicit boolean attributes |
| **Hook Rules** | `react-hooks/rules-of-hooks` | Enforce hook usage rules |
| **Prop Rules** | `react/forbid-prop-types: any` | Prevent `any` prop types |

Sources: [client/.eslintrc.yml:76-77](), [client/.eslintrc.yml:97-99](), [client/.eslintrc.yml:153-156](), [client/.eslintrc.yml:37-39]()

### JSX Formatting Standards

```mermaid
graph TD
    JSX_CONFIG["JSX Configuration"]
    
    subgraph "Formatting Rules"
        INDENT["react/jsx-indent<br/>4 spaces"]
        BOOLEAN["react/jsx-boolean-value<br/>always explicit"]
        SPACING["react/jsx-tag-spacing<br/>controlled spacing"]
        MULTILINE["react/jsx-wrap-multilines<br/>wrap long JSX"]
    end
    
    subgraph "Validation Rules"
        NO_BIND["react/jsx-no-bind<br/>prevent inline binding"]
        KEY_PROP["react/jsx-key<br/>require keys in lists"]
        NO_UNDEF["react/jsx-no-undef<br/>validate JSX variables"]
    end
    
    JSX_CONFIG --> INDENT
    JSX_CONFIG --> BOOLEAN
    JSX_CONFIG --> SPACING
    JSX_CONFIG --> MULTILINE
    
    JSX_CONFIG --> NO_BIND
    JSX_CONFIG --> KEY_PROP
    JSX_CONFIG --> NO_UNDEF
```

Sources: [client/.eslintrc.yml:113-115](), [client/.eslintrc.yml:97-99](), [client/.eslintrc.yml:138-140](), [client/.eslintrc.yml:145-146](), [client/.eslintrc.yml:122-123](), [client/.eslintrc.yml:118-119](), [client/.eslintrc.yml:132-133]()

## Import and Module Management

### Import Validation Rules

The project enforces strict import standards:

```mermaid
graph TD
    IMPORT_RULES["Import Rules"]
    
    subgraph "Resolution Rules"
        NO_UNRESOLVED["import/no-unresolved<br/>Error (2)"]
        NAMED["import/named<br/>Error (2)"]
        NO_ABSOLUTE["import/no-absolute-path<br/>Error (2)"]
    end
    
    subgraph "Style Rules"
        NO_DUPLICATES["import/no-duplicates<br/>Error (2)"]
        EXTENSIONS["import/extensions<br/>ignorePackages"]
        NO_CYCLE["import/no-cycle<br/>Error (2)"]
    end
    
    subgraph "Special Cases"
        ENTITY_OVERRIDE["entities/.eslintrc.yml<br/>Allows Cyclic Imports"]
        CSS_IMPORTS["Allow CSS imports<br/>**/*.css"]
    end
    
    IMPORT_RULES --> NO_UNRESOLVED
    IMPORT_RULES --> NAMED
    IMPORT_RULES --> NO_ABSOLUTE
    
    IMPORT_RULES --> NO_DUPLICATES
    IMPORT_RULES --> EXTENSIONS
    IMPORT_RULES --> NO_CYCLE
    
    NO_CYCLE -.-> ENTITY_OVERRIDE
    EXTENSIONS -.-> CSS_IMPORTS
```

Sources: [.eslintrc.yml:588-591](), [.eslintrc.yml:631-632](), [.eslintrc.yml:635-638](), [.eslintrc.yml:652-654](), [server/models/entities/.eslintrc.yml:3-5](), [.eslintrc.yml:647-649]()

### File Extension Handling

Import extensions are configured to:
- Ignore extensions for `.js`, `.ts`, `.tsx` files [.eslintrc.yml:638]()
- Always require extensions for `.json` files [.eslintrc.yml:638]()
- Allow specific CSS and locale file imports [.eslintrc.yml:649]()

Sources: [.eslintrc.yml:635-649]()

## Environment-Specific Configurations

### Global Environment Setup

The ESLint configuration supports multiple environments:

| Environment | Purpose | Global Variables |
|-------------|---------|------------------|
| `node: true` | Server-side Node.js code | Node.js globals |
| `browser: true` | Client-side browser code | Browser APIs |
| `es6: true` | Modern JavaScript features | ES6+ syntax |

Additional globals for client code:
- `$: true` - jQuery global [client/.eslintrc.yml:20]()

Sources: [.eslintrc.yml:10-13](), [client/.eslintrc.yml:19-20]()

### Parser Configuration by File Type

```mermaid
graph TD
    CONFIG["ESLint Configuration"]
    
    subgraph "File Overrides"
        TEST_FILES["tests/**/*<br/>Test Files"]
        TS_FILES["**/*.ts, **/*.tsx<br/>TypeScript Files"]
        SERVER_JS["server/**/*.js<br/>Server JavaScript"]
    end
    
    subgraph "Parser Settings"
        TS_PARSER["@typescript-eslint/parser<br/>TypeScript Parser"]
        PROJECT_REFS["tsconfig.json references<br/>Type Information"]
        ECMA_2018["ECMAScript 2018<br/>Modern Features"]
    end
    
    CONFIG --> TEST_FILES
    CONFIG --> TS_FILES
    CONFIG --> SERVER_JS
    
    TEST_FILES --> TS_PARSER
    TS_FILES --> TS_PARSER
    TS_FILES --> PROJECT_REFS
    
    TS_PARSER --> ECMA_2018
```

Sources: [.eslintrc.yml:19-30](), [.eslintrc.yml:43-46]()

This development workflow ensures consistent code quality across the entire Kresus codebase while providing flexibility for different parts of the application to have specialized rules where needed.

---

# Page: Code Quality

# Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.yml](.eslintrc.yml)
- [client/.eslintrc.yml](client/.eslintrc.yml)
- [server/models/entities/.eslintrc.yml](server/models/entities/.eslintrc.yml)

</details>



This document covers the code quality enforcement system in Kresus, including linting rules, formatting standards, and TypeScript configuration. The system uses ESLint with Prettier integration to maintain consistent code style and catch potential issues across both client and server codebases.

For information about the build system and development tools, see [Development Workflow](#6). For deployment-related quality checks, see [Docker Deployment](#7.1).

## ESLint Configuration Architecture

Kresus uses a hierarchical ESLint configuration system with different rules for different parts of the codebase. The main configuration provides base rules, with specialized overrides for client-side React code and server-side TypeScript entities.

```mermaid
graph TB
    subgraph "ESLint Configuration Hierarchy"
        ROOT[".eslintrc.yml<br/>Root Configuration"]
        CLIENT["client/.eslintrc.yml<br/>React-specific Rules"]
        ENTITIES["server/models/entities/.eslintrc.yml<br/>Entity-specific Rules"]
    end
    
    subgraph "Rule Categories"
        BASE["Base Rules<br/>- Possible Errors<br/>- Best Practices<br/>- Stylistic Issues"]
        TS["TypeScript Rules<br/>- @typescript-eslint/recommended<br/>- Type Safety<br/>- Module Boundaries"]
        REACT["React Rules<br/>- JSX Standards<br/>- Hook Rules<br/>- Component Patterns"]
        PRETTIER["Prettier Integration<br/>- Code Formatting<br/>- Print Width: 100<br/>- Single Quotes"]
    end
    
    subgraph "File Type Targeting"
        JS_FILES["**/*.js<br/>JavaScript Files"]
        TS_FILES["**/*.ts, **/*.tsx<br/>TypeScript Files"]
        TEST_FILES["tests/**/*<br/>Test Files"]
        SERVER_FILES["server/**/*.js<br/>Server JavaScript"]
    end
    
    ROOT --> BASE
    ROOT --> TS
    ROOT --> PRETTIER
    
    CLIENT --> REACT
    ENTITIES --> TS
    
    ROOT --> JS_FILES
    ROOT --> TS_FILES
    ROOT --> TEST_FILES
    ROOT --> SERVER_FILES
    
    CLIENT --> TS_FILES
    ENTITIES --> TS_FILES
```

Sources: [.eslintrc.yml:1-655](), [client/.eslintrc.yml:1-157](), [server/models/entities/.eslintrc.yml:1-9]()

## Base Configuration Rules

The root ESLint configuration defines comprehensive rules across multiple categories, with strict enforcement of code quality standards.

### Error Prevention Rules

| Category | Key Rules | Purpose |
|----------|-----------|---------|
| Possible Errors | `no-console`, `no-debugger`, `no-unreachable` | Prevent common coding mistakes |
| Best Practices | `eqeqeq`, `no-eval`, `no-param-reassign` | Enforce secure coding patterns |
| Variables | `no-undef`, `no-unused-vars`, `@typescript-eslint/no-shadow` | Ensure proper variable handling |

### Code Style Standards

The configuration enforces consistent formatting through both ESLint and Prettier integration:

```mermaid
graph LR
    subgraph "Formatting Standards"
        PRETTIER_CONFIG["prettier/prettier<br/>- printWidth: 100<br/>- tabWidth: 4<br/>- singleQuote: true<br/>- bracketSameLine: true"]
        INDENT["indent: 4 spaces<br/>SwitchCase: 1"]
        QUOTES["quotes: single<br/>avoid-escape"]
        SEMI["semi: always<br/>semicolon required"]
    end
    
    subgraph "Spacing Rules"
        BRACE["brace-style: 1tbs<br/>space-before-blocks: always"]
        COMMA["comma-spacing<br/>comma-style: last"]
        OPERATOR["space-infix-ops<br/>space-unary-ops"]
    end
    
    PRETTIER_CONFIG --> INDENT
    PRETTIER_CONFIG --> QUOTES
    PRETTIER_CONFIG --> SEMI
    
    INDENT --> BRACE
    QUOTES --> COMMA
    SEMI --> OPERATOR
```

Sources: [.eslintrc.yml:49-56](), [.eslintrc.yml:365-368](), [.eslintrc.yml:476-479](), [.eslintrc.yml:485-487]()

## TypeScript Integration

TypeScript files receive specialized linting through the `@typescript-eslint` parser and plugin system, with project-specific configuration.

### TypeScript-Specific Rules

```mermaid
graph TB
    subgraph "TypeScript Configuration"
        PARSER["@typescript-eslint/parser<br/>ECMAScript 2018<br/>Module Source Type"]
        PROJECTS["Project References<br/>./tsconfig.json<br/>./client/tsconfig.json"]
        EXTENDS["Extends Configuration<br/>prettier<br/>@typescript-eslint/eslint-recommended<br/>@typescript-eslint/recommended"]
    end
    
    subgraph "Key TypeScript Rules"
        NO_UNUSED["@typescript-eslint/no-unused-vars: 0<br/>Disabled for flexibility"]
        FLOATING_PROMISES["@typescript-eslint/no-floating-promises: 2<br/>Require promise handling"]
        NO_SHADOW["@typescript-eslint/no-shadow: 2<br/>Prevent variable shadowing"]
        NO_USE_BEFORE["@typescript-eslint/no-use-before-define: 2<br/>Enforce declaration order"]
    end
    
    PARSER --> PROJECTS
    PROJECTS --> EXTENDS
    EXTENDS --> NO_UNUSED
    EXTENDS --> FLOATING_PROMISES
    EXTENDS --> NO_SHADOW
    EXTENDS --> NO_USE_BEFORE
```

Sources: [.eslintrc.yml:26-42](), [.eslintrc.yml:282-295]()

## React-Specific Quality Rules

The client-side configuration extends the base rules with React and JSX-specific standards, ensuring component quality and hook usage compliance.

### React Plugin Configuration

| Rule Category | Key Rules | Configuration |
|---------------|-----------|---------------|
| Component Standards | `react/forbid-prop-types`, `react/prefer-stateless-function` | Enforce modern React patterns |
| JSX Formatting | `react/jsx-indent: 4`, `react/jsx-boolean-value: always` | Consistent JSX style |
| Hook Compliance | `react-hooks/rules-of-hooks`, `react-hooks/exhaustive-deps` | React Hooks best practices |
| Safety Rules | `react/no-danger`, `react/jsx-no-target-blank` | Prevent security issues |

### JSX-Specific Standards

```mermaid
graph LR
    subgraph "JSX Quality Rules"
        INDENT_JSX["react/jsx-indent: 4<br/>4-space indentation"]
        BOOLEAN_ATTRS["react/jsx-boolean-value: always<br/>Explicit boolean values"]
        NO_BIND["react/jsx-no-bind: 2<br/>Prevent inline binding"]
        KEY_PROP["react/jsx-key: 2<br/>Require keys in lists"]
    end
    
    subgraph "Component Rules"
        PROP_TYPES["react/prop-types: 0<br/>Disabled for TypeScript"]
        DISPLAY_NAME["react/display-name: 0<br/>Not enforced"]
        SELF_CLOSING["react/self-closing-comp: 2<br/>Enforce self-closing tags"]
    end
    
    INDENT_JSX --> BOOLEAN_ATTRS
    BOOLEAN_ATTRS --> NO_BIND
    NO_BIND --> KEY_PROP
    
    PROP_TYPES --> DISPLAY_NAME
    DISPLAY_NAME --> SELF_CLOSING
```

Sources: [client/.eslintrc.yml:33-94](), [client/.eslintrc.yml:97-146]()

## Import and Module Standards

The configuration enforces strict import/export standards to maintain clean module boundaries and prevent circular dependencies.

### Import Plugin Rules

```mermaid
graph TB
    subgraph "Import Resolution"
        RESOLVER["import/resolver: node<br/>Extensions: .js, .ts, .tsx"]
        NO_UNRESOLVED["import/no-unresolved: 2<br/>Validate import paths"]
        NAMED_IMPORTS["import/named: 2<br/>Validate named imports"]
    end
    
    subgraph "Import Standards"
        EXTENSIONS["import/extensions<br/>- .json: always<br/>- .js/.ts/.tsx: never"]
        NO_CYCLE["import/no-cycle: 2<br/>Prevent circular imports"]
        NEWLINE_AFTER["import/newline-after-import: 2<br/>Blank line after imports"]
    end
    
    subgraph "Special Cases"
        IGNORE_LIST["import/ignore<br/>- package.json<br/>- errors.json<br/>- lodash.throttle"]
        NO_UNASSIGNED["import/no-unassigned-import<br/>Allow: CSS, moment locales"]
    end
    
    RESOLVER --> NO_UNRESOLVED
    NO_UNRESOLVED --> NAMED_IMPORTS
    
    EXTENSIONS --> NO_CYCLE
    NO_CYCLE --> NEWLINE_AFTER
    
    IGNORE_LIST --> NO_UNASSIGNED
```

Sources: [.eslintrc.yml:2-8](), [.eslintrc.yml:588-654](), [client/.eslintrc.yml:9-16]()

## Entity-Specific Overrides

The TypeORM entities have specialized ESLint configuration to accommodate ORM patterns and decorators.

### Entity Configuration Exceptions

The `server/models/entities/.eslintrc.yml` provides specific overrides for database entity files:

- **Circular Import Exception**: `import/no-cycle: 0` - Allows circular imports between entity files, which is common in ORM relationships
- **Decorator Exception**: `new-cap: 0` - Disables new-cap rule for TypeORM decorators like `@Entity`, `@Column`

```mermaid
graph LR
    subgraph "Entity Rule Overrides"
        CYCLE_IMPORTS["import/no-cycle: 0<br/>Allow entity relationships"]
        DECORATORS["new-cap: 0<br/>Support TypeORM decorators"]
    end
    
    subgraph "Why These Overrides"
        ENTITY_RELATIONS["Entity Relationships<br/>User ↔ Account ↔ Transaction"]
        ORM_DECORATORS["TypeORM Decorators<br/>@Entity, @Column, @ManyToOne"]
    end
    
    CYCLE_IMPORTS --> ENTITY_RELATIONS
    DECORATORS --> ORM_DECORATORS
```

Sources: [server/models/entities/.eslintrc.yml:3-8]()

## Configuration Inheritance

The ESLint configuration system demonstrates a clear hierarchy where specialized configurations extend and override base rules for specific use cases.

```mermaid
graph TD
    subgraph "Configuration Flow"
        ROOT_CONFIG[".eslintrc.yml<br/>Base Configuration<br/>655 lines of rules"]
        
        CLIENT_EXTENDS["client/.eslintrc.yml<br/>Extends base + adds:<br/>- React plugin<br/>- JSX rules<br/>- Hook validation"]
        
        ENTITY_OVERRIDE["entities/.eslintrc.yml<br/>Overrides specific rules:<br/>- Disable import/no-cycle<br/>- Disable new-cap"]
    end
    
    subgraph "File Type Targeting"
        TS_OVERRIDE["TypeScript Files<br/>**/*.ts, **/*.tsx<br/>Uses @typescript-eslint"]
        JS_OVERRIDE["JavaScript Files<br/>**/*.js<br/>Basic ES6 rules"]
        TEST_OVERRIDE["Test Files<br/>tests/**/*<br/>Parser configuration"]
    end
    
    ROOT_CONFIG --> CLIENT_EXTENDS
    ROOT_CONFIG --> ENTITY_OVERRIDE
    ROOT_CONFIG --> TS_OVERRIDE
    ROOT_CONFIG --> JS_OVERRIDE
    ROOT_CONFIG --> TEST_OVERRIDE
```

Sources: [.eslintrc.yml:19-47](), [client/.eslintrc.yml:1-18](), [server/models/entities/.eslintrc.yml:1-9]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [support/docker/Dockerfile-nightly](support/docker/Dockerfile-nightly)
- [support/docker/Dockerfile-stable](support/docker/Dockerfile-stable)
- [support/docker/entrypoint.sh](support/docker/entrypoint.sh)

</details>



This document covers the deployment strategies, containerization approaches, and production setup options for Kresus. It focuses on the Docker-based deployment system and configuration management for production environments.

For detailed Docker implementation specifics, see [Docker Deployment](#7.1).

## Deployment Overview

Kresus supports multiple deployment strategies, with Docker containerization being the primary production deployment method. The system provides two distinct Docker image variants and automated build processes for different deployment scenarios.

```mermaid
graph TB
    subgraph "Deployment Strategies"
        DOCKER_STABLE["docker-stable<br/>Yarn Global Install"]
        DOCKER_NIGHTLY["docker-nightly<br/>Source Build"]
        MANUAL["manual<br/>Direct Installation"]
    end
    
    subgraph "Build Sources"
        NPM_REGISTRY["NPM Registry<br/>kresus package"]
        GITHUB_MAIN["GitHub main branch<br/>Latest Source"]
        LOCAL_SOURCE["Local Source<br/>Development Build"]
    end
    
    subgraph "Runtime Components"
        NODEJS["Node.js 18<br/>Application Runtime"]
        PYTHON3["Python 3<br/>Woob Framework"]
        SQLITE_DB["SQLite Database<br/>Data Storage"]
        CONFIG_INI["config.ini<br/>Configuration"]
    end
    
    DOCKER_STABLE --> NPM_REGISTRY
    DOCKER_NIGHTLY --> GITHUB_MAIN
    MANUAL --> LOCAL_SOURCE
    
    DOCKER_STABLE --> NODEJS
    DOCKER_NIGHTLY --> NODEJS
    MANUAL --> NODEJS
    
    NODEJS --> PYTHON3
    NODEJS --> SQLITE_DB
    NODEJS --> CONFIG_INI
    
    style DOCKER_STABLE fill:#e8f5e8
    style DOCKER_NIGHTLY fill:#fff8e1
    style MANUAL fill:#f3e5f5
```

**Sources:** [support/docker/Dockerfile-stable:1-59](), [support/docker/Dockerfile-nightly:1-70]()

## Docker Container Architecture

The Docker deployment system uses a multi-stage approach with distinct images for stable releases and nightly builds. Both images share a common base configuration but differ in their application installation methodology.

```mermaid
graph TB
    subgraph "Container Initialization"
        ENTRYPOINT["entrypoint.sh<br/>Container Setup"]
        USER_SETUP["User ID Mapping<br/>LOCAL_USER_ID"]
        GIT_CONFIG["Git Configuration<br/>woob requirements"]
        WOOB_INSTALL["Woob Installation<br/>pip install -U woob"]
    end
    
    subgraph "Application Layer"
        STABLE_APP["Stable: yarn global add kresus<br/>NPM Package Install"]
        NIGHTLY_APP["Nightly: GitHub Source<br/>yarn build:prod"]
        CONFIG_MOUNT["config.ini<br/>/opt/config.ini"]
        DATA_VOLUME["Data Volume<br/>/home/user/data"]
    end
    
    subgraph "Runtime Environment"
        KRESUS_BIN["bin/kresus.js<br/>Application Entry"]
        NODE_ENV["NODE_ENV=production"]
        KRESUS_DIR["KRESUS_DIR=/home/user/data"]
        HOST_BINDING["HOST=0.0.0.0"]
    end
    
    ENTRYPOINT --> USER_SETUP
    USER_SETUP --> GIT_CONFIG
    GIT_CONFIG --> WOOB_INSTALL
    
    WOOB_INSTALL --> STABLE_APP
    WOOB_INSTALL --> NIGHTLY_APP
    
    STABLE_APP --> CONFIG_MOUNT
    NIGHTLY_APP --> CONFIG_MOUNT
    CONFIG_MOUNT --> DATA_VOLUME
    
    DATA_VOLUME --> KRESUS_BIN
    KRESUS_BIN --> NODE_ENV
    NODE_ENV --> KRESUS_DIR
    KRESUS_DIR --> HOST_BINDING
```

**Sources:** [support/docker/entrypoint.sh:1-38](), [support/docker/Dockerfile-stable:15-58](), [support/docker/Dockerfile-nightly:15-69]()

## Configuration Management

The deployment system uses environment variables and configuration files to manage runtime settings. The `config.example.ini` file serves as the base configuration template for Docker deployments.

| Configuration Method | Location | Purpose |
|---------------------|----------|----------|
| Environment Variables | Container ENV | Runtime behavior control |
| config.ini | `/opt/config.ini` | Application configuration |
| Data Volume | `/home/user/data` | Persistent data storage |
| User Mapping | `LOCAL_USER_ID` | File permission management |

### Key Environment Variables

The Docker containers define several critical environment variables for production operation:

```mermaid
graph LR
    subgraph "Environment Configuration"
        LC_ALL["LC_ALL=C.UTF-8<br/>Locale Setting"]
        LANG["LANG=C.UTF-8<br/>Language Setting"]
        HOST_VAR["HOST=0.0.0.0<br/>Network Binding"]
        KRESUS_DIR_VAR["KRESUS_DIR=/home/user/data<br/>Data Directory"]
        NODE_ENV_VAR["NODE_ENV=production<br/>Runtime Mode"]
        PYTHON_EXEC["KRESUS_PYTHON_EXEC=python3<br/>Python Runtime"]
        IS_NIGHTLY_VAR["IS_NIGHTLY=1<br/>Nightly Build Flag"]
    end
    
    subgraph "Runtime Impact"
        LOCALE_SETUP["UTF-8 Locale Support"]
        NETWORK_ACCESS["External Network Access"]
        DATA_PERSISTENCE["Persistent Data Storage"]
        PROD_OPTIMIZATIONS["Production Optimizations"]
        PYTHON_INTEGRATION["Woob Framework Integration"]
        BUILD_BEHAVIOR["Conditional Update Logic"]
    end
    
    LC_ALL --> LOCALE_SETUP
    LANG --> LOCALE_SETUP
    HOST_VAR --> NETWORK_ACCESS
    KRESUS_DIR_VAR --> DATA_PERSISTENCE
    NODE_ENV_VAR --> PROD_OPTIMIZATIONS
    PYTHON_EXEC --> PYTHON_INTEGRATION
    IS_NIGHTLY_VAR --> BUILD_BEHAVIOR
```

**Sources:** [support/docker/Dockerfile-stable:47-52](), [support/docker/Dockerfile-nightly:56-62]()

## Dependency Management

The deployment process manages multiple dependency layers including system packages, Python libraries, and Node.js modules. The dependency installation is optimized for Docker layer caching.

### System Dependencies

Both Docker images install comprehensive system dependencies required for Woob framework operation:

- **Python Runtime**: `python3`, `python3-dev`, `python3-pip`, `python3-jose`
- **Build Tools**: `build-essential`, `gcc`, `g++`, `git`
- **Graphics Libraries**: `libjpeg-dev`, `libopenjp2-7-dev`, `libfreetype6-dev`, `libwebp-dev`
- **XML Processing**: `libxml2-dev`, `libxslt-dev`
- **PDF Processing**: `mupdf-tools`
- **Rust Toolchain**: Required for certain Python dependencies

### Python Dependencies

The system installs specific Python packages with version constraints to ensure Woob compatibility:

- `selenium<4.1.4` - Version constrained for Python 3.7 compatibility
- Core libraries: `simplejson`, `BeautifulSoup4`, `PyExecJS`, `typing-extensions`
- Financial libraries: `schwifty`, `pycountry`, `Crypto`, `jwt`
- Document processing: `pdfminer.six`, `Pillow`, `xlrd`, `chompjs`

**Sources:** [support/docker/Dockerfile-stable:8-39](), [support/docker/Dockerfile-nightly:8-39]()

## Build Variants

The system provides two distinct build approaches optimized for different deployment scenarios:

### Stable Build Process

The stable variant uses the published NPM package for consistent production deployments:

1. **Global Installation**: `yarn global add kresus --prefix /home/user/app --production`
2. **Package Source**: Installs from NPM registry
3. **Update Strategy**: `yarn global upgrade kresus` during container startup
4. **Optimization**: Production-only dependencies

### Nightly Build Process

The nightly variant builds directly from source for latest development features:

1. **Source Download**: Downloads from GitHub main branch
2. **Build Process**: `yarn build:prod` compilation step
3. **Dependency Cleanup**: Removes development dependencies post-build
4. **Database Support**: Adds `sqlite3` package specifically
5. **No Updates**: Source is fixed at container build time

**Sources:** [support/docker/Dockerfile-stable:42-44](), [support/docker/Dockerfile-nightly:42-52](), [support/docker/entrypoint.sh:23-27]()

## Runtime Security and User Management

The deployment system implements security best practices through user management and permission control:

```mermaid
graph TB
    subgraph "Security Setup"
        ROOT_INIT["Root Initialization<br/>System Setup"]
        USER_CREATE["User Creation<br/>useradd -d /home/user"]
        UID_MAPPING["UID Mapping<br/>LOCAL_USER_ID"]
        PERMISSION_SETUP["Permission Setup<br/>chown -R user:user"]
    end
    
    subgraph "Runtime Execution"
        CONFIG_PERMS["Config Permissions<br/>chmod 600 /opt/config.ini"]
        USER_SWITCH["User Switch<br/>exec su user"]
        APP_LAUNCH["Application Launch<br/>bin/kresus.js"]
    end
    
    ROOT_INIT --> USER_CREATE
    USER_CREATE --> UID_MAPPING
    UID_MAPPING --> PERMISSION_SETUP
    PERMISSION_SETUP --> CONFIG_PERMS
    CONFIG_PERMS --> USER_SWITCH
    USER_SWITCH --> APP_LAUNCH
```

The `entrypoint.sh` script handles the transition from root initialization to unprivileged execution, ensuring that the application runs with appropriate user permissions while maintaining access to mounted data volumes.

**Sources:** [support/docker/entrypoint.sh:9-37]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [support/docker/Dockerfile-nightly](support/docker/Dockerfile-nightly)
- [support/docker/Dockerfile-stable](support/docker/Dockerfile-stable)
- [support/docker/entrypoint.sh](support/docker/entrypoint.sh)

</details>



This document covers the Docker containerization and deployment system for Kresus. It explains how the application is packaged into Docker images, the container runtime configuration, and the deployment workflows. For general deployment strategies and production setup, see [Deployment](#7).

The Docker deployment system provides two container variants: a stable image built from the published npm package and a nightly image built from the latest source code. Both images include all necessary dependencies including the Woob framework for bank integration.

## Container Architecture

The Kresus Docker deployment uses a multi-layered container architecture that packages both the Node.js server and the pre-built React client application along with all Python dependencies required for bank connectivity.

```mermaid
graph TB
    subgraph "Docker Container"
        subgraph "Base Layer (node:18)"
            NODE["Node.js 18 Runtime"]
            DEBIAN["Debian OS Dependencies"]
        end
        
        subgraph "System Dependencies"
            PYTHON["Python 3 + pip"]
            RUST["Rust Toolchain"]
            BUILDTOOLS["Build Tools (gcc, g++)"]
            LIBS["System Libraries (libxml2, libyaml, etc.)"]
        end
        
        subgraph "Python Dependencies"
            WOOB["Woob Framework"]
            SELENIUM["selenium<4.1.4"]
            PYLIBS["Python Libraries (BeautifulSoup4, PyExecJS, etc.)"]
        end
        
        subgraph "Kresus Application"
            SERVER["Kresus Server (bin/kresus.js)"]
            CLIENT["Pre-built React Client"]
            CONFIG["config.example.ini"]
        end
        
        subgraph "Runtime Environment"
            USER["Non-root user (UID: 9001)"]
            DATADIR["/home/user/data (Volume)"]
            ENTRYPOINT["entrypoint.sh"]
        end
    end
    
    NODE --> PYTHON
    PYTHON --> RUST
    RUST --> WOOB
    WOOB --> SERVER
    SERVER --> CLIENT
    ENTRYPOINT --> USER
    USER --> DATADIR
    CONFIG --> SERVER
```

**Container Runtime Flow**

```mermaid
sequenceDiagram
    participant D as "Docker Engine"
    participant E as "entrypoint.sh"
    participant W as "Woob"
    participant K as "Kresus Server"
    participant U as "User Process"
    
    D->>E: "Start container with LOCAL_USER_ID"
    E->>E: "Map user ID for file permissions"
    E->>E: "Configure git credentials"
    E->>W: "pip install -U woob"
    alt Stable Image
        E->>K: "yarn global upgrade kresus"
    end
    E->>E: "chown -R user:user /home/user"
    E->>E: "Set config file permissions (600)"
    E->>U: "exec su user -c kresus"
    U->>K: "Start server on port 9876"
```

Sources: [support/docker/Dockerfile-nightly:1-70](), [support/docker/Dockerfile-stable:1-59](), [support/docker/entrypoint.sh:1-38]()

## Image Variants

Kresus provides two Docker image variants with different build strategies and use cases:

| Variant | Source | Build Process | Use Case |
|---------|--------|---------------|----------|
| **Stable** | npm package `kresus` | `yarn global add kresus` | Production deployments |
| **Nightly** | GitHub main branch | Download + `yarn build:prod` | Testing latest features |

### Stable Image Build Process

The stable image installs Kresus from the published npm package, providing a tested and stable version for production use.

```mermaid
graph LR
    BASE["node:18"] --> DEPS["System Dependencies"]
    DEPS --> PYTHON["Python + Woob Dependencies"]
    PYTHON --> RUST["Rust Toolchain"]
    RUST --> NPM["yarn global add kresus"]
    NPM --> CONFIG["Copy config.example.ini"]
    CONFIG --> ENTRYPOINT["Setup entrypoint.sh"]
    ENTRYPOINT --> STABLE["Stable Image"]
```

Sources: [support/docker/Dockerfile-stable:44](), [support/docker/Dockerfile-stable:58]()

### Nightly Image Build Process

The nightly image builds Kresus from the latest source code, providing access to unreleased features and fixes.

```mermaid
graph LR
    BASE["node:18"] --> DEPS["System Dependencies"] 
    DEPS --> PYTHON["Python + Woob Dependencies"]
    PYTHON --> RUST["Rust Toolchain"]
    RUST --> DOWNLOAD["wget main.zip from GitHub"]
    DOWNLOAD --> BUILD["yarn && yarn build:prod"]
    BUILD --> CLEANUP["Remove dev dependencies"]
    CLEANUP --> SQLITE["yarn add sqlite3"]
    SQLITE --> PROD["yarn --production"]
    PROD --> NIGHTLY["Nightly Image"]
```

Sources: [support/docker/Dockerfile-nightly:42-52](), [support/docker/Dockerfile-nightly:62]()

## Container Configuration

### Environment Variables

The Docker containers use several environment variables to configure the Kresus runtime:

| Variable | Value | Purpose |
|----------|-------|---------|
| `LC_ALL` | `C.UTF-8` | Locale configuration |
| `LANG` | `C.UTF-8` | Language setting |
| `HOST` | `0.0.0.0` | Bind to all interfaces |
| `KRESUS_DIR` | `/home/user/data` | Data directory path |
| `NODE_ENV` | `production` | Node.js environment |
| `KRESUS_PYTHON_EXEC` | `python3` | Python executable for Woob |
| `IS_NIGHTLY` | `1` | Nightly image flag |
| `LOCAL_USER_ID` | `9001` | Runtime user ID mapping |

Sources: [support/docker/Dockerfile-nightly:56-62](), [support/docker/Dockerfile-stable:47-52](), [support/docker/entrypoint.sh:9]()

### Volume and Port Configuration

The containers expose port `9876` for the web interface and mount a data volume for persistent storage:

- **Exposed Port**: `9876` - Kresus web server
- **Volume Mount**: `/home/user/data` - Database and configuration storage
- **Config File**: `/opt/config.ini` - Application configuration

Sources: [support/docker/Dockerfile-nightly:64-66](), [support/docker/Dockerfile-stable:54-55]()

## Dependency Management

### System Dependencies

Both Docker images install comprehensive system dependencies required for the Woob framework and bank connectivity:

**Core Dependencies**: `python3`, `python3-dev`, `python3-pip`, `locales`, `git`

**Build Dependencies**: `build-essential`, `gcc`, `g++`, `libffi-dev`

**XML/Web Processing**: `libxml2-dev`, `libxslt-dev`, `libyaml-dev`

**Image Processing**: `libtiff-dev`, `libjpeg-dev`, `libopenjp2-7-dev`, `libfreetype6-dev`, `libwebp-dev`

**PDF Processing**: `mupdf-tools`, `zlib1g-dev`

Sources: [support/docker/Dockerfile-nightly:8-13](), [support/docker/Dockerfile-stable:8-13]()

### Python Dependencies

The images install specific Python packages required for bank module functionality:

**Core Package**: `woob` - Installed/upgraded at runtime via entrypoint

**Selenium**: `selenium<4.1.4` - Version pinned for Python 3.7 compatibility

**Data Processing**: `simplejson`, `BeautifulSoup4`, `PyExecJS`, `pdfminer.six`, `Pillow`

**Banking/Crypto**: `pycountry`, `Crypto`, `jwt`, `schwifty`

**Additional**: `xlrd`, `chompjs`, `deprecated`, `typing-extensions`

Sources: [support/docker/Dockerfile-nightly:36-39](), [support/docker/entrypoint.sh:20]()

## Runtime Startup Sequence

The `entrypoint.sh` script orchestrates the container startup process, handling user permissions, dependency updates, and application launch:

```mermaid
graph TD
    START["Container Start"] --> USERID["Map LOCAL_USER_ID to user account"]
    USERID --> GIT["Configure git credentials"]
    GIT --> WOOB["pip install -U woob"]
    WOOB --> STABLE_CHECK{"IS_NIGHTLY set?"}
    STABLE_CHECK -->|No| UPDATE["yarn global upgrade kresus"]
    STABLE_CHECK -->|Yes| PERMS["Set file permissions"]
    UPDATE --> PERMS
    PERMS --> CONFIG["Set config.ini permissions (600)"]
    CONFIG --> EXEC["exec su user -c kresus"]
    EXEC --> KRESUS["Kresus Server Running"]
```

**User Permission Handling**: The entrypoint maps the `LOCAL_USER_ID` environment variable to the container's `user` account, ensuring proper file ownership for mounted volumes.

**Dynamic Updates**: For stable images, Kresus is upgraded on each startup. For nightly images, only Woob is updated to ensure the latest bank modules.

**Security**: Configuration files are set with restrictive permissions (`600`) and the application runs as a non-root user.

Sources: [support/docker/entrypoint.sh:9-37]()

## Build and Deployment Workflow

The Docker deployment integrates with the overall build system to create distributable container images:

```mermaid
graph TB
    subgraph "Source Code"
        SRC["TypeScript/React Source"]
        DOCKER_FILES["Dockerfile-stable<br/>Dockerfile-nightly<br/>entrypoint.sh"]
    end
    
    subgraph "Build Process"
        WEBPACK["Webpack Build (Client)"]
        TSC["TypeScript Compilation (Server)"]
        NPM_PUBLISH["npm publish kresus"]
    end
    
    subgraph "Docker Build"
        STABLE_BUILD["docker build -f Dockerfile-stable"]
        NIGHTLY_BUILD["docker build -f Dockerfile-nightly"]
    end
    
    subgraph "Container Registry"
        STABLE_IMAGE["kresus:stable"]
        NIGHTLY_IMAGE["kresus:nightly"]
    end
    
    SRC --> WEBPACK
    SRC --> TSC
    WEBPACK --> NPM_PUBLISH
    TSC --> NPM_PUBLISH
    
    NPM_PUBLISH --> STABLE_BUILD
    SRC --> NIGHTLY_BUILD
    DOCKER_FILES --> STABLE_BUILD
    DOCKER_FILES --> NIGHTLY_BUILD
    
    STABLE_BUILD --> STABLE_IMAGE
    NIGHTLY_BUILD --> NIGHTLY_IMAGE
```

The stable image depends on the npm publication workflow, while the nightly image builds directly from source, providing two complementary deployment paths for different use cases.

Sources: [support/docker/Dockerfile-stable:44](), [support/docker/Dockerfile-nightly:43-47]()