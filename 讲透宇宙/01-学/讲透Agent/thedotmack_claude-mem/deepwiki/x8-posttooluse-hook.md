<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page PostToolUse Hook · fetched 2026-11-13 -->

# PostToolUse Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/handlers/context.ts](src/cli/handlers/context.ts)
- [src/cli/handlers/file-context-dedupe.ts](src/cli/handlers/file-context-dedupe.ts)
- [src/cli/handlers/file-context.ts](src/cli/handlers/file-context.ts)
- [src/cli/handlers/observation.ts](src/cli/handlers/observation.ts)
- [src/cli/handlers/session-init.ts](src/cli/handlers/session-init.ts)
- [src/cli/handlers/summarize.ts](src/cli/handlers/summarize.ts)
- [src/cli/handlers/user-message.ts](src/cli/handlers/user-message.ts)
- [src/cli/types.ts](src/cli/types.ts)
- [src/services/sqlite/observations/get.ts](src/services/sqlite/observations/get.ts)
- [src/services/worker/http/routes/DataRoutes.ts](src/services/worker/http/routes/DataRoutes.ts)
- [tests/hooks/file-context.test.ts](tests/hooks/file-context.test.ts)

</details>



The `PostToolUse` Hook captures tool usage events during AI sessions and enqueues them for asynchronous processing into structured observations. Additionally, the related `PreToolUse` file-context handler intercepts file read operations to inject historical observation timelines into the model's context window.

Sources: [src/cli/handlers/observation.ts:42-106](), [src/cli/handlers/file-context.ts:140-190]()

---

## Purpose and Scope

The `PostToolUse` and `PreToolUse` hooks manage the tool-driven data lifecycle for `claude-mem`:
1. **`PostToolUse` (Observation Capture)**: Records tool names, parameters, and responses after each tool invocation, dispatching them asynchronously to avoid blocking execution [src/cli/handlers/observation.ts:43-57]().
2. **`PreToolUse` (File Context Injection)**: Intercepts `Read` or file-access tool calls, retrieving prior observations associated with those files to provide historical context [src/cli/handlers/file-context.ts:141-160]().
3. **Deduplication Gate**: Uses an SQLite-backed gate to prevent redundant file-context injections for unchanged files within the same session [src/cli/handlers/file-context-dedupe.ts:1-58]().

Sources: [src/cli/handlers/observation.ts:42-106](), [src/cli/handlers/file-context.ts:140-190](), [src/cli/handlers/file-context-dedupe.ts:1-58]()

---

## Hook Invocation and Routing Flow

When an agent executes a tool, the platform runner invokes the corresponding CLI handler (`observationHandler` for `PostToolUse` or `fileContextHandler` for `PreToolUse`). 

```mermaid
sequenceDiagram
    participant IDE as "Claude Code / Cursor"
    participant BR as "bun-runner.js"
    participant HC as "hookCommand<br/>src/cli/hook-command.ts"
    participant OF as "observationHandler<br/>src/cli/handlers/observation.ts"
    participant FF as "fileContextHandler<br/>src/cli/handlers/file-context.ts"
    participant WU as "worker-utils.ts<br/>src/shared/worker-utils.ts"
    participant WS as "Worker Service<br/>(Port 37777)"
    
    IDE->>BR: "Executes hook command"
    BR->>HC: "Spawns hook process"
    HC->>OF: "PostToolUse: execute(NormalizedHookInput)"
    HC->>FF: "PreToolUse: execute(NormalizedHookInput)"
    
    rect rgb(240, 240, 240)
        note right of OF: "PostToolUse Flow"
        OF->>WU: "executeWithWorkerFallback('/api/sessions/observations')"
        WU->>WS: "POST tool metadata"
        WS-->>WU: "200 OK"
    end

    rect rgb(230, 230, 230)
        note right of FF: "PreToolUse File-Context Flow"
        FF->>WU: "executeWithWorkerFallback('/api/observations/by-file')"
        WU->>WS: "GET observations by file"
        WS-->>WU: "ObservationRecord[]"
        FF->>FF: "claimFileContextInjection()"
    end

    OF-->>HC: "HookResult"
    FF-->>HC: "HookResult with additionalContext"
    HC-->>IDE: "Exit 0 / JSON Payload"
```

Sources: [src/cli/handlers/observation.ts:42-106](), [src/cli/handlers/file-context.ts:140-190](), [src/shared/worker-utils.ts:1-20]()

---

## PostToolUse: Observation Extraction and Queueing

The `observationHandler` checks whether project tracking is enabled via `shouldTrackProject(cwd)` [src/cli/handlers/observation.ts:59-62](). If tracked, it handles runtime resolution (supporting both legacy local worker and `server` client modes) [src/cli/handlers/observation.ts:64-105]() before forwarding payloads to `dispatchToWorker()` [src/cli/handlers/observation.ts:14-40]().

