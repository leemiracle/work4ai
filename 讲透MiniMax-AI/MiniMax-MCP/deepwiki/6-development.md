<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP · page 6 Development · fetched 2026-12-14 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/build.sh](scripts/build.sh)
- [scripts/deploy.sh](scripts/deploy.sh)
- [scripts/dev.sh](scripts/dev.sh)

</details>



This page provides information for developers who want to contribute to or modify the MiniMax MCP Server. It covers development environment setup, workflow, testing, and release processes using the provided helper scripts.

For detailed information on specific areas, see the following child pages:
- [Project Structure](#6.1) — Detailed breakdown of directories, build configuration, and the `scripts/` directory.
- [Error Handling](#6.2) — Explanation of the `MinimaxMcpError` hierarchy and API status code mapping.
- [Testing](#6.3) — Documentation for `pytest` infrastructure and the `scripts/test.sh` runner.

## Development Environment Setup

The project uses `uv` for dependency management and build operations. To set up a development environment:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/MiniMax-AI/MiniMax-MCP.git
   cd MiniMax-MCP
   ```

2. **Install development dependencies**:
   The project defines a `dev` optional dependency group in `pyproject.toml` including `ruff`, `pytest`, and `fastmcp` [pyproject.toml:43-52]().
   ```bash
   uv pip install -e ".[dev]"
   ```

3. **Setup pre-commit hooks**:
   ```bash
   pre-commit install
   ```

Sources: [pyproject.toml:43-52]()

## Development Workflow

The development workflow leverages `uv` and specialized shell scripts located in the `scripts/` directory.

### Running the Development Server
For real-time debugging and inspection of MCP tools, use the `scripts/dev.sh` script, which utilizes `fastmcp dev` [scripts/dev.sh:2-2]().
```bash
./scripts/dev.sh
```

### Code Style and Linting
The project uses `ruff` for linting and formatting [pyproject.toml:45-45]().

```mermaid
flowchart TD
    subgraph "Local Development Loop"
        Start["Edit Code"]
        DevServer["scripts/dev.sh (FastMCP Dev)"]
        Lint["ruff check/format"]
        Test["scripts/test.sh (pytest)"]
        Build["scripts/build.sh (uv build)"]
    end

    Start --> DevServer
    DevServer --> Lint
    Lint --> Test
    Test --> Build
    Build -->|Success| Start
```

Sources: [scripts/dev.sh:2-2](), [pyproject.toml:45-45](), [scripts/build.sh:3-3]()

## Testing

Testing is handled by `pytest` with configuration defined in `pyproject.toml` [pyproject.toml:57-61]().

| Component | Tool | Configuration |
|-----------|------|---------------|
| Test Runner | `pytest` | `testpaths = ["tests"]` [pyproject.toml:58-58]() |
| Coverage | `pytest-cov` | `--cov=minimax_mcp` [pyproject.toml:60-60]() |
| Linter | `ruff` | Version >= 0.3.0 [pyproject.toml:45-45]() |

For more information on writing and running tests, see [Testing](#6.3).

Sources: [pyproject.toml:57-61]()

## Build and Release Process

The server is packaged using `setuptools` as the build backend [pyproject.toml:55-55](). The build and deployment process is automated via scripts:

### Building
The `scripts/build.sh` script cleans previous build artifacts and runs `uv build` [scripts/build.sh:2-3]().
```bash
./scripts/build.sh
```

### Deployment
The `scripts/deploy.sh` script handles uploading the package to PyPI or TestPyPI using `twine` [scripts/deploy.sh:15-18]().
```bash
./scripts/deploy.sh test  # Deploy to TestPyPI
./scripts/deploy.sh prod  # Deploy to PyPI
```

Sources: [scripts/build.sh:1-3](), [scripts/deploy.sh:1-22](), [pyproject.toml:53-55]()

## Code Entity Mapping

The following diagram bridges the high-level development tasks to the specific files and configurations that drive them.

```mermaid
graph TD
    subgraph "Project Configuration"
        PyProj["pyproject.toml"]
        Setup["setup.py"]
    end

    subgraph "Execution & Development"
        Main["minimax_mcp.server:main"]
        DevScript["scripts/dev.sh"]
        TestScript["scripts/test.sh"]
    end

    subgraph "Distribution"
        BuildScript["scripts/build.sh"]
        DeployScript["scripts/deploy.sh"]
        DistDir["dist/ (.whl, .tar.gz)"]
    end

    PyProj -- "defines script" --> Main
    PyProj -- "configures" --> TestScript
    DevScript -- "runs" --> Main
    BuildScript -- "outputs to" --> DistDir
    DeployScript -- "uploads" --> DistDir
```

Sources: [pyproject.toml:39-40](), [scripts/dev.sh:2-2](), [scripts/build.sh:2-3](), [scripts/deploy.sh:16-18]()

## Package Architecture

The relationship between runtime dependencies and development tools is managed within `pyproject.toml`.

```mermaid
graph LR
    subgraph "minimax-mcp package"
        direction TB
        Core["minimax_mcp/"]
        Deps["Dependencies"]
    end

    subgraph "Development Tools"
        Ruff["ruff"]
        Pytest["pytest"]
        FastMCP["fastmcp"]
    end

    Deps --- "httpx"
    Deps --- "fastapi"
    Deps --- "pydantic"
    
    Ruff -.-> Core
    Pytest -.-> Core
    FastMCP -.-> Core
```

Sources: [pyproject.toml:25-37](), [pyproject.toml:43-51]()

---

