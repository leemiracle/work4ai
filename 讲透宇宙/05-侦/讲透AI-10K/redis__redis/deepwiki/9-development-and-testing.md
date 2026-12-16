<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 9 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile.noble](docker/Dockerfile.noble)
- [modules/MODULES.md](modules/MODULES.md)
- [modules/Makefile](modules/Makefile)
- [modules/README.md](modules/README.md)
- [modules/common.mk](modules/common.mk)
- [modules/docker-install-bundled-module-deps.sh](modules/docker-install-bundled-module-deps.sh)
- [scripts/build.sh](scripts/build.sh)
- [scripts/deploy.sh](scripts/deploy.sh)
- [scripts/run.sh](scripts/run.sh)
- [scripts/test.sh](scripts/test.sh)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [tests/assets/default.conf](tests/assets/default.conf)
- [tests/instances.tcl](tests/instances.tcl)
- [tests/integration/rdb.tcl](tests/integration/rdb.tcl)
- [tests/integration/replication.tcl](tests/integration/replication.tcl)
- [tests/sentinel/run.tcl](tests/sentinel/run.tcl)
- [tests/support/server.tcl](tests/support/server.tcl)
- [tests/support/test.tcl](tests/support/test.tcl)
- [tests/support/util.tcl](tests/support/util.tcl)
- [tests/test_helper.tcl](tests/test_helper.tcl)

</details>



This page provides an orientation to the Redis build system, testing infrastructure, and internal utility libraries. It covers how Redis is compiled, how its test suite is structured and executed, and what general-purpose utilities are available to the rest of the codebase.

For details on specific subsystems, see the child pages:
- [Build System and Dependencies](#9.1) — Explain the Makefile hierarchy, deps/ (lua, hiredis, jemalloc, croaring, fpconv, hdr_histogram, tre, xxhash), compilation flags, feature detection in config.h, modules/ build system, scripts/ helpers, Docker, CI workflows, and release tooling.
- [Testing Framework](#9.2) — Document the Tcl-based test framework, `tests/test_helper.tcl` client-server model, test organization, module test harness, and integration/unit test patterns.
- [Utility Functions](#9.3) — Explain `util.c` helpers, latency monitoring (`latency.c`, `sparkline.c`), slow log, hotkeys tracking (`CHK`/`CuckooHeavyKeeper`), `INFO`/keysizes introspection, `logreqres`, `memtest`/`LZF`, localtime, and the `LOLWUT` easter egg.

---

## Build System

Redis uses a multi-level `make` structure. The root `Makefile` delegates targets to `src/Makefile` and orchestrates bundled modules via `modules/manifest.mk` [Makefile:1-26](). Build execution is largely delegated to shell helper scripts under `scripts/` (such as `scripts/build.sh`, `scripts/deploy.sh`, and `scripts/run.sh`) to maintain clean separation between makefile orchestration and build logic [Makefile:113-147]().

Bundled dependencies in `deps/` (including `lua`, `hiredis`, `jemalloc`, and `hdr_histogram`) are compiled statically or linked directly to ensure reproducibility and optimal performance across different host environments.

For complete details on compilation flags, configuration header detection, and module packaging, see [Build System and Dependencies](#9.1).

Title: Redis Build Orchestration
```mermaid
graph TD
    subgraph "Make Entry Points (Makefile)"
        RootMake["Makefile"]
        SrcMake["src/Makefile"]
        ModMake["modules/manifest.mk"]
    end

    subgraph "Build Scripts (scripts/)"
        BuildSh["scripts/build.sh"]
        DeploySh["scripts/deploy.sh"]
        RunSh["scripts/run.sh"]
    end

    subgraph "Target Binaries"
        RedisServer["redis-server"]
        RedisCLI["redis-cli"]
        ModuleSO["module.so"]
    end

    RootMake -->|"make build"| BuildSh
    BuildSh -->|"compiles core"| SrcMake
    BuildSh -->|"compiles modules"| ModMake
    SrcMake --> RedisServer
    SrcMake --> RedisCLI
    ModMake --> ModuleSO

    RootMake -->|"make deploy"| DeploySh
    DeploySh --> RedisServer
    DeploySh --> ModuleSO

    RootMake -->|"make run"| RunSh
    RunSh --> RedisServer
```
Sources: [Makefile:1-148](), [modules/Makefile:1-95](), [scripts/build.sh:1-108]()

---

## Testing Framework

Redis features an extensive integration test suite written in Tcl. The infrastructure coordinates multiple background `redis-server` instances and executes test scripts in parallel using a client-server worker model defined in `tests/test_helper.tcl` [tests/test_helper.tcl:95-113]().

- **Orchestration**: `tests/test_helper.tcl` discovers test files across `tests/unit/`, `tests/integration/`, and `tests/cluster/` [tests/test_helper.tcl:30-44]().
- **Server Lifecycle**: `tests/support/server.tcl` implements `start_server` and `kill_server` to manage isolated server instances per test block [tests/support/server.tcl:59-153]().
- **Assertions**: `tests/support/test.tcl` provides validation primitives like `assert_equal`, `assert_match`, and `wait_for_condition` [tests/support/test.tcl:13-146]().

For details on test harnesses, module testing, and debugging flaky tests, see [Testing Framework](#9.2).

Title: Test Framework Interaction
```mermaid
sequenceDiagram
    participant Helper as "tests/test_helper.tcl"
    participant SrvSupport as "tests/support/server.tcl"
    participant RS as "redis-server"
    participant TestScript as "tests/integration/replication.tcl"

    Helper->>SrvSupport: "start_server"
    SrvSupport->>RS: "exec redis-server config.conf"
    SrvSupport->>RS: "ping_server_with_timeout"
    RS-->>SrvSupport: "PONG"
    Helper->>TestScript: "execute_test_file"
    TestScript->>RS: "SLAVEOF master_host master_port"
    TestScript->>RS: "wait_for_condition {status == up}"
    RS-->>TestScript: "OK"
    TestScript->>Helper: "send_data_packet done"
    Helper->>SrvSupport: "kill_server"
    SrvSupport->>RS: "kill -SIGTERM"
```
Sources: [tests/test_helper.tcl:1-124](), [tests/support/server.tcl:1-210](), [tests/support/test.tcl:1-150](), [tests/integration/replication.tcl:1-50]()

---

## Utility Functions

The Redis codebase incorporates a robust set of internal utility libraries and helper modules to support monitoring, memory tracking, and data processing:
- **String and Memory Helpers (`util.c`, `zmalloc.c`)**: Low-level safe string conversions, formatting, and jemalloc wrapper metrics.
- **Latency Monitoring (`latency.c`, `sparkline.c`)**: Tracks command execution latency spikes and renders terminal sparkline graphs.
- **Diagnostics**: Slow logs, hotkeys tracking (`CuckooHeavyKeeper`), and `INFO` keyspace introspection.

For details on these diagnostic and utility systems, see [Utility Functions](#9.3).

Sources: [tests/support/util.tcl:1-100]()

---

