<!-- source: DeepWiki mcp.deepwiki.com · repo kresusapp/kresus · page 2 System Architecture · fetched 2026-11-12 -->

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

