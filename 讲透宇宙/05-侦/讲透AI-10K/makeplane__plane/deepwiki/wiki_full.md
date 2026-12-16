# Page: Introduction to Plane

# Introduction to Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/admin/package.json](apps/admin/package.json)
- [apps/live/package.json](apps/live/package.json)
- [apps/space/package.json](apps/space/package.json)
- [apps/web/package.json](apps/web/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Plane project management system, its core purpose, high-level architecture overview, and monorepo structure [README.md:1-28](). Plane is an open-source project management platform designed to track issues, run time-boxed cycles, and manage product roadmaps without administrative overhead [README.md:27]().

This is a parent page. For deep technical details on specific domains, refer to the child pages:
- For workspace organization and package relationships, see [Monorepo Architecture](#1.1).
- For details on the individual applications and services, see [Core Applications and Services](#1.2).
- For a complete breakdown of features like work items, cycles, and modules, see [Product Features](#1.3).

**Sources:** [README.md:1-28](), [package.json:1-6]()

---

## What is Plane

Plane is licensed under the AGPL-3.0 license [package.json:6]() and offers both cloud-hosted SaaS (`Plane Cloud`) and self-hosted deployments via Docker and Kubernetes [README.md:31-45](). It is built to support modern product teams by providing flexible tracking primitives, robust documentation spaces, and real-time collaboration tools [README.md:27-67]().

### Product Feature Summary

For a detailed walkthrough of all capabilities, see [Product Features](#1.3). The platform supports work items, time-boxed cycles, structured modules, custom filtered views, documentation pages, and analytics [README.md:48-67]().

```mermaid
graph LR
    User["User"] --> Features["PlaneFeatures"]
    Features --> WorkItems["WorkItems<br/>apps/web"]
    Features --> Cycles["Cycles<br/>apps/web"]
    Features --> Modules["Modules<br/>apps/web"]
    Features --> Views["Views<br/>apps/web"]
    Features --> Pages["Pages<br/>apps/web"]
    Features --> Analytics["Analytics<br/>apps/web"]
    
    WorkItems --> Editor["@plane/editor"]
    Pages --> Editor
    Editor --> LiveServer["live<br/>apps/live"]
```

**Sources:** [README.md:48-67](), [apps/live/package.json:1-38]()

---

## System Architecture Overview

Plane is organized as a monorepo containing multiple frontend applications, real-time collaboration servers, shared packages, and a Django backend API [CONTRIBUTING.md:49-51](). 

### Architecture to Code Entity Mapping

The following diagram bridges natural language system components to their concrete code entities and package paths across the repository:

```mermaid
graph TB
    subgraph "Frontend Apps"
        WebApp["WebClient<br/>apps/web"]
        AdminApp["AdminClient<br/>apps/admin"]
        SpaceApp["SpaceClient<br/>apps/space"]
    end
    
    subgraph "Shared Packages"
        EditorPkg["EditorPackage<br/>packages/editor"]
        ServicesPkg["ServicesPackage<br/>packages/services"]
        StatePkg["StatePackage<br/>packages/shared-state"]
    end
    
    subgraph "Backend Services"
        LiveSrv["LiveServer<br/>apps/live"]
        DjangoApi["DjangoApi<br/>apps/api"]
    end
    
    WebApp -->|uses| EditorPkg
    WebApp -->|uses| StatePkg
    WebApp -->|uses| ServicesPkg
    AdminApp -->|uses| ServicesPkg
    SpaceApp -->|uses| EditorPkg
    
    EditorPkg -->|WebSocket| LiveSrv
    ServicesPkg -->|AxiosClient| DjangoApi
```

**Sources:** [pnpm-workspace.yaml:1-5](), [apps/web/package.json:28-37](), [apps/live/package.json:33-42]()

---

## Monorepo Architecture

Plane uses a `pnpm` workspace-based monorepo configuration managed with `Turbo` task orchestration [package.json:9-12](), [pnpm-workspace.yaml:1-6](). Dependencies across packages and applications are unified using a centralized workspace catalog [pnpm-workspace.yaml:7-192]().

For detailed information on workspace organization, package interdependencies, and build pipelines, see [Monorepo Architecture](#1.1).

```mermaid
graph TB
    subgraph "Workspace Root"
        RootPackage["RootPackage<br/>package.json"]
        WorkspaceFile["WorkspaceConfig<br/>pnpm-workspace.yaml"]
    end
    
    subgraph "Applications [apps/*]"
        Web["web<br/>apps/web"]
        Admin["admin<br/>apps/admin"]
        Space["space<br/>apps/space"]
        Live["live<br/>apps/live"]
    end
    
    subgraph "Packages [packages/*]"
        Editor["editor<br/>packages/editor"]
        Services["services<br/>packages/services"]
        Types["types<br/>packages/types"]
    end
    
    RootPackage --> WorkspaceFile
    WorkspaceFile --> Web
    WorkspaceFile --> Admin
    WorkspaceFile --> Space
    WorkspaceFile --> Live
    WorkspaceFile --> Editor
    WorkspaceFile --> Services
    WorkspaceFile --> Types
```

**Sources:** [package.json:1-43](), [pnpm-workspace.yaml:1-6]()

---

## Core Applications and Services

Plane splits its runtime responsibilities into distinct applications and services: `web` (main user app), `admin` (instance management/God Mode), `space` (public guest views), `live` (real-time WebSocket collaboration), and `api` (Django backend) [CONTRIBUTING.md:51](), [apps/live/package.json:5](), [apps/web/package.json:2-11]().

For full details on port configurations, entry points, and service responsibilities, see [Core Applications and Services](#1.2).

**Sources:** [CONTRIBUTING.md:51](), [apps/live/package.json:2-5](), [apps/web/package.json:2-11]()

---

## Product Features

The Plane feature set is engineered to provide comprehensive lifecycle management for engineering and product teams. It includes hierarchical work items, sprint tracking via cycles, project partitioning via modules, custom saved views, rich text documentation pages, and intake workflows [README.md:48-67]().

For a complete breakdown of each product feature, component workflows, and data structures, see [Product Features](#1.3).

**Sources:** [README.md:48-67]()

---

# Page: Monorepo Architecture

# Monorepo Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/package.json](apps/admin/package.json)
- [apps/admin/react-router.config.ts](apps/admin/react-router.config.ts)
- [apps/live/package.json](apps/live/package.json)
- [apps/space/package.json](apps/space/package.json)
- [apps/space/react-router.config.ts](apps/space/react-router.config.ts)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/react-router.config.ts](apps/web/react-router.config.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [turbo.json](turbo.json)

</details>



This document describes the monorepo structure of the Plane codebase, including workspace organization, package management, dependency relationships, and build orchestration. Plane utilizes a modern TypeScript monorepo setup designed for high performance and strict type safety across multiple interconnected applications and shared libraries.

## Workspace Structure

Plane uses a **pnpm workspace monorepo** managed by pnpm version `11.10.0+sha512` [package.json:42](). The workspace configuration is defined in `pnpm-workspace.yaml` and organizes code into two primary directories while explicitly excluding non-Node.js systems:

- `apps/*` - Frontend applications and Node.js-based backend services [pnpm-workspace.yaml:2]().
- `packages/*` - Shared libraries, design systems, and utilities [pnpm-workspace.yaml:3]().
- `apps/api` and `apps/proxy` are explicitly excluded from the pnpm workspace as they are non-Node components [pnpm-workspace.yaml:4-5]().

```mermaid
graph TB
    subgraph "PlaneWorkspace["pnpm-workspace.yaml"]"
        subgraph "AppsDirectory["apps/*"]"
            webApp["web<br/>apps/web/package.json"]
            adminApp["admin<br/>apps/admin/package.json"]
            spaceApp["space<br/>apps/space/package.json"]
            liveApp["live<br/>apps/live/package.json"]
        end
        
        subgraph "PackagesDirectory["packages/*"]"
            editorPkg["@plane/editor"]
            propelPkg["@makeplane/propel"]
            typesPkg["@plane/types"]
            utilsPkg["@plane/utils"]
            servicesPkg["@plane/services"]
        end
    end
    
    subgraph "ExcludedServices["Non-Workspace Apps"]"
        djangoApi["api<br/>apps/api"]
        proxySvc["proxy<br/>apps/proxy"]
    end

    webApp -.-> djangoApi
    adminApp -.-> djangoApi
    liveApp -.-> djangoApi
```
**Sources:** [pnpm-workspace.yaml:1-6](), [package.json:42]()

## Applications Layer

The monorepo contains four primary Node.js applications. Three are frontend applications built with React Router 7 and Vite, while one is a specialized real-time server (`apps/live`) [apps/live/package.json:1-10]().

| Application | Port | Technology | Purpose | Package Path |
|------------|------|------------|---------|--------------|
| **web** | 3000 | React Router 7 + Vite | Primary project management interface | [apps/web/package.json:1-86]() |
| **admin** | 3001 | React Router 7 + Vite | Instance administration and setup | [apps/admin/package.json:1-61]() |
| **space** | 3002 | React Router 7 + Vite | Public-facing guest and viewer interface | [apps/space/package.json:1-66]() |
| **live** | 3040 | Express + Hocuspocus | Real-time collaboration WebSocket server | [apps/live/package.json:1-84]() |

Each application implements a standard set of scripts for the development lifecycle:
- `dev`: Starts the development server (e.g., `react-router dev --port 3000` for web [apps/web/package.json:8](), or `tsdown --watch` for live [apps/live/package.json:17]()).
- `build`: Generates production-ready assets using `react-router build` or `tsdown` [apps/web/package.json:9](), [apps/live/package.json:16]().
- `check:*`: Runs quality gates including `oxlint` for linting and `tsc` for type checking [apps/web/package.json:13-14](), [apps/live/package.json:22-24]().

**Sources:** [apps/web/package.json:7-18](), [apps/admin/package.json:8-19](), [apps/space/package.json:7-18](), [apps/live/package.json:15-28]()

## Shared Packages Layer

Plane's architecture relies on a tiered system of shared packages. These packages provide a unified foundation for all applications, ensuring consistency in design, logic, and data structures.

### Dependency Hierarchy

The packages are organized into layers where lower layers provide primitives for higher layers:

1.  **Configuration Layer**: `@plane/typescript-config` and `@plane/tailwind-config` provide shared build and styling rules [apps/web/package.json:72-73]().
2.  **Domain Layer**: `@plane/types` and `@plane/constants` define the core data models and enums used across the system [apps/web/package.json:30](), [apps/web/package.json:36]().
3.  **Logic Layer**: `@plane/utils`, `@plane/hooks`, and `@plane/services` provide shared business logic and API communication [apps/web/package.json:32-34](), [apps/web/package.json:37]().
4.  **UI Layer**:
    *   `@makeplane/propel`: Base component library [apps/web/package.json:28]().
    *   `@plane/blocks`: Complex internal components built on top of Propel [apps/web/package.json:29]().
    *   `@plane/editor`: Rich text editor powered by Tiptap and Yjs [apps/web/package.json:31]().

```mermaid
graph TD
    subgraph "UILayer["Frontend Applications"]"
        webAppNode["web<br/>apps/web/package.json"]
        spaceAppNode["space<br/>apps/space/package.json"]
    end

    subgraph "SharedPackages["packages/ Directory"]"
        editorPkgNode["@plane/editor<br/>packages/editor"]
        blocksPkgNode["@plane/blocks<br/>packages/blocks"]
        propelPkgNode["@makeplane/propel<br/>external catalog or package"]
        servicesPkgNode["@plane/services<br/>packages/services"]
        typesPkgNode["@plane/types<br/>packages/types"]
    end

    webAppNode --> editorPkgNode
    webAppNode --> blocksPkgNode
    webAppNode --> servicesPkgNode
    spaceAppNode --> blocksPkgNode
    editorPkgNode --> typesPkgNode
    servicesPkgNode --> typesPkgNode
    blocksPkgNode --> propelPkgNode
```
**Sources:** [apps/web/package.json:28-37](), [apps/space/package.json:25-31]()

## Dependency Management

Plane utilizes **pnpm Catalogs** and **Overrides** to ensure version consistency across the entire monorepo.

### Version Catalogs
Common dependencies are centralized in `pnpm-workspace.yaml`. Packages reference these using the `catalog:` specifier [pnpm-workspace.yaml:7-193](). Key runtime versions include:
- **React**: `19.2.8` [pnpm-workspace.yaml:146]()
- **Vite**: `8.2.4` [pnpm-workspace.yaml:183]()
- **TypeScript**: `5.8.3` [pnpm-workspace.yaml:177]()
- **MobX**: `6.12.0` [pnpm-workspace.yaml:134]()

### Dependency Overrides
The root `pnpm-workspace.yaml` contains an explicit `overrides` block to force single instances of core libraries across the graph (such as React 19) to prevent invalid hook calls [pnpm-workspace.yaml:194-204]().

### Workspace Protocol
Internal packages reference each other using the `workspace:*` protocol [apps/web/package.json:29-37](). This ensures that pnpm links local source code during development.

**Sources:** [pnpm-workspace.yaml:7-204](), [apps/web/package.json:28-37]()

## Build and Task Orchestration

The monorepo uses **Turborepo** (Turbo) managed via `turbo.json` to handle dependency-aware task execution and caching [turbo.json:1-36]().

### Task Pipeline
The build pipeline is defined with specific upstream dependencies:
- `build`: Depends on the `build` task of all upstream packages (`^build`) [turbo.json:38-42]().
- `check:types`: Depends on upstream builds to ensure type declarations exist [turbo.json:58-62]().
- `dev`: Persistent task runner supporting concurrent app development [turbo.json:66-70]().

```mermaid
graph LR
    subgraph "TurboOrchestration["turbo.json Tasks"]"
        buildTask["build<br/>dependsOn: ^build"]
        typeCheck["check:types<br/>dependsOn: ^build"]
        devTask["dev<br/>persistent: true"]
    end

    subgraph "BuildOutputs["Output Artifacts"]"
        distOutput["dist/**<br/>build/**<br/>.react-router/**"]
    end

    buildTask --> distOutput
    typeCheck --> buildTask
```
**Sources:** [turbo.json:37-92](), [package.json:8-22]()

### Build Tools & Quality Control
- **tsdown**: Used for building Node/Express packages like `@plane/live` or shared backend helpers [apps/live/package.json:16]().
- **React Router 7 / Vite**: Used for building and serving frontend SPA/SSR applications [apps/web/package.json:8-9]().
- **oxlint / oxfmt**: Rust-based linters and formatters enforced via `lint-staged` and `husky` hooks [package.json:20-38]().

**Sources:** [turbo.json:37-92](), [apps/live/package.json:16](), [package.json:20-38]()

## Implementation Details: Package Exports

Shared packages use the `exports` field in `package.json` to control subpath imports and optimize tree-shaking across apps. Applications import these modules via workspace linking [apps/web/package.json:28-37]().

**Sources:** [apps/web/package.json:28-37](), [apps/live/package.json:37-42]()

---

# Page: Core Applications and Services

# Core Applications and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/Dockerfile.admin](apps/admin/Dockerfile.admin)
- [apps/admin/package.json](apps/admin/package.json)
- [apps/api/Dockerfile.api](apps/api/Dockerfile.api)
- [apps/live/Dockerfile.live](apps/live/Dockerfile.live)
- [apps/live/package.json](apps/live/package.json)
- [apps/proxy/Dockerfile.ce](apps/proxy/Dockerfile.ce)
- [apps/space/Dockerfile.space](apps/space/Dockerfile.space)
- [apps/space/package.json](apps/space/package.json)
- [apps/web/Dockerfile.web](apps/web/Dockerfile.web)
- [apps/web/package.json](apps/web/package.json)
- [deployments/aio/community/Dockerfile](deployments/aio/community/Dockerfile)
- [deployments/aio/community/supervisor.conf](deployments/aio/community/supervisor.conf)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This document provides full technical detail on Plane's four main applications (`web`, `admin`, `space`, `live`) and their purposes, architectural patterns, data flow, and key implementation mechanisms within the monorepo.

## Application Overview

Plane's application layer is divided into three client-side single-page/SSR React applications and one real-time Node.js backend collaboration service. They coordinate with the Django backend API (`apps/api`) via shared protocol specifications and package definitions.

**Application Overview Table:**

| Application | Type | Technology Stack | Default Port | Purpose |
|-------------|------|------------------|--------------|---------|
| `apps/web` | Frontend SSR/SPA | React 19 + React Router 8 | 3000 | Main workspace management and productivity interface |
| `apps/admin` | Frontend SSR/SPA | React 19 + React Router 8 | 3001 | Instance administration ("God Mode") and configuration |
| `apps/space` | Frontend SSR/SPA | React 19 + React Router 8 | 3002 | Public project spaces and deploy boards |
| `apps/live` | Backend Service | Node.js + Express + Hocuspocus 3.4.4 | 3000 (Internal/Proxied) | Real-time Yjs CRDT collaboration server for editors |

**System Architecture & Natural Language to Code Mapping:**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Domain Architecture"]
        direction TB
        A["Main Workspace UI"] -->|HTTP/REST| B["Django API"]
        C["Instance Admin Console"] -->|HTTP/REST| B
        D["Public Project Spaces"] -->|HTTP/REST| B
        E["Real-time Editor Sync"] -->|WebSocket| F["Live Collaboration Server"]
    end

    subgraph CodeEntitySpace["Code Implementation Space"]
        direction TB
        webApp["apps/web (React Router 8)<br/>apps/web/package.json:1-87"] -->|axios client| djangoApi["apps/api (Django REST)<br/>apps/api/Dockerfile.api"]
        adminApp["apps/admin (React Router 8)<br/>apps/admin/package.json:1-61"] -->|axios client| djangoApi
        spaceApp["apps/space (React Router 8)<br/>apps/space/package.json:1-66"] -->|axios client| djangoApi
        liveApp["apps/live (Express + Hocuspocus)<br/>apps/live/package.json:1-84"] -->|@hocuspocus/provider| liveServer["apps/live/src/start.mjs<br/>Port 3000"]
        liveServer -.->|Redis/Valkey| redisCache["ioredis 5.7.0<br/>@hocuspocus/extension-redis"]
    end

    NaturalLanguageSpace -.-> CodeEntitySpace

    Sources: apps/web/package.json:1-87, apps/admin/package.json:1-61, apps/space/package.json:1-66, apps/live/package.json:1-84, pnpm-workspace.yaml:1-193
```

**Sources:** [apps/web/package.json:1-86](), [apps/admin/package.json:1-61](), [apps/space/package.json:1-66](), [apps/live/package.json:1-84](), [pnpm-workspace.yaml:1-193]()

---

## Frontend Applications Architecture

All three frontend applications are structured around **React Router 8** (leveraging `@react-router/node` and Vite) [apps/web/package.json:39](), [apps/admin/package.json:33](), [apps/space/package.json:32](). They consume design tokens and components from `@makeplane/propel` [pnpm-workspace.yaml:28]() and `@plane/blocks` [apps/web/package.json:29]().

### Frontend Technology Stack and Data Flow

```mermaid
graph LR
    subgraph "Frontend Layer (React Router 8)"
        Router["React Router 8 Entrypoint<br/>apps/web, admin, space"]
        MobXState["MobX Stores<br/>@plane/shared-state"]
        PropelUI["Design System<br/>@makeplane/propel"]
    end
    
    subgraph "Network / Service Layer"
        AxiosClient["Axios HTTP Client<br/>@plane/services"]
        WebSocketProvider["Hocuspocus WebSocket Provider<br/>@hocuspocus/provider"]
    end
    
    subgraph "Backend Services"
        DjangoRest["Django REST API<br/>apps/api"]
        LiveServer["Live Collaboration Server<br/>apps/live"]
    end
    
    Router --> MobXState
    Router --> PropelUI
    MobXState --> AxiosClient
    AxiosClient -->|HTTP / JSON| DjangoRest
    Router --> WebSocketProvider
    WebSocketProvider -->|WSS / Yjs CRDT| LiveServer

    Sources: apps/web/package.json:19-70, apps/space/package.json:19-50, apps/admin/package.json:20-46
```

**Sources:** [apps/web/package.json:19-70](), [apps/space/package.json:19-50](), [apps/admin/package.json:20-46]()

---

### Web Application (`apps/web`)

`apps/web` is the primary interface for workspaces, projects, issues, cycles, modules, and pages. It compiles via React Router and serves assets packaged by Vite.

#### Key Implementation Details
- **Entry & Routing:** Built using Vite with `vite-tsconfig-paths` for workspace alias resolution [apps/web/package.json:83-84]().
- **State Management:** Integrates MobX stores via `@plane/shared-state` to manage workspace preferences, active project states, and real-time UI states [apps/web/package.json:35]().
- **Drag-and-Drop:** Uses `@atlaskit/pragmatic-drag-and-drop` for list reordering, board view card movement, and cycle planning [apps/web/package.json:20-22]().
- **Rich Text Editor Integration:** Embeds `@plane/editor` for description editing, documentation pages, and comments [apps/web/package.json:31]().

**Sources:** [apps/web/package.json:19-86]()

---

### Admin Application (`apps/admin`)

`apps/admin` (often referred to as "God Mode") provides administrative controls for self-hosted and enterprise Plane installations.

#### Key Implementation Details
- **Configuration Interfaces:** Forms and service bindings for authentication providers (Google, GitHub, OIDC, SAML), email settings, and AI integrations [apps/admin/package.json:1-61]().
- **Virtualization:** Employs high-performance rendering components to process instance audit logs and user lists [apps/admin/package.json:1-61]().
- **Deployment & Proxy:** Built as a standalone SPA/SSR bundle mounted under `/god-mode` via Caddy proxy rules [apps/admin/Dockerfile.admin:38-39]().

**Sources:** [apps/admin/package.json:1-61](), [apps/admin/Dockerfile.admin:1-130]()

---

### Space Application (`apps/space`)

`apps/space` provides public-facing project views (deploy boards, public pages, and issue trackers) for external stakeholders without requiring full workspace membership.

#### Key Implementation Details
- **Routing & Rendering:** Configured with React Router (`@react-router/serve`) to execute server-side rendering for optimal SEO and meta-tag injection [apps/space/Dockerfile.space:114]().
- **API Boundary:** Communicates securely with public read-only endpoints on the backend API via `@plane/services` [apps/space/package.json:29]().

**Sources:** [apps/space/package.json:1-66](), [apps/space/Dockerfile.space:1-114]()

---

## Real-time Collaboration Server (`apps/live`)

`apps/live` is a standalone Node.js service implemented with Express, WebSockets, and the **Hocuspocus** CRDT framework (`@hocuspocus/server`) [apps/live/package.json:29-65](). It synchronizes document state between multiple connected clients editing the same rich text blocks.

### Collaboration Server Architecture

```mermaid
graph TB
    subgraph "Live Service Core (apps/live/src)"
        ExpressServer["Express & WebSocket Server<br/>express 4.22.0 + express-ws"]
        HocusServer["Hocuspocus Server Engine<br/>@hocuspocus/server 3.4.4"]
        EffectRuntime["Effect.js Concurrency Runtime<br/>effect 3.20.0"]
    end

    subgraph "Extensions & Persistence"
        RedisExt["Redis Persistence Layer<br/>@hocuspocus/extension-redis 3.4.4"]
        DatabaseExt["API Database Extension<br/>@hocuspocus/extension-database 3.4.4"]
        YjsCore["Yjs CRDT Engine<br/>yjs 13.6.20"]
    end

    subgraph "External Systems"
        ClientBrowser["Frontend Editor Clients<br/>@hocuspocus/provider"]
        DjangoBackend["Django REST API<br/>apps/api"]
    end

    ClientBrowser -.->|"WebSocket WSS"| ExpressServer
    ExpressServer --> HocusServer
    HocusServer --> YjsCore
    HocusServer --> RedisExt
    HocusServer --> DatabaseExt
    DatabaseExt -->|"HTTP Sync"| DjangoBackend

    Sources: apps/live/package.json:29-65, apps/live/Dockerfile.live:1-86
```

**Sources:** [apps/live/package.json:29-65](), [apps/live/Dockerfile.live:1-85]()

#### Core Modules and Packages
- **Hocuspocus Extensions:** Uses `@hocuspocus/extension-redis` for multi-instance horizontal scaling and session state synchronization across container replicas [apps/live/package.json:35]().
- **Database Synchronization:** Uses `@hocuspocus/extension-database` to persist document states back to the main Django database backend [apps/live/package.json:33]().
- **Effect.js Runtime:** Integrates Effect (`effect` and `@effect/platform-node`) for error-safe asynchronous pipeline handling and structured logging [apps/live/package.json:30-31]().

**Sources:** [apps/live/package.json:29-65]()

---

## Container Architecture and Orchestration

Each core application is packaged into independent multi-stage Docker images optimized for security and minimal runtime footprints.

```mermaid
graph TB
    subgraph "Container Images"
        WebContainer["apps/web/Dockerfile.web<br/>Caddy 2 + Static Build"]
        AdminContainer["apps/admin/Dockerfile.admin<br/>Caddy 2 + God Mode SPA"]
        SpaceContainer["apps/space/Dockerfile.space<br/>Node.js SSR Server"]
        LiveContainer["apps/live/Dockerfile.live<br/>Node.js WebSocket Runner"]
    end

    subgraph "All-in-One (AIO) Orchestration"
        Supervisor["Supervisor Process Manager<br/>deployments/aio/community/supervisor.conf"]
        ProxyCaddy["Caddy Proxy Router<br/>Port 80 / 443"]
    end

    ProxyCaddy -->|"/"| WebContainer
    ProxyCaddy -->|"/god-mode"| AdminContainer
    ProxyCaddy -->|"/spaces"| SpaceContainer
    ProxyCaddy -->|"/live"| LiveContainer

    Sources: apps/web/Dockerfile.web:1-128, apps/admin/Dockerfile.admin:1-130, apps/space/Dockerfile.space:1-115, apps/live/Dockerfile.live:1-86, deployments/aio/community/Dockerfile:1-101
```

**Sources:** [apps/web/Dockerfile.web:1-128](), [apps/admin/Dockerfile.admin:1-130](), [apps/space/Dockerfile.space:1-114](), [apps/live/Dockerfile.live:1-85](), [deployments/aio/community/Dockerfile:1-100]()

---

# Page: Product Features

# Product Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/api/plane/api/urls/cycle.py](apps/api/plane/api/urls/cycle.py)
- [apps/api/plane/api/views/cycle.py](apps/api/plane/api/views/cycle.py)
- [apps/api/plane/api/views/issue.py](apps/api/plane/api/views/issue.py)
- [apps/api/plane/api/views/module.py](apps/api/plane/api/views/module.py)
- [apps/api/plane/app/views/issue/link.py](apps/api/plane/app/views/issue/link.py)
- [apps/api/plane/app/views/issue/subscriber.py](apps/api/plane/app/views/issue/subscriber.py)
- [apps/api/plane/tests/contract/api/test_api_write_roles.py](apps/api/plane/tests/contract/api/test_api_write_roles.py)
- [apps/api/plane/tests/contract/api/test_external_api_guest_issue_visibility.py](apps/api/plane/tests/contract/api/test_external_api_guest_issue_visibility.py)
- [apps/api/plane/tests/contract/api/test_work_item_link_relation_project_scope.py](apps/api/plane/tests/contract/api/test_work_item_link_relation_project_scope.py)
- [apps/api/plane/tests/contract/app/test_issue_id_project_scope_app.py](apps/api/plane/tests/contract/app/test_issue_id_project_scope_app.py)
- [apps/api/plane/tests/unit/views/test_issue_link.py](apps/api/plane/tests/unit/views/test_issue_link.py)

</details>



This page describes Plane's core product features: Work Items, Cycles, Modules, Views, Pages, Intake, and Analytics. The focus is on what each feature does, how they relate, and how they map to underlying codebase entities and API endpoints.

For implementation details, see:
- [Issue Management UI](#4.4) for Work Items creation and editing flow
- [Cycles and Modules UI](#4.6) for frontend components backing cycles and modules
- [Data Models and Database Schema](#5.2) for backend entity definitions
- [API Views and Serializers](#5.3) for REST endpoints serving these features

---

## Feature Overview

| Feature | Internal code name | Primary scope | Scoped to |
|---|---|---|---|
| Work Items | `issue` | Trackable units of work | Project |
| Cycles | `cycle` | Time-boxed iteration grouping | Project |
| Modules | `module` | Thematic grouping of work items | Project |
| Views | `view` | Saved filtered display of work items | Project or Workspace |
| Pages | `page` | Rich text documents | Project |
| Intake | `intake` | Incoming work triage and request queue | Project |
| Analytics | `analytics` | Cross-entity insights | Project or Workspace |

> **Note on terminology:** The UI presents "Work Items", but the internal codebase—types, API routes, i18n keys, and store names—consistently uses the term `issue`. For example, `packages/i18n/src/locales/en/` maps `"issue.label"` → `"Work item"`. Searching the codebase for `issue` will locate the relevant implementation.

Sources: [README.md:50-66](), [apps/api/plane/api/views/cycle.py:82-88](), [apps/api/plane/api/views/module.py:79-85]()

---

## Feature Relationship Diagram

**Diagram: How Plane's features relate to each other**

```mermaid
graph TD
    subgraph "Project Scope"
        WI[""Work Items (issue)""]
        C[""Cycles (cycle)""]
        M[""Modules (module)""]
        V[""Views (view)""]
        P[""Pages (page)""]
        I[""Intake (intake)""]
        A[""Analytics (analytics)""]
    end

    C -->|"groups"| WI
    M -->|"groups"| WI
    I -->|"triages into"| WI
    V -->|"filters / displays"| WI
    A -->|"aggregates"| WI
    A -->|"aggregates"| C
    A -->|"aggregates"| M
    WI -->|"referenced in"| P
    WI -->|"can be created from"| P
```

Sources: [README.md:50-66](), [apps/api/plane/api/views/cycle.py:91-169](), [apps/api/plane/api/views/module.py:88-174]()

---

## Work Items

Work Items are the atomic unit of work in Plane (`Issue` model). Every other feature either groups, filters, or reports on Work Items.

Each Work Item supports:
- A rich text description powered by `@plane/editor`
- File attachments uploaded to object storage via `FileAsset` [apps/api/plane/api/views/issue.py:70-73]()
- Sub-issues and hierarchical decomposition
- Related item references (`IssueLink`, `IssueRelation`) [apps/api/plane/api/views/issue.py:74-76]()
- Metadata fields: assignees, priority, state, label, due date, estimate
- Comments (`IssueComment`) and activity logs (`IssueActivity`) [apps/api/plane/api/views/issue.py:72-74]()

**Diagram: Natural Language Space to Code Entity Space for Work Items**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NLWI[""Work Item""]
        NLCycle[""Cycle Iteration""]
        NLMod[""Module Theme""]
    end

    subgraph "CodeEntitySpace"
        DBModel[""Issue (plane.db.models)""]
        Serializer[""IssueSerializer (plane.api.serializers)""]
        ViewSet[""IssueViewSet (plane.app.views)""]
    end

    NLWI --> DBModel
    DBModel --> Serializer
    Serializer --> ViewSet
    NLCycle -->|"CycleIssue"| DBModel
    NLMod -->|"ModuleIssue"| DBModel
```

Sources: [README.md:50-52](), [apps/api/plane/api/views/issue.py:45-83]()

---

## Cycles

Cycles are time-boxed iterations (analogous to sprints) backed by the `Cycle` model [apps/api/plane/api/views/cycle.py:40-40]().

Key capabilities:
- Burn-down charts tracking completed vs. remaining work [README.md:53-54]()
- Progress annotations computed via Django querysets (`total_issues`, `completed_issues`, `started_issues`, `unstarted_issues`, `backlog_issues`) [apps/api/plane/api/views/cycle.py:102-166]()
- Issue transferring across cycles using `transfer_cycle_issues` [apps/api/plane/api/views/cycle.py:48-48]()

The `CycleListCreateAPIEndpoint` handles listing and creation of cycles [apps/api/plane/api/views/cycle.py:82-85]().

Sources: [README.md:53-54](), [apps/api/plane/api/views/cycle.py:40-48](), [apps/api/plane/api/views/cycle.py:82-169]()

---

## Modules

Modules group Work Items by theme, feature, or milestone without fixed date constraints, backed by the `Module` model [apps/api/plane/api/views/module.py:35-35]().

Key capabilities:
- Aggregate progress tracking (`total_issues`, `completed_issues`, `started_issues`, etc.) [apps/api/plane/api/views/module.py:103-171]()
- Module links via `ModuleLink` [apps/api/plane/api/views/module.py:37-37]()
- Project member assignments [apps/api/plane/api/views/module.py:39-39]()

Sources: [README.md:56-57](), [apps/api/plane/api/views/module.py:31-41](), [apps/api/plane/api/views/module.py:80-174]()

---

## Views

Views are saved filter configurations applied to Work Items, allowing teams to define persistent, shareable lenses across layouts (`list`, `board`, `spreadsheet`, `gantt`).

Sources: [README.md:59-60]()

---

## Pages

Pages are rich text documents scoped to projects, backed by `@plane/editor`, Yjs/Hocuspocus real-time collaboration, and AI integrations.

Sources: [README.md:63-64]()

---

## Intake

Intake provides a triage and request queue for incoming work items before they are formally accepted into a project's backlog or active cycles (`Intake` and `IntakeIssue` models).

Sources: [apps/api/tests/contract/api/test_external_api_guest_issue_visibility.py:32-33]()

---

## Analytics

Analytics provides real-time aggregated metrics and trend visualization across projects, cycles, and modules.

**Diagram: Natural Language Space to Code Entity Space for Feature Aggregations**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLAnalytics[""Analytics Dashboard""]
        NLCycleProg[""Cycle Burn-down & Progress""]
        NLModProg[""Module Progress Metrics""]
    end

    subgraph "CodeEntitySpace"
        CycleAnno[""CycleListCreateAPIEndpoint Annotations (Cycle.objects.annotate)""]
        ModuleAnno[""ModuleListCreateAPIEndpoint Annotations (Module.objects.annotate)""]
        StateGroup[""State.group (completed, started, backlog)""]
    end

    NLAnalytics --> NLCycleProg
    NLAnalytics --> NLModProg
    NLCycleProg --> CycleAnno
    NLModProg --> ModuleAnno
    CycleAnno --> StateGroup
    ModuleAnno --> StateGroup
```

Sources: [README.md:65-66](), [apps/api/plane/api/views/cycle.py:102-168](), [apps/api/plane/api/views/module.py:103-172]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/api/tests/RUNNING_TESTS.md](apps/api/tests/RUNNING_TESTS.md)
- [docker-compose-local.yml](docker-compose-local.yml)
- [docker-compose-test.yml](docker-compose-test.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



This section covers everything needed to run Plane locally for development, understand the build system, and contribute changes back to the project. It serves as the high-level entry point for developers working across the monorepo.

For production deployment configuration, see [Deployment and Infrastructure](#6). For details on the individual applications and shared packages, see [Core Applications and Services](#1.2) and [Shared Packages](#3).

---

## Overview

The Plane development environment splits responsibilities into two distinct execution tiers to optimize developer iteration speed:

1. **Backend Infrastructure** — PostgreSQL, Redis (Valkey), RabbitMQ, MinIO, the Django API server (`apps/api`), and background workers run in isolated containers via `docker-compose-local.yml` [docker-compose-local.yml:1-151](). Python dependencies are managed using `uv` [AGENTS.md:25-34]().
2. **Frontend Applications** — `apps/web`, `apps/admin`, `apps/space`, and `apps/live` run natively on the host using `pnpm dev` driven by the Turborepo task runner [CONTRIBUTING.md:73-77](), [AGENTS.md:5-11]().

This architecture allows frontend changes to benefit from hot-module reloading without requiring container rebuilds, while stateful backend services remain stable in Docker.

**Diagram: Development Startup Flow**

```mermaid
flowchart TD
  A["CloneRepo"] --> B["RunSetupScript[setup.sh]"]
  B --> C["StartDockerStack[docker-compose-local.yml]"]
  C --> D["StartFrontendDev[pnpm dev]"]
  D --> E["AccessAdmin[http://localhost:3001/god-mode/]"]
  D --> F["AccessWeb[http://localhost:3000]"]
```

Sources: [setup.sh:1-97](), [CONTRIBUTING.md:53-81](), [docker-compose-local.yml:1-151]()

---

## Prerequisites

| Requirement | Minimum Version / Spec | Notes |
|---|---|---|
| Docker Engine | Any recent stable | Must be running at setup time [CONTRIBUTING.md:39]() |
| Node.js | 20+ (LTS) | Required for frontend pnpm workspaces [CONTRIBUTING.md:40]() |
| Python | 3.12 + `uv` | Used by Django API server outside Docker [CONTRIBUTING.md:41](), [AGENTS.md:27]() |
| PostgreSQL | v14 (v15.7-alpine used) | Provided via `docker-compose-local.yml` [CONTRIBUTING.md:42](), [docker-compose-local.yml:52]() |
| Redis / Valkey | v6.2.7 (Valkey 7.2.11 used) | Provided via `docker-compose-local.yml` [CONTRIBUTING.md:43](), [docker-compose-local.yml:3]() |
| RAM | 12 GB Minimum | 8 GB may cause build or OOM failures during container init [CONTRIBUTING.md:44-45]() |

Sources: [CONTRIBUTING.md:38-46](), [docker-compose-local.yml:1-151]()

---

## Architecture and Code Entity Mapping

The local environment bridges native frontend asset building with containerized backend services, shared packages, and translation directories.

**Diagram: System Components to Code Entities**

```mermaid
graph TD
  subgraph "Backend Infrastructure [docker-compose-local.yml]"
    DB["plane-db: postgres:15.7-alpine"]
    Redis["plane-redis: valkey:7.2.11-alpine"]
    MQ["plane-mq: rabbitmq:3.13.6-management-alpine"]
    MinIO["plane-minio: pgsty/silo"]
    API["api: apps/api/Dockerfile.dev"]
  end
  subgraph "Frontend Monorepo Apps [turbo.json]"
    Web["apps/web"]
    Admin["apps/admin"]
    Space["apps/space"]
    Live["apps/live"]
  end
  subgraph "Shared Packages [packages/]"
    I18n["packages/i18n/src/locales/"]
    State["packages/shared-state"]
  end
  DB --> API
  Redis --> API
  MQ --> API
  MinIO --> API
  API --> Web
  API --> Admin
```

Sources: [docker-compose-local.yml:1-151](), [turbo.json:1-92](), [CONTRIBUTING.md:119-127]()

---

## Sub-topics and Child Pages

For detailed implementation guides, refer to the dedicated child pages:

- **[Local Development Setup](#2.1)** — Step-by-step instructions for initializing `.env` files via `setup.sh`, running `docker-compose-local.yml`, and executing database migrations.
- **[Build System and Task Orchestration](#2.2)** — Explanation of the Turborepo task graph (`turbo.json`), Vite/react-router configurations, `tsdown` builds, OxLint code checks, and `uv` backend package management.
- **[Contributing Guidelines](#2.3)** — Guidelines for opening issues following naming conventions, running tests (`apps/api/tests/RUNNING_TESTS.md`), using OxLint/oxfmt toolchains, and managing localizations under `packages/i18n/src/locales/` [CONTRIBUTING.md:18-127](), [AGENTS.md:8-22]().

Sources: [CONTRIBUTING.md:18-127](), [setup.sh:1-97](), [docker-compose-local.yml:1-151](), [turbo.json:1-92]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)
- [apps/api/plane/tests/unit/settings/test_storage_credentials.py](apps/api/plane/tests/unit/settings/test_storage_credentials.py)
- [apps/api/tests/RUNNING_TESTS.md](apps/api/tests/RUNNING_TESTS.md)
- [deployments/aio/community/build.sh](deployments/aio/community/build.sh)
- [deployments/cli/community/install.sh](deployments/cli/community/install.sh)
- [deployments/cli/community/migration-0.13-0.14.sh](deployments/cli/community/migration-0.13-0.14.sh)
- [deployments/cli/community/restore-airgapped.sh](deployments/cli/community/restore-airgapped.sh)
- [deployments/cli/community/restore.sh](deployments/cli/community/restore.sh)
- [deployments/swarm/community/swarm.sh](deployments/swarm/community/swarm.sh)
- [docker-compose-local.yml](docker-compose-local.yml)
- [docker-compose-test.yml](docker-compose-test.yml)
- [docker-compose.yml](docker-compose.yml)
- [setup.sh](setup.sh)

</details>



This document covers the local development environment setup for Plane, detailing the orchestration of containerized backend services via `docker-compose-local.yml` [docker-compose-local.yml:1-151](), automated bootstrap via `setup.sh` [setup.sh:1-113](), and native frontend workflows. This setup is designed for contributors running Plane locally for development, debugging, and testing.

For production deployment and self-hosting instructions, see page 6.4 (Self-Hosting Guide). For build system and task orchestration details, see page 2.2 (Build System and Task Orchestration). For contributing guidelines, see page 2.3 (Contributing Guidelines).

## Development Architecture Overview

The local development environment uses a hybrid approach: infrastructure services and the Django API backend run within Docker containers defined in `docker-compose-local.yml` [docker-compose-local.yml:1-151](), while frontend applications (`apps/web`, `apps/admin`, `apps/space`, `apps/live`) execute natively on the host machine using `pnpm` workspace scripts.

**Diagram: Local Development Service Architecture Mapping**

```mermaid
graph TB
    subgraph "Host Environment (pnpm workspace)"
        appsweb["apps/web (Port 3000)"]
        appsadmin["apps/admin (Port 3001)"]
        appsspace["apps/space (Port 3002)"]
        appslive["apps/live (Hocuspocus)"]
    end

    subgraph "Docker Network [dev_env]"
        subgraph "Backend Services [docker-compose-local.yml]"
            api["api container [Dockerfile.dev]\nPort 8000"]
            worker["worker container\n[Celery]"]
            beatworker["beat-worker container\n[Celery Beat]"]
            migrator["migrator container\n[plane.settings.local]"]
        end
        subgraph "Infrastructure Services"
            db["plane-db [postgres:15.7-alpine]\nPort 5432"]
            redis["plane-redis [valkey:7.2.11-alpine]\nPort 6379"]
            mq["plane-mq [rabbitmq:3.13.6]\nPort 5672"]
            minio["plane-minio [silo:RELEASE]\nPorter 9000/9090"]
        end
    end

    appsweb -->|"HTTP /api/"| api
    appsadmin -->|"HTTP /api/"| api
    appsspace -->|"HTTP /api/"| api
    appslive -->|"Pub/Sub"| redis

    api --> db
    api --> redis
    api --> mq
    api --> minio

    worker --> db
    worker --> redis
    worker --> mq

    beatworker --> redis
    migrator --> db
```

Sources: [docker-compose-local.yml:1-151](), [.env.example:1-56]()

## Prerequisites and System Requirements

Before initializing the development environment, ensure your host system satisfies the resource and runtime dependencies.

| Requirement | Minimum Version / Spec | Code / Configuration Reference |
|-------------|------------------------|--------------------------------|
| Docker Engine | Current / v2+ | [docker-compose-local.yml:1-151]() |
| Node.js (LTS) | 22.18.0+ | [package.json:38]() |
| pnpm | 10.32.1 | [package.json:40]() |
| System RAM | 12 GB+ recommended | Avoids container out-of-memory errors during build |

Sources: [package.json:37-40](), [docker-compose-local.yml:1-151]()

## Automated Environment Setup (`setup.sh`)

The repository includes an automated bootstrap script, `setup.sh`, which provisions configuration files, injects cryptographic secrets, and prepares Node.js dependencies.

**Diagram: Setup Script Execution Pipeline**

```mermaid
graph LR
    start["./setup.sh"] --> copyEnv["copy_env_file()\nCopies .env.example -> .env"]
    copyEnv --> genSecret["SECRET_KEY Generation\n[apps/api/.env]"]
    genSecret --> genStorage["generateStorageCredentials()\n[AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY]"]
    genStorage --> corepack["corepack enable pnpm"]
    corepack --> pnpmInstall["pnpm install\n[Workspace Packages]"]
```

The script performs the following validation and file copy routines:
1. Iterates through services (`web`, `api`, `space`, `admin`, `live`) and copies `.env.example` to `.env` [setup.sh:47-60]().
2. Generates a secure cryptographic `SECRET_KEY` for Django and appends it to `apps/api/.env` [setup.sh:63-74]().
3. Generates object-storage credentials (`AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`) for MinIO integration across the root and API environment files [setup.sh:80-94]().
4. Enables `pnpm` via corepack and executes workspace dependency resolution [setup.sh:96-99]().

Sources: [setup.sh:1-113](), [.env.example:1-56]()

## Infrastructure and Backend Orchestration

Local backend services are defined in `docker-compose-local.yml` [docker-compose-local.yml:1-151](). Unlike production deployments, backend code directories are volume-mounted into containers to support hot-reloading.

### Key Service Definitions

- **`plane-db`**: Runs `postgres:15.7-alpine` with `max_connections=1000` on port `5432` [docker-compose-local.yml:51-64]().
- **`plane-redis`**: Runs `valkey/valkey:7.2.11-alpine` on port `6379` [docker-compose-local.yml:2-10]().
- **`plane-mq`**: Runs `rabbitmq:3.13.6-management-alpine` for background job orchestration [docker-compose-local.yml:12-25]().
- **`plane-minio`**: Runs an S3-compatible object storage server (`pgsty/silo`) on ports `9000` and `9090` [docker-compose-local.yml:26-50]().
- **`api`**: Uses `Dockerfile.dev` with a volume mount of `./apps/api:/code`, executing `./bin/docker-entrypoint-api-local.sh` on port `8000` [docker-compose-local.yml:66-85]().
- **`migrator`**: Runs one-off database migrations using `--settings=plane.settings.local` [docker-compose-local.yml:125-142]().

Sources: [docker-compose-local.yml:1-151]()

## Frontend Development Workflow

Frontend applications are executed natively via Turborepo and `pnpm dev` from the repository root. Each application interacts with the backend API running on `http://localhost:8000`.

| Application | Root Directory | Default Port | Entry Command |
|-------------|----------------|--------------|---------------|
| `apps/web` | `apps/web` | 3000 | `react-router dev --port 3000` [apps/web/package.json:8]() |
| `apps/admin` | `apps/admin` | 3001 | `react-router dev --port 3001` [apps/admin/package.json:9]() |
| `apps/space` | `apps/space` | 3002 | `react-router dev --port 3002` [apps/space/package.json:8]() |
| `apps/live` | `apps/live` | Node Server | `tsdown --watch --onSuccess "node ..."` [apps/live/package.json:17]() |

Sources: [docker-compose-local.yml:1-151](), [setup.sh:1-113]()

## Troubleshooting Common Issues

- **Missing Environment Files**: If configuration errors occur, re-run `./setup.sh` from the repository root to regenerate all app-level `.env` files [setup.sh:47-60]().
- **Port Conflicts**: Ensure ports `5432`, `6379`, `8000`, and `9000` are not occupied by existing local services [docker-compose-local.yml:10-85]().
- **Database Migrations**: If schema mismatches occur, trigger the migrator service manually via `docker compose -f docker-compose-local.yml up migrator` [docker-compose-local.yml:125-142]().

Sources: [setup.sh:1-113](), [docker-compose-local.yml:1-151]()

---

# Page: Build System and Task Orchestration

# Build System and Task Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/react-router.config.ts](apps/admin/react-router.config.ts)
- [apps/admin/vite.config.ts](apps/admin/vite.config.ts)
- [apps/live/src/env.ts](apps/live/src/env.ts)
- [apps/space/react-router.config.ts](apps/space/react-router.config.ts)
- [apps/space/vite.config.ts](apps/space/vite.config.ts)
- [apps/web/react-router.config.ts](apps/web/react-router.config.ts)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [turbo.json](turbo.json)

</details>



This page covers how build tasks, development servers, linting, type-checking, and tests are orchestrated across the Plane monorepo. It explains the Turborepo task pipeline, caching rules, per-package build tooling, Vite and React Router configurations, and backend environment validation.

For information on installing dependencies and running the project locally, see [Local Development Setup](#2.1). For an overview of all packages and apps in the workspace, see [Monorepo Architecture](#1.1).

---

## Overview

Plane uses two primary tools in combination to manage its monorepo build and task execution workflow:

| Tool | Version | Role |
|------|---------|------|
| **pnpm** | 10.32.1 | Package manager and workspace linking [package.json:40]() |
| **Turborepo** (`turbo`) | 2.9.4 | Task orchestrator — parallelisation, caching, and inter-package dependency ordering [turbo.json:2]() |

The workspace is declared in `pnpm-workspace.yaml` and includes all directories matching `apps/*` and `packages/*`, with `apps/api` and `apps/proxy` explicitly excluded from the pnpm workspace. All top-level developer scripts are defined in `package.json` and delegate immediately to `turbo run <task>`.

Sources: [turbo.json:1-92](), [package.json:1-43]()

---

## Turborepo Task Configuration

All task definitions live in [turbo.json:37-91](). Turborepo reads the inter-package dependency graph from `package.json` configurations and applies rules to dictate parallelism and sequencing.

### Task Definitions and Caching

[turbo.json:38-90]() defines the core workflow tasks:

| Task | `dependsOn` | `cache` | `persistent` | Notes |
|------|-------------|---------|--------------|-------|
| `build` | `^build` | yes (default) | no | Upstream packages must finish building first [turbo.json:38-42]() |
| `build-storybook` | `^build` | yes | no | Storybook static site [turbo.json:43-46]() |
| `dev` | `^build` | no | yes | Packages built once; apps run in watch mode [turbo.json:66-70]() |
| `start` | — | no | yes | Serves production build [turbo.json:83-86]() |
| `check` | `check:format`, `check:lint`, `check:types` | — | no | Aggregate quality check [turbo.json:47-49]() |
| `check:lint` | — | yes | no | Fast oxlint checks [turbo.json:54-57]() |
| `check:types` | `^build` | yes | no | TypeScript type-checking [turbo.json:58-62]() |
| `test` | `^build` | yes | no | Unit/contract tests [turbo.json:87-90]() |

The `^build` notation specifies that all upstream dependencies of a package must complete their `build` task before the dependent package's task can execute [turbo.json:39]().

### Global Inputs and Environment Variables

[turbo.json:3-33]() specifies global environment variables and inputs that invalidate the cache when modified. Key variables include:
- Application versioning (`APP_VERSION`, `VITE_APP_VERSION`) [turbo.json:5,17]()
- API and Base URLs (`VITE_API_BASE_URL`, `VITE_WEB_BASE_URL`, `VITE_SPACE_BASE_URL`, `VITE_ADMIN_BASE_URL`, `VITE_LIVE_BASE_URL`) [turbo.json:13-32]()
- Sentry configuration variables (`VITE_SENTRY_DSN`, `VITE_SENTRY_ENVIRONMENT`, etc.) [turbo.json:10-12,20-26]()

Sources: [turbo.json:1-92]()

---

## Task Execution Pipeline

The following diagram associates the task orchestrator with concrete task definitions in [turbo.json]().

**Turborepo Task Pipeline**

```mermaid
graph TD
    subgraph "TurboConfiguration [turbo.json:37-91]"
        BUILD_TASK["build\n[turbo.json:38-42]"]
        DEV_TASK["dev\n[turbo.json:66-70]"]
        CHECK_TYPES["check:types\n[turbo.json:58-62]"]
        CHECK_LINT["check:lint\n[turbo.json:54-57]"]
    end

    subgraph "Workspace Packages & Apps"
        PKG_DIST["dist/** & build/**\n[turbo.json:41]"]
        APP_WATCH["Persistent Watch Mode"]
    end

    BUILD_TASK -->|"dependsOn ^build"| PKG_DIST
    DEV_TASK -->|"dependsOn ^build"| APP_WATCH
    CHECK_TYPES -->|"dependsOn ^build"| PKG_DIST
    CHECK_LINT -->|"inputs !**/*.md"| PKG_DIST
```

Sources: [turbo.json:37-91]()

---

## Vite and React Router Frontend Configurations

Plane's frontend applications (`apps/web`, `apps/admin`, and `apps/space`) leverage Vite combined with React Router (`@react-router/dev/vite`) for client-side and server-side rendering setups.

### Vite Config Implementation

Each frontend application configures Vite with environment variable filtering (exposing only `VITE_*` prefixed variables), custom path resolution via `vite-tsconfig-paths`, and Next.js compatibility shims.

- **Web App Vite Config**: [apps/web/vite.config.ts:1-38]() handles dotenv loading, `process.env` definition for `VITE_*` variables, and Next.js path shims (`next/link`, `next/navigation`, `next/script`) [apps/web/vite.config.ts:7-31]().
- **Admin App Vite Config**: [apps/admin/vite.config.ts:1-41]() defines `base` paths via `joinUrlPath` from `@plane/utils` [apps/admin/vite.config.ts:6,18]() and sets up Next.js shims for navigation and links.
- **Space App Vite Config**: [apps/space/vite.config.ts:1-39]() similarly configures base paths and SSR routing context.

### React Router Configurations

The React Router configuration files dictate compilation targets (SSR vs client-only spa bundles) and optimization flags.

| Application | Config File | SSR Mode | Base Path / Basename | Key Flags |
|-------------|-------------|----------|----------------------|-----------|
| `apps/web` | [apps/web/react-router.config.ts:1-12]() | `false` (Client-side) | `/` | `unstable_optimizeDeps: true` [apps/web/react-router.config.ts:8-11]() |
| `apps/admin` | [apps/admin/react-router.config.ts:1-16]() | `false` (Client-side) | `VITE_ADMIN_BASE_PATH` | `unstable_optimizeDeps: true` [apps/admin/react-router.config.ts:11-15]() |
| `apps/space` | [apps/space/react-router.config.ts:1-15]() | `true` (SSR enabled) | `VITE_SPACE_BASE_PATH` | `unstable_optimizeDeps: true` [apps/space/react-router.config.ts:11-14]() |

The `unstable_optimizeDeps: true` flag ensures that Vite's dependency scanner discovers modules behind route chunks upfront, preventing mid-session re-optimizations and full-page reloads [apps/space/react-router.config.ts:9-13]().

Sources: [apps/web/vite.config.ts:1-38](), [apps/admin/vite.config.ts:1-41](), [apps/space/vite.config.ts:1-39](), [apps/web/react-router.config.ts:1-12](), [apps/admin/react-router.config.ts:1-16](), [apps/space/react-router.config.ts:1-15]()

---

## Frontend Build Architecture

The following diagram maps out the relationship between frontend Vite configs, React Router configs, and compilation outputs.

**Vite and React Router Configuration Architecture**

```mermaid
graph TD
    subgraph "Vite Configs"
        WEB_VITE["apps/web/vite.config.ts\n[apps/web/vite.config.ts:17-38]"]
        ADMIN_VITE["apps/admin/vite.config.ts\n[apps/admin/vite.config.ts:20-41]"]
        SPACE_VITE["apps/space/vite.config.ts\n[apps/space/vite.config.ts:20-39]"]
    end

    subgraph "React Router Configs"
        WEB_RR["apps/web/react-router.config.ts\n[apps/web/react-router.config.ts:3-12]"]
        ADMIN_RR["apps/admin/react-router.config.ts\n[apps/admin/react-router.config.ts:6-16]"]
        SPACE_RR["apps/space/react-router.config.ts\n[apps/space/react-router.config.ts:6-15]"]
    end

    subgraph "Build Output & Runtime"
        CLIENT_SPAS["Client SPA Bundles\n(ssr: false)"]
        SSR_SERVER["SSR Server Runtime\n(ssr: true)"]
    end

    WEB_VITE --> WEB_RR --> CLIENT_SPAS
    ADMIN_VITE --> ADMIN_RR --> CLIENT_SPAS
    SPACE_VITE --> SPACE_RR --> SSR_SERVER
```

Sources: [apps/web/vite.config.ts:1-38](), [apps/admin/vite.config.ts:1-41](), [apps/space/vite.config.ts:1-39](), [apps/web/react-router.config.ts:1-12](), [apps/admin/react-router.config.ts:1-16](), [apps/space/react-router.config.ts:1-15]()

---

## Backend Services and Environment Validation

Services such as `apps/live` use TypeScript bundling via `tsdown` alongside strict runtime environment validation using Zod.

### Environment Schema Validation in `apps/live`

[apps/live/src/env.ts:13-31]() defines the Zod schema ensuring that all required environment variables—including server ports, base paths, Redis connection strings, and secret keys—are correctly supplied upon startup.

- **Validation Function**: `validateEnv()` executes `envSchema.safeParse(process.env)` [apps/live/src/env.ts:33-40]() and terminates the process with error formatting if validation fails [apps/live/src/env.ts:35-39]().
- **Exported Object**: The validated configuration object is exported as `env` [apps/live/src/env.ts:42]().

Sources: [apps/live/src/env.ts:1-42]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/react-doctor/SKILL.md](.claude/skills/react-doctor/SKILL.md)
- [.github/ISSUE_TEMPLATE/--bug-report.yaml](.github/ISSUE_TEMPLATE/--bug-report.yaml)
- [.github/ISSUE_TEMPLATE/--feature-request.yaml](.github/ISSUE_TEMPLATE/--feature-request.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/workflows/react-doctor.yml](.github/workflows/react-doctor.yml)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/api/plane/app/urls/user.py](apps/api/plane/app/urls/user.py)
- [apps/api/templates/emails/invitations/project_invitation.html](apps/api/templates/emails/invitations/project_invitation.html)
- [apps/api/templates/emails/notifications/issue-updates.html](apps/api/templates/emails/notifications/issue-updates.html)
- [apps/api/templates/emails/notifications/webhook-deactivate.html](apps/api/templates/emails/notifications/webhook-deactivate.html)
- [apps/api/templates/emails/user/email_updated.html](apps/api/templates/emails/user/email_updated.html)
- [apps/api/templates/emails/user/user_activation.html](apps/api/templates/emails/user/user_activation.html)
- [apps/api/templates/emails/user/user_deactivation.html](apps/api/templates/emails/user/user_deactivation.html)

</details>



## Purpose and Scope

This page documents the guidelines and processes for contributing to the Plane project. It covers issue submission workflows, code contribution standards, translation guidelines, tooling configuration (`CODEOWNERS`, `oxlint`, `oxfmt`), React architecture validation tooling (React Doctor skills), and community engagement channels. Plane is a monorepo containing a Django-based backend (`apps/api`) and multiple React-based frontend applications (`apps/web`, `apps/admin`, `apps/space`, `apps/live`).

---

## Code Ownership & Governance (`CODEOWNERS`)

Code reviews and ownership are governed by GitHub `CODEOWNERS` configuration, which maps specific directories and configuration files to core maintainers [CODEOWNERS:1-8]().

| Path / File | Assigned Owners |
|-------------|-----------------|
| `.oxlintrc.json`, `.oxfmtrc.json` | `@sriramveeraghanta` [CODEOWNERS:1-2]() |
| `apps/api/` | `@dheeru0198`, `@pablohashescobar` [CODEOWNERS:3-3]() |
| `apps/web/` | `@sriramveeraghanta` [CODEOWNERS:4-4]() |
| `apps/space/` | `@sriramveeraghanta` [CODEOWNERS:5-5]() |
| `apps/admin/` | `@sriramveeraghanta` [CODEOWNERS:6-6]() |
| `apps/live/` | `@saivallampati` [CODEOWNERS:7-7]() |
| `deployments/` | `@pratapalakshmi` [CODEOWNERS:8-8]() |

**Sources:** [CODEOWNERS:1-8]()

---

## Ways to Contribute

The Plane project accepts contributions in multiple forms:

| Contribution Type | Description |
|------------------|-------------|
| **Bug Reports** | Submit detailed bug reports using issue templates |
| **Feature Requests** | Propose new features with use case justification |
| **Code Contributions** | Submit pull requests for features, fixes, or improvements |
| **Documentation** | Improve or expand documentation |
| **Translations** | Add or update language translations |
| **Community Support** | Help other users on forums and discussions |

**Sources:** [CONTRIBUTING.md:96-106](), [README.md:144-150]()

---

## Issue Submission Process

### Issue Template Structure

Plane uses structured YAML templates for issue submission to ensure consistent and actionable reports.

```mermaid
graph TB
    subgraph "Issue Types"
        bug["Bug Report<br/>.github/ISSUE_TEMPLATE/--bug-report.yaml"]
        feature["Feature Request<br/>.github/ISSUE_TEMPLATE/--feature-request.yaml"]
    end
    
    subgraph "Bug Report Fields"
        bug --> existing_check["Checkbox: Search existing issues"]
        bug --> current_behavior["Textarea: Current behavior"]
        bug --> repro_steps["Textarea: Steps to reproduce"]
        bug --> environment["Dropdown: Production/Deploy preview"]
        bug --> browser["Dropdown: Google Chrome/Firefox/Safari/Other"]
        bug --> edition["Dropdown: Community/Commercial/Cloud"]
        bug --> version["Input: Version (e.g., v0.17.0-dev)"]
    end
    
    subgraph "Feature Request Fields"
        feature --> existing_check_feat["Checkbox: Search existing issues"]
        feature --> summary["Textarea: Summary paragraph"]
        feature --> justification["Textarea: Why should this be worked on"]
    end
```

**Sources:** [.github/ISSUE_TEMPLATE/--bug-report.yaml:1-76](), [.github/ISSUE_TEMPLATE/--feature-request.yaml:1-29]()

### Bug Report Requirements

Bug reports must include reproducible scenarios. The template enforces:

- **Current vs. Expected Behavior**: Clear description of what happens vs. what should happen [.github/ISSUE_TEMPLATE/--bug-report.yaml:20-27]().
- **Reproduction Steps**: Step-by-step instructions to reproduce the issue [.github/ISSUE_TEMPLATE/--bug-report.yaml:30-38]().
- **Environment Details**: Production/preview, browser type, edition type (Community/Commercial/Cloud) [.github/ISSUE_TEMPLATE/--bug-report.yaml:40-68]().
- **Version Information**: Specific version string (e.g., `v0.17.0-dev`) [.github/ISSUE_TEMPLATE/--bug-report.yaml:69-76]().

Without minimal reproduction scenarios, issues may not be investigated [CONTRIBUTING.md:9-14]().

### Issue Naming Conventions

Use clear, concise titles with prefixes:

| Type | Format | Example |
|------|--------|---------|
| Bug | `🐛 Bug: [description]` | `🐛 Bug: API token expiry time not saving correctly` |
| Feature | `🚀 Feature: [description]` | `🚀 Feature: Allow custom time selection for token expiration` |
| Improvement | `🛠️ Improvement: [description]` | `🛠️ Improvement: Optimize database query performance` |
| Documentation | `📘 Docs: [description]` | `📘 Docs: Clarify RAM requirement for local setup` |

**Sources:** [CONTRIBUTING.md:18-33]()

---

## Linting, Formatting, and React Architecture Tooling

To ensure consistency throughout the source code, contributions must adhere to strict linting, formatting, and React code quality metrics.

### Linting and Formatting Toolchain
- **Linting**: Plane lints using [OxLint](https://oxc.rs/docs/guide/usage/linter) with shared rules defined in `.oxlintrc.json`, owned by `@sriramveeraghanta` [CONTRIBUTING.md:94-94](), [CODEOWNERS:1-1]().
- **Formatting**: Plane formats code using [oxfmt](https://oxc.rs/docs/guide/usage/formatter) via configuration in `.oxfmtrc.json` [CONTRIBUTING.md:94-94](), [CODEOWNERS:2-2]().
- **Testing**: All features or bug fixes must be tested by one or more specs (unit tests) [CONTRIBUTING.md:93-93]().

### React Doctor CI and Claude Skill Integration
Plane uses **React Doctor** to automatically scan React codebases for security, performance, correctness, accessibility, bundle-size, and architecture issues [.github/workflows/react-doctor.yml:1-5]().

```mermaid
graph TB
    subgraph "React Doctor Integration Architecture"
        pr_push["Pull Request / Push Event<br/>.github/workflows/react-doctor.yml"] --> doctor_action["Action: millionco/react-doctor@v2"]
        doctor_action --> scan_files["Scan Changed Files vs Merge Base<br/>fetch-depth: 0"]
        scan_files --> output_score["Health Score (0-100) & Warnings/Errors"]
        output_score --> pr_comment["Post/Update Sticky PR Summary Comment<br/>pull-requests: write"]
        
        local_dev["Local Developer Worktree"] --> local_skill[".claude/skills/react-doctor/SKILL.md"]
        local_skill --> local_cmd["npx react-doctor@latest --verbose --diff"]
        local_cmd --> local_validate["Validate No Health Score Regression"]
    end
```

**Sources:** [.github/workflows/react-doctor.yml:1-72](), [.claude/skills/react-doctor/SKILL.md:1-50]()

When finalizing React components or fixing bugs locally, contributors can execute the React Doctor CLI utility [`.claude/skills/react-doctor/SKILL.md:11-15`]():
```bash
npx react-doctor@latest --verbose --diff
```

---

## Translation Contributions

### Translation File Structure

Translations are organized by language in the `packages/i18n` package [CONTRIBUTING.md:114-117]().

```mermaid
graph TB
    subgraph "Translation Organization"
        i18n_root["packages/i18n/src/locales/"]
        en_dir["en/"]
        fr_dir["fr/"]
        lang_dir["[language]/"]
        
        i18n_root --> en_dir
        i18n_root --> fr_dir
        i18n_root --> lang_dir
        
        en_dir --> core_json["core.json (Critical)"]
        en_dir --> trans_json["translations.json"]
        fr_dir --> fr_trans["translations.json"]
        lang_dir --> lang_trans["translations.json"]
    end
```

**Sources:** [CONTRIBUTING.md:118-127]()

### Translation Format

Plane uses **IntlMessageFormat** for dynamic content handling. Translations support variables and pluralization [CONTRIBUTING.md:145-147]().

**Variable Interpolation:**
```json
{
  "greeting": "Hello, {name}!"
}
```
[CONTRIBUTING.md:152-156]()

**Pluralization:**
```json
{
  "items": "{count, plural, one {Work item} other {Work items}}"
}
```
[CONTRIBUTING.md:159-163]()

### Adding a New Language

1. **Update Types**: Add the new language code to `TLanguage` in `packages/i18n/src/types/language.ts` [CONTRIBUTING.md:189-192]().
2. **Create Locale**: Create a new folder in `packages/i18n/src/locales/` and add `translations.json`.
3. **Consistency**: Ensure all keys match the English structure. If a translation is missing, use English as a placeholder [CONTRIBUTING.md:175-180]().

---

## Community Channels and Code Entity Mappings

Plane maintains multiple channels for community engagement, security reports, and support.

| Channel | Purpose |
|---------|---------|
| **Forum** | [forum.plane.so](https://forum.plane.so) - General discussion and suggestions [README.md:12-12]() |
| **GitHub Discussions** | Technical discussions and community showcase [README.md:132-132]() |
| **X (Twitter)** | [@planepowers](https://x.com/planepowers) - Updates and announcements [README.md:13-13]() |
| **Security** | `security@plane.so` - Responsible disclosure of vulnerabilities [README.md:138-140]() |

### Code Entity to Community Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        bug_report["Bug Report"]
        feature_req["Feature Request"]
        security_vuln["Security Vulnerability"]
        lint_config["Lint/Format Code Rules"]
    end

    subgraph "Code Entity Space"
        bug_yaml[".github/ISSUE_TEMPLATE/--bug-report.yaml"]
        feat_yaml[".github/ISSUE_TEMPLATE/--feature-request.yaml"]
        sec_policy["SECURITY.md"]
        oxlint_json[".oxlintrc.json"]
    end

    bug_report --> bug_yaml
    feature_req --> feat_yaml
    security_vuln --> sec_policy
    lint_config --> oxlint_json
```

**Sources:** [.github/ISSUE_TEMPLATE/--bug-report.yaml:1-5](), [.github/ISSUE_TEMPLATE/--feature-request.yaml:1-5](), [README.md:136-140](), [.oxlintrc.json:1-1]()

---

# Page: Shared Packages

# Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/constants/package.json](packages/constants/package.json)
- [packages/editor/package.json](packages/editor/package.json)
- [packages/hooks/package.json](packages/hooks/package.json)
- [packages/i18n/package.json](packages/i18n/package.json)
- [packages/logger/package.json](packages/logger/package.json)
- [packages/services/package.json](packages/services/package.json)
- [packages/shared-state/package.json](packages/shared-state/package.json)
- [packages/types/package.json](packages/types/package.json)
- [packages/typescript-config/package.json](packages/typescript-config/package.json)
- [packages/utils/package.json](packages/utils/package.json)

</details>



This page is an index and overview of all internal `@plane/*` packages that live under `packages/` in the monorepo. These packages contain logic that is shared across two or more of the frontend applications (`apps/web`, `apps/admin`, `apps/space`, `apps/live`). This page covers each package's role, its internal dependencies, its build tooling, and which apps consume it.

For detailed documentation of individual packages, see the child pages:
- Package Overview — For details, see [Package Overview](#3.1)
- Propel Design System — For details, see [Propel Design System](#3.2)
- UI Component Library — For details, see [UI Component Library](#3.3)
- Rich Text Editor — For details, see [Rich Text Editor](#3.4)
- Real-time Collaboration — For details, see [Real-time Collaboration](#3.5)
- Type System and Constants — For details, see [Type System and Constants](#3.6)
- Internationalization — For details, see [Internationalization](#3.7)
- Services and API Clients — For details, see [Services and API Clients](#3.8)
- State Management — For details, see [State Management](#3.9)

---

## Package Inventory

The following packages are maintained under `packages/` and published as internal workspace dependencies using the `workspace:*` specifier.

| Package | npm name | Description | Build tool |
|---|---|---|---|
| `packages/types` | `@plane/types` | Shared TypeScript type definitions | `tsdown` |
| `packages/hooks` | `@plane/hooks` | Reusable React hooks | `tsdown` |
| `packages/constants` | `@plane/constants` | Application-wide constant values | `tsdown` |
| `packages/utils` | `@plane/utils` | General-purpose helper functions | `tsdown` |
| `packages/editor` | `@plane/editor` | Tiptap-based rich text editor | `tsc && tsdown` |
| `packages/i18n` | `@plane/i18n` | Internationalization utilities | `tsdown` |
| `packages/shared-state` | `@plane/shared-state` | MobX observable state shared across apps | `tsdown` |
| `packages/services` | `@plane/services` | Axios-based API client classes | `tsdown` |
| `packages/logger` | `@plane/logger` | Winston-based logging utilities | `tsdown` |
| `packages/typescript-config` | `@plane/typescript-config` | Shared `tsconfig.json` presets | _(config only)_ |

Sources: [packages/types/package.json:2-3](), [packages/hooks/package.json:2-5](), [packages/constants/package.json:2-3](), [packages/utils/package.json:2-5](), [packages/editor/package.json:2-5](), [packages/i18n/package.json:2-5](), [packages/shared-state/package.json:2-5](), [packages/services/package.json:2-3](), [packages/logger/package.json:2-5]()

---

## Internal Dependency Graph

All packages are acyclic. `@plane/types` and `@plane/hooks` are the root nodes — they have no internal dependencies. All other packages build on top of them.

Package dependency graph (internal `@plane/*` packages only):

```mermaid
graph LR
    types["@plane/types"]
    hooks["@plane/hooks"]
    constants["@plane/constants"]
    utils["@plane/utils"]
    editor["@plane/editor"]
    i18n["@plane/i18n"]
    shared_state["@plane/shared-state"]
    logger["@plane/logger"]
    services["@plane/services"]

    constants --> types
    utils --> types
    utils --> constants
    editor --> types
    editor --> hooks
    editor --> constants
    editor --> utils
    i18n --> utils
    shared_state --> types
    shared_state --> constants
    shared_state --> utils
    services --> types
    services --> constants
```

Sources: [packages/editor/package.json:40-46](), [packages/utils/package.json:26-28](), [packages/i18n/package.json:28-34](), [packages/shared-state/package.json:25-28](), [packages/constants/package.json:24-26](), [packages/services/package.json:25-27]()

---

## Build Tooling

Every buildable package uses `tsdown` as its bundler, configured per-package. The `@plane/editor` package runs `tsc` before `tsdown` to perform an explicit type-check pass during builds [packages/editor/package.json:26-27]().

All packages emit ESM modules (`"type": "module"`) into a local `dist/` directory. Consumers import via the `exports` field. The standard shape is:

```json
"exports": {
  ".": "./dist/index.js",
  "./package.json": "./package.json"
}
```

`@plane/editor` additionally exports stylesheet and specialized entry points [packages/editor/package.json:18-25]():

```json
"exports": {
  ".": "./dist/index.js",
  "./lib": "./dist/lib.js",
  "./server": "./dist/server.js",
  "./styles.css": "./dist/styles/index.css"
}
```

The per-package `dev` script runs `tsdown --watch`, which Turborepo runs in parallel across all packages during local development [packages/editor/package.json:28-28](), [packages/utils/package.json:17-17]().

Sources: [packages/editor/package.json:18-28](), [packages/types/package.json:10-16](), [packages/utils/package.json:11-17](), [packages/hooks/package.json:11-17](), [packages/logger/package.json:11-17]()

---

## Shared Configuration Packages

The `@plane/typescript-config` package serves as a configuration carrier and is not compiled, providing TypeScript configuration presets consumed by all other packages and apps as a `devDependency` [packages/typescript-config/package.json:1-12]().

Sources: [packages/typescript-config/package.json:1-12]()

---

## Package Summaries

The sections below give a brief description of each package's role. Detailed documentation is in the linked child pages.

### `@plane/types`
Contains all shared TypeScript interfaces and type aliases used across the entire frontend codebase. Has no runtime code — only type definitions [packages/types/package.json:1-36](). For details, see [Type System and Constants](#3.6).

### `@plane/hooks`
Exports reusable React hooks that do not depend on any other internal package [packages/hooks/package.json:5-27](). Consumed directly across multiple applications.

### `@plane/constants`
Exports constant values (enums, lookup maps, static configuration arrays) that are derived from or typed by `@plane/types` [packages/constants/package.json:24-26](). For details, see [Type System and Constants](#3.6).

### `@plane/utils`
Exports general-purpose helper functions. Notably includes HTML-to-Markdown conversion utilities (using `unified`, `rehype-parse`, `remark-stringify`), color utilities via `chroma-js`, and HTML sanitization via `sanitize-html` [packages/utils/package.json:25-44](). For details, see [Utility Library](#3.10).

### `@plane/editor`
The Tiptap-based rich text editor [packages/editor/package.json:5-12](). Integrates `@hocuspocus/provider` and `yjs` for real-time collaboration [packages/editor/package.json:40-84](). For details, see [Rich Text Editor](#3.4) and [Real-time Collaboration](#3.5).

### `@plane/services`
Axios-based service classes that wrap calls to the Plane API [packages/services/package.json:25-30](). For details, see [Services and API Clients](#3.8).

### `@plane/i18n`
Internationalization utilities. Uses `i18next` and `react-i18next` for message localization and management [packages/i18n/package.json:28-34](). For details, see [Internationalization](#3.7).

### `@plane/shared-state`
MobX-based observable state trees shared across applications [packages/shared-state/package.json:25-34](). For details, see [State Management](#3.9).

### `@plane/logger`
Winston-based structured logger [packages/logger/package.json:2-28](). Uses `express-winston` middleware for server-side logging [packages/logger/package.json:26-26]().

Sources: [packages/types/package.json:1-36](), [packages/hooks/package.json:5-27](), [packages/constants/package.json:24-26](), [packages/utils/package.json:25-44](), [packages/editor/package.json:5-84](), [packages/services/package.json:25-30](), [packages/i18n/package.json:28-34](), [packages/shared-state/package.json:25-34](), [packages/logger/package.json:2-28]()

---

## Package Topology at a Glance

Mapping of packages to their source paths and entry points:

```mermaid
graph TD
    subgraph "packages/"
        types_pkg["@plane/types\npackages/types"]
        hooks_pkg["@plane/hooks\npackages/hooks"]
        constants_pkg["@plane/constants\npackages/constants"]
        utils_pkg["@plane/utils\npackages/utils"]
        editor_pkg["@plane/editor\npackages/editor"]
        i18n_pkg["@plane/i18n\npackages/i18n"]
        shared_state_pkg["@plane/shared-state\npackages/shared-state"]
        logger_pkg["@plane/logger\npackages/logger"]
        services_pkg["@plane/services\npackages/services"]
    end

    constants_pkg --> types_pkg
    utils_pkg --> types_pkg
    editor_pkg --> hooks_pkg
    shared_state_pkg --> utils_pkg
    i18n_pkg --> utils_pkg
    services_pkg --> constants_pkg
```

Sources: [packages/types/package.json](), [packages/constants/package.json](), [packages/utils/package.json](), [packages/editor/package.json](), [packages/services/package.json]()

---

# Page: Package Overview

# Package Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codemods/package.json](packages/codemods/package.json)
- [packages/constants/package.json](packages/constants/package.json)
- [packages/decorators/package.json](packages/decorators/package.json)
- [packages/editor/package.json](packages/editor/package.json)
- [packages/hooks/package.json](packages/hooks/package.json)
- [packages/i18n/package.json](packages/i18n/package.json)
- [packages/logger/package.json](packages/logger/package.json)
- [packages/services/package.json](packages/services/package.json)
- [packages/shared-state/package.json](packages/shared-state/package.json)
- [packages/types/package.json](packages/types/package.json)
- [packages/typescript-config/package.json](packages/typescript-config/package.json)
- [packages/utils/package.json](packages/utils/package.json)

</details>



## Purpose and Scope

This document provides a comprehensive overview of all shared packages in the Plane monorepo located in the `packages/` directory. These packages contain reusable code that is consumed by the main applications (`web`, `admin`, `space`, `live`). Each package is versioned independently as a workspace package using pnpm, built primarily with `tsdown`, and follows TypeScript-first development practices.

For detailed documentation on specific packages, see:
- UI components and design system: [Propel Design System](#3.2)
- UI Component Library: [UI Component Library](#3.3)
- Rich text editor implementation: [Rich Text Editor](#3.4)
- Real-time collaboration features: [Real-time Collaboration](#3.5)
- Type definitions and constants: [Type System and Constants](#3.6)
- Internationalization system: [Internationalization](#3.7)
- API client implementation: [Services and API Clients](#3.8)

---

## Package Inventory

The monorepo contains shared packages organized by function:

| Package | Description | Entry Point | Build Tool |
|---------|-------------|-------------|------------|
| `@plane/editor` | Tiptap-based rich text editor with collaboration support [packages/editor/package.json:2-5]() | `./dist/index.js` [packages/editor/package.json:15]() | tsdown [packages/editor/package.json:27]() |
| `@plane/utils` | Helper functions and utility modules [packages/utils/package.json:5]() | `./dist/index.js` [packages/utils/package.json:8]() | tsdown [packages/utils/package.json:16]() |
| `@plane/types` | Shared TypeScript type definitions and interfaces | `./dist/index.mjs` [packages/types/package.json:7]() | tsdown [packages/types/package.json:16]() |
| `@plane/constants` | Application-wide constants and enumerations | `./dist/index.mjs` [packages/constants/package.json:7]() | tsdown [packages/constants/package.json:16]() |
| `@plane/services` | Axios-based API client services [packages/services/package.json:28]() | `./dist/index.js` [packages/services/package.json:7]() | tsdown [packages/services/package.json:15]() |
| `@plane/logger` | Winston-based logging utilities [packages/logger/package.json:5](), [packages/logger/package.json:27]() | `./dist/index.mjs` [packages/logger/package.json:8]() | tsdown [packages/logger/package.json:16]() |
| `@plane/hooks` | Reusable React hooks [packages/hooks/package.json:5]() | `./dist/index.js` [packages/hooks/package.json:8]() | tsdown [packages/hooks/package.json:16]() |
| `@plane/shared-state` | MobX stores for application state management [packages/shared-state/package.json:5](), [packages/shared-state/package.json:30]() | `./dist/index.js` [packages/shared-state/package.json:8]() | tsdown [packages/shared-state/package.json:16]() |
| `@plane/i18n` | Internationalization with i18next [packages/i18n/package.json:5](), [packages/i18n/package.json:29]() | `./dist/index.js` [packages/i18n/package.json:8]() | tsdown [packages/i18n/package.json:17]() |
| `@plane/decorators` | Controller and route decorators for Express.js [packages/decorators/package.json:5]() | `./dist/index.mjs` [packages/decorators/package.json:8]() | tsdown [packages/decorators/package.json:16]() |
| `@plane/codemods` | Codemod scripts for codebase refactoring [packages/codemods/package.json:1-9]() | N/A | vitest [packages/codemods/package.json:6]() |
| `@plane/typescript-config` | Shared TypeScript configurations [packages/typescript-config/package.json:1-12]() | `package.json` [packages/typescript-config/package.json:6-11]() | N/A (config) |

**Sources:** [packages/editor/package.json:1-36](), [packages/utils/package.json:1-24](), [packages/types/package.json:1-23](), [packages/constants/package.json:1-23](), [packages/services/package.json:1-24](), [packages/logger/package.json:1-24](), [packages/hooks/package.json:1-24](), [packages/shared-state/package.json:1-24](), [packages/i18n/package.json:1-27](), [packages/decorators/package.json:1-24](), [packages/codemods/package.json:1-17](), [packages/typescript-config/package.json:1-12]()

---

## Package Dependency Graph

Title: "Package Dependency Relationships"
```mermaid
graph TB
    subgraph "Foundation_Layer"
        TYPES["@plane/types"]
        TS_CONFIG["@plane/typescript-config"]
    end
    
    subgraph "Core_Utilities"
        CONSTANTS["@plane/constants"]
        UTILS["@plane/utils"]
        HOOKS["@plane/hooks"]
        LOGGER["@plane/logger"]
        DECORATORS["@plane/decorators"]
    end
    
    subgraph "State_and_Data_Layer"
        SERVICES["@plane/services"]
        SHARED_STATE["@plane/shared-state"]
        I18N["@plane/i18n"]
    end
    
    subgraph "UI_Component_Layer"
        EDITOR["@plane/editor"]
    end
    
    CONSTANTS --> TYPES
    UTILS --> CONSTANTS
    UTILS --> TYPES
    
    SERVICES --> CONSTANTS
    SERVICES --> TYPES
    
    SHARED_STATE --> CONSTANTS
    SHARED_STATE --> TYPES
    SHARED_STATE --> UTILS
    
    EDITOR --> CONSTANTS
    EDITOR --> HOOKS
    EDITOR --> TYPES
    EDITOR --> UTILS
```

**Diagram: Package Dependency Relationships**

This diagram shows how packages depend on each other. The Foundation Layer (`@plane/types`) has minimal internal dependencies [packages/types/package.json:24-35](). Core Utilities build on the foundation (`@plane/constants` depends on `@plane/types` [packages/constants/package.json:25]()). The State & Data Layer manages application data using `axios` (`@plane/services` [packages/services/package.json:27-28]()) and `mobx` (`@plane/shared-state` [packages/shared-state/package.json:27-30]()). The UI Component Layer includes `@plane/editor`, which depends on hooks, types, constants, and utilities [packages/editor/package.json:43-46]().

**Sources:** [packages/editor/package.json:43-46](), [packages/utils/package.json:27-28](), [packages/services/package.json:26-27](), [packages/shared-state/package.json:26-28](), [packages/constants/package.json:25]()

---

## Package Build Configuration

All packages use `tsdown` as the primary build tool [packages/editor/package.json:27](), [packages/utils/package.json:16](), [packages/types/package.json:16](), [packages/constants/package.json:16](), [packages/services/package.json:15](), [packages/logger/package.json:16](), [packages/hooks/package.json:16](), [packages/shared-state/package.json:16](), [packages/i18n/package.json:17](), [packages/decorators/package.json:16](). The build process is orchestrated by Turborepo.

### Common Build Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `tsdown --watch --no-clean` | Development mode with file watching [packages/editor/package.json:28](), [packages/utils/package.json:17]() |
| `build` | `tsdown` | Production build [packages/utils/package.json:16]() |
| `check:lint` | `oxlint --max-warnings=... .` | Lint checking using oxlint [packages/editor/package.json:29](), [packages/utils/package.json:18]() |
| `check:types` | `tsc --noEmit` | Type checking [packages/editor/package.json:30](), [packages/utils/package.json:19]() |
| `check:format` | `oxfmt --check .` | Format checking using oxfmt [packages/editor/package.json:31](), [packages/utils/package.json:20]() |
| `clean` | `rm -rf .turbo dist node_modules` | Clean build artifacts [packages/utils/package.json:23]() |

---

## Package Export Patterns

### Single Entry Point Pattern
Used by `@plane/utils`, `@plane/types`, `@plane/constants`, `@plane/services`, `@plane/shared-state`, `@plane/i18n`, and `@plane/hooks`.
```json
"exports": {
  ".": "./dist/index.js",
  "./package.json": "./package.json"
}
```
**Sources:** [packages/types/package.json:10-13](), [packages/utils/package.json:11-14](), [packages/services/package.json:10-13](), [packages/shared-state/package.json:11-14](), [packages/i18n/package.json:11-14](), [packages/hooks/package.json:11-14]()

### Dual and Multi-Entry Export Pattern
Used by `@plane/editor` to export core code, server utilities, and CSS styles [packages/editor/package.json:18-25]().
```json
"exports": {
  ".": "./dist/index.js",
  "./lib": "./dist/lib.js",
  "./server": "./dist/server.js",
  "./package.json": "./package.json",
  "./styles.css": "./dist/styles/index.css",
  "./styles": "./dist/styles/index.css"
}
```
**Sources:** [packages/editor/package.json:18-25]()

---

## Key Package Details

### `@plane/editor` - Rich Text Editor
Tiptap-based collaborative rich text editor [packages/editor/package.json:2-5](). Integrates `yjs` [packages/editor/package.json:84]() and `@hocuspocus/provider` [packages/editor/package.json:40]() for CRDT-based real-time synchronization, along with extensive Tiptap extensions [packages/editor/package.json:47-68]().

### `@plane/shared-state` - State Management
MobX-based state management [packages/shared-state/package.json:30](). Provides domain stores and shared logic for frontend applications, utilizing `zod` [packages/shared-state/package.json:33]() for runtime schema validation.

### `@plane/services` - API Client Services
Axios-based API client library [packages/services/package.json:28]() that standardizes server communication across applications.

### `@plane/utils` - Utility Functions
Helper functions for date manipulation (`date-fns`) [packages/utils/package.json:31](), HTML/Markdown conversion (`unified`, `remark-gfm`, `rehype-parse`) [packages/utils/package.json:32-43](), and HTML sanitization (`sanitize-html`) [packages/utils/package.json:41]().

### `@plane/logger` - Logging
Winston-based logging [packages/logger/package.json:27]() for server-side environments, including `express-winston` middleware [packages/logger/package.json:26]().

**Sources:** [packages/editor/package.json:37-85](), [packages/shared-state/package.json:25-34](), [packages/services/package.json:25-30](), [packages/utils/package.json:25-45](), [packages/logger/package.json:25-28]()

---

# Page: Propel Design System

# Propel Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tailwind-config/index.css](packages/tailwind-config/index.css)
- [packages/tailwind-config/package.json](packages/tailwind-config/package.json)
- [packages/utils/src/theme/color-conversion.ts](packages/utils/src/theme/color-conversion.ts)
- [packages/utils/src/theme/constants.ts](packages/utils/src/theme/constants.ts)
- [packages/utils/src/theme/index.ts](packages/utils/src/theme/index.ts)
- [packages/utils/src/theme/theme-application.ts](packages/utils/src/theme/theme-application.ts)

</details>



The `@plane/propel` package (along with related theming utilities in `@plane/utils` and styling configurations in `@plane/tailwind-config`) is Plane's foundational design system. It provides base UI components, portals, theming primitives, and design tokens. It serves as the lowest-level shared UI layer in the monorepo, offering unstyled or minimally-styled components built on headless UI libraries like `@base-ui-components/react`.

## Architecture Overview

Propel is designed as a headless-first design system, wrapping primitive UI libraries with consistent APIs and Tailwind-based styling utilities. It provides the atomic building blocks that higher-level packages like `@plane/ui` compose into application-specific interfaces.

**Component Dependency Graph**

```mermaid
graph TB
    subgraph "External Dependencies"
        BaseUI["@base-ui-components/react"]
        CVA["class-variance-authority"]
        CMDK["cmdk"]
        Motion["framer-motion"]
        Recharts["recharts"]
        DayPicker["react-day-picker"]
    end
    
    subgraph "Plane Workspace Packages"
        Constants["@plane/constants"]
        Types["@plane/types"]
        Utils["@plane/utils"]
    end
    
    subgraph "Propel Components"
        Button["button"]
        Combobox["combobox"]
        Command["command"]
        Dialog["dialog"]
        Charts["charts/*"]
        Tabs["tabs"]
        Icons["icons"]
    end
    
    BaseUI --> Dialog
    BaseUI --> Tabs
    BaseUI --> Combobox
    
    CVA --> Button
    CMDK --> Command
    Recharts --> Charts
    
    Constants --> Charts
    Types --> Charts
    Utils --> Button
```

**Sources:** [packages/propel/tsdown.config.ts:1-53](), [packages/propel/src/button/helper.tsx:8-10](), [packages/propel/src/combobox/combobox.tsx:8](), [packages/propel/src/dialog/root.tsx:8](), [packages/propel/src/charts/bar-chart/root.tsx:10-21]()

## Theming and Design Primitives

The design system implements a dynamic theming engine leveraging the modern **OKLCH** perceptual color space, 14-shade palette systems, and automated theme inversion for dark/light modes. Theme variables and core animations are injected via `@makeplane/propel/styles` and consumed across applications via `@plane/tailwind-config`.

### Color System and OKLCH Conversion
Color utilities in `@plane/utils` convert hex strings into perceptually uniform OKLCH coordinates using `chroma-js` [packages/utils/src/theme/color-conversion.ts:9-53](). Relative luminance and perceptual brightness calculations (using ITU-R BT.709 coefficients) ensure high contrast and accessible text rendering over colored backgrounds [packages/utils/src/theme/color-conversion.ts:147-176]().

### Custom Theme Application
Dynamic runtime themes are applied directly to the root `<html>` element via `applyCustomTheme()`, which calculates brand and neutral palettes, handles dark mode inversion, sets alpha channels (`--alpha-white-*` and `--alpha-black-*`), and updates editor canvas backgrounds [packages/utils/src/theme/theme-application.ts:94-144]().

**Theme Application Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPicksColor["User selects brand & neutral colors"]
        UserTogglesMode["User switches light/dark mode"]
    end

    subgraph "Code Entity Space"
        ApplyTheme["applyCustomTheme (theme-application.ts)"]
        HexToOKLCH["hexToOKLCH (color-conversion.ts)"]
        GenPalettes["generateThemePalettes"]
        Invert["invertPalette (theme-inversion.ts)"]
        CSSProps["documentElement.style.setProperty"]
    end

    UserPicksColor --> ApplyTheme
    UserTogglesMode --> ApplyTheme
    ApplyTheme --> HexToOKLCH
    HexToOKLCH --> GenPalettes
    GenPalettes --> Invert
    Invert --> CSSProps
```

**Sources:** [packages/utils/src/theme/theme-application.ts:94-144](), [packages/utils/src/theme/color-conversion.ts:40-53](), [packages/utils/src/theme/constants.ts:22-35]()

### Tailwind and Token Integration
The `@plane/tailwind-config` package consumes Propel's design tokens by importing `@makeplane/propel/styles` into its main CSS entry point [packages/tailwind-config/index.css:1-16](). Custom utility classes for scrollbars, text autofill fixes, and high-contrast borders build directly upon Propel's foundational layer [packages/tailwind-config/index.css:34-135]().

**Sources:** [packages/tailwind-config/index.css:1-146](), [packages/utils/src/theme/theme-application.ts:94-189](), [packages/utils/src/theme/color-conversion.ts:40-176]()

## Core Components

### Button System
The button system uses `class-variance-authority` (CVA) to manage visual states and sizes.

| Variant | Purpose |
| :--- | :--- |
| `primary` | Main call to action, uses `bg-accent-primary`. |
| `secondary` | Secondary actions with `border-strong` and `bg-layer-2`. |
| `error-fill` | Destructive actions with `bg-danger-primary`. |
| `ghost` | Low-emphasis actions with transparent backgrounds. |

**Sources:** [packages/propel/src/button/helper.tsx:10-41]()

### Combobox and Selection
Built on `@base-ui-components/react/combobox`, the `Combobox` supports single and multi-select modes with built-in search filtering.

**Selection Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User types in search"]
        UserSelect["User clicks an option"]
    end

    subgraph "Code Entity Space"
        ComboboxRoot["ComboboxRoot (BaseCombobox.Root)"]
        ComboboxOptions["ComboboxOptions (BaseCombobox.Popup)"]
        InternalSearch["setInternalSearchQuery"]
        FilterLogic["filteredChildren (useMemo)"]
        ValueChange["onValueChange callback"]
    end

    UserAction --> InternalSearch
    InternalSearch --> FilterLogic
    FilterLogic --> ComboboxOptions
    UserSelect --> ValueChange
    ValueChange --> ComboboxRoot
```

**Sources:** [packages/propel/src/combobox/combobox.tsx:66-96](), [packages/propel/src/combobox/combobox.tsx:111-214]()

### Dialog and Modals
The `Dialog` component provides a managed modal experience with configurable widths via the `EDialogWidth` enum.

- **Widths:** Range from `SM` (`max-w-sm`) to `VIIXL` (`7xl`) [packages/propel/src/dialog/root.tsx:13-24]().
- **Positioning:** Supports `center` and `top` alignments [packages/propel/src/dialog/root.tsx:48-52]().

**Sources:** [packages/propel/src/dialog/root.tsx:13-142]()

### Charts and Visualization
Propel wraps `recharts` to provide standardized data visualizations used in Plane Analytics.

**Chart Implementation (BarChart)**

```mermaid
graph TD
    subgraph "Data Input"
        TBarChartProps["TBarChartProps"]
        Data["data: TChartData[]"]
    end

    subgraph "Recharts Integration"
        CoreBarChart["CoreBarChart (recharts)"]
        ResponsiveContainer["ResponsiveContainer"]
        CustomTooltip["CustomTooltip"]
    end

    subgraph "Custom Rendering"
        BarShape["barShapeVariants"]
        Lollipop["CustomBarLollipop"]
        StandardBar["CustomBar"]
    end

    TBarChartProps --> Data
    Data --> CoreBarChart
    CoreBarChart --> BarShape
    BarShape --> Lollipop
    BarShape --> StandardBar
    CoreBarChart --> CustomTooltip
```

**Sources:** [packages/propel/src/charts/bar-chart/root.tsx:28-210](), [packages/propel/src/charts/bar-chart/bar.tsx:187-194]()

## Icon Registry
The design system maintains a centralized `ICON_REGISTRY` that maps semantic names to SVG components. This allows for consistent icon usage across the workspace, projects, and property fields.

- **Workspace Icons:** `workspace.analytics`, `workspace.dashboard`, etc. [packages/propel/src/icons/registry.ts:93-104]()
- **Property Icons:** `property.priority`, `property.state`, `property.due-date`, etc. [packages/propel/src/icons/registry.ts:125-146]()
- **Action Icons:** `action.add`, `action.search`, `action.filter`, etc. [packages/propel/src/icons/registry.ts:148-166]()

**Sources:** [packages/propel/src/icons/registry.ts:86-180]()

## Package Structure and Build

Propel uses a modular export strategy. Each component folder (e.g., `src/button`) has its own entry point defined in the build configuration.

**Build Configuration (tsdown)**
- **Format:** ESM [packages/propel/tsdown.config.ts:41]().
- **DTS:** Generates type definitions [packages/propel/tsdown.config.ts:42]().
- **Styles:** Copies CSS files like `react-day-picker.css` to the distribution folder [packages/propel/tsdown.config.ts:43-50]().

**Sources:** [packages/propel/tsdown.config.ts:1-53]()

## Application Usage
Components are used extensively in the `web` application, such as the `AnalyticsPage` which utilizes `Tabs` and `EmptyStateDetailed`.

- **Tabs Usage:** `Tabs`, `Tabs.List`, `Tabs.Trigger`, and `Tabs.Content` are used to navigate between different analytics views [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:76-116]().
- **Empty State:** `EmptyStateDetailed` is used when no projects exist in a workspace [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:119-133]().

**Sources:** [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:1-141]()

---

# Page: UI Component Library

# UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/app/(all)/(dashboard)/authentication/page.tsx](apps/admin/app/(all)/(dashboard)/authentication/page.tsx)
- [apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx](apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx)
- [apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx](apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx)
- [apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx](apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx)
- [apps/admin/styles/globals.css](apps/admin/styles/globals.css)
- [apps/space/styles/globals.css](apps/space/styles/globals.css)
- [apps/web/styles/globals.css](apps/web/styles/globals.css)
- [packages/tailwind-config/package.json](packages/tailwind-config/package.json)

</details>



## Purpose and Scope

The shared UI and component ecosystem in Plane combines the foundational design primitives from `@makeplane/propel` with application-specific form components, modals, dialogs, and complex widgets found across `apps/admin`, `apps/web`, and `apps/space`. This page documents the shared patterns for forms, inputs, modals, and dropdowns used throughout the codebase.

For base design system components and portals, see [Propel Design System](#3.2). For rich text editing components, see [Rich Text Editor](#3.4). For state management patterns, see [State Management](#3.9).

**Sources:** [apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx:14-21](), [apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx:10-16]()

---

## Package Architecture

### Component Hierarchy and Code Entities

```mermaid
graph TB
    subgraph "Application Layer"
        admin["WorkspaceCreateForm<br/>apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx"]
        email["InstanceEmailForm<br/>apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx"]
        auth["InstanceAuthenticationPage<br/>apps/admin/app/(all)/(dashboard)/authentication/page.tsx"]
    end
    
    subgraph "Propel Design System Components"
        p_button["Button<br/>@makeplane/propel/components/button"]
        p_input["InputField<br/>@makeplane/propel/components/input-field"]
        p_select["Select, SelectTrigger, SelectContent<br/>@makeplane/propel/components/select"]
        p_dialog["Dialog, DialogContent, DialogBody<br/>@makeplane/propel/components/dialog"]
        p_switch["Switch<br/>@makeplane/propel/components/switch"]
    end

    admin --> p_input
    admin --> p_select
    admin --> p_button
    email --> p_select
    auth --> p_switch
```

**Sources:** [apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx:14-16](), [apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx:10-11](), [apps/admin/app/(all)/(dashboard)/authentication/page.tsx:12-12]()

---

## Form Field Components and Validation

Forms across Plane applications leverage `react-hook-form` integrated with `@makeplane/propel` form components like `InputField` and `Select`, alongside validation helpers from `@plane/utils`.

### Workspace Creation Form Example
The workspace creation form (`WorkspaceCreateForm`) demonstrates input validation for workspace names and unique slugs [apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx:109-137]():

```mermaid
graph TD
    subgraph "Form Architecture (WorkspaceCreateForm)"
        RHF["useForm<IWorkspace>()<br/>react-hook-form"]
        Ctrl["Controller<br/>react-hook-form"]
        Input["InputField<br/>@makeplane/propel/components/input-field"]
        ValName["validateWorkspaceName()<br/>@plane/utils"]
        ValSlug["validateSlug()<br/>@plane/utils"]
    end

    RHF --> Ctrl
    Ctrl --> Input
    Input -->|Name Field| ValName
    Input -->|Slug Field| ValSlug
```

- **Validation Rules**: Uses custom validators (`validateWorkspaceName`, `validateSlug`) to enforce naming constraints [apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx:108-137]().
- **State Synchronization**: Automatically derives and sanitizes URL slugs from workspace names on change [apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx:122-125]().

**Sources:** [apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx:10-51](), [apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx:105-166]()

---

## Modal and Dialog Systems

Modals are built on top of robust accessibility primitives provided by `@makeplane/propel/components/dialog`.

### SendTestEmailModal Implementation
The `SendTestEmailModal` component manages asynchronous submission steps, error states, and clean unmounting [apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx:36-70]():

```mermaid
graph LR
    subgraph "Modal Lifecycle"
        Open["Dialog open={isOpen}"] --> Step1["ESendEmailSteps.SEND_EMAIL"]
        Step1 -->|Submit| AsyncCall["InstanceService.sendTestEmail()"]
        AsyncCall -->|Success| StepSucc["ESendEmailSteps.SUCCESS"]
        AsyncCall -->|Failure| StepFail["ESendEmailSteps.FAILED"]
        StepSucc --> Close["onOpenChangeComplete -> resetState()"]
        StepFail --> Close
    end
```

- **Step Management**: Utilizes an internal `ESendEmailSteps` enum to transition between input, success, and error views within the same dialog frame [apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx:28-42]().
- **State Reset**: Clears inputs and resets step states via `onOpenChangeComplete` to prevent stale content rendering during exit animations [apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx:80-82]().

**Sources:** [apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx:28-83](), [apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx:98-121]()

---

## Configuration Selectors and Switches

Complex settings pages (such as instance email configuration and authentication mode management) make heavy use of controlled dropdown selectors and toggle switches.

### Instance Email Configuration Form
The `InstanceEmailForm` combines standard text controllers with custom security dropdown mappings (`EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `NONE`) [apps/email-config-form.tsx:30-34]() to update server settings safely.

| Component | Purpose | Source Reference |
|-----------|---------|------------------|
| `InputField` / `ControllerInput` | Text/password entry for SMTP host, port, user, and credentials | [apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx:15-16](), [apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx:157-167]() |
| `Select` / `SelectTrigger` | Dropdown selector for email security protocols (TLS/SSL/None) | [apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx:173-183]() |
| `Switch` | Boolean toggle for signup and instance authentication modes | [apps/admin/app/(all)/(dashboard)/authentication/page.tsx:136-148]() |

**Sources:** [apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx:30-34](), [apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx:157-191](), [apps/admin/app/(all)/(dashboard)/authentication/page.tsx:136-148]()

---

# Page: Rich Text Editor

# Rich Text Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/constants/package.json](packages/constants/package.json)
- [packages/editor/package.json](packages/editor/package.json)
- [packages/editor/src/index.ts](packages/editor/src/index.ts)
- [packages/hooks/package.json](packages/hooks/package.json)
- [packages/i18n/package.json](packages/i18n/package.json)
- [packages/logger/package.json](packages/logger/package.json)
- [packages/services/package.json](packages/services/package.json)
- [packages/shared-state/package.json](packages/shared-state/package.json)
- [packages/types/package.json](packages/types/package.json)
- [packages/typescript-config/package.json](packages/typescript-config/package.json)
- [packages/utils/package.json](packages/utils/package.json)

</details>



The `@plane/editor` package is Plane's core rich text editing system, providing multiple editor variants built on Tiptap and ProseMirror with optional real-time collaboration via Yjs [packages/editor/package.json:1-102](). This package is shared across all frontend applications and powers features like issue descriptions, comments, and pages.

This page provides an architectural overview of the editor package. For detailed information about editor hooks, types, and the `EditorRefApi`, see [Editor Core and Types](#3.4.1). For documentation of Tiptap extensions and custom plugins, see [Editor Extensions and Plugins](#3.4.2).

Sources: [packages/editor/package.json:1-102](), [packages/editor/src/index.ts:1-29]()

## Package Structure and Variants

The `@plane/editor` package exports four primary editor variants along with core extensions, additional extensions, and helper utilities [packages/editor/src/index.ts:1-29](). 

```mermaid
graph TB
    subgraph "EditorVariants"
        CollabDoc["CollaborativeDocumentEditorWithRef"]
        Doc["DocumentEditorWithRef"]
        RichText["RichTextEditorWithRef"]
        LiteText["LiteTextEditorWithRef"]
    end
    
    subgraph "Exports"
        IndexTs["packages/editor/src/index.ts"]
        CoreExt["CORE_EXTENSIONS"]
        AddExt["ADDITIONAL_EXTENSIONS"]
    end
    
    CollabDoc --> IndexTs
    Doc --> IndexTs
    RichText --> IndexTs
    LiteText --> IndexTs
    CoreExt --> IndexTs
    AddExt --> IndexTs
```

**Editor Variant Comparison**

| Variant | Use Case | Collaboration | History | Key Features |
|---------|----------|---------------|---------|--------------|
| `CollaborativeDocumentEditorWithRef` | Pages with multi-user editing | ✅ Yjs + Hocuspocus | ❌ Disabled | Title editor, side menu, cursors [packages/editor/src/index.ts:1-29]() |
| `DocumentEditorWithRef` | Single-user documents | ❌ None | ✅ Enabled | Title editor, side menu, full formatting [packages/editor/src/index.ts:1-29]() |
| `RichTextEditorWithRef` | Issue descriptions | ❌ None | ✅ Enabled | Side menu, bubble menu, drag-drop [packages/editor/src/index.ts:1-29]() |
| `LiteTextEditorWithRef` | Comments, quick notes | ❌ None | ✅ Enabled | Minimal UI, enter-to-submit [packages/editor/src/index.ts:1-29]() |

Sources: [packages/editor/src/index.ts:1-29](), [packages/editor/package.json:1-102]()

## Technology Stack

The editor is built on the Tiptap framework, utilizing ProseMirror for document management, Yjs for conflict-free resolution, and specialized plugins for markdown serialization and syntax highlighting [packages/editor/package.json:37-85]().

```mermaid
graph TB
    subgraph "TechStack"
        PlaneEditor["@plane/editor"]
        TiptapReact["@tiptap/react"]
        TiptapCore["@tiptap/core"]
        ProseMirror["ProseMirror"]
        YjsDoc["Yjs Y.Doc"]
        Hocuspocus["@hocuspocus/provider"]
    end
    
    PlaneEditor --> TiptapReact
    TiptapReact --> TiptapCore
    TiptapCore --> ProseMirror
    PlaneEditor --> Hocuspocus
    Hocuspocus --> YjsDoc
```

**Key Dependencies**

| Package | Purpose |
|---------|---------|
| `@tiptap/core` | Core editor framework built on ProseMirror [packages/editor/package.json:47-47]() |
| `@tiptap/react` | React bindings for Tiptap [packages/editor/package.json:65-65]() |
| `yjs` | CRDT for conflict-free collaboration [packages/editor/package.json:84-84]() |
| `@hocuspocus/provider` | WebSocket provider for Yjs sync [packages/editor/package.json:40-40]() |
| `tiptap-markdown` | Markdown serialization support [packages/editor/package.json:80-80]() |

Sources: [packages/editor/package.json:37-85](), [packages/editor/src/index.ts:1-29]()

## Core Architecture and Types

The core architecture revolves around React forward-ref wrappers, custom hooks managing the Tiptap editor lifecycle, and an imperative `EditorRefApi` interface [packages/editor/src/index.ts:1-29]().

For a deep dive into editor hooks, lifecycle methods, typing definitions, and component architecture, see [Editor Core and Types](#3.4.1).

Sources: [packages/editor/src/index.ts:1-29](), [packages/editor/package.json:1-102]()

## Extension System and Plugins

The editor utilizes a modular extension system combining `CORE_EXTENSIONS` and `ADDITIONAL_EXTENSIONS` to support rich formatting, tables, task lists, mentions, emojis, and trailing nodes [packages/editor/src/index.ts:22-29]().

For details on custom Tiptap extensions, menus, drag-and-drop behavior, and CSS styling variables, see [Editor Extensions and Plugins](#3.4.2).

Sources: [packages/editor/src/index.ts:22-29](), [packages/editor/package.json:37-85]()

---

# Page: Editor Core and Types

# Editor Core and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/editor/src/hooks/__tests__/use-yjs-setup.test.ts](packages/editor/src/hooks/__tests__/use-yjs-setup.test.ts)
- [packages/editor/src/hooks/use-yjs-setup.ts](packages/editor/src/hooks/use-yjs-setup.ts)
- [packages/editor/src/index.ts](packages/editor/src/index.ts)

</details>



This page documents the foundational TypeScript types, core React hooks, and base component primitives that make up `@plane/editor`. It covers `IEditorProps`, `EditorRefApi`, `TEditorCommands`, the `useEditor`, `useCollaborativeEditor`, `useTitleEditor`, and `useYjsSetup` hooks, the base rendering component stack, and the CSS variable system.

For the extension and plugin layer built on top of this core, see [Editor Extensions and Plugins](#3.4.2). For real-time collaboration infrastructure (`HocuspocusProvider`, Yjs), see [Real-time Collaboration](#3.5). For the overall editor architecture and editor variants, see [Rich Text Editor](#3.4).

---

## Type System Overview

All shared types are defined in `packages/editor/src/core/types/editor.ts` and hook-specific types in `packages/editor/src/core/types/hook.ts`. These are re-exported from the package root at `packages/editor/src/index.ts`.

Title to Code Entity Mapping:
```mermaid
graph TD
  IEditorProps["IEditorProps"]
  IRichTextEditorProps["IRichTextEditorProps"]
  ILiteTextEditorProps["ILiteTextEditorProps"]
  ICollaborativeDocumentEditorProps["ICollaborativeDocumentEditorProps"]
  IDocumentEditorProps["IDocumentEditorProps"]
  TEditorHookProps["TEditorHookProps"]
  TCollaborativeEditorHookProps["TCollaborativeEditorHookProps"]
  CoreEditorRefApi["CoreEditorRefApi"]
  EditorRefApi["EditorRefApi"]
  EditorTitleRefApi["EditorTitleRefApi"]
  TEditorCommands["TEditorCommands"]

  IEditorProps --> IRichTextEditorProps
  IEditorProps --> ILiteTextEditorProps
  IEditorProps --> ICollaborativeDocumentEditorProps
  IEditorProps --> IDocumentEditorProps

  IEditorProps --> TEditorHookProps
  ICollaborativeDocumentEditorProps --> TCollaborativeEditorHookProps

  CoreEditorRefApi --> EditorRefApi
  EditorRefApi --> EditorTitleRefApi

  TEditorCommands --> IEditorProps
```
Sources: [packages/editor/src/core/types/editor.ts:40-232](), [packages/editor/src/core/types/hook.ts:1-69]()

---

## `TEditorCommands`

`TEditorCommands` is a string union that enumerates every command the editor can execute. It is the shared vocabulary between toolbars, bubble menus, and the `EditorRefApi`.

[packages/editor/src/core/types/editor.ts:40-69]()

| Command | Description |
|---|---|
| `text`, `h1`…`h6` | Block type switching |
| `bold`, `italic`, `underline`, `strikethrough` | Inline marks |
| `bulleted-list`, `numbered-list`, `to-do-list` | List blocks |
| `quote`, `code` | Block quote and code |
| `table`, `image`, `divider`, `link` | Rich block elements |
| `text-color`, `background-color`, `text-align` | Text styling |
| `callout`, `attachment`, `emoji`, `external-embed`, `issue-embed` | Extended blocks |

Commands that require additional parameters (e.g. a color value, a URL, an alignment direction) declare their required props in `TCommandExtraProps`, keyed by command name. The utility type `TCommandWithProps<T>` resolves the extra-props type for any given `T extends TEditorCommands`.

[packages/editor/src/core/types/editor.ts:71-96]()

Sources: [packages/editor/src/core/types/editor.ts:40-96]()

---

## `IEditorProps`

`IEditorProps` is the primary props interface consumed by all editor variants. All variant-specific props types (`IRichTextEditorProps`, `ILiteTextEditorProps`, etc.) extend or are aliased from it.

[packages/editor/src/core/types/editor.ts:155-211]()

Key fields:

| Prop | Type | Purpose |
|---|---|---|
| `id` | `string` | Stable editor identifier; also used for SWR sync |
| `initialValue` | `string` | Initial HTML or JSON content |
| `value` | `string \| null` | Live-synced external value (SWR pattern) |
| `editable` | `boolean` | Toggles between editable and read-only |
| `fileHandler` | `TFileHandler` | Upload, duplicate, delete, and asset-status callbacks |
| `mentionHandler` | `TMentionHandler` | Search callback and render component for `@mentions` |
| `disabledExtensions` | `TExtensions[]` | Extensions to exclude at runtime |
| `flaggedExtensions` | `TExtensions[]` | Extensions treated as feature-flagged |
| `forwardedRef` | `MutableRefObject<EditorRefApi \| null>` | Imperative handle ref |
| `onChange` | `(json, html, opts?) => void` | Called on every editor update |
| `getEditorMetaData` | `(html) => TCustomComponentsMetaData` | Extracts embedded entity metadata from HTML |
| `extendedEditorProps` | `IEditorPropsExtended` | Edition-specific (CE/EE) extended props |
| `displayConfig` | `TDisplayConfig` | Font size, font style, wide/narrow layout |

`ICollaborativeDocumentEditorProps` omits `initialValue`, `onEnterKeyPress`, and `value` (content is sourced from the Yjs document), and adds `realtimeConfig`, `user`, `serverHandler`, `titleRef`, and `updatePageProperties`.

Sources: [packages/editor/src/core/types/editor.ts:155-232]()

---

## `EditorRefApi` / `CoreEditorRefApi`

`EditorRefApi` is the imperative handle exposed via `React.forwardRef`. Consumers hold a `React.MutableRefObject<EditorRefApi | null>` and call methods on it from outside the editor.

`CoreEditorRefApi` defines the base methods; `EditorRefApi` extends it with `TExtendedEditorRefApi` (edition-level additions). `EditorTitleRefApi` is aliased to `EditorRefApi` and is used for the separate title editor in collaborative documents.

[packages/editor/src/core/types/editor.ts:108-152]()

**Selected methods:**

| Method | Purpose |
|---|---|
| `executeMenuItemCommand({ itemKey, ...extraProps })` | Dispatch any `TEditorCommands` command |
| `isMenuItemActive({ itemKey, ...extraProps })` | Query active state of a command |
| `getDocument()` | Returns `{ binary, html, json }` snapshot |
| `getDocumentInfo()` | Returns `{ characters, paragraphs, words }` |
| `getHeadings()` | Returns `IMarking[]` (heading list for TOC) |
| `getMarkDown()` | Serializes current content to Markdown |
| `setEditorValue(content, emitUpdate?)` | Programmatic content replace |
| `insertText(html, insertOnNextLine?)` | Insert HTML at cursor |
| `focus(position)` | Focus editor at given position |
| `blur()` | Remove focus |
| `undo()` / `redo()` | History navigation |
| `scrollSummary(marking)` | Scroll to heading by `IMarking` |
| `onHeadingChange(cb)` | Subscribe to heading list changes |
| `onStateChange(cb)` | Subscribe to transaction events |
| `onDocumentInfoChange(cb)` | Subscribe to word/paragraph/character count changes |
| `setProviderDocument(value)` | Load Yjs binary state (fallback sync) |
| `emitRealTimeUpdate(action)` | Broadcast a server-side action event |
| `listenToRealTimeUpdate()` | Subscribe to server-side action events |

Sources: [packages/editor/src/core/types/editor.ts:108-152]()

---

## Hook Types: `TEditorHookProps` and `TCollaborativeEditorHookProps`

These types decouple the public component props from the internal hook interface.

`TEditorHookProps` is a subset of `IEditorProps` plus:
- `enableHistory: boolean` — whether to register the Tiptap history extension
- `initialValue?: Content` — typed as Tiptap `Content` internally
- `provider?: HocuspocusProvider` — optional; wired in for collaborative mode

`TCollaborativeEditorHookProps` additionally picks `dragDropEnabled`, `realtimeConfig`, `serverHandler`, `user`, `titleRef`, and `updatePageProperties`.

Sources: [packages/editor/src/core/types/hook.ts:1-69]()

---

## Core Hooks

### `useEditor`

`useEditor` is the primary internal hook. It wraps Tiptap's `useEditor`, assembles `CoreEditorExtensions`, wires up external lifecycle callbacks, and exposes the imperative `EditorRefApi` via `useImperativeHandle`.

[packages/editor/src/core/hooks/use-editor.ts:25-163]()

**Initialization flow:**

```mermaid
sequenceDiagram
  participant Component as "Component"
  participant useEditor as "useEditor"
  participant useTiptapEditor as "useTiptapEditor"
  participant CoreEditorExtensions as "CoreEditorExtensions"
  participant getEditorRefHelpers as "getEditorRefHelpers"

  Component->>useEditor: "props (TEditorHookProps)"
  useEditor->>CoreEditorExtensions: "disabledExtensions, fileHandler, mentionHandler"
  CoreEditorExtensions-->>useEditor: "Extensions[]"
  useEditor->>useTiptapEditor: "extensions, content, editorProps, callbacks"
  useTiptapEditor-->>useEditor: "Editor instance"
  useEditor->>getEditorRefHelpers: "editor, getEditorMetaData, provider"
  getEditorRefHelpers-->>useEditor: "EditorRefApi impl"
  useEditor->>Component: "Editor instance or null"
```

Key behaviours inside `useEditor`:

- **SWR sync**: A `useEffect` on `[editor, value, id]` calls `editor.commands.setContent(value)` when `value` prop changes, preserving the selection position. It skips the update if an upload is in progress (`editor.storage.utility.uploadInProgress`) [packages/editor/src/core/hooks/use-editor.ts:103-124]().
- **Asset sync**: A `useEditorState` selector tracks `editor.storage.utility.assetsList`; changes trigger the `onAssetChange` callback [packages/editor/src/core/hooks/use-editor.ts:134-145]().
- **History**: `enableHistory` is forwarded to `CoreEditorExtensions` and controls whether the StarterKit history extension is registered. Collaborative editors pass `enableHistory: false` since Yjs manages history [packages/editor/src/core/hooks/use-collaborative-editor.ts:119-119]().
- **Migration detection**: The `onUpdate` handler reads `transaction.getMeta("uniqueIdOnlyChange")` to distinguish migration-only transactions and passes the flag to `onChange` [packages/editor/src/core/hooks/use-editor.ts:91-95]().

Sources: [packages/editor/src/core/hooks/use-editor.ts:1-163]()

---

### `useCollaborativeEditor`

`useCollaborativeEditor` builds on `useEditor` by composing collaboration-specific extensions and wiring up a separate title editor.

[packages/editor/src/core/hooks/use-collaborative-editor.ts:40-213]()

```mermaid
graph TD
  useCollaborativeEditor["useCollaborativeEditor"]
  useEditor["useEditor"]
  useTitleEditor["useTitleEditor"]
  useEditorNavigation["useEditorNavigation"]
  Collaboration["Collaboration Extension"]
  SideMenuExtension["SideMenuExtension"]
  HeadingListExtension["HeadingListExtension"]
  DocumentEditorAdditionalExtensions["DocumentEditorAdditionalExtensions"]

  useCollaborativeEditor --> useEditor
  useCollaborativeEditor --> useTitleEditor
  useCollaborativeEditor --> useEditorNavigation
  useEditor --> Collaboration
  useEditor --> SideMenuExtension
  useEditor --> HeadingListExtension
  useEditor --> DocumentEditorAdditionalExtensions
```

Notable details:
- The Tiptap `Collaboration` extension is configured twice: once with `field: "default"` for the body editor [packages/editor/src/core/hooks/use-collaborative-editor.ts:80-83](), once with `field: "title"` for the title editor [packages/editor/src/core/hooks/use-collaborative-editor.ts:167-170](). Both operate on `provider.document` (same Yjs `Y.Doc`).
- Extensions are memoized via `useMemo` to prevent unnecessary Tiptap re-instantiation [packages/editor/src/core/hooks/use-collaborative-editor.ts:73-108]().
- `useEditorNavigation` wires keyboard navigation between the title editor and the body editor (e.g. pressing `Enter` in the title moves focus to the body) [packages/editor/src/core/hooks/use-collaborative-editor.ts:70-70]().
- The hook returns `{ editor, titleEditor }` [packages/editor/src/core/hooks/use-collaborative-editor.ts:208-211]().

Sources: [packages/editor/src/core/hooks/use-collaborative-editor.ts:1-213]()

---

### `useTitleEditor`

`useTitleEditor` creates a minimal single-paragraph Tiptap editor for the document title, backed by the same Yjs document as the body editor but via a separate field.

[packages/editor/src/core/hooks/use-title-editor.ts:40-97]()

- Uses `TitleExtensions` (a restricted extension set) plus a `Placeholder` configured to display `"Untitled"`.
- Exposes `EditorTitleRefApi` via `useImperativeHandle`, including a `clearEditor` override that sets the skip-file-deletion meta before clearing [packages/editor/src/core/hooks/use-title-editor.ts:78-83]().
- The `onUpdate` callback calls `updatePageProperties` on every keystroke, enabling server-side title sync [packages/editor/src/core/hooks/use-title-editor.ts:63-68]().

Sources: [packages/editor/src/core/hooks/use-title-editor.ts:1-97]()

---

### `useYjsSetup`

`useYjsSetup` manages the lower-level WebSocket and IndexedDB synchronization state through `HocuspocusProvider`.

[packages/editor/src/hooks/use-yjs-setup.ts:36-182]()

- Manages connection lifecycle stages: `initial`, `connecting`, `reconnecting`, `awaiting-sync`, `synced`, and `disconnected`.
- Listens to stateless server payloads to intercept custom signals such as `force_close` (e.g., `document_too_large` or `admin_request`), terminating reconnection loops when explicit close codes apply [packages/editor/src/hooks/use-yjs-setup.ts:132-169]().

Sources: [packages/editor/src/hooks/use-yjs-setup.ts:1-382]()

---

## Component Hierarchy

All public editor components are thin React wrappers around the hooks. They share a common rendering stack.

Component Tree to Code Entity Space:
```mermaid
graph TD
  CollaborativeDocumentEditorWithRef["CollaborativeDocumentEditorWithRef"]
  DocumentEditorWithRef["DocumentEditorWithRef"]
  LiteTextEditorWithRef["LiteTextEditorWithRef"]

  CollaborationProvider["CollaborationProvider"]
  CollaborativeDocumentEditorInner["CollaborativeDocumentEditorInner"]
  PageRenderer["PageRenderer"]
  EditorContainer["EditorContainer"]
  EditorContentWrapper["EditorContentWrapper"]
  EditorContent["EditorContent"]
  EditorBubbleMenu["EditorBubbleMenu"]
  BlockMenu["BlockMenu"]

  CollaborativeDocumentEditorWithRef --> CollaborationProvider
  CollaborationProvider --> CollaborativeDocumentEditorInner
  CollaborativeDocumentEditorInner --> PageRenderer

  DocumentEditorWithRef --> PageRenderer
  PageRenderer --> EditorContainer
  EditorContainer --> EditorContentWrapper
  EditorContentWrapper --> EditorContent

  LiteTextEditorWithRef --> EditorContainer
  EditorContainer --> EditorContentWrapper

  PageRenderer --> EditorBubbleMenu
  PageRenderer --> BlockMenu
```
Sources: [packages/editor/src/core/components/editors/editor-container.tsx:1-185](), [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:1-169](), [packages/editor/src/core/components/editors/document/editor.tsx:1-120](), [packages/editor/src/core/components/editors/document/page-renderer.tsx:1-122]()

---

### `EditorContainer`

[packages/editor/src/core/components/editors/editor-container.tsx:35-185]()

The outermost DOM wrapper. Responsibilities:
- Applies display config classes (font size, font style, line spacing) as CSS class names on the container `div` [packages/editor/src/core/components/editors/editor-container.tsx:171-178]().
- Handles click-outside-to-focus: clicking the container below any content inserts a trailing paragraph if the last node is not one [packages/editor/src/core/components/editors/editor-container.tsx:111-154]().
- Handles `mouseLeave` to hide the side drag menu [packages/editor/src/core/components/editors/editor-container.tsx:156-161]().
- Scrolls to a URL fragment (`#nodeId`) on mount, waiting for the provider to sync if in collaborative mode [packages/editor/src/core/components/editors/editor-container.tsx:81-109]().

Sources: [packages/editor/src/core/components/editors/editor-container.tsx:35-185]()

---

### `PageRenderer`

[packages/editor/src/core/components/editors/document/page-renderer.tsx:44-122]()

Used exclusively by the document editor variants. It renders:
1. **Title editor** (if `titleEditor` is provided): wrapped in an `EditorContainer` with class `page-title-editor` [packages/editor/src/core/components/editors/document/page-renderer.tsx:72-89]().
2. **Body editor**: `EditorContainer` → `EditorContentWrapper` [packages/editor/src/core/components/editors/document/page-renderer.tsx:90-117]().
3. **`EditorBubbleMenu`** and **`BlockMenu`**: conditionally rendered when editable and not a touch device [packages/editor/src/core/components/editors/document/page-renderer.tsx:102-116]().

Sources: [packages/editor/src/core/components/editors/document/page-renderer.tsx:44-122]()

---

### `CollaborativeDocumentEditorWithRef`

[packages/editor/src/core/components/editors/document/collaborative-editor.tsx:141-169]()

The outermost collaborative editor component. It:
1. Memoizes the `user` token as JSON for the `CollaborationProvider` [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:144-144]().
2. Wraps `CollaborativeDocumentEditorInner` inside `CollaborationProvider` [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:147-154]().
3. `CollaborativeDocumentEditorInner` reads the provider from context via `useCollaboration()` and calls `useCollaborativeEditor` [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:60-90]().
4. Manages loading states: shows a skeleton while doc is not ready, and shows sync loader while waiting for server sync [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:98-101]().

Sources: [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:141-169]()

---

## `CoreEditorExtensions`

`CoreEditorExtensions` is the factory function that assembles the full Tiptap extension list for any editor instance.

[packages/editor/src/core/extensions/extensions.ts:65-156]()

It receives a subset of `IEditorProps` plus `enableHistory` and `provider`, and returns an `Extensions[]`. Key decisions made here:

- The `image` extension is only added when `"image"` is **not** in `disabledExtensions` [packages/editor/src/core/extensions/extensions.ts:143-153]().
- `UtilityExtension` receives `disabledExtensions`, `flaggedExtensions`, `fileHandler`, `getEditorMetaData`, `isEditable`, and `isTouchDevice` for runtime-aware behaviour [packages/editor/src/core/extensions/extensions.ts:124-131]().
- `UniqueID.configure({ provider })` assigns stable IDs to nodes; it uses the provider to coordinate IDs across collaborators [packages/editor/src/core/extensions/extensions.ts:138-140]().

**Extensions registered by default:**

| Extension | Purpose |
|---|---|
| `CustomStarterKitExtension` | Heading, paragraph, bold, italic, code, lists, history [packages/editor/src/core/extensions/extensions.ts:83-85]() |
| `EmojiExtension` | Emoji picker and inline emoji node [packages/editor/src/core/extensions/extensions.ts:86-86]() |
| `TaskList`, `TaskItem` | Checkbox list [packages/editor/src/core/extensions/extensions.ts:95-105]() |
| `Markdown` | Paste/copy markdown transform [packages/editor/src/core/extensions/extensions.ts:108-113]() |
| `CustomMentionExtension` | `@mention` node [packages/editor/src/core/extensions/extensions.ts:118-118]() |
| `UtilityExtension` | Asset tracking, upload state, meta commands [packages/editor/src/core/extensions/utility.ts:64-141]() |

Sources: [packages/editor/src/core/extensions/extensions.ts:65-156](), [packages/editor/src/core/extensions/utility.ts:1-141]()

---

## `BlockMenu`

The `BlockMenu` provides a floating UI for node-level operations like deletion and duplication, triggered by the drag handle.

[packages/editor/src/core/components/menus/block-menu.tsx:44-205]()

- Uses `@floating-ui/react` with a virtual reference element to position the menu relative to the drag handle [packages/editor/src/core/components/menus/block-menu.tsx:54-60]().
- **Delete**: Executes `editor.chain().deleteSelection().focus().run()` [packages/editor/src/core/components/menus/block-menu.tsx:158-158]().
- **Duplicate**: Extracts the first child of the current selection and inserts it at `selection.to` [packages/editor/src/core/components/menus/block-menu.tsx:168-202]().
- **Node Options**: Includes dynamic options from `getNodeOptions(editor)` [packages/editor/src/core/components/menus/block-menu.tsx:204-204]().

Sources: [packages/editor/src/core/components/menus/block-menu.tsx:1-205]()

---

# Page: Editor Extensions and Plugins

# Editor Extensions and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/editor/src/styles/drag-drop.css](packages/editor/src/styles/drag-drop.css)
- [packages/editor/src/styles/editor.css](packages/editor/src/styles/editor.css)
- [packages/editor/src/styles/table.css](packages/editor/src/styles/table.css)
- [packages/editor/src/styles/variables.css](packages/editor/src/styles/variables.css)

</details>



This page documents the Tiptap extensions, custom plugins, menus, drag-and-drop mechanisms, and CSS styling infrastructure that power the rich text editing experience within the `@plane/editor` package. For details on the underlying editor hooks and type definitions, see [Editor Core and Types](#3.4.1). For real-time synchronization, see [Real-time Collaboration](#3.5).

## Extension Architecture

The editor is built on Tiptap, which extends ProseMirror with a modular extension system. Each extension adds specific functionality to the editor, such as text formatting, lists, tables, or custom behaviors. Extensions are composed together to create different editor variants (Lite, Rich Text, Document, Collaborative).

The following diagram maps the logical extension taxonomy to code entities defined within the package workspace:

```mermaid
graph TB
    subgraph "Code Entity Space"
        EXT_WITHOUT_PROPS["CoreEditorExtensionsWithoutProps<br/>packages/editor/src/core/extensions/core-without-props.ts"]
        STARTER_KIT["CustomStarterKitExtension<br/>starter-kit.ts"]
        EMOJI_EXT["EmojiExtension<br/>emoji/extension.ts"]
        QUOTE_EXT["CustomQuoteExtension<br/>quote.ts"]
        LINK_EXT["CustomLinkExtension<br/>custom-link.ts"]
        CODE_BLOCK["CustomCodeBlockExtension<br/>code/without-props.ts"]
        MENTION_EXT["CustomMentionExtension<br/>mentions/extension-config.ts"]
        COLOR_EXT["CustomColorExtension<br/>custom-color.ts"]
        CALLOUT_EXT["CustomCalloutExtension<br/>callout/extension-config.ts"]
    end
    
    EXT_WITHOUT_PROPS --> STARTER_KIT
    EXT_WITHOUT_PROPS --> EmoExt["EmojiExtension"]
    EXT_WITHOUT_PROPS --> QUOTE_EXT
    EXT_WITHOUT_PROPS --> LINK_EXT
    EXT_WITHOUT_PROPS --> CODE_BLOCK
    EXT_WITHOUT_PROPS --> MENTION_EXT
    EXT_WITHOUT_PROPS --> COLOR_EXT
    EXT_WITHOUT_PROPS --> CALLOUT_EXT
```

Sources: [packages/editor/src/core/extensions/core-without-props.ts:30-64](), [packages/editor/src/core/extensions/index.ts:1-30]()

## Core Extensions

The primary extension factory is `CoreEditorExtensions` in the extension entry points, which accepts runtime props (file handler, mention handler, provider, etc.) and returns the full extension array used by all editor variants via the `useEditor` hook.

A static variant, `CoreEditorExtensionsWithoutProps`, exists in [packages/editor/src/core/extensions/core-without-props.ts]() for contexts where a full editor instance is not initialized (e.g., server-side content parsing or lite previews).

### Extension Configuration Table

| Extension | Source | Type | Purpose |
|-----------|--------|------|---------|
| `CustomStarterKitExtension` | `starter-kit.ts` | Meta | Bundles document, paragraph, text, bold, italic, strike, code, history [packages/editor/src/core/extensions/core-without-props.ts:31-33]() |
| `EmojiExtension` | `emoji/extension.ts` | Node | Emoji picker with `:` autocomplete trigger [packages/editor/src/core/extensions/core-without-props.ts:34-34]() |
| `CustomQuoteExtension` | `quote.ts` | Node | Block quotes with custom border styling [packages/editor/src/core/extensions/core-without-props.ts:35-35]() |
| `CustomHorizontalRule` | `horizontal-rule.ts` | Node | Horizontal dividers (`---`) [packages/editor/src/core/extensions/core-without-props.ts:36-36]() |
| `CustomLinkExtension` | `custom-link.ts` | Mark | Hyperlinks with click-to-edit and URL validation [packages/editor/src/core/extensions/core-without-props.ts:37-37]() |
| `Underline` | `@tiptap/extension-underline` | Mark | Underline formatting [packages/editor/src/core/extensions/core-without-props.ts:40-40]() |
| `TextStyle` | `@tiptap/extension-text-style` | Mark | Inline styling wrapper (required for color) [packages/editor/src/core/extensions/core-without-props.ts:41-41]() |
| `TaskList` / `TaskItem` | `@tiptap/extension-task-*` | Node | To-do lists with nested checkbox items [packages/editor/src/core/extensions/core-without-props.ts:42-52]() |
| `CustomCodeBlockExtension` | `code/without-props.ts` | Node | Code blocks with syntax highlighting [packages/editor/src/core/extensions/core-without-props.ts:54-54]() |
| `CustomCodeInlineExtension` | `code-inline.ts` | Mark | Inline code spans [packages/editor/src/core/extensions/core-without-props.ts:53-53]() |
| `Table` / `TableHeader` / `TableCell` / `TableRow` | `table/index.ts` | Node | Tables with cell selection and drag handles [packages/editor/src/core/extensions/core-without-props.ts:55-58]() |
| `CustomMentionExtension` | `mentions/extension-config.ts` | Node | `@user` autocomplete with custom render [packages/editor/src/core/extensions/core-without-props.ts:59-59]() |
| `CustomColorExtension` | `custom-color.ts` | Mark | Text and background color marks (8 colors) [packages/editor/src/core/extensions/core-without-props.ts:62-62]() |
| `CustomTextAlignExtension` | `text-align.ts` | Extension | Left, center, right text alignment [packages/editor/src/core/extensions/core-without-props.ts:60-60]() |
| `CustomCalloutExtension` | `callout/extension-config.ts` | Node | Highlighted callout blocks [packages/editor/src/core/extensions/core-without-props.ts:61-61]() |
| `WorkItemEmbedExtensionConfig` | `work-item-embed/extension-config.ts` | Node | Embeds Plane work items (issues) inline [packages/editor/src/core/extensions/core-without-props.ts:66-66]() |

Sources: [packages/editor/src/core/extensions/core-without-props.ts:1-67]()

## Editor Commands

Commands are the primary interface for interacting with extensions. Each extension exposes commands that can be invoked programmatically or via keyboard shortcuts.

### Command Architecture

This diagram demonstrates how UI triggers route into underlying command execution chains:

```mermaid
graph LR
    subgraph "Code Entity Space"
        HELPER["editorCommands<br/>packages/editor/src/core/helpers/editor-commands.ts"]
        CHAIN["editor.chain()"]
        FOCUS["focus()"]
        RUN["run()"]
    end
    
    USER["User Action / Menu Click"] --> HELPER
    HELPER --> CHAIN
    CHAIN --> FOCUS
    FOCUS --> RUN
```

Sources: [packages/editor/src/core/helpers/editor-commands.ts:1-195]()

## DragHandlePlugin and Drag-Drop Styling

The `DragHandlePlugin` enables drag-and-drop reordering of content blocks. It renders a drag handle button in the side menu that appears when hovering over content blocks.

### Draggable Element Selection

The plugin uses a general selector to identify draggable elements [packages/editor/src/core/plugins/drag-handle.ts:19-33]():

```typescript
const generalSelectors = [
  "li",
  "p.editor-paragraph-block:not(:first-child)",
  ".code-block",
  "blockquote",
  "h1.editor-heading-block, h2.editor-heading-block, ...",
  "[data-type=horizontalRule]",
  "table:not(.table-drag-preview)",
  ".issue-embed",
  ".image-component",
  ".image-upload-component",
  ".editor-callout-component",
  ".editor-embed-component",
  ".editor-drawio-component",
].join(", ");
```

Styling for drag states, side menus, and drag handles is handled via [packages/editor/src/styles/drag-drop.css]() and [packages/editor/src/styles/editor.css](). Selected nodes display a custom background highlight overlay (`--background-color-accent-primary`) and grab cursors unless explicitly disabled [packages/editor/src/styles/drag-drop.css:38-72]().

Sources: [packages/editor/src/core/plugins/drag-handle.ts:1-203](), [packages/editor/src/styles/drag-drop.css:1-117]()

## Suggestion Systems (Emoji & Mentions)

Plane uses Tiptap's `Suggestion` utility for both emojis and mentions, providing dropdown menus that respond to character triggers.

### Emoji Suggestion Architecture

The `EmojiExtension` uses a trigger (`:`) to show the `EmojisListDropdown`.

- **Default Emojis**: Shows `+1`, `-1`, `smile`, `orange_heart`, `eyes` when query is empty [packages/editor/src/core/extensions/emoji/suggestion.ts:21-34]().
- **Filtering**: Matches query against `shortcodes` and `tags` [packages/editor/src/core/extensions/emoji/suggestion.ts:35-43]().
- **Positioning**: Uses `updateFloatingUIFloaterPosition` to align the dropdown with the cursor [packages/editor/src/core/extensions/emoji/suggestion.ts:79-89]().

Sources: [packages/editor/src/core/extensions/emoji/suggestion.ts:1-111](), [packages/editor/src/core/extensions/emoji/components/emojis-list.tsx:1-183]()

### Mentions Suggestion Architecture

Mentions use the `@` trigger and support sectioned results (e.g., Users, Issues).

- **Debounced Search**: Uses a 300ms debounce for the `searchCallback` to avoid excessive API calls [packages/editor/src/core/extensions/mentions/mentions-list-dropdown.tsx:86-100]().
- **Keyboard Navigation**: Implements `onKeyDown` to handle `ArrowUp`, `ArrowDown`, and `Enter` via `getNextValidIndex` [packages/editor/src/core/extensions/mentions/mentions-list-dropdown.tsx:56-75]().
- **Backdrop**: Uses `FloatingOverlay` to lock scroll while the dropdown is active [packages/editor/src/core/extensions/mentions/mentions-list-dropdown.tsx:141-146]().

Sources: [packages/editor/src/core/extensions/mentions/mentions-list-dropdown.tsx:1-211]()

## Slash Commands

The `SlashCommands` extension provides a menu triggered by `/` to insert blocks or execute formatting commands.

- **Exclusion**: The menu is disabled inside `codeBlock` nodes [packages/editor/src/core/extensions/slash-commands/root.tsx:48-50]().
- **Filtering**: Items are filtered based on `disabledExtensions` and `flaggedExtensions` [packages/editor/src/core/extensions/slash-commands/root.tsx:126-136]().
- **Rendering**: Uses `ReactRenderer` to mount the `SlashCommandsMenu` component [packages/editor/src/core/extensions/slash-commands/root.tsx:77-84]().

Sources: [packages/editor/src/core/extensions/slash-commands/root.tsx:1-137]()

## Styling System

The editor styling architecture is organized across dedicated stylesheets under `packages/editor/src/styles/`:
- [packages/editor/src/styles/variables.css](): Defines theme variables, typography scales, font styles, and block spacing rules.
- [packages/editor/src/styles/editor.css](): Core ProseMirror layout, blockquotes, code blocks, task lists, and image hover states.
- [packages/editor/src/styles/table.css](): Comprehensive table wrapper layout, cell selection highlights, column resizers, and insert buttons.
- [packages/editor/src/styles/drag-drop.css](): Side menu, drag handle positioning, and node selection visual overlays.

### Font Size Configurations

Three font size presets are available via class names on `.editor-container` [packages/editor/src/styles/variables.css:45-112]():

| Class | Headings (h1-h6) | Regular Text | Code | Line Height (Regular) |
|-------|------------------|--------------|------|-----------------------|
| `.large-font` | 1.75rem - 1rem | 1rem | 0.85rem | 1.5rem |
| `.small-font` | 1.4rem - 0.8rem | 0.8rem | 0.8rem | 1.2rem |
| `.mobile-font` | 1.75rem - 1rem | 0.95rem | 0.85rem | 1.5rem |

Sources: [packages/editor/src/styles/variables.css:1-112](), [packages/editor/src/styles/editor.css:1-252](), [packages/editor/src/styles/table.css:1-215](), [packages/editor/src/styles/drag-drop.css:1-117]()

## Content Validation

To ensure security and data integrity, Plane validates content on the backend using `content_validator.py`.

- **HTML Sanitization**: Uses `nh3` to sanitize HTML content against a whitelist of `ALLOWED_TAGS` and `ATTRIBUTES` [apps/api/plane/utils/content_validator.py:71-157]().
- **Binary Validation**: Validates base64 data to prevent malicious patterns like `<script` or `javascript:` in binary streams [apps/api/plane/utils/content_validator.py:19-26]().
- **Size Limits**: Enforces a 10MB limit on both HTML content and binary data [apps/api/plane/utils/content_validator.py:16](), [apps/api/plane/utils/content_validator.py:53]().

Sources: [apps/api/plane/utils/content_validator.py:1-235]()

---

# Page: Real-time Collaboration

# Real-time Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/live/.env.example](apps/live/.env.example)
- [apps/live/src/controllers/document.controller.ts](apps/live/src/controllers/document.controller.ts)
- [apps/live/src/extensions/database.ts](apps/live/src/extensions/database.ts)
- [apps/live/src/extensions/redis.ts](apps/live/src/extensions/redis.ts)
- [apps/live/src/extensions/title-sync.ts](apps/live/src/extensions/title-sync.ts)
- [apps/live/src/lib/drain-server.ts](apps/live/src/lib/drain-server.ts)
- [apps/live/src/lib/wait-for-redis.ts](apps/live/src/lib/wait-for-redis.ts)
- [apps/live/src/server.ts](apps/live/src/server.ts)
- [apps/live/src/services/pdf-export/pdf-export.service.ts](apps/live/src/services/pdf-export/pdf-export.service.ts)
- [apps/live/tests/integration/hocuspocus-v3.test.ts](apps/live/tests/integration/hocuspocus-v3.test.ts)
- [apps/live/tests/lib/drain-server.test.ts](apps/live/tests/lib/drain-server.test.ts)
- [packages/editor/src/hooks/__tests__/use-yjs-setup.test.ts](packages/editor/src/hooks/__tests__/use-yjs-setup.test.ts)
- [packages/editor/src/hooks/use-yjs-setup.ts](packages/editor/src/hooks/use-yjs-setup.ts)

</details>



This page covers the full real-time collaboration stack used for Plane's document editing features: the `apps/live` WebSocket collaboration server, the client-side `useYjsSetup` hook, Yjs CRDT document synchronization, Hocuspocus extensions, server lifecycle management, and persistence workflows.

---

## Overview & System Architecture

Plane uses [Hocuspocus](https://tiptap.dev/hocuspocus) as the WebSocket collaboration layer built on top of [Yjs](https://yjs.dev/), allowing concurrent, conflict-free editing across clients. A document (Page) is modeled as a Yjs document containing a `"default"` body fragment and a `"title"` fragment.

**Diagram: Collaboration Component Topology**

```mermaid
graph TD
    subgraph "packages/editor"
        useYjsSetup["useYjsSetup (packages/editor/src/hooks/use-yjs-setup.ts)"]
    end

    subgraph "apps/live"
        Server["Server (apps/live/src/server.ts)"]
        Database["Database (apps/live/src/extensions/database.ts)"]
        TitleSyncExtension["TitleSyncExtension (apps/live/src/extensions/title-sync.ts)"]
        Redis["Redis (apps/live/src/extensions/redis.ts)"]
        drainCollaborationServer["drainCollaborationServer (apps/live/src/lib/drain-server.ts)"]
        DocumentController["DocumentController (apps/live/src/controllers/document.controller.ts)"]
    end

    useYjsSetup -->|"HocuspocusProvider WebSocket"| Server
    Server --> Database
    Server --> TitleSyncExtension
    Server --> Redis
    Server --> drainCollaborationServer
    Server --> DocumentController
```

Sources: [apps/live/src/server.ts:31-134](), [apps/live/src/extensions/database.ts:136-140](), [apps/live/src/extensions/title-sync.ts:33-184](), [apps/live/src/extensions/redis.ts:26-141](), [packages/editor/src/hooks/use-yjs-setup.ts:36-182]()

---

## Server-Side Architecture: `apps/live`

The `apps/live` service is a Node.js Express application managed by the `Server` class (`apps/live/src/server.ts`), which initializes Express, WebSocket middleware via `express-ws`, CORS, security headers (`helmet`), compression, and registers Hocuspocus server controllers [apps/live/src/server.ts:31-97]().

### Database Extension
Persistence is implemented via the `Database` class (`apps/live/src/extensions/database.ts`), which extends `HocuspocusDatabase`:
- **`fetchDocument`**: Retrieves `description_binary` from page services. If empty, it converts HTML description strings using `getBinaryDataFromDocumentEditorHTMLString` and stores back the encoded binary formats (`description_binary`, `description_html`, `description_json`) [apps/live/src/extensions/database.ts:26-70]().
- **`storeDocument`**: Serializes Yjs binary state via `getAllDocumentFormatsFromDocumentEditorBinaryData` and updates the persistence layer [apps/live/src/extensions/database.ts:72-134](). Handles content-too-large errors (HTTP 413) by triggering `forceCloseDocumentAcrossServers` [apps/live/src/extensions/database.ts:96-130]().

### Title Synchronization Extension
`TitleSyncExtension` (`apps/live/src/extensions/title-sync.ts`) manages real-time document title synchronization:
- Migrates empty title fields on document load (`onLoadDocument`) by fetching page details and applying ProseMirror JSON [apps/live/src/extensions/title-sync.ts:51-70]().
- Observes the `"title"` XML fragment (`afterLoadDocument`) to broadcast title updates across pages and schedule debounced saves via `TitleUpdateManager` [apps/live/src/extensions/title-sync.ts:74-141]().
- Ensures synchronous title flushing before document unloading (`beforeUnloadDocument`) and unobserves listeners to prevent memory leaks (`afterUnloadDocument`) [apps/live/src/extensions/title-sync.ts:146-183]().

### Redis Scaling & Admin Messaging
The `Redis` extension (`apps/live/src/extensions/redis.ts`) extends `@hocuspocus/extension-redis`:
- Manages distributed locking via `Redlock`, configuring DB indexes correctly [apps/live/src/extensions/redis.ts:34-38]().
- Subscribes to the `hocuspocus:admin` channel for cluster-wide admin commands (`AdminCommand`) [apps/live/src/extensions/redis.ts:27-78]().
- Provides `broadcastToDocument` to publish stateless messages to documents across all clustered server instances [apps/live/src/extensions/redis.ts:126-140]().

### Graceful Shutdown and Server Draining
When the live server shuts down, `Server.destroy()` (`apps/live/src/server.ts:110-133`) delegates to `drainCollaborationServer` (`apps/live/src/lib/drain-server.ts:10-60`) within a deadline enforced by `withinShutdownDeadline` (`apps/live/src/lib/drain-server.ts:63-79`):

**Diagram: Server Shutdown and Drainage Flow**

```mermaid
graph TD
    ServerDestroy["Server.destroy() (apps/live/src/server.ts:110-133)"] --> CloseHTTP["httpServer.close()"]
    ServerDestroy --> CloseConn["hocuspocusServer.closeConnections()"]
    CloseConn --> ShutdownDeadline["withinShutdownDeadline() (apps/live/src/lib/drain-server.ts:63-79)"]
    ShutdownDeadline --> Drain["drainCollaborationServer() (apps/live/src/lib/drain-server.ts:10-60)"]
    Drain --> ExecuteNow["debouncer.executeNow()"]
    ExecuteNow --> UnloadDoc["instance.unloadDocument()"]
    UnloadDoc --> Store["Database.storeDocument() (apps/live/src/extensions/database.ts:72-134)"]
```

Sources: [apps/live/src/server.ts:110-133](), [apps/live/src/lib/drain-server.ts:10-79](), [apps/live/src/extensions/database.ts:72-134]()

Sources for section: [apps/live/src/server.ts:31-134](), [apps/live/src/extensions/database.ts:26-140](), [apps/live/src/extensions/title-sync.ts:33-184](), [apps/live/src/extensions/redis.ts:26-141](), [apps/live/src/lib/drain-server.ts:10-79]()

---

## Client-Side Architecture: `useYjsSetup`

The client-side React hook `useYjsSetup` (`packages/editor/src/hooks/use-yjs-setup.ts`) manages the lifecycle of the `HocuspocusProvider` instance, connection states, retries, and forced closures.

### Connection Lifecycle & Stages
`useYjsSetup` tracks collaboration stages (`CollabStage`):
- **Initial / Connecting / Reconnecting**: Manages retry attempts (`DEFAULT_MAX_RETRIES = 3`) and connection status changes [packages/editor/src/hooks/use-yjs-setup.ts:38-107]().
- **Stateless Force Close Detection**: Listens to WebSocket stateless messages for `force_close` payloads (such as document size limit exceedance or admin intervention) and transitions to a permanent disconnected state without reconnection loops [packages/editor/src/hooks/use-yjs-setup.ts:132-175]().
- **IndexedDB Persistence**: Integrates local caching via `IndexeddbPersistence` alongside the remote WebSocket provider.

Sources for section: [packages/editor/src/hooks/use-yjs-setup.ts:36-182](), [packages/editor/src/hooks/__tests__/use-yjs-setup.test.ts:84-134]()

---

## Document Conversion & Export Utilities

### Document Controller
`DocumentController` (`apps/live/src/controllers/document.controller.ts`) exposes an endpoint (`/convert-document`) validated via Zod (`convertDocumentSchema`) that converts HTML documents into JSON and binary formats using `convertHTMLDocumentToAllFormats` [apps/live/src/controllers/document.controller.ts:17-45]().

### PDF Export Service
`PdfExportService` (`apps/live/src/services/pdf-export/pdf-export.service.ts`) is built using Effect.js services to handle binary content fetching, image extraction, asset resolution, and PDF generation with built-in retries and timeouts [apps/live/src/services/pdf-export/pdf-export.service.ts:38-209]().

Sources for section: [apps/live/src/controllers/document.controller.ts:17-69](), [apps/live/src/services/pdf-export/pdf-export.service.ts:38-209]()

---

# Page: Type System and Constants

# Type System and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/live/src/lib/pdf/styles.ts](apps/live/src/lib/pdf/styles.ts)
- [apps/space/hooks/use-editor-flagging.ts](apps/space/hooks/use-editor-flagging.ts)
- [apps/space/store/cycle.store.ts](apps/space/store/cycle.store.ts)
- [apps/space/store/helpers/base-issues.store.ts](apps/space/store/helpers/base-issues.store.ts)
- [apps/space/store/instance.store.ts](apps/space/store/instance.store.ts)
- [apps/space/store/issue-detail.store.ts](apps/space/store/issue-detail.store.ts)
- [apps/space/store/issue-filters.store.ts](apps/space/store/issue-filters.store.ts)
- [apps/space/store/issue.store.ts](apps/space/store/issue.store.ts)
- [apps/space/store/label.store.ts](apps/space/store/label.store.ts)
- [apps/space/types/issue.d.ts](apps/space/types/issue.d.ts)
- [packages/constants/src/endpoints.ts](packages/constants/src/endpoints.ts)
- [packages/constants/src/index.ts](packages/constants/src/index.ts)
- [packages/constants/src/issue/common.ts](packages/constants/src/issue/common.ts)
- [packages/constants/src/issue/filter.ts](packages/constants/src/issue/filter.ts)
- [packages/constants/src/workspace.ts](packages/constants/src/workspace.ts)
- [packages/types/src/issues/activity/base.ts](packages/types/src/issues/activity/base.ts)
- [packages/types/src/issues/issue.ts](packages/types/src/issues/issue.ts)

</details>



This document covers the `@plane/types` and `@plane/constants` packages, which form the foundational type system and constant definitions used throughout the Plane monorepo. These packages provide shared TypeScript type definitions and runtime constants that ensure type safety and consistency across all applications and shared packages.

---

## Package Overview

The type system consists of two core packages that work together:

| Package | Purpose | Exports | Dependencies |
|---------|---------|---------|--------------|
| `@plane/types` | TypeScript type definitions and interfaces | ESM module with `.d.mts` types | None (foundational) |
| `@plane/constants` | Runtime constants and enums aligned with types | ESM module with `.d.mts` types | `@plane/types` |

Both packages are compiled using `tsdown` and distributed as ESM modules with full TypeScript declarations.

Sources: [packages/types/package.json:1-36](), [packages/constants/package.json:1-34]()

---

## @plane/types Architecture

### Core Entity Definitions
The `@plane/types` package defines the structure of all major domain entities. Issues, work items, and store configurations are strongly typed.

| Interface/Enum | Description | Source |
|----------------|-------------|--------|
| `EStartOfTheWeek` | Enum for week start (Sunday=0 to Saturday=6) | [packages/types/src/users.ts:15-23]() |
| `IUserLite` | Basic user profile data for lists/avatars | [packages/types/src/users.ts:25-34]() |
| `IUser` | Full user profile including theme and settings | [packages/types/src/users.ts:35-53]() |
| `EIssueLayoutTypes` | Supported issue views (list, kanban, calendar, etc.) | [packages/types/src/issues/issue.ts:15-21]() |
| `EIssuesStoreType` | Defines contexts where issues exist (GLOBAL, PROJECT, CYCLE, MODULE) | [packages/types/src/issues/issue.ts:29-43]() |
| `TBaseIssue` | Base data fields for any work item/issue | [packages/types/src/issues/issue.ts:45-80]() |
| `TIssue` | Primary issue object structure extending `TBaseIssue` | [packages/types/src/issues/issue.ts:90-104]() |

### Activity and State Types
Activity streams and tracking logs use specialized discriminated unions such as `TIssueActivityComment` to handle comment, state, assignee, and worklog events.

Sources: [packages/types/src/users.ts:1-229](), [packages/types/src/issues/issue.ts:1-225](), [packages/types/src/issues/activity/base.ts:1-89]()

---

## @plane/constants Architecture

### Workspace and Navigation Constants
The `@plane/constants` package provides static data for workspace configuration, validation, and sidebar navigation.

*   **Restricted URLs:** A list of reserved slugs that cannot be used as workspace names (e.g., `api`, `settings`, `billing`, `god-mode`) [packages/constants/src/workspace.ts:12-78]().
*   **Roles:** Mapping of `EUserWorkspaceRoles` to human-readable labels and i18n keys via `ROLE` and `ROLE_DETAILS` [packages/constants/src/workspace.ts:80-99]().
*   **Navigation:** Definitions for `WORKSPACE_SIDEBAR_STATIC_NAVIGATION_ITEMS` and `WORKSPACE_SIDEBAR_DYNAMIC_NAVIGATION_ITEMS` which control the primary application layout and access control [packages/constants/src/workspace.ts:193-265]().

### Issue Filters and Priorities
Constants define standard display options, order-by clauses, and filter mapping enums for work items:
*   `ISSUE_PRIORITIES` defines `urgent`, `high`, `medium`, `low`, and `none` levels [packages/constants/src/issue/common.ts:67-91]().
*   `EServerGroupByToFilterOptions` maps server-side grouping fields to frontend filter keys [packages/constants/src/issue/filter.ts:21-32]().
*   `ISSUE_DISPLAY_FILTERS_BY_PAGE` defines specific filter attributes per page context (e.g., `profile_issues`, `my_issues`, `issues`) [packages/constants/src/issue/filter.ts:112-233]().

Sources: [packages/constants/src/workspace.ts:1-265](), [packages/constants/src/issue/common.ts:1-141](), [packages/constants/src/issue/filter.ts:21-233]()

---

## Data Flow and Integration

The following diagrams bridge natural language concepts to concrete code entities in `@plane/types` and `@plane/constants`.

### Natural Language to Code Entity: Workspace Navigation
This diagram maps a user's request for a sidebar item to specific code constants and interfaces.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["WorkspaceSidebar"]
        B["AdminRole"]
    end

    subgraph "CodeEntitySpaceConstants"
        C["WORKSPACE_SIDEBAR_STATIC_NAVIGATION_ITEMS"]
        D["IWorkspaceSidebarNavigationItem"]
        E["EUserWorkspaceRoles_ADMIN"]
    end

    subgraph "CodeEntitySpaceTypes"
        F["EUserWorkspaceRoles"]
    end

    A --> C
    C -- "is type" --> D
    B --> E
    E -- "member of" --> F
    D -- "uses" --> F
```
Sources: [packages/constants/src/workspace.ts:193-201](), [packages/constants/src/workspace.ts:231-265]()

### Natural Language to Code Entity: Issue Management
This diagram illustrates how view layouts and filter configurations link to core issue structures.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G["KanbanBoard"]
        H["GanttChart"]
    end

    subgraph "CodeEntitySpaceTypes"
        I["EIssueLayoutTypes_KANBAN"]
        J["EIssueLayoutTypes_GANTT"]
        K["TIssue"]
    end

    subgraph "CodeEntitySpaceConstants"
        L["ISSUE_DISPLAY_FILTERS_BY_PAGE"]
    end

    G --> I
    H --> J
    I -- "configures" --> L
    J -- "configures" --> L
    L -- "filters" --> K
```
Sources: [packages/types/src/issues/issue.ts:15-21](), [packages/constants/src/issue/filter.ts:112-233]()

---

## Implementation Patterns

### Constant-Driven UI
The sidebar and filtering controls are dynamically rendered from configuration objects:
1. Components consume records such as `WORKSPACE_SIDEBAR_DYNAMIC_NAVIGATION_ITEMS` [packages/constants/src/workspace.ts:201-223]().
2. Access levels are verified against `EUserWorkspaceRoles` [packages/constants/src/workspace.ts:197]().

### Validation Logic
Utilities and backend endpoints combine types and constants to enforce file restrictions and naming boundaries. For example, restricted URLs ensure routing collisions do not occur.

Sources: [packages/constants/src/workspace.ts:12-78](), [packages/constants/src/issue/filter.ts:21-44]()

---

## Type System Tables

### Workspace Role Mapping
| Role Enum | Label | i18n Title Key |
|-----------|-------|----------------|
| `EUserWorkspaceRoles.GUEST` | Guest | `role_details.guest.title` |
| `EUserWorkspaceRoles.MEMBER` | Member | `role_details.member.title` |
| `EUserWorkspaceRoles.ADMIN` | Admin | `role_details.admin.title` |

Sources: [packages/constants/src/workspace.ts:80-99]()

### Issue Layout Options
| Layout Key | Enum Value | Description |
|------------|------------|-------------|
| `list` | `EIssueLayoutTypes.LIST` | Standard vertical list |
| `kanban` | `EIssueLayoutTypes.KANBAN` | Column-based board |
| `calendar` | `EIssueLayoutTypes.CALENDAR` | Date-based grid |
| `gantt_chart` | `EIssueLayoutTypes.GANTT` | Timeline view |
| `spreadsheet` | `EIssueLayoutTypes.SPREADSHEET` | Tabular data view |

Sources: [packages/types/src/issues/issue.ts:15-21]()

---

## Summary
The `@plane/types` and `@plane/constants` packages serve as the source of truth across the Plane monorepo. Centralizing these definitions guarantees consistent behavior for state stores, UI filtering, routing guards, and API data payloads.

Sources: [packages/types/package.json:1-36](), [packages/constants/package.json:1-34]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/i18n/src/constants/index.ts](packages/i18n/src/constants/index.ts)
- [packages/i18n/src/constants/language.ts](packages/i18n/src/constants/language.ts)
- [packages/i18n/src/hooks/use-translation.ts](packages/i18n/src/hooks/use-translation.ts)
- [packages/i18n/src/index.ts](packages/i18n/src/index.ts)
- [packages/i18n/src/locales/de/common.json](packages/i18n/src/locales/de/common.json)
- [packages/i18n/src/locales/de/power-k.json](packages/i18n/src/locales/de/power-k.json)
- [packages/i18n/src/locales/ja/automation.json](packages/i18n/src/locales/ja/automation.json)
- [packages/i18n/src/locales/ja/common.json](packages/i18n/src/locales/ja/common.json)
- [packages/i18n/src/locales/ja/empty-state.json](packages/i18n/src/locales/ja/empty-state.json)
- [packages/i18n/src/locales/ja/home.json](packages/i18n/src/locales/ja/home.json)
- [packages/i18n/src/locales/ja/integration.json](packages/i18n/src/locales/ja/integration.json)
- [packages/i18n/src/locales/ja/power-k.json](packages/i18n/src/locales/ja/power-k.json)
- [packages/i18n/src/locales/ja/project.json](packages/i18n/src/locales/ja/project.json)
- [packages/i18n/src/locales/ja/tour.json](packages/i18n/src/locales/ja/tour.json)
- [packages/i18n/src/locales/ja/update.json](packages/i18n/src/locales/ja/update.json)
- [packages/i18n/src/locales/ja/work-item-type.json](packages/i18n/src/locales/ja/work-item-type.json)
- [packages/i18n/src/locales/ja/work-item.json](packages/i18n/src/locales/ja/work-item.json)
- [packages/i18n/src/locales/ko/common.json](packages/i18n/src/locales/ko/common.json)
- [packages/i18n/src/locales/ko/cycle.json](packages/i18n/src/locales/ko/cycle.json)
- [packages/i18n/src/locales/ko/project.json](packages/i18n/src/locales/ko/project.json)
- [packages/i18n/src/locales/ru/automation.json](packages/i18n/src/locales/ru/automation.json)
- [packages/i18n/src/locales/ru/common.json](packages/i18n/src/locales/ru/common.json)
- [packages/i18n/src/locales/ru/integration.json](packages/i18n/src/locales/ru/integration.json)
- [packages/i18n/src/locales/ru/project-settings.json](packages/i18n/src/locales/ru/project-settings.json)
- [packages/i18n/src/locales/ru/project.json](packages/i18n/src/locales/ru/project.json)
- [packages/i18n/src/locales/ru/stickies.json](packages/i18n/src/locales/ru/stickies.json)
- [packages/i18n/src/locales/ru/workspace.json](packages/i18n/src/locales/ru/workspace.json)
- [packages/i18n/src/types/index.ts](packages/i18n/src/types/index.ts)
- [packages/i18n/src/types/language.ts](packages/i18n/src/types/language.ts)

</details>



This document describes the internationalization (i18n) system in Plane, which provides multi-language support across the web, admin, and space applications. The system leverages `react-i18next` alongside custom hooks, runtime fallback logic, and robust type definitions to handle localized UI rendering, pluralization, and dynamic language switching.

---

## Architecture Overview

The i18n system is structured around the `@plane/i18n` package, bridging user language preferences with React components via standard i18next integrations and custom safety wrappers.

### Diagram: Natural Language Space to Code Entity Space (Architecture)

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserLang["User Language Preference<br/>('English', 'Français', 'Deutsch', etc.)"]
        LocStrings["Localized JSON Strings<br/>(common.json, cycle.json, power-k.json)"]
    end

    subgraph "Code Entity Space"
        LangConst["SUPPORTED_LANGUAGES<br/>packages/i18n/src/constants/language.ts"]
        LangType["TLanguage<br/>packages/i18n/src/types/language.ts"]
        Hook["useTranslation()<br/>packages/i18n/src/hooks/use-translation.ts"]
        Guard["coerceToString()<br/>packages/i18n/src/hooks/use-translation.ts:25-37"]
        I18Next["react-i18next<br/>useI18nextTranslation()"]
    end

    UserLang -->|Persists via| LangConst
    LangConst -->|Typed by| LangType
    LocStrings -->|Loaded by| I18Next
    Hook -->|Wraps| I18Next
    Hook -->|Sanitizes via| Guard
```

**Sources:** `[packages/i18n/src/constants/language.ts:11-36]()`, `[packages/i18n/src/types/language.ts:7-34]`, `[packages/i18n/src/hooks/use-translation.ts:25-68]()`

---

## Language Constants and Types

Supported locales and configuration defaults are managed centrally within `@plane/i18n`. The fallback language is strictly enforced as English (`en`), and all available options are mapped to strongly typed TypeScript definitions.

### Supported Languages and Types

| Code | Label | Code Entity / File Reference |
| :--- | :--- | :--- |
| `en` | English | `[packages/i18n/src/constants/language.ts:9-10]()` |
| `de` | Deutsch | `[packages/i18n/src/constants/language.ts:22-22]()` |
| `ja` | 日本語 | `[packages/i18n/src/constants/language.ts:15-15]()` |
| `ko` | 한국어 | `[packages/i18n/src/constants/language.ts:25-25]()` |
| `ru` | Русский | `[packages/i18n/src/constants/language.ts:18-18]()` |
| `zh-CN` | 简体中文 | `[packages/i18n/src/constants/language.ts:16-16]()` |

The `TLanguage` type union enumerates all allowed locale codes across the application:

```typescript
export type TLanguage =
  | "en" | "fr" | "es" | "ja" | "zh-CN" | "zh-TW" | "ru" | "it" 
  | "cs" | "sk" | "de" | "ua" | "pl" | "ko" | "pt-BR" | "id" 
  | "ro" | "vi-VN" | "tr-TR" | "ka-ge" | "nl" | "bg";
```

**Sources:** `[packages/i18n/src/constants/language.ts:1-36]()`, `[packages/i18n/src/types/language.ts:7-34]()`

---

## Translation Hook and Crash Guard Implementation

Components access translation strings via the `useTranslation()` hook [packages/i18n/src/hooks/use-translation.ts:39-68](). This hook wraps `react-i18next`'s `useI18nextTranslation` and incorporates a critical safety measure: `coerceToString()`.

### Diagram: Natural Language Space to Code Entity Space (Runtime Translation Flow)

```mermaid
graph TB
    subgraph "Natural Language Space"
        KeyReq["Translation Key Request<br/>('common.submit', 'power-k...')"]
        RawTranslation["Resolved ICU / JSON Value"]
    end

    subgraph "Code Entity Space"
        Comp["React Component"]
        HookCall["useTranslation()<br/>packages/i18n/src/hooks/use-translation.ts:39"]
        I18NextHook["useI18nextTranslation()<br/>packages/i18n/src/react-i18next"]
        GuardFn["coerceToString(key, value)<br/>packages/i18n/src/hooks/use-translation.ts:25"]
    end

    Comp -->|Calls t('key')| HookCall
    HookCall -->|Delegates to| I18NextHook
    I18NextHook -->|Returns object/string| RawTranslation
    RawTranslation -->|Passed to| GuardFn
    GuardFn -->|Valid string or warning fallback| Comp
```

**Sources:** `[packages/i18n/src/hooks/use-translation.ts:25-68]()`

### Crash Guard Details

Because `i18next-icu` can return raw objects when a namespace-node key is accessed directly, `coerceToString` prevents React subtree unmounting crashes ("Objects are not valid as a React child"). 
- Strings pass through unmodified.
- Numbers and booleans are safely coerced via `String()`.
- Objects, `null`, or `undefined` trigger a development-mode console warning and fall back to returning the raw key string.

**Sources:** `[packages/i18n/src/hooks/use-translation.ts:19-37]()`

---

## Locale File Structure

Translation dictionaries are modularized into domain-specific JSON files within language-specific directories (`packages/i18n/src/locales/[lang]/`). 

### Namespace Organization

| Namespace File | Domain Focus |
| :--- | :--- |
| `common.json` | Global buttons, states, error messages, user profile settings, and general UI labels. |
| `power-k.json` | Command palette actions, keyboard shortcut groups, and contextual quick-actions. |
| `cycle.json` | Sprint/cycle empty states, analytics, and date range properties. |
| `project.json` | Project views, filters, layout types (list, kanban, calendar), and issue lists. |
| `integration.json` | Third-party integrations (GitHub, GitLab) configuration and sync options. |

**Sources:** `[packages/i18n/src/locales/de/power-k.json:1-50]()`, `[packages/i18n/src/locales/ko/common.json:1-50]`, `[packages/i18n/src/locales/ko/cycle.json:1-30]()`, `[packages/i18n/src/locales/ru/integration.json:1-30]()`

---

## Adding New Languages

To introduce a new language into Plane, developers must update types, constants, and locale json assets:

1. **Update `TLanguage` Union**: Add the new ISO language code in `[packages/i18n/src/types/language.ts:7-29]()`.
2. **Register in Constants**: Add an entry object `{ label: "Native Name", value: "code" }` to `SUPPORTED_LANGUAGES` in `[packages/i18n/src/constants/language.ts:11-34]()`.
3. **Create Locale Directory**: Add a new folder under `packages/i18n/src/locales/[code]/`.
4. **Implement Namespace JSONs**: Populate required domain files (`common.json`, `power-k.json`, `cycle.json`, `project.json`, etc.) matching existing schema structures.

**Sources:** `[packages/i18n/src/constants/language.ts:11-34]()`, `[packages/i18n/src/types/language.ts:7-29]()`

---

# Page: Services and API Clients

# Services and API Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/app/entry.client.tsx](apps/admin/app/entry.client.tsx)
- [apps/live/src/services/api.service.ts](apps/live/src/services/api.service.ts)
- [apps/space/app/entry.client.tsx](apps/space/app/entry.client.tsx)
- [apps/space/helpers/file.helper.ts](apps/space/helpers/file.helper.ts)
- [apps/web/app/entry.client.tsx](apps/web/app/entry.client.tsx)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/app/provider.tsx](apps/web/app/provider.tsx)
- [apps/web/app/root.tsx](apps/web/app/root.tsx)
- [packages/constants/src/file.ts](packages/constants/src/file.ts)
- [packages/constants/src/metadata.ts](packages/constants/src/metadata.ts)
- [packages/services/src/api.service.ts](packages/services/src/api.service.ts)
- [packages/services/src/file/helper.ts](packages/services/src/file/helper.ts)
- [packages/services/src/file/index.ts](packages/services/src/file/index.ts)
- [packages/services/src/file/sites-file.service.ts](packages/services/src/file/sites-file.service.ts)
- [packages/services/src/helpers/index.ts](packages/services/src/helpers/index.ts)
- [packages/services/src/helpers/url.test.ts](packages/services/src/helpers/url.test.ts)
- [packages/services/src/helpers/url.ts](packages/services/src/helpers/url.ts)
- [packages/services/src/index.ts](packages/services/src/index.ts)
- [packages/utils/src/file.ts](packages/utils/src/file.ts)

</details>



The `@plane/services` package provides a centralized API client layer and service architecture for all frontend applications in the Plane monorepo. It encapsulates HTTP communication with the Django backend via an abstract `APIService` base class built on top of `axios`, exposes domain-specific service classes, and provides robust file upload validation and helper utilities.

For information about state management that consumes these services, see [State Management](#3.9). For backend API implementation details, see [Django API Overview](#5.1).

**Sources:** [packages/services/src/api.service.ts:1-110](), [packages/services/src/file/helper.ts:1-133]()

## Axios API Client Architecture (`APIService`)

The core communication mechanism across Plane's frontend apps relies on the `APIService` abstract class defined in `packages/services/src/api.service.ts`. It initializes an `axios` instance configured with credentials (`withCredentials: true`) and applies request interceptors to normalize URLs.

### Diagram: APIService Architecture & Code Entities
```mermaid
graph TB
    subgraph "Code Entity Space: packages/services/src"
        ApiSvc["APIService<br/>(api.service.ts:15-110)"]
        Normalize["normalizeAPIRequestURL<br/>(helpers/url.ts)"]
        AxiosCreate["axios.create<br/>(api.service.ts:25-28)"]
        RequestInt["axiosInstance.interceptors.request.use<br/>(api.service.ts:30-41)"]
        
        ApiSvc -->|calls| AxiosCreate
        ApiSvc -->|registers| RequestInt
        RequestInt -->|invokes| Normalize
    end

    subgraph "HTTP Methods"
        Get["get(url, params, config)<br/>(api.service.ts:51-56)"]
        Post["post(url, data, config)<br/>(api.service.ts:65-67)"]
        Put["put(url, data, config)<br/>(api.service.ts:76-78)"]
        Patch["patch(url, data, config)<br/>(api.service.ts:87-89)"]
        Del["delete(url, data, config)<br/>(api.service.ts:98-100)"]
    end

    ApiSvc --> Get
    ApiSvc --> Post
    ApiSvc --> Put
    ApiSvc --> Patch
    ApiSvc --> Del

    subgraph "Runtime Usage"
        LiveApp["apps/live/src/services/api.service.ts"]
        WorkspaceSvc["WorkspaceService / IssueService"]
    end

    WorkspaceSvc -.subclasses.-> ApiSvc
    LiveApp -.subclasses.-> ApiSvc
```

**Analysis:**
- `APIService` serves as the base abstraction for all domain-specific API wrappers.
- The request interceptor intercepts outgoing configuration objects to ensure proper URL formatting via `normalizeAPIRequestURL` [packages/services/src/api.service.ts:30-41]().

**Sources:** [packages/services/src/api.service.ts:1-110](), [apps/live/src/services/api.service.ts:1-84]()

## URL Normalization and Interceptors

Django REST Framework enforces trailing slashes on endpoints. To prevent client-side routing or API mismatch issues, `APIService` normalizes all outgoing requests using helper functions defined in `packages/services/src/helpers/url.ts`.

Key behaviors handled by URL helpers and tested in `packages/services/src/helpers/url.test.ts`:
- Ensures trailing slashes on relative and absolute API paths while preserving query parameters and hash fragments [packages/services/src/helpers/url.test.ts:10-23]().
- Leaves external signed upload URLs (e.g., AWS S3 presigned URLs) completely unmodified when origins do not match the API base URL [packages/services/src/helpers/url.test.ts:25-35]().

**Sources:** [packages/services/src/api.service.ts:30-41](), [packages/services/src/helpers/url.test.ts:1-53]()

## File Upload Helpers and Security

File handling in `@plane/services` includes MIME type signature detection, filename validation against dangerous extensions, and form data payload construction.

### Diagram: File Validation and Upload Flow
```mermaid
graph LR
    subgraph "Code Entity Space: File Handling"
        Input["File Input"]
        ValidateName["validateFilename<br/>(file/helper.ts:18-50)"]
        DetectSig["detectMimeTypeFromSignature<br/>(file/helper.ts:70-82)"]
        ValidateType["validateAndDetectFileType<br/>(file/helper.ts:90-108)"]
        GetMeta["getFileMetaDataForUpload<br/>(file/helper.ts:115-122)"]
        GenPayload["generateFileUploadPayload<br/>(file/helper.ts:58-63)"]
    end

    subgraph "Constants & Dependencies"
        Dangerous["DANGEROUS_EXTENSIONS<br/>(@plane/constants)"]
        FileTypeLib["file-type library<br/>(fileTypeFromBuffer)"]
    end

    Input --> ValidateName
    ValidateName -->|checks against| Dangerous
    Input --> DetectSig
    DetectSig -->|uses| FileTypeLib
    DetectSig --> ValidateType
    ValidateName --> ValidateType
    ValidateType --> GetMeta
    GetMeta --> GenPayload
```

**Analysis:**
- `validateFilename` checks for hidden files, path separators (`/`, `\`), and dangerous extensions defined in `DANGEROUS_EXTENSIONS` (`packages/constants/src/file.ts`) to prevent malicious uploads [packages/services/src/file/helper.ts:18-50]().
- `detectMimeTypeFromSignature` reads the first 4KB of a file buffer using `file-type` to detect the true MIME type from file signatures rather than trusting client headers [packages/services/src/file/helper.ts:70-82]().
- `generateFileUploadPayload` extracts signed upload fields from backend responses and builds a standard `FormData` payload [packages/services/src/file/helper.ts:58-63]().

**Sources:** [packages/services/src/file/helper.ts:1-133](), [packages/constants/src/file.ts:1-39]()

## Build and Package Configuration

The `@plane/services` package is structured as a modular TypeScript library built with `tsdown` and consumed across monorepo applications via workspace linking.

| Property / Tool | Configuration / Value |
|-----------------|----------------------|
| Package Name | `@plane/services` [packages/services/package.json:2]() |
| Module Format | ESM (`./dist/index.js`) [packages/services/package.json:7]() |
| Type Definitions | `./dist/index.d.ts` [packages/services/package.json:9]() |
| Bundler | `tsdown` [packages/services/package.json:15]() |
| Core Dependency | `axios`, `file-type`, `@plane/types`, `@plane/constants` [packages/services/package.json:25-28]() |

**Sources:** [packages/services/package.json:1-35]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/live/src/lib/pdf/styles.ts](apps/live/src/lib/pdf/styles.ts)
- [apps/space/hooks/use-editor-flagging.ts](apps/space/hooks/use-editor-flagging.ts)
- [apps/space/store/cycle.store.ts](apps/space/store/cycle.store.ts)
- [apps/space/store/helpers/base-issues.store.ts](apps/space/store/helpers/base-issues.store.ts)
- [apps/space/store/instance.store.ts](apps/space/store/instance.store.ts)
- [apps/space/store/issue-detail.store.ts](apps/space/store/issue-detail.store.ts)
- [apps/space/store/issue-filters.store.ts](apps/space/store/issue-filters.store.ts)
- [apps/space/store/issue.store.ts](apps/space/store/issue.store.ts)
- [apps/space/store/label.store.ts](apps/space/store/label.store.ts)
- [apps/space/types/issue.d.ts](apps/space/types/issue.d.ts)
- [packages/constants/package.json](packages/constants/package.json)
- [packages/constants/src/issue/common.ts](packages/constants/src/issue/common.ts)
- [packages/editor/package.json](packages/editor/package.json)
- [packages/hooks/package.json](packages/hooks/package.json)
- [packages/i18n/package.json](packages/i18n/package.json)
- [packages/logger/package.json](packages/logger/package.json)
- [packages/services/package.json](packages/services/package.json)
- [packages/shared-state/package.json](packages/shared-state/package.json)
- [packages/types/package.json](packages/types/package.json)
- [packages/types/src/issues/issue.ts](packages/types/src/issues/issue.ts)
- [packages/typescript-config/package.json](packages/typescript-config/package.json)
- [packages/utils/package.json](packages/utils/package.json)

</details>



This page covers the MobX-based state management architecture used across Plane's frontend applications. It details the `@plane/shared-state` package, local store implementations in applications like `apps/space` and `apps/web`, and how these state containers interact with React components and API services.

---

## Overview

Plane's frontend applications use [MobX](https://mobx.js.org/) as the primary client-side state management solution. The architecture is class-based: domain objects and views are modeled as observable store classes, and React components subscribe to them via observers.

The underlying libraries used together comprise:

| Library | Role |
|---|---|
| `mobx` | Core reactivity primitives (`observable`, `action`, `computed`, `runInAction`) |
| `mobx-utils` | Utility helpers such as `computedFn` |
| `zod` | Schema validation within shared state packages |

Sources: [packages/shared-state/package.json:30-33]()

---

## Package Structure

The state management surface is divided into shared packages and application-specific layers:

1. **`@plane/shared-state`** (`packages/shared-state/`) — A dedicated workspace package holding state logic shared across multiple internal applications. It leverages `zod` for validation and `mobx` for reactivity.
2. **Per-app local stores** — Applications define extensive local store classes for domain entities like issues, comments, projects, and users (e.g., `apps/space/store/issue-detail.store.ts`).

### `@plane/shared-state` Dependencies
The shared state package relies on utility libraries for data handling and ID generation.

Sources: [packages/shared-state/package.json:25-34]()

---

## Store Implementation Patterns

Stores in Plane follow a class-based composition pattern to handle complex domain logic, data fetching, and optimistic updates. Observables are explicitly registered using `makeObservable` or decorators, and asynchronous state mutations are wrapped in `runInAction`.

### Domain Store: IssueDetailStore
The `IssueDetailStore` class in `apps/space` manages issue metadata, peeking mechanics, comments, and reactions, using `computedFn` for efficient parameterized lookups.

**Diagram: Issue Detail Store Architecture**
This diagram bridges the natural language concept of "Issue Detail State" to specific code entities in `apps/space/store/issue-detail.store.ts`.

```mermaid
classDiagram
    class "IssueDetailStore" {
        <<class>>
        +boolean loader
        +any error
        +string peekId
        +IPeekMode peekMode
        +Record~string, IIssue~ details
        +setPeekId(issueID) void
        +setPeekMode(mode) void
        +getIssueById(issueId) IIssue
        +fetchIssueDetails(anchor, issueID) Promise
        +addIssueComment(anchor, issueID, data) Promise
    }
    class "SitesIssueService" {
        <<class>>
        +retrieve(anchorId, issueId) Promise
        +listComments(anchor, issueID) Promise
        +addComment(anchor, issueID, data) Promise
    }

    "IssueDetailStore" --> "SitesIssueService" : "uses"
```
Sources: [apps/space/store/issue-detail.store.ts:20-99]()

| Store Class / Interface | Key Observables / Properties | Purpose |
|---|---|---|
| `IIssueDetailStore` / `IssueDetailStore` | `loader`, `peekId`, `peekMode`, `details` | Manages issue peek states, comment threads, reactions, and voting actions. |
| `TBaseIssue` / `TIssue` | `id`, `sequence_id`, `state_id`, `priority`, `tempId` | Data type definitions for work items, supporting optimistic updates via `tempId`. |

Sources: [apps/space/store/issue-detail.store.ts:20-61](), [packages/types/src/issues/issue.ts:45-104]()

---

## Data Flow and React Integration

Components interact with stores through hooks or direct store references. The typical data flow involves a user interaction triggering an action on a store, which invokes an API service, receives the payload, and updates observables inside a `runInAction` block to trigger targeted component re-renders.

**Diagram: State Data Flow (Issue Comment and Fetch)**
This diagram maps the process of fetching issue details and adding comments through the MobX store to the backend services.

```mermaid
sequenceDiagram
    participant UI as "React Component"
    participant Store as "IssueDetailStore"
    participant Service as "SitesIssueService"
    participant API as "Backend API"

    UI->>Store: fetchIssueDetails(anchor, issueID)
    Store->>Store: loader = true
    Store->>Service: retrieve(anchorId, issueId)
    Service->>API: GET /api/.../issues/{id}/
    API-->>Service: Issue Payload
    Service->>Service: listComments(anchor, issueID)
    Service-->>Store: Issue Details & Comments
    Note over Store: action: runInAction()
    Store->>Store: details[issueID] = response
    Store->>Store: loader = false
    Store-->>UI: Trigger Re-render (Observable Change)
```

Sources: [apps/space/store/issue-detail.store.ts:127-169]()

---

## Component Access Patterns

Components access stores via application-specific context providers or root store hooks. 
- **Peek Overviews**: Components leverage `peekId` and `peekMode` observables to render side-panels or modals for work items.
- **Computed Filters**: Stores employ `computedFn` from `mobx-utils` to memoize parameterized queries across large issue maps [apps/space/store/issue-detail.store.ts:116-119]().

Sources: [packages/shared-state/package.json:30-31](), [apps/space/store/issue-detail.store.ts:116-119]()

---

## Internationalization State

The `@plane/i18n` package coordinates localization state alongside UI packages, ensuring locale switches propagate cleanly across dependent packages without full page reloads.

Sources: [packages/i18n/package.json:29-33]()

---

# Page: Utility Library

# Utility Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/plane/authentication/adapter/error.py](apps/api/plane/authentication/adapter/error.py)
- [apps/space/helpers/authentication.helper.tsx](apps/space/helpers/authentication.helper.tsx)
- [apps/space/helpers/common.helper.ts](apps/space/helpers/common.helper.ts)
- [apps/space/helpers/string.helper.ts](apps/space/helpers/string.helper.ts)
- [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/projects/[projectId]/automations/page.tsx](apps/web/app/(all)/[workspaceSlug]/(settings)/settings/projects/[projectId]/automations/page.tsx)
- [apps/web/components/settings/profile/content/pages/general/form.tsx](apps/web/components/settings/profile/content/pages/general/form.tsx)
- [apps/web/helpers/authentication.helper.tsx](apps/web/helpers/authentication.helper.tsx)
- [packages/constants/src/auth/index.ts](packages/constants/src/auth/index.ts)
- [packages/utils/src/auth.ts](packages/utils/src/auth.ts)
- [packages/utils/src/common.ts](packages/utils/src/common.ts)
- [packages/utils/src/datetime.ts](packages/utils/src/datetime.ts)
- [packages/utils/src/get-icon-for-link.ts](packages/utils/src/get-icon-for-link.ts)
- [packages/utils/src/index.ts](packages/utils/src/index.ts)
- [packages/utils/src/string.ts](packages/utils/src/string.ts)
- [packages/utils/src/url.ts](packages/utils/src/url.ts)
- [packages/utils/src/validation.ts](packages/utils/src/validation.ts)

</details>



## Introduction and Scope

The `@plane/utils` package (`packages/utils/src/index.ts` [packages/utils/src/index.ts:1-43]()) provides a centralized collection of helper functions, formatting utilities, validation routines, URL parsers, and content sanitization wrappers utilized across all Plane frontend applications and shared packages. 

The library exports modular sub-packages handling specific domains such as strings (`packages/utils/src/string.ts` [packages/utils/src/string.ts:1-198]()), URLs and IP validation (`packages/utils/src/url.ts` [packages/utils/src/url.ts:1-189]()), security and input validation (`packages/utils/src/validation.ts` [packages/utils/src/validation.ts:1-181]()), authentication primitives (`packages/utils/src/auth.ts` [packages/utils/src/auth.ts:1-83]()), and date-fns wrappers (`packages/utils/src/datetime.ts` [packages/utils/src/datetime.ts:1-174]()).

Sources: `packages/utils/src/index.ts` [packages/utils/src/index.ts:1-43](), `packages/utils/src/string.ts` [packages/utils/src/string.ts:1-198](), `packages/utils/src/url.ts` [packages/utils/src/url.ts:1-189](), `packages/utils/src/validation.ts` [packages/utils/src/validation.ts:1-181](), `packages/utils/src/auth.ts` [packages/utils/src/auth.ts:1-83](), `packages/utils/src/datetime.ts` [packages/utils/src/datetime.ts:1-174]()

---

## String Manipulation and Content Sanitization

String utilities handle casing transformations, truncation, avatar name derivation, and HTML sanitization using `sanitize-html`.

### Key Functions

- `addSpaceIfCamelCase(str)`: Inserts spaces between camelCase words using regex matching (`/([a-z])([A-Z])/g`) [packages/utils/src/string.ts:18-24]().
- `replaceUnderscoreIfSnakeCase(str)`: Replaces underscores with spaces [packages/utils/src/string.ts:33-33]().
- `getAvatarName(label)`: Cleans user labels for avatar initials by stripping standalone parenthetical tokens like `(you)` via `PARENTHETICAL_TOKEN_RE` [packages/utils/src/string.ts:97-114]().
- `sanitizeHTML(htmlString)`: Strips all HTML tags and trims whitespace using `sanitizeHtml(htmlString, { allowedTags: [] })` [packages/utils/src/string.ts:147-150]().
- `stripAndTruncateHTML(html, length)`: Combines `sanitizeHTML` and `truncateText` [packages/utils/src/string.ts:162-162]().
- `checkEmailValidity(email)`: Validates email format against standard regex [packages/utils/src/string.ts:171-180]().

### Diagram: Text Processing & Sanitization Pipeline

```mermaid
graph TD
    InputHTML["Input HTML String"] --> SanitizeFn["sanitizeHTML(htmlString)"]
    SanitizeFn --> StripTags["sanitize-html (allowedTags: [])"]
    StripTags --> TrimSpace["Trim Whitespace"]
    TrimSpace --> CleanText["Clean Plain Text"]
    CleanText --> TruncateFn["stripAndTruncateHTML(html, length)"]
    TruncateFn --> FinalOutput["Truncated Output"]

    UserLabel["User Name Label e.g. 'Jane Doe (you)'"] --> AvatarFn["getAvatarName(label)"]
    AvatarFn --> RegexFilter["PARENTHETICAL_TOKEN_RE Filter"]
    RegexFilter --> AvatarOutput["Avatar Initials Input 'Jane Doe'"]
```

Sources: `packages/utils/src/string.ts` [packages/utils/src/string.ts:1-198]()

---

## URL Parsing, Validation, and Link Icon Resolution

URL helpers (`packages/utils/src/url.ts` [packages/utils/src/url.ts:1-189]()) provide robust hostname extraction, TLD verification against known lists, IP address parsing, and localhost detection. Additionally, `@plane/utils` includes `getIconForLink` (`packages/utils/src/get-icon-for-link.ts` [packages/utils/src/get-icon-for-link.ts:1-71]()) to match URLs against regex patterns and return appropriate icons.

### Key Functions

- `isValidIPv4(ip)` / `isValidIPv6(ip)`: Validates IP addresses using explicit regex patterns (`IPV4_REGEX`, `IPV6_REGEX`) [packages/utils/src/url.ts:16-43]().
- `extractHostname(url)`: Strips protocols, auth credentials, paths, queries, hashes, and ports to return the core hostname [packages/utils/src/url.ts:86-104]().
- `extractTLD(urlString)`: Validates top-level domains against `tlds.ts` [packages/utils/src/url.ts:7-156]().
- `getIconForLink(url)`: Matches URLs against `SOCIAL_MEDIA_MATCHERS`, `PRODUCTIVITY_MATCHERS`, `FILE_TYPE_MATCHERS`, and `OTHER_MATCHERS`, falling back to `LinkOutline` [packages/utils/src/get-icon-for-link.ts:34-71]().

### Diagram: URL and Link Icon Resolution Flow

```mermaid
graph TD
    InputURL["Input URL String e.g. 'https://github.com/makeplane/plane'"] --> Lowercase["toLowerCase()"]
    Lowercase --> MatcherCheck["Match against SOCIAL_MEDIA_MATCHERS / PRODUCTIVITY_MATCHERS"]
    MatcherCheck --> RegexTest["pattern.test(lowerUrl)"]
    RegexTest -- Match Found --> ReturnIcon["Return Specific Icon (e.g. Github)"]
    RegexTest -- No Match --> Fallback["Return LinkOutline"]

    URLInput["Raw URL / IP"] --> ExtractHost["extractHostname(url)"]
    ExtractHost --> IPCheck["validateIPAddress(ip)"]
    IPCheck --> TLDCheck["extractTLD(urlString)"]
```

Sources: `packages/utils/src/url.ts` [packages/utils/src/url.ts:1-189](), `packages/utils/src/get-icon-for-link.ts` [packages/utils/src/get-icon-for-link.ts:1-71]()

---

## Input Validation and Security

Input validation utilities (`packages/utils/src/validation.ts` [packages/utils/src/validation.ts:1-181]()) enforce OWASP input validation guidelines using an allowlist approach. They block injection-risk characters (`< > ' " % # { } [ ] * ^ !`) to prevent XSS, SQL injection, and template injection while supporting international unicode characters (`\p{L}`).

### Key Regex Constants and Validators

- `PERSON_NAME_REGEX`: Allows Unicode letters, spaces, hyphens, and apostrophes [packages/utils/src/validation.ts:26-26]().
- `DISPLAY_NAME_REGEX`: Allows Unicode letters, numbers, underscores, periods, and hyphens [packages/utils/src/validation.ts:34-34]().
- `COMPANY_NAME_REGEX`: Allows Unicode letters, numbers, spaces, underscores, and hyphens [packages/utils/src/validation.ts:42-42]().
- `SLUG_REGEX`: Allows Unicode letters, numbers, underscores, and hyphens [packages/utils/src/validation.ts:56-56]().
- `validatePersonName(name)`: Validates name length ($\le 50$), checks for injection risk characters, and tests against `PERSON_NAME_REGEX` [packages/utils/src/validation.ts:72-90]().
- `validateCompanyName(companyName, required)`: Validates organization names ($\le 80$ chars), checks for alphanumeric characters via `HAS_ALPHANUMERIC_REGEX` [packages/utils/src/validation.ts:150-172]().

Sources: `packages/utils/src/validation.ts` [packages/utils/src/validation.ts:1-181]()

---

## Authentication and Password Utilities

The authentication helper module (`packages/utils/src/auth.ts` [packages/utils/src/auth.ts:1-83]()) calculates password strength levels (`PasswordStrength` enum) and returns granular criteria status for password requirement indicators.

### Key Functions

- `getPasswordStrength(password)`: Evaluates password length ($\ge 8$) and presence of uppercase, lowercase, digits, and special characters, returning an `E_PASSWORD_STRENGTH` enum value [packages/utils/src/auth.ts:26-46]().
- `getPasswordCriteria(password)`: Generates an array of `PasswordCriteria` objects (`length`, `uppercase`, `lowercase`, `number`, `special`) with individual validation states [packages/utils/src/auth.ts:57-83]().

Sources: `packages/utils/src/auth.ts` [packages/utils/src/auth.ts:1-83](), `packages/constants/src/auth/index.ts` [packages/constants/src/auth/index.ts:1-41]()

---

## Date and Time Helpers

Date utilities (`packages/utils/src/datetime.ts` [packages/utils/src/datetime.ts:1-174]()) wrap `date-fns` functions to provide consistent formatting across user interfaces and payloads.

### Key Functions

- `renderFormattedDate(date, formatToken)`: Parses date input and formats it with a default token of `MMM dd, yyyy` [packages/utils/src/datetime.ts:19-38]().
- `renderFormattedPayloadDate(date)`: Formats date values into `yyyy-MM-dd` for API payloads [packages/utils/src/datetime.ts:64-74]().
- `findTotalDaysInRange(startDate, endDate, inclusive)`: Computes total days between date bounds [packages/utils/src/datetime.ts:111-127]().
- `calculateTimeAgo(time)`: Computes relative time differences from ISO strings or Date objects [packages/utils/src/datetime.ts:171-174]().

Sources: `packages/utils/src/datetime.ts` [packages/utils/src/datetime.ts:1-174]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/app/entry.client.tsx](apps/admin/app/entry.client.tsx)
- [apps/live/src/services/api.service.ts](apps/live/src/services/api.service.ts)
- [apps/space/app/entry.client.tsx](apps/space/app/entry.client.tsx)
- [apps/web/app/entry.client.tsx](apps/web/app/entry.client.tsx)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/app/provider.tsx](apps/web/app/provider.tsx)
- [apps/web/app/root.tsx](apps/web/app/root.tsx)
- [packages/services/src/api.service.ts](packages/services/src/api.service.ts)
- [packages/services/src/helpers/index.ts](packages/services/src/helpers/index.ts)
- [packages/services/src/helpers/url.test.ts](packages/services/src/helpers/url.test.ts)
- [packages/services/src/helpers/url.ts](packages/services/src/helpers/url.ts)
- [packages/services/src/index.ts](packages/services/src/index.ts)

</details>



This document provides a high-level overview of Plane's frontend architecture, covering the three main frontend applications (`web`, `admin`, `space`), their bootstrapping mechanisms, shared API services, and the overarching design patterns. The architecture follows a monorepo structure built on React Router 7, Vite, and modular TypeScript packages.

For detailed information, refer to the child pages:
- Technology Stack: See [Technology Stack](#4.1)
- Application Structure: See [Application Structure](#4.2)
- Common UI Components: See [Common UI Components](#4.3)
- Issue Management UI: See [Issue Management UI](#4.4)
- Project and Workspace UI: See [Project and Workspace UI](#4.5)
- Cycles and Modules UI: See [Cycles and Modules UI](#4.6)
- Admin (God Mode) Console: See [Admin (God Mode) Console](#4.7)

---

## Application Bootstrapping and Layout Architecture

The frontend applications (`web`, `admin`, and `space`) use React Router 7 for routing and client-side hydration. The root entry point `apps/web/app/root.tsx` defines the document skeleton, SEO metadata, theme handling via `ThemeProvider`, and fallback states (`HydrateFallback`, `ErrorBoundary`) [apps/web/app/root.tsx:56-138](). 

Beneath the root level, pathless layout routes such as `AppShellLayout` in `apps/web/app/layout.tsx` inject global middleware (e.g., canonical trailing slash enforcement) and mount the `AppProvider` container [apps/web/app/layout.tsx:15-37]().

**Diagram: Application Initialization Flow (Natural Language Space to Code Entity Space)**

```mermaid
graph TD
    RootRoute[""Root Layout"<br/>apps/web/app/root.tsx"] --> ClientEntry[""Client Entry"<br/>apps/web/app/entry.client.tsx"]
    ClientEntry --> InitI18n[""i18n Initialization"<br/>initPromise"]
    InitI18n --> Hydrate[""Hydrate Router"<br/>hydrateRoot"]
    Hydrate --> AppShell[""App Shell Layout"<br/>apps/web/app/layout.tsx"]
    AppShell --> Middleware[""Trailing Slash Middleware"<br/>trailingSlashRedirectMiddleware"]
    Middleware --> Provider[""App Provider"<br/>apps/web/app/provider.tsx"]
    Provider --> Store[""Store Provider"<br/>StoreProvider"]
    Provider --> Translation[""Translation Provider"<br/>TranslationProvider"]
    Provider --> Instances[""Instance Wrapper"<br/>InstanceWrapper"]
```

**Sources:** [apps/web/app/root.tsx:56-138](), [apps/web/app/layout.tsx:15-37](), [apps/web/app/provider.tsx:33-56](), [apps/web/app/entry.client.tsx:7-50]()

---

## State Management and Service Architecture

Frontend applications communicate with the Django backend through shared service abstractions located in `@plane/services`. The foundational base class `APIService` (defined in `packages/services/src/api.service.ts`) configures axios instances with credentials and automatic URL sanitization [packages/services/src/api.service.ts:15-42](). 

Request URLs pass through normalization helpers (`normalizeAPIRequestURL` and `ensureAPITrailingSlash` in `packages/services/src/helpers/url.ts`) to ensure compatibility with Django's trailing-slash routing expectations while preserving signed object storage URLs [packages/services/src/helpers/url.ts:22-53]().

**Diagram: API Service and Request Pipeline**

```mermaid
graph LR
    ClientCode[""API Client Class"<br/>APIService"] --> Axios[""Axios Instance"<br/>axiosInstance"]
    Axios --> Interceptor[""Request Interceptor"<br/>axiosInstance.interceptors.request"]
    Interceptor --> Normalizer[""URL Normalizer"<br/>normalizeAPIRequestURL"]
    Normalizer --> Slasher[""Trailing Slash Helper"<br/>ensureAPITrailingSlash"]
    Slasher --> Backend[""Django Backend API Endpoint""]
```

**Sources:** [packages/services/src/api.service.ts:15-42](), [packages/services/src/helpers/url.ts:22-53]()

---

## Frontend Applications Overview

Plane's frontend codebase partitions user experiences across three distinct applications:
1. **Web Application (`apps/web`)**: The primary project management workspace. It features full work item tracking, cycles, modules, intake workflows, views, and integrated rich-text collaboration. For details on its internal routing and layouts, see [Application Structure](#4.2); for issue-specific UI components, see [Issue Management UI](#4.4).
2. **Admin Application (`apps/admin`)**: A dedicated interface for system administrators ("God Mode") managing instance configuration, authentication providers, and workspace settings. For details, see [Admin (God Mode) Console](#4.7).
3. **Space Application (`apps/space`)**: A lightweight, public-facing viewer for project documentation and read-only issue boards.

For deep dives into the underlying technologies such as React 19, React Router 7, Vite, and MobX, consult [Technology Stack](#4.1).

**Sources:** [apps/web/app/layout.tsx:28-38](), [apps/web/app/provider.tsx:33-56]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/package.json](apps/admin/package.json)
- [apps/admin/vite.config.ts](apps/admin/vite.config.ts)
- [apps/live/package.json](apps/live/package.json)
- [apps/live/src/env.ts](apps/live/src/env.ts)
- [apps/space/package.json](apps/space/package.json)
- [apps/space/vite.config.ts](apps/space/vite.config.ts)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This page documents the frontend technology stack used across the Plane monorepo, detailing the core frameworks, build tooling, styling architectures, and client-side state management layers. For information about backend systems, see [Backend Architecture](#5). For specific package implementations, see [Shared Packages](#3).

---

## Overview

The Plane frontend stack is engineered around modern, high-performance web tooling designed to maximize developer velocity and runtime performance. All three client-facing applications (`web`, `admin`, and `space`) share a unified foundational dependency stack, with package versions strictly governed through `pnpm` workspace catalogs and global resolutions.

**Sources:** [pnpm-lock.yaml:1-84](), [pnpm-workspace.yaml:1-40](), [package.json:1-43]()

---

## Core Framework Stack

The application relies on React 19, React Router, TypeScript, and Vite for its execution and compilation runtime. 

```mermaid
graph TB
    subgraph "Runtime Layer"
        React["React 19.2.8<br/>UI Framework"]
        ReactDOM["React DOM 19.2.8<br/>DOM Rendering"]
    end
    
    subgraph "Routing and Build Integration"
        ReactRouter["React Router 8.3.0<br/>Client & SSR Routing"]
        ViteConfig["defineConfig()<br/>apps/web/vite.config.ts"]
        ReactRouterDev["@react-router/dev<br/>Build System"]
    end
    
    subgraph "Static Analysis"
        TypeScript["TypeScript 5.8.3<br/>Static Types"]
        TSConfig["tsconfig.json<br/>Workspace Config"]
    end
    
    React --> ReactDOM
    React --> ReactRouter
    ReactRouter --> ReactRouterDev
    ReactRouterDev --> ViteConfig
    TypeScript --> TSConfig
    TypeScript --> React
```

**Sources:** [pnpm-workspace.yaml:146-184](), [apps/web/vite.config.ts:1-38]()

---

## React and React Router

### React 19.2.8

The UI component hierarchy is built on React 19, taking advantage of modern concurrent rendering features, improved hooks, and strict hydration consistency across SSR targets:

| Package | Version | Purpose |
|---------|---------|---------|
| `react` | 19.2.8 | Core React library with concurrent processing |
| `react-dom` | 19.2.8 | DOM-specific bindings and rendering methods |
| `react-is` | 19.2.8 | Element inspection utilities |

**Sources:** [pnpm-workspace.yaml:146-152](), [apps/web/package.json:54-59]()

### React Router 8.3.0

React Router provides advanced client-side navigation alongside server-side data loading and rendering capabilities. The workspace leverages the complete React Router toolchain:

| Package | Version | Purpose |
|---------|---------|---------|
| `react-router` | 8.3.0 | Core routing engine and route hooks |
| `@react-router/node` | 8.3.0 | Node.js adapter for server runtimes |
| `@react-router/serve` | 8.3.0 | Production server entry point helper |
| `@react-router/dev` | 8.3.0 | Compiler and bundler plugin integration |

**Application execution scripts:**
- **web:** `react-router dev --port 3000` [apps/web/package.json:8](), `serve -s build/client -l 3000` [apps/web/package.json:11]()
- **admin:** `react-router dev --port 3001` [apps/admin/package.json:9](), `serve -s build/client -l 3001` [apps/admin/package.json:12]()
- **space:** `react-router dev --port 3002` [apps/space/package.json:8](), `react-router-serve ./build/server/index.js` [apps/space/package.json:11]()

The `space` application utilizes full Server-Side Rendering (SSR) via `react-router-serve`, whereas `web` and `admin` build static bundles served via `serve`.

**Sources:** [apps/web/package.json:7-11](), [apps/admin/package.json:8-12](), [apps/space/package.json:7-11](), [pnpm-workspace.yaml:156]()

---

## TypeScript Configuration

All codebases across the monorepo compile under strict TypeScript settings enforced by `@plane/typescript-config`. Workspace type dependencies are unified in the root catalog:

```yaml
# Catalog definitions in pnpm-workspace.yaml
"@types/react": "19.2.17"
"@types/react-dom": "19.2.3"
"@types/node": "22.12.0"
"typescript": "5.8.3"
```

**Sources:** [pnpm-workspace.yaml:83-86](), [pnpm-workspace.yaml:177]()

---

## Build System and Task Orchestration

### Vite 8.2.4 and Build Pipeline

Vite serves as the primary development server and builder for all front-end applications, incorporating path resolution plugins and compatibility shims.

```mermaid
graph LR
    subgraph "Build Configuration Space"
        ViteTS["tsconfigPaths()<br/>apps/web/vite.config.ts"]
        PluginRR["reactRouter()<br/>apps/web/vite.config.ts"]
        ConfigDef["defineConfig()<br/>apps/web/vite.config.ts"]
    end
    
    subgraph "Output Bundles"
        ClientBundle["Client Assets<br/>build/client"]
        ServerBundle["SSR Build<br/>build/server"]
    end
    
    ConfigDef --> PluginRR
    ConfigDef --> ViteTS
    PluginRR --> ClientBundle
    PluginRR --> ServerBundle
```

**Sources:** [apps/web/vite.config.ts:1-38](), [pnpm-workspace.yaml:183]()

### tsdown 0.16.0

Shared packages and background microservices (such as `apps/live`) use `tsdown` for packaging ESM-compliant modules with integrated type generation.

**Sources:** [apps/live/package.json:16](), [pnpm-workspace.yaml:174]()

---

## Styling System

Tailwind CSS provides the low-level utility styling system, paired with `@plane/tailwind-config`. Dynamic themes are handled via CSS custom properties and custom data attributes:

```css
/* Defined in packages/tailwind-config variables */
@custom-variant dark (&:where([data-theme*="dark"], [data-theme*="dark"] *));
@custom-variant dark-high-contrast (&:where([data-theme="dark-contrast"], [data-theme="dark-contrast"] *));

:root {
  --alpha-white-100: oklch(1 0 0 / 5%);
}
```

Typography styles are enhanced using the `@tailwindcss/typography` plugin across rich text components.

**Sources:** [pnpm-workspace.yaml:172](), [apps/web/package.json:75-76]()

---

## Monorepo Tooling

The repository relies on `pnpm` workspace protocols and Turborepo task caching:
- **pnpm 11.10.0+**: Workspace isolation and dependency management via catalog definitions.
- **Turborepo 2.10.11**: Orchestration engine running tasks concurrently (`pnpm dev`, `pnpm build`, `pnpm check`).

**Sources:** [package.json:8-19](), [package.json:42](), [pnpm-lock.yaml:176]()

---

## Code Quality and Linter Tooling

To guarantee code consistency and fast execution times, the monorepo utilizes Rust-based linters and formatters hooked directly into git operations via `husky` and `lint-staged`.

| Tool | Role | Configuration Pointer |
|------|------|------------------------|
| `oxlint` | High-performance AST linting | [package.json:35-37]() |
| `oxfmt` | Code formatting engine | [package.json:31-34]() |
| `husky` | Git hook execution | [package.json:20]() |

**Sources:** [package.json:20-38](), [pnpm-workspace.yaml:138-139]()

---

## State Management and Data Fetching

### MobX 6.12.0

Client-side reactive state is coordinated via MobX stores in `@plane/shared-state`. Components bind to store states utilizing `mobx-react`.

```typescript
// Pattern used across observer-wrapped components
export const Component = observer(function Component() {
  // reactive store tracking
});
```

**Sources:** [pnpm-workspace.yaml:134-136](), [apps/web/package.json:35]()

### SWR 2.4.2 and Axios 1.20.0

Server-state is synchronized through `swr` hooks wrapping centralized `axios` HTTP clients configured inside `@plane/services`.

**Sources:** [pnpm-workspace.yaml:92](), [pnpm-workspace.yaml:170]()

---

## Real-Time Collaboration Stack

The real-time collaborative editing layer is driven by the `apps/live` server working alongside `@plane/editor`, utilizing Effect.js for functional error handling and Hocuspocus for Yjs WebSocket synchronization.

```mermaid
graph TB
    subgraph "Code Entity Space: apps/live"
        EnvVal["envSchema<br/>apps/live/src/env.ts"]
        EnvLoad["env = validateEnv()<br/>apps/live/src/env.ts"]
        ServerCore["@hocuspocus/server<br/>apps/live/package.json"]
        EffectRuntime["effect 3.20.0<br/>apps/live/package.json"]
    end
    
    subgraph "Editor Package"
        TiptapCore["@tiptap/core<br/>Editor Framework"]
        YjsCRDT["yjs 13.6.20<br/>CRDT Protocol"]
    end

    EnvVal --> EnvLoad
    EnvLoad --> ServerCore
    EffectRuntime --> ServerCore
    ServerCore --> YjsCRDT
    TiptapCore --> YjsCRDT
```

**Sources:** [apps/live/src/env.ts:13-42](), [apps/live/package.json:30-65]()

---

# Page: Application Structure

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/app/(all)/(dashboard)/general/form.tsx](apps/admin/app/(all)/(dashboard)/general/form.tsx)
- [apps/admin/app/(all)/(dashboard)/sidebar-dropdown.tsx](apps/admin/app/(all)/(dashboard)/sidebar-dropdown.tsx)
- [apps/admin/app/(all)/(dashboard)/workspace/page.tsx](apps/admin/app/(all)/(dashboard)/workspace/page.tsx)
- [apps/admin/app/(all)/(home)/sign-in-form.tsx](apps/admin/app/(all)/(home)/sign-in-form.tsx)
- [apps/admin/app/root.tsx](apps/admin/app/root.tsx)
- [apps/admin/components/authentication/gitea-config.tsx](apps/admin/components/authentication/gitea-config.tsx)
- [apps/admin/components/authentication/github-config.tsx](apps/admin/components/authentication/github-config.tsx)
- [apps/admin/components/authentication/gitlab-config.tsx](apps/admin/components/authentication/gitlab-config.tsx)
- [apps/admin/components/authentication/google-config.tsx](apps/admin/components/authentication/google-config.tsx)
- [apps/admin/components/common/controller-input.tsx](apps/admin/components/common/controller-input.tsx)
- [apps/admin/components/common/header/index.tsx](apps/admin/components/common/header/index.tsx)
- [apps/admin/components/instance/setup-form.tsx](apps/admin/components/instance/setup-form.tsx)
- [apps/space/app/error.tsx](apps/space/app/error.tsx)
- [apps/space/app/issues/[anchor]/layout.tsx](apps/space/app/issues/[anchor]/layout.tsx)
- [apps/space/app/not-found.tsx](apps/space/app/not-found.tsx)
- [apps/space/app/page.tsx](apps/space/app/page.tsx)
- [apps/space/app/root.tsx](apps/space/app/root.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar-wrapper.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar-wrapper.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/layout.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/layout.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(settings)/layout.tsx](apps/web/app/(all)/[workspaceSlug]/(settings)/layout.tsx)
- [apps/web/app/(all)/[workspaceSlug]/layout.tsx](apps/web/app/(all)/[workspaceSlug]/layout.tsx)

</details>



This document describes the internal structure of the three frontend applications in the Plane monorepo: `web`, `admin`, and `space`. It covers their routing architecture, initialization flow, layout wrapping, entry points, and how they consume shared packages and state.

## Application Overview

The Plane monorepo contains three React-based frontend applications, each serving a distinct purpose and managed via pnpm workspaces:

| Application | Port | Purpose | Primary Users | Entry File / Root |
|-------------|------|---------|---------------|-------------------|
| `web` | 3000 | Main project management interface | Workspace members | `apps/web/app/root.tsx` [apps/web/app/root.tsx:1]() |
| `admin` | 3001 | Instance administration ("God Mode") | Instance administrators | `apps/admin/app/root.tsx` [apps/admin/app/root.tsx:1]() |
| `space` | 3002 | Public-facing project interface | Guest viewers, unauthenticated users | `apps/space/app/root.tsx` [apps/space/app/root.tsx:1]() |

Sources: [apps/web/package.json:1-86](), [apps/admin/package.json:1-61](), [apps/space/package.json:1-66]()

---

## Core Application Bootstrapping

Applications bootstrap by wrapping their component trees in contextual providers for routing, internationalization, themes, and reactive MobX stores.

### Web and Space Bootstrapping Flow
The `space` application uses `AppProviders` inside `apps/space/app/root.tsx` to handle authentication, data fetching, and layout context [apps/space/app/root.tsx:53-70](). 

```mermaid
graph TD
    Root["Root [apps/space/app/root.tsx]"] --> AppProviders["AppProviders [apps/space/app/providers.tsx]"]
    AppProviders --> HomePage["HomePage [apps/space/app/page.tsx]"]
    HomePage --> CheckAuth{"currentUser && isAuthenticated"}
    CheckAuth -- "Yes" --> NextPathCheck{"next_path valid?"}
    NextPathCheck -- "Yes" --> RouterReplace["router.replace(nextPath)"]
    NextPathCheck -- "No" --> UserLoggedIn["UserLoggedIn [apps/space/components/account/user-logged-in.tsx]"]
    CheckAuth -- "No" --> AuthView["AuthView [apps/space/components/views]"]

    Sources: [apps/space/app/root.tsx:53-70](), [apps/space/app/page.tsx:24-55]()
```

Sources: [apps/space/app/root.tsx:53-70](), [apps/space/app/page.tsx:24-55]()

### Admin Authentication and Setup
The `admin` application handles instance administration through dedicated entry views such as `InstanceSignInForm` [apps/admin/app/(all)/(home)/sign-in-form.tsx:53]() and `InstanceSetupForm` [apps/admin/components/instance/setup-form.tsx:64](). It requests CSRF tokens via `AuthService` before submitting credentials to the backend [apps/admin/app/(all)/(home)/sign-in-form.tsx:70-72]().

```mermaid
graph TD
    AdminRoot["AdminRoot [apps/admin/app/root.tsx]"] --> SignInForm["InstanceSignInForm [apps/admin/app/(all)/(home)/sign-in-form.tsx]"]
    SignInForm --> RequestCSRF["authService.requestCSRFToken()"]
    RequestCSRF --> PostAction["form method='POST' action='/api/instances/admins/sign-in/'"]
    PostAction --> Dashboard["DashboardLayout [apps/admin/app/(all)/(dashboard)]"]

    Sources: [apps/admin/app/(all)/(home)/sign-in-form.tsx:53-127]()
```

Sources: [apps/admin/app/(all)/(home)/sign-in-form.tsx:53-127](), [apps/admin/components/instance/setup-form.tsx:64-162]()

---

## Layout and Navigation Structure

### Workspace Layout Architecture (`web`)
The `web` application uses nested React Router layouts under `[workspaceSlug]` to provide authentication checking, rail visibility contexts, global modals, and sidebar wrappers [apps/web/app/(all)/[workspaceSlug]/layout.tsx:15-30]().

```mermaid
graph TD
    WorkspaceLayout["WorkspaceLayout [apps/web/app/(all)/[workspaceSlug]/layout.tsx]"] --> AuthWrap["AuthenticationWrapper"]
    AuthWrap --> WorkspaceAuth["WorkspaceAuthWrapper"]
    WorkspaceAuth --> RailProv["AppRailVisibilityProvider"]
    RailProv --> ContentWrap["WorkspaceContentWrapper"]
    ContentWrap --> GlobalModals["GlobalModals [workspaceSlug]"]
    ContentWrap --> Outlet["Outlet [Projects/Settings/etc]"]

    Sources: [apps/web/app/(all)/[workspaceSlug]/layout.tsx:15-30]()
```

Sources: [apps/web/app/(all)/[workspaceSlug]/layout.tsx:15-30]()

### Project Sidebar and Extended Sidebars
Inside project views, `WorkspaceLayout` coordinates project lists, search queries, modal triggers, and drag-and-drop sorting via `ExtendedProjectSidebar` and `ExtendedSidebarWrapper` [apps/web/app/(all)/[workspaceSlug]/(projects)/layout.tsx:14-30](), [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx:32-100]().

```mermaid
graph TD
    ProjLayout["WorkspaceLayout [apps/web/app/(all)/[workspaceSlug]/(projects)/layout.tsx]"] --> Sidebar["ProjectAppSidebar"]
    ProjLayout --> ExtSidebar["ExtendedProjectSidebar [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx]"]
    ProjLayout --> MainOutlet["main Outlet [apps/web/app/(all)/[workspaceSlug]/(projects)/layout.tsx]"]
    ExtSidebar --> Wrapper["ExtendedSidebarWrapper [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar-wrapper.tsx]"]
    Wrapper --> SearchInput["InputGroup Search [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx:136]"]
    Wrapper --> ProjectList["List ScrollArea [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx:161]"]

    Sources: [apps/web/app/(all)/[workspaceSlug]/(projects)/layout.tsx:14-30](), [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx:32-167]()
```

Sources: [apps/web/app/(all)/[workspaceSlug]/(projects)/layout.tsx:14-30](), [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx:32-167](), [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar-wrapper.tsx:27-62]()

### Public Space Layout (`space`)
The `space` app renders public anchors through `IssuesLayout` [apps/space/app/issues/[anchor]/layout.tsx:96-146](). It fetches server-side metadata via a React Router `loader` and configures layout views using SWR [apps/space/app/issues/[anchor]/layout.tsx:32-54](), [apps/space/app/issues/[anchor]/layout.tsx:103-119]().

Sources: [apps/space/app/issues/[anchor]/layout.tsx:32-146]()

---

## State Management and Data Flow

Applications combine **MobX** reactive stores with **SWR** server-state caching:
- **MobX Stores**: Managed through provider contexts in `web` and `space` apps, tracking theme state, workspace preferences, and user permissions (`useUser`, `useProject`, `useAppTheme`) [apps/space/app/page.tsx:25](), [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx:42-44]().
- **SWR Hooks**: Used for asynchronous data fetches such as public anchor metadata, publish settings, and CSRF token retrieval [apps/space/app/issues/[anchor]/layout.tsx:103-119](), [apps/admin/app/(all)/(home)/sign-in-form.tsx:70-72]().

Sources: [apps/space/app/page.tsx:24-35](), [apps/space/app/issues/[anchor]/layout.tsx:103-119](), [apps/admin/app/(all)/(home)/sign-in-form.tsx:70-72]()

---

## Error Handling and Entry Points Summary

Each application defines root-level error boundaries and fallback states:
- `web`: Uses `CustomErrorComponent` via `ErrorBoundary` in root.
- `space`: Uses `ErrorPage` and `HydrateFallback` featuring `LogoSpinner` [apps/space/app/root.tsx:90-100]().
- `admin`: Integrates form error handlers (`authErrorHandler`) and banner notifications [apps/admin/app/(all)/(home)/sign-in-form.tsx:103-110]().

Sources: [apps/space/app/root.tsx:90-100](), [apps/admin/app/(all)/(home)/sign-in-form.tsx:103-110]()

---

# Page: Common UI Components

# Common UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/app/(all)/(dashboard)/authentication/page.tsx](apps/admin/app/(all)/(dashboard)/authentication/page.tsx)
- [apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx](apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx)
- [apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx](apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx)
- [apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx](apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx)
- [apps/admin/styles/globals.css](apps/admin/styles/globals.css)
- [apps/space/styles/globals.css](apps/space/styles/globals.css)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/star-us-link.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/star-us-link.tsx)
- [apps/web/helpers/cover-image.helper.ts](apps/web/helpers/cover-image.helper.ts)
- [apps/web/styles/globals.css](apps/web/styles/globals.css)

</details>



This document describes Plane's common UI component system, focusing on the modal system, form components, dropdowns, headers, global styles, and shared UI patterns that provide consistent interface building blocks across all frontend applications (`web`, `admin`, `space`).

For UI components specific to issue management, see page 4.4. For the overall frontend architecture, see page 4.1.

## Package Structure

Common UI components are distributed across core styling and design system packages, heavily relying on `@makeplane/propel` for design system primitives, dialogs, inputs, buttons, and switches, alongside application-specific layout blocks and global CSS rules.

### Package Architecture

**Component package relationships and major exports**

```mermaid
graph TB
    subgraph Apps["Frontend Applications"]
        web["apps/web"]
        admin["apps/admin"]
        space["apps/space"]
    end

    subgraph UIPackages["UI and Design System Packages"]
        propel["@makeplane/propel"]
        tailwindConfig["@plane/tailwind-config"]
        editor["@plane/editor"]
    end

    subgraph PropelComponents["@makeplane/propel exports"]
        button["button/Button"]
        dialog["dialog/Dialog"]
        inputField["input-field/InputField"]
        select["select/Select"]
        switchComp["switch/Switch"]
        toast["toast/setToast"]
        tooltip["tooltip/Tooltip"]
    end

    subgraph GlobalStyles["Global Styles & Helpers"]
        webGlobals["apps/web/styles/globals.css"]
        adminGlobals["apps/admin/styles/globals.css"]
        coverHelper["apps/web/helpers/cover-image.helper.ts"]
    end

    web --> propel
    admin --> propel
    space --> propel
    web --> webGlobals
    admin --> adminGlobals
    space --> spaceGlobals["apps/space/styles/globals.css"]

    propel --> button
    propel --> dialog
    propel --> inputField
    propel --> select
    propel --> switchComp
    propel --> toast
    propel --> tooltip

    web --> coverHelper
```

Sources: `[apps/admin/styles/globals.css:1-48]`, `[apps/web/styles/globals.css:1-95]`, `[apps/space/styles/globals.css:1-47]()`

---

## Modal System

Plane utilizes robust modal and dialog patterns using `@makeplane/propel/components/dialog` for interactive dialog workflows, instance management, and configuration tests.

### Dialog Implementation (`@makeplane/propel/components/dialog`)

Modals such as `SendTestEmailModal` use composed dialog components (`Dialog`, `DialogContent`, `DialogMain`, `DialogHeader`, `DialogHeading`, `DialogTitle`, `DialogBody`, `DialogActions`) with state management handled locally or through parent triggers (`[apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx:36-147]()`).

**Test Email Modal Flow**

```mermaid
sequenceDiagram
    participant "ParentComponent"
    participant "SendTestEmailModal"
    participant "InstanceService"
    participant "User"

    "ParentComponent"->>"SendTestEmailModal": "isOpen={true}"
    "SendTestEmailModal"->>"User": "Render dialog content & InputField"
    "User"->>"SendTestEmailModal": "Enter receiver email & submit"
    "SendTestEmailModal"->>"InstanceService": "sendTestEmail(receiverEmail)"
    alt Success
        "InstanceService"-->>"SendTestEmailModal": "Resolves successfully"
        "SendTestEmailModal"->>"User": "Display success step state"
    else Failure
        "InstanceService"-->>"SendTestEmailModal": "Rejects with error"
        "SendTestEmailModal"->>"User": "Display failure step message"
    end
```

Sources: `[apps/admin/app/(all)/(dashboard)/email/test-email-modal.tsx:36-70]()`

---

## Form Components and Controls

Forms across `web` and `admin` applications leverage `react-hook-form` controllers combined with `@makeplane/propel` form primitives like `InputField`, `Select`, and `Switch`.

### Form Control Integration

Forms handle user input validation, slug generation, email configurations, and authentication toggles. For example, `WorkspaceCreateForm` utilizes `InputField` and `Select` with `react-hook-form` validation rules (`[apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx:45-186]()`). Similarly, `InstanceEmailForm` uses `ControllerInput` and `Select` dropdowns to manage SMTP security options (`[apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx:51-192]()`).

**Form Submission & Configuration Architecture**

```mermaid
graph TB
    subgraph FormLayer["Form Components"]
        createForm["WorkspaceCreateForm\n(form.tsx)"]
        emailForm["InstanceEmailForm\n(email-config-form.tsx)"]
        authPage["InstanceAuthenticationPage\n(page.tsx)"]
    end

    subgraph HookForm["React Hook Form Controller"]
        useForm["useForm & Controller"]
    end

    subgraph PropelInputs["Propel Primitives"]
        inputField["InputField"]
        selectComp["Select / SelectTrigger"]
        switchComp["Switch"]
    end

    subgraph StoreServices["Stores & Services"]
        instanceStore["useInstance() / useWorkspace()"]
        serviceLayer["InstanceWorkspaceService / InstanceService"]
    end

    createForm --> useForm
    emailForm --> useForm
    authPage --> switchComp
    
    useForm --> inputField
    useForm --> selectComp
    
    createForm --> instanceStore
    emailForm --> instanceStore
    authPage --> instanceStore
    
    instanceStore --> serviceLayer
```

Sources: `[apps/admin/app/(all)/(dashboard)/workspace/create/form.tsx:45-92]()`, `[apps/admin/app/(all)/(dashboard)/email/email-config-form.tsx:44-126]()`, `[apps/admin/app/(all)/(dashboard)/authentication/page.tsx:44-100]()`

---

## Headers and Layout Components

Application headers provide contextual navigation, breadcrumbs, search shortcuts, and action triggers.

### Workspace Dashboard Header

The `WorkspaceDashboardHeader` component uses `@plane/blocks/layout` (`Header`, `Header.LeftItem`, `Header.RightItem`), `@plane/blocks/breadcrumb` (`Breadcrumbs`), and propel components (`Button`, `IconButton`) to construct top-level headers (`[apps/web/app/(all)/[workspaceSlug]/(projects)/header.tsx:21-65]()`). It also integrates with home store hooks (`useHome`) to toggle widget settings (`[apps/web/app/(all)/[workspaceSlug]/(projects)/header.tsx:25-25]`).

**Header Layout Composition**

```mermaid
graph TB
    subgraph HeaderComponent["WorkspaceDashboardHeader (header.tsx)"]
        headerRoot["Header (@plane/blocks/layout)"]
        leftItem["Header.LeftItem"]
        rightItem["Header.RightItem"]
        breadcrumbs["Breadcrumbs & BreadcrumbLink"]
        widgetButton["Button / IconButton (Manage Widgets)"]
    end

    headerRoot --> leftItem
    headerRoot --> rightItem
    leftItem --> breadcrumbs
    rightItem --> widgetButton
```

Sources: `[apps/web/app/(all)/[workspaceSlug]/(projects)/header.tsx:21-64]()`

---

## Global Styles and Asset Helpers

### Global Styles and Tailwind Configuration

All frontend apps import Tailwind design tokens and propel styles within their respective `globals.css` files (`[apps/admin/styles/globals.css:1-6]()`, `[apps/web/styles/globals.css:1-5]()`, `[apps/space/styles/globals.css:1-3]()`). They define custom theme variables, custom progress bar styling (`bprogress`), and utility classes like `.shadow-custom` and `.backdrop-blur-custom` (`[apps/admin/styles/globals.css:8-47]()`, `[apps/web/styles/globals.css:24-94]()`).

### Cover Image Helpers

Image selection and management logic is centralized in helper utilities such as `cover-image.helper.ts`, which maps static cover images (`STATIC_COVER_IMAGES`), validates static vs. uploaded vs. Unsplash image sources, and resolves correct display URLs (`[apps/web/helpers/cover-image.helper.ts:48-159]()`).

**Cover Image Resolution Flow**

```mermaid
graph TB
    inputURL["Cover Image URL / Asset"] --> checkStatic["isStaticCoverImage()"]
    checkStatic -- "Yes" --> returnStatic["Return local static asset"]
    checkStatic -- "No" --> checkType["getCoverImageType()"]
    
    checkType -->|"Unsplash"| returnUnsplash["Return Unsplash URL as-is"]
    checkType -->|"Uploaded Asset"| returnFile["Processed via getFileURL()"]
```

Sources: `[apps/web/helpers/cover-image.helper.ts:104-159]()`

---

# Page: Issue Management UI

# Issue Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/live/src/lib/pdf/styles.ts](apps/live/src/lib/pdf/styles.ts)
- [apps/space/hooks/use-editor-flagging.ts](apps/space/hooks/use-editor-flagging.ts)
- [apps/space/store/cycle.store.ts](apps/space/store/cycle.store.ts)
- [apps/space/store/helpers/base-issues.store.ts](apps/space/store/helpers/base-issues.store.ts)
- [apps/space/store/instance.store.ts](apps/space/store/instance.store.ts)
- [apps/space/store/issue-detail.store.ts](apps/space/store/issue-detail.store.ts)
- [apps/space/store/issue-filters.store.ts](apps/space/store/issue-filters.store.ts)
- [apps/space/store/issue.store.ts](apps/space/store/issue.store.ts)
- [apps/space/store/label.store.ts](apps/space/store/label.store.ts)
- [apps/space/types/issue.d.ts](apps/space/types/issue.d.ts)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/browse/[workItem]/work-item-header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/browse/[workItem]/work-item-header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/archives/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/archives/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(list)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(list)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(list)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(list)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(detail)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(detail)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(list)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(list)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(detail)/[viewId]/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(detail)/[viewId]/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(list)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(list)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/workspace-views/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/workspace-views/header.tsx)
- [packages/constants/src/issue/common.ts](packages/constants/src/issue/common.ts)
- [packages/types/src/issues/issue.ts](packages/types/src/issues/issue.ts)

</details>



## Purpose and Scope

This document details the user interface components, modals, intake flows, and architecture for managing work items (issues) in the Plane web and space applications. It covers:

- **Issue Peek Overview**: The side-drawer, modal, and full-screen system for viewing work item details.
- **Issue Main Content**: Components for title input (`IssueTitleInput`), rich-text descriptions (`DescriptionInput`), and user reactions.
- **Property Management**: UI components for managing states, priorities, assignees, labels, and issue types (`IssueTypeSwitcher`).
- **Issue Activity & Comments**: The chronological feed of changes, comments, and discussions powered by stores like `IssueDetailStore` [apps/space/store/issue-detail.store.ts:53-99]().
- **Issue Relations & Hierarchy**: Management of parent-child relationships, sub-issues, and linking.
- **Issue Creation Modals**: Forms and flows for creating and updating work items across projects, cycles, and modules.

For information about the underlying MobX state management, see [State Management](#3.9). For details about the collaborative editor, see [Rich Text Editor](#3.4).

Sources: `[apps/space/store/issue-detail.store.ts:53-99](), [packages/types/src/issues/issue.ts:1-225]()`

---

## Architectural Overview

The Issue Management UI is built as a layered system comprising presentation components, form management, and state synchronization. It utilizes core types like `TIssue`, `IIssue`, and store types like `EIssuesStoreType` to abstract CRUD actions across different contexts (standard issues, intake, or epics).

### System Architecture and Code Mapping

```mermaid
graph TB
    subgraph "Code Entity Space"
        IssueDetailStore["IssueDetailStore (apps/space/store/issue-detail.store.ts)"]
        BaseIssueType["TIssue (packages/types/src/issues/issue.ts)"]
        SpaceIssueType["IIssue (apps/space/types/issue.d.ts)"]
        CycleHeader["CycleIssuesHeader (apps/web/.../cycles/(detail)/header.tsx)"]
        ModuleHeader["ModuleIssuesHeader (apps/web/.../modules/(detail)/header.tsx)"]
    end

    subgraph "Natural Language Space"
        WorkItemModal["Work Item Peek Modal"]
        IssueContent["Rich-Text Content & Title"]
        HeaderNav["Project/Cycle/Module Headers"]
    end

    HeaderNav --> CycleHeader
    HeaderNav --> ModuleHeader
    WorkItemModal --> IssueDetailStore
    IssueContent --> BaseIssueType
    IssueContent --> SpaceIssueType
```

Sources: `[apps/space/store/issue-detail.store.ts:53-99](), [packages/types/src/issues/issue.ts:90-104](), [apps/space/types/issue.d.ts:36-63](), [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:57-80]()`

---

## Issue Peek Overview System

The Peek Overview system provides a flexible container for viewing issues in different modes: side peek, modal, or full screen.

### View Configuration and Redirection
The peek system supports various operational contexts defined by `EIssuesStoreType` and `IWorkItemPeekOverview` [packages/types/src/issues/issue.ts:30-43, 220-225](). It handles:
- **Peek Modes**: Defined via `IPeekMode` as `"side" | "modal" | "full"` [apps/space/types/issue.d.ts:65]().
- **State Tracking**: Managed via MobX observables in stores such as `IssueDetailStore` (`peekId`, `peekMode`) [apps/space/store/issue-detail.store.ts:57-58]().

### Peek Modes Table

| Mode | Description | CSS / Layout Behavior |
| :--- | :--- | :--- |
| `side` | Right-side drawer | Slides in from the right viewport boundary |
| `modal` | Centered overlay dialog | Renders as a floating overlay centered on screen |
| `full` | Full-screen viewport takeover | Expands to occupy the complete viewport container |

Sources: `[apps/space/store/issue-detail.store.ts:53-76](), [apps/space/types/issue.d.ts:65](), [packages/types/src/issues/issue.ts:220-225]()`

---

## Issue Content & Editing Data Flow

The issue detail views and editing components interact with underlying services to synchronize updates (such as comments, reactions, and votes).

### Data Flow for Issue Details and Comments

```mermaid
sequenceDiagram
    participant User as "User Interface"
    participant Store as "IssueDetailStore (apps/space/store/issue-detail.store.ts)"
    participant Service as "SitesIssueService (@plane/services)"
    participant API as "Backend REST API"

    User->>Store: fetchIssueDetails(anchor, issueID)
    Store->>Service: retrieve(anchor, issueID)
    Service->>API: GET /issues/:id/
    API-->>Service: Issue payload
    Service-->>Store: Return issue details
    Store->>Service: listComments(anchor, issueID)
    Service->>API: GET /comments/
    API-->>Service: Comments list
    Service-->>Store: Return comments
    Store-->>User: Update MobX observables (details map)
```

Sources: `[apps/space/store/issue-detail.store.ts:146-169]()`

---

## Issue Properties & Sidebar

Properties are managed across workspace headers, project views, and detail sidebars. Navigational headers such as `CycleIssuesHeader`, `ModuleIssuesHeader`, and `ProjectViewIssuesHeader` integrate breadcrumbs, filters (`IIssueDisplayFilterOptions`, `IIssueDisplayProperties`), and quick actions [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:57-110](), [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx:53-114](), [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(detail)/[viewId]/header.tsx:48-111]().

### Property Management Components

| Component | File Reference | Role |
| :--- | :--- | :--- |
| `CycleIssuesHeader` | `cycles/(detail)/header.tsx` | Cycle-specific header with layout & filters toggle |
| `ModuleIssuesHeader` | `modules/(detail)/header.tsx` | Module-specific header with work item counters |
| `ProjectViewIssuesHeader` | `views/(detail)/[viewId]/header.tsx` | Custom view header with publish link & breadcrumb switcher |
| `PagesListHeader` | `pages/(list)/header.tsx` | Page creation header and access specifier controls |

Sources: `[apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:57-110](), [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx:53-114](), [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(detail)/[viewId]/header.tsx:48-111](), [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(list)/header.tsx:29-63]()`

---

## Activity Feed and Discussion

The activity and comment architecture relies on store methods defined in `IssueDetailStore` to manage comments, assets, reactions, and votes [apps/space/store/issue-detail.store.ts:38-50]().

### Key Store Actions in `IssueDetailStore`
- `addIssueComment`: Submits a new comment payload via `SitesIssueService` and appends it to local state [apps/space/store/issue-detail.store.ts:171-185]().
- `updateIssueComment`: Optimistically updates comment text in MobX observables before dispatching API updates [apps/space/store/issue-detail.store.ts:187-205]().
- `addIssueReaction` / `removeIssueReaction`: Manages emoji reactions on work items [apps/space/store/issue-detail.store.ts:46-47]().
- `addIssueVote` / `removeIssueVote`: Handles voting actions (`1` or `-1`) for public and intake work items [apps/space/store/issue-detail.store.ts:49-50]().

Sources: `[apps/space/store/issue-detail.store.ts:38-50, 171-205]()`

---

## Backend Integration and Types

The frontend issue management components consume core data structures defined in `@plane/types` and application-specific types:
- `TIssue`: Base type defining identifiers, states, priorities (`TIssuePriorities`), assignees, dates, and relation counts [packages/types/src/issues/issue.ts:45-104]().
- `IIssue`: Extended interface used in space and public views incorporating comments, reaction items, and vote items [apps/space/types/issue.d.ts:36-63]().
- `TBulkIssueProperties`: Defines mutable bulk properties such as `state_id`, `priority`, `label_ids`, and `assignee_ids` [packages/types/src/issues/issue.ts:140-151]().

Sources: `[packages/types/src/issues/issue.ts:45-151](), [apps/space/types/issue.d.ts:36-63]()`

---

# Page: Project and Workspace UI

# Project and Workspace UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar-wrapper.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar-wrapper.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/layout.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/layout.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(settings)/layout.tsx](apps/web/app/(all)/[workspaceSlug]/(settings)/layout.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/layout.tsx](apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/layout.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/members/page.tsx](apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/members/page.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/projects/[projectId]/layout.tsx](apps/web/app/(all)/[workspaceSlug]/(settings)/settings/projects/[projectId]/layout.tsx)
- [apps/web/app/(all)/[workspaceSlug]/layout.tsx](apps/web/app/(all)/[workspaceSlug]/layout.tsx)

</details>



## Purpose and Scope

This document covers the user interface components, layout architecture, routing patterns, and state interactions for workspace and project navigation in the Plane web application (`apps/web`). It focuses on structural UI elements that organize access to workspaces, projects, extended sidebars, and administrative settings.

**Scope:**
- Workspace routing layouts and authentication wrapping (`apps/web/app/(all)/[workspaceSlug]/layout.tsx` [apps/web/app/(all)/[workspaceSlug]/layout.tsx:1-30]()).
- Project and app extended sidebar navigation, drag-and-drop reordering, and collapsible views (`apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx` [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx:32-100]()).
- Workspace and project settings layouts and member management interfaces (`apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/members/page.tsx` [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/members/page.tsx:34-155]()).

**Related Pages:**
- For application structure, see [Application Structure](#4.2)
- For common UI components, see [Common UI Components](#4.3)
- For state management, see [State Management](#3.9)

Sources: [apps/web/app/(all)/[workspaceSlug]/layout.tsx:1-30](), [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx:32-100](), [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/members/page.tsx:34-155]()

---

## Workspace Layout and Routing Architecture

Plane uses React Router 7 file-based routing within the Next.js/Vite hybrid structure of `apps/web`. The workspace root layout `WorkspaceLayout` wraps all child routes under a specific workspace slug with authentication, application rail visibility, global modals, and content wrappers.

```mermaid
graph TB
    subgraph "Code Entity Space"
        WL["WorkspaceLayout\n(apps/web/app/(all)/[workspaceSlug]/layout.tsx)"]
        AW["AuthenticationWrapper"]
        WAW["WorkspaceAuthWrapper"]
        ARP["AppRailVisibilityProvider"]
        WCW["WorkspaceContentWrapper"]
        GM["GlobalModals"]
        OUT["Outlet"]
    end

    WL --> AW
    AW --> WAW
    WAW --> ARP
    ARP --> WCW
    WCW --> GM
    WCW --> OUT
```

The layout orchestrates security checks and global modal registrations before rendering any child routes (such as projects or settings):

```typescript
export default function WorkspaceLayout(props: Route.ComponentProps) {
  const { workspaceSlug } = props.params;

  return (
    <AuthenticationWrapper>
      <WorkspaceAuthWrapper>
        <AppRailVisibilityProvider>
          <WorkspaceContentWrapper>
            <GlobalModals workspaceSlug={workspaceSlug} />
            <Outlet />
          </WorkspaceContentWrapper>
        </AppRailVisibilityProvider>
      </WorkspaceAuthWrapper>
    </AuthenticationWrapper>
  );
}
```

Sources: [apps/web/app/(all)/[workspaceSlug]/layout.tsx:15-30]()

---

## Project Navigation and Extended Sidebars

Project and workspace navigation utilize collapsible extended sidebars managed by `ExtendedSidebarWrapper` [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar-wrapper.tsx:27-62](), `ExtendedProjectSidebar` [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx:32-100](), and `ExtendedAppSidebar` [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar.tsx:21-140]().

### Extended Sidebar Architecture

The extended sidebars support dynamic item filtering based on user permissions, local storage persistence for sidebar widths, and drag-and-drop reordering.

```mermaid
graph TB
    subgraph "Code Entity Space"
        ESW["ExtendedSidebarWrapper\n(extended-sidebar-wrapper.tsx)"]
        EPS["ExtendedProjectSidebar\n(extended-project-sidebar.tsx)"]
        EAS["ExtendedAppSidebar\n(extended-sidebar.tsx)"]
        UAT["useAppTheme()"]
        UP["useProject()"]
        UNP["useWorkspaceNavigationPreferences()"]
    end

    EPS --> ESW
    EAS --> ESW
    EPS -.reads.-> UP
    EPS -.reads.-> UAT
    EAS -.reads.-> UNP
    EAS -.reads.-> UAT
```

Project reordering inside `ExtendedProjectSidebar` computes index shifts and invokes `updateProjectView`:

```ts
const handleOnProjectDrop = (
  sourceId: string | undefined,
  destinationId: string | undefined,
  shouldDropAtEnd: boolean
) => {
  if (!sourceId || !destinationId || !workspaceSlug) return;
  if (sourceId === destinationId) return;

  const joinedProjectsList: TProject[] = [];
  joinedProjects.map((projectId) => {
    const projectDetails = getPartialProjectById(projectId);
    if (projectDetails) joinedProjectsList.push(projectDetails);
  });

  const sourceIndex = joinedProjects.indexOf(sourceId);
  const destinationIndex = shouldDropAtEnd ? joinedProjects.length : joinedProjects.indexOf(destinationId);

  const updatedSortOrder = orderJoinedProjects(sourceIndex, destinationIndex, sourceId, joinedProjectsList);
  if (updatedSortOrder != undefined)
    updateProjectView(workspaceSlug.toString(), sourceId, { sort_order: updatedSortOrder });
};
```

Sources: [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar-wrapper.tsx:27-62](), [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-project-sidebar.tsx:46-74](), [apps/web/app/(all)/[workspaceSlug]/(projects)/extended-sidebar.tsx:21-140]()

---

## Workspace and Project Settings Layouts

Settings pages are structured hierarchically under workspace and project slugs. Layout components like `WorkspaceSettingLayout` [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/layout.tsx:24-60]() and `ProjectDetailSettingsLayout` [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/projects/[projectId]/layout.tsx:19-42]() perform role-based authorization before rendering navigation sidebars and content outlets.

```mermaid
graph LR
    subgraph "Code Entity Space"
        WSL["WorkspaceSettingLayout\n(workspace settings layout.tsx)"]
        PDSL["ProjectDetailSettingsLayout\n(project details layout.tsx)"]
        UPR["useUserPermissions()"]
        SNV["SettingsMobileNav"]
        OSR["WorkspaceSettingsSidebarRoot"]
        PSR["ProjectSettingsSidebarRoot"]
    end

    WSL --> UPR
    WSL --> SNV
    WSL --> OSR
    PDSL --> PSR
    PDSL --> SettingsMobileNav
```

### Authorization Check in Workspace Settings

`WorkspaceSettingLayout` extracts the pathname to determine the `accessKey`, evaluates the user's role using `getWorkspaceRoleByWorkspaceSlug`, and checks `WORKSPACE_SETTINGS_ACCESS`:

```ts
const { accessKey } = pathnameToAccessKey(pathname);
const userWorkspaceRole = getWorkspaceRoleByWorkspaceSlug(workspaceSlug);

let isAuthorized: boolean | string = false;
if (pathname && workspaceSlug && userWorkspaceRole) {
  isAuthorized = WORKSPACE_SETTINGS_ACCESS[accessKey]?.includes(userWorkspaceRole as EUserWorkspaceRoles);
}
```

Sources: [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/layout.tsx:24-60](), [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/projects/[projectId]/layout.tsx:19-42]()

---

## Workspace Member Management UI

The workspace members settings page (`WorkspaceMembersSettingsPage`) handles member listings, search queries, role-based filters, and bulk invitations.

```mermaid
graph TB
    subgraph "Code Entity Space"
        WMSP["WorkspaceMembersSettingsPage\n(members/page.tsx)"]
        SWIM["SendWorkspaceInvitationModal"]
        MLFD["MemberListFiltersDropdown"]
        WML["WorkspaceMembersList"]
        UM["useMember()"]
        UUP["useUserPermissions()"]
    end

    WMSP --> SWIM
    WMSP --> MLFD
    WMSP --> WML
    WMSP -.uses.-> UM
    WMSP -.uses.-> UUP
```

### Member Management Implementation Highlights

- **Permissions Enforcement**: Validates whether the user has `ADMIN` or `MEMBER` permissions via `allowPermissions([EUserPermissions.ADMIN, EUserPermissions.MEMBER], EUserPermissionsLevel.WORKSPACE)` [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/members/page.tsx:50-53]().
- **Bulk Invitations**: Submits data via `inviteMembersToWorkspace(workspaceSlug, data)` and displays success or error toasts [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/members/page.tsx:55-80]().
- **Filtering**: Updates role filters through `filtersStore.updateFilters(...)` [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/members/page.tsx:83-91]().

Sources: [apps/web/app/(all)/[workspaceSlug]/(settings)/settings/(workspace)/members/page.tsx:34-155]()

---

# Page: Cycles and Modules UI

# Cycles and Modules UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/browse/[workItem]/work-item-header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/browse/[workItem]/work-item-header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/archives/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/archives/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(list)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(list)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(list)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(list)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(detail)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(detail)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(list)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(list)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(detail)/[viewId]/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(detail)/[viewId]/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(list)/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(list)/header.tsx)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/workspace-views/header.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/workspace-views/header.tsx)

</details>



## Purpose and Scope

This page documents the frontend UI layer for the **Cycles**, **Modules**, **Views**, and **Analytics** page components within the Plane web application (`apps/web`). It covers component hierarchies, header layouts, filtering controls, view modes, and how these entities integrate with the issue management system and MobX stores.

- For the underlying **TypeScript types**, see [Type System and Constants](#3.6).
- For the **MobX store** implementations, see [State Management](#3.9).
- For the **Django API endpoints**, see [API Views and Serializers](#5.3).

---

## Feature Overview

Cycles and Modules are the primary organizational units for work items within a project, alongside project/workspace views and analytics.

| Feature | Purpose | Implementation Detail |
|---|---|---|
| **Cycles** | Time-boxed iterations (sprints) for grouping issues. | Defined by `start_date` and `end_date`. Managed via `CycleService`. Header: `CycleIssuesHeader` [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:57](). |
| **Modules** | Logical groupings of issues (milestones/epics). | Not strictly time-bound. Managed via `ModuleService`. Header: `ModuleIssuesHeader` [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx:53](). |
| **Views** | Custom saved filter configurations for issues. | Project views (`ProjectViewIssuesHeader`) [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(detail)/[viewId]/header.tsx:48]() and Global/Workspace views (`GlobalIssuesHeader`) [apps/web/app/(all)/[workspaceSlug]/(projects)/workspace-views/header.tsx:36](). |
| **Analytics** | Cross-project and workspace-level metric dashboards. | Tabs-based analytics interface (`AnalyticsPage`) [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:25](). |

---

## Cycles and Modules Headers and Layouts

### Cycle Issues Header (`CycleIssuesHeader`)
The detail header for cycles provides rich breadcrumb navigation, cycle selection via `CycleSelect`, work item count badges, and action toggles [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:57-164]().
- **Breadcrumbs**: Integrates `CommonProjectBreadcrumbs` and a dropdown cycle selector for switching between completed and active cycles [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:133-163]().
- **Analytics Modal**: Triggers `WorkItemsModal` for cycle-specific metrics and reporting [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:61]().
- **Layout Selection**: Supports switching issue display layouts (`EIssueLayoutTypes`) via `LayoutSelection` and `DisplayFiltersSelection` [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:88-110]().

### Module Issues Header (`ModuleIssuesHeader`)
Similar to cycles, the module detail view uses `ModuleIssuesHeader` to render module-specific breadcrumbs, `ModuleSelect` dropdowns, and quick actions [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx:53-156]().
- **Sidebar Toggle**: Manages local storage persistence for collapsing or expanding the module sidebar (`module_sidebar_collapsed`) [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx:76]().

Sources: [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:57-164](), [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx:53-156]()

**Title: Cycle and Module Header Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CycleRoute["Cycle Detail Route"]
        ModuleRoute["Module Detail Route"]
    end

    subgraph "Code Entity Space"
        CIHeader["CycleIssuesHeader"]
        MIHeader["ModuleIssuesHeader"]
        CycleSel["CycleSelect Component"]
        ModuleSel["ModuleSelect Component"]
        WorkModal["WorkItemsModal"]
    end

    CycleRoute --> CIHeader
    ModuleRoute --> MIHeader
    CIHeader --> CycleSel
    CIHeader --> WorkModal
    MIHeader --> ModuleSel
    MIHeader --> WorkModal
```
Sources: [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:57](), [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx:53]()

---

## Views UI (Project Views and Global Views)

Views allow users to persist custom filter configurations across issues.
- **Project View Issues Header (`ProjectViewIssuesHeader`)**: Manages individual project view details, navigation selection using `BreadcrumbNavigationSelect`, layout changes, and filter updates via `useIssues(EIssuesStoreType.PROJECT_VIEW)` [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(detail)/[viewId]/header.tsx:48-111]().
- **Global Issues Header (`GlobalIssuesHeader`)**: Manages workspace-level views, distinguishing between default global views (`DEFAULT_GLOBAL_VIEWS_LIST`) and custom workspace views (`useGlobalView`) [apps/web/app/(all)/[workspaceSlug]/(projects)/workspace-views/header.tsx:36-83]().

Sources: [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/views/(detail)/[viewId]/header.tsx:48-111](), [apps/web/app/(all)/[workspaceSlug]/(projects)/workspace-views/header.tsx:36-83]()

---

## Analytics Page Components

The analytics feature is organized as a tabbed interface located at `/[workspaceSlug]/analytics/[tabId]` [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:25]().

### Component Architecture
- **AnalyticsPage Component**: The main route component (`AnalyticsPage`) checks workspace project existence and renders a Propel `Tabs` component with an underline variant [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:25-60]().
- **Tabs Integration**: Tabs are dynamically generated using the `useAnalyticsTabs` hook based on the `workspaceSlug` [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:48]().
- **Actions and Filtering**: Includes `AnalyticsFilterActions` in the header bar for filtering metric scopes [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:79]().
- **Empty States**: If no projects exist in the workspace, renders `EmptyStateDetailed` with permissions checks (`allowPermissions`) [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:42-108]().

Sources: [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:25-116]()

**Title: Analytics Tab Routing Data Flow**
```mermaid
sequenceDiagram
    participant Route as AnalyticsPage
    participant Hook as useAnalyticsTabs
    participant Tabs as Propel Tabs
    participant Panel as TabsPanel

    Route->>Hook: useAnalyticsTabs(workspaceSlug)
    Hook-->>Route: ANALYTICS_TABS[]
    Route->>Tabs: render Tabs (variant: "underline", value: selectedTab)
    loop For each Tab
        Tabs->>Panel: TabsPanel(key: tab.key)
        Panel->>Route: render tab.content()
    end
```
Sources: [apps/web/app/(all)/[workspaceSlug]/(projects)/analytics/[tabId]/page.tsx:48-89]()

---

## State Management and Issue Integration

Cycles and Modules integrate deeply with the `BaseIssuesStore` and specific helper stores for group-by operations and filtering:
- **Grouping**: Layout utilities retrieve cycle and module details to partition issues into columns.
- **Store Hooks**: `useCycle`, `useModule`, `useIssues`, and `useProject` coordinate state synchronization between route parameters and MobX stores.

Sources: [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/cycles/(detail)/header.tsx:73-75](), [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/modules/(detail)/header.tsx:67-71]()

---

# Page: Admin (God Mode) Console

# Admin (God Mode) Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/app/(all)/(dashboard)/ai/form.tsx](apps/admin/app/(all)/(dashboard)/ai/form.tsx)
- [apps/admin/app/(all)/(dashboard)/authentication/gitea/form.tsx](apps/admin/app/(all)/(dashboard)/authentication/gitea/form.tsx)
- [apps/admin/app/(all)/(dashboard)/authentication/github/form.tsx](apps/admin/app/(all)/(dashboard)/authentication/github/form.tsx)
- [apps/admin/app/(all)/(dashboard)/authentication/gitlab/form.tsx](apps/admin/app/(all)/(dashboard)/authentication/gitlab/form.tsx)
- [apps/admin/app/(all)/(dashboard)/authentication/google/form.tsx](apps/admin/app/(all)/(dashboard)/authentication/google/form.tsx)
- [apps/admin/app/(all)/(dashboard)/general/form.tsx](apps/admin/app/(all)/(dashboard)/general/form.tsx)
- [apps/admin/app/(all)/(dashboard)/image/form.tsx](apps/admin/app/(all)/(dashboard)/image/form.tsx)
- [apps/admin/app/(all)/(dashboard)/sidebar-dropdown.tsx](apps/admin/app/(all)/(dashboard)/sidebar-dropdown.tsx)
- [apps/admin/app/(all)/(dashboard)/sidebar-help-section.tsx](apps/admin/app/(all)/(dashboard)/sidebar-help-section.tsx)
- [apps/admin/app/(all)/(dashboard)/sidebar-menu.tsx](apps/admin/app/(all)/(dashboard)/sidebar-menu.tsx)
- [apps/admin/app/(all)/(dashboard)/workspace/page.tsx](apps/admin/app/(all)/(dashboard)/workspace/page.tsx)
- [apps/admin/app/(all)/(home)/auth-banner.tsx](apps/admin/app/(all)/(home)/auth-banner.tsx)
- [apps/admin/app/(all)/(home)/auth-helpers.tsx](apps/admin/app/(all)/(home)/auth-helpers.tsx)
- [apps/admin/app/(all)/(home)/sign-in-form.tsx](apps/admin/app/(all)/(home)/sign-in-form.tsx)
- [apps/admin/components/authentication/gitea-config.tsx](apps/admin/components/authentication/gitea-config.tsx)
- [apps/admin/components/authentication/github-config.tsx](apps/admin/components/authentication/github-config.tsx)
- [apps/admin/components/authentication/gitlab-config.tsx](apps/admin/components/authentication/gitlab-config.tsx)
- [apps/admin/components/authentication/google-config.tsx](apps/admin/components/authentication/google-config.tsx)
- [apps/admin/components/common/controller-input.tsx](apps/admin/components/common/controller-input.tsx)
- [apps/admin/components/common/header/index.tsx](apps/admin/components/common/header/index.tsx)
- [apps/admin/components/instance/setup-form.tsx](apps/admin/components/instance/setup-form.tsx)
- [apps/api/plane/license/api/views/__init__.py](apps/api/plane/license/api/views/__init__.py)
- [apps/api/plane/license/api/views/configuration.py](apps/api/plane/license/api/views/configuration.py)
- [apps/api/plane/license/management/commands/configure_instance.py](apps/api/plane/license/management/commands/configure_instance.py)
- [apps/api/plane/license/urls.py](apps/api/plane/license/urls.py)
- [apps/api/plane/utils/instance_config_variables/__init__.py](apps/api/plane/utils/instance_config_variables/__init__.py)
- [apps/api/plane/utils/instance_config_variables/core.py](apps/api/plane/utils/instance_config_variables/core.py)
- [apps/api/plane/utils/instance_config_variables/extended.py](apps/api/plane/utils/instance_config_variables/extended.py)
- [packages/services/src/instance/instance.service.ts](packages/services/src/instance/instance.service.ts)
- [packages/types/src/instance/auth.ts](packages/types/src/instance/auth.ts)
- [packages/types/src/instance/email.ts](packages/types/src/instance/email.ts)

</details>



## Purpose and Scope
This document covers the technical architecture, implementation details, data flows, and configuration forms of the Plane Admin Application (`apps/admin`), commonly referred to as the "God Mode" console. It details how instance-wide variables are structured, securely stored, and modified via the Django backend API and Next.js frontend forms, including authentication providers (Google, GitHub, GitLab, Gitea), email/SMTP testing, AI/LLM settings, and instance bootstrap sequences.

---

## 1. Admin Application Structure and Navigation
The admin application is a standalone Next.js app located in `apps/admin`. It communicates with the Django REST API (`apps/api`) via typed services such as `InstanceService` [packages/services/src/instance/instance.service.ts:25-144] and `AuthService`.

Navigation and user session states are managed through components like `AdminSidebarDropdown`, which supports collapsed sidebar states, user profile presentation via `Avatar`, theme toggling, and explicit CSRF-protected form submissions for administrative sign-out [`apps/admin/app/(all)/(dashboard)/sidebar-dropdown.tsx:33-130`]().

```mermaid
graph TD
    subgraph "Frontend [apps/admin]"
        A["AdminSidebarDropdown()"] -->|Sign Out Form| B["AuthService.requestCSRFToken()"]
        C["InstanceSignInForm()"] -->|POST /api/instances/admins/sign-in/| D["Django API"]
    end
    subgraph "Backend [apps/api]"
        D --> E["Admin Authentication Pipeline"]
    end
```
**Sources:** `apps/admin/app/(all)/(dashboard)/sidebar-dropdown.tsx:33-130`, `apps/admin/app/(all)/(home)/sign-in-form.tsx:53-180`, `packages/services/src/instance/instance.service.ts:25-144`

---

## 2. Instance Bootstrap and Admin Authentication
Before an instance can be used, an initial admin user and configuration must be established. The `InstanceSetupForm` component handles initial bootstrap parameters [apps/admin/components/instance/setup-form.tsx:64-163] while `InstanceSignInForm` handles subsequent administrative authentication sessions [apps/admin/app/(all)/(home)/sign-in-form.tsx:53-180].

```mermaid
title "Admin Authentication and Setup Data Flow"
graph TD
    subgraph "Client Layer [apps/admin]"
        SF["InstanceSetupForm()"] -->|POST /api/instances/admins/sign-up/| BE["Django Backend"]
        SI["InstanceSignInForm()"] -->|POST /api/instances/admins/sign-in/| BE
    end
    subgraph "Server Layer [apps/api]"
        BE -->|Validate & Create Admin| DB[(Instance Database)]
        DB -->|Session Cookie Set| SF
    end
```
**Sources:** `apps/admin/app/(all)/(home)/sign-in-form.tsx:53-180`, `apps/admin/components/instance/setup-form.tsx:64-163`

---

## 3. Instance Configuration Backend and Variable Management
Instance variables are defined centrally and loaded into the database during deployment or migrations via management commands and API endpoints.

### Core Configuration Lists
Environment variables are mapped into categories inside `apps/api/plane/utils/instance_config_variables/core.py`. These include authentication toggles, workspace creation limits, and external service credentials [apps/api/plane/utils/instance_config_variables/core.py:8-244].

### Management Commands
The `configure_instance` management command iterates through `instance_config_variables`, checks for existence, handles encryption for sensitive keys (e.g., client secrets, passwords, API keys) using `encrypt_data`, and saves instances of `InstanceConfiguration` [apps/api/plane/license/management/commands/configure_instance.py:16-41].

### Configuration Endpoint
The `InstanceConfigurationEndpoint` view manages fetching and bulk-updating configurations via REST. It enforces `InstanceAdminPermission` and utilizes response caching [apps/api/plane/license/api/views/configuration.py:32-60]:
- `get()`: Retrieves all `InstanceConfiguration` records serialized via `InstanceConfigurationSerializer` [apps/api/plane/license/api/views/configuration.py:35-39].
- `patch()`: Filters incoming keys, encrypts sensitive fields if `is_encrypted` is true, performs a `bulk_update()`, and invalidates cache paths [apps/api/plane/license/api/views/configuration.py:41-60].

```mermaid
title "Configuration Update Data Flow to Code Entities"
graph TD
    subgraph "Frontend Entity Space"
        CF["InstanceGoogleConfigForm()"] -->|updateInstanceConfigurations()| IS["InstanceService.updateConfigurations()"]
    end
    subgraph "Backend Entity Space"
        IS -->|PATCH /api/instances/configurations/| ICE["InstanceConfigurationEndpoint.patch()"]
        ICE -->|Encrypt Sensitive Data| ED["encrypt_data()"]
        ICE -->|Bulk Update| IC["InstanceConfiguration.objects.bulk_update()"]
        IC --> DB[(Database)]
    end
```
**Sources:** `apps/api/plane/utils/instance_config_variables/core.py:8-244`, `apps/api/plane/license/management/commands/configure_instance.py:16-41`, `apps/api/plane/license/api/views/configuration.py:32-60`, `packages/services/src/instance/instance.service.ts:108-114`

---

## 4. Authentication Provider Configuration Forms
Plane supports multiple OAuth authentication providers (Google, GitHub, GitLab, Gitea) alongside standard email/password and magic links [packages/types/src/instance/auth.ts:7-34].

### Provider Forms Architecture
Each authentication provider features a dedicated form component leveraging `react-hook-form` and shared UI primitives (`ControllerInput`, `ControllerSwitch`, `CopyField`) [apps/admin/app/(all)/(dashboard)/authentication/google/form.tsx:40-173, apps/admin/app/(all)/(dashboard)/authentication/github/form.tsx:40-181, apps/admin/app/(all)/(dashboard)/authentication/gitlab/form.tsx:39-194, apps/admin/app/(all)/(dashboard)/authentication/gitea/form.tsx:39-192].

| Provider | Form Component | Configuration Keys (`@plane/types`) |
| :--- | :--- | :--- |
| **Google** | `InstanceGoogleConfigForm` [apps/admin/app/(all)/(dashboard)/authentication/google/form.tsx:40]() | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `ENABLE_GOOGLE_SYNC` [packages/types/src/instance/auth.ts:36-39]() |
| **GitHub** | `InstanceGithubConfigForm` [apps/admin/app/(all)/(dashboard)/authentication/github/form.tsx:40]() | `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, `GITHUB_ORGANIZATION_ID`, `ENABLE_GITHUB_SYNC` [packages/types/src/instance/auth.ts:41-45]() |
| **GitLab** | `InstanceGitlabConfigForm` [apps/admin/app/(all)/(dashboard)/authentication/gitlab/form.tsx:39]() | `GITLAB_HOST`, `GITLAB_CLIENT_ID`, `GITLAB_CLIENT_SECRET`, `ENABLE_GITLAB_SYNC` [packages/types/src/instance/auth.ts:47-51]() |
| **Gitea** | `InstanceGiteaConfigForm` [apps/admin/app/(all)/(dashboard)/authentication/gitea/form.tsx:39]() | `GITEA_HOST`, `GITEA_CLIENT_ID`, `GITEA_CLIENT_SECRET`, `ENABLE_GITEA_SYNC` [packages/types/src/instance/auth.ts:53-57]() |

### Data Flow for OAuth Updates
When an administrator submits an OAuth provider form, the form payload is passed to `updateInstanceConfigurations()`, which triggers an API call to `InstanceConfigurationEndpoint.patch()` [apps/api/plane/license/api/views/configuration.py:43-60]. Upon success, local form state is synchronized using `reset()` with response configurations [apps/admin/app/(all)/(dashboard)/authentication/google/form.tsx:155-173].

**Sources:** `packages/types/src/instance/auth.ts:7-63`, `apps/admin/app/(all)/(dashboard)/authentication/google/form.tsx:40-173`, `apps/admin/app/(all)/(dashboard)/authentication/github/form.tsx:40-181`, `apps/admin/app/(all)/(dashboard)/authentication/gitlab/form.tsx:39-194`, `apps/admin/app/(all)/(dashboard)/authentication/gitea/form.tsx:39-192`, `apps/api/plane/license/api/views/configuration.py:32-60`

---

## 5. Email, AI, and Image Settings

### Email and SMTP Configuration
SMTP configuration variables are managed under the `SMTP` category [apps/api/plane/utils/instance_config_variables/core.py:165-214]. 
- **Email Credential Verification**: Administrators can test SMTP parameters via `EmailCredentialCheckEndpoint`, which extracts email configurations using `get_email_configuration()`, opens an SMTP connection using `get_connection()`, and sends a test message (`EmailMultiAlternatives`) [apps/api/plane/license/api/views/configuration.py:88-129].
- **Disabling Email**: `DisableEmailFeatureEndpoint` clears SMTP parameters and sets `ENABLE_SMTP` to `"0"` [apps/api/plane/license/api/views/configuration.py:62-86].
- **Client Service Wrapper**: `InstanceService.sendTestEmail()` and `InstanceService.disableEmail()` handle these actions from the frontend UI [packages/services/src/instance/instance.service.ts:122-143].

### AI and LLM Settings
LLM configuration variables manage AI providers (e.g., OpenAI, custom endpoints), models (`LLM_MODEL`), and encrypted API keys (`LLM_API_KEY`) under the `AI` category [apps/api/plane/utils/instance_config_variables/core.py:216-242].

**Sources:** `apps/api/plane/utils/instance_config_variables/core.py:165-242`, `apps/api/plane/license/api/views/configuration.py:62-172`, `packages/services/src/instance/instance.service.ts:122-143`

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.env.example](apps/api/.env.example)
- [apps/api/plane/api/rate_limit.py](apps/api/plane/api/rate_limit.py)
- [apps/api/plane/api/views/base.py](apps/api/plane/api/views/base.py)
- [apps/api/plane/db/migrations/0125_reset_project_deploy_board_identity.py](apps/api/plane/db/migrations/0125_reset_project_deploy_board_identity.py)
- [apps/api/plane/license/api/views/base.py](apps/api/plane/license/api/views/base.py)
- [apps/api/plane/settings/common.py](apps/api/plane/settings/common.py)
- [apps/api/plane/settings/redis.py](apps/api/plane/settings/redis.py)
- [apps/api/plane/space/views/base.py](apps/api/plane/space/views/base.py)
- [apps/api/plane/tests/contract/api/test_non_object_json_body.py](apps/api/plane/tests/contract/api/test_non_object_json_body.py)
- [apps/api/plane/tests/contract/app/test_deploy_board_identity_readonly_app.py](apps/api/plane/tests/contract/app/test_deploy_board_identity_readonly_app.py)
- [apps/api/plane/tests/unit/settings/test_num_proxies.py](apps/api/plane/tests/unit/settings/test_num_proxies.py)
- [apps/api/plane/tests/unit/utils/test_redis.py](apps/api/plane/tests/unit/utils/test_redis.py)
- [apps/api/plane/tests/unit/views/__init__.py](apps/api/plane/tests/unit/views/__init__.py)
- [apps/api/plane/tests/unit/views/test_base_dispatch.py](apps/api/plane/tests/unit/views/test_base_dispatch.py)
- [apps/api/plane/tests/unit/views/test_non_object_json_body.py](apps/api/plane/tests/unit/views/test_non_object_json_body.py)
- [deployments/aio/community/README.md](deployments/aio/community/README.md)
- [deployments/aio/community/start.sh](deployments/aio/community/start.sh)
- [deployments/aio/community/variables.env](deployments/aio/community/variables.env)
- [deployments/cli/community/README.md](deployments/cli/community/README.md)
- [deployments/cli/community/build.yml](deployments/cli/community/build.yml)
- [deployments/cli/community/docker-compose.yml](deployments/cli/community/docker-compose.yml)
- [deployments/cli/community/variables.env](deployments/cli/community/variables.env)

</details>



## Purpose and Scope

This document provides a high-level overview of Plane's backend architecture, encompassing the Django REST API, background task processing, database schema, authentication mechanisms, object storage, and real-time collaboration servers. 

The backend is built using Django and Django REST Framework, orchestrated via Docker Compose or Kubernetes, and supported by PostgreSQL, Redis, RabbitMQ, and S3-compatible object storage.

For detailed information on specific backend subsystems, refer to the respective child pages:
- For Django REST Framework setup, settings modules, middleware, rate limiting, and URL namespaces, see [Django API Overview](#5.1).
- For database models, relationships, and the migration system, see [Data Models and Database Schema](#5.2).
- For API endpoints, serializers, filtering, and domain-specific layers, see [API Views and Serializers](#5.3).
- For session, magic-link, OAuth authentication, API tokens, and permission classes, see [Authentication, Permissions and Security](#5.4).
- For the Celery task system, webhooks, email notifications, and background workers, see [Background Tasks and Workers](#5.5).
- For the `FileAsset` model, presigned upload flow, and S3/MinIO storage backend, see [File Assets and Object Storage](#5.6).
- For pytest layout, factories, fixtures, and test harnesses, see [Backend Testing](#5.7).
- For the Express-based live collaboration server with Hocuspocus, see [Live Collaboration Server](#5.8).

Sources: `[apps/api/plane/settings/common.py:98-136]()`, `[deployments/cli/community/docker-compose.yml:115-164]()`

## Backend Service Components

Plane's backend deployment decomposes services into specialized container workloads. All Python services (`api`, `worker`, `beat-worker`, `migrator`) share a common Django settings foundation defined in `plane.settings.common` [apps/api/plane/settings/common.py:1-27]() and environment variables managed via configuration files [deployments/cli/community/docker-compose.yml:1-69]().

### Core Django Services

- **`api` Container**: Runs the primary Django REST Framework application using Gunicorn. It handles incoming HTTP requests, processes serializers, executes viewsets, and interacts with PostgreSQL [deployments/cli/community/docker-compose.yml:115-130]().
- **`worker` Container**: Executes asynchronous background tasks via Celery, handling heavy or non-blocking operations like email dispatch, webhooks, and data exports [deployments/cli/community/docker-compose.yml:131-147]().
- **`beat-worker` Container**: Runs Celery Beat to trigger scheduled periodic tasks using `django_celery_beat` [apps/api/plane/settings/common.py:118-118](), [deployments/cli/community/docker-compose.yml:148-164]().

### Real-time Collaboration Service

- **`live` Container**: An Express.js server running Hocuspocus and Redis extensions to handle real-time document editing states via WebSockets [deployments/cli/community/docker-compose.yml:102-114](). For details, see [Live Collaboration Server](#5.8).

Sources: `[deployments/cli/community/docker-compose.yml:102-164]()`, `[apps/api/plane/settings/common.py:98-136]()`

## Infrastructure Components

The backend relies on several backing data stores and services:

- **PostgreSQL Database (`plane-db`)**: Serves as the primary relational persistence layer for workspaces, projects, issues, users, and metadata [deployments/cli/community/docker-compose.yml:181-192]().
- **Redis Cache (`plane-redis`)**: Provides caching, session management, and the message broker backend for Celery [deployments/cli/community/docker-compose.yml:193-201]().
- **RabbitMQ (`plane-mq`)**: Acts as the AMQP message broker for task distribution across Celery workers [deployments/cli/community/docker-compose.yml:202-211]().
- **S3 / MinIO (`plane-minio`)**: Provides S3-compatible object storage for file assets, user uploads, and document attachments [deployments/cli/community/docker-compose.yml:214-225]().

Sources: `[deployments/cli/community/docker-compose.yml:181-225]()`

## System Entity Map

The following diagram bridges high-level backend architectural concepts to their underlying Django code entities, mapping namespaces and base classes.

```mermaid
graph TD
    subgraph "API Namespaces"
        API_APP["plane.app"]
        API_REST["plane.api"]
        API_SPACE["plane.space"]
    end

    subgraph "Base View Classes"
        API_BASE["plane.api.views.base.BaseAPIView"]
        API_VSET["plane.api.views.base.BaseViewSet"]
        SPACE_VSET["plane.space.views.base.BaseViewSet"]
    end

    subgraph "Core Data Models"
        MODELS["plane.db.models"]
        DEPLOY_BOARD["DeployBoard"]
    end

    API_APP --> API_BASE
    API_REST --> API_VSET
    API_SPACE --> SPACE_VSET
    
    API_BASE --> MODELS
    API_VSET --> MODELS
    SPACE_VSET --> DEPLOY_BOARD
    SPACE_VSET --> MODELS
```

Sources: `[apps/api/plane/api/views/base.py:52-162]()`, `[apps/api/plane/space/views/base.py:62-65]()`, `[apps/api/plane/settings/common.py:98-119]()`

## Request Flow Architecture

The following diagram outlines the lifecycle of an API request entering the Django backend through middleware, authentication classes, base view controllers, and response finalization.

```mermaid
sequenceDiagram
    participant Client
    participant Middleware as "CorsMiddleware / SessionMiddleware"
    participant View as "BaseAPIView / BaseViewSet"
    participant Serializer as "DRF Serializer"
    participant DB as "PostgreSQL Database"

    Client->>Middleware: HTTP Request (JSON Payload)
    Middleware->>View: Dispatch & Authenticate (APIKeyAuthentication)
    View->>View: initial() & Parse Check
    View->>Serializer: is_valid() & Save
    Serializer->>DB: SQL Query / Integrity Check
    DB-->>Serializer: Model Instance
    Serializer-->>View: Serialized Data
    View-->>Client: HTTP Response & RateLimit Headers
```

Sources: `[apps/api/plane/api/views/base.py:52-161]()`, `[apps/api/plane/settings/common.py:122-136]()`

---

# Page: Django API Overview

# Django API Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.env.example](apps/api/.env.example)
- [apps/api/plane/api/rate_limit.py](apps/api/plane/api/rate_limit.py)
- [apps/api/plane/api/urls/__init__.py](apps/api/plane/api/urls/__init__.py)
- [apps/api/plane/api/urls/label.py](apps/api/plane/api/urls/label.py)
- [apps/api/plane/api/urls/work_item.py](apps/api/plane/api/urls/work_item.py)
- [apps/api/plane/api/views/base.py](apps/api/plane/api/views/base.py)
- [apps/api/plane/bgtasks/cleanup_task.py](apps/api/plane/bgtasks/cleanup_task.py)
- [apps/api/plane/bgtasks/logger_task.py](apps/api/plane/bgtasks/logger_task.py)
- [apps/api/plane/db/migrations/0125_reset_project_deploy_board_identity.py](apps/api/plane/db/migrations/0125_reset_project_deploy_board_identity.py)
- [apps/api/plane/license/api/views/base.py](apps/api/plane/license/api/views/base.py)
- [apps/api/plane/middleware/logger.py](apps/api/plane/middleware/logger.py)
- [apps/api/plane/middleware/request_body_size.py](apps/api/plane/middleware/request_body_size.py)
- [apps/api/plane/settings/common.py](apps/api/plane/settings/common.py)
- [apps/api/plane/settings/local.py](apps/api/plane/settings/local.py)
- [apps/api/plane/settings/production.py](apps/api/plane/settings/production.py)
- [apps/api/plane/settings/redis.py](apps/api/plane/settings/redis.py)
- [apps/api/plane/space/views/base.py](apps/api/plane/space/views/base.py)
- [apps/api/plane/tests/README.md](apps/api/plane/tests/README.md)
- [apps/api/plane/tests/contract/api/test_non_object_json_body.py](apps/api/plane/tests/contract/api/test_non_object_json_body.py)
- [apps/api/plane/tests/contract/app/test_deploy_board_identity_readonly_app.py](apps/api/plane/tests/contract/app/test_deploy_board_identity_readonly_app.py)
- [apps/api/plane/tests/unit/settings/test_num_proxies.py](apps/api/plane/tests/unit/settings/test_num_proxies.py)
- [apps/api/plane/tests/unit/utils/test_redis.py](apps/api/plane/tests/unit/utils/test_redis.py)
- [apps/api/plane/tests/unit/views/__init__.py](apps/api/plane/tests/unit/views/__init__.py)
- [apps/api/plane/tests/unit/views/test_base_dispatch.py](apps/api/plane/tests/unit/views/test_base_dispatch.py)
- [apps/api/plane/tests/unit/views/test_non_object_json_body.py](apps/api/plane/tests/unit/views/test_non_object_json_body.py)
- [apps/api/pyproject.toml](apps/api/pyproject.toml)
- [apps/api/uv.lock](apps/api/uv.lock)
- [deployments/aio/community/README.md](deployments/aio/community/README.md)
- [deployments/aio/community/start.sh](deployments/aio/community/start.sh)
- [deployments/aio/community/variables.env](deployments/aio/community/variables.env)
- [deployments/cli/community/README.md](deployments/cli/community/README.md)
- [deployments/cli/community/build.yml](deployments/cli/community/build.yml)
- [deployments/cli/community/docker-compose.yml](deployments/cli/community/docker-compose.yml)
- [deployments/cli/community/variables.env](deployments/cli/community/variables.env)

</details>



## Purpose and Scope

This document details the Django backend architecture for Plane (`apps/api`), covering project settings modularization, the middleware pipeline, Django REST Framework (DRF) configuration, rate limiting mechanisms, and the core URL routing namespaces (`app`, `api`, and `space`). The Django API acts as the core backend service handling persistence, authentication, and business logic across all frontend clients.

The backend uses a single codebase (`makeplane/plane-backend`) deployed in multiple operational modes: API server, background workers (`Celery`), scheduler (`Celery Beat`), and migration runners. Each mode uses distinct entrypoint scripts in `apps/api/bin/`.

**Related Documentation:**
- Data models and database schema → page 5.2
- API views and serializers → page 5.3
- Background task processing with Celery → page 5.4

**Sources:** [apps/api/plane/settings/common.py:1-119](), [apps/api/pyproject.toml:1-82]()

---

## Project Structure and Settings Modules

The Django application is structured around domain-specific packages inside `apps/api/plane/`. Configuration is centralized in modular settings files (`common.py`, `local.py`, `production.py`) located under `apps/api/plane/settings/`.

```mermaid
graph TB
    subgraph "CodeEntitySpace[apps/api/plane/settings/]"
        CommonSettings["common.py<br/>Base INSTALLED_APPS, MIDDLEWARE, REST_FRAMEWORK"]
        LocalSettings["local.py<br/>Debug Toolbar, Console Email Backend"]
        ProdSettings["production.py<br/>Production Server, Security Overrides"]
    end

    subgraph "CodeEntitySpace[plane/ Apps]"
        AppModel["plane.app<br/>App Views & UI Logic"]
        ApiModule["plane.api<br/>DRF Endpoints & Serializers"]
        SpaceModule["plane.space<br/>Public Spaces & Deploy Boards"]
        AuthModule["plane.authentication<br/>Tokens & Auth Adapters"]
        DbModule["plane.db<br/>Models & Migrations"]
    end

    CommonSettings --> AppModel
    CommonSettings --> ApiModule
    CommonSettings --> SpaceModule
    CommonSettings --> AuthModule
    CommonSettings --> DbModule
    LocalSettings -.-> CommonSettings
    ProdSettings -.-> CommonSettings
```

### Key Settings Configuration
- **`SECRET_KEY`**: Loaded via `os.environ.get("SECRET_KEY")` with a secure cryptographic fallback generated by `get_random_secret_key()`. Insecure defaults trigger a critical logger warning to prevent session forgery [apps/api/plane/settings/common.py:31-49]().
- **`INSTALLED_APPS`**: Includes Django contributions, internal business domains (`plane.app`, `plane.api`, `plane.space`, `plane.db`, `plane.authentication`, `plane.bgtasks`), and third-party extensions like `rest_framework`, `corsheaders`, and `django_celery_beat` [apps/api/plane/settings/common.py:98-119]().
- **`DATABASES`**: Configured dynamically via `dj_database_url` parsing `DATABASE_URL` [apps/api/plane/settings/common.py:16-16]().

**Sources:** [apps/api/plane/settings/common.py:1-119](), [apps/api/plane/settings/local.py:1-30]()

---

## Middleware Stack

The middleware pipeline processes requests in order of definition. Security headers, CORS restrictions, session management, user context binding, and request logging are handled here.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace[HTTP Request Lifecycle]"
        IncomingReq["Incoming HTTP Request"] --> Cors["CorsMiddleware"]
        Cors --> Security["SecurityMiddleware"]
        Security --> WhiteNoise["WhiteNoiseMiddleware"]
        WhiteNoise --> Session["plane.authentication.middleware.session.SessionMiddleware"]
        Session --> Common["CommonMiddleware"]
        Common --> Csrf["CsrfViewMiddleware"]
        Csrf --> Auth["AuthenticationMiddleware"]
        Auth --> Crum["crum.CurrentRequestUserMiddleware"]
        Crum --> Loggers["APITokenLogMiddleware & RequestLoggerMiddleware"]
        Loggers --> TargetView["DRF View Dispatch"]
    end
```

### Middleware Components in Code
- **`CorsMiddleware`**: `corsheaders.middleware.CorsMiddleware` handles cross-origin resource sharing policies [apps/api/plane/settings/common.py:123-123]().
- **`SessionMiddleware`**: `plane.authentication.middleware.session.SessionMiddleware` manages stateful sessions [apps/api/plane/settings/common.py:126-126]().
- **`CurrentRequestUserMiddleware`**: `crum.CurrentRequestUserMiddleware` binds the current user thread-safely for model auditing [apps/api/plane/settings/common.py:131-131]().
- **`APITokenLogMiddleware` & `RequestLoggerMiddleware`**: Located at `plane.middleware.logger`, these track API execution and token access metrics [apps/api/plane/settings/common.py:134-135]().

**Sources:** [apps/api/plane/settings/common.py:122-136]()

---

## Django REST Framework Setup and Rate Limiting

Plane configures Django REST Framework (DRF) in `REST_FRAMEWORK` to enforce consistent serialization, authentication, filtering, and rate limits across endpoints.

### DRF Global Settings
- **`DEFAULT_AUTHENTICATION_CLASSES`**: Defaults to `rest_framework.authentication.SessionAuthentication` [apps/api/plane/settings/common.py:140-140]().
- **`DEFAULT_THROTTLE_CLASSES`**: Configures `rest_framework.throttling.AnonRateThrottle` [apps/api/plane/settings/common.py:141-141]().
- **`DEFAULT_THROTTLE_RATES`**: Sets `"anon": "30/minute"` and `"asset_id": "5/minute"` [apps/api/plane/settings/common.py:142-145]().
- **`EXCEPTION_HANDLER`**: Routes exceptions through `plane.authentication.adapter.exception.auth_exception_handler` [apps/api/plane/settings/common.py:149-149]().

### Base API Views and Throttling
Endpoints inherit from `BaseAPIView` or `BaseViewSet` defined in `plane.api.views.base`. These base classes incorporate `APIKeyAuthentication`, custom exception mapping for integrity and validation errors, and `ApiKeyRateThrottle` [apps/api/plane/api/views/base.py:52-70]().

```mermaid
graph TD
    subgraph "CodeEntitySpace[DRF Request Dispatch & Throttling]"
        HTTPReq["HTTP Request"] --> BaseView["BaseAPIView.dispatch()"]
        BaseView --> Timezone["TimezoneMixin.initial()"]
        Timezone --> ThrottleCheck["ApiKeyRateThrottle.allow_request()"]
        ThrottleCheck --> AuthCheck["APIKeyAuthentication.authenticate()"]
        AuthCheck --> ViewHandler["ModelViewSet / GenericAPIView Action"]
        ViewHandler --> ExceptionHandler["BaseAPIView.handle_exception()"]
    end
```

**Sources:** [apps/api/plane/settings/common.py:139-164](), [apps/api/plane/api/views/base.py:38-70]()

---

## URL Namespaces (`app`, `api`, `space`)

The root URL configuration (`plane.urls`) aggregates distinct top-level routing namespaces to segregate internal application views, developer API endpoints, and public-facing project spaces.

| Namespace / Prefix | Associated Module | Description |
|--------------------|-------------------|-------------|
| **`/api/v1/`** | `plane.api.urls` | REST API routes for workspaces, projects, work items, cycles, and modules. |
| **`/spaces/`** | `plane.space.urls` | Public project board spaces and deploy board views. |
| **`/` (Root / App)** | `plane.app.urls` & `plane.web` | Internal application routes and SSR views. |

### URL Namespace Routing Architecture

```mermaid
graph TB
    subgraph "CodeEntitySpace[plane.urls (Root URLConf)]"
        RootConf["Root URL Resolver"] --> ApiNs["/api/v1/ -> plane.api.urls"]
        RootConf --> SpaceNs["/spaces/ -> plane.space.urls"]
        RootConf --> AppNs["/ -> plane.app.urls"]
    end

    subgraph "CodeEntitySpace[API Sub-Router plane.api.urls]"
        ApiNs --> Workspaces["workspaces/ -> WorkspaceViewSet"]
        ApiNs --> WorkItems["work_items/ -> WorkItemViewSet"]
    end

    subgraph "CodeEntitySpace[Space Sub-Router plane.space.urls]"
        SpaceNs --> DeployBoard["deploy-board/ -> PublicSpaceViewSet"]
    end
```

**Sources:** [apps/api/plane/settings/common.py:169-169](), [apps/api/plane/api/urls/__init__.py:1-10]()

---

# Page: Data Models and Database Schema

# Data Models and Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/plane/api/serializers/estimate.py](apps/api/plane/api/serializers/estimate.py)
- [apps/api/plane/api/serializers/intake.py](apps/api/plane/api/serializers/intake.py)
- [apps/api/plane/api/urls/estimate.py](apps/api/plane/api/urls/estimate.py)
- [apps/api/plane/api/views/estimate.py](apps/api/plane/api/views/estimate.py)
- [apps/api/plane/app/serializers/intake.py](apps/api/plane/app/serializers/intake.py)
- [apps/api/plane/bgtasks/issue_automation_task.py](apps/api/plane/bgtasks/issue_automation_task.py)
- [apps/api/plane/bgtasks/workspace_seed_task.py](apps/api/plane/bgtasks/workspace_seed_task.py)
- [apps/api/plane/celery.py](apps/api/plane/celery.py)
- [apps/api/plane/db/management/commands/copy_issue_comment_to_description.py](apps/api/plane/db/management/commands/copy_issue_comment_to_description.py)
- [apps/api/plane/db/migrations/0098_profile_is_app_rail_docked_and_more.py](apps/api/plane/db/migrations/0098_profile_is_app_rail_docked_and_more.py)
- [apps/api/plane/db/migrations/0100_profile_has_marketing_email_consent_and_more.py](apps/api/plane/db/migrations/0100_profile_has_marketing_email_consent_and_more.py)
- [apps/api/plane/db/migrations/0101_description_descriptionversion.py](apps/api/plane/db/migrations/0101_description_descriptionversion.py)
- [apps/api/plane/db/migrations/0102_page_sort_order_pagelog_entity_type_and_more.py](apps/api/plane/db/migrations/0102_page_sort_order_pagelog_entity_type_and_more.py)
- [apps/api/plane/db/migrations/0103_fileasset_asset_entity_type_idx_and_more.py](apps/api/plane/db/migrations/0103_fileasset_asset_entity_type_idx_and_more.py)
- [apps/api/plane/db/migrations/0104_cycleuserproperties_rich_filters_and_more.py](apps/api/plane/db/migrations/0104_cycleuserproperties_rich_filters_and_more.py)
- [apps/api/plane/db/migrations/0106_auto_20250912_0845.py](apps/api/plane/db/migrations/0106_auto_20250912_0845.py)
- [apps/api/plane/db/migrations/0108_alter_issueactivity_issue_comment.py](apps/api/plane/db/migrations/0108_alter_issueactivity_issue_comment.py)
- [apps/api/plane/db/migrations/0109_issuecomment_description_and_parent_id.py](apps/api/plane/db/migrations/0109_issuecomment_description_and_parent_id.py)
- [apps/api/plane/db/migrations/0110_workspaceuserproperties_navigation_control_preference_and_more.py](apps/api/plane/db/migrations/0110_workspaceuserproperties_navigation_control_preference_and_more.py)
- [apps/api/plane/db/migrations/0111_notification_notif_receiver_status_idx_and_more.py](apps/api/plane/db/migrations/0111_notification_notif_receiver_status_idx_and_more.py)
- [apps/api/plane/db/migrations/0113_webhook_version.py](apps/api/plane/db/migrations/0113_webhook_version.py)
- [apps/api/plane/db/migrations/0116_workspacemember_explored_features_and_more.py](apps/api/plane/db/migrations/0116_workspacemember_explored_features_and_more.py)
- [apps/api/plane/db/migrations/0118_remove_workspaceuserproperties_product_tour_and_more.py](apps/api/plane/db/migrations/0118_remove_workspaceuserproperties_product_tour_and_more.py)
- [apps/api/plane/db/migrations/0119_alter_estimatepoint_key.py](apps/api/plane/db/migrations/0119_alter_estimatepoint_key.py)
- [apps/api/plane/db/migrations/0120_issueview_archived_at.py](apps/api/plane/db/migrations/0120_issueview_archived_at.py)
- [apps/api/plane/db/migrations/0121_alter_estimate_type.py](apps/api/plane/db/migrations/0121_alter_estimate_type.py)
- [apps/api/plane/db/migrations/0124_intakeissue_intake_issue_snoozed_till_idx.py](apps/api/plane/db/migrations/0124_intakeissue_intake_issue_snoozed_till_idx.py)
- [apps/api/plane/db/mixins.py](apps/api/plane/db/mixins.py)
- [apps/api/plane/db/models/__init__.py](apps/api/plane/db/models/__init__.py)
- [apps/api/plane/db/models/cycle.py](apps/api/plane/db/models/cycle.py)
- [apps/api/plane/db/models/description.py](apps/api/plane/db/models/description.py)
- [apps/api/plane/db/models/estimate.py](apps/api/plane/db/models/estimate.py)
- [apps/api/plane/db/models/exporter.py](apps/api/plane/db/models/exporter.py)
- [apps/api/plane/db/models/favorite.py](apps/api/plane/db/models/favorite.py)
- [apps/api/plane/db/models/intake.py](apps/api/plane/db/models/intake.py)
- [apps/api/plane/db/models/issue.py](apps/api/plane/db/models/issue.py)
- [apps/api/plane/db/models/module.py](apps/api/plane/db/models/module.py)
- [apps/api/plane/db/models/notification.py](apps/api/plane/db/models/notification.py)
- [apps/api/plane/db/models/page.py](apps/api/plane/db/models/page.py)
- [apps/api/plane/db/models/project.py](apps/api/plane/db/models/project.py)
- [apps/api/plane/db/models/state.py](apps/api/plane/db/models/state.py)
- [apps/api/plane/db/models/user.py](apps/api/plane/db/models/user.py)
- [apps/api/plane/db/models/view.py](apps/api/plane/db/models/view.py)
- [apps/api/plane/db/models/webhook.py](apps/api/plane/db/models/webhook.py)
- [apps/api/plane/db/models/workspace.py](apps/api/plane/db/models/workspace.py)
- [apps/api/plane/seeds/data/cycles.json](apps/api/plane/seeds/data/cycles.json)
- [apps/api/plane/seeds/data/issues.json](apps/api/plane/seeds/data/issues.json)
- [apps/api/plane/seeds/data/modules.json](apps/api/plane/seeds/data/modules.json)
- [apps/api/plane/seeds/data/pages.json](apps/api/plane/seeds/data/pages.json)
- [apps/api/plane/seeds/data/views.json](apps/api/plane/seeds/data/views.json)
- [apps/api/plane/tests/unit/bg_tasks/test_unsnooze_expired_intake_issues.py](apps/api/plane/tests/unit/bg_tasks/test_unsnooze_expired_intake_issues.py)
- [apps/api/plane/tests/unit/models/test_issue_comment_modal.py](apps/api/plane/tests/unit/models/test_issue_comment_modal.py)
- [apps/api/plane/utils/color.py](apps/api/plane/utils/color.py)
- [apps/api/plane/utils/issue_relation_mapper.py](apps/api/plane/utils/issue_relation_mapper.py)
- [apps/api/plane/utils/openapi/__init__.py](apps/api/plane/utils/openapi/__init__.py)
- [apps/api/plane/utils/openapi/decorators.py](apps/api/plane/utils/openapi/decorators.py)
- [apps/api/plane/utils/openapi/examples.py](apps/api/plane/utils/openapi/examples.py)
- [apps/api/plane/utils/timezone_converter.py](apps/api/plane/utils/timezone_converter.py)
- [apps/web/components/inbox/content/inbox-issue-header.tsx](apps/web/components/inbox/content/inbox-issue-header.tsx)
- [apps/web/components/inbox/modals/snooze-issue-modal.tsx](apps/web/components/inbox/modals/snooze-issue-modal.tsx)

</details>



## Purpose and Scope

This document describes the data models and database schema architecture for Plane's Django backend. It covers the PostgreSQL database infrastructure, Django ORM model organization, core domain models (`issue`, `project`, `workspace`, `user`, `page`, `view`, `estimate`, `asset`), schema design patterns, concurrency controls, and the migration and workspace seeding systems.

For information about API endpoints that interact with these models, see [API Views and Serializers](5.3). For background tasks that process data, see [Background Tasks and Workers](5.5). For overall backend architecture, see [Django API Overview](5.1).

---

## Database Infrastructure

### PostgreSQL Configuration

Plane uses PostgreSQL as its primary relational database. The database container is configured for high concurrency workloads with custom connection limits.

**Key Configuration Parameters:**
- `POSTGRES_USER`: Database superuser (`plane`) [apps/api/plane/db/models/issue.py:1]()
- `max_connections`: Configured to `1000` to support multi-tenant high-throughput workloads.

### Database Connection Architecture

```mermaid
graph TB
    subgraph "Backend Services"
        api["api Container<br/>(Django API Server)"]
        worker["worker Container<br/>(Celery Worker)"]
        beat["beat-worker Container<br/>(Celery Beat)"]
        migrator["migrator Container<br/>(Schema Migrations)"]
    end
    
    subgraph "Database Layer"
        postgres[("PostgreSQL 15.7<br/>plane-db<br/>Port: 5432")]
        redis[("Valkey/Redis 7.2.11<br/>plane-redis<br/>Port: 6379")]
    end
    
    api -->|"Django ORM<br/>Connection Pool"| postgres
    worker -->|"Django ORM<br/>Background Jobs"| postgres
    beat -->|"Django ORM<br/>Scheduled Tasks"| postgres
    migrator -->|"Django Migrations<br/>Schema Changes"| postgres
    
    api -->|"Cache & Sessions"| redis
    worker -->|"Task Queue"| redis
    beat -->|"Scheduler State"| redis
    
    subgraph "Storage"
        pgdata[("pgdata Volume<br/>PostgreSQL Data")]
        redisdata[("redisdata Volume<br/>Redis Data")]
    end
    
    postgres --> pgdata
    redis --> redisdata
```
Sources: [apps/api/plane/celery.py:17-124]()

---

## Django ORM and Model Structure

### Model Organization

Django models in Plane are partitioned across `apps/api/plane/db/models/`. The models rely heavily on abstract base classes for auditing, multi-tenancy isolation, and soft deletion.

- `apps/api/plane/db/models/user.py`: Defines `User` (extending `AbstractBaseUser` and `PermissionsMixin`) and `Profile` [apps/api/plane/db/models/user.py:56-200]().
- `apps/api/plane/db/models/workspace.py`: Defines `Workspace`, `WorkspaceMember`, and `WorkspaceBaseModel` [apps/api/plane/db/models/workspace.py:119-198]().
- `apps/api/plane/db/models/project.py`: Defines `Project`, `ProjectMember`, and `ProjectBaseModel` [apps/api/plane/db/models/project.py:68-123]().
- `apps/api/plane/db/models/issue.py`: Defines `Issue`, `IssueManager`, `IssueAssignee`, and `IssueLabel` [apps/api/plane/db/models/issue.py:92-177]().
- `apps/api/plane/db/models/estimate.py`: Defines `Estimate` and `EstimatePoint` [apps/api/plane/db/models/estimate.py:18-57]().
- `apps/api/plane/db/models/page.py`: Defines `Page`, `PageLog`, `PageLabel`, `ProjectPage`, and `PageVersion` [apps/api/plane/db/models/page.py:23-168]().

Sources: [apps/api/plane/db/models/__init__.py:1-92](), [apps/api/plane/db/models/issue.py:92-177](), [apps/api/plane/db/models/workspace.py:119-198]()

### Core Model Relationships

```mermaid
graph LR
    subgraph "Core Entity Models"
        workspace["Workspace<br/>(Workspace Model)"]
        project["Project<br/>(Project Model)"]
        issue["Issue<br/>(Issue Model)"]
    end
    
    subgraph "Associated Domain Models"
        user["User<br/>(User Model)"]
        estimate["Estimate<br/>(Estimate Model)"]
        page["Page<br/>(Page Model)"]
    end
    
    workspace -->|"workspace_project"| project
    project -->|"project_issue"| issue
    workspace -->|"owner_workspace"| user
    project -->|"projects"| estimate
    workspace -->|"pages"| page
```
Sources: [apps/api/plane/db/models/workspace.py:119-136](), [apps/api/plane/db/models/project.py:68-111](), [apps/api/plane/db/models/issue.py:104-170]()

---

## Database Schema Design Patterns

### Hierarchical Data Model and Multi-Tenancy

Plane implements structured tenancy where objects cascade cleanly down the hierarchy:
1. **Workspace**: Root isolation unit (`Workspace`). Models inheriting from `WorkspaceBaseModel` automatically link foreign keys to the parent workspace and project [apps/api/plane/db/models/workspace.py:185-196]().
2. **Project**: Scoped operational container (`Project`). Entities like issues, estimates, states, and cycles inherit from `ProjectBaseModel` [apps/api/plane/db/models/issue.py:104]().

### Concurrency and Advisory Locking

When creating new issues, `Issue.save()` uses PostgreSQL transaction-level advisory locks (`pg_advisory_xact_lock`) keyed on an integer representation of the project UUID (`convert_uuid_to_integer(self.project.id)`). This prevents race conditions and ensures strictly sequential `sequence_id` allocation per project during high-concurrency inserts [apps/api/plane/db/models/issue.py:180-202]().

Sources: [apps/api/plane/db/models/issue.py:180-202](), [apps/api/plane/db/models/workspace.py:185-196]()

---

## Relationship Management and Code Mapping

### Natural Language to Code Entity Mapping

The following diagrams bridge natural language concepts to concrete backend models in the Django codebase:

```mermaid
graph TD
    subgraph "Natural Language Space 1"
        nl_issue["Work Item / Issue"]
        nl_workspace["Workspace"]
        nl_user["Team Member / User"]
        nl_state["Workflow State"]
    end

    subgraph "Code Entity Space 1"
        IssueModel["Issue<br/>(plane.db.models.issue.Issue)"]
        WorkspaceModel["Workspace<br/>(plane.db.models.workspace.Workspace)"]
        UserModel["User<br/>(plane.db.models.user.User)"]
        StateModel["State<br/>(plane.db.models.state.State)"]
    end

    nl_issue -.-> IssueModel
    nl_workspace -.-> WorkspaceModel
    nl_user -.-> UserModel
    nl_state -.-> StateModel
```
Sources: [apps/api/plane/db/models/issue.py:104-170](), [apps/api/plane/db/models/workspace.py:119-136](), [apps/api/plane/db/models/user.py:56-136]()

```mermaid
graph TD
    subgraph "Natural Language Space 2"
        nl_project["Project"]
        nl_estimate["Estimation Scale"]
        nl_page["Documentation Page"]
        nl_intake["Inbox / Intake"]
    end

    subgraph "Code Entity Space 2"
        ProjectModel["Project<br/>(plane.db.models.project.Project)"]
        EstimateModel["Estimate<br/>(plane.db.models.estimate.Estimate)"]
        PageModel["Page<br/>(plane.db.models.page.Page)"]
        IntakeIssueModel["IntakeIssue<br/>(plane.db.models.intake.IntakeIssue)"]
    end

    nl_project -.-> ProjectModel
    nl_estimate -.-> EstimateModel
    nl_page -.-> PageModel
    nl_intake -.-> IntakeIssueModel
```
Sources: [apps/api/plane/db/models/project.py:68-123](), [apps/api/plane/db/models/estimate.py:18-40](), [apps/api/plane/db/models/page.py:23-58](), [apps/api/plane/db/models/intake.py:1]()

---

## File and Asset Management

The `FileAsset` model represents uploaded assets across the application, handling avatars, workspace logos, and issue attachments [apps/api/plane/db/models/asset.py:1](). Associated models (such as `User.avatar_asset` [apps/api/plane/db/models/user.py:69-75]() and `Workspace.logo_asset` [apps/api/plane/db/models/workspace.py:124-130]()) use `SET_NULL` deletion rules to retain asset integrity when objects are removed.

Sources: [apps/api/plane/db/models/user.py:69-75](), [apps/api/plane/db/models/workspace.py:124-130]()

---

## Seeding and Initial Data

Workspace initialization is managed by Celery background tasks such as `workspace_seed_task.py`. This task populates new workspaces with default projects, states, labels, and baseline work items from JSON seed files located in `apps/api/plane/seeds/data/`.

```mermaid
graph TD
    start["workspace_seed_task"] --> read["read_seed_file()"]
    read --> proj["create_project_and_member()"]
    proj --> states["create_project_states()"]
    states --> issues["Create Default Issues & Metadata"]
```
Sources: [apps/api/plane/bgtasks/workspace_seed_task.py:50-207]()

---

## Summary of Data Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as "Django API Endpoint"
    participant Serializer as "IssueSerializer"
    participant DB as "PostgreSQL Database"

    Client->>API: POST /api/v1/workspaces/{slug}/projects/{id}/issues/
    API->>Serializer: validate(data)
    Note over Serializer: Validates state, assignees,<br/>priority, and HTML descriptions
    Serializer->>DB: SELECT pg_advisory_xact_lock(project_id)
    Serializer->>DB: INSERT INTO issues (...)
    DB-->>Serializer: Return Saved Issue Instance
    Serializer-->>API: Serialized Output Data
    API-->>Client: 201 Created Response
```
Sources: [apps/api/plane/db/models/issue.py:180-202](), [apps/api/plane/api/serializers/intake.py:1-41]()

---

# Page: API Views and Serializers

# API Views and Serializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/plane/api/serializers/issue.py](apps/api/plane/api/serializers/issue.py)
- [apps/api/plane/api/views/intake.py](apps/api/plane/api/views/intake.py)
- [apps/api/plane/app/serializers/cycle.py](apps/api/plane/app/serializers/cycle.py)
- [apps/api/plane/app/serializers/estimate.py](apps/api/plane/app/serializers/estimate.py)
- [apps/api/plane/app/serializers/issue.py](apps/api/plane/app/serializers/issue.py)
- [apps/api/plane/app/serializers/project.py](apps/api/plane/app/serializers/project.py)
- [apps/api/plane/app/serializers/view.py](apps/api/plane/app/serializers/view.py)
- [apps/api/plane/app/views/intake/base.py](apps/api/plane/app/views/intake/base.py)
- [apps/api/plane/app/views/issue/archive.py](apps/api/plane/app/views/issue/archive.py)
- [apps/api/plane/app/views/issue/base.py](apps/api/plane/app/views/issue/base.py)
- [apps/api/plane/tests/contract/api/test_intake_issue_update.py](apps/api/plane/tests/contract/api/test_intake_issue_update.py)
- [apps/api/plane/tests/contract/api/test_issue_assignee_label_validation.py](apps/api/plane/tests/contract/api/test_issue_assignee_label_validation.py)
- [apps/api/plane/tests/contract/api/test_issue_audit_fields.py](apps/api/plane/tests/contract/api/test_issue_audit_fields.py)
- [apps/api/plane/tests/contract/api/test_issue_read_only_fields.py](apps/api/plane/tests/contract/api/test_issue_read_only_fields.py)
- [apps/api/plane/tests/contract/app/test_intake_issue_read_only_fields_app.py](apps/api/plane/tests/contract/app/test_intake_issue_read_only_fields_app.py)
- [apps/api/plane/tests/contract/app/test_issue_read_only_fields_app.py](apps/api/plane/tests/contract/app/test_issue_read_only_fields_app.py)
- [apps/api/plane/tests/unit/serializers/test_issue_serializer_api.py](apps/api/plane/tests/unit/serializers/test_issue_serializer_api.py)
- [apps/api/plane/tests/unit/serializers/test_mass_assignment.py](apps/api/plane/tests/unit/serializers/test_mass_assignment.py)
- [apps/api/plane/tests/unit/utils/test_issue_datetime_filters.py](apps/api/plane/tests/unit/utils/test_issue_datetime_filters.py)
- [apps/api/plane/tests/unit/utils/test_issue_filters.py](apps/api/plane/tests/unit/utils/test_issue_filters.py)
- [apps/api/plane/tests/unit/utils/test_order_queryset.py](apps/api/plane/tests/unit/utils/test_order_queryset.py)
- [apps/api/plane/tests/unit/utils/test_paginator.py](apps/api/plane/tests/unit/utils/test_paginator.py)
- [apps/api/plane/utils/filters/__init__.py](apps/api/plane/utils/filters/__init__.py)
- [apps/api/plane/utils/filters/filter_backend.py](apps/api/plane/utils/filters/filter_backend.py)
- [apps/api/plane/utils/filters/filterset.py](apps/api/plane/utils/filters/filterset.py)
- [apps/api/plane/utils/issue_filters.py](apps/api/plane/utils/issue_filters.py)
- [apps/api/plane/utils/paginator.py](apps/api/plane/utils/paginator.py)
- [apps/api/plane/utils/serializers.py](apps/api/plane/utils/serializers.py)

</details>



This page documents the Django REST Framework (DRF) views, serializers, filtering systems, and pagination mechanisms that power Plane's backend API. It covers architectural patterns, base classes, validation strategies, and common serialization patterns used throughout the codebase. For details on underlying data models, see [Data Models and Database Schema](5.2). For authentication and security classes, see [Authentication, Permissions and Security](5.4).

## Architecture Overview

The API layer follows Django REST Framework conventions with custom abstractions for consistent behavior across endpoints. Views are organized into two primary application directory structures:

- `apps/api/plane/app/views/` — Application-specific views featuring permission decorators and legacy endpoints [apps/api/plane/app/views/issue/base.py:35]().
- `apps/api/plane/api/views/` — Modern API endpoints featuring robust OpenAPI/DRF-Spectacular documentation and standardized validation [apps/api/plane/api/views/intake.py:19]().

Serializers reside in parallel directory structures:

- `apps/api/plane/app/serializers/` — Core application and nested serializers [apps/api/plane/app/serializers/project.py:12]().
- `apps/api/plane/api/serializers/` — API-specific serializers featuring rigorous relation validation (e.g., verifying assignees and labels against project membership) [apps/api/plane/api/serializers/issue.py:46]().

### Directory Structure and Component Relationships

```mermaid
graph TB
    subgraph "API Views Layer"
        ProjectViews["ProjectListCreateAPIEndpoint<br/>apps/api/plane/api/views/project.py"]
        IssueViews["IssueListEndpoint<br/>apps/api/plane/app/views/issue/base.py"]
        IntakeViews["IntakeIssueListCreateAPIEndpoint<br/>apps/api/plane/api/views/intake.py"]
    end

    subgraph "Serializers Layer"
        ProjectSerializers["ProjectSerializer<br/>apps/api/plane/app/serializers/project.py"]
        IssueSerializers["IssueSerializer<br/>apps/api/plane/api/serializers/issue.py"]
        IntakeSerializers["IntakeIssueSerializer<br/>apps/api/plane/api/serializers/intake.py"]
    end

    subgraph "Models Layer"
        Models["Django Models:<br/>Project<br/>Issue<br/>Intake<br/>State"]
    end

    ProjectViews --> ProjectSerializers
    IssueViews --> IssueSerializers
    IntakeViews --> IntakeSerializers
    
    ProjectSerializers --> Models
    IssueSerializers --> Models
    IntakeSerializers --> Models
```
Sources: [apps/api/plane/api/views/intake.py:57-60](), [apps/api/plane/app/serializers/project.py:30-36](), [apps/api/plane/api/serializers/issue.py:46-70]()

## Base Classes

### Serializer Base Classes

Plane uses `BaseSerializer` for standard model serialization and `DynamicBaseSerializer` for endpoints supporting dynamic field selection and relationship expansion [apps/api/plane/app/serializers/project.py:12]().

**Serializer inheritance hierarchy:**

```mermaid
graph TB
    DRF["serializers.ModelSerializer"]
    BS["BaseSerializer<br/>apps/api/plane/app/serializers/base.py"]
    DBS["DynamicBaseSerializer<br/>apps/api/plane/app/serializers/base.py"]

    PC["ProjectSerializer"]
    PL["ProjectListSerializer"]
    IS["IssueSerializer"]

    DRF --> BS
    BS --> DBS
    BS --> PC
    DBS --> PL
    BS --> IS
```

- `BaseSerializer`: Provides foundational structure, audit field handling (`created_by`, `updated_by`), and common validation hooks [apps/api/plane/app/serializers/base.py:1-20]().
- `DynamicBaseSerializer`: Extends base functionality to support `fields` and `expand` query parameters for dynamic attribute filtering [apps/api/plane/app/serializers/project.py:116]().

Sources: [apps/api/plane/app/serializers/project.py:12-30](), [apps/api/plane/app/serializers/project.py:115-124](), [apps/api/plane/api/serializers/issue.py:46-73]()

### View Base Classes

**View base class hierarchy:**

```mermaid
graph TB
    APIView["rest_framework.views.APIView"]
    ViewSet["rest_framework.viewsets.ModelViewSet"]
    
    BAV["BaseAPIView<br/>apps/api/plane/api/views/base.py"]
    BVS["BaseViewSet<br/>apps/api/plane/app/views/base.py"]

    IIC["IntakeIssueListCreateAPIEndpoint"]
    IVS["IntakeViewSet"]

    APIView --> BAV
    ViewSet --> BVS
    
    BAV --> IIC
    BVS --> IVS
```

**Base class capabilities:**
- **Queryset Optimization**: Standardized methods for applying read replicas (`use_read_replica = True`) and selecting related foreign keys [apps/api/plane/api/views/intake.py:64-84]().
- **Pagination**: Integrated cursor and offset pagination hooks [apps/api/plane/api/views/intake.py:120]().
- **Permission Enforcement**: Method-level and class-level permission classes (e.g., `ProjectLitePermission`) [apps/api/plane/api/views/intake.py:63]().

Sources: [apps/api/plane/api/views/intake.py:57-65](), [apps/api/plane/app/views/intake/base.py:58-62]()

## Filtering, Sorting, and Pagination

Plane's API heavily relies on advanced queryset filtering, multi-field sorting, and cursor-backed offset pagination.

### Filter Backend and FilterSets
- **`BaseFilterSet`**: Extends Django-Filter's `FilterSet` to automatically generate `__exact` lookups and safely parse bound criteria into combined `Q` objects [apps/api/plane/utils/filters/filterset.py:33-53]().
- **`IssueFilterSet`**: Provides specialized filters for work item attributes, handling custom UUID-in lists, cycle associations, and secure date-range parsing [apps/api/plane/utils/filters/filterset.py:135-152]().

### Paginators
- **`OffsetPaginator` & `GroupedOffsetPaginator`**: Provide robust slicing, limit-offset validation (`MAX_LIMIT = 1000`), and cursor-based navigation (`Cursor`, `CursorResult`) [apps/api/plane/utils/paginator.py:87-200]().
- **Security Guardrails**: `BasePaginator` validates group-by parameters against an explicit allowlist (`ISSUE_GROUP_BY_ALLOWLIST`) and checks cursor bounds prior to ORM execution to prevent injection or resource exhaustion [apps/api/plane/tests/unit/utils/test_paginator.py:49-106]().

Sources: [apps/api/plane/utils/filters/filterset.py:33-125](), [apps/api/plane/utils/paginator.py:87-190](), [apps/api/plane/tests/unit/utils/test_paginator.py:49-106]()

## Domain API Reference (Child Pages)

Plane's API endpoints are partitioned across three primary domains. Refer to the respective child pages for detailed endpoint specifications, serializer definitions, and schema documentation:

- **[Work Items, Cycles, and Modules APIs](#5.3.1)** — Deep dive into issue creation/update endpoints, sub-issues, link/comment/attachment handling, intake queues, and state management.
- **[Projects, Workspaces, and Members APIs](#5.3.2)** — Project and workspace endpoints, member invitations, role hierarchies, draft states, user preferences, global search, and analytics views.
- **[Pages and Public Spaces APIs](#5.3.3)** — Rich-text page endpoints, versioning, page access permissions, and public space (deploy board) API surfaces.

Sources: [apps/api/plane/api/serializers/issue.py:46-184](), [apps/api/plane/app/serializers/project.py:30-100](), [apps/api/plane/api/views/intake.py:57-126]()

---

# Page: Work Items, Cycles, and Modules APIs

# Work Items, Cycles, and Modules APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/plane/api/serializers/issue.py](apps/api/plane/api/serializers/issue.py)
- [apps/api/plane/api/serializers/state.py](apps/api/plane/api/serializers/state.py)
- [apps/api/plane/api/urls/cycle.py](apps/api/plane/api/urls/cycle.py)
- [apps/api/plane/api/views/cycle.py](apps/api/plane/api/views/cycle.py)
- [apps/api/plane/api/views/intake.py](apps/api/plane/api/views/intake.py)
- [apps/api/plane/api/views/issue.py](apps/api/plane/api/views/issue.py)
- [apps/api/plane/api/views/module.py](apps/api/plane/api/views/module.py)
- [apps/api/plane/api/views/state.py](apps/api/plane/api/views/state.py)
- [apps/api/plane/app/permissions/__init__.py](apps/api/plane/app/permissions/__init__.py)
- [apps/api/plane/app/permissions/base.py](apps/api/plane/app/permissions/base.py)
- [apps/api/plane/app/serializers/favorite.py](apps/api/plane/app/serializers/favorite.py)
- [apps/api/plane/app/serializers/issue.py](apps/api/plane/app/serializers/issue.py)
- [apps/api/plane/app/serializers/state.py](apps/api/plane/app/serializers/state.py)
- [apps/api/plane/app/views/cycle/base.py](apps/api/plane/app/views/cycle/base.py)
- [apps/api/plane/app/views/cycle/issue.py](apps/api/plane/app/views/cycle/issue.py)
- [apps/api/plane/app/views/intake/base.py](apps/api/plane/app/views/intake/base.py)
- [apps/api/plane/app/views/issue/activity.py](apps/api/plane/app/views/issue/activity.py)
- [apps/api/plane/app/views/issue/attachment.py](apps/api/plane/app/views/issue/attachment.py)
- [apps/api/plane/app/views/issue/base.py](apps/api/plane/app/views/issue/base.py)
- [apps/api/plane/app/views/issue/comment.py](apps/api/plane/app/views/issue/comment.py)
- [apps/api/plane/app/views/issue/link.py](apps/api/plane/app/views/issue/link.py)
- [apps/api/plane/app/views/issue/reaction.py](apps/api/plane/app/views/issue/reaction.py)
- [apps/api/plane/app/views/issue/relation.py](apps/api/plane/app/views/issue/relation.py)
- [apps/api/plane/app/views/issue/sub_issue.py](apps/api/plane/app/views/issue/sub_issue.py)
- [apps/api/plane/app/views/issue/subscriber.py](apps/api/plane/app/views/issue/subscriber.py)
- [apps/api/plane/app/views/issue/version.py](apps/api/plane/app/views/issue/version.py)
- [apps/api/plane/app/views/module/base.py](apps/api/plane/app/views/module/base.py)
- [apps/api/plane/app/views/module/issue.py](apps/api/plane/app/views/module/issue.py)
- [apps/api/plane/app/views/state/base.py](apps/api/plane/app/views/state/base.py)
- [apps/api/plane/app/views/workspace/favorite.py](apps/api/plane/app/views/workspace/favorite.py)
- [apps/api/plane/tests/contract/api/test_api_write_roles.py](apps/api/plane/tests/contract/api/test_api_write_roles.py)
- [apps/api/plane/tests/contract/api/test_cycle_issue_project_scope.py](apps/api/plane/tests/contract/api/test_cycle_issue_project_scope.py)
- [apps/api/plane/tests/contract/api/test_external_api_guest_issue_visibility.py](apps/api/plane/tests/contract/api/test_external_api_guest_issue_visibility.py)
- [apps/api/plane/tests/contract/api/test_intake_issue_update.py](apps/api/plane/tests/contract/api/test_intake_issue_update.py)
- [apps/api/plane/tests/contract/api/test_issue_assignee_label_validation.py](apps/api/plane/tests/contract/api/test_issue_assignee_label_validation.py)
- [apps/api/plane/tests/contract/api/test_issue_audit_fields.py](apps/api/plane/tests/contract/api/test_issue_audit_fields.py)
- [apps/api/plane/tests/contract/api/test_issue_read_only_fields.py](apps/api/plane/tests/contract/api/test_issue_read_only_fields.py)
- [apps/api/plane/tests/contract/api/test_project_archive_scope.py](apps/api/plane/tests/contract/api/test_project_archive_scope.py)
- [apps/api/plane/tests/contract/api/test_state_admin_scope.py](apps/api/plane/tests/contract/api/test_state_admin_scope.py)
- [apps/api/plane/tests/contract/api/test_work_item_link_relation_project_scope.py](apps/api/plane/tests/contract/api/test_work_item_link_relation_project_scope.py)
- [apps/api/plane/tests/contract/app/test_cycle_issue_app.py](apps/api/plane/tests/contract/app/test_cycle_issue_app.py)
- [apps/api/plane/tests/contract/app/test_favorite_entity_scope_app.py](apps/api/plane/tests/contract/app/test_favorite_entity_scope_app.py)
- [apps/api/plane/tests/contract/app/test_guest_issue_subresource_scope_app.py](apps/api/plane/tests/contract/app/test_guest_issue_subresource_scope_app.py)
- [apps/api/plane/tests/contract/app/test_intake_issue_read_only_fields_app.py](apps/api/plane/tests/contract/app/test_intake_issue_read_only_fields_app.py)
- [apps/api/plane/tests/contract/app/test_issue_history_app.py](apps/api/plane/tests/contract/app/test_issue_history_app.py)
- [apps/api/plane/tests/contract/app/test_issue_history_scope_app.py](apps/api/plane/tests/contract/app/test_issue_history_scope_app.py)
- [apps/api/plane/tests/contract/app/test_issue_id_project_scope_app.py](apps/api/plane/tests/contract/app/test_issue_id_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_issue_read_only_fields_app.py](apps/api/plane/tests/contract/app/test_issue_read_only_fields_app.py)
- [apps/api/plane/tests/contract/app/test_module_issue_destroy_app.py](apps/api/plane/tests/contract/app/test_module_issue_destroy_app.py)
- [apps/api/plane/tests/contract/app/test_module_project_scope_app.py](apps/api/plane/tests/contract/app/test_module_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_state_admin_scope_app.py](apps/api/plane/tests/contract/app/test_state_admin_scope_app.py)
- [apps/api/plane/tests/contract/app/test_sub_issue_cross_project_scope_app.py](apps/api/plane/tests/contract/app/test_sub_issue_cross_project_scope_app.py)
- [apps/api/plane/tests/factories.py](apps/api/plane/tests/factories.py)
- [apps/api/plane/tests/unit/serializers/test_issue_serializer_api.py](apps/api/plane/tests/unit/serializers/test_issue_serializer_api.py)
- [apps/api/plane/tests/unit/views/test_issue_link.py](apps/api/plane/tests/unit/views/test_issue_link.py)
- [apps/api/plane/utils/cycle_transfer_issues.py](apps/api/plane/utils/cycle_transfer_issues.py)
- [apps/api/plane/utils/serializers.py](apps/api/plane/utils/serializers.py)

</details>



This document provides a deep technical architecture review of Plane's core domain APIs: Work Items (Issues), Sub-issues, Relations, Comments, Attachments, Cycles, Modules, Intake queues, and State mappings. It details the Django REST Framework (DRF) viewsets, serializers, validation pipelines, and query optimization patterns implemented across the API and application layers.

---

## 1. Work Items API and Serializer Validation Pipeline

The Work Item subsystem manages the entire lifecycle of an issue within a project. The primary write and validation logic is centralized in serializers such as `IssueSerializer` [apps/api/plane/api/serializers/issue.py:46-182]() and `IssueCreateSerializer` [apps/api/plane/app/serializers/issue.py:82-197](), backed by endpoint handlers in `apps/api/plane/api/views/issue.py` and `apps/api/plane/app/views/issue/base.py`.

### Validation & Relationship Enforcement
When creating or updating a work item, the serializer context passes `project_id` and `workspace_id` to enforce strict relational boundaries:
- **Assignees**: Validated against active `ProjectMember` records where the role meets threshold permissions (`role__gte=15`) [apps/api/plane/api/serializers/issue.py:125-140](). Providing foreign or inactive member IDs triggers an immediate `ValidationError` and rejects the entire request [apps/api/plane/tests/contract/api/test_issue_assignee_label_validation.py:77-126]().
- **Labels**: Checked against `Label` instances belonging explicitly to the target project [apps/api/plane/api/serializers/issue.py:142-152]().
- **States & Parents**: Verified to prevent cross-project or cross-workspace contamination [apps/api/plane/api/serializers/issue.py:154-171]().
- **HTML Content**: Sanitized via `validate_html_content` to prevent injection or malformed markup [apps/api/plane/api/serializers/issue.py:111-118]().

```mermaid
graph TD
    Client[ClientAPIRequest] -->|POST/PATCH payload| IssueSerializer[IssueSerializer.validate]
    IssueSerializer --> CheckAssignees["ProjectMember.objects.filter(project_id)"]
    IssueSerializer --> CheckLabels["Label.objects.filter(project_id)"]
    IssueSerializer --> CheckState["State.objects.filter(project_id)"]
    CheckAssignees -->|Invalid ID| Err1[ValidationError 400]
    CheckLabels -->|Foreign Label| Err2[ValidationError 400]
    CheckState -->|Invalid State| Err3[ValidationError 400]
    CheckAssignees -->|Valid| SaveIssue[Database Write Issue]
    CheckLabels -->|Valid| SaveIssue
    CheckState -->|Valid| SaveIssue
```

*Sources: [apps/api/plane/api/serializers/issue.py:46-182](), [apps/api/plane/app/serializers/issue.py:82-197](), [apps/api/plane/tests/contract/api/test_issue_assignee_label_validation.py:61-138]()*

---

## 2. Sub-Issues, Relations, Comments, and Attachments APIs

Extended work item features operate as modular sub-resources nested under project and issue identifiers.

### Sub-Issues
Retrieved through `SubIssuesEndpoint` [apps/api/plane/app/views/issue/sub_issue.py:33-176](), sub-issues inherit project permission guards via `ProjectEntityPermission` [apps/api/plane/app/views/issue/sub_issue.py:34](). The queryset dynamically annotates aggregations such as `cycle_id`, `link_count`, `attachment_count`, `sub_issues_count`, and array aggregates for labels, assignees, and modules [apps/api/plane/app/views/issue/sub_issue.py:42-137]().

### Issue Relations
Managed by `IssueRelationViewSet` [apps/api/plane/app/views/issue/relation.py:56-158](), relations link issues via typed mappings (e.g., `blocked_by`, `duplicate`, `relates_to`, `start_before`, `finish_before`). A security guard helper function `issue_in_project` [apps/api/plane/app/views/issue/relation.py:37-53]() ensures the referenced `issue_id` belongs to the URL's workspace and project, preventing cross-tenant information disclosure.

### Comments and Reactions
`IssueCommentViewSet` [apps/api/plane/app/views/issue/comment.py:33-151]() handles threaded commentary on work items. Comment writes are restricted to `COMMENT_WRITABLE_FIELDS` (`comment_html`, `comment_json`, `access`) [apps/api/plane/app/views/issue/comment.py:30](), while actors, timestamps, and relations are automatically bound by the server. Background tasks emit activity logs (`issue_activity.delay`) and webhooks (`model_activity.delay`) [apps/api/plane/app/views/issue/comment.py:123-143]().

### Attachments
Attachments are managed via `IssueAttachmentEndpoint` and `IssueAttachmentV2Endpoint` [apps/api/plane/app/views/issue/attachment.py:32-163](). Version 2 supports presigned S3/MinIO upload URLs by generating a `FileAsset` entity with `EntityTypeContext.ISSUE_ATTACHMENT` and validating MIME types against `settings.ATTACHMENT_MIME_TYPES` [apps/api/plane/app/views/issue/attachment.py:133-161]().

```mermaid
graph TD
    SubReq[GET SubIssuesEndpoint] --> AnnotateSub["Annotate cycle_id, link_count, sub_issues_count"]
    RelReq[GET IssueRelationViewSet] --> SecurityCheck["issue_in_project() validation"]
    CommentReq[POST IssueCommentViewSet] --> BindComment["Bind actor & project, trigger model_activity"]
    AttachReq[POST IssueAttachmentV2Endpoint] --> PresignS3["Generate presigned S3 URL & FileAsset"]
```

*Sources: [apps/api/plane/app/views/issue/sub_issue.py:33-176](), [apps/api/plane/app/views/issue/relation.py:37-158](), [apps/api/plane/app/views/issue/comment.py:33-151](), [apps/api/plane/app/views/issue/attachment.py:32-163]()*

---

## 3. Cycles and Modules APIs

Cycles and Modules organize work items into time-boxed sprints or logical groupings.

### Cycle Architecture
`CycleListCreateAPIEndpoint` [apps/api/plane/api/views/cycle.py:82-170]() queries cycles filtered by workspace slug and project ID. It annotates aggregate counts across issue state groups (`total_issues`, `completed_issues`, `cancelled_issues`, `started_issues`, `unstarted_issues`, `backlog_issues`) by joining through the `CycleIssue` through-model [apps/api/plane/api/views/cycle.py:103-166]().

### Module Architecture
`ModuleListCreateAPIEndpoint` [apps/api/plane/api/views/module.py:79-174]() operates similarly for project modules, linking via `ModuleIssue` and `ModuleLink` tables while prefetching leads, members, and custom link metadata [apps/api/plane/api/views/module.py:88-101]().

```mermaid
graph TD
    CycleQuery[CycleListCreateAPIEndpoint] --> CycleAnnotate["Annotate State Group Counts: total, completed, started"]
    ModuleQuery[ModuleListCreateAPIEndpoint] --> ModuleAnnotate["Annotate Module Issue Groups via ModuleIssue table"]
    CycleQuery --> CycleIssueModel[CycleIssue Through-Model]
    ModuleQuery --> ModuleIssueModel[ModuleIssue Through-Model]
```

*Sources: [apps/api/plane/api/views/cycle.py:82-170](), [apps/api/plane/api/views/module.py:79-174]*()

---

## 4. Intake and State APIs

The intake queue provides a triage mechanism for incoming work requests before they enter standard project backlogs.

### Intake Issue Management
`IntakeIssueListCreateAPIEndpoint` [apps/api/plane/api/views/intake.py:57-182]() governs the intake workflow:
- **Feature Flag Verification**: Confirms `project.intake_view` is enabled and an `Intake` configuration exists [apps/api/plane/api/views/intake.py:74-75]().
- **Triage State Binding**: Automatically assigns incoming items to the project's designated triage state retrieved via `State.triage_objects` [apps/api/plane/api/views/intake.py:180]().
- **Guest Restriction**: Restricted guests are isolated to view or submit only intake issues they created themselves [apps/api/plane/api/views/intake.py:87-90]().

```mermaid
graph TD
    IntakeReq[POST IntakeIssueListCreateAPIEndpoint] --> CheckIntakeEnabled["Verify project.intake_view == True"]
    CheckIntakeEnabled --> FetchTriageState["State.triage_objects.filter(project_id)"]
    FetchTriageState --> CreateIntakeIssue["Create IntakeIssue and parent Issue"]
    CreateIntakeIssue --> TriggerTask[Trigger issue_activity background task]
```

*Sources: [apps/api/plane/api/views/intake.py:57-182]*()

---

# Page: Projects, Workspaces, and Members APIs

# Projects, Workspaces, and Members APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/migration-check.yml](.github/workflows/migration-check.yml)
- [apps/api/.dockerignore](apps/api/.dockerignore)
- [apps/api/.python-version](apps/api/.python-version)
- [apps/api/Dockerfile.dev](apps/api/Dockerfile.dev)
- [apps/api/plane/api/serializers/__init__.py](apps/api/plane/api/serializers/__init__.py)
- [apps/api/plane/api/serializers/cycle.py](apps/api/plane/api/serializers/cycle.py)
- [apps/api/plane/api/serializers/member.py](apps/api/plane/api/serializers/member.py)
- [apps/api/plane/api/serializers/module.py](apps/api/plane/api/serializers/module.py)
- [apps/api/plane/api/serializers/project.py](apps/api/plane/api/serializers/project.py)
- [apps/api/plane/api/urls/member.py](apps/api/plane/api/urls/member.py)
- [apps/api/plane/api/urls/module.py](apps/api/plane/api/urls/module.py)
- [apps/api/plane/api/urls/project.py](apps/api/plane/api/urls/project.py)
- [apps/api/plane/api/views/__init__.py](apps/api/plane/api/views/__init__.py)
- [apps/api/plane/api/views/member.py](apps/api/plane/api/views/member.py)
- [apps/api/plane/api/views/project.py](apps/api/plane/api/views/project.py)
- [apps/api/plane/app/permissions/project.py](apps/api/plane/app/permissions/project.py)
- [apps/api/plane/app/serializers/draft.py](apps/api/plane/app/serializers/draft.py)
- [apps/api/plane/app/serializers/notification.py](apps/api/plane/app/serializers/notification.py)
- [apps/api/plane/app/serializers/page.py](apps/api/plane/app/serializers/page.py)
- [apps/api/plane/app/serializers/user.py](apps/api/plane/app/serializers/user.py)
- [apps/api/plane/app/views/analytic/advance.py](apps/api/plane/app/views/analytic/advance.py)
- [apps/api/plane/app/views/analytic/base.py](apps/api/plane/app/views/analytic/base.py)
- [apps/api/plane/app/views/analytic/project_analytics.py](apps/api/plane/app/views/analytic/project_analytics.py)
- [apps/api/plane/app/views/base.py](apps/api/plane/app/views/base.py)
- [apps/api/plane/app/views/cycle/archive.py](apps/api/plane/app/views/cycle/archive.py)
- [apps/api/plane/app/views/estimate/base.py](apps/api/plane/app/views/estimate/base.py)
- [apps/api/plane/app/views/module/archive.py](apps/api/plane/app/views/module/archive.py)
- [apps/api/plane/app/views/project/base.py](apps/api/plane/app/views/project/base.py)
- [apps/api/plane/app/views/project/invite.py](apps/api/plane/app/views/project/invite.py)
- [apps/api/plane/app/views/project/member.py](apps/api/plane/app/views/project/member.py)
- [apps/api/plane/app/views/search/base.py](apps/api/plane/app/views/search/base.py)
- [apps/api/plane/app/views/search/issue.py](apps/api/plane/app/views/search/issue.py)
- [apps/api/plane/app/views/view/base.py](apps/api/plane/app/views/view/base.py)
- [apps/api/plane/app/views/workspace/base.py](apps/api/plane/app/views/workspace/base.py)
- [apps/api/plane/app/views/workspace/cycle.py](apps/api/plane/app/views/workspace/cycle.py)
- [apps/api/plane/app/views/workspace/draft.py](apps/api/plane/app/views/workspace/draft.py)
- [apps/api/plane/app/views/workspace/member.py](apps/api/plane/app/views/workspace/member.py)
- [apps/api/plane/app/views/workspace/module.py](apps/api/plane/app/views/workspace/module.py)
- [apps/api/plane/app/views/workspace/user.py](apps/api/plane/app/views/workspace/user.py)
- [apps/api/plane/app/views/workspace/user_preference.py](apps/api/plane/app/views/workspace/user_preference.py)
- [apps/api/plane/authentication/utils/workspace_project_join.py](apps/api/plane/authentication/utils/workspace_project_join.py)
- [apps/api/plane/bgtasks/analytic_plot_export.py](apps/api/plane/bgtasks/analytic_plot_export.py)
- [apps/api/plane/space/serializer/issue.py](apps/api/plane/space/serializer/issue.py)
- [apps/api/plane/space/utils/grouper.py](apps/api/plane/space/utils/grouper.py)
- [apps/api/plane/tests/contract/api/test_api_permission_parity.py](apps/api/plane/tests/contract/api/test_api_permission_parity.py)
- [apps/api/plane/tests/contract/api/test_cycles.py](apps/api/plane/tests/contract/api/test_cycles.py)
- [apps/api/plane/tests/contract/api/test_project_members_roster_scope.py](apps/api/plane/tests/contract/api/test_project_members_roster_scope.py)
- [apps/api/plane/tests/contract/app/test_avatar_url_annotation.py](apps/api/plane/tests/contract/app/test_avatar_url_annotation.py)
- [apps/api/plane/tests/contract/app/test_deploy_board_cross_workspace_scope_app.py](apps/api/plane/tests/contract/app/test_deploy_board_cross_workspace_scope_app.py)
- [apps/api/plane/tests/contract/app/test_deploy_board_project_scope_app.py](apps/api/plane/tests/contract/app/test_deploy_board_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_draft_to_issue_owner_scope_app.py](apps/api/plane/tests/contract/app/test_draft_to_issue_owner_scope_app.py)
- [apps/api/plane/tests/contract/app/test_member_preference_scope_app.py](apps/api/plane/tests/contract/app/test_member_preference_scope_app.py)
- [apps/api/plane/tests/contract/app/test_project_invite_list_scope_app.py](apps/api/plane/tests/contract/app/test_project_invite_list_scope_app.py)
- [apps/api/plane/tests/contract/app/test_project_join_cross_project_activation.py](apps/api/plane/tests/contract/app/test_project_join_cross_project_activation.py)
- [apps/api/plane/tests/contract/app/test_project_member_is_active_authz.py](apps/api/plane/tests/contract/app/test_project_member_is_active_authz.py)
- [apps/api/plane/tests/contract/app/test_project_self_join_role_app.py](apps/api/plane/tests/contract/app/test_project_self_join_role_app.py)
- [apps/api/plane/tests/contract/app/test_search_guest_scope_app.py](apps/api/plane/tests/contract/app/test_search_guest_scope_app.py)
- [apps/api/plane/tests/contract/app/test_undecorated_action_authz_app.py](apps/api/plane/tests/contract/app/test_undecorated_action_authz_app.py)
- [apps/api/plane/tests/contract/app/test_user_owned_fk_scope_app.py](apps/api/plane/tests/contract/app/test_user_owned_fk_scope_app.py)
- [apps/api/plane/tests/contract/app/test_view_create_membership_app.py](apps/api/plane/tests/contract/app/test_view_create_membership_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_analytics_project_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_analytics_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_cycles_modules_project_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_cycles_modules_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_draft_project_membership_app.py](apps/api/plane/tests/contract/app/test_workspace_draft_project_membership_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_member_mass_assignment_app.py](apps/api/plane/tests/contract/app/test_workspace_member_mass_assignment_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_stats_grouping_project_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_stats_grouping_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_user_preference_app.py](apps/api/plane/tests/contract/app/test_workspace_user_preference_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_user_profile_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_user_profile_scope_app.py)
- [apps/api/plane/tests/unit/utils/test_grouper.py](apps/api/plane/tests/unit/utils/test_grouper.py)
- [apps/api/plane/tests/unit/views/test_routed_action_authorization.py](apps/api/plane/tests/unit/views/test_routed_action_authorization.py)
- [apps/api/plane/utils/analytics_plot.py](apps/api/plane/utils/analytics_plot.py)
- [apps/api/plane/utils/grouper.py](apps/api/plane/utils/grouper.py)
- [apps/api/plane/utils/permissions/project.py](apps/api/plane/utils/permissions/project.py)
- [packages/utils/src/module.ts](packages/utils/src/module.ts)

</details>



## Purpose and Scope
This wiki page provides a comprehensive technical overview of the project endpoints, workspace-level resources, membership controls, invitation flows, draft issues, views, global search, and analytics APIs within the Plane Django backend architecture (`apps/api/plane/`). It details data flows, serializer validations, custom permissions, and database annotations utilized by these subsystems.

---

## 1. Project Endpoints and Serializers

Projects serve as containers for work items, cycles, modules, pages, and states within a workspace. Project endpoints are implemented via `ProjectViewSet` (`apps/api/plane/app/views/project/base.py`) [apps/api/plane/app/views/project/base.py:48-100]() and `ProjectListCreateAPIEndpoint` (`apps/api/plane/api/views/project.py`) [apps/api/plane/api/views/project.py:81-148]().

### Data Architecture and Annotations
When querying projects, the backend annotates querysets with metadata such as user favorites, member roles, deployed board anchors, and intake counts using Django subqueries and database aggregations:

```python
# apps/api/plane/app/views/project/base.py
class ProjectViewSet(BaseViewSet):
    serializer_class = ProjectListSerializer
    model = Project
    webhook_event = "project"
    use_read_replica = True
    ...
```
[apps/api/plane/app/views/project/base.py:48-53]()

- **`ProjectCreateSerializer` & `ProjectUpdateSerializer`**: Located in `apps/api/plane/api/serializers/project.py` [apps/api/plane/api/serializers/project.py:22-197](), these serializers validate unique identifiers, verify that project leads and default assignees belong actively to the workspace, and generate fallback randomized icon properties (`logo_props`) if none are supplied.

```mermaid
graph TD
    A["Client Request"] --> B["ProjectListCreateAPIEndpoint.get"]
    B --> C["ProjectViewSet.get_queryset"]
    C --> D["Database Read Replica"]
    D --> E["Annotate: is_favorite, member_role, anchor, sort_order"]
    E --> F["ProjectListSerializer"]
    F --> G["JSON Response"]
```
*Figure 1: Project Retrieval and Annotation Flow*

Sources:
- `apps/api/plane/app/views/project/base.py:48-144` [apps/api/plane/app/views/project/base.py:48-144]()
- `apps/api/plane/api/views/project.py:81-204` [apps/api/plane/api/views/project.py:81-204]()
- `apps/api/plane/api/serializers/project.py:22-197` [apps/api/plane/api/serializers/project.py:22-197]()

---

## 2. Project Members and Invitations APIs

Membership within projects is governed by `ProjectMemberViewSet` (`apps/api/plane/app/views/project/member.py`) [apps/api/plane/app/views/project/member.py:37-43](), while invitations are handled by `ProjectInvitationsViewset` and `UserProjectInvitationsViewset` (`apps/api/plane/app/views/project/invite.py`) [apps/api/plane/app/views/project/invite.py:39-181]().

### Member Roster Management and Role Hierarchy
When adding members to a project via `ProjectMemberViewSet.create`:
1. Workspace roles are verified to ensure project members are not assigned roles inconsistent with their workspace privileges.
2. Existing inactive memberships (`is_active=False`) are updated and reactivated.
3. New `ProjectMember` and `ProjectUserProperty` records are bulk-created.
4. Asynchronous notification emails are dispatched via Celery tasks (`project_add_user_email`).

```mermaid
graph TD
    A["ProjectMemberViewSet.create"] --> B["Validate Workspace Roles"]
    B --> C["Check Existing ProjectMember Records"]
    C --> D["Bulk Update Reactivated Members"]
    C --> E["Bulk Create New ProjectMembers & Issue Properties"]
    E --> F["Trigger project_add_user_email Celery Task"]
    F --> G["Return ProjectMemberRoleSerializer Data"]
```
*Figure 2: Project Member Addition Flow*

### Invitation Workflows
- **`ProjectInvitationsViewset`**: Restricted to project admins (`ROLE.ADMIN`), handling email validation, JWT token generation for invites, and dispatching invitation background jobs [apps/api/plane/app/views/project/invite.py:57-130]().
- **`UserProjectInvitationsViewset`**: Allows authenticated workspace members to bulk-join accessible projects, enforcing network-level restrictions (e.g., secret projects require workspace admin privileges) [apps/api/plane/app/views/project/invite.py:132-181]().

Sources:
- `apps/api/plane/app/views/project/member.py:37-164` [apps/api/plane/app/views/project/member.py:37-164]()
- `apps/api/plane/app/views/project/invite.py:39-181` [apps/api/plane/app/views/project/invite.py:39-181]()

---

## 3. Workspace Drafts, Views, Search, and Analytics APIs

### Workspace Draft Issues
`WorkspaceDraftIssueViewSet` (`apps/api/plane/app/views/workspace/draft.py`) manages draft work items before formal publication [apps/api/plane/app/views/workspace/draft.py:67-116](). It annotates draft items with aggregate arrays for labels, assignees, and modules:

```python
# apps/api/plane/app/views/workspace/draft.py
class WorkspaceDraftIssueViewSet(BaseViewSet):
    model = DraftIssue

    def get_queryset(self):
        return (
            DraftIssue.objects.filter(workspace__slug=self.kwargs.get("slug"))
            .select_related("workspace", "project", "state", "parent")
            .prefetch_related("assignees", "labels", "draft_issue_module__module")
            ...
```
[apps/api/plane/app/views/workspace/draft.py:67-74]()

### Workspace Views
`WorkspaceViewViewSet` (`apps/api/plane/app/views/view/base.py`) handles custom filter views across a workspace [apps/api/plane/app/views/view/base.py:53-83](). It ensures locking mechanisms prevent unauthorized edits and verifies that guest roles only access views they own [apps/api/plane/app/views/view/base.py:93-137]().

### Global Search Endpoint
`GlobalSearchEndpoint` (`apps/api/plane/app/views/search/base.py`) provides unified querying across workspaces, projects, issues, cycles, modules, and pages [apps/api/plane/app/views/search/base.py:46-120](). For issues, it parses whole integers to match `sequence_id` fields while respecting project visibility constraints and guest permissions [apps/api/plane/app/views/search/base.py:83-120]().

### Analytics Endpoint
`AnalyticsEndpoint` (`apps/api/plane/app/views/analytic/base.py`) aggregates workspace work item distributions across axes (e.g., states, labels, assignees, cycles, modules) [apps/api/plane/app/views/analytic/base.py:38-169](). It validates requested dimensions against `VALID_ANALYTICS_FIELDS` and `VALID_YAXIS`, queries active project memberships, and builds graph payloads [apps/api/plane/app/views/analytic/base.py:41-76]().

Sources:
- `apps/api/plane/app/views/workspace/draft.py:67-116` [apps/api/plane/app/views/workspace/draft.py:67-116]()
- `apps/api/plane/app/views/view/base.py:53-137` [apps/api/plane/app/views/view/base.py:53-137]()
- `apps/api/plane/app/views/search/base.py:46-120` [apps/api/plane/app/views/search/base.py:46-120]()
- `apps/api/plane/app/views/analytic/base.py:38-169` [apps/api/plane/app/views/analytic/base.py:38-169]()

---

## 4. Permissions and Authorization Architecture

Access control for projects and workspaces relies on Django REST Framework `BasePermission` classes located in `apps/api/plane/app/permissions/project.py` [apps/api/plane/app/permissions/project.py:13-182]() and mirrored in `apps/api/plane/utils/permissions/project.py` [apps/api/plane/utils/permissions/project.py:13-162]().

### Key Permission Classes
- **`ProjectBasePermission`**: Enforces that safe methods (`GET`, `HEAD`, `OPTIONS`) require active workspace membership, `POST` requests require workspace admin/member standing, and mutations require active project admin membership or workspace admin rights [apps/api/plane/app/permissions/project.py:13-54]().
- **`ProjectMemberPermission`**: Restricts project membership administration to authorized roles on the target project [apps/api/plane/app/permissions/project.py:101-133]().
- **`ProjectAdminPermission`**: Validates project admin status or workspace admin privileges overlapping with project membership [apps/api/plane/app/permissions/project.py:169-182]().

```mermaid
graph TD
    A["API Request"] --> B{"Request Method"}
    B -- "SAFE_METHODS" --> C["Check WorkspaceMember is_active=True"]
    B -- "POST" --> D["Check WorkspaceMember Role [ADMIN, MEMBER]"]
    B -- "PUT/PATCH/DELETE" --> E["Check ProjectMember Role (ADMIN or Workspace ADMIN)"]
    C --> F["Allow or Deny"]
    D --> F
    E --> F
```
*Figure 3: Project Authorization Evaluation Logic*

Sources:
- `apps/api/plane/app/permissions/project.py:13-182` [apps/api/plane/app/permissions/project.py:13-182]()
- `apps/api/plane/utils/permissions/project.py:13-163` [apps/api/plane/utils/permissions/project.py:13-162]()

---

# Page: Pages and Public Spaces APIs

# Pages and Public Spaces APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/plane/app/permissions/page.py](apps/api/plane/app/permissions/page.py)
- [apps/api/plane/app/urls/api.py](apps/api/plane/app/urls/api.py)
- [apps/api/plane/app/urls/page.py](apps/api/plane/app/urls/page.py)
- [apps/api/plane/app/views/__init__.py](apps/api/plane/app/views/__init__.py)
- [apps/api/plane/app/views/exporter/base.py](apps/api/plane/app/views/exporter/base.py)
- [apps/api/plane/app/views/page/base.py](apps/api/plane/app/views/page/base.py)
- [apps/api/plane/app/views/page/version.py](apps/api/plane/app/views/page/version.py)
- [apps/api/plane/bgtasks/issue_activities_task.py](apps/api/plane/bgtasks/issue_activities_task.py)
- [apps/api/plane/license/api/views/instance.py](apps/api/plane/license/api/views/instance.py)
- [apps/api/plane/space/views/intake.py](apps/api/plane/space/views/intake.py)
- [apps/api/plane/space/views/issue.py](apps/api/plane/space/views/issue.py)
- [apps/api/plane/space/views/project.py](apps/api/plane/space/views/project.py)
- [apps/api/plane/tests/contract/app/test_export_history_scope.py](apps/api/plane/tests/contract/app/test_export_history_scope.py)
- [apps/api/plane/tests/contract/app/test_export_order_by_allowlist_app.py](apps/api/plane/tests/contract/app/test_export_order_by_allowlist_app.py)
- [apps/api/plane/tests/contract/app/test_issue_subresource_scope_app.py](apps/api/plane/tests/contract/app/test_issue_subresource_scope_app.py)
- [apps/api/plane/tests/contract/app/test_page_guest_view_scope_app.py](apps/api/plane/tests/contract/app/test_page_guest_view_scope_app.py)
- [apps/api/plane/tests/contract/app/test_page_order_by_allowlist_app.py](apps/api/plane/tests/contract/app/test_page_order_by_allowlist_app.py)
- [apps/api/plane/tests/contract/app/test_page_version_project_scope_app.py](apps/api/plane/tests/contract/app/test_page_version_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_spaces_board_object_scope_app.py](apps/api/plane/tests/contract/app/test_spaces_board_object_scope_app.py)
- [apps/api/plane/tests/unit/bg_tasks/test_issue_activity_scope.py](apps/api/plane/tests/unit/bg_tasks/test_issue_activity_scope.py)
- [apps/api/plane/utils/order_queryset.py](apps/api/plane/utils/order_queryset.py)
- [apps/api/plane/utils/permissions/page.py](apps/api/plane/utils/permissions/page.py)
- [apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(detail)/[pageId]/page.tsx](apps/web/app/(all)/[workspaceSlug]/(projects)/projects/(detail)/[projectId]/pages/(detail)/[pageId]/page.tsx)
- [packages/constants/src/auth/core.ts](packages/constants/src/auth/core.ts)
- [packages/constants/src/auth/extended.ts](packages/constants/src/auth/extended.ts)
- [packages/types/src/instance/auth-ee.ts](packages/types/src/instance/auth-ee.ts)
- [packages/types/src/instance/base.ts](packages/types/src/instance/base.ts)
- [packages/types/src/instance/index.ts](packages/types/src/instance/index.ts)
- [packages/types/src/users.ts](packages/types/src/users.ts)
- [packages/types/src/workspace.ts](packages/types/src/workspace.ts)

</details>



## Purpose and Scope

This page details the backend architecture, API endpoints, serialization layers, versioning, permission frameworks, and public deploy board (Spaces) integrations for pages and public projects within the Plane monorepo (`https://github.com/makeplane/plane`). It covers the authenticated workspace page management APIs implemented in `PageViewSet`, the security scoping enforced by `ProjectPagePermission`, and the unauthenticated public Spaces API surface (`ProjectIssuesPublicEndpoint`, `IntakeIssuePublicViewSet`, and deploy board endpoints) designed for external collaboration boards.

Sources:
- `apps/api/plane/app/views/page/base.py`
- `apps/api/plane/app/permissions/page.py`
- `apps/api/plane/space/views/issue.py`
- `apps/api/plane/space/views/intake.py`
- `apps/api/plane/space/views/project.py`

---

## Page API Architecture and Endpoints (`PageViewSet`)

Pages in Plane are hierarchical, project-associated documents supporting rich text content (`description_json`, `description_binary`, `description_html`), labels, favorites, and locking. The core CRUD operations and custom query transformations are managed by `PageViewSet` [apps/api/plane/app/views/page/base.py:77-186]().

### Queryset Filtering and Annotations

The `get_queryset()` method of `PageViewSet` builds a highly optimized queryset scoped to the active workspace (`slug`) and project (`project_id`) [apps/api/plane/app/views/page/base.py:83-143](). Key features include:
- **Favorite Exists Annotation**: Annotates each page with an `is_favorite` boolean via `UserFavorite` subqueries [apps/api/plane/app/views/page/base.py:84-104]().
- **Project Association**: Filters pages linked via `ProjectPage` where the project is active and unarchived [apps/api/plane/app/views/page/base.py:94-98, 141-141]().
- **Query Parameter Sanitization**: Protects against Django ORM `order_by` injection vulnerabilities by sanitizing user-supplied `order_by` parameters against `PAGE_ORDER_BY_ALLOWLIST` [apps/api/plane/utils/order_queryset.py:79-84, 135-156]() and pinning favorites first [apps/api/plane/app/views/page/base.py:113-121]().
- **Aggregations**: Collects `label_ids` and `project_ids` using PostgreSQL `ArrayAgg` and `Coalesce` [apps/api/plane/app/views/page/base.py:128-140]().

```python
class PageViewSet(BaseViewSet):
    serializer_class = PageSerializer
    model = Page
    permission_classes = [ProjectPagePermission]
    search_fields = ["name"]
```
*(Excerpt from `PageViewSet` definition)* [apps/api/plane/app/views/page/base.py:77-82]()

### Creation and Hierarchical Management

When creating a page (`create`), `PageViewSet` initializes serializers with contextual attributes (`project_id`, `owned_by_id`, and rich text payloads) and triggers an asynchronous transaction task `page_transaction.delay(...)` to track history [apps/api/plane/app/views/page/base.py:145-168](). 

For recursive operations such as archiving or unarchiving a page and all of its nested descendant pages, raw SQL with recursive Common Table Expressions (CTEs) is executed via database cursors (`unarchive_archive_page_and_descendants`) [apps/api/plane/app/views/page/base.py:61-75]().

Sources:
- `apps/api/plane/app/views/page/base.py`
- `apps/api/plane/utils/order_queryset.py`

---

## Page Permissions and Security (`ProjectPagePermission`)

Access control for workspace and project pages is governed by `ProjectPagePermission`, a custom Django REST Framework permission class [apps/api/plane/app/permissions/page.py:18-22]().

### Permission Evaluation Flow

1. **Authentication Check**: Anonymous requests are immediately rejected (`request.user.is_anonymous`) [apps/api/plane/app/permissions/page.py:28-29]().
2. **Project Membership**: Validates active membership in the target project via `_check_project_member_access` [apps/api/plane/app/permissions/page.py:73-86]().
3. **Object Scoping**: When a `page_id` is supplied, the view ensures the page belongs to the workspace and maintains an active, non-deleted `ProjectPage` relation to the project [apps/api/plane/app/permissions/page.py:41-55](). This mitigates cross-project ID leakage within the same tenant [apps/api/plane/tests/contract/app/test_page_guest_view_scope_app.py:1-40]().
4. **Role and Visibility Rules**:
   - Page owners (`page.owned_by_id == user_id`) bypass strict role restrictions [apps/api/plane/app/permissions/page.py:57-59]().
   - Guest roles (`ROLE.GUEST`) are restricted unless `guest_view_all_features` is enabled on the project [apps/api/plane/app/permissions/page.py:61-64]().
   - HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`) are gated by role (`ADMIN`, `MEMBER`, `GUEST`) [apps/api/plane/app/permissions/page.py:105-134]().

Sources:
- `apps/api/plane/app/permissions/page.py`
- `apps/api/plane/utils/permissions/page.py`

---

## Public Spaces (Deploy Board) API Surface

Plane allows projects and issues to be published externally via "Deploy Boards" (`DeployBoard` model). The `plane.space` app provides unauthenticated (`AllowAny`) or read-optimized endpoints under `/api/public/anchor/<anchor>/...` [apps/api/plane/space/views/issue.py:106-107]().

### Deploy Board Resolution and Settings

Public endpoints resolve their parent entity via a unique UUID or slug anchor:
- **`ProjectDeployBoardPublicSettingsEndpoint`**: Retrieves public deploy board configuration and metadata using the URL `anchor` [apps/api/plane/space/views/project.py:19-25]().
- **`WorkspaceProjectDeployBoardEndpoint`**: Lists public projects within a workspace [apps/api/plane/space/views/project.py:28-51]().
- **`ProjectMembersEndpoint`**: Returns active project members visible on the public board [apps/api/plane/space/views/project.py:65-86]().

### Public Issues and Intake Endpoints

- **`ProjectIssuesPublicEndpoint`**: Fetches filtered, ordered, and grouped issues for a public project board using `Issue.issue_objects` (which excludes draft, archived, and triage states) [apps/api/plane/space/views/issue.py:106-123]() and annotates sub-issue, link, and attachment counts [apps/api/plane/space/views/issue.py:137-156]().
- **`IntakeIssuePublicViewSet`**: Manages public intake submissions on a deploy board, verifying that intake instances are bound to the board's project and sanitizing HTML content via `validate_html_content` to prevent stored XSS [apps/api/plane/space/views/intake.py:32-170]().

### Object-ID Scoping and Security (`WEB-8283`)

To prevent cross-tenant or cross-project data manipulation on public boards, helper guards bind caller-supplied object IDs to the deploy board's project and workspace:
- `_issue_in_board_scope(issue_id, project_deploy_board)` ensures written interactions (comments, votes, reactions) target valid issues exposed by that specific board [apps/api/plane/space/views/issue.py:76-87]().
- `_comment_in_board_scope(comment_id, project_deploy_board)` validates external comment access levels [apps/api/plane/space/views/issue.py:90-97]().

Sources:
- `apps/api/plane/space/views/issue.py`
- `apps/api/plane/space/views/intake.py`
- `apps/api/plane/space/views/project.py`
- `apps/api/plane/tests/contract/app/test_spaces_board_object_scope_app.py`

---

## Architectural Diagrams

### Diagram 1: Page API Data Flow & Request Processing
This diagram bridges natural language concepts to code entities for page requests, depicting how `PageViewSet` interacts with serializers, security permissions, and background tasks.

```mermaid
graph TD
    Client["Client Request"] --> APIRouter["URL Router apps/api/plane/app/urls/page.py"]
    APIRouter --> ViewSet["PageViewSet apps/api/plane/app/views/page/base.py"]
    
    subgraph SecurityLayer
        ViewSet --> Perm["ProjectPagePermission apps/api/plane/app/permissions/page.py"]
        Perm --> Sanitizer["sanitize_order_by apps/api/plane/utils/order_queryset.py"]
    end

    subgraph DataLayer
        Sanitizer --> QS["PageViewSet.get_queryset()"]
        QS --> DB[(PostgreSQL Database: pages, project_pages)]
    end

    subgraph AsyncProcessing
        ViewSet -->|Create/Update| Task["page_transaction apps/api/plane/bgtasks/page_transaction_task.py"]
    end

    DB --> Serializer["PageSerializer / PageDetailSerializer"]
    Serializer --> Response["HTTP 200/201 Response"]
```
Sources:
- `apps/api/plane/app/views/page/base.py`
- `apps/api/plane/app/permissions/page.py`
- `apps/api/plane/utils/order_queryset.py`

### Diagram 2: Public Spaces Deploy Board Resolution & Scoping
This diagram illustrates the flow for public Spaces (deploy board) requests, mapping public API endpoints to anchor resolution and object-scoping security checks.

```mermaid
graph TD
    PublicClient["Public User / Browser"] --> PublicRouter["Public URL Router /api/public/anchor/<anchor>"]
    
    PublicRouter --> Endpoint1["ProjectIssuesPublicEndpoint apps/api/plane/space/views/issue.py"]
    PublicRouter --> Endpoint2["IntakeIssuePublicViewSet apps/api/plane/space/views/intake.py"]
    PublicRouter --> Endpoint3["ProjectDeployBoardPublicSettingsEndpoint apps/api/plane/space/views/project.py"]

    subgraph ScopeValidation
        Endpoint1 --> BoardLookup["DeployBoard.objects.filter(anchor=anchor)"]
        BoardLookup --> ScopeCheck["_issue_in_board_scope() apps/api/plane/space/views/issue.py"]
    end

    ScopeCheck --> PublicDB[(PostgreSQL Database: DeployBoard, Issue, IntakeIssue)]
    PublicDB --> PublicResponse["JSON Response (Public Board Data)"]
```
Sources:
- `apps/api/plane/space/views/issue.py`
- `apps/api/plane/space/views/intake.py`
- `apps/api/plane/space/views/project.py`
- `apps/api/plane/tests/contract/app/test_spaces_board_object_scope_app.py`

---

# Page: Authentication, Permissions and Security

# Authentication, Permissions and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/plane/api/middleware/api_authentication.py](apps/api/plane/api/middleware/api_authentication.py)
- [apps/api/plane/app/middleware/api_authentication.py](apps/api/plane/app/middleware/api_authentication.py)
- [apps/api/plane/app/permissions/workspace.py](apps/api/plane/app/permissions/workspace.py)
- [apps/api/plane/app/serializers/__init__.py](apps/api/plane/app/serializers/__init__.py)
- [apps/api/plane/app/serializers/api.py](apps/api/plane/app/serializers/api.py)
- [apps/api/plane/app/serializers/workspace.py](apps/api/plane/app/serializers/workspace.py)
- [apps/api/plane/app/views/api.py](apps/api/plane/app/views/api.py)
- [apps/api/plane/app/views/notification/base.py](apps/api/plane/app/views/notification/base.py)
- [apps/api/plane/app/views/timezone/base.py](apps/api/plane/app/views/timezone/base.py)
- [apps/api/plane/app/views/user/base.py](apps/api/plane/app/views/user/base.py)
- [apps/api/plane/app/views/workspace/invite.py](apps/api/plane/app/views/workspace/invite.py)
- [apps/api/plane/authentication/adapter/base.py](apps/api/plane/authentication/adapter/base.py)
- [apps/api/plane/authentication/adapter/oauth.py](apps/api/plane/authentication/adapter/oauth.py)
- [apps/api/plane/authentication/provider/credentials/email.py](apps/api/plane/authentication/provider/credentials/email.py)
- [apps/api/plane/authentication/provider/credentials/magic_code.py](apps/api/plane/authentication/provider/credentials/magic_code.py)
- [apps/api/plane/authentication/provider/oauth/gitea.py](apps/api/plane/authentication/provider/oauth/gitea.py)
- [apps/api/plane/authentication/provider/oauth/github.py](apps/api/plane/authentication/provider/oauth/github.py)
- [apps/api/plane/authentication/provider/oauth/gitlab.py](apps/api/plane/authentication/provider/oauth/gitlab.py)
- [apps/api/plane/authentication/provider/oauth/google.py](apps/api/plane/authentication/provider/oauth/google.py)
- [apps/api/plane/authentication/rate_limit.py](apps/api/plane/authentication/rate_limit.py)
- [apps/api/plane/authentication/session.py](apps/api/plane/authentication/session.py)
- [apps/api/plane/authentication/utils/oauth_state.py](apps/api/plane/authentication/utils/oauth_state.py)
- [apps/api/plane/authentication/utils/password.py](apps/api/plane/authentication/utils/password.py)
- [apps/api/plane/authentication/views/app/email.py](apps/api/plane/authentication/views/app/email.py)
- [apps/api/plane/authentication/views/app/gitea.py](apps/api/plane/authentication/views/app/gitea.py)
- [apps/api/plane/authentication/views/app/github.py](apps/api/plane/authentication/views/app/github.py)
- [apps/api/plane/authentication/views/app/gitlab.py](apps/api/plane/authentication/views/app/gitlab.py)
- [apps/api/plane/authentication/views/app/google.py](apps/api/plane/authentication/views/app/google.py)
- [apps/api/plane/authentication/views/app/magic.py](apps/api/plane/authentication/views/app/magic.py)
- [apps/api/plane/authentication/views/app/password_management.py](apps/api/plane/authentication/views/app/password_management.py)
- [apps/api/plane/authentication/views/common.py](apps/api/plane/authentication/views/common.py)
- [apps/api/plane/authentication/views/space/email.py](apps/api/plane/authentication/views/space/email.py)
- [apps/api/plane/authentication/views/space/gitea.py](apps/api/plane/authentication/views/space/gitea.py)
- [apps/api/plane/authentication/views/space/github.py](apps/api/plane/authentication/views/space/github.py)
- [apps/api/plane/authentication/views/space/gitlab.py](apps/api/plane/authentication/views/space/gitlab.py)
- [apps/api/plane/authentication/views/space/google.py](apps/api/plane/authentication/views/space/google.py)
- [apps/api/plane/authentication/views/space/magic.py](apps/api/plane/authentication/views/space/magic.py)
- [apps/api/plane/authentication/views/space/password_management.py](apps/api/plane/authentication/views/space/password_management.py)
- [apps/api/plane/bgtasks/page_transaction_task.py](apps/api/plane/bgtasks/page_transaction_task.py)
- [apps/api/plane/db/management/commands/reset_password.py](apps/api/plane/db/management/commands/reset_password.py)
- [apps/api/plane/db/migrations/0123_remove_apitoken_is_service_and_allowed_rate_limit.py](apps/api/plane/db/migrations/0123_remove_apitoken_is_service_and_allowed_rate_limit.py)
- [apps/api/plane/db/models/api.py](apps/api/plane/db/models/api.py)
- [apps/api/plane/license/api/serializers/workspace.py](apps/api/plane/license/api/serializers/workspace.py)
- [apps/api/plane/license/api/views/admin.py](apps/api/plane/license/api/views/admin.py)
- [apps/api/plane/tests/contract/api/test_authentication.py](apps/api/plane/tests/contract/api/test_authentication.py)
- [apps/api/plane/tests/contract/app/test_api_token.py](apps/api/plane/tests/contract/app/test_api_token.py)
- [apps/api/plane/tests/contract/app/test_authentication.py](apps/api/plane/tests/contract/app/test_authentication.py)
- [apps/api/plane/tests/contract/app/test_creator_project_membership_app.py](apps/api/plane/tests/contract/app/test_creator_project_membership_app.py)
- [apps/api/plane/tests/contract/app/test_oauth_callback_state_app.py](apps/api/plane/tests/contract/app/test_oauth_callback_state_app.py)
- [apps/api/plane/tests/contract/app/test_password_strength_input_bound_app.py](apps/api/plane/tests/contract/app/test_password_strength_input_bound_app.py)
- [apps/api/plane/tests/contract/app/test_session_origin_check_app.py](apps/api/plane/tests/contract/app/test_session_origin_check_app.py)
- [apps/api/plane/tests/contract/app/test_user_email_change_app.py](apps/api/plane/tests/contract/app/test_user_email_change_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_invitation_update_app.py](apps/api/plane/tests/contract/app/test_workspace_invitation_update_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_update_admin_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_update_admin_scope_app.py)
- [apps/api/plane/tests/unit/middleware/test_api_authentication.py](apps/api/plane/tests/unit/middleware/test_api_authentication.py)
- [apps/api/plane/tests/unit/serializers/test_workspace.py](apps/api/plane/tests/unit/serializers/test_workspace.py)
- [apps/api/plane/tests/unit/utils/test_path_validator.py](apps/api/plane/tests/unit/utils/test_path_validator.py)
- [apps/api/plane/tests/unit/utils/test_zxcvbn_imports.py](apps/api/plane/tests/unit/utils/test_zxcvbn_imports.py)
- [apps/api/plane/tests/unit/views/test_session_origin_check.py](apps/api/plane/tests/unit/views/test_session_origin_check.py)
- [apps/api/plane/utils/content_validator.py](apps/api/plane/utils/content_validator.py)
- [apps/api/plane/utils/path_validator.py](apps/api/plane/utils/path_validator.py)
- [apps/api/plane/utils/permissions/base.py](apps/api/plane/utils/permissions/base.py)
- [apps/api/plane/utils/permissions/workspace.py](apps/api/plane/utils/permissions/workspace.py)

</details>



This page documents the authentication mechanics, API token management, permission classes, content validation systems, and core security protections (including SSRF mitigations, path traversal defenses, and open redirect prevention) implemented in the Plane backend.

---

## 1. Authentication Mechanisms and Adapters

Plane supports multiple authentication providers anchored by a common `Adapter` interface defined in `apps/api/plane/authentication/adapter/base.py` [apps/api/plane/authentication/adapter/base.py:33-45](). The supported methods include email/password credentials, magic links/codes (`MagicCodeProvider`), and OAuth2 integrations (Google, GitHub, GitLab, Gitea).

### Rate Limiting and Brute-Force Protection
Authentication endpoints are heavily protected against brute-force attacks via `AuthenticationThrottle`, which subclasses DRF's `SimpleRateThrottle` [apps/api/plane/authentication/rate_limit.py:26-35](). 
- Throttling keys are constructed per client IP (`self.get_ident(request)`).
- The default rate limit is configurable via the `AUTHENTICATION_RATE_LIMIT` environment variable (`10/minute`) [apps/api/plane/authentication/rate_limit.py:27-30]().
- For Django `View`-based redirect flows (such as form posts), the `throttle_auth_redirect` decorator applies the same budget check before any database operations occur [apps/api/plane/authentication/rate_limit.py:62-75]().

### Authentication Flow Architecture

```mermaid
graph TD
    Client["Client HttpRequest"] --> Throttle["AuthenticationThrottle"]
    Throttle -- "Exceeded" --> RateLimitExceeded["Response: RATE_LIMIT_EXCEEDED"]
    Throttle -- "Allowed" --> ProviderRouter["Provider Router"]
    
    ProviderRouter --> MagicCode["MagicCodeProvider /initiate()"]
    ProviderRouter --> EmailCreds["EmailProvider /authenticate()"]
    ProviderRouter --> OAuth["OAuthAdapter /authenticate()"]
    
    MagicCode --> TaskQueue["celery: magic_link.delay()"]
    EmailCreds --> SessionLogin["user_login(request, user)"]
    OAuth --> SessionLogin
```
*Sources: `apps/api/plane/authentication/adapter/base.py:33-60](), `apps/api/plane/authentication/rate_limit.py:26-95]()`

---

## 2. API Tokens and Personal Access Tokens

API access is managed via personal access tokens backed by the `APIToken` model and exposed through `APITokenSerializer` and `APITokenReadSerializer` [apps/api/plane/app/serializers/__init__.py:96-96](). 

- **Scope & Expiry**: Tokens are bound to a specific user, support optional expiration dates, and carry permission scopes defining allowed operations.
- **Authentication Middleware**: Incoming requests carrying API tokens are authenticated via `api_authentication.py`, which validates the token against the database cache, checks expiration, and populates `request.user`.

```mermaid
graph LR
    APIRequest["HTTP Request + Bearer Token"] --> AuthMiddleware["api_authentication.py"]
    AuthMiddleware --> TokenLookup["APIToken.objects.filter()"]
    TokenLookup -- "Valid & Active" --> AttachUser["request.user = token.user"]
    TokenLookup -- "Expired/Invalid" --> Reject["401 Unauthorized"]
```
*Sources: `apps/api/plane/api/middleware/api_authentication.py:1-1`*, `apps/api/plane/app/serializers/__init__.py:96-96]()

---

## 3. Permission Classes and Role-Based Access Control

Plane implements fine-grained authorization checks across workspaces, projects, and instance administration using Django REST Framework permission classes.

- **Workspace Permissions**: Classes such as `WorkSpaceAdminPermission` [apps/api/plane/app/views/workspace/invite.py:22-22]() evaluate the requesting user's membership and role level (`WorkspaceMember.role`) before granting access to resource endpoints.
- **Instance Administration**: `InstanceAdminPermission` [apps/api/plane/license/api/views/admin.py:26-26]() restricts administrative setup and instance-wide configurations to verified instance admins (`InstanceAdmin`).
- **Role Hierarchy**: Roles are represented as integer thresholds (e.g., Owner, Admin, Member, Guest). Operations such as member invitations enforce that a user cannot invite or assign a role higher than their own [apps/api/plane/app/views/workspace/invite.py:58-66]().

```mermaid
graph TD
    Endpoint["API Endpoint Request"] --> PermCheck["permission_classes = [WorkSpaceAdminPermission]"]
    PermCheck --> QueryMember["WorkspaceMember.objects.get(member=request.user)"]
    QueryMember --> RoleCheck{"member.role >= REQUIRED_ROLE?"}
    RoleCheck -- "Yes" --> Allow["Grant Access"]
    RoleCheck -- "No" --> Deny["403 Forbidden"]
```
*Sources: `apps/api/plane/app/views/workspace/invite.py:36-50](), `apps/api/plane/license/api/views/admin.py:46-48]()`

---

## 4. Content Validation and Sanitization

To prevent XSS, injection attacks, and resource exhaustion, user-submitted HTML and binary payloads undergo strict sanitization.

### HTML Sanitization (`validate_html_content`)
HTML content (such as rich text documents and comments) is sanitized using the `nh3` library [apps/api/plane/utils/content_validator.py:7-7]() within `validate_html_content()` [apps/api/plane/utils/content_validator.py:211-223]().
- **Custom Tags**: Editor-specific nodes like `mention-component`, `image-component`, `label`, and `input` are merged with `nh3.ALLOWED_TAGS` into `ALLOWED_TAGS` [apps/api/plane/utils/content_validator.py:71-79]().
- **Attribute Scoping**: Global attributes (like `class`, `id`, `style`) and element-specific attributes (`data-*`, `href`, `src`) are whitelisted [apps/api/plane/utils/content_validator.py:82-157]().
- **Size Caps**: Payloads exceeding `MAX_SIZE` (10MB) are rejected to prevent denial of service [apps/api/plane/utils/content_validator.py:15-16]().

### Binary Data Validation (`validate_binary_data`)
Binary uploads and base64-encoded strings are validated via `validate_binary_data()` [apps/api/plane/utils/content_validator.py:29-39]() to verify file structure length, decode base64 strings safely [apps/api/plane/utils/content_validator.py:44-50](), and inspect initial byte signatures for suspicious text patterns (e.g., `<script`, `javascript:`, `<html`) [apps/api/plane/utils/content_validator.py:19-26]() before persistence.

```mermaid
graph TD
    Input["Raw HTML / Binary Payload"] --> SizeCheck{"Size <= 10MB?"}
    SizeCheck -- "No" --> RejectSize["ValidationError: Exceeds 10MB limit"]
    SizeCheck -- "Yes" --> Sanitizer["nh3.clean() / Binary Signature Inspection"]
    Sanitizer --> Diff["_compute_html_sanitization_diff()"]
    Diff --> Output["Clean Output / Validated Stream"]
```
*Sources: `apps/api/plane/utils/content_validator.py:15-68](), `apps/api/plane/utils/content_validator.py:211-223]()`

---

## 5. Security Protections (SSRF, Path Traversal, Open Redirects)

Plane incorporates specialized defense utilities to mitigate server-side request forgery (SSRF), path traversal, and open redirection vulnerabilities.

### SSRF Defense in Avatar Downloads
When users authenticate via OAuth, avatar images are fetched and stored locally. To prevent SSRF attacks via malicious OAuth profile URLs (which could target internal network services), downloads are executed using `pinned_fetch_following_redirects()` [apps/api/plane/authentication/adapter/base.py:14-15]() inside `download_and_upload_avatar()` [apps/api/plane/authentication/adapter/base.py:136-158](). This mechanism:
- Pins connections to validated target IP addresses (defeating DNS rebinding) [apps/api/plane/authentication/adapter/base.py:146-150]().
- Re-validates destination hosts across every redirect hop [apps/api/plane/authentication/adapter/base.py:150-152]().
- Enforces incremental streaming (`stream=True`) and size limits to bound memory consumption [apps/api/plane/authentication/adapter/base.py:153-165]().

### Path Traversal and Filename Sanitization
User-supplied filenames used in storage keys are scrubbed via `sanitize_filename()` in `apps/api/plane/utils/path_validator.py` [apps/api/plane/utils/path_validator.py:14-23](). The function strips ASCII control characters, normalizes Windows backslashes, extracts basenames using `os.path.basename`, and strips traversal sequences (`..`) and leading dots [apps/api/plane/utils/path_validator.py:27-44]().

### Open Redirect Prevention
Redirection targets are validated using `validate_next_path()` and `get_safe_redirect_url()` [apps/api/plane/utils/path_validator.py:105-197]().
- Strips null bytes, tabs, and carriage returns that browsers might interpret [apps/api/plane/utils/path_validator.py:117-123]().
- Rejects authority-relative paths (`//`, `///`) [apps/api/plane/utils/path_validator.py:135-144]().
- Checks resolved hosts against allowed base URLs configured in instance settings via `url_has_allowed_host_and_scheme` [apps/api/plane/utils/path_validator.py:197-197]().

```mermaid
graph TD
    RedirectInput["Redirect Target / URL"] --> ValidateNext["validate_next_path()"]
    ValidateNext --> StripChars["Strip Control Chars / Tabs / CR / LF"]
    StripChars --> CheckScheme["Reject Absolute URLs & // Prefixes"]
    CheckScheme --> HostCheck["url_has_allowed_host_and_scheme()"]
    HostCheck -- "Allowed" --> SafeRedirect["HttpResponseRedirect(url)"]
    HostCheck -- "Disallowed" --> Fallback["Fallback to Base Host"]
```
*Sources: `apps/api/plane/utils/path_validator.py:105-197](), `apps/api/plane/authentication/adapter/base.py:136-181]()`

---

# Page: Background Tasks and Workers

# Background Tasks and Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/plane/app/serializers/webhook.py](apps/api/plane/app/serializers/webhook.py)
- [apps/api/plane/app/views/webhook/base.py](apps/api/plane/app/views/webhook/base.py)
- [apps/api/plane/bgtasks/cleanup_task.py](apps/api/plane/bgtasks/cleanup_task.py)
- [apps/api/plane/bgtasks/copy_s3_object.py](apps/api/plane/bgtasks/copy_s3_object.py)
- [apps/api/plane/bgtasks/email_notification_task.py](apps/api/plane/bgtasks/email_notification_task.py)
- [apps/api/plane/bgtasks/export_task.py](apps/api/plane/bgtasks/export_task.py)
- [apps/api/plane/bgtasks/forgot_password_task.py](apps/api/plane/bgtasks/forgot_password_task.py)
- [apps/api/plane/bgtasks/issue_description_version_sync.py](apps/api/plane/bgtasks/issue_description_version_sync.py)
- [apps/api/plane/bgtasks/issue_description_version_task.py](apps/api/plane/bgtasks/issue_description_version_task.py)
- [apps/api/plane/bgtasks/logger_task.py](apps/api/plane/bgtasks/logger_task.py)
- [apps/api/plane/bgtasks/magic_link_code_task.py](apps/api/plane/bgtasks/magic_link_code_task.py)
- [apps/api/plane/bgtasks/project_add_user_email_task.py](apps/api/plane/bgtasks/project_add_user_email_task.py)
- [apps/api/plane/bgtasks/user_activation_email_task.py](apps/api/plane/bgtasks/user_activation_email_task.py)
- [apps/api/plane/bgtasks/user_deactivation_email_task.py](apps/api/plane/bgtasks/user_deactivation_email_task.py)
- [apps/api/plane/bgtasks/user_email_update_task.py](apps/api/plane/bgtasks/user_email_update_task.py)
- [apps/api/plane/bgtasks/webhook_task.py](apps/api/plane/bgtasks/webhook_task.py)
- [apps/api/plane/bgtasks/work_item_link_task.py](apps/api/plane/bgtasks/work_item_link_task.py)
- [apps/api/plane/bgtasks/workspace_invitation_task.py](apps/api/plane/bgtasks/workspace_invitation_task.py)
- [apps/api/plane/db/management/commands/test_email.py](apps/api/plane/db/management/commands/test_email.py)
- [apps/api/plane/middleware/logger.py](apps/api/plane/middleware/logger.py)
- [apps/api/plane/middleware/request_body_size.py](apps/api/plane/middleware/request_body_size.py)
- [apps/api/plane/settings/local.py](apps/api/plane/settings/local.py)
- [apps/api/plane/settings/production.py](apps/api/plane/settings/production.py)
- [apps/api/plane/tests/README.md](apps/api/plane/tests/README.md)
- [apps/api/plane/tests/contract/app/test_webhook_secret_key_scope_app.py](apps/api/plane/tests/contract/app/test_webhook_secret_key_scope_app.py)
- [apps/api/plane/tests/unit/bg_tasks/test_copy_s3_objects.py](apps/api/plane/tests/unit/bg_tasks/test_copy_s3_objects.py)
- [apps/api/plane/tests/unit/bg_tasks/test_export_task_guest_scope.py](apps/api/plane/tests/unit/bg_tasks/test_export_task_guest_scope.py)
- [apps/api/plane/tests/unit/bg_tasks/test_ssrf_advisories.py](apps/api/plane/tests/unit/bg_tasks/test_ssrf_advisories.py)
- [apps/api/plane/tests/unit/bg_tasks/test_url_security.py](apps/api/plane/tests/unit/bg_tasks/test_url_security.py)
- [apps/api/plane/tests/unit/bg_tasks/test_work_item_link_task.py](apps/api/plane/tests/unit/bg_tasks/test_work_item_link_task.py)
- [apps/api/plane/tests/unit/utils/test_csv_export_sanitization.py](apps/api/plane/tests/unit/utils/test_csv_export_sanitization.py)
- [apps/api/plane/tests/unit/utils/test_email.py](apps/api/plane/tests/unit/utils/test_email.py)
- [apps/api/plane/tests/unit/utils/test_url.py](apps/api/plane/tests/unit/utils/test_url.py)
- [apps/api/plane/tests/unit/utils/test_xlsx_export_sanitization.py](apps/api/plane/tests/unit/utils/test_xlsx_export_sanitization.py)
- [apps/api/plane/utils/csv_utils.py](apps/api/plane/utils/csv_utils.py)
- [apps/api/plane/utils/email.py](apps/api/plane/utils/email.py)
- [apps/api/plane/utils/exception_logger.py](apps/api/plane/utils/exception_logger.py)
- [apps/api/plane/utils/exporters/formatters.py](apps/api/plane/utils/exporters/formatters.py)
- [apps/api/plane/utils/ip_address.py](apps/api/plane/utils/ip_address.py)
- [apps/api/plane/utils/porters/__init__.py](apps/api/plane/utils/porters/__init__.py)
- [apps/api/plane/utils/porters/exporter.py](apps/api/plane/utils/porters/exporter.py)
- [apps/api/plane/utils/porters/formatters.py](apps/api/plane/utils/porters/formatters.py)
- [apps/api/plane/utils/porters/serializers/__init__.py](apps/api/plane/utils/porters/serializers/__init__.py)
- [apps/api/plane/utils/porters/serializers/issue.py](apps/api/plane/utils/porters/serializers/issue.py)
- [apps/api/plane/utils/url.py](apps/api/plane/utils/url.py)
- [apps/api/plane/utils/url_security.py](apps/api/plane/utils/url_security.py)
- [apps/web/app/(all)/workspace-invitations/page.tsx](apps/web/app/(all)/workspace-invitations/page.tsx)

</details>



## Purpose and Scope

This page covers Plane's background task processing system, implemented via Celery and orchestrated through message brokers. It details asynchronous task execution, webhook delivery and SSRF protections, email notification pipelines, data export jobs, retention cleanup processes, and worker configurations.

Sources: [apps/api/plane/bgtasks/webhook_task.py:15-16](), [apps/api/plane/bgtasks/cleanup_task.py:17-18]()

---

## Background Task Architecture Overview

Plane uses Celery for asynchronous background processing, utilizing RabbitMQ or Redis as the message broker. The worker ecosystem is divided into standard execution workers and Celery Beat schedulers, both sharing the core Django settings and runtime environment.

**Container Architecture Diagram:**

```mermaid
graph TB
    subgraph "ApplicationContainers"
        api["api\ncontainer: api\ncmd: docker-entrypoint-api.sh"]
        worker["worker\ncontainer: bgworker\ncmd: docker-entrypoint-worker.sh"]
        beat["beat-worker\ncontainer: beatworker\ncmd: docker-entrypoint-beat.sh"]
    end

    subgraph "Infrastructure"
        planemq["Broker\n(RabbitMQ/Redis)"]
        planedb["Database\n(PostgreSQL)"]
    end

    subgraph "External"
        webhooks["Webhook\nEndpoints"]
        email["Email\nServices"]
    end

    api -->|"task.delay()"| planemq
    planemq -->|"distribute tasks"| worker
    beat -->|"scheduled tasks"| planemq

    worker --> planedb
    worker -->|"deliver\nsave_webhook_log"| webhooks
    worker -->|"send email"| email
    api --> planedb
```

Sources: [apps/api/plane/settings/local.py:68-68](), [apps/api/plane/bgtasks/webhook_task.py:93-123]()

---

## Celery Worker System

### Service Configuration & Modules

Tasks are registered using the `@shared_task` decorator across multiple specialized modules inside the `plane.bgtasks` package.

| Task Category | Implementation File | Key Functions / Classes |
|--------------|---------------------|------------------------|
| **Webhooks** | `apps/api/plane/bgtasks/webhook_task.py` | `save_webhook_log()`, `get_model_data()`, `send_webhook_deactivation_email()` [apps/api/plane/bgtasks/webhook_task.py:93-172]() |
| **Link Crawling & SSRF** | `apps/api/plane/bgtasks/work_item_link_task.py` | `validate_url_ip()`, `safe_get()`, `crawl_work_item_link_title_and_favicon()` [apps/api/plane/bgtasks/work_item_link_task.py:29-105]() |
| **Data Export** | `apps/api/plane/bgtasks/export_task.py` | `issue_export_task()`, `upload_to_s3()`, `create_zip_file()` [apps/api/plane/bgtasks/export_task.py:29-143]() |
| **Cleanup Jobs** | `apps/api/plane/bgtasks/cleanup_task.py` | `process_cleanup_task()`, `delete_api_logs()`, `delete_webhook_logs()` [apps/api/plane/bgtasks/cleanup_task.py:34-168]() |

Sources: [apps/api/plane/bgtasks/webhook_task.py:15-16](), [apps/api/plane/bgtasks/work_item_link_task.py:10-21](), [apps/api/plane/bgtasks/export_task.py:14-16](), [apps/api/plane/bgtasks/cleanup_task.py:17-18]()

---

## Task Processing Flow & Code Entity Mapping

### Webhook Dispatch and Logging Flow
This diagram bridges the natural language concept of "Dispatching a Webhook" to the concrete Python code entities handling serialization, HTTP delivery, and database auditing.

```mermaid
sequenceDiagram
    participant API as "WebhookEndpoint (apps/api/plane/app/views/webhook/base.py)"
    participant Task as "webhook_task (apps/api/plane/bgtasks/webhook_task.py)"
    participant Mapper as "SERIALIZER_MAPPER (webhook_task.py:58)"
    participant DB as "WebhookLog (plane.db.models)"

    API->>Task: Enqueue webhook dispatch payload
    activate Task
    Task->>Mapper: get_model_data(event, event_id)
    Mapper-->>Task: Return serialized payload
    Task->>Task: Sign payload with HMAC secret_key
    Task->>Task: Perform HTTP POST to webhook target URL
    Task->>DB: save_webhook_log(webhook, request_headers, response_status, ...)
    deactivate Task
```

Sources: [apps/api/plane/app/views/webhook/base.py:20-39](), [apps/api/plane/bgtasks/webhook_task.py:58-123]()

### Cleanup Task Execution Flow
This diagram maps periodic database cleanup routines to their respective implementation functions in `cleanup_task.py`.

```mermaid
graph TD
    Beat["Celery Beat Schedule"] -->|"triggers"| TaskDelete["delete_api_logs() / delete_webhook_logs()"]
    TaskDelete --> Process["process_cleanup_task(queryset_func, model, task_name)"]
    Process --> Query["get_api_logs_queryset() / get_webhook_logs_queryset()"]
    Query --> Iterate["Iterate primary keys in chunks (BATCH_SIZE = 500)"]
    Iterate --> Flush["flush() -> model.all_objects.filter(id__in=ids).delete()"]
    Flush --> Log["Log total records deleted & batches processed"]
```

Sources: [apps/api/plane/bgtasks/cleanup_task.py:34-82](), [apps/api/plane/bgtasks/cleanup_task.py:85-158]()

---

## Webhooks, Security, and SSRF Protections

Plane implements rigid safeguards for background tasks that perform outbound network requests (such as webhook deliveries and work item link crawling) to prevent Server-Side Request Forgery (SSRF) and DNS rebinding attacks.

1. **Schema & Domain Validation**: Webhook URLs are constrained by `validate_schema` and `validate_domain` validators on `WebhookSerializer` [apps/api/plane/app/serializers/webhook.py:25-25]() and checked against `WEBHOOK_ALLOWED_IPS` and `WEBHOOK_DISALLOWED_DOMAINS` [apps/api/plane/app/serializers/webhook.py:32-49]().
2. **IP Pre-filtering**: Before establishing any connection, `validate_url_ip()` resolves hostnames via `socket.getaddrinfo()` and evaluates every resolved IP address against blocked internal/private ranges using `is_blocked_ip()` [apps/api/plane/bgtasks/work_item_link_task.py:29-69]().
3. **Pinned Fetching**: The `safe_get()` and `pinned_fetch_following_redirects()` utilities ensure that every redirect hop re-validates target IPs to prevent TOCTOU DNS rebinding exploits [apps/api/plane/bgtasks/work_item_link_task.py:74-102]().
4. **Secret Key Isolation**: `WebhookSerializer` strips `secret_key` from normal API representations (`retrieve`, `list`, `patch`), revealing it exclusively upon initial creation or explicit regeneration via `WebhookSecretRegenerateEndpoint` [apps/api/plane/app/serializers/webhook.py:57-79](), [apps/api/plane/app/views/webhook/base.py:114-122]().

Sources: [apps/api/plane/app/serializers/webhook.py:24-96](), [apps/api/plane/bgtasks/work_item_link_task.py:29-102](), [apps/api/plane/app/views/webhook/base.py:114-122]()

---

## Data Exports and Cleanup Jobs

### Data Export Processing
Issue exports are handled asynchronously through `issue_export_task`. 
- Evaluates user project membership rules and guest visibility settings [apps/api/plane/bgtasks/export_task.py:148-161]().
- Packages serialized workspace issues into an in-memory ZIP archive using `create_zip_file()` [apps/api/plane/bgtasks/export_task.py:29-39]().
- Uploads results to S3 or MinIO backends and assigns a secure 7-day presigned download URL to `ExporterHistory` [apps/api/plane/bgtasks/export_task.py:43-126]().

### Retention Cleanup
The `cleanup_task.py` module manages database hygiene by deleting expired audit logs and version histories past retention windows:
- **API Activity Logs**: Controlled by `API_ACTIVITY_LOG_RETENTION_DAYS` [apps/api/plane/bgtasks/cleanup_task.py:85-93]().
- **Email Notification Logs**: Controlled by `EMAIL_LOG_RETENTION_DAYS` [apps/api/plane/bgtasks/cleanup_task.py:96-104]().
- **Webhook Logs**: Controlled by `WEBHOOK_LOG_RETENTION_DAYS` [apps/api/plane/bgtasks/cleanup_task.py:149-158]().
- **Version History**: Restricts `PageVersion` and `IssueDescriptionVersion` to a maximum of 20 revisions per entity using window functions (`RowNumber`) [apps/api/plane/bgtasks/cleanup_task.py:107-146]().

Sources: [apps/api/plane/bgtasks/export_task.py:29-143](), [apps/api/plane/bgtasks/cleanup_task.py:34-158]()

---

# Page: File Assets and Object Storage

# File Assets and Object Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/api/plane/api/views/asset.py](apps/api/plane/api/views/asset.py)
- [apps/api/plane/app/views/asset/base.py](apps/api/plane/app/views/asset/base.py)
- [apps/api/plane/app/views/asset/v2.py](apps/api/plane/app/views/asset/v2.py)
- [apps/api/plane/db/models/asset.py](apps/api/plane/db/models/asset.py)
- [apps/api/plane/settings/storage.py](apps/api/plane/settings/storage.py)
- [apps/api/plane/space/views/asset.py](apps/api/plane/space/views/asset.py)
- [apps/api/plane/tests/contract/api/test_generic_asset.py](apps/api/plane/tests/contract/api/test_generic_asset.py)
- [apps/api/plane/tests/contract/api/test_generic_asset_project_scope.py](apps/api/plane/tests/contract/api/test_generic_asset_project_scope.py)
- [apps/api/plane/tests/contract/app/test_asset_role_scope_app.py](apps/api/plane/tests/contract/app/test_asset_role_scope_app.py)
- [apps/api/plane/tests/contract/app/test_space_asset_comment_scope_app.py](apps/api/plane/tests/contract/app/test_space_asset_comment_scope_app.py)
- [apps/api/plane/tests/contract/app/test_space_asset_mutation_scope_app.py](apps/api/plane/tests/contract/app/test_space_asset_mutation_scope_app.py)
- [apps/api/plane/tests/contract/app/test_static_asset_disposition_app.py](apps/api/plane/tests/contract/app/test_static_asset_disposition_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_asset_routes_project_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_asset_routes_project_scope_app.py)
- [apps/api/plane/tests/unit/settings/__init__.py](apps/api/plane/tests/unit/settings/__init__.py)
- [apps/api/plane/tests/unit/settings/test_storage.py](apps/api/plane/tests/unit/settings/test_storage.py)
- [apps/space/helpers/file.helper.ts](apps/space/helpers/file.helper.ts)
- [packages/constants/src/file.ts](packages/constants/src/file.ts)
- [packages/constants/src/metadata.ts](packages/constants/src/metadata.ts)
- [packages/services/src/file/helper.ts](packages/services/src/file/helper.ts)
- [packages/services/src/file/index.ts](packages/services/src/file/index.ts)
- [packages/services/src/file/sites-file.service.ts](packages/services/src/file/sites-file.service.ts)
- [packages/utils/src/file.ts](packages/utils/src/file.ts)

</details>



## Purpose and Scope
This page documents the architecture, data models, storage backend integration, upload/download flows, and security scoping for file assets and object storage within Plane (`makeplane/plane`). Plane implements a direct-to-storage presigned upload architecture using Amazon S3 or MinIO, paired with the Django `FileAsset` model to track metadata, entity associations, and fine-grained access control permissions.

Sources: 
- `[apps/api/plane/db/models/asset.py:32-124]()`
- `[apps/api/plane/settings/storage.py:22-152]()`

---

## 1. The `FileAsset` Data Model & Entity Contexts

The core data structure representing any file in Plane is the `FileAsset` model defined in `apps/api/plane/db/models/asset.py`. It decouples physical object keys from database references and supports multiple domain contexts.

### Model Attributes and Relationships
* `attributes`: A JSON field storing metadata such as the original filename, mime type, and file size `[apps/api/plane/db/models/asset.py:49]()`.
* `asset`: A Django `FileField` holding the relative object path in storage, generated via `get_upload_path` `[apps/api/plane/db/models/asset.py:20-25]()`, with a maximum length of 800 characters `[apps/api/plane/db/models/asset.py:50]()`.
* Foreign Keys: Optional links to `User`, `Workspace`, `DraftIssue`, `Project`, `Issue`, `IssueComment`, and `Page` `[apps/api/plane/db/models/asset.py:51-57]()`.
* `entity_type`: A string field categorizing the asset's usage context `[apps/api/plane/db/models/asset.py:58]()`.
* `is_uploaded`: Boolean flag indicating whether the direct-to-storage upload has been successfully completed and verified `[apps/api/plane/db/models/asset.py:65]()`.
* `storage_metadata`: Cached object metadata retrieved from S3/MinIO `[apps/api/plane/db/models/asset.py:66]()`.

### Entity Context Choices (`EntityTypeContext`)
`FileAsset` defines strict entity contexts to dictate route generation and permission policies `[apps/api/plane/db/models/asset.py:37-48]()`:
* `ISSUE_ATTACHMENT`: Files attached directly to work items.
* `ISSUE_DESCRIPTION`, `COMMENT_DESCRIPTION`, `PAGE_DESCRIPTION`: Embedded media within rich text documents.
* `USER_AVATAR`, `USER_COVER`: User profile assets.
* `WORKSPACE_LOGO`, `PROJECT_COVER`: Workspace and project branding.
* `DRAFT_ISSUE_ATTACHMENT`, `DRAFT_ISSUE_DESCRIPTION`: Pre-creation draft assets.

```mermaid
graph TD
    subgraph "Code Entity Space: FileAsset Model"
    FA["FileAsset (apps/api/plane/db/models/asset.py)"] --> ET["EntityTypeContext"]
    FA --> U["user / workspace / project / issue / comment / page"]
    FA --> S["asset (FileField) & storage_metadata"]
    ET --> IA["ISSUE_ATTACHMENT"]
    ET --> ID["ISSUE_DESCRIPTION"]
    ET --> UA["USER_AVATAR"]
    ET --> WL["WORKSPACE_LOGO"]
    end
```
Sources: `[apps/api/plane/db/models/asset.py:20-124]()`

---

## 2. S3 & MinIO Storage Backend Architecture

Plane wraps boto3 inside `S3Storage` (inheriting from `S3Boto3Storage`) to handle presigned URLs, content disposition restrictions, and environment switching between AWS S3 and self-hosted MinIO instances `[apps/api/plane/settings/storage.py:22-66]()`.

### Initialization and Storage Drivers
The constructor reads environment configurations including `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_S3_BUCKET_NAME`, `AWS_REGION`, and `AWS_S3_ENDPOINT_URL` (or `MINIO_ENDPOINT_URL`) `[apps/api/plane/settings/storage.py:30-40]()`. 

If `USE_MINIO=1`, it dynamically adjusts the endpoint protocol and URL based on request schemes or MinIO SSL settings using signature version `s3v4` `[apps/api/plane/settings/storage.py:42-66]()`.

### Presigned Uploads (`generate_presigned_post`)
To avoid routing large file binaries through the Django application server, clients receive a presigned POST payload containing form fields and security conditions `[apps/api/plane/settings/storage.py:68-102]()`:
* Enforces `Content-Type` matching.
* Applies a `content-length-range` condition from `1` byte up to `file_size` (bounded by `settings.FILE_SIZE_LIMIT`) `[apps/api/plane/settings/storage.py:74-78]()`.
* Restricts the object `key` prefix to prevent directory traversal or bucket pollution `[apps/api/plane/settings/storage.py:80-85]()`.

### Presigned Downloads and MIME Safety (`generate_presigned_url`)
When generating download URLs, `generate_presigned_url()` validates the asset's MIME type against `settings.INLINE_SAFE_MIME_TYPES` `[apps/api/plane/settings/storage.py:114-138]()`:
* If `disposition="inline"` and the content type is safe (e.g., standard images), `ResponseContentType` is explicitly pinned to prevent stored XSS via executable file types like SVG or HTML `[apps/api/plane/settings/storage.py:134-136]()`.
* Otherwise, disposition falls back to `attachment` with a URL-encoded UTF-8 filename `[apps/api/plane/settings/storage.py:137-138]()`.

```mermaid
graph TD
    subgraph "Code Entity Space: S3Storage Backend"
    Init["S3Storage.__init__ (apps/api/plane/settings/storage.py:28)"] --> Client["boto3.client('s3', signature_version='s3v4')"]
    Client --> EnvCheck{{"USE_MINIO == 1"}}
    EnvCheck -->|Yes| MinioURL["Configure MinIO Endpoint URL & Protocol"]
    EnvCheck -->|No| S3URL["Configure AWS S3 Endpoint & Region"]
    
    Upload["generate_presigned_post (apps/api/plane/settings/storage.py:68)"] --> Conditions["Set Content-Type & content-length-range"]
    Download["generate_presigned_url (apps/api/plane/settings/storage.py:114)"] --> SafeCheck{{"INLINE_SAFE_MIME_TYPES check"}}
    SafeCheck -->|Allowed| Inline["Set ResponseContentType = content_type"]
    SafeCheck -->|Not Allowed| Attach["Force disposition = attachment"]
    end
```
Sources: `[apps/api/plane/settings/storage.py:22-152]()`

---

## 3. Presigned Upload & Download Flows

The upload lifecycle separates database record initialization from binary object transfer.

### Upload Lifecycle Data Flow
1. **Request Presigned URL**: The client sends metadata (`name`, `type`, `size`, `entity_type`) to an asset endpoint (e.g., `UserAssetEndpoint` or `EntityAssetEndpoint`) `[apps/api/plane/api/views/asset.py:112-176]()`, `[apps/api/plane/space/views/asset.py:87-175]()`.
2. **Validation & Record Creation**: The backend clamps the file size to `settings.FILE_SIZE_LIMIT`, validates allowed MIME types, creates an uncommitted `FileAsset` row with `is_uploaded=False`, and calls `storage.generate_presigned_post()` `[apps/api/plane/api/views/asset.py:124-167]()`.
3. **Direct S3 Upload**: The client performs a `POST` request directly to the presigned S3/MinIO URL with the binary payload.
4. **Confirmation**: The client invokes an update endpoint (e.g., PATCH) to mark `is_uploaded=True` or trigger background metadata indexing `[apps/api/plane/api/views/asset.py:178-190]()`.

```mermaid
sequenceDiagram
    autonumber
    actor Client as "Client Application"
    participant View as "UserAssetEndpoint / EntityAssetEndpoint (apps/api/plane/api/views/asset.py)"
    participant DB as "FileAsset Model (apps/api/plane/db/models/asset.py)"
    participant Storage as "S3Storage (apps/api/plane/settings/storage.py)"
    participant S3 as "S3 / MinIO Object Storage"

    Client->>View: POST /api/v1/assets/ (name, type, size, entity_type)
    View->>View: Validate size & mime type (FILE_SIZE_LIMIT)
    View->>DB: FileAsset.objects.create(is_uploaded=False)
    View->>Storage: generate_presigned_post(object_name, file_type, file_size)
    Storage->>S3: Request presigned post policy & credentials
    S3-->>Storage: Return upload URL & form fields
    Storage-->>View: Return upload_data & asset_id
    View-->>Client: HTTP 200 OK (upload_data, asset_id)
    
    Client->>S3: Direct POST binary upload (multipart/form-data)
    S3-->>Client: HTTP 204 No Content
    
    Client->>View: PATCH /api/v1/assets/{asset_id}/ (is_uploaded=True)
    View->>DB: Update is_uploaded = True
    DB-->>Client: HTTP 204 No Content
```
Sources: 
- `[apps/api/plane/api/views/asset.py:112-190]()`
- `[apps/api/plane/settings/storage.py:68-102]()`
- `[apps/api/plane/db/models/asset.py:32-67]()`

---

## 4. Access Scoping, Permissions, and Security

To prevent Insecure Direct Object Reference (IDOR) vulnerabilities and unauthorized cross-workspace access, Plane enforces rigorous permission rules on asset modification and retrieval.

### Asset Modification Rules (`can_modify_asset`)
Workspace logos, project covers, issue attachments, and general assets enforce role-based ownership checks via `can_modify_asset()` in `apps/api/plane/app/views/asset/v2.py`:
* `WORKSPACE_LOGO`: Requires workspace admin role `[apps/api/plane/app/views/asset/v2.py:45-46]()`.
* `PROJECT_COVER`: Requires project admin role `[apps/api/plane/app/views/asset/v2.py:60-61]()`.
* `ISSUE_ATTACHMENT`: Allowed if the user is a project admin or the original uploader (provided the uploader remains an active project member) `[apps/api/plane/app/views/asset/v2.py:65-66]()`.
* General Assets: Accessible to workspace members, admins, or asset creators `[apps/api/plane/app/views/asset/v2.py:67]()`.

### Project-Level Accessibility (`is_project_accessible_to`)
For assets bound to a project, `FileAsset.is_project_accessible_to(user)` verifies that the requesting user holds an active membership within both the asset's workspace and project `[apps/api/plane/db/models/asset.py:106-124]()`.

### Cross-Workspace IDOR Prevention
Contract tests such as `TestGenericAssetCrossWorkspaceIDOR` in `apps/api/plane/tests/contract/api/test_generic_asset.py` explicitly validate that Personal Access Token (PAT) holders attempting to read, upload, or modify assets across workspaces they do not belong to receive HTTP `403 Forbidden` responses rather than presigned URLs or data mutations `[apps/api/plane/tests/contract/api/test_generic_asset.py:75-145]()`.

```mermaid
graph TD
    subgraph "Code Entity Space: Access Scoping & Security"
    Req["Incoming Asset Request"] --> PermCheck{{"Permission Check"}}
    PermCheck -->|Workspace Scope| WRole["WorkspaceMember.objects.filter(is_active=True)"]
    PermCheck -->|Project Scope| PRole["ProjectMember.objects.filter(is_active=True)"]
    
    WRole --> CanMod["can_modify_asset (apps/api/plane/app/views/asset/v2.py:31)"]
    PRole --> ProjAccess["is_project_accessible_to (apps/api/plane/db/models/asset.py:106)"]
    
    CanMod -->|Pass| Allow["Execute View Logic"]
    CanMod -->|Fail| Forbidden["HTTP 403 Forbidden / 404 Not Found"]
    ProjAccess -->|Fail| Forbidden
    end
```
Sources: 
- `[apps/api/plane/app/views/asset/v2.py:31-68]()`
- `[apps/api/plane/db/models/asset.py:106-124]()`
- `[apps/api/plane/tests/contract/api/test_generic_asset.py:75-145]()`

---

# Page: Backend Testing

# Backend Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)
- [apps/api/plane/api/serializers/base.py](apps/api/plane/api/serializers/base.py)
- [apps/api/plane/api/serializers/state.py](apps/api/plane/api/serializers/state.py)
- [apps/api/plane/api/views/state.py](apps/api/plane/api/views/state.py)
- [apps/api/plane/app/serializers/base.py](apps/api/plane/app/serializers/base.py)
- [apps/api/plane/app/serializers/state.py](apps/api/plane/app/serializers/state.py)
- [apps/api/plane/app/views/state/base.py](apps/api/plane/app/views/state/base.py)
- [apps/api/plane/tests/contract/api/conftest.py](apps/api/plane/tests/contract/api/conftest.py)
- [apps/api/plane/tests/contract/api/test_issues.py](apps/api/plane/tests/contract/api/test_issues.py)
- [apps/api/plane/tests/contract/api/test_projects.py](apps/api/plane/tests/contract/api/test_projects.py)
- [apps/api/plane/tests/contract/api/test_state_admin_scope.py](apps/api/plane/tests/contract/api/test_state_admin_scope.py)
- [apps/api/plane/tests/contract/app/test_state_admin_scope_app.py](apps/api/plane/tests/contract/app/test_state_admin_scope_app.py)
- [apps/api/plane/tests/factories.py](apps/api/plane/tests/factories.py)
- [apps/api/plane/tests/unit/serializers/test_expand.py](apps/api/plane/tests/unit/serializers/test_expand.py)
- [apps/api/plane/tests/unit/utils/test_order_by_sanitize.py](apps/api/plane/tests/unit/utils/test_order_by_sanitize.py)
- [apps/api/plane/utils/openapi/parameters.py](apps/api/plane/utils/openapi/parameters.py)
- [apps/api/tests/RUNNING_TESTS.md](apps/api/tests/RUNNING_TESTS.md)
- [docker-compose-local.yml](docker-compose-local.yml)
- [docker-compose-test.yml](docker-compose-test.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the backend testing infrastructure for Plane (`apps/api`). It details the pytest-based test layout, contract and unit testing patterns, fixture and factory management, and the containerized test harness orchestrated via Docker Compose.

Sources: `apps/api/tests/RUNNING_TESTS.md:1-10` [], `docker-compose-test.yml:1-25` []

---

## Dockerized Test Harness and Execution Environment

The Django and pytest test suite runs within an isolated, containerized stack defined in `docker-compose-test.yml`. This architecture guarantees a clean slate for every test session by utilizing `tmpfs` mounts for database and storage volumes, eliminating host-state leakage.

```mermaid
graph TD
    subgraph "DockerComposeTestEnvironment"
        CT["api-tests<br/>apps/api/Dockerfile.dev"]
        DB["test-db<br/>postgres:15.7-alpine"]
        RD["test-redis<br/>valkey/valkey:7.2.11-alpine"]
        MQ["test-mq<br/>rabbitmq:3.13.6-management-alpine"]
        MN["test-minio<br/>docker.io/pgsty/silo"]
    end
    CT -->|depends_on service_healthy| DB
    CT -->|depends_on service_healthy| RD
    CT -->|depends_on service_healthy| MQ
    CT -->|depends_on service_healthy| MN
```
*Figure 1: Test container architecture and health check dependency tree.*

Sources: `apps/api/tests/RUNNING_TESTS.md:64-74` [], `docker-compose-test.yml:25-133` []

### Service Components and Configuration

The test harness spins up five distinct services configured for ephemeral test runs:

| Service Name | Base Image / Build Context | Purpose and Storage Backend |
| :--- | :--- | :--- |
| `test-db` | `postgres:15.7-alpine` [docker-compose-test.yml:27]() | Relational database; data persisted on `tmpfs` at `/var/lib/postgresql/data` [docker-compose-test.yml:36-37]() |
| `test-redis` | `valkey/valkey:7.2.11-alpine` [docker-compose-test.yml:45]() | Cache and Celery message broker; storage on `tmpfs` at `/data` [docker-compose-test.yml:48-49]() |
| `test-mq` | `rabbitmq:3.13.6-management-alpine` [docker-compose-test.yml:57]() | Task queue backend; storage on `tmpfs` at `/var/lib/rabbitmq` [docker-compose-test.yml:66-67]() |
| `test-minio` | `docker.io/pgsty/silo:RELEASE.2026-09-16T00-00-00Z` [docker-compose-test.yml:75]() | S3-compatible object storage for file assets; storage on `tmpfs` at `/export` [docker-compose-test.yml:92-93]() |
| `api-tests` | `apps/api/Dockerfile.dev` [docker-compose-test.yml:101-103]() | Test runner executing `pytest` under `plane.settings.test` [docker-compose-test.yml:110-152]() |

All dependency services expose native health checks (`pg_isready`, `valkey-cli ping`, `rabbitmq-diagnostics`, `mc ready`). The `api-tests` service uses `depends_on` with `condition: service_healthy` to ensure pytest only initializes once the backend dependencies are fully responsive [docker-compose-test.yml:125-133]().

Sources: `apps/api/tests/RUNNING_TESTS.md:64-75` [], `docker-compose-test.yml:25-133` []

### Execution and Filtering Commands

Test suites can be executed in full or filtered by markers (`unit`, `contract`, `smoke`, `slow`) declared in `apps/api/pytest.ini` [apps/api/tests/RUNNING_TESTS.md:22-52]().

```bash
# Execute the full test suite in Docker
docker compose -f docker-compose-test.yml up \
  --build \
  --abort-on-container-exit \
  --exit-code-from api-tests

# Run strictly unit tests
docker compose -f docker-compose-test.yml run --rm --build api-tests pytest -m unit

# Run a specific test file with verbose logging
docker compose -f docker-compose-test.yml run --rm --build api-tests \
  pytest plane/tests/unit/models/test_workspace.py -vv
```

Sources: `apps/api/tests/RUNNING_TESTS.md:25-50` []

---

## Test Layout, Markers, and Organization

The `apps/api` test suite is partitioned into logical directories under `plane/tests/`:
- `plane/tests/unit/`: Isolated unit tests targeting specific models, serializers, utility functions, and sanitizers [apps/api/tests/RUNNING_TESTS.md:40-49]().
- `plane/tests/contract/`: API contract and integration tests verifying endpoint behaviors, permissions, and security regression cases (e.g., GHSA-p885-6jpg-cr2p injection defenses) [apps/api/plane/tests/contract/api/test_issues.py:51-61]().

Pytest markers categorize test execution scopes:
- `@pytest.mark.unit`: Pure unit logic without heavy integration overhead.
- `@pytest.mark.contract`: DRF API view contract checks.
- `@pytest.mark.slow`: Long-running routines.
- `@pytest.mark.smoke`: Critical path verifications.

Sources: `apps/api/tests/RUNNING_TESTS.md:40-53` [], `apps/api/plane/tests/contract/api/test_issues.py:51-61` []

---

## Fixtures, Factories, and Data Flow

Test state is populated using pytest fixtures and model factories (`apps/api/plane/tests/factories.py` and module-level `conftest.py` files). Fixtures manage database transactions, authenticated clients (`api_key_client`), workspaces, and specialized member roles.

```mermaid
graph TD
    subgraph "PytestExecution"
        P["pytest"] -->|injects fixture| F1["other_workspace_member<br/>apps/api/plane/tests/contract/api/test_projects.py"]
        P -->|injects fixture| F2["outsider_user<br/>apps/api/plane/tests/contract/api/test_projects.py"]
        F1 -->|creates User & WorkspaceMember| DB["test-db<br/>postgres"]
        F2 -->|creates User| DB
        P -->|runs test method| T["TestProjectListCreateAPIEndpoint<br/>apps/api/plane/tests/contract/api/test_projects.py"]
        T -->|makes request| API["api_key_client"]
        API -->|calls view| V["StateListCreateAPIEndpoint<br/>apps/api/plane/api/views/state.py"]
    end
```
*Figure 2: Fixture dependency resolution and request dispatch flow bridging test modules to API views.*

Sources: `apps/api/plane/tests/contract/api/test_projects.py:14-43` [], `apps/api/plane/api/views/state.py:40-66` []

### Custom Fixture Implementations

Contract test suites define role-specific workspace fixtures to validate access boundaries [apps/api/plane/tests/contract/api/test_projects.py:14-43](). For example, `other_workspace_member` generates a secondary user inside an established workspace, while `outsider_user` constructs an unassociated user to assert authorization failure cases (HTTP 400/403/404) [apps/api/plane/tests/contract/api/test_projects.py:14-43]().

```python
@pytest.fixture
def other_workspace_member(db, workspace):
    """Create another user that is a member of the workspace, distinct from the creator."""
    unique_id = uuid4().hex[:8]
    other = User.objects.create(
        email=f"other-{unique_id}@plane.so",
        username=f"other_user_{unique_id}",
        first_name="Other",
        last_name="User",
    )
    other.set_password("test-password")
    other.save()
    WorkspaceMember.objects.create(workspace=workspace, member=other, role=20)
    return other
```

Sources: `apps/api/plane/tests/contract/api/test_projects.py:14-27` []

---

## Contract and Regression Testing Patterns

Contract tests validate API request/response contracts, transactional rollbacks, and security hardening against parameter tampering [apps/api/plane/tests/contract/api/test_projects.py:45-166]().

### Security and Sanitization Verification

Tests explicitly verify that input sanitization (such as `order_by` allowlisting on issue list endpoints [apps/api/plane/tests/contract/api/test_issues.py:52-61]()) neutralizes SQL injection or relational traversal attacks without triggering HTTP 500 server errors [apps/api/plane/tests/contract/api/test_issues.py:66-96]()]:

```python
@pytest.mark.contract
class TestIssueListOrderByInjection:
    @pytest.mark.django_db
    def test_invalid_order_by_does_not_500(self, api_key_client, workspace, project, issue):
        url = self.get_url(workspace.slug, project.id)
        response = api_key_client.get(url, {"order_by": "not_a_field"})
        assert response.status_code == status.HTTP_200_OK
```

Sources: `apps/api/plane/tests/contract/api/test_issues.py:51-96` []

---

# Page: Live Collaboration Server

# Live Collaboration Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/live/.env.example](apps/live/.env.example)
- [apps/live/src/controllers/document.controller.ts](apps/live/src/controllers/document.controller.ts)
- [apps/live/src/extensions/database.ts](apps/live/src/extensions/database.ts)
- [apps/live/src/extensions/redis.ts](apps/live/src/extensions/redis.ts)
- [apps/live/src/extensions/title-sync.ts](apps/live/src/extensions/title-sync.ts)
- [apps/live/src/lib/drain-server.ts](apps/live/src/lib/drain-server.ts)
- [apps/live/src/lib/stateless.ts](apps/live/src/lib/stateless.ts)
- [apps/live/src/lib/wait-for-redis.ts](apps/live/src/lib/wait-for-redis.ts)
- [apps/live/src/server.ts](apps/live/src/server.ts)
- [apps/live/src/services/page/core.service.ts](apps/live/src/services/page/core.service.ts)
- [apps/live/src/services/page/handler.ts](apps/live/src/services/page/handler.ts)
- [apps/live/src/services/page/project-page.service.ts](apps/live/src/services/page/project-page.service.ts)
- [apps/live/src/services/pdf-export/pdf-export.service.ts](apps/live/src/services/pdf-export/pdf-export.service.ts)
- [apps/live/tests/integration/hocuspocus-v3.test.ts](apps/live/tests/integration/hocuspocus-v3.test.ts)
- [apps/live/tests/lib/drain-server.test.ts](apps/live/tests/lib/drain-server.test.ts)
- [apps/live/tsconfig.json](apps/live/tsconfig.json)
- [apps/live/tsdown.config.ts](apps/live/tsdown.config.ts)
- [packages/decorators/README.md](packages/decorators/README.md)
- [packages/decorators/src/controller.ts](packages/decorators/src/controller.ts)
- [packages/decorators/src/index.ts](packages/decorators/src/index.ts)
- [packages/decorators/src/rest.ts](packages/decorators/src/rest.ts)
- [packages/decorators/tsconfig.json](packages/decorators/tsconfig.json)

</details>



`apps/live` is the Express-based Node.js service responsible for real-time collaborative editing in Plane. It implements a Hocuspocus WebSocket server that manages Yjs CRDT documents, synchronizes edits among concurrent users, persists document state to the Django API, coordinates across multiple server instances via Redis, and handles auxiliary operations like document format conversion and title synchronization.

This page covers the server-side implementation. For the client-side editor components, see the [Real-time Collaboration](#3.5) section.

---

## Technology Stack & Runtime Architecture

The live server runs on an Express application integrated with `@hocuspocus/server`, `express-ws`, helmet, and compression middleware [apps/live/src/server.ts:38-73]().

| Concern | Library / Version | Code Reference |
|---|---|---|
| Collaborative sync protocol | `@hocuspocus/server` 2.15.2 | `[apps/live/src/server.ts:34]()` |
| CRDT engine | `yjs` ^13.6.20 | `[apps/live/src/extensions/database.ts:7]()` |
| Persistence plugin | `@hocuspocus/extension-database` 2.15.2 | `[apps/live/src/extensions/database.ts:7]()` |
| Redis pub/sub plugin | `@hocuspocus/extension-redis` 2.15.2 | `[apps/live/src/extensions/redis.ts:7]()` |
| Functional logic & error handling | `effect` 3.20.0 | `[apps/live/package.json:35-58]()` |
| Routing & Controllers | `@plane/decorators` | `[apps/live/src/server.ts:16-96]()` |
| HTTP server | `express` + `express-ws` | `[apps/live/src/server.ts:38-39]()` |

The core orchestration resides in the `Server` class (`[apps/live/src/server.ts:31-134]()`), which sets up middleware, initializes `redisManager` and `HocusPocusServerManager`, registers controllers via `@plane/decorators`, and handles graceful shutdowns (`drainCollaborationServer`) within a 25-second timeout window.

**Diagram: Live Server Runtime Topology to Code Entities**

```mermaid
graph TD
    subgraph "Client Space"
        Browser["Browser WebSocket Client"]
    end

    subgraph "Server Space [apps/live/src/server.ts]"
        ServerClass["Server [class Server]"]
        HPServer["Hocuspocus [class HocusPocusServerManager]"]
        RedisExt["Redis Extension [class Redis]"]
        DocController["Document Controller [class DocumentController]"]
    end

    subgraph "External Systems"
        Redis["Redis Pub/Sub & Redlock"]
        DjangoAPI["Django API [class PageCoreService]"]
    end

    Browser -- "WebSocket (WSS)" --> ServerClass
    ServerClass --> HPServer
    ServerClass --> DocController
    HPServer -- "Pub/Sub" --> RedisExt
    RedisExt -- "ioredis" --> Redis
    HPServer -- "fetch/store" --> DjangoAPI
```

Sources: [apps/live/src/server.ts:31-134](), [apps/live/src/extensions/database.ts:136-140](), [apps/live/src/extensions/redis.ts:26-32]()

---

## Data Flow and Persistence

The server uses the `@hocuspocus/extension-database` implementation (`[apps/live/src/extensions/database.ts:136-140]()`) to manage document lifecycles, converting between binary Yjs formats and JSON/HTML formats expected by the Django backend (`[apps/live/src/services/page/core.service.ts:41-131]()`).

### Document Fetching (`fetchDocument`)
When a client connects to a document:
1. `fetchDocument` invokes `getPageService(context.documentType, context).fetchDescriptionBinary(pageId)` to retrieve binary CRDT buffers (`[apps/live/src/extensions/database.ts:28-30]()`).
2. If the binary length is `0`, it fetches page details and parses HTML using `getBinaryDataFromDocumentEditorHTMLString` (`[apps/live/src/extensions/database.ts:33-38]()`).
3. The converted binary data is persisted back to the backend and returned (`[apps/live/src/extensions/database.ts:40-60]`).

### Document Storage (`storeDocument`)
When document updates are flushed:
1. `storeDocument` converts binary buffer state via `getAllDocumentFormatsFromDocumentEditorBinaryData` (`[apps/live/src/extensions/database.ts:81-84]()`).
2. It constructs a `TDocumentPayload` and updates the backend via `service.updateDescriptionBinary(pageId, payload)` (`[apps/live/src/extensions/database.ts:86-91]()`).
3. If content size exceeds limits (`413` error code), it triggers `broadcastError` and `forceCloseDocumentAcrossServers` (`[apps/live/src/extensions/database.ts:97-125]()`).

**Diagram: Persistence and Transformation Flow**

```mermaid
sequenceDiagram
    participant HP as "Hocuspocus Server"
    participant DB as "Database [class Database]"
    participant Service as "PageCoreService [class PageCoreService]"
    participant Django as "Django API"

    HP->>DB: fetch(FetchPayloadWithContext)
    DB->>Service: fetchDescriptionBinary(pageId)
    Service-->>DB: Buffer
    DB-->>HP: Uint8Array (Yjs Binary)

    Note over HP, Django: Concurrent Edits & Collaboration

    HP->>DB: store(StorePayloadWithContext)
    DB->>Service: updateDescriptionBinary(pageId, TDocumentPayload)
    Service->>Django: PATCH /pages/{id}/description/
    Django-->>Service: Success
    Service-->>DB: Response
```

Sources: [apps/live/src/extensions/database.ts:26-140](), [apps/live/src/services/page/core.service.ts:41-131]()

---

## Redis Extension and Admin Coordination

The `Redis` class extends `HocuspocusRedis` (`[apps/live/src/extensions/redis.ts:26-141]`) to handle multi-server state synchronization, distributed locking via `Redlock`, and administrative command channels (`hocuspocus:admin`).

- **Redlock Configuration**: Re-configures Redlock with the specific Redis database index (`[apps/live/src/extensions/redis.ts:37]()`).
- **Admin Subscriptions**: Subscribes to `hocuspocus:admin` to receive cluster-wide administrative commands and route them through registered `AdminCommandHandler` functions (`[apps/live/src/extensions/redis.ts:42-78]()`).
- **Cross-Server Broadcasting**: Implements `broadcastToDocument` to push stateless messages across all server instances (`[apps/live/src/extensions/redis.ts:126-140]()`).

**Diagram: Redis Extension & Admin Pub/Sub Architecture**

```mermaid
graph TD
    subgraph "Redis Extension [apps/live/src/extensions/redis.ts]"
        RedisExt["Redis [class Redis]"]
        Redlock["Redlock Instance"]
        AdminHandler["Admin Message Handler [handleAdminMessage]"]
    end

    subgraph "Redis Cluster"
        PubClient["Pub Client"]
        SubClient["Sub Client (hocuspocus:admin)"]
    end

    RedisExt --> PubClient
    RedisExt --> SubClient
    SubClient -- "message event" --> AdminHandler
    RedisExt --> Redlock
```

Sources: [apps/live/src/extensions/redis.ts:26-141]()

---

## Controllers and Routing

Routing in `apps/live` utilizes the `@plane/decorators` package (`[packages/decorators/src/controller.ts:23-46]()`). Controllers are registered automatically onto the Express router (`[apps/live/src/server.ts:95-97]()`).

The `DocumentController` (`[apps/live/src/controllers/document.controller.ts:26-69]()`) handles document format conversion requests:
- Decorated with `@Controller("/convert-document")` (`[apps/live/src/controllers/document.controller.ts:26]()`).
- Validates request bodies using `convertDocumentSchema` (Zod validation for `description_html` and `variant`) (`[apps/live/src/controllers/document.controller.ts:17-24]()`).
- Invokes `convertHTMLDocumentToAllFormats` from `@plane/editor/server` and returns JSON/binary payloads (`[apps/live/src/controllers/document.controller.ts:36-45]()`).

**Diagram: Controller Registration and Request Routing**

```mermaid
graph LR
    Req["HTTP POST /convert-document"] --> Router["Express Router"]
    Router --> Decorator["registerController [packages/decorators]"]
    Decorator --> ControllerInstance["DocumentController [class DocumentController]"]
    ControllerInstance --> Zod["convertDocumentSchema [zod]"]
    Zod --> Editor["convertHTMLDocumentToAllFormats [@plane/editor]"]
    Editor --> Res["JSON Response"]
```

Sources: [apps/live/src/controllers/document.controller.ts:17-69](), [packages/decorators/src/controller.ts:23-46]()

---

## Document Title Synchronization

The `TitleSyncExtension` (`[apps/live/src/extensions/title-sync.ts:33-184]()`) manages document title synchronization alongside collaborative editing.

- **Initialization (`onLoadDocument` / `afterLoadDocument`)**: Checks if the Yjs `title` fragment is empty; if so, migrates existing page titles from the database into the Yjs document tree (`[apps/live/src/extensions/title-sync.ts:51-63]()`). Attaches a deep observer to the `title` XML fragment (`[apps/live/src/extensions/title-sync.ts:102]()`).
- **Change Handling (`handleTitleChange`)**: Extracts text changes using `extractTextFromHTML` and delegates updates to a `TitleUpdateManager` while broadcasting property updates to parent pages (`[apps/live/src/extensions/title-sync.ts:110-141]()`).
- **Cleanup (`beforeUnloadDocument` / `afterUnloadDocument`)**: Forces pending title saves and detaches Yjs observers to prevent memory leaks (`[apps/live/src/extensions/title-sync.ts:146-183]()`).

Sources: [apps/live/src/extensions/title-sync.ts:33-184]()

---

## Code Entity Mapping

| System Name / Component | File Path | Code Symbols / Classes |
|---|---|---|
| Live Server App | `[apps/live/src/server.ts:31]()` | `Server` |
| Database Extension | `[apps/live/src/extensions/database.ts:136]()` | `Database`, `fetchDocument`, `storeDocument` |
| Redis Extension | `[apps/live/src/extensions/redis.ts:26]()` | `Redis`, `broadcastToDocument`, `handleAdminMessage` |
| Document Controller | `[apps/live/src/controllers/document.controller.ts:26]()` | `DocumentController`, `convertDocumentSchema` |
| Page Core Service | `[apps/live/src/services/page/core.service.ts:19]()` | `PageCoreService`, `fetchDescriptionBinary`, `updateDescriptionBinary` |
| Title Synchronization | `[apps/live/src/extensions/title-sync.ts:33]()` | `TitleSyncExtension`, `TitleUpdateManager` |
| Decorators Engine | `[packages/decorators/src/controller.ts:23]()` | `registerController`, `Controller`, `Post` |

Sources: [apps/live/src/server.ts:31-134](), [apps/live/src/extensions/database.ts:136-140](), [apps/live/src/extensions/redis.ts:26-141](), [apps/live/src/controllers/document.controller.ts:26-69](), [apps/live/src/services/page/core.service.ts:19-62](), [apps/live/src/extensions/title-sync.ts:33-184](), [packages/decorators/src/controller.ts:23-46]()

---

# Page: Deployment and Infrastructure

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)
- [apps/admin/Dockerfile.admin](apps/admin/Dockerfile.admin)
- [apps/api/Dockerfile.api](apps/api/Dockerfile.api)
- [apps/api/tests/RUNNING_TESTS.md](apps/api/tests/RUNNING_TESTS.md)
- [apps/live/Dockerfile.live](apps/live/Dockerfile.live)
- [apps/proxy/Dockerfile.ce](apps/proxy/Dockerfile.ce)
- [apps/space/Dockerfile.space](apps/space/Dockerfile.space)
- [apps/web/Dockerfile.web](apps/web/Dockerfile.web)
- [deployments/aio/community/Dockerfile](deployments/aio/community/Dockerfile)
- [deployments/aio/community/supervisor.conf](deployments/aio/community/supervisor.conf)
- [docker-compose-local.yml](docker-compose-local.yml)
- [docker-compose-test.yml](docker-compose-test.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



## Purpose and Scope

This page provides an overview of Plane's deployment architecture, infrastructure requirements, and production setup options. It describes the containerized service topology, infrastructure dependencies (PostgreSQL, Valkey, RabbitMQ, MinIO), and the available deployment methods including Docker Compose, Docker Swarm, Kubernetes, and the All-In-One (AIO) image.

As a parent page, this section introduces high-level concepts and links to detailed child pages:

| Page | Title | Contents |
|------|-------|----------|
| [Deployment Options](#6.1) | Deployment Options | Overview of cloud vs self-hosting: Docker Compose, Swarm, Kubernetes, and AIO images |
| [CI/CD Pipeline](#6.2) | CI/CD Pipeline | Detailed documentation of GitHub Actions workflows, multi-arch builds, lint/CodeQL checks, and releases |
| [Docker Images and Proxy](#6.3) | Docker Images and Proxy | Multi-stage Dockerfiles for each app, Caddy proxy configuration, supervisor orchestration, and container architecture |
| [Self-Hosting Guide](#6.4) | Self-Hosting Guide | Complete guide to self-hosting with the CLI installer, Swarm, Kubernetes Helm chart, backups/restore, and the AIO image |
| [Environment Configuration](#6.5) | Environment Configuration | Documentation of environment variables, instance configuration variables, secrets, and settings management |

For local development setup, see page [Local Development Setup](#2.1).

**Sources**: [docker-compose.yml:1-177](), [.env.example:1-56]()

---

## Deployment Architecture Overview

Plane is deployed as a set of containerized microservices. The architecture separates frontend applications, backend API, background workers, collaboration server, and infrastructure services behind an edge proxy layer.

### Production Service Topology

**Diagram: Production container topology and routing (docker-compose.yml)**

```mermaid
graph TB
    subgraph "External Access"
        CLIENT["Client Browser"]
    end

    subgraph "Edge Layer"
        PROXY["proxy\ncontainer_name: proxy\nimage: plane-proxy\nDockerfile: apps/proxy/Dockerfile.ce\nPorts: LISTEN_HTTP_PORT:80 / LISTEN_HTTPS_PORT:443"]
    end

    subgraph "Frontend Applications"
        WEB["web\ncontainer_name: web\nimage: plane-frontend\nDockerfile: apps/web/Dockerfile.web"]
        ADMIN["admin\ncontainer_name: admin\nimage: plane-admin\nDockerfile: apps/admin/Dockerfile.admin"]
        SPACE["space\ncontainer_name: space\nimage: plane-space\nDockerfile: apps/space/Dockerfile.space"]
    end

    subgraph "Backend Services"
        API["api\ncontainer_name: api\nimage: plane-backend\nDockerfile: apps/api/Dockerfile.api\nentrypoint: docker-entrypoint-api.sh"]
        WORKER["worker\ncontainer_name: bgworker\nimage: plane-backend\nentrypoint: docker-entrypoint-worker.sh"]
        BEAT["beat-worker\ncontainer_name: beatworker\nimage: plane-backend\nentrypoint: docker-entrypoint-beat.sh"]
        MIGRATOR["migrator\ncontainer_name: plane-migrator\nimage: plane-backend\nentrypoint: docker-entrypoint-migrator.sh\nrestart: no"]
    end

    subgraph "Real-time"
        LIVE["live\ncontainer_name: plane-live\nimage: plane-live\nDockerfile: apps/live/Dockerfile.live\nHocuspocus WebSocket"]
    end

    subgraph "Infrastructure Services"
        DB["plane-db\ncontainer_name: plane-db\nimage: postgres:15.7-alpine\nvolume: pgdata"]
        REDIS["plane-redis\ncontainer_name: plane-redis\nimage: valkey/valkey:7.2.11-alpine\nvolume: redisdata"]
        MQ["plane-mq\ncontainer_name: plane-mq\nimage: rabbitmq:3.13.6-management-alpine\nvolume: rabbitmq_data"]
        MINIO["plane-minio\ncontainer_name: plane-minio\nimage: minio/minio\nvolume: uploads"]
    end

    CLIENT -->|"HTTPS"| PROXY

    PROXY -->|"/"| WEB
    PROXY -->|"/god-mode/"| ADMIN
    PROXY -->|"/spaces/"| SPACE
    PROXY -->|"/api/"| API
    PROXY -->|"/live/"| LIVE
    PROXY -->|"/uploads/"| MINIO

    WEB & ADMIN & SPACE -->|"REST"| API
    WEB & SPACE -->|"WebSocket"| LIVE

    API --> DB
    API --> REDIS
    API --> MQ
    API --> MINIO

    WORKER -->|"consume"| MQ
    WORKER --> DB
    WORKER --> REDIS

    BEAT -->|"schedule"| MQ
    BEAT --> DB
    BEAT --> REDIS

    MIGRATOR -->|"migrations"| DB
    LIVE --> REDIS
```

**Sources**: [docker-compose.yml:1-177](), [.env.example:1-56](), [apps/proxy/Dockerfile.ce:1-45]()

---

## 6.1. Deployment Options

Plane supports multiple deployment paradigms depending on scale and infrastructure preferences. For managed deployments, Plane Cloud provides a fully hosted SaaS experience. For self-hosted deployments, users can choose between standard Docker Compose setups for single-node deployments, Docker Swarm for lightweight multi-node clustering, and Kubernetes Helm charts for enterprise-grade orchestration. Additionally, All-In-One (AIO) container images combine multiple services into a single runtime for simple testing or embedded use cases.

For detailed architecture trade-offs and deployment methods, see [Deployment Options](#6.1).

**Sources**: [docker-compose.yml:1-177](), [deployments/aio/community/Dockerfile:1-100]()

---

## 6.2. CI/CD Pipeline

The Plane CI/CD infrastructure is driven by GitHub Actions workflows that automate linting, CodeQL security analysis, multi-architecture image builds (supporting `linux/amd64` and `linux/arm64`), and release tagging. Build pipelines leverage Turborepo caching and Docker Buildx to optimize build speeds across the monorepo packages and applications.

For detailed documentation of workflows, checks, and release artifacts, see [CI/CD Pipeline](#6.2).

**Sources**: [apps/web/Dockerfile.web:1-128](), [apps/admin/Dockerfile.admin:1-130]()

---

## 6.3. Docker Images and Proxy

Each application in the monorepo (`web`, `admin`, `space`, `live`, and `api`) builds from specialized multi-stage Dockerfiles designed to minimize image size and eliminate runtime vulnerabilities. Edge routing and TLS termination are handled by a Caddy-based proxy (`apps/proxy/Dockerfile.ce`). In All-In-One environments, `supervisor` orchestrates service processes within a single container boundary [deployments/aio/community/supervisor.conf:1-100]().

For detailed multi-stage builds, Caddy configurations, and supervisor setups, see [Docker Images and Proxy](#6.3).

**Sources**: [apps/web/Dockerfile.web:1-128](), [apps/admin/Dockerfile.admin:1-130](), [apps/space/Dockerfile.space:1-114](), [apps/live/Dockerfile.live:1-85](), [deployments/aio/community/supervisor.conf:1-100]()

---

## 6.4. Self-Hosting Guide

Self-hosting Plane is streamlined via the interactive CLI installer, Docker Compose templates, Swarm configurations, and Kubernetes Helm charts. Administrators can manage data persistence, perform database migrations, and execute backup and restore procedures for PostgreSQL, Valkey, and S3-compatible object storage (such as MinIO).

For complete self-hosting instructions and helm configuration, see [Self-Hosting Guide](#6.4).

**Sources**: [docker-compose.yml:1-177](), [docker-compose-test.yml:1-156]()

---

## 6.5. Environment Configuration

Plane relies on standardized environment files (such as `.env.example`) to configure database connections, Redis/Valkey endpoints, RabbitMQ message brokers, AWS S3 storage buckets, and security secrets [/.env.example:1-56](). Instance-level settings can be dynamically adjusted through environment variables or the God Mode admin console.

For comprehensive documentation of instance settings, environment variables, and secrets management, see [Environment Configuration](#6.5).

**Sources**: [.env.example:1-56]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.env.example](apps/api/.env.example)
- [apps/api/plane/settings/common.py](apps/api/plane/settings/common.py)
- [apps/api/plane/settings/redis.py](apps/api/plane/settings/redis.py)
- [apps/api/plane/tests/unit/settings/test_num_proxies.py](apps/api/plane/tests/unit/settings/test_num_proxies.py)
- [apps/api/plane/tests/unit/settings/test_storage_credentials.py](apps/api/plane/tests/unit/settings/test_storage_credentials.py)
- [apps/api/plane/tests/unit/utils/test_redis.py](apps/api/plane/tests/unit/utils/test_redis.py)
- [deployments/aio/community/README.md](deployments/aio/community/README.md)
- [deployments/aio/community/build.sh](deployments/aio/community/build.sh)
- [deployments/aio/community/start.sh](deployments/aio/community/start.sh)
- [deployments/aio/community/variables.env](deployments/aio/community/variables.env)
- [deployments/cli/community/README.md](deployments/cli/community/README.md)
- [deployments/cli/community/build.yml](deployments/cli/community/build.yml)
- [deployments/cli/community/docker-compose.yml](deployments/cli/community/docker-compose.yml)
- [deployments/cli/community/install.sh](deployments/cli/community/install.sh)
- [deployments/cli/community/migration-0.13-0.14.sh](deployments/cli/community/migration-0.13-0.14.sh)
- [deployments/cli/community/restore-airgapped.sh](deployments/cli/community/restore-airgapped.sh)
- [deployments/cli/community/restore.sh](deployments/cli/community/restore.sh)
- [deployments/cli/community/variables.env](deployments/cli/community/variables.env)
- [deployments/swarm/community/swarm.sh](deployments/swarm/community/swarm.sh)
- [setup.sh](setup.sh)

</details>



## Purpose and Scope

This document provides a technical overview of the available deployment options for Plane, covering managed cloud hosting and self-hosted distributions including Docker Compose, Docker Swarm, Kubernetes, and the All-In-One (AIO) single-container image. It details service architectures, environment configuration bindings, security validation logic, and container orchestration workflows.

**Sources:** [deployments/cli/community/README.md:1-18](), [deployments/aio/community/README.md:1-17](), [deployments/cli/community/install.sh:1-21]()

## Deployment Options Overview

Plane supports cloud-managed execution as well as multiple self-hosting topologies. The deployment strategy determines how containerized services, databases, message queues, and object storage interact.

```mermaid
flowchart TB
    start["Deployment Decision Point"]
    cloud["Plane Cloud <br/>app.plane.so"]
    selfhost["Self-Hosting Infrastructure"]
    docker["Docker Compose <br/>deployments/cli/community/docker-compose.yml"]
    aio["All-In-One Container <br/>deployments/aio/community/start.sh"]
    k8s["Kubernetes Cluster <br/>Helm Charts"]
    swarm["Docker Swarm Stack <br/>deployments/swarm/community/swarm.sh"]
    
    start --> cloud
    start --> selfhost
    
    selfhost --> docker
    selfhost --> aio
    selfhost --> k8s
    selfhost --> swarm
    
    cloud --> cloud_end["Managed SaaS Infrastructure"]
    docker --> docker_end["Multi-Container Orchestration"]
    aio --> aio_end["Single Container makeplane/plane-aio-community"]
    k8s --> k8s_end["Enterprise Scalability"]
    swarm --> swarm_end["Swarm Stack Orchestration"]
    
    style start fill:#f9f9f9
    style selfhost fill:#f9f9f9
```

**Sources:** [deployments/cli/community/install.sh:7-12](), [deployments/swarm/community/swarm.sh:1-15](), [deployments/aio/community/README.md:1-15]()

## Cloud Hosting (Plane Cloud)

Plane Cloud is a fully managed SaaS offering hosted at `https://app.plane.so`. It abstracts all infrastructure concerns, providing automatic scaling, database maintenance, and security patches without requiring operators to configure local environments or orchestration tools.

**Sources:** [deployments/cli/community/README.md:1-10]()

## Self-Hosting Options

Self-hosting gives administrators complete authority over data retention, network policies, storage backends, and environment configurations.

### Docker Compose Multi-Container Deployment

The standard self-hosted deployment uses Docker Compose via `install.sh` and `docker-compose.yml` to spin up independent services for frontend apps, backend workers, queues, and databases [deployments/cli/community/docker-compose.yml:1-226](), [deployments/cli/community/install.sh:1-20]().

#### Service Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph "Reverse Proxy Layer"
        proxy["proxy <br/>Caddy Proxy <br/>LISTEN_HTTP_PORT/LISTEN_HTTPS_PORT"]
    end
    
    subgraph "Frontend Applications"
        web["web <br/>makeplane/plane-frontend <br/>docker-compose.yml:71"]
        space["space <br/>makeplane/plane-space <br/>docker-compose.yml:81"]
        admin["admin <br/>makeplane/plane-admin <br/>docker-compose.yml:92"]
    end
    
    subgraph "Backend Layer"
        api["api <br/>makeplane/plane-backend <br/>docker-entrypoint-api.sh"]
        worker["worker <br/>makeplane/plane-backend <br/>docker-entrypoint-worker.sh"]
        beat["beat-worker <br/>makeplane/plane-backend <br/>docker-entrypoint-beat.sh"]
        migrator["migrator <br/>makeplane/plane-backend <br/>docker-entrypoint-migrator.sh"]
        live["live <br/>makeplane/plane-live <br/>Hocuspocus Server"]
    end
    
    subgraph "Data Store Layer"
        db[("plane-db <br/>postgres:15.7-alpine <br/>docker-compose.yml:181")]
        redis[("plane-redis <br/>valkey:7.2.11-alpine <br/>docker-compose.yml:193")]
        mq[("plane-mq <br/>rabbitmq:3.13.6-management <br/>docker-compose.yml:202")]
        minio[("plane-minio <br/>silo:RELEASE <br/>docker-compose.yml:214")]
    end
    
    proxy --> web
    proxy --> space
    proxy --> admin
    proxy --> api
    proxy --> live
    
    api --> db
    api --> redis
    api --> mq
    worker --> db
    worker --> redis
    worker --> mq
    beat --> db
    live --> redis
    migrator --> db
```

The container components defined in `deployments/cli/community/docker-compose.yml` include:
- **Frontend Containers**: `web`, `space`, and `admin` running respective frontend builds [deployments/cli/community/docker-compose.yml:71-101]().
- **Backend Containers**: `api` (Django Gunicorn server), `worker` (Celery background processor), `beat-worker` (Celery Beat scheduler), `migrator` (one-shot database migration runner), and `live` (Node.js/Hocuspocus real-time collaboration server) [deployments/cli/community/docker-compose.yml:102-179]().
- **Infrastructure Containers**: `plane-db` (PostgreSQL), `plane-redis` (Valkey caching/session store), `plane-mq` (RabbitMQ broker), and `plane-minio` (S3-compatible object store) [deployments/cli/community/docker-compose.yml:181-225]().

**Sources:** [deployments/cli/community/docker-compose.yml:1-226](), [deployments/cli/community/install.sh:1-20]()

### All-In-One (AIO) Docker Image

The AIO image (`makeplane/plane-aio-community`) packs all application services into a single container managed by `supervisord`, relying on external PostgreSQL, Redis, RabbitMQ, and S3 storage instances [deployments/aio/community/README.md:1-27]().

#### Startup and Configuration Flow

```mermaid
flowchart TD
    entry["Container Startup <br/>start.sh"] --> checkEnv["check_required_env() <br/>DOMAIN_NAME, DATABASE_URL, REDIS_URL, AMQP_URL"]
    checkEnv --> checkSec["check_secrets() <br/>SECRET_KEY & LIVE_SERVER_SECRET_KEY Validation"]
    checkSec --> validOK{Secrets Valid?}
    validOK -->|No| exitErr["Exit 1: Insecure or Empty Secret"]
    validOK -->|Yes| updateEnv["update_env_file() <br/>Persist config to plane.env"]
    updateEnv --> runSuper["supervisord <br/>Start Caddy, Gunicorn API, Celery, Live"]
    
    style entry fill:#f9f9f9
    style runSuper fill:#f9f9f9
```

**Implementation Details:**
- **Startup Script (`start.sh`)**: Validates required environment variables (`DOMAIN_NAME`, `DATABASE_URL`, `REDIS_URL`, `AMQP_URL`, and AWS storage keys) [deployments/aio/community/start.sh:25-46]() and ensures `SECRET_KEY` and `LIVE_SERVER_SECRET_KEY` do not match insecure defaults [deployments/aio/community/start.sh:86-118]().
- **Process Supervision**: Uses `supervisord` to manage concurrent execution of Caddy proxy, Django API server, Celery workers, and the real-time collaboration service inside the single container [deployments/aio/community/README.md:148-160]().

**Sources:** [deployments/aio/community/start.sh:1-227](), [deployments/aio/community/README.md:1-180]()

### Docker Swarm and CLI Deployments

Plane provides script-driven installers (`install.sh` and `swarm.sh`) that bootstrap configuration files (`plane.env`) and deploy stacks using native Docker orchestrators [deployments/cli/community/install.sh:1-20](), [deployments/swarm/community/swarm.sh:1-25]().

- **Environment Synchronization (`syncEnvFile`)**: Preserves customized user configurations during upgrades by merging backup variables (`plane.env.bak`) with new template keys [deployments/cli/community/install.sh:163-183](), [deployments/swarm/community/swarm.sh:73-97]().
- **Credential Generation (`generateStorageCredentials`)**: Automatically provisions cryptographically secure random values for MinIO S3 access and secret keys if defaults are detected [deployments/cli/community/install.sh:185-204](), [deployments/swarm/community/swarm.sh:99-125]().

**Sources:** [deployments/cli/community/install.sh:1-204](), [deployments/swarm/community/swarm.sh:1-125]()

## Deployment Comparison

| Aspect | Plane Cloud | Docker Compose | AIO Docker Image | Docker Swarm |
|--------|-------------|----------------|------------------|--------------|
| **Setup Overhead** | None | Low (`install.sh`) | Minimal (External DB/Redis) | Medium (`swarm.sh`) |
| **Process Control** | Managed | Docker Engine | Supervisor | Swarm Manager |
| **Scaling** | Automatic | Vertical / Manual | Single-container | Horizontal Replicas |
| **Data Storage** | Managed SaaS | Volume Mounts | External DB / Volumes | Swarm Volumes |
| **Target Use Case** | Production SaaS | Local / Small Teams | Testing / Single Node | Multi-Node Production |

**Sources:** [deployments/cli/community/README.md:1-10](), [deployments/aio/community/README.md:1-30](), [deployments/swarm/community/swarm.sh:1-35]()

## Environment Configuration and Security

Self-hosted environments depend heavily on strict validation of environment variables defined in configuration templates (`variables.env` / `plane.env`) [deployments/cli/community/variables.env:1-112](), [deployments/aio/community/variables.env:1-79]().

- **Secret Key Protection**: `apps/api/plane/settings/common.py` inspects `SECRET_KEY` against known insecure placeholder strings (`_INSECURE_SECRET_KEYS`) and logs critical warnings if production deployments fail to override default values [apps/api/plane/settings/common.py:31-50]().
- **Webhook SSRF Guards**: Webhook targets are validated against `WEBHOOK_ALLOWED_IPS` (CIDR ranges) and `WEBHOOK_ALLOWED_HOSTS` to prevent Server-Side Request Forgery against private network infrastructures [apps/api/plane/settings/common.py:57-82]().
- **Proxy Headers**: `NUM_PROXIES` and `TRUSTED_PROXIES` settings ensure proper client IP extraction from `X-Forwarded-For` headers for rate-limiting compliance behind reverse proxies [deployments/cli/community/variables.env:51-53](), [apps/api/plane/settings/common.py:154-160]().

**Sources:** [apps/api/plane/settings/common.py:31-160](), [deployments/cli/community/variables.env:1-112](), [deployments/aio/community/variables.env:1-79]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/react-doctor/SKILL.md](.claude/skills/react-doctor/SKILL.md)
- [.github/workflows/build-branch.yml](.github/workflows/build-branch.yml)
- [.github/workflows/check-version.yml](.github/workflows/check-version.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/copyright-check.yml](.github/workflows/copyright-check.yml)
- [.github/workflows/feature-deployment.yml](.github/workflows/feature-deployment.yml)
- [.github/workflows/pull-request-build-lint-api.yml](.github/workflows/pull-request-build-lint-api.yml)
- [.github/workflows/pull-request-build-lint-web-apps.yml](.github/workflows/pull-request-build-lint-web-apps.yml)
- [.github/workflows/react-doctor.yml](.github/workflows/react-doctor.yml)
- [packages/shared-state/tsdown.config.ts](packages/shared-state/tsdown.config.ts)

</details>



This document describes the automated Continuous Integration and Continuous Deployment (CI/CD) pipeline that builds, tests, and publishes Docker images for all Plane services. The pipeline runs in GitHub Actions and produces versioned artifacts for development, testing, and production deployments.

For local development setup, see [Local Development Setup](#2.1). For deployment configuration using the published artifacts, see [Docker Images and Proxy](#6.3) and [Self-Hosting Guide](#6.4).

Sources: [.github/workflows/build-branch.yml:1-410]()

---

## Workflow Overview

The CI/CD infrastructure is composed of specialized workflows residing in `.github/workflows/`. While `build-branch.yml` handles production image delivery and releases, multiple auxiliary workflows ensure validation, linting, security scanning, and preview deployments.

### Primary Delivery Pipeline (`build-branch.yml`)
This workflow orchestrates the build process for all Plane services, producing multi-architecture Docker images pushed to Docker Hub and generating GitHub release assets.

**Workflow Triggers**:
1. **Automatic Push**: Activates on pushes to `preview` or `canary` branches. [.github/workflows/build-branch.yml:33-37]()
2. **Manual Dispatch**: Supports configurable parameters for release type, versioning, and target architecture. [.github/workflows/build-branch.yml:4-32]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `build_type` | choice | `Build` | `Build` for development, `Release` for production |
| `releaseVersion` | string | `v0.0.0` | SemVer version string for releases |
| `isPrerelease` | boolean | `false` | Marks release as pre-release |
| `arm64` | boolean | `false` | Enables ARM64 native architecture builds |
| `aio_build` | boolean | `false` | Enables All-In-One container build |

Sources: [.github/workflows/build-branch.yml:4-48]()

### Quality Assurance and Validation Workflows

| Workflow File | Purpose / Scope |
|----------------|-----------------|
| `pull-request-build-lint-web-apps.yml` | Validates formatting, builds shared packages, runs `check:lint` (OxLint), and `check:types` (TypeScript) on PRs. [.github/workflows/pull-request-build-lint-web-apps.yml:1-213]() |
| `pull-request-build-lint-api.yml` | Executes `ruff check` on the Django backend using `astral-sh/setup-uv`. [.github/workflows/pull-request-build-lint-api.yml:1-48]() |
| `codeql.yml` | Performs semantic code analysis for Python and JavaScript security vulnerabilities. [.github/workflows/codeql.yml:1-42]() |
| `react-doctor.yml` | Scans React codebases for security, performance, correctness, and architecture metrics using `millionco/react-doctor`. [.github/workflows/react-doctor.yml:1-72]() |
| `copyright-check.yml` | Validates license headers across Python and TypeScript source files using `addlicense`. [.github/workflows/copyright-check.yml:1-45]() |
| `check-version.yml` | Enforces version synchronization between `package.json` and `apps/api/pyproject.toml` prior to merging to `master`. [.github/workflows/check-version.yml:1-54]() |

Sources: [.github/workflows/pull-request-build-lint-web-apps.yml:1-20](), [.github/workflows/pull-request-build-lint-api.yml:1-25](), [.github/workflows/codeql.yml:1-26](), [.github/workflows/react-doctor.yml:45-50](), [.github/workflows/copyright-check.yml:1-19](), [.github/workflows/check-version.yml:1-12]()

---

## Pipeline Architecture

The following diagram bridges natural language concepts to GitHub Actions workflow jobs and Docker build targets.

```mermaid
graph TB
    subgraph "CI_Triggers"
        PR["PullRequestToPreview"]
        PUSH["PushToPreviewOrCanary"]
    end
    
    subgraph "Validation_Layer"
        FMT["check-format<br/>.github/workflows/pull-request-build-lint-web-apps.yml"]
        LINT_WEB["check-lint<br/>.github/workflows/pull-request-build-lint-web-apps.yml"]
        LINT_API["lint-api<br/>.github/workflows/pull-request-build-lint-api.yml"]
        TYPES["check-types<br/>.github/workflows/pull-request-build-lint-web-apps.yml"]
        SQL["CodeQLAnalysis<br/>.github/workflows/codeql.yml"]
        DOC["ReactDoctor<br/>.github/workflows/react-doctor.yml"]
    end

    subgraph "Build_Setup_Stage"
        SETUP["branch_build_setup<br/>.github/workflows/build-branch.yml"]
    end
    
    subgraph "Docker_Build_Entities"
        ADMIN["branch_build_push_admin<br/>Dockerfile.admin"]
        WEB["branch_build_push_web<br/>Dockerfile.web"]
        SPACE["branch_build_push_space<br/>Dockerfile.space"]
        LIVE["branch_build_push_live<br/>Dockerfile.live"]
        API["branch_build_push_api<br/>Dockerfile.api"]
    end
    
    subgraph "Artifact_Distribution"
        DH["DockerHubRegistry<br/>makeplane/plane-*"]
    end

    PR --> FMT & LINT_WEB & LINT_API & SQL & DOC
    LINT_WEB --> TYPES
    PUSH --> SETUP
    SETUP --> ADMIN & WEB & SPACE & LIVE & API
    ADMIN & WEB & SPACE & LIVE & API --> DH
```

Sources: [.github/workflows/build-branch.yml:50-166](), [.github/workflows/pull-request-build-lint-web-apps.yml:17-213](), [.github/workflows/codeql.yml:10-27]()

---

## Build Process Implementation

### Native Multi-Architecture Build Matrix
The primary delivery pipeline avoids emulated multi-arch builds by executing native per-architecture build runners. The `branch_build_setup` job dynamically configures the `BUILD_MATRIX` depending on `ARM64_BUILD` inputs or release parameters [apps/build-branch.yml:77-93]():

- **AMD64 Leg**: Executes on `ubuntu-24.04` targeting `linux/amd64`.
- **ARM64 Leg**: Executes on `ubuntu-24.04-arm` targeting `linux/arm64`.

Sources: [.github/workflows/build-branch.yml:77-93]()

### Feature Preview Deployment
The `feature-deployment.yml` workflow deploys ephemeral environments for pull requests or feature branches:
1. **All-In-One Build**: Builds an AIO container image using `./aio/Dockerfile-app` with build argument `BUILD_TAG` [apps/feature-deployment.yml:92-101]().
2. **Infrastructure Connection**: Establishes secure connectivity via Tailscale [apps/feature-deployment.yml:124-129]().
3. **Cluster Upgrade**: Uses Helm to install or upgrade the preview release into a target Kubernetes namespace [apps/feature-deployment.yml:143-167]().

Sources: [.github/workflows/feature-deployment.yml:63-169]()

---

## CI Logic and Data Flow

The following diagram illustrates data flow and cache management during pull request validations.

```mermaid
graph LR
    subgraph "Source_Space"
        CODE["TypeScriptAndPythonCode"]
        LOCK["pnpm-lock.yaml"]
    end

    subgraph "Cache_And_Binaries"
        STORE["pnpm store path<br/>actions/cache"]
        TURBO[".turbo cache<br/>actions/cache"]
        OXLINT["OxLintBinary"]
        RUFF["RuffPythonLinter"]
    end

    subgraph "Validation_Actions"
        INSTALL["pnpm install --frozen-lockfile"]
        FMT["turbo run check:format"]
        LINT["turbo run check:lint"]
        BUILD["turbo run build --affected"]
        TYPES["turbo run check:types"]
    end

    CODE --> INSTALL
    LOCK --> INSTALL
    INSTALL --> STORE
    STORE --> FMT
    OXLINT --> LINT
    RUFF --> LINT
    TURBO --> BUILD
    BUILD --> TYPES
```

### Affected Build Optimization
To ensure rapid feedback within the monorepo, Turborepo is configured with affected file tracking (`--affected`) backed by git diff bounds (`TURBO_SCM_BASE` and `TURBO_SCM_HEAD`):
- **`check:format`**: Validates code formatting across changed packages [apps/pull-request-build-lint-web-apps.yml:60]().
- **`check:lint`**: Invokes OxLint for high-speed static analysis [apps/pull-request-build-lint-web-apps.yml:164]().
- **`check:types`**: Relies on artifacts generated by the preceding `build` job to run TypeScript declaration checks [apps/pull-request-build-lint-web-apps.yml:170-213]().

Sources: [.github/workflows/pull-request-build-lint-web-apps.yml:17-213]()

---

## Quality Assurance and Compliance Checks

### Version Consistency and Licensing
- **Version Verification**: The `check-version.yml` workflow verifies that the version defined in `apps/api/pyproject.toml` matches `package.json`, failing the check if synchronization drifts or if the PR version matches master without an increment [apps/check-version.yml:27-51]().
- **Copyright Compliance**: The `copyright-check.yml` workflow ensures that all Python and TypeScript source files contain correct header annotations using `addlicense -check -f COPYRIGHT.txt` [apps/copyright-check.yml:33-45]().

Sources: [.github/workflows/check-version.yml:9-54](), [.github/workflows/copyright-check.yml:15-45]()

---

## Release Publication and Build Matrix

For production releases, images are tagged, built natively, and merged into multi-arch manifests before publishing assets via `softprops/action-gh-release`.

| Job Name | Docker Image Name | Dockerfile Path | Build Context |
|----------|-------------------|-----------------|---------------|
| `branch_build_push_admin` | `plane-admin` | `./apps/admin/Dockerfile.admin` | `.` |
| `branch_build_push_web` | `plane-frontend` | `./apps/web/Dockerfile.web` | `.` |
| `branch_build_push_space` | `plane-space` | `./apps/space/Dockerfile.space` | `.` |
| `branch_build_push_live` | `plane-live` | `./apps/live/Dockerfile.live` | `.` |
| `branch_build_push_api` | `plane-backend` | `./apps/api/Dockerfile.api` | `./apps/api` |
| `branch_build_push_proxy` | `plane-proxy` | `./apps/proxy/Dockerfile.ce` | `./apps/proxy` |
| `branch_build_push_aio` | `plane-aio-community` | `./aio/Dockerfile-app` | `.` |

Sources: [.github/workflows/build-branch.yml:139-326]()

---

# Page: Docker Images and Proxy

# Docker Images and Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)
- [apps/admin/Dockerfile.admin](apps/admin/Dockerfile.admin)
- [apps/api/Dockerfile.api](apps/api/Dockerfile.api)
- [apps/api/bin/docker-entrypoint-api.sh](apps/api/bin/docker-entrypoint-api.sh)
- [apps/api/plane/static/logos/Logo.png](apps/api/plane/static/logos/Logo.png)
- [apps/api/tests/RUNNING_TESTS.md](apps/api/tests/RUNNING_TESTS.md)
- [apps/live/Dockerfile.live](apps/live/Dockerfile.live)
- [apps/proxy/Caddyfile.aio.ce](apps/proxy/Caddyfile.aio.ce)
- [apps/proxy/Caddyfile.ce](apps/proxy/Caddyfile.ce)
- [apps/proxy/Dockerfile.ce](apps/proxy/Dockerfile.ce)
- [apps/space/Dockerfile.space](apps/space/Dockerfile.space)
- [apps/web/Dockerfile.web](apps/web/Dockerfile.web)
- [deployments/aio/community/Dockerfile](deployments/aio/community/Dockerfile)
- [deployments/aio/community/supervisor.conf](deployments/aio/community/supervisor.conf)
- [docker-compose-local.yml](docker-compose-local.yml)
- [docker-compose-test.yml](docker-compose-test.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



This page documents the container architecture, multi-stage Dockerfiles, Caddy proxy configurations, CVE remediation strategies, Supervisor process orchestration, and Docker Compose topologies used across Plane's application ecosystem.

---

## 1. Container Architecture and Multi-Stage Dockerfiles

Plane uses a modular container architecture where each frontend application (`web`, `admin`, `space`, `live`) and backend service (`api`, `worker`, `beat-worker`, `migrator`) is built using isolated multi-stage Dockerfiles [docker-compose.yml:1-107](). Frontend and TypeScript services utilize Turborepo workspace pruning (`turbo prune --scope=<app> --docker`) to extract only the minimal required package subgraphs before execution [apps/web/Dockerfile.web:21](), [apps/admin/Dockerfile.admin:21](), [apps/space/Dockerfile.space:21](), [apps/live/Dockerfile.live:21]().

### Multi-Stage Build Pipeline

```mermaid
graph TD
    subgraph "Workspace Isolation"
        base["base\n(node:22-alpine)"] --> builder["builder\n(turbo prune --docker)"]
        builder --> installer["installer\n(pnpm fetch & build)"]
    end

    subgraph "Serving & Runtime"
        installer -->|Static Assets| caddy_build["caddy-builder\n(xcaddy plugins)"]
        caddy_build -->|Production Binary| prod["production\n(Caddy Server / Node Runner)"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [apps/web/Dockerfile.web:1-128](), [apps/admin/Dockerfile.admin:1-129](), [apps/space/Dockerfile.space:1-114](), [apps/live/Dockerfile.live:1-85]()

### Frontend App Dockerfiles

Each frontend application follows a strict three-stage lifecycle:
1. **`builder`**: Installs Turborepo and isolates the target workspace using `turbo prune --scope=<app> --docker` [apps/web/Dockerfile.web:17-21](), [apps/admin/Dockerfile.admin:16-21](), [apps/space/Dockerfile.space:16-21](), [apps/live/Dockerfile.live:18-21]().
2. **`installer`**: Copies pruned dependency manifests, runs `pnpm fetch` against the offline cache store, and executes `pnpm turbo run build` with appropriate `VITE_*` build arguments [apps/web/Dockerfile.web:27-73](), [apps/admin/Dockerfile.admin:25-74](), [apps/space/Dockerfile.space:25-75](), [apps/live/Dockerfile.live:27-48]().
3. **`production` / `runner`**: Strips out build-only dependencies (such as Go compiler tools, `npm`, `esbuild`, and `tsgolint`) to minimize the runtime CVE attack surface before launching the production server [apps/web/Dockerfile.web:78-128](), [apps/space/Dockerfile.space:79-114](), [apps/live/Dockerfile.live:54-85]().

Sources: [apps/web/Dockerfile.web:1-128](), [apps/admin/Dockerfile.admin:1-129](), [apps/space/Dockerfile.space:1-114](), [apps/live/Dockerfile.live:1-85]()

---

## 2. Caddy Proxy Configuration and Security Hardening

Frontend applications (`web`, `admin`, `space`) and the edge gateway (`proxy`) rely on custom-built Caddy servers [apps/web/Dockerfile.web:78-128](), [apps/admin/Dockerfile.admin:80-128](), [apps/proxy/Dockerfile.ce:1-45](). 

### Custom Caddy Builds with `xcaddy`

The proxy containers compile Caddy from source using `xcaddy` to embed enterprise and rate-limiting extensions [apps/web/Dockerfile.web:80-81](), [apps/proxy/Dockerfile.ce:8-16]():
* `github.com/mholt/caddy-ratelimit` [apps/web/Dockerfile.web:81]()
* `github.com/caddy-dns/cloudflare` [apps/proxy/Dockerfile.ce:9]()
* `github.com/caddy-dns/digitalocean` [apps/proxy/Dockerfile.ce:10]()
* `github.com/mholt/caddy-l4` [apps/proxy/Dockerfile.ce:11]()
* `github.com/go-jose/go-jose/v3` and `v4` [apps/proxy/Dockerfile.ce:12-13]()

### CVE Remediation and Package Hygiene

To protect against critical supply-chain vulnerabilities in Go standard libraries and third-party modules, build scripts explicitly upgrade pinned versions (`golang.org/x/crypto`, `golang.org/x/net`, `golang.org/x/text`, `google.golang.org/grpc`, and `go.opentelemetry.io/otel`) during the `caddy-builder` phase [apps/web/Dockerfile.web:83-100](), [apps/proxy/Dockerfile.ce:18-26](). Furthermore, runtime runner stages remove unnecessary package managers (`npm`, `npx`) and compiler binaries (`esbuild`, `tsgolint`, `go`) to maintain strict container security [apps/live/Dockerfile.live:63-79](), [apps/space/Dockerfile.space:89-104]().

Sources: [apps/web/Dockerfile.web:78-128](), [apps/proxy/Dockerfile.ce:1-45]()

---

## 3. Supervisor Orchestration in All-in-One Deployments

In All-in-One (AIO) community deployments, all core services are packaged into a single container image and orchestrated using `supervisord` [deployments/aio/community/Dockerfile:1-100](), [deployments/aio/community/supervisor.conf:1-100]().

### Process Supervision Diagram

```mermaid
graph TD
    supervisord["supervisord\n(pid 1)"] --> migrator["program:migrator\n(docker-entrypoint-migrator.sh)"]
    supervisord --> api["program:api\n(docker-entrypoint-api.sh)"]
    supervisord --> space["program:space\n(react-router-serve)"]
    supervisord --> worker["program:worker\n(celery worker)"]
    supervisord --> beat["program:beat\n(celery beat)"]
    supervisord --> live["program:live\n(node /app/live/apps/live)"]
    supervisord --> proxy["program:proxy\n(caddy run)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [deployments/aio/community/supervisor.conf:1-100]()

### Supervisor Configuration Specifications

The `supervisor.conf` file manages priority, automatic restarts, and log redirection for each subsystem [deployments/aio/community/supervisor.conf:1-100]():

| Program Name | Working Directory | Command | Priority | Auto Restart |
|---|---|---|---|---|
| `migrator` | `/app/backend` | `./bin/docker-entrypoint-migrator.sh` | `10` | `unexpected` [deployments/aio/community/supervisor.conf:7-17]() |
| `space` | `/app/space/apps/space` | `./node_modules/.bin/react-router-serve ./build/server/index.js` | `15` | `true` [deployments/aio/community/supervisor.conf:20-31]() |
| `api` | `/app/backend` | `./bin/docker-entrypoint-api.sh` | `15` | `true` [deployments/aio/community/supervisor.conf:33-45]() |
| `worker` | `/app/backend` | `./bin/docker-entrypoint-worker.sh` | `20` | `true` [deployments/aio/community/supervisor.conf:48-59]() |
| `beat` | `/app/backend` | `./bin/docker-entrypoint-beat.sh` | `20` | `true` [deployments/aio/community/supervisor.conf:61-72]() |
| `live` | `/app` | `node /app/live/apps/live` | `20` | `true` [deployments/aio/community/supervisor.conf:75-86]() |
| `proxy` | `/app/proxy` | `caddy run --config /app/proxy/Caddyfile` | `20` | `true` [deployments/aio/community/supervisor.conf:89-100]() |

Sources: [deployments/aio/community/supervisor.conf:1-100]()

---

## 4. Docker Compose and Test Harness Topologies

Plane provides multi-container orchestration definitions for production (`docker-compose.yml`), local contributor environments (`docker-compose-local.yml`), and automated testing (`docker-compose-test.yml`).

### Ephemeral Testing Stack

The `docker-compose-test.yml` stack spins up isolated instances of PostgreSQL, Valkey, RabbitMQ, and MinIO with tmpfs-backed data directories, ensuring that test runs start from a clean slate [apps/api/tests/RUNNING_TESTS.md:1-60](), [docker-compose-test.yml:25-153]().

```mermaid
graph TD
    api_tests["api-tests\n(pytest service)"] -->|depends_on (healthy)| test_db["test-db\n(postgres:15.7-alpine)"]
    api_tests -->|depends_on (healthy)| test_redis["test-redis\n(valkey/valkey:7.2.11-alpine)"]
    api_tests -->|depends_on (healthy)| test_mq["test-mq\n(rabbitmq:3.13.6)"]
    api_tests -->|depends_on (healthy)| test_minio["test-minio\n(pgsty/silo)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [docker-compose-test.yml:25-153]()

Sources: [docker-compose.yml:1-172](), [docker-compose-local.yml:1-151](), [docker-compose-test.yml:1-156](), [apps/api/tests/RUNNING_TESTS.md:1-82]()

---

# Page: Self-Hosting Guide

# Self-Hosting Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.env.example](apps/api/.env.example)
- [apps/api/plane/settings/common.py](apps/api/plane/settings/common.py)
- [apps/api/plane/settings/redis.py](apps/api/plane/settings/redis.py)
- [apps/api/plane/tests/unit/settings/test_num_proxies.py](apps/api/plane/tests/unit/settings/test_num_proxies.py)
- [apps/api/plane/tests/unit/settings/test_storage_credentials.py](apps/api/plane/tests/unit/settings/test_storage_credentials.py)
- [apps/api/plane/tests/unit/utils/test_redis.py](apps/api/plane/tests/unit/utils/test_redis.py)
- [deployments/aio/community/README.md](deployments/aio/community/README.md)
- [deployments/aio/community/build.sh](deployments/aio/community/build.sh)
- [deployments/aio/community/start.sh](deployments/aio/community/start.sh)
- [deployments/aio/community/variables.env](deployments/aio/community/variables.env)
- [deployments/cli/community/README.md](deployments/cli/community/README.md)
- [deployments/cli/community/build.yml](deployments/cli/community/build.yml)
- [deployments/cli/community/docker-compose.yml](deployments/cli/community/docker-compose.yml)
- [deployments/cli/community/install.sh](deployments/cli/community/install.sh)
- [deployments/cli/community/migration-0.13-0.14.sh](deployments/cli/community/migration-0.13-0.14.sh)
- [deployments/cli/community/restore-airgapped.sh](deployments/cli/community/restore-airgapped.sh)
- [deployments/cli/community/restore.sh](deployments/cli/community/restore.sh)
- [deployments/cli/community/variables.env](deployments/cli/community/variables.env)
- [deployments/swarm/community/swarm.sh](deployments/swarm/community/swarm.sh)
- [setup.sh](setup.sh)

</details>



This page covers production self-hosting of Plane's community edition: obtaining release artifacts, running the CLI installer, configuring environment variables, deploying via Docker Compose or the All-In-One (AIO) container image, and performing operational tasks such as backups and air-gapped restores.

For internal container architecture and proxy routing, see [Docker Images and Proxy](#6.3). For a complete reference of all environment variables and instance settings, see [Environment Configuration](#6.5).

---

## Deployment Methods

Plane's community edition supports three primary production deployment methods:

| Deployment Method | Primary Artifact / Script | Target Environment |
|-------------------|--------------------------|---------------------|
| **Docker Compose via CLI Installer** | `install.sh` + `docker-compose.yml` | Single-host server or cloud VM (AWS EC2, etc.) |
| **Docker Swarm** | `swarm.sh` | Multi-node replicated container orchestration |
| **All-in-One (AIO) Image** | `makeplane/plane-aio-community` container | Single-container footprint with external backing services |

Sources: [deployments/cli/community/install.sh:1-20](), [deployments/swarm/community/swarm.sh:1-20](), [deployments/aio/community/README.md:1-15]()

---

## Service Topology and Compose Architecture

The standard self-hosted stack uses Docker Compose `[deployments/cli/community/docker-compose.yml:70-226]()` to orchestrate web frontends, backend workers, and supporting infrastructure.

### Runtime Service Architecture

```mermaid
graph TD
    subgraph "ProxyLayer"
        proxy["proxy\n(makeplane/plane-proxy)\nCaddy"]
    end

    subgraph "ApplicationLayer"
        web["web\n(makeplane/plane-frontend)\nPort 3000"]
        admin["admin\n(makeplane/plane-admin)\nPort 3000"]
        space["space\n(makeplane/plane-space)\nPort 3000"]
        live["live\n(makeplane/plane-live)\nPort 3000"]
        api["api\n(makeplane/plane-backend)\n./bin/docker-entrypoint-api.sh"]
        worker["worker\n(makeplane/plane-backend)\n./bin/docker-entrypoint-worker.sh"]
        beat["beat-worker\n(makeplane/plane-backend)\n./bin/docker-entrypoint-beat.sh"]
        migrator["migrator\n(makeplane/plane-backend)\n./bin/docker-entrypoint-migrator.sh"]
    end

    subgraph "InfrastructureLayer"
        db["plane-db\n(postgres:15.7-alpine)"]
        redis["plane-redis\n(valkey:7.2.11-alpine)"]
        mq["plane-mq\n(rabbitmq:3.13.6-management-alpine)"]
        minio["plane-minio\n(silo:RELEASE.2026-09-16)"]
    end

    proxy -->|"/*"| web
    proxy -->|"/god-mode/*"| admin
    proxy -->|"/spaces/*"| space
    proxy -->|"/live/*"| live
    proxy -->|"/api/*"| api

    api --> db
    api --> redis
    api --> mq
    api --> minio

    worker --> mq
    beat --> mq
    migrator --> db
    live --> redis
```

Sources: [deployments/cli/community/docker-compose.yml:70-226]()

---

## Environment Configuration and Security Controls

Production deployments rely on persistent environment files (`plane.env` or `variables.env`) `[deployments/cli/community/variables.env:1-112]()`. 

### Secret Key Validation and Security

The Django backend enforces strict security checks on startup (`[apps/api/plane/settings/common.py:31-49]()`). If `SECRET_KEY` is omitted or set to a known placeholder value (such as `change-this-key-on-deployment` or legacy test keys in `_INSECURE_SECRET_KEYS`), the application emits a critical log warning about session forgery and CSRF bypass vulnerabilities.

```python
_INSECURE_SECRET_KEYS = {
    "60gp0byfz2dvffa45cxl20p1scy9xbpf6d8c5y0geejgkyp1b5",
    "change-this-key-on-deployment",
}
```

### Proxy and Rate-Limiting Configuration

Client IP rate-limiting relies on correct proxy forwarding headers (`[apps/api/plane/settings/common.py:154-160]()`). Operators can configure `NUM_PROXIES` and `TRUSTED_PROXIES` in `variables.env` `[deployments/cli/community/variables.env:51-54](), [deployments/cli/community/variables.env:96-99]()`:
- `NUM_PROXIES`: Number of reverse proxy hops in front of the API (e.g., `1` for the bundled Caddy proxy).
- `TRUSTED_PROXIES`: CIDR ranges or `private_ranges` trusted for `X-Forwarded-For` evaluation.

Sources: [apps/api/plane/settings/common.py:31-82](), [deployments/cli/community/variables.env:1-112]()

---

## All-in-One (AIO) Container Image

The All-in-One image (`makeplane/plane-aio-community`) packs all web apps, API servers, background workers, and Caddy proxy into a single container managed by `supervisord` `[deployments/aio/community/README.md:1-15]()`.

### Startup Validation (`start.sh`)

Before launching supervisor services, the AIO entrypoint script `[deployments/aio/community/start.sh:25-46]()` verifies required environment variables (`DOMAIN_NAME`, `DATABASE_URL`, `REDIS_URL`, `AMQP_URL`, and object storage parameters) and rejects insecure secret defaults (`[deployments/aio/community/start.sh:86-118]()`).

**Diagram: AIO Startup and Validation Flow**

```mermaid
sequenceDiagram
    participant S as start.sh
    participant E as plane.env
    participant SUP as supervisord
    participant APP as Plane Services

    S->>S: check_required_env()
    S->>S: check_secrets()
    Note over S: Validates SECRET_KEY & LIVE_SERVER_SECRET_KEY
    S->>E: update_env_file()
    S->>SUP: exec supervisord -c supervisor.conf
    SUP->>APP: Spawn migrator (one-off)
    SUP->>APP: Spawn api, space, admin, live, proxy
```

Sources: [deployments/aio/community/start.sh:25-135](), [deployments/aio/community/README.md:19-46]()

---

## Backup and Air-Gapped Restore Operations

Operational recovery scripts handle volume snapshots and data restoration for air-gapped or single-host environments `[deployments/cli/community/restore-airgapped.sh:47-179]()`.

### Restoration Process Flow

The restore script `[deployments/cli/community/restore-airgapped.sh:180-190]()` validates that Docker Compose services are stopped, extracts backup tarballs (`pgdata.tar.gz`, `redisdata.tar.gz`, `uploads.tar.gz`, `rabbitmq_data.tar.gz`), and safely swaps directories with transactional rollback guarantees (`[deployments/cli/community/restore-airgapped.sh:23-45]()`).

**Diagram: Air-Gapped Restore Flow**

```mermaid
sequenceDD
    participant Script as restore-airgapped.sh
    participant Tar as Backup Archives
    participant Data as $AIRGAPPED_INSTALL_PATH/data

    Script->>Script: Check compose service status (must be stopped)
    Script->>Tar: Extract *.tar.gz into temporary staging
    Tar->>Data: Unpack pgdata, redisdata, uploads, rabbitmq_data
    Script->>Data: replaceDir() with trap rollback handler
    Data->>Data: Map pgdata -> db, uploads -> minio/uploads
    Script->>Data: chown -R CURRENT_USER_ID:CURRENT_GROUP_ID
```

Sources: [deployments/cli/community/restore-airgapped.sh:23-179]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.env.example](apps/api/.env.example)
- [apps/api/plane/license/api/views/__init__.py](apps/api/plane/license/api/views/__init__.py)
- [apps/api/plane/license/api/views/configuration.py](apps/api/plane/license/api/views/configuration.py)
- [apps/api/plane/license/management/commands/configure_instance.py](apps/api/plane/license/management/commands/configure_instance.py)
- [apps/api/plane/license/urls.py](apps/api/plane/license/urls.py)
- [apps/api/plane/settings/common.py](apps/api/plane/settings/common.py)
- [apps/api/plane/settings/redis.py](apps/api/plane/settings/redis.py)
- [apps/api/plane/tests/unit/settings/test_num_proxies.py](apps/api/plane/tests/unit/settings/test_num_proxies.py)
- [apps/api/plane/tests/unit/utils/test_redis.py](apps/api/plane/tests/unit/utils/test_redis.py)
- [apps/api/plane/utils/instance_config_variables/__init__.py](apps/api/plane/utils/instance_config_variables/__init__.py)
- [apps/api/plane/utils/instance_config_variables/core.py](apps/api/plane/utils/instance_config_variables/core.py)
- [apps/api/plane/utils/instance_config_variables/extended.py](apps/api/plane/utils/instance_config_variables/extended.py)
- [deployments/aio/community/README.md](deployments/aio/community/README.md)
- [deployments/aio/community/start.sh](deployments/aio/community/start.sh)
- [deployments/aio/community/variables.env](deployments/aio/community/variables.env)
- [deployments/cli/community/README.md](deployments/cli/community/README.md)
- [deployments/cli/community/build.yml](deployments/cli/community/build.yml)
- [deployments/cli/community/docker-compose.yml](deployments/cli/community/docker-compose.yml)
- [deployments/cli/community/variables.env](deployments/cli/community/variables.env)
- [packages/services/src/instance/instance.service.ts](packages/services/src/instance/instance.service.ts)
- [packages/types/src/instance/email.ts](packages/types/src/instance/email.ts)

</details>



This page documents the environment variables, instance configuration variables, secrets, and settings management architecture utilized across the Plane monorepo. It details how infrastructure services, the Django backend (`apps/api/plane/settings/common.py`), and background components consume environment variables, secure sensitive keys, and initialize runtime configuration states via database-backed instance settings.

---

## Purpose and Scope

Plane manages runtime configuration through a tiered model:
1. **Infrastructure & Deployment Environment Files (`.env`, `variables.env`)**: Static or container-injected variables configuring database endpoints, caching, message queues, and reverse proxy bindings [deployments/cli/community/docker-compose.yml:1-69](), [deployments/cli/community/variables.env:1-112]().
2. **Django Settings (`apps/api/plane/settings/common.py`)**: Core application parameters, security guardrails, allowlists, and throttling rules [apps/api/settings/common.py:31-164]().
3. **Database-Backed Instance Configuration (`InstanceConfiguration`)**: Dynamic runtime flags and administrative variables loaded from environment variables via management commands (`configure_instance.py`) or updated through the Admin console [apps/api/plane/license/management/commands/configure_instance.py:16-40](), [apps/api/plane/utils/instance_config_variables/core.py:8-243]().

---

## Environment File Layout and Initialization

The deployment toolchain uses structured environment files. Root orchestrators and CLI tooling (`setup.sh`, `start.sh`) manage initialization and runtime validation.

| File Path | Consumed By / Context |
|---|---|
| `deployments/cli/community/docker-compose.yml` | Docker Compose templates referencing shared anchor blocks (`*db-env`, `*redis-env`, `*app-env`) [deployments/cli/community/docker-compose.yml:1-69]() |
| `deployments/cli/community/variables.env` | Default template for self-hosted CLI deployments |
| `deployments/aio/community/variables.env` | All-In-One (AIO) community container environment defaults [deployments/aio/community/variables.env:1-79]() |
| `apps/api/.env.example` | Backend development template [apps/api/.env.example:1-85]() |

During startup in All-In-One environments, `deployments/aio/community/start.sh` validates required environment variables (`DOMAIN_NAME`, `DATABASE_URL`, `REDIS_URL`, `AMQP_URL`) and ensures cryptographic secrets are explicitly set rather than using known placeholders [deployments/aio/community/start.sh:25-118]().

**Sources:** [deployments/cli/community/docker-compose.yml:1-69](), [deployments/aio/community/start.sh:25-118]()

---

## Core Settings and Security Enforcement

The Django settings module (`apps/api/plane/settings/common.py`) applies strict security checks on critical environment variables at startup.

### Cryptographic Secrets and Insecure Key Protection
`SECRET_KEY` is retrieved from `os.environ`. If omitted, it falls back to a random cryptographic key via `get_random_secret_key()` [apps/api/plane/settings/common.py:31-33](). To prevent security vulnerabilities (such as GHSA-cmwv-pjmw-8483), the system checks against a set of known insecure or default placeholder keys (`_INSECURE_SECRET_KEYS`) [apps/api/plane/settings/common.py:38-41](). If a matched placeholder is detected, a critical log is emitted:

```python
_INSECURE_SECRET_KEYS = {
    "60gp0byfz2dvffa45cxl20p1scy9xbpf6d8c5y0geejgkyp1b5",  # old publicly-known default
    "change-this-key-on-deployment",  # placeholder shipped in community templates
}
```
[apps/api/plane/settings/common.py:38-49]()

### Webhook & SSRF Security Controls
Webhook dispatching and link crawling are governed by IP and domain allowlists/blocklists to mitigate Server-Side Request Forgery (SSRF):
- `WEBHOOK_ALLOWED_IPS`: Parsed into active `ipaddress.ip_network` objects, allowing internal CIDR ranges or specific IPs even when resolving to private networks [apps/api/plane/settings/common.py:57-70]().
- `WEBHOOK_ALLOWED_HOSTS`: Comma-separated hostnames bypassing private IP checks (e.g., container or Kubernetes service names) [apps/api/plane/settings/common.py:71-81]().
- `WEBHOOK_DISALLOWED_DOMAINS`: Domains explicitly blocked from webhook targets [apps/api/plane/settings/common.py:83-92]().

**Sources:** [apps/api/plane/settings/common.py:31-92]()

---

## Infrastructure and Service Variables

Environment variables are shared across backend services via YAML anchors in `docker-compose.yml` (`&app-env`, `&db-env`, `&redis-env`, `&minio-env`) [deployments/cli/community/docker-compose.yml:1-69]().

### Redis and TLS Settings
Redis connections parse `REDIS_URL`. Secure connections (`rediss://`) evaluate TLS parameters via `_redis_ssl_kwargs()` in `apps/api/plane/settings/common.py` and are tested extensively in `apps/api/plane/tests/unit/utils/test_redis.py`:

```mermaid
graph TD
    subgraph "Environment Space"
        env_url["REDIS_URL='rediss://...'"]
        env_req["REDIS_SSL_CERT_REQS"]
        env_ca["REDIS_SSL_CA_CERTS"]
    end

    subgraph "Code Entity Space"
        ssl_fn["_redis_ssl_kwargs()"]
        redis_inst["redis_instance()"]
        pool["redis.ConnectionPool"]
    end

    env_url -->|"Parsed by"| redis_inst
    env_req -->|"Maps to"| ssl_fn
    env_ca -->|"Binds path"| ssl_fn
    ssl_fn -->|"Passes kwargs"| redis_inst
    redis_inst -->|"Instantiates"| pool
```

**Sources:** [apps/api/plane/settings/common.py:198-213](), [apps/api/plane/settings/redis.py:9-17](), [apps/api/plane/tests/unit/utils/test_redis.py:26-61]()

---

## Instance Configuration Management

Dynamic features (such as OAuth providers, authentication toggles, and SMTP integration) are seeded into the database from environment variables using the `configure_instance` management command [apps/api/plane/license/management/commands/configure_instance.py:16-40]().

### Data Flow for Instance Configuration

```mermaid
graph TD
    subgraph "Environment Space"
        os_env["os.environ"]
        core_vars["instance_config_variables\n(apps/api/plane/utils/instance_config_variables/core.py)"]
    end

    subgraph "Code Entity Space"
        cmd["Command.handle()\n(configure_instance.py)"]
        encrypt["encrypt_data()\n(encryption.py)"]
        db_model["InstanceConfiguration\n(Model)"]
    end

    os_env -->|"Read by"| core_vars
    core_vars -->|"Iterated by"| cmd
    cmd -->|"Check is_encrypted"| encrypt
    encrypt -->|"Encrypted value"| db_model
    cmd -->|"Plain value"| db_model
```

### Configuration Variable Categories
The dictionary collections defined in `apps/api/plane/utils/instance_config_variables/core.py` group instance settings into specific administrative categories:

| Category | Key Examples | Encryption Status |
|---|---|---|
| `AUTHENTICATION` | `ENABLE_SIGNUP`, `ENABLE_EMAIL_PASSWORD`, `ENABLE_MAGIC_LINK_LOGIN` | Plain (`is_encrypted: false`) [apps/api/plane/utils/instance_config_variables/core.py:8-27]() |
| `WORKSPACE_MANAGEMENT` | `DISABLE_WORKSPACE_CREATION` | Plain [apps/api/plane/utils/instance_config_variables/core.py:29-36]() |
| `GOOGLE` / `GITHUB` / `GITLAB` / `GITEA` | `IS_GOOGLE_ENABLED`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Client Secrets are encrypted (`is_encrypted: true`) [apps/api/plane/utils/instance_config_variables/core.py:38-163]() |
| `SMTP` | `ENABLE_SMTP`, `EMAIL_HOST`, `EMAIL_HOST_PASSWORD`, `EMAIL_PORT` | `EMAIL_HOST_PASSWORD` is encrypted [apps/api/plane/utils/instance_config_variables/core.py:165-214]() |
| `AI` | `LLM_API_KEY`, `LLM_PROVIDER`, `LLM_MODEL`, `GPT_ENGINE` | `LLM_API_KEY` is encrypted [apps/api/plane/utils/instance_config_variables/core.py:216-242]() |

**Sources:** [apps/api/plane/utils/instance_config_variables/core.py:1-244](), [apps/api/plane/license/management/commands/configure_instance.py:1-40]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/api/plane/api/urls/cycle.py](apps/api/plane/api/urls/cycle.py)
- [apps/api/plane/api/views/asset.py](apps/api/plane/api/views/asset.py)
- [apps/api/plane/api/views/cycle.py](apps/api/plane/api/views/cycle.py)
- [apps/api/plane/api/views/issue.py](apps/api/plane/api/views/issue.py)
- [apps/api/plane/api/views/module.py](apps/api/plane/api/views/module.py)
- [apps/api/plane/app/views/asset/base.py](apps/api/plane/app/views/asset/base.py)
- [apps/api/plane/app/views/asset/v2.py](apps/api/plane/app/views/asset/v2.py)
- [apps/api/plane/app/views/issue/link.py](apps/api/plane/app/views/issue/link.py)
- [apps/api/plane/app/views/issue/subscriber.py](apps/api/plane/app/views/issue/subscriber.py)
- [apps/api/plane/db/models/asset.py](apps/api/plane/db/models/asset.py)
- [apps/api/plane/settings/storage.py](apps/api/plane/settings/storage.py)
- [apps/api/plane/space/views/asset.py](apps/api/plane/space/views/asset.py)
- [apps/api/plane/tests/contract/api/test_api_write_roles.py](apps/api/plane/tests/contract/api/test_api_write_roles.py)
- [apps/api/plane/tests/contract/api/test_external_api_guest_issue_visibility.py](apps/api/plane/tests/contract/api/test_external_api_guest_issue_visibility.py)
- [apps/api/plane/tests/contract/api/test_generic_asset.py](apps/api/plane/tests/contract/api/test_generic_asset.py)
- [apps/api/plane/tests/contract/api/test_generic_asset_project_scope.py](apps/api/plane/tests/contract/api/test_generic_asset_project_scope.py)
- [apps/api/plane/tests/contract/api/test_work_item_link_relation_project_scope.py](apps/api/plane/tests/contract/api/test_work_item_link_relation_project_scope.py)
- [apps/api/plane/tests/contract/app/test_asset_role_scope_app.py](apps/api/plane/tests/contract/app/test_asset_role_scope_app.py)
- [apps/api/plane/tests/contract/app/test_issue_id_project_scope_app.py](apps/api/plane/tests/contract/app/test_issue_id_project_scope_app.py)
- [apps/api/plane/tests/contract/app/test_space_asset_comment_scope_app.py](apps/api/plane/tests/contract/app/test_space_asset_comment_scope_app.py)
- [apps/api/plane/tests/contract/app/test_space_asset_mutation_scope_app.py](apps/api/plane/tests/contract/app/test_space_asset_mutation_scope_app.py)
- [apps/api/plane/tests/contract/app/test_static_asset_disposition_app.py](apps/api/plane/tests/contract/app/test_static_asset_disposition_app.py)
- [apps/api/plane/tests/contract/app/test_workspace_asset_routes_project_scope_app.py](apps/api/plane/tests/contract/app/test_workspace_asset_routes_project_scope_app.py)
- [apps/api/plane/tests/unit/settings/__init__.py](apps/api/plane/tests/unit/settings/__init__.py)
- [apps/api/plane/tests/unit/settings/test_storage.py](apps/api/plane/tests/unit/settings/test_storage.py)
- [apps/api/plane/tests/unit/views/test_issue_link.py](apps/api/plane/tests/unit/views/test_issue_link.py)

</details>



This page provides a reference for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Plane repository. It connects natural language product features and user-facing terminology to their precise backend models, frontend components, and architectural services.

## Core Domain Entities

The following table defines the primary data models used to organize work, projects, and users within the Plane platform.

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Work Item / Issue** | The fundamental unit of task tracking containing metadata such as states, priorities, assignees, and comments. | `Issue` [[apps/api/plane/api/views/issue.py:1-71]()], `IssueLink` [[apps/api/plane/app/views/issue/link.py:20-29]()] |
| **Cycle** | A time-bound container for work items, typically used for sprint planning and progress burn-down tracking. | `Cycle` [[apps/api/plane/api/views/cycle.py:39-40]()], `CycleIssue` [[apps/api/plane/api/views/cycle.py:40-41]()] |
| **Module** | A logical grouping of work items to represent milestones, releases, or epics within a project. | `Module` [[apps/api/plane/api/views/module.py:31-35]()], `ModuleIssue` [[apps/api/plane/api/views/module.py:35-36]()] |
| **State** | The workflow stage of a work item (e.g., "Backlog", "Todo", "In Progress", "Done"), mapped to state groups. | `State`, `StateGroup` [[apps/api/plane/api/views/issue.py:70-83]()] |
| **Workspace** | The top-level administrative boundary encompassing multiple projects, members, and organization settings. | `Workspace` [[apps/api/plane/api/views/asset/v2.py:22-22]()] |
| **Project** | A container within a workspace where work items, cycles, modules, views, and pages reside. | `Project` [[apps/api/plane/api/views/issue.py:70-78]()] |

Sources: [[apps/api/plane/api/views/issue.py:1-83](), [apps/api/plane/api/views/cycle.py:39-48](), [apps/api/plane/api/views/module.py:31-41]()]

### Entity Relationship Diagram

The following entity relationship diagram maps core domain concepts to Django database models.

```mermaid
erDiagram
    WORKSPACE ||--o{ PROJECT : "contains"
    PROJECT ||--o{ ISSUE : "tracks"
    PROJECT ||--o{ CYCLE : "schedules"
    PROJECT ||--o{ MODULE : "categorizes"
    ISSUE ||--o{ ISSUE_LINK : "has"
    ISSUE ||--o{ FILE_ASSET : "attaches"
    
    WORKSPACE {
        uuid id "PK"
        string slug "slug"
    }
    
    PROJECT {
        uuid id "PK"
        uuid workspace_id "FK"
        string identifier "identifier"
    }
    
    ISSUE {
        uuid id "PK"
        uuid project_id "FK"
        string name "name"
        int sequence_id "sequence_id"
    }
    
    CYCLE {
        uuid id "PK"
        uuid project_id "FK"
        string name "name"
    }
    
    MODULE {
        uuid id "PK"
        uuid project_id "FK"
        string name "name"
    }
```
Sources: [[apps/api/plane/api/views/issue.py:70-83](), [apps/api/plane/api/views/cycle.py:39-47](), [apps/api/plane/api/views/module.py:31-41]()]

---

## Editor & Collaboration Jargon

Terms and architectural components related to rich-text authoring and real-time collaborative editing.

*   **`EditorRefApi`**: A custom imperative handle exposed by editor components to let parent widgets control the editor instance programmatically (e.g., clearing content, focusing, inserting nodes).
*   **`FileAsset`**: The backend model managing uploaded files, attachments, and profile/cover media, integrated with S3 presigned URLs.
    *   Implementation: [[apps/api/plane/api/views/asset/v2.py:22-22](), [apps/api/plane/settings/storage.py:22-26]()]
*   **Hocuspocus / Live Server**: An Express-based real-time server that coordinates WebSockets and Yjs CRDT document synchronization.

Sources: [[apps/api/plane/api/views/asset/v2.py:22-28](), [apps/api/plane/settings/storage.py:22-38]()]

### Editor Collaboration Flow Diagram

The following diagram illustrates how user input flows from React components through Tiptap and Yjs to the live collaboration server.

```mermaid
sequenceDiagram
    participant User as "React UI"
    participant Hook as "useEditor"
    participant Tiptap as "Tiptap Core"
    participant Yjs as "Y.Doc CRDT"
    participant LiveServer as "Hocuspocus Live Server"

    User->>Hook: "Type content"
    Hook->>Tiptap: "dispatch transaction"
    Tiptap->>Yjs: "update state vector"
    Yjs-->>LiveServer: "WebSocket binary sync"
    LiveServer-->>Yjs: "Broadcast update"
```
Sources: [[apps/api/plane/api/views/issue.py:1-71](), [apps/api/plane/app/views/asset/base.py:1-25]()]

---

## Technical Abbreviations & Infrastructure

| Abbreviation | Full Term | Context in Plane |
| :--- | :--- | :--- |
| **AIO** | All-In-One | A unified Docker image bundling all services (Web, API, Worker, Redis, Postgres) for single-container deployments. |
| **DRF** | Django REST Framework | The toolkit utilized for structuring the backend Python API endpoints. |
| **CRDT** | Conflict-free Replicated Data Type | The underlying mathematical structure used by Yjs for real-time concurrent editing. |
| **SWR** | Stale-While-Revalidate | Data fetching strategy used across frontend views. |
| **MobX** | MobX | State management library used for complex reactive state stores in shared packages. |

Sources: [[README.md:31-47](), [CONTRIBUTING.md:35-46]()]

---

## Codebase Structure Terms

*   **`apps/api`**: The core Django application managing database models, background tasks, and REST APIs. [[CONTRIBUTING.md:51-51]()]
*   **`apps/web`**: The main React-based frontend application for project management. [[README.md:73-77]()]
*   **`apps/admin`**: The administrative console for instance setup and configuration (God mode). [[README.md:46-46]()]
*   **`apps/space`**: The public-facing client interface for deploy boards and external shared spaces. [[apps/api/plane/space/views/asset.py:19-21]()]
*   **`packages/`**: Shared monorepo packages including design systems (`propel`), i18n, types, and rich text editors.

Sources: [[CONTRIBUTING.md:49-52](), [apps/api/plane/space/views/asset.py:19-21]()]