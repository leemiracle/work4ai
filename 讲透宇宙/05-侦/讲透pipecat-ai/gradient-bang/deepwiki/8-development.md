<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gradient-bang · page 8 Development · fetched 2026-11-25 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [client/app/package.json](client/app/package.json)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)
- [deployment/supabase/functions/_shared/version.ts](deployment/supabase/functions/_shared/version.ts)
- [deployment/supabase/functions/ship_sell/index.ts](deployment/supabase/functions/ship_sell/index.ts)
- [deployment/supabase/functions/test_reset/fixtures/universe_structure.json](deployment/supabase/functions/test_reset/fixtures/universe_structure.json)
- [deployment/supabase/functions/test_reset/index.ts](deployment/supabase/functions/test_reset/index.ts)
- [deployment/supabase/functions/tests/combat_destruction_test.ts](deployment/supabase/functions/tests/combat_destruction_test.ts)
- [deployment/supabase/functions/tests/combat_tick_test.ts](deployment/supabase/functions/tests/combat_tick_test.ts)
- [deployment/supabase/functions/tests/helpers.ts](deployment/supabase/functions/tests/helpers.ts)
- [deployment/supabase/functions/tests/map_knowledge_coverage_test.ts](deployment/supabase/functions/tests/map_knowledge_coverage_test.ts)
- [deployment/supabase/functions/tests/query_endpoints_test.ts](deployment/supabase/functions/tests/query_endpoints_test.ts)
- [deployment/supabase/functions/tests/ship_test.ts](deployment/supabase/functions/tests/ship_test.ts)
- [src/gradientbang/__init__.py](src/gradientbang/__init__.py)

</details>



This page covers the development environment, build system, testing infrastructure, component development workflow, and deployment pipelines for Gradient Bang. It provides practical guidance for setting up a local development environment, running tests, building the application, and deploying to production.

