<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 9 OpenClaw Integration · fetched 2026-11-19 -->

# OpenClaw Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/README_RU.md](docs/README_RU.md)
- [docs/integration-guide.md](docs/integration-guide.md)
- [researchclaw/cli.py](researchclaw/cli.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)

</details>



## Purpose and Scope

This document covers the integration between AutoResearchClaw and the **OpenClaw** AI assistant platform. It explains how OpenClaw can automatically discover, install, configure, and execute the entire 23-stage research pipeline using natural language commands. This includes the automated setup workflow, the **Agent Client Protocol (ACP)** for persistent sessions, and the typed bridge adapters that connect the pipeline to external capabilities like messaging and web browsing.

For detailed information about the six optional bridge adapters (cron, message, memory, sessions, web_fetch, browser), see [OpenClaw Bridge Adapters](#9.1). For the automated setup workflow specifics, see [Automated Setup Workflow](#9.2).

---

## Overview

OpenClaw integration enables users to launch autonomous research with a single natural language message: "Research [your topic]". OpenClaw reads the project's documentation files to understand its role as a research orchestrator, then automatically handles all setup and execution steps without human intervention [docs/integration-guide.md:3-10]().

The integration consists of three primary components:

1.  **Documentation-based discovery**: OpenClaw reads `RESEARCHCLAW_AGENTS.md` and `README.md` to understand the system architecture [docs/integration-guide.md:38-39]().
2.  **Automated Setup Workflow**: Automated git cloning, dependency installation via `pip install -e .`, and configuration bootstrapping [docs/integration-guide.md:44-51]().
3.  **Bridge Adapters**: A set of typed interfaces in `researchclaw/adapters.py` that allow the pipeline to call OpenClaw tools for web fetching, messaging, and task scheduling [researchclaw/adapters.py:22-45]().

**Sources:** [README.md:10-11](), [docs/integration-guide.md:1-52](), [researchclaw/adapters.py:1-45]()

---

## Integration Architecture

### High-Level Interaction Flow

```mermaid
graph TB
    User["User"]
    NaturalLanguage["Natural Language:<br/>'Research topic X'"]
    OpenClaw["OpenClaw AI Assistant"]
    
    subgraph "Discovery Phase"
        AgentsDef["RESEARCHCLAW_AGENTS.md<br/>(Local Agent Definition)"]
        README["README.md"]
        Skills[".claude/skills/"]
    end
    
    subgraph "Setup Phase"
        GitClone["git clone"]
        VenvCreate["python3 -m venv .venv"]
        PipInstall["pip install -e ."]
        ConfigGen["researchclaw setup / init"]
    end
    
    subgraph "Bridge Interface (researchclaw/adapters.py)"
        AdapterBundle["AdapterBundle"]
        WebFetch["WebFetchAdapter"]
        Message["MessageAdapter"]
        Browser["BrowserAdapter"]
    end
    
    subgraph "Execution Phase"
        Pipeline["23-Stage Pipeline"]
        ACP["ACP Protocol (Claude/Codex/Gemini)"]
    end
    
    User --> NaturalLanguage
    NaturalLanguage --> OpenClaw
    
    OpenClaw --> AgentsDef
    OpenClaw --> README
    OpenClaw --> Skills
    
    AgentsDef --> GitClone
    README --> GitClone
    
    GitClone --> VenvCreate
    VenvCreate --> PipInstall
    PipInstall --> ConfigGen
    
    ConfigGen --> AdapterBundle
    AdapterBundle --> WebFetch
    AdapterBundle --> Message
    AdapterBundle --> Browser
    
    AdapterBundle --> Pipeline
    Pipeline --> ACP
```

**Diagram: OpenClaw Integration Flow from Natural Language to Pipeline Execution**

This diagram illustrates how OpenClaw bootstraps the environment and how the `AdapterBundle` in `researchclaw/adapters.py` serves as the bridge between the pipeline logic and OpenClaw's external capabilities.

**Sources:** [docs/integration-guide.md:27-63](), [researchclaw/adapters.py:121-139](), [README.md:69-70]()

---

## Bridge Adapters and MCP Integration

AutoResearchClaw uses a modular adapter system defined in `researchclaw/adapters.py` to interact with OpenClaw. These adapters can be backed by local stubs or real Model Context Protocol (MCP) tool calls.

### Adapter Types

The system defines six core adapter protocols in the `openclaw_bridge` configuration section [config.researchclaw.example.yaml:29-35]():

| Protocol Class | Method | Purpose |
|----------------|--------|---------|
| `CronAdapter` | `schedule_resume` | Handles long-running task persistence [researchclaw/adapters.py:22-23]() |
| `MessageAdapter` | `notify` | Sends status updates to Discord/Telegram/Lark [researchclaw/adapters.py:26-27]() |
| `MemoryAdapter` | `append` | Persists research context across runs [researchclaw/adapters.py:30-31]() |
| `SessionsAdapter` | `spawn` | Manages parallel execution environments [researchclaw/adapters.py:34-35]() |
| `WebFetchAdapter` | `fetch` | Performs raw HTTP requests for literature [researchclaw/adapters.py:38-39]() |
| `BrowserAdapter` | `open` | Interacts with complex web pages [researchclaw/adapters.py:42-43]() |

### MCP Wiring

When MCP is enabled in the configuration, the `AdapterBundle` automatically wires specific adapters to MCP-backed implementations like `MCPMessageAdapter` and `MCPWebFetchAdapter` [researchclaw/adapters.py:131-139]().

```mermaid
classDiagram
    class AdapterBundle {
        +CronAdapter cron
        +MessageAdapter message
        +WebFetchAdapter web_fetch
        +from_config(config) AdapterBundle
    }
    class MCPMessageAdapter {
        +notify(channel, subject, body)
    }
    class MCPWebFetchAdapter {
        +fetch(url) FetchResponse
    }
    AdapterBundle o-- MCPMessageAdapter : wires if mcp.enabled
    AdapterBundle o-- MCPWebFetchAdapter : wires if mcp.enabled
```

**Diagram: Code Entity Mapping for Adapter Wiring**

**Sources:** [researchclaw/adapters.py:101-139](), [config.researchclaw.example.yaml:29-35]()

---

## Automated Setup Workflow

When OpenClaw receives a research request, it follows a deterministic setup sequence to prepare the `researchclaw` CLI environment [researchclaw/cli.py:1-20]():

1.  **Repository cloning**: `git clone https://github.com/aiming-lab/AutoResearchClaw.git` [docs/integration-guide.md:82]().
2.  **Virtual environment**: `python3 -m venv .venv && source .venv/bin/activate` [docs/integration-guide.md:86-87]().
3.  **Dependency installation**: `pip install -e .` [docs/integration-guide.md:91]().
4.  **Configuration generation**: `researchclaw setup` and `researchclaw init` [README.md:93]().
5.  **OpenCode Installation**: Automated check and installation of `opencode-ai` via `npm` if "Beast Mode" is required [researchclaw/cli.py:50-77]().
6.  **API key setup**: Prompt user or use environment variable (`OPENAI_API_KEY`) [docs/integration-guide.md:48]().
7.  **Pipeline execution**: `researchclaw run --topic "..." --auto-approve` [README.md:93]().

For details, see [Automated Setup Workflow](#9.2).

**Sources:** [README.md:83-97](), [docs/integration-guide.md:32-50](), [researchclaw/cli.py:50-128]()

---

## ACP (Agent Client Protocol) Integration

AutoResearchClaw can use any ACP-compatible coding agent as its LLM backend. This allows the pipeline to delegate complex tasks (like Stage 10 architecture planning or Stage 13 code repair) to external agents like Claude Code or OpenCode [README.md:74-75]().

### Supported ACP Agents
*   **Claude Code**: Optimized for general research orchestration [README.md:74]().
*   **OpenCode**: Used in "Beast Mode" for high-complexity code generation [README.md:79]().
*   **Codex/Gemini/Kimi CLI**: Supported via the universal ACP bridge [README.md:74]().

The `researchclaw run` command can detect these environments and adjust its execution strategy, such as enabling `opencode` for multi-file project generation [researchclaw/cli.py:91-128]().

**Sources:** [README.md:69-82](), [docs/integration-guide.md:184-186](), [researchclaw/cli.py:112-120]()

---

