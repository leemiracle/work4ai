<!-- source: DeepWiki mcp.deepwiki.com · repo Doriandarko/kimi-writer · page 6 Utilities and Configuration · fetched 2026-11-12 -->

# Utilities and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- env.example
- requirements.txt
- utils.py

</details>



## Purpose and Scope

This page documents the utility functions and configuration files that support the Kimi Writing Agent's operation. The `utils.py` module provides essential services including system prompt generation, tool schema definitions, tool-to-implementation mapping, and token estimation. Configuration files (`env.example`, `requirements.txt`) define the runtime environment and dependencies.

For detailed information about specific utility functions, see:
- System prompt content and writing guidelines: [System Prompt and Writing Guidelines](#6.1)
- Tool definitions and implementation mapping: [Tool Definitions and Schemas](#6.2)
- Token counting implementation: [Token Estimation](#6.3)

For information about how these utilities are consumed by the main execution loop, see [Main Execution Loop](#4.1).

---

## Configuration Files

The system requires two configuration files to establish the runtime environment before any utilities can be used.

### Environment Variables

The `env.example` file serves as a template for the `.env` file that stores API credentials and endpoints:

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `MOONSHOT_API_KEY` | Yes | None | Authentication token for Moonshot AI API |
| `MOONSHOT_BASE_URL` | No | `https://api.moonshot.ai/v1` | Custom API endpoint URL |

The actual `.env` file must be created by copying `env.example` and filling in the API key value. The `python-dotenv` package loads these variables at runtime before the OpenAI client is instantiated.

**Sources:** [env.example:1-10]()

### Python Dependencies

The `requirements.txt` file specifies three runtime dependencies:

```
openai>=1.0.0      # OpenAI-compatible API client for Moonshot AI
httpx>=0.24.0      # HTTP client for token estimation API calls
python-dotenv>=1.0.0  # Environment variable loader
```

These packages can be installed using standard Python package managers:
```bash
pip install -r requirements.txt
# or
uv pip install -r requirements.txt
```

**Sources:** [requirements.txt:1-4]()

---

## Configuration and Utility Flow

**Diagram: Configuration Loading and Utility Initialization**

```mermaid
graph TB
    subgraph "Configuration Files"
        ENV_EX["env.example<br/>(template)"]
        ENV_FILE[".env<br/>MOONSHOT_API_KEY<br/>MOONSHOT_BASE_URL"]
        REQ["requirements.txt<br/>openai, httpx, python-dotenv"]
    end
    
    subgraph "Runtime Initialization"
        DOTENV["python-dotenv<br/>load_dotenv()"]
        VENV["Virtual Environment<br/>Installed Packages"]
    end
    
    subgraph "utils.py Module"
        GET_SYS["get_system_prompt()<br/>Returns agent instructions"]
        GET_TOOLS["get_tool_definitions()<br/>Returns JSON schemas"]
        GET_MAP["get_tool_map()<br/>Returns name→function dict"]
        EST_TOK["estimate_token_count()<br/>Calculates tokens via API"]
    end
    
    subgraph "Main System (kimi-writer.py)"
        INIT["Initialization<br/>lines 69-117"]
        CLIENT["OpenAI Client<br/>Configured with API key"]
        LOOP["Main Execution Loop<br/>lines 177-359"]
    end
    
    ENV_EX -.->|"copy and edit"| ENV_FILE
    REQ --> VENV
    
    ENV_FILE --> DOTENV
    DOTENV --> INIT
    VENV --> INIT
    
    INIT --> CLIENT
    
    GET_SYS --> LOOP
    GET_TOOLS --> LOOP
    GET_MAP --> LOOP
    EST_TOK --> LOOP
    
    CLIENT --> EST_TOK
    CLIENT --> LOOP
```

**Sources:** [env.example:1-10](), [requirements.txt:1-4](), [utils.py:1-194](), [kimi-writer.py:69-117]()

---

## The utils.py Module Structure

The `utils.py` module contains four primary functions that serve distinct purposes in the system architecture:

**Diagram: utils.py Module Functions and Their Consumers**

```mermaid
graph LR
    subgraph "utils.py Functions"
        F1["get_system_prompt()"]
        F2["get_tool_definitions()"]
        F3["get_tool_map()"]
        F4["estimate_token_count()"]
    end
    
    subgraph "Return Types"
        R1["str<br/>(system prompt text)"]
        R2["List[Dict]<br/>(tool JSON schemas)"]
        R3["Dict[str, Callable]<br/>(tool name mappings)"]
        R4["int<br/>(token count)"]
    end
    
    subgraph "Consumers"
        C1["Message History<br/>Initial system message"]
        C2["OpenAI API Call<br/>'tools' parameter"]
        C3["Tool Dispatcher<br/>Execute tool calls"]
        C4["Context Monitor<br/>Token threshold check"]
    end
    
    F1 --> R1
    F2 --> R2
    F3 --> R3
    F4 --> R4
    
    R1 --> C1
    R2 --> C2
    R3 --> C3
    R4 --> C4
```

**Sources:** [utils.py:1-194]()

### Function Overview

| Function | Lines | Returns | Purpose |
|----------|-------|---------|---------|
| `get_system_prompt()` | 154-193 | `str` | Provides agent persona, capabilities, and writing guidelines |
| `get_tool_definitions()` | 72-135 | `List[Dict[str, Any]]` | Returns JSON schemas for all available tools |
| `get_tool_map()` | 138-151 | `Dict[str, Callable]` | Maps tool names to their implementation functions |
| `estimate_token_count()` | 10-69 | `int` | Calculates token usage for message history via API |

---

## Utility Function Details

### get_system_prompt()

This function returns a comprehensive system prompt that defines the agent's behavior, capabilities, and critical writing guidelines. The prompt is structured as a multi-line string containing:

- Agent identity and specialty (creative writing assistant)
- Available capabilities (project creation, file writing, automatic compression)
- Critical writing guidelines (length requirements, completeness standards)
- Best practices (project structure, file naming)
- Workflow steps (understand, create, plan, write, support)

The prompt emphasizes writing substantial, complete content with specific word count targets:
- Short stories: 3,000-10,000 words
- Chapters: 2,000-5,000 words minimum

This prompt is used once during initialization to create the initial system message in the conversation history.

**Sources:** [utils.py:154-193]()

For complete system prompt content and writing guidelines, see [System Prompt and Writing Guidelines](#6.1).

### get_tool_definitions()

This function returns a list of tool definition dictionaries in OpenAI's function calling format. Each definition includes:

```python
{
    "type": "function",
    "function": {
        "name": str,           # Tool name
        "description": str,    # What the tool does
        "parameters": {        # JSON schema for parameters
            "type": "object",
            "properties": {...},
            "required": [...]
        }
    }
}
```

The function defines three tools:

1. **create_project**: Creates output directory with sanitized name
2. **write_file**: Writes markdown with three modes (create/append/overwrite)
3. **compress_context**: Internal tool for context compression (auto-triggered)

These definitions are passed to the OpenAI API in the `tools` parameter, enabling the model to understand available capabilities and generate structured tool calls.

**Sources:** [utils.py:72-135]()

For detailed tool schemas and parameters, see [Tool Definitions and Schemas](#6.2).

### get_tool_map()

This function imports tool implementations from the `tools` package and returns a dictionary mapping tool names to callable functions:

```python
{
    "create_project": create_project_impl,
    "write_file": write_file_impl,
    "compress_context": compress_context_impl
}
```

The main execution loop uses this mapping to dispatch tool calls extracted from assistant messages to their corresponding implementations. This creates a clean separation between tool definitions (what the agent sees) and implementations (what actually executes).

**Sources:** [utils.py:138-151]()

For tool implementation details, see:
- [Project Management Tool](#5.1)
- [File Writing Tool](#5.2)
- [Context Compression Tool](#5.3)

### estimate_token_count()

This function calculates the total token count for a list of messages by calling the Moonshot API's token estimation endpoint. The function:

1. Converts messages to serializable format (handles OpenAI SDK objects and dicts)
2. Cleans messages to include only serializable fields (role, content, name, tool_calls, tool_call_id)
3. Makes POST request to `/tokenizers/estimate-token-count`
4. Returns the `total_tokens` value from the response

The function uses `httpx.Client` for synchronous HTTP requests with a 30-second timeout. This token count is used by the main loop to determine when context compression is needed (at 180K tokens, 90% of the 200K limit).

**Sources:** [utils.py:10-69]()

For token estimation implementation and usage in context management, see [Token Estimation](#6.3).

---

## Utility Function Dependencies and Data Flow

**Diagram: Utility Functions in Main Execution Context**

```mermaid
graph TB
    subgraph "Initialization (kimi-writer.py:69-117)"
        LOAD_ENV["load_dotenv()<br/>Load .env file"]
        GET_KEY["os.getenv('MOONSHOT_API_KEY')"]
        GET_URL["os.getenv('MOONSHOT_BASE_URL')"]
        CREATE_CLIENT["OpenAI()<br/>Initialize API client"]
    end
    
    subgraph "Message History Setup (lines 143-159)"
        GET_SYS_CALL["get_system_prompt()"]
        INIT_MSG["Initial system message<br/>{'role': 'system', 'content': prompt}"]
        ADD_USER["Append user message<br/>{'role': 'user', 'content': task}"]
    end
    
    subgraph "Main Loop (lines 177-359)"
        EST_TOK_CALL["estimate_token_count()<br/>Check current tokens"]
        TOKEN_CHECK{">= 180K tokens?"}
        GET_TOOLS_CALL["get_tool_definitions()<br/>Get tool schemas"]
        API_CALL["client.chat.completions.create()<br/>streaming=True, tools=schemas"]
        EXTRACT_TOOLS["Extract tool_calls from<br/>assistant message"]
        GET_MAP_CALL["get_tool_map()<br/>Get name→function mapping"]
        DISPATCH"Dispatch: tool_map[name"]
    end
    
    LOAD_ENV --> GET_KEY
    LOAD_ENV --> GET_URL
    GET_KEY --> CREATE_CLIENT
    GET_URL --> CREATE_CLIENT
    
    GET_SYS_CALL --> INIT_MSG
    INIT_MSG --> ADD_USER
    
    ADD_USER --> EST_TOK_CALL
    EST_TOK_CALL --> TOKEN_CHECK
    TOKEN_CHECK -->|"No"| GET_TOOLS_CALL
    TOKEN_CHECK -->|"Yes"| AUTO_COMPRESS["Auto-trigger compress_context"]
    AUTO_COMPRESS --> GET_TOOLS_CALL
    
    GET_TOOLS_CALL --> API_CALL
    API_CALL --> EXTRACT_TOOLS
    EXTRACT_TOOLS --> GET_MAP_CALL
    GET_MAP_CALL --> DISPATCH
    
    CREATE_CLIENT -.->|"used by"| EST_TOK_CALL
    CREATE_CLIENT -.->|"used by"| API_CALL
```

**Sources:** [kimi-writer.py:69-117, 143-159, 177-359](), [utils.py:10-69, 72-135, 138-151, 154-193]()

---

## Configuration Best Practices

### Environment Variable Management

1. **Never commit `.env` files**: The actual API key should remain in `.env` which is gitignored
2. **Use env.example as template**: Keep `env.example` updated when new variables are added
3. **Validate required variables**: The main script checks for `MOONSHOT_API_KEY` presence and exits with error if missing
4. **Optional base URL**: Only override `MOONSHOT_BASE_URL` if using a custom endpoint

### Dependency Management

1. **Use virtual environments**: Isolate dependencies per project using `venv` or `uv`
2. **Pin minimum versions**: The `>=` syntax allows compatible upgrades while ensuring minimum functionality
3. **Single source of truth**: All runtime dependencies are listed in `requirements.txt`

### Utility Function Usage

1. **Import once**: Import utility functions at module level, not inside loops
2. **Cache results**: System prompt and tool definitions don't change; fetch once at initialization
3. **Handle errors**: Token estimation can fail if API is unreachable; consider implementing retry logic
4. **Respect tool map**: Never call tool implementations directly; always use the tool map for dispatching

**Sources:** [env.example:1-10](), [requirements.txt:1-4](), [utils.py:1-194](), [kimi-writer.py:69-117]()

---

## Utility Module Architecture Summary

The `utils.py` module serves as the configuration and definition layer between the main execution system and external services. Its four functions provide:

1. **Agent behavior specification** via `get_system_prompt()`
2. **Tool capability advertisement** via `get_tool_definitions()`
3. **Tool execution routing** via `get_tool_map()`
4. **Token usage monitoring** via `estimate_token_count()`

These utilities are stateless and side-effect-free (except for `estimate_token_count()` which makes an HTTP request). This design enables clean separation of concerns where the main loop orchestrates agent behavior without needing to know implementation details of tools or token calculation.

**Sources:** [utils.py:1-194]()

---

