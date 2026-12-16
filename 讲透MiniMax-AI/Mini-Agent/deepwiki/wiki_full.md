# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [mini_agent/__init__.py](mini_agent/__init__.py)

</details>



This document provides a high-level introduction to Mini Agent, explaining its purpose, architecture, and key components. It serves as an entry point for understanding the codebase structure and how the major systems interact.

For detailed installation and configuration instructions, see **Getting Started**. For in-depth architectural details, see **Core Architecture**. For information about extending the agent with custom tools, see **Development Guide**.

## What is Mini Agent

**Mini Agent** is a minimal yet professional demonstration project that showcases best practices for building agents using the **MiniMax M2.5** model. It leverages an Anthropic-compatible API to fully support **interleaved thinking**, unlocking the model's powerful reasoning capabilities for long, complex tasks.

The project implements a complete agent execution loop that orchestrates interactions between an LLM provider, a suite of tools for file system and shell operations, and external services through the **Model Context Protocol (MCP)**. It is designed to handle long-running tasks through automatic context summarization and session persistence.

**Sources:** [README.md:1-15](), [mini_agent/agent.py:1-20]()

## System Purpose and Scope

Mini Agent serves two primary purposes:

1.  **Reference Implementation**: Demonstrates production-ready patterns for agent development, including error handling, retry logic, comprehensive logging, and clean separation of concerns.
2.  **Functional Agent**: Provides a working command-line agent that can perform file operations, execute shell commands, access knowledge graphs, search the web, and leverage 15+ professional skills for documents, design, and development tasks.

The system is scoped to support:
*   Single-agent, multi-turn conversations with extended context through automatic summarization.
*   Synchronous tool execution with full result tracking.
*   Multiple entry points (CLI interactive mode, one-shot tasks, and an ACP server for editor integration).
*   Configuration-driven behavior through YAML files and environment variables.

**Sources:** [README.md:5-15](), [mini_agent/config/config-example.yaml:1-30](), [mini_agent/__init__.py:1-17]()

## Key Features

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Complete Agent Loop** | Full request-response cycle with tool execution | `Agent` class in [mini_agent/agent.py:46-52]() |
| **Persistent Memory** | Session notes that survive across conversations | `SessionNoteTool` in [mini_agent/tools/basic/note_tool.py:10-15]() |
| **Context Management** | Automatic summarization when token limits are reached | `Agent._summarize_messages` in [mini_agent/agent.py:388-395]() |
| **MCP Integration** | Native support for Model Context Protocol servers | `MCPToolLoader` in [mini_agent/tools/mcp_loader.py:22-30]() |
| **Claude Skills** | 15+ pre-built professional capabilities | Loaded via [mini_agent/tools/skill_loader.py:15-25]() |
| **Multi-Provider LLM** | Support for Anthropic and OpenAI API formats | `LLMClient` wrapper in [mini_agent/llm.py:343-350]() |
| **Editor Integration** | ACP server for Zed and other compatible editors | [mini_agent/acp/server.py:15-25]() |

**Sources:** [README.md:7-15](), [mini_agent/agent.py:1-500](), [mini_agent/llm.py:1-400]()

## System Architecture Overview

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Entry_Points"
        ["mini_agent.cli:main"] -- "calls" --> ["mini_agent.agent:Agent.run"]
        ["mini_agent.acp.server:main"] -- "calls" --> ["mini_agent.agent:Agent.run"]
    end
    
    subgraph "Core_Agent"
        ["mini_agent.agent:Agent"] -- "uses" --> ["mini_agent.config:Config"]
        ["mini_agent.agent:Agent"] -- "manages" --> ["mini_agent.schema:Message"]
    end
    
    subgraph "LLM_Integration"
        ["mini_agent.llm:LLMClient"] -- "routes_to" --> ["mini_agent.llm:AnthropicClient"]
        ["mini_agent.llm:LLMClient"] -- "routes_to" --> ["mini_agent.llm:OpenAIClient"]
    end
    
    subgraph "Tool_System"
        ["mini_agent.tools.base:Tool"] -- "base_for" --> ["mini_agent.tools.basic"]
        ["mini_agent.tools.mcp_loader:MCPToolLoader"] -- "provides" --> ["mini_agent.tools.base:Tool"]
        ["mini_agent.tools.skill_loader:SkillLoader"] -- "provides" --> ["mini_agent.tools.base:Tool"]
    end
    
    subgraph "External_Services"
        ["mini_agent.llm:AnthropicClient"] -- "HTTPS" --> ["MiniMax_API_Anthropic_Endpoint"]
        ["mini_agent.tools.mcp_loader:MCPToolLoader"] -- "stdio/SSE" --> ["External_MCP_Servers"]
    end
    
    ["mini_agent.agent:Agent"] --> ["mini_agent.llm:LLMClient"]
    ["mini_agent.agent:Agent"] --> ["mini_agent.tools.base:Tool"]
```

**Sources:** [mini_agent/agent.py:46-100](), [mini_agent/llm.py:343-380](), [mini_agent/cli.py:214-230](), [mini_agent/acp/server.py:154-170]()

## Core Components

### Agent Core
The `Agent` class in [mini_agent/agent.py:46-52]() is the central orchestrator. It maintains conversation state, manages tool execution, and coordinates with the LLM provider.

**Key Methods:**
*   `Agent.run()`: The main entry point for processing user messages [mini_agent/agent.py:126-135]().
*   `Agent._run_step()`: A single iteration of the execution loop (LLM call -> Tool execution) [mini_agent/agent.py:202-210]().
*   `Agent._execute_tools()`: Concurrent execution of tool calls requested by the model [mini_agent/agent.py:318-325]().
*   `Agent._summarize_messages()`: Compresses history when `max_context_tokens` is exceeded [mini_agent/agent.py:388-395]().

**Sources:** [mini_agent/agent.py:46-450]()

### LLM Integration Layer

Mini Agent abstracts LLM providers through a unified `LLMClient` class [mini_agent/llm.py:343-350]().

```mermaid
graph LR
    ["mini_agent.agent:Agent"] --> ["mini_agent.llm:LLMClient.generate"]
    
    subgraph "Provider_Routing"
        ["mini_agent.llm:LLMClient.generate"] --> ["mini_agent.llm:LLMProvider.ANTHROPIC"]
        ["mini_agent.llm:LLMClient.generate"] --> ["mini_agent.llm:LLMProvider.OPENAI"]
    end
    
    ["mini_agent.llm:LLMProvider.ANTHROPIC"] --> ["mini_agent.llm:AnthropicClient.generate"]
    ["mini_agent.llm:LLMProvider.OPENAI"] --> ["mini_agent.llm:OpenAIClient.generate"]
    
    ["mini_agent.llm:AnthropicClient.generate"] -- "returns" --> ["mini_agent.schema:LLMResponse"]
    ["mini_agent.llm:OpenAIClient.generate"] -- "returns" --> ["mini_agent.schema:LLMResponse"]
```

**Sources:** [mini_agent/llm.py:343-420](), [mini_agent/schema.py:120-145]()

### Tool System
All tools inherit from the `Tool` base class in [mini_agent/tools/base.py:22-30]().

*   **Basic Tools**: File operations (`ReadTool`, `WriteTool`, `EditTool`) and shell access (`BashTool`) [mini_agent/tools/basic/file_tools.py:10-50]().
*   **Session Note Tool**: Provides persistent memory by reading/writing to a `notes.txt` file in the workspace [mini_agent/tools/basic/note_tool.py:10-40]().
*   **MCP Tools**: Dynamically loaded via the Model Context Protocol, allowing integration with external services like Google Search or Git [mini_agent/tools/mcp_loader.py:22-60]().
*   **Claude Skills**: Professional capabilities loaded from the `skills/` submodule [mini_agent/tools/skill_loader.py:15-40]().

**Sources:** [mini_agent/tools/base.py:1-50](), [mini_agent/tools/mcp_loader.py:1-100](), [mini_agent/tools/skill_loader.py:1-80]()

## Execution Flow

The agent operates in a loop until the task is complete or a limit is reached:

1.  **Input**: Receive user message via CLI or ACP [mini_agent/agent.py:126-130]().
2.  **Context Check**: Count tokens using `tiktoken`; if over limit, trigger `_summarize_messages` [mini_agent/agent.py:388-390]().
3.  **LLM Call**: Send messages to `LLMClient.generate()` [mini_agent/agent.py:214-220]().
4.  **Thinking**: Handle interleaved thinking blocks (M2.5 capability) [mini_agent/agent.py:230-240]().
5.  **Tool Execution**: If the LLM returns `tool_calls`, execute them via `_execute_tools` [mini_agent/agent.py:318-325]().
6.  **Loop**: Append tool results to history and return to step 3 [mini_agent/agent.py:280-290]().
7.  **Termination**: Return final text response to user [mini_agent/agent.py:300-310]().

**Sources:** [mini_agent/agent.py:126-310]()

## Project Structure

```text
mini_agent/
├── agent.py              # Core execution loop and logic
├── cli.py                # Command line interface and REPL
├── config.py             # Hierarchical configuration management
├── llm.py                # Anthropic/OpenAI client wrappers
├── schema.py             # Pydantic models for data structures
├── acp/
│   └── server.py         # Agent Communication Protocol server
├── tools/
│   ├── base.py           # Tool and ToolResult base classes
│   ├── mcp_loader.py     # MCP server integration
│   ├── skill_loader.py   # Claude Skills integration
│   └── basic/            # Standard file/shell/note tools
└── config/
    ├── config-example.yaml
    └── system_prompt.md  # Core agent instructions
```

**Sources:** [mini_agent/]() (directory structure), [pyproject.toml:44-51]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mini_agent/config/mcp-example.json](mini_agent/config/mcp-example.json)
- [mini_agent/tools/bash_tool.py](mini_agent/tools/bash_tool.py)
- [pyproject.toml](pyproject.toml)
- [scripts/setup-config.ps1](scripts/setup-config.ps1)
- [scripts/setup-config.sh](scripts/setup-config.sh)
- [uv.lock](uv.lock)

</details>



This document provides an overview of the initial setup process for Mini Agent, covering prerequisites, installation paths, and the basic workflow to run your first agent task. It serves as an entry point to the detailed setup procedures documented in the child sections.

For comprehensive installation instructions, see [Installation](#2.1). For detailed configuration options, see [Configuration](#2.2). For hands-on examples and workflow guidance, see [First Steps](#2.3).

## Prerequisites

Mini Agent requires the following components to be installed on your system:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.10+ | Runtime environment [pyproject.toml:6]() |
| uv | Latest | Package and environment manager [README.md:64-79]() |
| Git | Any recent version | Required for development mode and skills submodule [README.md:161-162]() |

The system automatically detects the operating system and adapts shell execution accordingly:
- **Windows**: Uses PowerShell via `BashTool` [mini_agent/tools/bash_tool.py:3-7]()
- **Unix/Linux/macOS**: Uses bash shell via `BashTool` [mini_agent/tools/bash_tool.py:3-7]()

Sources: [README.md:64-79](), [mini_agent/tools/bash_tool.py:1-7](), [pyproject.toml:6]()

## Installation Modes Overview

Mini Agent supports two distinct installation modes, each optimized for different use cases. The mode you choose determines how the package is installed and where configuration files are located.

### Installation Mode Comparison

```mermaid
graph TD
    Start["User Decision"]
    
    Start --> QuickMode["Quick Start Mode<br/>(uv tool install)"]
    Start --> DevMode["Development Mode<br/>(git clone + uv sync)"]
    
    QuickMode --> QSetup["Setup Script Execution<br/>setup-config.sh/ps1"]
    DevMode --> DClone["Repository Clone"]
    
    QSetup --> QConfig["Config Location:<br/>~/.mini-agent/config/"]
    DClone --> DSync["uv sync"]
    DSync --> DConfig["Config Location:<br/>./mini_agent/config/"]
    
    QConfig --> QRun["Execution:<br/>mini-agent (global)"]
    DConfig --> DRun["Execution:<br/>uv run mini-agent<br/>OR<br/>python -m mini_agent.cli"]
    
    QRun --> Agent["Agent Runtime"]
    DRun --> Agent
```

**Quick Start Mode** is recommended for users who want to:
- Use Mini Agent as a tool without modifying source code [README.md:83-85]()
- Have automatic configuration setup via `setup-config.sh` [scripts/setup-config.sh:1-17]() or `setup-config.ps1` [scripts/setup-config.ps1:1-27]()
- Run the agent from any directory using the `mini-agent` command [README.md:124-126]()

**Development Mode** is required for users who need to:
- Modify agent behavior or add features [README.md:135-137]()
- Debug the agent execution flow
- Integrate custom tools or LLM providers
- Access the Claude Skills submodule via `git submodule update --init --recursive` [README.md:161-162]()

Sources: [README.md:81-211](), [scripts/setup-config.sh:1-98](), [scripts/setup-config.ps1:1-125]()

## Configuration File Hierarchy

The configuration system uses a priority-based loading mechanism. Configuration files are searched in the following order:

**Configuration File Locations and Priority**

```mermaid
graph TB
    ConfigLoader["ConfigLoader.load()<br/>mini_agent/config.py"]
    
    ConfigLoader --> Check1{"1. Development Config<br/>./mini_agent/config/<br/>config.yaml exists?"}
    
    Check1 -->|Yes| Load1["Load Development Config<br/>Priority: 1 (Highest)"]
    Check1 -->|No| Check2{"2. User Config<br/>~/.mini-agent/config/<br/>config.yaml exists?"}
    
    Check2 -->|Yes| Load2["Load User Config<br/>Priority: 2"]
    Check2 -->|No| Check3{"3. Package Config<br/><package>/mini_agent/config/<br/>config.yaml exists?"}
    
    Check3 -->|Yes| Load3["Load Package Config<br/>Priority: 3 (Lowest)"]
    Check3 -->|No| Error["ConfigError:<br/>No config found"]
    
    Load1 --> ConfigObj["Config Object"]
    Load2 --> ConfigObj
    Load3 --> ConfigObj
    
    ConfigObj --> Files["Loads Related Files:<br/>- system_prompt.md<br/>- mcp.json (if enabled)"]
```

This hierarchy allows local overrides during development while maintaining user-specific settings in production. All configuration files (`config.yaml`, `mcp.json`, `system_prompt.md`) must be located in the same directory.

Sources: [README.md:106-111](), [scripts/setup-config.sh:16-17](), [scripts/setup-config.ps1:27]()

## API Key Configuration

Mini Agent connects to the MiniMax API, which provides two regional platforms:

| Platform | Registration URL | API Base URL | Region |
|----------|-----------------|--------------|--------|
| Global | https://platform.minimax.io | `https://api.minimax.io` | International |
| China | https://platform.minimaxi.com | `https://api.minimaxi.com` | China mainland |

**API Key Setup Process:**

1. Register and log in to the appropriate platform [README.md:54-55]()
2. Navigate to **Account Management > API Keys** [README.md:56]()
3. Click **"Create New Key"** [README.md:57]()
4. Copy and securely store the API key [README.md:58]()
5. Update `config.yaml` with your key and corresponding `api_base` [README.md:115-120]()

The configuration requires these key values in `config.yaml`:

```yaml
api_key: "YOUR_API_KEY_HERE"
api_base: "https://api.minimax.io"  # or https://api.minimaxi.com
model: "MiniMax-M2.5"
```

Sources: [README.md:45-60](), [README.md:115-120]()

## Basic Execution Workflow

Once installed and configured, Mini Agent follows this execution pattern:

**Agent Initialization and Execution Flow**

```mermaid
flowchart TD
    Entry["Entry Point:<br/>mini_agent/cli.py or<br/>mini_agent/acp/server.py"]
    
    Entry --> LoadConfig["ConfigLoader.load()<br/>Loads config.yaml"]
    LoadConfig --> LoadSysPrompt["Load system_prompt.md<br/>from config directory"]
    
    LoadSysPrompt --> InitTools["Initialize Tool Registry"]
    InitTools --> BasicTools["Load Basic Tools:<br/>- ReadTool<br/>- WriteTool<br/>- EditTool<br/>- BashTool<br/>- SessionNoteTool"]
    
    BasicTools --> CheckMCP{"MCP Enabled?<br/>config.tools.enable_mcp"}
    CheckMCP -->|Yes| LoadMCP["MCPToolLoader.load()<br/>Parse mcp.json"]
    CheckMCP -->|No| CheckSkills
    
    LoadMCP --> CheckSkills{"Skills Enabled?<br/>config.tools.enable_skills"}
    CheckSkills -->|Yes| LoadSkills["SkillLoader.load()<br/>From skills/ directory"]
    CheckSkills -->|No| CreateAgent
    
    LoadSkills --> CreateAgent["Agent.__init__()<br/>mini_agent/agent.py"]
    
    CreateAgent --> InitLLM["Initialize LLMClient<br/>mini_agent/llm_wrapper.py<br/>Select AnthropicClient or<br/>OpenAIClient"]
    
    InitLLM --> Ready["Agent Ready<br/>Awaiting User Input"]
    
    Ready --> Execute["Agent.run()<br/>Main execution loop"]
    
    style Entry fill:#e1f5ff
    style CreateAgent fill:#fff4e1
    style Ready fill:#e8f5e9
```

The agent execution begins when the user provides a task through either:
- **CLI Interface**: Interactive mode via `mini-agent` command [pyproject.toml:28]()
- **ACP Server**: Programmatic access via `mini-agent-acp` for editor integration [pyproject.toml:29]()

During execution, the agent maintains a message history, makes LLM API calls, executes tools as needed, and manages context limits through automatic summarization.

Sources: [README.md:122-133](), [README.md:196-206](), [pyproject.toml:27-29]()

## Workspace Directory Concept

The `workspace_dir` configuration parameter defines the root directory for all agent file operations. This serves as:

- The working directory for all `BashTool` command executions [mini_agent/tools/bash_tool.py:225-235]()
- The base path for file operations (read, write, edit)
- The default context for relative file paths in tool calls

When launching the agent via CLI, the workspace can be specified using the `--workspace` flag, overriding the default value [README.md:126]():

```bash
mini-agent --workspace /path/to/project
```

If not specified, the agent uses the configured `workspace_dir`, typically set to `./workspace` in development mode [README.md:188]().

Sources: [README.md:125-127](), [README.md:188](), [mini_agent/tools/bash_tool.py:225-235]()

## Next Steps

After completing the initial setup:

1. **Installation**: Follow detailed instructions in [Installation](#2.1) for your chosen mode.
2. **Configuration**: Review all configuration options in [Configuration](#2.2) and customize as needed.
3. **First Steps**: Walk through practical examples in [First Steps](#2.3) to understand the agent workflow.
4. **Interactive Mode**: Learn about CLI commands and session management in [Interactive Mode](#3.2).
5. **Tool System**: Explore available tools in [Tool System](#5).

For production deployment considerations, see [Production Deployment](#8.1). For development and customization, see [Development Guide](#9).

Sources: [README.md:17-41]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [mini_agent/config/mcp-example.json](mini_agent/config/mcp-example.json)
- [mini_agent/tools/bash_tool.py](mini_agent/tools/bash_tool.py)
- [pyproject.toml](pyproject.toml)
- [scripts/setup-config.ps1](scripts/setup-config.ps1)
- [scripts/setup-config.sh](scripts/setup-config.sh)
- [uv.lock](uv.lock)

</details>



This page provides detailed instructions for installing Mini Agent on your system. Two installation methods are available: **Quick Start Mode** for immediate usage and **Development Mode** for contributors and developers who need to modify code. Both methods leverage `uv`, a high-performance Python package manager.

For configuration of API keys and settings after installation, see [Configuration](#2.2). For running your first task, see [First Steps](#2.3).

---

## Prerequisites

Mini Agent requires Python 3.10 or higher and the `uv` package manager. The `uv` tool is essential for both installation methods as it manages dependencies and Python environments efficiently.

### Installing uv

**macOS, Linux, and WSL:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh

# Restart terminal or reload shell configuration
source ~/.bashrc  # or ~/.zshrc for macOS
```

**Windows (PowerShell):**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

After installation, verify `uv` is available:

```bash
uv --version
```

**Sources:** [uv.lock:1-3](), [pyproject.toml:6-21]()

---

## Installation Methods Overview

The following diagram illustrates the relationship between the two installation paths and the resulting system state.

### Installation Flow and Entity Mapping

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        QS["Quick Start Mode<br/>(Global Tool)"]
        DM["Development Mode<br/>(Local Repository)"]
    end
    
    subgraph "Code_Entity_Space"
        ToolBin["~/.local/bin/mini-agent<br/>(Entry: mini_agent.cli:main)"]
        ACPServer["~/.local/bin/mini-agent-acp<br/>(Entry: mini_agent.acp.server:main)"]
        DevEnv["./.venv/<br/>(uv sync)"]
        ConfigDir["~/.mini-agent/config/<br/>(config.yaml)"]
    end
    
    QS -- "uv tool install" --> ToolBin
    QS -- "uv tool install" --> ACPServer
    QS -- "setup-config.sh" --> ConfigDir
    
    DM -- "git clone" --> DevEnv
    DM -- "uv sync" --> DevEnv
    DM -- "manual copy" --> ConfigDir
    
    style QS stroke-dasharray: 5 5
    style DM stroke-dasharray: 5 5
```

**Sources:** [pyproject.toml:27-29](), [scripts/setup-config.sh:16-17](), [scripts/setup-config.ps1:27-28]()

---

## Quick Start Mode

Quick Start Mode installs Mini Agent as a standalone command-line tool. This method is recommended for users who want to use Mini Agent without managing a local source repository.

### Installation Steps

**Step 1: Install from GitHub**

```bash
uv tool install git+https://github.com/MiniMax-AI/Mini-Agent.git
```

This command performs several actions:
- Downloads the package from the repository.
- Installs dependencies defined in `[project.dependencies]` [pyproject.toml:11-25]().
- Registers the `mini-agent` and `mini-agent-acp` scripts [pyproject.toml:27-29]().

**Step 2: Run Setup Script**

The setup script automates the creation of the configuration directory and template files.

**macOS/Linux:**

```bash
curl -fsSL https://raw.githubusercontent.com/MiniMax-AI/Mini-Agent/main/scripts/setup-config.sh | bash
```

**Windows (PowerShell):**

```powershell
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/MiniMax-AI/Mini-Agent/main/scripts/setup-config.ps1" -OutFile "$env:TEMP\setup-config.ps1"
powershell -ExecutionPolicy Bypass -File "$env:TEMP\setup-config.ps1"
```

### Setup Script Logic

The scripts `setup-config.sh` and `setup-config.ps1` share a unified logic for environment preparation:

1.  **Directory Creation**: Defines `CONFIG_DIR` as `$HOME/.mini-agent/config` [scripts/setup-config.sh:16]() or `$env:USERPROFILE\.mini-agent\config` [scripts/setup-config.ps1:27]().
2.  **Backup**: If the directory exists, it creates a timestamped backup (e.g., `config.backup.20231027_120000`) [scripts/setup-config.sh:27-31](), [scripts/setup-config.ps1:37-44]().
3.  **Template Retrieval**: Downloads `config-example.yaml`, `mcp-example.json`, and `system_prompt.md` from the GitHub `main` branch [scripts/setup-config.sh:41-61](), [scripts/setup-config.ps1:54-87]().
4.  **Finalization**: Renames `config-example.yaml` to `config.yaml` for immediate use.

**Sources:** [scripts/setup-config.sh:1-98](), [scripts/setup-config.ps1:1-125]()

---

## Development Mode

Development Mode is designed for engineers extending the agent's capabilities, such as adding new tools in `mini_agent/tools/` or modifying the core loop.

### Installation Steps

**Step 1: Clone and Initialize**

```bash
git clone https://github.com/MiniMax-AI/Mini-Agent.git
cd Mini-Agent
# Initialize Claude Skills submodule
git submodule update --init --recursive
```

The `skills/` directory is integrated as package data [pyproject.toml:50-51]().

**Step 2: Synchronize Environment**

```bash
uv sync --all-extras
```

This command processes the `[dependency-groups]` and `[project.optional-dependencies]` [pyproject.toml:31-35, 65-70]() to install:
- Core runtime dependencies.
- Development tools like `pytest`, `pytest-asyncio`, and `pytest-cov`.

**Step 3: Local Configuration**

Developers can place configuration files directly within the package for testing:

```bash
cp mini_agent/config/config-example.yaml mini_agent/config/config.yaml
```

### Development Environment Architecture

```mermaid
graph TD
    subgraph "Source_Tree"
        ROOT["Mini-Agent/"]
        MA["mini_agent/"]
        TOOLS["mini_agent/tools/"]
        SKILLS["mini_agent/skills/"]
    end

    subgraph "Entities"
        BT["bash_tool.py"]
        FT["file_tools.py"]
        AG["agent.py"]
        CLI["cli.py"]
    end

    ROOT --> MA
    MA --> TOOLS
    MA --> SKILLS
    MA --> AG
    MA --> CLI
    TOOLS --> BT
    TOOLS --> FT

    subgraph "Runtime_Artifacts"
        VENV[".venv/"]
        LOCK["uv.lock"]
        WSPACE["workspace/"]
    end

    ROOT -- "uv sync" --> VENV
    VENV -- "reads" --> LOCK
    CLI -- "default_path" --> WSPACE
```

**Sources:** [pyproject.toml:41-51](), [mini_agent/tools/bash_tool.py:1-15](), [.gitignore:37]()

---

## Dependency Specification

Mini Agent relies on several key libraries to manage its execution loop and tool integrations.

| Package | Version | Code Role |
| :--- | :--- | :--- |
| `pydantic` | ≥2.0.0 | Data validation for `ToolResult` and `Message` [pyproject.toml:12]() |
| `anthropic` | ≥0.39.0 | Client for Claude models [pyproject.toml:22]() |
| `openai` | ≥1.57.4 | Client for OpenAI/MiniMax models [pyproject.toml:23]() |
| `mcp` | ≥1.0.0 | Model Context Protocol integration [pyproject.toml:15]() |
| `tiktoken` | ≥0.5.0 | Token estimation for context management [pyproject.toml:18]() |
| `agent-client-protocol`| ≥0.6.0 | ACP server implementation [pyproject.toml:24]() |

**Sources:** [pyproject.toml:11-25](), [uv.lock:5-43]()

---

## Verification and Platform Specifics

### Platform-Specific Shells
The agent's `BashTool` supports both Unix-like shells and Windows PowerShell [mini_agent/tools/bash_tool.py:3-4](). On Windows, the `setup-config.ps1` script ensures that configuration paths use the `%USERPROFILE%` environment variable correctly [scripts/setup-config.ps1:27]().

### Verification Commands
To ensure the installation was successful, run the following checks:

1.  **Version Check**: `mini-agent --version`
2.  **Config Validation**: Ensure `~/.mini-agent/config/config.yaml` exists.
3.  **Background Process Test**: The `BashTool` uses `asyncio.subprocess` [mini_agent/tools/bash_tool.py:59](). Run a simple command to verify async execution:
    ```bash
    mini-agent --task "echo 'hello world'"
    ```

**Sources:** [mini_agent/tools/bash_tool.py:52-108](), [scripts/setup-config.sh:76-81]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/config.py](mini_agent/config.py)
- [mini_agent/config/config-example.yaml](mini_agent/config/config-example.yaml)
- [mini_agent/config/mcp-example.json](mini_agent/config/mcp-example.json)
- [mini_agent/tools/bash_tool.py](mini_agent/tools/bash_tool.py)
- [scripts/setup-config.ps1](scripts/setup-config.ps1)
- [scripts/setup-config.sh](scripts/setup-config.sh)

</details>



This page explains how to configure Mini Agent for initial use after installation. It covers configuration file locations, setting up API keys, and essential configuration options needed to run the agent. For complete reference documentation of all configuration options, see [Configuration Reference](). For advanced configuration topics like MCP tools and system prompt customization, see [MCP Configuration]() and [System Prompt Customization]().

## Configuration File Locations

Mini Agent uses a priority-based configuration loading system that searches for `config.yaml` in three locations:

```mermaid
graph TD
    Start["Config.load()"] --> Search["Config.find_config_file('config.yaml')"]
    Search --> Check1{"1. mini_agent/config/<br/>config.yaml exists?"}
    Check1 -->|Yes| Load1["Load from<br/>development directory"]
    Check1 -->|No| Check2{"2. ~/.mini-agent/config/<br/>config.yaml exists?"}
    Check2 -->|Yes| Load2["Load from<br/>user home directory"]
    Check2 -->|No| Check3{"3. package/mini_agent/config/<br/>config.yaml exists?"}
    Check3 -->|Yes| Load3["Load from<br/>package directory"]
    Check3 -->|No| Error["Raise FileNotFoundError"]
    
    Load1 --> Return["Return Config object"]
    Load2 --> Return
    Load3 --> Return
```

**Configuration Loading Priority**

| Priority | Location | Use Case | Path |
|----------|----------|----------|------|
| 1 (Highest) | Development directory | Local development and testing | `./mini_agent/config/config.yaml` |
| 2 | User home directory | Per-user configuration | `~/.mini-agent/config/config.yaml` |
| 3 (Lowest) | Package directory | Default fallback | `<package>/mini_agent/config/config.yaml` |

The `Config.find_config_file()` method [mini_agent/config.py:177-206]() implements this search logic, returning the first matching file found. This priority system allows you to override default configurations without modifying the package installation.

**Sources:** [mini_agent/config.py:177-221](), [mini_agent/config/config-example.yaml:1-11]()

## Setting Up Your Configuration

### Quick Setup Using setup-config Script

After installation, use the provided setup script to create your configuration. These scripts automate the creation of the `~/.mini-agent/config/` directory and download template files.

**For Linux/macOS:**
The `scripts/setup-config.sh` script [scripts/setup-config.sh:1-98]() performs the following:
1. Creates `~/.mini-agent/config` [scripts/setup-config.sh:33]().
2. Backs up existing configs if they exist [scripts/setup-config.sh:27-31]().
3. Downloads `config-example.yaml` as `config.yaml`, `mcp-example.json` as `mcp.json`, and `system_prompt.md` [scripts/setup-config.sh:44-61]().

**For Windows:**
The `scripts/setup-config.ps1` script [scripts/setup-config.ps1:1-125]() performs similar steps:
1. Creates `$env:USERPROFILE\.mini-agent\config` [scripts/setup-config.ps1:27,46]().
2. Downloads the same set of files using `Invoke-WebRequest` [scripts/setup-config.ps1:57-87]().

### Manual Setup

Alternatively, copy the example configuration manually:

```bash
# Create config directory
mkdir -p ~/.mini-agent/config

# Copy example config from package
cp <package>/mini_agent/config/config-example.yaml ~/.mini-agent/config/config.yaml

# Edit the configuration
nano ~/.mini-agent/config/config.yaml
```

**Sources:** [mini_agent/config/config-example.yaml:1-11](), [mini_agent/config.py:74-79](), [scripts/setup-config.sh:1-98](), [scripts/setup-config.ps1:1-125]()

## Essential Configuration Options

### API Key (Required)

The only mandatory configuration is your MiniMax API key. Edit `config.yaml` and replace the placeholder:

```yaml
api_key: "YOUR_API_KEY_HERE"  # Replace with your actual key
```

The `Config.from_yaml()` method validates that a valid API key is provided [mini_agent/config.py:107-111]():

```python
if not data["api_key"] or data["api_key"] == "YOUR_API_KEY_HERE":
    raise ValueError("Please configure a valid API Key")
```

### API Base URL

MiniMax provides two platforms. Choose based on your network environment [mini_agent/config/config-example.yaml:15-21]():

```yaml
# Global users (default)
api_base: "https://api.minimax.io"

# China users
# api_base: "https://api.minimaxi.com"
```

The `provider` setting determines which API endpoint suffix is used [mini_agent/config/config-example.yaml:23-26]():
- `provider: "anthropic"` → appends `/anthropic`
- `provider: "openai"` → appends `/v1`

For third-party API providers, `api_base` is used as-is without modification [mini_agent/config/config-example.yaml:25]().

### Model Selection

Specify the LLM model to use:

```yaml
model: "MiniMax-M2.5"  # Default model
```

### Provider Selection

Choose the LLM API protocol:

```yaml
provider: "anthropic"  # Options: "anthropic" or "openai"
```

This determines the message format and API endpoint. See [Provider Architecture]() for details on provider implementations.

**Sources:** [mini_agent/config/config-example.yaml:13-26](), [mini_agent/config.py:22-29]()

## Configuration File Structure

```mermaid
graph TB
    Config["Config<br/>(mini_agent.config.Config)"]
    
    LLMConfig["LLMConfig<br/>(mini_agent.config.LLMConfig)"]
    AgentConfig["AgentConfig<br/>(mini_agent.config.AgentConfig)"]
    ToolsConfig["ToolsConfig<br/>(mini_agent.config.ToolsConfig)"]
    
    RetryConfig["RetryConfig<br/>(mini_agent.config.RetryConfig)"]
    MCPConfig["MCPConfig<br/>(mini_agent.config.MCPConfig)"]
    
    Config --> LLMConfig
    Config --> AgentConfig
    Config --> ToolsConfig
    
    LLMConfig --> RetryConfig
    ToolsConfig --> MCPConfig
    
    LLMConfig -.contains.-> APIKey["api_key<br/>api_base<br/>model<br/>provider"]
    RetryConfig -.contains.-> RetrySettings["enabled<br/>max_retries<br/>initial_delay<br/>max_delay<br/>exponential_base"]
    AgentConfig -.contains.-> AgentSettings["max_steps<br/>workspace_dir<br/>system_prompt_path"]
    ToolsConfig -.contains.-> ToolSettings["enable_file_tools<br/>enable_bash<br/>enable_note<br/>enable_skills<br/>skills_dir<br/>enable_mcp<br/>mcp_config_path"]
    MCPConfig -.contains.-> MCPSettings["connect_timeout<br/>execute_timeout<br/>sse_read_timeout"]
```

The configuration system uses Pydantic models defined in `mini_agent/config.py` to validate and parse the YAML structure. The `Config` class [mini_agent/config.py:66-72]() is the root model with three main sections.

### LLM Configuration Section

```yaml
api_key: "YOUR_API_KEY_HERE"
api_base: "https://api.minimax.io"
model: "MiniMax-M2.5"
provider: "anthropic"

retry:
  enabled: true
  max_retries: 3
  initial_delay: 1.0
  max_delay: 60.0
  exponential_base: 2.0
```

Parsed by `LLMConfig` [mini_agent/config.py:22-29]() and `RetryConfig` [mini_agent/config.py:12-19](). The retry configuration controls exponential backoff behavior for API requests. See [Retry and Error Handling]() for details.

### Agent Configuration Section

```yaml
max_steps: 100
workspace_dir: "./workspace"
system_prompt_path: "system_prompt.md"
```

Parsed by `AgentConfig` [mini_agent/config.py:32-37](). These settings control the agent's execution behavior:
- `max_steps`: Maximum number of execution loop iterations.
- `workspace_dir`: Directory for file operations.
- `system_prompt_path`: Path to system prompt file (relative to config directory).

### Tools Configuration Section

```yaml
tools:
  # Basic tools
  enable_file_tools: true
  enable_bash: true
  enable_note: true
  
  # Claude Skills
  enable_skills: true
  skills_dir: "./skills"
  
  # MCP Tools
  enable_mcp: true
  mcp_config_path: "mcp.json"
  
  mcp:
    connect_timeout: 10.0
    execute_timeout: 60.0
    sse_read_timeout: 120.0
```

Parsed by `ToolsConfig` [mini_agent/config.py:48-63]() and `MCPConfig` [mini_agent/config.py:40-45](). Each tool category can be individually enabled or disabled. For comprehensive tool documentation, see [Tool System]().

**Sources:** [mini_agent/config/config-example.yaml:13-61](), [mini_agent/config.py:12-72]()

## Configuration Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant ConfigClass as "mini_agent.config.Config.load()"
    participant FindFile as "mini_agent.config.Config.find_config_file()"
    participant FromYaml as "mini_agent.config.Config.from_yaml()"
    participant Validate as "Pydantic Validation"
    
    User->>ConfigClass: Load configuration
    ConfigClass->>FindFile: Search for config.yaml
    FindFile->>FindFile: Check priority 1:<br/>./mini_agent/config/
    FindFile->>FindFile: Check priority 2:<br/>~/.mini-agent/config/
    FindFile->>FindFile: Check priority 3:<br/>package/config/
    FindFile-->>ConfigClass: Return config path
    
    alt Config not found
        ConfigClass-->>User: Raise FileNotFoundError
    else Config found
        ConfigClass->>FromYaml: Load from path
        FromYaml->>FromYaml: Read YAML file
        FromYaml->>FromYaml: Check api_key present
        FromYaml->>FromYaml: Parse retry section
        FromYaml->>FromYaml: Parse llm section
        FromYaml->>FromYaml: Parse agent section
        FromYaml->>FromYaml: Parse tools section
        FromYaml->>Validate: Create Config object
        Validate-->>FromYaml: Return validated Config
        FromYaml-->>User: Return Config instance
    end
```

The configuration loading process follows these steps:

1. **Search**: `Config.load()` calls `Config.find_config_file()` to locate `config.yaml` [mini_agent/config.py:74-79]().
2. **Read**: `Config.from_yaml()` reads and parses the YAML file [mini_agent/config.py:82-104]().
3. **Validate**: API key validation ensures no placeholder values [mini_agent/config.py:107-111]().
4. **Parse**: Each configuration section is parsed into its respective Pydantic model [mini_agent/config.py:113-158]().
5. **Construct**: The final `Config` object is returned with all validated settings [mini_agent/config.py:160-164]().

**Sources:** [mini_agent/config.py:74-164]()

## Minimal Working Configuration

The absolute minimum configuration needed to run Mini Agent:

```yaml
api_key: "sk-..."  # Your actual MiniMax API key
```

All other options have defaults. This minimal configuration will use:
- `api_base: "https://api.minimax.io"` [mini_agent/config.py:26]()
- `model: "MiniMax-M2.5"` [mini_agent/config.py:27]()
- `provider: "anthropic"` [mini_agent/config.py:28]()
- Default retry settings (3 retries, exponential backoff) [mini_agent/config.py:16-19]()
- Default agent settings (50 max steps, `./workspace` directory) [mini_agent/config.py:35-36]()
- All tools enabled by default [mini_agent/config.py:52-61]()

**Sources:** [mini_agent/config.py:12-72]()

## Configuration File Co-location

All configuration files reside in the same directory as `config.yaml`. The system uses `Config.find_config_file()` to locate companion files [mini_agent/config.py:177-206]():

| Configuration File | Purpose | Reference |
|-------------------|---------|-----------|
| `config.yaml` | Main configuration | Current page |
| `mcp.json` | MCP server definitions | [MCP Configuration]() |
| `system_prompt.md` | Agent behavior prompt | [System Prompt Customization]() |

When `system_prompt_path` or `mcp_config_path` are specified as relative paths, they resolve relative to the configuration directory [mini_agent/config/config-example.yaml:39,54]().

**Sources:** [mini_agent/config.py:177-206](), [mini_agent/config/config-example.yaml:39,54]()

## Verification

After configuring your API key, verify the configuration loads correctly:

```bash
# Run mini-agent with a simple request
mini-agent "hello"
```

If the configuration is invalid, you'll receive one of these errors:
- `FileNotFoundError: Configuration file not found` [mini_agent/config.py:78]() - No config.yaml found in search paths.
- `ValueError: Please configure a valid API Key` [mini_agent/config.py:111]() - API key not set or still using placeholder.
- `ValueError: Configuration file is empty` [mini_agent/config.py:104]() - config.yaml is empty or malformed.

Successful configuration will result in the agent executing your request and returning a response.

**Sources:** [mini_agent/config.py:77-111]()

---

# Page: First Steps

# First Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/01_basic_tools.py](examples/01_basic_tools.py)
- [examples/02_simple_agent.py](examples/02_simple_agent.py)
- [examples/03_session_notes.py](examples/03_session_notes.py)
- [examples/README.md](examples/README.md)
- [examples/README_CN.md](examples/README_CN.md)
- [mini_agent/cli.py](mini_agent/cli.py)

</details>



This page guides you through running your first tasks with Mini Agent after completing installation ([2.1]()) and configuration ([2.2]()). You will learn how to start the agent, execute basic tasks, and understand the execution workflow by referencing the provided examples.

## Starting Mini Agent

Mini Agent can run in two primary modes: **interactive mode** for multi-turn conversations via the CLI, or **non-interactive mode** for single-task execution. Additionally, the repository provides a suite of progressive Python examples in the `examples/` directory to demonstrate core functionality.

### Interactive Mode

Start an interactive session with the main entry point:

```bash
mini-agent                                    # Uses current directory as workspace
mini-agent --workspace /path/to/your/project  # Uses specified workspace
```

The agent will initialize tools, load configuration, and display a welcome banner with session information using `print_banner()` and `print_session_info()`.

**Sources:** [mini_agent/cli.py:486-616](), [mini_agent/cli.py:171-220]()

### Non-Interactive Mode

Execute a single task and exit immediately:

```bash
mini-agent --task "create a hello.txt file with a greeting"
```

This mode bypasses the REPL, runs the task via `Agent.run()`, displays results, prints session statistics, and exits automatically.

**Sources:** [mini_agent/cli.py:617-630](), [mini_agent/cli.py:261-282]()

## Exploring the Examples

The `examples/` directory contains progressive scripts designed to move from basic tool usage to full agent orchestration.

| Example | File Path | Difficulty | Key Learnings |
| :--- | :--- | :--- | :--- |
| **01 Basic Tools** | `examples/01_basic_tools.py` | ⭐ | Direct usage of `ReadTool`, `WriteTool`, `EditTool`, and `BashTool` without an LLM. |
| **02 Simple Agent** | `examples/02_simple_agent.py` | ⭐⭐ | Initializing an `Agent` instance and giving it a file creation task. |
| **03 Session Notes** | `examples/03_session_notes.py` | ⭐⭐⭐ | Using `SessionNoteTool` for cross-session memory and context sharing. |
| **04 Full Agent** | `examples/04_full_agent.py` | ⭐⭐⭐⭐ | Integration of basic tools, notes, and MCP tools for complex tasks. |

**Sources:** [examples/README.md:5-100](), [examples/01_basic_tools.py:1-10]()

### Running Your First Example

To run the simplest agent-driven task (file creation), ensure your API key is set in `mini_agent/config/config.yaml` and execute:

```bash
python examples/02_simple_agent.py
```

This script creates a `tempfile.TemporaryDirectory` as a workspace, initializes an `LLMClient`, and runs an `Agent` to create a Python file named `hello.py`.

**Sources:** [examples/02_simple_agent.py:19-114](), [examples/README.md:119-127]()

## Understanding the Execution Workflow

### The Agent Execution Loop

When a task is submitted (either via CLI or `agent.run()`), the system follows a specific lifecycle managed by the `Agent` class.

#### Natural Language to Code Entity Mapping (Execution)

The following diagram bridges the user's intent to the internal code structures.

```mermaid
sequenceDiagram
    participant U as "User (Terminal)"
    participant CLI as "cli.py (REPL)"
    participant A as "Agent (agent.py)"
    participant L as "LLMClient (llm_wrapper.py)"
    participant T as "Tools (tools/base.py)"

    U->>CLI: "Create hello.py"
    CLI->>A: "add_user_message(task)"
    CLI->>A: "run()"
    
    loop Until Task Completion
        A->>L: "generate(messages, tools)"
        L-->>A: "LLMResponse (tool_calls)"
        
        Note over A,T: Code Entity Space
        A->>T: "tool.execute(**args)"
        T-->>A: "ToolResult"
        
        A->>A: "messages.append(role='tool')"
    end
    
    A-->>CLI: "Final Text Response"
    CLI->>U: "Display Output"
```

**Sources:** [mini_agent/agent.py:127-273](), [mini_agent/cli.py:746-829](), [mini_agent/llm_wrapper.py:1-50]()

### Message State Management

The `Agent` maintains a `messages` list of `Message` objects. Each step in the loop appends new state to this list, which is then sent back to the LLM for the next decision.

#### Natural Language to Code Entity Mapping (State)

This diagram shows how conversation concepts map to specific `role` enums in the `mini_agent.schema`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task"]
        Action["Agent Decision"]
        Observation["Tool Result"]
        Final["Final Answer"]
    end

    subgraph "Code Entity Space (schema.py)"
        M_User["Message(role='user')"]
        M_Asst_Tool["Message(role='assistant', tool_calls=[...])"]
        M_Tool["Message(role='tool', tool_results=[...])"]
        M_Asst_Text["Message(role='assistant', content='...')"]
    end

    Task -.-> M_User
    Action -.-> M_Asst_Tool
    Observation -.-> M_Tool
    Final -.-> M_Asst_Text

    M_User --> M_Asst_Tool
    M_Asst_Tool --> M_Tool
    M_Tool --> M_Asst_Text
```

**Sources:** [mini_agent/agent.py:45-73](), [mini_agent/schema.py:1-100]()

## Key Workflow Components

### The Workspace Directory
The workspace is the "sandbox" where the agent operates. 
- `ReadTool`, `WriteTool`, and `EditTool` resolve paths relative to this directory [mini_agent/tools/file_tools.py:1-50]().
- `BashTool` executes commands with this directory as the current working directory [mini_agent/tools/bash_tool.py:1-40]().
- In `examples/02_simple_agent.py`, a `tempfile.TemporaryDirectory` is used to ensure no side effects on the host system [examples/02_simple_agent.py:40-41]().

### Session Notes (Memory)
One of the core features demonstrated in `examples/03_session_notes.py` is the ability to persist information across sessions using the `SessionNoteTool`. 
- **Direct Usage**: You can call `record_note` to save facts to a JSON file [examples/03_session_notes.py:38-55]().
- **Agent Integration**: By including `SessionNoteTool` and `RecallNoteTool` in the agent's toolset, the agent can autonomously decide to "remember" user preferences or project details [examples/03_session_notes.py:130-137]().

### Interactive Commands
While in the interactive CLI, you can manage the workflow using slash commands:
- `/clear`: Resets the `Agent.messages` history but keeps the system prompt [mini_agent/cli.py:196]().
- `/stats`: Displays `TokenUsage` and session duration [mini_agent/cli.py:198]().
- `Esc`: Triggers the `Agent.cancel_event`, allowing you to interrupt a long-running tool or LLM generation [mini_agent/cli.py:752-826]().

**Sources:** [mini_agent/cli.py:191-220](), [mini_agent/agent.py:136-143]()

## Next Steps

Now that you have run your first tasks:
- **Configure MCP Tools**: Learn how to extend the agent with external services in [MCP Configuration](#7.3).
- **Deep Dive into Tools**: See how to build your own in [Creating Custom Tools](#9.4).
- **Production Deployment**: Understand how to run the agent in a containerized environment in [Production Deployment](#8.1).

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/acp/__init__.py](mini_agent/acp/__init__.py)
- [mini_agent/acp/server.py](mini_agent/acp/server.py)
- [mini_agent/cli.py](mini_agent/cli.py)

</details>



This document provides comprehensive guidance for using Mini Agent in different modes and scenarios. It covers command-line usage, interactive sessions, and programmatic access through the Agent Communication Protocol (ACP).

For installation and initial configuration, see [Getting Started](#2). For detailed information about the CLI implementation and arguments, see [Command Line Interface](#3.1). For interactive commands and session management, see [Interactive Mode](#3.2). For editor integration and programmatic access, see [Agent Communication Protocol (ACP)](#3.3).

## Interaction Modes

Mini Agent supports three primary modes of interaction, each designed for different use cases:

**Interaction Mode Overview**
```mermaid
graph LR
    User["User"]
    
    subgraph "Entry Points"
        CLI["mini-agent CLI<br/>(mini_agent.cli:main)"]
        ACP["mini-agent-acp<br/>(mini_agent.acp:main)"]
    end
    
    subgraph "Execution Modes"
        Interactive["Interactive Mode<br/>(prompt_toolkit REPL)"]
        OneShot["One-Shot Mode<br/>(--task argument)"]
        Protocol["Protocol Mode<br/>(ACP Server)"]
    end
    
    subgraph "Agent Core"
        AgentCore["Agent.run()<br/>(mini_agent.agent:Agent)"]
    end
    
    User -->|"terminal"| CLI
    User -->|"editor/API"| ACP
    
    CLI -->|"no --task"| Interactive
    CLI -->|"--task flag"| OneShot
    ACP --> Protocol
    
    Interactive --> AgentCore
    OneShot --> AgentCore
    Protocol --> AgentCore
    
    AgentCore -->|"responses"| Interactive
    AgentCore -->|"result"| OneShot
    AgentCore -->|"protocol messages"| Protocol
```
**Sources:** [mini_agent/cli.py:5-11](), [mini_agent/cli.py:844-873](), [mini_agent/acp/__init__.py:70-165]()

| Mode | Entry Point | Use Case | Session Persistence |
|------|-------------|----------|-------------------|
| Interactive | `mini-agent` | Multi-turn conversations, iterative tasks | Yes (in-memory) |
| One-Shot | `mini-agent --task "..."` | Single task execution, scripting | No |
| ACP Server | `mini-agent-acp` | Editor integration (Zed/VS Code), programmatic access | Yes (managed `SessionState`) |

**Sources:** [mini_agent/cli.py:617-630](), [mini_agent/cli.py:679-842](), [mini_agent/acp/__init__.py:64-68]()

## Command Line Usage

### Basic Invocation

The `mini-agent` command is the primary entry point, defined in [mini_agent/cli.py:844-873](). It supports several command-line arguments:

```bash
# Interactive mode - current directory as workspace
mini-agent

# Specify workspace directory
mini-agent --workspace /path/to/project

# One-shot task execution
mini-agent --task "create a README file"
```

**Sources:** [mini_agent/cli.py:5-11](), [mini_agent/cli.py:285-335]()

### Argument Reference

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--workspace`, `-w` | `str` | Current directory | Workspace directory for file operations [mini_agent/cli.py:298-304]() |
| `--task`, `-t` | `str` | `None` | Execute task non-interactively and exit [mini_agent/cli.py:306-311]() |
| `log [filename]` | Subcommand | - | Show log directory or read specific log [mini_agent/cli.py:313-335]() |

**Sources:** [mini_agent/cli.py:285-335]()

## Interactive Session Workflow

The interactive loop uses `prompt_toolkit` for enhanced terminal interaction, providing history, auto-suggestions, and command completion.

**CLI Component Bridge**
```mermaid
graph TD
    CLI_Main["mini_agent.cli:main()"]
    RunAgent["mini_agent.cli:run_agent()"]
    PromptSession["prompt_toolkit:PromptSession"]
    AgentClass["mini_agent.agent:Agent"]
    
    CLI_Main -->|"calls"| RunAgent
    RunAgent -->|"instantiates"| AgentClass
    RunAgent -->|"manages REPL"| PromptSession
    
    subgraph "Interactive Commands"
        CmdHelp["/help"]
        CmdClear["/clear"]
        CmdStats["/stats"]
        CmdLog["/log"]
    end
    
    PromptSession -->|"parses"| CmdHelp
    PromptSession -->|"parses"| CmdClear
```
**Sources:** [mini_agent/cli.py:486-677](), [mini_agent/cli.py:679-842]()

### Interactive Commands

Commands starting with `/` are processed locally by the CLI without invoking the LLM:

| Command | Implementation | Effect |
|---------|----------------|--------|
| `/help` | [mini_agent/cli.py:191-220]() | Display help text with commands and keyboard shortcuts |
| `/clear` | [mini_agent/cli.py:708-713]() | Reset `agent.messages` to keep only the system prompt |
| `/history` | [mini_agent/cli.py:715-717]() | Display current message count |
| `/stats` | [mini_agent/cli.py:719-721]() | Call `print_stats()` for token usage and duration |
| `/log` | [mini_agent/cli.py:723-733]() | Show log directory or read a specific log file |
| `/exit` | [mini_agent/cli.py:699-702]() | Print final stats and terminate the session |

**Sources:** [mini_agent/cli.py:696-738]()

## Agent Communication Protocol (ACP)

Mini Agent includes an ACP adapter, `MiniMaxACPAgent`, which allows external editors like Zed to communicate with the agent over standard I/O.

**ACP Architecture Bridge**
```mermaid
sequenceDiagram
    participant Client as "External Client (e.g. Zed)"
    participant ACP_Server as "mini_agent.acp:MiniMaxACPAgent"
    participant Agent as "mini_agent.agent:Agent"
    
    Client->>ACP_Server: initialize()
    ACP_Server-->>Client: protocolVersion, agentCapabilities
    
    Client->>ACP_Server: newSession(cwd)
    ACP_Server->>Agent: __init__(workspace_dir=cwd)
    ACP_Server-->>Client: sessionId
    
    Client->>ACP_Server: prompt(user_text)
    ACP_Server->>Agent: run()
    Agent-->>ACP_Server: tool_calls / text
    ACP_Server->>Client: update_agent_message()
```
**Sources:** [mini_agent/acp/__init__.py:70-165](), [mini_agent/acp/server.py:1-7]()

### Key ACP Features
- **Session Management**: Each session maintains its own `Agent` instance and workspace [mini_agent/acp/__init__.py:95-104]().
- **Real-time Feedback**: Thoughts and tool execution statuses are streamed back to the client using `update_agent_thought` and `update_tool_call` [mini_agent/acp/__init__.py:141-163]().
- **Cancellation Support**: Remote clients can cancel long-running agent turns via `CancelNotification` [mini_agent/acp/__init__.py:122-125]().

**Sources:** [mini_agent/acp/__init__.py:1-165]()

## Logging and Debugging

Log files are stored in `~/.mini-agent/log/` [mini_agent/cli.py:78-80](). The CLI provides built-in utilities to manage these logs:

- **Directory Listing**: `show_log_directory()` lists recent log files with timestamps and sizes [mini_agent/cli.py:83-126]().
- **File Reading**: `read_log_file(filename)` displays the content of a specific log in the terminal [mini_agent/cli.py:145-169]().
- **Cross-Platform Access**: The CLI can automatically open the log directory in the system file manager (macOS `open`, Windows `explorer`, Linux `xdg-open`) [mini_agent/cli.py:128-142]().

**Sources:** [mini_agent/cli.py:78-169]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/cli.py](mini_agent/cli.py)

</details>



The Command Line Interface (CLI) provides the primary entry point for interacting with Mini Agent through terminal commands. This page documents the `mini-agent` command, its arguments, execution modes, and initialization flow. For detailed information about interactive session commands (e.g., `/help`, `/clear`), see [Interactive Mode](#3.2). For editor integration, see [Agent Communication Protocol (ACP)](#3.3).

## Overview

The CLI is implemented in [mini_agent/cli.py]() and provides two execution modes:

- **Interactive Mode**: A multi-turn conversational session with persistent history and session management.
- **Non-Interactive Mode**: Single-task execution via the `--task` argument.

The entry point is registered as the `mini-agent` command in [pyproject.toml:17-18]() under `[project.scripts]`.

Sources: [mini_agent/cli.py:1-11](), [pyproject.toml:17-18]()

## Command Line Arguments

The CLI argument parser is defined in the `parse_args()` function [mini_agent/cli.py:285-335]().

### Main Arguments

| Argument | Short | Type | Default | Description |
|----------|-------|------|---------|-------------|
| `--workspace` | `-w` | `str` | Current directory | Workspace directory for agent operations |
| `--task` | `-t` | `str` | `None` | Execute a task non-interactively and exit |
| `--version` | `-v` | Flag | - | Display version information |

### Subcommands

#### `log` Subcommand

The `log` subcommand provides access to agent execution logs [mini_agent/cli.py:326-333]():

```bash
mini-agent log                    # Show log directory and recent files
mini-agent log agent_run_xxx.log  # Read specific log file
```

When invoked without a filename, it displays recent log files from `~/.mini-agent/log/` and opens the system file manager [mini_agent/cli.py:83-125]().

Sources: [mini_agent/cli.py:285-335](), [mini_agent/cli.py:849-855](), [mini_agent/cli.py:78-80]()

## Usage Patterns

### Interactive Mode

```bash
# Use current directory as workspace
mini-agent

# Specify custom workspace
mini-agent --workspace /path/to/project
```

Interactive mode launches a persistent session with `prompt_toolkit` integration, supporting command history, auto-completion, and multi-line input [mini_agent/cli.py:666-676]().

### Non-Interactive Mode

```bash
# Execute single task
mini-agent --task "create a simple webpage"

# With custom workspace
mini-agent --workspace /path/to/project --task "analyze code structure"
```

Non-interactive mode executes the specified task, displays results, and exits immediately [mini_agent/cli.py:617-630]().

### Log Management

```bash
# View log directory
mini-agent log

# Read specific log file
mini-agent log agent_run_20240101_120000.log
```

Sources: [mini_agent/cli.py:8-11](), [mini_agent/cli.py:145-168]()

## Execution Modes Flow

```mermaid
flowchart TD
    Start(["`**main()**`"]) --> ParseArgs["`**parse_args()**
    Parse command line arguments`"]
    
    ParseArgs --> CheckCommand{"`Command
    type?`"}
    
    CheckCommand -->|log| HandleLog["`**show_log_directory()**
    or **read_log_file()**
    Display logs and exit`"]
    HandleLog --> End(["`Exit`"])
    
    CheckCommand -->|none| SetWorkspace["`Determine workspace_dir
    Default: **Path.cwd()**
    Or: --workspace argument`"]
    
    SetWorkspace --> RunAgent["`**run_agent()**
    workspace_dir, task=args.task`"]
    
    RunAgent --> CheckTask{"`args.task
    provided?`"}
    
    CheckTask -->|Yes| NonInteractive["`**Non-Interactive Mode**
    Execute single task
    Display results
    Exit`"]
    
    CheckTask -->|No| Interactive["`**Interactive Mode**
    Print banner
    Start prompt loop
    Handle commands and tasks`"]
    
    NonInteractive --> Cleanup["`**_quiet_cleanup()**
    Close MCP connections`"]
    Interactive --> Cleanup
    
    Cleanup --> End
    
    style RunAgent fill:#f9f9f9
    style NonInteractive fill:#f9f9f9
    style Interactive fill:#f9f9f9
```

**Execution Flow Diagram**: The CLI routes between log display, non-interactive task execution, and interactive session mode based on command-line arguments.

Sources: [mini_agent/cli.py:844-869](), [mini_agent/cli.py:486-631]()

## Initialization Sequence

The initialization process loads configuration, creates the LLM client, initializes tools, and prepares the agent instance.

```mermaid
sequenceDiagram
    participant main as "`main()`"
    participant run_agent as "`run_agent()`"
    participant Config as "`Config (mini_agent.config)`"
    participant LLMClient as "`LLMClient (mini_agent.llm.client)`"
    participant init_tools as "`initialize_base_tools()`"
    participant add_tools as "`add_workspace_tools()`"
    participant Agent as "`Agent (mini_agent.agent)`"
    
    main->>run_agent: workspace_dir, task
    
    Note over run_agent: 1. Configuration Loading
    run_agent->>Config: "`get_default_config_path()`"
    Config-->>run_agent: config_path
    run_agent->>Config: "`from_yaml(config_path)`"
    Config-->>run_agent: config object
    
    Note over run_agent: 2. LLM Client Creation
    run_agent->>LLMClient: "`new(api_key, provider, model, retry_config)`"
    LLMClient-->>run_agent: llm_client
    
    Note over run_agent: 3. Base Tools Initialization
    run_agent->>init_tools: config
    init_tools->>init_tools: "`Load BashOutputTool, BashKillTool`"
    init_tools->>init_tools: "`create_skill_tools()`"
    init_tools->>init_tools: "`load_mcp_tools_async()`"
    init_tools-->>run_agent: tools, skill_loader
    
    Note over run_agent: 4. Workspace Tools
    run_agent->>add_tools: tools, config, workspace_dir
    add_tools->>add_tools: "`Add BashTool(workspace_dir)`"
    add_tools->>add_tools: "`Add ReadTool, WriteTool, EditTool`"
    add_tools->>add_tools: "`Add SessionNoteTool`"
    add_tools-->>run_agent: Updated tools list
    
    Note over run_agent: 5. System Prompt Loading
    run_agent->>Config: "`find_config_file('system_prompt.md')`"
    Config-->>run_agent: system_prompt_path
    run_agent->>run_agent: "`Inject skills metadata`"
    
    Note over run_agent: 6. Agent Creation
    run_agent->>Agent: "`new(llm_client, system_prompt, tools, max_steps)`"
    Agent-->>run_agent: agent instance
    
    Note over run_agent: 7. Enter Execution Mode
    alt Non-Interactive
        run_agent->>Agent: "`add_user_message(task)`"
        run_agent->>Agent: "`run()`"
    else Interactive
        run_agent->>run_agent: "`Start prompt_toolkit loop`"
    end
```

**Initialization Sequence Diagram**: Shows the step-by-step process from entry point to agent execution, mapping to actual code entities like `LLMClient` and `Agent`.

Sources: [mini_agent/cli.py:486-631](), [mini_agent/config.py:100-112](), [mini_agent/llm/client.py:18-40]()

## Configuration Loading

Configuration is loaded with a priority hierarchy managed by the `Config` class [mini_agent/config.py]() (see [Configuration System](#7.1) for details).

The CLI searches for configuration in this order [mini_agent/cli.py:496-523]():

1. `./mini_agent/config/config.yaml` (development mode)
2. `~/.mini-agent/config/config.yaml` (user configuration)
3. `<package>/config/config.yaml` (installed package)

If no configuration is found, the CLI displays setup instructions with automatic and manual options [mini_agent/cli.py:499-523]().

Sources: [mini_agent/cli.py:496-536](), [mini_agent/config.py:100-112]()

## Workspace Management

The workspace directory determines where the agent executes file operations and bash commands. It can be specified via the `--workspace` argument or defaults to the current working directory [mini_agent/cli.py:857-866]().

### Workspace Path Resolution

```mermaid
flowchart LR
    Start(["`Workspace
    Determination`"]) --> CheckArg{"`--workspace
    provided?`"}
    
    CheckArg -->|Yes| ExpandUser["`**Path(args.workspace).expanduser()**
    Expand ~ to home directory`"]
    CheckArg -->|No| UseCwd["`**Path.cwd()**
    Use current directory`"]
    
    ExpandUser --> MakeAbsolute["`**.absolute()**
    Convert to absolute path`"]
    UseCwd --> MakeAbsolute
    
    MakeAbsolute --> CreateDir["`**workspace_dir.mkdir(parents=True)**
    Ensure directory exists`"]
    
    CreateDir --> UseWorkspace["`Pass to **run_agent()**
    and workspace-dependent tools`"]
```

**Workspace Resolution Flow**: Path handling ensures portability across platforms with tilde expansion and absolute path conversion using `pathlib.Path` [mini_agent/cli.py:857-866]().

### Workspace-Dependent Tools

Several tools require workspace context and are initialized via `add_workspace_tools()` [mini_agent/cli.py:434-468]():

- **`BashTool`**: Uses workspace as current working directory (`cwd`) [mini_agent/cli.py:449-451]()
- **`ReadTool`, `WriteTool`, `EditTool`**: Resolve relative file paths against workspace [mini_agent/cli.py:454-462]()
- **`SessionNoteTool`**: Stores memory file (`.agent_memory.json`) in workspace [mini_agent/cli.py:465-467]()

Sources: [mini_agent/cli.py:857-866](), [mini_agent/cli.py:434-468]()

## Tool Initialization

Tools are initialized in two phases to separate workspace-independent and workspace-dependent components.

### Base Tools Initialization

The `initialize_base_tools()` function [mini_agent/cli.py:338-431]() loads tools that don't depend on a specific workspace:

1. **Bash Auxiliary Tools**: `BashOutputTool`, `BashKillTool` [mini_agent/cli.py:356-363]()
2. **Claude Skills**: Loaded via `create_skill_tools()` [mini_agent/cli.py:366-398]()
3. **MCP Tools**: Loaded via `load_mcp_tools_async()` [mini_agent/cli.py:401-428]()

Skills directory resolution follows a priority search path [mini_agent/cli.py:376-389]():
- `./skills` (current directory)
- `./mini_agent/skills` (development structure)
- `<package>/skills` (installed package)

### Workspace Tools Addition

The `add_workspace_tools()` function [mini_agent/cli.py:434-468]() adds workspace-dependent tools after workspace determination.

### Tool Loading Diagram

```mermaid
flowchart TB
    Start(["`Tool
    Initialization`"]) --> BaseTools["`**initialize_base_tools(config)**`"]
    
    BaseTools --> CheckBash{"`config.tools
    .enable_bash?`"}
    CheckBash -->|Yes| LoadBashAux["`Load **BashOutputTool**
    Load **BashKillTool**`"]
    CheckBash -->|No| CheckSkills
    LoadBashAux --> CheckSkills
    
    CheckSkills{"`config.tools
    .enable_skills?`"} -->|Yes| ResolveSkills["`Resolve skills_dir:
    1. ./skills
    2. ./mini_agent/skills
    3. package/skills`"]
    ResolveSkills --> CreateSkills["`**create_skill_tools(skills_dir)**
    Returns skill_tools, skill_loader`"]
    CheckSkills -->|No| CheckMCP
    CreateSkills --> CheckMCP
    
    CheckMCP{"`config.tools
    .enable_mcp?`"} -->|Yes| SetTimeout["`**set_mcp_timeout_config()**
    Apply timeout settings`"]
    SetTimeout --> FindMCP["`**Config.find_config_file()**
    Locate mcp.json`"]
    FindMCP --> LoadMCP["`**load_mcp_tools_async()**
    Load MCP tools`"]
    CheckMCP -->|No| WorkspaceTools
    LoadMCP --> WorkspaceTools
    
    WorkspaceTools["`**add_workspace_tools()**
    tools, config, workspace_dir`"] --> AddBash{"`enable_bash?`"}
    
    AddBash -->|Yes| AddBashTool["`Add **BashTool(workspace_dir)**`"]
    AddBash -->|No| AddFile
    AddBashTool --> AddFile
    
    AddFile{"`enable_file_tools?`"} -->|Yes| AddFileTools["`Add **ReadTool(workspace_dir)**
    Add **WriteTool(workspace_dir)**
    Add **EditTool(workspace_dir)**`"]
    AddFile -->|No| AddNote
    AddFileTools --> AddNote
    
    AddNote{"`enable_note?`"} -->|Yes| AddNoteTool["`Add **SessionNoteTool()**
    memory_file in workspace`"]
    AddNote -->|No| Complete
    AddNoteTool --> Complete
    
    Complete(["`Complete
    tools list`"])
    
    style BaseTools fill:#f9f9f9
    style WorkspaceTools fill:#f9f9f9
```

**Tool Initialization Flow**: Two-phase initialization separates base tools from workspace-dependent tools, showing actual function names and class names from the codebase.

Sources: [mini_agent/cli.py:338-468]()

## LLM Client Configuration

The LLM client is created with retry configuration converted from the YAML settings [mini_agent/cli.py:538-572]():

1. Load retry settings from `config.llm.retry` [mini_agent/cli.py:540-541]()
2. Convert to `RetryConfig` object [mini_agent/cli.py:542-549]()
3. Create `LLMClient` with provider, model, and retry config [mini_agent/cli.py:551]()
4. Attach retry callback for terminal feedback [mini_agent/cli.py:552-572]()

The retry callback function displays retry attempts in the terminal with color-coded warnings [mini_agent/cli.py:552-556]().

Sources: [mini_agent/cli.py:538-572](), [mini_agent/llm/client.py:18-40]()

## System Prompt Injection

The CLI loads the system prompt and injects skills metadata using a progressive disclosure pattern [mini_agent/cli.py:580-601]():

1. Locate `system_prompt.md` via `Config.find_config_file()` [mini_agent/cli.py:581-587]()
2. If skills are enabled, inject metadata into `{SKILLS_METADATA}` placeholder [mini_agent/cli.py:590-595]()
3. Remove placeholder if skills are disabled [mini_agent/cli.py:597-601]()

This allows the system prompt to dynamically include available skills without hardcoding.

Sources: [mini_agent/cli.py:580-601]()

## Display Utilities

The CLI includes several display functions for enhanced user experience:

### Color Definitions

The `Colors` class [mini_agent/cli.py:44-76]() provides ANSI color codes for terminal output formatting.

### Banner and Session Info

- **`print_banner()`** [mini_agent/cli.py:171-188](): Displays welcome banner with proper Unicode alignment.
- **`print_session_info()`** [mini_agent/cli.py:223-258](): Shows model, workspace, message count, and tool count.
- **`print_stats()`** [mini_agent/cli.py:261-282](): Displays session statistics including duration and message breakdown.

### Log Management Functions

- **`get_log_directory()`** [mini_agent/cli.py:78-80](): Returns `~/.mini-agent/log/` path.
- **`show_log_directory()`** [mini_agent/cli.py:83-125](): Lists recent log files and opens file manager.
- **`read_log_file()`** [mini_agent/cli.py:145-168](): Displays contents of a specific log file.

The display width calculation uses `calculate_display_width()` [mini_agent/utils.py:40]() to handle Unicode characters properly for terminal alignment.

Sources: [mini_agent/cli.py:44-282](), [mini_agent/utils.py:40]()

## Interactive vs Non-Interactive Mode

### Non-Interactive Execution

When `--task` is provided, the agent executes a single task and exits [mini_agent/cli.py:617-630]():

```python
if task:
    print(f"\n{Colors.BRIGHT_BLUE}Agent{Colors.RESET} {Colors.DIM}›{Colors.RESET} {Colors.DIM}Executing task...{Colors.RESET}\n")
    agent.add_user_message(task)
    try:
        await agent.run()
    except Exception as e:
        print(f"\n{Colors.RED}❌ Error: {e}{Colors.RESET}")
    finally:
        print_stats(agent, session_start)
```

### Interactive Session Setup

Interactive mode uses `prompt_toolkit` for rich terminal interaction [mini_agent/cli.py:633-677]():

- **Command completion**: `/help`, `/clear`, `/history`, etc. [mini_agent/cli.py:634-638]()
- **History**: Persistent across sessions via `FileHistory` [mini_agent/cli.py:668-671]()
- **Auto-suggest**: Suggests from command history [mini_agent/cli.py:672]()
- **Key bindings**: Custom shortcuts (Ctrl+U, Ctrl+L, Ctrl+J) [mini_agent/cli.py:649-665]()

The main loop continues until the user exits [mini_agent/cli.py:679-839]().

Sources: [mini_agent/cli.py:617-839]()

## Cleanup and Exit

Before exiting, the CLI performs cleanup through `_quiet_cleanup()` [mini_agent/cli.py:470-483]():

```python
async def _quiet_cleanup():
    """Clean up MCP connections, suppressing noisy asyncgen teardown tracebacks."""
    loop = asyncio.get_event_loop()
    loop.set_exception_handler(lambda _loop, _ctx: None)
    try:
        await cleanup_mcp_connections()
    except Exception:
        pass
```

This function:
- Suppresses asyncio finalization warnings from MCP stdio connections.
- Calls `cleanup_mcp_connections()` to close all MCP tool connections.
- Ensures graceful shutdown even if cleanup fails.

The cleanup is called both in non-interactive mode [mini_agent/cli.py:629]() and at the end of interactive sessions [mini_agent/cli.py:841]().

Sources: [mini_agent/cli.py:470-483](), [mini_agent/cli.py:629](), [mini_agent/cli.py:841]()

## Entry Point Registration

The CLI command is registered in [pyproject.toml:17-18]():

```toml
[project.scripts]
mini-agent = "mini_agent.cli:main"
```

This creates the `mini-agent` executable that invokes `main()` from [mini_agent/cli.py:844]().

For the ACP server entry point, see [Agent Communication Protocol (ACP)](#3.3).

Sources: [pyproject.toml:17-18](), [mini_agent/cli.py:844-873]()

---

# Page: Interactive Mode

# Interactive Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/cli.py](mini_agent/cli.py)
- [mini_agent/utils/__init__.py](mini_agent/utils/__init__.py)
- [mini_agent/utils/terminal_utils.py](mini_agent/utils/terminal_utils.py)
- [tests/test_terminal_utils.py](tests/test_terminal_utils.py)

</details>



This document covers Mini Agent's interactive mode, which provides a REPL-style session for multi-turn conversations with the agent. For information about non-interactive (one-shot) CLI usage, see [Command Line Interface](3.1). For programmatic access via editors, see [Agent Communication Protocol (ACP)](3.3).

## Overview

Interactive mode is the primary interface for having extended conversations with Mini Agent. It maintains session context across multiple user inputs, provides command history, and supports real-time cancellation of agent execution.

Interactive mode is entered when running `mini-agent` without the `--task` flag. The session remains active until explicitly exited, allowing the agent to build context over multiple interactions [mini_agent/cli.py:5-11]().

**Key Features:**
- Multi-turn conversation with persistent message history.
- Built-in commands for session management (e.g., `/clear`, `/history`).
- Keyboard shortcuts for navigation and control (e.g., Ctrl+J for newlines).
- Real-time execution cancellation via the **Esc** key.
- Command history with auto-suggestion via `prompt_toolkit`.
- Session statistics and log file management.

Sources: [mini_agent/cli.py:1-11](), [mini_agent/cli.py:633-676]()

## Session Lifecycle

The following diagram illustrates the flow from CLI entry to the interactive loop and final cleanup.

**Diagram: Interactive Session Lifecycle**

```mermaid
flowchart TD
    Start["mini_agent.cli:main() entry"] --> ParseArgs["parse_args()"]
    ParseArgs --> CheckTask{"args.task provided?"}
    CheckTask -->|Yes| NonInteractive["Non-interactive mode<br/>(run_agent_task)"]
    CheckTask -->|No| InitWorkspace["Determine workspace_dir"]
    
    InitWorkspace --> RunAgent["asyncio.run(run_agent())"]
    RunAgent --> LoadConfig["mini_agent.config:Config.from_yaml()"]
    LoadConfig --> InitLLM["Create LLMClient"]
    InitLLM --> InitTools["initialize_base_tools()<br/>+ add_workspace_tools()"]
    
    InitTools --> CreateAgent["Create mini_agent.agent:Agent"]
    CreateAgent --> Banner["print_banner()<br/>print_session_info()"]
    
    Banner --> SetupSession["Setup prompt_toolkit:PromptSession"]
    
    SetupSession --> Loop["Interactive Loop<br/>(while True)"]
    
    Loop --> Prompt["session.prompt_async()"]
    Prompt --> GetInput["user_input.strip()"]
    GetInput --> CheckEmpty{"input empty?"}
    CheckEmpty -->|Yes| Loop
    CheckEmpty -->|No| CheckCmd{"starts with '/'?"}
    
    CheckCmd -->|Yes| ProcessCmd["Process command:<br/>/exit, /help, /clear,<br/>/history, /stats, /log"]
    ProcessCmd --> CmdExit{"/exit?"}
    CmdExit -->|Yes| Cleanup
    CmdExit -->|No| Loop
    
    CheckCmd -->|No| CheckExit{"input is 'exit'?"}
    CheckExit -->|Yes| Cleanup
    CheckExit -->|No| RunTask["agent.add_user_message()<br/>+ agent.run()"]
    
    RunTask --> CreateCancel["Create cancel_event<br/>+ esc_key_listener thread"]
    CreateCancel --> AgentExec["Agent execution loop"]
    AgentExec --> StopListener["Stop esc_listener_stop"]
    StopListener --> Loop
    
    Cleanup["print_stats()<br/>_quiet_cleanup()"] --> End["Exit"]
```

The session persists in the `while True` loop at [mini_agent/cli.py:679-839](), processing commands and agent tasks until an exit condition is met.

Sources: [mini_agent/cli.py:486-842](), [mini_agent/cli.py:844-873]()

## Session Setup and Configuration

When entering interactive mode, the system initializes several components:

### Configuration Loading

Configuration is loaded with a priority hierarchy defined in `Config.from_yaml()`, searching through development paths, user home (`~/.mini-agent/config/config.yaml`), and package installation directories [mini_agent/cli.py:496-536]().

### Tool Initialization

Tools are loaded in two phases to handle workspace-specific logic:

1.  **Base Tools (workspace-independent):** Includes `BashOutputTool`, `BashKillTool`, MCP tools from `mcp.json`, and Claude Skills from the `skills/` directory [mini_agent/cli.py:338-431]().
2.  **Workspace Tools (workspace-dependent):** Includes `BashTool` (using workspace as CWD), file tools (`ReadTool`, `WriteTool`, `EditTool`), and `SessionNoteTool` (storing `.agent_memory.json` in the workspace) [mini_agent/cli.py:434-468]().

### Prompt Toolkit REPL

The interactive session uses `prompt_toolkit` to provide a professional REPL experience.

**Diagram: REPL Implementation Details**

```mermaid
graph TB
    Session["prompt_toolkit:PromptSession"] --> History["FileHistory<br/>~/.mini-agent/.history"]
    Session --> AutoSuggest["AutoSuggestFromHistory"]
    Session --> Completer["WordCompleter<br/>(/help, /clear, etc.)"]
    Session --> Style["Custom Style<br/>(bold green 'You >')"]
    Session --> KeyBindings["KeyBindings (kb)"]
    
    KeyBindings --> CtrlU["kb.add('c-u'):<br/>Clear line"]
    KeyBindings --> CtrlL["kb.add('c-l'):<br/>Clear screen"]
    KeyBindings --> CtrlJ["kb.add('c-j'):<br/>Insert newline"]
```

The session configuration includes:

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| `FileHistory` | Persistent command history across sessions | [mini_agent/cli.py:668-669]() |
| `AutoSuggestFromHistory` | Suggest completions based on history | [mini_agent/cli.py:671]() |
| `WordCompleter` | Tab completion for `/` commands | [mini_agent/cli.py:640-646]() |
| `KeyBindings` | Custom keyboard shortcuts (Ctrl+U, L, J) | [mini_agent/cli.py:648-665]() |

Sources: [mini_agent/cli.py:633-676]()

## Available Commands

Interactive mode supports built-in commands for session control:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `/help` | Display help message and shortcuts | [mini_agent/cli.py:704-706]() |
| `/clear` | Reset message history (retains system prompt) | [mini_agent/cli.py:708-713]() |
| `/history` | Show current session message count | [mini_agent/cli.py:715-717]() |
| `/stats` | Display session statistics (tokens, duration) | [mini_agent/cli.py:719-721]() |
| `/log` | List recent log files and open log directory | [mini_agent/cli.py:723-733]() |
| `/log <file>` | Display the contents of a specific log file | [mini_agent/cli.py:145-169]() |
| `/exit` | Exit the session and show final stats | [mini_agent/cli.py:699-702]() |

### Log Management

Mini Agent automatically logs sessions to `~/.mini-agent/log/` [mini_agent/cli.py:80](). The `/log` command provides a cross-platform way to view these logs:
- `show_log_directory()` lists the 10 most recent files with sizes and modification times [mini_agent/cli.py:83-126]().
- `read_log_file(filename)` reads a specific log from the directory [mini_agent/cli.py:145-169]().

Sources: [mini_agent/cli.py:78-169](), [mini_agent/cli.py:723-733]()

## Keyboard Shortcuts

| Shortcut | Function | Implementation |
|----------|----------|----------------|
| **Esc** | Cancel current agent execution | [mini_agent/cli.py:760-803]() |
| **Ctrl+C** | Force exit program | [mini_agent/cli.py:831-834]() |
| **Ctrl+U** | Clear current input line | [mini_agent/cli.py:651-654]() |
| **Ctrl+L** | Clear terminal screen | [mini_agent/cli.py:656-659]() |
| **Ctrl+J** | Insert newline for multi-line tasks | [mini_agent/cli.py:661-664]() |
| **Tab** | Auto-complete `/` commands | [mini_agent/cli.py:672]() |

## Cancellation Mechanism

The **Esc** key provides real-time cancellation of agent execution. This is implemented using a background thread that monitors raw terminal input and sets an `asyncio.Event`.

**Diagram: Cancellation Flow (Code Entities)**

```mermaid
flowchart TD
    UserEsc["User presses Esc"] --> Listener["esc_key_listener thread<br/>(mini_agent.cli)"]
    
    Listener --> Platform{"platform.system()"}
    
    Platform -->|Windows| Win["msvcrt.kbhit() + getch()"]
    Platform -->|Unix/macOS| Unix["select.select() + stdin.read(1)"]
    
    Win --> DetectEsc{"char == b'\\x1b'?"}
    Unix --> DetectEsc
    
    DetectEsc -->|Yes| SetFlag["esc_cancelled[0] = True"]
    SetFlag --> TriggerEvent["cancel_event: asyncio.Event.set()"]
    
    TriggerEvent --> LoopCheck["Main Loop (mini_agent.cli:679-839)"]
    LoopCheck --> TaskCancel["agent_task.cancel()"]
    
    TaskCancel --> AgentLoop["mini_agent.agent:Agent.run() loop"]
    AgentLoop --> Cleanup["Stop esc_listener_stop<br/>Join thread"]
```

1.  **Event Setup:** A `cancel_event` is created and attached to the `Agent` instance [mini_agent/cli.py:753-754]().
2.  **Listener Thread:** The `esc_key_listener` runs in a separate thread to avoid blocking the `asyncio` loop. It uses platform-specific logic (`msvcrt` for Windows, `select` for Unix) to detect the `\x1b` (Esc) character [mini_agent/cli.py:760-803]().
3.  **Polling:** The main loop polls the `esc_cancelled` flag while the agent task is running [mini_agent/cli.py:809-819]().

Sources: [mini_agent/cli.py:746-827]()

## Session Persistence and Statistics

### Statistics Calculation

The `print_stats()` function aggregates data from the `Agent` instance and session timing [mini_agent/cli.py:261-283]().

| Statistic | Source |
|-----------|--------|
| Duration | `datetime.now() - session_start` |
| Total Messages | `len(agent.messages)` |
| Role Counts | Iterating through `agent.messages` roles |
| API Tokens | `agent.api_total_tokens` |

### Formatting Utilities

Mini Agent uses specialized utilities in `mini_agent.utils.terminal_utils` to ensure text aligns correctly regardless of emoji or East Asian characters:
- `calculate_display_width()`: Correctly counts columns for wide characters and ignores ANSI codes [mini_agent/utils/terminal_utils.py:18-68]().
- `pad_to_width()`: Centers or aligns text based on visible width [mini_agent/utils/terminal_utils.py:120-157]().

Sources: [mini_agent/cli.py:261-283](), [mini_agent/utils/terminal_utils.py:1-157]()

## Cleanup and Exit

When exiting, the CLI performs a "quiet cleanup" to prevent noisy tracebacks during the teardown of asynchronous generators (common with MCP connections).

```python
# mini_agent/cli.py:470-484
async def _quiet_cleanup():
    loop = asyncio.get_event_loop()
    loop.set_exception_handler(lambda _loop, _ctx: None) # Silence noise
    try:
        await cleanup_mcp_connections()
    except Exception:
        pass
```

This ensures a clean terminal exit after the final statistics are printed [mini_agent/cli.py:841]().

Sources: [mini_agent/cli.py:470-484](), [mini_agent/cli.py:841]()

---

# Page: Agent Communication Protocol (ACP)

# Agent Communication Protocol (ACP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/acp/__init__.py](mini_agent/acp/__init__.py)
- [mini_agent/acp/server.py](mini_agent/acp/server.py)
- [tests/test_acp.py](tests/test_acp.py)

</details>



This document describes Mini Agent's implementation of the Agent Communication Protocol (ACP), which enables programmatic integration with code editors and external services. ACP provides a standardized interface for editors like Zed and VS Code to interact with Mini Agent through a session-based, stdio communication protocol.

For interactive command-line usage, see [3.2 Command Line Interface](). For the core agent execution mechanics, see [4.1 Agent Execution Loop]().

## Overview

The Agent Communication Protocol (ACP) is a stdio-based protocol that allows external applications to communicate with Mini Agent. The primary use case is editor integration, enabling developers to interact with the agent directly within their development environment without switching to a terminal.

**Key Features:**
- **Session Management**: Multiple concurrent sessions with independent contexts [mini_agent/acp/__init__.py:86]().
- **Stdio Communication**: Standard input/output streams for cross-platform compatibility [mini_agent/acp/__init__.py:188]().
- **Streaming Updates**: Real-time notifications for agent thoughts, messages, and tool calls [mini_agent/acp/__init__.py:139-163]().
- **Cancellation Support**: Ability to interrupt long-running agent tasks via session flags [mini_agent/acp/__init__.py:122-125]().

**Entry Point**: The `mini-agent-acp` command starts the ACP server, which listens on stdio for protocol messages.

Sources: [mini_agent/acp/__init__.py:1-30](), [mini_agent/acp/server.py:1-6]()

## Architecture

### System Integration

The ACP server acts as a bridge between the ACP protocol specification and Mini Agent's core execution engine. It translates protocol messages into agent operations and streams agent activities back as protocol-compliant notifications.

**Natural Language Space to Code Entity Space: System Integration**

```mermaid
graph TB
    subgraph "External Client"
        Editor["Code Editor<br/>(Zed, VS Code)"]
        Client["ACP Client"]
    end
    
    subgraph "mini_agent/acp/"
        Server["server.py<br/>Entry Point"]
        ACPAgent["MiniMaxACPAgent<br/>Protocol Adapter"]
        Connection["AgentSideConnection<br/>acp library"]
    end
    
    subgraph "Core Agent System"
        AgentCore["Agent<br/>mini_agent/agent.py"]
        LLM["LLMClient<br/>mini_agent/llm/__init__.py"]
        Tools["Tool Ecosystem<br/>mini_agent/tools/"]
    end
    
    subgraph "Protocol Layer"
        Stdio["stdio_streams()<br/>Input/Output"]
        Messages["ACP Messages:<br/>InitializeRequest<br/>NewSessionRequest<br/>PromptRequest<br/>CancelNotification"]
    end
    
    Editor --> Client
    Client --> Stdio
    Stdio --> Connection
    Server --> ACPAgent
    Connection --> ACPAgent
    ACPAgent --> Messages
    ACPAgent --> AgentCore
    AgentCore --> LLM
    AgentCore --> Tools
    
    ACPAgent -.->|"session_notification<br/>update_agent_thought<br/>update_agent_message<br/>update_tool_call"| Connection
```

Sources: [mini_agent/acp/__init__.py:70-104](), [mini_agent/acp/server.py:1-6](), [mini_agent/agent.py:1-50]()

### Class Structure

The `MiniMaxACPAgent` class implements the ACP server interface by wrapping Mini Agent's core `Agent` class with protocol-specific message handling.

```mermaid
classDiagram
    class MiniMaxACPAgent {
        -AgentSideConnection _conn
        -Config _config
        -LLMClient _llm
        -list _base_tools
        -str _system_prompt
        -dict~str,SessionState~ _sessions
        +initialize(InitializeRequest) InitializeResponse
        +newSession(NewSessionRequest) NewSessionResponse
        +prompt(PromptRequest) PromptResponse
        +cancel(CancelNotification) None
        -_run_turn(SessionState, str) str
        -_send(str, Any) None
    }
    
    class SessionState {
        +Agent agent
        +bool cancelled
    }
    
    class Agent {
        +LLMClient llm
        +list~Message~ messages
        +dict~str,Tool~ tools
        +int max_steps
        +str workspace_dir
    }
    
    MiniMaxACPAgent --> SessionState
    SessionState --> Agent
```

Sources: [mini_agent/acp/__init__.py:64-86](), [mini_agent/agent.py:43-60]()

## Protocol Flow

### Initialization Sequence

When an ACP client connects, the following initialization sequence occurs:

```mermaid
sequenceDiagram
    participant Client as "ACP Client"
    participant Server as "MiniMaxACPAgent"
    participant Agent as "Agent Instance"
    
    Client->>Server: InitializeRequest<br/>{protocolVersion}
    Note over Server: Validates protocol version<br/>Applies InitializeRequestPatch
    Server-->>Client: InitializeResponse<br/>{agentCapabilities, agentInfo}
    
    Client->>Server: NewSessionRequest<br/>{cwd}
    Note over Server: Generate session_id<br/>Resolve workspace path<br/>add_workspace_tools()
    Server->>Agent: Create Agent(llm, tools, max_steps)
    Server->>Server: Store in _sessions dict
    Server-->>Client: NewSessionResponse<br/>{sessionId}
```

The initialization includes a protocol version normalization patch `InitializeRequestPatch` to handle version string variations from different clients [mini_agent/acp/__init__.py:44-59]().

Sources: [mini_agent/acp/__init__.py:88-104]()

### Prompt Execution

Once a session is established, the client sends prompts which trigger the agent execution loop with streaming updates:

**Natural Language Space to Code Entity Space: Execution Flow**

```mermaid
sequenceDiagram
    participant Client as "ACP Client"
    participant ACPAgent as "MiniMaxACPAgent"
    participant CoreAgent as "Agent"
    participant LLM as "LLMClient.generate"
    participant Tools as "Tool.execute"
    
    Client->>ACPAgent: PromptRequest<br/>{sessionId, prompt}
    ACPAgent->>ACPAgent: Append Message(role="user")
    
    loop Until end_turn or max_steps
        ACPAgent->>LLM: generate(messages, tool_schemas)
        LLM-->>ACPAgent: LLMResponse
        
        alt response.thinking
            ACPAgent-->>Client: update_agent_thought()
        end
        
        alt response.content
            ACPAgent-->>Client: update_agent_message()
        end
        
        alt response.tool_calls
            loop For each call
                ACPAgent-->>Client: start_tool_call()
                ACPAgent->>Tools: execute(**args)
                Tools-->>ACPAgent: ToolResult
                ACPAgent-->>Client: update_tool_call()
                ACPAgent->>ACPAgent: Append Message(role="tool")
            end
        else No tool_calls
            ACPAgent-->>Client: PromptResponse<br/>{stopReason="end_turn"}
        end
    end
```

Sources: [mini_agent/acp/__init__.py:106-165](), [mini_agent/agent.py:105-150]()

## Implementation Details

### Session Management

The `MiniMaxACPAgent` maintains a dictionary of active sessions, each containing an `Agent` instance and cancellation state:

| Component | Type | Purpose |
|-----------|------|---------|
| `_sessions` | `dict[str, SessionState]` | Maps session IDs to agent instances [mini_agent/acp/__init__.py:86]() |
| `SessionState.agent` | `Agent` | Core agent with independent message history [mini_agent/acp/__init__.py:66]() |
| `SessionState.cancelled` | `bool` | Flag for cancellation requests [mini_agent/acp/__init__.py:67]() |
| `session_id` | `str` | Format: `"sess-{count}-{uuid[:8]}"` [mini_agent/acp/__init__.py:96]() |

**Session Creation Logic** [mini_agent/acp/__init__.py:95-104]():
1. Generate unique session ID.
2. Resolve workspace directory from `cwd` parameter or config.
3. Clone base tools and add workspace-specific tools via `add_workspace_tools`.
4. Instantiate new `Agent` with fresh message history.
5. Store in `_sessions` dictionary.

**Session Auto-Creation**: If a client sends a `PromptRequest` for a non-existent session, the server automatically creates a new session [mini_agent/acp/__init__.py:108-115]() for compatibility with clients that skip the `newSession` step.

Sources: [mini_agent/acp/__init__.py:64-68, 95-115]()

### Message Translation

The ACP server translates between protocol blocks and internal `Message` objects:

- **User Input** [mini_agent/acp/__init__.py:117](): Concatenates text from all content blocks in `PromptRequest.prompt`.
- **Agent Thinking** [mini_agent/acp/__init__.py:139-140](): Streams as `update_agent_thought` with `text_block`.
- **Agent Message** [mini_agent/acp/__init__.py:141-142](): Streams as `update_agent_message` with `text_block`.
- **Tool Calls** [mini_agent/acp/__init__.py:146-163](): 
  - Start: `start_tool_call(call.id, label, kind="execute", raw_input=args)`.
  - Update: `update_tool_call(call.id, status, content, raw_output)`.
  - Label format: `"🔧 {name}({args_preview})"` for visibility [mini_agent/acp/__init__.py:150]().

Sources: [mini_agent/acp/__init__.py:106-165]()

### Error Handling

The ACP server implements graceful error handling at multiple levels:

| Error Type | Location | Handling Strategy |
|------------|----------|-------------------|
| LLM Errors | [mini_agent/acp/__init__.py:134-138]() | Catch exception, send error message to client, return `"refusal"`. |
| Tool Errors | [mini_agent/acp/__init__.py:156-162]() | Catch exception, mark as `"failed"`, send error as tool result. |
| Missing Session | [mini_agent/acp/__init__.py:108-115]() | Auto-create new session with warning log. |
| Protocol Version | [mini_agent/acp/__init__.py:44-61]() | Normalize string versions to integers via `InitializeRequestPatch`. |
| Max Steps | [mini_agent/acp/__init__.py:165]() | Return `"max_turn_requests"` stop reason. |
| Cancellation | [mini_agent/acp/__init__.py:130-131]() | Check `state.cancelled` flag, return `"cancelled"`. |

Sources: [mini_agent/acp/__init__.py:44-61, 108-165]()

## Setup and Integration

### Editor Integration (Zed)

Add the following configuration to Zed's `settings.json`:

```json
{
  "agent_servers": {
    "mini-agent": {
      "command": "mini-agent-acp"
    }
  }
}
```

### Server Initialization

The ACP server uses stdio (standard input/output) for communication, enabling cross-platform process-based integration. The `run_acp_server` function [mini_agent/acp/__init__.py:171-191]() handles the lifecycle:

1. **Config Loading**: Loads `Config` and initializes `LLMClient`.
2. **Tool Setup**: Initializes base tools via `initialize_base_tools`.
3. **Stream Creation**: Uses `stdio_streams()` to get reader/writer.
4. **Connection**: Establishes `AgentSideConnection` with `MiniMaxACPAgent`.

Sources: [mini_agent/acp/__init__.py:171-191](), [mini_agent/acp/server.py:1-6]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/agent.py](mini_agent/agent.py)
- [mini_agent/schema/__init__.py](mini_agent/schema/__init__.py)
- [mini_agent/schema/schema.py](mini_agent/schema/schema.py)

</details>



## Purpose and Scope

This page provides a deep dive into Mini Agent's internal architecture and core design patterns. It explains how the `Agent` class ([mini_agent/agent.py:45]()) orchestrates the interaction between LLM clients, tools, and message history to execute autonomous tasks.

For specific implementation details, see:
- Agent execution loop mechanics: [Agent Execution Loop](#4.1)
- Message structure and conversation flow: [Message System](#4.2)
- Token management and summarization: [Context Management](#4.3)

For tool system architecture, see [Tool System](#5). For LLM provider integration, see [LLM Integration](#6).

## Architectural Overview

Mini Agent follows a **single-agent orchestration pattern** where one `Agent` instance coordinates all interactions between the user, LLM, and tools. The architecture is designed around:

1. **Stateful Execution**: The agent maintains conversation history and state across multiple turns.
2. **Synchronous Orchestration**: The agent synchronously coordinates async operations (LLM calls, tool execution) within an async loop.
3. **Tool-Based Extension**: All capabilities beyond text generation are exposed as tools.
4. **Message-Centric Design**: All interactions are represented as structured `Message` objects ([mini_agent/schema/schema.py:29]()).

**Core Component Diagram**

```mermaid
graph TB
    Agent["Agent<br/>(mini_agent/agent.py:Agent)"]
    LLMClient["LLMClient<br/>(mini_agent/llm/llm_client.py:LLMClient)"]
    Messages["messages: list[Message]<br/>(mini_agent/schema/schema.py:Message)"]
    Tools["tools: dict[str, Tool]<br/>(mini_agent/tools/base.py:Tool)"]
    Logger["AgentLogger<br/>(mini_agent/logger.py:AgentLogger)"]
    Config["Config<br/>(mini_agent/config.py:Config)"]
    
    Agent -->|"calls generate()"| LLMClient
    Agent -->|"maintains"| Messages
    Agent -->|"executes"| Tools
    Agent -->|"logs to"| Logger
    Config -->|"configures"| Agent
    Config -->|"configures"| LLMClient
    
    Messages -->|"passed to"| LLMClient
    Tools -->|"schemas passed to"| LLMClient
    LLMClient -->|"returns LLMResponse"| Agent
    Tools -->|"return ToolResult"| Agent
```

**Sources:** [mini_agent/agent.py:45-524](), [mini_agent/schema/schema.py:29-56](), [mini_agent/tools/base.py:11-30]()

## The Agent Class

The `Agent` class ([mini_agent/agent.py:45]()) serves as the central orchestrator. It is initialized with all dependencies and manages the complete lifecycle of task execution.

### Initialization Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `llm_client` | `LLMClient` | Interface to LLM provider | Required |
| `system_prompt` | `str` | Agent behavior definition | Required |
| `tools` | `list[Tool]` | Available tool instances | Required |
| `max_steps` | `int` | Maximum execution steps | `50` |
| `workspace_dir` | `str` | File system workspace root | `"./workspace"` |
| `token_limit` | `int` | Context limit before summarization | `80000` |

**Sources:** [mini_agent/agent.py:48-56]()

### Core Attributes

The agent maintains the following state:

```python
# From mini_agent/agent.py:57-84
self.llm: LLMClient                    # LLM client instance
self.tools: dict[str, Tool]            # Tool registry (name -> Tool)
self.max_steps: int                    # Step limit
self.token_limit: int                  # Context limit
self.workspace_dir: Path               # Workspace directory
self.system_prompt: str                # Enhanced system prompt
self.messages: list[Message]           # Message history
self.logger: AgentLogger               # Request/response logger
self.cancel_event: Optional[asyncio.Event]  # Cancellation signal
self.api_total_tokens: int             # Token usage tracking
```

The `tools` dictionary provides O(1) lookup by tool name during execution. The `messages` list maintains the complete conversation history, including system prompt, user messages, assistant responses, and tool results.

**Sources:** [mini_agent/agent.py:57-84]()

## Orchestration Flow

The agent implements a **synchronous orchestration of asynchronous operations** pattern. The main `run()` method is async and coordinates multiple async operations in a sequential flow.

**Agent Orchestration Pattern**

```mermaid
sequenceDiagram
    participant User
    participant Agent["Agent.run()"]
    participant Summarize["_summarize_messages()"]
    participant LLM["LLMClient.generate()"]
    participant Tool["Tool.execute()"]
    participant Logger["AgentLogger"]
    
    User->>Agent: "add_user_message()"
    User->>Agent: "run()"
    
    loop "step < max_steps"
        Agent->>Agent: "_check_cancelled()"
        Agent->>Summarize: "await _summarize_messages()"
        Summarize-->>Agent: "messages condensed"
        
        Agent->>Logger: "log_request()"
        Agent->>LLM: "await generate(messages, tools)"
        LLM-->>Agent: "LLMResponse"
        Agent->>Logger: "log_response()"
        
        Agent->>Agent: "append assistant message"
        
        alt "no tool_calls"
            Agent-->>User: "return response.content"
        else "has tool_calls"
            loop "for each tool_call"
                Agent->>Agent: "_check_cancelled()"
                Agent->>Tool: "await tool.execute(**args)"
                Tool-->>Agent: "ToolResult"
                Agent->>Logger: "log_tool_result()"
                Agent->>Agent: "append tool message"
            end
        end
    end
    
    Agent-->>User: "return error (max steps)"
```

**Sources:** [mini_agent/agent.py:321-519]()

### Key Orchestration Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `run(cancel_event)` | Main execution loop | `str` (final response or error) |
| `add_user_message(content)` | Add user message to history | `None` |
| `_check_cancelled()` | Check for cancellation signal | `bool` |
| `_summarize_messages()` | Condense history when limit exceeded | `None` (async) |
| `_create_summary(messages, round_num)` | Generate summary for message range | `str` (async) |
| `_estimate_tokens()` | Calculate token count with `tiktoken` | `int` |
| `_cleanup_incomplete_messages()` | Remove incomplete messages on cancel | `None` |

**Sources:** [mini_agent/agent.py:86-320]()

## Component Interaction Patterns

### 1. LLM Interaction Pattern

The agent interacts with the LLM through the `LLMClient` abstraction, which handles provider-specific formatting:

```mermaid
graph LR
    Agent["Agent"]
    Messages["messages: list[Message]"]
    Tools["tools: list[Tool]"]
    LLMClient["LLMClient"]
    Response["LLMResponse"]
    
    Agent -->|"1. prepare"| Messages
    Agent -->|"2. prepare"| Tools
    Agent -->|"3. generate(messages, tools)"| LLMClient
    LLMClient -->|"4. returns"| Response
    Agent -->|"5. process"| Response
    
    Response -->|"content"| Agent
    Response -->|"thinking"| Agent
    Response -->|"tool_calls"| Agent
    Response -->|"usage"| Agent
```

The `LLMClient.generate()` method accepts `Message` objects and `Tool` objects directly, performing internal conversion to provider-specific formats (e.g., Anthropic or OpenAI).

**Sources:** [mini_agent/agent.py:366-403](), [mini_agent/llm/llm_client.py:34]()

### 2. Tool Execution Pattern

Tools implement a uniform interface through the `Tool` base class ([mini_agent/tools/base.py:11]()):

```mermaid
graph TB
    Response["LLMResponse.tool_calls"]
    Agent["Agent"]
    ToolRegistry["self.tools: dict[str, Tool]"]
    ToolInstance["Tool instance"]
    Execute["Tool.execute(**args)"]
    ToolResult["ToolResult"]
    ToolMessage["Message(role='tool')"]
    
    Response -->|"iterate"| Agent
    Agent -->|"lookup by name"| ToolRegistry
    ToolRegistry -->|"get Tool"| ToolInstance
    ToolInstance -->|"await execute()"| Execute
    Execute -->|"returns"| ToolResult
    Agent -->|"create"| ToolMessage
    ToolMessage -->|"append to"| Agent
```

Each `ToolResult` ([mini_agent/tools/base.py:24]()) contains:
- `success: bool` - Whether execution succeeded
- `content: str` - Result content (if success)
- `error: str` - Error message (if not success)

**Sources:** [mini_agent/agent.py:430-501](), [mini_agent/tools/base.py:11-30]()

### 3. Message History Management

The agent maintains a chronological list of `Message` objects ([mini_agent/schema/schema.py:29]()) representing the entire conversation:

```mermaid
graph TB
    SystemMsg["Message(role='system')<br/>system_prompt"]
    UserMsg1["Message(role='user')<br/>user request"]
    AssistantMsg1["Message(role='assistant')<br/>content, tool_calls"]
    ToolMsg1["Message(role='tool')<br/>tool_call_id, content"]
    AssistantMsg2["Message(role='assistant')<br/>content"]
    
    SystemMsg --> UserMsg1
    UserMsg1 --> AssistantMsg1
    AssistantMsg1 --> ToolMsg1
    ToolMsg1 --> AssistantMsg2
    
    AssistantMsg2 -.->|"no tool_calls"| End["End of execution"]
```

Message roles:
- `system`: Agent behavior definition (first message only).
- `user`: User requests or summarized execution rounds.
- `assistant`: LLM responses (may include `tool_calls` and `thinking`).
- `tool`: Tool execution results (linked by `tool_call_id`).

**Sources:** [mini_agent/agent.py:76](), [mini_agent/schema/schema.py:29-38]()

## State Management and Lifecycle

### Initialization Flow

```mermaid
graph TB
    Init["Agent.__init__()"]
    Workspace["Create workspace_dir"]
    SystemPrompt["Enhance system_prompt<br/>with workspace info"]
    Messages["Initialize messages list<br/>with system message"]
    Logger["Initialize AgentLogger"]
    Tokens["Initialize token tracking"]
    
    Init --> Workspace
    Workspace --> SystemPrompt
    SystemPrompt --> Messages
    Messages --> Logger
    Logger --> Tokens
```

The agent automatically injects workspace location into the system prompt ([mini_agent/agent.py:68-71]()) so the LLM is aware of the absolute path of its working directory.

**Sources:** [mini_agent/agent.py:48-84]()

### Execution State Transitions

```mermaid
stateDiagram-v2
    [*] --> Initialized: "__init__()"
    Initialized --> Running: "run()"
    Running --> CheckingCancellation: "each step"
    CheckingCancellation --> Summarizing: "not cancelled"
    CheckingCancellation --> Cancelled: "cancel_event.is_set()"
    Summarizing --> CallingLLM: "await _summarize_messages()"
    CallingLLM --> ProcessingResponse: "await llm.generate()"
    ProcessingResponse --> Complete: "no tool_calls"
    ProcessingResponse --> ExecutingTools: "has tool_calls"
    ExecutingTools --> CheckingCancellation: "next step"
    Cancelled --> [*]: "cleanup & return"
    Complete --> [*]: "return content"
    Running --> MaxSteps: "step >= max_steps"
    MaxSteps --> [*]: "return error"
```

**Sources:** [mini_agent/agent.py:321-519]()

## Cancellation Mechanism

The agent supports graceful cancellation through an `asyncio.Event` ([mini_agent/agent.py:63]()) that can be set externally (e.g., by a CLI keyboard interrupt handler or UI action).

**Cancellation Architecture**

```mermaid
graph TB
    CancelEvent["cancel_event: asyncio.Event"]
    CheckPoints["Cancellation Check Points"]
    Cleanup["_cleanup_incomplete_messages()"]
    
    subgraph "Check Points"
        Check1["Start of step"]
        Check2["Before tool execution"]
        Check3["After each tool"]
    end
    
    CancelEvent -->|"is_set()"| Check1
    CancelEvent -->|"is_set()"| Check2
    CancelEvent -->|"is_set()"| Check3
    
    Check1 -->|"if cancelled"| Cleanup
    Check2 -->|"if cancelled"| Cleanup
    Check3 -->|"if cancelled"| Cleanup
    
    Cleanup -->|"remove incomplete messages"| Return["return 'Task cancelled by user.'"]
```

The `_cleanup_incomplete_messages()` method ([mini_agent/agent.py:100-121]()) ensures message consistency by removing the last incomplete `assistant` message and all subsequent `tool` messages from that step.

**Sources:** [mini_agent/agent.py:90-121](), [mini_agent/agent.py:344-349](), [mini_agent/agent.py:423-428](), [mini_agent/agent.py:503-508]()

## Context Management Architecture

The agent implements automatic context management to handle arbitrarily long tasks within the LLM's token limit.

**Token Tracking and Summarization Flow**

```mermaid
graph TB
    Estimate["_estimate_tokens()<br/>using tiktoken"]
    APITokens["api_total_tokens<br/>from LLM response"]
    Check{"estimated > limit<br/>OR api_total_tokens > limit"}
    Summarize["_summarize_messages()"]
    FindUsers["Find all user message indices"]
    CreateSummaries["For each execution round:<br/>call _create_summary()"]
    ReplaceMessages["Replace execution messages<br/>with summary messages"]
    SkipFlag["Set _skip_next_token_check"]
    
    Estimate --> Check
    APITokens --> Check
    Check -->|"Yes"| Summarize
    Check -->|"No"| Continue["Continue execution"]
    Summarize --> FindUsers
    FindUsers --> CreateSummaries
    CreateSummaries --> ReplaceMessages
    ReplaceMessages --> SkipFlag
```

The summarization strategy ([mini_agent/agent.py:180-319]()) condenses execution rounds into concise summaries using the LLM itself, ensuring that the "intent" (user messages) and "behavior" (system prompt) are preserved while detail is pruned.

**Sources:** [mini_agent/agent.py:123-319]()

## Logging and Observability

The agent uses `AgentLogger` ([mini_agent/logger.py]()) to create detailed execution logs for debugging and analysis.

```mermaid
graph LR
    Agent["Agent"]
    Logger["AgentLogger"]
    LogFile["logs/agent_YYYYMMDD_HHMMSS.jsonl"]
    
    Agent -->|"log_request(messages, tools)"| Logger
    Agent -->|"log_response(content, thinking, tool_calls)"| Logger
    Agent -->|"log_tool_result(name, args, result)"| Logger
    
    Logger -->|"writes JSONL"| LogFile
```

**Sources:** [mini_agent/agent.py:79](), [mini_agent/agent.py:337-338](), [mini_agent/agent.py:369](), [mini_agent/agent.py:389-395](), [mini_agent/agent.py:476-483]()

---

# Page: Agent Execution Loop

# Agent Execution Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/agent.py](mini_agent/agent.py)
- [tests/test_agent.py](tests/test_agent.py)
- [tests/test_integration.py](tests/test_integration.py)

</details>



## Purpose and Scope

This document describes the core execution loop of the Mini Agent system, which orchestrates the iterative process of calling the LLM, executing tools, and managing conversation context until a task is complete. The loop is implemented in the `Agent` class and handles step iteration, token management, cancellation, and error handling.

For details on message structure and roles, see [Message System](#4.2). For in-depth coverage of context limits and summarization strategies, see [Context Management](#4.3). For tool execution mechanics, see [Tool Overview](#5.1).

---

## Overview

The agent execution loop is the central control flow that enables Multi-Agent reasoning and tool use. Located in [mini_agent/agent.py:321-519](), the `Agent.run()` method implements an asynchronous loop that continues until either:

1. The LLM returns a text-only response (task complete) [mini_agent/agent.py:417-421]()
2. The maximum step limit is reached [mini_agent/agent.py:516-519]()
3. The user cancels execution [mini_agent/agent.py:344-349]()
4. An unrecoverable error occurs [mini_agent/agent.py:371-383]()

Each iteration of the loop is called a "step" and consists of:
- Checking cancellation status via `_check_cancelled()` [mini_agent/agent.py:90-98]()
- Checking and managing token limits via `_summarize_messages()` [mini_agent/agent.py:180-260]()
- Calling the LLM with current message history and available tools [mini_agent/agent.py:365-383]()
- Processing the LLM response (thinking blocks and tool calls) [mini_agent/agent.py:398-414]()
- Executing any requested tool calls sequentially [mini_agent/agent.py:430-508]()
- Adding results back to message history [mini_agent/agent.py:494-501]()

**Sources:** [mini_agent/agent.py:321-519](), [mini_agent/agent.py:45-46]()

---

## Execution Flow Diagram

```mermaid
flowchart TD
    Start["Agent.run() called"] --> Init["Initialize:<br/>- step = 0<br/>- start timer<br/>- new log file"]
    Init --> StepCheck{"step < max_steps?"}
    
    StepCheck -->|No| MaxSteps["Return error:<br/>'Task couldn't be completed'"]
    StepCheck -->|Yes| CancelCheck1["Check cancellation<br/>_check_cancelled()"]
    
    CancelCheck1 -->|Cancelled| Cleanup1["_cleanup_incomplete_messages()"]
    Cleanup1 --> ReturnCancel["Return: 'Task cancelled by user'"]
    
    CancelCheck1 -->|Not cancelled| TokenCheck["Check token limits<br/>_summarize_messages()"]
    TokenCheck --> LogRequest["logger.log_request()"]
    LogRequest --> LLMCall["llm.generate()<br/>(with messages & tools)"]
    
    LLMCall -->|Exception| RetryError{"RetryExhaustedError?"}
    RetryError -->|Yes| ReturnRetryError["Return retry error message"]
    RetryError -->|No| ReturnError["Return generic error message"]
    
    LLMCall -->|Success| UpdateTokens["Update api_total_tokens<br/>from response.usage"]
    UpdateTokens --> LogResponse["logger.log_response()"]
    LogResponse --> AddAssistantMsg["Add Message:<br/>role='assistant'<br/>+ thinking<br/>+ tool_calls"]
    
    AddAssistantMsg --> PrintThinking["Print thinking if present"]
    PrintThinking --> PrintContent["Print response.content"]
    PrintContent --> HasTools{"response.tool_calls?"}
    
    HasTools -->|No| StepTimer1["Print step timing"]
    StepTimer1 --> ReturnSuccess["Return response.content"]
    
    HasTools -->|Yes| CancelCheck2["Check cancellation"]
    CancelCheck2 -->|Cancelled| Cleanup2["_cleanup_incomplete_messages()"]
    Cleanup2 --> ReturnCancel
    
    CancelCheck2 -->|Not cancelled| ToolLoop["For each tool_call"]
    ToolLoop --> PrintToolCall["Print tool name & args"]
    PrintToolCall --> ToolExists{"Tool exists?"}
    
    ToolExists -->|No| ToolError["Create ToolResult<br/>with error"]
    ToolExists -->|Yes| ExecuteTool["tool.execute(**args)"]
    
    ExecuteTool -->|Exception| CatchError["Catch exception<br/>Create ToolResult with error"]
    ExecuteTool -->|Success| ToolSuccess["ToolResult returned"]
    CatchError --> LogTool
    ToolSuccess --> LogTool["logger.log_tool_result()"]
    ToolError --> LogTool
    
    LogTool --> PrintResult["Print result or error"]
    PrintResult --> AddToolMsg["Add Message:<br/>role='tool'<br/>+ tool_call_id"]
    
    AddToolMsg --> CancelCheck3["Check cancellation"]
    CancelCheck3 -->|Cancelled| Cleanup3["_cleanup_incomplete_messages()"]
    Cleanup3 --> ReturnCancel
    
    CancelCheck3 -->|Not cancelled| MoreTools{"More tool_calls?"}
    MoreTools -->|Yes| ToolLoop
    MoreTools -->|No| StepTimer2["Print step timing"]
    StepTimer2 --> IncrementStep["step += 1"]
    IncrementStep --> StepCheck
```

**Execution Flow of Agent.run() Method**

This diagram shows the complete control flow including all cancellation checkpoints, error handling paths, and the tool execution sub-loop.

**Sources:** [mini_agent/agent.py:321-519]()

---

## Step Iteration

### Step Counter and Maximum Steps

Each iteration of the execution loop is tracked as a "step". The step counter starts at 0 and increments after each complete iteration (after all tool calls have been executed). [mini_agent/agent.py:340-343](), [mini_agent/agent.py:514]()

| Configuration | Default | Purpose |
|---------------|---------|---------|
| `max_steps` | 50 | Maximum iterations before terminating [mini_agent/agent.py:53]() |
| `step` counter | 0 | Current iteration number [mini_agent/agent.py:340]() |

The maximum steps limit prevents infinite loops when the LLM cannot complete a task. When reached, the agent returns: `"Task couldn't be completed after {max_steps} steps."` [mini_agent/agent.py:516-519]()

### Step Output Format

Each step displays a formatted header in the terminal: [mini_agent/agent.py:355-363]()

```
╭──────────────────────────────────────────────────────────╮
│ 💭 Step 1/50                                             │
╰──────────────────────────────────────────────────────────╯
```

The box width is fixed at 58 characters with dynamic padding calculated using `calculate_display_width()` [mini_agent/utils.py:15]() to account for ANSI color codes and emoji width. [mini_agent/agent.py:355-363]()

---

## Token Management and Context Limits

### Token Estimation

The agent tracks token usage using two methods:

1. **Local Estimation**: Uses `tiktoken` with the `cl100k_base` encoder (compatible with GPT-4, Claude, and MiniMax M2.5) [mini_agent/agent.py:123-158]()
2. **API-Reported Tokens**: Extracted from `response.usage.total_tokens` after each LLM call [mini_agent/agent.py:385-387]()

```mermaid
flowchart LR
    Messages["self.messages<br/>(Message list)"] --> Estimate["_estimate_tokens()"]
    Estimate --> Tiktoken["tiktoken.get_encoding()<br/>'cl100k_base'"]
    Tiktoken --> Count["Count tokens:<br/>- content<br/>- thinking<br/>- tool_calls<br/>+ 4 per message"]
    Count --> Total["estimated_tokens"]
    
    LLMResponse["LLM Response"] --> Usage["response.usage"]
    Usage --> APITokens["api_total_tokens"]
    
    Total --> Compare["Check limits"]
    APITokens --> Compare
    Compare --> Summary["_summarize_messages()<br/>if exceeded"]
```

**Token Estimation and Limit Checking Flow**

**Sources:** [mini_agent/agent.py:123-158](), [mini_agent/agent.py:385-387]()

### Token Limit Configuration

The `token_limit` parameter (default: 80,000) controls when summarization is triggered: [mini_agent/agent.py:55]()

- Summarization occurs when **either** local estimate **or** API-reported tokens exceed the limit [mini_agent/agent.py:204-206]()
- After summarization, the `_skip_next_token_check` flag prevents consecutive triggers [mini_agent/agent.py:194-196]()
- The flag is cleared after the next LLM call updates `api_total_tokens` [mini_agent/agent.py:195]()

**Sources:** [mini_agent/agent.py:48-56](), [mini_agent/agent.py:194-206]()

### Fallback Token Estimation

If `tiktoken` initialization fails, the agent uses a simple fallback based on character count: [mini_agent/agent.py:160-178]()

```python
total_chars = sum(len(content) + len(thinking) + len(tool_calls))
estimated_tokens = int(total_chars / 2.5)  # ~2.5 chars per token
```

**Sources:** [mini_agent/agent.py:160-178]()

---

## Message Summarization Strategy

When token limits are exceeded, the `_summarize_messages()` method condenses conversation history while preserving user intent: [mini_agent/agent.py:180-260]()

### Summarization Rules

1. **System prompt**: Always preserved (index 0) [mini_agent/agent.py:214]()
2. **User messages**: Always preserved (these are task intents) [mini_agent/agent.py:226-227]()
3. **Agent execution**: Summarized between each pair of user messages [mini_agent/agent.py:234-245]()
4. **Structure**: `system → user₁ → summary₁ → user₂ → summary₂ → ...` [mini_agent/agent.py:187]()

```mermaid
flowchart TD
    Before["Before Summarization:<br/>system, user1, assistant1, tool1, ..., user2, assistant2, tool2, ..."] 
    Before --> Process["_summarize_messages()"]
    
    Process --> FindUsers["Find all user message indices"]
    FindUsers --> BuildNew["new_messages = [system]"]
    BuildNew --> Loop["For each user message"]
    
    Loop --> AddUser["Add user message"]
    AddUser --> GetExecution["Get execution messages<br/>until next user or end"]
    GetExecution --> HasMessages{"Has execution<br/>messages?"}
    
    HasMessages -->|Yes| CreateSummary["_create_summary()<br/>(call LLM)"]
    CreateSummary --> AddSummary["Add summary as<br/>role='user' message"]
    
    HasMessages -->|No| NextUser["Next user message"]
    AddSummary --> NextUser
    NextUser --> MoreUsers{"More users?"}
    
    MoreUsers -->|Yes| Loop
    MoreUsers -->|No| Replace["self.messages = new_messages"]
    Replace --> SetFlag["_skip_next_token_check = True"]
    
    SetFlag --> After["After Summarization:<br/>system, user1, summary1, user2, summary2, ..."]
```

**Message Summarization Process**

**Sources:** [mini_agent/agent.py:180-260]()

### Summary Generation

Each execution round is summarized by calling the LLM with a specialized prompt: [mini_agent/agent.py:262-319]()

- **Input**: Execution messages (assistant responses, tool calls, tool results) [mini_agent/agent.py:262]()
- **Prompt**: Requests concise summary focusing on tasks completed and tools called [mini_agent/agent.py:270-282]()
- **Output**: Summary text (max 1000 words) added as a user message with prefix `[Assistant Execution Summary]` [mini_agent/agent.py:241-245]()
- **Fallback**: If LLM call fails, uses raw concatenated execution content [mini_agent/agent.py:313-319]()

**Sources:** [mini_agent/agent.py:262-319]()

---

## Cancellation Mechanism

The agent supports graceful cancellation through an `asyncio.Event` that can be set externally (e.g., by pressing Esc in the CLI). [mini_agent/agent.py:62-63]()

### Cancellation Flow

```mermaid
flowchart TD
    External["External trigger<br/>(e.g., Esc key)"] --> SetEvent["cancel_event.set()"]
    
    Checkpoint1["Checkpoint 1:<br/>Start of step"] --> Check1["_check_cancelled()"]
    Checkpoint2["Checkpoint 2:<br/>Before tool execution"] --> Check2["_check_cancelled()"]
    Checkpoint3["Checkpoint 3:<br/>After each tool"] --> Check3["_check_cancelled()"]
    
    Check1 -->|is_set()| Cleanup["_cleanup_incomplete_messages()"]
    Check2 -->|is_set()| Cleanup
    Check3 -->|is_set()| Cleanup
    
    Cleanup --> FindLast["Find last assistant message index"]
    FindLast --> Remove["Remove incomplete:<br/>- Last assistant message<br/>- All tool results after it"]
    Remove --> Print["Print cleanup count"]
    Print --> Return["Return: 'Task cancelled by user'"]
```

**Cancellation Checkpoints and Cleanup Process**

**Sources:** [mini_agent/agent.py:62-63](), [mini_agent/agent.py:90-98](), [mini_agent/agent.py:100-121](), [mini_agent/agent.py:344-349](), [mini_agent/agent.py:423-428](), [mini_agent/agent.py:503-508]()

### Setting the Cancel Event

The cancel event can be provided in two ways:

1. **Constructor**: Set `self.cancel_event` before calling `run()` [mini_agent/agent.py:63]()
2. **Method parameter**: Pass `cancel_event` to `run(cancel_event=...)` [mini_agent/agent.py:321-334]()

**Sources:** [mini_agent/agent.py:321-334]()

### Cleanup Logic

The `_cleanup_incomplete_messages()` method ensures message history consistency after cancellation: [mini_agent/agent.py:100-121]()

1. Searches backwards for the last assistant message [mini_agent/agent.py:107-111]()
2. Removes that message and all subsequent messages (tool results) [mini_agent/agent.py:118-120]()
3. Prints count of removed messages [mini_agent/agent.py:121]()

This preserves all completed steps while removing the incomplete current step.

**Sources:** [mini_agent/agent.py:100-121]()

---

## Message Flow Within the Loop

### Message Addition Pattern

Each step adds messages to `self.messages` in a specific sequence:

| Message Role | When Added | Content | Required Fields |
|--------------|------------|---------|-----------------|
| `system` | Initialization | System prompt + workspace info | `role`, `content` [mini_agent/agent.py:76]() |
| `user` | Before `run()` | User's task request | `role`, `content` [mini_agent/agent.py:86-88]() |
| `assistant` | After LLM response | Response text, thinking, tool_calls | `role`, `content`, `thinking`, `tool_calls` [mini_agent/agent.py:398-404]() |
| `tool` | After each tool execution | Tool result or error | `role`, `content`, `tool_call_id`, `name` [mini_agent/agent.py:494-501]() |

**Sources:** [mini_agent/agent.py:68-77](), [mini_agent/agent.py:86-88](), [mini_agent/agent.py:398-404](), [mini_agent/agent.py:494-501]()

### Message History Structure

```mermaid
graph TD
    Init["Initialization"] --> Sys["Message(role='system')"]
    
    UserTask["add_user_message()"] --> User1["Message(role='user')<br/>Task description"]
    
    User1 --> Run["run() Loop Start"]
    Run --> LLM1["LLM Call"]
    LLM1 --> Asst1["Message(role='assistant')<br/>+ content<br/>+ thinking<br/>+ tool_calls"]
    
    Asst1 --> ToolExec1["Tool 1 Execution"]
    ToolExec1 --> Tool1["Message(role='tool')<br/>+ tool_call_id<br/>+ name<br/>+ result content"]
    
    Tool1 --> ToolExec2["Tool 2 Execution"]
    ToolExec2 --> Tool2["Message(role='tool')<br/>+ tool_call_id<br/>+ name<br/>+ result content"]
    
    Tool2 --> LLM2["LLM Call"]
    LLM2 --> Asst2["Message(role='assistant')<br/>+ content<br/>+ thinking<br/>+ tool_calls"]
    
    Asst2 --> MoreSteps["... more steps ..."]
    MoreSteps --> LLMFinal["LLM Call"]
    LLMFinal --> AsstFinal["Message(role='assistant')<br/>content only<br/>(no tool_calls)"]
    
    AsstFinal --> Complete["Task Complete"]
```

**Typical Message History Growth During Agent Execution**

**Sources:** [mini_agent/agent.py:76](), [mini_agent/agent.py:398-404](), [mini_agent/agent.py:494-501]()

---

## Tool Execution Within Steps

### Tool Call Processing

When the LLM response includes `tool_calls`, the agent processes them sequentially: [mini_agent/agent.py:430-512]()

1. **Extract tool call details**: `tool_call.id`, `tool_call.function.name`, `tool_call.function.arguments` [mini_agent/agent.py:431-434]()
2. **Print formatted output**: Tool name and truncated arguments (max 200 chars per argument) [mini_agent/agent.py:437-451]()
3. **Validate tool existence**: Check if tool name exists in `self.tools` dictionary [mini_agent/agent.py:453-459]()
4. **Execute tool**: Call `tool.execute(**arguments)` with unpacked arguments [mini_agent/agent.py:463]()
5. **Handle exceptions**: Catch all exceptions, convert to `ToolResult` with `success=False` [mini_agent/agent.py:465-474]()
6. **Log result**: Call `logger.log_tool_result()` with execution details [mini_agent/agent.py:476-483]()
7. **Print result**: Show success/error with color-coded output [mini_agent/agent.py:486-492]()
8. **Add tool message**: Create `Message(role='tool')` and append to history [mini_agent/agent.py:494-501]()

**Sources:** [mini_agent/agent.py:430-512]()

### Tool Result Message Format

```python
Message(
    role="tool",
    content=result.content if result.success else f"Error: {result.error}",
    tool_call_id=tool_call_id,  # Links to tool_call.id
    name=function_name          # Tool name for reference
)
```

**Sources:** [mini_agent/agent.py:494-501]()

### Error Handling in Tool Execution

All exceptions during tool execution are caught and converted to a failed `ToolResult`: [mini_agent/agent.py:465-474]()

```python
try:
    result = await tool.execute(**arguments)
except Exception as e:
    # Error detail extraction and traceback formatting
    result = ToolResult(
        success=False,
        content="",
        error=f"Tool execution failed: {error_detail}\n\nTraceback:\n{error_trace}"
    )
```

This ensures the loop continues even when tools fail, allowing the LLM to recover or adapt.

**Sources:** [mini_agent/agent.py:461-474]()

---

## Timing and Performance Tracking

### Step-Level Timing

Each step tracks its execution time using `perf_counter()`: [mini_agent/agent.py:351](), [mini_agent/agent.py:510]()

```python
step_start_time = perf_counter()
# ... step execution ...
step_elapsed = perf_counter() - step_start_time
total_elapsed = perf_counter() - run_start_time
```

Timing is printed at the end of each step: `⏱️ Step 1 completed in 2.34s (total: 2.34s)` [mini_agent/agent.py:510-512]()

**Sources:** [mini_agent/agent.py:341](), [mini_agent/agent.py:351](), [mini_agent/agent.py:418-420](), [mini_agent/agent.py:510-512]()

### Run-Level Timing

The total execution time is tracked from the start of `run()` and included in each step's output. This allows monitoring cumulative execution time across all steps. [mini_agent/agent.py:341]()

**Sources:** [mini_agent/agent.py:341]()

---

## Logging Integration

### Logger Initialization

The agent initializes an `AgentLogger` instance that creates a timestamped log file for each run: [mini_agent/agent.py:78-79]()

```python
self.logger.start_new_run()  # Called at start of run()
log_path = self.logger.get_log_file_path()  # e.g., logs/agent_20240115_143022.log
```

**Sources:** [mini_agent/agent.py:78-79](), [mini_agent/agent.py:336-338]()

### Log Events During Execution

| Event | Method | When Called | Information Logged |
|-------|--------|-------------|-------------------|
| LLM Request | `log_request()` | Before each LLM call | Messages, tool schemas [mini_agent/agent.py:369]() |
| LLM Response | `log_response()` | After each LLM call | Content, thinking, tool_calls, usage [mini_agent/agent.py:389-395]() |
| Tool Result | `log_tool_result()` | After each tool execution | Tool name, arguments, success/error, result content [mini_agent/agent.py:476-483]() |

**Sources:** [mini_agent/agent.py:369](), [mini_agent/agent.py:389-395](), [mini_agent/agent.py:476-483]()

---

## Terminal Output Formatting

The agent uses ANSI color codes defined in the `Colors` class for rich terminal output: [mini_agent/agent.py:18-43]()

| Element | Color | Usage |
|---------|-------|-------|
| Step header | Bright Cyan | `💭 Step X/Y` [mini_agent/agent.py:357-363]() |
| Thinking | Magenta (dim) | LLM reasoning process [mini_agent/agent.py:407-408]() |
| Assistant response | Bright Blue | Final LLM output [mini_agent/agent.py:410-414]() |
| Tool call | Bright Yellow + Cyan | Tool name and header [mini_agent/agent.py:437-451]() |
| Success result | Bright Green | `✓ Result:` [mini_agent/agent.py:486-488]() |
| Error result | Bright Red | `✗ Error:` [mini_agent/agent.py:490-492]() |
| Timing | Dim | Step/total elapsed time [mini_agent/agent.py:512]() |
| Boxes | Dim | Step header borders [mini_agent/agent.py:357-363]() |

**Sources:** [mini_agent/agent.py:18-43](), [mini_agent/agent.py:357-363](), [mini_agent/agent.py:407-414](), [mini_agent/agent.py:437-451](), [mini_agent/agent.py:486-492]()

---

## Return Values and Exit Conditions

The `run()` method returns a string in all cases:

| Exit Condition | Return Value | Print Output |
|----------------|--------------|--------------|
| Task complete (no tool_calls) | `response.content` | Bright Blue assistant response [mini_agent/agent.py:417-421]() |
| Max steps reached | `"Task couldn't be completed after {max_steps} steps."` | Bright Yellow warning [mini_agent/agent.py:516-519]() |
| User cancelled | `"Task cancelled by user."` | Bright Yellow warning [mini_agent/agent.py:344-349]() |
| LLM error (retry exhausted) | `"LLM call failed after {attempts} retries\nLast error: ..."` | Bright Red error [mini_agent/agent.py:371-383]() |
| LLM error (other) | `"LLM call failed: {error}"` | Bright Red error [mini_agent/agent.py:378-381]() |

**Sources:** [mini_agent/agent.py:417-421](), [mini_agent/agent.py:516-519](), [mini_agent/agent.py:344-349](), [mini_agent/agent.py:371-383]()

---

## Code Entity Reference

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `Agent` | Class | [mini_agent/agent.py:45-524]() | Main agent implementation |
| `Agent.run()` | Method | [mini_agent/agent.py:321-519]() | Core execution loop |
| `Agent._check_cancelled()` | Method | [mini_agent/agent.py:90-98]() | Check cancellation status |
| `Agent._cleanup_incomplete_messages()` | Method | [mini_agent/agent.py:100-121]() | Remove incomplete messages after cancel |
| `Agent._estimate_tokens()` | Method | [mini_agent/agent.py:123-158]() | Calculate token count using tiktoken |
| `Agent._summarize_messages()` | Method | [mini_agent/agent.py:180-260]() | Condense message history |
| `Agent._create_summary()` | Method | [mini_agent/agent.py:262-319]() | Generate summary for execution round |
| `Agent.add_user_message()` | Method | [mini_agent/agent.py:86-88]() | Add user message to history |
| `Agent.get_history()` | Method | [mini_agent/agent.py:521-523]() | Retrieve message history copy |
| `Colors` | Class | [mini_agent/agent.py:19-43]() | ANSI color code definitions |

**Sources:** [mini_agent/agent.py:1-524]()

---

# Page: Message System

# Message System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/agent.py](mini_agent/agent.py)
- [mini_agent/schema/__init__.py](mini_agent/schema/__init__.py)
- [mini_agent/schema/schema.py](mini_agent/schema/schema.py)

</details>



## Purpose and Scope

The Message System defines the core data structures used for communication between the user, the agent, the LLM, and tools. This page documents the message schema, message roles, content structure, and how messages flow through the agent execution loop.

For information about how messages are managed over time and summarized when context limits are reached, see [Context Management](#4.3). For information about the agent execution loop that processes these messages, see [Agent Execution Loop](#4.1).

**Sources:** [mini_agent/schema/schema.py:1-56](), [mini_agent/agent.py:1-85]()

---

## Message Schema

The `Message` class is the fundamental unit of communication in Mini Agent, defined as a Pydantic model in [mini_agent/schema/schema.py:29-38]().

### Message Class Structure

```python
class Message(BaseModel):
    role: str                                      # "system", "user", "assistant", "tool"
    content: str | list[dict[str, Any]]           # Text or structured content blocks
    thinking: str | None = None                    # Extended thinking (assistant only)
    tool_calls: list[ToolCall] | None = None      # Tool invocations (assistant only)
    tool_call_id: str | None = None               # Reference to tool call (tool role only)
    name: str | None = None                       # Tool name (tool role only)
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `role` | `str` | Yes | Message role: "system", "user", "assistant", or "tool" [mini_agent/schema/schema.py:32]() |
| `content` | `str \| list[dict]` | Yes | Message content, either plain text or structured blocks [mini_agent/schema/schema.py:33]() |
| `thinking` | `str \| None` | No | Extended reasoning content from LLM (assistant messages only) [mini_agent/schema/schema.py:34]() |
| `tool_calls` | `list[ToolCall] \| None` | No | List of tool invocations (assistant messages only) [mini_agent/schema/schema.py:35]() |
| `tool_call_id` | `str \| None` | No | ID linking tool result to original call (tool messages only) [mini_agent/schema/schema.py:36]() |
| `name` | `str \| None` | No | Name of the tool that produced this result (tool messages only) [mini_agent/schema/schema.py:37]() |

**Sources:** [mini_agent/schema/schema.py:29-38]()

---

## Message Roles

### Message Role Diagram

```mermaid
graph LR
    System["Message(role='system')"]
    User["Message(role='user')"]
    Assistant["Message(role='assistant')"]
    Tool["Message(role='tool')"]
    
    System -->|"Agent.__init__"| History["Agent.messages"]
    User -->|"Agent.add_user_message"| History
    History -->|"LLMClient.generate"| LLM["LLM Provider"]
    LLM -->|"LLMResponse"| Assistant
    Assistant -->|"ToolCall"| History
    Assistant -->|"tool.execute"| Tool
    Tool -->|"ToolResult"| History
```

**Sources:** [mini_agent/schema/schema.py:29-38](), [mini_agent/agent.py:76-88]()

### System Role

System messages define the agent's behavior, capabilities, and context. A single system message is placed at the beginning of the conversation history.

```python
# From agent.py:76
self.messages: list[Message] = [Message(role="system", content=system_prompt)]
```

**Fields used:**
- `role`: "system" [mini_agent/agent.py:76]()
- `content`: The system prompt string [mini_agent/agent.py:76]()

**Characteristics:**
- Always the first message in the history [mini_agent/agent.py:76]()
- Contains instructions, tool descriptions, and workspace information injected during `__init__` [mini_agent/agent.py:68-73]()
- Never removed during summarization [mini_agent/agent.py:221]() (Note: Reference to summarization logic in agent.py)

**Sources:** [mini_agent/agent.py:68-76](), [mini_agent/schema/schema.py:32-33]()

### User Role

User messages represent input from the human user or system-generated prompts.

```python
# From agent.py:86-88
def add_user_message(self, content: str):
    """Add a user message to history."""
    self.messages.append(Message(role="user", content=content))
```

**Fields used:**
- `role`: "user" [mini_agent/agent.py:88]()
- `content`: The user's request or question (string) [mini_agent/agent.py:88]()

**Characteristics:**
- Added via `Agent.add_user_message()` method [mini_agent/agent.py:86-88]()
- Preserved during summarization as anchors for conversation blocks [mini_agent/agent.py:213-226]() (Note: Reference to summarization logic in agent.py)

**Sources:** [mini_agent/agent.py:86-88](), [mini_agent/schema/schema.py:32-33]()

### Assistant Role

Assistant messages contain the LLM's responses, including text content, thinking blocks, and tool call requests.

**Fields used:**
- `role`: "assistant" [mini_agent/schema/schema.py:32]()
- `content`: Response text from the LLM [mini_agent/schema/schema.py:33]()
- `thinking`: Optional extended reasoning content [mini_agent/schema/schema.py:34]()
- `tool_calls`: Optional list of `ToolCall` objects [mini_agent/schema/schema.py:35]()

**Characteristics:**
- Created from `LLMResponse` objects during the agent loop [mini_agent/agent.py:398-404]() (Note: Reference to loop logic in agent.py)
- Thinking content is displayed separately in the terminal during execution [mini_agent/agent.py:407-409]() (Note: Reference to display logic in agent.py)

**Sources:** [mini_agent/schema/schema.py:29-38](), [mini_agent/agent.py:398-409]()

### Tool Role

Tool messages contain the results of tool executions, linking back to the original tool call via a unique ID.

**Fields used:**
- `role`: "tool" [mini_agent/schema/schema.py:32]()
- `content`: Tool execution result or error message [mini_agent/schema/schema.py:33]()
- `tool_call_id`: ID linking to the corresponding `ToolCall` [mini_agent/schema/schema.py:36]()
- `name`: Name of the tool that was executed [mini_agent/schema/schema.py:37]()

**Characteristics:**
- Created after tool execution completes in the agent loop [mini_agent/agent.py:495-501]() (Note: Reference to tool execution logic in agent.py)
- Content contains either `ToolResult.content` or an error string [mini_agent/agent.py:497]() (Note: Reference to result handling in agent.py)

**Sources:** [mini_agent/schema/schema.py:29-38](), [mini_agent/agent.py:495-501]()

---

## Content Structure

### String Content

The most common content format is a plain string:

```python
Message(role="user", content="Please read the README file")
```

**Used by:**
- All user messages added via `add_user_message` [mini_agent/agent.py:88]()
- Most assistant responses and tool results.

**Sources:** [mini_agent/agent.py:86-88](), [mini_agent/schema/schema.py:33]()

### Structured Content

Content can also be a list of dictionaries representing structured content blocks:

```python
content: str | list[dict[str, Any]]
```

This format supports multimodal content or complex block structures. The agent's token estimation handles both formats [mini_agent/agent.py:139-145]():

```python
if isinstance(msg.content, str):
    total_tokens += len(encoding.encode(msg.content))
elif isinstance(msg.content, list):
    for block in msg.content:
        if isinstance(block, dict):
            # Convert dict to string for calculation
            total_tokens += len(encoding.encode(str(block)))
```

**Sources:** [mini_agent/schema/schema.py:33](), [mini_agent/agent.py:139-145]()

### Thinking Field

The `thinking` field contains extended reasoning from the LLM, separate from the main response content:

```python
thinking: str | None = None
```

**Characteristics:**
- Only present in assistant messages [mini_agent/schema/schema.py:34]()
- Populated by `LLMResponse.thinking` [mini_agent/schema/schema.py:52]()
- Included in token count calculations [mini_agent/agent.py:148-149]()

**Sources:** [mini_agent/schema/schema.py:34-52](), [mini_agent/agent.py:148-149]()

---

## Tool Call Structure

### Tool Call Schema Hierarchy

```mermaid
graph TB
    Message["Message(role='assistant')"]
    ToolCall["ToolCall"]
    FunctionCall["FunctionCall"]
    
    Message -->|"tool_calls"| ToolCall
    ToolCall -->|"function"| FunctionCall
    
    ToolCall -->|"id: str"| ID["call_id"]
    ToolCall -->|"type: str"| Type["'function'"]
    FunctionCall -->|"name: str"| Name["tool_name"]
    FunctionCall -->|"arguments: dict"| Args["args_dict"]
```

**Sources:** [mini_agent/schema/schema.py:14-27]()

### ToolCall and FunctionCall Classes

The `ToolCall` class represents a single tool invocation request from the LLM [mini_agent/schema/schema.py:21-27]():

```python
class ToolCall(BaseModel):
    id: str                    # Unique identifier for this tool call
    type: str                  # "function"
    function: FunctionCall     # Function details

class FunctionCall(BaseModel):
    name: str                  # Function/tool name
    arguments: dict[str, Any]  # Function arguments as dict
```

**Sources:** [mini_agent/schema/schema.py:14-27]()

---

## LLM Response Schema

### LLMResponse Class

The `LLMResponse` class represents the unified output from an LLM provider after processing provider-specific formats [mini_agent/schema/schema.py:48-56]():

```python
class LLMResponse(BaseModel):
    content: str                           # Main response text
    thinking: str | None = None            # Extended thinking blocks
    tool_calls: list[ToolCall] | None = None  # Tool invocations
    finish_reason: str                     # Why generation stopped
    usage: TokenUsage | None = None        # Token usage from API response
```

### TokenUsage Class

The `TokenUsage` class tracks token consumption reported by the API [mini_agent/schema/schema.py:40-45]():

```python
class TokenUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
```

This information is used to update the agent's internal `api_total_tokens` counter [mini_agent/agent.py:82](), [mini_agent/agent.py:385-387]() (Note: Reference to usage accumulation in agent.py).

**Sources:** [mini_agent/schema/schema.py:40-56](), [mini_agent/agent.py:82]()

---

## Token Counting for Messages

The agent uses `tiktoken` for accurate token counting to determine when context limits are reached [mini_agent/agent.py:123-158]().

### Token Estimation Implementation

```python
def _estimate_tokens(self) -> int:
    """Accurately calculate token count for message history using tiktoken"""
    try:
        encoding = tiktoken.get_encoding("cl100k_base")
    except Exception:
        return self._estimate_tokens_fallback()

    total_tokens = 0
    for msg in self.messages:
        # Count content (str or list)
        # ... logic for content blocks ...
        
        # Count thinking
        if msg.thinking:
            total_tokens += len(encoding.encode(msg.thinking))

        # Count tool_calls
        if msg.tool_calls:
            total_tokens += len(encoding.encode(str(msg.tool_calls)))

        # Metadata overhead per message
        total_tokens += 4
    return total_tokens
```

If `tiktoken` is unavailable, a fallback method estimates tokens based on character count [mini_agent/agent.py:160-178]().

**Sources:** [mini_agent/agent.py:123-178]()

---

## Message Cleanup

To maintain consistency during interruptions (e.g., user cancellation), the agent can remove incomplete assistant messages and their associated tool results [mini_agent/agent.py:100-121]().

```python
def _cleanup_incomplete_messages(self):
    """Remove the incomplete assistant message and its partial tool results."""
    last_assistant_idx = -1
    for i in range(len(self.messages) - 1, -1, -1):
        if self.messages[i].role == "assistant":
            last_assistant_idx = i
            break
    
    if last_assistant_idx != -1:
        self.messages = self.messages[:last_assistant_idx]
```

**Sources:** [mini_agent/agent.py:100-121]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/agent.py](mini_agent/agent.py)
- [tests/test_session_integration.py](tests/test_session_integration.py)

</details>



This document describes how Mini Agent manages conversation context and message history to enable long-running tasks while staying within token limits. Context Management ensures the agent can handle complex tasks by automatically summarizing conversation history when approaching model limits.

For information about the agent's execution loop where context management is invoked, see [Agent Execution Loop](4.1). For details about message structure and schemas, see [Message System](4.2).

---

## Overview

Mini Agent implements intelligent context management to handle conversations that exceed model token limits. The system continuously monitors token usage and automatically summarizes conversation history when limits are approached, enabling the agent to maintain focus on the current task without exceeding the context window.

**Key Features:**
- **Automatic token counting**: Uses the `tiktoken` library for precise estimation [mini_agent/agent.py:123-158]().
- **Smart summarization**: Preserves user messages (intents) while condensing agent execution steps [mini_agent/agent.py:180-188]().
- **Dual token tracking**: Compares both local estimations and actual API-reported usage [mini_agent/agent.py:189-192]().
- **Configurable limits**: Summary threshold is adjustable via `token_limit` [mini_agent/agent.py:55-60]().
- **Loop prevention**: Uses a skip-flag mechanism to avoid consecutive summarization triggers [mini_agent/agent.py:84-85]().

**Sources:** [mini_agent/agent.py:45-85](), [mini_agent/agent.py:180-192]()

---

## Context Management Architecture

The following diagram illustrates how context management is integrated into the `Agent.run()` execution flow.

### Logic Flow: Token Monitoring and Summarization
```mermaid
flowchart TD
    Start["Agent.run() Step Start"]
    CheckSum["_summarize_messages()"]
    EstTokens["_estimate_tokens()"]
    CheckLimit{"Estimated > token_limit<br/>OR<br/>api_total_tokens > token_limit?"}
    
    SkipCheck{"_skip_next_token_check?"}
    
    DoSum["Perform Summarization Loop"]
    UpdateMsgs["Replace self.messages"]
    SetSkip["Set _skip_next_token_check = True"]
    
    CallLLM["llm.generate()"]
    UpdateAPI["Update self.api_total_tokens<br/>from response.usage"]
    ClearSkip["Set _skip_next_token_check = False"]

    Start --> CheckSum
    CheckSum --> SkipCheck
    SkipCheck -- "Yes" --> ClearSkip
    SkipCheck -- "No" --> EstTokens
    EstTokens --> CheckLimit
    
    CheckLimit -- "Yes" --> DoSum
    DoSum --> UpdateMsgs
    UpdateMsgs --> SetSkip
    SetSkip --> CallLLM
    
    CheckLimit -- "No" --> CallLLM
    ClearSkip --> CallLLM
    
    CallLLM --> UpdateAPI
```
**Diagram: Context Management Logic Flow**

**Sources:** [mini_agent/agent.py:193-205](), [mini_agent/agent.py:321-387]()

---

## Token Counting System

### Precise Estimation with Tiktoken
The `Agent` class uses the `tiktoken` library to calculate the token count of the current `self.messages` history. It defaults to the `cl100k_base` encoder, which is compatible with GPT-4, Claude, and modern Mixtral models [mini_agent/agent.py:123-130]().

The estimation includes:
- **Text content**: Encoded strings or dictionary blocks [mini_agent/agent.py:139-145]().
- **Thinking blocks**: The internal reasoning generated by models like Claude 3.7 [mini_agent/agent.py:148-149]().
- **Tool calls**: JSON-stringified representations of tool requests [mini_agent/agent.py:152-153]().
- **Metadata overhead**: A fixed 4-token overhead per message to account for role markers [mini_agent/agent.py:156]().

### Fallback Mechanism
If `tiktoken` is unavailable, the agent falls back to a character-based estimation using a ratio of approximately 2.5 characters per token [mini_agent/agent.py:160-178]().

**Sources:** [mini_agent/agent.py:123-178]()

---

## Summarization Strategy

When the `token_limit` (default: 80,000) is exceeded, the agent triggers `_summarize_messages()` [mini_agent/agent.py:180-192]().

### The [Assistant Execution Summary] Pattern
The agent uses a specific pattern to condense history while preserving user intent:
1. **Preserve User Messages**: All messages with `role="user"` are kept intact [mini_agent/agent.py:184]().
2. **Group Execution Rounds**: Messages between two user messages (Assistant responses and Tool results) are identified as an "execution round" [mini_agent/agent.py:185]().
3. **Summarize Rounds**: Each execution round is sent to the LLM to be condensed into a concise summary [mini_agent/agent.py:262-280]().
4. **Inject Summaries**: The original execution messages are replaced by a single user-role message containing the header `[Assistant Execution Summary]` [mini_agent/agent.py:246-248]().

### Summarization LLM Call
The `_create_summary` method initiates a separate, internal LLM call with a specialized system prompt [mini_agent/agent.py:282-300](). This prompt instructs the model to:
- Focus on tasks completed and tools called.
- Keep key execution results and findings.
- Maintain a limit of 1000 words.

**Sources:** [mini_agent/agent.py:180-260](), [mini_agent/agent.py:262-319]()

---

## Data Flow and Persistence

### In-Memory History vs. Persistent Notes
While `self.messages` manages the immediate context of the current task, the agent can persist information across different sessions using the `SessionNoteTool` [tests/test_session_integration.py:126-141]().

### Class Relationship Diagram
The following diagram bridges the high-level context concepts to the specific code entities in `mini_agent/agent.py` and `mini_agent/schema.py`.

```mermaid
classDiagram
    class Agent {
        +list~Message~ messages
        +int token_limit
        +int api_total_tokens
        +bool _skip_next_token_check
        +_estimate_tokens()
        +_summarize_messages()
        +_create_summary()
        +add_user_message(str)
    }
    
    class Message {
        +str role
        +str content
        +str thinking
        +list tool_calls
    }
    
    class LLMClient {
        +generate(list~Message~) LLMResponse
    }
    
    class LLMResponse {
        +str content
        +TokenUsage usage
    }

    Agent "1" *-- "many" Message : manages history
    Agent --> LLMClient : calls for summary
    LLMClient ..> LLMResponse : returns usage
    LLMResponse --> Agent : updates api_total_tokens
```
**Diagram: Context Management Entity Relationships**

**Sources:** [mini_agent/agent.py:45-85](), [mini_agent/schema.py:11-45]() (inferred from usage in agent.py)

---

## Session Persistence Integration

The agent's context management is tested for multi-turn consistency. The `Agent.get_history()` method returns a copy of the message list, ensuring that external modifications do not corrupt the internal state [tests/test_session_integration.py:100-123]().

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **Workspace Injection** | Appends path to system prompt | [mini_agent/agent.py:69-73]() |
| **Message Cleanup** | Removes partial results on cancellation | [mini_agent/agent.py:100-121]() |
| **History Access** | Returns `self.messages.copy()` | [mini_agent/agent.py:521-523]() |
| **Note Persistence** | `SessionNoteTool` via `memory.json` | [tests/test_session_integration.py:126-133]() |

**Sources:** [mini_agent/agent.py:69-121](), [mini_agent/agent.py:521-523](), [tests/test_session_integration.py:126-133]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/logger.py](mini_agent/logger.py)
- [mini_agent/tools/__init__.py](mini_agent/tools/__init__.py)
- [mini_agent/tools/base.py](mini_agent/tools/base.py)
- [tests/test_bash_tool.py](tests/test_bash_tool.py)

</details>



## Purpose and Scope

The Tool System is Mini Agent's extensible mechanism for enabling the agent to interact with the external world. Tools provide the agent with capabilities beyond language generation, such as reading/writing files, executing shell commands, and maintaining session notes.

This page provides a high-level overview of the tool architecture, the base interface all tools implement, and how tools are loaded and executed. For detailed documentation on specific tool categories, see:
- [Tool Overview](#5.1) — Deep dive into the `Tool` base class, `ToolResult` structure, and creating custom tools.
- [Basic Tools](#5.2) — Built-in file operations (`ReadTool`, `WriteTool`, `EditTool`), `BashTool` with background process management, and `SessionNoteTool`.
- [MCP Tools](#5.3) — Model Context Protocol integration, transport types, and server lifecycle.
- [Claude Skills](#5.4) — Claude Skills system, `SKILL.md` specification, and progressive disclosure patterns.

Sources: [mini_agent/tools/base.py:1-56](), [mini_agent/tools/__init__.py:1-17]()

---

## Architecture Overview

Mini Agent's tool system is organized into distinct tiers, all converging on a unified interface to be consumed by the `Agent`.

```mermaid
graph TB
    subgraph "Core Interface [mini_agent/tools/base.py]"
        ToolBase["Tool (Base Class)"]
        ToolResult["ToolResult (Pydantic Model)"]
    end
    
    subgraph "Tier 1: Basic Tools [mini_agent/tools/]"
        FileTools["File Operations<br/>ReadTool, WriteTool, EditTool"]
        BashTools["Shell Execution<br/>BashTool, BashOutputTool, BashKillTool"]
        NoteTools["Memory Tools<br/>SessionNoteTool, RecallNoteTool"]
    end
    
    subgraph "Tier 2: MCP Tools"
        MCPLoader["MCPLoader"]
        MCPServers["External MCP Servers<br/>(stdio/SSE/HTTP)"]
    end
    
    subgraph "Tier 3: Claude Skills"
        SkillLoader["SkillLoader"]
        SkillsSubmodule["Skills Library<br/>(Git Submodule)"]
    end
    
    ToolBase -.-> FileTools
    ToolBase -.-> BashTools
    ToolBase -.-> NoteTools
    
    MCPLoader -- "Wraps as" --> ToolBase
    SkillLoader -- "Loads as" --> ToolBase
    
    Agent["Agent Loop<br/>mini_agent/agent.py"] -- "Invokes" --> ToolBase
    ToolBase -- "Returns" --> ToolResult
```

**Tier 1: Basic Tools** are built-in Python implementations for fundamental system interactions like file I/O and shell execution. 

**Tier 2: MCP Tools** are dynamic tools loaded from external servers using the Model Context Protocol.

**Tier 3: Claude Skills** are specialized capabilities (e.g., document processing, design) loaded from a dedicated skills library.

Sources: [mini_agent/tools/base.py:16-17](), [mini_agent/tools/__init__.py:3-17](), [mini_agent/tools/bash_tool.py:7-8]()

---

## Tool Base Interface

All tools implement a common interface defined in `mini_agent/tools/base.py`. This ensures that the `Agent` can interact with any tool (whether built-in, MCP-based, or a Skill) using the same protocol.

### The Tool Class
The `Tool` class [mini_agent/tools/base.py:16-55]() requires implementation of:
- `name`: Unique identifier for the LLM.
- `description`: Instructions for the LLM on when/how to use the tool.
- `parameters`: A JSON Schema (dict) defining expected inputs.
- `execute()`: An async method containing the actual logic.

### The ToolResult Class
Every execution returns a `ToolResult` [mini_agent/tools/base.py:8-13](), which standardizes the response format:

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Indicates if the operation completed without error. |
| `content` | `str` | The primary output (STDOUT, file content, etc.). |
| `error` | `str | None` | Error details if `success` is `False`. |

Sources: [mini_agent/tools/base.py:8-55]()

---

## Natural Language to Code Mapping

The following diagram bridges the gap between the Natural Language descriptions provided to the LLM and the underlying Code Entities that perform the work.

```mermaid
graph LR
    subgraph "Natural Language Space (LLM Prompt)"
        NL_Read["'Read the contents of a file'"]
        NL_Bash["'Run a shell command'"]
        NL_Edit["'Edit a specific line in a file'"]
    end

    subgraph "Code Entity Space (mini_agent/tools/)"
        ReadTool["ReadTool<br/>file_tools.py"]
        BashTool["BashTool<br/>bash_tool.py"]
        EditTool["EditTool<br/>file_tools.py"]
        BaseExec["Tool.execute()<br/>base.py"]
    end

    NL_Read --> ReadTool
    NL_Bash --> BashTool
    NL_Edit --> EditTool
    
    ReadTool --> BaseExec
    BashTool --> BaseExec
    EditTool --> BaseExec
```

Sources: [mini_agent/tools/base.py:34-36](), [mini_agent/tools/file_tools.py:1-10](), [mini_agent/tools/bash_tool.py:1-15]()

---

## Tool Execution and Logging

When the agent executes a tool, the process is recorded by the `AgentLogger`. This ensures traceability for debugging and auditing.

### Execution Lifecycle
1. **Selection**: The LLM generates a `ToolCall` [mini_agent/schema.py:8]().
2. **Dispatch**: The `Agent` calls `execute()` on the corresponding `Tool` instance.
3. **Logging**: The `AgentLogger` records the request, response, and tool results [mini_agent/logger.py:11-17]().

### Logging Structure
The `AgentLogger` creates a log file in `~/.mini-agent/log/` [mini_agent/logger.py:25-26]() and captures:
- **LLM Requests**: Including the list of available tool names [mini_agent/logger.py:43-83]().
- **LLM Responses**: Including thinking blocks and tool calls [mini_agent/logger.py:85-120]().
- **Tool Results**: Capturing arguments, success status, and output/error content [mini_agent/logger.py:122-157]().

```mermaid
sequenceDiagram
    participant A as Agent
    participant L as AgentLogger
    participant T as Tool Instance

    A->>L: log_request(messages, tools)
    A->>T: execute(**arguments)
    T-->>A: ToolResult
    A->>L: log_tool_result(tool_name, arguments, success, content, error)
```

Sources: [mini_agent/logger.py:11-157](), [mini_agent/tools/base.py:34-36]()

---

## Category Summaries

### Basic Tools
Found in `mini_agent/tools/`, these cover file system operations and shell interactions. Notably, the `BashTool` supports background processes, which are managed by a `BackgroundShellManager` and can be inspected or terminated via `BashOutputTool` and `BashKillTool`.
For details, see [Basic Tools](#5.2).

### MCP Tools
Mini Agent acts as an MCP Host, connecting to servers defined in `mcp.json`. It supports `stdio`, `SSE`, and `HTTP` transports.
For details, see [MCP Tools](#5.3).

### Claude Skills
A collection of high-level capabilities stored as a submodule. These tools use a "Progressive Disclosure" pattern to manage large instruction sets.
For details, see [Claude Skills](#5.4).

Sources: [mini_agent/tools/__init__.py:1-17](), [tests/test_bash_tool.py:7-101]()

---

# Page: Tool Overview

# Tool Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/logger.py](mini_agent/logger.py)
- [mini_agent/tools/__init__.py](mini_agent/tools/__init__.py)
- [mini_agent/tools/base.py](mini_agent/tools/base.py)
- [tests/test_bash_tool.py](tests/test_bash_tool.py)
- [tests/test_tool_schema.py](tests/test_tool_schema.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



## Purpose and Scope

This document explains the foundational architecture of Mini Agent's tool system, including the `Tool` base class, the `ToolResult` structure, tool execution flow, and guidelines for creating custom tools. Mini Agent uses a unified interface that allows the agent to extend its capabilities through built-in tools, Model Context Protocol (MCP) servers, and Claude Skills.

## Tool Base Class Architecture

All tools in Mini Agent inherit from the `Tool` base class defined in `mini_agent/tools/base.py`. This class provides a standardized interface for tool discovery, schema generation for different LLM providers (Anthropic and OpenAI), and execution.

### Core Tool Interface

The `Tool` base class is an abstract interface requiring implementations to provide specific properties and an execution method.

**Tool Class Structure Diagram**

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        +name: str
        +description: str
        +parameters: dict[str, Any]
        +execute(*args, **kwargs) ToolResult
        +to_schema() dict
        +to_openai_schema() dict
    }
    
    class ToolResult {
        +success: bool
        +content: str
        +error: str | None
    }
    
    class ReadTool {
        +name: "read_file"
        +execute(path: str) ToolResult
    }
    
    class BashTool {
        +name: "bash"
        +execute(command: str, run_in_background: bool) ToolResult
    }
    
    class SessionNoteTool {
        +name: "session_note"
        +execute(action: str, **kwargs) ToolResult
    }
    
    Tool <|-- ReadTool
    Tool <|-- BashTool
    Tool <|-- SessionNoteTool
    Tool ..> ToolResult : returns
```
Sources: [mini_agent/tools/base.py:8-55](), [mini_agent/tools/__init__.py:3-17]()

### Tool Properties and Schema

Each tool must implement three properties that define how the LLM perceives and interacts with it:

| Property | Type | Role |
|----------|------|------|
| `name` | `str` | The unique identifier used by the LLM to call the tool. |
| `description` | `str` | A natural language explanation of what the tool does and when to use it. |
| `parameters` | `dict` | A JSON Schema defining the input arguments, types, and required fields. |

The `Tool` class provides two methods to export these properties into provider-specific formats:
- `to_schema()`: Converts the tool into the Anthropic tool format, nesting parameters under `input_schema` [mini_agent/tools/base.py:38-44]().
- `to_openai_schema()`: Converts the tool into the OpenAI "function" format [mini_agent/tools/base.py:46-55]().

### ToolResult Structure

The `ToolResult` class (a Pydantic `BaseModel`) standardizes the output of every tool execution [mini_agent/tools/base.py:8-13]():
- `success` (bool): Indicates if the tool completed its task without unhandled exceptions.
- `content` (str): The main output of the tool (e.g., file contents, command output).
- `error` (str | None): A descriptive error message if `success` is `False`.

## Tool Execution Flow

Tools are integrated into the agent's main loop. The agent acts as a coordinator between the LLM's intent and the Python implementation of the tool.

**Natural Language to Code Execution Flow**

```mermaid
sequenceDiagram
    participant LLM as "LLM (Anthropic/OpenAI)"
    participant Agent as "Agent Class (mini_agent/agent.py)"
    participant Tool as "Tool Implementation (mini_agent/tools/*)"
    participant Logger as "AgentLogger (mini_agent/logger.py)"

    Note over LLM, Tool: Natural Language Space to Code Entity Space
    LLM->>Agent: ToolCall (name="bash", arguments={"command": "ls"})
    Agent->>Logger: log_request() with tool calls
    Agent->>Tool: find tool by name and await Tool.execute(**arguments)
    
    activate Tool
    Tool->>Tool: Perform Logic (e.g. subprocess.run)
    Tool-->>Agent: return ToolResult(success=True, content="file1.txt...")
    deactivate Tool

    Agent->>Logger: log_tool_result(tool_name, arguments, success, content)
    Agent->>Agent: Create Message(role="tool", content=result.content)
    Agent->>LLM: Send updated history with Tool Result
```
Sources: [mini_agent/logger.py:122-157](), [mini_agent/tools/base.py:34-36](), [tests/test_bash_tool.py:15-21]()

### Logging and Persistence
The `AgentLogger` tracks every tool interaction. The `log_tool_result` method records the tool name, arguments used, and the final result (success or failure) into a timestamped log file located in `~/.mini-agent/log/` [mini_agent/logger.py:25-41](), [mini_agent/logger.py:122-157]().

## Creating Custom Tools

To extend the agent, developers subclass `Tool` and implement the abstract properties.

### Implementation Pattern

1. **Inherit**: Create a class inheriting from `mini_agent.tools.base.Tool`.
2. **Define Metadata**: Implement `name`, `description`, and `parameters`.
3. **Implement Logic**: Define the `async def execute` method.

**Custom Tool Logic Diagram**

```mermaid
flowchart TD
    Start["Call Tool.execute(**kwargs)"] --> Validate["Internal Logic Processing"]
    Validate --> Try{"try...except block"}
    Try -->|Success| SuccessRes["Return ToolResult(success=True, content=...)"]
    Try -->|Failure| ErrorRes["Return ToolResult(success=False, error=str(e))"]
    SuccessRes --> End["Agent adds result to Message history"]
    ErrorRes --> End
```
Sources: [mini_agent/tools/base.py:16-36](), [tests/test_tool_schema.py:10-36]()

### Example: Mock Weather Tool
A typical implementation defines the JSON Schema for its parameters to guide the LLM's input generation:

```python
class MockWeatherTool(Tool):
    @property
    def name(self) -> str:
        return "get_weather"

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "Location name"}
            },
            "required": ["location"],
        }

    async def execute(self, location: str) -> ToolResult:
        # Implementation logic here
        return ToolResult(success=True, content=f"Weather in {location} is sunny.")
```
Sources: [tests/test_tool_schema.py:10-36]()

## Tool Categories Overview

Mini Agent classifies tools into functional groups:

| Category | Description | Key Files |
|----------|-------------|-----------|
| **File Tools** | Operations for reading, writing, and editing local files. | `mini_agent/tools/file_tools.py` |
| **Bash Tools** | Executes shell commands with support for background processes. | `mini_agent/tools/bash_tool.py` |
| **Note Tools** | Manages session-specific and persistent notes for context. | `mini_agent/tools/note_tool.py` |
| **MCP Tools** | Tools dynamically loaded via the Model Context Protocol. | (Managed via loaders) |

Sources: [mini_agent/tools/__init__.py:1-17](), [tests/test_bash_tool.py:7-8]()

---

# Page: Basic Tools

# Basic Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/config/mcp-example.json](mini_agent/config/mcp-example.json)
- [mini_agent/tools/bash_tool.py](mini_agent/tools/bash_tool.py)
- [mini_agent/tools/file_tools.py](mini_agent/tools/file_tools.py)
- [mini_agent/tools/note_tool.py](mini_agent/tools/note_tool.py)
- [scripts/setup-config.ps1](scripts/setup-config.ps1)
- [scripts/setup-config.sh](scripts/setup-config.sh)
- [tests/test_note_tool.py](tests/test_note_tool.py)

</details>



## Purpose and Scope

This document describes the built-in basic tools that provide fundamental capabilities for Mini Agent. These tools implement core file system operations, shell command execution, and persistent memory management. They are always available to the agent and form the foundation for task execution.

For information about extending the agent with external capabilities, see [5.3 MCP Tools]() and [5.4 Claude Skills](). For the underlying tool architecture and how to create custom tools, see [5.1 Tool Overview]().

---

## Overview

Basic Tools are categorized into three areas of built-in capabilities:

| Tool Category | Tools | Purpose |
|--------------|-------|---------|
| **File Operations** | `read_file`, `write_file`, `edit_file` | Read, write, and modify files in the workspace |
| **Shell Execution** | `bash`, `bash_output`, `bash_kill` | Execute commands and manage processes |
| **Persistent Memory** | `record_note`, `recall_notes` | Store and retrieve information across sessions |

All basic tools inherit from the `Tool` base class defined in [mini_agent/tools/base.py]() and implement the standard tool interface:
- `name`: Unique tool identifier.
- `description`: LLM-readable description.
- `parameters`: JSON Schema for tool arguments.
- `execute()`: Async method that performs the tool operation.

Sources: [mini_agent/tools/bash_tool.py:15-15](), [mini_agent/tools/file_tools.py:63-63](), [mini_agent/tools/note_tool.py:17-17]()

---

## Architecture Overview

**Basic Tools Component Structure**

```mermaid
graph TB
    subgraph "Tool Base System [mini_agent/tools/base.py]"
        ToolBase["Tool<br/>- name<br/>- description<br/>- parameters<br/>- execute()"]
        ToolResult["ToolResult<br/>- success: bool<br/>- content: str<br/>- error: str | None"]
    end
    
    subgraph "File Operations [mini_agent/tools/file_tools.py]"
        ReadTool["ReadTool<br/>read_file"]
        WriteTool["WriteTool<br/>write_file"]
        EditTool["EditTool<br/>edit_file"]
        TruncateFn["truncate_text_by_tokens()"]
    end
    
    subgraph "Shell Execution [mini_agent/tools/bash_tool.py]"
        BashTool["BashTool<br/>bash"]
        BashOutputTool["BashOutputTool<br/>bash_output"]
        BashKillTool["BashKillTool<br/>bash_kill"]
        BGShellMgr["BackgroundShellManager<br/>- _shells: dict<br/>- _monitor_tasks: dict"]
        BGShell["BackgroundShell<br/>- output_lines: list<br/>- status: str"]
    end
    
    subgraph "Persistent Memory [mini_agent/tools/note_tool.py]"
        SessionNoteTool["SessionNoteTool<br/>record_note"]
        RecallNoteTool["RecallNoteTool<br/>recall_notes"]
        MemoryFile[".agent_memory.json"]
    end
    
    ToolBase -.-> ReadTool
    ToolBase -.-> WriteTool
    ToolBase -.-> EditTool
    ToolBase -.-> BashTool
    ToolBase -.-> BashOutputTool
    ToolBase -.-> BashKillTool
    ToolBase -.-> SessionNoteTool
    ToolBase -.-> RecallNoteTool
    
    ReadTool --> TruncateFn
    BashTool --> BGShellMgr
    BashOutputTool --> BGShellMgr
    BashKillTool --> BGShellMgr
    BGShellMgr --> BGShell
    
    SessionNoteTool --> MemoryFile
    RecallNoteTool --> MemoryFile
    
    BashOutputResult["BashOutputResult<br/>(extends ToolResult)<br/>- stdout: str<br/>- stderr: str<br/>- exit_code: int<br/>- bash_id: str | None"]
    ToolResult -.-> BashOutputResult
```

Sources: [mini_agent/tools/bash_tool.py:18-50](), [mini_agent/tools/bash_tool.py:52-106](), [mini_agent/tools/bash_tool.py:108-215](), [mini_agent/tools/file_tools.py:11-60](), [mini_agent/tools/note_tool.py:17-126]()

---

## File Operations

File operation tools provide access to the workspace directory. All file paths are relative to the configured `workspace_dir`.

### Read File Tool (`ReadTool`)

**Tool Name:** `read_file`
**Implementation:** [mini_agent/tools/file_tools.py:63-153]()

The `ReadTool` includes line numbers in the format `LINE_NUMBER|LINE_CONTENT` (1-indexed) to help the LLM reference specific code sections [mini_agent/tools/file_tools.py:81-85]().

**Parameters:**
- `path` (string, required): Absolute or relative path.
- `offset` (integer, optional): Starting line number (1-indexed).
- `limit` (integer, optional): Number of lines to read.

**Token Truncation:**
To prevent context overflow, `ReadTool` uses `truncate_text_by_tokens` with a 32,000 token limit [mini_agent/tools/file_tools.py:147-148](). It keeps the head and tail of the file while removing the middle [mini_agent/tools/file_tools.py:43-60]().

### Write File Tool (`WriteTool`)

**Tool Name:** `write_file`
**Implementation:** [mini_agent/tools/file_tools.py:155-212]()

Writes or overwrites file contents. It automatically creates parent directories if they do not exist [mini_agent/tools/file_tools.py:204-204]().

### Edit File Tool (`EditTool`)

**Tool Name:** `edit_file`
**Implementation:** [mini_agent/tools/file_tools.py:215-308]()

Performs precise search-and-replace using `old_str` and `new_str`. This is preferred over `write_file` for large files to minimize token usage and accidental overwrites.

Sources: [mini_agent/tools/file_tools.py:11-308]()

---

## Shell Execution Tools

Shell execution tools support both Unix/Linux (bash) and Windows (PowerShell) [mini_agent/tools/bash_tool.py:1-4]().

### Bash Tool (`BashTool`)

**Tool Name:** `bash`
**Implementation:** [mini_agent/tools/bash_tool.py:217-439]()

Supports foreground execution (blocking) and background execution (non-blocking) via the `run_in_background` parameter [mini_agent/tools/bash_tool.py:302-302]().

**Background Process Flow:**

```mermaid
sequenceDiagram
    participant Agent
    participant BashTool
    participant BGShellMgr["BackgroundShellManager"]
    participant MonitorTask
    participant Process
    
    Agent->>BashTool: execute(command, run_in_background=true)
    BashTool->>Process: create_subprocess_shell()
    BashTool->>BGShellMgr: add(BackgroundShell)
    BashTool->>BGShellMgr: start_monitor(bash_id)
    BGShellMgr->>MonitorTask: asyncio.create_task(monitor())
    BashTool-->>Agent: BashOutputResult(bash_id="uuid")
    
    loop Monitoring
        MonitorTask->>Process: readline()
        Process-->>MonitorTask: line
        MonitorTask->>BGShellMgr: shell.add_output(line)
    end
```

Sources: [mini_agent/tools/bash_tool.py:136-180](), [mini_agent/tools/bash_tool.py:309-331]()

### Bash Output Tool (`BashOutputTool`)

**Tool Name:** `bash_output`
**Implementation:** [mini_agent/tools/bash_tool.py:441-533]()

Retrieves **new** output since the last check from a background process [mini_agent/tools/bash_tool.py:446-449](). It supports an optional `filter_str` (regex) to narrow down results [mini_agent/tools/bash_tool.py:514-522]().

### Bash Kill Tool (`BashKillTool`)

**Tool Name:** `bash_kill`
**Implementation:** [mini_agent/tools/bash_tool.py:535-618]()

Terminates a background process. It attempts a graceful termination (`SIGTERM`) first, waiting 5 seconds before forcing a kill (`SIGKILL`) [mini_agent/tools/bash_tool.py:96-106]().

Sources: [mini_agent/tools/bash_tool.py:191-215](), [mini_agent/tools/bash_tool.py:441-618]()

---

## Session Note Tool

Mini Agent provides a persistent memory system via `record_note` and `recall_notes`.

### Recording and Recalling Notes

| Tool | Class | Purpose |
|------|-------|---------|
| `record_note` | `SessionNoteTool` | Saves a fact or preference to a JSON file. |
| `recall_notes` | `RecallNoteTool` | Retrieves previously saved notes, optionally filtered by category. |

**Implementation Details:**
- **Storage:** Notes are stored in a JSON file (default: `./workspace/.agent_memory.json`) [mini_agent/tools/note_tool.py:31-31]().
- **Data Schema:** Each note contains a `timestamp`, `category`, and `content` [mini_agent/tools/note_tool.py:106-110]().
- **Lazy Loading:** The directory and file are only created when the first note is recorded [mini_agent/tools/note_tool.py:38-38]().

**Example Data Flow:**
1. `SessionNoteTool.execute(content="Python 3.12", category="env")` [mini_agent/tools/note_tool.py:91-125]().
2. `RecallNoteTool.execute(category="env")` [mini_agent/tools/note_tool.py:163-213]().

Sources: [mini_agent/tools/note_tool.py:1-214](), [tests/test_note_tool.py:12-54]()

---

## Configuration and Setup

The tools rely on the configuration directory usually located at `~/.mini-agent/config` [scripts/setup-config.sh:16-16]().

- **`config.yaml`**: Defines the `workspace_dir` and LLM parameters.
- **`mcp.json`**: Configures external Model Context Protocol servers [mini_agent/config/mcp-example.json:1-29]().

The setup scripts (`setup-config.sh` and `setup-config.ps1`) automate the creation of these directories and the downloading of template files [scripts/setup-config.sh:23-69](), [scripts/setup-config.ps1:34-95]().

Sources: [scripts/setup-config.sh:1-98](), [scripts/setup-config.ps1:1-125]()

---

# Page: MCP Tools

# MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/tools/mcp_loader.py](mini_agent/tools/mcp_loader.py)
- [tests/test_mcp.py](tests/test_mcp.py)

</details>



MCP (Model Context Protocol) Tools extend Mini Agent's capabilities by connecting to external MCP servers. This page documents the MCP integration architecture, connection types, timeout handling, and configuration.

For information about the base Tool interface that all MCP tools implement, see [Tool Overview](#5.1). For details on configuring MCP servers in `mcp.json`, see [MCP Configuration](#7.3). For other tool types, see [Basic Tools](#5.2) and [Claude Skills](#5.4).

## Overview

MCP Tools provide a standardized way to integrate external services and capabilities into Mini Agent. The MCP system dynamically loads tools from configured servers at runtime, wrapping them as `Tool` objects that the agent can invoke.

Key characteristics:
- **Dynamic Loading**: Tools are discovered and loaded from MCP servers at startup.
- **Multiple Transports**: Supports stdio, SSE, and streamable HTTP connections.
- **Timeout Protection**: Configurable timeouts prevent hung connections and long-running operations.
- **Automatic Cleanup**: Connection lifecycle managed automatically.

The system is implemented in [mini_agent/tools/mcp_loader.py:1-434]() and provides two pre-configured servers:
- **Memory Server**: Knowledge graph-based long-term memory (enabled by default).
- **MiniMax Search**: Web search and browsing capabilities (requires API keys).

Sources: [mini_agent/tools/mcp_loader.py:1-58](), [mini_agent/tools/mcp_loader.py:60-121]()

## MCP Integration Architecture

The following diagram shows how MCP tools integrate with the Mini Agent system, mapping natural language concepts to code entities.

**MCP System Integration with Code Entities**

```mermaid
graph TB
    subgraph "Agent Core"
        Agent["Agent<br/>(agent.py)"]
        ToolList["tools: list[Tool]"]
    end
    
    subgraph "MCP Loader Module<br/>(mcp_loader.py)"
        LoadFunc["load_mcp_tools_async()<br/>Line 330"]
        ResolveConfig["_resolve_mcp_config_path()<br/>Line 299"]
        DetermineType["_determine_connection_type()<br/>Line 288"]
        GlobalConnections["_mcp_connections<br/>Line 285"]
        CleanupFunc["cleanup_mcp_connections()<br/>Line 428"]
    end
    
    subgraph "Connection Management"
        MCPServerConnection["MCPServerConnection<br/>Line 122"]
        ConnectMethod["connect() -> bool<br/>Line 171"]
        DisconnectMethod["disconnect()<br/>Line 269"]
    end
    
    subgraph "Tool Wrapping"
        MCPTool["MCPTool(Tool)<br/>Line 60"]
        ExecuteMethod["execute(**kwargs)<br/>Line 89"]
        ClientSession["session: ClientSession<br/>mcp library"]
    end
    
    subgraph "Timeout System"
        TimeoutConfig["MCPTimeoutConfig<br/>Line 22"]
        SetTimeout["set_mcp_timeout_config()<br/>Line 34"]
        GetTimeout["get_mcp_timeout_config()<br/>Line 55"]
        DefaultConfig["_default_timeout_config<br/>Line 31"]
    end
    
    subgraph "Configuration"
        McpJson["mcp.json"]
        ServerDef["mcpServers: dict"]
    end
    
    Agent --> LoadFunc
    LoadFunc --> ResolveConfig
    ResolveConfig --> McpJson
    LoadFunc --> ServerDef
    LoadFunc --> DetermineType
    LoadFunc --> MCPServerConnection
    MCPServerConnection --> ConnectMethod
    ConnectMethod --> ClientSession
    MCPServerConnection --> MCPTool
    MCPTool --> ExecuteMethod
    ExecuteMethod --> ClientSession
    MCPTool --> ToolList
    MCPServerConnection --> GlobalConnections
    
    SetTimeout --> DefaultConfig
    GetTimeout --> DefaultConfig
    DefaultConfig --> ConnectMethod
    DefaultConfig --> ExecuteMethod
    
    Agent --> CleanupFunc
    CleanupFunc --> DisconnectMethod
    DisconnectMethod --> GlobalConnections
```

Sources: [mini_agent/tools/mcp_loader.py:60-120](), [mini_agent/tools/mcp_loader.py:122-282](), [mini_agent/tools/mcp_loader.py:330-426]()

## Connection Types

MCP tools support multiple transport protocols for connecting to servers. The connection type is determined automatically or specified explicitly in the configuration.

**Connection Type Selection Flow**

```mermaid
flowchart TD
    Start["Server Config"] --> CheckExplicit{"Has 'type'<br/>field?"}
    
    CheckExplicit -->|Yes| ValidateType{"Type valid?<br/>(stdio/sse/http/streamable_http)"}
    ValidateType -->|Yes| UseExplicit["Use explicit type"]
    ValidateType -->|No| CheckUrl
    
    CheckExplicit -->|No| CheckUrl{"Has 'url'<br/>field?"}
    
    CheckUrl -->|Yes| DefaultStreamable["Default:<br/>streamable_http"]
    CheckUrl -->|No| DefaultStdio["Default:<br/>stdio"]
    
    UseExplicit --> End["Connection Type<br/>Determined"]
    DefaultStreamable --> End
    DefaultStdio --> End
```

### Connection Type Details

| Connection Type | Use Case | Required Config | Implementation |
|-----------------|----------|-----------------|----------------|
| **stdio** | Local processes via stdin/stdout | `command`, `args` | [mcp_loader.py:234-237]() |
| **sse** | Server-Sent Events over HTTP | `url` | [mcp_loader.py:239-251]() |
| **streamable_http** | Bidirectional HTTP streaming | `url` | [mcp_loader.py:253-267]() |
| **http** | Standard HTTP requests | `url` | Same as streamable_http |

Sources: [mini_agent/tools/mcp_loader.py:18-19](), [mini_agent/tools/mcp_loader.py:288-296](), [tests/test_mcp.py:34-81]()

## MCPTool Class

The `MCPTool` class wraps individual tools from MCP servers, implementing the standard `Tool` interface used throughout Mini Agent.

### Class Structure

```python
class MCPTool(Tool):
    def __init__(
        self,
        name: str,
        description: str,
        parameters: dict[str, Any],
        session: ClientSession,
        execute_timeout: float | None = None,
    )
```

**Key Components:**
- **name**: Tool identifier from MCP server [mini_agent/tools/mcp_loader.py:71]().
- **description**: Tool description for LLM understanding [mini_agent/tools/mcp_loader.py:72]().
- **parameters**: JSON Schema defining tool inputs [mini_agent/tools/mcp_loader.py:73]().
- **session**: Active MCP `ClientSession` for tool invocation [mini_agent/tools/mcp_loader.py:74]().
- **execute_timeout**: Per-tool execution timeout override [mini_agent/tools/mcp_loader.py:75]().

### Tool Execution with Timeout

The execution method wraps the MCP `call_tool` operation with timeout protection:

```python
async def execute(self, **kwargs) -> ToolResult:
    """Execute MCP tool via the session with timeout protection."""
    timeout = self._execute_timeout or _default_timeout_config.execute_timeout
    
    try:
        async with asyncio.timeout(timeout):
            result = await self._session.call_tool(self._name, arguments=kwargs)
        # Process result...
```

**MCP Tool Execution Flow with Timeout**

```mermaid
flowchart TD
    Start["execute(**kwargs)"] --> GetTimeout["timeout = execute_timeout<br/>or global default"]
    
    GetTimeout --> StartTimer["Start asyncio.timeout(timeout)"]
    StartTimer --> CallTool["session.call_tool(name, arguments)"]
    
    CallTool --> CheckResponse{"Response<br/>received?"}
    CheckResponse -->|Within timeout| ProcessResult["Process result.content"]
    CheckResponse -->|Timeout| TimeoutError["TimeoutError raised"]
    
    ProcessResult --> ParseContent["Parse content items<br/>(text, etc.)"]
    ParseContent --> CheckError{"result.isError?"}
    CheckError -->|No| SuccessResult["ToolResult(success=True)"]
    CheckError -->|Yes| ErrorResult["ToolResult(success=False,<br/>error='Tool returned error')"]
    
    TimeoutError --> TimeoutResult["ToolResult(success=False,<br/>error='Timed out after Xs')"]
    
    SuccessResult --> Return["Return ToolResult"]
    ErrorResult --> Return
    TimeoutResult --> Return
```

Sources: [mini_agent/tools/mcp_loader.py:60-120](), [mini_agent/tools/mcp_loader.py:89-119]()

## MCPServerConnection Class

The `MCPServerConnection` class manages the lifecycle of a connection to a single MCP server.

### Initialization Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `name` | str | Server identifier | Required |
| `connection_type` | ConnectionType | Transport protocol | "stdio" |
| `command` | str \| None | Command for stdio | None |
| `args` | list[str] \| None | Command arguments | [] |
| `env` | dict[str, str] \| None | Environment variables | {} |
| `url` | str \| None | URL for HTTP/SSE | None |
| `headers` | dict[str, str] \| None | HTTP headers | {} |
| `connect_timeout` | float \| None | Connection timeout override | None |
| `execute_timeout` | float \| None | Execution timeout override | None |
| `sse_read_timeout` | float \| None | SSE read timeout override | None |

### Connection Lifecycle

**MCP Server Connection Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Initialized: MCPServerConnection()
    
    Initialized --> Connecting: connect()
    Connecting --> Connected: Success
    Connecting --> Failed: Timeout/Error
    
    Connected --> LoadingTools: session.list_tools()
    LoadingTools --> Ready: Wrap as MCPTool
    LoadingTools --> Failed: Error
    
    Ready --> Disconnecting: disconnect()
    Failed --> Disconnecting: disconnect()
    
    Disconnecting --> [*]: Cleanup complete
    
    note right of Connecting
        With timeout protection
        Per-server or global config
    end note
    
    note right of Ready
        Tools added to _mcp_connections
        Available for agent execution
    end note
```

### Connection Method Implementation

The `connect()` method handles the full connection and tool discovery process:

1. **Create exit stack**: Manages async context cleanup [mini_agent/tools/mcp_loader.py:176]().
2. **Apply timeout**: Wraps connection in `asyncio.timeout` [mini_agent/tools/mcp_loader.py:179]().
3. **Establish transport**: stdio, SSE, or streamable HTTP [mini_agent/tools/mcp_loader.py:180-185]().
4. **Enter session**: Create MCP `ClientSession` [mini_agent/tools/mcp_loader.py:188]().
5. **Initialize session**: Complete MCP handshake [mini_agent/tools/mcp_loader.py:192]().
6. **List tools**: Retrieve available tools from server [mini_agent/tools/mcp_loader.py:195]().
7. **Wrap tools**: Create `MCPTool` instances [mini_agent/tools/mcp_loader.py:199-208]().

Sources: [mini_agent/tools/mcp_loader.py:122-233](), [mini_agent/tools/mcp_loader.py:171-232]()

## Loading MCP Tools

The `load_mcp_tools_async()` function is the main entry point for loading all configured MCP servers.

### Load Process

**MCP Tools Loading Sequence**

```mermaid
sequenceDiagram
    participant A as Agent Init
    participant L as load_mcp_tools_async()
    participant R as _resolve_mcp_config_path()
    participant C as MCPServerConnection
    participant S as MCP Server
    participant G as _mcp_connections
    
    A->>L: load_mcp_tools_async("mcp.json")
    L->>R: Resolve config path
    R-->>L: Path or fallback to mcp-example.json
    
    L->>L: Parse JSON config
    L->>L: Get mcpServers dict
    
    loop For each server
        L->>L: Check if disabled
        L->>L: Determine connection type
        L->>C: Create MCPServerConnection
        C->>S: connect() with timeout
        S-->>C: Return tools list
        C->>C: Wrap as MCPTool instances
        C-->>L: Return tools
        L->>G: Add connection to registry
    end
    
    L-->>A: Return list[Tool]
```

### Configuration File Resolution

The system attempts to load `mcp.json` with automatic fallback logic in `_resolve_mcp_config_path` [mini_agent/tools/mcp_loader.py:299-328]():

1. **Check specified path**: Use if exists.
2. **Fallback to example**: If looking for `mcp.json`, try `mcp-example.json` in the same directory.
3. **Return None**: If neither exists.

### Server Configuration Validation

Before connecting, the loader validates required fields for each connection type [mini_agent/tools/mcp_loader.py:379-415]():

- **stdio**: Requires `command`.
- **sse/http/streamable_http**: Requires `url`.

Sources: [mini_agent/tools/mcp_loader.py:299-328](), [mini_agent/tools/mcp_loader.py:330-426](), [mini_agent/tools/mcp_loader.py:379-415]()

## Timeout Configuration

The MCP system provides configurable timeouts to prevent hung connections and long-running operations.

### Timeout Types

| Timeout Type | Purpose | Default | Scope |
|--------------|---------|---------|-------|
| **connect_timeout** | Max time to establish connection | 10.0s | Per-connection attempt |
| **execute_timeout** | Max time for tool execution | 60.0s | Per-tool call |
| **sse_read_timeout** | Max time to read SSE stream | 120.0s | SSE connections only |

### Timeout Configuration Hierarchy

Timeouts are resolved in this priority order:

1. **Per-server override** in `mcp.json` [mini_agent/tools/mcp_loader.py:151-153]().
2. **Global configuration** via `set_mcp_timeout_config()` [mini_agent/tools/mcp_loader.py:34-53]().
3. **Default values** in `MCPTimeoutConfig` [mini_agent/tools/mcp_loader.py:25-27]().

### Global Timeout Configuration

Set global defaults for all MCP servers using `set_mcp_timeout_config` [mini_agent/tools/mcp_loader.py:34]().

```python
from mini_agent.tools.mcp_loader import set_mcp_timeout_config

# Set global timeouts
set_mcp_timeout_config(
    connect_timeout=15.0,    # 15 seconds to connect
    execute_timeout=90.0,     # 90 seconds for tool execution
    sse_read_timeout=180.0    # 3 minutes for SSE reads
)
```

Sources: [mini_agent/tools/mcp_loader.py:22-58](), [mini_agent/tools/mcp_loader.py:159-170](), [tests/test_mcp.py:160-220]()

## Cleanup and Connection Management

MCP connections are managed globally and must be cleaned up properly to avoid orphaned processes or open streams.

### Global Connection Registry

All active connections are stored in a module-level registry:

```python
# Global connections registry
_mcp_connections: list[MCPServerConnection] = []
```

Connections are added during loading [mini_agent/tools/mcp_loader.py:413]() and must be explicitly cleaned up using `cleanup_mcp_connections()` [mini_agent/tools/mcp_loader.py:428]().

### Disconnect Process

Each connection's `disconnect()` method [mini_agent/tools/mcp_loader.py:269-282]():
1. Closes the `AsyncExitStack` managing the session.
2. Handles cleanup exceptions (e.g., from anyio cancel scopes).
3. Sets `session` and `exit_stack` to `None`.

Sources: [mini_agent/tools/mcp_loader.py:269-282](), [mini_agent/tools/mcp_loader.py:284-286](), [mini_agent/tools/mcp_loader.py:428-434]()

---

# Page: Claude Skills

# Claude Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/06_tool_schema_demo.py](examples/06_tool_schema_demo.py)
- [mini_agent/tools/skill_loader.py](mini_agent/tools/skill_loader.py)
- [tests/test_markdown_links.py](tests/test_markdown_links.py)
- [tests/test_skill_loader.py](tests/test_skill_loader.py)

</details>



This page documents the Claude Skills system in Mini Agent, which provides a framework for loading and managing professional capability packages. Skills are structured instruction sets that guide the agent in performing complex, domain-specific tasks. For information about basic built-in tools, see [Basic Tools](#5.2). For information about MCP-based tools, see [MCP Tools](#5.3).

## Overview

The Claude Skills system integrates Anthropic's official skills repository as a git submodule, providing 15+ professional capabilities for document processing, design, testing, and development. Skills are defined in `SKILL.md` files with YAML frontmatter and Markdown content, loaded dynamically at runtime, and injected into the agent's system prompt using progressive disclosure to minimize token usage.

**Sources:** [mini_agent/tools/skill_loader.py:1-257](), [README.md:12-12](), [README.md:269-290]()

## Skills Architecture

The skills system consists of three main components: the `Skill` dataclass for representing loaded skills, the `SkillLoader` class for discovering and loading skills, and path processing logic for converting relative references to absolute paths.

### Architecture Overview
```mermaid
graph TB
    subgraph "Skills Directory Structure"
        SkillsDir["skills/ Directory<br/>(Git Submodule)"]
        SkillA["pdf/SKILL.md"]
        SkillB["docx/SKILL.md"]
        SkillC["canvas-design/SKILL.md"]
        ScriptsA["pdf/scripts/"]
        RefsA["pdf/references/"]
    end
    
    subgraph "Skill Loader Components"
        LoaderClass["SkillLoader Class<br/>skills_dir: Path<br/>loaded_skills: Dict[str, Skill]"]
        DiscoverMethod["discover_skills()<br/>Recursively find SKILL.md"]
        LoadMethod["load_skill(skill_path)<br/>Parse YAML + content"]
        ProcessPaths["_process_skill_paths()<br/>Convert relative → absolute"]
    end
    
    subgraph "Skill Data Structure"
        SkillData["Skill Dataclass<br/>name, description, content<br/>license, allowed_tools<br/>metadata, skill_path"]
        ToPrompt["to_prompt()<br/>Format for injection"]
    end
    
    subgraph "Agent Integration"
        MetadataPrompt["get_skills_metadata_prompt()<br/>Progressive Disclosure Level 1"]
        FullPrompt["Individual Skill.to_prompt()<br/>Full content on demand"]
        AgentSystemPrompt["Agent System Prompt"]
    end
    
    SkillsDir --> SkillA
    SkillsDir --> SkillB
    SkillsDir --> SkillC
    SkillA --> ScriptsA
    SkillA --> RefsA
    
    DiscoverMethod --> LoadMethod
    LoadMethod --> ProcessPaths
    LoadMethod --> SkillData
    SkillData --> ToPrompt
    
    LoaderClass --> DiscoverMethod
    LoaderClass --> MetadataPrompt
    SkillData --> FullPrompt
    
    MetadataPrompt --> AgentSystemPrompt
    FullPrompt --> AgentSystemPrompt
```

**Sources:** [mini_agent/tools/skill_loader.py:16-45](), [mini_agent/tools/skill_loader.py:47-58](), [mini_agent/tools/skill_loader.py:194-214]()

## Skill File Structure

Each skill is defined in a `SKILL.md` file with YAML frontmatter containing metadata and Markdown content containing instructions. The frontmatter must include `name` and `description` fields; optional fields include `license`, `allowed-tools`, and custom `metadata`.

### SKILL.md Format

```markdown
---
name: skill-name
description: Brief description of the skill's purpose
license: MIT
allowed-tools:
  - read_file
  - write_file
metadata:
  author: Author Name
  version: "1.0"
---

# Skill Content

Instructions, best practices, and guidance for the agent.
```

### Skill Dataclass

The `Skill` dataclass [mini_agent/tools/skill_loader.py:15-25]() represents a loaded skill in memory:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Unique identifier for the skill |
| `description` | `str` | Brief description shown in metadata listings |
| `content` | `str` | Full Markdown content with processed paths |
| `license` | `Optional[str]` | License information from frontmatter |
| `allowed_tools` | `Optional[List[str]]` | Tool restrictions for the skill |
| `metadata` | `Optional[Dict[str, str]]` | Custom metadata from frontmatter |
| `skill_path` | `Optional[Path]` | Path to the SKILL.md file |

**Sources:** [mini_agent/tools/skill_loader.py:16-26](), [tests/test_skill_loader.py:48-79]()

## Skill Loading Process

The `SkillLoader` class [mini_agent/tools/skill_loader.py:47-58]() discovers and loads skills from a directory tree. It parses YAML frontmatter, processes paths, and stores loaded skills in a dictionary keyed by skill name.

### Skill Loading Flow
```mermaid
flowchart TD
    Init["SkillLoader(skills_dir)"]
    Discover["discover_skills()"]
    Rglob["Path.rglob('SKILL.md')"]
    
    LoadSingle["load_skill(skill_path)"]
    ReadFile["Read SKILL.md content"]
    ParseYAML["Parse YAML frontmatter<br/>using regex + yaml.safe_load"]
    ValidateFields["Validate required fields<br/>(name, description)"]
    ProcessPaths["_process_skill_paths()<br/>Convert relative → absolute"]
    CreateSkill["Create Skill dataclass"]
    
    StoreSkill["Store in loaded_skills dict"]
    ReturnList["Return List[Skill]"]
    
    Init --> Discover
    Discover --> Rglob
    Rglob --> LoadSingle
    
    LoadSingle --> ReadFile
    ReadFile --> ParseYAML
    ParseYAML --> ValidateFields
    ValidateFields -->|Valid| ProcessPaths
    ValidateFields -->|Invalid| ReturnNone["Return None"]
    ProcessPaths --> CreateSkill
    CreateSkill --> StoreSkill
    StoreSkill --> ReturnList
```

### Key Methods

**`load_skill(skill_path: Path) -> Optional[Skill]`** [mini_agent/tools/skill_loader.py:60-117]()

Loads a single skill from a `SKILL.md` file. Parses YAML frontmatter using regex pattern `^---\n(.*?)\n---\n(.*)$`, validates required fields, processes paths, and returns a `Skill` object or `None` on failure.

**`discover_skills() -> List[Skill]`** [mini_agent/tools/skill_loader.py:194-214]()

Recursively finds all `SKILL.md` files in the skills directory using `Path.rglob("SKILL.md")`, loads each skill, and stores valid skills in `self.loaded_skills` dictionary.

**Sources:** [mini_agent/tools/skill_loader.py:60-117](), [mini_agent/tools/skill_loader.py:194-214](), [tests/test_skill_loader.py:97-113]()

## Progressive Disclosure System

The skills system implements progressive disclosure to minimize token usage by initially providing only skill metadata (names and descriptions) to the agent. Full skill content is loaded on demand when the agent requests a specific skill.

### Progressive Disclosure Logic
```mermaid
graph LR
    subgraph "Level 1: Metadata Only"
        MetadataCall["get_skills_metadata_prompt()"]
        MetadataList["List all skills:<br/>- name<br/>- description"]
        SystemPrompt["Injected in<br/>System Prompt"]
    end
    
    subgraph "Level 2+: On-Demand Loading"
        AgentRequest["Agent requests<br/>specific skill"]
        GetSkill["get_skill(name)"]
        FullContent["Skill.to_prompt()<br/>Full content with:<br/>- Root directory<br/>- Instructions<br/>- References"]
        FollowUpPrompt["Added to<br/>conversation"]
    end
    
    MetadataCall --> MetadataList
    MetadataList --> SystemPrompt
    
    SystemPrompt -.->|"Agent chooses skill"| AgentRequest
    AgentRequest --> GetSkill
    GetSkill --> FullContent
    FullContent --> FollowUpPrompt
```

### Metadata Prompt Format

The `get_skills_metadata_prompt()` method [mini_agent/tools/skill_loader.py:237-256]() generates a lightweight prompt containing only skill names and descriptions:

```
## Available Skills

You have access to specialized skills. Each skill provides expert guidance for specific tasks.
Load a skill's full content using the appropriate skill tool when needed.

- `pdf`: PDF manipulation toolkit
- `docx`: Document creation tool
- `canvas-design`: Canvas design tool
```

### Full Skill Prompt Format

The `Skill.to_prompt()` method [mini_agent/tools/skill_loader.py:27-44]() generates the complete skill content, including the skill root directory path for context:

```
# Skill: pdf

PDF manipulation toolkit

**Skill Root Directory:** `/path/to/skills/pdf`

All files and references in this skill are relative to this directory.

---

[Full skill content here]
```

**Sources:** [mini_agent/tools/skill_loader.py:237-256](), [mini_agent/tools/skill_loader.py:27-44](), [tests/test_skill_loader.py:134-185]()

## Path Processing System

The `_process_skill_paths()` method [mini_agent/tools/skill_loader.py:119-192]() converts relative file references in skill content to absolute paths, enabling the agent to access nested resources like scripts, references, and documentation from any working directory.

### Path Resolution Logic
```mermaid
graph TB
    Input["Skill Content<br/>with Relative Paths"]
    
    Pattern1["Pattern 1: Directory-based<br/>scripts/, references/, assets/"]
    Pattern2["Pattern 2: Direct document refs<br/>see reference.md"]
    Pattern3["Pattern 3: Markdown links<br/>[text](./path/to/file)"]
    
    Regex1["Regex: (python\s+|`)(scripts|references|assets)/"]
    Regex2["Regex: (see|read|refer to)\s+filename.(md|txt|json)"]
    Regex3["Regex: \[text\]\((\./)?(.*?)\.ext\)"]
    
    Replace1["Replace with<br/>absolute path"]
    Replace2["Replace with<br/>absolute path + 'use read_file'"]
    Replace3["Replace with<br/>absolute path + 'use read_file'"]
    
    Output["Processed Content<br/>with Absolute Paths"]
    
    Input --> Pattern1
    Input --> Pattern2
    Input --> Pattern3
    
    Pattern1 --> Regex1
    Pattern2 --> Regex2
    Pattern3 --> Regex3
    
    Regex1 --> Replace1
    Regex2 --> Replace2
    Regex3 --> Replace3
    
    Replace1 --> Output
    Replace2 --> Output
    Replace3 --> Output
```

### Processing Examples

| Input Pattern | Output Format | Example |
|---------------|---------------|---------|
| `python scripts/with_server.py` | `python /absolute/path/to/scripts/with_server.py` | Script execution |
| `see reference.md` | `` `(/path/to/reference.md)` (use read_file to access) `` | Document reference |
| `[Guide](./reference/guide.md)` | `[Guide](`/path/to/reference/guide.md`) (use read_file)` | Markdown link |

### Implementation Details

The method uses three regex patterns with replacement functions:

1. **Directory-based paths:** `r"(python\s+|`)((?:scripts|references|assets)/[^\s`\)]+)"` [mini_agent/tools/skill_loader.py:146]()
2. **Direct document references:** `r"(see|read|refer to|check)\s+([a-zA-Z0-9_-]+\.(?:md|txt|json|yaml))([.,;\s])"` [mini_agent/tools/skill_loader.py:163]()
3. **Markdown links:** `r"(?:(Read|See|Check|Refer to|Load|View)\s+)?\[(`?[^`\]]+`?)\]\(((?:\./)?[^)]+\.(?:md|txt|json|yaml|js|py|html))\)"` [mini_agent/tools/skill_loader.py:187-189]()

**Sources:** [mini_agent/tools/skill_loader.py:119-192](), [tests/test_skill_loader.py:187-217](), [tests/test_markdown_links.py:1-82]()

## Integration with Agent

Skills are integrated into the agent system during initialization. The `SkillLoader` discovers skills, and metadata is injected into the system prompt.

### Agent Interaction Sequence
```mermaid
sequenceDiagram
    participant CLI as "CLI/ACP Interface"
    participant Agent as "Agent Instance"
    participant Loader as "SkillLoader"
    participant Skills as "skills/ Directory"
    participant LLM as "LLM Client"
    
    CLI->>Agent: Initialize Agent
    Agent->>Loader: SkillLoader(skills_dir="./skills")
    Loader->>Skills: discover_skills()
    Skills-->>Loader: Return List[Skill]
    Loader-->>Agent: Skills loaded
    
    Agent->>Loader: get_skills_metadata_prompt()
    Loader-->>Agent: Metadata-only prompt
    Agent->>LLM: Include metadata in system prompt
    
    Note over Agent,LLM: Agent execution loop
    
    LLM->>Agent: Request specific skill
    Agent->>Loader: get_skill("pdf")
    Loader-->>Agent: Skill object
    Agent->>Agent: skill.to_prompt()
    Agent->>LLM: Add full skill content
    LLM-->>Agent: Use skill for task
```

**Sources:** [mini_agent/tools/skill_loader.py:50-58](), [README.md:161-162](), [docs/DEVELOPMENT_GUIDE.md:268-289]()

## Available Skills

The Claude Skills repository provides 15+ professional capabilities:

| Category | Skills | Description |
|----------|--------|-------------|
| **Document Processing** | `pdf`, `docx`, `xlsx`, `pptx` | Create and edit professional documents |
| **Design & Art** | `canvas-design`, `gif-animation` | Generate visual content and animations |
| **Development** | `playwright-testing`, `mcp-server-dev` | Web automation and MCP server development |
| **Enterprise** | `brand-guidelines`, `theme-customization` | Corporate branding and styling |

**Sources:** [README.md:277-283](), [docs/DEVELOPMENT_GUIDE.md:276-283](), [docs/DEVELOPMENT_GUIDE_CN.md:278-283]()

## Adding Custom Skills

Custom skills can be added by creating a new directory under `skills/` with a `SKILL.md` file.

### Step-by-Step Process

1. **Create skill directory:** `mkdir skills/my-custom-skill`
2. **Create SKILL.md file:** Must contain YAML frontmatter with `name` and `description`. [mini_agent/tools/skill_loader.py:90-93]()
3. **Add supporting files:** Create `scripts/`, `references/`, or `assets/` directories for automatic path processing. [mini_agent/tools/skill_loader.py:135-147]()

**Sources:** [docs/DEVELOPMENT_GUIDE.md:291-329](), [docs/DEVELOPMENT_GUIDE_CN.md:292-331](), [tests/test_skill_loader.py:26-46]()

## SkillLoader API Reference

### Class: SkillLoader [mini_agent/tools/skill_loader.py:47]()

| Method | Return Type | Description |
|--------|-------------|-------------|
| `load_skill(skill_path)` | `Optional[Skill]` | Loads a single skill from SKILL.md file [mini_agent/tools/skill_loader.py:60]() |
| `discover_skills()` | `List[Skill]` | Discovers and loads all skills in directory [mini_agent/tools/skill_loader.py:194]() |
| `get_skill(name)` | `Optional[Skill]` | Retrieves a loaded skill by name [mini_agent/tools/skill_loader.py:226]() |
| `list_skills()` | `List[str]` | Returns list of all loaded skill names [mini_agent/tools/skill_loader.py:216]() |
| `get_skills_metadata_prompt()` | `str` | Generates metadata-only prompt (Level 1) [mini_agent/tools/skill_loader.py:237]() |

### Class: Skill [mini_agent/tools/skill_loader.py:16]()

| Method | Return Type | Description |
|--------|-------------|-------------|
| `to_prompt()` | `str` | Converts skill to full prompt format [mini_agent/tools/skill_loader.py:27]() |

**Sources:** [mini_agent/tools/skill_loader.py:16-257]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/llm/__init__.py](mini_agent/llm/__init__.py)
- [mini_agent/llm/llm_wrapper.py](mini_agent/llm/llm_wrapper.py)

</details>



## Purpose and Scope

This document describes Mini Agent's LLM integration layer, which provides a unified interface for communicating with Large Language Model providers. The system abstracts provider-specific implementations behind a common interface, supporting both Anthropic and OpenAI API formats while routing all requests through MiniMax's unified API endpoints.

For detailed information about specific aspects:
- Provider architecture and selection logic: see [Provider Architecture](#6.1)
- Anthropic-specific implementation details: see [Anthropic Integration](#6.2)
- OpenAI-specific implementation details: see [OpenAI Integration](#6.3)
- Retry mechanisms and error handling: see [Retry and Error Handling](#6.4)

**Sources:** [mini_agent/llm/llm_wrapper.py:1-128](), [mini_agent/llm/__init__.py:1-10]()

## Overview

The LLM integration layer serves as the bridge between the Agent execution loop and external LLM providers. It handles:

- **Provider abstraction**: Unified interface regardless of underlying API format via `LLMClient` [mini_agent/llm/llm_wrapper.py:18-31]().
- **Message conversion**: Translating between Mini Agent's internal `Message` schema and provider-specific formats.
- **Tool schema formatting**: Converting Tool objects to provider-specific tool definitions.
- **Response parsing**: Normalizing provider responses into a common `LLMResponse` structure [mini_agent/llm/llm_wrapper.py:113-127]().
- **API routing**: Automatic endpoint configuration for MiniMax API domains [mini_agent/llm/llm_wrapper.py:33-34]().

The system is designed to make provider selection transparent to the Agent, which interacts only with the `LLMClient` wrapper class.

**Sources:** [mini_agent/llm/llm_wrapper.py:1-35]()

## Architecture

### Class Structure

The following diagram illustrates the relationship between the high-level `LLMClient` and the underlying provider implementations.

```mermaid
classDiagram
    class LLMClient {
        +LLMProvider provider
        +str api_key
        +str model
        +str api_base
        +RetryConfig retry_config
        -LLMClientBase _client
        +__init__(api_key, provider, api_base, model, retry_config)
        +generate(messages, tools) LLMResponse
        +retry_callback
    }
    
    class LLMClientBase {
        <<abstract>>
        +str api_key
        +str api_base
        +str model
        +RetryConfig retry_config
        +retry_callback
        +generate(messages, tools)* LLMResponse
    }
    
    class AnthropicClient {
        +generate(messages, tools) LLMResponse
    }
    
    class OpenAIClient {
        +generate(messages, tools) LLMResponse
    }
    
    LLMClient --> LLMClientBase : "_client"
    LLMClientBase <|-- AnthropicClient : "implements"
    LLMClientBase <|-- OpenAIClient : "implements"
    LLMClient o-- AnthropicClient : "instantiates"
    LLMClient o-- OpenAIClient : "instantiates"
```

**Diagram: LLM Integration Class Hierarchy**

The `LLMClient` class at [mini_agent/llm/llm_wrapper.py:18-128]() serves as the facade, instantiating either `AnthropicClient` or `OpenAIClient` based on the configured provider. Both implementations inherit from `LLMClientBase` to ensure a consistent interface.

**Sources:** [mini_agent/llm/llm_wrapper.py:18-128](), [mini_agent/llm/base.py:1-20]()

### Component Responsibilities

| Component | File | Responsibility |
|-----------|------|----------------|
| `LLMClient` | [mini_agent/llm/llm_wrapper.py:18-128]() | Provider selection, API endpoint routing, unified interface |
| `LLMClientBase` | [mini_agent/llm/base.py]() | Abstract base defining required interface for all providers |
| `AnthropicClient` | [mini_agent/llm/anthropic_client.py]() | Anthropic API format conversion and response parsing |
| `OpenAIClient` | [mini_agent/llm/openai_client.py]() | OpenAI API format conversion and response parsing |

**Sources:** [mini_agent/llm/llm_wrapper.py:1-128](), [mini_agent/llm/__init__.py:1-10]()

## Provider Support

Mini Agent supports two LLM provider formats defined by the `LLMProvider` enum [mini_agent/llm/llm_wrapper.py:10]():

- **`LLMProvider.ANTHROPIC`**: Uses Anthropic's message format with tool use blocks.
- **`LLMProvider.OPENAI`**: Uses OpenAI's chat completion format with function calling.

### Provider Selection

Provider selection occurs during `LLMClient` initialization at [mini_agent/llm/llm_wrapper.py:36-101](). The constructor:

1. Accepts a `provider` parameter (`LLMProvider.ANTHROPIC` or `LLMProvider.OPENAI`).
2. Normalizes the `api_base` URL by removing trailing slashes [mini_agent/llm/llm_wrapper.py:61]().
3. Detects MiniMax API domains and appends appropriate suffixes [mini_agent/llm/llm_wrapper.py:64-75]().
4. Instantiates the corresponding provider-specific client [mini_agent/llm/llm_wrapper.py:84-97]().

**Sources:** [mini_agent/llm/llm_wrapper.py:36-101]()

## MiniMax API Integration

### Endpoint Routing

The `LLMClient` automatically handles endpoint routing for MiniMax's dual-protocol API. MiniMax provides two domains: `api.minimax.io` and `api.minimaxi.com` [mini_agent/llm/llm_wrapper.py:34]().

Each domain supports both API formats through path suffixes:

| Provider | Suffix | Logic |
|----------|--------|-------|
| Anthropic | `/anthropic` | Appended if provider is ANTHROPIC [mini_agent/llm/llm_wrapper.py:71]() |
| OpenAI | `/v1` | Appended if provider is OPENAI [mini_agent/llm/llm_wrapper.py:73]() |

### Automatic Suffix Handling

The logic at [mini_agent/llm/llm_wrapper.py:60-80]() implements this routing:

1. Check if `api_base` contains known MiniMax domains.
2. If yes, strip any existing suffix and append the correct one for the provider [mini_agent/llm/llm_wrapper.py:69-73]().
3. If no (third-party API), use the `api_base` as provided [mini_agent/llm/llm_wrapper.py:78]().

```mermaid
flowchart TD
    Init["LLMClient.__init__(api_base)"] --> CheckMM{"Is MiniMax Domain?"}
    CheckMM -- "Yes" --> Strip["Strip existing /anthropic or /v1"]
    Strip --> Suffix{"Check LLMProvider"}
    Suffix -- "ANTHROPIC" --> AddAnth["Append /anthropic"]
    Suffix -- "OPENAI" --> AddOpen["Append /v1"]
    CheckMM -- "No" --> UseAsIs["Use api_base as-is"]
    
    AddAnth --> Final["Set self.api_base"]
    AddOpen --> Final
    UseAsIs --> Final
```

**Diagram: MiniMax API Endpoint Resolution Flow**

**Sources:** [mini_agent/llm/llm_wrapper.py:60-80]()

## Message Flow

### Request Pipeline

The flow begins when the Agent calls `LLMClient.generate()` at [mini_agent/llm/llm_wrapper.py:113-127](). The request passes through:

1. **LLMClient** routes the call to the internal `_client` (Anthropic or OpenAI).
2. **Provider client** converts internal `Message` objects to provider-specific formats.
3. **Retry wrapper** (configured via `RetryConfig`) handles transient failures.
4. **Response parser** normalizes the API response back into a standard `LLMResponse`.

**Sources:** [mini_agent/llm/llm_wrapper.py:113-127](), [mini_agent/llm/base.py:12-20]()

### Response Normalization

Both provider clients parse API responses into a common `LLMResponse` structure [mini_agent/llm/llm_wrapper.py:10](). This normalization allows the Agent to process responses uniformly regardless of the underlying provider.

**Sources:** [mini_agent/llm/llm_wrapper.py:10-13]()

## Configuration

The LLM client is configured through the `llm` section of the configuration system. Key parameters include:

- `api_key`: Authentication key [mini_agent/llm/llm_wrapper.py:38]().
- `api_base`: Base URL for the API [mini_agent/llm/llm_wrapper.py:40]().
- `model`: Model name to use [mini_agent/llm/llm_wrapper.py:41]().
- `provider`: `LLMProvider` enum (ANTHROPIC or OPENAI) [mini_agent/llm/llm_wrapper.py:39]().
- `retry_config`: Optional `RetryConfig` for error handling [mini_agent/llm/llm_wrapper.py:42]().

**Sources:** [mini_agent/llm/llm_wrapper.py:36-58]()

---

# Page: Provider Architecture

# Provider Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/05_provider_selection.py](examples/05_provider_selection.py)
- [mini_agent/llm/__init__.py](mini_agent/llm/__init__.py)
- [mini_agent/llm/base.py](mini_agent/llm/base.py)
- [mini_agent/llm/llm_wrapper.py](mini_agent/llm/llm_wrapper.py)

</details>



## Purpose and Scope

This document explains the provider architecture in Mini Agent's LLM integration layer, specifically focusing on the `LLMClient` wrapper class, provider selection mechanism, and the unified interface that abstracts different LLM providers. For details on specific provider implementations, see [Anthropic Integration](6.2) and [OpenAI Integration](6.3). For retry and error handling mechanisms, see [Retry and Error Handling](6.4).

---

## Overview

The provider architecture enables Mini Agent to support multiple LLM providers through a single, unified interface. The `LLMClient` class in [mini_agent/llm/llm_wrapper.py:18-128]() serves as a wrapper that instantiates the appropriate provider-specific client based on configuration and routes all requests through it.

**Key Components:**

| Component | File | Purpose |
|-----------|------|---------|
| `LLMClient` | [mini_agent/llm/llm_wrapper.py:18-128]() | Main wrapper providing unified interface |
| `LLMClientBase` | [mini_agent/llm/base.py:10-85]() | Abstract base class defining provider interface |
| `AnthropicClient` | [mini_agent/llm/anthropic_client.py]() | Anthropic provider implementation |
| `OpenAIClient` | [mini_agent/llm/openai_client.py]() | OpenAI provider implementation |
| `LLMProvider` | [mini_agent/schema.py]() | Enum for provider types (`ANTHROPIC`, `OPENAI`) |

**Sources:** [mini_agent/llm/llm_wrapper.py:1-128](), [mini_agent/llm/base.py:1-85]()

---

## Architecture Diagram

The following diagram illustrates how the `LLMClient` acts as a factory and proxy for specific provider implementations, bridging the configuration to the actual API calls.

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigYAML["config.yaml<br/>provider: anthropic/openai<br/>api_base<br/>api_key<br/>model"]
    end
    
    subgraph "LLMClient Wrapper"
        LLMClient["LLMClient<br/>(mini_agent/llm/llm_wrapper.py)"]
        ProviderCheck{"is_minimax?<br/>Check MINIMAX_DOMAINS"}
        URLBuilder["URL Builder<br/>Append /anthropic or /v1"]
        ClientFactory{"provider ==<br/>LLMProvider.ANTHROPIC or OPENAI?"}
    end
    
    subgraph "Provider Implementations"
        LLMClientBase["LLMClientBase<br/>(mini_agent/llm/base.py)"]
        AnthropicClient["AnthropicClient<br/>mini_agent/llm/anthropic_client.py"]
        OpenAIClient["OpenAIClient<br/>mini_agent/llm/openai_client.py"]
    end
    
    subgraph "API Endpoints"
        MiniMaxAnthropic["api.minimax.io/anthropic<br/>api.minimaxi.com/anthropic"]
        MiniMaxOpenAI["api.minimax.io/v1<br/>api.minimaxi.com/v1"]
        ThirdParty["Third-party APIs<br/>(used as-is)"]
    end
    
    ConfigYAML --> LLMClient
    LLMClient --> ProviderCheck
    ProviderCheck -->|Yes| URLBuilder
    ProviderCheck -->|No| ClientFactory
    URLBuilder --> ClientFactory
    
    ClientFactory -->|ANTHROPIC| AnthropicClient
    ClientFactory -->|OPENAI| OpenAIClient
    
    AnthropicClient -.->|inherits| LLMClientBase
    OpenAIClient -.->|inherits| LLMClientBase
    
    AnthropicClient --> MiniMaxAnthropic
    AnthropicClient --> ThirdParty
    OpenAIClient --> MiniMaxOpenAI
    OpenAIClient --> ThirdParty
```

**Sources:** [mini_agent/llm/llm_wrapper.py:18-101](), [mini_agent/llm/base.py:10-15]()

---

## LLMClient Initialization

The `LLMClient.__init__` method handles provider selection and client instantiation [mini_agent/llm/llm_wrapper.py:36-101](). The initialization process involves three key steps:

### 1. Provider Selection

The provider is specified via the `LLMProvider` enum, which defaults to `ANTHROPIC` [mini_agent/llm/llm_wrapper.py:39]().

### 2. API Base URL Resolution

The wrapper automatically handles URL construction for MiniMax API endpoints while preserving third-party API URLs [mini_agent/llm/llm_wrapper.py:63-80]().

| Step | Code Reference | Behavior |
|------|----------------|----------|
| Domain check | [mini_agent/llm/llm_wrapper.py:34]() | Checks against `MINIMAX_DOMAINS` (`api.minimax.io`, `api.minimaxi.com`) |
| Normalization | [mini_agent/llm/llm_wrapper.py:61]() | Strips trailing slashes from `api_base` |
| Strip suffixes | [mini_agent/llm/llm_wrapper.py:69]() | Removes existing `/anthropic` or `/v1` to avoid double-suffixing |
| Append suffix | [mini_agent/llm/llm_wrapper.py:70-73]() | Adds `/anthropic` for Anthropic or `/v1` for OpenAI |
| Third-party | [mini_agent/llm/llm_wrapper.py:77-78]() | If not a MiniMax domain, uses `api_base` exactly as provided |

### 3. Client Instantiation

Based on the `provider` parameter, the wrapper instantiates the concrete implementation [mini_agent/llm/llm_wrapper.py:84-99]():

```python
if provider == LLMProvider.ANTHROPIC:
    self._client = AnthropicClient(...)
elif provider == LLMProvider.OPENAI:
    self._client = OpenAIClient(...)
```

**Sources:** [mini_agent/llm/llm_wrapper.py:60-99]()

---

## Provider Interface Contract

Both provider implementations must conform to the `LLMClientBase` abstract interface [mini_agent/llm/base.py:10-85]().

### Interface Mapping

```mermaid
classDiagram
    class LLMClient {
        +LLMProvider provider
        +str api_key
        +str model
        +str api_base
        +RetryConfig retry_config
        -LLMClientBase _client
        +generate(messages, tools) LLMResponse
        +retry_callback property
    }
    
    class LLMClientBase {
        <<abstract>>
        +generate(messages, tools)* LLMResponse
        +_prepare_request(messages, tools)* dict
        +_convert_messages(messages)* tuple
    }
    
    class AnthropicClient {
        +generate(messages, tools) LLMResponse
        #_convert_messages(messages) tuple
    }
    
    class OpenAIClient {
        +generate(messages, tools) LLMResponse
        #_convert_messages(messages) tuple
    }
    
    LLMClient o-- LLMClientBase : composition
    AnthropicClient --|> LLMClientBase : inheritance
    OpenAIClient --|> LLMClientBase : inheritance
```

### Core Method: generate()

The `generate()` method is the primary entry point for LLM interaction. It accepts a list of `Message` objects and an optional list of tools, returning a unified `LLMResponse` [mini_agent/llm/llm_wrapper.py:113-127]().

**Call Flow:**
1. `LLMClient.generate()` is called [mini_agent/llm/llm_wrapper.py:113]().
2. It delegates the call to the underlying `_client.generate()` [mini_agent/llm/llm_wrapper.py:127]().
3. The concrete client (e.g., `AnthropicClient`) uses its internal `_convert_messages` and `_prepare_request` logic to format the payload [mini_agent/llm/base.py:57-84]().
4. The client executes the request and returns an `LLMResponse` containing content, thinking blocks, and tool calls [mini_agent/llm/base.py:45-55]().

**Sources:** [mini_agent/llm/llm_wrapper.py:113-127](), [mini_agent/llm/base.py:40-85]()

---

## Programmatic Usage

Developers can switch providers by passing the appropriate `LLMProvider` enum value to the `LLMClient` constructor.

```python
from mini_agent import LLMClient, LLMProvider

# Explicit Anthropic Selection
client = LLMClient(
    api_key="...",
    provider=LLMProvider.ANTHROPIC,
    model="MiniMax-M2.5"
)

# Explicit OpenAI Selection
client = LLMClient(
    api_key="...",
    provider=LLMProvider.OPENAI,
    model="gpt-4o"
)
```

**Sources:** [examples/05_provider_selection.py:26-31](), [examples/05_provider_selection.py:62-66]()

---

## Retry Callback Delegation

The `LLMClient` exposes the `retry_callback` through a property pattern, ensuring that any callback registered on the wrapper is correctly passed down to the underlying provider client [mini_agent/llm/llm_wrapper.py:103-111]().

```python
@property
def retry_callback(self):
    return self._client.retry_callback

@retry_callback.setter
def retry_callback(self, value):
    self._client.retry_callback = value
```

This is critical for systems like the `Agent` class to track and display retry attempts in the terminal.

**Sources:** [mini_agent/llm/llm_wrapper.py:103-111](), [mini_agent/llm/base.py:38]()

---

## Design Rationale

1. **Abstraction**: The `LLMClientBase` ensures that the rest of the application (like the `Agent` loop) doesn't need to know which specific provider is being used [mini_agent/llm/base.py:10-15]().
2. **MiniMax Optimization**: By automatically appending `/anthropic` or `/v1`, the client simplifies configuration for MiniMax users while remaining compatible with standard OpenAI/Anthropic proxies [mini_agent/llm/llm_wrapper.py:63-80]().
3. **Robustness**: The use of `RetryConfig` and `async_retry` (documented in 6.4) is integrated directly into the base client initialization [mini_agent/llm/base.py:35]().

**Sources:** [mini_agent/llm/llm_wrapper.py:1-128](), [mini_agent/llm/base.py:1-85]()

---

# Page: Anthropic Integration

# Anthropic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/llm/anthropic_client.py](mini_agent/llm/anthropic_client.py)
- [tests/test_llm_clients.py](tests/test_llm_clients.py)

</details>



## Purpose and Scope

This document provides technical documentation for the Anthropic client implementation in Mini Agent. It covers the `AnthropicClient` class, which handles communication with Anthropic-compatible API endpoints using the official Anthropic Python SDK. The client implements message conversion, tool schema formatting, extended thinking support, and response parsing specific to Anthropic's protocol.

For information about the overall LLM integration architecture and provider selection, see [Provider Architecture](6.1). For details on the OpenAI client implementation, see [OpenAI Integration](6.3). For retry mechanism and error handling, see [Retry and Error Handling](6.4).

## Client Architecture

The `AnthropicClient` class extends `LLMClientBase` and provides Anthropic-specific implementations for message formatting, tool conversion, and response parsing.

### Class Structure

```mermaid
classDiagram
    class LLMClientBase {
        <<abstract>>
        +api_key: str
        +api_base: str
        +model: str
        +retry_config: RetryConfig
        +generate(messages, tools)* LLMResponse
    }
    
    class AnthropicClient {
        +client: AsyncAnthropic
        +__init__(api_key, api_base, model, retry_config)
        +generate(messages, tools) LLMResponse
        -_prepare_request(messages, tools) dict
        -_make_api_request(system_message, api_messages, tools) Message
        -_parse_response(response) LLMResponse
        -_convert_messages(messages) tuple
        -_convert_tools(tools) list
    }
    
    class AsyncAnthropic {
        <<external SDK>>
        +messages.create(**params) Message
    }
    
    class RetryConfig {
        +enabled: bool
        +max_retries: int
        +initial_delay: float
        +max_delay: float
    }
    
    LLMClientBase <|-- AnthropicClient
    AnthropicClient --> AsyncAnthropic : "instantiates in __init__"
    AnthropicClient --> RetryConfig : "configured with"
```

**Sources:** [mini_agent/llm/anthropic_client.py:15-46](), [mini_agent/llm/base.py:11-30]()

### Initialization

The `AnthropicClient` is initialized with connection parameters and retry configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `api_key` | `str` | Required | API key for authentication |
| `api_base` | `str` | `https://api.minimaxi.com/anthropic` | Base URL for API endpoint |
| `model` | `str` | `MiniMax-M2.5` | Model identifier |
| `retry_config` | `RetryConfig` | `None` | Optional retry configuration |

The client instantiates an `anthropic.AsyncAnthropic` client from the official SDK with custom base URL and authorization headers [mini_agent/llm/anthropic_client.py:42-46]().

**Sources:** [mini_agent/llm/anthropic_client.py:24-46]()

## Message Conversion

### Internal to Anthropic Format

The `_convert_messages` method transforms Mini Agent's internal `Message` objects into Anthropic's API format. This conversion handles several special cases including thinking blocks and tool results.

#### Conversion Flow

```mermaid
flowchart TD
    Start["_convert_messages(messages)"] --> ExtractSystem{"Is msg.role == 'system'?"}
    ExtractSystem -->|Yes| StoreSystem["Store msg.content as system_message"]
    ExtractSystem -->|No| CheckRole{"Check msg.role"}
    
    CheckRole -->|user/assistant| CheckAssistant{"Is assistant + (thinking or tool_calls)?"}
    CheckRole -->|tool| ConvertTool["Convert to tool_result in user role message"]
    
    CheckAssistant -->|Yes| BuildBlocks["Build content_blocks list"]
    CheckAssistant -->|No| CreateSimple["Create simple {role, content} dict"]
    
    BuildBlocks --> AddThinking{"Has msg.thinking?"}
    AddThinking -->|Yes| AppendThinking["Append {'type': 'thinking', 'thinking': msg.thinking}"]
    AddThinking -->|No| AddText
    
    AppendThinking --> AddText{"Has msg.content?"}
    AddText -->|Yes| AppendText["Append {'type': 'text', 'text': msg.content}"]
    AddText -->|No| AddTools
    
    AppendText --> AddTools{"Has msg.tool_calls?"}
    AddTools -->|Yes| AppendToolUse["For each tool_call: Append {'type': 'tool_use', 'id', 'name', 'input'}"]
    AddTools -->|No| AddMessage
    
    AppendToolUse --> AddMessage["Add to api_messages"]
    CreateSimple --> AddMessage
    ConvertTool --> AddMessage
    
    StoreSystem --> Next{More messages?}
    AddMessage --> Next
    Next -->|Yes| ExtractSystem
    Next -->|No| Return["Return (system_message, api_messages)"]
```

**Sources:** [mini_agent/llm/anthropic_client.py:114-178]()

### Message Role Mapping

| Mini Agent Role | Anthropic Format | Notes |
|-----------------|------------------|-------|
| `system` | `system` parameter | Extracted separately, passed to `messages.create(system=...)` [mini_agent/llm/anthropic_client.py:127-129]() |
| `user` | `role: "user"` | Direct mapping [mini_agent/llm/anthropic_client.py:160]() |
| `assistant` | `role: "assistant"` | May contain thinking and tool_use blocks [mini_agent/llm/anthropic_client.py:134-158]() |
| `tool` | `role: "user"` with `tool_result` | Tool results sent as user messages [mini_agent/llm/anthropic_client.py:163-176]() |

### Assistant Message Content Blocks

When an assistant message contains thinking or tool calls, the content is structured as an array of blocks:

```python
{
    "role": "assistant",
    "content": [
        {"type": "thinking", "thinking": "..."},  # Optional thinking block
        {"type": "text", "text": "..."},           # Optional text block
        {"type": "tool_use", "id": "...", "name": "...", "input": {...}}  # tool_use blocks
    ]
}
```

**Sources:** [mini_agent/llm/anthropic_client.py:134-158]()

### Tool Result Conversion

Tool results from Mini Agent's `role: "tool"` messages are converted to Anthropic's `tool_result` content block within a user message [mini_agent/llm/anthropic_client.py:163-176]():

```python
{
    "role": "user",
    "content": [
        {
            "type": "tool_result",
            "tool_use_id": msg.tool_call_id,
            "content": msg.content
        }
    ]
}
```

## Tool Schema Conversion

The `_convert_tools` method transforms tool definitions into Anthropic's format. Anthropic uses an `input_schema` field rather than OpenAI's `parameters` field.

### Anthropic Tool Format

```python
{
    "name": "tool_name",
    "description": "Tool description",
    "input_schema": {
        "type": "object",
        "properties": {
            "param_name": {
                "type": "string",
                "description": "Parameter description"
            }
        },
        "required": ["param_name"]
    }
}
```

### Conversion Logic

The method iterates through the `tools` list. If an item is a `Tool` object, it calls `tool.to_schema()`; if it is already a `dict`, it is used directly [mini_agent/llm/anthropic_client.py:104-112]().

**Sources:** [mini_agent/llm/anthropic_client.py:83-112]()

## Response Parsing

The `_parse_response` method extracts content, thinking, and tool calls from Anthropic's `anthropic.types.Message` response object.

### Response Content Blocks

Anthropic responses contain a `content` array with different block types:

```mermaid
flowchart TD
    Response["anthropic.types.Message"] --> IterateBlocks["Iterate block in response.content"]
    IterateBlocks --> CheckBlockType{"block.type?"}
    
    CheckBlockType -->|text| ExtractText["text_content += block.text"]
    CheckBlockType -->|thinking| ExtractThinking["thinking_content += block.thinking"]
    CheckBlockType -->|tool_use| CreateToolCall["Create ToolCall(id=block.id, function=FunctionCall(name, arguments))"]
    
    ExtractText --> NextBlock
    ExtractThinking --> NextBlock
    CreateToolCall --> AppendTool["tool_calls.append(tool_call)"]
    
    AppendTool --> NextBlock{"More blocks?"}
    NextBlock -->|Yes| IterateBlocks
    NextBlock -->|No| ExtractUsage["Extract usage from response.usage"]
    
    ExtractUsage --> BuildResponse["Build LLMResponse"]
    BuildResponse --> Return["Return LLMResponse(...)"]
```

**Sources:** [mini_agent/llm/anthropic_client.py:202-255]()

### Token Usage Extraction

Anthropic provides detailed token usage information including cache metrics. The client aggregates these into the unified `TokenUsage` schema:

| Usage Field | Calculation |
|-------------|-------------|
| `prompt_tokens` | `input_tokens` + `cache_read_input_tokens` + `cache_creation_input_tokens` [mini_agent/llm/anthropic_client.py:238-242]() |
| `completion_tokens` | `output_tokens` [mini_agent/llm/anthropic_client.py:243]() |
| `total_tokens` | `prompt_tokens` + `completion_tokens` [mini_agent/llm/anthropic_client.py:244]() |

**Sources:** [mini_agent/llm/anthropic_client.py:236-247]()

## Extended Thinking Support

The Anthropic client natively supports extended thinking blocks, which are separate from text content.

### Thinking Block Handling

Thinking content is:
1. **Sent**: Included as a `thinking` content block in assistant messages during `_convert_messages` [mini_agent/llm/anthropic_client.py:139-140]().
2. **Received**: Parsed from response `thinking` blocks in `_parse_response` [mini_agent/llm/anthropic_client.py:219-220]().
3. **Stored**: Preserved in the `LLMResponse.thinking` field for the agent to process [mini_agent/llm/anthropic_client.py:251]().

## API Request Flow

### Complete Request Lifecycle

```mermaid
sequenceDiagram
    participant Agent as "Agent.run()"
    participant AnthropicClient as "AnthropicClient.generate()"
    participant _prepare_request as "_prepare_request()"
    participant async_retry as "async_retry decorator"
    participant _make_api_request as "_make_api_request()"
    participant API as "Anthropic API"
    
    Agent->>AnthropicClient: messages, tools
    AnthropicClient->>_prepare_request: messages, tools
    _prepare_request-->>AnthropicClient: system_message, api_messages, api_tools
    
    AnthropicClient->>async_retry: Wrap _make_api_request
    async_retry->>_make_api_request: Invoke with parameters
    
    _make_api_request->>API: messages.create(model, messages, system, tools)
    API-->>_make_api_request: anthropic.types.Message
    _make_api_request-->>AnthropicClient: response
    
    AnthropicClient->>AnthropicClient: _parse_response(response)
    AnthropicClient-->>Agent: LLMResponse
```

**Sources:** [mini_agent/llm/anthropic_client.py:257-293](), [mini_agent/llm/anthropic_client.py:48-81]()

### API Request Parameters

The `_make_api_request` method constructs parameters for the SDK. Notably, it sets `max_tokens` to a default of `16384` [mini_agent/llm/anthropic_client.py:69]().

## Integration with Retry System

The Anthropic client integrates with Mini Agent's retry system through the `async_retry` decorator. The `generate` method dynamically creates a retry-wrapped version of `_make_api_request` using the client's `retry_config` [mini_agent/llm/anthropic_client.py:275-283]().

### Retry Application

If retries are enabled, the client defines a `retry_callback` that logs the retry attempt to the console via `terminal_utils.print_retry` [mini_agent/llm/anthropic_client.py:263-271](). This ensures the user is informed of transient failures during the agent loop.

**Sources:** [mini_agent/llm/anthropic_client.py:257-293](), [mini_agent/retry.py:43-77]()

## Testing

The test suite includes functional tests for the Anthropic client using the `MiniMax-M2.5` model:

| Test Function | Feature Tested |
|---------------|----------------|
| `test_anthropic_simple_completion` | Basic text generation and role handling [tests/test_llm_clients.py:26-63]() |
| `test_anthropic_tool_calling` | Tool schema conversion and `tool_use` parsing [tests/test_llm_clients.py:108-164]() |
| `test_multi_turn_conversation` | Multi-turn logic including `tool_result` conversion [tests/test_llm_clients.py:228-304]() |

**Sources:** [tests/test_llm_clients.py:1-337]()

---

# Page: OpenAI Integration

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/llm/openai_client.py](mini_agent/llm/openai_client.py)
- [tests/test_llm.py](tests/test_llm.py)

</details>



## Purpose and Scope

This document provides a detailed technical specification of the OpenAI client implementation in Mini Agent. It covers the `OpenAIClient` class, which implements the OpenAI protocol for communicating with LLM endpoints.

The OpenAI integration enables Mini Agent to use models via OpenAI-compatible APIs, with special support for the MiniMax API's `reasoning_split` feature that separates thinking content from response content. This document focuses on message conversion, tool schema formatting, reasoning content handling, and response parsing specific to the OpenAI protocol.

For general information about the LLM provider architecture and how providers are selected, see [6.1 Provider Architecture](). For the alternative Anthropic protocol implementation, see [6.2 Anthropic Integration](). For retry and error handling mechanisms shared across providers, see [6.4 Retry and Error Handling]().

**Sources:** [mini_agent/llm/openai_client.py:1-23](), [mini_agent/llm/openai_client.py:25-40]()

---

## OpenAIClient Class

The `OpenAIClient` class implements the OpenAI protocol using the official `AsyncOpenAI` SDK from the OpenAI library. It inherits from `LLMClientBase` and provides OpenAI-specific implementations for message conversion, tool formatting, and response parsing.

### Class Structure

```mermaid
classDiagram
    class LLMClientBase {
        <<abstract>>
        +api_key: str
        +api_base: str
        +model: str
        +retry_config: RetryConfig
        +generate(messages, tools)* LLMResponse
    }
    
    class OpenAIClient {
        +client: AsyncOpenAI
        +__init__(api_key, api_base, model, retry_config)
        +generate(messages, tools) LLMResponse
        -_make_api_request(api_messages, tools) Any
        -_convert_messages(messages) tuple
        -_convert_tools(tools) list
        -_prepare_request(messages, tools) dict
        -_parse_response(response) LLMResponse
    }
    
    class AsyncOpenAI {
        <<external SDK>>
        +chat.completions.create()
    }
    
    LLMClientBase <|-- OpenAIClient
    OpenAIClient --> AsyncOpenAI: "uses"
```

**Sources:** [mini_agent/llm/openai_client.py:16-46](), [mini_agent/llm/base.py:10-38]()

### Initialization

The `OpenAIClient` constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `api_key` | `str` | (required) | API key for authentication |
| `api_base` | `str` | `"https://api.minimaxi.com/v1"` | Base URL for the OpenAI-compatible endpoint |
| `model` | `str` | `"MiniMax-M2.5"` | Model identifier to use |
| `retry_config` | `RetryConfig \| None` | `None` | Optional retry configuration |

The client initializes an `AsyncOpenAI` instance configured with the provided API key and base URL.

**Sources:** [mini_agent/llm/openai_client.py:25-46]()

---

## Message Format Conversion

The OpenAI protocol uses a messages array that includes system messages inline with user and assistant messages. The `_convert_messages` method transforms Mini Agent's internal `Message` objects into OpenAI's format.

### Message Conversion Flow

```mermaid
flowchart TD
    Start["OpenAIClient._convert_messages(messages: list[Message])"] --> Init["Initialize api_messages = []"]
    Init --> Loop{"For each msg in messages"}
    
    Loop -->|msg.role == 'system'| System["Add system message to array:<br/>{'role': 'system', 'content': msg.content}"]
    Loop -->|msg.role == 'user'| User["Add user message:<br/>{'role': 'user', 'content': msg.content}"]
    Loop -->|msg.role == 'assistant'| Assistant["Build assistant_msg dict"]
    Loop -->|msg.role == 'tool'| Tool["Add tool result message:<br/>{'role': 'tool', 'tool_call_id': ..., 'content': ...}"]
    
    Assistant --> AddContent{"Has content?"}
    AddContent -->|Yes| SetContent["assistant_msg['content'] = msg.content"]
    AddContent -->|No| CheckTools
    SetContent --> CheckTools{"Has tool_calls?"}
    
    CheckTools -->|Yes| BuildTools["Build tool_calls array with<br/>id, type='function', function.name,<br/>function.arguments (json.dumps)"]
    CheckTools -->|No| CheckThinking
    BuildTools --> CheckThinking{"Has thinking?"}
    
    CheckThinking -->|Yes| AddReasoning["CRITICAL: Add reasoning_details:<br/>{'reasoning_details': [{'text': msg.thinking}]}"]
    CheckThinking -->|No| AppendMsg
    AddReasoning --> AppendMsg["Append assistant_msg to api_messages"]
    
    System --> Loop
    User --> Loop
    Tool --> Loop
    AppendMsg --> Loop
    
    Loop -->|Done| Return["Return (None, api_messages)"]
    
    style AddReasoning stroke-width:4px
    style Start fill:#f9f9f9
    style Return fill:#f9f9f9
```

**Sources:** [mini_agent/llm/openai_client.py:114-180]()

### Key Message Conversion Details

**System Messages:** Unlike Anthropic, OpenAI includes system messages directly in the messages array with `role: "system"`.

**Assistant Messages:** Assistant messages may contain:
- `content`: Text response from the model.
- `tool_calls`: Array of tool invocations with `id`, `type`, `function.name`, and `function.arguments` (as JSON string).
- `reasoning_details`: Critical field for preserving thinking content across conversation turns.

**Tool Result Messages:** Tool results use `role: "tool"` with `tool_call_id` to link back to the corresponding tool call.

**Sources:** [mini_agent/llm/openai_client.py:126-178]()

---

## Tool Schema Conversion

The `_convert_tools` method transforms tool definitions into OpenAI's function calling format. It handles both dict-based tool definitions (including converting Anthropic-style `input_schema` to OpenAI `parameters`) and Tool objects with a `to_openai_schema` method.

### Tool Format Transformation

```mermaid
flowchart LR
    Input["Tool Input"] --> CheckType{"Input Type?"}
    
    CheckType -->|dict with type='function'| AlreadyOpenAI["Already OpenAI format<br/>Pass through"]
    CheckType -->|dict without type| Convert["Convert Anthropic→OpenAI:<br/>type: 'function'<br/>function.name<br/>function.description<br/>function.parameters = input_schema"]
    CheckType -->|Tool object| CallMethod["Call tool.to_openai_schema()"]
    CheckType -->|Unknown| Error["Raise TypeError"]
    
    AlreadyOpenAI --> Output["OpenAI Tool Schema"]
    Convert --> Output
    CallMethod --> Output
```

**OpenAI Tool Schema Structure:**

```json
{
  "type": "function",
  "function": {
    "name": "tool_name",
    "description": "Tool description",
    "parameters": {
      "type": "object",
      "properties": { "...": "..." },
      "required": [ "..." ]
    }
  }
}
```

**Sources:** [mini_agent/llm/openai_client.py:80-112]()

---

## Reasoning Split Feature

The `reasoning_split` feature is a critical component of the OpenAI integration that enables the model to produce separate thinking and response content. This is enabled via the `extra_body` parameter in API requests.

### Reasoning Split Mechanism

```mermaid
flowchart TD
    Request["OpenAIClient._make_api_request"] --> ExtraBody["Set extra_body:<br/>{'reasoning_split': True}"]
    ExtraBody --> API["Call self.client.chat.completions.create"]
    API --> Response["Response with<br/>reasoning_details field"]
    
    Response --> ParseThinking["Extract thinking from<br/>message.reasoning_details"]
    Response --> ParseContent["Extract content from<br/>message.content"]
    
    ParseThinking --> ThinkingList{"reasoning_details<br/>is list?"}
    ThinkingList -->|Yes| IterateDetails["Iterate reasoning blocks"]
    IterateDetails --> ExtractText["Extract detail.text"]
    ExtractText --> CombineThinking["Combine into thinking string"]
    
    ParseContent --> BuildResponse["Build LLMResponse"]
    CombineThinking --> BuildResponse
    
    BuildResponse --> StoreMsg["Store in Message History<br/>WITH reasoning_details"]
    
    StoreMsg --> NextTurn["Next API Call"]
    NextTurn --> PreserveReasoning["CRITICAL: Preserve reasoning_details<br/>in assistant message"]
    PreserveReasoning --> ContinueChain["Enable continuous<br/>chain of thought"]
    
    style ExtraBody stroke-dasharray: 5 5
    style PreserveReasoning stroke-width:4px
```

### Critical Implementation Notes

The preservation of `reasoning_details` in message history is **critical** for interleaved thinking to work properly. The complete assistant message, including the `reasoning_details` field, must be passed back to the model in subsequent turns. This ensures the model's chain of thought is not interrupted.

From the code comments at [mini_agent/llm/openai_client.py:160-166]():

> "IMPORTANT: Add reasoning_details if thinking is present. This is CRITICAL for Interleaved Thinking to work properly! The complete response_message (including reasoning_details) must be preserved in Message History and passed back to the model in the next turn."

**Sources:** [mini_agent/llm/openai_client.py:69](), [mini_agent/llm/openai_client.py:160-167](), [mini_agent/llm/openai_client.py:218-224]()

---

## Request and Response Flow

### Complete Request Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent Class"
    participant Client as "OpenAIClient"
    participant Prep as "_prepare_request"
    participant ConvMsg as "_convert_messages"
    participant ConvTool as "_convert_tools"
    participant Req as "_make_api_request"
    participant SDK as "AsyncOpenAI SDK"
    
    Agent->>Client: generate(messages, tools)
    Client->>Prep: Prepare request
    Prep->>ConvMsg: Convert internal Message objects
    ConvMsg-->>Prep: api_messages (OpenAI format)
    Prep->>ConvTool: Convert Tool definitions
    ConvTool-->>Prep: openai_tools
    Prep-->>Client: request_params
    
    Client->>Req: Execute request
    Note over Client,Req: Retry logic applied via async_retry
    
    Req->>SDK: chat.completions.create(model, messages, extra_body, tools)
    SDK-->>Req: ChatCompletion response
    Req-->>Client: response
    
    Client->>Client: _parse_response(response)
    Note over Client: Extract content, thinking,<br/>tool_calls, usage
    
    Client-->>Agent: LLMResponse
```

**Sources:** [mini_agent/llm/openai_client.py:261-295](), [mini_agent/llm/openai_client.py:48-78]()

### Response Parsing

The `_parse_response` method extracts data from the OpenAI response object and constructs an `LLMResponse`:

| Field | Source | Description |
|-------|--------|-------------|
| `content` | `response.choices[0].message.content` | Text content from the model |
| `thinking` | `response.choices[0].message.reasoning_details` | Thinking content from reasoning_split |
| `tool_calls` | `response.choices[0].message.tool_calls` | Array of tool invocations |
| `usage` | `response.usage` | Token usage statistics |
| `finish_reason` | (hardcoded) | Set to `"stop"` in current implementation |

**Tool Call Parsing:** Tool calls are converted from OpenAI format to Mini Agent's `ToolCall` schema:
- `id` is preserved.
- `type` is set to `"function"`.
- `function.arguments` is parsed from a JSON string to a dictionary.

**Sources:** [mini_agent/llm/openai_client.py:203-259]()

---

## Token Usage Tracking

The OpenAI client extracts token usage information from the API response and includes it in the `LLMResponse`. This enables the agent to track token consumption for context management and cost monitoring.

### Token Usage Structure

```mermaid
graph LR
    Response["OpenAI Response<br/>response.usage"] --> Check{"usage<br/>present?"}
    Check -->|Yes| Extract["Extract TokenUsage:<br/>prompt_tokens<br/>completion_tokens<br/>total_tokens"]
    Check -->|No| Null["usage = None"]
    
    Extract --> LLMResponse["Include in LLMResponse"]
    Null --> LLMResponse
    
    LLMResponse --> Agent["Agent uses for:<br/>- Context management<br/>- Token limit checks"]
```

**Implementation:**

The usage extraction at [mini_agent/llm/openai_client.py:245-251]() creates a `TokenUsage` object with three fields:
- `prompt_tokens`: Number of tokens in the input.
- `completion_tokens`: Number of tokens in the output.
- `total_tokens`: Sum of prompt and completion tokens.

**Sources:** [mini_agent/llm/openai_client.py:244-251]()

---

## Integration with Retry Logic

The OpenAI client integrates with Mini Agent's retry mechanism to handle transient API failures. When retry is enabled, the `_make_api_request` method is wrapped with the `async_retry` decorator.

### Retry Integration Flow

```mermaid
flowchart TD
    Generate["OpenAIClient.generate(messages, tools)"] --> PrepareReq["_prepare_request()"]
    PrepareReq --> CheckRetry{"retry_config.enabled?"}
    
    CheckRetry -->|Yes| WrapRetry["Wrap _make_api_request<br/>with @async_retry"]
    CheckRetry -->|No| DirectCall["Call _make_api_request directly"]
    
    WrapRetry --> RetryCall["api_call(api_messages, tools)"]
    RetryCall --> Attempt["Execute SDK request"]
    
    Attempt --> Success{"Success?"}
    Success -->|No| RetryLogic["Retry with exponential backoff<br/>Up to max_retries"]
    Success -->|Yes| Response["Return response"]
    
    RetryLogic --> Callback["Call on_retry callback"]
    Callback --> Attempt
    
    DirectCall --> Attempt
    Response --> Parse["_parse_response()"]
    Parse --> Return["Return LLMResponse"]
```

**Configuration:** The retry behavior is controlled by the `retry_config` parameter passed during client initialization. The retry logic itself is implemented in `mini_agent/retry.py` and utilized via the decorator.

**Sources:** [mini_agent/llm/openai_client.py:279-292](), [mini_agent/retry.py:46-95]()

---

## Key Differences from Anthropic Integration

| Aspect | OpenAI | Anthropic |
|--------|--------|-----------|
| **SDK** | `AsyncOpenAI` | `httpx.AsyncClient` |
| **System Message** | Included in messages array | Separate parameter |
| **Tool Arguments** | JSON string (needs parsing) | Dict object (native) |
| **Reasoning Content** | Via `reasoning_details` field with `reasoning_split=True` | Via thinking blocks in response |
| **API Endpoint** | `/v1/chat/completions` | `/v1/messages` |

**Sources:** [mini_agent/llm/openai_client.py:126-178](), [mini_agent/llm/openai_client.py:69](), [mini_agent/llm/anthropic_client.py:1-240]()

---

# Page: Retry and Error Handling

# Retry and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/config/system_prompt.md](mini_agent/config/system_prompt.md)
- [mini_agent/llm/anthropic_client.py](mini_agent/llm/anthropic_client.py)
- [mini_agent/retry.py](mini_agent/retry.py)

</details>



This page documents the retry mechanism and error handling strategies used in Mini Agent's LLM integration layer. The system implements a configurable exponential backoff retry logic to handle transient API failures, rate limiting, and network issues.

---

## Overview

Mini Agent implements a robust retry mechanism for all LLM API calls. This system is designed to handle transient failures such as network timeouts, HTTP 429 (Rate Limit), and HTTP 5xx (Server Error) without failing the entire agent task.

The retry system is:
- **Configurable**: Parameters like delay and max attempts are adjustable via `RetryConfig` [mini_agent/retry.py:23-50]().
- **Decoupled**: Implemented as an asynchronous decorator `async_retry` that is non-invasive to business logic [mini_agent/retry.py:73-138]().
- **Observable**: Supports an `on_retry` callback for logging or terminal feedback [mini_agent/retry.py:125-126]().

---

## Retry Configuration

The `RetryConfig` dataclass encapsulates the strategy for handling failures.

### RetryConfig Class
Defined in `mini_agent/retry.py`, this class manages the state of the retry policy:

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `enabled` | `bool` | `True` | Whether to enable the retry mechanism [mini_agent/retry.py:44](). |
| `max_retries` | `int` | `3` | Maximum number of retry attempts [mini_agent/retry.py:45](). |
| `initial_delay` | `float` | `1.0` | Initial delay in seconds [mini_agent/retry.py:46](). |
| `max_delay` | `float` | `60.0` | Maximum delay in seconds [mini_agent/retry.py:47](). |
| `exponential_base` | `float` | `2.0` | Base for exponential backoff [mini_agent/retry.py:48](). |
| `retryable_exceptions`| `tuple` | `(Exception,)`| Tuple of exception types that trigger a retry [mini_agent/retry.py:49](). |

### Exponential Backoff Formula
The delay is calculated using the `calculate_delay` method:
`delay = min(initial_delay * (exponential_base ** attempt), max_delay)` [mini_agent/retry.py:60-61]().

**Sources:** [mini_agent/retry.py:23-61]()

---

## Implementation Architecture

The retry mechanism bridges the "Natural Language Space" (where the agent requests a response) and the "Code Entity Space" (where API calls are executed).

### Entity Mapping: Retry Logic
The following diagram illustrates how high-level retry concepts map to specific code entities in the `mini_agent/retry.py` and `mini_agent/llm/` modules.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Policy["Retry Policy"]
        Logic["Retry Logic"]
        Error["Failure Handling"]
    end

    subgraph "Code Entity Space"
        Config["class RetryConfig"]
        Decorator["def async_retry"]
        Exhausted["class RetryExhaustedError"]
        Client["class AnthropicClient"]
    end

    Policy --> Config
    Logic --> Decorator
    Error --> Exhausted
    Client -- "applies" --> Decorator
    Decorator -- "reads" --> Config
```
**Sources:** [mini_agent/retry.py:23-138](), [mini_agent/llm/anthropic_client.py:8-39]()

### The `async_retry` Decorator
The `async_retry` function is a higher-order function that wraps asynchronous calls. It maintains a loop that catches `retryable_exceptions`, calculates delay, waits via `asyncio.sleep`, and re-executes the function until success or `max_retries` is reached [mini_agent/retry.py:102-129]().

If all attempts fail, it raises a `RetryExhaustedError`, which includes the original exception and the total number of attempts [mini_agent/retry.py:64-70]().

---

## LLM Client Integration

LLM clients like `AnthropicClient` use the retry mechanism to wrap their core API request methods.

### Sequence: API Request with Retry
This diagram shows the interaction between the `AnthropicClient` and the `async_retry` decorator during a network failure.

```mermaid
sequenceDiagram
    participant A as AnthropicClient
    participant D as async_retry (Wrapper)
    participant API as MiniMax/Anthropic API

    A->>D: generate() calls wrapped _make_api_request
    Note over D: Attempt 0
    D->>API: POST /messages
    API--xD: 429 Rate Limit / Timeout
    D->>D: on_retry callback (Log warning)
    D->>D: calculate_delay(0) -> 1.0s
    Note over D: asyncio.sleep(1.0)
    
    Note over D: Attempt 1
    D->>API: POST /messages
    API-->>D: 200 OK (LLM Response)
    D-->>A: Return anthropic.types.Message
```
**Sources:** [mini_agent/retry.py:97-136](), [mini_agent/llm/anthropic_client.py:48-81]()

### Conditional Application
In `AnthropicClient.generate()`, the retry decorator is applied dynamically based on the `retry_config.enabled` flag:

1. **Enabled**: The `_make_api_request` method is wrapped with `async_retry` and the `retry_callback` is passed to handle terminal feedback [mini_agent/llm/anthropic_client.py:277-283]().
2. **Disabled**: The method is called directly without the decorator [mini_agent/llm/anthropic_client.py:285-290]().

---

## Error Classification

While the default `RetryConfig` catches all `Exception` types [mini_agent/retry.py:33](), the system is designed to distinguish between errors that warrant a retry and those that should fail immediately.

| Error Type | Status | Typical Exception | Action |
|------------|--------|-------------------|--------|
| **Transient** | Retriable | `anthropic.RateLimitError`, `asyncio.TimeoutError` | Wait and Retry |
| **Authentication** | Terminal | `anthropic.AuthenticationError` | Raise Immediately |
| **Invalid Input** | Terminal | `anthropic.BadRequestError`, `TypeError` | Raise Immediately |
| **Server Error** | Retriable | `anthropic.InternalServerError` | Wait and Retry |

**Sources:** [mini_agent/retry.py:107-113](), [mini_agent/llm/anthropic_client.py:48-66]()

---

## Terminal Feedback via `on_retry`

The `on_retry` callback is a critical component for user experience. It allows the agent to inform the user through the terminal that a delay is occurring.

- **Signature**: `Callable[[Exception, int], None]` [mini_agent/retry.py:75]().
- **Usage**: When a retryable error occurs, the decorator invokes this callback with the current exception and the attempt number [mini_agent/retry.py:125-126]().
- **Integration**: The `LLMClientBase` provides a `retry_callback` which is passed to the decorator during the `generate()` call [mini_agent/llm/anthropic_client.py:277-281]().

**Sources:** [mini_agent/retry.py:125-126](), [mini_agent/llm/anthropic_client.py:277-283]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/config.py](mini_agent/config.py)
- [mini_agent/config/config-example.yaml](mini_agent/config/config-example.yaml)

</details>



## Purpose and Scope

This page provides a high-level reference for Mini Agent's configuration system, including the configuration files, their locations, and the overall object structure. Mini Agent uses a hierarchical configuration system with three primary files that control different aspects of the agent's behavior:

- `config.yaml` - Core agent, LLM, and tool settings.
- `mcp.json` - Model Context Protocol (MCP) tool server definitions.
- `system_prompt.md` - Agent system prompt and behavior instructions.

For detailed information about specific configuration aspects:
- For the configuration loading mechanism and `Config` class structure, see [Configuration System](#7.1).
- For complete `config.yaml` options documentation, see [config.yaml Reference](#7.2).
- For MCP server configuration and transport types, see [MCP Configuration](#7.3).
- For customizing agent behavior and placeholder injection, see [System Prompt Customization](#7.4).

Sources: [mini_agent/config.py:1-221](), [mini_agent/config/config-example.yaml:1-61]()

## Configuration Files Overview

Mini Agent's configuration system uses three files that work together to define the agent's capabilities and behavior:

| File | Purpose | Managed By | Location Priority |
|------|---------|------------|-------------------|
| `config.yaml` | Core configuration: API keys, model selection, tool toggles, agent limits | User required | Priority search (dev → user → package) |
| `mcp.json` | MCP server definitions with commands, arguments, and environment variables | User optional | Same directory as `config.yaml` |
| `system_prompt.md` | System prompt template defining agent personality and instructions | User customizable | Same directory as `config.yaml` |

All three files are typically located in the same directory, determined by the priority search mechanism.

**Configuration File Relationships**

```mermaid
graph TB
    subgraph "Configuration_Files" [Configuration Files]
        ConfigYAML["config.yaml"]
        McpJSON["mcp.json"]
        SystemPrompt["system_prompt.md"]
    end
    
    subgraph "Code_Entity_Space" [Code Entity Space: mini_agent/config.py]
        Config["class Config"]
        LLMConfig["class LLMConfig"]
        AgentConfig["class AgentConfig"]
        ToolsConfig["class ToolsConfig"]
        MCPConfig["class MCPConfig"]
        RetryConfig["class RetryConfig"]
    end
    
    subgraph "Runtime_Components" [Runtime Components]
        Agent["class Agent<br/>mini_agent/agent.py"]
        LLMWrapper["LLM Client Wrapper<br/>mini_agent/llm_wrapper.py"]
        MCPLoader["MCPServerConnection<br/>mini_agent/mcp_loader.py"]
    end
    
    ConfigYAML -->|"Config.from_yaml()"| Config
    Config --> LLMConfig
    Config --> AgentConfig
    Config --> ToolsConfig
    ToolsConfig --> MCPConfig
    LLMConfig --> RetryConfig
    
    McpJSON -.->|"Path from ToolsConfig.mcp_config_path"| MCPLoader
    SystemPrompt -.->|"Path from AgentConfig.system_prompt_path"| Agent
    
    Config -->|"Provides LLMConfig"| LLMWrapper
    Config -->|"Provides AgentConfig"| Agent
    Config -->|"Provides ToolsConfig"| MCPLoader
```

Sources: [mini_agent/config.py:66-164](), [mini_agent/config/config-example.yaml:1-61]()

## Configuration File Locations

Mini Agent searches for configuration files in a specific priority order. This allows developers to use local overrides without modifying the global user configuration or the default package settings.

**Priority Search Order**

```mermaid
graph TD
    Start([Configuration Load Request]) --> Search1{{"1. Development Config<br/>./mini_agent/config/"}}
    
    Search1 -->|"Exists"| LoadDev["Load from<br/>./mini_agent/config/"]
    Search1 -->|"Not Found"| Search2{{"2. User Config<br/>~/.mini-agent/config/"}}
    
    Search2 -->|"Exists"| LoadUser["Load from<br/>~/.mini-agent/config/"]
    Search2 -->|"Not Found"| Search3{{"3. Package Config<br/>&lt;package&gt;/mini_agent/config/"}}
    
    Search3 -->|"Exists"| LoadPkg["Load from<br/>&lt;package&gt;/mini_agent/config/"]
    Search3 -->|"Not Found"| Error["FileNotFoundError"]
    
    LoadDev --> Success([Configuration Loaded])
    LoadUser --> Success
    LoadPkg --> Success
```

**Implementation Details**

The priority search is implemented in the `Config.find_config_file()` method [mini_agent/config.py:177-206]():

1.  **Development Mode** (`./mini_agent/config/`): Highest priority. Used when running from the source repository [mini_agent/config.py:192-194]().
2.  **User Config** (`~/.mini-agent/config/`): Medium priority. Created by setup scripts for persistent user settings [mini_agent/config.py:197-199]().
3.  **Package Config** (`<package>/mini_agent/config/`): Lowest priority. Provides default fallback configuration bundled with the installation [mini_agent/config.py:202-204]().

Sources: [mini_agent/config.py:176-221](), [mini_agent/config/config-example.yaml:3-11]()

## Configuration Structure

The configuration is parsed into a hierarchy of Pydantic model classes defined in `mini_agent/config.py`.

### Configuration Sections

| Section | Class | Key Fields | Purpose |
|---------|-------|------------|---------|
| **LLM** | `LLMConfig` | `api_key`, `api_base`, `model`, `provider` | API credentials and model selection [mini_agent/config.py:22-30]() |
| **Agent** | `AgentConfig` | `max_steps`, `workspace_dir`, `system_prompt_path` | Execution limits and workspace paths [mini_agent/config.py:32-38]() |
| **Tools** | `ToolsConfig` | `enable_file_tools`, `enable_mcp`, `mcp_config_path` | Feature toggles for tool categories [mini_agent/config.py:48-64]() |
| **Retry** | `RetryConfig` | `max_retries`, `exponential_base` | LLM API call resilience settings [mini_agent/config.py:12-20]() |
| **MCP** | `MCPConfig` | `connect_timeout`, `execute_timeout` | Timeout settings for MCP servers [mini_agent/config.py:40-46]() |

Sources: [mini_agent/config.py:12-72](), [mini_agent/config/config-example.yaml:13-61]()

## Configuration Loading Process

The `Config.load()` method is the standard entry point for retrieving the active configuration.

**Loading Logic (Natural Language to Code Entity Mapping)**

```mermaid
flowchart TD
    Start([Start]) --> Load["Config.load()"]
    Load --> GetPath["Config.get_default_config_path()"]
    GetPath --> Find["Config.find_config_file('config.yaml')"]
    Find --> PathExists{Path found?}
    
    PathExists -- No --> Err[Raise FileNotFoundError]
    PathExists -- Yes --> FromYaml["Config.from_yaml(path)"]
    
    FromYaml --> Read["yaml.safe_load(f)"]
    Read --> ValidKey{api_key valid?}
    
    ValidKey -- No --> ValErr[Raise ValueError]
    ValidKey -- Yes --> Build[Instantiate Pydantic Models]
    
    Build --> Retry["RetryConfig(...)"]
    Build --> LLM["LLMConfig(...)"]
    Build --> Agent["AgentConfig(...)"]
    Build --> Tools["ToolsConfig(...)"]
    
    Retry --> LLM
    LLM --> Final["Config(llm, agent, tools)"]
    Agent --> Final
    Tools --> Final
    
    Final --> Return([Return Config Object])
```

Sources: [mini_agent/config.py:73-164]()

## Default Values Reference

Mini Agent provides defaults for most optional fields. If a field is omitted from `config.yaml`, these values are used:

| Field | Default |
|-------|---------|
| `api_base` | `"https://api.minimax.io"` |
| `model` | `"MiniMax-M2.5"` |
| `provider` | `"anthropic"` |
| `max_steps` | `50` |
| `workspace_dir` | `"./workspace"` |
| `enable_skills` | `true` |
| `connect_timeout` | `10.0` (seconds) |
| `execute_timeout` | `60.0` (seconds) |

Sources: [mini_agent/config.py:12-64](), [mini_agent/config/config-example.yaml:13-61]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/config.py](mini_agent/config.py)
- [mini_agent/config/config-example.yaml](mini_agent/config/config-example.yaml)

</details>



## Purpose and Scope

The Configuration System provides centralized configuration management for Mini Agent. It handles loading configuration files from multiple locations with priority-based resolution, validates settings using Pydantic schemas, and provides type-safe access to all configuration parameters.

This document covers the configuration loading mechanism, file location priority, and configuration class hierarchy. For details about individual configuration options, see [config.yaml Reference](7.2). For MCP-specific configuration, see [MCP Configuration](7.3). For system prompt customization, see [System Prompt Customization](7.4).

**Sources:** [mini_agent/config.py:1-221](), [mini_agent/config/config-example.yaml:1-61]()

## Configuration Architecture

The configuration system consists of a hierarchical structure of Pydantic models that mirror the YAML configuration file structure. The `Config` class serves as the root, containing three major sections: LLM configuration, Agent configuration, and Tools configuration.

### Configuration Class Hierarchy

```mermaid
graph TD
    Config["Config<br/>(mini_agent/config.py)"]
    Config --> LLMConfig["LLMConfig<br/>api_key, api_base, model, provider"]
    Config --> AgentConfig["AgentConfig<br/>max_steps, workspace_dir, system_prompt_path"]
    Config --> ToolsConfig["ToolsConfig<br/>enable flags, paths"]
    
    LLMConfig --> RetryConfig["RetryConfig<br/>max_retries, delays, exponential_base"]
    ToolsConfig --> MCPConfig["MCPConfig<br/>timeouts"]
    
    Config -.->|"load()"| SearchPriority["Priority Search<br/>1. dev/mini_agent/config/<br/>2. ~/.mini-agent/config/<br/>3. package/config/"]
    SearchPriority --> ConfigYAML["config.yaml"]
    
    Config -.->|"from_yaml(path)"| YAMLParsing["YAML Parsing<br/>+ Validation"]
    YAMLParsing --> ConfigInstance["Config Instance"]
```

**Sources:** [mini_agent/config.py:12-72]()

### Configuration Data Flow

```mermaid
flowchart LR
    User["User/Application"]
    
    subgraph "Config Loading"
        LoadMethod["Config.load()"]
        FindConfig["find_config_file('config.yaml')"]
        Priority1["1. ./mini_agent/config/config.yaml"]
        Priority2["2. ~/.mini-agent/config/config.yaml"]
        Priority3["3. package/config/config.yaml"]
    end
    
    subgraph "Parsing & Validation"
        ReadYAML["yaml.safe_load()"]
        ValidateAPI["Validate API Key"]
        ParseLLM["Parse LLMConfig"]
        ParseAgent["Parse AgentConfig"]
        ParseTools["Parse ToolsConfig"]
        CreateConfig["Create Config Instance"]
    end
    
    subgraph "Usage"
        AgentClass["Agent Class"]
        LLMClient["LLM Client Wrapper"]
        ToolLoaders["Tool Loaders"]
    end
    
    User --> LoadMethod
    LoadMethod --> FindConfig
    FindConfig --> Priority1
    Priority1 -.->|"not found"| Priority2
    Priority2 -.->|"not found"| Priority3
    Priority1 -.->|"found"| ReadYAML
    Priority2 -.->|"found"| ReadYAML
    Priority3 -.->|"found"| ReadYAML
    
    ReadYAML --> ValidateAPI
    ValidateAPI --> ParseLLM
    ParseLLM --> ParseAgent
    ParseAgent --> ParseTools
    ParseTools --> CreateConfig
    
    CreateConfig --> AgentClass
    CreateConfig --> LLMClient
    CreateConfig --> ToolLoaders
```

**Sources:** [mini_agent/config.py:74-164](), [mini_agent/config/config-example.yaml:3-11]()

## Configuration Classes

The configuration system uses Pydantic `BaseModel` classes to define schemas with type validation and default values. All configuration classes are defined in [mini_agent/config.py]().

### Config (Root Class)

The `Config` class is the root configuration object that aggregates all subsystem configurations.

| Attribute | Type | Description |
|-----------|------|-------------|
| `llm` | `LLMConfig` | LLM provider and API configuration |
| `agent` | `AgentConfig` | Agent execution parameters |
| `tools` | `ToolsConfig` | Tool enable/disable flags and paths |

**Key Methods:**

- `Config.load() -> Config` - Load configuration from default search path [mini_agent/config.py:74-79]()
- `Config.from_yaml(config_path) -> Config` - Load from specific YAML file [mini_agent/config.py:82-164]()
- `Config.find_config_file(filename) -> Path | None` - Search for any config file [mini_agent/config.py:177-206]()
- `Config.get_default_config_path() -> Path` - Get config.yaml path with priority search [mini_agent/config.py:209-221]()

**Sources:** [mini_agent/config.py:66-72]()

### LLMConfig

Configures the LLM provider connection and behavior. For MiniMax API, the `api_base` is automatically suffixed with `/anthropic` or `/v1` based on the selected `provider` [mini_agent/config/config-example.yaml:24-25]().

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `api_key` | `str` | (required) | API key for LLM provider |
| `api_base` | `str` | `"https://api.minimax.io"` | Base URL for API endpoint |
| `model` | `str` | `"MiniMax-M2.5"` | Model identifier |
| `provider` | `str` | `"anthropic"` | Provider type: `"anthropic"` or `"openai"` |
| `retry` | `RetryConfig` | (see RetryConfig) | Retry mechanism configuration |

**Sources:** [mini_agent/config.py:22-29](), [mini_agent/config/config-example.yaml:13-26]()

### RetryConfig

Configures the exponential backoff retry mechanism for LLM API calls.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enabled` | `bool` | `True` | Enable/disable retry mechanism |
| `max_retries` | `int` | `3` | Maximum retry attempts |
| `initial_delay` | `float` | `1.0` | Initial delay in seconds |
| `max_delay` | `float` | `60.0` | Maximum delay cap in seconds |
| `exponential_base` | `float` | `2.0` | Exponential backoff multiplier |

Retry delay formula: `delay = min(initial_delay * exponential_base^attempt, max_delay)`

**Sources:** [mini_agent/config.py:12-19](), [mini_agent/config/config-example.yaml:28-34]()

### AgentConfig

Configures agent execution behavior and file paths.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `max_steps` | `int` | `50` | Maximum execution steps before stopping |
| `workspace_dir` | `str` | `"./workspace"` | Working directory for file operations |
| `system_prompt_path` | `str` | `"system_prompt.md"` | System prompt file (relative to config dir) |

**Sources:** [mini_agent/config.py:32-37](), [mini_agent/config/config-example.yaml:36-39]()

### ToolsConfig

Controls which tools are enabled and their configuration paths.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enable_file_tools` | `bool` | `True` | Enable ReadTool, WriteTool, EditTool |
| `enable_bash` | `bool` | `True` | Enable BashTool |
| `enable_note` | `bool` | `True` | Enable SessionNoteTool |
| `enable_skills` | `bool` | `True` | Enable Claude Skills loader |
| `skills_dir` | `str` | `"./skills"` | Skills directory path |
| `enable_mcp` | `bool` | `True` | Enable MCP tools loader |
| `mcp_config_path` | `str` | `"mcp.json"` | MCP config file (relative to config dir) |
| `mcp` | `MCPConfig` | (see MCPConfig) | MCP timeout configuration |

**Sources:** [mini_agent/config.py:48-63](), [mini_agent/config/config-example.yaml:42-60]()

### MCPConfig

Configures timeout values for Model Context Protocol (MCP) server connections.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `connect_timeout` | `float` | `10.0` | Connection timeout in seconds |
| `execute_timeout` | `float` | `60.0` | Tool execution timeout in seconds |
| `sse_read_timeout` | `float` | `120.0` | Server-Sent Events read timeout in seconds |

**Sources:** [mini_agent/config.py:40-45](), [mini_agent/config/config-example.yaml:57-60]()

## File Location Priority

The configuration system searches for files in a three-tier priority hierarchy. This allows development configurations to override user configurations, which in turn override package defaults.

### Priority Order

```mermaid
graph TD
    FindConfig["find_config_file(filename)"]
    
    Priority1["Priority 1<br/>Development Mode<br/>./mini_agent/config/{filename}"]
    Priority2["Priority 2<br/>User Config<br/>~/.mini-agent/config/{filename}"]
    Priority3["Priority 3<br/>Package Install<br/>package/mini_agent/config/{filename}"]
    
    Found["Return Path"]
    NotFound["Return None"]
    
    FindConfig --> Priority1
    Priority1 -->|"exists()"| Found
    Priority1 -->|"not found"| Priority2
    Priority2 -->|"exists()"| Found
    Priority2 -->|"not found"| Priority3
    Priority3 -->|"exists()"| Found
    Priority3 -->|"not found"| NotFound
```

**Sources:** [mini_agent/config.py:177-206]()

### Search Locations

| Priority | Location | Purpose | Example Path |
|----------|----------|---------|--------------|
| 1 | `./mini_agent/config/` | Development mode - repo root | `/home/user/mini-agent/mini_agent/config/config.yaml` |
| 2 | `~/.mini-agent/config/` | User-specific settings | `/home/user/.mini-agent/config/config.yaml` |
| 3 | `<package>/mini_agent/config/` | Package installation defaults | `/usr/local/lib/python3.x/site-packages/mini_agent/config/config.yaml` |

The `find_config_file()` method works for all configuration files, not just `config.yaml`. The same priority order applies to:
- `config.yaml` - main configuration
- `mcp.json` - MCP server definitions
- `system_prompt.md` - system prompt template

**Sources:** [mini_agent/config.py:177-206](), [mini_agent/config/config-example.yaml:3-11]()

### Package Directory Resolution

The system uses the location of `config.py` itself to determine the package directory:

```python
# From mini_agent/config.py
@staticmethod
def get_package_dir() -> Path:
    """Get the package installation directory"""
    return Path(__file__).parent
```

This ensures the package config location is always correct regardless of installation method.

**Sources:** [mini_agent/config.py:167-174]()

## Configuration Loading Process

### Loading from Default Path

The most common usage pattern is to load configuration from the default search path:

```python
from mini_agent.config import Config

# Searches priority locations and loads config.yaml
config = Config.load()

# Access configuration
api_key = config.llm.api_key
max_steps = config.agent.max_steps
enable_mcp = config.tools.enable_mcp
```

**Sources:** [mini_agent/config.py:74-79]()

### Loading from Specific Path

For custom configurations or testing, load from an explicit path:

```python
from pathlib import Path
from mini_agent.config import Config

# Load from specific file
config = Config.from_yaml("/path/to/custom-config.yaml")

# Or using Path object
config_path = Path("configs") / "test-config.yaml"
config = Config.from_yaml(config_path)
```

**Sources:** [mini_agent/config.py:82-164]()

### YAML Parsing and Validation

The `from_yaml()` method performs the following steps:

```mermaid
flowchart TD
    Start["from_yaml(config_path)"]
    CheckExists{{"Path.exists()?"}}
    OpenFile["open(config_path)"]
    YAMLLoad["yaml.safe_load()"]
    CheckEmpty{{"Data is not None?"}}
    CheckAPIKey{{"'api_key' in data?"}}
    ValidateKey{{"api_key != 'YOUR_API_KEY_HERE'?"}}
    
    ParseRetry["Parse RetryConfig<br/>from 'retry' section"]
    ParseLLM["Parse LLMConfig<br/>api_key, api_base, model, provider"]
    ParseAgent["Parse AgentConfig<br/>max_steps, workspace_dir, system_prompt_path"]
    ParseMCP["Parse MCPConfig<br/>from tools.mcp section"]
    ParseTools["Parse ToolsConfig<br/>enable flags, paths, mcp"]
    
    CreateInstance["Create Config(llm, agent, tools)"]
    ReturnConfig["Return Config instance"]
    
    ErrorNotFound["raise FileNotFoundError"]
    ErrorEmpty["raise ValueError:<br/>'Configuration file is empty'"]
    ErrorMissingKey["raise ValueError:<br/>'missing required field: api_key'"]
    ErrorInvalidKey["raise ValueError:<br/>'configure a valid API Key'"]
    
    Start --> CheckExists
    CheckExists -->|"False"| ErrorNotFound
    CheckExists -->|"True"| OpenFile
    OpenFile --> YAMLLoad
    YAMLLoad --> CheckEmpty
    CheckEmpty -->|"False"| ErrorEmpty
    CheckEmpty -->|"True"| CheckAPIKey
    CheckAPIKey -->|"False"| ErrorMissingKey
    CheckAPIKey -->|"True"| ValidateKey
    ValidateKey -->|"False"| ErrorInvalidKey
    ValidateKey -->|"True"| ParseRetry
    
    ParseRetry --> ParseLLM
    ParseLLM --> ParseAgent
    ParseAgent --> ParseMCP
    ParseMCP --> ParseTools
    ParseTools --> CreateInstance
    CreateInstance --> ReturnConfig
```

**Sources:** [mini_agent/config.py:82-164]()

### Validation Rules

The configuration loader enforces several validation rules:

1. **File Existence**: Configuration file must exist at the specified path [mini_agent/config.py:97-98]().
2. **Non-Empty**: YAML file must contain data [mini_agent/config.py:103-104]().
3. **Required Fields**: `api_key` must be present [mini_agent/config.py:107-108]().
4. **Valid API Key**: `api_key` cannot be the placeholder `"YOUR_API_KEY_HERE"` [mini_agent/config.py:110-111]().
5. **Type Safety**: All fields are validated against Pydantic schemas [mini_agent/config.py:113-164]().

**Sources:** [mini_agent/config.py:96-112]()

## Finding Related Configuration Files

The `find_config_file()` method provides a unified way to locate any configuration file using the same priority hierarchy:

```python
from mini_agent.config import Config

# Find config.yaml
config_yaml = Config.find_config_file("config.yaml")

# Find mcp.json  
mcp_json = Config.find_config_file("mcp.json")

# Find system_prompt.md
system_prompt = Config.find_config_file("system_prompt.md")

# Returns None if not found
custom_file = Config.find_config_file("custom.yaml")
if custom_file is None:
    print("Custom file not found in any priority location")
```

This method is used internally by the agent and tool loaders to locate `mcp.json` and `system_prompt.md` using the same priority system as `config.yaml`.

**Sources:** [mini_agent/config.py:177-206]()

## Integration with Agent System

The configuration system integrates with the core agent components as shown below:

```mermaid
graph TB
    ConfigLoad["Config.load()"]
    ConfigInstance["Config Instance"]
    
    subgraph "Agent Initialization"
        AgentInit["Agent.__init__()"]
        AgentConfig["agent.max_steps<br/>agent.workspace_dir<br/>agent.system_prompt_path"]
    end
    
    subgraph "LLM Client"
        LLMWrapper["LLMClientWrapper"]
        LLMConfig["llm.api_key<br/>llm.api_base<br/>llm.model<br/>llm.provider<br/>llm.retry"]
        AnthropicClient["AnthropicClient"]
        OpenAIClient["OpenAIClient"]
    end
    
    subgraph "Tool System"
        ToolInit["Tool Initialization"]
        ToolsConfig["tools.enable_file_tools<br/>tools.enable_bash<br/>tools.enable_note<br/>tools.enable_skills<br/>tools.enable_mcp"]
        BasicTools["BasicTools"]
        SkillLoader["SkillLoader"]
        MCPLoader["MCPLoader"]
    end
    
    ConfigLoad --> ConfigInstance
    ConfigInstance --> AgentInit
    ConfigInstance --> LLMWrapper
    ConfigInstance --> ToolInit
    
    AgentInit --> AgentConfig
    
    LLMWrapper --> LLMConfig
    LLMConfig --> AnthropicClient
    LLMConfig --> OpenAIClient
    
    ToolInit --> ToolsConfig
    ToolsConfig --> BasicTools
    ToolsConfig --> SkillLoader
    ToolsConfig --> MCPLoader
```

**Sources:** [mini_agent/config.py:66-72](), [mini_agent/config/config-example.yaml:13-60]()

## Error Handling

The configuration system provides clear error messages for common configuration issues:

| Error Type | Condition | Error Message |
|------------|-----------|---------------|
| `FileNotFoundError` | No config.yaml in any priority location | `"Configuration file not found. Run scripts/setup-config.sh or place config.yaml in mini_agent/config/."` |
| `FileNotFoundError` | Specific path doesn't exist | `"Configuration file does not exist: {path}"` |
| `ValueError` | Empty YAML file | `"Configuration file is empty"` |
| `ValueError` | Missing api_key field | `"Configuration file missing required field: api_key"` |
| `ValueError` | Placeholder API key | `"Please configure a valid API Key"` |

**Sources:** [mini_agent/config.py:78-111]()

## Configuration File Structure

The configuration system expects YAML files with the following top-level structure:

```yaml
# LLM Configuration
api_key: "..."
api_base: "..."
model: "..."
provider: "..."
retry:
  enabled: true
  max_retries: 3
  # ...

# Agent Configuration
max_steps: 100
workspace_dir: "./workspace"
system_prompt_path: "system_prompt.md"

# Tools Configuration
tools:
  enable_file_tools: true
  enable_bash: true
  enable_note: true
  enable_skills: true
  skills_dir: "./skills"
  enable_mcp: true
  mcp_config_path: "mcp.json"
  mcp:
    connect_timeout: 10.0
    execute_timeout: 60.0
    sse_read_timeout: 120.0
```

For complete documentation of all configuration options and their meanings, see [config.yaml Reference](7.2).

**Sources:** [mini_agent/config/config-example.yaml:1-61]()

---

# Page: config.yaml Reference

# config.yaml Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/config.py](mini_agent/config.py)
- [mini_agent/config/config-example.yaml](mini_agent/config/config-example.yaml)

</details>



This page provides a complete reference for all configuration options available in `config.yaml`, the primary configuration file for Mini Agent. For information about the configuration loading system and priority hierarchy, see [Configuration System](#7.1). For MCP-specific server definitions, see [MCP Configuration](#7.3). For customizing agent behavior, see [System Prompt Customization](#7.4).

## Overview

The `config.yaml` file controls all aspects of Mini Agent's behavior, including LLM settings, agent execution parameters, and tool availability. It follows a hierarchical structure with four main sections: LLM configuration, retry configuration, agent configuration, and tools configuration.

**Sources:** [mini_agent/config/config-example.yaml:1-61]()

## Configuration File Structure

The configuration file is organized into top-level sections that map directly to Pydantic model classes in the codebase:

### Configuration Class Hierarchy

```mermaid
graph TD
    Config["Config<br/>(Main Configuration)"]
    LLMConfig["LLMConfig<br/>(llm section)"]
    AgentConfig["AgentConfig<br/>(agent section)"]
    ToolsConfig["ToolsConfig<br/>(tools section)"]
    RetryConfig["RetryConfig<br/>(retry subsection)"]
    MCPConfig["MCPConfig<br/>(mcp subsection)"]
    
    Config --> LLMConfig
    Config --> AgentConfig
    Config --> ToolsConfig
    
    LLMConfig --> RetryConfig
    ToolsConfig --> MCPConfig
    
    style Config stroke-width:2px
    style LLMConfig stroke-width:2px
    style AgentConfig stroke-width:2px
    style ToolsConfig stroke-width:2px
```

**Configuration Structure Mapping**

The YAML structure maps to Python classes defined in `mini_agent/config.py` as follows:

| YAML Path | Python Class | Purpose |
|-----------|--------------|---------|
| Root level | `Config` | Main configuration container [mini_agent/config.py:66-71]() |
| Top-level fields | `LLMConfig` | LLM API settings [mini_agent/config.py:22-30]() |
| `retry.*` | `RetryConfig` | Retry mechanism settings [mini_agent/config.py:12-19]() |
| (Derived from top-level) | `AgentConfig` | Agent execution parameters [mini_agent/config.py:32-37]() |
| `tools.*` | `ToolsConfig` | Tool availability and settings [mini_agent/config.py:48-64]() |
| `tools.mcp.*` | `MCPConfig` | MCP timeout settings [mini_agent/config.py:40-45]() |

**Sources:** [mini_agent/config.py:12-72]()

## LLM Configuration

LLM configuration controls how Mini Agent connects to and interacts with language model providers. These settings are specified as top-level fields in `config.yaml` and are parsed into the `LLMConfig` class [mini_agent/config.py:123-129]().

### Required Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `api_key` | string | API key for authentication | `"sk-abc123..."` |

### Optional Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `api_base` | string | `"https://api.minimax.io"` | Base URL for API requests |
| `model` | string | `"MiniMax-M2.5"` | Model identifier |
| `provider` | string | `"anthropic"` | LLM provider type: `"anthropic"` or `"openai"` |

### API Base URL Configuration

Mini Agent supports two deployment regions for the MiniMax API [mini_agent/config/config-example.yaml:14-21]():

**Global Platform:**
```yaml
api_base: "https://api.minimax.io"
```
Use this for international deployments. Register at https://platform.minimax.io

**China Platform:**
```yaml
api_base: "https://api.minimaxi.com"
```
Use this for deployments within China. Register at https://platform.minimaxi.com

### Provider Selection

The `provider` field determines which API protocol to use. When using MiniMax API, the appropriate endpoint suffix (`/anthropic` or `/v1`) is automatically appended to `api_base` based on the provider selection [mini_agent/config/config-example.yaml:23-26]().

**Example Configuration:**

```yaml
# Anthropic provider (default)
api_key: "YOUR_API_KEY_HERE"
api_base: "https://api.minimax.io"
model: "MiniMax-M2.5"
provider: "anthropic"

# OpenAI provider
api_key: "YOUR_API_KEY_HERE"
api_base: "https://api.minimax.io"
model: "MiniMax-M2.5"
provider: "openai"
```

**Sources:** [mini_agent/config/config-example.yaml:13-27](), [mini_agent/config.py:22-29](), [mini_agent/config.py:123-129]()

## Retry Configuration

The retry mechanism provides resilience against transient API failures using exponential backoff. These settings are configured under the `retry` section and parsed into the `RetryConfig` class [mini_agent/config.py:114-121]().

### Retry Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enabled` | boolean | `true` | Enable/disable retry mechanism |
| `max_retries` | integer | `3` | Maximum number of retry attempts |
| `initial_delay` | float | `1.0` | Initial delay in seconds before first retry |
| `max_delay` | float | `60.0` | Maximum delay in seconds between retries |
| `exponential_base` | float | `2.0` | Base for exponential backoff calculation |

### Exponential Backoff Calculation

The delay between retries is calculated as:
`delay = min(initial_delay * exponential_base^attempt, max_delay)` [mini_agent/config/config-example.yaml:34]()

**Example with defaults:**
- Attempt 1: 1.0 * 2^0 = 1.0 seconds
- Attempt 2: 1.0 * 2^1 = 2.0 seconds
- Attempt 3: 1.0 * 2^2 = 4.0 seconds

**Sources:** [mini_agent/config/config-example.yaml:28-34](), [mini_agent/config.py:12-19](), [mini_agent/config.py:114-121]()

## Agent Configuration

Agent configuration controls the execution environment and behavioral parameters of the agent. These settings are specified as top-level fields in `config.yaml` and are parsed into the `AgentConfig` class [mini_agent/config.py:132-136]().

### Agent Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `max_steps` | integer | `50` | Maximum number of execution steps before termination |
| `workspace_dir` | string | `"./workspace"` | Directory for file operations and workspace files |
| `system_prompt_path` | string | `"system_prompt.md"` | Path to system prompt file (relative to config directory) |

### Execution Steps

The `max_steps` parameter limits the number of iterations in the agent execution loop to prevent infinite loops [mini_agent/config.py:35]().

### Workspace Directory

The `workspace_dir` specifies where file tools operate. The agent can read/write/edit files within this directory and execute bash commands with this as the working directory [mini_agent/config/config-example.yaml:38]().

### System Prompt Path

The `system_prompt_path` specifies the location of the system prompt file that defines the agent's behavior and capabilities [mini_agent/config.py:37]().

**Sources:** [mini_agent/config/config-example.yaml:36-39](), [mini_agent/config.py:32-37](), [mini_agent/config.py:132-136]()

## Tools Configuration

The tools configuration controls which tool categories are enabled and how they are configured. All settings are under the `tools` section and are parsed into the `ToolsConfig` class [mini_agent/config.py:149-158]().

### Tools Configuration Structure

```mermaid
graph TD
    "ToolsConfig"["tools: (ToolsConfig)"]
    "BasicTools"["Basic Tool Flags"]
    "SkillsConfig"["Skills Configuration"]
    "MCPConfigSection"["MCP Configuration"]
    
    "FileTools"["enable_file_tools: bool"]
    "BashTool"["enable_bash: bool"]
    "NoteTool"["enable_note: bool"]
    
    "SkillsEnabled"["enable_skills: bool"]
    "SkillsDir"["skills_dir: string"]
    
    "MCPEnabled"["enable_mcp: bool"]
    "MCPConfigPath"["mcp_config_path: string"]
    "MCPTimeouts"["mcp: MCPConfig"]
    
    "ConnectTimeout"["connect_timeout: float"]
    "ExecuteTimeout"["execute_timeout: float"]
    "SSETimeout"["sse_read_timeout: float"]
    
    "ToolsConfig" --> "BasicTools"
    "ToolsConfig" --> "SkillsConfig"
    "ToolsConfig" --> "MCPConfigSection"
    
    "BasicTools" --> "FileTools"
    "BasicTools" --> "BashTool"
    "BasicTools" --> "NoteTool"
    
    "SkillsConfig" --> "SkillsEnabled"
    "SkillsConfig" --> "SkillsDir"
    
    "MCPConfigSection" --> "MCPEnabled"
    "MCPConfigSection" --> "MCPConfigPath"
    "MCPConfigSection" --> "MCPTimeouts"
    
    "MCPTimeouts" --> "ConnectTimeout"
    "MCPTimeouts" --> "ExecuteTimeout"
    "MCPTimeouts" --> "SSETimeout"
```

### Basic Tools Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enable_file_tools` | boolean | `true` | Enable file operations: `ReadTool`, `WriteTool`, `EditTool` [mini_agent/config.py:52]() |
| `enable_bash` | boolean | `true` | Enable bash command execution tool [mini_agent/config.py:53]() |
| `enable_note` | boolean | `true` | Enable session note tool for persistent memory [mini_agent/config.py:54]() |

### Claude Skills Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enable_skills` | boolean | `true` | Enable Claude Skills system [mini_agent/config.py:57]() |
| `skills_dir` | string | `"./skills"` | Path to skills directory [mini_agent/config.py:58]() |

### MCP Tools Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enable_mcp` | boolean | `true` | Enable MCP (Model Context Protocol) tools [mini_agent/config.py:61]() |
| `mcp_config_path` | string | `"mcp.json"` | Path to MCP server configuration file [mini_agent/config.py:62]() |

### MCP Timeout Configuration

MCP timeout settings prevent hanging when external MCP servers become unresponsive. These are configured under `tools.mcp` and are parsed into the `MCPConfig` class [mini_agent/config.py:40-45]().

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `connect_timeout` | float | `10.0` | Connection timeout in seconds [mini_agent/config.py:43]() |
| `execute_timeout` | float | `60.0` | Tool execution timeout in seconds [mini_agent/config.py:44]() |
| `sse_read_timeout` | float | `120.0` | SSE read timeout in seconds [mini_agent/config.py:45]() |

**Sources:** [mini_agent/config/config-example.yaml:42-60](), [mini_agent/config.py:40-63](), [mini_agent/config.py:139-158]()

## Configuration Loading and Validation

The configuration loading process involves file discovery, YAML parsing, and validation through Pydantic models.

### Configuration Loading Flow

```mermaid
flowchart TD
    "Start"["Config.load()"] --> "GetPath"["Config.get_default_config_path()"]
    "GetPath" --> "SearchPaths"["find_config_file('config.yaml')"]
    
    "SearchPaths" --> "CheckDev"{"Development config exists?<br/>mini_agent/config/config.yaml"}
    "CheckDev" -->|Yes| "UseDev"["Use development config"]
    "CheckDev" -->|No| "CheckUser"
    
    "CheckUser"{"User config exists?<br/>~/.mini-agent/config/config.yaml"}
    "CheckUser" -->|Yes| "UseUser"["Use user config"]
    "CheckUser" -->|No| "CheckPkg"
    
    "CheckPkg"{"Package config exists?<br/>package/mini_agent/config/config.yaml"}
    "CheckPkg" -->|Yes| "UsePkg"["Use package config"]
    "CheckPkg" -->|No| "Error"["FileNotFoundError"]
    
    "UseDev" --> "LoadYAML"["yaml.safe_load()"]
    "UseUser" --> "LoadYAML"
    "UsePkg" --> "LoadYAML"
    
    "LoadYAML" --> "Validate"["Pydantic validation"]
    "Validate" --> "ValidateKey"{"api_key valid?"}
    "ValidateKey" -->|No| "ValueError"["ValueError:<br/>Invalid or missing API key"]
    "ValidateKey" -->|Yes| "BuildConfig"["Construct Config object"]
    
    "BuildConfig" --> "ParseLLM"["LLMConfig"]
    "BuildConfig" --> "ParseAgent"["AgentConfig"]
    "BuildConfig" --> "ParseTools"["ToolsConfig"]
    
    "ParseLLM" --> "ConfigObj"["Config instance"]
    "ParseAgent" --> "ConfigObj"
    "ParseTools" --> "ConfigObj"
    
    "ConfigObj" --> "Return"["Return Config"]
```

### Validation Rules

The configuration loader enforces the following validation rules in `mini_agent/config.py`:
- **File exists**: `FileNotFoundError` if no config is found [mini_agent/config.py:97-98]().
- **File not empty**: `ValueError` if the file is empty [mini_agent/config.py:103-104]().
- **api_key present**: `ValueError` if `api_key` is missing [mini_agent/config.py:107-108]().
- **api_key valid**: `ValueError` if `api_key` is the placeholder string [mini_agent/config.py:110-111]().

**Sources:** [mini_agent/config.py:73-164](), [mini_agent/config.py:176-220]()

---

# Page: MCP Configuration

# MCP Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/config/mcp-example.json](mini_agent/config/mcp-example.json)
- [mini_agent/tools/bash_tool.py](mini_agent/tools/bash_tool.py)
- [mini_agent/tools/mcp_loader.py](mini_agent/tools/mcp_loader.py)
- [scripts/setup-config.ps1](scripts/setup-config.ps1)
- [scripts/setup-config.sh](scripts/setup-config.sh)
- [tests/test_mcp.py](tests/test_mcp.py)

</details>



This page documents the structure and options for the `mcp.json` configuration file, which defines Model Context Protocol (MCP) servers that Mini Agent connects to for extended tool capabilities. This configuration file controls server definitions, connection parameters, timeout settings, and environment variables for MCP integration.

For information about the overall configuration system and file loading priority, see [Configuration System](#7.1). For LLM and agent configuration options, see [config.yaml Reference](#7.2).

**Sources:** [mini_agent/tools/mcp_loader.py:1-434]()

## Configuration File Location

Mini Agent loads MCP configuration from `mcp.json` using a fallback mechanism:

1. **Primary**: `mcp.json` in the configuration directory
2. **Fallback**: `mcp-example.json` if `mcp.json` does not exist

The configuration directory follows the same priority hierarchy as other config files:
- Development: `./mini_agent/config/`
- User: `~/.mini-agent/config/`
- Package: `<package>/config/`

The `_resolve_mcp_config_path()` function [mini_agent/tools/mcp_loader.py:299-328]() implements this fallback logic, automatically using `mcp-example.json` as a template if the user-specific `mcp.json` has not been created.

**Sources:** [mini_agent/tools/mcp_loader.py:299-328](), [scripts/setup-config.sh:52-55](), [scripts/setup-config.ps1:67-76]()

## File Structure and Schema

The `mcp.json` file uses the following top-level structure:

```json
{
  "mcpServers": {
    "server_name": {
      // server configuration
    }
  }
}
```

Each server entry under `mcpServers` is identified by a unique name and contains configuration options specific to that server. The `load_mcp_tools_async()` function [mini_agent/tools/mcp_loader.py:330-426]() parses this structure and initializes connections.

### MCP Configuration Loading Flow

```mermaid
flowchart TD
    LoadRequest["load_mcp_tools_async()"] --> ResolvePath["_resolve_mcp_config_path()"]
    ResolvePath --> CheckPrimary{mcp.json exists?}
    CheckPrimary -->|Yes| UsePrimary["Use mcp.json"]
    CheckPrimary -->|No| CheckFallback{mcp-example.json exists?}
    CheckFallback -->|Yes| UseFallback["Use mcp-example.json"]
    CheckFallback -->|No| ReturnEmpty["Return empty list"]
    
    UsePrimary --> ParseJSON["Parse JSON"]
    UseFallback --> ParseJSON
    ParseJSON --> GetServers["Extract mcpServers"]
    
    GetServers --> IterateServers["For each server"]
    IterateServers --> CheckDisabled{disabled=true?}
    CheckDisabled -->|Yes| Skip["Skip server"]
    CheckDisabled -->|No| DetermineType["_determine_connection_type()"]
    
    DetermineType --> Validate{Valid config?}
    Validate -->|No| Skip
    Validate -->|Yes| CreateConnection["MCPServerConnection()"]
    
    CreateConnection --> Connect["connection.connect()"]
    Connect --> Success{Connected?}
    Success -->|Yes| AddToGlobal["Add to _mcp_connections"]
    Success -->|No| Skip
    
    AddToGlobal --> ExtractTools["Extract tools"]
    ExtractTools --> WrapTools["Wrap as MCPTool instances"]
    WrapTools --> ReturnTools["Return tool list"]
    Skip --> CheckMore{More servers?}
    CheckMore -->|Yes| IterateServers
    CheckMore -->|No| ReturnTools
```

**Sources:** [mini_agent/tools/mcp_loader.py:330-426](), [mini_agent/tools/mcp_loader.py:299-328]()

## Connection Types

Mini Agent supports four connection types for MCP servers, each with different transport mechanisms:

| Connection Type | Transport | Use Case | Auto-detected When |
|----------------|-----------|----------|-------------------|
| `stdio` | Standard I/O | Local processes (Node.js, Python scripts) | `command` present, no `url` |
| `sse` | Server-Sent Events | Remote HTTP servers with streaming | `type: "sse"` explicit |
| `http` | HTTP | Remote HTTP servers | `type: "http"` explicit |
| `streamable_http` | Streamable HTTP | Remote MCP servers (default) | `url` present, no explicit type |

The `_determine_connection_type()` function [mini_agent/tools/mcp_loader.py:288-296]() implements auto-detection logic:

```python
def _determine_connection_type(server_config: dict) -> ConnectionType:
    explicit_type = server_config.get("type", "").lower()
    if explicit_type in ("stdio", "sse", "http", "streamable_http"):
        return explicit_type
    # Auto-detect: if url exists, default to streamable_http; otherwise stdio
    if server_config.get("url"):
        return "streamable_http"
    return "stdio"
```

**Sources:** [mini_agent/tools/mcp_loader.py:288-296](), [mini_agent/tools/mcp_loader.py:17-18](), [tests/test_mcp.py:34-81]()

## Server Configuration Options

### Common Fields

All server types support these common fields:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `description` | string | No | Human-readable description of the server's purpose |
| `disabled` | boolean | No | Set to `true` to skip loading this server (default: `false`) |

The loader checks the `disabled` flag [mini_agent/tools/mcp_loader.py:381-383]() before attempting to connect.

### STDIO Server Configuration

STDIO servers execute local commands and communicate via standard input/output streams.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | No | Set to `"stdio"` (auto-detected if `command` present) |
| `command` | string | Yes | Executable command to run |
| `args` | array | No | Command-line arguments (default: `[]`) |
| `env` | object | No | Environment variables as key-value pairs |

**Example:**
```json
{
  "memory": {
    "description": "Knowledge graph memory system",
    "type": "stdio",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-memory"],
    "env": {
      "LOG_LEVEL": "info"
    }
  }
}
```

The `MCPServerConnection._connect_stdio()` method [mini_agent/tools/mcp_loader.py:234-237]() uses `StdioServerParameters` to launch the subprocess with the specified command, args, and environment.

**Sources:** [mini_agent/tools/mcp_loader.py:234-237](), [mini_agent/config/mcp-example.json:19-27]()

### URL-Based Server Configuration

URL-based servers (SSE, HTTP, Streamable HTTP) connect to remote MCP endpoints over HTTP.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `url` | string | Yes | Server endpoint URL |
| `type` | string | No | Connection type: `"sse"`, `"http"`, or `"streamable_http"` (default: auto-detect as `"streamable_http"`) |
| `headers` | object | No | HTTP headers as key-value pairs |

**Example:**
```json
{
  "remote_mcp": {
    "description": "Remote MCP server",
    "url": "https://mcp.example.com/mcp",
    "type": "streamable_http",
    "headers": {
      "Authorization": "Bearer token123"
    }
  }
}
```

The connection methods vary by type:
- SSE: `_connect_sse()` [mini_agent/tools/mcp_loader.py:239-251]()
- Streamable HTTP: `_connect_streamable_http()` [mini_agent/tools/mcp_loader.py:253-267]()

Both methods pass timeout parameters to the underlying MCP client.

**Sources:** [mini_agent/tools/mcp_loader.py:239-267]()

### Git Repository Installation

STDIO servers can install packages directly from Git repositories using package managers like `uvx` or `npx`:

```json
{
  "minimax_search": {
    "description": "MiniMax Search from Git repository",
    "type": "stdio",
    "command": "uvx",
    "args": [
      "--from",
      "git+https://github.com/MiniMax-AI/minimax_search",
      "minimax-search"
    ],
    "env": {
      "JINA_API_KEY": "",
      "SERPER_API_KEY": ""
    }
  }
}
```

This approach allows installing MCP servers from source repositories without manual installation steps.

**Sources:** [mini_agent/config/mcp-example.json:3-18](), [tests/test_mcp.py:360-419]()

## Timeout Configuration

Mini Agent provides configurable timeout settings to prevent hanging connections and long-running tool executions.

### Timeout Types

| Timeout | Applies To | Default | Purpose |
|---------|-----------|---------|---------|
| `connect_timeout` | All types | 10.0s | Maximum time to establish connection |
| `execute_timeout` | All types | 60.0s | Maximum time for tool execution |
| `sse_read_timeout` | SSE, Streamable HTTP | 120.0s | Maximum idle time for SSE streams |

### Global Timeout Configuration

The `MCPTimeoutConfig` dataclass [mini_agent/tools/mcp_loader.py:22-27]() defines default timeout values:

```python
@dataclass
class MCPTimeoutConfig:
    connect_timeout: float = 10.0
    execute_timeout: float = 60.0
    sse_read_timeout: float = 120.0
```

Global timeouts can be modified programmatically using `set_mcp_timeout_config()` [mini_agent/tools/mcp_loader.py:34-52]():

```python
from mini_agent.tools.mcp_loader import set_mcp_timeout_config

set_mcp_timeout_config(
    connect_timeout=20.0,
    execute_timeout=120.0,
    sse_read_timeout=180.0
)
```

### Per-Server Timeout Overrides

Individual servers can override global timeout settings in `mcp.json`:

```json
{
  "slow_server": {
    "url": "https://slow.example.com/mcp",
    "connect_timeout": 30.0,
    "execute_timeout": 300.0,
    "sse_read_timeout": 600.0
  }
}
```

The `MCPServerConnection` class [mini_agent/tools/mcp_loader.py:122-282]() stores per-server overrides and uses helper methods to resolve effective timeouts:

- `_get_connect_timeout()` [mini_agent/tools/mcp_loader.py:159-161]()
- `_get_execute_timeout()` [mini_agent/tools/mcp_loader.py:167-169]()
- `_get_sse_read_timeout()` [mini_agent/tools/mcp_loader.py:163-165]()

These methods return the per-server override if present, otherwise fall back to the global default.

### Timeout Enforcement Flow

```mermaid
flowchart TD
    ToolCall["Tool execution requested"] --> GetTimeout["MCPTool.execute()"]
    GetTimeout --> CheckOverride{Per-server timeout?}
    CheckOverride -->|Yes| UseOverride["Use server's execute_timeout"]
    CheckOverride -->|No| UseGlobal["Use global execute_timeout"]
    
    UseOverride --> WrapTimeout["asyncio.timeout()"]
    UseGlobal --> WrapTimeout
    
    WrapTimeout --> CallRemote["session.call_tool()"]
    CallRemote --> CheckResult{Completed?}
    CheckResult -->|Within timeout| ReturnSuccess["Return ToolResult"]
    CheckResult -->|Timeout| ReturnTimeout["Return ToolResult with timeout error"]
    
    Connect["Server connection"] --> GetConnectTimeout{Per-server connect_timeout?}
    GetConnectTimeout -->|Yes| UseConnectOverride["Use server's connect_timeout"]
    GetConnectTimeout -->|No| UseConnectGlobal["Use global connect_timeout"]
    
    UseConnectOverride --> WrapConnect["asyncio.timeout()"]
    UseConnectGlobal --> WrapConnect
    
    WrapConnect --> InitConnection["Initialize MCP session"]
    InitConnection --> CheckConnect{Connected?}
    CheckConnect -->|Within timeout| ConnectSuccess["Load tools"]
    CheckConnect -->|Timeout| ConnectFail["Log error, skip server"]
```

**Sources:** [mini_agent/tools/mcp_loader.py:22-57](), [mini_agent/tools/mcp_loader.py:89-119](), [mini_agent/tools/mcp_loader.py:171-232]()

## Environment Variables

Environment variables are specified in the `env` field for STDIO servers. These are passed to the subprocess when launching the MCP server.

### Common Use Cases

| Purpose | Example Variables |
|---------|------------------|
| API Keys | `JINA_API_KEY`, `SERPER_API_KEY`, `MINIMAX_API_KEY` |
| Configuration | `LOG_LEVEL`, `DEBUG`, `NODE_ENV` |
| Credentials | `API_TOKEN`, `AUTH_TOKEN` |

### Example with Multiple Variables

```json
{
  "minimax_search": {
    "command": "uvx",
    "args": ["--from", "git+https://github.com/MiniMax-AI/minimax_search", "minimax-search"],
    "env": {
      "JINA_API_KEY": "jina-abc123",
      "SERPER_API_KEY": "serper-xyz789",
      "MINIMAX_API_KEY": "minimax-key456",
      "LOG_LEVEL": "info"
    }
  }
}
```

Environment variables are merged with the system environment when creating the subprocess [mini_agent/tools/mcp_loader.py:236]():

```python
server_params = StdioServerParameters(
    command=self.command,
    args=self.args,
    env=self.env if self.env else None
)
```

**Note:** URL-based servers do not support the `env` field. Authentication for remote servers should use HTTP headers instead.

**Sources:** [mini_agent/tools/mcp_loader.py:234-237](), [mini_agent/config/mcp-example.json:12-16]()

## MCPServerConnection Architecture

The `MCPServerConnection` class manages the lifecycle of a single MCP server connection:

```mermaid
classDiagram
    class MCPServerConnection {
        +string name
        +ConnectionType connection_type
        +string command
        +list~string~ args
        +dict env
        +string url
        +dict headers
        +float connect_timeout
        +float execute_timeout
        +float sse_read_timeout
        +ClientSession session
        +AsyncExitStack exit_stack
        +list~MCPTool~ tools
        +connect() bool
        +disconnect() void
        -_connect_stdio()
        -_connect_sse()
        -_connect_streamable_http()
        -_get_connect_timeout() float
        -_get_execute_timeout() float
        -_get_sse_read_timeout() float
    }
    
    class MCPTool {
        -string _name
        -string _description
        -dict _parameters
        -ClientSession _session
        -float _execute_timeout
        +execute(**kwargs) ToolResult
    }
    
    class ClientSession {
        <<mcp.ClientSession>>
        +initialize()
        +list_tools()
        +call_tool(name, arguments)
    }
    
    class ToolResult {
        +bool success
        +string content
        +string error
    }
    
    MCPServerConnection "1" --> "*" MCPTool : creates
    MCPServerConnection "1" --> "1" ClientSession : manages
    MCPTool --> ToolResult : returns
    MCPTool --> ClientSession : calls
```

**Sources:** [mini_agent/tools/mcp_loader.py:122-282](), [mini_agent/tools/mcp_loader.py:60-120]()

## Configuration Validation

The loader validates server configurations [mini_agent/tools/mcp_loader.py:385-395]() before attempting to connect:

### STDIO Validation
- Requires: `command` field present
- Skipped if: `command` is missing
- Error message: "No command specified for STDIO server: {name}"

### URL-Based Validation
- Requires: `url` field present
- Skipped if: `url` is missing
- Error message: "No url specified for {type} server: {name}"

### Validation Flow

```mermaid
flowchart TD
    Parse["Parse mcp.json"] --> Iterate["For each server"]
    Iterate --> GetType["_determine_connection_type()"]
    GetType --> CheckType{Connection type?}
    
    CheckType -->|stdio| ValidateSTDIO{command present?}
    CheckType -->|sse/http/streamable_http| ValidateURL{url present?}
    
    ValidateSTDIO -->|No| LogError1["Log: No command specified"]
    ValidateSTDIO -->|Yes| CreateConn["Create MCPServerConnection"]
    
    ValidateURL -->|No| LogError2["Log: No url specified"]
    ValidateURL -->|Yes| CreateConn
    
    LogError1 --> Skip["Skip server"]
    LogError2 --> Skip
    CreateConn --> Connect["Attempt connection"]
    
    Connect --> CheckSuccess{Connected?}
    CheckSuccess -->|Yes| AddTools["Add tools to list"]
    CheckSuccess -->|No| Skip
    
    AddTools --> CheckMore{More servers?}
    Skip --> CheckMore
    CheckMore -->|Yes| Iterate
    CheckMore -->|No| Return["Return tool list"]
```

**Sources:** [mini_agent/tools/mcp_loader.py:385-395]()

## Complete Configuration Examples

### Example 1: STDIO Server with NPM Package

```json
{
  "mcpServers": {
    "memory": {
      "description": "Knowledge graph memory system",
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"],
      "disabled": false
    }
  }
}
```

This configuration launches the `@modelcontextprotocol/server-memory` package using npx, which automatically installs it if needed.

**Sources:** [mini_agent/config/mcp-example.json:19-27]()

### Example 2: Git Repository with Environment Variables

```json
{
  "mcpServers": {
    "minimax_search": {
      "description": "Web search and browsing capabilities",
      "type": "stdio",
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/MiniMax-AI/minimax_search",
        "minimax-search"
      ],
      "env": {
        "JINA_API_KEY": "your-jina-key-here",
        "SERPER_API_KEY": "your-serper-key-here",
        "MINIMAX_API_KEY": "your-minimax-key-here"
      },
      "disabled": false
    }
  }
}
```

This configuration installs and runs the MiniMax Search MCP server directly from GitHub using uvx, with required API keys provided via environment variables.

**Sources:** [mini_agent/config/mcp-example.json:3-18]()

### Example 3: Remote Server with Custom Timeouts

```json
{
  "mcpServers": {
    "remote_api": {
      "description": "Remote MCP API endpoint",
      "url": "https://api.example.com/mcp",
      "type": "streamable_http",
      "headers": {
        "Authorization": "Bearer secret-token",
        "X-API-Version": "v1"
      },
      "connect_timeout": 15.0,
      "execute_timeout": 180.0,
      "sse_read_timeout": 300.0
    }
  }
}
```

This configuration connects to a remote MCP server with authentication headers and extended timeouts for slower operations.

**Sources:** [mini_agent/tools/mcp_loader.py:397-409]()

### Example 4: Mixed Configuration

```json
{
  "mcpServers": {
    "memory": {
      "description": "Local memory server",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"]
    },
    "search": {
      "description": "Remote search service",
      "url": "https://search.example.com/mcp",
      "type": "sse",
      "headers": {
        "X-API-Key": "key123"
      },
      "sse_read_timeout": 180.0
    },
    "legacy": {
      "description": "Disabled legacy server",
      "command": "node",
      "args": ["legacy-server.js"],
      "disabled": true
    }
  }
}
```

This configuration demonstrates multiple server types: a local STDIO server, a remote SSE server with custom timeout, and a disabled server that will be skipped during loading.

**Sources:** [tests/test_mcp.py:312-330]()

## Global Connection Management

The module maintains a global registry of active connections [mini_agent/tools/mcp_loader.py:284-285]():

```python
_mcp_connections: list[MCPServerConnection] = []
```

### Connection Lifecycle

1. **Loading**: `load_mcp_tools_async()` creates connections and adds them to `_mcp_connections`
2. **Active**: Connections remain open for the agent's lifetime
3. **Cleanup**: `cleanup_mcp_connections()` [mini_agent/tools/mcp_loader.py:428-433]() closes all connections

```python
async def cleanup_mcp_connections():
    """Clean up all MCP connections."""
    global _mcp_connections
    for connection in _mcp_connections:
        await connection.disconnect()
    _mcp_connections.clear()
```

Cleanup should be called when the agent terminates to properly close subprocess connections and release resources.

**Sources:** [mini_agent/tools/mcp_loader.py:284-285](), [mini_agent/tools/mcp_loader.py:428-433]()

## Error Handling

The MCP loader implements graceful error handling to prevent single server failures from blocking agent startup:

### Connection Errors
- Timeout during connection → Server skipped, warning logged [mini_agent/tools/mcp_loader.py:217-222]()
- Invalid configuration → Server skipped, error logged [mini_agent/tools/mcp_loader.py:224-232]()
- Other exceptions → Server skipped, traceback printed

### Tool Execution Errors
- Timeout during execution → ToolResult with `success=False` and timeout message [mini_agent/tools/mcp_loader.py:112-117]()
- Remote tool error → ToolResult with error details [mini_agent/tools/mcp_loader.py:118-119]()

All errors are non-fatal; the loader continues processing remaining servers.

**Sources:** [mini_agent/tools/mcp_loader.py:171-232](), [mini_agent/tools/mcp_loader.py:89-119]()

## Setup Scripts

The `setup-config.sh` and `setup-config.ps1` scripts [scripts/setup-config.sh:52-55](), [scripts/setup-config.ps1:67-76]() download `mcp-example.json` to `~/.mini-agent/config/mcp.json` during initial setup. Users should customize this file by:

1. Enabling desired servers (remove `"disabled": true`)
2. Adding API keys to `env` fields
3. Adding custom MCP servers

The fallback mechanism allows the agent to run even if users haven't created their custom `mcp.json`, using the example configuration as a safe default.

**Sources:** [scripts/setup-config.sh:52-55](), [scripts/setup-config.ps1:67-76](), [mini_agent/tools/mcp_loader.py:299-328]()

---

# Page: System Prompt Customization

# System Prompt Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/cli.py](mini_agent/cli.py)
- [mini_agent/config/system_prompt.md](mini_agent/config/system_prompt.md)
- [mini_agent/retry.py](mini_agent/retry.py)

</details>



This document explains how to customize the `system_prompt.md` file to define agent behavior, capabilities, and working guidelines. The system prompt is the foundational instruction set that shapes how the agent interprets tasks, selects tools, and communicates with users. It specifically covers the dynamic injection of metadata and workspace context.

## Overview

The system prompt is a markdown file that serves as the agent's core instruction set. It is loaded at agent initialization and prepended to every conversation, establishing the agent's identity and cognitive framework. 

**Key Characteristics:**
- **Format**: Markdown file (`.md`) [mini_agent/config/system_prompt.md:1-76]()
- **Placeholders**: Supports `{SKILLS_METADATA}` for dynamic skill injection [mini_agent/config/system_prompt.md:30-30]()
- **Context Awareness**: Integrates workspace path information into the instructions [mini_agent/config/system_prompt.md:74-76]()
- **Loading**: Read once at agent initialization and stored as the first `system` role message [mini_agent/agent.py:110-115]().

## System Prompt Loading and Injection Flow

The agent doesn't just send the raw file; it processes it to inject real-time metadata about available skills and the current environment.

```mermaid
sequenceDiagram
    participant C as "Config (config.py)"
    participant FS as "File System (system_prompt.md)"
    participant SL as "SkillLoader (skill_tool.py)"
    participant A as "Agent (agent.py)"
    
    C->>FS: Read raw markdown content
    FS-->>C: Raw String with {SKILLS_METADATA}
    C->>SL: get_skills_metadata()
    SL-->>C: Formatted list of Skill names/descriptions
    C->>C: Replace {SKILLS_METADATA} with actual content
    C-->>A: Processed System Prompt
    A->>A: Append "Workspace Context" footer
    A->>A: Initialize messages list with system role
```

**Sources:** [mini_agent/config/system_prompt.md:30-30](), [mini_agent/agent.py:110-125](), [mini_agent/tools/skill_tool.py:50-70]()

## Dynamic Placeholder Injection

### 1. {SKILLS_METADATA} Placeholder
The `system_prompt.md` file contains a specific placeholder: `{SKILLS_METADATA}` [mini_agent/config/system_prompt.md:30-30](). This is used to implement the **Progressive Disclosure** pattern for Claude Skills.

- **Purpose**: Instead of loading every full skill instruction (which would exhaust the context window), the agent only sees a high-level summary initially [mini_agent/config/system_prompt.md:13-16]().
- **Implementation**: The `Agent` or configuration loader fetches the metadata from the `Skill` objects and performs a string replacement before the first LLM call.
- **Impact**: Allows the agent to "know" what skills exist (e.g., `pdf`, `canvas-design`) without needing the full 1000+ line instruction set for each until it calls `get_skill()` [mini_agent/config/system_prompt.md:18-21]().

### 2. Workspace Path Injection
The system prompt explicitly mentions the workspace context [mini_agent/config/system_prompt.md:74-76](). During initialization, the `Agent` class appends the absolute path of the current workspace to the system prompt to ensure the LLM understands where file operations are occurring.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PromptFile["system_prompt.md"]
        Placeholder["{SKILLS_METADATA}"]
    end

    subgraph "Code Entity Space"
        AgentClass["Agent class (agent.py)"]
        SkillTools["create_skill_tools() (skill_tool.py)"]
        ConfigLoad["Config loader"]
    end

    PromptFile --> AgentClass
    Placeholder -.-> SkillTools
    SkillTools --> AgentClass
    AgentClass -->|"messages[0].content"| FinalPrompt["Final System Message"]
```

**Sources:** [mini_agent/agent.py:110-125](), [mini_agent/tools/skill_tool.py:39-45](), [mini_agent/config/system_prompt.md:30-30]()

## Core Sections of system_prompt.md

The default system prompt provided in the codebase is organized into several functional blocks:

| Section | Key Instructions | Code/Tool Reference |
| :--- | :--- | :--- |
| **Basic Tools** | Defines Read, Write, Edit, and Bash capabilities | `ReadTool`, `WriteTool`, `BashTool` |
| **Specialized Skills** | Explains the 3-level Progressive Disclosure model | `get_skill` tool |
| **Python Env** | **CRITICAL**: Mandates the use of `uv` for all Python tasks | `uv venv`, `uv pip install` |
| **Workspace** | All operations are relative to the current context | `Agent.workspace` |

**Sources:** [mini_agent/config/system_prompt.md:5-9](), [mini_agent/config/system_prompt.md:13-21](), [mini_agent/config/system_prompt.md:53-58]()

## Customization Guidelines

### Modifying Behavior
To change how the agent operates (e.g., making it more cautious with `BashTool`), modify the **Working Guidelines** section:

```markdown
### Bash Commands
- ALWAYS check `ls -R` before running destructive commands.
- Do not use `rm -rf` on root directories.
```
[mini_agent/config/system_prompt.md:47-51]()

### Customizing Python Tooling
The prompt currently enforces `uv` [mini_agent/config/system_prompt.md:54-58](). If your environment uses `conda` or standard `pip`, you must update the **Python Environment Management** section to prevent the agent from attempting to install `uv`.

### Adding Domain Specificity
You can add a new section for project-specific rules:
```markdown
## Project Coding Standards
- Use functional programming patterns.
- All new files must include a license header.
```

## Implementation Detail: System Message Creation

In the `Agent.__init__` method, the system prompt is finalized. The following logic is applied:
1. The raw text is loaded.
2. Skill metadata is injected into `{SKILLS_METADATA}`.
3. The workspace path is appended.
4. A `Message` object with `role="system"` is created.

```python
# Conceptual logic in mini_agent/agent.py
system_message = Message(
    role="system",
    content=processed_prompt_text + f"\n\nWorkspace: {self.workspace}"
)
self.messages.append(system_message)
```

**Sources:** [mini_agent/agent.py:110-120](), [mini_agent/schema.py:114-125]() (Message schema)

## Best Practices for Customization

1. **Keep the uv instructions**: The agent is optimized to use `uv` for speed and reliability. Removing this might cause the agent to struggle with dependency resolution [mini_agent/config/system_prompt.md:54-58]().
2. **Preserve Skill metadata**: If you use Claude Skills, do not remove the `{SKILLS_METADATA}` tag, or the agent will not know which specialized skills are available to load [mini_agent/config/system_prompt.md:30-30]().
3. **Conciseness**: While the system prompt is powerful, every line consumes tokens in every single turn of the conversation. Focus on high-leverage behavioral rules.

**Sources:** [mini_agent/config/system_prompt.md:1-76](), [mini_agent/agent.py:110-125]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DEVELOPMENT_GUIDE.md](docs/DEVELOPMENT_GUIDE.md)
- [docs/DEVELOPMENT_GUIDE_CN.md](docs/DEVELOPMENT_GUIDE_CN.md)
- [docs/PRODUCTION_GUIDE.md](docs/PRODUCTION_GUIDE.md)
- [docs/PRODUCTION_GUIDE_CN.md](docs/PRODUCTION_GUIDE_CN.md)

</details>



This page provides an overview of deploying Mini Agent in different environments. It covers installation methods, deployment modes, and configuration management strategies.

For detailed production deployment practices including containerization and security, see [Production Deployment](#8.1). For setting up a development environment, see [Development Setup](#8.2). For Docker and Kubernetes configurations, see [Docker and Kubernetes](#8.3).

## Installation Methods

Mini Agent supports two primary installation approaches, each suited to different use cases.

### Quick Start Installation

The quick start method uses `uv tool` to install Mini Agent as a system-wide command-line tool. This is the recommended approach for end users who want to use the agent without modifying the codebase.

```bash
# Install Mini Agent globally
uv tool install mini-agent

# Run setup to configure API keys and download configuration files
setup-config

# Start the agent
mini-agent
```

The `setup-config` script (available as `scripts/setup-config.sh` or `scripts/setup-config.ps1`) automatically handles configuration templates and environment setup.

**Configuration Location**: `~/.mini-agent/config/`

Sources: [docs/PRODUCTION_GUIDE.md:121-123](), [docs/DEVELOPMENT_GUIDE.md:42-44]()

### Development Installation

The development method clones the repository and installs dependencies using `uv sync`. This approach is required for contributing to the codebase or developing custom tools.

```bash
# Clone the repository
git clone https://github.com/MiniMax-AI/mini-agent.git
cd mini-agent

# Initialize Claude Skills submodule (Crucial for full functionality)
git submodule update --init --recursive

# Install dependencies in editable mode
uv sync

# Run the agent via uv
uv run mini-agent
```

**Configuration Location**: `./mini_agent/config/` (development directory takes priority)

Sources: [docs/DEVELOPMENT_GUIDE.md:38-50](), [docs/DEVELOPMENT_GUIDE.md:19-20](), [docs/DEVELOPMENT_GUIDE_CN.md:271-276]()

## Configuration File Hierarchy

### Configuration Loading Flow

The diagram below illustrates how the system resolves configuration across different environments.

```mermaid
graph TD
    subgraph "Configuration Priority"
        Dev["./mini_agent/config/<br/>(Development Directory)"]
        User["~/.mini-agent/config/<br/>(User Home Directory)"]
        Pkg["site-packages/mini_agent/config/<br/>(Package Installation)"]
    end

    subgraph "Core Logic"
        ConfigLoader["Config Loader<br/>config.py"]
    end

    subgraph "Configuration Entities"
        ConfigYAML["config.yaml<br/>(LLM & Agent Settings)"]
        McpJSON["mcp.json<br/>(MCP Server Definitions)"]
        SysPrompt["system_prompt.md<br/>(Agent Behavior)"]
    end

    Dev -->|"1st Priority"| ConfigLoader
    User -->|"2nd Priority"| ConfigLoader
    Pkg -->|"3rd Priority"| ConfigLoader

    ConfigLoader --> ConfigYAML
    ConfigLoader --> McpJSON
    ConfigLoader --> SysPrompt
```

Sources: [docs/DEVELOPMENT_GUIDE.md:43-44](), [docs/PRODUCTION_GUIDE.md:158-161]()

## Deployment Modes

Mini Agent can run in three distinct modes, each serving different use cases.

### Interactive CLI Mode
Launched by running `mini-agent` without arguments. It uses `prompt_toolkit` to provide a REPL-style interface.
*   **Entry Point**: `mini_agent/cli.py`
*   **Features**: Supports commands like `/stats`, `/history`, and `/clear`.

Sources: [docs/DEVELOPMENT_GUIDE.md:54-65](), [mini_agent/cli.py:1-10]()

### Single-shot CLI Mode
Executes a single task provided as a command-line argument and exits.
*   **Command**: `mini-agent "Create a hello world python script"`
*   **Use Case**: Automation and CI/CD pipelines.

### ACP Server Mode
Runs a server implementing the Agent Communication Protocol (ACP), allowing the agent to be controlled by external editors like Zed or VS Code.
*   **Entry Point**: `mini_agent/acp_server.py`
*   **Command**: `mini-agent-acp`

Sources: [docs/DEVELOPMENT_GUIDE.md:42-43]()

## Deployment Architecture Overview

This diagram bridges the high-level deployment concepts to the specific code entities involved in the agent's operation.

```mermaid
graph TB
    subgraph "Deployment Environment"
        EnvVars["Environment Variables<br/>(MINIMAX_API_KEY)"]
        FileSystem["File System<br/>(workspace/ directory)"]
    end

    subgraph "Process Space"
        CLI["CLI Entrypoint<br/>cli.py"]
        ACPServer["ACP Server<br/>acp_server.py"]
        AgentLoop["Agent Loop<br/>agent.py:Agent"]
    end

    subgraph "External Integrations"
        LLM["LLM Provider<br/>llm.py:LLMClient"]
        MCP["MCP Servers<br/>mcp.json"]
        Skills["Claude Skills<br/>skills/ submodule"]
    end

    CLI --> AgentLoop
    ACPServer --> AgentLoop
    EnvVars -.-> AgentLoop
    AgentLoop <--> FileSystem
    
    AgentLoop --> LLM
    AgentLoop --> MCP
    AgentLoop --> Skills
```

Sources: [docs/DEVELOPMENT_GUIDE.md:38-50](), [docs/PRODUCTION_GUIDE.md:105-109]()

## Environment Requirements

### System Dependencies
| Dependency | Version | Purpose |
| :--- | :--- | :--- |
| Python | 3.11+ | Core runtime [docs/PRODUCTION_GUIDE.md:113]() |
| uv | Latest | Dependency management [docs/PRODUCTION_GUIDE.md:121-122]() |
| Git | Latest | Submodule management for Skills [docs/PRODUCTION_GUIDE.md:117]() |

### Production Resource Recommendations
For production stability, specific resource limits should be enforced to prevent the Agent from affecting the host system.

| Resource | Limit (Recommended) | Purpose |
| :--- | :--- | :--- |
| CPU | 2.0 Cores | Tool execution and processing [docs/PRODUCTION_GUIDE.md:75]() |
| Memory | 2 GB | Context and runtime overhead [docs/PRODUCTION_GUIDE.md:76]() |
| Disk (tmpfs) | 1 GB | Temporary file isolation [docs/PRODUCTION_GUIDE.md:95]() |
| Disk (Volume) | 5 GB | Persistent data and logs [docs/PRODUCTION_GUIDE.md:101]() |

Sources: [docs/PRODUCTION_GUIDE.md:62-103]()

## Security and Permissions

### Principle of Least Privilege
**Never run the Agent as the root user.** In production, the agent should run under a dedicated `agent` user with restricted access.

```dockerfile
# Create non-privileged user
RUN groupadd -r agent && useradd -r -g agent agent
USER agent
```

### Filesystem Isolation
The Agent's access should be strictly limited to its `workspace/` directory and specific configuration paths.
*   **Workspace**: `chmod 750 /app/workspace` [docs/PRODUCTION_GUIDE.md:156]()
*   **Config**: `chmod 600 /etc/agent/*.yaml` [docs/PRODUCTION_GUIDE.md:160]()

Sources: [docs/PRODUCTION_GUIDE.md:107-111](), [docs/PRODUCTION_GUIDE.md:148-161]()

## Next Steps

*   **Production Deployment**: For detailed K8s and Docker configurations, see [Production Deployment](#8.1).
*   **Development**: To extend the agent or add tools, see [Development Setup](#8.2).
*   **Containerization**: For pre-built Dockerfile strategies, see [Docker and Kubernetes](#8.3).

---

# Page: Production Deployment

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PRODUCTION_GUIDE.md](docs/PRODUCTION_GUIDE.md)
- [docs/PRODUCTION_GUIDE_CN.md](docs/PRODUCTION_GUIDE_CN.md)

</details>



This document provides best practices and guidelines for deploying Mini Agent in production environments. It covers security hardening, resource management, configuration strategies, and deployment patterns for running Mini Agent reliably at scale.

For basic installation and setup instructions, see [Installation](#2.1) and [Configuration](#2.2). For containerized deployment specifics with Docker and Kubernetes manifests, see [Docker and Kubernetes](#8.3). For development environment setup, see [Development Setup](#8.2).

**Note:** Mini Agent is designed as a teaching-level demonstration of agent concepts [docs/PRODUCTION_GUIDE.md:13-15](). Production deployment requires additional considerations beyond the base implementation, including advanced context management, model fallback mechanisms, and hallucination detection systems [docs/PRODUCTION_GUIDE.md:27-48]().

---

## Security Architecture

Production deployments must implement multiple layers of security to prevent unauthorized access, resource abuse, and system compromise.

**Security Logic and Data Flow**
```mermaid
graph TB
    subgraph "Security_Layers"
        User["User Access"]
        Container["Container Isolation"]
        FileSystem["File System Permissions"]
        ProcessUser["Non-Root Process User"]
        Workspace["Restricted Workspace"]
    end
    
    subgraph "Configuration_Security"
        APIKeys["API Keys in Environment"]
        ConfigFiles["Config File Permissions<br/>chmod 600"]
        SecretsMount["Secrets Volume Mount"]
    end
    
    subgraph "Resource_Limits"
        CPULimit["CPU Limit<br/>deploy.resources.limits.cpus"]
        MemLimit["Memory Limit<br/>deploy.resources.limits.memory"]
        DiskLimit["Disk Quota<br/>tmpfs.size, volume.size"]
    end
    
    User --> Container
    Container --> ProcessUser
    ProcessUser --> FileSystem
    FileSystem --> Workspace
    
    Container --> APIKeys
    Container --> ConfigFiles
    Container --> SecretsMount
    
    Container --> CPULimit
    Container --> MemLimit
    Container --> DiskLimit
    
    APIKeys -.->|Loaded_by| ConfigClass["Config.load()<br/>mini_agent/config.py"]
    Workspace -.->|Set_in| ConfigYAML["config.yaml<br/>workspace_dir"]
```
Sources: [docs/PRODUCTION_GUIDE.md:49-161](), [docs/PRODUCTION_GUIDE_CN.md:49-161]()

### Non-Root User Execution

**Never run Mini Agent as the root user.** This poses serious security risks [docs/PRODUCTION_GUIDE.md:107-109](). The agent executes arbitrary bash commands through `BashTool` and has file system access through `ReadTool`, `WriteTool`, and `EditTool`.

**Dockerfile Best Practice:**
The following pattern ensures the application runs under a dedicated `agent` user [docs/PRODUCTION_GUIDE.md:125-146]().

```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y git curl && \
    rm -rf /var/lib/apt/lists/*

# Install uv package manager
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

# Create non-privileged user and group
RUN groupadd -r agent && useradd -r -g agent agent

WORKDIR /app

# Copy application code with correct ownership
COPY --chown=agent:agent . /app

# Switch to non-privileged user BEFORE installing dependencies
USER agent

# Install dependencies and run as non-root
RUN uv sync

CMD ["uv", "run", "mini-agent"]
```
Sources: [docs/PRODUCTION_GUIDE.md:111-146](), [docs/PRODUCTION_GUIDE_CN.md:111-146]()

### File System Isolation

Restrict the agent to only access necessary directories [docs/PRODUCTION_GUIDE.md:148-150]().

**Recommended Permissions:**

| Directory/File | Owner | Permissions | Purpose |
|-----------|-------|-------------|---------|
| `/app/workspace` | `agent:agent` | `750` | Agent working directory [docs/PRODUCTION_GUIDE.md:154-156]() |
| `/etc/agent` | `agent:agent` | `700` | Config directory [docs/PRODUCTION_GUIDE.md:159]() |
| `/etc/agent/*.yaml` | `agent:agent` | `600` | Config files [docs/PRODUCTION_GUIDE.md:160]() |

Sources: [docs/PRODUCTION_GUIDE.md:152-161](), [docs/PRODUCTION_GUIDE_CN.md:152-161]()

---

## Resource Management

Production deployments must enforce strict resource limits to prevent a single agent instance from consuming excessive CPU, memory, or disk space [docs/PRODUCTION_GUIDE.md:62-64]().

**Resource Constraint Mapping**
```mermaid
graph LR
    subgraph "Code_Entities"
        AgentCore["Agent Class<br/>mini_agent/agent.py"]
        BashTool["BashTool Class<br/>mini_agent/tools/bash_tool.py"]
        FileTools["Read/Write/Edit Tools<br/>mini_agent/tools/file_tools.py"]
    end
    
    subgraph "Resource_Limits"
        CPULimit["CPU Limit<br/>limits.cpus: 2.0"]
        MemLimit["Memory Limit<br/>limits.memory: 2G"]
        DiskLimit["Disk Limits<br/>tmpfs: 1G<br/>volume: 5G"]
        StepsLimit["Execution Steps<br/>max_steps: 100"]
    end
    
    AgentCore --> CPULimit
    AgentCore --> MemLimit
    AgentCore --> StepsLimit
    
    BashTool --> CPULimit
    FileTools --> DiskLimit
```
Sources: [docs/PRODUCTION_GUIDE.md:60-102](), [docs/PRODUCTION_GUIDE_CN.md:60-102]()

### CPU and Memory Limits

Container orchestrators enforce limits to prevent resource starvation.

**Docker Compose Configuration Example:**
```yaml
services:
  agent:
    image: agent-demo:latest
    deploy:
      resources:
        limits:
          cpus: '2.0'      # Maximum 2 CPU cores
          memory: 2G       # Maximum 2GB memory
        reservations:
          cpus: '0.5'      # Guarantee at least 0.5 cores
          memory: 512M     # Guarantee at least 512MB
```
Sources: [docs/PRODUCTION_GUIDE.md:66-80](), [docs/PRODUCTION_GUIDE_CN.md:66-80]()

### Disk Space Limits

Agents may generate large amounts of temporary files and logs [docs/PRODUCTION_GUIDE.md:82-84](). Use `tmpfs` for temporary data and volume size limits for persistent data.

**Docker Volume Configuration:**
```yaml
services:
  agent:
    volumes:
      - type: tmpfs
        target: /tmp
        tmpfs:
          size: 1G         # Maximum 1GB for temporary files
      - type: volume
        source: agent-data
        target: /app/data
        volume:
          driver_opts:
            size: 5G       # Maximum 5GB for data volume
```
Sources: [docs/PRODUCTION_GUIDE.md:86-102](), [docs/PRODUCTION_GUIDE_CN.md:86-102]()

---

## Reliability and Model Management

### Model Fallback Mechanism
The current demo uses a single fixed model (MiniMax-M2.5) [docs/PRODUCTION_GUIDE.md:37](). In production, it is recommended to:
1. **Establish a Model Pool**: Configure multiple model accounts to improve availability [docs/PRODUCTION_GUIDE.md:39]().
2. **Implement High Availability**: Add automatic health checks, failure node removal, and circuit breaker strategies [docs/PRODUCTION_GUIDE.md:40]().

### Context Management Upgrades
The demo uses `SessionNoteTool` for simple file-based persistence and basic summarization [docs/PRODUCTION_GUIDE.md:21]().
* **Distributed Persistence**: Introduce distributed file systems for unified management [docs/PRODUCTION_GUIDE.md:31]().
* **Compression Strategies**: Implement more robust strategies like keeping recent N messages or using recall systems [docs/PRODUCTION_GUIDE.md:33]().

### Hallucination Detection
Production agents should not blindly trust LLM output [docs/PRODUCTION_GUIDE.md:44]().
* **Input Validation**: Perform security checks on tool call parameters to prevent high-risk actions [docs/PRODUCTION_GUIDE.md:46]().
* **Self-Reflection**: Use the LLM to reflect on tool results to check for reasonableness [docs/PRODUCTION_GUIDE.md:47]().

Sources: [docs/PRODUCTION_GUIDE.md:29-48](), [docs/PRODUCTION_GUIDE_CN.md:29-48]()

---

## Production Readiness Checklist

| Category | Item | Requirement |
| :--- | :--- | :--- |
| **Security** | User Identity | Run as non-privileged `agent` user [docs/PRODUCTION_GUIDE.md:109]() |
| **Security** | File Access | Workspace directory restricted to `750` permissions [docs/PRODUCTION_GUIDE.md:156]() |
| **Resource** | CPU/RAM | Explicit `limits` and `reservations` in orchestrator [docs/PRODUCTION_GUIDE.md:73-79]() |
| **Resource** | Storage | `tmpfs` for `/tmp` and size-limited volumes for data [docs/PRODUCTION_GUIDE.md:92-101]() |
| **Reliability** | Fallback | Model pool with circuit breaker (Recommended) [docs/PRODUCTION_GUIDE.md:39-40]() |
| **Reliability** | Validation | Input security checks and result reflection (Recommended) [docs/PRODUCTION_GUIDE.md:46-47]() |

Sources: [docs/PRODUCTION_GUIDE.md:1-161](), [docs/PRODUCTION_GUIDE_CN.md:1-161]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/DEVELOPMENT_GUIDE.md](docs/DEVELOPMENT_GUIDE.md)
- [docs/DEVELOPMENT_GUIDE_CN.md](docs/DEVELOPMENT_GUIDE_CN.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides guidance for setting up a local development environment to contribute to or extend Mini Agent. This covers repository cloning, dependency installation, git submodule initialization, and editable installation for active development.

For standard end-user installation, see [Installation](). For production deployment strategies, see [Production Deployment](). For extending the agent with custom tools or skills, see [Creating Custom Tools]() and [Extending the Agent]().

---

## Prerequisites

Before setting up the development environment, ensure you have the following installed:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | ≥3.10 | Core runtime requirement |
| Git | Any recent | Repository cloning and submodule management |
| uv | Latest | Fast Python package installer and dependency manager |
| Node.js | ≥18 (optional) | Required for MCP tools (if developing/testing MCP integration) |

The project uses `uv` for dependency management instead of pip or poetry. Install uv:

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or via pipx
pipx install uv
```

Sources: [pyproject.toml:6](), [docs/DEVELOPMENT_GUIDE.md:363-373]()

---

## Repository Setup

### Cloning the Repository

Clone the Mini Agent repository with HTTPS or SSH:

```bash
# HTTPS
git clone https://github.com/minimax-ai/mini-agent.git
cd mini-agent

# SSH (if you have GitHub SSH keys configured)
git clone git@github.com:minimax-ai/mini-agent.git
cd mini-agent
```

### Initializing Git Submodules

The project includes Claude Skills as a git submodule located at `mini_agent/skills/`. This submodule must be initialized to access the 20+ professional skills (document processing, design creation, testing automation, etc.):

```bash
# Initialize and fetch submodule content
git submodule update --init --recursive
```

This command performs two operations:
1. Initializes the submodule configuration in `.gitmodules`
2. Recursively clones the skills repository into `mini_agent/skills/`

If you forget this step, the agent will start without the skills but will lack advanced capabilities like PDF/DOCX creation, Playwright automation, and other professional features.

Sources: [docs/DEVELOPMENT_GUIDE.md:19-20](), [docs/DEVELOPMENT_GUIDE_CN.md:271-276](), [pyproject.toml:48-51]()

---

## Dependency Management

### Using uv for Package Management

Mini Agent uses `uv` for fast, reliable dependency management. The `uv.lock` file contains exact dependency versions for reproducible environments.

**Diagram: uv Dependency Management Flow**
```mermaid
graph LR
    subgraph "Dependency_Sources"
        PyProject["pyproject.toml<br/>Project Definition"]
        UvLock["uv.lock<br/>Locked Dependencies"]
    end
    
    subgraph "uv_Operations"
        UvSync["uv sync<br/>Install Dependencies"]
        UvAdd["uv add<br/>Add New Package"]
        UvRun["uv run<br/>Run with Virtual Env"]
    end
    
    subgraph "Environment"
        VirtualEnv[".venv/<br/>Virtual Environment"]
        InstalledPkgs["Installed Packages<br/>pydantic, httpx, mcp, etc."]
    end
    
    PyProject --> UvSync
    UvLock --> UvSync
    UvSync --> VirtualEnv
    VirtualEnv --> InstalledPkgs
    
    UvAdd --> PyProject
    UvRun --> VirtualEnv
```

Sources: [pyproject.toml:1-71](), [uv.lock:1-10]()

### Installing Dependencies

Install all production dependencies:

```bash
# Sync dependencies from uv.lock
uv sync
```

This creates a virtual environment in `.venv/` and installs:
- Core dependencies: `pydantic`, `pyyaml`, `httpx`, `tiktoken` [pyproject.toml:12-18]()
- LLM clients: `anthropic`, `openai` [pyproject.toml:22-23]()
- MCP support: `mcp`, `agent-client-protocol` [pyproject.toml:15,24]()
- CLI tools: `prompt-toolkit` [pyproject.toml:19]()

### Development Dependencies

Install development tools (testing, linting, coverage):

```bash
# Sync with dev dependencies
uv sync --group dev
```

This additionally installs:
- `pytest` and `pytest-asyncio` for testing [pyproject.toml:32-34]()
- `pytest-cov` for code coverage [pyproject.toml:68]()
- `pytest-xdist` for parallel test execution [pyproject.toml:69]()

Sources: [pyproject.toml:11-25,65-70](), [docs/DEVELOPMENT_GUIDE.md:363-373]()

---

## Development Installation

### Editable Install

For active development, install the package in editable mode so code changes take effect immediately without reinstalling:

```bash
# Install in editable mode with development dependencies
uv pip install -e ".[dev]"

# Or using uv sync (recommended)
uv sync --group dev
```

This makes `mini-agent` and `mini-agent-acp` commands available in your PATH, pointing to your local source code.

### Verifying Installation

Verify the installation by checking command availability:

```bash
# Check CLI entrypoint
mini-agent --version

# Check ACP server entrypoint
mini-agent-acp --help

# Run tests
uv run pytest
```

The two main entry points are defined in `pyproject.toml`:

```toml
[project.scripts]
mini-agent = "mini_agent.cli:main"
mini-agent-acp = "mini_agent.acp.server:main"
```

Sources: [pyproject.toml:27-29](), [pyproject.toml:31-35]()

---

## Configuration for Development

### Configuration Priority and Locations

Mini Agent uses a priority-based configuration system that searches multiple locations:

**Diagram: Configuration Loading Priority System**
```mermaid
graph TD
    Start["Agent Initialization"]
    
    subgraph "Configuration_Search_Priority"
        Check1["1. Check ./mini_agent/config/<br/>(Development Directory)"]
        Check2["2. Check ~/.mini-agent/config/<br/>(User Home Directory)"]
        Check3["3. Check package/config/<br/>(Installed Package)"]
    end
    
    subgraph "Configuration_Files"
        ConfigYaml["config.yaml<br/>API keys, model settings"]
        McpJson["mcp.json<br/>MCP server definitions"]
        SystemPrompt["system_prompt.md<br/>Agent behavior"]
    end
    
    LoadConfig["Load Configuration"]
    AgentRun["Agent Runtime"]
    
    Start --> Check1
    Check1 -->|Found| LoadConfig
    Check1 -->|Not Found| Check2
    Check2 -->|Found| LoadConfig
    Check2 -->|Not Found| Check3
    Check3 --> LoadConfig
    
    LoadConfig --> ConfigYaml
    LoadConfig --> McpJson
    LoadConfig --> SystemPrompt
    
    ConfigYaml --> AgentRun
    McpJson --> AgentRun
    SystemPrompt --> AgentRun
```

### Development Configuration Setup

When developing, keep configuration in the repository's `mini_agent/config/` directory so it takes highest priority. 

**Do not commit** `config.yaml` or customized `mcp.json` with real API keys. These files are listed in `.gitignore` [ .gitignore:45-46](). Only the `-example` versions are tracked in the repository.

Sources: [.gitignore:45-46](), [docs/DEVELOPMENT_GUIDE.md:203-226]()

---

## Workspace Structure

Understanding the development directory structure:

```
mini-agent/
├── mini_agent/              # Core source code
│   ├── agent.py             # Main Agent class and execution loop
│   ├── cli.py               # CLI entrypoint (mini-agent command)
│   ├── config.py            # Configuration loading system
│   ├── llm.py               # LLM client abstraction layer
│   ├── acp/                 # Agent Communication Protocol server
│   │   └── server.py        # ACP entrypoint (mini-agent-acp command)
│   ├── skills/              # Git submodule (Claude Skills)
│   └── tools/               # Tool implementations
│       ├── base.py          # Tool base class
│       ├── bash.py          # Shell command execution
│       ├── file.py          # File operations (Read, Write, Edit)
│       ├── mcp.py           # MCP tool loader
│       ├── session_note.py  # Persistent session notes
│       └── skill.py         # Claude Skills loader
├── tests/                   # Test suite
├── workspace/               # Default agent workspace directory
├── pyproject.toml           # Project configuration
├── uv.lock                  # Locked dependencies
└── README.md
```

Sources: [docs/DEVELOPMENT_GUIDE.md:38-50](), [pyproject.toml:42-51](), [pyproject.toml:53-56]()

---

## Core Development Files Reference

Key files and their purposes for development:

| File | Purpose | Key Classes/Functions |
|------|---------|----------------------|
| `mini_agent/agent.py` | Core agent execution loop | `Agent`, `Agent.run()` [docs/DEVELOPMENT_GUIDE.md:41]() |
| `mini_agent/cli.py` | Command-line interface | `main()`, interactive loop [docs/DEVELOPMENT_GUIDE.md:43]() |
| `mini_agent/llm.py` | LLM client abstraction | `LLMClient` [docs/DEVELOPMENT_GUIDE.md:42]() |
| `mini_agent/config.py` | Configuration loading | `Config` [docs/DEVELOPMENT_GUIDE.md:44]() |
| `mini_agent/tools/base.py` | Tool interface | `Tool`, `ToolResult` [docs/DEVELOPMENT_GUIDE.md:126-127]() |

**Diagram: Core Development File Relationships**
```mermaid
graph TB
    subgraph "Entry_Points"
        CLI["mini_agent/cli.py<br/>main()"]
        ACP["mini_agent/acp/server.py<br/>main()"]
    end
    
    subgraph "Core_Logic"
        Agent["mini_agent/agent.py<br/>Agent.run()"]
        Config["mini_agent/config.py<br/>Config"]
    end
    
    subgraph "LLM_Layer"
        LLM["mini_agent/llm.py<br/>LLMClient"]
    end
    
    subgraph "Tool_System"
        ToolBase["mini_agent/tools/base.py<br/>Tool"]
        FileTools["mini_agent/tools/file.py<br/>ReadTool, WriteTool"]
        BashTool["mini_agent/tools/bash.py<br/>BashTool"]
    end
    
    CLI --> Agent
    ACP --> Agent
    Agent --> Config
    Agent --> LLM
    Agent --> ToolBase
    
    ToolBase --> FileTools
    ToolBase --> BashTool
```

Sources: [docs/DEVELOPMENT_GUIDE.md:38-50]()

---

## Running Tests

The project uses pytest with async support:

```bash
# Run all tests
uv run pytest

# Run with verbose output
uv run pytest -v

# Run with coverage
uv run pytest --cov=mini_agent
```

### Test Configuration

Test settings are defined in `pyproject.toml`:
- **Test path**: `tests/` directory [pyproject.toml:54]()
- **Cache location**: `workspace/.pytest_cache/` [pyproject.toml:55]()
- **Async mode**: Auto-enabled via `asyncio_mode = "auto"` [pyproject.toml:56]()

Sources: [pyproject.toml:53-56](), [pyproject.toml:65-70]()

---

## Debugging Setup

### Enabling Debug Logging

To enable verbose logging during development or troubleshooting:
- Use the `--debug` flag if supported by the CLI.
- Manually set the log level in code: `logging.basicConfig(level=logging.DEBUG)`.

### Pylint Configuration

The project includes pylint configuration in `pyproject.toml` that disables `arguments-differ` warnings, allowing tool subclasses to have different method signatures for type safety:

```toml
[tool.pylint.messages_control]
disable = [
    "arguments-differ",
]
```

Sources: [pyproject.toml:58-63](), [docs/DEVELOPMENT_GUIDE.md:29-31]()

---

# Page: Docker and Kubernetes

# Docker and Kubernetes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PRODUCTION_GUIDE.md](docs/PRODUCTION_GUIDE.md)
- [docs/PRODUCTION_GUIDE_CN.md](docs/PRODUCTION_GUIDE_CN.md)

</details>



This page provides comprehensive guidance for deploying Mini Agent in containerized environments using Docker and Kubernetes. It covers container image creation, resource management, security hardening, and orchestration patterns suitable for production deployments.

For general production best practices beyond containerization, see [8.1 Production Deployment](). For development environment setup, see [8.2 Development Setup]().

## Overview

Mini Agent can be deployed as a containerized service for improved isolation, scalability, and deployment consistency. This document covers:

- **Docker**: Building container images using `python:3.11-slim`, resource limits, volume management, and `uv` integration.
- **Kubernetes**: Deployment manifests, resource quotas, ConfigMaps, and horizontal scaling.
- **Security**: Non-root execution using the `agent` user, file permissions, and privilege restrictions.
- **Configuration**: Managing API keys and persistent data in containerized environments.

## Docker Deployment

### Base Dockerfile

A production-ready Dockerfile for Mini Agent must install system dependencies, set up a non-privileged user, and configure the Python environment using `uv`.

```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    bash \
    && rm -rf /var/lib/apt/lists/*

# Install uv package manager
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

# Create non-privileged user
RUN groupadd -r agent && useradd -r -g agent -m agent

# Set working directory
WORKDIR /app

# Option 1: Clone from Git repository
RUN git clone https://github.com/MiniMax-AI/mini-agent.git . && \
    chown -R agent:agent /app

# Switch to non-privileged user
USER agent

# Sync dependencies using uv
RUN uv sync

# Start the application
CMD ["uv", "run", "mini-agent"]
```

**Sources:** [docs/PRODUCTION_GUIDE.md:112-146](), [docs/PRODUCTION_GUIDE_CN.md:112-146]()

### Resource Limits

#### CPU and Memory Configuration
Docker resource limits prevent individual agent instances from consuming excessive host resources.

```yaml
# docker-compose.yml
services:
  agent:
    image: agent-demo:latest
    deploy:
      resources:
        limits:
          cpus: '2.0'      # Maximum 2 CPU cores
          memory: 2G       # Maximum 2GB memory
        reservations:
          cpus: '0.5'      # Guarantee at least 0.5 cores
          memory: 512M     # Guarantee at least 512MB
```

**Sources:** [docs/PRODUCTION_GUIDE.md:67-80](), [docs/PRODUCTION_GUIDE_CN.md:67-80]()

#### Disk and Volume Limits
Agent operations can generate temporary files and logs. Disk quotas prevent unbounded growth.

```yaml
# docker-compose.yml
services:
  agent:
    volumes:
      - type: tmpfs
        target: /tmp
        tmpfs:
          size: 1G         # Maximum 1GB for temporary files
      - type: volume
        source: agent-data
        target: /app/data
        volume:
          driver_opts:
            size: 5G       # Maximum 5GB for data volume
```

**Sources:** [docs/PRODUCTION_GUIDE.md:87-102](), [docs/PRODUCTION_GUIDE_CN.md:87-102]()

### Container Architecture Diagram

The following diagram maps the containerized environment to the code entities and storage mechanisms.

```mermaid
graph TB
    subgraph "DockerContainer[agent-demo:latest]"
        Entry["CMD [uv run mini-agent]"]
        User["USER agent (UID: 1000)"]
        
        subgraph "ProcessSpace"
            Loop["AgentExecutionLoop"]
            Bash["BashTool (subprocess)"]
        end
        
        subgraph "FileSystem"
            TmpDir["/tmp (tmpfs)"]
            DataDir["/app/data (volume)"]
            WorkDir["/app/workspace"]
        end
    end
    
    subgraph "StorageMapping"
        SNT["SessionNoteTool"] -->|persists to| DataDir
        Bash -->|executes in| TmpDir
        FileTools["ReadTool/WriteTool"] -->|access| WorkDir
    end
    
    subgraph "HostResourceLimits"
        CPULimit["cpus: '2.0'"] -.-> ProcessSpace
        MemLimit["memory: 2G"] -.-> ProcessSpace
    end
```

**Sources:** [docs/PRODUCTION_GUIDE.md:62-102](), [docs/PRODUCTION_GUIDE.md:145-146](), [docs/PRODUCTION_GUIDE_CN.md:21-22]()

## Kubernetes Deployment

### Security Context and Hardening
When deploying to Kubernetes, it is critical to enforce the principle of least privilege.

```yaml
# k8s/deployment.yaml snippet
spec:
  template:
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
      containers:
      - name: mini-agent
        image: agent-demo:latest
        resources:
          limits:
            cpu: "2000m"
            memory: "2Gi"
          requests:
            cpu: "500m"
            memory: "512Mi"
```

**Sources:** [docs/PRODUCTION_GUIDE.md:107-109](), [docs/PRODUCTION_GUIDE.md:62-80]()

### Persistent Storage and Context Management
Mini Agent uses the `SessionNoteTool` for simple persistence. In Kubernetes, this requires a `PersistentVolumeClaim` (PVC) to ensure context survives pod restarts.

| Component | Storage Type | Code Reference | Purpose |
| :--- | :--- | :--- | :--- |
| **Context** | PVC / Shared Volume | `SessionNoteTool` | Simple persistence via file storage |
| **Temporary Files** | `emptyDir` (tmpfs) | `BashTool` | Execution of shell commands |
| **Configuration** | ConfigMap / Secret | `config.yaml` | API keys and model settings |

**Sources:** [docs/PRODUCTION_GUIDE.md:21-22](), [docs/PRODUCTION_GUIDE.md:91-102]()

### Deployment Topology Diagram

This diagram bridges the Kubernetes infrastructure to the agent's core components.

```mermaid
graph LR
    subgraph "K8s_Cluster"
        subgraph "Pod_Replica"
            AgentProc["mini-agent (uv run)"]
            Config["config.yaml (ConfigMap)"]
        end
        
        Secret["mini-agent-secrets (Secret)"]
        PVC["mini-agent-data (PVC)"]
    end
    
    subgraph "MiniAgent_Code_Entities"
        Client["LLMClient (Anthropic/OpenAI)"]
        NoteTool["SessionNoteTool"]
    end
    
    Secret -->|injects MINIMAX_API_KEY| AgentProc
    Config -->|configures| AgentProc
    AgentProc --> Client
    AgentProc --> NoteTool
    NoteTool -->|writes to| PVC
    
    subgraph "External_APIs"
        M25["MiniMax-M2.5"]
    end
    
    Client -->|generate()| M25
```

**Sources:** [docs/PRODUCTION_GUIDE.md:31-41](), [docs/PRODUCTION_GUIDE.md:158-161](), [docs/PRODUCTION_GUIDE_CN.md:21-22]()

## Linux Account and File Permissions

### Permission Best Practices
To prevent unauthorized access to sensitive configurations, strict file permissions should be applied inside the container or via Kubernetes init containers.

```bash
# Create restricted workspace directory
mkdir -p /app/workspace
chown agent:agent /app/workspace
chmod 750 /app/workspace  # Owner: read/write/execute, Group: read/execute

# Restrict access to sensitive directories
chmod 700 /etc/agent      # Config directory only accessible by owner
chmod 600 /etc/agent/*.yaml  # Config files only readable/writable by owner
```

**Sources:** [docs/PRODUCTION_GUIDE.md:152-161](), [docs/PRODUCTION_GUIDE_CN.md:152-161]()

## Production Upgrade Directions

For high-scale deployments, the following architectural upgrades are recommended:

1.  **Distributed File Systems**: Replace local volumes with distributed storage for unified context persistence across replicas [docs/PRODUCTION_GUIDE.md:31]().
2.  **Model Fallback**: Implement a model pool with automatic health checks and circuit breakers to handle API failures [docs/PRODUCTION_GUIDE.md:35-41]().
3.  **Security Reflection**: Add a "Self-reflection" step to the `AgentExecutionLoop` to validate tool input parameters and output results for safety [docs/PRODUCTION_GUIDE.md:42-48]().

**Sources:** [docs/PRODUCTION_GUIDE.md:27-48](), [docs/PRODUCTION_GUIDE_CN.md:27-48]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DEVELOPMENT_GUIDE.md](docs/DEVELOPMENT_GUIDE.md)
- [docs/DEVELOPMENT_GUIDE_CN.md](docs/DEVELOPMENT_GUIDE_CN.md)
- [mini_agent/__init__.py](mini_agent/__init__.py)

</details>



This section provides comprehensive guidance for developers who want to extend, customize, or contribute to Mini Agent. It covers the development environment setup, code organization, extension points, testing practices, and common development tasks.

**Scope:** This page provides an overview of development workflows and resources. For detailed information on specific topics, see:
- **[Project Structure](#9.1)** - Detailed repository organization and module breakdown.
- **[Testing](#9.2)** - Complete testing framework documentation.
- **[Examples](#9.3)** - Walkthrough of example scripts demonstrating key features.
- **[Creating Custom Tools](#9.4)** - Step-by-step guide for implementing custom tools.
- **[Extending the Agent](#9.5)** - Advanced customization including storage backends and LLM providers.

---

## Development Environment Setup

### Repository Structure

Mini Agent uses a modular architecture with git submodules for Claude Skills integration. The core logic resides in the `mini_agent/` package, while external capabilities are pulled in via submodules or configured via JSON.

**Development Environment Overview**

```mermaid
graph LR
    subgraph "Repository Root"
        PyProject["pyproject.toml"]
        ConfigDir["config/"]
        WorkspaceDir["workspace/"]
    end
    
    subgraph "Core Package mini_agent/"
        AgentPy["agent.py"]
        LLMPy["llm.py"]
        CLIPy["cli.py"]
        ConfigPy["config.py"]
        ToolsDir["tools/"]
        SkillsDir["skills/"]
    end
    
    subgraph "Development Resources"
        TestsDir["tests/"]
        DocsDir["docs/"]
        ExamplesDir["examples/"]
    end
    
    PyProject --> AgentPy
    ConfigDir --> ConfigPy
    SkillsDir -. "git submodule" .-> ToolsDir
    TestsDir --> AgentPy
    TestsDir --> ToolsDir
```

Sources: [pyproject.toml:1-71](), [docs/DEVELOPMENT_GUIDE.md:36-51](), [mini_agent/__init__.py:1-17]()

### Initial Setup

**1. Clone the Repository**
```bash
git clone https://github.com/MiniMax-AI/Mini-Agent.git
cd Mini-Agent
```

**2. Initialize Git Submodules**
The `mini_agent/skills/` directory is a git submodule containing Claude's official skills repository. Initialize it to access professional capabilities like document processing and design tools:
```bash
git submodule update --init --recursive
```

**3. Install Dependencies**
Mini Agent uses `uv` for fast dependency management. Install in development mode:
```bash
# Install dependencies and create venv
uv sync

# Activate virtual environment
source .venv/bin/activate  # Linux/Mac
```

**4. Configure API Keys**
Copy the example configuration and add your API credentials to `config/config.yaml`. See [Configuration](#2.2) for details.

Sources: [docs/DEVELOPMENT_GUIDE.md:268-276](), [docs/DEVELOPMENT_GUIDE_CN.md:271-276]()

---

## Code Architecture for Developers

The following diagram bridges natural language concepts to specific code entities (files and classes) to help developers navigate the codebase.

**Code Entity Mapping**

```mermaid
graph TB
    subgraph "Entry Points"
        CLIEntry["mini-agent<br/>(cli.py:main)"]
        ACPEntry["mini-agent-acp<br/>(acp/server.py:main)"]
    end
    
    subgraph "Core Classes (mini_agent/)"
        AgentClass["Agent<br/>(agent.py:Agent)"]
        ConfigClass["Config<br/>(config.py:Config)"]
        LLMClient["LLMClient<br/>(llm.py:LLMClient)"]
    end
    
    subgraph "Tool System (mini_agent/tools/)"
        ToolBase["Tool<br/>(base.py:Tool)"]
        FileTools["Read/Write/EditTool<br/>(file.py)"]
        BashTool["BashTool<br/>(bash.py)"]
        MCPLoader["load_mcp_tools<br/>(mcp_loader.py)"]
    end
    
    subgraph "Data Schemas (mini_agent/schema.py)"
        Message["Message"]
        LLMResponse["LLMResponse"]
        ToolCall["ToolCall"]
    end
    
    CLIEntry --> AgentClass
    ACPEntry --> AgentClass
    AgentClass --> ConfigClass
    AgentClass --> LLMClient
    AgentClass --> ToolBase
    
    ToolBase --> FileTools
    ToolBase --> BashTool
    MCPLoader -. "instantiates" .-> ToolBase
    
    AgentClass --> Message
    AgentClass --> ToolCall
    LLMClient --> LLMResponse
```

Sources: [mini_agent/agent.py:1-41](), [mini_agent/llm.py:1-20](), [mini_agent/tools/base.py:1-30](), [mini_agent/schema.py:1-50]()

---

## Extension Points

Mini Agent is designed for customization at multiple levels.

**Extension Points Overview**

```mermaid
graph TB
    subgraph "Tool Extensions"
        ExtTool["Subclass Tool<br/>(tools/base.py)"]
        MCPConfig["Add MCP Server<br/>(mcp.json)"]
        SkillMD["Create SKILL.md<br/>(skills/)"]
    end
    
    subgraph "Core Extensions"
        CustomLLM["LLMClientBase<br/>(llm.py)"]
        CustomStore["SessionNoteTool storage<br/>(tools/session_note.py)"]
        PromptMod["system_prompt.md<br/>(config/)"]
    end
    
    AgentInit["Agent Initialization<br/>(agent.py)"] --> ExtTool
    AgentInit --> MCPConfig
    AgentInit --> SkillMD
    AgentInit --> CustomStore
    
    ConfigLoad["Config Loading<br/>(config.py)"] --> CustomLLM
    ConfigLoad --> PromptMod
```

- **Custom Tools**: Inherit from `Tool` in `mini_agent/tools/base.py`. See [Creating Custom Tools](#9.4).
- **MCP Servers**: Add definitions to `mcp.json`. See [MCP Tools](#5.3).
- **Storage Backends**: Replace `SessionNoteTool` logic in `mini_agent/tools/session_note.py`. See [Extending the Agent](#9.5).
- **LLM Providers**: Implement `LLMClientBase` in `mini_agent/llm.py`. See [Extending the Agent](#9.5).

Sources: [docs/DEVELOPMENT_GUIDE.md:113-267](), [mini_agent/tools/base.py:11-64]()

---

## Development Workflow

### Testing
Mini Agent uses `pytest`. Tests are organized by component in the `tests/` directory.

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_agent.py -v
```

| Test File | Purpose |
|-----------|---------|
| `tests/test_agent.py` | Core execution loop and message history |
| `tests/test_llm.py` | Provider integration and response parsing |
| `tests/test_tools.py` | Built-in tool logic (File, Bash) |

For detailed testing documentation, see [Testing](#9.2).

Sources: [pyproject.toml:53-56](), [docs/DEVELOPMENT_GUIDE.md:388-420]()

### Debugging Tips
- **Enable Verbose Logging**: Use the `--log-level DEBUG` flag or configure `logging` in your script.
- **Inspect Tool Calls**: Monitor `Agent._step()` in `mini_agent/agent.py` to see raw tool interactions.
- **Interactive Stats**: Use `/stats` in the CLI to see token usage and step counts.

Sources: [docs/DEVELOPMENT_GUIDE.md:54-65](), [mini_agent/agent.py:145-200]()

---

## Next Steps

- **[Project Structure](#9.1)** — Detailed module organization.
- **[Testing](#9.2)** — Framework and coverage details.
- **[Examples](#9.3)** — Progressive script walkthroughs.
- **[Creating Custom Tools](#9.4)** — Step-by-step implementation guide.
- **[Extending the Agent](#9.5)** — Advanced provider and storage customization.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [mini_agent/__init__.py](mini_agent/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive overview of the mini-agent repository's organization, directory layout, and module structure. It explains how code is organized, where key files are located, and how different components relate to each other in the filesystem.

---

## Repository Layout

The mini-agent repository follows a standard Python package structure with clear separation between source code, configuration, tests, documentation, and runtime artifacts.

**Top-Level Directory Structure**

```
mini-agent/
├── mini_agent/          # Core Python package
├── tests/               # Test suite
├── docs/                # Documentation files
├── workspace/           # Runtime workspace for agent operations
├── pyproject.toml       # Project metadata and dependencies
├── uv.lock              # Dependency lock file
├── .gitignore           # Git ignore patterns
└── README.md            # Project overview
```

Sources: [pyproject.toml:54-56](), [.gitignore:37-38]()

### Directory Purposes

| Directory | Purpose |
|-----------|---------|
| `mini_agent/` | Main source code package containing all agent logic, tools, and integrations |
| `tests/` | Test files using pytest framework |
| `docs/` | User guides, development documentation, and API references |
| `workspace/` | Default working directory for file operations, ignored by git |
| `.pytest_cache/` | Pytest cache directory (under `workspace/`) |

Sources: [pyproject.toml:54-56](), [.gitignore:37-38]()

---

## Core Package Structure

The `mini_agent/` directory contains all source code organized by functional domain. Each module has a specific responsibility in the agent architecture.

**Mini Agent Package Structure**

```mermaid
graph TD
    miniagent["mini_agent/"]
    
    miniagent --> agent["agent.py<br/>Agent execution loop"]
    miniagent --> llm["llm/"]
    miniagent --> config["config.py<br/>Configuration loader"]
    miniagent --> cli["cli.py<br/>CLI entrypoint"]
    miniagent --> schema["schema.py<br/>Data models"]
    
    miniagent --> tools["tools/"]
    miniagent --> acp["acp/"]
    miniagent --> skills["skills/"]
    
    tools --> base["base.py<br/>Tool base class"]
    tools --> file["file.py<br/>File operations"]
    tools --> bash["bash.py<br/>Bash execution"]
    tools --> session["session_note.py<br/>Session memory"]
    
    acp --> server["server.py<br/>ACP server"]
    
    skills --> submodule["(git submodule)<br/>Claude Skills repository"]
```

Sources: [pyproject.toml:27-29](), [pyproject.toml:44-51](), [mini_agent/__init__.py:3-5]()

### Core Modules

**Agent Core**
- [mini_agent/agent.py]() - `Agent` class implementing the main execution loop, tool orchestration, and message management.
- [mini_agent/schema.py]() - Data models for `Message`, `LLMResponse`, `ToolCall`, `FunctionCall`, and `LLMProvider` enum.

**LLM Integration**
- [mini_agent/llm/]() - Contains `LLMClient` abstract base and specific provider implementations (Anthropic, OpenAI).
- Routes requests based on `LLMProvider` selection.

**Configuration**
- [mini_agent/config.py]() - `Config` class for loading and merging configuration files with priority-based resolution.

**User Interfaces**
- [mini_agent/cli.py]() - Interactive and one-shot CLI implementation with `main()` entry point.
- [mini_agent/acp/server.py]() - Agent Communication Protocol (ACP) server for editor integration.

Sources: [mini_agent/__init__.py:3-17](), [pyproject.toml:27-29]()

---

## Entry Point Mapping

The project defines two console script entry points in `pyproject.toml` that map directly to Python functions.

**Entry Points to Code Mapping**

```mermaid
graph LR
    subgraph "Console Commands"
        cmd1["mini-agent"]
        cmd2["mini-agent-acp"]
    end
    
    subgraph "Python Functions"
        main1["mini_agent.cli:main()"]
        main2["mini_agent.acp.server:main()"]
    end
    
    subgraph "Source Files"
        cli["mini_agent/cli.py"]
        server["mini_agent/acp/server.py"]
    end
    
    cmd1 --> main1
    cmd2 --> main2
    main1 --> cli
    main2 --> server
```

Sources: [pyproject.toml:27-29]()

### Entry Point Details

| Command | Function | File | Purpose |
|---------|----------|------|---------|
| `mini-agent` | `mini_agent.cli:main` | `mini_agent/cli.py` | Interactive CLI and one-shot execution |
| `mini-agent-acp` | `mini_agent.acp.server:main` | `mini_agent/acp/server.py` | ACP server for editor integration (e.g., Zed) |

Sources: [pyproject.toml:27-29]()

---

## Tools Directory Structure

The `mini_agent/tools/` directory contains all tool implementations organized by type.

**Tools Module Organization**

```mermaid
graph TD
    tools["mini_agent/tools/"]
    
    tools --> base["base.py<br/>Tool, ToolResult classes"]
    
    subgraph "Basic Tools"
        tools --> file["file.py<br/>ReadTool, WriteTool, EditTool"]
        tools --> bash["bash.py<br/>BashTool, BashOutputTool, BashKillTool"]
        tools --> session["session_note.py<br/>SessionNoteTool"]
    end
    
    subgraph "Integration Loaders"
        tools --> mcp["mcp_loader.py<br/>MCP integration"]
        tools --> skill["skill_loader.py<br/>Skills integration"]
    end
    
    base -.->|"inherited by"| file
    base -.->|"inherited by"| bash
    base -.->|"inherited by"| session
```

### Tool Implementation Pattern

All tools inherit from the `Tool` base class. Each tool defines its schema and execution logic.

- **Basic Tools**: Built-in file and execution tools defined directly in `mini_agent/tools/`.
- **MCP Tools**: Dynamically loaded via `mcp_loader.py` based on `mcp.json` configuration.
- **Skills**: Loaded from the `skills/` submodule by `skill_loader.py`.

Sources: [pyproject.toml:48-51](), [pyproject.toml:58-63]()

---

## Skills Submodule Integration

The Claude Skills are integrated as a git submodule located at `mini_agent/skills/`.

**Skills Submodule Structure**

```mermaid
graph TD
    skills["mini_agent/skills/<br/>(git submodule)"]
    
    skills --> skill1["document-processing/<br/>SKILL.md"]
    skills --> skill2["webapp-testing/<br/>SKILL.md"]
    skills --> skillN["..."]
    
    loader["skill_loader.py"] -.->|"discovers"| skills
    loader -.->|"parses"| skill1
    loader -.->|"parses"| skill2
```

Sources: [pyproject.toml:48-51]()

### Package Data Inclusion

The submodule contents are explicitly included as package data in `pyproject.toml` to ensure they are available after installation:

```toml
[tool.setuptools.package-data]
mini_agent = ["skills/**/*"]
```

Sources: [pyproject.toml:50-51]()

---

## Test Organization

Tests are located in the `tests/` directory and configured via `pyproject.toml`.

**Test Configuration**

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
cache_dir = "workspace/.pytest_cache"
asyncio_mode = "auto"
```

The pytest cache is redirected to `workspace/.pytest_cache` to keep the project root clean.

Sources: [pyproject.toml:53-56]()

---

## Workspace Directory

The `workspace/` directory serves as the default working directory for agent file operations and runtime artifacts.

### Workspace Contents

| Item | Purpose |
|------|---------|
| `.agent_memory.json` | Persistent storage for `SessionNoteTool` |
| `.pytest_cache/` | Pytest cache directory |
| `*.log` | Runtime log files generated by `AgentLogger` |
| User files | Files created or modified by the agent during tasks |

All workspace contents are ignored by git to prevent local runtime data from being committed.

Sources: [.gitignore:37-38, 62](), [pyproject.toml:55]()

---

## Summary: Code Entity Reference

This table maps natural language concepts to specific code entities for quick reference.

| Concept | Code Entity | Location |
|---------|-------------|----------|
| Agent execution loop | `Agent` class | `mini_agent/agent.py` |
| LLM client wrapper | `LLMClient` class | `mini_agent/llm/__init__.py` |
| Message Schema | `Message` dataclass | `mini_agent/schema.py` |
| CLI Entrypoint | `main()` function | `mini_agent/cli.py` |
| ACP Server | `main()` function | `mini_agent/acp/server.py` |
| Tool Base | `Tool` abstract class | `mini_agent/tools/base.py` |
| Configuration | `Config` class | `mini_agent/config.py` |

Sources: [mini_agent/__init__.py:3-17](), [pyproject.toml:27-29]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_agent.py](tests/test_agent.py)
- [tests/test_integration.py](tests/test_integration.py)
- [tests/test_llm_clients.py](tests/test_llm_clients.py)
- [tests/test_session_integration.py](tests/test_session_integration.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



This document covers the testing framework, test organization, and testing patterns used in the Mini Agent codebase. It explains how to run tests, the structure of test files, and the key test categories including Agent integration, LLM clients, tools, and MCP connections.

For information about the development environment setup, see [Development Setup](). For information about the project structure, see [Project Structure]().

## Overview

Mini Agent uses **pytest** as its testing framework with **asyncio** support for testing asynchronous components. Tests are organized by functional area and located in the `tests/` directory. The test suite covers:

- **Unit Tests**: Individual tool logic, configuration parsing, and message schema validation.
- **Functional Tests**: LLM client implementations (Anthropic and OpenAI) and skill loading.
- **Integration Tests**: Full agent execution loops, multi-turn session management, and MCP tool execution.

Sources: [tests/test_agent.py:1-13](), [tests/test_llm_clients.py:1-16](), [tests/test_tools.py:1-10](), [tests/test_session_integration.py:1-17]()

## Testing Framework

### Core Dependencies

Mini Agent's test suite uses the following testing dependencies:

| Dependency | Purpose |
|------------|---------|
| `pytest` | Primary testing framework |
| `pytest-asyncio` | Async test support for `await` calls in tests |
| `unittest.mock` | Mocking LLM clients and file system calls |
| `tempfile` | Temporary workspace creation for file tools |
| `uv` | Recommended runner for environment management |

### Test Execution Modes

Tests can be executed in two modes:

1. **Pytest Mode**: Run via `pytest` command with full test discovery and reporting.
2. **Direct Execution**: Run individual test files as Python scripts (e.g., `python tests/test_tools.py`) for targeted debugging.

Sources: [tests/test_tools.py:94-111](), [tests/test_agent.py:164-187](), [tests/test_llm_clients.py:307-336]()

## Test Organization

### Directory Structure

```
tests/
├── test_agent.py               # Agent execution and task completion tests
├── test_integration.py         # End-to-end demos (file creation, memory)
├── test_llm_clients.py         # Anthropic and OpenAI provider tests
├── test_session_integration.py # Multi-turn history and note persistence
├── test_tools.py               # Basic file and bash tool unit tests
├── test_mcp.py                 # MCP tool loading and connection tests
└── test_skill_loader.py        # Skill metadata and path processing tests
```

### Test Categories

| Category | Description | Key Files |
|----------|-------------|-----------|
| **Core Agent** | Tests `Agent.run()` loop and message handling. | `test_agent.py`, `test_session_integration.py` |
| **LLM Clients** | Validates `generate()` calls and tool schema mapping. | `test_llm_clients.py` |
| **Tools** | Validates `execute()` logic for `ReadTool`, `WriteTool`, etc. | `test_tools.py` |
| **Integrations** | Tests MCP connections and session persistence. | `test_mcp.py`, `test_integration.py` |

Sources: [tests/test_agent.py:15-16](), [tests/test_tools.py:1-10](), [tests/test_session_integration.py:1-17]()

## Running Tests

### Using uv (Recommended)

```bash
# Run all tests
uv run pytest

# Run specific file
uv run pytest tests/test_tools.py

# Run specific test function
uv run pytest tests/test_agent.py::test_agent_simple_task
```

### Direct Script Execution

Some test files contain a `main()` function to run tests without pytest:

```bash
python tests/test_tools.py
```

Sources: [tests/test_tools.py:110-111](), [tests/test_agent.py:186-187]()

## Test Architecture

### Test Component Mapping

```mermaid
graph LR
    subgraph "Test Suites"
        AgentTest["test_agent.py"]
        SessionTest["test_session_integration.py"]
        LLMTest["test_llm_clients.py"]
        ToolTest["test_tools.py"]
    end
    
    subgraph "Code Entities (mini_agent/)"
        AgentClass["agent.py:Agent"]
        LLMClients["llm.py:LLMClientBase"]
        ToolsBase["tools/base.py:Tool"]
        NoteTool["tools/note_tool.py:SessionNoteTool"]
    end
    
    subgraph "External/System"
        Workspace["Temporary Directory"]
        API["MiniMax API"]
    end
    
    AgentTest --> AgentClass
    AgentTest --> ToolsBase
    SessionTest --> AgentClass
    SessionTest --> NoteTool
    LLMTest --> LLMClients
    ToolTest --> ToolsBase
    
    AgentClass --> Workspace
    LLMClients --> API
```

**Test Component Mapping**: Associates test files with the specific classes and system resources they exercise.

Sources: [tests/test_agent.py:9-12](), [tests/test_session_integration.py:11-16](), [tests/test_llm_clients.py:13-15](), [tests/test_tools.py:9]()

### Agent Execution Flow in Tests

```mermaid
sequenceDiagram
    participant T as "pytest (test_agent_simple_task)"
    participant A as "Agent"
    participant L as "LLMClient"
    participant W as "Workspace (TempDir)"
    
    T->>W: Create temp directory
    T->>A: Initialize with Read/Write/Bash tools
    T->>A: add_user_message("Create test.txt")
    T->>A: run()
    loop Step Loop
        A->>L: generate(messages)
        L-->>A: LLMResponse(tool_calls=[WriteTool])
        A->>W: Write file "test.txt"
        W-->>A: Success
    end
    A-->>T: Task Result String
    T->>W: Verify "test.txt" exists
    T->>W: Cleanup directory
```

**Agent Execution Flow**: Demonstrates how `test_agent.py` validates the full lifecycle of a task.

Sources: [tests/test_agent.py:16-95](), [tests/test_integration.py:18-121]()

## Key Test Subsystems

### LLM Client Tests

The LLM client tests bypass the `LLMClient` wrapper to test `AnthropicClient` and `OpenAIClient` directly. They validate:
- **Simple Completion**: Verifying text generation without tools [tests/test_llm_clients.py:26-105]().
- **Tool Calling**: Passing a JSON schema and asserting the model returns a `tool_calls` block [tests/test_llm_clients.py:108-225]().
- **Multi-turn**: Simulating a conversation where the model uses a tool, receives the result, and provides a final answer [tests/test_llm_clients.py:228-305]().

### Tool Unit Tests

Tool tests verify individual tool behavior in isolation using temporary files:
- **ReadTool**: Asserts that content is returned with line numbers in the `LINE_NUMBER|CONTENT` format [tests/test_tools.py:13-32]().
- **WriteTool**: Verifies that files are correctly written to the workspace [tests/test_tools.py:36-49]().
- **BashTool**: Tests command execution and error handling (non-zero exit codes) [tests/test_tools.py:76-91]().

### Session and Integration Tests

These tests focus on the stateful behavior of the `Agent`:
- **Multi-turn History**: Verifies that `agent.messages` correctly grows as user and assistant exchange messages [tests/test_session_integration.py:33-75]().
- **Note Persistence**: Uses `SessionNoteTool` and `RecallNoteTool` to verify that data written to a memory JSON file in one session can be retrieved in another [tests/test_session_integration.py:126-142]().
- **Workspace Isolation**: Ensures that file tools are constrained to the `workspace_dir` provided during initialization [tests/test_agent.py:25-57]().

## Mocking and Fixtures

Tests utilize `pytest.fixture` to provide clean environments for each test case:
- `mock_llm_client`: A `MagicMock` of `LLMClient` to test agent logic without making API calls [tests/test_session_integration.py:20-23]().
- `temp_workspace`: A context-managed temporary directory that serves as the agent's filesystem [tests/test_session_integration.py:27-30]().

Sources: [tests/test_session_integration.py:19-31](), [tests/test_agent.py:25-27]()

## Testing Patterns

### Integration Test Pattern

End-to-end tests in `test_integration.py` follow a standard pattern:
1. **Load Config**: Read `config.yaml` for API keys [tests/test_integration.py:30-34]().
2. **Setup Workspace**: Create a `tempfile.TemporaryDirectory` [tests/test_integration.py:41]().
3. **Initialize Agent**: Instantiate with a full set of tools (File, Bash, Note, MCP) [tests/test_integration.py:50-95]().
4. **Run Task**: Call `await agent.run()` with a complex multi-step prompt [tests/test_integration.py:98-107]().
5. **Verify**: Check the filesystem for side effects (e.g., `hello.py` exists) [tests/test_integration.py:114-117]().

Sources: [tests/test_integration.py:18-121](), [tests/test_integration.py:123-212]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/01_basic_tools.py](examples/01_basic_tools.py)
- [examples/02_simple_agent.py](examples/02_simple_agent.py)
- [examples/03_session_notes.py](examples/03_session_notes.py)
- [examples/04_full_agent.py](examples/04_full_agent.py)
- [examples/05_provider_selection.py](examples/05_provider_selection.py)
- [examples/06_tool_schema_demo.py](examples/06_tool_schema_demo.py)
- [examples/README.md](examples/README.md)
- [examples/README_CN.md](examples/README_CN.md)

</details>



This page walks through the six progressive example scripts included in the Mini Agent codebase, demonstrating features from basic tool usage to full agent orchestration and multi-provider LLM integration.

## Example Scripts Roadmap

The examples are designed to be followed in numerical order, increasing in complexity as they introduce more core components.

| Example | Title | Difficulty | Key Components |
|:---|:---|:---|:---|
| 01 | [Basic Tools](#01-basic-tools-usage) | ⭐ | `ReadTool`, `WriteTool`, `EditTool`, `BashTool` |
| 02 | [Simple Agent](#02-simple-agent-usage) | ⭐⭐ | `Agent`, `LLMClient`, `Agent.run()` |
| 03 | [Session Notes](#03-session-notes-tool) | ⭐⭐⭐ | `SessionNoteTool`, `RecallNoteTool`, Memory Persistence |
| 04 | [Full Agent](#04-full-featured-agent) | ⭐⭐⭐⭐ | MCP Tools, Skills, Multi-turn Conversation |
| 05 | [Provider Selection](#05-llm-provider-selection) | ⭐⭐ | `LLMProvider` (Anthropic vs OpenAI) |
| 06 | [Tool Schema Demo](#06-tool-schema-demo) | ⭐⭐⭐ | `Tool` base class, JSON Schema, `to_schema()` |

**Sources:** [examples/README.md:5-105](), [examples/README_CN.md:5-105]()

---

## 01: Basic Tools Usage

The [examples/01_basic_tools.py]() script demonstrates how to use the core file and system tools directly without an LLM or Agent wrapper.

### Tool Execution Flow
Every tool in Mini Agent follows a standardized execution pattern: instantiating the tool class and calling the `execute()` method with keyword arguments.

```mermaid
flowchart LR
    subgraph "Tool Instances"
        WT["WriteTool"]
        RT["ReadTool"]
        ET["EditTool"]
        BT["BashTool"]
    end

    subgraph "Execution"
        Params["Keyword Args<br/>(path, content, command)"]
        Exec["tool.execute(**kwargs)"]
    end

    subgraph "Output"
        TR["ToolResult"]
        Success{"success?"}
        Content["content"]
        Error["error"]
    end

    WT & RT & ET & BT --> Params
    Params --> Exec
    Exec --> TR
    TR --> Success
    Success -->|True| Content
    Success -->|False| Error
```

**Key Implementations:**
- **WriteTool**: Creates new files with specified content [examples/01_basic_tools.py:19-38]().
- **ReadTool**: Reads file contents into a string [examples/01_basic_tools.py:40-61]().
- **EditTool**: Performs string replacement within a file [examples/01_basic_tools.py:63-88]().
- **BashTool**: Executes shell commands and captures stdout/stderr [examples/01_basic_tools.py:90-116]().

**Sources:** [examples/01_basic_tools.py:1-138]()

---

## 02: Simple Agent Usage

The [examples/02_simple_agent.py]() script introduces the `Agent` class and the `LLMClient` to demonstrate autonomous task execution.

### Agent Orchestration
This example shows how the `Agent` uses the LLM to decide which tools to call to satisfy a user request.

```mermaid
sequenceDiagram
    participant User as User/Script
    participant Agent as Agent Class
    participant LLM as LLMClient
    participant Tools as Tool Set

    User->>Agent: add_user_message("Create hello.py")
    User->>Agent: run()
    loop Step Loop (max_steps)
        Agent->>LLM: generate(messages, tools)
        LLM-->>Agent: LLMResponse (ToolCall: write_file)
        Agent->>Tools: WriteTool.execute(path='hello.py', ...)
        Tools-->>Agent: ToolResult(success=True)
        Agent->>Agent: Append result to history
    end
    Agent-->>User: Final Answer
```

**Sources:** [examples/02_simple_agent.py:19-113](), [examples/02_simple_agent.py:115-191]()

---

## 03: Session Notes Tool

The [examples/03_session_notes.py]() script highlights the project's unique lightweight memory system using `SessionNoteTool` and `RecallNoteTool`.

### Cross-Session Memory
This example demonstrates how two different `Agent` instances can share information by reading/writing to the same `.agent_memory.json` file.

| Feature | Tool | Description |
|:---|:---|:---|
| **Recording** | `SessionNoteTool` | Saves facts, decisions, or preferences with a `category` [examples/03_session_notes.py:32-54](). |
| **Retrieval** | `RecallNoteTool` | Searches for existing notes, optionally filtered by category [examples/03_session_notes.py:57-64](). |

**Sources:** [examples/03_session_notes.py:1-215]()

---

## 04: Full-Featured Agent

The [examples/04_full_agent.py]() script is the most comprehensive, integrating basic tools, session memory, and MCP (Model Context Protocol) tools.

### Integrated Architecture
This script bridges "Natural Language Space" (the user's complex task) to "Code Entity Space" (the specific classes and files that handle the logic).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Create a calculator, test it, and remember the project info'"]
    end

    subgraph "Code Entity Space"
        AgentObj["Agent Class<br/>mini_agent/agent.py"]
        LLM["LLMClient<br/>mini_agent/llm_wrapper.py"]
        
        subgraph "ToolRegistry"
            BT["BashTool<br/>mini_agent/tools/bash.py"]
            FT["Read/Write/EditTool<br/>mini_agent/tools/file_tools.py"]
            NT["SessionNoteTool<br/>mini_agent/tools/note_tool.py"]
            MCP["MCP Tools<br/>mini_agent/tools/mcp_loader.py"]
        end
    end

    Task --> AgentObj
    AgentObj --> LLM
    AgentObj --> BT
    AgentObj --> FT
    AgentObj --> NT
    AgentObj --> MCP
```

**Sources:** [examples/04_full_agent.py:24-184]()

---

## 05: LLM Provider Selection

The [examples/05_provider_selection.py]() script demonstrates the `LLMClient` wrapper's ability to switch between different model backends using the `LLMProvider` enum.

### Multi-Provider Interface
The `LLMClient` abstracts the differences between Anthropic's and OpenAI's API schemas, allowing developers to switch providers by changing a single parameter.

```python
# Anthropic Example
client = LLMClient(
    api_key=config["api_key"],
    provider=LLMProvider.ANTHROPIC,
    model="MiniMax-M2.5"
)

# OpenAI Example
client = LLMClient(
    api_key=config["api_key"],
    provider=LLMProvider.OPENAI,
    model="gpt-4o"
)
```

**Sources:** [examples/05_provider_selection.py:27-31](), [examples/05_provider_selection.py:62-66]()

---

## 06: Tool Schema Demo

The [examples/06_tool_schema_demo.py]() script is a deep dive into the `Tool` base class and how it generates JSON schemas for LLMs.

### Tool Definition to Schema
This diagram shows how a Python class definition is transformed into the structured data the LLM needs to perform function calling.

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        +name: str
        +description: str
        +parameters: dict
        +execute(**kwargs) ToolResult
        +to_schema() dict
    }
    class WeatherTool {
        +name: "get_weather"
        +description: "Get current weather..."
        +parameters: {location, unit}
        +execute()
    }
    Tool <|-- WeatherTool
    
    note for Tool "to_schema() converts<br/>properties into<br/>Anthropic/OpenAI<br/>JSON Schema"
```

**Key Logic:**
- **Custom Parameters**: Defining complex JSON schemas with types and enums [examples/06_tool_schema_demo.py:36-51]().
- **Direct Usage**: Passing `Tool` objects directly to `client.generate(tools=[...])` [examples/06_tool_schema_demo.py:186-189]().
- **Schema Export**: Using `to_schema()` to inspect the generated JSON [examples/06_tool_schema_demo.py:242-259]().

**Sources:** [examples/06_tool_schema_demo.py:1-286]()

---

# Page: Creating Custom Tools

# Creating Custom Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/06_tool_schema_demo.py](examples/06_tool_schema_demo.py)
- [mini_agent/logger.py](mini_agent/logger.py)
- [mini_agent/tools/__init__.py](mini_agent/tools/__init__.py)
- [mini_agent/tools/base.py](mini_agent/tools/base.py)
- [tests/test_bash_tool.py](tests/test_bash_tool.py)

</details>



This guide provides step-by-step instructions for implementing custom tools that extend Mini Agent's capabilities. Custom tools allow you to integrate domain-specific functionality, external APIs, or specialized processing logic into the agent's workflow by subclassing the `Tool` base class.

For information about using existing tools, see [Tool Overview](#5.1). For MCP-based tools, see [MCP Tools](#5.3). For Claude Skills, see [Claude Skills](#5.4).

---

## Tool Base Class Architecture

All tools in Mini Agent implement a common interface defined by the `Tool` base class. This uniform interface enables the agent to discover, generate schemas for, and execute tools regardless of their implementation details.

### Tool Class Diagram

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        +name: str
        +description: str
        +parameters: Dict[str, Any]
        +execute(*args, **kwargs) ToolResult
        +to_schema() Dict
        +to_openai_schema() Dict
    }
    
    class ToolResult {
        +success: bool
        +content: str
        +error: Optional[str]
    }
    
    class ReadTool {
        +name: "read_file"
        +execute(file_path: str) ToolResult
    }
    
    class BashTool {
        +name: "bash"
        +execute(command: str, run_in_background: bool) ToolResult
    }
    
    class WeatherTool {
        +name: "get_weather"
        +execute(location: str, unit: str) ToolResult
    }
    
    Tool <|-- ReadTool
    Tool <|-- BashTool
    Tool <|-- WeatherTool
    Tool --> ToolResult : returns
```
**Sources:** [mini_agent/tools/base.py:8-55](), [mini_agent/tools/__init__.py:3-17](), [examples/06_tool_schema_demo.py:24-56]()

---

## Required Properties

Every custom tool must implement three abstract properties that define its interface to the LLM.

### name Property
The `name` property provides a unique identifier for the tool. This is used by the LLM to select the tool.
```python
@property
def name(self) -> str:
    return "get_weather"
```
[examples/06_tool_schema_demo.py:28-29]()

### description Property
The `description` property provides natural language documentation that helps the LLM understand when to use the tool.
```python
@property
def description(self) -> str:
    return "Get current weather information for a location."
```
[examples/06_tool_schema_demo.py:31-33]()

### parameters Property
The `parameters` property defines the tool's input schema using JSON Schema format. This is used to generate the `input_schema` for Anthropic or `parameters` for OpenAI.
```python
@property
def parameters(self) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "City name"},
            "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
        },
        "required": ["location"],
    }
```
[examples/06_tool_schema_demo.py:35-51]()

**Sources:** [mini_agent/tools/base.py:19-32](), [examples/06_tool_schema_demo.py:27-51]()

---

## Implementing execute()

The `execute` method contains the tool's core logic. It must be an `async` method and return a `ToolResult`.

### Method Signature and Return
The method receives parameters as keyword arguments. It should return a `ToolResult` containing the execution outcome.

```python
async def execute(self, **kwargs) -> ToolResult:
    """Execute the tool logic."""
    location = kwargs.get("location")
    # ... implementation logic ...
    return ToolResult(success=True, content=f"Weather in {location} is sunny")
```
[examples/06_tool_schema_demo.py:53-55]()

### The ToolResult Structure
`ToolResult` is a Pydantic model used to standardize tool outputs.
- `success`: Boolean indicating if the operation completed without fatal errors.
- `content`: The string result to be sent back to the LLM.
- `error`: Optional error message if `success` is `False`.

**Sources:** [mini_agent/tools/base.py:8-14](), [mini_agent/tools/base.py:34-36]()

---

## Tool Registration and Data Flow

Once a tool is defined, it must be passed to the `Agent` or the `LLMClient`.

### Natural Language to Code Entity Mapping

This diagram shows how a user's natural language request is mapped to specific code entities within the tool system.

```mermaid
flowchart TD
    UserReq["'What is the weather in Tokyo?'"] -- "LLM Reasoning" --> ToolCallObj["ToolCall(function=FunctionCall(name='get_weather', arguments='{...}'))"]
    
    subgraph "Code Entity Space"
        AgentRun["Agent.run() loop"]
        ToolRegistry["list[Tool]"]
        WeatherClass["class WeatherTool(Tool)"]
        ExecuteMethod["WeatherTool.execute()"]
    end
    
    ToolCallObj -- "Matched by name" --> ToolRegistry
    ToolRegistry -- "Instantiates/Calls" --> WeatherClass
    WeatherClass -- "Invokes" --> ExecuteMethod
    ExecuteMethod -- "Returns" --> TResult["ToolResult(success=True, content='...')"]
    
    TResult -- "Appended to" --> MsgHistory["list[Message]"]
```
**Sources:** [mini_agent/agent.py:150-250](), [examples/06_tool_schema_demo.py:186-201](), [mini_agent/logger.py:122-158]()

### Registration Example
To register tools, simply include them in the `tools` list when initializing the agent or calling the LLM client.

```python
weather_tool = WeatherTool()
search_tool = SearchTool()

# Pass Tool objects directly to generate
response = await client.generate(
    messages,
    tools=[weather_tool, search_tool],
)
```
[examples/06_tool_schema_demo.py:162-189]()

---

## Schema Generation Logic

The `Tool` base class provides helper methods to convert the class definition into the specific formats required by different LLM providers.

| Method | Target Provider | Key Output Structure |
| :--- | :--- | :--- |
| `to_schema()` | Anthropic | `{"name": ..., "description": ..., "input_schema": ...}` |
| `to_openai_schema()` | OpenAI | `{"type": "function", "function": {"name": ..., "parameters": ...}}` |

### Internal Schema Mapping

```mermaid
flowchart LR
    subgraph "Tool Class Definition"
        TName["self.name"]
        TDesc["self.description"]
        TParams["self.parameters"]
    end
    
    subgraph "Anthropic Schema (to_schema)"
        AName["'name'"]
        ADesc["'description'"]
        AParams["'input_schema'"]
    end
    
    subgraph "OpenAI Schema (to_openai_schema)"
        OName["'function': {'name': ...}"]
        ODesc["'function': {'description': ...}"]
        OParams["'function': {'parameters': ...}"]
    end
    
    TName --> AName
    TDesc --> ADesc
    TParams --> AParams
    
    TName --> OName
    TDesc --> ODesc
    TParams --> OParams
```
**Sources:** [mini_agent/tools/base.py:38-55]()

---

## Complete Example: Calculator Tool

Below is a full implementation of a custom tool as seen in the codebase.

```python
class CalculatorTool(Tool):
    """Example calculator tool."""

    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return "Perform arithmetic calculations"

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression, e.g. '2 + 2'",
                }
            },
            "required": ["expression"],
        }

    async def execute(self, **kwargs) -> ToolResult:
        """Execute the calculation."""
        # In a real tool, you would evaluate the expression here
        return ToolResult(success=True, content="Calculation result")
```
[examples/06_tool_schema_demo.py:91-118]()

### Testing the Tool
Tools can be tested individually by calling their `execute` method with the expected keyword arguments.
```python
bash_tool = BashTool()
result = await bash_tool.execute(command="echo 'Hello'")
assert result.success
assert "Hello" in result.content
```
[tests/test_bash_tool.py:15-21]()

**Sources:** [examples/06_tool_schema_demo.py:91-118](), [tests/test_bash_tool.py:10-21]()

---

# Page: Extending the Agent

# Extending the Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DEVELOPMENT_GUIDE.md](docs/DEVELOPMENT_GUIDE.md)
- [docs/DEVELOPMENT_GUIDE_CN.md](docs/DEVELOPMENT_GUIDE_CN.md)
- [mini_agent/llm/base.py](mini_agent/llm/base.py)
- [mini_agent/tools/note_tool.py](mini_agent/tools/note_tool.py)

</details>



This document covers advanced customization techniques for Mini Agent, including implementing custom storage backends for session notes, adding new LLM providers via the `LLMClientBase` abstraction, and integrating new MCP servers. For basic tool creation, see [9.4 Creating Custom Tools]().

## Purpose and Scope

This guide is intended for developers who need to extend Mini Agent's core capabilities beyond standard configuration. It provides technical details on:
- Replacing the default file-based storage in `SessionNoteTool`.
- Implementing the `LLMClientBase` interface for new model providers.
- Configuring the Model Context Protocol (MCP) for external tool integration.

## Custom Storage Backends

The `SessionNoteTool` allows the agent to record and recall important information during sessions [mini_agent/tools/note_tool.py:1-7](). By default, it uses a JSON file located at `./workspace/.agent_memory.json` [mini_agent/tools/note_tool.py:31-37]().

### Storage Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        AgentThought["Agent Thinking Block"]
    end

    subgraph "Code Entity Space"
        Agent["Agent Class (mini_agent/agent.py)"]
        NoteTool["SessionNoteTool (mini_agent/tools/note_tool.py)"]
        RecallTool["RecallNoteTool (mini_agent/tools/note_tool.py)"]
        
        subgraph "Storage Implementations"
            DefaultStore["_save_to_file() / _load_from_file()"]
            CustomStore["Custom Backend (e.g., PostgresNoteTool)"]
        end
    end

    User --> Agent
    Agent --> NoteTool
    Agent --> RecallTool
    NoteTool --> DefaultStore
    NoteTool -.-> CustomStore
```
**Sources:** [mini_agent/tools/note_tool.py:17-50](), [mini_agent/agent.py:41-41]()

### Implementing Custom Storage

To replace the default JSON storage, you can subclass `Tool` or wrap `SessionNoteTool` logic to point to a different data backend. The default implementation uses `json.dumps` and `Path.write_text` [mini_agent/tools/note_tool.py:82-89]().

**Example: Database Backend**
As outlined in the development guide, a custom tool can be created to interface with databases like PostgreSQL or Milvus [docs/DEVELOPMENT_GUIDE.md:241-266]().

1.  **Define the Class**: Inherit from `Tool` [mini_agent/tools/base.py:16-16]().
2.  **Implement `execute`**: This method should handle the connection and insertion logic [mini_agent/tools/note_tool.py:91-125]().
3.  **Register**: Pass the instance to the `Agent` constructor in your entry point [docs/DEVELOPMENT_GUIDE.md:185-198]().

**Sources:** [mini_agent/tools/note_tool.py:91-125](), [docs/DEVELOPMENT_GUIDE.md:227-267]()

## Custom LLM Providers

Mini Agent uses a provider-agnostic architecture centered around `LLMClientBase`.

### LLM Provider Architecture

```mermaid
graph BT
    subgraph "Code Entity Space"
        Base["LLMClientBase (mini_agent/llm/base.py)"]
        Anthropic["AnthropicClient (mini_agent/llm/anthropic_client.py)"]
        OpenAI["OpenAIClient (mini_agent/llm/openai_client.py)"]
        Custom["CustomProviderClient (New)"]
        
        Wrapper["LLMClient (mini_agent/llm/llm_wrapper.py)"]
    end

    Anthropic --"implements"--> Base
    OpenAI --"implements"--> Base
    Custom --"implements"--> Base
    Wrapper --"delegates to"--> Base
```
**Sources:** [mini_agent/llm/base.py:10-15](), [mini_agent/llm/llm_wrapper.py:11-15]()

### Implementing `LLMClientBase`

To add a new provider, you must implement the following abstract methods defined in `mini_agent/llm/base.py`:

| Method | Purpose |
| :--- | :--- |
| `generate` | Main entry point for sending `list[Message]` and receiving `LLMResponse` [mini_agent/llm/base.py:40-55](). |
| `_prepare_request` | Construct the specific dictionary payload for the target API [mini_agent/llm/base.py:57-72](). |
| `_convert_messages` | Transform internal `Message` objects into the provider's specific format [mini_agent/llm/base.py:74-84](). |

**Key Considerations:**
- **Retry Logic**: Use the `retry_config` passed during initialization [mini_agent/llm/base.py:32-35]().
- **Response Mapping**: Ensure the provider's output is mapped to the standard `LLMResponse` schema, including `content`, `tool_calls`, and `usage` [mini_agent/schema.py:126-140]().

**Sources:** [mini_agent/llm/base.py:10-85](), [mini_agent/schema.py:126-140]()

## Integrating New MCP Servers

The Model Context Protocol (MCP) allows the agent to connect to external tool servers. These are configured via `mcp.json` [docs/DEVELOPMENT_GUIDE.md:202-224]().

### MCP Configuration Structure

To add a new server, add an entry to the `mcpServers` object in your configuration file:

```json
{
  "mcpServers": {
    "my_server": {
      "command": "npx",
      "args": ["-y", "@org/server-package"],
      "env": {
        "API_KEY": "..."
      },
      "disabled": false
    }
  }
}
```

### Integration Flow
1.  **Discovery**: On startup, the agent reads `mcp.json` and attempts to connect to each enabled server [docs/DEVELOPMENT_GUIDE.md:202-224]().
2.  **Tool Registration**: Tools provided by the MCP server are dynamically converted into `Tool` objects and added to the agent's toolset [docs/DEVELOPMENT_GUIDE_CN.md:67-70]().
3.  **Execution**: When the LLM requests an MCP tool, the agent routes the call through the `MCPServerConnection` using the configured transport (usually `stdio`) [docs/DEVELOPMENT_GUIDE.md:202-224]().

**Sources:** [docs/DEVELOPMENT_GUIDE.md:202-224](), [docs/DEVELOPMENT_GUIDE_CN.md:67-110]()

## Summary of Extension Points

| Feature | Extension Mechanism | Key Files |
| :--- | :--- | :--- |
| **Storage** | Subclass `Tool` or modify `SessionNoteTool` | `mini_agent/tools/note_tool.py` |
| **LLM Provider** | Implement `LLMClientBase` | `mini_agent/llm/base.py` |
| **External Tools** | Add server to `mcp.json` | `mcp.json` |
| **System Skills** | Add to `skills/` submodule | `mini_agent/skills/` |

**Sources:** [docs/DEVELOPMENT_GUIDE.md:35-51](), [mini_agent/tools/note_tool.py:17-127]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/agent.py](mini_agent/agent.py)
- [mini_agent/schema/__init__.py](mini_agent/schema/__init__.py)
- [mini_agent/schema/schema.py](mini_agent/schema/schema.py)

</details>



This section provides technical reference documentation for Mini Agent's core classes, interfaces, and functions. It covers the public API surfaces that developers interact with when using or extending Mini Agent.

This page provides an overview of the API structure and relationships between major components. For detailed documentation of specific classes:
- [Agent Class](#10.1) — Complete API reference for the Agent orchestrator, including `run()`, `add_user_message()`, and summarization logic.
- [LLM Client Classes](#10.2) — LLM provider interfaces and implementations for Anthropic and OpenAI.
- [Schema Classes](#10.3) — Data models for `Message`, `LLMResponse`, and `ToolCall` using Pydantic.
- [Tool Base Classes](#10.4) — Abstract `Tool` interface and `ToolResult` structures.
- [Utility Functions](#10.5) — Helper functions for terminal formatting and session logging.

For information about using these APIs in practice, see [User Guide](#3) and [Development Guide](#9).

---

## Core API Architecture

The Mini Agent API is organized around five primary layers that work together to enable agent execution:

**System-to-Code Entity Map**
```mermaid
graph TB
    subgraph "Public Interfaces [mini_agent/]"
        Agent["Agent<br/>(agent.py)"]
        LLMClient["LLMClient<br/>(llm/__init__.py)"]
    end
    
    subgraph "Schema Layer [mini_agent/schema/]"
        Message["Message"]
        LLMResponse["LLMResponse"]
        ToolCall["ToolCall"]
        TokenUsage["TokenUsage"]
    end
    
    subgraph "LLM Layer [mini_agent/llm/]"
        LLMClientBase["LLMClientBase<br/>(base.py)"]
        AnthropicClient["AnthropicClient"]
        OpenAIClient["OpenAIClient"]
    end
    
    subgraph "Tool Layer [mini_agent/tools/]"
        Tool["Tool<br/>(base.py)"]
        ToolResult["ToolResult"]
        FileTools["FileTools"]
        BashTool["BashTool"]
    end
    
    subgraph "Supporting Systems"
        AgentLogger["AgentLogger<br/>(logger.py)"]
        RetryLogic["@async_retry<br/>(llm/retry.py)"]
    end
    
    Agent --> Message
    Agent --> LLMClient
    Agent --> Tool
    Agent --> AgentLogger
    
    LLMClient --> LLMResponse
    LLMClient --> ToolCall
    
    AnthropicClient -.implements.-> LLMClientBase
    OpenAIClient -.implements.-> LLMClientBase
    
    Tool --> ToolResult
    
    LLMResponse --> ToolCall
    LLMResponse --> TokenUsage
    Message --> ToolCall
```

**Sources:** [mini_agent/agent.py:45-84](), [mini_agent/schema/schema.py:7-56](), [mini_agent/schema/__init__.py:1-19]()

---

## Agent API

The `Agent` class is the primary interface for creating and executing agent instances. It orchestrates the interaction between LLM clients, tools, and message history.

### Constructor Signature

```python
Agent(
    llm_client: LLMClient,
    system_prompt: str,
    tools: list[Tool],
    max_steps: int = 50,
    workspace_dir: str = "./workspace",
    token_limit: int = 80000
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `llm_client` | `LLMClient` | LLM provider client instance [mini_agent/agent.py:50]() |
| `system_prompt` | `str` | System prompt defining agent behavior [mini_agent/agent.py:51]() |
| `tools` | `list[Tool]` | Available tools for agent execution [mini_agent/agent.py:52]() |
| `max_steps` | `int` | Maximum execution steps before termination [mini_agent/agent.py:53]() |
| `workspace_dir` | `str` | Working directory for file operations [mini_agent/agent.py:54]() |
| `token_limit` | `int` | Token threshold for triggering summarization [mini_agent/agent.py:55]() |

### Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `add_user_message` | `(content: str) -> None` | Add user message to history [mini_agent/agent.py:86-88]() |
| `run` | `async (cancel_event: Optional[asyncio.Event]) -> str` | Execute agent loop until completion |
| `_estimate_tokens` | `() -> int` | Calculate token count using `tiktoken` [mini_agent/agent.py:123-158]() |
| `_cleanup_incomplete_messages` | `() -> None` | Remove partial messages after cancellation [mini_agent/agent.py:100-121]() |

**Sources:** [mini_agent/agent.py:45-158]()

---

## Schema API

Schema classes define the data structures for inter-component communication using Pydantic models for type safety.

**Natural Language to Code Entity Mapping**
```mermaid
classDiagram
    class Message {
        +str role
        +str|list content
        +str|None thinking
        +list[ToolCall]|None tool_calls
    }
    note for Message "Found in mini_agent/schema/schema.py:29"

    class LLMResponse {
        +str content
        +str|None thinking
        +list[ToolCall]|None tool_calls
        +TokenUsage|None usage
    }
    note for LLMResponse "Found in mini_agent/schema/schema.py:48"

    class ToolCall {
        +str id
        +FunctionCall function
    }
    note for ToolCall "Found in mini_agent/schema/schema.py:21"

    class TokenUsage {
        +int prompt_tokens
        +int completion_tokens
        +int total_tokens
    }
    note for TokenUsage "Found in mini_agent/schema/schema.py:40"
    
    LLMResponse --> ToolCall
    LLMResponse --> TokenUsage
    Message --> ToolCall
```

### Message Schema

The `Message` class represents a single message in the conversation history [mini_agent/schema/schema.py:29-38]().

| Field | Type | Description |
|-------|------|-------------|
| `role` | `str` | Message role: `"system"`, `"user"`, `"assistant"`, or `"tool"` |
| `content` | `str \| list[dict]` | Message content (text or structured blocks) |
| `thinking` | `str \| None` | Extended thinking content for reasoning models |
| `tool_calls` | `list[ToolCall] \| None` | Tool invocations (assistant messages only) |

**Sources:** [mini_agent/schema/schema.py:1-56](), [mini_agent/schema/__init__.py:1-19]()

---

## LLM Client API

The LLM client layer provides a unified interface for interacting with different LLM providers. All implementations follow the abstract `LLMClientBase` interface.

### LLMClient Interface

The client provides a `generate` method to interact with models:

```python
async def generate(
    messages: list[Message],
    tools: list[Tool] | None = None,
    **kwargs
) -> LLMResponse
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `messages` | `list[Message]` | Conversation history |
| `tools` | `list[Tool] \| None` | Available tools for function calling |

**Returns:** `LLMResponse` object containing model output, tool calls, and usage statistics [mini_agent/schema/schema.py:48-56]().

**Sources:** [mini_agent/agent.py:11](), [mini_agent/schema/schema.py:48-56]()

---

## Tool API

The Tool system provides an extensible interface for adding capabilities to the agent. All tools implement the abstract `Tool` base class.

### Tool Base Class

Every tool must implement these members:

| Member | Type | Description |
|--------|------|-------------|
| `name` | `str` | Unique tool identifier [mini_agent/tools/base.py]() |
| `execute` | `async (**kwargs) -> ToolResult` | Tool execution logic |
| `to_schema` | `() -> dict` | Convert to LLM-compatible JSON schema |

### ToolResult Schema

The `ToolResult` class represents the outcome of tool execution:

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Whether execution succeeded |
| `content` | `str` | Result content (on success) |
| `error` | `str` | Error message (on failure) |

**Sources:** [mini_agent/agent.py:14](), [mini_agent/tools/base.py]()

---

## Agent Execution Lifecycle

The following diagram shows the complete execution lifecycle, mapping high-level steps to specific method calls:

```mermaid
graph TD
    Init["Agent.__init__()<br/>(agent.py:48)"] --> AddMsg["add_user_message()<br/>(agent.py:86)"]
    AddMsg --> Run["run()<br/>(agent.py:321)"]
    
    Run --> Loop{step < max_steps}
    
    Loop -->|Yes| CheckCancel["_check_cancelled()<br/>(agent.py:90)"]
    CheckCancel -->|Cancelled| Cleanup["_cleanup_incomplete_messages()<br/>(agent.py:100)"]
    CheckCancel -->|Continue| Summarize["_summarize_messages()<br/>(agent.py:180)"]
    
    Summarize --> CallLLM["llm.generate()"]
    
    CallLLM --> AppendMsg["messages.append()"]
    
    AppendMsg --> HasTools{response.tool_calls?}
    
    HasTools -->|Yes| ExecTools["tool.execute()"]
    ExecTools --> AppendToolMsg["messages.append()"]
    AppendToolMsg --> IncStep["step += 1"]
    IncStep --> Loop
    
    HasTools -->|No| ReturnContent["return response.content"]
```

### Key Execution Methods

| Method | Purpose |
|--------|---------|
| `run` | Main execution loop orchestrating steps [mini_agent/agent.py:321]() |
| `_check_cancelled` | Check for external cancellation signal [mini_agent/agent.py:90-98]() |
| `_estimate_tokens` | Calculate token usage with `tiktoken` [mini_agent/agent.py:123-158]() |
| `_summarize_messages` | Orchestrate summarization when tokens exceed `token_limit` [mini_agent/agent.py:180]() |

**Sources:** [mini_agent/agent.py:45-519]()

---

For detailed API documentation of specific classes, see the following subsections:
- [Agent Class](#10.1) — Complete method signatures and internal logic.
- [LLM Client Classes](#10.2) — Provider-specific implementations.
- [Schema Classes](#10.3) — Data model field definitions.
- [Tool Base Classes](#10.4) — Tool interface and implementation guide.
- [Utility Functions](#10.5) — Helper functions and terminal utilities.

---

# Page: Agent Class

# Agent Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/agent.py](mini_agent/agent.py)
- [tests/test_agent.py](tests/test_agent.py)

</details>



## Purpose and Scope

This document provides a complete API reference for the `Agent` class, which is the core orchestration engine of Mini Agent. The `Agent` class manages the entire agent execution lifecycle, including message history, LLM interactions, tool execution, context management, and cancellation handling.

For information about the agent execution loop's behavior and flow, see [Agent Execution Loop](4.1). For details about message structure and conversation flow, see [Message System](4.2). For context management strategies, see [Context Management](4.3).

---

## Class Overview

The `Agent` class [mini_agent/agent.py:45-524]() is the primary entry point for agent execution. It coordinates interactions between the LLM, tools, and user messages while maintaining conversation context and enforcing execution limits.

**Key Responsibilities:**
- Execute the agent loop until task completion or max steps reached.
- Manage message history with automatic summarization.
- Coordinate tool execution and result handling.
- Monitor token usage and trigger context compression.
- Support graceful cancellation.
- Log all interactions for debugging.

**Sources:** [mini_agent/agent.py:45-84]()

---

## Class Definition

### Constructor Signature

```python
def __init__(
    self,
    llm_client: LLMClient,
    system_prompt: str,
    tools: list[Tool],
    max_steps: int = 50,
    workspace_dir: str = "./workspace",
    token_limit: int = 80000,
)
```

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm_client` | `LLMClient` | Required | LLM client instance for generating responses (see [LLM Client Classes](10.2)) |
| `system_prompt` | `str` | Required | System prompt defining agent behavior and capabilities |
| `tools` | `list[Tool]` | Required | List of Tool instances available to the agent |
| `max_steps` | `int` | `50` | Maximum number of agent loop iterations before timeout |
| `workspace_dir` | `str` | `"./workspace"` | Working directory for file operations |
| `token_limit` | `int` | `80000` | Token threshold for triggering message summarization |

### Instance Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `llm` | `LLMClient` | LLM client for generating responses [mini_agent/agent.py:57]() |
| `tools` | `dict[str, Tool]` | Dictionary mapping tool names to Tool instances [mini_agent/agent.py:58]() |
| `max_steps` | `int` | Maximum execution steps allowed [mini_agent/agent.py:59]() |
| `token_limit` | `int` | Token limit for triggering summarization [mini_agent/agent.py:60]() |
| `workspace_dir` | `Path` | Workspace directory path [mini_agent/agent.py:61]() |
| `cancel_event` | `Optional[asyncio.Event]` | Event for cancellation signaling [mini_agent/agent.py:63]() |
| `system_prompt` | `str` | System prompt with workspace info injected [mini_agent/agent.py:73]() |
| `messages` | `list[Message]` | Complete message history including system prompt [mini_agent/agent.py:76]() |
| `logger` | `AgentLogger` | Logger instance for execution tracking [mini_agent/agent.py:79]() |
| `api_total_tokens` | `int` | Token count from last API response [mini_agent/agent.py:82]() |

**Sources:** [mini_agent/agent.py:48-84]()

---

## Initialization Flow

The following diagram shows the initialization process when an `Agent` instance is created:

**Agent Initialization Flow**
```mermaid
graph TD
    Init["Agent.__init__()"] --> StoreParams["Store parameters:<br/>llm_client, max_steps,<br/>token_limit"]
    StoreParams --> ConvertTools["Convert tools list<br/>to dict[name, Tool]"]
    ConvertTools --> CreateWorkspace["Create workspace_dir<br/>if not exists"]
    CreateWorkspace --> CheckPrompt{"Workspace info<br/>in system_prompt?"}
    CheckPrompt -->|No| InjectWorkspace["Inject workspace info:<br/>'Current Workspace...'"]
    CheckPrompt -->|Yes| SkipInject["Use prompt as-is"]
    InjectWorkspace --> InitMessages["Initialize messages:<br/>[Message(role='system',<br/>content=system_prompt)]"]
    SkipInject --> InitMessages
    InitMessages --> InitLogger["Initialize logger:<br/>AgentLogger()"]
    InitLogger --> InitState["Initialize state:<br/>api_total_tokens=0<br/>cancel_event=None<br/>_skip_next_token_check=False"]
    InitState --> Ready["Agent Ready"]
```

**Workspace Injection:** If the system prompt doesn't contain "Current Workspace", the constructor automatically appends workspace information [mini_agent/agent.py:68-71](). This ensures the agent always knows its working directory.

**Sources:** [mini_agent/agent.py:48-84]()

---

## Core Methods

### run() - Main Execution Loop

```python
async def run(self, cancel_event: Optional[asyncio.Event] = None) -> str
```

Executes the agent loop until task completion, cancellation, or max steps reached.

**Parameters:**
- `cancel_event` (optional): `asyncio.Event` that can be set externally to cancel execution [mini_agent/agent.py:321]().

**Returns:**
- `str`: Final response content, error message, or cancellation message [mini_agent/agent.py:421, 519]().

**Behavior:**
1. Initializes log file for the run [mini_agent/agent.py:337]().
2. Iterates up to `max_steps` times [mini_agent/agent.py:343]().
3. Each iteration:
   - Checks for cancellation [mini_agent/agent.py:345]().
   - Summarizes messages if token limit exceeded [mini_agent/agent.py:353]().
   - Calls LLM with current message history [mini_agent/agent.py:372]().
   - Executes any tool calls requested [mini_agent/agent.py:454]().
   - Adds results to message history [mini_agent/agent.py:495]().
4. Returns when LLM provides text-only response (no tool calls) [mini_agent/agent.py:421]().

**Sources:** [mini_agent/agent.py:321-519]()

---

### add_user_message()

```python
def add_user_message(self, content: str)
```

Adds a user message to the message history [mini_agent/agent.py:86-88]().

**Parameters:**
- `content`: The user's message text.

**Usage:** Called before invoking `run()` to provide the user's request.

**Sources:** [mini_agent/agent.py:86-88]()

---

### get_history()

```python
def get_history(self) -> list[Message]
```

Returns a copy of the complete message history [mini_agent/agent.py:521-523]().

**Returns:**
- `list[Message]`: Copy of all messages including system prompt, user messages, assistant messages, and tool results.

**Sources:** [mini_agent/agent.py:521-523]()

---

## Agent Execution Loop Architecture

This diagram maps the `run()` method's execution flow to specific code entities and identifiers:

**Agent Execution Loop Flow**
```mermaid
flowchart TD
    Start["run(cancel_event)"] --> InitRun["logger.start_new_run()<br/>[agent.py:337]"]
    InitRun --> StepLoop{"step < max_steps?<br/>[agent.py:343]"}
    
    StepLoop -->|Yes| CheckCancel1["_check_cancelled()<br/>[agent.py:345]"]
    CheckCancel1 -->|True| Cleanup1["_cleanup_incomplete_messages()<br/>[agent.py:346]"]
    Cleanup1 --> ReturnCancel["Return 'Task cancelled'<br/>[agent.py:348]"]
    
    CheckCancel1 -->|False| Summarize["_summarize_messages()<br/>[agent.py:353]"]
    Summarize --> PrintStep["Print step header<br/>[agent.py:356-363]"]
    PrintStep --> LogRequest["logger.log_request()<br/>[agent.py:369]"]
    LogRequest --> CallLLM["llm.generate(messages, tools)<br/>[agent.py:372]"]
    
    CallLLM -->|Success| UpdateTokens["Update api_total_tokens<br/>[agent.py:386-387]"]
    CallLLM -->|Exception| HandleError["Handle RetryExhaustedError<br/>or other errors<br/>[agent.py:374-383]"]
    HandleError --> ReturnError["Return error message"]
    
    UpdateTokens --> LogResponse["logger.log_response()<br/>[agent.py:390-395]"]
    LogResponse --> AddAssistantMsg["Append Message(role='assistant')<br/>[agent.py:398-404]"]
    AddAssistantMsg --> PrintThinking["Print thinking if present<br/>[agent.py:407-409]"]
    PrintThinking --> PrintContent["Print response.content<br/>[agent.py:412-414]"]
    
    PrintContent --> CheckToolCalls{"response.tool_calls?<br/>[agent.py:417]"}
    CheckToolCalls -->|No| ReturnContent["Return response.content<br/>[agent.py:421]"]
    
    CheckToolCalls -->|Yes| CheckCancel2["_check_cancelled()<br/>[agent.py:424]"]
    CheckCancel2 -->|True| Cleanup2["_cleanup_incomplete_messages()"]
    Cleanup2 --> ReturnCancel
    
    CheckCancel2 -->|False| ToolLoop["For each tool_call<br/>[agent.py:431]"]
    ToolLoop --> ExecuteTool["Execute tool or catch error<br/>[agent.py:454-474]"]
    ExecuteTool --> LogToolResult["logger.log_tool_result()<br/>[agent.py:477-483]"]
    LogToolResult --> PrintResult["Print success/error<br/>[agent.py:486-492]"]
    PrintResult --> AddToolMsg["Append Message(role='tool')<br/>[agent.py:495-501]"]
    AddToolMsg --> CheckCancel3["_check_cancelled()<br/>[agent.py:504]"]
    
    CheckCancel3 -->|True| Cleanup3["_cleanup_incomplete_messages()"]
    Cleanup3 --> ReturnCancel
    CheckCancel3 -->|False| MoreTools{"More tool_calls?"}
    MoreTools -->|Yes| ToolLoop
    MoreTools -->|No| IncrementStep["step += 1<br/>[agent.py:514]"]
    IncrementStep --> StepLoop
    
    StepLoop -->|No| MaxStepsError["Return max steps error<br/>[agent.py:517-519]"]
```

**Sources:** [mini_agent/agent.py:321-519]()

---

## Token Management and Summarization

### Token Estimation

The agent uses two methods to estimate token count:

**Primary Method (`_estimate_tokens()`):**
- Uses `tiktoken` library with `cl100k_base` encoder (GPT-4/Claude/M2 compatible) [mini_agent/agent.py:130]().
- Counts tokens for all message content, thinking, and tool_calls [mini_agent/agent.py:139-153]().
- Adds 4 tokens per message for metadata overhead [mini_agent/agent.py:156]().

**Fallback Method (`_estimate_tokens_fallback()`):**
- Activated if `tiktoken` initialization fails [mini_agent/agent.py:133]().
- Uses character count divided by 2.5 as rough approximation [mini_agent/agent.py:178]().

**Sources:** [mini_agent/agent.py:123-178]()

---

### Summarization Strategy

The `_summarize_messages()` method implements intelligent context compression [mini_agent/agent.py:180-319]():

**Summarization Process**
```mermaid
graph TD
    CheckTrigger["Check summarization trigger:<br/>estimated_tokens > limit OR<br/>api_total_tokens > limit"]
    CheckTrigger -->|No| SkipSummary["Return (no summary needed)"]
    CheckTrigger -->|Yes| FindUserMessages["Find all user message indices<br/>(excluding system prompt)"]
    
    FindUserMessages --> BuildNewList["new_messages = [system_prompt]"]
    BuildNewList --> IterateUsers["For each user message"]
    
    IterateUsers --> AddUser["Add user message to new_messages"]
    AddUser --> GetExecution["Get execution messages between<br/>this user and next user"]
    GetExecution --> HasExecution{"Has execution<br/>messages?"}
    
    HasExecution -->|Yes| CallSummary["_create_summary(messages, round_num)"]
    CallSummary --> AddSummaryMsg["Add Message(role='user',<br/>content='[Assistant Execution Summary]...')"]
    AddSummaryMsg --> MoreUsers{"More user<br/>messages?"}
    
    HasExecution -->|No| MoreUsers
    MoreUsers -->|Yes| IterateUsers
    MoreUsers -->|No| ReplaceMessages["self.messages = new_messages"]
    ReplaceMessages --> SetSkipFlag["_skip_next_token_check = True<br/>(avoid consecutive triggers)"]
```

**Key Strategy Points:**
1. **Preserves user messages**: All user intents are kept intact [mini_agent/agent.py:184]().
2. **Summarizes execution**: Agent's execution process between user messages is compressed [mini_agent/agent.py:185]().
3. **LLM-generated summaries**: Uses LLM to create concise summaries of execution rounds [mini_agent/agent.py:270-305]().
4. **Prevents consecutive triggers**: Sets `_skip_next_token_check` to wait for next API update [mini_agent/agent.py:194-195, 319]().

**Sources:** [mini_agent/agent.py:180-319]()

---

## Cancellation Mechanism

### Architecture

The agent supports graceful cancellation through `asyncio.Event` [mini_agent/agent.py:63, 96]():

**Cancellation Flow**
```mermaid
graph LR
    External["External Trigger<br/>(e.g., ESC key in CLI)"] --> SetEvent["Set cancel_event:<br/>cancel_event.set()"]
    SetEvent --> AgentLoop["Agent run() loop"]
    
    AgentLoop --> CP1["Checkpoint 1:<br/>Start of step [agent.py:345]"]
    AgentLoop --> CP2["Checkpoint 2:<br/>Before tool execution [agent.py:424]"]
    AgentLoop --> CP3["Checkpoint 3:<br/>After each tool [agent.py:504]"]
    
    CP1 --> Check1["_check_cancelled()"]
    CP2 --> Check2["_check_cancelled()"]
    CP3 --> Check3["_check_cancelled()"]
    
    Check1 -->|True| Cleanup["_cleanup_incomplete_messages():<br/>Remove last assistant message<br/>and partial tool results"]
    Check2 -->|True| Cleanup
    Check3 -->|True| Cleanup
    
    Cleanup --> Return["Return 'Task cancelled by user'"]
```

### Cleanup Process

The `_cleanup_incomplete_messages()` method [mini_agent/agent.py:100-121]() ensures message history remains valid after cancellation:
1. Finds the last assistant message index [mini_agent/agent.py:107-111]().
2. Removes that message and all subsequent tool results [mini_agent/agent.py:120]().
3. This prevents incomplete assistant-tool message pairs from being sent in future turns.

**Sources:** [mini_agent/agent.py:90-121](), [mini_agent/agent.py:321-519]()

---

## Logging System

The `Agent` class uses `AgentLogger` for comprehensive execution tracking:

| Method | When Called | Purpose |
|--------|-------------|---------|
| `start_new_run()` | Start of `run()` | Initializes new log file with timestamp [mini_agent/agent.py:337]() |
| `log_request()` | Before each LLM call | Logs message history and tool schemas [mini_agent/agent.py:369]() |
| `log_response()` | After each LLM call | Logs response content, thinking, tool_calls [mini_agent/agent.py:390-395]() |
| `log_tool_result()` | After each tool execution | Logs tool name, arguments, success/error [mini_agent/agent.py:477-483]() |

**Sources:** [mini_agent/agent.py:78-79](), [mini_agent/agent.py:337-338](), [mini_agent/agent.py:369](), [mini_agent/agent.py:390-395](), [mini_agent/agent.py:477-483]()

---

## Error Handling

### LLM Call Errors
The agent handles LLM call failures by catching exceptions during `llm.generate()` [mini_agent/agent.py:372-383](). It specifically handles `RetryExhaustedError` from the retry mechanism.

### Tool Execution Errors
Tool execution failures are caught and converted to a failed `ToolResult` [mini_agent/agent.py:461-474](). This includes the exception name and a full traceback for debugging.

**Sources:** [mini_agent/agent.py:371-383](), [mini_agent/agent.py:461-474]()

---

## Output Formatting

The agent uses the `Colors` class [mini_agent/agent.py:19-43]() for formatted terminal output:

| Color | Usage | Example |
|-------|-------|---------|
| `BRIGHT_CYAN` | Step headers | "💭 Step 1/50" [mini_agent/agent.py:356]() |
| `MAGENTA` | Thinking output | "🧠 Thinking:" [mini_agent/agent.py:407]() |
| `BRIGHT_BLUE` | Assistant responses | "🤖 Assistant:" [mini_agent/agent.py:412]() |
| `BRIGHT_YELLOW` | Tool calls | "🔧 Tool Call:" [mini_agent/agent.py:440]() |
| `BRIGHT_GREEN` | Success messages | "✓ Result:" [mini_agent/agent.py:486]() |
| `BRIGHT_RED` | Error messages | "✗ Error:" [mini_agent/agent.py:489]() |
| `DIM` | Secondary info | Arguments, logs [mini_agent/agent.py:121, 442]() |

**Sources:** [mini_agent/agent.py:18-43](), [mini_agent/agent.py:356-519]()

---

# Page: LLM Client Classes

# LLM Client Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/llm/anthropic_client.py](mini_agent/llm/anthropic_client.py)
- [mini_agent/llm/base.py](mini_agent/llm/base.py)
- [mini_agent/llm/llm_wrapper.py](mini_agent/llm/llm_wrapper.py)
- [mini_agent/llm/openai_client.py](mini_agent/llm/openai_client.py)

</details>



This document provides technical API reference for the LLM client classes in Mini Agent. These classes provide a unified interface for interacting with different LLM providers (Anthropic and OpenAI) while abstracting provider-specific message formatting, tool schema conversion, and response parsing.

For conceptual information about LLM integration and provider architecture, see [Provider Architecture](#6.1). For information about retry mechanisms and error handling, see [Retry and Error Handling](#6.4).

## Architecture Overview

The LLM client system uses a three-layer architecture:

**Class Hierarchy Diagram**

```mermaid
classDiagram
    class LLMClient {
        +LLMProvider provider
        +str api_key
        +str model
        +str api_base
        +RetryConfig retry_config
        -LLMClientBase _client
        +generate(messages, tools) LLMResponse
        +retry_callback property
    }
    
    class LLMClientBase {
        <<abstract>>
        +str api_key
        +str api_base
        +str model
        +RetryConfig retry_config
        +callable retry_callback
        +generate(messages, tools)* LLMResponse
        #_make_api_request()* Any
        #_convert_messages(messages)* tuple
        #_convert_tools(tools)* list
        #_prepare_request(messages, tools)* dict
        #_parse_response(response)* LLMResponse
    }
    
    class AnthropicClient {
        +AsyncAnthropic client
        +generate(messages, tools) LLMResponse
        #_make_api_request(system_message, api_messages, tools) Message
        #_convert_messages(messages) tuple
        #_convert_tools(tools) list
        #_prepare_request(messages, tools) dict
        #_parse_response(response) LLMResponse
    }
    
    class OpenAIClient {
        +AsyncOpenAI client
        +generate(messages, tools) LLMResponse
        #_make_api_request(api_messages, tools) ChatCompletion
        #_convert_messages(messages) tuple
        #_convert_tools(tools) list
        #_prepare_request(messages, tools) dict
        #_parse_response(response) LLMResponse
    }
    
    LLMClient --> LLMClientBase : "wraps"
    LLMClientBase <|-- AnthropicClient : "implements"
    LLMClientBase <|-- OpenAIClient : "implements"
    LLMClient --> AnthropicClient : "instantiates"
    LLMClient --> OpenAIClient : "instantiates"
```

**Sources:** [mini_agent/llm/llm_wrapper.py:18-101](), [mini_agent/llm/anthropic_client.py:15-46](), [mini_agent/llm/openai_client.py:16-46](), [mini_agent/llm/base.py:10-40]()

## LLMClient

The `LLMClient` class is the main entry point for LLM interactions. It provides automatic provider selection and API endpoint configuration.

### Constructor

```python
LLMClient(
    api_key: str,
    provider: LLMProvider = LLMProvider.ANTHROPIC,
    api_base: str = "https://api.minimaxi.com",
    model: str = "MiniMax-M2.5",
    retry_config: RetryConfig | None = None
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `api_key` | `str` | API key for authentication |
| `provider` | `LLMProvider` | Provider selection: `LLMProvider.ANTHROPIC` or `LLMProvider.OPENAI` |
| `api_base` | `str` | Base URL for the API (default: `https://api.minimaxi.com`) |
| `model` | `str` | Model name to use (default: `MiniMax-M2.5`) |
| `retry_config` | `RetryConfig \| None` | Optional retry configuration |

**Sources:** [mini_agent/llm/llm_wrapper.py:36-54]()

### API Base URL Handling

The `LLMClient` automatically handles API endpoint suffixes for MiniMax domains defined in `MINIMAX_DOMAINS`: `api.minimax.io` and `api.minimaxi.com`.

| Provider | Auto-appended Suffix | Example Full URL |
|----------|---------------------|------------------|
| `ANTHROPIC` | `/anthropic` | `https://api.minimaxi.com/anthropic` |
| `OPENAI` | `/v1` | `https://api.minimaxi.com/v1` |

For third-party API endpoints (e.g., `https://api.siliconflow.cn/v1`), the `api_base` is used as-is without modification.

**URL Construction Flow**

```mermaid
flowchart TD
    Input["api_base input"] --> Strip["Strip trailing slash"]
    Strip --> Check{"Is MiniMax domain?"}
    Check -->|Yes| RemoveSuffix["Remove existing /anthropic or /v1"]
    Check -->|No| UseAsIs["Use api_base as-is"]
    RemoveSuffix --> ProviderCheck{"provider type?"}
    ProviderCheck -->|ANTHROPIC| AppendAnthropic["Append /anthropic"]
    ProviderCheck -->|OPENAI| AppendOpenAI["Append /v1"]
    AppendAnthropic --> Done["full_api_base"]
    AppendOpenAI --> Done
    UseAsIs --> Done
```

**Sources:** [mini_agent/llm/llm_wrapper.py:34-80]()

### Methods

#### generate()

Generate a response from the LLM.

```python
async def generate(
    messages: list[Message],
    tools: list | None = None
) -> LLMResponse
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `messages` | `list[Message]` | Conversation history including system, user, assistant, and tool messages |
| `tools` | `list \| None` | Optional list of available tools (Tool objects or dicts) |

**Returns:** `LLMResponse` containing content, thinking, tool calls, and token usage. This method delegates to the underlying provider-specific client's `generate()` method.

**Sources:** [mini_agent/llm/llm_wrapper.py:113-127]()

### Properties

#### retry_callback

```python
@property
def retry_callback(self) -> callable

@retry_callback.setter
def retry_callback(self, value: callable) -> None
```

Get or set the retry callback function. This callback is synchronized with the underlying provider client.

**Sources:** [mini_agent/llm/llm_wrapper.py:103-111]()

## LLMClientBase

The `LLMClientBase` abstract class defines the interface that all provider implementations must follow. It provides common initialization and retry configuration.

### Constructor

```python
LLMClientBase(
    api_key: str,
    api_base: str,
    model: str,
    retry_config: RetryConfig | None = None
)
```

**Sources:** [mini_agent/llm/base.py:17-38]()

### Abstract Methods

Subclasses must implement the following methods:

| Method | Purpose |
|--------|---------|
| `generate()` | Main entry point orchestrating the request flow |
| `_prepare_request()` | Prepare all request parameters for the API |
| `_convert_messages()` | Convert internal `Message` objects to provider-specific format |

**Sources:** [mini_agent/llm/base.py:40-84]()

## AnthropicClient

The `AnthropicClient` implements the Anthropic protocol using the official `anthropic.AsyncAnthropic` SDK.

### Constructor

```python
AnthropicClient(
    api_key: str,
    api_base: str = "https://api.minimaxi.com/anthropic",
    model: str = "MiniMax-M2.5",
    retry_config: RetryConfig | None = None
)
```

**Sources:** [mini_agent/llm/anthropic_client.py:24-46]()

### Message Conversion

**Message Format Mapping**

```mermaid
flowchart LR
    subgraph Internal["Internal Message Format"]
        ISystem["role: system<br/>content: str"]
        IUser["role: user<br/>content: str"]
        IAssistant["role: assistant<br/>content: str<br/>thinking: str<br/>tool_calls: list"]
        ITool["role: tool<br/>tool_call_id: str<br/>content: str"]
    end
    
    subgraph Anthropic["Anthropic API Format"]
        ASystem["system parameter<br/>(separate)"]
        AUser["role: user<br/>content: str"]
        AAssistant["role: assistant<br/>content: [<br/>  {type: thinking},<br/>  {type: text},<br/>  {type: tool_use}<br/>]"]
        AToolResult["role: user<br/>content: [<br/>  {type: tool_result}<br/>]"]
    end
    
    ISystem --> ASystem
    IUser --> AUser
    IAssistant --> AAssistant
    ITool --> AToolResult
```

**Sources:** [mini_agent/llm/anthropic_client.py:114-178]()

### Key Features

#### System Message Handling

System messages are extracted and passed as a separate `system` parameter to the Anthropic API via `_make_api_request`.

**Sources:** [mini_agent/llm/anthropic_client.py:73-74](), [mini_agent/llm/anthropic_client.py:127-129]()

#### Extended Thinking Content

The client supports Anthropic's `thinking` content blocks. When present in a `Message`, the thinking content is added as a content block with `type: "thinking"`.

**Sources:** [mini_agent/llm/anthropic_client.py:139-140]()

#### Tool Result Handling

Tool results (internal `role: "tool"`) are converted to user messages with `tool_result` content blocks containing the `tool_use_id`.

**Sources:** [mini_agent/llm/anthropic_client.py:163-176]()

### Tool Schema Conversion

The `_convert_tools` method handles conversion to Anthropic's `input_schema` format. It supports dicts or objects with a `to_schema()` method.

**Sources:** [mini_agent/llm/anthropic_client.py:83-112]()

## OpenAIClient

The `OpenAIClient` implements the OpenAI protocol using the official `openai.AsyncOpenAI` SDK with support for reasoning content via `reasoning_split`.

### Constructor

```python
OpenAIClient(
    api_key: str,
    api_base: str = "https://api.minimaxi.com/v1",
    model: str = "MiniMax-M2.5",
    retry_config: RetryConfig | None = None
)
```

**Sources:** [mini_agent/llm/openai_client.py:25-46]()

### Message Conversion

**Message Format Mapping**

```mermaid
flowchart LR
    subgraph Internal["Internal Message Format"]
        ISystem["role: system<br/>content: str"]
        IUser["role: user<br/>content: str"]
        IAssistant["role: assistant<br/>content: str<br/>thinking: str<br/>tool_calls: list"]
        ITool["role: tool<br/>tool_call_id: str<br/>content: str"]
    end
    
    subgraph OpenAI["OpenAI API Format"]
        OSystem["role: system<br/>content: str"]
        OUser["role: user<br/>content: str"]
        OAssistant["role: assistant<br/>content: str<br/>tool_calls: [...]<br/>reasoning_details: [...]"]
        OTool["role: tool<br/>tool_call_id: str<br/>content: str"]
    end
    
    ISystem --> OSystem
    IUser --> OUser
    IAssistant --> OAssistant
    ITool --> OTool
```

**Sources:** [mini_agent/llm/openai_client.py:114-180]()

### Key Features

#### Reasoning Split Support

The client enables `reasoning_split=True` in the request's `extra_body` parameter to separate thinking content.

**Sources:** [mini_agent/llm/openai_client.py:65-70]()

#### Reasoning Details Preservation

**Critical:** When thinking content is present, it must be preserved in the message history using `reasoning_details`. This is essential for Interleaved Thinking to work correctly.

```python
if msg.thinking:
    assistant_msg["reasoning_details"] = [{"text": msg.thinking}]
```

**Sources:** [mini_agent/llm/openai_client.py:160-167]()

### Tool Schema Conversion

The `_convert_tools` method handles conversion to OpenAI's `function` format. It supports dicts (converting Anthropic `input_schema` to OpenAI `parameters` if needed) or objects with a `to_openai_schema()` method.

**Sources:** [mini_agent/llm/openai_client.py:80-112]()

## Comparison Table

| Feature | AnthropicClient | OpenAIClient |
|---------|----------------|--------------|
| System message location | Separate `system` parameter | In messages array |
| Thinking content format | Content blocks: `{type: "thinking"}` | `reasoning_details` array |
| Tool call arguments | Dict object | JSON string |
| Tool result role | User with `tool_result` content | Tool role |
| SDK dependency | `anthropic` | `openai` |
| Default endpoint | `/anthropic` | `/v1` |
| Reasoning split | Native support | Requires `reasoning_split=True` flag |

**Sources:** [mini_agent/llm/anthropic_client.py:1-178](), [mini_agent/llm/openai_client.py:1-180]()

---

# Page: Schema Classes

# Schema Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/schema/__init__.py](mini_agent/schema/__init__.py)
- [mini_agent/schema/schema.py](mini_agent/schema/schema.py)

</details>



This document provides technical reference for the core schema classes in Mini Agent. These [Pydantic](https://docs.pydantic.dev/) models define the data structures used throughout the system for representing messages, LLM responses, tool calls, and related metadata.

For information about how messages flow through the agent execution loop, see [Agent Execution Loop](#4.1). For details on the message system's role in conversation management, see [Message System](#4.2). For LLM client implementations that produce these schemas, see [LLM Client Classes](#10.2).

## Schema Module Overview

All schema classes are defined in [mini_agent/schema/schema.py:1-56]() and exported via [mini_agent/schema/__init__.py:1-20](). The module provides six primary classes:

| Class | Purpose |
|-------|---------|
| `LLMProvider` | Enum defining supported LLM provider types |
| `Message` | Represents a single message in the conversation history |
| `FunctionCall` | Encapsulates a function/tool invocation with arguments |
| `ToolCall` | Wraps a `FunctionCall` with ID and type metadata |
| `LLMResponse` | Represents the complete response from an LLM API call |
| `TokenUsage` | Tracks token consumption statistics |

### Schema Relationships

The following diagram illustrates how the core schema classes interact within the system, bridging the "Natural Language Space" (User/System messages) to the "Code Entity Space" (ToolCalls/FunctionCalls).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Message["class Message"]
        LLMResponse["class LLMResponse"]
    end

    subgraph "Code Entity Space"
        ToolCall["class ToolCall"]
        FunctionCall["class FunctionCall"]
        TokenUsage["class TokenUsage"]
        LLMProvider["enum LLMProvider"]
    end
    
    Message -->|"contains 0..n"| ToolCall
    LLMResponse -->|"contains 0..n"| ToolCall
    LLMResponse -->|"contains 1"| TokenUsage
    ToolCall -->|"contains 1"| FunctionCall
    
    Agent["class Agent"] -->|"sends List[Message]"| LLMClientBase["class LLMClientBase"]
    LLMClientBase -->|"returns"| LLMResponse
    LLMClientBase -->|"uses"| LLMProvider
```

Sources: [mini_agent/schema/schema.py:1-56](), [mini_agent/schema/__init__.py:1-20]()

## LLMProvider

The `LLMProvider` enum defines the supported LLM provider types. It is a string-based enum that inherits from both `str` and `Enum`.

```python
class LLMProvider(str, Enum):
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
```

| Value | String Representation | Usage |
|-------|----------------------|-------|
| `LLMProvider.ANTHROPIC` | `"anthropic"` | Routes requests to Anthropic-compatible endpoint |
| `LLMProvider.OPENAI` | `"openai"` | Routes requests to OpenAI-compatible endpoint |

This enum is used by the LLM client wrapper to select the appropriate provider implementation and format requests accordingly. Both providers route to MiniMax's unified API but use different protocol formats.

Sources: [mini_agent/schema/schema.py:7-11]()

## Message

The `Message` class represents a single message in the conversation history. It supports all message roles defined by the LLM APIs and handles both simple text content and complex multi-part content.

### Message Fields

| Field | Type | Description |
|-------|------|-------------|
| `role` | `str` | Message role: `"system"`, `"user"`, `"assistant"`, or `"tool"` |
| `content` | `str \| list[dict[str, Any]]` | Message content (text string or structured content blocks) |
| `thinking` | `str \| None` | Extended thinking content for assistant messages (default: `None`) |
| `tool_calls` | `list[ToolCall] \| None` | Tool invocations requested by assistant (default: `None`) |
| `tool_call_id` | `str \| None` | ID linking tool role messages to their invocation (default: `None`) |
| `name` | `str \| None` | Tool name for tool role messages (default: `None`) |

### Message Role Flow

The following diagram maps the transition from natural language instructions to code-driven tool execution.

```mermaid
graph LR
    subgraph "Natural Language Input"
        System["role: 'system'<br/>System Prompt"]
        User["role: 'user'<br/>User Task"]
    end
    
    subgraph "Model Logic"
        Assistant["role: 'assistant'<br/>content: 'Thinking...'<br/>tool_calls: List[ToolCall]"]
    end

    subgraph "Code Execution"
        Tool["role: 'tool'<br/>tool_call_id: str<br/>content: ToolResult.content"]
    end
    
    System -.-> Assistant
    User --> Assistant
    Assistant --> Tool
    Tool --> Assistant
```

### Content Types

The `content` field can be either:

1. **Simple String**: Plain text message content [mini_agent/schema/schema.py:33]().
2. **Structured Content Blocks**: List of dictionaries for multi-modal or structured content [mini_agent/schema/schema.py:33]().

### Thinking Field

The `thinking` field stores extended reasoning content when using models with reasoning capabilities (e.g., OpenAI's o1 models or Anthropic's thinking blocks). This separates the model's internal reasoning from its final response [mini_agent/schema/schema.py:34]().

Sources: [mini_agent/schema/schema.py:29-37]()

## ToolCall and FunctionCall

Tool invocations use a two-level structure: `ToolCall` wraps `FunctionCall` with metadata required by LLM APIs.

### FunctionCall

Represents the actual function/tool invocation details [mini_agent/schema/schema.py:14-19]().

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Name of the function/tool to execute |
| `arguments` | `dict[str, Any]` | Function arguments as key-value pairs |

### ToolCall

Wraps a `FunctionCall` with protocol-required metadata [mini_agent/schema/schema.py:21-26]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Unique identifier for this tool call |
| `type` | `str` | Call type (usually `"function"`) |
| `function` | `FunctionCall` | The actual function call details |

### Tool Call Structure

```mermaid
graph TD
    subgraph "ToolCall Structure"
        TC["class ToolCall"]
        ID["id: str"]
        TYPE["type: str"]
        FC_REF["function: FunctionCall"]
    end
    
    subgraph "FunctionCall Structure"
        FC["class FunctionCall"]
        FC_NAME["name: str"]
        FC_ARGS["arguments: dict"]
    end
    
    TC --> ID
    TC --> TYPE
    TC --> FC_REF
    FC_REF --> FC
    FC --> FC_NAME
    FC --> FC_ARGS
```

The `id` field is used to link tool result messages back to their invocation. When the agent executes a tool, it creates a `Message` with `role="tool"`, `tool_call_id=<id>`, and `content=<result>` [mini_agent/schema/schema.py:36-37]().

Sources: [mini_agent/schema/schema.py:14-26]()

## LLMResponse

The `LLMResponse` class represents the complete response from an LLM API call. It encapsulates both the response content and metadata about the call [mini_agent/schema/schema.py:48-56]().

### LLMResponse Fields

| Field | Type | Description |
|-------|------|-------------|
| `content` | `str` | The text response from the model |
| `thinking` | `str \| None` | Extended thinking/reasoning content |
| `tool_calls` | `list[ToolCall] \| None` | Tool calls requested by the model |
| `finish_reason` | `str` | Why the model stopped generating (e.g., `"stop"`, `"tool_calls"`) |
| `usage` | `TokenUsage \| None` | Token consumption statistics |

Sources: [mini_agent/schema/schema.py:48-56]()

## TokenUsage

The `TokenUsage` class tracks token consumption statistics from LLM API responses [mini_agent/schema/schema.py:40-45]().

### TokenUsage Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `prompt_tokens` | `int` | `0` | Tokens in the input prompt |
| `completion_tokens` | `int` | `0` | Tokens in the generated completion |
| `total_tokens` | `int` | `0` | Sum of prompt and completion tokens |

The agent uses this data to manage the context window and trigger summarization via `_summarize_messages` in the `Agent` class when thresholds are reached.

Sources: [mini_agent/schema/schema.py:40-45]()

---

# Page: Tool Base Classes

# Tool Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/logger.py](mini_agent/logger.py)
- [mini_agent/tools/__init__.py](mini_agent/tools/__init__.py)
- [mini_agent/tools/base.py](mini_agent/tools/base.py)
- [tests/test_bash_tool.py](tests/test_bash_tool.py)

</details>



This page provides technical reference documentation for the `Tool` base class and `ToolResult` data structure, which form the foundation of Mini Agent's extensible tool system. These base classes define the interface that all tools must implement, whether they are basic built-in tools, MCP-wrapped tools, or Claude Skills.

**Scope**: This document covers the abstract base classes, their required properties and methods, schema conversion mechanisms, and the integration contract between tools and the agent execution loop.

---

## Tool Base Class

The `Tool` class is an abstract base class that defines the interface all tools must implement. It provides a unified contract for tool definition, parameter validation, execution, and schema conversion across different LLM providers (Anthropic and OpenAI).

**Location**: [mini_agent/tools/base.py:16-55]()

### Class Structure

```mermaid
classDiagram
    class Tool {
        <<abstract>>
        +name: str
        +description: str
        +parameters: Dict[str, Any]
        +execute(*args, **kwargs) ToolResult
        +to_schema() Dict
        +to_openai_schema() Dict
    }
    
    class ToolResult {
        +success: bool
        +content: str
        +error: Optional[str]
    }
    
    class ReadTool {
        +name: "read"
        +execute(path: str) ToolResult
    }
    
    class WriteTool {
        +name: "write"
        +execute(path: str, content: str) ToolResult
    }
    
    class BashTool {
        +name: "bash"
        +execute(command: str, run_in_background: bool) ToolResult
    }
    
    class SessionNoteTool {
        +name: "session_note"
        +execute(action: str, **kwargs) ToolResult
    }
    
    Tool <|-- ReadTool
    Tool <|-- WriteTool
    Tool <|-- BashTool
    Tool <|-- SessionNoteTool
    Tool ..> ToolResult : returns
```

**Sources**: [mini_agent/tools/base.py:8-55](), [mini_agent/tools/__init__.py:1-17]()

---

## Required Properties

All `Tool` subclasses must implement the following abstract properties:

### name
**Type**: `str`  
**Purpose**: Unique identifier for the tool used by the LLM to reference it in tool calls.  
**Implementation**: [mini_agent/tools/base.py:19-22]()

### description
**Type**: `str`  
**Purpose**: Human-readable description that helps the LLM understand when and how to use the tool.  
**Implementation**: [mini_agent/tools/base.py:24-27]()

### parameters
**Type**: `dict[str, Any]`  
**Purpose**: JSON Schema definition of the tool's parameters.  
**Implementation**: [mini_agent/tools/base.py:29-32]()

---

## Required Methods

### execute
**Signature**: `async def execute(self, *args, **kwargs) -> ToolResult`  
**Purpose**: Implements the core logic of the tool. Called by the agent when the LLM requests this tool.  
**Returns**: `ToolResult` object indicating success or failure.  
**Implementation**: [mini_agent/tools/base.py:34-36]()

---

## Schema Conversion Methods

The `Tool` base class provides methods to convert tool definitions into provider-specific formats. These methods are typically not overridden by subclasses.

### to_schema
**Signature**: `def to_schema(self) -> dict[str, Any]`  
**Purpose**: Converts the tool definition to Anthropic's tool schema format.  
**Logic**: Returns a dictionary containing `name`, `description`, and `input_schema` (mapped from `self.parameters`).  
**Implementation**: [mini_agent/tools/base.py:38-44]()

### to_openai_schema
**Signature**: `def to_openai_schema(self) -> dict[str, Any]`  
**Purpose**: Converts the tool definition to OpenAI's function calling format.  
**Logic**: Returns a dictionary with `type: "function"` and a `function` object containing `name`, `description`, and `parameters`.  
**Implementation**: [mini_agent/tools/base.py:46-55]()

---

## Tool Schema Conversion Flow

The following diagram illustrates how a `Tool` instance is transformed into the specific format required by the LLM provider during a request.

```mermaid
flowchart TD
    ToolInstance["Tool Instance<br/>(e.g., BashTool)"]
    Agent["Agent Class<br/>self.tools: list[Tool]"]
    LLMClient["LLMClient.generate()"]
    ProviderCheck{"Provider Type?"}
    AnthropicConvert["tool.to_schema()"]
    OpenAIConvert["tool.to_openai_schema()"]
    AnthropicAPI["Anthropic Messages API<br/>tools: [...]"]
    OpenAIAPI["OpenAI Chat API<br/>tools: [type: function, ...]"]
    
    ToolInstance --> Agent
    Agent --> LLMClient
    LLMClient --> ProviderCheck
    
    ProviderCheck -->|"ANTHROPIC"| AnthropicConvert
    ProviderCheck -->|"OPENAI"| OpenAIConvert
    
    AnthropicConvert --> AnthropicAPI
    OpenAIConvert --> OpenAIAPI
```

**Sources**: [mini_agent/tools/base.py:38-55](), [mini_agent/logger.py:43-83]()

---

## ToolResult Class

The `ToolResult` class is a Pydantic `BaseModel` that standardizes the return value from tool execution.

**Location**: [mini_agent/tools/base.py:8-13]()

### Fields
| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `success` | `bool` | N/A | Whether the tool execution succeeded. |
| `content` | `str` | `""` | The primary output of the tool (stdout or success message). |
| `error` | `str \| None` | `None` | Detailed error information (stderr or exception trace). |

### Integration with Logging
The `AgentLogger` captures these fields to record the tool's performance in the session logs.

```mermaid
flowchart LR
    ToolExec["Tool.execute()"]
    TResult["ToolResult Instance"]
    Logger["AgentLogger.log_tool_result()"]
    LogFile["~/.mini-agent/log/*.log"]

    ToolExec --> TResult
    TResult -->|success, content, error| Logger
    Logger --> LogFile
```

**Sources**: [mini_agent/tools/base.py:8-13](), [mini_agent/logger.py:122-157]()

---

## Implementation Example: BashTool Integration

The `BashTool` demonstrates how the base class is extended for real-world functionality, including handling foreground and background processes.

| Feature | Implementation Detail | Source |
|---------|-----------------------|--------|
| **Execution** | Uses `asyncio.create_subprocess_shell` | [tests/test_bash_tool.py:11-22]() |
| **Success Handling** | Returns `success=True` and `stdout` in `content` | [tests/test_bash_tool.py:18-21]() |
| **Failure Handling** | Returns `success=False` and `stderr` in `error` | [tests/test_bash_tool.py:45-50]() |
| **Background Tasks** | Returns a `bash_id` for process tracking | [tests/test_bash_tool.py:73-82]() |

**Sources**: [tests/test_bash_tool.py:1-230]()

---

## Tool Registration Pattern

Tools are typically instantiated and passed to the `Agent` or `LLMClient` as a list.

1.  **Define**: Create a class inheriting from `Tool`.
2.  **Instantiate**: Create instances of required tools (e.g., `ReadTool`, `WriteTool`).
3.  **Register**: Pass the list of instances to the `Agent` constructor.
4.  **Logging**: The `AgentLogger` tracks which tools were available during a request by recording their names.

**Sources**: [mini_agent/logger.py:75-78](), [mini_agent/tools/__init__.py:8-17]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/logger.py](mini_agent/logger.py)
- [mini_agent/tools/base.py](mini_agent/tools/base.py)
- [mini_agent/utils/__init__.py](mini_agent/utils/__init__.py)
- [mini_agent/utils/terminal_utils.py](mini_agent/utils/terminal_utils.py)
- [tests/test_bash_tool.py](tests/test_bash_tool.py)
- [tests/test_terminal_utils.py](tests/test_terminal_utils.py)

</details>



This page documents utility functions and classes that provide terminal display formatting, CLI output helpers, and session logging capabilities. These utilities are used throughout Mini Agent to ensure proper text alignment, formatting across different terminal types, and persistent recording of agent interactions.

---

## Overview

Mini Agent provides three categories of utility functions:

1.  **Terminal Display Utilities** (`mini_agent/utils/terminal_utils.py`) - Low-level functions for calculating display width and formatting text with proper handling of ANSI codes, emoji, and wide characters [mini_agent/utils/terminal_utils.py:1-5]().
2.  **Agent Logger** (`mini_agent/logger.py`) - A session logging utility responsible for recording LLM requests, responses, and tool execution results to the local filesystem [mini_agent/logger.py:11-17]().
3.  **CLI Display Functions** (`mini_agent/cli.py`) - High-level functions for formatting interactive CLI output including banners, help text, session info, and statistics.

Sources: [mini_agent/utils/terminal_utils.py:1-5](), [mini_agent/logger.py:11-17](), [mini_agent/cli.py:1-20]()

---

## Terminal Display Utilities

These functions solve the challenge of proper text alignment when terminal output contains ANSI escape codes (colors), emoji (2 columns), East Asian characters (2 columns), and combining characters (0 columns).

### calculate_display_width()

Calculates the visible width of text in terminal columns.

**Function Signature:**
`def calculate_display_width(text: str) -> int` [mini_agent/utils/terminal_utils.py:18-18]()

**Implementation Details:**
1.  **Remove ANSI codes**: Uses regex `\x1b\[[0-9;]*m` to strip color/formatting codes [mini_agent/utils/terminal_utils.py:11-11](), [mini_agent/utils/terminal_utils.py:45-45]().
2.  **Skip combining characters**: Checks `unicodedata.combining()` for zero-width marks [mini_agent/utils/terminal_utils.py:50-51]().
3.  **Detect emoji**: Characters in range `0x1F300` to `0x1FAFF` count as 2 columns [mini_agent/utils/terminal_utils.py:56-58]().
4.  **Check East Asian Width**: Characters with `unicodedata.east_asian_width()` of "W" (Wide) or "F" (Fullwidth) count as 2 columns [mini_agent/utils/terminal_utils.py:62-64]().

Sources: [mini_agent/utils/terminal_utils.py:18-68](), [tests/test_terminal_utils.py:12-64]()

### truncate_with_ellipsis()

Truncates text to fit within a maximum display width, adding an ellipsis.

**Function Signature:**
`def truncate_with_ellipsis(text: str, max_width: int, ellipsis: str = "…") -> str` [mini_agent/utils/terminal_utils.py:71-71]()

**Behavior:**
- Returns original text if it fits within `max_width` [mini_agent/utils/terminal_utils.py:94-95]().
- Removes ANSI codes during truncation to ensure width accuracy [mini_agent/utils/terminal_utils.py:98-98]().
- Calculates truncation point character-by-character to respect wide character boundaries [mini_agent/utils/terminal_utils.py:110-115]().

Sources: [mini_agent/utils/terminal_utils.py:71-117](), [tests/test_terminal_utils.py:66-112]()

### pad_to_width()

Pads text to reach a target width with configurable alignment (`left`, `right`, or `center`) [mini_agent/utils/terminal_utils.py:120-120]().

Sources: [mini_agent/utils/terminal_utils.py:120-157](), [tests/test_terminal_utils.py:114-173]()

---

## Agent Logger

The `AgentLogger` class records the complete interaction process of an agent session into log files stored in `~/.mini-agent/log/` [mini_agent/logger.py:11-26]().

### Logging Workflow

```mermaid
sequenceDiagram
    participant A as Agent Loop
    participant L as AgentLogger
    participant FS as Filesystem (~/.mini-agent/log/)

    A->>L: start_new_run()
    L->>FS: Create agent_run_YYYYMMDD_HHMMSS.log
    
    loop Each Step
        A->>L: log_request(messages, tools)
        L->>FS: Append formatted JSON request
        
        A->>L: log_response(content, thinking, tool_calls)
        L->>FS: Append formatted JSON response
        
        opt Tool Execution
            A->>L: log_tool_result(name, args, success, ...)
            L->>FS: Append tool result data
        end
    end
```

### Key Methods

| Method | Purpose | Data Logged |
| :--- | :--- | :--- |
| `start_new_run()` | Initializes a new log file with a timestamped header [mini_agent/logger.py:30-41](). | Timestamp, Header |
| `log_request()` | Records the messages and tool definitions sent to the LLM [mini_agent/logger.py:43-83](). | Roles, Content, Thinking blocks, Tool names |
| `log_response()` | Records the LLM's output, including internal reasoning and tool calls [mini_agent/logger.py:85-120](). | Content, Thinking, ToolCalls, Finish Reason |
| `log_tool_result()` | Records the outcome of a tool execution [mini_agent/logger.py:122-157](). | Tool name, Arguments, Success status, Result/Error |

Sources: [mini_agent/logger.py:11-179]()

---

## CLI Display Functions

### Terminal Display Width Calculation Flow

```mermaid
flowchart TD
    Input["Input Text<br/>(may contain ANSI, emoji, wide chars)"]
    
    RemoveANSI["Remove ANSI Escape Codes<br/>mini_agent/utils/terminal_utils.py<br/>ANSI_ESCAPE_RE.sub"]
    
    IterChars["Iterate Through<br/>Each Character"]
    
    CheckCombining{"unicodedata.combining()?"}
    Skip["Skip<br/>(width += 0)"]
    
    CheckEmoji{"Is Emoji Range?<br/>(0x1F300-0x1FAFF)"}
    AddTwo1["Add 2 Columns<br/>(width += 2)"]
    
    CheckEAW{"unicodedata.east_asian_width()<br/>= 'W' or 'F'?"}
    AddTwo2["Add 2 Columns<br/>(width += 2)"]
    
    AddOne["Add 1 Column<br/>(width += 1)"]
    
    MoreChars{"More<br/>Characters?"}
    
    ReturnWidth["Return Total Width"]
    
    Input --> RemoveANSI
    RemoveANSI --> IterChars
    IterChars --> CheckCombining
    CheckCombining -->|Yes| Skip
    CheckCombining -->|No| CheckEmoji
    CheckEmoji -->|Yes| AddTwo1
    CheckEmoji -->|No| CheckEAW
    CheckEAW -->|Yes| AddTwo2
    CheckEAW -->|No| AddOne
    
    Skip --> MoreChars
    AddTwo1 --> MoreChars
    AddTwo2 --> MoreChars
    AddOne --> MoreChars
    
    MoreChars -->|Yes| IterChars
    MoreChars -->|No| ReturnWidth
```

Sources: [mini_agent/utils/terminal_utils.py:18-68]()

### Formatting Helpers

*   **`print_banner()`**: Prints the welcome banner centered within a fixed-width box [mini_agent/cli.py:171-188]().
*   **`print_session_info()`**: Displays model, workspace, and history stats in a formatted box [mini_agent/cli.py:223-258]().
*   **`print_stats()`**: Summarizes session duration, message counts, and token usage [mini_agent/cli.py:261-282]().
*   **`Colors` Class**: Provides ANSI escape constants (e.g., `GREEN`, `RED`, `BOLD`) for colorized output [mini_agent/cli.py:44-76]().

Sources: [mini_agent/cli.py:44-282]()

---

## Log Management Functions

Mini Agent provides CLI commands to manage the logs generated by `AgentLogger`.

*   **`get_log_directory()`**: Returns the default log path `~/.mini-agent/log` [mini_agent/cli.py:78-80]().
*   **`show_log_directory()`**: Lists the 10 most recent log files and optionally opens the system file manager (macOS `open`, Windows `explorer`, Linux `xdg-open`) [mini_agent/cli.py:83-143]().
*   **`read_log_file()`**: Reads and prints the content of a specific log file to the terminal [mini_agent/cli.py:145-168]().

### Log Management Flow

```mermaid
flowchart TD
    User["User Interaction"]
    CLI["mini_agent/cli.py"]
    Logger["mini_agent/logger.py<br/>AgentLogger"]
    Filesystem["~/.mini-agent/log/"]

    User -- "/log" --> CLI
    CLI -- "show_log_directory()" --> Filesystem
    
    User -- "Run Task" --> Logger
    Logger -- "_write_log()" --> Filesystem
    
    User -- "/log <file>" --> CLI
    CLI -- "read_log_file()" --> Filesystem
```

Sources: [mini_agent/cli.py:78-168](), [mini_agent/logger.py:159-175]()

---

## Integration with Agent Execution

Utility functions are used throughout the agent execution lifecycle:

1.  **Startup**: `print_banner()` and `print_session_info()` initialize the UI [mini_agent/cli.py:614-615]().
2.  **Execution Loop**: `AgentLogger` records every LLM call and tool execution [mini_agent/agent.py:150-200]().
3.  **UI Updates**: `calculate_display_width()` ensures progress bars and step headers align correctly [tests/test_terminal_utils.py:178-186]().
4.  **Shutdown**: `print_stats()` provides a final summary of the session [mini_agent/cli.py:719-721]().

Sources: [mini_agent/cli.py:171-721](), [mini_agent/utils/terminal_utils.py:18-157](), [mini_agent/logger.py:11-179]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mini_agent/agent.py](mini_agent/agent.py)
- [mini_agent/config/config-example.yaml](mini_agent/config/config-example.yaml)
- [mini_agent/llm/anthropic_client.py](mini_agent/llm/anthropic_client.py)
- [mini_agent/tools/mcp_loader.py](mini_agent/tools/mcp_loader.py)
- [mini_agent/tools/skill_loader.py](mini_agent/tools/skill_loader.py)
- [tests/test_markdown_links.py](tests/test_markdown_links.py)
- [tests/test_mcp.py](tests/test_mcp.py)
- [tests/test_skill_loader.py](tests/test_skill_loader.py)

</details>



This glossary defines technical terms, domain concepts, and codebase-specific jargon used within the Mini Agent project. It serves as a reference for onboarding engineers to understand the mapping between high-level agentic concepts and their concrete implementations.

## Core Concepts

### Agent Execution Loop
The iterative process where the agent perceives the current state (message history), reasons about the next action, executes tools, and processes results until a task is completed or a limit is reached [mini_agent/agent.py:45-56]().

### Interleaved Thinking
A capability of the MiniMax M2.5 model where reasoning ("thinking") is produced alongside or before tool calls and final responses. The codebase captures this in the `thinking` field of the `Message` object [mini_agent/schema.py:38-55]() and handles it specifically in the Anthropic client [mini_agent/llm/anthropic_client.py:134-158]().

### Context Management & Summarization
The mechanism for handling LLM context limits. When the estimated token count (calculated via `tiktoken`) exceeds a threshold, the agent performs an internal "Execution Summary" [mini_agent/agent.py:180-192](). This replaces intermediate tool-call chains with a concise summary while preserving user intent and the current system state [mini_agent/agent.py:228-255]().

### Progressive Disclosure
A design pattern used in the **Claude Skills** system. Instead of loading all skill documentation into the system prompt at once, the agent is first given a "Metadata Prompt" containing only skill names and descriptions [mini_agent/tools/skill_loader.py:168-186](). The full skill content is disclosed only when the agent explicitly requests to read the skill's documentation or files [mini_agent/tools/skill_loader.py:119-132]().

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ACP** | Agent Communication Protocol. A server implementation for integrating the agent with external editors like Zed or VS Code. | `mini_agent/acp/server.py` |
| **MCP** | Model Context Protocol. A standard for connecting LLMs to external data sources and tools via various transports (STDIO, SSE, HTTP). | [mini_agent/tools/mcp_loader.py:122-140]() |
| **Session Note** | A persistent memory tool that allows the agent to write and read "notes" that persist across different execution turns. | `mini_agent/tools/note_tool.py` |
| **Tool Schema** | The JSON-schema representation of a tool's parameters, required for the LLM to understand how to call it. | [mini_agent/tools/base.py:27-45]() |
| **Thinking Block** | A specific content type in the Anthropic protocol (and MiniMax M2.5) used for chain-of-thought reasoning. | [mini_agent/llm/anthropic_client.py:138-140]() |
| **Workspace** | The root directory where the agent is allowed to perform file operations and execute bash commands. | [mini_agent/agent.py:68-71]() |

---

## Domain Entity Mapping

The following diagram bridges the gap between natural language concepts used in documentation and the actual class entities in the code.

**System Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent"]
        B["Brain (LLM)"]
        C["Memory"]
        D["Capabilities"]
    end

    subgraph "Code Entity Space"
        A1["class Agent"]
        B1["class LLMClient"]
        B2["class AnthropicClient"]
        C1["class Message (History)"]
        C2["class SessionNoteTool"]
        D1["class Tool"]
        D2["class Skill"]
    end

    A --- A1
    B --- B1
    B1 --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2
```
Sources: [mini_agent/agent.py:45-56](), [mini_agent/llm/base.py:15-30](), [mini_agent/schema.py:38-55](), [mini_agent/tools/base.py:48-60](), [mini_agent/tools/skill_loader.py:16-25]()

---

## Tooling & Integration Logic

The tool system is bifurcated into native Python tools, MCP-hosted tools, and Markdown-defined "Skills".

**Tool Execution Flow**
```mermaid
sequenceDiagram
    participant AG as "Agent (agent.py)"
    participant LC as "LLMClient (anthropic_client.py)"
    participant TM as "Tool Map (dict[str, Tool])"
    participant MCP as "MCPServerConnection (mcp_loader.py)"

    AG->>LC: "generate(messages, tools)"
    LC-->>AG: "LLMResponse (with ToolCall)"
    AG->>TM: "Lookup tool by name"
    alt "Is Native Tool"
        AG->>TM: "execute(**kwargs)"
    else "Is MCP Tool"
        AG->>MCP: "session.call_tool(name, arguments)"
    end
    TM-->>AG: "ToolResult"
    AG->>AG: "Append ToolResult to messages"
```
Sources: [mini_agent/agent.py:330-365](), [mini_agent/llm/anthropic_client.py:202-225](), [mini_agent/tools/mcp_loader.py:89-110](), [mini_agent/tools/base.py:62-75]()

---

## Abbreviations

*   **API Base**: The endpoint URL for the LLM provider (e.g., `https://api.minimax.io`) [mini_agent/config/config-example.yaml:20]().
*   **SSE**: Server-Sent Events. One of the transport types supported by the MCP loader for remote tool servers [mini_agent/tools/mcp_loader.py:18-19]().
*   **STDIO**: Standard Input/Output. The default local transport for MCP servers where the agent spawns a child process [mini_agent/tools/mcp_loader.py:180-181]().
*   **YAML Frontmatter**: The configuration block at the top of `SKILL.md` files used to define skill metadata like `name` and `allowed-tools` [mini_agent/tools/skill_loader.py:73-85]().

---
Sources:
- [mini_agent/agent.py:45-255]()
- [mini_agent/llm/anthropic_client.py:134-225]()
- [mini_agent/schema.py:38-55]()
- [mini_agent/tools/base.py:27-75]()
- [mini_agent/tools/mcp_loader.py:18-192]()
- [mini_agent/tools/skill_loader.py:16-190]()
- [mini_agent/config/config-example.yaml:20-25]()