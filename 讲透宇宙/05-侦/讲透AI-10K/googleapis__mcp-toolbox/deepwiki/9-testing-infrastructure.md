<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 9 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.golangci.yaml](.golangci.yaml)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [tests/alloydbpg/alloydb_pg_integration_test.go](tests/alloydbpg/alloydb_pg_integration_test.go)
- [tests/bigtable/bigtable_integration_test.go](tests/bigtable/bigtable_integration_test.go)
- [tests/cloudsqlmssql/cloud_sql_mssql_integration_test.go](tests/cloudsqlmssql/cloud_sql_mssql_integration_test.go)
- [tests/cloudsqlmysql/cloud_sql_mysql_integration_test.go](tests/cloudsqlmysql/cloud_sql_mysql_integration_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_integration_test.go](tests/cloudsqlpg/cloud_sql_pg_integration_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)
- [tests/common.go](tests/common.go)
- [tests/mssql/mssql_integration_test.go](tests/mssql/mssql_integration_test.go)
- [tests/mysql/mysql_integration_test.go](tests/mysql/mysql_integration_test.go)
- [tests/postgres/postgres_integration_test.go](tests/postgres/postgres_integration_test.go)
- [tests/spanner/spanner_integration_test.go](tests/spanner/spanner_integration_test.go)
- [tests/sqlite/sqlite_integration_test.go](tests/sqlite/sqlite_integration_test.go)
- [tests/tool.go](tests/tool.go)

</details>



The MCP Toolbox employs a multi-tier testing strategy designed to ensure the reliability of database connectors and the Model Context Protocol (MCP) server implementation. This strategy spans from local unit tests to complex integration tests that interact with live cloud resources.

## Testing Strategy Overview

The codebase follows a three-tiered testing approach:

1.  **Unit Tests**: Located alongside implementation files (e.g., `internal/sources/postgres/postgres_test.go`). These test isolated logic such as parameter parsing, configuration validation, and source/tool internal functions.

2.  **Integration Tests**: Located in the `tests/` directory. These tests run the full `toolbox` binary, launch a real server, and invoke tools against actual database instances or emulators, simulating realistic usage scenarios. The integration test framework includes helpers like `StartCmd`, `RunToolInvokeTest`, and configuration generators to establish the test environment dynamically [tests/common.go:15-41](), [tests/tool.go:44-237]().

3.  **Continuous Integration (CI)**: Managed via GitHub Actions and Google Cloud Build, the CI system shards extensive tests by database family, runs on multiple platforms (Linux, macOS, Windows), and enforces coverage thresholds and linting to maintain high code quality [.ci/integration.cloudbuild.yaml:15-210]().

### Code Entity Mapping

This diagram aligns testing concepts with codebase entities to clarify the responsibilities and flow in the testing infrastructure.

```mermaid
graph TD
    subgraph "Test Execution Space"
        GA["GitHub Actions"]
        CB["Cloud Build"]
        COV["test_with_coverage.sh"]
    end

    subgraph "Integration Layer (tests/)"
        SC["StartCmd (tests/tool.go)"]
        TC["GetToolsConfig (tests/common.go)"]
        RT["RunToolInvokeTest (tests/tool.go)"]
        RMCP["RunMCPToolCallMethod (tests/tool.go)"]
    end

    subgraph "Target Entities"
        SRV["Server (internal/server)"]
        SRC["Sources (internal/sources)"]
        TL["Tools (internal/tools)"]
    end

    GA --> SC
    CB --> SC
    COV --> SC
    SC --> SRV
    TC --> SRV
    RT --> SRV
    RMCP --> SRV
    SRV --> SRC
    SRV --> TL
```
Sources: [tests/tool.go:44-237](), [tests/common.go:15-41](), [.ci/integration.cloudbuild.yaml:15-210]()

---

## Integration Test Framework

The integration test framework targets full-stack testing of the MCP Toolbox server and tools, offering shared infrastructure to manage test lifecycle, configuration, and interaction.

