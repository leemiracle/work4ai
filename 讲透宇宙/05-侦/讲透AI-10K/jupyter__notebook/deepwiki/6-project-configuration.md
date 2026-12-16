<!-- source: DeepWiki mcp.deepwiki.com · repo jupyter/notebook · page 6 Project Configuration · fetched 2026-11-19 -->

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [app/package.json](app/package.json)
- [buildutils/package.json](buildutils/package.json)
- [packages/application-extension/package.json](packages/application-extension/package.json)
- [packages/application/package.json](packages/application/package.json)
- [packages/docmanager-extension/package.json](packages/docmanager-extension/package.json)
- [packages/help-extension/package.json](packages/help-extension/package.json)
- [packages/lab-extension/package.json](packages/lab-extension/package.json)
- [packages/notebook-extension/package.json](packages/notebook-extension/package.json)
- [packages/terminal-extension/package.json](packages/terminal-extension/package.json)
- [packages/tree-extension/package.json](packages/tree-extension/package.json)
- [packages/ui-components/package.json](packages/ui-components/package.json)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [yarn.lock](yarn.lock)

</details>



This document provides a comprehensive overview of the configuration files and settings that control Jupyter Notebook's behavior, build processes, and development workflow. It covers package management, build systems, development tools, and runtime configurations across both JavaScript/TypeScript and Python components of the project.

## Configuration System Overview

Jupyter Notebook uses a hybrid configuration approach spanning JavaScript/TypeScript and Python ecosystems. The project follows a monorepo structure with multiple packages that each have their own configuration files.

### Configuration File Organization

```mermaid
graph TD
    subgraph "Root Level"
        PYPROJECT["pyproject.toml"]
        SETUP["setup.py (shim)"]
        PRECOMMIT[".pre-commit-config.yaml"]
        ROOT_PKG["package.json"]
    end
    
    subgraph "App Level"
        APP_PKG["app/package.json"]
    end
    
    subgraph "Package Level"
        PKG_APPEXT["application-extension/package.json"]
        PKG_APP["application/package.json"]
        PKG_NOTEBOOK["notebook-extension/package.json"]
        PKG_TREE["tree-extension/package.json"]
        PKG_OTHER["(other packages)"]
    end
    
    PYPROJECT -->|"Python packaging"| SETUP
    PYPROJECT -->|"configures"| DEV_TOOLS["Development Tools"]
    APP_PKG -->|"defines"| APP_CONFIG["App Configuration"]
    ROOT_PKG -->|"orchestrates"| APP_PKG
    ROOT_PKG -->|"coordinates"| PKG_APPEXT
    ROOT_PKG -->|"coordinates"| PKG_APP
    ROOT_PKG -->|"coordinates"| PKG_NOTEBOOK
    ROOT_PKG -->|"coordinates"| PKG_TREE
    ROOT_PKG -->|"coordinates"| PKG_OTHER
    PRECOMMIT -->|"ensures"| CODE_QUALITY["Code Quality"]
```

Sources: [pyproject.toml](), [setup.py](), [.pre-commit-config.yaml](), [app/package.json]()

## JavaScript/TypeScript Package Configuration

### Main App Package

The `app/package.json` file is the primary configuration for the JavaScript/TypeScript portion of the application:

```mermaid
graph TD
    subgraph "app/package.json Components"
        NAME["name: @jupyter-notebook/app"]
        SCRIPTS["scripts"]
        RESOLUTIONS["resolutions"]
        DEPENDENCIES["dependencies"]
        DEV_DEP["devDependencies"] 
        JL_CONFIG["jupyterlab"]
    end
    
    SCRIPTS -->|"defines"| BUILD_COMMANDS["build, clean, watch"]
    RESOLUTIONS -->|"pins versions of"| TRANSITIVE_DEPS["transitive dependencies"]
    DEPENDENCIES -->|"declares"| RUNTIME_DEPS["runtime dependencies"]
    DEV_DEP -->|"declares"| BUILD_DEPS["build tools"]
    
    JL_CONFIG -->|"configures"| PLUGINS["plugins by route"]
    JL_CONFIG -->|"registers"| MIME["MIME extensions"]
    JL_CONFIG -->|"declares"| SINGLETON["singleton packages"]
```

Sources: [app/package.json:1-438]()

Key components in the app package.json:

| Component | Purpose |
|-----------|---------|
| scripts | Define build processes (`build`, `build:prod`, `clean`, `watch`) |
| resolutions | Pin exact versions of all dependencies to ensure consistency |
| dependencies | List direct runtime dependencies (extensions, JupyterLab packages) |
| devDependencies | Build tools (webpack, loaders, bundlers) |
| jupyterlab | Configure plugin system, MIME handlers, and package sharing |

The `jupyterlab` section is particularly important as it defines which plugins are loaded for different application routes:

