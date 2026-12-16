<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 5 Client · fetched 2026-11-16 -->

# Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/cli/commands/__init__.py](src/dstack/_internal/cli/commands/__init__.py)
- [src/dstack/_internal/cli/commands/attach.py](src/dstack/_internal/cli/commands/attach.py)
- [src/dstack/_internal/cli/commands/completion.py](src/dstack/_internal/cli/commands/completion.py)
- [src/dstack/_internal/cli/commands/delete.py](src/dstack/_internal/cli/commands/delete.py)
- [src/dstack/_internal/cli/commands/logs.py](src/dstack/_internal/cli/commands/logs.py)
- [src/dstack/_internal/cli/commands/server.py](src/dstack/_internal/cli/commands/server.py)
- [src/dstack/_internal/cli/commands/stop.py](src/dstack/_internal/cli/commands/stop.py)
- [src/dstack/_internal/cli/main.py](src/dstack/_internal/cli/main.py)
- [src/dstack/_internal/core/services/configs/__init__.py](src/dstack/_internal/core/services/configs/__init__.py)
- [src/dstack/api/__init__.py](src/dstack/api/__init__.py)

</details>



The Client component of `dstack` represents the primary interface for users to interact with the system. It encompasses the Command-Line Interface (CLI), the Python SDK, and the underlying configuration management system. The Client translates user intent—defined in YAML or Python—into server-side orchestration plans to manage computational resources across cloud and on-premise backends.

## Client Architecture

The dstack Client is built on a layered architecture that separates command-line parsing, high-level user abstractions (SDK), and low-level server communication.

### Code-to-System Mapping
The following diagram maps user-facing concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["dstack CLI\n(main.py)"]
        SDK["Python SDK\n(dstack.api)"]
    end

    subgraph "Command Implementation"
        BaseCmd["BaseCommand\n(_internal/cli/commands/__init__.py)"]
        ApplyCmd["ApplyCommand\n(_internal/cli/commands/apply.py)"]
        ServerCmd["ServerCommand\n(_internal/cli/commands/server.py)"]
    end

    subgraph "Programmatic Interface"
        PublicClient["Client\n(api/_public/__init__.py)"]
        RunColl["RunCollection\n(api/_public/runs.py)"]
    end

    subgraph "Server API Wrapper"
        SrvClient["APIClient\n(api/server/__init__.py)"]
        RunsAPI["RunsAPIClient\n(api/server/_runs.py)"]
    end

    CLI --> BaseCmd
    BaseCmd --> ApplyCmd
    BaseCmd --> ServerCmd
    SDK --> PublicClient
    PublicClient --> RunColl
    ApplyCmd --> RunColl
    RunColl --> RunsAPI
    RunsAPI --> SrvClient
    SrvClient -->|"REST API"| Server["dstack Server"]
```

**Sources:** [src/dstack/_internal/cli/main.py:39-90](), [src/dstack/_internal/cli/commands/__init__.py:15-81](), [src/dstack/api/__init__.py:24-26](), [src/dstack/_internal/cli/commands/server.py:17-106]()

## CLI and Commands

The CLI is the entry point for most users. It is implemented using `argparse` and a custom command registration system. Each command (e.g., `apply`, `run`, `stop`) inherits from `BaseCommand` or `APIBaseCommand` [src/dstack/_internal/cli/commands/__init__.py:15-81]().

*   **Registration**: Commands register themselves with the main parser in `main.py` [src/dstack/_internal/cli/main.py:68-89]().
*   **Context**: `APIBaseCommand` automatically initializes a `Client` instance from the local configuration based on the `--project` flag or environment variables [src/dstack/_internal/cli/commands/__init__.py:70-81]().
*   **Execution**: Commands like `dstack attach` handle complex interactions like SSH tunneling and log streaming [src/dstack/_internal/cli/commands/attach.py:78-144]().

For details, see [CLI Commands](#5.1).

## Configuration and Project Management

The client manages local state and project configurations via the `ConfigManager`. This handles the `~/.dstack/config.yml` file, which stores project URLs, access tokens, and default settings [src/dstack/_internal/core/services/configs/__init__.py:18-86]().

*   **Global Config**: Manages the list of projects and the currently active one [src/dstack/_internal/core/services/configs/__init__.py:44-50]().
*   **YAML Processing**: Configurations (like `dstack.yml`) are parsed, validated against Pydantic models, and interpolated before being sent to the server.

For details, see [Configuration System](#5.2) and [Repository Management](#5.3).

## Python API Client (SDK)

The Python SDK provides programmatic access to `dstack`. It consists of a high-level public API (`dstack.api`) and a low-level server wrapper (`dstack.api.server`).

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `Client` | Main entry point for the SDK | [src/dstack/api/__init__.py:24]() |
| `RunCollection` | High-level methods for managing runs, tasks, and services | [src/dstack/api/_public/runs.py:51-371]() |
| `RunsAPIClient` | Low-level REST calls for run operations | [src/dstack/api/server/_runs.py:26-86]() |

For details, see [Python API Client](#5.4).

## The Plan-Apply Workflow

The client implements a "Plan-Apply" pattern for resource management. This ensures users can preview changes (such as instance costs and types) before they are provisioned.

```mermaid
sequenceDiagram
    participant User
    participant CLI as Client (CLI/SDK)
    participant Server as dstack Server

    User->>CLI: dstack apply -f task.yml
    CLI->>Server: get_run_plan(RunSpec)
    Server-->>CLI: RunPlan (Offers, Diff)
    CLI->>User: Display Plan & Request Confirmation
    User->>CLI: Confirm (Yes)
    CLI->>Server: apply_plan(RunPlan)
    Server-->>CLI: Run (Provisioning Started)
    CLI->>User: Stream Logs / Attach
```

**Sources:** [src/dstack/_internal/cli/commands/apply.py](), [src/dstack/_internal/cli/commands/attach.py:85-95]()

For details, see [Plan-Apply Pattern](#5.5).

## Core User Operations

| Command | Functionality | Key Logic |
| :--- | :--- | :--- |
| `attach` | Forwards ports and connects to a running job via SSH | [src/dstack/_internal/cli/commands/attach.py:102-123]() |
| `logs` | Streams logs from a specific replica and job | [src/dstack/_internal/cli/commands/logs.py:51-60]() |
| `stop` | Gracefully stops or aborts a run | [src/dstack/_internal/cli/commands/stop.py:21-26]() |
| `server` | Starts the dstack server as a local process | [src/dstack/_internal/cli/commands/server.py:98-106]() |

**Sources:** [src/dstack/_internal/cli/main.py:68-89](), [src/dstack/_internal/cli/commands/attach.py:25-76](), [src/dstack/_internal/cli/commands/logs.py:13-42]()

---

