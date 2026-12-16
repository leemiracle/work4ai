<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Tool Calling and Function Execution · fetched 2026-11-19 -->

# Tool Calling and Function Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.test.ts](apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.test.ts)
- [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts](apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts)
- [apps/stage-tamagotchi/src/main/windows/chat/rpc/index.electron.ts](apps/stage-tamagotchi/src/main/windows/chat/rpc/index.electron.ts)
- [apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue](apps/stage-tamagotchi/src/renderer/pages/settings/modules/components/McpServerForm.vue)
- [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.test.ts](apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.test.ts)
- [apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts](apps/stage-tamagotchi/src/renderer/pages/settings/modules/mcp-config.ts)
- [apps/stage-tamagotchi/src/shared/mcp-config.ts](apps/stage-tamagotchi/src/shared/mcp-config.ts)
- [packages/stage-ui/src/stores/mcp-tool-bridge.ts](packages/stage-ui/src/stores/mcp-tool-bridge.ts)
- [packages/stage-ui/src/tools/mcp.test.ts](packages/stage-ui/src/tools/mcp.test.ts)
- [packages/stage-ui/src/tools/mcp.ts](packages/stage-ui/src/tools/mcp.ts)

</details>



## Purpose and Scope

AIRI's tool system enables Large Language Models (LLMs) to execute functions, communicate across agent components, and interact with external systems during chat sessions. This infrastructure spans automatic compatibility discovery, standardized Model Context Protocol (MCP) bridges `[packages/stage-ui/src/tools/mcp.ts:76-79]`, advanced tool resolution pipelines `[packages/stage-ui/src/stores/ai/chat-llm/tool-resolver.ts:154-183]()`, tool-call grouping and payload rendering, automatic card generation for tool results, and multi-step agent execution loops.

Sources: `[packages/stage-ui/src/tools/mcp.ts:1-147]()`, `[packages/stage-ui/src/stores/ai/chat-llm/tool-resolver.ts:1-183]()`

---

## Tool Compatibility Discovery

### Automatic Provider Detection

Not all LLM providers or models support function calling or complex content structures. AIRI discovers tool compatibility at runtime by intercepting streaming errors in chat orchestrators and model driver layers, updating internal caches to optimize future calls.

This detection happens primarily in the chat store modules where errors are captured:
- `isToolRelatedError(err)`: Detects when tool invocation is not supported by the model or provider.
- `isContentArrayRelatedError(err)`: Detects when the model cannot handle content arrays, requiring fallback to plain strings.

This triggers cache invalidation for the associated model key to avoid repeated failed calls.

Title: "Tool Compatibility Discovery Architecture"
```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    NL_START["ChatStreamExecution"]
    NL_CATCH["ErrorInterception"]
  end

  subgraph "CodeEntitySpace"
    START["streamWithStageAdapters()"]
    ATTEMPT["coreAgent.stream() with tools"]
    CATCH["catch(err)"]
    DETECT_TOOL["isToolRelatedError(err)"]
    DETECT_CONTENT["isContentArrayRelatedError(err)"]
    CACHE_TOOL["llmStore.toolsCompatibility.set(key, false)"]
    CACHE_CONTENT["llmStore.contentArrayCompatibility.set(key, false)"]
    RETRY_PLAIN["Retry with plain string content"]
  end

  NL_START --> START
  START --> ATTEMPT
  ATTEMPT --> CATCH
  CATCH --> NL_CATCH
  NL_CATCH --> DETECT_TOOL
  CATCH --> DETECT_TOOL
  CATCH --> DETECT_CONTENT
  DETECT_TOOL -- "true" --> CACHE_TOOL
  DETECT_CONTENT -- "true" --> CACHE_CONTENT
  CACHE_CONTENT --> RETRY_PLAIN
  RETRY_PLAIN --> ATTEMPT
```

Sources: `[packages/stage-ui/src/stores/chat.ts:158-182]()`

---

## MCP Tool Integration and Bridge Architecture

### MCP Tool Runtime Contract

The Model Context Protocol (MCP) facilitates function execution through a generic tool interface. The MCP runtime contract is formalized via the `McpToolRuntime` interface (`[packages/stage-ui/src/tools/mcp.ts:76-79]()`), which defines:

- `listTools(): Promise<McpToolDescriptor[]>` — Lists all available MCP tools with metadata.
- `callTool(payload: McpCallToolPayload): Promise<McpCallToolResult>` — Invokes a tool using a payload containing the tool name and arguments.

### MCP Tool Descriptors and Call Payloads

MCP tool metadata and call envelopes are typed for consistency:

