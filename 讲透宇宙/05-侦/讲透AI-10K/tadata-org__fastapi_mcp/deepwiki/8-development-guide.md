<!-- source: DeepWiki mcp.deepwiki.com · repo tadata-org/fastapi_mcp · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [examples/README.md](examples/README.md)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_openapi_conversion.py](tests/test_openapi_conversion.py)
- [uv.lock](uv.lock)

</details>



This guide is for developers who want to contribute to the fastapi-mcp project itself. It covers the development environment setup, code organization, quality standards, and contribution workflow. For information about using fastapi-mcp in your own projects, see [Overview](#1). For deployment patterns, see [Deployment Patterns](#4).

## Purpose and Scope

This page provides an overview of the development practices and infrastructure for the fastapi-mcp project. Detailed instructions for specific tasks are covered in:

- [Setting Up Development Environment](#8.1) - Installing dependencies and development tools
- [Testing](#8.2) - Running and writing tests
- [Contributing](#8.3) - Submitting pull requests and code review process

---

## Development Workflow Overview

The fastapi-mcp project follows a standard GitHub-based development workflow with modern Python tooling:

```mermaid
graph TB
    Fork["Fork Repository<br/>github.com/tadata-org/fastapi_mcp"]
    Clone["Clone Fork<br/>git clone"]
    Setup["Setup Environment<br/>uv sync"]
    PreCommit["Install Pre-commit Hooks<br/>uv run pre-commit install"]
    
    Branch["Create Feature Branch<br/>git checkout -b feature/name"]
    Code["Write Code"]
    Test["Run Tests<br/>pytest"]
    Type["Type Check<br/>mypy"]
    Lint["Lint & Format<br/>ruff check/format"]
    
    Commit["Commit Changes<br/>git commit"]
    Push["Push to Fork<br/>git push origin"]
    PR["Open Pull Request<br/>to upstream main"]
    Review["Code Review"]
    Merge["Merge to Main"]
    
    Fork --> Clone
    Clone --> Setup
    Setup --> PreCommit
    PreCommit --> Branch
    
    Branch --> Code
    Code --> Test
    Test --> Type
    Type --> Lint
    Lint --> Commit
    
    Commit --> Push
    Push --> PR
    PR --> Review
    Review -->|Changes Requested| Code
    Review -->|Approved| Merge

    style Setup fill:#f9f9f9
    style Test fill:#f9f9f9
    style Type fill:#f9f9f9
    style Lint fill:#f9f9f9
```

**Sources:** [CONTRIBUTING.md:1-143](), [pyproject.toml:1-74]()

---

## Package Management with uv

The project uses `uv` as its package manager and build tool, which provides fast dependency resolution and virtual environment management:

```mermaid
graph LR
    subgraph "Project Files"
        PyProject["pyproject.toml<br/>dependencies<br/>dev dependencies<br/>build config"]
        UvLock["uv.lock<br/>locked versions<br/>hashes"]
    end
    
    subgraph "uv Commands"
        UvSync["uv sync<br/>install deps"]
        UvAdd["uv add<br/>add runtime dep"]
        UvAddDev["uv add --group dev<br/>add dev dep"]
        UvRun["uv run<br/>run command"]
    end
    
    subgraph "Virtual Environment"
        VEnv[".venv/<br/>isolated packages"]
    end
    
    PyProject --> UvSync
    UvLock --> UvSync
    UvSync --> VEnv
    
    UvAdd --> PyProject
    UvAdd --> UvLock
    UvAddDev --> PyProject
    UvAddDev --> UvLock
    
    VEnv --> UvRun
```

**Key commands:**

| Command | Purpose |
|---------|---------|
| `uv sync` | Install/update dependencies from `pyproject.toml` and `uv.lock` |
| `uv add <package>` | Add runtime dependency |
| `uv add --group dev <package>` | Add development dependency |
| `uv run <command>` | Run command in virtual environment |

**Sources:** [CONTRIBUTING.md:6-83](), [pyproject.toml:41-53](), [uv.lock:1-3]()

---

## Code Organization

The codebase is organized into distinct modules with clear responsibilities:

```mermaid
graph TB
    subgraph "Public API"
        Init["fastapi_mcp/__init__.py<br/>FastApiMCP<br/>AuthConfig<br/>OAuthMetadata"]
    end
    
    subgraph "Core Server"
        Server["fastapi_mcp/server.py<br/>FastApiMCP class<br/>mount_http()<br/>mount_sse()<br/>setup_server()"]
        Types["fastapi_mcp/types.py<br/>HTTPRequestInfo<br/>AuthConfig<br/>OAuthMetadata"]
    end
    
    subgraph "OpenAPI Conversion"
        Convert["fastapi_mcp/openapi/convert.py<br/>convert_openapi_to_mcp_tools()<br/>_merge_params()"]
        Utils["fastapi_mcp/openapi/utils.py<br/>clean_schema_for_display()<br/>generate_example_from_schema()"]
    end
    
    subgraph "Transport Layer"
        HTTP["fastapi_mcp/transport/http.py<br/>FastApiHttpSessionManager"]
        SSE["fastapi_mcp/transport/sse.py<br/>FastApiSseTransport"]
    end
    
    subgraph "Execution"
        Execute["fastapi_mcp/execute.py<br/>call_tool()<br/>_execute_tool()"]
    end
    
    subgraph "Tests & Fixtures"
        TestConf["tests/conftest.py<br/>pytest configuration"]
        SimpleApp["tests/fixtures/simple_app.py<br/>simple_fastapi_app fixture"]
        ComplexApp["tests/fixtures/complex_app.py<br/>complex_fastapi_app fixture"]
        TestConversion["tests/test_openapi_conversion.py"]
        TestOther["tests/test_*.py<br/>other test modules"]
    end
    
    subgraph "Examples"
        ExamplesDir["examples/<br/>01_basic_usage_example.py<br/>02_full_schema_description_example.py<br/>..."]
    end
    
    Init --> Server
    Init --> Types
    
    Server --> Convert
    Server --> HTTP
    Server --> SSE
    Server --> Execute
    Server --> Types
    
    Convert --> Utils
    
    TestConf --> SimpleApp
    TestConf --> ComplexApp
    TestConversion --> SimpleApp
    TestConversion --> ComplexApp
    TestOther --> SimpleApp
    TestOther --> ComplexApp
```

**Sources:** [pyproject.toml:63-64](), [tests/conftest.py:1-40](), [examples/README.md:1-12]()

---

## Quality Toolchain

The project uses several tools to maintain code quality, all configured through `pyproject.toml`:

```mermaid
graph TB
    subgraph "Developer Actions"
        WriteCode["Write Code"]
        Commit["Git Commit"]
    end
    
    subgraph "Pre-commit Hooks"
        PreCommitHook["pre-commit<br/>automatic on commit"]
    end
    
    subgraph "Linting & Formatting"
        Ruff["ruff<br/>linter & formatter"]
        RuffCheck["ruff check .<br/>find issues"]
        RuffFormat["ruff format .<br/>auto-format"]
    end
    
    subgraph "Type Checking"
        MyPy["mypy .<br/>static type checking"]
    end
    
    subgraph "Testing"
        Pytest["pytest<br/>test runner"]
        PytestCov["pytest-cov<br/>coverage measurement"]
        AsyncIO["pytest-asyncio<br/>async test support"]
    end
    
    subgraph "Configuration Files"
        PyProjectToml["pyproject.toml<br/>[tool.ruff]<br/>[tool.pytest.ini_options]"]
        PytestIni["pytest.ini<br/>test configuration"]
        CoverageRc[".coveragerc<br/>coverage settings"]
    end
    
    WriteCode --> Commit
    Commit --> PreCommitHook
    
    PreCommitHook --> Ruff
    PreCommitHook --> MyPy
    
    Ruff --> RuffCheck
    Ruff --> RuffFormat
    
    PyProjectToml --> Ruff
    PyProjectToml --> MyPy
    PyProjectToml --> Pytest
    
    PytestIni --> Pytest
    CoverageRc --> PytestCov
    
    Pytest --> PytestCov
    Pytest --> AsyncIO
```

**Tool Configuration:**

| Tool | Configuration | Purpose |
|------|---------------|---------|
| `ruff` | [pyproject.toml:66-68]() | Line length: 120, Target: Python 3.12+ |
| `mypy` | [pyproject.toml:43]() | Static type checking |
| `pytest` | [pyproject.toml:70-73](), [pytest.ini:1-7]() | Asyncio mode: auto, coverage: 80%+ |
| `coverage` | [.coveragerc:1-15]() | Exclude examples/ and tests/, source: fastapi_mcp |
| `pre-commit` | [CONTRIBUTING.md:28-35]() | Automatic quality checks |

**Sources:** [pyproject.toml:41-53,66-73](), [pytest.ini:1-7](), [.coveragerc:1-15](), [CONTRIBUTING.md:86-113]()

---

## Testing Infrastructure

The test suite is organized with fixtures for reusable test applications:

```mermaid
graph TB
    subgraph "Test Entry Point"
        Conftest["tests/conftest.py<br/>pytest configuration<br/>fixture imports"]
    end
    
    subgraph "Fixtures"
        Types["tests/fixtures/types.py<br/>type definitions"]
        ExampleData["tests/fixtures/example_data.py<br/>test data"]
        SimpleApp["tests/fixtures/simple_app.py<br/>simple_fastapi_app()<br/>6 endpoints"]
        ComplexApp["tests/fixtures/complex_app.py<br/>complex_fastapi_app()<br/>4 endpoints with params"]
    end
    
    subgraph "Test Modules"
        TestConversion["tests/test_openapi_conversion.py<br/>test_simple_app_conversion()<br/>test_complex_app_conversion()<br/>test_parameter_handling()"]
        TestOther["tests/test_*.py<br/>other test files"]
    end
    
    subgraph "Coverage"
        CoverageData[".coverage<br/>coverage data"]
        CoverageReport["XML & Terminal Reports<br/>80% minimum"]
    end
    
    Conftest --> Types
    Conftest --> ExampleData
    Conftest --> SimpleApp
    Conftest --> ComplexApp
    
    SimpleApp --> TestConversion
    ComplexApp --> TestConversion
    
    SimpleApp --> TestOther
    ComplexApp --> TestOther
    
    TestConversion --> CoverageData
    TestOther --> CoverageData
    CoverageData --> CoverageReport
```

**Test Fixtures:**

| Fixture | Endpoints | Purpose |
|---------|-----------|---------|
| `simple_fastapi_app` | 6 | Basic CRUD operations: list_items, get_item, create_item, update_item, delete_item, raise_error |
| `complex_fastapi_app` | 4 | Complex parameters: list_products (query params), get_product (path params), create_order (request body), get_customer (array params) |

**Coverage Configuration:**

- Minimum coverage: 80% ([pytest.ini:2]())
- Excluded: examples/, tests/ ([.coveragerc:2-4]())
- Source: fastapi_mcp ([.coveragerc:9]())
- Parallel execution supported ([.coveragerc:5-7]())

**Sources:** [tests/conftest.py:1-40](), [tests/test_openapi_conversion.py:1-425](), [pytest.ini:1-7](), [.coveragerc:1-15]()

---

## Development Dependencies

The project separates runtime and development dependencies:

```mermaid
graph LR
    subgraph "Runtime Dependencies"
        FastAPI["fastapi>=0.100.0<br/>web framework"]
        MCP["mcp>=1.12.0<br/>MCP protocol"]
        Pydantic["pydantic>=2.0.0<br/>data validation"]
        HTTPX["httpx>=0.24.0<br/>HTTP client"]
        Uvicorn["uvicorn>=0.20.0<br/>ASGI server"]
        Typer["typer>=0.9.0<br/>CLI support"]
        Rich["rich>=13.0.0<br/>terminal formatting"]
    end
    
    subgraph "Development Dependencies"
        MyPyDev["mypy>=1.15.0<br/>type checking"]
        RuffDev["ruff>=0.9.10<br/>linting/formatting"]
        PytestDev["pytest>=8.3.5<br/>testing framework"]
        PytestAsync["pytest-asyncio>=0.26.0<br/>async tests"]
        PytestCovDev["pytest-cov>=6.1.1<br/>coverage"]
        PreCommitDev["pre-commit>=4.2.0<br/>git hooks"]
        JWT["pyjwt>=2.10.1<br/>JWT testing"]
        Crypto["cryptography>=44.0.2<br/>crypto testing"]
    end
    
    subgraph "Type Stubs"
        TypesSetuptools["types-setuptools"]
        TypesJSON["types-jsonschema"]
    end
    
    FastAPI -.->|depends on| Pydantic
    MCP -.->|uses| HTTPX
    
    MyPyDev -.->|checks| FastAPI
    PytestDev -.->|needs| PytestAsync
    PytestDev -.->|needs| PytestCovDev
```

**Runtime Dependencies** ([pyproject.toml:28-39]()):
- Core: `fastapi`, `mcp`, `pydantic`, `httpx`
- Server: `uvicorn`
- CLI: `typer`, `rich`
- Utilities: `requests`, `tomli`, `pydantic-settings`

**Development Dependencies** ([pyproject.toml:42-53]()):
- Quality: `mypy`, `ruff`, `pre-commit`
- Testing: `pytest`, `pytest-asyncio`, `pytest-cov`
- Test utilities: `pyjwt`, `cryptography`
- Type stubs: `types-setuptools`, `types-jsonschema`

**Sources:** [pyproject.toml:28-53]()

---

## Build Configuration

The project uses `hatchling` as the build backend with PEP 517 compliance:

**Build System Configuration** ([pyproject.toml:1-3]()):
```
requires = ["hatchling", "tomli"]
build-backend = "hatchling.build"
```

**Package Metadata:**

| Field | Value |
|-------|-------|
| Name | `fastapi-mcp` |
| Version | `0.4.0` |
| Python | `>=3.10` |
| License | MIT ([LICENSE:1-22]()) |
| Build Target | [pyproject.toml:63-64]() - packages = ["fastapi_mcp"] |

**Classifiers** ([pyproject.toml:15-26]()):
- Development Status: Alpha
- Intended Audience: Developers
- License: MIT
- Python: 3.10, 3.11, 3.12
- Framework: FastAPI
- Keywords: fastapi, openapi, mcp, llm, claude, ai

**Sources:** [pyproject.toml:1-74](), [LICENSE:1-22]()

---

## Examples Directory

The examples directory provides reference implementations for common use cases:

**Examples Overview** ([examples/README.md:1-12]()):

| Example | File | Purpose |
|---------|------|---------|
| 01 | `01_basic_usage_example.py` | Basic FastAPI-MCP integration |
| 02 | `02_full_schema_description_example.py` | Customizing schema descriptions |
| 03 | `03_custom_exposed_endpoints_example.py` | Controlling exposed endpoints |
| 04 | `04_separate_server_example.py` | Separate MCP server deployment |
| 05 | `05_reregister_tools_example.py` | Dynamic endpoint registration |
| 06 | `06_custom_mcp_router_example.py` | Advanced routing configuration |
| 07 | `07_configure_http_timeout_example.py` | Customizing timeout settings |

These examples serve as both documentation and integration tests for the library.

**Sources:** [examples/README.md:1-12](), [MANIFEST.in:7]()

---

## Code Quality Standards

All code must meet these standards before merging:

**Type Safety:**
- All public APIs must have type annotations
- `mypy .` must pass with no errors
- Use `from __future__ import annotations` for forward references

**Code Style:**
- Line length: 120 characters ([pyproject.toml:67]())
- Format with `ruff format .`
- Lint with `ruff check .` - all issues must be resolved

**Testing:**
- Minimum 80% code coverage ([pytest.ini:2]())
- All tests must pass: `pytest`
- Async tests supported via `pytest-asyncio` ([pyproject.toml:47]())

**Documentation:**
- Public classes and functions must have docstrings
- Examples in `examples/` directory must be functional
- README.md must be updated for new features

**Sources:** [CONTRIBUTING.md:98-113](), [pyproject.toml:66-73](), [pytest.ini:1-7]()

---

## Commit and PR Guidelines

**Commit Messages:**
- Use descriptive commit messages
- Reference issue numbers when applicable
- Format: `Add feature X` or `Fix issue #123`

**Pre-commit Hooks** ([CONTRIBUTING.md:28-35]()):
```bash
uv run pre-commit install  # One-time setup
```

Pre-commit automatically runs:
- `ruff check` - linting
- `ruff format` - formatting
- `mypy` - type checking

**Pull Request Process:**
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/name`
3. Make changes and ensure all quality checks pass
4. Commit changes: `git commit -m "Description"`
5. Push to fork: `git push origin feature/name`
6. Open PR against `tadata-org/fastapi_mcp:main`
7. Address review feedback
8. Merge after approval

**Sources:** [CONTRIBUTING.md:86-131]()

---

## Continuous Integration

The project uses GitHub Actions for CI/CD (configuration not shown in provided files, but standard workflow includes):

**Expected CI Checks:**
- Linting with `ruff`
- Type checking with `mypy`
- Test suite with `pytest`
- Coverage reporting
- Build validation with `hatchling`

**Sources:** [pyproject.toml:1-74](), [CONTRIBUTING.md:1-143]()

---

## Release Process

**Versioning:**
- Follows [SemVer](http://semver.org/) ([CONTRIBUTING.md:128]())
- Version defined in [pyproject.toml:7]()
- Current version: `0.4.0`

**Distribution:**
- Built with `hatchling` ([pyproject.toml:1-3]())
- Published to PyPI: https://pypi.org/project/fastapi-mcp/ ([pyproject.toml:59]())
- Changelog maintained: https://github.com/tadata-org/fastapi_mcp/blob/main/CHANGELOG.md ([pyproject.toml:61]())

**Sources:** [pyproject.toml:1-74](), [CONTRIBUTING.md:128]()

---

For detailed instructions on specific development tasks:
- **Setting up your environment:** See [Setting Up Development Environment](#8.1)
- **Running and writing tests:** See [Testing](#8.2)
- **Submitting contributions:** See [Contributing](#8.3)

---

