<!-- source: DeepWiki mcp.deepwiki.com · repo onlook-dev/onlook · page 2 Monorepo Architecture · fetched 2026-11-19 -->

# Monorepo Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/.env.example](apps/web/client/.env.example)
- [apps/web/client/package.json](apps/web/client/package.json)
- [apps/web/client/src/env.ts](apps/web/client/src/env.ts)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/models/package.json](packages/models/package.json)

</details>



## Purpose and Scope

This document describes Onlook's monorepo architecture, including the workspace organization, package manager configuration, and build orchestration strategy. It provides an overview of how the codebase is structured as a single repository containing multiple packages and applications managed by Bun workspaces.

For detailed information about specific build scripts and workspace configurations, see [Workspace Structure & Build Scripts](#2.1). For documentation on individual shared packages and their APIs, see [Shared Packages](#2.2). For the UI component library architecture, see [UI Components & Design System](#2.3).

## Monorepo Structure

Onlook uses a monorepo approach to manage multiple interconnected packages and applications within a single repository. The root package `@onlook/repo` orchestrates workspace management through Bun's native workspace support.

The monorepo contains three primary categories of code:

| Category | Location | Purpose |
|----------|----------|---------|
| **Applications** | `apps/*`, `apps/web/*` | End-user facing applications (web client, admin dashboard) |
| **Packages** | `packages/*` | Shared libraries and infrastructure (UI, models, utilities, AI) |
| **Tooling** | `tooling/*` | Development tools and build utilities |
| **Documentation** | `docs/` | Fumadocs-based documentation site |

**Sources:** [package.json:13-19]()

### Workspace Declaration

The workspace configuration is defined in the root `package.json`:

```json
"workspaces": [
    "packages/*",
    "apps/*",
    "tooling/*",
    "apps/web/*",
    "docs"
]
```

This glob-based pattern allows Bun to automatically discover and link packages across the monorepo. The `apps/web/*` pattern provides additional workspace nesting for web-specific sub-packages.

**Sources:** [package.json:13-19]()

## Workspace Organization Diagram

```mermaid
graph TB
    ROOT["@onlook/repo<br/>(Root Package)"]
    
    subgraph "apps/*"
        WEB["@onlook/web-client<br/>(Next.js Web Application)"]
        ADMIN["@onlook/admin<br/>(Admin Dashboard)"]
        BACKEND["@onlook/backend<br/>(Backend Services)"]
    end
    
    subgraph "apps/web/*"
        WEB_CORE["@onlook/web/*<br/>(Web Sub-packages)"]
    end
    
    subgraph "packages/*"
        UI["@onlook/ui<br/>(Component Library)"]
        MODELS["@onlook/models<br/>(Data Models)"]
        AI["@onlook/ai<br/>(AI Integration)"]
        DB["@onlook/db<br/>(Database Layer)"]
        UTILS["@onlook/utils<br/>(Shared Utilities)"]
    end
    
    subgraph "tooling/*"
        ESLINT["@onlook/eslint<br/>(Linting Config)"]
        SCRIPTS["@onlook/scripts<br/>(Build Scripts)"]
    end
    
    DOCS["@onlook/docs<br/>(Documentation Site)"]
    
    ROOT --> WEB
    ROOT --> ADMIN
    ROOT --> BACKEND
    ROOT --> WEB_CORE
    ROOT --> UI
    ROOT --> MODELS
    ROOT --> AI
    ROOT --> DB
    ROOT --> UTILS
    ROOT --> ESLINT
    ROOT --> SCRIPTS
    ROOT --> DOCS
    
    WEB --> UI
    WEB --> MODELS
    WEB --> AI
    WEB --> DB
    WEB --> UTILS
    
    ADMIN --> DB
    ADMIN --> UI
    
    BACKEND --> DB
    BACKEND --> MODELS
    
    DOCS --> UI
    
    AI --> MODELS
    UI --> UTILS
```

**Diagram: Workspace hierarchy and package dependencies**

This diagram shows the monorepo's workspace structure with the root `@onlook/repo` package coordinating all workspaces. Application packages (`apps/*`) depend on shared packages (`packages/*`) for common functionality, while tooling packages provide development infrastructure. The nested `apps/web/*` workspace allows for additional modularization of the web client.

**Sources:** [package.json:13-19]()

## Bun Package Manager

Onlook uses Bun as its package manager and build orchestrator, specified via the `packageManager` field:

```json
"packageManager": "bun@1.3.1"
```

Bun provides several advantages for the monorepo architecture:

| Feature | Benefit |
|---------|---------|
| **Native Workspace Support** | Automatic package linking and dependency resolution across workspaces |
| **Fast Installation** | Significantly faster than npm/yarn for dependency installation |
| **Built-in Test Runner** | Integrated testing without additional dependencies |
| **TypeScript Execution** | Direct execution of TypeScript without compilation step |
| **Filter Flag** | Selective command execution across workspaces using `--filter` |

**Sources:** [package.json:55]()

### Filter-Based Command Execution

The root `package.json` defines scripts that use Bun's `--filter` flag to target specific workspaces:

```bash
bun --filter @onlook/web dev              # Run dev script in web client only
bun --filter @onlook/docs dev             # Run dev script in docs site only
bun --filter '*' test                      # Run test script in all workspaces
bun --filter @onlook/web-client typecheck # Run typecheck in web client only
```

This allows for precise control over which packages execute commands, enabling parallel builds and selective testing.

**Sources:** [package.json:20-43]()

## Build Orchestration

### Primary Build Commands

The monorepo defines a set of root-level scripts that orchestrate builds across the workspace:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `bun --filter @onlook/web build:client` | Build the web client application |
| `start` | `bun --filter @onlook/web start:client` | Start the built web client |
| `dev` | `bun --filter @onlook/web dev` | Run web client in development mode |
| `test` | `bun --filter '*' test` | Run tests across all packages |
| `docs` | `bun --filter @onlook/docs dev` | Run documentation site in dev mode |
| `dev:admin` | `bun --filter @onlook/admin dev` | Run admin dashboard in dev mode |

**Sources:** [package.json:20-27]()

### Database Management Scripts

Database operations are centralized through dedicated scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| `db:gen` | `bun --filter @onlook/db db:gen` | Generate database types and schemas |
| `db:push` | `cd packages/db && bun db:push` | Push schema changes to database |
| `db:seed` | `cd packages/db && bun db:seed` | Seed database with initial data |
| `db:migrate` | `cd packages/db && bun db:migrate` | Run database migrations |
| `db:reset` | `cd apps/backend && bun run reset` | Reset database to clean state |

**Sources:** [package.json:28-32]()

### Development Workflow Scripts

Additional scripts support development workflows:

| Script | Command | Purpose |
|--------|---------|---------|
| `format` | `bun --filter '*' format` | Format code across all packages |
| `lint` | `bun --filter '*' lint` | Lint code across all packages |
| `typecheck` | `bun --filter @onlook/web-client typecheck` | Type-check web client |
| `clean` | `git clean -xdf node_modules` | Clean root node_modules |
| `clean:workspaces` | `bun --filter '*' clean` | Clean all workspace node_modules |
| `setup:env` | `cd packages/scripts && bun run start` | Setup environment variables |

**Sources:** [package.json:33-38]()

### Docker Orchestration Scripts

For containerized deployment, Docker Compose commands are provided:

| Script | Command | Purpose |
|--------|---------|---------|
| `docker:build` | `docker compose build` | Build Docker images |
| `docker:up` | `docker compose up -d` | Start containers in detached mode |
| `docker:down` | `docker compose down` | Stop and remove containers |
| `docker:logs` | `docker compose logs -f` | Follow container logs |
| `docker:restart` | `docker compose down && docker compose up -d --build` | Rebuild and restart containers |

**Sources:** [package.json:39-43]()

## Package Dependency Flow

```mermaid
graph LR
    subgraph "Application Layer"
        WEB["@onlook/web-client"]
        ADMIN["@onlook/admin"]
        BACKEND["@onlook/backend"]
        DOCS["@onlook/docs"]
    end
    
    subgraph "Shared Infrastructure Layer"
        UI["@onlook/ui"]
        AI["@onlook/ai"]
        MODELS["@onlook/models"]
        DB["@onlook/db"]
        UTILS["@onlook/utils"]
    end
    
    subgraph "Tooling Layer"
        ESLINT["@onlook/eslint"]
        SCRIPTS["@onlook/scripts"]
    end
    
    WEB --> UI
    WEB --> AI
    WEB --> MODELS
    WEB --> DB
    
    ADMIN --> UI
    ADMIN --> DB
    
    BACKEND --> DB
    BACKEND --> MODELS
    
    DOCS --> UI
    
    AI --> MODELS
    UI --> UTILS
    
    WEB -.uses.-> ESLINT
    ADMIN -.uses.-> ESLINT
    BACKEND -.uses.-> ESLINT
    DOCS -.uses.-> ESLINT
```

**Diagram: Package dependency relationships across the monorepo**

This diagram illustrates the layered architecture of the monorepo. Application packages in the top layer depend on shared infrastructure packages, which may have internal dependencies. Tooling packages like `@onlook/eslint` are used (dotted lines) by application packages for development but are not runtime dependencies.

**Sources:** [package.json:13-19]()

## Repository Metadata

The root package defines repository-wide metadata:

| Field | Value |
|-------|-------|
| **Name** | `@onlook/repo` |
| **Version** | `0.0.0` (private package, not published) |
| **License** | Apache-2.0 |
| **Homepage** | https://onlook.com |
| **Repository** | https://github.com/onlook-dev/onlook.git |
| **Issues** | https://github.com/onlook-dev/onlook/issues |
| **Author** | Onlook (contact@onlook.com) |

The `"private": true` field prevents accidental publication of the root package to npm registries.

**Sources:** [package.json:1-12, 45-51]()

## Module System Configuration

The monorepo uses ES modules throughout, declared via:

```json
"type": "module"
```

This enables use of `import`/`export` syntax and is consistent with modern JavaScript/TypeScript development practices. All packages within the workspace inherit this configuration unless explicitly overridden.

**Sources:** [package.json:8]()

## Summary

The Onlook monorepo architecture provides:

1. **Centralized Management** - Single repository for all code with unified versioning
2. **Workspace Isolation** - Clear separation between applications, packages, and tooling
3. **Efficient Dependency Sharing** - Automatic linking of internal packages via Bun workspaces
4. **Selective Execution** - Filter-based command targeting for precise build control
5. **Consistent Tooling** - Shared ESLint, TypeScript, and formatting configurations
6. **Fast Development Cycles** - Bun's performance optimizations for installation and execution

For implementation details about specific workspace configurations and build scripts, see [Workspace Structure & Build Scripts](#2.1). For information about individual shared packages and their APIs, see [Shared Packages](#2.2).

**Sources:** [package.json:1-56]()

---

