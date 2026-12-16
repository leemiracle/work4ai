<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deploy/api/Dockerfile](.deploy/api/Dockerfile)
- [.deploy/db/init-user-db.sh](.deploy/db/init-user-db.sh)
- [.deploy/mcp-auth/Dockerfile](.deploy/mcp-auth/Dockerfile)
- [.deploy/mcp/Dockerfile](.deploy/mcp/Dockerfile)
- [.deploy/webapp/Dockerfile](.deploy/webapp/Dockerfile)
- [.editorconfig](.editorconfig)
- [.prettierrc](.prettierrc)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [angular.json](angular.json)
- [apps/agent/package.json](apps/agent/package.json)
- [apps/api/package.json](apps/api/package.json)
- [apps/desktop-timer/package.json](apps/desktop-timer/package.json)
- [apps/desktop-timer/src/package.json](apps/desktop-timer/src/package.json)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src/package.json](apps/desktop/src/package.json)
- [apps/gauzy/package.json](apps/gauzy/package.json)
- [apps/server-api/package.json](apps/server-api/package.json)
- [apps/server-api/src/package.json](apps/server-api/src/package.json)
- [apps/server/package.json](apps/server/package.json)
- [apps/server/src/package.json](apps/server/src/package.json)
- [docker-compose.build.yml](docker-compose.build.yml)
- [docker-compose.demo.yml](docker-compose.demo.yml)
- [docker-compose.infra.yml](docker-compose.infra.yml)
- [docker-compose.yml](docker-compose.yml)
- [gauzy.code-workspace](gauzy.code-workspace)
- [lerna.json](lerna.json)
- [nx.json](nx.json)
- [package.json](package.json)
- [package.workspaces.json](package.workspaces.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/desktop-ui-lib/package.json](packages/desktop-ui-lib/package.json)
- [packages/desktop-window/package.json](packages/desktop-window/package.json)
- [packages/ui-core/package.json](packages/ui-core/package.json)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document provides an introduction to the Ever Gauzy Platform, an open-source Business Management Platform covering Enterprise Resource Planning (ERP), Customer Relationship Management (CRM), Human Resource Management (HRM), Applicant Tracking System (ATS), and Project Management (PM) capabilities. This overview explains the platform's purpose, monorepo structure, architectural approach, and deployment options.

