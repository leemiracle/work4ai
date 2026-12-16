<!-- source: DeepWiki mcp.deepwiki.com · repo dolthub/dolt · page 8 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/markdown-templates/dep-bump.md](.github/markdown-templates/dep-bump.md)
- [.github/workflows/bump-dependency.yaml](.github/workflows/bump-dependency.yaml)
- [.github/workflows/cd-create-release-notes.yaml](.github/workflows/cd-create-release-notes.yaml)
- [.github/workflows/cd-push-docker-image.yaml](.github/workflows/cd-push-docker-image.yaml)
- [.github/workflows/cd-release.yaml](.github/workflows/cd-release.yaml)
- [.github/workflows/ci-bats-macos.yaml](.github/workflows/ci-bats-macos.yaml)
- [.github/workflows/ci-bats-unix-remote.yaml](.github/workflows/ci-bats-unix-remote.yaml)
- [.github/workflows/ci-bats-unix.yaml](.github/workflows/ci-bats-unix.yaml)
- [.github/workflows/ci-bats-windows.yaml](.github/workflows/ci-bats-windows.yaml)
- [.github/workflows/ci-binlog-tests.yaml](.github/workflows/ci-binlog-tests.yaml)
- [.github/workflows/ci-check-repo.yaml](.github/workflows/ci-check-repo.yaml)
- [.github/workflows/ci-compatibility-tests.yaml](.github/workflows/ci-compatibility-tests.yaml)
- [.github/workflows/ci-go-race-tests.yaml](.github/workflows/ci-go-race-tests.yaml)
- [.github/workflows/ci-go-tests.yaml](.github/workflows/ci-go-tests.yaml)
- [.github/workflows/ci-sql-server-integration-tests.yaml](.github/workflows/ci-sql-server-integration-tests.yaml)
- [.github/workflows/import-perf.yaml](.github/workflows/import-perf.yaml)
- [.github/workflows/merge-perf.yaml](.github/workflows/merge-perf.yaml)
- [.github/workflows/sysbench-perf.yaml](.github/workflows/sysbench-perf.yaml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/serverDockerfile](docker/serverDockerfile)
- [docker/serverREADME.md](docker/serverREADME.md)
- [go/libraries/doltcore/sqle/dtablefunctions/dolt_test_run.go](go/libraries/doltcore/sqle/dtablefunctions/dolt_test_run.go)
- [go/libraries/doltcore/sqle/dtables/tests_table.go](go/libraries/doltcore/sqle/dtables/tests_table.go)
- [go/libraries/doltcore/sqle/enginetest/dolt_queries_test_table.go](go/libraries/doltcore/sqle/enginetest/dolt_queries_test_table.go)
- [go/utils/prepr/prepr.sh](go/utils/prepr/prepr.sh)
- [integration-tests/bats/docker-entrypoint.bats](integration-tests/bats/docker-entrypoint.bats)
- [integration-tests/bats/dolt-test-run.bats](integration-tests/bats/dolt-test-run.bats)
- [integration-tests/bats/query-diff.bats](integration-tests/bats/query-diff.bats)
- [integration-tests/bats/sql-export.bats](integration-tests/bats/sql-export.bats)

</details>



This document provides an overview of Dolt's development workflows, testing infrastructure, and build processes. It covers how to set up a development environment, run tests, and understand the testing architecture that ensures Dolt's correctness as both a version-controlled database and a MySQL-compatible SQL engine.

