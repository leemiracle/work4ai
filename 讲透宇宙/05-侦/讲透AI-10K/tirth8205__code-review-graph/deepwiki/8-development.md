<!-- source: DeepWiki mcp.deepwiki.com · repo tirth8205/code-review-graph · page 8 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/eval.yml](.github/workflows/eval.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [action.yml](action.yml)
- [code_review_graph/__init__.py](code_review_graph/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the development ecosystem for contributors to `code-review-graph`. It covers the project structure, dependency management, testing infrastructure, and CI/CD pipeline.

## Development Environment Setup

The project uses a modern Python development stack with `hatchling` as the build backend [pyproject.toml:1-3]() and `ruff` for linting [pyproject.toml:103-113](). Development requires Python 3.10 or higher [pyproject.toml:11]().

**Installation for Development:**

```bash
# Clone the repository
git clone https://github.com/tirth8205/code-review-graph.git
cd code-review-graph

# Install with dev dependencies (requires uv)
uv sync --extra dev

# Verify setup
uv run pytest tests/ --tb=short -q
```

The `dev` extra includes `pytest`, `pytest-asyncio`, `pytest-cov`, `ruff`, and `mypy` [pyproject.toml:80-87](). For full feature support, including embeddings and evaluation tools, you can install the `all` extra: `pip install -e ".[all]"` [pyproject.toml:70-76]().

**Sources:** [pyproject.toml:1-87]()

## Build System Architecture

The build system is configured in `pyproject.toml` using `hatchling` [pyproject.toml:1-3](). The project produces distribution artifacts including a wheel containing the `code_review_graph` package [pyproject.toml:89-90]() and a source distribution (sdist) including supporting files like `skills/`, `hooks/`, and `docs/` [pyproject.toml:92-101]().

### Code-to-System Mapping: Build Configuration

The following diagram maps the build configuration defined in `pyproject.toml` to the resulting system components and runtime dependencies.

```mermaid
graph TB
    subgraph "Build_Configuration"
        ["pyproject.toml"]
        ["hatchling.build"]
        ["project_name: code-review-graph"]
    end
    
    subgraph "Core_Dependencies"
        ["mcp>=1.0.0"]
        ["fastmcp>=3.2.4"]
        ["tree-sitter>=0.23.0"]
        ["networkx>=3.2"]
        ["watchdog>=4.0.0"]
    end
    
    subgraph "Build_Targets"
        ["tool.hatch.build.targets.wheel"]
        ["tool.hatch.build.targets.sdist"]
    end
    
    subgraph "Entry_Points"
        ["code-review-graph (cli.py:main)"]
        ["crg-daemon (daemon_cli.py:main)"]
    end
    
    ["pyproject.toml"] --> ["hatchling.build"]
    ["pyproject.toml"] --> ["mcp>=1.0.0"]
    ["pyproject.toml"] --> ["fastmcp>=3.2.4"]
    ["pyproject.toml"] --> ["tree-sitter>=0.23.0"]
    ["pyproject.toml"] --> ["networkx>=3.2"]
    ["pyproject.toml"] --> ["watchdog>=4.0.0"]
    ["pyproject.toml"] --> ["tool.hatch.build.targets.wheel"]
    ["pyproject.toml"] --> ["tool.hatch.build.targets.sdist"]
    ["pyproject.toml"] --> ["code-review-graph (cli.py:main)"]
    ["pyproject.toml"] --> ["crg-daemon (daemon_cli.py:main)"]
```

**Dependency Categories:**

| Category | Packages | Purpose |
|----------|----------|---------|
| **Core Runtime** | `mcp`, `fastmcp` | MCP server protocol and tool registration [pyproject.toml:28-32]() |
| | `tree-sitter` | Multi-language AST parsing [pyproject.toml:33-34]() |
| | `networkx` | Graph algorithms and traversal [pyproject.toml:36]() |
| | `watchdog` | File system monitoring for watch mode [pyproject.toml:37]() |
| **Optional: Embeddings** | `sentence-transformers` | Local vector embedding support [pyproject.toml:53-56]() |
| **Optional: Communities** | `igraph` | Leiden algorithm for code clustering [pyproject.toml:60-62]() |
| **Optional: Eval** | `matplotlib`, `pyyaml` | Evaluation framework and benchmarking [pyproject.toml:63-66]() |

For more details on file organization, see [Project Structure](#8.1).

**Sources:** [pyproject.toml:1-86](), [CHANGELOG.md:57-59]()

## Testing Infrastructure

The test suite uses `pytest` with async support [pyproject.toml:128-131](). CI enforces coverage requirements and cross-platform compatibility, including native Windows daemon tests [.github/workflows/ci.yml:88,91-102]().

### Code-to-System Mapping: Test Suite

The following diagram associates test files and configurations with the system components they validate.

```mermaid
graph TB
    subgraph "Test_Configuration"
        ["tool.pytest.ini_options"]
        ["pytest-asyncio"]
    end
    
    subgraph "Core_Tests"
        ["tests/test_graph.py"]
        ["tests/test_tools.py"]
        ["tests/test_daemon.py"]
    end
    
    subgraph "Language_Fixtures"
        ["tests/fixtures/sample_notebook.ipynb"]
        ["tests/fixtures/sample_databricks_export.py"]
    end
    
    subgraph "Specialized_Validation"
        ["tests/test_windows_compat.py"]
        ["tests/test_migrations.py"]
    end
    
    ["tool.pytest.ini_options"] --> ["Core_Tests"]
    ["tests/test_graph.py"] --> ["code_review_graph/graph.py"]
    ["tests/test_daemon.py"] --> ["code_review_graph/daemon_cli.py"]
    ["tests/test_tools.py"] --> ["Language_Fixtures"]
    ["tests/test_windows_compat.py"] --> ["Windows_OS_Compatibility"]
    ["tests/test_migrations.py"] --> ["code_review_graph/migrations.py"]
```

**Running Tests:**

```bash
# All tests
uv run pytest tests/ --tb=short -q

# With coverage (minimum 65% enforced in CI)
uv run pytest --cov=code_review_graph --cov-report=term-missing --cov-fail-under=65
```

**Sources:** [pyproject.toml:128-132](), [.github/workflows/ci.yml:87-88](), [.github/workflows/ci.yml:102-120]()

## CI/CD Pipeline

The project enforces quality gates and security standards via GitHub Actions.

| Pipeline Job | Tool | Purpose |
|--------------|------|---------|
| **lint** | `ruff` | Enforce coding standards (rules: E, F, I, N, W) [.github/workflows/ci.yml:13-24]() |
| **type-check** | `mypy` | Static type analysis [.github/workflows/ci.yml:26-37]() |
| **security** | `bandit` | Scan for SQLi, subprocess injection, etc. [.github/workflows/ci.yml:39-50]() |
| **schema-sync** | `grep/python` | Ensures Python and VSCode schema versions match [.github/workflows/ci.yml:52-72]() |
| **test** | `pytest` | Validates functionality on Linux and Windows [.github/workflows/ci.yml:74-120]() |

**Sources:** [.github/workflows/ci.yml:1-120](), [pyproject.toml:103-126]()

## Contributing Guidelines

We welcome contributions! The general workflow is:
1. Fork the repository and create a feature branch.
2. Implement changes (e.g., adding language support in the parser system).
3. Add tests in `tests/` and relevant fixtures in `tests/fixtures/`.
4. Ensure `ruff`, `mypy`, and `pytest` pass.
5. Submit a pull request.

For a detailed walkthrough, see [Contributing Guide](#8.2).

**Sources:** [.github/workflows/ci.yml:1-120](), [pyproject.toml:80-87]()

## Release and Roadmap

The project follows semantic versioning. Recent updates in v2.3.7 and later introduced maintainer-reconciliation work, including Voyage AI embedding support [CHANGELOG.md:7-11](), a `forget` command for targeted graph pruning [CHANGELOG.md:12-18](), and expanded language coverage for C#, Swift, and Terraform [CHANGELOG.md:26-34, 60-68, 104-108]().

- For a full history of changes, see [Changelog](#8.5).
- For upcoming features like surgical edit suggestions and Memgraph support, see [Roadmap](#8.6).
- For common setup issues, see [Troubleshooting](#8.4).
- For the evaluation framework and benchmarks, see [Evaluation Framework](#8.3).

**Sources:** [CHANGELOG.md:1-120](), [pyproject.toml:7](), [.github/workflows/eval.yml:1-66]()

---

