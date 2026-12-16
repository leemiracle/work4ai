<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 10 Build System & Release · fetched 2026-11-19 -->

# Build System & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cli-smoke-test.yml](.github/workflows/cli-smoke-test.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [.npmrc](.npmrc)
- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [scripts/release.cjs](scripts/release.cjs)

</details>



This document describes the monorepo build system, dependency management, CI/CD workflows, and package release processes. The Happy monorepo uses `pnpm` workspaces to manage seven packages with interdependent build pipelines and coordinated release orchestration.

For development environment setup and local builds, see [Development](#11). For Docker deployment builds, see [Docker Build Pipeline](#10.5). For package-specific implementation details, see the individual component pages: [CLI Tool (happy-cli)](#4), [Remote Agent CLI (happy-agent)](#6), [Mobile & Web App (happy-app)](#7), [Server (happy-server)](#8), [Codium Desktop App](#9).

---

## Monorepo Architecture

The Happy repository is a `pnpm` workspace monorepo with seven packages and centralized build tooling.

### Workspace Structure

```mermaid
graph TB
    Root["monorepo root<br/>package.json"]
    
    subgraph "Packages"
        Wire["happy-wire<br/>Shared protocol types"]
        CLI["happy-cli<br/>Published as happy-coder"]
        Agent["happy-agent<br/>Published as @slopus/agent"]
        Server["happy-server<br/>Backend API"]
        App["happy-app<br/>React Native/Expo"]
        Logs["happy-app-logs<br/>Log aggregation"]
        Codium["codium<br/>Electron Desktop App"]
    end
    
    subgraph "Build Scripts"
        Release["scripts/release.cjs<br/>Release orchestrator"]
        Postinstall["scripts/postinstall.cjs<br/>Build automation"]
    end
    
    Root -->|"pnpm-workspace.yaml"| Wire
    Root -->|"pnpm-workspace.yaml"| CLI
    Root -->|"pnpm-workspace.yaml"| Agent
    Root -->|"pnpm-workspace.yaml"| Server
    Root -->|"pnpm-workspace.yaml"| App
    Root -->|"pnpm-workspace.yaml"| Logs
    Root -->|"pnpm-workspace.yaml"| Codium
    
    CLI -.->|"depends on"| Wire
    Agent -.->|"depends on"| Wire
    Server -.->|"depends on"| Wire
    App -.->|"depends on"| Wire
    Codium -.->|"depends on"| Wire
    
    Root -->|"scripts.release"| Release
    Root -->|"scripts.postinstall"| Postinstall
    
    Release -->|"pnpm --filter X run release"| CLI
    Release -->|"pnpm --filter X run release"| Agent
    Release -->|"pnpm --filter X run release"| App
```

**Sources:** [scripts/release.cjs:13-48](), [packages/happy-app/package.json:69]()

The root configuration defines workspace paths and delegates commands to individual packages. The `packageManager` field enforces `pnpm` for deterministic dependency resolution.

### Build Tool Chain

| Package | Build Tool | Entry Point | Output Format |
|---------|-----------|-------------|---------------|
| `happy-wire` | `tsc` | `src/index.ts` | CommonJS + ESM dual-build |
| `happy-cli` | `pkgroll` | `src/index.ts` | CommonJS + ESM with type declarations |
| `happy-agent` | `pkgroll` | `src/index.ts` | CommonJS + ESM with type declarations |
| `happy-server` | `tsc` | `src/index.ts` | CommonJS |
| `happy-app` | `expo` | `index.ts` | Platform-specific bundles |
| `codium` | `electron-vite` | `src/main/index.ts` | Electron Main/Renderer bundles |

**Sources:** [packages/happy-app/package.json:6](), [.github/workflows/cli-smoke-test.yml:40]()

All packages use TypeScript for consistency. The `pkgroll` tool generates dual CommonJS/ESM builds for CLI tools, while `expo` handles platform-specific bundling for iOS, Android, and web. `electron-vite` manages the specialized three-process build for the Codium desktop app.

---

## Build Dependency Graph

The build system enforces a specific dependency order to ensure shared types are available before dependent packages compile.

```mermaid
graph LR
    Wire["happy-wire<br/>pnpm build"]
    CLI["happy-cli<br/>pnpm build"]
    Agent["happy-agent<br/>pnpm build"]
    Server["happy-server<br/>pnpm build"]
    App["happy-app<br/>expo prebuild"]
    Codium["codium<br/>pnpm build"]
    
    Wire --> CLI
    Wire --> Agent
    Wire --> Server
    Wire --> App
    Wire --> Codium
    
    CLI -->|"postinstall hook"| Patch["patch-package<br/>Apply native fixes"]
    App -->|"postinstall hook"| Skia["setup-skia-web<br/>Web assets"]
    
    style Wire fill:#f0f0f0
```

**Sources:** [.github/workflows/cli-smoke-test.yml:40](), [packages/happy-app/package.json:24]()

The `happy-wire` package must build first because all other packages import its type definitions. The `scripts/postinstall.cjs` script (and associated package-level scripts) ensures the environment is ready after `pnpm install`.

### Environment Variable Control

Build optimization is controlled via environment variables:

| Variable | Purpose | Effect |
|----------|---------|--------|
| `SKIP_HAPPY_WIRE_BUILD` | Skip wire package rebuild | Docker layer caching optimization |
| `HAPPY_HOME_DIR` | Isolate runtime data | Enables stable vs dev mode isolation |
| `APP_ENV` | App build variant | Controls `development`/`preview`/`production` configs |

**Sources:** [packages/happy-app/package.json:27-35]()

---

## Package Distribution Strategy

Each package has a distinct distribution strategy based on its target audience.

### Distribution Matrix

```mermaid
graph TB
    subgraph "npm Registry"
        NPMCli["happy-coder<br/>Public package"]
        NPMAgent["@slopus/agent<br/>Public package"]
    end
    
    subgraph "App Stores"
        AppStore["App Store<br/>iOS"]
        PlayStore["Google Play<br/>Android"]
    end
    
    subgraph "Web Hosting"
        WebApp["app.happy.engineering<br/>Nginx static"]
    end
    
    subgraph "Docker Hub"
        DockerStandalone["happy-standalone<br/>PGlite embedded"]
        DockerServer["happy-server<br/>External DB"]
    end
    
    CLI["happy-cli"] --> NPMCli
    Agent["happy-agent"] --> NPMAgent
    
    App["happy-app"] --> AppStore
    App --> PlayStore
    App --> WebApp
    
    Server["happy-server"] --> DockerStandalone
    Server --> DockerServer
```

**Sources:** [packages/happy-app/package.json:10-17](), [.github/workflows/cli-smoke-test.yml:45-48]()

The CLI and Agent packages publish to npm. The app distributes via app stores (EAS builds) and web hosting (Expo export). The server deploys via Docker images in standalone or distributed configurations.

---

## Workspace Scripts

The root configuration defines delegation scripts that forward commands to workspace packages using `pnpm --filter`.

For details, see [Workspace Scripts](#10.1).

---

## Dependency Management

The monorepo uses `pnpm` with a `pnpm-lock.yaml` file for deterministic resolution. Native modules like `node-pty` and `better-sqlite3` require specific `onlyBuiltDependencies` rules.

For details, see [Dependency Management](#10.2).

---

## CI/CD Pipeline Overview

The repository uses GitHub Actions for automated testing and validation. Workflows are path-filtered to run only when relevant files change.

### Workflow Trigger Matrix

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to main"]
        PR["Pull request"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Workflows"
        Smoke[".github/workflows/cli-smoke-test.yml<br/>Linux + Windows<br/>Node 20 + 24"]
        Typecheck[".github/workflows/typecheck.yml<br/>Ubuntu<br/>Node 20"]
    end
    
    subgraph "Path Filters"
        CLIPaths["packages/happy-cli/**"]
        AppPaths["packages/happy-app/**"]
    end
    
    Push --> Smoke
    PR --> Smoke
    Manual --> Smoke
    
    Push --> Typecheck
    PR --> Typecheck
    
    Smoke -->|"runs when changed"| CLIPaths
    Typecheck -->|"runs when changed"| AppPaths
```

**Sources:** [.github/workflows/cli-smoke-test.yml:3-14](), [.github/workflows/typecheck.yml:3-14]()

### CLI Smoke Test Steps

The smoke test workflow verifies that the package can be installed and executed:

1. Build package: `pnpm --filter happy build`
2. Pack tarball: `pnpm --filter happy pack`
3. Install globally: `npm install -g ./packages/happy-cli/*.tgz`
4. Test commands: `happy --help`, `happy --version`, `happy doctor`, `happy daemon status`

**Sources:** [.github/workflows/cli-smoke-test.yml:40-75]()

For detailed CI/CD configuration, see [CI/CD Workflows](#10.3).

---

## Release Orchestration Flow

The `scripts/release.cjs` script provides an interactive CLI for selecting which package to release, then delegates to that package's `release` script.

### Release Target Selection

```mermaid
stateDiagram-v2
    [*] --> ParseArgs: pnpm release
    
    ParseArgs --> FindTarget: Argument provided
    ParseArgs --> PromptUser: No argument
    
    PromptUser --> SelectTarget: Interactive menu
    SelectTarget --> FindTarget
    
    FindTarget --> RunRelease: Target found
    
    RunRelease --> ExecScript: pnpm --filter X run release
    ExecScript --> [*]: Exit with script status
```

**Sources:** [scripts/release.cjs:162-188]()

The release script scans workspace package.json files for packages defining a `release` script. Users can specify targets by short ID, npm package name, or workspace path.

### App Build Variants

The `happy-app` package supports multiple build configurations controlled by the `APP_ENV` environment variable, managed via `packages/happy-app/release.cjs`.

| Variant | Purpose | EAS Profile | Distribution |
|---------|---------|-------------|--------------|
| `development` | Local dev builds | `development` | Ad-hoc install |
| `preview` | Internal testing | `preview` | TestFlight |
| `production` | Public release | `production` | App Store |

**Sources:** [packages/happy-app/package.json:27-35](), [packages/happy-app/release.cjs:7-50]()

For detailed release process mechanics, see [Release Process](#10.4).

---

## Docker Build Pipeline

The server and standalone environments are distributed as Docker images. The pipeline utilizes multi-stage builds to compile `happy-wire` and install dependencies efficiently.

For details, see [Docker Build Pipeline](#10.5).

---

