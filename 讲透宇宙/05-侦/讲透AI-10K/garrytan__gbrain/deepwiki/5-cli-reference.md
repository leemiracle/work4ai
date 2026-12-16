<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 5 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOL_CATALOG.md](docs/TOOL_CATALOG.md)
- [docs/architecture/key-files/agent-contract.md](docs/architecture/key-files/agent-contract.md)
- [docs/architecture/key-files/runtime.md](docs/architecture/key-files/runtime.md)
- [docs/architecture/key-files/schema-mutation.md](docs/architecture/key-files/schema-mutation.md)
- [docs/architecture/schema-packs.md](docs/architecture/schema-packs.md)
- [docs/guides/cli-socket.md](docs/guides/cli-socket.md)
- [scripts/serial-files.tsv](scripts/serial-files.tsv)
- [scripts/structural-suites.tsv](scripts/structural-suites.tsv)
- [src/cli/cli-error.ts](src/cli/cli-error.ts)
- [src/cli/cli-socket-client.ts](src/cli/cli-socket-client.ts)
- [src/cli/command-table.ts](src/cli/command-table.ts)
- [src/cli/flag-equals.ts](src/cli/flag-equals.ts)
- [src/cli/main.ts](src/cli/main.ts)
- [src/commands/agent.ts](src/commands/agent.ts)
- [src/commands/schema-add-type.ts](src/commands/schema-add-type.ts)
- [src/commands/schema.ts](src/commands/schema.ts)
- [src/commands/thin-client-routing.ts](src/commands/thin-client-routing.ts)
- [src/core/cli-socket/fs-guard.ts](src/core/cli-socket/fs-guard.ts)
- [src/core/cli-socket/identity.ts](src/core/cli-socket/identity.ts)
- [src/core/cli-socket/output-capture.ts](src/core/cli-socket/output-capture.ts)
- [src/core/cli-socket/protocol.ts](src/core/cli-socket/protocol.ts)
- [src/core/cli-socket/server.ts](src/core/cli-socket/server.ts)
- [src/core/operation-manifest.generated.ts](src/core/operation-manifest.generated.ts)
- [src/core/operations-descriptions.ts](src/core/operations-descriptions.ts)
- [src/core/ops/get-page-projection.ts](src/core/ops/get-page-projection.ts)
- [src/core/ops/pages.ts](src/core/ops/pages.ts)
- [src/core/pglite-lock.ts](src/core/pglite-lock.ts)
- [src/core/stable-channel.ts](src/core/stable-channel.ts)
- [src/core/upgrade-restart.ts](src/core/upgrade-restart.ts)
- [test/agent-cli.test.ts](test/agent-cli.test.ts)
- [test/cli-dispatch-phase.test.ts](test/cli-dispatch-phase.test.ts)
- [test/cli-flag-equals.test.ts](test/cli-flag-equals.test.ts)
- [test/cli-socket-context.test.ts](test/cli-socket-context.test.ts)
- [test/cli-socket.test.ts](test/cli-socket.test.ts)
- [test/cli-thin-client-refusal-matrix.test.ts](test/cli-thin-client-refusal-matrix.test.ts)
- [test/e2e/cli-socket-postgres.test.ts](test/e2e/cli-socket-postgres.test.ts)
- [test/fixtures/goldens/cli/dispatch-phase.json](test/fixtures/goldens/cli/dispatch-phase.json)
- [test/fixtures/goldens/cli/help-and-errors.json](test/fixtures/goldens/cli/help-and-errors.json)
- [test/fixtures/goldens/cli/literal-imports.json](test/fixtures/goldens/cli/literal-imports.json)
- [test/fixtures/goldens/cli/membership-sets.json](test/fixtures/goldens/cli/membership-sets.json)
- [test/fixtures/goldens/cli/thin-client-cases.json](test/fixtures/goldens/cli/thin-client-cases.json)
- [test/fixtures/goldens/cli/thin-client-routing.json](test/fixtures/goldens/cli/thin-client-routing.json)
- [test/fixtures/goldens/cli/tools-json.json](test/fixtures/goldens/cli/tools-json.json)
- [test/generate-flag-registry.test.ts](test/generate-flag-registry.test.ts)
- [test/list-pages-truncation.test.ts](test/list-pages-truncation.test.ts)
- [test/pglite-init-classifier.test.ts](test/pglite-init-classifier.test.ts)
- [test/pglite-lock.test.ts](test/pglite-lock.test.ts)
- [test/recall-budget-policy-thin-cli.test.ts](test/recall-budget-policy-thin-cli.test.ts)
- [test/schema-positionals-w410.test.ts](test/schema-positionals-w410.test.ts)
- [test/serve-flag-equals.test.ts](test/serve-flag-equals.test.ts)
- [test/thin-client-routing.test.ts](test/thin-client-routing.test.ts)
- [test/upgrade-restart.test.ts](test/upgrade-restart.test.ts)

