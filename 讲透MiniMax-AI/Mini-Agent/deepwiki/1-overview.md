<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 1 Overview · fetched 2026-12-14 -->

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

