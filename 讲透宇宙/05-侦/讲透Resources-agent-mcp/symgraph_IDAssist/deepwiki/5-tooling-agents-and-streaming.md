<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/IDAssist · page 5 Tooling, Agents and Streaming · fetched 2026-11-16 -->

# Tooling, Agents and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [src/services/internal_tools.py](src/services/internal_tools.py)
- [src/services/react/react_orchestrator.py](src/services/react/react_orchestrator.py)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of IDAssist's execution engine: how Large Language Models invoke tools, how the autonomous ReAct (Reasoning and Acting) agent loop operates, how external Model Context Protocol (MCP) and internal IDA tools are orchestrated and gated by security risk tiers, and how responses are incrementally parsed and rendered via streaming markdown views.

As a parent page, this document summarizes the core components and links to detailed child pages for each sub-topic.

---

## Tooling, Agents, and Streaming Architecture

The following diagram bridges the natural language processing space to the underlying code entities that execute tool calls and render output:

```mermaid
graph TD
    sub0[""Natural Language Space""] --> sub1[""Code Entity Space""]
    
    sub1 --> A[""LLM Chat Request""]
    A --> B[""ReActOrchestrator""]
    B --> C[""TodoListManager & FindingsCache""]
    B --> D[""MCPToolOrchestrator""]
    B --> E[""execute_internal_tool""]
    
    D --> F[""mcp_client & ConnectionManager""]
    E --> G[""execute_on_main_thread (IDA API)""]
    
    A --> H[""StreamingMarkdownRenderer""]
    H --> I[""StreamingMarkdownBrowser""]
```
*Figure 1: High-level mapping of agent execution and streaming rendering.*

**Sources:** `[src/services/react/react_orchestrator.py:27-174]()`, `[src/services/internal_tools.py:50-199]()`, `[ida-plugin.json:22-33]()`

---

## 5.1 Internal IDA Tools
IDAssist defines a suite of built-in reverse engineering utilities (`INTERNAL_TOOL_DEFINITIONS`) that allow the LLM to inspect and modify the active binary database directly [src/services/internal_tools.py:50-155](). These tools cover decompilation (`decompile_function`), disassembly (`get_disassembly`), cross-reference lookups (`get_xrefs`), database navigation (`navigate_to`), renaming (`rename_function`, `rename_variable`), binary-wide function and string queries, and markdown document creation (`ga_add_document`) [src/services/internal_tools.py:52-154]().

Because IDA Pro APIs are strictly non-thread-safe outside the main UI thread, all internal tool dispatches (`execute_internal_tool`) are wrapped using `execute_on_main_thread()` [src/services/internal_tools.py:7-12](). 

For full technical specifications, dispatcher routing logic, and implementation details, see [Internal IDA Tools](#5.1).

**Sources:** `[src/services/internal_tools.py:1-199]()`

---

## 5.2 MCP Client and Tool Orchestration
To extend capabilities beyond internal IDA features, IDAssist integrates the Model Context Protocol (MCP) via `mcp_client` and `mcp_client_service`. The `MCPToolOrchestrator` manages connections to external MCP servers, handles lifecycle events, translates MCP tool definitions into OpenAI/Bedrock compatible function schemas, and executes tool calls asynchronously.

To maintain binary integrity and prevent unauthorized modifications, the tool orchestration layer includes a `ToolApprovalService` that enforces risk tiers on incoming tool calls, prompting the user for approval when destructive or sensitive operations are requested.

For connection management, exception handling, data models, and risk tier definitions, see [MCP Client and Tool Orchestration](#5.2).

**Sources:** `[ida-plugin.json:28-29]()`

---

## 5.3 ReAct Agent Loop
The autonomous investigation engine is driven by `ReActOrchestrator`, which coordinates a multi-step planning, investigation, reflection, and synthesis cycle [src/services/react/react_orchestrator.py:27-33](). When given a high-level objective, the agent initializes a task list via `TodoListManager`, tracks intermediate conclusions using `FindingsCache`, and executes iterative tool calls while maintaining strict context window limits via `ContextWindowManager` [src/services/react/react_orchestrator.py:55-73]().

```mermaid
graph TD
    Start[""User Objective""] --> Plan[""Plan Investigation""]
    Plan --> Appr[""Plan Approval UX""]
    Appr --> Loop[""Investigation Loop""]
    Loop --> Tool[""Execute Tool Call""]
    Tool --> Reflect[""Reflect & Update Todos""]
    Reflect --> Check{""All Complete?""}
    Check -- No --> Loop
    Check -- Yes --> Synth[""Synthesize Final Answer""]
```
*Figure 2: The ReAct agent execution loop.*

For detailed breakdowns of `react_prompts`, findings caching, thread control, and plan approval UX, see [ReAct Agent Loop](#5.3).

**Sources:** `[src/services/react/react_orchestrator.py:27-174]()`

---

## 5.4 Streaming and Transcript Rendering
To deliver a responsive user experience during long LLM text generation and tool execution phases, IDAssist utilizes `StreamingMarkdownRenderer` for incremental token parsing and styling. Responses are rendered inside `StreamingMarkdownBrowser` views embedded within the UI tabs.

Additionally, session transcripts are managed via `transcript_service` and `transcript_renderer` to capture conversation turns, tool interactions, and allow Reinforcement Learning from Human Feedback (RLHF) annotations.

For incremental parsing algorithms, transcript data models, and RLHF feedback workflows, see [Streaming and Transcript Rendering](#5.4).

**Sources:** `[ida-plugin.json:26-26]()`

---