```
jupyterlab: {
  plugins: {
    "/": { ... },         // Root/default plugins
    "/tree": { ... },     // File browser view plugins
    "/notebooks": { ... }, // Notebook editor plugins
    "/consoles": { ... }, // Console plugins
    "/edit": { ... }      // File editor plugins
  }
}
```

Sources: [app/package.json:213-437]()

### Individual Package Configuration

Each package in the `packages/` directory has its own `package.json` with a similar structure:

```mermaid
graph TD
    subgraph "Package package.json"
        PKG_NAME["name: @jupyter-notebook/*"]
        PKG_META["metadata (version, description)"]
        PKG_FILES["files"]
        PKG_SCRIPTS["scripts"]
        PKG_DEPS["dependencies"]
        PKG_JL["jupyterlab"]
    end
    
    PKG_FILES -->|"specifies"| DIST_FILES["files to publish"]
    PKG_SCRIPTS -->|"defines"| BUILD_CMDS["build commands"]
    PKG_DEPS -->|"declares"| PKG_RUNTIME["runtime dependencies"]
    PKG_JL -->|"configures"| EXTENSION["extension settings"]
```

Sources: [packages/application-extension/package.json](), [packages/application/package.json](), [packages/notebook-extension/package.json]()

Notable package.json elements:

1. **sideEffects**: Declares whether the package has side effects (important for tree-shaking)
2. **files**: Lists files to include in the published package
3. **scripts**: Package-specific build commands
4. **jupyterlab**: Extension metadata (e.g., `extension: true`, `schemaDir: "schema"`)

## Python Packaging Configuration

### pyproject.toml

The `pyproject.toml` file configures the Python package aspects:

```mermaid
graph TD
    subgraph "pyproject.toml Structure"
        BUILD_SYSTEM["build-system"]
        PROJECT["project"]
        TOOLS["tool.*"]
    end
    
    BUILD_SYSTEM -->|"specifies"| HATCHLING["hatchling backend"]
    PROJECT -->|"defines"| METADATA["package metadata"]
    PROJECT -->|"declares"| PY_DEPS["Python dependencies"]
    PROJECT -->|"defines"| ENTRYPOINTS["entry points"]
    
    TOOLS -->|"configures"| HATCH["tool.hatch"]
    TOOLS -->|"configures"| PYTEST["tool.pytest"]
    TOOLS -->|"configures"| MYPY["tool.mypy"]
    TOOLS -->|"configures"| RUFF["tool.ruff"]
    TOOLS -->|"configures"| RELEASER["tool.jupyter-releaser"]
    
    HATCH -->|"configures"| VERSION["version handling"]
    HATCH -->|"configures"| BUILD_TARGETS["build targets"]
    HATCH -->|"configures"| ENVS["environments"]
    HATCH -->|"configures"| JUPYTER_BUILDER["jupyter-builder hook"]
```

Sources: [pyproject.toml:1-306]()

Key components of the Python configuration:

| Section | Purpose |
|---------|---------|
| build-system | Specifies hatchling as the build backend with JupyterLab dependency |
| project | Package metadata, dependencies, entry points, and URLs |
| project.optional-dependencies | Groups of optional dependencies (test, docs, dev) |
| tool.hatch.version | Version file location (`notebook/_version.py`) |
| tool.hatch.build | Configuration for wheel and sdist creation |
| tool.hatch.build.hooks.jupyter-builder | JavaScript build integration for Python packaging |
| tool.hatch.envs | Environment-specific configurations and scripts |
| tool.jupyter-releaser | Release process configuration |
| tool.pytest | Test configuration |
| tool.ruff | Linting and formatting configuration |

### JavaScript integration with Python packaging

The `tool.hatch.build.hooks.jupyter-builder` section in `pyproject.toml` defines how JavaScript components are built during Python packaging:

```
[tool.hatch.build.hooks.jupyter-builder]
dependencies = ["hatch-jupyter-builder>=0.5"]
build-function = "hatch_jupyter_builder.npm_builder"
ensured-targets = [
    "notebook/labextension/static/style.js",
]
install-pre-commit-hook = true

[tool.hatch.build.hooks.jupyter-builder.build-kwargs]
build_cmd = "build:prod"
source_dir = "packages"
build_dir = "notebook/static"
npm = ["jlpm"]
```

Sources: [pyproject.toml:152-170]()

## Development Environment Configuration

### Pre-commit Hooks

The `.pre-commit-config.yaml` file configures Git hooks for code quality checks:

