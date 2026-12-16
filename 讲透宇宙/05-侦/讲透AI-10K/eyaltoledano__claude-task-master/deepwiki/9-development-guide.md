<!-- source: DeepWiki mcp.deepwiki.com · repo eyaltoledano/claude-task-master · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/src/ui/components/header.component.ts](apps/cli/src/ui/components/header.component.ts)
- [apps/cli/src/utils/ui.ts](apps/cli/src/utils/ui.ts)
- [apps/cli/tsconfig.json](apps/cli/tsconfig.json)
- [apps/mcp/package.json](apps/mcp/package.json)
- [apps/mcp/tests/integration/tools/generate.tool.test.ts](apps/mcp/tests/integration/tools/generate.tool.test.ts)
- [jest.config.js](jest.config.js)
- [jest.resolver.cjs](jest.resolver.cjs)
- [packages/build-config/package.json](packages/build-config/package.json)
- [packages/build-config/src/tsdown.base.ts](packages/build-config/src/tsdown.base.ts)
- [packages/tm-core/package.json](packages/tm-core/package.json)
- [packages/tm-core/src/modules/config/managers/config-manager.spec.ts](packages/tm-core/src/modules/config/managers/config-manager.spec.ts)
- [packages/tm-core/src/modules/config/services/config-loader.service.spec.ts](packages/tm-core/src/modules/config/services/config-loader.service.spec.ts)
- [packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts](packages/tm-core/src/modules/config/services/runtime-state-manager.service.spec.ts)
- [packages/tm-core/src/modules/loop/loop-domain.spec.ts](packages/tm-core/src/modules/loop/loop-domain.spec.ts)
- [packages/tm-core/src/modules/tasks/validation/task-id.ts](packages/tm-core/src/modules/tasks/validation/task-id.ts)
- [tests/integration/cli/complex-cross-tag-scenarios.test.js](tests/integration/cli/complex-cross-tag-scenarios.test.js)
- [tsdown.config.ts](tsdown.config.ts)
- [turbo.json](turbo.json)

</details>



This guide provides comprehensive information for developers contributing to Task Master. It covers the development environment setup, build system, testing infrastructure, CI/CD pipeline, release process, and architectural principles that govern the codebase.