| Interface | Description | Code Pointer |
|-----------|-------------|--------------|
| `McpToolDescriptor` | Metadata including `serverName`, `name` (`serverName::toolName`), description, and input schema. | `[packages/stage-ui/src/tools/mcp.ts:19-25]()` |
| `McpCallToolPayload` | Tool invocation payload containing the tool `name` and optional `arguments` record. | `[packages/stage-ui/src/tools/mcp.ts:40-43]()` |
| `McpCallToolResult` | MCP tool return format including optional `content` blocks, `structuredContent`, `toolResult`, and `isError`. | `[packages/stage-ui/src/tools/mcp.ts:57-62]()` |

### MCP Proxy Tools in `stage-ui`

`createMcpTools(runtime)` (`[packages/stage-ui/src/tools/mcp.ts:90-138]()`) builds proxy tool definitions tying generic MCP runtime calls into the shared UI tool store. Two key built-in tools are exposed:
- `builtIn_mcpListTools`: Lists MCP tools dynamically fetched from the runtime. If the catalog is empty, it returns an explicit instruction message: `'No MCP tools are available. Do not retry discovery during this assistant turn.'` `[packages/stage-ui/src/tools/mcp.ts:98-99]()`. If discovery fails, it returns a structured MCP error result containing the failure reason `[packages/stage-ui/src/tools/mcp.ts:103-108]()`.
- `builtIn_mcpCallTool`: Calls an MCP tool by name (`MCP_CALL_TOOL_NAME = 'builtIn_mcpCallTool'` `[packages/stage-ui/src/tools/mcp.ts:82]()`), accepting JSON-string serialized arguments (`arguments: z.string()`) to satisfy strict schema requirements across providers `[packages/stage-ui/src/tools/mcp.ts:128-135]()`.

In the desktop Electron environment, `createMcpManager()` coordinates sessions using `@modelcontextprotocol/sdk` with `StdioClientTransport` or `StreamableHTTPClientTransport` `[apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:134-148]()`, and registers invokes via `setupChatWindowElectronInvokes()` `[apps/stage-tamagotchi/src/main/windows/chat/rpc/index.electron.ts:32]()`.

Title: "MCP Tool Bridge Architecture"
```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    NL_DISCOVER["DiscoverMCPTools"]
    NL_INVOKE["CallSpecificMCPTool"]
  end

  subgraph "CodeEntitySpace"
    BUILTIN_LIST["tool(builtIn_mcpListTools) [packages/stage-ui/src/tools/mcp.ts:93]"]
    BUILTIN_CALL["tool(builtIn_mcpCallTool) [packages/stage-ui/src/tools/mcp.ts:113]"]
    CREATE_MCP["createMcpTools() [packages/stage-ui/src/tools/mcp.ts:90]"]
  end

  subgraph "MainProcessSpace"
    SETUP_INVOKES["setupChatWindowElectronInvokes() [apps/stage-tamagotchi/src/main/windows/chat/rpc/index.electron.ts:18]"]
    CREATE_MCP_SERVICE["createMcpServersService() [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:32]"]
    MCP_MANAGER["createMcpManager() [apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:191]"]
  end

  NL_DISCOVER --> BUILTIN_LIST
  NL_INVOKE --> BUILTIN_CALL
  BUILTIN_LIST --> CREATE_MCP
  BUILTIN_CALL --> CREATE_MCP
  CREATE_MCP --> CREATE_MCP_SERVICE
  SETUP_INVOKES --> CREATE_MCP_SERVICE
  CREATE_MCP_SERVICE --> MCP_MANAGER
```

Sources: `[packages/stage-ui/src/tools/mcp.ts:1-147]()`, `[apps/stage-tamagotchi/src/main/services/airi/mcp-servers/index.ts:50-191]()`, `[apps/stage-tamagotchi/src/main/windows/chat/rpc/index.electron.ts:18-36]()`

---

## Tool Resolution, Summary, and Merging

### Resolving LLM Tools

`resolveLlmTools(options)` (`[packages/stage-ui/src/stores/ai/chat-llm/tool-resolver.ts:153-183]()`) aggregates tool sources into a unified list supplied to the model request options. The resolution pipeline:
1. Gathers `builtInTools`, `debugTools`, `sparkCommandTools`, `webSearchTools`, `customTools`, and `activeTools` (runtime tools) via asynchronous resolution `[packages/stage-ui/src/stores/ai/chat-llm/tool-resolver.ts:155-168]()`.
2. Applies a reverse-unique-reverse deduplication pass (`uniqBy` from `es-toolkit`) where later active runtime tools or custom tools cleanly override preceding built-ins with colliding names `[packages/stage-ui/src/stores/ai/chat-llm/tool-resolver.ts:170-180]()`.
3. Injects call summary requirements via `withCallSummary` and formats images via `withDescribedImages` if a `describeImage` callback is provided `[packages/stage-ui/src/stores/ai/chat-llm/tool-resolver.ts:179-183]()`.

