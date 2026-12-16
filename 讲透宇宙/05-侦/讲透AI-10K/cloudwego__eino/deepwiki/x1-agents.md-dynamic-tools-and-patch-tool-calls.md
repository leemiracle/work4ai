<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · extra page AGENTS.md, Dynamic Tools and Patch Tool Calls · fetched 2026-11-19 -->

# AGENTS.md, Dynamic Tools and Patch Tool Calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/middlewares/agentsmd/agentsmd.go](adk/middlewares/agentsmd/agentsmd.go)
- [adk/middlewares/agentsmd/agentsmd_generic_test.go](adk/middlewares/agentsmd/agentsmd_generic_test.go)
- [adk/middlewares/agentsmd/agentsmd_test.go](adk/middlewares/agentsmd/agentsmd_test.go)
- [adk/middlewares/agentsmd/loader.go](adk/middlewares/agentsmd/loader.go)
- [adk/middlewares/dynamictool/toolsearch/prompt.go](adk/middlewares/dynamictool/toolsearch/prompt.go)
- [adk/middlewares/dynamictool/toolsearch/toolsearch.go](adk/middlewares/dynamictool/toolsearch/toolsearch.go)
- [adk/middlewares/dynamictool/toolsearch/toolsearch_generic_test.go](adk/middlewares/dynamictool/toolsearch/toolsearch_generic_test.go)
- [adk/middlewares/dynamictool/toolsearch/toolsearch_test.go](adk/middlewares/dynamictool/toolsearch/toolsearch_test.go)
- [adk/middlewares/patchtoolcalls/patchtoolcalls.go](adk/middlewares/patchtoolcalls/patchtoolcalls.go)
- [adk/middlewares/patchtoolcalls/patchtoolcalls_test.go](adk/middlewares/patchtoolcalls/patchtoolcalls_test.go)
- [schema/message_file_id_test.go](schema/message_file_id_test.go)

</details>



This page documents three advanced Agent Development Kit (ADK) middleware packages in Eino:
1. **`agentsmd`**: Automatically loads and injects project instruction files (`AGENTS.md`) into conversation state transiently.
2. **`toolsearch` (`dynamictool`)**: Manages large tool libraries by offering deferred tool discovery via a meta-tool (`tool_search`) and query parsing.
3. **`patchtoolcalls`**: Detects and patches dangling tool calls in conversation history prior to model invocations.

---

## 1. AGENTS.md Context Loading Middleware (`agentsmd`)

The `agentsmd` package provides a middleware that automatically loads `AGENTS.md` (or other instruction documentation files) and injects them into the model input messages. The injection is transient—it is prepended at model call time (`BeforeModelRewriteState`) and is never persisted to the primary conversation state, ensuring it is naturally excluded from context compression and summarization.

### Configuration and File Loading

The middleware behavior is controlled by `Config`, which requires a `Backend` for file access, an ordered list of file paths (`AgentsMDFiles`), and size limits (`AllAgentsMDMaxBytes`, `PerAgentsMDMaxBytes`) [adk/middlewares/agentsmd/agentsmd.go:31-62]().

```go
type Config struct {
	Backend Backend
	AgentsMDFiles []string
	AllAgentsMDMaxBytes int
	PerAgentsMDMaxBytes int
	OnLoadWarning func(filePath string, err error)
}
```

The loader supports recursive `@import` syntax (up to a maximum depth of 5) to include sub-files (`@path/to/file`) [adk/middlewares/agentsmd/loader.go:34-56](). The `Backend` interface defines how files are read:

```go
type Backend interface {
	Read(ctx context.Context, req *ReadRequest) (*FileContent, error)
}
```
If a file does not exist, implementations must return an error wrapping `os.ErrNotExist`, allowing the loader to silently skip missing files or invoke `OnLoadWarning` [adk/middlewares/agentsmd/loader.go:70-77]().

### Transient Injection Flow and Code Entity Mapping

The following diagram bridges the natural language concepts of file loading and transient injection to their precise code entities in `adk/middlewares/agentsmd/`.

```mermaid
graph TD
    A["Model Invocation Event"] --> B["agentsmd.typedMiddleware.BeforeModelRewriteState"]
    B --> C{"hasAgentsMDExtra()?"}
    C -- Yes --> D["Return State Unchanged"]
    C -- No --> E["loaderConfig.load()"]
    E --> F["Backend.Read() & loader.loadFile()"]
    F --> G["agentsmd.typedInsertBeforeFirstUser()"]
    G --> H["makeUserMsgWithExtra()"]
    H --> I["Prepend Synthetic User Message to State"]

    sub: "Sources: adk/middlewares/agentsmd/agentsmd.go:103-122, adk/middlewares/agentsmd/loader.go:122-178"
```

Sources: `adk/middlewares/agentsmd/agentsmd.go:31-122`, `adk/middlewares/agentsmd/loader.go:34-152`

---

## 2. Dynamic Tool Discovery Middleware (`dynamictool/toolsearch`)

