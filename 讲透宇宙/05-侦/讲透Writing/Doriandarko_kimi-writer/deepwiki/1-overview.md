<!-- source: DeepWiki mcp.deepwiki.com · repo Doriandarko/kimi-writer · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document provides a high-level introduction to the Kimi Writing Agent system, explaining its purpose, architecture, and key capabilities. It covers what the system is, how it operates autonomously, and the major components that enable its functionality.

For step-by-step setup instructions, see [Getting Started](#2). For detailed technical architecture, see [Architecture Deep Dive](#4). For specific tool implementations, see [Tools Reference](#5).

**Sources:** [README.md:1-233]()

## What is Kimi Writing Agent

Kimi Writing Agent is an autonomous writing agent powered by Moonshot AI's `kimi-k2-thinking` model. The system enables creative writing projects (novels, books, short story collections) through an agentic loop where the AI plans, executes, and reviews its own work without human intervention.

The agent operates through a command-line interface, executing up to 300 iterations of reasoning and tool use to complete writing tasks. It manages its own context, automatically compressing when approaching token limits, and saves recovery checkpoints for resuming interrupted work.

**Key characteristics:**
- **Autonomous operation**: Plans and executes tasks independently
- **Tool-based interaction**: Uses three specialized tools to create projects and write files
- **Streaming execution**: Real-time visibility into reasoning, content generation, and tool progress
- **Context management**: Automatic compression at 180K tokens (90% of 200K limit)
- **Recovery system**: Checkpoint saves every 50 iterations with timestamp-based recovery

**Sources:** [README.md:1-13](), [README.md:86-112]()

## System Architecture

The following diagram maps the system's entry point and execution flow to actual code entities:

### Main Execution Flow

```mermaid
graph TB
    CLI["Command Line Entry<br/>kimi-writer.py"]
    
    subgraph "Initialization (lines 143-176)"
        ARGS["parse_arguments()"]
        ENV["load_dotenv()"]
        CLIENT["OpenAI client setup<br/>base_url + api_key"]
        RECOVER["load_recovery()"]
        SYSPROMPT["get_system_prompt()"]
    end
    
    subgraph "Main Loop (lines 177-359)"
        MAIN["main() function"]
        HISTORY["messages: List[Dict]"]
        ITER["iteration counter<br/>max 300"]
        
        subgraph "Token Management"
            ESTIMATE["estimate_token_count()<br/>utils.py"]
            CHECK{"tokens >= 180000?"}
            AUTO_COMPRESS["compress_context_impl()<br/>tools/compression.py"]
        end
        
        subgraph "API Interaction"
            STREAM["client.chat.completions.create()<br/>stream=True"]
            ACCUMULATE["Accumulate:<br/>reasoning_content<br/>content_text<br/>tool_calls"]
            RECONSTRUCT["Reconstruct assistant<br/>message object"]
        end
        
        subgraph "Tool Execution"
            TOOLMAP["get_tool_map()<br/>utils.py"]
            DISPATCH["Execute tool_calls"]
            PROJ["create_project_impl()<br/>tools/project.py"]
            WRITE["write_file_impl()<br/>tools/writer.py"]
            RESULT["Tool result messages"]
        end
    end
    
    subgraph "Persistence"
        OUTPUT["output/ directory"]
        SUMMARIES[".context_summary_*.md"]
    end
    
    CLI --> ARGS
    ARGS --> ENV
    ENV --> CLIENT
    ARGS --> RECOVER
    RECOVER --> SUMMARIES
    
    CLIENT --> MAIN
    RECOVER --> MAIN
    SYSPROMPT --> HISTORY
    
    MAIN --> ITER
    ITER --> ESTIMATE
    ESTIMATE --> CHECK
    CHECK -->|"Yes"| AUTO_COMPRESS
    AUTO_COMPRESS --> HISTORY
    CHECK -->|"No"| STREAM
    
    STREAM --> ACCUMULATE
    ACCUMULATE --> RECONSTRUCT
    RECONSTRUCT --> HISTORY
    
    RECONSTRUCT --> TOOLMAP
    TOOLMAP --> DISPATCH
    DISPATCH --> PROJ
    DISPATCH --> WRITE
    PROJ --> RESULT
    WRITE --> RESULT
    RESULT --> HISTORY
    
    HISTORY --> ITER
    
    PROJ --> OUTPUT
    WRITE --> OUTPUT
    AUTO_COMPRESS --> SUMMARIES
```

This diagram shows how the `main()` function in [kimi-writer.py:177-359]() orchestrates the system's execution. The initialization phase sets up the API client and message history, while the main loop continuously estimates tokens, calls the streaming API, processes responses, and executes tools until completion or iteration limit.

**Sources:** [kimi-writer.py:143-359](), [utils.py:1-147]()

## Core Capabilities

The agent provides four primary capabilities, each implemented through specific code components:

| Capability | Implementation | Key Functions | Description |
|------------|----------------|---------------|-------------|
| **Project Creation** | `tools/project.py` | `create_project_impl()` | Creates sanitized project folders under `output/` with global state tracking |
| **File Writing** | `tools/writer.py` | `write_file_impl()` | Writes markdown files with three modes: create, append, overwrite |
| **Context Compression** | `tools/compression.py` | `compress_context_impl()` | Summarizes message history via API call when tokens exceed threshold |
| **Recovery** | `kimi-writer.py` | `load_recovery()`, periodic saves | Loads/saves context summaries with timestamps for session resumption |

### Tool Definitions vs. Implementations

The system maintains separation between tool schemas (what the LLM sees) and implementations (what actually executes):

- **Tool schemas**: Defined in [utils.py:57-144]() via `get_tool_definitions()`, returned as JSON objects describing parameters and constraints
- **Tool map**: Created by [utils.py:146-147]() via `get_tool_map()`, maps tool names to actual Python functions
- **Implementations**: Located in `tools/` directory, imported through [tools/__init__.py:1-4]()

**Sources:** [README.md:88-98](), [tools/__init__.py:1-4](), [utils.py:57-147]()

## Component Relationships

The following diagram shows how major components interact using actual code entities:

### Component Interaction Map

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN["kimi-writer.py::main()"]
    end
    
    subgraph "Configuration"
        ENV[".env file<br/>MOONSHOT_API_KEY<br/>MOONSHOT_BASE_URL"]
        DOTENV["load_dotenv()"]
    end
    
    subgraph "Utilities Module (utils.py)"
        SYSPROMPT["get_system_prompt()<br/>returns: str"]
        TOOLDEF["get_tool_definitions()<br/>returns: List[Dict]"]
        TOOLMAP["get_tool_map()<br/>returns: Dict[str, Callable]"]
        ESTIMATE["estimate_token_count()<br/>messages, client<br/>returns: int"]
    end
    
    subgraph "Tools Module (tools/)"
        INIT["__init__.py<br/>__all__ export list"]
        PROJ_IMPL["project.py::<br/>create_project_impl"]
        WRITE_IMPL["writer.py::<br/>write_file_impl"]
        COMP_IMPL["compression.py::<br/>compress_context_impl"]
        STATE["project.py::<br/>_active_project_folder"]
    end
    
    subgraph "External API"
        CLIENT["OpenAI client instance"]
        API["api.moonshot.ai/v1<br/>kimi-k2-thinking model"]
    end
    
    subgraph "File System"
        OUT["output/<br/>project_name/"]
        FILES["*.md files"]
        CONTEXT[".context_summary_*.md"]
    end
    
    ENV --> DOTENV
    DOTENV --> MAIN
    
    MAIN --> CLIENT
    MAIN --> SYSPROMPT
    MAIN --> TOOLDEF
    MAIN --> TOOLMAP
    MAIN --> ESTIMATE
    
    CLIENT --> API
    
    TOOLMAP --> PROJ_IMPL
    TOOLMAP --> WRITE_IMPL
    TOOLMAP --> COMP_IMPL
    
    INIT --> PROJ_IMPL
    INIT --> WRITE_IMPL
    INIT --> COMP_IMPL
    
    PROJ_IMPL --> STATE
    WRITE_IMPL --> STATE
    
    PROJ_IMPL --> OUT
    WRITE_IMPL --> FILES
    COMP_IMPL --> CONTEXT
    
    ESTIMATE --> API
    COMP_IMPL --> API
    
    CONTEXT -.->|"--recover flag"| MAIN
```

The `main()` function acts as the central orchestrator, using utilities for system configuration and token management, while dispatching tool calls to implementations that modify the file system. The global `_active_project_folder` variable in [tools/project.py:9]() serves as shared state between project creation and file writing operations.

**Sources:** [kimi-writer.py:143-176](), [utils.py:1-147](), [tools/__init__.py:1-4](), [tools/project.py:1-80](), [tools/writer.py:1-68](), [tools/compression.py:1-130]()

## Execution Model

The agent operates through a continuous loop with the following characteristics:

### Iteration Lifecycle

1. **Pre-iteration checks** [kimi-writer.py:217-232]():
   - Token count estimation via `estimate_token_count(messages, client)`
   - Automatic compression trigger at 180,000 tokens (90% of 200K limit)
   - Periodic backup at iteration multiples of 50

2. **API streaming call** [kimi-writer.py:234-290]():
   - Request to `client.chat.completions.create()` with `stream=True`
   - Separate accumulators for `reasoning_content`, `content_text`, and `tool_calls`
   - Real-time display of reasoning (cyan) and content (green)

3. **Message reconstruction** [kimi-writer.py:292-311]():
   - Rebuild complete assistant message from accumulated chunks
   - Append to `messages` list for next iteration

4. **Tool execution** [kimi-writer.py:313-347]():
   - Extract tool calls from assistant message
   - Dispatch to implementations via `tool_map` dictionary
   - Create tool result messages with function name and output
   - Append results to `messages` for agent review

5. **Termination conditions**:
   - Agent sends response without tool calls (task complete)
   - Iteration count reaches 300
   - User interruption (Ctrl+C) saves context via [kimi-writer.py:162-176]()

### Message History Structure

The system maintains conversation state in a `messages` list where each entry is a dictionary with `role` and `content` fields:

```python
# Example message structure
{
    "role": "system",  # or "user", "assistant", "tool"
    "content": "...",
    "tool_calls": [...],  # only for assistant with tools
    "tool_call_id": "...",  # only for tool results
    "name": "..."  # only for tool results
}
```

The history grows linearly during execution, with compression creating a new summarized history when token limits approach. Tool results always include the function name in the `name` field for agent context.

**Sources:** [kimi-writer.py:177-359](), [README.md:99-112]()

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Language** | Python 3.x | Core implementation language |
| **API Client** | `openai>=1.0.0` | OpenAI-compatible API client for Moonshot AI |
| **HTTP** | `httpx>=0.24.0` | Async HTTP client (dependency of openai) |
| **Configuration** | `python-dotenv>=1.0.0` | Environment variable management |
| **LLM Model** | `kimi-k2-thinking` | Moonshot AI reasoning model |
| **API Endpoint** | `https://api.moonshot.ai/v1` | Moonshot AI API base URL |

The system uses OpenAI's Python SDK configured with a custom base URL to communicate with Moonshot AI's API. This allows drop-in compatibility with OpenAI-style API calls while using Moonshot's specialized reasoning model.

**Sources:** [requirements.txt:1-3](), [README.md:209-217](), [kimi-writer.py:147-151]()

## Output Organization

Generated content follows a hierarchical structure:

```
output/
├── project_name_sanitized/          # Created by create_project_impl()
│   ├── chapter_01.md                # Written by write_file_impl()
│   ├── chapter_02.md
│   ├── .context_summary_20250107_143022.md  # Auto-saved by compression
│   └── .context_summary_20250107_145530.md  # Periodic backup
└── another_project/
    └── ...
```

- Project names are sanitized by [tools/project.py:14-33]() to create valid folder names
- Context summaries use hidden file prefix (`.context_summary_`) with timestamp suffix
- All markdown files use UTF-8 encoding with explicit error handling in [tools/writer.py:36-68]()
- The `_active_project_folder` global variable tracks the current working directory

**Sources:** [tools/project.py:35-80](), [tools/writer.py:1-68](), [tools/compression.py:114-130](), [README.md:114-138]()

## Next Steps

- **For setup instructions**: See [Getting Started](#2) for installation, configuration, and first run
- **For conceptual understanding**: See [Core Concepts](#3) for detailed explanations of the agentic loop, tools, and context management
- **For implementation details**: See [Architecture Deep Dive](#4) for line-by-line documentation of core components
- **For tool documentation**: See [Tools Reference](#5) for complete API specifications of each tool

**Sources:** [README.md:1-233]()

---