For detailed information about specific subsystems, see:
- Architecture details: [Architecture Overview](#1.1)
- Technology stack specifics: [Technology Stack](#1.2)
- Application deployment: [Applications and Deployment Targets](#1.3)

**Sources:** [README.md:1-30](), [package.json:1-10]()

---

## Platform Purpose

Ever Gauzy is a comprehensive business management platform designed for collaborative, on-demand, and sharing economies. It provides a headless API-first architecture with multiple client applications (web, desktop, mobile) that enable organizations to manage:

- Employee time tracking with activity monitoring and screenshots
- Project and task management
- Customer relationships and sales pipelines
- Financial operations including invoicing, accounting, and expenses
- Human resources including recruitment (ATS), onboarding, and time-off management
- Organization hierarchies with multi-tenant isolation

The platform is designed as a monorepo containing both backend services (NestJS) and frontend applications (Angular), with shared TypeScript contracts ensuring type safety across the entire stack.

**Sources:** [README.md:18-82](), [package.json:1-4]()

---

## Monorepo Structure

The Ever Gauzy codebase is organized as a monorepo managed by **Nx** and **Lerna**. This structure enables code sharing between applications while maintaining clear separation of concerns.

### Directory Organization

```mermaid
graph TB
    Root["ever-gauzy/"]
    
    subgraph "Applications"
        Apps["apps/"]
        API["apps/api<br/>(NestJS Backend)"]
        Gauzy["apps/gauzy<br/>(Angular Web UI)"]
        Desktop["apps/desktop<br/>(Electron Full App)"]
        DesktopTimer["apps/desktop-timer<br/>(Electron Timer)"]
        Server["apps/server<br/>(Electron Server)"]
        ServerAPI["apps/server-api<br/>(Electron API Server)"]
        Agent["apps/agent<br/>(Worker Process)"]
    end
    
    subgraph "Shared Packages"
        Packages["packages/"]
        Contracts["packages/contracts<br/>(TypeScript interfaces)"]
        Core["packages/core<br/>(Backend business logic)"]
        UICore["packages/ui-core<br/>(Angular components)"]
        Config["packages/config<br/>(Configuration)"]
        Auth["packages/auth<br/>(Authentication)"]
        DesktopLibs["packages/desktop-libs<br/>(Electron services)"]
        DesktopUI["packages/desktop-ui-lib<br/>(Desktop Angular UI)"]
        Plugins["packages/plugins/*<br/>(Integration plugins)"]
    end
    
    Root --> Apps
    Root --> Packages
    
    Apps --> API
    Apps --> Gauzy
    Apps --> Desktop
    Apps --> DesktopTimer
    Apps --> Server
    Apps --> ServerAPI
    Apps --> Agent
    
    Packages --> Contracts
    Packages --> Core
    Packages --> UICore
    Packages --> Config
    Packages --> Auth
    Packages --> DesktopLibs
    Packages --> DesktopUI
    Packages --> Plugins
    
    API -.depends on.-> Core
    API -.depends on.-> Contracts
    Gauzy -.depends on.-> UICore
    Gauzy -.depends on.-> Contracts
    Desktop -.depends on.-> DesktopLibs
    Desktop -.depends on.-> DesktopUI
    Core -.depends on.-> Contracts
    UICore -.depends on.-> Contracts
```

The monorepo contains two primary directories:

- **`apps/`** - Deployable applications (7 applications)
- **`packages/`** - Shared libraries and packages (30+ packages)

**Sources:** [package.json:1-10](), [tsconfig.json:1-80](), [README.md:170-186]()

### Package Dependencies

Package dependency resolution is configured in `tsconfig.json` using TypeScript path mappings. For example:

- `@gauzy/contracts` → `./packages/contracts/src/index.ts`
- `@gauzy/core` → `./packages/core/src/index.ts`
- `@gauzy/ui-core` → `./packages/ui-core/src/index.ts`

All applications and packages use these shared paths to import dependencies, ensuring type safety and code reuse.

**Sources:** [tsconfig.json:6-80](), [package.json:21-330]()

---

## High-Level Architecture

Ever Gauzy implements a **client-server architecture** with multiple client types connecting to a centralized NestJS API backend.

```mermaid
graph TB
    subgraph "Client Layer"
        WebBrowser["Web Browser<br/>Angular SPA<br/>(apps/gauzy)"]
        DesktopApp["Desktop Full App<br/>Electron + Angular<br/>(apps/desktop)"]
        DesktopTimerApp["Desktop Timer<br/>Electron + Angular<br/>(apps/desktop-timer)"]
        DesktopServerApp["Desktop Server<br/>Electron + NestJS<br/>(apps/server)"]
    end
    
    subgraph "API Layer"
        APIApp["API Application<br/>apps/api/src/main.ts<br/>NestJS Bootstrap"]
        AppModule["AppModule<br/>apps/api/src/app/app.module.ts"]
    end
    
    subgraph "Business Logic"
        CorePackage["@gauzy/core<br/>packages/core/src/index.ts<br/>Services, Entities, Modules"]
        PluginsPackage["@gauzy/plugin-*<br/>packages/plugins/*/src/index.ts<br/>Integration Plugins"]
    end
    
    subgraph "Shared Layer"
        ContractsPackage["@gauzy/contracts<br/>packages/contracts/src/index.ts<br/>TypeScript Interfaces"]
    end
    
    subgraph "Infrastructure"
        PostgreSQL["PostgreSQL<br/>(Primary DB)"]
        Redis["Redis<br/>(Cache & Queue)"]
        OpenSearch["OpenSearch<br/>(Search Engine)"]
        MinIO["MinIO<br/>(S3 Storage)"]
    end
    
    WebBrowser --> APIApp
    DesktopApp --> APIApp
    DesktopTimerApp --> APIApp
    DesktopServerApp --> APIApp
    
    APIApp --> AppModule
    AppModule --> CorePackage
    AppModule --> PluginsPackage
    
    CorePackage --> ContractsPackage
    PluginsPackage --> ContractsPackage
    WebBrowser -.uses.-> ContractsPackage
    DesktopApp -.uses.-> ContractsPackage
    
    CorePackage --> PostgreSQL
    CorePackage --> Redis
    CorePackage --> OpenSearch
    CorePackage --> MinIO
```

### Architecture Layers

**Client Applications:**
- `apps/gauzy` - Angular web application served by Nginx in production
- `apps/desktop` - Electron application with embedded Angular UI and optional local API
- `apps/desktop-timer` - Lightweight Electron timer for time tracking
- `apps/server` - Electron-based server that hosts API and serves web UI

**API Layer:**
- `apps/api/src/main.ts` - NestJS application bootstrap
- `apps/api/src/app/app.module.ts` - Root module importing all feature modules

**Business Logic:**
- `@gauzy/core` (`packages/core/`) - Contains NestJS services, TypeORM/MikroORM entities, controllers
- `@gauzy/plugin-*` (`packages/plugins/`) - Pluggable integrations (GitHub, Upwork, Hubstaff, AI, etc.)

**Shared Contracts:**
- `@gauzy/contracts` (`packages/contracts/src/index.ts`) - TypeScript interfaces shared between frontend and backend

**Sources:** [apps/api/src/main.ts](), [apps/api/src/app/app.module.ts](), [packages/core/package.json:1-10](), [packages/contracts/package.json:1-10](), [README.md:170-186]()

---

## Technology Stack

The platform uses a modern TypeScript-based technology stack:

```mermaid
graph LR
    subgraph "Frontend Technologies"
        Angular["Angular 21.x<br/>@angular/core"]
        RxJS["RxJS 7.x<br/>rxjs"]
        Nebular["Nebular UI<br/>@nebular/theme"]
        NgSelect["@ng-select/ng-select"]
    end
    
    subgraph "Backend Technologies"
        NestJS["NestJS 11.x<br/>@nestjs/core"]
        TypeORM["TypeORM 0.3.x<br/>typeorm"]
        MikroORM["MikroORM 6.x<br/>@mikro-orm/core"]
        Knex["Knex 3.x<br/>knex"]
    end
    
    subgraph "Desktop Technologies"
        Electron["Electron 38.x<br/>electron"]
        ElectronRemote["@electron/remote"]
        ElectronStore["electron-store"]
    end
    
    subgraph "Build Tools"
        Nx["Nx Monorepo<br/>nx"]
        Lerna["Lerna<br/>lerna"]
        Webpack["Webpack 5.x<br/>webpack"]
        TypeScript["TypeScript 5.x<br/>typescript"]
    end
    
    subgraph "Databases"
        PostgreSQLDB["PostgreSQL 16.x<br/>(Production)"]
        SQLite["SQLite<br/>better-sqlite3<br/>(Development)"]
        RedisDB["Redis 4.x<br/>redis"]
    end
    
    Angular --> RxJS
    NestJS --> TypeORM
    NestJS --> MikroORM
    TypeORM --> PostgreSQLDB
    TypeORM --> SQLite
    MikroORM --> PostgreSQLDB
    Electron --> ElectronRemote
```

### Core Dependencies

**Frontend Stack:**
- `@angular/core@21.0.7` - Angular framework
- `@angular/router@21.0.7` - Routing
- `@angular/forms@21.0.7` - Form handling
- `@nebular/theme@17.0.0` - UI component library
- `rxjs@7.8.2` - Reactive programming

**Backend Stack:**
- `@nestjs/core@11.1.14` - NestJS framework
- `@nestjs/typeorm@11.0.0` - TypeORM integration
- `typeorm@0.3.28` - Primary ORM
- `@mikro-orm/core@6.6.7` - Alternative ORM
- `knex@3.1.0` - Query builder

**Desktop Stack:**
- `electron@38.1.2` - Desktop application framework
- `@electron/remote@2.0.8` - IPC communication
- `electron-store@8.1.0` - Configuration storage
- `electron-updater@6.1.7` - Auto-update functionality

**Build Tools:**
- `nx` - Monorepo build orchestration
- `lerna` - Package management
- `typescript@5.9.3` - Type system
- `webpack@5.104.1` - Module bundler

**Sources:** [package.json:21-330](), [packages/core/package.json:35-189](), [apps/gauzy/package.json:25-160](), [apps/desktop/package.json:37-89]()

---

## Application Variants

Ever Gauzy provides multiple deployment targets for different use cases:

### Web Application (`apps/gauzy`)

The Angular web application served via Nginx in production.

- **Entry Point:** `apps/gauzy/src/main.ts`
- **Module:** `apps/gauzy/src/app/app.module.ts`
- **Package:** `@gauzy/ui`
- **Build Output:** `dist/apps/gauzy/`
- **Docker Image:** `ghcr.io/ever-co/gauzy-webapp`

**Deployment:**
- Development: `yarn start:gauzy` (serves on `http://localhost:4200`)
- Production: Nginx serving static files with runtime environment injection

**Sources:** [apps/gauzy/package.json:1-10](), [.deploy/webapp/Dockerfile:1-280](), [package.json:40-42]()

### API Server (`apps/api`)

The NestJS backend API providing RESTful and GraphQL endpoints.

- **Entry Point:** `apps/api/src/main.ts`
- **Module:** `apps/api/src/app/app.module.ts`
- **Package:** `@gauzy/api`
- **Build Output:** `dist/apps/api/`
- **Docker Image:** `ghcr.io/ever-co/gauzy-api`

**Deployment:**
- Development: `yarn start:api` (serves on `http://localhost:3000`)
- Production: Node.js process with PM2 or Docker container

**Sources:** [apps/api/package.json:1-10](), [.deploy/api/Dockerfile:1-450](), [package.json:43-46]()

### Desktop Full Application (`apps/desktop`)

Electron application with embedded Angular UI and optional local NestJS API.

- **Entry Point:** `apps/desktop/src/index.ts`
- **Package Source:** `apps/desktop/src/package.json`
- **Product Name:** `gauzy-desktop`
- **Build Output:** `dist/apps/desktop-packages/`

**Features:**
- Can run completely offline with SQLite
- Can connect to remote API server
- Full Gauzy UI capabilities
- Time tracking with screenshots

**Sources:** [apps/desktop/package.json:1-102](), [apps/desktop/src/package.json:1-255](), [package.json:119-145]()

### Desktop Timer (`apps/desktop-timer`)

Lightweight Electron application focused on time tracking.

- **Entry Point:** `apps/desktop-timer/src/index.ts`
- **Package Source:** `apps/desktop-timer/src/package.json`
- **Product Name:** `gauzy-desktop-timer`
- **Build Output:** `dist/apps/desktop-timer-packages/`

**Features:**
- Minimal UI for time tracking
- Screenshot capture and activity monitoring
- Must connect to API server (no embedded API)
- Lower resource footprint

**Sources:** [apps/desktop-timer/package.json:1-102](), [apps/desktop-timer/src/package.json:1-192](), [package.json:275-307]()

### Desktop Server (`apps/server`)

Electron application that hosts the API and serves the web UI.

- **Entry Point:** `apps/server/src/index.ts`
- **Package Source:** `apps/server/src/package.json`
- **Product Name:** `gauzy-server`
- **Build Output:** `dist/apps/desktop-packages/`

**Features:**
- Embedded NestJS API
- Embedded SQLite or connects to PostgreSQL
- Serves web UI on local network
- Multiple clients can connect

**Sources:** [apps/server/package.json:1-89](), [apps/server/src/package.json:1-255](), [package.json:321-335]()

### Server API (`apps/server-api`)

Electron application that hosts only the API (no UI).

- **Entry Point:** `apps/server-api/src/index.ts`
- **Package Source:** `apps/server-api/src/package.json`
- **Product Name:** `gauzy-api-server`

**Sources:** [apps/server-api/package.json:1-89](), [apps/server-api/src/package.json:1-255]()

---

## Docker Deployment

The platform supports Docker-based deployment with multiple configuration options:

### Docker Compose Configurations

**Demo Configuration (`docker-compose.demo.yml`):**
- Minimal setup with PostgreSQL
- Uses pre-built images from GitHub Container Registry
- Suitable for quick evaluation

**Production Configuration (`docker-compose.yml`):**
- Full infrastructure stack (PostgreSQL, Redis, OpenSearch, MinIO, Cube, Zipkin)
- Uses pre-built images
- Includes health checks and dependency management
- Includes infrastructure services via `docker-compose.infra.yml`

**Build Configuration (`docker-compose.build.yml`):**
- Builds images from source
- Useful for development/customization
- Longer build time

**Services:**
- `api` - NestJS backend API (`ghcr.io/ever-co/gauzy-api:latest`)
- `webapp` - Angular frontend (`ghcr.io/ever-co/gauzy-webapp:latest`)
- `db` - PostgreSQL 17
- `redis` - Redis cache
- `opensearch` - OpenSearch search engine
- `minio` - S3-compatible storage
- `cube` - Analytics/BI layer
- `zipkin` - Distributed tracing

**Sources:** [docker-compose.yml:1-95](), [docker-compose.demo.yml:1-80](), [README.md:193-237]()

---

## Configuration Management

The platform uses a multi-stage configuration system:

### Environment Variables

Configuration is managed through `.env` files:
- `.env.local` - Local development defaults
- `.env.compose` - Docker Compose production
- `.env.demo.compose` - Docker Compose demo
- `.env.docker` - Docker build arguments

**Key Configuration Files:**
- `.scripts/configure.ts` - Generates TypeScript environment files
- `packages/config/src/lib/environment.ts` - Backend configuration
- `packages/ui-config/src/lib/environment.ts` - Frontend configuration

### Build-time Configuration

The `.scripts/configure.ts` script validates and transforms `.env` files into TypeScript:

```
.env.local → packages/config/src/lib/environment.prod.ts
          → packages/ui-config/src/lib/environment.ts
```

### Runtime Configuration

Docker containers use `envsubst` in entrypoint scripts to inject runtime variables:

- Backend: `entrypoint.prod.sh` replaces tokens in compiled JavaScript
- Frontend: `entrypoint.prod.sh` replaces tokens in Nginx-served files

**Sources:** [.scripts/configure.ts](), [package.json:28-35](), [README.md:245-263]()

---

## Build System

The monorepo uses **Nx** for build orchestration with caching and task dependencies.

### Build Commands

**Development Builds:**
```bash
yarn build                          # Build all apps (development)
yarn build:gauzy                    # Build web UI only
yarn build:api                      # Build API only
```

**Production Builds:**
```bash
yarn build:prod                     # Build all apps (production)
yarn build:gauzy:prod              # Build web UI (optimized)
yarn build:api:prod                # Build API (optimized)
```

**Docker Builds:**
```bash
yarn build:gauzy:prod:docker       # Build with Docker-specific settings
yarn build:api:prod:docker         # Build API for Docker
```

### Nx Configuration

Build caching and task dependencies are defined in `nx.json`:

- **Input tracking:** Monitors file changes to determine what needs rebuilding
- **Output caching:** Stores build artifacts for reuse
- **Task orchestration:** Manages build order based on dependencies

**Sources:** [package.json:68-88](), [nx.json:1-200](), [README.md:191-218]()

---

## CI/CD Pipeline

The platform uses GitHub Actions for continuous integration and deployment:

### Workflows

**Desktop Application Builds:**
- `desktop-timer-app-stage.yml` - Builds timer for 5 platforms (Linux x64/ARM64, macOS, Windows x64/ARM64)
- `desktop-app-stage.yml` - Builds full desktop app for 5 platforms
- `server-app-stage.yml` - Builds server app for 5 platforms
- `server-api-app-stage.yml` - Builds API server for 5 platforms

**Output Artifacts:**
- AppImage (Linux)
- DMG (macOS)
- EXE installer (Windows)
- Snap package (Linux)
- Deb package (Linux)

**Docker Image Builds:**
- Published to GitHub Container Registry (`ghcr.io/ever-co/`)
- Tagged with Git branch/tag

**Sources:** [README.md:225-237](), [.deploy/api/Dockerfile:322-325](), [.deploy/webapp/Dockerfile:208-211]()

---

## Summary

Ever Gauzy is a comprehensive TypeScript-based business management platform built as a monorepo with:

- **7 applications** in `apps/` (web, desktop, server variants)
- **30+ shared packages** in `packages/` (contracts, core, UI libraries)
- **Multi-tenant architecture** with PostgreSQL, Redis, OpenSearch, MinIO
- **Multiple deployment options** (web, desktop, Docker, Kubernetes)
- **Plugin system** for integrations (GitHub, Upwork, AI, etc.)

The platform follows a **headless API-first** approach with `@gauzy/contracts` providing type-safe contracts between frontend and backend, enabling rapid development of new client applications while maintaining consistency.

**Sources:** [README.md:1-350](), [package.json:1-330](), [tsconfig.json:1-80]()

---