```mermaid
graph LR
    subgraph "Pre-commit Configuration"
        REPOS["Git repos with hooks"]
        LOCAL["Local hooks"]
    end
    
    REPOS -->|"includes"| SYNTAX["Syntax checks"]
    REPOS -->|"includes"| LINTING["Linting (ruff)"]
    REPOS -->|"includes"| FORMATTING["Formatting"]
    REPOS -->|"includes"| TYPE_CHECKING["Type checking (mypy)"]
    
    LOCAL -->|"runs"| PRETTIER["prettier for JS/TS"]
    LOCAL -->|"runs"| INTEGRITY["npm integrity checks"]
```

Sources: [.pre-commit-config.yaml:1-87]()

The pre-commit configuration contains:

1. Standard syntax and formatting hooks
2. Python-specific checks (ruff linter, mypy type checker)
3. JavaScript/TypeScript formatting with prettier
4. Package integrity verification

### Environment Configuration

The project defines multiple environments for different development tasks in `pyproject.toml`:

```
[tool.hatch.envs.docs]
features = ["docs"]

[tool.hatch.envs.test]
features = ["test"]

[tool.hatch.envs.cov]
features = ["test"]
dependencies = ["coverage[toml]", "pytest-cov"]

[tool.hatch.envs.lint]
detached = true
dependencies = ["pre-commit"]

[tool.hatch.envs.typing]
dependencies = [ "pre-commit"]
detached = true
```

Sources: [pyproject.toml:114-151]()

## Build System

### JavaScript/TypeScript Build System

The build system for JavaScript/TypeScript relies on:

1. TypeScript compilation in each package
2. Webpack bundling at the app level

```mermaid
graph TD
    subgraph "JavaScript Build Process"
        TS_BUILD["TypeScript Compilation"]
        WEBPACK["Webpack Bundling"]
        CSS["CSS Processing"]
    end
    
    TS_BUILD -->|"generates"| JS_FILES["JavaScript files"]
    JS_FILES -->|"bundled by"| WEBPACK
    CSS -->|"processed by"| WEBPACK
    WEBPACK -->|"outputs to"| STATIC["notebook/static"]
```

Sources: [app/package.json:5-11](), [packages/application/package.json:33-42]()

Build scripts in app/package.json:
```
"scripts": {
  "build": "webpack",
  "build:prod": "webpack --config ./webpack.prod.config.js",
  "clean": "rimraf build && jlpm run clean:static",
  "clean:static": "rimraf -g \"../notebook/static/!(favicons)\"",
  "watch": "webpack --config webpack.config.watch.js"
}
```

### Python Build System

The Python build process is configured in the `tool.hatch.build` section of `pyproject.toml`:

```mermaid
graph TD
    subgraph "Python Build Process"
        JS_BUILD["JavaScript Build"]
        PY_BUILD["Python Packaging"]
        WHEEL["Wheel Creation"]
        SDIST["Source Distribution"]
    end
    
    JS_BUILD -->|"required for"| PY_BUILD
    PY_BUILD -->|"creates"| WHEEL
    PY_BUILD -->|"creates"| SDIST
    
    JS_BUILD -->|"outputs to"| STATIC["notebook/static"]
    STATIC -->|"included in"| WHEEL
    STATIC -->|"included in"| SDIST
```

Sources: [pyproject.toml:77-112](), [pyproject.toml:152-170]()

## Extension System Configuration

The plugin and extension system is configured in the `jupyterlab` section of `app/package.json`:

```mermaid
graph TD
    subgraph "Extension Configuration"
        JL_SECTION["jupyterlab section"]
        PATHS["URL path-based plugin groups"]
    end
    
    JL_SECTION -->|"configures"| MIMES["mimeExtensions"]
    JL_SECTION -->|"configures"| SINGLETONS["singletonPackages"]
    
    PATHS -->|"configures"| ROOT["/ (root plugins)"]
    PATHS -->|"configures"| TREE["/tree (file browser)"]
    PATHS -->|"configures"| NOTEBOOKS["/notebooks"]
    PATHS -->|"configures"| CONSOLES["/consoles"]
    PATHS -->|"configures"| EDIT["/edit"]
```

Sources: [app/package.json:213-437]()

The `plugins` section organizes extensions by URL path:

| Path | Purpose |
|------|---------|
| / | Base application plugins (common UI, commands) |
| /tree | File browser and related functionality |
| /notebooks | Notebook editing features |
| /consoles | Console functionality |
| /edit | Text editor features |

## Conclusion

Jupyter Notebook's configuration system is sophisticated and spans both JavaScript/TypeScript and Python ecosystems. Understanding these configuration files is essential for developers who want to contribute to the project, customize its behavior, or extend its functionality.

The key configuration files to be familiar with are:
- `app/package.json` - Main JavaScript application configuration
- `pyproject.toml` - Python packaging and tool configuration
- Individual package `package.json` files - Package-specific settings
- `.pre-commit-config.yaml` - Development workflow quality checks

This hybrid configuration approach enables the seamless integration of JavaScript frontend components with Python backend services, creating a cohesive application despite spanning multiple technology stacks.