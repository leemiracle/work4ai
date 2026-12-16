<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/fava · page 5 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/docs-pages.yml](.github/workflows/docs-pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [biome.jsonc](biome.jsonc)
- [constraints-old.txt](constraints-old.txt)
- [contrib/deployment.rst](contrib/deployment.rst)
- [contrib/docker/Dockerfile](contrib/docker/Dockerfile)
- [contrib/docker/README.md](contrib/docker/README.md)
- [docs/changelog.rst](docs/changelog.rst)
- [docs/conf.py](docs/conf.py)
- [docs/development.rst](docs/development.rst)
- [docs/index.rst](docs/index.rst)
- [docs/usage.rst](docs/usage.rst)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This guide provides high-level information for developers working on or with Fava. It covers environment setup, the build system, and the development workflow. For deep dives into specific subsystems, refer to the child pages linked below.

- [Build System](#5.1) — Detail the build process using `Makefile`, `npm`/`esbuild` for frontend assets, `uv` for Python environment management, and `hatch_build.py` for packaging.
- [Testing and CI/CD](#5.2) — Explain the testing framework (`pytest`, `vitest`), snapshot testing, and GitHub Actions integration.
- [Command Line Interface](#5.3) — Document the CLI for running and configuring Fava, including flags and environment variables.
- [Release Process](#5.4) — Document how releases are versioned and published to PyPI and Docker.

## Development Environment Setup

Fava requires recent versions of Python (>= 3.10), Node.js (>= 22.18), and `uv` for dependency management.

### Setup Process

The setup relies on `uv` to manage Python environments and `npm` for frontend dependencies.

```mermaid
graph TB
    Clone["Clone Repository"] --> Env["Setup Environment (make dev)"]
    Env --> PythonDeps["uv sync"]
    Env --> NPMDeps["npm install"]
    Env --> PreCommit["prek install"]
    
    subgraph "Code Entity Space"
        Env --> Makefile_dev["Makefile:17-22"]
        PythonDeps --> pyproject["pyproject.toml:62-96"]
        NPMDeps --> pkg_json["frontend/package.json:47-74"]
    end
```

To initialize the environment:
1. Clone the repository.
2. Run `make dev` to create a `.venv`, install dependencies, and setup pre-commit hooks via `prek` [[Makefile:17-22](), [pyproject.toml:62-69]()].
3. Start Fava in debug mode: `fava --debug path/to/ledger.beancount` [[docs/development.rst:30-31]()].

Sources: [Makefile:17-22](), [pyproject.toml:5-69](), [docs/development.rst:7-31](), [frontend/package.json:13-15]()

## Build System Overview

Fava uses a `Makefile` to orchestrate the polyglot build process. Frontend assets are bundled into the Python package's static directory.

### Build Orchestration

```mermaid
graph LR
    subgraph "Frontend Sources"
        TS["TypeScript/Svelte"]
        CSS["LightningCSS"]
    end

    subgraph "Build Tools"
        npm_run["npm run build"]
        esbuild["esbuild"]
        uv_run["uv run"]
    end

    subgraph "Artifacts"
        AppJS["src/fava/static/app.js"]
        BQL["frontend/src/codemirror/bql-grammar.ts"]
    end

    TS --> npm_run
    npm_run --> esbuild
    esbuild --> AppJS
    uv_run --> BQL
```

| Component | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Python Env** | Managed by `uv` | `uv.lock`, `pyproject.toml` |
| **Frontend** | Bundled by `esbuild` | `frontend/build.ts`, `frontend/package.json` |
| **Packaging** | Handled by `hatchling` | `hatch_build.py`, `pyproject.toml` |
| **BQL Grammar** | Generated from Python | `contrib/scripts.py` |

For details, see [Build System](#5.1).

Sources: [Makefile:1-13](), [pyproject.toml:98-100](), [frontend/package.json:6-12](), [hatch_build.py:1-20]()

## Testing and Quality Assurance

Fava maintains a strict quality bar using automated testing and linting.

- **Backend Testing**: Powered by `pytest`. It includes snapshot testing to verify HTML output and ledger filtering [[Makefile:69-79](), [pyproject.toml:82-87]()].
- **Frontend Testing**: Uses `vitest` (invoked via `npm run test`) to validate Svelte components and logic [[frontend/package.json:10-11](), [Makefile:67-68]()].
- **Linting**: Orchestrated by `prek` (a `pre-commit` wrapper). It runs `ruff` for Python and `biome`/`eslint` for frontend code [[.pre-commit-config.yaml:1-44](), [Makefile:53-57]()].

For details, see [Testing and CI/CD](#5.2).

Sources: [Makefile:53-81](), [pyproject.toml:197-208](), [.pre-commit-config.yaml:1-44](), [.github/workflows/test.yml:16-45]()

## Release and Distribution

Releases are automated via GitHub Actions. The process includes:
1. Building the frontend assets.
2. Generating translation `.mo` files.
3. Packaging into wheels and source distributions (`sdist`) using `uv build` [[Makefile:138-141](), [pyproject.toml:119-148]()].
4. Publishing to PyPI [[.github/workflows/publish.yml:38-43]()].

For details, see [Release Process](#5.4).

Sources: [Makefile:138-141](), [pyproject.toml:119-148](), [.github/workflows/publish.yml:1-43]()

---

