<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 4 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/agents/factory.py](strix/agents/factory.py)
- [strix/agents/prompts/system_prompt.jinja](strix/agents/prompts/system_prompt.jinja)
- [strix/core/agents.py](strix/core/agents.py)
- [strix/core/execution.py](strix/core/execution.py)
- [strix/core/hooks.py](strix/core/hooks.py)
- [strix/tools/agents_graph/tools.py](strix/tools/agents_graph/tools.py)
- [tests/test_agent_tool_registration.py](tests/test_agent_tool_registration.py)
- [tests/test_budget_pause_policy.py](tests/test_budget_pause_policy.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_execution_transient_retry.py](tests/test_execution_transient_retry.py)
- [tests/test_hooks.py](tests/test_hooks.py)

</details>



The Agent System is the core intelligence layer of Strix, implementing an autonomous, LLM-driven architecture for security testing. This page provides a high-level overview of agent construction, execution loops, graph coordination, inter-agent communication, and run orchestration. 

For deeper technical details, see the child pages:
- [Agent Factory and System Prompts](#4.1) — Construction via `build_strix_agent`, tool assembly, and system prompts.
- [Execution Engine and Agent Loop](#4.2) — The `run_agent_loop` execution model, error handling, and compaction.
- [Agent Coordinator and Graph State](#4.3) — Graph topology, statuses, snapshots, and budget pausing via `AgentCoordinator`.
- [Inter-Agent Communication](#4.4) — Messaging tools, mailboxes, and asynchronous wake events.
- [Scan Runner and Run Lifecycle](#4.5) — Orchestration via `run_strix_scan`, sandbox provisioning, and run resumption.

---

## 4.1 Agent Factory and System Prompts

Agents are instantiated dynamically via `build_strix_agent` [strix/agents/factory.py:1](), which configures their base and specialized toolsets, argument coercion wrappers [strix/agents/factory.py:213](), result bounding [strix/agents/factory.py:142](), and system prompts rendered from `strix/agents/prompts/system_prompt.jinja` [strix/agents/prompts/system_prompt.jinja:1](). The prompt template enforces strict behavioral directives depending on whether the agent is the root orchestrator or a specialized subagent [strix/agents/prompts/system_prompt.jinja:3-10]().

Diagram: Agent Construction & Factory Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentFactory["Agent Factory"]
        PromptRendering["System Prompt Template"]
        ToolAssembly["Tool Assembly & Bounding"]
    end

    subgraph "Code Entity Space"
        BuildAgent["strix.agents.factory.py:build_strix_agent"]
        RenderPrompt["strix.agents.prompt.py:render_system_prompt"]
        TemplateFile["strix/agents/prompts/system_prompt.jinja"]
        BoundTool["strix.agents.factory.py:_with_bounded_result"]
    end

    AgentFactory --> BuildAgent
    PromptRendering --> RenderPrompt
    RenderPrompt --> TemplateFile
    ToolAssembly --> BoundTool
```
Sources: [strix/agents/factory.py:1-161](), [strix/agents/prompts/system_prompt.jinja:1-60]()

For full details, see [Agent Factory and System Prompts](#4.1).

---

## 4.2 Execution Engine and Agent Loop

The execution engine runs inside `run_agent_loop` [strix/core/execution.py:1](), driving each agent through iterative turns against LLM providers. It manages transient model error retries [strix/core/execution.py:178](), tool-call recoveries, turn guards, automatic context compaction on overflow [strix/core/execution.py:41](), and parking/status settlement.

For full details, see [Execution Engine and Agent Loop](#4.2).

Sources: [strix/core/execution.py:1-43](), [strix/core/execution.py:178-195]()

---

## 4.3 Agent Coordinator and Graph State

The `AgentCoordinator` [strix/core/agents.py:56]() manages global multi-agent graph state, including parent-child topologies, agent statuses (`running`, `waiting`, `completed`, `stopped`, `crashed`, `failed`, `budget_paused`) [strix/core/agents.py:25](), wait kinds (`user`, `agents`, `stalled`) [strix/core/agents.py:38](), persistence snapshots, and budget enforcement pauses [strix/core/agents.py:126]().

Diagram: Coordinator & Graph State Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Coordinator["Agent Coordinator"]
        StateTracking["Graph Topology & Statuses"]
        BudgetHandling["Budget Pausing & Stops"]
    end

    subgraph "Code Entity Space"
        CoordClass["strix.core.agents.AgentCoordinator"]
        StatusType["strix.core.agents.Status"]
        WaitKindType["strix.core.agents.WaitKind"]
        PauseMethod["strix.core.agents.AgentCoordinator.pause_for_budget"]
    end

    Coordinator --> CoordClass
    StateTracking --> StatusType
    StateTracking --> WaitKindType
    BudgetHandling --> PauseMethod
```
Sources: [strix/core/agents.py:25-70](), [strix/core/agents.py:126-155]()

For full details, see [Agent Coordinator and Graph State](#4.3).

---

## 4.4 Inter-Agent Communication

Agents coordinate via graph tools in `strix.tools.agents_graph.tools` [strix/tools/agents_graph/tools.py:1]() such as `create_agent`, `send_message_to_agent`, `wait_for_agents`, `agent_finish`, and `stop_agent`. Messages populate agent mailboxes, triggering wake events and immediate interruptions when necessary.

For full details, see [Inter-Agent Communication](#4.4).

Sources: [strix/tools/agents_graph/tools.py:1-194]()

---

## 4.5 Scan Runner and Run Lifecycle

The overall scan is orchestrated by `run_strix_scan`, which sets up run directories, provisions sandbox containers, attaches MCP servers, composes opening prompts, handles resumption from `agents.json`, and manages graceful teardown and error handling.

For full details, see [Scan Runner and Run Lifecycle](#4.5).

Sources: [strix/agents/factory.py:1-80]()

---

