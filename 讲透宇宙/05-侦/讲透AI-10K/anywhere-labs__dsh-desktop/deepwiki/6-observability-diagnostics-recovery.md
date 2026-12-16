<!-- source: DeepWiki mcp.deepwiki.com · repo anywhere-labs/dsh-desktop · page 6 Observability, Diagnostics & Recovery · fetched 2026-11-19 -->

# Observability, Diagnostics & Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md)
- [dsh-plugin-desktop/src/crash-evidence.ts](dsh-plugin-desktop/src/crash-evidence.ts)
- [dsh-plugin-desktop/src/desktop-logger.ts](dsh-plugin-desktop/src/desktop-logger.ts)
- [dsh-plugin-desktop/src/diagnostic-export-worker.ts](dsh-plugin-desktop/src/diagnostic-export-worker.ts)
- [dsh-plugin-desktop/src/diagnostic-export.ts](dsh-plugin-desktop/src/diagnostic-export.ts)
- [dsh-plugin-desktop/src/lifecycle-events.ts](dsh-plugin-desktop/src/lifecycle-events.ts)
- [dsh-plugin-desktop/src/log-files.ts](dsh-plugin-desktop/src/log-files.ts)
- [dsh-plugin-desktop/tests/crash-evidence.spec.ts](dsh-plugin-desktop/tests/crash-evidence.spec.ts)
- [dsh-plugin-desktop/tests/desktop-logger.spec.ts](dsh-plugin-desktop/tests/desktop-logger.spec.ts)
- [dsh-plugin-desktop/tests/diagnostic-export.spec.ts](dsh-plugin-desktop/tests/diagnostic-export.spec.ts)
- [dsh-plugin-desktop/tests/lifecycle-events.spec.ts](dsh-plugin-desktop/tests/lifecycle-events.spec.ts)
- [dsh-plugin-desktop/tests/log-files.spec.ts](dsh-plugin-desktop/tests/log-files.spec.ts)
- [scripts/bilingual-docs.mjs](scripts/bilingual-docs.mjs)
- [scripts/bilingual-docs.test.mjs](scripts/bilingual-docs.test.mjs)
- [scripts/verify-bilingual-docs.mjs](scripts/verify-bilingual-docs.mjs)
- [scripts/verify-layout.mjs](scripts/verify-layout.mjs)

</details>



DSH Desktop implements a multi-layered observability and recovery system designed to handle the unique challenges of a packaged Electron application. Because standard process output is often invisible to end-users, the system provides persistent file-based logging, automated crash evidence collection, and a robust startup recovery mechanism to handle plugin or profile corruption.

## System Overview

The observability stack bridges the Cordis plugin environment with native Electron lifecycle events. It ensures that even if the application fails to boot, diagnostic data is preserved and a recovery interface is presented to the user.

### Observability Flow & Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        L[Logging System]
        CE[Crash Evidence]
        DE[Diagnostic Export]
        SR[Startup Recovery]
    end

    subgraph "Code Entity Space"
        L --> LFS["LogFileSink (log-files.ts)"]
        L --> FE["FileExporter (file-exporter.ts)"]
        L --> DL["DesktopLogger (desktop-logger.ts)"]
        
        CE --> BDR["beginDesktopRun (crash-evidence.ts)"]
        CE --> SCR["startDesktopCrashReporting (crash-evidence.ts)"]
        
        DE --> DXW["diagnostic-export-worker.ts"]
        DE --> DXS["exportDiagnosticsZip (diagnostic-export.ts)"]
        
        SR --> DRS["DesktopInstallRecoveryStore"]
        SR --> RWF["routeDesktopStartupFailure"]
    end

    FE -- "writes to" --> LFS
    DL -- "mirrors to" --> LFS
    DXW -- "packages" --> LFS
    DXW -- "packages" --> BDR
