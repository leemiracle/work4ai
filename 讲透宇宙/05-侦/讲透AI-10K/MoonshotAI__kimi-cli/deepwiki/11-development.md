<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 11 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/kaos/.pre-commit-config.yaml](packages/kaos/.pre-commit-config.yaml)
- [packages/kosong/.pre-commit-config.yaml](packages/kosong/.pre-commit-config.yaml)

</details>



This page provides an overview of the development workflow for contributors to the `kimi-cli` codebase. The repository is a `uv` workspace containing multiple Python packages, a React-based web UI, and a visualization dashboard. Development is coordinated through a comprehensive [Makefile]() that exposes targets for setup, formatting, checking, testing, and building.

As a parent page, this guide outlines the high-level development environment, build pipeline, and developer tools. For deep technical details on specific subsystems, refer to the child pages listed below.

**Subpages:**
- [Project Structure](#11.1) — Monorepo layout, `src/kimi_cli` structure, `packages/`, `web/`, `vis/`, `docs/`, `tests/`, and build artifacts
- [Testing](#11.2) — Test fixtures in `conftest.py`, `pytest` usage, test organization (`tests/`, `tests_e2e/`, `tests_ai/`), and mock/echo providers
- [Build and Distribution](#11.3) — Makefile targets, `uv` workflow, PyInstaller binary builds, web/vis asset embedding, install scripts, and multi-platform support
- [Release Process and CI](#11.4) — GitHub Actions workflows (`ci-*`, `release-kosong.yml`, `release-kimi-cli.yml`, docs-pages, translator), versioning, changelog generation, and PyPI publishing
- [PyKaos System Abstraction](#11.5) — `KaosPath` usage, platform detection, local/ssh backends, shell integration, and utilities from `packages/kaos`
- [Code Quality and Formatting](#11.6) — `make format`/`check`/`test` targets, `ruff`, `pyright`, `biome`, and pre-commit hooks with `prek`
- [KLIPs - Design Proposals](#11.7) — Kimi CLI Improvement Proposal (KLIP) process, architectural decisions captured in `klips/`, and how to write and submit a KLIP
- [Kimi SDK](#11.8) — `kimi-sdk` Python package as a thin wrapper around `kosong`, covering the `Kimi` class, generate/step functions, and programmatic agent workflows
- [Documentation Site](#11.9) — VitePress docs site: `docs/` layout, en/zh localization, `.vitepress` config and theme, and docs generation/translation workflows

Sources: [Makefile:1-166](), [CONTRIBUTING.md:1-7]()

---

## Prerequisites and Initial Setup

The repository uses `uv` as the primary package manager for workspace management and dependency resolution. Node.js and npm are required for web and visualization UI development. Pre-commit hooks are managed via `prek` [^1] and configured using [.pre-commit-config.yaml]() and package-level configurations like [packages/kosong/.pre-commit-config.yaml]() and [packages/kaos/.pre-commit-config.yaml]().

| Tool | Purpose |
|------|---------|
| `uv` | Workspace sync, dependency management, script execution |
| `ruff` | Python linting and auto-formatting |
| `pyright` | Static type checking |
| `pytest` | Unit and integration testing |
| `npm` | Web UI build (Vite), formatting (Biome) |
| `prek` | Git pre-commit hook management [.pre-commit-config.yaml:1-16]() |
| `PyInstaller` | Standalone binary packaging |

All developer workflows begin with `make prepare`, which sets up the development environment:

```sh
git clone https://github.com/MoonshotAI/kimi-cli.git
cd kimi-cli
make prepare
```

For details on monorepo layout and workspace packages, see [Project Structure](#11.1). For environment setup specifics, see [Build and Distribution](#11.3).

Sources: [.pre-commit-config.yaml:1-16](), [packages/kosong/.pre-commit-config.yaml:1-15](), [packages/kaos/.pre-commit-config.yaml:1-15]()

---

## Development Lifecycle Workflow

The development lifecycle spans local environment configuration, iterative editing, formatting, type checking, and pre-commit verification.

Diagram: Development Lifecycle Pipeline
```mermaid
graph TD
    subgraph "Setup"
    A["git clone"] --> B["make prepare"]
    B --> C["download deps"]
    B --> D["install prek"]
    B --> E["uv sync"]
    end
    
    subgraph "Iteration"
    E --> F{"Work area?"}
    F -->|Python| G["Edit src/ or packages/"]
    F -->|Web UI| H["Edit web/ or vis/"]
    
    G --> I["make format-kimi-cli"]
    I --> J["make check-kimi-cli"]
    J --> K["make test-kimi-cli"]
    
    H --> L["make web-back / web-front"]
    L --> M["make format-web"]
    M --> N["make check-web"]
    end
    
    subgraph "Verification"
    K --> O["git commit"]
    N --> O
    O --> P["prek run --all-files"]
    P --> Q["git push & CI"]
    end
```

For detailed information on code formatting, linters, and type checkers, see [Code Quality and Formatting](#11.6). For testing procedures and test suites, see [Testing](#11.2).

Sources: [.pre-commit-config.yaml:1-16]()

---

## Build Pipeline Architecture

The build process compiles Python packages, bundles static assets for the web and visualization UIs, injects build metadata, and generates standalone binaries or wheel distributions.

Diagram: Build Pipeline Architecture
```mermaid
graph TB
    subgraph "Inputs"
    PY["src/kimi_cli/*.py"]
    PKG["packages/*/src/"]
    WEB["web/src/**/*.tsx"]
    VIS["vis/src/**/*.tsx"]
    end
    
    subgraph "Build Scripts"
    S1["scripts/build_web.py"]
    S2["scripts/build_vis.py"]
    S3["scripts/inject_build_sha.py"]
    S4["kimi.spec"]
    end
    
    subgraph "Artifacts"
    W1["src/kimi_cli/web/static/"]
    W2["src/kimi_cli/vis/static/"]
    W3["src/kimi_cli/_build_info.py"]
    DIST["dist/*.whl & dist/kimi"]
    end
    
    WEB --> S1 --> W1
    VIS --> S2 --> W2
    PY --> S3 --> W3
    W1 --> DIST
    W2 --> DIST
    W3 --> DIST
    PKG --> DIST
    S4 --> DIST
```

For details on Makefile build targets, PyInstaller binary packaging, and release scripts, see [Build and Distribution](#11.3). For CI workflows and PyPI publishing, see [Release Process and CI](#11.4).

Sources: [.github/pull_request_template.md:1-25]()

---

