<!-- source: DeepWiki mcp.deepwiki.com · repo Doriandarko/kimi-writer · page 5 Tools Reference · fetched 2026-11-12 -->

# Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tools/__init__.py
- utils.py

</details>



This page provides comprehensive documentation of the tool system architecture and the three tools available to the Kimi Writing Agent. It covers tool definitions, implementations, parameters, and execution flow. For detailed documentation of individual tool implementations, see subsections [5.1](#5.1) (Project Management), [5.2](#5.2) (File Writing), and [5.3](#5.3) (Context Compression). For information about how tools are executed within the agentic loop, see [4.4](#4.4) (Tool Execution Pipeline).

## Tool System Architecture

The tool system is organized into three distinct layers that separate interface definitions from implementations:

**Definition Layer** ([utils.py:72-135]()): JSON schemas returned by `get_tool_definitions()` that specify available tools, their parameters, and constraints. These schemas are consumed by the kimi-k2-thinking model to understand what capabilities are available.

**Registry Layer** ([tools/__init__.py:1-15]()): The `tools` module exports three implementation functions through `__all__` and provides a mapping via `get_tool_map()` that connects tool names to callable functions.

**Implementation Layer** (tools/*.py): Three separate modules containing the actual tool logic: `create_project_impl`, `write_file_impl`, and `compress_context_impl`.

### Tool Definition and Registration Flow

```mermaid
graph TB
    subgraph "Agent Context"
        MODEL["kimi-k2-thinking model<br/>receives tool schemas"]
        DECISION["Agent decides to call tool<br/>generates tool_calls in response"]
    end
    
    subgraph "Definition Layer (utils.py)"
        GET_DEFS["get_tool_definitions()<br/>utils.py:72-135"]
        SCHEMAS["Tool Schemas:<br/>JSON objects with<br/>name, description, parameters"]
        
        GET_DEFS --> SCHEMAS
    end
    
    subgraph "Registry Layer"
        GET_MAP["get_tool_map()<br/>utils.py:138-151"]
        TOOLMAP["Tool Map Dictionary:<br/>{<br/>  'create_project': create_project_impl,<br/>  'write_file': write_file_impl,<br/>  'compress_context': compress_context_impl<br/>}"]
        
        INIT["tools/__init__.py<br/>__all__ exports"]
        
        GET_MAP --> TOOLMAP
        INIT -.-> GET_MAP
    end
    
    subgraph "Implementation Layer"
        PROJ["create_project_impl<br/>tools/project.py"]
        WRITE["write_file_impl<br/>tools/writer.py"]
        COMP["compress_context_impl<br/>tools/compression.py"]
    end
    
    SCHEMAS --> MODEL
    MODEL --> DECISION
    
    DECISION -.->|"tool_call with name"| TOOLMAP
    
    TOOLMAP --> PROJ
    TOOLMAP --> WRITE
    TOOLMAP --> COMP
    
    PROJ --> RESULT["Tool Result<br/>success/error message"]
    WRITE --> RESULT
    COMP --> RESULT
```

**Sources:** [utils.py:72-151](), [tools/__init__.py:1-15]()

## Tool Catalog

The system provides three tools, each with a specific purpose in the writing workflow:

| Tool Name | Implementation Function | Module | Purpose | Agent Visibility |
|-----------|------------------------|--------|---------|------------------|
| `create_project` | `create_project_impl` | tools/project.py | Creates output folder structure for organizing files | User-callable |
| `write_file` | `write_file_impl` | tools/writer.py | Writes markdown content to files with three modes | User-callable |
| `compress_context` | `compress_context_impl` | tools/compression.py | Summarizes conversation history to reduce tokens | Internal/Auto-triggered |

**Sources:** [utils.py:79-134](), [tools/__init__.py:10-13]()

## Tool Definitions Schema Structure

Each tool definition follows the OpenAI function calling format. The schema structure from `get_tool_definitions()` includes:

```mermaid
graph LR
    DEF["Tool Definition"]
    TYPE["type: 'function'"]
    FUNC["function object"]
    NAME["name: string"]
    DESC["description: string"]
    PARAMS["parameters object"]
    PROPS["properties: {...}"]
    REQ["required: [...]"]
    
    DEF --> TYPE
    DEF --> FUNC
    FUNC --> NAME
    FUNC --> DESC
    FUNC --> PARAMS
    PARAMS --> PROPS
    PARAMS --> REQ
    
    PROPS -.->|"for each parameter"| PROP_NAME["property name"]
    PROP_NAME --> PROP_TYPE["type"]
    PROP_NAME --> PROP_DESC["description"]
    PROP_NAME --> PROP_ENUM["enum (optional)"]
```

**Sources:** [utils.py:79-134]()

## create_project Tool

### Definition

The `create_project` tool is defined with the following schema:

**Name:** `create_project`

**Description:** "Creates a new project folder in the 'output' directory with a sanitized name. This should be called first before writing any files. Only one project can be active at a time."

**Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project_name` | string | Yes | The name for the project folder (will be sanitized for filesystem compatibility) |

**Implementation:** `create_project_impl()` in [tools/project.py]()

### Behavior Summary

- Creates directory structure: `output/{sanitized_project_name}/`
- Sanitizes folder names by removing/replacing filesystem-incompatible characters
- Maintains global state variable `_active_project_folder` for subsequent file operations
- Only one project can be active at a time (subsequent calls overwrite active project)
- Returns success message with folder path or error message

**Sources:** [utils.py:80-95](), [tools/project.py]()

## write_file Tool

### Definition

The `write_file` tool is defined with the following schema:

**Name:** `write_file`

**Description:** "Writes content to a markdown file in the active project folder. Supports three modes: 'create' (creates new file, fails if exists), 'append' (adds content to end of existing file), 'overwrite' (replaces entire file content)."

**Parameters:**
| Parameter | Type | Required | Description | Constraints |
|-----------|------|----------|-------------|-------------|
| `filename` | string | Yes | The name of the markdown file to write | Should end in .md |
| `content` | string | Yes | The content to write to the file | - |
| `mode` | string | Yes | The write mode | enum: ["create", "append", "overwrite"] |

**Implementation:** `write_file_impl()` in [tools/writer.py]()

### Mode Behavior

```mermaid
graph TD
    START["write_file_impl called"]
    CHECK_PROJ{"Active project<br/>folder exists?"}
    CHECK_MODE{"Mode?"}
    
    START --> CHECK_PROJ
    CHECK_PROJ -->|No| ERROR_NO_PROJ["Error: No active project"]
    CHECK_PROJ -->|Yes| CHECK_MODE
    
    CHECK_MODE -->|"create"| CHECK_EXISTS{"File exists?"}
    CHECK_MODE -->|"append"| APPEND["Open file in append mode<br/>Add content to end"]
    CHECK_MODE -->|"overwrite"| OVERWRITE["Open file in write mode<br/>Replace entire content"]
    
    CHECK_EXISTS -->|Yes| ERROR_EXISTS["Error: File already exists"]
    CHECK_EXISTS -->|No| CREATE["Create new file<br/>Write content"]
    
    CREATE --> SUCCESS["Success message<br/>with file path"]
    APPEND --> SUCCESS
    OVERWRITE --> SUCCESS
```

**Sources:** [utils.py:97-121](), [tools/writer.py]()

## compress_context Tool

### Definition

The `compress_context` tool is defined with the following schema:

**Name:** `compress_context`

**Description:** "INTERNAL TOOL - This is automatically called by the system when token limit is approached. You should not call this manually. It compresses the conversation history to save tokens."

**Parameters:** None (empty object)

**Implementation:** `compress_context_impl()` in [tools/compression.py]()

### Special Characteristics

This tool differs from the other two in several important ways:

1. **Auto-triggered:** The main execution loop automatically calls this tool when token count reaches 180,000 (90% of 200K limit) - see [kimi-writer.py:217-232]()

2. **Internal-only:** Marked in the description as "INTERNAL TOOL" to discourage manual agent calls

3. **No parameters:** Unlike other tools, it requires no input arguments

4. **Direct API interaction:** Makes its own calls to the Moonshot API to generate summaries

5. **Modifies message history:** The main loop has special handling that removes old messages after compression - see [kimi-writer.py:327-335]()

**Sources:** [utils.py:123-134](), [tools/compression.py]()

## Tool Execution Flow

The following diagram shows the complete lifecycle of a tool call from the agent's decision to the result being added back to conversation history:

```mermaid
sequenceDiagram
    participant Agent as "kimi-k2-thinking<br/>Agent"
    participant Stream as "Streaming<br/>Response Handler"
    participant Main as "main() Loop<br/>kimi-writer.py"
    participant ToolMap as "get_tool_map()"
    participant Impl as "Tool Implementation<br/>(create_project_impl,<br/>write_file_impl,<br/>compress_context_impl)"
    participant FS as "File System<br/>output/ directory"
    
    Agent->>Stream: "Generate response with<br/>tool_calls field"
    
    Stream->>Main: "Stream chunks with<br/>delta.tool_calls"
    
    Main->>Main: "Accumulate tool_calls<br/>into assistant message"
    
    Main->>Main: "Reconstruct complete<br/>assistant message object"
    
    Main->>Main: "Append assistant message<br/>to messages list"
    
    Main->>Main: "Extract tool_calls from<br/>assistant message"
    
    loop For each tool_call
        Main->>ToolMap: "Get callable for tool name"
        ToolMap-->>Main: "Return implementation function"
        
        Main->>Main: "Parse arguments JSON string"
        
        Main->>Impl: "Call implementation with **arguments"
        
        Impl->>FS: "Perform file operations<br/>(create folder, write file, etc.)"
        FS-->>Impl: "Operation result"
        
        Impl-->>Main: "Return result string"
        
        Main->>Main: "Create tool result message<br/>with tool_call_id"
        
        Main->>Main: "Append tool result to<br/>messages list"
    end
    
    Note over Main: "Special handling if tool is<br/>compress_context:<br/>Remove old messages,<br/>keep only recent context"
    
    Main->>Agent: "Continue to next iteration<br/>with updated messages"
```

**Sources:** [kimi-writer.py:297-359](), [utils.py:138-151]()

## Tool Map Construction

The `get_tool_map()` function creates the runtime mapping between tool names (as strings in tool_calls) and their Python implementations:

```python
# From utils.py:138-151
{
    "create_project": create_project_impl,    # from tools.project
    "write_file": write_file_impl,            # from tools.writer
    "compress_context": compress_context_impl # from tools.compression
}
```

This mapping is queried during tool execution in the main loop at [kimi-writer.py:315-326]() to resolve tool names to callable functions.

**Sources:** [utils.py:138-151](), [tools/__init__.py:6-8]()

## Tool Result Message Format

Tool execution results are wrapped in message objects with role `"tool"` and appended to the conversation history. The structure follows the OpenAI tool result format:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `role` | string | Always "tool" | "tool" |
| `tool_call_id` | string | ID from the tool_call that triggered this result | "call_abc123" |
| `name` | string | Name of the tool that was executed | "write_file" |
| `content` | string | Result message from the implementation | "Successfully created file..." |

These tool result messages provide feedback to the agent about whether operations succeeded or failed, enabling it to adjust its next actions accordingly.

**Sources:** [kimi-writer.py:340-345]()

## Dependencies Between Tools

The tools have specific ordering requirements:

```mermaid
graph LR
    CP["create_project"]
    WF["write_file"]
    CC["compress_context"]
    
    CP -->|"Must be called first"| WF
    WF -.->|"Writes to project folder<br/>created by"| CP
    
    CC -.->|"Independent<br/>no dependencies"| CP
    CC -.->|"Independent<br/>no dependencies"| WF
    
    style CP fill:#f9f9f9
    style WF fill:#f9f9f9
    style CC fill:#f9f9f9
```

**Key Dependency:** `write_file` requires an active project folder created by `create_project`. Calling `write_file` before `create_project` results in an error.

**Independence:** `compress_context` operates on message history and has no dependencies on project or file state.

**Sources:** [utils.py:84](), [utils.py:101](), tools/project.py, tools/writer.py

## Error Handling

Tool implementations return result strings that indicate success or failure. The agent interprets these messages to determine next actions:

**Success Format:**
- `create_project`: "Created project folder at output/{name}"
- `write_file`: "Successfully created/appended to/overwrote file: {path}"
- `compress_context`: "Context compressed. Reduced from X to Y messages..."

**Error Format:**
- `write_file` (no project): "Error: No active project folder. Please create a project first using create_project."
- `write_file` (file exists in create mode): "Error: File {filename} already exists. Use 'append' or 'overwrite' mode to modify it."

Tool implementations do not raise exceptions; they return descriptive error strings that become tool result message content.

**Sources:** [tools/project.py](), [tools/writer.py](), [tools/compression.py]()

---

