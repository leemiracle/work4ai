<!-- source: DeepWiki mcp.deepwiki.com · repo ExplosiveCoderflome/AI-Novel-Writing-Assistant · page 9 Testing & Developer Tooling · fetched 2026-11-12 -->

# Testing & Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/desktop-beta-release.yml
- .github/workflows/desktop-release.yml
- desktop/electron-builder.config.cjs
- desktop/scripts/publish-desktop-release.cjs
- desktop/scripts/run-electron-builder.cjs
- desktop/src/main.ts
- desktop/src/runtime/dataImport.ts
- desktop/src/runtime/logRetention.ts
- desktop/src/runtime/logging.ts
- docs/wiki/debugging/log-retention.md
- scripts/run-with-log.cjs
- scripts/update-desktop-release-notes.cjs
- server/src/db/runtimeMigrations.ts
- server/src/llm/sessionLogFile.ts
- server/src/platform/logging/logRetention.ts
- server/tests/logRetention.test.js
- server/tests/runtimeMigrations.test.js

</details>



This section provides an overview of the quality assurance infrastructure, logging systems, and developer utilities within the AI Novel Writing Assistant. The codebase employs a multi-layered testing strategy and a robust release pipeline for the desktop application.

## Test Suite Architecture

The testing infrastructure is primarily located in the `server/tests` directory and is powered by the native `node:test` runner. The suite is divided into functional areas including service integration, prompt governance, and system migrations.

### System Interaction Diagram: Test Runtime

The following diagram illustrates how the test suite and developer tools interact with core server components and the desktop runtime.

```mermaid
graph TD
    subgraph "Test Runner (node:test)"
        T1["novelPipelineRuntime.test.js"]
        T2["logRetention.test.js"]
        T3["runtimeMigrations.test.js"]
    end

    subgraph "Server Entities"
        NPRS["NovelPipelineRuntimeService"]
        LRS["logRetention.ts"]
        RMS["runtimeMigrations.ts"]
        P["better-sqlite3 / Prisma"]
    end

    subgraph "Developer Tooling"
        RWL["run-with-log.cjs"]
        EBC["run-electron-builder.cjs"]
    end

    T1 -->|Validates| NPRS
    T2 -->|Tests| LRS
    T3 -->|Tests| RMS
    RWL -->|Wraps| NPRS
    EBC -->|Patches| "electron-builder"
    RMS -->|Manages| P
```

**Sources:** [server/tests/logRetention.test.js:1-10](), [server/tests/runtimeMigrations.test.js:1-15](), [desktop/scripts/run-electron-builder.cjs:49-62]()

---

## Server Test Suite

The server test suite focuses on the reliability of long-running generation pipelines and data integrity. A critical component is the `runtimeMigrations.ts` which handles SQLite schema updates outside of standard Prisma migrations for the desktop environment [server/src/db/runtimeMigrations.ts:22-108]().

### Key Test Coverage
| Test File | Target Component | Purpose |
| :--- | :--- | :--- |
| `novelPipelineRuntime.test.js` | `NovelPipelineRuntimeService` | Verifies job recovery and `watchdog` stale job detection. |
| `logRetention.test.js` | `logRetention.ts` | Validates rotation of oversized logs and cleanup of expired files [server/tests/logRetention.test.js:25-59](). |
| `runtimeMigrations.test.js` | `runtimeMigrations.ts` | Ensures manual SQL backfills (e.g., `Character` arc fields) are applied correctly [server/src/db/runtimeMigrations.ts:23-37](). |

For details, see [Server Test Suite (#9.1)].

**Sources:** [server/tests/logRetention.test.js:96-111](), [server/src/db/runtimeMigrations.ts:124-137]()

---

## Logging & Session Debugging

The assistant implements a specialized logging system to track LLM interactions and system health. This is managed by `run-with-log.cjs` for CLI sessions and `sessionLogFile.ts` for the server runtime.

*   **LLM Debugging**: The system writes dedicated `.llm.jsonl` and `.llm-repair.jsonl` files to capture raw prompt exchanges [server/src/llm/sessionLogFile.ts:161-188]().
*   **Retention Policy**: Logs are automatically cleaned up based on age (default 30 days for standard, 14 days for LLM) [server/src/platform/logging/logRetention.ts:4-7]().
*   **Rotation**: Active log files are rotated once they exceed a size threshold (default 50MB) to prevent disk exhaustion [server/src/platform/logging/logRetention.ts:204-224]().

**Sources:** [scripts/run-with-log.cjs:26-36](), [server/src/llm/sessionLogFile.ts:82-91](), [desktop/src/runtime/logging.ts:24-30]()

---

## Desktop App & Release Pipeline

The desktop application uses Electron and a custom release pipeline defined in GitHub Actions. It features a complex bootstrap process that manages a local Express server and SQLite database.

### Release Workflow
The project uses `desktop-release.yml` and `desktop-beta-release.yml` to automate builds.
1.  **Icon Generation**: Python scripts generate multi-resolution assets [desktop/scripts/generate-desktop-icons.py]().
2.  **Patching**: `run-electron-builder.cjs` patches `app-builder-lib` to support custom NSIS templates and file traversal [desktop/scripts/run-electron-builder.cjs:49-62]().
3.  **Signing**: Windows releases are signed using `CSC_LINK` certificates unless explicitly opted out [desktop/electron-builder.config.cjs:16-34]().

### System Mapping: Desktop Runtime

```mermaid
graph LR
    MAIN["main.ts"] -->|Starts| SRV["runtime/server.ts"]
    MAIN -->|Checks| UPD["runtime/updater.ts"]
    MAIN -->|Manages| DATA["runtime/dataImport.ts"]
    SRV -->|Configures| PORT["resolveDesktopServerPort"]
    DATA -->|Imports| DB["better-sqlite3"]
    
    subgraph "Release Assets"
        EBCONFIG["electron-builder.config.cjs"]
        NSIS["NSIS Templates"]
    end
    
    EBCONFIG -->|Defines| NSIS
```

For details, see [Desktop App & Release Pipeline (#9.3)].

**Sources:** [.github/workflows/desktop-release.yml:51-64](), [desktop/src/main.ts:111-141](), [desktop/electron-builder.config.cjs:83-115]()

---

## Prompt Governance & Registry Tests

The `prompting.test.js` suite ensures that `PromptAsset` definitions remain consistent. It verifies registry integrity and ensures that structured prompts return data compliant with the system's Zod schemas.

For details, see [Prompt Governance & Registry Tests (#9.2)].

**Sources:** [server/src/llm/sessionLogFile.ts:190-210]()

---

