<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 2 CLI Reference · fetched 2026-11-22 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/docs/cli.md](sdk/typescript/docs/cli.md)
- [sdk/typescript/scripts/check-package.mjs](sdk/typescript/scripts/check-package.mjs)
- [sdk/typescript/src/api.ts](sdk/typescript/src/api.ts)
- [sdk/typescript/src/artifact-export.ts](sdk/typescript/src/artifact-export.ts)
- [sdk/typescript/src/cli-help.ts](sdk/typescript/src/cli-help.ts)
- [sdk/typescript/src/cli-integrations.ts](sdk/typescript/src/cli-integrations.ts)
- [sdk/typescript/src/cli-mcp.ts](sdk/typescript/src/cli-mcp.ts)
- [sdk/typescript/src/cli.ts](sdk/typescript/src/cli.ts)
- [sdk/typescript/src/command-words.ts](sdk/typescript/src/command-words.ts)
- [sdk/typescript/tests-ts/api.test.ts](sdk/typescript/tests-ts/api.test.ts)
- [sdk/typescript/tests-ts/artifact-export.test.ts](sdk/typescript/tests-ts/artifact-export.test.ts)
- [sdk/typescript/tests-ts/cli-authentication.test.ts](sdk/typescript/tests-ts/cli-authentication.test.ts)
- [sdk/typescript/tests-ts/cli-diagnostics.test.ts](sdk/typescript/tests-ts/cli-diagnostics.test.ts)
- [sdk/typescript/tests-ts/cli-export.test.ts](sdk/typescript/tests-ts/cli-export.test.ts)
- [sdk/typescript/tests-ts/cli-fixtures.ts](sdk/typescript/tests-ts/cli-fixtures.ts)
- [sdk/typescript/tests-ts/cli-help.test.ts](sdk/typescript/tests-ts/cli-help.test.ts)
- [sdk/typescript/tests-ts/cli-integrations.test.ts](sdk/typescript/tests-ts/cli-integrations.test.ts)
- [sdk/typescript/tests-ts/cli-patch.test.ts](sdk/typescript/tests-ts/cli-patch.test.ts)
- [sdk/typescript/tests-ts/cli-scan-import.test.ts](sdk/typescript/tests-ts/cli-scan-import.test.ts)
- [sdk/typescript/tests-ts/cli-scan-logs.test.ts](sdk/typescript/tests-ts/cli-scan-logs.test.ts)
- [sdk/typescript/tests-ts/cli-skills.test.ts](sdk/typescript/tests-ts/cli-skills.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix.test.ts](sdk/typescript/tests-ts/cli-verify-fix.test.ts)
- [sdk/typescript/tests-ts/cli.test.ts](sdk/typescript/tests-ts/cli.test.ts)
- [sdk/typescript/tests-ts/package-tar-listing.test.ts](sdk/typescript/tests-ts/package-tar-listing.test.ts)

</details>



The `codex-security` CLI (with short alias `cs`) is the primary interface for executing AI-powered security analysis, managing scan history, and integrating with development workflows [sdk/typescript/docs/cli.md:3-6](). It acts as a robust wrapper around the TypeScript SDK, orchestrating the full lifecycle of security scans from preflight checks to artifact exports [sdk/typescript/src/cli.ts:32-36]().

### Command Hierarchy

The CLI is structured around a command tree built using the `incur` framework [sdk/typescript/src/cli.ts:67](), providing schema validation, automatic help generation, and shell completions.

```mermaid
graph TD
    subgraph "CLI Entry Point"
        ROOT["codex-security / cs"]
    end

    subgraph "Primary Commands"
        ROOT --> SCAN["scan"]
        ROOT --> BULK["bulk-scan"]
        ROOT --> SCANS["scans (History)"]
    end

    subgraph "Utility & Integration"
        ROOT --> EXPORT["export"]
        ROOT --> HOOK["install-hook"]
        ROOT --> SKILLS["validate / patch / verify-fix"]
        ROOT --> INFO["info / completions / --mcp"]
    end

    SCANS --> S_LIST["list"]
    SCANS --> S_SHOW["show"]
    SCANS --> S_RERUN["rerun"]
    SCANS --> S_COMP["compare"]

    style ROOT stroke-width:4px
```
**Sources:** [sdk/typescript/src/cli.ts:67-72](), [sdk/typescript/docs/cli.md:3-16]()

---

### Global Flags, Output Modes, and Diagnostics

