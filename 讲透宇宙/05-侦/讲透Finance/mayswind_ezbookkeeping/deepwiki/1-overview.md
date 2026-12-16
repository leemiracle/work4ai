<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [contributors.json](contributors.json)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pkg/locales/all_locales.go](pkg/locales/all_locales.go)
- [pkg/locales/el.go](pkg/locales/el.go)
- [pkg/locales/hi.go](pkg/locales/hi.go)
- [pkg/locales/pl.go](pkg/locales/pl.go)
- [src/locales/hi.json](src/locales/hi.json)
- [src/locales/index.ts](src/locales/index.ts)
- [third-party-dependencies.json](third-party-dependencies.json)

</details>



This document introduces the ezBookkeeping project: its purpose as a personal finance management application, high-level architecture overview, and key features. As a parent page, it provides a high-level summary of the application and points to dedicated child pages for setup, local development, and codebase organization.

For detailed setup and environment configuration instructions, see [Getting Started](#1.1). For a complete map of the codebase directories and packages, see [Repository Structure](#1.2).

---

## What Is ezBookkeeping?

ezBookkeeping is a lightweight, self-hosted personal finance application designed to help users efficiently manage and analyze their daily transactions and financial data with a clean, intuitive interface [README.md:12-13](). It enables users to record income, expenses, transfers, and adjustments, supports bulk import/export of financial data in multiple popular formats, and provides in-depth statistics and visualization to explore financial trends [README.md:13]().

The system is implemented as a full-stack web application combining a Go backend and a Vue 3 frontend served from a single process. The frontend uses a dual UI strategy, offering optimized UIs for both desktop browsers and mobile devices with PWA support [README.md:15-16]().

Key metadata:
- **Current version:** Defined in `package.json` [package.json:3-3]() and managed via build processes.
- **Go module:** `github.com/mayswind/ezbookkeeping` [go.mod:1-1]()
- **License:** MIT [README.md:2-2]()
- **Supported platforms:** Windows, macOS, Linux; CPU architectures: x86, amd64, ARM [README.md:27-28]()

Sources: [README.md:2-2](), [README.md:12-16](), [README.md:27-28](), [package.json:3-3](), [go.mod:1-1]()

---

## Key Features

ezBookkeeping integrates robust bookkeeping, data analysis, localization, security, and AI-powered functionalities:

| Category | Features |
|---|---|
| **Bookkeeping** | Income, expense, transfer, and balance modification transactions; two-level account and category hierarchies; tagging; recurring/scheduled transactions; transaction image attachments; geographic location tracking with map display [README.md:40-44]() |
| **Data Analysis** | Comprehensive filtering, advanced search, statistical calculations with monthly and daily aggregations, multiple chart types (pie, bar, line, Sankey), and custom multi-dimensional insights exploration [README.md:44]() |
| **Data Import/Export** | Support for CSV, Excel, OFX, QFX, QIF, IIF, Camt.052, Camt.053, MT940, GnuCash, Firefly III, Beancount, Alipay, WeChat Pay, and more with custom column mapping, rules, and scripts [README.md:55-58]() |
| **Localization** | Multi-language (e.g., Polish [pkg/locales/pl.go:7-10](), Hindi [pkg/locales/hi.go:7-10]()), multi-currency, multi-timezone support; custom formatting of dates, numbers, currencies; calendar support [README.md:45-49]() |
| **Security** | Two-factor authentication (2FA), OIDC external authentication, login rate limiting, PIN code and WebAuthn application lock [README.md:50-54]() |
| **AI-Powered Features** | AI-powered text and receipt image recognition, AI custom chart generation, Model Context Protocol (MCP) for AI integration, Agent Skill and API command-line script tools for AI integration [README.md:35-38]() |
| **Deployment** | Cross-platform Docker images, binary installation; supports SQLite, MySQL, PostgreSQL databases; runs on x86, amd64, ARM architectures [README.md:24-28]() |

Sources: [README.md:24-28](), [README.md:35-38](), [README.md:40-44](), [README.md:45-49](), [README.md:50-54](), [README.md:55-58](), [pkg/locales/pl.go:7-10](), [pkg/locales/hi.go:7-10]()

---

## High-Level Architecture Overview

The system architecture bridges a high-performance Gin-based Go backend with a modern Vue 3 single-page application frontend. The frontend uses a dual UI strategy powered by Vuetify for desktop and Framework7 for mobile, sharing core business logic.

### ezBookkeeping System Topology
```mermaid
graph TD
    subgraph ClientLayer["Client Layer (Browser/PWA)"]
        DesktopUI["Vuetify Desktop UI"]
        MobileUI["Framework7 Mobile UI"]
    end

    subgraph FrontendApp["Frontend Application (Vue 3)"]
        PiniaStores["Pinia Stores"]
        I18n["vue-i18n"]
        Axios["Axios HTTP Client"]
        VitePWA["VitePWA"]
    end

    subgraph BackendApp["Backend Application (Go)"]
        GinServer["Gin Web Server (gin-gonic/gin)"]
        ApiHandlers["API Handlers (pkg/api/)"]
        Services["Service Layer (pkg/services/)"]
        XormEngine["Xorm Engine (xorm.io/xorm)"]
        CLITools["CLI Tools (cmd/)"]
    end

    subgraph Persistence["Persistence Layer"]
        DB["Relational DB (SQLite/MySQL/Postgres)"]
    end

    DesktopUI --> PiniaStores
    MobileUI --> PiniaStores
    PiniaStores --> I18n
    PiniaStores --> Axios
    DesktopUI -- "PWA Support" --> VitePWA
    MobileUI -- "PWA Support" --> VitePWA
    Axios -- "REST API" --> GinServer
    
    GinServer --> ApiHandlers
    ApiHandlers --> Services
    Services --> XormEngine
    XormEngine --> DB
    CLITools --> DB
```
Sources: [README.md:15-16](), [go.mod:16-39](), [package.json:21-52]()

### CLI and Execution Entry Point Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Action / Command"]
        RunServer["Run Web Server"]
        ManageDB["Manage Database"]
        ManageUserData["Manage User Data"]
    end

    subgraph CodeEntitySpace["Code Entities"]
        MainFunc["main() entry point"]
        CliCmd["urfave/cli Command"]
        WebServerCmd["WebServer in cmd/"]
        DatabaseCmd["Database in cmd/"]
        UserDataCmd["UserData in cmd/"]
    end

    RunServer --> MainFunc
    ManageDB --> MainFunc
    ManageUserData --> MainFunc

    MainFunc --> CliCmd
    CliCmd --> WebServerCmd
    CliCmd --> DatabaseCmd
    CliCmd --> UserDataCmd
```
Sources: [go.mod:29-29]()

---

## Getting Started & Repository Structure

To set up your local development environment, execute build scripts (`build.sh` or `build.bat`), run the backend server with configuration files (`conf/ezbookkeeping.ini`), or get started quickly using Docker, see [Getting Started](#1.1).

For a comprehensive guide on navigating the directory layout, including `cmd/`, `pkg/` (`api/`, `services/`, `models/`, `converters/`, `llm/`, `mcp/`, `exchangerates/`), `src/` (`views/`, `components/`, `stores/`, `locales/`), and auxiliary directories (`public/`, `templates/`, `testdata/`, `docker/`, `skills/`), see [Repository Structure](#1.2).

Sources: [README.md:69-111]()

---

