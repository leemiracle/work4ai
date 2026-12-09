<!-- source: DeepWiki mcp.deepwiki.com · repo apple/embedding-atlas · page 5 Development · fetched 2026-11-28 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/backend/embedding_atlas/__init__.py](packages/backend/embedding_atlas/__init__.py)
- [packages/embedding-atlas/package.json](packages/embedding-atlas/package.json)
- [packages/viewer/src/assets/icons.ts](packages/viewer/src/assets/icons.ts)

</details>



This page provides an overview of the development environment and workflow for the Embedding Atlas project. The codebase is organized as a monorepo with multiple programming languages and specialized build toolchains. This page introduces the key concepts and points to detailed documentation in child pages.

**Navigation:**
- For detailed build system and CI/CD information, see [Build System and CI/CD](#5.1)
- For local development setup instructions, see [Development Setup](#5.2)
- For documentation generation details, see [Documentation System](#5.3)
- For testing procedures and strategy, see [Testing Strategy](#5.4)

## Monorepo Structure

The project uses npm workspaces to manage multiple packages in a single repository. The workspace is defined at the repository root in `package.json`.

**Workspace Organization**
```mermaid
graph TB
    ROOT["@embedding-atlas/workspace<br/>package.json<br/>Root workspace"]
    
    subgraph "Frontend Packages"
        UTILS["@embedding-atlas/utils<br/>packages/utils"]
        COMPONENT["@embedding-atlas/component<br/>packages/component"]
        VIEWER["@embedding-atlas/viewer<br/>packages/viewer"]
        TABLE["@embedding-atlas/table<br/>packages/table"]
        ATLAS["embedding-atlas<br/>packages/embedding-atlas"]
    end
    
    subgraph "WASM Packages"
        UMAP_WASM["@embedding-atlas/umap-wasm<br/>packages/umap-wasm"]
        DENSITY["@embedding-atlas/density-clustering<br/>packages/density-clustering"]
    end
    
    subgraph "Backend & Docs"
        BACKEND["@embedding-atlas/backend<br/>packages/backend"]
        EXAMPLES["@embedding-atlas/examples<br/>packages/examples"]
        DOCS["@embedding-atlas/docs<br/>packages/docs"]
    end
    
    ROOT --> UTILS
    ROOT --> COMPONENT
    ROOT --> VIEWER
    ROOT --> TABLE
    ROOT --> ATLAS
    ROOT --> UMAP_WASM
    ROOT --> DENSITY
    ROOT --> BACKEND
    ROOT --> EXAMPLES
    ROOT --> DOCS
    
    COMPONENT --> UTILS
    VIEWER --> COMPONENT
    ATLAS --> VIEWER
    ATLAS --> TABLE
    ATLAS --> UMAP_WASM
    ATLAS --> DENSITY
```

Sources: [package.json:1-29](), [package-lock.json:1-27]()

The workspace configuration defines nine package locations under `workspaces` [package.json:4-14](). Each package has its own `package.json` file and can depend on other packages within the monorepo. The main distributable package is `embedding-atlas` [packages/embedding-atlas/package.json:2](), which exports framework-specific entry points for React and Svelte [packages/embedding-atlas/package.json:45-58]().

## Multi-Language Development

The project integrates five programming languages, each serving a specific purpose:

| Language | Purpose | Build Tool | Output Location |
|----------|---------|------------|-----------------|
| TypeScript/JavaScript | Frontend components, UI | Vite, esbuild | `packages/*/dist/` |
| Python | Backend API, ML algorithms | uv, setuptools | `packages/backend/dist/` |
| Rust | Density clustering algorithm | wasm-pack | `packages/density-clustering/` |
| C++ | UMAP projection algorithm | Emscripten | `packages/umap-wasm/` |
| WGSL | GPU shaders | Vite (inline) | Bundled in JS |

**Language Integration Architecture**
```mermaid
graph LR
    subgraph "Source Files"
        TS["TypeScript<br/>.ts, .svelte files"]
        PY["Python<br/>.py files"]
        RS["Rust<br/>.rs files"]
        CPP["C++<br/>.cpp, .h files"]
        WGSL["WGSL<br/>shader code"]
    end
    
    subgraph "Build Tools"
        VITE["Vite<br/>vite.config.ts"]
        UV["uv<br/>pyproject.toml"]
        WASM_PACK["wasm-pack<br/>Cargo.toml"]
        EMSCRIPTEN["emcc<br/>Makefile"]
    end
    
    subgraph "Artifacts"
        JS_BUNDLE["JavaScript<br/>dist/*.js"]
        PY_WHEEL["Python Wheel<br/>dist/*.whl"]
        WASM["WebAssembly<br/>*.wasm"]
    end
    
    TS --> VITE
    PY --> UV
    RS --> WASM_PACK
    CPP --> EMSCRIPTEN
    WGSL --> VITE
    
    VITE --> JS_BUNDLE
    UV --> PY_WHEEL
    WASM_PACK --> WASM
    EMSCRIPTEN --> WASM
```

Sources: [.github/workflows/ci.yml:30-43](), [package.json:16-20]()

## Development Scripts

The root `package.json` defines workspace-level scripts that orchestrate builds and checks across all packages:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `./scripts/build.sh` | Build all JavaScript and Python packages |
| `test` | `npm run test -w ...` | Run tests for WASM and utility packages |
| `check` | `npm run check -w ...` | Type-check TypeScript packages |
| `check-format` | `prettier -c . && uvx ruff ...` | Verify code formatting |

Sources: [package.json:16-20]()

The `build` script [package.json:17]() orchestrates the complete build process by invoking `scripts/build.sh`, which builds packages in dependency order. The `check` script [package.json:19]() runs `svelte-check` on all TypeScript packages containing Svelte components.

## Key Development Workflows

### Building Packages Locally

To build all packages from source:

```bash
# Install JavaScript dependencies
npm ci

# Build WebAssembly modules (requires Emscripten and Rust)
./scripts/build_wasm.sh

# Build all packages
npm run build
```

The WASM build step requires Emscripten 4.0.13 and Rust toolchain [.github/workflows/ci.yml:40-48](). See [Development Setup](#5.2) for detailed environment configuration.

### Type Checking

Type checking is performed using `svelte-check` for packages with TypeScript and Svelte components:

```bash
npm run check
```

This runs `npm run check` in each TypeScript workspace [package.json:19]().

### Code Formatting

The project uses Prettier for JavaScript/TypeScript and Ruff for Python:

```bash
# Check formatting (CI mode)
npm run check-format

# Fix formatting
npx prettier --write .
uvx ruff format
```

Sources: [package.json:20]()

## CI/CD Integration

The continuous integration pipeline is defined in `.github/workflows/ci.yml` and runs on push to main, pull requests, and releases. The CI workflow:

1. Sets up build environment (Node.js 24, Python 3.11, Emscripten, Rust)
2. Generates demo data with caching
3. Builds WASM modules
4. Builds all JavaScript and Python packages
5. Runs type checks and tests
6. Publishes to npm, PyPI, and GitHub Pages on release

For detailed CI/CD documentation, see [Build System and CI/CD](#5.1).

Sources: [.github/workflows/ci.yml:1-204]()

## Package Distribution

The build system produces multiple distributable artifacts:

**npm Distribution (`embedding-atlas`)**
- Main entry point: `dist/index.js` [packages/embedding-atlas/package.json:46-48]()
- React integration: `dist/react.js` [packages/embedding-atlas/package.json:50-52]()
- Svelte integration: `svelte/index.js` [packages/embedding-atlas/package.json:54-58]()

**PyPI Distribution (`embedding-atlas`)**
- Command-line tool: `embedding_atlas.cli`
- Jupyter widget: `embedding_atlas.widget`
- FastAPI server: `embedding_atlas.server`
- Streamlit component: `embedding_atlas.streamlit`

**GitHub Pages**
- Documentation site built with VitePress
- Location: `packages/docs/.vitepress/dist/`

Sources: [packages/embedding-atlas/package.json:41-58](), [packages/backend/embedding_atlas/__init__.py:1-4]()

## CI/CD Pipeline Architecture

The continuous integration and deployment system is defined in [.github/workflows/ci.yml:1-153]() and handles building, testing, and publishing all packages.

**CI/CD Pipeline Flow**
```mermaid
graph TD
    subgraph "Triggers"
        PUSH["push to main<br/>lines 4-6"]
        PR["pull_request<br/>lines 7-9"]
        RELEASE["release published<br/>lines 10-12"]
        MANUAL["workflow_dispatch<br/>lines 13-18"]
    end
    
    subgraph "Setup Phase"
        CHECKOUT["actions/checkout@v4<br/>lines 24-25"]
        NODE_SETUP["actions/setup-node@v3<br/>Node.js 22<br/>lines 27-30"]
        PYTHON_SETUP["actions/setup-python@v4<br/>Python 3.11<br/>lines 32-35"]
        EMSDK_SETUP["mymindstorm/setup-emsdk@v14<br/>Emscripten 4.0.13<br/>lines 37-40"]
        UV_SETUP["astral-sh/setup-uv@v5<br/>lines 42-43"]
    end
    
    subgraph "Build Phase"
        NPM_INSTALL["npm ci<br/>line 46"]
        CACHE_DEMO["actions/cache@v4<br/>Demo data cache<br/>lines 48-52"]
        GEN_DEMO["uv run generate_demo_data.py<br/>lines 54-56"]
        BUILD_WASM["./scripts/build_wasm.sh<br/>lines 58-59"]
        BUILD_PACKAGES["./scripts/build.sh<br/>lines 61-62"]
        RUN_TESTS["./scripts/test.sh<br/>lines 64-65"]
    end
    
    subgraph "Artifacts"
        NODE_ARTIFACT["node-dist<br/>packages/embedding-atlas/<br/>lines 67-71"]
        PYTHON_ARTIFACT["python-dist<br/>packages/backend/dist/<br/>lines 73-77"]
        DOCS_ARTIFACT["docs pages artifact<br/>packages/docs/.vitepress/dist/<br/>lines 79-82"]
    end
    
    subgraph "Publishing"
        PYPI_PUBLISH["publish-pypi job<br/>PyPI release<br/>lines 84-106"]
        NPM_PUBLISH["publish-npmjs job<br/>npm registry<br/>lines 108-134"]
        PAGES_PUBLISH["publish-pages job<br/>GitHub Pages<br/>lines 136-152"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    RELEASE --> CHECKOUT
    MANUAL --> CHECKOUT
    
    CHECKOUT --> NODE_SETUP
    NODE_SETUP --> PYTHON_SETUP
    PYTHON_SETUP --> EMSDK_SETUP
    EMSDK_SETUP --> UV_SETUP
    
    UV_SETUP --> NPM_INSTALL
    NPM_INSTALL --> CACHE_DEMO
    CACHE_DEMO --> GEN_DEMO
    GEN_DEMO --> BUILD_WASM
    BUILD_WASM --> BUILD_PACKAGES
    BUILD_PACKAGES --> RUN_TESTS
    
    RUN_TESTS --> NODE_ARTIFACT
    RUN_TESTS --> PYTHON_ARTIFACT
    RUN_TESTS --> DOCS_ARTIFACT
    
    NODE_ARTIFACT --> NPM_PUBLISH
    PYTHON_ARTIFACT --> PYPI_PUBLISH
    DOCS_ARTIFACT --> PAGES_PUBLISH
```

Sources: [.github/workflows/ci.yml:1-153]()

### Build Environment Requirements

The CI pipeline establishes a comprehensive build environment with specific tool versions:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | 22 | JavaScript package builds |
| Python | 3.11 | Backend package and demo data |
| Emscripten | 4.0.13 | WebAssembly compilation |
| uv | latest | Python package management |

Sources: [.github/workflows/ci.yml:27-43]()

## WebAssembly Compilation Process

The WebAssembly modules require a complex build process involving third-party C++ libraries and Rust code compilation.

**WASM Build Dependencies and Compilation**
```mermaid
graph TD
    subgraph "Source Languages"
        RUST_SRC["Rust source<br/>density-clustering package"]
        CPP_SRC["C++ source<br/>umap-wasm/src/*.cpp"]
    end
    
    subgraph "Third Party C++ Libraries"
        UMAPPP["umappp<br/>e6a0ad380594e8b67c3b5f1ba4b1e201c1cf33a7"]
        KNNCOLLE["knncolle<br/>513dc09b8a681274da83df97c3d5b353a2b61c4b"]
        CPPKMEANS["CppKmeans<br/>v3.1.2"]
        EIGEN["Eigen<br/>3.4.0"]
        HNSWLIB["hnswlib<br/>v0.8.0"]
        NNDESCENT["nndescent<br/>514275f263be010712530a95e56ffc9b81b9110b"]
    end
    
    subgraph "Build Tools"
        DOWNLOAD_DEPS["download_dependencies.sh<br/>Git clone + checkout"]
        EMCC["emcc compiler<br/>Emscripten toolchain"]
        WASM_PACK["wasm-pack<br/>Rust to WASM"]
    end
    
    subgraph "Build Outputs"
        UMAP_RUNTIME["runtime.js<br/>UMAP WASM module"]
        DENSITY_WASM["density-clustering WASM<br/>Clustering module"]
    end
    
    DOWNLOAD_DEPS --> UMAPPP
    DOWNLOAD_DEPS --> KNNCOLLE
    DOWNLOAD_DEPS --> CPPKMEANS
    DOWNLOAD_DEPS --> EIGEN
    DOWNLOAD_DEPS --> HNSWLIB
    DOWNLOAD_DEPS --> NNDESCENT
    
    CPP_SRC --> EMCC
    UMAPPP --> EMCC
    KNNCOLLE --> EMCC
    CPPKMEANS --> EMCC
    EIGEN --> EMCC
    HNSWLIB --> EMCC
    NNDESCENT --> EMCC
    
    RUST_SRC --> WASM_PACK
    
    EMCC --> UMAP_RUNTIME
    WASM_PACK --> DENSITY_WASM
```

Sources: [packages/umap-wasm/third_party/download_dependencies.sh:1-74](), [packages/umap-wasm/Makefile:1-34](), [scripts/build_wasm.sh:1-19]()

### UMAP WASM Compilation Details

The UMAP WebAssembly module compilation process involves specific Emscripten compiler flags and includes multiple C++ libraries:

**Compilation Configuration:**
- **Compiler:** `emcc` with C++20 standard [packages/umap-wasm/Makefile:4]()
- **Optimization:** `-O3` with SIMD support (`-msimd128`) [packages/umap-wasm/Makefile:4,28]()
- **Environment:** Web environment with memory growth support [packages/umap-wasm/Makefile:24-26]()
- **Output:** Single-file modularized JavaScript module [packages/umap-wasm/Makefile:25,29-30]()

**Source Files Compiled:**
- Core UMAP implementation: [packages/umap-wasm/Makefile:1]()
  - `src/umap.cpp` - Main UMAP algorithm
  - `src/knn.cpp` - K-nearest neighbors
  - `src/memory.cpp` - Memory management
- nndescent integration: [packages/umap-wasm/Makefile:8-12]()
  - Distance calculations, nearest neighbor descent, random projection trees

Sources: [packages/umap-wasm/Makefile:1-34]()

### Third-Party Dependency Management

The `download_dependencies.sh` script manages third-party C++ libraries with specific commit hashes to ensure reproducible builds:

**Key Dependencies:**
- **umappp:** BSD 2-Clause License, commit `e6a0ad3` [packages/umap-wasm/third_party/download_dependencies.sh:43]()
- **knncolle:** MIT License, commit `513dc09` [packages/umap-wasm/third_party/download_dependencies.sh:46]()
- **Eigen:** Mozilla Public License 2.0, version `3.4.0` [packages/umap-wasm/third_party/download_dependencies.sh:61]()
- **hnswlib:** Apache License 2.0, version `v0.8.0` [packages/umap-wasm/third_party/download_dependencies.sh:67]()

The script includes a patch application for the nndescent library [packages/umap-wasm/third_party/download_dependencies.sh:71-73]().

Sources: [packages/umap-wasm/third_party/download_dependencies.sh:1-74]()

## Development Environment Setup

To set up a development environment for embedding-atlas:

### Prerequisites

1. **Node.js 22+** for JavaScript package development
2. **Python 3.11+** with uv package manager for backend development
3. **Emscripten 4.0.13** for WebAssembly compilation
4. **Git** for third-party dependency management

### Build Process

1. **Install JavaScript dependencies:**
   ```bash
   npm ci
   ```

2. **Generate demo data (cached):**
   ```bash
   cd packages/docs && uv run generate_demo_data.py
   ```

3. **Build WebAssembly modules:**
   ```bash
   ./scripts/build_wasm.sh
   ```

4. **Build all packages:**
   ```bash
   ./scripts/build.sh
   ```

5. **Run tests:**
   ```bash
   ./scripts/test.sh
   ```

Sources: [.github/workflows/ci.yml:45-65]()

The build system produces three main artifact types: Node.js distributions for npm publishing, Python wheels for PyPI, and documentation sites for GitHub Pages deployment [.github/workflows/ci.yml:67-82]().

---

