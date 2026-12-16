<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 8 Client Tools · fetched 2026-11-19 -->

# Client Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TLS.md](TLS.md)
- [src/Makefile](src/Makefile)
- [src/cli_common.c](src/cli_common.c)
- [src/cli_common.h](src/cli_common.h)
- [src/redis-benchmark.c](src/redis-benchmark.c)
- [src/redis-cli.c](src/redis-cli.c)
- [tests/integration/redis-benchmark.tcl](tests/integration/redis-benchmark.tcl)
- [tests/integration/redis-cli.tcl](tests/integration/redis-cli.tcl)
- [tests/unit/cluster/tls-peer-impersonation.tcl](tests/unit/cluster/tls-peer-impersonation.tcl)
- [tests/unit/tls.tcl](tests/unit/tls.tcl)
- [utils/gen-test-certs.sh](utils/gen-test-certs.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of the command-line client tools shipped with Redis. Redis includes two primary C-based utilities for interacting with servers, managing clusters, and running performance benchmarks:

*   **`redis-cli`** — The standard command-line interface supporting interactive REPL sessions, batch execution, piping, and cluster management [`src/redis-cli.c:1-79`]().
*   **`redis-benchmark`** — A multi-threaded performance testing and load generation utility [`src/redis-benchmark.c:1-9`]().

Detailed technical documentation is structured into the following child pages:
*   For details on interactive modes, connection handling, dependencies like `linenoise` and `hiredis`, and latency tracking via `hdr_histogram`, see [Redis CLI and Benchmark Tools](#8.1).
*   For details on cluster creation, resharding, slot migration, and management utilities, see [Cluster Management Tools](#8.2).

Sources: `[src/redis-cli.c:1-79]()`, `[src/redis-benchmark.c:1-9]()`

## Tool Overview and Build Architecture

Redis client tools are compiled as part of the standard build workflow defined in `src/Makefile` [`src/Makefile:1-152`](). They rely heavily on bundled dependencies such as `hiredis`, `linenoise`, and `hdr_histogram` [`src/Makefile:40`]().

| Tool / Subcommand | Source File | Core Role | Key Dependencies & Subsystems |
| :--- | :--- | :--- | :--- |
| `redis-cli` | `[src/redis-cli.c]()` | Interactive REPL and scripting | `hiredis`, `linenoise`, `cli_common.c` [`[src/redis-cli.c:30-48]()`] |
| `redis-cli --cluster` | `[src/redis-cli.c]()` | Cluster administration & migration | `clusterManagerCommand`, Redis Cluster bus protocol [`[src/redis-cli.c:176-194]()`] |
| `redis-benchmark` | `[src/redis-benchmark.c]()` | Load testing and latency profiling | `aeEventLoop`, `hdr_histogram`, `pthread` [`[src/redis-benchmark.c:23-41]()`] |

Sources: `[src/redis-cli.c:30-48]()`, `[src/redis-benchmark.c:23-41]()`, `[src/Makefile:1-152]()`

## Client Tools Architecture

The following diagram bridges natural language descriptions of the client tool suite to specific code entities and source files within the codebase.

Title: Client Tools Code Entity Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["Interactive CLI"]
        BENCH["Benchmark Utility"]
        COMMON["Shared Utilities"]
    end

    subgraph "CodeEntitySpace"
        RCLI["redis-cli.c\n(redis-cli)"]
        RBENCH["redis-benchmark.c\n(redis-benchmark)"]
        CLI_COMMON["cli_common.c / cli_common.h\n(cliConnInfo, cliSSLconfig)"]
        HIREDIS["hiredis\n(redisContext, redisCommand)"]
        LINENOISE["linenoise.h\n(linenoise)"]
        HDRHIST["hdr_histogram.h\n(hdr_histogram)"]
    end

    CLI --> RCLI
    BENCH --> RBENCH
    RCLI --> CLI_COMMON
    RBENCH --> CLI_COMMON
    CLI_COMMON --> HIREDIS
    RCLI --> LINENOISE
    RCLI --> HDRHIST
    RBENCH --> HDRHIST
```

Sources: `[src/redis-cli.c:30-48]()`, `[src/redis-benchmark.c:23-41]()`, `[src/cli_common.h:1-104]()`

## Shared Infrastructure (`cli_common`)

Both `redis-cli` and `redis-benchmark` delegate connection setup, URI parsing, and TLS configuration to the common library implemented in `src/cli_common.c` and `src/cli_common.h` [`[src/cli_common.h:1-104]()`].

Title: CLI Common Data Structures and Functions

```mermaid
graph LR
    subgraph "DataStructures"
        INFO["cliConnInfo\n(hostip, hostport, input_dbnum, auth, user)"]
        SSL["cliSSLconfig\n(sni, cacert, cert, key, expected_peer_name)"]
    end

    subgraph "CodeFunctions"
        PARSE["parseRedisUri()\n(src/cli_common.h)"]
        SECURE["cliSecureConnection()\n(src/cli_common.c)"]
        WRITE["cliWriteConn()\n(src/cli_common.c)"]
    end

    PARSE -->|"Populates"| INFO
    SSL -->|"Configures"| SECURE
    INFO -->|"Supplies target"| WRITE
```

Key features provided by `cli_common`:
*   **URI Parsing**: `parseRedisUri()` parses standard connection strings into `cliConnInfo` structs [`[src/cli_common.h:93()`]].
*   **TLS Transport**: `cliSecureConnection()` configures OpenSSL contexts (`SSL_CTX`), client certificates, and peer verification parameters [`[src/cli_common.c:132-171()`]].

For complete details on child tool mechanics, see [Redis CLI and Benchmark Tools](#8.1).

Sources: `[src/cli_common.h:36-74]()`, `[src/cli_common.c:132-171]()`

## Summary of Child Pages

*   **Redis CLI and Benchmark Tools (#8.1)**: Covers `redis-cli` interactive REPL loop, line editing via `linenoise`, pipe/slave modes, `redis-benchmark` multi-threading model, and HdrHistogram latency tracking.
*   **Cluster Management Tools (#8.2)**: Covers `redis-cli --cluster` commands (create, check, fix, rebalance, reshard), atomic slot migration (ASM), and cluster setup helpers.

Sources: `[src/redis-cli.c:1-79]()`, `[src/redis-benchmark.c:1-9]()`

---

