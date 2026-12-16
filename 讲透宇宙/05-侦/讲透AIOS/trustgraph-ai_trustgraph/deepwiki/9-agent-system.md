<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 9 Agent System · fetched 2026-11-16 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration/test_agent_manager_integration.py](tests/integration/test_agent_manager_integration.py)
- [tests/integration/test_agent_streaming_integration.py](tests/integration/test_agent_streaming_integration.py)
- [trustgraph-base/trustgraph/messaging/translators/agent.py](trustgraph-base/trustgraph/messaging/translators/agent.py)
- [trustgraph-base/trustgraph/schema/services/agent.py](trustgraph-base/trustgraph/schema/services/agent.py)
- [trustgraph-cli/trustgraph/cli/invoke_agent.py](trustgraph-cli/trustgraph/cli/invoke_agent.py)
- [trustgraph-cli/trustgraph/cli/invoke_document_rag.py](trustgraph-cli/trustgraph/cli/invoke_document_rag.py)
- [trustgraph-flow/trustgraph/agent/react/agent_manager.py](trustgraph-flow/trustgraph/agent/react/agent_manager.py)
- [trustgraph-flow/trustgraph/agent/react/service.py](trustgraph-flow/trustgraph/agent/react/service.py)
- [trustgraph-flow/trustgraph/agent/react/streaming_parser.py](trustgraph-flow/trustgraph/agent/react/streaming_parser.py)
- [trustgraph-flow/trustgraph/agent/react/tools.py](trustgraph-flow/trustgraph/agent/react/tools.py)
- [trustgraph-flow/trustgraph/agent/tool_filter.py](trustgraph-flow/trustgraph/agent/tool_filter.py)

</details>



The Agent System implements TrustGraph's ReAct-based agent architecture enabling multi-step reasoning and dynamic tool use. It provides an iterative reasoning loop in which an LLM alternates between generating thoughts, selecting actions (tools to invoke), observing results, and refining outputs until a conclusive answer is reached.

This system supports both streaming and non-streaming execution modes to accommodate real-time feedback or batch-style responses. Agent tools are dynamically configured and filtered based on group membership and execution state, allowing contextual adaptability during the agent’s reasoning process. The orchestration layer supports multiple reasoning patterns beyond ReAct including Plan-then-Execute and Supervisor/Subagent workflows.

Detailed documentation for each major subsystem is provided in the following child pages:

- [ReAct Agent Architecture](#9.1) — Explanation of the ReAct pattern, the `AgentManager` reasoning loop, streaming parser internals, and details on streaming vs non-streaming modes.
- [Tool System](#9.2) — Descriptions of the Tool abstraction, tool implementations like `KnowledgeQueryImpl`, `TextCompletionImpl`, `McpToolImpl`, and dynamic tool integration.
- [Tool Filtering & State Management](#9.3) — The filtering logic by tool group and state, tool group concepts, execution state transitions, and related utility functions.
- [Agent Service Implementation](#9.4) — The main `AgentService` processor, request handling callbacks (`think`, `observe`, `answer`), iteration control, and metrics instrumentation.
- [MCP Integration](#9.5) — MCP server implementation details, the socket-based `tg_socket` transport, tool registration, and how MCP tools are invoked.
- [Multi-Pattern Orchestration](#9.6) — The agent orchestration layer supporting multiple patterns, including `pattern_base`, the aggregator, and the meta-router that dynamically selects patterns.

---

## ReAct Pattern Overview

The ReAct pattern powers TrustGraph’s core agent reasoning flow. The `AgentManager` class centrally orchestrates thought-action-observation cycles by invoking LLM completions to generate reasoning steps, parsing the LLM output for actions to execute, calling those tools, observing tool outputs, and feeding observations back into the next iteration.

To provide streaming feedback during agent execution, the `StreamingReActParser` incrementally parses chunks from the LLM's streaming output, extracting thoughts and actions as they arrive and handling complex cases like split delimiters or partial JSON arguments.

This process continues iteratively until reaching a final answer, or until a configurable maximum iteration limit is met.

**ReAct reasoning loop sequence:**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Agent as "AgentManager"
    participant LLM as "PromptClient"
    participant Tool as "Tool Implementation"

    User->>Agent: "question string"

    loop "ReAct iterations up to max_iterations"
        Agent->>LLM: "reason(question, history, context)"
        LLM-->>Agent: "Thought + Action/Final text"

        alt "Action parsed (Action + Args)"
            Agent->>Tool: "invoke(**act.arguments)"
            Tool-->>Agent: "observation string"
            Note over Agent: "act.observation = resp"
        else "Final parsed (Final Answer)"
            Agent-->>User: "Final.final string"
        end
    end
```

Sources: [trustgraph-flow/trustgraph/agent/react/agent_manager.py:12-172](), [trustgraph-flow/trustgraph/agent/react/agent_manager.py:174-211](), [trustgraph-flow/trustgraph/agent/react/streaming_parser.py:34-101]()

---

## System Architecture

### Component Hierarchy

TrustGraph’s agent system is composed of modular layers connecting schema definitions, processing services, reasoning managers, and tool implementations. The system forms a bridge between natural language inputs and executable code entities.

**Code Entity Map — Agent System Components**

```mermaid
graph TB
    subgraph "Schema layer (trustgraph-base/trustgraph/schema/)"
        AgentRequest["AgentRequest\n(trustgraph-base/trustgraph/schema/services/agent.py:30-47)\nfields: question, history, session_id"]
        AgentResponse["AgentResponse\n(trustgraph-base/trustgraph/schema/services/agent.py:50-71)\nfields: message_type, content"]
    end

    subgraph "Service layer (trustgraph-flow/trustgraph/agent/)"
        Processor["Processor\n(trustgraph-flow/trustgraph/agent/react/service.py:52-178)\nextends AgentService"]
        AgentServiceBase["AgentService\n(trustgraph-base/trustgraph/base/__init__.py)"]
        OrchestratorProcessor["Processor\n(trustgraph-flow/trustgraph/agent/orchestrator/service.py)"]
    end

    subgraph "Reasoning layer (trustgraph-flow/trustgraph/agent/)"
        AgentManager["AgentManager\n(trustgraph-flow/trustgraph/agent/react/agent_manager.py:12-172)"]
        MetaRouter["MetaRouter\n(trustgraph-flow/trustgraph/agent/orchestrator/meta_router.py)"]
        PatternBase["PatternBase\n(trustgraph-flow/trustgraph/agent/orchestrator/pattern_base.py)"]
    end

    subgraph "Tool implementations (trustgraph-flow/trustgraph/agent/react/tools.py)"
        KnowledgeQueryImpl["KnowledgeQueryImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:11-60)\n(graph-rag-request)"]
        TextCompletionImpl["TextCompletionImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:63-84)\n(prompt-request)"]
        McpToolImpl["McpToolImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:88-114)\n(mcp-tool-request)"]
        StructuredQueryImpl["StructuredQueryImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:118-152)\n(structured-query-request)"]
        RowEmbeddingsQueryImpl["RowEmbeddingsQueryImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:157-204)\n(row-embeddings-query-request)"]
        PromptImpl["PromptImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:208-212)\n(prompt-request)"]
    end

    AgentRequest --> OrchestratorProcessor
    OrchestratorProcessor --> MetaRouter
    OrchestratorProcessor --> AgentManager
    MetaRouter --> PatternBase
    PatternBase --> AgentManager
    AgentManager --> KnowledgeQueryImpl
    AgentManager --> TextCompletionImpl
    AgentManager --> McpToolImpl
    AgentManager --> StructuredQueryImpl
    AgentManager --> RowEmbeddingsQueryImpl
    AgentManager --> PromptImpl
    OrchestratorProcessor --> AgentResponse
```

Sources: [trustgraph-flow/trustgraph/agent/react/service.py:52-178](), [trustgraph-flow/trustgraph/agent/orchestrator/service.py:35-80](), [trustgraph-flow/trustgraph/agent/react/agent_manager.py:12-172](), [trustgraph-flow/trustgraph/agent/react/tools.py:11-212](), [trustgraph-base/trustgraph/schema/services/agent.py:30-70]()

---

### Orchestration Patterns

TrustGraph supports multiple agent reasoning patterns coordinated by a meta-router layer:

1. **ReAct Pattern** — The canonical reasoning-action loop interleaving thoughts and actions [trustgraph-flow/trustgraph/agent/orchestrator/service.py:75]().

2. **Plan-then-Execute** — The agent generates a structured plan and then executes each step sequentially [trustgraph-flow/trustgraph/agent/orchestrator/service.py:76]().

3. **Supervisor/Subagent** — Decomposes complex queries into sub-goals managed by specialized sub-agents, reporting results back to a supervisor [trustgraph-flow/trustgraph/agent/orchestrator/service.py:77]().

The `MetaRouter` dynamically selects among these patterns based on the incoming request’s `task_type` or explicitly requested `pattern` [trustgraph-flow/trustgraph/agent/orchestrator/service.py:35-40]().

Sources: [trustgraph-base/trustgraph/schema/services/agent.py:12-47](), [trustgraph-flow/trustgraph/agent/orchestrator/service.py:35-80]()

---

## Core Subsystems

### Tool System and Filtering

Agent tools encapsulate underlying TrustGraph capabilities exposed as programmatic operations. The system supports a flexible `Tool` abstraction, including built-in tools such as:

- `KnowledgeQueryImpl` — Queries the knowledge graph using GraphRAG [trustgraph-flow/trustgraph/agent/react/tools.py:11-60]().
- `TextCompletionImpl` — Completes text prompts via the prompt service [trustgraph-flow/trustgraph/agent/react/tools.py:63-84]().
- `McpToolImpl` — Calls external services via the Model Context Protocol (MCP) [trustgraph-flow/trustgraph/agent/react/tools.py:88-114]().
- `StructuredQueryImpl` — Executes natural language queries against structured data [trustgraph-flow/trustgraph/agent/react/tools.py:118-152]().
- `RowEmbeddingsQueryImpl` — Performs semantic search over row embeddings [trustgraph-flow/trustgraph/agent/react/tools.py:157-204]().

Tool availability during agent reasoning can be filtered dynamically by group membership and execution state using the filtering API (`filter_tools_by_group_and_state`) [trustgraph-flow/trustgraph/agent/tool_filter.py:14-48](). This supports organized tool groups and allows the agent’s behavior to adapt to different workflow contexts.

**Tool Integration Mapping — Natural Language to Code Entities**

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        KnowledgeSearch["Knowledge Graph Search"]
        TextGeneration["Text Completion"]
        StructuredLookup["Structured Database Query"]
        SemanticRows["Row Embeddings Search"]
        MCPCall["Model Context Protocol Tool"]
    end

    subgraph "Code Implementations (trustgraph-flow/trustgraph/agent/react/tools.py)"
        KnowledgeQueryImpl["KnowledgeQueryImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:11-60)"]
        TextCompletionImpl["TextCompletionImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:63-84)"]
        StructuredQueryImpl["StructuredQueryImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:118-152)"]
        RowEmbeddingsQueryImpl["RowEmbeddingsQueryImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:157-204)"]
        McpToolImpl["McpToolImpl\n(trustgraph-flow/trustgraph/agent/react/tools.py:88-114)"]
    end

    KnowledgeSearch --> KnowledgeQueryImpl
    TextGeneration --> TextCompletionImpl
    StructuredLookup --> StructuredQueryImpl
    SemanticRows --> RowEmbeddingsQueryImpl
    MCPCall --> McpToolImpl
```

Sources: [trustgraph-flow/trustgraph/agent/react/tools.py:11-212](), [trustgraph-flow/trustgraph/agent/tool_filter.py:14-48]()

---

### Agent Service and MCP Integration

The Agent System Processor (`Processor` class) extends the generic `AgentService` base and orchestrates request handling, step-wise reasoning, think/observe/answer callbacks, iterative limits, and comprehensive metrics for monitoring efficiency and failures [trustgraph-flow/trustgraph/agent/react/service.py:52-178]().

External capabilities can be integrated using the Model Context Protocol (MCP) server (`trustgraph-mcp`). Tools invoking MCP use the `McpToolImpl` which asynchronously routes requests over the `tg_socket` transport and handles responses dynamically [trustgraph-flow/trustgraph/agent/react/tools.py:88-114]().

This approach enables modular, networked extension of agent toolsets with pluggable external services.

Sources: [trustgraph-flow/trustgraph/agent/react/service.py:52-178](), [trustgraph-flow/trustgraph/agent/react/tools.py:88-114]()

---

## Explainability and Provenance

TrustGraph's Agent System incorporates provenance tracking to capture fine-grained explanations of agent reasoning. For every session and iteration, provenance triples are recorded as RDF graphs, tracking:

- The agent session (`agent_session_uri`) that groups all related reasoning steps.
- Individual iterations (`agent_iteration_uri`) representing distinct reasoning loops.
- Decisions and tools used at each step with detailed context links.

These provenance artifacts allow querying, audit, and explanation of agent decisions for transparency and debugging.

`AgentResponse` messages carry provenance metadata fields `explain_id`, `explain_graph`, and `explain_triples` which clients can consume for rich explainability [trustgraph-base/trustgraph/schema/services/agent.py:57-60]().

The `ExplainabilityClient` facilitates runtime integration with these provenance traces, and the CLI tools (e.g., `tg-invoke-agent`) support streaming inline display of these explanations for audit [trustgraph-base/trustgraph/api/explainability.py:79-118](), [trustgraph-cli/trustgraph/cli/invoke_agent.py:134-185]().

Sources: [trustgraph-base/trustgraph/provenance/agent.py:1-160](), [trustgraph-base/trustgraph/schema/services/agent.py:57-60](), [trustgraph-base/trustgraph/api/explainability.py:79-118](), [trustgraph-cli/trustgraph/cli/invoke_agent.py:134-185]()

---

# Summary

TrustGraph's Agent System is a critical component that transforms natural language questions into structured multi-step reasoning workflows by binding LLM thought processes with a dynamic, extensible set of tool capabilities. Its modular design, support for streaming and non-streaming modes, flexible tool filtering by group and state, and rich provenance capture enable reliable, explainable AI workflows for complex knowledge discovery tasks.

For an in-depth dive into the components, operational details, and integration points, explore the linked child pages for each subsystem.

---