**Related Pages:**
- For installation prerequisites and initial setup, see [Installation & Prerequisites](#2.1)
- For running individual components locally, see [Running the Backend](#2.2), [Running the Frontend](#2.3), and [Running the AI Bots](#2.4)
- For production deployment details, see [Deployment](#8.5)

## Development Environment Architecture

The Gradient Bang codebase is organized as a hybrid monorepo with two distinct package management systems: **pnpm workspaces** for the TypeScript/React client and **uv** for the Python backend and AI agents.

**Development Environment Components**

```mermaid
graph TB
    subgraph "Client Development"
        PNPM["pnpm Workspaces<br/>client/package.json"]
        AppPkg["@gradient-bang/app<br/>client/app/"]
        StarfieldPkg["@gradient-bang/starfield<br/>client/starfield/"]
        Vite["Vite Dev Server<br/>:5173"]
        Ladle["Ladle Storybook<br/>:61000"]
    end
    
    subgraph "Backend Development"
        UV["uv Package Manager<br/>pyproject.toml"]
        GameServer["Supabase Edge Functions<br/>deployment/supabase/functions/"]
        BotServer["Pipecat Bot Server<br/>src/gradientbang/pipecat_server/"]
        Scripts["CLI Scripts<br/>universe-bang, npc-run"]
    end
    
    subgraph "Database Development"
        SupabaseLocal["Supabase Local Stack<br/>Docker"]
        PostgreSQL["PostgreSQL Database<br/>:5432"]
        EdgeFunctions["Edge Functions Server<br/>:54321"]
        Studio["Supabase Studio<br/>:54323"]
    end
    
    subgraph "Build Tools"
        Turbo["Turbo Task Runner<br/>client/turbo.json"]
        TypeScript["TypeScript Compiler<br/>tsc --noEmit"]
        ESLint["ESLint + Prettier"]
        Pytest["pytest Test Suite<br/>tests/"]
    end
    
    PNPM -->|manages| AppPkg
    PNPM -->|manages| StarfieldPkg
    AppPkg -->|runs| Vite
    AppPkg -->|runs| Ladle
    
    UV -->|installs| BotServer
    UV -->|installs| Scripts
    
    SupabaseLocal -->|runs| PostgreSQL
    SupabaseLocal -->|runs| EdgeFunctions
    SupabaseLocal -->|runs| Studio
    
    Turbo -->|orchestrates| Vite
    Turbo -->|orchestrates| TypeScript
    Turbo -->|orchestrates| ESLint
    
    UV -->|runs| Pytest
```

**Sources:** [client/package.json:6-14](), [client/app/package.json:1-9](), [client/starfield/package.json:1-19]()

## Monorepo Structure

The repository is divided into two distinct package ecosystems that share a common root but use different package managers and build systems. For details, see [Monorepo Structure](#8.1).

### Directory Layout

| Path | Purpose | Package Manager | Build Tool |
|------|---------|----------------|------------|
| `client/` | React web application monorepo | pnpm | Vite |
| `client/app/` | Main web client package | pnpm | Vite + React |
| `client/starfield/` | 3D starfield background package | pnpm | Vite + Three.js |
| `deployment/` | Deployment configurations | - | Docker, Supabase CLI |
| `deployment/supabase/functions/` | Deno-based Edge Functions | - | Deno |
| `src/gradientbang/` | Python package root | uv | Python setuptools |

### Workspace Configuration

The client workspace uses `pnpm` to manage internal dependencies, such as the `@gradient-bang/app` depending on the `@gradient-bang/starfield` package [client/app/package.json:15-15](). Task orchestration across these packages is handled by `Turbo` [client/package.json:39-39]().

**Sources:** [client/package.json:1-42](), [client/app/package.json:1-15](), [client/starfield/package.json:1-10]()

## Build System

The build system orchestrates compilation and bundling for both client and server components. For details, see [Build System](#8.2).

### Client Build Pipeline

The client uses Vite for bundling and TypeScript for type safety. The main application entry point is built using `tsc --noEmit && vite build` [client/app/package.json:9-9](). The starfield package follows a similar pattern, generating type definitions and bundled ESM output [client/starfield/package.json:18-21]().

**Build Commands:**

| Command | Action |
|---------|--------|
| `pnpm run build` | Production build for the client packages [client/package.json:19-19]() |
| `pnpm run dev` | Local development server for the app [client/package.json:14-14]() |
| `pnpm run lint` | Linting via ESLint across the workspace [client/package.json:23-23]() |

**Sources:** [client/app/package.json:7-13](), [client/starfield/package.json:18-24](), [client/package.json:12-27]()

## Testing Infrastructure

Gradient Bang utilizes a robust integration testing suite designed to run against isolated Supabase instances. For details, see [Testing Infrastructure](#8.3).

### Integration Test Suite

The backend integration tests are written in TypeScript/Deno and reside within the Supabase functions directory [deployment/supabase/functions/tests/ship_test.ts:1-18](). These tests utilize a `test_reset` function to establish a clean state using fixtures for characters, universe structure, and sector contents [deployment/supabase/functions/test_reset/index.ts:4-6]().

**Test Utilities:**

The `helpers.ts` file provides a specialized `apiOk` wrapper that asserts successful responses from the Edge Functions [deployment/supabase/functions/tests/helpers.ts:104-116](). It also includes logic for polling the `events_since` endpoint to verify that the correct game events were emitted following an action [deployment/supabase/functions/tests/helpers.ts:153-177]().

**Sources:** [deployment/supabase/functions/tests/helpers.ts:1-220](), [deployment/supabase/functions/test_reset/index.ts:1-163](), [deployment/supabase/functions/tests/ship_test.ts:1-213]()

## Component Development (Ladle)

Ladle is used for component isolation and storybook-style development. It allows for testing UI components with mock data and interactive controls. For details, see [Component Development (Ladle)](#8.4).

**Starting Ladle:**
```bash
cd client/
pnpm run dev:stories
```
This command triggers `turbo run stories` which launches the Ladle serve process [client/package.json:16-16](), [client/app/package.json:10-10]().

**Sources:** [client/app/package.json:10-10](), [client/package.json:16-16]()

## Deployment

The project is deployed across Supabase (backend), Vercel/Static hosting (client), and Pipecat Cloud (AI bots). For details, see [Deployment](#8.5).

**Version Management:**
Releases are coordinated by updating the version in `deployment/supabase/functions/_shared/version.ts` [deployment/supabase/functions/_shared/version.ts:1-1]() and using the `pnpm version` scripts to bump package manifests [client/package.json:24-26]().

**Sources:** [deployment/supabase/functions/_shared/version.ts:1-1](), [client/package.json:24-26](), [CHANGELOG.md:1-62]()

## Claude Code Skills

Custom slash commands are defined in `.claude/skills/` to automate common development workflows. For details, see [Claude Code Skills](#8.6).

| Command | Action |
|---------|--------|
| `/release` | Bumps versions, updates CHANGELOG.md, and tags the release [.claude/skills/release/SKILL.md:3-3]() |
| `/init` | Setup environment and dependencies |
| `/deploy` | Triggers deployment pipelines [.claude/skills/release/SKILL.md:80-81]() |

**Sources:** [.claude/skills/release/SKILL.md:1-86]()

---

