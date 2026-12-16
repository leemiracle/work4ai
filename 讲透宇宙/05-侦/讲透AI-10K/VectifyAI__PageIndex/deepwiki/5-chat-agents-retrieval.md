<!-- source: DeepWiki mcp.deepwiki.com · repo VectifyAI/PageIndex · page 5 Chat, Agents & Retrieval · fetched 2026-11-19 -->

# Chat, Agents & Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/agent_tools.py](pageindex/agent_tools.py)
- [pageindex/local_chat.py](pageindex/local_chat.py)
- [tests/data/cloud_mcp_contract.json](tests/data/cloud_mcp_contract.json)
- [tests/test_agent_tools.py](tests/test_agent_tools.py)

</details>



PageIndex provides a unified interface for answering questions over structured document trees using LLM agents, chat protocol lanes, Model Context Protocol (MCP) tooling, and native framework integrations. This subsystem bridges natural language queries with precise tree-node navigation and tool execution.

For details, see the child pages:
- [Agent Tools Layer](#5.1) — TOOL_CONTRACT and cloud-MCP parity, tools (`browse_documents`, `get_document`, `get_document_structure`, `get_page_content`, `remove_document`), response envelopes, character budgets, doc scoping, and error codes [pageindex/agent_tools.py:1-21]()
- [Chat Engine & Protocol Lanes](#5.2) — `local_chat.py`: `run_chat_stream`, `run_chat_completions`, `run_responses`, `run_messages`, managed instructions, prompt caching, streaming bridges, and event weaving [pageindex/local_chat.py:1-15]()
- [MCP Bridge & Cloud Tooling](#5.3) — `mcp_bridge.py` JSON-RPC over HTTP, initialize handshake, session IDs, `tools/list` and `tools/call`, SSE parsing, retries, and hosted configurations [pageindex/agent_tools.py:37-38]()
- [Framework Integrations](#5.4) — `pageindex/integrations` adapters for OpenAI Agents SDK, Anthropic SDK, and Claude Agent SDK, alongside `as_openai_tools` and `as_anthropic_tools` helper builders [pageindex/local_chat.py:164-175]()
- [Citations & Grounding](#5.5) — Citation prompt formats, `<cite doc/page/block>` tag parsing, bounding box resolutions, and citation workflows [pageindex/agent_tools.py:1-21]()
- [Metadata Schemas & Folder Libraries](#5.6) — Cloud folders, typed metadata schemas, and agentic metadata retrieval searches [pageindex/agent_tools.py:1-21]()

---

## 5.1. Agent Tools Layer

The agent tools layer defines the core tool contract utilized by both local executions and the managed PageIndex cloud service [pageindex/agent_tools.py:1-21](). Implemented in `pageindex/agent_tools.py`, `TOOL_CONTRACT` mirrors the cloud MCP server's exposed tools to ensure complete feature parity across deployment modes [tests/data/cloud_mcp_contract.json:1-10]().

Registered tools include `browse_documents`, `get_document`, `get_document_structure`, `get_page_content`, and `remove_document` [pageindex/agent_tools.py:68-150](). These tools return standardized JSON response envelopes, handle character budgets, apply doc scoping, and translate errors robustly [pageindex/agent_tools.py:12-21]().

For details, see [Agent Tools Layer](#5.1).

**Sources:**
- [pageindex/agent_tools.py:1-68]()
- [tests/data/cloud_mcp_contract.json:1-10]()

---

## 5.2. Chat Engine & Protocol Lanes

The chat engine, anchored in `pageindex/local_chat.py`, manages document-QA agents and runs behind the `ChatStream` views [pageindex/local_chat.py:1-15](). It supports multiple protocol lanes including `run_chat_stream`, `run_chat_completions`, `run_responses`, and `run_messages` [pageindex/local_chat.py:1-3]().

This module handles managed instructions via `_managed_instructions`, validates system/developer prompt structures, and uses `_stream_sync` bridges to coordinate asynchronous agent generators with synchronous consumers [pageindex/local_chat.py:28-160]().

For details, see [Chat Engine & Protocol Lanes](#5.2).

**Sources:**
- [pageindex/local_chat.py:1-35]()
- [pageindex/agent_tools.py:16-38]()

---

## 5.3. MCP Bridge & Cloud Tooling

PageIndex incorporates a Model Context Protocol (MCP) bridge (`mcp_bridge.py`) that implements JSON-RPC over HTTP. It governs the initialization handshake, manages session IDs, handles `tools/list` and `tools/call` routing, parses Server-Sent Events (SSE), and configures hosted adapters such as `as_claude_mcp`.

For details, see [MCP Bridge & Cloud Tooling](#5.3).

**Sources:**
- [pageindex/agent_tools.py:37-38]()

---

## 5.4. Framework Integrations

To support diverse developer stacks, the `pageindex/integrations` package provides adapter layers for popular agent frameworks. These include integrations for the OpenAI Agents SDK, Anthropic SDK, and Claude Agent SDK, alongside helper builders like `as_openai_tools`, `as_anthropic_tools`, and associated configuration factories.

For details, see [Framework Integrations](#5.4).

**Sources:**
- [pageindex/local_chat.py:164-175]()

---

## 5.5. Citations & Grounding

Citation and grounding mechanisms in PageIndex ensure that responses are tied directly to physical source document locations. This includes citation prompt formatting, parsing of `<cite doc/page/block>` tags, bounding box resolution via `resolve_citations` and `get_block`, and the structured citation cookbook workflow.

For details, see [Citations & Grounding](#5.5).

**Sources:**
- [pageindex/agent_tools.py:1-21]()

---

## 5.6. Metadata Schemas & Folder Libraries

Cloud folders, typed metadata schemas, metadata filtering, grouping, and aggregation searches provide advanced administrative and retrieval features. These are demonstrated via agentic metadata workflows.

For details, see [Metadata Schemas & Folder Libraries](#5.6).

**Sources:**
- [pageindex/agent_tools.py:1-21]()

---

## System Interaction Flow

The following diagrams illustrate how user queries are translated from Natural Language Space into Code Entity Space across the chat, agent tools, and retrieval layers.

### Agent Tool and Chat Protocol Flow
Title: "Chat Protocol and Agent Tool Execution"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ["UserQuestion"]
        ["AgentInstructions"]
    end

    subgraph "Code_Entity_Space"
        [local_chat.py:run_chat_completions]
        [agent_tools.py:TOOL_CONTRACT]
        [agent_tools.py:browse_documents]
        [agent_tools.py:get_page_content]
    end

    ["UserQuestion"] --> [local_chat.py:run_chat_completions]
    ["AgentInstructions"] --> [local_chat.py:run_chat_completions]
    
    [local_chat.py:run_chat_completions] --> [agent_tools.py:TOOL_CONTRACT]
    [agent_tools.py:TOOL_CONTRACT] --> [agent_tools.py:browse_documents]
    [agent_tools.py:browse_documents] --> [agent_tools.py:get_page_content]
```
**Sources:**
- [pageindex/local_chat.py:28-86]()
- [pageindex/agent_tools.py:68-150]()

### Streaming and MCP Bridge Architecture
Title: "Streaming Bridge and MCP Routing Architecture"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["StreamRequest"]
    end

    subgraph "Code_Entity_Space"
        [local_chat.py:_stream_sync]
        [chat_stream.py:ChatStream]
        [mcp_bridge.py:json_rpc_handler]
    end

    ["StreamRequest"] --> [local_chat.py:_stream_sync]
    [local_chat.py:_stream_sync] --> [chat_stream.py:ChatStream]
    [chat_stream.py:ChatStream] --> [mcp_bridge.py:json_rpc_handler]
```
**Sources:**
- [pageindex/local_chat.py:96-160]()
- [pageindex/agent_tools.py:37-38]()

---

