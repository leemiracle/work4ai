<!-- source: DeepWiki mcp.deepwiki.com · repo temporalio/temporal · page 9 Development and Operations · fetched 2026-11-19 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/mise.toml](.github/mise.toml)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [.goreleaser.yml](.goreleaser.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [cmd/tools/elasticsearch/main.go](cmd/tools/elasticsearch/main.go)
- [common/metrics/runtime.go](common/metrics/runtime.go)
- [common/testing/mocksdk/client_mock.go](common/testing/mocksdk/client_mock.go)
- [common/testing/mocksdk/generate.go](common/testing/mocksdk/generate.go)
- [common/testing/mocksdk/generate.sh](common/testing/mocksdk/generate.sh)
- [common/testing/mocksdk/worker_mock.go](common/testing/mocksdk/worker_mock.go)
- [common/testing/mocksdk/workflowrun_mock.go](common/testing/mocksdk/workflowrun_mock.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [service/frontend/namespace_handler.go](service/frontend/namespace_handler.go)
- [service/frontend/namespace_handler_test.go](service/frontend/namespace_handler_test.go)
- [tests/mixedbrain/go.mod](tests/mixedbrain/go.mod)
- [tests/mixedbrain/go.sum](tests/mixedbrain/go.sum)
- [tools/elasticsearch/handler_test.go](tools/elasticsearch/handler_test.go)

</details>



This page provides a high-level overview of the Temporal server development toolchain, build processes, deployment configurations, and testing infrastructure. It serves as a roadmap for contributors and operators to understand how the system is built, validated, and managed.

---

## Development Toolchain

The Temporal server development environment is centered around the Go toolchain and a robust `Makefile` that orchestrates build, lint, and generation tasks.

### Build System
The `Makefile` is the primary entry point for all development operations. It manages tool installation, binary compilation, and test execution.

| Target | Description |
|---|---|
| `make install` | Performs a full build, including tool installation and binary compilation. [Makefile:3]() |
| `make bins` | Rebuilds all server and tool binaries (used by Dockerfile). [Makefile:6]() |
| `make start` | Starts the Temporal server locally using SQLite as an in-memory database. [CONTRIBUTING.md:131]() |
| `make start-dependencies` | Launches external dependencies (UI, DBs, Metrics) via `docker compose`. [CONTRIBUTING.md:32-34]() |

### Code Generation
The project relies on a complex protobuf and code generation pipeline. This includes generating gRPC service definitions, internal state machine wrappers, and logging tags. The repository requires the Protocol buffers compiler (`protoc`) for any changes to `.proto` files. [CONTRIBUTING.md:14-16](). Code generation is triggered via `make proto`, which runs `lint-protos`, `lint-api`, `protoc`, and `proto-codegen`. [Makefile:27]()

For details, see [Build System and Code Generation](#9.1).

---

## Configuration and Deployment

Temporal is designed to be highly configurable, supporting multiple persistence backends and flexible deployment topologies.

### Local Development
Developers can start a dev server using the Temporal CLI (`temporal server start-dev`) [README.md:38-40]() or use the repository's `Makefile` to run specific configurations like Cassandra with Elasticsearch [CONTRIBUTING.md:139-140](). The server utilizes SQLite as an in-memory database by default for ease of local setup. [CONTRIBUTING.md:28-30]()

### Infrastructure for Deployment
Deployment is supported via Docker and `docker-compose`. The repository provides `develop/github/docker-compose.yml` which defines services for Cassandra, MySQL, PostgreSQL, Elasticsearch, and OpenSearch to facilitate consistent environments across development and CI. [develop/github/docker-compose.yml:6-109]()

For details, see [Configuration and Deployment](#9.2).

---

## Testing Strategy

The repository employs a multi-tiered testing strategy to ensure platform reliability and durability, heavily integrated with GitHub Actions for CI.

### Test Categories
Tests are categorized based on their scope and dependencies:

*   **Unit Tests**: Focused on individual logic components with no dependencies other than the test target and mocks. [CONTRIBUTING.md:75](). These are filtered to exclude functional and persistence test roots. [Makefile:131]()
*   **Integration Tests**: Validate the interaction between the server and persistence backends. [CONTRIBUTING.md:76](). Located in `common/persistence/tests` and `tools/tests`. [Makefile:126-127]()
*   **Functional Tests**: End-to-end tests covering full platform functionality, located in the `./tests` directory. [CONTRIBUTING.md:77-78]()

### CI and Test Runner
Temporal uses `gotestsum` to manage test execution and report generation. [Makefile:191-193](). The CI pipeline in `.github/workflows/run-tests.yml` shards tests and runs them against a matrix of databases (e.g., `postgres12`, `mysql8`, `cass_es`). [.github/workflows/run-tests.yml:113-151]()

**Test Execution Flow:**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Developer submits PR"]
        F["CI identifies changes"]
    end
    subgraph "Code Entity Space"
        B["gotestsum"]
        C["Makefile functional-test-coverage"]
        D["run-tests.yml"]
        E["junit-report"]
    end
    A --> D
    D --> F
    F -- "persistence changes" --> C
    C --> B
    B --> E
```
Sources: [.github/workflows/run-tests.yml:87-93](), [Makefile:142-143](), [Makefile:191-193]()

For details, see [Testing Strategy](#9.3).

---

## Operational Tools

Temporal includes a suite of CLI tools for managing the server lifecycle and debugging production issues.

### Schema and Index Management
*   **`temporal-cassandra-tool`**: Used for Cassandra keyspace creation and schema migrations. [Makefile:6]()
*   **`temporal-sql-tool`**: Agnostic tool for SQL operations (MySQL, PostgreSQL), supporting schema setup and updates. [Makefile:6](), [CONTRIBUTING.md:151-157]()
*   **`temporal-elasticsearch-tool`**: Manages indices for visibility data. [Makefile:6]()

### Debugging and DLQ
*   **`tdbg`**: The primary operational tool for debugging and managing the Dead Letter Queue (DLQ). [Makefile:6](). It allows developers to inspect internal protobuf state and manage replication tasks.
*   **CLI Interactions**: The Temporal CLI provides the standard operator interface for namespace and workflow management. [README.md:53-57]()

**Operational Tooling Association:**
```mermaid
graph LR
    subgraph "Operations"
        M["Schema Migration"]
        D["DLQ Management"]
        I["Service Interaction"]
    end
    subgraph "Code Entities"
        T1["temporal-sql-tool"]
        T2["temporal-cassandra-tool"]
        T3["tdbg"]
        WH["WorkflowHandler"]
        API["WorkflowServiceServer"]
    end
    M --> T1
    M --> T2
    D --> T3
    I --> WH
    WH -- "implements" --> API
```
Sources: [Makefile:6](), [CONTRIBUTING.md:151-159](), [go.mod:69]()

For details, see [Operational Tools](#9.4).

---

