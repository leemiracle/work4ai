<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 10 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [scripts/check_dependency_sources.py](scripts/check_dependency_sources.py)
- [tests/unit/tools/test_launch_app.py](tests/unit/tools/test_launch_app.py)
- [uv.lock](uv.lock)

</details>



The Artemis testing infrastructure is designed to ensure the reliability of autonomous agents across a wide range of hardware and software environments. The suite spans from low-level unit tests for individual components to complex multi-device end-to-end (E2E) scenarios that verify the integration of the CLI, SDK, Daemon, and MCP layers.

## Test Suite Hierarchy

Artemis categorizes its tests into four primary tiers, organized within the `tests/` directory:

| Tier | Focus | Key Components Tested |
| :--- | :--- | :--- |
| **Unit Tests** | Individual logic blocks | CLI commands, DataEngine persistence, Step/Trace repositories, and Agent nodes. |
| **Integration Tests** | Subsystem interaction | MCP tool execution, ADB driver responses, and ReactiveRunner loops. |
| **E2E Tests** | System-wide flows | Multi-device discovery, Daemon API orchestration, and SDK client targeting. |
| **Tool-Level Tests** | External interfaces | MCP server configuration generation and installation for various IDEs. |

### System Integration Map
The following diagram illustrates how the test suite targets different layers of the Artemis architecture, bridging high-level CLI/SDK interfaces with the underlying device and data layers.

```mermaid
graph TD
    subgraph "Interface Layer"
        ["test_cli.py"] --> ["artemis.interfaces.cli.main:app"]
        ["test_multi_port_end_to_end.py"] --> ["ArtemisClient"]
    end

    subgraph "Orchestration Layer"
        ["ArtemisClient"] --> ["artemis.runtime.daemon_client:ensure_daemon_running"]
        ["test_multi_port_end_to_end.py"] --> ["mcp_server.tools.task_runner:mobile_run_task"]
    end

    subgraph "Execution & Resource Layer"
        ["mobile_run_task"] --> ["artemis.runtime.device_lock:DeviceExecutionLock"]
        ["mobile_run_task"] --> ["artemis.runtime.device_pool:device_pool"]
    end

    subgraph "Data Layer"
        ["test_multi_port_end_to_end.py"] --> ["mcp_server.utils:trace_store"]
        ["artemis.runtime.daemon_client:get_daemon_status"] --> ["artemis.config:Settings"]
    end
```
**Sources:** [tests/unit/test_cli.py:18-20](), [tests/e2e/test_multi_port_end_to_end.py:44-58]()

---

## Unit Testing
Unit tests focus on isolated logic without requiring physical device connectivity. They verify the core behavior of subsystems like the CLI, agent nodes, and data repositories.

Key patterns include:
*   **CLI Verification**: Using `typer.testing.CliRunner` to simulate command-line execution and verify exit codes and output banners [tests/unit/test_cli.py:17-27]().
*   **Configuration Mocking**: Testing how the CLI generates configuration snippets for different IDEs (e.g., Cursor, Windsurf, VSCode) [tests/unit/test_cli.py:108-120]().
*   **Environment Simulation**: Mocking `pathlib.Path.home` and project roots to verify installation scripts [tests/unit/test_cli.py:145-152]().
*   **Mocking External Dependencies**: Using `unittest.mock.patch` to isolate components from external services like ADB or LLMs. For example, `test_find_package_cache_hit` demonstrates mocking `list_packages_async` and the `hopper` agent to test package lookup logic without actual device interaction [tests/unit/tools/test_launch_app.py:31-54]().

