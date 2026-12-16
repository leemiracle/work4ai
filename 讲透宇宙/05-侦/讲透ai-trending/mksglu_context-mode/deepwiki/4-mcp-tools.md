<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 4 MCP Tools · fetched 2026-11-19 -->

# MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/server.ts](src/server.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)

</details>



## Purpose and Scope

This page provides a comprehensive reference for all 9 MCP tools exposed by context-mode's server. These tools implement the context window protection strategy by sandboxing execution, indexing content into FTS5, and returning only relevant excerpts instead of raw data. Each tool is registered in `src/server.ts` with Zod schema validation and returns a `ToolResult` structure tracked by `sessionStats`.

For details on how tools are intercepted and routed by hooks, see [Tool Overview and Routing](#4.1). For platform-specific hook configurations that enforce tool usage, see [Platform Adapters](#6).

## Tool Catalog

The MCP server registers 9 tools on startup. Each tool targets a specific context optimization pattern:

| Tool | Primary Use Case | Input Schema | Context Savings | Code Location |
|------|------------------|--------------|-----------------|---------------|
| `ctx_batch_execute` | Replace 30+ execute + 10+ search calls with one round trip | commands[], queries[] | 986 KB → 62 KB | [src/server.ts:1192-1399]() |
| `ctx_execute` | Sandboxed code execution in 12 languages | language, code, timeout, background, intent | 56 KB → 299 B | [src/server.ts:330-535]() |
| `ctx_execute_file` | Process files without loading content into context | path, language, code, timeout, intent | 45 KB → 155 B | [src/server.ts:624-749]() |
| `ctx_index` | Chunk and store content in FTS5 knowledge base | content OR path, source | 60 KB → 40 B | [src/server.ts:755-836]() |
| `ctx_search` | Query indexed content with fallback strategies | queries[], limit, source | On-demand retrieval | [src/server.ts:849-980]() |
| `ctx_fetch_and_index` | Fetch URL, detect content type, chunk and index | url, source | 60 KB → 40 B | [src/server.ts:1065-1186]() |
| `ctx_stats` | Report context consumption and session statistics | none | Diagnostic output | [src/server.ts:1405-1620]() |
| `ctx_doctor` | Diagnose installation and runtime environment | none | Diagnostic command | [src/server.ts:1623-1664]() |
| `ctx_upgrade` | Upgrade plugin to latest version from GitHub | none | Upgrade command | [src/server.ts:1667-1709]() |

**Sources:** [src/server.ts:15-16](), [src/server.ts:330-1709](), [README.md:40-51]()

## Server Architecture and Tool Registration

```mermaid
graph TB
    subgraph "Server Initialization"
        MAIN["main()<br/>server.ts:1715"]
        SERVER["McpServer<br/>name: 'context-mode'<br/>version: VERSION"]
        TRANSPORT["StdioServerTransport"]
    end
    
    subgraph "Tool Registration (server.registerTool)"
        EXEC["ctx_execute<br/>line 330<br/>z.object({language, code, timeout, background, intent})"]
        EXECFILE["ctx_execute_file<br/>line 624<br/>z.object({path, language, code, timeout, intent})"]
        INDEX["ctx_index<br/>line 755<br/>z.object({content?, path?, source?})"]
        SEARCH["ctx_search<br/>line 849<br/>z.object({queries[], limit, source?})"]
        BATCH["ctx_batch_execute<br/>line 1192<br/>z.object({commands[], queries[], timeout})"]
        FETCH["ctx_fetch_and_index<br/>line 1065<br/>z.object({url, source?})"]
        STATS["ctx_stats<br/>line 1405<br/>z.object({})"]
        DOCTOR["ctx_doctor<br/>line 1623<br/>z.object({})"]
        UPGRADE["ctx_upgrade<br/>line 1667<br/>z.object({})"]
    end
    
    subgraph "Execution Dependencies"
        POLY["PolyglotExecutor<br/>src/executor.ts<br/>12 languages"]
        STORE["ContentStore<br/>src/store.ts<br/>FTS5 + BM25"]
        SECURITY["checkDenyPolicy()<br/>checkNonShellDenyPolicy()<br/>checkFilePathDenyPolicy()"]
    end
    
    subgraph "Response Tracking"
        TRACK["trackResponse()<br/>line 98<br/>sessionStats.bytesReturned"]
        TRACKIDX["trackIndexed()<br/>line 109<br/>sessionStats.bytesIndexed"]
        RESULT["ToolResult<br/>content: Array<{type, text}><br/>isError?: boolean"]
    end
    
    MAIN --> SERVER
    MAIN --> TRANSPORT
    SERVER --> EXEC & EXECFILE & INDEX & SEARCH & BATCH & FETCH & STATS & DOCTOR & UPGRADE
    
    EXEC --> POLY
    EXEC --> SECURITY
    EXECFILE --> POLY
    EXECFILE --> SECURITY
    BATCH --> POLY
    BATCH --> SECURITY
    
    INDEX --> STORE
    SEARCH --> STORE
    FETCH --> STORE
    
    EXEC & EXECFILE & BATCH --> TRACKIDX
    INDEX & FETCH --> TRACKIDX
    
    EXEC & EXECFILE & INDEX & SEARCH & BATCH & FETCH & STATS & DOCTOR & UPGRADE --> TRACK
    TRACK --> RESULT
```

**Tool Registration Pattern**: Each tool calls `server.registerTool(name, {title, description, inputSchema}, handler)` where `inputSchema` is a Zod object validated before the handler executes [src/server.ts:12-15](). Invalid inputs are rejected by the MCP SDK before reaching the handler function.

**Sources:** [src/server.ts:12-15](), [src/server.ts:92-101](), [src/server.ts:330-1709]()

## Tool Interaction Flow

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant Batch as ctx_batch_execute
    participant Exec as ctx_execute
    participant Store as ContentStore
    participant Search as ctx_search
    participant Track as trackResponse()
    
    Note over Agent,Track: Primary Tool Pattern (94-99% savings)
    Agent->>Batch: {commands: [{label, command}], queries: [...]}
    
    loop For each command
        Batch->>Exec: executor.execute({language: "shell", code, timeout})
        Exec->>Exec: Security: checkDenyPolicy(code)
        Exec->>Track: Track stdout bytes
        Exec-->>Batch: {stdout, exitCode}
    end
    
    Batch->>Store: store.index({content: allOutputs, source})
    Store-->>Batch: {totalChunks, sourceId}
    
    loop For each query
        Batch->>Store: store.searchWithFallback(query, 3, source)
        Store-->>Batch: results[]
        Batch->>Batch: extractSnippet(content, query, 3000)
    end
    
    Batch->>Track: trackResponse("ctx_batch_execute", {content})
    Track-->>Agent: {content, isError: false}
    
    Note over Agent,Track: Intent-Driven Filtering (>5KB output)
    Agent->>Exec: {language: "python", code, intent: "HTTP errors"}
    Exec->>Exec: executor.execute({language, code})
    Exec->>Exec: Check: byteLength(stdout) > 5000?
    Exec->>Store: intentSearch(stdout, intent, source)
    Store->>Store: indexPlainText(stdout, source)
    Store->>Store: searchWithFallback(intent, 5, source)
    Store-->>Exec: {results, distinctiveTerms}
    Exec->>Track: trackResponse with titles + previews only
    Track-->>Agent: "Indexed N sections, M matched intent"
```

**Primary Tool**: `ctx_batch_execute` is the recommended entry point. It combines multiple `ctx_execute` calls, auto-indexes all output, and runs multiple search queries in a single round trip [src/server.ts:1192-1399](). This replaces patterns like "execute 30 commands, search 10 times" with one tool call.

**Intent-Driven Filtering**: When `intent` is provided and output exceeds `INTENT_SEARCH_THRESHOLD` (5000 bytes), the tool indexes full output into the knowledge base and returns only matching sections plus searchable vocabulary [src/server.ts:562-618]().

**Sources:** [src/server.ts:1192-1399](), [src/server.ts:330-535](), [src/server.ts:562-618]()

## Context Savings Mechanism

### Core Strategy

Context-mode achieves 94-99% savings through three mechanisms:

1. **Sandboxed execution** - Raw data never enters context window (tracked as `sessionStats.bytesSandboxed`) [src/server.ts:98-107]().
2. **Persistent storage** - Full content stays in FTS5 database (tracked as `sessionStats.bytesIndexed`) [src/server.ts:109-115]().
3. **Smart extraction** - Only relevant snippets returned via `extractSnippet()` function [src/server.ts:257-324]().

```mermaid
graph LR
    subgraph "Without context-mode"
        RAW["curl https://api.github.com/repos/x/issues<br/>59 KB JSON response"]
        CTX1["Context Window<br/>+59 KB"]
    end
    
    subgraph "With ctx_execute (no intent)"
        SANDBOX1["executor.execute({<br/>language: 'shell',<br/>code: 'curl ... &#124; jq .title'<br/>})<br/>stdout: 20 issue titles"]
        CTX2["Context Window<br/>+1.1 KB"]
    end
    
    subgraph "With ctx_execute (intent-driven)"
        SANDBOX2["executor.execute({<br/>code: 'curl ...',<br/>intent: 'bugs'<br/>})"]
        INDEX["intentSearch()<br/>↓<br/>store.indexPlainText()<br/>59 KB → FTS5"]
        SEARCH["searchWithFallback()<br/>returns 5 matches"]
        SNIPPET["extractSnippet()<br/>1500 char windows"]
        CTX3["Context Window<br/>+299 B preview"]
    end
    
    RAW --> CTX1
    SANDBOX1 --> CTX2
    SANDBOX2 --> INDEX
    INDEX --> SEARCH
    SEARCH --> SNIPPET
    SNIPPET --> CTX3
    
    style CTX1 stroke-dasharray: 5 5
```

**Threshold Logic**: When `Buffer.byteLength(stdout) > INTENT_SEARCH_THRESHOLD` and `intent.trim().length > 0`, the handler routes to `intentSearch()` instead of returning raw stdout [src/server.ts:562-618]().

**Sources:** [src/server.ts:562-618](), [src/server.ts:509-518](), [src/server.ts:98-107]()

## Schema Validation and Input Processing

All tool inputs are validated by Zod schemas before handler execution. The MCP SDK rejects invalid requests automatically.

### Example: ctx_execute Schema

```typescript
// src/server.ts:335-375
z.object({
  language: z.enum([
    "javascript", "typescript", "python", "shell", "ruby", 
    "go", "rust", "php", "perl", "r", "elixir"
  ]),
  code: z.string(),
  timeout: z.number().optional().default(30000),
  background: z.boolean().optional().default(false),
  intent: z.string().optional()
})
```

**Available Languages**: The `language` enum is synchronized with `PolyglotExecutor` capabilities. Runtime detection happens at server startup via `detectRuntimes()` [src/server.ts:141](). Available languages are computed by `getAvailableLanguages(runtimes)` [src/server.ts:142]() and used in tool descriptions.

**Timeout Handling**: Default timeout is 30 seconds (30000 ms). When `timeout` expires:
- Normal mode: Process is killed, partial stdout returned as error [src/server.ts:452-485]().
- Background mode (`background: true`): Process detaches, partial stdout returned as success [src/server.ts:452-485]().

**Sources:** [src/server.ts:335-375](), [src/runtime.ts:141-158](), [src/server.ts:452-485]()

## Output Processing and Truncation

### Smart Truncation in PolyglotExecutor

The `executor.execute()` method applies smart truncation to stdout before returning it to the tool handler [src/executor.js](). This prevents massive outputs from consuming the internal buffer.

### Snippet Extraction for Search Results

The `extractSnippet()` function implements context-aware extraction instead of naive truncation [src/server.ts:257-324]():

```mermaid
graph TB
    INPUT["extractSnippet(content, query, maxLen=1500, highlighted?)"]
    
    CHECK1{"content.length <= maxLen?"}
    RETURN1["return content"]
    
    CHECK2{"highlighted provided?"}
    POSITIONS1["positionsFromHighlight(highlighted)<br/>Parse STX/ETX markers"]
    POSITIONS2["indexOf on query terms<br/>fallback strategy"]
    
    MERGE["positions.sort()<br/>Merge overlapping windows<br/>WINDOW = 300 chars"]
    
    EXTRACT["Collect windows until maxLen<br/>Add '...' ellipsis markers"]
    
    INPUT --> CHECK1
    CHECK1 -->|Yes| RETURN1
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| POSITIONS1
    CHECK2 -->|No| POSITIONS2
    POSITIONS1 --> MERGE
    POSITIONS2 --> MERGE
    MERGE --> EXTRACT
```

**Highlight Markers**: FTS5's `highlight()` function wraps matches with STX (`\x02`) and ETX (`\x03`) markers. The `positionsFromHighlight()` function [src/server.ts:227-250]() parses these to find exact match positions.

**Sources:** [src/server.ts:257-324](), [src/server.ts:227-250](), [src/server.ts:219-220]()

## Response Tracking and Statistics

All tool responses pass through `trackResponse()` which updates `sessionStats` [src/server.ts:98-107]():

```typescript
// src/server.ts:98-107
function trackResponse(toolName: string, response: unknown): unknown {
  const r = response as { content: Array<{ type: string; text: string }> };
  if (!r?.content) return response;
  const bytes = r.content.reduce((sum, c) => sum + Buffer.byteLength(c.text || ""), 0);
  sessionStats.calls[toolName] = (sessionStats.calls[toolName] || 0) + 1;
  sessionStats.bytesReturned[toolName] = (sessionStats.bytesReturned[toolName] || 0) + bytes;
  return response;
}
```

**Savings Calculation**: The `ctx_stats` tool computes savings ratio by comparing `bytesIndexed` + `bytesSandboxed` against total processed bytes [src/server.ts:1428-1433]().

**Sources:** [src/server.ts:98-107](), [src/server.ts:1428-1433](), [src/server.ts:389-450]()

## Progressive Throttling (ctx_search)

The `ctx_search` tool implements progressive throttling to prevent context flooding from excessive search calls [src/server.ts:895-913]():

| Window | Calls | Results per Query | Behavior |
|--------|-------|-------------------|----------|
| 0-60s | 1-3 | 2 (or user limit) | Normal operation |
| 0-60s | 4-8 | 1 (forced) | Throttled + warning |
| 0-60s | 9+ | 0 (blocked) | Refuse + demand batching |

**Sources:** [src/server.ts:842-848](), [src/server.ts:895-913]()

## Security Integration

Each execution tool checks deny policies before running code [src/server.ts:121-172]():

### Shell Code Security

```mermaid
graph TB
    INPUT["ctx_execute({language: 'shell', code})"]
    
    CHECK1["checkDenyPolicy(code, 'execute')<br/>src/server.ts:121"]
    POLICIES["readBashPolicies(CLAUDE_PROJECT_DIR)<br/>src/security.ts"]
    EVAL["evaluateCommandDenyOnly(code, policies)"]
    
    DENY{"decision === 'deny'?"}
    ERROR["return trackResponse({<br/>content: 'Command blocked...',<br/>isError: true<br/>})"]
    
    ALLOW["return null<br/>(proceed to execution)"]
    
    INPUT --> CHECK1
    CHECK1 --> POLICIES
    POLICIES --> EVAL
    EVAL --> DENY
    DENY -->|Yes| ERROR
    DENY -->|No| ALLOW
```

**Sources:** [src/server.ts:121-172](), [src/server.ts:670-680](), [src/security.ts:110-142]()

## Lazy Singleton Pattern (ContentStore)

The `ContentStore` instance is created on-demand when any tool first needs it [src/server.ts:49-79]().

**Auto-Indexing**: Every `getStore()` call scans for `*-events.md` files written by the SessionStart hook [src/server.ts:60-73]().

**Sources:** [src/server.ts:49-79](), [src/server.ts:1723-1726]()

## Utility Tools (Meta-Tools)

Three tools delegate to CLI commands or internal analytics [src/server.ts:1623-1709]():

| Tool | Returns | LLM Action Required |
|------|---------|---------------------|
| `ctx_doctor` | `node <pluginRoot>/build/cli.js doctor` | Must execute via Bash/shell_execute |
| `ctx_upgrade` | `node <pluginRoot>/build/cli.js upgrade` | Must execute via Bash/shell_execute |
| `ctx_stats` | Formatted markdown report | Direct display (no execution) |

**Sources:** [src/server.ts:1623-1709](), [src/server.ts:1405-1620]()

---