- **Test Lifecycle & Process Management**: The `StartCmd` helper launches the `toolbox` binary with a dynamically generated `tools.yaml` configuration and specified CLI arguments. This function returns running command info and a cleanup callback [tests/postgres/postgres_integration_test.go:159-163](), [tests/tool.go:230-280]().

- **Waiting & Synchronization**: Tests wait for server readiness by monitoring process stdout for the `"Server ready to serve"` log message using `testutils.WaitForString`, ensuring the server is fully bootstrapped before sending requests [tests/postgres/postgres_integration_test.go:165-171]().

- **Request Helpers**: The framework contains functions to invoke REST API endpoints (`RunToolInvokeTest`) and the MCP JSON-RPC protocol (`RunMCPToolCallMethod`), including helpers to test parameter handling, error conditions, and tool validation [tests/tool.go:231-370]().

- **Dynamic Test Configurations**: Configuration helpers create tool and source definitions dynamically to support various test cases and parameter scenarios, including template parameters, authenticated parameters, and secure fields. These are commonly generated in `GetToolsConfig` and augmented for SQL execution or semantic search tests [tests/common.go:39-189]().

- **Testing Server Internals**: Some tests spawn the server in a test context directly (e.g., `internal/server/server_test.go`) allowing control over TLS, logging, and telemetry instrumentation, which helps unit and integration tests interface with server initialization and lifecycle management [internal/server/server_test.go:117-223]().