For detailed information on subsystem-specific unit tests and mocking strategies, see **[Unit Tests](#10.1)**.

**Sources:** [tests/unit/test_cli.py:15-120](), [tests/unit/tools/test_launch_app.py:31-54]()

---

## Integration and E2E Testing
Integration and E2E tests verify the "Multi-Port" nature of Artemis, ensuring that the system functions correctly whether accessed via the SDK, CLI, or MCP server.

### Multi-Device Orchestration
E2E tests utilize a `pytest` fixture to ensure the `Artemis Daemon` is active before execution [tests/e2e/test_multi_port_end_to_end.py:61-66](). These tests validate:
*   **Device Discovery**: Ensuring `device_pool` correctly identifies and classifies physical phones versus emulators [tests/e2e/test_multi_port_end_to_end.py:81-106]().
*   **Concurrency & Locking**: Verifying that `DeviceExecutionLock` provides isolation, allowing concurrent tasks on different serial numbers [tests/e2e/test_multi_port_end_to_end.py:175-180]().
*   **Cross-Port Consistency**: Checking that a task started via the MCP `mobile_run_task` tool can be tracked and managed via the Daemon API [tests/e2e/test_multi_port_end_to_end.py:131-152]().

### Data Persistence Verification
The E2E suite verifies that `Settings` and `artemis.jsonc` configurations are correctly propagated to the `ModelRouter` and `DataEngine` [tests/e2e/test_multi_port_end_to_end.py:68-78]().

For details on physical action testing, remote ADB, and real-device video acceptance, see **[Integration & E2E Tests](#10.2)**.

```mermaid
sequenceDiagram
    participant T as E2E Test Suite
    participant D as Artemis Daemon
    participant L as DeviceExecutionLock
    participant P as DevicePool

    T->>D: ensure_daemon_running()
    T->>P: list_devices()
    P-->>T: [Phone, Emulator]
    T->>L: acquire(serial_1)
    T->>L: acquire(serial_2)
    Note over L: Both acquired (Independence)
    T->>D: submit_task_to_daemon(trace_id)
    D->>T: status: "running"
```
**Sources:** [tests/e2e/test_multi_port_end_to_end.py:44-54](), [tests/e2e/test_multi_port_end_to_end.py:159-180]()

---

## Tooling and MCP Testing
Artemis includes specialized tests for its Model Context Protocol (MCP) implementations. These tests ensure that the agent can be seamlessly integrated into AI IDEs.

*   **Config Generation**: Verifying that `artemis mcp --generate-config` produces valid JSON/TOML for various clients, including specific tool definitions like `mobile_run_task` and `mobile_get_device_state` [tests/unit/test_cli.py:75-106]().
*   **Installation Logic**: Testing the deployment of "Mobile Testing Mindset" rules and global markdown instructions to IDE configuration directories [tests/unit/test_cli.py:165-172]().

### Continuous Integration (CI) Workflow
The `.github/workflows/ci.yml` workflow defines the automated testing process for Artemis. It includes several jobs to ensure code quality and functionality:
*   **`python-quality`**: Runs on `ubuntu-latest` and `windows-latest` to perform static analysis, formatting checks (`ruff format --check`), linting (`ruff check`), quality ratchets, and type-checking (`pyright`) [.github/workflows/ci.yml:20-78](). It also runs deterministic Python tests (unit and tool tests) using `pytest` [.github/workflows/ci.yml:69-78]().
*   **`frontend`**: Executes frontend tests (`npm test`) and builds the production frontend assets (`npm run build`) for the `showcase_ui` application [.github/workflows/ci.yml:80-106]().
*   **`package`**: Builds Python packages (wheels and sdists) for `artemis-client` and `artemis`, then smoke-tests the installed packages and CLI commands in a clean environment [.github/workflows/ci.yml:108-179]().

### Dependency Source Checks
A critical part of the CI workflow is `scripts/check_dependency_sources.py`, which ensures that all project dependencies are sourced from public registries (PyPI for Python, npm for Node.js) and use HTTPS. This prevents accidental reliance on private or insecure package sources [scripts/check_dependency_sources.py:16-68](). The `uv.lock` file is checked for Python dependencies [scripts/check_dependency_sources.py:39-54]() and `apps/showcase_ui/package-lock.json` for Node.js dependencies [scripts/check_dependency_sources.py:56-59]().

```mermaid
graph TD
    A[GitHub Push/PR] --> B(CI Workflow: .github/workflows/ci.yml)

    subgraph "Python Quality Job"
        B --> PQ1(Check out repository)
        PQ1 --> PQ2(Set up Python 3.12)
        PQ2 --> PQ3(Check public dependency sources)
        PQ3 --> PQ4(Set up uv)
        PQ4 --> PQ5(Install locked dev environment)
        PQ5 --> PQ6(Check Python formatting)
        PQ6 --> PQ7(Lint Python)
        PQ7 --> PQ8(Enforce quality ratchets)
        PQ8 --> PQ9(Type-check core modules)
        PQ9 --> PQ10(Run deterministic Python tests)
    end

    subgraph "Frontend Job"
        B --> F1(Check out repository)
        F1 --> F2(Set up Node.js)
        F2 --> F3(Install locked frontend dependencies)
        F3 --> F4(Run frontend tests)
        F4 --> F5(Build frontend for production)
    end

    subgraph "Package Job"
        B --> PK1(Check out repository)
        PK1 --> PK2(Set up Python 3.12)
        PK2 --> PK3(Set up uv)
        PK3 --> PK4(Set up Node.js)
        PK4 --> PK5(Build frontend assets for wheel)
        PK5 --> PK6(Build client and Artemis distributions)
        PK6 --> PK7(Install wheels in clean environment)
        PK7 --> PK8(Smoke-test installed package and CLI)
        PK8 --> PK9(Upload distributions)
    end

    PQ3 -- Uses --> C(scripts/check_dependency_sources.py)
    C -- Checks --> D(uv.lock)
    C -- Checks --> E(apps/showcase_ui/package-lock.json)
    PQ10 -- Runs --> F(tests/unit/)
    PQ10 -- Runs --> G(tests/tools/)
    PQ10 -- Runs --> H(packages/artemis-client/tests/)
```
**Sources:** [.github/workflows/ci.yml:1-179](), [scripts/check_dependency_sources.py:16-68](), [uv.lock:1-10]()

**Sources:** [tests/unit/test_cli.py:67-143]()

---

