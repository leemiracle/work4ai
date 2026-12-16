<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 12 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/feature_request.yml
- CHANGELOG.md
- CONTRIBUTING.md
- package.json
- packages/cli/package.json
- packages/core/package.json
- packages/studio/package.json
- pnpm-lock.yaml

</details>



This guide is intended for developers who want to contribute to InkOS or extend its functionality. It covers the development environment setup, monorepo structure, build system, and common development workflows.

For detailed information about specific aspects of development:
- Project structure and organization: see [Project Structure](#12.1)
- Daily development workflows and scripts: see [Development Workflow](#12.2)
- Adding new agents, commands, or genres: see [Extending the System](#12.3)

For understanding the overall architecture before modifying code, refer to the [Architecture](#3) section.

## Development Environment Requirements

InkOS is built as a pnpm workspace monorepo with the following requirements:

| Requirement | Version | Notes |
|------------|---------|-------|
| Node.js | >=20.0.0 | ESM modules required [package.json:38]() |
| pnpm | >=9.0.0 | Workspace features used [package.json:39]() |
| TypeScript | ^5.8.0 | Shared across packages [packages/core/package.json:69]() |

All packages are configured as ESM modules (`"type": "module"` in [packages/cli/package.json:24]() and [packages/core/package.json:20]()). The codebase uses TypeScript for type safety and compiles to JavaScript in the `dist/` directories.

**Sources:** [package.json:37-40](), [packages/cli/package.json:24](), [packages/core/package.json:20](), [CONTRIBUTING.md:13]()

## Monorepo Architecture

InkOS uses a three-package monorepo structure with workspace dependencies. Version 1.6.0 introduces a unified interaction kernel shared across CLI, TUI, and Studio, along with the Skill system and Interactive Film capabilities [CHANGELOG.md:3-16]().

```mermaid
graph TB
    subgraph "Root Workspace (inkos)"
        rootPkg["package.json<br/>Workspace orchestration<br/>version: 1.6.0"]
        scripts["scripts/<br/>prepare-package-for-publish.mjs<br/>verify-no-workspace-protocol.mjs"]
    end
    
    subgraph cli["packages/cli"]
        cliPkg["package.json<br/>@actalk/inkos<br/>version: 1.6.0"]
        cliSrc["src/<br/>CLI + TUI (React/Ink)"]
        cliDist["dist/<br/>Compiled JS<br/>Binary: inkos"]
    end
    
    subgraph core["packages/core"]
        corePkg["package.json<br/>@actalk/inkos-core<br/>version: 1.6.0"]
        coreSrc["src/<br/>Agents, Pipeline, State"]
        coreDist["dist/<br/>Library exports"]
        coreGenres["genres/<br/>Genre profile configs"]
    end

    subgraph studio["packages/studio"]
        studioPkg["package.json<br/>@actalk/inkos-studio<br/>version: 1.6.0"]
        studioSrc["src/<br/>Hono API + Vite/React UI"]
        studioDist["dist/<br/>Static assets + Server JS"]
    end
    
    rootPkg --> cliPkg
    rootPkg --> corePkg
    rootPkg --> studioPkg
    
    cliPkg -->|"workspace:*"| corePkg
    cliPkg -->|"workspace:*"| studioPkg
    studioPkg -->|"workspace:*"| corePkg
    
    cliSrc -->|"tsc"| cliDist
    coreSrc -->|"tsc"| coreDist
    studioSrc -->|"vite/tsc"| studioDist
    
    scripts -.->|"prepack/publish"| cliPkg
    scripts -.->|"prepack/publish"| corePkg
    scripts -.->|"prepack/publish"| studioPkg
```

**Sources:** [package.json:1-47](), [packages/cli/package.json:1-75](), [packages/core/package.json:1-72](), [packages/studio/package.json:1-76]()

### Package Responsibilities

The monorepo separates concerns into three primary packages:

**`@actalk/inkos` (packages/cli)**
- Provides the `inkos` command-line binary [packages/cli/package.json:25-27]().
- Implements the TUI (Terminal User Interface) using React and Ink [packages/cli/package.json:57-61]().
- Includes the `inkos interact` command for OpenClaw compatibility [CHANGELOG.md:36]().

**`@actalk/inkos-core` (packages/core)**
- Exports the library API for agents, pipeline, and state management [packages/core/package.json:21-36]().
- Contains all business logic, genre profile configurations, and the interactive-film evaluator [packages/core/package.json:28-35,40]().
- Implements the 10-agent pipeline (Radar to Reviser) [packages/core/package.json:4]().

**`@actalk/inkos-studio` (packages/studio)**
- Provides the Web Workbench interface.
- Includes a Hono-based Node.js server (`src/api/index.ts`) and a Vite-powered React frontend [packages/studio/package.json:22-24,48]().
- Supports real-time SSE updates, the "InkOS Play" open-world mode, and the new Skill system [CHANGELOG.md:9-15]().

**Sources:** [packages/cli/package.json:51-62](), [packages/core/package.json:57-66](), [packages/studio/package.json:33-60]()

## Workspace Scripts

The root `package.json` orchestrates workspace-wide operations using pnpm's recursive execution:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `pnpm -r build` | Compile all packages to `dist/` [package.json:27]() |
| `dev` | `pnpm -r --parallel dev` | Parallel watch mode for all packages [package.json:28]() |
| `test` | `pnpm -r test` | Run vitest in all packages [package.json:29]() |
| `typecheck` | `pnpm -r typecheck` | TypeScript type checking without emit [package.json:31]() |
| `release` | `pnpm build && pnpm test` | Full validation before release [package.json:35]() |

**Sources:** [package.json:26-36]()

## Build and Compilation Process

```mermaid
graph LR
    subgraph "Source Files"
        cliTS["packages/cli/src/**/*.ts"]
        coreTS["packages/core/src/**/*.ts"]
        studioTS["packages/studio/src/**/*.{ts,tsx}"]
    end
    
    subgraph "Compilers"
        tscCLI["tsc (CLI)"]
        tscCore["tsc (Core)"]
        viteStudio["Vite + tsc (Studio)"]
    end
    
    subgraph "Build Artifacts"
        cliJS["packages/cli/dist/"]
        coreJS["packages/core/dist/"]
        studioDist["packages/studio/dist/"]
    end
    
    cliTS --> tscCLI --> cliJS
    coreTS --> tscCore --> coreJS
    studioTS --> viteStudio --> studioDist
```

Both `cli` and `core` use standard TypeScript compilation with `tsc`. `studio` uses a hybrid approach: `vite build` for the client-side React app and `tsc` for the Hono server [packages/studio/package.json:25-27]().

**Sources:** [packages/cli/package.json:44](), [packages/core/package.json:52](), [packages/studio/package.json:25-27]()

## Publishing Workflow

The publishing process uses lifecycle hooks and specialized scripts to manage workspace dependencies:

1. **prepack** (`prepare-package-for-publish.mjs`): Converts `workspace:*` dependencies to concrete version numbers [packages/cli/package.json:40]().
2. **verify** (`verify-no-workspace-protocol.mjs`): Ensures no workspace protocols leak into the final manifest [package.json:33]().
3. **postpack** (`restore-package-json.mjs`): Restores the original `package.json` with `workspace:*` [packages/cli/package.json:41]().

**Sources:** [packages/cli/package.json:40-42](), [packages/core/package.json:49-51](), [packages/studio/package.json:19-21](), [package.json:33]()

## Development Workflow Example

Typical development cycle:

```bash
# Initial setup
pnpm install

# Start parallel watch mode (CLI, Core, Studio)
pnpm dev

# Run tests for a specific package
pnpm --filter @actalk/inkos-core test

# Run type checking
pnpm typecheck
```

For detailed development workflows including testing strategies and debugging, see [Development Workflow](#12.2).

**Sources:** [package.json:27-31](), [CONTRIBUTING.md:5-11]()

## Testing Infrastructure

All packages use Vitest for testing. 

| Package | Test Command | Notes |
|---------|-------------|-------|
| CLI | `vitest run --passWithNoTests` | Includes TUI component tests [packages/cli/package.json:47]() |
| Core | `vitest run` | Covers agents and pipeline logic [packages/core/package.json:54]() |
| Studio | `vitest run` | API and frontend logic tests [packages/studio/package.json:29]() |

**Sources:** [packages/cli/package.json:47,69](), [packages/core/package.json:54,70](), [packages/studio/package.json:29,73]()

## Version Management

All packages share a synchronized version number (currently 1.6.0):
- Root `package.json`: `"version": "1.6.0"` [package.json:3]()
- CLI `package.json`: `"version": "1.6.0"` [packages/cli/package.json:3]()
- Core `package.json`: `"version": "1.6.0"` [packages/core/package.json:3]()
- Studio `package.json`: `"version": "1.6.0"` [packages/studio/package.json:3]()

**Sources:** [package.json:3](), [packages/cli/package.json:3](), [packages/core/package.json:3](), [packages/studio/package.json:3]()

---

