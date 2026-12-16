<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)
- [third-party-dependencies.json](third-party-dependencies.json)

</details>



## Purpose and Scope

This document provides a high-level overview of ezBookkeeping's full-stack system architecture, covering the frontend (Vue.js), backend (Go), and their interaction patterns. As a parent page, it introduces the core architectural pillars and delegates deep technical details to the respective child pages.

For comprehensive details, refer to the child pages:
- Backend Architecture: See [Backend Architecture](#2.1)
- Web Server and Routing: See [Web Server and Routing](#2.2)
- Frontend Architecture: See [Frontend Architecture](#2.3)
- State Management with Pinia: See [State Management with Pinia](#2.4)
- Data Layer and Models: See [Data Layer and Models](#2.5)

Sources:
- [cmd/webserver.go:32-42]()

---

## Full-Stack Architecture Overview

ezBookkeeping adopts a traditional three-tier architecture combining a Vue.js frontend client with a Go backend web service and relational database persistence.

### System Architecture Overview Diagram

```mermaid
graph TB
    subgraph PresentationLayer ["Presentation Layer (Vue.js)"]
        Browser["Web Browser"]
        VuetifyComp["Vuetify Desktop UI<br/>vite.config.ts:130"]
        F7Comp["Framework7 Mobile UI<br/>src/mobile.html:1"]
        PiniaStores["Pinia Stores"]
        
        Browser --> VuetifyComp
        Browser --> F7Comp
        VuetifyComp --> PiniaStores
        F7Comp --> PiniaStores
    end
    
    subgraph ApplicationLayer ["Application Layer (Go)"]
        GinEngine["gin.Engine<br/>cmd/webserver.go:104"]
        WebServer["cmd.WebServer<br/>cmd/webserver.go:32"]
        ApiHandlers ["API Handlers<br/>pkg/api/"]
        
        WebServer --> GinEngine
        GinEngine --> ApiHandlers
    end
    
    subgraph DataLayer ["Data Layer (Xorm ORM)"]
        UserStore["datastore.Container.UserStore"]
        UserDataStore["datastore.Container.UserDataStore"]
        DB[("Database Engine<br/>SQLite / MySQL / PostgreSQL")]
        
        ApiHandlers --> UserStore
        ApiHandlers --> UserDataStore
        UserStore --> DB
        UserDataStore --> DB
    end
    
    PiniaStores -->|"HTTP/JSON REST API"| GinEngine
```

Sources:
- [vite.config.ts:130]()
- [src/mobile.html:1-42]()
- [cmd/webserver.go:32]()
- [cmd/webserver.go:104]()

---

## 2.1 Backend Architecture

The backend is implemented in Go utilizing the Gin web framework [cmd/webserver.go:12]() and follows a service layer pattern built on top of the Xorm ORM. The application initializes subsystems sequentially during startup via `startWebServer` in `cmd/webserver.go` [cmd/webserver.go:44-88](), handling configurations [pkg/settings/setting.go:19-26](), database schema synchronization [cmd/webserver.go:53-59](), request ID generation [cmd/webserver.go:62](), and background cron tasks [cmd/webserver.go:83]().

For detailed coverage of the Go backend structure, service layer patterns, and transaction handling, see [Backend Architecture](#2.1).

Sources:
- [cmd/webserver.go:12]()
- [cmd/webserver.go:44-88]()
- [cmd/webserver.go:53-59]()
- [pkg/settings/setting.go:19-26]()

---

## 2.2 Web Server and Routing

The web server component, orchestrated via `cmd.WebServer` in `cmd/webserver.go` [cmd/webserver.go:32-42](), initializes the `gin.Engine` router instance [cmd/webserver.go:104](). It applies global middleware stacks such as recovery and compression [cmd/webserver.go:105-116](), registers custom validation rules [cmd/webserver.go:118-129](), and configures static asset hosting alongside single-page application (SPA) fallbacks for both desktop and mobile views [cmd/webserver.go:136-164]().

For further details on middleware configuration, API route organization, and request/response cycles, see [Web Server and Routing](#2.2).

Sources:
- [cmd/webserver.go:32-42]()
- [cmd/webserver.go:104-164]()

---

## 2.3 Frontend Architecture

The frontend is built using Vue 3 and employs a dual UI strategy that shares common business logic while rendering platform-optimized interfaces: a desktop UI powered by Vuetify [package.json:51]() and a mobile UI powered by Framework7 [package.json:32](). Vite serves as the build system for bundling assets, compiling TypeScript, and generating production-ready static files served by the Go backend [package.json:14-20]().

For deep technical insights into the frontend structure, component organization, and build setup, see [Frontend Architecture](#2.3).

Sources:
- [package.json:14-51]()

---

## 2.4 State Management with Pinia

Client-side state is managed centrally using Pinia stores [package.json:41](). Stores are modularized by domain (e.g., user session, accounts, transactions, and preferences) and encapsulate reactive state variables, getters, and asynchronous actions. Complex workflows coordinate multiple stores to handle dependent data fetching, form state synchronization, and UI updates.

For detailed documentation on store architecture, dependencies, and coordination patterns, see [State Management with Pinia](#2.4).

Sources:
- [package.json:41]()

---

## 2.5 Data Layer and Models

ezBookkeeping abstracts persistent storage across three distinct database stores managed via Xorm: `UserStore` (for user accounts, authentication, and two-factor tokens), `TokenStore` (for session token records), and `UserDataStore` (for financial records including accounts, transactions, categories, tags, templates, and cloud settings). The database schema is automatically verified and synchronized on startup when `auto_update_database` is enabled [conf/ezbookkeeping.ini:76]().

For comprehensive information on entity relationships, schema migrations, and ORM usage patterns, see [Data Layer and Models](#2.5).

### Backend Initialization and Database Sync Flow

```mermaid
graph TD
    Start["startWebServer()<br/>cmd/webserver.go:44"] --> LoadConfig["initializeSystem()<br/>cmd/webserver.go:46"]
    LoadConfig --> UpdateDB["updateAllDatabaseTablesStructure()<br/>cmd/webserver.go:53"]
    UpdateDB --> SyncUser["datastore.InitializeDataStore()<br/>cmd/initializer.go:68"]
    SyncUser --> InitRouter["gin.New()<br/>cmd/webserver.go:104"]
```

Sources:
- [cmd/webserver.go:44-46]()
- [cmd/webserver.go:53]()
- [cmd/webserver.go:104]()
- [cmd/initializer.go:68]()
- [conf/ezbookkeeping.ini:76]()

---

