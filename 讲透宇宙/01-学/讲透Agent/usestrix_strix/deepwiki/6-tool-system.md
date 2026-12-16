<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 6 Tool System · fetched 2026-11-13 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/tools/__init__.py](strix/tools/__init__.py)
- [strix/tools/todo/__init__.py](strix/tools/todo/__init__.py)

</details>



The tool system provides the interface through which autonomous agents interact with target environments, execute security testing routines, manage persistent state, and coordinate with each other. This page offers a high-level overview of the tool architecture, built-in tool catalog, proxy/browser tooling, and Model Context Protocol (MCP) integrations.

For deep technical details, see the child pages:
- [Tool Execution Architecture](#6.1) — Tool registration, schema coercion, bounded results, `output_store` spilling, nullish handling, and unknown-tool recovery.
- [Available Tools](#6.2) — Catalog of built-in tools: `shell`, `apply_patch`, `agent_browser`, `view_image`, `notes`, `todo`, `thinking`, `coverage`, `threat_model`, `web_search`, `respond`, `finish`, `reporting`, and `load_skill`.
- [HTTP Proxy and Browser Tooling](#6.3) — Caido-backed proxy tools and `caido_api` client, request/response inspection and replay, plus browser/Python exploit tooling skills.
- [MCP Integration](#6.4) — Model Context Protocol support: `mcp-servers.json` config, client/session/registry, supervised sessions, failure handling, and exposing MCP tools to agents.

---

## 6.1 Tool Execution Architecture

The tool execution plumbing transforms raw Python functions and SDK capabilities into structured tools that LLMs can reliably invoke. Handled primarily via `strix/agents/factory.py`, the system implements robust argument coercion for schema mismatches, result bounding to prevent context window overflow, error normalization to catch exceptions without crashing agent loops, and custom output spilling through `output_store` [strix/agents/factory.py:1-154]().

For detailed mechanics on tool registration, schema validation, and execution handling, see [Tool Execution Architecture](#6.1).

### Tool Transformation Flow

```mermaid
---
title: "Tool Transformation Flow"
---
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL["LLM Tool Call Request"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        FUNC["strix/agents/factory.py"]
        COERCE["_coerce_argument"]
        BOUND["_with_bounded_result"]
        ERR["_format_tool_error"]
        AGENT["SandboxAgent Execution"]
    end

    NL --> FUNC
    FUNC --> COERCE
    COERCE --> BOUND
    BOUND --> ERR
    ERR --> AGENT
```
Sources: [strix/agents/factory.py:112-154]()

---

## 6.2 Available Tools

Strix provides a comprehensive catalog of built-in tools organized into functional families. These span administrative orchestration (`create_agent`, `wait_for_agents`), filesystem and shell execution, knowledge management (`notes`, `todo`), reconnaissance (`web_search`, proxy tools), and formal vulnerability reporting (`create_vulnerability_report`) [strix/agents/factory.py:21-72](). Storage layers such as per-run notes and per-agent todos are backed by JSON stores [strix/tools/todo/__init__.py:1-1](), while reasoning primitives provide safe side-effect-free cognitive planning.

For a full reference guide to all built-in capabilities, see [Available Tools](#6.2).

### Tool Catalog Routing

```mermaid
---
title: "Tool Catalog Routing"
---
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        REQ["Agent Tool Invocation"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TODO["strix/tools/todo/__init__.py"]
        FACTORY["strix/agents/factory.py"]
    end

    REQ --> FACTORY
    FACTORY --> TODO
```
Sources: [strix/agents/factory.py:21-72](), [strix/tools/todo/__init__.py:1-1]()

---

## 6.3 HTTP Proxy and Browser Tooling

For web application assessment and dynamic vulnerability verification, Strix integrates proxy and browser capabilities. The proxy tooling relies on Caido-backed backend services and the `caido_api` client for capturing, inspecting, replaying traffic, and defining scope rules [strix/agents/factory.py:42-49](). Alongside browser automation tools (`agent_browser`), these primitives enable agents to interact with running web services, inspect DOM states, capture screenshots (`view_image`), and execute targeted web exploitation scripts.

For details on configuration and usage, see [HTTP Proxy and Browser Tooling](#6.3).

Sources: [strix/agents/factory.py:42-49]()

---

## 6.4 MCP Integration

To extend agent capabilities beyond the core tool catalog, Strix supports the Model Context Protocol (MCP). Configured via `mcp-servers.json`, the MCP subsystem manages client sessions, registries, and supervised execution loops [strix/agents/factory.py:32](). This allows agents to discover and invoke external MCP tools seamlessly while maintaining resilience against failures.

For implementation details and configuration schemas, see [MCP Integration](#6.4).

Sources: [strix/agents/factory.py:32]()

---

## Summary of Key Code Entities

| Symbol | File | Role |
|---|---|---|
| `build_strix_agent` | [strix/agents/factory.py:1]() | Assembles root and child agents with their complete tool suites. |
| `_with_bounded_result` | [strix/agents/factory.py:1]() | Caps tool outputs before they enter agent message histories. |
| `_coerce_argument` | [strix/agents/factory.py:1]() | Handles schema and type coercion for model inputs. |

Sources: [strix/agents/factory.py:1-154](), [strix/tools/__init__.py:1-11]()

---

