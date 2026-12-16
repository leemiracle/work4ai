<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page SessionStart Hook · fetched 2026-11-19 -->

# SessionStart Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/claude-md-commands.ts](src/cli/claude-md-commands.ts)
- [src/cli/handlers/context.ts](src/cli/handlers/context.ts)
- [src/cli/handlers/observation.ts](src/cli/handlers/observation.ts)
- [src/cli/handlers/session-init.ts](src/cli/handlers/session-init.ts)
- [src/cli/handlers/summarize.ts](src/cli/handlers/summarize.ts)
- [src/cli/handlers/user-message.ts](src/cli/handlers/user-message.ts)
- [src/utils/claude-md-utils.ts](src/utils/claude-md-utils.ts)
- [src/utils/project-filter.ts](src/utils/project-filter.ts)
- [tests/utils/claude-md-utils.test.ts](tests/utils/claude-md-utils.test.ts)
- [tests/utils/project-filter.test.ts](tests/utils/project-filter.test.ts)

</details>



## Purpose and Scope

The `SessionStart` hook serves as the primary entry point for context injection, environment preparation, and historical memory synchronization when a new AI agent session starts. It evaluates project tracking constraints, communicates with the worker service to assemble project timelines, injects diagnostic warnings (such as stale OAuth tokens or trial expiration alerts), and manages the generation of contextual files (`MEMORY.md` or `CLAUDE.md`) using strict BMP-safe formatting.

Sources: `[src/cli/handlers/context.ts:28-115]()`, `[src/utils/claude-md-utils.ts:77-102]()`

---

## Hook Registration and Invocation

The lifecycle hook is registered via plugin configuration and triggered under startup, clear, and compact events. 

### Execution Flow

When triggered, the CLI invokes `contextHandler.execute()`, which follows these procedural steps:
1. **Exclusion Check**: Evaluates `shouldTrackProject(cwd)` to determine if the current working directory is excluded from memory tracking [src/cli/handlers/context.ts:36-41]().
2. **Context Request**: Determines project roots and constructs an HTTP `GET` request path (`/api/context/inject`) targeting the local worker service [src/cli/handlers/context.ts:43-61]().
3. **Fallback & Recovery**: Executes the request using `executeWithWorkerFallback()`. If the worker is unreachable, it returns an empty result gracefully [src/cli/handlers/context.ts:74-77]().
4. **Administrative Overlays**: Inspects environment markers for stale OAuth tokens (`readStaleMarker()`) and trial-expiry conditions, prepending warning hints to the context payload [src/cli/handlers/context.ts:92-115]().

Sources: `[src/cli/handlers/context.ts:28-115]()`, `[src/shared/worker-utils.ts:9-12]()`

---

## Context Injection Data Flow

```mermaid
graph TD
    A["ClaudeCodeTrigger"] --> B["contextHandler.execute"]
    B --> C{"shouldTrackProject(cwd)"}
    C -- "False" --> D["ReturnEmptyContext"]
    C -- "True" --> E["getWorkerPort()"]
    E --> F["executeWithWorkerFallback /api/context/inject"]
    F --> G["ReadStaleMarker & ProTrialStatus"]
    G --> H["AssembleAdditionalContext"]
    H --> I["InjectIntoSessionStdout"]
```
Sources: `[src/cli/handlers/context.ts:28-143]()`, `[src/shared/should-track-project.ts:1-20]()`

---

## Bridging Natural Language Space to Code Entity Space

The following architecture diagram illustrates how natural language agent prompts and historical timelines are translated into concrete system calls across the CLI handlers and worker service routes.

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["AgentSessionPrompt"]
        NL2["HistoricalMemoryTimeline"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        H1["contextHandler\nsrc/cli/handlers/context.ts"]
        H2["executeWithWorkerFallback\nsrc/shared/worker-utils.ts"]
        H3["DataRoutes\nsrc/services/worker/http/routes/DataRoutes.ts"]
        H4["writeClaudeMdToFolder\nsrc/utils/claude-md-utils.ts"]
    end

    NL1 --> H1
    NL2 --> H1
    H1 --> H2
    H2 --> H3
    H3 --> H4
    H4 --> NL2
```
Sources: `[src/cli/handlers/context.ts:28-123]`, `[src/utils/claude-md-utils.ts:77-194]`, `[src/shared/worker-utils.ts:9-12]`

---

## MEMORY.md and CLAUDE.md File Generation

The context pipeline persists synthesized timelines into local documentation files so agents can read workspace history natively. This is coordinated by utility functions in `src/utils/claude-md-utils.ts`.

### Key Functions and File Operations

| Function Name | Location | Responsibility |
|---|---|---|
| `getTargetFilename()` | `[src/utils/claude-md-utils.ts:18-21]()` | Selects between `CLAUDE.md` and `CLAUDE.local.md` based on settings. |
| `replaceTaggedContent()` | `[src/utils/claude-md-utils.ts:57-75]()` | Inserts or updates content inside `<claude-mem-context>` boundary tags. |
| `writeClaudeMdToFolder()` | `[src/utils/claude-md-utils.ts:77-102]()` | Safely writes content using temp files (`.tmp`), renaming atomically and applying `toBmpSafe()` to prevent surrogate-pair corruption. |
| `formatTimelineForClaudeMd()` | `[src/utils/claude-md-utils.ts:113-194]()` | Parses observation strings into structured Markdown tables grouped by date. |

Sources: `[src/utils/claude-md-utils.ts:1-194]()`, `[tests/utils/claude-md-utils.test.ts:74-176]()`

---

## Component Integration Mapping

```mermaid
flowchart TD
    subgraph CLIHandlers["CLI Handlers"]
        CH["contextHandler\nsrc/cli/handlers/context.ts"]
        UH["userMessageHandler\nsrc/cli/handlers/user-message.ts"]
    end

    subgraph Utils["Utility Layer"]
        CM["claude-md-utils.ts\nsrc/utils/claude-md-utils.ts"]
        PF["project-filter.ts\nsrc/utils/project-filter.ts"]
    end

    subgraph Worker["Worker Service"]
        DR["DataRoutes\nsrc/services/worker/http/routes/DataRoutes.ts"]
    end

    CH --> PF
    CH --> DR
    UH --> CH
    DR --> CM
```
Sources: `[src/cli/handlers/context.ts:28-41]`, `[src/cli/handlers/user-message.ts:13-46]`, `[src/utils/claude-md-utils.ts:77-102]`, `[src/utils/project-filter.ts:35-53]`

---

