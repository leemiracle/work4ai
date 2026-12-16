<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 5 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document provides comprehensive instructions for setting up a local development environment, running the VidBee applications, and contributing code to the project. It covers installation prerequisites, daily development commands, code quality tooling, and the complete technology stack. For information about the build system and creating distributable artifacts, see [Build System](#6). For deployment workflows, see [Release and Deployment](#7).

---

## Prerequisites and Environment Setup

VidBee requires specific versions of Node.js and pnpm to ensure consistent behavior across development environments.

### Required Software

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Node.js | 18.0.0+ | JavaScript runtime for all applications |
| pnpm | 8.0.0+ | Package manager with workspace support |
| Git | Any recent version | Source control |

The monorepo uses pnpm workspaces with the `workspace:*` protocol to link shared packages. This enables atomic updates across all consuming applications when shared code changes.

### Binary Dependencies

VidBee relies on two external binaries for core functionality:

- **yt-dlp**: Video/audio downloader supporting 1000+ sites
- **ffmpeg/ffprobe**: Media processing for format merging and conversion

During development, these binaries are automatically downloaded by the `pnpm setup` command, which executes [scripts/setup-dev-binaries.js:1-150](). The script detects the current platform and downloads appropriate binaries to `apps/desktop/resources/`.

For custom binary locations, set environment variables:
- `YTDLP_PATH`: Path to yt-dlp binary
- `FFMPEG_PATH`: Directory containing ffmpeg/ffprobe binaries

**Sources:** CONTRIBUTING.md:5-7, package.json:11, README.md

---

## Installation and Initial Setup

### Clone and Install Dependencies

```bash
# Clone the repository
git clone https://github.com/nexmoe/VidBee.git
cd VidBee

# Install all workspace dependencies
pnpm install

# Download development binaries (yt-dlp, ffmpeg)
pnpm setup
```

The `pnpm install` command installs dependencies for all workspace packages in a single operation, using pnpm's content-addressable storage to deduplicate shared dependencies across the monorepo.

### Workspace Structure Overview

```mermaid
graph TB
    ROOT["vidbee-workspace<br/>(Root)"]
    
    subgraph "Applications"
        DESKTOP["apps/desktop<br/>Electron Desktop"]
        WEB["apps/web<br/>TanStack Start"]
        API["apps/api<br/>Fastify Server"]
        DOCS["apps/docs<br/>Next.js Docs"]
        EXT["apps/extension<br/>Browser Extension"]
    end
    
    subgraph "Shared Packages"
        CORE["packages/downloader-core"]
        UI["packages/ui"]
        I18N["packages/i18n"]
        DB["packages/db"]
    end
    
    ROOT -->|manages| DESKTOP
    ROOT -->|manages| WEB
    ROOT -->|manages| API
    ROOT -->|manages| DOCS
    ROOT -->|manages| EXT
    
    DESKTOP -->|workspace:*| CORE
    DESKTOP -->|workspace:*| UI
    DESKTOP -->|workspace:*| I18N
    DESKTOP -->|workspace:*| DB
    
    WEB -->|workspace:*| CORE
    WEB -->|workspace:*| UI
    WEB -->|workspace:*| I18N
    
    API -->|workspace:*| CORE
    API -->|workspace:*| DB
```

**Sources:** package.json:1-46, CONTRIBUTING.md:30-45

---

## Development Commands

VidBee provides npm scripts at both the root level and within individual applications. Root-level scripts delegate to specific applications using pnpm filters.

### Root-Level Commands

These commands operate on the primary desktop application by default:

```bash
# Start desktop application in development mode
pnpm dev

# Type-check TypeScript files
pnpm typecheck

# Format and lint code with Biome
pnpm check

# Check i18n translation completeness
pnpm check:i18n

# Build production bundles
pnpm build

# Run production build locally
pnpm start
```

### Application-Specific Commands

```mermaid
graph LR
    subgraph "Desktop Application"
        DEV_DESK["pnpm dev:desktop"]
        BUILD_DESK["pnpm build:desktop"]
    end
    
    subgraph "Web Platform"
        DEV_API["pnpm dev:api"]
        START_API["pnpm start:api"]
        DEV_WEB["pnpm dev:web"]
        START_WEB["pnpm start:web<br/>(runs api + web)"]
    end
    
    subgraph "Documentation"
        DEV_DOCS["pnpm dev:docs"]
        BUILD_DOCS["pnpm build:docs"]
    end
    
    subgraph "Browser Extension"
        DEV_EXT["pnpm dev:extension"]
        BUILD_EXT["pnpm build:extension"]
        ZIP_EXT["pnpm zip:extension"]
    end
```

**Desktop Application:**
```bash
# Development mode with HMR
pnpm dev:desktop           # or just: pnpm dev

# Production build
pnpm build:desktop         # or just: pnpm build

# Platform-specific builds
pnpm build:win            # Windows (.exe, .zip)
pnpm build:mac            # macOS (.dmg, universal binary)
pnpm build:linux          # Linux (.AppImage, .deb, .rpm, .snap)

# Unpacked build for inspection
pnpm build:unpack
```

**Web Platform:**
```bash
# Start API server only (port 3100)
pnpm dev:api

# Start web client only (port 3000)
pnpm dev:web

# Start both API and web in parallel
pnpm start:web

# Run API in production mode
pnpm start:api
```

**Documentation:**
```bash
# Development server
pnpm dev:docs

# Production build
pnpm build:docs
```

**Browser Extension:**
```bash
# Development mode with wxt
pnpm dev:extension

# Production build
pnpm build:extension

# Create submission zip
pnpm zip:extension
```

**Sources:** package.json:4-34, CONTRIBUTING.md:17-28

---

## Development Workflow Details

### Hot Module Replacement (HMR)

Each application uses a build tool with HMR support for fast iterative development:

| Application | Build Tool | HMR Port | Features |
|-------------|-----------|----------|----------|
| Desktop | electron-vite | Main: N/A, Renderer: 5173 | Automatic main process restart, renderer HMR |
| Web | Vite | 3000 | Fast refresh, instant updates |
| API | tsx | 3100 | Process restart on file change |
| Docs | Next.js | 3002 | Fast refresh with React Server Components |
| Extension | wxt + Vite | 3003 | Extension reload on manifest/content script changes |

The desktop application uses [electron-vite:1-10]() which coordinates three separate Vite builds:
1. **Main process**: Node.js bundle with automatic restart
2. **Preload script**: Context bridge bundle
3. **Renderer process**: React application with HMR

Changes to renderer components hot-reload instantly without restarting the entire Electron process.

### Multi-Application Development

To work on the web platform (API + web client) simultaneously:

```bash
# Terminal 1: Start both services in parallel
pnpm start:web

# This runs:
# - pnpm --filter ./apps/api run dev (port 3100)
# - pnpm --filter ./apps/web run dev (port 3000)
```

The web client at `http://localhost:3000` automatically connects to the API at `http://localhost:3100` via environment variable `VITE_API_URL`.

### Database Migrations

When working with database schema changes:

```bash
# Generate migration files from schema changes
pnpm db:generate

# Apply migrations to local database
pnpm db:migrate
```

These commands delegate to the desktop application's [apps/desktop/drizzle.config.ts:1-20]() configuration, which uses Drizzle Kit to manage SQLite schema migrations.

**Sources:** CONTRIBUTING.md:17-18, package.json:17-18, apps/desktop/package.json

---

## Code Quality and Tooling

VidBee uses Biome as the unified formatter and linter, replacing separate ESLint and Prettier configurations.

### Biome Configuration

Biome enforces code style and catches common errors across all TypeScript and JavaScript files.

**Configuration file:** [biome.json:1-50]()

```bash
# Format and lint all files
pnpm check

# Same as: pnpm --filter ./apps/desktop run check
# Which runs: biome check --write ./src
```

Biome operates in `write` mode, automatically fixing formatting issues and safe lint violations. Manual intervention is required for unsafe fixes.

### Pre-Commit Hooks with Husky

Git hooks enforce code quality before commits:

```mermaid
graph LR
    COMMIT["git commit"]
    HUSKY["Husky pre-commit hook"]
    BIOME["biome check --write"]
    TYPECHECK["TypeScript type-check"]
    SUCCESS["Commit succeeds"]
    FAIL["Commit blocked"]
    
    COMMIT --> HUSKY
    HUSKY --> BIOME
    BIOME -->|Pass| TYPECHECK
    BIOME -->|Fail| FAIL
    TYPECHECK -->|Pass| SUCCESS
    TYPECHECK -->|Fail| FAIL
```

The hook configuration is installed via `pnpm prepare` which runs during `pnpm install`, executing [.husky/pre-commit:1-5]().

### TypeScript Configuration

VidBee uses strict TypeScript settings to catch errors early:

**Desktop Application:**
- Main process: [apps/desktop/tsconfig.node.json:1-20]() (Node.js environment)
- Renderer process: [apps/desktop/tsconfig.web.json:1-20]() (Browser + React environment)
- Preload script: Extends `@electron-toolkit/tsconfig`

**Shared Packages:**
- Each package has its own `tsconfig.json` with appropriate module resolution
- `@vidbee/downloader-core` targets Node.js and includes type definitions for yt-dlp

**Type Checking:**
```bash
# Check all TypeScript files for errors
pnpm typecheck

# This runs: tsc --noEmit
```

Type errors block builds and commits, ensuring type safety across the monorepo.

**Sources:** CONTRIBUTING.md:28, package.json:34, .husky/pre-commit

---

## Technology Stack Reference

This section catalogs all major dependencies and their versions for reference when troubleshooting or contributing.

### Desktop Application Stack

**Core Framework:**
- **Electron** 38.3.0: Multi-process desktop application framework
- **electron-vite** 4.0.1: Fast Vite-based build tool for Electron
- **electron-builder** 25.1.8: Platform-specific packaging and distribution

**UI Framework:**
- **React** 19.2.4: Component-based UI library
- **React DOM** 19.2.4: React renderer for web environments
- **React Router** 7.9.4: Client-side routing

**State Management:**
- **Jotai** 2.15.0: Primitive and flexible state management

**Forms:**
- **React Hook Form** 7.65.0: Performant form validation
- **Zod** 4.3.6: Schema validation (shared with API)
- **@hookform/resolvers** 5.2.2: Zod resolver for React Hook Form

**Styling:**
- **Tailwind CSS** 4.2.0: Utility-first CSS framework
- **@tailwindcss/vite** 4.1.15: Vite plugin for Tailwind v4
- **shadcn/ui components**: Radix UI primitives with Tailwind styling (via `@vidbee/ui`)
- **Lucide React** 0.544.0: Icon library
- **class-variance-authority** 0.7.1: Component variant styling
- **clsx** 2.1.1 + **tailwind-merge** 3.5.0: Conditional class merging

**Internationalization:**
- **i18next** 25.6.0: Translation framework
- **react-i18next** 16.1.2: React bindings for i18next

**Data Layer:**
- **better-sqlite3** 12.4.1: Fast, synchronous SQLite bindings
- **Drizzle ORM** 0.44.7: Type-safe ORM with schema migrations
- **drizzle-kit** 0.31.7: CLI for migrations

**Electron Integrations:**
- **electron-store** 11.0.2: Persistent user settings
- **electron-log** 5.4.3: File and console logging
- **electron-updater** 6.6.2: Auto-update implementation
- **electron-ipc-decorator** 0.2.0: Type-safe IPC service registration

**Utilities:**
- **dayjs** 1.11.18: Date manipulation
- **yt-dlp-wrap-plus** 2.3.20: Node.js wrapper for yt-dlp binary

### Web Platform Stack

**API Server:**
- **Fastify** 5.7.4: High-performance HTTP framework
- **@fastify/cors** 11.2.0: CORS middleware
- **@orpc/server** 1.13.5: oRPC server implementation
- **@orpc/openapi** 1.13.5: OpenAPI/Swagger generation
- **@orpc/zod** 1.13.5: Zod schema integration

**Web Client:**
- **TanStack Start** 1.161.3: React SSR framework
- **TanStack Router** 1.161.3: File-based routing
- **@tanstack/react-router-devtools** 1.161.3: Routing devtools
- **@orpc/client** 1.13.5: Type-safe oRPC client

**Shared Dependencies:**
- React, Tailwind CSS, i18next (same versions as desktop)
- **@vidbee/downloader-core**: Shared download logic and contract
- **@vidbee/ui**: Shared component library
- **@vidbee/i18n**: Translation resources

### Browser Extension Stack

- **wxt** 0.20.17: Modern browser extension framework
- **@wxt-dev/module-react** 1.1.5: React integration for wxt
- React 19.2.4: UI framework

### Documentation Stack

- **Next.js** 16.1.1: React framework with SSR/SSG
- **fumadocs-core** 16.4.7: Documentation framework core
- **fumadocs-mdx** 14.2.5: MDX processing for documentation
- **fumadocs-ui** 16.4.7: Pre-built documentation UI components

### Shared Package Dependencies

**downloader-core:**
- **yt-dlp-wrap-plus** 2.3.20: yt-dlp binary wrapper
- **@orpc/contract** 1.13.5: RPC contract definitions
- **Zod** 4.3.6: Runtime schema validation

**ui:**
- **Radix UI** primitives: 18+ accessible component primitives
- **Lucide React** 0.545.0: Icons
- **next-themes** 0.4.6: Theme management

**db:**
- **Drizzle ORM** 0.44.7: Schema definitions and query builder

### Development Tools

**Build and Bundling:**
- **Vite** 7.3.1: Fast build tool with HMR
- **electron-vite** 4.0.1: Electron-specific Vite configuration
- **tsx** 4.21.0: Fast TypeScript execution for API server
- **unplugin-icons** 22.5.0: Icon imports with tree-shaking

**Code Quality:**
- **Biome** 2.3.13: Fast formatter and linter (desktop)
- **Biome** 2.2.4: Web application
- **TypeScript** 5.9.3: Type system and compiler
- **ultracite** 7.1.5: TypeScript configuration presets

**Testing:**
- **Vitest** 3.2.4: Unit testing framework (web)
- **@testing-library/react** 16.3.2: React component testing
- **@testing-library/dom** 10.4.1: DOM testing utilities
- **jsdom** 27.4.0: DOM implementation for Node.js

**Version Management:**
- **Husky** 9.1.7: Git hooks
- **bumpp** 10.3.1: Version bumping utility

**Sources:** package.json:36-45, pnpm-lock.yaml:9-613, apps/desktop/package.json:65-280, apps/web/package.json:365-478, apps/api/package.json:15-62, CONTRIBUTING.md:10-13

---

## Development Environment Diagram

```mermaid
graph TB
    subgraph "Development Machine"
        NODE["Node.js 18+"]
        PNPM["pnpm 8+"]
        
        subgraph "Running Processes"
            E_MAIN["Electron Main Process<br/>(electron-vite)"]
            E_RENDERER["Electron Renderer<br/>(HMR: localhost:5173)"]
            API_DEV["API Server<br/>(tsx watch: port 3100)"]
            WEB_DEV["Web Client<br/>(Vite: port 3000)"]
            DOCS_DEV["Docs Site<br/>(Next.js: port 3002)"]
        end
        
        subgraph "Workspace Packages"
            WS_CORE["packages/downloader-core"]
            WS_UI["packages/ui"]
            WS_I18N["packages/i18n"]
            WS_DB["packages/db"]
        end
        
        subgraph "External Binaries"
            YTDLP["yt-dlp<br/>(resources/yt-dlp)"]
            FFMPEG["ffmpeg/ffprobe<br/>(resources/ffmpeg/)"]
        end
        
        subgraph "Code Quality"
            BIOME["Biome<br/>(format & lint)"]
            TSC["TypeScript Compiler<br/>(type check)"]
            HUSKY["Husky<br/>(pre-commit hook)"]
        end
    end
    
    NODE --> PNPM
    PNPM -->|pnpm dev| E_MAIN
    PNPM -->|pnpm dev| E_RENDERER
    PNPM -->|pnpm dev:api| API_DEV
    PNPM -->|pnpm dev:web| WEB_DEV
    PNPM -->|pnpm dev:docs| DOCS_DEV
    
    E_MAIN --> WS_CORE
    E_MAIN --> WS_UI
    E_MAIN --> WS_I18N
    E_MAIN --> WS_DB
    E_MAIN --> YTDLP
    E_MAIN --> FFMPEG
    
    API_DEV --> WS_CORE
    API_DEV --> WS_DB
    
    WEB_DEV --> WS_CORE
    WEB_DEV --> WS_UI
    WEB_DEV --> WS_I18N
    WEB_DEV -->|HTTP/SSE| API_DEV
    
    PNPM -->|pnpm check| BIOME
    PNPM -->|pnpm typecheck| TSC
    HUSKY -->|git commit| BIOME
    HUSKY -->|git commit| TSC
```

**Sources:** package.json:4-34, CONTRIBUTING.md:15-28, .husky/pre-commit

---

## File Path Quick Reference

| Purpose | File Path |
|---------|-----------|
| Root package scripts | [package.json:1-46]() |
| Desktop main process | [apps/desktop/src/main/]() |
| Desktop renderer (React) | [apps/desktop/src/renderer/]() |
| Desktop preload script | [apps/desktop/src/preload/]() |
| API server entry | [apps/api/src/server.ts]() |
| Web client entry | [apps/web/app/]() |
| Downloader core logic | [packages/downloader-core/src/]() |
| UI component library | [packages/ui/components/]() |
| Translation files | [packages/i18n/locales/]() |
| Database schema | [packages/db/src/schema.ts]() |
| Biome configuration | [biome.json]() |
| TypeScript config (desktop) | [apps/desktop/tsconfig.json]() |
| Electron builder config | [apps/desktop/electron-builder.yml]() |
| Binary setup script | [scripts/setup-dev-binaries.js]() |

**Sources:** CONTRIBUTING.md:30-45, package.json:1-46

---

