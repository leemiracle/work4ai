<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · extra page Native Locks Module & Vendored Postgres Driver · fetched 2026-11-19 -->

# Native Locks Module & Vendored Postgres Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOL_CATALOG.md](docs/TOOL_CATALOG.md)
- [patches/postgres@3.4.9.patch](patches/postgres@3.4.9.patch)
- [src/cli/cli-error.ts](src/cli/cli-error.ts)
- [src/cli/command-table.ts](src/cli/command-table.ts)
- [src/commands/thin-client-routing.ts](src/commands/thin-client-routing.ts)
- [src/core/operation-manifest.generated.ts](src/core/operation-manifest.generated.ts)
- [src/core/operations-descriptions.ts](src/core/operations-descriptions.ts)
- [src/core/ops/get-page-projection.ts](src/core/ops/get-page-projection.ts)
- [src/core/ops/pages.ts](src/core/ops/pages.ts)
- [src/core/pglite-lock.ts](src/core/pglite-lock.ts)
- [test/cli-dispatch-phase.test.ts](test/cli-dispatch-phase.test.ts)
- [test/cli-thin-client-refusal-matrix.test.ts](test/cli-thin-client-refusal-matrix.test.ts)
- [test/fixtures/goldens/cli/dispatch-phase.json](test/fixtures/goldens/cli/dispatch-phase.json)
- [test/fixtures/goldens/cli/help-and-errors.json](test/fixtures/goldens/cli/help-and-errors.json)
- [test/fixtures/goldens/cli/literal-imports.json](test/fixtures/goldens/cli/literal-imports.json)
- [test/fixtures/goldens/cli/membership-sets.json](test/fixtures/goldens/cli/membership-sets.json)
- [test/fixtures/goldens/cli/thin-client-cases.json](test/fixtures/goldens/cli/thin-client-cases.json)
- [test/fixtures/goldens/cli/thin-client-routing.json](test/fixtures/goldens/cli/thin-client-routing.json)
- [test/fixtures/goldens/cli/tools-json.json](test/fixtures/goldens/cli/tools-json.json)
- [test/list-pages-truncation.test.ts](test/list-pages-truncation.test.ts)
- [test/pglite-init-classifier.test.ts](test/pglite-init-classifier.test.ts)
- [test/pglite-lock.test.ts](test/pglite-lock.test.ts)
- [test/recall-budget-policy-thin-cli.test.ts](test/recall-budget-policy-thin-cli.test.ts)
- [test/thin-client-routing.test.ts](test/thin-client-routing.test.ts)
- [vendor/README.md](vendor/README.md)
- [vendor/postgres/cf/src/connection.js](vendor/postgres/cf/src/connection.js)
- [vendor/postgres/cf/src/index.js](vendor/postgres/cf/src/index.js)
- [vendor/postgres/cjs/src/connection.js](vendor/postgres/cjs/src/connection.js)
- [vendor/postgres/cjs/src/index.js](vendor/postgres/cjs/src/index.js)
- [vendor/postgres/src/connection.js](vendor/postgres/src/connection.js)
- [vendor/postgres/src/index.js](vendor/postgres/src/index.js)
- [vendor/postgres/types/index.d.ts](vendor/postgres/types/index.d.ts)

</details>



This page details the implementation of GBrain's native N-API C locks module (`native/locks/locks.c`) used for cross-process PGLite concurrency control, and the deeply customized vendored `postgres.js` driver located in `vendor/` along with its patch set (`patches/postgres@3.4.9.patch`) and update workflow.

---

## 1. Native Locks N-API C Module & Cross-Process IPC

GBrain uses PGLite for embedded operations, which requires robust cross-process file-system locking to prevent concurrent write collisions on shared SQLite/Postgres data directories. To achieve zero-dependency, high-performance file locking across Node.js/Bun runtimes on Windows, macOS, and Linux, GBrain implements a custom native N-API module in C.

The core C source file resides at `native/locks/locks.c`, accompanied by platform-specific IPC header logic and ABI verification scripts (`native/locks/abi-check.c`).

### Key Implementation Concepts
* **N-API Wrapper**: Exposes low-level operating system locking primitives (e.g., `fcntl` on POSIX, `LockFileEx` on Windows) directly to the JavaScript/TypeScript runtime via Node-API bindings. The `tryAcquireNativeLock` function in `src/core/pglite-lock.ts` is the entry point for acquiring these locks [src/core/pglite-lock.ts:9]().
* **ABI Compatibility**: Verified during test pipelines using `native/locks/abi-check.c` on macOS and Linux to ensure dynamic library loading stability across minor engine updates [.github/workflows/native-locks.yml:98-100]().
* **Target Platforms**: Built via a pinned Zig compiler toolchain across `linux-x64-glibc`, `linux-arm64-glibc`, `darwin-arm64`, `darwin-x64`, `win32-x64`, and `win32-arm64` [.github/workflows/native-locks.yml:64-70]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JS Runtime Lock Request"] --> B["N-API Native Bridge"]
        B --> C["OS-Specific File Locking"]
    end

    subgraph "Code Entity Space"
        JS["src/core/pglite-lock.ts::tryAcquireNativeLock"] --> CAPI["native/locks/locks.c"]
        CAPI --> POSIX["fcntl / flock"]
        CAPI --> WIN["LockFileEx"]
    end

    A --> JS
    B --> CAPI
    C --> POSIX
    C --> WIN

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `.github/workflows/native-locks.yml`, `src/core/pglite-lock.ts`

---

