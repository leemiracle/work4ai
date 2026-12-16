<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page UserPromptSubmit Hook · fetched 2026-11-13 -->

# UserPromptSubmit Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/handlers/context.ts](src/cli/handlers/context.ts)
- [src/cli/handlers/observation.ts](src/cli/handlers/observation.ts)
- [src/cli/handlers/session-init.ts](src/cli/handlers/session-init.ts)
- [src/cli/handlers/summarize.ts](src/cli/handlers/summarize.ts)
- [src/cli/handlers/user-message.ts](src/cli/handlers/user-message.ts)
- [tests/sqlite/session-store-prompts.test.ts](tests/sqlite/session-store-prompts.test.ts)
- [tests/worker/session-manager-null-prompt.test.ts](tests/worker/session-manager-null-prompt.test.ts)

</details>



The **UserPromptSubmit** hook captures user prompts submitted during an AI coding session to initialize memory tracking, start the background observation agent, and perform semantic context injection. This hook executes synchronously after a user submits a prompt but before the AI begins processing it, ensuring the system maintains a complete timeline of user intent.

In the Claude Code environment, this is registered as the `UserPromptSubmit` hook which executes the `session-init` command via `worker-service.cjs` [plugin/hooks/hooks.json:36-47]().

---

## Hook Lifecycle and Session Initialization

The UserPromptSubmit hook serves as the primary trigger for session lifecycle management. It transforms a raw user prompt into a tracked database entity and signals the `WorkerService` to ensure the message processing generator is active.

**Code Entity Bridge: Lifecycle Flow**
```mermaid
sequenceDiagram
    participant User as "User"
    participant IDE as "Claude Code"
    participant Hook as "session-init.ts (sessionInitHandler)"
    participant Worker as "worker-service.cjs (:37777)"
    participant Utils as "worker-utils.ts (executeWithWorkerFallback)"
    participant DB as "SessionStore.ts (SQLite)"
    
    User->>IDE: "Submit prompt"
    IDE->>Hook: "UserPromptSubmit"
    Hook->>Utils: "executeWithWorkerFallback('/api/sessions/init')"
    Utils->>Worker: "POST /api/sessions/init"
    Note over Worker: "handleSessionInit (SessionRoutes.ts)"
    Worker->>DB: "Upsert sdk_sessions & user_prompts"
    DB-->>Worker: "sessionDbId, promptNumber"
    Worker-->>Hook: "sessionDbId, promptNumber"
    Hook-->>IDE: "Continue with hookSpecificOutput (Context)"
```
Sources: [src/cli/handlers/session-init.ts:54-138](), [plugin/hooks/hooks.json:36-47](), [src/shared/worker-utils.ts:40-65]()

---

## Implementation Details: session-init.ts

The `sessionInitHandler` performs several critical tasks before allowing the user's prompt to reach the primary AI:

1. **Project Context:** It resolves the primary project name using `getProjectContext()` based on the current working directory [src/cli/handlers/session-init.ts:78]().
2. **Platform Normalization:** It normalizes the source platform (e.g., `claude-code`) using `normalizePlatformSource()` [src/cli/handlers/session-init.ts:79]().
3. **Internal Payload Filtering:** It checks for internal protocol payloads using `isInternalProtocolPayload()` to avoid tracking system-level messages (like context injection markers) as user prompts [src/cli/handlers/session-init.ts:69-74]().
4. **Runtime Selection:** It determines whether to use the local `WorkerService` or the `Server` runtime via `resolveRuntimeContext()` [src/cli/handlers/session-init.ts:84]().
5. **Session/Prompt Registration:** It calls `/api/sessions/init` via `executeWithWorkerFallback` to persist the prompt and obtain a `sessionDbId` and `promptNumber` [src/cli/handlers/session-init.ts:113-122]().
6. **Semantic Injection:** If `CLAUDE_MEM_SEMANTIC_INJECT` is enabled, it queries the vector database via `/api/context/semantic` to find relevant past observations and injects them as `additionalContext` [src/cli/handlers/session-init.ts:149-160]().

### Image-Only Prompts
If a user submits an image without text, the hook identifies the empty or whitespace-only prompt and uses a `[media prompt]` placeholder to ensure the session and prompt number are still tracked correctly in the database [src/cli/handlers/session-init.ts:76]().

