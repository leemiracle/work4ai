<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 3 User Guide · fetched 2026-12-14 -->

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

