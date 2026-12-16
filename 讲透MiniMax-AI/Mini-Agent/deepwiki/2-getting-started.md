<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 2 Getting Started · fetched 2026-12-14 -->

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