Sources: [src/cli/handlers/session-init.ts:54-173](), [src/utils/project-name.ts:1-15](), [src/utils/tag-stripping.ts:25-35]()

---

## Session Duality and Identification

The system distinguishes between the user's IDE session and the database tracking session to maintain alignment across restarts.

| Entity | ID Source | Usage |
| :--- | :--- | :--- |
| **Content Session ID** | `sessionId` (from IDE) | External reference from the IDE/transcript [src/cli/handlers/session-init.ts:56]() |
| **Session DB ID** | `sessionDbId` (SQLite) | Internal primary key in the `sdk_sessions` table [src/cli/handlers/session-init.ts:133]() |
| **Prompt Number** | `promptNumber` | Sequential index of the user prompt within a specific session [src/cli/handlers/session-init.ts:134]() |

### Server Runtime
When the `server` runtime is active, the hook uses `runtime.client.startSession` to idempotently initialize the session in the remote backend [src/cli/handlers/session-init.ts:87-93](). The server-side session initialization is idempotent on `(projectId, externalSessionId)` [src/cli/handlers/summarize.ts:23-31]().

Sources: [src/cli/handlers/session-init.ts:84-109](), [src/cli/handlers/summarize.ts:17-51]()

---

## Semantic Context Injection

Beyond tracking, the `UserPromptSubmit` hook performs **Progressive Disclosure** by injecting relevant memories directly into the user's prompt via `hookSpecificOutput`.

**Code Entity Bridge: Semantic Data Flow**
```mermaid
graph TD
    Prompt["UserPrompt (rawPrompt)"]
    Hook["session-init.ts (sessionInitHandler)"]
    Worker["WorkerService (:37777)"]
    SemanticRoute["/api/context/semantic"]
    Chroma["ChromaSync.ts (Vector Storage)"]
    SQLite["SessionStore.ts (SQLite)"]
    
    Prompt --> Hook
    Hook -->|"POST /api/context/semantic"| Worker
    Worker --> SemanticRoute
    SemanticRoute -->|"callTool('chroma_query')"| Chroma
    Chroma -->|"Observation IDs"| SQLite
    SQLite -->|"Formatted Context"| Hook
    Hook -->|"hookSpecificOutput.additionalContext"| IDE["Claude Code"]
```
Sources: [src/cli/handlers/session-init.ts:149-160](), [src/services/sync/ChromaSync.ts:113-136]()

### Injection Configuration
The behavior is governed by settings loaded via `loadFromFileOnce()` [src/cli/handlers/session-init.ts:80]():
- `CLAUDE_MEM_SEMANTIC_INJECT`: Toggle semantic injection (default: true) [src/cli/handlers/session-init.ts:81-82]().
- `CLAUDE_MEM_SEMANTIC_INJECT_LIMIT`: Max observations to retrieve (default: 5) [src/cli/handlers/session-init.ts:150]().

Sources: [src/cli/handlers/session-init.ts:80-83](), [src/cli/handlers/session-init.ts:149-160]()

---

## Error Handling and Resilience

The hook is designed to be "fail-open." If the worker is unreachable or an error occurs during session initialization, the hook returns `HOOK_EXIT_CODES.SUCCESS` (0) to ensure the user's coding session is not blocked [src/cli/handlers/session-init.ts:125-126]().

### Resilience Mechanisms
- **Worker Fallback:** The `executeWithWorkerFallback` utility handles cases where the worker is not running by returning a fallback state rather than throwing [src/shared/worker-utils.ts:40-65]().
- **IO Discipline:** Handlers are "pure" and do not write to stdout/stderr directly, using `HookResult` to communicate with the IDE [src/cli/handlers/session-init.ts:1-4]().
- **Timeout Management:** The shell command in `hooks.json` includes a 60-second timeout to prevent hanging the IDE [plugin/hooks/hooks.json:43]().
- **Platform Specifics:** Windows-specific path handling and timeout multipliers are applied during process execution [src/services/infrastructure/ProcessManager.ts:180-183]().

Sources: [src/cli/handlers/session-init.ts:124-131](), [src/shared/worker-utils.ts:40-65](), [plugin/hooks/hooks.json:36-47](), [src/services/infrastructure/ProcessManager.ts:180-183]()

---

