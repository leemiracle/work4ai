<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · page 1 Introduction to Plane · fetched 2026-11-19 -->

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