</details>



The `gbrain` command-line interface (CLI) serves as the primary operational gateway for human users, scripts, and automated agents interacting with the GBrain knowledge graph. It implements a **contract-first architecture**: shared operations are uniformly exposed across both the CLI and the Model Context Protocol (MCP) server, guaranteeing deterministic parity between local and remote execution paths [docs/architecture/key-files/agent-contract.md:7-8](), [src/cli/main.ts:1-7]().

---

## Command Dispatch Architecture

CLI dispatch logic is centralized within `src/cli/main.ts` and governed by the declarative command registry defined in `src/cli/command-table.ts` [src/cli/command-table.ts:1-458](). This architecture resolves command routing through explicit execution phases:

- **Pre-connect commands**: Dispatched by `dispatchPreConnectCommand` prior to opening a database connection (e.g., help menus, initialization routines, or metadata queries) [test/fixtures/goldens/cli/dispatch-phase.json:69-79]().
- **Post-connect commands**: Handled after establishing a connection through `connectEngine()` targeting either `PostgresEngine` or `PGLiteEngine` [test/fixtures/goldens/cli/dispatch-phase.json:8-12]().
- **Deferred-persistence / Shared operations**: Dual-use operations available across CLI and MCP channels, complete with thin-client detection to route execution transparently over remote connections [src/cli/main.ts:76-79]().

### Diagram: CLI Command Dispatch and Routing Flow
```mermaid
graph TD
  UserInput["User CLI input `gbrain <command> [args]`"]
  Parsing["Parse options via parseGlobalFlags() in src/core/cli-options.ts"]
  CommandTable["Lookup in src/cli/command-table.ts via CLI_COMMANDS"]
  ThinClientCheck{"Is thin client (isThinClient(loadConfig()))?"}
  RemoteDispatch["Forward request to Remote MCP URL (routeCommand())"]
  LocalDispatch["Connect engine via loadConfigWithEngine()"]
  ExecuteOp["Dispatch to handler phase (pre-connect, pre-connect-own-engine, post-connect)"]
  FormatResult["Format payload via normalizeLocalResult()"]
  ShowOutput["Write output to stdout / stderr"]

  UserInput --> Parsing --> CommandTable --> ThinClientCheck
  ThinClientCheck -- Yes --> RemoteDispatch --> ShowOutput
  ThinClientCheck -- No --> LocalDispatch --> ExecuteOp --> FormatResult --> ShowOutput
```

Sources: [src/cli/main.ts:1-7](), [src/cli/command-table.ts:1-458](), [src/core/cli-options.ts:53](), [src/cli/main.ts:60](), [src/cli/main.ts:111](), [test/fixtures/goldens/cli/dispatch-phase.json:8-12](), [test/fixtures/goldens/cli/dispatch-phase.json:69-79]()

---

## OperationContext Initialization

Each shared operation receives an `OperationContext` object encapsulating its runtime environment and execution dependencies. The context consists of:

- The `BrainEngine` instance (`engine`), which manages transactional database interactions [src/core/ops/pages.ts:14]().
- The `GBrainConfig` configuration structure (`config`) [src/cli/main.ts:33]().
- A standardized `Logger` interface.
- Execution modifiers such as `dryRun` and `remote` (indicating whether the call originates from a trusted local context or an external client).
- Authorization parameters (`auth`) and source-scoping constraints (`sourceId`) to prevent cross-source leakage.

Context assembly occurs inside `src/cli/main.ts` by merging configuration layers, connecting the storage engine, and validating flags before passing control to operation handlers [src/cli/main.ts:24](), [src/cli/main.ts:34](), [src/cli/main.ts:53](), [docs/architecture/key-files/agent-contract.md:7-8]().

### Diagram: OperationContext Assembly and Engine Integration
```mermaid
graph LR
  ConfigLoad["loadConfigWithEngine() in src/core/config.ts"]
  EngineConnect["BrainEngine (PostgresEngine | PGLiteEngine)"]
  Params["Parsed arguments and flags"]
  RemoteFlag["remote: boolean context flag"]
  OpCtx["OperationContext"]

  ConfigLoad --> OpCtx
  EngineConnect --> OpCtx
  Params --> OpCtx
  RemoteFlag --> OpCtx

  OpCtx --> OpHandler["op.handler(ctx, params)"]

  subgraph OperationContext Entities
    eng[("engine: BrainEngine")]
    cfg[("config: GBrainConfig")]
    log[("logger: Logger")]
    dry[("dryRun: boolean")]
    remote[("remote: boolean")]
    auth[("auth: AuthInfo")]
    src[("sourceId: string")]
  end
  OpCtx --> eng
  OpCtx --> cfg
  OpCtx --> log
  OpCtx --> dry
  OpCtx --> remote
  OpCtx --> auth
  OpCtx --> src
```

Sources: [src/cli/main.ts:24](), [src/cli/main.ts:33](), [src/cli/main.ts:34](), [src/cli/main.ts:53](), [src/core/ops/pages.ts:14](), [docs/architecture/key-files/agent-contract.md:7-8]()

---

## Argument Parsing & Flag Registry

The CLI evaluates arguments using a global parsing pass that handles positional arguments, type-validated named flags, and global switches like `--quiet`, `--progress-json`, `--brain`, `--source`, and `--timeout` [src/cli/main.ts:53]().

The central registry (`CLI_FLAG_REGISTRY`) enumerates supported flags and their type metadata, preventing flag collision or drift across commands [src/cli/main.ts:65](). Thin-client environments additionally run preflight validations against configuration profiles to verify remote forwarding capabilities [test/cli-thin-client-refusal-matrix.test.ts:1-126](). The `cliOnlyFlagArgs` function in `src/cli/main.ts` handles flag parsing specifically for CLI-only commands, ensuring that `--flag=value` syntax is correctly interpreted or refused based on the command's flag definitions [test/cli-flag-equals.test.ts:13]().

Sources: [src/cli/main.ts:53](), [src/cli/main.ts:65](), [test/cli-thin-client-refusal-matrix.test.ts:1-126](), [test/cli-flag-equals.test.ts:13]()

---

## Result Formatting and Output

Operations produce raw JSON-serializable payloads aligned with MCP standards. The CLI output layer formats these structures for human or machine consumption:

| Operation / Family    | Output Format               | Description                                           | Code Reference                        |
|-----------------------|-----------------------------|-------------------------------------------------------|---------------------------------------|
| `get_page`            | Full Markdown               | Renders page body alongside parsed frontmatter       | `serializePageToMarkdown` [src/core/ops/pages.ts:18]() |
| `list_pages`          | Tab-separated Text Table    | Formats lists of pages with slug, type, and date      | `listingTruncatedNotice` [src/core/ops/pages.ts:33]() |
| Context Volunteer     | Structured context block    | Formats context chunks for direct LLM consumption     | `volunteer_context` [docs/TOOL_CATALOG.md:96]() |
| BigInt serialization  | Stringified JSON            | Safely serializes Postgres `bigint` and `BIGSERIAL` fields | `bigintToStringReplacer` [src/cli/main.ts:71]() |