When an agent has access to a massive library of tools, passing all tool schemas to the LLM simultaneously can overwhelm context limits. The `toolsearch` middleware solves this by hiding dynamic tools initially and injecting a `tool_search` meta-tool [adk/middlewares/dynamictool/toolsearch/toolsearch.go:100-122]().

### Architecture and Query Modes

The middleware is configured via `Config`, containing a list of `DynamicTools` and a boolean `UseModelToolSearch` flag [adk/middlewares/dynamictool/toolsearch/toolsearch.go:36-50]().

When `BeforeAgent` executes, it appends the `tool_search` meta-tool and all dynamic tools (or handles them via model-native tool search if `UseModelToolSearch` is true) into the runtime context `ChatModelAgentContext` [adk/middlewares/dynamictool/toolsearch/toolsearch.go:137-151]().

The `tool_search` meta-tool supports three query modes:
1. **Keyword search**: Searches tool names and descriptions for space-separated keywords, returning up to 5 ranked results.
2. **Direct selection (`select:<tool_name>`)**: Instantly resolves explicitly named tools or comma-separated lists of tools (e.g., `select:NotebookEdit,Read`) [adk/middlewares/dynamictool/toolsearch/toolsearch_test.go:75-183]().
3. **Required keyword (`+`)**: Filters search results strictly to tools matching a required service prefix (e.g., `+slack send`) [adk/middlewares/dynamictool/toolsearch/toolsearch_test.go:75-183]().

### Discovery and Loading Sequence with Code Entity Mapping

The execution flow associates high-level tool discovery phases with their underlying functions in `adk/middlewares/dynamictool/toolsearch/`.

```mermaid
graph TD
    A["adk.Runner Execution"] --> B["toolsearch.typedMiddleware.BeforeAgent"]
    B --> C["toolsearch.newToolSearchTool()"]
    C --> D["Inject <available-deferred-tools> via ensureReminder()"]
    D --> E["LLM Invokes tool_search Meta-Tool"]
    E --> F["toolsearch.search() parses Query / select: / +prefix"]
    F --> G["Mark Dynamic Tools Available in Context"]
    G --> H["LLM Directly Invokes Discovered tool.BaseTool"]

    sub: "Sources: adk/middlewares/dynamictool/toolsearch/toolsearch.go:137-190, adk/middlewares/dynamictool/toolsearch/toolsearch_test.go:75-183"
```

Sources: `adk/middlewares/dynamictool/toolsearch/toolsearch.go:36-151`, `adk/middlewares/dynamictool/toolsearch/toolsearch_test.go:75-183`, `adk/middlewares/dynamictool/toolsearch/prompt.go:19-86`

---

## 3. Dangling Tool Call Patching Middleware (`patchtoolcalls`)

In multi-turn agent execution, abrupt interruptions, prompt compression, or context truncation can result in an Assistant message containing `ToolCall` blocks that lack matching subsequent `Tool` response messages. LLM APIs consider this malformed and return validation errors. The `patchtoolcalls` middleware automatically scans conversation state before model calls and injects placeholder tool responses for any dangling tool calls [adk/middlewares/patchtoolcalls/patchtoolcalls.go:17-101]().

### Configuration and Result Generators

The middleware accepts a `Config` struct containing custom generators for plain content or EnhancedTool multimodal results [adk/middlewares/patchtoolcalls/patchtoolcalls.go:39-80]().

```go
type Config struct {
	PatchedContentGenerator    func(ctx context.Context, toolName, toolCallID string) (string, error)
	PatchedToolResultGenerator func(ctx context.Context, toolName, toolCallID string, toolArgument *schema.ToolArgument) (*PatchedToolResult, error)
}

type PatchedToolResult struct {
	Content    string
	ToolResult *schema.ToolResult
}
```

### Execution Flow

The `BeforeModelRewriteState` hook inspects the message history (`state.Messages`), bifurcating based on whether the message type is standard `*schema.Message` or `*schema.AgenticMessage` [adk/middlewares/patchtoolcalls/patchtoolcalls.go:116-132]().

```mermaid
graph TD
    A["BeforeModelRewriteState"] --> B{"Message Type"}
    B -- "*schema.Message" --> C["patchtoolcalls.patchToolCallsForMessage()"]
    B -- "*schema.AgenticMessage" --> D["patchtoolcalls.patchToolCallsForAgenticMessage()"]
    C --> E["Iterate state.Messages"]
    D --> E
    E --> F{"Assistant Message with ToolCalls?"}
    F -- Yes --> G{"hasCorrespondingToolMessage() in Subseq History?"}
    G -- No --> H["createPatchedToolMessage() via PatchedToolResultGenerator"]
    H --> I["Append Synthetic Tool Response to History"]
    G -- Yes --> J["Skip"]
    F -- No --> J

    sub: "Sources: adk/middlewares/patchtoolcalls/patchtoolcalls.go:116-190"
```

Sources: `adk/middlewares/patchtoolcalls/patchtoolcalls.go:17-190`

---

