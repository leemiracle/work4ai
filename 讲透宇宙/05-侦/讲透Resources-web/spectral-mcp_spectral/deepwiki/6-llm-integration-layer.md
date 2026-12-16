<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 6 LLM Integration Layer · fetched 2026-11-16 -->

# LLM Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/config.py](cli/commands/config.py)
- [cli/formats/config.py](cli/formats/config.py)
- [cli/helpers/llm/__init__.py](cli/helpers/llm/__init__.py)
- [cli/helpers/llm/_client.py](cli/helpers/llm/_client.py)
- [cli/helpers/llm/_conversation.py](cli/helpers/llm/_conversation.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_schemas.py](tests/helpers/test_schemas.py)

</details>



The LLM Integration Layer provides a unified interface for interacting with Large Language Models throughout the Spectral pipeline. It abstracts provider differences, manages multi-turn conversation state, provides a suite of specialized investigation tools for analyzing network traffic, and tracks execution costs and debug logs.

## System Overview

The integration layer is built on top of `pydantic-ai`, leveraging its agent system for tool calling and structured data extraction. It bridges the gap between raw captured traffic (Code Entity Space) and the high-level reasoning required for analysis (Natural Language Space).

### LLM Architecture Mapping

The following diagram illustrates how the LLM Integration Layer connects high-level concepts to specific code entities.

**LLM System Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt / Analysis Task"]
        B["Assistant Reasoning"]
        C["Structured Analysis Result"]
    end

    subgraph "LLM Integration Layer"
        D["Conversation Class"]
        E["Agent (pydantic_ai)"]
        F["ToolRegistry"]
    end

    subgraph "Code Entity Space"
        G["CaptureBundle (traces, contexts)"]
        H["Investigation Tools (jq, inspect_trace)"]
        I["Provider Clients (Anthropic, OpenAI, etc.)"]
    end

    A --> D
    D --> E
    E --> F
    F --> H
    H --> G
    E --> I
    I --> B
    B --> C
```
Sources: [cli/helpers/llm/_conversation.py:20-57](), [cli/helpers/llm/_conversation.py:78-112]()

## Core Components

### Conversation Engine and Providers
The `Conversation` class is the primary entry point for LLM interactions. It maintains message history for multi-turn dialogues and provides two main execution modes: `ask_text` for free-form responses and `ask_json` for validated Pydantic models. Spectral supports multiple providers including Anthropic, OpenAI, OpenRouter, and Ollama via a unified configuration system.

For details, see [Conversation Engine and Providers](#6.1).

### LLM Investigation Tools
To allow the LLM to reason about captured traffic without overwhelming its context window, Spectral provides a "Tool Registry". These tools allow the agent to query traces using `jq` syntax, inspect specific request/response pairs, and decode encoded data (JWT, Base64).

For details, see [LLM Investigation Tools](#6.2).

### Debugging and Cost Tracking
Every LLM interaction is tracked for both developer visibility and cost management. The `DebugSession` system logs every prompt, tool call, and response to local files. Simultaneously, the `record_usage` system tracks token consumption and estimates costs based on provider-specific pricing.

For details, see [Debug Logging and Cost Tracking](#6.3).

## Data Flow and Dependencies

The LLM layer sits between the **Analysis Pipelines** (Stage 2) and the **Capture Bundles** (Stage 1). It uses `ToolDeps` to inject bundle data into the agent's environment.

**LLM Data Dependency Flow**
```mermaid
graph LR
    subgraph "Storage"
        "Config"["Config (config.json)"]
        "Bundle"["CaptureBundle (.spectral/...)"]
    end

    subgraph "LLM Layer"
        "Conv"["Conversation"]
        "Agent"["pydantic_ai.Agent"]
        "Tools"["make_tools()"]
    end

    subgraph "Output"
        "Log"["Debug Files (.txt)"]
        "Usage"["Usage Summary"]
    end

    "Config" --> "Conv"
    "Bundle" --> "Conv"
    "Conv" --> "Agent"
    "Tools" --> "Agent"
    "Agent" --> "Log"
    "Agent" --> "Usage"
```
Sources: [cli/helpers/llm/_conversation.py:41-54](), [cli/helpers/llm/_conversation.py:113-123](), [cli/formats/config.py:14-21]()

## Key Classes and Functions

| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `Conversation` | [cli/helpers/llm/_conversation.py:20]() | Manages agent state, tools, and message history. |
| `Config` | [cli/formats/config.py:14]() | Pydantic model for provider settings and pricing. |
| `get_or_create_config` | [cli/helpers/llm/_client.py:80]() | Resolves configuration from disk or interactive prompt. |
| `init_debug` | [cli/helpers/llm/_debug.py]() | Initializes the session-based file logging system. |
| `record_usage` | [cli/helpers/llm/_cost.py]() | Aggregates token usage across multiple conversation turns. |
| `ToolDeps` | [cli/helpers/llm/tools.py]() | Container for traces and contexts injected into LLM tools. |

Sources: [cli/helpers/llm/_conversation.py:20-57](), [cli/helpers/llm/_client.py:80-94](), [cli/formats/config.py:14-21]()

---

