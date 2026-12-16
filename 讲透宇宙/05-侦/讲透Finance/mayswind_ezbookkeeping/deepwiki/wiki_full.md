# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitea/workflows/docker-release.yml](.gitea/workflows/docker-release.yml)
- [.gitea/workflows/docker-snapshot.yml](.gitea/workflows/docker-snapshot.yml)
- [.github/actions/build-freebsd-backend/action.yml](.github/actions/build-freebsd-backend/action.yml)
- [.github/actions/build-freebsd-package/action.yml](.github/actions/build-freebsd-package/action.yml)
- [.github/actions/build-linux-docker-and-package/action.yml](.github/actions/build-linux-docker-and-package/action.yml)
- [.github/actions/build-macos-backend/action.yml](.github/actions/build-macos-backend/action.yml)
- [.github/actions/build-macos-package/action.yml](.github/actions/build-macos-package/action.yml)
- [.github/actions/build-windows-backend/action.yml](.github/actions/build-windows-backend/action.yml)
- [.github/workflows/build-non-main-branch.yml](.github/workflows/build-non-main-branch.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/build-snapshot.yml](.github/workflows/build-snapshot.yml)
- [Dockerfile](Dockerfile)
- [build.bat](build.bat)
- [build.ps1](build.ps1)
- [build.sh](build.sh)
- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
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



This page provides a comprehensive guide to setting up and developing ezBookkeeping locally. It covers cloning the repository, installing necessary toolchains (`npm` and Go), building the application using provided scripts (`build.sh` / `build.bat`), running the development server for the frontend, and launching the backend with its configuration. Additionally, a quick start guide for Docker deployment and the underlying multi-stage build pipeline is included.

## Local Development Setup

To begin local development, you need to clone the ezBookkeeping repository and install the required toolchain dependencies.

### Prerequisites

Ensure you have the following tools installed on your system:
*   **Git**: For cloning the repository and tracking versions.
*   **Golang**: Version 1.27.3 or newer for compiling the backend server `[Dockerfile:2]()`.
*   **GCC**: A C compiler required by Go for certain database and system packages `[build.sh:114]()`.
*   **Node.js**: Version 26.13.0 or newer for building the frontend assets `[Dockerfile:22]()`.
*   **npm**: Node Package Manager, bundled with Node.js `[build.sh:119]()`.
*   **Docker**: For building or running the application via containerization.

Sources:
- [Dockerfile:2-22]()
- [build.sh:114-119]()

### Cloning the Repository

Clone the ezBookkeeping repository from GitHub:
```bash
git clone https://github.com/mayswind/ezbookkeeping.git
cd ezbookkeeping
```

Sources:
- [Dockerfile:16]()

### Building from Source

The project provides build automation scripts for Linux/macOS (`build.sh`) and Windows (`build.bat`). These scripts compile both the Vue.js frontend and the Go backend.

#### Build Script Usage

The `build.sh` script `[build.sh:1-252]()` supports several targets:
*   `backend`: Compiles only the Go backend binary `[build.sh:38]()`.
*   `frontend`: Compiles only the Vue.js frontend application files `[build.sh:39]()`.
*   `package`: Compiles both frontend and backend, packaging them into an archive `[build.sh:40]()`.
*   `docker`: Builds the official Docker container image `[build.sh:41]()`.

Common flags include:
*   `-r`, `--release`: Builds in release mode `[build.sh:44]()`.
*   `-o`, `--output <filename>`: Specifies the output package filename `[build.sh:45]()`.
*   `--no-lint`: Bypasses lint checks `[build.sh:47]()`.
*   `--no-test`: Skips unit test execution `[build.sh:48]()`.

Sources:
- [build.sh:1-252]()

#### Building on Linux / macOS

To compile and package the application into a `.tar.gz` archive:
```bash
./build.sh package -o ezbookkeeping.tar.gz
```
This script performs the following sequence:
1. Validates dependencies (`git`, `go`, `gcc`, `node`, `npm`, `tar`) `[build.sh:106-124]()`.
2. Downloads backend Go modules via `go get .` `[build.sh:146]()`.
3. Executes backend static analysis (`go vet`) `[build.sh:150]()`.
4. Executes backend unit tests (`go test ./...`) `[build.sh:163]()`.
5. Compiles the Go binary `ezbookkeeping` with trimmed paths and stripped symbol tables `[build.sh:190]()`.
6. Downloads frontend packages via `npm install` `[build.sh:196]()`.
7. Executes frontend linting (`npm run lint`) `[build.sh:200]()`.
8. Executes frontend unit tests (`npm run test`) `[build.sh:211]()`.
9. Builds the production frontend bundle (`npm run build`) `[build.sh:222]()`.
10. Organizes the compiled binaries, `dist` assets, `conf`, `templates`, and `LICENSE` into a staging folder `[build.sh:246-252]()`.
11. Generates the final archive file `[build.sh:241]()`.

Sources:
- [build.sh:1-252]()

---

## Running the Development Server (Frontend)

For frontend development, Vite provides a local development server with Hot Module Replacement (HMR).

To start the Vite development server using scripts defined in `package.json`:
```bash
npm install
npm run serve
```

Sources:
- [package.json:14-20]()
- [build.sh:196-225]()

---

## Running the Backend and Configuration

The backend application is written in Go and controlled via command-line flags and an INI configuration file.

### Configuration

The primary configuration file is located at `conf/ezbookkeeping.ini` `[conf/ezbookkeeping.ini:1-199]()`. It dictates global execution modes, HTTP binding details, database driver types, logging behavior, and storage options. For example, the `mode` setting `[conf/ezbookkeeping.ini:3]()` can be set to `production` or `development`, and the `http_port` `[conf/ezbookkeeping.ini:13]()` defines the server's listening port. The `database` section `[conf/ezbookkeeping.ini:47-49]()` specifies the database type (e.g., `sqlite3`) and connection details.

Sources:
- [conf/ezbookkeeping.ini:1-199]()

### Backend Initialization Flow

When starting the web server, the command processor invokes initialization functions that bind configuration values, setup loggers, and prepare data stores. The `cmd.initializeSystem` function `[cmd/initializer.go:22-163]()` is central to this process, loading the configuration `[cmd/initializer.go:53]()` and initializing various components like the data store `[cmd/initializer.go:68]()`, logger `[cmd/initializer.go:77]()`, and object storage `[cmd/initializer.go:86]()`.

Title: "Backend Initialization Flow"
```mermaid
graph TD
    Start["CLI Command: server run [cmd/webserver.go:32-42]()"] --> InitSys["cmd.initializeSystem() [cmd/initializer.go:22]()"]
    InitSys --> LoadCfg["settings.LoadConfiguration() [cmd/initializer.go:53]()"]
    LoadCfg --> InitStore["datastore.InitializeDataStore() [cmd/initializer.go:68]()"]
    InitStore --> InitLog["log.SetLoggerConfiguration() [cmd/initializer.go:77]()"]
    InitLog --> InitStorage["storage.InitializeStorageContainer() [cmd/initializer.go:86]()"]
    InitStorage --> AutoMigrate{"config.AutoUpdateDatabase [cmd/webserver.go:53]()"}
    AutoMigrate -->|Yes| RunMigrate["updateAllDatabaseTablesStructure() [cmd/webserver.go:54]()"]
    AutoMigrate -->|No| SetupRouter["gin.New() [cmd/webserver.go:104]()"]
    RunMigrate --> SetupRouter
    SetupRouter --> StartHttp["HTTP Server Listen & Serve [cmd/webserver.go:44-164]()"]
```
Sources:
- [cmd/initializer.go:22-163]()
- [cmd/webserver.go:32-164]()
- [conf/ezbookkeeping.ini:1-199]()

### Running the Backend Executable

After compiling the backend, run the server executable:
```bash
./ezbookkeeping server run
```
By default, the server listens on port `8080` `[conf/ezbookkeeping.ini:13]()`. Access the app at `http://localhost:8080/`. The `cmd.startWebServer` function `[cmd/webserver.go:44-49]()` is responsible for setting up the Gin router `[cmd/webserver.go:104]()` and starting the HTTP server.

Sources:
- [cmd/webserver.go:44-104]()
- [conf/ezbookkeeping.ini:13]()

---

## Docker Quickstart and Build Pipeline

ezBookkeeping provides official pre-built Docker images and supports local container builds using a multi-stage `Dockerfile`.

### Running with Docker

To run the latest container release:
```bash
docker run -p8080:8080 mayswind/ezbookkeeping
```

Sources:
- [Dockerfile:40-58]()

### Building a Docker Image from Source

To build a container image locally:
```bash
./build.sh docker
```

The multi-stage build process compiles binaries and assets inside isolated builder containers before packaging them into a minimal runtime image. The `Dockerfile` `[Dockerfile:1-58]()` defines these stages. The `build.sh` script `[build.sh:41]()` orchestrates the Docker build process.

Title: "Docker Multi-Stage Build Pipeline"
```mermaid
graph TD
    Start["Start Docker Build"] --> BackendBuild["Backend Builder Stage golang:1.27.3-alpine3.24 [Dockerfile:2]()"]
    BackendBuild --> CopyBe["COPY . . [Dockerfile:16]()"]
    CopyBe --> SetupBe["RUN docker/backend-build-pre-setup.sh [Dockerfile:17]()"]
    SetupBe --> ApkBe["RUN apk add git gcc g++ libc-dev [Dockerfile:18]()"]
    ApkBe --> RunBuildBe["RUN ./build.sh backend [Dockerfile:19]()"]
    RunBuildBe --> FrontendBuild["Frontend Builder Stage node:26.13.0-alpine3.24 [Dockerfile:22]()"]
    FrontendBuild --> CopyFe["COPY . . [Dockerfile:34]()"]
    CopyFe --> SetupFe["RUN docker/frontend-build-pre-setup.sh [Dockerfile:35]()"]
    SetupFe --> ApkFe["RUN apk add git [Dockerfile:36]()"]
    ApkFe --> RunBuildFeScript["RUN ./build.sh frontend [Dockerfile:37]()"]
    RunBuildFeScript --> FinalStage["Final Runtime Alpine Image alpine:3.24.3 [Dockerfile:40]()"]
    FinalStage --> AddUser["RUN addgroup adduser ezbookkeeping [Dockerfile:42]()"]
    AddUser --> CopyBinaries["COPY --from=be-builder ezbookkeeping /ezbookkeeping/ezbookkeeping [Dockerfile:51]()"]
    CopyBinaries --> CopyDist["COPY --from=fe-builder dist /ezbookkeeping/public [Dockerfile:52]()"]
    CopyDist --> CopyConf["COPY conf /ezbookkeeping/conf [Dockerfile:53]()"]
    CopyConf --> Finalize["EXPOSE 8080 & ENTRYPOINT /docker-entrypoint.sh [Dockerfile:57-58]()"]
```
Sources:
- [Dockerfile:1-58]()
- [build.sh:41]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [contributors.json](contributors.json)
- [etc/systemd/ezbookkeeping.service](etc/systemd/ezbookkeeping.service)
- [ezbookkeeping.go](ezbookkeeping.go)
- [pkg/locales/all_locales.go](pkg/locales/all_locales.go)
- [pkg/locales/el.go](pkg/locales/el.go)
- [pkg/locales/hi.go](pkg/locales/hi.go)
- [pkg/locales/pl.go](pkg/locales/pl.go)
- [src/desktop.html](src/desktop.html)
- [src/index.html](src/index.html)
- [src/lib/chardet/index.ts](src/lib/chardet/index.ts)
- [src/lib/file.ts](src/lib/file.ts)
- [src/locales/hi.json](src/locales/hi.json)
- [src/locales/index.ts](src/locales/index.ts)
- [src/mobile.html](src/mobile.html)
- [vite.config.ts](vite.config.ts)

</details>



This page maps the repository layout of `ezBookkeeping`, detailing the directory organization, code entity responsibilities, and structural separation between backend services (`cmd/`, `pkg/`), frontend applications (`src/`), and non-code deployment assets.

---

## Top-Level Repository Architecture

The `ezBookkeeping` codebase is organized as a unified repository containing a Go-based backend server and command-line tool, alongside a Vue 3 TypeScript single-page application frontend with dual UI adapters for desktop (`Vuetify`) and mobile (`Framework7`).

```mermaid
graph TD
    Root["ezBookkeeping Root"] --> Cmd["cmd/ - CLI Command Subpackages"]
    Root --> Pkg["pkg/ - Go Backend Modules"]
    Root --> Src["src/ - Vue 3 Frontend Source"]
    Root --> Public["public/ - Static Assets"]
    Root --> Templates["templates/ - HTML Templates"]
    Root --> Testdata["testdata/ - Test Fixtures"]
    Root --> Docker["docker/ - Containerization"]
    Root --> Skills["skills/ - AI Agent Tools"]
    Root --> Etc["etc/ - Deployment Configs"]
    
    Cmd --> MainGo["ezbookkeeping.go"]
    Src --> ViteConf["vite.config.ts"]
```

Sources:
- [ezbookkeeping.go:1-62]()
- [vite.config.ts:1-20]()

---

## `cmd/` — Command-Line Interface and Bootstrap

The `cmd/` directory contains all entry points for the `ezBookkeeping` command-line interface, powered by the `github.com/urfave/cli/v3` library [ezbookkeeping.go:10](). The main application entry point (`ezbookkeeping.go`) initializes core version variables (`core.Version`, `core.CommitHash`, `core.BuildTime`) and registers core command subpackages (`cmd.WebServer`, `cmd.Database`, `cmd.UserData`, `cmd.CronJobs`, `cmd.SecurityUtils`, `cmd.Utilities`) [ezbookkeeping.go:28-44]().

```mermaid
graph TD
    Main["ezbookkeeping.go:main()"] --> CliCmd["cli.Command"]
    CliCmd --> WebServer["cmd.WebServer"]
    CliCmd --> Database["cmd.Database"]
    CliCmd --> UserData["cmd.UserData"]
    CliCmd --> CronJobs["cmd.CronJobs"]
    CliCmd --> SecurityUtils["cmd.SecurityUtils"]
    CliCmd --> Utilities["cmd.Utilities"]
```

Sources:
- [ezbookkeeping.go:28-44]()

---

## `pkg/` — Backend Packages

The `pkg/` directory houses all Go backend packages, structuring the application into discrete API request handlers, business logic services, data models, exchange rate providers, internationalization dictionaries, and AI integrations.

```mermaid
graph TD
    PkgDir["pkg/"] --> Api["api/ - REST & Model Context Protocol Handlers"]
    PkgDir --> Services["services/ - Business Logic Layer"]
    PkgDir --> Models["models/ - Database Entities & DTOs"]
    PkgDir --> Converters["converters/ - Import/Export Parsers"]
    PkgDir --> Llm["llm/ - LLM Providers"]
    PkgDir --> Mcp["mcp/ - Model Context Protocol Engine"]
    PkgDir --> ExchangeRates["exchangerates/ - Forex Data Sources"]
    PkgDir --> Locales["locales/ - Backend i18n"]
```

Sources:
- [ezbookkeeping.go:12-14]()
- [pkg/locales/all_locales.go:1-78]()

### Backend Submodule Breakdown and Code Entity Mapping

To bridge natural language concepts to concrete backend architecture, the packages within `pkg/` map to specific core handlers, managers, and structures:

```mermaid
graph TD
    BackendPkg["pkg/ Modules"] --> ApiPkg["pkg/api/ModelContextProtocolAPI"]
    BackendPkg --> SettingPkg["pkg/settings/ConfigContainer"]
    BackendPkg --> HealthPkg["pkg/api/HealthsApi"]
    BackendPkg --> LocalesPkg["pkg/locales/AllLanguages"]

    ApiPkg --> InitHandler["InitializeHandler()"]
    SettingPkg --> GetCurrentConfig["GetCurrentConfig()"]
    HealthPkg --> HealthStatusHandler["HealthStatusHandler()"]
    LocalesPkg --> DefaultLang["DefaultLanguage"]
```

- **`api/`**: Contains HTTP request handlers built using the Gin web framework for transactions, accounts, categories, users, system settings, and Model Context Protocol endpoints.
- **`services/`**: Implements transactional business logic, validation rules, and inter-service coordination.
- **`models/`**: Defines database ORM mapping structs (via XOrm) and API data transfer objects.
- **`converters/`**: Handles multi-format financial data parsing and formatting for data migration and file imports (CSV, QIF, OFX, Beancount, GnuCash, CAMT, MT940, Alipay, WeChat Pay).
- **`llm/`**: Integrates with external Large Language Model providers for receipt recognition, text parsing, and AI chart generation.
- **`mcp/`**: Implements Model Context Protocol server logic and tool handlers.
- **`exchangerates/`**: Fetches, caches, and synchronizes multi-currency exchange rates from various financial and central bank providers.
- **`locales/`**: Provides backend internationalization support, including language-specific text bundles (`AllLanguages`) and default language mappings [pkg/locales/all_locales.go:1-78]().

Sources:
- [pkg/locales/all_locales.go:1-78]()

---

## `src/` — Frontend Architecture (Vue 3 & TypeScript)

The `src/` directory contains the single-page application codebase built with Vue 3, Pinia for state management, Vuetify for desktop views, and Framework7 for mobile views [vite.config.ts:109-179](). Build parameters, plugins, and PWA configurations are defined in `vite.config.ts` [vite.config.ts:109-179]().

```mermaid
graph TD
    SrcDir["src/"] --> Views["views/ - Page Components"]
    SrcDir --> Components["components/ - Reusable UI"]
    SrcDir --> Stores["stores/ - Pinia State"]
    SrcDir --> Locales["locales/ - i18n Dictionaries"]
    SrcDir --> DesktopHtml["desktop.html - Desktop Entry"]
    SrcDir --> MobileHtml["mobile.html - Mobile Entry"]

    DesktopHtml --> VuetifyInit["desktop.html (Vuetify)"]
    MobileHtml --> Framework7Init["mobile.html (Framework7)"]
```

Sources:
- [vite.config.ts:109-179]()
- [src/desktop.html:1-43]()
- [src/mobile.html:1-42]()

### Frontend Core Modules and Localization Mapping

```mermaid
graph TD
    FrontendModule["src/ Modules"] --> LocalesIndex["src/locales/index.ts"]
    FrontendModule --> ViteConfig["vite.config.ts"]
    FrontendModule --> DesktopEntry["src/desktop.html"]
    FrontendModule --> MobileEntry["src/mobile.html"]

    LocalesIndex --> AllLanguagesFrontend["ALL_LANGUAGES"]
    ViteConfig --> DefineConstants["define: plugins & build options"]
    DesktopEntry --> DesktopHtmlRoot["Vuetify SPA Root"]
    MobileEntry --> MobileHtmlRoot["Framework7 PWA Root"]
```

- **`views/`**: Houses full-page view components corresponding to distinct routing targets (dashboard, transactions, reports, settings).
- **`components/`**: Contains reusable UI elements, split into common components, desktop-specific components, and mobile-specific sheets and inputs.
- **`stores/`**: Pinia state stores managing application state, user session, account balances, and UI preferences.
- **`locales/`**: Internationalization text bundles and helper functions including `ALL_LANGUAGES` and `DEFAULT_LANGUAGE` [src/locales/index.ts:40-207]().
- **`desktop.html`**: The main HTML entry point for the desktop web interface [src/desktop.html:1-43]().
- **`mobile.html`**: The main HTML entry point for the mobile web interface and PWA application [src/mobile.html:1-42]().

Sources:
- [vite.config.ts:109-179]()
- [src/locales/index.ts:40-207]()
- [src/desktop.html:1-43]()
- [src/mobile.html:1-42]()

---

## Non-Code Asset and Supporting Directories

- **`public/`**: Contains static assets, favicons, PWA manifests, and service worker scripts copied directly during the Vite build pipeline [vite.config.ts:110-111]().
- **`templates/`**: Stores backend Go HTML templates used for server-side rendering (e.g., email verification pages, password reset pages, and error handling responses).
- **`testdata/`**: Houses test fixtures, sample CSV/OFX import files, and JSON payloads used by backend unit tests and frontend test suites.
- **`docker/`**: Contains containerization files, Dockerfiles, and container entrypoint scripts (`docker-entrypoint.sh`).
- **`skills/`**: Contains shell scripts and AI agent tool definitions supporting MCP workflows and AI command-line automation.
- **`etc/`**: Contains deployment configurations, including systemd service unit files (`etc/systemd/ezbookkeeping.service`) [etc/systemd/ezbookkeeping.service:1-16]().

Sources:
- [vite.config.ts:110-111]()
- [etc/systemd/ezbookkeeping.service:1-16]()

---

# Page: System Architecture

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

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/amap_api_proxies.go](pkg/api/amap_api_proxies.go)
- [pkg/core/context.go](pkg/core/context.go)
- [pkg/core/context_cli.go](pkg/core/context_cli.go)
- [pkg/core/context_cron.go](pkg/core/context_cron.go)
- [pkg/core/context_null.go](pkg/core/context_null.go)
- [pkg/core/handler.go](pkg/core/handler.go)
- [pkg/datastore/database.go](pkg/datastore/database.go)
- [pkg/datastore/datastore.go](pkg/datastore/datastore.go)
- [pkg/datastore/datastore_container.go](pkg/datastore/datastore_container.go)
- [pkg/datastore/datastore_container_test.go](pkg/datastore/datastore_container_test.go)
- [pkg/datastore/query_log.go](pkg/datastore/query_log.go)
- [pkg/errs/global.go](pkg/errs/global.go)
- [pkg/errs/system.go](pkg/errs/system.go)
- [pkg/errs/transaction_category.go](pkg/errs/transaction_category.go)
- [pkg/services/base.go](pkg/services/base.go)
- [pkg/services/transaction_pictures.go](pkg/services/transaction_pictures.go)
- [pkg/storage/local_filesystem_storage.go](pkg/storage/local_filesystem_storage.go)
- [pkg/storage/minio_storage.go](pkg/storage/minio_storage.go)
- [pkg/storage/storage.go](pkg/storage/storage.go)
- [pkg/storage/storage_container.go](pkg/storage/storage_container.go)
- [pkg/utils/api.go](pkg/utils/api.go)

</details>



## Purpose and Scope

This document provides a detailed technical overview of the ezBookkeeping backend architecture. It covers the Go backend implementation structured around the Gin web framework, the service layer pattern for business logic encapsulation, and the data access layer powered by Xorm ORM (`xorm.io/xorm`). The goal is to explain key implementation details, request flows, core components, and their code-level interactions for backend engineers `[ezbookkeeping.go:28-62]()`, `[cmd/initializer.go:21-155]()`.

Sources: `[ezbookkeeping.go:28-62]`, `[cmd/initializer.go:21-155]()`

---

## Architectural Layers

The backend adopts a clean layered architecture to separate concerns clearly across the codebase:

- **HTTP Layer:** Manages application startup, server routing, and middleware stacks via `core.MiddlewareHandlerFunc` `[pkg/core/handler.go:13-13]()`.
- **API Handler Layer:** Responsible for parsing requests, payload validation using `github.com/go-playground/validator/v10` `[pkg/utils/api.go:9-25]()`, and returning structured responses via `core.ApiHandlerFunc` `[pkg/core/handler.go:19-19]()`.
- **Service Layer:** Houses core domain business logic and orchestrates entity operations through composable structs like `ServiceUsingDB` `[pkg/services/base.go:18-20]()`.
- **Data Access Layer:** Abstracts underlying SQL databases via Xorm engines and sharded datastores managed by `datastore.DataStoreContainer` `[pkg/datastore/datastore_container.go:21-30]()`.
- **Models:** Defines domain entities and database schema mappings.

### Layer-to-Code Mapping Diagram

```mermaid
graph TB
    subgraph "HTTP_Layer"
        cmd_initializer["cmd/initializer.go"] --> GinRouter["gin.Engine router"]
        Middleware["core.MiddlewareHandlerFunc"] -->|Used by| GinRouter
    end

    subgraph "API_Handler_Layer"
        api_transactions["pkg/api/transactions.go"]
        api_accounts["pkg/api/accounts.go"]
        api_categories["pkg/api/transaction_categories.go"]
        api_tags["pkg/api/transaction_tags.go"]
        api_transaction_pictures["pkg/api/transaction_pictures.go"]
    end

    subgraph "Service_Layer"
        svc_transaction["pkg/services/transactions.go"]
        svc_account["pkg/services/accounts.go"]
        svc_category["pkg/services/transaction_categories.go"]
        svc_tag["pkg/services/transaction_tags.go"]
        svc_picture["TransactionPictureService"]
    end

    subgraph "Data_Access_Layer"
        datastore_container["datastore.DataStoreContainer"]
        xorm_engine["xorm.EngineGroup"]
    end

    subgraph "Models"
        db_models["pkg/models/"]
    end

    GinRouter --> Middleware
    Middleware --> api_transactions
    Middleware --> api_accounts
    Middleware --> api_categories
    Middleware --> api_tags
    Middleware --> api_transaction_pictures

    api_transactions --> svc_transaction
    api_accounts --> svc_account
    api_categories --> svc_category
    api_tags --> svc_tag
    api_transaction_pictures --> svc_picture

    svc_transaction --> datastore_container
    svc_account --> datastore_container
    svc_category --> datastore_container
    svc_tag --> datastore_container
    svc_picture --> datastore_container

    svc_transaction -.-> db_models
    svc_account -.-> db_models
    svc_category -.-> db_models
    svc_tag -.-> db_models
    svc_picture -.-> db_models

    datastore_container --> xorm_engine
```

Sources: `[cmd/initializer.go:21-155]()`, `[pkg/core/handler.go:13-19]()`, `[pkg/services/base.go:18-55]()`, `[pkg/services/transaction_pictures.go:20-38]()`, `[pkg/datastore/datastore_container.go:21-30]()`, `[pkg/datastore/database.go:10-14]()`

---

## Service Layer Pattern

The backend applies a service layer pattern to encapsulate business rules independently of HTTP transport mechanisms or specific database drivers.

### Core Service Composition

All services embed base infrastructure structs that provide standardized access to datastores, configuration, uuid generators, and external providers `[pkg/services/base.go:18-152]()`.

| Base Struct | Purpose | Location |
| :---------- | :----------------------------------------------------------- | :--------------------------- |
| `ServiceUsingDB` | Provides access methods to database stores and shards | `[pkg/services/base.go:18-55]()` |
| `ServiceUsingConfig` | Exposes system configuration container | `[pkg/services/base.go:57-65]()` |
| `ServiceUsingUuid` | Provides unique ID generation functionality (`GenerateUuid`) | `[pkg/services/base.go:78-90]()` |
| `ServiceUsingStorage` | Handles object storage operations (avatars, attachments) | `[pkg/services/base.go:92-152]()` |
| `ServiceUsingMailer` | Provides mail sending capabilities (`SendMail`) | `[pkg/services/base.go:67-75]()` |

### Key Services Overview

- `TransactionService` (`pkg/services/transactions.go`): Manages financial record creation, validation, filtering, and balance calculations.
- `AccountService` (`pkg/services/accounts.go`): Manages user account hierarchies, updates, and balances.
- `TransactionPictureService` (`pkg/services/transaction_pictures.go`): Manages transaction attachment metadata and object storage integration `[pkg/services/transaction_pictures.go:20-38]()`.

Sources: `[pkg/services/base.go:18-152]()`, `[pkg/services/transaction_pictures.go:20-38]()`

---

## API Handler Layer

API handlers map HTTP requests into service execution paths and serialize results back to clients. Handlers utilize functional definitions such as `core.ApiHandlerFunc` and `core.DataHandlerFunc` `[pkg/core/handler.go:19-28]()`.

### Common Utilities for API Responses

Response formatting and handler error utilities are centralized in `pkg/utils/api.go` to maintain consistent JSON and data responses `[pkg/utils/api.go:31-104]()`:

| Function | Purpose | Location |
| :------------------------ | :-------------------------------------------------------- | :--------------------------- |
| `PrintJsonSuccessResult` | Writes success JSON response with result payload | `[pkg/utils/api.go:41-47]()` |
| `PrintJsonErrorResult` | Writes structured error JSON with error code and message | `[pkg/utils/api.go:58-69]()` |
| `GetDisplayErrorMessage` | Extracts user-friendly validation messages | `[pkg/utils/api.go:15-29]()` |

### Validation and Error Handling

Input validation leverages `github.com/go-playground/validator/v10` alongside custom rule registrations in `getValidationErrorText` `[pkg/utils/api.go:157-196]()`. Errors propagate through the application as `*errs.Error` objects which map to specific HTTP status codes and internal error subcategories defined in `pkg/errs/global.go` `[pkg/errs/global.go:10-33]()` and `pkg/errs/system.go` `[pkg/errs/system.go:7-14]()`.

Sources: `[pkg/core/handler.go:19-28]()`, `[pkg/utils/api.go:1-209]()`, `[pkg/errs/global.go:10-33]()`, `[pkg/errs/system.go:7-14]()`

---

## Database Abstraction Layer

The data access layer uses Xorm ORM (`xorm.io/xorm`) to interact with MySQL, PostgreSQL, and SQLite databases `[pkg/datastore/datastore_container.go:11-14]()`.

### DataStoreContainer and Sharding

The `datastore.DataStoreContainer` struct manages three distinct logical stores supporting multi-database isolation and horizontal scaling per user/token shard `[pkg/datastore/datastore_container.go:21-25]()`:

- **User Store (`UserDB()`):** Global user identity records `[pkg/services/base.go:22-25]()`.
- **Token Store (`TokenDB(uid)`):** Sharded session and authentication tokens `[pkg/services/base.go:27-40]()`.
- **UserDataStore (`UserDataDB(uid)`):** Sharded user financial data (transactions, accounts, categories) `[pkg/services/base.go:42-55]()`.

The `InitializeDataStore` function `[pkg/datastore/datastore_container.go:33-61]()` sets up the database connection based on the configuration, supporting different database types like MySQL, PostgreSQL, and SQLite3 `[pkg/datastore/datastore_container.go:79-87]()`. It uses `xorm.NewEngineGroup` `[pkg/datastore/datastore_container.go:96-97]()` to manage database connections, allowing for connection pooling and load balancing.

The `datastore.Database` struct wraps the `xorm.EngineGroup` and provides methods like `NewSession` to create new Xorm sessions and `DoTransaction` to execute operations within a database transaction `[pkg/datastore/database.go:10-45]()`.

### Data Access Layer Diagram

```mermaid
graph TD
    A["APIHandler"] --> B["ServiceLayer"]
    B --> C["datastore.DataStoreContainer"]
    C --> D1["UserStore"]
    C --> D2["TokenStore"]
    C --> D3["UserDataStore"]

    D1 --> E1["DatabaseUser"]
    D2 --> E2["DatabaseToken"]
    D3 --> E3["DatabaseUserData"]

    E1 --> F1["xorm.EngineGroup"]
    E2 --> F2["xorm.EngineGroup"]
    E3 --> F3["xorm.EngineGroup"]

    F1 --> G1["MySQL_PostgreSQL_SQLite3"]
    F2 --> G2["MySQL_PostgreSQL_SQLite3"]
    F3 --> G3["MySQL_PostgreSQL_SQLite3"]

    subgraph "DataStoreContainerMethods"
        D1 -- "UserDB()" --> E1
        D2 -- "TokenDB(uid)" --> E2
        D3 -- "UserDataDB(uid)" --> E3
    end

    subgraph "DatabaseMethods"
        E1 -- "NewSession(c)" --> F1
        E2 -- "DoTransaction(c, fn)" --> F2
        E3 -- "SyncStructs(beans...)" --> F3
    end
```

Sources: `[pkg/datastore/datastore_container.go:21-97]()`, `[pkg/services/base.go:18-55]()`, `[pkg/datastore/database.go:10-45]()`

---

## System Initialization Flow

### Startup and Initialization Pipeline

The application execution begins in `ezbookkeeping.go` `[ezbookkeeping.go:28-62]()`, dispatching commands via `github.com/urfave/cli/v3`. The server command executes `initializeSystem` in `cmd/initializer.go` `[cmd/initializer.go:21-155]()`, performing the following steps:

1. Loading configuration files via `settings.LoadConfiguration` `[cmd/initializer.go:52-59]()`.
2. Initializing data stores via `datastore.InitializeDataStore` `[pkg/datastore/datastore_container.go:33-61]()`.
3. Configuring log outputs and rotation via `log.SetLoggerConfiguration` `[pkg/log/logger.go:47-142]()`.
4. Initializing object storage containers via `storage.InitializeStorageContainer` `[pkg/storage/storage_container.go:25-58]()`. This includes setting up storage for avatars, user custom icons, and transaction pictures, supporting object storage backends such as local file system, S3, MinIO (`storage.NewMinIOObjectStorage`), and WebDAV `[pkg/storage/storage_container.go:168-180]()`, `[pkg/storage/minio_storage.go:24-65]()`.
5. Initializing LLM providers, UUID generators, and email services `[cmd/initializer.go:94-137]()`.

```mermaid
graph TD
    main_entry["main"] --> cli_runner["cli.Command"]
    cli_runner --> init_sys["initializeSystem"]
    init_sys --> load_cfg["settings.LoadConfiguration"]
    init_sys --> init_db["datastore.InitializeDataStore"]
    init_sys --> init_log["log.SetLoggerConfiguration"]
    init_sys --> init_storage["storage.InitializeStorageContainer"]
    init_sys --> init_other["InitializeLLM_UUID_Mailer"]
```

Sources: `[ezbookkeeping.go:28-62]()`, `[cmd/initializer.go:21-155]()`, `[pkg/datastore/datastore_container.go:33-61]()`, `[pkg/log/logger.go:47-142]()`, `[pkg/storage/storage_container.go:25-180]()`, `[pkg/storage/minio_storage.go:24-65]()`

---

# Summary

The ezBookkeeping backend architecture uses a modular, layered design pattern. By combining the Gin web framework, composable service structs (`ServiceUsingDB`, `ServiceUsingStorage`), and Xorm-backed sharded datastores, the backend achieves clear separation of concerns, high maintainability, and robust multi-database support.

Sources: `[cmd/initializer.go:21-155]()`, `[pkg/services/base.go:18-152]()`, `[pkg/utils/api.go:1-209]()`, `[pkg/datastore/datastore_container.go:21-61]()`

---

# Page: Web Server and Routing

# Web Server and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [pkg/api/base.go](pkg/api/base.go)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/transaction_pictures.go](pkg/api/transaction_pictures.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/datastore/query_context.go](pkg/datastore/query_context.go)
- [pkg/duplicatechecker/duplicate_checker.go](pkg/duplicatechecker/duplicate_checker.go)
- [pkg/duplicatechecker/duplicate_checker_container.go](pkg/duplicatechecker/duplicate_checker_container.go)
- [pkg/duplicatechecker/in_memory_duplicate_checker.go](pkg/duplicatechecker/in_memory_duplicate_checker.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/log/formatter.go](pkg/log/formatter.go)
- [pkg/log/logger.go](pkg/log/logger.go)
- [pkg/models/transaction_picture_info.go](pkg/models/transaction_picture_info.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)

</details>



## Purpose and Scope

This page documents the web server configuration and HTTP routing layer of ezBookkeeping. It covers the Gin web framework setup, middleware stack, route definitions, and request handling flow from HTTP request to API handler invocation.

**Related pages:**
- For backend service layer implementation details, see [Backend Architecture](2.1)
- For API handler implementations, see [API Reference](10)
- For authentication and authorization logic, see [Authentication and Authorization](4.1)
- For configuration settings, see [Core Application Settings](7.1)

Sources: [cmd/webserver.go:44-104]()

---

## Server Overview

ezBookkeeping uses the [Gin web framework](https://github.com/gin-gonic/gin) to handle HTTP requests. The server is initialized in the `startWebServer` function, which is the entry point located in `cmd/webserver.go` for setting up the web server and routing stack [cmd/webserver.go:44-104](). It supports multiple protocol modes including HTTP, HTTPS, and Unix socket.

The server architecture follows a layered approach where middleware processes requests before they reach the API handlers, which invoke the service layer methods.

### Server Initialization Flow

The following diagram bridges natural language descriptions to the actual code entities involved during server startup:

Title: "ServerInitializationFlowWithCodeEntities"
```mermaid
graph TB
    Start["startWebServer"] --> InitSystem["initializeSystem"]
    InitSystem --> UpdateDB["updateAllDatabaseTablesStructure"]
    UpdateDB --> InitRequestId["requestid.InitializeRequestIdGenerator"]
    InitRequestId --> InitMCP["mcp.InitializeMCPHandlers"]
    InitMCP --> InitOAuth["oauth2.InitializeOAuth2Provider"]
    InitOAuth --> InitCron["cron.InitializeCronJobSchedulerContainer"]
    InitCron --> SetGinMode["gin.SetMode"]
    SetGinMode --> CreateRouter["gin.New"]
    CreateRouter --> AddMiddleware["router.Use"]
    AddMiddleware --> RegisterValidators["binding.Validator.Engine"]
    RegisterValidators --> DefineRoutes["router.Static"]
```

Sources: [cmd/webserver.go:44-104](), [cmd/webserver.go:62-88](), [cmd/initializer.go:22-163]()

---

## Middleware Stack

Middleware functions execute sequentially on every HTTP request to implement cross-cutting concerns like panic recovery, compression, request ID, logging, and authentication.

### Middleware Execution Order

Title: "MiddlewareExecutionPipeline"
```mermaid
graph LR
    Request["HTTPRequest"] --> Recovery["middlewares.Recovery"]
    Recovery --> GZip["gzip.Gzip"]
    GZip --> RequestId["middlewares.RequestId"]
    RequestId --> RequestLog["middlewares.RequestLog"]
    RequestLog --> Auth["JWTAuthorization"]
    Auth --> Handler["APIHandler"]
    Handler --> Response["HTTPResponse"]
```

Sources: [cmd/webserver.go:105-116](), [pkg/middlewares/authorization.go:25-38]()

### Core Middleware

| Middleware                 | Applied To         | Purpose                                      | Configuration/Notes                                 |
|----------------------------|--------------------|----------------------------------------------|----------------------------------------------------|
| `middlewares.Recovery`      | All routes         | Recovers from panics, returns HTTP 500 error | Always enabled [cmd/webserver.go:105]()            |
| `gzip.Gzip`                | All routes         | Compresses HTTP responses                      | Enabled if `EnableGZip` is true in config [cmd/webserver.go:114-116]() |
| `middlewares.RequestId`    | API route groups   | Generates unique Request ID                    | Set on `/api`, `/mcp`, and `/api/2fa` groups [cmd/webserver.go:267]() |
| `middlewares.RequestLog`   | API & special routes | Logs request execution details                | Enabled on API and MCP route groups [cmd/webserver.go:268]() |

Sources: [cmd/webserver.go:105-116](), [cmd/webserver.go:267-268](), [pkg/middlewares/recovery.go:23-34](), [pkg/middlewares/request_log.go:12-46]()

### Authentication Middleware Variants

Multiple JWT authentication middleware cover different authentication and token modes, supporting header, query string, or cookie token sources:

| Middleware                         | Usage                             | Token Location           | Applied To                            |
|----------------------------------|---------------------------------|--------------------------|-------------------------------------|
| `JWTAuthorizationByHeader`       | Standard API authentication      | `Authorization` header   | `/api/v1/*` routes [pkg/middlewares/authorization.go:25-27]() |
| `JWTAuthorizationByQueryString` | JWT token in URL query           | Query parameter           | Avatar, Pictures routes [pkg/middlewares/authorization.go:29-31]() |
| `JWTAuthorizationByCookie`      | JWT token in cookie              | Cookie                   | Amap proxy routes [pkg/middlewares/authorization.go:33-35]() |
| `JWTTwoFactorAuthorization`     | Two-factor authorization         | `Authorization` header   | `/api/2fa/*` routes [pkg/middlewares/authorization.go:39-59]() |
| `JWTMCPAuthorization`           | MCP server authentication        | `Authorization` header   | `/mcp` endpoint [pkg/middlewares/authorization.go:106-125]() |
| `JWTEmailVerifyAuthorization`   | Email verification               | Query parameter          | `/api/email/verify.json` [pkg/middlewares/authorization.go:61-81]() |
| `JWTResetPasswordAuthorization` | Password reset                   | Query parameter          | `/api/password/reset.json` [pkg/middlewares/authorization.go:83-103]() |
| `JWTOAuth2CallbackAuthorization`| OAuth2 callback                  | `Authorization` header   | `/api/oauth2/callback.json` [pkg/middlewares/authorization.go:127-147]() |

Each middleware wraps the Gin handler type `core.MiddlewareHandlerFunc` providing token parsing, validation, error handling, and user claims extraction [pkg/middlewares/authorization.go:25-186](), [cmd/webserver.go:180-320]().

Sources: [cmd/webserver.go:180-320](), [pkg/middlewares/authorization.go:25-186]()

---

## Route Structure

Routes are organized into logical groups for static files, avatars, pictures, API endpoints (with versions and 2FA subgroups), MCP endpoints, and health/status probes.

### Route Hierarchy Overview

Title: "RouteHierarchyStructure"
```mermaid
graph TB
    Router["gin.Engine"] --> StaticRoot["StaticRoot"]
    Router --> StaticMobile["MobileStatic"]
    Router --> Avatar["AvatarRoute"]
    Router --> Pictures["PicturesRoute"]
    Router --> Health["HealthRoute"]
    Router --> MCP["MCPRoute"]
    Router --> API["APIGroup"]
    
    API --> API2FA["API2FAGroup"]
    API --> APIVV1["APIV1Group"]
    
    APIVV1 --> V1Tokens["TokensRoute"]
    APIVV1 --> V1Accounts["AccountsRoute"]
    APIVV1 --> V1Transactions["TransactionsRoute"]
    APIVV1 --> V1Systems["SystemsRoute"]
```

Sources: [cmd/webserver.go:104-473]()

### Static File Routes

ezBookkeeping serves the frontend built assets for mobile and desktop platforms separately, as well as common static resources such as JavaScript, CSS, images, and fonts. The root static path is configurable via `static_root_path` in `conf/ezbookkeeping.ini` [conf/ezbookkeeping.ini:29]().

| Route Pattern           | Serves                    | Source Folder / File                         |
|------------------------|---------------------------|--------------------------------------------|
| `/`                    | Desktop `index.html`       | `{StaticRootPath}/index.html`               |
| `/mobile`              | Mobile `mobile.html`       | `{StaticRootPath}/mobile.html`              |
| `/js`, `/css`, `/img`, `/fonts` | Static resources           | `{StaticRootPath}/js`, `{StaticRootPath}/css`, `{StaticRootPath}/img`, `{StaticRootPath}/fonts` |
| `/server_settings.js`  | Server config JS           | Dynamic handler with caching [cmd/webserver.go:148]() |
| `/robots.txt`, `/favicon.ico` | Site support files      | Static files [cmd/webserver.go:142-146]()   |

Mobile routes also offer compatibility for URL fragments commonly used in SPAs by matching `/#/` and `/#!/*` patterns pointed to `mobile.html` [cmd/webserver.go:135-166]().

Sources: [cmd/webserver.go:135-166](), [conf/ezbookkeeping.ini:29]()

---

## API Route Groups

### Authentication and Session Routes

The authentication endpoints allow the user to login, including both normal password-based login and two-factor authentication, and to log out:

| Method | Route                   | Handler                            | Middleware                  | Description                  |
|--------|-------------------------|----------------------------------|-----------------------------|------------------------------|
| POST   | `/api/authorize.json`   | `Authorizations.AuthorizeHandler` | No auth required             | Initial user login            |
| POST   | `/api/2fa/authorize.json` | `Authorizations.TwoFactorAuthorizeHandler` | Requires 2FA token          | Complete 2FA login            |
| GET    | `/api/logout.json`      | `Tokens.TokenRevokeCurrentHandler` | Requires normal JWT auth    | Log out current session       |

Sources: [cmd/webserver.go:270-315](), [pkg/api/tokens.go:181-201]()

### Token Management API

The Tokens API manages creation, listing, and revocation of user tokens, including normal, API, and MCP tokens [pkg/api/tokens.go:32-178]():

| Method | Route                            | Handler                        | Description                |
|--------|---------------------------------|--------------------------------|----------------------------|
| GET    | `/api/v1/tokens/list.json`      | `Tokens.TokenListHandler` [pkg/api/tokens.go:47]() | List active tokens         |
| POST   | `/api/v1/tokens/api/generate.json` | `Tokens.TokenGenerateAPIHandler` [pkg/api/tokens.go:87]() | Generate new API token     |
| POST   | `/api/v1/tokens/mcp/generate.json` | `Tokens.TokenGenerateMCPHandler` [pkg/api/tokens.go:134]() | Generate new MCP token     |

Sources: [pkg/api/tokens.go:32-178]()

### Exchange Rates API

The Exchange Rates API allows querying latest currency rates and managing user custom rates [pkg/api/exchange_rates.go:32-106]():

| Method | Route                                    | Handler                               | Description                  |
|--------|------------------------------------------|-------------------------------------|------------------------------|
| GET    | `/api/v1/exchange_rates/latest.json`    | `ExchangeRates.LatestExchangeRateHandler` [pkg/api/exchange_rates.go:32]() | Get latest exchange rates   |
| POST   | `/api/v1/exchange_rates/custom/update.json` | `ExchangeRates.UserCustomExchangeRateUpdateHandler` [pkg/api/exchange_rates.go:43]() | Create or update custom rate |
| POST   | `/api/v1/exchange_rates/custom/delete.json` | `ExchangeRates.UserCustomExchangeRateDeleteHandler` [pkg/api/exchange_rates.go:75]() | Delete custom rate          |

Sources: [pkg/api/exchange_rates.go:32-106](), [cmd/webserver.go:368-373]()

---

## Model Context Protocol (MCP) Integration

ezBookkeeping supports a dedicated MCP server endpoint allowing AI assistants to interact via a standard protocol. MCP authentication is token-based and separated from standard API authentication.

| Endpoint | Method | Middleware       | Description                             |
|----------|--------|------------------|---------------------------------------|
| `/mcp`   | POST   | `JWTMCPAuthorization` [pkg/middlewares/authorization.go:106]() | Main entry for MCP AI client requests |

This endpoint is enabled/configured by MCP settings in the configuration file [cmd/webserver.go:238-240](), [conf/ezbookkeeping.ini:40-45]().

Sources: [cmd/webserver.go:238-240](), [conf/ezbookkeeping.ini:40-45](), [pkg/middlewares/authorization.go:106-125]()

---

## Proxy and Image Handling

### Map Image Proxy

The Map Image Proxy API supports tile and annotation image proxying for various map providers [pkg/api/map_image_proxies.go:55-148](). It builds a reverse proxy that rewrites incoming image requests to the proper map provider URLs.

| Route Pattern                                             | Handler                                | Description                |
|-----------------------------------------------------------|--------------------------------------|----------------------------|
| `/api/v1/map/tile/:zoomLevel/:coordinateX/:fileName`      | `MapImages.MapTileImageProxyHandler` [pkg/api/map_image_proxies.go:55]() | Proxy for map tile images  |
| `/api/v1/map/annotation/:zoomLevel/:coordinateX/:fileName`| `MapImages.MapAnnotationImageProxyHandler` [pkg/api/map_image_proxies.go:88]() | Proxy for map annotation images |

Sources: [pkg/api/map_image_proxies.go:55-148](), [cmd/webserver.go:391-392]()

---

## Request Handling Flow

### Request Context Wrapping

The Gin `*gin.Context` is wrapped into application-specific `*core.WebContext` for enriched functionality such as locale, request ID, logging, and user claims.

Title: "RequestContextFlow"
```mermaid
graph LR
    GinContext["ginContext"] --> WrapFunc["core.WrapWebContext"]
    WrapFunc --> WebContext["webContext"]
    WebContext --> Handler["apiHandlerFunction"]
```

Sources: [cmd/webserver.go:517-528]()

### Handler Binding Functions and Request Execution Space

The following diagram bridges natural language execution concepts to code entity functions:

Title: "RequestExecutionAndHandlerBinding"
```mermaid
graph TB
    GinHandler["ginHandlerFunc"] --> BindFunc["bindApi"]
    BindFunc --> WrapContext["core.WrapWebContext"]
    WrapContext --> AppHandler["core.ApiHandlerFunc"]
    AppHandler --> CheckError["isErrorNil"]
    CheckError -->|Yes| ErrorResponse["utils.PrintJsonErrorResult"]
    CheckError -->|No| SuccessResponse["utils.PrintJsonSuccessResult"]
```

By centralizing error and success response printing, the framework standardizes API output and error codes. Helpers like `utils.PrintJsonErrorResult` handle HTTP status codes and error formatting [cmd/webserver.go:517-528]().

Sources: [cmd/webserver.go:517-528]()

---

## Custom Validators

The web server registers custom validators with Gin’s validator engine to ensure strict parameter rules for request inputs [cmd/webserver.go:118-129]():

| Validator Tag          | Description                            | Example Usage             |
|-----------------------|--------------------------------------|--------------------------|
| `notBlank`            | Ensures string is not empty or whitespace [cmd/webserver.go:119]() | `binding:"notBlank"`      |
| `validUsername`       | Valid username format validation [cmd/webserver.go:120]() | User registration input  |
| `validEmail`          | Valid email format validation [cmd/webserver.go:121]() | Email input              |
| `validNickname`       | Valid nickname format validation [cmd/webserver.go:122]() | Nickname input           |
| `validCurrency`       | Checks for valid ISO 4217 currency code [cmd/webserver.go:123]() | Currency filter input     |
| `validHexRGBColor`    | Validates hexadecimal RGB color format [cmd/webserver.go:124]() | Color picker input       |
| `validAmountFilter`   | Validates amount filter expressions [cmd/webserver.go:125]() | Amount filter in transactions |
| `validTransactionAmount` | Validates transaction amount format [cmd/webserver.go:126]() | Transaction amount input |
| `validTagFilter`      | Validates tag filter expressions [cmd/webserver.go:127]() | Transaction tag filters  |
| `validFiscalYearStart`| Validates fiscal year start month/day [cmd/webserver.go:128]() | Fiscal year settings     |

Sources: [cmd/webserver.go:118-129]()

---

## Database Schema Management

When `auto_update_database` is enabled in configuration [conf/ezbookkeeping.ini:76](), the server automatically synchronizes database schemas on startup. This is done by calling `updateAllDatabaseTablesStructure` which uses Xorm’s `SyncStructs` to update tables according to Go model structures [cmd/database.go:45-185](), [cmd/initializer.go:68-75]().

Sources: [cmd/database.go:45-185](), [cmd/initializer.go:68-75](), [cmd/webserver.go:53-60](), [conf/ezbookkeeping.ini:76]()

---

# Summary Diagram: Web Server Components and Flow

Title: "CompleteWebServerComponentsAndFlow"
```mermaid
graph LR
    subgraph ServerInitialization
        A["startWebServer"] --> B["LoadConfigAndInitComponents"]
        B --> C["SetGinReleaseMode"]
        C --> D["gin.New"]
        D --> E["RegisterMiddlewareAndValidators"]
        E --> F["CreateRouteGroups"]
        F --> G["server.Run"]
    end
    
    subgraph MiddlewareStack
        R["middlewares.Recovery"] --> GZ["gzip.Gzip"]
        GZ --> RID["middlewares.RequestId"]
        RID --> LOG["middlewares.RequestLog"]
        LOG --> AUTH["JWTAuthorization"]
        AUTH --> HANDLER["APIHandler"]
    end
    
    subgraph Routes
        STATIC["StaticRoutes"]
        AVATAR["AvatarRoute"]
        PICTURES["PicturesRoute"]
        MCP["MCPRoute"]
        API["APIRoutes"]
        API2FA["API2FARoutes"]
        APIV1["APIV1Routes"]
    end
    
    subgraph RequestHandlingFlow
        REQUEST["HTTPRequest"] --> GINCTX["ginContext"]
        GINCTX --> WRAP["core.WrapWebContext"]
        WRAP --> CTX["webContext"]
        CTX --> BIND["bindApi"]
        BIND --> HANDLERFUNC["ApiHandlerFunc"]
        HANDLERFUNC --> RESPONSE["JSONResponse"]
    end
    
    G --> R
    HANDLER --> RESPONSE
    F --> STATIC
    F --> AVATAR
    F --> PICTURES
    F --> MCP
    F --> API
    API --> API2FA --> HANDLER
    API --> APIV1 --> HANDLER
```

Sources: [cmd/webserver.go:44-475](), [cmd/initializer.go:22-163]()

---

# References

- `startWebServer` and main server setup in `[cmd/webserver.go:44-104]()`
- Middleware definitions and usage in `[cmd/webserver.go:105-117]()`, `[pkg/middlewares/authorization.go:25-186]()`
- Route grouping and static file serving in `[cmd/webserver.go:135-473]()`
- API handler binding in `[cmd/webserver.go:517-528]()`
- Custom validation rules registration in `[cmd/webserver.go:118-129]()`
- Token management API implementation in `[pkg/api/tokens.go]()`
- Map image proxy handler in `[pkg/api/map_image_proxies.go]()`
- Configuration key for static root path in `[conf/ezbookkeeping.ini:29]()`
- Database schema update logic in `[cmd/database.go:45-185]()`, `[cmd/initializer.go:68-75]()`

Sources:  
[cmd/webserver.go:44-104](), [cmd/webserver.go:105-117](), [cmd/webserver.go:118-129](), [cmd/webserver.go:135-473](), [cmd/webserver.go:517-528](),  
[pkg/middlewares/authorization.go:25-186](), [pkg/api/tokens.go:32-178](), [pkg/api/map_image_proxies.go:55-148](),  
[conf/ezbookkeeping.ini:29](), [cmd/database.go:45-185](), [cmd/initializer.go:68-75]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/systemd/ezbookkeeping.service](etc/systemd/ezbookkeeping.service)
- [ezbookkeeping.go](ezbookkeeping.go)
- [src/components/desktop/MainPageLayout.vue](src/components/desktop/MainPageLayout.vue)
- [src/desktop-main.ts](src/desktop-main.ts)
- [src/desktop.html](src/desktop.html)
- [src/index.html](src/index.html)
- [src/lib/chardet/index.ts](src/lib/chardet/index.ts)
- [src/lib/file.ts](src/lib/file.ts)
- [src/mobile-main.ts](src/mobile-main.ts)
- [src/mobile.html](src/mobile.html)
- [src/styles/desktop/base/_global.scss](src/styles/desktop/base/_global.scss)
- [src/styles/desktop/components/_auth.scss](src/styles/desktop/components/_auth.scss)
- [src/styles/desktop/layout/_layout.scss](src/styles/desktop/layout/_layout.scss)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope

This page describes the architecture of the Vue 3 frontend for ezBookkeeping. It covers the dual UI strategy supporting both desktop and mobile platforms, application entry points and initializations, the Vite-based build system, and PWA integration with service worker caching.

Sources: `[src/desktop-main.ts:1-133]()`, `[src/mobile-main.ts:1-142]()`, `[vite.config.ts:1-179]()`

---

## Dual UI Architecture

The frontend implements a **Dual UI Strategy**, shipping two independent interfaces that share the same underlying business logic, API services, and state management layers.

- **Desktop Interface**: Built using `vuetify` components for a Material Design experience, loaded via `src/desktop.html` and initialized in `src/desktop-main.ts`. `[src/desktop.html:1-43]()`, `[src/desktop-main.ts:1-133]()`
- **Mobile Interface**: Built using `framework7` components to deliver native-like iOS and Android interactions, loaded via `src/mobile.html` and initialized in `src/mobile-main.ts`. `[src/mobile.html:1-42]()`, `[src/mobile-main.ts:1-142]()`

### Dual UI Stack and Code Entity Mapping

```mermaid
graph TD
    DesktopHtml["src/desktop.html"] --> DesktopMain["src/desktop-main.ts"]
    MobileHtml["src/mobile.html"] --> MobileMain["src/mobile-main.ts"]
    DesktopMain --> VuetifyComponents["Vuetify UI Components"]
    MobileMain --> Framework7VueBundle["framework7-vue/bundle"]
    VuetifyComponents --> SharedLogic["Shared Services src/lib/"]
    Framework7VueBundle --> SharedLogic
```

Sources: `[src/desktop.html:1-43]()`, `[src/mobile.html:1-42]()`, `[src/desktop-main.ts:1-133]()`, `[src/mobile-main.ts:1-142]()`

---

## Application Entry and Initialization

The application uses Vite for bundling, maintaining platform-specific entry points and configurations.

### Desktop Initialization

The desktop interface utilizes Vuetify components and `vue-router`:
1. **Component Registration**: Registers Vuetify UI components such as `VApp`, `VBtn`, `VDataTable`, and layout elements `[src/desktop-main.ts:5-50]()`.
2. **ECharts Setup**: Configures Apache ECharts core renderers and modules for data visualization (`VChart`) `[src/desktop-main.ts:54-76]()`.
3. **App Bootstrap**: Creates the Vue instance via `createApp`, installs Vuetify, Vue Router (`router/desktop.ts`), and Pinia `[src/desktop-main.ts:1-86]()`.

Sources: `[src/desktop-main.ts:1-133]()`

### Mobile Initialization

The mobile application initializes via Framework7 and Framework7-Vue:
1. **Framework7 Plugins**: Registers core modules and UI components like Dialogs, Sheets, Swipeout, Popups, and Actions `[src/mobile-main.ts:5-42]()`.
2. **Styles Import**: Imports mobile-specific style bundles and font-size themes (`src/styles/mobile/index.scss`, etc.) `[src/mobile-main.ts:90-98]()`.
3. **Root Component**: Loads `MobileApp.vue` to configure touch mechanics, application sheets, and navigation `[src/mobile-main.ts:100-139]()`.

Sources: `[src/mobile-main.ts:1-142]()`

### Initialization & Lifecycle Entity Mapping

```mermaid
graph TD
    DesktopEntry["src/desktop-main.ts"] --> CreateAppDesktop["createApp DesktopApp.vue"]
    CreateAppDesktop --> UseVuetify["createVuetify & Aliases"]
    CreateAppDesktop --> UseRouterDesktop["router/desktop.ts"]
    MobileEntry["src/mobile-main.ts"] --> CreateAppMobile["createApp MobileApp.vue"]
    CreateAppMobile --> UseFramework7["Framework7.use(...)"]
    CreateAppMobile --> RegisterComponents["registerComponents()"]
```

Sources: `[src/desktop-main.ts:1-86]()`, `[src/mobile-main.ts:1-142]()`

---

## Build System and Vite Configuration

The build system is managed via Vite in `vite.config.ts`, handling asset bundling, environment injections, custom plugin transformations, and PWA generation.

### Key Build Features

- **Platform-Specific CSS Injection**: A custom Vite plugin `injectFramework7CssFile` dynamically injects text direction stylesheets (`mobile-ltr.scss` or `mobile-rtl.scss`) into `mobile.html` `[vite.config.ts:58-103]()`.
- **Worker Minification**: Uses `minifyWorkerWithTerser` plugin during build outputs to optimize service workers or worker chunks `[vite.config.ts:20-56]()`.
- **Environment Definitions**: Injects compile-time flags such as `__EZBOOKKEEPING_VERSION__`, `__EZBOOKKEEPING_BUILD_UNIX_TIME__`, `__EZBOOKKEEPING_BUILD_COMMIT_HASH__`, and license content into global constants `[vite.config.ts:105-121]()`.
- **PWA Integration**: Uses `vite-plugin-pwa` with `injectManifest` strategy pointing to `sw.ts` `[vite.config.ts:153-158]()`.

Sources: `[vite.config.ts:1-179]()`

### Build & PWA Pipeline Architecture

```mermaid
graph TD
    ViteConfig["Vite Config vite.config.ts"] --> VuePlugin["Vue Plugin @vitejs/plugin-vue"]
    ViteConfig --> VuetifyPlugin["Vuetify Plugin vite-plugin-vuetify"]
    ViteConfig --> CSSInjectPlugin["CSS Injector Plugin injectFramework7CssFile"]
    ViteConfig --> PWAPlugin["PWA Plugin VitePWA"]
    PWAPlugin --> ServiceWorker["Service Worker Script sw.ts"]
    CSSInjectPlugin --> MobileHtml["Mobile HTML Template src/mobile.html"]
```

Sources: `[vite.config.ts:58-158]()`

---

## Browser Cache and Service Worker

The frontend caching layer ensures offline support and performance optimizations via service worker integration.

- **Manifest & Scope**: Configures PWA options including `manifest.json`, standalone display mode, and shortcut icons `[vite.config.ts:159-179]()`.
- **Cache Strategy**: Caches static chunks and application shell assets to support offline operational modes `[vite.config.ts:153-179]()`.

Sources: `[vite.config.ts:153-179]()`

---

# Page: State Management with Pinia

# State Management with Pinia

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/account.ts](src/lib/account.ts)
- [src/lib/services.ts](src/lib/services.ts)
- [src/models/account.ts](src/models/account.ts)
- [src/models/transaction_tag.ts](src/models/transaction_tag.ts)
- [src/models/user.ts](src/models/user.ts)
- [src/stores/account.ts](src/stores/account.ts)
- [src/stores/exchangeRates.ts](src/stores/exchangeRates.ts)
- [src/stores/transactionCategory.ts](src/stores/transactionCategory.ts)
- [src/stores/transactionTag.ts](src/stores/transactionTag.ts)
- [src/stores/user.ts](src/stores/user.ts)
- [src/views/base/SignupPageBase.ts](src/views/base/SignupPageBase.ts)
- [src/views/base/accounts/AccountListPageBase.ts](src/views/base/accounts/AccountListPageBase.ts)

</details>



This page documents the frontend state management architecture of ezBookkeeping. The application utilizes **Pinia**, the official state management library for Vue 3, to handle global reactive state, data caching, and complex cross-component coordination across both desktop and mobile platforms.

---

## Store Architecture Overview

ezBookkeeping implements a modular Pinia store architecture where each functional domain (Transactions, Accounts, Categories, etc.) has its own dedicated store. Stores communicate through direct imports, creating a dependency graph where high-level feature stores consume data from foundational domain stores.

### Core Store Relationships

The following diagram illustrates the dependency flow between major stores and how they bridge the "Natural Language Space" of features to the "Code Entity Space" of Pinia stores (`useTransactionsStore`, `useAccountsStore`, etc.).

**Store Dependency Graph**
```mermaid
graph TB
    subgraph "Feature_And_Analysis_Stores"
        ExplorersStore["useExplorersStore<br/>(src/stores/explorer.ts)"]
        OverviewStore["useOverviewStore<br/>(src/stores/overview.ts)"]
        TransactionStore["useTransactionsStore<br/>(src/stores/transaction.ts)"]
        StatisticsStore["useStatisticsStore<br/>(src/stores/statistics.ts)"]
    end
    
    subgraph "Foundational_Domain_Stores"
        AccountStore["useAccountsStore<br/>(src/stores/account.ts)"]
        CategoryStore["useTransactionCategoriesStore<br/>(src/stores/transactionCategory.ts)"]
        TagStore["useTransactionTagsStore<br/>(src/stores/transactionTag.ts)"]
    end
    
    subgraph "System_And_Utility_Stores"
        UserStore["useUserStore<br/>(src/stores/user.ts)"]
        SettingsStore["useSettingsStore<br/>(src/stores/setting.ts)"]
        ExchangeRatesStore["useExchangeRatesStore<br/>(src/stores/exchangeRates.ts)"]
    end
    
    ExplorersStore --> AccountStore
    ExplorersStore --> CategoryStore
    ExplorersStore --> TagStore
    ExplorersStore --> ExchangeRatesStore
    ExplorersStore --> SettingsStore
    ExplorersStore --> UserStore
    
    OverviewStore --> AccountStore
    OverviewStore --> CategoryStore
    OverviewStore --> ExchangeRatesStore
    OverviewStore --> UserStore
    OverviewStore --> SettingsStore
    
    TransactionStore --> AccountStore
    TransactionStore --> CategoryStore
    TransactionStore --> ExchangeRatesStore
    TransactionStore --> OverviewStore
    TransactionStore --> StatisticsStore
    TransactionStore --> SettingsStore
    TransactionStore --> ExplorersStore

    StatisticsStore --> AccountStore
    StatisticsStore --> CategoryStore
    StatisticsStore --> ExchangeRatesStore
    StatisticsStore --> SettingsStore
    StatisticsStore --> UserStore

    AccountStore --> SettingsStore
    AccountStore --> UserStore
    AccountStore --> ExchangeRatesStore

    ExchangeRatesStore --> SettingsStore
```
Sources: `[src/stores/account.ts:4-8]()`, `[src/stores/user.ts:4-5]()`, `[src/stores/setting.ts:1-3]()`, `[src/stores/exchangeRates.ts:4-7]()`, `[src/stores/transaction.ts:4-11]()`

---

## Key Store Implementations

### 1. Settings Store (`settingsStore`)

The `settingsStore` manages application-wide preferences and UI configurations [src/stores/setting.ts:43-46](). It handles local persistence and synchronization with the server's cloud settings [src/stores/setting.ts:63-77,130-147]().

- **State**: Holds `appSettings` as a reactive object of all application settings and a `syncedAppSettings` record tracking which settings are synchronized with the cloud [src/stores/setting.ts:44-45]().
- **Cloud Sync**: Provides functions to update settings from cloud data and sync local changes back to the server using `services.updateUserApplicationCloudSettings` [src/stores/setting.ts:63-77,130-147](). The keys allowed for cloud synchronization are defined in `ALL_ALLOWED_CLOUD_SYNC_APP_SETTING_KEY_TYPES` [src/core/setting.ts:137-161]() and server-side in `pkg/models/user_app_cloud_setting.go` [pkg/models/user_app_cloud_setting.go:16-80]().
- **Computed Properties**: Exposes `accountCategoryDisplayOrders` for category sorting and `chartColorList` for UI charts styling [src/stores/setting.ts:50-61]().
- **Settings Management Methods**: Functions for updating theme, font size, time zone, and application lock states which update both local state and cloud sync [src/stores/setting.ts:150-180]().

Sources: `[src/stores/setting.ts:43-180]()`, `[src/core/setting.ts:137-161]()`, `[pkg/models/user_app_cloud_setting.go:16-80]()`

### 2. Accounts Store (`accountsStore`)

The `accountsStore` manages all financial accounts, including single accounts and multi-sub-accounts, and their associated balances [src/stores/account.ts:29-34]().

- **Account Data**: Stores `allAccounts` (a list of `Account` objects), `allAccountsMap` (a map for quick lookup by ID), and `allCategorizedAccountsMap` (accounts grouped by category) [src/stores/account.ts:37-39]().
- **Computed Account Lists**: Provides various computed properties for filtered and sorted account lists, such as `allPlainAccounts` (flattened list of all accounts), `allMixedPlainAccounts` (includes parent accounts for multi-sub-accounts), and `allVisiblePlainAccounts` (excludes hidden accounts) [src/stores/account.ts:42-105]().
- **Balance Calculation**: Offers calculation methods to determine net assets, total assets, and total liabilities, relying on `showAccountBalance` from `settingsStore` and user preferences [src/views/base/accounts/AccountListPageBase.ts:48-61]().
- **Account Management**: Includes functions to load, add, update, and remove accounts, ensuring consistency across `allAccounts`, `allAccountsMap`, and `allCategorizedAccountsMap` [src/stores/account.ts:147-162]().

Sources: `[src/stores/account.ts:29-162]()`, `[src/views/base/accounts/AccountListPageBase.ts:48-61]()`

### 3. Transaction Categories Store (`transactionCategoriesStore`)

This store manages the hierarchical structure of transaction categories (income, expense, transfer) and their visibility [src/stores/transactionCategory.ts:21-27]().

- **Category Data**: Stores `allTransactionCategories` (grouped by type) and `allTransactionCategoriesMap` (for quick lookup by ID) [src/stores/transactionCategory.ts:24-25]().
- **Visibility Checks**: Provides computed properties like `hasVisibleExpenseCategories`, `hasVisibleIncomeCategories`, and `hasVisibleTransferCategories` to quickly determine if there are any visible categories of a specific type [src/stores/transactionCategory.ts:52-77]().
- **Category Management**: Offers functions to load, add, update, and remove categories, handling both primary and sub-categories and maintaining their display order [src/stores/transactionCategory.ts:79-164]().

Sources: `[src/stores/transactionCategory.ts:21-164]()`

### 4. Transaction Tags Store (`transactionTagsStore`)

The `transactionTagsStore` handles the management of transaction tags and tag groups [src/stores/transactionTag.ts:24-34]().

- **Tag Data**: Maintains `allTransactionTagGroups`, `allTransactionTagGroupsMap`, `allTransactionTags`, `allTransactionTagsMap`, and `allTransactionTagsByGroupMap` for comprehensive tag management [src/stores/transactionTag.ts:27-31]().
- **Tag Management**: Provides methods to load, add, update, and remove tag groups and tags, including functionality to update display order and sort tags by name [src/stores/transactionTag.ts:37-184]().

Sources: `[src/stores/transactionTag.ts:24-184]()`

### 5. User Store (`userStore`)

Manages user profile information and user-specific regional/localization preferences [src/stores/user.ts:44-48]().

- **User Info & Avatar**: Stores the current user’s basic info and manages avatar URL generation with cache-busting to reflect updates accurately [src/stores/user.ts:46-57]().
- **Localization Defaults**: Computes preferences for first day of week, fiscal year start, numeral system, decimal separators, currency displays, etc., based on stored user profile or fallback settings [src/stores/user.ts:79-148]().
- **Profile API Integration**: Handles asynchronous calls to retrieve and update user profiles, integrating with backend services [src/stores/user.ts:179-204]().

Sources: `[src/stores/user.ts:44-148]()`

### 6. Exchange Rates Store (`exchangeRatesStore`)

The `exchangeRatesStore` manages currency exchange rates and client-side exchange rate caching [src/stores/exchangeRates.ts:52-56]().

- **State**: Holds `latestExchangeRates` containing exchange rate maps and metadata fetched from local storage or remote APIs [src/stores/exchangeRates.ts:34-37,55]().
- **Cache Management**: Computes expiration rules via `exchangeRatesDataCacheEnabled` and clears or removes expired exchange rate entries from local storage based on settings [src/stores/exchangeRates.ts:57,145-166]().
- **API and Updates**: Provides functions such as `getLatestExchangeRates` and `autoUpdateExchangeRatesData` to query and refresh exchange rate datasets [src/stores/exchangeRates.ts:173-183]().

Sources: `[src/stores/exchangeRates.ts:52-183]()`

---

## Coordination Patterns for Complex Operations

### Account Balance Display: Bridging UI, Stores, and Helpers

This pattern illustrates how account balance information is displayed in UI components, coordinating between the `accountsStore`, `userStore`, `settingsStore`, and utility functions with explicit code entities.

**Account Balance Display Flow**
```mermaid
graph TD
    subgraph "UI_Components"
        WidgetDesktop["AccountBalanceListWidget.vue"]
        WidgetMobile["AccountBalanceListWidget.vue"]
        PageBase["useAccountListPageBase<br/>(src/views/base/accounts/AccountListPageBase.ts)"]
    end

    subgraph "Pinia_Stores"
        StoreAccounts["accountsStore<br/>(src/stores/account.ts)"]
        StoreUser["userStore<br/>(src/stores/user.ts)"]
        StoreSettings["settingsStore<br/>(src/stores/setting.ts)"]
    end

    subgraph "Utility_Functions"
        I18nHelpers["useI18n<br/>(src/locales/helpers.ts)"]
    end

    WidgetDesktop -- "uses" --> PageBase
    WidgetMobile -- "uses" --> PageBase

    PageBase -- "accesses" --> StoreAccounts
    PageBase -- "accesses" --> StoreUser
    PageBase -- "accesses" --> StoreSettings
    PageBase -- "accesses" --> I18nHelpers

    StoreAccounts -- "provides account data" --> PageBase
    StoreUser -- "provides currency/prefs" --> PageBase
    StoreSettings -- "provides balance visibility" --> PageBase
    I18nHelpers -- "formatAmountToLocalizedNumeralsWithCurrency()" --> PageBase

    PageBase -- "accountBalance()" --> StoreAccounts
    StoreAccounts -- "returns balance" --> PageBase
    PageBase -- "renders formatted balance" --> WidgetDesktop
    PageBase -- "renders formatted balance" --> WidgetMobile
```
Sources: `[src/views/base/accounts/AccountListPageBase.ts:19-110]()`

The `useAccountListPageBase` composable [src/views/base/accounts/AccountListPageBase.ts:19-110]() acts as an intermediary, fetching data from `accountsStore` [src/views/base/accounts/AccountListPageBase.ts:43-46](), `userStore` [src/views/base/accounts/AccountListPageBase.ts:38-41](), and `settingsStore` [src/views/base/accounts/AccountListPageBase.ts:30-35](). It then uses `useI18n().formatAmountToLocalizedNumeralsWithCurrency` [src/views/base/accounts/AccountListPageBase.ts:20]() to format the amounts before they are displayed in overview widgets.

### State Invalidation Flags

To avoid stale data, state invalidation flags in stores help trigger data reloads across navigation boundaries:

- `accountListStateInvalid` in `accountsStore` marks the account list as needing refresh [src/stores/account.ts:40]().
- `transactionCategoryListStateInvalid` in `transactionCategoriesStore` marks the category list as needing refresh [src/stores/transactionCategory.ts:26]().
- `transactionTagListStateInvalid` in `transactionTagsStore` serves to invalidate tag-related data caches [src/stores/transactionTag.ts:32-33]().

Sources: `[src/stores/account.ts:40]()`, `[src/stores/transactionCategory.ts:26]()`, `[src/stores/transactionTag.ts:32-33]()`

---

This modular Pinia architecture allows ezBookkeeping to maintain reactive, centralized, and consistent application state organized by domain, facilitating complex interactions that span multiple slices of the store without tightly coupling components.

Sources: `[src/stores/setting.ts:1-180]()`, `[src/stores/account.ts:1-162]()`, `[src/stores/user.ts:1-148]()`, `[src/stores/transactionCategory.ts:1-164]()`, `[src/stores/transactionTag.ts:1-184]()`, `[src/stores/exchangeRates.ts:52-183]()`

---

# Page: Data Layer and Models

# Data Layer and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/utility.go](cmd/utility.go)
- [pkg/api/accounts.go](pkg/api/accounts.go)
- [pkg/api/transaction_categories.go](pkg/api/transaction_categories.go)
- [pkg/api/transaction_tags.go](pkg/api/transaction_tags.go)
- [pkg/datastore/database.go](pkg/datastore/database.go)
- [pkg/datastore/datastore.go](pkg/datastore/datastore.go)
- [pkg/datastore/datastore_container.go](pkg/datastore/datastore_container.go)
- [pkg/datastore/datastore_container_test.go](pkg/datastore/datastore_container_test.go)
- [pkg/datastore/query_log.go](pkg/datastore/query_log.go)
- [pkg/errs/account.go](pkg/errs/account.go)
- [pkg/errs/mail.go](pkg/errs/mail.go)
- [pkg/mail/default_mailer.go](pkg/mail/default_mailer.go)
- [pkg/mail/mailer_container.go](pkg/mail/mailer_container.go)
- [pkg/middlewares/request_id.go](pkg/middlewares/request_id.go)
- [pkg/models/account.go](pkg/models/account.go)
- [pkg/models/transaction_category.go](pkg/models/transaction_category.go)
- [pkg/models/transaction_tag.go](pkg/models/transaction_tag.go)
- [pkg/requestid/default_request_id_generator.go](pkg/requestid/default_request_id_generator.go)
- [pkg/requestid/default_request_id_generator_test.go](pkg/requestid/default_request_id_generator_test.go)
- [pkg/requestid/request_id_container.go](pkg/requestid/request_id_container.go)
- [pkg/requestid/request_id_generator.go](pkg/requestid/request_id_generator.go)
- [pkg/services/accounts.go](pkg/services/accounts.go)
- [pkg/services/transaction_categories.go](pkg/services/transaction_categories.go)
- [pkg/services/transaction_tags.go](pkg/services/transaction_tags.go)
- [pkg/uuid/internal_generator.go](pkg/uuid/internal_generator.go)
- [pkg/uuid/internal_generator_test.go](pkg/uuid/internal_generator_test.go)
- [pkg/uuid/uuid_container.go](pkg/uuid/uuid_container.go)
- [pkg/uuid/uuid_generator.go](pkg/uuid/uuid_generator.go)

</details>



## Purpose and Scope

This document describes the data layer of ezBookkeeping focusing on the database structure, separation of data stores, core data models, and ORM usage patterns. It presents how the Go backend uses the **Xorm** ORM (`xorm.io/xorm`) to manage three separate logical stores for system users, tokens, and user financial data [pkg/datastore/datastore_container.go:21-61](). The purpose is to clarify the underlying database schema, model definitions, and key data access patterns implemented in the codebase.

Sources: [pkg/datastore/datastore_container.go:21-61]()

---

## Database Architecture

ezBookkeeping uses a **multi-store database container system** that separates concerns and organizes data into three primary stores:

- **UserStore:** Holds system user data and user authentication details [pkg/datastore/datastore_container.go:21-30]().
- **TokenStore:** Stores token-related data such as session tokens [pkg/datastore/datastore_container.go:21-30]().
- **UserDataStore:** Contains user-specific personal finance records including accounts, transactions, categories, and tags [pkg/datastore/datastore_container.go:21-30]().

This decomposition enhances modularity, security, and scalability.

### DataStoreContainer and Initialization

The `datastore.DataStoreContainer` type holds references to these three stores. Each store wraps an `xorm.EngineGroup` instance managing connection pooling and query execution [pkg/datastore/datastore_container.go:21-61]().

Initialization occurs via `datastore.InitializeDataStore` [pkg/datastore/datastore_container.go:33-61](), accepting configuration to initialize the requested SQL backend (SQLite, MySQL, PostgreSQL), set up the engine group, and instantiate the three stores [pkg/datastore/datastore_container.go:33-61]().

Title: "Multi-Store Database Architecture and Code Mapping"
```mermaid
graph TB
  subgraph CodeEntitySpace["pkg/datastore"]
    Container["datastore.Container"]
    UserStore["UserStore datastore.DataStore"]
    TokenStore["TokenStore datastore.DataStore"]
    UserDataStore["UserDataStore datastore.DataStore"]
    EngineGroup["xorm.EngineGroup"]
  end

  subgraph StorageSpace["SQL Backends"]
    MySQL["github.com/go-sql-driver/mysql"]
    Postgres["github.com/lib/pq"]
    SQLite["github.com/mattn/go-sqlite3"]
  end

  subgraph ServiceLayer["Usage Pattern"]
    AccountService["services.AccountService"]
    TransactionCategoryService["services.TransactionCategoryService"]
    TransactionTagService["services.TransactionTagService"]
  end

  Container --> UserStore
  Container --> TokenStore
  Container --> UserDataStore

  UserStore --> EngineGroup
  TokenStore --> EngineGroup
  UserDataStore --> EngineGroup

  EngineGroup -.-> MySQL
  EngineGroup -.-> Postgres
  EngineGroup -.-> SQLite

  AccountService --> Container
  TransactionCategoryService --> Container
  TransactionTagService --> Container
```

Sources: [pkg/datastore/datastore_container.go:21-61](), [pkg/datastore/database.go:12-48]()

### Database Access Pattern and Schema Updates

The system wraps database session management and transaction handling in `datastore.DataStore` and `datastore.Database` types [pkg/datastore/database.go:11-45](). 

- `NewSession(ctx)` creates a new Xorm session with context propagation [pkg/datastore/database.go:16-19]().
- `DoTransaction(ctx, fn)` executes multiple operations atomically within a DB transaction, committing if no error, else rolling back [pkg/datastore/database.go:21-45]().

Sources: [pkg/datastore/database.go:11-45]()

---

## ORM and Data Access Layer

Xorm is configured with struct mappings using `xorm` tags for primary keys, unique indexes, not null constraints, and relationships [pkg/models/account.go:76-96](), [pkg/models/transaction_tag.go:4-15](). The application consistently uses the `DoTransaction` pattern to safely execute database operations [pkg/services/transaction_tags.go:220-220]().

### DoTransaction Execution Flow

The `DoTransaction` method provides a reliable way to run transactional logic with automatic rollback on error [pkg/datastore/database.go:21-45]().

Title: "Database Transaction Execution Sequence"
```mermaid
sequenceDiagram
    participant ServiceLayer as services.AccountService
    participant DataStore as datastore.DataStore
    participant DB as datastore.Database
    participant Session as xorm.Session

    ServiceLayer->>DataStore: DoTransaction(ctx, fn)
    DataStore->>DB: DoTransaction(ctx, fn)
    DB->>Session: NewSession(ctx)
    Session->>Session: Begin transaction
    ServiceLayer--)Session: fn(session)
    alt success
        Session->>Session: Commit transaction
    else failure
        Session->>Session: Rollback transaction
    end
    Session->>DB: Close session
```

Sources: [pkg/datastore/database.go:21-45](), [pkg/services/transaction_tags.go:220-220]()

---

## Core Data Models

Core models reflect financial domain entities with database schema annotations for ORM mapping.

### User Model

The user model defines system users and authentication parameters, stored in the UserStore.

Sources: [pkg/models/user.go]()

### Account Model

Represents bank accounts, cash, or credit cards (`models.Account`) [pkg/models/account.go:76-96](). It supports hierarchies of sub-accounts, different account categories (`models.AccountCategory`) [pkg/models/account.go:13-27](), and balance tracking.

| Field           | Type             | Constraints         | Description                    |
|-----------------|------------------|---------------------|--------------------------------|
| `AccountId`     | `int64`          | `PK`                | Primary key                   |
| `Uid`           | `int64`          | Indexed             | User ID foreign key           |
| `Category`      | `AccountCategory`| Not null            | Account category enum         |
| `Type`          | `AccountType`    | Not null            | Single or multi-sub account  |
| `Balance`       | `int64`          | Not null            | Current monetary balance      |
| `Currency`      | `string` (3-char)|                     | ISO currency code             |

Sources: [pkg/models/account.go:13-96]()

### Transaction Model

Central to recording incomes, expenses, transfers, and balance modifications (`models.Transaction`).

| Field                | Type               | Tag                   | Description                    |
|----------------------|--------------------|-----------------------|--------------------------------|
| `TransactionId`      | `int64`            | `PK`                  | Unique transaction ID          |
| `Type`              | `TransactionDbType` | Indexed               | Income, Expense, Transfer etc. |
| `Amount`             | `int64`            | Not null              | Outflow or inflow amount       |
| `AccountId`          | `int64`            | Indexed               | Account ID                     |
| `RelatedAccountId`   | `int64`            | Not null              | Target account for transfer    |

Sources: [pkg/models/transaction.go]()

### Transaction Category Model

Two-level hierarchy for transaction categories (`models.TransactionCategory`), distinguished by type [pkg/models/transaction_category.go:18-35]().

| Field               | Type                   | Description                      |
|---------------------|------------------------|--------------------------------|
| `CategoryId`        | `int64`                | Primary key                    |
| `Type`              | `TransactionCategoryType` | Category type (Income, Expense, Transfer) |
| `ParentCategoryId`  | `int64`                | Parent category for hierarchy  |

Sources: [pkg/models/transaction_category.go:18-35]()

### Transaction Tags and Tag Indexes

Tags enable tagging transactions with multiple labels, supporting many-to-many relationships.

- **TransactionTag**: Defines tag metadata such as name, group, display order [pkg/models/transaction_tag.go:4-15]().
- **TransactionTagIndex**: Joining table linking transactions and tags, with compound indexes to optimize lookups by user and deletion status.

Sources: [pkg/models/transaction_tag.go:4-15]()

---

## UUID and Request ID Generators

The system employs custom generators to produce unique identifiers for transactions, users, and request tracking.

### Internal UUID Generator

The `uuid.InternalUuidGenerator` produces 63-bit IDs combining timestamp, type, server ID, and sequence number [pkg/uuid/internal_generator.go:50-139]().

Title: "Internal UUID Bit-Encoding Structure"
```mermaid
graph TD
  Uuid["uuid.InternalUuidGenerator 63-bit ID"]

  Uuid --> UnixTime["Unix Time 32 bits"]
  Uuid --> UuidType["UUID Type 4 bits"]
  Uuid --> ServerId["UUID Server ID 8 bits"]
  Uuid --> SeqId["Sequential ID 19 bits"]
```

UUID type constants are defined in `uuid.Container`, covering user, account, transaction, category, tag, and other entities [pkg/uuid/uuid_type.go:3-19]().

Sources: [pkg/uuid/internal_generator.go:21-45](), [pkg/uuid/uuid_type.go:3-19]()

### Default Request ID Generator

Unique 128-bit request identifiers are generated with encoding of server instance, timestamps, sequence IDs, and client info [pkg/requestid/default_request_id_generator.go:37-52](), [pkg/requestid/default_request_id_generator.go:143-173]().

Sources: [pkg/requestid/default_request_id_generator.go:37-52](), [pkg/requestid/default_request_id_generator.go:143-173]()

---

## Data Access Patterns in Services

Services in the ezBookkeeping backend abstract database access, preferring structured and user-scoped queries.

### Common Functions and Patterns

Typical service functions include:

| Function Pattern     | Purpose                                   | Example Location                               |
| -------------------- | ----------------------------------------- | ---------------------------------------------- |
| `GetAll...ByUid`     | Retrieve all active items for a user       | `GetAllAccountsByUid` [pkg/services/accounts.go:49-58]() |
| `Get...By...Id`      | Retrieve a single item by ID                | `GetAccountByAccountId` [pkg/services/accounts.go:61-80]() |
| `GetMaxDisplayOrder` | Find max display index for ordering        | `GetMaxDisplayOrder` [pkg/services/transaction_categories.go:159-176]() |

The service layer always requests a session scoped by user ID or transaction context, guarding multi-user data integrity.

Title: "Service to Data Layer Interaction Pattern"
```mermaid
graph LR
  subgraph API["api package"]
    AccountAPI["api.AccountsApi"]
  end

  subgraph Service["services package"]
    AccountSvc["services.AccountService"]
  end

  subgraph Model["models package"]
    AccountModel["models.Account"]
  end

  subgraph DataLayer["datastore package"]
    UserDataStore["datastore.DataStoreContainer"]
    Session["xorm.Session"]
  end

  AccountAPI --> AccountSvc
  AccountSvc --> AccountModel
  AccountSvc --> UserDataStore
  UserDataStore --> Session
  Session --> AccountModel
```

Sources: [pkg/services/accounts.go:19-58](), [pkg/api/accounts.go:18-43](), [pkg/services/transaction_categories.go:17-33](), [pkg/services/transaction_tags.go:19-35]()

---

## Summary

The data layer of ezBookkeeping is modularly organized into three distinct Xorm-backed stores within a singleton container: `UserStore`, `TokenStore`, and `UserDataStore`. The system uses Xorm ORM with clearly annotated Go structs for schema management and supports seamless schema updates via CLI. Data access follows transactional patterns encapsulated in `DoTransaction` with scoped user sessions ensuring strong data consistency.

Sources: [pkg/datastore/datastore_container.go:21-61](), [pkg/datastore/database.go:11-45](), [pkg/services/accounts.go:19-35]()

---

## Sources

- [pkg/datastore/datastore_container.go:21-61]()
- [pkg/datastore/database.go:11-45]()
- [pkg/models/account.go:13-96]()
- [pkg/models/transaction_category.go:18-35]()
- [pkg/models/transaction_tag.go:4-15]()
- [pkg/uuid/internal_generator.go:21-45]()
- [pkg/uuid/uuid_type.go:3-19]()
- [pkg/requestid/default_request_id_generator.go:37-52]()
- [pkg/requestid/default_request_id_generator.go:143-173]()
- [pkg/services/accounts.go:19-58]()
- [pkg/api/accounts.go:18-43]()
- [pkg/services/transaction_categories.go:17-33]()
- [pkg/services/transaction_tags.go:19-35]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/stores/transaction.ts](src/stores/transaction.ts)
- [src/views/base/transactions/TransactionEditPageBase.ts](src/views/base/transactions/TransactionEditPageBase.ts)
- [src/views/base/transactions/TransactionListPageBase.ts](src/views/base/transactions/TransactionListPageBase.ts)
- [src/views/desktop/transactions/ListPage.vue](src/views/desktop/transactions/ListPage.vue)
- [src/views/desktop/transactions/list/dialogs/EditDialog.vue](src/views/desktop/transactions/list/dialogs/EditDialog.vue)
- [src/views/mobile/settings/TextSizeSettingsPage.vue](src/views/mobile/settings/TextSizeSettingsPage.vue)
- [src/views/mobile/transactions/EditPage.vue](src/views/mobile/transactions/EditPage.vue)
- [src/views/mobile/transactions/ListPage.vue](src/views/mobile/transactions/ListPage.vue)

</details>



This page provides a high-level overview of ezBookkeeping's main functional areas: transaction management, account management, category and tag organization, statistics and reporting, the Insights Explorer, and the Overview Dashboard. Each section introduces core concepts and key code entities, with detailed technical documentation available in their respective child pages.

---

## Overview of Core Functional Areas

The application architecture coordinates several primary functional domains to process user input, maintain database states, and deliver financial insights through backend services and frontend views.

Title: "Core Functional Domains to Code Entities Mapping"
```mermaid
graph TB
    subgraph "Core Functional Areas"
        Transactions["TransactionManagement<br/>(TransactionService / TransactionsApi)"]
        Accounts["AccountManagement<br/>(AccountService / AccountsApi)"]
        CategoriesTags["CategoryAndTagManagement<br/>(TransactionCategoryService / TransactionTagService)"]
        Statistics["StatisticsAndReporting<br/>(StatisticsTransactionPageBase.ts)"]
        Insights["InsightsExplorer<br/>(TransactionService custom query)"]
        Dashboard["OverviewDashboard<br/>(OverviewStore / HomePageBase.ts)"]
    end
    
    subgraph "Backend Code Entity Space"
        TxSvc["pkg/services/transactions.go<br/>[TransactionService]"]
        AccSvc["pkg/services/accounts.go<br/>[AccountService]"]
        CatSvc["pkg/services/transaction_categories.go<br/>[TransactionCategoryService]"]
        TagSvc["pkg/services/transaction_tags.go<br/>[TransactionTagService]"]
    end
    
    Transactions --> TxSvc
    Accounts --> AccSvc
    CategoriesTags --> CatSvc
    CategoriesTags --> TagSvc
    Statistics --> TxSvc
    Insights --> TxSvc
```
Sources: [pkg/services/transactions.go:24-40](), [pkg/services/accounts.go:19-35](), [pkg/services/transaction_categories.go:17-50](), [pkg/services/transaction_tags.go:19-50]()

---

## Transaction Management

Transaction management is the central feature of ezBookkeeping, allowing users to record, filter, import, and export financial movements. The subsystem supports four fundamental transaction types: Income, Expense, Transfer, and Modify Balance (`TransactionType`) [pkg/models/transaction.go:19-28](). Business logic is coordinated through `TransactionService` [pkg/services/transactions.go:24-40]() and exposed via REST APIs.

Cross-platform UI components such as desktop list views [src/views/desktop/transactions/ListPage.vue:1-48]() and mobile views [src/views/mobile/transactions/ListPage.vue:1-34]() utilize shared base logic (`TransactionListPageBase.ts`) to manage search queries, date ranges, and pagination [src/views/base/transactions/TransactionListPageBase.ts:81-122](). State management is centralized in `useTransactionsStore` [src/stores/transaction.ts:121-146](). Transaction editing is handled by `EditDialog.vue` for desktop [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-89]() and `EditPage.vue` for mobile [src/views/mobile/transactions/EditPage.vue:1-86](), both leveraging `TransactionEditPageBase.ts` [src/views/base/transactions/TransactionEditPageBase.ts:77-114]() for common logic.

For comprehensive documentation on the transaction subsystem, validation rules, the `DoTransaction` pattern, receipt recognition, and templates, see [Transaction Management](#3.1).

Sources: [pkg/services/transactions.go:24-40](), [pkg/models/transaction.go:19-28](), [src/views/desktop/transactions/ListPage.vue:1-48](), [src/views/mobile/transactions/ListPage.vue:1-34](), [src/views/base/transactions/TransactionListPageBase.ts:81-122](), [src/stores/transaction.ts:121-146](), [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-89](), [src/views/mobile/transactions/EditPage.vue:1-86](), [src/views/base/transactions/TransactionEditPageBase.ts:77-114]()

---

## Account Management

The account subsystem handles multi-currency assets and liabilities, supporting nested hierarchies, balance calculation, and reconciliation statements. Account data persistence and validation are managed by `AccountService` [pkg/services/accounts.go:19-35]().

Users can view account totals, hide accounts, and configure which accounts contribute to net assets via desktop views and mobile views.

For details on account types, balance tracking algorithms, and reconciliation, see [Account Management](#3.2).

Sources: [pkg/services/accounts.go:19-35]()

---

## Category and Tag Management

ezBookkeeping structures transactions using hierarchical categories and multi-valued tags:
- **Categories:** Managed via `TransactionCategoryService`, categories provide parent-child nesting for income, expense, and transfer categorization [pkg/services/transaction_categories.go:17-50](). Desktop and mobile views handle category organization and switching.
- **Tags:** Managed via `TransactionTagService` and organized into tag groups, tags allow flexible multi-label assignment to transactions [pkg/services/transaction_tags.go:19-50](). Tag list and editing features are supported by desktop and mobile components.

For detailed information on category trees, tag indexing, and UI display components, see [Category and Tag Management](#3.3).

Sources: [pkg/services/transaction_categories.go:17-50](), [pkg/services/transaction_tags.go:19-50]()

---

## Statistics and Reporting

Title: "Statistics Engine and Code Entity Mapping"
```mermaid
graph TB
    subgraph "Frontend Code Entity Space"
        PageBase["StatisticsTransactionPageBase.ts"]
        DesktopPie["PieChart.vue / TrendsChart.vue"]
    end
    
    subgraph "Backend Code Entity Space"
        Api["pkg/api/transactions.go<br/>[TransactionsApi]"]
        Svc["pkg/services/transactions.go<br/>[TransactionService]"]
    end
    
    DesktopPie --> PageBase
    PageBase --> Api
    Api --> Svc
```
Sources: [pkg/services/transactions.go:24-40]()

The statistics subsystem aggregates transaction data to deliver categorical analysis, trends, and asset tracking. Calculations are driven by backend query services (`TransactionService`) and rendered using charting libraries across platforms. The `useStatisticsStore` manages the state for statistical data.

For full technical specifications on analysis types, date filters, and chart visualizations, see [Statistics and Reporting](#3.4).

Sources: [pkg/services/transactions.go:24-40]()

---

## Insights Explorer

The Insights Explorer feature empowers users to perform advanced, multi-dimensional transaction analysis using custom query filters, pivot tables, and interactive visualizations. It interfaces directly with `TransactionService` queries (`GetAllSpecifiedTransactions`) to fetch slice-and-dice data sets [pkg/services/transactions.go:79-104](). The `useExplorersStore` manages the state for explorer-related data [src/stores/transaction.ts:10-10]().

For query parameter definitions and data exploration patterns, see [Insights Explorer](#3.5).

Sources: [pkg/services/transactions.go:79-104](), [src/stores/transaction.ts:10-10]()

---

## Overview Dashboard and Widgets

The home dashboard features a customizable widget layout editor supporting account balance summaries, net asset trends, expense rankings, and transaction calendars. Layout configurations are stored persistently in user settings. The `useOverviewStore` manages the state for the overview dashboard [src/stores/transaction.ts:8-8]().

For details on widget catalogs, data requirements, and layout persistence, see [Overview Dashboard and Widgets](#3.6).

Sources: [src/stores/transaction.ts:8-8]()

---

## Summary of Child Pages

For comprehensive technical details, see the following child pages:
- [Transaction Management](#3.1) — Comprehensive documentation of the transaction subsystem, the most important feature of the application
- [Account Management](#3.2) — Document the account system including account types, hierarchies, balance tracking, and reconciliation statements
- [Category and Tag Management](#3.3) — Explain the category hierarchy system, tag/tag-group management, and their use in transaction organization
- [Statistics and Reporting](#3.4) — Overview of the statistics subsystem including categorical analysis, trends, and asset tracking
- [Insights Explorer](#3.5) — Document the Insights Explorer feature for advanced multi-dimensional transaction analysis with custom queries, pivot tables, and chart visualizations
- [Overview Dashboard and Widgets](#3.6) — Document the home/overview dashboard: widget layout editor, widget catalog, and layout persistence

---

# Page: Transaction Management

# Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/transactions.go](pkg/api/transactions.go)
- [pkg/errs/transaction.go](pkg/errs/transaction.go)
- [pkg/errs/transaction_picture.go](pkg/errs/transaction_picture.go)
- [pkg/models/transaction.go](pkg/models/transaction.go)
- [pkg/services/transactions.go](pkg/services/transactions.go)
- [pkg/utils/datetimes.go](pkg/utils/datetimes.go)
- [pkg/utils/datetimes_test.go](pkg/utils/datetimes_test.go)
- [src/models/transaction.ts](src/models/transaction.ts)
- [src/stores/transaction.ts](src/stores/transaction.ts)
- [src/views/base/transactions/TransactionEditPageBase.ts](src/views/base/transactions/TransactionEditPageBase.ts)
- [src/views/base/transactions/TransactionListPageBase.ts](src/views/base/transactions/TransactionListPageBase.ts)
- [src/views/desktop/transactions/ListPage.vue](src/views/desktop/transactions/ListPage.vue)
- [src/views/desktop/transactions/list/dialogs/EditDialog.vue](src/views/desktop/transactions/list/dialogs/EditDialog.vue)
- [src/views/mobile/settings/TextSizeSettingsPage.vue](src/views/mobile/settings/TextSizeSettingsPage.vue)
- [src/views/mobile/transactions/EditPage.vue](src/views/mobile/transactions/EditPage.vue)
- [src/views/mobile/transactions/ListPage.vue](src/views/mobile/transactions/ListPage.vue)

</details>



## Purpose and Scope

Transaction management is the core subsystem of `ezBookkeeping`, responsible for the complete lifecycle of financial transaction data [pkg/services/transactions.go:24-40](). This subsystem enables recording various transaction types, querying with robust filtering [pkg/api/transactions.go:117-181](), importing/exporting in multiple formats, managing transaction pictures with AI recognition [src/views/desktop/transactions/ListPage.vue:66-75](), and aggregating statistics for financial insights.

Transactions are the foundation to track income, expenses, transfers, and balance modifications [pkg/models/transaction.go:19-28](), supporting users’ personal finance management needs with features like time-based cursor pagination, multi-currency handling, geographic tagging, and templates for recurring entries.

This page provides a high-level overview of the transaction subsystem’s architecture and key functional areas. Detailed technical explanations are located in the respective child pages:

- [Transaction Service Layer](#3.1.1) — Business logic, validation, and database operations with `TransactionService` [pkg/services/transactions.go:24-40]().
- [Transaction Types and Structure](#3.1.2) — Definitions and rules for Income, Expense, Transfer, ModifyBalance types [pkg/models/transaction.go:19-28]().
- [Transaction Filtering and Search](#3.1.3) — Filtering and keyword search mechanisms [pkg/api/transactions.go:117-181]().
- [Transaction Import and Export](#3.1.4) — Data import/export pipeline and supported formats [src/views/desktop/transactions/ListPage.vue:85-101]().
- [Transaction UI Components](#3.1.5) — Desktop and mobile UI details [src/views/desktop/transactions/ListPage.vue:1-10](), [src/views/mobile/transactions/ListPage.vue:1-34]().
- [Transaction Pictures and AI Recognition](#3.1.6) — Picture attachments and AI-powered receipt recognition system [src/views/desktop/transactions/ListPage.vue:66-75]().
- [Transaction Templates](#3.1.7) — Template system for quick entry of recurring transactions [src/views/desktop/transactions/ListPage.vue:76-81]().
- [Transaction Statistics and Aggregation](#3.1.8) — Methods for calculating aggregates and balance statistics [pkg/services/transactions.go:107-190]().

---

## System Architecture

### Full-Stack Transaction Flow Overview

The transaction management subsystem interacts across all layers of the application, bridging user interfaces, state management, API handlers, service logic, and persistence models:

```mermaid
graph TB
    subgraph UI_Layer
        direction TB
        Desktop["ListPage.vue"]
        Mobile["ListPage.vue"]
        Shared["TransactionListPageBase.ts"]
    end

    subgraph State_Management
        Pinia["useTransactionsStore"]
    end

    subgraph API_Layer
        TransactionsApi["transactions.go"]
        Handlers["TransactionListHandler"]
    end

    subgraph Service_Layer
        TransactionService["transactions.go"]
        CoreMethods["GetTransactionsByMaxTime"]
    end

    subgraph Data_Layer
        TransactionModel["transaction.go"]
        ORM["Xorm DB"]
    end

    Desktop --> Shared
    Mobile --> Shared

    Shared --> Pinia
    Pinia --> Handlers
    Handlers --> TransactionsApi
    TransactionsApi --> CoreMethods
    CoreMethods --> TransactionService
    TransactionService --> TransactionModel
    TransactionModel --> ORM
```
Title: "TransactionSubsystemArchitectureOverview"

The UI layer consists of desktop components (`ListPage.vue`) using Vuetify and mobile components (`ListPage.vue`) using Framework7, which share business logic from base classes [src/views/desktop/transactions/ListPage.vue:1-10](), [src/views/mobile/transactions/ListPage.vue:1-34](), [src/views/base/transactions/TransactionEditPageBase.ts:77-114]().

The state management layer uses Pinia stores to coordinate API requests and manage caching [src/stores/transaction.ts:66-146]().

The backend API exposes endpoints via `TransactionsApi` handlers (`TransactionListHandler`, `TransactionCountHandler`) which validate inputs and forward calls to `TransactionService` [pkg/api/transactions.go:32-114](), [pkg/services/transactions.go:24-40]().

Sources:
- [src/views/desktop/transactions/ListPage.vue:1-10]()
- [src/views/mobile/transactions/ListPage.vue:1-34]()
- [src/views/base/transactions/TransactionEditPageBase.ts:77-114]()
- [src/stores/transaction.ts:66-146]()
- [pkg/api/transactions.go:32-114]()
- [pkg/services/transactions.go:24-40]()

### Transaction Concept to Code Entity Mapping

To bridge natural language financial concepts to concrete codebase entities, the following mapping links user actions and transaction types to internal Go and TypeScript modules:

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL1["Income/Expense Entry"]
        NL2["Transfer Between Accounts"]
        NL3["Balance Adjustment"]
    end

    subgraph CodeEntitySpace
        CE1["TransactionType.Expense / Income (pkg/models/transaction.go)"]
        CE2["TransactionType.Transfer (pkg/models/transaction.go)"]
        CE3["TransactionType.ModifyBalance (pkg/models/transaction.go)"]
        CE4["TransactionService (pkg/services/transactions.go)"]
        CE5["TransactionsApi (pkg/api/transactions.go)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE1 --> CE4
    CE2 --> CE4
    CE3 --> CE4
    CE4 --> CE5
```
Title: "TransactionCodeEntityMapping"

Sources:
- [pkg/models/transaction.go:19-64]()
- [pkg/services/transactions.go:24-40]()
- [pkg/api/transactions.go:32-63]()

---

## Sub-Topics and Child Pages Overview

### 3.1.1. Transaction Service Layer
The transaction service layer encapsulates the core business logic, database transactions, and validation rules. It utilizes the `DoTransaction` pattern to ensure atomicity across multi-account modifications (such as transfers and balance updates). For details, see [Transaction Service Layer](#3.1.1).

Sources:
- [pkg/services/transactions.go:24-40]()

### 3.1.2. Transaction Types and Structure
`ezBookkeeping` supports four primary transaction types: Income, Expense, Transfer, and ModifyBalance [pkg/models/transaction.go:19-28](). Each type maps to specific database representations and enforces strict validation rules regarding accounts, categories, and amounts [pkg/errs/transaction.go:7-47](). For details, see [Transaction Types and Structure](#3.1.2).

Sources:
- [pkg/models/transaction.go:19-64]()
- [pkg/errs/transaction.go:7-47]()

### 3.1.3. Transaction Filtering and Search
Transactions can be filtered dynamically by date ranges, category hierarchies, account selections, tag criteria, and text keywords using configurable match modes [pkg/api/transactions.go:117-181](). For details, see [Transaction Filtering and Search](#3.1.3).

Sources:
- [src/stores/transaction.ts:66-90]()
- [pkg/api/transactions.go:117-181]()

### 3.1.4. Transaction Import and Export
The import/export pipeline supports numerous external formats (including CSV, TSV, QIF, OFX, IIF, GnuCash, Beancount, CAMT, MT940, Alipay, WeChat Pay, Feidee, FireflyIII, and JD Finance) with robust column mapping and validation. For details, see [Transaction Import and Export](#3.1.4).

Sources:
- [src/views/desktop/transactions/ListPage.vue:85-101]()

### 3.1.5. Transaction UI Components
Cross-platform UI implementations provide tailored list and edit interfaces for desktop (Vuetify) and mobile (Framework7) platforms, sharing common base logic and form handlers [src/views/desktop/transactions/ListPage.vue:1-10](), [src/views/mobile/transactions/ListPage.vue:1-34](). For details, see [Transaction UI Components](#3.1.5).

Sources:
- [src/views/desktop/transactions/ListPage.vue:1-10]()
- [src/views/mobile/transactions/ListPage.vue:1-34]()
- [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-24]()
- [src/views/mobile/transactions/EditPage.vue:1-30]()

### 3.1.6. Transaction Pictures and AI Recognition
Transactions support picture attachments and leverage Large Language Model (LLM) integration for AI-powered clipboard text recognition and receipt image processing [src/views/desktop/transactions/ListPage.vue:66-75](), [src/views/desktop/transactions/list/dialogs/EditDialog.vue:14-22](). For details, see [Transaction Pictures and AI Recognition](#3.1.6).

Sources:
- [src/views/desktop/transactions/ListPage.vue:66-75]()
- [src/views/desktop/transactions/list/dialogs/EditDialog.vue:14-22]()

### 3.1.7. Transaction Templates
The transaction template system enables quick entry and automation of recurring or scheduled transactions using predefined templates [src/views/desktop/transactions/ListPage.vue:76-81](). For details, see [Transaction Templates](#3.1.7).

Sources:
- [src/views/desktop/transactions/ListPage.vue:76-81]()

### 3.1.8. Transaction Statistics and Aggregation
Statistics calculation methods process transaction datasets into monthly totals, daily aggregates, and running account balances [pkg/services/transactions.go:107-190](). For details, see [Transaction Statistics and Aggregation](#3.1.8).

Sources:
- [pkg/services/transactions.go:107-190]()

---

# Child Pages

For deep technical details on each topic in transaction management, see the corresponding child pages:

- [Transaction Service Layer](#3.1.1) — Detailed service logic, validation rules, and database operations including the `DoTransaction` pattern.
- [Transaction Types and Structure](#3.1.2) — Explanation of the four transaction types, data models, and validation rules.
- [Transaction Filtering and Search](#3.1.3) — Documentation of date ranges, categories, accounts, tags, and keyword search.
- [Transaction Import and Export](#3.1.4) — Import/export pipeline, file format support, column mapping, and validation.
- [Transaction UI Components](#3.1.5) — Transaction list and edit UI components for desktop and mobile platforms.
- [Transaction Pictures and AI Recognition](#3.1.6) — Picture attachments and AI-powered receipt recognition using LLM integration.
- [Transaction Templates](#3.1.7) — Transaction template system for quick entry of recurring and scheduled transactions.
- [Transaction Statistics and Aggregation](#3.1.8) — Statistics calculation methods including monthly totals, daily aggregates, and balance calculations.

---

Sources:
- [pkg/services/transactions.go:24-190]()
- [pkg/api/transactions.go:32-181]()
- [pkg/models/transaction.go:19-64]()
- [src/views/desktop/transactions/ListPage.vue:1-104]()
- [src/views/mobile/transactions/ListPage.vue:1-34]()
- [src/views/base/transactions/TransactionEditPageBase.ts:77-114]()
- [src/stores/transaction.ts:66-146]()

---

# Page: Transaction Service Layer

# Transaction Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/transactions.go](pkg/api/transactions.go)
- [pkg/errs/transaction.go](pkg/errs/transaction.go)
- [pkg/errs/transaction_picture.go](pkg/errs/transaction_picture.go)
- [pkg/models/transaction.go](pkg/models/transaction.go)
- [pkg/services/transactions.go](pkg/services/transactions.go)
- [pkg/utils/datetimes.go](pkg/utils/datetimes.go)
- [pkg/utils/datetimes_test.go](pkg/utils/datetimes_test.go)
- [src/models/transaction.ts](src/models/transaction.ts)

</details>



## Purpose and Scope

The Transaction Service Layer implements the core business logic for transaction management in ezBookkeeping. This layer sits between the API handlers and the data access layer, enforcing business rules, validation constraints, and coordinating operations across multiple domain services including accounts, categories, tags, and pictures. It is responsible for maintaining data integrity during complex operations like transfers and balance modifications.

This LEAF page documents the `TransactionService` implementation, its key validation rules, the use of database transactions (via the `DoTransaction` pattern), handling of pagination for transaction queries, and coordination with related services. It also covers integration with UUID generation and file/object storage for transaction pictures.

Sources: [pkg/services/transactions.go:1-40]()

---

## Architectural Position

The `TransactionService` acts as the central coordinator in the backend service layer, bridging API requests to underlying persistent models and services. It ensures proper data flow consistency and business rules enforcement by interacting with:

- The user data database shard responsible for a particular user (`UserDataDB`) using the Xorm ORM.
- The internal UUID generator for generating new unique transaction IDs.
- Related domain services: accounts, categories, tags, and transaction pictures.
- Object storage for transaction picture files.

Below is a high-level diagram mapping from natural language system components to specific Go code entities and files:

### Code Entity Relationship Diagram

```mermaid
graph TB
    subgraph "API Layer (Request Handling)"
        TransactionsApi["api.TransactionsApi"]
        TransactionPicturesApi["api.TransactionPicturesApi"]
    end
    
    subgraph "Service Layer (Business Logic)"
        TransactionService["services.TransactionService"]
        AccountService["services.AccountService"]
        CategoryService["services.TransactionCategoryService"]
        TagService["services.TransactionTagService"]
        PictureService["services.TransactionPictureService"]
    end
    
    subgraph "Data Access Layer (Persistence)"
        UserDataDB["datastore.UserDataDB"]
        Xorm["xorm.Engine"]
        ObjectStorage["storage.ObjectStorage"]
    end
    
    subgraph "Models (Data Entities)"
        Transaction["models.Transaction"]
        PictureInfo["models.TransactionPictureInfo"]
    end
    
    TransactionsApi -->|"calls"| TransactionService
    TransactionPicturesApi -->|"calls"| PictureService
    TransactionService -->|"validates via"| AccountService
    TransactionService -->|"validates via"| CategoryService
    TransactionService -->|"manages via"| TagService
    TransactionService -->|"DoTransaction()"| UserDataDB
    PictureService -->|"manages info in"| UserDataDB
    PictureService -->|"stores files in"| ObjectStorage
    UserDataDB -->|"executes via"| Xorm
    Xorm -->|"CRUD"| Transaction
    Xorm -->|"CRUD"| PictureInfo
```

Sources: [pkg/services/transactions.go:23-39](), [pkg/api/transactions.go:31-62](), [pkg/models/transaction.go:127-149]()

---

## TransactionService Component

### Service Structure

The `TransactionService` is a singleton struct that embeds other base service structs to gain database access and UUID generation. It utilizes the `ServiceUsingDB` interface to provide user-specific database shards (via `UserDataDB(uid)`), and the `ServiceUsingUuid` interface to generate unique IDs.

```mermaid
graph LR
    TransactionService["TransactionService"] --> ServiceUsingDB["ServiceUsingDB"]
    TransactionService --> ServiceUsingUuid["ServiceUsingUuid"]
    ServiceUsingDB --> Container1["datastore.Container"]
    ServiceUsingUuid --> Container2["uuid.Container"]
    
    subgraph "Base Capabilities"
        ServiceUsingDB -.->|"provides"| UserDataDB["UserDataDB(uid)"]
        ServiceUsingUuid -.->|"provides"| GenerateUuid["GenerateUuid(uuidType)"]
    end
```

| Component | Type | Purpose |
|-----------|------|---------|
| `ServiceUsingDB` | Embedded struct | Provides `UserDataDB(uid)` for obtaining a database session scoped to a user shard. |
| `ServiceUsingUuid` | Embedded struct | Provides mechanism to generate 63-bit UUIDs internally. |
| `Transactions` | Singleton | Global instance of `TransactionService` initialized with database and UUID containers. [pkg/services/transactions.go:31-40]() |

Sources: [pkg/services/transactions.go:24-40]()

---

## Database Transaction Pattern (DoTransaction)

All write operations involving transactions perform multiple related database updates in a single atomic transaction. This is achieved using the `DoTransaction` method provided by the Xorm database session.

Typical sequence for write operations:
- Begin transaction session (`sess`).
- Execute inserts/updates/deletes for `Transaction` records, associated tags, and account balance adjustments.
- Commit if no errors, or rollback on errors.

This pattern prevents partial writes and maintains consistency especially for compound transaction types such as transfers (which involve dual transaction entries and multiple account updates).

### Sequence Diagram of Transaction Write Flow

```mermaid
sequenceDiagram
    participant API as "TransactionsApi"
    participant Service as "TransactionService"
    participant DB as "UserDataDB"
    participant Session as "xorm.Session"
    
    API->>Service: "Invoke transaction write (create/modify/delete)"
    Service->>Service: "Validate business rules and accounts/categories"
    Service->>DB: "UserDataDB(uid).DoTransaction()"
    DB->>Session: "Begin transaction session"
    Service->>Session: "Insert/Update Transaction, TagIndex, Account balances"
    Session->>DB: "Commit transaction"
    DB->>Service: "Result success/failure"
    Service->>API: "Return result or error"
```

Sources: [pkg/services/transactions.go:1-176](), [pkg/api/transactions.go:1-181]()

---

## Transaction Identification (UUID)

Transaction identifiers are 63-bit integers generated locally via a UUID container.
- Generated by calls using the embedded UUID generator.
- Used when creating new transactions or transaction pictures to ensure uniqueness.

This avoids relying on database auto-increment IDs and facilitates distributed ID generation.

Sources: [pkg/services/transactions.go:31-40]()

---

## CRUD Operations and Validation

### Validation Rules

The service layer enforces strict validations to ensure financial data integrity and logical consistency. Validations are applied both at API input binding level and within service logic.

| Validation Rule | Location / Reference | Related Error |
|-----------------|----------------------|---------------|
| User ID validity check (must be >0) | `GetTotalTransactionCountByUid` [pkg/services/transactions.go:43-46]() | `ErrUserIdInvalid` [pkg/services/transactions.go:45]() |
| Transaction type correctness (`TransactionDbType` vs `TransactionType`) | `models.TransactionType.ToTransactionDbType()` [pkg/models/transaction.go:31-43]() | `ErrTransactionTypeInvalid` [pkg/models/transaction.go:41]() |
| Source and destination accounts must differ for transfers | Business logic in service methods | `ErrTransactionSourceAndDestinationIdCannotBeEqual` [pkg/errs/transaction.go:10]() |
| Tag count limit (max 10 tags per transaction) | `MaximumTagsCountOfTransaction` [pkg/models/transaction.go:16]() | `ErrTransactionHasTooManyTags` [pkg/errs/transaction.go:30]() |
| Picture count limit (max 10 pictures per transaction) | `MaximumPicturesCountOfTransaction` [pkg/models/transaction.go:17]() | `ErrTransactionHasTooManyPictures` [pkg/errs/transaction.go:31]() |
| Cannot add/modify transactions of hidden or parent accounts | Service and API validation | `ErrCannotAddTransactionToHiddenAccount`, etc. [pkg/errs/transaction.go:18-23]() |
| Picture file size constraints on upload | API handler checks | `ErrExceedMaxTransactionPictureFileSize` [pkg/errs/transaction_picture.go:13]() |
| Transfer amount sign restrictions | Service-side validation | `ErrTransferTransactionAmountCannotBeLessThanZero` [pkg/errs/transaction.go:37]() |

Detailed validation errors are enumerated in the transaction error package.

Sources: [pkg/services/transactions.go:43-51](), [pkg/models/transaction.go:16-17](), [pkg/models/transaction.go:31-43](), [pkg/errs/transaction.go:6-47](), [pkg/errs/transaction_picture.go:6-14]()

---

### Paginated Query Pattern

Transaction queries use cursor-based pagination anchored on `maxTransactionTime` to enable efficient loading of data in time descending order.
- Method `GetTransactionsByMaxTime` is the fundamental query primitive accepting filters and pagination parameters.
- Wrapper methods iterate backward through transaction timestamps, accumulating pages until the requested count or end is reached.
- This enables efficient incremental loading of large transaction sets without OFFSET.

Example call chain for loading transaction pages by max time:

```mermaid
graph TD
    API["TransactionListHandler"] -->|"maxTime, count"| Service["GetTransactionsByMaxTime"]
    Service --> Condition["Where('uid=? AND deleted=?', uid, false)"]
    Condition --> TimeFilter["And('transaction_time<=?', maxTransactionTime)"]
    TimeFilter --> Query["Xorm Query with Limit(count) & Order Desc"]
```

Sources: [pkg/services/transactions.go:53-104](), [pkg/api/transactions.go:117-181]()

---

## Statistics and Aggregation

The transaction service includes methods for aggregate financial statistics and account statement generation:
- **Total Count:** `GetTotalTransactionCountByUid` returns the number of transactions for a user excluding deleted records [pkg/services/transactions.go:43-51]().
- **Account Statements with balances:** `GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime` retrieves transactions and simultaneously computes opening balances, inflows, outflows, and running balances [pkg/services/transactions.go:107-176]().
- Balances are calculated precisely using `math/big.Int` to avoid overflow and floating-point issues [pkg/services/transactions.go:137-176]().

Transaction amounts affect balances based on the transaction type:

| TransactionDbType | Balance Operation |
|-------------------|-------------------|
| `ModifyBalance` | Add `RelatedAccountAmount` [pkg/services/transactions.go:146-147]() |
| `Income` | Add `Amount` [pkg/services/transactions.go:148-149]() |
| `Expense` | Subtract `Amount` [pkg/services/transactions.go:150-151]() |
| `TransferOut` | Subtract `Amount` [pkg/services/transactions.go:152-153]() |
| `TransferIn` | Add `Amount` [pkg/services/transactions.go:154-155]() |

Incorrect or unrecognized types raise errors during aggregation [pkg/services/transactions.go:156-159]().

Sources: [pkg/services/transactions.go:43-176](), [pkg/models/transaction.go:54-64]()

---

## Transaction Type Mapping

ezBookkeeping distinguishes between user-facing transaction types and internal DB representation types:

| User-Facing Type | Internal DB Types | Description |
|------------------|-------------------|-------------|
| `TRANSACTION_TYPE_MODIFY_BALANCE` | `TRANSACTION_DB_TYPE_MODIFY_BALANCE` [pkg/models/transaction.go:32-33]() | Direct balance adjustment. |
| `TRANSACTION_TYPE_INCOME` | `TRANSACTION_DB_TYPE_INCOME` [pkg/models/transaction.go:36-37]() | Positive inflow transaction. |
| `TRANSACTION_TYPE_EXPENSE` | `TRANSACTION_DB_TYPE_EXPENSE` [pkg/models/transaction.go:34-35]() | Expense transaction reducing balance. |
| `TRANSACTION_TYPE_TRANSFER` | `TRANSACTION_DB_TYPE_TRANSFER_OUT` and `TRANSFER_IN` [pkg/models/transaction.go:38-39](), [pkg/models/transaction.go:92-95]() | Dual entries for source and destination accounts. |

This mapping is implemented in `TransactionType.ToTransactionDbType()` and inversely in `TransactionDbType.ToTransactionType()` methods. Transfers are split into two opposite DB entries with types Transfer Out and Transfer In.

Sources: [pkg/models/transaction.go:19-99]()

---

## Error Handling

Errors are classified into transaction errors and transaction picture errors, each defined with semantic error codes and HTTP status mappings.

| Error Code | HTTP Status | Description | Location |
|------------|-------------|-------------|----------|
| `ErrTransactionIdInvalid` | 400 | Invalid transaction ID. | [pkg/errs/transaction.go:7]() |
| `ErrTransactionNotFound` | 400 | Transaction not found. | [pkg/errs/transaction.go:8]() |
| `ErrTransactionTypeInvalid` | 400 | Invalid transaction type. | [pkg/errs/transaction.go:9]() |
| `ErrTooMuchTransactionInOneSecond` | 400 | Rate limit exceeded for transactions. | [pkg/errs/transaction.go:14]() |
| `ErrTransactionPictureIdInvalid` | 400 | Invalid transaction picture ID. | [pkg/errs/transaction_picture.go:7]() |
| `ErrTransactionPictureNotFound` | 400 | Picture metadata not found. | [pkg/errs/transaction_picture.go:8]() |
| `ErrTransactionPictureNoExists` | 404 | Picture file missing. | [pkg/errs/transaction_picture.go:11]() |

The errors are created with descriptive messages and used consistently across the API and service layers.

Sources: [pkg/errs/transaction.go:6-47](), [pkg/errs/transaction_picture.go:6-14]()

---

# Summary

The Transaction Service Layer in ezBookkeeping implements critical business logic enforcing transaction correctness, executing atomic database transactions, coordinating with supporting services for accounts, categories, tags and pictures, and managing transaction identifiers via internal UUIDs. Its design supports complex financial operations (such as transfers and balance modifications), pagination of large dataset queries, and attachment management backed by flexible object storage solutions. Combined with rigorous validation and error handling, this layer ensures consistent and reliable financial data operations within the system.

Sources: [pkg/services/transactions.go:1-176](), [pkg/api/transactions.go:1-181](), [pkg/models/transaction.go:1-157](), [pkg/errs/transaction.go:1-47](), [pkg/errs/transaction_picture.go:1-14]()

---

# Page: Transaction Types and Structure

# Transaction Types and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/transactions.go](pkg/api/transactions.go)
- [pkg/errs/transaction.go](pkg/errs/transaction.go)
- [pkg/errs/transaction_picture.go](pkg/errs/transaction_picture.go)
- [pkg/models/transaction.go](pkg/models/transaction.go)
- [pkg/services/transactions.go](pkg/services/transactions.go)
- [pkg/utils/datetimes.go](pkg/utils/datetimes.go)
- [pkg/utils/datetimes_test.go](pkg/utils/datetimes_test.go)
- [src/lib/category.ts](src/lib/category.ts)
- [src/lib/transaction.ts](src/lib/transaction.ts)
- [src/models/transaction.ts](src/models/transaction.ts)
- [src/models/transaction_category.ts](src/models/transaction_category.ts)
- [src/models/transaction_picture_info.ts](src/models/transaction_picture_info.ts)
- [src/views/desktop/categories/list/dialogs/EditDialog.vue](src/views/desktop/categories/list/dialogs/EditDialog.vue)
- [src/views/desktop/categories/list/dialogs/PresetDialog.vue](src/views/desktop/categories/list/dialogs/PresetDialog.vue)
- [src/views/mobile/categories/EditPage.vue](src/views/mobile/categories/EditPage.vue)
- [src/views/mobile/categories/PresetPage.vue](src/views/mobile/categories/PresetPage.vue)
- [src/views/mobile/settings/AccountFilterSettingsPage.vue](src/views/mobile/settings/AccountFilterSettingsPage.vue)
- [src/views/mobile/settings/CategoryFilterSettingsPage.vue](src/views/mobile/settings/CategoryFilterSettingsPage.vue)
- [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue](src/views/mobile/settings/TransactionTagFilterSettingsPage.vue)
- [src/views/mobile/transactions/AmountFilterPage.vue](src/views/mobile/transactions/AmountFilterPage.vue)

</details>



This document describes the transaction data model in ezBookkeeping, focusing on the four user-facing transaction types: `Income`, `Expense`, `Transfer`, and `ModifyBalance`. It explains their mapping to database types, data structure, validation rules, and amount semantics. For operational details like CRUD and filtering, see related documentation sections [Transaction Service Layer (3.1.1)]() and [Transaction Filtering and Search (3.1.3)]().

---

## Overview

Transactions constitute the foundation for all financial recording in ezBookkeeping. The system defines four primary transaction types exposed to users — each representing a distinct accounting action. Internally, these map to five database transaction types to properly capture paired data structures (especially transfers).

Sources: [pkg/models/transaction.go:19-64]()

---

## Transaction Type Enumeration

### User-Facing Transaction Types (`TransactionType`)

ezBookkeeping exposes four transaction types for user interactions. These are defined in Go as `models.TransactionType` [pkg/models/transaction.go:19-28]():

| Enum Constant | Numeric Value | Description |
|---|---|---|
| `TRANSACTION_TYPE_MODIFY_BALANCE`| 1 | Adjust account balance (no income/expense) |
| `TRANSACTION_TYPE_INCOME` | 2 | Record money flowing into an account |
| `TRANSACTION_TYPE_EXPENSE` | 3 | Record money flowing out of an account |
| `TRANSACTION_TYPE_TRANSFER` | 4 | Move money between accounts (transfer) |

```mermaid
graph LR
  subgraph "pkg/models.TransactionType"
    UT_MB["models.TRANSACTION_TYPE_MODIFY_BALANCE_1"]
    UT_INC["models.TRANSACTION_TYPE_INCOME_2"]
    UT_EXP["models.TRANSACTION_TYPE_EXPENSE_3"]
    UT_TRF["models.TRANSACTION_TYPE_TRANSFER_4"]
  end
  
  subgraph "Business Purpose"
    P_MB[""Adjust account balance without income or expense""]
    P_INC[""Money inflow (Income)""]
    P_EXP[""Money outflow (Expense)""]
    P_TRF[""Money movement between accounts (Transfer)""]
  end
  
  UT_MB --> P_MB
  UT_INC --> P_INC
  UT_EXP --> P_EXP
  UT_TRF --> P_TRF
```

*Diagram: User-Facing Transaction Types and Mapping (Code Entity Space)*  
Sources: [pkg/models/transaction.go:19-28]()

### Frontend Transaction Types (`TransactionType` in TypeScript)

The frontend also defines a `TransactionType` enum in TypeScript [src/models/transaction.ts:7](), which mirrors the user-facing Go types.

```mermaid
graph LR
  subgraph "src/models/transaction.ts"
    TS_MB[""TransactionType.ModifyBalance (1)""]
    TS_INC[""TransactionType.Income (2)""]
    TS_EXP[""TransactionType.Expense (3)""]
    TS_TRF[""TransactionType.Transfer (4)""]
  end
  
  subgraph "User Interface Forms"
    UI_MB[""ModifyBalanceForm""]
    UI_INC[""IncomeForm""]
    UI_EXP[""ExpenseForm""]
    UI_TRF[""TransferForm""]
  end
  
  TS_MB --> UI_MB
  TS_INC --> UI_INC
  TS_EXP --> UI_EXP
  TS_TRF --> UI_TRF
```

*Diagram: Frontend Transaction Types and UI Forms*  
Sources: [src/models/transaction.ts:7]()

---

### Database Transaction Types (`TransactionDbType`)

For storage, transaction types have a more granular representation (`models.TransactionDbType`), especially for transfers which require two linked records [pkg/models/transaction.go:55-64]():

| Enum Constant | Numeric Value | Description |
|---|---|---|
| `TRANSACTION_DB_TYPE_MODIFY_BALANCE` | 1 | Balance modification transaction |
| `TRANSACTION_DB_TYPE_INCOME` | 2 | Income transaction |
| `TRANSACTION_DB_TYPE_EXPENSE` | 3 | Expense transaction |
| `TRANSACTION_DB_TYPE_TRANSFER_OUT` | 4 | Transfer debit in transfer |
| `TRANSACTION_DB_TYPE_TRANSFER_IN` | 5 | Transfer credit in paired transfer transaction|

User-facing transaction types convert to DB types via `ToTransactionDbType()` and back via `ToTransactionType()` [pkg/models/transaction.go:30-43](), [pkg/models/transaction.go:84-99]().

```mermaid
graph TB
  subgraph "pkg/models.TransactionType"
    UT_MB[""TRANSACTION_TYPE_MODIFY_BALANCE""]
    UT_INC[""TRANSACTION_TYPE_INCOME""]
    UT_EXP[""TRANSACTION_TYPE_EXPENSE""]
    UT_TRF[""TRANSACTION_TYPE_TRANSFER""]
  end

  subgraph "pkg/models.TransactionDbType"
    DB_MB[""TRANSACTION_DB_TYPE_MODIFY_BALANCE (1)""]
    DB_INC[""TRANSACTION_DB_TYPE_INCOME (2)""]
    DB_EXP[""TRANSACTION_DB_TYPE_EXPENSE (3)""]
    DB_TO[""TRANSACTION_DB_TYPE_TRANSFER_OUT (4)""]
    DB_TI[""TRANSACTION_DB_TYPE_TRANSFER_IN (5)""]
  end

  UT_MB -->|ToTransactionDbType| DB_MB
  UT_INC -->|ToTransactionDbType| DB_INC
  UT_EXP -->|ToTransactionDbType| DB_EXP
  UT_TRF -->|ToTransactionDbType| DB_TO
  UT_TRF -. "Service Layer creates paired" .-> DB_TI

  DB_MB -->|ToTransactionType| UT_MB
  DB_INC -->|ToTransactionType| UT_INC
  DB_EXP -->|ToTransactionType| UT_EXP
  DB_TO -->|ToTransactionType| UT_TRF
  DB_TI -->|ToTransactionType| UT_TRF
```

*Diagram: User and Database Transaction Type Conversion*  
Sources: [pkg/models/transaction.go:30-110]()

---

## Transaction Database Model and Structure

### Transaction Struct Overview

The core database structure is defined by the `models.Transaction` struct which includes fields covering identity, user association, type, timing, amounts, related transaction linkage, and metadata [pkg/models/transaction.go:127-149]().

| Field | Type | Details | Indexes / Notes |
|---|---|---|---|
| `TransactionId` | `int64` | Primary key, unique transaction ID | PK |
| `Uid` | `int64` | User ID owning the transaction | Multiple composite indexes |
| `Deleted` | `bool` | Soft delete flag | Indexed composite flags |
| `Type` | `TransactionDbType` | Database transaction type (1 to 5) | Indexed composite |
| `CategoryId` | `int64` | Transaction category ID | Indexed |
| `AccountId` | `int64` | Primary account involved | Indexed composite |
| `TransactionTime` | `int64` | Time sequence ID: (Unix seconds * 1000 + sequence) | Unique & indexed |
| `TimezoneUtcOffset` | `int16` | UTC offset in minutes | None |
| `Amount` | `int64` | Amount in smallest currency unit | None |
| `RelatedId` | `int64` | Linked transaction ID (for transfers) | None |
| `RelatedAccountId` | `int64` | Secondary account (for transfers) | None |
| `RelatedAccountAmount`| `int64` | Secondary account amount (for transfers) | None |
| `HideAmount` | `bool` | UI flag to hide amount display | None |
| `Comment` | `string` (255) | User comment | None |
| `GeoLongitude` | `float64` | Geolocation longitude | Indexed |
| `GeoLatitude` | `float64` | Geolocation latitude | Indexed |
| `CreatedIp` | `string` | IPv4/IPv6 address origin IP | None |
| `ScheduledCreated` | `bool` | True if created from scheduled transaction | None |
| `CreatedUnixTime` | `int64` | Transaction creation timestamp | None |
| `UpdatedUnixTime` | `int64` | Last updated timestamp | None |
| `DeletedUnixTime` | `int64` | Deletion timestamp | None |

Sources: [pkg/models/transaction.go:127-149]()

### Frontend Transaction Model

The frontend `src/models/transaction.ts` defines the `Transaction` class [src/models/transaction.ts:15-33]() which represents a transaction for display and interaction. It includes fields like `id`, `timeSequenceId`, `type`, `sourceAccountId`, `destinationAccountId`, `sourceAmount`, `destinationAmount`, `tagIds`, `comment`, and `editable`. It also includes properties for associated data like `pictures`, `geoLocation`, `category`, `sourceAccount`, `destinationAccount`, and `tags` which are populated for display purposes [src/models/transaction.ts:34-40]().

Sources: [src/models/transaction.ts:15-40]()

---

### Transaction Time Sequence ID

`TransactionTime` is a specialized field designed to uniquely order transactions at sub-second resolution:

```
TransactionTime = (UnixTimeInSeconds * 1000) + sequenceCounter
```

- `UnixTimeInSeconds` is the standard Unix time.
- `sequenceCounter` ranges 0–999, allowing up to 1000 transactions per second without collisions.

This ensures strict chronological ordering and uniqueness crucial for financial operation ordering and display [pkg/models/transaction.go:134](), [pkg/services/transactions.go:55]().

Sources: [pkg/models/transaction.go:134](), [pkg/services/transactions.go:55]()

---

## Related Transactions: Transfer Pairs

Transfer transactions are internally represented as two linked `Transaction` records for debit and credit accounts.

### Transfer Transaction Pair Structure

When a transfer transaction is created:
- The service layer generates two `models.Transaction` instances internally:
  - One with type `TRANSACTION_DB_TYPE_TRANSFER_OUT` (debit from source account).
  - One with type `TRANSACTION_DB_TYPE_TRANSFER_IN` (credit to destination account).
- Each transaction's `RelatedId` references the other's `TransactionId`.
- `RelatedAccountId` links to the paired account.
- Amounts may differ if currency exchange or adjustments are involved.

```mermaid
graph TB
  subgraph "api.TransactionsApi"
    TA_TCH[""TransactionCreateHandler""]
  end
  
  subgraph "models.Transaction Instances"
    TO[""Type: TRANSACTION_DB_TYPE_TRANSFER_OUT<br>AccountId: Source<br>Amount: SourceAmount<br>RelatedId: ID of TI<br>RelatedAccountId: Destination""]
    TI[""Type: TRANSACTION_DB_TYPE_TRANSFER_IN<br>AccountId: Destination<br>Amount: DestinationAmount<br>RelatedId: ID of TO<br>RelatedAccountId: Source""]
  end
  
  TA_TCH --> TO
  TA_TCH --> TI
  
  TO -.->|RelatedId points to| TI
  TI -.->|RelatedId points to| TO
```

*Diagram: Transfer Transaction Pair With Cross-Referencing*

Sources: [pkg/api/transactions.go:1-63](), [pkg/models/transaction.go:137-139]()

---

## Amount Semantics by Transaction Type

### Impact on Account Balances

The meaning of `Amount`, `RelatedAccountAmount`, and their effect on accounts varies by transaction type. When computing account balances or statements in `services.TransactionService`, the system behaves as follows [pkg/services/transactions.go:146-159]():

| Transaction DB Type | Effect on `AccountId` Balance | Effect on `RelatedAccountId` Balance |
|---|---|---|
| `MODIFY_BALANCE` (1) | Add `RelatedAccountAmount` | Not applicable |
| `INCOME` (2) | Add `Amount` | N/A |
| `EXPENSE` (3) | Subtract `Amount` | N/A |
| `TRANSFER_OUT` (4) | Subtract `Amount` | Paired `TRANSFER_IN` adds `RelatedAccountAmount` |
| `TRANSFER_IN` (5) | Add `Amount` | N/A (Handled via paired `TRANSFER_OUT`) |

Sources: [pkg/services/transactions.go:146-159]()

---

### Special Case: `MODIFY_BALANCE`

The `MODIFY_BALANCE` transaction type directly alters an account's balance without treating it as income or expense.

- `RelatedAccountAmount` carries the adjustment value.
- `Amount` is unused in normal balance calculations.
- Enforced to not set category or change account ID after creation due to business logic constraints.
- It is useful for balance corrections or initial balance setups [pkg/services/transactions.go:146-147](), [pkg/errs/transaction.go:15-17](), [pkg/errs/transaction.go:36]()

Sources: [pkg/services/transactions.go:146-147](), [pkg/errs/transaction.go:15-17](), [pkg/errs/transaction.go:36]()

---

## Validation and Constraints

### Balance Modification Transactions

`MODIFY_BALANCE` transactions are tightly constrained:
- Must not set `CategoryId` [pkg/errs/transaction.go:15]().
- Cannot change `AccountId` after creation [pkg/errs/transaction.go:16]().
- Cannot modify `TransactionTime` after creation [pkg/errs/transaction.go:36]().
- Cannot add if other transaction exists in the account [pkg/errs/transaction.go:17]().

Sources: [pkg/errs/transaction.go:15-17](), [pkg/errs/transaction.go:36]()

---

### Transfer Transaction Rules

When creating transfer transactions, these rules apply:
- `SourceAccountId` and `DestinationAccountId` cannot be equal [pkg/errs/transaction.go:10]().
- For accounts of the same currency, `SourceAmount` must equal `DestinationAmount` [pkg/errs/transaction.go:11]().
- Transfer amounts cannot be less than zero [pkg/errs/transaction.go:37]().
- Cannot move transactions between accounts with different currencies [pkg/errs/transaction.go:40]().

Sources: [pkg/errs/transaction.go:10-11](), [pkg/errs/transaction.go:37](), [pkg/errs/transaction.go:40]()

---

### Tags and Pictures Limits

To avoid excessive data footprint:
- Transactions can have up to 10 tags (`MaximumTagsCountOfTransaction`) [pkg/models/transaction.go:16]().
- Transactions can have up to 10 pictures (`MaximumPicturesCountOfTransaction`) [pkg/models/transaction.go:17]().
- The `TransactionPicturesApi` enforces limits on picture file size and type [pkg/errs/transaction_picture.go:12-13]().

Sources: [pkg/models/transaction.go:16-17](), [pkg/errs/transaction.go:23-24](), [pkg/errs/transaction_picture.go:12-13]()

---

### Amount Limits

All transaction amounts must lie within a strict range:
- Minimum: `-999,999,999,999,999` (`MinimumTransactionAmount`) [pkg/models/transaction.go:14]()
- Maximum: `999,999,999,999,999` (`MaximumTransactionAmount`) [pkg/models/transaction.go:15]()

Sources: [pkg/models/transaction.go:14-15]()

---

## Summary Diagram: Transaction Types to Structures and Validation

```mermaid
graph TB
  subgraph "api.TransactionsApi"
    A[""TransactionCreateHandler""]
  end

  subgraph "models.TransactionType"
    TMB[""TRANSACTION_TYPE_MODIFY_BALANCE""]
    TINC[""TRANSACTION_TYPE_INCOME""]
    TEXP[""TRANSACTION_TYPE_EXPENSE""]
    TTRF[""TRANSACTION_TYPE_TRANSFER""]
  end

  subgraph "models.Transaction Db Types"
    DB_MB[""TRANSACTION_DB_TYPE_MODIFY_BALANCE (1)""]
    DB_INC[""TRANSACTION_DB_TYPE_INCOME (2)""]
    DB_EXP[""TRANSACTION_DB_TYPE_EXPENSE (3)""]
    DB_TO[""TRANSACTION_DB_TYPE_TRANSFER_OUT (4)""]
    DB_TI[""TRANSACTION_DB_TYPE_TRANSFER_IN (5)""]
  end

  subgraph "Validation Rules & errs"
    V_BALANCE[""Balance Modifications Restrictions""]
    V_TRANSFER[""Transfer Validation Rules""]
    V_LIMITS[""Tag & Picture Limits, Amount Bounds""]
  end

  A -->|Creates| TMB
  A -->|Creates| TINC
  A -->|Creates| TEXP
  A -->|Creates| TTRF

  TMB -->|Maps To DB| DB_MB
  TINC -->|Maps To DB| DB_INC
  TEXP -->|Maps To DB| DB_EXP
  TTRF -->|Maps To DB| DB_TO & DB_TI

  DB_MB -->|Enforces| V_BALANCE
  DB_TO & DB_TI -->|Enforces| V_TRANSFER

  TMB & TINC & TEXP & TTRF -->|Enforces| V_LIMITS
```

*Diagram: End-to-End Transaction Types, Database Representation, and Validation*

Sources:  
- [pkg/models/transaction.go:14-149]()  
- [pkg/services/transactions.go:24-163]()  
- [pkg/api/transactions.go:1-63]()  
- [pkg/errs/transaction.go:5-50]()

---

# Page: Transaction Filtering and Search

# Transaction Filtering and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/TransactionTagSelectionBase.ts](src/components/base/TransactionTagSelectionBase.ts)
- [src/components/desktop/TransactionTagAutoComplete.vue](src/components/desktop/TransactionTagAutoComplete.vue)
- [src/stores/transaction.ts](src/stores/transaction.ts)
- [src/views/base/settings/AccountFilterSettingPageBase.ts](src/views/base/settings/AccountFilterSettingPageBase.ts)
- [src/views/base/settings/CategoryFilterSettingPageBase.ts](src/views/base/settings/CategoryFilterSettingPageBase.ts)
- [src/views/base/settings/TransactionTagFilterSettingPageBase.ts](src/views/base/settings/TransactionTagFilterSettingPageBase.ts)
- [src/views/base/transactions/TransactionEditPageBase.ts](src/views/base/transactions/TransactionEditPageBase.ts)
- [src/views/base/transactions/TransactionListPageBase.ts](src/views/base/transactions/TransactionListPageBase.ts)
- [src/views/desktop/transactions/ListPage.vue](src/views/desktop/transactions/ListPage.vue)
- [src/views/desktop/transactions/list/dialogs/EditDialog.vue](src/views/desktop/transactions/list/dialogs/EditDialog.vue)
- [src/views/mobile/settings/TextSizeSettingsPage.vue](src/views/mobile/settings/TextSizeSettingsPage.vue)
- [src/views/mobile/transactions/EditPage.vue](src/views/mobile/transactions/EditPage.vue)
- [src/views/mobile/transactions/ListPage.vue](src/views/mobile/transactions/ListPage.vue)

</details>



## Purpose and Scope

This document describes the comprehensive filtering and search system for transactions in ezBookkeeping. It covers the architecture, implementation, and capabilities of filtering transactions by date ranges, transaction types, categories, accounts, tags, amounts, and keywords. The system supports complex multi-criteria filtering with special operators for tag-based queries across both desktop and mobile platforms.

For information about transaction CRUD operations and validation, see [Transaction Service Layer (3.1.1)](). For transaction data models and types, see [Transaction Types and Structure (3.1.2)]().

Sources:
- [src/views/base/transactions/TransactionListPageBase.ts:81-101]()

---

## Filter Architecture Overview

The transaction filtering system follows a three-tier architecture with filter state management in Pinia stores (`src/stores/transaction.ts`), shared business logic in base composables, and platform-specific UI implementations.

### Filter Data Flow

Title: "TransactionFilterArchitectureAndDataFlow"

```mermaid
graph TB
    subgraph "NaturalLanguageSpace [UI Components]"
        DesktopUI["ListPage.vue"]
        MobileUI["ListPage.vue"]
        FilterDialogs["FilterDialogsOrSheets"]
    end
    
    subgraph "CodeEntitySpace [Logic & State]"
        SharedBase["useTransactionListPageBase"]
        FilterStore["useTransactionsStore"]
        FilterFields["transactionsFilter"]
    end
    
    subgraph "BackendCodeEntitySpace [API & Services]"
        Services["services.getTransactionList"]
        BackendAPI["/api/v1/transactions"]
        BackendHandler["TransactionListHandler"]
    end
    
    DesktopUI --> SharedBase
    MobileUI --> SharedBase
    SharedBase --> FilterStore
    FilterStore --> FilterFields
    
    FilterFields -.-> Services
    Services --> BackendAPI
    BackendAPI --> BackendHandler
```

The user interface components for filtering transactions appear prominently in the desktop `ListPage.vue` and mobile `ListPage.vue` views. These components utilize shared business logic from `useTransactionListPageBase` in `src/views/base/transactions/TransactionListPageBase.ts`, which binds the UI controls to the reactive filter state managed in the Pinia `useTransactionsStore` (`src/stores/transaction.ts`). The store maintains a `transactionsFilter` object holding all filtering criteria [src/stores/transaction.ts:66-90]().

When filters change, the store triggers the API call through `services.getTransactionList`, sending the filter parameters to the backend REST API at endpoint `/api/v1/transactions`. The backend handler `TransactionListHandler` in `pkg/api/transactions.go` interprets these parameters, querying the database and returning filtered lists [pkg/api/transactions.go:117-181]().

Sources:
- [src/views/base/transactions/TransactionListPageBase.ts:81-101]()
- [src/stores/transaction.ts:66-90]()
- [pkg/api/transactions.go:117-181]()

---

## Filter Parameters and Data Models

### Frontend Filter State Model

The transaction list filter parameters are defined in the `TransactionListFilter` interface and managed by the store (`src/stores/transaction.ts`) [src/stores/transaction.ts:66-90](), [src/stores/transaction.ts:121-132]().

| Parameter     | Type   | Description                                                               |
|---------------|---------|---------------------------------------------------------------------------|
| `dateType`    | number  | Predefined date range selector (e.g., this month, last month)             |
| `maxTime`     | number  | Unix timestamp upper bound for transaction time                           |
| `minTime`     | number  | Unix timestamp lower bound for transaction time                           |
| `type`        | number  | Transaction type filter (All, ModifyBalance, Income, Expense, Transfer)    |
| `categoryIds` | string  | Comma-separated list of transaction category ids                          |
| `accountIds`  | string  | Comma-separated list of account ids                                       |
| `tagFilter`   | string  | Complex tag filter string encoding tag filter conditions                   |
| `amountFilter`| string  | Filter expression for transaction amount (e.g., `>100`)                   |
| `keyword`     | string  | Search keyword for filtering by transaction description or comment        |
| `matchMode`   | number  | Keyword matching mode (default, fuzzy, strict, etc.)                      |

### Backend Query Processing

The backend receives these filter parameters via the HTTP request query strings. The core API handler `TransactionListHandler` in `pkg/api/transactions.go` parses and validates these, then passes them to `GetTransactionsByMaxTime` in the service layer (`pkg/services/transactions.go`) to build SQL queries safely [pkg/api/transactions.go:117-181]().

Title: "BackendQueryProcessingFlow"

```mermaid
graph LR
    subgraph "BackendCodeEntitySpace [API and Services]"
        API["TransactionListHandler"]
        Svc["GetTransactionsByMaxTime"]
        DB["XormSession"]
    end

    API -- "Calls" --> Svc
    Svc -- "Builds WHERE clause with filters" --> DB
```

Parameters such as date ranges, category filters, accounts, tags, and keyword criteria are translated into complex SQL WHERE clauses using the Xorm ORM, ensuring efficient and accurate filtering [pkg/services/transactions.go:535-715]().

Sources:
- [src/stores/transaction.ts:66-90]()
- [src/stores/transaction.ts:121-132]()
- [pkg/api/transactions.go:117-181]()
- [pkg/services/transactions.go:535-715]()

---

## Date Range Filtering

### Date Range Selection and Representation

The frontend provides common date ranges (Today, This Month, Last Month, Custom) encapsulated in the `dateType` field, along with explicit timestamps `minTime` and `maxTime` to cover custom date filtering.

The `DateRange` type and helper functions provide a mapping between UI labels and Unix timestamps [src/views/base/transactions/TransactionListPageBase.ts:117-121](). The `allDateRanges` computed property in `useTransactionListPageBase` generates available date ranges based on the `DateRangeScene.Normal` context [src/views/base/transactions/TransactionListPageBase.ts:117-121]().

### Backend Date Filtering Logic

The backend service method `GetTransactionsByMaxTime` processes date range filters by applying conditions on the transaction `time` field. If `maxTime` is omitted, the current system time is used [pkg/services/transactions.go:535-545]().

Sources:
- [src/views/base/transactions/TransactionListPageBase.ts:117-121]()
- [pkg/services/transactions.go:535-545]()

---

## Category and Account Filtering

### Multi-Selection Filtering

Category and account filters accept multiple selections, serialized as comma-separated strings of IDs in `categoryIds` and `accountIds`. The frontend supports hierarchical selection of categories and accounts, reflecting their tree structures.

### UI Components for Selection

| Platform | Component                          | Location                                      |
|----------|----------------------------------|-----------------------------------------------|
| Mobile   | CategoryFilterSettingsPage        | `src/views/mobile/settings/CategoryFilterSettingsPage.vue` |
| Mobile   | AccountFilterSettingsPage         | `src/views/mobile/settings/AccountFilterSettingsPage.vue`  |
| Base     | CategoryFilterSettingPageBase     | `src/views/base/settings/CategoryFilterSettingPageBase.ts` |
| Desktop  | CategoryFilterSettingsDialog      | `src/views/desktop/common/dialogs/CategoryFilterSettingsDialog.vue` |
| Desktop  | AccountFilterSettingsDialog       | `src/views/desktop/common/dialogs/AccountFilterSettingsDialog.vue` |

These components implement search and filtering with support for expansion/collapse of hierarchies, indeterminate checkbox states, and textual search within the lists.

### Hierarchical State Management

- For accounts, the UI determines checkbox states considering multi-level accounts and sub-accounts via `useAccountFilterSettingPageBase` (`src/views/base/settings/AccountFilterSettingPageBase.ts`), using functions like `isAccountOrSubAccountsAllChecked` and `isAccountOrSubAccountsHasButNotAllChecked` [src/views/mobile/settings/AccountFilterSettingsPage.vue:77-85](), [src/views/base/settings/AccountFilterSettingPageBase.ts:18-146]().
- For categories, the filter system considers category types and their subcategories via `useCategoryFilterSettingPageBase` (`src/views/base/settings/CategoryFilterSettingPageBase.ts`), using filtering utilities like `filterTransactionCategories` [src/views/mobile/settings/CategoryFilterSettingsPage.vue:90-98](), [src/lib/category.ts:139-198]().

### Backend Expansion

The backend expands selected parent category and account IDs to also include relevant child entities to ensure completeness in filtering [pkg/api/transactions.go:144-156]().

Sources:
- [src/views/mobile/settings/CategoryFilterSettingsPage.vue:1-112]()
- [src/views/mobile/settings/AccountFilterSettingsPage.vue:1-105]()
- [src/views/base/settings/CategoryFilterSettingPageBase.ts:20-175]()
- [src/views/base/settings/AccountFilterSettingPageBase.ts:18-146]()
- [src/lib/category.ts:139-198]()
- [pkg/api/transactions.go:144-156]()
- [src/views/desktop/common/dialogs/CategoryFilterSettingsDialog.vue:1-101]()

---

## Tag Filtering System

### Tag Filter Logic and Types

ezBookkeeping supports detailed tag filtering including inclusion and exclusion states with logical operators. The tag filter data is encoded in the `tagFilter` string, constructed from tag filter objects defined by `TransactionTagFilter` in the model.

The possible filtering modes include:

| Mode                   | Description                                             |
|------------------------|---------------------------------------------------------|
| `HasAny`               | Transaction has any tag of the provided list             |
| `HasAll`               | Transaction has all tags of the provided list             |
| `NotHasAny`            | Transaction has none of the provided tags                 |
| `NotHasAll`            | Transaction does not have all listed tags                  |

These are defined in `TransactionTagFilterType` (`pkg/models/transaction.go`) [pkg/models/transaction.go:116-124]().

### UI Tag Filter Management

The mobile tag filter settings page (`src/views/mobile/settings/TransactionTagFilterSettingsPage.vue`) allows users to select tags and toggle their inclusion/exclusion state per tag or group [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue:74-94](). The supporting base class `src/views/base/settings/TransactionTagFilterSettingPageBase.ts` organizes tag groups and tracks user selection states [src/views/base/settings/TransactionTagFilterSettingPageBase.ts:20-24](). The desktop equivalent is `src/views/desktop/common/dialogs/TransactionTagFilterSettingsDialog.vue` [src/views/desktop/common/dialogs/TransactionTagFilterSettingsDialog.vue:58-88]().

Title: "TagFilteringComponentRelationships"

```mermaid
graph LR
    subgraph "CodeEntitySpace [Tag Logic]"
        TagStore["useTransactionTagsStore"]
        TagFilterModel["TransactionTagFilter"]
        TagFilterUI_Mobile["TransactionTagFilterSettingsPage.vue"]
        TagFilterUI_Desktop["TransactionTagFilterSettingsDialog.vue"]
        TagFilterState["TransactionTagFilterState Enum"]
    end

    TagStore --> TagFilterUI_Mobile
    TagStore --> TagFilterUI_Desktop
    TagFilterUI_Mobile --> TagFilterState
    TagFilterUI_Desktop --> TagFilterState
    TagFilterState --> TagFilterModel
```

Sources:
- [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue:1-101]()
- [src/views/base/settings/TransactionTagFilterSettingPageBase.ts:17-105]()
- [pkg/models/transaction.go:116-124]()
- [src/views/desktop/common/dialogs/TransactionTagFilterSettingsDialog.vue:1-91]()

---

## Amount Filtering

### Amount Filter Logic and Types

The amount filtering system allows users to filter transactions based on their monetary value using various comparison operators. The `amountFilter` string encodes the filter type and the amount(s) to be used for comparison.

The `AmountFilterType` enum defines the available comparison types:

| Type           | Description                                     | Parameter Count |
|----------------|-------------------------------------------------|-----------------|
| `Equal`        | Amount is equal to a specific value             | 1               |
| `NotEqual`     | Amount is not equal to a specific value         | 1               |
| `GreaterThan`  | Amount is greater than a specific value         | 1               |
| `LessThan`     | Amount is less than a specific value            | 1               |
| `Between`      | Amount is between two values (inclusive)        | 2               |
| `NotBetween`   | Amount is not between two values (inclusive)    | 2               |

These types are defined in `src/core/numeral.ts`. The `getAmountFilterParameterCount` function determines how many amount parameters are expected for a given filter type [src/views/mobile/transactions/AmountFilterPage.vue:136-139]().

### UI Amount Filter Management

The `src/views/mobile/transactions/AmountFilterPage.vue` component provides the user interface for selecting an amount filter type and entering the corresponding amount values [src/views/mobile/transactions/AmountFilterPage.vue:1-62](). The component uses number-pad sheets for amount input and dynamically adjusts headers based on the selected filter type [src/views/mobile/transactions/AmountFilterPage.vue:114-134]().

Sources:
- [src/views/mobile/transactions/AmountFilterPage.vue:1-177]()
- [src/core/numeral.ts]()

---

## Keyword Search

### Frontend Keyword Handling

The keyword search supports filtering transactions by matching the description or comment field according to the keyword string. The `keyword` property in the filter state is maintained and updated by UI input elements in both desktop and mobile list pages [src/stores/transaction.ts:130](). The mobile `ListPage.vue` uses an `f7-searchbar` component for this purpose.

### Backend Keyword Processing

The backend service applies the keyword filter by constructing `LIKE` queries or other match conditions based on the `matchMode` (default or customized). In particular, in `GetTransactionsByMaxTime`, keyword matching applies a case-insensitive LIKE operation on the transaction comment field when a keyword is provided [pkg/services/transactions.go:656-681]().

Sources:
- [src/stores/transaction.ts:130]()
- [pkg/services/transactions.go:656-681]()

---

## Summary Table of Filter Attributes

| Filter Attribute    | Data Type      | Representation                                  | Platform UI Example                                                  |
|---------------------|----------------|------------------------------------------------|--------------------------------------------------------------------|
| Date Range          | number, number | `dateType`, `minTime`, `maxTime`                | Date range selectable UI in desktop and mobile list pages          |
| Transaction Type    | number         | Enum values 0-4 representing transaction types  | Dropdown/select for type in desktop `ListPage.vue`                 |
| Categories          | string         | Comma-separated category IDs                     | Filter dialogs for hierarchical category selection                  |
| Accounts            | string         | Comma-separated account IDs                       | Account filter dialogs with multi-account support                   |
| Tags                | string         | Encoded logical tag filter string                 | Tag filter UI with inclusion/exclusion toggles                      |
| Amount Filter       | string         | Text expression like `>100`                      | Advanced filter settings (amount range filter) [src/views/mobile/transactions/AmountFilterPage.vue:1-62]()                      |
| Keyword Search      | string         | Search input for description/comment             | Search bars in mobile and desktop UI |

Sources:
- [src/views/mobile/transactions/AmountFilterPage.vue:1-62]()

---

## Detailed Interaction and Filtering Flow Diagram

Title: "ComprehensiveEndToEndFilteringDataFlow"

```mermaid
graph TD
    UI_Desktop["ListPage.vue"] -->|binds to| BaseLogic["useTransactionListPageBase"]
    UI_Mobile["ListPage.vue"] -->|binds to| BaseLogic
    
    BaseLogic -->|updates| FilterStore["transactionsFilter"]
    
    FilterStore -->|onChange invokes| APIService["services.getTransactionList"]
    
    APIService -->|HTTP Request| BackendAPI["/api/v1/transactions"]
    BackendAPI -->|handles| BackendHandler["TransactionListHandler"]
    
    BackendHandler -->|queries| TransactionService["GetTransactionsByMaxTime"]
    TransactionService -->|applies filters to| DBQuery["Xorm DB Query Session"]
    
    BackendHandler -->|returns filtered data| APIService
    APIService -->|updates| FilterStore
    
    subgraph NaturalLanguageSpace [UI Component Layer]
      FilterDialogs["FilterDialogsOrSheets"]
      UI_Desktop
      UI_Mobile
      FilterDialogs --> FilterStore
    end
```

Sources:
- [src/views/base/transactions/TransactionListPageBase.ts:81-101]()
- [src/stores/transaction.ts:66-90]()
- [pkg/api/transactions.go:117-181]()
- [pkg/services/transactions.go:535-715]()

---

## Sources

- [src/stores/transaction.ts:66-90]()
- [src/stores/transaction.ts:121-132]()
- [pkg/api/transactions.go:117-181]()
- [pkg/services/transactions.go:535-715]()
- [src/views/mobile/settings/CategoryFilterSettingsPage.vue:1-112]()
- [src/views/mobile/settings/AccountFilterSettingsPage.vue:1-105]()
- [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue:1-101]()
- [src/views/base/settings/TransactionTagFilterSettingPageBase.ts:17-105]()
- [src/views/base/settings/CategoryFilterSettingPageBase.ts:20-175]()
- [src/views/base/settings/AccountFilterSettingPageBase.ts:18-146]()
- [src/lib/category.ts:139-198]()
- [pkg/models/transaction.go:116-124]()
- [src/views/mobile/transactions/AmountFilterPage.vue:1-177]()
- [src/core/numeral.ts]()
- [src/views/base/transactions/TransactionListPageBase.ts:117-121]()
- [src/views/desktop/common/dialogs/CategoryFilterSettingsDialog.vue:1-101]()

---

# Page: Transaction Import and Export

# Transaction Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/converters/alipay/alipay_transaction_data_csv_file_importer.go](pkg/converters/alipay/alipay_transaction_data_csv_file_importer.go)
- [pkg/converters/beancount/beancount_data.go](pkg/converters/beancount/beancount_data.go)
- [pkg/converters/beancount/beancount_data_reader.go](pkg/converters/beancount/beancount_data_reader.go)
- [pkg/converters/beancount/beancount_data_reader_test.go](pkg/converters/beancount/beancount_data_reader_test.go)
- [pkg/converters/beancount/beancount_data_test.go](pkg/converters/beancount/beancount_data_test.go)
- [pkg/converters/beancount/beancount_transaction_data_table.go](pkg/converters/beancount/beancount_transaction_data_table.go)
- [pkg/converters/camt/camt_data.go](pkg/converters/camt/camt_data.go)
- [pkg/converters/camt/camt_data_reader.go](pkg/converters/camt/camt_data_reader.go)
- [pkg/converters/converter/data_table_transaction_data_importer.go](pkg/converters/converter/data_table_transaction_data_importer.go)
- [pkg/converters/converter/transaction_data_converter.go](pkg/converters/converter/transaction_data_converter.go)
- [pkg/converters/default/default_transaction_data_plain_text_converter.go](pkg/converters/default/default_transaction_data_plain_text_converter.go)
- [pkg/converters/feidee/feidee_mymoney_app_transaction_data_csv_file_importer.go](pkg/converters/feidee/feidee_mymoney_app_transaction_data_csv_file_importer.go)
- [pkg/converters/feidee/feidee_mymoney_elecloud_transaction_data_xlsx_file_importer.go](pkg/converters/feidee/feidee_mymoney_elecloud_transaction_data_xlsx_file_importer.go)
- [pkg/converters/feidee/feidee_mymoney_web_transaction_data_xls_file_importer.go](pkg/converters/feidee/feidee_mymoney_web_transaction_data_xls_file_importer.go)
- [pkg/converters/fireflyIII/fireflyiii_transaction_data_csv_file_importer.go](pkg/converters/fireflyIII/fireflyiii_transaction_data_csv_file_importer.go)
- [pkg/converters/fireflyIII/fireflyiii_transaction_data_csv_file_importer_test.go](pkg/converters/fireflyIII/fireflyiii_transaction_data_csv_file_importer_test.go)
- [pkg/converters/fireflyIII/fireflyiii_transaction_data_row_parser.go](pkg/converters/fireflyIII/fireflyiii_transaction_data_row_parser.go)
- [pkg/converters/gnucash/gnucash_data.go](pkg/converters/gnucash/gnucash_data.go)
- [pkg/converters/gnucash/gnucash_data_reader.go](pkg/converters/gnucash/gnucash_data_reader.go)
- [pkg/converters/gnucash/gnucash_transaction_data_file_importer.go](pkg/converters/gnucash/gnucash_transaction_data_file_importer.go)
- [pkg/converters/gnucash/gnucash_transaction_data_file_importer_test.go](pkg/converters/gnucash/gnucash_transaction_data_file_importer_test.go)
- [pkg/converters/iif/iif_data.go](pkg/converters/iif/iif_data.go)
- [pkg/converters/iif/iif_data_reader.go](pkg/converters/iif/iif_data_reader.go)
- [pkg/converters/iif/iif_transaction_data_file_importer.go](pkg/converters/iif/iif_transaction_data_file_importer.go)
- [pkg/converters/iif/iif_transaction_data_file_importer_test.go](pkg/converters/iif/iif_transaction_data_file_importer_test.go)
- [pkg/converters/iif/iif_transaction_data_table.go](pkg/converters/iif/iif_transaction_data_table.go)
- [pkg/converters/ofx/ofx_data.go](pkg/converters/ofx/ofx_data.go)
- [pkg/converters/ofx/ofx_data_reader.go](pkg/converters/ofx/ofx_data_reader.go)
- [pkg/converters/ofx/ofx_data_reader_test.go](pkg/converters/ofx/ofx_data_reader_test.go)
- [pkg/converters/ofx/ofx_transaction_data_file_importer.go](pkg/converters/ofx/ofx_transaction_data_file_importer.go)
- [pkg/converters/ofx/ofx_transaction_data_file_importer_test.go](pkg/converters/ofx/ofx_transaction_data_file_importer_test.go)
- [pkg/converters/qif/qif_data.go](pkg/converters/qif/qif_data.go)
- [pkg/converters/qif/qif_data_reader.go](pkg/converters/qif/qif_data_reader.go)
- [pkg/converters/qif/qif_data_reader_test.go](pkg/converters/qif/qif_data_reader_test.go)
- [pkg/converters/qif/qif_transaction_data_file_importer_test.go](pkg/converters/qif/qif_transaction_data_file_importer_test.go)
- [pkg/converters/qif/qif_transaction_data_table.go](pkg/converters/qif/qif_transaction_data_table.go)
- [pkg/converters/sgml/sgml_decoder.go](pkg/converters/sgml/sgml_decoder.go)
- [pkg/converters/sgml/sgml_decoder_test.go](pkg/converters/sgml/sgml_decoder_test.go)
- [pkg/converters/transaction_data_converters.go](pkg/converters/transaction_data_converters.go)
- [pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer.go](pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer.go)
- [pkg/errs/converter.go](pkg/errs/converter.go)
- [pkg/utils/io.go](pkg/utils/io.go)
- [pkg/utils/numbers.go](pkg/utils/numbers.go)
- [pkg/utils/numbers_test.go](pkg/utils/numbers_test.go)
- [src/components/desktop/DataExportDialog.vue](src/components/desktop/DataExportDialog.vue)
- [src/components/desktop/OneColumnDialogLayout.vue](src/components/desktop/OneColumnDialogLayout.vue)
- [src/consts/import_transaction.ts](src/consts/import_transaction.ts)
- [src/core/import_transaction.ts](src/core/import_transaction.ts)
- [src/views/base/accounts/ReconciliationStatementPageBase.ts](src/views/base/accounts/ReconciliationStatementPageBase.ts)
- [src/views/base/explorer/ExplorerDataTablePageBase.ts](src/views/base/explorer/ExplorerDataTablePageBase.ts)
- [src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue](src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue)
- [src/views/desktop/common/dialogs/AccountFilterSettingsDialog.vue](src/views/desktop/common/dialogs/AccountFilterSettingsDialog.vue)
- [src/views/desktop/common/dialogs/CategoryFilterSettingsDialog.vue](src/views/desktop/common/dialogs/CategoryFilterSettingsDialog.vue)
- [src/views/desktop/common/dialogs/TransactionTagFilterSettingsDialog.vue](src/views/desktop/common/dialogs/TransactionTagFilterSettingsDialog.vue)
- [src/views/desktop/insights/dialogs/BatchDeleteDialog.vue](src/views/desktop/insights/dialogs/BatchDeleteDialog.vue)
- [src/views/desktop/insights/dialogs/TransactionListDialog.vue](src/views/desktop/insights/dialogs/TransactionListDialog.vue)
- [src/views/desktop/insights/tabs/ExplorerDataTableTab.vue](src/views/desktop/insights/tabs/ExplorerDataTableTab.vue)
- [src/views/desktop/insights/tabs/ExplorerEditableDataTableTab.vue](src/views/desktop/insights/tabs/ExplorerEditableDataTableTab.vue)
- [src/views/desktop/transactions/import/ImportDialog.vue](src/views/desktop/transactions/import/ImportDialog.vue)
- [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue](src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue)
- [src/views/desktop/transactions/import/tabs/ImportTransactionDefineColumnTab.vue](src/views/desktop/transactions/import/tabs/ImportTransactionDefineColumnTab.vue)
- [src/views/desktop/transactions/import/tabs/ImportTransactionExecuteCustomScriptTab.vue](src/views/desktop/transactions/import/tabs/ImportTransactionExecuteCustomScriptTab.vue)
- [src/views/desktop/users/TwoFactorAuthPage.vue](src/views/desktop/users/TwoFactorAuthPage.vue)
- [src/views/desktop/users/settings/dialogs/UserGenerateTokenDialog.vue](src/views/desktop/users/settings/dialogs/UserGenerateTokenDialog.vue)
- [src/views/mobile/accounts/ReconciliationStatementPage.vue](src/views/mobile/accounts/ReconciliationStatementPage.vue)

</details>



## Purpose and Scope

This page documents the transaction import and export functionality in ezBookkeeping. The system provides a robust pipeline for moving financial data between the application and external files. It supports multiple formats including standard CSV/TSV and specialized banking/accounting formats like OFX, QIF, IIF, GnuCash, Beancount, CAMT, MT940, Alipay, WeChat Pay, Feidee, Firefly III, and JD Finance. The architecture emphasizes strict validation to ensure data integrity, requiring that all accounts, categories, and tags referenced in import files exist or are mapped/created in the system before transactions are written.

Sources: [pkg/converters/transaction_data_converters.go:25-91]()

---

## Supported Formats and Importers

ezBookkeeping supports a wide array of data formats for both generic backup and third-party platform migration. The `GetTransactionDataImporter` function in `pkg/converters/transaction_data_converters.go` serves as the central factory for retrieving the appropriate converter instance based on the file type identifier.

| Format Type | File Extension | Import Type Identifier | Support Level |
|:---|:---|:---|:---|
| CSV (ezBookkeeping) | `.csv` | `ezbookkeeping_csv` | Full Import/Export |
| TSV (ezBookkeeping) | `.tsv` | `ezbookkeeping_tsv` | Full Import/Export |
| JSON (ezBookkeeping) | `.json` | `ezbookkeeping_json` | Import Only |
| OFX (Open Financial Exchange) | `.ofx` | `ofx`, `qfx` | Import Only (v1.x & v2.x) |
| QIF (Quicken Interchange) | `.qif` | `qif_ymd`, `qif_mdy`, `qif_dmy` | Import Only |
| IIF (Intuit Interchange Format) | `.iif` | `iif` | Import Only |
| GnuCash | `.gnucash` | `gnucash` | Import Only |
| Firefly III | `.csv` | `firefly_iii_csv` | Import Only |
| Beancount | `.beancount` | `beancount` | Import Only |
| CAMT (ISO 20022) | `.xml` | `camt052`, `camt053` | Import Only |
| MT940 | `.sta` | `mt940` | Import Only |
| Alipay (App/Web) | `.csv` | `alipay_app_csv`, `alipay_web_csv` | Import Only |
| WeChat Pay | `.xlsx`, `.csv` | `wechat_pay_app_xlsx`, `wechat_pay_app_csv` | Import Only |
| Feidee (Money) | `.csv`, `.xls`, `.xlsx` | `feidee_mymoney_csv`, `feidee_mymoney_xls`, `feidee_mymoney_elecloud_xlsx` | Import Only |
| JD Finance | `.csv` | `jdcom_finance_app_csv` | Import Only |
| AI Recognized | `.txt`, `.img` | `ai_txt`, `ai_image` | Import Only |

Sources: [pkg/converters/transaction_data_converters.go:25-91](), [pkg/converters/ofx/ofx_data_reader.go:24-30](), [pkg/converters/iif/iif_transaction_data_table.go:14-25]()

---

## Export Functionality and Pipeline

### Export Architecture

The export process retrieves transaction data and utilizes specialized converters to generate output files. The central function `GetTransactionDataExporter` returns an appropriate `TransactionDataExporter` interface implementation based on the requested file type [pkg/converters/transaction_data_converters.go:26-34]().

Title: "Export Pipeline Data Flow"
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        CLI["CLIExportCommand"]
        API_CSV["CSVExportAPIRoute"]
        API_TSV["TSVExportAPIRoute"]
    end
    
    subgraph CodeEntitySpace
        CLI_Export["UserDataCli.ExportTransaction"]
        API_Export["DataManagementsApi.getExportedFileContent"]
        GetExporter["converters.GetTransactionDataExporter"]
        ExporterInterface["converter.TransactionDataExporter"]
        DefaultCSV["_default.DefaultTransactionDataCSVFileConverter"]
        TransactionService["services.TransactionService.GetAllTransactions"]
    end
    
    CLI --> CLI_Export
    API_CSV --> API_Export
    API_TSV --> API_Export
    
    CLI_Export --> TransactionService
    API_Export --> TransactionService
    
    GetExporter --> DefaultCSV
    DefaultCSV -- "implements" --> ExporterInterface
```

Sources: [pkg/converters/transaction_data_converters.go:26-34](), [pkg/converters/default/default_transaction_data_plain_text_converter.go:14-20]()

### Export Process Details

1. **Format Selection:** The system currently supports exporting `csv` and `tsv` files via `GetTransactionDataExporter` [pkg/converters/transaction_data_converters.go:27-33]().
2. **Entity Serialization:** Transactions, accounts, categories, and tags are queried via `TransactionService` and mapped into formatted plaintext stream buffers.

Sources: [pkg/converters/transaction_data_converters.go:25-34](), [pkg/converters/default/default_transaction_data_plain_text_converter.go:1-20]()

---

## Import Functionality and Pipeline

### Import Architecture and Data Flow

The import pipeline converts input files into internal transaction models through a unified adapter pattern. Various file readers parse data into an intermediate `TransactionDataTable` abstraction for further validation and batch processing.

Title: "Import Data Flow Pipeline"
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        OFXParser["OFXReader"]
        IIFIterator["IIFRowIterator"]
        CSVImporter["CSVImporter"]
    end

    subgraph CodeEntitySpace
        OFX_R["ofx.ofxVersion1FileReader / ofx.ofxVersion2FileReader"]
        IIF_DT["iif.iifTransactionDataTable & iif.iifTransactionDataRowIterator"]
        CSV_B["csv.CreateNewCsvBasicDataTable"]
        T_DT["datatable.TransactionDataTable"]
        SimpleImp["converter.SimpleImporter"]
        BatchCreate["services.TransactionService.BatchCreateTransactions"]
    end

    OFXParser --> OFX_R
    IIFIterator --> IIF_DT
    CSVImporter --> CSV_B
    
    OFX_R --> T_DT
    IIF_DT --> T_DT
    CSV_B --> T_DT
    
    T_DT --> SimpleImp
    SimpleImp --> BatchCreate
```

Sources:
- OFX reader: [pkg/converters/ofx/ofx_data_reader.go:33-48]()
- IIF data table and iterator: [pkg/converters/iif/iif_transaction_data_table.go:44-62]()
- Import converter: [pkg/converters/converter/data_table_transaction_data_importer.go:44-55]()

### Specialized Parser and Importer Implementation Details

- **OFX (Open Financial Exchange):**
  - Version 1.x uses `sgml.Decoder` to parse SGML-structured headers (`OFXHEADER`, `DATA`) [pkg/converters/ofx/ofx_data_reader.go:52-81]().
  - Version 2.x uses `xml.Decoder` with charset reader mapping for XML-structured content [pkg/converters/ofx/ofx_data_reader.go:163-170]().
- **IIF (Intuit Interchange Format):**
  - Implements `iifTransactionDataRowIterator` to handle composite transaction rows and split rows [pkg/converters/iif/iif_transaction_data_table.go:57-62]().
  - Interprets `BEGINBALCHECK` transaction types as balance modifications (`ModifyBalance`) [pkg/converters/iif/iif_transaction_data_table.go:27-27]().
- **Alipay CSV:**
  - Uses `simplifiedchinese.GB18030` text decoding [pkg/converters/alipay/alipay_transaction_data_csv_file_importer.go:56-56]().
  - Maps terms ("收入", "支出", "不计收支") to `models.TransactionType` [pkg/converters/alipay/alipay_transaction_data_csv_file_importer.go:27-31]().
- **WeChat Pay CSV:**
  - Handles BOM overrides with UTF-8 encoding via `unicode.BOMOverride`.
- **Firefly III CSV:**
  - Maps standard Firefly columns (`date`, `type`, `category`, `source_name`, `amount`) via column name mappings.
- **Feidee MyMoney App CSV/XLS:**
  - Translates columns such as `日期`, `交易类型`, `账户`, and `金额`.

Sources:
- OFX: [pkg/converters/ofx/ofx_data_reader.go:52-102]()
- IIF: [pkg/converters/iif/iif_transaction_data_table.go:27-62]()
- Alipay: [pkg/converters/alipay/alipay_transaction_data_csv_file_importer.go:27-56]()
- Transaction converters overview: [pkg/converters/transaction_data_converters.go:25-91]()

---

## Frontend Import UI Pipeline and Column Mapping

The import UI is presented as a multi-step modal dialog (`src/views/desktop/transactions/import/ImportDialog.vue`).

- **Upload File Tab:** File selection and format configuration [src/views/desktop/transactions/import/ImportDialog.vue:10-47]().
- **Define Column Tab:** Implemented in `ImportTransactionDefineColumnTab.vue` to map file headers to system transaction fields, time formats, and transaction types via interactive menus [src/views/desktop/transactions/import/tabs/ImportTransactionDefineColumnTab.vue:18-100]().
- **Execute Custom Script Tab:** Provided for advanced custom parsing rules via sandboxed scripts executing inside a hidden `iframe` using `postMessage` signatures [src/views/desktop/transactions/import/tabs/ImportTransactionExecuteCustomScriptTab.vue:39-178]().
- **Check Data Tab:** Renders preview data with validation status, selection checkboxes, and inline correction mechanisms. This tab is implemented in `ImportTransactionCheckDataTab.vue` [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue:1-21](). It allows users to select valid or invalid items, invert selections, and edit individual transactions [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue:31-83]().

Sources:
- Import Dialog: [src/views/desktop/transactions/import/ImportDialog.vue:1-60]()
- Define Column Tab: [src/views/desktop/transactions/import/tabs/ImportTransactionDefineColumnTab.vue:18-100]()
- Custom Script Tab: [src/views/desktop/transactions/import/tabs/ImportTransactionExecuteCustomScriptTab.vue:39-178]()
- Check Data Tab: [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue:1-83]()

---

## Batch Validation, Correction, and Entity Resolution

If imported items contain missing or invalid categories, accounts, or tags, batch dialogs allow quick inline fixes before final submission:
- **BatchReplaceDialog.vue:** Replaces invalid entities using autocomplete and selection controls.
- **BatchCreateDialog.vue:** Allows inline creation of missing reference items.

Sources: [src/views/desktop/transactions/import/dialogs/BatchReplaceDialog.vue:1-82]()

---

## Reconciliation Statement Export

Reconciliation statements from account reconciliations can be exported to CSV, TSV, or SSV formats.
- Managed by `ReconciliationStatementDialog.vue` and shared logic in `ReconciliationStatementPageBase.ts` [src/views/base/accounts/ReconciliationStatementPageBase.ts:99-109](). The desktop UI component `ReconciliationStatementDialog.vue` provides buttons for exporting to CSV, TSV, and SSV [src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue:77-91](). The mobile UI component `ReconciliationStatementPage.vue` also offers export options through its action sheets [src/views/mobile/accounts/ReconciliationStatementPage.vue:1-16]().

Sources: [src/views/base/accounts/ReconciliationStatementPageBase.ts:99-109](), [src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue:77-91](), [src/views/mobile/accounts/ReconciliationStatementPage.vue:1-16]()

---

# Page: Transaction UI Components

# Transaction UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/stores/transaction.ts](src/stores/transaction.ts)
- [src/views/base/transactions/TransactionEditPageBase.ts](src/views/base/transactions/TransactionEditPageBase.ts)
- [src/views/base/transactions/TransactionListPageBase.ts](src/views/base/transactions/TransactionListPageBase.ts)
- [src/views/desktop/transactions/ListPage.vue](src/views/desktop/transactions/ListPage.vue)
- [src/views/desktop/transactions/import/dialogs/BatchCreateDialog.vue](src/views/desktop/transactions/import/dialogs/BatchCreateDialog.vue)
- [src/views/desktop/transactions/import/dialogs/BatchReplaceDialog.vue](src/views/desktop/transactions/import/dialogs/BatchReplaceDialog.vue)
- [src/views/desktop/transactions/list/dialogs/EditDialog.vue](src/views/desktop/transactions/list/dialogs/EditDialog.vue)
- [src/views/mobile/settings/TextSizeSettingsPage.vue](src/views/mobile/settings/TextSizeSettingsPage.vue)
- [src/views/mobile/transactions/EditPage.vue](src/views/mobile/transactions/EditPage.vue)
- [src/views/mobile/transactions/ListPage.vue](src/views/mobile/transactions/ListPage.vue)

</details>



This document describes the Vue 3 UI components used for displaying and editing transactions in ezBookkeeping. These components implement the transaction management user interface for both desktop (Vuetify) and mobile (Framework7) platforms, sharing core business logic through composition functions.

For backend transaction processing, see [Transaction Service Layer](3.1.1). For transaction filtering and search functionality, see [Transaction Filtering and Search](3.1.3). For transaction data models and stores, see [State Management with Pinia](2.4).

---

## Component Architecture Overview

The transaction UI follows a dual-platform architecture pattern where desktop and mobile components share business logic through composition functions while maintaining platform-specific rendering implementations.

Title: "Transaction UI Component Hierarchy"
```mermaid
graph TB
    subgraph "Desktop_Vuetify"
        DesktopList["ListPage.vue"] -->|UI| DesktopListComponent["src/views/desktop/transactions/ListPage.vue"]
        DesktopEdit["EditDialog.vue"] -->|UI| DesktopEditComponent["src/views/desktop/transactions/list/dialogs/EditDialog.vue"]
    end

    subgraph "Mobile_Framework7"
        MobileList["ListPage.vue"] -->|UI| MobileListComponent["src/views/mobile/transactions/ListPage.vue"]
        MobileEdit["EditPage.vue"] -->|UI| MobileEditComponent["src/views/mobile/transactions/EditPage.vue"]
    end

    subgraph "Shared_Composables"
        ListBase["useTransactionListPageBase"] -->|Composition Logic| ListBaseFile["src/views/base/transactions/TransactionListPageBase.ts"]
        EditBase["useTransactionEditPageBase"] -->|Composition Logic| EditBaseFile["src/views/base/transactions/TransactionEditPageBase.ts"]
    end

    subgraph "Pinia_Stores"
        TransactionStore["useTransactionsStore"] -->|State Management| TransactionStoreFile["src/stores/transaction.ts"]
        AccountStore["useAccountsStore"]
        CategoryStore["useTransactionCategoriesStore"]
        TagStore["useTransactionTagsStore"]
        ExchangeStore["useExchangeRatesStore"]
    end

    DesktopList --> ListBase
    MobileList --> ListBase
    DesktopEdit --> EditBase
    MobileEdit --> EditBase

    ListBase --> TransactionStore
    ListBase --> AccountStore
    ListBase --> CategoryStore

    EditBase --> TransactionStore
    EditBase --> AccountStore
    EditBase --> CategoryStore
    EditBase --> TagStore
    EditBase --> ExchangeStore
```
Sources: [src/views/desktop/transactions/ListPage.vue:1-50](), [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-82](), [src/views/mobile/transactions/EditPage.vue:1-100](), [src/views/mobile/transactions/ListPage.vue:1-70](), [src/views/base/transactions/TransactionEditPageBase.ts:76-94]()

---

## Transaction List Components

### Desktop List Page (`ListPage.vue`)

The desktop transaction list UI is implemented in `src/views/desktop/transactions/ListPage.vue` using Vuetify components. It provides comprehensive transaction browsing with filtering, pagination control, and different view modes including list, calendar, and gallery.

#### Key Features

| Feature | Description | Reference Location |
|---|---|---|
| Navigation Drawer | Filters for transaction type, dates, accounts | [src/views/desktop/transactions/ListPage.vue:4-48]() |
| Transaction Types | Select from All, Modify Balance, Income, Expense, Transfer | [src/views/desktop/transactions/ListPage.vue:15-29]() |
| Pagination Control | Select transactions per page | [src/views/desktop/transactions/ListPage.vue:31-40]() |
| Recent Date Filters | Quick links for recent month date ranges | [src/views/desktop/transactions/ListPage.vue:41-47]() |
| View Modes | Tabs for List, Calendar, and Gallery views | [src/views/desktop/transactions/ListPage.vue:51-60]() |
| AI Recognition | Buttons for AI Clipboard Text and Image Recognition | [src/views/desktop/transactions/ListPage.vue:60-71]() |
| Import/Export | Transaction data import and export menus | [src/views/desktop/transactions/ListPage.vue:80-113]() |
| Add Transaction | Add transactions via UI or templates | [src/views/desktop/transactions/ListPage.vue:56-79]() |

#### Component Structure

Title: "Desktop List Page Structure"
```mermaid
graph LR
    ListPage["src/views/desktop/transactions/ListPage.vue"] --> Nav["Navigation Drawer (Filters)"]
    ListPage --> Window["v-window (Main View Container)"]
    ListPage --> EditDialog["src/views/desktop/transactions/list/dialogs/EditDialog.vue"]
    
    Nav --> TypeFilter["Transaction Type Select (v-select)"]
    Nav --> PageSize["Transactions Per Page Select (v-select)"]
    Nav --> DateTabs["Recent Month Date Range Links (v-tabs)"]

    Window --> ListTab["v-window-item: List View"]
    Window --> CalendarTab["v-window-item: Calendar View"]
    CalendarTab --> CalendarComp["TransactionCalendar.vue"]
    Window --> GalleryTab["v-window-item: Gallery View"]
```
Sources: [src/views/desktop/transactions/ListPage.vue:1-104]()

---

### Mobile List Page (`ListPage.vue`)

The mobile transaction list UI is implemented in `src/views/mobile/transactions/ListPage.vue` using Framework7. It supports pull-to-refresh, infinite scroll for pagination, and uses bottom toolbar and popover menus for filtering.

#### UI Features and Differences to Desktop

| Aspect | Desktop | Mobile |
|---|---|---|
| Navigation | Left sidebar drawer | Bottom toolbar with popover menus |
| Filtering | Select dropdowns and tabs | Popover menus for date, category, account, and more |
| Pagination | Fixed page size | Infinite scrolling with preloader |
| Interaction | Click-based selection | Pull-to-refresh and touch-based infinite scroll |
| Calendar View | Calendar tab with detailed daily totals | Calendar view in list with segmented navigation |

Example key mobile UI usage:
- Header navbar with popover menus for page type and filter options [src/views/mobile/transactions/ListPage.vue:10-21]()
- Bottom toolbar allowing date navigation and filter popovers [src/views/mobile/transactions/ListPage.vue:51-70]()
- Transaction calendar with daily total amounts shown [src/views/mobile/transactions/ListPage.vue:72-82]()

Sources: [src/views/mobile/transactions/ListPage.vue:1-106]()

---

## Transaction Edit Components

### Desktop Edit Dialog (`EditDialog.vue`)

The desktop transaction editor is a modal dialog implemented with `v-dialog` in `src/views/desktop/transactions/list/dialogs/EditDialog.vue`. It supports editing all four transaction types: Expense, Income, Transfer, and Modify Balance.

#### Dialog Layout and Features

Title: "Desktop Edit Dialog Layout"
```mermaid
graph TB
    Dialog["src/views/desktop/transactions/list/dialogs/EditDialog.vue"]
    
    Dialog --> Header["Dialog Title and Toolbar"]
    Header --> Title["Dialog Title Slot"]
    Header --> AIButton["AI Clipboard/Image Recognition Buttons"]
    Header --> ActionMenu["More Actions Menu"]

    Dialog --> NavigationTabs["Transaction Type Tabs (Expense, Income, Transfer, Modify Balance)"]
    Dialog --> DetailTabs["Information Tabs (Basic Info, Map, Pictures)"]

    Dialog --> Content["Transaction Form Content"]
    Content --> AmountInput["AmountInput Component"]
    Content --> CategorySelect["TwoColumnSelect for Categories"]
    Content --> AccountSelect["TwoColumnSelect for Accounts"]
```
Sources: [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-89]()

Key actions like swapping accounts/amounts, hiding/showing amount, and toggling map location are managed inside the menu in the toolbar [src/views/desktop/transactions/list/dialogs/EditDialog.vue:25-66]().

---

### Mobile Edit Page (`EditPage.vue`)

The mobile transaction editor in `src/views/mobile/transactions/EditPage.vue` uses a full page layout with a top navbar and utilizes multiple bottom sheets for input fields, providing a native-like experience with Framework7.

#### Specialized Input Sheets and Components

| Input Field | Mobile Sheet/Component | File Path |
|---|---|---|
| Amount Input | `NumberPadSheet` | [src/views/mobile/transactions/EditPage.vue:76-81]() |
| Category / Account | `TwoColumnListItemSelectionSheet` | [src/components/mobile/TwoColumnListItemSelectionSheet.vue:1-73]() |
| Tags | `TransactionTagSelectionSheet` | [src/components/mobile/TransactionTagSelectionSheet.vue:1-96]() |
| Color Selection | `ColorSelectionSheet` | [src/components/mobile/ColorSelectionSheet.vue:1-35]() |

These sheets support searching, selecting, adding new tags, and display in a bottom-slide fashion for compact UX on mobile devices.

Multiple tabs allow transaction type selection, basic info editing, and additional info like map and pictures [src/views/mobile/transactions/EditPage.vue:12-27]().

Sources: [src/views/mobile/transactions/EditPage.vue:1-86]()

---

## Specialized Input Components

### Desktop Amount Input (`AmountInput.vue`)

The `AmountInput.vue` component provides a rich text field for entering transaction amounts with features:
- Supports localized numeral systems and decimal separators based on user locale.
- Includes a formula mode where the user can enter simple mathematical expressions evaluated to an amount.
- Enforces minimum and maximum transaction amount limits (`TRANSACTION_MIN_AMOUNT` and `TRANSACTION_MAX_AMOUNT`) [src/stores/transaction.ts:21-21]().
- Shows currency prepend and append labels dynamically.

Sources: [src/stores/transaction.ts:21-21]()

---

### Mobile Number Pad (`NumberPadSheet.vue`)

The `NumberPadSheet.vue` provides a customized numeric keypad as a bottom sheet for amount entry on mobile. Features:
- Buttons for digits 0 through 9, decimal separator, basic operators (+, −, ×).
- Supports paste action from clipboard via context menu.
- Supports arithmetic operations with internal calculation logic.
- Adapts to current currency's decimal support.
- Confirms input to propagate value back to parent components.

Title: "Mobile Number Input Logic"
```mermaid
sequenceDiagram
    participant User
    participant Pad["NumberPadSheet.vue"]
    participant Logic["Localization & Evaluation"]

    User->>Pad: "Tap digits/operators"
    Pad->>Logic: "Get localized digits & decimal separator"
    Logic-->>Pad: "Provide localized symbols"
    Pad->>Pad: "Evaluate formula when needed"
    User->>Pad: "Confirm input"
    Pad->>User: "Emit update:modelValue with parsed amount"
```
Sources: [src/views/mobile/transactions/EditPage.vue:76-81]()

---

## Shared Composition Logic

### `useTransactionEditPageBase()`

This composition function (in `src/views/base/transactions/TransactionEditPageBase.ts`) governs the shared business logic for transaction editing on both desktop and mobile platforms.

Key responsibilities:
- Manages reactive states: `loading`, `submitting`, `recognizing`, and `uploadingPicture` [src/views/base/transactions/TransactionEditPageBase.ts:105-109]().
- Holds the core `transaction` model and provides computed properties to access and manipulate it [src/views/base/transactions/TransactionEditPageBase.ts:113-142]().
- Provides utilities for dealing with geographic location data and map interactions [src/views/base/transactions/TransactionEditPageBase.ts:97-97]().
- Interfaces with Pinia stores for accounts, categories, tags, and exchange rates to supply UI data [src/views/base/transactions/TransactionEditPageBase.ts:89-95]().
- Supports AI-assisted recognition by integrating clipboard text and image recognition features [src/views/base/transactions/TransactionEditPageBase.ts:106-106]().

Sources: [src/views/base/transactions/TransactionEditPageBase.ts:77-142]()

---

### `useTransactionListPageBase()`

Located in `src/views/base/transactions/TransactionListPageBase.ts`, this composition function manages the transaction listing logic for desktop and mobile.

Responsibilities include:
- Handling current page type (list, calendar, gallery) via reactive state [src/views/base/transactions/TransactionListPageBase.ts:112-112]().
- Managing filters: date ranges, categories, accounts, tags, amount, and keyword [src/views/base/transactions/TransactionListPageBase.ts:113-116]().
- Providing computed properties to resolve available accounts, categories, and tags for filter UI [src/views/base/transactions/TransactionListPageBase.ts:128-148]().
- Supporting pagination logic and loading states [src/views/base/transactions/TransactionListPageBase.ts:113-113]().
- Exposing formatted localized strings for date ranges, amounts, and transaction types [src/views/base/transactions/TransactionListPageBase.ts:91-102]().
- Interfacing with the `useTransactionsStore` Pinia store for data retrieval and updates [src/views/base/transactions/TransactionListPageBase.ts:109-110]().

Title: "Transaction List State Flow to Code Entities"
```mermaid
flowchart TD
    subgraph "UI Code Entities"
        DesktopListPage["src/views/desktop/transactions/ListPage.vue"]
        MobileListPage["src/views/mobile/transactions/ListPage.vue"]
    end

    subgraph "Composition Layer"
        ListPageBase["useTransactionListPageBase() <br> src/views/base/transactions/TransactionListPageBase.ts"]
    end

    subgraph "Store Layer"
        TransactionsStore["useTransactionsStore() <br> src/stores/transaction.ts"]
    end

    subgraph "Backend API"
        ApiEndpoint["/api/transactions"]
    end

    DesktopListPage -->|calls filter/pagination| ListPageBase
    MobileListPage -->|calls filter/pagination| ListPageBase
    ListPageBase -->|updates transactionsFilter| TransactionsStore
    TransactionsStore -->|fetchTransactions()| ApiEndpoint
    ApiEndpoint -->|TransactionPageWrapper| TransactionsStore
    TransactionsStore -->|reactively binds data| ListPageBase
```
Sources: [src/views/base/transactions/TransactionListPageBase.ts:90-148](), [src/stores/transaction.ts:121-146]()

---

### Transaction Calendar Component (`TransactionCalendar.vue`)

The `TransactionCalendar.vue` component is a reusable Vue component that displays a calendar with daily transaction summaries. It is used in both desktop and mobile list pages, as well as in overview widgets.

#### Key Features
- **Daily Total Amounts**: Displays income and expense totals for each day.
- **Alternate Dates**: Can show alternate calendar dates if configured.
- **Customizable Display**: Options to show/hide amounts, income, expense, and alternate dates.
- **Read-only Mode**: Can be set to read-only, preventing date selection.
- **Dark Mode Support**: Adapts its appearance based on the dark mode setting.
- **Localization**: Weekday names and date formatting are localized based on user preferences.
- **Styling**: Desktop styles are defined in `src/styles/desktop/components/_transaction-calendar.scss` and mobile styles in `src/styles/mobile/components/_transaction-calendar.scss`.

Sources: [src/views/mobile/transactions/ListPage.vue:72-82]()

---

# Summary

The transaction UI components form a robust, flexible system enabling smooth management of transaction data on desktop and mobile devices. Utilizing Vue 3, Pinia stores, and platform-specific UI frameworks, ezBookkeeping achieves feature parity with optimized UX on both platforms. Shared composition functions enable centralized business logic with consistent behavior across the UI variants.

Key file references:

| Component/Logic | Path |
|---|---|
| Desktop Transaction List | [src/views/desktop/transactions/ListPage.vue:1-104]() |
| Mobile Transaction List | [src/views/mobile/transactions/ListPage.vue:1-106]() |
| Desktop Transaction Edit Dialog | [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-89]() |
| Mobile Transaction Edit Page | [src/views/mobile/transactions/EditPage.vue:1-86]() |
| Mobile Number Pad Input Component | [src/views/mobile/transactions/EditPage.vue:76-81]() |
| Shared Transaction List Logic | [src/views/base/transactions/TransactionListPageBase.ts:51-148]() |
| Shared Transaction Edit Logic | [src/views/base/transactions/TransactionEditPageBase.ts:76-141]() |
| Transaction Calendar Component | [src/components/common/TransactionCalendar.vue:1-140]() |

Sources: [src/views/desktop/transactions/ListPage.vue:1-104](), [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-89](), [src/views/mobile/transactions/ListPage.vue:1-106](), [src/views/mobile/transactions/EditPage.vue:1-86](), [src/views/base/transactions/TransactionListPageBase.ts:51-148](), [src/views/base/transactions/TransactionEditPageBase.ts:76-141]()

---

# Page: Transaction Pictures and AI Recognition

# Transaction Pictures and AI Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/llm/large_language_model_provider_container.go](pkg/llm/large_language_model_provider_container.go)
- [pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter.go](pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter.go)
- [pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter_test.go](pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter_test.go)
- [pkg/llm/provider/anthropic/anthropic_compatible_messages_api_provider.go](pkg/llm/provider/anthropic/anthropic_compatible_messages_api_provider.go)
- [pkg/llm/provider/anthropic/anthropic_messages_api_provider.go](pkg/llm/provider/anthropic/anthropic_messages_api_provider.go)
- [pkg/llm/provider/googleai/google_ai_large_language_model_adapter.go](pkg/llm/provider/googleai/google_ai_large_language_model_adapter.go)
- [pkg/llm/provider/googleai/google_ai_large_language_model_adapter_test.go](pkg/llm/provider/googleai/google_ai_large_language_model_adapter_test.go)
- [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go](pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go)
- [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter_test.go](pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter_test.go)
- [pkg/llm/provider/ollama/ollama_large_language_model_adapter.go](pkg/llm/provider/ollama/ollama_large_language_model_adapter.go)
- [pkg/llm/provider/ollama/ollama_large_language_model_adapter_test.go](pkg/llm/provider/ollama/ollama_large_language_model_adapter_test.go)
- [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go](pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go)
- [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter_test.go](pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter_test.go)
- [pkg/llm/provider/openai/openai_compatible_chat_completions_api_provider.go](pkg/llm/provider/openai/openai_compatible_chat_completions_api_provider.go)
- [pkg/llm/provider/openai/openrouter_chat_completions_api_provider.go](pkg/llm/provider/openai/openrouter_chat_completions_api_provider.go)
- [src/components/desktop/CodeEditor.vue](src/components/desktop/CodeEditor.vue)
- [src/components/desktop/JsonExportDialog.vue](src/components/desktop/JsonExportDialog.vue)
- [src/components/desktop/JsonImportDialog.vue](src/components/desktop/JsonImportDialog.vue)
- [src/components/desktop/RenameDialog.vue](src/components/desktop/RenameDialog.vue)
- [src/components/mobile/AIImageRecognitionSheet.vue](src/components/mobile/AIImageRecognitionSheet.vue)
- [src/components/mobile/AITextRecognitionSheet.vue](src/components/mobile/AITextRecognitionSheet.vue)
- [src/views/desktop/accounts/list/dialogs/MoveAllTransactionsDialog.vue](src/views/desktop/accounts/list/dialogs/MoveAllTransactionsDialog.vue)
- [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue](src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue)
- [templates/prompt/batch_receipt_image_recognition.tmpl](templates/prompt/batch_receipt_image_recognition.tmpl)
- [templates/prompt/batch_transaction_text_recognition.tmpl](templates/prompt/batch_transaction_text_recognition.tmpl)
- [templates/prompt/receipt_image_recognition.tmpl](templates/prompt/receipt_image_recognition.tmpl)
- [templates/prompt/transaction_text_recognition.tmpl](templates/prompt/transaction_text_recognition.tmpl)

</details>



## Purpose and Scope

This document describes the transaction picture attachment system and the AI-powered recognition features in ezBookkeeping. The system allows users to attach visual documentation (receipts, invoices, or vouchers) to transactions for record-keeping. Furthermore, it leverages Large Language Models (LLMs) to automatically extract transaction details from both receipt images and unstructured transaction text (e.g., payment SMS or notifications), mapping them to the user's existing financial structure including accounts, categories, and tags.

Sources: [pkg/api/large_language_models.go:45-48](), [pkg/api/large_language_models.go:151-154]()

---

## Feature Configuration

### Transaction Pictures Configuration

The transaction pictures feature is controlled by parameters in the application settings and utilizes the object storage subsystem. The main config keys include:

| Configuration Key | Type | Default | Description |
|---|---|---|---|
| `EnableTransactionPictures` | boolean | `true` | Enables or disables the transaction pictures feature |
| `MaxTransactionPictureFileSize` | integer | `10485760` (10MB) | Maximum allowed file size for uploaded pictures |

These configurations are defined and used in the API and service layers managing transaction pictures.

Sources: [pkg/api/transaction_pictures.go:61-64](), [pkg/services/transaction_pictures.go:20-38]()

### AI Recognition Configuration

AI-powered recognition for both text and images requires configuring an LLM provider. The system supports multiple LLM providers such as OpenAI, Anthropic, Google AI, Ollama, LMStudio, and compatible providers, which are initialized based on the server configuration.

Key configuration entries for AI recognition:

| Configuration Key | Type | Description |
|---|---|---|
| `TransactionFromAITextRecognition` | boolean | Enables AI transcription from transaction text |
| `TransactionFromAIImageRecognition` | boolean | Enables AI transcription from receipt images |
| `TextRecognitionLLMConfig` | struct | Configuration specifying LLM provider for text recognition |
| `ReceiptImageRecognitionLLMConfig` | struct | Configuration specifying LLM provider for image recognition |

The container `LargeLanguageModelProviderContainer` handles provider initialization and response management based on the configured LLM [pkg/llm/large_language_model_provider_container.go:16-21]().

Sources: [pkg/api/large_language_models.go:46-48](), [pkg/llm/large_language_model_provider_container.go:16-92]()

---

## Storage Architecture

Transaction pictures are stored using the unified object storage interface of ezBookkeeping, which supports various backend implementations (local filesystem, MinIO, WebDAV, etc.) transparently. The `StorageContainer` abstracts these details.

### Transaction Picture Storage Flow

- Users upload transaction pictures through REST API multipart file uploads (`TransactionPicturesApi.TransactionPictureUploadHandler`) [pkg/api/transaction_pictures.go:39-40]().
- The service generates a unique UUID for the picture (`TransactionPictureService.UploadPicture`) and persists the file in the configured object storage backend (`StorageContainer.SaveTransactionPicture`) [pkg/services/transaction_pictures.go:201-215]().
- Metadata about the picture, including transaction ID and file info, is stored in the database (`models.TransactionPictureInfo`) [pkg/models/transaction_picture_info.go:6-16]().
- Retrieval and deletion operations read or delete files from the storage backend accordingly via `TransactionPictureService` [pkg/services/transaction_pictures.go:153-198]().

### Storage and AI Interaction Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MobileUI["AIImageRecognitionSheet.vue"]
        DesktopUI["AIImageRecognitionDialog.vue"]
        EBKTools["ebktools shell scripts"]
    end

    subgraph "CodeEntitySpace"
        UploadAPI["TransactionPicturesApi.TransactionPictureUploadHandler"]
        PictureService["TransactionPictureService"]
        StorageContainer["StorageContainer"]
        LLMAPI["LargeLanguageModelsApi.RecognizeReceiptImageHandler"]
        LLMTextAPI["LargeLanguageModelsApi.RecognizeTransactionTextHandler"]
    end
    
    subgraph "PersistenceSpace"
        DB["User Transaction Database Xorm Models"]
        LocalStorage["LocalFileSystemObjectStorage"]
        CloudStorage["MinIO / WebDAV ObjectStorage"]
    end
    
    MobileUI -->|"POST /api/v1/pictures/upload.json"| UploadAPI
    DesktopUI -->|"POST /api/v1/pictures/upload.json"| UploadAPI
    UploadAPI -->|"UploadPicture()"| PictureService
    PictureService -->|"SaveTransactionPicture()"| StorageContainer
    StorageContainer --> LocalStorage
    StorageContainer --> CloudStorage
    PictureService -->|"Insert metadata record"| DB
    
    MobileUI -->|"POST /api/v1/llm/recognition/receipt.json"| LLMAPI
    DesktopUI -->|"POST /api/v1/llm/recognition/receipt.json"| LLMAPI
    DesktopUI -->|"POST /api/v1/llm/recognition/text.json"| LLMTextAPI
    EBKTools -->|"API Request to LLM Text Recognition"| LLMTextAPI
```

**Diagram: Transaction Picture and AI Recognition Data Flow**  
Sources: [src/components/mobile/AIImageRecognitionSheet.vue:133-142](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:167-176](), [pkg/api/large_language_models.go:45-148](), [pkg/api/large_language_models.go:151-240]()

---

## AI-Powered Recognition Logic

### Recognition Workflow

The AI recognition system integrates the frontend UI, Pinia store, backend API, prompt templating, and the LLM invocation pipeline as follows:

```mermaid
sequenceDiagram
    participant UI as "AIImageRecognitionSheet.vue / AIImageRecognitionDialog.vue"
    participant Store as "useTransactionsStore Pinia"
    participant API as "LargeLanguageModelsApi"
    participant Service as "TransactionCategoryService / AccountService"
    participant LLMProvider as "LargeLanguageModelProviderContainer"

    UI->>UI: "Compress image compressJpgImageByQuality"
    UI->>Store: "recognizeReceiptImage(imageFile)"
    Store->>API: "POST /api/v1/llm/recognition/receipt.json"
    API->>Service: "getUserEssentialData accounts, categories, tags"
    API->>LLMProvider: "GetJsonResponseByReceiptImageRecognitionModel()"
    LLMProvider-->>API: "LLM Textual Response"
    API-->>UI: "LLM returns RecognizedTransactionResponse JSON"
```

**Diagram: AI Recognition Sequence**  
Sources: [src/components/mobile/AIImageRecognitionSheet.vue:81-96](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:100-116](), [pkg/api/large_language_models.go:45-240](), [pkg/llm/large_language_model_provider_container.go:85-92]()

### Implementation Details

1. **Frontend Image Processing**

   Both mobile (`AIImageRecognitionSheet.vue`) and desktop (`AIImageRecognitionDialog.vue`) UIs perform client-side compression of receipt images to optimize upload size and processing efficiency [src/components/mobile/AIImageRecognitionSheet.vue:86-90](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:105-108](). They use the function `compressJpgImageByQuality` with `ImageUploadQualityType.HD720P` (1280x720) to convert images before sending.

   - This ensures efficient bandwidth usage without sacrificing critical image detail for recognition.
   - The compressed image is wrapped into a file of known MIME type for upload via `KnownFileType.JPG.createFileFromBlob` [src/components/mobile/AIImageRecognitionSheet.vue:87](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:106]().

   Sources: [src/components/mobile/AIImageRecognitionSheet.vue:81-96](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:100-116]()

2. **Contextual Prompt Construction in Backend**

   The backend API (`LargeLanguageModelsApi`) gathers the current user's financial data necessary to contextualize the recognition:

   - Retrieves all account names, categories (income, expense, transfer), and tags for the user via underlying services.
   - Injects these sets as explicit enumerations in the system prompt template (`templates/prompt/receipt_image_recognition.tmpl`, `templates/prompt/transaction_text_recognition.tmpl`, `templates/prompt/batch_transaction_text_recognition.tmpl`, `templates/prompt/batch_receipt_image_recognition.tmpl`).
   - Instructs the LLM to respect the user's existing financial structure, easing category/account disambiguation for the AI.

   Sources: [templates/prompt/receipt_image_recognition.tmpl:1-48](), [templates/prompt/transaction_text_recognition.tmpl:1-48](), [templates/prompt/batch_transaction_text_recognition.tmpl:1-55]()

3. **LLM Interaction for Recognition**

   The backend sends the prepared system prompt and user input (image for receipt recognition or text for transaction text recognition) to the configured LLM provider, via the unified LLM provider container `llm.Container` [pkg/llm/large_language_model_provider_container.go:23-26]().

   - The `llm.Container` initializes the appropriate LLM provider (e.g., OpenAI, Anthropic, Google AI, Ollama, LMStudio) based on `settings.LLMConfig` [pkg/llm/large_language_model_provider_container.go:59-83]().
   - Each provider adapter (`LMStudioLargeLanguageModelAdapter`, `CommonOpenAIChatCompletionsAPILargeLanguageModelAdapter`, `CommonAnthropicMessagesAPILargeLanguageModelAdapter`, `GoogleAILargeLanguageModelAdapter`, `OllamaLargeLanguageModelAdapter`) builds the specific JSON request body for its respective LLM API, including encoding image data as base64 if necessary [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go:110-153](), [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go:114-131](), [pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter_test.go:1-80]().
   - The system expects the LLM to produce structured JSON consistent with defined schemas.
   - Supports both single transaction recognition and batch recognition.

   Sources: [pkg/api/large_language_models.go:45-148](), [pkg/llm/large_language_model_provider_container.go:59-83](), [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go:110-153](), [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go:114-131]()

4. **Safety and User Consent**

   - Users are informed in the UI that uploading images involves sending personal data to a third-party AI model (LLM), which may entail privacy risks [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:28](), [src/components/mobile/AIImageRecognitionSheet.vue:24]().
   - The prompt strictly instructs the LLM to omit any uncertain fields and to return an empty JSON if no meaningful transaction data is identified [templates/prompt/receipt_image_recognition.tmpl:24-29]().
   - Feature flags and user feature restrictions can disable AI recognition functionalities.

   Sources: [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:27-28](), [src/components/mobile/AIImageRecognitionSheet.vue:24](), [templates/prompt/receipt_image_recognition.tmpl:24-29]()

---

## Data Model and API Reference

### Recognized Transaction Models

- `RecognizedTransactionResult` — Represents the parsed transaction data extracted from LLM JSON responses, including fields such as type, time, amount, account, category, tags, description, and transfer destination fields.
- `TransactionTextRecognitionRequest` — Request body for AI text recognition API, containing raw input text from the user.
- `RecognizedTransactionResponse` — Response model with recognized transaction information, including mapped internal account/category IDs.

Sources: [src/models/large_language_model.ts:1-11]()

### API Handlers for AI Recognition and Pictures

| Handler Name | Description | API Endpoint |
|---|---|---|
| `RecognizeTransactionTextHandler` | Processes free-form text to extract transaction data using LLM | `POST /api/v1/llm/recognition/text.json` |
| `RecognizeReceiptImageHandler` | Processes receipt images using LLM to extract transaction data | `POST /api/v1/llm/recognition/receipt.json` |
| `TransactionPictureUploadHandler` | Handles user upload of transaction pictures and persists them | `POST /api/v1/pictures/upload.json` |

Sources: [pkg/api/large_language_models.go:45-48](), [pkg/api/large_language_models.go:151-154]()

---

## Transaction Picture Service Logic

The `TransactionPictureService` manages the persistence and lifecycle of transaction picture attachments [pkg/services/transaction_pictures.go:19-24]().

- **Upload Workflow:**
  - Generate a new UUID for the picture (`TransactionPictureService.UploadPicture`) [pkg/services/transaction_pictures.go:201-215]().
  - Save the file to object storage via the `StorageContainer`.
  - Insert metadata into the database (`models.TransactionPictureInfo`) [pkg/models/transaction_picture_info.go:6-16]().
- **Retrieval Workflow:**
  - Query metadata from database via `TransactionPictureService.GetPictureInfoByPictureId` [pkg/services/transaction_pictures.go:53-71]().
  - Read the file content from the corresponding storage backend via `TransactionPictureService.GetPictureByPictureId` [pkg/services/transaction_pictures.go:153-198]().
- **Deletion Workflow:**
  - Mark picture records as deleted in the database.
  - Delete the physical files from storage via `StorageContainer.DeleteTransactionPicture`.

This service abstracts the persistence mechanism to support various storage backends configured for the environment.

Sources: [pkg/services/transaction_pictures.go:20-38](), [pkg/services/transaction_pictures.go:153-198](), [pkg/services/transaction_pictures.go:201-215]()

---

# Summary

The transaction pictures and AI recognition system in ezBookkeeping provides users with advanced visual and text-based input capabilities for transaction entry. By integrating with configurable LLM providers, the system leverages AI to convert images and texts into structured financial data matching the user's personalized accounts, categories, and tags. This synergy improves transaction entry efficiency while maintaining a flexible storage backend for picture attachments.

Sources:  
[pkg/api/large_language_models.go:45-148](), [pkg/api/large_language_models.go:151-240](), [src/views/desktop/transactions/list/dialogs/AIImageRecognitionDialog.vue:1-167](), [src/components/mobile/AIImageRecognitionSheet.vue:1-157](), [pkg/services/transaction_pictures.go:1-215](), [pkg/llm/large_language_model_provider_container.go:1-92](), [src/models/large_language_model.ts:1-11](), [templates/prompt/receipt_image_recognition.tmpl:1-48](), [templates/prompt/transaction_text_recognition.tmpl:1-48](), [templates/prompt/batch_transaction_text_recognition.tmpl:1-55](), [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go:110-153](), [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go:114-131]()

---

# Page: Transaction Templates

# Transaction Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/transaction_templates.go](pkg/api/transaction_templates.go)
- [pkg/errs/transaction_template.go](pkg/errs/transaction_template.go)
- [pkg/models/transaction_template.go](pkg/models/transaction_template.go)
- [pkg/services/transaction_templates.go](pkg/services/transaction_templates.go)
- [pkg/services/transactions_test.go](pkg/services/transactions_test.go)
- [src/components/base/ScheduleFrequencySelectionBase.ts](src/components/base/ScheduleFrequencySelectionBase.ts)
- [src/components/desktop/ScheduleFrequencySelect.vue](src/components/desktop/ScheduleFrequencySelect.vue)
- [src/components/desktop/TwoColumnSelect.vue](src/components/desktop/TwoColumnSelect.vue)
- [src/components/mobile/ScheduleFrequencySheet.vue](src/components/mobile/ScheduleFrequencySheet.vue)
- [src/lib/ui/desktop.ts](src/lib/ui/desktop.ts)
- [src/models/transaction_template.ts](src/models/transaction_template.ts)

</details>



## Purpose and Overview

Transaction Templates provide a system for storing reusable transaction configurations that enable quick entry or automated creation of recurring transactions in ezBookkeeping. This feature is designed to reduce manual data entry for users who frequently record the same types of transactions, such as monthly rent, utility bills, or daily expenses.

There are two primary use cases for transaction templates managed by `TransactionTemplatesApi`:
1. **Manual Quick Entry**: Users create templates for commonly used transactions and add new transactions based on these templates with minimal input.
2. **Scheduled Automated Creation**: Templates can be configured to automatically generate transactions at specified frequencies (daily, weekly, monthly, yearly, or every N days) to automate recurring payments or receipts.

Sources: [pkg/api/transaction_templates.go:21-40](), [pkg/services/transaction_templates.go:15-31](), [src/components/desktop/ScheduleFrequencySelect.vue:88-98](), [src/components/mobile/ScheduleFrequencySheet.vue:95-106]()

---

## Template Types

Transaction templates are distinguished by their functional purpose using the enum `TransactionTemplateType`:

| Template Type | Backend Constant                   | Purpose                | Behavior                               |
|---------------|-----------------------------------|------------------------|--------------------------------------|
| 1             | `TRANSACTION_TEMPLATE_TYPE_NORMAL` | Quick Entry Templates   | Manual templates for on-demand use.  |
| 2             | `TRANSACTION_TEMPLATE_TYPE_SCHEDULE`| Scheduled Templates    | Automatically execute transactions   |

In the backend Go code, these types are defined as constants [pkg/models/transaction_template.go:14-17]() and assigned in the API handler logic [pkg/api/transaction_templates.go:53-56](). The frontend uses analogous constants to control UI behavior and template selection [src/models/transaction_template.ts:7-16]().

Sources: [pkg/api/transaction_templates.go:53-56](), [pkg/models/transaction_template.go:14-17](), [src/models/transaction_template.ts:7-16]()

---

## Template Data Model

### Core Template Structure

Transaction templates extend standard transaction fields with scheduling metadata, display ordering, and visibility attributes.

Title: "Transaction Template Class Relationships"

```mermaid
classDiagram
    class Transaction {
        +string id
        +int type
        +string categoryId
        +string sourceAccountId
        +string destinationAccountId
        +int64 sourceAmount
        +int64 destinationAmount
        +bool hideAmount
        +string[] tagIds
        +string comment
    }

    class TransactionTemplate {
        +int templateType
        +string name
        +int scheduledFrequencyType
        +string scheduledFrequency
        +TextualYearMonthDay scheduledStartDate
        +TextualYearMonthDay scheduledEndDate
        +int scheduledAt
        +int16 scheduledTimezoneUtcOffset
        +int displayOrder
        +bool hidden
    }

    Transaction <|-- TransactionTemplate
```

Sources: [pkg/models/transaction_template.go:33-60](), [src/models/transaction_template.ts:7-29]()

### Fields Summary

- **TemplateId**: Unique identifier for the template.
- **Uid**: User ID owning the template.
- **Deleted**: Soft delete flag.
- **TemplateType**: Normal or Scheduled [pkg/models/transaction_template.go:14-17]().
- **Name**: User-friendly template name.
- **Type**: Underlying transaction type.
- **CategoryId, AccountId, RelatedAccountId**: Linked category and accounts.
- **ScheduledFrequencyType**: Enum indicating schedule frequency (disabled, daily, weekly, etc). [pkg/models/transaction_template.go:23-30]()
- **ScheduledFrequency**: Encoded numeric or textual value describing the schedule (e.g., "1,3,5" for days of week). [pkg/models/transaction_template.go:43]()
- **ScheduledStartTime/EndTime**: Optional times between which scheduled transactions are active. [pkg/models/transaction_template.go:44-45]()
- **ScheduledAt**: Scheduled execution time of day. [pkg/models/transaction_template.go:46]()
- **ScheduledTimezoneUtcOffset**: Timezone offset for scheduling. [pkg/models/transaction_template.go:48]()
- **TagIds**: Comma-separated tag identifiers. [pkg/models/transaction_template.go:49]()
- **Amount, RelatedAccountAmount**: Transaction amounts. [pkg/models/transaction_template.go:50-52]()
- **HideAmount**: Boolean to optionally hide amounts. [pkg/models/transaction_template.go:53]()
- **Comment**: Optional description. [pkg/models/transaction_template.go:54]()
- **DisplayOrder**: Sorting priority. [pkg/models/transaction_template.go:55]()
- **Hidden**: Visibility flag. [pkg/models/transaction_template.go:56]()

Sources: [pkg/models/transaction_template.go:33-60](), [src/models/transaction_template.ts:7-29](), [pkg/api/transaction_templates.go:134-163](), [pkg/models/transaction_template.go:14-17](), [pkg/models/transaction_template.go:23-30](), [pkg/models/transaction_template.go:43-56]()

---

## Scheduled Transaction Creation Process

### Validation and Creation Flow

During the creation of a new transaction template via the backend API `TemplateCreateHandler`, comprehensive validation occurs for the template fields including the scheduled frequency parameters if applicable [pkg/api/transaction_templates.go:111-163]().

Key validation points:
- The transaction type must be valid [pkg/api/transaction_templates.go:129-132]().
- The scheduled frequency type and frequency string must be consistent:
  - If disabled, the frequency string must be empty [pkg/api/transaction_templates.go:140-141]().
  - If enabled, the frequency string must be non-empty [pkg/api/transaction_templates.go:142-144]().
  - For `EVERY_N_DAYS` frequency, the frequency value must be a positive integer, and a start date is mandatory [pkg/api/transaction_templates.go:146-156]().
- A maximum of 10 tags can be associated [pkg/api/transaction_templates.go:165-167]().

Title: "Transaction Template Creation Sequence"

```mermaid
sequenceDiagram
    participant Client as "FrontendUI"
    participant API as "TransactionTemplatesApi"
    participant Svc as "TransactionTemplateService"
    participant DB as "UserDataDB"

    Client->>API: "POST /api/transaction/template/create"
    API->>API: "Validate transaction and schedule fields"
    API->>Svc: "GetMaxDisplayOrder(c, uid, templateType)"
    Svc->>DB: "Query Max display_order record"
    API->>Svc: "CreateTemplate(c, uid, model)"
    Svc->>DB: "Insert transaction_template record"
    API-->>Client: "Return 200 OK with TransactionTemplateInfoResponse"
```

The backend service layer method `CreateTemplate` performs database insertion atomically using transactions to ensure consistency [pkg/services/transaction_templates.go:109-135](). The API layer at `TemplateCreateHandler` performs parameter validations and interacts with the service [pkg/api/transaction_templates.go:111-179]().

### Scheduling Details

The scheduled frequency encodings are used as:
- **Disabled (0)**: No schedule runs. [pkg/models/transaction_template.go:24]()
- **Daily (3)**: Runs every day. [pkg/models/transaction_template.go:27]()
- **Weekly (1)**: Runs on specified weekdays. [pkg/models/transaction_template.go:25]()
- **Monthly (2)**: Runs on specified days of month. [pkg/models/transaction_template.go:26]()
- **Yearly (4)**: Runs on specified month+day pairs. [pkg/models/transaction_template.go:28]()
- **Every N Days (5)**: Runs every N days starting from the defined start date. [pkg/models/transaction_template.go:29]()

Sources: [pkg/api/transaction_templates.go:111-163](), [pkg/services/transaction_templates.go:89-135](), [pkg/models/transaction_template.go:24-29]()

---

## UI Components

### Schedule Frequency Selection Components

To assist users in configuring scheduled templates, specialized UI components are provided:
- **Desktop (`ScheduleFrequencySelect.vue`)**: Presents a two-column selector where the left column selects frequency type and the right column selects specific values per frequency using `v-select` and `v-list` elements [src/components/desktop/ScheduleFrequencySelect.vue:1-85]().
- **Mobile (`ScheduleFrequencySheet.vue`)**: Provides a Framework7 action sheet modal with similar options compacted for mobile UX [src/components/mobile/ScheduleFrequencySheet.vue:1-92]().
- **Shared Logic (`ScheduleFrequencySelectionBase.ts`)**: Encapsulates common computed properties like `allTransactionScheduledFrequencyTypes`, weekdays, month days, month+day combinations, and frequency value parsers [src/components/base/ScheduleFrequencySelectionBase.ts:21-74]().

### Supported Frequency Types in UI:

| Frequency Type               | UI Component Behavior                                  |
|-----------------------------|-------------------------------------------------------|
| Disabled                    | No additional values selectable [src/components/desktop/ScheduleFrequencySelect.vue:28-30]()         |
| Daily                       | No additional values selectable [src/components/desktop/ScheduleFrequencySelect.vue:31-33]()         |
| Every N Days                | Select specific number of days [src/components/desktop/ScheduleFrequencySelect.vue:34-45]()           |
| Weekly                      | Select one or more weekdays [src/components/desktop/ScheduleFrequencySelect.vue:46-57]()              |
| Monthly                     | Select one or more days of month (1-31) [src/components/desktop/ScheduleFrequencySelect.vue:58-69]()  |
| Yearly                      | Select one or more month-day pairs [src/components/desktop/ScheduleFrequencySelect.vue:70-81]()       |

Sources: [src/components/desktop/ScheduleFrequencySelect.vue:1-85](), [src/components/mobile/ScheduleFrequencySheet.vue:1-92](), [src/components/base/ScheduleFrequencySelectionBase.ts:21-74](), [src/components/desktop/ScheduleFrequencySelect.vue:28-30](), [src/components/desktop/ScheduleFrequencySelect.vue:31-33](), [src/components/desktop/ScheduleFrequencySelect.vue:34-45](), [src/components/desktop/ScheduleFrequencySelect.vue:46-57](), [src/components/desktop/ScheduleFrequencySelect.vue:58-69](), [src/components/desktop/ScheduleFrequencySelect.vue:70-81]()

---

## Architecture & Data Flow

This section bridges natural language concepts of the template subsystem directly to code entities across the frontend and backend.

Title: "Template Subsystem Architecture and Code Mapping"

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        StoreConcept["Template State Store"]
        UIComponent["Schedule Frequency Picker"]
        ServiceConcept["Template Business Logic"]
        DatabaseConcept["Template Persistent Store"]
    end

    subgraph CodeEntitySpace
        Store["useTransactionTemplatesStore"]
        CompDesktop["ScheduleFrequencySelect.vue"]
        CompMobile["ScheduleFrequencySheet.vue"]
        BaseLogic["useScheduleFrequencySelectionBase"]
        Svc["TransactionTemplateService"]
        API["TransactionTemplatesApi"]
        DB["UserDataDB"]
    end

    StoreConcept ==> Store
    UIComponent ==> CompDesktop
    UIComponent ==> CompMobile
    ServiceConcept ==> Svc
    DatabaseConcept ==> DB

    CompDesktop --> BaseLogic
    CompMobile --> BaseLogic
    CompDesktop --> Store
    CompMobile --> Store
    Store -- "HTTP POST" --> API
    API --> Svc
    Svc --> DB
```

Title: "Template API Data Flow Diagram"

```mermaid
graph LR
    subgraph Frontend
        Store["useTransactionTemplatesStore"]
        Model["ScheduledTemplateFrequencyType"]
    end

    subgraph BackendAPI
        API["TransactionTemplatesApi"]
        Req["TransactionTemplateCreateRequest"]
    end

    subgraph ServicePersistence
        Svc["TransactionTemplateService"]
        DB["UserDataDB Session"]
    end

    Model --> Store
    Store -- "POST /api/transaction/template/create" --> API
    API --> Req
    API --> Svc
    Svc --> DB
```

Sources: [pkg/api/transaction_templates.go:111-113](), [pkg/services/transaction_templates.go:125-134](), [src/components/desktop/ScheduleFrequencySelect.vue:88-105](), [src/components/mobile/ScheduleFrequencySheet.vue:95-120](), [src/components/base/ScheduleFrequencySelectionBase.ts:21-28]()

---

## Implementation Details

### Backend Service Logic

The `TransactionTemplateService` implements core business operations including list retrieval, creation, hiding, and display order modification:
- **List Templates**: `GetAllTemplatesByUid(c, uid, templateType)` returns templates filtered by type [pkg/services/transaction_templates.go:56-65]().
- **Create Template**: `CreateTemplate(c, template *models.TransactionTemplate)` inserts a new template within an active database transaction [pkg/services/transaction_templates.go:109-135]().
- **Hide Template(s)**: `HideTemplate(c, uid, ids []int64, hidden bool)` updates hidden state bulk-wise [pkg/services/transaction_templates.go:164-188]().
- **Modify Display Order**: `ModifyTemplateDisplayOrders(c, uid, templates []*models.TransactionTemplate)` updates template ordering [pkg/services/transaction_templates.go:190-204]().

The API handler `TransactionTemplatesApi` exposes REST endpoints such as `TemplateListHandler` and `TemplateCreateHandler` that validate requests and invoke corresponding service methods [pkg/api/transaction_templates.go:44-79](), [pkg/api/transaction_templates.go:111-179]().

### Frontend State Management

The store `useTransactionTemplatesStore` holds all transaction templates on the client and manages interactions with the API.

Sources: [pkg/api/transaction_templates.go:21-79](), [pkg/services/transaction_templates.go:56-65](), [pkg/services/transaction_templates.go:109-135](), [pkg/services/transaction_templates.go:164-188](), [pkg/services/transaction_templates.go:190-204](), [pkg/api/transaction_templates.go:111-179]()

---

## References

- `pkg/api/transaction_templates.go`
- `pkg/services/transaction_templates.go`
- `pkg/models/transaction_template.go`
- `src/models/transaction_template.ts`
- `src/components/desktop/ScheduleFrequencySelect.vue`
- `src/components/mobile/ScheduleFrequencySheet.vue`
- `src/components/base/ScheduleFrequencySelectionBase.ts`

Sources: [pkg/api/transaction_templates.go:21-40](), [pkg/services/transaction_templates.go:15-31](), [pkg/models/transaction_template.go:14-17]()

---

# Page: Transaction Statistics and Aggregation

# Transaction Statistics and Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/transactions.go](pkg/api/transactions.go)
- [pkg/errs/transaction.go](pkg/errs/transaction.go)
- [pkg/errs/transaction_picture.go](pkg/errs/transaction_picture.go)
- [pkg/models/transaction.go](pkg/models/transaction.go)
- [pkg/services/transactions.go](pkg/services/transactions.go)
- [pkg/utils/datetimes.go](pkg/utils/datetimes.go)
- [pkg/utils/datetimes_test.go](pkg/utils/datetimes_test.go)
- [src/components/base/TrendsChartBase.ts](src/components/base/TrendsChartBase.ts)
- [src/components/desktop/AxisChart.vue](src/components/desktop/AxisChart.vue)
- [src/components/desktop/MonthlyIncomeAndExpenseChart.vue](src/components/desktop/MonthlyIncomeAndExpenseChart.vue)
- [src/components/desktop/TrendsChart.vue](src/components/desktop/TrendsChart.vue)
- [src/components/mobile/TrendsBarChart.vue](src/components/mobile/TrendsBarChart.vue)
- [src/lib/statistics.ts](src/lib/statistics.ts)
- [src/models/transaction.ts](src/models/transaction.ts)
- [src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue](src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue)

</details>



## Purpose and Scope

This page documents the technical implementation of transaction statistics calculation, data aggregation, and balance tracking in ezBookkeeping. It covers the backend service logic for database-level aggregation, the frontend store logic for computing monthly and daily totals, and the visualization components that transform raw transaction data into insights such as monthly trends and account balance histories.

For documentation on the general statistics analysis engine, see [3.4.1 Statistical Analysis Engine](). For details on the underlying transaction data structures, see [3.1.2 Transaction Types and Structure]().

Sources: [pkg/services/transactions.go:1-40](), [pkg/api/transactions.go:1-63]()

---

## Overview

Transaction statistics are computed through a multi-layered approach involving database-level filtering, service-layer aggregation, and frontend-side grouping. The system supports three primary types of aggregation:

1. **Total/Count Aggregation**: Simple counts and sums based on filters.
2. **Time-based Aggregation**: Grouping transactions by day or month for list views and calendars.
3. **Balance Reconciliation**: Calculating running balances for specific accounts over time.

### System Data Flow

The diagram below depicts the movement and processing of transaction data between backend and frontend modules, emphasizing the roles of APIs, services, and frontend stores in statistics and aggregation.

```mermaid
graph TD
    subgraph "Backend_Entity_Space"
        TA["api.TransactionsApi"]
        TSER["services.TransactionService"]
    end

    subgraph "Frontend_Entity_Space"
        TSTORE["stores.TransactionStore"]
        SSTORE["stores.StatisticsStore"]
        TCB["components.base.TrendsChartBase"]
        DTC["components.mobile.TrendsBarChart"]
    end

    TA -->|"GetTransactionCount, GetTransactionsByMaxTime, GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime"| TSER
    TSER -->|"SQL Aggregation & Retrieval"| TA
    TA -->|"Data Transfer"| TSTORE
    SSTORE -->|"Aggregates Trends & Categoricals"| TCB
    TCB -->|"Provides Chart Data"| DTC
```

Sources: [pkg/api/transactions.go:31-61](), [pkg/services/transactions.go:25-40](), [src/components/base/TrendsChartBase.ts:29-30]()

---

## Transaction Aggregation Logic

### Backend Statistics Calculation

The primary backend aggregation logic resides in `TransactionService` within `pkg/services/transactions.go`.

#### Key Methods:

- **`GetTotalTransactionCountByUid`**: Returns the total count of active transactions for a given user ID by querying the database (`Transaction` table) for non-deleted records. Ensures `uid` validity and applies filters. [pkg/services/transactions.go:43-51]()

- **`GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime`**: Provides an account statement view with running balances tracked. Iterates through transactions in reverse chronological order, modifying an `accumulatedBalance` according to transaction types:
  - `ModifyBalance`: Adjusts `accumulatedBalance` by `RelatedAccountAmount`. [pkg/services/transactions.go:146-147]()
  - `Income`: Adds `Amount`. [pkg/services/transactions.go:148-149]()
  - `Expense`: Subtracts `Amount`. [pkg/services/transactions.go:150-151]()
  - `TransferOut`: Subtracts `Amount`. [pkg/services/transactions.go:152-153]()
  - `TransferIn`: Adds `Amount`. [pkg/services/transactions.go:154-155]()
  Tracks `totalInflows`, `totalOutflows`, and assigns opening and closing balances for transactions inside the specified time range. Returns a list of `TransactionWithAccountBalance` objects, each coupling a transaction with its associated balances. [pkg/services/transactions.go:107-163]()

- **Balance Modification Logic**: Special handling of transactions with type `TRANSACTION_DB_TYPE_MODIFY_BALANCE` as manual balance adjustments, differentially accounted for asset or liability categories while tallying inflows/outflows. [pkg/services/transactions.go:146-147]()

- **Transaction Count Handler (API)**: The `TransactionCountHandler` in `TransactionsApi` receives REST requests, resolves account/category filters with hierarchy expansion, parses tag filters, and calls service layer methods to return counts. [pkg/api/transactions.go:65-114]()

#### Transaction Types and Constants
- The database transaction types (`TransactionDbType`) determine aggregation directions and balance operation logic, including `TRANSACTION_DB_TYPE_INCOME`, `TRANSACTION_DB_TYPE_EXPENSE`, `TRANSACTION_DB_TYPE_TRANSFER_IN`, and `TRANSACTION_DB_TYPE_TRANSFER_OUT`. [pkg/models/transaction.go:54-64]()
- Amount boundaries are enforced using constants like `MinimumTransactionAmount` and `MaximumTransactionAmount`. [pkg/models/transaction.go:14-15]()

Sources: [pkg/services/transactions.go:25-176](), [pkg/api/transactions.go:65-114](), [pkg/models/transaction.go:14-15, 54-64]()

### Frontend Data Aggregation

On the frontend, complex aggregation and presentation logic resides in associated helper libraries like `src/lib/statistics.ts`.

- **Trends Analysis Data Model**: Uses data structures to represent grouped data across aggregated date ranges (year, month, quarter, day), supporting flexible date aggregation types. [src/lib/statistics.ts:72-111]()
- **Aggregation Modes Supported**: Yearly, quarterly, monthly, daily grouping enabled through enumerations like `ChartDateAggregationType` and aggregate types via `ChartDataAggregationType`. [src/lib/statistics.ts:102-110]()
- **Sorting and Filtering**: Sorting logic handles display orders, names, and aggregate values via `sortStatisticsItems`. [src/lib/statistics.ts:29-70]()

Sources: [src/lib/statistics.ts:29-111](), [src/components/base/TrendsChartBase.ts:114-137]()

---

## Statistical Visualization

### Trends and Comparison

Visualization components enable advanced insights into completed statistics:

- **Period-over-Period Comparisons**: Chart components support enhanced visualization by computing relative data across corresponding past periods using utility `getDateRangeKeyWithYearOffset` for key mapping. [src/lib/statistics.ts:113-127]()
- **Chart Display Options**: Supports multiple chart types and aggregation parameters. The charts support stacking, sorting, and display of additional tooltip information for deeper analysis. [src/components/base/TrendsChartBase.ts:49-66]()
- **Mobile Visualization**: The mobile version uses `TrendsBarChart.vue` which renders progress bar style summaries and supports stacked/non-stacked representations along with legend toggling for detailed data breakdown by period. [src/components/mobile/TrendsBarChart.vue:33-114]()

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        TRENDS["TrendsAndHistory"]
        COMPARISON["YearOverYearComparison"]
        BAL_RECON["BalanceReconciliation"]
    end

    subgraph "Code_Entity_Space"
        WTAD["models.YearMonthItems"]
        YOY["lib.statistics.getDateRangeKeyWithYearOffset"]
        TS_RECON["services.TransactionService.GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime"]
    end

    TRENDS -->|"modeled by"| WTAD
    COMPARISON -->|"controlled by"| YOY
    BAL_RECON -->|"calculated by"| TS_RECON
```

Sources: [src/lib/statistics.ts:113-127](), [src/components/base/TrendsChartBase.ts:49-66](), [src/components/mobile/TrendsBarChart.vue:33-114](), [pkg/services/transactions.go:107-129]()

---

## Technical Implementation Details

### Key Entities and Models

| Entity | Location | Description |
| --- | --- | --- |
| `TransactionService` | `pkg/services/transactions.go` | Core backend service handling filtering, aggregation, and balance calculations for transactions. Provides high-level methods to retrieve counts and detailed statements. [pkg/services/transactions.go:25-40]() |
| `TransactionWithAccountBalance` | `pkg/models/transaction.go` | An extension of the `Transaction` model; adds fields `AccountOpeningBalance` and `AccountClosingBalance` representing the account running balance at each transaction time point. [pkg/models/transaction.go:151-156]() |
| `TransactionsApi` | `pkg/api/transactions.go` | HTTP API layer exposing endpoints for transaction counts and listings with filtering criteria to the frontend and external clients. Coordinates with services and data stores to aggregate information. [pkg/api/transactions.go:32-63]() |

Sources: [pkg/services/transactions.go:25-40](), [pkg/models/transaction.go:151-156](), [pkg/api/transactions.go:32-63]()

### Aggregation Constants and Utilities

- **Pagination Management**: Backend logic paginates transaction queries using constants like `pageCountForLoadTransactionAmounts = 1000` [pkg/services/transactions.go:22]() and `pageCountForAccountStatement = 1000` [pkg/api/transactions.go:29]() to optimize memory usage and performance when iterating over large transaction datasets.
- **Transaction Type Constants**: Transaction types such as `TRANSACTION_DB_TYPE_INCOME` and `TRANSACTION_DB_TYPE_EXPENSE` control the direction (+/-) of changes in balances and aggregations. [pkg/models/transaction.go:59-64]()
- **Amount Limits**: The system enforces bounds on transaction amounts using `MinimumTransactionAmount` and `MaximumTransactionAmount` constants to safeguard arithmetic operations. [pkg/models/transaction.go:14-15]()

Sources: [pkg/services/transactions.go:22](), [pkg/api/transactions.go:29-30](), [pkg/models/transaction.go:14-15, 59-64]()

### Error Handling in Statistics and Aggregation

The system defines several specialized error codes to ensure validity of transaction aggregation and integrity:

- **`ErrTransactionTypeInvalid`**: Raised when an invalid or unrecognized transaction type appears during balance calculations, preventing invalid arithmetic. [pkg/errs/transaction.go:9]()
- **`ErrBalanceModificationTransactionCannotModifyTime`**: Prevents users from changing the time of manual balance adjustment transactions, which would invalidate temporal aggregations and cumulative balances. [pkg/errs/transaction.go:36]()
- **`ErrTransactionIdInvalid`**: Used when transaction IDs passed for aggregation or filtering are malformed or missing. [pkg/errs/transaction.go:7]()

These errors are propagated through service methods and returned to API handlers for frontend consumption and user notification.

Sources: [pkg/errs/transaction.go:7-40]()

---

# Summary

The Transaction Statistics and Aggregation functionality in ezBookkeeping is a sophisticated system combining backend database queries and aggregation logic with frontend stores and visualization components. The backend provides high-fidelity balance tracking and transaction summarization via `TransactionService`. The frontend computes categorized and time-trended aggregates and renders them with advanced charting components, enabling users to visualize their financial behaviors over different periods and categories precisely and interactively.

---

# Additional Mermaid Diagram Mapping Natural Language Terms to Code Entities

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AGG["AggregationAndSummaries"]
        BAL["BalanceTracking"]
        FILTER["FilteringByCategoryOrAccount"]
        VISUAL["VisualizationAndCharts"]
    end

    subgraph "Code_Entity_Space"
        TS["services.TransactionService"]
        TAPI["api.TransactionsApi"]
        TRANSMOD["models.TransactionWithAccountBalance"]
        TRENDCHART["components.mobile.TrendsBarChart"]
    end

    AGG -->|"Implemented by"| TS
    BAL -->|"Modeled by"| TRANSMOD
    FILTER -->|"Handled in"| TAPI
    VISUAL -->|"Rendered by"| TRENDCHART
```

Sources: [pkg/services/transactions.go:25-40](), [pkg/api/transactions.go:32-63](), [pkg/models/transaction.go:151-156](), [src/components/mobile/TrendsBarChart.vue:33-114]()

---

# Key References Summary

- `TransactionService` backend methods manage SQL aggregation and balance reconciliation. [pkg/services/transactions.go:25-40]()
- `TransactionsApi` processes API requests and coordinates service calls. [pkg/api/transactions.go:32-63]()
- Frontend chart components like `TrendsBarChart.vue` visualize processed data with configurable aggregation and comparison features. [src/components/mobile/TrendsBarChart.vue:33-114]()
- Data models in `pkg/models/transaction.go` define transaction types and enriched structures including balance calculations. [pkg/models/transaction.go:54-64]()

Sources: [pkg/services/transactions.go:25-40](), [pkg/api/transactions.go:32-63](), [src/components/mobile/TrendsBarChart.vue:33-114](), [pkg/models/transaction.go:54-64]()

---

# Page: Account Management

# Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/accounts.go](pkg/api/accounts.go)
- [pkg/api/transaction_categories.go](pkg/api/transaction_categories.go)
- [pkg/api/transaction_tags.go](pkg/api/transaction_tags.go)
- [pkg/errs/account.go](pkg/errs/account.go)
- [pkg/models/account.go](pkg/models/account.go)
- [pkg/models/transaction_category.go](pkg/models/transaction_category.go)
- [pkg/models/transaction_tag.go](pkg/models/transaction_tag.go)
- [pkg/services/accounts.go](pkg/services/accounts.go)
- [pkg/services/transaction_categories.go](pkg/services/transaction_categories.go)
- [pkg/services/transaction_tags.go](pkg/services/transaction_tags.go)
- [src/core/account.ts](src/core/account.ts)
- [src/core/template.ts](src/core/template.ts)
- [src/lib/account.ts](src/lib/account.ts)
- [src/models/account.ts](src/models/account.ts)
- [src/stores/account.ts](src/stores/account.ts)
- [src/views/base/accounts/AccountListPageBase.ts](src/views/base/accounts/AccountListPageBase.ts)
- [src/views/desktop/accounts/ListPage.vue](src/views/desktop/accounts/ListPage.vue)
- [src/views/desktop/categories/ListPage.vue](src/views/desktop/categories/ListPage.vue)
- [src/views/desktop/tags/ListPage.vue](src/views/desktop/tags/ListPage.vue)
- [src/views/desktop/templates/ListPage.vue](src/views/desktop/templates/ListPage.vue)
- [src/views/mobile/accounts/ListPage.vue](src/views/mobile/accounts/ListPage.vue)
- [src/views/mobile/categories/ListPage.vue](src/views/mobile/categories/ListPage.vue)
- [src/views/mobile/tags/ListPage.vue](src/views/mobile/tags/ListPage.vue)
- [src/views/mobile/templates/ListPage.vue](src/views/mobile/templates/ListPage.vue)

</details>



## Purpose and Scope

This document details the account management subsystem of ezBookkeeping, which provides a structured model to represent financial accounts. Accounts serve as containers for financial transactions, classified into categories, supporting hierarchy and balance tracking. This page covers data models, service layers, API interfaces, validation rules, hierarchies, and account balance management.

It is a core foundational part of ezBookkeeping’s personal finance capabilities. For transaction handling, see [Transaction Management (3.1)](). For category/tag management, see [Category and Tag Management (3.3)]().

**Sources:**
- [pkg/models/account.go:1-140]()
- [pkg/services/accounts.go:1-58]()

---

## Account Structure Overview

### Account Types

ezBookkeeping supports a two-level hierarchical model composed of two account types defined as `AccountType` in `pkg/models/account.go`:

| Account Type | Constant | Description | Restrictions |
|---|---|---|---|
| Single Account | `ACCOUNT_TYPE_SINGLE_ACCOUNT (1)` [pkg/models/account.go:68]() | A standalone individual account with no children. | Cannot have sub-accounts. |
| Multi Sub-Accounts Account | `ACCOUNT_TYPE_MULTI_SUB_ACCOUNTS (2)` [pkg/models/account.go:69]() | Parent account that groups multiple sub-accounts. | Must have at least one sub-account; does not hold direct balances. |

A parent-child account relationship is established via the `ParentAccountId` field [pkg/models/account.go:82]():
- Top-level accounts have `ParentAccountId = 0` (constant `LevelOneAccountParentId`) [pkg/models/account.go:10-11]().
- Sub-accounts reference their direct parent account's `AccountId`.

Diagram: Account Hierarchy Retrieval and Services
```mermaid
graph TB
  subgraph "Code Entity Space"
    API["api.AccountsApi.AccountListHandler"] -->|"GetAllAccountsByUid"| AS["services.AccountService"]
    AS -->|"UserDataDB"| DB["datastore.Container"]
    AS -->|"Find / Get"| UAcc["models.Account"]
    UAcc -->|"ToAccountInfoResponse"| Store["useAccountsStore"]
  end
```
**Sources:**
- [pkg/models/account.go:10-70]()
- [pkg/services/accounts.go:83-96]()
- [pkg/api/accounts.go:44-102]()

### Account Hierarchy Data Flow and Retrieval

The `AccountService` (`pkg/services/accounts.go`) provides key query APIs to retrieve accounts respecting their hierarchy:
- `GetAllAccountsByUid`: Fetches all accounts of a user sorted by parent then display order [pkg/services/accounts.go:49-58]().
- `GetAccountAndSubAccountsByAccountId`: Retrieves a main account and all its direct sub-accounts [pkg/services/accounts.go:83-96]().
- `GetSubAccountsByAccountId` and `GetSubAccountsByAccountIds`: Fetch sub-accounts for given parent IDs [pkg/services/accounts.go:98-154]().

**Sources:**
- [pkg/services/accounts.go:49-58]()
- [pkg/services/accounts.go:83-96]()
- [pkg/services/accounts.go:98-154]()

---

## Account Categories

Accounts are classified into nine categories that determine their financial characteristics (asset vs liability), enumerated as `AccountCategory` in `pkg/models/account.go` [pkg/models/account.go:13-27]().

### Classification Table

| Category Code | Name | Asset | Liability | Notes |
|---|---|---|---|---|
| 1 | `ACCOUNT_CATEGORY_CASH` [pkg/models/account.go:18]() | ✓ | | Physical cash |
| 2 | `ACCOUNT_CATEGORY_CHECKING_ACCOUNT` [pkg/models/account.go:19]() | ✓ | | Bank checking accounts |
| 3 | `ACCOUNT_CATEGORY_CREDIT_CARD` [pkg/models/account.go:20]() | | ✓ | Credit cards, supports `CreditCardStatementDate` extension |
| 4 | `ACCOUNT_CATEGORY_VIRTUAL` [pkg/models/account.go:21]() | ✓ | | Virtual accounts / wallet apps |
| 5 | `ACCOUNT_CATEGORY_DEBT` [pkg/models/account.go:22]() | | ✓ | Loans, debts |
| 6 | `ACCOUNT_CATEGORY_RECEIVABLES` [pkg/models/account.go:23]() | ✓ | | Receivables |
| 7 | `ACCOUNT_CATEGORY_INVESTMENT` [pkg/models/account.go:24]() | ✓ | | Investments (stocks, bonds) |
| 8 | `ACCOUNT_CATEGORY_SAVINGS_ACCOUNT` [pkg/models/account.go:25]() | ✓ | | Savings accounts |
| 9 | `ACCOUNT_CATEGORY_CERTIFICATE_OF_DEPOSIT` [pkg/models/account.go:26]() | ✓ | | Fixed deposits |

Helper methods determine asset vs liability status via `IsAsset()` [pkg/models/account.go:53-56]() and `IsLiability()` [pkg/models/account.go:58-61]().

**Sources:**
- [pkg/models/account.go:13-61]()

---

## Data Models

### Account Model

The core account database model is defined as `Account` in `pkg/models/account.go` [pkg/models/account.go:75-96](). The `Extend` field holds an `AccountExtend` struct [pkg/models/account.go:98-103]() encoded as JSON for additional optional attributes:
- `LastReconciledTime`: Timestamp of last reconciliation [pkg/models/account.go:100]().
- `CreditCardStatementDate`: Statement date for credit card accounts [pkg/models/account.go:101]().
- `CreditCardLimit`: Credit card limit [pkg/models/account.go:102]().

**Sources:**
- [pkg/models/account.go:75-103]()

---

## Service Layer Architecture

### AccountService Overview

The `AccountService` (`pkg/services/accounts.go`) centralizes account business logic and database interactions [pkg/services/accounts.go:19-35]() by embedding `ServiceUsingDB` and `ServiceUsingUuid`.

**Sources:**
- [pkg/services/accounts.go:19-35]()
- [pkg/api/accounts.go:18-42]()
- [src/stores/account.ts:28-40]()

---

## Account CRUD Operations

### Creation Flow

1. Incoming requests invoke `AccountCreateHandler` in `pkg/api/accounts.go` [pkg/api/accounts.go:148-195]().
2. Request parameters are validated for category, type, and sub-account consistency.
3. Balances are parsed from strings using `utils.StringToInt64` [pkg/api/accounts.go:166-173]().
4. Persists the main account and sub-accounts inside a database transaction via `AccountService`.

**Sources:**
- [pkg/api/accounts.go:148-195]()
- [pkg/services/accounts.go:19-35]()

---

## Reconciliation and Balance Tracking

### Balance Attributes

Each account maintains a real-time balance (`Balance` field in `Account`) [pkg/models/account.go:89]() and a `LastReconciledTime` timestamp [pkg/models/account.go:100](). 

The UI reconciliation components coordinate with `useAccountsStore` [src/stores/account.ts:28-40]() to display balance trends and transaction lists.

**Sources:**
- [pkg/models/account.go:89-100]()
- [src/stores/account.ts:28-40]()

### Reconciliation Statement Generation

The reconciliation statement feature allows users to compare their recorded transactions with an external statement. Users can refresh statements, mark transactions as reconciled, view account balance trends, update closing balances, and export statements.

The state management and UI components utilize `useAccountsStore` [src/stores/account.ts:28-40]() to sync updated balances after reconciliation.

**Sources:**
- [src/stores/account.ts:28-40]()

---

## API Layer

The `AccountsApi` struct provides RESTful HTTP handlers for managing accounts [pkg/api/accounts.go:18-42]().

| Route | HTTP Method | Handler Function | Description |
|---|---|---|---|
| `/api/v1/accounts/list.json` | GET | `AccountListHandler` [pkg/api/accounts.go:44-102]() | Returns hierarchical account list |
| `/api/v1/accounts/get.json` | GET | `AccountGetHandler` [pkg/api/accounts.go:104-145]() | Returns details of a specific account and sub-accounts |
| `/api/v1/accounts/add.json` | POST | `AccountCreateHandler` [pkg/api/accounts.go:147-195]() | Creates a new account with optional sub-accounts |

**Sources:**
- [pkg/api/accounts.go:18-195]()

---

## Validation Rules

Key validations during account operations include:
- Account category must be between `ACCOUNT_CATEGORY_CASH` and `ACCOUNT_CATEGORY_CERTIFICATE_OF_DEPOSIT` [pkg/api/accounts.go:176-179]().
- Credit card fields (statement date, limit) cannot be set for non-credit-card categories [pkg/api/accounts.go:181-190]().

**Sources:**
- [pkg/api/accounts.go:176-190]()
- [pkg/models/account.go:75-103]()

---

## Frontend Components

Account management is handled by several Vue components across desktop and mobile platforms, supported by Pinia stores and base components.

### Account List and Stores

Account state is managed globally through `useAccountsStore` (`src/stores/account.ts`), which computes plain accounts, visible accounts, categorized account maps, and total balances [src/stores/account.ts:29-162]().
- Desktop UI: `src/views/desktop/accounts/ListPage.vue` [src/views/desktop/accounts/ListPage.vue:1-97]()
- Mobile UI: `src/views/mobile/accounts/ListPage.vue` [src/views/mobile/accounts/ListPage.vue:1-102]()

### Account Editing

Account creation and modification are handled by platform-specific views.

**Sources:**
- [src/stores/account.ts:29-162]()
- [src/views/desktop/accounts/ListPage.vue:1-97]()
- [src/views/mobile/accounts/ListPage.vue:1-102]()

---

## Summary Diagram: Account Management Concept to Code

Diagram: Account Management Concept to Code Entities
```mermaid
graph TD
  subgraph "Code Entity Space"
    Req["HTTP Request"] --> API["api.AccountsApi.AccountCreateHandler"]
    API --> Svc["services.AccountService.CreateAccounts"]
    Svc --> Model["models.Account"]
    Svc --> Store["useAccountsStore"]
    Store --> DesktopUI["src/views/desktop/accounts/ListPage.vue"]
    Store --> MobileUI["src/views/mobile/accounts/ListPage.vue"]
  end
```
**Sources:**
- [pkg/api/accounts.go:147-195]()
- [pkg/services/accounts.go:19-35]()
- [src/stores/account.ts:28-40]()
- [src/views/desktop/accounts/ListPage.vue:1-97]()
- [src/views/mobile/accounts/ListPage.vue:1-102]()

---

# Page: Category and Tag Management

# Category and Tag Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/desktop/ColorSelect.vue](src/components/desktop/ColorSelect.vue)
- [src/components/desktop/IconSelect.vue](src/components/desktop/IconSelect.vue)
- [src/components/mobile/ColorSelectionSheet.vue](src/components/mobile/ColorSelectionSheet.vue)
- [src/components/mobile/IconSelectionSheet.vue](src/components/mobile/IconSelectionSheet.vue)
- [src/components/mobile/ListItemSelectionSheet.vue](src/components/mobile/ListItemSelectionSheet.vue)
- [src/components/mobile/TransactionTagSelectionSheet.vue](src/components/mobile/TransactionTagSelectionSheet.vue)
- [src/components/mobile/TreeViewSelectionSheet.vue](src/components/mobile/TreeViewSelectionSheet.vue)
- [src/components/mobile/TwoColumnListItemSelectionSheet.vue](src/components/mobile/TwoColumnListItemSelectionSheet.vue)
- [src/lib/category.ts](src/lib/category.ts)
- [src/lib/common.ts](src/lib/common.ts)
- [src/lib/transaction.ts](src/lib/transaction.ts)
- [src/lib/ui/mobile.ts](src/lib/ui/mobile.ts)
- [src/lib/webauthn.ts](src/lib/webauthn.ts)
- [src/models/transaction_category.ts](src/models/transaction_category.ts)
- [src/models/transaction_picture_info.ts](src/models/transaction_picture_info.ts)
- [src/models/transaction_tag.ts](src/models/transaction_tag.ts)
- [src/stores/exchangeRates.ts](src/stores/exchangeRates.ts)
- [src/stores/transactionCategory.ts](src/stores/transactionCategory.ts)
- [src/stores/transactionTag.ts](src/stores/transactionTag.ts)
- [src/views/desktop/categories/list/dialogs/EditDialog.vue](src/views/desktop/categories/list/dialogs/EditDialog.vue)
- [src/views/desktop/categories/list/dialogs/PresetDialog.vue](src/views/desktop/categories/list/dialogs/PresetDialog.vue)
- [src/views/mobile/categories/EditPage.vue](src/views/mobile/categories/EditPage.vue)
- [src/views/mobile/categories/PresetPage.vue](src/views/mobile/categories/PresetPage.vue)
- [src/views/mobile/settings/AccountFilterSettingsPage.vue](src/views/mobile/settings/AccountFilterSettingsPage.vue)
- [src/views/mobile/settings/CategoryFilterSettingsPage.vue](src/views/mobile/settings/CategoryFilterSettingsPage.vue)
- [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue](src/views/mobile/settings/TransactionTagFilterSettingsPage.vue)
- [src/views/mobile/transactions/AmountFilterPage.vue](src/views/mobile/transactions/AmountFilterPage.vue)

</details>



## Purpose and Scope

This document details the category, tag, and tag-group management subsystems in ezBookkeeping. These systems provide the core organizational hierarchy and labeling mechanisms used to classify, filter, and aggregate transactions. Categories enforce a strict two-level hierarchical classification, while tags offer a flexible, user-defined labeling system grouped into logical sets.

**Sources:** [pkg/models/transaction_category.go](), [pkg/models/transaction_tag.go]()

---

## 1. System Overview and Code Entity Mapping

The category and tag systems span multiple tiers in the codebase, connecting frontend UI components and Pinia stores to Gin API handlers, Xorm-backed service layers, and underlying database models.

### Code Entity Space Mapping

| Natural Language Concept | Backend Code Entity | Frontend Code Entity |
| :---------------------- | :----------------- | :------------------ |
| **Transaction Category** | `models.TransactionCategory` [pkg/models/transaction_category.go]() | `TransactionCategory` [src/models/transaction_category.ts]() |
| **Transaction Tag**      | `models.TransactionTag` [pkg/models/transaction_tag.go]() | `TransactionTag` [src/models/transaction_tag.ts]() |
| **Tag Association**      | `models.TransactionTagIndex` [pkg/models/transaction_tag.go]() | N/A (ID arrays) |

### Diagram: Code Entity Space Architecture
```mermaid
graph TD
    subgraph "Backend(Go)"
        M_TC["models.TransactionCategory"]
        M_TT["models.TransactionTag"]
        S_TC["services.TransactionCategoryService"]
        S_TT["services.TransactionTagService"]
        API_TC["api.TransactionCategoriesApi"]
        API_TT["api.TransactionTagsApi"]
    end

    subgraph "Frontend(Vue.js)"
        FE_TC_Model["TransactionCategory"]
        FE_TT_Model["TransactionTag"]
        FE_TC_Store["useTransactionCategoriesStore"]
        FE_TT_Store["useTransactionTagsStore"]
        FE_TC_Desktop_UI["EditDialog.vue"]
        FE_TT_Desktop_UI["ListPage.vue"]
        FE_TC_Mobile_UI["EditPage.vue"]
        FE_TT_Mobile_UI["ListPage.vue"]
    end

    M_TC <--> S_TC
    M_TT <--> S_TT

    S_TC <--> API_TC
    S_TT <--> API_TT

    API_TC <--> FE_TC_Store
    API_TT <--> FE_TT_Store

    FE_TC_Store <--> FE_TC_Model
    FE_TT_Store <--> FE_TT_Model

    FE_TC_Store <--> FE_TC_Desktop_UI
    FE_TC_Store <--> FE_TC_Mobile_UI
    FE_TT_Store <--> FE_TT_Desktop_UI
    FE_TT_Store <--> FE_TT_Mobile_UI
```
**Sources:** [pkg/models/transaction_category.go](), [pkg/models/transaction_tag.go](), [pkg/services/transaction_categories.go:17-22](), [pkg/services/transaction_tags.go:19-35](), [pkg/api/transaction_categories.go:18-41](), [src/views/desktop/categories/list/dialogs/EditDialog.vue:1-146](), [src/views/mobile/categories/EditPage.vue]()

---

## 2. Category Hierarchy System

### Hierarchy and Data Model

Transaction categories are organized into a strict two-level hierarchy managed by `services.TransactionCategoryService` [pkg/services/transaction_categories.go:17-22](). The `models.TransactionCategory` struct defines the database schema for categories.

- **Root Categories (Primary):** Identified by `ParentCategoryId` being `0` (`models.LevelOneTransactionCategoryParentId`).
- **Secondary Categories (Sub-categories):** Reference a parent category via their `ParentCategoryId`. A sub-category cannot have its own sub-categories, enforcing the two-level limit [pkg/api/transaction_categories.go:117-120]().

Categories are classified by `Type` (`models.TransactionCategoryType`): income, expense, or transfer. Each category also has an `Icon`, `IconType`, `Color`, `Name`, `Comment`, `DisplayOrder`, and `Hidden` status.

Users can initialize default categories using preset configurations, which are handled by `PresetDialog.vue` [src/views/desktop/categories/list/dialogs/PresetDialog.vue:1-135]() for desktop and `PresetPage.vue` for mobile.

### Service Layer and Operations

The `services.TransactionCategoryService` [pkg/services/transaction_categories.go:17-22]() is responsible for business logic and database interactions for categories.

- `GetTotalCategoryCountByUid`: Returns the total number of categories for a given user [pkg/services/transaction_categories.go:36-44]().
- `GetAllCategoriesByUid`: Retrieves all categories for a user, with optional filtering by `categoryType` and `parentCategoryId` [pkg/services/transaction_categories.go:47-71]().
- `GetCategoryByCategoryId`: Fetches a single category by its ID [pkg/services/transaction_categories.go:115-135]().
- `GetSubCategoriesByCategoryIds`: Returns sub-categories for a list of parent category IDs [pkg/services/transaction_categories.go:74-113]().
- `GetMaxDisplayOrder` and `GetMaxSubCategoryDisplayOrder`: These functions determine the highest `DisplayOrder` value for root categories or sub-categories, respectively [pkg/services/transaction_categories.go:159-200]().
- `CreateCategory`: Handles the creation of a new category with UUID generation and transactional safety using `DoTransaction` [pkg/services/transaction_categories.go:220]().

### API Endpoints

The `api.TransactionCategoriesApi` [pkg/api/transaction_categories.go:18-41]() exposes the following endpoints:

- `CategoryListHandler`: Handles `GET /api/categories` requests to return a list of categories [pkg/api/transaction_categories.go:44-62]().
- `CategoryGetHandler`: Handles `GET /api/category` requests to retrieve a single category by ID [pkg/api/transaction_categories.go:65-85]().
- `CategoryCreateHandler`: Handles `POST /api/category` requests to create a new category with duplicate submission checks [pkg/api/transaction_categories.go:88-170]().

### Diagram: Category Creation Code Flow
```mermaid
flowchart TD
    UI_Desktop["EditDialog.vue"]
    UI_Mobile["EditPage.vue"]

    UI_Desktop -- "User Input" --> FE_Store["useTransactionCategoriesStore"]
    UI_Mobile -- "User Input" --> FE_Store

    FE_Store -- "Call API" --> API_Create["TransactionCategoriesApi.CategoryCreateHandler"]

    API_Create -- "Validate Request" --> API_Create
    API_Create -- "Get Max Display Order" --> SVC_GetMaxOrder["TransactionCategoryService"]
    API_Create -- "Check Duplicate Submission" --> DuplicateChecker["duplicatechecker.Container"]

    API_Create -- "Create Category Model" --> SVC_Create["TransactionCategoryService.CreateCategory"]

    SVC_Create -- "Start DB Transaction" --> DB_Session["xorm.Session"]
    DB_Session -- "Insert TransactionCategory" --> DB["User Data Database"]

    DB --> SVC_Create -- "Return Success/Error" --> API_Create
    API_Create -- "Return Response" --> FE_Store
    FE_Store -- "Update UI State" --> UI_Desktop
    FE_Store -- "Update UI State" --> UI_Mobile
```
**Sources:** [pkg/services/transaction_categories.go:17-200](), [pkg/api/transaction_categories.go:18-170](), [src/views/desktop/categories/list/dialogs/EditDialog.vue:1-146](), [src/stores/transactionCategory.ts]()

---

## 3. Tag and Tag Group Management

### Flexible Tagging and Grouping

Tags provide a flexible, flat labeling structure for transactions. The `models.TransactionTag` struct [pkg/models/transaction_tag.go]() defines the data model for individual tags, including `TagId`, `Uid`, `Name`, `TagGroupId`, `DisplayOrder`, and `Hidden`.

Tags are organized into user-defined **Tag Groups**, identified by `TagGroupId`. A special default group exists for tags not explicitly assigned to a custom group.

### Tag Service Operations

The `services.TransactionTagService` [pkg/services/transaction_tags.go:19-35]() manages tags and their associations:

- `GetTotalTagCountByUid`: Returns the total number of tags for a user [pkg/services/transaction_tags.go:37-46]().
- `GetAllTagsByUid`: Fetches all un-deleted tags for a user [pkg/services/transaction_tags.go:48-58]().
- `GetTagByTagId`: Retrieves a single tag by its ID [pkg/services/transaction_tags.go:60-80]().
- `GetTagsByTagIds`: Returns a map of tags for a given list of tag IDs [pkg/services/transaction_tags.go:82-101]().
- `GetMaxDisplayOrder`: Determines the maximum `DisplayOrder` for tags within a specific `TagGroupId` [pkg/services/transaction_tags.go:104-121]().
- `GetAllTagIdsOfAllTransactions`: Retrieves all tag associations for transactions in paginated batches [pkg/services/transaction_tags.go:123-167]().
- `CreateTag`: Validates tag uniqueness, generates a UUID, and performs a transactional insertion [pkg/services/transaction_tags.go:196-220]().

**Sources:** [pkg/models/transaction_tag.go](), [pkg/services/transaction_tags.go:19-220]()

---

## 4. Frontend Implementation and Platform UI

Category and tag management views are implemented separately for desktop (using Vuetify) and mobile (using Framework7) while sharing underlying store logic.

- **Desktop Views:**
  - `EditDialog.vue`: Dialog component for creating or editing a transaction category [src/views/desktop/categories/list/dialogs/EditDialog.vue:1-146]().
  - `PresetDialog.vue`: Dialog for loading localized default preset categories [src/views/desktop/categories/list/dialogs/PresetDialog.vue:1-135]().
- **Mobile Views:**
  - `EditPage.vue`: Page component for creating or editing a transaction category on mobile [src/views/mobile/categories/EditPage.vue]().
  - `PresetPage.vue`: Page component for preset category initialization on mobile.
  - `TransactionTagSelectionSheet.vue`: Sheet component for mobile tag selection during transaction editing [src/components/mobile/TransactionTagSelectionSheet.vue:1-126]().
  - `TransactionTagFilterSettingsPage.vue`: Page component for filtering tags in mobile settings [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue:1-101]().

Both platforms leverage Pinia stores (`useTransactionCategoriesStore`, `useTransactionTagsStore` [src/stores/transactionTag.ts]()) to synchronize state with the backend APIs.

**Sources:** [src/views/desktop/categories/list/dialogs/EditDialog.vue:1-146](), [src/views/desktop/categories/list/dialogs/PresetDialog.vue:1-135](), [src/views/mobile/categories/EditPage.vue](), [src/components/mobile/TransactionTagSelectionSheet.vue:1-126](), [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue:1-101](), [src/stores/transactionCategory.ts](), [src/stores/transactionTag.ts]()

---

# Page: Statistics and Reporting

# Statistics and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/PieChartBase.ts](src/components/base/PieChartBase.ts)
- [src/components/desktop/AccountAndCategorySankeyChart.vue](src/components/desktop/AccountAndCategorySankeyChart.vue)
- [src/components/desktop/PieChart.vue](src/components/desktop/PieChart.vue)
- [src/components/desktop/RadarChart.vue](src/components/desktop/RadarChart.vue)
- [src/components/mobile/PieChart.vue](src/components/mobile/PieChart.vue)
- [src/stores/statistics.ts](src/stores/statistics.ts)
- [src/views/base/statistics/StatisticsTransactionPageBase.ts](src/views/base/statistics/StatisticsTransactionPageBase.ts)
- [src/views/desktop/statistics/TransactionPage.vue](src/views/desktop/statistics/TransactionPage.vue)
- [src/views/mobile/statistics/SettingsPage.vue](src/views/mobile/statistics/SettingsPage.vue)
- [src/views/mobile/statistics/TransactionPage.vue](src/views/mobile/statistics/TransactionPage.vue)

</details>





## Purpose and Scope

This document provides a high-level overview of the **Statistics and Reporting** subsystem within ezBookkeeping. This subsystem aggregates and analyzes transactional data, offering comprehensive insights through three main analytical perspectives:

- **Categorical Analysis:** Distribution and breakdown of transactions by category or account within a selected period [src/views/desktop/statistics/TransactionPage.vue:6-6](), [src/stores/statistics.ts:21-21]().
- **Trend Analysis:** Visualization of inflow and outflow trends over time for temporal cash flow understanding [src/views/desktop/statistics/TransactionPage.vue:7-7](), [src/stores/statistics.ts:23-23]().
- **Asset Trends:** Monitoring historical account balances and total net worth fluctuations over time [src/views/desktop/statistics/TransactionPage.vue:8-8](), [src/stores/statistics.ts:23-23]().

The system supports both desktop and mobile platforms, leveraging shared business logic and state management for consistent behavior across different user interfaces [src/views/base/statistics/StatisticsTransactionPageBase.ts:39-53](), [src/stores/statistics.ts:179-185]().

As a parent page, this section provides a high-level overview. For detailed treatment of each component, see:
- [Statistical Analysis Engine](#3.4.1) — Covers the core calculation logic for the three analysis types.
- [Chart Components and Visualization](#3.4.2) — Describes the visualization components tailored for different platforms.
- [Statistics Filters and Date Ranges](#3.4.3) — Explains filtering options, date range selections, and aggregation settings.

Sources: [src/views/desktop/statistics/TransactionPage.vue:6-8](), [src/stores/statistics.ts:21-23](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:39-53](), [src/stores/statistics.ts:179-185]()

---

## System Architecture

The statistics subsystem applies a layered design where UI components interact with centralized application state (`useStatisticsStore`) and shared composables (`useStatisticsTransactionPageBase`) for business logic. This ensures separation of concerns between presentation, state management, and computation [src/views/base/statistics/StatisticsTransactionPageBase.ts:39-53](), [src/stores/statistics.ts:179-185]().

Title: "Statistics Subsystem Architecture"
```mermaid
graph TD
    subgraph PresentationLayer["Presentation Layer"]
        DesktopTransactionPage["src/views/desktop/statistics/TransactionPage.vue"]
        MobileTransactionPage["src/views/mobile/statistics/TransactionPage.vue"]
    end
    
    subgraph LogicAndStateLayer["Logic and State Layer"]
        StatisticsTransactionPageBase["src/views/base/statistics/StatisticsTransactionPageBase.ts"]
        useStatisticsStore["useStatisticsStore src/stores/statistics.ts"]
    end
    
    subgraph VisualRenderingEngines["Visual Rendering Engines"]
        ECharts["Apache ECharts"]
        MobilePieChart["src/components/mobile/PieChart.vue"]
        DesktopPieChart["src/components/desktop/PieChart.vue"]
        RadarChart["src/components/desktop/RadarChart.vue"]
        AccountAndCategorySankeyChart["src/components/desktop/AccountAndCategorySankeyChart.vue"]
    end

    DesktopTransactionPage --> StatisticsTransactionPageBase
    MobileTransactionPage --> StatisticsTransactionPageBase
    DesktopTransactionPage --> ECharts
    DesktopTransactionPage --> DesktopPieChart
    DesktopTransactionPage --> RadarChart
    DesktopTransactionPage --> AccountAndCategorySankeyChart
    MobileTransactionPage --> MobilePieChart
    StatisticsTransactionPageBase --> useStatisticsStore
```
Sources: [src/views/desktop/statistics/TransactionPage.vue:1-60](), [src/views/mobile/statistics/TransactionPage.vue:1-58](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:39-53](), [src/stores/statistics.ts:179-185]()

### Explanation

- **Presentation Layer:** The desktop and mobile transaction statistics pages provide feature-rich interfaces using Vuetify and Framework7 respectively [src/views/desktop/statistics/TransactionPage.vue:1-60](), [src/views/mobile/statistics/TransactionPage.vue:1-58]().
- **Logic & State Layer:** Core business logic for data filtering, calculation, and state is encapsulated in Pinia stores (`useStatisticsStore`) [src/stores/statistics.ts:179-185]() and shared composables (`useStatisticsTransactionPageBase`) [src/views/base/statistics/StatisticsTransactionPageBase.ts:39-53]().
- **Rendering Engines:** Different visualization engines are employed to cater to performance and UX expectations on desktop (Apache ECharts) and mobile (custom SVG charts) [src/components/desktop/PieChart.vue:1-5](), [src/components/mobile/PieChart.vue:1-40](), [src/components/desktop/RadarChart.vue:1-5](), [src/components/desktop/AccountAndCategorySankeyChart.vue:1-5]().

Sources: [src/views/desktop/statistics/TransactionPage.vue:1-60](), [src/views/mobile/statistics/TransactionPage.vue:1-58](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:39-53](), [src/stores/statistics.ts:179-185]()

---

## Analysis Types

The statistics subsystem supports three primary analysis types defined by the `StatisticsAnalysisType` enum [src/stores/statistics.ts:21-23](). Each provides a unique viewpoint of the financial data:

| Analysis Type | Code Constant | Description |
|---|---|---|
| **Categorical Analysis** | `StatisticsAnalysisType.CategoricalAnalysis` | Breakdown of transactions by category or account in a given period. Useful for identifying spending patterns or income sources [src/stores/statistics.ts:21-21](). |
| **Trend Analysis** | `StatisticsAnalysisType.TrendAnalysis` | Time-based trends showing inflows and outflows over multiple periods to detect seasonality or changes [src/stores/statistics.ts:23-23](). |
| **Asset Trends** | `StatisticsAnalysisType.AssetTrends` | Tracks account balances and net asset evolution over time based on transactions and valuations [src/stores/statistics.ts:23-23](). |

These types drive data aggregation strategies and chart selections in the UI. The `TransactionPage.vue` components for both desktop and mobile allow users to toggle between analysis types [src/views/desktop/statistics/TransactionPage.vue:5-9](), [src/views/mobile/statistics/TransactionPage.vue:20-57](). For details, see [Statistical Analysis Engine](#3.4.1).

Sources: [src/views/desktop/statistics/TransactionPage.vue:5-9](), [src/views/mobile/statistics/TransactionPage.vue:20-57](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:56-58](), [src/stores/statistics.ts:21-23]()

---

## Visualization Components

The subsystem separates rendering implementations for desktop and mobile, employing optimized approaches for each platform. For details, see [Chart Components and Visualization](#3.4.2).

### Desktop Visualization
Desktop views use Apache ECharts to leverage interactive chart widgets:
- **`src/components/desktop/PieChart.vue`**: Implements pie charts for categorical data with interactive legends, tooltips, and dark mode support [src/components/desktop/PieChart.vue:1-194]().
- **`src/components/desktop/RadarChart.vue`**: Implements radar charts for multi-dimensional comparisons [src/components/desktop/RadarChart.vue:1-182]().
- **`src/components/desktop/AccountAndCategorySankeyChart.vue`**: Provides Sankey diagrams to visualize financial flows between accounts and categories [src/components/desktop/AccountAndCategorySankeyChart.vue:1-174]().

### Mobile Visualization
Mobile utilizes performant SVG-based charts with a simplified mobile-friendly UI:
- **`src/components/mobile/PieChart.vue`**: A custom SVG component using `<circle>` arcs to represent pie slices with item selection and central text [src/components/mobile/PieChart.vue:1-40](), [src/views/mobile/statistics/TransactionPage.vue:69-106]().

### Visual Entity Mapping

Title: "Statistics Visualization Components Mapping"
```mermaid
graph LR
    subgraph DesktopComponents["Desktop Components"]
        DesktopPieChart["src/components/desktop/PieChart.vue"]
        RadarChart["src/components/desktop/RadarChart.vue"]
        AccountAndCategorySankeyChart["src/components/desktop/AccountAndCategorySankeyChart.vue"]
    end

    subgraph MobileComponents["Mobile Components"]
        MobilePieChart["src/components/mobile/PieChart.vue"]
    end

    subgraph RenderingOutput["Rendering Output"]
        EChartsPie["ECharts Pie Chart"]
        EChartsRadar["ECharts Radar Chart"]
        EChartsSankey["ECharts Sankey Chart"]
        SVGPieChart["SVG Pie Chart Mobile"]
    end

    DesktopPieChart --> EChartsPie
    RadarChart --> EChartsRadar
    AccountAndCategorySankeyChart --> EChartsSankey
    MobilePieChart --> SVGPieChart
```
Sources: [src/views/mobile/statistics/TransactionPage.vue:69-106](), [src/components/desktop/PieChart.vue:1-5](), [src/components/mobile/PieChart.vue:1-40](), [src/components/desktop/RadarChart.vue:1-5](), [src/components/desktop/AccountAndCategorySankeyChart.vue:1-5]()

Sources: [src/views/mobile/statistics/TransactionPage.vue:69-106](), [src/components/desktop/PieChart.vue:1-194](), [src/components/mobile/PieChart.vue:1-40](), [src/components/desktop/RadarChart.vue:1-182](), [src/components/desktop/AccountAndCategorySankeyChart.vue:1-174]()

---

## Statistics Settings and Persistence

Statistics preferences and filters are centrally managed to maintain consistent views across user sessions:

- **Default Chart Types:** User-configurable defaults for chart data types and styles, stored and managed via settings composables. These settings can be configured in `src/views/mobile/statistics/SettingsPage.vue` [src/views/mobile/statistics/SettingsPage.vue:10-30]().
- **Date Range Selection and Navigation:** The user interface supports intuitive date range adjustments, including period shifting (`shiftDateRange`), custom start/end times, and preset ranges [src/views/desktop/statistics/TransactionPage.vue:67-97](). Backend logic accommodates custom ranges and related date calculations [src/views/base/statistics/StatisticsTransactionPageBase.ts:65-75](). For details, see [Statistics Filters and Date Ranges](#3.4.3).
- **Sorting Options:** Categorical chart data can be sorted by amount, category name, or custom criteria [src/views/desktop/statistics/TransactionPage.vue:37-45](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:79-79](). These sorting preferences are also configurable in the settings [src/views/mobile/statistics/SettingsPage.vue:121-137]().

All runtime filter and setting state resides in the Pinia store `useStatisticsStore` [src/stores/statistics.ts:179-185](), enabling reactive data flows. The `TransactionStatisticsFilter` interface defines the structure of these filters [src/stores/statistics.ts:159-179]().

Sources: [src/views/base/statistics/StatisticsTransactionPageBase.ts:65-92](), [src/views/desktop/statistics/TransactionPage.vue:15-58](), [src/stores/statistics.ts:159-185](), [src/views/mobile/statistics/SettingsPage.vue:10-30](), [src/views/mobile/statistics/SettingsPage.vue:121-137]()

---

# Summary

The **Statistics and Reporting** subsystem provides core analytical capabilities in ezBookkeeping, combining a structured calculation backend with rich, interactive visualizations tailored to desktop and mobile platforms. It supports multiple perspectives—categorical, trend, and asset tracking—enabling users to comprehensively analyze their finances [src/views/desktop/statistics/TransactionPage.vue:5-9](), [src/stores/statistics.ts:21-30]().

The system architecture fosters code reuse and consistent logic through shared composables and centralized state management with Pinia, while presenting platform-optimized UI components and charts [src/views/base/statistics/StatisticsTransactionPageBase.ts:39-53](), [src/stores/statistics.ts:179-185](). 

For full implementation details, refer to the respective child pages:
- [Statistical Analysis Engine](#3.4.1)
- [Chart Components and Visualization](#3.4.2)
- [Statistics Filters and Date Ranges](#3.4.3)

---

# Page: Statistical Analysis Engine

# Statistical Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/PieChartBase.ts](src/components/base/PieChartBase.ts)
- [src/components/base/TrendsChartBase.ts](src/components/base/TrendsChartBase.ts)
- [src/components/desktop/AccountAndCategorySankeyChart.vue](src/components/desktop/AccountAndCategorySankeyChart.vue)
- [src/components/desktop/AxisChart.vue](src/components/desktop/AxisChart.vue)
- [src/components/desktop/MonthlyIncomeAndExpenseChart.vue](src/components/desktop/MonthlyIncomeAndExpenseChart.vue)
- [src/components/desktop/PieChart.vue](src/components/desktop/PieChart.vue)
- [src/components/desktop/RadarChart.vue](src/components/desktop/RadarChart.vue)
- [src/components/desktop/TrendsChart.vue](src/components/desktop/TrendsChart.vue)
- [src/components/mobile/PieChart.vue](src/components/mobile/PieChart.vue)
- [src/components/mobile/TrendsBarChart.vue](src/components/mobile/TrendsBarChart.vue)
- [src/lib/statistics.ts](src/lib/statistics.ts)
- [src/stores/statistics.ts](src/stores/statistics.ts)
- [src/views/base/statistics/StatisticsTransactionPageBase.ts](src/views/base/statistics/StatisticsTransactionPageBase.ts)
- [src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue](src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue)
- [src/views/desktop/statistics/TransactionPage.vue](src/views/desktop/statistics/TransactionPage.vue)
- [src/views/mobile/statistics/SettingsPage.vue](src/views/mobile/statistics/SettingsPage.vue)
- [src/views/mobile/statistics/TransactionPage.vue](src/views/mobile/statistics/TransactionPage.vue)

</details>



## Purpose and Scope

The Statistical Analysis Engine in ezBookkeeping aggregates and analyzes transaction data to generate financial reports and visualizations. It supports three primary analysis types:
- **Categorical Analysis**: Breaks down transactions by categories, accounts, or tags for a snapshot view over a specified date range [src/stores/statistics.ts:21-30]().
- **Trend Analysis**: Tracks financial flows over time by aggregating data across daily, weekly, monthly, or yearly intervals using `ChartDateAggregationType` [src/stores/statistics.ts:23-26]().
- **Asset Trends**: Monitors account balance histories and overall net worth changes over time using historical asset and liability snapshots via `useStatisticsStore` [src/stores/statistics.ts:24-30]().

This subsystem relies on a multi-layered design where backend aggregations feed into `useStatisticsStore`, which manages query state and data transformation, and platform-specific UI components (`PieChart.vue`, `TrendsBarChart.vue`, `RadarChart.vue`) render the results [src/components/mobile/PieChart.vue:2-40](), [src/components/desktop/PieChart.vue:2-5](), [src/components/mobile/TrendsBarChart.vue:33-114](), [src/components/desktop/RadarChart.vue:1-4]().

Sources: [src/stores/statistics.ts:21-30](), [src/components/mobile/PieChart.vue:2-40](), [src/components/desktop/PieChart.vue:2-5](), [src/components/mobile/TrendsBarChart.vue:33-114](), [src/components/desktop/RadarChart.vue:1-4]()

---

## Architecture and Data Flow

The Statistical Analysis Engine connects the Vue 3 frontend UI, Pinia stores, and backend RESTful APIs. Cross-logic utilities coordinate date calculations and item sorting [src/lib/statistics.ts:29-70](), [src/components/base/PieChartBase.ts:40-100]().

### Diagram: Analysis Engine Data Flow to Code Entities

Title: "Analysis Engine Data Flow to Code Entities"

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CategoricalUI["Categorical Analysis View"]
        TrendUI["Trend Analysis View"]
        AssetUI["Asset Trends Analysis View"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        StatsStore["useStatisticsStore src/stores/statistics.ts"]
        PageBase["useStatisticsTransactionPageBase src/views/base/statistics/StatisticsTransactionPageBase.ts"]
        PieBase["usePieChartBase src/components/base/PieChartBase.ts"]
        SortLib["sortStatisticsItems src/lib/statistics.ts"]
        DesktopPieComp["Desktop PieChart src/components/desktop/PieChart.vue"]
        MobileTrendsComp["TrendsBarChart src/components/mobile/TrendsBarChart.vue"]
    end

    CategoricalUI -->|"fetches/mutates"| StatsStore
    TrendUI -->|"uses"| StatsStore
    AssetUI -->|"uses"| StatsStore
    CategoricalUI -->|"uses"| PageBase
    PageBase -->|"uses"| PieBase
    PieBase -->|"computes valid items"| StatsStore
    StatsStore -->|"sorts items via"| SortLib
    StatsStore -->|"passes items to"| DesktopPieComp
    StatsStore -->|"passes items to"| MobileTrendsComp
```

Sources: [src/views/desktop/statistics/TransactionPage.vue:5-9](), [src/stores/statistics.ts:181-185](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:41-82](), [src/components/base/PieChartBase.ts:40-100](), [src/lib/statistics.ts:29-70](), [src/components/desktop/PieChart.vue:2-5](), [src/components/mobile/TrendsBarChart.vue:33-114]()

---

## Statistical Analysis Types and Calculation Methods

The engine organizes computations around the `StatisticsAnalysisType` enum [src/stores/statistics.ts:21-30](). Each analysis type utilizes specific data structures and aggregation parameters.

| Analysis Type | Enum Identifier | Core Implementation & Models |
| :--- | :--- | :--- |
| **Categorical Analysis** | `StatisticsAnalysisType.CategoricalAnalysis` | Aggregates absolute or relative distribution across categories/accounts [src/views/desktop/statistics/TransactionPage.vue:6](), using categorical overview models and data transformers [src/views/base/statistics/StatisticsTransactionPageBase.ts:25-30](). |
| **Trend Analysis** | `StatisticsAnalysisType.TrendAnalysis` | Computes periodic time-series data grouped by `ChartDateAggregationType` [src/views/desktop/statistics/TransactionPage.vue:7](), using `TransactionTrendsAnalysisData` [src/views/base/statistics/StatisticsTransactionPageBase.ts:28](). |
| **Asset Trends** | `StatisticsAnalysisType.AssetTrends` | Evaluates balance trajectories and net worth changes over time [src/views/desktop/statistics/TransactionPage.vue:8](), using `TransactionAssetTrendsAnalysisData` [src/views/base/statistics/StatisticsTransactionPageBase.ts:29](). |

### 1. Categorical Analysis Calculation
Categorical analysis summarizes transaction records by category or account type within a designated time window. The frontend component (`useStatisticsTransactionPageBase`) and base helpers (`usePieChartBase`) process raw response items, calculate percentage ratios against totals, and apply sorting rules via `sortStatisticsItems` [src/components/base/PieChartBase.ts:52-100](), [src/lib/statistics.ts:29-70](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:41-82]().

The `useStatisticsStore` [src/stores/statistics.ts:181-185]() manages the state for statistical queries, including `TransactionStatisticsFilter` [src/stores/statistics.ts:159-179](). For categorical analysis, it uses `categoricalChartDateType`, `categoricalChartStartTime`, and `categoricalChartEndTime` to define the date range [src/stores/statistics.ts:162-164](). The `queryChartDataCategory` computed property [src/views/base/statistics/StatisticsTransactionPageBase.ts:84]() determines the specific data type for categorical analysis (e.g., income by primary category, expense by account).

### 2. Trend Analysis Calculation
Trend analysis aggregates amounts over time periods (such as daily, monthly, or yearly) via trend chart base modules. Date range arrays are constructed dynamically using aggregation type definitions, mapping each series value back to the corresponding ECharts or mobile list bucket [src/lib/statistics.ts:97-111](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:79-81]().

The `useStatisticsStore` [src/stores/statistics.ts:181-185]() uses `trendChartType`, `trendChartDateType`, `trendChartStartYearMonth`, and `trendChartEndYearMonth` for trend analysis queries [src/stores/statistics.ts:165-168](). The `trendDateAggregationType` ref [src/views/base/statistics/StatisticsTransactionPageBase.ts:60]() controls how data is aggregated (e.g., by month, quarter, year, or fiscal year) using `ChartDateAggregationType` [src/stores/statistics.ts:26-26]().

### 3. Asset Trends Calculation
Asset trends track the evolution of account balances and net assets over time. The calculation iterates through balance snapshots, adjusts for currency exchange rates, sums asset and liability balances, and feeds the resulting time-series array into visualization components [src/views/base/statistics/StatisticsTransactionPageBase.ts:73-74]().

For asset trends, the `useStatisticsStore` [src/stores/statistics.ts:181-185]() utilizes `assetTrendsChartType`, `assetTrendsChartDateType`, `assetTrendsChartStartTime`, and `assetTrendsChartEndTime` [src/stores/statistics.ts:169-172](). Similar to trend analysis, `assetTrendsDateAggregationType` [src/views/base/statistics/StatisticsTransactionPageBase.ts:61]() determines the aggregation period.

Sources: [src/views/desktop/statistics/TransactionPage.vue:6-9](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:25-82](), [src/components/base/PieChartBase.ts:52-100](), [src/lib/statistics.ts:29-111](), [src/stores/statistics.ts:159-179](), [src/stores/statistics.ts:181-185]()

---

## Data Transformation and Processing Pipeline

### Diagram: Trend and Asset Processing Pipeline to Code Entities

Title: "Trend and Asset Processing Pipeline to Code Entities"

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        TrendProc["Trend Data Processing"]
        AssetProc["Asset Trends Processing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RawTrend["TransactionTrendsAnalysisData src/views/base/statistics/StatisticsTransactionPageBase.ts"]
        RawAsset["TransactionAssetTrendsAnalysisData src/views/base/statistics/StatisticsTransactionPageBase.ts"]
        PageBase["useStatisticsTransactionPageBase src/views/base/statistics/StatisticsTransactionPageBase.ts"]
        DateLib["getAllDateRangesByYearMonthRange src/lib/statistics.ts"]
        SortLib["sortStatisticsItems src/lib/statistics.ts"]
        DesktopPie["Desktop PieChart src/components/desktop/PieChart.vue"]
        MobileTrendsBar["TrendsBarChart src/components/mobile/TrendsBarChart.vue"]
    end

    TrendProc --> RawTrend
    AssetProc --> RawAsset
    RawTrend -->|"processed by"| PageBase
    RawAsset -->|"processed by"| PageBase
    PageBase -->|"uses"| DateLib
    PageBase -->|"uses"| SortLib
    PageBase -->|"supplies items"| DesktopPie
    PageBase -->|"supplies items"| MobileTrendsBar
```

Sources: [src/views/base/statistics/StatisticsTransactionPageBase.ts:25-82](), [src/lib/statistics.ts:29-111](), [src/components/base/PieChartBase.ts:40-100](), [src/components/desktop/PieChart.vue:2-5](), [src/components/mobile/TrendsBarChart.vue:33-114]()

### Core Processing Functions
- `sortStatisticsItems`: Sorts items based on `ChartSortingType` (DisplayOrder, Name, or Amount descending), tying breakers to display orders and localized names [src/lib/statistics.ts:29-70]().
- `getAllDateRangesByYearMonthRange`: Derives date range boundaries for trend and asset computations to establish continuous chart axes [src/lib/statistics.ts:97-111]().
- `usePieChartBase`: Computes valid items, paint percentages, and legend/display mappings for categorical breakdown charts [src/components/base/PieChartBase.ts:40-100]().

Sources: [src/lib/statistics.ts:29-111](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:25-82](), [src/components/base/PieChartBase.ts:40-100]()

---

## Visualization Integration

The presentation layer renders statistical analysis data using platform-specific components:
- **Desktop Pie/Axis Charts**: `PieChart.vue` and `RadarChart.vue` wrap Apache ECharts (`v-chart`), handling series configuration, tooltip formatters, color lookup using `getDisplayColor`, and dynamic layout transformations [src/components/desktop/PieChart.vue:2-194](), [src/components/desktop/RadarChart.vue:1-4]().
- **Mobile Pie & Trends Bar Charts**: Mobile components like `PieChart.vue` and `TrendsBarChart.vue` implement SVG calculations and Framework7 list items with custom CSS progress bars to visualize proportions on mobile devices [src/components/mobile/PieChart.vue:2-40](), [src/components/mobile/TrendsBarChart.vue:33-114]().

Sources: [src/components/desktop/PieChart.vue:2-194](), [src/components/desktop/RadarChart.vue:1-4](), [src/components/mobile/PieChart.vue:2-40](), [src/components/mobile/TrendsBarChart.vue:33-114]()

---

# Page: Chart Components and Visualization

# Chart Components and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/core/numeral.go](pkg/core/numeral.go)
- [src/components/base/AccountBalanceTrendsChartBase.ts](src/components/base/AccountBalanceTrendsChartBase.ts)
- [src/components/base/TrendsChartBase.ts](src/components/base/TrendsChartBase.ts)
- [src/components/desktop/AccountBalanceTrendsChart.vue](src/components/desktop/AccountBalanceTrendsChart.vue)
- [src/components/desktop/AxisChart.vue](src/components/desktop/AxisChart.vue)
- [src/components/desktop/CalendarHeatMapChart.vue](src/components/desktop/CalendarHeatMapChart.vue)
- [src/components/desktop/HeatMapChart.vue](src/components/desktop/HeatMapChart.vue)
- [src/components/desktop/HierarchyChart.vue](src/components/desktop/HierarchyChart.vue)
- [src/components/desktop/MonthlyIncomeAndExpenseChart.vue](src/components/desktop/MonthlyIncomeAndExpenseChart.vue)
- [src/components/desktop/TrendsChart.vue](src/components/desktop/TrendsChart.vue)
- [src/components/mobile/AccountBalanceTrendsBarChart.vue](src/components/mobile/AccountBalanceTrendsBarChart.vue)
- [src/components/mobile/TrendsBarChart.vue](src/components/mobile/TrendsBarChart.vue)
- [src/core/numeral.ts](src/core/numeral.ts)
- [src/lib/__tests__/numeral.test.ts](src/lib/__tests__/numeral.test.ts)
- [src/lib/numeral.ts](src/lib/numeral.ts)
- [src/lib/statistics.ts](src/lib/statistics.ts)
- [src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue](src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue)

</details>



This page documents the chart rendering system used in the Statistics subsystem, Insights Explorer, and Account Reconciliation. It covers chart component implementations, rendering techniques (Apache ECharts for desktop vs. SVG/Framework7 UI components for mobile), data transformation pipelines, and integration with the statistics store.

For the statistical analysis engine that generates data for these charts, see page 3.4.1.

---

## Chart Types and Analysis Modes

ezBookkeeping renders charts for multiple analysis types, including categorical analysis, trend analysis, asset trends, and account balance trends, as well as multi-dimensional analysis in the Insights Explorer.

| Analysis Type | Supported Chart Types | Desktop Implementation | Mobile Implementation |
|--------------|----------------------|------------------------|----------------------|
| **Categorical Analysis** | Pie, Bar, Radar, Sankey (Overview only) | ECharts via `v-chart` [src/components/desktop/AxisChart.vue:2-4]() | SVG + Framework7 lists [src/components/mobile/TrendsBarChart.vue:2-27]() |
| **Trend Analysis** | Line, Area, Column, Bubble | ECharts via `v-chart` [src/components/desktop/AxisChart.vue:2-4]() | SVG bars / F7 List [src/components/mobile/TrendsBarChart.vue:33-114]() |
| **Asset Trends** | Line, Area, Column | ECharts via `v-chart` [src/components/desktop/AxisChart.vue:2-4]() | SVG bars / F7 List [src/components/mobile/TrendsBarChart.vue:33-114]() |
| **Account Balance Trends** | Line, Area, Column, Boxplot, Candlestick | ECharts via `v-chart` [src/components/desktop/AccountBalanceTrendsChart.vue:2-4]() | F7 List + Progress Bars [src/components/mobile/TrendsBarChart.vue:33-114]() |
| **Insights Explorer** | Pie, Radar, Line, Area, Column, Bubble, Heatmap | ECharts via `v-chart` [src/components/desktop/AxisChart.vue:2-4]() | N/A (Desktop only) |

### Chart Type Enum Values

*   `TrendChartType`: `Line` (0), `Area` (1), `Column` (2), `Bubble` (3) [src/components/desktop/TrendsChart.vue:65-68]().
*   `AccountBalanceTrendChartType`: `Line` (0), `Area` (1), `Column` (2), `Boxplot` (3), `Candlestick` (4) [src/components/desktop/AccountBalanceTrendsChart.vue:26-26]().
*   `HierarchyChartDisplayType`: `treemap`, `sunburst` [src/components/desktop/HierarchyChart.vue:27-27]().

Sources: [src/components/desktop/TrendsChart.vue:65-68](), [src/components/desktop/AccountBalanceTrendsChart.vue:26-26](), [src/components/desktop/HierarchyChart.vue:27-27]()

---

## Component Architecture

### Component File Structure

**Desktop Components (ECharts-based):**
*   `src/components/desktop/PieChart.vue` - Pie chart using Apache ECharts.
*   `src/components/desktop/AxisChart.vue` - Multi-purpose component for Line, Area, Column, and Bubble charts [src/components/desktop/AxisChart.vue:1-199]().
*   `src/components/desktop/HeatMapChart.vue` - Heatmap visualization for multi-dimensional data [src/components/desktop/HeatMapChart.vue:1-206]().
*   `src/components/desktop/AccountBalanceTrendsChart.vue` - Specialized trends chart for account balances supporting Boxplot and Candlestick modes [src/components/desktop/AccountBalanceTrendsChart.vue:1-178]().
*   `src/components/desktop/HierarchyChart.vue` - Hierarchical data visualization (Treemap and Sunburst) [src/components/desktop/HierarchyChart.vue:1-215]().
*   `src/components/desktop/TrendsChart.vue` - Wrapper component for `AxisChart` specifically for trends [src/components/desktop/TrendsChart.vue:1-24]().
*   `src/components/desktop/MonthlyIncomeAndExpenseChart.vue` - Chart for monthly income and expense trends [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-22]().

**Mobile Components (SVG/Native UI):**
*   `src/components/mobile/TrendsBarChart.vue` - Trend visualization using Framework7 lists and progress bars [src/components/mobile/TrendsBarChart.vue:1-128]().

**Shared Base Logic:**
*   `src/components/base/TrendsChartBase.ts` - Date range aggregation and trend processing.
*   `src/components/base/AccountBalanceTrendsChartBase.ts` - Balance history calculations and statistical summaries [src/components/base/AccountBalanceTrendsChartBase.ts:1-161]().

### System Mapping: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TrendChart["Trend Chart"]
        AccountBalanceChart["Account Balance Trends Chart"]
        HeatMap["Heat Map Chart"]
        HierarchyView["Hierarchy Chart"]
        MonthlyChart["Monthly Income & Expense Chart"]
    end

    subgraph "CodeEntitySpace"
        DesktopTrends["src/components/desktop/TrendsChart.vue"]
        AxisRenderer["src/components/desktop/AxisChart.vue"]
        AccountBalTrends["src/components/desktop/AccountBalanceTrendsChart.vue"]
        HeatMapComp["src/components/desktop/HeatMapChart.vue"]
        HierarchyComp["src/components/desktop/HierarchyChart.vue"]
        MonthlyComp["src/components/desktop/MonthlyIncomeAndExpenseChart.vue"]
        MobileTrends["src/components/mobile/TrendsBarChart.vue"]
    end

    TrendChart --> DesktopTrends
    DesktopTrends --> AxisRenderer
    TrendChart --> MobileTrends
    AccountBalanceChart --> AccountBalTrends
    HeatMap --> HeatMapComp
    HierarchyView --> HierarchyComp
    MonthlyChart --> MonthlyComp
```
Sources: [src/components/desktop/TrendsChart.vue:1-24](), [src/components/desktop/AxisChart.vue:1-199](), [src/components/desktop/AccountBalanceTrendsChart.vue:1-178](), [src/components/desktop/HeatMapChart.vue:1-206](), [src/components/desktop/HierarchyChart.vue:1-215](), [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-22](), [src/components/mobile/TrendsBarChart.vue:1-128]()

---

## Data Transformation Pipeline & Sorting

Chart components receive raw statistical data from stores and transform it into rendering-specific structures via base composables and numerical formatters implemented using `BigDecimal` (`[src/core/numeral.ts:1-36]()`, `[src/lib/numeral.ts:1-201]()`).

### Rendering Data Flow

```mermaid
sequenceDiagram
    participant Store as "StatisticsStore"
    participant View as "Desktop/Mobile Page"
    participant Comp as "AxisChart.vue"
    participant Renderer as "v-chart / ECharts Engine"

    Store->>View: "Provide statistics items and Series data"
    View->>Comp: "Pass items and props via Vue props"
    Comp->>Comp: "Normalize BigDecimal values & compute series map"
    Comp->>Renderer: "Bind chartOptions and trigger autoresize render"
```
Sources: [src/components/desktop/AxisChart.vue:1-199](), [src/lib/numeral.ts:1-201]()

### Statistical Data Sorting
The utility function `sortStatisticsItems` handles ordering logic based on `ChartSortingType` (DisplayOrder, Name, or Value) [src/lib/statistics.ts:29-70](). This is used by chart wrappers and list views to ensure consistent presentation across series.

Sources: [src/lib/statistics.ts:29-70]()

---

## Desktop Chart Implementation (ECharts)

Desktop charts leverage Apache ECharts for rich, interactive visualizations via `v-chart` [src/components/desktop/AxisChart.vue:2-4]().

### AxisChart (Line, Area, Column, Bubble)
The `AxisChart.vue` component acts as a multi-purpose wrapper for ECharts axis-based series [src/components/desktop/AxisChart.vue:1-199]().
*   **100% Stacking:** Calculates percentages per category index to normalize the Y-axis when `oneHundredPercentStacked` is enabled [src/components/desktop/AxisChart.vue:185-190]().
*   **Bubble Size:** For bubble charts, `symbolSize` uses dataset values relative to the maximum amount [src/components/desktop/AxisChart.vue:51-51]().
*   **Tooltip Customization:** Formatter functions provide detailed tooltips including period-over-period metrics and custom columns [src/components/desktop/AxisChart.vue:92-94]().

### HeatMap Chart
`HeatMapChart.vue` visualizes values across categories and series on a grid [src/components/desktop/HeatMapChart.vue:87-128]().
*   **Visual Map:** Utilizes continuous color gradients mapped from `minValue` to `maxValue` [src/components/desktop/HeatMapChart.vue:184-196]().
*   **Dynamic Height:** Adjusts container height dynamically based on the number of series [src/components/desktop/HeatMapChart.vue:77-85]().

### Monthly Income and Expense Chart
`MonthlyIncomeAndExpenseChart.vue` displays comparative monthly income and expense trends [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-22]().
*   **Data Aggregation:** Iterates through `props.data` to populate monthly totals and handle negative/positive scaling for stacked or grouped display [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:100-139]().
*   **Tooltip Formatting:** Formats multi-series tooltips with currency symbols and hidden amount masking [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:145-169]().

Sources: [src/components/desktop/AxisChart.vue:1-199](), [src/components/desktop/HeatMapChart.vue:77-206](), [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-169]()

---

## Mobile Chart Implementation

Mobile charts prioritize touch-friendliness using Framework7 list components combined with responsive progress bars.

### TrendsBarChart
`TrendsBarChart.vue` provides categorical and chronological trend items using Framework7 list structures [src/components/mobile/TrendsBarChart.vue:33-114]().
*   **Virtual List Support:** Supports rendering large datasets efficiently via F7 virtual list bindings [src/components/mobile/TrendsBarChart.vue:49-52]().
*   **Multi-Percent Progress Bars:** Renders proportional breakdown bars for series items using `BigDecimal` division calculations [src/components/mobile/TrendsBarChart.vue:74-90]().

Sources: [src/components/mobile/TrendsBarChart.vue:1-128]()

---

## Summary Table: Visualization Components

| Component | Platform | Base Composable | Core Rendering Tech |
|-----------|----------|-----------------|---------------------|
| `TrendsChart` | Desktop | `useTrendsChartBase` | ECharts (line/area/column/bubble) [src/components/desktop/TrendsChart.vue:1-24]() |
| `AxisChart` | Desktop | N/A | ECharts (axis-based series) [src/components/desktop/AxisChart.vue:1-199]() |
| `HeatMapChart` | Desktop | N/A | ECharts (heatmap) [src/components/desktop/HeatMapChart.vue:1-206]() |
| `HierarchyChart` | Desktop | N/A | ECharts (treemap/sunburst) [src/components/desktop/HierarchyChart.vue:1-215]() |
| `MonthlyIncomeAndExpenseChart` | Desktop | N/A | ECharts (bar/line) [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-22]() |
| `AccountBalanceTrendsChart` | Desktop | `useAccountBalanceTrendsChartBase` | ECharts (line/area/boxplot/candlestick) [src/components/desktop/AccountBalanceTrendsChart.vue:1-178]() |
| `TrendsBarChart` | Mobile | `useTrendsChartBase` | Framework7 List + Progress Bars [src/components/mobile/TrendsBarChart.vue:1-128]() |

Sources: [src/components/desktop/TrendsChart.vue:1-24](), [src/components/desktop/AxisChart.vue:1-199](), [src/components/desktop/HeatMapChart.vue:1-206](), [src/components/desktop/HierarchyChart.vue:1-215](), [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-22](), [src/components/desktop/AccountBalanceTrendsChart.vue:1-178](), [src/components/mobile/TrendsBarChart.vue:1-128]()

---

# Page: Statistics Filters and Date Ranges

# Statistics Filters and Date Ranges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/MonthRangeSelectionBase.ts](src/components/base/MonthRangeSelectionBase.ts)
- [src/components/base/PieChartBase.ts](src/components/base/PieChartBase.ts)
- [src/components/desktop/AccountAndCategorySankeyChart.vue](src/components/desktop/AccountAndCategorySankeyChart.vue)
- [src/components/desktop/MonthRangeSelectionDialog.vue](src/components/desktop/MonthRangeSelectionDialog.vue)
- [src/components/desktop/MonthSelectionDialog.vue](src/components/desktop/MonthSelectionDialog.vue)
- [src/components/desktop/PieChart.vue](src/components/desktop/PieChart.vue)
- [src/components/desktop/RadarChart.vue](src/components/desktop/RadarChart.vue)
- [src/components/mobile/MonthRangeSelectionSheet.vue](src/components/mobile/MonthRangeSelectionSheet.vue)
- [src/components/mobile/MonthSelectionSheet.vue](src/components/mobile/MonthSelectionSheet.vue)
- [src/components/mobile/PieChart.vue](src/components/mobile/PieChart.vue)
- [src/stores/statistics.ts](src/stores/statistics.ts)
- [src/views/base/statistics/StatisticsTransactionPageBase.ts](src/views/base/statistics/StatisticsTransactionPageBase.ts)
- [src/views/desktop/statistics/TransactionPage.vue](src/views/desktop/statistics/TransactionPage.vue)
- [src/views/mobile/statistics/SettingsPage.vue](src/views/mobile/statistics/SettingsPage.vue)
- [src/views/mobile/statistics/TransactionPage.vue](src/views/mobile/statistics/TransactionPage.vue)

</details>



This page documents the filtering, date range selection, and data aggregation systems used in the statistics and analysis features of ezBookkeeping. These systems allow users to control which transactions are included in statistical analyses, how they are filtered by dimensions such as accounts, categories, tags, or amounts, and how they are grouped by time.

For information about the statistical analysis calculations themselves, see [3.4.1 Statistical Analysis Engine](). For chart rendering implementation, see [3.4.2 Chart Components and Visualization]().

---

## Overview

The statistics filtering system provides several primary dimensions of control over financial data:

1. **Analysis Type**: Categorical Analysis, Trend Analysis, or Asset Trends [src/views/desktop/statistics/TransactionPage.vue:5-9](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:69-74]().
2. **Date Ranges**: Define the time period for analysis (e.g., "This Month", "Last Year", custom ranges) [src/views/base/statistics/StatisticsTransactionPageBase.ts:68-78]().
3. **Chart Data Type**: Specific data subsets like Income, Expense, Account Total Assets, etc [src/views/desktop/statistics/TransactionPage.vue:47-56](), [src/views/mobile/statistics/TransactionPage.vue:16-59]().
4. **Sorting & Aggregation**: Control how data is ordered (by amount or name) and grouped over time (by day, month, or year) [src/views/desktop/statistics/TransactionPage.vue:35-46](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:79-81]().

Sources: [src/views/desktop/statistics/TransactionPage.vue:5-46](), [src/views/mobile/statistics/TransactionPage.vue:16-59](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:68-81]()

---

## Date Range Types and Enumeration

### DateRange Enumeration and Selection State

The system defines predefined date range types and options managed through core datetime definitions and store filters. The `TransactionStatisticsFilter` interface in `src/stores/statistics.ts` [src/stores/statistics.ts:159-179]() tracks date type boundaries (`categoricalChartDateType`, `trendChartDateType`, `assetTrendsChartDateType`) and specific start/end timestamps or year-month identifiers.

Title: "Natural Language to Code Entity Mapping for Date Selection"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DateSelection["Date Selection"]
        TimeSelection["Time Selection"]
        RangeSelection["Range Selection"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        StatisticsTransactionBase["useStatisticsTransactionPageBase"]
        MonthRangeSelectionDialog["MonthRangeSelectionDialog"]
        MonthRangeSelectionSheet["MonthRangeSelectionSheet"]
        StatisticsStore["useStatisticsStore"]
    end

    DateSelection --- StatisticsTransactionBase
    TimeSelection --- StatisticsStore
    RangeSelection --- MonthRangeSelectionDialog
    RangeSelection --- MonthRangeSelectionSheet
```

Sources: [src/stores/statistics.ts:159-179](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:68-133](), [src/components/desktop/MonthRangeSelectionDialog.vue:2-30]()

### Desktop and Mobile Selection Implementation

The statistics UI provides platform-specific components backed by shared composables:
* **Desktop Selection**: Uses `MonthRangeSelectionDialog` [src/components/desktop/MonthRangeSelectionDialog.vue:2-30]() and `MonthSelectionDialog` [src/components/desktop/MonthSelectionDialog.vue:2-23]() for year-month boundaries, interfacing with `useMonthRangeSelectionBase` [src/components/desktop/MonthRangeSelectionDialog.vue:58-59]() to validate and emit range changes.
* **Mobile Selection**: Mirrors month and date range selection logic via mobile dialogs/sheets while utilizing the unified `StatisticsTransactionFilter` state stored in `useStatisticsStore` [src/stores/statistics.ts:181-185]() and exposed through `useStatisticsTransactionPageBase` [src/views/base/statistics/StatisticsTransactionPageBase.ts:41-56]().

Sources: [src/components/desktop/MonthRangeSelectionDialog.vue:2-30](), [src/components/desktop/MonthSelectionDialog.vue:2-23](), [src/stores/statistics.ts:181-185](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:41-56]()

---

## Filter Settings and Component Architecture

Users can configure granular filter criteria across accounts, categories, tags, and amounts.

Title: "Natural Language to Code Entity Mapping for Filter Settings"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AccountFilter["Account Filtering"]
        CategoryFilter["Category Filtering"]
        StatisticsSettings["Statistics Settings"]
        DateRangeFilter["Date Range Filter Selection"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SettingsPage["SettingsPage"]
        TransactionStatisticsFilter["TransactionStatisticsFilter"]
        MonthRangeSelectionDialog["MonthRangeSelectionDialog"]
        StatisticsStore["useStatisticsStore"]
    end

    AccountFilter --- StatisticsStore
    CategoryFilter --- StatisticsStore
    StatisticsSettings --- SettingsPage
    DateRangeFilter --- MonthRangeSelectionDialog
    DateRangeFilter --- TransactionStatisticsFilter
```

Sources: [src/views/mobile/statistics/SettingsPage.vue:1-137](), [src/stores/statistics.ts:137-179](), [src/components/desktop/MonthRangeSelectionDialog.vue:2-30]()

### Filter Management Components & Settings
* **Statistics Settings (`SettingsPage.vue`)**: Manages user defaults for statistics, including default chart data types, default timezone types used for date range boundaries, keyword search matching modes, and default account/category filters [src/views/mobile/statistics/SettingsPage.vue:5-137]().
* **Account and Category Filters**: Stored directly within `TransactionStatisticsFilter` as `filterAccountIds` (`Record<string, boolean>`) and `filterCategoryIds` (`Record<string, boolean>`) [src/stores/statistics.ts:173-174]() to restrict transaction aggregation scopes.
* **Keyword and Match Mode Filtering**: Supports keyword search criteria (`keyword`) and matching behavior (`matchMode`) defined in `src/stores/statistics.ts` [src/stores/statistics.ts:154-155]().

Sources: [src/views/mobile/statistics/SettingsPage.vue:5-137](), [src/stores/statistics.ts:137-179]()

---

## Data Aggregation and Sorting

### Aggregation Types
For Trend Analysis and Asset Trends, data is aggregated at different time granularities using `ChartDateAggregationType` [src/views/base/statistics/StatisticsTransactionPageBase.ts:18-20]().

* **Day**: Granular tracking for daily asset balances and cash flow.
* **Week**: Grouping by calendar weeks.
* **Month**: Standard monthly aggregation for trend analysis.
* **Year**: Long-term financial tracking.

### Sorting Implementation
Categorical data sorting is managed via `ChartSortingType` [src/views/base/statistics/StatisticsTransactionPageBase.ts:17]() which includes ordering by transaction total values or alphabetical names.

Sources: [src/views/base/statistics/StatisticsTransactionPageBase.ts:17-20]()

---

# Page: Insights Explorer

# Insights Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/large_language_models.go](pkg/api/large_language_models.go)
- [pkg/models/large_language_model.go](pkg/models/large_language_model.go)
- [src/components/desktop/ConfirmDialog.vue](src/components/desktop/ConfirmDialog.vue)
- [src/components/desktop/CustomChart.vue](src/components/desktop/CustomChart.vue)
- [src/components/desktop/SnackBar.vue](src/components/desktop/SnackBar.vue)
- [src/components/desktop/ToggleButton.vue](src/components/desktop/ToggleButton.vue)
- [src/consts/import_transaction.ts](src/consts/import_transaction.ts)
- [src/core/explorer.ts](src/core/explorer.ts)
- [src/core/import_transaction.ts](src/core/import_transaction.ts)
- [src/models/explorer.ts](src/models/explorer.ts)
- [src/models/large_language_model.ts](src/models/large_language_model.ts)
- [src/stores/explorer.ts](src/stores/explorer.ts)
- [src/styles/desktop/override/_vuetify.scss](src/styles/desktop/override/_vuetify.scss)
- [src/styles/desktop/settings.scss](src/styles/desktop/settings.scss)
- [src/views/base/accounts/ReconciliationStatementPageBase.ts](src/views/base/accounts/ReconciliationStatementPageBase.ts)
- [src/views/base/explorer/ExplorerDataTablePageBase.ts](src/views/base/explorer/ExplorerDataTablePageBase.ts)
- [src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue](src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue)
- [src/views/desktop/insights/ExplorerPage.vue](src/views/desktop/insights/ExplorerPage.vue)
- [src/views/desktop/insights/dialogs/BatchDeleteDialog.vue](src/views/desktop/insights/dialogs/BatchDeleteDialog.vue)
- [src/views/desktop/insights/dialogs/TransactionListDialog.vue](src/views/desktop/insights/dialogs/TransactionListDialog.vue)
- [src/views/desktop/insights/tabs/ExplorerChartTab.vue](src/views/desktop/insights/tabs/ExplorerChartTab.vue)
- [src/views/desktop/insights/tabs/ExplorerDataTableTab.vue](src/views/desktop/insights/tabs/ExplorerDataTableTab.vue)
- [src/views/desktop/insights/tabs/ExplorerEditableDataTableTab.vue](src/views/desktop/insights/tabs/ExplorerEditableDataTableTab.vue)
- [src/views/desktop/insights/tabs/ExplorerQueryTab.vue](src/views/desktop/insights/tabs/ExplorerQueryTab.vue)
- [src/views/desktop/transactions/import/ImportDialog.vue](src/views/desktop/transactions/import/ImportDialog.vue)
- [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue](src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue)
- [src/views/desktop/transactions/import/tabs/ImportTransactionDefineColumnTab.vue](src/views/desktop/transactions/import/tabs/ImportTransactionDefineColumnTab.vue)
- [src/views/mobile/accounts/ReconciliationStatementPage.vue](src/views/mobile/accounts/ReconciliationStatementPage.vue)
- [templates/prompt/insights_explorer_custom_chart.tmpl](templates/prompt/insights_explorer_custom_chart.tmpl)

</details>



The Insights Explorer is an advanced analytical feature in ezBookkeeping designed for multi-dimensional transaction analysis. Unlike standard statistics, it allows users to define custom queries with complex logical conditions, pivot data across various dimensions (e.g., Time, Category, Account), and visualize results through interactive charts and data tables.

## System Architecture and Data Flow

The Insights Explorer operates as a client-side analytical engine that leverages `useExplorersStore` [src/stores/explorer.ts:181-188]() to manage state and perform data aggregation. It retrieves raw transaction data and applies user-defined query conditions and grouping logic to generate insights.

### Explorer Component Relationship

The following diagram illustrates the relationship between the UI components, the state management layer, and the underlying data models, bridging natural language concepts to concrete code entities.

**Insights Explorer Entity Map**
```mermaid
graph TD
    subgraph "Frontend_View_Space [src/views/desktop/insights/]"
        EP["ExplorerPage.vue"]
        EQT["ExplorerQueryTab.vue"]
        ECT["ExplorerChartTab.vue"]
        EDT["ExplorerDataTableTab.vue"]
        EEDT["ExplorerEditableDataTableTab.vue"]
    end

    subgraph "Code_Entity_Space"
        Store["useExplorersStore <br/> [src/stores/explorer.ts:181]"]
        Model["InsightsExplorer <br/> [src/models/explorer.ts:39]"]
        Core["TransactionExplorerDataDimension <br/> [src/core/explorer.ts:20]"]
        AxisChart["AxisChart.vue"]
        RadarChart["RadarChart.vue"]
        PieChart["PieChart.vue"]
    end

    subgraph "Data_Persistence"
        Service["services.insightsExplorer <br/> [src/lib/services.ts]"]
    end

    EP --> Store
    EQT --> Model
    ECT --> Core
    ECT --> AxisChart
    ECT --> RadarChart
    ECT --> PieChart
    EDT --> Store
    EEDT --> Store
    Store --> Service
    Model --> Store
```
Sources: [src/views/desktop/insights/ExplorerPage.vue:1-30](), [src/stores/explorer.ts:181-187](), [src/models/explorer.ts:39-41](), [src/views/desktop/insights/tabs/ExplorerChartTab.vue:1-88](), [src/views/desktop/insights/tabs/ExplorerDataTableTab.vue:1-16](), [src/lib/services.ts]()

---

## Data Dimension and Metrics

The explorer allows pivoting data based on several dimensions and calculating various metrics.

### Dimensions
Dimensions define how transactions are grouped for analysis. Supported types are defined in `TransactionExplorerDimensionType` [src/stores/explorer.ts:88-99]():
*   **Temporal**: Date-Time (`YYYY-MM-DD HH:mm:ss`), Year-Month-Day (`YYYY-MM-DD`), Year-Month (`YYYY-MM`), Year-Quarter (`YYYY-Q`), Year (`YYYY`) [src/stores/explorer.ts:89-93]().
*   **Categorical**: Transaction Type, Category, Account [src/stores/explorer.ts:94-96]().
*   **Numerical**: Amount [src/stores/explorer.ts:97]().
*   **Other**: Generic dimension for miscellaneous grouping [src/stores/explorer.ts:98]().

### Value Metrics
Metrics define the quantitative value calculated for each group, defined in `TransactionExplorerValueMetric` [src/core/explorer.ts:1-23]():
*   **Transaction Count**: Number of matching transactions.
*   **Amount-based**: Total Amount, Total Income, Total Expense, or Net Income.

Sources: [src/stores/explorer.ts:88-99](), [src/core/explorer.ts:1-23]()

---

## Query Engine and Condition Logic

The query engine supports complex boolean logic for filtering transactions. Each `InsightsExplorer` can contain multiple query rules [src/models/explorer.ts:39-41]().

### Condition Structure
Conditions are composed of a Field, an Operator, and a Value.

| Component | Code Entity | Examples |
| :--- | :--- | :--- |
| **Field** | `TransactionExplorerConditionField` [src/core/explorer.ts:48-71]() | Transaction Day of Week, Transaction Type, Category, Source Account, Amount, Tags, Description [src/core/explorer.ts:52-68]() |
| **Operator** | `TransactionExplorerConditionOperator` [src/core/explorer.ts:121-125]() | In, NotIn, GreaterThan, LessThan, Equals, NotEquals, Between, NotBetween, Contains, NotContains, StartsWith, EndsWith, RegexMatch [src/core/explorer.ts:125-135]() |
| **Relation** | `TransactionExplorerConditionRelation` [src/core/explorer.ts:6-13]() | And, Or, AndSub `and(`, OrSub `or(`, SubEnd `)` [src/core/explorer.ts:6-12]() |

**Query Logic Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Query_Space"
        UserQuery["UserDefinedRule"]
    end

    subgraph "Code_Entity_Space"
        Q["TransactionExplorerQuery"]
        C["TransactionExplorerCondition"]
        R["TransactionExplorerConditionRelation <br/> [src/core/explorer.ts:6]"]
        StoreFunc["buildInsightsExplorerMatchContext <br/> [src/stores/explorer.ts:200]"]
        MatchFunc["isTransactionMatch"]
    end

    UserQuery --> Q
    Q -->|contains| C
    C -->|linked_by| R
    StoreFunc -->|uses| Q
    Q --> MatchFunc
```
Sources: [src/stores/explorer.ts:200-212](), [src/core/explorer.ts:6-13](), [src/models/explorer.ts:39-41]()

---

## Visualization Components

The Insights Explorer provides several visualization modes managed in `ExplorerChartTab.vue` [src/views/desktop/insights/tabs/ExplorerChartTab.vue:1-101]().

### Chart Types
*   **Pie Chart**: Used for single-dimension distribution analysis [src/views/desktop/insights/tabs/ExplorerChartTab.vue:105-117]().
*   **Donut Chart**: A variation of the pie chart [src/views/desktop/insights/tabs/ExplorerChartTab.vue:105-117]().
*   **Nightingale Rose Chart**: Another variation of the pie chart, often used for cyclical data [src/views/desktop/insights/tabs/ExplorerChartTab.vue:105-117]().
*   **Axis Charts**: Includes Line, Area, Column (Bar), and Bubble charts [src/views/desktop/insights/tabs/ExplorerChartTab.vue:136-140]().
*   **Radar Chart**: Visualizes multi-variable data across axes.

### Data Table and Statistics
The `ExplorerDataTableTab.vue` provides a tabular view of filtered transactions with a detailed statistical summary [src/views/desktop/insights/tabs/ExplorerDataTableTab.vue:1-102]().
Calculated statistics (`InsightsExplorerTransactionStatisticData` [src/stores/explorer.ts:160-179]()) include:
*   **Central Tendency**: Average Amount, Median Amount [src/stores/explorer.ts:165-166]().
*   **Dispersion**: Variance, Standard Deviation, Range, Interquartile Range [src/stores/explorer.ts:175-176](), [src/stores/explorer.ts:170-171]().
*   **Distribution**: 90th Percentile (P90), Top 5 Amount Share, Transactions for 80% of Amount [src/stores/explorer.ts:169-174]().

### Batch Operations
The `ExplorerEditableDataTableTab.vue` enables bulk modifications to transactions identified via the query engine.
*   **Selection**: Supports Select All, Select None, and Invert Selection [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue:31-64]().
*   **Bulk Updates**: Supports batch updating categories, accounts, and tags [src/views/desktop/transactions/import/ImportDialog.vue:31-36]().
*   **Bulk Deletion**: Integrated for safe multi-record removal.

Sources: [src/views/desktop/insights/tabs/ExplorerChartTab.vue:1-140](), [src/views/desktop/insights/tabs/ExplorerDataTableTab.vue:1-102](), [src/stores/explorer.ts:160-179](), [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue:31-64](), [src/views/desktop/transactions/import/ImportDialog.vue:31-36]()

---

## Reconciliation and Statement Integration

The explorer logic and visualization patterns are shared with account reconciliation features like `ReconciliationStatementPage.vue` (mobile) and `ReconciliationStatementDialog.vue` (desktop) [src/views/mobile/accounts/ReconciliationStatementPage.vue:1-38](), [src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue:7-31]().

*   **Balance Trends**: Visualizes account balance changes over time using `allAccountBalanceTrendChartTypes` [src/views/base/accounts/ReconciliationStatementPageBase.ts:74-76]().
*   **Opening/Closing Balances**: Calculates reconciliation statements including opening balance, closing balance, and net cash flow [src/views/base/accounts/ReconciliationStatementPageBase.ts:140-143]().
*   **Mark as Reconciled**: Allows updating the `lastReconciledTime` for an account based on the query range [src/views/base/accounts/ReconciliationStatementPageBase.ts:85-97]().

Sources: [src/views/mobile/accounts/ReconciliationStatementPage.vue:1-38](), [src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue:7-31](), [src/views/base/accounts/ReconciliationStatementPageBase.ts:39-143]()

---

## State Management (`useExplorersStore`)

The `useExplorersStore` is the central hub defined in `[src/stores/explorer.ts:181-188]()` for managing explorer configurations and processing results. It coordinates with other stores such as `useAccountsStore` and `useTransactionCategoriesStore` [src/stores/explorer.ts:181-187]().

### Key Functions
*   **`buildInsightsExplorerMatchContext`**: Creates a context for evaluating transaction matches (`[src/stores/explorer.ts:200-206]()`), specifically handling timezone logic for date-based conditions. It determines whether to use the transaction's specific UTC offset or the system default based on explorer timezone settings [src/stores/explorer.ts:204-206]().
*   **`InsightsExplorer.of`**: Factory method to create an explorer instance from an API response, ensuring default values for missing data [src/models/explorer.ts:39-41]().
*   **`CategoriedTransactions`**: Interface used to store transaction groups after applying dimension filters [src/stores/explorer.ts:122-124]().

Sources: [src/stores/explorer.ts:181-212](), [src/models/explorer.ts:39-41]()

---

# Page: Overview Dashboard and Widgets

# Overview Dashboard and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/ItemIconBase.ts](src/components/base/ItemIconBase.ts)
- [src/components/base/MonthlyTrendsChartBase.ts](src/components/base/MonthlyTrendsChartBase.ts)
- [src/components/common/DateTimePicker.vue](src/components/common/DateTimePicker.vue)
- [src/components/common/MonthPicker.vue](src/components/common/MonthPicker.vue)
- [src/components/common/TransactionCalendar.vue](src/components/common/TransactionCalendar.vue)
- [src/consts/color.ts](src/consts/color.ts)
- [src/consts/overview_layout.ts](src/consts/overview_layout.ts)
- [src/core/overview_layout.ts](src/core/overview_layout.ts)
- [src/lib/__tests__/color.test.ts](src/lib/__tests__/color.test.ts)
- [src/lib/__tests__/overview_layout.test.ts](src/lib/__tests__/overview_layout.test.ts)
- [src/lib/color.ts](src/lib/color.ts)
- [src/lib/overview_layout.ts](src/lib/overview_layout.ts)
- [src/stores/__tests__/overview.test.ts](src/stores/__tests__/overview.test.ts)
- [src/stores/overview.ts](src/stores/overview.ts)
- [src/styles/desktop/components/_overview-widget.scss](src/styles/desktop/components/_overview-widget.scss)
- [src/styles/desktop/components/_overview.scss](src/styles/desktop/components/_overview.scss)
- [src/styles/desktop/components/_transaction-calendar.scss](src/styles/desktop/components/_transaction-calendar.scss)
- [src/styles/desktop/override/_vue-datepicker.scss](src/styles/desktop/override/_vue-datepicker.scss)
- [src/styles/mobile/components/_statistics-list.scss](src/styles/mobile/components/_statistics-list.scss)
- [src/styles/mobile/components/_transaction-calendar.scss](src/styles/mobile/components/_transaction-calendar.scss)
- [src/styles/mobile/override/_vue-datepicker.scss](src/styles/mobile/override/_vue-datepicker.scss)
- [src/styles/mobile/utilities/_helpers.scss](src/styles/mobile/utilities/_helpers.scss)
- [src/views/base/overview/AssetSummaryWidgetBase.ts](src/views/base/overview/AssetSummaryWidgetBase.ts)
- [src/views/base/overview/ExpenseCategoryRankingWidgetBase.ts](src/views/base/overview/ExpenseCategoryRankingWidgetBase.ts)
- [src/views/base/overview/TransactionCalendarWidgetBase.ts](src/views/base/overview/TransactionCalendarWidgetBase.ts)
- [src/views/desktop/HomePage.vue](src/views/desktop/HomePage.vue)
- [src/views/desktop/overview/LayoutEditorPage.vue](src/views/desktop/overview/LayoutEditorPage.vue)
- [src/views/desktop/overview/OverviewDashboard.vue](src/views/desktop/overview/OverviewDashboard.vue)
- [src/views/desktop/overview/OverviewWidget.vue](src/views/desktop/overview/OverviewWidget.vue)
- [src/views/desktop/overview/dialogs/WidgetSettingsDialog.vue](src/views/desktop/overview/dialogs/WidgetSettingsDialog.vue)
- [src/views/desktop/overview/widgets/AccountBalanceListWidget.vue](src/views/desktop/overview/widgets/AccountBalanceListWidget.vue)
- [src/views/desktop/overview/widgets/AssetSummaryWidget.vue](src/views/desktop/overview/widgets/AssetSummaryWidget.vue)
- [src/views/desktop/overview/widgets/ExpenseCategoryRankingWidget.vue](src/views/desktop/overview/widgets/ExpenseCategoryRankingWidget.vue)
- [src/views/desktop/overview/widgets/IncomeExpenseTrendWidget.vue](src/views/desktop/overview/widgets/IncomeExpenseTrendWidget.vue)
- [src/views/desktop/overview/widgets/MonthlyExpenseOverviewWidget.vue](src/views/desktop/overview/widgets/MonthlyExpenseOverviewWidget.vue)
- [src/views/desktop/overview/widgets/MonthlyExpenseProgressWidget.vue](src/views/desktop/overview/widgets/MonthlyExpenseProgressWidget.vue)
- [src/views/desktop/overview/widgets/PeriodIncomeExpenseWidget.vue](src/views/desktop/overview/widgets/PeriodIncomeExpenseWidget.vue)
- [src/views/desktop/overview/widgets/PeriodNetIncomeAndSavingsRateWidget.vue](src/views/desktop/overview/widgets/PeriodNetIncomeAndSavingsRateWidget.vue)
- [src/views/desktop/overview/widgets/TransactionCalendarWidget.vue](src/views/desktop/overview/widgets/TransactionCalendarWidget.vue)
- [src/views/desktop/settings/SettingsPageLayout.vue](src/views/desktop/settings/SettingsPageLayout.vue)
- [src/views/desktop/users/DataManagementPage.vue](src/views/desktop/users/DataManagementPage.vue)
- [src/views/mobile/HomePage.vue](src/views/mobile/HomePage.vue)
- [src/views/mobile/overview/LayoutEditorPage.vue](src/views/mobile/overview/LayoutEditorPage.vue)
- [src/views/mobile/overview/OverviewDashboard.vue](src/views/mobile/overview/OverviewDashboard.vue)
- [src/views/mobile/overview/OverviewWidget.vue](src/views/mobile/overview/OverviewWidget.vue)
- [src/views/mobile/overview/WidgetSettingsPopup.vue](src/views/mobile/overview/WidgetSettingsPopup.vue)
- [src/views/mobile/overview/widgets/AccountBalanceListWidget.vue](src/views/mobile/overview/widgets/AccountBalanceListWidget.vue)
- [src/views/mobile/overview/widgets/AddTransactionButtonWidget.vue](src/views/mobile/overview/widgets/AddTransactionButtonWidget.vue)
- [src/views/mobile/overview/widgets/AssetSummaryWidget.vue](src/views/mobile/overview/widgets/AssetSummaryWidget.vue)
- [src/views/mobile/overview/widgets/ExpenseCategoryRankingWidget.vue](src/views/mobile/overview/widgets/ExpenseCategoryRankingWidget.vue)
- [src/views/mobile/overview/widgets/MonthlyExpenseOverviewWidget.vue](src/views/mobile/overview/widgets/MonthlyExpenseOverviewWidget.vue)
- [src/views/mobile/overview/widgets/MonthlyExpenseProgressWidget.vue](src/views/mobile/overview/widgets/MonthlyExpenseProgressWidget.vue)
- [src/views/mobile/overview/widgets/PeriodNetIncomeAndSavingsRateWidget.vue](src/views/mobile/overview/widgets/PeriodNetIncomeAndSavingsRateWidget.vue)
- [src/views/mobile/overview/widgets/TransactionCalendarWidget.vue](src/views/mobile/overview/widgets/TransactionCalendarWidget.vue)

</details>



This page provides detailed technical documentation on the Overview Dashboard feature of ezBookkeeping, available in both desktop and mobile versions. It covers the widget layout editor, the catalog of available widgets (such as account balances, net assets trend, expense ranking, monthly progress, and transaction calendar), and the mechanisms for persisting user customizations of the dashboard layout.

---

## 1. Purpose and Scope

The Overview Dashboard serves as the application's home page where users get a consolidated snapshot of their financial data through highly configurable widgets. Users can add, arrange, configure, and persist widgets to tailor the overview experience to their needs. This page focuses on:

- The architecture and implementation of the dashboard and widgets.
- The widget catalog and their specific data requirements.
- The widget layout editor functionality.
- The saving and loading of dashboard layouts.
- The interaction and data flow involving stores and components for dashboard rendering.

Sources:  
[src/views/desktop/HomePage.vue:1-147](),  
[src/views/mobile/HomePage.vue:1-68]()

---

## 2. Widget Catalog and Types

ezBookkeeping supports a range of overview widgets providing various financial insights. These widgets are enumerated in the `OverviewWidgetType` enum (`src/core/overview_layout.ts`) and are defined separately for desktop and mobile with layout constraints and data requirements.

### Key Widget Types

- **AssetSummary**: Summary of total assets.
- **AccountBalanceList**: Shows balances of selected accounts.
- **CurrentMonthOverview**: Income and expense overview of the current month.
- **CurrentMonthExpenseProgress**: Expense progress bar for the current month.
- **PeriodIncomeExpense**: Income and expense over a selectable period.
- **PeriodNetIncomeAndSavingsRate**: Net income and savings rate over a period.
- **IncomeExpenseTrend**: Trend chart of income vs. expenses (desktop only).
- **NetAssetsTrend**: Trend chart of net assets over time.
- **ExpenseCategoryRanking**: Ranking of expense categories by amount.
- **RecentTransactions**: List of recent transactions filtered by criteria.
- **TransactionCalendar**: Calendar view showing transactions by date.
- **TransactionCalendarHeatmap**: Heatmap calendar of transaction volume (desktop only).

Each widget defines `dataRequirements` specifying which data slices must be loaded upfront to render it efficiently.

### Widget Definitions

Widget type metadata and layout defaults are found in `DESKTOP_OVERVIEW_WIDGET_DEFINITIONS` (`src/consts/overview_layout.ts:58-196`) and mobile equivalents. These definitions include:

- Supported settings (e.g., title, color, filters).
- Default, minimum sizes (width and height).
- Data requirements (e.g., accounts, transaction overviews).
- For desktop, explicit grid layout constraints with x/y position and size.

Example of widget definition snippet for `AccountBalanceList` (desktop):

```ts
{
    type: OverviewWidgetType.AccountBalanceList,
    name: 'Account Balance List',
    supportsSettings: [ /* settings like accountIds, itemCount, sortBy */ ],
    defaultSettings: {
        accountIds: [],
        itemCount: 4,
        sortBy: 'displayOrder',
        alwaysShowAmount: false
    },
    defaultWidth: 3,
    defaultHeight: 3,
    minWidth: 2,
    minHeight: 3,
    dataRequirements: [OverviewWidgetDataRequirement.Accounts]
}
```

These metadata drive the editor UI and data loading behavior.

Sources:  
[src/consts/overview_layout.ts:58-196](),  
[src/core/overview_layout.ts]()

---

## 3. Widget Layout Model and Persistence

### Layout Data Structures

Layout differs between desktop and mobile:

- **DesktopOverviewLayout**: Contains an array of `DesktopOverviewWidgetLayout` objects, each with:
  - `id`: unique ID string.
  - `type`: widget type string.
  - Grid position and size: `x`, `y`, `w`, `h`.
  - `settings`: key-value map for user configuration.

- **MobileOverviewLayout**: Contains an array of `MobileOverviewWidgetLayout` objects, each with:
  - `id`: unique ID.
  - `type`: widget type.
  - `settings`: user settings.
  
Mobile layouts do not specify explicit grid positions; they render as stacked or flex layouts.

### Layout Parsing and Normalization

User layouts are stored as JSON strings in the `appSettings` reactive store. Parsing and validation occur via utility functions (`src/lib/overview_layout.ts`).

### Persistence

Layout JSON is saved and loaded via the `SettingsStore` (`useSettingsStore`):
- Desktop and mobile layouts are stored separately as `desktopOverviewPageLayout` and `mobileOverviewPageLayout`.
- On app start or dashboard load, layouts are parsed and applied.
- The layout editor triggers save operations after user commits changes.

Sources:  
[src/core/overview_layout.ts](),  
[src/views/desktop/HomePage.vue:50-57](),  
[src/views/mobile/HomePage.vue:137-144](),  
[src/views/desktop/overview/LayoutEditorPage.vue:1-156](),  
[src/views/mobile/overview/LayoutEditorPage.vue:1-124]()

---

## 4. Overview Dashboard Components

### Desktop: `src/views/desktop/overview/OverviewDashboard.vue`
- Renders the dashboard grid using CSS grid with fixed row height and dynamic rows (`src/views/desktop/overview/OverviewDashboard.vue:131-135`).
- Widgets are rendered inside `.overview-dashboard-item` divs positioned using CSS grid-column/row based on coordinates (`src/views/desktop/overview/OverviewDashboard.vue:7-40`).
- Supports editing mode with drag-and-drop repositioning and resizing (`src/views/desktop/overview/OverviewDashboard.vue:1-287`).
- Widget toolbar provides access to settings, duplication, and deletion (`src/views/desktop/overview/OverviewDashboard.vue:15-39`).

### Mobile: `src/views/mobile/overview/OverviewDashboard.vue`
- Renders widgets in a vertical list stack (no grid coordinates).
- Supports editing mode for reordering with a sortable list.
- Adapted for limited screen real estate.

Sources:  
[src/views/desktop/overview/OverviewDashboard.vue:1-160](),  
[src/styles/desktop/components/_overview.scss:1-121]()

---

## 5. Widget Rendering: `OverviewWidget.vue`

Desktop and mobile have separate widget containers (`src/views/desktop/overview/OverviewWidget.vue:1-80`, `src/views/mobile/overview/OverviewWidget.vue:1-71`) but share similar conditional rendering logic:
- The widget type is checked against `OverviewWidgetType`, and the corresponding specialized component is rendered.
- Widget props include all relevant settings and loading state.
- Event handlers are wired for navigation from widgets to other pages.

Sources:  
[src/views/desktop/overview/OverviewWidget.vue:1-95](),  
[src/views/mobile/overview/OverviewWidget.vue:1-104]()

---

## 6. Widget Layout Editor

The layout editor allows users to add, remove, configure, and reorder widgets, as well as export/import layouts as JSON.
- Desktop editor: `src/views/desktop/overview/LayoutEditorPage.vue:1-156`
- Mobile editor: `src/views/mobile/overview/LayoutEditorPage.vue:1-124`
- Widget settings popup/dialog: `src/views/mobile/overview/WidgetSettingsPopup.vue:1-105`, `src/views/desktop/overview/dialogs/WidgetSettingsDialog.vue:1-92`

The editor manages a draft copy (`draftLayout`) of the current layout. On save, the layout is serialized and persisted to the settings store.

Sources:  
[src/views/desktop/overview/LayoutEditorPage.vue:1-156](),  
[src/views/mobile/overview/LayoutEditorPage.vue:1-124](),  
[src/views/mobile/overview/WidgetSettingsPopup.vue:1-105](),  
[src/views/desktop/overview/dialogs/WidgetSettingsDialog.vue:1-92]()

---

## 7. Data Flow and Loading

### Data Requirements Aggregation
Before rendering the dashboard, system utilities aggregate data requirements from all widgets in the active layout (`src/views/desktop/HomePage.vue:70-123`, `src/stores/overview.ts:1-191`).

### Store Data Loading
The `useOverviewStore` (`src/stores/overview.ts:137-191`) provides composable data loading methods (`loadTransactionOverview`, `loadTransactionCategoryStatistics`, `loadTransactionAssetTrends`, `loadRecentTransactions`, `loadCurrentMonthTransactions`, `loadTransactionDailyAmounts`). HomePage components invoke these methods based on aggregated requirements.

Sources:  
[src/stores/overview.ts:1-191](),  
[src/views/desktop/HomePage.vue:68-140](),  
[src/views/mobile/HomePage.vue:120-138]()

---

## 8. Interaction Summary Diagram: Natural Language to Code Entities

Title: "Overview Dashboard Data Flow and Initialization"
```mermaid
flowchart TD
    A["User opens Overview Dashboard"] --> B{"Determine Platform"}
    B -- "Desktop" --> C["src/views/desktop/HomePage.vue"]
    B -- "Mobile" --> D["src/views/mobile/HomePage.vue"]
    C --> E["Parse & Apply Desktop Layout from useSettingsStore()"]
    D --> F["Parse & Apply Mobile Layout from useSettingsStore()"]
    E --> G["Get requirements via getOverviewDataRequirements()"]
    F --> H["Get requirements via getOverviewDataRequirements()"]
    G --> I["Invoke useOverviewStore() loading methods"]
    H --> I
    I --> J["Fetch data via src/lib/services.ts & backend API"]
    J --> K["Widgets consume reactive state from useOverviewStore()"]
    K --> L["src/views/desktop/overview/OverviewDashboard.vue renders layout grid/list"]
    L --> M["src/views/desktop/overview/OverviewWidget.vue selects specialized widget child component"]
```

Sources:  
[src/views/desktop/HomePage.vue:42-147](),  
[src/views/mobile/HomePage.vue:80-144](),  
[src/stores/overview.ts:1-191]()

---

## 9. Widget Layout Editor and Persistence Workflow Diagram

Title: "Widget Layout Editor and Persistence Workflow"
```mermaid
flowchart TD
    A["User opens src/views/desktop/overview/LayoutEditorPage.vue"] --> B["Clone initial layout to draftLayout"]
    B --> C["User adds, removes, reorders, or configures widgets"]
    C --> D["src/views/mobile/overview/WidgetSettingsPopup.vue or src/views/desktop/overview/dialogs/WidgetSettingsDialog.vue updates widget settings"]
    D --> C
    C --> E["User triggers Save action"]
    E --> F["Normalize and validate layout via src/lib/overview_layout.ts"]
    F --> G["Serialize layout to JSON string"]
    G --> H["Save to useSettingsStore()"]
    H --> I["Settings persisted to server and reloaded on dashboard"]
```

Sources:  
[src/views/desktop/overview/LayoutEditorPage.vue:50-156](),  
[src/views/mobile/overview/LayoutEditorPage.vue:1-124](),  
[src/views/mobile/overview/WidgetSettingsPopup.vue:1-105]()

---

## 10. Summary Table of Key Components and Roles

| Component / File | Role / Description |
|------------------|-------------------|
| `src/views/desktop/HomePage.vue` | Desktop app home page entry, applies desktop layout and triggers data loading |
| `src/views/mobile/HomePage.vue` | Mobile app home page entry, applies mobile layout and triggers data loading |
| `src/views/desktop/overview/LayoutEditorPage.vue` | Desktop layout editor for managing dashboard widgets |
| `src/views/mobile/overview/LayoutEditorPage.vue` | Mobile layout editor for managing dashboard widgets |
| `src/views/desktop/overview/OverviewDashboard.vue` | Desktop overview dashboard grid container with editing support |
| `src/views/mobile/overview/OverviewDashboard.vue` | Mobile overview dashboard list container with editing support |
| `src/views/desktop/overview/OverviewWidget.vue` | Desktop widget router component |
| `src/views/mobile/overview/OverviewWidget.vue` | Mobile widget router component |
| `src/stores/overview.ts` | Pinia store handling widget data aggregation and fetching |
| `src/consts/overview_layout.ts` | Widget type definitions, metadata, and default settings |
| `src/core/overview_layout.ts` | Layout TypeScript interfaces and enums |
| `src/views/mobile/overview/WidgetSettingsPopup.vue` | Mobile popup for widget settings |

Sources:  
[src/views/desktop/HomePage.vue:1-147](),  
[src/views/mobile/HomePage.vue:1-68](),  
[src/stores/overview.ts:1-191](),  
[src/consts/overview_layout.ts:58-196](),  
[src/core/overview_layout.ts]()

---

## 11. Conclusion

The Overview Dashboard provides a flexible, modular architecture for users to organize financial insights across desktop and mobile platforms. Utilizing Pinia stores (`useOverviewStore`, `useSettingsStore`), metadata-driven widget definitions (`DESKTOP_OVERVIEW_WIDGET_DEFINITIONS`), and persistent JSON serialization, the dashboard ensures a consistent and reactive user experience.

---

# Page: User System

# User System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/user_data.go](cmd/user_data.go)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/users.go](pkg/services/users.go)
- [src/models/user.ts](src/models/user.ts)
- [src/stores/user.ts](src/stores/user.ts)
- [src/views/base/SignupPageBase.ts](src/views/base/SignupPageBase.ts)

</details>



## Purpose and Scope

The User System manages all aspects of user accounts in ezBookkeeping, including registration, authentication, profile management, data operations, and security features [pkg/models/user.go:90-128](), [pkg/services/users.go:30-57](). This document provides a high-level overview of the user subsystem architecture and how frontend components, backend services, and CLI administrative tools coordinate [pkg/api/users.go:21-47](), [pkg/cli/user_data.go:23-50]().

As a parent page, this document introduces sub-topics concisely and links to detailed child pages:
- [Authentication and Authorization](#4.1) — Authentication flows, internal auth, OAuth2, 2FA, and application lock mechanisms
- [User Profile Management](#4.2) — User profile settings including language, currency, timezone, and display preferences
- [User Data Management](#4.3) — Data export, statistics viewing, and data clearing operations with security confirmations
- [Avatar Management](#4.4) — Avatar upload, storage, and display system including cache-busting mechanisms
- [Feature Restrictions and Permissions](#4.5) — Feature restriction system allowing granular control over user capabilities
- [Session and Token Management](#4.6) — JWT token lifecycle, refresh mechanisms, API/MCP tokens, and session revocation
- [Security Settings](#4.7) — Security features including PIN codes, WebAuthn, two-factor authentication, and application lock
- [Cloud Settings Sync](#4.8) — Cloud settings synchronization persisting user preferences across devices via the server

Sources: [pkg/models/user.go:90-128](), [pkg/services/users.go:30-57]()

## User Data Model

The user data model covers authentication credentials, regional preferences, and formatting options. The core entity is defined by the `models.User` struct [pkg/models/user.go:90-128]().

**Core User Model (`models.User`)**
[pkg/models/user.go:90-128]()

The `User` struct contains:
- **Authentication fields**: `Uid`, `Username`, `Email`, `Password`, `Salt`, `EmailVerified`, `Disabled`, `Deleted` [pkg/models/user.go:91-96](), [pkg/models/user.go:121-123]()
- **Profile fields**: `Nickname`, `CustomAvatarType`, `DefaultAccountId`, `TransactionEditScope` [pkg/models/user.go:94-100]()
- **Localization settings**: `Language`, `DefaultCurrency`, `FirstDayOfWeek`, `FiscalYearStart` [pkg/models/user.go:101-104]()
- **Display preferences**: Calendar, date, time, currency, numeral system, and coordinate display types [pkg/models/user.go:105-117]()
- **UI customization**: `ExpenseAmountColor`, `IncomeAmountColor` [pkg/models/user.go:118-119]()
- **Security & Restrictions**: `FeatureRestriction` [pkg/models/user.go:120-120]()
- **Timestamps**: `CreatedUnixTime`, `UpdatedUnixTime`, `DeletedUnixTime`, `LastLoginUnixTime` [pkg/models/user.go:124-127]()

**Transaction Edit Scope**
The `TransactionEditScope` enum restricts transaction modification rights based on time windows [pkg/models/user.go:16-25]():

| Scope Type | Description | Value |
|------------|-------------|-------|
| `TRANSACTION_EDIT_SCOPE_NONE` | Cannot edit any transactions | 0 |
| `TRANSACTION_EDIT_SCOPE_ALL` | Can edit all transactions | 1 |
| `TRANSACTION_EDIT_SCOPE_TODAY_OR_LATER` | Only today and future | 2 |
| `TRANSACTION_EDIT_SCOPE_LAST_24H_OR_LATER` | Last 24 hours and future | 3 |
| `TRANSACTION_EDIT_SCOPE_THIS_WEEK_OR_LATER` | Current week and future | 4 |
| `TRANSACTION_EDIT_SCOPE_THIS_MONTH_OR_LATER` | Current month and future | 5 |
| `TRANSACTION_EDIT_SCOPE_THIS_YEAR_OR_LATER` | Current year and future | 6 |
| `TRANSACTION_EDIT_SCOPE_LAST_RECONCILED_TIME_OR_LATER` | Based on account reconciliation | 7 |

Sources: [pkg/models/user.go:16-51](), [pkg/models/user.go:90-128]()

## System Architecture Overview

User management integrates reactive Pinia stores in the frontend with robust service layers and database entities in the backend [pkg/api/users.go:21-47](), [pkg/services/users.go:30-57]().

Title: "User System Component Interaction"
```mermaid
graph TB
    subgraph "Frontend Layer (Natural Language Space)"
        DesktopUI["DesktopUI"]
        MobileUI["MobileUI"]
        UserStore["useUserStore"]
    end
    
    subgraph "Backend API Layer (Code Entity Space)"
        UsersApi["UsersApi"]
        DataMgmtApi["DataManagementsApi"]
    end
    
    subgraph "Service Layer (Code Entity Space)"
        UserService["UserService"]
        TokenService["TokenService"]
        AccountService["AccountService"]
    end
    
    subgraph "CLI Layer (Code Entity Space)"
        UserDataCli["UserDataCli"]
        CliCommands["CliCommands"]
    end
    
    subgraph "Data Layer (Code Entity Space)"
        UserDB["UserDB"]
        Storage["Storage"]
    end
    
    DesktopUI --> UserStore
    MobileUI --> UserStore
    
    UserStore -->|HTTP| UsersApi
    UserStore -->|HTTP| DataMgmtApi
    
    CliCommands --> UserDataCli
    
    UsersApi --> UserService
    DataMgmtApi --> UserService
    UserDataCli --> UserService
    
    UserService --> UserDB
    UserService --> Storage
```
Sources: [pkg/api/users.go:21-47](), [pkg/services/users.go:30-57](), [pkg/cli/user_data.go:23-50](), [cmd/user_data.go:18-21]()

## Backend Service Architecture

The `UserService` manages all database interactions and core business logic for users, utilizing Xorm for ORM operations [pkg/services/users.go:30-56](). 

Key operations include `CreateUser` [pkg/services/users.go:185-233]() which handles salted password generation [pkg/services/users.go:207-219](), `GetUserById` [pkg/services/users.go:87-103]() for quick session lookups, and `UpdateUser` [pkg/services/users.go:235-258]() for profile changes.

Sources: [pkg/services/users.go:30-56](), [pkg/services/users.go:87-103](), [pkg/services/users.go:185-233](), [pkg/services/users.go:235-258]()

## High-Level Sub-Topic Overviews

### 4.1 Authentication and Authorization
Authentication handles credential validation across internal login, OAuth2 providers, and multi-factor verification workflows [pkg/api/users.go:50-151](). It issues session tokens and manages redirection when application locks trigger. For details, see [Authentication and Authorization](#4.1).

Sources: [pkg/api/users.go:50-151]()

### 4.2 User Profile Management
Users can customize regional, currency, and datetime display options [pkg/models/user.go:90-128](). Profiles link directly to locale definitions and account display preferences [src/stores/user.ts:44-163](). For details, see [User Profile Management](#4.2).

Sources: [pkg/models/user.go:90-128](), [src/stores/user.ts:44-163]()

### 4.3 User Data Management
Data operations include full entity statistics, CSV/TSV data exports, and complete account resets via data clearing routines [pkg/api/data_managements.go:62-171](). Security confirmations are enforced on destructive actions. For details, see [User Data Management](#4.3).

Sources: [pkg/api/data_managements.go:62-171]()

### 4.4 Avatar Management
The avatar system supports custom image uploads and storage backends with cache-busting identifiers to ensure fresh avatar delivery across desktop and mobile clients [pkg/services/users.go:141-183](). For details, see [Avatar Management](#4.4).

Sources: [pkg/services/users.go:141-183]()

### 4.5 Feature Restrictions and Permissions
Administrators can restrict specific user capabilities via bitwise flags stored in `FeatureRestriction`, controlling access to features globally or per user [pkg/models/user.go:120-120](), [cmd/user_data.go:124-179](). For details, see [Feature Restrictions and Permissions](#4.5).

Sources: [pkg/models/user.go:120-120](), [cmd/user_data.go:124-179]()

### 4.6 Session and Token Management
JWT tokens, refresh flows, API/MCP tokens, and active session lists are managed via `TokenService` [pkg/cli/user_data.go:30-31](). Old sessions can be explicitly revoked upon password changes or manual logout [pkg/cli/user_data.go:160-167](). For details, see [Session and Token Management](#4.6).

Sources: [pkg/cli/user_data.go:30-31](), [pkg/cli/user_data.go:160-167]()

### 4.7 Security Settings
Security features protect against unauthorized local access using PIN codes and hardware credentials for application unlocking and two-factor checks [pkg/api/users.go:154-201](). For details, see [Security Settings](#4.7).

Sources: [pkg/api/users.go:154-201]()

### 4.8 Cloud Settings Sync
Application preferences and UI settings are synchronized across devices through server-side persistence, ensuring a consistent user experience [pkg/models/user.go:90-128](). For details, see [Cloud Settings Sync](#4.8).

Sources: [pkg/models/user.go:90-128]()

## Administrative CLI Management

The `UserDataCli` toolset allows server administrators to manage users directly via command line flags [pkg/cli/user_data.go:22-33](), [cmd/user_data.go:18-21]().

Title: "CLI User Management Flow"
```mermaid
graph TD
    CliCommands["CliCommands"] --> UserDataCli["UserDataCli"]

    subgraph "UserDataCli Methods (Code Entity Space)"
        AddNewUser["AddNewUser"]
        ModifyUserPassword["ModifyUserPassword"]
    end

    UserDataCli --> UserService["UserService"]
    UserDataCli --> TokenService["TokenService"]
```
Sources: [pkg/cli/user_data.go:22-50](), [cmd/user_data.go:18-90]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pkg/api/oauth2_authentications.go](pkg/api/oauth2_authentications.go)
- [pkg/api/user_app_cloud_settings.go](pkg/api/user_app_cloud_settings.go)
- [pkg/api/user_external_auths.go](pkg/api/user_external_auths.go)
- [pkg/auth/oauth2/oauth2_authentication.go](pkg/auth/oauth2/oauth2_authentication.go)
- [pkg/auth/oauth2/provider/common/common_oauth2_provider.go](pkg/auth/oauth2/provider/common/common_oauth2_provider.go)
- [pkg/auth/oauth2/provider/gitea/gitea_oauth2_datasource.go](pkg/auth/oauth2/provider/gitea/gitea_oauth2_datasource.go)
- [pkg/auth/oauth2/provider/gitea/gitea_oauth2_datasource_test.go](pkg/auth/oauth2/provider/gitea/gitea_oauth2_datasource_test.go)
- [pkg/auth/oauth2/provider/github/github_oauth2_provider.go](pkg/auth/oauth2/provider/github/github_oauth2_provider.go)
- [pkg/auth/oauth2/provider/nextcloud/nextcloud_oauth2_datasource.go](pkg/auth/oauth2/provider/nextcloud/nextcloud_oauth2_datasource.go)
- [pkg/auth/oauth2/provider/nextcloud/nextcloud_oauth2_datasource_test.go](pkg/auth/oauth2/provider/nextcloud/nextcloud_oauth2_datasource_test.go)
- [pkg/auth/oauth2/provider/oauth2_provider.go](pkg/auth/oauth2/provider/oauth2_provider.go)
- [pkg/auth/oauth2/provider/oidc/oidc_provider.go](pkg/auth/oauth2/provider/oidc/oidc_provider.go)
- [pkg/core/user_external_auth_type.go](pkg/core/user_external_auth_type.go)
- [pkg/exchangerates/central_bank_of_malaysia_datasource_test.go](pkg/exchangerates/central_bank_of_malaysia_datasource_test.go)
- [pkg/exchangerates/common_http_exchange_rates_data_provider.go](pkg/exchangerates/common_http_exchange_rates_data_provider.go)
- [pkg/httpclient/http_client.go](pkg/httpclient/http_client.go)
- [pkg/llm/provider/common/common_http_large_language_model_provider.go](pkg/llm/provider/common/common_http_large_language_model_provider.go)
- [pkg/services/user_app_cloud_settings.go](pkg/services/user_app_cloud_settings.go)
- [pkg/storage/webdav_storage.go](pkg/storage/webdav_storage.go)
- [skills/ezbookkeeping/SKILL.md](skills/ezbookkeeping/SKILL.md)
- [skills/ezbookkeeping/scripts/ebktools.ps1](skills/ezbookkeeping/scripts/ebktools.ps1)
- [skills/ezbookkeeping/scripts/ebktools.sh](skills/ezbookkeeping/scripts/ebktools.sh)
- [src/DesktopApp.vue](src/DesktopApp.vue)
- [src/MobileApp.vue](src/MobileApp.vue)
- [src/consts/oauth2.ts](src/consts/oauth2.ts)
- [src/core/version.ts](src/core/version.ts)
- [src/index-main.ts](src/index-main.ts)
- [src/lib/version.ts](src/lib/version.ts)
- [src/lib/web.ts](src/lib/web.ts)
- [src/views/base/LoginPageBase.ts](src/views/base/LoginPageBase.ts)
- [src/views/base/UnlockPageBase.ts](src/views/base/UnlockPageBase.ts)
- [src/views/desktop/LoginPage.vue](src/views/desktop/LoginPage.vue)
- [src/views/desktop/OAuth2CallbackPage.vue](src/views/desktop/OAuth2CallbackPage.vue)
- [src/views/desktop/SignupPage.vue](src/views/desktop/SignupPage.vue)
- [src/views/desktop/UnlockPage.vue](src/views/desktop/UnlockPage.vue)
- [src/views/mobile/ApplicationLockPage.vue](src/views/mobile/ApplicationLockPage.vue)
- [src/views/mobile/LoginPage.vue](src/views/mobile/LoginPage.vue)
- [src/views/mobile/SettingsPage.vue](src/views/mobile/SettingsPage.vue)
- [src/views/mobile/SignupPage.vue](src/views/mobile/SignupPage.vue)
- [src/views/mobile/UnlockPage.vue](src/views/mobile/UnlockPage.vue)

</details>



This page documents the complete authentication and authorization subsystem in ezBookkeeping. It covers internal username/password authentication, OAuth2 third-party provider integrations, two-factor authentication (TOTP and backup recovery codes), and application lock mechanisms featuring PIN codes and WebAuthn hardware credentials.

---

## 1. System Components

The authentication architecture bridges backend Go APIs and frontend Vue 3 components across desktop and mobile platforms.

| Component Type | Name | Code Entity / File Path | Role |
|---|---|---|---|
| Backend API | `AuthorizationsApi` | `pkg/api/authorizations.go:19-30` | Handles user credential login, 2FA secondary verification, and logout endpoints. |
| Backend API | `OAuth2AuthenticationApi` | `pkg/api/oauth2_authentications.go:28-35` | Manages external OAuth2 provider redirection and callback processing. |
| Backend Service | `TokenService` | `pkg/services/tokens.go:30-45` | Issues, parses, and revokes JWT tokens and temporary verification tokens. |
| Backend Service | `TwoFactorAuthorizationService` | `pkg/services/twofactor_authorizations.go` | Manages TOTP secret generation, passcode validation, and backup codes. |
| Frontend View | Desktop Login | `src/views/desktop/LoginPage.vue:1-105` | Desktop authentication form supporting internal auth, 2FA inputs, and OAuth2. |
| Frontend View | Mobile Login | `src/views/mobile/LoginPage.vue:1-139` | Mobile authentication form mirroring desktop capabilities. |
| Frontend View | Desktop Unlock | `src/views/desktop/UnlockPage.vue:1-80` | Client-side application lock screen using PIN or WebAuthn. |
| Frontend View | Mobile Unlock | `src/views/mobile/UnlockPage.vue:1-56` | Mobile client-side application lock screen. |

Sources: `pkg/api/authorizations.go:19-30`, `pkg/api/oauth2_authentications.go:28-35`, `src/views/desktop/LoginPage.vue:1-105`, `src/views/mobile/LoginPage.vue:1-139`, `src/views/desktop/UnlockPage.vue:1-80`, `src/views/mobile/UnlockPage.vue:1-56`

---

## 2. Internal Login and Registration Flows

Internal authentication processes user submissions containing a username/email and password. The request enters `AuthorizationsApi.AuthorizeHandler`, which validates the input against stored password hashes via `UserService.GetUserByUsernameOrEmailAndPassword`.

### Internal Authentication and 2FA Code Flow Architecture

Title: "Internal Authentication and 2FA Code Flow Architecture"
```mermaid
sequenceDiagram
    participant LoginPageVue as "src/views/desktop/LoginPage.vue"
    participant AuthorizationsApi_AuthorizeHandler as "AuthorizationsApi.AuthorizeHandler"
    participant UserService_GetUser as "UserService.GetUserByUsernameOrEmailAndPassword"
    participant TwoFactorAuthorizationService_ExistsTwoFactorSetting as "TwoFactorAuthorizationService.ExistsTwoFactorSetting"
    participant TokenService_CreateToken as "TokenService.CreateToken"
    participant TwoFactorAuthenticationApi_TwoFactorAuthorizeHandler as "AuthorizationsApi.TwoFactorAuthorizeHandler"
    participant TwoFactorAuthorizationService_ValidateTwoFactorPasscode as "TwoFactorAuthorizationService.ValidateTwoFactorPasscode"

    LoginPageVue->>AuthorizationsApi_AuthorizeHandler: "AuthorizeHandler(c *core.WebContext)"
    AuthorizationsApi_AuthorizeHandler->>UserService_GetUser: "GetUserByUsernameOrEmailAndPassword(c, username, password)"
    UserService_GetUser-->>AuthorizationsApi_AuthorizeHandler: "User Object"
    AuthorizationsApi_AuthorizeHandler->>TwoFactorAuthorizationService_ExistsTwoFactorSetting: "ExistsTwoFactorSetting(c, uid)"
    
    alt "2FA is Enabled"
        TwoFactorAuthorizationService_ExistsTwoFactorSetting-->>AuthorizationsApi_AuthorizeHandler: "true"
        AuthorizationsApi_AuthorizeHandler->>TokenService_CreateToken: "CreateRequire2FAToken(c, user)"
        TokenService_CreateToken-->>AuthorizationsApi_AuthorizeHandler: "Temporary Require-2FA Token"
        AuthorizationsApi_AuthorizeHandler-->>LoginPageVue: "Return 2FA Challenge Response"
        LoginPageVue->>TwoFactorAuthenticationApi_TwoFactorAuthorizeHandler: "TwoFactorAuthorizeHandler(c *core.WebContext)"
        TwoFactorAuthenticationApi_TwoFactorAuthorizeHandler->>TwoFactorAuthorizationService_ValidateTwoFactorPasscode: "ValidateTwoFactorPasscode(c, passcode, secret)"
        TwoFactorAuthorizationService_ValidateTwoFactorPasscode-->>TwoFactorAuthenticationApi_TwoFactorAuthorizeHandler: "Passcode Valid"
        TwoFactorAuthenticationApi_TwoFactorAuthorizeHandler->>TokenService_CreateToken: "CreateToken(c, user)"
        TokenService_CreateToken-->>TwoFactorAuthenticationApi_TwoFactorAuthorizeHandler: "Normal JWT Token"
        TwoFactorAuthenticationApi_TwoFactorAuthorizeHandler-->>LoginPageVue: "Return Normal Session Token"
    else "2FA is Disabled"
        TwoFactorAuthorizationService_ExistsTwoFactorSetting-->>AuthorizationsApi_AuthorizeHandler: "false"
        AuthorizationsApi_AuthorizeHandler->>TokenService_CreateToken: "CreateToken(c, user)"
        TokenService_CreateToken-->>AuthorizationsApi_AuthorizeHandler: "Normal JWT Token"
        AuthorizationsApi_AuthorizeHandler-->>LoginPageVue: "Return Normal Session Token"
    end
```

Sources: `pkg/api/authorizations.go:60-187`, `pkg/services/tokens.go:84-94`, `src/views/desktop/LoginPage.vue:1-105`, `src/views/mobile/LoginPage.vue:1-139`

---

## 3. OAuth2 Authentication Subsystem

The `OAuth2AuthenticationApi` coordinates single sign-on (SSO) integrations with external providers (such as GitHub, Gitea, Nextcloud, and OIDC) [pkg/api/oauth2_authentications.go:28-35](). 

### OAuth2 Authentication Execution Architecture

Title: "OAuth2 Authentication Execution Architecture"
```mermaid
sequenceDiagram
    participant UserBrowser as "User Browser"
    participant LoginPageVue as "src/views/desktop/LoginPage.vue"
    participant OAuth2AuthenticationApi_LoginHandler as "OAuth2AuthenticationApi.LoginHandler"
    participant OAuth2AuthenticationApi_CallbackHandler as "OAuth2AuthenticationApi.CallbackHandler"
    participant OAuth2Provider_GetOAuth2AuthUrl as "oauth2.GetOAuth2AuthUrl"
    participant TokenService_CreateToken as "TokenService.CreateToken"

    UserBrowser->>LoginPageVue: "Click OAuth2 Login Button"
    LoginPageVue->>OAuth2AuthenticationApi_LoginHandler: "LoginHandler(c *core.WebContext)"
    OAuth2AuthenticationApi_LoginHandler->>OAuth2Provider_GetOAuth2AuthUrl: "GetOAuth2AuthUrl(c, state, verifier)"
    OAuth2Provider_GetOAuth2AuthUrl-->>OAuth2AuthenticationApi_LoginHandler: "External Provider Redirect URL"
    OAuth2AuthenticationApi_LoginHandler-->>UserBrowser: "Redirect to External Provider"
    UserBrowser->>OAuth2AuthenticationApi_CallbackHandler: "CallbackHandler(c *core.WebContext)"
    OAuth2AuthenticationApi_CallbackHandler->>TokenService_CreateToken: "CreateToken(c, user)"
    TokenService_CreateToken-->>OAuth2AuthenticationApi_CallbackHandler: "Normal JWT Token"
    OAuth2AuthenticationApi_CallbackHandler-->>UserBrowser: "Redirect to /desktop#/oauth2_callback?token=..."
```

Sources: `pkg/api/oauth2_authentications.go:55-124`, `src/views/desktop/LoginPage.vue:70-72`, `src/views/mobile/LoginPage.vue:69-72`

---

## 4. Two-Factor Authentication (2FA)

When a user account has 2FA enforced, initial password validation yields a temporary token with `core.USER_TOKEN_TYPE_REQUIRE_2FA` claims. The secondary verification handler evaluates either a 6-digit TOTP passcode or a single-use backup recovery code via `TwoFactorAuthorizationService`. Upon successful validation, `TokenService.CreateToken` generates a standard session token [pkg/services/tokens.go:84-88]().

Sources: `pkg/services/tokens.go:84-88`, `pkg/api/authorizations.go:171-187`, `src/views/desktop/LoginPage.vue:57-83`, `src/views/mobile/LoginPage.vue:115-139`

---

## 5. Application Lock and WebAuthn Unlock

Application lock is a client-side security feature that prompts for authentication when the application is re-focused or loaded, without invalidating the server-side JWT session token.

- **PIN Code Unlock:** Users enter a 6-digit PIN code validated locally on the client via `unlockTokenByPinCode` [src/views/desktop/UnlockPage.vue:26-28](), [src/views/mobile/UnlockPage.vue:140-166]().
- **WebAuthn Unlock:** Biometric or hardware security keys are supported via `verifyWebAuthnCredential` [src/lib/webauthn.ts](), invoked by `unlockByWebAuthn` [src/views/desktop/UnlockPage.vue:125-156](), [src/views/mobile/UnlockPage.vue:93-138]().

Sources: `src/views/desktop/UnlockPage.vue:1-80`, `src/views/mobile/UnlockPage.vue:1-56`, `src/lib/webauthn.ts`

---

# Page: User Profile Management

# User Profile Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/user_data.go](cmd/user_data.go)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/users.go](pkg/services/users.go)
- [src/components/base/FiscalYearStartSelectionBase.ts](src/components/base/FiscalYearStartSelectionBase.ts)
- [src/components/desktop/AmountInput.vue](src/components/desktop/AmountInput.vue)
- [src/components/desktop/CurrencySelect.vue](src/components/desktop/CurrencySelect.vue)
- [src/components/desktop/FiscalYearStartSelect.vue](src/components/desktop/FiscalYearStartSelect.vue)
- [src/components/desktop/LanguageSelect.vue](src/components/desktop/LanguageSelect.vue)
- [src/components/mobile/DateSelectionSheet.vue](src/components/mobile/DateSelectionSheet.vue)
- [src/components/mobile/FiscalYearStartSelectionSheet.vue](src/components/mobile/FiscalYearStartSelectionSheet.vue)
- [src/components/mobile/NumberPadSheet.vue](src/components/mobile/NumberPadSheet.vue)
- [src/lib/__tests__/evaluator.test.ts](src/lib/__tests__/evaluator.test.ts)
- [src/lib/evaluator.ts](src/lib/evaluator.ts)
- [src/styles/desktop/components/_setting-items.scss](src/styles/desktop/components/_setting-items.scss)
- [src/styles/desktop/index.scss](src/styles/desktop/index.scss)
- [src/views/base/accounts/AccountEditPageBase.ts](src/views/base/accounts/AccountEditPageBase.ts)
- [src/views/base/users/UserProfilePageBase.ts](src/views/base/users/UserProfilePageBase.ts)
- [src/views/desktop/accounts/list/dialogs/EditDialog.vue](src/views/desktop/accounts/list/dialogs/EditDialog.vue)
- [src/views/desktop/settings/StatisticsSettingPage.vue](src/views/desktop/settings/StatisticsSettingPage.vue)
- [src/views/desktop/users/UserBasicSettingPage.vue](src/views/desktop/users/UserBasicSettingPage.vue)
- [src/views/mobile/accounts/EditPage.vue](src/views/mobile/accounts/EditPage.vue)
- [src/views/mobile/users/UserProfilePage.vue](src/views/mobile/users/UserProfilePage.vue)

</details>



## Purpose and Scope

This document details the user profile management system within `ezBookkeeping`, enabling users to inspect and modify personal attributes, regional preferences, and formatting options. Core preferences encompass basic identification (email, nickname, default account), regional attributes (language, currency, first day of week, fiscal year start), date and time formatting, numeral/currency formatting systems, and display settings such as amount colors.

For authentication workflows, see [Authentication and Authorization](). For avatar management, see [Avatar Management](). For data maintenance, see [User Data Management](). For permission controls, see [Feature Restrictions and Permissions]().

Sources: [pkg/models/user.go:87-128](), [pkg/services/users.go:30-57](), [src/views/base/users/UserProfilePageBase.ts:1-50]()

---

## User Profile Data Structure

User profiles are stored in the database via the `User` struct and managed in the frontend via TypeScript object definitions. The database schema defines comprehensive configurations for localized displays and operational scopes.

### Core Data Models

| Field Category | Frontend Model Field | Backend Model Field (`pkg/models/user.go`) | Description |
|----------------|----------------------|--------------------------------------------|-------------|
| Identity | `username`, `email`, `nickname` | `Username`, `Email`, `Nickname` | User identifiers and metadata [pkg/models/user.go:91-94](), [src/models/user.ts:11-20](). |
| Account Defaults | `defaultAccountId` | `DefaultAccountId` | Default account ID for new records [pkg/models/user.go:98](), [src/models/user.ts:21](). |
| Transaction Scope | `transactionEditScope`, `useLastReconciledTime` | `TransactionEditScope`, `UseLastReconciledTime` | Transaction modification permissions [pkg/models/user.go:99-100](), [src/models/user.ts:22-23](). |
| Language/Region | `language`, `defaultCurrency`, `firstDayOfWeek`, `fiscalYearStart` | `Language`, `DefaultCurrency`, `FirstDayOfWeek`, `FiscalYearStart` | Regional formatting parameters [pkg/models/user.go:101-104](), [src/models/user.ts:24-27](). |
| Calendar Display | `calendarDisplayType`, `dateDisplayType` | `CalendarDisplayType`, `DateDisplayType` | Calendar system choices [pkg/models/user.go:105-106](), [src/models/user.ts:28-29](). |
| Date/Time Formats | `longDateFormat`, `shortDateFormat`, `longTimeFormat`, `shortTimeFormat`, `fiscalYearFormat` | `LongDateFormat`, `ShortDateFormat`, `LongTimeFormat`, `ShortTimeFormat`, `FiscalYearFormat` | Formatted output templates [pkg/models/user.go:107-111](), [src/models/user.ts:30-34](). |
| Number Formatting | `currencyDisplayType`, `numeralSystem`, `decimalSeparator`, `digitGroupingSymbol`, `digitGrouping` | `CurrencyDisplayType`, `NumeralSystem`, `DecimalSeparator`, `DigitGroupingSymbol`, `DigitGrouping` | Numerical and currency presentation rules [pkg/models/user.go:112-116](), [src/models/user.ts:35-39](). |
| Geographic | `coordinateDisplayType` | `CoordinateDisplayType` | Coordinate layout [pkg/models/user.go:117](), [src/models/user.ts:40](). |
| UI Preferences | `expenseAmountColor`, `incomeAmountColor` | `ExpenseAmountColor`, `IncomeAmountColor` | Amount coloring mode [pkg/models/user.go:118-119](), [src/models/user.ts:41-42](). |

Sources: [pkg/models/user.go:87-128](), [src/models/user.ts:11-45]()

---

## Frontend Architecture and Natural Language Mapping

User profile configuration bridges natural language requests from users to specific backend database entities through Vue composables and API controllers.

### Natural Language to Code Entity Mapping

Title: "Natural Language to Code Entity Mapping for User Profile Management"
```mermaid
graph LR
    subgraph Natural_Language_Space
        Profile["User Profile Settings"]
        Format["Formatting Preferences"]
    end

    subgraph Code_Entity_Space_Frontend
        UserStore["useUserStore<br/>src/stores/user.ts"]
        BaseLogic["useUserProfilePageBase<br/>src/views/base/users/UserProfilePageBase.ts"]
        UserModel["User Model<br/>src/models/user.ts"]
    end

    subgraph Code_Entity_Space_Backend
        UserAPI["UsersApi<br/>pkg/api/users.go"]
        UserService["UserService<br/>pkg/services/users.go"]
        DBModel["User Struct<br/>pkg/models/user.go"]
    end

    Profile --> UserStore
    Format --> BaseLogic
    UserStore --> UserModel
    UserModel -->|"JSON Payload"| UserAPI
    UserAPI --> UserService
    UserService --> DBModel
```
Sources: [pkg/models/user.go:87-128](), [pkg/services/users.go:30-57](), [src/models/user.ts:11-50](), [src/views/base/users/UserProfilePageBase.ts:21-50]()

### UI Integration Architecture

Title: "UI Integration Mapping for User Profile Settings"
```mermaid
graph TB
    subgraph Natural_Language_Space
        UIDisplay["Profile View and Editing"]
        FormValidation["Validation Rules"]
    end

    subgraph Code_Entity_Space_Frontend
        DesktopTab["UserBasicSettingPage.vue<br/>src/views/desktop/users/UserBasicSettingPage.vue"]
        MobilePage["UserProfilePage.vue<br/>src/views/mobile/users/UserProfilePage.vue"]
        BaseComposable["useUserProfilePageBase<br/>src/views/base/users/UserProfilePageBase.ts"]
        UserStore["useUserStore<br/>src/stores/user.ts"]
    end
    
    subgraph Code_Entity_Space_Backend
        BackendAPI["UsersApi.UserRegisterHandler"]
        UserService["UserService.UpdateUser"]
    end

    UIDisplay --> DesktopTab
    UIDisplay --> MobilePage
    DesktopTab --> BaseComposable
    MobilePage --> BaseComposable
    FormValidation --> BaseComposable
    BaseComposable --> UserStore
    UserStore -->|"API Call"| BackendAPI
    BackendAPI --> UserService
```
Sources: [pkg/api/users.go:49-151](), [pkg/services/users.go:235-258](), [src/views/base/users/UserProfilePageBase.ts:58-113](), [src/views/mobile/users/UserProfilePage.vue:1-103]()

---

## Profile Update Flow

The backend handles modifications via `UserService.UpdateUser`, updating specific database columns and managing token lifecycles if critical attributes like passwords or emails change.

Title: "User Profile Update Sequence Flow"
```mermaid
sequenceDiagram
    participant User
    participant Component as "Profile Component"
    participant BaseComposable as "useUserProfilePageBase"
    participant Store as "useUserStore"
    participant API as "UsersApi"
    participant Service as "UserService"
    
    User->>Component: "Modify profile fields"
    Component->>BaseComposable: "Update profile ref"
    BaseComposable->>BaseComposable: "Validate input values"
    
    User->>Component: "Click Save"
    
    alt Validation Passed
        Component->>Store: "updateUserProfile(newProfile)"
        Store->>API: "HTTP POST request"
        API->>Service: "UpdateUser(c, user, ...)"
        Service-->>API: "Result flags"
        API-->>Store: "Response payload"
        
        Store->>Store: "storeUserBasicInfo(result.user)"
        
        alt Language Changed
            Store->>Store: "setLanguage(newLanguage)"
        end
        
        Store-->>Component: "Success Notification"
    else Validation Failed
        Component->>Component: "Display validation error"
    end
```

**Key Update Behaviors:**

1.  **Email Modification:** If the email address changes, the backend resets `EmailVerified` to `false` via `UserService.UpdateUser` [pkg/services/users.go:235-258]().
2.  **Language Switch:** The `userStore` updates localized strings dynamically using `setLanguage` [src/views/base/users/UserProfilePageBase.ts:48]().
3.  **Password Revocation:** Password updates trigger token revocation logic to invalidate legacy sessions [pkg/cli/user_data.go:160-169]().

Sources: [pkg/cli/user_data.go:160-169](), [pkg/services/users.go:235-258](), [src/views/base/users/UserProfilePageBase.ts:48-64]()

---

## Profile Field Categories

### Basic Information

| Field | Type | Description |
|-------|------|-------------|
| Username | `string` | Read-only unique handle [src/models/user.ts:92](). |
| Email | `string` | User email contact [src/models/user.ts:93](). |
| Nickname | `string` | Friendly display name [src/models/user.ts:94](). |
| Default Account | `int64` | Identifier for default transaction account [src/models/user.ts:98](). |
| Transaction Edit Scope | `TransactionEditScope` | Scope limit for editing historical entries [src/models/user.ts:16-25](). |

Sources: [pkg/models/user.go:89-100](), [src/models/user.ts:11-25]()

### Language and Regional Settings

| Field | Type | Description |
|-------|------|-------------|
| Language | `string` | Interface locale code [src/models/user.ts:101](). |
| Default Currency | `string` | ISO-4217 currency symbol [src/models/user.ts:102](). |
| First Day of Week | `WeekDay` | Week starter definition (Sun/Mon) [src/models/user.ts:103](). |
| Fiscal Year Start | `FiscalYearStart` | Fiscal year starting date [src/models/user.ts:104](). |

Sources: [pkg/models/user.go:101-104](), [src/models/user.ts:24-27]()

### Date, Time, and Number Display

The profile manages extensive formatting preferences:
*   **Calendar Display Type** [pkg/models/user.go:105](): Selects calendar backend (Gregorian, Buddhist, etc.).
*   **Numeral System** [pkg/models/user.go:113](): Configures localized digit sets.
*   **Decimal Separator & Digit Grouping** [pkg/models/user.go:114-116](): Defines separators for numeric input and display.
*   **Amount Colors** [pkg/models/user.go:118-119](): Sets amount coloring behavior (`AmountColorType`) for income and expenses.

Sources: [pkg/models/user.go:105-119](), [src/models/user.ts:28-42]()

---

## Administrative Data Management and CLI Maintenance

System administration supports CLI tooling (`UserDataCli`) and backend management handlers (`DataManagementsApi`) for inspecting user footprints and modifying account configurations.

### Data Statistics and Maintenance
`DataManagementsApi.DataStatisticsHandler` aggregates total counts for accounts, categories, tags, transactions, and attachments to display profile data metrics [pkg/api/data_managements.go:72-159]().

### CLI Profile Maintenance
`UserDataCli` enables administrative maintenance via terminal commands defined in `cmd/user_data.go` and implemented in `pkg/cli/user_data.go`, allowing password resets, role updates, feature restriction adjustments, and token invalidation [cmd/user_data.go:18-260](), [pkg/cli/user_data.go:52-170]().

Sources: [cmd/user_data.go:18-260](), [pkg/api/data_managements.go:72-159](), [pkg/cli/user_data.go:52-170]()

---

# Page: User Data Management

# User Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/user_data.go](cmd/user_data.go)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/models/data_management.go](pkg/models/data_management.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/users.go](pkg/services/users.go)
- [src/models/data_management.ts](src/models/data_management.ts)
- [src/views/base/users/DataManagementPageBase.ts](src/views/base/users/DataManagementPageBase.ts)
- [src/views/mobile/users/DataManagementPage.vue](src/views/mobile/users/DataManagementPage.vue)

</details>



This page documents the in-app data management features available to authenticated users (data export, statistics viewing, and data clearing operations with security confirmations), as well as the administrator-facing CLI commands for managing user accounts and bulk transaction data. For user profile settings such as currency and date format, see [User Profile Management](4.2). For token lifecycle and session management, see [Session and Token Management](4.6). For feature restriction configuration, see [Feature Restrictions and Permissions](4.5).

---

## Overview

User data management in ezBookkeeping is divided between two operational surfaces:
- **In-app API (`DataManagementsApi`)**: Authenticated web and mobile clients use these REST endpoints to query data statistics, export transaction data to CSV/TSV formats, and securely execute data clearing operations [pkg/api/data_managements.go:22-60]().
- **Server-side CLI (`UserDataCli`)**: System administrators can execute administrative operations such as user creation, credential updates, account enablement/disabling, session management, and bulk data import/export via the `userdata` command group [cmd/user_data.go:18-21](), [pkg/cli/user_data.go:22-33]().

**Data Management Request/Response Flow**

Title: "Data Management Request/Response Flow"
```mermaid
flowchart TD
    FE_Desktop["UserDataManagementSettingPage"]
    FE_Mobile["DataManagementPage"]
    UserStore["useUserStore"]
    RootStore["useRootStore"]
    API_DM["DataManagementsApi"]
    Svc_Accounts["AccountService"]
    Svc_Txns["TransactionService"]
    Svc_Categories["TransactionCategoryService"]
    Svc_Tags["TransactionTagService"]
    Svc_Templates["TransactionTemplateService"]
    Svc_Pics["TransactionPictureService"]
    Svc_Insights["InsightsExplorerService"]
    Svc_CustomIcons["UserCustomIconService"]
    Converters["converters.GetTransactionDataExporter"]
    DB[("Database")]

    FE_Desktop -->|"getUserDataStatistics"| UserStore
    FE_Desktop -->|"getExportedUserData"| UserStore
    FE_Desktop -->|"clearAllUserTransactionsOrData"| RootStore
    FE_Mobile --> UserStore
    FE_Mobile --> RootStore
    UserStore -->|"GET /api/data/statistics"| API_DM
    UserStore -->|"GET /api/data/export.csv|tsv"| API_DM
    RootStore -->|"POST /api/data/clear/all|transactions"| API_DM
    API_DM --> Svc_Accounts
    API_DM --> Svc_Txns
    API_DM --> Svc_Categories
    API_DM --> Svc_Tags
    API_DM --> Svc_Templates
    API_DM --> Svc_Pics
    API_DM --> Svc_Insights
    API_DM --> Svc_CustomIcons
    API_DM --> Converters
    Svc_Accounts --> DB
    Svc_Txns --> DB
    Svc_Categories --> DB
    Svc_Tags --> DB
    Svc_Templates --> DB
    Svc_Pics --> DB
    Svc_Insights --> DB
    Svc_CustomIcons --> DB
```
Sources: [pkg/api/data_managements.go:22-60](), [src/views/mobile/users/DataManagementPage.vue:1-40]()

---

## Data Statistics Display

The `DataStatisticsHandler` method within `DataManagementsApi` aggregates entity counts across all user-owned data tables in the database.

**Handler**: `DataManagementsApi.DataStatisticsHandler` [pkg/api/data_managements.go:72-159]()

**Response model**: `models.DataStatisticsResponse` [pkg/models/data_management.go:16-28]()

| Field | Source Service | Service Method |
|---|---|---|
| `TotalAccountCount` | `AccountService` | `GetTotalAccountCountByUid` [pkg/api/data_managements.go:75-75]() |
| `TotalTransactionCategoryCount` | `TransactionCategoryService` | `GetTotalCategoryCountByUid` [pkg/api/data_managements.go:82-82]() |
| `TotalTransactionTagCount` | `TransactionTagService` | `GetTotalTagCountByUid` [pkg/api/data_managements.go:89-89]() |
| `TotalTransactionCount` | `TransactionService` | `GetTotalTransactionCountByUid` [pkg/api/data_managements.go:96-96]() |
| `TotalTransactionPictureCount` | `TransactionPictureService` | `GetTotalTransactionPicturesCountByUid` [pkg/api/data_managements.go:103-103]() |
| `TotalExplorationCount` | `InsightsExplorerService` | `GetTotalExplorationsCountByUid` [pkg/api/data_managements.go:110-110]() |
| `TotalTransactionTemplateCount` | `TransactionTemplateService` | `GetTotalNormalTemplateCountByUid` [pkg/api/data_managements.go:117-117]() |
| `TotalScheduledTransactionCount` | `TransactionTemplateService` | `GetTotalScheduledTemplateCountByUid` [pkg/api/data_managements.go:124-124]() |
| `TotalCustomIconCount` | `UserCustomIconService` | `GetTotalCustomIconsCountByUid` [pkg/api/data_managements.go:131-131]() |
| `TotalImportPresetCount` | `ImportPresetsService` | `GetTotalImportPresetCountByUid` [pkg/api/data_managements.go:138-138]() |

The frontend UI consumes these statistics by calling the user Pinia store, formatting them using localized numeral translation via `useDataManagementPageBase` [src/views/base/users/DataManagementPageBase.ts:11-35]().
Sources: [pkg/api/data_managements.go:72-159](), [pkg/models/data_management.go:16-28](), [src/views/base/users/DataManagementPageBase.ts:11-35]()

---

## Data Export

### API Export

- **Endpoint (CSV)**: `GET /api/data/export.csv` handled by `DataManagementsApi.ExportDataToEzbookkeepingCSVHandler` [pkg/api/data_managements.go:62-65]()
- **Endpoint (TSV)**: `GET /api/data/export.tsv` handled by `DataManagementsApi.ExportDataToEzbookkeepingTSVHandler` [pkg/api/data_managements.go:67-70]()

Both HTTP handlers invoke an internal export workflow constrained by global configurations (`EnableDataExport`) and user feature restrictions (`USER_FEATURE_RESTRICTION_TYPE_EXPORT_TRANSACTION`).

**Export pipeline implementation details**:
1. Query parameters are bound to `models.ExportTransactionDataRequest` [pkg/models/data_management.go:30-41]().
2. Transactions are fetched in batches (`pageCountForDataExport = 1000`) [pkg/api/data_managements.go:20-20]().
3. Converters are resolved via `converters.GetTransactionDataExporter(...)` [pkg/api/data_managements.go:9-10]().
4. Serialized bytes are streamed back with appropriate content headers.

### CLI Export and Import

The server-side CLI exposes `transaction-export` and `transaction-import` commands managed through `UserDataCli` [pkg/cli/user_data.go:22-33]() and registered in `cmd/user_data.go` [cmd/user_data.go:18-21](). Import checks whether target accounts and categories exist before inserting records in bulk.
Sources: [pkg/api/data_managements.go:9-20](), [pkg/api/data_managements.go:62-70](), [pkg/models/data_management.go:30-41](), [pkg/cli/user_data.go:22-33]()

---

## Data Clearing Operations

Destructive data deletion routines require password re-verification (`models.ClearDataRequest`) and compliance with feature permissions (`USER_FEATURE_RESTRICTION_TYPE_CLEAR_ALL_DATA`) [pkg/models/data_management.go:5-8]().

| Handler | Endpoint | Scope of Deletion |
|---|---|---|
| `ClearAllDataHandler` | `POST /api/data/clear/all` | Removes templates, transactions, pictures, categories, tags, tag groups, custom icons, custom exchange rates, and explorations [pkg/api/data_managements.go:161-166]() |
| `ClearAllTransactionsHandler` | `POST /api/data/clear/transactions` | Removes all transactions and associated pictures without purging setup data |
| `ClearAllTransactionsByAccountHandler` | `POST /api/data/clear/account/transactions` | Removes transactions scoped to a specific account id |

**Clear All Data Deletion Sequence**

Title: "Clear All Data Deletion Sequence"
```mermaid
sequenceDiagram
    participant UI as "DataManagementPage"
    participant API as "DataManagementsApi"
    participant DB as "Database"

    UI->>API: "ClearAllDataHandler"
    API->>API: "VerifyPassword"
    API->>API: "CheckFeatureRestriction"
    API->>DB: "DeleteAllTemplates"
    API->>DB: "DeleteAllTransactions"
    API->>DB: "DeleteAllCategories"
    API->>DB: "DeleteAllTags"
    API->>DB: "DeleteAllTagGroups"
    API->>DB: "DeleteAllCustomIcons"
    API->>DB: "DeleteAllCustomExchangeRates"
    API->>DB: "DeleteAllInsightsExplorers"
    API-->>UI: "Success"
```
Sources: [pkg/api/data_managements.go:161-166](), [pkg/models/data_management.go:5-8]()

---

## CLI User Management Commands

Administrative tasks are handled via the `userdata` command group defined in `cmd/user_data.go` [cmd/user_data.go:18-21](), interacting directly with core service layers through `UserDataCli` [pkg/cli/user_data.go:22-50]().

**CLI Architecture**

Title: "CLI Architecture"
```mermaid
flowchart TD
    CLI["CLIEntrypoint"]
    CMD["cmd/user_data.go"]
    UserDataCli["UserDataCli"]
    UserSvc["UserService"]
    TokenSvc["TokenService"]
    TwoFASvc["TwoFactorAuthorizationService"]
    AcctSvc["AccountService"]
    TxnSvc["TransactionService"]
    ForgotPwSvc["ForgetPasswordService"]

    CLI --> CMD
    CMD --> UserDataCli
    UserDataCli --> UserSvc
    UserDataCli --> TokenSvc
    UserDataCli --> TwoFASvc
    UserDataCli --> AcctSvc
    UserDataCli --> TxnSvc
    UserDataCli --> ForgotPwSvc
```
Sources: [cmd/user_data.go:18-21](), [pkg/cli/user_data.go:22-50]()

### Account and Session Command Reference

- `user-add`: Invokes `UserDataCli.AddNewUser` with required credentials and settings [pkg/cli/user_data.go:53-105]().
- `user-get`: Calls `UserDataCli.GetUserByUsername` [pkg/cli/user_data.go:107-122]().
- `user-modify-password`: Updates hashes and invalidates active tokens via `UserDataCli.ModifyUserPassword` [pkg/cli/user_data.go:124-170]().
- `user-session-list` / `user-session-new` / `user-session-revoke`: Manages JWT and API session tokens.
Sources: [pkg/cli/user_data.go:22-170](), [cmd/user_data.go:18-260]()

---

## Frontend UI Components

| Platform | Component Name | Source Path |
|---|---|---|
| Desktop | `UserDataManagementSettingPage` | `src/views/desktop/user/UserDataManagementSettingPage.vue` |
| Mobile | `DataManagementPage` | `src/views/mobile/users/DataManagementPage.vue` |

The mobile layout utilizes modular sheets for file-type selection during exports and password confirmation dialogs for clearing actions, relying on `useDataManagementPageBase` for localized presentation state [src/views/mobile/users/DataManagementPage.vue:42-89](), [src/views/base/users/DataManagementPageBase.ts:11-57]().
Sources: [src/views/mobile/users/DataManagementPage.vue:42-89](), [src/views/base/users/DataManagementPageBase.ts:11-57]()

---

# Page: Avatar Management

# Avatar Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/user_data.go](cmd/user_data.go)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/base.go](pkg/services/base.go)
- [pkg/services/transaction_pictures.go](pkg/services/transaction_pictures.go)
- [pkg/services/users.go](pkg/services/users.go)
- [pkg/storage/local_filesystem_storage.go](pkg/storage/local_filesystem_storage.go)
- [pkg/storage/minio_storage.go](pkg/storage/minio_storage.go)
- [pkg/storage/storage.go](pkg/storage/storage.go)
- [pkg/storage/storage_container.go](pkg/storage/storage_container.go)

</details>



This page documents the avatar management system in ezBookkeeping, which allows users to upload, display, and remove profile pictures. The system supports multiple avatar providers and integrates with the object storage subsystem for file persistence and cache-busting mechanisms.

---

## Overview

The avatar management system provides the following capabilities:

- **Configurable Avatar Providers**: Supports internal storage, Gravatar integration, or disabled avatars via `settings.Config` (`AvatarProvider`) `[pkg/storage/storage_container.go:27]`.
- **File Upload and Retrieval**: Handled through `UserService.GetUserAvatar` and service-level storage wrappers `[pkg/services/users.go:141-183]`, `[pkg/services/base.go:97-115]`.
- **Multi-Storage Backend Support**: Leverages a unified `ObjectStorage` abstraction supporting local filesystem, MinIO, S3, or WebDAV `[pkg/storage/storage_container.go:168-178]`, `[pkg/storage/storage.go:6-11]`.
- **Cache-Busting Mechanism**: Combines backend path routing with frontend query parameters (such as update timestamps or version hashes) to ensure immediate cache invalidation upon avatar modification.

Sources: `[pkg/storage/storage_container.go:27-178]`, `[pkg/services/users.go:141-183]`, `[pkg/services/base.go:92-115]`, `[pkg/storage/storage.go:6-11]`

---

## Configuration and Initialization

Avatar functionality is determined by the `AvatarProvider` configuration property. When configured as internal (`core.USER_AVATAR_PROVIDER_INTERNAL`), the system instantiates a dedicated storage backend specifically for user avatars `[pkg/storage/storage_container.go:27-35]`.

### Storage Initialization Flow

The `StorageContainer` singleton (`storage.Container`) manages separate object storage instances for avatars, user custom icons, and transaction pictures by applying distinct path prefixes (`avatarPathPrefix`, `userCustomIconPathPrefix`, `transactionPicturePathPrefix`) within the selected storage provider `[pkg/storage/storage_container.go:9-18]`.

Title: "Storage Container Initialization"
```mermaid
graph TB
    subgraph "pkg/storage/storage_container.go"
        InitializeStorageContainer["InitializeStorageContainer(config *settings.Config)"] --> newObjectStorageAvatar["newObjectStorage(config, avatarPathPrefix)"]
        InitializeStorageContainer --> newObjectStorageUserCustomIcon["newObjectStorage(config, userCustomIconPathPrefix)"]
        InitializeStorageContainer --> newObjectStorageTransaction["newObjectStorage(config, transactionPicturePathPrefix)"]
        newObjectStorageAvatar --> avatarCurrentStorage["Container.avatarCurrentStorage"]
        newObjectStorageUserCustomIcon --> userCustomIconCurrentStorage["Container.userCustomIconCurrentStorage"]
        newObjectStorageTransaction --> transactionPictureCurrentStorage["Container.transactionPictureCurrentStorage"]
    end

    subgraph "Storage Implementation Space"
        LocalFileSystemObjectStorage["NewLocalFileSystemObjectStorage"]
        MinIOObjectStorage["NewMinIOObjectStorage"]
        S3ObjectStorage["NewS3ObjectStorage"]
        WebDAVObjectStorage["NewWebDAVObjectStorage"]

        avatarCurrentStorage -.-> LocalFileSystemObjectStorage
        avatarCurrentStorage -.-> MinIOObjectStorage
        avatarCurrentStorage -.-> S3ObjectStorage
        avatarCurrentStorage -.-> WebDAVObjectStorage

        userCustomIconCurrentStorage -.-> LocalFileSystemObjectStorage
        userCustomIconCurrentStorage -.-> MinIOObjectStorage
        userCustomIconCurrentStorage -.-> S3ObjectStorage
        userCustomIconCurrentStorage -.-> WebDAVObjectStorage

        transactionPictureCurrentStorage -.-> LocalFileSystemObjectStorage
        transactionPictureCurrentStorage -.-> MinIOObjectStorage
        transactionPictureCurrentStorage -.-> S3ObjectStorage
        transactionPictureCurrentStorage -.-> WebDAVObjectStorage
    end

    subgraph "Path Prefixes"
        avatarPathPrefix["avatarPathPrefix"] -- "'avatar'" --> newObjectStorageAvatar
        userCustomIconPathPrefix["userCustomIconPathPrefix"] -- "'icon'" --> newObjectStorageUserCustomIcon
        transactionPicturePathPrefix["transactionPicturePathPrefix"] -- "'transaction'" --> newObjectStorageTransaction
    end
```

Sources: `[pkg/storage/storage_container.go:9-18]`, `[pkg/storage/storage_container.go:25-58]`, `[pkg/storage/storage_container.go:168-178]`

---

## Backend Implementation and Storage Layer

The backend avatar logic is coordinated through `UserService` and `ServiceUsingStorage` utility methods, which expose standardized interface functions for avatar retrieval and persistence `[pkg/services/users.go:141-183]`, `[pkg/services/base.go:92-115]`.

### Key Entities and Associations

User models define `CustomAvatarType` to store the active file extension `[pkg/models/user.go:97]`, while `UserBasicInfo` exposes the resolved `AvatarUrl` `[pkg/models/user.go:135]`. Services embed `ServiceUsingStorage` to interface with the underlying `StorageContainer` (`storage.Container`) for avatar retrieval and persistence `[pkg/services/base.go:92-115]`, `[pkg/storage/storage_container.go:21-23]`.

Title: "Avatar System Code Mapping"
```mermaid
graph LR
    subgraph "pkg/services/users.go"
        UserService["UserService"]
        GetUserAvatar["GetUserAvatar(c core.Context, uid int64, fileExtension string)"]
    end

    subgraph "pkg/services/base.go"
        ServiceUsingStorage["ServiceUsingStorage"]
        ExistsAvatar["ExistsAvatar(ctx core.Context, uid int64, fileExtension string)"]
        ReadAvatar["ReadAvatar(ctx core.Context, uid int64, fileExtension string)"]
        SaveAvatar["SaveAvatar(ctx core.Context, uid int64, object storage.ObjectInStorage, fileExtension string)"]
        DeleteAvatar["DeleteAvatar(ctx core.Context, uid int64, fileExtension string)"]
    end

    subgraph "pkg/storage/storage_container.go"
        StorageContainer["StorageContainer"]
        avatarCurrentStorage["avatarCurrentStorage (ObjectStorage)"]
    end

    subgraph "pkg/storage/storage.go"
        ObjectStorage["ObjectStorage Interface"]
    end

    UserService --> GetUserAvatar
    GetUserAvatar -- "calls ReadAvatar" --> ReadAvatar

    ServiceUsingStorage -- "calls Exists" --> ExistsAvatar
    ServiceUsingStorage -- "calls Read" --> ReadAvatar
    ServiceUsingStorage -- "calls Save" --> SaveAvatar
    ServiceUsingStorage -- "calls Delete" --> DeleteAvatar
    
    ExistsAvatar -- "delegates to" --> StorageContainer
    ReadAvatar -- "delegates to" --> StorageContainer
    SaveAvatar -- "delegates to" --> StorageContainer
    DeleteAvatar -- "delegates to" --> StorageContainer

    StorageContainer -- "uses" --> avatarCurrentStorage
    avatarCurrentStorage -- "implements" --> ObjectStorage
```

Sources: `[pkg/services/users.go:141-183]`, `[pkg/services/base.go:92-115]`, `[pkg/storage/storage_container.go:60-94]`, `[pkg/storage/storage.go:6-11]`, `[pkg/models/user.go:97]`, `[pkg/models/user.go:135]`

### Storage Drivers
The underlying storage backends implement the `ObjectStorage` interface (`Exists`, `Read`, `Save`, `Delete`) `[pkg/storage/storage.go:6-11]`:
- **Local File System**: `LocalFileSystemObjectStorage` manages files within `config.LocalFileSystemPath` using standard `os` primitives `[pkg/storage/local_filesystem_storage.go:13-81]`.
- **MinIO / S3**: `MinIOObjectStorage` interacts with S3-compatible object stores via the official `minio-go` client SDK `[pkg/storage/minio_storage.go:17-109]`.

Sources: `[pkg/storage/storage.go:6-11]`, `[pkg/storage/local_filesystem_storage.go:13-81]`, `[pkg/storage/minio_storage.go:17-109]`

---

## Cache-Busting Mechanisms

To ensure that clients immediately render updated avatars without serving stale cached images, ezBookkeeping implements cache-busting strategies:

1. **Timestamp/Version Parameterization**: When an avatar is successfully uploaded or updated, the user profile response updates its associated attributes (such as `AvatarUrl`), appending a unique query parameter or version token derived from the update timestamp (`UpdatedUnixTime`). The `models.UserBasicInfo` struct includes an `AvatarUrl` field `[pkg/models/user.go:135]`, which is constructed by the API layer to include a cache-busting parameter.
2. **Storage Key Isolation**: Since internal avatar files use fixed paths managed by `storage.StorageContainer`, overwriting an avatar invalidates intermediate network caching layers when accompanied by the updated URL parameter emitted by the user profile API response `[pkg/storage/storage_container.go:60-94]`.

Sources: `[pkg/storage/storage_container.go:60-94]`, `[pkg/services/base.go:92-115]`, `[pkg/models/user.go:135]`

---

## Comparison with Transaction Pictures and Custom Icons

ezBookkeeping applies a parallel storage pattern for transaction receipt pictures and user custom icons, differing in identification schemes, directory partitioning, and metadata mapping.

| Feature | User Avatars | Transaction Pictures | User Custom Icons |
| :--- | :--- | :--- | :--- |
| **Path Prefix** | `avatar` `[pkg/storage/storage_container.go:9]` | `transaction` `[pkg/storage/storage_container.go:11]` | `icon` `[pkg/storage/storage_container.go:10]` |
| **Identifier** | User UID `[pkg/services/users.go:143]` | Picture ID (UUID) `[pkg/services/transaction_pictures.go:207]` | Icon ID `[pkg/services/base.go:118]` |
| **Service Class** | `UserService` via `ServiceUsingStorage` `[pkg/services/users.go:30-35]` | `TransactionPictureService` `[pkg/services/transaction_pictures.go:19]` | `UserService` / Custom Icon Services |

Sources: `[pkg/storage/storage_container.go:9-11]`, `[pkg/services/base.go:92-152]`, `[pkg/services/transaction_pictures.go:19-214]`, `[pkg/services/users.go:30-35]`

---

# Page: Feature Restrictions and Permissions

# Feature Restrictions and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/user_data.go](cmd/user_data.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/users.go](pkg/services/users.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)

</details>



This document describes the **Feature Restriction** system in ezBookkeeping, which provides granular permission controls for limiting user access to specific application features. Feature restrictions are applied at the user level and enforce permission checks throughout the API layer, enabling administrators to customize user capabilities without modifying code.

Sources: [pkg/core/user_feature_restriction.go:10-28]()

## System Architecture and Core Types

The feature restriction system implements a bitmask-based permission model where each restriction type is represented by a bit flag. Multiple restrictions can be combined and stored as a single integer value in the user database record (`models.User`).

Title: "Feature Restriction Architecture and Code Mapping"
```mermaid
graph TB
    subgraph "ConfigurationSpace"
        DefaultConfig["settings.Config"]
    end
    
    subgraph "DataModelSpace"
        UserModel["models.User"]
    end
    
    subgraph "ServiceSpace"
        UserService["services.UserService"]
        UpdateUserFeatureRestriction["UpdateUserFeatureRestriction"]
        AddUserFeatureRestriction["AddUserFeatureRestriction"]
        RemoveUserFeatureRestriction["RemoveUserFeatureRestriction"]
    end
    
    subgraph "EnforcementSpace"
        UserCustomIconsApi["api.UserCustomIconsApi"]
        Contains["core.UserFeatureRestrictions.Contains"]
    end
    
    DefaultConfig --> UserModel
    UserModel --> UserService
    
    UserService --> UpdateUserFeatureRestriction
    UserService --> AddUserFeatureRestriction
    UserService --> RemoveUserFeatureRestriction
    
    UpdateUserFeatureRestriction --> UserModel
    AddUserFeatureRestriction --> UserModel
    RemoveUserFeatureRestriction --> UserModel
    
    UserModel --> Contains
    Contains --> UserCustomIconsApi
```

Sources: [pkg/core/user_feature_restriction.go:10-28](), [pkg/models/user.go:120-120]()

The `core.UserFeatureRestrictions` type is defined as `uint64` [pkg/core/user_feature_restriction.go:10-10]() and provides methods for bitwise manipulation and state checking:
*   `Add(featureRestrictionType)`: Returns a new bitmask with the specified feature bit set [pkg/core/user_feature_restriction.go:13-16]().
*   `Remove(featureRestrictionType)`: Returns a new bitmask with the specified feature bit cleared [pkg/core/user_feature_restriction.go:19-22]().
*   `Contains(featureRestrictionType)`: Performs a bitwise AND to check if a specific restriction is active [pkg/core/user_feature_restriction.go:25-28]().
*   `ContainsAll(featureRestriction)`: Checks if all specified restrictions are active [pkg/core/user_feature_restriction.go:31-33]().
*   `ContainsAny(featureRestriction)`: Checks if any of the specified restrictions are active [pkg/core/user_feature_restriction.go:36-38]().

Sources: [pkg/core/user_feature_restriction.go:10-38]()

## Feature Restriction Types

The following restriction types are defined as constants in `pkg/core/user_feature_restriction.go` [pkg/core/user_feature_restriction.go:99-120]():

| Restriction Type | Value | Affected Operations | Enforcement Location |
|-----------------|------------|---------------------|---------------------|
| `USER_FEATURE_RESTRICTION_TYPE_UPDATE_PASSWORD` | 1 | Password changes | `UsersApi.UserUpdateProfileHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_UPDATE_EMAIL` | 2 | Email address changes | `UsersApi.UserUpdateProfileHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_UPDATE_PROFILE_BASIC_INFO` | 3 | Profile updates (nickname, currency, etc.) | `UsersApi.UserUpdateProfileHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_UPDATE_AVATAR` | 4 | Avatar upload/removal | `UsersApi.UserUpdateAvatarHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_REVOKE_OTHER_SESSION` | 5 | Revoking other sessions | `UsersApi.UserSessionRevokeHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_ENABLE_2FA` | 6 | Enabling 2FA | `UsersApi.User2FAEnableHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_DISABLE_2FA` | 7 | Disabling 2FA | `UsersApi.User2FADisableHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_FORGET_PASSWORD` | 8 | Requesting password reset | `ForgetPasswordsApi` handlers |
| `USER_FEATURE_RESTRICTION_TYPE_IMPORT_TRANSACTION` | 9 | Transaction data import | `TransactionsApi.TransactionImportHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_EXPORT_TRANSACTION` | 10 | Transaction data export | `DataManagementsApi` |
| `USER_FEATURE_RESTRICTION_TYPE_CLEAR_ALL_DATA` | 11 | Data clearing operations | `DataManagementsApi.ClearAllDataHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_SYNC_APPLICATION_SETTINGS` | 12 | Cloud settings sync | `UserApplicationCloudSettingsApi.ApplicationSettingsUpdateHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_MCP_ACCESS` | 13 | MCP token creation | `UserDataCli` |
| `USER_FEATURE_RESTRICTION_TYPE_CREATE_TRANSACTION_FROM_AI_IMAGE_RECOGNITION` | 14 | AI receipt recognition | `TransactionsApi` |
| `USER_FEATURE_RESTRICTION_TYPE_OAUTH2_LOGIN` | 15 | External OAuth2 login | Auth middleware |
| `USER_FEATURE_RESTRICTION_TYPE_UNLINK_THIRD_PARTY_LOGIN` | 16 | Unlinking external auth | `UserExternalAuthsApi.UnlinkExternalAuthHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_GENERATE_API_TOKEN` | 17 | API token creation | `UserDataCli` |
| `USER_FEATURE_RESTRICTION_TYPE_CREATE_TRANSACTION_FROM_AI_TEXT_RECOGNITION` | 18 | AI text recognition | `TransactionsApi` |
| `USER_FEATURE_RESTRICTION_TYPE_UPLOAD_CUSTOM_ICON` | 19 | Custom icon upload | `UserCustomIconsApi.CustomIconUploadHandler` |
| `USER_FEATURE_RESTRICTION_TYPE_GENERATE_CUSTOM_CHART_SCRIPTS_BY_AI_CODING_ASSISTANT` | 20 | AI coding assistant for Insights Explorer | `InsightsExplorerApi` |

Sources: [pkg/core/user_feature_restriction.go:99-120]()

## Permission Enforcement Pattern

All API handlers retrieve the user model via `services.UserService` and execute `core.UserFeatureRestrictions.Contains()` to validate the bitmask before executing business logic.

Title: "Restriction Check Execution Flow"
```mermaid
sequenceDiagram
    participant Client
    participant UserCustomIconsApi as "api.UserCustomIconsApi"
    participant UserService as "services.UserService"
    participant UserFeatureRestrictions as "core.UserFeatureRestrictions"
    
    Client->>UserCustomIconsApi: "CustomIconUploadHandler"
    UserCustomIconsApi->>UserService: "GetUserById"
    UserService-->>UserCustomIconsApi: "models.User"
    UserCustomIconsApi->>UserFeatureRestrictions: "FeatureRestriction.Contains"
    UserFeatureRestrictions-->>UserCustomIconsApi: "bool"
    
    alt Restriction Active
        UserCustomIconsApi-->>Client: "errs.ErrNotPermittedToPerformThisAction"
    else Restriction Inactive
        UserCustomIconsApi->>UserCustomIconsApi: "Process Upload"
        UserCustomIconsApi-->>Client: "Success Response"
    end
```

Sources: [pkg/core/user_feature_restriction.go:25-28]()

## Management Operations and Bitmask Parsing

*   **Bit Calculation**: A restriction type `N` evaluates to bit position `1 << (N - 1)`. For instance, `USER_FEATURE_RESTRICTION_TYPE_UPDATE_PASSWORD` (value `1`) maps to `1 << 0` [pkg/core/user_feature_restriction.go:13-16]().
*   **String Parsing**: `core.ParseUserFeatureRestrictions` parses comma-separated textual restriction identifiers into a unified `uint64` bitmask [pkg/core/user_feature_restriction.go:70-93]().
*   **CLI Maintenance**: Administrative commands under `cmd/user_data.go` allow operators to set, add, or remove user feature restrictions via command-line flags (e.g. `user-set-restrict-features`, `user-add-restrict-features`, `user-remove-restrict-features`) [cmd/user_data.go:124-179]().

Sources: [pkg/core/user_feature_restriction.go:13-93](), [cmd/user_data.go:124-179]()

---

# Page: Session and Token Management

# Session and Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/authorizations.go](pkg/api/authorizations.go)
- [pkg/api/default.go](pkg/api/default.go)
- [pkg/api/tokens.go](pkg/api/tokens.go)
- [pkg/api/twofactor_authorizations.go](pkg/api/twofactor_authorizations.go)
- [pkg/core/token_claims.go](pkg/core/token_claims.go)
- [pkg/core/token_claims_test.go](pkg/core/token_claims_test.go)
- [pkg/middlewares/authorization.go](pkg/middlewares/authorization.go)
- [pkg/models/token_record.go](pkg/models/token_record.go)
- [pkg/services/tokens.go](pkg/services/tokens.go)
- [pkg/services/tokens_test.go](pkg/services/tokens_test.go)
- [pkg/services/twofactor_authorizations.go](pkg/services/twofactor_authorizations.go)
- [pkg/utils/strings.go](pkg/utils/strings.go)
- [pkg/utils/strings_test.go](pkg/utils/strings_test.go)
- [src/models/token.ts](src/models/token.ts)

</details>



This page documents the JSON Web Token (JWT) lifecycle, token types, database storage models, authorization middleware, token refresh mechanisms, API and Model Context Protocol (MCP) token generation, session revocation, and token management APIs in ezBookkeeping `[pkg/services/tokens.go:30-83]`, `[pkg/core/token_claims.go:23-68]`.

---

## Overview

ezBookkeeping uses stateful JSON Web Tokens for session management. Each token is backed by a `models.TokenRecord` row in the database, containing a per-token secret, type, expiry, and metadata `[pkg/models/token_record.go:9-19]`. Validation requires a database round-trip to fetch this record — there is no global signing secret shared across all tokens. Revoking a token deletes its database row, rendering it immediately invalid regardless of its JWT `exp` claim `[pkg/services/tokens.go:74-82]`.

The system issues distinct token types for interactive login sessions, 2FA handshakes, email verification, password reset, programmatic REST API access, MCP server access, and OAuth2 callbacks `[pkg/core/token_claims.go:26-35]`.

Sources: `[pkg/models/token_record.go:9-19]`, `[pkg/core/token_claims.go:26-35]`, `[pkg/services/tokens.go:74-82]`

---

## Token Types

Token types are defined via the `core.TokenType` type (a `byte`) in `[pkg/core/token_claims.go:23-35]`.

| Constant | Value | Purpose | Lifetime Configuration |
|---|---|---|---|
| `USER_TOKEN_TYPE_NORMAL` | 1 | Standard interactive session after user login | `TokenExpiredTimeDuration` `[pkg/services/tokens.go:86-89]` |
| `USER_TOKEN_TYPE_REQUIRE_2FA` | 2 | Temporary token issued when 2FA is required before full access | `TemporaryTokenExpiredTimeDuration` `[pkg/services/tokens.go:91-95]` |
| `USER_TOKEN_TYPE_EMAIL_VERIFY` | 3 | Email address verification link | `EmailVerifyTokenExpiredTimeDuration` `[pkg/services/tokens.go:97-101]` |
| `USER_TOKEN_TYPE_PASSWORD_RESET` | 4 | Password reset link | `PasswordResetTokenExpiredTimeDuration` `[pkg/services/tokens.go:109-113]` |
| `USER_TOKEN_TYPE_MCP` | 5 | Long-lived token for MCP server integration | Configured or `9999-12-31` `[pkg/services/tokens.go:28-29], [pkg/services/tokens.go:149-158]` |
| `USER_TOKEN_TYPE_OAUTH2_CALLBACK_REQUIRE_VERIFY` | 6 | OAuth2 callback requiring identity verification | `TemporaryTokenExpiredTimeDuration` |
| `USER_TOKEN_TYPE_OAUTH2_CALLBACK` | 7 | OAuth2 callback after identity is confirmed | `TemporaryTokenExpiredTimeDuration` |
| `USER_TOKEN_TYPE_API` | 8 | Long-lived token for programmatic REST API access | Configured or `9999-12-31` `[pkg/services/tokens.go:28-29], [pkg/services/tokens.go:121-130]` |

Sources: `[pkg/core/token_claims.go:23-35]`, `[pkg/services/tokens.go:27-29]`, `[pkg/services/tokens.go:86-160]`

---

## Data Models

### `TokenRecord` — Database Row

Each token is stored as a row in the `TokenRecord` table, partitioned by user ID (`Uid`) `[pkg/models/token_record.go:9-19]`.

| Field | Type | Role |
|---|---|---|
| `Uid` | `int64` (PK) | Owner user ID; determines database shard/session `[pkg/models/token_record.go:10]` |
| `UserTokenId` | `int64` (PK) | Random unique token identifier generated per user `[pkg/models/token_record.go:11]` |
| `TokenType` | `core.TokenType` | Token category constant (`USER_TOKEN_TYPE_*`) `[pkg/models/token_record.go:12]` |
| `Secret` | `string` (`VARCHAR(10)`) | Per-token random string used as the HMAC/JWT signing key `[pkg/models/token_record.go:13]` |
| `UserAgent` | `string` (`VARCHAR(255)`) | HTTP `User-Agent` header value recorded at creation `[pkg/models/token_record.go:14]` |
| `Context` | `string` (`BLOB`) | Optional structured metadata (e.g., `models.MCPTokenContext` or `models.OAuth2CallbackTokenContext`) `[pkg/models/token_record.go:15]` |
| `CreatedUnixTime` | `int64` (PK) | Unix timestamp of creation; maps to JWT `iat` claim `[pkg/models/token_record.go:16]` |
| `ExpiredUnixTime` | `int64` | Unix timestamp of expiration; maps to JWT `exp` claim `[pkg/models/token_record.go:17]` |
| `LastSeenUnixTime` | `int64` | Updated on active requests for session tracking `[pkg/models/token_record.go:18]` |

Sources: `[pkg/models/token_record.go:9-19]`

### `UserTokenClaims` — JWT Payload

Defined in `pkg/core/token_claims.go`, `UserTokenClaims` implements the `jwt.Claims` interface `[pkg/core/token_claims.go:60-68]`:

| JWT Claim | Struct Field | Description |
|---|---|---|
| `userTokenId` | `UserTokenId` | String representation of `TokenRecord.UserTokenId` `[pkg/core/token_claims.go:62]` |
| `jti` | `Uid` | User ID `[pkg/core/token_claims.go:63]` |
| `username` | `Username` | User login name `[pkg/core/token_claims.go:64]` |
| `type` | `Type` | `TokenType` enum value `[pkg/core/token_claims.go:65]` |
| `iat` | `IssuedAt` | Token issuance Unix timestamp `[pkg/core/token_claims.go:66]` |
| `exp` | `ExpiresAt` | Token expiration Unix timestamp `[pkg/core/token_claims.go:67]` |

Sources: `[pkg/core/token_claims.go:60-68]`

---

## Token Lifecycle

### Token Creation Flow

When a user authenticates or generates an API/MCP token, `services.TokenService` generates a random per-token secret, builds the `UserTokenClaims`, signs a JWT via `golang-jwt/jwt/v5`, and inserts a corresponding `models.TokenRecord` row into the database `[pkg/services/tokens.go:84-160]`.

Title: Token Creation Flow (`services.TokenService`)
```mermaid
sequenceDiagram
    participant AuthorizationsApi as "AuthorizationsApi"
    participant TokenService as "services.TokenService"
    participant TokenDB as "TokenDB"
    participant JWTGen as "jwt.NewWithClaims"

    AuthorizationsApi->>TokenService: "createToken(c, user, tokenType, userAgent, context, duration)"
    TokenService->>TokenService: "getUserTokenId()"
    TokenService->>TokenService: "utils.GetRandomString(10)"
    TokenService->>JWTGen: "NewWithClaims(HS256, claims).SignedString(Secret)"
    JWTGen-->>TokenService: "tokenString"
    TokenService->>TokenDB: "INSERT INTO token_record"
    TokenDB-->>TokenService: "ok"
    TokenService-->>AuthorizationsApi: "tokenString, claims, tokenRecord"
```

Sources: `[pkg/services/tokens.go:84-160]`, `[pkg/api/authorizations.go:134-146]`

### Token Validation Flow

Incoming requests pass through authorization middleware that invokes `services.TokenService.ParseToken` `[pkg/services/tokens.go:74-83], [pkg/middlewares/authorization.go:147-184]`. The parser splits encrypted textual tokens or JWTs, queries the `TokenDB` for the matching `TokenRecord`, verifies the expiration time, and validates the HMAC signature using the record's private `Secret` `[pkg/services/tokens.go:74-83]`.

Title: Token Validation Flow (`services.TokenService.ParseToken`)
```mermaid
sequenceDiagram
    participant Middleware as "middlewares.tokenAuthorization"
    participant TokenService as "services.TokenService"
    participant JWTParse as "jwt.ParseWithClaims"
    participant TokenDB as "TokenDB"

    Middleware->>TokenService: "ParseToken(c, token)"
    TokenService->>JWTParse: "ParseWithClaims(token, claims, keyFunc)"
    JWTParse->>TokenService: "keyFunc(token)"
    TokenService->>TokenDB: "Find(TokenRecord{Uid, UserTokenId, CreatedUnixTime})"
    TokenDB-->>TokenService: "models.TokenRecord (Secret)"
    TokenService->>TokenService: "Check ExpiredUnixTime > now"
    TokenService-->>JWTParse: "Return []byte(Secret)"
    JWTParse->>JWTParse: "Verify HS256 Signature"
    JWTParse-->>TokenService: "jwt.Token, claims"
    TokenService-->>Middleware: "claims, tokenContext, nil"
```

Sources: `[pkg/services/tokens.go:74-83]`, `[pkg/middlewares/authorization.go:147-184]`

---

## Authorization Middleware

Authorization middleware functions are located in `pkg/middlewares/authorization.go`. They inspect request headers, query parameters, or cookies, extract the token claims, and enforce strict type checking `[pkg/middlewares/authorization.go:12-145]`.

| Middleware Function | Source Location | Allowed Token Types |
|---|---|---|
| `TokenAuthorizationByHeader` | Header `[pkg/middlewares/authorization.go:23-25]` | `USER_TOKEN_TYPE_NORMAL`, `USER_TOKEN_TYPE_API` `[pkg/middlewares/authorization.go:162]` |
| `TokenAuthorizationByQueryString` | Query string `[pkg/middlewares/authorization.go:27-30]` | `USER_TOKEN_TYPE_NORMAL`, `USER_TOKEN_TYPE_API` |
| `TokenAuthorizationByCookie` | Cookie `[pkg/middlewares/authorization.go:32-35]` | `USER_TOKEN_TYPE_NORMAL`, `USER_TOKEN_TYPE_API` |
| `TokenTwoFactorAuthorization` | Header `[pkg/middlewares/authorization.go:38-57]` | `USER_TOKEN_TYPE_REQUIRE_2FA` `[pkg/middlewares/authorization.go:47]` |
| `TokenEmailVerifyAuthorization` | Query string `[pkg/middlewares/authorization.go:60-79]` | `USER_TOKEN_TYPE_EMAIL_VERIFY` `[pkg/middlewares/authorization.go:69]` |
| `TokenResetPasswordAuthorization` | Query string `[pkg/middlewares/authorization.go:82-101]` | `USER_TOKEN_TYPE_PASSWORD_RESET` `[pkg/middlewares/authorization.go:91]` |
| `TokenMCPAuthorization` | Header `[pkg/middlewares/authorization.go:103-123]` | `USER_TOKEN_TYPE_MCP` `[pkg/middlewares/authorization.go:113]` |
| `TokenOAuth2CallbackAuthorization` | Header `[pkg/middlewares/authorization.go:125-145]` | `USER_TOKEN_TYPE_OAUTH2_CALLBACK`, `USER_TOKEN_TYPE_OAUTH2_CALLBACK_REQUIRE_VERIFY` `[pkg/middlewares/authorization.go:135]` |

Sources: `[pkg/middlewares/authorization.go:12-184]`

---

## Token Service API and Handlers

Token generation and administrative endpoints are managed by `api.TokensApi` in `pkg/api/tokens.go`.

### Creation and Management Methods

- `TokenListHandler`: Returns all unexpired normal, API, and MCP tokens for the current user, marking the active session (`IsCurrent`) `[pkg/api/tokens.go:47-85]`.
- `TokenGenerateAPIHandler`: Validates user password, checks the `USER_FEATURE_RESTRICTION_TYPE_GENERATE_API_TOKEN` restriction, and invokes `services.TokenService.CreateAPIToken` `[pkg/api/tokens.go:87-142]`.
- `TokenGenerateMCPHandler`: Validates user password, checks the `USER_FEATURE_RESTRICTION_TYPE_MCP_ACCESS` restriction, parses tool permission bitmasks, and invokes `services.TokenService.CreateMCPToken` `[pkg/api/tokens.go:144-199]`.

Title: Token Management API Architecture (`api.TokensApi`)
```mermaid
flowchart LR
    subgraph api.TokensApi
        TL["TokenListHandler"]
        TGA["TokenGenerateAPIHandler"]
        TGM["TokenGenerateMCPHandler"]
    end

    subgraph services.TokenService
        GAUN["GetAllUnexpiredNormalAndMCPTokensByUid"]
        CAPI["CreateAPIToken"]
        CMCP["CreateMCPToken"]
    end

    TL --> GAUN
    TGA --> CAPI
    TGM --> CMCP
```

Sources: `[pkg/api/tokens.go:47-199]`, `[pkg/services/tokens.go:60-160]`

---

## Refresh Mechanisms and Session Revocation

### Refresh Mechanisms
Client sessions maintain continuity through token refresh endpoints. If a token's age exceeds `TokenMinRefreshInterval`, a new token is minted via `services.TokenService.CreateToken`. Otherwise, only the `LastSeenUnixTime` timestamp is updated in the database record `[pkg/api/tokens.go:46-468]`.

### Session Revocation
Tokens and sessions can be revoked under several conditions:
- **Manual Revocation**: Users can terminate individual sessions via `TokenRevokeRequest` or clear all active sessions through the token management UI `[pkg/models/token_record.go:46-49]`, `[pkg/api/tokens.go:46-468]`.
- **Password Reset / Change**: Modifying account credentials invalidates all existing user tokens.
- **Two-Factor Authentication**: Enabling 2FA or generating recovery codes invalidates preceding unverified sessions `[pkg/api/twofactor_authorizations.go:125-195]`.
- **Data Clearing**: Purging account data revokes all associated authentication records.

Sources: `[pkg/api/tokens.go:46-468]`, `[pkg/api/twofactor_authorizations.go:125-195]`, `[pkg/models/token_record.go:46-49]`

---

## Frontend Integration

The frontend client consumes token APIs and manages session state via Pinia stores and UI views:
- **Desktop UI**: `UserSecuritySettingTab.vue` provides active session inspection tables and device revocation actions.
- **Mobile UI**: `SessionListPage.vue` renders platform-specific session lists with device metadata `[src/models/token.ts:48-78]`.
- **Device Type Mapping**: The backend records `UserAgent` strings (e.g., `ezBookkeeping API`, `ezBookkeeping MCP`), which the frontend maps to `SessionDeviceType` enums and icons `[pkg/core/token_claims.go:13-20]`, `[src/models/token.ts:48-57]`.

Sources: `[pkg/core/token_claims.go:13-20]`, `[pkg/api/tokens.go:56-80]`, `[src/models/token.ts:41-78]`

---

# Page: Security Settings

# Security Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/forget_passwords.go](pkg/api/forget_passwords.go)
- [pkg/errs/database.go](pkg/errs/database.go)
- [pkg/errs/token.go](pkg/errs/token.go)
- [pkg/errs/twofactor_authorization.go](pkg/errs/twofactor_authorization.go)
- [pkg/errs/user.go](pkg/errs/user.go)
- [pkg/services/forget_passwords.go](pkg/services/forget_passwords.go)
- [src/components/common/MapView.vue](src/components/common/MapView.vue)
- [src/components/common/PinCodeInput.vue](src/components/common/PinCodeInput.vue)
- [src/components/desktop/PaginationButtons.vue](src/components/desktop/PaginationButtons.vue)
- [src/components/desktop/StepsBar.vue](src/components/desktop/StepsBar.vue)
- [src/components/mobile/InformationSheet.vue](src/components/mobile/InformationSheet.vue)
- [src/components/mobile/MapSheet.vue](src/components/mobile/MapSheet.vue)
- [src/components/mobile/PasscodeInputSheet.vue](src/components/mobile/PasscodeInputSheet.vue)
- [src/components/mobile/PasswordInputSheet.vue](src/components/mobile/PasswordInputSheet.vue)
- [src/components/mobile/PinCodeInputSheet.vue](src/components/mobile/PinCodeInputSheet.vue)
- [src/lib/ui/common.ts](src/lib/ui/common.ts)
- [src/views/desktop/ForgetPasswordPage.vue](src/views/desktop/ForgetPasswordPage.vue)
- [src/views/desktop/ResetPasswordPage.vue](src/views/desktop/ResetPasswordPage.vue)
- [src/views/desktop/VerifyEmailPage.vue](src/views/desktop/VerifyEmailPage.vue)
- [templates/email/password_reset.tmpl](templates/email/password_reset.tmpl)

</details>



## Purpose and Scope

This page documents the security features in ezBookkeeping, including PIN codes, WebAuthn biometrics, two-factor authentication (2FA), application lock, password reset, and email verification flows. It targets developers seeking to understand cryptographic primitives, backend service logic, API endpoints, and frontend components responsible for application security.

Sources: [src/views/mobile/SettingsPage.vue:1-141](), [pkg/api/forget_passwords.go:1-186]()

---

## Overview and Feature Map

ezBookkeeping provides a multi-layered security approach. While the backend handles identity validation, password hashing, server-side 2FA verification, password reset tokens, email validation, and API/MCP token issuance, the frontend implements a local "Application Lock" (PIN and WebAuthn) to protect data on shared devices without requiring constant server round-trips for sensitive local operations.

Security-related settings are distributed across several pages in the mobile UI and consolidated into tabs or list items on desktop.

| Feature | Desktop Location | Mobile Location | Code Reference |
|---|---|---|---|
| Modify Password | User Settings → Security tab | User Profile | [src/views/mobile/users/UserProfilePage.vue:59-76]() |
| Two-Factor Authentication | User Settings → 2FA tab | Settings → Two-Factor Authentication | [src/views/mobile/SettingsPage.vue:13]() |
| Application Lock (PIN) | Settings → App Lock tab | Settings → Application Lock | [src/views/mobile/SettingsPage.vue:67]() |
| WebAuthn Registration | Settings → App Lock tab | Settings → Application Lock | [src/views/desktop/UnlockPage.vue:38-44]() |
| Device & Sessions | User Settings → Security tab | Settings → Device & Sessions | [src/views/mobile/SettingsPage.vue:14]() |
| Data Clearing | User Settings → Data Management tab | Settings → Data Management | [src/views/mobile/SettingsPage.vue:12]() |

Sources: [src/views/mobile/SettingsPage.vue:5-16](), [src/views/desktop/UnlockPage.vue:38-44]()

---

## Authentication Flows & Password Cryptography

### Password Encoding and Secret Encryption
Password hashing and secret protection on the backend utilize standard cryptographic primitives implemented in `pkg/utils/strings.go`:
- **Password Hashing**: Passwords are encoded using PBKDF2 with SHA-256 (`pbkdf2.Key`), applying 10,000 iterations and a 48-byte key length, then encoded in Base64 via `utils.EncodePassword` [pkg/utils/strings.go:234-238]().
- **Secret Encryption**: Secrets such as 2FA TOTP secrets are encrypted using AES-GCM via `utils.AESGCMEncrypt` and `utils.AESGCMDecrypt`, using a key derived from MD5 hashing the global `SecretKey` (`utils.MD5Encode`) [pkg/utils/strings.go:176-232](), [pkg/utils/strings.go:240-266]().

### Login Handler and Verification
The primary authentication entry point is `AuthorizationsApi.AuthorizeHandler` in `pkg/api/authorizations.go`:
- Checks if internal authentication is enabled via `a.CurrentConfig().EnableInternalAuth` [pkg/api/authorizations.go:61-63]().
- Validates failure limits using `a.CheckFailureCount` and `a.CheckAndIncreaseFailureCount` [pkg/api/authorizations.go:73-89]().
- Queries user credentials via `a.users.GetUserByUsernameOrEmailAndPassword` [pkg/api/authorizations.go:80]().
- Enforces user verification policies such as disabled status and mandatory email verification (`core.USER_TOKEN_TYPE_EMAIL_VERIFY`) [pkg/api/authorizations.go:96-115]().
- Generates either a standard JWT token (`tokens.CreateToken`) or a temporary 2FA-required token (`tokens.CreateRequire2FAToken`) depending on whether 2FA is active for the user [pkg/api/authorizations.go:123-146]().

Sources: [pkg/utils/strings.go:176-266](), [pkg/api/authorizations.go:59-168]()

---

## Two-Factor Authentication (2FA)

The 2FA subsystem supports Time-based One-Time Passwords (TOTP) and recovery via backup codes.

### Backend 2FA Logic & Services
The `services.TwoFactorAuthorizationService` struct manages 2FA persistence and operations:
- Retrieves and decrypts the user's 2FA secret from the database [pkg/services/twofactor_authorizations.go:53-74]().
- Generates a new TOTP key using `github.com/pquerna/otp/totp` with a 30-second period and 20-byte secret size [pkg/services/twofactor_authorizations.go:77-98]().
- Manages insertion and deletion of 2FA configurations within database transactions (`DoTransaction`) [pkg/services/twofactor_authorizations.go:117-155]().
- Recovery codes are hashed with `utils.EncodePassword` and checked/marked as used via `UseUserTwoFactorRecoveryCode` [pkg/services/twofactor_authorizations.go:166-185]().

### 2FA Backend Verification Sequence

Title: "Backend 2FA Verification Sequence"

```mermaid
sequenceDiagram
    participant C as "LoginPage.vue"
    participant A as "AuthorizationsApi"
    participant TFS as "TwoFactorAuthorizationService"
    participant U as "UserService"
    participant T as "TokenService"
    participant DB as "Database"

    C->>A: "AuthorizeHandler(c)"
    A->>U: "GetUserByUsernameOrEmailAndPassword()"
    U->>DB: "Query user"
    DB-->>U: "User data"
    U-->>A: "User data"
    A->>TFS: "ExistsTwoFactorSetting(uid)"
    TFS->>DB: "Query two_factor table"
    DB-->>TFS: "2FA status"
    TFS-->>A: "2FA enabled?"
    alt 2FA Enabled
        A->>T: "CreateRequire2FAToken(user)"
        T-->>A: "Temporary 2FA token"
        A-->>C: "2FA Required Response"
        C->>C: "User enters 2FA passcode"
        C->>A: "TwoFactorAuthorizeHandler(c)"
        A->>TFS: "ValidateTwoFactorPasscode(passcode, secret)"
        TFS->>DB: "Query two_factor table for secret"
        DB-->>TFS: "Encrypted secret"
        TFS->>TFS: "Decrypt secret (utils.DecryptSecret)"
        TFS->>TFS: "Validate passcode (totp.ValidateCustom)"
        TFS-->>A: "Passcode valid?"
        alt Passcode Valid
            A->>T: "CreateToken(user)"
            T-->>A: "Full access token"
            A-->>C: "Login Success"
        else Passcode Invalid
            A-->>C: "2FA Failed Response"
        end
    else 2FA Not Enabled
        A->>T: "CreateToken(user)"
        T-->>A: "Full access token"
        A-->>C: "Login Success"
    end
```

Sources: [pkg/services/twofactor_authorizations.go:53-185](), [pkg/utils/strings.go:234-266](), [pkg/api/authorizations.go:123-167]()

---

## Application Lock, PIN Codes, and WebAuthn

Application lock is a client-side security layer that protects local sessions using a PIN code or WebAuthn biometrics.

### Component Logic & Entity Mapping

Title: "Client-side App Lock and Unlock Architecture"

```mermaid
graph TD
    subgraph "UIComponents"
        AL_D["UnlockPage.vue Desktop"]
        PCI["PinCodeInput.vue"]
        AL_M["UnlockPage.vue Mobile"]
        PIS["PinCodeInputSheet.vue"]
    end

    subgraph "LogicCore"
        ALPB["UnlockPageBase.ts"]
        US_LIB["userstate.ts"]
        WA_LIB["webauthn.ts"]
    end

    subgraph "StateStores"
        SST["useSettingsStore"]
        UST["useUserStore"]
    end

    AL_D --> ALPB
    AL_D --> PCI

    AL_M --> ALPB
    AL_M --> PCI
    AL_M --> PIS
    
    ALPB --> US_LIB
    ALPB --> WA_LIB
    
    US_LIB --> SST
    US_LIB --> UST
```

Sources: [src/views/desktop/UnlockPage.vue:82-108](), [src/views/mobile/UnlockPage.vue:58-81](), [src/components/common/PinCodeInput.vue:1-245]()

### PIN Code Implementation
- **Input Handling**: The `PinCodeInput.vue` component manages a grid of individual digit inputs [src/components/common/PinCodeInput.vue:1-18](). It supports masking via the `secure` prop by temporarily displaying typed digits as `tel` inputs before masking them as `password` inputs after a 300ms timer (`setInputType`) [src/components/common/PinCodeInput.vue:35-42](), [src/components/common/PinCodeInput.vue:117-146](). Keyboard navigation (arrow keys, backspace, tab) and numeric validation against western Arabic or localized numerals (`NumeralSystem`) are fully implemented [src/components/common/PinCodeInput.vue:167-245]().
- **Desktop/Mobile Unlock Flow**: `UnlockPage.vue` on desktop and mobile coordinate PIN verification (`unlockTokenByPinCode`) or WebAuthn assertion (`verifyWebAuthnCredential`) using `useUnlockPageBase`.
- **Mobile PIN Input Sheet**: `PinCodeInputSheet.vue` provides a full-screen sheet for PIN entry on mobile devices, leveraging `PinCodeInput.vue` internally [src/components/mobile/PinCodeInputSheet.vue:1-27]().

Sources: [src/components/common/PinCodeInput.vue:1-245](), [src/components/mobile/PinCodeInputSheet.vue:1-81]()

---

## Password Reset and Email Verification Flows

Password recovery and email validation flows are managed by `api.ForgetPasswordsApi` and supporting frontend views (`VerifyEmailPage.vue` and `ResetPasswordPage.vue`).

### Backend Request & Reset Handlers
- **Forget Password Request**: `UserForgetPasswordRequestHandler` parses the email address, verifies rate limits via `a.CheckFailureCount`, retrieves the user via `a.users.GetUserByEmail`, checks user status (disabled, `USER_FEATURE_RESTRICTION_TYPE_FORGET_PASSWORD`, and email verification requirement), verifies SMTP configuration, and generates a password reset token via `a.tokens.CreatePasswordResetToken` before sending an asynchronous email via `a.forgetPasswords.SendPasswordResetEmail` [pkg/api/forget_passwords.go:43-110]().
- **Reset Password Handler**: `UserResetPasswordHandler` validates the user ID and status, ensures the request email matches the user's registered email, checks that the new password does not equal the old password (`a.users.IsPasswordEqualsUserPassword`), updates the user record via `a.users.UpdateUser`, and revokes all older authentication tokens issued before the reset timestamp via `a.tokens.DeleteTokensBeforeTime` [pkg/api/forget_passwords.go:113-186]().

### Password Reset Data Flow

Title: "Password Reset and Email Verification Flow"

```mermaid
sequenceDiagram
    participant C as "ResetPasswordPage.vue"
    participant API as "ForgetPasswordsApi"
    participant US as "UserService"
    participant TS as "TokenService"
    participant DB as "Database"

    C->>API: "UserResetPasswordHandler(c)"
    API->>US: "GetUserById(c, uid)"
    US->>DB: "Query user"
    DB-->>US: "User record"
    US-->>API: "User object"
    API->>API: "Validate email & restrictions"
    API->>US: "IsPasswordEqualsUserPassword(request.Password, user)"
    US-->>API: "Equals check result"
    alt Password Equals Old
        API-->>C: "ErrNewPasswordEqualsOldInvalid"
    else Valid New Password
        API->>US: "UpdateUser(c, userNew, false, false)"
        US->>DB: "Update password hash & salt"
        DB-->>US: "Success"
        API->>TS: "DeleteTokensBeforeTime(c, uid, now)"
        TS->>DB: "Revoke pre-reset tokens"
        DB-->>TS: "Tokens deleted"
        API-->>C: "Password Reset Success"
    end
```

Sources: [pkg/api/forget_passwords.go:43-186](), [src/views/desktop/ResetPasswordPage.vue:1-147](), [src/views/desktop/VerifyEmailPage.vue:1-149]()

---

## Session and Token Management

### Token Lifecycle, API, and MCP Tokens
The application issues JWT tokens for regular sessions as well as specialized API and Model Context Protocol (MCP) tokens managed by `services.TokenService` [pkg/services/tokens.go:29-45]() and exposed via `api.TokensApi` [pkg/api/tokens.go:17-44]().
- **Token Listing**: `TokenListHandler` retrieves all unexpired normal, API, and MCP tokens associated with the user UID [pkg/api/tokens.go:47-84]().
- **API Token Generation**: `TokenGenerateAPIHandler` verifies user password and feature restrictions (`USER_FEATURE_RESTRICTION_TYPE_GENERATE_API_TOKEN`) before calling `tokens.CreateAPIToken` [pkg/api/tokens.go:86-141]().
- **MCP Token Generation**: `TokenGenerateMCPHandler` verifies user password and feature restrictions (`USER_FEATURE_RESTRICTION_TYPE_MCP_ACCESS`) before calling `tokens.CreateMCPToken` [pkg/api/tokens.go:143-198]().
- **Startup Refresh**: On application bootstrap (`DesktopApp.vue`), unexpired sessions check and refresh tokens via `refreshTokenAndRevokeOldToken` [src/DesktopApp.vue:110-130]().

Sources: [pkg/services/tokens.go:29-160](), [pkg/api/tokens.go:47-198](), [src/DesktopApp.vue:110-130]()

---

# Page: Cloud Settings Sync

# Cloud Settings Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/models/user_app_cloud_setting.go](pkg/models/user_app_cloud_setting.go)
- [src/core/setting.ts](src/core/setting.ts)
- [src/stores/setting.ts](src/stores/setting.ts)
- [src/views/base/settings/AppCloudSyncPageBase.ts](src/views/base/settings/AppCloudSyncPageBase.ts)
- [src/views/base/settings/AppSettingsPageBase.ts](src/views/base/settings/AppSettingsPageBase.ts)

</details>



## Purpose and Scope
This page documents the cloud settings synchronization feature in ezBookkeeping, which persists user application preferences, UI configurations, and filtering options across different devices and platforms via the backend server, ensuring a consistent user experience.

---

## 1. Overview

ezBookkeeping allows users to sync specific application settings to the cloud. This feature is optional and can be toggled per-setting. When enabled, changes made to supported settings in the frontend are automatically pushed to the backend and stored in the user's profile.

### Key Characteristics
*   **Granular Sync**: Users can choose which specific settings (e.g., "Show Account Balance" or "Transactions Per Page") are synchronized [src/views/base/settings/AppCloudSyncPageBase.ts:22-132]().
*   **Type Safety**: Settings are categorized into types (`String`, `Number`, `Boolean`, or `StringBooleanMap`) to ensure data integrity during serialization [src/core/setting.ts:115-120]().
*   **Conflict Prevention**: The backend uses an `UpdatedUnixTime` timestamp to perform optimistic locking during updates [pkg/models/user_app_cloud_setting.go:84-87]().

Sources: [src/core/setting.ts:115-120](), [src/views/base/settings/AppCloudSyncPageBase.ts:22-132](), [pkg/models/user_app_cloud_setting.go:84-87]()

---

## 2. Data Model and Storage

### Backend Schema
The settings are stored in the `user_application_cloud_setting` table, mapped by the `UserApplicationCloudSetting` struct [pkg/models/user_app_cloud_setting.go:84-88](). Instead of a fixed column for every setting, the application uses a `BLOB` to store a JSON-serialized slice of settings for flexibility [pkg/models/user_app_cloud_setting.go:85-86]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `Uid` | `int64` | Primary Key; User ID [pkg/models/user_app_cloud_setting.go:85]() |
| `Settings` | `ApplicationCloudSettingSlice` | JSON array of `ApplicationCloudSetting` objects [pkg/models/user_app_cloud_setting.go:86]() |
| `UpdatedUnixTime` | `int64` | Last update timestamp for concurrency control [pkg/models/user_app_cloud_setting.go:87]() |

### Supported Setting Keys
Settings are identified by string keys, some of which use dot-notation for nested objects (e.g., `statistics.defaultChartDataType`) [pkg/models/user_app_cloud_setting.go:69-80](). These keys are mapped to `UserApplicationCloudSettingType` values both in the frontend [src/core/setting.ts:143-163]() and backend [pkg/models/user_app_cloud_setting.go:16-81]().

### Mapping Natural Language to Code Entities (Data Structure)

Title: "Cloud Settings Data Structures Mapping"
```mermaid
graph TD
    subgraph FrontendSpace["src/core/setting.ts"]
        A["ApplicationSettings"] -- "KeyMapping" --> B["ALL_ALLOWED_CLOUD_SYNC_APP_SETTING_KEY_TYPES"]
        B -- "Item" --> C["ApplicationCloudSetting"]
    end

    subgraph BackendSpace["pkg/models/user_app_cloud_setting.go"]
        C -- "JSONBody" --> D["UserApplicationCloudSettingsUpdateRequest"]
        D -- "Field" --> E["ApplicationCloudSettingSlice"]
        E -- "ORMMapping" --> F["UserApplicationCloudSetting"]
        F -- "Database" --> G["user_application_cloud_setting_Table"]
    end
```

Sources: [src/core/setting.ts:36-113](), [src/core/setting.ts:143-163](), [pkg/models/user_app_cloud_setting.go:16-81](), [pkg/models/user_app_cloud_setting.go:90-94]()

---

## 3. Implementation and Data Flow

### Frontend Logic (`Pinia` Store)
The `useSettingsStore` in `src/stores/setting.ts` manages the local state and triggers cloud updates.

1.  **Detection**: The store tracks which keys are currently enabled for sync in the `syncedAppSettings` ref [src/stores/setting.ts:45]().
2.  **Update Trigger**: Setter functions (e.g., `setShowAccountBalance` [src/stores/setting.ts:172-176]() or `setAutoUpdateExchangeRatesData` [src/stores/setting.ts:166-170]()) call `updateUserApplicationCloudSettingValue`.
3.  **Synchronization**: The store checks if the key is in `syncedAppSettings` before calling the API service `services.updateUserApplicationCloudSettings` [src/stores/setting.ts:117-148]().

### Backend Logic (API & Service)
The `UserApplicationCloudSettingsApi` handles incoming requests.

1.  **Permission Check**: The system verifies if the user is restricted from syncing via feature restrictions [pkg/models/user_app_cloud_setting.go:16-81]().
2.  **Validation**: The API validates that the provided values match expected types defined in `ALL_ALLOWED_CLOUD_SYNC_APP_SETTING_KEY_TYPES` [pkg/models/user_app_cloud_setting.go:16-81]().
3.  **Persistence**: The update logic updates the database via Xorm [pkg/models/user_app_cloud_setting.go:84-88]().

### Mapping Natural Language to Code Entities (Flow)

Title: "Cloud Settings Synchronization Sequence"
```mermaid
sequenceDiagram
    participant UI as "VueComponent"
    participant Store as "useSettingsStore"
    participant API as "UserApplicationCloudSettingsApi"
    participant SVC as "UserApplicationCloudSettingsService"
    participant DB as "UserDB"

    UI->>Store: "setShowAccountBalance(value)"
    Store->>Store: "updateApplicationSettingsValue()"
    Note over Store: "Check if key in syncedAppSettings"
    Store->>API: "updateUserApplicationCloudSettings(settings)"
    API->>API: "user.FeatureRestriction.Contains(USER_FEATURE_RESTRICTION_TYPE_SYNC_APPLICATION_SETTINGS)"
    API->>SVC: "UpdateUserApplicationCloudSettings(uid, settings, ...)"
    SVC->>DB: "DoTransaction(func(sess *xorm.Session))"
    DB->>DB: "sess.ID(uid).Update(userApplicationCloudSetting)"
    SVC-->>Store: "SuccessResponse"
```

Sources: [src/stores/setting.ts:117-148](), [pkg/models/user_app_cloud_setting.go:16-81]()

---

## 4. Feature Restrictions

Access to the cloud sync feature is governed by the global feature restriction system. Administrators can disable this capability for specific users by adding restrictions to the user's profile.

When restricted:
*   The frontend UI for cloud sync (defined in `ALL_APPLICATION_CLOUD_SETTINGS`) may be hidden or disabled [src/views/base/settings/AppCloudSyncPageBase.ts:22-132]().
*   The backend application settings update handlers return appropriate error responses when permissions are violated.

Sources: [src/views/base/settings/AppCloudSyncPageBase.ts:22-132]()

---

## 5. Key Functions and Classes

### Frontend: `src/stores/setting.ts`
*   `updateUserApplicationCloudSettingValue(key, value)`: Serializes the value and pushes it to the server if sync is enabled for that key [src/stores/setting.ts:117-148]().
*   `createUserApplicationCloudSetting(key)`: Prepares a local setting for its first upload to the cloud by wrapping it in an `ApplicationCloudSetting` object [src/stores/setting.ts:79-115]().
*   `updateApplicationSettingsValueAndAppSettingsFromCloudSetting(key, value)`: Updates both the reactive store and local storage when settings are downloaded from the cloud [src/stores/setting.ts:63-77]().

Sources: [src/stores/setting.ts:63-148]()

---

# Page: Internationalization and Localization

# Internationalization and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [contributors.json](contributors.json)
- [pkg/locales/all_locales.go](pkg/locales/all_locales.go)
- [pkg/locales/el.go](pkg/locales/el.go)
- [pkg/locales/hi.go](pkg/locales/hi.go)
- [pkg/locales/pl.go](pkg/locales/pl.go)
- [src/locales/de.json](src/locales/de.json)
- [src/locales/en.json](src/locales/en.json)
- [src/locales/es.json](src/locales/es.json)
- [src/locales/hi.json](src/locales/hi.json)
- [src/locales/index.ts](src/locales/index.ts)
- [src/locales/it.json](src/locales/it.json)
- [src/locales/ja.json](src/locales/ja.json)
- [src/locales/pt_BR.json](src/locales/pt_BR.json)
- [src/locales/ru.json](src/locales/ru.json)
- [src/locales/uk.json](src/locales/uk.json)
- [src/locales/vi.json](src/locales/vi.json)
- [src/locales/zh_Hans.json](src/locales/zh_Hans.json)
- [src/locales/zh_Hant.json](src/locales/zh_Hant.json)

</details>



This page provides an overview of how ezBookkeeping handles multiple languages, regional formats, and locale-specific defaults across both the Go backend and the Vue 3 frontend. The system supports comprehensive translation, multi-calendar datetime handling, number/currency formatting for over 140 currencies, and flexible user preferences.

As a parent page, this section offers a high-level architectural overview. For deep technical details, see the child pages:
- [Translation System](#5.1) — Explain the translation file structure, `vue-i18n` integration, backend `pkg/locales`, language detection/fallback mechanisms, and the CI i18n progress script
- [DateTime and Calendar Support](#5.2) — Document the datetime formatting system supporting multiple calendar types (Gregorian, Buddhist, Chinese, Persian), fiscal years, and timezones
- [Number and Currency Formatting](#5.3) — Explain numeral system support, decimal separators, digit grouping, and currency display for 140+ currencies
- [Locale-Specific Defaults and Preferences](#5.4) — Document how each locale defines defaults for currency, date formats, first day of week, and other preferences

---

## Supported Languages

The application currently supports 22 language variants. The supported languages are defined in the frontend registry [src/locales/index.ts:42-199]() and mirrored in the backend package `pkg/locales`.

| Language Tag | English Name | Native Name | Default Currency | First Day of Week |
|---|---|---|---|---|
| `de` | German | Deutsch | EUR [src/locales/de.json:32]() | Monday [src/locales/de.json:33]() |
| `el` | Greek | Ελληνικά | — | — |
| `en` | English | English | USD [src/locales/en.json:32]() | Sunday [src/locales/en.json:33]() |
| `es` | Spanish | Español | EUR [src/locales/es.json:32]() | Monday [src/locales/es.json:33]() |
| `fr` | French | Français | EUR [src/locales/index.ts:72-76]() | Monday [src/locales/index.ts:72-76]() |
| `it` | Italian | Italiano | EUR [src/locales/it.json:32]() | Monday [src/locales/it.json:33]() |
| `ja` | Japanese | 日本語 | JPY [src/locales/ja.json:32]() | Sunday [src/locales/ja.json:33]() |
| `kn` | Kannada | ಕನ್ನಡ | — | — |
| `ko` | Korean | 한국어 | — | — |
| `nl` | Dutch | Nederlands | — | — |
| `pl` | Polish | Polski | PLN [src/locales/index.ts:113-118]() | Monday [src/locales/index.ts:113-118]() |
| `pt-BR` | Portuguese (Brazil) | Português (Brasil) | BRL [src/locales/pt_BR.json:32]() | Sunday [src/locales/pt_BR.json:33]() |
| `ro` | Romanian | Română | RON [src/locales/index.ts:127-132]() | Monday [src/locales/index.ts:127-132]() |
| `ru` | Russian | Русский | RUB [src/locales/ru.json:32]() | Monday [src/locales/ru.json:33]() |
| `sl` | Slovenian | Slovenščina | EUR [src/locales/index.ts:141-146]() | Monday [src/locales/index.ts:141-146]() |
| `ta` | Tamil | தமிழ் | INR [src/locales/index.ts:148-153]() | Sunday [src/locales/index.ts:148-153]() |
| `th` | Thai | ภาษาไทย | THB [src/locales/index.ts:155-160]() | Sunday [src/locales/index.ts:155-160]() |
| `tr` | Turkish | Türkçe | TRY [src/locales/index.ts:162-167]() | Monday [src/locales/index.ts:162-167]() |
| `uk` | Ukrainian | Українська | UAH [src/locales/uk.json:32]() | Monday [src/locales/uk.json:33]() |
| `vi` | Vietnamese | Tiếng Việt | VND [src/locales/vi.json:32]() | Monday [src/locales/vi.json:33]() |
| `zh-Hans` | Chinese (Simplified) | 中文 (简体) | CNY [src/locales/zh_Hans.json:32]() | Monday [src/locales/zh_Hans.json:33]() |
| `zh-Hant` | Chinese (Traditional) | 中文 (繁體) | TWD [src/locales/zh_Hant.json:32]() | Sunday [src/locales/zh_Hant.json:33]() |

Sources: [src/locales/index.ts:41-199](), [src/locales/en.json:7-30](), [src/locales/zh_Hans.json:7-30](), [src/locales/de.json:31-33](), [src/locales/es.json:31-33](), [src/locales/it.json:31-33](), [src/locales/ja.json:31-33](), [src/locales/pt_BR.json:31-33](), [src/locales/ru.json:31-33](), [src/locales/uk.json:31-33](), [src/locales/vi.json:31-33](), [src/locales/zh_Hant.json:31-33]()

---

## Architecture and Data Flow

The i18n architecture bridges natural language resources (JSON files and localized strings) to runtime code entities in both the TypeScript frontend and the Go backend.

### Diagram: Locale Data Flow Architecture
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        LF["LocaleJSONFiles\n(en.json, zh_Hans.json, es.json)"]
        LG["GoLocaleVariables\n(pkg/locales/*.go)"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        IDX["ALL_LANGUAGES Record<string, LanguageInfo>\nin src/locales/index.ts"]
        ALG["AllLanguages map[string]*LocaleInfo\nin pkg/locales/all_locales.go"]
        FE["Vue3App / vue-i18n"]
        BE["GoAPI / ServerServices"]
    end

    LF -->|"imported by"| IDX
    LG -->|"registered in"| ALG
    IDX -->|"used by"| FE
    ALG -->|"used by"| BE
```

Sources: [src/locales/index.ts:1-199](), [src/locales/en.json:1-162]()

---

## Language Registry and Structure

Frontend language definitions rely on `ALL_LANGUAGES` in [src/locales/index.ts:42-199](), where each entry implements the `LanguageInfo` interface [src/locales/index.ts:24-31](). `DEFAULT_LANGUAGE` is initialized to `'en'` [src/locales/index.ts:39]().

### Diagram: Language Registry Code Entities
```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        en["en.json"]
        zh_Hans["zh_Hans.json"]
        es["es.json"]
        de["de.json"]
        ja["ja.json"]
        ru["ru.json"]
        vi["vi.json"]
        uk["uk.json"]
        it["it.json"]
        ptBR["pt_BR.json"]
        zhHant["zh_Hant.json"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        ALL_LANGUAGES["ALL_LANGUAGES\nRecord<string, LanguageInfo>"]
        DEFAULT_LANGUAGE["DEFAULT_LANGUAGE = 'en'"]
        LanguageInfo["LanguageInfo interface"]
        LanguageOption["LanguageOption interface"]
    end

    en --> ALL_LANGUAGES
    zh_Hans --> ALL_LANGUAGES
    es --> ALL_LANGUAGES
    de --> ALL_LANGUAGES
    ja --> ALL_LANGUAGES
    ru --> ALL_LANGUAGES
    vi --> ALL_LANGUAGES
    uk --> ALL_LANGUAGES
    it --> ALL_LANGUAGES
    ptBR --> ALL_LANGUAGES
    zhHant --> ALL_LANGUAGES
    ALL_LANGUAGES --> LanguageInfo
```

Sources: [src/locales/index.ts:24-199](), [src/locales/en.json:1-30](), [src/locales/zh_Hans.json:1-30]()

---

## Sub-System Overview and Child Links

Each locale file encompasses sections for UI translations, default preferences, date/time formatting templates, and parameterized messages. 

### Diagram: Sub-System Mapping to Code and Features
```mermaid
graph LR
    subgraph LocaleJSONFiles["LocaleJSONFiles"]
        TRANS["UITranslations\n(labels, errors, messages)"]
        DEFS["LocaleDefaults\n(currency, date order, numeral)"]
        FMTS["FormatStrings\n(date/time templates)"]
    end

    subgraph ChildPages["ChildPages"]
        TS["5.1 Translation System\n(ALL_LANGUAGES / vue-i18n)"]
        DT["5.2 DateTime & Calendar Support\n(Gregorian, Buddhist, Chinese, Persian)"]
        NC["5.3 Number & Currency Formatting\n(Numeral systems, decimal separators)"]
        LSP["5.4 Locale-Specific Defaults and Preferences\n(User profile settings)"]
    end

    TRANS --> TS
    DEFS --> LSP
    FMTS --> DT
    DEFS --> NC
```

Sources: [src/locales/index.ts:1-199](), [src/locales/en.json:30-162]()

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-windows-package/action.yml](.github/actions/build-windows-package/action.yml)
- [.github/actions/push-linux-docker/action.yml](.github/actions/push-linux-docker/action.yml)
- [.github/scripts/update-i18n-progress.js](.github/scripts/update-i18n-progress.js)
- [.github/workflows/update-i18n-progress.yml](.github/workflows/update-i18n-progress.yml)
- [README.md](README.md)
- [contributors.json](contributors.json)
- [pkg/locales/all_locales.go](pkg/locales/all_locales.go)
- [pkg/locales/el.go](pkg/locales/el.go)
- [pkg/locales/hi.go](pkg/locales/hi.go)
- [pkg/locales/pl.go](pkg/locales/pl.go)
- [src/locales/de.json](src/locales/de.json)
- [src/locales/en.json](src/locales/en.json)
- [src/locales/es.json](src/locales/es.json)
- [src/locales/hi.json](src/locales/hi.json)
- [src/locales/index.ts](src/locales/index.ts)
- [src/locales/it.json](src/locales/it.json)
- [src/locales/ja.json](src/locales/ja.json)
- [src/locales/kn.json](src/locales/kn.json)
- [src/locales/nl.json](src/locales/nl.json)
- [src/locales/pt_BR.json](src/locales/pt_BR.json)
- [src/locales/ru.json](src/locales/ru.json)
- [src/locales/tr.json](src/locales/tr.json)
- [src/locales/uk.json](src/locales/uk.json)
- [src/locales/vi.json](src/locales/vi.json)
- [src/locales/zh_Hans.json](src/locales/zh_Hans.json)
- [src/locales/zh_Hant.json](src/locales/zh_Hant.json)

</details>



The Translation System manages all user-facing text across ezBookkeeping's frontend and backend, enabling the application to support multiple languages with comprehensive locale-specific content. This system handles the loading, organization, and delivery of translations for UI labels, error messages, format strings, and locale-specific data such as currency names, timezone labels, and category defaults.

For information about datetime and calendar formatting, see [DateTime and Calendar Support](). For number and currency formatting, see [Number and Currency Formatting](). For locale-specific defaults and preferences, see [Locale-Specific Defaults and Preferences]().

Sources: [src/locales/index.ts:39](), [pkg/locales/all_locales.go:1-74]()

## Supported Languages

ezBookkeeping supports numerous languages with full translations, each registered with metadata defining display names, text direction, and alternative language tags. The default language fallback is set to English (`en`) [src/locales/index.ts:39]().

### Language Registration Table

| Language Code | Native Name | English Name | Alternative Tag | Direction |
|---|---|---|---|---|
| `de` | Deutsch | German | de-DE | ltr |
| `el` | Ελληνικά | Greek | el-GR | ltr |
| `en` | English | English | en-US | ltr |
| `es` | Español | Spanish | es-ES | ltr |
| `fr` | Français | French | fr-FR | ltr |
| `it` | Italiano | Italian | it-IT | ltr |
| `ja` | 日本語 | Japanese | ja-JP | ltr |
| `kn` | ಕನ್ನಡ | Kannada | kn-IN | ltr |
| `ko` | 한국어 | Korean | ko-KR | ltr |
| `nl` | Nederlands | Dutch | nl-NL | ltr |
| `pl` | Polski | Polish | pl-PL | ltr |
| `pt-BR` | Português (Brasil) | Portuguese (Brazil) | pt-BR | ltr |
| `ro` | Română | Romanian | ro-RO | ltr |
| `ru` | Русский | Russian | ru-RU | ltr |
| `sl` | Slovenščina | Slovenian | sl-SI | ltr |
| `ta` | தமிழ் | Tamil | ta-IN | ltr |
| `th` | ภาษาไทย | Thai | th-TH | ltr |
| `tr` | Türkçe | Turkish | tr-TR | ltr |
| `uk` | Українська | Ukrainian | uk-UA | ltr |
| `vi` | Tiếng Việt | Vietnamese | vi-VN | ltr |
| `zh-Hans` | 中文 (简体) | Chinese (Simplified) | zh-CN | ltr |
| `zh-Hant` | 中文 (繁體) | Chinese (Traditional) | zh-TW | ltr |

Sources: [src/locales/index.ts:42-197](), [pkg/locales/all_locales.go:8-74]()

## Translation File Structure

Each language is defined in a JSON file containing organized sections of translation keys. The structure is consistent across all languages, with English serving as the reference implementation.

Title: "TranslationJSONOrganization"
```mermaid
graph TB
    subgraph "Translation_File_Structure"
        Root["LanguageJSONFile"]
        
        Global["global"]
        Language["language"]
        Default["default"]
        Format["format"]
        DataExport["dataExport"]
        Calendar["calendar"]
        DateTime["datetime"]
        Granularity["granularity"]
        Numeral["numeral"]
        Color["color"]
        Timezone["timezone"]
        Currency["currency"]
        Category["category"]
        MapProvider["mapprovider"]
        Error["error"]
        
        Root --> Global
        Root --> Language
        Root --> Default
        Root --> Format
        Root --> DataExport
        Root --> Calendar
        Root --> DateTime
        Root --> Granularity
        Root --> Numeral
        Root --> Color
        Root --> Timezone
        Root --> Currency
        Root --> Category
        Root --> MapProvider
        Root --> Error
    end
```
Sources: [src/locales/index.ts:42-197](), [pkg/locales/all_locales.go:8-74]()

## Frontend Translation System and Code Entity Bridge

The frontend uses `vue-i18n` for translation management, with custom loaders and metadata handling defined in `src/locales/index.ts`. The `useI18n` composable relies on `useVueI18n` to provide access to translation functions and locale-specific data across components.

Title: "FrontendNaturalLanguageToCodeEntitySpace"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NatText["NativeAndEnglishLanguageNamesAndUILabels"]
    end
    
    subgraph "CodeEntitySpace"
        LangInfo["LanguageInfoInterface"]
        AllLangs["ALL_LANGUAGESRecord"]
        VueI18nInstance["vuei18nInstanceViaUseVueI18n"]
        UseI18nComposable["useI18nComposable"]
    end
    
    NatText --> LangInfo
    LangInfo --> AllLangs
    AllLangs --> VueI18nInstance
    VueI18nInstance --> UseI18nComposable
```
Sources: [src/locales/index.ts:24-31](), [src/locales/index.ts:42-197]()

### LanguageInfo Interface and ALL_LANGUAGES Registry

Language metadata structures are defined by the `LanguageInfo` interface [src/locales/index.ts:24-31]():

```typescript
export interface LanguageInfo {
    readonly name: string;
    readonly displayName: string;
    readonly alternativeLanguageTag: string;
    readonly aliases?: string[];
    readonly textDirection: 'ltr' | 'rtl';
    readonly content: object;
}
```

The `ALL_LANGUAGES` record maps string keys to fully typed language definitions [src/locales/index.ts:42-197]():

```typescript
export const ALL_LANGUAGES: Record<string, LanguageInfo> = { ... }
```

Sources: [src/locales/index.ts:24-31](), [src/locales/index.ts:42-197]()

## Backend Translation System and Code Entity Bridge

The backend Go code maintains its own translation package (`pkg/locales`) primarily for server-side error messages, API responses, and default category names.

Title: "BackendNaturalLanguageToCodeEntitySpace"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ServerText["ServerErrorMessageAndCategoryNames"]
    end
    
    subgraph "CodeEntitySpace"
        LocaleStruct["LocaleInfoStruct"]
        AllLanguagesMap["AllLanguagesMap"]
        ErrorAPI["ErrorResponseHandler"]
    end
    
    ServerText --> LocaleStruct
    LocaleStruct --> AllLanguagesMap
    AllLanguagesMap --> ErrorAPI
```
Sources: [pkg/locales/all_locales.go:8-74]()

### Backend Locale Registration

The backend registers languages in an `AllLanguages` map containing pointers to `LocaleInfo` structures [pkg/locales/all_locales.go:8-74]():

```go
var AllLanguages = map[string]*LocaleInfo{
	"de": { Content: de },
	"en": { Content: en },
    // ...
}
```

Sources: [pkg/locales/all_locales.go:8-74]()

## Translation Key Organization and Parameterization

Translation keys follow a hierarchical dot-notation structure for logical organization.

### Key Naming Patterns

| Pattern | Example | Purpose |
|---|---|---|
| `global.*` | `global.app.title` | Application-wide constants |
| `language.*` | `language.English` | Language names for UI selector |
| `default.*` | `default.currency` | Default locale settings |
| `format.*.*` | `format.longDate.YearMonthDay` | Format string templates |
| `dataExport.*` | `dataExport.defaultExportFilename` | Filename templates for exports |

Sources: [src/locales/index.ts:42-197](), [pkg/locales/all_locales.go:8-74]()

### Parameterized Translations

Many translation strings support parameter substitution using curly braces, which are evaluated at runtime by `vue-i18n` [src/locales/en.json:1-46](), [src/locales/es.json:1-46]().

Sources: [src/locales/en.json:1-46](), [src/locales/es.json:1-46]()

## Language Detection and Fallback

The system implements a multi-level fallback strategy to ensure users always see content in an understandable language.

Title: "LanguageSelectionStrategy"
```mermaid
sequenceDiagram
    participant User as "UserPreferencePiniaStore"
    participant Browser as "BrowserHeaderAcceptLanguage"
    participant Script as "HtmlLangAttribute"
    participant Default as "DEFAULT_LANGUAGE_EN"
    
    User->>User: Check persistent user settings
    alt Not Logged In / No Setting
        Browser->>Browser: Check navigator.languages
        alt Not Found
            Script->>Script: Check document.documentElement.lang
            alt Not Found
                Default->>Default: Fallback to 'en'
            end
        end
    end
```
Sources: [src/locales/index.ts:39]()

## CI Internationalization Progress Tracking

ezBookkeeping maintains automated translation tracking via a CI workflow and script. The script calculates key completion percentages for all registered translation files relative to the reference English (`en.json`) file and automatically injects the translation progress table into `README.md`.

- **Workflow Definition:** [\.github/workflows/update-i18n-progress.yml]()
- **Progress Script:** [\.github/scripts/update-i18n-progress.js]()

Sources: [README.md:131-137](), [.github/workflows/update-i18n-progress.yml]()

## Maintenance and Extension

To add a new language to the system:

1. Create a translation JSON file in `src/locales/` (e.g., `fr.json`).
2. Populate the file following the structure of existing JSON files.
3. Register the file in `src/locales/index.ts` by adding it to the `ALL_LANGUAGES` map [src/locales/index.ts:42-197]().
4. Register the backend equivalent in `pkg/locales/all_locales.go` by adding the corresponding map to `AllLanguages` [pkg/locales/all_locales.go:8-74]().

Sources: [src/locales/index.ts:42-197](), [pkg/locales/all_locales.go:8-74]()

---

# Page: DateTime and Calendar Support

# DateTime and Calendar Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/DateTimeSelectionBase.ts](src/components/base/DateTimeSelectionBase.ts)
- [src/components/base/FiscalYearStartSelectionBase.ts](src/components/base/FiscalYearStartSelectionBase.ts)
- [src/components/desktop/CurrencySelect.vue](src/components/desktop/CurrencySelect.vue)
- [src/components/desktop/DateRangeSelectionDialog.vue](src/components/desktop/DateRangeSelectionDialog.vue)
- [src/components/desktop/DateTimeSelect.vue](src/components/desktop/DateTimeSelect.vue)
- [src/components/desktop/FiscalYearStartSelect.vue](src/components/desktop/FiscalYearStartSelect.vue)
- [src/components/desktop/LanguageSelect.vue](src/components/desktop/LanguageSelect.vue)
- [src/components/mobile/DateRangeSelectionSheet.vue](src/components/mobile/DateRangeSelectionSheet.vue)
- [src/components/mobile/DateSelectionSheet.vue](src/components/mobile/DateSelectionSheet.vue)
- [src/components/mobile/DateTimeSelectionSheet.vue](src/components/mobile/DateTimeSelectionSheet.vue)
- [src/components/mobile/FiscalYearStartSelectionSheet.vue](src/components/mobile/FiscalYearStartSelectionSheet.vue)
- [src/core/datetime.ts](src/core/datetime.ts)
- [src/lib/__tests__/datetime.test.ts](src/lib/__tests__/datetime.test.ts)
- [src/lib/datetime.ts](src/lib/datetime.ts)
- [src/locales/helpers.ts](src/locales/helpers.ts)
- [src/styles/desktop/components/_setting-items.scss](src/styles/desktop/components/_setting-items.scss)
- [src/styles/desktop/index.scss](src/styles/desktop/index.scss)
- [src/views/desktop/settings/StatisticsSettingPage.vue](src/views/desktop/settings/StatisticsSettingPage.vue)
- [src/views/desktop/users/UserBasicSettingPage.vue](src/views/desktop/users/UserBasicSettingPage.vue)

</details>



ezBookkeeping's datetime system provides a calendar-agnostic abstraction layer supporting four calendar types (Gregorian, Buddhist, Chinese, Persian), over 400 IANA timezones, and locale-specific date/time formatting. The system separates underlying storage (Unix timestamps in UTC) from display (localized formatting per user preferences).

Sources: [src/locales/helpers.ts:57-60](), [src/lib/datetime.ts:103-134]()

---

## 1. DateTime System Architecture

The ezBookkeeping DateTime system is built on a multi-layer architecture that abstracts calendar and timezone operations to support diverse international requirements.

### Diagram: DateTime System Layered Architecture (Natural Language to Code Entities)
```mermaid
graph TB
    subgraph "UserStore" ["User Preferences - src/stores/user.ts"]
        currentUserCalendarDisplayType["calendarType"]
        currentUserDateDisplayType["dateFormat"]
        currentUserLongDateFormat["longDateFormat"]
        currentUserShortDateFormat["shortDateFormat"]
    end
    
    subgraph "I18nHelpers" ["i18n Helpers - src/locales/helpers.ts"]
        formatUnixTime["formatUnixTime()"]
        formatDateTime["formatDateTime()"]
        parseDateTimeFromUnixTime["parseDateTimeFromUnixTime()"]
    end
    
    subgraph "DateTimeLib" ["DateTime Library - src/lib/datetime.ts"]
        DateTimeInterface["DateTime interface - src/core/datetime.ts"]
        MomentDateTimeClass["MomentDateTime class - src/lib/datetime.ts"]
        parseDateTimeFromString["parseDateTimeFromString()"]
        getLocalizedCalendarYear["getLocalizedCalendarYear()"]
    end
    
    subgraph "CoreTypes" ["Core Types"]
        CalendarTypeEnum["CalendarType enum - src/core/calendar.ts"]
        WeekDayEnum["WeekDay enum - src/core/datetime.ts"]
        KnownDateTimeFormatEnum["KnownDateTimeFormat enum - src/core/datetime.ts"]
    end
    
    subgraph "External" ["External Dependencies"]
        moment_timezone["moment-timezone IANA database"]
        jalaali["jalaali-js Persian calendar"]
    end
    
    currentUserCalendarDisplayType --> CalendarTypeEnum
    formatUnixTime --> MomentDateTimeClass
    
    MomentDateTimeClass --> DateTimeInterface
    MomentDateTimeClass --> moment_timezone
    MomentDateTimeClass --> jalaali
    
    parseDateTimeFromUnixTime --> MomentDateTimeClass
```

**Key Components**:

| Layer | Purpose | Key Files |
|-------|---------|-----------|
| User Store | Access current user's datetime preferences | [src/locales/helpers.ts:57-60]() |
| i18n Helpers | Format timestamps using user preferences | [src/locales/helpers.ts:1-11]() |
| DateTime Library | Calendar-agnostic datetime operations via `MomentDateTime` | [src/lib/datetime.ts:103-134]() |
| Core Types | Enumerations for calendar/format types | [src/core/datetime.ts:17-52]() |

Sources: [src/locales/helpers.ts:1-60](), [src/lib/datetime.ts:103-134](), [src/core/datetime.ts:17-52]()

---

## 2. Calendar System Support

ezBookkeeping supports four different calendar systems. Each system has its own year numbering and month structures, handled by specialized logic in the `MomentDateTime` class [src/lib/datetime.ts:103-134]().

**Supported Calendar Systems**

| Calendar Type | Description | Implementation | Year Offset |
|---------------|-------------|----------------|-------------|
| `CalendarType.Gregorian` | ISO 8601 standard | `moment-timezone` | - |
| `CalendarType.Buddhist` | Gregorian + 543 years | `MomentDateTime.getLocalizedCalendarYear()` [src/lib/datetime.ts:141-142]() | +543 |
| `CalendarType.Chinese` | Lunar calendar | `getChineseYearMonthDayInfo()` [src/lib/datetime.ts:70-71]() | Variable |
| `CalendarType.Persian` | Solar Hijri (Jalali) | `jalaali-js` library [src/lib/datetime.ts:5]() | Variable |

The `CalendarType` enum defines the supported systems in the core type definitions [src/core/datetime.ts:2-3]().

### Diagram: Calendar Type Resolution Flow
```mermaid
graph LR
    Userpref["User Preferences"]
    CalendarTypeEnum["CalendarType enum - src/core/calendar.ts"]
    MomentDateTimegetYear["MomentDateTime.getLocalizedCalendarYear() - src/lib/datetime.ts"]
    formattedoutput["Formatted output string"]
    
    Userpref --> CalendarTypeEnum
    CalendarTypeEnum --> MomentDateTimegetYear
    MomentDateTimegetYear --> formattedoutput
```

Example code flow for year calculation:
1. `MomentDateTime` checks `options.calendarType` in [src/lib/datetime.ts:140-150]().
2. If `CalendarType.Buddhist`, it adds 543 to the Gregorian year [src/lib/datetime.ts:142]().
3. If `CalendarType.Chinese`, it calls `getChineseDateInfo()` using data from [src/lib/calendar/chinese_calendar.ts:69-71]().
4. If `CalendarType.Persian`, it calculates the Persian year using `jalaali-js` via `getPersianDateInfo()` [src/lib/datetime.ts:146]().

Sources: [src/lib/datetime.ts:1-5](), [src/lib/datetime.ts:70-71](), [src/lib/datetime.ts:140-150](), [src/core/datetime.ts:2-3]()

---

## 3. Date and Time Formats

The system provides extensive format customization for both dates and times. The `MomentDateTime` class defines a `tokenFormatFuncs` map [src/lib/datetime.ts:104-126]() that translates standard format tokens (`YY`, `YYYY`, `M`, `MM`, etc.) into localized values based on the active calendar and numeral system.

**Format Token Mapping**

| Token | Purpose | Implementation |
|-------|---------|----------------|
| `YYYY` | 4-digit Year | `d.getLocalizedCalendarYear(options)` [src/lib/datetime.ts:106]() |
| `MMMM` | Full Month Name | `d.getLocalizedCalendarMonthDisplayName(options)` [src/lib/datetime.ts:110]() |
| `dddd` | Full Weekday Name | `d.getWeekDayDisplayName(options)` [src/lib/datetime.ts:115]() |
| `hh` | 12-hour Hour | `getHourIn12HourFormat(d.getHour())` [src/lib/datetime.ts:119]() |
| `A` | AM/PM Indicator | `d.getDisplayAMPM(options)` [src/lib/datetime.ts:124]() |

Sources: [src/core/datetime.ts:17-52](), [src/lib/datetime.ts:104-126]()

---

## 4. Timezone Handling

The system supports standard IANA timezones and provides utilities for offset calculations.

### Frontend Implementation
The frontend uses `moment-timezone` and provides specialized support for fixed offsets [src/lib/datetime.ts:1-3]().
- **Fixed Timezone Support**: The frontend initializes a range of fixed-offset timezones (from UTC-12:00 to UTC+14:00) during application startup [src/lib/datetime.ts:86-101](). This ensures that if a specific IANA timezone name is missing, the system can fall back to a generated name like `Fixed/Timezone+480` [src/lib/datetime.ts:82-84]().
- **Utilities**:
    - `getBrowserTimezoneName`: Retrieves the current browser timezone [src/locales/helpers.ts:243]().
    - `getTimezoneOffset`: Calculates the offset for a specific timezone [src/locales/helpers.ts:241]().
    - `getBrowserTimezoneOffset`: Retrieves the offset for the local environment [src/locales/helpers.ts:229]().

Sources: [src/lib/datetime.ts:1-3](), [src/lib/datetime.ts:82-84](), [src/lib/datetime.ts:86-101](), [src/locales/helpers.ts:229](), [src/locales/helpers.ts:241](), [src/locales/helpers.ts:243]()

---

## 5. Fiscal Year Support

Fiscal years allow users to track finances based on a custom start date [src/core/fiscalyear.ts:3-92](). The `FiscalYearStart` class manages this logic using bitwise representations (month in high byte, day in low byte) [src/core/fiscalyear.ts:26-30]().

**Implementation Details**:
- **Logic**: `getFiscalYearTimeRangeFromUnixTime` and `getFiscalYearTimeRangeFromYear` calculate boundaries for reporting [src/locales/helpers.ts:237-238]().
- **Base Logic**: `useFiscalYearStartSelectionBase` provides composables for selecting fiscal year start dates [src/components/base/FiscalYearStartSelectionBase.ts:45-105]().
- **Desktop UI**: `FiscalYearStartSelect.vue` provides a specialized selection interface using a `v-select` and a `date-time-picker` [src/components/desktop/FiscalYearStartSelect.vue:2-30]().
- **Mobile UI**: `FiscalYearStartSelectionSheet.vue` handles selection on mobile devices using a Framework7 sheet [src/components/mobile/FiscalYearStartSelectionSheet.vue:2-29]().

Sources: [src/core/fiscalyear.ts:3-92](), [src/locales/helpers.ts:237-238](), [src/components/base/FiscalYearStartSelectionBase.ts:45-105](), [src/components/desktop/FiscalYearStartSelect.vue:2-30](), [src/components/mobile/FiscalYearStartSelectionSheet.vue:2-29]()

---

## 6. Integration with UI Components

DateTime settings affect many UI components, especially transaction entry and filtering. The application utilizes platform-specific wrappers around a common `DateTimePicker` component.

**DateTime Selection Components**

| Component | Platform | Key Features |
|-----------|----------|--------------|
| `DateTimeSelect.vue` | Desktop | Dropdown with calendar, 12/24h time support, and AM/PM toggle [src/components/desktop/DateTimeSelect.vue:2-71]() |
| `DateTimeSelectionSheet.vue` | Mobile | Swipeable sheet with separate Date and Time modes, supporting meridiem indicator placement [src/components/mobile/DateTimeSelectionSheet.vue:2-86]() |
| `DateRangeSelectionDialog.vue` | Desktop | Modal for selecting date ranges with support for preset ranges [src/components/desktop/DateRangeSelectionDialog.vue:2-33]() |
| `DateRangeSelectionSheet.vue` | Mobile | Mobile sheet for selecting transaction filtering ranges [src/components/mobile/DateRangeSelectionSheet.vue:2-33]() |

### Diagram: UI Logic Association (Natural Language to Code Entities)
```mermaid
graph TD
    subgraph "BaseLogic" ["Base Logic - src/components/base/"]
        DTSB["useDateTimeSelectionBase.ts"]
        DRSB["useDateRangeSelectionBase.ts"]
    end

    subgraph "DesktopUI" ["Desktop Components - src/components/desktop/"]
        D_DT["DateTimeSelect.vue"]
        D_DR["DateRangeSelectionDialog.vue"]
    end

    subgraph "MobileUI" ["Mobile Components - src/components/mobile/"]
        M_DT["DateTimeSelectionSheet.vue"]
        M_DR["DateRangeSelectionSheet.vue"]
    end

    DTSB --> D_DT
    DTSB --> M_DT
    DRSB --> D_DR
    DRSB --> M_DR
```

Sources: [src/components/desktop/DateTimeSelect.vue:2-71](), [src/components/mobile/DateTimeSelectionSheet.vue:2-86](), [src/components/desktop/DateRangeSelectionDialog.vue:2-33](), [src/components/mobile/DateRangeSelectionSheet.vue:2-33](), [src/components/base/FiscalYearStartSelectionBase.ts:1-105]()

---

# Page: Number and Currency Formatting

# Number and Currency Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/core/numeral.go](pkg/core/numeral.go)
- [pkg/validators/currency.go](pkg/validators/currency.go)
- [src/components/base/AccountBalanceTrendsChartBase.ts](src/components/base/AccountBalanceTrendsChartBase.ts)
- [src/components/desktop/AccountBalanceTrendsChart.vue](src/components/desktop/AccountBalanceTrendsChart.vue)
- [src/components/mobile/AccountBalanceTrendsBarChart.vue](src/components/mobile/AccountBalanceTrendsBarChart.vue)
- [src/consts/currency.ts](src/consts/currency.ts)
- [src/core/currency.ts](src/core/currency.ts)
- [src/core/numeral.ts](src/core/numeral.ts)
- [src/lib/__tests__/fiscal_year.test.ts](src/lib/__tests__/fiscal_year.test.ts)
- [src/lib/__tests__/math.test.ts](src/lib/__tests__/math.test.ts)
- [src/lib/__tests__/numeral.test.ts](src/lib/__tests__/numeral.test.ts)
- [src/lib/calendar/__tests__/chinese_calendar.test.ts](src/lib/calendar/__tests__/chinese_calendar.test.ts)
- [src/lib/numeral.ts](src/lib/numeral.ts)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



This document describes the number and currency formatting system in ezBookkeeping, which provides comprehensive support for displaying numeric values and monetary amounts across different locales and cultural conventions. The system supports 5 numeral systems, multiple decimal separator and digit grouping options, and 140+ ISO 4217 currencies with locale-aware display formatting.

For information about date and time formatting, see [DateTime and Calendar Support](). For general translation and locale detection, see [Translation System]().

---

## Overview

The number and currency formatting system consists of three main components:

1. **Numeral System Support** - Converting between Western Arabic and alternative numeral systems (Eastern Arabic, Persian, Burmese, Devanagari).
2. **Number Formatting** - Applying decimal separators, digit grouping, and precision rules via formatting options.
3. **Currency Display** - Combining formatted amounts with currency symbols and handling 140+ ISO 4217 currencies defined across backend validation maps and frontend constants.

Each locale defines default formatting preferences (e.g., `numeralSystem`, `decimalSeparator`, `digitGrouping`) within its localization configuration. High-precision arithmetic is enforced using `BigDecimal` wrappers around `decimal.js` on the frontend `[src/lib/numeral.ts:19-31]()` and standard parsing utilities on the backend `[pkg/core/numeral.go:7-19](), [pkg/validators/currency.go:11-172]()`.

Sources: `[src/core/numeral.ts:40-47](), [src/lib/numeral.ts:19-31](), [src/consts/currency.ts:5-293](), [pkg/core/numeral.go:7-19](), [pkg/validators/currency.go:11-172]()`

---

## Numeral System Architecture

ezBookkeeping explicitly defines five numeral systems in both the frontend (`src/core/numeral.ts`) and backend (`pkg/core/numeral.go`). The system uses the Unicode "Zero" digit as a base to map all digits (0-9) for a given system.

### Supported Systems

| System Name | Type ID | Zero Digit | Unicode | Example Digits |
| :--- | :--- | :--- | :--- | :--- |
| **Western Arabic** | 1 | `0` | `\u0030` | 0123456789 |
| **Eastern Arabic** | 2 | `٠` | `\u0660` | ٠١٢٣٤٥٦٧٨٩ |
| **Persian Digits** | 3 | `۰` | `\u06F0` | ۰۱۲۳۴۵۶۷۸۹ |
| **Burmese Numerals** | 4 | `၀` | `\u1040` | ၀၁getValue... |
| **Devanagari Numerals** | 5 | `०` | `\u0966` | ०१२३४५६७८९ |

### Code Mapping Diagram

The following diagram bridges the natural language names used in localization files to the specific class instances and constants in the code.

Title: "Numeral System Entity Mapping"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        LangEN[""WesternArabicNumerals""]
        LangEA[""EasternArabicNumerals""]
        LangPE[""PersianDigits""]
        LangBU[""BurmeseNumerals""]
        LangDE[""DevanagariNumerals""]
    end

    subgraph "Code_Entity_Space_SrcCoreNumeral"
        NumeralClass[""class NumeralSystem""]
        Western[""NumeralSystem.WesternArabicNumerals""]
        Eastern[""NumeralSystem.EasternArabicNumerals""]
        Persian[""NumeralSystem.PersianDigits""]
        Burmese[""NumeralSystem.BurmeseNumerals""]
        Devanagari[""NumeralSystem.DevanagariNumerals""]
    end
    
    subgraph "Backend_Space_PkgCoreNumeral"
        GoWestern[""NUMERAL_SYSTEM_WESTERN_ARABIC_NUMERALS""]
        GoEastern[""NUMERAL_SYSTEM_EASTERN_ARABIC_NUMERALS""]
        GoPersian[""NUMERAL_SYSTEM_PERSIAN_DIGITS""]
        GoBurmese[""NUMERAL_SYSTEM_BURMESE_NUMERALS""]
        GoDevanagari[""NUMERAL_SYSTEM_DEVANAGARI_NUMERALS""]
    end
    
    LangEN -.-> Western
    LangEA -.-> Eastern
    LangPE -.-> Persian
    LangBU -.-> Burmese
    LangDE -.-> Devanagari

    Western --- NumeralClass
    Eastern --- NumeralClass
    Persian --- NumeralClass
    Burmese --- NumeralClass
    Devanagari --- NumeralClass
    
    Western <--> GoWestern
    Eastern <--> GoEastern
    Persian <--> GoPersian
    Burmese <--> GoBurmese
    Devanagari <--> GoDevanagari
```
Sources: `[src/core/numeral.ts:72-119](), [pkg/core/numeral.go:11-19]()`

The `NumeralSystem` class in `src/core/numeral.ts` handles the mapping of digits by calculating character codes relative to the `digitZero` of each system `[src/core/numeral.ts:97-119]()`. It provides utility methods like `replaceWesternArabicDigitsToLocalizedDigits` `[src/core/numeral.ts:182-191]()` and `parseInt` `[src/core/numeral.ts:137-148]()` to bridge localized strings and standard numbers.

Sources: `[src/core/numeral.ts:72-119](), [src/core/numeral.ts:137-148](), [src/core/numeral.ts:182-191](), [pkg/core/numeral.go:11-19]()`

---

## Decimal Separators and Digit Grouping

The system provides granular control over numeric segmentation. These settings are typically derived from the user's locale but can be overridden in user preferences.

### Formatting Options

| Feature | Code Entity | Options |
| :--- | :--- | :--- |
| **Decimal Separator** | `DecimalSeparator` | `Dot (.)`, `Comma (,)` `[pkg/core/numeral.go:45-50]()` |
| **Grouping Symbol** | `DigitGroupingSymbol` | `Dot (.)`, `Comma (,)`, `Space ( )`, `Apostrophe (')` `[pkg/core/numeral.go:72-79]()` |
| **Grouping Type** | `DigitGroupingType` | `None`, `ThousandsSeparator`, `IndianNumberGrouping` `[pkg/core/numeral.go:105-111]()` |

### Locale-Specific Defaults

Localization files or user settings specify preferred decimal separators and grouping styles to accommodate different international conventions.

Formatting parameters are encapsulated in the `NumberFormatOptions` interface, which includes numeral system, digit grouping type, digit grouping symbol, decimal separator, and precision count `[src/core/numeral.ts:40-47]()`.

Sources: `[src/core/numeral.ts:40-47](), [pkg/core/numeral.go:41-111]()`

---

## Currency Support and Formatting

ezBookkeeping supports over 140 officially recognized ISO 4217 currencies, each with specific codes, symbols, fraction digits, and unit names.

### Currency Validation Mapping

The system references backend validation maps and frontend constants to ensure accepted ISO codes are validated correctly during API operations and displayed properly in user interfaces.

Title: "Currency Validation Entity Mapping"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        USD[""US Dollar (USD)""]
        EUR[""Euro (EUR)""]
        CNY[""Yuan Renminbi (CNY)""]
    end

    subgraph "Frontend_Constants_SrcConstsCurrency"
        AllCurrencies[""ALL_CURRENCIES Record<string, CurrencyInfo>""]
    end

    subgraph "Backend_Validators_PkgValidators"
        ValCurrency[""ValidCurrency Validator""]
        AllCurrencyMap[""AllCurrencyNames map[string]bool""]
    end

    USD -.-> AllCurrencies
    EUR -.-> AllCurrencies
    CNY -.-> AllCurrencies

    AllCurrencies --- ValCurrency
    AllCurrencyMap --- ValCurrency
```
Sources: `[src/consts/currency.ts:5-293](), [pkg/validators/currency.go:11-186]()`

### Currency Display Configuration

Currency metadata including fractional digit counts, symbols, and unit names are defined statically in the frontend constants file `src/consts/currency.ts`. This file contains the detailed `ALL_CURRENCIES` data structure with entries for every supported currency `[src/consts/currency.ts:5-293]()`. Additionally, `src/core/currency.ts` defines layout types like `CurrencyDisplayType`, `CurrencyDisplaySymbol`, and `CurrencyDisplayLocation` `[src/core/currency.ts:18-52]()`.

Frontend UI components utilize this information to properly format monetary values, including currency symbols (normal/plural), fractional digit display, and unit text.

Sources: `[src/consts/currency.ts:5-293](), [src/core/currency.ts:18-52]()`

---

## Technical Implementation and Data Flow

The formatting logic is shared across the application via core library functions and specialized UI components.

### Frontend BigDecimal and Formatting Utilities

The frontend uses `DecimalJSBigDecimal` implementation of the `BigDecimal` interface wrapping the `decimal.js` library, defined in `src/lib/numeral.ts` `[src/lib/numeral.ts:1-50]()`. This type is used to maintain high precision for monetary and numerical computations.

Number formatting is performed with respect to the numeral system by methods in `NumeralSystem` `[src/core/numeral.ts:72-191]()`. These methods include:

- `formatNumber(value: number): string` — formats a number using the associated numeral system.
- `formatBigDecimal(value: BigDecimal): string` — formats big decimal numbers.
- `replaceWesternArabicDigitsToLocalizedDigits(value: string): string` — translates standard western Arabic digits to localized digits in other numeral systems.

Formatting respects options encapsulated in the `NumberFormatOptions` interface `[src/core/numeral.ts:40-47]()` with fields like `numeralSystem`, `digitGrouping`, `decimalSeparator`, etc.

Sources: `[src/core/numeral.ts:40-47](), [src/core/numeral.ts:72-191](), [src/lib/numeral.ts:1-50]()`

---

### Formatting Data Flow

Title: "Formatting Data Flow"
```mermaid
graph TD
    subgraph "Data_Entities"
        NFO[""NumberFormatOptions (numeralSystem, digitGrouping, decimalSeparator, etc.)""]
    end

    subgraph "Formatting_Logic_SrcLibNumeral"
        BD[""DecimalJSBigDecimal (BigDecimal)""]
    end

    subgraph "Core_Numeral_SrcCoreNumeral"
        NS[""NumeralSystem.formatNumber(value)""]
        RD[""replaceWesternArabicDigitsToLocalizedDigits(value)""]
    end

    NFO --> BD
    BD --> NS
    NS --> RD
```
Sources: `[src/core/numeral.ts:40-47](), [src/lib/numeral.ts:1-50](), [src/core/numeral.ts:72-191]()`

---

### Usage in UI Components

Components such as `AccountBalanceTrendsChart.vue` (desktop) and `AccountBalanceTrendsBarChart.vue` (mobile) integrate localized number and currency formatting for display of account balances, charts, tooltips, and lists.

- Methods like `formatAmountToLocalizedNumeralsWithCurrency` from the i18n composable are used to produce localized strings with currency symbols properly placed.
- The charts visualize high-precision decimal values converted through the numeral system logic `[src/components/desktop/AccountBalanceTrendsChart.vue:67-68](), [src/components/mobile/AccountBalanceTrendsBarChart.vue:84]()`.

Sources: `[src/components/desktop/AccountBalanceTrendsChart.vue:67-68](), [src/components/mobile/AccountBalanceTrendsBarChart.vue:84](), [src/lib/numeral.ts:1-50](), [src/core/numeral.ts:40-191](), [pkg/core/numeral.go:7-111]()`

---

## Summary of Key Classes and Interfaces

| Name | Location | Responsibility |
| :--- | :--- | :--- |
| `NumeralSystem` | `src/core/numeral.ts` | Manages numeral systems and converts digit strings between systems |
| `NumberFormatOptions` | `src/core/numeral.ts` | Interface describing formatting options including numeral system, digit grouping, and decimal separator |
| `BigDecimal` | `src/core/numeral.ts` + `src/lib/numeral.ts` | Interface and implementation for precision decimal arithmetic (wraps decimal.js) |
| `ALL_CURRENCIES` | `src/consts/currency.ts` | Frontend constants for currency metadata (symbols, fraction digits, units) |
| `CurrencyDisplayType` | `src/core/currency.ts` | Controls currency display layout (symbol, code, unit, name placement relative to amount) |
| `AllCurrencyNames` | `pkg/validators/currency.go` | Backend validation map for ISO 4217 currencies |

Sources: `[src/core/numeral.ts:3-191](), [src/lib/numeral.ts:1-50](), [src/consts/currency.ts:5-293](), [src/core/currency.ts:36-89](), [pkg/validators/currency.go:11-172]()`

---

# Page: Locale-Specific Defaults and Preferences

# Locale-Specific Defaults and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/locales/de.json](src/locales/de.json)
- [src/locales/en.json](src/locales/en.json)
- [src/locales/es.json](src/locales/es.json)
- [src/locales/fr.json](src/locales/fr.json)
- [src/locales/it.json](src/locales/it.json)
- [src/locales/ja.json](src/locales/ja.json)
- [src/locales/pt_BR.json](src/locales/pt_BR.json)
- [src/locales/ru.json](src/locales/ru.json)
- [src/locales/th.json](src/locales/th.json)
- [src/locales/uk.json](src/locales/uk.json)
- [src/locales/vi.json](src/locales/vi.json)
- [src/locales/zh_Hans.json](src/locales/zh_Hans.json)
- [src/locales/zh_Hant.json](src/locales/zh_Hant.json)

</details>



This page documents the locale-specific default settings that ezBookkeeping provides for each supported language. These defaults ensure that new users automatically receive culturally appropriate settings for currency, date/time formats, first day of the week, number formatting, and display preferences based on their chosen language.

## Overview

Each locale file in ezBookkeeping contains a `default` section that defines preference values. These defaults serve as initial settings for new users and as fallback values when users haven't explicitly set a preference in their profile. The system implements a **two-tier preference hierarchy**: locale-specific defaults provide the baseline, which users can then override through their profile settings.

### Default Setting Categories

The locale defaults are organized into functional categories:

| Category | Purpose |
|----------|---------|
| **Currency** | Default currency code for transactions (e.g., USD, CNY, EUR) |
| **Calendar & Week** | First day of week, calendar type, and fiscal year format |
| **Date/Time Formats** | Preferred long/short date and time format strings |
| **Number Formatting** | Numeral system, decimal separator, and digit grouping symbols |
| **Display Types** | Currency symbol placement (before or after amount) |

Sources: [src/locales/en.json:32-47]()

## Locale Default Settings

### Complete Default Settings List

Each locale file (e.g., `en.json`, `zh_Hans.json`, `es.json`) defines these settings in the `default` block.

```json
"default": {
    "currency": "USD",
    "firstDayOfWeek": "Sunday",
    "fiscalYearFormat": "EndYYYY",
    "calendarDisplayType": "Gregorian",
    "dateDisplayType": "Gregorian",
    "longDateFormat": "MonthDayYear",
    "shortDateFormat": "MonthDayYear",
    "longTimeFormat": "HourMinuteSecondMeridiemIndicator",
    "shortTimeFormat": "HourMinuteMeridiemIndicator",
    "numeralSystem": "WesternArabicNumerals",
    "decimalSeparator": "Dot",
    "digitGroupingSymbol": "Comma",
    "digitGrouping": "ThousandsSeparator",
    "currencyDisplayType": "SymbolBeforeAmount"
}
```

Sources: [src/locales/en.json:32-47](), [src/locales/zh_Hans.json:32-47](), [src/locales/es.json:32-47]()

### Default Values Across Major Locales

The following table shows how defaults vary across different locales to match regional standards:

| Setting | en (English) | zh_Hans (Chinese) | es (Spanish) | ja (Japanese) | de (German) | ru (Russian) | vi (Vietnamese) | zh_Hant (Traditional) | uk (Ukrainian) | pt_BR (Portuguese) | it (Italian) | th (Thai) |
|---------|--------------|-------------------|--------------|---------------|-------------|--------------|-----------------|-----------------------|----------------|--------------------|--------------|-----------|
| **currency** | USD | CNY | EUR | JPY | EUR | RUB | VND | TWD | UAH | BRL | EUR | THB |
| **firstDayOfWeek** | Sunday | Monday | Monday | Sunday | Monday | Monday | Monday | Sunday | Monday | Sunday | Monday | Sunday |
| **longDateFormat** | MonthDayYear | YearMonthDay | DayMonthYear | YearMonthDay | DayMonthYear | DayMonthYear | DayMonthYear | YearMonthDay | DayMonthYear | DayMonthYear | DayMonthYear | DayMonthYear |
| **decimalSeparator** | Dot | Dot | Comma | Dot | Comma | Comma | Comma | Dot | Comma | Comma | Comma | Dot |
| **digitGroupingSymbol** | Comma | Comma | Dot | Comma | Dot | Space | Dot | Comma | Space | Dot | Dot | Comma |
| **currencyDisplayType** | SymbolBeforeAmount | SymbolBeforeAmount | SymbolAfterAmount | SymbolBeforeAmount | SymbolAfterAmount | SymbolAfterAmount | SymbolAfterAmount | SymbolBeforeAmount | SymbolAfterAmount | SymbolBeforeAmount | SymbolAfterAmount | SymbolBeforeAmountWithoutSpace |

Sources: [src/locales/en.json:32-47](), [src/locales/zh_Hans.json:32-47](), [src/locales/es.json:32-47](), [src/locales/ja.json:32-47](), [src/locales/de.json:32-47](), [src/locales/ru.json:32-47](), [src/locales/vi.json:32-47](), [src/locales/zh_Hant.json:32-47](), [src/locales/uk.json:32-47](), [src/locales/pt_BR.json:32-47](), [src/locales/it.json:32-47](), [src/locales/th.json:32-47]()

Sources: [src/locales/en.json:32-47](), [src/locales/zh_Hans.json:32-47]()

## Implementation Architecture

### Settings Flow from Locale to UI

The following diagram bridges the Natural Language Space (User Preferences) to the Code Entity Space (Stores and Models).

Title: "Locale Defaults Integration Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLS1["UserLanguageSelection"]
        NLS2["CulturalPreferences"]
    end

    subgraph "Code_Entity_Space"
        LOC["src/locales/*.json"]
        S_STORE["useSettingsStore src/stores/setting.ts"]
        U_STORE["useUserStore src/stores/user.ts"]
        I18N["vue-i18n instance"]
        
        LOC -- "Loaded via" --> I18N
        I18N -- "Provides fallback to" --> S_STORE
        S_STORE -- "Supplies defaults for" --> U_STORE
        U_STORE -- "Applied in" --> UI["Frontend Components"]
    end

    NLS1 --> LOC
    NLS2 --> LOC
```

Sources: [src/locales/en.json:32-47](), [src/locales/zh_Hans.json:32-47](), [src/locales/index.ts:24-31]()

### Fallback Mechanism

The system uses a tiered approach to resolve settings. If a user has not explicitly configured a preference in their profile, the application falls back to the default defined for their current active language (`ALL_LANGUAGES` defined in [src/locales/index.ts:42-199]()).

**Key Logic in Resolution:**

1.  **Locale Selection**: The current language key is determined by the application's global state or browser detection (`DEFAULT_LANGUAGE` in [src/locales/index.ts:39]()).
2.  **Date/Time Format Resolution**: Formatting functions utilize the user profile state. If a specific `longDateFormat` is not set, the locale's `default` string is used as the key.
3.  **Format Lookup**: For example, if `default.longDateFormat` is `YearMonthDay` [src/locales/zh_Hans.json:37](), the system looks up `format.longDate.YearMonthDay` to get the actual token string `YYYY年M月D日` [src/locales/zh_Hans.json:50]().

Sources: [src/locales/zh_Hans.json:37-50](), [src/locales/en.json:37-50](), [src/locales/ja.json:37-50](), [src/locales/index.ts:39-42]()

### Data Models for Preferences

The resolution of localized content involves mapping language tags to specific language information structures as defined by `LanguageInfo` and related interfaces [src/locales/index.ts:24-37]().

Title: "Language Metadata Model"
```mermaid
classDiagram
    class "LocaleDefaultSettings" {
        +string currency
        +string firstDayOfWeek
        +string fiscalYearFormat
        +string calendarDisplayType
        +string dateDisplayType
        +string longDateFormat
        +string shortDateFormat
        +string longTimeFormat
        +string shortTimeFormat
        +string numeralSystem
        +string decimalSeparator
        +string digitGroupingSymbol
        +string digitGrouping
        +string currencyDisplayType
    }
    
    class "LanguageInfo" {
        +string name
        +string displayName
        +string alternativeLanguageTag
        +string[] aliases
        +object content
    }

    "LanguageInfo" -- "LocaleDefaultSettings" : "defines in content.default"
```

Sources: [src/locales/en.json:32-47](), [src/locales/zh_Hans.json:32-47](), [src/locales/index.ts:24-31]()

## Formatting and Display Logic

### Date and Time Patterns

The `format` section in each locale file defines the actual tokens used for rendering. The `default` section points to which pattern should be used by default.

*   **zh_Hans**: `default.longDateFormat` is `YearMonthDay` [src/locales/zh_Hans.json:37](), mapping to `YYYY年M月D日` [src/locales/zh_Hans.json:50]().
*   **en**: `default.longDateFormat` is `MonthDayYear` [src/locales/en.json:38](), mapping to `MMMM D, YYYY` [src/locales/en.json:51]().
*   **ja**: `default.longDateFormat` is `YearMonthDay` [src/locales/ja.json:38](), mapping to `YYYY年M月D日` [src/locales/ja.json:50]().
*   **es**: `default.longDateFormat` is `DayMonthYear` [src/locales/es.json:38](), mapping to `D de MMMM de YYYY` [src/locales/es.json:52]().

Sources: [src/locales/zh_Hans.json:37-50](), [src/locales/en.json:38-51](), [src/locales/ja.json:38-50](), [src/locales/es.json:38-52]()

### Number and Currency Symbols

The application consumes these defaults to handle:
-   **Decimal Separators**: `Dot` (.) vs `Comma` (,) [src/locales/en.json:43](), [src/locales/es.json:43]().
-   **Digit Grouping Symbols**: `Comma` (,) vs `Dot` (.) vs `Space` ( ) [src/locales/en.json:44](), [src/locales/ru.json:44]().
-   **Currency Placement**: `SymbolBeforeAmount` vs `SymbolAfterAmount` vs `SymbolBeforeAmountWithoutSpace` [src/locales/en.json:46](), [src/locales/es.json:46](), [src/locales/th.json:46]().

Sources: [src/locales/en.json:43-46](), [src/locales/es.json:43-46](), [src/locales/ru.json:44](), [src/locales/pt_BR.json:43-44](), [src/locales/th.json:43-46]()

## Special Cases and Considerations

### Calendar Systems
Some locales default to specific calendar display types. 
- `zh_Hans` and `zh_Hant` default to `GregorianWithChinese`, enabling the display of the lunar calendar alongside standard Gregorian dates [src/locales/zh_Hans.json:36](), [src/locales/zh_Hant.json:36]().
- Thai (`th`) defaults to `Buddhist` calendar representation [src/locales/th.json:36]().
- Vietnamese (`vi`), Russian (`ru`), and Spanish (`es`) default to `Gregorian` [src/locales/vi.json:36](), [src/locales/ru.json:36](), [src/locales/es.json:36]().

Sources: [src/locales/zh_Hans.json:36](), [src/locales/zh_Hant.json:36](), [src/locales/th.json:36](), [src/locales/vi.json:36](), [src/locales/ru.json:36](), [src/locales/es.json:36]()

### Fiscal Year Formats
The `fiscalYearFormat` default is typically `EndYYYY` (e.g., "FY 2023") [src/locales/en.json:35](). Patterns are localized in the `format.fiscalYear` section [src/locales/en.json:107-113]().

Sources: [src/locales/en.json:35](), [src/locales/en.json:107-113]()

### Digit Grouping Symbols
-   **Space**: Used in Russian (`ru`) [src/locales/ru.json:44]() and Ukrainian (`uk`) [src/locales/uk.json:44]() to separate thousands.
-   **Dot**: Used in Spanish (`es`), German (`de`), Italian (`it`), Vietnamese (`vi`), and Portuguese (`pt_BR`) as the grouping symbol [src/locales/es.json:44](), [src/locales/de.json:44](), [src/locales/it.json:44](), [src/locales/vi.json:44](), [src/locales/pt_BR.json:44]().
-   **Comma**: Standard in English (`en`), Chinese (`zh_Hans`), Japanese (`ja`), Thai (`th`), and Dutch (`nl`) [src/locales/en.json:44](), [src/locales/zh_Hans.json:44](), [src/locales/ja.json:44](), [src/locales/th.json:44]().

Sources: [src/locales/en.json:32-47](), [src/locales/zh_Hans.json:32-47](), [src/locales/ru.json:44](), [src/locales/uk.json:44](), [src/locales/pt_BR.json:43-44](), [src/locales/it.json:43-44](), [src/locales/vi.json:44](), [src/locales/th.json:43-44]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/desktop/ColorSelect.vue](src/components/desktop/ColorSelect.vue)
- [src/components/desktop/IconSelect.vue](src/components/desktop/IconSelect.vue)
- [src/components/mobile/ColorSelectionSheet.vue](src/components/mobile/ColorSelectionSheet.vue)
- [src/components/mobile/IconSelectionSheet.vue](src/components/mobile/IconSelectionSheet.vue)
- [src/components/mobile/ListItemSelectionSheet.vue](src/components/mobile/ListItemSelectionSheet.vue)
- [src/components/mobile/TransactionTagSelectionSheet.vue](src/components/mobile/TransactionTagSelectionSheet.vue)
- [src/components/mobile/TreeViewSelectionSheet.vue](src/components/mobile/TreeViewSelectionSheet.vue)
- [src/components/mobile/TwoColumnListItemSelectionSheet.vue](src/components/mobile/TwoColumnListItemSelectionSheet.vue)
- [src/lib/common.ts](src/lib/common.ts)
- [src/lib/ui/mobile.ts](src/lib/ui/mobile.ts)
- [src/lib/webauthn.ts](src/lib/webauthn.ts)

</details>



This page provides an overview of the cross-platform UI strategy in ezBookkeeping, covering the desktop and mobile stacks, the shared pattern architecture that decouples business logic from rendering, and key selection and input components. 

ezBookkeeping implements a dual-UI architecture where a single codebase provides tailored experiences for desktop browsers and mobile devices. Business logic, data models, internationalization, and Pinia stores are shared across platforms, while the visual presentation layer uses **Vuetify** for desktop and **Framework7** for mobile.

For detailed technical documentation on each subsystem, see the respective child pages:
- [Desktop UI with Vuetify](#6.1) — Document the desktop UI implementation using Vuetify components, Material Design patterns, and SCSS overrides
- [Mobile UI with Framework7](#6.2) — Document the mobile UI implementation using Framework7 components, sheets/popups, font-size themes, and native iOS/Android patterns
- [Shared Component Patterns](#6.3) — Explain the composable pattern for sharing business logic between desktop and mobile UIs, plus shared common components (`MapView`, `ItemIcon`)
- [DateTime Selection Components](#6.4) — Document the date/time picker components with support for various calendar types and timezones
- [Specialized Input Components](#6.5) — Explain specialized inputs including `AmountInput` (desktop) and `NumberPadSheet` (mobile) with formula/evaluator support, and number inputs

---

## Dual UI Strategy & Architecture Overview

The application organizes its presentation layer into two distinct folders under `src/views/` and `src/components/`: `desktop/` and `mobile/`. Common business logic and data manipulation functions reside in composables and base modules (such as `src/components/base/`), allowing both Vuetify and Framework7 components to bind against identical data flows and validation rules.

### Component Architecture Overview

The following diagram illustrates how platform-specific views and selection wrappers consume shared base logic and utility functions, bridging natural language concepts to code entities.

```mermaid
graph TD
    subgraph Desktop_Layer_Vuetify
        D_2COL["TwoColumnSelect.vue"]
        D_ICON["ItemIcon.vue"]
        D_COLOR_SELECT["ColorSelect.vue"]
        D_ICON_SELECT["IconSelect.vue"]
    end

    subgraph Mobile_Layer_Framework7
        M_MAP_SHEET["MapSheet.vue"]
        M_LIST_POPUP["ListItemSelectionPopup.vue"]
        M_ICON["ItemIcon.vue"]
        M_UTIL["lib/ui/mobile.ts"]
        M_COLOR_SHEET["ColorSelectionSheet.vue"]
        M_ICON_SHEET["IconSelectionSheet.vue"]
        M_LIST_SHEET["ListItemSelectionSheet.vue"]
        M_2COL_SHEET["TwoColumnListItemSelectionSheet.vue"]
        M_TREEVIEW_SHEET["TreeViewSelectionSheet.vue"]
        M_TAG_SHEET["TransactionTagSelectionSheet.vue"]
    end

    subgraph Shared_Component_Files
        MAP_VIEW["MapView.vue"]
    end

    M_MAP_SHEET --> MAP_VIEW
    D_ICON --> ITEM_ICON_BASE["ItemIconBase.ts"]
    M_ICON --> ITEM_ICON_BASE
    D_COLOR_SELECT --> LIB_COLOR["lib/color.ts"]
    M_COLOR_SHEET --> LIB_COLOR
    D_ICON_SELECT --> LIB_ICON["lib/icon.ts"]
    M_ICON_SHEET --> LIB_ICON
    M_LIST_SHEET --> LIB_ICON
    M_2COL_SHEET --> LIB_ICON
    M_TREEVIEW_SHEET --> LIB_ICON
    M_TAG_SHEET --> TRANSACTION_TAG_SELECTION_BASE["TransactionTagSelectionBase.ts"]
    M_2COL_SHEET --> TWO_COLUMN_LIST_ITEM_SELECTION_BASE["TwoColumnListItemSelectionBase.ts"]
    M_TREEVIEW_SHEET --> TWO_LEVEL_ITEM_SELECTION_BASE["TwoLevelItemSelectionBase.ts"]
    M_UTIL --> LIB_COMMON["lib/common.ts"]
    M_COLOR_SHEET --> LIB_COMMON
    M_ICON_SHEET --> LIB_COMMON
    D_COLOR_SELECT --> LIB_COMMON
    D_ICON_SELECT --> LIB_COMMON
```

Sources: [src/components/mobile/MapSheet.vue:1-36](), [src/components/common/MapView.vue:1-27](), [src/components/desktop/ItemIcon.vue:1-53](), [src/components/mobile/ItemIcon.vue:1-30](), [src/components/desktop/ColorSelect.vue:1-13](), [src/components/mobile/ColorSelectionSheet.vue:1-14](), [src/lib/color.ts](), [src/components/desktop/IconSelect.vue:1-13](), [src/components/mobile/IconSelectionSheet.vue:1-13](), [src/lib/icon.ts](), [src/components/mobile/ListItemSelectionSheet.vue:1-10](), [src/components/mobile/TwoColumnListItemSelectionSheet.vue:1-17](), [src/components/mobile/TreeViewSelectionSheet.vue:1-17](), [src/components/mobile/TransactionTagSelectionSheet.vue:1-24](), [src/components/base/TransactionTagSelectionBase.ts](), [src/components/base/TwoColumnListItemSelectionBase.ts](), [src/components/base/TwoLevelItemSelectionBase.ts](), [src/lib/ui/mobile.ts:1-52](), [src/lib/common.ts:1-50]()

---

## Desktop UI with Vuetify

The desktop UI leverages **Vuetify 3** to provide a dense, information-rich interface optimized for mouse and keyboard usage across wide viewports. It implements Material Design guidelines, custom SCSS overrides, and rich table layouts for multi-record management. Components like `ColorSelect.vue` [src/components/desktop/ColorSelect.vue:1-13]() and `IconSelect.vue` [src/components/desktop/IconSelect.vue:1-13]() demonstrate the use of Vuetify's `v-select` component to create custom dropdowns for color and icon selection. These components manage their own internal state for tabs and selected items, and use `scrollToSelectedItem` [src/lib/ui/common.ts]() to ensure the selected item is visible when the menu opens.

For detailed technical documentation, custom theme adjustments, and SCSS configurations, see [Desktop UI with Vuetify](#6.1).

Sources: [src/components/desktop/ItemIcon.vue:1-53](), [src/components/desktop/ColorSelect.vue:1-13](), [src/components/desktop/IconSelect.vue:1-13](), [src/lib/ui/common.ts]()

---

## Mobile UI with Framework7

The mobile UI utilizes **Framework7** to deliver native-feeling touch interactions, supporting iOS and Material Design themes, dynamic font-size scaling, and swipe-to-close sheets/popups. Common mobile patterns include bottom action sheets (`f7-sheet`) for pickers and full-screen views for complex filtering. Examples include `ColorSelectionSheet.vue` [src/components/mobile/ColorSelectionSheet.vue:1-14]() for color picking, `IconSelectionSheet.vue` [src/components/mobile/IconSelectionSheet.vue:1-13]() for icon selection, and `TransactionTagSelectionSheet.vue` [src/components/mobile/TransactionTagSelectionSheet.vue:1-24]() for managing transaction tags. These components structure their layouts using `f7-sheet` [src/components/mobile/ColorSelectionSheet.vue:2-4]() and `f7-toolbar` [src/components/mobile/ColorSelectionSheet.vue:5-14](), alongside `f7-searchbar` [src/components/mobile/TransactionTagSelectionSheet.vue:10-17]() for filtering. The `lib/ui/mobile.ts` [src/lib/ui/mobile.ts:1-52]() module provides functions for loading indicators (`showLoading`, `hideLoading` [src/lib/ui/mobile.ts:31-52]()), popovers, and font scaling (`setAppFontSize` [src/lib/ui/mobile.ts:109-122]()).

For details on mobile component design, touch handlers, and font scaling, see [Mobile UI with Framework7](#6.2).

Sources: [src/components/mobile/MapSheet.vue:1-36](), [src/components/mobile/ColorSelectionSheet.vue:1-14](), [src/components/mobile/IconSelectionSheet.vue:1-13](), [src/components/mobile/TransactionTagSelectionSheet.vue:1-24](), [src/lib/ui/mobile.ts:1-122]()

---

## Shared Component Patterns

To eliminate duplication, cross-cutting features and UI state coordination are abstracted into composables and base classes located under `src/components/base/`. Components such as `MapView` and `ItemIcon` provide universal rendering for geographic locations and entity icons across both platforms. Composables like `useTwoColumnListItemSelectionBase` [src/components/base/TwoColumnListItemSelectionBase.ts]() and `useTwoLevelItemSelectionBase` [src/components/base/TwoLevelItemSelectionBase.ts]() are used by mobile components like `TwoColumnListItemSelectionSheet.vue` [src/components/mobile/TwoColumnListItemSelectionSheet.vue:99-108]() and `TreeViewSelectionSheet.vue` [src/components/mobile/TreeViewSelectionSheet.vue:78-85]() to share filtering and selection logic. Utility functions in `src/lib/common.ts` [src/lib/common.ts:1-50]() such as `arrayContainsFieldValue` are also widely used across both platforms to check for item existence in arrays.

For an in-depth explanation of the composable architecture and shared element bindings, see [Shared Component Patterns](#6.3).

### UI Data Flow & Code Entity Mapping

The following diagram maps the relationship between shared components, composables, and platform-specific UI consumers in code entity space.

```mermaid
graph LR
    subgraph Code_Entity_Space
        MAP_VIEW["MapView.vue (src/components/common/MapView.vue)"]
        ITEM_ICON_BASE["useItemIconBase (src/components/base/ItemIconBase.ts)"]
        I18N_HELP["useI18n (src/locales/helpers.ts)"]
        TWO_COL_BASE["useTwoColumnListItemSelectionBase (src/components/base/TwoColumnListItemSelectionBase.ts)"]
        TWO_LEVEL_BASE["useTwoLevelItemSelectionBase (src/components/base/TwoLevelItemSelectionBase.ts)"]
        TAG_SELECTION_BASE["useTransactionTagSelectionBase (src/components/base/TransactionTagSelectionBase.ts)"]
        LIB_COMMON["lib/common.ts"]
        LIB_ICON["lib/icon.ts"]
        LIB_COLOR["lib/color.ts"]
    end

    subgraph Desktop_UI
        D_ICON["ItemIcon.vue (src/components/desktop/ItemIcon.vue)"]
        D_COLOR_SELECT["ColorSelect.vue (src/components/desktop/ColorSelect.vue)"]
        D_ICON_SELECT["IconSelect.vue (src/components/desktop/IconSelect.vue)"]
    end

    subgraph Mobile_UI
        M_MAP_SHEET["MapSheet.vue (src/components/mobile/MapSheet.vue)"]
        M_ICON["ItemIcon.vue (src/components/mobile/ItemIcon.vue)"]
        M_COLOR_SHEET["ColorSelectionSheet.vue (src/components/mobile/ColorSelectionSheet.vue)"]
        M_ICON_SHEET["IconSelectionSheet.vue (src/components/mobile/IconSelectionSheet.vue)"]
        M_2COL_SHEET["TwoColumnListItemSelectionSheet.vue (src/components/mobile/TwoColumnListItemSelectionSheet.vue)"]
        M_TREEVIEW_SHEET["TreeViewSelectionSheet.vue (src/components/mobile/TreeViewSelectionSheet.vue)"]
        M_TAG_SHEET["TransactionTagSelectionSheet.vue (src/components/mobile/TransactionTagSelectionSheet.vue)"]
    end

    MAP_VIEW --> M_MAP_SHEET
    ITEM_ICON_BASE --> D_ICON
    ITEM_ICON_BASE --> M_ICON
    I18N_HELP --> MAP_VIEW
    TWO_COL_BASE --> M_2COL_SHEET
    TWO_LEVEL_BASE --> M_TREEVIEW_SHEET
    TAG_SELECTION_BASE --> M_TAG_SHEET
    LIB_COMMON --> D_COLOR_SELECT
    LIB_COMMON --> D_ICON_SELECT
    LIB_COMMON --> M_COLOR_SHEET
    LIB_COMMON --> M_ICON_SHEET
    LIB_ICON --> D_ICON_SELECT
    LIB_ICON --> M_ICON_SHEET
    LIB_ICON --> M_2COL_SHEET
    LIB_ICON --> M_TREEVIEW_SHEET
    LIB_COLOR --> D_COLOR_SELECT
    LIB_COLOR --> M_COLOR_SHEET
```

Sources: [src/components/common/MapView.vue:1-27](), [src/components/mobile/MapSheet.vue:16-34](), [src/components/desktop/ItemIcon.vue:1-53](), [src/components/mobile/ItemIcon.vue:1-30](), [src/components/base/TwoColumnListItemSelectionBase.ts](), [src/components/mobile/TwoColumnListItemSelectionSheet.vue:99-108](), [src/components/base/TwoLevelItemSelectionBase.ts](), [src/components/mobile/TreeViewSelectionSheet.vue:78-85](), [src/components/base/TransactionTagSelectionBase.ts](), [src/components/mobile/TransactionTagSelectionSheet.vue:100-110](), [src/lib/common.ts:1-50](), [src/components/desktop/ColorSelect.vue:107-113](), [src/components/desktop/IconSelect.vue:130-137](), [src/components/mobile/ColorSelectionSheet.vue:89-95](), [src/components/mobile/IconSelectionSheet.vue:102-105](), [src/lib/icon.ts](), [src/components/desktop/IconSelect.vue:84-86](), [src/components/mobile/IconSelectionSheet.vue:61-63](), [src/components/mobile/TwoColumnListItemSelectionSheet.vue:33-36](), [src/components/mobile/TreeViewSelectionSheet.vue:29-32](), [src/lib/color.ts](), [src/components/desktop/ColorSelect.vue:65-67](), [src/components/mobile/ColorSelectionSheet.vue:44-46]()

---

## DateTime Selection Components

Date and time selection components handle complex scheduling requirements, supporting Gregorian, Buddhist, Chinese, and Persian calendars, fiscal year boundaries, and timezone offsets. 

For complete documentation on date/time pickers and calendar integrations, see [DateTime Selection Components](#6.4).

Sources: [src/components/base/DateTimeSelectionBase.ts]()

---

## Specialized Input Components

Specialized inputs handle domain-specific data entry, most notably monetary amounts and numerical values. This includes `AmountInput` on desktop and `NumberPadSheet` on mobile, both featuring formula evaluators, currency formatting, and rapid keypad interactions.

For details on expression evaluation, number padding, and specialized input behaviors, see [Specialized Input Components](#6.5).

Sources: [src/components/mobile/PinCodeInputSheet.vue:1-27](), [src/components/mobile/PasswordInputSheet.vue:1-36]()

---

# Page: Desktop UI with Vuetify

# Desktop UI with Vuetify

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/large_language_models.go](pkg/api/large_language_models.go)
- [pkg/models/large_language_model.go](pkg/models/large_language_model.go)
- [src/components/base/ScheduleFrequencySelectionBase.ts](src/components/base/ScheduleFrequencySelectionBase.ts)
- [src/components/desktop/ConfirmDialog.vue](src/components/desktop/ConfirmDialog.vue)
- [src/components/desktop/CustomChart.vue](src/components/desktop/CustomChart.vue)
- [src/components/desktop/MainPageLayout.vue](src/components/desktop/MainPageLayout.vue)
- [src/components/desktop/ScheduleFrequencySelect.vue](src/components/desktop/ScheduleFrequencySelect.vue)
- [src/components/desktop/SnackBar.vue](src/components/desktop/SnackBar.vue)
- [src/components/desktop/ToggleButton.vue](src/components/desktop/ToggleButton.vue)
- [src/components/desktop/TwoColumnSelect.vue](src/components/desktop/TwoColumnSelect.vue)
- [src/components/mobile/ScheduleFrequencySheet.vue](src/components/mobile/ScheduleFrequencySheet.vue)
- [src/lib/ui/desktop.ts](src/lib/ui/desktop.ts)
- [src/models/large_language_model.ts](src/models/large_language_model.ts)
- [src/styles/desktop/base/_global.scss](src/styles/desktop/base/_global.scss)
- [src/styles/desktop/components/_auth.scss](src/styles/desktop/components/_auth.scss)
- [src/styles/desktop/layout/_layout.scss](src/styles/desktop/layout/_layout.scss)
- [src/styles/desktop/override/_vuetify.scss](src/styles/desktop/override/_vuetify.scss)
- [src/styles/desktop/settings.scss](src/styles/desktop/settings.scss)
- [templates/prompt/insights_explorer_custom_chart.tmpl](templates/prompt/insights_explorer_custom_chart.tmpl)

</details>



This page documents the desktop UI implementation of ezBookkeeping using Vuetify 3 components, Material Design patterns, and SCSS overrides. It covers the application root structure, layout patterns, specialized components, shared composables, authentication views, AI-assisted chart generation, and global styling overrides.

## Application Root and Layout

### Root Component Structure

`src/DesktopApp.vue` serves as the entry point for the desktop web application. It initializes global environments, including theme detection, locale settings, and notification snackbars [src/DesktopApp.vue:1-146](). It hosts the main router view which delegates to layout wrappers and view components [src/DesktopApp.vue:3]().

**Diagram: Desktop Application Hierarchy**
```mermaid
graph TD
    RootApp["v-app DesktopApp.vue"] --> RootSnackBar["v-snackbar SnackBar.vue"]
    RootApp --> RouterView["router-view DesktopApp.vue"]
    RouterView --> MainLayout["MainLayout.vue src/views/desktop/MainLayout.vue"]
    RouterView --> MainPageLayout["MainPageLayout.vue src/components/desktop/MainPageLayout.vue"]
    MainPageLayout --> ViewComponents["Page Views HomePage, TransactionList, etc."]
```
Sources: [src/DesktopApp.vue:1-146](), [src/views/desktop/MainLayout.vue:1-191](), [src/components/desktop/MainPageLayout.vue:1-50]()

### Main Layout and Navigation

The authenticated desktop shell is organized through `MainLayout.vue` and `MainPageLayout.vue`. It employs a persistent vertical navigation drawer (`layout-vertical-nav`) combined with a top application toolbar (`layout-navbar`) [src/views/desktop/MainLayout.vue:2-113](), [src/styles/desktop/layout/_layout.scss:1-186]().

- **`layout-vertical-nav`**: Houses the application branding, logo, and vertical navigation list items with active state indicator lines [src/styles/desktop/layout/_layout.scss:16-159]().
- **`layout-navbar`**: Provides a blurred backdrop top navigation bar containing quick action buttons, top navigation shortcuts (Overview, Transaction Details, Statistics, Insights Explorer, Accounts), and user menu dropdowns [src/views/desktop/MainLayout.vue:20-110](), [src/styles/desktop/layout/_layout.scss:172-185]().
- **`layout-content-wrapper`**: Manages the main content area offsets based on sidebar presence [src/styles/desktop/layout/_layout.scss:8-14]().

Sources: [src/views/desktop/MainLayout.vue:1-191](), [src/components/desktop/MainPageLayout.vue:1-347](), [src/styles/desktop/layout/_layout.scss:1-237]()

## Implementation Patterns

### Specialized Desktop Components
Desktop views leverage high-density components optimized for mouse and keyboard workflows:
- **`ConfirmDialog.vue`**: A reusable modal dialog that exposes an asynchronous `.open()` method returning a `Promise` resolved upon confirmation or rejected upon cancellation [src/components/desktop/ConfirmDialog.vue:45-77]().
- **`SnackBar.vue`**: A feedback banner supporting auto-hide configurations, custom color variants, and error object parsing via `.showError()` [src/components/desktop/SnackBar.vue:1-68]().
- **`CustomChart.vue`**: An advanced analytics component featuring an integrated code editor (`code-editor`), an Apache ECharts instance (`v-chart`), and an isolated iframe sandbox for running custom JavaScript scripts [src/components/desktop/CustomChart.vue:33-69]().
- **`TwoColumnSelect.vue`**: A specialized multi-column selection component (such as for sub-categories or accounts) with keyboard navigation support [src/components/desktop/TwoColumnSelect.vue:2-87]().
- **`ScheduleFrequencySelect.vue`**: A frequency and schedule selection dropdown utilizing custom two-column list elements [src/components/desktop/ScheduleFrequencySelect.vue:2-47]().

Sources: [src/components/desktop/ConfirmDialog.vue:1-104](), [src/components/desktop/SnackBar.vue:1-68](), [src/components/desktop/CustomChart.vue:1-773](), [src/components/desktop/TwoColumnSelect.vue:1-366](), [src/components/desktop/ScheduleFrequencySelect.vue:1-282]()

### List Management and Keyboard Accessibility
Desktop data tables and list views utilize helper utilities defined in `src/lib/ui/desktop.ts`:
- **`focusTableScrollContainer`**: Intercepts click events on table containers to focus the underlying `v-table__wrapper` element if interactive elements are not clicked, enabling seamless keyboard scrolling [src/lib/ui/desktop.ts:85-123]().
- **`setChildInputFocus`**: Manages focus and text selection inside nested form fields [src/lib/ui/desktop.ts:59-73]().
- **`setTwoColumnItemFocusWhenKeydown`**: Handles arrow keys, tab, home, and end navigation across multi-column dropdown selectors [src/lib/ui/desktop.ts:125-203]().

Sources: [src/components/desktop/ConfirmDialog.vue:1-104](), [src/components/desktop/SnackBar.vue:1-68](), [src/components/desktop/CustomChart.vue:1-773](), [src/lib/ui/desktop.ts:1-203]()

### AI-Assisted Chart Generation Workflow

The `CustomChart.vue` component integrates with large language models to generate Apache ECharts configuration code from natural language prompts [src/components/desktop/CustomChart.vue:15-31]().

**Diagram: AI Chart Generation and Sandbox Execution**
```mermaid
graph TD
    UserPrompt["UserPromptInput CustomChart.vue"] --> CustomChartUI["CustomChart.vue"]
    CustomChartUI -->|"generateAICode()"| LLMAPI["LargeLanguageModelsApi pkg/api/large_language_models.go"]
    LLMAPI -->|"Executes template"| Template["SystemPromptTemplate insights_explorer_custom_chart.tmpl"]
    Template --> LLMService["LLMContainer pkg/llm/"]
    LLMService -->|"Returns JSON Response"| LLMAPI
    LLMAPI -->|"CodingAssistantResponse"| CustomChartUI
    CustomChartUI -->|"executeCustomScript()"| Sandbox["IframeSandbox CustomChart.vue"]
    Sandbox -->|"Renders Chart"| ECharts["VChartComponent CustomChart.vue"]
```
Sources: [src/components/desktop/CustomChart.vue:1-773](), [pkg/api/large_language_models.go:46-150](), [templates/prompt/insights_explorer_custom_chart.tmpl:1-65]()

## Theme and Global Styling

### Design Tokens and Vuetify Settings
Global design tokens, component densities, and sizing variables are configured in `src/styles/desktop/settings.scss` using Vuetify's `@forward` rule. Key settings include:
- Root border radius (`$border-radius-root: 6px`)
- Typography scaling (`title-medium`, `title-small`, `body-large`)
- Component density mappings for lists, inputs, and tables

Sources: [src/styles/desktop/settings.scss:1-85]()

### Component SCSS Overrides
Custom CSS and Vuetify component style overrides are maintained in `src/styles/desktop/override/_vuetify.scss`:
- **`v-tabs`**: Custom pill variants, vertical navigation tab heights (`38px`), and customized indicator management [src/styles/desktop/override/_vuetify.scss:6-58]().
- **`v-expansion-panels`**: Styled borders (`var(--ebk-radius-md)`), custom title backgrounds, and disabled states [src/styles/desktop/override/_vuetify.scss:64-104]().
- **`v-menu` / Overlays**: Enhanced box shadows (`0 4px 12px 0 ...`) and interior card padding [src/styles/desktop/override/_vuetify.scss:106-119]().
- **`v-table`**: Fixed row heights (`2.875rem`), striped row alternatives (`even-row`), and custom header background colors [src/styles/desktop/override/_vuetify.scss:153-195]().
- **`v-btn`**: Non-uppercase text transformations (`text-transform: none`) and loading indicator placement [src/styles/desktop/override/_vuetify.scss:197-233]().

Sources: [src/styles/desktop/override/_vuetify.scss:1-545]()

---

# Page: Mobile UI with Framework7

# Mobile UI with Framework7

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/desktop/ColorSelect.vue](src/components/desktop/ColorSelect.vue)
- [src/components/desktop/IconSelect.vue](src/components/desktop/IconSelect.vue)
- [src/components/mobile/ColorSelectionSheet.vue](src/components/mobile/ColorSelectionSheet.vue)
- [src/components/mobile/IconSelectionSheet.vue](src/components/mobile/IconSelectionSheet.vue)
- [src/components/mobile/ListItemSelectionSheet.vue](src/components/mobile/ListItemSelectionSheet.vue)
- [src/components/mobile/TransactionTagSelectionSheet.vue](src/components/mobile/TransactionTagSelectionSheet.vue)
- [src/components/mobile/TreeViewSelectionSheet.vue](src/components/mobile/TreeViewSelectionSheet.vue)
- [src/components/mobile/TwoColumnListItemSelectionSheet.vue](src/components/mobile/TwoColumnListItemSelectionSheet.vue)
- [src/lib/common.ts](src/lib/common.ts)
- [src/lib/ui/mobile.ts](src/lib/ui/mobile.ts)
- [src/lib/webauthn.ts](src/lib/webauthn.ts)
- [src/styles/desktop/_variable.scss](src/styles/desktop/_variable.scss)
- [src/styles/desktop/utilities/_helpers.scss](src/styles/desktop/utilities/_helpers.scss)
- [src/styles/mobile/override/_framework7.scss](src/styles/mobile/override/_framework7.scss)
- [src/views/base/settings/ChartColorSchemeSettingsPageBase.ts](src/views/base/settings/ChartColorSchemeSettingsPageBase.ts)
- [src/views/mobile/settings/ChartColorSchemeSettingsPage.vue](src/views/mobile/settings/ChartColorSchemeSettingsPage.vue)

</details>



This page documents the mobile user interface implementation of ezBookkeeping using Framework7, a framework for building iOS and Android-style mobile web applications. The mobile UI provides a native-like experience optimized for touch interactions and mobile devices.

For information about the desktop UI implementation, see [Desktop UI with Vuetify](6.1). For the shared business logic pattern between platforms, see [Shared Component Patterns](6.3).

---

## Framework7 Integration Architecture

The mobile UI is built on Framework7 v9 with Vue 3 integration, providing iOS and Android-style components with native-like navigation patterns, gestures, and animations.

### Application Bootstrap

The mobile application root component (`src/MobileApp.vue`) manages the application lifecycle and global Framework7 parameters. It initializes the framework with platform-specific routes defined in router configurations (`src/router/mobile.ts`).

Title: Mobile Application Bootstrap and Code Entities
```mermaid
graph TB
    MobileApp["src/MobileApp.vue"] -->|"app.use(pinia)"| Pinia["PiniaStore"]
    MobileApp --> F7Params["f7paramsConfiguration"]
    MobileApp --> F7App["F7AppComponent"]
    F7App --> F7View["F7ViewComponent"]
    F7Params --> Router["src/router/mobile.ts"]
    
    F7Params --> Theme["theme: 'ios'"]
    F7Params --> Colors["colors.primary: '#c67e48'"]
    F7Params --> DarkMode["darkMode: 'auto'|true|false"]
    F7Params --> Touch["touchConfig"]
    F7Params --> ServiceWorker["serviceWorkerConfig"]
    F7Params --> Modals["modalsConfig"]
    
    F7View --> Routes["PageRouteComponents"]
```
Sources: [src/lib/ui/mobile.ts:27-29]()

---

### Framework7 Configuration Object

The configuration object configures all Framework7 behavior. Notable configurations include forcing the `ios` theme for a consistent cross-platform look and enabling PWA service workers in production.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `name` | `'ezBookkeeping'` | Application name |
| `theme` | `'ios'` | Always iOS theme for consistency |
| `colors.primary` | `'#c67e48'` | Primary brand color |
| `darkMode` | Dynamic | Based on theme settings |
| `touch.disableContextMenu` | `true` | Prevent default context menu |
| `touch.tapHold` | `true` | Enable tap-and-hold gestures |
| `popup.swipeToClose` | `true` | Swipe gesture to close |

Sources: [src/lib/ui/mobile.ts:27-29]()

---

## Global Styling and Theme Management

The mobile UI uses a combination of Framework7's CSS and custom SCSS. The application root component dynamically updates theme meta tags based on dark mode states and active modal backdrops.

Title: Style and Theme Management Entity Mapping
```mermaid
graph LR
    MobileApp["src/MobileApp.vue"]
    EnvStore["environmentsStore"]
    MetaTag["HTMLMetaTag"]
    F7Event["f7.on('darkModeChange')"]
    
    F7Event -->|"updates"| EnvStore
    EnvStore -->|"triggers"| MobileApp
    MobileApp -->|"calls setThemeColorMeta()"| MetaTag
    
    Backdrop["onBackdropChanged"] -->|"updates meta"| MetaTag
```
Sources: [src/lib/ui/mobile.ts:27-29]()

Custom styles handle mobile-specific adjustments, including font size scaling and custom overrides:
- **Font Sizes**: Specific scaling definitions applied via `setAppFontSize` [src/lib/ui/mobile.ts:109-122]() which targets the `html` element with classes corresponding to `FontSize` values. The `getFontSizePreviewClassName` function [src/lib/ui/mobile.ts:124-134]() retrieves the appropriate CSS class for font size previews.
- **Framework7 Overrides**: The `src/styles/mobile/override/_framework7.scss` file [src/styles/mobile/override/_framework7.scss:1-473]() contains custom overrides for Framework7's default styles, addressing layout issues and applying ezBookkeeping's specific design language for navbars, searchbars, list dividers, and list item styling. For example, it adjusts `navbar-inner` padding for iOS [src/styles/mobile/override/_framework7.scss:2-5](), modifies `searchbar-icon` font size [src/styles/mobile/override/_framework7.scss:29-31](), and customizes `toolbar` padding [src/styles/mobile/override/_framework7.scss:37-39]().

Sources: [src/lib/ui/mobile.ts:109-122](), [src/lib/ui/mobile.ts:124-134](), [src/styles/mobile/override/_framework7.scss:1-473]()

---

## Mobile-Specific Input Components & Sheets

### Specialized Sheets (`f7-sheet`)

The application uses bottom sheets extensively for complex inputs and selections to maintain a native feel. These sheets utilize `swipe-to-close` and a `swipe-handler` for intuitive interaction.

Title: Mobile Specialized Sheet Component Architecture
```mermaid
graph TD
    Sheet["Framework7SheetComponent"]
    Toolbar["f7-toolbar"]
    Content["f7-page-content"]
    
    Sheet --> Toolbar
    Sheet --> Content
    
    TagSheet["src/components/mobile/TransactionTagSelectionSheet.vue"] --> Sheet
    TwoColSheet["src/components/mobile/TwoColumnListItemSelectionSheet.vue"] --> Sheet
    ColorSheet["src/components/mobile/ColorSelectionSheet.vue"] --> Sheet
    TreeSheet["src/components/mobile/TreeViewSelectionSheet.vue"] --> Sheet
    IconSheet["src/components/mobile/IconSelectionSheet.vue"] --> Sheet
    ListItemSheet["src/components/mobile/ListItemSelectionSheet.vue"] --> Sheet
```
Sources: [src/components/mobile/TransactionTagSelectionSheet.vue:2-96](), [src/components/mobile/TwoColumnListItemSelectionSheet.vue:2-72](), [src/components/mobile/ColorSelectionSheet.vue:2-35](), [src/components/mobile/TreeViewSelectionSheet.vue:2-49](), [src/components/mobile/IconSelectionSheet.vue:2-48](), [src/components/mobile/ListItemSelectionSheet.vue:2-33]()

| Component | Implementation Detail |
|---------------|-----------------------|
| `TransactionTagSelectionSheet` | Manages tag selection with filtering and the ability to add new tags inline [src/components/mobile/TransactionTagSelectionSheet.vue:2-24](). Uses `f7-searchbar` for filtering [src/components/mobile/TransactionTagSelectionSheet.vue:10-17]() and `f7-list-item` with checkboxes for selection [src/components/mobile/TransactionTagSelectionSheet.vue:71-92](). |
| `TwoColumnListItemSelectionSheet` | Provides a dual-column layout for hierarchical selection (e.g., Accounts by Category) [src/components/mobile/TwoColumnListItemSelectionSheet.vue:19-70](). Uses `f7-list` for both primary and secondary item display [src/components/mobile/TwoColumnListItemSelectionSheet.vue:22-43](), [src/components/mobile/TwoColumnListItemSelectionSheet.vue:48-66](). |
| `ColorSelectionSheet` | Offers a color palette for customizing categories or accounts [src/components/mobile/ColorSelectionSheet.vue:2-4](). Includes tabs for "System Colors" and "Custom Color" [src/components/mobile/ColorSelectionSheet.vue:10-13]() and integrates `createInlineColorPicker` [src/lib/ui/mobile.ts:76-90]() for custom color selection [src/components/mobile/ColorSelectionSheet.vue:103-110](). The `customSheetHeight` reactive variable [src/components/mobile/ColorSelectionSheet.vue:70-70]() dynamically adjusts the sheet height for the custom color picker. |
| `TreeViewSelectionSheet` | Displays hierarchical data structures (like categories) for selection [src/components/mobile/TreeViewSelectionSheet.vue:2-4](). Leverages `f7-treeview` and `f7-treeview-item` for nested lists [src/components/mobile/TreeViewSelectionSheet.vue:22-46](). |
| `IconSelectionSheet` | Allows users to select icons from the application's icon set [src/components/mobile/IconSelectionSheet.vue:2-4](). Supports both system and user-custom icons via tabs [src/components/mobile/IconSelectionSheet.vue:9-12]() and uses `ItemIcon` for display [src/components/mobile/IconSelectionSheet.vue:21-26](), [src/components/mobile/IconSelectionSheet.vue:34-39](). The `heightClass` computed property [src/components/mobile/IconSelectionSheet.vue:92-100]() dynamically sets the sheet height based on the number of icon rows. |
| `ListItemSelectionSheet` | A generic sheet for single-level list item selection [src/components/mobile/ListItemSelectionSheet.vue:2-4](). Dynamically adjusts its height based on the number of items [src/components/mobile/ListItemSelectionSheet.vue:72-80](). The `scrollToSelectedItem` function [src/lib/common.ts:10-10]() is used to scroll to the currently selected item when the sheet opens [src/components/mobile/ListItemSelectionSheet.vue:123-126](). |

Sources: [src/components/mobile/TransactionTagSelectionSheet.vue:1-98](), [src/components/mobile/TwoColumnListItemSelectionSheet.vue:1-72](), [src/components/mobile/ColorSelectionSheet.vue:1-35](), [src/components/mobile/TreeViewSelectionSheet.vue:1-49](), [src/components/mobile/IconSelectionSheet.vue:1-48](), [src/components/mobile/ListItemSelectionSheet.vue:1-34](), [src/lib/ui/mobile.ts:76-90](), [src/lib/common.ts:10-10]()

---

## UI Utilities and Helpers

The `src/lib/ui/mobile.ts` file provides a suite of helper functions to interact with the Framework7 API.

### Core Helpers
- **Loading States**: `showLoading` and `hideLoading` wrap `f7.preloader` with optional delay logic [src/lib/ui/mobile.ts:31-52]().
- **Modals**: `isModalShowing` checks for active modals using the `.modal-in` class [src/lib/ui/mobile.ts:93-95]().
- **Text Scaling**: `setAppFontSize` applies user preferences by injecting CSS classes into the document body [src/lib/ui/mobile.ts:109-122]().
- **Sheet Scrolling**: `scrollSheetToTop` adjusts the sheet's scroll position, particularly useful when virtual keyboards appear [src/lib/ui/mobile.ts:163-179]().
- **DOM Manipulation**: `Framework7Dom` interface [src/lib/ui/mobile.ts:13-21]() provides type definitions for Framework7's custom DOM library.
- **Color Picker**: `createInlineColorPicker` [src/lib/ui/mobile.ts:76-90]() creates an inline Framework7 color picker instance, used for custom color selection in components like `ColorSelectionSheet.vue`.
- **iOS Detection**: `isiOS` [src/lib/ui/mobile.ts:23-25]() and `isiOSHomeScreenMode` [src/lib/ui/mobile.ts:27-29]() functions detect the iOS environment and whether the app is running in standalone (home screen) mode.

### Localized UI Components
The `useI18nUIComponents` hook provides localized wrappers for standard Framework7 dialogs:
- `showAlert`: Standard alert dialog with localized buttons [src/lib/ui/mobile.ts:208-222]().
- `showConfirm`: Localized confirmation dialog used for sensitive actions.
- `showToast`: Localized toast notifications for ephemeral feedback.
- `routeBackOnError`: A utility function that watches an error reference and navigates back in the F7 router if an error occurs [src/lib/ui/mobile.ts:192-206]().

Sources: [src/lib/ui/mobile.ts:1-349]()

---

## Statistics and Chart Components

Mobile UI for statistics and charts leverages Framework7 list components and specialized chart views to display data in a mobile-friendly format.

- **Chart Color Scheme Settings**: `src/views/mobile/settings/ChartColorSchemeSettingsPage.vue` allows users to manage, reorder via `sortable` lists [src/views/mobile/settings/ChartColorSchemeSettingsPage.vue:12-13](), and customize chart colors with integrated `f7-list-input` color pickers [src/views/mobile/settings/ChartColorSchemeSettingsPage.vue:14-24](). It also supports importing/exporting color schemes via sheets and information components. The `useChartColorSchemeSettingsPageBase` composable [src/views/base/settings/ChartColorSchemeSettingsPageBase.ts:1-83]() provides the core logic for managing chart colors, which is then integrated into the mobile UI.
- **Widget Implementations**: Mobile-specific widgets adapt their display for smaller screens using `f7-list` and `f7-list-item` to present data in a scrollable, touch-friendly format.

Sources: [src/views/mobile/settings/ChartColorSchemeSettingsPage.vue:1-158](), [src/views/base/settings/ChartColorSchemeSettingsPageBase.ts:1-83]()

---

# Page: Shared Component Patterns

# Shared Component Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/common/MapView.vue](src/components/common/MapView.vue)
- [src/components/common/PinCodeInput.vue](src/components/common/PinCodeInput.vue)
- [src/components/desktop/ItemIcon.vue](src/components/desktop/ItemIcon.vue)
- [src/components/desktop/PaginationButtons.vue](src/components/desktop/PaginationButtons.vue)
- [src/components/desktop/StepsBar.vue](src/components/desktop/StepsBar.vue)
- [src/components/mobile/InformationSheet.vue](src/components/mobile/InformationSheet.vue)
- [src/components/mobile/ItemIcon.vue](src/components/mobile/ItemIcon.vue)
- [src/components/mobile/ListItemSelectionPopup.vue](src/components/mobile/ListItemSelectionPopup.vue)
- [src/components/mobile/MapSheet.vue](src/components/mobile/MapSheet.vue)
- [src/components/mobile/PasscodeInputSheet.vue](src/components/mobile/PasscodeInputSheet.vue)
- [src/components/mobile/PasswordInputSheet.vue](src/components/mobile/PasswordInputSheet.vue)
- [src/components/mobile/PinCodeInputSheet.vue](src/components/mobile/PinCodeInputSheet.vue)
- [src/global.d.ts](src/global.d.ts)
- [src/lib/contributors.ts](src/lib/contributors.ts)
- [src/lib/ui/common.ts](src/lib/ui/common.ts)
- [src/views/base/AboutPageBase.ts](src/views/base/AboutPageBase.ts)
- [src/views/mobile/AboutPage.vue](src/views/mobile/AboutPage.vue)

</details>



## Purpose and Scope

This document details the composable architecture used to share business logic, state management, and validation rules between desktop (Vuetify) and mobile (Framework7) platforms in `ezbookkeeping`. By decoupling platform-specific UI rendering from core business logic, the application maintains consistent behavior across interfaces.

This page also examines core shared components and input patterns, including `MapView` `[src/components/common/MapView.vue:1-183]`, `MapSheet` `[src/components/mobile/MapSheet.vue:1-129]`, `ItemIcon` `[src/components/desktop/ItemIcon.vue:1-53]`, `PinCodeInput` `[src/components/common/PinCodeInput.vue:1-245]`, and selection control patterns like `ListItemSelectionPopup` `[src/components/mobile/ListItemSelectionPopup.vue:1-206]`.

Sources: `[src/components/common/MapView.vue:1-183]`, `[src/components/common/PinCodeInput.vue:1-245]`, `[src/components/mobile/MapSheet.vue:1-129]`, `[src/components/desktop/ItemIcon.vue:1-53]`, `[src/components/mobile/ListItemSelectionPopup.vue:1-205]()`

---

## Base Composable Architecture

The Vue 3 frontend isolates business workflows within pure TypeScript composables located in `src/views/base/` and `src/components/base/`. Desktop (`src/views/desktop/`) and mobile (`src/views/mobile/`) views consume these composables to handle reactive state, data fetching, and validation.

### Directory Structure and Separation of Concerns

```
src/
├── views/
│   ├── base/                           # Pure business logic and state orchestration
│   │   ├── transactions/
│   │   │   ├── TransactionListPageBase.ts
│   │   │   └── TransactionEditPageBase.ts
│   │   └── settings/
│   │       └── TransactionTagFilterSettingPageBase.ts
│   ├── desktop/                        # Vuetify-specific UI layer
│   │   └── transactions/
│   │       └── ListPage.vue
│   └── mobile/                         # Framework7-specific UI layer
│       └── transactions/
│           └── ListPage.vue
├── components/
│   ├── base/                           # Reusable component-level base logic (e.g., ItemIconBase.ts)
│   ├── common/                         # Platform-agnostic components (MapView.vue, PinCodeInput.vue)
│   ├── desktop/                        # Vuetify wrapper components (StepsBar.vue, PaginationButtons.vue)
│   └── mobile/                         # Framework7 wrapper components (MapSheet.vue, ListItemSelectionPopup.vue)
```

Sources: `[src/components/common/MapView.vue:1-183]`, `[src/components/common/PinCodeInput.vue:1-245]`

### Composable Function Pattern

Composable functions encapsulate reactive variables, computed filters, and lifecycle methods. Both desktop and mobile views bind their templates directly to the state exposed by these functions.

Title: "Transaction Feature Natural Language Space to Code Entity Space Mapping"
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        TLP["TransactionListPageBase.ts"]
        TEP["TransactionEditPageBase.ts"]
        TTS["useTransactionsStore"]
        D_List["ListPage.vue (Desktop)"]
        M_List["ListPage.vue (Mobile)"]
        D_Edit["EditDialog.vue (Desktop)"]
        M_Edit["EditPage.vue (Mobile)"]
    end

    subgraph "NaturalLanguageSpace"
        NL_List["Transaction Listing Workflow"]
        NL_Edit["Transaction Editing Workflow"]
    end

    NL_List --> TLP
    NL_Edit --> TEP
    TLP --> TTS
    TEP --> TTS
    TLP --> D_List
    TLP --> M_List
    TEP --> D_Edit
    TEP --> M_Edit

    TLP -- "Exposes" --> StateRef["pageLoading, filterContent, pagination"]
    TEP -- "Exposes" --> ModelRef["transactionModel, recognizingState, validationRules"]
```

Sources: `[src/components/desktop/StepsBar.vue:1-126]`, `[src/components/desktop/PaginationButtons.vue:1-110]`

---

## Common Components

### MapView and MapSheet

Geographical location features use an abstracted mapping layer. `MapView` `[src/components/common/MapView.vue:1-183]` acts as a platform-agnostic container that initializes map providers via `createMapInstance` `[src/components/common/MapView.vue:19-19]`. Mobile implementations wrap `MapView` inside `MapSheet` `[src/components/mobile/MapSheet.vue:1-129]` to present location pickers within slide-up sheets.

*   **Instance Management:** `MapView` manages an internal `MapInstance` `[src/components/common/MapView.vue:36-38]`, checking for dependency loading state `[src/components/common/MapView.vue:46-46]`.
*   **Coordinate Synchronization:** Accepts `geoLocation` props of type `Coordinate` `[src/components/common/MapView.vue:26-26]` and emits `click` events `[src/components/common/MapView.vue:29-31]` when users pick locations.
*   **Zoom and Center Control:** Exposes imperative methods such as `zoomIn()`, `zoomOut()`, `allowZoomIn()`, and `setMarkerPosition()` `[src/components/common/MapView.vue:127-176]`.

Title: "Map Subsystem Architecture and Entity Flow"
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        MS["MapSheet.vue"]
        MV["MapView.vue"]
        MI["lib/map/index.ts"]
        MInst["MapInstance"]
    end

    subgraph "NaturalLanguageSpace"
        GeoSelection["Geographical Location Selection"]
    end

    GeoSelection --> MS
    MS -- "Renders" --> MV
    MV -- "Calls" --> MI
    MI -- "Initializes" --> MInst
    MV -- "Updates Marker" --> MInst
    MInst -- "Emits Coordinate Click" --> MV
    MV -- "Propagates Event" --> MS
```

Sources: `[src/components/common/MapView.vue:1-183]`, `[src/components/mobile/MapSheet.vue:1-129]`

### ItemIcon and useItemIconBase

The `ItemIcon` component renders account, category, and custom image icons consistently across platforms by utilizing the `useItemIconBase` composable `[src/components/desktop/ItemIcon.vue:18-18]`, `[src/components/mobile/ItemIcon.vue:13-13]`.

*   **Desktop Rendering:** Uses Vuetify classes and badges `[src/components/desktop/ItemIcon.vue:1-53]`.
*   **Mobile Rendering:** Uses Framework7 icon bindings `[src/components/mobile/ItemIcon.vue:1-37]`.
*   **Type Resolution:** Resolves icons based on `iconType` (`account`, `category`, `fixed`) and `iconId` `[src/components/desktop/ItemIcon.vue:43-50]`, `[src/components/mobile/ItemIcon.vue:26-36]`.

Sources: `[src/components/desktop/ItemIcon.vue:1-53]`, `[src/components/mobile/ItemIcon.vue:1-37]`

---

## Selection and Input Component Patterns

To maintain platform UX guidelines while sharing validation and formatting logic, complex input elements use specialized wrappers.

### ListItem Selection Popup

*   **Mobile (`ListItemSelectionPopup.vue`):** Implements a full-screen Framework7 popup `[src/components/mobile/ListItemSelectionPopup.vue:2-52]` with an integrated searchbar `[src/components/mobile/ListItemSelectionPopup.vue:9-16]` and checkmark indicators `[src/components/mobile/ListItemSelectionPopup.vue:35-37]` to handle list-based selection on constrained viewports.

Sources: `[src/components/mobile/ListItemSelectionPopup.vue:1-206]`

### PinCodeInput and Security Sheets

PIN code and passcode verification are handled by the core `PinCodeInput` component `[src/components/common/PinCodeInput.vue:1-245]`, which is embedded inside platform-specific modal wrappers such as `PinCodeInputSheet.vue` `[src/components/mobile/PinCodeInputSheet.vue:1-94]`.

*   **Digit Navigation:** Manages individual input boxes `[src/components/common/PinCodeInput.vue:3-17]`, supporting automatic focus shifting `[src/components/common/PinCodeInput.vue:148-165]`, clipboard pasting `[src/components/common/PinCodeInput.vue:94-115]`, and localized numeral conversion `[src/components/common/PinCodeInput.vue:231-235]`.
*   **Security Masking:** Dynamically switches input types between `tel` and `password` with a 300ms preview timer `[src/components/common/PinCodeInput.vue:117-146]`.
*   **Confirmation Flow:** Emits `pincode:confirm` events once the final PIN code length matches the requirement `[src/components/common/PinCodeInput.vue:44-47]`, `[src/components/mobile/PinCodeInputSheet.vue:13-13]`.

Title: "Security PIN Verification Natural Language Space to Code Entity Space"
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        PCI["PinCodeInput.vue"]
        PCIS["PinCodeInputSheet.vue"]
        Store["Security / Auth Store"]
    end

    subgraph "NaturalLanguageSpace"
        PIN_Verification["Application Lock & PIN Verification"]
    end

    PIN_Verification --> PCIS
    PCIS -- "Embeds" --> PCI
    PCI -- "Emits pincode:confirm" --> PCIS
    PCIS -- "Validates & Triggers" --> Store
    
    PCI -- "Manages State" --> CodesRef["codes, finalPinCode, inputTimer"]
    PCIS -- "Manages View" --> SheetState["currentPinCode, showSheet"]
```

Sources: `[src/components/common/PinCodeInput.vue:1-245]`, `[src/components/mobile/PinCodeInputSheet.vue:1-94]`

---

# Page: DateTime Selection Components

# DateTime Selection Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/DateTimeSelectionBase.ts](src/components/base/DateTimeSelectionBase.ts)
- [src/components/base/MonthRangeSelectionBase.ts](src/components/base/MonthRangeSelectionBase.ts)
- [src/components/desktop/DateRangeSelectionDialog.vue](src/components/desktop/DateRangeSelectionDialog.vue)
- [src/components/desktop/DateTimeSelect.vue](src/components/desktop/DateTimeSelect.vue)
- [src/components/desktop/MonthRangeSelectionDialog.vue](src/components/desktop/MonthRangeSelectionDialog.vue)
- [src/components/desktop/MonthSelectionDialog.vue](src/components/desktop/MonthSelectionDialog.vue)
- [src/components/mobile/DateRangeSelectionSheet.vue](src/components/mobile/DateRangeSelectionSheet.vue)
- [src/components/mobile/DateTimeSelectionSheet.vue](src/components/mobile/DateTimeSelectionSheet.vue)
- [src/components/mobile/MonthRangeSelectionSheet.vue](src/components/mobile/MonthRangeSelectionSheet.vue)
- [src/components/mobile/MonthSelectionSheet.vue](src/components/mobile/MonthSelectionSheet.vue)
- [src/core/datetime.ts](src/core/datetime.ts)
- [src/lib/__tests__/datetime.test.ts](src/lib/__tests__/datetime.test.ts)
- [src/lib/datetime.ts](src/lib/datetime.ts)
- [src/locales/helpers.ts](src/locales/helpers.ts)

</details>



This page documents the date and time selection components used throughout ezBookkeeping's user interface. These components allow users to select date/time values, date ranges, and configure global datetime preferences like calendar types and timezones.

## Purpose and Scope

ezBookkeeping provides a comprehensive set of DateTime selection components that handle:

- **Single DateTime Selection**: Used in transaction creation and editing via `DateTimeSelect.vue` and `DateTimeSelectionSheet.vue` [src/components/desktop/DateTimeSelect.vue:102-112](), [src/components/mobile/DateTimeSelectionSheet.vue:1-15]().
- **Date Range Selection**: Used for filtering transaction lists and statistics via `DateRangeSelectionDialog.vue` and `DateRangeSelectionSheet.vue` [src/components/desktop/DateRangeSelectionDialog.vue:45-47](), [src/components/mobile/DateRangeSelectionSheet.vue:48-52]().
- **Month Range Selection**: Specialized selectors for statistical analysis across multiple months via `MonthRangeSelectionDialog.vue` [src/components/desktop/MonthRangeSelectionDialog.vue:45-47]() and `MonthRangeSelectionSheet.vue` [src/components/mobile/MonthRangeSelectionSheet.vue:35-47]().
- **Preference Configuration**: Global settings for date/time formats, calendar types (Gregorian, Buddhist, Chinese, Persian), and timezones implemented in `src/lib/datetime.ts` [src/locales/helpers.ts:42-75](), [src/lib/datetime.ts:140-147]().

These components support both desktop (Vuetify) and mobile (Framework7) interfaces with shared business logic through base composables.

Sources: [src/components/desktop/DateTimeSelect.vue:102-112](), [src/components/mobile/DateTimeSelectionSheet.vue:1-15](), [src/locales/helpers.ts:42-75](), [src/components/desktop/DateRangeSelectionDialog.vue:45-47](), [src/components/mobile/DateRangeSelectionSheet.vue:48-52](), [src/components/desktop/MonthRangeSelectionDialog.vue:45-47](), [src/components/mobile/MonthRangeSelectionSheet.vue:35-47](), [src/lib/datetime.ts:140-147]()

---

## Component Architecture

The datetime selection components follow the shared component pattern, where platform-specific UIs (Desktop/Mobile) consume shared logic from base composables and core formatting libraries.

Title: "DateTime Selection Architecture"
```mermaid
graph TD
    subgraph "Shared_Logic_Layer"
        BaseDTSelection["useDateTimeSelectionBase<br/>src/components/base/DateTimeSelectionBase.ts"]
        BaseDRSelection["useDateRangeSelectionBase<br/>src/components/base/DateRangeSelectionBase.ts"]
        BaseMRSelection["useMonthRangeSelectionBase<br/>src/components/base/MonthRangeSelectionBase.ts"]
    end
    
    subgraph "Desktop_Components_Vuetify"
        DesktopDTSelect["DateTimeSelect.vue"]
        DesktopDRDialog["DateRangeSelectionDialog.vue"]
        DesktopMRDialog["MonthRangeSelectionDialog.vue"]
        DesktopMSDialog["MonthSelectionDialog.vue"]
    end
    
    subgraph "Mobile_Components_Framework7"
        MobileDTSheet["DateTimeSelectionSheet.vue"]
        MobileDRSheet["DateRangeSelectionSheet.vue"]
        MobileMSSheet["MonthSelectionSheet.vue"]
        MobileMRSheet["MonthRangeSelectionSheet.vue"]
    end
    
    subgraph "Core_Libraries"
        LibDT["lib/datetime.ts"]
        Moment["moment-timezone"]
        Jalaali["jalaali-js"]
    end

    DesktopDTSelect --> BaseDTSelection
    MobileDTSheet --> BaseDTSelection
    DesktopDRDialog --> BaseDRSelection
    MobileDRSheet --> BaseDRSelection
    DesktopMRDialog --> BaseMRSelection
    DesktopMSDialog --> LibDT
    MobileMSSheet --> LibDT
    MobileMRSheet --> BaseMRSelection
    
    BaseDTSelection --> LibDT
    BaseDRSelection --> LibDT
    BaseMRSelection --> LibDT
    LibDT --> Moment
    LibDT --> Jalaali
```

Sources: [src/components/desktop/DateTimeSelect.vue:81-142](), [src/components/mobile/DateTimeSelectionSheet.vue:1-120](), [src/components/mobile/MonthRangeSelectionSheet.vue:30-55](), [src/lib/datetime.ts:1-53]()

---

## Transaction DateTime Selection

This component is used primarily in the transaction editor to set the exact moment a transaction occurred. It supports timezone offsets and alternate calendars.

### Implementation Details

- **Desktop (`DateTimeSelect.vue`)**: Combines a `v-select` with a custom menu containing a `date-time-picker` and manual hour/minute/second inputs using `v-autocomplete` [src/components/desktop/DateTimeSelect.vue:2-73]().
- **Mobile (`DateTimeSelectionSheet.vue`)**: Uses a Framework7 sheet containing a `date-time-picker` for date selection and a custom 3D-style picker for time selection (Hour, Minute, Second) [src/components/mobile/DateTimeSelectionSheet.vue:2-93]().
- **Shared `DateTimePicker.vue`**: Both platforms utilize `DateTimePicker.vue` for the calendar view, wrapping `@vuepic/vue-datepicker` and providing custom templates for localized years, months, and days.

### Timezone Handling
The component accepts a `timezoneUtcOffset` prop. It converts the stored Unix timestamp to a local `Date` object for display and selection using `getLocalDatetimeFromSameDateTimeOfUnixTime`, then converts it back to Unix time (UTC) via `getUnixTimeFromSameDateTimeOfLocalDatetime` when saving [src/components/desktop/DateTimeSelect.vue:106-167]().

Sources: [src/components/desktop/DateTimeSelect.vue:2-167](), [src/components/mobile/DateTimeSelectionSheet.vue:2-93](), [src/lib/datetime.ts:103-134]()

---

## Date and Month Range Selection

Used for statistics and transaction filtering, these components allow users to select a start and end period.

### Logic Flow

The `useDateRangeSelectionBase` and `useMonthRangeSelectionBase` provide the logic for calculating preset ranges and validating period continuity [src/components/base/MonthRangeSelectionBase.ts:52-91]().

Title: "Date Range Selection Data Flow"
```mermaid
sequenceDiagram
    participant UI as "DateRangeSelectionSheet.vue"
    participant Base as "useDateRangeSelectionBase"
    participant Lib as "lib/datetime.ts"
    
    UI->>Base: getFinalDateRange()
    Base->>Lib: getUnixTimeFromSameDateTimeOfLocalDatetime(start)
    Base->>Lib: getUnixTimeFromSameDateTimeOfLocalDatetime(end)
    Note over Base: Validate minUnixTime <= maxUnixTime
    Base-->>UI: { minUnixTime, maxUnixTime }
    UI->>UI: emit('dateRange:change', ...)
```

Sources: [src/components/mobile/DateRangeSelectionSheet.vue:70-84](), [src/components/desktop/DateRangeSelectionDialog.vue:74-88](), [src/components/base/MonthRangeSelectionBase.ts:52-91]()

### Implementation Specifics
- **Date Range**: Used for granular filtering. Supports presets like "This Month" or "Last 7 Days" [src/components/desktop/DateRangeSelectionDialog.vue:20-30](), [src/components/mobile/DateRangeSelectionSheet.vue:15-22]().
- **Month Range**: Specifically for statistical trend analysis [src/components/desktop/MonthRangeSelectionDialog.vue:38-75](), [src/components/mobile/MonthRangeSelectionSheet.vue:35-71](). Uses `MonthPicker.vue` components which wrap `@vuepic/vue-datepicker` to select month-year pairs [src/components/desktop/MonthRangeSelectionDialog.vue:20-27](), [src/components/mobile/MonthRangeSelectionSheet.vue:15-16]().
- **Single Month**: Used for reports focused on a specific month via `MonthSelectionDialog.vue`, ensuring valid year and month values [src/components/desktop/MonthSelectionDialog.vue:63-70]().

Sources: [src/components/mobile/DateRangeSelectionSheet.vue:70-84](), [src/components/desktop/DateRangeSelectionDialog.vue:74-88](), [src/components/desktop/MonthRangeSelectionDialog.vue:67-81](), [src/components/desktop/MonthSelectionDialog.vue:63-70](), [src/components/mobile/MonthRangeSelectionSheet.vue:57-71]()

---

## Technical Reference: src/lib/datetime.ts

The core logic for all components resides in `src/lib/datetime.ts`. It wraps `moment-timezone` and adds support for alternate calendars and localized formatting.

### Alternate Calendars
1. **Buddhist**: Gregorian Year + 543 [src/lib/datetime.ts:140-142]().
2. **Chinese**: Integrated via `chinese_calendar.ts` [src/lib/datetime.ts:143-144]().
3. **Persian (Jalali)**: Integrated via `jalaali-js` [src/lib/datetime.ts:145-147]().

### Custom Formatting Engine
The `MomentDateTime` class implements the `DateTime` interface and handles token mapping for various calendar types and numeral systems via a static `tokenFormatFuncs` map [src/lib/datetime.ts:103-126]().

Title: "MomentDateTime Class Structure"
```mermaid
classDiagram
    class DateTime {
        <<interface>>
        +getUnixTime()
        +getLocalizedCalendarYear(options)
        +getLocalizedCalendarMonth(options)
        +format(format, options)
    }
    class MomentDateTime {
        -instance: moment.Moment
        -chineseDateInfo: "ChineseYearMonthDayInfo"
        -persianDateInfo: "JalaaliDate"
        -static tokenFormatFuncs: "Record"
        +getUnixTime()
        +getLocalizedCalendarYear(options)
        +format(format, options)
    }
    DateTime <|.. MomentDateTime
```

### Timezone Management
- **Fixed Timezones**: The library initializes a range of fixed UTC offsets using `moment.tz.add` to handle environments where named IANA timezones might be unavailable [src/lib/datetime.ts:86-101]().
- **Offset Calculation**: Provides utility functions like `getTimezoneOffsetMinutes` and `getBrowserTimezoneOffsetMinutes` to handle client-server timezone synchronization [src/locales/helpers.ts:236-242]().

Sources: [src/lib/datetime.ts:86-238](), [src/core/datetime.ts:17-52](), [src/locales/helpers.ts:236-242]()

---

# Page: Specialized Input Components

# Specialized Input Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/CommonNumberInputBase.ts](src/components/base/CommonNumberInputBase.ts)
- [src/components/base/NumberInputBase.ts](src/components/base/NumberInputBase.ts)
- [src/components/desktop/AmountInput.vue](src/components/desktop/AmountInput.vue)
- [src/components/desktop/AmountInputDialog.vue](src/components/desktop/AmountInputDialog.vue)
- [src/components/desktop/NumberInput.vue](src/components/desktop/NumberInput.vue)
- [src/components/mobile/ListNumberInput.vue](src/components/mobile/ListNumberInput.vue)
- [src/components/mobile/NumberPadSheet.vue](src/components/mobile/NumberPadSheet.vue)
- [src/consts/exchange_rate.ts](src/consts/exchange_rate.ts)
- [src/lib/__tests__/evaluator.test.ts](src/lib/__tests__/evaluator.test.ts)
- [src/lib/evaluator.ts](src/lib/evaluator.ts)
- [src/views/base/accounts/AccountEditPageBase.ts](src/views/base/accounts/AccountEditPageBase.ts)
- [src/views/base/users/UserProfilePageBase.ts](src/views/base/users/UserProfilePageBase.ts)
- [src/views/desktop/accounts/list/dialogs/EditDialog.vue](src/views/desktop/accounts/list/dialogs/EditDialog.vue)
- [src/views/desktop/exchangerates/list/dialogs/UpdateDialog.vue](src/views/desktop/exchangerates/list/dialogs/UpdateDialog.vue)
- [src/views/mobile/accounts/EditPage.vue](src/views/mobile/accounts/EditPage.vue)
- [src/views/mobile/exchangerates/UpdatePage.vue](src/views/mobile/exchangerates/UpdatePage.vue)
- [src/views/mobile/users/UserProfilePage.vue](src/views/mobile/users/UserProfilePage.vue)

</details>



This page documents specialized input components in ezBookkeeping that handle numeric entry with formula evaluation (`AmountInput`), mobile number pads with calculator support (`NumberPadSheet`), basic and list-based number inputs, and expression evaluator utilities. These components extend basic text entry with domain-specific logic for financial amounts, localized numerals, and expression parsing.

Sources: [src/components/desktop/AmountInput.vue:1-68](), [src/components/mobile/NumberPadSheet.vue:1-80]()

---

## Overview

Specialized input components manage the complexity of financial data entry across different platforms and locales.

**Numeric Input Components:**

| Component | Platform | Key Features |
|---|---|---|
| `AmountInput.vue` | Desktop | Formula evaluation (`evaluator.ts`), localized numerals, currency display. |
| `NumberPadSheet.vue` | Mobile | On-screen numpad, calculator operations, clipboard paste. |
| `NumberInput.vue` | Desktop | Basic numeric entry with range validation and decimal limits. |
| `ListNumberInput.vue` | Mobile | Framework7 list-item wrapper for numeric entry. |

Sources: [src/components/desktop/AmountInput.vue:1-68](), [src/components/mobile/NumberPadSheet.vue:1-80]()

---

## AmountInput Component (Desktop)

`AmountInput` is a Vuetify `v-text-field` wrapper designed for financial amount entry. It provides a "Formula Mode" that allows users to perform arithmetic operations directly within the input field.

### Component Architecture

Title: "AmountInput Code Entity Mapping"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInput["UserInput"]
        ArithmeticFormula["ArithmeticFormula"]
        LocalizedNumeral["LocalizedNumeral"]
    end

    subgraph "CodeEntitySpace"
        AmountInputVue["AmountInput.vue currentValue"]
        FormulaMode["AmountInput.vue currentFormula"]
        BaseInput["CommonNumberInputBase.ts useCommonNumberInputBase"]
        EvaluatorLib["evaluator.ts evaluateExpressionToAmount"]
        I18nHelper["locales/helpers.ts useI18n"]
    end

    UserInput --> AmountInputVue
    ArithmeticFormula --> FormulaMode
    FormulaMode --> EvaluatorLib
    EvaluatorLib --> AmountInputVue
    AmountInputVue --> BaseInput
    BaseInput --> I18nHelper
    LocalizedNumeral --> I18nHelper
```

Sources: [src/components/desktop/AmountInput.vue:70-95](), [src/lib/evaluator.ts:199-203]()

### Formula Mode and Evaluation

When `enableFormula` is true, a calculator icon (`mdiCalculatorVariantOutline`) is rendered [src/components/desktop/AmountInput.vue:15-21](). Clicking it toggles `formulaMode` [src/components/desktop/AmountInput.vue:15-52]().

1.  **Entry:** Users input arithmetic expressions (e.g., `10+20*2`) into `currentFormula` [src/components/desktop/AmountInput.vue:24-31]().
2.  **Calculation:** The `calculateFormula` function is invoked via the Enter key or checkmark icon [src/components/desktop/AmountInput.vue:31-43]().
3.  **Logic:** It invokes `evaluateExpressionToAmount` from `src/lib/evaluator.ts` [src/components/desktop/AmountInput.vue:91-91]().
4.  **Result:** The calculated value is assigned to `currentValue`, and the component exits formula mode.

Sources: [src/components/desktop/AmountInput.vue:15-52]()

### Localized Numeral Support

The component integrates with the localization system to handle region-specific numeral systems.

-   **Parsing:** Uses `parseAmountFromLocalizedNumerals` [src/components/desktop/AmountInput.vue:123-125]().
-   **Formatting:** Uses `formatAmountToLocalizedNumeralsWithoutDigitGrouping` [src/components/desktop/AmountInput.vue:126-126]().
-   **Validation:** Built-in validation rules verify that the amount is a finite number between `TRANSACTION_MIN_AMOUNT` and `TRANSACTION_MAX_AMOUNT` [src/components/desktop/AmountInput.vue:138-157]().

Sources: [src/components/desktop/AmountInput.vue:118-157]()

---

## NumberPadSheet Component (Mobile)

`NumberPadSheet` provides a custom bottom sheet numpad for mobile users, ensuring uniform behavior regardless of the native OS keyboard.

### Data Flow and Calculator Logic

Title: "Mobile NumberPad Data Flow and Code Mapping"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        KeyTaps["KeyTapsAndGestures"]
        ClipboardText["ClipboardText"]
    end

    subgraph "CodeEntitySpace"
        NumberPadVue["NumberPadSheet.vue currentValue"]
        Evaluator["evaluator.ts evaluatePostfixExpr"]
        BigDecimalLib["numeral.ts parseBigDecimal"]
    end

    KeyTaps --> NumberPadVue
    ClipboardText --> NumberPadVue
    NumberPadVue --> Evaluator
    Evaluator --> BigDecimalLib
```

Sources: [src/components/mobile/NumberPadSheet.vue:21-77](), [src/components/mobile/NumberPadSheet.vue:88-93]()

### Key Features

-   **Arithmetic Operations:** Supports addition, subtraction, multiplication (`×`) [src/components/mobile/NumberPadSheet.vue:21-57]().
-   **Localized Digits:** Dynamically loads localized digits using `getAllLocalizedDigits` [src/components/mobile/NumberPadSheet.vue:110-119]().
-   **Deletion & Clear:** Supports backspace and long-press (`@taphold`) to reset the input via `clear()` [src/components/mobile/NumberPadSheet.vue:69-73]().
-   **Clipboard Integration:** Features a popover context menu for pasting values [src/components/mobile/NumberPadSheet.vue:13-19]().
-   **Validation:** Checks values against `minValue` and `maxValue` constraints [src/components/mobile/NumberPadSheet.vue:95-103]().

Sources: [src/components/mobile/NumberPadSheet.vue:21-79](), [src/components/mobile/NumberPadSheet.vue:110-128]()

---

## Shared Input Logic & Evaluator

Both desktop and mobile numeric inputs rely on common base composables and mathematical evaluator utilities.

### Base Composables
- **useCommonNumberInputBase:** Manages low-level keyboard events (`onKeyUpDown`) and clipboard pasting (`onPaste`), handling digit grouping and decimal separators according to the active locale [src/components/base/CommonNumberInputBase.ts:27-186]().
- **useNumberInputBase:** Extends the common base with bounds enforcement (`minValue`/`maxValue`) and formatting logic for generic numeric fields [src/components/base/NumberInputBase.ts:21-157]().

Sources: [src/components/base/CommonNumberInputBase.ts:27-186](), [src/components/base/NumberInputBase.ts:21-157]()

### Evaluator Utility
The `evaluator.ts` module processes arithmetic formulas. It converts infix expressions into postfix notation using an operator stack [src/lib/evaluator.ts:33-136]() and evaluates postfix tokens with a `BigDecimal` stack to preserve decimal precision [src/lib/evaluator.ts:139-198](). Overflow guards ensure results do not exceed `TRANSACTION_MIN_AMOUNT` or `TRANSACTION_MAX_AMOUNT` [src/lib/evaluator.ts:13-15]().

Sources: [src/lib/evaluator.ts:1-203]()

---

## Number Inputs & Use Case: Custom Exchange Rates

Specialized inputs like `NumberInput` (desktop) and `ListNumberInput` (mobile) are used across non-amount fields, such as defining user custom exchange rates.

### Implementation Details

| Platform | View Component | Input Component |
|---|---|---|
| Desktop | `UpdateDialog.vue` | `NumberInput.vue` |
| Mobile | `UpdatePage.vue` | `ListNumberInput.vue` |

The exchange rate update logic computes the conversion rate as `targetCurrencyAmount / defaultCurrencyAmount` [src/views/desktop/exchangerates/list/dialogs/UpdateDialog.vue:133-136](). Input bounds are validated against configurable range limits [src/views/desktop/exchangerates/list/dialogs/UpdateDialog.vue:24-25]().

Sources: [src/views/desktop/exchangerates/list/dialogs/UpdateDialog.vue:1-63](), [src/views/mobile/exchangerates/UpdatePage.vue:1-86]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [pkg/api/healths.go](pkg/api/healths.go)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/systems.go](pkg/api/systems.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/core/application.go](pkg/core/application.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)
- [pkg/settings/setting_container.go](pkg/settings/setting_container.go)

</details>



The Configuration System provides centralized management of application settings, enabling flexible deployment across different environments and extensive third-party service integrations. It loads configuration from INI files with environment variable overrides, supporting multiple databases, storage backends, authentication providers, LLM services, map providers, and exchange rate data sources.

---

## Configuration Loading Architecture

The configuration system implements a hierarchical loading mechanism where INI file settings can be overridden by environment variables, enabling container-friendly deployments. The core logic resides in `pkg/settings/setting.go`, which defines the `settings.Config` struct and the loading sequence [pkg/settings/setting.go:1-26](). The system is initialized via `initializeSystem` in the command layer (`cmd/initializer.go`) [cmd/initializer.go:21-163]().

Title: Configuration Flow and Code Mapping
```mermaid
graph TD
    ConfigFile["conf/ezbookkeeping.ini"] --> LoadFunc["settings.LoadConfiguration"]
    EnvVars["Environment Variables"] --> LoadFunc
    WorkDir["EBK_WORK_DIR"] --> LoadFunc
    LoadFunc --> InitFunc["cmd.initializeSystem"]
    InitFunc --> SetCurrentConfig["settings.SetCurrentConfig"]
    SetCurrentConfig --> ConfigContainer["settings.Container"]
    ConfigContainer --> ConfigStruct["settings.Config"]
```
Sources: [pkg/settings/setting.go:1-26](), [conf/ezbookkeeping.ini:1-164](), [cmd/initializer.go:21-163](), [pkg/settings/setting_container.go:1-21]()

Title: Initialization Subsystem Integration
```mermaid
graph LR
    InitSystem["cmd.initializeSystem"] --> LoadConfig["settings.LoadConfiguration"]
    InitSystem --> InitDataStore["datastore.InitializeDataStore"]
    InitSystem --> InitLogger["log.SetLoggerConfiguration"]
    InitSystem --> InitStorage["storage.InitializeStorageContainer"]
    InitSystem --> InitLLM["llm.InitializeLargeLanguageModelProvider"]
    InitSystem --> InitUuid["uuid.InitializeUuidGenerator"]
```
Sources: [cmd/initializer.go:21-163]()

### Configuration File Structure

The configuration uses INI file format with well-defined sections. The default configuration file path is defined as `/conf/ezbookkeeping.ini` [pkg/settings/setting.go:23-23]().

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `[global]` | Application mode | `mode` (production/development) [conf/ezbookkeeping.ini:3-3]() |
| `[server]` | Web server settings | `protocol`, `http_addr`, `http_port`, `domain`, `root_url` [conf/ezbookkeeping.ini:7-19]() |
| `[mcp]` | MCP server settings | `enable_mcp`, `mcp_allowed_remote_ips` [conf/ezbookkeeping.ini:42-45]() |
| `[database]` | Database connection | `type`, `host`, `name`, `user`, `passwd`, `db_path` [conf/ezbookkeeping.ini:49-61]() |
| `[mail]` | SMTP configuration | `enable_smtp`, `smtp_host`, `from_address` [conf/ezbookkeeping.ini:80-89]() |
| `[log]` | Logging settings | `mode`, `level`, `log_path` [conf/ezbookkeeping.ini:94-100]() |
| `[storage]` | Object storage | `type`, `local_filesystem_path`, MinIO/WebDAV configs [conf/ezbookkeeping.ini:119-159]() |
| `[ai]` | AI features | `transaction_from_ai_text_recognition`, `transaction_from_ai_image_recognition`, `insights_explorer_coding_assistant` [conf/ezbookkeeping.ini:187-194]() |
| `[llm_text_recognition]` | LLM services for text recognition | Provider, API keys, model IDs [conf/ezbookkeeping.ini:199-199]() |

Sources: [conf/ezbookkeeping.ini:1-199](), [pkg/settings/setting.go:23-23]()

### Environment Variable Overrides

Configuration items can be overridden using environment variables with specific prefixes:
- **`EBK_*`**: Direct value overrides [pkg/settings/setting.go:21-21]().
- **`EBKCFP_*`**: File path overrides for sensitive values pointing to files containing secrets [pkg/settings/setting.go:22-22]().
- **`EBK_WORK_DIR`**: Sets the working directory base path [pkg/settings/setting.go:20-20]().

Sources: [pkg/settings/setting.go:19-26]()

---

## Core Application Settings

Core application settings govern the runtime mode, web protocol configuration, binding addresses, ports, database connections, and logging behavior. These parameters dictate how the application boots, connects to its underlying relational store, and manages operational log rotation.

For detailed specifications, see [Core Application Settings](#7.1).

Sources: [pkg/settings/setting.go:1-72](), [conf/ezbookkeeping.ini:1-116]()

---

## Security Configuration

Security settings manage sensitive parameters such as cryptographic secret keys, JWT token expiration rules, API token validation controls, and TLS/HTTPS configuration. These settings are vital for protecting user data and ensuring secure communication across client and server boundaries.

For details, see [Security Configuration](#7.2).

Sources: [pkg/settings/setting.go:1-72](), [conf/ezbookkeeping.ini:1-40]()

---

## External Service Integration

External service integration covers configuration options for OAuth2 authentication providers, SMTP mail servers, Large Language Model (LLM) providers, and object storage backends (local filesystem, MinIO, S3, and WebDAV). These integrations extend the application's capabilities by connecting to various third-party services for file attachments, AI parsing, and notification delivery.

For details, see [External Service Integration](#7.3).

Sources: [pkg/settings/setting.go:65-83](), [conf/ezbookkeeping.ini:78-185]()

---

## Exchange Rate and Map Service Configuration

This domain controls exchange rate data sources from national central banks as well as map provider integrations and server-side map proxying mechanisms to handle tile requests safely. These configurations are essential for multi-currency financial calculations and location-based transaction tagging.

For details, see [Exchange Rate and Map Service Configuration](#7.4).

Sources: [pkg/settings/setting.go:123-169]()

---

## Frontend Settings Exposure

Selected server settings are selectively exposed to the browser client via a dynamic JavaScript file `server_settings.js` with appropriate security constraints, alongside browser cache and service worker configurations. This mechanism allows the frontend to adapt to backend configurations without exposing sensitive operational secrets.

For details, see [Frontend Settings Exposure](#7.5).

Sources: [cmd/webserver.go:134-148]()

---

## MCP and AI Integration

The Model Context Protocol (MCP) server integration enables AI assistants to interact with ezBookkeeping data structures through authenticated tools and prompt templates. This integration facilitates advanced AI-driven features within the application, such as automated transaction recognition, coding assistants for custom chart scripts, and shell integrations.

For details, see [MCP and AI Integration](#7.6).

Sources: [conf/ezbookkeeping.ini:40-46](), [cmd/webserver.go:69-74]()

---

# Page: Core Application Settings

# Core Application Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/datastore/database.go](pkg/datastore/database.go)
- [pkg/datastore/datastore.go](pkg/datastore/datastore.go)
- [pkg/datastore/datastore_container.go](pkg/datastore/datastore_container.go)
- [pkg/datastore/datastore_container_test.go](pkg/datastore/datastore_container_test.go)
- [pkg/datastore/query_context.go](pkg/datastore/query_context.go)
- [pkg/datastore/query_log.go](pkg/datastore/query_log.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/log/formatter.go](pkg/log/formatter.go)
- [pkg/log/logger.go](pkg/log/logger.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)

</details>



This page documents the core application settings that control ezBookkeeping's fundamental behavior including system mode, server protocol, database configuration, and logging. These settings form the foundation upon which all other functionality is built.

For security-related settings like tokens and authentication, see [Security Configuration](). For external service integrations like OAuth2, SMTP, and LLM providers, see [External Service Integration](). For exchange rate and map service settings, see [Exchange Rate and Map Service Configuration](). For how settings are exposed to the frontend, see [Frontend Settings Exposure]().

## Configuration Loading Hierarchy

ezBookkeeping uses a hierarchical configuration system where later sources override earlier ones. The system is initialized via `initializeSystem` in the command layer (`[cmd/initializer.go:22-65]()`).

Title: "Configuration Initialization Flow"
```mermaid
graph LR
    subgraph "Code Entity Space"
        Init["initializeSystem"]
        Load["LoadConfiguration"]
        Config["Config"]
        Env["EBK_Envs"]
    end

    INI["ezbookkeeping.ini"] --> Load
    Env --> Load
    Load --> Config
    Config --> Init
    
    INI -.->|"Default values"| Examples["global_mode_production"]
    Env -.->|"Override format"| EnvEx["EBK_GLOBAL_MODE"]
```
Sources: `[pkg/settings/setting.go:1-26]`, `[cmd/initializer.go:22-65]()`

### Configuration File Location

The primary configuration is loaded from `ezbookkeeping.ini` (`[conf/ezbookkeeping.ini:1-199]()`). The system locates this file using:

| Priority | Method | Code Reference |
|----------|--------|----------------|
| 1 | CLI flag `--conf-path` | `[cmd/webserver.go:44-49]`, `[cmd/initializer.go:23-24]()` |
| 2 | `EBKCFP_*` environment variables | `[pkg/settings/setting.go:22]()` |
| 3 | `EBK_WORK_DIR` environment variable | `[pkg/settings/setting.go:20]()` |
| 4 | Default path `/conf/ezbookkeeping.ini` | `[pkg/settings/setting.go:23]()` |

The configuration file uses INI format via `gopkg.in/ini.v1` with sections for different subsystems (`[global]`, `[server]`, `[database]`, etc.).

Sources: `[conf/ezbookkeeping.ini:1-199]`, `[cmd/initializer.go:23-50]`, `[pkg/settings/setting.go:1-26]()`

## Global Settings

### System Mode

The `mode` setting controls the application's operating mode, defined by the `SystemMode` type (`[pkg/settings/setting.go:28-35]()`):

| Value | Type Constant | Behavior |
|-------|--------------|----------|
| `production` | `MODE_PRODUCTION` | Production-ready mode; sets Gin to `ReleaseMode` |
| `development` | `MODE_DEVELOPMENT` | Development mode with debug features |

Configuration in INI (`[conf/ezbookkeeping.ini:1-3]()`):
```ini
[global]
mode = production
```

In `cmd/webserver.go`, the system checks `config.Mode` and calls `gin.SetMode(gin.ReleaseMode)` if it equals `MODE_PRODUCTION` (`[cmd/webserver.go:98-100]()`).

Sources: `[pkg/settings/setting.go:28-35]`, `[conf/ezbookkeeping.ini:1-3]`, `[cmd/webserver.go:98-100]()`

## Server Settings

### Protocol Configuration

ezBookkeeping supports three server protocols defined by the `Scheme` type (`[pkg/settings/setting.go:37-45]()`):

| Protocol | Configuration Required | Use Case |
|----------|----------------------|----------|
| `http` | `http_addr`, `http_port` | Standard web server |
| `https` | `http_addr`, `http_port`, `cert_file`, `cert_key_file` | Secure web server with TLS |
| `socket` | `unix_socket` | Local IPC or reverse proxy scenarios |

Sources: `[pkg/settings/setting.go:37-45]`, `[conf/ezbookkeeping.ini:5-27]()`

### Static File Serving

The web server serves frontend assets from a specified directory. The `startWebServer` function in `cmd/webserver.go` maps these paths using Gin's static file handlers (`[cmd/webserver.go:136-166]()`).

| Setting | Default | Description |
|---------|---------|-------------|
| `static_root_path` | `public` | Path to static assets (relative or absolute) |
| `enable_gzip` | `false` | Enable GZip compression for responses |
| `log_request` | `true` | Log each HTTP request |
| `request_id_header` | `true` | Add `X-Request-Id` header to responses |

Sources: `[conf/ezbookkeeping.ini:28-38]`, `[pkg/settings/setting.go:25]`, `[cmd/webserver.go:136-166]()`

## MCP Server Configuration

Model Context Protocol (MCP) server provides AI/LLM access to ezBookkeeping data. It is initialized in `startWebServer` via `mcp.InitializeMCPHandlers(config)` (`[cmd/webserver.go:69-74]()`).

| Setting | Type | Description |
|---------|------|-------------|
| `enable_mcp` | Boolean | Enable MCP server endpoints |
| `mcp_allowed_remote_ips` | String (comma-separated) | Whitelist of IP patterns; blank = allow all |

Sources: `[conf/ezbookkeeping.ini:40-45]`, `[cmd/webserver.go:69-74]()`

## Database Configuration

### Supported Database Types

ezBookkeeping supports three database backends through Xorm ORM. The configuration is managed via database settings (`[pkg/settings/setting.go:58-63]()`).

Title: "Database Configuration to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Code Entity Space"
        DBConfig["DatabaseConfig"]
        InitDB["InitializeDataStore"]
        DataStore["datastore_package"]
        UpdateDB["updateAllDatabaseTablesStructure"]
    end

    subgraph "INI Settings"
        Type["database_type"]
        Host["database_host"]
        Path["database_db_path"]
        Auto["database_auto_update"]
    end

    Type --> DBConfig
    Host --> DBConfig
    Path --> DBConfig
    Auto --> UpdateDB

    MySQL["mysql_type"] -.-> Type
    Postgres["postgres_type"] -.-> Type
    SQLite["sqlite3_type"] -.-> Type
```
Sources: `[pkg/settings/setting.go:58-63]`, `[cmd/database.go:45-185]()`

Database type constants (`[pkg/settings/setting.go:58-63]()`):

| Constant | Value |
|----------|-------|
| `MySqlDbType` | `"mysql"` |
| `PostgresDbType` | `"postgres"` |
| `Sqlite3DbType` | `"sqlite3"` |

The database initialization is triggered in `initializeSystem` which calls `datastore.InitializeDataStore(config)` (`[cmd/initializer.go:68-75]()`). This function sets up the underlying storage structures (`[pkg/datastore/datastore_container.go:33-61]()`).

If `auto_update_database` is true, the server calls `updateAllDatabaseTablesStructure` on startup (`[cmd/webserver.go:53-60]()`). This function synchronizes models to the database schema using Xorm's `SyncStructs` (`[pkg/datastore/datastore.go:40-53]()`).

Sources: `[pkg/settings/setting.go:58-63]`, `[conf/ezbookkeeping.ini:47-76]`, `[cmd/webserver.go:53-60]`, `[cmd/initializer.go:68-75]`, `[pkg/datastore/datastore_container.go:33-61]`, `[pkg/datastore/datastore.go:40-53]()`

### Connection Pool Settings

| Setting | Default | Range/Options |
|---------|---------|---------------|
| `max_idle_conn` | 2 | 0-65535 (0 = no idle connections) |
| `max_open_conn` | 0 | 0-65535 (0 = unlimited) |
| `conn_max_lifetime` | 14400 | Seconds (4 hours default) |

Sources: `[pkg/settings/setting.go:173-181]`, `[conf/ezbookkeeping.ini:63-70]()`

## Log Configuration

### Log Modes and Levels

Logging is initialized via `SetLoggerConfiguration` which configures multiple `logrus` loggers (`[pkg/log/logger.go:47-142]()`).

Title: "Logging Architecture and Data Flow"
```mermaid
graph TB
    subgraph "Loggers"
        DL["defaultLogger"]
        RL["requestLogger"]
        SQL["sqlQueryLogger"]
        BL["bootLogger"]
        CL["cliLogger"]
    end

    subgraph "Formatters"
        LF["LogFormatter"]
    end

    subgraph "Outputs"
        Stdout["os_Stdout"]
        File["RotateFileWriter"]
    end

    DL --> LF
    RL --> LF
    SQL --> LF
    BL --> LF
    CL --> LF
    LF --> Stdout
    LF --> File
```
Sources: `[pkg/log/logger.go:47-142]`, `[pkg/log/formatter.go:15-57]()`

Log mode configuration (`[conf/ezbookkeeping.ini:91-97]()`):

| Mode | Enables | Output |
|------|---------|--------|
| `console` | `EnableConsoleLog` | Standard output/error streams |
| `file` | `EnableFileLog` | File-based logging with rotation |

Log levels defined by the `Level` type (`[pkg/settings/setting.go:47-56]()`):

| Level | Type Constant | Description |
|-------|--------------|-------------|
| `debug` | `LOGLEVEL_DEBUG` | Detailed debugging information |
| `info` | `LOGLEVEL_INFO` | Informational messages |
| `warn` | `LOGLEVEL_WARN` | Warning messages |
| `error` | `LOGLEVEL_ERROR` | Error messages only |

Sources: `[pkg/settings/setting.go:47-56]`, `[pkg/log/logger.go:18-44]`, `[pkg/log/logger.go:47-142]`, `[conf/ezbookkeeping.ini:91-97]()`

### File Logging and Rotation

When `file` mode is enabled, the system handles log persistence. Separate paths can be configured for request and query logs.

| Setting | Default | Description |
|---------|---------|-------------|
| `log_path` | - | Main log file path |
| `request_log_path`| - | Path for HTTP request logs |
| `query_log_path` | - | Path for SQL query logs |
| `log_file_rotate` | `false` | Enable log file rotation |
| `log_file_max_size` | 104857600 | Max size (100 MB default) |
| `log_file_max_days` | 7 | Days to retain logs |

Sources: `[pkg/log/logger.go:63-103]`, `[pkg/settings/setting.go:182-184]`, `[conf/ezbookkeeping.ini:99-115]()`

## Implementation Details

### Sensitive Data Masking
The `getConfigWithoutSensitiveData` function in `cmd/initializer.go` ensures secrets (passwords, API keys, tokens) are masked with `****` before logging the loaded configuration to prevent sensitive data leakage in logs (`[cmd/initializer.go:165-222]()`).

### Contextual Logging
The `LogFormatter` includes `REQUEST_ID` from the `logrus.Entry` data if available, allowing logs to be traced back to specific requests using `logFieldRequestId` (`[pkg/log/formatter.go:21-57]`, `[pkg/log/logger.go:15]()`).

Sources: `[cmd/initializer.go:165-222]`, `[pkg/log/formatter.go:21-57]`, `[pkg/log/logger.go:15-44]()`

---

# Page: Security Configuration

# Security Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [pkg/api/authorizations.go](pkg/api/authorizations.go)
- [pkg/api/default.go](pkg/api/default.go)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/tokens.go](pkg/api/tokens.go)
- [pkg/api/twofactor_authorizations.go](pkg/api/twofactor_authorizations.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/core/token_claims.go](pkg/core/token_claims.go)
- [pkg/core/token_claims_test.go](pkg/core/token_claims_test.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/middlewares/authorization.go](pkg/middlewares/authorization.go)
- [pkg/models/token_record.go](pkg/models/token_record.go)
- [pkg/services/tokens.go](pkg/services/tokens.go)
- [pkg/services/tokens_test.go](pkg/services/tokens_test.go)
- [pkg/services/twofactor_authorizations.go](pkg/services/twofactor_authorizations.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)
- [pkg/utils/strings.go](pkg/utils/strings.go)
- [pkg/utils/strings_test.go](pkg/utils/strings_test.go)
- [src/models/token.ts](src/models/token.ts)

</details>



## Purpose and Scope

This page documents all security-related configuration options in `conf/ezbookkeeping.ini`, covering JWT token behavior, authentication methods, two-factor authentication, OAuth2 provider integration, API/MCP token controls, rate limiting, and TLS configuration. These settings are loaded at startup by configuration loading routines in `pkg/settings/setting.go`.

For user-facing security settings (such as 2FA setup, WebAuthn, and session management), see [Security Settings](#4.7). For the full JWT token lifecycle and token types, see [Session and Token Management](#4.6). For the authentication flow implementation, see [Authentication and Authorization](#4.1). For general server and database settings, see [Core Application Settings](#7.1).

Sources: `[conf/ezbookkeeping.ini:1-199]`, `[pkg/settings/setting.go:1-193]`

---

## 1. The `[security]` Section

The `[security]` block controls the JWT signing secret, token expiry windows, API/MCP token enablement, and login failure rate limits.

### Secret Key

```ini
[security]
secret_key =
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `secret_key` | string | `ezbookkeeping` | Application-wide signing key. If unset, `Config.SecretKeyNoSet` is `true` and the default is used (unsafe for production). |

> **Important:** Change `secret_key` before first run. The code tracks whether it was explicitly set via `Config.SecretKeyNoSet` (`pkg/settings/setting.go`) and logs a warning during initialization if the default is used (`[cmd/initializer.go:62-64]`).

Note: The global `secret_key` is distinct from per-token signing. Each JWT is signed with a unique random secret generated at token creation time, stored in the database per `TokenRecord.Secret`. The config `secret_key` is used to encrypt sensitive user data like 2FA secrets and stored credentials via `utils.EncryptSecretToBase64` (`[pkg/utils/strings.go:240-249]`).

Sources: `[conf/ezbookkeeping.ini:1-199]`, `[pkg/settings/setting.go:1-193]`, `[cmd/initializer.go:62-64]`, `[pkg/utils/strings.go:234-261]`

### Token Expiry Windows

| INI Key | Config Field | Default | Min | Description |
|---------|-------------|---------|-----|-------------|
| `token_expired_time` | `TokenExpiredTime` | 2592000 (30 days) | 60s | Normal session token lifetime |
| `token_min_refresh_interval` | `TokenMinRefreshInterval` | 86400 (1 day) | 0 | Minimum seconds between token refreshes |
| `temporary_token_expired_time` | `TemporaryTokenExpiredTime` | 300 (5 min) | 60s | Lifetime of 2FA-pending and OAuth2-callback tokens |
| `email_verify_token_expired_time` | `EmailVerifyTokenExpiredTime` | 3600 (60 min) | 60s | Email verification link lifetime |
| `password_reset_token_expired_time` | `PasswordResetTokenExpiredTime` | 3600 (60 min) | 60s | Password reset link lifetime |

Each value is converted to a `time.Duration` and stored in a paired `*Duration` field during initialization in `pkg/settings/setting.go`.

Sources: `[pkg/settings/setting.go:1-193]`

### API and MCP Token Controls

```ini
enable_api_token = false
enable_mcp_server = false
```

The system provides granular control over external access tokens. If `enable_api_token` is `false`, authorization middlewares in `pkg/middlewares/authorization.go` reject any request carrying a `USER_TOKEN_TYPE_API` token. Similarly, `enable_mcp` in the `[mcp]` section controls the Model Context Protocol server availability (`[conf/ezbookkeeping.ini:40-42]`, `[cmd/webserver.go:69-74]`). Users can generate these tokens via token generation APIs (`[pkg/api/tokens.go:87-197]`) if permitted by feature restrictions (`[pkg/core/user_feature_restriction.go:71-93]`).

Sources: `[conf/ezbookkeeping.ini:40-46]`, `[cmd/webserver.go:69-74]`, `[pkg/middlewares/authorization.go:1-125]`, `[pkg/core/user_feature_restriction.go:71-93]`, `[pkg/api/tokens.go:87-197]`

### Rate Limiting

```ini
max_failures_per_ip_per_minute = 5
max_failures_per_user_per_minute = 5
```

| INI Key | Config Field | Default | Description |
|---------|-------------|---------|-------------|
| `max_failures_per_ip_per_minute` | `MaxFailuresPerIpPerMinute` | 5 | Max login/token check failures from a single IP per minute. |
| `max_failures_per_user_per_minute` | `MaxFailuresPerUserPerMinute` | 5 | Max login/token check failures for a single user per minute. |

Sources: `[conf/ezbookkeeping.ini:1-199]`, `[pkg/settings/setting.go:1-193]`

---

## 2. Token Type Architecture

Each token issued by the system has a type defined in `core.TokenType` that controls which middleware accepts it (`pkg/middlewares/authorization.go`).

### Token Type Generation Flow

Title: "Token Type Generation Flow"
```mermaid
graph TD
    A["AuthorizeHandler\npkg/api/authorizations.go"] --> B{"Two-Factor Enabled?"}
    B -- "No" --> C["USER_TOKEN_TYPE_NORMAL (1)\nExpiry: token_expired_time"]
    B -- "Yes" --> D["USER_TOKEN_TYPE_REQUIRE_2FA (2)\nExpiry: temporary_token_expired_time"]
    D -- "TwoFactorAuthorizeHandler" --> C
    E["TokenService\npkg/services/tokens.go"] --> F["USER_TOKEN_TYPE_EMAIL_VERIFY (3)\nExpiry: email_verify_token_expired_time"]
    G["TokenService\npkg/services/tokens.go"] --> H["USER_TOKEN_TYPE_PASSWORD_RESET (4)\nExpiry: password_reset_token_expired_time"]
    I["TokenGenerateAPIHandler\npkg/api/tokens.go"] --> J["USER_TOKEN_TYPE_API (8)\nExpiry: user-specified or max date"]
    K["TokenGenerateMCPHandler\npkg/api/tokens.go"] --> L["USER_TOKEN_TYPE_MCP (5)\nExpiry: user-specified or max date"]
```
Sources: `[pkg/api/authorizations.go:59-168]`, `[pkg/api/tokens.go:87-198]`, `[pkg/services/tokens.go:84-160]`

### JWT Middleware Mapping

Title: "JWT Middleware and Token Type Association"
```mermaid
graph LR
    subgraph "pkg/middlewares/authorization.go"
        MW1["TokenAuthorizationByHeader\npkg/middlewares/authorization.go"]
        MW2["TokenAuthorizationByQueryString\npkg/middlewares/authorization.go"]
        MW3["TokenAuthorizationByCookie\npkg/middlewares/authorization.go"]
        MW4["TokenTwoFactorAuthorization\npkg/middlewares/authorization.go"]
        MW5["TokenEmailVerifyAuthorization\npkg/middlewares/authorization.go"]
        MW6["TokenResetPasswordAuthorization\npkg/middlewares/authorization.go"]
        MW7["TokenMCPAuthorization\npkg/middlewares/authorization.go"]
    end

    subgraph "core.TokenType"
        T1["USER_TOKEN_TYPE_NORMAL (1)"]
        T8["USER_TOKEN_TYPE_API (8)"]
        T2["USER_TOKEN_TYPE_REQUIRE_2FA (2)"]
        T3["USER_TOKEN_TYPE_EMAIL_VERIFY (3)"]
        T4["USER_TOKEN_TYPE_PASSWORD_RESET (4)"]
        T5["USER_TOKEN_TYPE_MCP (5)"]
    end

    MW1 --> T1
    MW1 --> T8
    MW2 --> T1
    MW2 --> T8
    MW3 --> T1
    MW3 --> T8
    MW4 --> T2
    MW5 --> T3
    MW6 --> T4
    MW7 --> T5
```
Sources: `[pkg/middlewares/authorization.go:22-123]`

---

## 3. The `[auth]` Section

The `[auth]` block controls enabled authentication methods and OAuth2 provider details.

### Authentication Methods

```ini
[auth]
enable_internal_auth = true
enable_oauth2_auth = false
```

| INI Key | Config Field | Default | Description |
|---------|-------------|---------|-------------|
| `enable_internal_auth` | `EnableInternalAuth` | `true` | Enable username/password login |
| `enable_oauth2_auth` | `EnableOAuth2Login` | `false` | Enable OAuth2/OIDC login |

Sources: `[conf/ezbookkeeping.ini:1-199]`, `[pkg/settings/setting.go:1-193]`

### Two-Factor Authentication

```ini
enable_two_factor = true
```

When enabled globally and a user has 2FA configured, a successful password login issues a `USER_TOKEN_TYPE_REQUIRE_2FA` token. The client must call the 2FA authorize endpoint with a TOTP code to receive a `USER_TOKEN_TYPE_NORMAL` token.

Sources: `[conf/ezbookkeeping.ini:1-199]`, `[pkg/settings/setting.go:1-193]`, `[pkg/api/authorizations.go:59-168]`

### Forget Password

```ini
enable_forget_password = true
forget_password_require_email_verify = false
```

| INI Key | Config Field | Default | Description |
|---------|-------------|---------|-------------|
| `enable_forget_password` | `EnableUserForgetPassword` | `true` | Allow password reset via email link |
| `forget_password_require_email_verify` | `ForgetPasswordRequireVerifyEmail` | `false` | If `true`, only verified email addresses may trigger a reset |

Requires SMTP configuration in `[mail]` (`[conf/ezbookkeeping.ini:78-87]`).

Sources: `[conf/ezbookkeeping.ini:78-90]`, `[pkg/settings/setting.go:1-193]`

---

## 4. OAuth2 Provider Configuration

OAuth2 is enabled by setting `enable_oauth2_auth = true` and configuring provider parameters.

### Supported Providers

| Value | Provider | Required Fields |
|-------|----------|----------------|
| `oidc` | Generic OpenID Connect | `oauth2_client_id`, `oauth2_client_secret`, `oidc_provider_base_url` |
| `nextcloud` | Nextcloud | `oauth2_client_id`, `oauth2_client_secret`, `nextcloud_base_url` |
| `gitea` | Gitea | `oauth2_client_id`, `oauth2_client_secret`, `gitea_base_url` |
| `github` | GitHub | `oauth2_client_id`, `oauth2_client_secret` |

Sources: `[pkg/settings/setting.go:115-122]`

### Core OAuth2 Settings

| INI Key | Config Field | Default | Description |
|---------|-------------|---------|-------------|
| `oauth2_provider` | `OAuth2Provider` | — | One of the provider strings above |
| `oauth2_client_id` | `OAuth2ClientID` | — | OAuth2 application client ID |
| `oauth2_client_secret` | `OAuth2ClientSecret` | — | OAuth2 application client secret |
| `oauth2_user_identifier` | `OAuth2UserIdentifier` | `email` | `email` or `username` |
| `oauth2_use_pkce` | `OAuth2UsePKCE` | `false` | Enable PKCE extension |
| `oauth2_auto_register` | `OAuth2AutoRegister` | `true` | Auto-create local user if non-existent |

Sources: `[conf/ezbookkeeping.ini:1-199]`, `[pkg/settings/setting.go:1-193]`

---

## 5. TLS and Server Security

The `[server]` section manages transport-layer security and protocol configuration.

```ini
[server]
protocol = http
cert_file =
cert_key_file =
```

| INI Key | Config Field | Default | Description |
|---------|-------------|---------|-------------|
| `protocol` | `Protocol` | `http` | Support `http`, `https`, or `socket` |
| `cert_file` | `CertFile` | — | Path to TLS certificate for `https` |
| `cert_key_file` | `CertKeyFile` | — | Path to TLS private key for `https` |
| `enable_gzip` | `EnableGZip` | `false` | Enable GZip compression for responses |

Server initialization sets trusted proxies using `config.TrustedProxyTextualIPs` (`[cmd/webserver.go:107-112]`).

Sources: `[conf/ezbookkeeping.ini:5-27]`, `[cmd/webserver.go:107-112]`

### Map Data Proxy Security

ezBookkeeping supports an internal proxy for map tiles to prevent leaking user IP addresses to third-party map providers (`[pkg/api/map_image_proxies.go:27-52]`). The proxy uses custom client handlers initialized with proxy settings via `settings.Config`.

Sources: `[pkg/settings/setting.go:139-145]`, `[pkg/api/map_image_proxies.go:27-52]`

---

## 6. Configuration Flow

Title: "Configuration to Middleware Enforcement Flow"
```mermaid
graph TD
    INI["conf/ezbookkeeping.ini\n[security] and [auth]"] --> LS["loadSecurityConfiguration\npkg/settings/setting.go"]
    LS --> CFG["settings.Config\nSecretKey, TokenExpiredTimeDuration,\nEnableTwoFactor, EnableOAuth2Login"]
    CFG --> CONT["settings.Container\n(global singleton)"]

    CONT --> MW["tokenAuthorization\npkg/middlewares/authorization.go"]
    CONT --> TS["TokenService\npkg/services/tokens.go"]
    CONT --> TAPI["TokensApi\npkg/api/tokens.go"]

    MW -->|"checks enable_api_token"| REQ["WebContext"]
    TS -->|"uses TokenExpiredTimeDuration"| DB["TokenRecord"]
    TAPI -->|"checks EnableAPIToken"| DB
```
Sources: `[pkg/settings/setting.go:1-193]`, `[pkg/middlewares/authorization.go:147-184]`, `[pkg/services/tokens.go:84-132]`, `[pkg/api/tokens.go:87-141]`

---

## 7. Summary of Security-Relevant Config Keys

Title: "Hierarchy of Security Configuration Keys"
```mermaid
mindmap
  root["conf/ezbookkeeping.ini\nSecurity Settings"]
    securitySection["[security]"]
      secretKey["secret_key"]
      tokenExpiry["token_expired_time\ntoken_min_refresh_interval\ntemporary_token_expired_time\nemail_verify_token_expired_time\npassword_reset_token_expired_time"]
      apiToken["enable_api_token"]
      rateLimit["max_failures_per_ip_per_minute\nmax_failures_per_user_per_minute"]
    authSection["[auth]"]
      internalAuth["enable_internal_auth\nenable_two_factor\nenable_forget_password\nforget_password_require_email_verify"]
      oauth2Auth["enable_oauth2_auth\noauth2_provider\noauth2_client_id\noauth2_client_secret"]
    serverSection["[server]"]
      protocol["protocol"]
      tlsCerts["cert_file\ncert_key_file"]
      gzip["enable_gzip"]
    mcpSection["[mcp]"]
      enableMcp["enable_mcp"]
```
Sources: `[conf/ezbookkeeping.ini:1-199]`, `[pkg/settings/setting.go:1-193]`

---

# Page: External Service Integration

# External Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/utility.go](cmd/utility.go)
- [pkg/auth/oauth2/oauth2_authentication.go](pkg/auth/oauth2/oauth2_authentication.go)
- [pkg/core/user_external_auth_type.go](pkg/core/user_external_auth_type.go)
- [pkg/errs/mail.go](pkg/errs/mail.go)
- [pkg/exchangerates/central_bank_of_malaysia_datasource_test.go](pkg/exchangerates/central_bank_of_malaysia_datasource_test.go)
- [pkg/exchangerates/common_http_exchange_rates_data_provider.go](pkg/exchangerates/common_http_exchange_rates_data_provider.go)
- [pkg/httpclient/http_client.go](pkg/httpclient/http_client.go)
- [pkg/llm/large_language_model_provider_container.go](pkg/llm/large_language_model_provider_container.go)
- [pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter.go](pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter.go)
- [pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter_test.go](pkg/llm/provider/anthropic/anthropic_common_compatible_large_language_model_adapter_test.go)
- [pkg/llm/provider/anthropic/anthropic_compatible_messages_api_provider.go](pkg/llm/provider/anthropic/anthropic_compatible_messages_api_provider.go)
- [pkg/llm/provider/anthropic/anthropic_messages_api_provider.go](pkg/llm/provider/anthropic/anthropic_messages_api_provider.go)
- [pkg/llm/provider/common/common_http_large_language_model_provider.go](pkg/llm/provider/common/common_http_large_language_model_provider.go)
- [pkg/llm/provider/googleai/google_ai_large_language_model_adapter.go](pkg/llm/provider/googleai/google_ai_large_language_model_adapter.go)
- [pkg/llm/provider/googleai/google_ai_large_language_model_adapter_test.go](pkg/llm/provider/googleai/google_ai_large_language_model_adapter_test.go)
- [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go](pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter.go)
- [pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter_test.go](pkg/llm/provider/lmstudio/lm_studio_large_language_model_adapter_test.go)
- [pkg/llm/provider/ollama/ollama_large_language_model_adapter.go](pkg/llm/provider/ollama/ollama_large_language_model_adapter.go)
- [pkg/llm/provider/ollama/ollama_large_language_model_adapter_test.go](pkg/llm/provider/ollama/ollama_large_language_model_adapter_test.go)
- [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go](pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter.go)
- [pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter_test.go](pkg/llm/provider/openai/openai_common_compatible_large_language_model_adapter_test.go)
- [pkg/llm/provider/openai/openai_compatible_chat_completions_api_provider.go](pkg/llm/provider/openai/openai_compatible_chat_completions_api_provider.go)
- [pkg/llm/provider/openai/openrouter_chat_completions_api_provider.go](pkg/llm/provider/openai/openrouter_chat_completions_api_provider.go)
- [pkg/mail/default_mailer.go](pkg/mail/default_mailer.go)
- [pkg/mail/mailer_container.go](pkg/mail/mailer_container.go)
- [pkg/middlewares/request_id.go](pkg/middlewares/request_id.go)
- [pkg/requestid/default_request_id_generator.go](pkg/requestid/default_request_id_generator.go)
- [pkg/requestid/default_request_id_generator_test.go](pkg/requestid/default_request_id_generator_test.go)
- [pkg/requestid/request_id_container.go](pkg/requestid/request_id_container.go)
- [pkg/requestid/request_id_generator.go](pkg/requestid/request_id_generator.go)
- [pkg/services/base.go](pkg/services/base.go)
- [pkg/services/transaction_pictures.go](pkg/services/transaction_pictures.go)
- [pkg/storage/local_filesystem_storage.go](pkg/storage/local_filesystem_storage.go)
- [pkg/storage/minio_storage.go](pkg/storage/minio_storage.go)
- [pkg/storage/storage.go](pkg/storage/storage.go)
- [pkg/storage/storage_container.go](pkg/storage/storage_container.go)
- [pkg/storage/webdav_storage.go](pkg/storage/webdav_storage.go)
- [pkg/uuid/internal_generator.go](pkg/uuid/internal_generator.go)
- [pkg/uuid/internal_generator_test.go](pkg/uuid/internal_generator_test.go)
- [pkg/uuid/uuid_container.go](pkg/uuid/uuid_container.go)
- [pkg/uuid/uuid_generator.go](pkg/uuid/uuid_generator.go)
- [src/consts/oauth2.ts](src/consts/oauth2.ts)

</details>



## Purpose and Scope

This page documents the configuration and integration of external third-party services in ezBookkeeping. These integrations enable authentication, AI-powered features, object storage, email delivery, and network proxying. The system supports multiple pluggable providers for each service type, ensuring deployment flexibility across diverse environments.

This page covers:
- **OAuth2/OIDC providers** for federated authentication (`[pkg/auth/oauth2/oauth2_authentication.go:20-74]()`).
- **Large Language Model (LLM) services** for AI-driven text recognition and receipt image processing (`[pkg/llm/large_language_model_provider_container.go:16-57]()`).
- **Object storage backends** (local filesystem, MinIO, S3, WebDAV) for avatars, custom icons, and transaction pictures (`[pkg/storage/storage_container.go:13-58]()`).
- **SMTP email service** for system notifications, password resets, and user verification (`[pkg/services/base.go:67-75]()`).
- **Network proxy configurations** tailored for isolated or proxied network topologies.

Sources: `[pkg/auth/oauth2/oauth2_authentication.go:20-74]`, `[pkg/llm/large_language_model_provider_container.go:16-57]`, `[pkg/storage/storage_container.go:13-58]`, `[pkg/services/base.go:67-75]()`

---

## Configuration System Overview

External service integrations are configured through the `ezbookkeeping.ini` file and can be dynamically overridden using environment variables. The configuration system uses a hierarchical approach where INI file values are loaded first, then overridden by environment variables prefixed with `EBK_` (for scalar values) or `EBKCFP_` (for file paths).

### Configuration Structure

The configuration structure is managed in the settings package. The main `Config` struct aggregates specialized configuration structs for each external service. During system initialization, these settings are parsed and bound to specific service containers.

Title: "Configuration Loading and Structure"
```mermaid
graph TB
    subgraph "Configuration_Sources"
        INI["ezbookkeeping.ini"]
        ENV["Environment_Variables"]
    end
    
    subgraph "Configuration_Loader"
        LoadConfig["settings.LoadConfiguration()"]
        ConfigStruct["settings.Config"]
    end
    
    subgraph "Service_Specific_Config_Structs"
        OAuth2["settings.OAuth2Config"]
        LLM["settings.LLMConfig"]
        Storage["settings.Storage_Configs"]
        SMTP["settings.SMTPConfig"]
    end
    
    INI --> LoadConfig
    ENV --> LoadConfig
    LoadConfig --> ConfigStruct
    ConfigStruct --> OAuth2
    ConfigStruct --> LLM
    ConfigStruct --> Storage
    ConfigStruct --> SMTP
```
Sources: `[pkg/settings/setting.go:19-23]`, `[cmd/webserver.go:44-50]()`

---

## OAuth2/OIDC Authentication Providers

ezBookkeeping supports multiple OAuth2 and OpenID Connect (OIDC) authentication providers.

### Supported OAuth2 Providers

The system defines supported provider types as constants, supporting generic OIDC, Nextcloud, Gitea, and GitHub (`[pkg/auth/oauth2/oauth2_authentication.go:48-62]()`).

### OAuth2 Implementation Logic

The application uses an `OAuth2Provider` interface managed by the `OAuth2Container` singleton (`[pkg/auth/oauth2/oauth2_authentication.go:20-31]()`). The `InitializeOAuth2Provider` function (`[pkg/auth/oauth2/oauth2_authentication.go:33-74]()`) instantiates the appropriate provider implementation during server startup based on configuration parameters. It also configures a dedicated HTTP client with timeout, proxy, and TLS verification settings (`[pkg/auth/oauth2/oauth2_authentication.go:70]()`).

Title: "OAuth2 Provider Code Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Auth["Federated_Authentication"]
        NL_OIDC["Generic_OIDC_Login"]
        NL_Nextcloud["Nextcloud_Login"]
    end

    subgraph "Code_Entity_Space"
        Init["oauth2.InitializeOAuth2Provider()"]
        Container["oauth2.OAuth2Container"]
        OIDCProv["oidc.NewOIDCProvider()"]
        NextcloudProv["nextcloud.NewNextcloudOAuth2Provider()"]
        GiteaProv["gitea.NewGiteaOAuth2Provider()"]
        GithubProv["github.NewGithubOAuth2Provider()"]
    end

    NL_Auth --> Init
    NL_OIDC --> OIDCProv
    NL_Nextcloud --> NextcloudProv
    
    Init --> Container
    Init --> OIDCProv
    Init --> NextcloudProv
    Init --> GiteaProv
    Init --> GithubProv
```
Sources: `[pkg/auth/oauth2/oauth2_authentication.go:20-74]`, `[pkg/settings/setting.go:115-120]()`

---

## LLM Service Integration

The Large Language Model (LLM) integration enables automated text analysis and receipt image recognition for transactions (`[pkg/llm/large_language_model_provider_container.go:16-21]()`).

### Supported LLM Providers and Adapters

The system supports OpenAI, OpenAI-compatible endpoints, Anthropic, OpenRouter, Ollama, LM Studio, and Google AI. 

The `LargeLanguageModelProviderContainer` (`[pkg/llm/large_language_model_provider_container.go:16-21]()`) maintains separate provider instances for:
- `textRecognitionCurrentProvider` (`[pkg/llm/large_language_model_provider_container.go:18]()`)
- `receiptImageRecognitionCurrentProvider` (`[pkg/llm/large_language_model_provider_container.go:19]()`)
- `codingAssistantCurrentProvider` (`[pkg/llm/large_language_model_provider_container.go:20]()`)

The initialization is driven by `InitializeLargeLanguageModelProvider` (`[pkg/llm/large_language_model_provider_container.go:29-57]()`), which dispatches to `initializeLargeLanguageModelProvider` (`[pkg/llm/large_language_model_provider_container.go:59-83]()`). Most HTTP-based LLM integrations share a common underlying implementation via `CommonHttpLargeLanguageModelProvider` (`[pkg/llm/provider/common/common_http_large_language_model_provider.go:26-31]()`) which executes requests defined by the `HttpLargeLanguageModelAdapter` interface (`[pkg/llm/provider/common/common_http_large_language_model_provider.go:18-24]()`).

Title: "LLM Integration Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_TextRec["Transaction_Text_Recognition"]
        NL_ReceiptRec["Receipt_Image_Recognition"]
        NL_Coding["Coding_Assistant"]
    end

    subgraph "Code_Entity_Space"
        Container["llm.LargeLanguageModelProviderContainer"]
        Init["llm.InitializeLargeLanguageModelProvider()"]
        OpenAI["openai.NewOpenAILargeLanguageModelProvider()"]
        Ollama["ollama.NewOllamaLargeLanguageModelProvider()"]
        LMStudio["lmstudio.NewLMStudioLargeLanguageModelProvider()"]
        CommonHTTP["common.CommonHttpLargeLanguageModelProvider"]
    end

    NL_TextRec --> Container
    NL_ReceiptRec --> Container
    NL_Coding --> Container

    Container --> Init
    Init --> OpenAI
    Init --> Ollama
    Init --> LMStudio

    OpenAI --> CommonHTTP
    Ollama --> CommonHTTP
    LMStudio --> CommonHTTP
```
Sources: `[pkg/llm/large_language_model_provider_container.go:16-110]`, `[pkg/llm/provider/common/common_http_large_language_model_provider.go:18-88]()`

---

## Storage Backend Integration

ezBookkeeping abstracts binary object storage for user avatars, custom icons, and transaction pictures via the `StorageContainer` (`[pkg/storage/storage_container.go:13-18]()`).

### Supported Storage Types

1. **Local Filesystem** (`settings.LocalFileSystemObjectStorageType` - `[pkg/storage/storage_container.go:169]()`)
2. **MinIO / S3** (`settings.MinIOStorageType` / `settings.S3StorageType` - `[pkg/storage/storage_container.go:171-174]()`)
3. **WebDAV** (`settings.WebDAVStorageType` - `[pkg/storage/storage_container.go:175-176]()`)

The function `InitializeStorageContainer` (`[pkg/storage/storage_container.go:25-58]()`) evaluates the configuration and assigns appropriate implementations to `avatarCurrentStorage`, `userCustomIconCurrentStorage`, and `transactionPictureCurrentStorage`.

For MinIO, `NewMinIOObjectStorage` (`[pkg/storage/minio_storage.go:24-65]()`) creates a `minio.Client` and ensures the destination bucket exists. For WebDAV, `NewWebDAVObjectStorage` (`[pkg/storage/webdav_storage.go:25-53]()`) configures an HTTP client with credentials and validates/creates the remote directory hierarchy using `PROPFIND` and `MKCOL` equivalents.

Sources: `[pkg/storage/storage_container.go:13-180]`, `[pkg/storage/minio_storage.go:24-65]`, `[pkg/storage/webdav_storage.go:25-53]()`

---

## SMTP Email Service

The SMTP service is used for dispatching verification emails, password reset tokens, and notifications.

The service layer embeds `ServiceUsingMailer` (`[pkg/services/base.go:67-70]()`), which exposes the `SendMail` function (`[pkg/services/base.go:73-75]()`). This delegates email transmission to the underlying mail container managed by the application core.

Sources: `[pkg/services/base.go:67-75]`, `[pkg/settings/setting.go:211-217]()`

---

## Proxy Configuration

Network communications with external APIs (OAuth2, LLM providers, WebDAV storage, Exchange Rate feeds) support granular proxy configuration:
- **WebDAV Proxy**: Managed via `WebDAVConfig` and instantiated in `NewWebDAVObjectStorage` (`[pkg/storage/webdav_storage.go:29]()`).
- **LLM Proxy**: Configured via `LLMConfig` and passed into `httpclient.NewHttpClient` inside `NewCommonHttpLargeLanguageModelProvider` (`[pkg/llm/provider/common/common_http_large_language_model_provider.go:86]()`).
- **Exchange Rates Proxy**: Configured via exchange rate settings and bound via `newCommonHttpExchangeRatesDataProvider` (`[pkg/exchangerates/common_http_exchange_rates_data_provider.go:108-113]()`).

Sources: `[pkg/llm/provider/common/common_http_large_language_model_provider.go:83-88]`, `[pkg/exchangerates/common_http_exchange_rates_data_provider.go:108-113]`, `[pkg/storage/webdav_storage.go:25-32]()`

---

# Page: Exchange Rate and Map Service Configuration

# Exchange Rate and Map Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/exchange_rates.go](pkg/api/exchange_rates.go)
- [pkg/exchangerates/bank_of_canada_datasource.go](pkg/exchangerates/bank_of_canada_datasource.go)
- [pkg/exchangerates/bank_of_israel_datasource.go](pkg/exchangerates/bank_of_israel_datasource.go)
- [pkg/exchangerates/bank_of_italy_datasource.go](pkg/exchangerates/bank_of_italy_datasource.go)
- [pkg/exchangerates/bank_of_italy_datasource_test.go](pkg/exchangerates/bank_of_italy_datasource_test.go)
- [pkg/exchangerates/bank_of_russia_datasource.go](pkg/exchangerates/bank_of_russia_datasource.go)
- [pkg/exchangerates/central_bank_of_argentina_datasource.go](pkg/exchangerates/central_bank_of_argentina_datasource.go)
- [pkg/exchangerates/central_bank_of_argentina_datasource_test.go](pkg/exchangerates/central_bank_of_argentina_datasource_test.go)
- [pkg/exchangerates/central_bank_of_hungary_datasource.go](pkg/exchangerates/central_bank_of_hungary_datasource.go)
- [pkg/exchangerates/central_bank_of_myanmar_datasource.go](pkg/exchangerates/central_bank_of_myanmar_datasource.go)
- [pkg/exchangerates/central_bank_of_uzbekistan_datasource.go](pkg/exchangerates/central_bank_of_uzbekistan_datasource.go)
- [pkg/exchangerates/common_http_exchange_rates_data_provider_test.go](pkg/exchangerates/common_http_exchange_rates_data_provider_test.go)
- [pkg/exchangerates/czech_national_bank_datasource.go](pkg/exchangerates/czech_national_bank_datasource.go)
- [pkg/exchangerates/danmarks_national_bank_datasource.go](pkg/exchangerates/danmarks_national_bank_datasource.go)
- [pkg/exchangerates/euro_central_bank_datasource.go](pkg/exchangerates/euro_central_bank_datasource.go)
- [pkg/exchangerates/exchange_rates_data_provider_container.go](pkg/exchangerates/exchange_rates_data_provider_container.go)
- [pkg/exchangerates/national_bank_of_belarus_datasource.go](pkg/exchangerates/national_bank_of_belarus_datasource.go)
- [pkg/exchangerates/national_bank_of_belarus_datasource_test.go](pkg/exchangerates/national_bank_of_belarus_datasource_test.go)
- [pkg/exchangerates/national_bank_of_georgia_datasource.go](pkg/exchangerates/national_bank_of_georgia_datasource.go)
- [pkg/exchangerates/national_bank_of_poland_datasource.go](pkg/exchangerates/national_bank_of_poland_datasource.go)
- [pkg/exchangerates/national_bank_of_romania_datasource.go](pkg/exchangerates/national_bank_of_romania_datasource.go)
- [pkg/exchangerates/national_bank_of_ukraine_datasource.go](pkg/exchangerates/national_bank_of_ukraine_datasource.go)
- [pkg/exchangerates/national_bank_of_ukraine_datasource_test.go](pkg/exchangerates/national_bank_of_ukraine_datasource_test.go)
- [pkg/exchangerates/norges_bank_datasource.go](pkg/exchangerates/norges_bank_datasource.go)
- [pkg/exchangerates/swiss_national_bank_datasource.go](pkg/exchangerates/swiss_national_bank_datasource.go)
- [pkg/middlewares/recovery.go](pkg/middlewares/recovery.go)
- [pkg/middlewares/request_log.go](pkg/middlewares/request_log.go)
- [pkg/models/exchange_rate.go](pkg/models/exchange_rate.go)
- [src/models/exchange_rate.ts](src/models/exchange_rate.ts)
- [src/views/base/ExchangeRatesPageBase.ts](src/views/base/ExchangeRatesPageBase.ts)
- [src/views/desktop/exchangerates/ListPage.vue](src/views/desktop/exchangerates/ListPage.vue)
- [src/views/desktop/insights/dialogs/ExplorerChangeDisplayOrderDialog.vue](src/views/desktop/insights/dialogs/ExplorerChangeDisplayOrderDialog.vue)
- [src/views/desktop/tags/dialog/TagGroupChangeDisplayOrderDialog.vue](src/views/desktop/tags/dialog/TagGroupChangeDisplayOrderDialog.vue)
- [src/views/desktop/transactions/list/dialogs/BatchAddDialog.vue](src/views/desktop/transactions/list/dialogs/BatchAddDialog.vue)
- [src/views/mobile/exchangerates/ListPage.vue](src/views/mobile/exchangerates/ListPage.vue)

</details>



This page details the server-side configuration, provider patterns, parsing logic, and reverse proxy mechanisms for exchange rate data sources and map service providers in ezBookkeeping. These subsystems enable multi-currency financial accounting and geographic location rendering for transactions.

---

## 1. Exchange Rate Data Sources

ezBookkeeping supports integration with numerous national central banks and custom rates. The active data source is configured via backend settings and initialized at startup.

### Supported Data Sources

| Constant (in `settings`) | Data Source Name | Base Currency |
|---|---|---|
| `CentralBankOfArgentinaDataSource` | Banco Central de la República Argentina | ARS |
| `NationalBankOfBelarusDataSource` | National Bank of Belarus | BYN |
| `BankOfCanadaDataSource` | Bank of Canada | CAD |
| `CzechNationalBankDataSource` | Czech National Bank | CZK |
| `DanmarksNationalbankDataSource` | Danmarks Nationalbank | DKK |
| `EuroCentralBankDataSource` | European Central Bank | EUR |
| `NationalBankOfGeorgiaDataSource` | National Bank of Georgia | GEL |
| `CentralBankOfHungaryDataSource` | Central Bank of Hungary | HUF |
| `BankOfIsraelDataSource` | Bank of Israel | ILS |
| `BankOfItalyDataSource` | Bank of Italy | EUR |
| `NationalBankOfKazakhstanDataSource` | National Bank of Kazakhstan | KZT |
| `CentralBankOfMalaysiaDataSource` | Central Bank of Malaysia | MYR |
| `CentralBankOfMyanmarDataSource` | Central Bank of Myanmar | MMK |
| `NorgesBankDataSource` | Norges Bank | NOK |
| `NationalBankOfPolandDataSource` | National Bank of Poland | PLN |
| `NationalBankOfRomaniaDataSource` | National Bank of Romania | RON |
| `BankOfRussiaDataSource` | Bank of Russia | RUB |
| `SwissNationalBankDataSource` | Swiss National Bank | CHF |
| `NationalBankOfUkraineDataSource` | National Bank of Ukraine | UAH |
| `CentralBankOfUzbekistanDataSource` | Central Bank of Uzbekistan | UZS |
| `UserCustomExchangeRatesDataSource` | User Custom | User-defined |

Sources: [pkg/api/exchange_rates.go:31-40](), [pkg/exchangerates/euro_central_bank_datasource.go:22-26](), [pkg/exchangerates/national_bank_of_poland_datasource.go:23-28](), [pkg/exchangerates/exchange_rates_data_provider_container.go:23-87]()

### Implementation Architecture

The exchange rate subsystem abstracts data fetching and parsing through the `ExchangeRatesDataProviderContainer` and the `HttpExchangeRatesDataSource` interface implementations.

Title: Exchange Rate Provider Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "ActiveDataSourceConfig"["Active Exchange Rate Configuration Setting"]
        "LatestRatesRetrieval"["Client Request for Latest Rates"]
    end

    subgraph "CodeEntitySpace"
        ERDPC[("exchangerates.Container")]
        ERDP["exchangerates.ExchangeRatesDataProvider"]
        CHEDP["exchangerates.CommonHttpExchangeRatesDataProvider"]
        HEDS["exchangerates.HttpExchangeRatesDataSource"]
        ECBDS["exchangerates.EuroCentralBankDataSource"]
        NBRDS["exchangerates.NationalBankOfRomaniaDataSource"]
        NBGDS["exchangerates.NationalBankOfGeorgiaDataSource"]
        NBPDS["exchangerates.NationalBankOfPolandDataSource"]
        BOIDS["exchangerates.BankOfIsraelDataSource"]
        CBADS["exchangerates.CentralBankOfArgentinaDataSource"]
        API["api.ExchangeRatesApi"]
    end

    "LatestRatesRetrieval" --> API
    API -->|"GetLatestExchangeRates(c, uid, config)"| ERDPC
    "ActiveDataSourceConfig" -->|"determines container active provider"| ERDPC
    ERDPC -->|"current"| ERDP
    ERDP -.->|"implemented by"| CHEDP
    CHEDP -->|"source"| HEDS
    HEDS -.->|"implemented by"| ECBDS
    HEDS -.->|"implemented by"| NBRDS
    HEDS -.->|"implemented by"| NBGDS
    HEDS -.->|"implemented by"| NBPDS
    HEDS -.->|"implemented by"| BOIDS
    HEDS -.->|"implemented by"| CBADS
    CHEDP -->|"BuildRequests()"| HEDS
    CHEDP -->|"Parse()"| HEDS
```
Sources: [pkg/api/exchange_rates.go:31-40](), [pkg/exchangerates/euro_central_bank_datasource.go:31-149](), [pkg/exchangerates/national_bank_of_romania_datasource.go:30-180](), [pkg/exchangerates/national_bank_of_georgia_datasource.go:27-152](), [pkg/exchangerates/national_bank_of_poland_datasource.go:32-170](), [pkg/exchangerates/bank_of_israel_datasource.go:31-168](), [pkg/exchangerates/central_bank_of_argentina_datasource.go:35-180](), [pkg/exchangerates/exchange_rates_data_provider_container.go:23-99]()

### API Handling and User Custom Rates

Exchange rate interactions are exposed via REST API endpoints handled by `ExchangeRatesApi`:
- **`LatestExchangeRateHandler`**: Fetches the latest exchange rates for the current user context via `exchangerates.Container.GetLatestExchangeRates` [pkg/api/exchange_rates.go:31-40]().
- **`UserCustomExchangeRateUpdateHandler`**: Binds JSON payloads (`models.UserCustomExchangeRateUpdateRequest`) to update user-specific custom rates, ensuring the target currency is not the user's default currency [pkg/api/exchange_rates.go:42-73]().
- **`UserCustomExchangeRateDeleteHandler`**: Deletes user custom exchange rates [pkg/api/exchange_rates.go:75-106]().

Sources: [pkg/api/exchange_rates.go:14-106]()

---

## 2. Map Service Providers

ezBookkeeping supports multiple map providers, routing requests through server-side reverse proxies to conceal API credentials and standardize client requests.

### Supported Map Providers

- **OpenStreetMap** (`OpenStreetMapProvider`)
- **TomTom** (`TomTomMapProvider`)
- **TianDiTu** (`TianDiTuProvider`)
- **Custom** (`CustomProvider`)
- **Google Maps** (`GoogleMapProvider`)
- **Baidu Maps** (`BaiduMapProvider`)
- **Amap / Gaode** (`AmapProvider`)

Sources: [pkg/api/exchange_rates.go:1-15]()

### Map Proxy Architecture

Title: Map Proxy Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "ClientTileRequest"["Incoming Map Tile HTTP Request"]
        "ClientAnnotationRequest"["Incoming Map Annotation Request"]
    end

    subgraph "CodeEntitySpace"
        MTIPH["api.MapTileImageProxyHandler"]
        MAIPH["api.MapAnnotationImageProxyHandler"]
        MIPH["api.mapImageProxyHandler"]
        RP["httputil.ReverseProxy"]
        Config["settings.Config"]
    end

    "ClientTileRequest" --> MTIPH
    "ClientAnnotationRequest" --> MAIPH
    MTIPH --> MIPH
    MAIPH --> MIPH
    MIPH -->|"initializes"| RP
    MIPH -->|"reads configuration"| Config
    MIPH -->|"Director rewrite func"| RP
```
Sources: [pkg/api/exchange_rates.go:1-15]()

---

## 3. Technical Implementation Details

### Data Parsing Logic

- **Euro Central Bank**: Decodes daily XML feeds (`eurofxref-daily.xml`) into `EuroCentralBankExchangeRateData`, validating currencies against `validators.AllCurrencyNames` and parsing times in the `Europe/Berlin` timezone [pkg/exchangerates/euro_central_bank_datasource.go:35-149]().
- **National Bank of Romania**: Parses XML files via `xml.NewDecoder` using character set label readers (`charset.NewReaderLabel`), adjusting rates via multipliers (`unit / rate`) [pkg/exchangerates/national_bank_of_romania_datasource.go:36-180]().
- **National Bank of Poland**: Parses XML data from two URLs (`nationalBankOfPolandDailyExchangeRateUrl` and `nationalBankOfPolandInconvertibleCurrencyExchangeRateUrl`) into `NationalBankOfPolandExchangeRateData`. It then converts the rates by taking the reciprocal (`1 / rate`) because the API provides rates relative to PLN [pkg/exchangerates/national_bank_of_poland_datasource.go:37-170]().
- **National Bank of Georgia**: Parses JSON data into `NationalBankOfGeorgiaExchangeRates`. It calculates the final rate by dividing the quantity by the rate (`e.Quantity / e.Rate`) [pkg/exchangerates/national_bank_of_georgia_datasource.go:32-152]().
- **Bank of Israel**: Parses XML data into `BankOfIsraelExchangeRateData`. It calculates the final rate by dividing the unit by the rate (`unit / rate`) [pkg/exchangerates/bank_of_israel_datasource.go:36-168]().
- **Central Bank of Argentina**: Parses JSON data into `CentralBankOfArgentinaExchangeRateData`. It extracts a per-unit quantity from the `descripcion` field using a regular expression (`centralBankOfArgentinaPerUnitQuantityPattern`) and calculates the final rate as `unit / e.ARSQuoteRate` [pkg/exchangerates/central_bank_of_argentina_datasource.go:40-180]().
- **National Bank of Ukraine**: Parses JSON data into `NationalBankOfUkraineExchangeRates` arrays, calculating the reciprocal rate using units and amounts (`e.Quantity / e.Rate`) [pkg/exchangerates/national_bank_of_ukraine_datasource.go:33-150]().

Sources: [pkg/exchangerates/euro_central_bank_datasource.go:35-149](), [pkg/exchangerates/national_bank_of_romania_datasource.go:36-180](), [pkg/exchangerates/national_bank_of_poland_datasource.go:37-170](), [pkg/exchangerates/national_bank_of_georgia_datasource.go:32-152](), [pkg/exchangerates/bank_of_israel_datasource.go:36-168](), [pkg/exchangerates/central_bank_of_argentina_datasource.go:40-180](), [pkg/exchangerates/national_bank_of_ukraine_datasource.go:33-150]()

### User Custom Exchange Rates Model

User-defined rates are persisted using an integer precision factor (`UserCustomExchangeRateFactorInDatabase` equal to `100,000,000`) [pkg/models/exchange_rate.go:9-19]().
- Model conversion functions (`ToLatestExchangeRate` and `ToUserCustomExchangeRateUpdateResponse`) translate raw database integer rates into formatted view-objects [pkg/models/exchange_rate.go:54-73]().
- `CreateUserCustomExchangeRate` handles scaling relative to the base currency rate [pkg/models/exchange_rate.go:75-98]().

Sources: [pkg/models/exchange_rate.go:9-98]()

---

## 4. Frontend Integration

Frontend views consume exchange rates and map proxy configurations via stores and base components:
- **`useExchangeRatesPageBase`**: Manages base currency selection, base amount inputs, and local conversion computations [src/views/desktop/exchangerates/ListPage.vue:28-46]().
- **`ListPage.vue` (Desktop & Mobile)**: Renders the exchange rate table, data source metadata links, and custom rate management triggers [src/views/desktop/exchangerates/ListPage.vue:1-57]().

Sources: [src/views/desktop/exchangerates/ListPage.vue:1-57]()

---

# Page: Frontend Settings Exposure

# Frontend Settings Exposure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)
- [src/consts/cache.ts](src/consts/cache.ts)
- [src/consts/file.ts](src/consts/file.ts)
- [src/core/cache.ts](src/core/cache.ts)
- [src/lib/cache.ts](src/lib/cache.ts)
- [src/sw.ts](src/sw.ts)
- [src/views/base/settings/AppBrowserCacheSettingPageBase.ts](src/views/base/settings/AppBrowserCacheSettingPageBase.ts)
- [src/views/mobile/settings/BrowserCacheSettingPage.vue](src/views/mobile/settings/BrowserCacheSettingPage.vue)

</details>



## Purpose and Scope

ezBookkeeping exposes a subset of server configuration to the frontend via a dynamically generated JavaScript file (`server_settings.js`). The `ServerSettingsApi` `pkg/api/server_settings.go` transforms backend `Config` fields into a global JavaScript object (`window.EZBOOKKEEPING_SERVER_SETTINGS`) that frontend code accesses through typed TypeScript helpers.

This selective exposure enables:
- **Feature toggling**: Dynamically enabling or disabling UI elements for user registration, OAuth2, and AI features based on server capability.
- **Third-party API configuration**: Providing necessary keys for map providers (Google, Baidu, Amap) and identifying the active OAuth2 provider.
- **Security-conscious API handling**: Determining whether the frontend should request map tiles directly or use the backend proxy.

Sources: [pkg/api/server_settings.go:23-25](), [pkg/settings/setting.go:232-334]()

---

## Architecture Overview

The settings exposure system follows a generation-consumption pattern where backend configuration is transformed into a JavaScript global variable that frontend code can access through typed helper functions.

### Configuration to Frontend Exposure Flow

```mermaid
graph TB
    subgraph "ConfigSource ["Configuration Source"]"
        INI["ezbookkeeping.ini"]
        ENV["Environment Variables"]
    end
    
    subgraph "BackendConfig ["Backend Configuration"]"
        LoadConfiguration["LoadConfiguration()<br/>pkg/settings/setting.go"]
        ConfigStruct["Config struct<br/>pkg/settings/setting.go"]
        Container["settings.Container<br/>pkg/settings/setting_container.go"]
    end
    
    subgraph "JSGeneration ["JavaScript Generation"]"
        ServerSettingsApi["ServerSettingsApi<br/>pkg/api/server_settings.go"]
        Handler["ServerSettingsJavascriptHandler()<br/>pkg/api/server_settings.go"]
        Builder["strings.Builder"]
        AppendMethods["appendBooleanSetting()<br/>appendStringSetting()<br/>appendIntegerSetting()"]
    end
    
    subgraph "FrontendConsumption ["Frontend Consumption"]"
        JSResponse["HTTP Response<br/>server_settings.js"]
        GlobalVar["window.EZBOOKKEEPING_SERVER_SETTINGS"]
    end
    
    INI --> LoadConfiguration
    ENV --> LoadConfiguration
    LoadConfiguration --> ConfigStruct
    ConfigStruct --> Container
    Container --> ServerSettingsApi
    
    ServerSettingsApi --> Handler
    Handler --> Builder
    Builder --> AppendMethods
    AppendMethods --> JSResponse
    
    JSResponse --> GlobalVar
```

Sources: [pkg/api/server_settings.go:37-149](), [pkg/settings/setting.go:232-334](), [pkg/settings/setting_container.go:4-21](), [cmd/webserver.go:148]()

---

## JavaScript Generation Process

### ServerSettingsApi Structure

`ServerSettingsApi` `pkg/api/server_settings.go` embeds `ApiUsingConfig` to access the current `Config` instance. The primary method is `ServerSettingsJavascriptHandler()`. The server also uses an in-memory cache for this endpoint to improve performance, managed via `persistence.NewInMemoryStore` `cmd/webserver.go`.

### API Structure

```mermaid
graph LR
    ServerSettingsApi["ServerSettingsApi<br/>pkg/api/server_settings.go"]
    ApiUsingConfig["ApiUsingConfig<br/>pkg/api/base.go"]
    Container["settings.Container<br/>pkg/settings/setting_container.go"]
    CurrentConfig["CurrentConfig() *Config<br/>pkg/api/base.go"]
    
    ServerSettingsApi -->|embeds| ApiUsingConfig
    ApiUsingConfig -->|accesses| Container
    ApiUsingConfig -->|provides| CurrentConfig
```

Sources: [pkg/api/server_settings.go:23-34](), [pkg/settings/setting_container.go:4-21](), [cmd/webserver.go:134-148]()

### Generation Algorithm

`ServerSettingsJavascriptHandler()` `pkg/api/server_settings.go` builds JavaScript code dynamically by mapping internal `Config` fields to abbreviated keys for the frontend.

**Steps:**

1.  **Retrieve Config**: Get the current active configuration using `a.CurrentConfig()` `pkg/api/server_settings.go`.
2.  **Initialize Builder**: Create a `strings.Builder` and write the global variable header `pkg/api/server_settings.go`.
3.  **Conditional Appending**: Use specific helper methods (e.g., `appendBooleanSetting`) to write keys like `a` (Internal Auth), `o` (OAuth2), and `p` (Pictures) `pkg/api/server_settings.go`.
4.  **Finalize**: Return the builder content as a byte slice `pkg/api/server_settings.go`.

**Generated Header Format:**
The header uses the `||=` pattern to ensure the variable is initialized without overwriting if it already exists:
`window.EZBOOKKEEPING_SERVER_SETTINGS=window.EZBOOKKEEPING_SERVER_SETTINGS||{};` `pkg/api/server_settings.go`

Sources: [pkg/api/server_settings.go:37-149](), [pkg/api/server_settings.go:13-16]()

### Setting Appender Methods

The `ServerSettingsApi` provides specialized methods to format Go types into JavaScript-compatible syntax.

| Method | Definition | Behavior |
| :--- | :--- | :--- |
| `appendBooleanSetting` | [pkg/api/server_settings.go:182-195]() | Outputs `0` or `1` for the given boolean. |
| `appendStringSetting` | [pkg/api/server_settings.go:151-160]() | Outputs a quoted string value. |
| `appendIntegerSetting` | [pkg/api/server_settings.go:197-204]() | Outputs a numeric value without quotes. |
| `appendMultiLanguageTipSetting` | [pkg/api/server_settings.go:162-180]() | Outputs a nested JS object containing language tags as keys. |

**String Encoding**: The `appendEncodedString` method `pkg/api/server_settings.go` handles character escaping for backslashes, single quotes, and control characters (newline, tab, etc.) to prevent syntax errors in the generated script.

Sources: [pkg/api/server_settings.go:151-239]()

---

## Exposed Settings Reference

### Settings Key Mapping

Settings are exposed using abbreviated keys to minimize payload size and provide a layer of abstraction.

| Key | Type | Configuration Source | Purpose |
| :--- | :--- | :--- | :--- |
| `a` | Boolean | `EnableInternalAuth` | Internal username/password auth status `pkg/api/server_settings.go`. |
| `o` | Boolean | `EnableOAuth2Login` | OAuth2 login availability `pkg/api/server_settings.go`. |
| `r` | Boolean | `EnableUserRegister` | Whether new users can sign up `pkg/api/server_settings.go`. |
| `p` | Boolean | `EnableTransactionPictures` | Global toggle for picture attachments `pkg/api/server_settings.go`. |
| `m` | String | `MapProvider` | Active map service (e.g., `openstreetmap`) `pkg/api/server_settings.go`. |
| `mp` | Boolean | `EnableMapDataFetchProxy` | If `true`, frontend uses server proxy for map tiles `pkg/api/server_settings.go`. |
| `llmtr` | Boolean | `TransactionFromAITextRecognition` | AI-powered text scanning availability `pkg/api/server_settings.go`. |
| `llmir` | Boolean | `TransactionFromAIImageRecognition` | AI-powered receipt scanning availability `pkg/api/server_settings.go`. |
| `mcp` | Boolean | `EnableMCPServer` | Whether the Model Context Protocol server is enabled `pkg/api/server_settings.go`. |
| `errt` | Integer | `ExchangeRatesRequestTimeout` | Timeout for currency data fetching `pkg/api/server_settings.go`. |

Sources: [pkg/api/server_settings.go:37-149](), [conf/ezbookkeeping.ini:1-170]()

---

## Security Considerations

### API Key Protection via Proxy

A critical security feature is the conditional exposure of API keys for map providers. If the backend proxy is enabled, the API keys are **not** sent to the frontend.

**Logic Example (TomTom):**
```go
if config.MapProvider == settings.TomTomMapProvider && config.TomTomMapAPIKey != "" && !config.EnableMapDataFetchProxy {
    a.appendStringSetting(builder, "tmak", config.TomTomMapAPIKey)
}
```
In this snippet from `pkg/api/server_settings.go`, the `tmak` key is only appended if `EnableMapDataFetchProxy` is `false`.

**Map Proxy Implementation**:
When `mp` (proxy) is enabled, the frontend requests tiles from the backend's `MapTileImageProxyHandler` `pkg/api/map_image_proxies.go`, which injects the API key server-side before forwarding the request to the provider. The proxy uses an `http.Transport` initialized with the configured proxy URL `pkg/api/map_image_proxies.go`.

Sources: [pkg/api/server_settings.go:110-112](), [pkg/api/map_image_proxies.go:42-86]()

### Sensitive Data Scrubbing
During system initialization in `initializeSystem` `cmd/initializer.go`, the `getConfigWithoutSensitiveData` function `cmd/initializer.go` is used to create a loggable version of the configuration where passwords, secret keys, and API tokens are replaced with `****`. This prevents sensitive data from leaking into server logs while still allowing verification of other configuration parameters.

Specifically, it scrubs:
- Database passwords
- SMTP passwords
- MinIO secret keys
- System secret keys
- LLM API keys for all providers (OpenAI, Anthropic, Google AI, etc.)

Sources: [cmd/initializer.go:165-222](), [cmd/initializer.go:22-163]()

---

## Data Flow: End-to-End Example

### Amap Security Verification Flow

This flow shows how the server informs the frontend of the security method required for Amap (AutoNavi).

```mermaid
sequenceDiagram
    participant INI as ezbookkeeping.ini
    participant Backend as ServerSettingsApi_Go
    participant JS as server_settings_js
    participant Frontend as Browser_Environment
    
    Note over INI: amap_security_verification_method = plain_text
    Note over INI: amap_application_secret = secret_val
    
    Backend->>Backend: ServerSettingsJavascriptHandler()
    Backend->>Backend: appendStringSetting("amsv", "plain_text")
    Backend->>Backend: appendStringSetting("amas", "secret_val")
    
    Backend->>JS: window.EZB...['amsv']='plain_text';<br/>window.EZB...['amas']='secret_val';
    
    Note over Frontend: Application Init
    Frontend->>Frontend: Read window.EZBOOKKEEPING_SERVER_SETTINGS
```

Sources: [pkg/api/server_settings.go:126-140](), [pkg/settings/setting.go:139-143]()

---

## Browser Cache and Service Worker Settings

The frontend leverages browser caching and Service Workers to optimize performance and provide offline capabilities. These settings are managed both by the server and the frontend.

### Service Worker Registration and Caching Strategy

The `src/sw.ts` file, compiled into `sw.js` and managed by Workbox, acts as the Service Worker. It uses different caching strategies for various assets:
- **Precache**: Caches essential application files during installation.
- **Runtime Cache**: Caches dynamically requested assets.
- **Specific Caches**:
    - Resource files cache (`SW_ASSETS_CACHE_NAME`) `src/consts/cache.ts`
    - Application code cache (`SW_CODE_CACHE_NAME`) `src/consts/cache.ts`
    - Map data cache (`SW_MAP_CACHE_NAME`) `src/consts/cache.ts`
    - User-uploaded icons cache (`SW_CUSTOM_ICON_CACHE_NAME`) `src/consts/cache.ts`
    - Temporary sharing data cache (`SW_SHARE_CACHE_NAME`) `src/consts/cache.ts`

The backend serves `sw.js` directly and registers related Workbox scripts.

Sources: [src/sw.ts:1-202](), [cmd/webserver.go:103](), [cmd/webserver.go:147](), [src/consts/cache.ts:3-7]()

### Dynamic Cache Expiration

The Service Worker allows for dynamic control over cache entry expiration based on `maxEntries` and `maxAgeMilliseconds` via `DynamicExpirationPlugin` `src/sw.ts`. 

The frontend can update the map cache configuration by sending a message to the Service Worker using `SW_MESSAGE_TYPE_UPDATE_MAP_CACHE_CONFIG` `src/consts/cache.ts`. The `doUpdateMapCacheExpiration` function `src/lib/cache.ts` handles this communication.

Sources: [src/sw.ts:18-153](), [src/consts/cache.ts:9](), [src/lib/cache.ts:42-80]()

### Cache Management in Frontend

The `BrowserCacheSettingPage.vue` `src/views/mobile/settings/BrowserCacheSettingPage.vue` and `AppBrowserCacheSettingPageBase.ts` `src/views/base/settings/AppBrowserCacheSettingPageBase.ts` provide UI and logic for users to manage browser caches.

Key functionalities include:
- **Displaying Cache Statistics**: `loadBrowserCacheStatistics` `src/lib/cache.ts` gathers information about the size of different caches (precache, runtime, code, assets, map, custom icons).
- **Configuring Map Cache Expiration**: Users can set the expiration time for map data cache, which then communicates with the Service Worker to update its settings `src/views/base/settings/AppBrowserCacheSettingPageBase.ts`.
- **Configuring Exchange Rates Data Cache Expiration**: Users can set the expiration time for exchange rates data, which triggers `removeExpiredExchangeRates` `src/views/base/settings/AppBrowserCacheSettingPageBase.ts` in the exchange rates store.
- **Clearing Caches**: Functions like `clearApplicationCodeCache`, `clearMapDataCache`, `clearCustomIconCache`, and `clearAllBrowserCaches` `src/views/base/settings/AppBrowserCacheSettingPageBase.ts` allow users to selectively or entirely clear cached data.

Sources: [src/views/mobile/settings/BrowserCacheSettingPage.vue:1-104](), [src/views/base/settings/AppBrowserCacheSettingPageBase.ts:1-125](), [src/lib/cache.ts:144-178](), [src/views/base/settings/AppBrowserCacheSettingPageBase.ts:55-63](), [src/views/base/settings/AppBrowserCacheSettingPageBase.ts:69-72](), [src/views/base/settings/AppBrowserCacheSettingPageBase.ts:119-122]()

### Browser Cache Management Flow

```mermaid
graph TD
    User["UserInteraction"]
    AppBase["AppBrowserCacheSettingPageBase_ts"]
    CacheLib["cache_ts"]
    ServiceWorker["sw_ts"]
    BrowserCaches["BrowserCacheStorage"]
    ExchangeRatesStore["exchangeRates_ts"]

    User -- "View Cache Stats" --> AppBase
    AppBase -- "loadCacheStatistics()" --> CacheLib
    CacheLib -- "loadBrowserCacheStatistics()" --> ServiceWorker
    ServiceWorker -- "Accesses" --> BrowserCaches
    CacheLib -- "getCacheTotalSize()" --> BrowserCaches
    AppBase -- "getExchangeRatesCacheSize()" --> ExchangeRatesStore
    CacheLib --> AppBase -- "Display Statistics" --> User

    User -- "Change Map Cache Expiration" --> AppBase
    AppBase -- "setMapCacheExpiration()" --> CacheLib
    CacheLib -- "updateMapCacheExpiration()" --> ServiceWorker
    ServiceWorker -- "Updates DynamicExpirationPlugin" --> ServiceWorker
    ServiceWorker -- "Manages" --> BrowserCaches

    User -- "Change Exchange Rates Cache Expiration" --> AppBase
    AppBase -- "setExchangeRatesDataCacheExpiration()" --> ExchangeRatesStore
    ExchangeRatesStore -- "removeExpiredExchangeRates()" --> ExchangeRatesStore
    ExchangeRatesStore -- "Updates" --> BrowserCaches

    User -- "Clear Specific Cache" --> AppBase
    AppBase -- "clearApplicationCodeCache()" --> CacheLib
    AppBase -- "clearMapDataCache()" --> CacheLib
    AppBase -- "clearCustomIconCache()" --> CacheLib
    CacheLib -- "Deletes from" --> BrowserCaches

    User -- "Clear All Caches" --> AppBase
    AppBase -- "clearAllBrowserCaches()" --> CacheLib
    CacheLib -- "Deletes all from" --> BrowserCaches
    AppBase -- "resetLatestExchangeRates()" --> ExchangeRatesStore
```

Sources: [src/views/mobile/settings/BrowserCacheSettingPage.vue:1-104](), [src/views/base/settings/AppBrowserCacheSettingPageBase.ts:1-125](), [src/lib/cache.ts:42-80](), [src/lib/cache.ts:144-178](), [src/views/base/settings/AppBrowserCacheSettingPageBase.ts:55-63](), [src/views/base/settings/AppBrowserCacheSettingPageBase.ts:69-72]()

---

# Page: MCP and AI Integration

# MCP and AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pkg/api/model_context_protocols.go](pkg/api/model_context_protocols.go)
- [pkg/api/oauth2_authentications.go](pkg/api/oauth2_authentications.go)
- [pkg/api/user_app_cloud_settings.go](pkg/api/user_app_cloud_settings.go)
- [pkg/api/user_external_auths.go](pkg/api/user_external_auths.go)
- [pkg/mcp/add_transaction_tool_handler.go](pkg/mcp/add_transaction_tool_handler.go)
- [pkg/mcp/handler.go](pkg/mcp/handler.go)
- [pkg/mcp/mcp_container.go](pkg/mcp/mcp_container.go)
- [pkg/mcp/model_context_protocol.go](pkg/mcp/model_context_protocol.go)
- [pkg/mcp/query_all_accounts_balance_tool_handler.go](pkg/mcp/query_all_accounts_balance_tool_handler.go)
- [pkg/mcp/query_all_accounts_tool_handler.go](pkg/mcp/query_all_accounts_tool_handler.go)
- [pkg/mcp/query_all_transaction_categories_tool_handler.go](pkg/mcp/query_all_transaction_categories_tool_handler.go)
- [pkg/mcp/query_all_transaction_tags_tool_handler.go](pkg/mcp/query_all_transaction_tags_tool_handler.go)
- [pkg/mcp/query_latest_exchange_rates_tool_handler.go](pkg/mcp/query_latest_exchange_rates_tool_handler.go)
- [pkg/mcp/query_transactions_tool_handler.go](pkg/mcp/query_transactions_tool_handler.go)
- [pkg/services/user_app_cloud_settings.go](pkg/services/user_app_cloud_settings.go)
- [skills/ezbookkeeping/SKILL.md](skills/ezbookkeeping/SKILL.md)
- [skills/ezbookkeeping/scripts/ebktools.ps1](skills/ezbookkeeping/scripts/ebktools.ps1)
- [skills/ezbookkeeping/scripts/ebktools.sh](skills/ezbookkeeping/scripts/ebktools.sh)
- [templates/prompt/batch_receipt_image_recognition.tmpl](templates/prompt/batch_receipt_image_recognition.tmpl)
- [templates/prompt/batch_transaction_text_recognition.tmpl](templates/prompt/batch_transaction_text_recognition.tmpl)
- [templates/prompt/receipt_image_recognition.tmpl](templates/prompt/receipt_image_recognition.tmpl)
- [templates/prompt/transaction_text_recognition.tmpl](templates/prompt/transaction_text_recognition.tmpl)

</details>



This page documents the Model Context Protocol (MCP) server integration and Large Language Model (LLM) features in ezBookkeeping. These subsystems allow AI assistants to securely interact with user financial data, perform automated receipt and text recognition, and execute shell-based operations via tool wrappers.

## Model Context Protocol (MCP) Integration

The MCP implementation exposes ezBookkeeping capabilities to external AI clients (such as Claude Desktop or other MCP-compatible assistants) using a standardized JSON-RPC 2.0 communication protocol over HTTP.

### Architecture and Data Flow

The MCP server is routed and handled via `api.ModelContextProtocolAPI` (`[pkg/api/model_context_protocols.go:19-42]`). Incoming requests are parsed and dispatched through `mcp.MCPContainer` (`[pkg/mcp/mcp_container.go:17-29]`), which looks up registered tool handlers and delegates execution to the internal service layer (`[pkg/mcp/mcp_container.go:40-63]`).

Title: MCP Tool Execution Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AI_Assistant["AI Assistant"] -->|"JSON-RPC Call"| MCP_Client["MCP Client"]
    end

    subgraph "Code_Entity_Space"
        MCP_Client -->|"POST /api/mcp"| ModelContextProtocolAPI["api.ModelContextProtocolAPI"]
        ModelContextProtocolAPI -->|"HandleTool()"| MCPContainer["mcp.MCPContainer"]
        MCPContainer -->|"handleTool()"| MCPToolHandler["mcp.MCPToolHandler"]
        
        subgraph "pkg/services"
            MCPToolHandler -->|"GetAccountService()"| AccountService["services.AccountService"]
            MCPToolHandler -->|"GetTransactionService()"| TransactionService["services.TransactionService"]
            MCPToolHandler -->|"GetTransactionCategoryService()"| TransactionCategoryService["services.TransactionCategoryService"]
            MCPToolHandler -->|"GetTransactionTagService()"| TransactionTagService["services.TransactionTagService"]
            MCPToolHandler -->|"GetExchangeRateService()"| ExchangeRateService["services.ExchangeRateService"]
        end
        
        AccountService -->|"Xorm Session"| DB_Store["Database Store"]
        TransactionService -->|"Xorm Session"| DB_Store
        TransactionCategoryService -->|"Xorm Session"| DB_Store
        TransactionTagService -->|"Xorm Session"| DB_Store
        ExchangeRateService -->|"Xorm Session"| DB_Store
    end

    DB_Store -->|"models.Account / Transaction"| MCPToolHandler
    MCPToolHandler -->|"MCPTextContent"| MCPContainer
    MCPContainer -->|"MCPCallToolResponse"| ModelContextProtocolAPI
    ModelContextProtocolAPI -->|"JSON-RPC Response"| MCP_Client
```
Sources: `[pkg/api/model_context_protocols.go:19-42]`, `[pkg/mcp/mcp_container.go:37-60]`, `[pkg/mcp/add_transaction_tool_handler.go:68-152]`

### Available Tools

The system registers tools managed by `mcp.MCPContainer` and exposed via the `MCPToolHandler` interface. Each handler uses reflection (`jsonschema.Reflector`) to generate JSON schemas (`[pkg/mcp/mcp_container.go:154-177]`).

| Tool Name | Implementation Struct | Description |
| :--- | :--- | :--- |
| `add_transaction` | `mcpAddTransactionToolHandler` | Creates a new income, expense, or transfer transaction (`[pkg/mcp/add_transaction_tool_handler.go:44-56]`). |
| `query_transactions` | `mcpQueryTransactionsToolHandler` | Searches transactions with time, category, account, and keyword filters (`[pkg/mcp/query_transactions_tool_handler.go:55-67]`). |
| `query_all_accounts` | `mcpQueryAllAccountsToolHandler` | Lists all available accounts (`[pkg/mcp/mcp_container.go:76-76]`). |
| `query_all_accounts_balance` | `mcpQueryAllAccountsBalanceToolHandler` | Retrieves current balances for all accounts (`[pkg/mcp/mcp_container.go:77-77]`). |
| `query_all_transaction_categories` | `mcpQueryAllTransactionCategoriesToolHandler` | Lists transaction categories (`[pkg/mcp/mcp_container.go:78-78]`). |
| `query_all_transaction_tags` | `mcpQueryAllTransactionTagsToolHandler` | Lists available transaction tags (`[pkg/mcp/mcp_container.go:79-79]`). |
| `query_latest_exchange_rates` | `mcpQueryLatestExchangeRatesToolHandler` | Retrieves current currency exchange rates (`[pkg/mcp/mcp_container.go:80-80]`). |

Sources: `[pkg/mcp/mcp_container.go:65-86]`, `[pkg/mcp/add_transaction_tool_handler.go:44-66]`, `[pkg/mcp/query_transactions_tool_handler.go:55-77]`

### Security and Authentication

MCP access relies on standard user authentication and feature restrictions:
- **Authentication**: Requests must carry a valid token. `api.ModelContextProtocolAPI` parses claims and identifies the user via `c.GetCurrentUid()` (`[pkg/api/model_context_protocols.go:56-56]`).
- **Authorization**: The system verifies whether the user has `USER_FEATURE_RESTRICTION_TYPE_MCP_ACCESS`. If restricted, `api.ModelContextProtocolAPI` rejects the action (`[pkg/api/model_context_protocols.go:64-66]`).
- **Dry Run Support**: The `add_transaction` handler accepts a `DryRun` boolean in `mcp.MCPAddTransactionRequest` to validate parameters and account mappings without persisting records (`[pkg/mcp/add_transaction_tool_handler.go:23-34]`).

Sources: `[pkg/api/model_context_protocols.go:56-87]`, `[pkg/mcp/add_transaction_tool_handler.go:23-34]`

## AI Transaction Recognition

ezBookkeeping integrates with LLMs to extract structured financial data from raw text inputs (SMS, notifications) and receipt images.

### Recognition Features

- **Text Recognition**: Uses `templates/prompt/transaction_text_recognition.tmpl` to parse single transaction notifications into JSON.
- **Receipt Recognition**: Passes base64-encoded image data to the LLM using `templates/prompt/receipt_image_recognition.tmpl` (`[templates/prompt/receipt_image_recognition.tmpl:9-22]`).
- **Batch Processing**: Supports multi-item or multi-transaction text/receipt recognition via batch prompt templates (`templates/prompt/batch_transaction_text_recognition.tmpl`, `templates/prompt/batch_receipt_image_recognition.tmpl`).
- **Dynamic Context Injection**: Templates are populated with user-specific context such as `AllExpenseCategoryNames`, `AllIncomeCategoryNames`, `AllTransferCategoryNames`, `AllAccountNames`, `AllTagNames`, and `CurrentDateTime` (`[templates/prompt/receipt_image_recognition.tmpl:33-48]`).

Sources: `[templates/prompt/receipt_image_recognition.tmpl:9-48]`, `[templates/prompt/batch_transaction_text_recognition.tmpl:9-25]`

## AI Skills and Shell Integration

For AI agent environments that interact through command-line execution (e.g., Open Interpreter, Roo Code), ezBookkeeping provides command-line wrapper scripts in `skills/ezbookkeeping/scripts/`.

### ebktools.sh / ebktools.ps1

These scripts wrap the ezBookkeeping REST API (`[skills/ezbookkeeping/scripts/ebktools.sh:1-12]`, `[skills/ezbookkeeping/scripts/ebktools.ps1:1-24]`). They utilize an `API_CONFIGS` data structure to map CLI command names to HTTP methods, endpoints, parameters, and Markdown table formatters (`[skills/ezbookkeeping/scripts/ebktools.sh:7-142]`, `[skills/ezbookkeeping/scripts/ebktools.ps1:27-91]`).

Title: API Skill Execution Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AI_Agent["AI Agent"] -->|"User Request"| Shell_Command["Shell Command"]
    end

    subgraph "Code_Entity_Space"
        Shell_Command -->|"ebktools.sh accounts-list"| ebktools_sh["skills/ezbookkeeping/scripts/ebktools.sh"]
        ebktools_sh -->|"Parse API_CONFIGS"| API_CONFIGS["API_CONFIGS JSON"]
        API_CONFIGS -->|"Match Command"| API_Details["Method: GET, Path: accounts/list.json"]
        API_Details -->|"Construct HTTP Request"| Curl_Call["curl / Invoke-RestMethod"]
    end

    subgraph "ezBookkeeping_Backend"
        Curl_Call -->|"GET /api/accounts/list.json"| AccountsListAPI["api.Accounts.GetAccountsListHandler"]
        AccountsListAPI -->|"Query DB"| DB["Database Store"]
        DB -->|"Account Records"| AccountsListAPI
        AccountsListAPI -->|"JSON Response"| Curl_Call
    end

    Curl_Call -->|"Raw JSON"| ebktools_sh
    ebktools_sh -->|"Markdown Table"| AI_Agent
```
Sources: `[skills/ezbookkeeping/scripts/ebktools.sh:1-142]`, `[skills/ezbookkeeping/scripts/ebktools.ps1:1-160]`

Key command categories exposed via shell scripts:
- **Session Management**: `tokens-list`, `tokens-revoke` (`[skills/ezbookkeeping/scripts/ebktools.sh:9-51]`).
- **Account Management**: `accounts-list`, `accounts-add` (`[skills/ezbookkeeping/scripts/ebktools.sh:53-142]`).
- **Data Querying**: Category and transaction listings with automatic Markdown table pretty-printing (`[skills/ezbookkeeping/scripts/ebktools.sh:29-32]`, `[skills/ezbookkeeping/scripts/ebktools.sh:84-88]`).

Sources: `[skills/ezbookkeeping/scripts/ebktools.sh:1-142]`, `[skills/ezbookkeeping/scripts/ebktools.ps1:1-160]`

## Configuration

AI and MCP features depend on specific settings and environment variables:
- **Protocol Versioning**: `api.ModelContextProtocolAPI` evaluates supported versions (e.g., `2024-11-05`), defaulting to `mcp.LatestSupportedMCPVersion` (`[pkg/api/model_context_protocols.go:89-94]`).
- **Environment Variables**: The skill wrapper scripts require `EBKTOOL_SERVER_BASEURL` and `EBKTOOL_TOKEN` (`[skills/ezbookkeeping/scripts/ebktools.ps1:23-24]`).
- **Initialization**: Handlers are registered globally during application startup via `mcp.InitializeMCPHandlers` (`[pkg/mcp/mcp_container.go:65-86]`).

Sources: `[pkg/api/model_context_protocols.go:89-111]`, `[pkg/mcp/mcp_container.go:65-86]`, `[skills/ezbookkeeping/scripts/ebktools.ps1:23-24]`

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitea/workflows/docker-release.yml](.gitea/workflows/docker-release.yml)
- [.gitea/workflows/docker-snapshot.yml](.gitea/workflows/docker-snapshot.yml)
- [.github/actions/build-freebsd-backend/action.yml](.github/actions/build-freebsd-backend/action.yml)
- [.github/actions/build-freebsd-package/action.yml](.github/actions/build-freebsd-package/action.yml)
- [.github/actions/build-linux-docker-and-package/action.yml](.github/actions/build-linux-docker-and-package/action.yml)
- [.github/actions/build-macos-backend/action.yml](.github/actions/build-macos-backend/action.yml)
- [.github/actions/build-macos-package/action.yml](.github/actions/build-macos-package/action.yml)
- [.github/actions/build-windows-backend/action.yml](.github/actions/build-windows-backend/action.yml)
- [.github/workflows/build-non-main-branch.yml](.github/workflows/build-non-main-branch.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/build-snapshot.yml](.github/workflows/build-snapshot.yml)
- [Dockerfile](Dockerfile)
- [build.bat](build.bat)
- [build.ps1](build.ps1)
- [build.sh](build.sh)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [third-party-dependencies.json](third-party-dependencies.json)

</details>



This page provides a high-level overview of the build pipeline, dependency management, CI workflows, database schema management, deployment options, and testing infrastructure for ezBookkeeping. 

ezBookkeeping combines a Go backend binary with a Vite-compiled Vue.js frontend [README.md](). Both parts are built and packaged together for distribution via standalone archives or Docker containers [build.sh:228-266](), [Dockerfile:1-58]().

Sources: [build.sh:228-266](), [Dockerfile:1-58]()

---

## Overview

The build and deployment lifecycle encompasses source code compilation, third-party dependency resolution, database schema migrations, multi-platform container packaging, and automated test execution. Cross-platform build scripts (`build.sh`, `build.bat`, `build.ps1`) orchestrate linting, unit testing, and artifact assembly for development and production environments [build.sh:31-50](), [build.bat:45-62]().

```text
ezbookkeeping/
├── ezbookkeeping          # Go backend binary (statically linked)
├── dist/                  # Vite-compiled frontend assets
├── conf/                  # Default configuration files
├── templates/             # Email and HTML templates
└── docker/                # Container entrypoints and scripts
```

Sources: [build.sh:228-266](), [Dockerfile:40-58]()

---

## Build System

The project provides cross-platform build scripts supporting four primary execution types: `backend`, `frontend`, `package`, and `docker` [build.sh:37-41](). These scripts automate toolchain validation, linting (`go vet`, `eslint`), unit testing (`go test`, `vitest`), and binary compilation with embedded version metadata (`main.Version`, `main.CommitHash`, `main.BuildUnixTime`) [build.sh:109-192](), [build.sh:194-226]().

For details on Vite scripts, TypeScript compilation, CI workflows, and optimization flags, see [Build System](#8.1).

### Build Script Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
    Start["StartBuildProcess"]
    End["ArtifactsReady"]
    end

    subgraph "Code Entity Space"
    Script["build.sh / build.bat / build.ps1"]
    ParseArgs["parse_args()"]
    CheckDeps["check_type_dependencies()"]
    SetParams["set_build_parameters()"]
    
    BuildBackend["build_backend()"]
    BuildFrontend["build_frontend()"]
    BuildPackage["build_package()"]
    BuildDocker["build_docker()"]
    
    BackendBinary["ezbookkeeping"]
    FrontendDist["dist/"]
    PackageArchive["ezbookkeeping-*.tar.gz"]
    DockerImage["ezbookkeeping:latest"]
    end

    Start --> Script
    Script --> ParseArgs
    ParseArgs --> CheckDeps
    CheckDeps --> SetParams
    SetParams --> BuildBackend
    SetParams --> BuildFrontend
    SetParams --> BuildPackage
    SetParams --> BuildDocker
    
    BuildBackend --> BackendBinary
    BuildFrontend --> FrontendDist
    BuildPackage --> BackendBinary
    PackageArchive --> End
    DockerImage --> End
```
Sources: [build.sh:37-51](), [build.sh:53-97](), [build.sh:228-266](), [build.bat:45-62](), [build.bat:71-91]()

---

## Dependency Management

Dependencies are strictly managed for both runtime environments. Backend dependencies are defined in `go.mod` targeting Go 1.27.3 [go.mod:3](), leveraging modules like `github.com/gin-gonic/gin` and `xorm.io/xorm` [go.mod:16](), [go.mod:39](). Frontend dependencies are governed by `package.json`, incorporating Vue 3, Pinia, Vuetify, and Framework7 [package.json:21-52]().

For details on version locking, third-party attributions, and dependency update pipelines, see [Dependency Management](#8.2).

Sources: [go.mod:3](), [go.mod:16](), [go.mod:39](), [package.json:21-52]()

---

## Database Schema Management

ezBookkeeping uses Xorm ORM to interact with supported relational databases (SQLite, MySQL, and PostgreSQL). Schema initialization and upgrades are handled automatically during application startup via Xorm's `SyncStructs` mechanism, while administrative CLI commands support manual schema validation and data integrity checks. The Docker entrypoint script executes the main application binary, which handles schema synchronization [docker/docker-entrypoint.sh:14]().

For details on migration commands and schema definitions, see [Database Schema Management](#8.3).

Sources: [docker/docker-entrypoint.sh:14]()

---

## Deployment Options

The application supports multiple deployment strategies, including standalone binary execution, systemd service configuration, and Docker containerization. The `Dockerfile` implements a multi-stage build pipeline to separate build-time toolchains from the lean production runtime image [Dockerfile:1-58](). The `docker-entrypoint.sh` script handles initial configuration and starts the `ezbookkeeping` server [docker/docker-entrypoint.sh:11-14]().

For details on container volumes, environment variables, systemd files, and storage backends, see [Deployment Options](#8.4).

### Docker Build Multi-Stage Pipeline
```mermaid
flowchart LR
    subgraph "Natural Language Space"
    SourceCode["SourceCodeRepository"]
    Container["ProductionContainer"]
    end

    subgraph "Code Entity Space"
    S1["be-builder<br/>golang:1.27.3-alpine3.24"]
    S2["fe-builder<br/>node:26.13.0-alpine3.24"]
    S3["COPY --from=be-builder /go/src/github.com/mayswind/ezbookkeeping/ezbookkeeping"]
    S4["COPY --from=fe-builder /go/src/github.com/mayswind/ezbookkeeping/dist"]
    S5["ENTRYPOINT /docker-entrypoint.sh"]
    end

    SourceCode --> S1
    SourceCode --> S2
    S1 -->|"ezbookkeeping"| S3
    S2 -->|"dist/"| S4
    S3 --> Container
    S4 --> Container
    S5 --> Container
```
Sources: [Dockerfile:1-58](), [docker/docker-entrypoint.sh:1-15]()

---

## Testing Infrastructure

The testing subsystem ensures code quality across both backend and frontend codebases. Go unit tests cover core business logic, converters, exchange rates, and utilities utilizing fixtures under `testdata/`. Frontend unit tests use `vitest` to validate components and stores under `src/lib/__tests__` and `src/core/__tests__` [package.json:19](). The `build.sh` script includes steps to execute both backend (`go test`) and frontend (`npm run test`) unit tests, which can be skipped using the `--no-test` option or `SKIP_TESTS` environment variable [build.sh:75-76](), [build.sh:158-173](), [build.sh:208-217]().

For details on test fixtures, execution flags, and CI test pipelines, see [Testing Infrastructure](#8.5).

Sources: [package.json:19](), [build.sh:75-76](), [build.sh:158-173](), [build.sh:208-217]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitea/workflows/docker-release.yml](.gitea/workflows/docker-release.yml)
- [.gitea/workflows/docker-snapshot.yml](.gitea/workflows/docker-snapshot.yml)
- [.github/actions/build-freebsd-backend/action.yml](.github/actions/build-freebsd-backend/action.yml)
- [.github/actions/build-freebsd-package/action.yml](.github/actions/build-freebsd-package/action.yml)
- [.github/actions/build-linux-docker-and-package/action.yml](.github/actions/build-linux-docker-and-package/action.yml)
- [.github/actions/build-macos-backend/action.yml](.github/actions/build-macos-backend/action.yml)
- [.github/actions/build-macos-package/action.yml](.github/actions/build-macos-package/action.yml)
- [.github/actions/build-windows-backend/action.yml](.github/actions/build-windows-backend/action.yml)
- [.github/actions/build-windows-package/action.yml](.github/actions/build-windows-package/action.yml)
- [.github/actions/push-linux-docker/action.yml](.github/actions/push-linux-docker/action.yml)
- [.github/scripts/update-i18n-progress.js](.github/scripts/update-i18n-progress.js)
- [.github/workflows/build-non-main-branch.yml](.github/workflows/build-non-main-branch.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/build-snapshot.yml](.github/workflows/build-snapshot.yml)
- [.github/workflows/update-i18n-progress.yml](.github/workflows/update-i18n-progress.yml)
- [Dockerfile](Dockerfile)
- [build.bat](build.bat)
- [build.ps1](build.ps1)
- [build.sh](build.sh)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [etc/systemd/ezbookkeeping.service](etc/systemd/ezbookkeeping.service)
- [ezbookkeeping.go](ezbookkeeping.go)
- [src/desktop.html](src/desktop.html)
- [src/index.html](src/index.html)
- [src/lib/chardet/index.ts](src/lib/chardet/index.ts)
- [src/lib/file.ts](src/lib/file.ts)
- [src/mobile.html](src/mobile.html)
- [vite.config.ts](vite.config.ts)

</details>



This page documents the Vite build system, npm scripts, TypeScript compilation, build scripts (`build.sh`, `build.bat`, `build.ps1`), GitHub and Gitea CI workflows, and production optimization used to compile, package, and distribute ezBookkeeping.

---

## Purpose and Scope

The build system of ezBookkeeping manages cross-platform compilation, asset optimization, dependency injection, and CI/CD automation. It handles the Vue 3 frontend (built via Vite and TypeScript) and the Go backend (compiled with version injection via `-ldflags`), packaging them into standalone binaries, archives, and multi-architecture Docker images.

Sources: [build.sh:1-301](), [vite.config.ts:1-179]()

---

## Build Scripts Overview

ezBookkeeping provides cross-platform build scripts that orchestrate the compilation of both frontend and backend components. The frontend relies on Node.js and npm, while the backend uses the Go toolchain.

| Script | Platform | Shell / Runtime | Purpose |
|--------|----------|-----------------|---------|
| `package.json` | Cross-platform | Node.js/npm | Frontend build pipeline, linting, and testing [build.sh:194-226]() |
| `vite.config.ts` | Cross-platform | TypeScript | Vite build configuration and asset optimization [vite.config.ts:105-179]() |
| `go.mod` | Cross-platform | Go | Backend dependency and module definition |
| `build.sh` | Linux/macOS | Shell | Unified script for building backend, frontend, and Docker images [build.sh:1-301]() |
| `build.bat` | Windows | CMD | Windows batch script for building backend, frontend, and archives [build.bat:1-205]() |
| `build.ps1` | Windows | PowerShell | Windows PowerShell script for building backend, frontend, and archives [.github/actions/build-windows-backend/action.yml:63-73]() |

### Build Parameters
The build system automatically extracts the version from `package.json` and the current commit hash via `git-rev-sync` [vite.config.ts:10-12](), [build.sh:131-133](). These are injected into the frontend via Vite's `define` configuration [vite.config.ts:113-121]() and into the backend via `-ldflags` during compilation in `build.sh` [build.sh:181-190]().

Sources: [build.sh:131-190](), [build.bat:110-123](), [vite.config.ts:10-12](), [vite.config.ts:113-121]()

---

## Frontend Build System (Vite)

The frontend uses Vite as its build tool and dev server. Vite provides a fast development experience using native ES modules and an optimized production build using Rollup.

### Vite Configuration and Optimization
The project uses `defineConfig` to set up the build environment [vite.config.ts:105](). It handles multi-platform UI concerns, PWA capabilities, and environment variable injection.

Title: Frontend Build and Plugin Pipeline Execution
```mermaid
graph TD
    Start["Start"] --> RunBuild["npm run build"]
    RunBuild --> Define["Define"]
    subgraph "Vite Define Configuration"
        Define --> Ver["__EZBOOKKEEPING_VERSION__"]
        Define --> Time["__EZBOOKKEEPING_BUILD_UNIX_TIME__"]
        Define --> Commit["__EZBOOKKEEPING_BUILD_COMMIT_HASH__"]
        Define --> Contributors["__EZBOOKKEEPING_CONTRIBUTORS__"]
        Define --> License["__EZBOOKKEEPING_LICENSE__"]
        Define --> ThirdPartyLicenses["__EZBOOKKEEPING_THIRD_PARTY_LICENSES__"]
    end
    Time --> PluginVue["PluginVue"]
    subgraph "Vite Plugin Pipeline"
        PluginVue --> VueSFC["@vitejs/plugin-vue SFC Compilation"]
        VueSFC --> PluginVuetify["PluginVuetify"]
        PluginVuetify --> VuetifyStyles["vite-plugin-vuetify Tree-shaking styles"]
        VuetifyStyles --> F7Inject["F7Inject"]
        F7Inject --> InjectF7["injectFramework7CssFile Dynamic CSS injection"]
        InjectF7 --> Checker["Checker"]
        Checker --> VueTsc["vite-plugin-checker Async vue-tsc checking"]
        VueTsc --> VitePWA["VitePWA"]
        VitePWA --> MinifyWorker["minifyWorkerWithTerser"]
        MinifyWorker --> Rollup["Rollup"]
    end
    subgraph "Bundling Phase"
        Rollup --> RollupBundle["Rollup Bundling Code Splitting & Minification"]
    end
    RollupBundle --> Output["Output"]
    Output --> DistDir["dist/ directory"]
```
Sources: [vite.config.ts:20-179]()

**Key Optimization Features:**
1. **Global Constants Injection**: Injects version info from `package.json`, build timestamps, commit hashes, contributors, and license information into the application code [vite.config.ts:113-121]().
2. **Custom CSS Injection**: The `injectFramework7CssFile` function dynamically replaces placeholders in mobile markup with hashed file paths for Framework7's LTR and RTL stylesheets during the build process [vite.config.ts:58-103]().
3. **PWA Integration**: Uses `VitePWA` with `strategies: 'injectManifest'` to manage the Service Worker (`sw.ts`) and precaching of assets [vite.config.ts:153-179]().
4. **Terser Minification for Workers**: The `minifyWorkerWithTerser` plugin ensures that worker scripts are minified using Terser, reducing their size [vite.config.ts:20-56]().

Sources: [vite.config.ts:20-179]()

---

## Backend Build System (Go)

The backend is a static Go application. It utilizes standard Go tooling for compilation, module tracking, and binary packaging.

### Build Configuration
The backend requires CGO enabled for SQLite support and uses version metadata injection via link flags [build.sh:181-190](), [build.bat:168-177]().

Title: Backend Entity to Build System Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        MainPackage["main package"]
        VersionVar["Version"]
        CommitHashVar["CommitHash"]
        BuildUnixTimeVar["BuildUnixTime"]
        GetFullVersion["GetFullVersion"]
    end

    subgraph "Build System Space"
        BuildSh["build.sh"]
        BuildBat["build.bat"]
        GoBuild["go build -ldflags"]
    end

    MainPackage --> VersionVar
    MainPackage --> CommitHashVar
    MainPackage --> BuildUnixTimeVar
    MainPackage --> GetFullVersion
    BuildSh --> GoBuild
    BuildBat --> GoBuild
    GoBuild --> VersionVar
    GoBuild --> CommitHashVar
    GoBuild --> BuildUnixTimeVar
```
Sources: [build.sh:181-190](), [build.bat:168-177](), [ezbookkeeping.go:17-91]()

### Build Command Implementation
The compilation process includes pulling dependencies, running lint checks (`go vet`), and executing unit tests before linking [build.sh:144-192](), [build.bat:131-182](). Both `build.sh` and Windows build scripts apply `-ldflags "-w -s"` to reduce binary size and inject version metadata into `main.Version`, `main.CommitHash`, and `main.BuildUnixTime` [build.sh:181-190](), [build.bat:168-177]().

Sources: [build.sh:144-192](), [build.bat:131-182](), [ezbookkeeping.go:17-32]()

---

## TypeScript Compilation and Testing

The project uses a strict TypeScript setup to ensure code quality across the frontend.

### Type Checking Pipeline
Type checking is performed using `vue-tsc`, which understands Vue Single File Components (SFCs).
1. **Development Time**: `vite-plugin-checker` runs `vue-tsc` in a worker thread to provide real-time feedback [vite.config.ts:150-152]().
2. **Build Time**: The type checking commands ensure the entire codebase is type-safe.

Sources: [vite.config.ts:150-152]()

---

## Production Optimization and Constants

The build system bridges metadata (versioning, licensing) to the frontend runtime by injecting constants during the build process [vite.config.ts:113-121]().

Title: Build to UI Metadata Flow
```mermaid
graph LR
    subgraph "Build Environment"
        GitRevSync["git-rev-sync"]
        PackageJsonVersion["package.json version"]
        LicenseFile["LICENSE file"]
        ThirdPartyDependenciesJson["third-party-dependencies.json"]
        ContributorsJson["contributors.json"]
    end

    subgraph "Frontend Runtime Constants"
        ViteConfigDefine["vite.config.ts define"]
        EzBookkeepingVersion["__EZBOOKKEEPING_VERSION__"]
        EzBookkeepingBuildCommitHash["__EZBOOKKEEPING_BUILD_COMMIT_HASH__"]
        EzBookkeepingLicense["__EZBOOKKEEPING_LICENSE__"]
        EzBookkeepingThirdPartyLicenses["__EZBOOKKEEPING_THIRD_PARTY_LICENSES__"]
        EzBookkeepingContributors["__EZBOOKKEEPING_CONTRIBUTORS__"]
    end

    GitRevSync --> ViteConfigDefine
    PackageJsonVersion --> ViteConfigDefine
    LicenseFile --> ViteConfigDefine
    ThirdPartyDependenciesJson --> ViteConfigDefine
    ContributorsJson --> ViteConfigDefine

    ViteConfigDefine --> EzBookkeepingVersion
    ViteConfigDefine --> EzBookkeepingBuildCommitHash
    ViteConfigDefine --> EzBookkeepingLicense
    ViteConfigDefine --> EzBookkeepingThirdPartyLicenses
    ViteConfigDefine --> EzBookkeepingContributors
```
Sources: [vite.config.ts:10-14](), [vite.config.ts:113-121]()

### PWA and Service Worker
The build system integrates a Service Worker via `VitePWA` to enable offline capabilities [vite.config.ts:153-179](). The manifest includes specific icons and configuration for standalone web app usage [vite.config.ts:159-179]().

Sources: [vite.config.ts:153-179]()

---

## Continuous Integration Workflows

ezBookkeeping uses GitHub Actions and Gitea Workflows for continuous integration, automating builds and Docker image creation for both snapshot and release versions.

### Gitea Workflows

Gitea workflows are defined in the `.gitea/workflows/` directory.

#### Docker Snapshot (`docker-snapshot.yml`)
The `docker-snapshot.yml` workflow is triggered on pushes to the `main` branch [.gitea/workflows/docker-snapshot.yml:1-64](). It builds and pushes Docker images with `SNAPSHOT-YYYYMMDD` and `latest-snapshot` tags [.gitea/workflows/docker-snapshot.yml:21-24](). It uses Docker Buildx and QEMU to support multi-architecture builds [.gitea/workflows/docker-snapshot.yml:26-31]().

#### Docker Release (`docker-release.yml`)
The `docker-release.yml` workflow is triggered on pushes of tags matching `v*` [.gitea/workflows/docker-release.yml:1-65](). It builds and pushes Docker images with semantic versioning tags and `latest` [.gitea/workflows/docker-release.yml:21-25]().

Title: CI Workflow Overview
```mermaid
graph TD
    PushMain["Push to main branch"] --> GiteaSnap["Gitea Workflows docker-snapshot.yml"]
    PushTag["Push tag v*"] --> GiteaRel["Gitea Workflows docker-release.yml"]

    GiteaSnap --> C1["Setup variables and Docker metadata"]
    C1 --> C2["Build and push Docker snapshot images via Dockerfile"]

    GiteaRel --> F1["Setup variables and Docker metadata"]
    F1 --> F2["Build and push Docker release images via Dockerfile"]
```
Sources: [.gitea/workflows/docker-snapshot.yml:1-64](), [.gitea/workflows/docker-release.yml:1-65](), [Dockerfile:1-58]()

### GitHub Actions

GitHub Actions workflows are defined in the `.github/workflows/` directory.

#### Build Snapshot (`build-snapshot.yml`)
The `build-snapshot.yml` workflow is triggered on pushes to the `main` branch [.github/workflows/build-snapshot.yml:1-7](). It sets up build variables, Docker metadata, and orchestrates multi-platform Docker image and package builds.
- **`setup` job**: Initializes variables like `build_unix_time`, `build_date`, and Docker metadata [.github/workflows/build-snapshot.yml:9-62](). It also uploads Docker bake metadata as an artifact [.github/workflows/build-snapshot.yml:52-62]().
- **`build-linux-docker-and-package-x86` and `build-linux-docker-and-package-arm` jobs**: Build Docker images and packages for different Linux architectures (amd64, arm64, armv7, armv6) [.github/workflows/build-snapshot.yml:64-125]().
- **`push-linux-docker` job**: Pushes multi-architecture Docker images to the registry if configured [.github/workflows/build-snapshot.yml:127-142]().

#### Build Release (`build-release.yml`)
The `build-release.yml` workflow is triggered on pushes of tags matching `v*.*.*` [.github/workflows/build-release.yml:1-7](). Similar to the snapshot workflow, it sets up variables and Docker metadata specifically for release builds.
- **`setup` job**: Initializes release-specific variables and Docker metadata [.github/workflows/build-release.yml:9-62]().
- **`build-linux-docker-and-package-x86` and `build-linux-docker-and-package-arm` jobs**: Build release Docker images and packages for various Linux architectures with `release-build: 1` [.github/workflows/build-release.yml:64-127]().

#### Build Non-Main Branch (`build-non-main-branch.yml`)
Triggered on pushes to any branch other than `main` and on pull requests targeting `main` [.github/workflows/build-non-main-branch.yml:1-8](). It performs compilation and testing across Linux, Windows, macOS, and FreeBSD backends without pushing production Docker images [.github/workflows/build-non-main-branch.yml:59-156](), [.github/actions/build-windows-backend/action.yml:1-79]().

Title: GitHub Actions Workflow Details
```mermaid
graph TD
    A[Push to main] --> B{build-snapshot.yml}
    C[Push tag v*.*.*] --> D{build-release.yml}
    E[Push to non-main branch / PR to main] --> F{build-non-main-branch.yml}

    B --> B1[setup: Init vars, Docker meta, Upload bake meta]
    B1 --> B2[build-linux-docker-and-package-x86: Build Docker & Package]
    B1 --> B3[build-linux-docker-and-package-arm: Build Docker & Package ARM]
    B2 & B3 --> B4[push-linux-docker: Push multi-arch Docker images]

    D --> D1[setup: Init vars, Docker meta, Upload bake meta (release)]
    D1 --> D2[build-linux-docker-and-package-x86: Build Docker & Package (release)]
    D1 --> D3[build-linux-docker-and-package-arm: Build Docker & Package ARM (release)]
    D2 & D3 --> D4[push-linux-docker: Push multi-arch Docker images (release)]

    F --> F1[build-backend-linux-x64]
    F --> F2[build-backend-windows-x64]
    F --> F3[build-backend-macos-x64]
    F --> F4[build-backend-freebsd-x64]
    F --> F5[build-frontend]
```
Sources: [.github/workflows/build-snapshot.yml:1-142](), [.github/workflows/build-release.yml:1-144](), [.github/workflows/build-non-main-branch.yml:1-156](), [.github/actions/build-windows-backend/action.yml:1-79]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [third-party-dependencies.json](third-party-dependencies.json)

</details>



## Purpose and Scope

This document describes the dependency management strategy for ezBookkeeping, covering both frontend (JavaScript/TypeScript) and backend (Go) dependencies. It details the structure of dependency manifests, version locking mechanisms, and third-party license tracking.

For information about the build system that consumes these dependencies, see [8.1 Build System](). For database schema updates related to dependency changes, see [8.3 Database Schema Management]().

Sources: [package.json:1-90](), [go.mod:1-118]()

## Dependency Architecture Overview

ezBookkeeping uses a dual-stack dependency management approach, reflecting its full-stack architecture. The project ensures consistency across development environments by utilizing modern lockfile formats for both ecosystems.

Title: "Dependency Management Stack"
```mermaid
graph TB
    subgraph FrontendStack["FrontendStack"]
        PkgJson["package.json"]
        PkgLock["package-lock.json"]
        NodeModules["node_modules/"]
    end

    subgraph BackendStack["BackendStack"]
        GoMod["go.mod"]
        GoSum["go.sum"]
        GoModCacheNode["GoModuleCache"]
    end

    subgraph LicenseTracking["LicenseTracking"]
        ThirdPartyJson["third-party-dependencies.json"]
    end

    subgraph BuildTools["BuildTools"]
        NPM["npm/vite"]
        GoToolchain["GoToolchain"]
    end

    PkgJson -- "Manifest" --> NPM
    PkgLock -- "Lockfilev3" --> NPM
    NPM -- "Install" --> NodeModules

    GoMod -- "Go1.27.3" --> GoToolchain
    GoSum -- "Checksums" --> GoToolchain
    GoToolchain -- "Cache" --> GoModCacheNode

    PkgJson -. "Metadata" .-> ThirdPartyJson
    GoMod -. "Metadata" .-> ThirdPartyJson
```

Sources: [package.json:1-90](), [package-lock.json:1-70](), [go.mod:1-118](), [go.sum:1-75](), [third-party-dependencies.json:1-168]()

## Frontend Dependency Management

### Package Manifest Structure

The frontend uses `package.json` at the repository root to declare all JavaScript/TypeScript dependencies. The project is marked as `private: true` to prevent accidental publication to npm [package.json:1-4]().

### Runtime Dependencies

The application depends on runtime packages organized into functional categories under `dependencies` in [package.json:21-52]():
- Core Framework: `vue`, `pinia`, `vue-router` [package.json:41-49]()
- UI Frameworks: `vuetify`, `framework7`, `framework7-vue` [package.json:32-51]()
- Data Visualization: `echarts`, `vue-echarts` [package.json:31-47]()
- Date/Time: `moment`, `moment-timezone`, `@vuepic/vue-datepicker`, `jalaali-js` [package.json:23-39]()
- Internationalization: `vue-i18n` [package.json:48]()
- HTTP Client: `axios` [package.json:24]()
- Mapping: `leaflet` [package.json:36]()

### Development Dependencies

The project includes development packages for building, testing, and code quality under `devDependencies` in [package.json:53-79](), including Vite, TypeScript, ESLint, Vitest, and Sass.

### Browser Compatibility Matrix

The `browserslist` configuration defines target browsers for transpilation, supporting the last 5 versions of major browsers while explicitly excluding IE11 [package.json:80-89]().

### Version Locking with package-lock.json

The `package-lock.json` file (lockfile version 3) ensures deterministic dependency resolution across all environments [package-lock.json:1-5](). It contains exact versions, integrity checksums, and resolved URLs for the complete dependency tree [package-lock.json:6-70]().

Sources: [package.json:1-90](), [package-lock.json:1-70]()

## Backend Dependency Management

### Go Module Configuration

The backend uses Go modules. The `go.mod` file declares the module path `github.com/mayswind/ezbookkeeping`, the target Go version `1.27.3`, and all required dependencies [go.mod:1-40]().

### Direct Dependencies

The project requires direct dependencies that form the core of the backend services [go.mod:5-40]():

Title: "Backend Dependency Mapping"
```mermaid
graph LR
    subgraph WebFramework["WebFramework"]
        Gin["github.com/gin-gonic/gin@v1.12.0"]
        GinCache["github.com/gin-contrib/cache@v1.4.7"]
        GinGzip["github.com/gin-contrib/gzip@v1.2.9"]
    end

    subgraph PersistenceLayer["PersistenceLayer"]
        Xorm["xorm.io/xorm@v1.4.1"]
        SQLBuilder["xorm.io/builder@v0.3.13"]
        MySQL["github.com/go-sql-driver/mysql@v1.10.1"]
        Postgres["github.com/lib/pq@v1.12.3"]
        SQLite["github.com/mattn/go-sqlite3@v1.14.52"]
    end

    subgraph SecurityAuth["SecurityAuth"]
        JWT["github.com/golang-jwt/jwt/v5@v5.3.1"]
        OTP["github.com/pquerna/otp@v1.5.0"]
        OIDC["github.com/coreos/go-oidc/v3@v3.21.0"]
    end

    subgraph UtilityServices["UtilityServices"]
        CLI["github.com/urfave/cli/v3@v3.14.0"]
        MinIO["github.com/minio/minio-go/v7@v7.4.1"]
        Excelize["github.com/xuri/excelize/v2@v2.11.0"]
        Logrus["github.com/sirupsen/logrus@v1.10.2"]
        Validator["github.com/go-playground/validator/v10@v10.30.5"]
    end
```

Sources: [go.mod:5-40]()

### Indirect Dependencies and Verification

The `go.mod` file also tracks indirect dependencies [go.mod:42-118](). Integrity is verified via `go.sum`, which contains cryptographic checksums for every version of every package used [go.sum:1-75]().

Sources: [go.mod:42-118](), [go.sum:1-75]()

## Third-Party License Tracking

The `third-party-dependencies.json` file maintains a centralized registry of third-party libraries for legal compliance [third-party-dependencies.json:1-168](). Each dependency entry includes the library name, copyright holder, project URL, license type, and a link to the license text [third-party-dependencies.json:1-8]().

The project predominantly uses permissive licenses:
- **MIT License**: Used by Gin [third-party-dependencies.json:3-8](), Logrus [third-party-dependencies.json:38-43](), and jwt-go [third-party-dependencies.json:66-71]().
- **Apache License 2.0**: Used by INI [third-party-dependencies.json:52-57](), otp [third-party-dependencies.json:73-77](), go-oidc [third-party-dependencies.json:127-132](), and MinIO [third-party-dependencies.json:155-160]().
- **BSD 3-Clause**: Used by xorm [third-party-dependencies.json:24-29](), SQL builder [third-party-dependencies.json:31-36](), and Go Cryptography [third-party-dependencies.json:99-104]().
- **Mozilla Public License 2.0**: Used by Go-MySQL-Driver [third-party-dependencies.json:79-83]().

Sources: [third-party-dependencies.json:1-168]()

## Dependency Integration and Data Flow

Backend dependencies are integrated through the initialization of system components, connecting third-party libraries directly to Go code structures and execution entry points.

Title: "Backend Entity and Library Association"
```mermaid
graph TD
    subgraph CodeEntities["CodeEntities"]
        GinRouter["github.com/gin-gonic/gin.Engine"]
        XormEngine["xorm.io/xorm.Engine"]
        LogrusLogger["github.com/sirupsen/logrus.Logger"]
        CliApp["github.com/urfave/cli/v3.Command"]
    end

    subgraph ThirdPartyLibrary["ThirdPartyLibrary"]
        GinLib["GinHTTPFramework"]
        XormLib["XormORM"]
        LogrusLib["LogrusLogger"]
        CliLib["urfave/cli"]
    end

    GinLib --- GinRouter
    XormLib --- XormEngine
    LogrusLib --- LogrusLogger
    CliLib --- CliApp
```

Sources: [go.mod:16](), [go.mod:29](), [go.mod:39]()

---

# Page: Database Schema Management

# Database Schema Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/database.go](cmd/database.go)
- [pkg/api/explorers.go](pkg/api/explorers.go)
- [pkg/datastore/database.go](pkg/datastore/database.go)
- [pkg/datastore/datastore.go](pkg/datastore/datastore.go)
- [pkg/datastore/datastore_container.go](pkg/datastore/datastore_container.go)
- [pkg/datastore/datastore_container_test.go](pkg/datastore/datastore_container_test.go)
- [pkg/datastore/query_log.go](pkg/datastore/query_log.go)
- [pkg/duplicatechecker/duplicate_checker_type.go](pkg/duplicatechecker/duplicate_checker_type.go)
- [pkg/errs/error.go](pkg/errs/error.go)
- [pkg/models/explorer.go](pkg/models/explorer.go)
- [pkg/uuid/uuid_type.go](pkg/uuid/uuid_type.go)

</details>



This page documents the database schema update command, the stores and models it synchronizes, its automatic execution during web server startup, and the underlying implementation using Xorm's synchronization capabilities within ezBookkeeping.

---

## 1. Overview and Supported Backends

ezBookkeeping utilizes the [xorm](https://xorm.io/xorm) ORM to manage its relational database schema [pkg/datastore/datastore_container.go:96](). Rather than maintaining manual migration scripts for every version, the application leverages Xorm's `Sync2` method (wrapped as `SyncStructs` in the internal `datastore` package) to compare Go struct definitions against the live database schema and automatically generate the necessary DDL statements (`CREATE TABLE`, `ALTER TABLE`, index creation, etc.) [pkg/datastore/datastore.go:40-53]().

The application includes database driver imports for three major relational databases within the datastore container implementation [pkg/datastore/datastore_container.go:11-13]():

| Backend | Driver Package | Configuration Key |
| :---------- | :----------------------------------- | :----------------------- |
| SQLite | `github.com/mattn/go-sqlite3` [pkg/datastore/datastore_container.go:13]() | `sqlite3` |
| MySQL | `github.com/go-sql-driver/mysql` [pkg/datastore/datastore_container.go:11]() | `mysql` |
| PostgreSQL | `github.com/lib/pq` [pkg/datastore/datastore_container.go:12]() | `postgres` |

Sources: [pkg/datastore/datastore_container.go:11-13](), [pkg/datastore/datastore.go:40-53]()

---

## 2. CLI Command and Web Server Boot Integration

Schema synchronization can be invoked manually via the CLI subcommand `ezbookkeeping database update` or automatically when starting the web server if `auto_update_database` is set to `true` in the configuration file.

### CLI Command Implementation
The `database` command group is defined using the `urfave/cli` framework in `cmd/database.go` [cmd/database.go:13-23](). 
- **Command Name:** `database` [cmd/database.go:14]()
- **Sub-command:** `update` [cmd/database.go:18]()
- **Action Handler:** `updateDatabaseStructure` [cmd/database.go:20]()

When executed, `updateDatabaseStructure` initializes the system and calls `updateAllDatabaseTablesStructure` [cmd/database.go:25-45]().

### Web Server Boot Execution
During web server startup, the application checks `config.AutoUpdateDatabase`. If enabled, it automatically triggers `updateAllDatabaseTablesStructure` before starting the HTTP server or registering request handlers.

Title: "CLI to Schema Synchronization Flow"
```mermaid
flowchart TD
    CLI["ezbookkeeping database update"]
    CMD["updateDatabaseStructure()<br/>cmd/database.go:25"]
    WEB["startWebServer()<br/>cmd/webserver.go:44"]
    INIT["initializeSystem()<br/>cmd/initializer.go:22"]
    DS_INIT["InitializeDataStore()<br/>pkg/datastore/datastore_container.go:33"]
    DB_CONN["initializeDatabase()<br/>pkg/datastore/datastore_container.go:63"]
    XORM_NEW["xorm.NewEngineGroup()<br/>pkg/datastore/datastore_container.go:96"]
    SYNC_ALL["updateAllDatabaseTablesStructure()<br/>cmd/database.go:45"]
    SYNC_EXEC["DataStore.SyncStructs()<br/>pkg/datastore/datastore.go:41"]

    CLI --> CMD
    WEB --> INIT
    CMD --> INIT
    INIT --> DS_INIT
    DS_INIT --> DB_CONN
    DB_CONN --> XORM_NEW
    CMD --> SYNC_ALL
    WEB -->|config.AutoUpdateDatabase| SYNC_ALL
    SYNC_ALL --> SYNC_EXEC
```
Sources: [cmd/database.go:13-45](), [pkg/datastore/datastore_container.go:33-110](), [pkg/datastore/datastore.go:41-53]()

---

## 3. Store Containers and Model Mapping

The `datastore.DataStoreContainer` struct organizes database access into three logical database wrappers: `UserStore`, `TokenStore`, and `UserDataStore` [pkg/datastore/datastore_container.go:20-25](). While these typically reference the same underlying engine group, this separation establishes a clean logical boundary for multi-tenant or sharded database architectures.

Title: "Store Entity Mapping"
```mermaid
flowchart LR
    subgraph DataStoreContainer["datastore.DataStoreContainer"]
        UserStore["UserStore<br/>pkg/datastore/datastore_container.go:22"]
        TokenStore["TokenStore<br/>pkg/datastore/datastore_container.go:23"]
        UserDataStore["UserDataStore<br/>pkg/datastore/datastore_container.go:24"]
    end

    subgraph Models["pkg/models"]
        M_User["User<br/>cmd/database.go:48"]
        M_2FA["TwoFactor<br/>cmd/database.go:56"]
        M_2FARecovery["TwoFactorRecoveryCode<br/>cmd/database.go:64"]
        M_Token["TokenRecord<br/>cmd/database.go:72"]
        M_Acc["Account<br/>cmd/database.go:80"]
        M_Tx["Transaction<br/>cmd/database.go:88"]
        M_TxCat["TransactionCategory<br/>cmd/database.go:96"]
        M_TxTagGroup["TransactionTagGroup<br/>cmd/database.go:104"]
        M_TxTag["TransactionTag<br/>cmd/database.go:112"]
        M_TxTagIndex["TransactionTagIndex<br/>cmd/database.go:120"]
        M_TxTemplate["TransactionTemplate<br/>cmd/database.go:128"]
        M_TxPicture["TransactionPictureInfo<br/>cmd/database.go:136"]
        M_Icon["UserCustomIcon<br/>cmd/database.go:144"]
        M_Preset["ImportPreset<br/>cmd/database.go:152"]
        M_ExRate["UserCustomExchangeRate<br/>cmd/database.go:160"]
        M_Cloud["UserApplicationCloudSetting<br/>cmd/database.go:168"]
        M_UserExternalAuth["UserExternalAuth<br/>cmd/database.go:176"]
        M_Insights["InsightsExplorer<br/>cmd/database.go:184"]
    end

    UserStore --> M_User
    UserStore --> M_2FA
    UserStore --> M_2FARecovery
    TokenStore --> M_Token
    UserDataStore --> M_Acc
    UserDataStore --> M_Tx
    UserDataStore --> M_TxCat
    UserDataStore --> M_TxTagGroup
    UserDataStore --> M_TxTag
    UserDataStore --> M_TxTagIndex
    UserDataStore --> M_TxTemplate
    UserDataStore --> M_TxPicture
    UserDataStore --> M_Icon
    UserDataStore --> M_Preset
    UserDataStore --> M_ExRate
    UserDataStore --> M_Cloud
    UserDataStore --> M_UserExternalAuth
    UserDataStore --> M_Insights
```
Sources: [cmd/database.go:48-184](), [pkg/datastore/datastore_container.go:20-25]()

### Table Synchronization Order
The function `updateAllDatabaseTablesStructure` sequentially synchronizes application models across the stores [pkg/datastore/datastore_container.go:20-25](), [cmd/database.go:45-193]():

| Order | Store | Model Struct |
| :--- | :--- | :--- |
| 1 | `UserStore` [pkg/datastore/datastore_container.go:22]() | `models.User` [cmd/database.go:48]() |
| 2 | `UserStore` [pkg/datastore/datastore_container.go:22]() | `models.TwoFactor` [cmd/database.go:56]() |
| 3 | `UserStore` [pkg/datastore/datastore_container.go:22]() | `models.TwoFactorRecoveryCode` [cmd/database.go:64]() |
| 4 | `TokenStore` [pkg/datastore/datastore_container.go:23]() | `models.TokenRecord` [cmd/database.go:72]() |
| 5 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.Account` [cmd/database.go:80]() |
| 6 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.Transaction` [cmd/database.go:88]() |
| 7 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.TransactionCategory` [cmd/database.go:96]() |
| 8 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.TransactionTagGroup` [cmd/database.go:104]() |
| 9 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.TransactionTag` [cmd/database.go:112]() |
| 10 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.TransactionTagIndex` [cmd/database.go:120]() |
| 11 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.TransactionTemplate` [cmd/database.go:128]() |
| 12 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.TransactionPictureInfo` [cmd/database.go:136]() |
| 13 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.UserCustomIcon` [cmd/database.go:144]() |
| 14 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.ImportPreset` [cmd/database.go:152]() |
| 15 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.UserCustomExchangeRate` [cmd/database.go:160]() |
| 16 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.UserApplicationCloudSetting` [cmd/database.go:168]() |
| 17 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.UserExternalAuth` [cmd/database.go:176]() |
| 18 | `UserDataStore` [pkg/datastore/datastore_container.go:24]() | `models.InsightsExplorer` [cmd/database.go:184]() |

Sources: [cmd/database.go:45-193](), [pkg/datastore/datastore_container.go:20-25]()

---

## 4. Schema Synchronization Logic

The core synchronization implementation resides in `DataStore.SyncStructs` [pkg/datastore/datastore.go:40-53](). This method iterates through all underlying database engines contained in the data store and invokes Xorm's `Sync2` method with the provided bean structs [pkg/datastore/datastore.go:44-50]().

### Xorm Sync2 Characteristics
When `Sync2` executes against an engine group:
- **Table Creation:** Issues `CREATE TABLE` queries if the target table does not exist in the database.
- **Column Addition:** Detects new fields defined on Go structs that are absent in the database schema and issues `ALTER TABLE ... ADD COLUMN` statements.
- **Index Management:** Ensures that unique constraints and indexes defined via struct tags are present.
- **Non-Destructive Behavior:** Xorm intentionally does **not** drop removed columns or tables, nor does it alter existing column types automatically, preserving data safety during upgrades.

Sources: [pkg/datastore/datastore.go:40-53]()

---

## 5. Transaction Management and Query Logging

Database operations and connections are managed via custom adapters and wrapper methods on the `Database` and `DataStore` classes.

### DoTransaction Pattern
The `Database` struct implements `DoTransaction` to manage database transactions atomically [pkg/datastore/database.go:21-45]():
1. Creates a new session using `engineGroup.NewSession()` [pkg/datastore/database.go:23]().
2. Begins the transaction via `sess.Begin()` [pkg/datastore/database.go:31]().
3. Executes the callback function `fn(sess)` [pkg/datastore/database.go:35]().
4. Automatically rolls back the transaction on failure via `sess.Rollback()` or commits on success via `sess.Commit()` [pkg/datastore/database.go:36-40]().

For PostgreSQL backends, savepoints are supported through `SetSavePoint` and `RollbackToSavePoint` [pkg/datastore/database.go:47-65]().

### Query Logging Adapter
When query logging is enabled in configuration, `setDatabaseLogger` configures the `xorm.EngineGroup` with `XOrmLoggerAdapter` [pkg/datastore/datastore_container.go:112-117](), mapping Xorm logging calls into ezBookkeeping's internal logging pipeline defined in `pkg/datastore/query_log.go` [pkg/datastore/query_log.go:10-102]().

Sources: [pkg/datastore/database.go:21-65](), [pkg/datastore/datastore_container.go:112-117](), [pkg/datastore/query_log.go:10-102]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitea/workflows/docker-release.yml](.gitea/workflows/docker-release.yml)
- [.gitea/workflows/docker-snapshot.yml](.gitea/workflows/docker-snapshot.yml)
- [.github/actions/build-freebsd-backend/action.yml](.github/actions/build-freebsd-backend/action.yml)
- [.github/actions/build-freebsd-package/action.yml](.github/actions/build-freebsd-package/action.yml)
- [.github/actions/build-linux-docker-and-package/action.yml](.github/actions/build-linux-docker-and-package/action.yml)
- [.github/actions/build-macos-backend/action.yml](.github/actions/build-macos-backend/action.yml)
- [.github/actions/build-macos-package/action.yml](.github/actions/build-macos-package/action.yml)
- [.github/actions/build-windows-backend/action.yml](.github/actions/build-windows-backend/action.yml)
- [.github/workflows/build-non-main-branch.yml](.github/workflows/build-non-main-branch.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/build-snapshot.yml](.github/workflows/build-snapshot.yml)
- [Dockerfile](Dockerfile)
- [build.bat](build.bat)
- [build.ps1](build.ps1)
- [build.sh](build.sh)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [etc/systemd/ezbookkeeping.service](etc/systemd/ezbookkeeping.service)
- [ezbookkeeping.go](ezbookkeeping.go)
- [src/desktop.html](src/desktop.html)
- [src/index.html](src/index.html)
- [src/lib/chardet/index.ts](src/lib/chardet/index.ts)
- [src/lib/file.ts](src/lib/file.ts)
- [src/mobile.html](src/mobile.html)
- [vite.config.ts](vite.config.ts)

</details>



This page details the deployment configurations for ezBookkeeping, covering database backends, storage options, containerized Docker deployment, binary installation, and systemd service management.

## Purpose and Scope

ezBookkeeping is engineered as a portable Go application capable of running as a single standalone binary or within a lightweight container. The backend leverages the Gin framework via the `cmd.WebServer` command to serve both the REST API and the static frontend files [ezbookkeeping.go:38-38](), [Dockerfile:51-52](). This section provides technical administrators with the exact architectural details, container lifecycles, configuration parameters, and service management setups required for production environments.

Sources: [Dockerfile:51-52](), [ezbookkeeping.go:33-44]()

---

## Deployment Architecture & Code Entity Space

The application transitions from source code through build scripts (`build.sh`, `build.bat`) into runtime environments supporting multiple database stores (via Xorm ORM) and object storage backends.

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        GoMain["ezbookkeeping.go"]
        DockerFile["Dockerfile"]
        BuildScript["build.sh / build.bat"]
        ViteConfig["vite.config.ts"]
        GoMain --> BuildScript
        DockerFile --> BuildScript
        ViteConfig --> BuildScript
    end

    subgraph "Runtime_Execution_Space"
        Binary["ezbookkeeping"]
        Config["conf/ezbookkeeping.ini"]
        
        subgraph "Database_Xorm_Stores"
            SQLiteStore["Sqlite3_Store"]
            MySQLStore["MySQL_Store"]
            PostgresStore["PostgreSQL_Store"]
        end

        subgraph "Storage_Backends"
            LocalFS["Local_Filesystem"]
            MinIOStorage["MinIO_S3_Storage"]
            WebDAVStorage["WebDAV_Storage"]
        end

        Binary --> Config
        Config --> SQLiteStore
        Config --> MySQLStore
        Config --> PostgresStore
        Config --> LocalFS
        Config --> MinIOStorage
        Config --> WebDAVStorage
    end

    BuildScript --> Binary
```

Sources: [Dockerfile:1-58](), [ezbookkeeping.go:33-44](), [vite.config.ts:105-121](), [build.sh:1-192](), [build.bat:1-178]()

---

## Database Backend Options

ezBookkeeping utilizes Xorm ORM to support multiple relational database backends, allowing deployment flexibility ranging from single-file embedded stores to high-availability database clusters.

| Database Type | Configuration Key | Typical Use Case |
|---------------|-------------------|------------------|
| **SQLite** | `sqlite3` | Lightweight deployments, single-user home servers, NAS, and Raspberry Pi. |
| **MySQL** | `mysql` | Multi-user environments, high-concurrency production setups. |
| **PostgreSQL** | `postgres` | Enterprise-grade deployments requiring advanced querying and strict transactional isolation. |

### Schema Management
Database schema synchronization is handled via CLI commands exposed through `cmd.Database` [ezbookkeeping.go:39-39](). 
- **Auto-Migration**: On server boot, Xorm synchronizes table structures against internal model definitions.
- **Manual CLI Updates**: Administrators can invoke explicit database update commands to apply schema migrations safely.

Sources: [ezbookkeeping.go:33-44]()

---

## Storage Options

User-generated assets, such as transaction receipt pictures and profile avatars, are decoupled from the database and routed through pluggable storage adapters.

### Supported Storage Adapters
1. **Local Filesystem**: Files are persisted directly within local container or host directory paths (defaulting to `/ezbookkeeping/storage` in container environments) [Dockerfile:49-49]().
2. **MinIO / S3 Object Storage**: Configurable for distributed, cloud-native deployments requiring elastic object storage.
3. **WebDAV Protocol**: Enables integration with personal cloud storage servers for remote asset persistence.

Sources: [Dockerfile:46-49]()

---

## Docker Deployment & Container Lifecycle

The project maintains a multi-stage `Dockerfile` that compiles both backend and frontend assets into a minimal Alpine Linux container [Dockerfile:1-58]().

```mermaid
graph LR
    subgraph "Multi_Stage_Dockerfile"
        Stage1["be-builder_golang:1.27.3-alpine3.24"]
        Stage2["fe-builder_node:26.13.0-alpine3.24"]
        Stage3["alpine:3.24.3_Final_Image"]
        
        Stage1 -->|"ezbookkeeping binary"| Stage3
        Stage2 -->|"dist public assets"| Stage3
    end

    subgraph "Container_Runtime"
        Entry["docker-entrypoint.sh"]
        User["Non_root_User_ezbookkeeping_1000"]
        Dirs["Data_Log_Storage_Volumes"]
        
        Stage3 --> Entry
        Entry --> User
        User --> Dirs
    end
```

### Container Build & Runtime Steps
1. **Backend Builder Stage (`be-builder`)**: Compiles the Go application using `golang:1.27.3-alpine3.24` via `./build.sh backend` [Dockerfile:2-19]().
2. **Frontend Builder Stage (`fe-builder`)**: Compiles Vue.js assets using `node:26.13.0-alpine3.24` via `./build.sh frontend` [Dockerfile:22-37]().
3. **Final Packaging Stage**:
   - Uses `alpine:3.24.3` as the base runtime [Dockerfile:40-40]().
   - Creates a dedicated non-root user `ezbookkeeping` (UID/GID `1000`) for enhanced security [Dockerfile:42-42]().
   - Provisions persistent data directories (`/ezbookkeeping/data`, `/ezbookkeeping/log`, `/ezbookkeeping/storage`) with appropriate ownership [Dockerfile:46-49]().
   - Exposes TCP port `8080` and sets `/docker-entrypoint.sh` as the container entrypoint [Dockerfile:57-58]().

Sources: [Dockerfile:1-58]()

---

## Build System, CI/CD & Build Entity Mapping

The build pipeline relies on shell scripts (`build.sh`), PowerShell scripts (`build.bat`, `build.ps1`), and Vite configurations (`vite.config.ts`) to package artifacts.

```mermaid
graph TB
    subgraph "Configuration_Entities"
        ConfigTS["vite.config.ts"]
        GoMain["ezbookkeeping.go"]
        PkgJson["package.json"]
    end

    subgraph "CI_Pipelines"
        SnapWorkflow[".github/workflows/build-snapshot.yml"]
        RelWorkflow[".github/workflows/build-release.yml"]
        DockerSnap[".gitea/workflows/docker-snapshot.yml"]
        DockerRel[".gitea/workflows/docker-release.yml"]
    end

    subgraph "Output_Artifacts"
        DockerImage["Docker_Image_mayswind/ezbookkeeping"]
        BinaryFile["Compiled_Binary_ezbookkeeping"]
    end

    ConfigTS --> DockerImage
    GoMain --> BinaryFile
    PkgJson --> DockerImage
    SnapWorkflow --> DockerImage
    RelWorkflow --> DockerImage
    DockerSnap --> DockerImage
    DockerRel --> DockerImage
```

### CI/CD Workflows
- **Snapshot Builds**: Automated on pushes to the `main` branch, generating `SNAPSHOT-YYYYMMDD` and `latest-snapshot` Docker images [.gitea/workflows/docker-snapshot.yml:1-25](), [.github/workflows/build-snapshot.yml:35-38]().
- **Release Builds**: Triggered by version tags (`v*.*.*`), producing production-ready multi-platform binaries and container images [.gitea/workflows/docker-release.yml:1-25](), [.github/workflows/build-release.yml:35-38]().
- **Multi-Platform Support**: Utilizes Docker Buildx and QEMU to target `linux/amd64`, `linux/arm64/v8`, `linux/arm/v7`, and `linux/arm/v6` [.gitea/workflows/docker-snapshot.yml:53-53](), [.github/workflows/build-snapshot.yml:78-102]().

Sources: [Dockerfile:1-58](), [.gitea/workflows/docker-snapshot.yml:1-64](), [.gitea/workflows/docker-release.yml:1-65](), [vite.config.ts:105-121](), [.github/workflows/build-snapshot.yml:1-142](), [.github/workflows/build-release.yml:1-144]()

---

## Systemd Service Configuration

For bare-metal or binary deployments on Linux systems, service lifecycle management is handled via systemd.

### Service Definition (`etc/systemd/ezbookkeeping.service`)
The provided service configuration ensures:
- Execution under the unprivileged `ezbookkeeping` user and group.
- Execution of the binary in server run mode from `/usr/local/bin/ezbookkeeping`.
- Automatic service restart upon unexpected failure.
- Proper sequencing, ensuring network interfaces and external database engines (MySQL, MariaDB, PostgreSQL) are active prior to startup.

Sources: [etc/systemd/ezbookkeeping.service]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/converters/alipay/alipay_transaction_data_csv_file_importer_test.go](pkg/converters/alipay/alipay_transaction_data_csv_file_importer_test.go)
- [pkg/converters/alipay/alipay_transaction_data_row_parser.go](pkg/converters/alipay/alipay_transaction_data_row_parser.go)
- [pkg/converters/datatable/common_data_table.go](pkg/converters/datatable/common_data_table.go)
- [pkg/converters/default/default_transaction_data_json_file_importer.go](pkg/converters/default/default_transaction_data_json_file_importer.go)
- [pkg/converters/default/default_transaction_plain_text_data_table.go](pkg/converters/default/default_transaction_plain_text_data_table.go)
- [pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer_test.go](pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer_test.go)
- [pkg/converters/wechat/wechat_pay_transaction_data_row_parser.go](pkg/converters/wechat/wechat_pay_transaction_data_row_parser.go)
- [pkg/exchangerates/bank_of_canada_datasource_test.go](pkg/exchangerates/bank_of_canada_datasource_test.go)
- [pkg/exchangerates/bank_of_israel_datasource_test.go](pkg/exchangerates/bank_of_israel_datasource_test.go)
- [pkg/exchangerates/central_bank_of_hungary_datasource_test.go](pkg/exchangerates/central_bank_of_hungary_datasource_test.go)
- [pkg/exchangerates/czech_national_bank_datasource_test.go](pkg/exchangerates/czech_national_bank_datasource_test.go)
- [pkg/exchangerates/danmarks_national_bank_datasource_test.go](pkg/exchangerates/danmarks_national_bank_datasource_test.go)
- [pkg/exchangerates/euro_central_bank_datasource_test.go](pkg/exchangerates/euro_central_bank_datasource_test.go)
- [pkg/exchangerates/national_bank_of_poland_datasource_test.go](pkg/exchangerates/national_bank_of_poland_datasource_test.go)
- [pkg/exchangerates/norges_bank_datasource_test.go](pkg/exchangerates/norges_bank_datasource_test.go)
- [pkg/exchangerates/swiss_national_bank_datasource_test.go](pkg/exchangerates/swiss_national_bank_datasource_test.go)
- [pkg/utils/converter.go](pkg/utils/converter.go)
- [pkg/utils/converter_test.go](pkg/utils/converter_test.go)
- [src/consts/currency.ts](src/consts/currency.ts)
- [src/core/currency.ts](src/core/currency.ts)
- [src/lib/__tests__/fiscal_year.test.ts](src/lib/__tests__/fiscal_year.test.ts)
- [src/lib/__tests__/math.test.ts](src/lib/__tests__/math.test.ts)
- [src/lib/calendar/__tests__/chinese_calendar.test.ts](src/lib/calendar/__tests__/chinese_calendar.test.ts)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



This page details the testing infrastructure within the ezBookKeeping codebase, covering both the Go backend and the Vue.js frontend. The purpose of this documentation is to provide a comprehensive understanding of how unit tests are structured, implemented, and executed for various components, including data converters, exchange rate services, utility functions, amount parsing, and frontend logic.

## Go Unit Tests

Go unit tests are primarily located within the `pkg/` directory, co-located with the source code they test. These tests leverage Go's built-in testing framework and the `github.com/stretchr/testify/assert` library for expressive and robust assertions. Test data and fixtures are often embedded directly within test files or referenced from test fixtures.

Sources:
- [pkg/converters/alipay/alipay_transaction_data_csv_file_importer_test.go:1-139]()
- [pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer_test.go:1-148]()

### Converters Testing

The `pkg/converters` package contains logic for importing transaction data from various sources (e.g., Alipay, WeChat Pay, OFX, GnuCash). Unit tests for these converters ensure that parsing logic correctly extracts and transforms raw data into internal transaction models.

#### Alipay Converter Tests

Tests for the Alipay CSV file importer, such as `pkg/converters/alipay/alipay_transaction_data_csv_file_importer_test.go`(), demonstrate how different CSV data scenarios are handled using `alipay_transaction_data_row_parser.go` [pkg/converters/alipay/alipay_transaction_data_row_parser.go:1-135]().

*   **Fixture Data:** Test data is provided as multi-line strings, simulating actual Alipay CSV files [pkg/converters/alipay/alipay_transaction_data_csv_file_importer_test.go:27-36]().
*   **Encoding Handling:** The tests explicitly handle character encodings, such as `simplifiedchinese.GB18030` [pkg/converters/alipay/alipay_transaction_data_csv_file_importer_test.go:37]().
*   **Transaction Type Mapping:** Tests verify mapping of statuses and product names to internal types (`models.TRANSACTION_DB_TYPE_INCOME`, `models.TRANSACTION_DB_TYPE_EXPENSE`, `models.TRANSACTION_DB_TYPE_TRANSFER_OUT`) [pkg/converters/alipay/alipay_transaction_data_csv_file_importer_test.go:50-77]().
*   **Refund Handling:** `TestAlipayCsvFileImporterParseImportedData_ParseRefundTransaction`() validates negative amounts for expense refunds [pkg/converters/alipay/alipay_transaction_data_csv_file_importer_test.go:97-125]().

Sources:
- [pkg/converters/alipay/alipay_transaction_data_csv_file_importer_test.go:1-139]()
- [pkg/converters/alipay/alipay_transaction_data_row_parser.go:1-135]()

#### WeChat Pay Converter Tests

WeChat Pay converter tests in `pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer_test.go`() validate parsing of WeChat Pay CSV data using `pkg/converters/wechat/wechat_pay_transaction_data_row_parser.go` [pkg/converters/wechat/wechat_pay_transaction_data_row_parser.go:1-130]().

*   **Fixture Data:** Embedded strings mimic WeChat Pay CSV layouts [pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer_test.go:25-34]().
*   **Transaction Type and Status Mapping:** Verifies income/expense mappings and current status fields [pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer_test.go:45-74]().
*   **Invalid Data Handling:** Tests include scenarios for invalid time formats, ensuring appropriate error responses [pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer_test.go:123-148]().

Sources:
- [pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer_test.go:1-148]()
- [pkg/converters/wechat/wechat_pay_transaction_data_row_parser.go:1-130]()

### Exchange Rates Testing

The `pkg/exchangerates` package handles fetching and parsing exchange rate data from multiple national banks.

#### National Bank of Poland Data Source Tests

Tests for the National Bank of Poland data source are located in `pkg/exchangerates/national_bank_of_poland_datasource_test.go`().

*   **XML Fixtures:** String constants simulate API responses containing `ExchangeRatesTable` and `Rates` [pkg/exchangerates/national_bank_of_poland_datasource_test.go:12-27]().
*   **Base Currency & Time Extraction:** Verifies extraction of base currency (`PLN`) and effective dates into Unix timestamps [pkg/exchangerates/national_bank_of_poland_datasource_test.go:29-45]().
*   **Error Handling:** Tests cover blank contents, empty exchange tables, and invalid rates [pkg/exchangerates/national_bank_of_poland_datasource_test.go:63-174]().

Sources:
- [pkg/exchangerates/national_bank_of_poland_datasource_test.go:1-174]()

#### Bank of Canada Data Source Tests

Tests for the Bank of Canada data source are located in `pkg/exchangerates/bank_of_canada_datasource_test.go`().

*   **JSON Fixtures:** Validates JSON structures with `observations` containing foreign exchange observations against CAD [pkg/exchangerates/bank_of_canada_datasource_test.go:12-30]().
*   **Rate Conversion:** Asserts correct rate parsing and inverted calculations [pkg/exchangerates/bank_of_canada_datasource_test.go:50-68]().

Sources:
- [pkg/exchangerates/bank_of_canada_datasource_test.go:1-197]()

#### Czech National Bank Data Source Tests

Tests for the Czech National Bank data source are located in `pkg/exchangerates/czech_national_bank_datasource_test.go`().

*   **CSV-like Fixtures:** Validates header parsing, country/currency columns, and exchange rate calculations [pkg/exchangerates/czech_national_bank_datasource_test.go:12-16]().
*   **Robustness Checks:** Asserts error handling on missing headers, invalid currencies, and zero amounts [pkg/exchangerates/czech_national_bank_datasource_test.go:51-184]().

Sources:
- [pkg/exchangerates/czech_national_bank_datasource_test.go:1-184]()

### Utils and Helpers Testing

The `pkg/utils` package contains foundational helper functions tested across modules like `pkg/utils/converter.go`() and `pkg/utils/converter_test.go`().

*   **Amount Parsing and Formatting:** Validates `ParseAmount` and `FormatAmount` conversions between integer storage values (cents) and decimal string representations [pkg/utils/converter.go:105-176](). These are tested in `pkg/utils/converter_test.go` [pkg/utils/converter_test.go:127-228]().
*   **Slice and Object Operations:** Validates slice manipulations and object cloning mechanisms.

Sources:
- [pkg/utils/converter.go:105-176]()
- [pkg/utils/converter_test.go:127-228]()

### Go Unit Test Workflow

```mermaid
graph TD
    Developer["Developer"] -->|"Writes Go Code"| CodePackage["pkg/*"]
    CodePackage --> AlipayTest["alipay_transaction_data_csv_file_importer_test.go"]
    CodePackage --> WeChatPayTest["wechat_pay_transaction_data_csv_file_importer_test.go"]
    CodePackage --> NBPTest["national_bank_of_poland_datasource_test.go"]
    CodePackage --> BOCCTest["bank_of_canada_datasource_test.go"]
    CodePackage --> CzechTest["czech_national_bank_datasource_test.go"]
    CodePackage --> UtilsTest["converter_test.go"]

    AlipayTest -->|"Parses"| AlipayFixture["Alipay CSV Fixtures"]
    WeChatPayTest -->|"Parses"| WeChatPayFixture["WeChat Pay CSV Fixtures"]
    NBPTest -->|"Parses"| NBPFixture["XML Exchange Rate Fixtures"]
    BOCCTest -->|"Parses"| BOCCFixture["Bank of Canada JSON Fixtures"]
    CzechTest -->|"Parses"| CzechFixture["Czech National Bank Fixtures"]
    UtilsTest -->|"Validates"| ParseAmountFunc["ParseAmount & FormatAmount"]

    AlipayTest --> Testify["github.com/stretchr/testify/assert"]
    WeChatPayTest --> Testify
    NBPTest --> Testify
    BOCCTest --> Testify
    CzechTest --> Testify
    UtilsTest --> Testify

    Testify --> TestResults["go test Execution Results"]
```
Title: "Go Unit Test Workflow"

Sources:
- [pkg/converters/alipay/alipay_transaction_data_csv_file_importer_test.go:1-95]()
- [pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer_test.go:1-94]()
- [pkg/exchangerates/national_bank_of_poland_datasource_test.go:1-62]()
- [pkg/exchangerates/bank_of_canada_datasource_test.go:1-69]()
- [pkg/exchangerates/czech_national_bank_datasource_test.go:1-50]()
- [pkg/utils/converter_test.go:127-228]()

---

## Frontend Vitest Tests

The frontend uses Vitest for unit testing configured via `vitest.config.ts` and `tsconfig.json`. Tests reside under `src/lib/__tests__` and `src/core/__tests__`.

Sources:
- [tsconfig.json:1-23]()
- [vitest.config.ts:1-1]()

### Frontend Test Structure

```mermaid
graph TD
    SrcDir["src/"] --> LibDir["src/lib/"]
    SrcDir --> CoreDir["src/core/"]

    LibDir --> LibTests["src/lib/__tests__/"]
    CoreDir --> CoreTests["src/core/__tests__/"]

    LibTests --> DatetimeTest["datetime.test.ts"]
    LibTests --> MathTest["math.test.ts"]
    LibTests --> FiscalYearTest["fiscal_year.test.ts"]
```
Title: "Frontend Test File Structure"

Sources:
- [tsconfig.json:1-23]()
- [src/lib/__tests__/math.test.ts:1-1]()

### Datetime Utilities Tests

The `src/lib/datetime.ts` file contains various utility functions for date and time manipulation, which are thoroughly tested in `src/lib/__tests__/datetime.test.ts`(). These tests ensure correct handling of timezones, daylight saving time (DST), and date range shifting.

*   **`getShiftedDateRange` Function:** This function is responsible for shifting a given date range by a specified number of months. Tests cover various scenarios:
    *   **Timezone without DST (Asia/Shanghai):** Verifies shifting of full months, multiple months, across years, and handling of leap years and month-end clamping [src/lib/__tests__/datetime.test.ts:15-176]().
    *   **Timezone with DST (America/New_York):** Tests ensure that DST transitions are correctly handled when shifting date ranges [src/lib/__tests__/datetime.test.ts:178-500]().
    *   **Timezone with DST (Europe/London):** Validates DST handling for European timezones [src/lib/__tests__/datetime.test.ts:502-824]().
    *   **Timezone with DST (Australia/Sydney):** Covers DST transitions in the Southern Hemisphere [src/lib/__tests__/datetime.test.ts:826-1050]().
*   **Moment.js Integration:** The tests use `moment-timezone` to set default timezones and create Unix timestamps for consistent testing [src/lib/__tests__/datetime.test.ts:3-8, 19-20]().

Sources:
- [src/lib/datetime.ts:1-159]()
- [src/lib/__tests__/datetime.test.ts:1-176]()

### Frontend Test Workflow

```mermaid
graph TD
    Dev["Developer"] -->|"Writes TS/Vue"| FrontendCode["src/core/ or src/lib/"]
    FrontendCode --> TestFile["src/lib/__tests__/datetime.test.ts"]
    FrontendCode --> MathTestFile["src/lib/__tests__/math.test.ts"]
    FrontendCode --> FiscalYearTestFile["src/lib/__tests__/fiscal_year.test.ts"]
    
    TestFile --> VitestRunner["Vitest Test Runner"]
    MathTestFile --> VitestRunner
    FiscalYearTestFile --> VitestRunner
    
    VitestRunner --> JSDOM["JSDOM Browser Simulation"]
    VitestRunner --> Coverage["Test Results & Coverage Report"]
```
Title: "Frontend Vitest Test Workflow"

Sources:
- [tsconfig.json:1-23]()
- [src/lib/__tests__/datetime.test.ts:1-176]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/database.go](cmd/database.go)
- [cmd/user_data.go](cmd/user_data.go)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/explorers.go](pkg/api/explorers.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/duplicatechecker/duplicate_checker_type.go](pkg/duplicatechecker/duplicate_checker_type.go)
- [pkg/errs/error.go](pkg/errs/error.go)
- [pkg/models/explorer.go](pkg/models/explorer.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/users.go](pkg/services/users.go)
- [pkg/uuid/uuid_type.go](pkg/uuid/uuid_type.go)

</details>



ezBookkeeping provides command-line tools for developers and administrators to manage users, automate operations, and interact with the application programmatically.

This page serves as a high-level parent overview of development and administrative tools. For detailed instructions and implementation specifics, refer to the child pages:
- [CLI Tools Overview](#9.1) — Document the CLI architecture using `urfave/cli`, initialization, and available command categories.
- [Administrative CLI Commands](#9.2) — Detail user management commands, data operations, token management, and data integrity checking.

---

## Overview of Tool Types

| Tool Type | Purpose | Execution Context | Implementation Base |
| :--- | :--- | :--- | :--- |
| **ebktools Scripts** | Call REST APIs for transaction management and AI integration | External client / Shell | REST API via `pkg/api` |
| **Administrative Commands** | User management, session control, and database updates | Server-side binary | `pkg/cli`, `cmd/database.go`, & `pkg/services` |
| **System Utilities** | Request ID parsing, mail testing, and UUID generation | Server-side binary | `pkg/log` & `pkg/uuid` |

Sources: [cmd/user_data.go:18-21](), [pkg/cli/user_data.go:22-50](), [cmd/database.go:13-23]()

---

## Development Tools Architecture

The following diagram shows how both types of tools integrate with the ezBookkeeping system, mapping CLI components to the underlying service layer.

### System Integration Map
```mermaid
graph TB
    subgraph "External_Client_Space"
        EbkShell["ebktools.sh"] -->|"REST API (JSON)"| GinServer["Gin_Web_Server"]
        EbkPs["ebktools.ps1"] -->|"REST API (JSON)"| GinServer
    end
    
    subgraph "Server_Binary_Space"
        CliBin["ezbookkeeping_CLI"] --> CmdUserData["cmd/user_data.go"]
        CliBin --> CmdDatabase["cmd/database.go"]
        CmdUserData --> UserDataCli["pkg/cli/UserDataCli"]
    end
    
    subgraph "Code_Entity_Space"
        GinServer --> UsersApi["pkg/api/UsersApi"]
        GinServer --> DataManagementsApi["pkg/api/DataManagementsApi"]
        UsersApi --> UserService["pkg/services/UserService"]
        DataManagementsApi --> UserService
        DataManagementsApi --> TokenService["pkg/services/TokenService"]
        DataManagementsApi --> AccountService["pkg/services/AccountService"]
        DataManagementsApi --> TransactionService["pkg/services/TransactionService"]
        DataManagementsApi --> TransactionCategoryService["pkg/services/TransactionCategoryService"]
        DataManagementsApi --> TransactionTagService["pkg/services/TransactionTagService"]
        
        UserDataCli --> AccountSvc["pkg/services/AccountService"]
        UserDataCli --> TxSvc["pkg/services/TransactionService"]
        UserDataCli --> CatSvc["pkg/services/TransactionCategoryService"]
        UserDataCli --> TagSvc["pkg/services/TransactionTagService"]
        UserDataCli --> UserSvc["pkg/services/UserService"]
        UserDataCli --> TwoFaSvc["pkg/services/TwoFactorAuthorizationService"]
        UserDataCli --> TokenSvc["pkg/services/TokenService"]
        UserDataCli --> ForgetPasswordsSvc["pkg/services/ForgetPasswordService"]
    end

    subgraph "Data_Persistence"
        UserSvc --> XormSess["xorm.Session"]
        XormSess --> UserModel["models.User"]
    end
```

Sources: [cmd/user_data.go:18-21](), [cmd/database.go:13-23](), [pkg/cli/user_data.go:22-50](), [pkg/api/users.go:21-28](), [pkg/api/data_managements.go:23-37](), [pkg/services/users.go:30-56](), [pkg/services/users.go:229-233]()

---

## API Client Tools (ebktools)

The `ebktools` scripts provide a command-line interface for calling ezBookkeeping REST APIs. These tools are designed for task automation, system integration, and supporting AI assistants through the Model Context Protocol (MCP). For complete details and command usage, see [CLI Tools Overview](#9.1).

Sources: [cmd/user_data.go:18-21]()

---

## Administrative CLI Commands

The `ezbookkeeping` binary provides server-side administrative commands defined using the `urfave/cli` framework (`github.com/urfave/cli/v3`) [cmd/user_data.go:7](). These include user data maintenance (`userdata`) [cmd/user_data.go:18-20]() and database maintenance (`database update`) [cmd/database.go:13-23]().

### CLI Command to Code Entity Map
```mermaid
graph LR
    subgraph "Natural_Language_Command"
        CmdStr["CMD: 'ezbookkeeping userdata user-add'"]
    end

    subgraph "CLI_Definition_Layer"
        UserDataCmd["cmd.UserData"]
        UserAddCmd["cmd.UserData.Commands[0]"]
    end

    subgraph "CLI_Implementation_Layer"
        UserDataCliObj["pkg.cli.UserDataCli"]
        AddNewUser["pkg.cli.UserDataCli.AddNewUser"]
    end

    subgraph "Service_Layer"
        UserServiceObj["pkg.services.UserService"]
        CreateUser["pkg.services.UserService.CreateUser"]
    end

    CmdStr --> UserDataCmd
    UserDataCmd --> UserAddCmd
    UserAddCmd --> UserDataCliObj
    UserDataCliObj --> AddNewUser
    AddNewUser --> UserServiceObj
    UserServiceObj --> CreateUser
```

Sources: [cmd/user_data.go:18-25](), [pkg/cli/user_data.go:53-105](), [pkg/services/users.go:186-233]()

### Administrative Capabilities
For detailed coverage of user management, session control, security settings, database structure updates, and data integrity operations, see [Administrative CLI Commands](#9.2).

Sources: [cmd/user_data.go:23-260](), [cmd/database.go:13-23](), [pkg/models/user.go:87-128](), [pkg/cli/user_data.go:53-105]()

---

## Integration with Web Application

Both tool types complement the web-based user interface by providing programmatic access and administrative control over core database models such as `models.User` [pkg/models/user.go:87-128]().

| CLI Command / Tool | Service Method | Web API Handler |
| :--- | :--- | :--- |
| `user-add` | `UserService.CreateUser` [pkg/services/users.go:186]() | `UsersApi.UserRegisterHandler` [pkg/api/users.go:50-86]() |
| `user-session-new` | `TokenService.CreateToken` | `AuthorizationsApi.AuthorizeHandler` |
| `user-set-email-verified` | `UserService.SetUserEmailVerified` | `UsersApi.UserEmailVerifyHandler` [pkg/api/users.go:153-183]() |

Sources: [pkg/cli/user_data.go:95](), [pkg/api/users.go:50-86](), [pkg/api/users.go:153-183](), [pkg/services/users.go:186]()

---

# Page: CLI Tools Overview

# CLI Tools Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/database.go](cmd/database.go)
- [cmd/utility.go](cmd/utility.go)
- [pkg/api/amap_api_proxies.go](pkg/api/amap_api_proxies.go)
- [pkg/api/explorers.go](pkg/api/explorers.go)
- [pkg/core/context.go](pkg/core/context.go)
- [pkg/core/context_cli.go](pkg/core/context_cli.go)
- [pkg/core/context_cron.go](pkg/core/context_cron.go)
- [pkg/core/context_null.go](pkg/core/context_null.go)
- [pkg/core/handler.go](pkg/core/handler.go)
- [pkg/duplicatechecker/duplicate_checker_type.go](pkg/duplicatechecker/duplicate_checker_type.go)
- [pkg/errs/error.go](pkg/errs/error.go)
- [pkg/errs/global.go](pkg/errs/global.go)
- [pkg/errs/mail.go](pkg/errs/mail.go)
- [pkg/errs/system.go](pkg/errs/system.go)
- [pkg/errs/transaction_category.go](pkg/errs/transaction_category.go)
- [pkg/mail/default_mailer.go](pkg/mail/default_mailer.go)
- [pkg/mail/mailer_container.go](pkg/mail/mailer_container.go)
- [pkg/middlewares/request_id.go](pkg/middlewares/request_id.go)
- [pkg/models/explorer.go](pkg/models/explorer.go)
- [pkg/requestid/default_request_id_generator.go](pkg/requestid/default_request_id_generator.go)
- [pkg/requestid/default_request_id_generator_test.go](pkg/requestid/default_request_id_generator_test.go)
- [pkg/requestid/request_id_container.go](pkg/requestid/request_id_container.go)
- [pkg/requestid/request_id_generator.go](pkg/requestid/request_id_generator.go)
- [pkg/utils/api.go](pkg/utils/api.go)
- [pkg/uuid/internal_generator.go](pkg/uuid/internal_generator.go)
- [pkg/uuid/internal_generator_test.go](pkg/uuid/internal_generator_test.go)
- [pkg/uuid/uuid_container.go](pkg/uuid/uuid_container.go)
- [pkg/uuid/uuid_generator.go](pkg/uuid/uuid_generator.go)
- [pkg/uuid/uuid_type.go](pkg/uuid/uuid_type.go)

</details>



This document describes the command-line interface (CLI) architecture and tools provided by ezBookkeeping for administrative tasks, server management, and system maintenance. The CLI enables server administrators to perform operations such as user management, data maintenance, security utilities, and database schema updates via terminal commands.

---

## Purpose and Scope

The CLI tools provide administrative access to ezBookkeeping's core functionality through a terminal interface. These tools are built using the `urfave/cli/v3` framework.

The primary entry point defines a structured command hierarchy:
- **Web Server Operations**: Running the primary HTTP web server via `cmd.WebServer` [cmd/webserver.go]().
- **Database Maintenance**: Managing database operations and migrations via `cmd.Database` [cmd/database.go:13-23]().
- **User Data Management**: Administrative user data operations via `cmd.UserData` [cmd/user_data.go]().
- **Cron Jobs**: Managing background tasks and scheduled routines via `cmd.CronJobs` [cmd/cron_jobs.go]().
- **Security Utilities**: Security and cryptographic tools via `cmd.SecurityUtils` [cmd/security.go]().
- **Utility Commands**: Diagnostics and maintenance tools via `cmd.Utilities` [cmd/utility.go:18-47]().

Sources: [cmd/database.go:13-23](), [cmd/utility.go:18-47]()

---

## CLI Architecture

The CLI architecture follows a layered pattern, separating command definition, system initialization, and service execution. 

### Code Entity Mapping: Command to Implementation

The following diagram bridges the CLI command names used in the terminal to the specific Go structs and functions that implement them across the codebase.

Title: CLI Command to Implementation Mapping
```mermaid
graph TB
    subgraph EntryPoint["ezbookkeeping.go"]
        main["main()"]
        rootCmd["cli.Command (ezBookkeeping)"]
    end

    subgraph CommandDefinitions["cmd/"]
        securityCmd["SecurityUtils (cmd/security.go)"]
        userDataCmd["UserData (cmd/user_data.go)"]
        webServerCmd["WebServer (cmd/webserver.go)"]
        databaseCmd["Database (cmd/database.go)"]
        cronJobsCmd["CronJobs (cmd/cron_jobs.go)"]
        utilitiesCmd["Utilities (cmd/utility.go)"]
    end
    
    subgraph InitializationModule["cmd/base.go"]
        bindAction["bindAction()"]
    end

    subgraph SecurityImplementation["cmd/security.go"]
        securityCmd --> genSecretKeyCmd["gen-secret-key (subcommand)"]
        genSecretKeyCmd --> genSecretKeyAction["genSecretKey()"]
        genSecretKeyAction --> randGen["utils.GetRandomNumberOrLetter()"]
    end

    subgraph DatabaseImplementation["cmd/database.go"]
        databaseCmd --> updateCmd["update (subcommand)"]
        updateCmd --> updateDatabaseStructure["updateDatabaseStructure()"]
        updateDatabaseStructure --> updateAllTables["updateAllDatabaseTablesStructure()"]
        updateAllTables --> syncStructs["datastore.Container.UserStore.SyncStructs()"]
    end

    subgraph UtilityImplementation["cmd/utility.go"]
        utilitiesCmd --> parseRequestIdCmd["parse-default-request-id (subcommand)"]
        parseRequestIdCmd --> parseRequestIdAction["parseRequestId()"]
        parseRequestIdAction --> requestIdGen["requestid.NewDefaultRequestIdGenerator()"]
    end
    
    main --> rootCmd
    rootCmd --> webServerCmd
    rootCmd --> databaseCmd
    rootCmd --> userDataCmd
    rootCmd --> cronJobsCmd
    rootCmd --> securityCmd
    rootCmd --> utilitiesCmd
    genSecretKeyAction -.-> bindAction
    updateDatabaseStructure -.-> bindAction
    parseRequestIdAction -.-> bindAction
```

The `bindAction` function [cmd/base.go:16]() is a crucial part of the CLI architecture, wrapping the actual action functions to ensure that system initialization (`initializeSystem`) is called before command logic executes.

Sources: [cmd/base.go:16](), [cmd/security.go:13-50](), [cmd/database.go:13-23](), [cmd/database.go:25-43](), [cmd/utility.go:18-47](), [pkg/requestid/default_request_id_generator.go:54-70]()

### CLI Execution Flow and System Initialization

CLI commands follow a strict initialization sequence before executing business logic. This is encapsulated in the `initializeSystem` call, which sets up the global configuration container and initializes internal providers.

Title: CLI System Initialization Sequence
```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant CLI as "urfave/cli/v3"
    participant BindAction as "cmd/base.go: bindAction"
    participant Init as "cmd/initializer.go: initializeSystem"
    participant DS as "pkg/datastore: InitializeDataStore"
    participant Log as "pkg/log: SetLoggerConfiguration"
    participant Storage as "pkg/storage: InitializeStorageContainer"
    participant LLM as "pkg/llm: InitializeLargeLanguageModelProvider"
    participant UUID as "pkg/uuid: InitializeUuidGenerator"
    participant DupChecker as "pkg/duplicatechecker: InitializeDuplicateChecker"
    participant Avatars as "pkg/avatars: InitializeAvatarProvider"
    participant Mail as "pkg/mail: InitializeMailer"
    participant ExchangeRates as "pkg/exchangerates: InitializeExchangeRatesDataSource"
    
    Admin->>CLI: "Execute command (e.g. database update)"
    CLI->>BindAction: "bindAction(actionFunc)"
    BindAction->>Init: "initializeSystem(CliContext)"
    Init->>Init: "LoadConfiguration(path)"
    Init->>DS: "InitializeDataStore(config)"
    Init->>Log: "SetLoggerConfiguration(config)"
    Init->>Storage: "InitializeStorageContainer(config)"
    Init->>LLM: "InitializeLargeLanguageModelProvider(config)"
    Init->>UUID: "InitializeUuidGenerator(config)"
    Init->>DupChecker: "InitializeDuplicateChecker(config)"
    Init->>Avatars: "InitializeAvatarProvider(config)"
    Init->>Mail: "InitializeMailer(config)"
    Init->>ExchangeRates: "InitializeExchangeRatesDataSource(config)"
    Init-->>BindAction: "Config & Providers Ready"
    BindAction->>CLI: "Execute actionFunc"
```

Sources: [cmd/initializer.go:21-155](), [cmd/base.go:16]()

---

## Available Command Categories

### System Initialization and Global Flags
All CLI commands support global flags defined in the root command:
- `--conf-path`: Specifies a custom configuration file path.
- `--no-boot-log`: Disables logging during the system boot process.

The `initializeSystem` function in `cmd/initializer.go` handles the setup of DataStore, Logger, Object Storage, LLM, UUID generator, Duplicate Checker, Avatars, Mailer, and Exchange Rates providers.

Sources: [cmd/initializer.go:21-146]()

### Security Utilities (`security`)
The `SecurityUtils` command group provides security-related maintenance tools:
- `gen-secret-key`: Generates a random secret key with a specified length using random number and letter generators [cmd/security.go:18-41]().

Sources: [cmd/security.go:13-50]()

### Database Maintenance (`database`)
The `Database` command group provides database maintenance operations:
- `update`: Updates database structures by synchronizing ORM models via `updateAllDatabaseTablesStructure` [cmd/database.go:18-21](), calling `SyncStructs` on user, token, account, transaction, two-factor, tag, template, picture, and other entity tables [cmd/database.go:45-193]().

Sources: [cmd/database.go:13-193]()

### User Data Management (`userdata`)
The `UserData` command group provides tools for managing user accounts and their data through underlying service layers.
- `user-add`: Adds a new user.
- `user-get`: Retrieves and displays user information.
- `user-modify-password`: Changes a user's password and revokes existing tokens.
- `user-enable` / `user-disable`: Enables or disables a user account.
- `user-delete`: Deletes a specified user.

Sources: [cmd/user_data.go:1-1000]()

### Utilities (`utility`)
The `Utilities` command group provides general diagnostic and maintenance functions:
- `parse-default-request-id`: Parses a request ID generated by the default request generator and shows detailed components such as server unique ID, instance unique ID, elapsed time today, request sequence ID, client IP, and port [cmd/utility.go:22-33](), [cmd/utility.go:49-75]().
- `send-test-mail`: Sends a test email to a specified address using the configured mailer service [cmd/utility.go:35-45](), [cmd/utility.go:77-103]().

Sources: [cmd/utility.go:18-47](), [cmd/utility.go:49-103]()

---

## Technical Details: Service Layer Integration

### Logging and Error Handling
The CLI utilizes logrus-based logging initialized in `pkg/log/logger.go`, defining specialized loggers including `bootLogger`, `cliLogger`, and `defaultLogger`. Log levels and output sinks are dynamically configured via `SetLoggerConfiguration`.

Sources: [pkg/log/logger.go:1-142]()

### Security and Sensitive Data Masking
When logging configuration states during boot or CLI execution, the application executes `getConfigWithoutSensitiveData` to scrub sensitive credentials—such as database passwords, secret keys, and API tokens—replacing them with masked indicators. Additionally, utility packages provide secure cryptographic and encoding routines.

Sources: [cmd/initializer.go:157-234]()

---

# Page: Administrative CLI Commands

# Administrative CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/user_data.go](cmd/user_data.go)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/users.go](pkg/services/users.go)

</details>



This page details the administrative command-line interface (CLI) commands available in ezBookkeeping for user management, session control, token operations, and data integrity checking. These commands bypass the web API and interact directly with underlying services and data stores [cmd/user_data.go:1-19](), [pkg/cli/user_data.go:22-33]().

## Command Overview

The `userdata` command group provides administrative operations organized into user management, session control, and data integrity [cmd/user_data.go:18-21]().

**Complete Command List:**

| Command | Description | Key Flags | Sources |
|:---|:---|:---|:---|
| `user-add` | Create new user account | `--username, --email, --nickname, --password, --default-currency` | [cmd/user_data.go:22-58]() |
| `user-get` | Display user information | `--username` | [cmd/user_data.go:59-71]() |
| `user-modify-password` | Change user password | `--username, --password` | [cmd/user_data.go:73-90]() |
| `user-enable` | Enable disabled user account | `--username` | [cmd/user_data.go:92-103]() |
| `user-disable` | Disable user account | `--username, --remain-sessions` | [cmd/user_data.go:105-122]() |
| `user-set-restrict-features` | Set feature restrictions (replace) | `--username, --features` | [cmd/user_data.go:124-141]() |
| `user-add-restrict-features` | Add feature restrictions | `--username, --features` | [cmd/user_data.go:143-160]() |
| `user-remove-restrict-features` | Remove feature restrictions | `--username, --features` | [cmd/user_data.go:162-179]() |
| `user-resend-verify-email` | Resend email verification | `--username` | [cmd/user_data.go:181-192]() |
| `user-set-email-verified` | Mark email as verified | `--username` | [cmd/user_data.go:194-205]() |
| `user-set-email-unverified` | Mark email as unverified | `--username` | [cmd/user_data.go:207-218]() |
| `user-delete` | Soft-delete user account | `--username` | [cmd/user_data.go:220-231]() |
| `user-2fa-disable` | Disable two-factor authentication | `--username` | [cmd/user_data.go:233-244]() |
| `user-session-list` | List all active sessions | `--username` | [cmd/user_data.go:246-257]() |
| `user-session-new` | Create API/MCP token | `--username, --type, --expiresInSeconds` | [cmd/user_data.go:259-282]() |
| `user-session-revoke` | Revoke specific token | `--token` | [cmd/user_data.go:284-301]() |
| `user-session-clear` | Clear all user sessions | `--username` | [cmd/user_data.go:303-316]() |
| `send-password-reset-mail` | Send password reset email | `--username` | [cmd/user_data.go:318-339]() |
| `transaction-check` | Verify data integrity | `--username` | [cmd/user_data.go:341-356]() |
| `transaction-import` | Import transactions from file | `--username, --file, --type` | [cmd/user_data.go:358-376]() |
| `transaction-export` | Export transactions to file | `--username, --file, --type` | [cmd/user_data.go:378-399]() |

Sources: [cmd/user_data.go:18-399]()

## CLI Architecture

### Command Execution Flow

The CLI infrastructure bridges command-line arguments to the internal service layer using a structured container pattern and the `urfave/cli` framework. This architecture maps CLI commands directly to functions defined in `cmd/user_data.go` [cmd/user_data.go:1-100]() and business logic in `pkg/cli/user_data.go` [pkg/cli/user_data.go:1-50]().

Title: "CLI Command Processing Flow"
```mermaid
graph TB
    subgraph "CLI Layer"
    CLI["main.go"]
    Router["cmd.UserData cmd/user_data.go"]
    Binding["bindAction cmd/base.go"]
    end

    subgraph "Logic Layer"
    Init["initializeSystem settings.Container"]
    Handler["addNewUser cmd/user_data.go"]
    CliService["cli.UserDataCli pkg/cli/user_data.go"]
    end

    subgraph "Entity Layer"
    Services["services.UserService pkg/services/users.go"]
    DB[("datastore.Container xorm.Session")]
    end
    
    CLI --> Router
    Router --> Binding
    Binding --> Init
    Init --> Handler
    Handler --> CliService
    CliService --> Services
    Services --> DB
    
    Init -.->|"Load settings"| Config["settings.Container"]
    Init -.->|"Initialize"| DBConn["datastore.Container"]
```

Sources: [cmd/user_data.go:18-393](), [pkg/cli/user_data.go:1-50](), [pkg/services/users.go:30-58]()

### Key Components

The CLI system uses a layered architecture:

1. **Command Definition Layer** [cmd/user_data.go:18-393](): Defines `cli.Command` structs using the `urfave/cli/v3` framework with flags and action bindings.
2. **CLI Service Layer** [pkg/cli/user_data.go:22-33](): `UserDataCli` struct aggregates all service dependencies (e.g., `services.UserService`, `services.TokenService`) and provides CLI-specific operations.
3. **Business Logic Layer**: Delegates to existing service singletons like `services.Users` [pkg/services/users.go:39-57]() and `services.Tokens` [pkg/cli/user_data.go:47]().
4. **Data Access Layer**: Services use Xorm ORM to interact with the database via `datastore.Container` [pkg/services/users.go:14]().

Sources: [cmd/user_data.go:18-393](), [pkg/cli/user_data.go:22-33](), [pkg/services/users.go:39-57]()

## User Management Commands

### Creating Users

**Command: `user-add`**

Creates a new user account with specified credentials and default settings. This bypasses the web registration flow and email verification requirements [cmd/user_data.go:23-58]().

```bash
ezbookkeeping userdata user-add \
  --username "john_doe" \
  --email "john@example.com" \
  --nickname "John Doe" \
  --password "secure_password" \
  --default-currency "USD"
```

**Implementation Details:**

Title: "User Creation Sequence"
```mermaid
sequenceDiagram
    participant CLI as "cmd.addNewUser cmd/user_data.go"
    participant UDC as "cli.UserDataCli pkg/cli/user_data.go"
    participant US as "services.UserService pkg/services/users.go"
    participant DB as "xorm.Session datastore.Container"
    
    CLI->>UDC: AddNewUser(username, email, nickname, password, currency)
    UDC->>UDC: Validate inputs & validators.AllCurrencyNames
    UDC->>UDC: Create models.User with defaults
    Note over UDC: FirstDayOfWeek=WEEKDAY_SUNDAY<br/>TransactionEditScope=TRANSACTION_EDIT_SCOPE_ALL
    UDC->>US: CreateUser(user, noPassword=false)
    US->>US: ExistsUsername & ExistsEmail checks
    US->>US: utils.GetRandomString for salt
    US->>US: utils.EncodePassword(password, salt)
    US->>US: GenerateUuid(uuid.UUID_TYPE_USER)
    US->>DB: sess.Insert(user)
    DB-->>US: Success
    US-->>UDC: Success
    UDC-->>CLI: Return models.User
```

Sources: [cmd/user_data.go:23-58](), [pkg/cli/user_data.go:52-105](), [pkg/services/users.go:186-233]()

The command creates a user with these defaults:
* `FirstDayOfWeek`: Sunday (`core.WEEKDAY_SUNDAY`) [pkg/cli/user_data.go:90]()
* `TransactionEditScope`: All transactions editable (`models.TRANSACTION_EDIT_SCOPE_ALL`) [pkg/cli/user_data.go:91]()
* `FeatureRestriction`: Inherited from server config's `DefaultFeatureRestrictions` [pkg/cli/user_data.go:92]()
* Password is salted and hashed using `utils.EncodePassword()` [pkg/services/users.go:218]()
* UID is generated using `GenerateUuid(uuid.UUID_TYPE_USER)` [pkg/services/users.go:211]()

Sources: [cmd/user_data.go:23-58](), [pkg/cli/user_data.go:52-105](), [pkg/services/users.go:186-233](), [pkg/models/user.go:86-125]()

### Password and Security

**Command: `user-modify-password`**

Updates a user's password and revokes all existing tokens to force re-authentication [cmd/user_data.go:73-90](), [pkg/cli/user_data.go:124-170]().

**Token Revocation Process:**
The command automatically revokes all tokens created before the password change using `DeleteTokensBeforeTime` [pkg/cli/user_data.go:161]().

**Command: `send-password-reset-mail`**

Sends a password reset email to the user [cmd/user_data.go:318-339]().
* Creates a password reset token using `tokens.CreatePasswordResetTokenWithoutUserAgent` [pkg/cli/user_data.go:191]().
* Calls `forgetPasswords.SendPasswordResetEmail` [pkg/cli/user_data.go:198]().

Sources: [cmd/user_data.go:73-90](), [cmd/user_data.go:318-339](), [pkg/cli/user_data.go:124-206]()

### Feature Restrictions

Feature restrictions use a bitmask pattern (`core.UserFeatureRestrictions`) to control user capabilities [pkg/models/user.go:117]().

**Commands:**
* `user-set-restrict-features`: Replaces the current bitmask [cmd/user_data.go:124-141]().
* `user-add-restrict-features`: Performs a bitwise OR to add restrictions [cmd/user_data.go:143-160]().
* `user-remove-restrict-features`: Performs a bitwise AND NOT to remove restrictions [cmd/user_data.go:162-179]().

Sources: [cmd/user_data.go:124-179](), [pkg/models/user.go:117]()

### Two-Factor Authentication (2FA)

**Command: `user-2fa-disable`**

Disables 2FA for a specified user. This command is useful if a user loses their 2FA device or recovery codes [cmd/user_data.go:233-244]().

Title: "Disable 2FA Sequence"
```mermaid
sequenceDiagram
    participant CLI as "cmd.disableUser2FA cmd/user_data.go"
    participant UDC as "cli.UserDataCli pkg/cli/user_data.go"
    participant US as "services.UserService pkg/services/users.go"
    participant TFAS as "services.TwoFactorAuthorizationService"
    participant TS as "services.TokenService"
    participant DB as "xorm.Session datastore.Container"

    CLI->>UDC: DisableUser2FA(username)
    UDC->>US: GetUserByUsername(username)
    US-->>UDC: models.User
    UDC->>TFAS: DeleteTwoFactorSetting(user.Uid)
    TFAS->>DB: DELETE FROM two_factor WHERE uid = user.Uid
    DB-->>TFAS: Success
    TFAS-->>UDC: Success
    UDC->>TFAS: DeleteTwoFactorRecoveryCodes(user.Uid)
    TFAS->>DB: DELETE FROM two_factor_recovery_code WHERE uid = user.Uid
    DB-->>TFAS: Success
    TFAS-->>UDC: Success
    UDC->>TS: DeleteTokensBeforeTime(user.Uid, now)
    TS->>DB: DELETE FROM user_token WHERE uid = user.Uid AND created_unix_time < now
    DB-->>TS: Success
    TS-->>UDC: Success
    UDC-->>CLI: Success
```

Sources: [cmd/user_data.go:233-244](), [pkg/cli/user_data.go:457-480]()

**Implementation Details:**
The `DisableUser2FA` function in `UserDataCli` first retrieves the user by username [pkg/cli/user_data.go:460](). It then calls `twoFactorAuthorizations.DeleteTwoFactorSetting` to remove the 2FA secret from the database. Subsequently, it calls `twoFactorAuthorizations.DeleteTwoFactorRecoveryCodes` to invalidate any recovery codes. Finally, it revokes all existing user tokens to ensure the user must re-authenticate without 2FA [pkg/cli/user_data.go:474]().

Sources: [cmd/user_data.go:233-244](), [pkg/cli/user_data.go:457-480]()

## Token Management Commands

### Creating Tokens

**Command: `user-session-new`**

Creates a new API or MCP token for programmatic access [cmd/user_data.go:259-282]().

```bash
# Create API token that expires in 30 days
ezbookkeeping userdata user-session-new --username "alice" --type "api" --expiresInSeconds 2592000
```

Sources: [cmd/user_data.go:259-282](), [pkg/cli/user_data.go:408-455]()

**Implementation Details:**
The logic validates the token type (`api` or `mcp`) and expiration. Depending on the type, it calls either `tokens.CreateAPITokenViaCli` or `tokens.CreateMCPTokenViaCli` [pkg/cli/user_data.go:408-455]().

Sources: [cmd/user_data.go:259-282](), [pkg/cli/user_data.go:408-455]()

## Data Operations

### Data Integrity Checking

**Command: `transaction-check`**

Performs comprehensive validation of all user data to detect inconsistencies [cmd/user_data.go:341-356]().

**Validation Logic:**
1. **Account Validation**: Verifies that every transaction references an existing account belonging to the user [pkg/cli/user_data.go:503-556]().
2. **Category Validation**: Verifies that every transaction references an existing category [pkg/cli/user_data.go:557-600]().
3. **Balance Reconciliation**: Recalculates account balances by iterating through all transactions and comparing the sum against the cached `Balance` in the `Account` model [pkg/cli/user_data.go:601-684]().

Sources: [cmd/user_data.go:341-356](), [pkg/cli/user_data.go:503-684]()

### Data Export

**Command: `transaction-export`**

Exports all user transactions to CSV or TSV format using a paginated fetch strategy (`pageCountForDataExport = 1000`) to manage memory [pkg/cli/user_data.go:20](), [pkg/cli/user_data.go:752-794]().

Sources: [cmd/user_data.go:378-399](), [pkg/cli/user_data.go:752-794]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/base.go](pkg/api/base.go)
- [pkg/api/transaction_pictures.go](pkg/api/transaction_pictures.go)
- [pkg/duplicatechecker/duplicate_checker.go](pkg/duplicatechecker/duplicate_checker.go)
- [pkg/duplicatechecker/duplicate_checker_container.go](pkg/duplicatechecker/duplicate_checker_container.go)
- [pkg/duplicatechecker/in_memory_duplicate_checker.go](pkg/duplicatechecker/in_memory_duplicate_checker.go)
- [pkg/models/transaction_picture_info.go](pkg/models/transaction_picture_info.go)
- [src/lib/services.ts](src/lib/services.ts)

</details>



This document provides a high-level overview of the ezBookkeeping REST API structure, authentication requirements, and common patterns. The API follows RESTful conventions and uses JSON for all data exchange. 

As a parent page, this section introduces the core API architecture and subsystems. For detailed documentation of specific API endpoint groups, refer to the child pages:
- [Transaction API](#10.1) — Document all transaction API endpoints including list, create, modify, delete, statistics, batch updates, pictures, and import/export
- [Account API](#10.2) — Document account management API endpoints including CRUD operations, reconciliation statements, and balance queries
- [Category and Tag API](#10.3) — Document category and tag management endpoints including hierarchical operations and tag groups
- [User API](#10.4) — Document user registration, authentication, profile management, external auths, and password reset endpoints
- [Statistics API](#10.5) — Document statistics endpoints for categorical analysis, trends, and asset tracking
- [Data Management API](#10.6) — Document data export, user data statistics, and data clearing endpoints
- [Template and Scheduled Transaction API](#10.7) — Document transaction template and scheduled transaction endpoints
- [System and Utility APIs](#10.8) — Document system endpoints including server settings, exchange rates, map/AMap proxies, QR codes, custom icons, and health checks

Sources: `[pkg/core/handler.go:18-34]()`

---

## API Architecture Overview

The ezBookkeeping API is built on top of web handlers utilizing structured request and response pipelines (`[pkg/core/handler.go:18-34]()`). Handlers process incoming HTTP requests, utilize configuration and duplication checks via `ApiUsingConfig` and `ApiUsingDuplicateChecker` (`[pkg/api/base.go:21-34](), [pkg/api/base.go:107-115]()`), and return uniform success or error structures (`[pkg/utils/api.go:31-69]()`).

Title: "ApiLayeredArchitecture"
```mermaid
graph TB
    subgraph "ClientSpace" ["Natural Language Space"]
        Client["HTTPClient"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        subgraph HandlerLayer ["Handler Layer (pkg/core/handler.go)"]
            ApiHandler["core.ApiHandlerFunc"]
            DataHandler["core.DataHandlerFunc"]
            ProxyHandler["core.ProxyHandlerFunc"]
        end
        
        subgraph ApiLayer ["API Implementations (pkg/api/*)"]
            PicApi["api.TransactionPicturesApi"]
            AmapApi["api.AmapApiProxy"]
            BaseApi["api.ApiUsingConfig"]
        end
        
        subgraph UtilityLayer ["Utility & Errs Layer (pkg/utils/*, pkg/errs/*)"]
            JsonErr["utils.GetJsonErrorResult"]
            JsonSuccess["utils.PrintJsonSuccessResult"]
            GlobalErrs["errs.ErrParameterInvalid"]
        end
    end
    
    Client --> ApiHandler
    ApiHandler --> PicApi
    DataHandler --> PicApi
    ProxyHandler --> AmapApi
    PicApi --> BaseApi
    PicApi --> JsonErr
    PicApi --> JsonSuccess
    JsonErr --> GlobalErrs
```

Sources: `[pkg/core/handler.go:18-34](), [pkg/api/base.go:21-34](), [pkg/utils/api.go:31-69]()`

---

## API Route Structure and Subsystems

The routing and execution flow ties together core handler definitions (`[pkg/core/handler.go:18-34]()`), base configurations (`[pkg/api/base.go:21-28]()`), and specialized proxies such as AMap services (`[pkg/api/amap_api_proxies.go:34-66]()`). 

Title: "ApiRouteHierarchy"
```mermaid
graph TB
    subgraph "ClientSpace" ["Natural Language Space"]
        RESTClient["RESTClient"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        subgraph Handlers ["Core Handlers (pkg/core/handler.go)"]
            HandlerDef["core.ApiHandlerFunc"]
            ProxyDef["core.ProxyHandlerFunc"]
        end

        subgraph Apis ["API Modules"]
            PicApiMod["api.TransactionPicturesApi"]
            AmapApiMod["api.AmapApiProxy"]
        end

        subgraph Proxies ["Proxy Endpoints"]
            AmapHandler["AmapApiProxyHandler"]
        end
    end

    RESTClient --> HandlerDef
    HandlerDef --> PicApiMod
    RESTClient --> ProxyDef
    ProxyDef --> AmapApiMod
    AmapApiMod --> AmapHandler
```

Sources: `[pkg/core/handler.go:18-34](), [pkg/api/base.go:21-28](), [pkg/api/amap_api_proxies.go:34-66]()`

---

## Authentication and Common Patterns

The API uses standard response rendering functions to handle JSON outputs, file downloads, error responses, and event streams (`[pkg/utils/api.go:31-155]()`). Request validation errors are automatically translated using helper functions like `GetDisplayErrorMessage` and `getValidationErrorText` (`[pkg/utils/api.go:16-29](), [pkg/utils/api.go:157-196]()`). General error codes and parameter validation messages are centralized in `pkg/errs` (`[pkg/errs/global.go:10-33](), [pkg/errs/global.go:35-108]()`).

Duplicate submission detection is supported via duplicate checkers (`[pkg/duplicatechecker/duplicate_checker.go:6-16](), [pkg/duplicatechecker/in_memory_duplicate_checker.go:14-27]()`), preventing repeated operations on sensitive endpoints like picture uploads and transactions.

Sources: `[pkg/utils/api.go:16-155](), [pkg/utils/api.go:157-196](), [pkg/errs/global.go:10-108](), [pkg/duplicatechecker/duplicate_checker.go:6-16](), [pkg/duplicatechecker/in_memory_duplicate_checker.go:14-27]()`

---

## API Sub-Categories Overview

ezBookkeeping's REST API is broken down into eight functional child pages:

1. **Transaction API**: For details, see [Transaction API](#10.1). Manages list retrieval, creation, modification, deletion, statistics, batch updates, attachments, and import/export pipelines.
2. **Account API**: For details, see [Account API](#10.2). Handles account CRUD operations, hierarchy management, reconciliation statements, and real-time balance queries.
3. **Category and Tag API**: For details, see [Category and Tag API](#10.3). Administer hierarchical transaction categories and tag group arrangements.
4. **User API**: For details, see [User API](#10.4). Implements user onboarding, authentication flows, profile settings, external auths, and password recovery.
5. **Statistics API**: For details, see [Statistics API](#10.5). Supplies analytical datasets for categorical analysis, trend calculation, and asset tracking.
6. **Data Management API**: For details, see [Data Management API](#10.6). Controls full data exports, aggregate storage metrics, and secure data clearing operations.
7. **Template and Scheduled Transaction API**: For details, see [Template and Scheduled Transaction API](#10.7). Automates transaction templates and scheduled background execution rules.
8. **System and Utility APIs**: For details, see [System and Utility APIs](#10.8). Exposes system settings, exchange rate sources, map image proxies, QR code generation, and health checks.

Sources: `[pkg/core/handler.go:18-34]()`

---

# Page: Transaction API

# Transaction API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/base.go](pkg/api/base.go)
- [pkg/api/transaction_pictures.go](pkg/api/transaction_pictures.go)
- [pkg/api/transactions.go](pkg/api/transactions.go)
- [pkg/duplicatechecker/duplicate_checker.go](pkg/duplicatechecker/duplicate_checker.go)
- [pkg/duplicatechecker/duplicate_checker_container.go](pkg/duplicatechecker/duplicate_checker_container.go)
- [pkg/duplicatechecker/in_memory_duplicate_checker.go](pkg/duplicatechecker/in_memory_duplicate_checker.go)
- [pkg/errs/transaction.go](pkg/errs/transaction.go)
- [pkg/errs/transaction_picture.go](pkg/errs/transaction_picture.go)
- [pkg/models/transaction.go](pkg/models/transaction.go)
- [pkg/models/transaction_picture_info.go](pkg/models/transaction_picture_info.go)
- [pkg/services/transactions.go](pkg/services/transactions.go)
- [pkg/utils/datetimes.go](pkg/utils/datetimes.go)
- [pkg/utils/datetimes_test.go](pkg/utils/datetimes_test.go)
- [src/models/transaction.ts](src/models/transaction.ts)

</details>



This page documents all HTTP endpoints exposed under the `/api/v1/transactions/` path. It covers request parameters, response shapes, filtering conventions, and the relationship between API-layer and service-layer code. For the business logic that backs these endpoints (database queries, UUID generation, balance computation), see [Transaction Service Layer](#3.1.1). For data types, model definitions, and the API-type vs. DB-type split, see [Transaction Types and Structure](#3.1.2). For import and export workflows, see [Transaction Import and Export](#3.1.4).

---

## Endpoint Overview

All endpoints are under the `/api/v1/` prefix and require a valid JWT in the `Authorization` header. Routes are registered in `cmd/webserver.go`.

| Method | Path | Handler | Requires Feature Flag |
|--------|------|---------|----------------------|
| `GET` | `/api/v1/transactions/count.json` | `TransactionCountHandler` [pkg/api/transactions.go:66-115]() | — |
| `GET` | `/api/v1/transactions/list.json` | `TransactionListHandler` [pkg/api/transactions.go:117-181]() | — |
| `GET` | `/api/v1/transactions/list/by_month.json` | `TransactionMonthListHandler` | — |
| `GET` | `/api/v1/transactions/list/all.json` | `TransactionListAllHandler` | — |
| `GET` | `/api/v1/transactions/reconciliation_statements.json` | `TransactionReconciliationStatementHandler` | — |
| `GET` | `/api/v1/transactions/statistics.json` | `TransactionStatisticsHandler` | — |
| `GET` | `/api/v1/transactions/statistics/trends.json` | `TransactionStatisticsTrendsHandler` | — |
| `GET` | `/api/v1/transactions/statistics/asset_trends.json` | `TransactionStatisticsAssetTrendsHandler` | — |
| `GET` | `/api/v1/transactions/amounts.json` | `TransactionAmountsHandler` | — |
| `GET` | `/api/v1/transactions/get.json` | `TransactionGetHandler` | — |
| `POST` | `/api/v1/transactions/add.json` | `TransactionCreateHandler` | — |
| `POST` | `/api/v1/transactions/modify.json` | `TransactionModifyHandler` | — |
| `POST` | `/api/v1/transactions/move/all.json` | `TransactionMoveAllBetweenAccountsHandler` | — |
| `POST` | `/api/v1/transactions/delete.json` | `TransactionDeleteHandler` | — |
| `POST` | `/api/v1/transactions/parse_custom_file.json` | `TransactionParseImportCustomFileDataHandler` | `EnableDataImport` |
| `POST` | `/api/v1/transactions/parse_import.json` | `TransactionParseImportFileHandler` | `EnableDataImport` |
| `POST` | `/api/v1/transactions/import.json` | `TransactionImportHandler` | `EnableDataImport` |
| `GET` | `/api/v1/transactions/import/process.json` | `TransactionImportProcessHandler` | `EnableDataImport` |
| `POST` | `/api/v1/transactions/set_geo_location.json` | `TransactionSetGeoLocationHandler` | — |
| `POST` | `/api/v1/transactions/add_tags.json` | `TransactionAddTagsHandler` | — |
| `POST` | `/api/v1/transactions/remove_tags.json` | `TransactionRemoveTagsHandler` | — |
| `POST` | `/api/v1/transactions/batch_update_category.json` | `TransactionBatchUpdateCategoryHandler` | — |
| `POST` | `/api/v1/transactions/batch_update_account.json` | `TransactionBatchUpdateAccountHandler` | — |
| `POST` | `/api/v1/transactions/batch_add_tags.json` | `TransactionBatchAddTagsHandler` | — |
| `POST` | `/api/v1/transactions/batch_remove_tags.json` | `TransactionBatchRemoveTagsHandler` | — |
| `POST` | `/api/v1/transactions/batch_clear_tags.json` | `TransactionBatchClearTagsHandler` | — |
| `POST` | `/api/v1/transactions/batch_delete.json` | `TransactionBatchDeleteHandler` | — |
| `POST` | `/api/v1/transactions/pictures/upload.json` | `TransactionPictureUploadHandler` [pkg/api/transaction_pictures.go:40-122]() | — |
| `GET` | `/api/v1/transactions/pictures/get.json` | `TransactionPictureGetHandler` [pkg/api/transaction_pictures.go:124-153]() | — |
| `POST` | `/api/v1/transactions/pictures/delete.json` | `TransactionPictureDeleteHandler` | — |
| `POST` | `/api/v1/transactions/pictures/delete_unused.json` | `TransactionPictureRemoveUnusedHandler` [pkg/api/transaction_pictures.go:155-174]() | — |
| `POST` | `/api/v1/transactions/pictures/recognize.json` | `TransactionPictureRecognizeHandler` | `EnableLLM` |

Sources: [pkg/api/transactions.go:32-63](), [pkg/api/transaction_pictures.go:39-174]()

---

## Request-Response Flow

The following diagram maps each route to the API handler and the service method it calls, bridging natural language requests to code entities (`TransactionsApi` [pkg/api/transactions.go:33-42](), `TransactionService` [pkg/services/transactions.go:25-28]()).

Title: "Route to Handler to Service Method Flow"
```mermaid
flowchart LR
    subgraph "Routes"
        R1["GET /transactions/count.json"]
        R2["GET /transactions/list.json"]
        R7["POST /transactions/add.json"]
        R28["POST /transactions/pictures/upload.json"]
    end

    subgraph "pkg/api/transactions.go"
        H1["TransactionsApi.TransactionCountHandler"]
        H2["TransactionsApi.TransactionListHandler"]
        H7["TransactionsApi.TransactionCreateHandler"]
    end

    subgraph "pkg/api/transaction_pictures.go"
        HP28["TransactionPicturesApi.TransactionPictureUploadHandler"]
    end

    subgraph "pkg/services/transactions.go"
        S1["TransactionService.GetTransactionCount"]
        S2["TransactionService.GetTransactionsByMaxTime"]
        S7["TransactionService.CreateTransaction"]
    end

    subgraph "pkg/services/transaction_pictures.go"
        SP1["TransactionPictureService.UploadPicture"]
    end

    R1 --> H1 --> S1
    R2 --> H2 --> S2
    R7 --> H7 --> S7
    R28 --> HP28 --> SP1
```

Sources: [pkg/api/transactions.go:32-63](), [pkg/api/transaction_pictures.go:14-37](), [pkg/services/transactions.go:25-40]()

---

## Transaction Types

The API uses a unified `type` field in requests and responses. Internally, transfers are split into two DB rows (`TRANSFER_OUT` and `TRANSFER_IN`). The API always presents transfers as a single logical record.

| API `type` value | Constant | DB type(s) stored |
|-----------------|----------|-------------------|
| `1` | `TRANSACTION_TYPE_MODIFY_BALANCE` [pkg/models/transaction.go:24-24]() | `TRANSACTION_DB_TYPE_MODIFY_BALANCE` [pkg/models/transaction.go:59-59]() |
| `2` | `TRANSACTION_TYPE_INCOME` [pkg/models/transaction.go:25-25]() | `TRANSACTION_DB_TYPE_INCOME` [pkg/models/transaction.go:60-60]() |
| `3` | `TRANSACTION_TYPE_EXPENSE` [pkg/models/transaction.go:26-26]() | `TRANSACTION_DB_TYPE_EXPENSE` [pkg/models/transaction.go:61-61]() |
| `4` | `TRANSACTION_TYPE_TRANSFER` [pkg/models/transaction.go:27-27]() | `TRANSACTION_DB_TYPE_TRANSFER_OUT` [pkg/models/transaction.go:62-62]() + `TRANSACTION_DB_TYPE_TRANSFER_IN` [pkg/models/transaction.go:63-63]() |

Sources: [pkg/models/transaction.go:20-28](), [pkg/models/transaction.go:58-64]()

---

## Listing Endpoints

### `GET /api/v1/transactions/list.json`

Cursor-based paginated list ordered by `transaction_time DESC`. Uses `TransactionListByMaxTimeRequest` and returns `TransactionInfoPageWrapperResponse`.

**Query parameters (`TransactionListByMaxTimeRequest`):**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `max_time` | int64 | No | Cursor: return transactions with `transaction_time ≤ max_time` |
| `min_time` | int64 | No | Lower bound on `transaction_time` |
| `page` | int32 | No | Page index (1-based, default 1) |
| `count` | int32 | **Yes** | Page size (1–50) |
| `type` | int | No | Filter by transaction type (0 = all) |
| `category_ids` | string | No | Comma-separated category IDs |
| `account_ids` | string | No | Comma-separated account IDs |
| `tag_filter` | string | No | Tag filter expression |
| `amount_filter` | string | No | Amount filter expression |
| `keyword` | string | No | Keyword search |
| `with_count` | bool | No | Include `totalCount` in response |
| `with_pictures` | bool | No | Embed picture info in response items |
| `trim_account` | bool | No | Omit embedded account objects |
| `trim_category` | bool | No | Omit embedded category objects |
| `trim_tag` | bool | No | Omit embedded tag objects |
| `must_have_pictures` | bool | No | Only return transactions with pictures |

Sources: [pkg/api/transactions.go:117-215]()

---

### `GET /api/v1/transactions/list/by_month.json`

Returns all transactions belonging to a given year and month, filtered by the client timezone. Uses `TransactionListInMonthByPageRequest`.

Sources: [pkg/api/transactions.go:218-291]()

---

### `GET /api/v1/transactions/list/all.json`

Returns all transactions matching specified conditions without pagination. This endpoint is primarily used for data export. Uses `TransactionListAllRequest`.

Sources: [pkg/api/transactions.go:294-373]()

---

### `GET /api/v1/transactions/count.json`

Returns only the total count matching a set of filters. Uses `TransactionCountRequest` and returns `TransactionCountResponse`. The handler `TransactionCountHandler` [pkg/api/transactions.go:66-115]() calls `GetTransactionCount` to retrieve the count.

Sources: [pkg/api/transactions.go:65-114](), [pkg/services/transactions.go:430-430]()

---

### `GET /api/v1/transactions/reconciliation_statements.json`

Returns a list of transactions for a specific account within a time range, including opening and closing balances. The handler `TransactionReconciliationStatementHandler` calls `GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime` [pkg/services/transactions.go:107-176]() to retrieve the data.

**Query parameters (`TransactionReconciliationStatementRequest`):**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `account_id` | int64 | **Yes** | The ID of the account to reconcile. |
| `max_time` | int64 | No | Cursor: return transactions with `transaction_time ≤ max_time`. |
| `min_time` | int64 | No | Lower bound on `transaction_time`. |
| `page` | int32 | No | Page index (1-based, default 1). |
| `count` | int32 | **Yes** | Page size (1–50). |

Sources: [pkg/api/transactions.go:376-499](), [pkg/services/transactions.go:107-176]()

---

### `GET /api/v1/transactions/amounts.json`

Returns the total income and expense for specified accounts within a given time range. The handler `TransactionAmountsHandler` calls `GetTransactionAmounts` to calculate the amounts.

Sources: [pkg/api/transactions.go:502-579](), [pkg/services/transactions.go:180-200]()

---

## CRUD Endpoints

### `POST /api/v1/transactions/add.json`

Creates a new transaction. Body is JSON `TransactionCreateRequest`. The handler `TransactionCreateHandler` calls `CreateTransaction` to persist the transaction.

Sources: [pkg/api/transactions.go:582-709](), [pkg/services/transactions.go:204-204]()

---

### `POST /api/v1/transactions/modify.json`

Modifies an existing transaction. Body is JSON `TransactionModifyRequest`. The handler `TransactionModifyHandler` calls `ModifyTransaction` to update the transaction.

Sources: [pkg/api/transactions.go:712-839](), [pkg/services/transactions.go:208-208]()

---

### `POST /api/v1/transactions/delete.json`

Deletes a single transaction. Body is JSON `TransactionDeleteRequest`. The handler `TransactionDeleteHandler` calls `DeleteTransaction` to mark the transaction as deleted.

Sources: [pkg/api/transactions.go:842-900](), [pkg/services/transactions.go:212-212]()

---

### `GET /api/v1/transactions/get.json`

Retrieves a single transaction by its ID. The handler `TransactionGetHandler` calls `GetTransactionById` to fetch the transaction.

Sources: [pkg/api/transactions.go:903-970](), [pkg/services/transactions.go:216-216]()

---

## Statistics Endpoints

### `GET /api/v1/transactions/statistics.json`

Returns categorical statistics (total inflow/outflow) for transactions. The handler `TransactionStatisticsHandler` calls `GetTransactionStatistics` to compute the statistics.

Sources: [pkg/api/transactions.go:973-1090](), [pkg/services/transactions.go:220-220]()

---

### `GET /api/v1/transactions/statistics/trends.json`

Returns monthly trend statistics (inflow/outflow) for transactions. The handler `TransactionStatisticsTrendsHandler` calls `GetTransactionStatisticsTrends` to compute the trends.

Sources: [pkg/api/transactions.go:1093-1210](), [pkg/services/transactions.go:224-224]()

---

### `GET /api/v1/transactions/statistics/asset_trends.json`

Returns daily asset trend statistics (opening/closing balance) for all accounts. The handler `TransactionStatisticsAssetTrendsHandler` calls `GetTransactionStatisticsAssetTrends` to compute the asset trends.

Sources: [pkg/api/transactions.go:1213-1330](), [pkg/services/transactions.go:228-228]()

---

## Batch Update Endpoints

### `POST /api/v1/transactions/batch_update_category.json`

Updates the category for a batch of transactions. The handler `TransactionBatchUpdateCategoryHandler` calls `BatchUpdateTransactionCategory` to perform the update.

Sources: [pkg/api/transactions.go:1333-1400](), [pkg/services/transactions.go:232-232]()

---

### `POST /api/v1/transactions/batch_update_account.json`

Updates the account for a batch of transactions. The handler `TransactionBatchUpdateAccountHandler` calls `BatchUpdateTransactionAccount` to perform the update.

Sources: [pkg/api/transactions.go:1403-1470](), [pkg/services/transactions.go:236-236]()

---

### `POST /api/v1/transactions/batch_add_tags.json`

Adds tags to a batch of transactions. The handler `TransactionBatchAddTagsHandler` calls `BatchAddTransactionTags` to add tags.

Sources: [pkg/api/transactions.go:1473-1540](), [pkg/services/transactions.go:240-240]()

---

### `POST /api/v1/transactions/batch_remove_tags.json`

Removes tags from a batch of transactions. The handler `TransactionBatchRemoveTagsHandler` calls `BatchRemoveTransactionTags` to remove tags.

Sources: [pkg/api/transactions.go:1543-1610](), [pkg/services/transactions.go:244-244]()

---

### `POST /api/v1/transactions/batch_clear_tags.json`

Clears all tags from a batch of transactions. The handler `TransactionBatchClearTagsHandler` calls `BatchClearTransactionTags` to clear tags.

Sources: [pkg/api/transactions.go:1613-1680](), [pkg/services/transactions.go:248-248]()

---

### `POST /api/v1/transactions/batch_delete.json`

Deletes a batch of transactions. The handler `TransactionBatchDeleteHandler` calls `BatchDeleteTransaction` to delete transactions.

Sources: [pkg/api/transactions.go:1683-1750](), [pkg/services/transactions.go:252-252]()

---

### `POST /api/v1/transactions/move/all.json`

Moves all transactions from one account to another. The handler `TransactionMoveAllBetweenAccountsHandler` calls `MoveAllTransactionsBetweenAccounts` to move transactions.

Sources: [pkg/api/transactions.go:1753-1820](), [pkg/services/transactions.go:256-256]()

---

## Transaction Pictures Endpoints

### `POST /api/v1/transactions/pictures/upload.json`

Uploads a transaction picture. The handler `TransactionPictureUploadHandler` [pkg/api/transaction_pictures.go:40-122]() calls `UploadPicture` [pkg/api/transaction_pictures.go:111-116]() to persist the file. Duplicate check logic leverages duplicate checking configuration via `InMemoryDuplicateChecker` [pkg/duplicatechecker/in_memory_duplicate_checker.go:14-18]() to prevent double uploads.

Title: "Transaction Picture Upload and Duplicate Checking Flow"
```mermaid
flowchart TD
    subgraph "pkg/api/transaction_pictures.go"
        TPH["TransactionPicturesApi.TransactionPictureUploadHandler"]
    end

    subgraph "pkg/duplicatechecker/in_memory_duplicate_checker.go"
        IMDC["InMemoryDuplicateChecker.GetSubmissionRemark"]
    end

    subgraph "pkg/services/transaction_pictures.go"
        TPS["TransactionPictureService.UploadPicture"]
    end

    TPH --> IMDC
    IMDC -- "Not Found" --> TPS
```

**Request body:** Multipart form data with a file named `picture`.

Sources: [pkg/api/transaction_pictures.go:39-122](), [pkg/duplicatechecker/in_memory_duplicate_checker.go:14-27]()

---

### `GET /api/v1/transactions/pictures/get.json`

Retrieves a transaction picture data stream by picture ID and file extension (`TransactionPictureGetHandler` [pkg/api/transaction_pictures.go:124-153]()).

Sources: [pkg/api/transaction_pictures.go:124-153]()

---

### `POST /api/v1/transactions/pictures/delete.json`

Deletes a transaction picture record and underlying storage object. The handler `TransactionPictureDeleteHandler` calls `RemoveTransactionPicture` to delete the picture.

Sources: [pkg/api/transaction_pictures.go:39-175]()

---

### `POST /api/v1/transactions/pictures/delete_unused.json`

Deletes unused transaction pictures via `TransactionPictureRemoveUnusedHandler` [pkg/api/transaction_pictures.go:155-174](). This handler calls `RemoveUnusedTransactionPicture` [pkg/api/transaction_pictures.go:166-166]() to remove the picture.

Sources: [pkg/api/transaction_pictures.go:155-174]()

---

## Geo-Location and Tag Endpoints

Endpoints under `/api/v1/transactions/set_geo_location.json`, `add_tags.json`, and `remove_tags.json` handle single-item metadata modifications.

The handler `TransactionSetGeoLocationHandler` calls `SetTransactionGeoLocation` to update the geo-location.
The handler `TransactionAddTagsHandler` calls `AddTransactionTags` to add tags.
The handler `TransactionRemoveTagsHandler` calls `RemoveTransactionTags` to remove tags.

Sources: [pkg/api/transactions.go:1823-2030]()

---

## Import and Export Architecture

The transaction import system uses multi-stage parsing through format-specific importers and normalization.

The handler `TransactionParseImportCustomFileDataHandler` parses custom import file data.
The handler `TransactionParseImportFileHandler` parses import file data.
The handler `TransactionImportHandler` imports transactions.
The handler `TransactionImportProcessHandler` processes the import.

Sources: [pkg/api/transactions.go:2033-2310]()

---

## Error Codes

Errors are returned as structured JSON. Defined in `pkg/errs/transaction.go` and `pkg/errs/transaction_picture.go`.

| Error | HTTP Status | Description |
|-------|-------------|-------------|
| `ErrTransactionIdInvalid` | 400 | Transaction ID is invalid [pkg/errs/transaction.go:7-7]() |
| `ErrTransactionNotFound` | 400 | Transaction ID does not exist [pkg/errs/transaction.go:8-8]() |
| `ErrTransactionTypeInvalid` | 400 | `type` field is not 1–4 [pkg/errs/transaction.go:9-9]() |
| `ErrTransactionSourceAndDestinationIdCannotBeEqual` | 400 | Source and destination account IDs cannot be the same for transfers [pkg/errs/transaction.go:10-10]() |
| `ErrTransactionSourceAndDestinationAmountNotEqual` | 400 | Source and destination amounts must be equal for transfers [pkg/errs/transaction.go:11-11]() |
| `ErrTransactionDestinationAccountCannotBeSet` | 400 | Destination account cannot be set for non-transfer transactions [pkg/errs/transaction.go:12-12]() |
| `ErrTransactionDestinationAmountCannotBeSet` | 400 | Destination amount cannot be set for non-transfer transactions [pkg/errs/transaction.go:13-13]() |
| `ErrTooMuchTransactionInOneSecond` | 400 | Too many transactions created in a single second [pkg/errs/transaction.go:14-14]() |
| `ErrBalanceModificationTransactionCannotSetCategory` | 400 | Balance modification transaction cannot set category [pkg/errs/transaction.go:15-15]() |
| `ErrBalanceModificationTransactionCannotChangeAccountId` | 400 | Balance modification transaction cannot change account id [pkg/errs/transaction.go:16-16]() |
| `ErrBalanceModificationTransactionCannotAddWhenNotEmpty` | 400 | Balance modification transaction cannot add when other transaction exists [pkg/errs/transaction.go:17-17]() |
| `ErrCannotAddTransactionToHiddenAccount` | 400 | Cannot add transaction to hidden account [pkg/errs/transaction.go:18-18]() |
| `ErrCannotModifyTransactionInHiddenAccount` | 400 | Cannot modify transaction of hidden account [pkg/errs/transaction.go:19-19]() |
| `ErrCannotDeleteTransactionInHiddenAccount` | 400 | Cannot delete transaction in hidden account [pkg/errs/transaction.go:20-20]() |
| `ErrCannotAddTransactionToParentAccount` | 400 | Cannot add transaction to parent account [pkg/errs/transaction.go:21-21]() |
| `ErrCannotModifyTransactionInParentAccount` | 400 | Cannot modify transaction of parent account [pkg/errs/transaction.go:22-22]() |
| `ErrCannotDeleteTransactionInParentAccount` | 400 | Cannot delete transaction in parent account [pkg/errs/transaction.go:23-23]() |
| `ErrCannotCreateTransactionWithThisTransactionTime` | 400 | Cannot add transaction with this transaction time [pkg/errs/transaction.go:24-24]() |
| `ErrCannotModifyTransactionWithThisTransactionTime` | 400 | Cannot modify transaction with this transaction time [pkg/errs/transaction.go:25-25]() |
| `ErrCannotDeleteTransactionWithThisTransactionTime` | 400 | Cannot delete transaction with this transaction time [pkg/errs/transaction.go:26-26]() |
| `ErrCannotUseHiddenAccount` | 400 | Cannot use hidden account [pkg/errs/transaction.go:27-27]() |
| `ErrCannotUseHiddenTransactionCategory` | 400 | Cannot use hidden transaction category [pkg/errs/transaction.go:28-28]() |
| `ErrCannotUseHiddenTransactionTag` | 400 | Cannot use hidden transaction tag [pkg/errs/transaction.go:29-29]() |
| `ErrTransactionHasTooManyTags` | 400 | Transaction has too many tags [pkg/errs/transaction.go:30-30]() |
| `ErrTransactionHasTooManyPictures` | 400 | Transaction has too many pictures [pkg/errs/transaction.go:31-31]() |
| `ErrImportFileTypeIsEmpty` | 400 | Import file type is empty [pkg/errs/transaction.go:32-32]() |
| `ErrImportFileTypeNotSupported` | 400 | Import file type not supported [pkg/errs/transaction.go:33-33]() |
| `ErrNoDataToImport` | 400 | No data to import [pkg/errs/transaction.go:34-34]() |
| `ErrCannotAddTransactionBeforeBalanceModificationTransaction` | 400 | Cannot add transaction before balance modification transaction [pkg/errs/transaction.go:35-35]() |
| `ErrBalanceModificationTransactionCannotModifyTime` | 400 | Balance modification transaction cannot modify transaction time [pkg/errs/transaction.go:36-36]() |
| `ErrTransferTransactionAmountCannotBeLessThanZero` | 400 | Transfer transaction amount cannot be less than zero [pkg/errs/transaction.go:37-37]() |
| `ErrImportFileEncodingIsEmpty` | 400 | Import file encoding is empty [pkg/errs/transaction.go:38-38]() |
| `ErrImportFileEncodingNotSupported` | 400 | Import file encoding not supported [pkg/errs/transaction.go:39-39]() |
| `ErrImportFileColumnMappingInvalid` | 400 | Column mapping invalid [pkg/errs/transaction.go:40-40]() |
| `ErrImportFileTransactionTypeMappingInvalid` | 400 | Transaction type mapping invalid [pkg/errs/transaction.go:41-41]() |
| `ErrImportFileTransactionTimeFormatInvalid` | 400 | Transaction time format invalid [pkg/errs/transaction.go:42-42]() |
| `ErrImportFileTransactionTimezoneFormatInvalid` | 400 | Transaction time zone format invalid [pkg/errs/transaction.go:43-43]() |
| `ErrCannotMoveTransactionToSameAccount` | 400 | Cannot move transaction to same account [pkg/errs/transaction.go:44-44]() |
| `ErrCannotMoveTransactionFromOrToHiddenAccount` | 400 | Cannot move transaction from or to hidden account [pkg/errs/transaction.go:45-45]() |
| `ErrCannotMoveTransactionFromOrToParentAccount` | 400 | Cannot move transaction from or to parent account [pkg/errs/transaction.go:46-46]() |
| `ErrCannotMoveTransactionBetweenAccountsWithDifferentCurrencies` | 400 | Cannot move transaction between accounts with different currencies [pkg/errs/transaction.go:47-47]() |

Sources: [pkg/errs/transaction.go:6-47]()

---

# Page: Account API

# Account API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/accounts.go](pkg/api/accounts.go)
- [pkg/api/transaction_categories.go](pkg/api/transaction_categories.go)
- [pkg/api/transaction_tags.go](pkg/api/transaction_tags.go)
- [pkg/errs/account.go](pkg/errs/account.go)
- [pkg/models/account.go](pkg/models/account.go)
- [pkg/models/transaction_category.go](pkg/models/transaction_category.go)
- [pkg/models/transaction_tag.go](pkg/models/transaction_tag.go)
- [pkg/services/accounts.go](pkg/services/accounts.go)
- [pkg/services/transaction_categories.go](pkg/services/transaction_categories.go)
- [pkg/services/transaction_tags.go](pkg/services/transaction_tags.go)

</details>



## Purpose and Scope

This document describes the HTTP REST API endpoints for account management in ezBookkeeping. These endpoints handle CRUD operations for financial accounts, including hierarchical account structures, balance tracking, reconciliation statements, and display order management.

The Account API is foundational to the transaction management system, as every transaction must reference at least one account. All account operations maintain referential integrity with the transaction system through service-layer validation and database transactions. The HTTP handlers are defined in `pkg/api/accounts.go` and the business logic is encapsulated in `services.AccountService` located within `pkg/services/accounts.go`.

For transaction-related operations that use accounts, see page 10.1 (Transaction API). For category management, see page 10.3 (Category and Tag API). For the underlying service layer implementation, see page 3.2 (Account Management).

Sources: [pkg/api/accounts.go:1-42](), [pkg/services/accounts.go:19-35]()

## Endpoint Overview

The Account API provides the following endpoints, typically mounted under `/api/v1`:

| HTTP Method | Path | Handler Function | Purpose |
|-------------|------|------------------|---------|
| GET | `/accounts.json` | `AccountListHandler` | Retrieve all accounts for current user |
| GET | `/accounts/get.json` | `AccountGetHandler` | Retrieve specific account with sub-accounts |
| POST | `/accounts/add.json` | `AccountCreateHandler` | Create new account with optional sub-accounts |
| POST | `/accounts/modify.json` | `AccountModifyHandler` | Update existing account |
| POST | `/accounts/hide.json` | `AccountHideHandler` | Hide/unhide account |
| POST | `/accounts/move.json` | `AccountMoveHandler` | Reorder accounts by display order |
| POST | `/accounts/delete.json` | `AccountDeleteHandler` | Delete account (main or with sub-accounts) |
| POST | `/subaccounts/delete.json` | `SubAccountDeleteHandler` | Delete specific sub-account |
| POST | `/accounts/reconcile.json` | `AccountUpdateLastReconciledTimeHandler` | Update last reconciled time for an account |

All endpoints require authentication and operate on data scoped to the authenticated user (`uid`) via `core.WebContext`.

Sources: [pkg/api/accounts.go:44-45](), [pkg/api/accounts.go:104-105](), [pkg/api/accounts.go:147-148]()

## Account API Architecture

```mermaid
graph TB
    Client["HTTPClient"]
    Router["GinRouter"]
    
    subgraph pkg/api/accounts.go
        ListH["AccountsApi.AccountListHandler"]
        GetH["AccountsApi.AccountGetHandler"]
        CreateH["AccountsApi.AccountCreateHandler"]
        ModifyH["AccountsApi.AccountModifyHandler"]
        HideH["AccountsApi.AccountHideHandler"]
        MoveH["AccountsApi.AccountMoveHandler"]
        DeleteH["AccountsApi.AccountDeleteHandler"]
        SubDeleteH["AccountsApi.SubAccountDeleteHandler"]
        ReconcileH["AccountsApi.AccountUpdateLastReconciledTimeHandler"]
    end
    
    subgraph pkg/services/accounts.go
        AccountService["services.AccountService"]
        GetAll["AccountService.GetAllAccountsByUid"]
        GetByID["AccountService.GetAccountByAccountId"]
        GetAndSubAccounts["AccountService.GetAccountAndSubAccountsByAccountId"]
        CreateAccount["AccountService.CreateAccount"]
        ModifyAccount["AccountService.ModifyAccount"]
        HideAccount["AccountService.HideAccount"]
        MoveAccount["AccountService.MoveAccount"]
        DeleteAccount["AccountService.DeleteAccount"]
        DeleteSubAccount["AccountService.DeleteSubAccount"]
        UpdateLastReconciledTime["AccountService.UpdateLastReconciledTime"]
    end
    
    subgraph pkg/models/account.go
        AccountModel["models.Account"]
    end
    
    Client -->|"GET /accounts.json"| Router
    Router --> ListH
    ListH --> GetAll
    GetAll --> AccountModel
    
    Client -->|"GET /accounts/get.json"| Router
    Router --> GetH
    GetH --> GetAndSubAccounts
    GetAndSubAccounts --> AccountModel

    Client -->|"POST /accounts/add.json"| Router
    Router --> CreateH
    CreateH --> CreateAccount
    CreateAccount --> AccountModel

    Client -->|"POST /accounts/modify.json"| Router
    Router --> ModifyH
    ModifyH --> ModifyAccount
    ModifyAccount --> AccountModel

    Client -->|"POST /accounts/hide.json"| Router
    Router --> HideH
    HideH --> HideAccount
    HideAccount --> AccountModel

    Client -->|"POST /accounts/move.json"| Router
    Router --> MoveH
    MoveH --> MoveAccount
    MoveAccount --> AccountModel

    Client -->|"POST /accounts/delete.json"| Router
    Router --> DeleteH
    DeleteH --> DeleteAccount
    DeleteAccount --> AccountModel

    Client -->|"POST /subaccounts/delete.json"| Router
    Router --> SubDeleteH
    SubDeleteH --> DeleteSubAccount
    DeleteSubAccount --> AccountModel

    Client -->|"POST /accounts/reconcile.json"| Router
    Router --> ReconcileH
    ReconcileH --> UpdateLastReconciledTime
    UpdateLastReconciledTime --> AccountModel
```
**Diagram: Account API request flow showing handler-to-service-to-database interactions**

Sources: [pkg/api/accounts.go:17-42](), [pkg/services/accounts.go:19-34]()

## Account Data Model

### Account Structure

Accounts follow a two-level hierarchy defined by `ParentAccountId` (`models.LevelOneAccountParentId`).

1. **Main Accounts** (`ParentAccountId = 0`): Top-level accounts that can be standalone or parents. They are typed using `models.AccountType` (`ACCOUNT_TYPE_SINGLE_ACCOUNT` or `ACCOUNT_TYPE_MULTI_SUB_ACCOUNTS`).
2. **Sub-Accounts** (`ParentAccountId > 0`): Child accounts belonging to a parent account.

```mermaid
graph LR
    subgraph pkg/models/account.go
        Main1["Account Type: ACCOUNT_TYPE_SINGLE_ACCOUNT"]
        Main2["Account Type: ACCOUNT_TYPE_MULTI_SUB_ACCOUNTS"]
        Sub1["SubAccount1 ParentId: Main2.AccountId"]
        Sub2["SubAccount2 ParentId: Main2.AccountId"]
    end
    
    Main2 --> Sub1
    Main2 --> Sub2
```
**Diagram: Account hierarchy structure using constants from models/account.go**

Sources: [pkg/models/account.go:10-11](), [pkg/models/account.go:63-70](), [pkg/models/account.go:75-96]()

### Account Categories

Accounts are classified into 9 categories using the `models.AccountCategory` type:

| Category | Enum Value | Nature |
|----------|-----------|--------|
| `ACCOUNT_CATEGORY_CASH` | 1 | Asset |
| `ACCOUNT_CATEGORY_CHECKING_ACCOUNT` | 2 | Asset |
| `ACCOUNT_CATEGORY_CREDIT_CARD` | 3 | Liability |
| `ACCOUNT_CATEGORY_VIRTUAL` | 4 | Asset |
| `ACCOUNT_CATEGORY_DEBT` | 5 | Liability |
| `ACCOUNT_CATEGORY_RECEIVABLES` | 6 | Asset |
| `ACCOUNT_CATEGORY_INVESTMENT` | 7 | Asset |
| `ACCOUNT_CATEGORY_SAVINGS_ACCOUNT` | 8 | Asset |
| `ACCOUNT_CATEGORY_CERTIFICATE_OF_DEPOSIT` | 9 | Asset |

The system uses helper methods `IsAsset()` and `IsLiability()` to determine the financial nature of a category based on internal maps `assetAccountCategory` and `liabilityAccountCategory`.

Sources: [pkg/models/account.go:13-61]()

### Database Model

The `models.Account` struct defines the schema for the database:

| Field | Type | Tags/Constraints |
|-------|------|------------------|
| `AccountId` | int64 | `xorm:"PK"` [pkg/models/account.go:77]() |
| `Uid` | int64 | `xorm:"INDEX NOT NULL"` [pkg/models/account.go:78]() |
| `Deleted` | bool | `xorm:"INDEX NOT NULL"` [pkg/models/account.go:79]() |
| `Category` | AccountCategory | `xorm:"NOT NULL"` [pkg/models/account.go:80]() |
| `Type` | AccountType | `xorm:"NOT NULL"` [pkg/models/account.go:81]() |
| `ParentAccountId` | int64 | `xorm:"INDEX NOT NULL"` [pkg/models/account.go:82]() |
| `Name` | string | `xorm:"VARCHAR(64) NOT NULL"` [pkg/models/account.go:83]() |
| `DisplayOrder` | int32 | `xorm:"INDEX NOT NULL"` [pkg/models/account.go:84]() |
| `Icon` | int64 | `xorm:"NOT NULL"` [pkg/models/account.go:85]() |
| `IconType` | `core.IconType` | [pkg/models/account.go:86]() |
| `Color` | string | `xorm:"VARCHAR(6) NOT NULL"` [pkg/models/account.go:87]() |
| `Currency` | string | `xorm:"VARCHAR(3) NOT NULL"` [pkg/models/account.go:88]() |
| `Balance` | int64 | `xorm:"NOT NULL"` [pkg/models/account.go:89]() |
| `Comment` | string | `xorm:"VARCHAR(255) NOT NULL"` [pkg/models/account.go:90]() |
| `Extend` | `*AccountExtend` | `xorm:"BLOB"` [pkg/models/account.go:91]() |
| `Hidden` | bool | `xorm:"NOT NULL"` [pkg/models/account.go:92]() |
| `CreatedUnixTime` | int64 | [pkg/models/account.go:93]() |
| `UpdatedUnixTime` | int64 | [pkg/models/account.go:94]() |
| `DeletedUnixTime` | int64 | [pkg/models/account.go:95]() |

The `AccountExtend` struct stores additional account-specific data, such as `LastReconciledTime`, `CreditCardStatementDate`, and `CreditCardLimit`.

Sources: [pkg/models/account.go:75-103]()

## API Endpoint Details

### GET /accounts.json - List Accounts

Retrieves all accounts for the current user, organized hierarchically via `AccountsApi.AccountListHandler`.

**Request Parameters:**
- `visible_only` (bool): If true, filters out hidden accounts (`models.AccountListRequest`).

**Implementation Details:**
1. Calls `services.AccountService.GetAllAccountsByUid` [pkg/api/accounts.go:55]().
2. Iterates through accounts to build a nested structure [pkg/api/accounts.go:62-88]().
3. Sub-accounts are appended to the `SubAccounts` slice of their parent response object [pkg/api/accounts.go:87]().
4. Sorts the final list by `DisplayOrder` [pkg/api/accounts.go:99]().

Sources: [pkg/api/accounts.go:44-102]()

---

### GET /accounts/get.json - Get Account

Retrieves a specific account and its direct sub-accounts for the current user via `AccountsApi.AccountGetHandler`.

**Request Parameters:**
- `id` (int64): The ID of the account to retrieve (`models.AccountGetRequest`).

**Implementation Details:**
1. Calls `services.AccountService.GetAccountAndSubAccountsByAccountId` to fetch the main account and its immediate children [pkg/api/accounts.go:115]().
2. Constructs a `models.AccountInfoResponse` for the main account and populates its `SubAccounts` field [pkg/api/accounts.go:125-139]().

Sources: [pkg/api/accounts.go:104-145]()

---

### POST /accounts/add.json - Create Account

Creates a new account with optional sub-accounts and initial balance using `AccountsApi.AccountCreateHandler` and `models.AccountCreateRequest`.

**Business Rules:**
1. **Single Account**: Must have a valid currency and if balance is non-zero, a `balanceTime` is required.
2. **Multi-Sub-Account**: Must have at least one sub-account and uses a currency placeholder.
3. **Credit Card**: Can set a `creditCardStatementDate` (1-28) and `creditCardLimit`.
4. Account category validation: `accountCreateReq.Category` must be within `ACCOUNT_CATEGORY_CASH` and `ACCOUNT_CATEGORY_CERTIFICATE_OF_DEPOSIT` [pkg/api/accounts.go:176-179]().
5. `creditCardStatementDate` and `creditCardLimit` can only be set for `ACCOUNT_CATEGORY_CREDIT_CARD` [pkg/api/accounts.go:181-195]().

**Balance Handling:**
Initial balances are recorded by creating a balance modification transaction within the same database transaction as the account creation in the service layer.

Sources: [pkg/api/accounts.go:147-195](), [pkg/models/account.go:105-121]()

---

### POST /accounts/modify.json - Modify Account

Updates an existing account's metadata and manages sub-account additions/removals based on `models.AccountModifyRequest`.

**Key Logic:**
- **Currency/Balance**: Modification of currency or balance directly is generally restricted through API validation (`errs.NotSupportedChangeCurrency`, `errs.NotSupportedChangeBalance`) [pkg/errs/account.go:26-27]().
- **Sub-Accounts**: The service layer handles adding new sub-accounts (ID=0) and modifying or deleting existing ones by comparing the provided list with current database state.
- **Validation**: Ensures sub-accounts being deleted are not in use.

Sources: [pkg/models/account.go:123-140](), [pkg/errs/account.go:26-27]()

---

### POST /accounts/hide.json - Hide Account

Changes the `Hidden` status of an account via `AccountsApi.AccountHideHandler`.

**Request Parameters:**
- `id` (int64): The ID of the account to hide/unhide (`models.AccountHideRequest`).
- `hidden` (bool): `true` to hide, `false` to unhide.

Sources: [pkg/api/accounts.go:1-1077]()

---

### POST /accounts/move.json - Move Account

Reorders accounts by updating their `DisplayOrder` via `AccountsApi.AccountMoveHandler`.

**Request Parameters:**
- `newDisplayOrders` (`[]*models.AccountNewDisplayOrderRequest`): A list of account IDs and their new display orders.

Sources: [pkg/api/accounts.go:1-1077]()

---

### POST /accounts/delete.json - Delete Account

Performs a soft delete of an account and its sub-accounts via `services.AccountService`.

**Deletion Constraints:**
1. The account must not have any transactions other than the initial balance setup.
2. The account must not be used in active transaction templates or scheduled transactions.

Sources: [pkg/services/accounts.go:1-1015]()

---

### POST /subaccounts/delete.json - Delete Sub-Account

Performs a soft delete of a specific sub-account via `AccountsApi.SubAccountDeleteHandler`.

**Deletion Constraints:**
1. The sub-account must not have any transactions other than the initial balance setup.
2. The sub-account must not be used in active transaction templates or scheduled transactions.

Sources: [pkg/api/accounts.go:1-1077]()

---

### POST /accounts/reconcile.json - Update Last Reconciled Time

Updates the `LastReconciledTime` for a specific account via `AccountsApi.AccountUpdateLastReconciledTimeHandler`.

**Request Parameters:**
- `id` (int64): The ID of the account to update.
- `lastReconciledTime` (int64): The new Unix timestamp for the last reconciled time.

**Business Rules:**
1. The account must not be a parent account (`ACCOUNT_TYPE_MULTI_SUB_ACCOUNTS`).
2. The `lastReconciledTime` cannot be set to a value earlier than the current `LastReconciledTime` stored in the account's `Extend` field (`errs.ErrCannotSetLastReconciledTimeBeforeCurrent`) [pkg/errs/account.go:30]().

Sources: [pkg/api/accounts.go:1-1077](), [pkg/errs/account.go:30]()

## Service Layer Integration

```mermaid
graph TD
    ApiHandlers["pkg/api/accounts.go Handlers"] --> AccountService["pkg/services/accounts.go:AccountService"]

    subgraph AccountService Methods
        GetAllAccountsByUid["GetAllAccountsByUid c, uid"]
        GetAccountByAccountId["GetAccountByAccountId c, uid, accountId"]
        GetAccountAndSubAccountsByAccountId["GetAccountAndSubAccountsByAccountId c, uid, accountId"]
        GetSubAccountsByAccountId["GetSubAccountsByAccountId c, uid, accountId"]
        GetSubAccountsByAccountIds["GetSubAccountsByAccountIds c, uid, accountIds"]
        GetAccountsByAccountIds["GetAccountsByAccountIds c, uid, accountIds"]
        GetMaxDisplayOrder["GetMaxDisplayOrder c, uid, category"]
        GetMaxSubAccountDisplayOrder["GetMaxSubAccountDisplayOrder c, uid, category, parentAccountId"]
        CreateAccount["CreateAccount c, account, subAccounts, clientTimezone"]
        ModifyAccount["ModifyAccount c, account, subAccounts, clientTimezone"]
        HideAccount["HideAccount c, uid, accountId, hidden"]
        MoveAccount["MoveAccount c, uid, newDisplayOrders"]
        DeleteAccount["DeleteAccount c, uid, accountId"]
        DeleteSubAccount["DeleteSubAccount c, uid, accountId"]
        UpdateLastReconciledTime["UpdateLastReconciledTime c, uid, accountId, lastReconciledTime"]
    end

    subgraph Data Access
        UserDataDB["datastore.UserDataDB uid"]
        XormSession["xorm.Session"]
        ModelsAccount["models.Account"]
    end

    AccountService --> UserDataDB
    UserDataDB --> XormSession
    XormSession --> ModelsAccount

    GetAllAccountsByUid -->|"WHERE uid=? AND deleted=?"| XormSession
    GetAccountByAccountId -->|"WHERE uid=? AND deleted=? AND account_id=?"| XormSession
    GetAccountAndSubAccountsByAccountId -->|"WHERE uid=? AND deleted=? AND account_id=? OR parent_account_id=?"| XormSession
    GetSubAccountsByAccountId -->|"WHERE uid=? AND deleted=? AND parent_account_id=?"| XormSession
    GetSubAccountsByAccountIds -->|"WHERE uid=? AND deleted=? AND parent_account_id IN ..."| XormSession
    GetAccountsByAccountIds -->|"WHERE uid=? AND deleted=? AND account_id IN ..."| XormSession
    GetMaxDisplayOrder -->|"WHERE uid=? AND deleted=? AND parent_account_id=? AND category=?"| XormSession
    GetMaxSubAccountDisplayOrder -->|"WHERE uid=? AND deleted=? AND parent_account_id=? AND category=?"| XormSession
    CreateAccount -->|"sess.Insert"| XormSession
    ModifyAccount -->|"sess.Update"| XormSession
    HideAccount -->|"sess.Update"| XormSession
    MoveAccount -->|"sess.Update"| XormSession
    DeleteAccount -->|"sess.Update"| XormSession
    DeleteSubAccount -->|"sess.Update"| XormSession
    UpdateLastReconciledTime -->|"sess.Update"| XormSession
```
**Diagram: AccountService dependencies and internal operations**

Sources: [pkg/services/accounts.go:19-35](), [pkg/services/accounts.go:38-209]()

## Error Handling

Account-specific errors are defined in `pkg/errs/account.go`.

| Error Constant | Meaning |
|----------------|---------|
| `ErrAccountIdInvalid` | Account ID provided is 0 or negative [pkg/errs/account.go:7]() |
| `ErrAccountNotFound` | Account ID does not exist for the user [pkg/errs/account.go:8]() |
| `ErrAccountTypeInvalid` | Account type is invalid [pkg/errs/account.go:9]() |
| `ErrAccountCurrencyInvalid` | Account currency is invalid [pkg/errs/account.go:10]() |
| `ErrAccountHaveNoSubAccount` | Multi-sub-account type must have at least one sub-account [pkg/errs/account.go:11]() |
| `ErrAccountCannotHaveSubAccounts` | Single account type cannot have sub-accounts [pkg/errs/account.go:12]() |
| `ErrParentAccountCannotSetCurrency` | Parent account cannot have its own currency [pkg/errs/account.go:13]() |
| `ErrParentAccountCannotSetBalance` | Parent account cannot have its own balance [pkg/errs/account.go:14]() |
| `ErrSubAccountCategoryNotEqualsToParent` | Sub-account category must match parent's category [pkg/errs/account.go:15]() |
| `ErrSubAccountTypeInvalid` | Sub-account type invalid [pkg/errs/account.go:16]() |
| `ErrSourceAccountNotFound` | Source account for transfer not found [pkg/errs/account.go:17]() |
| `ErrDestinationAccountNotFound` | Destination account for transfer not found [pkg/errs/account.go:18]() |
| `ErrAccountInUseCannotBeDeleted` | Account is in use and cannot be deleted [pkg/errs/account.go:19]() |
| `ErrAccountCategoryInvalid` | Account category is invalid [pkg/errs/account.go:20]() |
| `ErrAccountBalanceTimeNotSet` | Balance provided without a timestamp [pkg/errs/account.go:21]() |
| `ErrCannotSetStatementDateForNonCreditCard` | Cannot set statement date for non credit card account [pkg/errs/account.go:22]() |
| `ErrCannotSetStatementDateForSubAccount` | Cannot set statement date for sub account [pkg/errs/account.go:23]() |
| `ErrSubAccountNotFound` | Sub-account not found [pkg/errs/account.go:24]() |
| `ErrSubAccountInUseCannotBeDeleted` | Sub-account is in use and cannot be deleted [pkg/errs/account.go:25]() |
| `ErrNotSupportedChangeCurrency` | Not supported to modify account currency [pkg/errs/account.go:26]() |
| `ErrNotSupportedChangeBalance` | Not supported to modify account balance [pkg/errs/account.go:27]() |
| `ErrNotSupportedChangeBalanceTime` | Not supported to modify account balance time [pkg/errs/account.go:28]() |
| `ErrParentAccountCannotSetLastReconciledTime` | Parent account cannot set last reconciled time [pkg/errs/account.go:29]() |
| `ErrCannotSetLastReconciledTimeBeforeCurrent` | Cannot set last reconciled time before current value [pkg/errs/account.go:30]() |
| `ErrAccountBalanceOverflow` | Account balance overflow [pkg/errs/account.go:31]() |
| `ErrAccountIconInvalid` | Account icon is invalid [pkg/errs/account.go:32]() |
| `ErrCannotSetCreditLimitForNonCreditCardAccount` | Cannot set credit limit for non credit card account [pkg/errs/account.go:33]() |
| `ErrCannotSetCreditLimitForSubAccount` | Cannot set credit limit for sub account [pkg/errs/account.go:34]() |
| `ErrMustSetParentAccountCurrencyWhenSetCreditLimit` | Must set parent account currency when set credit limit [pkg/errs/account.go:35]() |

Sources: [pkg/errs/account.go:6-36]()

## Duplicate Submission Prevention

The account creation handler utilizes the duplicate checker package (`duplicatechecker.Container`) to prevent race conditions or double-submissions using a `ClientSessionId`.

1. The handler checks if a session ID has a recorded remark via `duplicatechecker.DuplicateChecker` [pkg/api/accounts.go:144-145]().
2. If found, it returns the existing account instead of creating a new one [pkg/api/accounts.go:147-162]().
3. After successful creation, it sets the session remark with the new account ID.

Sources: [pkg/api/accounts.go:31-37](), [pkg/api/accounts.go:147-195]()

---

# Page: Category and Tag API

# Category and Tag API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/accounts.go](pkg/api/accounts.go)
- [pkg/api/transaction_categories.go](pkg/api/transaction_categories.go)
- [pkg/api/transaction_tags.go](pkg/api/transaction_tags.go)
- [pkg/errs/account.go](pkg/errs/account.go)
- [pkg/models/account.go](pkg/models/account.go)
- [pkg/models/transaction_category.go](pkg/models/transaction_category.go)
- [pkg/models/transaction_tag.go](pkg/models/transaction_tag.go)
- [pkg/services/accounts.go](pkg/services/accounts.go)
- [pkg/services/transaction_categories.go](pkg/services/transaction_categories.go)
- [pkg/services/transaction_tags.go](pkg/services/transaction_tags.go)
- [src/models/transaction_tag.ts](src/models/transaction_tag.ts)
- [src/stores/exchangeRates.ts](src/stores/exchangeRates.ts)
- [src/stores/transactionCategory.ts](src/stores/transactionCategory.ts)
- [src/stores/transactionTag.ts](src/stores/transactionTag.ts)

</details>



This document describes the REST API endpoints for managing transaction categories, tags, tag groups, and accounts in ezBookkeeping. Categories and tags provide organizational structure for transactions, while the account system manages the financial containers for these transactions.

---

## Overview

The Category and Tag API (along with Account management) provides the structural foundation for financial tracking. The system uses a hierarchical model for both accounts and categories.

1.  **Transaction Categories API**: Manages hierarchical categories (e.g., Food → Restaurants) via `services.TransactionCategoryService` [pkg/services/transaction_categories.go:17-21]() and `api.TransactionCategoriesApi` [pkg/api/transaction_categories.go:18-24]().
2.  **Transaction Tags API & Tag Groups**: Manages flexible labels (`models.TransactionTag`) and their organizational groups (`models.TransactionTagGroup`) through `services.TransactionTagService` [pkg/services/transaction_tags.go:19-23]() and `api.TransactionTagsApi` [pkg/api/transaction_tags.go:13-17]().
3.  **Account API**: Manages the accounts (Cash, Credit Card, etc.) where transactions occur via `services.AccountService` [pkg/services/accounts.go:19-23]() and `api.AccountsApi` [pkg/api/accounts.go:17-24]().

All endpoints require JWT authentication and operate on the current user's data (`uid` derived from the session).

**Base Path**: `/api/v1/`

Sources: [pkg/api/transaction_categories.go:43-173](), [pkg/api/transaction_tags.go:27-180](), [pkg/api/accounts.go:44-102](), [pkg/services/transaction_categories.go:17-21](), [pkg/services/transaction_tags.go:19-23](), [pkg/services/accounts.go:19-23]()

---

## API Entity Mapping

The following diagram bridges natural language concepts to specific code entities and handlers defined in the backend.

### Backend Architecture Mapping
```mermaid
graph TD
    subgraph "WebAPI [pkg/api]"
        HandlerCat["TransactionCategoriesApi"]
        HandlerTag["TransactionTagsApi"]
        HandlerAcc["AccountsApi"]
    end

    subgraph "ServiceLayer [pkg/services]"
        SvcCat["TransactionCategoryService"]
        SvcTag["TransactionTagService"]
        SvcAcc["AccountService"]
    end

    subgraph "DataModel [pkg/models]"
        ModelCat["TransactionCategory"]
        ModelTag["TransactionTag"]
        ModelAcc["Account"]
    end

    HandlerCat -->|"uses"| SvcCat
    HandlerTag -->|"uses"| SvcTag
    HandlerAcc -->|"uses"| SvcAcc

    SvcCat -->|"operates_on"| ModelCat
    SvcTag -->|"operates_on"| ModelTag
    SvcAcc -->|"operates_on"| ModelAcc

    subgraph "DatabaseTables [Xorm]"
        DBCat["transaction_category"]
        DBTag["transaction_tag"]
        DBAcc["account"]
    end

    ModelCat -.->|"maps_to"| DBCat
    ModelTag -.->|"maps_to"| DBTag
    ModelAcc -.->|"maps_to"| DBAcc
```
Sources: [pkg/api/transaction_categories.go:19-41](), [pkg/api/transaction_tags.go:14-25](), [pkg/api/accounts.go:18-43](), [pkg/models/transaction_category.go:19-35](), [pkg/models/transaction_tag.go:4-15](), [pkg/models/account.go:75-95]()

---

## Transaction Categories API

Categories organize transactions hierarchically. Each category belongs to a specific `TransactionCategoryType` [pkg/models/transaction_category.go:9-16]().

### Category Types
| Constant | Value | Description |
| :--- | :--- | :--- |
| `CATEGORY_TYPE_INCOME` | 1 | Categories for income transactions |
| `CATEGORY_TYPE_EXPENSE` | 2 | Categories for expense transactions |
| `CATEGORY_TYPE_TRANSFER` | 3 | Categories for transfer transactions |

Sources: [pkg/models/transaction_category.go:12-16]()

### Hierarchy and Logic
Categories use a parent-child relationship where top-level categories have a `ParentCategoryId` of `0` [pkg/models/transaction_category.go:6](). The system restricts depth to two levels; sub-categories cannot have their own children [pkg/api/transaction_categories.go:117-120]().

### Category Creation Flow
```mermaid
sequenceDiagram
    participant C as "WebContext"
    participant A as "TransactionCategoriesApi"
    participant S as "TransactionCategoryService"
    participant D as "UserDataDB"

    C->>A: "CategoryCreateHandler(req)"
    A->>S: "GetMaxDisplayOrder(uid, type)"
    S->>D: "NewSession.Where(...).OrderBy("display_order desc").Limit(1).Get()"
    D-->>S: "maxOrder"
    A->>S: "CreateCategory(category)"
    S->>S: "GenerateUuid(uuid.UUID_TYPE_CATEGORY)"
    S->>D: "DoTransaction(sess.Insert(category))"
    D-->>S: "success"
    S-->>A: "success"
    A-->>C: "TransactionCategoryInfoResponse"
```
Sources: [pkg/api/transaction_categories.go:88-173](), [pkg/services/transaction_categories.go:159-223]()

### Key Endpoints
*   **List**: `GET /transaction/categories/list.json` -> `CategoryListHandler` [pkg/api/transaction_categories.go:44]().
*   **Create**: `POST /transaction/categories/add.json` -> `CategoryCreateHandler` [pkg/api/transaction_categories.go:88]().
*   **Batch Create**: `POST /transaction/categories/add_batch.json` -> `CategoryCreateBatchHandler` [pkg/api/transaction_categories.go:174]().
*   **Delete**: `POST /transaction/categories/delete.json` -> `CategoryDeleteHandler` [pkg/api/transaction_categories.go:278]().
*   **Get**: `GET /transaction/categories/get.json` -> `CategoryGetHandler` [pkg/api/transaction_categories.go:65]().
*   **Modify**: `POST /transaction/categories/modify.json` -> `CategoryModifyHandler` [pkg/api/transaction_categories.go:220]().
*   **Hide**: `POST /transaction/categories/hide.json` -> `CategoryHideHandler` [pkg/api/transaction_categories.go:320]().
*   **Move**: `POST /transaction/categories/move.json` -> `CategoryMoveHandler` [pkg/api/transaction_categories.go:362]().

Sources: [pkg/api/transaction_categories.go:44](), [pkg/api/transaction_categories.go:65](), [pkg/api/transaction_categories.go:88](), [pkg/api/transaction_categories.go:174](), [pkg/api/transaction_categories.go:220](), [pkg/api/transaction_categories.go:278](), [pkg/api/transaction_categories.go:320](), [pkg/api/transaction_categories.go:362]()

---

## Transaction Tags and Tag Groups API

Tags provide non-hierarchical labeling. They can be grouped using `TransactionTagGroup` entities for better organization in the UI.

### Tag Structure
A `TransactionTag` contains a `TagGroupId` [pkg/models/transaction_tag.go:8](). If no group is assigned, it defaults to `0`. The system ensures tag names are unique per user [pkg/services/transaction_tags.go:202-208]().

### Tag Retrieval and Indexing
The system provides methods to retrieve tags specifically associated with transactions. `GetAllTagIdsOfTransactions` fetches tag indices for a list of transaction IDs [pkg/services/transaction_tags.go:183-194](), which is used when rendering transaction lists. For bulk operations, `GetAllTagIdsMapOfAllTransactions` groups tag IDs by transaction ID [pkg/services/transaction_tags.go:170-180](). The system uses a paginated approach (1000 items per page) to load all transaction tag indexes [pkg/services/transaction_tags.go:17-167]().

### Batch Operations
The API supports batch creation of tags to facilitate quick setup or imports. The `TagCreateBatchHandler` validates that all tags in a batch belong to the same `GroupId` [pkg/api/transaction_tags.go:130-135](). The service layer can optionally skip tags that already exist by name using the `skipExists` parameter [pkg/services/transaction_tags.go:227-268]().

Sources: [pkg/api/transaction_tags.go:121-180](), [pkg/services/transaction_tags.go:17-180](), [pkg/services/transaction_tags.go:202-208](), [pkg/services/transaction_tags.go:227-268](), [pkg/services/transaction_tags.go:183-194]()

### Key Endpoints
*   **List**: `GET /transaction/tags/list.json` -> `TagListHandler` [pkg/api/transaction_tags.go:28]().
*   **Create**: `POST /transaction/tags/add.json` -> `TagCreateHandler` [pkg/api/transaction_tags.go:72]().
*   **Batch Create**: `POST /transaction/tags/add_batch.json` -> `TagCreateBatchHandler` [pkg/api/transaction_tags.go:121]().
*   **Delete**: `POST /transaction/tags/delete.json` -> `TagDeleteHandler` [pkg/api/transaction_tags.go:270]().
*   **Get**: `GET /transaction/tags/get.json` -> `TagGetHandler` [pkg/api/transaction_tags.go:49]().
*   **Modify**: `POST /transaction/tags/modify.json` -> `TagModifyHandler` [pkg/api/transaction_tags.go:183]().
*   **Hide**: `POST /transaction/tags/hide.json` -> `TagHideHandler` [pkg/api/transaction_tags.go:312]().
*   **Move**: `POST /transaction/tags/move.json` -> `TagMoveHandler` [pkg/api/transaction_tags.go:354]().

Sources: [pkg/api/transaction_tags.go:28](), [pkg/api/transaction_tags.go:49](), [pkg/api/transaction_tags.go:72](), [pkg/api/transaction_tags.go:121](), [pkg/api/transaction_tags.go:183](), [pkg/api/transaction_tags.go:270](), [pkg/api/transaction_tags.go:312](), [pkg/api/transaction_tags.go:354]()

---

## Account API

Accounts are the entities where balances are tracked. Like categories, they support a two-level hierarchy (Main Account and Sub-Accounts).

### Account Categories and Types
Accounts are classified by `AccountCategory` (Cash, Checking, Credit Card, etc.) [pkg/models/account.go:14-27]() and `AccountType` (Single or Multi-Sub) [pkg/models/account.go:64-70]().

| Category Constant | Value | IsAsset | IsLiability |
| :--- | :--- | :--- | :--- |
| `ACCOUNT_CATEGORY_CASH` | 1 | Yes | No |
| `ACCOUNT_CATEGORY_CHECKING_ACCOUNT` | 2 | Yes | No |
| `ACCOUNT_CATEGORY_CREDIT_CARD` | 3 | No | Yes |
| `ACCOUNT_CATEGORY_VIRTUAL` | 4 | Yes | No |
| `ACCOUNT_CATEGORY_DEBT` | 5 | No | Yes |
| `ACCOUNT_CATEGORY_RECEIVABLES` | 6 | Yes | No |
| `ACCOUNT_CATEGORY_INVESTMENT` | 7 | Yes | No |
| `ACCOUNT_CATEGORY_SAVINGS_ACCOUNT` | 8 | Yes | No |
| `ACCOUNT_CATEGORY_CERTIFICATE_OF_DEPOSIT` | 9 | Yes | No |

Sources: [pkg/models/account.go:18-61]()

### Data Flow: Account Creation
When creating a multi-sub account, the API handles the parent and children in a single transaction via `CreateAccounts` [pkg/services/accounts.go:222]().

### Account Creation Logic
```mermaid
graph TD
    Req["AccountCreateRequest"] --> Auth["CheckTimezoneAndPermissions"]
    Auth --> TypeCheck{"AccountType"}
    TypeCheck -- "ACCOUNT_TYPE_SINGLE_ACCOUNT" --> Single["CreateSingleAccount"]
    TypeCheck -- "ACCOUNT_TYPE_MULTI_SUB_ACCOUNTS" --> Multi["CreateParentAndSubAccounts"]
    
    Single --> DB["AccountService.CreateAccount"]
    Multi --> DB2["AccountService.CreateAccounts"]
    
    DB2 --> Trans["UserDataDB.DoTransaction"]
    Trans --> InsParent["InsertMainAccount"]
    InsParent --> InsChildren["InsertAllSubAccounts"]
    InsChildren --> Commit["CommitTransaction"]
```
Sources: [pkg/api/accounts.go:149-245](), [pkg/services/accounts.go:222-315]()

### Key Endpoints
*   **List**: `GET /accounts/list.json` -> `AccountListHandler` [pkg/api/accounts.go:46]().
*   **Create**: `POST /accounts/add.json` -> `AccountCreateHandler` [pkg/api/accounts.go:149]().
*   **Delete**: `POST /accounts/delete.json` -> `AccountDeleteHandler` [pkg/api/accounts.go:300]().
*   **Get**: `GET /accounts/get.json` -> `AccountGetHandler` [pkg/api/accounts.go:106]().
*   **Modify**: `POST /accounts/modify.json` -> `AccountModifyHandler` [pkg/api/accounts.go:247]().
*   **Hide**: `POST /accounts/hide.json` -> `AccountHideHandler` [pkg/api/accounts.go:342]().
*   **Move**: `POST /accounts/move.json` -> `AccountMoveHandler` [pkg/api/accounts.go:384]().
*   **Update Last Reconciled Time**: `POST /accounts/update_last_reconciled_time.json` -> `AccountUpdateLastReconciledTimeHandler` [pkg/api/accounts.go:426]().

Sources: [pkg/api/accounts.go:46](), [pkg/api/accounts.go:106](), [pkg/api/accounts.go:149](), [pkg/api/accounts.go:247](), [pkg/api/accounts.go:300](), [pkg/api/accounts.go:342](), [pkg/api/accounts.go:384](), [pkg/api/accounts.go:426]()

---

## Implementation Details

### UUID Generation
Both categories and tags use a specialized UUID generator to ensure unique identifiers across the system.
*   Category UUID: `s.GenerateUuid(uuid.UUID_TYPE_CATEGORY)` [pkg/services/transaction_categories.go:208]().
*   Tag UUID: `s.GenerateUuid(uuid.UUID_TYPE_TAG)` [pkg/services/transaction_tags.go:210]().

### Soft Deletion
The system uses a `deleted` boolean flag rather than physical deletion to preserve historical data integrity.
*   Categories: `Where("uid=? AND deleted=?", uid, false)` [pkg/services/transaction_categories.go:41]().
*   Accounts: `Where("uid=? AND deleted=?", uid, false)` [pkg/services/accounts.go:43]().
*   Tags: `Where("uid=? AND deleted=?", uid, false)` [pkg/services/transaction_tags.go:43]().

### Validation Rules
*   **Duplicate Submissions**: Uses `duplicatechecker` to prevent accidental double-creation of categories or accounts if a `ClientSessionId` is provided [pkg/api/transaction_categories.go:144-164](), [pkg/api/accounts.go:226-243]().
*   **Account Constraints**: A parent account cannot have a currency set; it uses a placeholder because balances are tracked at the sub-account level [pkg/api/accounts.go:193-196]().
*   **Category Constraints**: Users cannot add sub-categories to an existing secondary category (max depth of 2) [pkg/api/transaction_categories.go:117-120]().
*   **Credit Card Logic**: Only accounts with `ACCOUNT_CATEGORY_CREDIT_CARD` can have a `CreditCardStatementDate` [pkg/api/accounts.go:182-185]() and `CreditCardLimit` [pkg/api/accounts.go:186-189]().
*   **Last Reconciled Time**: Accounts support tracking reconciliation status. The system prevents setting a last reconciled time before the current value [pkg/errs/account.go:30]().

Sources: [pkg/services/transaction_categories.go:41-43](), [pkg/services/accounts.go:43-45](), [pkg/api/accounts.go:182-185](), [pkg/api/accounts.go:186-189](), [pkg/api/accounts.go:193-196](), [pkg/api/transaction_categories.go:117-120](), [pkg/errs/account.go:30]()

---

# Page: User API

# User API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/user_data.go](cmd/user_data.go)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/forget_passwords.go](pkg/api/forget_passwords.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/errs/database.go](pkg/errs/database.go)
- [pkg/errs/token.go](pkg/errs/token.go)
- [pkg/errs/twofactor_authorization.go](pkg/errs/twofactor_authorization.go)
- [pkg/errs/user.go](pkg/errs/user.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/forget_passwords.go](pkg/services/forget_passwords.go)
- [pkg/services/users.go](pkg/services/users.go)
- [templates/email/password_reset.tmpl](templates/email/password_reset.tmpl)

</details>



This page documents the HTTP API endpoints that expose user account functionality: self-registration, profile retrieval and update, email verification, password resets, and avatar management. The handler code primarily lives in `pkg/api/users.go` [pkg/api/users.go:21-48]() and `pkg/api/forget_passwords.go` [pkg/api/forget_passwords.go:16-40](), backed by `UserService` in `pkg/services/users.go` [pkg/services/users.go:29-36]().

For authentication and token endpoints (login, 2FA, OAuth2, logout), see section 4.1. For session/token management endpoints, see section 4.6. For data export and clear endpoints, see section 10.6. For CLI user management (add, disable, delete, etc.), see section 9.2.

Sources: [pkg/api/users.go:21-48](), [pkg/api/forget_passwords.go:16-40](), [pkg/services/users.go:29-36]()

---

## Handler Overview

User endpoints are served by `UsersApi` [pkg/api/users.go:21-48](), `ForgetPasswordsApi` [pkg/api/forget_passwords.go:16-40](), and related authorization handlers.

**Handler-to-Route mapping:**

| Handler | Method | Route | Auth Required |
|---|---|---|---|
| `UserRegisterHandler` [pkg/api/users.go:50]() | `POST` | `/api/v1/users/register` | None |
| `UserForgetPasswordRequestHandler` [pkg/api/forget_passwords.go:43]() | `POST` | `/api/v1/users/forget_password` | None |
| `UserResetPasswordHandler` [pkg/api/forget_passwords.go:113]() | `POST` | `/api/v1/users/reset_password` | Reset Token |
| `UserEmailVerifyHandler` [pkg/api/users.go:152]() | `POST` | `/api/v1/users/email/verify` | Email-verify token |
| `UserProfileHandler` [pkg/api/users.go:217]() | `GET` | `/api/v1/users/profile` | JWT |
| `UserUpdateProfileHandler` [pkg/api/users.go:234]() | `POST` | `/api/v1/users/profile` | JWT |
| `UserUpdateAvatarHandler` [pkg/api/users.go:603]() | `POST` | `/api/v1/users/avatar` | JWT |
| `UserGetAvatarHandler` [pkg/api/users.go:803]() | `GET` | `/api/v1/users/avatar/:fileName` | JWT |

Sources: [pkg/api/users.go:21-48](), [pkg/api/forget_passwords.go:16-40]()

---

## Architecture

**Component relationships for the User API:**

Title: "User API Component Interaction"
```mermaid
flowchart TD
    Client["HTTPClient"]
    UA["UsersApi"]
    FPA["ForgetPasswordsApi"]
    US["UserService"]
    FPS["ForgetPasswordService"]
    TS["TokenService"]
    DB[("UserDB")]
    Storage["AvatarStorage"]
    Mail["MailService"]

    Client --> UA
    Client --> FPA
    UA --> US
    UA --> TS
    FPA --> FPS
    FPA --> US
    FPA --> TS
    US --> DB
    US --> Storage
    US --> Mail
    FPS --> Mail
    TS --> DB
```

Sources: [pkg/api/users.go:21-48](), [pkg/services/users.go:31-58](), [pkg/api/forget_passwords.go:16-40]()

---

## Registration

**Handler:** `UserRegisterHandler` [pkg/api/users.go:50-149]()

**Configuration gate:** Returns `ErrUserRegistrationNotAllowed` [pkg/errs/user.go:23]() if `EnableUserRegister` is `false` [pkg/api/users.go:51-53]().

**Request body:** `UserRegisterRequest` [pkg/models/user.go:161-170]()

| Field | Type | Constraints |
|---|---|---|
| `username` | `string` | required, max 32 [pkg/models/user.go:89]() |
| `email` | `string` | required, max 100 [pkg/models/user.go:90]() |
| `nickname` | `string` | required, max 64 [pkg/models/user.go:91]() |
| `password` | `string` | required, max 64 [pkg/models/user.go:92]() |
| `language` | `string` | required [pkg/api/users.go:77]() |
| `defaultCurrency` | `string` | required, len 3 [pkg/models/user.go:99]() |
| `categories` | object | optional `TransactionCategoryCreateBatchRequest` [pkg/api/users.go:96-102]() |

**Registration flow (Code Entity Space Bridge):**

Title: "User Registration Code Flow"
```mermaid
sequenceDiagram
    participant Client as "HTTPClient"
    participant UsersApi as "UsersApi.UserRegisterHandler"
    participant UserService as "UserService.CreateUser"
    participant TokenService as "TokenService.CreateToken"

    Client->>UsersApi: "POST /api/v1/users/register"
    UsersApi->>UserService: "CreateUser(c, user, false)"
    UserService-->>UsersApi: "User created with Uid"
    alt "EnableUserForceVerifyEmail"
        UsersApi-->>Client: "RegisterResponse (no token)"
    else
        UsersApi->>TokenService: "CreateToken(c, user)"
        TokenService-->>UsersApi: "token, claims"
        UsersApi-->>Client: "RegisterResponse (with token)"
    end
```

Sources: [pkg/api/users.go:50-149](), [pkg/models/user.go:87-170](), [pkg/services/users.go:185-233]()

---

## User Profile

### Get Profile
**Handler:** `UserProfileHandler` [pkg/api/users.go:217-232]() returns the current user's profile and basic info via `GetUserBasicInfo` [pkg/api/users.go:846]().

### Update Profile
**Handler:** `UserUpdateProfileHandler` [pkg/api/users.go:234-601]()

**Key behaviors:**
- **Validation:** Validates that `decimalSeparator` and `digitGroupingSymbol` are not identical [pkg/api/users.go:484-487]().
- **Password Rotation:** If the password is changed, the handler calls `tokens.DeleteTokensBeforeTime` [pkg/services/tokens.go:290-300]() to revoke all existing sessions [pkg/api/users.go:577-584]().
- **Email Re-verification:** If the email address is updated, the account is marked unverified via `UserService.UpdateUser` [pkg/services/users.go:247-258](), and a verification email is sent [pkg/api/users.go:234-601]().

Sources: [pkg/api/users.go:217-601](), [pkg/services/users.go:235-380]()

---

## Email Verification

**Handler:** `UserEmailVerifyHandler` [pkg/api/users.go:151-214]()

This endpoint marks a user's email address as verified using an email verification token in the request context.

**Flow:**
1. Retrieves the user based on the UID from the token [pkg/api/users.go:156-165]().
2. Checks if the user is disabled [pkg/api/users.go:167-170]().
3. Checks if the email is already verified [pkg/api/users.go:172-175]().
4. Calls `UserService.SetUserEmailVerified` [pkg/services/users.go:423-439]() to update the user's status [pkg/api/users.go:177-182]().
5. Deletes all email verification tokens for the user using `tokens.DeleteTokensByType` [pkg/api/users.go:184-190]().
6. If `RequestNewToken` is true, a new session token is created and returned [pkg/api/users.go:194-212]().

Sources: [pkg/api/users.go:151-214](), [pkg/services/users.go:423-439]()

---

## Password Reset

Password resets are managed by `ForgetPasswordsApi` [pkg/api/forget_passwords.go:16-40]().

### Request Reset Link
**Handler:** `UserForgetPasswordRequestHandler` [pkg/api/forget_passwords.go:43-110]()
1. Validates user existence by email [pkg/api/forget_passwords.go:59-74]().
2. Checks for `USER_FEATURE_RESTRICTION_TYPE_FORGET_PASSWORD` restriction [pkg/api/forget_passwords.go:81-83]().
3. Creates a `USER_TOKEN_TYPE_PASSWORD_RESET` token [pkg/api/forget_passwords.go:94-99]().
4. Sends email via `forgetPasswords.SendPasswordResetEmail` [pkg/services/forget_passwords.go:49-69]() in a background goroutine [pkg/api/forget_passwords.go:101-107]().

### Execute Reset
**Handler:** `UserResetPasswordHandler` [pkg/api/forget_passwords.go:113-186]()
1. Requires a valid password reset token.
2. Checks if the new password equals the old password [pkg/api/forget_passwords.go:152-161]().
3. Updates the user's password and salt [pkg/api/forget_passwords.go:163-174]().
4. Revokes all existing user tokens before the current time [pkg/api/forget_passwords.go:176-184]().

Sources: [pkg/api/forget_passwords.go:16-186](), [pkg/services/forget_passwords.go:49-69]()

---

## Avatar Management

### Upload Avatar
**Handler:** `UserUpdateAvatarHandler` [pkg/api/users.go:603-668]()
- Extracts file from `multipart/form-data` [pkg/api/users.go:622-632]().
- Validates file size against limits [pkg/api/users.go:634-637]().
- Calls `UserService.UpdateUserAvatar` [pkg/services/users.go:382-421]() to store the file and update database columns.

### Retrieve Avatar
**Handler:** `UserGetAvatarHandler` [pkg/api/users.go:803-832]()
- Route: `/api/v1/users/avatar/:fileName`
- Verifies that the requested filename (UID) matches the authenticated user's UID [pkg/api/users.go:811-814]().
- Fetches data via `UserService.GetUserAvatar` [pkg/services/users.go:142-184]().

Sources: [pkg/api/users.go:603-832](), [pkg/services/users.go:142-184]()

---

## Data Models

### User Record
The `User` struct represents the database schema in the `user` table [pkg/models/user.go:87-125]().

| Field | Type | Description |
|---|---|---|
| `Uid` | `int64` | Primary Key [pkg/models/user.go:88]() |
| `Username` | `string` | Unique username [pkg/models/user.go:89]() |
| `Password` | `string` | Hashed password [pkg/models/user.go:92]() |
| `Salt` | `string` | 10-char random salt [pkg/models/user.go:93]() |
| `EmailVerified` | `bool` | Verification status [pkg/models/user.go:120]() |
| `FeatureRestriction` | `core.UserFeatureRestrictions` | Bitmask of restricted features [pkg/models/user.go:117]() |

### UserBasicInfo
The `UserBasicInfo` struct is the view-object returned to the frontend [pkg/models/user.go:128-157]().

Sources: [pkg/models/user.go:87-157]()

---

## Service Layer and CLI

`UserService` [pkg/services/users.go:29-56]() provides core logic for user management. Administrative tasks can be executed via `UserDataCli` [pkg/cli/user_data.go:22-49]() or CLI commands in `cmd/user_data.go` [cmd/user_data.go:18-225]().

Title: "User Management Entities Code Entity Space"
```mermaid
classDiagram
    class UserService {
        +GetUserById(uid) User
        +CreateUser(user, noPassword) error
        +UpdateUser(user, modifyLanguage) error
        +UpdateUserAvatar(uid, reader, ext) error
        +IsPasswordEqualsUserPassword(password, user) bool
        +SetUserEmailVerified(context, username) error
    }
    class UserDataCli {
        +AddNewUser(context, username, email, nickname, password, currency) User
        +ModifyUserPassword(context, username, password) error
        +SendPasswordResetMail(context, username) error
    }

    UserService <|-- UserDataCli : uses
```

Sources: [pkg/services/users.go:29-56](), [pkg/cli/user_data.go:22-49](), [cmd/user_data.go:18-225]()

---

# Page: Statistics API

# Statistics API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/transactions.go](pkg/api/transactions.go)
- [pkg/errs/transaction.go](pkg/errs/transaction.go)
- [pkg/errs/transaction_picture.go](pkg/errs/transaction_picture.go)
- [pkg/models/transaction.go](pkg/models/transaction.go)
- [pkg/services/transactions.go](pkg/services/transactions.go)
- [pkg/utils/datetimes.go](pkg/utils/datetimes.go)
- [pkg/utils/datetimes_test.go](pkg/utils/datetimes_test.go)
- [src/components/base/PieChartBase.ts](src/components/base/PieChartBase.ts)
- [src/components/desktop/AccountAndCategorySankeyChart.vue](src/components/desktop/AccountAndCategorySankeyChart.vue)
- [src/components/desktop/PieChart.vue](src/components/desktop/PieChart.vue)
- [src/components/desktop/RadarChart.vue](src/components/desktop/RadarChart.vue)
- [src/components/mobile/PieChart.vue](src/components/mobile/PieChart.vue)
- [src/models/transaction.ts](src/models/transaction.ts)
- [src/stores/statistics.ts](src/stores/statistics.ts)
- [src/views/base/statistics/StatisticsTransactionPageBase.ts](src/views/base/statistics/StatisticsTransactionPageBase.ts)
- [src/views/desktop/statistics/TransactionPage.vue](src/views/desktop/statistics/TransactionPage.vue)
- [src/views/mobile/statistics/SettingsPage.vue](src/views/mobile/statistics/SettingsPage.vue)
- [src/views/mobile/statistics/TransactionPage.vue](src/views/mobile/statistics/TransactionPage.vue)

</details>



## Purpose and Scope

The Statistics API provides backend endpoints and frontend logic for aggregating financial data into meaningful reports. It transforms raw transaction records into categorical distributions, temporal trends, and historical asset balances, serving both desktop and mobile client implementations.

---

## Endpoint Overview

Statistics endpoints are managed by `TransactionsApi` and provide data for visualization. They utilize `TransactionService` to perform complex database aggregations across different transaction types and timeframes.

| Endpoint | Handler | Purpose |
|---|---|---|
| `GET /api/v1/transactions/statistics.json` | `TransactionStatisticsHandler` | Categorical totals (income/expense) grouped by category or account. |
| `GET /api/v1/transactions/statistics/trends.json` | `TransactionStatisticsTrendsHandler` | Time-series data for trend analysis (daily, monthly, yearly). |
| `GET /api/v1/transactions/statistics/asset_trends.json` | `TransactionStatisticsAssetTrendsHandler` | Historical account balance tracking over time. |
| `GET /api/v1/transactions/amounts.json` | `TransactionAmountsHandler` | Multi-window totals for a quick dashboard overview. |
| `GET /api/v1/transactions/count.json` | `TransactionCountHandler` | Returns the total transaction count matching specific filters. |

Sources: [pkg/api/transactions.go:33-42](), [pkg/api/transactions.go:66-115](), [pkg/api/transactions.go:173-181]()

---

## Backend Architecture and Data Flow

The backend uses a layered approach where the API layer handles request validation using Gin's binding and custom validators, and the Service layer executes business logic and database queries via Xorm.

**Diagram: Statistics API Route to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph Webserver["cmd/webserver.go"]
        Router["gin.Engine"]
    end

    subgraph ApiLayer["pkg/api/transactions.go"]
        T_API["TransactionsApi"]
        H1["TransactionStatisticsHandler"]
        H2["TransactionStatisticsTrendsHandler"]
        H3["TransactionStatisticsAssetTrendsHandler"]
        H4["TransactionCountHandler"]
    end

    subgraph ServiceLayer["pkg/services/transactions.go"]
        T_Svc["TransactionService"]
        S1["GetTransactionStatistics"]
        S2["GetTransactionTrends"]
        S3["GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime"]
        S4["GetTransactionCount"]
    end

    Router -->|"GET /api/v1/transactions/statistics.json"| H1
    Router -->|"GET /api/v1/transactions/statistics/trends.json"| H2
    Router -->|"GET /api/v1/transactions/statistics/asset_trends.json"| H3
    Router -->|"GET /api/v1/transactions/count.json"| H4

    H1 --> S1
    H2 --> S2
    H3 --> S3
    H4 --> S4
    
    T_API -->|"uses"| T_Svc
```

Sources: [pkg/api/transactions.go:33-42](), [pkg/services/transactions.go:25-40](), [pkg/api/transactions.go:66-115]()

---

## Statistics Analysis Engine

The system supports three primary analysis types, defined in the frontend by `StatisticsAnalysisType` [src/views/base/statistics/StatisticsTransactionPageBase.ts:14-19]().

### 1. Categorical Analysis
Calculates distribution totals based on transaction categories or accounts.
*   **Data Types**: Defined by `ChartDataType`, including Expense, Income, and Transfer flows [src/views/base/statistics/StatisticsTransactionPageBase.ts:15-15]().
*   **Visualizations**: Supports Pie charts, Bar charts, and Sankey diagrams [src/views/desktop/statistics/TransactionPage.vue:5-34]().
*   **Sorting**: Controlled by `ChartSortingType`, allowing sorting by amount or display order [src/views/base/statistics/StatisticsTransactionPageBase.ts:16-16](), [src/views/desktop/statistics/TransactionPage.vue:36-46]().

Sources: [src/views/base/statistics/StatisticsTransactionPageBase.ts:14-19](), [src/views/desktop/statistics/TransactionPage.vue:5-46]()

### 2. Trend Analysis
Visualizes cash flow over time.
*   **Aggregation**: Data can be aggregated by various time windows (Year, Quarter, Month, Day) using `ChartDateAggregationType` [src/views/base/statistics/StatisticsTransactionPageBase.ts:17-17]().
*   **Filtering**: The API supports filtering by `MaxTime` and `MinTime` Unix timestamps [pkg/api/transactions.go:119-123]().

Sources: [src/views/base/statistics/StatisticsTransactionPageBase.ts:14-19](), [pkg/api/transactions.go:119-123]()

### 3. Asset Trends
Tracks historical account balances. The calculation logic in `TransactionService` reconstructs the balance by iterating through transactions in chronological order [pkg/services/transactions.go:143-159]().

**Diagram: Asset Balance Reconstruction Logic**
```mermaid
flowchart TD
    Start["GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime"]
    Fetch["GetTransactionsByMaxTime"]
    Loop["IterateTransactionsReverseChronological"]
    
    subgraph BalanceLogic["pkg/services/transactions.go"]
        TypeCheck["transaction.Type"]
        Mod["TRANSACTION_DB_TYPE_MODIFY_BALANCE"]
        Inc["TRANSACTION_DB_TYPE_INCOME_OR_TRANSFER_IN"]
        Exp["TRANSACTION_DB_TYPE_EXPENSE_OR_TRANSFER_OUT"]
        
        CalcMod["accumulatedBalance += RelatedAccountAmount"]
        CalcInc["accumulatedBalance += Amount"]
        CalcExp["accumulatedBalance -= Amount"]
    end

    Start --> Fetch
    Fetch --> Loop
    Loop --> TypeCheck
    TypeCheck -->|"Modify Balance"| Mod --> CalcMod
    TypeCheck -->|"Income or Transfer In"| Inc --> CalcInc
    TypeCheck -->|"Expense or Transfer Out"| Exp --> CalcExp
    CalcMod --> Loop
    CalcInc --> Loop
    CalcExp --> Loop
```

Sources: [pkg/services/transactions.go:107-130](), [pkg/services/transactions.go:143-159](), [pkg/models/transaction.go:58-64]()

---

## Visualization Components

The frontend uses specialized components to render statistical data across Desktop (Vuetify) and Mobile (Framework7).

### Categorical Charts
*   **Desktop**: `TransactionPage.vue` [src/views/desktop/statistics/TransactionPage.vue]() handles categorical analysis using `v-select` for chart types and `v-window` for the display area [src/views/desktop/statistics/TransactionPage.vue:14-34](). The `PieChart.vue` component [src/components/desktop/PieChart.vue]() uses ECharts for rendering.
*   **Mobile**: `TransactionPage.vue` [src/views/mobile/statistics/TransactionPage.vue]() implements custom SVG-based pie charts in `pie-chart` components [src/views/mobile/statistics/TransactionPage.vue:69-106]() and list-based representations for categorical data [src/views/mobile/statistics/TransactionPage.vue:110-140](). The `PieChart.vue` component [src/components/mobile/PieChart.vue]() provides the core logic for mobile pie chart rendering.

### Trend Charts
Trend visualizations are handled by platform-specific components.
*   **Desktop**: Provides interactive menus for changing date aggregation types like Year or Month [src/views/desktop/statistics/TransactionPage.vue:99-113]().
*   **Mobile**: Uses `f7-popover` for changing data types and `f7-card` to wrap charts [src/views/mobile/statistics/TransactionPage.vue:16-59]().

Sources: [src/views/desktop/statistics/TransactionPage.vue:60-113](), [src/views/mobile/statistics/TransactionPage.vue:16-140](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:65-79](), [src/components/desktop/PieChart.vue:1-287](), [src/components/mobile/PieChart.vue:1-309]()

---

## Data Structures and Validation

### Transaction Types
The engine distinguishes between high-level types (`TransactionType`) and database-specific types (`TransactionDbType`).
*   **Modify Balance**: `TRANSACTION_TYPE_MODIFY_BALANCE` (1). Used for initial balances or adjustments [pkg/models/transaction.go:24]().
*   **Income**: `TRANSACTION_TYPE_INCOME` (2) [pkg/models/transaction.go:25]().
*   **Expense**: `TRANSACTION_TYPE_EXPENSE` (3) [pkg/models/transaction.go:26]().
*   **Transfer**: `TRANSACTION_TYPE_TRANSFER` (4). Split into `TRANSFER_OUT` (4) and `TRANSFER_IN` (5) in the database [pkg/models/transaction.go:27](), [pkg/models/transaction.go:62-63]().

### Request Validation
The API resolves parent IDs to include all sub-category or sub-account transactions:
*   **Account Filtering**: Uses `GetAccountOrSubAccountIds` to expand parent accounts [pkg/api/transactions.go:77-82]().
*   **Category Filtering**: Uses `GetCategoryOrSubCategoryIds` to expand parent categories [pkg/api/transactions.go:84-89]().
*   **Tag Filtering**: Supports complex tag logic via `ParseTransactionTagFilter` [pkg/api/transactions.go:94-101]().

### Error Handling
The system returns specific errors for invalid statistics requests:
*   `ErrTransactionTypeInvalid`: When a requested type is not supported [pkg/errs/transaction.go:9]().
*   `ErrUserIdInvalid`: If the user context is missing or invalid [pkg/services/transactions.go:44-46]().
*   `ErrTransactionIdInvalid`: If an ID provided for filtering is malformed [pkg/errs/transaction.go:7]().

Sources: [pkg/models/transaction.go:19-64](), [pkg/api/transactions.go:76-101](), [pkg/errs/transaction.go:7-10](), [pkg/services/transactions.go:43-51]()

---

# Page: Data Management API

# Data Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/user_data.go](cmd/user_data.go)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/models/data_management.go](pkg/models/data_management.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/users.go](pkg/services/users.go)
- [src/models/data_management.ts](src/models/data_management.ts)
- [src/views/base/users/DataManagementPageBase.ts](src/views/base/users/DataManagementPageBase.ts)
- [src/views/mobile/users/DataManagementPage.vue](src/views/mobile/users/DataManagementPage.vue)

</details>



This page documents the HTTP API endpoints exposed by the `DataManagementsApi` handler in [pkg/api/data_managements.go](), which covers transaction data export (CSV/TSV), aggregate data statistics, and data-clearing operations.

For CLI-based equivalents of these operations, see [User Data Management](#4.3). For the transaction import pipeline (including format parsing and column mapping), see [Transaction Import and Export](#3.1.4). For statistics aggregation endpoints, see [Statistics API](#10.5).

Sources: [pkg/api/data_managements.go:1-58]()

---

## Handler and Endpoint Overview

All routes in this group require a valid authenticated session (JWT). The singleton handler struct `DataManagementsApi` is initialized in [pkg/api/data_managements.go:41-60]() and wires together the following services:

| Service field | Service type | Purpose |
|---|---|---|
| `tokens` | `TokenService` | Token validation and lifecycle management [pkg/api/data_managements.go:46]() |
| `users` | `UserService` | Password verification and feature restrictions [pkg/api/data_managements.go:47]() |
| `accounts` | `AccountService` | Account validation for account-scoped clears [pkg/api/data_managements.go:48]() |
| `transactions` | `TransactionService` | Transaction retrieval and deletion [pkg/api/data_managements.go:49]() |
| `categories` | `TransactionCategoryService` | Category count and deletion [pkg/api/data_managements.go:50]() |
| `tags` | `TransactionTagService` | Tag count and deletion [pkg/api/data_managements.go:51]() |
| `tagGroups` | `TransactionTagGroupService` | Tag group deletion [pkg/api/data_managements.go:52]() |
| `pictures` | `TransactionPictureService` | Picture count [pkg/api/data_managements.go:53]() |
| `templates` | `TransactionTemplateService` | Template count and deletion [pkg/api/data_managements.go:54]() |
| `userCustomIcons` | `UserCustomIconService` | Custom icon count [pkg/api/data_managements.go:55]() |
| `importPresets` | `ImportPresetsService` | Import preset count [pkg/api/data_managements.go:56]() |
| `userCustomExchangeRates` | `UserCustomExchangeRatesService` | Custom rate deletion [pkg/api/data_managements.go:57]() |
| `insightsExploreres` | `InsightsExplorerService` | Explorer count and deletion [pkg/api/data_managements.go:58]() |

**Endpoint summary:**

| Handler Method | HTTP Method | Description |
|---|---|---|
| `ExportDataToEzbookkeepingCSVHandler` | `GET` | Export all transactions as CSV [pkg/api/data_managements.go:62-65]() |
| `ExportDataToEzbookkeepingTSVHandler` | `GET` | Export all transactions as TSV [pkg/api/data_managements.go:67-70]() |
| `DataStatisticsHandler` | `GET` | Return aggregate counts of all user data [pkg/api/data_managements.go:73-159]() |
| `ClearAllDataHandler` | `POST` | Delete all user data (requires password) [pkg/api/data_managements.go:161-166]() |

Title: "Data Management API Architecture"
```mermaid
flowchart TD
    Client["Client"] --> Router["GinRouter"]
    Router --> DM["api.DataManagementsApi"]

    DM --> ExportCSV["ExportDataToEzbookkeepingCSVHandler"]
    DM --> ExportTSV["ExportDataToEzbookkeepingTSVHandler"]
    DM --> Stats["DataStatisticsHandler"]
    DM --> ClearAll["ClearAllDataHandler"]

    ExportCSV --> Converter["converters.GetTransactionDataExporter"]
    ExportTSV --> Converter

    Stats --> AccountSvc["services.AccountService"]
    Stats --> CatSvc["services.TransactionCategoryService"]
    Stats --> TagSvc["services.TransactionTagService"]
    Stats --> TxSvc["services.TransactionService"]
    Stats --> PicSvc["services.TransactionPictureService"]
    Stats --> TplSvc["services.TransactionTemplateService"]
    Stats --> IESvc["services.InsightsExplorerService"]
    Stats --> IconSvc["services.UserCustomIconService"]
    Stats --> ImportPresetSvc["services.ImportPresetsService"]

    ClearAll --> TplSvc
    ClearAll --> TxSvc
    ClearAll --> CatSvc
    ClearAll --> TagSvc
    ClearAll --> IESvc
    ClearAll --> TagGroupSvc["services.TransactionTagGroupService"]
    ClearAll --> CustomExchangeRatesSvc["services.UserCustomExchangeRatesService"]
```

Sources: [pkg/api/data_managements.go:41-60](), [pkg/api/data_managements.go:62-166]()

---

## Data Export Endpoints

### Handlers

Both export handlers delegate to export file content generation logic [pkg/api/data_managements.go:62-70](), passing format specifiers.

Title: "Data Export Sequence"
```mermaid
sequenceDiagram
    participant C as "Client"
    participant H as "api.DataManagementsApi"
    participant Config as "settings.Container"
    participant UserSvc as "services.UserService"
    participant TxSvc as "services.TransactionService"
    participant Conv as "converters.GetTransactionDataExporter"

    C->>H: "GET /api/data/export.csv"
    H->>Config: "EnableDataExport?"
    alt "disabled"
        H-->>C: "errs.ErrDataExportNotAllowed"
    end
    H->>UserSvc: "GetUserById"
    H->>TxSvc: "GetAllTransactions"
    H->>Conv: "converters.GetTransactionDataExporter"
    Conv-->>H: "TransactionDataExporter"
    H-->>C: "ExportedFileBytes"
```

### Feature Gate

Export is gated by two independent checks:
1. **Server-level:** `EnableDataExport` configuration flag must be enabled.
2. **User-level:** The authenticated user must not have `USER_FEATURE_RESTRICTION_TYPE_EXPORT_TRANSACTION` set in their `FeatureRestriction` field [pkg/models/user.go:120]().

### Request Parameters

Export requests are parsed from the query string into `models.ExportTransactionDataRequest` [pkg/models/data_management.go:30-41]().

### Export Logic

Data collected per export includes accounts, categories, tags, tag indexes, and transactions fetched in pages of `pageCountForDataExport = 1000` [pkg/api/data_managements.go:20]().

Sources: [pkg/api/data_managements.go:20](), [pkg/api/data_managements.go:62-70](), [pkg/models/user.go:120](), [pkg/models/data_management.go:30-41]()

---

## Data Statistics Endpoint

### Handler: `DataStatisticsHandler`

Issues count queries per resource type. All counts are fetched independently and returned as a single JSON object [pkg/api/data_managements.go:73-159]().

**Response model: `models.DataStatisticsResponse`** [pkg/models/data_management.go:16-28]()

| Field | Source service method |
|---|---|
| `TotalAccountCount` | `AccountService.GetTotalAccountCountByUid` [pkg/api/data_managements.go:75]() |
| `TotalTransactionCategoryCount` | `TransactionCategoryService.GetTotalCategoryCountByUid` [pkg/api/data_managements.go:82]() |
| `TotalTransactionTagCount` | `TransactionTagService.GetTotalTagCountByUid` [pkg/api/data_managements.go:89]() |
| `TotalTransactionCount` | `TransactionService.GetTotalTransactionCountByUid` [pkg/api/data_managements.go:96]() |
| `TotalTransactionPictureCount` | `TransactionPictureService.GetTotalTransactionPicturesCountByUid` [pkg/api/data_managements.go:103]() |
| `TotalExplorationCount` | `InsightsExplorerService.GetTotalExplorationsCountByUid` [pkg/api/data_managements.go:110]() |
| `TotalTransactionTemplateCount` | `TransactionTemplateService.GetTotalNormalTemplateCountByUid` [pkg/api/data_managements.go:117]() |
| `TotalScheduledTransactionCount` | `TransactionTemplateService.GetTotalScheduledTemplateCountByUid` [pkg/api/data_managements.go:124]() |
| `TotalCustomIconCount` | `UserCustomIconService.GetTotalCustomIconsCountByUid` [pkg/api/data_managements.go:131]() |
| `TotalImportPresetCount` | `ImportPresetsService.GetTotalImportPresetCountByUid` [pkg/api/data_managements.go:138]() |

The frontend component `src/views/mobile/users/DataManagementPage.vue` displays these statistics, formatting the counts using localized numerals [src/views/mobile/users/DataManagementPage.vue:18-29]().

Sources: [pkg/api/data_managements.go:73-159](), [pkg/models/data_management.go:16-28](), [src/views/mobile/users/DataManagementPage.vue:18-29]()

---

## Data Clearing Endpoints

Clearing handlers require the user's **current password** in the JSON request body [pkg/models/data_management.go:6-8](). A failed password check returns `ErrUserPasswordWrong`. Users with the corresponding feature restriction are rejected with `ErrNotPermittedToPerformThisAction`.

### `ClearAllDataHandler`

Deletes user data across templates, transactions, categories, tags, tag groups, custom exchange rates, and insights explorers [pkg/api/data_managements.go:161-166](). User accounts are **not** deleted by this operation.

Title: "Data Clearing Flow"
```mermaid
flowchart LR
    ClearAll["DataManagementsApi.ClearAllDataHandler"] --> PwCheck["services.UserService.IsPasswordEqualsUserPassword"]
    PwCheck --> DeleteTemplates["services.TransactionTemplateService.DeleteAllTemplatesByUid"]
    PwCheck --> DeleteTx["services.TransactionService.DeleteAllTransactionsByUid"]
    PwCheck --> DeleteCats["services.TransactionCategoryService.DeleteAllCategoriesByUid"]
    PwCheck --> DeleteTags["services.TransactionTagService.DeleteAllTagsByUid"]
    PwCheck --> DeleteTagGroups["services.TransactionTagGroupService.DeleteAllTagGroupsByUid"]
    PwCheck --> DeleteCustomExchangeRates["services.UserCustomExchangeRatesService.DeleteAllCustomExchangeRatesByUid"]
    PwCheck --> DeleteInsightsExplorers["services.InsightsExplorerService.DeleteAllExplorationsByUid"]
```

Sources: [pkg/api/data_managements.go:161-166](), [pkg/models/data_management.go:6-8]()

---

## CLI Equivalents

The `userdata` CLI command group provides administrative tools for managing user data, including adding users, modifying passwords, and managing feature restrictions [pkg/cli/user_data.go:1-105](), [cmd/user_data.go:18-260]().

Title: "CLI User Data Management Commands"
```mermaid
graph TD
    CLI["Command Line Interface"] --> UserDataCmd["cmd.UserData"]

    UserDataCmd --> UserAdd["user-add"]
    UserDataCmd --> UserGet["user-get"]
    UserDataCmd --> UserModifyPassword["user-modify-password"]
    UserDataCmd --> UserEnable["user-enable"]
    UserDataCmd --> UserDisable["user-disable"]
    UserDataCmd --> UserSetRestrictFeatures["user-set-restrict-features"]
    UserDataCmd --> UserAddRestrictFeatures["user-add-restrict-features"]
    UserDataCmd --> UserRemoveRestrictFeatures["user-remove-restrict-features"]
    UserDataCmd --> UserResendVerifyEmail["user-resend-verify-email"]
    UserDataCmd --> UserSetEmailVerified["user-set-email-verified"]
    UserDataCmd --> UserSetEmailUnverified["user-set-email-unverified"]
    UserDataCmd --> UserDelete["user-delete"]
    UserDataCmd --> User2FADisable["user-2fa-disable"]
    UserDataCmd --> UserSessionList["user-session-list"]
    UserDataCmd --> UserSessionNew["user-session-new"]

    UserAdd --> CliUserDataAddUser["cli.UserData.AddNewUser"]
    UserGet --> CliUserDataGetUser["cli.UserData.GetUserByUsername"]
    UserModifyPassword --> CliUserDataModifyPassword["cli.UserData.ModifyUserPassword"]
    UserResendVerifyEmail --> CliUserDataSendPasswordResetMail["cli.UserData.SendPasswordResetMail"]
    UserSetEmailVerified --> CliUserDataSetEmailVerified["cli.UserData.SetUserEmailVerified"]
    UserSetEmailUnverified --> CliUserDataSetEmailUnverified["cli.UserData.SetUserEmailUnverified"]
    UserDelete --> CliUserDataDeleteUser["cli.UserData.DeleteUser"]
    User2FADisable --> CliUserDataDisableUser2FA["cli.UserData.DisableUser2FA"]
    UserSessionList --> CliUserDataListUserTokens["cli.UserData.ListUserTokens"]
    UserSessionNew --> CliUserDataCreateNewUserToken["cli.UserData.CreateNewUserToken"]
```

Sources: [pkg/cli/user_data.go:1-105](), [cmd/user_data.go:18-260]()

---

# Page: Template and Scheduled Transaction API

# Template and Scheduled Transaction API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/transaction_templates.go](pkg/api/transaction_templates.go)
- [pkg/errs/transaction_template.go](pkg/errs/transaction_template.go)
- [pkg/models/transaction_template.go](pkg/models/transaction_template.go)
- [pkg/services/transaction_templates.go](pkg/services/transaction_templates.go)
- [pkg/services/transactions_test.go](pkg/services/transactions_test.go)
- [src/models/transaction_template.ts](src/models/transaction_template.ts)

</details>



This document describes the REST API endpoints for managing transaction templates and scheduled transactions. Transaction templates enable quick transaction entry, while scheduled transactions automate recurring financial activities.

---

## Purpose and Scope

The Transaction Template API allows users to define reusable transaction patterns. These are categorized into two types:
1. **Normal Templates**: Used as "shortcuts" to pre-fill the transaction entry form in the UI.
2. **Scheduled Transactions**: Templates with frequency rules (daily, weekly, monthly, yearly, or every N days) that the system uses to automatically generate transactions at specific times.

The backend provides comprehensive validation for these entities, ensuring that scheduled frequencies are correctly formatted and that associated accounts and categories exist and belong to the user.

Sources: [pkg/api/transaction_templates.go:53](), [pkg/api/transaction_templates.go:134-158](), [pkg/services/transaction_templates.go:44-53]()

---

## System Architecture and Data Flow

The template system follows a standard layered architecture: the Gin web server handles routing, the `TransactionTemplatesApi` validates requests, and the `TransactionTemplateService` performs database operations via Xorm.

### Code Entity Mapping

The following diagram maps natural language concepts to specific code entities within the backend.

**Backend Template Management Architecture**
```mermaid
graph TD
    subgraph "pkg/api/transaction_templates.go"
        TTApi["TransactionTemplatesApi"]
        TTApi_List["TemplateListHandler"]
        TTApi_Create["TemplateCreateHandler"]
        TTApi_Modify["TemplateModifyHandler"]
        TTApi_Get["TemplateGetHandler"]
    end

    subgraph "pkg/services/transaction_templates.go"
        TTService["TransactionTemplateService"]
        TTService_GetAll["GetAllTemplatesByUid"]
        TTService_GetById["GetTemplateByTemplateId"]
        TTService_Create["CreateTemplate"]
        TTService_Modify["ModifyTemplate"]
    end

    TTApi_List --> TTService_GetAll
    TTApi_Get --> TTService_GetById
    TTApi_Create --> TTService_Create
    TTApi_Modify --> TTService_Modify
```

Sources: [pkg/api/transaction_templates.go:21-41](), [pkg/services/transaction_templates.go:15-31](), [pkg/services/transaction_templates.go:109-162](), [pkg/api/transaction_templates.go:44-80](), [pkg/api/transaction_templates.go:111-158]()

---

## Data Model

Transaction templates and scheduled transactions share the same database table, distinguished by the `TemplateType` field. The `TransactionTemplate` struct [pkg/models/transaction_template.go:33-60]() defines the database schema.

| Field | Type | Description |
| :--- | :--- | :--- |
| `TemplateId` | `int64` | Primary Key (UUID generated by `GenerateUuid`) [pkg/models/transaction_template.go:34]() |
| `Uid` | `int64` | User ID, indexed [pkg/models/transaction_template.go:35]() |
| `Deleted` | `bool` | Soft delete flag, indexed [pkg/models/transaction_template.go:36]() |
| `TemplateType` | `TransactionTemplateType` | `1` for Normal (`TRANSACTION_TEMPLATE_TYPE_NORMAL`), `2` for Schedule (`TRANSACTION_TEMPLATE_TYPE_SCHEDULE`) [pkg/models/transaction_template.go:37](), [pkg/models/transaction_template.go:15-17]() |
| `Name` | `string` | Template name [pkg/models/transaction_template.go:38]() |
| `Type` | `TransactionType` | Transaction type (Income, Expense, Transfer) [pkg/models/transaction_template.go:39]() |
| `CategoryId` | `int64` | Category ID [pkg/models/transaction_template.go:40]() |
| `AccountId` | `int64` | Source Account ID [pkg/models/transaction_template.go:41]() |
| `ScheduledFrequencyType` | `TransactionScheduleFrequencyType` | Recurrence type (Disabled, Weekly, Monthly, Daily, Yearly, EveryNDays) [pkg/models/transaction_template.go:42](), [pkg/models/transaction_template.go:23-30]() |
| `ScheduledFrequency` | `string` | Rule string for recurrence (e.g., days of week or month) [pkg/models/transaction_template.go:43]() |
| `ScheduledStartTime` | `*int64` | Unix timestamp for scheduled start time [pkg/models/transaction_template.go:44]() |
| `ScheduledEndTime` | `*int64` | Unix timestamp for scheduled end time [pkg/models/transaction_template.go:45]() |
| `ScheduledAt` | `int16` | Time of day in minutes from midnight [pkg/models/transaction_template.go:46]() |
| `ScheduledTimezoneName` | `string` | Timezone name for scheduled transactions [pkg/models/transaction_template.go:47]() |
| `ScheduledTimezoneUtcOffset`| `int16` | User's timezone offset in minutes [pkg/models/transaction_template.go:48]() |
| `TagIds` | `string` | Comma-separated string of tag IDs [pkg/models/transaction_template.go:49]() |
| `Amount` | `int64` | Transaction amount [pkg/models/transaction_template.go:50]() |
| `RelatedAccountId` | `int64` | Destination Account ID for transfers [pkg/models/transaction_template.go:51]() |
| `RelatedAccountAmount` | `int64` | Destination amount for transfers [pkg/models/transaction_template.go:52]() |
| `HideAmount` | `bool` | Whether to hide the amount [pkg/models/transaction_template.go:53]() |
| `Comment` | `string` | Transaction comment [pkg/models/transaction_template.go:54]() |
| `DisplayOrder` | `int32` | Order for display in UI [pkg/models/transaction_template.go:55]() |
| `Hidden` | `bool` | Whether the template is hidden [pkg/models/transaction_template.go:56]() |
| `CreatedUnixTime` | `int64` | Creation timestamp [pkg/models/transaction_template.go:57]() |
| `UpdatedUnixTime` | `int64` | Last update timestamp [pkg/models/transaction_template.go:58]() |
| `DeletedUnixTime` | `int64` | Deletion timestamp [pkg/models/transaction_template.go:59]() |

Sources: [pkg/models/transaction_template.go:33-60](), [pkg/models/transaction_template.go:15-17](), [pkg/models/transaction_template.go:23-30]()

---

## Implementation Details

### Validation Logic
The `TransactionTemplateService` ensures data integrity through validation logic executed during template creation and modification [pkg/services/transaction_templates.go:126](), [pkg/services/transaction_templates.go:146](). It verifies that:
1. The user ID is valid [pkg/services/transaction_templates.go:35-37]().
2. The template name is not empty and within length limits.
3. Associated accounts and categories exist and belong to the user.
4. For scheduled transactions, frequency parameters are provided and valid [pkg/api/transaction_templates.go:134-158]().

Sources: [pkg/services/transaction_templates.go:34-87](), [pkg/api/transaction_templates.go:134-158](), [pkg/services/transaction_templates.go:126](), [pkg/services/transaction_templates.go:146]()

### Duplicate Submission Check
The `TemplateCreateHandler` utilizes a duplicate checker mechanism to prevent multiple identical templates from being created if a user submits rapidly. It checks the client session identifier provided by the frontend. This is handled by `ApiUsingDuplicateChecker` [pkg/api/transaction_templates.go:33-38]().

Sources: [pkg/api/transaction_templates.go:21-41](), [pkg/api/transaction_templates.go:33-38]()

### Frontend Store and API Service
The frontend manages templates using Pinia stores and dedicated API services interfacing with the backend REST endpoints. The `TransactionTemplate` class [src/models/transaction_template.ts:7]() in the frontend mirrors the backend data model and provides methods for converting to API request formats, such as `toTemplateCreateRequest` [src/models/transaction_template.ts:45-66]() and `toTemplateModifyRequest` [src/models/transaction_template.ts:68-88]().

**Frontend API Client Mapping**
```mermaid
graph LR
    subgraph "Frontend Services and API Endpoints"
        S_List["getTransactionTemplates"] --> B_List["/api/v1/transaction/templates/list.json"]
        S_Get["getTransactionTemplate"] --> B_Get["/api/v1/transaction/templates/get.json"]
        S_Add["addTransactionTemplate"] --> B_Add["/api/v1/transaction/templates/add.json"]
        S_Modify["modifyTransactionTemplate"] --> B_Modify["/api/v1/transaction/templates/modify.json"]
        S_Hide["hideTransactionTemplate"] --> B_Hide["/api/v1/transaction/templates/hide.json"]
        S_Delete["deleteTransactionTemplate"] --> B_Delete["/api/v1/transaction/templates/delete.json"]
        S_Move["moveTransactionTemplate"] --> B_Move["/api/v1/transaction/templates/move.json"]
    end
```
Sources: [pkg/api/transaction_templates.go:43-400](), [src/models/transaction_template.ts:7](), [src/models/transaction_template.ts:45-66](), [src/models/transaction_template.ts:68-88]()

---

## API Endpoints

### List Templates
**Endpoint**: `GET /api/v1/transaction/templates/list.json`
Retrieves templates based on the `templateType` query parameter (`models.TransactionTemplateListRequest` [pkg/models/transaction_template.go:62-64]()). It also checks if scheduled transactions are enabled in the server configuration [pkg/api/transaction_templates.go:58-60](). The response is sorted by display order [pkg/api/transaction_templates.go:77]().

Sources: [pkg/api/transaction_templates.go:43-80](), [pkg/api/transaction_templates.go:45-46](), [pkg/api/transaction_templates.go:58-60](), [pkg/api/transaction_templates.go:77](), [pkg/models/transaction_template.go:62-64]()

### Get Template
**Endpoint**: `GET /api/v1/transaction/templates/get.json`
Retrieves a single transaction template by its `id` (`models.TransactionTemplateGetRequest` [pkg/models/transaction_template.go:67-70]()). It also checks if scheduled transactions are enabled if the template type is scheduled [pkg/api/transaction_templates.go:100-102]().

Sources: [pkg/api/transaction_templates.go:82-108](), [pkg/api/transaction_templates.go:100-102](), [pkg/models/transaction_template.go:67-70]()

### Create Template
**Endpoint**: `POST /api/v1/transaction/templates/add.json`
Accepts a JSON body (`models.TransactionTemplateCreateRequest` [pkg/models/transaction_template.go:72-92]()). For scheduled transactions, it validates that `ScheduledFrequencyType`, `ScheduledFrequency`, and `ScheduledTimezoneUtcOffset` are present [pkg/api/transaction_templates.go:134-140](). It also limits the maximum number of tags via `maximumTagsCountOfTemplate` [pkg/api/transaction_templates.go:18](), [pkg/api/transaction_templates.go:160-162]().

Sources: [pkg/api/transaction_templates.go:111-158](), [pkg/api/transaction_templates.go:18](), [pkg/api/transaction_templates.go:134-140](), [pkg/api/transaction_templates.go:160-162](), [pkg/models/transaction_template.go:72-92]()

### Modify Template
**Endpoint**: `POST /api/v1/transaction/templates/modify.json`
Updates an existing template. It requires the `id` of the template (`models.TransactionTemplateModifyRequest` [pkg/models/transaction_template.go:101-108]()) and performs validation similar to the creation handler [pkg/services/transaction_templates.go:146-150]().

Sources: [pkg/services/transaction_templates.go:138-162](), [pkg/models/transaction_template.go:101-108](), [pkg/services/transaction_templates.go:146-150]()

### Hide Templates
**Endpoint**: `POST /api/v1/transaction/templates/hide.json`
Updates the `hidden` status for one or more templates identified by their IDs. This calls `UserDataDB(uid).DoTransaction` to update the `hidden` and `updated_unix_time` fields [pkg/services/transaction_templates.go:178]().

Sources: [pkg/services/transaction_templates.go:165-188]()

### Delete Templates
**Endpoint**: `POST /api/v1/transaction/templates/delete.json`
Marks one or more templates as `deleted` in the database, identified by their IDs. This is a soft delete operation performed within a transaction.

Sources: [pkg/services/transaction_templates.go:217-232]()

### Reorder Templates
**Endpoint**: `POST /api/v1/transaction/templates/move.json`
Updates the `display_order` for a batch of templates to reflect the user's preferred sorting in the UI. The service layer iterates through the templates and updates each record [pkg/services/transaction_templates.go:201-204]().

Sources: [pkg/services/transaction_templates.go:191-214]()

---

## Scheduled Transaction Processing Flow

The following diagram illustrates how a scheduled template is queried. The backend identifies scheduled templates through the service layer which filters by the appropriate type. The `createTransactionByScheduledTransactionTemplate` function [pkg/services/transactions_test.go:23]() is responsible for generating actual transactions from scheduled templates, handling various frequency types and validations.

**Scheduled Transaction Data Retrieval**
```mermaid
sequenceDiagram
    participant S as "TransactionTemplateService"
    participant DB as "UserDataDB (Xorm)"
    participant TS as "TransactionService"

    S->>DB: "GetAllTemplatesByUid(uid, TRANSACTION_TEMPLATE_TYPE_SCHEDULE)"
    DB-->>S: "[]*models.TransactionTemplate"
    Note over S: "Returns templates where template_type=2 and deleted=false"
    TS->>TS: "createTransactionByScheduledTransactionTemplate(context, template, startTimeInUTC, startTimeUnix)"
    Note over TS: "Generates a transaction based on template and schedule"
```

Sources: [pkg/services/transaction_templates.go:56-65](), [pkg/services/transaction_templates.go:45-53](), [pkg/services/transactions_test.go:23]()

---

# Page: System and Utility APIs

# System and Utility APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [pkg/api/amap_api_proxies.go](pkg/api/amap_api_proxies.go)
- [pkg/api/exchange_rates.go](pkg/api/exchange_rates.go)
- [pkg/api/healths.go](pkg/api/healths.go)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/systems.go](pkg/api/systems.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/core/application.go](pkg/core/application.go)
- [pkg/core/context.go](pkg/core/context.go)
- [pkg/core/context_cli.go](pkg/core/context_cli.go)
- [pkg/core/context_cron.go](pkg/core/context_cron.go)
- [pkg/core/context_null.go](pkg/core/context_null.go)
- [pkg/core/handler.go](pkg/core/handler.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/errs/global.go](pkg/errs/global.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/errs/system.go](pkg/errs/system.go)
- [pkg/errs/transaction_category.go](pkg/errs/transaction_category.go)
- [pkg/exchangerates/euro_central_bank_datasource.go](pkg/exchangerates/euro_central_bank_datasource.go)
- [pkg/middlewares/recovery.go](pkg/middlewares/recovery.go)
- [pkg/middlewares/request_log.go](pkg/middlewares/request_log.go)
- [pkg/models/exchange_rate.go](pkg/models/exchange_rate.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)
- [pkg/settings/setting_container.go](pkg/settings/setting_container.go)
- [pkg/utils/api.go](pkg/utils/api.go)

</details>



This page documents utility and system-level REST API endpoints that provide server configuration, versioning information, exchange rate data, map tile proxying, health checks, and Model Context Protocol (MCP) tool execution. These endpoints support the frontend application and enable integration with external services while maintaining security and strict validation standards.

---

## Overview

The System and Utility APIs are categorized into several functional areas:

1. **Server Settings JavaScript API**: Dynamically generates configuration for the frontend, preventing hardcoded secrets in client bundles (`api.ServerSettingsJavascriptHandler` [cmd/webserver.go:148]()).
2. **Exchange Rates API**: Retrieves latest rates from global providers and manages user-defined custom rates (`api.ExchangeRatesApi` [pkg/api/exchange_rates.go:14-18]()).
3. **Map Image Proxy API**: Proxies map tile requests to providers to hide API keys and handle CORS (`api.MapImageProxy` [pkg/api/map_image_proxies.go:27-31]()).
4. **Model Context Protocol (MCP) API**: Provides a standardized interface for AI/LLM tools to interact with bookkeeping data via `mcp.MCPContainer` [pkg/mcp/mcp_container.go:14-21]().
5. **Health and System APIs**: Provides server status, versioning information, database connectivity health, and robust error handling wrappers.

Sources: [pkg/api/exchange_rates.go:1-106](), [pkg/api/map_image_proxies.go:27-139](), [pkg/mcp/mcp_container.go:14-21](), [cmd/webserver.go:148]()

---

## Server Settings JavaScript API

The server settings bridge dynamically generates a JavaScript file containing configuration that the frontend needs to operate correctly. This allows the backend to control feature flags and provide public API endpoints without exposing sensitive credentials.

### Settings Endpoint

**Endpoints:**
* `GET /server_settings.js`
* `GET /mobile/server_settings.js`

**Handler Function:** `ServerSettingsJavascriptHandler` in `pkg/api/systems.go`.

**Implementation Details:**
The system uses an in-memory cache (`persistence.NewInMemoryStore`) for these settings with a short expiration [cmd/webserver.go:134-134](). The response is served with the `application/javascript` content type. The settings are derived from the global `settings.ConfigContainer` [pkg/settings/setting_container.go:4-6](), which holds the current `settings.Config` singleton via `GetCurrentConfig` [pkg/settings/setting_container.go:19-21](). Sensitive data like database passwords, API keys, and secret keys are stripped via `cmd.getConfigWithoutSensitiveData` [cmd/initializer.go:165-222]() before exposure to prevent credential leakage.

Title: "ServerSettingsDataFlow"
```mermaid
graph TB
    ConfigContainer["settings.ConfigContainer"] --> GetCurrentConfig["settings.ConfigContainer.GetCurrentConfig"]
    GetCurrentConfig --> ServerSettingsJavascriptHandler["api.ServerSettingsJavascriptHandler"]
    ServerSettingsJavascriptHandler --> getConfigWithoutSensitiveData["cmd.getConfigWithoutSensitiveData"]
    getConfigWithoutSensitiveData --> WindowSettings["window.EZBOOKKEEPING_SERVER_SETTINGS"]
```

Sources: [pkg/settings/setting_container.go:4-21](), [cmd/webserver.go:134-148](), [cmd/initializer.go:165-222]()

---

## Exchange Rates API

The exchange rates API retrieves the latest exchange rate data from configured global data sources (`exchangerates` package) and manages user-specific custom rates.

### Latest Exchange Rates

**Endpoint:** `GET /api/v1/exchange_rates/latest.json`

**Handler Function:** `LatestExchangeRateHandler` in `pkg/api/exchange_rates.go` [pkg/api/exchange_rates.go:32-40]().

**Implementation:**
The handler calls `exchangerates.Container.GetLatestExchangeRates` [pkg/api/exchange_rates.go:33](). The system supports various central bank data sources (such as European Central Bank [pkg/exchangerates/euro_central_bank_datasource.go:31-33](), Bank of Canada, etc.) that build HTTP requests and parse content into a standard `models.LatestExchangeRateResponse` [pkg/exchangerates/euro_central_bank_datasource.go:54-107]().

### User Custom Exchange Rates

Users can override global rates or define rates for currencies not provided by the central bank.

*   **Update:** `POST /api/v1/exchange_rates/custom/update` handled by `UserCustomExchangeRateUpdateHandler` [pkg/api/exchange_rates.go:43-73]().
*   **Delete:** `POST /api/v1/exchange_rates/custom/delete` handled by `UserCustomExchangeRateDeleteHandler` [pkg/api/exchange_rates.go:76-106]().

Custom rates are stored in the database using the `models.UserCustomExchangeRate` model.

Title: "ExchangeRateProcessingFlow"
```mermaid
graph LR
    ExchangeRatesApi["api.ExchangeRatesApi"] --> LatestExchangeRateHandler["api.ExchangeRatesApi.LatestExchangeRateHandler"]
    ExchangeRatesApi --> UserCustomExchangeRateUpdateHandler["api.ExchangeRatesApi.UserCustomExchangeRateUpdateHandler"]
    ExchangeRatesApi --> UserCustomExchangeRateDeleteHandler["api.ExchangeRatesApi.UserCustomExchangeRateDeleteHandler"]
    UserCustomExchangeRateUpdateHandler --> UserCustomExchangeRatesService["services.UserCustomExchangeRatesService"]
    UserCustomExchangeRateDeleteHandler --> UserCustomExchangeRatesService
    UserCustomExchangeRatesService --> UserCustomExchangeRate["models.UserCustomExchangeRate"]
```

Sources: [pkg/api/exchange_rates.go:1-106](), [pkg/exchangerates/euro_central_bank_datasource.go:31-107]()

---

## Map Image Proxy API

To support geographic features while protecting API keys and bypassing CORS restrictions, ezBookkeeping provides a reverse proxy handler for map tiles and annotations.

**Endpoints:**
* `GET /api/v1/map/tile/:zoomLevel/:coordinateX/:fileName`
* `GET /api/v1/map/annotation/:zoomLevel/:coordinateX/:fileName`

**Implementation:**
The map proxy uses `httputil.ReverseProxy` [pkg/api/map_image_proxies.go:55](). It supports providers like OpenStreetMap, TomTom, and TianDiTu [pkg/api/map_image_proxies.go:56-82](). For providers requiring authentication keys, such as TomTom or TianDiTu, the proxy injects the configured API key into the forwarded upstream request. The `api.MapImageProxy` struct [pkg/api/map_image_proxies.go:27-31]() initializes an `http.Transport` via `initializeHttpTransport` [pkg/api/map_image_proxies.go:42-52]() to handle HTTP requests, setting a proxy URL from the application configuration via `httpclient.SetProxyUrl` [pkg/api/map_image_proxies.go:51](). The `MapTileImageProxyHandler` [pkg/api/map_image_proxies.go:55-86]() and `MapAnnotationImageProxyHandler` [pkg/api/map_image_proxies.go:89-98]() determine the target URL based on the `provider` query parameter and the application's configured map provider [pkg/api/map_image_proxies.go:102-107]().

Title: "MapImageProxyFlow"
```mermaid
graph TD
    WebContext["core.WebContext"] --> MapImageProxy["api.MapImageProxy"]
    MapImageProxy --> MapTileImageProxyHandler["api.MapImageProxy.MapTileImageProxyHandler"]
    MapImageProxy --> MapAnnotationImageProxyHandler["api.MapImageProxy.MapAnnotationImageProxyHandler"]
    MapTileImageProxyHandler --> mapImageProxyHandler["api.MapImageProxy.mapImageProxyHandler"]
    MapAnnotationImageProxyHandler --> mapImageProxyHandler
    mapImageProxyHandler --> initializeHttpTransport["api.MapImageProxy.initializeHttpTransport"]
    initializeHttpTransport --> SetProxyUrl["httpclient.SetProxyUrl"]
    mapImageProxyHandler --> ReverseProxy["httputil.ReverseProxy"]
```

Sources: [pkg/api/map_image_proxies.go:27-139]()

---

## Model Context Protocol (MCP) API

The MCP implementation enables AI assistants to interact with ezBookkeeping data through a structured JSON-RPC or tool invocation interface.

### Tool Registration and Handling

The MCP system is initialized via `mcp.InitializeMCPHandlers` [cmd/webserver.go:69-74](). It registers tools into `mcp.MCPContainer` [pkg/mcp/mcp_container.go:14-21]() and executes them through `HandleTool` [pkg/mcp/mcp_container.go:38-60](). Handlers check user feature restrictions such as `core.USER_FEATURE_RESTRICTION_TYPE_MCP_ACCESS` [pkg/core/user_feature_restriction.go:112]().

Title: "MCPRequestLifecycle"
```mermaid
graph TD
    CallToolHandler["api.CallToolHandler"] --> HandleTool["mcp.MCPContainer.HandleTool"]
    HandleTool --> MCPToolHandlerHandle["mcp.MCPToolHandler.Handle"]
    MCPToolHandlerHandle --> TransactionService["services.TransactionService"]
    MCPToolHandlerHandle --> AccountService["services.AccountService"]
    MCPToolHandlerHandle --> CategoryService["services.CategoryService"]
    MCPToolHandlerHandle --> TagService["services.TagService"]
    MCPToolHandlerHandle --> UserService["services.UserService"]
```

Sources: [pkg/core/user_feature_restriction.go:112](), [pkg/mcp/mcp_container.go:14-83](), [cmd/webserver.go:69-74]()

---

## Health and System APIs

### Health Check

**Endpoint:** `GET /api/v1/health`
Handled by `HealthHandler` in `pkg/api/healths.go`. It provides a basic endpoint to verify server responsiveness and database connectivity.

### Error Handling & Responses

Error responses across system and utility APIs are uniformly structured using helper functions in `pkg/utils/api.go`. For instance, `utils.PrintJsonErrorResult` formats error payloads [pkg/utils/api.go:58-69](), `utils.GetDisplayErrorMessage` maps validation errors or internal error codes to displayable text [pkg/utils/api.go:16-29](), and global error categories are defined in `errs` [pkg/errs/global.go:9-33](). Uncaught panics are safely recovered via the `middlewares.Recovery` middleware [cmd/webserver.go:105]().

Sources: [cmd/webserver.go:105](), [pkg/utils/api.go:16-69](), [pkg/errs/global.go:9-33]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/transactions.go](pkg/api/transactions.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/errs/transaction.go](pkg/errs/transaction.go)
- [pkg/errs/transaction_picture.go](pkg/errs/transaction_picture.go)
- [pkg/models/transaction.go](pkg/models/transaction.go)
- [pkg/services/transactions.go](pkg/services/transactions.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)
- [pkg/utils/datetimes.go](pkg/utils/datetimes.go)
- [pkg/utils/datetimes_test.go](pkg/utils/datetimes_test.go)
- [src/locales/de.json](src/locales/de.json)
- [src/locales/en.json](src/locales/en.json)
- [src/locales/es.json](src/locales/es.json)
- [src/locales/it.json](src/locales/it.json)
- [src/locales/ja.json](src/locales/ja.json)
- [src/locales/pt_BR.json](src/locales/pt_BR.json)
- [src/locales/ru.json](src/locales/ru.json)
- [src/locales/uk.json](src/locales/uk.json)
- [src/locales/vi.json](src/locales/vi.json)
- [src/locales/zh_Hans.json](src/locales/zh_Hans.json)
- [src/locales/zh_Hant.json](src/locales/zh_Hant.json)
- [src/models/transaction.ts](src/models/transaction.ts)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the **ezBookkeeping** project that an onboarding engineer needs to know.

## Core Domain Concepts

### Transaction Types
The system categorizes every financial record into one of four internal database types. These types determine how balances are calculated across accounts in the `TransactionService`.

*   **Income (`TRANSACTION_DB_TYPE_INCOME`)**: Increases the balance of a single account [pkg/models/transaction.go:25-26]().
*   **Expense (`TRANSACTION_DB_TYPE_EXPENSE`)**: Decreases the balance of a single account [pkg/models/transaction.go:26-27]().
*   **Transfer (`TRANSACTION_DB_TYPE_TRANSFER_OUT` / `TRANSACTION_DB_TYPE_TRANSFER_IN`)**: A dual-entry record representing money moving from a source account to a destination account [pkg/models/transaction.go:62-64]().
*   **Modify Balance (`TRANSACTION_DB_TYPE_MODIFY_BALANCE`)**: A special transaction used to reconcile an account's balance to a specific value, creating an adjustment record [pkg/models/transaction.go:24-25]().

Sources: [pkg/models/transaction.go:24-64]()

### Account Categories and Balance Logic
Accounts are grouped into categories which dictate their mathematical sign in net worth calculations. The `TransactionService` uses these to calculate `totalInflows`, `totalOutflows`, and `accumulatedBalance` during statement generation [pkg/services/transactions.go:137-158]().

| Category | Behavior |
| :--- | :--- |
| **Asset** | Positive contribution to net worth; `MODIFY_BALANCE` increases inflow [pkg/services/transactions.go:167-169](). |
| **Liability** | Negative contribution to net worth; `MODIFY_BALANCE` increases outflow [pkg/services/transactions.go:170-172](). |

Sources: [pkg/services/transactions.go:107-190]()

## Technical Terms & Jargon

### Context (`core.Context` / `core.WebContext`)
A wrapper around the standard Go `context.Context` (or Gin's `*gin.Context`) that carries request-scoped metadata, specifically the `CurrentUid` (Authenticated User ID) and `ClientTimezone`. It is passed to almost all service methods to ensure data isolation [pkg/services/transactions.go:43-43](), [pkg/api/transactions.go:65-65]().

Sources: [pkg/services/transactions.go:43-51](), [pkg/api/transactions.go:65-114]()

### Service Container
A pattern used for Dependency Injection. Global variables like `datastore.Container`, `uuid.Container`, and `settings.Container` hold the initialized providers for database connections, ID generation, and configuration, which are then injected into services and APIs [pkg/services/transactions.go:31-40](), [pkg/api/transactions.go:44-62]().

Sources: [pkg/services/transactions.go:31-40](), [pkg/api/transactions.go:44-62]()

### Model Context Protocol (MCP)
A protocol implementation that allows AI models to interact with ezBookkeeping data. The system uses an `McpContainer` to manage these interactions. Handlers manage specific tool logic for AI agents, enabling them to query account balances or add transactions. The configuration for enabling MCP is found in `conf/ezbookkeeping.ini` under the `[mcp]` section.

Sources: [conf/ezbookkeeping.ini:40-41]()

### Insights Explorer
A frontend feature for advanced multi-dimensional analysis. It allows users to perform custom queries with pivot tables and charts. The `ExplorerStore` manages the state for these queries, and the `ExplorerPage` provides the primary interface. On the backend, it supports exporting these queries to files.

Sources: [src/locales/zh_Hans.json:151-152](), [src/locales/en.json:151-152](), [src/locales/es.json:151-152]()

### Localization (i18n) and Defaults
The system uses JSON-based locale files to define translations as well as region-specific defaults like `currency`, `firstDayOfWeek`, and `dateDisplayType` [src/locales/zh_Hans.json:32-45]().

| Locale | Default Currency | First Day of Week | Date Format |
| :--- | :--- | :--- | :--- |
| **zh_Hans** | CNY [src/locales/zh_Hans.json:32-32]() | Monday [src/locales/zh_Hans.json:33-33]() | YearMonthDay [src/locales/zh_Hans.json:37-37]() |
| **en** | USD [src/locales/en.json:32-32]() | Sunday [src/locales/en.json:33-33]() | MonthDayYear [src/locales/en.json:37-37]() |
| **es** | EUR [src/locales/es.json:32-32]() | Monday [src/locales/es.json:33-33]() | DayMonthYear [src/locales/es.json:37-37]() |
| **ru** | RUB [src/locales/ru.json:32-32]() | Monday [src/locales/ru.json:33-33]() | DayMonthYear [src/locales/ru.json:37-37]() |
| **vi** | VND [src/locales/vi.json:32-32]() | Monday [src/locales/vi.json:33-33]() | DayMonthYear [src/locales/vi.json:37-37]() |
| **de** | EUR [src/locales/de.json:32-32]() | Monday [src/locales/de.json:33-33]() | DayMonthYear [src/locales/de.json:37-37]() |
| **ja** | JPY [src/locales/ja.json:32-32]() | Sunday [src/locales/ja.json:33-33]() | YearMonthDay [src/locales/ja.json:37-37]() |
| **uk** | UAH [src/locales/uk.json:32-32]() | Monday [src/locales/uk.json:33-33]() | DayMonthYear [src/locales/uk.json:37-37]() |
| **zh_Hant** | TWD [src/locales/zh_Hant.json:32-32]() | Sunday [src/locales/zh_Hant.json:33-33]() | YearMonthDay [src/locales/zh_Hant.json:37-37]() |

Sources: [src/locales/zh_Hans.json:32-45](), [src/locales/en.json:32-45](), [src/locales/es.json:32-45](), [src/locales/ru.json:32-45](), [src/locales/vi.json:32-45](), [src/locales/de.json:32-45](), [src/locales/ja.json:32-45](), [src/locales/uk.json:32-45](), [src/locales/zh_Hant.json:32-45]()

## Data Flow: Natural Language to Code Entities

### Transaction List Page Type Selection
This diagram illustrates how a user's selection of a transaction list page type in the UI maps to internal enums and influences the displayed content.

Diagram: Transaction List Page Type Selection Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserSelectPageType["User selects a transaction list view type"]
    end

    subgraph CodeEntitySpace
        DesktopListPage["src/views/desktop/transactions/ListPage.vue"]
        MobileListPage["src/views/mobile/transactions/ListPage.vue"]
        TransactionListPageTypeEnum["src/models/transaction.ts::TransactionListPageType"]
        QueryPageTypeVar["queryPageType"]
        PageTypeVar["pageType"]
        ActiveTabVar["activeTab"]
        CalendarComponent["TransactionCalendar"]
    end

    UserSelectPageType --> DesktopListPage
    UserSelectPageType --> MobileListPage

    DesktopListPage --> QueryPageTypeVar
    MobileListPage --> PageTypeVar

    QueryPageTypeVar --> TransactionListPageTypeEnum
    PageTypeVar --> TransactionListPageTypeEnum

    TransactionListPageTypeEnum --> ActiveTabVar
    TransactionListPageTypeEnum --> CalendarComponent

    DesktopListPage --> ActiveTabVar
    MobileListPage --> CalendarComponent
```
Sources: [src/models/transaction.ts:1-10]()

### Transaction Edit Page Type and Mode
This diagram shows how the context of editing a transaction is managed through `TransactionEditScopeType` and `TransactionEditPageMode` enums, affecting UI elements and available actions.

Diagram: Transaction Edit Page Type and Mode Logic
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserAction["User wants to add, edit, or view a transaction/template"]
    end

    subgraph CodeEntitySpace
        DesktopEditDialog["src/views/desktop/transactions/list/dialogs/EditDialog.vue"]
        MobileEditPage["src/views/mobile/transactions/EditPage.vue"]
        TransactionEditScopeTypeEnum["src/models/transaction.ts::TransactionEditScopeType"]
        TransactionEditPageModeEnum["src/models/transaction.ts::TransactionEditPageMode"]
        ModeVar["mode prop"]
        TypeVar["type prop"]
        PageTypeAndModeVar["pageTypeAndMode computed"]
        SaveButton["Save Button"]
        EditButton["Edit Button"]
        TransactionTypeTabs["Transaction Type Tabs"]
    end

    UserAction --> DesktopEditDialog
    UserAction --> MobileEditPage

    DesktopEditDialog --> ModeVar
    DesktopEditDialog --> TypeVar
    MobileEditPage --> PageTypeAndModeVar

    ModeVar --> TransactionEditPageModeEnum
    TypeVar --> TransactionEditScopeTypeEnum
    PageTypeAndModeVar --> TransactionEditScopeTypeEnum
    PageTypeAndModeVar --> TransactionEditPageModeEnum

    TransactionEditPageModeEnum --> SaveButton
    TransactionEditPageModeEnum --> EditButton
    TransactionEditScopeTypeEnum --> TransactionTypeTabs
    TransactionEditPageModeEnum --> TransactionTypeTabs

    DesktopEditDialog --> SaveButton
    DesktopEditDialog --> EditButton
    DesktopEditDialog --> TransactionTypeTabs
    MobileEditPage --> SaveButton
    MobileEditPage --> TransactionTypeTabs
```
Sources: [src/models/transaction.ts:1-10]()

### Transaction Retrieval and Filtering Logic
This diagram bridges the user's intent to view filtered transactions with the specific backend services and API handlers.

Diagram: Transaction List Query Logic
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserView["User filters transactions by account and date"]
    end

    subgraph CodeEntitySpace
        ApiHandler["pkg/api/transactions.go:TransactionListHandler"]
        Service["pkg/services/transactions.go:TransactionService.GetTransactionsByMaxTime"]
        Models["pkg/models/transaction.go:TransactionListByMaxTimeRequest"]
        DBFunc["pkg/services/transactions.go:UserDataDB"]
    end

    UserView --> ApiHandler
    ApiHandler --> Models
    ApiHandler --> Service
    Service --> DBFunc
```
Sources: [pkg/api/transactions.go:117-181](), [pkg/services/transactions.go:58-72](), [pkg/services/transactions.go:48-48]()

### Transaction Count Calculation
This diagram illustrates the association between the user requesting a summary and the underlying service methods.

Diagram: Transaction Count Logic Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserCount["User checks total number of transactions"]
    end

    subgraph CodeEntitySpace
        ApiHandler["pkg/api/transactions.go:TransactionCountHandler"]
        Service["pkg/services/transactions.go:TransactionService.GetTotalTransactionCountByUid"]
        CountReq["pkg/models/transaction.go:TransactionCountRequest"]
        CountFunc["pkg/services/transactions.go:GetTotalTransactionCountByUid"]
        DB["UserDataDB"]
    end

    UserCount --> ApiHandler
    ApiHandler --> CountReq
    ApiHandler --> CountFunc
    CountFunc --> DB
```
Sources: [pkg/api/transactions.go:65-114](), [pkg/services/transactions.go:43-51]()

## Key File Pointers

| Term | File Path | Description |
| :--- | :--- | :--- |
| **Transaction Model** | [pkg/models/transaction.go]() | Defines the DB schema, JSON structure, and request/response models for transactions [pkg/models/transaction.go:1-100](). |
| **Transaction Service** | [pkg/services/transactions.go]() | Contains business logic for balance accumulation, paging, and complex filtering [pkg/services/transactions.go:24-103](). |
| **API Handlers** | [pkg/api/transactions.go]() | Manages HTTP requests, parameter parsing (e.g., timezone, UID), and response formatting [pkg/api/transactions.go:31-114](). |
| **System Settings** | `pkg/settings/setting.go` | Defines configuration constants for DB, LLM providers, and core application settings. |
| **Web Server** | `cmd/webserver.go` | Entry point for the Gin-based web server and route registration. |
| **Frontend Deps** | `package.json` | Lists core frontend libraries including Vue 3, Pinia, Vuetify, and Framework7. |
| **DateTime Helpers** | `pkg/utils/datetimes.go` | Provides utilities for date and time manipulation, including timezone handling and calendar type conversions [pkg/utils/datetimes.go:1-159](). |
| **Localization Helpers** | `src/locales/en.json` | Contains functions and types for internationalization, currency formatting, and locale-specific settings. |

Sources: [pkg/models/transaction.go:1-100](), [pkg/services/transactions.go:1-103](), [pkg/api/transactions.go:1-181](), [pkg/utils/datetimes.go:1-159](), [src/locales/en.json:1-162]()