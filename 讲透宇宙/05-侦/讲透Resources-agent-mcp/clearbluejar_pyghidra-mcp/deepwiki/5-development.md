<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/pyghidra-mcp · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [src/pyghidra_mcp/import_detection.py](src/pyghidra_mcp/import_detection.py)
- [src/pyghidra_mcp/import_planning.py](src/pyghidra_mcp/import_planning.py)

</details>



This guide covers the development infrastructure for contributors working on `pyghidra-mcp`. The project emphasizes automation, reproducibility, and quality through containerized development environments, comprehensive testing, and strict code quality enforcement using `uv`, `ruff`, and `pyright`.

The development workflow is structured around:
- **Containerized Development** ([Development Environment](#5.1)): Pre-configured devcontainer with Ghidra and Python.
- **Testing Infrastructure** ([Testing](#5.2)): Unit and integration test suites with fixture architecture.
- **CI/CD Pipeline** ([CI/CD and Automation](#5.3)): Automated quality checks and publication workflows.
- **Advanced Testing** ([Concurrent Client Testing](#5.4)): Concurrent client testing for stress validation.

## 5.1 Development Environment

The `pyghidra-mcp` project provides a fully-configured development container that includes Ghidra, Python, and all required development tools. This ensures consistency across different development machines and CI/CD pipelines.

### Development Toolchain

The project utilizes modern Python tooling for management and quality:
- **`uv`**: Used for dependency management, virtual environments, and package building [pyproject.toml:57]().
- **`ruff`**: Handles both linting and code formatting [pyproject.toml:94-113]().
- **`pyright`**: Provides static type checking [pyproject.toml:129-131]().
- **`pre-commit`**: Orchestrates local quality gates before code is committed [.pre-commit-config.yaml:1-53]().

### Makefile Workflow

A `Makefile` is provided to simplify common development tasks:

| Make Target | Purpose |
|-------------|---------|
| `make install-dev` | Install project with development dependencies using `uv sync --extra dev` [Makefile:34-36](). |
| `make run` | Start the MCP server via `uv run pyghidra-mcp` [Makefile:39-41](). |
| `make test` | Run both unit and integration tests [Makefile:44-45](). |
| `make lint` | Check code style with `ruff` [Makefile:64-66](). |
| `make format` | Format code and apply auto-fixes with `ruff` [Makefile:68-71](). |
| `make typecheck` | Run type checking [Makefile:73-75](). |
| `make pre-commit-install` | Install the git hooks [Makefile:78-80](). |

For details on setting up the environment, including native ARM64 Ghidra builds, see [Development Environment](#5.1).

**Sources:** [pyproject.toml:43-58](), [Makefile:1-117](), [.pre-commit-config.yaml:1-53]()

## 5.2 Testing

The test suite is divided into unit tests for logic validation and integration tests that verify tool behavior against real binaries.

### Test Structure
- **Unit Tests**: Located in `tests/unit/`, covering models and versioning [.pre-commit-config.yaml:33]().
- **Integration Tests**: Located in `tests/integration/`, these launch the server as a subprocess and call tools over MCP transports [.pre-commit-config.yaml:49-50]().

### Integration Fixtures
The testing framework uses `pytest` fixtures in `tests/integration/conftest.py` to:
1. Compile C patterns into test binaries on-the-fly.
2. Configure `StdioServerParameters` to spawn the `pyghidra-mcp` server with specific binaries or project settings.

For details on fixture design and server subprocess management, see [Testing](#5.2).

**Sources:** [Makefile:47-61](), [.pre-commit-config.yaml:25-52]()

## 5.3 CI/CD and Automation

GitHub Actions automate the lifecycle of the project, from linting to multi-platform testing and PyPI releases.

### Quality and Matrix Testing
The CI pipeline runs a matrix of tests across multiple Ghidra and Python versions. It validates the code against:
- **Linting**: Ruff and Pyright checks.
- **Environment**: Devcontainer-based execution to ensure Ghidra/Python compatibility.
- **Sources**: Testing against both the local repository and the published PyPI package.

### Automated Releases
Workflows handle the automated publication of:
- The main `pyghidra-mcp` package to PyPI.
- The `pyghidra-mcp-cli` companion package.
- Docker images to GitHub Packages.

For details on specific workflow triggers and jobs, see [CI/CD and Automation](#5.3).

**Sources:** [pyproject.toml:1-37](), [pyproject.toml:78-79]()

## 5.4 Concurrent Client Testing

To ensure the server is robust under load, the project includes specialized concurrent testing.

### Concurrency Validation
The `test_concurrent_streamable_client.py` integration test validates the server's ability to handle multiple simultaneous tool calls. It uses a `streamable_server` fixture that implements a "two-gate" readiness check to ensure the server and its ChromaDB collections are fully initialized before clients begin execution.

This test validates:
- Thread safety of the `PyGhidraContext`.
- Robustness of the `streamable-http` transport.
- Correctness of tool responses when invoked concurrently.

For details on the concurrent testing pattern and the readiness check design, see [Concurrent Client Testing](#5.4).

**Sources:** [.pre-commit-config.yaml:49-51](), [Makefile:55-57]()

---

