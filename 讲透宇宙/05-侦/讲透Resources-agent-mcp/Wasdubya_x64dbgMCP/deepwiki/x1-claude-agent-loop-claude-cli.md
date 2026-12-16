<!-- source: DeepWiki mcp.deepwiki.com · repo Wasdubya/x64dbgMCP · extra page Claude Agent Loop (claude_cli) · fetched 2026-11-16 -->

# Claude Agent Loop (claude_cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/x64dbg.py](src/x64dbg.py)

</details>



The `claude_cli` function provides a built-in, stateful agentic loop that integrates the x64dbg MCP tools directly with the Anthropic SDK. This allows users to interact with a debugger using natural language via a command-line interface, where the LLM can autonomously plan and execute sequences of debugger commands to solve complex reverse engineering tasks.

## Overview and Execution

The agent loop is designed to be invoked directly from the terminal. When `src/x64dbg.py` is executed as a script with the `claude` argument, it initializes an Anthropic client and enters a REPL (Read-Eval-Print Loop).

### Invocation
The loop is triggered by the following logic in the script's entry point:
[src/x64dbg.py:1071-1073]()

```bash
# Example invocation
python src/x64dbg.py claude
```

### Data Flow: Natural Language to Tool Execution

The diagram below illustrates how a user prompt travels through the `claude_cli` loop, interacting with the `_get_mcp_tools_registry` to identify available debugger actions.

**Diagram: Claude Agent Control Flow**
```mermaid
graph TD
    User["User Prompt"] --> Loop["claude_cli() Loop"]
    Loop --> History["messages context list"]
    History --> Anthropic["Anthropic API (Claude-3.5-Sonnet)"]
    
    subgraph "Tool Discovery"
        Anthropic -- "Requests Tool List" --> Meta["mcp_list_tools"]
        Meta -- "Reflects" --> Registry["_get_mcp_tools_registry()"]
    end

    Anthropic -- "tool_use (e.g. GetRegisters)" --> Dispatcher["mcp_call_tool"]
    Dispatcher -- "invokes" --> ToolFunc["@mcp.tool function"]
    ToolFunc -- "HTTP GET/POST" --> CPP["C++ Plugin (MCPx64dbg)"]
    
    CPP -- "JSON Response" --> ToolFunc
    ToolFunc -- "Result" --> Dispatcher
    Dispatcher -- "tool_result" --> History
    History -- "Final Answer" --> User
```
Sources: [src/x64dbg.py:79-95](), [src/x64dbg.py:968-1065]()

## Core Components

### The Meta-Tool Pattern
The agent loop does not expose all 40+ x64dbg tools to the Anthropic API simultaneously in the initial system prompt. Instead, it uses a "meta-tool" pattern to keep the context window clean and manageable. Two primary local tools are defined within `claude_cli`:

1.  **`mcp_list_tools`**: Returns a list of all available x64dbg commands by inspecting the global namespace for functions starting with an uppercase letter.
    [src/x64dbg.py:986-989]()
2.  **`mcp_call_tool`**: Acts as a proxy to execute a specific tool by name with provided arguments.
    [src/x64dbg.py:991-995]()

### State Management and Normalization
The loop maintains a `messages` list to provide Claude with the conversation history. Because the Anthropic SDK returns complex Pydantic objects or API response blocks, the loop utilizes `_block_to_dict` to normalize these into standard Python dictionaries for history tracking.

*   **`_block_to_dict(block)`**: Handles conversion of `tool_use` and `text` blocks. It specifically checks for the `model_dump` method (standard in newer Pydantic-based Anthropic SDKs) or manually extracts `id`, `name`, and `input` for tool calls.
    [src/x64dbg.py:150-171]()

### Safety and Guardrails
To prevent infinite loops or runaway API costs, the loop implements a `max_steps` guard (defaulting to 10 iterations per user prompt).
[src/x64dbg.py:1016-1017]()

## Implementation Details

### Function: `claude_cli`
The function initializes the `anthropic.Anthropic` client using the `ANTHROPIC_API_KEY` environment variable. It defines the tool schemas dynamically using `_describe_tool`.

| Step | Action | Code Reference |
| :--- | :--- | :--- |
| 1 | **Initialization** | `client = anthropic.Anthropic()` [src/x64dbg.py:975]() |
| 2 | **Schema Building** | Iterates over `mcp_list_tools` and `mcp_call_tool` to create API-compatible JSON schemas. | [src/x64dbg.py:1003-1011]() |
| 3 | **Input Loop** | Captures user input and appends to `messages`. | [src/x64dbg.py:1015-1021]() |
| 4 | **Agent Reasoning** | Calls `client.messages.create` with `tools` and `messages`. | [src/x64dbg.py:1025-1031]() |
| 5 | **Tool Dispatch** | If `stop_reason == "tool_use"`, it iterates through `content` blocks. | [src/x64dbg.py:1042-1045]() |
| 6 | **Execution** | Calls `_invoke_tool_by_name` via the `mcp_call_tool` logic. | [src/x64dbg.py:1053-1055]() |

Sources: [src/x64dbg.py:968-1065]()

### Tool Reflection and Invocation
The loop relies on two internal helpers to bridge the gap between the LLM's string-based requests and Python's callable functions:

*   **`_get_mcp_tools_registry()`**: Uses `globals()` and `inspect.signature` to find valid tool functions. It filters for functions starting with uppercase letters (e.g., `GetRegisters`, `ReadMemory`).
    [src/x64dbg.py:79-95]()
*   **`_invoke_tool_by_name(name, args)`**: Performs type coercion. Since LLMs often provide arguments as strings, this function attempts to convert values to `int` (handling hex via `int(value, 0)`) or `bool` based on the function's type hints.
    [src/x64dbg.py:119-148]()

**Diagram: Code Entity Mapping**
This diagram shows how the `claude_cli` function maps high-level intent to specific internal helper functions and variables.

```mermaid
graph LR
    subgraph "claude_cli() Context"
        API["anthropic.Anthropic()"]
        MSG["messages: List[Dict]"]
        LOOP["while steps < max_steps"]
    end

    subgraph "Logic Entities"
        DISC["_get_mcp_tools_registry()"]
        DESC["_describe_tool()"]
        INVOKE["_invoke_tool_by_name()"]
        NORM["_block_to_dict()"]
    end

    API -- "Returns blocks" --> NORM
    LOOP -- "Finds tools" --> DISC
    DISC -- "Provides metadata" --> DESC
    LOOP -- "Executes tool_use" --> INVOKE
```
Sources: [src/x64dbg.py:79-171](), [src/x64dbg.py:968-1065]()

## Error Handling
The loop includes robust error handling for API failures and tool execution errors:
*   If a tool is unknown or fails, `_invoke_tool_by_name` returns a dictionary containing an `"error"` key, which is then passed back to Claude as a `tool_result`.
    [src/x64dbg.py:146-147]()
*   Network timeouts for the C++ plugin communication are handled within `safe_get` and `safe_post` (15s and 5s respectively), returning error strings that the agent can interpret to retry or change strategy.
    [src/x64dbg.py:40](), [src/x64dbg.py:61-63]()

Sources: [src/x64dbg.py:29-77](), [src/x64dbg.py:119-148]()

---

