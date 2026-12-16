<!-- source: DeepWiki mcp.deepwiki.com · repo allthingsida/idasql · page 5 AI Agent · fetched 2026-11-16 -->

# AI Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/idasql_agent.md](prompts/idasql_agent.md)

</details>



The AI Agent provides a natural language query interface for IDASQL, bridging the gap between conversational intent and structured binary analysis. It translates user questions into SQL queries, executes them against the IDA database via the virtual table system, and explains the results in a conversational format.

This page serves as a high-level overview of the AI agent's architecture and capabilities.

---

## Architecture Overview

The AI Agent system sits between the user interface layer and the SQL execution layer. It leverages `libagents` for LLM provider abstraction and uses an embedded system prompt to provide the model with domain-specific knowledge about IDA Pro and the IDASQL schema.

The following diagram illustrates how the system bridges **Natural Language Space** (user intent) to **Code Entity Space** (SQL tables and IDA structures).

### Agent Translation Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        USER["User Intent<br/>'Find all xrefs to main'"]
        PROMPT["System Prompt<br/>prompts/idasql_agent.md"]
    end
    
    subgraph "Agent Glue (src/common/)"
        SESSION_H["Agent Session Handler<br/>session.cpp"]
        EMBED["Embedded Prompt<br/>idasql_agent_prompt.hpp"]
    end
    
    subgraph "AI Provider (external/libagents)"
        LIBAGENTS["libagents Library"]
        LLM["LLM (Claude/Copilot)"]
    end
    
    subgraph "Code Entity Space (SQL)"
        SQL_Q["Generated SQL<br/>SELECT * FROM xrefs..."]
        IDASQL_S["idasql::Session<br/>src/lib/session.h"]
        VT_XREFS["xrefs Table<br/>src/lib/core/xrefs.h"]
        VT_FUNCS["funcs Table<br/>src/lib/core/funcs.h"]
    end

    USER --> SESSION_H
    PROMPT -- "embedded via script" --> EMBED
    SESSION_H --> EMBED
    SESSION_H --> LIBAGENTS
    LIBAGENTS --> LLM
    LLM -- "returns SQL" --> SESSION_H
    SESSION_H --> IDASQL_S
    IDASQL_S --> VT_XREFS
    IDASQL_S --> VT_FUNCS
```
**Sources:** [README.md:31-38](), [prompts/idasql_agent.md:1-22](), [README.md:311-323]()

---

## Core Capabilities

The AI Agent is designed to handle complex reverse engineering tasks through natural language. It understands the following core concepts:

*   **Address Grounding:** Translates names (e.g., `main`, `DriverEntry`) to `ea_t` using `get_name_ea` logic [prompts/idasql_agent.md:26-34]().
*   **Context Awareness:** Can ingest the current IDA UI state (selections, screen location) via `get_ui_context_json()` [prompts/idasql_agent.md:101-115]().
*   **Decompilation Loop:** Can read pseudocode via `decompile()` and perform mutations (renaming, retyping) by generating `UPDATE` statements for `applied_types` or `ctree_lvars` [prompts/idasql_agent.md:81-98]().
*   **Multi-Database Reasoning:** Orchestrates queries across multiple open databases to compare or transfer annotations [README.md:84-98]().

For detailed configuration of these features, see [Overview & Configuration](#5.1).

---

## Providers & Integration

IDASQL supports multiple LLM backends through a provider-agnostic interface. Users can leverage existing CLI tools for authentication or provide their own API keys.

### Provider Connectivity
```mermaid
graph LR
    subgraph "AI Provider Abstraction"
        direction LR
        P_CLAUDE["Claude Code<br/>(System Auth)"]
        P_COPILOT["GitHub Copilot<br/>(CLI Auth)"]
        P_BYOK["BYOK<br/>(Custom API Key)"]
    end

    subgraph "IDASQL Integration"
        CLI["idasql CLI<br/>src/cli/main.cpp"]
        PLUGIN["idasql_plugin<br/>src/plugin/plugin.cpp"]
        SRV["Remote Server<br/>src/plugin/http_server.cpp"]
    end

    P_CLAUDE --> CLI
    P_COPILOT --> CLI
    P_BYOK --> PLUGIN
    CLI -. "MCP/HTTP" .-> SRV
```

*   **Claude Code:** Deep integration with Claude's tool-calling for autonomous analysis.
*   **GitHub Copilot:** Support for Copilot Extensions and CLI-based reasoning.
*   **BYOK (Bring Your Own Key):** Allows connecting to Anthropic, OpenAI, or local inference servers (Ollama, LM Studio).

For setup instructions for each provider, see [Providers & BYOK](#5.2).

**Sources:** [README.md:126-150](), [README.md:327-361]()

---

## Skill Workflow Pattern

The agent operates through "skills"—predefined sets of capabilities that the LLM can invoke. This is particularly powerful in headless environments where the agent acts as the primary orchestrator.

| Skill Group | Code Entity / Table Focus | Purpose |
| :--- | :--- | :--- |
| **Connect** | `welcome` table | Session bootstrap and routing [README.md:154]() |
| **Disassembly** | `funcs`, `instructions`, `blocks` | Control flow and graph analysis [README.md:155]() |
| **Data** | `strings`, `bytes`, `names` | Data identification and reconstruction [README.md:156]() |
| **Decompiler** | `pseudocode`, `ctree`, `lvars` | C-level reasoning and renaming [README.md:158]() |

To see these skills in action with real-world query translations, see [Example Sessions](#5.3).

---

## Child Pages

*   [Overview & Configuration](#5.1) — Detailed runtime settings, PRAGMA idasql configuration, and agent timeouts.
*   [Providers & BYOK](#5.2) — Technical guide to configuring Claude, Copilot, and custom LLM endpoints.
*   [Example Sessions](#5.3) — A collection of natural language prompts and their corresponding SQL translations for common RE tasks.

---