```

**Sources:** [dsh-plugin-desktop/src/log-files.ts:60-60](), [dsh-plugin-desktop/src/crash-evidence.ts:148-148](), [dsh-plugin-desktop/src/diagnostic-export.ts:93-93](), [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md:15-19]()

---

## 6.1 Logging System
The logging subsystem provides persistent, rotated, and privacy-aware logs. It captures output from the Cordis `ctx.logger` via a custom `Exporter` and bridges native Electron main-process events that occur outside the plugin lifecycle.

*   **LogFileSink**: A synchronous, append-only sink that manages file rotation (10MB per segment) and directory caps (200MB total). It routes logs into `dsh-YYYY-MM-DD.log` and `dsh-YYYY-MM-DD.error.log` [dsh-plugin-desktop/src/log-files.ts:60-97]().
*   **DesktopLogger**: Handles "fail-loud" diagnostics for uncaught exceptions and native child process exits (e.g., GPU or utility process crashes) [dsh-plugin-desktop/src/desktop-logger.ts:5-50]().
*   **Security**: All log lines pass through `maskSecrets` to redact tokens, cookies, and sensitive environment patterns before hitting the disk [dsh-plugin-desktop/src/log-files.ts:93-95]().

For details, see [Logging System](#6.1).

**Sources:** [dsh-plugin-desktop/src/log-files.ts:60-77](), [dsh-plugin-desktop/src/desktop-logger.ts:75-98](), [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md:15-21]()

---

## 6.2 Crash Evidence & Diagnostic Export
Since JavaScript handlers cannot execute after a native main-process crash, DSH Desktop uses a "breadcrumb" strategy to identify unclean shutdowns and a background worker to package diagnostics.

*   **Crash Evidence**: The system writes an `active-run.json` marker at startup via `beginDesktopRun`. If a subsequent launch finds this marker, it indicates the prior process did not shut down cleanly [dsh-plugin-desktop/src/crash-evidence.ts:148-173]().
*   **Diagnostic Export**: To avoid blocking the UI thread, a dedicated Node.js `Worker` handles ZIP compression of logs and minidumps. It enforces a 50MB evidence cap and a 256MB worker memory limit [dsh-plugin-desktop/src/diagnostic-export.ts:9-13](), [dsh-plugin-desktop/src/diagnostic-export.ts:106-120]().
*   **CLI Support**: Diagnostics can be exported without booting the full Host environment using the `--export-diagnostics` flag [dsh-plugin-desktop/src/diagnostic-export.ts:123-137]().

For details, see [Crash Evidence & Diagnostic Export](#6.2).

**Sources:** [dsh-plugin-desktop/src/crash-evidence.ts:52-68](), [dsh-plugin-desktop/src/diagnostic-export.ts:93-120](), [dsh-plugin-desktop/src/diagnostic-export-worker.ts:1-19]()

---

## 6.3 Startup Recovery & Install Rollback
The startup recovery subsystem is the "safety net" for the application. If the nine-stage boot sequence fails (e.g., due to a corrupt plugin or incompatible profile update), the user is routed to a native Recovery UI.

*   **Recovery Store**: A Write-Ahead Log (WAL) tracks ongoing plugin operations. If a crash occurs during an install, the system can identify and rollback the partial operation [dsh-plugin-desktop/src/desktop-pnpm.ts:1-20]().
*   **Startup Routing**: `routeDesktopStartupFailure` detects renderer boot timeouts or host-side exceptions and launches the `DesktopRecoveryWindow` instead of the main application [dsh-plugin-desktop/src/startup.ts:100-150]().
*   **Recovery UI**: A native window providing four specialized tabs for troubleshooting:
    1.  **Plugins**: Disable or remove recently updated plugins.
    2.  **Rollback**: Revert to a "Last Known Good" profile checkpoint.
    3.  **Profiles**: Switch to a clean profile or reset the current one.
    4.  **Diagnostics**: Access logs and export diagnostic archives.

For details, see [Startup Recovery & Install Rollback](#6.3).

**Sources:** [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md:37-39](), [dsh-plugin-desktop/src/lifecycle-events.ts:20-50]()

---

### Diagnostic Data Lifecycle

```mermaid
sequenceDiagram
    participant H as Host (Main Process)
    participant W as Diagnostic Worker
    participant FS as File System
    
    H->>FS: beginDesktopRun (write active-run.json)
    Note over H,FS: Normal Application Execution
    H->>FS: markClean (delete active-run.json)
    
    Note over H: If Crash Occurs:
    FS-->>H: detect active-run.json on next boot
    H->>W: spawn(diagnostic-export-worker.ts)
    W->>FS: Read logs/ & crash-evidence/
    W->>W: Apply 50MB MAX_DIAGNOSTIC_EVIDENCE_BYTES
    W->>FS: Write diagnostics-*.zip
    W-->>H: return zip path
```

**Sources:** [dsh-plugin-desktop/src/diagnostic-export.ts:9-13](), [dsh-plugin-desktop/src/crash-evidence.ts:148-173](), [dsh-plugin-desktop/src/diagnostic-export-worker.ts:167-200]()

---

