<!-- source: DeepWiki mcp.deepwiki.com · repo kalil0321/reverse-api-engineer · page 5 Engineering System · fetched 2026-11-16 -->

# Engineering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chrome-extension/src/shared/capture.ts](chrome-extension/src/shared/capture.ts)
- [src/reverse_api/auto_engineer.py](src/reverse_api/auto_engineer.py)
- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/engineer.py](src/reverse_api/engineer.py)
- [src/reverse_api/opencode_engineer.py](src/reverse_api/opencode_engineer.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



## Purpose and Scope

The Engineering System implements the core reverse engineering logic that transforms HAR files into API client code or OpenAPI specifications. This system provides a multi-tier class hierarchy that enables dual SDK support (Claude and OpenCode) and dual operational modes (standard and auto).

This page covers the overall architecture, class hierarchy, and integration patterns. For detailed documentation of individual engineer implementations, see:
- [BaseEngineer](#5.1) - Abstract base class and common functionality
- [ClaudeEngineer](#5.2) - Claude SDK integration
- [OpenCodeEngineer](#5.3) - OpenCode server integration  
- [Auto Mode Engineers](#5.4) - Browser automation + real-time reverse engineering

For information about browser automation components that work with auto mode engineers, see [Browser System](#6).

## Class Hierarchy and Inheritance Model

The engineering system uses a three-tier inheritance hierarchy that enables progressive specialization:

```mermaid
graph TB
    subgraph "Tier 1: Abstract Base"
        BaseEngineer["BaseEngineer<br/>base_engineer.py"]
    end
    
    subgraph "Tier 2: SDK Integration"
        ClaudeBase["ClaudeEngineer<br/>engineer.py<br/>• Claude Agent SDK<br/>• ClaudeSDKClient<br/>• AssistantMessage/ResultMessage"]
        OpenCodeBase["OpenCodeEngineer<br/>opencode_engineer.py<br/>• httpx AsyncClient<br/>• SSE event streaming<br/>• POST /session/:id/message"]
    end
    
    subgraph "Tier 3: Operational Modes"
        ClaudeStd["ClaudeEngineer<br/>(standard mode)<br/>• Reprocess HAR files<br/>• File operations<br/>• AskUserQuestion tool"]
        OpenCodeStd["OpenCodeEngineer<br/>(standard mode)<br/>• Permission auto-approval<br/>• Event stream parsing<br/>• Tool tracking"]
        ClaudeAuto["ClaudeAutoEngineer<br/>auto_engineer.py<br/>• MCP via SDK options<br/>• npx rae-playwright-mcp<br/>• Browser control"]
        OpenCodeAuto["OpenCodeAutoEngineer<br/>auto_engineer.py<br/>• POST /mcp registration<br/>• DELETE /mcp cleanup<br/>• Dynamic MCP lifecycle"]
    end
    
    BaseEngineer --> ClaudeBase
    BaseEngineer --> OpenCodeBase
    ClaudeBase --> ClaudeStd
    OpenCodeBase --> OpenCodeStd
    ClaudeBase --> ClaudeAuto
    OpenCodeBase --> OpenCodeAuto
```

**Tier 1: Abstract Base** - [`BaseEngineer`](src/reverse_api/base_engineer.py:13-429) defines the interface and common functionality that all engineers must implement. Key responsibilities include file sync management, path resolution, prompt building, and output formatting.

**Tier 2: SDK Integration** - SDK-specific base classes handle communication with AI backends. [`ClaudeEngineer`](src/reverse_api/engineer.py:28-269) uses the Claude Agent SDK with tool execution callbacks, while [`OpenCodeEngineer`](src/reverse_api/opencode_engineer.py:99-544) uses HTTP/SSE for session management and event streaming.

**Tier 3: Operational Modes** - Concrete implementations specialize for either standard mode (reprocessing existing HAR files) or auto mode (browser automation with real-time capture). Auto mode implementations extend their SDK base classes but coordinate with MCP servers for browser control.

Sources: [src/reverse_api/base_engineer.py:1-429](), [src/reverse_api/engineer.py:1-348](), [src/reverse_api/opencode_engineer.py:1-570](), [src/reverse_api/auto_engineer.py:1-580]()

## BaseEngineer Common Functionality

The [`BaseEngineer`](src/reverse_api/base_engineer.py:13-429) abstract class provides SDK-agnostic functionality used by all engineer implementations:

### Initialization and Configuration

```mermaid
graph LR
    Init["__init__<br/>base_engineer.py:16-53"]
    
    Params["Parameters<br/>• run_id<br/>• har_path<br/>• prompt<br/>• model<br/>• output_mode<br/>• output_language<br/>• enable_sync"]
    
    Dirs["Directory Setup<br/>• scripts_dir = get_scripts_dir()<br/>• or docs_dir = get_docs_dir()<br/>• local_scripts_dir (for sync)"]
    
    Components["Component Initialization<br/>• ui = ClaudeUI()<br/>• message_store = MessageStore()<br/>• sync_watcher = FileSyncWatcher()<br/>• usage_metadata = {}"]
    
    Params --> Init
    Init --> Dirs
    Init --> Components
```

The constructor [base_engineer.py:16-53]() accepts parameters that control output generation, sync behavior, and SDK selection. It initializes the appropriate output directory based on `output_mode` (either `scripts_dir` or `docs_dir`), creates UI and message store components, and prepares usage tracking.

Sources: [src/reverse_api/base_engineer.py:16-53]()

### File Synchronization Management

The base class manages optional real-time file synchronization to mirror generated files from the temporary output directory to a local workspace:

| Method | Purpose | Key Actions |
|--------|---------|-------------|
| [`start_sync()`](src/reverse_api/base_engineer.py:54-88) | Initialize and start sync watcher | Generate folder name, get available directory, create `FileSyncWatcher`, register callbacks |
| [`stop_sync()`](src/reverse_api/base_engineer.py:90-98) | Stop sync and cleanup | Call `sync_watcher.stop()`, handle exceptions, reset state |
| [`get_sync_status()`](src/reverse_api/base_engineer.py:100-104) | Query current sync state | Return watcher status dict or None |

The sync mechanism uses [`FileSyncWatcher`](src/reverse_api/sync.py:150-254) from the sync module with debouncing to avoid excessive file operations. Callbacks are registered for sync events and errors, which are displayed via the UI system:

[base_engineer.py:74-78]()
```python
def on_sync(message):
    self.ui.sync_flash(message)

def on_error(message):
    self.ui.sync_error(message)
```

Sources: [src/reverse_api/base_engineer.py:54-104](), [src/reverse_api/sync.py:150-254]()

### Prompt Building System

The [`_build_analysis_prompt()`](src/reverse_api/base_engineer.py:304-424) method constructs comprehensive prompts that guide the LLM through the reverse engineering process:

```mermaid
graph TB
    Build["_build_analysis_prompt()"]
    
    Mode{"output_mode?"}
    
    Docs["_get_docs_instructions()<br/>• OpenAPI 3.0 spec<br/>• Schema inference<br/>• Security schemes<br/>• Tag organization"]
    
    Code["_get_language_instructions()<br/>• Language-specific setup<br/>• Library selection<br/>• Testing requirements<br/>• Error handling"]
    
    Lang{"output_language?"}
    
    Python["Python instructions<br/>• requests library<br/>• Type hints<br/>• Docstrings<br/>• Bot detection handling"]
    
    JS["JavaScript instructions<br/>• ESM modules<br/>• fetch API<br/>• JSDoc comments<br/>• package.json if needed"]
    
    TS["TypeScript instructions<br/>• Strict typing<br/>• Interface definitions<br/>• tsx execution<br/>• package.json required"]
    
    Prompt["Final Prompt<br/>• HAR path<br/>• User prompt<br/>• Output dir<br/>• Tag context<br/>• Iteration hints"]
    
    Build --> Mode
    Mode -->|"docs"| Docs
    Mode -->|"client"| Code
    Code --> Lang
    Lang -->|"python"| Python
    Lang -->|"javascript"| JS
    Lang -->|"typescript"| TS
    Docs --> Prompt
    Python --> Prompt
    JS --> Prompt
    TS --> Prompt
```

The prompt includes:
- **HAR Context**: Path to HAR file and original user prompt [base_engineer.py:318-333]()
- **Mode-Specific Instructions**: Either documentation generation [base_engineer.py:252-302]() or client code generation [base_engineer.py:128-250]()
- **Language-Specific Requirements**: Python uses `requests`, JavaScript uses native `fetch`, TypeScript requires strict typing [base_engineer.py:128-213]()
- **Tag Context**: Information about the run ID, fresh mode, and message history location [base_engineer.py:404-424]()
- **Testing Requirements**: Instructions to test implementation with up to 5 retry attempts [base_engineer.py:234-238]()

Sources: [src/reverse_api/base_engineer.py:106-424]()

### Helper Methods

The base class provides utility methods for output path generation:

| Method | Returns | Purpose |
|--------|---------|---------|
| [`_get_output_extension()`](src/reverse_api/base_engineer.py:106-112) | `".py"`, `".js"`, or `".ts"` | File extension based on `output_language` |
| [`_get_client_filename()`](src/reverse_api/base_engineer.py:114-118) | `"openapi.json"` or `"api_client.{ext}"` | Output filename based on `output_mode` |
| [`_get_run_command()`](src/reverse_api/base_engineer.py:120-126) | `"python api_client.py"`, etc. | Shell command to execute generated client |

Sources: [src/reverse_api/base_engineer.py:106-126]()

## SDK Abstraction: Claude vs OpenCode

The system supports two AI SDK backends with significantly different communication mechanisms:

### Communication Architecture

```mermaid
graph TB
    subgraph "Claude Integration"
        CE["ClaudeEngineer<br/>engineer.py"]
        SDK["ClaudeSDKClient<br/>claude-agent-sdk package"]
        CLI["claude-code CLI<br/>subprocess stdio"]
        
        CE -->|"await client.query()"| SDK
        SDK -->|"stdio transport"| CLI
        CLI -->|"async for message"| SDK
        SDK -->|"AssistantMessage<br/>ResultMessage"| CE
    end
    
    subgraph "OpenCode Integration"
        OE["OpenCodeEngineer<br/>opencode_engineer.py"]
        HTTP["httpx.AsyncClient<br/>base_url: localhost:4096"]
        Server["opencode serve<br/>REST + SSE server"]
        
        OE -->|"POST /session/:id/message"| HTTP
        HTTP -->|"HTTP request"| Server
        Server -->|"SSE: data: {...}"| HTTP
        HTTP -->|"async for line in response.aiter_lines()"| OE
    end
```

**Claude Integration** [engineer.py:156-269]() uses the Claude Agent SDK, which spawns the `claude-code` CLI as a subprocess and communicates via stdio. The SDK handles tool execution, permission management, and message streaming. Engineer receives typed message objects (`AssistantMessage`, `ResultMessage`, `ToolUseBlock`, `ToolResultBlock`).

**OpenCode Integration** [opencode_engineer.py:135-279]() uses direct HTTP calls to a running OpenCode server. The engineer creates sessions via POST requests, sends prompts, and streams events via Server-Sent Events (SSE). Event parsing and tool tracking are implemented manually [opencode_engineer.py:281-544]().

Sources: [src/reverse_api/engineer.py:156-269](), [src/reverse_api/opencode_engineer.py:135-544]()

### Tool Execution Patterns

#### Claude: Declarative Tool Allowlist

[engineer.py:162-177]()
```python
options = ClaudeAgentOptions(
    allowed_tools=[
        "Read", "Write", "Bash", "Glob", "Grep",
        "WebSearch", "WebFetch", "AskUserQuestion",
    ],
    permission_mode="acceptEdits",
    can_use_tool=self._handle_ask_user_question,
    cwd=str(self.scripts_dir.parent.parent),
    model=self.model,
)
```

Claude uses a declarative allowlist with the `can_use_tool` callback for intercepting specific tools like `AskUserQuestion` [engineer.py:31-154](). The callback can modify input parameters or block execution by returning different `behavior` values.

#### OpenCode: Imperative Permission Approval

[opencode_engineer.py:369-394]()
```python
elif event_type == "permission.updated":
    permission_id = properties.get("id")
    # ...
    try:
        perm_response = await client.post(
            f"/session/{self._session_id}/permissions/{permission_id}",
            json={"response": "always"},
        )
```

OpenCode requires explicit approval of permissions via HTTP POST. The engineer auto-approves all permissions by responding with `"always"` to enable autonomous operation [opencode_engineer.py:369-394]().

Sources: [src/reverse_api/engineer.py:31-177](), [src/reverse_api/opencode_engineer.py:369-394]()

### Event Processing Comparison

| Aspect | ClaudeEngineer | OpenCodeEngineer |
|--------|----------------|------------------|
| **Message Loop** | `async for message in client.receive_response()` | `async for line in response.aiter_lines()` |
| **Event Types** | `AssistantMessage`, `ResultMessage`, typed blocks | String events: `"message.part.updated"`, `"session.idle"`, etc. |
| **Tool Detection** | `isinstance(block, ToolUseBlock)` | Parse `event_type == "message.part.updated"` with `part["type"] == "tool"` |
| **Error Handling** | `ResultMessage.is_error` | `event_type == "session.error"` with nested error object |
| **Completion Signal** | `ResultMessage(is_error=False)` | `event_type == "session.idle"` matching session ID |
| **Usage Tracking** | `message.usage` dict | Parse `part["type"] == "step-finish"` for tokens and cost |

Sources: [src/reverse_api/engineer.py:183-268](), [opencode_engineer.py:281-544]()

## Standard Mode vs Auto Mode

The system supports two distinct operational modes that differ in how HAR files are obtained:

### Standard Mode: HAR Reprocessing

```mermaid
sequenceDiagram
    participant CLI
    participant Engineer as "ClaudeEngineer<br/>or OpenCodeEngineer"
    participant HAR as "recording.har<br/>(pre-existing)"
    participant LLM
    participant Output as "api_client.py<br/>or openapi.json"
    
    CLI->>Engineer: run_reverse_engineering(har_path=existing_har)
    Engineer->>Engineer: start_sync() if enabled
    Engineer->>Engineer: _build_analysis_prompt()
    Engineer->>HAR: Read HAR file
    HAR-->>Engineer: Network traffic data
    Engineer->>LLM: Send prompt + HAR analysis request
    
    loop Tool Execution
        LLM->>Engineer: Tool use (Read/Write/Bash)
        Engineer->>Engineer: Execute tool
        Engineer->>Output: Write file
        Engineer->>LLM: Tool result
    end
    
    LLM->>Engineer: Final response
    Engineer->>Engineer: stop_sync()
    Engineer-->>CLI: Result dict with usage
```

In standard mode, the HAR file is provided as input. The engineer's job is purely analysis and code generation. The prompt [base_engineer.py:318-399]() instructs the LLM to:
1. Read and analyze the HAR file
2. Identify authentication patterns
3. Extract request/response patterns
4. Generate client code or documentation
5. Test the implementation (up to 5 attempts)

Sources: [src/reverse_api/engineer.py:276-348](), [src/reverse_api/base_engineer.py:304-424]()

### Auto Mode: Browser + Reverse Engineering

```mermaid
sequenceDiagram
    participant CLI
    participant Engineer as "ClaudeAutoEngineer<br/>or OpenCodeAutoEngineer"
    participant MCP as "rae-playwright-mcp<br/>MCP Server"
    participant Browser as "Playwright Browser"
    participant HAR as "recording.har<br/>(created during run)"
    participant LLM
    participant Output as "api_client.py"
    
    CLI->>Engineer: Create with run_id (no HAR yet)
    Engineer->>Engineer: Calculate expected har_path
    
    alt Claude SDK
        Engineer->>LLM: Query with MCP config in options
        LLM->>MCP: SDK spawns MCP server
    else OpenCode
        Engineer->>MCP: POST /mcp to register server
    end
    
    LLM->>MCP: browser_navigate(url)
    MCP->>Browser: Launch with --run-id flag
    Browser-->>MCP: Network events recorded
    
    loop Browse Phase
        LLM->>MCP: browser_click / browser_type / etc
        MCP->>Browser: Execute action
        LLM->>MCP: browser_network_requests()
        MCP-->>LLM: Current traffic summary
    end
    
    LLM->>MCP: browser_close()
    MCP->>Browser: Close browser
    Browser->>HAR: Save recording.har
    MCP-->>LLM: HAR path returned
    
    LLM->>HAR: Read HAR file
    LLM->>Output: Generate api_client.py
    LLM->>Output: Test implementation
    
    LLM-->>Engineer: Final response
    
    alt OpenCode
        Engineer->>MCP: DELETE /mcp/{name} (cleanup)
    end
    
    Engineer-->>CLI: Result dict with usage
```

Auto mode engineers initialize with a **non-existent HAR path** that will be created by the MCP server [auto_engineer.py:42-55]():

```python
# Calculate expected HAR path - MCP will create it during execution
har_dir = get_har_dir(run_id, output_dir)
har_path = har_dir / "recording.har"
```

The prompt [auto_engineer.py:57-227]() instructs the LLM through a 4-phase workflow:
1. **BROWSE**: Use browser MCP tools to accomplish mission goal
2. **MONITOR**: Periodically call `browser_network_requests()` to observe traffic
3. **CAPTURE**: Call `browser_close()` to save HAR file
4. **REVERSE ENGINEER**: Read HAR and generate production code

Sources: [src/reverse_api/auto_engineer.py:30-366]()

### MCP Integration Differences

#### Claude: Declarative MCP Configuration

[auto_engineer.py:235-260]()
```python
mcp_config = {
    "type": "stdio",
    "command": "npx",
    "args": [
        "rae-playwright-mcp@latest",
        "run-mcp-server",
        "--run-id",
        self.mcp_run_id,
    ],
}

options = ClaudeAgentOptions(
    mcp_servers={"playwright": mcp_config},
    permission_mode="bypassPermissions",
    # ...
)
```

Claude SDK handles MCP server lifecycle automatically. The configuration is passed in `ClaudeAgentOptions`, and the SDK spawns/manages the subprocess.

#### OpenCode: Imperative MCP Lifecycle

[auto_engineer.py:428-455]()
```python
# Manual registration
self.mcp_name = f"playwright-{self._session_id}"
mcp_config = {
    "name": self.mcp_name,
    "config": {
        "type": "local",
        "command": ["npx", "-y", "rae-playwright-mcp@latest", ...],
        "enabled": True,
        "timeout": 30000,
    },
}

mcp_r = await client.post("/mcp", json=mcp_config)
```

OpenCode requires manual registration via `POST /mcp` and cleanup via `DELETE /mcp/{name}` [auto_engineer.py:486-493](). The engineer must track the MCP name and ensure cleanup even if errors occur [auto_engineer.py:570-579]().

Sources: [src/reverse_api/auto_engineer.py:235-260](), [auto_engineer.py:428-493]()

## Integration with Supporting Systems

The engineer classes integrate with several supporting systems to provide complete functionality:

### Pricing Integration

```mermaid
graph LR
    Engineer["ClaudeEngineer<br/>OpenCodeEngineer"]
    
    Usage["usage_metadata<br/>• input_tokens<br/>• output_tokens<br/>• cache_creation_tokens<br/>• cache_read_tokens<br/>• reasoning_tokens"]
    
    Calc["calculate_cost()<br/>pricing.py"]
    
    Fallback["3-Tier Fallback<br/>1. MODEL_PRICING<br/>2. LiteLLM<br/>3. Sonnet 4.5 default"]
    
    Display["UI Display<br/>• Token breakdown<br/>• Cost estimate<br/>• Total USD"]
    
    Engineer --> Usage
    Usage --> Calc
    Calc --> Fallback
    Calc --> Display
```

Both engineers track token usage in the `usage_metadata` dict and calculate costs using [`calculate_cost()`](src/reverse_api/pricing.py:203-244) from the pricing module. The pricing system uses a 3-tier fallback:

1. **Local Pricing DB**: Hardcoded rates for Claude and Gemini models [pricing.py:3-95]()
2. **LiteLLM Integration**: Fallback to LiteLLM's database of 100+ models [pricing.py:127-183]()
3. **Default Rates**: Use Claude Sonnet 4.5 rates if model not found [pricing.py:229-234]()

Claude extracts usage from `message.usage` [engineer.py:186-187](), while OpenCode parses `"step-finish"` events [opencode_engineer.py:509-543]().

Sources: [src/reverse_api/pricing.py:203-244](), [src/reverse_api/engineer.py:225-254](), [src/reverse_api/opencode_engineer.py:509-543]()

### Message Store Integration

All engineers use [`MessageStore`](src/reverse_api/base_engineer.py:46)() to persist conversation history for the `/messages` command:

| Event | Method | Stored Data |
|-------|--------|-------------|
| Prompt sent | `save_prompt(text)` | Full analysis prompt |
| LLM thinking | `save_thinking(text)` | Text blocks from assistant |
| Tool execution | `save_tool_start(name, input)` | Tool name and input parameters |
| Tool result | `save_tool_result(name, is_error, output)` | Execution result or error |
| Final result | `save_result(data)` | Script path, usage metadata |
| Error occurred | `save_error(message)` | Error message |

The message store writes to `{output_dir}/runs/{run_id}/messages.json` and is initialized with the run_id and output_dir [base_engineer.py:46]().

Sources: [src/reverse_api/base_engineer.py:46]()

### UI Integration

Engineers use specialized UI classes for terminal feedback:

- **ClaudeEngineer**: Uses base [`ClaudeUI`](src/reverse_api/base_engineer.py:44)() class
- **OpenCodeEngineer**: Uses specialized [`OpenCodeUI`](src/reverse_api/opencode_engineer.py:119-120)() that extends ClaudeUI with OpenCode-specific displays

Both UI classes provide methods like:
- `header()` - Display run information
- `tool_start()` - Show tool execution
- `tool_result()` - Show tool output
- `thinking()` - Display LLM reasoning (Claude only)
- `update_text()` - Streaming text updates (OpenCode only)
- `success()` - Final success message with paths
- `error()` - Error display

The UI system uses the Rich library for formatted terminal output with colors, spinners, and live displays.

Sources: [src/reverse_api/opencode_engineer.py:119-120]()

## Dispatch Mechanism

The [`run_reverse_engineering()`](src/reverse_api/engineer.py:276-348) function serves as the main entry point that dispatches to the appropriate engineer implementation:

```mermaid
graph TB
    Entry["run_reverse_engineering()<br/>engineer.py:276-348"]
    
    SDK{"sdk parameter?"}
    
    CreateOC["OpenCodeEngineer(<br/>  run_id,<br/>  har_path,<br/>  prompt,<br/>  opencode_provider,<br/>  opencode_model,<br/>  ...)<br/>"]
    
    CreateClaude["ClaudeEngineer(<br/>  run_id,<br/>  har_path,<br/>  prompt,<br/>  model,<br/>  ...)<br/>"]
    
    Sync["engineer.start_sync()<br/>if enable_sync"]
    
    Run["asyncio.run(<br/>  engineer.analyze_and_generate()<br/>)"]
    
    Cleanup["engineer.stop_sync()<br/>(always in finally block)"]
    
    Result["Return result dict<br/>or None"]
    
    Entry --> SDK
    SDK -->|"opencode"| CreateOC
    SDK -->|"claude"| CreateClaude
    CreateOC --> Sync
    CreateClaude --> Sync
    Sync --> Run
    Run --> Cleanup
    Cleanup --> Result
```

The dispatch function:
1. Inspects the `sdk` parameter (`"claude"` or `"opencode"`)
2. Instantiates the appropriate engineer class [engineer.py:303-336]()
3. Starts file sync if enabled [engineer.py:339]()
4. Runs the async `analyze_and_generate()` method [engineer.py:342]()
5. Ensures sync cleanup in finally block [engineer.py:344-345]()

Parameters are passed through to the engineer constructor, including SDK-specific ones like `opencode_provider` and `opencode_model`.

Sources: [src/reverse_api/engineer.py:276-348]()

## Error Handling and Debugging

### OpenCode Error Formatting

OpenCode engineer includes sophisticated error formatting [opencode_engineer.py:30-96]():

```python
def format_error(e: Exception) -> str:
    """Format exception with full details in a pretty, readable format."""
```

The function provides:
- **HTTP Error Context**: Status code, reason phrase, response body (JSON-formatted) [opencode_engineer.py:46-70]()
- **Connection Errors**: Specific messages for connection refused, read errors, timeouts [opencode_engineer.py:72-85]()
- **Debug Mode**: Full traceback when `OPENCODE_DEBUG=1` environment variable is set [opencode_engineer.py:88-94]()

### Debug Logging

OpenCode engineer supports debug logging via environment variable:

[opencode_engineer.py:19-27]()
```python
DEBUG = os.environ.get("OPENCODE_DEBUG", "0") == "1"

def debug_log(msg: str):
    """Print debug message if DEBUG mode is enabled."""
    if DEBUG:
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        print(f"[{ts}] [DEBUG] {msg}")
```

Debug logs track:
- Event stream connections [opencode_engineer.py:288-296]()
- Event types received [opencode_engineer.py:338]()
- Session state changes [opencode_engineer.py:346-367]()
- Permission approvals [opencode_engineer.py:384-394]()
- MCP registration/deregistration [opencode_engineer.py:449-491]()

Sources: [src/reverse_api/opencode_engineer.py:19-96]()

### Authentication Handling

OpenCode engineer supports HTTP Basic Auth for protected servers:

[opencode_engineer.py:125-133]()
```python
self.opencode_password = os.environ.get("OPENCODE_SERVER_PASSWORD")
self.opencode_username = os.environ.get("OPENCODE_SERVER_USERNAME", "opencode")

def _get_auth(self) -> httpx.BasicAuth | None:
    if self.opencode_password:
        return httpx.BasicAuth(self.opencode_username, self.opencode_password)
    return None
```

When 401 errors occur, the engineer displays helpful messages directing users to set the environment variable [opencode_engineer.py:152-159]().

Sources: [src/reverse_api/opencode_engineer.py:125-159]()

---

