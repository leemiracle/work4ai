<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 4 Monorepo Organization · fetched 2026-11-19 -->

# Monorepo Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/package.json](docs/package.json)
- [examples/esbuild-example/package.json](examples/esbuild-example/package.json)
- [examples/python-aiohttp/package.json](examples/python-aiohttp/package.json)
- [examples/python-starlette/package.json](examples/python-starlette/package.json)
- [examples/python-tornado-streaming/package.json](examples/python-tornado-streaming/package.json)
- [examples/python-tornado/package.json](examples/python-tornado/package.json)
- [examples/webpack-example/package.json](examples/webpack-example/package.json)
- [package.json](package.json)
- [packages/viewer-datagrid/src/ts/event_handlers/focus.ts](packages/viewer-datagrid/src/ts/event_handlers/focus.ts)
- [packages/viewer-datagrid/src/ts/event_handlers/keydown/edit_keydown.ts](packages/viewer-datagrid/src/ts/event_handlers/keydown/edit_keydown.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/column_header.ts](packages/viewer-datagrid/src/ts/style_handlers/column_header.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/focus.ts](packages/viewer-datagrid/src/ts/style_handlers/focus.ts)
- [packages/viewer-datagrid/src/ts/style_handlers/group_header.ts](packages/viewer-datagrid/src/ts/style_handlers/group_header.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [rust/perspective-viewer/package.json](rust/perspective-viewer/package.json)

</details>



## Purpose and Scope

This document describes the monorepo structure of the Perspective repository, including workspace configuration, package management strategy, and organizational principles. It covers the high-level layout of the codebase and how different packages relate to each other through the pnpm workspace system.

Perspective is a multi-language project bridging C++, Rust, JavaScript, and Python. The monorepo structure allows for atomic changes across these boundaries, ensuring that a change in the C++ engine or Rust core is reflected immediately in the JavaScript bindings and UI components.

For details about specific packages and their purposes, see [Package Catalog](#4.2). For information about build scripts and orchestration, see [Build Scripts and Orchestration](#4.3). For developer workflow and commands, see [Development Workflow](#4.4).

---

## Monorepo Structure

Perspective is organized as a **pnpm workspace monorepo**. The root `package.json` serves as the workspace coordinator, defining workspace members and providing unified build/test/development commands.

The monorepo architecture enables:
- **Shared toolchain configuration** across all JavaScript/TypeScript packages.
- **Atomic cross-package changes** through unified versioning.
- **Consistent build orchestration** via root-level scripts in `tools/scripts/`.
- **Simplified dependency management** using a central dependency catalog in `pnpm-workspace.yaml`.

### Directory Structure

```mermaid
graph TB
    Root["Repository Root<br/>(package.json)"]
    
    subgraph Tools["tools/"]
        ToolsTest["test/<br/>@perspective-dev/test"]
        ToolsScripts["scripts/<br/>Build orchestration"]
        ToolsPlugin["esbuild-plugin/<br/>@perspective-dev/esbuild-plugin"]
        ToolsBench["bench/<br/>Benchmarking"]
    end
    
    subgraph Packages["packages/"]
        PkgReact["react/<br/>@perspective-dev/react"]
        PkgDatagrid["viewer-datagrid/<br/>@perspective-dev/viewer-datagrid"]
        PkgCharts["viewer-charts/<br/>@perspective-dev/viewer-charts"]
        PkgAnywidget["anywidget/<br/>@perspective-dev/anywidget"]
        PkgJupyter["jupyterlab/<br/>@perspective-dev/jupyterlab"]
        PkgCLI["cli/<br/>@perspective-dev/cli"]
    end
    
    subgraph Rust["rust/"]
        RustJS["perspective-js/<br/>@perspective-dev/client"]
        RustViewer["perspective-viewer/<br/>@perspective-dev/viewer"]
        RustPython["perspective-python/<br/>perspective-python (PyPI)"]
        RustServer["perspective-server/<br/>@perspective-dev/server"]
        RustMeta["metadata/<br/>@perspective-dev/metadata"]
    end
    
    subgraph Other["Other Workspaces"]
        Examples["examples/*/<br/>blocks, webpack, react, etc."]
        Docs["docs/<br/>@perspective-dev/docs"]
    end
    
    Root --> Tools
    Root --> Packages
    Root --> Rust
    Root --> Examples
    Root --> Docs
```

**Sources:** [package.json:23-38](), [pnpm-workspace.yaml:1-21]()

---

## Workspace Configuration

The workspace configuration is defined in `pnpm-workspace.yaml` and the root `package.json`. It uses a "catalog" feature to centralize dependency versions across all packages.

### Workspace Members

| Category | Workspace Pattern | Description |
|----------|------------------|-------------|
| Tools | `tools/test`, `tools/scripts`, `tools/esbuild-plugin`, `tools/bench` | Build tooling, test utilities, and performance benchmarks |
| Packages | `packages/*` | UI components, plugins, and framework integrations |
| Rust | `rust/*` | Core engine, WASM/JS bindings, Python bindings, and Server logic |
| Examples | `examples/*` | Example applications and integration demos |
| Docs | `docs` | Documentation site and project gallery |

**Sources:** [pnpm-workspace.yaml:1-21](), [package.json:23-38]()

### Package Manager Configuration

The repository uses:
- **pnpm** as the package manager (enforced via `preinstall` script [package.json:61]()).
- **Dependency Catalogs**: Common dependencies like `d3`, `react`, and `playwright` are managed in a central `catalog` in `pnpm-workspace.yaml` [pnpm-workspace.yaml:23-100]().
- **Private workspace root**: The root `package.json` is marked `"private": true` [package.json:2]().

**Sources:** [package.json:1-15](), [pnpm-workspace.yaml:23-100]()

---

## Package Dependency Graph

Packages within the monorepo reference each other using the `workspace:` protocol. This ensures that changes in core packages (like `@perspective-dev/client`) are immediately reflected in dependent packages (like `@perspective-dev/viewer`) during local development.

### Workspace Dependency Pattern

```mermaid
graph LR
    subgraph Core["Core Packages"]
        Client["@perspective-dev/client<br/>(rust/perspective-js)"]
        Viewer["@perspective-dev/viewer<br/>(rust/perspective-viewer)"]
        Server["@perspective-dev/server<br/>(rust/perspective-server)"]
    end
    
    subgraph Plugins["Viewer Plugins"]
        Datagrid["@perspective-dev/viewer-datagrid"]
        Charts["@perspective-dev/viewer-charts"]
    end
    
    subgraph Integration["Integration Packages"]
        React["@perspective-dev/react"]
        Jupyter["@perspective-dev/jupyterlab"]
        Anywidget["@perspective-dev/anywidget"]
    end
    
    Client --> Viewer
    Client --> Server
    Viewer --> Datagrid
    Viewer --> Charts
    Viewer --> React
    Viewer --> Jupyter
    Jupyter --> Anywidget
    
    subgraph Examples["Example Apps"]
        WebpackEx["webpack-example"]
        EsbuildEx["esbuild-example"]
    end

    Client --> WebpackEx
    Viewer --> WebpackEx
    Client --> EsbuildEx
    Viewer --> EsbuildEx
```

**Sources:** [package.json:41-48](), [rust/perspective-viewer/package.json:61-65](), [examples/webpack-example/package.json:12-17](), [examples/esbuild-example/package.json:12-18]()

---

## Package Naming Conventions

### NPM Packages (JavaScript/TypeScript)

All published JavaScript packages use the `@perspective-dev` scope:

| Package Name | Directory | Purpose |
|--------------|-----------|---------|
| `@perspective-dev/client` | `rust/perspective-js` | Core client API and WebAssembly module |
| `@perspective-dev/viewer` | `rust/perspective-viewer` | Main viewer custom element (Rust/Yew based) |
| `@perspective-dev/viewer-datagrid` | `packages/viewer-datagrid` | High-performance datagrid plugin |
| `@perspective-dev/viewer-charts` | `packages/viewer-charts` | WebGL-based visualization plugins |
| `@perspective-dev/react` | `packages/react` | React component wrappers |
| `@perspective-dev/server` | `rust/perspective-server` | Node.js/Server-side engine integration |

**Sources:** [rust/perspective-viewer/package.json:2](), [package.json:41-48](), [pnpm-workspace.yaml:5-19]()

### Python Packages

- `perspective-python` - Core Python bindings, built from `rust/perspective-python` [package.json:34]().

---

## Versioning Strategy

All packages in the monorepo share a **unified version number**, currently `5.3.0`. This ensures compatibility across the entire ecosystem.

The version is declared in:
- Root `package.json` [package.json:7]()
- Each workspace package's `package.json` [rust/perspective-viewer/package.json:3]()
- The `version.mjs` script [package.json:87]() is responsible for updating these values across the monorepo.

**Sources:** [package.json:7](), [rust/perspective-viewer/package.json:3](), [CHANGELOG.md:1]()

---

## Root Package Scripts

The root `package.json` provides the primary entry points for development:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `node tools/scripts/build.mjs` | Full monorepo build (JS/WASM/Python) |
| `test` | `node tools/scripts/test.mjs` | Run all tests |
| `setup` | `node tools/scripts/setup.mjs` | Environment setup and dependency installation |
| `lint` | `node tools/scripts/lint.mjs` | Run linters across the repository |
| `clean` | `node tools/scripts/clean.mjs` | Wipe all build artifacts |

**Sources:** [package.json:60-89]()

---

## Toolchain Requirements

Perspective requires specific toolchain versions to ensure deterministic builds of the C++ and WASM components:

- **Emscripten**: `4.0.9` [package.json:16]()
- **LLVM**: `17.0.6` [package.json:18]()
- **Binaryen**: `version_132` [package.json:17]()
- **Node.js**: `>=16 <24` [package.json:21]()

Installation of these tools is automated via `postinstall` scripts:
- `postinstall:emsdk` calls `tools/scripts/install_emsdk.mjs` [package.json:64]().
- `install_llvm` calls `tools/scripts/install_llvm.mjs` [package.json:67]().

**Sources:** [package.json:16-22](), [package.json:62-68]()

---

## Summary

The Perspective monorepo is a complex, multi-language project coordinated by **pnpm** and **Cargo**. It uses a centralized dependency catalog to manage third-party libraries and unified build scripts to handle the compilation of C++, Rust, and TypeScript.

For implementation details of specific organizational aspects, see:
- [Workspace Structure](#4.1) - Directory layout and conventions
- [Package Catalog](#4.2) - Complete package descriptions
- [Build Scripts and Orchestration](#4.3) - Build system details
- [Development Workflow](#4.4) - Day-to-day development commands

---