Sources: [src/core/ops/pages.ts:18](), [src/core/ops/pages.ts:33](), [src/cli/main.ts:71](), [docs/TOOL_CATALOG.md:96]()

---

## Command Catalog & Categories

Commands are partitioned into logical subsystems. Each group is detailed in its respective child page:

### Knowledge & Search Commands
Covers all operations interacting directly with the knowledge graph:
- CRUD actions (`get_page`, `put_page`, `delete_page`, `list_pages`).
- Search and query pipelines (`search`, `query`, `graph_query`).
- Graph exploration (`get_links`, `get_backlinks`, `traverse_graph`, `find_orphans`).
- Synthesis and verification (`schema_lint`, `extract_entities`, `think`, `recall`, `forget_fact`).
- Analysis and routing (`get_recent_salience`, `find_anomalies`, `find_experts`, `takes_list`, `open_loops`).

For full details, see [Knowledge & Search Commands](#5.1). The `OPERATION_MANIFEST` in `src/core/operation-manifest.generated.ts` lists all available operations, including those exposed via the CLI [src/core/operation-manifest.generated.ts:12-118]().

Sources: [src/core/operation-manifest.generated.ts:12-118](), [test/fixtures/goldens/cli/tools-json.json:8-190]()

---

### System & Infrastructure Commands
Manages foundational storage, runtime environments, and engine configurations:
- Initialization and maintenance (`init`, `upgrade`, `integrity`, `run_doctor`).
- Synchronization and import/export (`import`, `export`, `sync_brain`).
- Server daemon management (`serve`, `mcp`, `mounts`).
- Diagnostics and repair (`run_doctor`, `repair`, `migrate_embeddings`, `apply-migrations`).
- Configuration and provider models (`config`, `file_list`, `sources_list`, `list_schema_packs`).

For complete usage guides, see [System & Infrastructure Commands](#5.2).

Sources: [test/fixtures/goldens/cli/tools-json.json:56-190]()

---

### Autopilot, Dream & Maintenance Cycle
Controls long-running automation routines:
- `gbrain dream` and `gbrain autopilot` execute continuous background ingestion and refinement cycles.
- Features dual-process locking, quiet hours policies, and segregated source partitions. The `autopilot` command has specific wiring for fan-out and cycle failure classification [test/autopilot-fanout-wiring.test.ts:1-17](), [test/autopilot-cycle-failure-classification.test.ts:1-3]().

See [Autopilot, Dream & Maintenance Cycle](#5.3) for specifications.

Sources: [test/autopilot-fanout-wiring.test.ts:1-17](), [test/autopilot-cycle-failure-classification.test.ts:1-3]()

---

### Calibration & Takes Quality Commands
Evaluates claims and alignment quality:
- Phases `propose_takes`, `grade_takes`, and `get_calibration_profile`.
- Brier scoring metrics and bias categorization. The `takes_calibration` command is part of this suite [test/fixtures/goldens/cli/tools-json.json:114]().

For reference, see [Calibration & Takes Quality Commands](#5.4).

Sources: [test/fixtures/goldens/cli/tools-json.json:109](), [test/fixtures/goldens/cli/tools-json.json:114]()

---

## References for Further Reading
- [docs/architecture/key-files/agent-contract.md:7-8]() — Architecture overview and operation dispatch rules.
- [src/cli/main.ts:1-7]() — CLI dispatcher and context initialization.
- [src/cli/command-table.ts:1-458]() — Command table routing declarations.
- [src/core/cli-options.ts:53]() — Global flag parsing logic.
- [src/cli/main.ts:65]() — Generated CLI flag registry.
- [docs/TOOL_CATALOG.md:1-7]() — MCP tool catalog, detailing all non-localOnly operations.

Sources: [docs/architecture/key-files/agent-contract.md:7-8](), [src/cli/main.ts:1-7](), [src/cli/command-table.ts:1-458](), [src/core/cli-options.ts:53](), [src/cli/main.ts:65](), [docs/TOOL_CATALOG.md:1-7]()

---

