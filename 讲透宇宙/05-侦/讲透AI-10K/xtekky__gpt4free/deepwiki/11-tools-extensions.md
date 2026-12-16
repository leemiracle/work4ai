<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 11 Tools & Extensions · fetched 2026-11-19 -->

# Tools & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/audio/MarkItDown.py](g4f/Provider/audio/MarkItDown.py)
- [g4f/client/helper.py](g4f/client/helper.py)
- [g4f/integration/markitdown/__init__.py](g4f/integration/markitdown/__init__.py)
- [g4f/integration/markitdown/_youtube_converter.py](g4f/integration/markitdown/_youtube_converter.py)
- [g4f/mcp/pa_downloader.py](g4f/mcp/pa_downloader.py)
- [g4f/tools/optimize_request.py](g4f/tools/optimize_request.py)
- [g4f/tools/run_tools.py](g4f/tools/run_tools.py)
- [g4f/tools/token_optimizer.py](g4f/tools/token_optimizer.py)

</details>



This document covers the tool orchestration system, CLI, and MCP integration in `g4f` that enhance chat completions with additional capabilities. The tool system provides a middleware layer for web search, file context injection, reasoning extraction, usage tracking, and prompt optimization.

## Tool Orchestration Architecture

The tool orchestration system is implemented in `g4f/tools/run_tools.py`. It intercepts requests, processes tool calls, enriches messages with additional context, and tracks token usage. It handles both native provider tool support and emulated tool execution via prompt injection.

Title: "Tool Orchestration Data Flow"
```mermaid
graph TB
    subgraph "Request Entry Points"
        ChatCompletion["ChatCompletion.create_async()"]
        CLIClient["g4f.cli.client.run_client_args"]
        APIEndpoint["g4f.api.run_api"]
    end
    
    subgraph "Tool Orchestration Layer"
        AsyncIterRunTools["async_iter_run_tools()"]
        IterRunTools["iter_run_tools()"]
        ToolHandler["ToolHandler"]
        ThinkingProcessor["ThinkingProcessor"]
        TokenOptimizer["optimize_messages()"]
    end
    
    subgraph "Tool Types"
        SearchTool["SEARCH tool<br/>do_search()"]
        BucketTool["BUCKET tool<br/>read_bucket()"]
        ContinueTool["CONTINUE tool<br/>append message"]
    end
    
    subgraph "Support Systems"
        WebSearch["Web Search<br/>DuckDuckGo"]
        FileProcessor["File Processor<br/>g4f/tools/files.py"]
        UsageLogger["Usage Logger<br/>.usage/*.jsonl"]
    end
    
    subgraph "Provider Execution"
        ProviderCreate["provider.create_async_generator()"]
        StreamResponse["Stream Response Chunks"]
    end
    
    ChatCompletion --> AsyncIterRunTools
    CLIClient --> IterRunTools
    APIEndpoint --> AsyncIterRunTools
    
    AsyncIterRunTools --> TokenOptimizer
    AsyncIterRunTools --> ToolHandler
    IterRunTools --> ToolHandler
    
    ToolHandler --> SearchTool
    ToolHandler --> BucketTool
    ToolHandler --> ContinueTool
    
    SearchTool --> WebSearch
    BucketTool --> FileProcessor
    
    AsyncIterRunTools --> ProviderCreate
    ProviderCreate --> StreamResponse
    
    StreamResponse --> ThinkingProcessor
    StreamResponse --> UsageLogger
```
Sources: [g4f/tools/run_tools.py:1-415](), [g4f/tools/token_optimizer.py:170-190]()

### ToolHandler Class

The `ToolHandler` class [g4f/tools/run_tools.py:156-230]() processes tool calls embedded in request messages. It defines canonical names for tools in the `TOOL_NAMES` constant [g4f/tools/run_tools.py:132-134]().

| Tool Name | Handler Method | Purpose |
|-----------|----------------|---------|
| `search_tool` | `process_search_tool` | Injects web search results into the prompt via `do_search` [g4f/tools/run_tools.py:175-182](). |
| `bucket_tool` | `process_bucket_tool` | Replaces bucket IDs with file contents using `read_bucket` [g4f/tools/run_tools.py:45](). |

The system differentiates between providers that support native OpenAI-style tool calls (checked via `provider_supports_native_tools` [g4f/tools/run_tools.py:146-153]()) and those requiring emulation.

Sources: [g4f/tools/run_tools.py:117-230]()

