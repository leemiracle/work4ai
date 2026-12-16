<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangHanDong/harness-engineering-from-cc-to-ai-coding · page 5 Part IV — Prompt Caching: The Hidden Cost Optimizer · fetched 2026-11-13 -->

# Part IV — Prompt Caching: The Hidden Cost Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part4/ch13.md](book/src/part4/ch13.md)
- [book/src/part4/ch14.md](book/src/part4/ch14.md)
- [book/src/part4/ch15.md](book/src/part4/ch15.md)

</details>



Prompt caching is the primary mechanism Claude Code uses to minimize operational costs and latency. In a typical session, the system prompt and tool definitions account for over 30,000 "fixed" tokens per turn. Without caching, a 50-turn session would redundantly process over 1.5 million tokens. By leveraging Anthropic's prompt caching, Claude Code reduces the cost of cached prefixes by 90%.

This part explores the architecture that maintains "byte-for-byte" prefix stability, the observability system that detects "cache breaks," and the engineering patterns used to turn dynamic inputs into static, cache-friendly structures.

## [Chapter 13 — Cache Architecture and Breakpoint Design](#5.1)

Claude Code implements a sophisticated caching strategy based on a prefix-match model. Because any change to the prefix invalidates the entire cache, the system carefully segments the prompt into different "scopes" and "TTL tiers."

*   **Prefix-Match Model**: The API treats requests as byte streams; any deviation in the system prompt or tool definitions causes a "cache break" [book/src/part4/ch13.md:17-27]().
*   **Three-Tier Cache Scopes**:
    *   `global`: Shared across all users for static system prompts [book/src/part4/ch13.md:106-138]().
    *   `org`: Shared within an organization for CLI-specific prefixes [book/src/part4/ch13.md:139-170]().
    *   `null`: Used for highly dynamic content or billing headers that should never be cached [book/src/part4/ch13.md:160-161]().
*   **Dynamic Boundary**: The `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` marker is used by `splitSysPromptPrefix()` to separate static global content from session-specific instructions [book/src/part4/ch13.md:110-135]().
*   **TTL Optimization**: Supports elevating the default 5-minute TTL to 1 hour for eligible users via the `should1hCacheTTL()` logic [book/src/part4/ch13.md:192-238]().

For details, see [Chapter 13 — Cache Architecture and Breakpoint Design](#5.1).

**Sources:** [book/src/part4/ch13.md:1-253]()

## [Chapter 14 — Cache Break Detection System](#5.2)

Since cache breaks are "silent" (resulting in higher costs without errors), Claude Code includes a dedicated observability subsystem in `promptCacheBreakDetection.ts` to diagnose why caches fail.

*   **Two-Phase Detection**:
    1.  **Phase 1 (Pre-request)**: `recordPromptState()` captures a snapshot of ~20 fields (hashes of system prompts, tools, and headers) [book/src/part4/ch14.md:28-32]().
    2.  **Phase 2 (Post-response)**: `checkResponseForCacheBreak()` compares the API's `cache_read_input_tokens` against the Phase 1 snapshot to explain why a break occurred [book/src/part4/ch14.md:36-41]().
*   **Granular Hashing**: The system separates `systemHash` (content) from `cacheControlHash` (metadata) to detect when a scope flip (e.g., `global` to `org`) causes a break [book/src/part4/ch14.md:134-144]().
*   **Tool Analysis**: Data shows that 77% of tool-related breaks come from individual tool description changes rather than adding/removing tools [book/src/part4/ch14.md:154-155]().

For details, see [Chapter 14 — Cache Break Detection System](#5.2).

**Sources:** [book/src/part4/ch14.md:1-210]()

## [Chapter 15 — Cache Optimization Patterns](#5.3)

Once breaks are detected, Claude Code applies specific engineering patterns to eliminate them. These patterns focus on "memoization" and "latching" to keep the prompt prefix as static as possible.

*   **Date Memoization**: `getSessionStartDate()` captures the date once at session start to prevent midnight rollovers from busting the 11,000-token system prompt cache [book/src/part4/ch15.md:31-86]().
*   **Attachment Migration**: Moving the dynamic list of available agents from the `AgentTool` description into message attachments. This fixed a bug responsible for 10.2% of global `cache_creation` tokens [book/src/part4/ch15.md:128-166]().
*   **Budgeting as Stability**: `SkillTool` uses a strict 1% context window budget for its listings, preventing small additions of new skills from constantly shifting the tool schema hash [book/src/part4/ch15.md:169-226]().
*   **Path Normalization**: Replacing user-specific paths (like UID-embedded temp dirs) with a static `$TMPDIR` placeholder in tool prompts [book/src/part4/ch15.md:23-25]().

For details, see [Chapter 15 — Cache Optimization Patterns](#5.3).

**Sources:** [book/src/part4/ch15.md:1-228]()

## Architectural Relationship

The following diagram illustrates how the caching logic bridges the gap between high-level user settings (Natural Language Space) and the internal API request structure (Code Entity Space).

### Cache Stability Pipeline
```mermaid
graph TD
    subgraph "User / Environment Space"
        A["User Input / Time"]
        B["MCP Server Updates"]
        C["Feature Flags (GrowthBook)"]
    end

    subgraph "Code Entity Space (Logic)"
        D["getSessionStartDate()"]
        E["splitSysPromptPrefix()"]
        F["recordPromptState()"]
        G["getCacheControl()"]
    end

    subgraph "API Request (Prefix)"
        H["[Global System Prompt Block]"]
        I["[Org System Prompt Block]"]
        J["[Tool Schemas]"]
        K["SYSTEM_PROMPT_DYNAMIC_BOUNDARY"]
    end

    A --> D
    D --> E
    B --> F
    C --> G
    E --> H
    E --> I
    G --> H
    G --> I
    K --> E
    F -- "Tracks" --> J
```
**Sources:** [book/src/part4/ch13.md:110-135](), [book/src/part4/ch14.md:50-74](), [book/src/part4/ch15.md:57-59]()

### Cache Break Detection Flow
```mermaid
sequenceDiagram
    participant C as claude.ts
    participant D as promptCacheBreakDetection.ts
    participant A as Anthropic API

    Note over C,D: Phase 1: Pre-Request
    C->>D: recordPromptState(system, toolSchemas, model, ...)
    D->>D: computeHash(strippedSystem)
    D->>D: computePerToolHashes(tools)
    D->>D: Store in previousStateBySource (Map)

    C->>A: POST /messages (with cache_control)
    A-->>C: Response (cache_read_input_tokens)

    Note over C,D: Phase 2: Post-Response
    C->>D: checkResponseForCacheBreak(usage)
    D->>D: Compare current usage vs expected
    alt Cache Break Detected
        D->>D: Generate Diff (systemHash vs cacheControlHash)
        D-->>C: Log 'tengu_prompt_cache_break'
    end
```
**Sources:** [book/src/part4/ch14.md:26-44](), [book/src/part4/ch14.md:134-144](), [book/src/part4/ch14.md:162-163]()

---

