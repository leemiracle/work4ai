<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang-tidy](.clang-tidy)
- [.gitignore](.gitignore)
- [.vscode/settings.default.json](.vscode/settings.default.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [examples/esbuild-example/package.json](examples/esbuild-example/package.json)
- [examples/python-aiohttp/package.json](examples/python-aiohttp/package.json)
- [examples/python-starlette/package.json](examples/python-starlette/package.json)
- [examples/python-tornado-streaming/package.json](examples/python-tornado-streaming/package.json)
- [examples/python-tornado/package.json](examples/python-tornado/package.json)
- [examples/webpack-example/package.json](examples/webpack-example/package.json)
- [package.json](package.json)
- [rust/perspective-python/build.mjs](rust/perspective-python/build.mjs)
- [rust/perspective-python/requirements.txt](rust/perspective-python/requirements.txt)
- [rust/perspective-viewer/README.md](rust/perspective-viewer/README.md)
- [rust/perspective-viewer/package.json](rust/perspective-viewer/package.json)
- [tools/scripts/workspace.mjs](tools/scripts/workspace.mjs)

</details>



This guide covers installing Perspective, building it from source, and running your first examples. It focuses on the technical setup required to interact with the monorepo and the core library components.

## Scope

This page provides practical instructions for:
- Installing pre-built Perspective packages for JavaScript, Python, or Rust.
- Configuring the development environment and toolchains.
- Building Perspective from source using the unified build system.
- Running the included example applications to verify the installation.
- Basic usage patterns for the `Table` and `View` entities.

---

## Installation from Published Packages

Perspective is published as a set of language-specific libraries. Choose the installation method appropriate for your target environment.

### JavaScript/TypeScript (Browser or Node.js)

Install the core client and viewer packages via `npm`:

```bash
npm install @perspective-dev/client @perspective-dev/viewer
```

For visualization plugins:

```bash
npm install @perspective-dev/viewer-datagrid @perspective-dev/viewer-charts
```

Sources: [examples/webpack-example/package.json:13-16](), [rust/perspective-viewer/package.json:62-63]()

### Python

Install via `pip`:

```bash
pip install perspective-python
```

This includes the native C++ engine bound via Rust/PyO3 and support for JupyterLab widgets via `anywidget`.

Sources: [README.md:13](), [CHANGELOG.md:46]()

### Rust

Add the following crates to your `Cargo.toml`:

```toml
[dependencies]
perspective = "5.3.0"
```

Sources: [README.md:14](), [README.md:82]()

---

## System Requirements and Toolchain

Perspective requires a specific toolchain to compile its C++ core and generate WebAssembly/Python bindings.

### Required Tools

| Tool | Version / Requirement | Role |
|:---|:---|:---|
| **Node.js** | `>=16 <24` | JS build orchestration and package management |
| **pnpm** | Workspace manager | Enforced via `only-allow pnpm` |
| **LLVM** | `17.0.6` | C++ Compilation (Clang/Clangd) |
| **Emscripten** | `4.0.9` | WebAssembly compilation for the browser |
| **Binaryen** | `version_132` | WebAssembly optimization |
| **Pyodide** | `0.29.4` | Python in the browser support |

Sources: [package.json:20-21](), [package.json:16-19](), [package.json:61]()

### Environment Configuration

The repository includes a `.vscode/settings.default.json` which is automatically copied to `settings.json` during post-installation to provide a standard build environment.

```mermaid
graph TD
    subgraph "Build Environment Configuration"
        PostInstall["postinstall:vscode script"]
        VSDefault[".vscode/settings.default.json"]
        VSActive[".vscode/settings.json"]
        TSConfig["tsconfig.json"]
    end

    PostInstall --> VSDefault
    VSDefault -- "copy-if-missing" --> VSActive
    VSActive -- "references" --> TSConfig
```

Sources: [package.json:66](), [.gitignore:3-6]()

---

## Building from Source

### Automated Setup

Perspective uses a monorepo structure managed by `pnpm`. To build the entire project from a fresh clone:

```bash
git clone https://github.com/perspective-dev/perspective
cd perspective
pnpm install
pnpm run setup
```

The `pnpm install` command executes `postinstall` scripts to fetch toolchain binaries (`emsdk`, `binaryen`, `playwright`). The `pnpm run setup` command orchestrates the initial build of all workspace packages.

Sources: [package.json:62-66](), [package.json:74](), [package.json:23-38]()

### Build Process Flow

The build process bridges the C++ core with high-level language runtimes. The following diagram maps the build entities to their code locations.

```mermaid
graph TD
    subgraph "C++ Engine"
        CPP_Core["cpp/perspective/"]
    end

    subgraph "Rust Bindings Layer"
        ClientCrate["rust/perspective-client/"]
        ServerCrate["rust/perspective-server/"]
        PythonCrate["rust/perspective-python/"]
        JSCrate["rust/perspective-js/"]
    end

    subgraph "JS/TS UI Layer"
        ViewerCrate["rust/perspective-viewer/"]
        DatagridPkg["packages/viewer-datagrid/"]
        ChartsPkg["packages/viewer-charts/"]
    end

    subgraph "Build Orchestration"
        BuildMJS["tools/scripts/build.mjs"]
    end

    CPP_Core --> ClientCrate
    ClientCrate --> ServerCrate
    ClientCrate --> PythonCrate
    ClientCrate --> JSCrate
    JSCrate --> ViewerCrate
    ViewerCrate --> DatagridPkg
    ViewerCrate --> ChartsPkg
    BuildMJS -- "runs" --> ClientCrate
```

Sources: [package.json:70-72](), [package.json:23-38](), [rust/perspective-viewer/package.json:62]()

---

## Running Examples

The `examples/` directory contains various integration patterns, from simple bundler setups to complex Python servers.

### Basic Webpack Integration

The Webpack example shows how to import and use the `@perspective-dev/viewer` custom element.

```javascript
// From examples/webpack-example/src/index.js
import perspective from "@perspective-dev/client";
import "@perspective-dev/viewer";
import "@perspective-dev/viewer-datagrid";
import "@perspective-dev/viewer-charts";

const worker = await perspective.worker();
const table = await worker.table(data);
const viewer = document.querySelector("perspective-viewer");
await viewer.load(table);
```

Sources: [examples/webpack-example/package.json:12-17]()

### Python Server Examples

Perspective supports various Python web frameworks for streaming data to a browser client.

| Example | Framework | Script |
|:---|:---|:---|
| `python-tornado` | Tornado | `server.py` |
| `python-starlette` | Starlette | `server.py` |
| `python-aiohttp` | Aiohttp | `server.py` |

Sources: [examples/python-tornado/package.json:7](), [examples/python-starlette/package.json:7](), [examples/python-aiohttp/package.json:7]()

---

## Basic Usage Patterns

### Data Flow: Table to Viewer

The following diagram bridges the Natural Language concepts of "Data" and "Visualization" to the specific Code Entities used in Perspective.

```mermaid
graph LR
    subgraph "Natural Language Space"
        RawData["Raw Data (Arrow/JSON/CSV)"]
        Query["Query (Aggs/Filters/Groups)"]
        Display["Visual Display"]
    end

    subgraph "Code Entity Space"
        TableClass["perspective.table() [Table]"]
        ViewClass["table.view() [View]"]
        ViewerElement["<perspective-viewer> [Custom Element]"]
    end

    RawData -- "load/update" --> TableClass
    Query -- "ViewConfig" --> ViewClass
    TableClass -- "load()" --> ViewerElement
    ViewClass -- "internal state" --> ViewerElement
    ViewerElement -- "render" --> Display
```

Sources: [README.md:16-20](), [README.md:40-43]()

### Configuration Persistence

The `<perspective-viewer>` state can be serialized and restored using `save()` and `restore()`. This includes plugin selection, aggregations, and expressions.

```javascript
// Restore a specific view state
await viewer.restore({
    plugin: "Datagrid",
    group_by: ["Category"],
    aggregates: { "Sales": "sum" },
    expressions: ["\"Sales\" * 1.1"]
});
```

Sources: [README.md:30-34](), [CHANGELOG.md:132]()

---

## Common Development Commands

| Command | Action |
|:---|:---|
| `pnpm run build` | Compiles all packages using `tools/scripts/build.mjs`. |
| `pnpm run test` | Executes the full test suite via `tools/scripts/test.mjs`. |
| `pnpm run clean` | Removes build artifacts via `tools/scripts/clean.mjs`. |
| `pnpm run lint` | Runs linting checks across the monorepo. |
| `pnpm run bench` | Runs performance benchmarks via `tools/scripts/bench.mjs`. |

Sources: [package.json:71](), [package.json:73](), [package.json:77](), [package.json:81](), [package.json:85]()

---

