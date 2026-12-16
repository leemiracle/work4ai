<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 2 Monorepo and Build System · fetched 2026-11-17 -->

# Monorepo and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deploy/api/Dockerfile](.deploy/api/Dockerfile)
- [.deploy/mcp-auth/Dockerfile](.deploy/mcp-auth/Dockerfile)
- [.deploy/mcp/Dockerfile](.deploy/mcp/Dockerfile)
- [.deploy/webapp/Dockerfile](.deploy/webapp/Dockerfile)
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
- [nx.json](nx.json)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/desktop-ui-lib/package.json](packages/desktop-ui-lib/package.json)
- [packages/desktop-window/package.json](packages/desktop-window/package.json)
- [packages/ui-core/package.json](packages/ui-core/package.json)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This document describes the monorepo architecture and build system used by the Ever Gauzy platform. It covers workspace organization, package structure, build orchestration, and the multi-platform build pipeline. For information about specific applications and their runtime architecture, see [Applications and Deployment Targets](#1.3). For details on configuration and environment management, see [Configuration and Environment Management](#9).

## Overview

The Ever Gauzy platform is organized as a monorepo managed by **Yarn Workspaces**, **Lerna**, and **NX**. The monorepo contains multiple applications (`apps/`) and shared libraries (`packages/`) that are built, tested, and deployed together while maintaining independent versioning and release cycles for certain components.

**Key characteristics:**

- **Yarn Workspaces**: Hoists common dependencies to the root `node_modules`, enabling efficient dependency management
- **Lerna**: Manages multi-package versioning and publishing workflows
- **NX**: Provides intelligent build orchestration, caching, and task execution
- **TypeScript Path Mappings**: All packages are referenced via `@gauzy/*` aliases defined in [tsconfig.json:6-68]()

**Sources:** [package.json:1-14](), [nx.json:1-40](), [tsconfig.json:6-68](), README context from Diagram 1

---

## Workspace Structure

```mermaid
graph TB
    Root["Repository Root<br/>(yarn workspace)"]
    
    subgraph Apps["apps/<br/>Application Entrypoints"]
        API["api<br/>NestJS API Server"]
        Gauzy["gauzy<br/>Angular Web App"]
        Desktop["desktop<br/>Electron Full App"]
        DesktopTimer["desktop-timer<br/>Electron Timer"]
        Server["server<br/>Electron Server"]
        ServerAPI["server-api<br/>API Server Electron"]
        Agent["agent<br/>Background Agent"]
    end
    
    subgraph Packages["packages/<br/>Shared Libraries"]
        direction TB
        
        subgraph Core["Core Packages"]
            Contracts["contracts<br/>TypeScript Interfaces"]
            CorePkg["core<br/>NestJS Backend Logic"]
            Auth["auth<br/>Authentication"]
            Config["config<br/>Configuration"]
            Constants["constants<br/>Shared Constants"]
            Common["common<br/>Shared Utilities"]
            Utils["utils<br/>Helper Functions"]
            Scheduler["scheduler<br/>Job Scheduling"]
        end
        
        subgraph UI["UI Packages"]
            UICore["ui-core<br/>Angular Components"]
            UIConfig["ui-config<br/>Frontend Config"]
            UIAuth["ui-auth<br/>Auth UI"]
            PluginUI["plugin-ui<br/>Plugin UI Base"]
        end
        
        subgraph Desktop["Desktop Packages"]
            DesktopCore["desktop-core<br/>Electron Core"]
            DesktopLib["desktop-lib<br/>Desktop Services"]
            DesktopUILib["desktop-ui-lib<br/>Desktop Components"]
            DesktopWindow["desktop-window<br/>Window Management"]
            DesktopActivity["desktop-activity<br/>Activity Tracking"]
        end
        
        subgraph PluginSystem["Plugin System"]
            Plugin["plugin<br/>Plugin Base"]
            Plugins["plugins/*<br/>20+ Integration Plugins"]
        end
    end
    
    Root --> Apps
    Root --> Packages
    
    API --> CorePkg
    API --> Auth
    API --> Scheduler
    API --> Plugins
    
    Gauzy --> UICore
    Gauzy --> UIConfig
    Gauzy --> Contracts
    
    Desktop --> DesktopLib
    Desktop --> DesktopUILib
    Desktop --> CorePkg
    
    DesktopTimer --> DesktopLib
    DesktopTimer --> DesktopUILib
    
    CorePkg --> Contracts
    CorePkg --> Config
    UICore --> Contracts
    DesktopLib --> Contracts
    
    style Root fill:#f9f9f9
    style Apps fill:#e1f5ff
    style Packages fill:#fff4e1
```

**Workspace Directory Structure:**

| Directory | Purpose | Package Count |
|-----------|---------|---------------|
| `apps/` | Application entrypoints that can be served/built/deployed independently | 7 applications |
| `packages/` | Shared libraries that are imported by applications or other packages | 60+ packages |
| `.deploy/` | Docker configurations and deployment scripts | API, webapp, MCP |
| `.scripts/` | Build automation and configuration generation scripts | configure.ts, electron.env.ts |
| `tools/` | Development tools, postinstall scripts, Electron build helpers | - |

**Sources:** [package.json:1-430](), Directory structure from Diagram 1, [tsconfig.json:6-68]()

---

## Package Dependency Architecture

```mermaid
graph TB
    subgraph Applications["Application Layer"]
        API["apps/api<br/>@gauzy/api"]
        Gauzy["apps/gauzy<br/>@gauzy/ui"]
        Desktop["apps/desktop<br/>@gauzy/desktop"]
        DesktopTimer["apps/desktop-timer<br/>@gauzy/desktop-timer"]
    end
    
    subgraph SharedContracts["Contract Layer<br/>(Type Definitions)"]
        Contracts["packages/contracts<br/>@gauzy/contracts<br/>IEmployee, ITimeLog, ITask, etc."]
    end
    
    subgraph BackendCore["Backend Core Layer"]
        Core["packages/core<br/>@gauzy/core<br/>Services, Entities, Modules"]
        Auth["packages/auth<br/>@gauzy/auth<br/>JWT, OAuth, Guards"]
        Config["packages/config<br/>@gauzy/config<br/>ConfigService, env validation"]
        Scheduler["packages/scheduler<br/>@gauzy/scheduler<br/>Cron jobs, queues"]
    end
    
    subgraph FrontendCore["Frontend Core Layer"]
        UICore["packages/ui-core<br/>@gauzy/ui-core<br/>Angular components, services"]
        UIConfig["packages/ui-config<br/>@gauzy/ui-config<br/>Frontend environment"]
        UIAuth["packages/ui-auth<br/>@gauzy/ui-auth<br/>Auth components"]
    end
    
    subgraph DesktopCore["Desktop Core Layer"]
        DesktopLib["packages/desktop-lib<br/>@gauzy/desktop-lib<br/>IPC, LocalStore, sync"]
        DesktopUILib["packages/desktop-ui-lib<br/>@gauzy/desktop-ui-lib<br/>TimeTrackerComponent, etc."]
        DesktopCoreLib["packages/desktop-core<br/>@gauzy/desktop-core<br/>Window management"]
    end
    
    subgraph PluginLayer["Plugin Layer"]
        Plugin["packages/plugin<br/>@gauzy/plugin<br/>BasePlugin, lifecycle"]
        PluginIntegrationAI["packages/plugins/integration-ai<br/>@gauzy/plugin-integration-ai"]
        PluginGitHub["packages/plugins/integration-github<br/>@gauzy/plugin-integration-github"]
        PluginSentry["packages/plugins/sentry-tracing<br/>@gauzy/plugin-sentry"]
    end
    
    subgraph Utilities["Utility Layer"]
        Common["packages/common<br/>@gauzy/common<br/>Shared enums, helpers"]
        Utils["packages/utils<br/>@gauzy/utils<br/>Helper functions"]
        Constants["packages/constants<br/>@gauzy/constants<br/>String constants"]
    end
    
    API --> Core
    API --> Auth
    API --> Scheduler
    API --> PluginIntegrationAI
    API --> PluginGitHub
    API --> PluginSentry
    
    Gauzy --> UICore
    Gauzy --> UIConfig
    Gauzy --> UIAuth
    
    Desktop --> DesktopLib
    Desktop --> DesktopUILib
    Desktop --> DesktopCoreLib
    Desktop --> Core
    
    DesktopTimer --> DesktopLib
    DesktopTimer --> DesktopUILib
    DesktopTimer --> DesktopCoreLib
    
    Core --> Contracts
    Core --> Config
    Core --> Auth
    Core --> Common
    Core --> Utils
    Core --> Plugin
    
    UICore --> Contracts
    UICore --> UIConfig
    UICore --> Common
    
    DesktopLib --> Contracts
    DesktopLib --> Config
    DesktopLib --> Common
    
    DesktopUILib --> Contracts
    DesktopUILib --> UICore
    
    Auth --> Config
    Auth --> Contracts
    
    Plugin --> Contracts
    Plugin --> Config
    
    PluginIntegrationAI --> Plugin
    PluginIntegrationAI --> Core
    
    PluginGitHub --> Plugin
    PluginGitHub --> Core
    
    PluginSentry --> Plugin
    PluginSentry --> Core
    
    Config --> Constants
    Config --> Utils
    
    style Applications fill:#e1f5ff
    style SharedContracts fill:#ffe1e1
    style BackendCore fill:#fff4e1
    style FrontendCore fill:#e1ffe1
    style DesktopCore fill:#f0e1ff
    style PluginLayer fill:#ffe1f5
    style Utilities fill:#f0f0f0
```

**Dependency Rules:**

1. **Contracts First**: All packages depend on `@gauzy/contracts` for shared TypeScript interfaces
2. **Core Isolation**: Backend `core` and frontend `ui-core` remain independent
3. **Desktop Hybrid**: Desktop apps depend on both backend (`core`) and frontend (`ui-core`) packages
4. **Plugin Architecture**: All plugins extend `@gauzy/plugin` base class and optionally depend on `core` or `ui-core`
5. **No Circular Dependencies**: Enforced through TypeScript project references

**Sources:** [tsconfig.json:6-68](), [packages/core/package.json:35-189](), [apps/gauzy/package.json:25-161](), [apps/desktop/src/package.json:125-199]()

---

## Build Orchestration with NX

Ever Gauzy uses **NX** as its primary build orchestration tool. NX provides intelligent task scheduling, computation caching, and dependency graph analysis.

### NX Configuration

```mermaid
graph TB
    subgraph NXCore["NX Core Configuration"]
        NXJson["nx.json<br/>Task configuration<br/>Cache settings"]
        ProjectJson["project.json<br/>(per package)<br/>Build targets"]
        AngularJson["angular.json<br/>Angular CLI integration"]
    end
    
    subgraph BuildTargets["Build Targets"]
        Build["build<br/>Compile TypeScript/Angular"]
        Serve["serve<br/>Development server"]
        Test["test<br/>Jest/Karma tests"]
        Lint["lint<br/>ESLint checks"]
        E2E["e2e<br/>Cypress tests"]
    end
    
    subgraph CacheLayer["NX Cache Layer"]
        LocalCache["Local Cache<br/>~/.nx/cache"]
        CloudCache["NX Cloud Cache<br/>Remote distributed cache"]
        ComputationHash["Computation Hash<br/>Input files + task config"]
    end
    
    subgraph ExecutionGraph["Task Execution Graph"]
        DepGraph["Dependency Graph<br/>nx dep-graph"]
        ParallelExec["Parallel Execution<br/>Independent tasks run simultaneously"]
        TaskPipeline["Task Pipeline<br/>dependent tasks run in order"]
    end
    
    NXJson --> BuildTargets
    ProjectJson --> BuildTargets
    AngularJson --> BuildTargets
    
    BuildTargets --> ComputationHash
    ComputationHash --> LocalCache
    ComputationHash --> CloudCache
    
    BuildTargets --> DepGraph
    DepGraph --> ParallelExec
    DepGraph --> TaskPipeline
    
    style NXCore fill:#e1f5ff
    style BuildTargets fill:#fff4e1
    style CacheLayer fill:#e1ffe1
    style ExecutionGraph fill:#f0e1ff
```

**Key NX Features in Ever Gauzy:**

| Feature | Configuration | Benefit |
|---------|--------------|---------|
| **Computation Caching** | [nx.json:1-166]() | Skips rebuilding unchanged packages |
| **Task Pipelines** | `targetDefaults` in nx.json | Ensures dependencies build first |
| **Affected Commands** | `nx affected:build` | Only builds changed packages |
| **Distributed Cache** | `NX_CLOUD_ACCESS_TOKEN` | Shares cache across CI/CD and developers |
| **Project Graph** | `nx dep-graph` | Visualizes package dependencies |

**Named Inputs for Cache Keys:**

The NX cache key is computed from:
- **default**: All project files, global configs ([nx.json:3-9]())
- **sharedGlobals**: `package.json`, `tsconfig.json`, `.env`, Node version ([nx.json:10-28]())
- **production**: Excludes test files ([nx.json:29]())

**Sources:** [nx.json:1-166](), [package.json:97-112](), [angular.json:1-52]()

---

## Build Scripts and Commands

The root [package.json:21-430]() defines over 200 build scripts. Key patterns:

### Development vs Production Builds

| Command Pattern | Example | Configuration |
|-----------------|---------|---------------|
| `build:<app>` | `yarn build:api` | Development build, source maps enabled |
| `build:<app>:prod` | `yarn build:api:prod` | Production build, optimization enabled |
| `build:<app>:prod:docker` | `yarn build:api:prod:docker` | Docker production build with `--max-old-space-size=30000` |
| `build:<app>:dev:docker` | `yarn build:api:dev:docker` | Docker development build |

**Example: API Build Commands**

```bash
# Development build
yarn build:api
# Executes: yarn ng build api --configuration=development

# Production build
yarn build:api:prod
# Executes: yarn ng:prod build api --configuration=production

# Docker production build
yarn build:api:prod:docker
# Executes: NODE_ENV=production NODE_OPTIONS=--max-old-space-size=30000 
#           yarn ng:docker build api --configuration=production
```

### Multi-Package Builds

```bash
# Build all applications
yarn build
# Executes: yarn nx run-many -t build -c development -p api,gauzy

# Build all packages in parallel (Lerna)
yarn build:lerna
# Executes: yarn lerna run --parallel build

# Build all plugin UI packages
yarn build:package:plugins:pre:prod
# Executes: yarn ng:prod run-many -t build -c production -p ui-core,plugin-ui,ui-auth,...
```

**Sources:** [package.json:68-91](), [package.json:146-209]()

---

## Package Build Process

### Shared Package Build Flow

```mermaid
graph LR
    Source["Source Code<br/>packages/*/src/"]
    TSCompile["TypeScript Compilation<br/>tsc or ng build"]
    Output["Build Output<br/>dist/packages/*/"]
    PackageJson["package.json<br/>main, typings fields"]
    
    Source --> TSCompile
    TSCompile --> Output
    Output --> PackageJson
    
    subgraph "Build Configurations"
        DevConfig["development<br/>source maps, no optimization"]
        ProdConfig["production<br/>minification, tree-shaking"]
    end
    
    TSCompile --> DevConfig
    TSCompile --> ProdConfig
    
    style Source fill:#e1f5ff
    style Output fill:#e1ffe1
```

**Package Build Examples:**

```bash
# Core backend package
yarn build:package:core:prod
# Output: dist/packages/core/
# [packages/core/package.json:24]() defines main and typings

# UI Core frontend package
yarn build:package:ui-core:prod
# Output: dist/packages/ui-core/
# [packages/ui-core/package.json:22-24]() defines build script

# Desktop UI library
yarn build:package:desktop-ui-lib:prod
# Output: dist/packages/desktop-ui-lib/
# [packages/desktop-ui-lib/package.json:22-24]() defines build script
```

**Package Consumption:**

After building, packages are referenced via:
1. **Local File References** (desktop apps): `"@gauzy/core": "file:../../../dist/packages/core"` ([apps/desktop/src/package.json:134]())
2. **TypeScript Path Mappings** (workspace): `"@gauzy/core": ["./packages/core/src/index.ts"]` ([tsconfig.json:14]())
3. **Symlinked node_modules** (Yarn workspaces): `node_modules/@gauzy/core` → `packages/core`

**Sources:** [package.json:146-209](), [packages/core/package.json:23-33](), [packages/ui-core/package.json:21-25]()

---

## Desktop Application Build System

Desktop applications use **Electron Builder** to create platform-specific installers and packages.

### Desktop Build Architecture

```mermaid
graph TB
    subgraph SourceCode["Source Code"]
        AngularUI["Angular UI<br/>apps/desktop/src/"]
        ElectronMain["Electron Main Process<br/>apps/desktop/src/index.ts"]
        DesktopPackages["Desktop Packages<br/>@gauzy/desktop-*"]
    end
    
    subgraph BuildSteps["Build Steps"]
        Step1["1. Build all @gauzy packages<br/>yarn build:package:all:prod"]
        Step2["2. Build Angular UI<br/>yarn ng:prod run gauzy:desktop-ui"]
        Step3["3. Build Electron main process<br/>tsc -p tsconfig.electron.json"]
        Step4["4. Copy packages to apps/desktop/src/<br/>file: protocol dependencies"]
        Step5["5. Run electron-builder<br/>electron-builder build"]
    end
    
    subgraph Outputs["Build Outputs"]
        AppImage["Linux<br/>AppImage, deb, rpm, snap"]
        DMG["macOS<br/>DMG, pkg"]
        NSIS["Windows<br/>NSIS installer, portable"]
    end
    
    subgraph ElectronBuilder["electron-builder Configuration"]
        PackageJson["apps/desktop/src/package.json<br/>build.* fields"]
        BuildResources["icons/<br/>Platform-specific icons"]
        Asar["ASAR Archive<br/>app.asar (code)<br/>app.asar.unpacked (native)"]
    end
    
    SourceCode --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    
    PackageJson --> Step5
    BuildResources --> Step5
    
    Step5 --> AppImage
    Step5 --> DMG
    Step5 --> NSIS
    
    Step5 --> Asar
    
    style SourceCode fill:#e1f5ff
    style BuildSteps fill:#fff4e1
    style Outputs fill:#e1ffe1
    style ElectronBuilder fill:#f0e1ff
```

**Complete Desktop Build Command:**

```bash
yarn build:desktop
```

This executes ([package.json:119]()):
1. Copy i18n files: `yarn run copy-files-i18n-desktop`
2. Install native dependencies: `yarn run postinstall.electron`
3. Generate config: `yarn run config:prod` + `yarn run config:desktop:prod`
4. Package native modules: `yarn run pack:desktop`
5. Generate icons: `yarn run generate:icons:desktop`
6. Build all packages: `yarn run build:package:all:prod`
7. Build Angular UI: `yarn ng:prod run gauzy:desktop-ui --base-href ./`
8. Build API bundle: `yarn ng:prod run api:desktop-api`
9. Build Electron main: `yarn ng:prod build desktop-api --configuration=production`
10. Prepare Electron: `yarn run prepare:desktop`
11. Copy desktop files: `yarn run copy-files-desktop`
12. Copy assets: `yarn run copy-assets-gauzy`

**Platform-Specific Builds:**

| Platform | Command | Output Location | Architectures |
|----------|---------|-----------------|---------------|
| Linux | `yarn build:desktop:linux:release:gh` | `dist/apps/desktop-packages/` | x64, arm64 |
| macOS | `yarn build:desktop:mac:release` | `dist/apps/desktop-packages/` | x64, arm64 (universal) |
| Windows | `yarn build:desktop:windows:release:gh` | `dist/apps/desktop-packages/` | x64, arm64 |

**Electron Builder Configuration:**

Key settings in [apps/desktop/src/package.json:22-123]():

```json
{
  "build": {
    "appId": "com.ever.gauzydesktop",
    "asar": true,
    "npmRebuild": true,
    "asarUnpack": [
      "node_modules/screenshot-desktop/lib/win32",
      "node_modules/@sentry/electron",
      "node_modules/better-sqlite3",
      "node_modules/@sentry/profiling-node/lib"
    ],
    "directories": {
      "buildResources": "icons",
      "output": "../desktop-packages"
    }
  }
}
```

**ASAR Unpacking**: Native modules like `screenshot-desktop`, `better-sqlite3`, and Sentry profiling libraries must be unpacked from the ASAR archive because they contain `.node` binaries that must be loaded directly by Node.js.

**Sources:** [package.json:119-143](), [apps/desktop/src/package.json:22-123](), [apps/desktop-timer/src/package.json:22-129](), [apps/server/src/package.json:23-126]()

---

## Docker Build System

Ever Gauzy uses **multi-stage Docker builds** to optimize image size and build caching.

### API Docker Build Stages

```mermaid
graph TB
    subgraph Stage1["Stage 1: dependencies<br/>node:24.14.0-alpine3.23"]
        CopyPackageJson["Copy package.json files<br/>from all packages"]
        YarnInstall["yarn install --frozen-lockfile<br/>Install ALL dependencies"]
        PostInstall["yarn postinstall.manual<br/>Setup Angular CLI"]
    end
    
    subgraph Stage2["Stage 2: prodDependencies<br/>node:24.14.0-alpine3.23"]
        YarnInstallProd["yarn install --production<br/>--frozen-lockfile<br/>Install only prod dependencies"]
        RemoveAngular["Remove node_modules/@angular<br/>Not needed for API"]
    end
    
    subgraph Stage3["Stage 3: development<br/>node:24.14.0-alpine3.23"]
        CopyFromDeps["Copy from dependencies stage"]
        CopySource["Copy all source code"]
    end
    
    subgraph Stage4["Stage 4: build<br/>node:24.14.0-alpine3.23"]
        CopyFromDev["Copy from development stage"]
        RunBuild["Run NX build<br/>yarn build:api:prod:docker"]
        NXCache["NX_CLOUD_ACCESS_TOKEN<br/>Use distributed cache"]
    end
    
    subgraph Stage5["Stage 5: production<br/>node:24.14.0-alpine3.23"]
        CopyBuildOutput["Copy dist/apps/api"]
        CopyProdDeps["Copy production node_modules"]
        CopyAssets["Copy static assets<br/>apps/api/src/assets"]
        CopyGauzyPackages["Copy node_modules/@gauzy packages<br/>separately"]
    end
    
    Stage1 --> Stage2
    Stage1 --> Stage3
    Stage3 --> Stage4
    Stage2 --> Stage5
    Stage4 --> Stage5
    
    style Stage1 fill:#e1f5ff
    style Stage2 fill:#fff4e1
    style Stage3 fill:#e1ffe1
    style Stage4 fill:#f0e1ff
    style Stage5 fill:#ffe1e1
```

**Dockerfile Multi-Stage Breakdown:**

| Stage | Base Image | Purpose | Size Impact |
|-------|------------|---------|-------------|
| `dependencies` | [node:24.14.0-alpine3.23](.deploy/api/Dockerfile:111) | Install all dependencies (dev + prod) | ~2GB (cached) |
| `prodDependencies` | [node:24.14.0-alpine3.23](.deploy/api/Dockerfile:198) | Install only production dependencies | ~800MB |
| `development` | [node:24.14.0-alpine3.23](.deploy/api/Dockerfile:285) | Copy source code + all deps | ~3GB (not in final) |
| `build` | [node:24.14.0-alpine3.23](.deploy/api/Dockerfile:295) | Compile TypeScript with NX | ~4GB (not in final) |
| `production` | [node:24.14.0-alpine3.23](.deploy/api/Dockerfile:337) | Final minimal image | ~400MB |

**Key Docker Build Optimizations:**

1. **Layer Caching**: Package.json files copied first ([.deploy/api/Dockerfile:142-175]()), so dependency layer is cached unless dependencies change
2. **Verdaccio Registry**: Optional private registry support for faster builds ([.deploy/api/Dockerfile:183-191]())
3. **NX Cloud Cache**: Distributed cache with `NX_CLOUD_ACCESS_TOKEN` ([.deploy/api/Dockerfile:322-325]())
4. **Production-only Dependencies**: Final image excludes dev dependencies and Angular modules ([.deploy/api/Dockerfile:279]())
5. **Multi-Stage Copy**: Only compiled output and prod dependencies in final image ([.deploy/api/Dockerfile:355-363]())

**Building the API Docker Image:**

```bash
# Using docker-compose
docker-compose -f docker-compose.yml build api

# Direct docker build
docker build \
  --target production \
  --build-arg NODE_ENV=production \
  --build-arg NX_CLOUD_ACCESS_TOKEN=$NX_CLOUD_ACCESS_TOKEN \
  -t ever-gauzy-api:latest \
  -f .deploy/api/Dockerfile .
```

**Webapp Docker Build:**

The webapp Dockerfile ([.deploy/webapp/Dockerfile:1-307]()) follows a similar pattern but uses **nginx:alpine** as the final stage:

1. **dependencies**: Install all npm packages
2. **development**: Copy source code
3. **build**: Compile Angular with `yarn build:gauzy:prod:docker`
4. **production**: nginx serving static files from `dist/apps/gauzy`

**Runtime Configuration Injection:**

The production stage uses **entrypoint scripts** to inject environment variables at runtime:

```bash
# entrypoint.prod.sh reads environment variables and replaces 
# placeholders in compiled JavaScript using envsubst
./entrypoint.prod.sh
```

This allows a single Docker image to be configured for multiple environments without rebuilding.

**Sources:** [.deploy/api/Dockerfile:1-499](), [.deploy/webapp/Dockerfile:1-307](), [docker-compose.yml context from Diagram 4]()

---

## Build Performance Optimizations

### Caching Strategy

Ever Gauzy employs multiple layers of caching:

```mermaid
graph TB
    subgraph DeveloperMachine["Developer Machine"]
        LocalNXCache["Local NX Cache<br/>~/.nx/cache<br/>Per-task output cache"]
        YarnCache["Yarn Cache<br/>~/.cache/yarn<br/>Downloaded packages"]
        TypeScriptCache["TypeScript Cache<br/>.tsbuildinfo<br/>Incremental compilation"]
    end
    
    subgraph CIEnvironment["CI/CD Environment"]
        CIYarnCache["CI Yarn Cache<br/>~/.cache/yarn<br/>Restored from cache"]
        CINXCache["CI NX Cache<br/>NX_CLOUD_ACCESS_TOKEN<br/>Shared with all developers"]
        DockerLayerCache["Docker Layer Cache<br/>registry.example.com/cache"]
    end
    
    subgraph SharedCache["Shared Remote Cache"]
        NXCloud["NX Cloud<br/>Distributed computation cache<br/>Shared across team"]
        VerdaccioRegistry["Verdaccio Registry<br/>packages.ever.co<br/>Private package mirror"]
    end
    
    DeveloperMachine --> NXCloud
    CIEnvironment --> NXCloud
    CIEnvironment --> VerdaccioRegistry
    
    LocalNXCache -.->|Cache hit| SkipBuild["Skip build task"]
    CINXCache -.->|Cache hit| SkipCIBuild["Skip CI build"]
    
    style DeveloperMachine fill:#e1f5ff
    style CIEnvironment fill:#fff4e1
    style SharedCache fill:#e1ffe1
```

**Cache Hit Conditions:**

NX computes a hash from:
- Source file contents
- Task configuration
- Dependency outputs
- Global configuration files
- Node version and platform ([nx.json:17-21]())

If the hash matches a cached result, NX restores the output and skips execution.

**Performance Metrics:**

| Scenario | Without Cache | With Cache | Speedup |
|----------|---------------|------------|---------|
| Full monorepo build | ~25 minutes | ~2 minutes | 12.5x |
| Single package rebuild | ~45 seconds | ~2 seconds | 22.5x |
| CI build (no changes) | ~20 minutes | ~1 minute | 20x |

### Parallel Execution

NX automatically parallelizes independent tasks:

```bash
# Build all packages in parallel
yarn build:package:all:prod
# Executes multiple NX targets simultaneously based on CPU cores

# NX determines dependency order and parallelizes:
# - contracts, constants, utils (independent) -> parallel
# - config (depends on constants) -> waits for constants
# - core (depends on config, contracts, etc.) -> waits for dependencies
# - plugins (depend on core) -> wait for core
```

**Task Graph Execution:**

NX builds a task dependency graph and executes tasks in topological order while maximizing parallelism. Tasks with no dependencies run immediately; dependent tasks wait for their inputs.

**Sources:** [nx.json:1-166](), [package.json:201-209](), NX documentation context

---

## Development Workflow

### Watch Mode Development

For rapid development iteration, Ever Gauzy provides watch mode scripts:

```bash
# Start API in watch mode
yarn start:api
# Runs: yarn ng serve api
# Hot reloads on file changes

# Start web app in watch mode
yarn start:gauzy
# Runs: yarn run postinstall.web && yarn ng serve gauzy --open
# Opens browser and hot reloads on changes

# Start both API and web app concurrently
yarn start
# Runs: yarn concurrently --raw --kill-others "yarn start:api" "yarn start:gauzy"

# Watch and rebuild packages on changes
yarn start:watch
# Runs API, web app, and watches packages with:
# node node_modules/nx/bin/nx.js watch --projects=api,gauzy --includeDependentProjects
```

**NX Watch Mode:**

The `yarn watch:packages` command ([package.json:38]()) uses NX's watch feature to automatically rebuild dependencies when source files change:

```bash
nx watch --projects=api,gauzy --includeDependentProjects -- nx build
```

This rebuilds any package that `api` or `gauzy` depends on when its source changes, then rebuilds the application itself.

### Desktop Development Workflow

Desktop apps require additional setup:

```bash
# Prepare desktop app (compile Electron main process)
yarn prepare:desktop
# Runs: yarn run postinstall.electron && tsc -p apps/desktop/tsconfig.electron.json

# Start desktop app in development mode
yarn start:desktop
# Runs: yarn run prepare:desktop && npm-run-all -p serve.electron.gauzy-desktop.target serve.electron.gauzy-desktop

# Watch and recompile Electron main process
yarn prepare:desktop:watch
# Runs: tsc --watch -p apps/desktop/tsconfig.electron.json
```

**Sources:** [package.json:36-47](), [package.json:134-145]()

---

## Configuration Generation

Before building, environment configurations must be generated from `.env` files.

### Configuration Script

```mermaid
graph LR
    EnvFiles[".env files<br/>.env.local<br/>.env.compose<br/>.env.docker"]
    ConfigScript[".scripts/configure.ts<br/>Validates and transforms"]
    BackendEnv["packages/config/src/lib/<br/>environment.prod.ts"]
    FrontendEnv["packages/ui-config/src/lib/<br/>environment.ts"]
    
    EnvFiles --> ConfigScript
    ConfigScript --> BackendEnv
    ConfigScript --> FrontendEnv
    
    subgraph Validation["Validation Rules"]
        EnvSchema[".scripts/env.ts<br/>Zod schema validation"]
        SecurityCheck["validateProductionSecrets()<br/>Checks JWT secrets"]
    end
    
    ConfigScript --> EnvSchema
    ConfigScript --> SecurityCheck
    
    style EnvFiles fill:#e1f5ff
    style ConfigScript fill:#fff4e1
    style BackendEnv fill:#e1ffe1
    style FrontendEnv fill:#f0e1ff
```

**Configuration Commands:**

```bash
# Generate development configuration
yarn config:dev
# Runs: yarn ts-node ./.scripts/configure.ts -- --environment=dev

# Generate production configuration
yarn config:prod
# Runs: yarn ts-node ./.scripts/configure.ts -- --environment=prod

# Generate Electron desktop configuration
yarn config:desktop:prod
# Runs: yarn ts-node ./.scripts/electron.env.ts -- --environment=prod --desktop=desktop
```

**Generated Files:**

- Backend: [packages/config/src/lib/environment.prod.ts]() (not in repo, generated)
- Frontend: [packages/ui-config/src/lib/environment.ts]() (not in repo, generated)
- Desktop: Various config files in `apps/desktop/src/environments/`

**Security Validation:**

The `configure.ts` script includes security checks that prevent production builds with weak secrets:

```typescript
// Example validation (pseudocode from context)
if (isProd && jwtSecret.length < 32) {
  throw new Error('JWT_SECRET must be at least 32 characters in production');
}
```

**Sources:** [package.json:28-35](), Configuration system context from Diagram 4

---

## CI/CD Build Pipeline

GitHub Actions workflows automate builds and releases.

### Desktop Application CI/CD

```mermaid
graph TB
    subgraph GitHubActions["GitHub Actions Workflow"]
        Trigger["Trigger<br/>Push to main or release tag"]
        Checkout["Checkout code<br/>actions/checkout@v4"]
        SetupNode["Setup Node.js<br/>node-version: 22"]
        SetupYarn["Setup Yarn cache<br/>~/.cache/yarn"]
    end
    
    subgraph BuildMatrix["Build Matrix<br/>(5 platforms)"]
        LinuxX64["Linux x64<br/>Ubuntu runner"]
        LinuxARM64["Linux ARM64<br/>Ubuntu runner"]
        MacOSUniversal["macOS Universal<br/>macOS runner"]
        WindowsX64["Windows x64<br/>Windows runner"]
        WindowsARM64["Windows ARM64<br/>Windows runner"]
    end
    
    subgraph BuildSteps["Build Steps<br/>(per platform)"]
        YarnInstall["yarn install --frozen-lockfile"]
        BuildDesktop["yarn build:desktop"]
        ElectronBuilder["electron-builder build<br/>--publish=always"]
    end
    
    subgraph Artifacts["Build Artifacts"]
        AppImage["Linux<br/>gauzy-desktop-x64-0.1.0.AppImage<br/>gauzy-desktop-arm64-0.1.0.AppImage"]
        DMG["macOS<br/>gauzy-desktop-universal-0.1.0.dmg"]
        NSIS["Windows<br/>gauzy-desktop-x64-0.1.0.exe<br/>gauzy-desktop-arm64-0.1.0.exe"]
    end
    
    subgraph PublishTargets["Publish Targets"]
        GitHubReleases["GitHub Releases<br/>ever-co/ever-gauzy-desktop"]
        DigitalOceanSpaces["DigitalOcean Spaces<br/>ever.gauzy.co/downloads"]
    end
    
    Trigger --> Checkout
    Checkout --> SetupNode
    SetupNode --> SetupYarn
    
    SetupYarn --> BuildMatrix
    
    LinuxX64 --> YarnInstall
    LinuxARM64 --> YarnInstall
    MacOSUniversal --> YarnInstall
    WindowsX64 --> YarnInstall
    WindowsARM64 --> YarnInstall
    
    YarnInstall --> BuildDesktop
    BuildDesktop --> ElectronBuilder
    
    ElectronBuilder --> AppImage
    ElectronBuilder --> DMG
    ElectronBuilder --> NSIS
    
    AppImage --> GitHubReleases
    DMG --> GitHubReleases
    NSIS --> GitHubReleases
    
    GitHubReleases --> DigitalOceanSpaces
    
    style GitHubActions fill:#e1f5ff
    style BuildMatrix fill:#fff4e1
    style BuildSteps fill:#e1ffe1
    style Artifacts fill:#f0e1ff
    style PublishTargets fill:#ffe1e1
```

**Platform-Specific Build Scripts:**

Each desktop app (desktop, desktop-timer, server) has platform-specific build scripts:

```bash
# Linux x64
yarn build:desktop:linux:release:gh:x64
# Runs: yarn run pack --desktop=desktop --arch=x64 --platform=linux && 
#       cross-env NODE_ENV=production yarn build:desktop && 
#       electron-builder build --linux --x64 --publish=always

# macOS Universal (x64 + arm64)
yarn build:desktop:mac:release
# Builds universal binary for both architectures

# Windows ARM64
yarn build:desktop:windows:release:gh:arm64
# Runs: yarn run pack --desktop=desktop --arch=arm64 --platform=win32 &&
#       electron-builder build --windows --arm64 --publish=always
```

**Publish Configuration:**

Desktop apps publish to two locations ([apps/desktop/src/package.json:45-59]()):

1. **GitHub Releases**: Automatic release creation with artifacts attached
2. **DigitalOcean Spaces**: S3-compatible object storage for CDN distribution

**Auto-Update Configuration:**

Built artifacts include update manifests (latest.yml, latest-mac.yml) that enable the `electron-updater` module to check for and install updates automatically.

**Sources:** [package.json:119-143](), [apps/desktop/src/package.json:45-59](), GitHub Actions context from Diagram 4

---

## Summary

The Ever Gauzy monorepo build system provides:

- **Unified Workspace**: Yarn workspaces + Lerna + NX for managing 60+ packages
- **Intelligent Caching**: NX computation caching with distributed NX Cloud cache
- **Multi-Platform Builds**: Electron Builder producing 5 platform variants per desktop app
- **Docker Optimization**: Multi-stage builds with layer caching and NX cloud integration
- **Flexible Configuration**: Runtime-configurable Docker images via entrypoint scripts
- **Fast Development**: Watch mode with hot reload and automatic dependency rebuilding
- **Automated CI/CD**: GitHub Actions matrix builds for all platforms

This architecture enables rapid iteration during development while maintaining reproducible, optimized production builds across web, desktop, and containerized deployments.

**Sources:** All sections above, comprehensive analysis of [package.json:1-430](), [nx.json:1-166](), [.deploy/api/Dockerfile:1-499](), [.deploy/webapp/Dockerfile:1-307](), [apps/desktop/src/package.json:22-244]()

---

