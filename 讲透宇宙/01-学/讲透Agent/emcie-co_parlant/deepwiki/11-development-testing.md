<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 11 Development & Testing · fetched 2026-11-13 -->

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [CLAUDE.md](CLAUDE.md)
- [scripts/ci/github_action_ubuntu_2404_free_space.sh](scripts/ci/github_action_ubuntu_2404_free_space.sh)
- [scripts/publish.py](scripts/publish.py)
- [scripts/version.py](scripts/version.py)
- [src/parlant/api/services.py](src/parlant/api/services.py)
- [tests/api/test_services.py](tests/api/test_services.py)
- [tests/core/stable/services/tools/test_openapi.py](tests/core/stable/services/tools/test_openapi.py)
- [tests/e2e/test_client_cli_via_api.py](tests/e2e/test_client_cli_via_api.py)
- [tests/e2e/test_server_cli.py](tests/e2e/test_server_cli.py)
- [tests/e2e/test_utilities.py](tests/e2e/test_utilities.py)
- [tests/test_utilities.py](tests/test_utilities.py)

</details>



This document provides an overview of Parlant's development and testing infrastructure, including the testing framework, development environment setup, and extension mechanisms. It serves as a guide for developers who want to contribute to Parlant or build custom extensions.

For detailed information on specific topics, see:
- Testing Framework implementation - [Testing Framework](#11.1)
- Development environment setup - [Development Environment](#11.2)
- Creating custom components - [Extension & Customization](#11.3)

## Development Architecture

Parlant provides a comprehensive development and testing infrastructure that supports multiple development workflows and testing strategies.

```mermaid
graph TB
    subgraph "Development Tools"
        CLI["parlant CLI<br/>client.py"]
        Server["parlant-server<br/>server.py"]
        MigrationTool["parlant-prepare-migration<br/>prepare_migration.py"]
        VersionTool["scripts/version.py"]
    end
    
    subgraph "Testing Framework"
        Behave["Behave/Gherkin<br/>Feature testing"]
        NLPTest["nlp_test<br/>LLM-as-a-Judge"]
        Utilities["test_utilities.py<br/>Fixtures & Helpers"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>Core components"]
        E2ETests["E2E Tests<br/>Server integration"]
        APITests["API Tests<br/>Endpoint validation"]
    end
    
    subgraph "Test Infrastructure"
        Fixtures["pytest fixtures<br/>conftest.py"]
        CachedGen["CachedSchematicGenerator<br/>Response caching"]
        JournalHooks["JournalingEngineHooks<br/>Context tracking"]
    end
    
    subgraph "Extension Points"
        Hooks["EngineHooks<br/>Lifecycle events"]
        Modules["External modules<br/>--module flag"]
        ToolServices["ToolService<br/>Custom integrations"]
    end
    
    CLI --> Server
    Server --> Hooks
    Server --> Modules
    
    Fixtures --> Utilities
    Utilities --> CachedGen
    Utilities --> JournalHooks
    
    UnitTests --> Fixtures
    E2ETests --> Fixtures
    APITests --> Fixtures
```

**Development Architecture Overview**

Sources: [src/parlant/bin/client.py:1-50](), [src/parlant/bin/server.py:1-100](), [tests/test_utilities.py:124-137](), [scripts/version.py:1-30]()

## Testing Framework

Parlant includes an integrated testing framework that often uses "LLM-as-a-Judge" assertions via `nlp_test` to validate agent behavior in natural language rather than exact string matching.

### Core Components

| Component | Purpose | Key Entity/Function |
|-----------|---------|-------------|
| **nlp_test** | LLM-based condition checking for assertions | `nlp_test()` [tests/test_utilities.py:178-227]() |
| **Engine Hooks** | Tracks engine state for validation | `JournalingEngineHooks` [tests/test_utilities.py:124-137]() |
| **Mock Servers** | Simulates external tool environments | `run_service_server`, `run_mcp_server` [tests/test_utilities.py:102-104]() |
| **Sync Awaiter** | Synchronous execution of async code in tests | `SyncAwaiter` [tests/test_utilities.py:115-121]() |

### Test Utilities

The test infrastructure provides several utilities to improve test performance and debugging:

| Utility | Purpose | Location |
|---------|---------|----------|
| `CachedSchematicGenerator` | Caches LLM responses to speed up test execution | [tests/test_utilities.py:239-312]() |
| `JournalingEngineHooks` | Tracks `EngineContext` per trace ID for debugging | [tests/test_utilities.py:124-137]() |
| `_TestLogger` | Capture logs during test execution | [tests/test_utilities.py:139-177]() |
| `create_agent` | Helper to bootstrap agents in tests | [tests/test_utilities.py:229-235]() |

Sources: [tests/test_utilities.py:115-312]()

## Test Types

Parlant supports multiple testing approaches, ranging from low-level unit tests to full system E2E tests.

### Unit & API Tests
API tests validate the REST layer using `httpx.AsyncClient`. They verify DTO transformations and error handling.

```python
# Example from tests/api/test_services.py
async def test_that_sdk_service_is_created(async_client: httpx.AsyncClient) -> None:
    response = await async_client.put(
        "/services/my_sdk_service",
        json={"kind": "sdk", "sdk": {"url": "https://example.com/sdk"}}
    )
    assert response.status_code == 200
```
Sources: [tests/api/test_services.py:35-57]()

### E2E Tests
End-to-end tests validate the complete system through the server and CLI, often testing persistence across restarts.

```mermaid
graph TB
    subgraph "Test Process"
        TestFunc["test_that_guidelines_are_loaded"]
        ServerProc["subprocess.Popen<br/>run_server()"]
    end
    
    subgraph "Verification"
        APIClient["API Helper"]
        NLPJudge["nlp_test()"]
    end
    
    TestFunc -->|Starts| ServerProc
    TestFunc -->|Queries| APIClient
    APIClient -->|Requests| ServerProc
    TestFunc -->|Validates| NLPJudge
```

**E2E Test Architecture**

Sources: [tests/e2e/test_server_cli.py:65-95](), [tests/e2e/test_utilities.py:95-170]()

## Development Environment

### Tooling
Parlant uses `uv` for package management and project orchestration.

- **Installation**: Managed via `scripts/install_packages.py`.
- **Versioning**: Controlled by `scripts/version.py`, which updates `pyproject.toml` and `src/parlant/core/version.py`. [scripts/version.py:72-85]()
- **Dev Container**: A pre-configured `.devcontainer/devcontainer.json` provides a consistent environment with `mypy`, `ruff`, and Python 3.10. [.devcontainer/devcontainer.json:12-32]()

### Server Configuration
The server can be started with custom modules to extend its functionality at runtime.

```bash
# Start server with a specific module
parlant-server run --module tests.modules.tech_store
```
Sources: [tests/e2e/test_server_cli.py:171-172](), [src/parlant/bin/server.py:1-100]()

## Extension Mechanisms

### Engine Hooks
Developers can intercept the `AlphaEngine` loop by implementing `EngineHooks`. The `JournalingEngineHooks` is a primary example used in testing to capture `EngineContext`.

Sources: [tests/test_utilities.py:124-137](), [src/parlant/core/engines/alpha/hooks.py:1-50]()

### Custom Tool Services
New tool integration types can be added by implementing the `ToolService` interface. Current implementations include:
- `PluginClient` (SDK/Native) [src/parlant/api/services.py:32]()
- `OpenAPIClient` [src/parlant/api/services.py:33]()
- `MCPToolClient` [src/parlant/api/services.py:31]()

### CI/CD Pipeline
Parlant uses GitHub Actions for automation:
- **Linting**: `ruff` and `mypy` checks on every PR. [.github/workflows/lint.yml:39-41]()
- **Docker**: Automated builds for `amd64` and `arm64` published to `ghcr.io`. [.github/workflows/docker-publish.yml:81-92]()
- **Publishing**: Managed via `scripts/publish.py` for both PyPI and Docker. [scripts/publish.py:49-112]()

Sources: [scripts/publish.py:1-113](), [.github/workflows/lint.yml:1-42]()

---