1. **Payload Construction**: Bundles `sessionId`, `toolName`, `toolInput`, `toolResponse`, `cwd`, `agentId`, `agentType`, and `toolUseId` [src/cli/handlers/observation.ts:21-31]().
2. **Worker Dispatch**: Sends a `POST` request to `/api/sessions/observations` [src/cli/handlers/observation.ts:19]() or records an event via `/v1/events` if running in server mode [src/cli/handlers/observation.ts:69-86]().
3. **Fail-Soft Behavior**: If the worker is unreachable, `isWorkerFallback()` captures the failure and returns a successful empty `HookResult`, ensuring the IDE is never blocked by memory worker downtime [src/cli/handlers/observation.ts:34-36]().

Sources: [src/cli/handlers/observation.ts:14-106](), [src/shared/should-track-project.ts:1-20]()

---

## PreToolUse: File-Context and Deduplication

The `fileContextHandler` intercepts file reads (e.g., `Read` tool calls) to inject relevant historical observation timelines [src/cli/handlers/file-context.ts:140-160]().

### File Timeline Resolution
1. **Candidate Path Extraction**: Extracts `filePaths` or `file_path` from `toolInput` up to `MAX_FILE_CONTEXT_PATHS` (10) [src/cli/handlers/file-context.ts:151-156]().
2. **Exclusion Checking**: Skips projects excluded via `shouldTrackProject(input.cwd)` or subagent contexts (`input.agentId`) [src/cli/handlers/file-context.ts:142-149](), [src/cli/handlers/file-context.ts:162-165]().
3. **Observation Querying**: Queries SQLite for observations mentioning the file path using `getObservationsByFilePath()` [src/services/sqlite/observations/get.ts:7-64]().

### SQLite Deduplication Gate
To prevent spamming the model with duplicate timelines during repeated reads of the same file, `claimFileContextInjection()` enforces an SQLite-backed persistence gate [src/cli/handlers/file-context-dedupe.ts:140-159]().

```mermaid
graph TD
    subgraph "CLI Space"
        FCH["fileContextHandler<br/>src/cli/handlers/file-context.ts"]
        CFD["claimFileContextInjection<br/>src/cli/handlers/file-context-dedupe.ts"]
    end

    subgraph "Storage Space"
        DB[("SQLite: claude-mem.db<br/>file_context_injections")]
    end

    FCH -->|Check candidate paths| CFD
    CFD -->|INSERT / ON CONFLICT UPDATE RETURNING| DB
    DB -- "Claim Granted (True)" --> FCH
    DB -- "Claim Blocked (False)" --> FCH
    FCH -->|Inject Timeline| MODEL["Model Context Window"]
```

Sources: [src/cli/handlers/file-context.ts:140-190](), [src/cli/handlers/file-context-dedupe.ts:1-159](), [src/services/sqlite/observations/get.ts:7-64]()

---

## Data Flow: From CLI Hook to Worker Storage

The following diagram illustrates how observation and file-context events bridge CLI execution space with the worker and storage layers.

```mermaid
graph TD
    subgraph "CLI Hook Space"
        OH["observationHandler<br/>src/cli/handlers/observation.ts"]
        FH["fileContextHandler<br/>src/cli/handlers/file-context.ts"]
    end

    subgraph "Worker HTTP API"
        SR["SessionRoutes<br/>POST /api/sessions/observations"]
        CR["ContextRoutes<br/>GET /api/observations/by-file"]
    end

    subgraph "Manager & Database Space"
        SM["SessionManager<br/>queueObservation()"]
        DB[(SQLite DB<br/>observations / pending_messages)]
        GATE[(SQLite DB<br/>file_context_injections)]
    end

    OH -->|POST payload| SR
    SR -->|Queue message| SM
    SM -->|Persist batch| DB

    FH -->|Fetch timeline| CR
    CR -->|Query matches| DB
    FH -->|Deduplicate gate| GATE
```

Sources: [src/cli/handlers/observation.ts:14-106](), [src/cli/handlers/file-context.ts:140-190](), [src/services/worker/SessionManager.ts:13-181]()

---

## Summary of Exit Codes and Error Handling

Both hooks adhere to strict non-blocking guarantees:
- **Exit Code `0`**: Always returned on success or when falling back due to worker unreachability [src/cli/handlers/observation.ts:34-36]().
- **Fail-Open Gate**: If the SQLite file-context gate database is locked or unavailable, `openGateDb()` fails open, allowing the injection to proceed rather than breaking user tool execution [src/cli/handlers/file-context-dedupe.ts:106-115]().

Sources: [src/cli/handlers/observation.ts:34-36](), [src/cli/handlers/file-context-dedupe.ts:90-120]()

---