## 2. Vendored Postgres Driver Architecture & Patches

GBrain vendors the exact published `postgres@3.4.9` package from `https://github.com/porsager/postgres` inside `vendor/postgres/` [vendor/README.md:1-4](). It avoids standard package-manager resolution issues by bundling the source code directly, mapped via package-private imports like `#postgres` [vendor/README.md:16-17]().

### Motivation for Vendoring & Patching
Stock upstream `postgres.js` lacks several reliability guarantees required by GBrain's concurrent durable writers, transaction-mode poolers (such as Supabase PgBouncer on port 6543), and cancellation fences. GBrain applies a comprehensive patch set (`patches/postgres@3.4.9.patch`) that introduces the following core capabilities:

1.  **Abort-Aware Reservation & Discard Capability**:
    Upstream owners do not implement the `discard()` capability needed by GBrain's cancellation fence [vendor/README.md:11-13](). The patch terminates—rather than blindly reusing—pooled connections whose last `ReadyForQuery` status is not idle, reporting discards via `onpoisoned(status)` [vendor/README.md:31-35]().
2.  **CancelRequest Settlement (`cancelAndDiscard`)**:
    Reserved and transaction owners expose `cancelAndDiscard({ timeout })` [vendor/README.md:39-40]() to send a `CancelRequest` before issuing a `Terminate` socket close, preventing unconfirmed server stops during heavy query timeouts.
3.  **Pipelined Build Failure Recovery**:
    When a query fails to build (`UNDEFINED_VALUE`, `MAX_PARAMETERS_EXCEEDED`), stock drivers desynchronize the connection pipeline. The patch injects an `Unbuildable` query placeholder [patches/postgres@3.4.9.patch:9,135]() so that only the culprit query rejects, preserving downstream pipeline alignment [vendor/README.md:49-59](). The `Connection` function in `vendor/postgres/cjs/src/connection.js` handles this logic [patches/postgres@3.4.9.patch:116-138]().
4.  **In-Flight Watchdogs (`inflight_timeout`)**:
    Bounds how long a head statement may wait with no data coming back from the server, preventing dead sockets from hanging queue worker leases [vendor/README.md:60-67](). This is managed by `inflightTimer` within the `Connection` object [patches/postgres@3.4.9.patch:34,70]().
5.  **Shared Parameter Types Cache (`shared_types`)**:
    Allows connection pools to share described statement parameter OIDs across connections, avoiding redundant round-trips under `prepare: false` configurations [vendor/README.4md:71-84]().
6.  **Transaction Pipelining**:
    A pool configured not to pipeline (`max_pipeline: 0`) can still pipeline up to `transaction_pipeline` statements on a connection held by its owner (`sql.begin`, `sql.reserve`) if all in-flight statements remain within a transaction boundary [vendor/README.md:93-104](). The `pipelineLimit` function determines the effective pipeline limit [patches/postgres@3.4.9.patch:156-160]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["Query Execution"] --> P["Postgres Pool"]
        P --> C["Connection Socket"]
        C --> W["In-Flight Watchdog & Discard"]
    end

    subgraph "Code Entity Space"
        Q_EXEC["Connection.prototype.execute"] --> V_CONN["vendor/postgres/cjs/src/connection.js::Connection"]
        V_CONN --> UNBUILD["Unbuildable (patches/postgres@3.4.9.patch:9)"]
        V_CONN --> INFLIGHT["inflightTimer (patches/postgres@3.4.9.patch:34)"]
        V_CONN --> DISCARD["cancelAndDiscard()"]
        V_CONN --> SHARED_TYPES["shared_types"]
        V_CONN --> TX_PIPELINE["transaction_pipeline (patches/postgres@3.4.9.patch:26,156)"]
    end

    Q --> Q_EXEC
    P --> V_CONN
    C --> UNBUILD
    W --> INFLIGHT

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `vendor/README.md`, `patches/postgres@3.4.9.patch`, `vendor/postgres/cjs/src/connection.js`

---

## 3. Vendor Update & CI Verification Workflow

Maintaining vendored driver code requires strict cryptographic and license validation to ensure parity with upstream bugfixes without introducing regressions.

*   **Update Script**: `vendor/update-postgres.sh` downloads the pinned upstream tarball, verifies SHA-512 hashes, applies `patches/postgres@3.4.9.patch`, extracts upstream licenses (`UNLICENSE`), and updates all runtime targets (ESM, CJS, Cloudflare workers format) [vendor/README.md:104-113]().
*   **CI Gate**: Continuous integration runs `scripts/check-vendor-postgres.sh` (exposed via `bun run verify`) to ensure that no unpatched files or license discrepancies exist between the checked-in vendor directory and the patch specification [vendor/README.md:111-113]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        U1["Upstream Release (3.4.9)"] --> S1["SHA-512 & License Verification"]
        S1 --> P1["Apply Checked-in Patches"]
        P1 --> CI["CI Pipeline Enforcement"]
    end

    subgraph "Code Entity Space"
        UP_SCRIPT["vendor/update-postgres.sh"] --> PATCH_FILE["patches/postgres@3.4.9.patch"]
        PATCH_FILE --> VEND_DIR["vendor/postgres/"]
        VEND_DIR --> CHECK_SCRIPT["scripts/check-vendor-postgres.sh"]
    end

    U1 --> UP_SCRIPT
        S1 --> PATCH_FILE
        P1 --> VEND_DIR
        CI --> CHECK_SCRIPT

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `vendor/README.md`, `vendor/update-postgres.sh`

---

