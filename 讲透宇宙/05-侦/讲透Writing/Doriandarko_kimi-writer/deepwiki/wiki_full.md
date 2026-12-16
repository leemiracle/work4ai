# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- env.example
- requirements.txt

</details>



This document guides you through the initial setup of the Kimi Writing Agent, from installing dependencies to running your first autonomous writing task. It covers the essential steps to get the system operational on your machine.

For detailed information about specific setup steps, see:
- Installation details: [Installation and Dependencies](#2.1)
- Environment configuration: [Environment Configuration](#2.2)
- Execution options: [Running the Agent](#2.3)

For understanding how the system works internally, see [Core Concepts](#3).

**Sources:** README.md:15-85

---

## Prerequisites

Before installing the Kimi Writing Agent, ensure you have:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | 3.8+ | Runtime environment |
| API Key | - | Moonshot AI API key from https://platform.moonshot.cn/ |
| Internet Connection | - | API calls to `api.moonshot.ai` |

**Recommended:** Install [uv](https://github.com/astral-sh/uv) for faster package management:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Sources:** README.md:17-24

---

## Quick Setup Overview

The setup process involves three configuration files and one initialization step:

### Setup Flow Diagram

```mermaid
graph LR
    subgraph "Repository Files"
        REQ["requirements.txt<br/>3 dependencies"]
        ENV_EX["env.example<br/>Template"]
    end
    
    subgraph "User Creates"
        VENV["Virtual Environment<br/>(optional)"]
        ENV[".env file<br/>MOONSHOT_API_KEY"]
    end
    
    subgraph "Installation Commands"
        UV["uv pip install -r requirements.txt"]
        PIP["pip install -r requirements.txt"]
    end
    
    subgraph "Runtime Dependencies"
        OPENAI["openai >= 1.0.0"]
        HTTPX["httpx >= 0.24.0"]
        DOTENV["python-dotenv >= 1.0.0"]
    end
    
    subgraph "Verification"
        CHECK["python kimi-writer.py<br/>(should prompt for input)"]
    end
    
    REQ --> UV
    REQ --> PIP
    
    UV --> OPENAI
    UV --> HTTPX
    UV --> DOTENV
    
    PIP --> OPENAI
    PIP --> HTTPX
    PIP --> DOTENV
    
    ENV_EX -.->|"copy template"| ENV
    
    ENV --> CHECK
    OPENAI --> CHECK
    HTTPX --> CHECK
    DOTENV --> CHECK
```

**Sources:** README.md:15-57, requirements.txt:1-4, env.example:1-10

### Setup Steps Summary

1. **Install Dependencies** (see [Installation and Dependencies](#2.1))
   ```bash
   uv pip install -r requirements.txt
   # or: pip install -r requirements.txt
   ```

2. **Configure API Key** (see [Environment Configuration](#2.2))
   ```bash
   cp env.example .env
   # Edit .env and add: MOONSHOT_API_KEY=your-api-key-here
   ```

3. **Run the Agent** (see [Running the Agent](#2.3))
   ```bash
   python kimi-writer.py "Your writing prompt here"
   ```

**Sources:** README.md:26-57

---

## First Run Walkthrough

After completing setup, verify the installation with a simple test:

```bash
# Interactive mode (will prompt for input)
python kimi-writer.py

# The agent will display:
# Enter your prompt: _
```

Enter a simple prompt to test:
```
Enter your prompt: Write a short poem about artificial intelligence
```

### Expected Output

You should see streaming output organized into sections:

```
=== Iteration 1/300 ===
Current tokens: 1,234/200,000 (0.6%)

[Reasoning]
I'll create a project for this poem and write it to a file...

[Content]
In circuits deep where logic flows...

[Tools] Calling: create_project
[Tools] Result: Project folder created: output/ai_poem_20250107_143022

[Tools] Calling: write_file
[Tools] Result: File created: ai_poem.md (245 bytes)
```

The agent will continue iterations until it completes the task (no more tool calls needed).

**Sources:** README.md:60-77, kimi-writer.py:177-232

---

## Execution Modes

The `kimi-writer.py` script supports three distinct execution modes, each triggering different initialization logic:

### Execution Modes Diagram

```mermaid
graph TB
    subgraph "Command Line Arguments"
        CMD1["python kimi-writer.py 'prompt'"]
        CMD2["python kimi-writer.py"]
        CMD3["python kimi-writer.py --recover file.md"]
    end
    
    subgraph "Argument Parsing"
        PARSER["argparse.ArgumentParser"]
        PROMPT_ARG["args.prompt<br/>(positional)"]
        RECOVER_ARG["args.recover<br/>(--recover flag)"]
    end
    
    subgraph "Mode Selection Logic"
        CHECK_RECOVER{"args.recover<br/>is set?"}
        CHECK_PROMPT{"args.prompt<br/>is set?"}
        INPUT_PROMPT["input()<br/>Interactive prompt"]
    end
    
    subgraph "Initial Message Construction"
        FRESH["User message:<br/>args.prompt text"]
        INTERACTIVE["User message:<br/>input() text"]
        RECOVERY["Load from file:<br/>context_summary"]
    end
    
    subgraph "Message History Initialization"
        SYSPROMPT["System prompt<br/>from get_system_prompt()"]
        HISTORY["messages = []"]
    end
    
    CMD1 --> PARSER
    CMD2 --> PARSER
    CMD3 --> PARSER
    
    PARSER --> PROMPT_ARG
    PARSER --> RECOVER_ARG
    
    PROMPT_ARG --> CHECK_RECOVER
    RECOVER_ARG --> CHECK_RECOVER
    
    CHECK_RECOVER -->|"Yes"| RECOVERY
    CHECK_RECOVER -->|"No"| CHECK_PROMPT
    
    CHECK_PROMPT -->|"Yes"| FRESH
    CHECK_PROMPT -->|"No"| INPUT_PROMPT
    INPUT_PROMPT --> INTERACTIVE
    
    SYSPROMPT --> HISTORY
    FRESH --> HISTORY
    INTERACTIVE --> HISTORY
    RECOVERY --> HISTORY
```

**Sources:** kimi-writer.py:69-117

### Mode Details

| Mode | Command Syntax | Code Reference | Use Case |
|------|----------------|----------------|----------|
| **Inline Prompt** | `python kimi-writer.py "prompt text"` | [kimi-writer.py:69-72]() | Quick tasks, automation scripts |
| **Interactive** | `python kimi-writer.py` | [kimi-writer.py:73-77]() | Manual operation, experimental prompts |
| **Recovery** | `python kimi-writer.py --recover path/to/file.md` | [kimi-writer.py:78-117]() | Resume interrupted work |

**Sources:** README.md:60-84, kimi-writer.py:69-117

---

## Configuration Files Reference

The system relies on specific files for configuration and dependencies:

| File | Purpose | Required | Format |
|------|---------|----------|--------|
| `requirements.txt` | Python dependencies | Yes | pip format |
| `.env` | API credentials | Yes | KEY=value pairs |
| `env.example` | Configuration template | No | Template for `.env` |

### Dependency Loading Flow

```mermaid
graph LR
    subgraph "Configuration Files"
        ENV[".env<br/>MOONSHOT_API_KEY<br/>MOONSHOT_BASE_URL"]
        REQ["requirements.txt<br/>openai<br/>httpx<br/>python-dotenv"]
    end
    
    subgraph "Runtime Loading"
        DOTENV["load_dotenv()"]
        GETENV["os.getenv()"]
    end
    
    subgraph "kimi-writer.py Initialization"
        CLIENT_INIT["OpenAI() constructor"]
        API_KEY["api_key parameter"]
        BASE_URL["base_url parameter"]
    end
    
    subgraph "API Configuration"
        CLIENT["OpenAI client instance"]
        MODEL["model='kimi-k2-thinking'"]
    end
    
    REQ -.->|"pip install"| DOTENV
    ENV --> DOTENV
    DOTENV --> GETENV
    
    GETENV -->|"MOONSHOT_API_KEY"| API_KEY
    GETENV -->|"MOONSHOT_BASE_URL"| BASE_URL
    
    API_KEY --> CLIENT_INIT
    BASE_URL --> CLIENT_INIT
    
    CLIENT_INIT --> CLIENT
    CLIENT --> MODEL
```

**Sources:** kimi-writer.py:46-67, requirements.txt:1-4, env.example:1-10

---

## Verification Checklist

After setup, verify each component:

### 1. Dependencies Installed
```bash
python -c "import openai, httpx, dotenv; print('✓ All dependencies installed')"
```

### 2. Environment Variables Loaded
```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('✓ API key found' if os.getenv('MOONSHOT_API_KEY') else '✗ API key missing')"
```

### 3. Agent Executable
```bash
python kimi-writer.py --help
# Should display usage information
```

### 4. API Connection
Run a minimal task to verify API connectivity:
```bash
python kimi-writer.py "Write a haiku"
```

Expected: The agent creates a project folder and writes content without authentication errors.

**Sources:** README.md:187-208

---

## Output Directory Structure

On first successful run, the agent creates the following structure:

```
kimi-writer/
├── output/                          # Created on first project
│   └── [project_name]/              # Created by create_project tool
│       ├── [content_files].md       # Written by write_file tool
│       └── .context_summary_*.md    # Auto-saved every 50 iterations
```

The `output/` directory is automatically created when the agent calls the `create_project` tool for the first time.

**Sources:** README.md:114-138, tools/project.py

---

## Troubleshooting Common Setup Issues

### "MOONSHOT_API_KEY environment variable not set"

**Cause:** The `.env` file is missing or not in the project root directory.

**Solution:**
```bash
# Verify .env exists in project root
ls -la .env

# If missing, create from template
cp env.example .env

# Edit and add your key
# .env should contain: MOONSHOT_API_KEY=your-actual-key
```

**Code Reference:** [kimi-writer.py:48-51]() - environment variable loading

**Sources:** README.md:189-199

### "ModuleNotFoundError: No module named 'openai'"

**Cause:** Dependencies not installed or wrong Python environment active.

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or with uv
uv pip install -r requirements.txt

# Verify installation
pip list | grep -E "openai|httpx|python-dotenv"
```

**Sources:** requirements.txt:1-4, README.md:26-38

### "401 Unauthorized" API Errors

**Cause:** Invalid or incorrectly formatted API key.

**Solution:**
1. Verify API key at https://platform.moonshot.cn/
2. Check for extra spaces or quotes in `.env`:
   ```bash
   # Correct format (no quotes, no spaces)
   MOONSHOT_API_KEY=sk-abcd1234...
   
   # Incorrect formats
   MOONSHOT_API_KEY="sk-abcd1234..."  # No quotes
   MOONSHOT_API_KEY = sk-abcd1234...   # No spaces around =
   ```

**Sources:** README.md:195-199

---

## Next Steps

After successful setup:

1. **Understand the System**: Read [Core Concepts](#3) to learn how the agentic loop, tools, and context management work
2. **Explore Tools**: See [Tools System](#3.2) for details on available capabilities
3. **Learn Recovery**: Review [Recovery and Persistence](#3.4) for handling long-running tasks
4. **Advanced Usage**: Check [Advanced Usage](#8) for monitoring, debugging, and best practices

**Sources:** README.md:1-233

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



## Purpose and Scope

This page details the Python packages required by the Kimi Writing Agent and provides instructions for installing them using either `uv` or `pip`. For configuring API keys and environment variables after installation, see [Environment Configuration](#2.2). For running the agent after setup, see [Running the Agent](#2.3).

---

## Required Python Packages

The Kimi Writing Agent requires three Python packages, specified in [requirements.txt:1-3](). These dependencies provide API communication, HTTP transport, and environment variable management.

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `openai` | `>=1.0.0` | OpenAI-compatible client for communicating with Moonshot AI's kimi-k2-thinking model |
| `httpx` | `>=0.24.0` | HTTP client library used by the OpenAI client for API requests |
| `python-dotenv` | `>=1.0.0` | Loads environment variables from `.env` file into runtime environment |

**Sources:** [requirements.txt:1-3]()

---

## Package Installation Methods

The system supports two installation approaches: `uv` (recommended) and traditional `pip`.

### Using uv (Recommended)

`uv` is a fast Python package manager that provides significantly faster installation times compared to pip. The README recommends this approach.

**Installation of uv:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Installing dependencies:**

```bash
uv pip install -r requirements.txt
```

This command reads [requirements.txt:1-3]() and installs all three packages with their specified version constraints.

**Sources:** [README.md:19-33]()

### Using pip

Standard Python package installation using pip is fully supported:

```bash
pip install -r requirements.txt
```

This provides identical functionality to the `uv` method but may take longer to resolve and install dependencies.

**Sources:** [README.md:35-38]()

---

## Dependency Architecture

The following diagram illustrates how each Python dependency supports specific system components:

**Diagram: Dependency Usage in System Components**

```mermaid
graph TB
    subgraph "requirements.txt"
        OPENAI["openai>=1.0.0"]
        HTTPX["httpx>=0.24.0"]
        DOTENV["python-dotenv>=1.0.0"]
    end
    
    subgraph "kimi-writer.py"
        MAIN["main() function<br/>Line 177-359"]
        CLIENT["OpenAI client instance<br/>Line 133"]
        LOAD_ENV["load_dotenv()<br/>Line 85"]
        API_CALL["client.chat.completions.create()<br/>Line 244-250"]
        STREAM["Streaming response<br/>Line 251-302"]
    end
    
    subgraph "utils.py"
        TOKEN_EST["estimate_token_count()<br/>Line 145-184"]
        TOKEN_API["openai.OpenAI instance<br/>Line 149-151"]
    end
    
    subgraph "tools/compression.py"
        COMPRESS["compress_context_impl()<br/>Line 43-96"]
        COMPRESS_CLIENT["OpenAI client<br/>Line 58-60"]
        COMPRESS_API["API call for summarization<br/>Line 61-69"]
    end
    
    DOTENV --> LOAD_ENV
    LOAD_ENV --> MAIN
    
    OPENAI --> CLIENT
    OPENAI --> TOKEN_API
    OPENAI --> COMPRESS_CLIENT
    
    HTTPX --> CLIENT
    HTTPX --> TOKEN_API
    HTTPX --> COMPRESS_CLIENT
    
    CLIENT --> API_CALL
    API_CALL --> STREAM
    
    TOKEN_API --> TOKEN_EST
    COMPRESS_CLIENT --> COMPRESS_API
```

**Sources:** [requirements.txt:1-3](), [kimi-writer.py:85](), [kimi-writer.py:133](), [kimi-writer.py:244-302](), [utils.py:145-184](), [tools/compression.py:43-96]()

---

## Dependency Details

### openai (>=1.0.0)

The `openai` package provides the client library for interacting with OpenAI-compatible APIs. Although the system uses Moonshot AI's infrastructure, the API is OpenAI-compatible, allowing the standard `openai` client to be configured with a custom base URL.

**Usage locations:**
- Main agent loop: [kimi-writer.py:133]() - Creates client instance with API key and base URL
- Token estimation: [utils.py:149-151]() - Separate client instance for token counting
- Context compression: [tools/compression.py:58-60]() - Client for summarization API calls

**Key configuration:**
```python
client = openai.OpenAI(
    api_key=api_key,
    base_url=base_url
)
```

**Sources:** [kimi-writer.py:127-133](), [utils.py:145-184](), [tools/compression.py:43-96]()

### httpx (>=0.24.0)

The `httpx` library is a dependency of the `openai` package, providing the underlying HTTP transport layer. While not directly imported in the codebase, it handles:
- Streaming HTTP responses for real-time content delivery
- Connection pooling and retry logic
- Async HTTP capabilities (if needed in future)

**Sources:** [requirements.txt:2]()

### python-dotenv (>=1.0.0)

The `python-dotenv` package loads environment variables from the `.env` file at runtime. This enables configuration without hardcoding sensitive API keys.

**Usage:**
```python
from dotenv import load_dotenv
load_dotenv()
```

Called once at [kimi-writer.py:85]() before any environment variable access.

**Environment variables loaded:**
- `MOONSHOT_API_KEY` (required)
- `MOONSHOT_BASE_URL` (optional, defaults to `https://api.moonshot.ai/v1`)

**Sources:** [kimi-writer.py:85-91](), [README.md:40-56]()

---

## Installation Flow

The following diagram shows the complete installation workflow from prerequisites to verification:

**Diagram: Installation Process Flow**

```mermaid
flowchart TB
    START["Developer prepares environment"]
    
    subgraph "Prerequisites"
        CHECK_PYTHON{"Python 3.7+<br/>installed?"}
        INSTALL_PYTHON["Install Python"]
        CHECK_UV{"Using uv?"}
        INSTALL_UV["curl -LsSf https://astral.sh/uv/install.sh | sh"]
    end
    
    subgraph "Dependency Installation"
        CLONE["Clone repository or<br/>download source"]
        REQ_EXISTS{"requirements.txt<br/>exists?"}
        UV_INSTALL["uv pip install -r requirements.txt"]
        PIP_INSTALL["pip install -r requirements.txt"]
    end
    
    subgraph "Verification"
        IMPORT_TEST["Test: python -c 'import openai, httpx, dotenv'"]
        SUCCESS{"Imports<br/>successful?"}
        READY["Installation complete<br/>Ready for configuration"]
        FAIL["Check error messages<br/>Retry installation"]
    end
    
    START --> CHECK_PYTHON
    CHECK_PYTHON -->|No| INSTALL_PYTHON
    CHECK_PYTHON -->|Yes| CHECK_UV
    INSTALL_PYTHON --> CHECK_UV
    
    CHECK_UV -->|Yes| INSTALL_UV
    CHECK_UV -->|No| CLONE
    INSTALL_UV --> CLONE
    
    CLONE --> REQ_EXISTS
    REQ_EXISTS -->|Yes| CHECK_UV
    REQ_EXISTS -->|No| FAIL
    
    CHECK_UV -->|Yes| UV_INSTALL
    CHECK_UV -->|No| PIP_INSTALL
    
    UV_INSTALL --> IMPORT_TEST
    PIP_INSTALL --> IMPORT_TEST
    
    IMPORT_TEST --> SUCCESS
    SUCCESS -->|Yes| READY
    SUCCESS -->|No| FAIL
    FAIL -.-> UV_INSTALL
    FAIL -.-> PIP_INSTALL
```

**Sources:** [README.md:15-38]()

---

## Verification

After installation, verify that all dependencies are correctly installed:

### Quick Import Test

```bash
python -c "import openai, httpx, dotenv; print('All dependencies installed successfully')"
```

If this command executes without errors, all required packages are available.

### Check Installed Versions

```bash
# Using pip
pip list | grep -E "openai|httpx|python-dotenv"

# Using uv
uv pip list | grep -E "openai|httpx|python-dotenv"
```

Expected output should show versions meeting the minimum requirements:
- `openai` ≥ 1.0.0
- `httpx` ≥ 0.24.0
- `python-dotenv` ≥ 1.0.0

**Sources:** [requirements.txt:1-3]()

---

## Troubleshooting Installation Issues

### Package Not Found Errors

If installation fails with "package not found" errors:
1. Ensure you have an active internet connection
2. Check that your Python version is 3.7 or higher: `python --version`
3. Try updating pip itself: `pip install --upgrade pip`

### Permission Errors

If you encounter permission errors during installation:
- Use a virtual environment (recommended):
  ```bash
  python -m venv venv
  source venv/bin/activate  # On Windows: venv\Scripts\activate
  pip install -r requirements.txt
  ```
- Or use the `--user` flag: `pip install --user -r requirements.txt`

### Version Conflicts

If pip reports version conflicts with existing packages:
1. Consider using a fresh virtual environment
2. Or force reinstall: `pip install --force-reinstall -r requirements.txt`

**Sources:** [README.md:187-208]()

---

## Next Steps

After successfully installing dependencies:
1. Configure your API key: [Environment Configuration](#2.2)
2. Run the agent: [Running the Agent](#2.3)

The installation provides the foundation, but the system requires API credentials before it can communicate with Moonshot AI's kimi-k2-thinking model.

**Sources:** [README.md:40-56]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- env.example

</details>



## Purpose and Scope

This document explains how to configure environment variables for the Kimi Writing Agent. Environment configuration is required before running the agent, as it provides the API credentials and optional settings needed to communicate with the Moonshot AI service.

For information about installing dependencies, see [Installation and Dependencies](#2.1). For information about running the agent after configuration, see [Running the Agent](#2.3).

---

## Overview

The Kimi Writing Agent uses environment variables to store sensitive configuration data, specifically API credentials. This approach keeps secrets out of version control while providing a simple configuration mechanism through a `.env` file.

**Sources:** [README.md:40-56](), [env.example:1-10]()

---

## Configuration File Structure

### The env.example Template

The repository includes `env.example` as a template for creating your configuration file:

```
# Kimi Writing Agent Configuration
# Copy this file to .env and fill in your API key

# Required: Your Moonshot API key
MOONSHOT_API_KEY=your-api-key-here

# Optional: Custom base URL (defaults to https://api.moonshot.ai/v1)
# MOONSHOT_BASE_URL=https://api.moonshot.ai/v1
```

This template shows the expected format and documents each variable's purpose.

**Sources:** [env.example:1-10]()

### Creating Your .env File

The `.env` file must be created in the project root directory (the same directory containing `kimi-writer.py`):

```bash
# Copy the template
cp env.example .env

# Edit the file with your actual API key
# Example final content:
MOONSHOT_API_KEY=sk-abc123def456...
```

The `.env` file is listed in `.gitignore` to prevent accidental commits of sensitive credentials.

**Sources:** [README.md:40-50]()

---

## Environment Variables Reference

### Environment Variables Table

| Variable | Required | Default Value | Description |
|----------|----------|---------------|-------------|
| `MOONSHOT_API_KEY` | **Yes** | None | Your Moonshot AI API key for authentication |
| `MOONSHOT_BASE_URL` | No | `https://api.moonshot.ai/v1` | Custom API endpoint URL |

**Sources:** [env.example:4-8](), [README.md:52-56]()

### MOONSHOT_API_KEY (Required)

The API key authenticates your requests to the Moonshot AI service. Without this key, the agent cannot function.

**Format:** String starting with `sk-` prefix (typical API key format)

**Obtaining an API Key:**
- Sign up at https://platform.moonshot.cn/
- Generate an API key from your account dashboard
- Copy the key into your `.env` file

**Sources:** [README.md:49](), [README.md:198]()

### MOONSHOT_BASE_URL (Optional)

Allows overriding the default Moonshot AI API endpoint. Most users do not need to set this variable.

**Default:** `https://api.moonshot.ai/v1`

**Use Cases:**
- Testing with alternative endpoints
- Using proxy servers
- Development/staging environments

**Sources:** [env.example:8](), [README.md:52-56]()

---

## Runtime Configuration Flow

### Configuration Loading Diagram

```mermaid
flowchart TD
    START["Agent Startup<br/>python kimi-writer.py"]
    DOTENV["load_dotenv()<br/>python-dotenv library"]
    ENVFILE[".env file<br/>Project Root"]
    TEMPLATE["env.example<br/>Template File"]
    
    LOAD_KEY["os.getenv('MOONSHOT_API_KEY')"]
    LOAD_URL["os.getenv('MOONSHOT_BASE_URL')<br/>Default: https://api.moonshot.ai/v1"]
    
    CHECK{"MOONSHOT_API_KEY<br/>exists?"}
    
    ERROR["Raise Error:<br/>API key not set"]
    
    CLIENT["OpenAI Client<br/>Initialization"]
    CONFIG["api_key = key<br/>base_url = url"]
    
    READY["Agent Ready<br/>to Execute"]
    
    TEMPLATE -.->|"copy to"| ENVFILE
    START --> DOTENV
    DOTENV --> ENVFILE
    ENVFILE --> LOAD_KEY
    ENVFILE --> LOAD_URL
    
    LOAD_KEY --> CHECK
    CHECK -->|"No"| ERROR
    CHECK -->|"Yes"| CLIENT
    
    LOAD_URL --> CONFIG
    CONFIG --> CLIENT
    
    CLIENT --> READY
```

**Sources:** [README.md:40-56](), [env.example:1-10]()

### Loading Process Details

1. **Environment Loading:** When `kimi-writer.py` starts, it calls `load_dotenv()` from the `python-dotenv` package. This function reads the `.env` file and loads variables into the environment.

2. **Variable Retrieval:** The script uses `os.getenv()` to retrieve variable values:
   - `os.getenv('MOONSHOT_API_KEY')` - Required, no default
   - `os.getenv('MOONSHOT_BASE_URL', 'https://api.moonshot.ai/v1')` - Optional with default

3. **Validation:** If `MOONSHOT_API_KEY` is not set, the script raises an error and exits before attempting any API calls.

4. **Client Initialization:** The retrieved values configure the OpenAI client instance used throughout the agent's execution.

**Sources:** [README.md:40-56]()

---

## Configuration to Code Entity Mapping

### Environment Variables in Code

```mermaid
flowchart LR
    subgraph ENV[".env File"]
        KEY["MOONSHOT_API_KEY"]
        URL["MOONSHOT_BASE_URL"]
    end
    
    subgraph RUNTIME["Runtime Environment"]
        OS_KEY["os.getenv('MOONSHOT_API_KEY')"]
        OS_URL["os.getenv('MOONSHOT_BASE_URL')"]
    end
    
    subgraph CLIENT["OpenAI Client Object"]
        API_KEY["api_key parameter"]
        BASE_URL["base_url parameter"]
    end
    
    subgraph AGENT["Agent Execution"]
        API_CALL["client.chat.completions.create()"]
        STREAM["Streaming Responses"]
    end
    
    KEY --> OS_KEY
    URL --> OS_URL
    
    OS_KEY --> API_KEY
    OS_URL --> BASE_URL
    
    API_KEY --> API_CALL
    BASE_URL --> API_CALL
    
    API_CALL --> STREAM
```

This diagram shows how environment variables flow from the `.env` file through runtime loading into the OpenAI client configuration, ultimately enabling API communication.

**Sources:** [README.md:40-56]()

---

## Error Handling and Troubleshooting

### Common Configuration Errors

#### Missing API Key

**Error Message:**
```
MOONSHOT_API_KEY environment variable not set
```

**Resolution:**
1. Verify `.env` file exists in project root
2. Verify `.env` contains `MOONSHOT_API_KEY=your-key-here`
3. Ensure no extra spaces around the `=` sign
4. Restart the agent after editing `.env`

**Sources:** [README.md:189-193]()

#### Authentication Failures

**Error Messages:**
```
401 Unauthorized
Authentication errors
```

**Resolution:**
1. Verify API key is correct (copy-paste from Moonshot platform)
2. Check for extra whitespace or newlines in the API key value
3. Ensure base URL is correct: `https://api.moonshot.ai/v1`
4. Confirm API key has not expired or been revoked
5. Obtain a new key from https://platform.moonshot.cn/

**Sources:** [README.md:195-199]()

### Verification Checklist

| Check | Command/Action | Expected Result |
|-------|----------------|-----------------|
| File exists | `ls .env` | File is found |
| File is not empty | `cat .env` | Shows API key line |
| Key format | Check starts with `sk-` | Correct prefix |
| No spaces | Visual inspection | `KEY=value` not `KEY = value` |
| File location | `pwd` then verify | In project root with `kimi-writer.py` |

---

## Security Considerations

### .gitignore Protection

The `.env` file is included in `.gitignore` to prevent accidentally committing sensitive credentials to version control. The pattern `.env` is explicitly listed to exclude this file from Git operations.

### File Permissions

The `.env` file should have restrictive permissions to prevent unauthorized access:

```bash
# Recommended: Owner read/write only
chmod 600 .env
```

### Template vs Actual Configuration

- **env.example:** Safe to commit, contains no real credentials
- **.env:** Never committed, contains actual API key
- Always use the template as a starting point for new installations

**Sources:** [env.example:1-10]()

---

## Configuration Examples

### Minimal Configuration (Required Only)

```bash
MOONSHOT_API_KEY=sk-1234567890abcdef1234567890abcdef
```

This is sufficient for most users.

### Full Configuration (With Optional Settings)

```bash
MOONSHOT_API_KEY=sk-1234567890abcdef1234567890abcdef
MOONSHOT_BASE_URL=https://api.moonshot.ai/v1
```

Explicitly setting the base URL provides more control over the API endpoint.

### Development/Testing Configuration

```bash
MOONSHOT_API_KEY=sk-test-key-development
MOONSHOT_BASE_URL=https://staging-api.example.com/v1
```

Example showing custom base URL for testing environments.

**Sources:** [env.example:1-10](), [README.md:52-56]()

---

## Relationship to Other Components

### Dependencies on Environment Configuration

The following system components depend on proper environment configuration:

| Component | Dependency | Impact of Misconfiguration |
|-----------|------------|---------------------------|
| OpenAI Client | `MOONSHOT_API_KEY` | Immediate failure at startup |
| API Calls | Both variables | 401 errors or connection failures |
| Token Estimation | Both variables | Cannot estimate token count (see [Token Estimation](#6.3)) |
| Context Compression | Both variables | Cannot perform compression (see [Context Compression Tool](#5.3)) |

All agent functionality requires valid environment configuration, making this a critical prerequisite for operation.

**Sources:** [README.md:40-56](), [README.md:189-199]()

---

# Page: Running the Agent

# Running the Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py

</details>



This page explains how to start and run the Kimi Writing Agent. It covers the three execution modes (inline prompt, interactive, and recovery), command-line arguments, and the initialization sequence that occurs when the agent starts.

For information about installing dependencies, see [Installation and Dependencies](#2.1). For API key configuration, see [Environment Configuration](#2.2). For details on how the agent operates after startup, see [The Agentic Loop](#3.1).

---

## Execution Modes Overview

The Kimi Writing Agent supports three execution modes, each suited for different use cases. All modes are handled by the `get_user_input()` function in [kimi-writer.py:57-117]().

| Mode | Command Syntax | Use Case | Input Source |
|------|---------------|----------|--------------|
| **Inline Prompt** | `python kimi-writer.py "prompt text"` | Quick starts with prompt ready | Command line argument |
| **Interactive** | `python kimi-writer.py` | Manual prompt entry | stdin input |
| **Recovery** | `python kimi-writer.py --recover file.md` | Resume interrupted work | Context summary file |

**Sources:** [README.md:58-84](), [kimi-writer.py:57-117]()

---

## Execution Mode Decision Flow

```mermaid
flowchart TD
    Start["Agent Started<br/>(kimi-writer.py)"]
    ArgParse["argparse.ArgumentParser<br/>[kimi-writer.py:64-88]"]
    
    CheckRecover{"args.recover<br/>provided?"}
    CheckPrompt{"args.prompt<br/>provided?"}
    
    LoadFile["load_context_from_file()<br/>[kimi-writer.py:37-54]"]
    ReturnInline["Return (prompt, False)"]
    PrintBanner["Print interactive banner<br/>[kimi-writer.py:100-104]"]
    GetInput["input('> ').strip()<br/>[kimi-writer.py:106]"]
    
    CheckQuit{"prompt in<br/>['quit', 'exit', 'q']?"}
    CheckEmpty{"prompt is empty?"}
    
    ReturnRecovery["Return (context, True)"]
    ReturnInteractive["Return (prompt, False)"]
    ExitQuit["sys.exit(0)"]
    ExitError["sys.exit(1)"]
    
    Start --> ArgParse
    ArgParse --> CheckRecover
    
    CheckRecover -->|Yes| LoadFile
    CheckRecover -->|No| CheckPrompt
    
    LoadFile --> ReturnRecovery
    
    CheckPrompt -->|Yes| ReturnInline
    CheckPrompt -->|No| PrintBanner
    
    PrintBanner --> GetInput
    GetInput --> CheckQuit
    
    CheckQuit -->|Yes| ExitQuit
    CheckQuit -->|No| CheckEmpty
    
    CheckEmpty -->|Yes| ExitError
    CheckEmpty -->|No| ReturnInteractive
```

**Sources:** [kimi-writer.py:57-117]()

---

## Mode 1: Fresh Start with Inline Prompt

In this mode, you provide the writing prompt directly as a command-line argument. The agent immediately begins processing without additional interaction.

### Syntax

```bash
# Using Python directly
python kimi-writer.py "Your writing prompt here"

# Using uv (recommended)
uv run kimi-writer.py "Your writing prompt here"
```

### Examples

```bash
# Create a novel
python kimi-writer.py "Write a mystery novel set in Victorian London with 10 chapters"

# Create a short story collection
python kimi-writer.py "Create a collection of 5 sci-fi short stories about AI"

# Create a book
python kimi-writer.py "Write a comprehensive guide to Python programming with 15 chapters"
```

### Code Path

When an inline prompt is provided:
1. Argument parser captures positional argument [kimi-writer.py:77-81]()
2. `args.prompt` is not `None` [kimi-writer.py:96]()
3. Function returns `(args.prompt, False)` [kimi-writer.py:97]()
4. `is_recovery` flag is `False` [kimi-writer.py:197]()
5. User prompt added to message history [kimi-writer.py:211-214]()

**Sources:** [README.md:60-69](), [kimi-writer.py:96-97](), [kimi-writer.py:211-214]()

---

## Mode 2: Interactive Mode

When you run the agent without arguments, it enters interactive mode and prompts you to enter your writing request.

### Syntax

```bash
# Using Python directly
python kimi-writer.py

# Using uv (recommended)
uv run kimi-writer.py
```

### Interactive Session Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "kimi-writer.py"
    participant stdin
    
    User->>CLI: python kimi-writer.py
    CLI->>CLI: args.prompt is None<br/>[line 96]
    CLI->>CLI: args.recover is None<br/>[line 91]
    
    CLI->>User: Print banner<br/>[lines 100-104]
    Note over User: Banner shows:<br/>"Kimi Writing Agent"<br/>"Enter your writing request"
    
    CLI->>stdin: input("> ")
    User->>stdin: "Create a sci-fi novel"
    stdin->>CLI: prompt string
    
    CLI->>CLI: Check if 'quit'/'exit'/'q'<br/>[line 108]
    CLI->>CLI: Check if empty<br/>[line 112]
    CLI->>User: Return (prompt, False)
```

### Example Session

```
============================================================
Kimi Writing Agent
============================================================

Enter your writing request (or 'quit' to exit):
Example: Create a collection of 15 sci-fi short stories

> Create a detective novel with 8 chapters set in 1940s New York

📝 Task: Create a detective novel with 8 chapters set in 1940s New York

============================================================
Starting Kimi Writing Agent
============================================================
...
```

### Special Commands

The interactive mode recognizes these exit commands:
- `quit`
- `exit`
- `q`

Entering any of these triggers `sys.exit(0)` [kimi-writer.py:109-110]().

### Code Path

When no arguments are provided:
1. Both `args.recover` and `args.prompt` are `None` [kimi-writer.py:91-96]()
2. Banner printed to stdout [kimi-writer.py:100-104]()
3. Input read from stdin [kimi-writer.py:106]()
4. Validation checks performed [kimi-writer.py:108-114]()
5. Function returns `(prompt, False)` [kimi-writer.py:116]()

**Sources:** [README.md:71-76](), [kimi-writer.py:99-116]()

---

## Mode 3: Recovery Mode

Recovery mode resumes work from a previously saved context summary. This is useful when the agent was interrupted or reached the maximum iteration limit.

### Syntax

```bash
python kimi-writer.py --recover <path_to_context_summary>

# Example with actual path
python kimi-writer.py --recover output/my_project/.context_summary_20250107_143022.md
```

### Context Summary Files

Context summary files are automatically created:
- Every 50 iterations [kimi-writer.py:265-277]()
- On manual interruption (Ctrl+C) [kimi-writer.py:486-502]()
- When max iterations reached [kimi-writer.py:517-529]()

File naming format: `.context_summary_YYYYMMDD_HHMMSS.md`

Location: Inside the project folder (e.g., `output/project_name/`)

### Recovery Mode Process

```mermaid
flowchart LR
    ArgParse["--recover flag<br/>with file path"]
    LoadFile["load_context_from_file()<br/>[kimi-writer.py:37-54]"]
    ReadFile["open() and read()<br/>[line 48-49]"]
    PrintSuccess["Print success message<br/>[line 50]"]
    ReturnContext["Return (context, True)<br/>[line 92-93]"]
    
    CreateMsg["Create user message<br/>with [RECOVERED CONTEXT]<br/>[kimi-writer.py:205-208]"]
    AddHistory["Append to messages list<br/>[line 208]"]
    PrintMode["Print recovery mode notice<br/>[line 209]"]
    
    ArgParse --> LoadFile
    LoadFile --> ReadFile
    ReadFile --> PrintSuccess
    PrintSuccess --> ReturnContext
    ReturnContext --> CreateMsg
    CreateMsg --> AddHistory
    AddHistory --> PrintMode
```

### Recovery Message Structure

When in recovery mode, the context is wrapped in special markers:

```
[RECOVERED CONTEXT]

<entire context summary file contents>

[END RECOVERED CONTEXT]

Please continue the work from where we left off.
```

This structure is created in [kimi-writer.py:205-208]().

### Example Recovery Session

```bash
$ python kimi-writer.py --recover output/sci_fi_stories/.context_summary_20250107_143022.md
✓ Loaded context from: output/sci_fi_stories/.context_summary_20250107_143022.md

✓ API Key loaded: sk_x...abc123
✓ Base URL: https://api.moonshot.ai/v1

🔄 Recovery mode: Continuing from previous context

============================================================
Starting Kimi Writing Agent
============================================================
Model: kimi-k2-thinking
Max iterations: 300
Context limit: 200,000 tokens
Auto-compression at: 180,000 tokens
============================================================
```

### Code Path

When `--recover` is provided:
1. Argument parser captures flag and path [kimi-writer.py:82-86]()
2. `args.recover` is not `None` [kimi-writer.py:91]()
3. `load_context_from_file()` reads the file [kimi-writer.py:37-54]()
4. Function returns `(context, True)` [kimi-writer.py:92-93]()
5. `is_recovery` flag is `True` [kimi-writer.py:197]()
6. Context wrapped with markers and added to history [kimi-writer.py:205-208]()

**Sources:** [README.md:78-84](), [kimi-writer.py:37-54](), [kimi-writer.py:91-93](), [kimi-writer.py:204-209]()

---

## Startup Initialization Sequence

After the execution mode is determined, the agent performs initialization before entering the main loop.

```mermaid
sequenceDiagram
    participant Main as "main()<br/>[kimi-writer.py:171]"
    participant Env as "os.getenv()"
    participant OpenAI as "OpenAI Client"
    participant Utils as "utils module"
    
    Main->>Env: Get MOONSHOT_API_KEY<br/>[line 175]
    Env-->>Main: api_key or None
    
    alt API key missing
        Main->>Main: Print error & exit(1)<br/>[lines 177-179]
    end
    
    Main->>Env: Get MOONSHOT_BASE_URL<br/>[line 181]
    Note over Env: Default: https://api.moonshot.ai/v1
    
    Main->>Main: Print key/URL status<br/>[lines 184-188]
    
    Main->>OpenAI: Initialize client<br/>[lines 191-194]
    OpenAI-->>Main: client object
    
    Main->>Main: get_user_input()<br/>[line 197]
    Note over Main: Returns (prompt, is_recovery)
    
    Main->>Utils: get_system_prompt()<br/>[line 201]
    Utils-->>Main: System prompt text
    
    Main->>Main: Initialize messages list<br/>[lines 200-202]
    
    alt Recovery mode
        Main->>Main: Add wrapped context<br/>[lines 205-208]
    else Fresh start
        Main->>Main: Add user prompt<br/>[lines 211-214]
    end
    
    Main->>Utils: get_tool_definitions()<br/>[line 218]
    Utils-->>Main: tools list
    
    Main->>Utils: get_tool_map()<br/>[line 219]
    Utils-->>Main: tool_map dict
    
    Main->>Main: Print startup banner<br/>[lines 221-228]
    Main->>Main: Enter iteration loop<br/>[line 231]
```

### Environment Variable Validation

The agent requires `MOONSHOT_API_KEY` to be set. The validation occurs in [kimi-writer.py:175-179]():

```python
api_key = os.getenv("MOONSHOT_API_KEY")
if not api_key:
    print("Error: MOONSHOT_API_KEY environment variable not set.")
    print("Please set your API key: export MOONSHOT_API_KEY='your-key-here'")
    sys.exit(1)
```

Optional `MOONSHOT_BASE_URL` defaults to `https://api.moonshot.ai/v1` [kimi-writer.py:181]().

### OpenAI Client Configuration

The client is initialized with the API key and base URL [kimi-writer.py:191-194]():

```python
client = OpenAI(
    api_key=api_key,
    base_url=base_url,
)
```

This client is compatible with Moonshot AI's API endpoints.

### Message History Initialization

The message history starts with the system prompt [kimi-writer.py:200-202]():

```python
messages = [
    {"role": "system", "content": get_system_prompt()}
]
```

The `get_system_prompt()` function returns the agent's persona and instructions. For details, see [System Prompt and Writing Guidelines](#6.1).

### Tools Setup

Tool definitions and the tool map are loaded from the utils module:

- `tools = get_tool_definitions()` [kimi-writer.py:218]() - JSON schemas for the LLM
- `tool_map = get_tool_map()` [kimi-writer.py:219]() - Maps tool names to implementations

For details on tool definitions, see [Tool Definitions and Schemas](#6.2). For tool implementations, see [Tools Reference](#5).

**Sources:** [kimi-writer.py:171-228]()

---

## Startup Banner Output

When initialization completes, the agent prints a startup banner showing its configuration:

```
============================================================
Starting Kimi Writing Agent
============================================================
Model: kimi-k2-thinking
Max iterations: 300
Context limit: 200,000 tokens
Auto-compression at: 180,000 tokens
============================================================
```

These values come from constants defined at the top of [kimi-writer.py:30-34]():

| Constant | Value | Description |
|----------|-------|-------------|
| `MODEL_NAME` | `"kimi-k2-thinking"` | Moonshot AI model |
| `MAX_ITERATIONS` | `300` | Maximum loop iterations |
| `TOKEN_LIMIT` | `200000` | Maximum context tokens |
| `COMPRESSION_THRESHOLD` | `180000` | Trigger compression at 90% |
| `BACKUP_INTERVAL` | `50` | Save context every N iterations |

**Sources:** [kimi-writer.py:29-34](), [kimi-writer.py:221-228]()

---

## Command Line Arguments Reference

### Full Argument Specification

The argument parser is defined in [kimi-writer.py:64-88]():

```python
parser = argparse.ArgumentParser(
    description="Kimi Writing Agent - Create novels, books, and short stories",
    formatter_class=argparse.RawDescriptionHelpFormatter,
    epilog="""
Examples:
  # Fresh start with inline prompt
  python kimi-writer.py "Create a collection of sci-fi short stories"
  
  # Recovery mode from previous context
  python kimi-writer.py --recover my_project/.context_summary_20250107_143022.md
        """
)

parser.add_argument(
    'prompt',
    nargs='?',
    help='Your writing request (e.g., "Create a mystery novel")'
)
parser.add_argument(
    '--recover',
    type=str,
    help='Path to a context summary file to continue from'
)
```

### Arguments Table

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `prompt` | Positional | No | Writing prompt for fresh start |
| `--recover` | Flag + Path | No | Path to context summary file for recovery |

### Mutual Exclusivity

The `prompt` and `--recover` arguments are mutually exclusive in practice:
- If `--recover` is provided, `prompt` is ignored [kimi-writer.py:91-93]()
- If neither is provided, interactive mode activates [kimi-writer.py:99-116]()

**Sources:** [kimi-writer.py:64-88](), [README.md:58-84]()

---

## Next Steps

After initialization and mode selection, the agent enters the main execution loop. For information about:
- How the agent operates during execution, see [The Agentic Loop](#3.1)
- Message history management, see [Message History and State Management](#4.2)
- Tools the agent can use, see [Tools System](#3.2)
- Recovery and backup details, see [Recovery Mode Deep Dive](#8.1)

**Sources:** [README.md:1-251](), [kimi-writer.py:1-535]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py

</details>



This page introduces the fundamental architectural concepts that enable the Kimi Writing Agent to operate autonomously: the agentic loop, the tools system, context management, and recovery mechanisms. Understanding these concepts is essential for grasping how the agent plans, executes, and maintains long-running creative writing tasks.

For implementation details of the main execution script, see [Architecture Deep Dive](#4). For specific tool implementations, see [Tools Reference](#5). For advanced usage patterns, see [Advanced Usage](#8).

## Overview

The Kimi Writing Agent operates on four interconnected core concepts:

| Concept | Purpose | Key Mechanism |
|---------|---------|---------------|
| **Agentic Loop** | Autonomous task execution through iterative reasoning and action | Up to 300 iterations of model calls with tool execution |
| **Tools System** | Enables concrete actions (creating projects, writing files, managing context) | Three function tools with JSON schemas |
| **Context Management** | Maintains operational memory within model constraints | Token monitoring and automatic compression at 180K tokens |
| **Recovery & Persistence** | Ensures no work is lost and enables resumption | Auto-saved context summaries every 50 iterations |

These concepts work together to create a self-sustaining autonomous agent that can complete complex multi-file writing projects without human intervention while remaining recoverable at any point.

**Sources:** [README.md:86-113](), [kimi-writer.py:29-34]()

## System Architecture: Core Concepts in Context

The following diagram shows how the four core concepts relate to each other and to the underlying code implementation:

```mermaid
graph TB
    subgraph CoreConcepts["Core Concepts Layer"]
        LOOP["Agentic Loop<br/>(Autonomous Iteration)"]
        TOOLS["Tools System<br/>(Actions & Capabilities)"]
        CONTEXT["Context Management<br/>(Memory & Optimization)"]
        RECOVERY["Recovery & Persistence<br/>(State Preservation)"]
    end
    
    subgraph CodeImplementation["Code Implementation Layer"]
        MAIN["main() function<br/>kimi-writer.py:171"]
        ITER["for iteration in range(1, MAX_ITERATIONS + 1)<br/>Line 231"]
        
        TOOL_DEF["get_tool_definitions()<br/>utils.py"]
        TOOL_MAP["get_tool_map()<br/>utils.py"]
        TOOL_IMPL["Tool Implementations<br/>tools/*.py"]
        
        TOKEN_EST["estimate_token_count()<br/>utils.py"]
        COMPRESS_CHECK["if token_count >= COMPRESSION_THRESHOLD<br/>Line 242"]
        COMPRESS_CALL["compress_context_impl()<br/>tools/compression.py"]
        
        AUTO_BACKUP["if iteration % BACKUP_INTERVAL == 0<br/>Line 265"]
        SAVE_SUMMARY["compression_result['summary_file']<br/>Line 274"]
        RECOVER_FLAG["--recover flag<br/>Line 83-92"]
    end
    
    subgraph Constants["Key Constants"]
        MAX_IT["MAX_ITERATIONS = 300<br/>Line 30"]
        TOKEN_LIM["TOKEN_LIMIT = 200000<br/>Line 31"]
        COMP_THRESH["COMPRESSION_THRESHOLD = 180000<br/>Line 32"]
        BACKUP_INT["BACKUP_INTERVAL = 50<br/>Line 34"]
    end
    
    subgraph State["Runtime State"]
        MESSAGES["messages: List[Dict]<br/>Conversation history"]
        CLIENT["client: OpenAI<br/>API client instance"]
        TOOL_CALLS["message.tool_calls<br/>Extracted from API response"]
    end
    
    LOOP --> MAIN
    LOOP --> ITER
    LOOP --> MAX_IT
    
    TOOLS --> TOOL_DEF
    TOOLS --> TOOL_MAP
    TOOLS --> TOOL_IMPL
    TOOLS --> TOOL_CALLS
    
    CONTEXT --> TOKEN_EST
    CONTEXT --> COMPRESS_CHECK
    CONTEXT --> COMPRESS_CALL
    CONTEXT --> TOKEN_LIM
    CONTEXT --> COMP_THRESH
    
    RECOVERY --> AUTO_BACKUP
    RECOVERY --> SAVE_SUMMARY
    RECOVERY --> RECOVER_FLAG
    RECOVERY --> BACKUP_INT
    
    ITER --> MESSAGES
    TOOL_CALLS --> MESSAGES
    COMPRESS_CALL --> MESSAGES
    
    TOKEN_EST --> MESSAGES
    COMPRESS_CHECK --> TOKEN_LIM
    COMPRESS_CHECK --> COMP_THRESH
    
    AUTO_BACKUP --> BACKUP_INT
    
    MAIN --> CLIENT
    COMPRESS_CALL --> CLIENT
```

**Diagram: Core Concepts Mapped to Code Entities**

This diagram bridges the conceptual understanding of the system to its concrete implementation in code. Each concept maps to specific functions, constants, and control flow structures that can be traced through the codebase.

**Sources:** [kimi-writer.py:29-34](), [kimi-writer.py:171-232](), [utils.py]()

## The Agentic Loop

The agentic loop is the system's autonomy engine. It enables the agent to iteratively reason about the task, decide which actions to take, execute those actions through tools, and review the results—all without human intervention.

### Key Components

- **Iteration Limit**: `MAX_ITERATIONS = 300` [kimi-writer.py:30]()
- **Loop Structure**: `for iteration in range(1, MAX_ITERATIONS + 1)` [kimi-writer.py:231]()
- **Termination Condition**: `if not message.tool_calls` [kimi-writer.py:424]()
- **Model**: `MODEL_NAME = "kimi-k2-thinking"` [kimi-writer.py:33]()

The loop continues until either:
1. The agent signals completion (no tool calls in response)
2. The maximum iteration count is reached
3. The user interrupts with Ctrl+C

Each iteration involves:
1. Token count estimation [kimi-writer.py:238-262]()
2. API call with streaming response [kimi-writer.py:283-390]()
3. Tool execution if tools are called [kimi-writer.py:432-484]()
4. Message history update [kimi-writer.py:421]()

For detailed coverage of the loop's execution flow, see [The Agentic Loop](#3.1).

**Sources:** [kimi-writer.py:30-34](), [kimi-writer.py:231-507](), [README.md:99-105]()

## Tools System

The tools system provides the agent with concrete capabilities to manipulate the file system and manage its own context. Tools are defined as JSON schemas that the model understands, and each tool maps to a Python function implementation.

### Available Tools

| Tool Name | Implementation | Purpose |
|-----------|----------------|---------|
| `create_project` | `create_project_impl()` | Creates organized project directory structure |
| `write_file` | `write_file_impl()` | Writes/appends/overwrites markdown files |
| `compress_context` | `compress_context_impl()` | Reduces message history to stay within token limits |

### Architecture

```mermaid
graph LR
    MODEL["Model Response<br/>with tool_calls"]
    
    EXTRACT["Tool Call Extraction<br/>message.tool_calls"]
    
    DISPATCH["Tool Dispatcher<br/>tool_map.get(func_name)"]
    
    IMPL1["create_project_impl<br/>tools/project.py"]
    IMPL2["write_file_impl<br/>tools/writer.py"]
    IMPL3["compress_context_impl<br/>tools/compression.py"]
    
    RESULT["Tool Result Message<br/>role='tool'"]
    
    HISTORY["messages list<br/>Updated history"]
    
    MODEL --> EXTRACT
    EXTRACT --> DISPATCH
    
    DISPATCH --> IMPL1
    DISPATCH --> IMPL2
    DISPATCH --> IMPL3
    
    IMPL1 --> RESULT
    IMPL2 --> RESULT
    IMPL3 --> RESULT
    
    RESULT --> HISTORY
```

**Diagram: Tool Execution Pipeline - Code Entity Flow**

The tool execution flow begins when the model returns `tool_calls` in its response [kimi-writer.py:424](). Each tool call is dispatched through `tool_map` [kimi-writer.py:448]() to its implementation function, and the result is appended to `messages` as a tool message [kimi-writer.py:478-484]().

### Tool Definitions

Tool schemas are defined in `get_tool_definitions()` [utils.py:57-144]() and registered through `get_tool_map()` [utils.py:147-155](). The system maintains separation between:
- **Definitions**: JSON schemas the model sees
- **Implementations**: Actual Python functions that execute
- **Registry**: Mapping from names to implementations (`tools/__init__.py`)

For detailed documentation of each tool's behavior and parameters, see [Tools Reference](#5).

**Sources:** [kimi-writer.py:432-484](), [utils.py:57-155](), [tools/__init__.py](), [README.md:88-97]()

## Context Management and Token Limits

Context management ensures the agent can operate indefinitely within the model's 200K token constraint. The system monitors token usage and automatically compresses the message history before hitting limits.

### Constants and Thresholds

```python
TOKEN_LIMIT = 200000           # Hard limit from model
COMPRESSION_THRESHOLD = 180000  # 90% of limit - trigger auto-compression
```

[kimi-writer.py:31-32]()

### Token Monitoring Flow

```mermaid
graph TD
    START["Iteration Start"]
    
    ESTIMATE["estimate_token_count()<br/>utils.py"]
    
    COUNT["token_count variable<br/>Line 238"]
    
    DISPLAY["Print token status<br/>Line 239"]
    
    CHECK{"token_count >= <br/>COMPRESSION_THRESHOLD?"}
    
    COMPRESS["compress_context_impl()<br/>Auto-triggered<br/>Line 244-258"]
    
    UPDATE["messages = <br/>compressed_messages<br/>Line 252"]
    
    RECOUNT["Recalculate token_count<br/>Line 257"]
    
    CONTINUE["Proceed with API call<br/>Line 283"]
    
    START --> ESTIMATE
    ESTIMATE --> COUNT
    COUNT --> DISPLAY
    DISPLAY --> CHECK
    
    CHECK -->|"Yes (>=180K)"| COMPRESS
    CHECK -->|"No (<180K)"| CONTINUE
    
    COMPRESS --> UPDATE
    UPDATE --> RECOUNT
    RECOUNT --> CONTINUE
```

**Diagram: Context Management Decision Flow with Code References**

### How Compression Works

When token count reaches 180K (90% of 200K limit):

1. `estimate_token_count()` detects threshold breach [kimi-writer.py:238]()
2. `compress_context_impl()` is automatically called [kimi-writer.py:244]()
3. The function uses the LLM to summarize old messages [tools/compression.py]()
4. Recent messages are preserved (`keep_recent=10`) [kimi-writer.py:248]()
5. Compressed history replaces original `messages` list [kimi-writer.py:252]()
6. Token count is recalculated and displayed [kimi-writer.py:257]()

The compression is transparent to the agent—it continues operating with a condensed but semantically equivalent history.

For detailed compression internals, see [Context Compression Tool](#5.3). For token estimation details, see [Token Estimation](#6.3).

**Sources:** [kimi-writer.py:31-32](), [kimi-writer.py:237-262](), [tools/compression.py](), [README.md:107-112]()

## Recovery and Persistence

The recovery system ensures that no work is ever lost, even during interruptions, errors, or when reaching the iteration limit. Context summaries are automatically saved at regular intervals and can be used to resume work.

### Backup Strategy

| Trigger | Condition | Code Reference |
|---------|-----------|----------------|
| **Automatic Periodic** | Every 50 iterations | `if iteration % BACKUP_INTERVAL == 0` [kimi-writer.py:265]() |
| **Manual Interruption** | User presses Ctrl+C | `except KeyboardInterrupt` [kimi-writer.py:486]() |
| **Max Iterations** | Reaches 300 iterations | `if iteration >= MAX_ITERATIONS` [kimi-writer.py:510]() |

### Context Summary Files

Summaries are saved with timestamp naming:
- Pattern: `.context_summary_YYYYMMDD_HHMMSS.md`
- Location: Within the project folder (`output/project_name/`)
- Format: Markdown with complete task state and progress

```mermaid
graph TB
    subgraph Triggers["Save Triggers"]
        PERIODIC["Periodic Backup<br/>iteration % 50 == 0"]
        INTERRUPT["KeyboardInterrupt<br/>Ctrl+C"]
        MAXITER["Max Iterations<br/>iteration >= 300"]
    end
    
    subgraph SaveProcess["Save Process"]
        CALL["compress_context_impl()<br/>keep_recent=len(messages)"]
        
        GENERATE["Generate summary file<br/>.context_summary_TIMESTAMP.md"]
        
        WRITE["Write to project folder<br/>output/project_name/"]
    end
    
    subgraph Recovery["Recovery Mode"]
        LOAD["load_context_from_file()<br/>Line 37-54"]
        
        APPEND["Append to messages:<br/>[RECOVERED CONTEXT]...<br/>Line 205-208"]
        
        RESUME["Continue iteration loop<br/>Agent continues from saved state"]
    end
    
    PERIODIC --> CALL
    INTERRUPT --> CALL
    MAXITER --> CALL
    
    CALL --> GENERATE
    GENERATE --> WRITE
    
    WRITE -.->|"--recover flag"| LOAD
    LOAD --> APPEND
    APPEND --> RESUME
```

**Diagram: Recovery System - Save and Resume Flow**

### Using Recovery Mode

To resume from a saved context:

```bash
python kimi-writer.py --recover output/my_project/.context_summary_20250107_143022.md
```

The system:
1. Loads the summary file [kimi-writer.py:37-54]()
2. Wraps it with recovery markers [kimi-writer.py:205-208]()
3. Continues the agentic loop from that state [kimi-writer.py:209]()

The agent understands the `[RECOVERED CONTEXT]` markers and continues working seamlessly as if it had never been interrupted.

For detailed recovery workflows and best practices, see [Recovery Mode Deep Dive](#8.1).

**Sources:** [kimi-writer.py:34](), [kimi-writer.py:37-54](), [kimi-writer.py:204-209](), [kimi-writer.py:265-277](), [kimi-writer.py:486-502](), [kimi-writer.py:509-529](), [tools/compression.py:114-130](), [README.md:78-84]()

## How the Concepts Interact

The four core concepts operate as an integrated system:

1. **Agentic Loop** drives the iteration cycle and calls the model
2. **Tools System** executes actions requested by the model
3. **Context Management** monitors and optimizes memory usage during iterations
4. **Recovery** preserves state at checkpoints throughout the loop

```mermaid
sequenceDiagram
    participant Loop as Agentic Loop
    participant Context as Context Mgmt
    participant API as Model API
    participant Tools as Tools System
    participant Recovery as Recovery System
    
    Loop->>Context: estimate_token_count()
    Context-->>Loop: token_count
    
    alt token_count >= 180K
        Loop->>Context: Auto-compress
        Context->>API: Summarize old messages
        API-->>Context: Summary
        Context-->>Loop: Compressed messages
    end
    
    alt iteration % 50 == 0
        Loop->>Recovery: Auto-backup
        Recovery-->>Loop: Summary saved
    end
    
    Loop->>API: Chat completion request
    API-->>Loop: Response with tool_calls
    
    Loop->>Tools: Dispatch tool calls
    Tools-->>Loop: Tool results
    
    Loop->>Loop: Add results to messages
    
    alt No tool_calls
        Loop->>Loop: Task complete - exit
    else Has tool_calls
        Loop->>Loop: Continue iteration
    end
```

**Diagram: Interaction Sequence Between Core Concepts**

The sequence shows a typical iteration where all concepts interact:
- Context management runs before the API call
- Recovery checkpoints occur periodically
- Tools execute between iterations
- The loop orchestrates everything

**Sources:** [kimi-writer.py:231-507]()

## Summary

The Kimi Writing Agent's architecture is built on these four foundational concepts:

- **Agentic Loop**: Provides autonomy through iterative reasoning (up to 300 cycles)
- **Tools System**: Enables concrete file operations and context management
- **Context Management**: Maintains operational memory within 200K token limits via automatic compression
- **Recovery**: Ensures fault tolerance with automatic backups every 50 iterations

Each concept has dedicated child pages for deeper technical documentation:
- [The Agentic Loop](#3.1) - Iteration control and termination logic
- [Tools System](#3.2) - Tool schemas and execution pipeline  
- [Context Management and Token Limits](#3.3) - Compression algorithms and thresholds
- [Recovery and Persistence](#3.4) - Backup strategies and resumption workflows

**Sources:** [README.md:1-227](), [kimi-writer.py:1-534]()

---

# Page: The Agentic Loop

# The Agentic Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py

</details>



**Purpose:** This document explains the core execution mechanism of the Kimi Writing Agent - the agentic loop that enables autonomous operation. It describes how the agent iterates through cycles of reasoning, tool execution, and result review until task completion. For information about the tools themselves, see [Tools System](#3.2). For context management details, see [Context Management and Token Limits](#3.3). For recovery mechanisms, see [Recovery and Persistence](#3.4).

---

## Overview

The agentic loop is the continuous execution cycle at the heart of the Kimi Writing Agent. Located in [kimi-writer.py:231-507](), it implements a bounded iteration model where the agent:

1. Calls the `kimi-k2-thinking` model with current message history
2. Streams the response (reasoning, content, and tool calls)
3. Executes any requested tools
4. Adds results to message history
5. Repeats until completion or maximum iterations reached

This architecture enables fully autonomous operation without manual intervention for each step.

**Sources:** [kimi-writer.py:231-507](), [README.md:99-106]()

---

## Loop Constants and Boundaries

The agentic loop operates within strictly defined boundaries:

| Constant | Value | Purpose | Location |
|----------|-------|---------|----------|
| `MAX_ITERATIONS` | 300 | Maximum iterations before forced termination | [kimi-writer.py:30]() |
| `TOKEN_LIMIT` | 200,000 | Total context window size | [kimi-writer.py:31]() |
| `COMPRESSION_THRESHOLD` | 180,000 | Auto-trigger compression at 90% capacity | [kimi-writer.py:32]() |
| `BACKUP_INTERVAL` | 50 | Save context summary every N iterations | [kimi-writer.py:34]() |

The 300-iteration limit ensures the agent cannot run indefinitely, while the token management constants enable automatic context compression (detailed in [Context Management](#3.3)).

**Sources:** [kimi-writer.py:30-34]()

---

## Loop Lifecycle: State Machine

```mermaid
stateDiagram-v2
    [*] --> Initialize: "main() entry"
    
    Initialize --> LoadConfig: "Load API key from env"
    LoadConfig --> GetInput: "get_user_input()"
    GetInput --> InitMessages: "Initialize messages list"
    
    InitMessages --> IterationStart: "iteration = 1"
    
    state "Main Loop (lines 231-507)" as MainLoop {
        IterationStart --> CheckIteration: "iteration < MAX_ITERATIONS?"
        
        CheckIteration --> EstimateTokens: "estimate_token_count()"
        
        EstimateTokens --> CheckThreshold: "token_count >= COMPRESSION_THRESHOLD?"
        CheckThreshold --> AutoCompress: "Yes: compress_context_impl()"
        CheckThreshold --> CheckBackup: "No"
        AutoCompress --> CheckBackup
        
        CheckBackup --> AutoBackup: "iteration % BACKUP_INTERVAL == 0?"
        CheckBackup --> StreamAPI: "No"
        AutoBackup --> StreamAPI: "compress_context_impl(keep_recent=all)"
        
        StreamAPI --> ProcessStream: "client.chat.completions.create(stream=True)"
        
        ProcessStream --> AccumulateData: "Collect reasoning, content, tool_calls"
        
        AccumulateData --> ReconstructMessage: "ReconstructedMessage()"
        
        ReconstructMessage --> AppendHistory: "messages.append()"
        
        AppendHistory --> CheckToolCalls: "message.tool_calls?"
        
        CheckToolCalls --> ExecuteTools: "Yes: tool_map.get(func_name)"
        CheckToolCalls --> TaskComplete: "No"
        
        ExecuteTools --> AppendResults: "messages.append(tool_message)"
        
        AppendResults --> IncrementIteration: "iteration += 1"
        IncrementIteration --> IterationStart
    }
    
    CheckIteration --> MaxReached: "iteration >= MAX_ITERATIONS"
    
    MaxReached --> FinalSave: "compress_context_impl()"
    TaskComplete --> Exit: "break loop"
    
    FinalSave --> Exit
    Exit --> [*]
    
    note right of CheckThreshold
        Auto-compression prevents
        hitting TOKEN_LIMIT
    end note
    
    note right of CheckToolCalls
        No tool calls signals
        task completion
    end note
```

**Sources:** [kimi-writer.py:171-530]()

---

## Iteration Structure

Each iteration follows a strict sequence:

### Iteration Header

[kimi-writer.py:232-234]() prints visual separation:

```python
print(f"\n{'─' * 60}")
print(f"Iteration {iteration}/{MAX_ITERATIONS}")
print(f"{'─' * 60}")
```

### Pre-Flight Checks

Before calling the API, the system performs two critical checks:

#### 1. Token Estimation

[kimi-writer.py:237-262]() estimates current token usage:

```python
token_count = estimate_token_count(base_url, api_key, MODEL_NAME, messages)
print(f"📊 Current tokens: {token_count:,}/{TOKEN_LIMIT:,} ({token_count/TOKEN_LIMIT*100:.1f}%)")

# Trigger compression if approaching limit
if token_count >= COMPRESSION_THRESHOLD:
    compression_result = compress_context_impl(...)
    messages = compression_result["compressed_messages"]
```

This prevents hitting the hard token limit mid-generation. See [Context Management](#3.3) for details on `estimate_token_count()`.

#### 2. Auto-Backup

[kimi-writer.py:264-277]() saves periodic recovery points:

```python
if iteration % BACKUP_INTERVAL == 0:
    compression_result = compress_context_impl(
        messages=messages,
        keep_recent=len(messages)  # Keep all, just save summary
    )
```

Every 50 iterations, a context summary is saved without modifying the message history. See [Recovery and Persistence](#3.4) for backup mechanisms.

**Sources:** [kimi-writer.py:232-277]()

---

## API Call and Streaming

### Streaming Request

[kimi-writer.py:283-290]() initiates the API call:

```python
stream = client.chat.completions.create(
    model=MODEL_NAME,
    messages=messages,
    max_tokens=65536,  # 64K tokens
    tools=tools,
    temperature=1.0,
    stream=True,  # Enable streaming
)
```

The `stream=True` parameter enables real-time processing of the response as it's generated, rather than waiting for completion.

### Stream Processing Architecture

```mermaid
flowchart TB
    Stream["stream = client.chat.completions.create(stream=True)"]
    
    Loop["for chunk in stream:"]
    
    GetDelta["delta = chunk.choices[0].delta"]
    
    CheckReasoning{"hasattr(delta, 'reasoning_content')?"}
    CheckContent{"hasattr(delta, 'content')?"}
    CheckTools{"hasattr(delta, 'tool_calls')?"}
    
    AccumReasoning["reasoning_content += delta.reasoning_content\nprint(delta.reasoning_content)"]
    AccumContent["content_text += delta.content\nprint(delta.content)"]
    AccumTools["tool_calls_data[index] accumulates\nfunction name and arguments"]
    
    Reconstruct["ReconstructedMessage():\n- role\n- content\n- reasoning_content\n- tool_calls"]
    
    Append["messages.append(convert_message_for_api(message))"]
    
    Stream --> Loop
    Loop --> GetDelta
    
    GetDelta --> CheckReasoning
    GetDelta --> CheckContent
    GetDelta --> CheckTools
    
    CheckReasoning -->|"Yes"| AccumReasoning
    CheckContent -->|"Yes"| AccumContent
    CheckTools -->|"Yes"| AccumTools
    
    AccumReasoning --> Loop
    AccumContent --> Loop
    AccumTools --> Loop
    
    Loop -->|"Stream ends"| Reconstruct
    Reconstruct --> Append
    
    style Stream fill:#f9f9f9
    style Reconstruct fill:#f9f9f9
    style Append fill:#f9f9f9
```

**Sources:** [kimi-writer.py:283-421]()

### Stream Accumulators

[kimi-writer.py:292-303]() initializes three separate accumulators:

```python
reasoning_content = ""    # Accumulates reasoning stream
content_text = ""         # Accumulates regular content
tool_calls_data = []      # Accumulates tool call information
```

Each serves a distinct purpose:

- **`reasoning_content`**: Captures the model's internal reasoning process (unique to `kimi-k2-thinking`)
- **`content_text`**: Captures regular assistant responses
- **`tool_calls_data`**: Builds up complete tool call objects from delta chunks

### Real-Time Display

The streaming architecture provides three types of real-time feedback:

#### Reasoning Stream

[kimi-writer.py:317-326]() displays reasoning as it arrives:

```python
if hasattr(delta, "reasoning_content") and delta.reasoning_content:
    if not reasoning_header_printed:
        print("=" * 60)
        print(f"🧠 Reasoning (Iteration {iteration})")
        print("=" * 60)
        reasoning_header_printed = True
    
    print(delta.reasoning_content, end="", flush=True)
```

#### Content Stream

[kimi-writer.py:328-340]() displays content:

```python
if hasattr(delta, "content") and delta.content:
    if not content_header_printed:
        print("💬 Response:")
        print("-" * 60)
        content_header_printed = True
    
    print(delta.content, end="", flush=True)
```

#### Tool Call Progress

[kimi-writer.py:343-380]() tracks tool call generation:

```python
if hasattr(delta, "tool_calls") and delta.tool_calls:
    # Accumulate arguments
    tc["function"]["arguments"] += tc_delta.function.arguments
    tc["chars_received"] += len(tc_delta.function.arguments)
    
    # Show progress every 500 characters
    if tc["chars_received"] % 500 == 0:
        words = tc["chars_received"] // 5
        print(f"\r💬 Generating arguments... {tc['chars_received']:,} characters (~{words:,} words)", end="")
```

**Sources:** [kimi-writer.py:292-390]()

---

## Message Reconstruction

After streaming completes, [kimi-writer.py:391-421]() reconstructs a complete message object:

```mermaid
graph TB
    Accumulators["Stream Accumulators:\n- reasoning_content\n- content_text\n- tool_calls_data"]
    
    Class["ReconstructedMessage class"]
    
    SetRole["message.role = role or 'assistant'"]
    SetContent["message.content = content_text if content_text else None"]
    SetReasoning["message.reasoning_content = reasoning_content if reasoning_content else None"]
    
    CheckTools{"tool_calls_data?"}
    
    BuildTools["Build tool_calls list:\nfor tc in tool_calls_data:\n  create ToolCall object with\n  - tc['id']\n  - tc['function']['name']\n  - tc['function']['arguments']"]
    
    SetTools["message.tool_calls = tool_calls_list"]
    SetNone["message.tool_calls = None"]
    
    Convert["convert_message_for_api(message)"]
    
    Append["messages.append(message_dict)"]
    
    Accumulators --> Class
    Class --> SetRole
    Class --> SetContent
    Class --> SetReasoning
    Class --> CheckTools
    
    CheckTools -->|"Yes"| BuildTools
    CheckTools -->|"No"| SetNone
    
    BuildTools --> SetTools
    SetTools --> Convert
    SetNone --> Convert
    
    Convert --> Append
    
    style Accumulators fill:#f9f9f9
    style Convert fill:#f9f9f9
    style Append fill:#f9f9f9
```

The `ReconstructedMessage` class ([kimi-writer.py:392-415]()) mimics the structure of OpenAI's message objects but is built from accumulated streaming data. The `convert_message_for_api()` function ([kimi-writer.py:119-168]()) then converts it to a dictionary format suitable for the next API call.

**Key Implementation Detail:** The reconstruction preserves `reasoning_content` as a message attribute, ensuring it's included in subsequent API calls. This is critical for maintaining continuity in the agent's reasoning process.

**Sources:** [kimi-writer.py:391-421](), [kimi-writer.py:119-168]()

---

## Tool Execution Dispatch

### Completion Check

[kimi-writer.py:424-430]() checks for task completion:

```python
if not message.tool_calls:
    print("=" * 60)
    print("✅ TASK COMPLETED")
    print("=" * 60)
    print(f"Completed in {iteration} iteration(s)")
    break
```

**Critical Concept:** The absence of tool calls signals that the agent has completed its task. This is the primary termination condition for successful execution.

### Tool Dispatch Flow

When tool calls are present, [kimi-writer.py:432-484]() executes them:

```mermaid
flowchart TB
    ToolCalls["message.tool_calls"]
    
    Loop["for tool_call in message.tool_calls:"]
    
    Extract["func_name = tool_call.function.name\nargs_str = tool_call.function.arguments"]
    
    Parse["args = json.loads(args_str)"]
    
    GetFunc["tool_func = tool_map.get(func_name)"]
    
    CheckFunc{"tool_func exists?"}
    
    CheckName{"func_name == 'compress_context'?"}
    
    SpecialCall["compress_context_impl(\n  messages=messages,\n  client=client,\n  model=MODEL_NAME,\n  keep_recent=10\n)"]
    
    UpdateMessages["messages = result_data['compressed_messages']"]
    
    NormalCall["result = tool_func(**args)"]
    
    Error["result = 'Error: Unknown tool'"]
    
    AppendResult["tool_message = {\n  'role': 'tool',\n  'tool_call_id': tool_call.id,\n  'name': func_name,\n  'content': str(result)\n}\nmessages.append(tool_message)"]
    
    ToolCalls --> Loop
    Loop --> Extract
    Extract --> Parse
    Parse --> GetFunc
    GetFunc --> CheckFunc
    
    CheckFunc -->|"Yes"| CheckName
    CheckFunc -->|"No"| Error
    
    CheckName -->|"Yes"| SpecialCall
    CheckName -->|"No"| NormalCall
    
    SpecialCall --> UpdateMessages
    UpdateMessages --> AppendResult
    NormalCall --> AppendResult
    Error --> AppendResult
    
    AppendResult --> Loop
    
    style SpecialCall fill:#f9f9f9
    style UpdateMessages fill:#f9f9f9
    style AppendResult fill:#f9f9f9
```

**Sources:** [kimi-writer.py:432-484]()

### Special Handling: compress_context

[kimi-writer.py:454-466]() provides special handling for `compress_context`:

```python
if func_name == "compress_context":
    result_data = compress_context_impl(
        messages=messages,
        client=client,
        model=MODEL_NAME,
        keep_recent=10
    )
    result = result_data.get("message", "Compression completed")
    
    # Update messages with compressed version
    if "compressed_messages" in result_data:
        messages = result_data["compressed_messages"]
```

Unlike other tools, `compress_context` modifies the `messages` list itself, replacing it with a compressed version. This is the only tool that mutates the conversation history. For details on compression mechanics, see [Context Management](#3.3).

**Sources:** [kimi-writer.py:454-466]()

### Tool Result Messages

Each tool execution generates a tool result message ([kimi-writer.py:477-484]()):

```python
tool_message = {
    "role": "tool",
    "tool_call_id": tool_call.id,  # Links to the original tool call
    "name": func_name,
    "content": str(result)
}
messages.append(tool_message)
```

This creates a clear call-and-response pattern in the message history:
1. Assistant message with `tool_calls`
2. Tool message(s) with results

The agent sees these results in the next iteration and can decide to call more tools or signal completion.

**Sources:** [kimi-writer.py:477-484]()

---

## Termination Conditions

The agentic loop terminates under three conditions:

### 1. Task Completion (Success)

[kimi-writer.py:424-430]() - Agent signals completion by not calling any tools:

```python
if not message.tool_calls:
    print("✅ TASK COMPLETED")
    break
```

This is the desired termination path. The agent has determined the task is complete.

### 2. Maximum Iterations Reached

[kimi-writer.py:509-530]() - Hits the 300 iteration limit:

```python
if iteration >= MAX_ITERATIONS:
    print("⚠️  MAX ITERATIONS REACHED")
    compression_result = compress_context_impl(
        messages=messages,
        keep_recent=len(messages)
    )
    # Saves final context summary for recovery
```

This prevents infinite loops. The final context is saved for potential recovery with `--recover` flag.

### 3. User Interruption (Ctrl+C)

[kimi-writer.py:486-502]() - Keyboard interrupt handling:

```python
except KeyboardInterrupt:
    print("\n\n⚠️  Interrupted by user. Saving context...")
    compression_result = compress_context_impl(
        messages=messages,
        keep_recent=len(messages)
    )
    print(f"✓ Context saved to: {compression_result['summary_file']}")
    print(f"\nTo resume, run:")
    print(f"  python kimi-writer.py --recover {compression_result['summary_file']}")
```

Graceful shutdown ensures no work is lost. The context summary enables resumption via recovery mode (see [Recovery and Persistence](#3.4)).

**Sources:** [kimi-writer.py:424-430](), [kimi-writer.py:486-502](), [kimi-writer.py:509-530]()

---

## Iteration Counter and Progress Tracking

Each iteration displays its progress:

| Display Element | Purpose | Location |
|----------------|---------|----------|
| `Iteration X/300` | Shows current iteration and maximum | [kimi-writer.py:233]() |
| `📊 Current tokens: X/200,000` | Token usage percentage | [kimi-writer.py:239]() |
| `💾 Auto-backup (iteration X)` | Backup checkpoint indicator | [kimi-writer.py:266]() |
| `🤖 Calling kimi-k2-thinking model...` | API call indicator | [kimi-writer.py:281]() |
| `🧠 Reasoning (Iteration X)` | Reasoning stream header | [kimi-writer.py:321]() |
| `🔧 Model decided to call X tool(s)` | Tool execution summary | [kimi-writer.py:433]() |

This real-time feedback provides visibility into the autonomous agent's operation without requiring manual intervention.

**Sources:** [kimi-writer.py:232-484]()

---

## Error Handling

The loop includes two levels of error handling:

### Iteration-Level Errors

[kimi-writer.py:504-507]() catches and logs iteration errors:

```python
except Exception as e:
    print(f"\n✗ Error during iteration {iteration}: {e}")
    print(f"Attempting to continue...\n")
    continue
```

This ensures a single iteration failure doesn't terminate the entire task. The agent continues to the next iteration.

### Token Estimation Warnings

[kimi-writer.py:260-262]() handles token estimation failures gracefully:

```python
except Exception as e:
    print(f"⚠️  Warning: Could not estimate token count: {e}")
    token_count = 0
```

If token counting fails, the loop continues but without automatic compression protection.

**Sources:** [kimi-writer.py:260-262](), [kimi-writer.py:504-507]()

---

## Summary: The Agentic Loop in Action

The agentic loop creates autonomous operation through:

1. **Bounded Iteration**: Maximum 300 iterations prevents infinite loops
2. **Streaming Feedback**: Real-time visibility into reasoning, content, and tool calls
3. **Automatic Context Management**: Pre-flight token checks trigger compression at 90% capacity
4. **Periodic Backups**: Every 50 iterations saves recovery points
5. **Tool-Driven Execution**: Agent decides which tools to call; absence of tool calls signals completion
6. **Graceful Termination**: Three exit paths (completion, max iterations, user interrupt) all preserve state

This architecture enables the agent to work autonomously on complex writing tasks while maintaining recoverability and operational transparency.

**Sources:** [kimi-writer.py:231-530](), [README.md:99-113]()

---

# Page: Tools System

# Tools System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- tools/__init__.py
- utils.py

</details>



This document describes the tools system that enables the agent to perform actions. It covers the three available tools (`create_project`, `write_file`, `compress_context`), how tool definitions are structured for the LLM, and how they map to actual implementations. For detailed implementation internals of each tool, see sections [5.1](#5.1), [5.2](#5.2), and [5.3](#5.3).

**Sources:** [README.md:88-112](), [utils.py:72-151](), [tools/__init__.py:1-14]()

---

## What Are Tools?

Tools are discrete capabilities that the agent can invoke to interact with the file system and manage its workspace. The kimi-k2-thinking model decides when to call tools based on its reasoning about the task at hand. The system provides tool definitions (JSON schemas) that describe available functions, and maintains a mapping to actual Python implementations that execute when the agent makes tool calls.

The tools system has three layers:

1. **Tool Definitions** - JSON schemas defined in `get_tool_definitions()` that the LLM consumes
2. **Tool Registry** - The `tools/__init__.py` module that exports implementations
3. **Tool Map** - A dictionary from `get_tool_map()` that connects tool names to callable functions

**Sources:** [utils.py:72-151](), [tools/__init__.py:1-14]()

---

## Tool Architecture: Definitions vs Implementations

The following diagram illustrates the separation between what the LLM sees (tool definitions) and what actually executes (tool implementations):

```mermaid
graph TB
    subgraph "Agent View (Natural Language Space)"
        LLM["kimi-k2-thinking Model"]
        DEFS["Tool Definitions<br/>(JSON Schemas)<br/>get_tool_definitions()"]
        
        SCHEMA1["create_project<br/>Parameters: project_name"]
        SCHEMA2["write_file<br/>Parameters: filename, content, mode"]
        SCHEMA3["compress_context<br/>Parameters: (none)"]
        
        LLM -->|"reads schemas"| DEFS
        DEFS --> SCHEMA1
        DEFS --> SCHEMA2
        DEFS --> SCHEMA3
    end
    
    subgraph "Execution Layer (Code Entity Space)"
        MAP["Tool Map<br/>get_tool_map()"]
        
        IMPL1["create_project_impl<br/>tools/project.py"]
        IMPL2["write_file_impl<br/>tools/writer.py"]
        IMPL3["compress_context_impl<br/>tools/compression.py"]
        
        MAP -->|"'create_project' →"| IMPL1
        MAP -->|"'write_file' →"| IMPL2
        MAP -->|"'compress_context' →"| IMPL3
    end
    
    subgraph "Tool Registry"
        INIT["tools/__init__.py<br/>__all__ list"]
        
        INIT -.->|"exports"| IMPL1
        INIT -.->|"exports"| IMPL2
        INIT -.->|"exports"| IMPL3
    end
    
    SCHEMA1 -.->|"maps to"| IMPL1
    SCHEMA2 -.->|"maps to"| IMPL2
    SCHEMA3 -.->|"maps to"| IMPL3
    
    LLM -->|"generates tool_calls"| MAP
```

**Diagram: Tool Architecture Layers**

This architecture separates concerns:
- **Agent View**: The LLM only sees declarative JSON schemas with parameter descriptions
- **Execution Layer**: Python functions that receive parsed arguments and perform actual work
- **Tool Registry**: Central export point that organizes implementations across multiple modules

**Sources:** [utils.py:72-151](), [tools/__init__.py:6-13](), [tools/project.py:1-50](), [tools/writer.py:1-80](), [tools/compression.py:1-130]()

---

## Available Tools

### 1. create_project

Creates a new project folder in the `output/` directory with a sanitized name. This tool must be called first before writing any files, as it establishes the active project context. Only one project can be active at a time.

**Function Name:** `create_project`  
**Implementation:** `create_project_impl` in [tools/project.py:22-50]()  
**Tool Definition:** [utils.py:80-96]()

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project_name` | string | Yes | The name for the project folder (will be sanitized for filesystem compatibility) |

**Behavior:**
- Sanitizes the project name to remove invalid filesystem characters
- Creates directory at `output/<sanitized_name>/`
- Sets global state variable `_active_project_folder` 
- Returns success message with the created path

**Example Tool Call:**
```json
{
  "name": "create_project",
  "arguments": {
    "project_name": "sci-fi short stories"
  }
}
```

**Sources:** [utils.py:80-96](), [tools/project.py:22-50](), [README.md:92]()

---

### 2. write_file

Writes content to a markdown file in the active project folder. This tool supports three distinct modes of operation to handle different writing scenarios.

**Function Name:** `write_file`  
**Implementation:** `write_file_impl` in [tools/writer.py:8-82]()  
**Tool Definition:** [utils.py:97-122]()

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `filename` | string | Yes | The name of the markdown file (should end in `.md`) |
| `content` | string | Yes | The content to write to the file |
| `mode` | enum | Yes | Write mode: `create`, `append`, or `overwrite` |

**Write Modes:**

| Mode | Behavior | Use Case |
|------|----------|----------|
| `create` | Creates a new file; fails if file already exists | Initial chapter/story creation |
| `append` | Adds content to the end of an existing file | Continuing a story across multiple iterations |
| `overwrite` | Replaces entire file content | Revising or regenerating content |

**Behavior:**
- Validates that a project has been created (checks `_active_project_folder`)
- Constructs full path: `output/<project>/<filename>`
- Executes mode-specific logic
- Returns success message with file path

**Example Tool Call:**
```json
{
  "name": "write_file",
  "arguments": {
    "filename": "chapter_01.md",
    "content": "# Chapter 1: The Beginning\n\nIt was a dark and stormy night...",
    "mode": "create"
  }
}
```

**Sources:** [utils.py:97-122](), [tools/writer.py:8-82](), [README.md:93-96]()

---

### 3. compress_context

An internal tool that compresses the conversation history to reduce token usage. This tool is marked as "INTERNAL" and is automatically triggered by the system when the token count approaches the 200K limit (specifically at 180K tokens, which is 90% of the limit).

**Function Name:** `compress_context`  
**Implementation:** `compress_context_impl` in [tools/compression.py:8-130]()  
**Tool Definition:** [utils.py:123-134]()

**Parameters:**

This tool takes no parameters. The implementation receives the full message history and API configuration from the calling context.

**Behavior:**
- Receives entire message history as input
- Segments messages into system prompt, user messages, and assistant/tool messages
- Calls the LLM to generate a comprehensive summary
- Saves timestamped context summary to `.context_summary_YYYYMMDD_HHMMSS.md`
- Returns compressed history with system prompt + summary + recent messages
- Preserves the last 5 exchanges to maintain immediate context

**Special Handling:**

The agent is explicitly instructed in the tool definition not to call this tool manually:

> "INTERNAL TOOL - This is automatically called by the system when token limit is approached. You should not call this manually."

The main execution loop in [kimi-writer.py:201-216]() checks token count before each iteration and triggers compression automatically:

```python
if current_token_count >= 180000:  # 90% of 200K limit
    print(f"\n⚠️  Token limit approaching ({current_token_count}/200000). Auto-triggering compression...")
    messages = compress_context_impl(messages, client, model, base_url, api_key)
```

**Sources:** [utils.py:123-134](), [tools/compression.py:8-130](), [kimi-writer.py:201-216](), [README.md:97-112]()

---

## Tool Execution Flow

The following diagram shows how tool calls flow from agent decision through to execution and result feedback:

```mermaid
sequenceDiagram
    participant Agent as "kimi-k2-thinking<br/>(Agent)"
    participant Stream as "Streaming API<br/>Response"
    participant Main as "main() Loop<br/>kimi-writer.py"
    participant Dispatch as "get_tool_map()<br/>Tool Dispatcher"
    participant Impl as "Tool Implementation<br/>(create/write/compress)"
    participant FS as "File System<br/>output/"
    
    Agent->>Stream: "Generate response with tool_calls"
    Stream->>Main: "Stream chunks with tool_call deltas"
    Main->>Main: "Accumulate tool_calls list"
    Main->>Main: "Reconstruct complete assistant message"
    Main->>Main: "Add assistant message to history"
    
    loop "For each tool_call in message"
        Main->>Dispatch: "Look up tool_name in tool_map"
        Dispatch->>Impl: "Call implementation function"
        Impl->>FS: "Perform file operation"
        FS-->>Impl: "Operation result"
        Impl-->>Main: "Return result string"
        Main->>Main: "Create tool result message"
        Main->>Main: "Add tool result to history"
    end
    
    Main->>Agent: "Continue with updated history"
    
    Note over Main,Agent: "Special case: compress_context<br/>modifies history and skips feedback"
```

**Diagram: Tool Call Execution Sequence**

Key aspects of the execution flow:

1. **Streaming Accumulation**: Tool calls arrive as streaming deltas and are accumulated in [kimi-writer.py:252-264]()
2. **Message Reconstruction**: Complete assistant message with all tool calls is added to history [kimi-writer.py:302-324]()
3. **Tool Dispatch**: Tool name is looked up in the map from `get_tool_map()` [kimi-writer.py:335-336]()
4. **Result Feedback**: Each tool execution generates a tool result message that's appended to history [kimi-writer.py:342-348]()
5. **Special Handling**: `compress_context` replaces the entire message history rather than adding a result message [kimi-writer.py:337-341]()

**Sources:** [kimi-writer.py:243-359](), [utils.py:138-151]()

---

## Tool Registry and Mapping

The tools system maintains explicit registries to control which tools are available and how they're connected to implementations.

### Tool Registry: tools/__init__.py

The `__all__` list in [tools/__init__.py:10-14]() serves as the authoritative registry of exported tools:

```python
__all__ = [
    'write_file_impl',
    'create_project_impl', 
    'compress_context_impl',
]
```

This explicit export list ensures only approved tools are accessible to the main agent loop.

### Tool Definitions: get_tool_definitions()

The function [utils.py:72-135]() returns a list of JSON schema objects that conform to the OpenAI function calling format:

```python
def get_tool_definitions() -> List[Dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": "create_project",
                "description": "...",
                "parameters": { ... }
            }
        },
        # ... more tools
    ]
```

These definitions are passed to the API in [kimi-writer.py:238]() as the `tools` parameter.

### Tool Map: get_tool_map()

The function [utils.py:138-151]() creates a dictionary mapping tool names (strings) to callable implementations:

```python
def get_tool_map() -> Dict[str, Callable]:
    from tools import write_file_impl, create_project_impl, compress_context_impl
    
    return {
        "create_project": create_project_impl,
        "write_file": write_file_impl,
        "compress_context": compress_context_impl
    }
```

This map is used in [kimi-writer.py:335-336]() to dispatch tool calls:

```python
tool_map = get_tool_map()
tool_impl = tool_map.get(function_name)
```

### Tool Definition and Implementation Coordination

The following table shows how tool names coordinate across layers:

| Tool Name (String) | Definition Function | Implementation Module | Implementation Function |
|-------------------|---------------------|----------------------|------------------------|
| `"create_project"` | `get_tool_definitions()[0]` | `tools/project.py` | `create_project_impl` |
| `"write_file"` | `get_tool_definitions()[1]` | `tools/writer.py` | `write_file_impl` |
| `"compress_context"` | `get_tool_definitions()[2]` | `tools/compression.py` | `compress_context_impl` |

The coordination is maintained manually - there is no automatic validation that tool names match between definitions and implementations. Developers must ensure consistency when adding new tools.

**Sources:** [tools/__init__.py:1-14](), [utils.py:72-151](), [kimi-writer.py:238](), [kimi-writer.py:335-336]()

---

## Tool Invocation Diagram

The following diagram bridges the agent's decision-making to concrete code execution paths:

```mermaid
graph LR
    subgraph "Agent Decision Space"
        REASON["Agent Reasoning:<br/>'I need to create a project'"]
        DECISION["Select tool:<br/>create_project"]
    end
    
    subgraph "Tool Call Generation"
        TOOLCALL["tool_calls array in<br/>ChatCompletionMessage"]
        ARGS["arguments:<br/>{project_name: 'my_novel'}"]
    end
    
    subgraph "Dispatcher (kimi-writer.py:335-359)"
        GETMAP["tool_map = get_tool_map()"]
        LOOKUP["tool_impl = tool_map.get('create_project')"]
        PARSE["args = json.loads(arguments)"]
        INVOKE["result = tool_impl(**args)"]
    end
    
    subgraph "Implementations"
        CREATE["create_project_impl()<br/>tools/project.py:22"]
        WRITE["write_file_impl()<br/>tools/writer.py:8"]
        COMPRESS["compress_context_impl()<br/>tools/compression.py:8"]
    end
    
    subgraph "Side Effects"
        MKDIR["os.makedirs()<br/>output/my_novel/"]
        WRITEOP["open().write()<br/>chapter_01.md"]
        API["client.chat.completions.create()<br/>summarize history"]
    end
    
    REASON --> DECISION
    DECISION --> TOOLCALL
    TOOLCALL --> ARGS
    
    ARGS --> GETMAP
    GETMAP --> LOOKUP
    LOOKUP --> PARSE
    PARSE --> INVOKE
    
    INVOKE --> CREATE
    INVOKE --> WRITE
    INVOKE --> COMPRESS
    
    CREATE --> MKDIR
    WRITE --> WRITEOP
    COMPRESS --> API
```

**Diagram: Tool Invocation from Agent Decision to Code Execution**

This diagram traces the path from abstract agent reasoning to concrete function calls and file system operations. Key transition points:

1. **Agent → Tool Call**: LLM generates structured `tool_calls` in response [kimi-writer.py:252-264]()
2. **Tool Call → Dispatcher**: Main loop extracts function name and arguments [kimi-writer.py:333-336]()
3. **Dispatcher → Implementation**: Dictionary lookup finds callable, JSON parsing extracts kwargs [kimi-writer.py:335-343]()
4. **Implementation → Side Effects**: Tool functions interact with file system or API [tools/project.py:38](), [tools/writer.py:54-80](), [tools/compression.py:101-113]()

**Sources:** [kimi-writer.py:243-359](), [utils.py:138-151](), [tools/project.py:22-50](), [tools/writer.py:8-82](), [tools/compression.py:8-130]()

---

# Page: Context Management and Token Limits

# Context Management and Token Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py
- tools/compression.py

</details>



## Purpose and Scope

This document explains how the Kimi Writing Agent manages its operational memory within the kimi-k2-thinking model's 200,000 token context window. It covers the token monitoring system, automatic compression mechanisms, backup strategies, and the lifecycle of messages through the system.

For implementation details of the compression tool, see [Context Compression Tool](#5.3). For information about recovery from saved summaries, see [Recovery and Persistence](#3.4).

---

## The 200K Token Context Window

The kimi-k2-thinking model operates with a **200,000 token context window**, which includes:
- The system prompt defining agent behavior
- All user messages
- All assistant responses (reasoning, content, tool calls)
- All tool execution results
- Any recovered context summaries

Once this limit is exceeded, the API will reject requests. The system implements multiple strategies to operate indefinitely within this constraint.

### Key Constants

The system defines critical thresholds in [kimi-writer.py:30-34]():

| Constant | Value | Purpose |
|----------|-------|---------|
| `TOKEN_LIMIT` | 200,000 | Maximum context window |
| `COMPRESSION_THRESHOLD` | 180,000 | Auto-compression trigger (90%) |
| `BACKUP_INTERVAL` | 50 | Auto-backup frequency (iterations) |
| `MAX_ITERATIONS` | 300 | Maximum autonomous iterations |

**Sources:** [kimi-writer.py:30-34](), [README.md:109-112]()

---

## Token Monitoring System

### Real-Time Token Estimation

Before each API call, the system estimates the current token count using the Moonshot API's token counting endpoint. This is implemented in [utils.py:146-195]() via the `estimate_token_count()` function.

#### Token Estimation Flow

```mermaid
flowchart TB
    START["Iteration Start"]
    ESTIMATE["estimate_token_count()<br/>(utils.py)"]
    API["Moonshot API<br/>/v1/tokenizers/estimate-token-count"]
    COUNT["Token Count<br/>Returned"]
    DISPLAY["Display: X/200,000 (Y%)"]
    CHECK{"Count >= 180,000?"}
    COMPRESS["Auto-trigger<br/>compress_context_impl()"]
    CONTINUE["Proceed with<br/>API Call"]
    
    START --> ESTIMATE
    ESTIMATE --> API
    API --> COUNT
    COUNT --> DISPLAY
    DISPLAY --> CHECK
    CHECK -->|"Yes (≥90%)"| COMPRESS
    CHECK -->|"No (<90%)"| CONTINUE
    COMPRESS --> CONTINUE
    
    style CHECK fill:#fff,stroke:#333,stroke-width:2px
    style COMPRESS fill:#fff,stroke:#333,stroke-width:2px
```

**Diagram:** Token estimation and auto-compression decision flow

**Sources:** [kimi-writer.py:236-258](), [utils.py:146-195]()

### Display Format

The agent displays token usage before each iteration:

```
📊 Current tokens: 45,234/200,000 (22.6%)
```

If token estimation fails (network error, API issue), the system displays a warning but continues operation:

```
⚠️  Warning: Could not estimate token count: {error}
```

**Sources:** [kimi-writer.py:236-262]()

---

## Automatic Compression Threshold

### The 90% Rule

The system triggers automatic compression at **180,000 tokens** (90% of the 200K limit). This leaves a 20,000 token safety buffer for:
- The current assistant response (up to 65,536 tokens)
- Tool execution results
- Additional user messages from recovery mode

### Compression Trigger Logic

```mermaid
stateDiagram-v2
    [*] --> EstimateTokens
    EstimateTokens --> CheckThreshold: token_count obtained
    
    CheckThreshold --> BelowThreshold: count < 180,000
    CheckThreshold --> AboveThreshold: count >= 180,000
    
    BelowThreshold --> CheckBackup
    
    AboveThreshold --> LogWarning: Print warning message
    LogWarning --> CallCompression: compress_context_impl()
    CallCompression --> Summarize: Create summary via LLM
    Summarize --> ReplaceMessages: Replace old messages<br/>with summary
    ReplaceMessages --> ReEstimate: Recalculate tokens
    ReEstimate --> DisplaySavings: Show tokens saved
    DisplaySavings --> CheckBackup
    
    CheckBackup --> Backup: iteration % 50 == 0
    CheckBackup --> APICall: No backup needed
    
    Backup --> SaveSummary: Save .context_summary_*.md
    SaveSummary --> APICall
    
    APICall --> [*]
    
    note right of AboveThreshold
        COMPRESSION_THRESHOLD = 180000
        Defined in kimi-writer.py:32
    end note
    
    note right of Summarize
        Uses compress_context_impl()
        from tools/compression.py
    end note
```

**Diagram:** State machine for compression trigger and execution

**Sources:** [kimi-writer.py:241-258](), [tools/compression.py:12-173]()

### When Compression Triggers

The system outputs:

```
⚠️  Approaching token limit! Compressing context...
✓ Successfully compressed 45 messages. Summary saved to .context_summary_20250107_143022.md.
✓ Estimated tokens saved: ~32,450
📊 New token count: 147,550/200,000
```

**Sources:** [kimi-writer.py:243-258]()

---

## Compression Mechanisms

The system provides two compression pathways: automatic (system-triggered) and manual (agent-triggered via tool).

### Automatic Compression

Triggered by the main loop when `token_count >= COMPRESSION_THRESHOLD`. Implementation at [kimi-writer.py:244-258]():

```
compress_context_impl(
    messages=messages,
    client=client,
    model=MODEL_NAME,
    keep_recent=10
)
```

**Parameters:**
- `messages`: Full conversation history
- `keep_recent=10`: Retains last 10 messages uncompressed

### Manual Compression via Tool

The agent can explicitly call `compress_context` as a tool (defined in [utils.py:122-144]()). This uses the same implementation but is invoked by the agent's reasoning rather than threshold triggers.

Special handling at [kimi-writer.py:455-466]():

```python
if func_name == "compress_context":
    result_data = compress_context_impl(
        messages=messages,
        client=client,
        model=MODEL_NAME,
        keep_recent=10
    )
    # Update messages with compressed version
    if "compressed_messages" in result_data:
        messages = result_data["compressed_messages"]
```

**Sources:** [kimi-writer.py:455-466](), [utils.py:122-144]()

### Compression Process

```mermaid
flowchart LR
    subgraph "Input Messages"
        SYS["System Message<br/>(role: system)"]
        OLD["Old Messages<br/>(to compress)"]
        RECENT["Recent Messages<br/>(keep_recent=10)"]
    end
    
    subgraph "Compression Logic"
        SEP["Separate Messages<br/>(compression.py:48-56)"]
        BUILD["Build Conversation Text<br/>(compression.py:69-100)"]
        PROMPT["Create Summary Prompt<br/>(compression.py:59-67)"]
        LLM["LLM Summarization<br/>(compression.py:104-114)"]
    end
    
    subgraph "Output"
        NEWMSG["Compressed Messages"]
        FILE[".context_summary_*.md"]
    end
    
    subgraph "New Structure"
        NEWSYS["System Message"]
        SUMMARY["User Message:<br/>[CONTEXT SUMMARY]..."]
        NEWRECENT["Recent 10 Messages"]
    end
    
    SYS --> SEP
    OLD --> SEP
    RECENT --> SEP
    
    SEP --> BUILD
    BUILD --> PROMPT
    PROMPT --> LLM
    
    LLM --> SUMMARY
    SYS --> NEWSYS
    RECENT --> NEWRECENT
    
    NEWSYS --> NEWMSG
    SUMMARY --> NEWMSG
    NEWRECENT --> NEWMSG
    
    LLM --> FILE
    
    style LLM fill:#fff,stroke:#333,stroke-width:2px
    style SUMMARY fill:#fff,stroke:#333,stroke-width:2px
```

**Diagram:** Message compression and summarization pipeline

The compression process:
1. **Separates** messages into system, old (to compress), and recent (to retain)
2. **Builds** conversation text from old messages, including reasoning and tool calls
3. **Calls** the kimi-k2-thinking model to create a comprehensive summary
4. **Replaces** old messages with a single user message containing the summary
5. **Saves** the summary to a timestamped `.context_summary_*.md` file
6. **Returns** the compressed message list

**Sources:** [tools/compression.py:12-173]()

---

## Backup Strategy

The system implements a three-tier backup strategy to ensure no work is lost:

### 1. Automatic Periodic Backups

Every 50 iterations, the system saves a context summary without compression:

```python
if iteration % BACKUP_INTERVAL == 0:
    compression_result = compress_context_impl(
        messages=messages,
        client=client,
        model=MODEL_NAME,
        keep_recent=len(messages)  # Keep all messages
    )
```

Note: `keep_recent=len(messages)` means no compression occurs; only the summary file is saved.

**Sources:** [kimi-writer.py:264-277]()

### 2. Manual Backup on Interruption

When the user presses `Ctrl+C`, the system saves the current context:

```
⚠️  Interrupted by user. Saving context...
✓ Context saved to: .context_summary_20250107_143530.md

To resume, run:
  python kimi-writer.py --recover .context_summary_20250107_143530.md
```

**Sources:** [kimi-writer.py:486-502]()

### 3. Final Backup at Max Iterations

If the agent reaches 300 iterations without completing:

```
⚠️  MAX ITERATIONS REACHED
Reached maximum of 300 iterations.
Saving final context...
✓ Context saved to: .context_summary_20250107_144015.md
```

**Sources:** [kimi-writer.py:510-529]()

### Backup File Structure

Context summaries are saved as markdown files with this naming pattern:

```
.context_summary_YYYYMMDD_HHMMSS.md
```

Location:
- If a project folder exists: `output/project_name/.context_summary_*.md`
- Otherwise: Current directory

File contents include:
- Generation timestamp
- Number of messages compressed/retained
- Comprehensive summary of conversation history

**Sources:** [tools/compression.py:124-143]()

---

## Token Flow Lifecycle

### Complete Token Management Flow

```mermaid
flowchart TB
    subgraph "Iteration Start"
        ITER["Iteration N/300"]
    end
    
    subgraph "Token Monitoring"
        EST["estimate_token_count()"]
        DISP["Display: X/200,000 (Y%)"]
        CHK1{"≥ 180,000?"}
    end
    
    subgraph "Auto-Compression Path"
        WARN["Log: ⚠️ Approaching limit"]
        COMP["compress_context_impl()<br/>keep_recent=10"]
        SUMM["Create LLM Summary"]
        SAVE1["Save .context_summary_*.md"]
        REPL["Replace old messages"]
        REEST["Re-estimate tokens"]
        SHOWSAVE["Show tokens saved"]
    end
    
    subgraph "Backup Check"
        CHK2{"iteration % 50 == 0?"}
        BACK["compress_context_impl()<br/>keep_recent=len(messages)"]
        SAVE2["Save backup summary"]
    end
    
    subgraph "API Call"
        API["client.chat.completions.create()<br/>model=kimi-k2-thinking<br/>max_tokens=65536"]
        STREAM["Stream Response"]
        ACCUM["Accumulate:<br/>- reasoning_content<br/>- content<br/>- tool_calls"]
        APPEND["Append to messages[]"]
    end
    
    subgraph "Tool Execution"
        HASTOOL{"Has tool_calls?"}
        EXEC["Execute tools"]
        SPECIAL{"compress_context<br/>tool?"}
        MANCOMP["compress_context_impl()<br/>keep_recent=10"]
        MANREPL["Update messages[]"]
        TOOLRES["Append tool results"]
    end
    
    ITER --> EST
    EST --> DISP
    DISP --> CHK1
    
    CHK1 -->|Yes| WARN
    WARN --> COMP
    COMP --> SUMM
    SUMM --> SAVE1
    SAVE1 --> REPL
    REPL --> REEST
    REEST --> SHOWSAVE
    SHOWSAVE --> CHK2
    
    CHK1 -->|No| CHK2
    
    CHK2 -->|Yes| BACK
    BACK --> SAVE2
    SAVE2 --> API
    
    CHK2 -->|No| API
    
    API --> STREAM
    STREAM --> ACCUM
    ACCUM --> APPEND
    APPEND --> HASTOOL
    
    HASTOOL -->|Yes| EXEC
    EXEC --> SPECIAL
    SPECIAL -->|Yes| MANCOMP
    SPECIAL -->|No| TOOLRES
    MANCOMP --> MANREPL
    MANREPL --> TOOLRES
    TOOLRES --> ITER
    
    HASTOOL -->|No| DONE["Task Complete"]
    
    style CHK1 fill:#fff,stroke:#333,stroke-width:2px
    style CHK2 fill:#fff,stroke:#333,stroke-width:2px
    style COMP fill:#fff,stroke:#333,stroke-width:2px
    style MANCOMP fill:#fff,stroke:#333,stroke-width:2px
```

**Diagram:** Complete token management and message lifecycle within a single iteration

**Sources:** [kimi-writer.py:231-507](), [tools/compression.py:12-173]()

---

## Memory Management Strategy

### Message Retention Policy

The system maintains a sliding window of conversation history:

| Component | Retention | Rationale |
|-----------|-----------|-----------|
| System prompt | Always kept | Defines agent behavior |
| Compressed summary | Single message | Represents all old history |
| Recent messages | Last 10 | Maintains immediate context |
| New messages | Accumulating | Until next compression |

### Token Efficiency

When compression triggers at 180K tokens with `keep_recent=10`:

**Before compression:**
```
messages[0]      : system prompt          (~2,000 tokens)
messages[1..N-10]: old conversation      (~170,000 tokens)
messages[N-9..N] : recent 10 messages     (~8,000 tokens)
Total: ~180,000 tokens
```

**After compression:**
```
messages[0]: system prompt               (~2,000 tokens)
messages[1]: [CONTEXT SUMMARY] summary   (~4,000 tokens)
messages[2..11]: recent 10 messages      (~8,000 tokens)
Total: ~14,000 tokens
```

**Savings:** ~166,000 tokens (92% reduction), leaving room for ~186,000 more tokens before next compression.

**Sources:** [tools/compression.py:40-173]()

---

## Interaction with Recovery Mode

Context summaries saved during compression/backup are used for recovery:

1. User runs: `python kimi-writer.py --recover .context_summary_20250107_143022.md`
2. Summary content is loaded at [kimi-writer.py:37-54]()
3. Added as a user message with `[RECOVERED CONTEXT]` wrapper at [kimi-writer.py:204-208]()
4. Agent continues from that state

This creates a continuous feedback loop where saved summaries can restore any previous state.

For detailed recovery procedures, see [Recovery Mode Deep Dive](#8.1).

**Sources:** [kimi-writer.py:37-54](), [kimi-writer.py:204-208](), [README.md:78-84]()

---

## Summary Table

| Mechanism | Trigger | Keep Recent | Result |
|-----------|---------|-------------|--------|
| **Auto-compression** | token_count ≥ 180K | 10 messages | Compressed messages + saved summary |
| **Auto-backup** | iteration % 50 == 0 | All messages | Saved summary only (no compression) |
| **Manual interrupt** | Ctrl+C | All messages | Saved summary for recovery |
| **Final backup** | iteration == 300 | All messages | Saved summary for recovery |
| **Manual tool** | Agent decides | 10 messages | Compressed messages + saved summary |

**Sources:** [kimi-writer.py:30-34](), [kimi-writer.py:241-277](), [kimi-writer.py:486-529]()

---

# Page: Recovery and Persistence

# Recovery and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py
- tools/compression.py

</details>



## Purpose and Scope

This document describes the recovery and persistence mechanisms that enable the Kimi Writing Agent to save its progress and resume work after interruptions. It covers the automatic backup system, context summary file format, and recovery mode operation.

For information about how context is managed during active operation, see [Context Management and Token Limits](#3.3). For details on the main execution loop that triggers these backups, see [The Agentic Loop](#3.1).

**Sources:** [README.md:78-112](), [kimi-writer.py:30-34]()

---

## Persistence Strategy Overview

The system implements a three-tier persistence strategy to ensure no work is ever lost:

| Trigger Type | Condition | Implementation | Keep All Messages |
|-------------|-----------|----------------|-------------------|
| **Automatic Backup** | Every 50 iterations | `iteration % BACKUP_INTERVAL == 0` | Yes |
| **Manual Backup** | User interruption (Ctrl+C) | `KeyboardInterrupt` handler | Yes |
| **Final Backup** | Max iterations reached | `iteration >= MAX_ITERATIONS` | Yes |

All persistence operations use the same underlying mechanism: the `compress_context_impl()` function from [tools/compression.py](). Context summaries are saved as timestamped markdown files with the naming pattern `.context_summary_YYYYMMDD_HHMMSS.md`.

**Sources:** [kimi-writer.py:30-34](), [kimi-writer.py:264-277](), [kimi-writer.py:486-502](), [kimi-writer.py:509-529]()

---

## Backup Trigger Lifecycle

```mermaid
stateDiagram-v2
    [*] --> MainLoop: "Agent starts execution"
    
    MainLoop --> CheckIteration: "Begin iteration N"
    
    CheckIteration --> AutoBackupCheck: "Iteration check"
    
    AutoBackupCheck --> AutoBackup: "N % 50 == 0"
    AutoBackupCheck --> NormalExecution: "N % 50 != 0"
    
    AutoBackup --> CallCompression: "compress_context_impl()"
    
    state CallCompression {
        [*] --> KeepAll: "keep_recent=len(messages)"
        KeepAll --> GenerateSummary: "API summarization call"
        GenerateSummary --> SaveFile: "Write .context_summary_*.md"
        SaveFile --> [*]: "Return summary_file path"
    }
    
    CallCompression --> NormalExecution: "Auto-backup complete"
    
    NormalExecution --> APICall: "client.chat.completions.create()"
    
    APICall --> ProcessResponse: "Stream and reconstruct message"
    
    ProcessResponse --> UserInterrupt: "Ctrl+C pressed"
    ProcessResponse --> CheckTools: "No interrupt"
    
    UserInterrupt --> ManualBackup: "KeyboardInterrupt exception"
    
    ManualBackup --> CallCompression: "Save before exit"
    
    CallCompression --> ExitWithInfo: "Display recovery command"
    
    ExitWithInfo --> [*]: "sys.exit(0)"
    
    CheckTools --> TaskComplete: "No tool_calls"
    CheckTools --> MainLoop: "Has tool_calls, continue"
    
    TaskComplete --> [*]: "Normal completion"
    
    MainLoop --> MaxIterations: "N >= 300"
    
    MaxIterations --> FinalBackup: "Limit reached"
    
    FinalBackup --> CallCompression: "Save final state"
    
    CallCompression --> [*]: "Exit with recovery info"
    
    note right of AutoBackupCheck
        BACKUP_INTERVAL = 50
        Defined in kimi-writer.py:34
    end note
    
    note right of CallCompression
        All backup types use same
        compress_context_impl() function
    end note
```

**Diagram: Backup Trigger State Machine**

This diagram shows how the three backup scenarios (automatic, manual, final) all converge on the same `compress_context_impl()` function. The key distinction is the `keep_recent` parameter: backups preserve all messages by passing `keep_recent=len(messages)`, while compression for token management uses `keep_recent=10`.

**Sources:** [kimi-writer.py:230-277](), [kimi-writer.py:486-502](), [kimi-writer.py:509-529]()

---

## Context Summary File Structure

### File Naming and Location

Context summaries are saved with this naming pattern:

```
.context_summary_YYYYMMDD_HHMMSS.md
```

The leading dot (`.`) makes these files hidden in Unix-like systems. Files are saved in the active project folder if one exists, otherwise in the current directory.

**Sources:** [tools/compression.py:124-132]()

### File Content Structure

Context summary files follow this structure:

```mermaid
graph TB
    File[".context_summary_20250107_143022.md"]
    
    Header["# Context Summary"]
    Metadata["Metadata Section:<br/>- Generated timestamp<br/>- Messages compressed count<br/>- Messages retained count"]
    Separator["---<br/>(Horizontal rule)"]
    Summary["AI-Generated Summary:<br/>- Main task/goal<br/>- Key decisions<br/>- Files created<br/>- Progress made<br/>- Important context"]
    
    File --> Header
    Header --> Metadata
    Metadata --> Separator
    Separator --> Summary
    
    style File fill:#f9f9f9
    style Summary fill:#e8f4f8
```

**Diagram: Context Summary File Structure**

The file is written by [tools/compression.py:134-143](). The header and metadata are static template text, while the summary content is dynamically generated by an API call to the LLM using a specialized summarization prompt.

**Sources:** [tools/compression.py:124-143]()

### Summary Generation Process

```mermaid
flowchart LR
    subgraph "Input: messages_to_compress"
        MSG["List[Message]"]
    end
    
    subgraph "Build Conversation Text"
        ITERATE["Iterate messages"]
        CHECK_ROLE{"msg.role?"}
        
        ASSIST["Assistant:<br/>- reasoning_content<br/>- tool_calls<br/>- content"]
        TOOL["Tool:<br/>- name<br/>- content (truncated)"]
        USER["User:<br/>- content"]
        
        CONCAT["Concatenate all<br/>into conversation_text"]
    end
    
    subgraph "API Summarization"
        PROMPT["summary_prompt +<br/>conversation_text"]
        API["client.chat.completions.create()"]
        RESPONSE["summary content"]
    end
    
    subgraph "File Output"
        CONSTRUCT["Construct markdown:<br/>Header + Metadata + Summary"]
        WRITE["Write to file:<br/>.context_summary_{timestamp}.md"]
    end
    
    MSG --> ITERATE
    ITERATE --> CHECK_ROLE
    CHECK_ROLE --> ASSIST
    CHECK_ROLE --> TOOL
    CHECK_ROLE --> USER
    
    ASSIST --> CONCAT
    TOOL --> CONCAT
    USER --> CONCAT
    
    CONCAT --> PROMPT
    PROMPT --> API
    API --> RESPONSE
    
    RESPONSE --> CONSTRUCT
    CONSTRUCT --> WRITE
    
    style API fill:#f9f9f9
    style WRITE fill:#e8f4f8
```

**Diagram: Summary Generation Pipeline**

The summarization process extracts key information from different message types. For assistant messages, it includes reasoning content (truncated to 500 chars), tool calls, and regular content. Tool results are truncated to 200 characters. This extracted text is sent to the LLM with a structured prompt requesting a comprehensive summary.

**Sources:** [tools/compression.py:58-114]()

---

## Automatic Backup Implementation

### Backup Interval Check

The automatic backup system checks the iteration counter before each API call:

```python
# From kimi-writer.py:264-277
if iteration % BACKUP_INTERVAL == 0:
    print(f"💾 Auto-backup (iteration {iteration})...")
    try:
        compression_result = compress_context_impl(
            messages=messages,
            client=client,
            model=MODEL_NAME,
            keep_recent=len(messages)  # Keep all messages, just save summary
        )
        if compression_result.get("summary_file"):
            print(f"✓ Backup saved: {os.path.basename(compression_result['summary_file'])}\n")
    except Exception as e:
        print(f"⚠️  Warning: Backup failed: {e}\n")
```

The `BACKUP_INTERVAL` constant is set to 50 at [kimi-writer.py:34](). The key parameter is `keep_recent=len(messages)`, which preserves the entire message history while still generating a summary file.

**Sources:** [kimi-writer.py:34](), [kimi-writer.py:264-277]()

### Backup vs. Compression

The distinction between backup and compression operations:

| Operation | Purpose | `keep_recent` Value | Messages Retained | Summary Saved |
|-----------|---------|-------------------|-------------------|---------------|
| **Backup** | Save progress for recovery | `len(messages)` | All messages | Yes |
| **Compression** | Reduce token count | `10` | Last 10 messages | Yes |

Both operations call the same function, but backups are non-destructive to the message history.

**Sources:** [tools/compression.py:12-46](), [kimi-writer.py:244-258](), [kimi-writer.py:268-272]()

---

## Recovery Mode Operation

### Loading Context Summaries

Recovery mode is triggered by the `--recover` command-line flag:

```bash
python kimi-writer.py --recover output/my_project/.context_summary_20250107_143022.md
```

The `load_context_from_file()` function reads the summary file:

```mermaid
flowchart TD
    CLI["Command line:<br/>--recover flag + file path"]
    
    PARSE["get_user_input():<br/>argparse parses arguments"]
    
    CHECK{"args.recover<br/>present?"}
    
    LOAD["load_context_from_file(path)"]
    
    READ["Open file, read content"]
    
    ERROR{"Exception<br/>occurred?"}
    
    EXIT["Print error, sys.exit(1)"]
    
    RETURN["Return (content, True)"]
    
    INIT["Main loop initializes<br/>message history"]
    
    CLI --> PARSE
    PARSE --> CHECK
    CHECK -->|Yes| LOAD
    CHECK -->|No| RETURN
    
    LOAD --> READ
    READ --> ERROR
    ERROR -->|Yes| EXIT
    ERROR -->|No| RETURN
    
    RETURN --> INIT
    
    style LOAD fill:#f9f9f9
    style INIT fill:#e8f4f8
```

**Diagram: Recovery Mode File Loading Flow**

The `load_context_from_file()` function at [kimi-writer.py:37-54]() handles file reading with error handling. If the file cannot be read, the program exits immediately rather than attempting to continue.

**Sources:** [kimi-writer.py:37-54](), [kimi-writer.py:57-116]()

### Message History Initialization

When recovery mode is active, the message history is initialized differently:

```python
# From kimi-writer.py:199-215
messages = [
    {"role": "system", "content": get_system_prompt()}
]

if is_recovery:
    messages.append({
        "role": "user",
        "content": f"[RECOVERED CONTEXT]\n\n{user_prompt}\n\n[END RECOVERED CONTEXT]\n\nPlease continue the work from where we left off."
    })
    print("🔄 Recovery mode: Continuing from previous context\n")
else:
    messages.append({
        "role": "user",
        "content": user_prompt
    })
    print(f"\n📝 Task: {user_prompt}\n")
```

The recovered context is wrapped in special markers `[RECOVERED CONTEXT]` and `[END RECOVERED CONTEXT]` to help the LLM understand it's resuming previous work. This wrapping technique provides clear semantic boundaries for the model.

**Sources:** [kimi-writer.py:199-215]()

---

## Manual Interruption Handling

### KeyboardInterrupt Exception

The main loop includes a handler for user interruption:

```python
# From kimi-writer.py:486-502
except KeyboardInterrupt:
    print("\n\n⚠️  Interrupted by user. Saving context...")
    # Save current context before exiting
    try:
        compression_result = compress_context_impl(
            messages=messages,
            client=client,
            model=MODEL_NAME,
            keep_recent=len(messages)
        )
        if compression_result.get("summary_file"):
            print(f"✓ Context saved to: {compression_result['summary_file']}")
            print(f"\nTo resume, run:")
            print(f"  python kimi-writer.py --recover {compression_result['summary_file']}")
    except:
        pass
    sys.exit(0)
```

When the user presses Ctrl+C, the agent saves the current state and displays the exact command needed to resume work. The bare `except:` clause ensures the program exits even if the save operation fails.

**Sources:** [kimi-writer.py:486-502]()

---

## Recovery Workflow Example

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as kimi-writer.py
    participant Load as load_context_from_file()
    participant File as .context_summary_*.md
    participant Main as main() loop
    participant Agent as LLM Agent
    
    U->>CLI: python kimi-writer.py --recover<br/>output/proj/.context_summary_20250107_143022.md
    
    CLI->>Load: Call with file path
    Load->>File: Open and read
    File-->>Load: File content (summary)
    Load-->>CLI: Return content
    
    CLI->>Main: Initialize with is_recovery=True
    
    Main->>Main: Create system message
    Main->>Main: Wrap summary in<br/>[RECOVERED CONTEXT] markers
    Main->>Main: Append as user message
    
    Main->>Agent: First API call with<br/>recovered context
    
    Agent-->>Main: Response continues work
    
    Main->>Main: Normal agentic loop continues
    
    Note over Main: Auto-backups every 50 iterations<br/>create new summary files
```

**Diagram: Recovery Mode Sequence**

This sequence shows how a recovery session flows from command-line input through file loading and message initialization. The recovered summary becomes a user message that the agent interprets as continuation context.

**Sources:** [kimi-writer.py:37-54](), [kimi-writer.py:90-116](), [kimi-writer.py:199-215]()

---

## Persistence File Locations

### Directory Structure

```mermaid
graph TB
    Root["output/"]
    Proj1["project_name/"]
    Proj2["another_project/"]
    
    Files1["Generated Content:<br/>chapter_01.md<br/>chapter_02.md<br/>..."]
    Summary1["Context Summaries:<br/>.context_summary_20250107_143022.md<br/>.context_summary_20250107_145530.md<br/>..."]
    
    Files2["Generated Content:<br/>story_1.md<br/>story_2.md<br/>..."]
    Summary2["Context Summaries:<br/>.context_summary_*.md"]
    
    Root --> Proj1
    Root --> Proj2
    
    Proj1 --> Files1
    Proj1 --> Summary1
    
    Proj2 --> Files2
    Proj2 --> Summary2
    
    style Summary1 fill:#f9f9f9
    style Summary2 fill:#f9f9f9
```

**Diagram: Output Directory Structure with Context Summaries**

Context summaries are saved in the same directory as the project's generated content. The `get_active_project_folder()` function from [tools/project.py]() determines this location. If no project folder exists, summaries are saved in the current directory.

**Sources:** [tools/compression.py:125-132](), [tools/project.py]()

---

## Best Practices

### For Long-Running Tasks

1. **Monitor backup messages**: Auto-backups print confirmation with the filename
2. **Note the iteration count**: Know when the next auto-backup will occur (multiples of 50)
3. **Don't delete summaries**: Keep all `.context_summary_*.md` files until task completion

### For Recovery

1. **Use the latest summary**: Sort by timestamp (filename includes `YYYYMMDD_HHMMSS`)
2. **Check the summary content**: Open the file to verify it contains your work
3. **Start fresh if needed**: Recovery is optional; you can always start a new task

### For Development

1. **Test recovery early**: Try interrupting and recovering during development
2. **Backup manually**: Press Ctrl+C if you need to stop work intentionally
3. **Clean up old summaries**: After successful completion, old summaries can be archived

**Sources:** [README.md:175-185](), [kimi-writer.py:486-529]()

---

## Compression Result Data Structure

The `compress_context_impl()` function returns a dictionary with these fields:

| Field | Type | Description |
|-------|------|-------------|
| `compressed_messages` | `List[Dict]` | New message list (system + summary + recent) |
| `summary_file` | `str` | Path to saved `.context_summary_*.md` file |
| `tokens_saved` | `int` | Estimated token reduction (rough calculation) |
| `messages_compressed` | `int` | Number of messages that were summarized |
| `messages_retained` | `int` | Number of recent messages kept uncompressed |
| `message` | `str` | Human-readable status message |

For backup operations (where `keep_recent=len(messages)`), the `compressed_messages` list remains identical to the input, but the summary file is still generated for recovery purposes.

**Sources:** [tools/compression.py:166-173]()

---

## Token Estimation for Summaries

The `compress_context_impl()` function estimates token savings:

```python
# From tools/compression.py:161-164
original_length = sum(len(str(m)) for m in messages_to_compress)
compressed_length = len(summary)
estimated_tokens_saved = (original_length - compressed_length) // 4  # Rough estimate
```

This is a rough heuristic (4 characters per token) used for display purposes. Actual token counts are calculated by the `estimate_token_count()` function which makes API calls to the tokenization endpoint. See [Token Estimation](#6.3) for details.

**Sources:** [tools/compression.py:161-164](), [utils.py]()

---

# Page: Architecture Deep Dive

# Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py

</details>



This document provides detailed technical documentation of the Kimi Writing Agent's internal architecture, focusing on the core execution engine in `kimi-writer.py` and how it orchestrates the agentic loop, message history management, streaming response processing, and tool execution.

**Scope**: This page covers the architectural design and component interactions of the main agent system. For specific implementation details, see the child pages:
- [4.1](#4.1) - Main execution loop lifecycle
- [4.2](#4.2) - Message history structure and state management
- [4.3](#4.3) - Streaming API response processing
- [4.4](#4.4) - Tool call dispatch and execution

For tool implementations themselves, see [5 - Tools Reference](#5). For configuration and utilities, see [6 - Utilities and Configuration](#6).

---

## System Architecture Overview

The Kimi Writing Agent is structured as a single-threaded, synchronous Python application with a main event loop that orchestrates API calls, tool execution, and state management. The architecture emphasizes streaming responses and persistent state for recovery.

**Core Component Mapping to Code Entities**

```mermaid
graph TB
    subgraph "Entry Point [kimi-writer.py]"
        MAIN["main()<br/>[kimi-writer.py:171-530]"]
        GET_INPUT["get_user_input()<br/>[kimi-writer.py:57-116]"]
        LOAD_CONTEXT["load_context_from_file()<br/>[kimi-writer.py:37-54]"]
    end
    
    subgraph "Configuration Layer"
        ENV_VARS["Environment Variables<br/>MOONSHOT_API_KEY<br/>MOONSHOT_BASE_URL"]
        DOTENV["load_dotenv()<br/>[kimi-writer.py:18]"]
        CONSTANTS["Constants:<br/>MAX_ITERATIONS=300<br/>TOKEN_LIMIT=200000<br/>COMPRESSION_THRESHOLD=180000<br/>BACKUP_INTERVAL=50<br/>[kimi-writer.py:30-34]"]
    end
    
    subgraph "OpenAI Client"
        CLIENT["client: OpenAI<br/>[kimi-writer.py:191-194]"]
        STREAM["client.chat.completions.create()<br/>stream=True<br/>[kimi-writer.py:283-290]"]
    end
    
    subgraph "Utilities Module [utils.py]"
        SYS_PROMPT["get_system_prompt()<br/>[utils.py]"]
        TOOL_DEFS["get_tool_definitions()<br/>[utils.py]"]
        TOOL_MAP["get_tool_map()<br/>[utils.py]"]
        TOKEN_EST["estimate_token_count()<br/>[utils.py]"]
    end
    
    subgraph "Message History State"
        MESSAGES["messages: List[Dict[str, Any]]<br/>[kimi-writer.py:200-214]"]
        CONVERT["convert_message_for_api()<br/>[kimi-writer.py:119-168]"]
    end
    
    subgraph "Streaming Response Handling"
        ACCUMULATE["Accumulators:<br/>reasoning_content: str<br/>content_text: str<br/>tool_calls_data: List[Dict]<br/>[kimi-writer.py:293-295]"]
        RECONSTRUCT["ReconstructedMessage<br/>[kimi-writer.py:392-416]"]
    end
    
    subgraph "Tools Module"
        COMPRESS["compress_context_impl()<br/>[tools/compression.py]"]
        TOOL_EXEC["Tool Dispatch Logic<br/>[kimi-writer.py:432-484]"]
    end
    
    GET_INPUT --> MAIN
    LOAD_CONTEXT --> GET_INPUT
    
    DOTENV --> ENV_VARS
    ENV_VARS --> CLIENT
    CONSTANTS --> MAIN
    
    MAIN --> SYS_PROMPT
    MAIN --> TOOL_DEFS
    MAIN --> TOOL_MAP
    MAIN --> TOKEN_EST
    
    SYS_PROMPT --> MESSAGES
    MESSAGES --> STREAM
    
    STREAM --> ACCUMULATE
    ACCUMULATE --> RECONSTRUCT
    RECONSTRUCT --> CONVERT
    CONVERT --> MESSAGES
    
    MAIN --> COMPRESS
    TOOL_EXEC --> COMPRESS
    TOOL_EXEC --> TOOL_MAP
    
    RECONSTRUCT --> TOOL_EXEC
    TOOL_EXEC --> MESSAGES
```

**Sources**: [kimi-writer.py:1-535](), [utils.py](), [tools/compression.py]()

---

## Main Execution Flow

The `main()` function at [kimi-writer.py:171-530]() implements the complete agent lifecycle from initialization through iterative execution to completion or interruption.

**Execution Pipeline**

```mermaid
flowchart TD
    START["Program Entry<br/>__name__ == '__main__'<br/>[kimi-writer.py:532-533]"]
    
    INIT_ENV["Load Environment<br/>load_dotenv()<br/>[kimi-writer.py:18]"]
    
    CHECK_KEY{"MOONSHOT_API_KEY<br/>exists?<br/>[kimi-writer.py:175-179]"}
    
    CREATE_CLIENT["Initialize OpenAI Client<br/>client = OpenAI(api_key, base_url)<br/>[kimi-writer.py:191-194]"]
    
    GET_INPUT["Get User Input<br/>get_user_input()<br/>Returns: (prompt, is_recovery)<br/>[kimi-writer.py:197]"]
    
    INIT_MESSAGES["Initialize messages list<br/>messages = [system_prompt]<br/>[kimi-writer.py:200-202]"]
    
    CHECK_RECOVERY{"is_recovery?<br/>[kimi-writer.py:204]"}
    
    ADD_RECOVERY["Append recovered context<br/>with [RECOVERED CONTEXT] wrapper<br/>[kimi-writer.py:205-209]"]
    
    ADD_PROMPT["Append user prompt<br/>[kimi-writer.py:211-214]"]
    
    GET_TOOLS["Get Tool Definitions<br/>tools = get_tool_definitions()<br/>tool_map = get_tool_map()<br/>[kimi-writer.py:218-219]"]
    
    LOOP_START["for iteration in range(1, MAX_ITERATIONS+1)<br/>[kimi-writer.py:231]"]
    
    TOKEN_CHECK["estimate_token_count()<br/>[kimi-writer.py:238]"]
    
    CHECK_COMPRESS{"token_count >=<br/>COMPRESSION_THRESHOLD?<br/>[kimi-writer.py:242]"}
    
    AUTO_COMPRESS["compress_context_impl()<br/>Update messages<br/>[kimi-writer.py:244-258]"]
    
    CHECK_BACKUP{"iteration % BACKUP_INTERVAL<br/>== 0?<br/>[kimi-writer.py:265]"}
    
    AUTO_BACKUP["compress_context_impl()<br/>keep_recent=len(messages)<br/>[kimi-writer.py:268-277]"]
    
    API_CALL["client.chat.completions.create()<br/>stream=True<br/>[kimi-writer.py:283-290]"]
    
    PROCESS_STREAM["Process Stream Chunks<br/>Accumulate reasoning, content, tool_calls<br/>[kimi-writer.py:293-389]"]
    
    BUILD_MESSAGE["Reconstruct Message<br/>ReconstructedMessage()<br/>[kimi-writer.py:392-417]"]
    
    APPEND_MSG["messages.append(<br/>convert_message_for_api(message))<br/>[kimi-writer.py:421]"]
    
    CHECK_TOOLS{"message.tool_calls<br/>exists?<br/>[kimi-writer.py:424]"}
    
    COMPLETE["Task Completed<br/>break<br/>[kimi-writer.py:425-430]"]
    
    EXEC_TOOLS["Execute Each Tool Call<br/>tool_map.get(func_name)<br/>[kimi-writer.py:432-476]"]
    
    APPEND_RESULTS["Append tool result messages<br/>role='tool'<br/>[kimi-writer.py:478-484]"]
    
    CONTINUE["Continue to next iteration"]
    
    MAX_ITER["iteration >= MAX_ITERATIONS<br/>[kimi-writer.py:510]"]
    
    FINAL_SAVE["Final Context Save<br/>compress_context_impl()<br/>[kimi-writer.py:518-529]"]
    
    EXIT["sys.exit()"]
    
    START --> INIT_ENV
    INIT_ENV --> CHECK_KEY
    CHECK_KEY -->|No| EXIT
    CHECK_KEY -->|Yes| CREATE_CLIENT
    CREATE_CLIENT --> GET_INPUT
    GET_INPUT --> INIT_MESSAGES
    INIT_MESSAGES --> CHECK_RECOVERY
    CHECK_RECOVERY -->|Yes| ADD_RECOVERY
    CHECK_RECOVERY -->|No| ADD_PROMPT
    ADD_RECOVERY --> GET_TOOLS
    ADD_PROMPT --> GET_TOOLS
    GET_TOOLS --> LOOP_START
    
    LOOP_START --> TOKEN_CHECK
    TOKEN_CHECK --> CHECK_COMPRESS
    CHECK_COMPRESS -->|Yes| AUTO_COMPRESS
    CHECK_COMPRESS -->|No| CHECK_BACKUP
    AUTO_COMPRESS --> CHECK_BACKUP
    CHECK_BACKUP -->|Yes| AUTO_BACKUP
    CHECK_BACKUP -->|No| API_CALL
    AUTO_BACKUP --> API_CALL
    
    API_CALL --> PROCESS_STREAM
    PROCESS_STREAM --> BUILD_MESSAGE
    BUILD_MESSAGE --> APPEND_MSG
    APPEND_MSG --> CHECK_TOOLS
    CHECK_TOOLS -->|No| COMPLETE
    CHECK_TOOLS -->|Yes| EXEC_TOOLS
    EXEC_TOOLS --> APPEND_RESULTS
    APPEND_RESULTS --> CONTINUE
    CONTINUE --> LOOP_START
    
    COMPLETE --> EXIT
    LOOP_START --> MAX_ITER
    MAX_ITER --> FINAL_SAVE
    FINAL_SAVE --> EXIT
```

**Sources**: [kimi-writer.py:171-530]()

---

## Core Data Structures

### Message History Structure

The `messages` list at [kimi-writer.py:200-214]() is the central state container for the agent's conversation history. It is a `List[Dict[str, Any]]` where each dictionary represents a message in the OpenAI chat format.

**Message Types and Schemas**

| Message Role | Required Fields | Optional Fields | Created At |
|--------------|----------------|-----------------|------------|
| `system` | `role`, `content` | - | [kimi-writer.py:200-202]() |
| `user` | `role`, `content` | - | [kimi-writer.py:205-214]() |
| `assistant` | `role` | `content`, `reasoning_content`, `tool_calls` | [kimi-writer.py:421]() |
| `tool` | `role`, `tool_call_id`, `name`, `content` | - | [kimi-writer.py:478-484]() |

**Assistant Message Structure**

When converting assistant messages via `convert_message_for_api()` at [kimi-writer.py:119-168](), the function preserves these fields:

- `role`: Always `"assistant"`
- `content`: Text content if present (optional)
- `reasoning_content`: Internal reasoning from kimi-k2-thinking model (optional)
- `tool_calls`: Array of tool call objects (optional)

Each tool call in `tool_calls` has this structure:
```python
{
    "id": str,           # Unique identifier for this tool call
    "type": "function",
    "function": {
        "name": str,     # Tool function name
        "arguments": str # JSON-encoded arguments
    }
}
```

**Tool Result Message Structure**

Tool result messages at [kimi-writer.py:478-484]() follow this format:
```python
{
    "role": "tool",
    "tool_call_id": str,  # References the original tool call
    "name": str,          # Tool function name
    "content": str        # String representation of result
}
```

**Sources**: [kimi-writer.py:119-168](), [kimi-writer.py:200-214](), [kimi-writer.py:421](), [kimi-writer.py:478-484]()

---

## Streaming Architecture

The agent uses the OpenAI streaming API to provide real-time feedback during generation. The streaming architecture accumulates partial responses into complete message objects.

**Streaming Response Accumulation**

```mermaid
stateDiagram-v2
    [*] --> InitializeAccumulators
    
    InitializeAccumulators: reasoning_content = ""
    InitializeAccumulators: content_text = ""
    InitializeAccumulators: tool_calls_data = []
    InitializeAccumulators: [kimi-writer.py:293-295]
    
    InitializeAccumulators --> ProcessStream
    
    state ProcessStream {
        [*] --> ReceiveChunk
        
        ReceiveChunk --> CheckDelta: chunk received
        
        CheckDelta --> ProcessReasoning: delta.reasoning_content?
        CheckDelta --> ProcessContent: delta.content?
        CheckDelta --> ProcessToolCall: delta.tool_calls?
        CheckDelta --> ReceiveChunk: None
        
        ProcessReasoning --> PrintReasoning: "[kimi-writer.py:318-326]"
        PrintReasoning --> AccumulateReasoning
        AccumulateReasoning --> ReceiveChunk
        
        ProcessContent --> PrintContent: "[kimi-writer.py:329-340]"
        PrintContent --> AccumulateContent
        AccumulateContent --> ReceiveChunk
        
        ProcessToolCall --> ExtendToolCallsArray: "[kimi-writer.py:346-352]"
        ExtendToolCallsArray --> UpdateToolCallData
        UpdateToolCallData --> ShowProgress: "[kimi-writer.py:377-380]"
        ShowProgress --> ReceiveChunk
        
        ReceiveChunk --> CheckFinish: finish_reason?
        CheckFinish --> [*]: stream complete
    }
    
    ProcessStream --> ReconstructMessage
    
    ReconstructMessage: Create ReconstructedMessage
    ReconstructMessage: Set role = "assistant"
    ReconstructMessage: Set content = content_text
    ReconstructMessage: Set reasoning_content = reasoning_content
    ReconstructMessage: Convert tool_calls_data to tool_calls
    ReconstructMessage: [kimi-writer.py:392-417]
    
    ReconstructMessage --> [*]
```

**Accumulator Variables**

The streaming loop at [kimi-writer.py:293-389]() maintains three primary accumulators:

1. **`reasoning_content: str`** - Accumulates `delta.reasoning_content` chunks
2. **`content_text: str`** - Accumulates `delta.content` chunks  
3. **`tool_calls_data: List[Dict]`** - Accumulates tool call information by index

Each `tool_calls_data` entry has this structure during accumulation:
```python
{
    "id": str | None,
    "type": "function",
    "function": {
        "name": str,        # Accumulated from first delta
        "arguments": str    # Concatenated from all deltas
    },
    "chars_received": int  # Counter for progress display
}
```

**Sources**: [kimi-writer.py:283-417]()

---

## Tool Execution Architecture

Tool execution occurs when the assistant message contains `tool_calls`. The system dispatches each tool call to its implementation and feeds results back into the message history.

**Tool Call Dispatch Flow**

```mermaid
graph TB
    CHECK_TOOLS["Check message.tool_calls<br/>[kimi-writer.py:424]"]
    
    NO_TOOLS["No tool calls → Task Complete<br/>break loop<br/>[kimi-writer.py:425-430]"]
    
    ITERATE_CALLS["for tool_call in message.tool_calls<br/>[kimi-writer.py:435]"]
    
    EXTRACT_DATA["Extract:<br/>func_name = tool_call.function.name<br/>args_str = tool_call.function.arguments<br/>[kimi-writer.py:436-437]"]
    
    PARSE_ARGS["Parse Arguments:<br/>args = json.loads(args_str)<br/>[kimi-writer.py:440-442]"]
    
    LOOKUP_TOOL["Get Implementation:<br/>tool_func = tool_map.get(func_name)<br/>[kimi-writer.py:448]"]
    
    CHECK_EXISTS{"tool_func<br/>exists?<br/>[kimi-writer.py:450]"}
    
    ERROR_UNKNOWN["result = 'Error: Unknown tool'<br/>[kimi-writer.py:451-452]"]
    
    CHECK_COMPRESS{"func_name ==<br/>'compress_context'?<br/>[kimi-writer.py:455]"}
    
    CALL_COMPRESS["compress_context_impl(<br/>messages, client,<br/>model, keep_recent=10)<br/>[kimi-writer.py:456-462]"]
    
    UPDATE_MESSAGES["messages = result_data['compressed_messages']<br/>[kimi-writer.py:465-466]"]
    
    CALL_REGULAR["result = tool_func(**args)<br/>[kimi-writer.py:469]"]
    
    CREATE_RESULT["Create Tool Result Message:<br/>role='tool'<br/>tool_call_id=tool_call.id<br/>name=func_name<br/>content=str(result)<br/>[kimi-writer.py:478-483]"]
    
    APPEND_RESULT["messages.append(tool_message)<br/>[kimi-writer.py:484]"]
    
    NEXT_TOOL["Next tool call"]
    
    CONTINUE_LOOP["Continue to next iteration<br/>of main loop"]
    
    CHECK_TOOLS -->|None| NO_TOOLS
    CHECK_TOOLS -->|Exists| ITERATE_CALLS
    
    ITERATE_CALLS --> EXTRACT_DATA
    EXTRACT_DATA --> PARSE_ARGS
    PARSE_ARGS --> LOOKUP_TOOL
    LOOKUP_TOOL --> CHECK_EXISTS
    
    CHECK_EXISTS -->|No| ERROR_UNKNOWN
    CHECK_EXISTS -->|Yes| CHECK_COMPRESS
    
    CHECK_COMPRESS -->|Yes| CALL_COMPRESS
    CHECK_COMPRESS -->|No| CALL_REGULAR
    
    CALL_COMPRESS --> UPDATE_MESSAGES
    UPDATE_MESSAGES --> CREATE_RESULT
    CALL_REGULAR --> CREATE_RESULT
    ERROR_UNKNOWN --> CREATE_RESULT
    
    CREATE_RESULT --> APPEND_RESULT
    APPEND_RESULT --> NEXT_TOOL
    NEXT_TOOL --> ITERATE_CALLS
    ITERATE_CALLS --> CONTINUE_LOOP
```

**Tool Map Structure**

The `tool_map` dictionary from `get_tool_map()` in utils.py maps function names to Python callable implementations:

```python
{
    "create_project": create_project_impl,  # from tools.project
    "write_file": write_file_impl,          # from tools.writer
    "compress_context": compress_context_impl # from tools.compression
}
```

**Special Handling: compress_context**

The `compress_context` tool at [kimi-writer.py:455-466]() receives special handling because it:
1. Requires extra parameters (`messages`, `client`, `model`) not in the tool call arguments
2. Modifies the `messages` list directly by replacing it with a compressed version
3. Returns a `dict` with `compressed_messages` key rather than a simple string result

**Sources**: [kimi-writer.py:424-484](), [utils.py]()

---

## Token Management and Auto-Compression

Token management ensures the agent operates within the 200K token limit of the kimi-k2-thinking model. The system implements two-tier compression: automatic and on-demand.

**Token Monitoring Flow**

```mermaid
graph TB
    ITER_START["Iteration Start<br/>[kimi-writer.py:231]"]
    
    ESTIMATE["estimate_token_count(<br/>base_url, api_key,<br/>MODEL_NAME, messages)<br/>[kimi-writer.py:238]"]
    
    DISPLAY["Display Token Usage:<br/>'{count:,}/{TOKEN_LIMIT:,} ({percent:.1f}%)'<br/>[kimi-writer.py:239]"]
    
    CHECK_THRESH{"token_count >=<br/>COMPRESSION_THRESHOLD?<br/>(180000 tokens)<br/>[kimi-writer.py:242]"}
    
    TRIGGER_COMPRESS["Print Warning<br/>'⚠️ Approaching token limit!'<br/>[kimi-writer.py:243]"]
    
    COMPRESS["compress_context_impl(<br/>messages, client,<br/>model, keep_recent=10)<br/>[kimi-writer.py:244-249]"]
    
    UPDATE_MSGS["messages = compressed_messages<br/>[kimi-writer.py:251-252]"]
    
    RECALC["Recalculate Token Count<br/>estimate_token_count(...)<br/>[kimi-writer.py:257-258]"]
    
    CHECK_BACKUP{"iteration %<br/>BACKUP_INTERVAL == 0?<br/>(every 50 iterations)<br/>[kimi-writer.py:265]"}
    
    BACKUP["compress_context_impl(<br/>messages, client, model,<br/>keep_recent=len(messages))<br/>[kimi-writer.py:268-273]"]
    
    SAVE_FILE["Save to .context_summary_*.md<br/>[kimi-writer.py:274-275]"]
    
    CONTINUE["Continue to API Call"]
    
    ITER_START --> ESTIMATE
    ESTIMATE --> DISPLAY
    DISPLAY --> CHECK_THRESH
    
    CHECK_THRESH -->|No| CHECK_BACKUP
    CHECK_THRESH -->|Yes| TRIGGER_COMPRESS
    TRIGGER_COMPRESS --> COMPRESS
    COMPRESS --> UPDATE_MSGS
    UPDATE_MSGS --> RECALC
    RECALC --> CHECK_BACKUP
    
    CHECK_BACKUP -->|Yes| BACKUP
    CHECK_BACKUP -->|No| CONTINUE
    BACKUP --> SAVE_FILE
    SAVE_FILE --> CONTINUE
```

**Compression Strategy**

The system uses different `keep_recent` values depending on the compression trigger:

| Trigger | keep_recent Value | Purpose | Location |
|---------|------------------|---------|----------|
| Auto-compression (≥180K tokens) | 10 | Aggressively reduce history | [kimi-writer.py:248]() |
| Auto-backup (every 50 iterations) | `len(messages)` | Preserve full history in summary | [kimi-writer.py:272]() |
| Manual interrupt (Ctrl+C) | `len(messages)` | Preserve full history for recovery | [kimi-writer.py:494]() |
| Max iterations reached | `len(messages)` | Preserve full history for recovery | [kimi-writer.py:522]() |

**Token Estimation**

Token counting uses the Moonshot API's special endpoint via `estimate_token_count()` from utils.py. If estimation fails, the system continues with `token_count = 0` and prints a warning at [kimi-writer.py:260-262]().

**Sources**: [kimi-writer.py:231-277](), [kimi-writer.py:486-529]()

---

## Recovery and Persistence

The agent implements a robust persistence mechanism that saves context summaries to disk at regular intervals and critical points, enabling session recovery.

**Persistence Triggers**

```mermaid
graph LR
    subgraph "Auto-Triggers"
        AUTO_BACKUP["Auto-Backup Trigger<br/>iteration % 50 == 0<br/>[kimi-writer.py:265-277]"]
        AUTO_COMPRESS["Auto-Compression Trigger<br/>token_count >= 180000<br/>[kimi-writer.py:242-258]"]
    end
    
    subgraph "Manual Triggers"
        INTERRUPT["Keyboard Interrupt<br/>Ctrl+C<br/>[kimi-writer.py:486-502]"]
        MAX_ITER["Max Iterations<br/>iteration >= 300<br/>[kimi-writer.py:510-529]"]
    end
    
    subgraph "Persistence Layer"
        COMPRESS_IMPL["compress_context_impl()<br/>[tools/compression.py]"]
        SUMMARY_FILE["*.context_summary_YYYYMMDD_HHMMSS.md<br/>Timestamped summary file"]
    end
    
    subgraph "Recovery"
        RECOVER_FLAG["--recover flag<br/>[kimi-writer.py:83-93]"]
        LOAD_CONTEXT["load_context_from_file()<br/>[kimi-writer.py:37-54]"]
        WRAP_CONTEXT["Wrap with [RECOVERED CONTEXT]<br/>[kimi-writer.py:205-209]"]
    end
    
    AUTO_BACKUP --> COMPRESS_IMPL
    AUTO_COMPRESS --> COMPRESS_IMPL
    INTERRUPT --> COMPRESS_IMPL
    MAX_ITER --> COMPRESS_IMPL
    
    COMPRESS_IMPL --> SUMMARY_FILE
    
    SUMMARY_FILE -.->|enables| RECOVER_FLAG
    RECOVER_FLAG --> LOAD_CONTEXT
    LOAD_CONTEXT --> WRAP_CONTEXT
```

**Recovery Context Format**

When loading a recovery file at [kimi-writer.py:205-209](), the content is wrapped in special markers:

```python
{
    "role": "user",
    "content": "[RECOVERED CONTEXT]\n\n{loaded_content}\n\n[END RECOVERED CONTEXT]\n\nPlease continue the work from where we left off."
}
```

This wrapper signals to the agent that it's continuing previous work rather than starting fresh.

**Recovery File Locations**

Context summary files are saved by `compress_context_impl()` in the active project folder. The filename pattern is:
```
output/{project_name}/.context_summary_YYYYMMDD_HHMMSS.md
```

The leading dot (`.`) makes the file hidden on Unix-like systems, keeping the output directory clean.

**Sources**: [kimi-writer.py:37-54](), [kimi-writer.py:83-93](), [kimi-writer.py:205-209](), [kimi-writer.py:265-277](), [kimi-writer.py:486-529](), [tools/compression.py]()

---

## Error Handling and Edge Cases

The agent implements error handling at several critical points to ensure robustness during long-running tasks.

**Error Handling Locations**

| Error Type | Location | Behavior |
|------------|----------|----------|
| Missing API key | [kimi-writer.py:175-179]() | Print error message, `sys.exit(1)` |
| Context file load failure | [kimi-writer.py:52-54]() | Print error, `sys.exit(1)` |
| Token estimation failure | [kimi-writer.py:260-262]() | Print warning, continue with `token_count = 0` |
| Backup failure | [kimi-writer.py:276-277]() | Print warning, continue execution |
| JSON parse error in tool args | [kimi-writer.py:441-442]() | Use empty dict `{}` |
| Unknown tool name | [kimi-writer.py:450-452]() | Return error message as tool result |
| API call error | [kimi-writer.py:504-507]() | Print error, continue to next iteration |
| Keyboard interrupt | [kimi-writer.py:486-502]() | Save context, print recovery instructions, exit |

**Edge Case: Empty Tool Calls Array**

At [kimi-writer.py:424](), if `message.tool_calls` is `None` or empty, the agent interprets this as task completion and breaks the loop. This is the standard termination condition.

**Edge Case: Streaming Chunk Processing**

The streaming loop at [kimi-writer.py:306-380]() handles several edge cases:
- Chunks with no choices (skip)
- Delta with only role (first chunk, set role)
- Tool calls that arrive in multiple chunks (accumulate by index)
- Missing tool call IDs (only add to reconstructed message if ID exists)

**Sources**: [kimi-writer.py:52-54](), [kimi-writer.py:175-179](), [kimi-writer.py:260-262](), [kimi-writer.py:276-277](), [kimi-writer.py:306-380](), [kimi-writer.py:424](), [kimi-writer.py:441-442](), [kimi-writer.py:450-452](), [kimi-writer.py:486-507]()

---

## Initialization and Configuration

The agent initialization process occurs at the start of `main()` and involves environment loading, API client creation, and initial message history setup.

**Initialization Sequence**

```mermaid
sequenceDiagram
    participant Script as kimi-writer.py
    participant Env as .env file
    participant Dotenv as load_dotenv()
    participant Utils as utils.py
    participant Client as OpenAI Client
    participant User as User Input
    
    Note over Script: Module-level execution
    Script->>Dotenv: load_dotenv()
    Dotenv->>Env: Read .env file
    Env-->>Dotenv: Return key-value pairs
    Dotenv-->>Script: Set environment variables
    
    Note over Script: main() function starts
    Script->>Env: os.getenv("MOONSHOT_API_KEY")
    Env-->>Script: Return API key or None
    
    alt API key missing
        Script->>Script: Print error, sys.exit(1)
    end
    
    Script->>Env: os.getenv("MOONSHOT_BASE_URL", default)
    Env-->>Script: Return base URL
    
    Script->>Client: OpenAI(api_key, base_url)
    Client-->>Script: Return client instance
    
    Script->>User: get_user_input()
    User-->>Script: Return (prompt, is_recovery)
    
    Script->>Utils: get_system_prompt()
    Utils-->>Script: Return system prompt string
    
    Script->>Script: messages = [{"role": "system", "content": ...}]
    
    alt Recovery mode
        Script->>Script: Wrap prompt in [RECOVERED CONTEXT]
    end
    
    Script->>Script: Append user/recovery message to messages
    
    Script->>Utils: get_tool_definitions()
    Utils-->>Script: Return tools list
    
    Script->>Utils: get_tool_map()
    Utils-->>Script: Return tool_map dict
    
    Note over Script: Enter main loop at line 231
```

**Configuration Constants**

Critical constants defined at [kimi-writer.py:30-34]():

```python
MAX_ITERATIONS = 300           # Maximum loop iterations
TOKEN_LIMIT = 200000           # Model context window
COMPRESSION_THRESHOLD = 180000 # 90% of TOKEN_LIMIT
MODEL_NAME = "kimi-k2-thinking"
BACKUP_INTERVAL = 50           # Iterations between backups
```

These constants control the agent's operational parameters and can be modified to adjust behavior.

**Sources**: [kimi-writer.py:1-228](), [kimi-writer.py:30-34]()

---

# Page: Main Execution Loop (kimi-writer.py)

# Main Execution Loop (kimi-writer.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- kimi-writer.py

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for the main execution loop implemented in [kimi-writer.py](). The `main()` function serves as the primary orchestrator for the Kimi Writing Agent, managing the complete lifecycle from initialization through autonomous execution to graceful termination.

This page covers:
- Initialization and configuration loading
- User input processing and recovery mode handling
- The core iteration loop structure and control flow
- Token monitoring and automatic compression triggering
- Auto-backup mechanisms
- High-level overview of API interaction and tool dispatch

For detailed information about specific subsystems orchestrated by the main loop, see:
- Message history structure and state management: [4.2](#4.2)
- Streaming response processing details: [4.3](#4.3)
- Tool execution pipeline internals: [4.4](#4.4)
- System prompt and tool definitions: [6.1](#6.1), [6.2](#6.2)

---

## Main Function Entry Point

The `main()` function at [kimi-writer.py:171-530]() serves as the single entry point for the entire agent system. When executed, it orchestrates all subsystems and manages the autonomous writing process from start to completion.

**Entry Point Signature:**
```python
def main():
    """Main agent loop."""
```

The function takes no parameters and returns no value. All configuration is loaded from environment variables and command-line arguments. The function exits the process using `sys.exit()` on completion or error.

**Sources:** [kimi-writer.py:171-172]()

---

## System Constants and Configuration

The main execution loop operates within strict boundaries defined by module-level constants at [kimi-writer.py:29-34]():

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_ITERATIONS` | 300 | Hard limit on autonomous loop iterations |
| `TOKEN_LIMIT` | 200000 | Maximum context window size (200K tokens) |
| `COMPRESSION_THRESHOLD` | 180000 | Token count triggering auto-compression (90% of limit) |
| `MODEL_NAME` | "kimi-k2-thinking" | Moonshot AI model identifier |
| `BACKUP_INTERVAL` | 50 | Iteration frequency for automatic context backups |

These constants define the operational envelope for the agent, ensuring it stays within model constraints while maintaining recoverability.

**Sources:** [kimi-writer.py:29-34]()

---

## Initialization Phase

### Main Function Lifecycle

```mermaid
stateDiagram-v2
    [*] --> LoadEnv: "load_dotenv()"
    LoadEnv --> ValidateKey: "Check MOONSHOT_API_KEY"
    
    ValidateKey --> ExitError: "Key missing"
    ValidateKey --> LoadBaseUrl: "Key present"
    
    LoadBaseUrl --> CreateClient: "Initialize OpenAI client"
    CreateClient --> GetInput: "get_user_input()"
    
    GetInput --> InitMessages: "Setup message history"
    InitMessages --> LoadTools: "get_tool_definitions() + get_tool_map()"
    LoadTools --> PrintBanner: "Display configuration"
    
    PrintBanner --> IterationLoop: "Enter main loop"
    
    state IterationLoop {
        [*] --> CheckIteration
        CheckIteration --> EstimateTokens: "iteration < MAX_ITERATIONS"
        EstimateTokens --> CheckCompression
        CheckCompression --> AutoCompress: "tokens >= COMPRESSION_THRESHOLD"
        CheckCompression --> CheckBackup: "tokens < threshold"
        AutoCompress --> CheckBackup
        CheckBackup --> CallAPI: "Process iteration"
        CallAPI --> ProcessStream
        ProcessStream --> ExecuteTools
        ExecuteTools --> CheckIteration: "Has tool_calls"
        ExecuteTools --> [*]: "No tool_calls (done)"
        CheckIteration --> [*]: "iteration >= MAX_ITERATIONS"
    }
    
    IterationLoop --> SaveContext: "Save final context"
    SaveContext --> [*]: "sys.exit(0)"
    
    ExitError --> [*]: "sys.exit(1)"
```

**Diagram: Main Function Lifecycle State Machine**

**Sources:** [kimi-writer.py:171-530]()

### API Client Initialization

The initialization phase at [kimi-writer.py:174-194]() establishes the connection to Moonshot AI's API:

1. **Environment Variable Loading**: The `load_dotenv()` call at [kimi-writer.py:18]() reads the `.env` file into `os.environ`
2. **API Key Validation**: Lines [175-179]() check for the required `MOONSHOT_API_KEY` and exit with error message if missing
3. **Base URL Configuration**: Line [181]() loads `MOONSHOT_BASE_URL` with default value `"https://api.moonshot.ai/v1"`
4. **Key Masking Display**: Lines [184-188]() print masked API key for debugging (shows first 4 and last 4 characters only)
5. **Client Creation**: Lines [191-194]() instantiate the `OpenAI` client with Moonshot configuration

The OpenAI client object is configured to use Moonshot AI's API endpoint but maintains API compatibility with OpenAI's interface.

**Sources:** [kimi-writer.py:174-194]()

---

## User Input Processing

### Input Mode Selection

The `get_user_input()` function at [kimi-writer.py:57-116]() implements three distinct input modes:

```mermaid
flowchart TD
    Start["get_user_input()"] --> ParseArgs["ArgumentParser.parse_args()"]
    
    ParseArgs --> CheckRecover{"args.recover<br/>is not None?"}
    
    CheckRecover -->|Yes| LoadFile["load_context_from_file(args.recover)"]
    LoadFile --> ReturnRecovery["return (context, True)"]
    
    CheckRecover -->|No| CheckPrompt{"args.prompt<br/>is not None?"}
    
    CheckPrompt -->|Yes| ReturnPrompt["return (args.prompt, False)"]
    
    CheckPrompt -->|No| PrintBanner["Print interactive banner"]
    PrintBanner --> GetInput["input('> ')"]
    GetInput --> CheckQuit{"prompt in<br/>['quit', 'exit', 'q']?"}
    
    CheckQuit -->|Yes| Exit["sys.exit(0)"]
    CheckQuit -->|No| CheckEmpty{"prompt is empty?"}
    
    CheckEmpty -->|Yes| Error["Print error + sys.exit(1)"]
    CheckEmpty -->|No| ReturnInteractive["return (prompt, False)"]
    
    ReturnRecovery --> End[("(prompt/context,<br/>is_recovery)")]
    ReturnPrompt --> End
    ReturnInteractive --> End
```

**Diagram: User Input Processing Flow**

**Mode Descriptions:**

| Mode | Trigger | Return Value | Example |
|------|---------|--------------|---------|
| **Recovery** | `--recover <file>` | `(context_string, True)` | `--recover output/project/.context_summary_20250107.md` |
| **Inline Prompt** | Positional argument | `(prompt_string, False)` | `"Create a sci-fi short story collection"` |
| **Interactive** | No arguments | `(user_input, False)` | Prompts user with `>` and waits for input |

**Sources:** [kimi-writer.py:57-116]()

### Command-Line Argument Parsing

The argument parser at [kimi-writer.py:64-88]() defines two parameters:

```python
parser.add_argument('prompt', nargs='?', ...)  # Optional positional
parser.add_argument('--recover', type=str, ...) # Recovery mode flag
```

The `nargs='?'` on `prompt` makes it optional, allowing the interactive mode to trigger when no arguments are provided.

**Sources:** [kimi-writer.py:64-88]()

### Context Recovery Loading

When recovery mode is active, `load_context_from_file()` at [kimi-writer.py:37-54]() reads the context summary:

1. Opens the file path provided via `--recover` flag
2. Reads entire file content as UTF-8 encoded string
3. Prints success message with filename
4. Returns content string, or exits with error on failure

The recovered context is later wrapped in special markers (`[RECOVERED CONTEXT]` ... `[END RECOVERED CONTEXT]`) at [kimi-writer.py:206-208]() when added to message history.

**Sources:** [kimi-writer.py:37-54](), [kimi-writer.py:204-209]()

---

## Message History Initialization

After obtaining user input, the main function initializes the conversation history at [kimi-writer.py:199-215]():

```mermaid
flowchart LR
    Start["Initialize messages = []"] --> AddSystem["Append system prompt<br/>from get_system_prompt()"]
    
    AddSystem --> CheckMode{"is_recovery<br/>mode?"}
    
    CheckMode -->|Yes| WrapRecovery["Wrap context in<br/>[RECOVERED CONTEXT]<br/>markers"]
    WrapRecovery --> AddRecovery["Append as user message"]
    AddRecovery --> PrintRecovery["Print 'Recovery mode' banner"]
    
    CheckMode -->|No| AddPrompt["Append prompt as<br/>user message"]
    AddPrompt --> PrintTask["Print 'Task:' banner"]
    
    PrintRecovery --> LoadTools["Load tool definitions"]
    PrintTask --> LoadTools
    
    LoadTools --> End["messages ready for<br/>iteration loop"]
```

**Diagram: Message History Initialization Flow**

**Message Structure:**

The `messages` list is initialized with two entries:

1. **System Message** (line 201): 
   ```python
   {"role": "system", "content": get_system_prompt()}
   ```
   Contains the agent's instructions, persona, and critical guidelines. See [6.1](#6.1) for system prompt details.

2. **User Message** (lines 204-214):
   - **Recovery Mode**: Wraps loaded context with special markers to signal continuation
   - **Fresh Start**: Contains the raw user prompt

The history structure uses dictionary format compatible with the OpenAI API. The `convert_message_for_api()` function at [kimi-writer.py:119-168]() ensures all messages maintain this format throughout execution.

**Sources:** [kimi-writer.py:199-215]()

---

## Tool System Loading

Before entering the iteration loop, the main function loads tool definitions at [kimi-writer.py:217-219]():

```python
tools = get_tool_definitions()  # JSON schemas for API
tool_map = get_tool_map()        # Function name → implementation mapping
```

- **`tools`**: List of JSON schemas describing available functions (create_project, write_file, compress_context)
- **`tool_map`**: Dictionary mapping function names to Python callable implementations

These are used throughout the iteration loop:
- `tools` is passed to the API at [kimi-writer.py:287]() so the model knows what functions it can call
- `tool_map` is used at [kimi-writer.py:448]() to dispatch tool calls to implementations

For details on tool definitions and schemas, see [6.2](#6.2).

**Sources:** [kimi-writer.py:217-219](), [kimi-writer.py:287](), [kimi-writer.py:448]()

---

## Configuration Banner Display

After tool loading, the main function prints operational parameters at [kimi-writer.py:221-228]():

```
============================================================
Starting Kimi Writing Agent
============================================================
Model: kimi-k2-thinking
Max iterations: 300
Context limit: 200,000 tokens
Auto-compression at: 180,000 tokens
============================================================
```

This banner provides visibility into the agent's configured limits and operational envelope.

**Sources:** [kimi-writer.py:221-228]()

---

## Core Iteration Loop Structure

### Iteration Loop Overview

The main execution loop at [kimi-writer.py:231-507]() implements the autonomous agentic behavior:

```python
for iteration in range(1, MAX_ITERATIONS + 1):
    # 1. Print iteration header
    # 2. Estimate token count and trigger compression if needed
    # 3. Auto-backup every BACKUP_INTERVAL iterations
    # 4. Call API with streaming
    # 5. Process streaming response
    # 6. Execute tool calls
    # 7. Check for completion (no tool calls = done)
```

The loop continues until one of three conditions:
1. Model returns no tool calls (task complete)
2. `MAX_ITERATIONS` reached (300 iterations)
3. User interrupts with Ctrl+C (KeyboardInterrupt)

**Sources:** [kimi-writer.py:231-507]()

### Iteration Header and Monitoring

Each iteration begins with a status header at [kimi-writer.py:232-234]():

```
────────────────────────────────────────────────────────────
Iteration 5/300
────────────────────────────────────────────────────────────
```

This provides visual separation and progress tracking through the autonomous execution.

**Sources:** [kimi-writer.py:232-234]()

---

## Token Management and Auto-Compression

### Token Estimation Pre-Flight Check

Before each API call, the loop estimates current token usage at [kimi-writer.py:236-262]():

```mermaid
flowchart TD
    Start["Start iteration"] --> EstimateTokens["estimate_token_count()<br/>API call to count tokens"]
    
    EstimateTokens --> PrintCount["Print token count<br/>and percentage"]
    
    PrintCount --> CheckThreshold{"token_count >=<br/>COMPRESSION_THRESHOLD<br/>(180,000)?"}
    
    CheckThreshold -->|Yes| PrintWarning["Print 'Approaching token limit!'"]
    PrintWarning --> CallCompress["compress_context_impl()<br/>keep_recent=10"]
    
    CallCompress --> UpdateMessages["messages =<br/>compressed_messages"]
    UpdateMessages --> PrintSuccess["Print compression results"]
    PrintSuccess --> Recalculate["Re-estimate token count"]
    Recalculate --> PrintNew["Print new token count"]
    
    CheckThreshold -->|No| Continue["Continue to auto-backup check"]
    PrintNew --> Continue
    
    EstimateTokens -->|Exception| PrintWarning2["Print warning<br/>set token_count = 0"]
    PrintWarning2 --> Continue
```

**Diagram: Token Estimation and Auto-Compression Flow**

**Token Monitoring Process:**

1. **Estimation**: Calls `estimate_token_count()` from `utils.py` at line [238]()
2. **Display**: Prints count with percentage: `📊 Current tokens: 125,000/200,000 (62.5%)`
3. **Threshold Check**: Compares against `COMPRESSION_THRESHOLD` (180K) at line [242]()
4. **Auto-Compression**: If threshold exceeded, triggers `compress_context_impl()` at [244-249]()
5. **Message Update**: Replaces `messages` with compressed version at [252]()
6. **Re-Estimation**: Recalculates token count after compression at [257]()

The 90% threshold (180K/200K) provides safety margin before hitting the model's hard limit.

**Sources:** [kimi-writer.py:236-262]()

### Compression Result Handling

When compression is triggered, the function returns a dictionary at [kimi-writer.py:244-258]():

```python
compression_result = {
    "compressed_messages": [...],  # New message list
    "message": "Context compressed...",  # Status message
    "tokens_saved": 45000  # Estimated tokens removed
}
```

The main loop updates the `messages` variable with the compressed version, ensuring the next API call uses the reduced context.

**Sources:** [kimi-writer.py:244-258]()

---

## Auto-Backup System

### Periodic Backup Mechanism

Every 50 iterations, the loop saves a context backup at [kimi-writer.py:264-277]():

```python
if iteration % BACKUP_INTERVAL == 0:  # BACKUP_INTERVAL = 50
    print(f"💾 Auto-backup (iteration {iteration})...")
    compression_result = compress_context_impl(
        messages=messages,
        client=client,
        model=MODEL_NAME,
        keep_recent=len(messages)  # Keep ALL messages, just save summary
    )
```

**Key Difference from Compression:**

| Operation | `keep_recent` Parameter | Effect on `messages` |
|-----------|------------------------|---------------------|
| **Auto-Compression** | 10 | Updates `messages` list, removes old entries |
| **Auto-Backup** | `len(messages)` | No change to `messages`, only saves summary file |

The auto-backup creates recovery files without modifying the active context, while auto-compression reduces token count.

**Sources:** [kimi-writer.py:264-277]()

### Backup File Creation

When `keep_recent=len(messages)`, the `compress_context_impl()` function:
1. Generates a summary of all messages
2. Saves summary to `.context_summary_TIMESTAMP.md` file
3. Returns dictionary with `summary_file` key pointing to saved file
4. Does NOT return `compressed_messages` key, so no message list update occurs

The backup file path is printed at [kimi-writer.py:275](): `✓ Backup saved: .context_summary_20250107_143022.md`

**Sources:** [kimi-writer.py:264-277]()

---

## API Call and Streaming Overview

### API Request Structure

After token checks and backups, the loop makes the API call at [kimi-writer.py:279-290]():

```python
stream = client.chat.completions.create(
    model=MODEL_NAME,              # "kimi-k2-thinking"
    messages=messages,              # Full conversation history
    max_tokens=65536,              # 64K token response limit
    tools=tools,                   # Tool definitions from get_tool_definitions()
    temperature=1.0,               # Creativity setting
    stream=True,                   # Enable streaming response
)
```

**Key Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `"kimi-k2-thinking"` | Selects Moonshot's reasoning model |
| `messages` | Current history | Provides full context to model |
| `max_tokens` | 65536 | Limits single response length (64K) |
| `tools` | Tool definitions | Enables function calling capability |
| `stream` | `True` | Returns iterator for real-time processing |

The `stream=True` parameter is critical - it returns an iterator that yields response chunks incrementally, enabling real-time display and progress monitoring.

**Sources:** [kimi-writer.py:283-290]()

### Stream Processing Architecture

The streaming response processing at [kimi-writer.py:292-416]() accumulates three separate content types:

```mermaid
graph TB
    subgraph "API Stream Response"
        Stream["client.chat.completions.create()<br/>returns iterator"]
    end
    
    subgraph "Accumulation Variables (lines 293-303)"
        ReasoningAcc["reasoning_content = ''"]
        ContentAcc["content_text = ''"]
        ToolCallsAcc["tool_calls_data = []"]
        RoleVar["role = None"]
        FinishVar["finish_reason = None"]
    end
    
    subgraph "Stream Processing Loop (306-380)"
        ProcessChunk["for chunk in stream"]
        CheckDelta{"chunk.choices[0].delta"}
        
        ExtractReason["delta.reasoning_content<br/>→ reasoning_content +="]
        ExtractContent["delta.content<br/>→ content_text +="]
        ExtractTools["delta.tool_calls<br/>→ tool_calls_data[].append()"]
    end
    
    subgraph "Message Reconstruction (392-417)"
        ReconstructClass["ReconstructedMessage class"]
        AssignRole["self.role = role"]
        AssignContent["self.content = content_text"]
        AssignReason["self.reasoning_content = reasoning_content"]
        AssignTools["self.tool_calls = [...]"]
    end
    
    subgraph "History Update (419-421)"
        Convert["convert_message_for_api(message)"]
        Append["messages.append(msg_dict)"]
    end
    
    Stream --> ProcessChunk
    ProcessChunk --> CheckDelta
    
    CheckDelta --> ExtractReason
    CheckDelta --> ExtractContent
    CheckDelta --> ExtractTools
    
    ExtractReason --> ReasoningAcc
    ExtractContent --> ContentAcc
    ExtractTools --> ToolCallsAcc
    
    ReasoningAcc --> ReconstructClass
    ContentAcc --> ReconstructClass
    ToolCallsAcc --> ReconstructClass
    
    ReconstructClass --> AssignRole
    ReconstructClass --> AssignContent
    ReconstructClass --> AssignReason
    ReconstructClass --> AssignTools
    
    AssignRole --> Convert
    AssignContent --> Convert
    AssignReason --> Convert
    AssignTools --> Convert
    
    Convert --> Append
```

**Diagram: Stream Processing and Message Reconstruction**

This architecture enables real-time display while building a complete message object for history. Details on the streaming implementation are covered in [4.3](#4.3).

**Sources:** [kimi-writer.py:292-421]()

---

## Tool Execution Dispatch

### Tool Call Detection and Dispatch

After reconstructing the message and adding it to history, the loop checks for tool calls at [kimi-writer.py:424-484]():

```mermaid
flowchart TD
    Start["Message added to history"] --> CheckToolCalls{"message.tool_calls<br/>is not None?"}
    
    CheckToolCalls -->|No| PrintComplete["Print 'TASK COMPLETED' banner"]
    PrintComplete --> Break["break<br/>(exit iteration loop)"]
    
    CheckToolCalls -->|Yes| PrintCount["Print tool call count"]
    
    PrintCount --> LoopTools["for tool_call in message.tool_calls"]
    
    LoopTools --> ExtractName["func_name = tool_call.function.name"]
    ExtractName --> ParseArgs["args = json.loads(tool_call.function.arguments)"]
    
    ParseArgs --> PrintTool["Print function name and args"]
    
    PrintTool --> GetFunc["tool_func = tool_map.get(func_name)"]
    
    GetFunc --> CheckExists{"tool_func exists?"}
    
    CheckExists -->|No| ErrorResult["result = 'Error: Unknown tool'"]
    
    CheckExists -->|Yes| CheckSpecial{"func_name ==<br/>'compress_context'?"}
    
    CheckSpecial -->|Yes| CallCompress["compress_context_impl()<br/>with messages, client, model"]
    CallCompress --> ExtractResult["result = result_data['message']"]
    ExtractResult --> UpdateMsg["messages = result_data['compressed_messages']"]
    
    CheckSpecial -->|No| CallFunc["result = tool_func(**args)"]
    
    ErrorResult --> PrintResult["Print result (truncated if > 200 chars)"]
    UpdateMsg --> PrintResult
    CallFunc --> PrintResult
    
    PrintResult --> AddToolMsg["Append tool result message<br/>to messages[]"]
    
    AddToolMsg --> NextTool{"More tool_calls?"}
    
    NextTool -->|Yes| LoopTools
    NextTool -->|No| ContinueLoop["Continue to next iteration"]
```

**Diagram: Tool Call Detection and Execution Flow**

**Tool Execution Steps:**

1. **Completion Check**: If `message.tool_calls` is empty/None, print completion banner and exit loop
2. **Tool Call Extraction**: Parse each tool call's function name and JSON arguments
3. **Function Lookup**: Retrieve implementation from `tool_map` dictionary
4. **Special Handling**: `compress_context` receives extra parameters and updates message list
5. **Standard Execution**: Other tools called with parsed arguments via `**args` unpacking
6. **Result Appending**: Tool result added to `messages` as role="tool" message

For detailed tool execution pipeline, see [4.4](#4.4).

**Sources:** [kimi-writer.py:424-484]()

### Tool Result Message Format

Each tool execution result is added to the message history at [kimi-writer.py:478-484]():

```python
tool_message = {
    "role": "tool",
    "tool_call_id": tool_call.id,  # Links to original tool call
    "name": func_name,              # Function name (e.g., "write_file")
    "content": str(result)          # String representation of result
}
messages.append(tool_message)
```

This format follows the OpenAI function calling protocol, enabling the model to see tool execution results in the next iteration.

**Sources:** [kimi-writer.py:478-484]()

---

## Exit Conditions and Cleanup

### Normal Completion

When the model returns a message with no tool calls, the loop exits normally at [kimi-writer.py:424-430]():

```
============================================================
✅ TASK COMPLETED
============================================================
Completed in 47 iteration(s)
============================================================
```

The loop breaks immediately, and the `main()` function returns, allowing the script to exit gracefully.

**Sources:** [kimi-writer.py:424-430]()

### Maximum Iterations Reached

If the loop completes all 300 iterations without the model signaling completion, the code at [kimi-writer.py:510-529]() executes:

1. Print warning banner: `⚠️ MAX ITERATIONS REACHED`
2. Call `compress_context_impl()` with `keep_recent=len(messages)` to save final context
3. Print recovery command: `python kimi-writer.py --recover <summary_file>`

This ensures work is never lost even when hitting the iteration limit.

**Sources:** [kimi-writer.py:510-529]()

### Keyboard Interrupt Handling

User interruption (Ctrl+C) is caught at [kimi-writer.py:486-502]():

```python
except KeyboardInterrupt:
    print("\n\n⚠️  Interrupted by user. Saving context...")
    try:
        compression_result = compress_context_impl(
            messages=messages,
            client=client,
            model=MODEL_NAME,
            keep_recent=len(messages)
        )
        if compression_result.get("summary_file"):
            print(f"✓ Context saved to: {compression_result['summary_file']}")
            print(f"\nTo resume, run:")
            print(f"  python kimi-writer.py --recover {compression_result['summary_file']}")
    except:
        pass
    sys.exit(0)
```

This ensures that even manual interruptions save context for later recovery.

**Sources:** [kimi-writer.py:486-502]()

---

## Supporting Functions

### Message Format Conversion

The `convert_message_for_api()` function at [kimi-writer.py:119-168]() ensures all messages maintain dictionary format:

```mermaid
flowchart TD
    Start["convert_message_for_api(msg)"] --> CheckType{"isinstance(msg, dict)?"}
    
    CheckType -->|Yes| ReturnDict["return msg"]
    
    CheckType -->|No| CreateDict["msg_dict = {'role': msg.role}"]
    
    CreateDict --> CheckContent{"msg.content exists?"}
    CheckContent -->|Yes| AddContent["msg_dict['content'] = msg.content"]
    CheckContent -->|No| CheckReason
    
    AddContent --> CheckReason{"hasattr(msg, 'reasoning_content')?"}
    
    CheckReason -->|Yes| AddReason["msg_dict['reasoning_content'] = msg.reasoning_content"]
    CheckReason -->|No| CheckToolCalls
    
    AddReason --> CheckToolCalls{"hasattr(msg, 'tool_calls')?"}
    
    CheckToolCalls -->|Yes| ConvertToolCalls["Convert each tool_call to dict"]
    ConvertToolCalls --> AddToolCalls["msg_dict['tool_calls'] = [...]"]
    CheckToolCalls -->|No| CheckToolID
    
    AddToolCalls --> CheckToolID{"hasattr(msg, 'tool_call_id')?"}
    
    CheckToolID -->|Yes| AddToolID["msg_dict['tool_call_id'] = msg.tool_call_id"]
    CheckToolID -->|No| CheckName
    
    AddToolID --> CheckName{"hasattr(msg, 'name')?"}
    
    CheckName -->|Yes| AddName["msg_dict['name'] = msg.name"]
    CheckName -->|No| Return
    
    AddName --> Return["return msg_dict"]
```

**Diagram: Message Conversion Logic Flow**

**Purpose:**

The OpenAI Python client returns message objects with attributes, but the API expects dictionaries. This function converts objects to dicts while preserving:
- Standard fields: `role`, `content`
- Reasoning output: `reasoning_content` (kimi-k2-thinking specific)
- Function calling: `tool_calls`, `tool_call_id`, `name`

This conversion is called at [kimi-writer.py:421]() when adding messages to history.

**Sources:** [kimi-writer.py:119-168]()

---

## Component Interaction Map

The following diagram shows how the main execution loop interacts with other system components:

```mermaid
graph TB
    subgraph "Main Execution (kimi-writer.py)"
        Main["main() function<br/>lines 171-530"]
        GetInput["get_user_input()<br/>lines 57-116"]
        LoadCtx["load_context_from_file()<br/>lines 37-54"]
        ConvertMsg["convert_message_for_api()<br/>lines 119-168"]
        Messages["messages: List[Dict]<br/>Conversation history"]
    end
    
    subgraph "Configuration (dotenv + os.environ)"
        Env["MOONSHOT_API_KEY<br/>MOONSHOT_BASE_URL"]
    end
    
    subgraph "Utilities (utils.py)"
        SystemPrompt["get_system_prompt()"]
        TokenEst["estimate_token_count()"]
        ToolDefs["get_tool_definitions()"]
        ToolMap["get_tool_map()"]
    end
    
    subgraph "External API (Moonshot AI)"
        ClientCreate["OpenAI client<br/>initialization"]
        APICall["client.chat.completions.create()<br/>streaming=True"]
        TokenAPI["Token counting API<br/>via estimate_token_count"]
    end
    
    subgraph "Tool Implementations"
        CompressTool["compress_context_impl()<br/>tools/compression.py"]
        CreateProj["create_project_impl()<br/>tools/project.py"]
        WriteFile["write_file_impl()<br/>tools/writer.py"]
    end
    
    subgraph "File System"
        RecoveryFiles[".context_summary_*.md<br/>Recovery files"]
        OutputDir["output/<br/>Generated content"]
    end
    
    Env --> Main
    Main --> GetInput
    GetInput --> LoadCtx
    LoadCtx --> RecoveryFiles
    
    Main --> ClientCreate
    ClientCreate --> Env
    
    Main --> SystemPrompt
    Main --> ToolDefs
    Main --> ToolMap
    Main --> TokenEst
    
    TokenEst --> TokenAPI
    
    Messages --> ConvertMsg
    ConvertMsg --> APICall
    APICall --> Messages
    
    Main --> CompressTool
    CompressTool --> RecoveryFiles
    CompressTool --> APICall
    
    ToolMap --> CreateProj
    ToolMap --> WriteFile
    ToolMap --> CompressTool
    
    CreateProj --> OutputDir
    WriteFile --> OutputDir
```

**Diagram: Main Execution Loop Component Dependencies**

**Sources:** [kimi-writer.py:1-534](), [utils.py](), [tools/__init__.py](), [tools/compression.py](), [tools/project.py](), [tools/writer.py]()

---

## Error Handling

The main execution loop implements error handling at multiple levels:

### Iteration-Level Error Handling

Exceptions during iteration are caught at [kimi-writer.py:504-507]():

```python
except Exception as e:
    print(f"\n✗ Error during iteration {iteration}: {e}")
    print(f"Attempting to continue...\n")
    continue
```

This allows the agent to skip failed iterations and continue operation, maximizing the chance of task completion despite transient errors.

### Token Estimation Error Handling

Token estimation failures are handled at [kimi-writer.py:260-262]():

```python
except Exception as e:
    print(f"⚠️  Warning: Could not estimate token count: {e}")
    token_count = 0
```

The loop continues without compression check if token estimation fails, preventing API errors from blocking progress.

### Backup Error Handling

Auto-backup failures are caught at [kimi-writer.py:276-277]():

```python
except Exception as e:
    print(f"⚠️  Warning: Backup failed: {e}\n")
```

Failed backups don't interrupt the main loop, as they're a safety feature rather than a critical path operation.

**Sources:** [kimi-writer.py:260-262](), [kimi-writer.py:276-277](), [kimi-writer.py:504-507]()

---

## Summary

The main execution loop in `kimi-writer.py` orchestrates the complete autonomous agent lifecycle:

1. **Initialization**: Loads configuration, creates API client, processes user input
2. **Setup**: Initializes message history with system prompt and user request
3. **Iteration**: Runs up to 300 autonomous iterations with token monitoring
4. **Monitoring**: Estimates tokens before each API call, triggers compression at 90% capacity
5. **Backup**: Saves context every 50 iterations for recovery
6. **Streaming**: Processes real-time API responses with separate reasoning/content channels
7. **Tools**: Dispatches tool calls to implementations and feeds results back to model
8. **Completion**: Exits gracefully on task completion, max iterations, or user interrupt
9. **Recovery**: Always saves context before exit, enabling session resumption

The architecture prioritizes autonomous operation, recoverability, and visibility into the agent's decision-making process.

**Sources:** [kimi-writer.py:1-534]()

---

# Page: Message History and State Management

# Message History and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- kimi-writer.py
- utils.py

</details>



This page documents how the Kimi Writing Agent maintains conversational state through a centralized message history list. It covers the structure of messages, how they are accumulated during execution, conversion between different formats, and how state flows through the system's main loop.

For information about how streaming responses are processed and accumulated, see [4.3](#4.3). For details on the main execution loop, see [4.1](#4.1). For context compression and backup mechanisms, see [3.4](#3.4) and [5.3](#5.3).

---

## Message History as Central State

The conversation history is maintained in a single Python list called `messages` [kimi-writer.py:199-215](), which serves as the primary state repository throughout the agent's execution. This list is initialized at the start of execution and continuously grows as the agent interacts with the model and executes tools.

### Initialization Sequence

The message history is initialized in three steps:

1. **System Prompt**: The first message is always the system prompt from `get_system_prompt()` [kimi-writer.py:200-202]()
2. **User Input or Recovered Context**: Either a fresh user prompt or recovered context is added as a user message [kimi-writer.py:204-215]()
3. **Accumulation**: All subsequent assistant responses and tool results are appended to this list

**Sources:** [kimi-writer.py:199-215](), [utils.py:154-193]()

---

## Message Types and Structure

The system uses four distinct message types, each serving a specific role in the conversation flow:

| Message Type | Role Value | Primary Fields | Purpose |
|--------------|------------|----------------|---------|
| **System** | `"system"` | `content` | Defines agent behavior and capabilities |
| **User** | `"user"` | `content` | Contains user requests or recovered context |
| **Assistant** | `"assistant"` | `content`, `reasoning_content`, `tool_calls` | Model responses with reasoning and tool invocations |
| **Tool** | `"tool"` | `content`, `tool_call_id`, `name` | Results from tool executions |

### Assistant Message Structure

Assistant messages have the most complex structure, supporting three distinct content channels:

```
{
  "role": "assistant",
  "content": "Visible response text",
  "reasoning_content": "Internal reasoning (kimi-k2-thinking specific)",
  "tool_calls": [
    {
      "id": "call_xyz123",
      "type": "function",
      "function": {
        "name": "write_file",
        "arguments": "{\"filename\":\"chapter_01.md\",\"content\":\"...\",\"mode\":\"create\"}"
      }
    }
  ]
}
```

**Sources:** [kimi-writer.py:134-168](), [kimi-writer.py:392-421]()

### Tool Message Structure

Tool messages link back to specific tool calls via `tool_call_id` [kimi-writer.py:478-484]():

```
{
  "role": "tool",
  "tool_call_id": "call_xyz123",
  "name": "write_file",
  "content": "File 'chapter_01.md' created successfully (15234 bytes written)"
}
```

**Sources:** [kimi-writer.py:478-484]()

---

## Message List Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Initialize
    
    state Initialize {
        [*] --> SystemPrompt: "get_system_prompt()"
        SystemPrompt --> UserInput: "Fresh or recovered"
        UserInput --> [*]
    }
    
    Initialize --> messages_list: "messages = [...]"
    
    state AgenticLoop {
        messages_list --> APICall: "Pass to client.chat.completions.create"
        APICall --> StreamResponse: "Receive streaming chunks"
        StreamResponse --> ReconstructMessage: "Build ReconstructedMessage object"
        ReconstructMessage --> ConvertToDict: "convert_message_for_api(message)"
        ConvertToDict --> AppendAssistant: "messages.append(msg_dict)"
        
        AppendAssistant --> CheckToolCalls: "Has tool_calls?"
        CheckToolCalls --> ExecuteTools: "Yes - dispatch to tool_map"
        CheckToolCalls --> Complete: "No - task done"
        
        ExecuteTools --> BuildToolResult: "Create tool message dict"
        BuildToolResult --> AppendToolResult: "messages.append(tool_msg)"
        AppendToolResult --> messages_list: "Continue loop"
    }
    
    messages_list --> TokenEstimation: "Every iteration"
    TokenEstimation --> CheckThreshold: "estimate_token_count()"
    CheckThreshold --> CompressContext: ">= 180K tokens"
    CompressContext --> ReplaceMessages: "messages = compressed_messages"
    ReplaceMessages --> messages_list
    
    messages_list --> AutoBackup: "iteration % 50 == 0"
    AutoBackup --> SaveSummary: "compress_context_impl()"
    SaveSummary --> messages_list: "Continue with same messages"
    
    Complete --> FinalSave
    FinalSave --> [*]
```

**Message List Lifecycle**: This diagram shows how the `messages` list evolves from initialization through the agentic loop. The list is passed to API calls, receives assistant responses, accumulates tool results, and may be replaced during compression.

**Sources:** [kimi-writer.py:199-508](), [tools/compression.py]()

---

## Message Conversion and Serialization

The system converts messages between different formats depending on the operation being performed. The `convert_message_for_api()` function handles this conversion [kimi-writer.py:119-168]().

### Conversion Pipeline

```mermaid
graph TB
    subgraph "Source Formats"
        Stream["Streaming Response<br/>ReconstructedMessage object"]
        Existing["Existing Message<br/>(dict or object)"]
    end
    
    subgraph "convert_message_for_api(msg)"
        TypeCheck["isinstance(msg, dict)?"]
        ExtractRole["msg.role → msg_dict['role']"]
        ExtractContent["msg.content → msg_dict['content']"]
        ExtractReasoning["msg.reasoning_content → msg_dict['reasoning_content']"]
        ExtractToolCalls["msg.tool_calls → msg_dict['tool_calls']"]
        ExtractToolCallId["msg.tool_call_id → msg_dict['tool_call_id']"]
        ExtractName["msg.name → msg_dict['name']"]
    end
    
    subgraph "API Format (Dict)"
        APIDict["{\n  'role': str,\n  'content': str | None,\n  'reasoning_content': str | None,\n  'tool_calls': list | None,\n  'tool_call_id': str | None,\n  'name': str | None\n}"]
    end
    
    subgraph "Serialization for Token Estimation"
        Clean["Clean message dict"]
        RemoveNonSerializable["Remove None values"]
        KeepOnlyRequired["Keep only: role, content, name,<br/>tool_calls, tool_call_id"]
        SendToAPI["POST /tokenizers/estimate-token-count"]
    end
    
    Stream --> TypeCheck
    Existing --> TypeCheck
    
    TypeCheck -->|"No"| ExtractRole
    TypeCheck -->|"Yes"| APIDict
    
    ExtractRole --> ExtractContent
    ExtractContent --> ExtractReasoning
    ExtractReasoning --> ExtractToolCalls
    ExtractToolCalls --> ExtractToolCallId
    ExtractToolCallId --> ExtractName
    ExtractName --> APIDict
    
    APIDict --> messages_list["Appended to messages list"]
    
    messages_list --> Clean
    Clean --> RemoveNonSerializable
    RemoveNonSerializable --> KeepOnlyRequired
    KeepOnlyRequired --> SendToAPI
```

**Message Conversion Pipeline**: Shows how messages are converted from streaming response objects to dictionary format, and then further cleaned for token estimation API calls.

**Sources:** [kimi-writer.py:119-168](), [utils.py:25-49]()

### Preservation of Special Fields

The conversion function explicitly preserves three special fields that are critical for the system's operation:

1. **`reasoning_content`**: Internal reasoning from the kimi-k2-thinking model [kimi-writer.py:141-145]()
2. **`tool_calls`**: Structured tool invocations with IDs and arguments [kimi-writer.py:148-159]()
3. **`tool_call_id`**: Links tool result messages back to their originating calls [kimi-writer.py:162-163]()

**Sources:** [kimi-writer.py:119-168]()

---

## State Flow and Transformations

### Recovery Mode State Loading

When the agent starts in recovery mode using the `--recover` flag, the context is loaded and wrapped in a special format [kimi-writer.py:204-209]():

```python
messages.append({
    "role": "user",
    "content": f"[RECOVERED CONTEXT]\n\n{user_prompt}\n\n[END RECOVERED CONTEXT]\n\nPlease continue the work from where we left off."
})
```

This approach treats the recovered context summary as a user message, allowing the agent to resume work seamlessly.

**Sources:** [kimi-writer.py:204-209](), [kimi-writer.py:37-54]()

### Message Accumulation Pattern

```mermaid
sequenceDiagram
    participant Loop as "Main Loop"
    participant Messages as "messages list"
    participant API as "OpenAI API"
    participant Stream as "Stream Processor"
    participant Tools as "Tool Executor"
    
    Loop->>Messages: "Initialize with system + user"
    
    loop "Iteration N"
        Loop->>API: "client.chat.completions.create(messages=messages)"
        API->>Stream: "Yield streaming chunks"
        Stream->>Stream: "Accumulate reasoning_content"
        Stream->>Stream: "Accumulate content_text"
        Stream->>Stream: "Accumulate tool_calls_data"
        Stream->>Loop: "ReconstructedMessage object"
        Loop->>Messages: "messages.append(convert_message_for_api(msg))"
        
        alt "Has tool_calls"
            Loop->>Tools: "Execute each tool_call"
            Tools->>Loop: "Return result string"
            Loop->>Messages: "messages.append(tool_result_dict)"
            Loop->>Loop: "Continue to next iteration"
        else "No tool_calls"
            Loop->>Loop: "Task complete - exit loop"
        end
    end
```

**Message Accumulation Sequence**: Shows how messages accumulate during a single iteration, with assistant responses followed by tool results feeding back into the history.

**Sources:** [kimi-writer.py:230-508]()

---

## Token Estimation and Message Serialization

Before each API call, the system estimates the token count of the entire message history [kimi-writer.py:237-262](). This requires serializing messages into a clean format.

### Serialization Process

The `estimate_token_count()` function in utils.py [utils.py:10-69]() performs these steps:

1. **Convert objects to dicts**: Handle OpenAI SDK message objects via `model_dump()` [utils.py:28-34]()
2. **Extract only serializable fields**: Keep only `role`, `content`, `name`, `tool_calls`, `tool_call_id` [utils.py:36-49]()
3. **Remove None/empty values**: Clean up the message structure
4. **POST to token estimation endpoint**: Send to `/tokenizers/estimate-token-count` [utils.py:60-69]()

### Fields Preserved During Serialization

| Field | Preserved | Reason |
|-------|-----------|--------|
| `role` | ✓ | Required for all messages |
| `content` | ✓ | Main message content (if not None) |
| `name` | ✓ | Identifies tool in tool messages |
| `tool_calls` | ✓ | Critical for function calling |
| `tool_call_id` | ✓ | Links tool results to calls |
| `reasoning_content` | ✗ | Not included in token estimation |

**Note**: `reasoning_content` is preserved in the message history [kimi-writer.py:141-145]() but excluded from token estimation serialization [utils.py:36-49]().

**Sources:** [utils.py:10-69](), [kimi-writer.py:237-262]()

---

## Message History Replacement During Compression

When token count exceeds `COMPRESSION_THRESHOLD` (180,000 tokens) [kimi-writer.py:242-258](), the system triggers `compress_context_impl()`. This function returns a new, compressed message list that **replaces** the existing history:

```python
compression_result = compress_context_impl(
    messages=messages,
    client=client,
    model=MODEL_NAME,
    keep_recent=10
)

if "compressed_messages" in compression_result:
    messages = compression_result["compressed_messages"]  # Complete replacement
```

The compressed messages list contains:
- The original system prompt
- A summarized user message containing all previous context
- The most recent N messages (default: 10) preserved in full

This replacement is **destructive** - the original message objects are discarded and only exist in the saved context summary file. The agent continues execution with the new, shorter message list.

**Sources:** [kimi-writer.py:242-258](), [kimi-writer.py:456-466](), [tools/compression.py]()

---

## State Persistence Points

The message history is persisted to disk at three critical points:

| Persistence Point | Trigger | Keep Recent | Purpose |
|-------------------|---------|-------------|---------|
| **Auto-backup** | Every 50 iterations | All messages | Recovery capability |
| **Manual interrupt** | Ctrl+C by user | All messages | Save progress before exit |
| **Auto-compression** | Token count ≥ 180K | 10 messages | Continue execution |
| **Final save** | Max iterations reached | All messages | End-of-session backup |

All persistence operations use `compress_context_impl()` [kimi-writer.py:265-277, 486-502, 517-529](), but with different `keep_recent` parameters. When `keep_recent=len(messages)`, the function saves a summary but does not modify the message list.

**Sources:** [kimi-writer.py:265-277](), [kimi-writer.py:486-502](), [kimi-writer.py:517-529]()

---

## ReconstructedMessage Object

During streaming response processing, the system accumulates chunks into a `ReconstructedMessage` object [kimi-writer.py:392-417]():

```python
class ReconstructedMessage:
    def __init__(self):
        self.role = role or "assistant"
        self.content = content_text if content_text else None
        self.reasoning_content = reasoning_content if reasoning_content else None
        self.tool_calls = None  # Built from tool_calls_data list
```

This object mimics the structure of OpenAI SDK message objects, making it compatible with `convert_message_for_api()`. The tool_calls are reconstructed as proper objects with nested attributes [kimi-writer.py:399-415]().

**Sources:** [kimi-writer.py:392-417]()

---

## Message History and Tool Execution

Tool execution creates a bidirectional flow between the message history and tool implementations:

```mermaid
graph LR
    Messages["messages list"]
    Assistant["Assistant message<br/>with tool_calls"]
    Dispatcher["Tool dispatcher<br/>tool_map.get(func_name)"]
    Impl["Tool implementation<br/>(write_file_impl, etc)"]
    Result["Tool result string"]
    ToolMsg["Tool message dict"]
    
    Messages -->|"Last message"| Assistant
    Assistant -->|"Extract tool_calls"| Dispatcher
    Dispatcher -->|"Call with args"| Impl
    Impl -->|"Return result"| Result
    Result -->|"Wrap in dict"| ToolMsg
    ToolMsg -->|"Append"| Messages
    
    style Messages fill:#f9f9f9
    style ToolMsg fill:#f9f9f9
```

**Tool Execution Flow**: Each tool call in an assistant message generates exactly one tool result message that is appended to the history, maintaining a clear call-response pattern.

**Sources:** [kimi-writer.py:432-484]()

---

## Summary

The message history management system maintains state through a simple but powerful design:

- **Central State**: Single `messages` list accumulates all conversation turns
- **Format Conversion**: `convert_message_for_api()` ensures compatibility between object and dict formats
- **Structured Types**: Four message types (system, user, assistant, tool) with clear roles
- **State Preservation**: Special fields like `reasoning_content` and `tool_calls` are explicitly preserved
- **Compression**: Message list can be replaced entirely during compression while maintaining continuity
- **Persistence**: Multiple backup points ensure recoverability without interrupting execution
- **Tool Integration**: Tool calls and results are seamlessly integrated into the message flow

This architecture enables the agent to operate autonomously while maintaining a complete, recoverable history of all actions and decisions.

**Sources:** [kimi-writer.py:119-508](), [utils.py:10-69, 154-193]()

---

# Page: Streaming Response Processing

# Streaming Response Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py

</details>



## Purpose and Scope

This document details the streaming response processing system that handles real-time API responses from the Moonshot AI service. The system processes streaming chunks incrementally, accumulates separate data streams (reasoning, content, and tool calls), and provides real-time feedback to the user while reconstructing complete message objects.

This page focuses specifically on the streaming mechanics within a single API call iteration. For information about the overall iteration loop and when API calls are made, see [Main Execution Loop](#4.1). For how the reconstructed messages are converted and stored in history, see [Message History and State Management](#4.2). For what happens after message reconstruction (tool execution), see [Tool Execution Pipeline](#4.4).

**Sources:** [kimi-writer.py:283-421]()

---

## Streaming API Call Initialization

The streaming process begins when the agent makes an API call to the Moonshot AI service with streaming enabled. This occurs once per iteration in the main agent loop.

### API Call Configuration

The streaming request is configured at [kimi-writer.py:283-290]() with the following parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `"kimi-k2-thinking"` | The reasoning model identifier |
| `messages` | Current message history | Provides full conversation context |
| `max_tokens` | `65536` (64K) | Maximum tokens to generate per call |
| `tools` | Tool definitions | Makes tools available to the model |
| `temperature` | `1.0` | Sampling temperature optimized for this model |
| `stream` | `True` | Enables incremental chunk delivery |

The streaming response is returned as an iterable `stream` object that yields delta chunks as they become available from the API.

**Sources:** [kimi-writer.py:283-290](), [README.md:213]()

---

## Stream Processing Architecture

The following diagram shows the complete streaming architecture, from API response chunks to the final reconstructed message object:

### Diagram: Streaming Response Processing Pipeline

```mermaid
flowchart TD
    subgraph API["API Response Stream"]
        CHUNKS["stream = client.chat.completions.create(stream=True)"]
        ITER["for chunk in stream:"]
    end
    
    subgraph ChunkProcessing["Chunk Processing (lines 306-380)"]
        CHECK["if not chunk.choices: continue"]
        DELTA["delta = chunk.choices[0].delta"]
        FINISH["finish_reason = chunk.choices[0].finish_reason"]
        
        CHECK --> DELTA
        DELTA --> FINISH
    end
    
    subgraph Accumulators["Accumulator Variables (lines 293-303)"]
        REASON["reasoning_content = ''"]
        CONTENT["content_text = ''"]
        TOOLS["tool_calls_data = []"]
        ROLE["role = None"]
        
        FLAGS["Header Flags:<br/>reasoning_header_printed<br/>content_header_printed<br/>tool_call_header_printed<br/>last_tool_index"]
    end
    
    subgraph DeltaRouting["Delta Routing Logic"]
        HASREASON{"hasattr(delta, 'reasoning_content')<br/>and delta.reasoning_content"}
        HASCONTENT{"hasattr(delta, 'content')<br/>and delta.content"}
        HASTOOLS{"hasattr(delta, 'tool_calls')<br/>and delta.tool_calls"}
        
        REASON_PROC["reasoning_content += delta.reasoning_content<br/>print(delta.reasoning_content)"]
        CONTENT_PROC["content_text += delta.content<br/>print(delta.content)"]
        TOOLS_PROC["Accumulate tool call data<br/>Show progress indicator"]
    end
    
    subgraph Reconstruction["Message Reconstruction (lines 392-417)"]
        CLASS["class ReconstructedMessage"]
        BUILD["Build message with:<br/>role, content, reasoning_content, tool_calls"]
        CONVERT["message = ReconstructedMessage()"]
    end
    
    subgraph History["Add to Message History"]
        TODICT["convert_message_for_api(message)"]
        APPEND["messages.append(msg_dict)"]
    end
    
    CHUNKS --> ITER
    ITER --> CHECK
    FINISH --> DELTA
    
    DELTA --> HASREASON
    DELTA --> HASCONTENT
    DELTA --> HASTOOLS
    
    HASREASON -->|Yes| REASON_PROC
    HASCONTENT -->|Yes| CONTENT_PROC
    HASTOOLS -->|Yes| TOOLS_PROC
    
    REASON_PROC --> REASON
    CONTENT_PROC --> CONTENT
    TOOLS_PROC --> TOOLS
    
    REASON --> CLASS
    CONTENT --> CLASS
    TOOLS --> CLASS
    ROLE --> CLASS
    
    CLASS --> BUILD
    BUILD --> CONVERT
    
    CONVERT --> TODICT
    TODICT --> APPEND
```

**Sources:** [kimi-writer.py:283-421](), [kimi-writer.py:119-168]()

---

## Accumulator Variables and State

The streaming system maintains several accumulator variables that collect data from chunks as they arrive. These accumulators are initialized at [kimi-writer.py:293-303]():

### Core Accumulators

| Variable | Type | Purpose | Initialized To |
|----------|------|---------|----------------|
| `reasoning_content` | `str` | Accumulates reasoning stream | `""` |
| `content_text` | `str` | Accumulates response content | `""` |
| `tool_calls_data` | `list` | Accumulates tool call information | `[]` |
| `role` | `str \| None` | Stores message role | `None` |
| `finish_reason` | `str \| None` | Stores completion reason | `None` |

### Display State Flags

The system tracks which display headers have been printed to avoid duplication:

| Flag | Purpose |
|------|---------|
| `reasoning_header_printed` | Whether reasoning section header was shown |
| `content_header_printed` | Whether content section header was shown |
| `tool_call_header_printed` | Whether tool call header was shown |
| `last_tool_index` | Last tool call index processed (for progress tracking) |

These flags control the conditional printing of section headers at [kimi-writer.py:319-323](), [kimi-writer.py:334-337](), and [kimi-writer.py:357-365]().

**Sources:** [kimi-writer.py:293-303]()

---

## Delta Chunk Processing Logic

Each chunk received from the streaming API contains a `delta` object with partial content. The processing logic routes different delta attributes to their respective accumulators.

### Diagram: Delta Attribute Routing

```mermaid
flowchart LR
    subgraph ChunkLoop["Chunk Processing Loop"]
        CHUNK["chunk from stream"]
        DELTA["delta = chunk.choices[0].delta"]
    end
    
    subgraph RoleExtraction["Role Extraction (line 314-315)"]
        CHECKROLE{"hasattr(delta, 'role')<br/>and delta.role"}
        SETROLE["role = delta.role"]
    end
    
    subgraph ReasoningStream["Reasoning Stream (lines 318-326)"]
        CHECKREASON{"hasattr(delta, 'reasoning_content')<br/>and delta.reasoning_content"}
        PRINTHEADER1["if not reasoning_header_printed:<br/>print header"]
        STREAMREASON["print(delta.reasoning_content)<br/>reasoning_content += delta.reasoning_content"]
    end
    
    subgraph ContentStream["Content Stream (lines 329-340)"]
        CHECKCONTENT{"hasattr(delta, 'content')<br/>and delta.content"}
        PRINTHEADER2["if not content_header_printed:<br/>print header"]
        STREAMCONTENT["print(delta.content)<br/>content_text += delta.content"]
    end
    
    subgraph ToolStream["Tool Calls Stream (lines 343-380)"]
        CHECKTOOLS{"hasattr(delta, 'tool_calls')<br/>and delta.tool_calls"}
        EXPAND["Expand tool_calls_data array if needed"]
        ACCUMULATE["Accumulate id, name, arguments"]
        PROGRESS["Show progress every 500 chars"]
    end
    
    CHUNK --> DELTA
    DELTA --> CHECKROLE
    DELTA --> CHECKREASON
    DELTA --> CHECKCONTENT
    DELTA --> CHECKTOOLS
    
    CHECKROLE -->|Yes| SETROLE
    
    CHECKREASON -->|Yes| PRINTHEADER1
    PRINTHEADER1 --> STREAMREASON
    
    CHECKCONTENT -->|Yes| PRINTHEADER2
    PRINTHEADER2 --> STREAMCONTENT
    
    CHECKTOOLS -->|Yes| EXPAND
    EXPAND --> ACCUMULATE
    ACCUMULATE --> PROGRESS
```

**Sources:** [kimi-writer.py:306-380]()

### Reasoning Content Processing

When `delta.reasoning_content` is present, the system:

1. Checks if the reasoning header has been printed [kimi-writer.py:319-323]()
2. If not, prints a formatted section header showing iteration number
3. Streams the reasoning text directly to stdout with `flush=True` for immediate display
4. Appends the content to the `reasoning_content` accumulator

The reasoning stream provides visibility into the model's thought process as it happens.

### Content Text Processing

When `delta.content` is present, the system:

1. Closes any open reasoning section if needed [kimi-writer.py:331-332]()
2. Prints a content header if not already printed [kimi-writer.py:334-337]()
3. Streams the content text directly to stdout
4. Appends to the `content_text` accumulator

This is the main response content that appears after the model has finished reasoning.

**Sources:** [kimi-writer.py:318-340]()

### Tool Calls Processing

Tool call processing is more complex because tool calls arrive as incremental updates to an array structure. The logic at [kimi-writer.py:343-380]() handles:

#### Array Management

For each `tc_delta` in `delta.tool_calls`:

1. **Index Expansion**: Ensures `tool_calls_data` has enough slots by appending empty structures [kimi-writer.py:346-352]()
2. **Header Printing**: Displays tool name when a new tool index is encountered [kimi-writer.py:357-365]()
3. **Data Accumulation**: Merges `id`, `function.name`, and `function.arguments` into the existing structure [kimi-writer.py:367-374]()

#### Progress Indicators

For tool calls with large arguments (like file content), a progress indicator shows character and word counts:

```python
if tc["chars_received"] % 500 == 0 or tc["chars_received"] < 100:
    words = tc["chars_received"] // 5
    print(f"\r💬 Generating arguments... {tc['chars_received']:,} characters (~{words:,} words)", end="", flush=True)
```

This provides feedback during long content generation, updating every 500 characters.

**Sources:** [kimi-writer.py:343-380]()

---

## Message Reconstruction

After the stream completes, the accumulated data must be reconstructed into a proper message object that can be added to the conversation history.

### ReconstructedMessage Class

The system defines an inline `ReconstructedMessage` class at [kimi-writer.py:392-415]() that mimics the structure of OpenAI message objects:

```python
class ReconstructedMessage:
    def __init__(self):
        self.role = role or "assistant"
        self.content = content_text if content_text else None
        self.reasoning_content = reasoning_content if reasoning_content else None
        self.tool_calls = None
```

### Tool Calls Reconstruction

If `tool_calls_data` contains any complete tool calls, they are converted to proper tool call objects at [kimi-writer.py:399-415]():

```python
if tool_calls_data:
    self.tool_calls = []
    for tc in tool_calls_data:
        if tc["id"]:  # Only add if we have an ID
            tool_call = type('ToolCall', (), {
                'id': tc["id"],
                'type': 'function',
                'function': type('Function', (), {
                    'name': tc["function"]["name"],
                    'arguments': tc["function"]["arguments"]
                })()
            })()
            self.tool_calls.append(tool_call)
```

This creates anonymous objects that match the OpenAI API's tool call structure, with nested `function` objects containing `name` and `arguments` fields.

**Sources:** [kimi-writer.py:392-417]()

---

## Diagram: Message Reconstruction Data Flow

```mermaid
flowchart TD
    subgraph Accumulators["Accumulated Data"]
        RC["reasoning_content (str)"]
        CT["content_text (str)"]
        TCD["tool_calls_data (list of dicts)"]
        R["role (str)"]
    end
    
    subgraph Reconstruction["ReconstructedMessage Construction"]
        INIT["ReconstructedMessage()"]
        SETROLE["self.role = role or 'assistant'"]
        SETCONTENT["self.content = content_text if content_text else None"]
        SETREASON["self.reasoning_content = reasoning_content if reasoning_content else None"]
        SETTOOLS["self.tool_calls = None"]
    end
    
    subgraph ToolCallConversion["Tool Calls Conversion (if tool_calls_data)"]
        CHECKTC{"tool_calls_data<br/>not empty?"}
        LOOP["for tc in tool_calls_data:"]
        CHECKID{"tc['id']<br/>exists?"}
        CREATE["Create ToolCall object with:<br/>- id: tc['id']<br/>- type: 'function'<br/>- function.name: tc['function']['name']<br/>- function.arguments: tc['function']['arguments']"]
        APPEND["self.tool_calls.append(tool_call)"]
    end
    
    subgraph Conversion["Convert to Dict"]
        MSG["message = ReconstructedMessage()"]
        CONV["msg_dict = convert_message_for_api(message)"]
        DICT["Dictionary with:<br/>role, content, reasoning_content, tool_calls"]
    end
    
    subgraph History["Add to History"]
        APPEND_HIST["messages.append(msg_dict)"]
    end
    
    RC --> INIT
    CT --> INIT
    TCD --> INIT
    R --> INIT
    
    INIT --> SETROLE
    SETROLE --> SETCONTENT
    SETCONTENT --> SETREASON
    SETREASON --> SETTOOLS
    
    TCD --> CHECKTC
    CHECKTC -->|Yes| LOOP
    LOOP --> CHECKID
    CHECKID -->|Yes| CREATE
    CREATE --> APPEND
    APPEND --> SETTOOLS
    CHECKTC -->|No| SETTOOLS
    CHECKID -->|No| LOOP
    
    SETTOOLS --> MSG
    MSG --> CONV
    CONV --> DICT
    DICT --> APPEND_HIST
```

**Sources:** [kimi-writer.py:392-421](), [kimi-writer.py:119-168]()

---

## Real-Time Display Management

The streaming system provides three distinct visual sections for different types of content, with headers printed conditionally based on what content is actually received.

### Display Sections

| Section | Trigger | Header Format | Location |
|---------|---------|---------------|----------|
| Reasoning | `delta.reasoning_content` present | `🧠 Reasoning (Iteration X)` with separators | [kimi-writer.py:319-323]() |
| Content | `delta.content` present | `💬 Response:` with dashes | [kimi-writer.py:334-337]() |
| Tool Calls | `delta.tool_calls` present | `🔧 Preparing tool call: {name}` | [kimi-writer.py:357-365]() |

### Section Transitions

The system automatically manages transitions between sections:

- **Reasoning → Content**: Prints closing separator before content header [kimi-writer.py:331-332]()
- **Content Completion**: Prints closing dashes after stream ends [kimi-writer.py:383-384]()
- **Tool Call Completion**: Prints completion message [kimi-writer.py:387-389]()

### Progressive Disclosure

Tool call argument generation includes progressive character/word count updates:

```
💬 Generating arguments... 1,500 characters (~300 words)
```

This provides feedback during potentially long content generation operations, updating every 500 characters at [kimi-writer.py:376-380]().

**Sources:** [kimi-writer.py:299-389]()

---

## Integration with Message History

After message reconstruction, the system converts the message to a dictionary format suitable for API calls and appends it to the conversation history.

### Conversion Process

The `convert_message_for_api()` function at [kimi-writer.py:119-168]() handles the conversion:

1. **Dictionary Check**: If already a dict, returns as-is
2. **Role Extraction**: Copies the `role` attribute
3. **Content Preservation**: Includes `content` if present
4. **Reasoning Preservation**: Includes `reasoning_content` using `hasattr()` check [kimi-writer.py:142-145]()
5. **Tool Calls Conversion**: Converts tool call objects to dict format [kimi-writer.py:148-159]()
6. **Metadata Fields**: Preserves `tool_call_id` and `name` for tool response messages [kimi-writer.py:162-166]()

### Adding to History

The converted message is appended to the `messages` list at [kimi-writer.py:421]():

```python
messages.append(convert_message_for_api(message))
```

This integrated message becomes part of the context for subsequent API calls, maintaining full conversation continuity including reasoning content.

**Sources:** [kimi-writer.py:119-168](), [kimi-writer.py:419-421]()

---

## Stream Completion Detection

The streaming loop continues until all chunks are processed. The system checks `finish_reason` from each chunk at [kimi-writer.py:311]() to detect completion.

After reconstruction, the system examines the message to determine next steps:

```python
if not message.tool_calls:
    # Task completed - no more tool calls
    print("✅ TASK COMPLETED")
    break
```

If tool calls are present, the loop continues to tool execution (see [Tool Execution Pipeline](#4.4)). If no tool calls are present, the agent has completed its task and the loop terminates at [kimi-writer.py:424-430]().

**Sources:** [kimi-writer.py:311](), [kimi-writer.py:424-430]()

---

## Summary

The streaming response processing system provides real-time visibility into the agent's operation through:

1. **Incremental Processing**: Chunks processed as they arrive with immediate display
2. **Separate Accumulators**: Three independent streams (reasoning, content, tool calls) managed simultaneously  
3. **Progressive Feedback**: Headers and progress indicators show what's happening
4. **Complete Reconstruction**: All streaming data faithfully reconstructed into proper message objects
5. **History Integration**: Converted messages preserve all fields including reasoning content

This architecture enables the user to watch the agent think, write, and decide on tool calls in real-time, while maintaining complete conversation context for the API's reasoning model.

**Sources:** [kimi-writer.py:283-421](), [README.md:159-164]()

---

# Page: Tool Execution Pipeline

# Tool Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- kimi-writer.py
- tools/__init__.py
- utils.py

</details>



This document describes how the agent extracts tool calls from assistant responses, dispatches them to their implementations, and integrates the results back into the conversation history. This pipeline is the core mechanism that enables the agent to take actions in the filesystem.

For tool definitions and schemas, see [Tool Definitions and Schemas](#6.2). For individual tool implementations, see [Tools Reference](#5).

## Overview

The tool execution pipeline consists of four major phases:

1. **Tool Call Accumulation**: During streaming response processing, tool call data is accumulated from delta chunks
2. **Message Reconstruction**: Complete tool call objects are reconstructed from accumulated data
3. **Tool Dispatch**: Tool calls are parsed and dispatched to their implementations via `tool_map`
4. **Result Integration**: Tool results are formatted as messages and appended to conversation history

This pipeline executes within the main agentic loop after each API response, creating a feedback cycle where tool results inform the next iteration.

Sources: [kimi-writer.py:342-484]()

## Tool Call Accumulation from Streaming Response

### Streaming Delta Processing

During streaming response processing, tool call data arrives incrementally in delta chunks. The system maintains a `tool_calls_data` list to accumulate this data:

```python
tool_calls_data = []  # Accumulator for tool call data
```

Each delta chunk may contain partial tool call information at a specific index. The accumulator dynamically expands to accommodate new tool calls:

[kimi-writer.py:342-380]()

**Accumulation Logic**:

```mermaid
flowchart TD
    Start["Stream chunk received"]
    HasToolCalls{"delta.tool_calls<br/>present?"}
    Start --> HasToolCalls
    
    HasToolCalls -->|No| End["Continue to next chunk"]
    HasToolCalls -->|Yes| IterateDeltas["For each tc_delta in<br/>delta.tool_calls"]
    
    IterateDeltas --> CheckIndex{"tool_calls_data[tc_delta.index]<br/>exists?"}
    
    CheckIndex -->|No| ExpandList["Append new dict to<br/>tool_calls_data"]
    CheckIndex -->|Yes| GetSlot["Get tc =<br/>tool_calls_data[tc_delta.index]"]
    
    ExpandList --> UpdateFields
    GetSlot --> UpdateFields["Update fields:<br/>- tc['id'] if tc_delta.id<br/>- tc['function']['name'] if present<br/>- tc['function']['arguments'] += delta"]
    
    UpdateFields --> TrackProgress["tc['chars_received'] +=<br/>len(delta.function.arguments)"]
    
    TrackProgress --> ShowProgress{"chars_received % 500 == 0<br/>or < 100?"}
    
    ShowProgress -->|Yes| PrintProgress["Print progress indicator:<br/>'💬 Generating arguments...<br/>X characters (~Y words)'"]
    ShowProgress -->|No| NextDelta
    
    PrintProgress --> NextDelta["Next tc_delta"]
    NextDelta --> IterateDeltas
    
    style tool_calls_data fill:#f9f9f9
    style tc fill:#f9f9f9
```

**Accumulator Structure**:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | string | Unique identifier for this tool call |
| `type` | string | Always `"function"` |
| `function.name` | string | Name of the tool to invoke |
| `function.arguments` | string | JSON string of arguments (accumulated incrementally) |
| `chars_received` | int | Progress tracking for display purposes |

Sources: [kimi-writer.py:295-296](), [kimi-writer.py:342-380]()

## Message Reconstruction

### Converting Accumulated Data to Tool Call Objects

After streaming completes, accumulated tool call data must be reconstructed into proper tool call objects that conform to the OpenAI message format:

[kimi-writer.py:392-417]()

```mermaid
flowchart LR
    subgraph Input["Accumulated Data"]
        TCD["tool_calls_data<br/>(list of dicts)"]
        RC["reasoning_content<br/>(string)"]
        CT["content_text<br/>(string)"]
    end
    
    subgraph Reconstruction["ReconstructedMessage Class"]
        Init["__init__ method"]
        RoleField["self.role = 'assistant'"]
        ContentField["self.content = content_text"]
        ReasoningField["self.reasoning_content =<br/>reasoning_content"]
        ToolCallsField["self.tool_calls = []"]
        
        Init --> RoleField
        Init --> ContentField
        Init --> ReasoningField
        Init --> ToolCallsField
    end
    
    subgraph Conversion["Tool Call Conversion"]
        Loop["For each tc in tool_calls_data"]
        CheckID{"tc['id']<br/>exists?"}
        CreateObj["Create anonymous object:<br/>- id: tc['id']<br/>- type: 'function'<br/>- function.name<br/>- function.arguments"]
        AppendTC["Append to self.tool_calls"]
        
        Loop --> CheckID
        CheckID -->|Yes| CreateObj
        CheckID -->|No| Skip["Skip (incomplete)"]
        CreateObj --> AppendTC
    end
    
    TCD --> Loop
    RC --> ReasoningField
    CT --> ContentField
    
    AppendTC --> MessageObj["message =<br/>ReconstructedMessage()"]
    
    style tool_calls_data fill:#f9f9f9
    style ReconstructedMessage fill:#f9f9f9
```

**Key Implementation Details**:

1. **Role Assignment**: Always set to `"assistant"` since tool calls come from the model
2. **Content Handling**: Only set if `content_text` is non-empty, otherwise `None`
3. **Reasoning Preservation**: `reasoning_content` is preserved as a message attribute
4. **Tool Call Filtering**: Only tool calls with an `id` are included (incomplete calls are skipped)
5. **Object Structure**: Tool calls use anonymous objects with typed attributes (`id`, `type`, `function`)

Sources: [kimi-writer.py:392-417]()

### Message Conversion and History Integration

The reconstructed message is converted to a dictionary format suitable for API calls and appended to the conversation history:

[kimi-writer.py:419-421]()

```mermaid
sequenceDiagram
    participant Message as ReconstructedMessage
    participant Convert as convert_message_for_api()
    participant History as messages (list)
    
    Message->>Convert: Pass message object
    Convert->>Convert: Check if already dict
    Convert->>Convert: Extract role, content
    Convert->>Convert: Preserve reasoning_content
    Convert->>Convert: Convert tool_calls to dict format
    Convert-->>History: Append converted dict
    
    Note over History: Message now part of<br/>conversation history
```

The `convert_message_for_api()` function ensures all message attributes are serializable for API calls while preserving extended attributes like `reasoning_content`.

Sources: [kimi-writer.py:119-168](), [kimi-writer.py:419-421]()

## Tool Dispatch Logic

### Dispatch Entry Point

Tool dispatch begins after verifying that tool calls exist in the assistant's response:

[kimi-writer.py:423-434]()

```mermaid
flowchart TD
    CheckCalls{"message.tool_calls<br/>exists and non-empty?"}
    
    CheckCalls -->|No| Complete["Print 'TASK COMPLETED'<br/>Break from loop"]
    CheckCalls -->|Yes| CountTools["Print count:<br/>'Model decided to call<br/>N tool(s)'"]
    
    CountTools --> IterateTools["For each tool_call in<br/>message.tool_calls"]
    
    style Complete fill:#e8f5e9
```

**Completion Detection**: The absence of tool calls signals task completion, terminating the agentic loop.

Sources: [kimi-writer.py:423-434]()

### Tool Call Parsing and Execution

Each tool call is parsed and executed through the following pipeline:

```mermaid
flowchart TD
    Start["tool_call from message.tool_calls"]
    
    Extract["Extract:<br/>- func_name = tool_call.function.name<br/>- args_str = tool_call.function.arguments"]
    
    Start --> Extract
    
    Parse["Try JSON parse:<br/>args = json.loads(args_str)"]
    
    Extract --> Parse
    
    ParseError{"JSONDecodeError?"}
    Parse --> ParseError
    
    ParseError -->|Yes| EmptyArgs["args = {}"]
    ParseError -->|No| PrintCall["Print tool name and arguments"]
    
    EmptyArgs --> PrintCall
    
    Lookup["tool_func = tool_map.get(func_name)"]
    PrintCall --> Lookup
    
    CheckFunc{"tool_func exists?"}
    Lookup --> CheckFunc
    
    CheckFunc -->|No| ErrorResult["result = 'Error: Unknown tool'"]
    CheckFunc -->|Yes| SpecialCheck{"func_name ==<br/>'compress_context'?"}
    
    SpecialCheck -->|Yes| CompressCall["compress_context_impl(<br/>messages=messages,<br/>client=client,<br/>model=MODEL_NAME,<br/>keep_recent=10)"]
    
    SpecialCheck -->|No| StandardCall["tool_func(**args)"]
    
    CompressCall --> ExtractResult["Extract result from result_data"]
    ExtractResult --> UpdateMessages{"'compressed_messages'<br/>in result_data?"}
    
    UpdateMessages -->|Yes| ReplaceHistory["messages =<br/>result_data['compressed_messages']"]
    UpdateMessages -->|No| FormatResult
    
    ReplaceHistory --> FormatResult["Format result for display"]
    StandardCall --> FormatResult
    ErrorResult --> FormatResult
    
    FormatResult --> TruncateCheck{"len(result) > 200?"}
    
    TruncateCheck -->|Yes| PrintTrunc["Print result[:200]..."]
    TruncateCheck -->|No| PrintFull["Print full result"]
    
    PrintTrunc --> CreateToolMsg
    PrintFull --> CreateToolMsg["Create tool message:<br/>{role: 'tool',<br/>tool_call_id: tool_call.id,<br/>name: func_name,<br/>content: str(result)}"]
    
    CreateToolMsg --> AppendMsg["messages.append(tool_message)"]
    
    style compress_context_impl fill:#fff3e0
    style tool_map fill:#f9f9f9
```

**Tool Map Structure**:

The `tool_map` dictionary maps function names to their implementations:

```python
{
    "create_project": create_project_impl,
    "write_file": write_file_impl,
    "compress_context": compress_context_impl
}
```

Sources: [kimi-writer.py:435-484](), [utils.py:138-151]()

### Special Handling: compress_context

The `compress_context` tool receives special treatment because it requires parameters that are not passed by the agent:

[kimi-writer.py:454-466]()

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `messages` | Current conversation history | Messages to compress |
| `client` | OpenAI client instance | For making API calls |
| `model` | `MODEL_NAME` constant | Model to use for summarization |
| `keep_recent` | Hardcoded: `10` | Number of recent messages to preserve |

**Return Value Handling**:

The `compress_context_impl` function returns a dictionary with potential keys:

- `message`: Human-readable result string
- `compressed_messages`: Replacement message history (if compression occurred)
- `summary_file`: Path to saved context summary file
- `tokens_saved`: Estimated token reduction

When `compressed_messages` is present, the entire `messages` list is **replaced**, not appended to. This ensures the compressed history becomes the new conversation state.

Sources: [kimi-writer.py:454-466]()

## Result Integration

### Tool Message Format

Tool execution results are formatted as messages with role `"tool"` and added back to the conversation history:

```python
tool_message = {
    "role": "tool",
    "tool_call_id": tool_call.id,  # Links result to original call
    "name": func_name,              # Tool that was executed
    "content": str(result)          # Execution result
}
```

[kimi-writer.py:477-484]()

```mermaid
graph LR
    subgraph ToolExecution["Tool Execution"]
        Call["tool_func(**args)"]
        Result["result"]
    end
    
    subgraph MessageCreation["Message Creation"]
        Format["Format as tool message:<br/>- role: 'tool'<br/>- tool_call_id<br/>- name<br/>- content: str(result)"]
    end
    
    subgraph History["Message History"]
        SysMsg["System message"]
        UserMsg["User message"]
        AssistMsg["Assistant message<br/>(with tool_calls)"]
        ToolMsg1["Tool message 1"]
        ToolMsgN["Tool message N"]
        NextIter["Next iteration..."]
        
        SysMsg --> UserMsg
        UserMsg --> AssistMsg
        AssistMsg --> ToolMsg1
        ToolMsg1 --> ToolMsgN
        ToolMsgN --> NextIter
    end
    
    Call --> Result
    Result --> Format
    Format --> ToolMsg1
    
    style messages fill:#f9f9f9
```

**Result String Conversion**:

All results are converted to strings using `str(result)` before being added to message content. This ensures compatibility with the API's expected format, regardless of the tool's return type.

**Linking Mechanism**:

The `tool_call_id` field links the result back to the original tool call in the assistant message. This allows the API to understand which tool call produced which result, especially when multiple tools are called in one response.

Sources: [kimi-writer.py:477-484]()

## Complete Execution Sequence

### End-to-End Tool Execution Flow

The following diagram shows the complete sequence from API response to next iteration:

```mermaid
sequenceDiagram
    participant API as Moonshot API
    participant Stream as Stream Processor
    participant Reconstruct as Message Reconstruction
    participant History as messages
    participant Dispatch as Tool Dispatcher
    participant ToolImpl as Tool Implementation
    
    API->>Stream: Stream response chunks
    loop For each chunk
        Stream->>Stream: Accumulate reasoning_content
        Stream->>Stream: Accumulate content_text
        Stream->>Stream: Accumulate tool_calls_data
    end
    
    Stream->>Reconstruct: Pass accumulated data
    Reconstruct->>Reconstruct: Create ReconstructedMessage
    Reconstruct->>Reconstruct: Build tool_calls list
    
    Reconstruct->>History: Append converted message
    
    alt No tool calls
        History-->>Dispatch: Task complete
        Dispatch->>Dispatch: Break loop
    else Has tool calls
        History->>Dispatch: Iterate tool_calls
        
        loop For each tool_call
            Dispatch->>Dispatch: Parse arguments
            Dispatch->>Dispatch: Lookup in tool_map
            
            alt compress_context
                Dispatch->>ToolImpl: compress_context_impl(<br/>messages, client, model, keep_recent)
                ToolImpl-->>Dispatch: Return compressed_messages
                Dispatch->>History: Replace entire messages list
            else Other tools
                Dispatch->>ToolImpl: tool_func(**args)
                ToolImpl-->>Dispatch: Return result string
            end
            
            Dispatch->>History: Append tool message
        end
        
        History->>API: Continue to next iteration
    end
```

Sources: [kimi-writer.py:280-507]()

## Error Handling

### Tool Execution Error Cases

The tool execution pipeline handles several error scenarios:

```mermaid
flowchart TD
    Start["Tool call extracted"]
    
    ParseJSON["json.loads(args_str)"]
    
    Start --> ParseJSON
    
    JSONError{"JSONDecodeError?"}
    ParseJSON --> JSONError
    
    JSONError -->|Yes| UseEmpty["Use empty dict: args = {}"]
    JSONError -->|No| LookupTool["tool_map.get(func_name)"]
    
    UseEmpty --> LookupTool
    
    ToolExists{"Tool found in map?"}
    LookupTool --> ToolExists
    
    ToolExists -->|No| UnknownError["result = 'Error: Unknown tool'<br/>Print error message"]
    ToolExists -->|Yes| ExecuteTool["Execute tool_func(**args)"]
    
    ExecuteTool --> ToolError{"Exception raised?"}
    
    ToolError -->|Yes| PropagateError["Exception propagates<br/>to outer try-catch"]
    ToolError -->|No| Success["result = tool output"]
    
    UnknownError --> CreateMessage["Create tool message"]
    Success --> CreateMessage
    PropagateError --> IterationError["Caught by iteration try-catch:<br/>Print error, continue to next iteration"]
    
    CreateMessage --> AppendHistory["Append to messages"]
    
    style UnknownError fill:#ffebee
    style ToolError fill:#ffebee
    style IterationError fill:#ffebee
```

**Error Handling Levels**:

1. **Argument Parsing**: JSON decode errors are caught and replaced with empty dict `{}`
2. **Unknown Tools**: Handled gracefully with error message in tool result
3. **Tool Implementation Errors**: Propagate to iteration-level try-catch, which logs error and continues
4. **Iteration-Level Catch**: Prevents single tool failure from terminating entire agent session

[kimi-writer.py:439-442](), [kimi-writer.py:504-507]()

### Keyboard Interrupt Handling

User interruption (Ctrl+C) during tool execution triggers a graceful shutdown:

[kimi-writer.py:486-502]()

```mermaid
flowchart TD
    Interrupt["KeyboardInterrupt raised"]
    
    Interrupt --> PrintMsg["Print '⚠️  Interrupted by user.<br/>Saving context...'"]
    
    PrintMsg --> TrySave["Try compress_context_impl(<br/>messages, client, model,<br/>keep_recent=len(messages))"]
    
    TrySave --> SaveSuccess{"Summary file saved?"}
    
    SaveSuccess -->|Yes| PrintPath["Print:<br/>'✓ Context saved to: [path]'<br/>'To resume, run:'<br/>'python kimi-writer.py --recover [path]'"]
    
    SaveSuccess -->|No| Silent["Ignore save failure"]
    
    PrintPath --> Exit["sys.exit(0)"]
    Silent --> Exit
```

This ensures that user interruptions don't lose progress, as the current conversation state is saved to a context summary file before exiting.

Sources: [kimi-writer.py:486-502]()

## Tool Map Resolution

### Tool Name to Implementation Mapping

The `get_tool_map()` function creates the mapping used during dispatch:

[utils.py:138-151]()

```python
def get_tool_map() -> Dict[str, Callable]:
    from tools import write_file_impl, create_project_impl, compress_context_impl
    
    return {
        "create_project": create_project_impl,
        "write_file": write_file_impl,
        "compress_context": compress_context_impl
    }
```

**Import Architecture**:

```mermaid
graph TD
    Main["kimi-writer.py"]
    Utils["utils.py::get_tool_map()"]
    Registry["tools/__init__.py"]
    
    Project["tools/project.py::<br/>create_project_impl()"]
    Writer["tools/writer.py::<br/>write_file_impl()"]
    Compress["tools/compression.py::<br/>compress_context_impl()"]
    
    Main --> Utils
    Utils --> Registry
    Registry --> Project
    Registry --> Writer
    Registry --> Compress
    
    Utils --> MapDict["{'create_project': create_project_impl,<br/>'write_file': write_file_impl,<br/>'compress_context': compress_context_impl}"]
    
    Project --> MapDict
    Writer --> MapDict
    Compress --> MapDict
```

The registry pattern (`tools/__init__.py`) centralizes tool exports, making it easy to add new tools by:
1. Implementing the tool in `tools/` directory
2. Adding to `__all__` in `tools/__init__.py`
3. Adding to dictionary in `get_tool_map()`

Sources: [utils.py:138-151](), [tools/__init__.py:1-15]()

---

# Page: Tools Reference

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

# Page: Project Management Tool

# Project Management Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tools/__init__.py
- tools/project.py
- utils.py

</details>



## Purpose and Scope

This document details the implementation of the project management tool (`tools/project.py`), which handles project folder creation and tracks the active project location. This tool must be called first before any files can be written. For information about writing files to the project folder, see [File Writing Tool](#5.2). For the tool's JSON schema definition used by the agent, see [Tool Definitions and Schemas](#6.2).

---

## Overview

The project management tool provides the `create_project` function to the agent, implemented as `create_project_impl()`. This tool performs three critical functions:

1. **Sanitizes project names** for filesystem compatibility
2. **Creates project folders** under `output/` directory
3. **Maintains global state** of the currently active project folder

The tool ensures that only one project can be active at a time, and the file writing tool depends on this active project folder to know where to write files.

**Sources:** [tools/project.py:1-101]()

---

## Global State Management

The module maintains a single global variable to track the active project:

```python
_active_project_folder: Optional[str] = None
```

This variable stores the absolute path to the currently active project folder and is set when `create_project_impl()` successfully creates or identifies an existing project folder.

### State Accessor Functions

| Function | Parameters | Returns | Purpose |
|----------|-----------|---------|---------|
| `get_active_project_folder()` | None | `Optional[str]` | Returns current active project path or `None` |
| `set_active_project_folder()` | `folder_path: str` | `None` | Sets the active project folder |

The file writer tool queries this state via `get_active_project_folder()` to determine where to write files. If no project is active, file writing operations will fail.

**Sources:** [tools/project.py:10-11](), [tools/project.py:36-54]()

---

## Folder Name Sanitization

The `sanitize_folder_name()` function ensures project names are filesystem-compatible by applying a series of transformations:

### Sanitization Rules

| Step | Operation | Example |
|------|-----------|---------|
| 1. Strip whitespace | `name.strip()` | `"  my project  "` → `"my project"` |
| 2. Replace spaces | Replace with underscores | `"my project"` → `"my_project"` |
| 3. Remove invalid chars | Keep only `[a-zA-Z0-9_-]` | `"my_project@2024!"` → `"my_project2024"` |
| 4. Strip edge chars | Remove leading/trailing `-_` | `"_my_project_"` → `"my_project"` |
| 5. Empty fallback | Use `"untitled_project"` if empty | `""` → `"untitled_project"` |

### Sanitization Flow Diagram

```mermaid
flowchart TD
    Input["Input: project_name"]
    Strip["Strip whitespace<br/>name.strip()"]
    Space["Replace spaces with underscores<br/>replace(' ', '_')"]
    Regex["Remove invalid characters<br/>re.sub(r'[^\w\-]', '', name)"]
    Trim["Strip edge hyphens/underscores<br/>strip('-_')"]
    Check{"Is name empty?"}
    Default["Set name = 'untitled_project'"]
    Return["Return sanitized name"]
    
    Input --> Strip
    Strip --> Space
    Space --> Regex
    Regex --> Trim
    Trim --> Check
    Check -->|Yes| Default
    Check -->|No| Return
    Default --> Return
```

**Sources:** [tools/project.py:14-33]()

---

## Project Creation Implementation

The `create_project_impl()` function is the core implementation mapped to the `create_project` tool name in [utils.py:148]().

### Function Signature

```python
def create_project_impl(project_name: str) -> str
```

**Parameters:**
- `project_name`: The desired project name (will be sanitized)

**Returns:**
- Success message with folder path, or error message string

### Execution Flow

```mermaid
flowchart TD
    Start["create_project_impl(project_name)"]
    Sanitize["Sanitize folder name<br/>sanitized_name = sanitize_folder_name(project_name)"]
    GetRoot["Determine root directory<br/>script_dir = dirname(__file__)<br/>root_dir = dirname(script_dir)"]
    OutputDir["Construct output path<br/>output_dir = join(root_dir, 'output')"]
    CheckOutput{"Does output/<br/>exist?"}
    CreateOutput["Create output/ directory<br/>makedirs(output_dir)"]
    OutputError["Return error message"]
    ProjectPath["Construct project path<br/>project_path = join(output_dir, sanitized_name)"]
    CheckExists{"Does project<br/>folder exist?"}
    SetExisting["Set as active folder<br/>_active_project_folder = project_path"]
    ReturnExists["Return 'already exists' message"]
    CreateFolder["Create project folder<br/>makedirs(project_path)"]
    CreateError["Return error message"]
    SetNew["Set as active folder<br/>_active_project_folder = project_path"]
    ReturnSuccess["Return success message"]
    
    Start --> Sanitize
    Sanitize --> GetRoot
    GetRoot --> OutputDir
    OutputDir --> CheckOutput
    CheckOutput -->|No| CreateOutput
    CheckOutput -->|Yes| ProjectPath
    CreateOutput -->|Success| ProjectPath
    CreateOutput -->|Failure| OutputError
    ProjectPath --> CheckExists
    CheckExists -->|Yes| SetExisting
    CheckExists -->|No| CreateFolder
    SetExisting --> ReturnExists
    CreateFolder -->|Success| SetNew
    CreateFolder -->|Failure| CreateError
    SetNew --> ReturnSuccess
```

### Implementation Details

**Root Directory Resolution:**

The function determines the root directory by navigating up from the `tools/` directory:

```python
script_dir = os.path.dirname(os.path.abspath(__file__))  # tools/
root_dir = os.path.dirname(script_dir)                   # root/
```

This ensures `output/` is created at the repository root, not inside `tools/`.

**Output Directory Creation:**

The `output/` directory is created if it doesn't exist [tools/project.py:77-82](). This operation uses `makedirs(exist_ok=True)` to avoid errors if it already exists.

**Existing Folder Handling:**

If the project folder already exists [tools/project.py:88-91](), the function:
- Does **not** create a new folder
- Sets it as the active project folder
- Returns a message indicating reuse of existing folder

This allows resuming work on existing projects without conflicts.

**Global State Update:**

On success, the function sets the global `_active_project_folder` variable [tools/project.py:90]() or [tools/project.py:96](), enabling subsequent file write operations.

**Sources:** [tools/project.py:57-100]()

---

## Directory Structure

The tool creates the following filesystem structure:

```
repository-root/
├── tools/
│   └── project.py          # This module
├── output/                  # Created if doesn't exist
│   └── {sanitized_name}/   # Project folder
│       └── (files written by write_file tool)
```

### Path Construction Table

| Component | Example Value | Source |
|-----------|--------------|--------|
| Repository root | `/home/user/kimi-writer/` | Calculated from `__file__` |
| Output directory | `/home/user/kimi-writer/output/` | `os.path.join(root_dir, "output")` |
| Project name (raw) | `"My Novel Project!"` | Function parameter |
| Project name (sanitized) | `"My_Novel_Project"` | After `sanitize_folder_name()` |
| Full project path | `/home/user/kimi-writer/output/My_Novel_Project/` | Final absolute path |

**Sources:** [tools/project.py:72-85]()

---

## Integration with File Writing Tool

The file writing tool (`tools/writer.py`) depends on the project management tool's global state to determine where to write files.

### Dependency Flow Diagram

```mermaid
graph LR
    Agent["Agent Reasoning Engine"]
    CreateTool["create_project<br/>tool call"]
    CreateImpl["create_project_impl()"]
    GlobalState["_active_project_folder<br/>global variable"]
    WriteTool["write_file<br/>tool call"]
    WriteImpl["write_file_impl()"]
    GetActive["get_active_project_folder()"]
    FileSystem["Filesystem:<br/>output/project_name/file.md"]
    
    Agent --> CreateTool
    CreateTool --> CreateImpl
    CreateImpl --> GlobalState
    
    Agent --> WriteTool
    WriteTool --> WriteImpl
    WriteImpl --> GetActive
    GetActive --> GlobalState
    WriteImpl --> FileSystem
    
    GlobalState -.->|"provides path"| WriteImpl
```

The sequence of operations is:

1. Agent calls `create_project` with a project name
2. `create_project_impl()` sets `_active_project_folder`
3. Agent calls `write_file` to create content
4. `write_file_impl()` queries `get_active_project_folder()` for the path
5. Files are written to the active project folder

If `write_file` is called before `create_project`, the file write will fail because `_active_project_folder` is `None`.

**Sources:** [tools/project.py:36-43](), [tools/writer.py:1-101]() (conceptual dependency)

---

## Tool Definition Schema

The agent receives this tool definition from [utils.py:83-95]():

```json
{
  "type": "function",
  "function": {
    "name": "create_project",
    "description": "Creates a new project folder in the 'output' directory with a sanitized name. This should be called first before writing any files. Only one project can be active at a time.",
    "parameters": {
      "type": "object",
      "properties": {
        "project_name": {
          "type": "string",
          "description": "The name for the project folder (will be sanitized for filesystem compatibility)"
        }
      },
      "required": ["project_name"]
    }
  }
}
```

The description explicitly instructs the agent that:
- This must be called **first** before writing files
- Only **one project** can be active at a time
- The name will be **sanitized** for filesystem compatibility

**Sources:** [utils.py:83-95]()

---

## Export and Registration

The tool is exported through the tools module registry:

**Module Export:** [tools/__init__.py:7]()
```python
from .project import create_project_impl
```

**Public API:** [tools/__init__.py:10-14]()
```python
__all__ = [
    'create_project_impl',
    # ... other tools
]
```

**Tool Mapping:** [utils.py:147-151]()
```python
def get_tool_map() -> Dict[str, Callable]:
    return {
        "create_project": create_project_impl,
        # ... other tools
    }
```

This three-layer system separates:
1. **Implementation** (`tools/project.py`)
2. **Module exports** (`tools/__init__.py`)
3. **Agent-facing mapping** (`utils.py`)

**Sources:** [tools/__init__.py:1-14](), [utils.py:138-151]()

---

## Error Handling

The function returns string messages for all outcomes, including errors:

| Error Condition | Return Message Pattern | Line Reference |
|----------------|----------------------|----------------|
| Output directory creation fails | `"Error creating output directory: {error}"` | [tools/project.py:82]() |
| Project folder creation fails | `"Error creating project folder: {error}"` | [tools/project.py:99]() |
| Project already exists | `"Project folder already exists at '{path}'. Set as active project folder."` | [tools/project.py:91]() |
| Success (new folder) | `"Successfully created project folder at '{path}'. This is now the active project folder."` | [tools/project.py:97]() |

All exceptions are caught and converted to human-readable error messages. The agent receives these messages as tool results and can decide how to proceed.

**Sources:** [tools/project.py:79-99]()

---

# Page: File Writing Tool

# File Writing Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tools/__init__.py
- tools/writer.py
- utils.py

</details>



## Purpose and Scope

This document provides technical documentation for the file writing tool implementation in the Kimi Writing Agent. The file writing tool (`write_file_impl`) is responsible for creating and modifying markdown files within the active project folder. It supports three distinct write modes: create, append, and overwrite.

For information about creating and managing project folders, see [Project Management Tool](#5.1). For information about how this tool is invoked by the agent, see [Tool Execution Pipeline](#4.4).

**Sources:** [tools/writer.py:1-62]()

---

## Overview and Dependencies

The file writing tool is implemented as a single function `write_file_impl` in [tools/writer.py](). It depends on the project management tool to determine the active project folder where files should be written.

### Key Dependencies

| Dependency | Source | Purpose |
|------------|--------|---------|
| `get_active_project_folder()` | [tools/project.py]() | Retrieves the current active project folder path |
| `os` module | Python standard library | File system operations (path joining, existence checks) |
| `Literal` type | `typing` module | Type hint for the mode parameter |

**Sources:** [tools/writer.py:1-8]()

---

## Function Signature and Parameters

```python
def write_file_impl(filename: str, content: str, mode: Literal["create", "append", "overwrite"]) -> str
```

### Parameters

| Parameter | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `filename` | `str` | Name of the file to write | Automatically appended with `.md` if not present |
| `content` | `str` | Content to write to the file | No length restrictions, can be very large |
| `mode` | `Literal["create", "append", "overwrite"]` | Write operation mode | Must be one of three exact values |

### Return Value

Returns a `str` containing either:
- Success message with character count on successful operation
- Error message describing the failure condition

**Sources:** [tools/writer.py:10-21]()

---

## Write Modes

The file writing tool supports three distinct modes of operation, each with different behavior regarding file existence and content handling.

### Mode Comparison Table

| Mode | File Must Exist? | Behavior | Use Case |
|------|------------------|----------|----------|
| `create` | No (fails if exists) | Creates new file with content | Initial file creation for new chapters/stories |
| `append` | No (creates if missing) | Adds content to end of file | Adding sections to existing files |
| `overwrite` | No (creates if missing) | Replaces entire file content | Revising or regenerating complete files |

### Mode Implementation Details

**Create Mode** [tools/writer.py:35-42]()
- Checks if file exists using `os.path.exists()`
- Returns error if file already exists
- Opens file with `'w'` mode to write content
- Returns success message with character count

**Append Mode** [tools/writer.py:44-48]()
- Opens file with `'a'` mode (creates if doesn't exist)
- Writes content to end of file without modification
- Returns success message with appended character count
- No newline automatically added between appends

**Overwrite Mode** [tools/writer.py:50-54]()
- Opens file with `'w'` mode (creates if doesn't exist)
- Replaces entire file content with new content
- Returns success message with character count
- Previous content is completely discarded

**Sources:** [tools/writer.py:35-54]()

---

## Implementation Flow

### File Writing Execution Flow

```mermaid
flowchart TD
    Start["write_file_impl()<br/>called"]
    CheckProject["get_active_project_folder()"]
    HasProject{"Active project<br/>exists?"}
    ErrorNoProject["Return error:<br/>'No active project folder'"]
    
    AddExt{"filename<br/>ends with .md?"}
    AppendExt["filename += '.md'"]
    
    BuildPath["file_path = os.path.join()<br/>project_folder + filename"]
    
    CheckMode{"mode value?"}
    
    ModeCreate["Mode: create"]
    ModeAppend["Mode: append"]
    ModeOverwrite["Mode: overwrite"]
    
    FileExists{"os.path.exists()<br/>file_path?"}
    ErrorExists["Return error:<br/>'File already exists'"]
    
    WriteCreate["open(file_path, 'w')<br/>f.write(content)"]
    WriteAppend["open(file_path, 'a')<br/>f.write(content)"]
    WriteOverwrite["open(file_path, 'w')<br/>f.write(content)"]
    
    SuccessCreate["Return success:<br/>Created with N chars"]
    SuccessAppend["Return success:<br/>Appended N chars"]
    SuccessOverwrite["Return success:<br/>Overwrote with N chars"]
    
    ErrorException["Return error:<br/>Exception details"]
    
    Start --> CheckProject
    CheckProject --> HasProject
    HasProject -->|No| ErrorNoProject
    HasProject -->|Yes| AddExt
    
    AddExt -->|No| AppendExt
    AddExt -->|Yes| BuildPath
    AppendExt --> BuildPath
    
    BuildPath --> CheckMode
    
    CheckMode -->|"create"| ModeCreate
    CheckMode -->|"append"| ModeAppend
    CheckMode -->|"overwrite"| ModeOverwrite
    
    ModeCreate --> FileExists
    FileExists -->|Yes| ErrorExists
    FileExists -->|No| WriteCreate
    
    ModeAppend --> WriteAppend
    ModeOverwrite --> WriteOverwrite
    
    WriteCreate --> SuccessCreate
    WriteAppend --> SuccessAppend
    WriteOverwrite --> SuccessOverwrite
    
    WriteCreate -.->|Exception| ErrorException
    WriteAppend -.->|Exception| ErrorException
    WriteOverwrite -.->|Exception| ErrorException
```

**Sources:** [tools/writer.py:10-61]()

---

## Validation and Error Handling

### Pre-Execution Validation

The function performs several validation checks before attempting file operations:

1. **Active Project Check** [tools/writer.py:22-25]()
   - Calls `get_active_project_folder()` to retrieve active project
   - Returns error if no project has been created
   - Error message: `"Error: No active project folder. Please create a project first using create_project."`

2. **File Extension Validation** [tools/writer.py:27-29]()
   - Automatically appends `.md` if filename doesn't end with it
   - Ensures all files are markdown format
   - No error returned; silently corrects the filename

3. **Mode-Specific Validation** [tools/writer.py:35-38]()
   - Create mode checks `os.path.exists()` before writing
   - Returns error if file exists in create mode
   - Error message: `"Error: File '{filename}' already exists. Use 'append' or 'overwrite' mode to modify it."`

### Exception Handling

All file operations are wrapped in a try-except block [tools/writer.py:34-60]():

```python
try:
    # File operation logic
except Exception as e:
    return f"Error writing file '{filename}': {str(e)}"
```

Possible exceptions include:
- `IOError`: Disk full, permission denied, path too long
- `OSError`: File system errors, invalid characters in path
- `UnicodeEncodeError`: Content contains invalid UTF-8 sequences (unlikely due to encoding specification)

**Sources:** [tools/writer.py:22-60]()

---

## File Handling Details

### Path Construction

The function constructs the full file path using [tools/writer.py:32]():

```python
file_path = os.path.join(project_folder, filename)
```

This ensures:
- Platform-independent path separators (/ vs \)
- Proper path concatenation
- Files are always written directly in project folder (no subdirectories)

### File Encoding

All files are written with UTF-8 encoding [tools/writer.py:40,46,52]():

```python
open(file_path, mode, encoding='utf-8')
```

This ensures:
- Support for international characters
- Consistency across all generated files
- Compatibility with markdown renderers

**Sources:** [tools/writer.py:32,40,46,52]()

---

## Tool Definition and Registration

### JSON Schema Definition

The file writing tool is defined in the tool schema returned by `get_tool_definitions()` [utils.py:97-122]():

```json
{
  "type": "function",
  "function": {
    "name": "write_file",
    "description": "Writes content to a markdown file in the active project folder. Supports three modes: 'create' (creates new file, fails if exists), 'append' (adds content to end of existing file), 'overwrite' (replaces entire file content).",
    "parameters": {
      "type": "object",
      "properties": {
        "filename": {
          "type": "string",
          "description": "The name of the markdown file to write (should end in .md)"
        },
        "content": {
          "type": "string",
          "description": "The content to write to the file"
        },
        "mode": {
          "type": "string",
          "enum": ["create", "append", "overwrite"],
          "description": "The write mode: 'create' for new files, 'append' to add to existing, 'overwrite' to replace"
        }
      },
      "required": ["filename", "content", "mode"]
    }
  }
}
```

This schema is sent to the LLM to inform it about the tool's capabilities and parameter structure.

**Sources:** [utils.py:97-122]()

### Tool Name Mapping

The implementation function is registered in the tool map [utils.py:138-151]():

```python
def get_tool_map() -> Dict[str, Callable]:
    from tools import write_file_impl
    
    return {
        "write_file": write_file_impl,
        # ... other tools
    }
```

The mapping connects:
- Tool name `"write_file"` (used by LLM in tool calls)
- Implementation function `write_file_impl` (actual Python function)

**Sources:** [utils.py:138-151]()

### Module Export

The function is exported from the tools package [tools/__init__.py:6,11]():

```python
from .writer import write_file_impl

__all__ = [
    'write_file_impl',
    # ... other tools
]
```

**Sources:** [tools/__init__.py:1-15]()

---

## Integration Architecture

### Component Relationship Diagram

```mermaid
graph TB
    subgraph "Agent Core"
        Agent["Agent<br/>kimi-k2-thinking model"]
        ToolCall["Tool Call Object<br/>{name: 'write_file',<br/>arguments: {...}}"]
    end
    
    subgraph "Tool Schema Layer"
        Schema["get_tool_definitions()<br/>utils.py:72-135"]
        ToolMap["get_tool_map()<br/>utils.py:138-151"]
    end
    
    subgraph "Tool Implementation"
        WriterImpl["write_file_impl()<br/>tools/writer.py:10"]
        GetProject["get_active_project_folder()<br/>tools/project.py"]
        GlobalState["_active_project_folder<br/>Global variable"]
    end
    
    subgraph "File System"
        OutputDir["output/"]
        ProjectDir["project_name/"]
        MdFile["chapter_01.md<br/>story_02.md<br/>etc."]
    end
    
    Agent -->|"uses schema"| Schema
    Agent -->|"generates"| ToolCall
    
    ToolCall -->|"dispatched via"| ToolMap
    ToolMap -->|"calls"| WriterImpl
    
    WriterImpl -->|"queries"| GetProject
    GetProject -->|"reads"| GlobalState
    
    WriterImpl -->|"writes to"| MdFile
    
    OutputDir --> ProjectDir
    ProjectDir --> MdFile
    
    GlobalState -.->|"points to"| ProjectDir
```

**Sources:** [tools/writer.py:10-61](), [tools/project.py](), [utils.py:72-151]()

---

## Usage Patterns

### Typical Agent Workflow

The agent typically uses the file writing tool in this sequence:

1. **Initial File Creation**
   ```json
   {
     "name": "write_file",
     "arguments": {
       "filename": "chapter_01.md",
       "content": "# Chapter 1\n\nThe story begins...",
       "mode": "create"
     }
   }
   ```

2. **Appending Additional Content** (less common)
   ```json
   {
     "name": "write_file",
     "arguments": {
       "filename": "chapter_01.md",
       "content": "\n\n## Section 2\n\nContinuing...",
       "mode": "append"
     }
   }
   ```

3. **Overwriting for Revisions** (rare)
   ```json
   {
     "name": "write_file",
     "arguments": {
       "filename": "chapter_01.md",
       "content": "# Chapter 1 (Revised)\n\nNew version...",
       "mode": "overwrite"
     }
   }
   ```

### System Prompt Guidance

The system prompt [utils.py:161-192]() provides specific guidance about file writing:

- **"Write SUBSTANTIAL, COMPLETE content"** - Files should contain full content, not stubs
- **"Use 'create' mode with full content"** - Prefer complete files over multiple appends
- **"Short stories should be 3,000-10,000 words"** - Large content sizes are expected
- **"If a story needs 8,000 words to be good, write all 8,000 words in one file"** - Single-file completion

**Sources:** [utils.py:168-176]()

---

## File Writing Tool State Machine

### Mode Selection Decision Tree

```mermaid
graph TD
    Start["Agent decides to<br/>write file"]
    
    FileExists{"Does file<br/>already exist?"}
    IntentNew{"Creating<br/>new content?"}
    IntentAdd{"Adding to<br/>existing?"}
    
    UseCreate["Use mode:<br/>'create'"]
    UseAppend["Use mode:<br/>'append'"]
    UseOverwrite["Use mode:<br/>'overwrite'"]
    
    ResultCreate["New file created<br/>with full content"]
    ResultAppend["Content added<br/>to end of file"]
    ResultOverwrite["File replaced<br/>with new content"]
    ResultError["Error returned<br/>to agent"]
    
    Start --> FileExists
    
    FileExists -->|No| IntentNew
    IntentNew -->|Yes| UseCreate
    
    FileExists -->|Yes| IntentAdd
    IntentAdd -->|Yes| UseAppend
    IntentAdd -->|No| UseOverwrite
    
    UseCreate -->|File doesn't exist| ResultCreate
    UseCreate -->|File exists| ResultError
    
    UseAppend --> ResultAppend
    UseOverwrite --> ResultOverwrite
```

**Sources:** [tools/writer.py:35-54](), [utils.py:97-122]()

---

## Character Count Reporting

All success messages include the character count of content written [tools/writer.py:42,48,54]():

| Mode | Success Message Format |
|------|------------------------|
| Create | `"Successfully created file '{filename}' with {len(content)} characters."` |
| Append | `"Successfully appended {len(content)} characters to '{filename}'."` |
| Overwrite | `"Successfully overwrote '{filename}' with {len(content)} characters."` |

This provides the agent with feedback about:
- Operation success confirmation
- Content size for tracking purposes
- Useful for monitoring token usage vs. output size

**Sources:** [tools/writer.py:42,48,54]()

---

## Common Error Scenarios

### Error: No Active Project Folder

**Trigger:** Calling `write_file_impl` before calling `create_project_impl`

**Error Message:** `"Error: No active project folder. Please create a project first using create_project."`

**Resolution:** Agent must call `create_project` tool first

**Source:** [tools/writer.py:24-25]()

---

### Error: File Already Exists

**Trigger:** Using `mode="create"` on an existing file

**Error Message:** `"Error: File '{filename}' already exists. Use 'append' or 'overwrite' mode to modify it."`

**Resolution:** Agent should use `append` or `overwrite` mode instead

**Source:** [tools/writer.py:37-38]()

---

### Error: Invalid Mode

**Trigger:** Passing a mode value other than "create", "append", or "overwrite"

**Error Message:** `"Error: Invalid mode '{mode}'. Use 'create', 'append', or 'overwrite'."`

**Resolution:** Agent must use one of the three valid mode values

**Note:** This should rarely occur as the LLM is constrained by the JSON schema enum [utils.py:115]()

**Source:** [tools/writer.py:56-57]()

---

### Error: File System Exception

**Trigger:** Various OS-level errors (permissions, disk space, etc.)

**Error Message:** `"Error writing file '{filename}': {exception details}"`

**Examples:**
- Permission denied
- Disk full
- Path too long
- Invalid characters in filename

**Source:** [tools/writer.py:59-60]()

---

# Page: Context Compression Tool

# Context Compression Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tools/__init__.py
- tools/compression.py
- utils.py

</details>



This document provides technical documentation for the context compression tool implementation in `tools/compression.py`. This tool manages the conversation history to prevent exceeding the 200K token limit by summarizing older messages and replacing them with a condensed summary.

For information about how this tool is automatically triggered by the system, see [Context Management and Token Limits](#3.3). For the tool's definition and registration, see [Tool Definitions and Schemas](#6.2).

**Sources:** [tools/compression.py]()

---

## Purpose and Scope

The `compress_context_impl` function performs automatic context compression when the conversation history approaches token limits. It:

1. Segments the message history into system, compressible, and recent messages
2. Sends compressible messages to the LLM for summarization
3. Saves the summary to a timestamped markdown file
4. Returns a new message list with the summary replacing the original messages

This is an **INTERNAL TOOL** that is automatically triggered by the system at 180K tokens (90% of the 200K limit) and should not be manually invoked by the agent.

**Sources:** [tools/compression.py:12-39](), [utils.py:123-134]()

---

## Function Signature

```python
def compress_context_impl(
    messages: List[Any],
    client,
    model: str,
    keep_recent: int = 10
) -> Dict[str, Any]
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `messages` | `List[Any]` | Required | Full message history including system message, assistant messages, tool messages, and user messages |
| `client` | OpenAI client | Required | Configured OpenAI client instance for making API calls |
| `model` | `str` | Required | Model name to use for summarization (typically `kimi-k2-thinking`) |
| `keep_recent` | `int` | `10` | Number of recent messages to preserve uncompressed |

**Sources:** [tools/compression.py:12-17]()

### Return Value

The function returns a dictionary with the following structure:

| Key | Type | Description |
|-----|------|-------------|
| `compressed_messages` | `List[Dict]` | New message list with compression applied |
| `summary_file` | `str` or `None` | Path to the saved summary file, or error message |
| `tokens_saved` | `int` | Estimated number of tokens saved |
| `messages_compressed` | `int` | Number of messages that were compressed |
| `messages_retained` | `int` | Number of recent messages kept |
| `message` | `str` | Human-readable status message |

**Sources:** [tools/compression.py:33-46](), [tools/compression.py:166-173]()

---

## Compression Algorithm Overview

The compression process follows a multi-stage pipeline that transforms the message history:

```mermaid
flowchart TD
    INPUT["messages: List[Any]<br/>(Full conversation history)"]
    
    CHECK{"len(messages) ><br/>keep_recent + 1?"}
    
    SEGMENT["Message Segmentation<br/>tools/compression.py:48-56"]
    
    SYS["system_message<br/>(role: system)"]
    COMPRESS["messages_to_compress<br/>(messages[1:-keep_recent])"]
    RECENT["recent_messages<br/>(messages[-keep_recent:])"]
    
    BUILD["Build Conversation Text<br/>tools/compression.py:69-101"]
    
    PROMPT["summary_prompt +<br/>conversation_text"]
    
    API["client.chat.completions.create()<br/>tools/compression.py:104-112"]
    
    SUMMARY["summary: str<br/>(LLM-generated summary)"]
    
    SAVE["Save to File<br/>.context_summary_TIMESTAMP.md<br/>tools/compression.py:124-143"]
    
    REBUILD["Rebuild Message List<br/>tools/compression.py:145-159"]
    
    NEW["compressed_messages<br/>[system, summary_user, recent...]"]
    
    RETURN["Return Dict<br/>{compressed_messages, summary_file,<br/>tokens_saved, message}"]
    
    INPUT --> CHECK
    CHECK -->|"Not enough<br/>messages"| RETURN
    CHECK -->|"Enough<br/>messages"| SEGMENT
    
    SEGMENT --> SYS
    SEGMENT --> COMPRESS
    SEGMENT --> RECENT
    
    COMPRESS --> BUILD
    BUILD --> PROMPT
    PROMPT --> API
    API --> SUMMARY
    
    SUMMARY --> SAVE
    SUMMARY --> REBUILD
    
    REBUILD --> NEW
    SYS -.->|"Preserved"| NEW
    RECENT -.->|"Preserved"| NEW
    
    NEW --> RETURN
```

**Diagram: Context Compression Pipeline**

This diagram shows how the `compress_context_impl` function processes the message history through segmentation, summarization, file saving, and message list reconstruction.

**Sources:** [tools/compression.py:40-173]()

---

## Message Segmentation Logic

The function first segments the message history into three distinct groups:

### Early Exit Condition

If the total number of messages is insufficient for compression (`len(messages) <= keep_recent + 1`), the function returns early with no changes:

```python
if len(messages) <= keep_recent + 1:  # +1 for system message
    return {
        "compressed_messages": messages,
        "summary_file": None,
        "tokens_saved": 0,
        "message": "Not enough messages to compress."
    }
```

**Sources:** [tools/compression.py:40-46]()

### Three-Way Segmentation

When sufficient messages exist, they are divided into:

1. **System Message** (`messages[0]`): Preserved at the beginning if it has `role == "system"`
2. **Messages to Compress** (`messages[1:-keep_recent]`): Middle portion sent for summarization
3. **Recent Messages** (`messages[-keep_recent:]`): Final `keep_recent` messages preserved verbatim

```mermaid
graph TB
    subgraph "Original Message List"
        M0["messages[0]<br/>system message"]
        M1["messages[1]"]
        M2["messages[2]"]
        MDOTS["..."]
        MN_K["messages[n-keep_recent]"]
        MN["messages[n-1]"]
    end
    
    subgraph "Segmentation Result"
        direction TB
        
        subgraph "system_message"
            S0["System prompt<br/>(Preserved)"]
        end
        
        subgraph "messages_to_compress"
            C1["Old messages<br/>to be summarized"]
        end
        
        subgraph "recent_messages"
            R1["Recent messages<br/>(Preserved verbatim)"]
        end
    end
    
    M0 --> S0
    M1 --> C1
    M2 --> C1
    MDOTS --> C1
    MN_K --> R1
    MN --> R1
```

**Diagram: Message Segmentation Strategy**

**Sources:** [tools/compression.py:48-56]()

---

## Conversation Text Building

The function extracts text from messages to compress, handling different message types with specialized extraction logic:

### Message Type Handling

| Message Role | Extraction Logic | Code Reference |
|--------------|------------------|----------------|
| `assistant` | Extracts `reasoning_content` (truncated to 500 chars), `tool_calls`, and `content` | [tools/compression.py:76-93]() |
| `tool` | Extracts tool name and content (truncated to 200 chars) | [tools/compression.py:95-97]() |
| `user` | Extracts full content | [tools/compression.py:99-100]() |

### Conversation Text Format

The built conversation text follows this structure:

```
[Assistant Reasoning]: {first 500 chars of reasoning}...
[Assistant Tool Calls]: tool_name(arguments), tool_name(arguments)
[Assistant]: {assistant content}
[Tool Result - tool_name]: {first 200 chars of result}...
[User]: {user content}
```

**Sources:** [tools/compression.py:69-101]()

---

## Summarization Process

### Summarization Prompt

The function constructs a detailed prompt that instructs the LLM on what to extract:

```
Please provide a comprehensive summary of the conversation history below. Include:
1. The main task or goal discussed
2. Key decisions made
3. Files created and their purposes
4. Progress made so far
5. Any important context for continuing the work

Conversation history to summarize:
{conversation_text}
```

**Sources:** [tools/compression.py:58-67]()

### API Call Configuration

The summarization uses these parameters:

```python
summary_response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": "You are a helpful assistant that creates comprehensive summaries of conversations."},
        {"role": "user", "content": summary_prompt + conversation_text}
    ],
    temperature=0.7,
    max_tokens=4096
)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | Passed through | Uses same model as main agent (typically `kimi-k2-thinking`) |
| `temperature` | `0.7` | Moderate creativity for natural summary language |
| `max_tokens` | `4096` | Sufficient for detailed summaries |

**Sources:** [tools/compression.py:104-112]()

### Error Handling

If the API call fails, the function returns the original messages unchanged:

```python
except Exception as e:
    return {
        "compressed_messages": messages,
        "summary_file": None,
        "tokens_saved": 0,
        "message": f"Error during compression: {str(e)}"
    }
```

**Sources:** [tools/compression.py:116-122]()

---

## Output File Format

### File Naming and Location

The summary is saved to a timestamped file in the active project folder:

- **Filename pattern**: `.context_summary_YYYYMMDD_HHMMSS.md`
- **Location**: Active project folder (from `get_active_project_folder()`)
- **Fallback**: Current directory if no active project

The leading dot (`.`) marks it as a hidden file, preventing clutter in the project directory.

**Sources:** [tools/compression.py:124-132]()

### File Content Structure

The saved markdown file contains:

```markdown
# Context Summary

**Generated:** YYYY-MM-DD HH:MM:SS

**Messages Compressed:** {count}

**Messages Retained:** {keep_recent}

---

{LLM-generated summary content}
```

**Sources:** [tools/compression.py:134-141]()

### File Writing Error Handling

If file writing fails, the error is captured in the return value:

```python
try:
    with open(summary_file, 'w', encoding='utf-8') as f:
        # Write content...
except Exception as e:
    summary_file = f"Error saving summary: {str(e)}"
```

**Sources:** [tools/compression.py:134-143]()

---

## Message List Reconstruction

After summarization, a new message list is built:

```mermaid
flowchart LR
    subgraph "Input Components"
        SYS["system_message<br/>(Original)"]
        SUM["summary: str<br/>(From LLM)"]
        REC["recent_messages<br/>(Original)"]
    end
    
    subgraph "Reconstruction Process"
        BUILD["compressed_messages = []"]
        ADD_SYS["Append system_message<br/>(if exists)"]
        ADD_SUM["Append summary as user message<br/>with special markers"]
        ADD_REC["Extend with recent_messages"]
    end
    
    subgraph "Output"
        NEW["compressed_messages<br/>[system, summary_user, recent...]"]
    end
    
    SYS --> ADD_SYS
    SUM --> ADD_SUM
    REC --> ADD_REC
    
    BUILD --> ADD_SYS
    ADD_SYS --> ADD_SUM
    ADD_SUM --> ADD_REC
    ADD_REC --> NEW
```

**Diagram: Message List Reconstruction**

### Summary Message Format

The summary is inserted as a user message with special markers:

```python
{
    "role": "user",
    "content": f"[CONTEXT SUMMARY - Previous conversation compressed]\n\n{summary}\n\n[END CONTEXT SUMMARY - Continuing from here...]"
}
```

These markers help the agent understand that this is compressed history, not a new user request.

**Sources:** [tools/compression.py:145-159]()

---

## Token Savings Estimation

The function estimates tokens saved using a simple heuristic:

```python
original_length = sum(len(str(m)) for m in messages_to_compress)
compressed_length = len(summary)
estimated_tokens_saved = (original_length - compressed_length) // 4
```

**Estimation Method**: Character count difference divided by 4 (rough tokens-per-character ratio)

**Note**: This is an approximation. Actual token savings depend on tokenizer specifics, but the estimate is sufficient for monitoring purposes.

**Sources:** [tools/compression.py:161-164]()

---

## Integration with Main Loop

The context compression tool is called automatically by the main execution loop when token thresholds are exceeded:

```mermaid
flowchart TD
    LOOP["Main Agentic Loop<br/>kimi-writer.py:177-359"]
    
    ESTIMATE["estimate_token_count()<br/>utils.py:10-69"]
    
    CHECK{"{tokens} >-<br/>180000?"}
    
    COMPRESS["compress_context_impl()<br/>tools/compression.py:12-173"]
    
    REPLACE["messages = result['compressed_messages']<br/>kimi-writer.py:220"]
    
    PRINT["Print compression stats<br/>kimi-writer.py:221-222"]
    
    API["Continue to API call<br/>with compressed messages"]
    
    LOOP --> ESTIMATE
    ESTIMATE --> CHECK
    
    CHECK -->|">= 180K<br/>tokens"| COMPRESS
    CHECK -->|"< 180K<br/>tokens"| API
    
    COMPRESS --> REPLACE
    REPLACE --> PRINT
    PRINT --> API
```

**Diagram: Automatic Compression Trigger in Main Loop**

### Trigger Threshold

- **Token Limit**: 200,000 tokens (model constraint)
- **Trigger Point**: 180,000 tokens (90% of limit)
- **Safety Margin**: 20,000 tokens prevents hitting the limit during the next iteration

**Sources:** Main execution logic inferred from system design

### Special Handling

The `compress_context` tool is never called by the agent via tool_calls. Instead:

1. The main loop monitors token count before each API call
2. When tokens >= 180K, it directly calls `compress_context_impl`
3. The result replaces the message history
4. The loop continues with compressed history

This prevents the agent from having to "know" when to compress, making it fully automatic.

**Sources:** [utils.py:123-134]() (tool definition marked as INTERNAL)

---

## Error Scenarios and Recovery

### Insufficient Messages

**Condition**: `len(messages) <= keep_recent + 1`

**Behavior**: Returns original messages unchanged with informative message

**Impact**: No compression occurs; agent continues normally

**Sources:** [tools/compression.py:40-46]()

### API Call Failure

**Condition**: Exception during `client.chat.completions.create()`

**Behavior**: Returns original messages with error message

**Impact**: Compression skipped; agent may hit token limit in subsequent iterations

**Sources:** [tools/compression.py:116-122]()

### File Write Failure

**Condition**: Exception during summary file writing

**Behavior**: Compression succeeds, but `summary_file` contains error message

**Impact**: Context is compressed and usable, but recovery file is not saved

**Sources:** [tools/compression.py:142-143]()

---

## Usage Example

Although this tool is automatically triggered, understanding its behavior is important for debugging. Here's what happens during compression:

### Input State

```python
messages = [
    {"role": "system", "content": "System prompt..."},
    {"role": "user", "content": "Write a novel..."},
    {"role": "assistant", "content": "I'll create...", "tool_calls": [...]},
    {"role": "tool", "content": "Project created...", "name": "create_project"},
    # ... 40 more messages ...
    {"role": "assistant", "content": "Chapter completed..."},
    {"role": "user", "content": "Continue with next chapter"}
]
```

### Compression Call

```python
result = compress_context_impl(
    messages=messages,
    client=openai_client,
    model="kimi-k2-thinking",
    keep_recent=10
)
```

### Output State

```python
result = {
    "compressed_messages": [
        {"role": "system", "content": "System prompt..."},
        {"role": "user", "content": "[CONTEXT SUMMARY - Previous conversation compressed]\n\nThe user requested a novel... The agent created a project... Wrote chapters 1-5...\n\n[END CONTEXT SUMMARY - Continuing from here...]"},
        # Last 10 messages preserved verbatim
        {"role": "assistant", "content": "Chapter completed..."},
        {"role": "user", "content": "Continue with next chapter"}
    ],
    "summary_file": "output/my_novel/.context_summary_20240115_143022.md",
    "tokens_saved": 45000,
    "messages_compressed": 35,
    "messages_retained": 10,
    "message": "Successfully compressed 35 messages. Summary saved to .context_summary_20240115_143022.md."
}
```

**Sources:** [tools/compression.py:12-173]()

---

## Related Functions

The compression tool integrates with several other system components:

| Function | Location | Purpose |
|----------|----------|---------|
| `get_active_project_folder()` | `tools/project.py` | Determines where to save summary file |
| `estimate_token_count()` | `utils.py:10-69` | Triggers compression when threshold exceeded |
| `get_tool_definitions()` | `utils.py:72-135` | Defines tool schema (marked INTERNAL) |
| `get_tool_map()` | `utils.py:138-151` | Maps tool name to `compress_context_impl` |

**Sources:** [tools/compression.py:9](), [utils.py]()

---

# Page: Utilities and Configuration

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

# Page: System Prompt and Writing Guidelines

# System Prompt and Writing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- utils.py

</details>



## Purpose and Scope

This page documents the system prompt defined in [utils.py:154-193]() that establishes the agent's identity, capabilities, and operational guidelines. The system prompt is the foundational instruction set that shapes all autonomous behavior in the Kimi Writing Agent.

For information about how the system prompt is loaded into message history, see [4.2](#4.2). For details about the tools referenced in the system prompt, see [5](#5).

---

## System Prompt Architecture

The system prompt is returned by the `get_system_prompt()` function and serves as the first message in every conversation history. It defines five key areas that control agent behavior:

```mermaid
graph TB
    SPF["get_system_prompt()<br/>utils.py:154"]
    
    subgraph "System Prompt Components"
        PERSONA["Agent Persona<br/>'You are Kimi...'"]
        CAPS["Tool Capabilities<br/>3 tools described"]
        GUIDE["Writing Guidelines<br/>Length & quality rules"]
        BEST["Best Practices<br/>Operational patterns"]
        FLOW["Workflow Steps<br/>5-step process"]
    end
    
    subgraph "Message History Initialization"
        SYSMSG["System Message<br/>role: 'system'"]
        HISTORY["messages: List[Dict]<br/>kimi-writer.py:177"]
    end
    
    subgraph "Agent Behavior Effects"
        CREATE["create_project calls<br/>Always first action"]
        WRITE["write_file calls<br/>Complete content"]
        LENGTH["Content Length<br/>3K-10K words/story"]
        STRUCT["File Organization<br/>Descriptive names"]
    end
    
    SPF --> PERSONA
    SPF --> CAPS
    SPF --> GUIDE
    SPF --> BEST
    SPF --> FLOW
    
    PERSONA --> SYSMSG
    CAPS --> SYSMSG
    GUIDE --> SYSMSG
    BEST --> SYSMSG
    FLOW --> SYSMSG
    
    SYSMSG --> HISTORY
    
    HISTORY --> CREATE
    HISTORY --> WRITE
    HISTORY --> LENGTH
    HISTORY --> STRUCT
```

**Diagram: System Prompt Flow from Definition to Behavior**

The system prompt is injected at message history initialization [kimi-writer.py:177]() and influences all subsequent tool calls and content generation decisions made by the LLM.

**Sources:** [utils.py:154-193](), [kimi-writer.py:177]()

---

## Agent Persona and Identity

The system prompt establishes the agent's identity in the opening line:

```
"You are Kimi, an expert creative writing assistant developed by Moonshot AI. 
Your specialty is creating novels, books, and collections of short stories based on user requests."
```

This persona definition serves three purposes:

| Purpose | Implementation | Effect |
|---------|---------------|--------|
| **Model Alignment** | Uses "Kimi" name matching the model identifier `kimi-k2-thinking` | Leverages model-specific training and behavior patterns |
| **Task Specialization** | Declares specialty in "novels, books, and collections of short stories" | Narrows focus to creative long-form writing tasks |
| **Authority Establishment** | Labels agent as "expert creative writing assistant" | Encourages confident, authoritative content generation |

**Sources:** [utils.py:161-162]()

---

## Tool Capabilities Declaration

The system prompt explicitly describes the three available tools to the agent:

```mermaid
graph LR
    subgraph "Natural Language Description"
        DESC1["'You can create project folders<br/>to organize writing projects'"]
        DESC2["'You can write markdown files<br/>with three modes...'"]
        DESC3["'Context compression happens<br/>automatically when needed'"]
    end
    
    subgraph "Actual Tool Definitions"
        TOOL1["create_project<br/>tools/project.py"]
        TOOL2["write_file<br/>tools/writer.py"]
        TOOL3["compress_context<br/>tools/compression.py"]
    end
    
    subgraph "Tool Schema Functions"
        SCHEMA["get_tool_definitions()<br/>utils.py:72-135"]
        MAP["get_tool_map()<br/>utils.py:138-151"]
    end
    
    DESC1 -.->|"describes"| TOOL1
    DESC2 -.->|"describes"| TOOL2
    DESC3 -.->|"describes"| TOOL3
    
    SCHEMA --> TOOL1
    SCHEMA --> TOOL2
    SCHEMA --> TOOL3
    
    MAP --> TOOL1
    MAP --> TOOL2
    MAP --> TOOL3
```

**Diagram: Natural Language Tool Description to Code Entity Mapping**

The system prompt provides simplified, conceptual descriptions of tools, while `get_tool_definitions()` provides precise JSON schemas that the LLM uses for actual tool calls.

### Three Modes of `write_file`

The system prompt explicitly mentions the three modes supported by [tools/writer.py]():

1. **create**: "create new files"
2. **append**: "append to existing files"
3. **overwrite**: "overwrite files"

This natural language description corresponds to the `mode` parameter enumeration in the tool schema [utils.py:113-117]().

### Automatic Context Compression

The system prompt explicitly tells the agent: "Context compression happens automatically when needed - you don't need to worry about it." This discourages the agent from manually calling `compress_context` (which is marked as an INTERNAL TOOL in the schema).

**Sources:** [utils.py:163-166](), [utils.py:72-135](), [tools/writer.py](), [tools/compression.py]()

---

## Critical Writing Guidelines

The system prompt contains a dedicated "CRITICAL WRITING GUIDELINES" section with specific length and quality requirements:

```mermaid
graph TB
    subgraph "Length Requirements"
        SHORT["Short Stories<br/>3,000-10,000 words<br/>(10-30 pages)"]
        CHAP["Chapters<br/>2,000-5,000 words<br/>minimum"]
        FULL["'write as much as<br/>the story needs'"]
    end
    
    subgraph "Quality Requirements"
        COMPLETE["'SUBSTANTIAL, COMPLETE content<br/>don't hold back on length'"]
        NEVER["'NEVER write abbreviated<br/>or skeleton content'"]
        POLISH["'every piece should be<br/>a complete, polished work'"]
    end
    
    subgraph "Anti-Patterns to Avoid"
        NOSUMMARY["'Don't summarize or<br/>skip scenes'"]
        NOSTUB["'not a summary<br/>or outline'"]
        NOCREATE["Use 'create' mode with<br/>full content, not stubs"]
    end
    
    subgraph "Implementation Guidance"
        TOKEN["'You have 64K tokens<br/>per response - use them!'"]
        DETAIL["'Write rich, detailed,<br/>complete stories'"]
        NOLIMIT["'Don't artificially<br/>limit yourself'"]
    end
    
    SHORT --> COMPLETE
    CHAP --> COMPLETE
    FULL --> COMPLETE
    
    COMPLETE --> NEVER
    NEVER --> POLISH
    
    POLISH --> NOSUMMARY
    NOSUMMARY --> NOSTUB
    NOSTUB --> NOCREATE
    
    NOCREATE --> TOKEN
    TOKEN --> DETAIL
    DETAIL --> NOLIMIT
```

**Diagram: Writing Guidelines Flow from Requirements to Implementation**

### Length Requirements Table

| Content Type | Minimum Length | Recommended Range | Reasoning |
|--------------|----------------|-------------------|-----------|
| Short Stories | 3,000 words | 3,000-10,000 words (10-30 pages) | "write as much as the story needs" |
| Chapters | 2,000 words | 2,000-5,000 words | "fully developed and satisfying" |
| Per-Response | No minimum | Up to 64K tokens | "You have 64K tokens per response - use them!" |

The system prompt explicitly tells the agent: "If a story needs 8,000 words to be good, write all 8,000 words in one file."

### Quality Imperatives

The guidelines use emphatic capitalization ("SUBSTANTIAL", "COMPLETE", "NEVER") to establish strong behavioral constraints:

- **SUBSTANTIAL, COMPLETE content** - Emphasizes both length and completeness
- **NEVER write abbreviated or skeleton content** - Prohibits placeholder or outline-style writing
- **every piece should be a complete, polished work** - Sets quality bar for all outputs

### Mode Usage Directive

The system prompt specifically instructs: "Use 'create' mode with full content rather than creating stubs you'll append to later."

This prevents a potential anti-pattern where the agent might:
1. Create empty files with `mode: "create"`
2. Append content later with `mode: "append"`

Instead, the agent is directed to write complete content in a single `write_file` call with `mode: "create"`.

**Sources:** [utils.py:168-177](), [README.md:213]() (mentions 64K max tokens per call)

---

## Best Practices Section

The system prompt defines operational patterns under "Best practices":

```
- Always start by creating a project folder using create_project
- Break large works into multiple files (chapters, stories, etc.)
- Use descriptive filenames (e.g., "chapter_01.md", "story_the_last_star.md")
- For collections, consider creating a table of contents file
- Write each file as a COMPLETE, SUBSTANTIAL piece - not a summary or outline
```

### Sequencing Rule: `create_project` First

The phrase "Always start by creating a project folder" establishes an invariant that `create_project` must be called before any `write_file` operations. This is enforced by the tool implementation in [tools/writer.py](), which checks for an active project folder.

### File Organization Patterns

The system prompt provides example filename patterns:
- `"chapter_01.md"` - Sequential numbering for chapters
- `"story_the_last_star.md"` - Descriptive story names with underscores

### Table of Contents Suggestion

For collections, the system prompt suggests: "consider creating a table of contents file". This is optional guidance, not a requirement.

**Sources:** [utils.py:178-183](), [tools/writer.py]()

---

## Workflow Definition

The system prompt concludes with a 5-step workflow:

```mermaid
stateDiagram-v2
    [*] --> Step1: User request received
    
    Step1: "1. Understand the user's request"
    Step2: "2. Create an appropriately named project folder"
    Step3: "3. Plan the structure of the work"
    Step4: "4. Write COMPLETE, FULL-LENGTH content"
    Step5: "5. Create supporting files like README"
    
    Step1 --> Step2: Reasoning phase
    Step2 --> Step3: create_project call
    Step3 --> Step4: Plan complete
    Step4 --> Step5: Core content written
    Step5 --> [*]: write_file calls with optional extras
    
    note right of Step2
        Must happen before
        any write_file calls
    end note
    
    note right of Step4
        Uses 'create' mode
        with full content
    end note
```

**Diagram: 5-Step Workflow State Machine**

### Step 1: Understanding the Request

No explicit tool calls in this phase. The agent uses its reasoning capabilities (kimi-k2-thinking model) to parse user intent.

### Step 2: Project Folder Creation

Maps directly to calling `create_project` with an appropriate project name. The system prompt says "appropriately named" but does not specify naming conventions beyond the sanitization performed by [tools/project.py:5-11]().

### Step 3: Planning Structure

Another reasoning phase. The agent determines how many files are needed, what to name them, and in what order to write them. No tool calls yet.

### Step 4: Writing Content

The primary work phase involving multiple `write_file` calls. The system prompt emphasizes: "Write COMPLETE, FULL-LENGTH content for each file" - reinforcing the length guidelines from earlier sections.

### Step 5: Supporting Files

Optional step: "Create supporting files like README or table of contents if helpful." The word "if helpful" marks this as discretionary.

**Sources:** [utils.py:185-191]()

---

## System Prompt Integration

The system prompt is integrated into the agent's execution at message history initialization:

```mermaid
sequenceDiagram
    participant Main as "main()<br/>kimi-writer.py"
    participant Utils as "get_system_prompt()<br/>utils.py"
    participant History as "messages: List[Dict]"
    participant API as "client.chat.completions.create()"
    
    Main->>Utils: Call get_system_prompt()
    Utils-->>Main: Return system prompt string
    
    Main->>History: Append {"role": "system", "content": prompt}
    Note over History: System prompt now first message
    
    Main->>History: Append {"role": "user", "content": user_input}
    Note over History: User request second message
    
    Main->>API: Pass messages=history
    Note over API: LLM sees system prompt<br/>before generating response
```

**Diagram: System Prompt Injection Sequence**

### Initialization Code Location

The system prompt is loaded at [kimi-writer.py:177]():

```python
messages = [
    {"role": "system", "content": get_system_prompt()}
]
```

This occurs after environment configuration and API client setup but before the first user message is added.

### Message History Persistence

Once added to `messages`, the system prompt persists throughout the agentic loop unless removed by context compression [tools/compression.py](). The compression tool explicitly preserves the system message [tools/compression.py:65-68]().

### Impact on Tool Calls

The system prompt influences which tools the LLM chooses to call and with what parameters. For example:

- The instruction "Always start by creating a project folder" makes the first tool call almost always `create_project`
- The instruction "Use 'create' mode with full content" affects the `mode` parameter in `write_file` calls
- The prohibition "You should not call this manually" (regarding `compress_context`) prevents manual compression calls

**Sources:** [kimi-writer.py:177](), [utils.py:154-193](), [tools/compression.py:65-68]()

---

## Relationship to Tool Definitions

The system prompt provides a natural language summary of tool capabilities, while `get_tool_definitions()` provides formal JSON schemas:

| Aspect | System Prompt | Tool Definitions |
|--------|--------------|------------------|
| **Format** | Natural language prose | JSON schema objects |
| **Location** | [utils.py:154-193]() | [utils.py:72-135]() |
| **Purpose** | Shape agent behavior and guidelines | Enable actual tool calls with parameters |
| **Audience** | LLM general reasoning | LLM function calling mechanism |
| **Content** | Conceptual descriptions, quality guidelines | Precise parameter types, constraints, descriptions |

Both are loaded by the agent core and passed to the API:
- System prompt → `messages[0]`
- Tool definitions → `tools` parameter in API call [kimi-writer.py:237]()

**Sources:** [utils.py:154-193](), [utils.py:72-135](), [kimi-writer.py:237]()

---

## Token Budget Guidance

The system prompt explicitly mentions token limits:

```
"REMEMBER: You have 64K tokens per response - use them! Write rich, detailed, complete stories. 
Don't artificially limit yourself."
```

This refers to the `max_tokens` parameter set at [kimi-writer.py:240]():

```python
max_tokens=65536,  # 64K tokens per response
```

### Purpose of Token Guidance

Without this guidance, the LLM might conservatively limit output length to avoid hitting token limits. By explicitly stating "use them!", the system prompt encourages the agent to generate longer, more complete content in single responses.

### Relationship to Context Window

The 64K per-response limit is distinct from the 200K context window:
- **Context window** (200K tokens): Total history size [README.md:214]()
- **Per-response limit** (64K tokens): Maximum tokens in a single assistant message

The system prompt focuses on the per-response limit because it directly affects content length in individual files.

**Sources:** [utils.py:192-193](), [kimi-writer.py:240](), [README.md:213-214]()

---

## Summary

The system prompt in [utils.py:154-193]() serves as the foundational behavioral specification for the Kimi Writing Agent. It establishes:

1. **Identity**: Kimi, a Moonshot AI creative writing assistant specializing in long-form content
2. **Capabilities**: Three tools with specific modes and automatic context management
3. **Quality Standards**: 3K-10K word stories, 2K-5K word chapters, complete and polished output
4. **Operational Patterns**: Project-first workflow, descriptive filenames, single-file completeness
5. **Workflow**: 5-step process from understanding to delivery

The system prompt is injected as the first message in conversation history and influences all subsequent agent decisions, from tool selection to content generation length.

**Sources:** [utils.py:154-193](), [kimi-writer.py:177](), [README.md:3-13]()

---

# Page: Tool Definitions and Schemas

# Tool Definitions and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tools/__init__.py
- utils.py

</details>



This page documents the tool definition and mapping system that enables the agent to understand and invoke available tools. The definitions are structured as JSON schemas compatible with OpenAI's function calling format and are consumed by the kimi-k2-thinking model to determine which tools are available and how to call them.

For information about the tool implementations themselves, see [Tools Reference](#5). For information about how the system prompt guides tool usage, see [System Prompt and Writing Guidelines](#6.1).

## Overview

The tool system consists of two primary components located in [utils.py:72-151]():

| Component | Function | Purpose |
|-----------|----------|---------|
| Tool Definitions | `get_tool_definitions()` | Returns JSON schemas describing available tools, their parameters, and constraints |
| Tool Mapping | `get_tool_map()` | Returns dictionary mapping tool names to their implementation functions |

These components work together to bridge the agent's reasoning process (which operates on tool names and schemas) with the actual Python implementations (which execute the tools).

## Tool Definition Architecture

**Diagram: Tool Definition and Mapping Flow**

```mermaid
graph TB
    subgraph "Agent Side (LLM)"
        AGENT["Agent Reasoning<br/>(kimi-k2-thinking)"]
        DECISION["Tool Selection<br/>Decision"]
        CALL["Tool Call Object<br/>{name, arguments}"]
    end
    
    subgraph "Definition Layer (utils.py)"
        GET_DEFS["get_tool_definitions()<br/>[utils.py:72-135]"]
        SCHEMA1["create_project schema<br/>{type, function, parameters}"]
        SCHEMA2["write_file schema<br/>{type, function, parameters}"]
        SCHEMA3["compress_context schema<br/>{type, function, parameters}"]
        
        GET_DEFS --> SCHEMA1
        GET_DEFS --> SCHEMA2
        GET_DEFS --> SCHEMA3
    end
    
    subgraph "Mapping Layer (utils.py)"
        GET_MAP["get_tool_map()<br/>[utils.py:138-151]"]
        MAP["Tool Name → Implementation<br/>Dictionary"]
    end
    
    subgraph "Implementation Layer (tools/)"
        INIT["tools/__init__.py<br/>Module exports"]
        IMPL1["create_project_impl<br/>[tools/project.py]"]
        IMPL2["write_file_impl<br/>[tools/writer.py]"]
        IMPL3["compress_context_impl<br/>[tools/compression.py]"]
        
        INIT --> IMPL1
        INIT --> IMPL2
        INIT --> IMPL3
    end
    
    SCHEMA1 -.->|informs| DECISION
    SCHEMA2 -.->|informs| DECISION
    SCHEMA3 -.->|informs| DECISION
    
    AGENT --> DECISION
    DECISION --> CALL
    
    MAP --> IMPL1
    MAP --> IMPL2
    MAP --> IMPL3
    
    GET_MAP --> MAP
    
    CALL -->|tool name lookup| MAP
```

**Sources:** [utils.py:72-151](), [tools/__init__.py:1-16]()

## Tool Definition Structure

Each tool definition follows the OpenAI function calling format with the following structure:

```json
{
  "type": "function",
  "function": {
    "name": "tool_name",
    "description": "Description of what the tool does",
    "parameters": {
      "type": "object",
      "properties": {
        "param_name": {
          "type": "string|number|boolean",
          "description": "Parameter description"
        }
      },
      "required": ["param1", "param2"]
    }
  }
}
```

The `get_tool_definitions()` function at [utils.py:72-135]() returns a list containing three tool definitions. The agent receives these definitions during initialization and uses them to understand available capabilities.

**Sources:** [utils.py:72-135]()

## Tool Schemas

### create_project Tool Schema

**Diagram: create_project Schema Structure**

```mermaid
graph TB
    subgraph "create_project Definition"
        ROOT["type: 'function'"]
        FUNC["function: {}"]
        NAME["name: 'create_project'"]
        DESC["description:<br/>'Creates a new project folder...'"]
        PARAMS["parameters: {}"]
        PROPS["properties: {}"]
        PROJ_NAME["project_name:<br/>{type: 'string',<br/>description: '...'}"]
        REQ["required: ['project_name']"]
    end
    
    ROOT --> FUNC
    FUNC --> NAME
    FUNC --> DESC
    FUNC --> PARAMS
    PARAMS --> PROPS
    PARAMS --> REQ
    PROPS --> PROJ_NAME
```

The `create_project` schema defined at [utils.py:80-96]() specifies:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"create_project"` | Identifier used in tool calls and mapping |
| `description` | Creates new project folder description | Informs agent when to use this tool |
| `parameters.properties.project_name` | `{"type": "string", ...}` | Single required parameter for folder name |
| `parameters.required` | `["project_name"]` | Enforces parameter presence |

Key aspects of the description:
- "Creates a new project folder in the 'output' directory"
- "This should be called first before writing any files"
- "Only one project can be active at a time"

These constraints guide the agent's workflow, ensuring proper sequencing of operations.

**Sources:** [utils.py:80-96]()

### write_file Tool Schema

The `write_file` schema defined at [utils.py:97-122]() is more complex, supporting three operational modes:

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `filename` | `string` | Any `.md` filename | Target file name in active project |
| `content` | `string` | Any text content | Content to write/append/overwrite |
| `mode` | `string` | `"create"`, `"append"`, `"overwrite"` | Write operation type |

The `mode` parameter uses JSON Schema's `enum` constraint at [utils.py:115]() to restrict valid values:

```json
"mode": {
  "type": "string",
  "enum": ["create", "append", "overwrite"],
  "description": "The write mode: 'create' for new files, 'append' to add to existing, 'overwrite' to replace"
}
```

This explicit enumeration prevents the agent from attempting invalid operations and provides clear semantics for each mode.

**Sources:** [utils.py:97-122]()

### compress_context Tool Schema

The `compress_context` schema defined at [utils.py:123-134]() is intentionally minimal:

```json
{
  "type": "function",
  "function": {
    "name": "compress_context",
    "description": "INTERNAL TOOL - This is automatically called by the system when token limit is approached. You should not call this manually. It compresses the conversation history to save tokens.",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": []
    }
  }
}
```

Notable characteristics:
- **No parameters**: Empty `properties` object and `required` array at [utils.py:130-131]()
- **"INTERNAL TOOL" prefix**: Explicitly discourages manual invocation
- **System-triggered**: Description indicates automatic triggering by the main loop

Despite being marked internal, the tool must still be defined because the agent may see it in tool call history after automatic compressions occur. The schema allows the agent to understand what happened without encouraging manual calls.

**Sources:** [utils.py:123-134]()

## Tool Name to Implementation Mapping

The `get_tool_map()` function at [utils.py:138-151]() creates the runtime connection between tool names and executable code:

**Diagram: Tool Mapping Resolution**

```mermaid
graph LR
    subgraph "get_tool_map() Return Value"
        MAP["Dictionary<br/>{'tool_name': callable}"]
    end
    
    subgraph "Tool Names (Keys)"
        KEY1["'create_project'"]
        KEY2["'write_file'"]
        KEY3["'compress_context'"]
    end
    
    subgraph "Import from tools module"
        IMPORT["from tools import<br/>write_file_impl,<br/>create_project_impl,<br/>compress_context_impl<br/>[utils.py:145]"]
    end
    
    subgraph "Implementation Functions (Values)"
        VAL1["create_project_impl<br/>[tools/project.py:7-43]"]
        VAL2["write_file_impl<br/>[tools/writer.py:9-77]"]
        VAL3["compress_context_impl<br/>[tools/compression.py:11-130]"]
    end
    
    IMPORT --> VAL1
    IMPORT --> VAL2
    IMPORT --> VAL3
    
    KEY1 --> MAP
    KEY2 --> MAP
    KEY3 --> MAP
    
    MAP -.->|maps to| VAL1
    MAP -.->|maps to| VAL2
    MAP -.->|maps to| VAL3
```

The function structure at [utils.py:138-151]():

```python
def get_tool_map() -> Dict[str, Callable]:
    """
    Returns a mapping of tool names to their implementation functions.
    
    Returns:
        Dictionary mapping tool name strings to callable functions
    """
    from tools import write_file_impl, create_project_impl, compress_context_impl
    
    return {
        "create_project": create_project_impl,
        "write_file": write_file_impl,
        "compress_context": compress_context_impl
    }
```

Key implementation details:
- **Local import**: Imports at [utils.py:145]() occur inside the function to avoid circular dependencies
- **Name consistency**: Dictionary keys match the `name` field in tool definitions exactly
- **Type hint**: `Dict[str, Callable]` documents the return type for type checkers
- **Direct mapping**: No transformation or wrapping of the implementation functions

This mapping is used by the main execution loop to dispatch tool calls to their implementations.

**Sources:** [utils.py:138-151](), [tools/__init__.py:6-13]()

## Parameter Schema Details

### JSON Schema Type System

The tool definitions use standard JSON Schema types for parameter validation:

| JSON Schema Type | Python Equivalent | Example in Schemas |
|------------------|-------------------|-------------------|
| `"string"` | `str` | `project_name`, `filename`, `content`, `mode` |
| `"object"` | `dict` | Top-level `parameters` container |

All parameters in the current tool set use the `"string"` type, which allows the LLM to provide arbitrary text content without numeric or boolean constraints.

**Sources:** [utils.py:86-120]()

### Required vs Optional Parameters

The `required` array in each schema's `parameters` object specifies mandatory fields:

| Tool | Required Parameters | Optional Parameters |
|------|-------------------|-------------------|
| `create_project` | `["project_name"]` | None |
| `write_file` | `["filename", "content", "mode"]` | None |
| `compress_context` | `[]` | None |

All tools in the current system require explicit parameters (except `compress_context` which takes none). This design ensures the agent cannot invoke tools with incomplete information, preventing runtime errors from missing arguments.

**Sources:** [utils.py:93, 119, 131]()

## Description Field Guidelines

Tool descriptions serve as critical instructions to the LLM. The descriptions in [utils.py:84-127]() follow specific patterns:

### Operational Descriptions

Each tool description begins with what the tool does:
- `create_project`: "Creates a new project folder in the 'output' directory..."
- `write_file`: "Writes content to a markdown file in the active project folder..."
- `compress_context`: "INTERNAL TOOL - This is automatically called by the system..."

### Behavioral Constraints

Descriptions embed behavioral rules:
- `create_project`: "This should be called first" (sequencing)
- `create_project`: "Only one project can be active at a time" (state constraint)
- `write_file`: "Supports three modes: 'create'...'append'...'overwrite'" (mode explanation)
- `compress_context`: "You should not call this manually" (usage restriction)

### Parameter Guidance

Parameter descriptions provide context for value selection:
- `project_name`: "will be sanitized for filesystem compatibility" (transformation notice)
- `filename`: "should end in .md" (format expectation)
- `mode`: "'create' for new files, 'append' to add to existing, 'overwrite' to replace" (mode semantics)

These descriptions directly influence the agent's reasoning process and tool selection logic.

**Sources:** [utils.py:84-127]()

## Integration with Main Loop

The tool definitions and mapping are consumed by the main execution loop at specific points:

**Diagram: Definition and Mapping Usage in Execution Flow**

```mermaid
sequenceDiagram
    participant Main as "main()<br/>[kimi-writer.py]"
    participant Utils as "utils.py"
    participant Client as "OpenAI Client"
    participant Dispatch as "Tool Dispatcher"
    participant Tools as "tools module"
    
    Note over Main: Initialization Phase
    Main->>Utils: get_tool_definitions()
    Utils-->>Main: List[tool_schema_dict]
    
    Note over Main: Agentic Loop Start
    Main->>Client: chat.completions.create(<br/>messages=history,<br/>tools=tool_definitions,<br/>...)
    Client-->>Main: streaming response with tool_calls
    
    Note over Main: Tool Execution Phase
    Main->>Utils: get_tool_map()
    Utils->>Tools: import implementations
    Tools-->>Utils: functions
    Utils-->>Main: Dict[name, callable]
    
    loop For each tool_call
        Main->>Dispatch: tool_map[tool_call.name]
        Dispatch->>Tools: execute_tool(arguments)
        Tools-->>Dispatch: result
        Dispatch-->>Main: tool_result_message
    end
    
    Main->>Main: Append results to history
```

**Usage in main() function:**

1. **Definitions passed to API**: Tool definitions from `get_tool_definitions()` are passed as the `tools` parameter in API calls at [kimi-writer.py:238]()

2. **Mapping used for dispatch**: When the agent makes tool calls, `get_tool_map()` provides the lookup table to find the correct implementation at [kimi-writer.py:321]()

3. **Separation of concerns**: Definitions describe *what* tools do (for the LLM), while mapping describes *how* to execute them (for Python)

**Sources:** [utils.py:72-151](), [kimi-writer.py:238, 321]()

## Tool Definition vs Implementation Separation

The architecture maintains clear separation between tool definitions (schemas) and tool implementations (code):

| Aspect | Tool Definitions | Tool Implementations |
|--------|-----------------|---------------------|
| **Location** | [utils.py:72-135]() | [tools/*.py]() modules |
| **Format** | JSON Schema dictionaries | Python functions |
| **Audience** | LLM (kimi-k2-thinking model) | Python runtime |
| **Purpose** | Enable tool discovery and validation | Execute actual operations |
| **Change frequency** | Low (stable interface) | Higher (implementation details) |
| **Coupling** | Coupled to OpenAI function format | Independent implementations |

This separation allows:
- **Independent evolution**: Implementation details can change without modifying schemas
- **Clear contract**: The JSON schema serves as an API contract between agent and system
- **Testability**: Definitions can be validated separately from implementations
- **Reusability**: Same implementations could be exposed through different schema formats

**Sources:** [utils.py:72-151](), [tools/__init__.py:1-16]()

## Schema Evolution and Compatibility

The current tool definitions are compatible with the OpenAI function calling format used by kimi-k2-thinking. Key compatibility requirements:

1. **Top-level structure**: Must have `"type": "function"` and `"function": {}` wrapper
2. **Function fields**: Must include `name`, `description`, `parameters`
3. **Parameters structure**: Must use JSON Schema format with `type`, `properties`, `required`
4. **Enum constraints**: Supported via `enum` keyword (as in `write_file.mode`)

The definitions at [utils.py:72-135]() follow these requirements precisely, ensuring compatibility with the Moonshot AI API endpoint.

**Sources:** [utils.py:72-135]()

## Example: Complete Tool Definition Flow

To illustrate how a complete tool flows from definition to execution:

```
1. Agent receives tool definitions including write_file schema
   ├─ Sees: name="write_file"
   ├─ Sees: parameters include filename, content, mode
   └─ Sees: mode must be one of ["create", "append", "overwrite"]

2. Agent decides to write a file and constructs tool call:
   {
     "name": "write_file",
     "arguments": {
       "filename": "chapter_01.md",
       "content": "# Chapter One\n\nIt was a dark...",
       "mode": "create"
     }
   }

3. Main loop receives tool call and uses get_tool_map():
   tool_map = {
     "write_file": write_file_impl,
     ...
   }

4. Dispatches to implementation:
   result = tool_map["write_file"](
     filename="chapter_01.md",
     content="# Chapter One\n\nIt was a dark...",
     mode="create"
   )

5. Result message added to history:
   {
     "role": "tool",
     "tool_call_id": "...",
     "name": "write_file",
     "content": "File created successfully: output/project_name/chapter_01.md"
   }
```

This flow demonstrates how definitions guide the agent's reasoning while the mapping enables runtime execution.

**Sources:** [utils.py:72-151](), [kimi-writer.py:295-343]()

---

# Page: Token Estimation

# Token Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- kimi-writer.py
- utils.py

</details>



This page documents the token estimation system used by the Kimi Writing Agent to monitor conversation history size and trigger automatic context compression. Token estimation is critical for maintaining operations within the model's 200K token limit while enabling long-running autonomous tasks.

For information about how token count triggers compression, see [Context Compression Tool](#5.3). For information about token limits and thresholds in the core agent loop, see [Context Management and Token Limits](#3.3).

---

## Purpose and Function

Token estimation provides the agent with awareness of its conversation history size before making API calls. This enables proactive compression when approaching the 200K token limit, preventing API failures and ensuring continuous operation.

The system operates by:
1. Calling the Moonshot API's tokenizer endpoint before each iteration
2. Comparing the estimated count against `COMPRESSION_THRESHOLD` (180K tokens)
3. Triggering automatic context compression when the threshold is exceeded
4. Displaying real-time token usage to the user

**Sources:** [utils.py:10-70](), [kimi-writer.py:236-262]()

---

## System Architecture

### Token Estimation Data Flow

```mermaid
flowchart TB
    subgraph "Agent Loop (kimi-writer.py)"
        ITER["Iteration Start"]
        CALL["estimate_token_count()"]
        CHECK{"tokens >= 180K?"}
        COMPRESS["Trigger compress_context_impl()"]
        API["Call chat.completions.create()"]
    end
    
    subgraph "utils.py::estimate_token_count()"
        SERIALIZE["Message Serialization"]
        CLEAN["Clean Message Fields"]
        BUILD["Build Request Payload"]
    end
    
    subgraph "Moonshot API"
        ENDPOINT["/tokenizers/estimate-token-count"]
        RESPONSE["{'data': {'total_tokens': N}}"]
    end
    
    subgraph "Message History"
        MESSAGES["messages: List[Dict]"]
        SYSTEM["System Prompt"]
        USER["User Messages"]
        ASSISTANT["Assistant Messages"]
        TOOL["Tool Results"]
    end
    
    ITER --> CALL
    MESSAGES --> CALL
    
    CALL --> SERIALIZE
    SERIALIZE --> CLEAN
    CLEAN --> BUILD
    BUILD --> ENDPOINT
    ENDPOINT --> RESPONSE
    RESPONSE --> CHECK
    
    CHECK -->|"Yes"| COMPRESS
    CHECK -->|"No"| API
    COMPRESS --> MESSAGES
    COMPRESS --> API
    
    MESSAGES --> SYSTEM
    MESSAGES --> USER
    MESSAGES --> ASSISTANT
    MESSAGES --> TOOL
```

**Sources:** [kimi-writer.py:236-262](), [utils.py:10-70]()

---

## The `estimate_token_count()` Function

The `estimate_token_count()` function in [utils.py:10-70]() is the core implementation responsible for calculating token usage.

### Function Signature

```python
def estimate_token_count(base_url: str, api_key: str, model: str, messages: List[Dict]) -> int
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `base_url` | `str` | API base URL (e.g., `"https://api.moonshot.ai/v1"`) |
| `api_key` | `str` | Moonshot API key for authentication |
| `model` | `str` | Model name (`"kimi-k2-thinking"`) |
| `messages` | `List[Dict]` | Conversation history to estimate |

### Return Value

Returns an `int` representing the total token count for the provided message history.

**Sources:** [utils.py:10-24]()

---

## Message Serialization Process

Before sending messages to the tokenizer endpoint, the function must convert them to a serializable format. This handles both OpenAI SDK message objects and plain dictionaries.

### Serialization Logic Flow

```mermaid
flowchart TD
    START["Input: messages list"]
    LOOP["For each message in messages"]
    CHECK_TYPE{"Type of message?"}
    
    SDK["Has model_dump()?"]
    DICT["Is dict?"]
    OTHER["Other type"]
    
    SDK_DUMP["msg.model_dump()"]
    COPY["msg.copy()"]
    STRINGIFY["{'role': 'assistant', 'content': str(msg)}"]
    
    CLEAN["Extract Clean Fields"]
    
    subgraph "Clean Fields Extracted"
        ROLE["'role'"]
        CONTENT["'content' (if present)"]
        NAME["'name' (if present)"]
        TOOLCALLS["'tool_calls' (if present)"]
        TOOLCALLID["'tool_call_id' (if present)"]
    end
    
    APPEND["Append to serializable_messages"]
    MORE{"More messages?"}
    RETURN["Return serializable_messages"]
    
    START --> LOOP
    LOOP --> CHECK_TYPE
    
    CHECK_TYPE -->|"SDK object"| SDK
    CHECK_TYPE -->|"dict"| DICT
    CHECK_TYPE -->|"other"| OTHER
    
    SDK --> SDK_DUMP
    DICT --> COPY
    OTHER --> STRINGIFY
    
    SDK_DUMP --> CLEAN
    COPY --> CLEAN
    STRINGIFY --> CLEAN
    
    CLEAN --> ROLE
    CLEAN --> CONTENT
    CLEAN --> NAME
    CLEAN --> TOOLCALLS
    CLEAN --> TOOLCALLID
    
    ROLE --> APPEND
    CONTENT --> APPEND
    NAME --> APPEND
    TOOLCALLS --> APPEND
    TOOLCALLID --> APPEND
    
    APPEND --> MORE
    MORE -->|"Yes"| LOOP
    MORE -->|"No"| RETURN
```

### Field Extraction Rules

The serialization process at [utils.py:25-49]() extracts only these fields from each message:

| Field | Condition | Description |
|-------|-----------|-------------|
| `role` | Always included | Message role (system/user/assistant/tool) |
| `content` | If present and truthy | Message text content |
| `name` | If present | Tool name for tool messages |
| `tool_calls` | If present and truthy | Array of tool call objects |
| `tool_call_id` | If present | ID linking tool result to call |

All other fields (e.g., `reasoning_content`, timestamps, metadata) are stripped to ensure compatibility with the tokenizer endpoint.

**Sources:** [utils.py:25-49]()

---

## API Endpoint Integration

### HTTP Request Structure

The function uses `httpx.Client` to make a synchronous POST request to the Moonshot tokenizer endpoint:

```mermaid
sequenceDiagram
    participant Fn as estimate_token_count()
    participant HTTP as httpx.Client
    participant API as Moonshot API
    
    Note over Fn: Serialize messages
    
    Fn->>HTTP: Create client with base_url
    Note over HTTP: timeout=30.0s
    Note over HTTP: Authorization: Bearer {api_key}
    
    Fn->>HTTP: POST /tokenizers/estimate-token-count
    Note over Fn,HTTP: {"model": "kimi-k2-thinking",<br/>"messages": [...]}
    
    HTTP->>API: POST request
    API->>HTTP: 200 OK
    Note over API,HTTP: {"data": {"total_tokens": 12345}}
    
    HTTP->>Fn: response.json()
    Fn->>Fn: Extract data.total_tokens
    Fn-->>Fn: Return token count
```

### Request Payload

```json
{
  "model": "kimi-k2-thinking",
  "messages": [
    {
      "role": "system",
      "content": "You are Kimi..."
    },
    {
      "role": "user",
      "content": "Create a novel..."
    }
  ]
}
```

### Response Format

```json
{
  "data": {
    "total_tokens": 12345
  }
}
```

The function extracts the count using: `data.get("data", {}).get("total_tokens", 0)` at [utils.py:69](), returning `0` if the response structure is unexpected.

**Sources:** [utils.py:51-69]()

---

## Integration with Agent Loop

The agent loop calls `estimate_token_count()` at the beginning of each iteration, before making the chat completion API call.

### Usage in Main Loop

At [kimi-writer.py:236-262](), the token estimation is wrapped in a try-except block:

```python
try:
    token_count = estimate_token_count(base_url, api_key, MODEL_NAME, messages)
    print(f"📊 Current tokens: {token_count:,}/{TOKEN_LIMIT:,} ({token_count/TOKEN_LIMIT*100:.1f}%)")
    
    # Trigger compression if approaching limit
    if token_count >= COMPRESSION_THRESHOLD:
        print(f"\n⚠️  Approaching token limit! Compressing context...")
        compression_result = compress_context_impl(...)
        # ... compression handling
        
except Exception as e:
    print(f"⚠️  Warning: Could not estimate token count: {e}")
    token_count = 0
```

### Error Handling

If token estimation fails (network error, API unavailable, etc.), the system:
1. Prints a warning message
2. Sets `token_count = 0` to allow the iteration to continue
3. Does not trigger compression (may rely on subsequent iterations)

This ensures the agent can continue operating even if the tokenizer endpoint is temporarily unavailable.

**Sources:** [kimi-writer.py:236-262]()

---

## Token Thresholds and Constants

The system uses predefined constants to manage token usage:

| Constant | Value | Location | Purpose |
|----------|-------|----------|---------|
| `TOKEN_LIMIT` | `200000` | [kimi-writer.py:31]() | Maximum tokens supported by model |
| `COMPRESSION_THRESHOLD` | `180000` | [kimi-writer.py:32]() | Trigger compression at 90% capacity |
| `max_tokens` | `65536` | [kimi-writer.py:286]() | Maximum tokens per API response |

### Threshold Logic

```mermaid
flowchart LR
    ESTIMATE["Token Count Estimation"]
    CHECK{"token_count >= 180K?"}
    SAFE["Safe - Continue"]
    COMPRESS["Auto-Compress Context"]
    UPDATE["Update messages list"]
    
    ESTIMATE --> CHECK
    CHECK -->|"< 180K"| SAFE
    CHECK -->|">= 180K"| COMPRESS
    COMPRESS --> UPDATE
    UPDATE --> SAFE
    
    SAFE --> API["Call chat.completions.create()"]
```

The 180K threshold provides a 20K token buffer (10% of limit) to accommodate:
- Additional tokens in the assistant's response (up to 64K)
- Tool call arguments and results
- Metadata and formatting overhead

**Sources:** [kimi-writer.py:30-32](), [kimi-writer.py:241-258]()

---

## Real-Time Monitoring Output

The agent displays token statistics after each estimation:

```
📊 Current tokens: 142,567/200,000 (71.3%)
```

When compression is triggered:

```
⚠️  Approaching token limit! Compressing context...
✓ Context compressed: Reduced from 165 to 25 messages
✓ Estimated tokens saved: ~125,430
📊 New token count: 54,752/200,000
```

This provides users with visibility into the agent's memory management and when automatic compression occurs.

**Sources:** [kimi-writer.py:239](), [kimi-writer.py:243-258]()

---

## Technical Implementation Details

### HTTP Client Configuration

The function uses `httpx.Client` with specific configuration at [utils.py:55-59]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `base_url` | From `base_url` parameter | API endpoint base |
| `headers` | `{"Authorization": "Bearer {api_key}"}` | Authentication |
| `timeout` | `30.0` seconds | Prevent hanging requests |

### Context Manager Usage

The HTTP client is used as a context manager to ensure proper resource cleanup:

```python
with httpx.Client(...) as client:
    response = client.post(...)
    response.raise_for_status()
    data = response.json()
```

This guarantees connection closure even if an exception occurs during the request.

**Sources:** [utils.py:55-69]()

---

## Relationship to Other Systems

### Compression Trigger Chain

```mermaid
flowchart TB
    ESTIMATE["estimate_token_count()<br/>(utils.py)"]
    THRESHOLD["COMPRESSION_THRESHOLD<br/>180K tokens"]
    TRIGGER["Main Loop Iteration<br/>(kimi-writer.py:241-258)"]
    COMPRESS["compress_context_impl()<br/>(tools/compression.py)"]
    SUMMARIZE["Summarization API Call"]
    UPDATE["Update messages list"]
    
    ESTIMATE --> THRESHOLD
    THRESHOLD --> TRIGGER
    TRIGGER -->|"token_count >= 180K"| COMPRESS
    COMPRESS --> SUMMARIZE
    SUMMARIZE --> UPDATE
    UPDATE -->|"Reduced messages"| ESTIMATE
    
    style ESTIMATE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style COMPRESS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The token estimation function is the first step in a chain that enables automatic context compression. For details on compression logic, see [Context Compression Tool](#5.3).

**Sources:** [kimi-writer.py:236-258](), [utils.py:10-70](), [tools/compression.py:1-130]()

---

## Error Scenarios and Handling

### Common Error Cases

| Error Type | Cause | Handling |
|------------|-------|----------|
| Network timeout | API unreachable, slow connection | Caught by try-except, returns 0 |
| Authentication failure | Invalid API key | Caught by try-except, returns 0 |
| Malformed response | Unexpected JSON structure | `.get()` with default returns 0 |
| HTTP error | 4xx/5xx status code | `raise_for_status()` triggers exception |

### Graceful Degradation

When token estimation fails, the agent continues operation but loses the ability to proactively compress. The system relies on:
1. Eventual successful estimation in a later iteration
2. Manual compression if the agent decides to call `compress_context` tool
3. API error handling if the context truly exceeds limits

**Sources:** [kimi-writer.py:260-262](), [utils.py:10-69]()

---

## Summary

The token estimation system is a critical monitoring component that enables the agent's long-running autonomous operation. Key takeaways:

1. **Function**: `estimate_token_count()` in [utils.py:10-70]() makes synchronous HTTP requests to the Moonshot tokenizer endpoint
2. **Purpose**: Provides awareness of conversation history size before API calls
3. **Trigger**: Automatic compression at 180K tokens (90% of 200K limit)
4. **Serialization**: Cleans messages to only include fields accepted by the tokenizer API
5. **Error Handling**: Gracefully degrades to allow continued operation if estimation fails
6. **Integration**: Called at the start of each agent loop iteration

The system's design prioritizes reliability—even if token estimation fails, the agent continues operating, relying on other safeguards and eventual recovery of the estimation service.

**Sources:** [utils.py:10-70](), [kimi-writer.py:30-34](), [kimi-writer.py:236-262]()

---

# Page: Output and File Structure

# Output and File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- tools/compression.py
- tools/project.py
- tools/writer.py

</details>



## Purpose and Scope

This page documents the complete output directory structure generated by the Kimi Writing Agent, including project folders, generated markdown files, and context summary files. It covers the filesystem organization, file naming conventions, path resolution logic, and the lifecycle of both content files and recovery files.

For information about the tools that create these files, see [Tools Reference](#5). For information about how recovery mode uses context summaries, see [Recovery Mode Deep Dive](#8.1).

---

## Directory Hierarchy Overview

The Kimi Writing Agent organizes all generated content under a single `output/` directory at the project root. Each writing project gets its own subdirectory containing both visible content files and hidden context summaries.

**Directory Structure Diagram**

```mermaid
graph TB
    ROOT["kimi-writer/<br/>(project root)"]
    OUTPUT["output/<br/>(all generated content)"]
    
    PROJ1["project_name/<br/>(sanitized folder)"]
    PROJ2["another_project/<br/>(sanitized folder)"]
    
    CONTENT1["chapter_01.md"]
    CONTENT2["chapter_02.md"]
    CONTENT3["story_collection.md"]
    
    CONTEXT1[".context_summary_20250107_143022.md<br/>(timestamped)"]
    CONTEXT2[".context_summary_20250107_150315.md<br/>(timestamped)"]
    
    ROOT --> OUTPUT
    OUTPUT --> PROJ1
    OUTPUT --> PROJ2
    
    PROJ1 --> CONTENT1
    PROJ1 --> CONTENT2
    PROJ1 --> CONTEXT1
    PROJ1 --> CONTEXT2
    
    PROJ2 --> CONTENT3
    
    style OUTPUT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PROJ1 fill:#e8f4f8,stroke:#333,stroke-width:2px
    style CONTEXT1 fill:#fff4e1,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    style CONTEXT2 fill:#fff4e1,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
```

**Sources:** [README.md:130-138](), [tools/project.py:77-85]()

---

## Output Directory Creation

The `output/` directory is created automatically at the project root when the first project is initialized. It serves as the top-level container for all agent-generated content.

### Location and Creation Logic

| Aspect | Details |
|--------|---------|
| **Location** | `<project_root>/output/` |
| **Created By** | `create_project_impl()` function |
| **Creation Trigger** | First call to `create_project` tool |
| **Permissions** | Created with `os.makedirs(..., exist_ok=True)` |

The output directory is located relative to the script's root directory, not the current working directory. This ensures consistent organization regardless of where the agent is invoked from.

**Path Resolution Process:**

```mermaid
flowchart LR
    SCRIPT["__file__<br/>(tools/project.py)"]
    SCRIPTDIR["script_dir =<br/>os.path.dirname(__file__)"]
    ROOTDIR["root_dir =<br/>os.path.dirname(script_dir)"]
    OUTPUTDIR["output_dir =<br/>os.path.join(root_dir, 'output')"]
    CREATE["os.makedirs(output_dir,<br/>exist_ok=True)"]
    
    SCRIPT --> SCRIPTDIR
    SCRIPTDIR --> ROOTDIR
    ROOTDIR --> OUTPUTDIR
    OUTPUTDIR --> CREATE
```

**Sources:** [tools/project.py:72-82]()

---

## Project Folders

Each writing task generates its own project folder within `output/`. These folders are named based on the `project_name` parameter passed to the `create_project` tool, with sanitization applied for filesystem compatibility.

### Folder Naming and Sanitization

The `sanitize_folder_name()` function ensures project names are safe for all filesystems:

**Sanitization Rules:**

| Rule | Example Input | Example Output |
|------|---------------|----------------|
| Spaces → Underscores | `"My Novel"` | `"My_Novel"` |
| Remove special chars | `"Book #1!"` | `"Book_1"` |
| Strip leading/trailing | `"-_test_-"` | `"test"` |
| Empty name fallback | `""` | `"untitled_project"` |
| Allowed characters | Only `[a-zA-Z0-9_-]` | N/A |

**Sanitization Implementation:**

```mermaid
flowchart TD
    INPUT["Input: project_name"]
    STRIP1["name.strip()"]
    SPACES["Replace spaces with underscores"]
    REGEX["Remove non-alphanumeric<br/>(except _ and -)"]
    STRIP2["Strip leading/trailing _ and -"]
    CHECK{"name empty?"}
    DEFAULT["name = 'untitled_project'"]
    OUTPUT["Output: sanitized name"]
    
    INPUT --> STRIP1
    STRIP1 --> SPACES
    SPACES --> REGEX
    REGEX --> STRIP2
    STRIP2 --> CHECK
    CHECK -->|Yes| DEFAULT
    CHECK -->|No| OUTPUT
    DEFAULT --> OUTPUT
```

**Sources:** [tools/project.py:14-33]()

### Active Project Folder Tracking

The system maintains a global variable `_active_project_folder` to track which project folder is currently in use. This state is critical for the `write_file` tool to know where to save files.

**State Management:**

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `set_active_project_folder(folder_path)` | Sets the active project | `None` |
| `get_active_project_folder()` | Retrieves current active project | `Optional[str]` |

**Project Creation Flow:**

```mermaid
sequenceDiagram
    participant Agent
    participant create_project_impl
    participant sanitize_folder_name
    participant Filesystem
    participant Global_State
    
    Agent->>create_project_impl: project_name="My Novel"
    create_project_impl->>sanitize_folder_name: "My Novel"
    sanitize_folder_name-->>create_project_impl: "My_Novel"
    
    create_project_impl->>Filesystem: Check if output/My_Novel/ exists
    
    alt Folder exists
        Filesystem-->>create_project_impl: True
        create_project_impl->>Global_State: _active_project_folder = path
        create_project_impl-->>Agent: "Folder already exists. Set as active."
    else Folder doesn't exist
        create_project_impl->>Filesystem: os.makedirs(output/My_Novel/)
        Filesystem-->>create_project_impl: Success
        create_project_impl->>Global_State: _active_project_folder = path
        create_project_impl-->>Agent: "Successfully created folder. Now active."
    end
```

**Sources:** [tools/project.py:10-11](), [tools/project.py:36-54](), [tools/project.py:57-100]()

---

## Generated Content Files

Content files are markdown documents created by the agent using the `write_file` tool. They contain the actual creative writing output (chapters, stories, guides, etc.).

### File Creation Mechanism

The `write_file_impl()` function handles all file operations:

**Write Modes:**

| Mode | Behavior | Use Case |
|------|----------|----------|
| `create` | Creates new file, fails if exists | Initial chapter creation |
| `append` | Adds content to end of file | Continuing a chapter |
| `overwrite` | Replaces entire file content | Revising content |

**File Writing Flow:**

```mermaid
flowchart TD
    START["write_file_impl(filename, content, mode)"]
    CHECK_PROJECT{"Active project<br/>folder set?"}
    ERROR_NO_PROJECT["Return error:<br/>'No active project folder'"]
    
    ADD_EXT["Ensure filename<br/>ends with .md"]
    BUILD_PATH["file_path =<br/>os.path.join(project_folder, filename)"]
    
    CHECK_MODE{"mode?"}
    
    CREATE["mode == 'create'"]
    EXISTS{"File exists?"}
    ERROR_EXISTS["Return error:<br/>'File already exists'"]
    WRITE_NEW["open(file_path, 'w')<br/>f.write(content)"]
    
    APPEND["mode == 'append'"]
    WRITE_APPEND["open(file_path, 'a')<br/>f.write(content)"]
    
    OVERWRITE["mode == 'overwrite'"]
    WRITE_OVER["open(file_path, 'w')<br/>f.write(content)"]
    
    SUCCESS["Return success message<br/>with character count"]
    
    START --> CHECK_PROJECT
    CHECK_PROJECT -->|No| ERROR_NO_PROJECT
    CHECK_PROJECT -->|Yes| ADD_EXT
    ADD_EXT --> BUILD_PATH
    BUILD_PATH --> CHECK_MODE
    
    CHECK_MODE --> CREATE
    CREATE --> EXISTS
    EXISTS -->|Yes| ERROR_EXISTS
    EXISTS -->|No| WRITE_NEW
    WRITE_NEW --> SUCCESS
    
    CHECK_MODE --> APPEND
    APPEND --> WRITE_APPEND
    WRITE_APPEND --> SUCCESS
    
    CHECK_MODE --> OVERWRITE
    OVERWRITE --> WRITE_OVER
    WRITE_OVER --> SUCCESS
```

**Sources:** [tools/writer.py:10-61]()

### File Naming Conventions

The agent typically follows these naming patterns for generated content:

| Content Type | Typical Pattern | Examples |
|--------------|-----------------|----------|
| Novel chapters | `chapter_XX.md` | `chapter_01.md`, `chapter_02.md` |
| Story collections | `story_XX.md` | `story_01.md`, `story_02.md` |
| Book sections | `section_XX.md` | `section_01_introduction.md` |
| Custom | Agent-defined | `prologue.md`, `epilogue.md` |

All filenames are automatically suffixed with `.md` if not already present.

**Sources:** [tools/writer.py:27-29](), [README.md:92-96]()

---

## Context Summary Files

Context summary files are special recovery files that preserve conversation history for resumption. They are hidden files (prefixed with `.`) and follow a specific naming convention with timestamps.

### File Naming Format

**Pattern:** `.context_summary_YYYYMMDD_HHMMSS.md`

**Example:** `.context_summary_20250107_143022.md`

| Component | Format | Description |
|-----------|--------|-------------|
| Prefix | `.context_summary_` | Hidden file indicator + identifier |
| Date | `YYYYMMDD` | 8-digit date (year, month, day) |
| Separator | `_` | Underscore separator |
| Time | `HHMMSS` | 6-digit time (hour, minute, second) |
| Extension | `.md` | Markdown file |

**Timestamp Generation:**

```mermaid
flowchart LR
    NOW["datetime.now()"]
    FORMAT["strftime('%Y%m%d_%H%M%S')"]
    FILENAME[".context_summary_<br/>20250107_143022.md"]
    
    NOW --> FORMAT
    FORMAT --> FILENAME
```

**Sources:** [tools/compression.py:126-132]()

### Creation Triggers

Context summaries are created through three mechanisms:

**Automatic Triggers:**

| Trigger | Frequency | Location in Code |
|---------|-----------|------------------|
| Periodic backup | Every 50 iterations | [kimi-writer.py:217-232]() |
| Token threshold | At 180K tokens | [kimi-writer.py:201-216]() |
| Manual compression | When agent calls `compress_context` | [tools/compression.py:12-173]() |

**Trigger Flow Diagram:**

```mermaid
stateDiagram-v2
    [*] --> Iteration_Loop
    
    Iteration_Loop --> Check_Tokens: Before API call
    Check_Tokens --> Compress: tokens >= 180K
    Compress --> Save_Summary_1: compress_context_impl()
    
    Iteration_Loop --> Check_Iteration: After tool execution
    Check_Iteration --> Save_Summary_2: iteration % 50 == 0
    
    Iteration_Loop --> Manual_Compress: Agent decides
    Manual_Compress --> Save_Summary_3: Tool call
    
    Save_Summary_1 --> [*]: .context_summary_*.md
    Save_Summary_2 --> [*]: .context_summary_*.md
    Save_Summary_3 --> [*]: .context_summary_*.md
    
    note right of Save_Summary_2
        Automatic backup
        for recovery
    end note
```

**Sources:** [kimi-writer.py:201-232](), [README.md:111-112]()

### File Structure

Each context summary file contains structured metadata and a comprehensive conversation summary:

**File Template:**

```markdown
# Context Summary

**Generated:** YYYY-MM-DD HH:MM:SS

**Messages Compressed:** <count>

**Messages Retained:** <keep_recent>

---

<AI-generated summary of conversation history>
```

**Content Sections:**

| Section | Description |
|---------|-------------|
| Header | Markdown heading `# Context Summary` |
| Metadata | Generation timestamp, compression stats |
| Separator | Horizontal rule `---` |
| Summary | AI-generated comprehensive summary |

The summary includes:
1. Main task or goal discussed
2. Key decisions made
3. Files created and their purposes
4. Progress made so far
5. Important context for continuation

**Sources:** [tools/compression.py:134-141]()

### Storage Location

Context summaries are always saved in the active project folder:

**Location Priority:**

```mermaid
flowchart TD
    SAVE["Save context summary"]
    CHECK{"Active project<br/>folder exists?"}
    IN_PROJECT["Save to:<br/>output/project_name/<br/>.context_summary_*.md"]
    IN_ROOT["Save to:<br/>.context_summary_*.md<br/>(fallback)"]
    
    SAVE --> CHECK
    CHECK -->|Yes| IN_PROJECT
    CHECK -->|No| IN_ROOT
```

**Sources:** [tools/compression.py:124-132]()

---

## File Creation and Dependencies

The following diagram shows how different components interact to create files in the output structure:

**File Creation Dependencies:**

```mermaid
graph TB
    subgraph "Agent Execution"
        AGENT["Agent<br/>(kimi-writer.py)"]
    end
    
    subgraph "Tool Layer"
        CREATE_PROJ["create_project_impl<br/>(tools/project.py)"]
        WRITE_FILE["write_file_impl<br/>(tools/writer.py)"]
        COMPRESS["compress_context_impl<br/>(tools/compression.py)"]
    end
    
    subgraph "State Management"
        GLOBAL_STATE["_active_project_folder<br/>(global variable)"]
        GET_FOLDER["get_active_project_folder()<br/>(tools/project.py)"]
    end
    
    subgraph "Filesystem"
        OUTPUT_DIR["output/"]
        PROJECT_DIR["output/project_name/"]
        CONTENT_FILE["chapter_01.md"]
        SUMMARY_FILE[".context_summary_*.md"]
    end
    
    AGENT -->|"create_project"| CREATE_PROJ
    AGENT -->|"write_file"| WRITE_FILE
    AGENT -->|"compress_context"| COMPRESS
    
    CREATE_PROJ --> OUTPUT_DIR
    CREATE_PROJ --> PROJECT_DIR
    CREATE_PROJ --> GLOBAL_STATE
    
    WRITE_FILE --> GET_FOLDER
    GET_FOLDER --> GLOBAL_STATE
    WRITE_FILE --> CONTENT_FILE
    
    COMPRESS --> GET_FOLDER
    COMPRESS --> SUMMARY_FILE
    
    PROJECT_DIR --> CONTENT_FILE
    PROJECT_DIR --> SUMMARY_FILE
```

**Sources:** [tools/project.py:57-100](), [tools/writer.py:10-61](), [tools/compression.py:12-173]()

---

## Path Resolution Logic

The system uses a consistent path resolution strategy to ensure files are created in the correct locations regardless of the current working directory.

### Script Directory Detection

All paths are resolved relative to the `kimi-writer.py` script location, not the current working directory:

**Resolution Steps:**

```mermaid
flowchart TD
    FILE["__file__<br/>(tools/project.py)"]
    ABSPATH["os.path.abspath(__file__)"]
    DIRNAME1["os.path.dirname(abspath)<br/>(tools/ directory)"]
    DIRNAME2["os.path.dirname(dirname)<br/>(project root)"]
    OUTPUT["os.path.join(root, 'output')"]
    PROJECT["os.path.join(output, sanitized_name)"]
    
    FILE --> ABSPATH
    ABSPATH --> DIRNAME1
    DIRNAME1 --> DIRNAME2
    DIRNAME2 --> OUTPUT
    OUTPUT --> PROJECT
    
    style DIRNAME2 fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Key Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `os.path.abspath(__file__)` | Get absolute path to current file | [tools/project.py:73]() |
| `os.path.dirname(script_dir)` | Navigate up to project root | [tools/project.py:74]() |
| `os.path.join(root_dir, "output")` | Construct output path | [tools/project.py:77]() |

**Sources:** [tools/project.py:72-85]()

### File Path Construction

Individual file paths within projects are constructed using the active project folder:

**Construction Process:**

```mermaid
flowchart LR
    FILENAME["filename parameter"]
    ENSURE_EXT["Add .md if missing"]
    GET_ACTIVE["get_active_project_folder()"]
    JOIN["os.path.join(project_folder,<br/>filename)"]
    FILEPATH["Full file path"]
    
    FILENAME --> ENSURE_EXT
    ENSURE_EXT --> JOIN
    GET_ACTIVE --> JOIN
    JOIN --> FILEPATH
```

**Sources:** [tools/writer.py:22-32]()

---

## Output Organization Example

Here is a complete example showing the typical file structure for a novel-writing project:

```
kimi-writer/                          # Project root
├── kimi-writer.py                    # Main agent script
├── tools/                            # Tools modules
│   ├── project.py                    # Project creation
│   ├── writer.py                     # File writing
│   └── compression.py                # Context compression
└── output/                           # All generated content
    └── victorian_mystery_novel/      # Project folder (sanitized)
        ├── chapter_01.md             # Content: "The Foggy Streets"
        ├── chapter_02.md             # Content: "The Detective Arrives"
        ├── chapter_03.md             # Content: "A Clue Emerges"
        ├── .context_summary_20250107_143022.md   # Auto-backup (iteration 50)
        ├── .context_summary_20250107_150315.md   # Auto-backup (iteration 100)
        └── .context_summary_20250107_153841.md   # Auto-backup (iteration 150)
```

**Key Observations:**

- Project name `Victorian Mystery Novel` → sanitized to `victorian_mystery_novel/`
- Content files follow `chapter_XX.md` pattern
- Context summaries are timestamped and hidden (`.` prefix)
- All files are organized within a single project folder
- Multiple backups enable recovery at different points

**Sources:** [README.md:130-138](), [tools/project.py:14-33]()

---

## Summary

The Kimi Writing Agent's output structure is designed for clarity, recoverability, and filesystem compatibility:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| **`output/` directory** | Top-level container | Auto-created at project root |
| **Project folders** | Per-task organization | Sanitized names, tracked globally |
| **Content files** | Generated markdown | `.md` extension, three write modes |
| **Context summaries** | Recovery mechanism | Timestamped, hidden, auto-saved |

All paths are resolved relative to the script location, ensuring consistent behavior. The global `_active_project_folder` state enables seamless coordination between the project creation and file writing tools. Context summaries provide comprehensive recovery capabilities with automatic backups every 50 iterations.

**Sources:** [README.md:114-138](), [tools/project.py](), [tools/writer.py](), [tools/compression.py]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py

</details>



This document covers advanced operational topics for the Kimi Writing Agent, including recovery mechanisms, token management strategies, handling interruptions, and optimizing long-running creative writing tasks. For detailed information about the recovery system internals, see [Recovery Mode Deep Dive](#8.1). For monitoring and debugging features, see [Monitoring and Debugging](#8.2).

## Recovery System Architecture

The Kimi Writing Agent implements a multi-tiered recovery system that ensures no work is lost, even during interruptions or when reaching operational limits. The system creates timestamped context summaries that can be used to resume work from any saved state.

### Recovery Trigger Points

The system creates recovery checkpoints at three distinct trigger points:

| Trigger Type | Frequency/Condition | Implementation | Filename Pattern |
|-------------|---------------------|----------------|------------------|
| **Auto-Backup** | Every 50 iterations | [kimi-writer.py:264-277]() | `.context_summary_YYYYMMDD_HHMMSS.md` |
| **Manual Interrupt** | User presses Ctrl+C | [kimi-writer.py:486-502]() | `.context_summary_YYYYMMDD_HHMMSS.md` |
| **Max Iterations** | Iteration count reaches 300 | [kimi-writer.py:510-529]() | `.context_summary_YYYYMMDD_HHMMSS.md` |

All context summaries are saved in the active project folder under `output/project_name/` with a hidden file prefix (`.`) and timestamp suffix.

**Sources:** [kimi-writer.py:30-34](), [kimi-writer.py:264-277](), [kimi-writer.py:486-502](), [kimi-writer.py:510-529]()

### Recovery Flow Diagram

```mermaid
flowchart TB
    subgraph "Entry Points"
        CLI["kimi-writer.py::main()"]
        ARGS["argparse<br/>--recover flag"]
    end
    
    subgraph "Recovery Mode Detection"
        GET_INPUT["get_user_input()"]
        CHECK{args.recover<br/>is set?}
        LOAD["load_context_from_file(file_path)"]
        FRESH["Fresh start<br/>args.prompt or interactive"]
    end
    
    subgraph "Context Loading"
        FILE[".context_summary_*.md<br/>in output/project_name/"]
        READ["open(file_path, 'r')<br/>content = f.read()"]
        WRAPPED["[RECOVERED CONTEXT]<br/>content<br/>[END RECOVERED CONTEXT]"]
    end
    
    subgraph "Message History Initialization"
        SYSPROMPT["get_system_prompt()"]
        MESSAGES["messages = []<br/>List[Dict[str, Any]]"]
        RECOVERY_MSG["role: 'user'<br/>content: wrapped context"]
        FRESH_MSG["role: 'user'<br/>content: prompt"]
    end
    
    subgraph "Execution Loop"
        LOOP["for iteration in range(1, 301)"]
        API["client.chat.completions.create()"]
        TOOLS["Tool execution"]
    end
    
    CLI --> GET_INPUT
    ARGS --> GET_INPUT
    GET_INPUT --> CHECK
    
    CHECK -->|"Yes"| LOAD
    CHECK -->|"No"| FRESH
    
    LOAD --> FILE
    FILE --> READ
    READ --> WRAPPED
    
    SYSPROMPT --> MESSAGES
    WRAPPED --> RECOVERY_MSG
    FRESH --> FRESH_MSG
    
    RECOVERY_MSG --> MESSAGES
    FRESH_MSG --> MESSAGES
    
    MESSAGES --> LOOP
    LOOP --> API
    API --> TOOLS
    
    style FILE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MESSAGES fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CHECK fill:#ffe6e6,stroke:#333,stroke-width:2px
```

**Recovery Process Details:**

1. **Detection**: The `get_user_input()` function checks for `--recover` flag via argparse
2. **Loading**: `load_context_from_file()` reads the entire summary file as a string
3. **Wrapping**: Content is wrapped in special markers: `[RECOVERED CONTEXT]...[END RECOVERED CONTEXT]`
4. **Injection**: Wrapped content becomes a user message prepended with "Please continue the work from where we left off"
5. **Continuation**: Agent receives full context and continues autonomous operation

**Sources:** [kimi-writer.py:37-54](), [kimi-writer.py:57-116](), [kimi-writer.py:199-215]()

## Token Management and Auto-Compression

The system enforces a hard limit of 200,000 tokens (defined as `TOKEN_LIMIT` constant) with automatic compression triggered at 180,000 tokens (90% threshold, defined as `COMPRESSION_THRESHOLD`).

### Token Estimation and Compression Decision Flow

```mermaid
flowchart TB
    subgraph "Pre-Iteration Check"
        ITER["Iteration N/300"]
        EST["estimate_token_count(base_url, api_key, model, messages)"]
        DISPLAY["Display: tokens/200,000 (X%)"]
    end
    
    subgraph "Compression Decision"
        CHECK{token_count >= 180000?}
        COMPRESS["compress_context_impl(messages, client, model, keep_recent=10)"]
        SKIP["Continue to API call"]
    end
    
    subgraph "Compression Execution"
        SEGMENT["Segment messages into chunks"]
        SUMMARIZE["Call LLM to summarize each chunk"]
        REDUCE["Replace old messages with summaries"]
        SAVE["Save .context_summary_*.md"]
        UPDATE["messages = compressed_messages"]
    end
    
    subgraph "Backup Check"
        BACKUP_CHECK{iteration % 50 == 0?}
        BACKUP["compress_context_impl(keep_recent=len(messages))"]
        BACKUP_SAVE["Save backup summary"]
        CONTINUE["Continue"]
    end
    
    subgraph "Post-Compression"
        RECOUNT["Re-estimate token count"]
        PRINT["Print tokens saved"]
        PROCEED["Proceed to API call"]
    end
    
    ITER --> EST
    EST --> DISPLAY
    DISPLAY --> CHECK
    
    CHECK -->|"Yes: >= 180K"| COMPRESS
    CHECK -->|"No: < 180K"| SKIP
    
    COMPRESS --> SEGMENT
    SEGMENT --> SUMMARIZE
    SUMMARIZE --> REDUCE
    REDUCE --> SAVE
    SAVE --> UPDATE
    UPDATE --> RECOUNT
    RECOUNT --> PRINT
    PRINT --> BACKUP_CHECK
    
    SKIP --> BACKUP_CHECK
    
    BACKUP_CHECK -->|"Yes"| BACKUP
    BACKUP_CHECK -->|"No"| CONTINUE
    
    BACKUP --> BACKUP_SAVE
    BACKUP_SAVE --> PROCEED
    CONTINUE --> PROCEED
    
    style CHECK fill:#ffe6e6,stroke:#333,stroke-width:2px
    style COMPRESS fill:#fff4cc,stroke:#333,stroke-width:2px
    style BACKUP_CHECK fill:#e6f3ff,stroke:#333,stroke-width:2px
```

**Sources:** [kimi-writer.py:237-262](), [kimi-writer.py:264-277](), [tools/compression.py]()

### Compression Behavior

The `compress_context_impl()` function implements intelligent context reduction:

- **Keep Recent Messages**: The `keep_recent` parameter preserves the N most recent messages (default: 10)
- **Summarization Strategy**: Older messages are grouped and summarized via LLM calls
- **System Prompt Preservation**: System prompt always retained in position 0
- **Recovery File Creation**: Every compression saves a timestamped summary file

When compression is triggered automatically (threshold reached), `keep_recent=10` ensures the agent maintains immediate context while reducing token count. During backups and manual saves, `keep_recent=len(messages)` preserves all messages in the summary file without reducing the active message history.

**Sources:** [tools/compression.py:42-131](), [kimi-writer.py:242-258]()

## Interruption Handling

The system gracefully handles interruptions via keyboard interrupt (Ctrl+C) with automatic context preservation.

### Graceful Shutdown Flow

```mermaid
stateDiagram-v2
    [*] --> Running: Agent executing
    
    Running --> KeyboardInterrupt: User presses Ctrl+C
    
    KeyboardInterrupt --> SaveContext: Catch exception
    
    state SaveContext {
        [*] --> CallCompress: compress_context_impl()
        CallCompress --> CheckSuccess: compression_result
        CheckSuccess --> GetPath: summary_file exists
        GetPath --> PrintInstructions: Print recovery command
        PrintInstructions --> [*]
    }
    
    SaveContext --> Exit: sys.exit(0)
    
    Exit --> [*]
    
    note right of KeyboardInterrupt
        Exception caught at
        kimi-writer.py:486
    end note
    
    note right of CallCompress
        keep_recent=len(messages)
        preserves all messages
    end note
```

**Implementation Details:**

The interruption handler is implemented as a try-except block wrapping the API call and tool execution:

```python
except KeyboardInterrupt:
    print("\n\n⚠️  Interrupted by user. Saving context...")
    try:
        compression_result = compress_context_impl(
            messages=messages,
            client=client,
            model=MODEL_NAME,
            keep_recent=len(messages)  # Keep all messages
        )
        if compression_result.get("summary_file"):
            print(f"✓ Context saved to: {compression_result['summary_file']}")
            print(f"\nTo resume, run:")
            print(f"  python kimi-writer.py --recover {compression_result['summary_file']}")
    except:
        pass
    sys.exit(0)
```

Key behaviors:
- **No Data Loss**: All messages are preserved in the summary file
- **User Guidance**: Recovery command is printed to console
- **Silent Failure**: If context saving fails, exits quietly without error
- **Clean Exit**: Uses `sys.exit(0)` for normal termination

**Sources:** [kimi-writer.py:486-502]()

## Long-Running Task Strategies

For complex creative writing projects that may require extended autonomous operation, consider these strategies:

### Iteration Budget Planning

The system enforces a maximum of 300 iterations (`MAX_ITERATIONS`). Estimate iteration requirements:

| Task Type | Estimated Iterations | Strategy |
|-----------|---------------------|----------|
| Short story (1-5K words) | 20-50 iterations | Single session |
| Novella (20-50K words) | 50-150 iterations | Single session with monitoring |
| Novel (80-120K words) | 150-300 iterations | May require recovery |
| Multi-volume series | 300+ iterations | Plan for multiple recovery cycles |

When approaching 250 iterations, monitor progress closely and be prepared to use recovery mode.

**Sources:** [kimi-writer.py:30](), [README.md:99-105]()

### Monitoring Active Sessions

Real-time metrics are displayed at each iteration:

```
──────────────────────────────────────────────────────────────
Iteration 147/300
──────────────────────────────────────────────────────────────
📊 Current tokens: 156,234/200,000 (78.1%)
```

Monitor these indicators:
- **Token percentage > 85%**: Compression will trigger within 1-3 iterations
- **Iteration count > 250**: Consider manual checkpoint before continuing
- **Tool call frequency decreasing**: Task may be nearing completion

**Sources:** [kimi-writer.py:232-239](), [README.md:166-170]()

### Backup Verification

Context summaries are automatically created every 50 iterations. Verify backup creation:

```bash
# List recent backups in project folder
ls -lah output/your_project_name/.context_summary_*

# Example output:
-rw-r--r-- 1 user user  45K Jan  7 14:30 .context_summary_20250107_143022.md
-rw-r--r-- 1 user user  52K Jan  7 15:15 .context_summary_20250107_151542.md
```

Each backup file contains:
- Complete conversation history summary
- All tool execution results
- Current project state
- Timestamp of creation

**Sources:** [kimi-writer.py:264-277](), [tools/compression.py:114-130]()

### Recovery Best Practices

When resuming work via `--recover` flag:

1. **Use Most Recent Summary**: Always recover from the latest timestamped file
2. **Verify Project State**: Check `output/project_name/` for generated files before resuming
3. **Monitor Initial Iterations**: Agent may need 2-3 iterations to reorient after recovery
4. **Context Continuity**: Recovered context includes full task history; agent maintains awareness

Example recovery workflow:

```bash
# 1. Find latest backup
ls -t output/my_novel/.context_summary_* | head -n 1

# 2. Resume with explicit path
python kimi-writer.py --recover output/my_novel/.context_summary_20250107_151542.md

# 3. Monitor first few iterations for coherence
# Agent output: "🔄 Recovery mode: Continuing from previous context"
```

**Sources:** [kimi-writer.py:90-93](), [kimi-writer.py:204-209](), [README.md:78-84]()

## Advanced Configuration Options

### Environment Variables

Beyond the required `MOONSHOT_API_KEY`, additional configuration is available:

| Variable | Default | Purpose |
|----------|---------|---------|
| `MOONSHOT_API_KEY` | (required) | API authentication |
| `MOONSHOT_BASE_URL` | `https://api.moonshot.ai/v1` | API endpoint override |

Set custom base URL for proxy or alternative endpoints:

```bash
# In .env file
MOONSHOT_API_KEY=sk-...
MOONSHOT_BASE_URL=https://custom-proxy.example.com/v1
```

**Sources:** [kimi-writer.py:175-181](), [env.example]()

### Model Parameters

The system uses fixed parameters optimized for `kimi-k2-thinking`:

```python
# From kimi-writer.py:283-289
stream = client.chat.completions.create(
    model="kimi-k2-thinking",
    messages=messages,
    max_tokens=65536,      # 64K tokens per response
    tools=tools,
    temperature=1.0,       # Optimized for this model
    stream=True,
)
```

These parameters are hardcoded and cannot be overridden without modifying source code:
- **max_tokens**: 65,536 (64K) - maximum response length per iteration
- **temperature**: 1.0 - creativity/randomness setting
- **stream**: True - enables real-time output

**Sources:** [kimi-writer.py:283-290](), [README.md:210-216]()

### Customizing Constants

System limits are defined as module-level constants in [kimi-writer.py:29-34]():

```python
MAX_ITERATIONS = 300
TOKEN_LIMIT = 200000
COMPRESSION_THRESHOLD = 180000  # 90% of TOKEN_LIMIT
MODEL_NAME = "kimi-k2-thinking"
BACKUP_INTERVAL = 50
```

To modify these limits, edit the constants directly:
- **MAX_ITERATIONS**: Increase for longer-running tasks (be aware of API costs)
- **COMPRESSION_THRESHOLD**: Lower to compress more aggressively (e.g., 160000 for 80%)
- **BACKUP_INTERVAL**: Adjust backup frequency (e.g., 25 for more frequent backups)

**Warning**: Changing `TOKEN_LIMIT` beyond the model's actual context window (200K) will cause API errors.

**Sources:** [kimi-writer.py:29-34]()

## System Monitoring and Debugging

For detailed information about real-time monitoring features, reasoning stream output, content stream visualization, and tool call progress indicators, see [Monitoring and Debugging](#8.2).

For comprehensive understanding of the recovery system internals, context summary structure, and advanced recovery scenarios, see [Recovery Mode Deep Dive](#8.1).

**Sources:** [README.md:157-173](), [kimi-writer.py:232-389]()

---

# Page: Recovery Mode Deep Dive

# Recovery Mode Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py
- tools/compression.py

</details>



## Purpose and Scope

This document provides comprehensive technical documentation of the recovery system, which enables resuming interrupted agent work from saved context summaries. Recovery mode is a critical feature for long-running writing tasks that may be interrupted by system issues, user intervention, or iteration limits.

For general usage instructions, see [Getting Started](#2). For information about the context compression mechanism that generates these summaries, see [Context Compression Tool](#5.3). For understanding the overall context management strategy, see [Context Management and Token Limits](#3.3).

**Sources:** [README.md:78-84](), [kimi-writer.py:37-116]()

---

## Context Summary Files

### File Format and Naming

Context summary files follow a strict naming convention and are stored in the active project directory:

```
.context_summary_YYYYMMDD_HHMMSS.md
```

The leading dot (`.`) marks them as hidden files, keeping the project directory clean while preserving important recovery data. The timestamp format ensures chronological ordering and unique filenames.

**Example:**
```
output/my_novel/.context_summary_20250107_143022.md
output/my_novel/.context_summary_20250107_150000.md
output/my_novel/.context_summary_20250107_153000.md
```

**Sources:** [tools/compression.py:126-132]()

### Summary File Structure

Each context summary file contains:

| Section | Description | Source |
|---------|-------------|--------|
| Header | Generation timestamp and metadata | [tools/compression.py:136-139]() |
| Statistics | Count of compressed vs. retained messages | [tools/compression.py:138-139]() |
| Summary Content | AI-generated comprehensive summary | [tools/compression.py:114]() |

**File Template:**

```markdown
# Context Summary

**Generated:** 2025-01-07 14:30:22

**Messages Compressed:** 87

**Messages Retained:** 10

---

[AI-generated summary content follows...]
```

**Sources:** [tools/compression.py:135-141]()

### Summary Content Requirements

The summarization prompt instructs the AI to include five key categories:

```mermaid
graph TD
    PROMPT["Summarization Prompt<br/>tools/compression.py:58-67"]
    
    PROMPT --> TASK["1. Main Task/Goal<br/>Original writing request"]
    PROMPT --> DECISIONS["2. Key Decisions<br/>Structural choices made"]
    PROMPT --> FILES["3. Files Created<br/>List with purposes"]
    PROMPT --> PROGRESS["4. Progress Made<br/>Completion status"]
    PROMPT --> CONTEXT["5. Important Context<br/>Details for continuation"]
    
    TASK --> SUMMARY["Complete Summary<br/>Written to .md file"]
    DECISIONS --> SUMMARY
    FILES --> SUMMARY
    PROGRESS --> SUMMARY
    CONTEXT --> SUMMARY
```

**Sources:** [tools/compression.py:58-67]()

---

## Three Backup Triggers

The system creates context summaries through three distinct mechanisms, ensuring no work is lost regardless of how the session ends.

### Backup Trigger Architecture

```mermaid
stateDiagram-v2
    [*] --> AgentRunning: Start Execution
    
    state AgentRunning {
        [*] --> CheckIteration
        
        CheckIteration --> AutoBackup: iteration % 50 == 0
        CheckIteration --> Continue: Not backup iteration
        
        AutoBackup --> SaveSummary: compress_context_impl()<br/>keep_recent=len(messages)
        SaveSummary --> Continue: Resume work
        
        Continue --> APICall: Normal execution
        APICall --> CheckIteration: Next iteration
    }
    
    AgentRunning --> ManualInterrupt: User presses Ctrl+C
    AgentRunning --> MaxIterations: iteration >= 300
    AgentRunning --> TaskComplete: No tool_calls
    
    ManualInterrupt --> SaveInterrupt: compress_context_impl()<br/>keep_recent=len(messages)
    MaxIterations --> SaveFinal: compress_context_impl()<br/>keep_recent=len(messages)
    
    SaveInterrupt --> [*]: Exit with recovery info
    SaveFinal --> [*]: Exit with recovery info
    TaskComplete --> [*]: Exit success
```

**Sources:** [kimi-writer.py:264-277](), [kimi-writer.py:486-502](), [kimi-writer.py:509-529]()

### 1. Auto-Backup (Periodic)

**Trigger Condition:** Every 50 iterations

**Implementation:** [kimi-writer.py:264-277]()

```python
if iteration % BACKUP_INTERVAL == 0:  # BACKUP_INTERVAL = 50
    compress_context_impl(
        messages=messages,
        client=client,
        model=MODEL_NAME,
        keep_recent=len(messages)  # Keep all messages, just save summary
    )
```

**Key Characteristics:**
- Non-destructive: Does not compress the message history
- Sets `keep_recent=len(messages)` to preserve all messages
- Only creates a snapshot for recovery purposes
- Continues execution immediately after saving

**Console Output:**
```
💾 Auto-backup (iteration 50)...
✓ Backup saved: .context_summary_20250107_143022.md
```

**Sources:** [kimi-writer.py:34](), [kimi-writer.py:264-277]()

### 2. Manual Backup (Interruption)

**Trigger Condition:** User presses `Ctrl+C`

**Implementation:** [kimi-writer.py:486-502]()

```python
except KeyboardInterrupt:
    print("\n\n⚠️  Interrupted by user. Saving context...")
    compression_result = compress_context_impl(
        messages=messages,
        client=client,
        model=MODEL_NAME,
        keep_recent=len(messages)
    )
    if compression_result.get("summary_file"):
        print(f"✓ Context saved to: {compression_result['summary_file']}")
        print(f"\nTo resume, run:")
        print(f"  python kimi-writer.py --recover {compression_result['summary_file']}")
    sys.exit(0)
```

**Key Characteristics:**
- Catches `KeyboardInterrupt` exception
- Saves complete context before exiting
- Provides explicit recovery command to user
- Graceful shutdown with full state preservation

**Console Output:**
```
⚠️  Interrupted by user. Saving context...
✓ Context saved to: output/my_novel/.context_summary_20250107_143500.md

To resume, run:
  python kimi-writer.py --recover output/my_novel/.context_summary_20250107_143500.md
```

**Sources:** [kimi-writer.py:486-502]()

### 3. Final Backup (Max Iterations)

**Trigger Condition:** Reaching maximum iterations (300)

**Implementation:** [kimi-writer.py:509-529]()

```python
if iteration >= MAX_ITERATIONS:
    print("\n⚠️  MAX ITERATIONS REACHED")
    print("Saving final context...")
    
    compression_result = compress_context_impl(
        messages=messages,
        client=client,
        model=MODEL_NAME,
        keep_recent=len(messages)
    )
```

**Key Characteristics:**
- Automatic save when loop terminates
- Preserves all message history
- Provides recovery instructions
- Indicates task is incomplete and needs continuation

**Console Output:**
```
⚠️  MAX ITERATIONS REACHED
Reached maximum of 300 iterations.
Saving final context...
✓ Context saved to: output/my_novel/.context_summary_20250107_153000.md

To resume, run:
  python kimi-writer.py --recover output/my_novel/.context_summary_20250107_153000.md
```

**Sources:** [kimi-writer.py:30](), [kimi-writer.py:509-529]()

---

## Recovery Process Flow

### Loading Context from File

**Function:** `load_context_from_file()`

**Location:** [kimi-writer.py:37-54]()

```mermaid
flowchart LR
    INPUT["File Path Argument<br/>--recover flag"]
    LOAD["load_context_from_file()<br/>kimi-writer.py:37-54"]
    READ["Read file with UTF-8 encoding"]
    VALIDATE{File exists<br/>and readable?}
    SUCCESS["Return file content<br/>as string"]
    ERROR["Print error<br/>sys.exit(1)"]
    
    INPUT --> LOAD
    LOAD --> READ
    READ --> VALIDATE
    VALIDATE -->|Yes| SUCCESS
    VALIDATE -->|No| ERROR
```

The function performs minimal processing:
1. Opens file with UTF-8 encoding
2. Reads entire content into memory
3. Returns raw content as string
4. No parsing or validation of summary structure

**Sources:** [kimi-writer.py:37-54]()

### Command-Line Argument Handling

**Function:** `get_user_input()`

**Location:** [kimi-writer.py:57-116]()

The recovery flag is handled through `argparse`:

```python
parser.add_argument(
    '--recover',
    type=str,
    help='Path to a context summary file to continue from'
)
```

Three input modes are supported:

| Mode | Condition | Result |
|------|-----------|--------|
| Recovery | `--recover` flag present | Loads context from file, returns `(context, True)` |
| Inline | Positional argument present | Returns `(prompt, False)` |
| Interactive | No arguments | Prompts user, returns `(prompt, False)` |

**Sources:** [kimi-writer.py:82-93]()

### Message History Reconstruction

**Recovery Mode Message Injection:** [kimi-writer.py:204-209]()

```mermaid
sequenceDiagram
    participant User
    participant CLI as get_user_input()
    participant Main as main()
    participant History as messages[]
    participant API as OpenAI Client
    
    User->>CLI: --recover file.md
    CLI->>CLI: load_context_from_file()
    CLI->>Main: Return (context, True)
    
    Main->>History: Add system prompt
    
    alt Recovery Mode
        Main->>History: Add special user message:<br/>[RECOVERED CONTEXT]<br/>...summary...<br/>[END RECOVERED CONTEXT]<br/>Continue from here
        Note over Main: is_recovery = True
    else Fresh Start
        Main->>History: Add user prompt
        Note over Main: is_recovery = False
    end
    
    Main->>API: Begin agentic loop
```

**Special Message Format:**

```python
if is_recovery:
    messages.append({
        "role": "user",
        "content": f"[RECOVERED CONTEXT]\n\n{user_prompt}\n\n[END RECOVERED CONTEXT]\n\nPlease continue the work from where we left off."
    })
```

The recovered context is wrapped with special markers:
- `[RECOVERED CONTEXT]` signals to the AI this is historical data
- `[END RECOVERED CONTEXT]` marks the end of the summary
- Explicit instruction: "Please continue the work from where we left off"

**Sources:** [kimi-writer.py:199-215]()

### Continuation Behavior

Once recovery context is loaded, execution proceeds identically to a fresh start:

1. Same message history structure (system + user message)
2. Same agentic loop with 300 iteration limit
3. Same token monitoring and compression thresholds
4. Same tool access and execution

The AI model interprets the recovered context and decides how to continue based on:
- Task completion status in the summary
- Files already created (listed in summary)
- Next logical steps (inferred from progress)

**Sources:** [kimi-writer.py:230-359]()

---

## Using Recovery Mode

### Finding Context Summary Files

Context summaries are stored in the project directory created by the `create_project` tool. To find them:

```bash
# List all context summaries in a project
ls -lha output/my_project/.context_summary_*.md

# Find the most recent summary
ls -t output/my_project/.context_summary_*.md | head -1

# View summary metadata
head -20 output/my_project/.context_summary_20250107_143022.md
```

**Project Directory Structure:**

```
output/
└── my_novel/
    ├── chapter_01.md              # Generated content
    ├── chapter_02.md
    ├── chapter_03.md
    ├── .context_summary_20250107_140000.md  # Auto-backup (iteration 50)
    ├── .context_summary_20250107_143000.md  # Auto-backup (iteration 100)
    └── .context_summary_20250107_150000.md  # Manual backup (Ctrl+C)
```

**Sources:** [tools/compression.py:125-132](), [tools/project.py:22-49]()

### Recovery Command Syntax

**Basic Recovery:**
```bash
python kimi-writer.py --recover output/my_project/.context_summary_20250107_143022.md
```

**With uv:**
```bash
uv run kimi-writer.py --recover output/my_project/.context_summary_20250107_143022.md
```

**Relative vs. Absolute Paths:**
Both work identically:
```bash
# Relative path (from project root)
python kimi-writer.py --recover output/my_novel/.context_summary_20250107_143022.md

# Absolute path
python kimi-writer.py --recover /home/user/kimi-writer/output/my_novel/.context_summary_20250107_143022.md
```

**Sources:** [kimi-writer.py:82-86](), [README.md:78-84]()

### Recovery Mode Indicators

When recovery mode is active, the console displays:

```
✓ Loaded context from: output/my_project/.context_summary_20250107_143022.md

🔄 Recovery mode: Continuing from previous context
```

The agent then begins execution with the recovered state.

**Sources:** [kimi-writer.py:50](), [kimi-writer.py:209]()

---

## Best Practices

### Choosing the Right Summary File

**Decision Matrix:**

| Scenario | Recommended Summary | Reasoning |
|----------|-------------------|-----------|
| Recent interruption (Ctrl+C) | Most recent file | Contains latest state |
| Max iterations reached | The final backup file | Captures complete work |
| Rolling back progress | Earlier timestamp | Revert to known good state |
| Testing changes | Specific auto-backup | Consistent starting point |

**Finding the latest summary:**
```bash
ls -t output/my_project/.context_summary_*.md | head -1
```

**Sources:** [kimi-writer.py:264-277](), [kimi-writer.py:486-502]()

### Recovery Workflow Diagram

```mermaid
flowchart TD
    START["Long-Running Task<br/>Started"]
    WORK["Agent Working<br/>Files Being Created"]
    
    INTERRUPT{Session<br/>Interrupted?}
    
    AUTO["Auto-Backup Triggered<br/>Every 50 iterations"]
    MANUAL["Manual Backup<br/>User presses Ctrl+C"]
    MAXITER["Max Iterations<br/>300 reached"]
    
    SUMMARY["Context Summary Created<br/>.context_summary_YYYYMMDD_HHMMSS.md"]
    
    FIND["Locate Summary File<br/>ls output/project/.context*"]
    RECOVER["Run Recovery Command<br/>--recover flag"]
    CONTINUE["Agent Continues<br/>From Saved State"]
    
    START --> WORK
    WORK --> INTERRUPT
    
    INTERRUPT -->|Every 50 iter| AUTO
    INTERRUPT -->|Ctrl+C| MANUAL
    INTERRUPT -->|300 iter| MAXITER
    INTERRUPT -->|No| WORK
    
    AUTO --> SUMMARY
    MANUAL --> SUMMARY
    MAXITER --> SUMMARY
    
    SUMMARY --> FIND
    FIND --> RECOVER
    RECOVER --> CONTINUE
    CONTINUE --> WORK
```

**Sources:** [kimi-writer.py:230-529]()

### Multiple Recovery Cycles

Recovery can be chained indefinitely:

```bash
# Initial work
python kimi-writer.py "Write a 20-chapter novel"
# ... (interrupted at iteration 100)
# Creates: .context_summary_20250107_140000.md

# First recovery
python kimi-writer.py --recover output/novel/.context_summary_20250107_140000.md
# ... (interrupted at iteration 200)  
# Creates: .context_summary_20250107_143000.md

# Second recovery
python kimi-writer.py --recover output/novel/.context_summary_20250107_143000.md
# ... (completes at iteration 250)
```

Each recovery session:
- Starts fresh with iteration count at 1
- Can run up to 300 iterations
- Creates its own periodic backups
- Continues from the last known state

**Sources:** [kimi-writer.py:231](), [kimi-writer.py:264-277]()

### Preventing Data Loss

**Strategies:**

1. **Rely on Auto-Backups:** The system automatically saves every 50 iterations
2. **Manual Checkpoints:** Press Ctrl+C at important milestones to create backups
3. **Keep Old Summaries:** Don't delete previous summaries until work is complete
4. **Monitor Progress:** Check the output directory to verify files are being created

**Backup Frequency Trade-offs:**

| Interval | Pros | Cons |
|----------|------|------|
| 50 iterations (current) | Balanced checkpoint frequency | May lose up to 50 iterations of work |
| 25 iterations | Less potential work loss | More frequent API calls for summaries |
| 100 iterations | Fewer backups | Higher risk of significant work loss |

The `BACKUP_INTERVAL` constant can be modified in [kimi-writer.py:34]() to adjust this trade-off.

**Sources:** [kimi-writer.py:34](), [kimi-writer.py:264-277]()

---

## Technical Details

### Token Impact of Recovery

When context is recovered, it is added as a user message. This has token implications:

**Fresh Start:**
```
messages = [
    {"role": "system", "content": "..."},      # ~500 tokens
    {"role": "user", "content": "Write novel"} # ~20 tokens
]
Total: ~520 tokens
```

**Recovery Start:**
```
messages = [
    {"role": "system", "content": "..."},                    # ~500 tokens
    {"role": "user", "content": "[RECOVERED CONTEXT]..."}    # ~2000 tokens (summary)
]
Total: ~2500 tokens
```

The recovered summary is more token-expensive than the original prompt, but far less expensive than the full uncompressed message history (which could be 50,000+ tokens).

**Sources:** [kimi-writer.py:204-209](), [tools/compression.py:110-111]()

### Summary Generation API Call

The `compress_context_impl()` function makes its own API call to generate summaries:

**API Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `MODEL_NAME` (kimi-k2-thinking) | Same model as main agent |
| `temperature` | 0.7 | Balanced between consistency and creativity |
| `max_tokens` | 4096 | Sufficient for comprehensive summary |
| `messages` | System + summarization prompt | Specialized summarization task |

**Call Location:** [tools/compression.py:104-112]()

This is separate from the main agentic loop and does not count toward the 300 iteration limit.

**Sources:** [tools/compression.py:104-112]()

### Error Handling in Recovery

**File Loading Errors:**

```python
try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
except Exception as e:
    print(f"✗ Error loading context file: {e}")
    sys.exit(1)
```

The system exits immediately if the recovery file cannot be loaded. No fallback to interactive mode is attempted.

**Compression Errors During Backup:**

```python
except Exception as e:
    return {
        "compressed_messages": messages,
        "summary_file": None,
        "tokens_saved": 0,
        "message": f"Error during compression: {str(e)}"
    }
```

If backup creation fails:
- Original message history is preserved
- Agent continues execution
- Warning is displayed but not fatal

**Sources:** [kimi-writer.py:52-54](), [tools/compression.py:116-122]()

### Interaction with Context Compression

Recovery mode and automatic context compression are independent systems that can interact:

1. **Recovery loads summary** → Agent starts with compressed context
2. **Agent continues working** → New messages accumulate
3. **Token threshold reached** → Automatic compression triggered
4. **Compression creates new summary** → Further recovery point created

This creates a layered recovery system where each compression point serves as a potential recovery checkpoint.

**Sources:** [kimi-writer.py:241-258](), [tools/compression.py:12-173]()

---

## Troubleshooting Recovery Issues

### "Error loading context file"

**Causes:**
- File path is incorrect
- File has been deleted or moved
- Permission issues reading the file
- Invalid UTF-8 encoding in file

**Resolution:**
```bash
# Verify file exists
ls -l output/my_project/.context_summary_20250107_143022.md

# Check file permissions
chmod 644 output/my_project/.context_summary_20250107_143022.md

# Verify file is readable
cat output/my_project/.context_summary_20250107_143022.md
```

**Sources:** [kimi-writer.py:47-54]()

### Recovery Starts But Agent Seems Confused

**Potential Causes:**
- Summary file is truncated or incomplete
- Summary lacks critical context (file names, progress details)
- Recovered from very old backup (project state has changed)

**Resolution:**
- Use a more recent summary file
- Check summary file manually to verify it contains complete information
- If necessary, start fresh and incorporate manual notes about desired changes

**Sources:** [tools/compression.py:58-67](), [tools/compression.py:135-141]()

### "Backup failed" Warning During Auto-Backup

**Non-Fatal Issue:** Agent continues execution but backups may not be created

**Possible Causes:**
- Disk space issues
- Permission problems writing to project directory
- API errors during summarization

**Resolution:**
```bash
# Check disk space
df -h

# Verify write permissions
ls -ld output/my_project/

# Manually trigger backup via Ctrl+C to test
```

**Sources:** [kimi-writer.py:275-277]()

---

# Page: Monitoring and Debugging

# Monitoring and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- kimi-writer.py

</details>



This document describes the real-time monitoring and debugging features built into the Kimi Writing Agent. These features provide visibility into the agent's operation, enabling users to track progress, understand decision-making, and troubleshoot issues during long-running tasks.

For information about configuring the agent and starting it, see [Getting Started](#2). For details on the recovery system, see [Recovery Mode Deep Dive](#8.1). For the underlying execution architecture, see [Main Execution Loop](#4.1).

## Purpose and Scope

The Kimi Writing Agent provides comprehensive monitoring capabilities through:
- **Real-time streaming** of reasoning, content generation, and tool execution
- **Token usage tracking** with automatic threshold warnings
- **Iteration progress** with visual indicators
- **Graceful interruption** with context preservation
- **Debug-friendly output** for troubleshooting agent behavior

All monitoring is implemented as streaming output to stdout, with no separate logging infrastructure required.

**Sources:** [README.md:159-174](), [kimi-writer.py:231-390]()

## Iteration Counter

### Display Format

The agent displays its current iteration at the start of each cycle:

```
────────────────────────────────────────────────────────────
Iteration 15/300
────────────────────────────────────────────────────────────
```

This counter provides immediate feedback on:
- Current iteration number (1-indexed)
- Maximum iteration limit (300)
- Overall progress through the task

### Implementation

The iteration counter is displayed at [kimi-writer.py:232-234]():

```python
print(f"\n{'─' * 60}")
print(f"Iteration {iteration}/{MAX_ITERATIONS}")
print(f"{'─' * 60}")
```

The counter is incremented in the main loop at [kimi-writer.py:231]() with `for iteration in range(1, MAX_ITERATIONS + 1)`.

**Sources:** [kimi-writer.py:231-234](), [kimi-writer.py:30]() (MAX_ITERATIONS constant)

## Token Usage Monitoring

### Display Format

Token usage is displayed before each API call:

```
📊 Current tokens: 45,234/200,000 (22.6%)
```

When approaching the compression threshold:

```
⚠️  Approaching token limit! Compressing context...
✓ Context compressed successfully
✓ Estimated tokens saved: ~23,456
📊 New token count: 21,778/200,000
```

### Token Estimation Process

The system estimates token count by calling `estimate_token_count()` from [utils.py]() before each iteration:

| Step | Action | Implementation |
|------|--------|----------------|
| 1 | Convert messages to API format | [kimi-writer.py:238]() |
| 2 | Call Moonshot tokenization endpoint | [utils.py]() `estimate_token_count()` |
| 3 | Display formatted count with percentage | [kimi-writer.py:239]() |
| 4 | Check against threshold (180K) | [kimi-writer.py:242]() |
| 5 | Trigger compression if needed | [kimi-writer.py:244-258]() |

### Automatic Compression Triggering

```mermaid
flowchart TD
    Start["Start Iteration"] --> Estimate["estimate_token_count()"]
    Estimate --> Display["Display token count<br/>with percentage"]
    Display --> Check{"tokens >= 180,000?"}
    Check -->|"No"| Continue["Continue to API call"]
    Check -->|"Yes"| Warn["Print warning:<br/>⚠️ Approaching token limit"]
    Warn --> Compress["compress_context_impl()"]
    Compress --> Update["Update messages array"]
    Update --> Recount["Re-estimate token count"]
    Recount --> ShowNew["Display new token count"]
    ShowNew --> Continue
    Continue --> API["Call API"]
    
    style Check fill:#fff,stroke:#333,stroke-width:2px
    style Compress fill:#fff,stroke:#333,stroke-width:2px
```

**Diagram: Token Monitoring and Auto-Compression Flow**

The compression threshold is set at 90% of the 200K token limit to provide a safety margin before hitting the hard limit.

**Sources:** [kimi-writer.py:237-262](), [kimi-writer.py:32]() (COMPRESSION_THRESHOLD constant), [utils.py]() (estimate_token_count function)

## Streaming Response Display

### Three-Channel Architecture

The agent processes streaming responses through three separate display channels:

```mermaid
flowchart LR
    API["API Stream<br/>client.chat.completions.create()"] --> Process["Stream Processing Loop"]
    
    Process --> Reasoning["reasoning_content<br/>delta"]
    Process --> Content["content<br/>delta"]
    Process --> Tools["tool_calls<br/>delta"]
    
    Reasoning --> ReasoningDisplay["🧠 Reasoning Section<br/>==== header ====<br/>Live text stream<br/>==== footer ===="]
    Content --> ContentDisplay["💬 Response Section<br/>---- header ----<br/>Live text stream<br/>---- footer ----"]
    Tools --> ToolsDisplay["🔧 Tool Call Section<br/>Progress indicator<br/>Character/word count"]
    
    ReasoningDisplay --> Accumulate["Accumulate in<br/>reasoning_content"]
    ContentDisplay --> Accumulate2["Accumulate in<br/>content_text"]
    ToolsDisplay --> Accumulate3["Accumulate in<br/>tool_calls_data"]
    
    Accumulate --> Reconstruct["Reconstruct<br/>Message Object"]
    Accumulate2 --> Reconstruct
    Accumulate3 --> Reconstruct
    
    style Process fill:#fff,stroke:#333,stroke-width:2px
    style Reconstruct fill:#fff,stroke:#333,stroke-width:2px
```

**Diagram: Streaming Response Processing Architecture**

**Sources:** [kimi-writer.py:292-390]()

### Reasoning Content Display

The reasoning stream shows the agent's internal thought process:

```
============================================================
🧠 Reasoning (Iteration 15)
============================================================
I need to write the next chapter of the novel. Based on the 
previous chapters, the protagonist has just discovered...
[continues streaming in real-time]
============================================================
```

Implementation at [kimi-writer.py:318-326]():
- Header printed on first reasoning delta
- Content streamed with `print(delta.reasoning_content, end="", flush=True)`
- Accumulated in `reasoning_content` variable
- Preserved in message object with `reasoning_content` field

### Regular Content Display

Standard assistant responses are displayed in a separate section:

```
💬 Response:
------------------------------------------------------------
I'll write chapter 5 now, focusing on the protagonist's...
[continues streaming]
------------------------------------------------------------
```

Implementation at [kimi-writer.py:329-340]():
- Automatically closes reasoning section if open
- Header printed on first content delta
- Content streamed character-by-character
- Accumulated in `content_text` variable

### Tool Call Progress Indicator

For tool calls with large arguments (like `write_file` with full chapter content):

```
🔧 Preparing tool call: write_file
────────────────────────────────────────────────────────────
💬 Generating arguments... 12,500 characters (~2,500 words)
✓ Tool call complete
────────────────────────────────────────────────────────────
```

The progress indicator updates every 500 characters at [kimi-writer.py:376-380]():

```python
if tc["chars_received"] % 500 == 0 or tc["chars_received"] < 100:
    words = tc["chars_received"] // 5
    print(f"\r💬 Generating arguments... {tc['chars_received']:,} characters (~{words:,} words)", 
          end="", flush=True)
```

This provides feedback during long content generation, preventing the appearance of a frozen system.

**Sources:** [kimi-writer.py:343-390]()

## Auto-Backup Monitoring

### Periodic Backup Display

Every 50 iterations, the system automatically saves a context summary:

```
💾 Auto-backup (iteration 50)...
✓ Backup saved: .context_summary_20250107_143022.md
```

This happens at [kimi-writer.py:264-277]():

```python
if iteration % BACKUP_INTERVAL == 0:
    print(f"💾 Auto-backup (iteration {iteration})...")
    try:
        compression_result = compress_context_impl(
            messages=messages,
            client=client,
            model=MODEL_NAME,
            keep_recent=len(messages)
        )
        if compression_result.get("summary_file"):
            print(f"✓ Backup saved: {os.path.basename(compression_result['summary_file'])}\n")
    except Exception as e:
        print(f"⚠️  Warning: Backup failed: {e}\n")
```

### Backup Frequency Configuration

| Constant | Value | Location | Purpose |
|----------|-------|----------|---------|
| `BACKUP_INTERVAL` | 50 | [kimi-writer.py:34]() | Iterations between auto-backups |
| Check condition | `iteration % BACKUP_INTERVAL == 0` | [kimi-writer.py:265]() | Modulo check for backup trigger |

**Sources:** [kimi-writer.py:264-277](), [kimi-writer.py:34]()

## Tool Execution Monitoring

### Tool Call Summary

After streaming completes, the system displays which tools the agent decided to call:

```
🔧 Model decided to call 2 tool(s):

  → write_file
    Arguments: {
          "filename": "chapter_05.md",
          "content": "# Chapter 5: The Discovery\n\n...",
          "mode": "create"
    }
    ✓ File written successfully: output/my_novel/chapter_05.md

  → write_file
    Arguments: {
          "filename": "chapter_06.md",
          "content": "# Chapter 6: Revelations\n\n...",
          "mode": "create"
    }
    ✓ File written successfully: output/my_novel/chapter_06.md
```

### Tool Execution Flow

```mermaid
flowchart TD
    Check{"message.tool_calls<br/>present?"} -->|"No"| Complete["✅ TASK COMPLETED<br/>Exit loop"]
    Check -->|"Yes"| Display["Print tool count<br/>and list"]
    
    Display --> Loop["For each tool_call"]
    Loop --> Parse["Parse function name<br/>and arguments JSON"]
    Parse --> Print["Print tool name<br/>and formatted args"]
    Print --> Lookup["Get implementation<br/>from tool_map"]
    
    Lookup --> Found{"Tool found?"}
    Found -->|"No"| Error["Print error:<br/>Unknown tool"]
    Found -->|"Yes"| Special{"func_name ==<br/>compress_context?"}
    
    Special -->|"Yes"| CompressCall["compress_context_impl()<br/>with extra params"]
    Special -->|"No"| NormalCall["tool_func(**args)"]
    
    CompressCall --> UpdateMsg["Update messages<br/>if compressed"]
    UpdateMsg --> ShowResult
    NormalCall --> ShowResult["Print result<br/>truncate if > 200 chars"]
    Error --> ShowResult
    
    ShowResult --> AddResult["Append tool result<br/>to messages"]
    AddResult --> NextTool{"More tools?"}
    NextTool -->|"Yes"| Loop
    NextTool -->|"No"| Continue["Continue to<br/>next iteration"]
    
    style Check fill:#fff,stroke:#333,stroke-width:2px
    style Special fill:#fff,stroke:#333,stroke-width:2px
```

**Diagram: Tool Execution and Monitoring Flow**

Implementation at [kimi-writer.py:424-484]():
- Checks for presence of `tool_calls` to determine task completion
- Iterates through each tool call
- Parses JSON arguments (with error handling)
- Prints formatted arguments indented by 6 spaces
- Executes tool and displays result (truncated if > 200 characters)
- Special handling for `compress_context` tool which needs extra parameters

**Sources:** [kimi-writer.py:424-484]()

## Graceful Interruption and Debugging

### Keyboard Interrupt Handling

Users can interrupt the agent at any time with `Ctrl+C`. The system catches this and saves context:

```
^C
⚠️  Interrupted by user. Saving context...
✓ Context saved to: output/my_project/.context_summary_20250107_151234.md

To resume, run:
  python kimi-writer.py --recover output/my_project/.context_summary_20250107_151234.md
```

### Interrupt Flow

```mermaid
stateDiagram-v2
    [*] --> Running: Agent executing
    Running --> KeyboardInterrupt: User presses Ctrl+C
    
    KeyboardInterrupt --> Catch: except KeyboardInterrupt
    Catch --> Print: Print warning message
    Print --> Save: compress_context_impl()
    
    Save --> CheckFile: summary_file exists?
    CheckFile --> ShowFile: Print file path
    ShowFile --> ShowCommand: Print recovery command
    ShowCommand --> Exit: sys.exit(0)
    
    CheckFile --> Exit: No file created
    
    Exit --> [*]
    
    note right of Save
        keep_recent=len(messages)
        Saves all current messages
    end note
```

**Diagram: Keyboard Interrupt Handling State Machine**

Implementation at [kimi-writer.py:486-502]():

```python
except KeyboardInterrupt:
    print("\n\n⚠️  Interrupted by user. Saving context...")
    try:
        compression_result = compress_context_impl(
            messages=messages,
            client=client,
            model=MODEL_NAME,
            keep_recent=len(messages)
        )
        if compression_result.get("summary_file"):
            print(f"✓ Context saved to: {compression_result['summary_file']}")
            print(f"\nTo resume, run:")
            print(f"  python kimi-writer.py --recover {compression_result['summary_file']}")
    except:
        pass
    sys.exit(0)
```

**Sources:** [kimi-writer.py:486-502]()

### Error Recovery During Iteration

Non-fatal errors are caught and logged, allowing the agent to continue:

```
✗ Error during iteration 23: Connection timeout
Attempting to continue...
```

Implementation at [kimi-writer.py:504-507]():

```python
except Exception as e:
    print(f"\n✗ Error during iteration {iteration}: {e}")
    print(f"Attempting to continue...\n")
    continue
```

This prevents the entire session from failing due to transient API errors or network issues.

**Sources:** [kimi-writer.py:504-507]()

## Startup Information Display

### Initial Configuration Summary

At startup, the agent displays its configuration:

```
✓ API Key loaded: sk-a...b3f2
✓ Base URL: https://api.moonshot.ai/v1

============================================================
Starting Kimi Writing Agent
============================================================
Model: kimi-k2-thinking
Max iterations: 300
Context limit: 200,000 tokens
Auto-compression at: 180,000 tokens
============================================================
```

### Configuration Display Implementation

```mermaid
flowchart TD
    Start["main() entry"] --> LoadEnv["Load MOONSHOT_API_KEY<br/>from environment"]
    LoadEnv --> CheckKey{"API key exists?"}
    CheckKey -->|"No"| Error["Print error and exit<br/>sys.exit(1)"]
    CheckKey -->|"Yes"| MaskKey["Mask API key<br/>show first 4 and last 4"]
    
    MaskKey --> PrintKey["Print ✓ API Key loaded"]
    PrintKey --> LoadBase["Load MOONSHOT_BASE_URL<br/>or use default"]
    LoadBase --> PrintBase["Print ✓ Base URL"]
    
    PrintBase --> GetInput["get_user_input()"]
    GetInput --> InitMsg["Initialize messages<br/>with system prompt"]
    InitMsg --> Banner["Print startup banner<br/>with configuration"]
    
    Banner --> ShowModel["Show MODEL_NAME"]
    ShowModel --> ShowIter["Show MAX_ITERATIONS"]
    ShowIter --> ShowLimit["Show TOKEN_LIMIT"]
    ShowLimit --> ShowThreshold["Show COMPRESSION_THRESHOLD"]
    
    ShowThreshold --> Loop["Start main loop"]
    
    style CheckKey fill:#fff,stroke:#333,stroke-width:2px
    style Banner fill:#fff,stroke:#333,stroke-width:2px
```

**Diagram: Startup Configuration Display Flow**

Key information displayed:
- **API Key validation** at [kimi-writer.py:184-188]() - masked for security
- **Base URL** at [kimi-writer.py:188]() - shows configured endpoint
- **Configuration banner** at [kimi-writer.py:221-228]() - all operational parameters

**Sources:** [kimi-writer.py:174-228]()

## Maximum Iteration Handling

### Max Iteration Display

When the agent reaches the maximum iteration limit:

```
============================================================
⚠️  MAX ITERATIONS REACHED
============================================================

Reached maximum of 300 iterations.
Saving final context...
✓ Context saved to: output/my_project/.context_summary_20250107_160542.md

To resume, run:
  python kimi-writer.py --recover output/my_project/.context_summary_20250107_160542.md
```

Implementation at [kimi-writer.py:509-529]():
- Checks if loop completed due to max iterations
- Prints warning banner
- Saves complete message history
- Provides recovery command

This ensures work is never lost, even in long-running tasks that exceed the iteration limit.

**Sources:** [kimi-writer.py:509-529]()

## Debugging Tips and Best Practices

### Interpreting Reasoning Content

The reasoning stream provides insight into:
- **Task decomposition**: How the agent breaks down the writing task
- **Tool selection**: Why specific tools are chosen
- **Content planning**: Story structure and chapter organization
- **Error recovery**: How the agent handles and adapts to issues

### Monitoring Token Growth

Watch for patterns that indicate excessive token usage:
- Rapid token growth between iterations (> 5,000 tokens/iteration)
- Multiple compression cycles in short succession
- Token percentage climbing above 80% before compression

### Tool Call Analysis

Examine tool calls for:
- **Correct project setup**: First call should typically be `create_project`
- **File writing patterns**: Files created before appended to
- **Compression frequency**: Triggered only when necessary

### Common Monitoring Patterns

| Pattern | Meaning | Action |
|---------|---------|--------|
| High reasoning, low content | Agent planning extensively | Normal; wait for execution |
| Repeated similar tool calls | Agent may be stuck | Consider interrupting and recovering |
| Frequent compression | Task may be too complex | Consider breaking into smaller tasks |
| No tool calls | Agent confused or complete | Check reasoning for completion signal |

**Sources:** [kimi-writer.py:1-534](), [README.md:159-208]()

## Related Monitoring Systems

For additional context on monitoring-adjacent functionality:

- **Recovery system details**: See [Recovery Mode Deep Dive](#8.1) for context summary structure
- **Token management internals**: See [Token Estimation](#6.3) for API integration details
- **Tool execution**: See [Tools Reference](#5) for individual tool monitoring behavior
- **Message history**: See [Message History and State Management](#4.2) for state inspection

**Sources:** [README.md:1-251](), [kimi-writer.py:1-534]()

---

# Page: Development and Contributing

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

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- requirements.txt

</details>



This document guides developers through setting up a local development environment for contributing to the Kimi Writing Agent codebase. It covers virtual environment creation, dependency installation, understanding excluded files, and establishing a proper development workflow. For user-facing installation instructions, see [Installation and Dependencies](#2.1). For runtime environment configuration (API keys), see [Environment Configuration](#2.2).

---

## Overview and Prerequisites

The Kimi Writing Agent has a minimal dependency footprint with only three runtime dependencies and no build tools. Development requires:

- Python 3.8 or higher
- Git (for cloning the repository)
- A text editor or IDE
- Access to a Moonshot AI API key for testing

The development environment mirrors the production environment, with no additional development-specific dependencies required.

**Sources:** requirements.txt, .gitignore

---

## Virtual Environment Setup

### Creating a Virtual Environment

Python virtual environments isolate project dependencies from system-wide packages. The project supports multiple virtual environment naming conventions:

```bash
# Using venv (Python standard library)
python -m venv venv

# Alternative names (all recognized by .gitignore)
python -m venv .venv
python -m venv env
python -m venv ENV
python -m venv virtualenv
```

### Activating the Virtual Environment

**Linux/macOS:**
```bash
source venv/bin/activate
```

**Windows (Command Prompt):**
```bash
venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```bash
venv\Scripts\Activate.ps1
```

After activation, your command prompt should display the virtual environment name.

**Sources:** .gitignore:15-20

---

## Installing Dependencies

### Runtime Dependencies

The project requires three packages specified in [requirements.txt:1-3]():

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `openai` | 1.0.0 | Moonshot AI API client interface (OpenAI-compatible) |
| `httpx` | 0.24.0 | HTTP client for API communication |
| `python-dotenv` | 1.0.0 | Environment variable loading from `.env` files |

### Installation Methods

**Using pip (standard):**
```bash
pip install -r requirements.txt
```

**Using uv (faster alternative):**
```bash
uv pip install -r requirements.txt
```

**Verifying installation:**
```bash
pip list | grep -E "(openai|httpx|python-dotenv)"
```

### Dependency Graph

```mermaid
graph TB
    subgraph "requirements.txt"
        REQ["requirements.txt"]
    end
    
    subgraph "Direct Dependencies"
        OPENAI["openai>=1.0.0"]
        HTTPX["httpx>=0.24.0"]
        DOTENV["python-dotenv>=1.0.0"]
    end
    
    subgraph "Usage in Codebase"
        CLIENT["OpenAI Client<br/>kimi-writer.py:129"]
        HTTP["HTTP Transport<br/>API Communication"]
        ENV["Environment Loading<br/>kimi-writer.py:76-83"]
    end
    
    subgraph "Runtime Features"
        API["Moonshot AI Integration"]
        CONFIG["Configuration Management"]
        TOKEN["Token Estimation<br/>utils.py:151-169"]
        COMPRESS["Context Compression<br/>tools/compression.py:49-71"]
    end
    
    REQ --> OPENAI
    REQ --> HTTPX
    REQ --> DOTENV
    
    OPENAI --> CLIENT
    HTTPX --> HTTP
    DOTENV --> ENV
    
    CLIENT --> API
    HTTP --> API
    ENV --> CONFIG
    
    API --> TOKEN
    API --> COMPRESS
```

**Diagram:** Direct dependencies from requirements.txt and their usage paths through the codebase

**Sources:** requirements.txt, kimi-writer.py:129-131, kimi-writer.py:76-83, utils.py:151-169, tools/compression.py:49-71

---

## Understanding .gitignore Patterns

The [.gitignore:1-44]() file defines files and directories excluded from version control. Understanding these patterns is critical for maintaining a clean development environment.

### .gitignore Categories

```mermaid
graph LR
    subgraph "Environment Variables"
        ENV1[".env"]
        ENV2[".env.local"]
    end
    
    subgraph "Python Artifacts"
        PYCACHE["__pycache__/"]
        PYC["*.pyc, *.pyo, *.pyd"]
        PYCLASS["*.py[cod]"]
        SO["*.so"]
    end
    
    subgraph "Virtual Environments"
        VENV["venv/"]
        VENV2[".venv/"]
        ENV3["env/, ENV/"]
        VIRT["virtualenv/"]
    end
    
    subgraph "IDE Configuration"
        VSC[".vscode/"]
        IDEA[".idea/"]
        SWAP["*.swp, *.swo"]
        SUBL["*.sublime-*"]
    end
    
    subgraph "Generated Content"
        OUTPUT["output/"]
        CONTEXT[".context_summary_*.md"]
    end
    
    subgraph "System Files"
        DS[".DS_Store"]
        THUMB["Thumbs.db"]
        BAK["*.bak, *.tmp"]
        LOG["*.log"]
    end
    
    ENV1 -.->|"Contains API keys"| SECURITY["Security-sensitive"]
    ENV2 -.->|"Contains API keys"| SECURITY
    
    OUTPUT -.->|"AI-generated files"| DYNAMIC["Dynamic content"]
    CONTEXT -.->|"Recovery backups"| DYNAMIC
    
    PYCACHE -.->|"Compiled bytecode"| BUILD["Build artifacts"]
    PYC -.->|"Compiled bytecode"| BUILD
```

**Diagram:** .gitignore file organization by category and security/build classification

### Critical Exclusions Explained

| Pattern | Lines | Purpose | Security Impact |
|---------|-------|---------|-----------------|
| `.env`, `.env.local` | 2-3 | API keys and secrets | **CRITICAL** - Prevents credential leakage |
| `__pycache__/`, `*.pyc` | 6-13 | Python bytecode | Performance - Should be regenerated |
| `venv/`, `.venv/`, etc. | 16-20 | Virtual environments | Size - Contains installed packages |
| `output/` | 31 | AI-generated content | Dynamic - Created by agent execution |
| `.context_summary_*.md` | 43 | Recovery summaries | Temporary - Session-specific backups |

### Development Workflow with .gitignore

**Files you SHOULD commit:**
- Source code (`*.py`)
- Configuration templates (`env.example`)
- Documentation (`README.md`, wiki pages)
- Requirements specification (`requirements.txt`)
- .gitignore itself

**Files you SHOULD NOT commit:**
- Actual API keys (`.env`)
- Virtual environment directories
- IDE-specific settings
- Generated output files
- Python bytecode

**Sources:** .gitignore:1-44

---

## Development Environment Setup Flow

```mermaid
flowchart TD
    START["Developer Clones Repository"]
    
    subgraph "Initial Setup"
        CLONE["git clone repository"]
        CD["cd kimi-writer"]
    end
    
    subgraph "Virtual Environment"
        CREATE["python -m venv venv"]
        ACTIVATE["source venv/bin/activate"]
        VERIFY_VENV["python --version<br/>which python"]
    end
    
    subgraph "Dependencies"
        INSTALL["pip install -r requirements.txt"]
        VERIFY_DEPS["pip list"]
        CHECK_IMPORTS["python -c 'import openai, httpx, dotenv'"]
    end
    
    subgraph "Environment Configuration"
        COPY_ENV["cp env.example .env"]
        EDIT_ENV["Edit .env with API key"]
        VERIFY_ENV["grep MOONSHOT .env"]
    end
    
    subgraph "Validation"
        TEST_RUN["python kimi-writer.py<br/>--help or test prompt"]
        CHECK_OUTPUT["Verify output/ directory creation"]
        READY["Development Environment Ready"]
    end
    
    START --> CLONE
    CLONE --> CD
    CD --> CREATE
    CREATE --> ACTIVATE
    ACTIVATE --> VERIFY_VENV
    
    VERIFY_VENV --> INSTALL
    INSTALL --> VERIFY_DEPS
    VERIFY_DEPS --> CHECK_IMPORTS
    
    CHECK_IMPORTS --> COPY_ENV
    COPY_ENV --> EDIT_ENV
    EDIT_ENV --> VERIFY_ENV
    
    VERIFY_ENV --> TEST_RUN
    TEST_RUN --> CHECK_OUTPUT
    CHECK_OUTPUT --> READY
```

**Diagram:** Complete development environment setup workflow from repository clone to ready state

**Sources:** requirements.txt, .gitignore, env.example (referenced in README)

---

## Project Structure for Developers

Understanding the repository structure helps developers navigate the codebase:

```
kimi-writer/
├── kimi-writer.py          # Main entry point and agentic loop
├── utils.py                # System prompt, tool definitions, utilities
├── requirements.txt        # Python dependencies
├── env.example            # Environment variable template
├── .gitignore            # Version control exclusions
├── README.md             # User documentation
├── LICENSE               # MIT license with attribution
│
├── tools/                # Tool implementations package
│   ├── __init__.py      # Tool registry exports
│   ├── project.py       # create_project_impl
│   ├── writer.py        # write_file_impl
│   └── compression.py   # compress_context_impl
│
├── output/              # Generated content (git-ignored)
│   └── [project_name]/  # Agent-created project folders
│
├── venv/                # Virtual environment (git-ignored)
└── .env                 # API credentials (git-ignored)
```

### Key Files for Development

| File | Purpose | Modification Frequency |
|------|---------|----------------------|
| `kimi-writer.py` | Main loop, API calls, streaming | High - Core logic |
| `utils.py` | System prompt, tool schemas | Medium - Agent behavior |
| `tools/*.py` | Tool implementations | Medium - Capabilities |
| `requirements.txt` | Dependencies | Low - Stable dependencies |
| `.gitignore` | Exclusion patterns | Low - Mature patterns |

**Sources:** Project repository structure, .gitignore

---

## Development Best Practices

### 1. Keep Virtual Environment Active

Always activate the virtual environment before working:
```bash
# Check if activated
which python  # Should point to venv/bin/python

# If not activated
source venv/bin/activate
```

### 2. Verify .gitignore Effectiveness

Before committing, check for accidentally tracked files:
```bash
# List all tracked files
git ls-files

# Check for sensitive patterns
git ls-files | grep -E "\\.env$|output/|\\.pyc$"

# Should return nothing if .gitignore is working
```

### 3. Test with Minimal API Usage

During development, use short prompts to minimize API costs:
```bash
# Test with simple prompt
python kimi-writer.py "Write a single short paragraph about Python"

# Test recovery mode
python kimi-writer.py --recover
```

### 4. Monitor Generated Files

The `output/` directory grows during testing. Clean it periodically:
```bash
# Remove all generated content
rm -rf output/

# Remove only recovery files
rm output/*/.context_summary_*.md
```

### 5. Dependency Updates

When updating dependencies, test thoroughly:
```bash
# Update a specific package
pip install --upgrade openai

# Regenerate requirements if needed
pip freeze | grep -E "(openai|httpx|python-dotenv)" > requirements.txt
```

**Sources:** .gitignore, requirements.txt

---

## Troubleshooting Development Issues

### Virtual Environment Not Found

**Symptom:** `ModuleNotFoundError: No module named 'openai'`

**Solution:**
```bash
# Check if venv is activated
which python

# If not, activate it
source venv/bin/activate

# Reinstall if needed
pip install -r requirements.txt
```

### .env File Not Loading

**Symptom:** `ValueError: MOONSHOT_API_KEY not found in environment`

**Solution:**
```bash
# Verify .env exists
ls -la .env

# Check contents (obscure key)
head .env

# Ensure proper format
cat .env
# Should look like:
# MOONSHOT_API_KEY=sk-...
# MOONSHOT_BASE_URL=https://api.moonshot.ai/v1
```

### Permission Errors on output/

**Symptom:** `PermissionError: [Errno 13] Permission denied: 'output/project_name'`

**Solution:**
```bash
# Fix permissions
chmod -R u+w output/

# Or remove and recreate
rm -rf output/
```

### IDE Not Recognizing Imports

**Symptom:** IDE shows import errors but code runs fine

**Solution:**
- Configure IDE to use `venv/bin/python` as interpreter
- VS Code: Select interpreter with Cmd/Ctrl+Shift+P → "Python: Select Interpreter"
- PyCharm: Settings → Project → Python Interpreter → Add venv

**Sources:** kimi-writer.py:76-83, tools/project.py

---

## Summary

Development environment setup for Kimi Writing Agent requires:

1. **Virtual environment** - Isolates dependencies using `venv/` (excluded by .gitignore)
2. **Three dependencies** - `openai`, `httpx`, `python-dotenv` from requirements.txt
3. **Environment variables** - `.env` file with `MOONSHOT_API_KEY` (excluded by .gitignore)
4. **Clean working directory** - Understanding .gitignore patterns prevents committing sensitive or generated files

The minimal dependency structure and comprehensive .gitignore patterns ensure a clean, secure development environment with low maintenance overhead.

**Sources:** requirements.txt, .gitignore

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE

</details>



This document describes the licensing terms for the Kimi Writing Agent project. The project uses a modified MIT License with an additional attribution requirement for commercial use. This page details the permissions granted, restrictions imposed, and compliance requirements for using this software in both personal and commercial contexts.

For information about setting up the development environment, see [Development Environment Setup](#9.1). For general project information, see [Overview](#1).

---

## License Overview

The Kimi Writing Agent is released under the **MIT License with Attribution Requirement**. This is a permissive open-source license based on the standard MIT License with one additional clause that requires attribution when the software is used commercially.

**Sources:** [LICENSE:1-33]()

---

## License Type and Permissions

The software is licensed under the MIT License, which grants the following permissions without restriction:

| Permission | Description |
|-----------|-------------|
| **Use** | Run the software for any purpose, personal or commercial |
| **Modify** | Make changes to the source code |
| **Copy** | Duplicate the software |
| **Publish** | Share the software publicly |
| **Distribute** | Give copies to others |
| **Sublicense** | Grant these same rights to others |
| **Sell** | Include in commercial products or services |

The only requirement for these permissions is that the copyright notice and permission notice be included in all copies or substantial portions of the Software.

**Sources:** [LICENSE:5-13]()

---

## Copyright Holder

```
Copyright (c) 2025 Pietro Schirano (@Doriandarko)
```

The copyright for the Kimi Writing Agent belongs to Pietro Schirano, who maintains the project under the GitHub username `@Doriandarko`.

**Sources:** [LICENSE:3]()

---

## Attribution Requirement for Commercial Use

The license includes a special attribution requirement that distinguishes it from the standard MIT License. When the software or any derivative works are used in a **commercial product or service**, clear and visible attribution must be provided to the original author.

### When Attribution is Required

```mermaid
flowchart TD
    START["Using Kimi Writer<br/>or derivative work"]
    COMMERCIAL{"Is this for a<br/>commercial product<br/>or service?"}
    ATTRIBUTE["Attribution Required"]
    NO_ATTRIBUTE["No attribution required<br/>(but still include<br/>copyright notice)"]
    
    START --> COMMERCIAL
    COMMERCIAL -->|"Yes"| ATTRIBUTE
    COMMERCIAL -->|"No (personal/research)"| NO_ATTRIBUTE
```

**Commercial use** includes:
- Incorporating the software into a product that is sold
- Using the software to provide a paid service
- Including the software in a commercial SaaS platform
- Bundling the software with commercial offerings

**Sources:** [LICENSE:15-23]()

---

## Attribution Compliance

### Required Attribution Elements

When attribution is required, it must include:

1. **Author's name**: Pietro Schirano (@Doriandarko)
2. **Repository link**: https://github.com/Doriandarko/kimi-writer

### Acceptable Attribution Locations

The license specifies that attribution must be provided in **at least one** of the following locations:

```mermaid
graph TB
    ATTRIBUTION["Clear and Visible<br/>Attribution Required"]
    
    LOC1["Product Documentation<br/>or About Section"]
    LOC2["User Interface<br/>or Credits Section"]
    LOC3["Product Website or<br/>Marketing Materials"]
    
    ATTRIBUTION --> LOC1
    ATTRIBUTION --> LOC2
    ATTRIBUTION --> LOC3
    
    LOC1 --> EXAMPLE1["README.md<br/>User Manual<br/>Help Documentation"]
    LOC2 --> EXAMPLE2["About Dialog<br/>Credits Screen<br/>Settings Page"]
    LOC3 --> EXAMPLE3["Landing Page<br/>Technology Page<br/>Attribution Page"]
```

**Sources:** [LICENSE:18-23]()

---

## Attribution Examples

### Example 1: Documentation Attribution

```markdown
## Credits

This application uses the Kimi Writing Agent by Pietro Schirano (@Doriandarko).
Repository: https://github.com/Doriandarko/kimi-writer
```

### Example 2: User Interface Attribution

```
About → Third-Party Software → Kimi Writing Agent
Created by Pietro Schirano (@Doriandarko)
https://github.com/Doriandarko/kimi-writer
```

### Example 3: Website Footer Attribution

```html
Powered by Kimi Writing Agent by 
<a href="https://github.com/Doriandarko/kimi-writer">
  Pietro Schirano (@Doriandarko)
</a>
```

**Sources:** [LICENSE:18-23]()

---

## License File Location

The license text is stored in the repository root:

```mermaid
graph LR
    ROOT["Repository Root"]
    LICENSE["LICENSE"]
    KIMI["kimi-writer.py"]
    TOOLS["tools/"]
    OUTPUT["output/"]
    ENV["env.example"]
    REQ["requirements.txt"]
    
    ROOT --> LICENSE
    ROOT --> KIMI
    ROOT --> TOOLS
    ROOT --> OUTPUT
    ROOT --> ENV
    ROOT --> REQ
    
    style LICENSE stroke-width:3px
```

The `LICENSE` file is located at the repository root and should be preserved in all distributions of the software.

**Sources:** [LICENSE:1-33]()

---

## Warranty Disclaimer

The software is provided **"AS IS"** without any warranty of any kind. This means:

| Disclaimer Type | Description |
|----------------|-------------|
| **No Express Warranty** | No guarantees about functionality or suitability |
| **No Implied Warranty** | No implied warranty of merchantability or fitness |
| **No Liability** | Authors are not liable for damages arising from use |

The authors and copyright holders are not responsible for:
- Claims arising from the software
- Damages caused by the software
- Other liabilities related to the software

**Sources:** [LICENSE:25-31]()

---

## Compliance Checklist

When using Kimi Writing Agent, ensure the following:

### For All Uses (Personal and Commercial)

- [ ] Include the copyright notice in copies or substantial portions of the software
- [ ] Include the full permission notice in copies or substantial portions of the software
- [ ] Preserve the `LICENSE` file when distributing the software

### Additional Requirements for Commercial Use

- [ ] Provide clear and visible attribution to Pietro Schirano (@Doriandarko)
- [ ] Include a link to https://github.com/Doriandarko/kimi-writer
- [ ] Place attribution in at least one of: documentation, UI/credits, or website/marketing
- [ ] Ensure attribution is easily discoverable by end users

**Sources:** [LICENSE:5-23]()

---

## License Decision Tree

The following diagram helps determine your compliance requirements:

```mermaid
flowchart TD
    START["I want to use<br/>Kimi Writer"]
    
    Q1{"Will I distribute<br/>the software?"}
    Q2{"Is this for<br/>commercial use?"}
    
    INCLUDE["Include copyright notice<br/>and permission notice"]
    PERSONAL["Include copyright notice<br/>and permission notice<br/>(Attribution optional)"]
    COMMERCIAL["Include copyright notice<br/>and permission notice<br/>+ PROVIDE ATTRIBUTION"]
    PRIVATE["Include copyright notice<br/>in internal documentation<br/>(best practice)"]
    
    START --> Q1
    Q1 -->|"Yes"| Q2
    Q1 -->|"No (private use)"| PRIVATE
    
    Q2 -->|"Yes"| COMMERCIAL
    Q2 -->|"No"| PERSONAL
    
    COMMERCIAL --> ATTR_DETAILS["Attribution must include:<br/>• Pietro Schirano (@Doriandarko)<br/>• github.com/Doriandarko/kimi-writer<br/>• Visible in docs, UI, or website"]
```

**Sources:** [LICENSE:1-33]()

---

## Full License Text

The complete license text with all terms and conditions is available in the [LICENSE:1-33]() file at the repository root. All users should review the full text to understand their rights and obligations.

The license consists of:
1. **Standard MIT License terms** (lines 1-13): Base permissions and copyright notice requirement
2. **Attribution requirement clause** (lines 15-23): Additional commercial use requirements
3. **Warranty disclaimer** (lines 25-31): Liability limitations

**Sources:** [LICENSE:1-33]()