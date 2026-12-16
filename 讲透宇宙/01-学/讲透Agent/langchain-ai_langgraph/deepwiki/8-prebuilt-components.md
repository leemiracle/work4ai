<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langgraph · page 8 Prebuilt Components · fetched 2026-11-13 -->

# Prebuilt Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langgraph/langgraph/graph/__init__.py](libs/langgraph/langgraph/graph/__init__.py)
- [libs/prebuilt/langgraph/prebuilt/__init__.py](libs/prebuilt/langgraph/prebuilt/__init__.py)
- [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py](libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py)
- [libs/prebuilt/langgraph/prebuilt/tool_node.py](libs/prebuilt/langgraph/prebuilt/tool_node.py)
- [libs/prebuilt/langgraph/prebuilt/tool_validator.py](libs/prebuilt/langgraph/prebuilt/tool_validator.py)
- [libs/prebuilt/tests/test_deprecation.py](libs/prebuilt/tests/test_deprecation.py)
- [libs/prebuilt/tests/test_on_tool_call.py](libs/prebuilt/tests/test_on_tool_call.py)
- [libs/prebuilt/tests/test_react_agent.py](libs/prebuilt/tests/test_react_agent.py)
- [libs/prebuilt/tests/test_tool_node.py](libs/prebuilt/tests/test_tool_node.py)
- [libs/prebuilt/tests/test_tool_node_interceptor_unregistered.py](libs/prebuilt/tests/test_tool_node_interceptor_unregistered.py)
- [libs/prebuilt/tests/test_tool_node_validation_error_filtering.py](libs/prebuilt/tests/test_tool_node_validation_error_filtering.py)

</details>



Prebuilt components provide high-level abstractions for common LangGraph patterns, primarily focusing on tool-using agents and tool execution infrastructure. These components abstract away graph construction details while remaining fully customizable through parameters and hooks.

For low-level graph construction APIs, see [StateGraph API](#3.1) and [Functional API (@task and @entrypoint)](#3.2). For deployment of prebuilt agents, see [CLI and Deployment](#6).

**Sources:** [libs/prebuilt/langgraph/prebuilt/__init__.py:1-23]()

## Overview

The prebuilt components module exports several key classes and utility functions from `langgraph-prebuilt`:

| Component | Status | Purpose |
|-----------|--------|---------|
| `ToolNode` | Active | Execute tool calls with parallel execution, error handling, and injection [libs/prebuilt/langgraph/prebuilt/tool_node.py:18-38]() |
| `tools_condition` | Active | Utility function for conditional routing based on tool calls [libs/prebuilt/langgraph/prebuilt/tool_node.py:23]() |
| `InjectedState` | Active | Annotation for injecting graph state into tools [libs/prebuilt/langgraph/prebuilt/tool_node.py:19]() |
| `InjectedStore` | Active | Annotation for injecting persistent store into tools [libs/prebuilt/langgraph/prebuilt/tool_node.py:20]() |
| `ToolRuntime` | Active | Bundle of runtime context for tools [libs/prebuilt/langgraph/prebuilt/tool_node.py:21-22]() |
| `create_react_agent` | **Deprecated** | Build ReAct agents — use `langchain.agents.create_agent` instead [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:53-116]() |
| `ValidationNode` | **Deprecated** | Validate tool calls against schemas — use `create_agent` with custom error handling [libs/prebuilt/langgraph/prebuilt/tool_validator.py:43-47]() |

> **Migration note:** `create_react_agent` and several related types (`AgentState`, `AgentStatePydantic`, `AgentStateWithStructuredResponse`) were moved to the `langchain` package as of `LangGraphDeprecatedSinceV10`. [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:53-116]()

**Sources:** [libs/prebuilt/langgraph/prebuilt/__init__.py:1-23](), [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:53-116](), [libs/prebuilt/langgraph/prebuilt/tool_validator.py:43-47]()

## Architecture: Prebuilt Components in Execution Pipeline

The following diagram bridges the gap between natural language/high-level agent concepts and the underlying code entities in the execution engine by mapping prebuilt classes to their runtime execution entities.

**Natural Language Space to Code Entity Space: Prebuilt Architecture**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentConcept[""ReActAgentConcept""]
        ToolExecutionConcept[""ToolExecutionConcept""]
        StateInjectionConcept[""StateInjectionConcept""]
    end

    subgraph "CodeEntitySpace"
        CreateReactAgent[""create_react_agent()"""]
        ToolNode[""ToolNode""]
        ToolsCondition[""tools_condition()""]
        InjectedTypes[""InjectedState / InjectedStore / ToolRuntime""]
        StateGraph[""StateGraph""]
        Pregel[""Pregel""]
    end

    AgentConcept -->|"implementedby"| CreateReactAgent
    ToolExecutionConcept -->|"implementedby"| ToolNode
    StateInjectionConcept -->|"implementedby"| InjectedTypes

    CreateReactAgent -->|"builds"| StateGraph
    StateGraph -->|"compilesinto"| Pregel
    ToolNode -->|"executesin"| Pregel
    ToolsCondition -->|"routesin"| Pregel
```

**Sources:** [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:1-116](), [libs/prebuilt/langgraph/prebuilt/tool_node.py:1-38]()

## 8.1. ReAct Agent (create_react_agent)

The `create_react_agent` function constructs a preconfigured ReAct (Reasoning and Acting) agent graph. It wires together an LLM node with prompt handling, pre/post model hooks, and tool execution infrastructure. It supports both standard messaging states and structured response generation.

For details, see [ReAct Agent (create_react_agent)](#8.1).

**Sources:** [libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:274-320]()

## 8.2. ToolNode and Tool Execution

`ToolNode` provides a robust execution environment for executing tool calls generated by language models. It handles parallel execution, argument injection (`InjectedState`, `InjectedStore`, `ToolRuntime`), validation error filtering, and custom interceptors via `wrap_tool_call`.

For details, see [ToolNode and Tool Execution](#8.2).

**Sources:** [libs/prebuilt/langgraph/prebuilt/tool_node.py:18-38]()

## 8.3. UI Integration

LangGraph supports UI-specific messaging primitives (`UIMessage`, `RemoveUIMessage`) and streaming utilities (`ToolCallTransformer`) to facilitate front-end integration. These allow tools and agents to stream updates directly to client UIs without contaminating the main LLM conversation history.

For details, see [UI Integration](#8.3).

**Sources:** [libs/prebuilt/langgraph/prebuilt/tool_node.py:63-70](), [libs/prebuilt/langgraph/prebuilt/_tool_call_transformer.py:1-20]()

---