For details, see [Tool Orchestration (run_tools)](#11.1).

---

## Web Search Integration

The web search tool integrates DuckDuckGo search results into the conversation context. It is primarily driven by the `do_search` function [g4f/tools/web_search.py:21-54]().

- **Logic**: It calls `CachedSearch.create_async_generator` to retrieve results and prepends them to the user prompt.
- **MCP Tool**: The `WebSearchTool` [g4f/mcp/tools.py:64-122]() wraps this capability for external AI assistants, utilizing `CachedSearch` internally [g4f/mcp/tools.py:99-115]().
- **Citations**: Sources are returned as a `Sources` response object [g4f/providers/response.py:27]() using specific notation [g4f/tools/run_tools.py:128-130]().

Sources: [g4f/tools/web_search.py:1-69](), [g4f/mcp/tools.py:64-122](), [g4f/tools/run_tools.py:113-115]()

For details, see [Web Search Integration](#11.2).

---

## Bucket Tool & File Context

The bucket system allows for file-based context injection. Files are stored in a "bucket" directory determined by `get_bucket_dir` [g4f/tools/run_tools.py:45]().

- **Extraction**: `read_bucket` [g4f/tools/run_tools.py:45]() reads content from the bucket directory.
- **Substitution**: The `ToolHandler` replaces `{"bucket_id": "..."}` patterns in messages with the actual file content [g4f/tools/run_tools.py:185-205]().
- **Instructions**: Specific formatting instructions (`BUCKET_INSTRUCTIONS`) are appended to the prompt when buckets are used [g4f/tools/run_tools.py:128-130]().

Sources: [g4f/tools/run_tools.py:33-205]()

For details, see [Bucket Tool & File Context](#11.3).

---

## Reasoning & Thinking Extraction

The `ThinkingProcessor` handles model outputs containing reasoning tags (e.g., `<think>` tags).

- **Timing**: It calculates thinking duration using `time.time()`.
- **Response**: Reasoning tokens are wrapped in the `Reasoning` class [g4f/providers/response.py:25]().
- **Optimization**: The `optimize_request.py` utility can condense system prompts and tool descriptions to save tokens [g4f/tools/optimize_request.py:33]().

Sources: [g4f/tools/run_tools.py:190-230](), [g4f/tools/optimize_request.py:33-114]()

For details, see [Reasoning & Thinking Extraction](#11.4).

---

## Usage Tracking & Token Optimization

The system tracks token usage and logs it to JSONL files for metrics collection, while leveraging optional plugins like `token-optimizer` to prune redundant context.

- **Calculation**: Tokens are estimated in `async_iter_run_tools`.
- **Response Types**: The `Usage` class [g4f/providers/response.py:28]() standardizes usage reporting across providers.
- **Optimization Logging**: `optimize_messages` returns `saved_tokens` and logs describing what was trimmed [g4f/tools/token_optimizer.py:170-188]().

Sources: [g4f/providers/response.py:28](), [g4f/tools/token_optimizer.py:170-188]()

For details, see [Usage Tracking & Token Optimization](#11.5).

---

## Command Line Interface

The CLI provides entry points for the API server, GUI, and direct chat.

- **Config**: CLI behavior is influenced by `AppConfig` settings such as `AppConfig.disable_custom_api_key` [g4f/Provider/template/OpenaiTemplate.py:95]().
- **Environment**: Configuration is loaded from environment variables via `AppConfig.load_from_env()`.

Sources: [g4f/config.py:13-73](), [g4f/Provider/template/OpenaiTemplate.py:95-112]()

For details, see [Command Line Interface](#11.6).

---

## MCP Server Integration

The Model Context Protocol (MCP) server allows AI assistants to use `gpt4free` capabilities as tools via JSON-RPC.

Title: "MCPServer Component Mapping"
```mermaid
classDiagram
    class MCPServer {
        +tools: dict
        +handle_request(MCPRequest)
        +run()
    }
    class MCPTool {
        <<abstract>>
        +execute(arguments)
    }
    class WebSearchTool {
        +execute()
    }
    class PythonExecuteTool {
        +execute()
    }
    class FileReadTool {
        +execute()
    }

    MCPServer *-- MCPTool
    MCPTool <|-- WebSearchTool
    MCPTool <|-- PythonExecuteTool
    MCPTool <|-- FileReadTool
    
    PythonExecuteTool ..> pa_provider : uses execute_safe_code
    FileReadTool ..> pa_provider : uses get_workspace_dir
```
Sources: [g4f/mcp/server.py:70-185](), [g4f/mcp/tools.py:1-212](), [g4f/mcp/pa_provider.py:74-230]()

- **Server**: `MCPServer` [g4f/mcp/server.py:70-103]() implements JSON-RPC 2.0 handlers for `initialize`, `tools/list`, and `tools/call` [g4f/mcp/server.py:126-176]().
- **Sandbox**: `execute_safe_code` [g4f/mcp/pa_provider.py:185-230]() provides a secure environment for Python execution with a whitelist of `SAFE_MODULES` [g4f/mcp/pa_provider.py:95-177]().
- **Tools**: Includes specialized utilities like `PythonExecuteTool` [g4f/mcp/tools.py:7]() and `ImageGenerationTool` [g4f/mcp/tools.py:123-158]().
- **Workspace**: Files are managed in `~/.g4f/workspace` [g4f/mcp/pa_provider.py:78-82]() via tools like `FileReadTool` and `FileListTool` [g4f/mcp/tools.py:8-11]().

Sources: [g4f/mcp/server.py:70-185](), [g4f/mcp/tools.py:1-212](), [g4f/mcp/pa_provider.py:74-230]()

For details, see [MCP Server Integration](#11.7).

---

