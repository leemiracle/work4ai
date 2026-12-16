<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 9 Development Guide · fetched 2026-12-14 -->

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