The CLI provides global flags to control output formatting, verbosity, and diagnostic behavior across commands:

| Flag / Option | Description |
| :--- | :--- |
| `--json` | Outputs machine-readable JSON to `stdout` and disables interactive progress indicators [sdk/typescript/docs/cli.md:12-16](). |
| `--schema` | Prints the JSON schema representing the command's arguments and options [sdk/typescript/tests-ts/cli.test.ts:99-108](). |
| `--format` | Specifies target formats for exports and inspection (e.g., `json`, `csv`, `sarif`) [sdk/typescript/docs/cli.md:18-20](). |
| `--verbose` | Emits detailed trace logs and diagnostic payloads to `stderr` [sdk/typescript/tests-ts/cli.test.ts:228-239](). |

**Sources:** [sdk/typescript/src/cli.ts:67-80](), [sdk/typescript/tests-ts/cli.test.ts:99-108]()

---

### Signal Handling and Terminal State

The CLI ensures clean terminal states and safe termination under interruption:

*   **Signal Listeners (`SIGINT`, `SIGTERM`):** Managed via `listenForAbort` [sdk/typescript/src/cli.ts:6](), capturing interruption signals to abort active scans, release process locks, and gracefully close worker pools.
*   **Alternate Screen & Cursor Restoration:** Interactive terminal components like `ScanDashboard` utilize alternate buffers and control codes to ensure cursor visibility and prompt recovery [sdk/typescript/src/cli.ts:64-66]().

**Sources:** [sdk/typescript/src/cli.ts:6](), [sdk/typescript/src/cli.ts:64-66]()

---

### Detailed Command Groups

The CLI functionality is divided into four major areas, each documented in detail on its own child page:

#### 1. Scan Commands
Single repository scans, diff scans, path scopes, and scan history workflows (`list`, `show`, `rerun`, `compare`).
*   **Key Entities:** `ScanTarget`, `ScanSettings`, `ScanResult`.
*   **For details, see [Scan Commands](#2.1).**

#### 2. Export, Validate, Patch, and Utility Commands
Exporting findings (SARIF/CSV/JSON), running validation prompts, patching code via the TUI, checking owners, installing hooks, and running in MCP server mode.
*   **Key Entities:** `ArtifactExportArguments`, `FindingPatch`, `VerificationModeSchema`.
*   **For details, see [Export, Validate, Patch, and Utility Commands](#2.2).**

#### 3. Bulk Scan and Multi-Repository Campaigns
Campaign execution engine for large-scale multi-repository reviews using worker pools, inventory files, and resume ledgers.
*   **Key Entities:** `runMultiscan`, `BulkScanDiscoveryDependencies`.
*   **For details, see [Bulk Scan and Multi-Repository Campaigns](#2.3).**

#### 4. Terminal Dashboard and Progress Reporting
Alternate screen buffer TUI rendering progress events, activity streams, worker updates, and interactive budget increase prompts.
*   **Key Entities:** `ScanDashboard`, `ScanProgressTracker`, `ScanCostTracker`.
*   **For details, see [Terminal Dashboard and Progress Reporting](#2.4).**

---

### Code Mapping: CLI Commands to Internal SDK and Workbench Entities

The following diagram bridges the natural language space of CLI execution to the internal code entity space (`CodexSecurity` SDK, SQLite workbench persistence layers, and Python runtime helpers).

```mermaid
graph LR
    subgraph "Natural Language Space (CLI Commands)"
        CLI_SCAN["'codex-security scan'"]
        CLI_LIST["'codex-security scans list'"]
        CLI_EXP["'codex-security export'"]
    end

    subgraph "Code Entity Space (SDK & Backend Modules)"
        CS_CLASS["CodexSecurity Class\n(sdk/typescript/src/api.ts)"]
        WB_DB["workbench_db.py\n(plugins/codex-security)"]
        FIN_EXP["finalize_scan_contract.py\n(plugins/codex-security/scripts)"]
    end

    CLI_SCAN -- "invokes run()" --> CS_CLASS
    CLI_LIST -- "queries records" --> WB_DB
    CLI_EXP -- "executes exporter" --> FIN_EXP

    style CS_CLASS stroke-dasharray: 5 5
    style WB_DB stroke-dasharray: 5 5
    style FIN_EXP stroke-dasharray: 5 5
```
**Sources:** [sdk/typescript/src/cli.ts:32-90](), [sdk/typescript/src/api.ts:50-120]()

---