For user-facing installation instructions, see [Installation and Setup](#1.1). For information about the monorepo package structure, see [Monorepo Structure](#1.3). For detailed architectural guidelines including business logic separation rules, see [Architecture Patterns](#9.6).

---

## Monorepo Package Architecture

Task Master uses a monorepo structure with two primary directories: `apps/*` for deployable applications and `packages/*` for shared libraries.

**Diagram: Monorepo Package Dependency Graph**

```mermaid
graph TB
    subgraph apps["apps/*"]
        CLI["@tm/cli<br/>(apps/cli)"]
        MCP["@tm/mcp<br/>(apps/mcp)"]
        EXTENSION["extension<br/>(apps/extension)"]
    end
    
    subgraph packages["packages/*"]
        CORE["@tm/core<br/>(packages/tm-core)"]
        BUILD["@tm/build-config<br/>(packages/build-config)"]
        CLAUDE["@tm/claude-code-plugin<br/>(packages/claude-code-plugin)"]
    end
    
    CLI --> CORE
    MCP --> CORE
    EXTENSION --> CORE
    
    CLI -.build.-> BUILD
    MCP -.build.-> BUILD
    CORE -.build.-> BUILD
```

**Package Responsibility Table**

| Package | Type | Purpose | Key Dependencies |
|---------|------|---------|------------------|
| `@tm/cli` | App | Command-line interface | `@tm/core`, commander, inquirer, chalk [apps/cli/package.json:24-37]() |
| `@tm/mcp` | App | MCP server for AI integration | `@tm/core`, fastmcp, zod [apps/mcp/package.json:24-29]() |
| `@tm/core` | Package | Core business logic & storage | @supabase/supabase-js, zod, simple-git [packages/tm-core/package.json:35-43]() |
| `@tm/build-config` | Package | Shared build configuration | tsup [packages/build-config/package.json:26-28]() |
| `@tm/claude-code-plugin` | Package | Claude Code slash commands | N/A |

**Sources:**
- [apps/cli/package.json:1-62]()
- [apps/mcp/package.json:1-55]()
- [packages/tm-core/package.json:1-53]()
- [packages/build-config/package.json:1-30]()

---

## Development Workflow

**Diagram: Development Commands and Build Pipeline**

```mermaid
graph TB
    DEV_START["npm ci<br/>Install dependencies"]
    
    subgraph "Development Commands"
        TYPECHECK["npm run turbo:typecheck<br/>tsc --noEmit"]
        FORMAT["npm run format<br/>@biomejs/biome"]
        BUILD["npm run turbo:build<br/>tsdown build"]
        TEST["npm run test:coverage<br/>vitest + jest"]
    end
    
    subgraph "Build Outputs"
        DIST["dist/<br/>task-master.js<br/>mcp-server.js"]
        COVERAGE["coverage/<br/>HTML reports"]
    end
    
    DEV_START --> TYPECHECK
    DEV_START --> FORMAT
    DEV_START --> BUILD
    DEV_START --> TEST
    
    BUILD --> DIST
    TEST --> COVERAGE
```

**Development Environment Setup**

1. **Prerequisites**
   - Node.js >= 20.0.0 (specified in [apps/cli/package.json:50-52]())
   - npm (for workspace management)

2. **Initial Setup**
   ```bash
   # Clone repository
   git clone https://github.com/eyaltoledano/claude-task-master.git
   cd claude-task-master
   
   # Install dependencies
   npm ci
   ```

3. **Development Commands**

| Command | Purpose | Configuration |
|---------|---------|---------------|
| `npm run turbo:typecheck` | Type check all packages | [turbo.json:34-42]() |
| `npm run format` | Fix code formatting | [packages/tm-core/package.json:31]() |
| `npm run turbo:build` | Build all packages | [tsdown.config.ts:33-46]() |
| `npm run test:coverage` | Run tests with coverage | [jest.config.js:1-77]() |

**Sources:**
- [apps/cli/package.json:12-22]()
- [packages/tm-core/package.json:22-31]()
- [tsdown.config.ts:1-46]()
- [turbo.json:1-76]()

---

## Build System

Task Master uses `tsdown` (based on tsup/esbuild) for building, configured through [tsdown.config.ts:1-46]().

**Entry Points**

The build system compiles two primary entry points defined in [tsdown.config.ts:35-38]():

| Entry Point | Source | Output | Purpose |
|-------------|--------|--------|---------|
| `task-master` | `scripts/dev.js` | `dist/task-master.js` | CLI executable |
| `mcp-server` | `mcp-server/server.js` | `dist/mcp-server.js` | MCP server |

**Environment Variable Injection**

The build system injects `TM_PUBLIC_*` environment variables at build time through `getBuildTimeEnvs()` [tsdown.config.ts:10-31](). It also injects the `TM_PUBLIC_VERSION` from `package.json` [tsdown.config.ts:18]().

**Dependency Bundling Strategy**

The configuration in [tsdown.config.ts:43]() specifies:
- **Bundle internal packages**: `/^@tm\//` (all workspace packages)
- **Keep external**: All npm packages (via `baseConfig` in [packages/build-config/src/tsdown.base.ts:36]())

For more details, see [Build System](#9.2).

**Sources:**
- [tsdown.config.ts:1-46]()
- [packages/build-config/src/tsdown.base.ts:1-51]()

---

## Testing Framework

Task Master uses a dual testing setup: **Vitest** for unit tests and **Jest** for integration tests.

**Test Runner Mapping**

| Runner | Package/Scope | Purpose |
|--------|---------------|---------|
| **Vitest** | `@tm/core`, `@tm/cli`, `@tm/mcp` | Unit and unit-integration tests [packages/tm-core/package.json:23-27]() |
| **Jest** | `tests/integration/` | E2E and complex cross-tag scenarios [jest.config.js:15]() |

**Example Integration Test**

Integration tests use `child_process.execSync` to run the built CLI artifact [tests/integration/cli/complex-cross-tag-scenarios.test.js:16-23]():

```javascript
const binPath = path.join(__dirname, '..', '..', '..', 'dist', 'task-master.js');
// ...
execSync(`node ${binPath} init --yes`, { stdio: 'pipe' });
```

For more details, see [Testing Framework](#9.3).

**Sources:**
- [jest.config.js:1-77]()
- [apps/cli/package.json:16-22]()
- [packages/tm-core/package.json:23-27]()
- [tests/integration/cli/complex-cross-tag-scenarios.test.js:1-35]()

---

## CI/CD Pipeline

The GitHub Actions CI pipeline is defined in [.github/workflows/ci.yml:1-224]() and runs on every push to `main`/`next` and all pull requests.

**CI Job Breakdown**

| Job | Purpose | Key Steps |
|-----|---------|-----------|
| `install` | Cache dependencies | `npm ci`, cache `node_modules` [line 25]() |
| `format-check` | Linting | `npm run format-check` [line 48]() |
| `typecheck` | Static analysis | `npm run turbo:typecheck` [line 107]() |
| `build` | Compile artifacts | `npm run turbo:build`, upload `dist/` [line 137]() |
| `test` | Verification | `npm run test:coverage` [line 176]() |

For more details, see [CI/CD Pipeline](#9.4).

**Sources:**
- [.github/workflows/ci.yml:1-224]()

---

## Release Process

Task Master uses **Changesets** for version management.

**Release Steps**

1. **Create Changeset**: Run `npx changeset` to document changes.
2. **Validation**: CI validates that changesets only reference public packages like `task-master-ai` [.github/workflows/ci.yml:76-106]().
3. **Versioning**: Changesets updates `package.json` and `CHANGELOG.md`.
4. **Publishing**: Artifacts are published to npm.

For more details, see [Release Process](#9.5).

**Sources:**
- [.github/workflows/ci.yml:76-106]()

---

## Architecture Patterns

**Code-to-Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        STORAGE["Storage Layer"]
        AUTH["Auth System"]
        VALIDATION["Task Validation"]
    end

    subgraph "Code Entity Space"
        S_IMPL["packages/tm-core/src/storage/"]
        A_IMPL["packages/tm-core/src/auth/"]
        V_IMPL["packages/tm-core/src/modules/tasks/validation/task-id.ts"]
    end

    STORAGE --- S_IMPL
    AUTH --- A_IMPL
    VALIDATION --- V_IMPL
```

**Key Architectural Constraints**

- **Business Logic Isolation**: All core logic must reside in `@tm/core` [packages/tm-core/package.json:4]().
- **Storage Abstraction**: Supports both `file` and `api` (Hamster) storage types [apps/cli/src/ui/components/header.component.ts:26]().
- **Task ID Validation**: Centralized validation for local (numeric/dot) and API (prefixed) IDs [packages/tm-core/src/modules/tasks/validation/task-id.ts:7-15]().

For more details, see [Architecture Patterns](#9.6).

**Sources:**
- [packages/tm-core/package.json:8-21]()
- [packages/tm-core/src/modules/tasks/validation/task-id.ts:1-175]()
- [apps/cli/src/ui/components/header.component.ts:1-85]()

---

