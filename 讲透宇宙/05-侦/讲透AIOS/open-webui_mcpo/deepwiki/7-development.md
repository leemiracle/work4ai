<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/mcpo · page 7 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides essential information for developers and contributors working on the MCPO codebase itself. It covers development environment setup, project structure, build system configuration, and code organization patterns.

## Development Environment Overview

MCPO is built using modern Python development practices with a focus on type safety, async programming, and dynamic code generation. The development environment requires Python 3.11+ and uses standard Python tooling with a preference for `uv`.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Development Tools"
        Python["Python 3.11+"]
        Pytest["pytest + pytest-asyncio"]
        Hatchling["hatchling build backend"]
        Typer["typer CLI framework"]
    end
    
    subgraph "Core Dependencies"
        FastAPI["FastAPI web framework"]
        MCP["mcp + mcp[cli]"]
        Pydantic["Pydantic v2 models"]
        Uvicorn["Uvicorn ASGI server"]
    end
    
    subgraph "Development Workflow"
        PyProject["pyproject.toml config"]
        DevGroup["dev dependency group"]
        Scripts["project.scripts.mcpo"]
        UV["uv package manager"]
    end
    
    Python --> FastAPI
    Python --> MCP
    Python --> Pydantic
    FastAPI --> Uvicorn
    
    PyProject --> DevGroup
    PyProject --> Scripts
    DevGroup --> Pytest
    Scripts --> Typer
    
    UV --> PyProject
```

Sources: [pyproject.toml:1-36](), [uv.lock:1-26]()

### Required Dependencies

The project uses a modern Python build system with clearly defined dependency groups. Runtime dependencies are kept lean to ensure the proxy remains lightweight.

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| Core Runtime | `fastapi>=0.115.12`, `mcp>=1.17.0`, `pydantic>=2.11.1` | Web framework, MCP protocol, data validation |
| CLI & Server | `typer>=0.15.2`, `uvicorn>=0.34.0`, `click>=8.1.8` | Command-line interface and ASGI server |
| Security | `passlib[bcrypt]>=1.7.4`, `pyjwt[crypto]>=2.10.1` | Authentication and JWT handling |
| Configuration | `python-dotenv>=1.1.0`, `watchdog>=4.0.0` | Environment management and file monitoring |
| Development | `pytest>=8.3.5`, `pytest-asyncio>=0.23.0` | Testing framework for async code |

Sources: [pyproject.toml:10-35]()

## Project Structure and Code Architecture

MCPO's architecture centers around dynamic code generation and proxy functionality. The system transforms MCP tool definitions into FastAPI endpoints at runtime. For a deep dive into how the files are organized, see [Project Structure](#7.1).

### Code Organization Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI_Entry["mcpo:app"]
        MainInit["mcpo/__init__.py"]
    end
    
    subgraph "Core Application"
        MainApp["mcpo/main.py FastAPI"]
        UtilsMain["mcpo/utils/main.py"]
        UtilsAuth["mcpo/utils/auth.py"]
    end
    
    subgraph "Dynamic Components"
        ModelGeneration["_process_schema_property()"]
        EndpointGeneration["create_fastapi_endpoint()"]
        ModelCache["_model_cache global dict"]
        ResponseProcessor["process_tool_response()"]
    end
    
    subgraph "Configuration System"
        ConfigWatcher["ConfigWatcher class"]
        HotReload["reload_config_file()"]
        EnvLoader["python-dotenv integration"]
    end
    
    CLI_Entry --> MainInit
    MainInit --> MainApp
    MainApp --> UtilsMain
    MainApp --> UtilsAuth
    
    UtilsMain --> ModelGeneration
    UtilsMain --> EndpointGeneration
    ModelGeneration --> ModelCache
    EndpointGeneration --> ResponseProcessor
    
    MainApp --> ConfigWatcher
    ConfigWatcher --> HotReload
    ConfigWatcher --> EnvLoader
```

Sources: [pyproject.toml:24-25]()

## Build System and Testing

The project uses the `hatchling` build backend and leverages `uv` for lightning-fast dependency resolution and environment management. For details on the build pipeline, see [Dependencies & Build System](#7.3).

### Build System Architecture

```mermaid
graph LR
    subgraph "Build Configuration"
        PyProjectToml["pyproject.toml"]
        ProjectSection["[project] metadata"]
        ScriptsSection["[project.scripts]"]
        BuildSection["[build-system]"]
    end
    
    subgraph "Build Backend"
        Hatchling["hatchling.build"]
        Requirements["hatchling requirement"]
    end
    
    subgraph "Distribution"
        WheelPackage["Built wheel package"]
        EntryPoint["mcpo CLI command"]
    end
    
    PyProjectToml --> ProjectSection
    PyProjectToml --> ScriptsSection  
    PyProjectToml --> BuildSection
    
    BuildSection --> Hatchling
    BuildSection --> Requirements
    ScriptsSection --> EntryPoint
    
    Hatchling --> WheelPackage
    EntryPoint --> WheelPackage
```

Sources: [pyproject.toml:24-29]()

Testing is handled via `pytest` with a focus on asynchronous execution to mirror the real-world behavior of MCP servers. For information on how to run and write tests, see [Testing](#7.2).

## Contributing Workflow

MCPO follows modern Python development practices with emphasis on async testing and dynamic code generation testing. All contributions should target the `dev` branch and follow the Conventional Commits specification. For the full process, see [Contributing Guide](#7.4).

### Development Workflow Process

```mermaid
flowchart TD
    subgraph "Code Development"
        FeatureBranch["Feature Branch Creation"]
        CodeChanges["Code Implementation"]
        LocalTesting["Local pytest Execution"]
    end
    
    subgraph "Pull Request Process"
        PRCreation["PR Creation"]
        DevBranch["Target: dev branch"]
        PrefixCheck["Title Prefix Validation"]
    end
    
    subgraph "PR Requirements"
        DescriptionCheck["Concise Description"]
        ChangelogEntry["Changelog Entry"]
        DependencyCheck["Dependency Updates"]
        TestValidation["Test Coverage"]
        SelfReview["Code Self-Review"]
    end
    
    FeatureBranch --> CodeChanges
    CodeChanges --> LocalTesting
    LocalTesting --> PRCreation
    
    PRCreation --> DevBranch
    PRCreation --> PrefixCheck
    PRCreation --> DescriptionCheck
    PRCreation --> ChangelogEntry
    PRCreation --> DependencyCheck
    PRCreation --> TestValidation
    PRCreation --> SelfReview
```

Sources: [pyproject.toml:31-35]()

## Code Organization Principles

MCPO's codebase is organized around several key principles that developers should follow:

1.  **Async-First Design**: All MCP interactions use async/await patterns.
2.  **Type Safety**: Extensive use of Pydantic for runtime type validation.
3.  **Dynamic Generation**: Runtime creation of models and endpoints based on MCP schemas.
4.  **Modular Architecture**: Clear separation between core app, utilities, and generated components.
5.  **Configuration Flexibility**: Support for both CLI arguments and configuration files with hot-reload capability.

For a history of changes and version evolution, see [Changelog](#7.5). Licensing information can be found in [License](#7.6).

---

