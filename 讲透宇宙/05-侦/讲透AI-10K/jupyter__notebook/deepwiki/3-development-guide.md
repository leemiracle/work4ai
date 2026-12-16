<!-- source: DeepWiki mcp.deepwiki.com · repo jupyter/notebook · page 3 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitpod.yml](.gitpod.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [nx.json](nx.json)
- [packages/docmanager-extension/tsconfig.json](packages/docmanager-extension/tsconfig.json)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This guide provides instructions for developers who want to contribute to or build on top of Jupyter Notebook. It covers setting up a development environment, building the application, running tests, and the overall development workflow. For information about extending Jupyter Notebook with custom extensions, see [Extension Development](#4).

## Setting Up a Development Environment

The Jupyter Notebook repository follows a monorepo structure with both Python and TypeScript/JavaScript components. Setting up a proper development environment requires configuring both language ecosystems.

### Prerequisites

- Python 3.9 or later
- NodeJS (version specified in pyproject.toml)
- Git

### Basic Setup

```bash
# Create and activate a conda/mamba environment
mamba create -n notebook -c conda-forge python nodejs -y
mamba activate notebook

# Install package in development mode with dev dependencies
pip install -e ".[dev,docs,test]"

# Install JavaScript dependencies and build packages
jlpm
jlpm build

# Link the notebook extension and schemas
jlpm develop

# Enable the server extension
jupyter server extension enable notebook
```

After completing these steps, you can start Jupyter Notebook with:

```bash
jupyter notebook
```

Sources:
[CONTRIBUTING.md:10-72]()
[pyproject.toml:1-39]()

### Development Environment Structure

```mermaid
graph TD
    subgraph "Development Environment"
        PIP["pip install -e .[dev,docs,test]"]
        JLPM["jlpm (yarn)"]
        BUILD["jlpm build"]
        DEVELOP["jlpm develop"]
        SERVER_EXT["jupyter server extension enable notebook"]
    end
    
    subgraph "Project Components"
        PYTHON_CODE["Python Backend Code"]
        TS_CODE["TypeScript Frontend Code"]
        EXTENSIONS["Lab Extensions"]
    end
    
    PIP --> PYTHON_CODE
    JLPM --> TS_CODE
    BUILD --> EXTENSIONS
    DEVELOP --> LINK["Link Extensions to Jupyter Server"]
    SERVER_EXT --> ENABLE["Enable Notebook Extension"]
    
    PYTHON_CODE --> RUN["jupyter notebook"]
    TS_CODE --> RUN
    LINK --> RUN
    ENABLE --> RUN
```

Sources:
[CONTRIBUTING.md:10-72]()
[README.md:84-91]()

## Build System

Jupyter Notebook uses a sophisticated build system to handle both Python and TypeScript/JavaScript components.

### Python Build System

The Python components use `hatchling` as the build backend, which is specified in the `pyproject.toml` file. The build system handles packaging of Python code, as well as including compiled JavaScript assets.

```mermaid
graph LR
    subgraph "Python Build System"
        HATCH["hatchling"]
        PY_SRC["Python Source"]
        JS_ASSETS["JavaScript Assets"]
        PY_PKG["Python Package"]
    end
    
    PY_SRC --> HATCH
    JS_ASSETS --> HATCH
    HATCH --> PY_PKG
```

Sources:
[pyproject.toml:1-5]()
[pyproject.toml:77-112]()

### JavaScript Build System

The JavaScript components use a monorepo approach with package dependencies managed by Lerna and a build system that leverages nx for task caching.

```mermaid
graph TD
    subgraph "JavaScript Build System"
        JLPM["jlpm/yarn"]
        LERNA["Lerna"]
        NX["nx Task Caching"]
        WEBPACK["Webpack"]
        TS_SRC["TypeScript Source"]
        JS_LIB["JavaScript Libraries"]
    end
    
    JLPM --> LERNA
    LERNA --> NX
    NX --> WEBPACK
    TS_SRC --> WEBPACK
    WEBPACK --> JS_LIB
```

Sources:
[nx.json:1-36]()
[pyproject.toml:152-170]()

### Build Commands

| Command | Description |
|---------|-------------|
| `jlpm build` | Build all packages |
| `jlpm watch` | Watch for changes and rebuild automatically |
| `jlpm build:test` | Build tests |
| `jlpm build:prod` | Build for production |
| `hatch build` | Build Python package |

Sources:
[CONTRIBUTING.md:38-48]()
[pyproject.toml:174-184]()

### Tasks Caching

The repository uses Lerna's caching system (via nx) to speed up rebuilds by avoiding rebuilding packages that haven't changed.

```mermaid
graph TD
    subgraph "Tasks Caching System"
        CHANGE["Code Changes"]
        NX_CACHE["nx Cache"]
        CHECK["Check Dependencies"]
        BUILD_ALL["Build All"]
        BUILD_CHANGED["Build Changed Only"]
    end
    
    CHANGE --> CHECK
    CHECK --> NX_CACHE
    NX_CACHE -- "Cache Hit" --> BUILD_CHANGED
    NX_CACHE -- "Cache Miss" --> BUILD_ALL
```

You can visualize the dependency graph between packages using:

```bash
npx nx graph
```

Sources:
[CONTRIBUTING.md:142-161]()
[nx.json:3-34]()

## Development Workflow

### Code Styling and Formatting

Jupyter Notebook uses automatic code formatters to maintain consistent style:

- **Python**: Uses `black` for formatting and `ruff` for linting
- **TypeScript/JavaScript**: Uses `prettier` for formatting

The project uses pre-commit hooks to automatically format code when committing changes.

```mermaid
graph LR
    subgraph "Code Formatting Workflow"
        CODE["Write Code"]
        COMMIT["Git Commit"]
        PRECOMMIT["pre-commit Hooks"]
        FORMAT["Automatic Formatting"]
        PUSH["Git Push"]
    end
    
    CODE --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT --> FORMAT
    FORMAT --> PUSH
```

Sources:
[CONTRIBUTING.md:174-220]()
[.pre-commit-config.yaml:1-87]()

### Running Tests

#### JavaScript Tests

```bash
# Build tests
jlpm run build:test

# Run tests
jlpm run test
```

#### End-to-End Tests

End-to-end tests use Playwright and are located in the `ui-tests` folder:

```bash
cd ui-tests
jlpm
jlpm playwright install

# Start Jupyter server
jlpm start

# In another terminal, run tests
jlpm test
```

You can run tests in headed mode with:

```bash
jlpm test --headed
```

```mermaid
graph TD
    subgraph "Testing Framework"
        JS_TESTS["JavaScript Unit Tests"]
        E2E_TESTS["End-to-End Tests"]
        PLAYWRIGHT["Playwright"]
        SERVER["Jupyter Server"]
        BROWSER["Browser Tests"]
    end
    
    JS_TESTS -- "jlpm run test" --> RESULTS1["Test Results"]
    E2E_TESTS --> PLAYWRIGHT
    PLAYWRIGHT --> SERVER
    SERVER --> BROWSER
    BROWSER --> RESULTS2["E2E Test Results"]
```

Sources:
[CONTRIBUTING.md:107-140]()
[pyproject.toml:52-63]()
[pyproject.toml:125-135]()

### Documentation

To build and serve the documentation:

```bash
# Build the docs
hatch run docs:build

# Serve the docs
hatch run docs:serve
```

Then access the documentation at http://localhost:8000.

Sources:
[CONTRIBUTING.md:221-238]()
[pyproject.toml:64-75]()
[pyproject.toml:114-118]()

## Contributing from the Browser

You can contribute to Jupyter Notebook without setting up a local environment, using these browser-based options:

### GitHub CodeSpaces

This repository uses the [pixi](https://pixi.sh/) package manager to set up the development environment:

```bash
# Activate development environment
pixi shell

# Build extension
jlpm build

# Start application
pixi run start
```

### Gitpod

You can use [Gitpod](https://gitpod.io/#https://github.com/jupyter/notebook) for a browser-based development environment. The Gitpod configuration automatically builds the application and documentation.

```mermaid
graph TD
    subgraph "Browser-based Development Options"
        GH["GitHub"]
        CS["CodeSpaces"]
        GP["Gitpod"]
        GH_EDITOR["GitHub Editor"]
        GH_DEV["github.dev"]
    end
    
    subgraph "Development Steps"
        EDIT["Edit Code"]
        TEST["Run Tests"]
        BUILD["Build Application"]
        PR["Create Pull Request"]
    end
    
    GH --> CS
    GH --> GP
    GH --> GH_EDITOR
    GH --> GH_DEV
    
    CS --> EDIT
    GP --> EDIT
    GH_EDITOR --> EDIT
    GH_DEV --> EDIT
    
    EDIT --> TEST
    TEST --> BUILD
    BUILD --> PR
```

Sources:
[CONTRIBUTING.md:239-250]()
[.gitpod.yml:1-59]()

## Package Dependencies and Project Structure

Jupyter Notebook has several dependencies specified in its `pyproject.toml` file, including:

- `jupyter_server>=2.4.0,<3`
- `jupyterlab>=4.4.0rc0,<4.5`
- `jupyterlab_server>=2.27.1,<3`
- `notebook_shim>=0.2,<0.3`
- `tornado>=6.2.0`

The project follows a monorepo structure with multiple packages in the `packages` directory. Each package has its own `tsconfig.json` file for TypeScript configuration.

```mermaid
graph TD
    subgraph "Jupyter Notebook Packages"
        APP["@jupyter-notebook/app"]
        APP_EXT["@jupyter-notebook/application-extension"]
        NB_EXT["@jupyter-notebook/notebook-extension"]
        DOC_EXT["@jupyter-notebook/docmanager-extension"]
        TREE_EXT["@jupyter-notebook/tree-extension"]
        TERM_EXT["@jupyter-notebook/terminal-extension"]
    end
    
    subgraph "Dependencies"
        JL["jupyterlab"]
        JS["jupyter_server"]
        JLS["jupyterlab_server"]
        NS["notebook_shim"]
    end
    
    APP --> JL
    APP --> JS
    APP_EXT --> JL
    NB_EXT --> JL
    DOC_EXT --> JL
    TREE_EXT --> JL
    TERM_EXT --> JL
    
    JS --> JLS
    APP --> JLS
    APP --> NS
```

Sources:
[pyproject.toml:33-39]()
[packages/docmanager-extension/tsconfig.json:1-14]()

## Additional Development Tools

### Pre-commit Hooks

The project uses pre-commit hooks to enforce code quality:

- Code formatting with `ruff`, `ruff-format` and `prettier`
- Checking for common issues with pre-commit hooks
- Type checking with `mypy`

To manually run pre-commit hooks:

```bash
pre-commit run
```

### Local Dependencies in Development

For testing changes in dependencies like JupyterLab packages before they're published, you can use `yalc`:

```bash
# Install yalc globally
npm install -g yalc

# Publish dependency package
yalc publish  # From the dependency package directory

# Add to Notebook
yalc add your_package  # From Notebook root directory

# Move entry from dependencies to resolutions in package.json
# Then build
jlpm install && jlpm build
```

Sources:
[CONTRIBUTING.md:73-106]()
[.pre-commit-config.yaml:1-87]()

---

