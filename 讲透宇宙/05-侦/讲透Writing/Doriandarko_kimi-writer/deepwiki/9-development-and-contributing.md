<!-- source: DeepWiki mcp.deepwiki.com · repo Doriandarko/kimi-writer · page 9 Development and Contributing · fetched 2026-11-12 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- requirements.txt

</details>



This document provides technical information for developers who want to understand, modify, or contribute to the Kimi Writing Agent codebase. It covers the project structure, architectural organization, code conventions, and how components interconnect. For detailed instructions on setting up a development environment, see [Development Environment Setup](#9.1). For licensing information, see [License](#9.2).

---

## Project Structure Overview

The codebase follows a flat, modular structure with clear separation between the main execution script, utilities, and tool implementations.

### File System Layout

```
kimi-writer/
├── kimi-writer.py          # Main entry point and agentic loop
├── utils.py                # System prompt, tool definitions, token estimation
├── tools/                  # Tool implementations
│   ├── __init__.py         # Tool registry exports
│   ├── project.py          # Project creation and folder management
│   ├── writer.py           # File writing operations
│   └── compression.py      # Context compression and summarization
├── requirements.txt        # Python dependencies
├── env.example            # Environment variable template
├── .gitignore             # Git exclusions
├── LICENSE                # MIT License with attribution
└── output/                # Generated content (ignored by git)
    └── <project_name>/    # Individual project folders
        ├── *.md           # Generated markdown files
        └── .context_summary_*.md  # Recovery files
```

**Sources:** .gitignore:1-44, requirements.txt:1-4, LICENSE:1-33

---

## Architecture Organization

The system is organized into four primary code modules with distinct responsibilities:

### Module Responsibility Map

| Module | Primary Responsibility | Key Exports |
|--------|----------------------|-------------|
| `kimi-writer.py` | Main execution loop, API interaction, iteration control | `main()` |
| `utils.py` | Configuration, tool schemas, system prompt | `get_system_prompt()`, `get_tool_definitions()`, `get_tool_map()`, `estimate_token_count()` |
| `tools/__init__.py` | Tool registry | `write_file_impl`, `create_project_impl`, `compress_context_impl` |
| `tools/project.py` | Project folder management | `create_project_impl()`, `_active_project_folder` |
| `tools/writer.py` | File I/O operations | `write_file_impl()` |
| `tools/compression.py` | Context summarization | `compress_context_impl()` |

**Sources:** kimi-writer.py:1-359, utils.py:1-218, tools/__init__.py:1-5

---

## Module Dependency Graph

This diagram maps the actual code modules and their import relationships:

```mermaid
graph TB
    main["kimi-writer.py<br/>main()"]
    utils["utils.py"]
    tools_init["tools/__init__.py"]
    project["tools/project.py<br/>create_project_impl()"]
    writer["tools/writer.py<br/>write_file_impl()"]
    compress["tools/compression.py<br/>compress_context_impl()"]
    
    openai["openai.OpenAI"]
    dotenv["python-dotenv<br/>load_dotenv()"]
    os["os module"]
    pathlib["pathlib.Path"]
    
    main --> openai
    main --> dotenv
    main --> utils
    main --> tools_init
    
    utils --> openai
    
    tools_init --> project
    tools_init --> writer
    tools_init --> compress
    
    project --> os
    project --> pathlib
    
    writer --> os
    writer --> pathlib
    writer --> project
    
    compress --> openai
    compress --> dotenv
    compress --> os
    compress --> pathlib
    compress --> project
```

**Key Import Relationships:**

- **`kimi-writer.py`** imports from `utils` and `tools/__init__.py` but not individual tool modules
- **`tools/writer.py`** imports `_active_project_folder` from `tools/project.py` (cross-module state dependency)
- **`tools/compression.py`** imports `_active_project_folder` from `tools/project.py` and creates its own OpenAI client
- **`utils.py`** is stateless and provides pure functions for configuration

**Sources:** kimi-writer.py:1-6, utils.py:1-4, tools/__init__.py:1-5, tools/project.py:1-3, tools/writer.py:1-4, tools/compression.py:1-7

---

## Entry Points and Execution Flow

This diagram shows the concrete execution paths from command-line to core functions:

```mermaid
flowchart TD
    cli["Command Line:<br/>python kimi-writer.py [args]"]
    
    main["main()<br/>kimi-writer.py:69-117"]
    
    load_env["load_dotenv()<br/>kimi-writer.py:73"]
    check_key["os.getenv('MOONSHOT_API_KEY')<br/>kimi-writer.py:74-80"]
    
    get_prompt["Get user prompt<br/>kimi-writer.py:85-110"]
    inline["sys.argv[1]<br/>inline prompt"]
    recover["--recover flag<br/>load latest .context_summary_*.md"]
    interactive["input() prompt"]
    
    init_client["OpenAI client init<br/>kimi-writer.py:119-126"]
    
    init_history["messages = []<br/>kimi-writer.py:143"]
    system_prompt["get_system_prompt()<br/>utils.py:9-55"]
    
    loop["Iteration loop<br/>kimi-writer.py:177-359"]
    
    estimate["estimate_token_count()<br/>utils.py:199-218"]
    compress_check["tokens >= 180000?<br/>kimi-writer.py:183-196"]
    
    api_call["client.chat.completions.create()<br/>kimi-writer.py:240-249"]
    stream["Process stream chunks<br/>kimi-writer.py:251-306"]
    
    tool_dispatch["get_tool_map()<br/>utils.py:147-166"]
    tool_exec["tool_implementation(*args)<br/>kimi-writer.py:324-340"]
    
    cli --> main
    main --> load_env
    load_env --> check_key
    check_key --> get_prompt
    
    get_prompt --> inline
    get_prompt --> recover
    get_prompt --> interactive
    
    inline --> init_client
    recover --> init_client
    interactive --> init_client
    
    init_client --> init_history
    init_history --> system_prompt
    system_prompt --> loop
    
    loop --> estimate
    estimate --> compress_check
    compress_check --> api_call
    
    api_call --> stream
    stream --> tool_dispatch
    tool_dispatch --> tool_exec
    tool_exec --> loop
```

**Critical Execution Paths:**

1. **Initialization**: [kimi-writer.py:69-126]() - Load env, check API key, get prompt, create client
2. **Message Setup**: [kimi-writer.py:143-175]() - Initialize history with system prompt and user message
3. **Main Loop**: [kimi-writer.py:177-359]() - Token estimation → API call → streaming → tool execution
4. **Tool Dispatch**: [kimi-writer.py:324-340]() - Maps tool names to implementations via `get_tool_map()`

**Sources:** kimi-writer.py:69-359, utils.py:9-218

---

## Tool System Architecture

Understanding how tools are structured is essential for adding new capabilities or modifying existing ones.

### Tool Definition to Implementation Flow

```mermaid
graph LR
    agent["Agent receives<br/>tool definitions"]
    
    schema["Tool Schema<br/>utils.py:57-144"]
    
    project_def["create_project<br/>utils.py:58-75"]
    write_def["write_file<br/>utils.py:78-105"]
    compress_def["compress_context<br/>utils.py:108-124"]
    
    tool_map["get_tool_map()<br/>utils.py:147-166"]
    
    registry["tools/__init__.py<br/>__all__ list"]
    
    project_impl["create_project_impl<br/>tools/project.py:17-40"]
    write_impl["write_file_impl<br/>tools/writer.py:9-68"]
    compress_impl["compress_context_impl<br/>tools/compression.py:19-130"]
    
    agent --> schema
    schema --> project_def
    schema --> write_def
    schema --> compress_def
    
    agent --> tool_map
    tool_map --> registry
    
    registry --> project_impl
    registry --> write_impl
    registry --> compress_impl
    
    project_def -.->|"name matches"| project_impl
    write_def -.->|"name matches"| write_impl
    compress_def -.->|"name matches"| compress_impl
```

**Tool Implementation Pattern:**

Each tool follows this three-layer structure:

1. **Definition Layer** (`utils.py:57-144`): JSON schema with name, description, parameters
2. **Registry Layer** (`tools/__init__.py:1-5`): Export list that aggregates implementations
3. **Implementation Layer** (`tools/*.py`): Actual function that performs the operation

**Sources:** utils.py:57-166, tools/__init__.py:1-5, tools/project.py:17-40, tools/writer.py:9-68, tools/compression.py:19-130

---

## State Management and Global Variables

The system uses minimal global state, concentrated in specific modules:

### Global State Locations

| Variable | Location | Type | Purpose |
|----------|----------|------|---------|
| `_active_project_folder` | `tools/project.py:14` | `Optional[Path]` | Tracks current project directory |
| `messages` | `kimi-writer.py:143` | `List[dict]` | Conversation history (local to `main()`) |

**State Dependencies:**

```mermaid
graph TD
    project_impl["create_project_impl()<br/>tools/project.py:17-40"]
    write_impl["write_file_impl()<br/>tools/writer.py:9-68"]
    compress_impl["compress_context_impl()<br/>tools/compression.py:19-130"]
    
    state["_active_project_folder<br/>global in tools/project.py"]
    
    project_impl -->|"sets"| state
    write_impl -->|"reads"| state
    compress_impl -->|"reads"| state
```

**Key Insight:** Only `tools/project.py` modifies `_active_project_folder`; other modules read it. This creates a single-writer, multiple-reader pattern that prevents state conflicts.

**Sources:** tools/project.py:14, tools/writer.py:9-68, tools/compression.py:19-130

---

## Message History Structure

The conversation history is the central data structure that flows through the entire system. Understanding its format is crucial for debugging or extending the agent.

### Message Type Hierarchy

```mermaid
graph TD
    messages["messages: List[dict]<br/>kimi-writer.py:143"]
    
    system["System Message<br/>role='system'"]
    user["User Message<br/>role='user'"]
    assistant["Assistant Message<br/>role='assistant'"]
    tool["Tool Result Message<br/>role='tool'"]
    
    content_only["content: str"]
    with_tools["content: str<br/>tool_calls: List[dict]"]
    tool_result["content: str<br/>tool_call_id: str"]
    
    messages --> system
    messages --> user
    messages --> assistant
    messages --> tool
    
    system --> content_only
    user --> content_only
    assistant --> content_only
    assistant --> with_tools
    tool --> tool_result
```

**Message Format Examples:**

```python
# System message (kimi-writer.py:156-160)
{"role": "system", "content": get_system_prompt()}

# User message (kimi-writer.py:163-168)
{"role": "user", "content": "<user_prompt>"}

# Assistant message without tools (kimi-writer.py:308-315)
{
    "role": "assistant",
    "content": "<generated_text>"
}

# Assistant message with tools (kimi-writer.py:308-315)
{
    "role": "assistant",
    "content": "<generated_text>",
    "tool_calls": [...]
}

# Tool result message (kimi-writer.py:342-347)
{
    "role": "tool",
    "tool_call_id": "<id>",
    "name": "<tool_name>",
    "content": "<result>"
}
```

**Sources:** kimi-writer.py:143-359

---

## Token Estimation Flow

The system uses the Moonshot API's tokenization endpoint to estimate token counts accurately:

```mermaid
sequenceDiagram
    participant Loop as "Main Loop"
    participant Estimate as "estimate_token_count()"
    participant API as "Moonshot API"
    participant Check as "Token Check"
    participant Compress as "compress_context_impl()"
    
    Loop->>Estimate: messages history
    Estimate->>Estimate: Convert to OpenAI format
    Estimate->>API: POST /tokenizers/estimate_token_count
    API-->>Estimate: {token_count: N}
    Estimate-->>Loop: token count
    
    Loop->>Check: if tokens >= 180000
    Check->>Compress: Auto-trigger compression
    Compress->>API: Summarize old messages
    API-->>Compress: Summary text
    Compress->>Compress: Replace messages[1:N] with summary
    Compress-->>Loop: Reduced message history
```

**Implementation Details:**

- **Estimation Endpoint**: [utils.py:199-218]() - Uses `/tokenizers/estimate_token_count` with model `kimi-k2-thinking`
- **Threshold Check**: [kimi-writer.py:183-196]() - Auto-compresses at 180,000 tokens (90% of 200K limit)
- **Compression Logic**: [tools/compression.py:19-130]() - Summarizes messages 1 through N-10, preserving system prompt and recent context

**Sources:** utils.py:199-218, kimi-writer.py:183-196, tools/compression.py:19-130

---

## Streaming Response Processing

The agent processes streaming API responses incrementally, accumulating different content types:

### Stream Processing State Machine

```mermaid
stateDiagram-v2
    [*] --> StreamInit: "Start API call"
    
    StreamInit --> ProcessChunk: "Receive delta"
    
    state ProcessChunk {
        [*] --> CheckType
        
        CheckType --> ReasoningChunk: "Has reasoning_content"
        CheckType --> ContentChunk: "Has content"
        CheckType --> ToolChunk: "Has tool_calls"
        
        ReasoningChunk --> Accumulate: "Append to reasoning_content"
        ContentChunk --> Accumulate: "Append to content_text"
        ToolChunk --> BuildTool: "Build tool_calls list"
        
        Accumulate --> [*]
        BuildTool --> [*]
    }
    
    ProcessChunk --> ProcessChunk: "More chunks"
    ProcessChunk --> Reconstruct: "Stream complete"
    
    Reconstruct --> MessageObj: "Build assistant message dict"
    MessageObj --> AppendHistory: "Add to messages list"
    
    AppendHistory --> [*]
```

**Code Locations:**

- **Stream Processing**: [kimi-writer.py:251-306]() - Accumulates `reasoning_content`, `content_text`, `tool_calls`
- **Message Reconstruction**: [kimi-writer.py:308-315]() - Builds complete assistant message from accumulated parts
- **History Update**: [kimi-writer.py:317]() - Appends reconstructed message to `messages` list

**Sources:** kimi-writer.py:251-317

---

## Adding New Tools

To add a new tool to the system:

### Step-by-Step Tool Addition

1. **Create Implementation** in `tools/your_tool.py`:

```python
def your_tool_impl(param1: str, param2: int) -> str:
    """
    Your tool's logic here.
    
    Args:
        param1: Description
        param2: Description
        
    Returns:
        Result string to send back to agent
    """
    # Implementation
    return "Success message"
```

2. **Export from Registry** in `tools/__init__.py`:

```python
__all__ = [
    'write_file_impl',
    'create_project_impl', 
    'compress_context_impl',
    'your_tool_impl',  # Add your tool here
]
```

3. **Add Definition** in `utils.py` within `get_tool_definitions()`:

```python
{
    "type": "function",
    "function": {
        "name": "your_tool",
        "description": "What your tool does",
        "parameters": {
            "type": "object",
            "properties": {
                "param1": {
                    "type": "string",
                    "description": "Param1 description"
                },
                "param2": {
                    "type": "integer",
                    "description": "Param2 description"
                }
            },
            "required": ["param1", "param2"]
        }
    }
}
```

4. **Register in Tool Map** in `utils.py` within `get_tool_map()`:

```python
"your_tool": your_tool_impl,
```

**Important Notes:**

- Tool names in definitions must match keys in `get_tool_map()` exactly
- Tool implementations should return strings (the agent expects text results)
- Avoid side effects in tools beyond their declared purpose
- If your tool needs the active project folder, import `_active_project_folder` from `tools.project`

**Sources:** tools/__init__.py:1-5, utils.py:57-166

---

## File Ignore Patterns

Understanding what files are ignored helps when working with the codebase:

### Ignored Categories

| Pattern | Purpose |
|---------|---------|
| `.env*` | Protects API keys and secrets |
| `__pycache__/`, `*.pyc` | Python bytecode |
| `venv/`, `.venv/` | Virtual environment directories |
| `.vscode/`, `.idea/` | IDE configuration |
| `output/` | Generated content (agent output) |
| `.context_summary_*.md` | Recovery files (also in `output/`) |
| `.DS_Store`, `Thumbs.db` | OS-specific files |

**Critical:** The `output/` directory and `.context_summary_*.md` files are ignored to prevent committing generated content. However, these files are essential for the agent's operation and recovery mechanism.

**Sources:** .gitignore:1-44

---

## Code Conventions

The codebase follows these patterns:

### Naming Conventions

- **Tool implementations**: `<action>_<object>_impl()` (e.g., `write_file_impl`, `create_project_impl`)
- **Tool names in schemas**: `<action>_<object>` (e.g., `write_file`, `create_project`)
- **Utility functions**: `<verb>_<noun>()` (e.g., `get_tool_map`, `estimate_token_count`)
- **Module-level state**: Prefix with underscore (e.g., `_active_project_folder`)

### Function Organization

- **Pure functions** in `utils.py` - No side effects, return values only
- **Stateful operations** in `tools/` modules - Modify filesystem or global state
- **Main logic** in `kimi-writer.py` - Orchestration and control flow

### Error Handling

- Tools return error messages as strings rather than raising exceptions
- Main loop continues even if individual tools fail
- API errors are caught and displayed to user

**Sources:** kimi-writer.py:1-359, utils.py:1-218, tools/project.py:1-40

---

## Dependency Management

The project uses minimal dependencies to reduce complexity:

### Required Packages

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `openai` | `>=1.0.0` | OpenAI-compatible API client |
| `httpx` | `>=0.24.0` | HTTP client (used by openai) |
| `python-dotenv` | `>=1.0.0` | Environment variable loading |

**Installation Methods:**

```bash
# Using pip
pip install -r requirements.txt

# Using uv (faster)
uv pip install -r requirements.txt
```

**Why These Versions:**

- `openai>=1.0.0`: Requires v1.x for streaming and tool calling support
- `httpx>=0.24.0`: Transitive dependency, ensures compatibility
- `python-dotenv>=1.0.0`: Modern API for env loading

**Sources:** requirements.txt:1-4

---

## Configuration Files

### Environment Variables

The system reads configuration from `.env` file:

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `MOONSHOT_API_KEY` | **Yes** | None | Authentication for Moonshot AI |
| `MOONSHOT_BASE_URL` | No | `https://api.moonshot.cn/v1` | API endpoint override |

**Setup Process:**

1. Copy `env.example` to `.env`
2. Add your API key from Moonshot AI dashboard
3. Optionally customize base URL for different regions

**Code Reference:** [kimi-writer.py:73-126]() - Loads environment and initializes client

**Sources:** kimi-writer.py:73-126

---

## Testing and Validation

While the project doesn't include a formal test suite, you can validate changes:

### Manual Testing Checklist

1. **Tool Execution**: Run with inline prompt that exercises each tool
2. **Token Management**: Monitor token counts with verbose output
3. **Recovery**: Interrupt mid-execution and use `--recover` flag
4. **Error Handling**: Test with invalid inputs, missing API key, network failures
5. **File Output**: Verify generated content in `output/` directory

### Example Test Commands

```bash
# Test project creation and writing
python kimi-writer.py "Create a project called test-project and write a short file"

# Test recovery
python kimi-writer.py "Write a long novel" 
# Ctrl+C after some iterations
python kimi-writer.py --recover

# Test interactive mode
python kimi-writer.py
# Enter prompt when prompted
```

**Sources:** kimi-writer.py:69-117

---

## Next Steps

- For detailed environment setup instructions, see [Development Environment Setup](#9.1)
- For licensing and attribution requirements, see [License](#9.2)
- For understanding the core execution loop, see [Main Execution Loop](#4.1)
- For adding or modifying tools, see [Tools Reference](#5)

---

