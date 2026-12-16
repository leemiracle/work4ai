<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/BinAssist · page 5 ReAct Autonomous Agent · fetched 2026-11-16 -->

# ReAct Autonomous Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/query_controller.py](src/controllers/query_controller.py)
- [src/services/react/__init__.py](src/services/react/__init__.py)
- [src/services/react/react_orchestrator.py](src/services/react/react_orchestrator.py)

</details>



The **ReAct Autonomous Agent** in BinAssist implements a "Reasoning + Acting" framework that allows the LLM to perform multi-turn, goal-oriented investigations within a binary. Unlike simple chat interactions, the ReAct agent can autonomously plan a sequence of actions, execute tools via the **Model Context Protocol (MCP)**, observe the results, and refine its strategy until an objective is met.

The agent is designed to bridge the gap between high-level natural language queries (e.g., "Find where this binary handles network authentication and check for buffer overflows") and the low-level execution of analysis tools.

### High-Level Architecture

The ReAct system is built around a centralized orchestrator that manages a stateful investigation loop. It maintains a persistent memory of findings and a dynamic task list to ensure progress toward the user's objective.

Investigation Workflow Overview:
1.  **Planning Phase**: The agent decomposes the user's objective into a structured `TodoList`.
2.  **Investigation Loop**: A cyclic process of reasoning (selecting a task), acting (calling tools), and observing (caching findings).
3.  **Synthesis Phase**: The agent aggregates all accumulated findings into a final response.

#### Natural Language to Code Entity Mapping
The following diagram illustrates how the `ReActOrchestrator` translates high-level user intent into specific code-level tool executions and state updates.

**ReAct Logic Flow**
```mermaid
graph TD
    User["User Objective (Natural Language)"] --> Orchestrator["ReActOrchestrator [src/services/react/react_orchestrator.py]"]
    
    subgraph "Reasoning Space"
        Orchestrator --> Planner["ReActPlanningThread [src/controllers/react_thread.py]"]
        Planner --> Todo["TodoListManager [src/services/react/todo_list_manager.py]"]
    end
    
    subgraph "Acting Space (Code Entity Space)"
        Orchestrator --> ToolExec["MCPToolOrchestrator [src/services/mcp_tool_orchestrator.py]"]
        ToolExec --> BN_API["Binary Ninja API / MCP Tools"]
    end
    
    subgraph "Memory & Observation"
        BN_API --> Findings["FindingsCache [src/services/react/findings_cache.py]"]
        Findings --> Orchestrator
    end
    
    Orchestrator --> Synthesis["Final Synthesis"]
    Synthesis --> UI["Query Tab Transcript"]
```
**Sources:** [src/services/react/react_orchestrator.py:40-97](), [src/controllers/react_thread.py:10-15](), [src/services/react/todo_list_manager.py:10-20]()

---

### Core Components

The ReAct framework relies on several specialized services to manage the complexity of autonomous execution:

| Component | Responsibility |
| :--- | :--- |
| `ReActOrchestrator` | The central engine managing the lifecycle (Plan → Investigate → Synthesize). [src/services/react/react_orchestrator.py:40-46]() |
| `TodoListManager` | Maintains a list of tasks, their completion status, and priority. [src/services/react/todo_list_manager.py:10-15]() |
| `FindingsCache` | Stores structured knowledge discovered during tool execution to prevent redundant work. [src/services/react/findings_cache.py:10-15]() |
| `ContextWindowManager` | Monitors token usage and prunes conversation history to prevent LLM context overflow. [src/services/react/react_orchestrator.py:78-85]() |
| `ReActOrchestratorThread` | A `QThread` wrapper that runs the orchestrator without blocking the Binary Ninja UI. [src/controllers/react_thread.py:130-140]() |

**Sources:** [src/services/react/react_orchestrator.py:68-85](), [src/controllers/react_thread.py:130-145]()

---

### The Investigation Lifecycle

The agent operates in a structured lifecycle managed by `ReActOrchestrator.analyze()`. This method coordinates the transition between different states of the investigation.

**Orchestration State Machine**
```mermaid
stateDiagram-v2
    [*] --> Planning: objective_received
    Planning --> InvestigationLoop: plan_approved
    
    state InvestigationLoop {
        [*] --> Reasoning: get_next_task
        Reasoning --> Acting: tool_call_generated
        Acting --> Observing: tool_output_received
        Observing --> Reasoning: update_todos_and_findings
    }
    
    InvestigationLoop --> Synthesis: all_tasks_done_OR_max_iterations
    InvestigationLoop --> Synthesis: objective_met
    
    Synthesis --> [*]
```
**Sources:** [src/services/react/react_orchestrator.py:131-220]()

#### Key Features of the Lifecycle:
*   **Self-Reflection**: After each tool execution, the agent evaluates if the findings change the overall plan.
*   **Context Management**: The `ContextWindowManager` ensures that long investigations (which can generate massive tool outputs) do not exceed the model's `context_limit_tokens`. [src/services/react/react_orchestrator.py:78-85]()
*   **Orphaned Tool Cleanup**: If a process is cancelled or fails, the orchestrator cleans up the conversation history to ensure it remains valid for future turns. [src/services/react/react_orchestrator.py:103-113]()

---

### Integration with MCP Tools

The ReAct agent does not have hardcoded binary analysis logic. Instead, it interacts with the binary via the **Model Context Protocol (MCP)**. The `MCPToolOrchestrator` provides the LLM with a standardized set of tools (e.g., `get_function_info`, `search_symbols`, `read_memory`).

For details on how tools are executed and approved, see [MCP Tool Orchestration & Approval](#6.2).

---

### Detailed Documentation

For more specific technical details on the ReAct implementation, refer to the following child pages:

#### [ReAct Orchestrator & Lifecycle](#5.1)
Deep dive into the `analyze()` method, the three-phase lifecycle, multi-turn tool calling, self-reflection logic, and how the agent handles dynamic task budget extensions and context window pruning.

#### [Todo List, Findings Cache & Thread Integration](#5.2)
Detailed look at `TodoListManager` (adaptive task tracking), `FindingsCache` (knowledge accumulation), and the threading model (`ReActOrchestratorThread`) that integrates the agent into the Binary Ninja UI and `QueryController`.

**Sources:** [src/controllers/query_controller.py:33-35](), [src/services/react/react_orchestrator.py:40-97]()

---