For comprehensive details on shared test infrastructure functions and server lifecycle management, see the child page **[Integration Test Framework](#9.1)**.

---

## Database-Specific Integration Tests

Integration tests for each supported database product or service are organized into per-database suites under `tests/`. These tests require environment variables to configure connections to live cloud instances or local containerized databases.

Key characteristics:

- **Environment Variables**: Each database suite defines required environment variables (e.g., `POSTGRES_USER`, `MYSQL_PASS`, `ALLOYDB_POSTGRES_PROJECT`) to connect and authenticate to an instance [tests/postgres/postgres_integration_test.go:34-41](), [tests/mysql/mysql_integration_test.go:33-39](), [tests/alloydbpg/alloydb_pg_integration_test.go:35-43]().

- **Containerized & Cloud Backends**: Where feasible, Docker containers or testcontainers integration is used for ephemeral test databases (e.g., Postgres, MySQL). For cloud services such as Spanner, BigQuery, or AlloyDB, tests connect to dedicated Google Cloud projects configured for CI [tests/postgres/postgres_integration_test.go:84-104]().

- **Data Seeding & Cleanup**: Tests create unique schema or table names using UUIDs to avoid collisions, insert test data, and teardown with cleanup functions registered to `t.Cleanup()` ensuring isolation and repeatability [tests/postgres/postgres_integration_test.go:120-145](), [tests/alloydbpg/alloydb_pg_integration_test.go:133-160]().

- **Extensive Coverage**: Suites cover SQL dialect-specific tests, prebuilt tool config tests, semantic vector search, authenticated parameter handling, template parameters, and error cases. Many suites invoke shared integration test helpers to reduce duplication.

| Database Family         | Implementation Path               | Env Var Prefix / Required Variables                        |
|------------------------|---------------------------------|------------------------------------------------------------|
| PostgreSQL             | `tests/postgres/`                | `POSTGRES_USER`, `POSTGRES_PASS`, `POSTGRES_DATABASE`      |
| MySQL                  | `tests/mysql/`                   | `MYSQL_USER`, `MYSQL_PASS`, `MYSQL_DATABASE`                |
| AlloyDB Postgres       | `tests/alloydbpg/`               | `ALLOYDB_POSTGRES_PROJECT`, `ALLOYDB_POSTGRES_CLUSTER` etc.|
| Cloud SQL (Postgres)   | `tests/cloudsqlpg/`              | `CLOUD_SQL_POSTGRES_PROJECT`, `CLOUD_SQL_POSTGRES_INSTANCE` |
| Spanner                | `tests/spanner/`                 | `SPANNER_PROJECT`, `SPANNER_INSTANCE`                       |
| Bigtable               | `tests/bigtable/`                | `BIGTABLE_INSTANCE`                                         |
| MSSQL                  | `tests/mssql/`                   | `MSSQL_USER`, `MSSQL_PASS`                                  |
| SQLite                 | `tests/sqlite/`                  | `SQLITE_DATABASE`                                           |

This table summarizes main database integration test locations and critical environment variables for setup.

```mermaid
sequenceDiagram
    participant T as Go Test (tests/*_integration_test.go)
    participant DB as Target Database Instance
    participant TB as Toolbox Server Process
    
    T->>DB: Create unique test schema and tables (UUID-suffixed)
    T->>DB: Insert seed data for tests
    T->>T: Generate tools.yaml with test configurations
    T->>TB: StartCmd (launch Toolbox server with config)
    TB->>DB: Execute tool (SQL or API call)
    DB-->>TB: Return query results
    TB-->>T: Return JSON or MCP protocol responses
    T->>T: Assert responses match expectations
    T->>DB: Cleanup test tables (via t.Cleanup)
```
Sources: [tests/postgres/postgres_integration_test.go:105-145](), [tests/alloydbpg/alloydb_pg_integration_test.go:121-175](), [tests/mysql/mysql_integration_test.go:35-90]()

For a detailed breakdown of environment variables, test data seeding, and invocation patterns by database, refer to the child page **[Database-Specific Integration Tests](#9.2)**.

---

## CI/CD and Quality Gates

The MCP Toolbox employs automated workflows in GitHub Actions and Google Cloud Build to maintain code quality and ensure tests cover the codebase thoroughly.

- **Sharded Testing**: Due to the wide range of database integrations and the complexity of cloud setup, tests are sharded by database families and run in parallel on Cloud Build. This reduces cycle time and isolates failures to relevant shards [.ci/integration.cloudbuild.yaml:15-210]().

- **Coverage Enforcement**: The `.ci/test_with_coverage.sh` script manages the compilation and invocation of tests with coverage instrumentation and race detection. It enforces coverage thresholds to prevent regressions and tracks coverage across internal packages [.ci/test_with_coverage.sh:1-40]().

- **Multi-Platform Runs**: GitHub Actions workflows also run tests on macOS and Windows, supplementing Linux runs in Cloud Build, ensuring cross-platform compatibility.

- **Change Detection for Efficient Runs**: The CI system detects file changes to run only relevant shards when possible, optimizing resource use and speed [.ci/integration.cloudbuild.yaml:16-35]().

**CI Workflow Highlights**
```mermaid
flowchart LR
    subgraph "Pull Request Trigger"
        LINT["Run golangci-lint"]
        TEST["Run Unit & Integration Tests"]
        SHARD["Trigger DB-backed Test Shards"]
    end

    subgraph "Quality Gates"
        COVERAGE["Run Coverage Script (test_with_coverage.sh)"]
        PASS["Pass Quality Gate?"]
    end

    LINT --> PASS
    TEST --> COVERAGE
    SHARD --> PASS
    COVERAGE --> PASS

    PASS -- "Yes" --> MERGE["Ready for Merge"]
    PASS -- "No" --> FAIL["Block PR"]
```
Sources: [.ci/integration.cloudbuild.yaml:15-210](), [.ci/test_with_coverage.sh:1-40]()

---

## Related Documentation

- [Integration Test Framework](#9.1) — Detailed discussion of shared helpers, test lifecycle management, and request invocation utilities.
- [Database-Specific Integration Tests](#9.2) — Per-database environment setup and integration suite details.
- [Continuous Integration Workflows](#10.1) — CI/CD pipeline orchestration of testing and linting steps.

---

This overview outlines the robust and comprehensive approach to testing in the MCP Toolbox repository, ensuring confidence in code functionality and stability across many source and tool integrations.

Sources:  
[tests/tool.go:15-237](), [tests/common.go:15-189](), [tests/postgres/postgres_integration_test.go:34-186](), [tests/alloydbpg/alloydb_pg_integration_test.go:15-175](), [.ci/integration.cloudbuild.yaml:1-210](), [.ci/test_with_coverage.sh:1-40](), [internal/server/server_test.go:67-223]()

---