### Call Summaries and Icons

Every resolved tool is augmented with `call_summary` and `call_icon` parameters. The model writes a short label describing what the call does and up to three Tabler icon names before regular arguments. These fields are stripped prior to tool execution so downstream tool handlers receive clean input parameters matching strict schemas.

Sources: `[packages/stage-ui/src/stores/ai/chat-llm/tool-resolver.ts:1-183]()`, `[packages/stage-ui/src/stores/ai/chat-llm/tool-call-summary.ts:1-111]()`

---

## Tool-Call Grouping, Rendering, and Card Generation

### Grouping and Summarization

When multiple generic tool calls occur consecutively during a conversation turn, AIRI folds them into a single interactive pill via specialized renderer components. Widgets registered in the chat widget registry render specialized result cards (e.g., weather or link previews).

### AI-Driven Tool Card Generation

When a tool call has no built-in widget, tool-card agent flows invoke generation routines using system catalog prompts to synthesize lightweight UI card programs (`ToolCard`) that render the tool output cleanly for human users across multi-window sessions.

Sources: `[packages/stage-ui/src/stores/tool-cards.ts:137-170]()`, `[packages/agents/src/tool-card/index.ts:114-142]()`

---

## Tool-Call Rerun and Multi-step Agentic Patterns

### Execution Pipeline and Rerun Logic

When a chat session executes a function call or tool request, the execution pipeline follows these steps:
1. **Invocation**: The LLM model emits a tool call payload (e.g., calling `builtIn_mcpCallTool` or spark commands).
2. **Execution**: The tool's async `execute()` handler processes arguments and interacts with the target runtime or WebSocket channel `[packages/stage-ui/src/tools/mcp.ts:115-125]()`.
3. **Result Feedback**: The execution result is appended back into the chat message history as a tool-call result message.
4. **Rerun**: The chat orchestrator triggers a rerun with the updated message history, producing the final response or subsequent tool calls.
5. **Multi-step Agentic Loop**: The LLM can chain multiple tool calls in sequence (e.g., calling `builtIn_mcpListTools` first, then using discovered tool names in `builtIn_mcpCallTool`).

Title: "Multi-Step Tool Execution Sequence"
```mermaid
sequenceDiagram
  participant LLM as "LLMModelDriver"
  participant Chat as "ChatOrchestratorStore"
  participant Tool as "createMcpTools() [packages/stage-ui/src/tools/mcp.ts:90]"
  participant MCP as "McpToolRuntime [packages/stage-ui/src/tools/mcp.ts:76]"

  LLM->>Chat: StreamedMessagesWithToolCallPayload
  Chat->>Tool: ExecuteToolCallAsynchronously
  Tool->>MCP: callTool({name,arguments})
  MCP-->>Tool: McpCallToolResult
  Tool-->>Chat: ReturnToolResultMessage
  Chat->>LLM: RerunLLMWithUpdatedContextIncludingToolResult
  LLM-->>Chat: FinalResponseOrNextToolCall
```

Sources: `[packages/stage-ui/src/tools/mcp.ts:90-138]()`, `[packages/stage-ui/src/stores/ai/chat-llm/tool-resolver.ts:154-183]()`

---

# Summary

This section detailed AIRI's tool calling and function execution mechanisms, covering:
- **Compatibility Discovery:** Detecting runtime provider support for function calls and complex content via error interception and caching.
- **MCP Tool Integration:** Decoupling MCP tool discovery and execution through the `McpToolRuntime` contract and proxy tools (`builtIn_mcpListTools`, `builtIn_mcpCallTool`).
- **Tool Resolution & Summarization:** Merging multi-source tool definitions with deduplication and injecting `call_summary` / `call_icon` parameters.
- **Tool Grouping & Cards:** Folding consecutive tool calls into interactive pills and generating dynamic tool cards.
- **Tool Call Rerun Processing:** Feeding tool execution results back into chat history to support multi-step agentic execution loops.

Sources: `[packages/stage-ui/src/tools/mcp.ts:1-147]()`, `[packages/stage-ui/src/stores/ai/chat-llm/tool-resolver.ts:1-183]()`, `[packages/agents/src/tool-card/index.ts:114-142]()`

---