For detailed information about specific testing frameworks and tools, see:
- Testing infrastructure and test harness details: [Testing Infrastructure](#8.1)
- Build system, dependencies, and CI/CD pipeline: [Build and CI/CD](#8.2)

## Development Environment Setup

Dolt is written in Go and requires Go 1.23 or later. The project uses Go modules for dependency management, with all dependencies declared in [go/go.mod:1-211]() and their cryptographic hashes in [go/go.sum:1-915]().

**Key Dependencies:**
- `github.com/dolthub/go-mysql-server` - The SQL engine that Dolt integrates with.
- `github.com/dolthub/vitess` - MySQL protocol and parsing libraries.
- Cloud storage SDKs for AWS S3, GCS, and Azure Blob Storage.
- Prometheus client for metrics.
- Various testing and development tools.

**Directory Structure for Testing:**
```
go/
├── cmd/dolt/                          # CLI entry points
├── libraries/doltcore/sqle/enginetest/ # GMS enginetest integration
└── libraries/doltcore/sqle/           # SQL engine implementation

integration-tests/
└── bats/                              # Shell-based integration tests
    ├── *.bats                         # Test suites
    └── helper/                        # Test utilities
```

Sources: [go/go.mod:1-211](), [go/go.sum:1-100]()

## Testing Architecture

Dolt employs a multi-layered testing strategy that validates both its version control functionality and SQL engine compatibility:

**Test Layer Association**
```mermaid
graph TB
    subgraph "Test Layers"
        UnitTests["Unit Tests<br/>(go test)"]
        EngineTests["Enginetest Suite<br/>(GMS Canonical Tests)"]
        IntegrationTests["Integration Tests<br/>(BATS)"]
    end
    
    subgraph "Test Targets"
        DoltCore["Dolt Core<br/>doltcore/*"]
        SQLEngine["SQL Engine<br/>sqle/*"]
        CLI["CLI Commands<br/>cmd/dolt/*"]
        Server["SQL Server<br/>sqlserver"]
    end
    
    subgraph "Test Infrastructure"
        DoltHarness["DoltHarness<br/>dolt_harness.go"]
        GMSEnginetest["go-mysql-server/enginetest"]
        BATSHelpers["BATS Helpers<br/>helper/*.bash"]
    end
    
    UnitTests --> DoltCore
    UnitTests --> SQLEngine
    
    EngineTests --> DoltHarness
    DoltHarness --> GMSEnginetest
    DoltHarness --> SQLEngine
    DoltHarness --> DoltCore
    
    IntegrationTests --> BATSHelpers
    BATSHelpers --> CLI
    BATSHelpers --> Server
```

Sources: [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:1-100](), [integration-tests/bats/sql.bats:1-50]()

### Unit Tests

Standard Go unit tests scattered throughout the codebase test individual packages and functions. These tests are run with `go test ./...` and follow Go testing conventions. CI workflows like [.github/workflows/ci-go-tests.yaml:31-67]() automate this across Linux, macOS, and Windows, including race detection [.github/workflows/ci-go-tests.yaml:52-58]().

### Enginetest Integration

The most critical testing component is the integration with the `go-mysql-server` (GMS) `enginetest` framework. This validates that Dolt behaves identically to MySQL for a comprehensive suite of SQL queries.

**Enginetest Flow**
```mermaid
graph LR
    subgraph "GMS Enginetest Flow"
        TestCase["Test Case<br/>(queries.QueryTest)"]
        Harness["sql.Harness<br/>Interface"]
        DoltHarness["DoltHarness<br/>Implementation"]
    end
    
    subgraph "Dolt Components"
        Engine["gms.Engine"]
        Provider["DoltDatabaseProvider"]
        Database["Database"]
        Session["DoltSession"]
    end
    
    TestCase --> Harness
    Harness --> DoltHarness
    
    DoltHarness --> |"NewEngine"| Engine
    DoltHarness --> |"NewDatabases"| Provider
    DoltHarness --> |"NewContext"| Session
    
    Engine --> Provider
    Provider --> Database
    Session --> Database
```

Sources: [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:49-98](), [go/libraries/doltcore/sqle/enginetest/dolt_harness.go:49-115]()

### BATS Integration Tests

BATS (Bash Automated Testing System) tests validate end-to-end workflows from the CLI and SQL server perspectives. These tests are executed in Unix environments [.github/workflows/ci-bats-unix.yaml:117-134]() and Windows environments [.github/workflows/ci-bats-windows.yaml:135-137]().

**Key Test Suites:**
- [integration-tests/bats/sql.bats:1-100]() - Core SQL functionality via `dolt sql` command.
- [integration-tests/bats/sql-server.bats:1-100]() - SQL server mode and multi-client scenarios.
- [integration-tests/bats/docker-entrypoint.bats:97-104]() - Validates the Docker image and `docker-entrypoint.sh` logic.

Sources: [integration-tests/bats/sql.bats:4-36](), [integration-tests/bats/docker-entrypoint.bats:34-46]()

## Running Tests

### Running Enginetest Suite

The enginetest suite runs through standard Go testing:

```bash
# Run all enginetest suites
cd go/libraries/doltcore/sqle/enginetest
go test -v

# Run a specific test suite
go test -run TestQueries -v
```

**Key Test Functions:**
- `newDoltHarness(t)` - Creates a fresh test harness for each test [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:50]().
- `TestQueries(t)` - Entry point for the canonical query test suite [go/libraries/doltcore/sqle/enginetest/dolt_engine_test.go:49-53]().

### Running BATS Integration Tests

BATS tests are run from the `integration-tests/bats` directory:

```bash
# Run all BATS tests
cd integration-tests/bats
bats .
```

**Helper Functions:**
- `setup_common()` - Initializes test environment [integration-tests/bats/sql.bats:4]().
- `run_container()` - Helper in `docker-entrypoint.bats` to spin up a Dolt container and wait for readiness [integration-tests/bats/docker-entrypoint.bats:34-46]().

## Continuous Integration and Docker

Dolt uses GitHub Actions for its CI/CD pipeline, covering everything from code formatting to performance benchmarking.

### CI Workflows
- **Formatting and Generation**: [.github/workflows/ci-check-repo.yaml:25-50]() verifies code formatting, `go vet`, and repository standards. Protobuf/Flatbuffers generation is verified in [.github/workflows/ci-check-repo.yaml:50-61]().
- **Cross-Platform Tests**: Tests are run on Linux, macOS, and Windows [.github/workflows/ci-go-tests.yaml:25]().
- **Integration Tests**: Comprehensive BATS tests run on Unix [.github/workflows/ci-bats-unix.yaml:1-134]() and Windows [.github/workflows/ci-bats-windows.yaml:1-142]().
- **SQL Server Integration Tests**: Dedicated workflow for `go-sql-server-driver` integration tests [.github/workflows/ci-sql-server-integration-tests.yaml:31-33]().
- **Performance Benchmarking**: Dedicated workflows for merge performance [.github/workflows/merge-perf.yaml:49-90]() and release profiling [.github/workflows/cd-release.yaml:30-47]().
- **Dependency Management**: Automated dependency bumping via [.github/workflows/bump-dependency.yaml:1-150]().

### Docker Deployment
Dolt provides a Docker implementation for running as a SQL server.
- **Dockerfile**: [docker/serverDockerfile:1-85]() defines a multi-stage build that can either download a released binary or build from source.
- **Entrypoint**: [docker/docker-entrypoint.sh:1-121]() manages initial database setup, environment variable parsing (e.g., `DOLT_ROOT_PASSWORD`), and execution of initialization scripts.

For more details on the build process and CI/CD, see [Build and CI/CD](#8.2).

Sources: [.github/workflows/ci-check-repo.yaml:1-61](), [docker/serverDockerfile:1-85](), [docker/docker-entrypoint.sh:1-121](), [.github/workflows/ci-sql-server-integration-tests.yaml:1-33](), [.github/workflows/merge-perf.yaml:1-92](), [.github/workflows/cd-release.yaml:30-47](), [.github/workflows/bump-dependency.yaml:1-150]()

---

