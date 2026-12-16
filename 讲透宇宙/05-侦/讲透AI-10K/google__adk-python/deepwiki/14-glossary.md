<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-python · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adk-agent-builder/SKILL.md](.agents/skills/adk-agent-builder/SKILL.md)
- [.agents/skills/adk-agent-builder/references/best-practices.md](.agents/skills/adk-agent-builder/references/best-practices.md)
- [.agents/skills/adk-agent-builder/references/import-paths.md](.agents/skills/adk-agent-builder/references/import-paths.md)

</details>



## Purpose and Scope
This glossary defines technical terms, domain concepts, and architectural components specific to the ADK Python codebase. It serves as a comprehensive reference for onboarding engineers to understand the mapping between conceptual jargon, architectural abstractions, and underlying code implementations across core orchestration, workflow execution, agent hierarchies, toolsets, and integration subsystems.

Sources: [src/google/adk/runners.py:163-180]()

---

## Core System Terms

### Runner
The `Runner` is the central, stateless orchestration engine of an ADK application. It manages the execution lifecycle of a root agent or workflow within a specific session, coordinating interactions between the agent, session storage, artifact services, and memory.

*   **Implementation:** Defined in `Runner` [src/google/adk/runners.py:163-180]().
*   **Key Responsibilities:**
    *   Initializing the `PluginManager` to handle hooks [src/google/adk/runners.py:58]().
    *   Managing `Session` lifecycle via `BaseSessionService` [src/google/adk/runners.py:59-61]().
    *   Dispatching execution to the root agent's `run_async` method.

Sources: [src/google/adk/runners.py:58-61](), [src/google/adk/runners.py:163-180]()

### InvocationContext
A container object created for every unique call to `Runner.run_async`. It carries the execution state, services, and configuration needed for a single "turn" or "run" of the agent.

*   **Implementation:** Defined in `InvocationContext` [src/google/adk/agents/invocation_context.py:129-177]().
*   **Data Flow:** Passed through the agent tree and into tool execution to provide access to `agent_states`, `invocation_id`, and `services` [src/google/adk/agents/invocation_context.py:175-177]().

Sources: [src/google/adk/agents/invocation_context.py:129-177]()

### Event & EventActions
The atomic unit of history and communication in ADK (`Event`). `Event` records messages, tool calls, and responses. `EventActions` manages state modifications, routing actions, and tool invocations resulting from an event execution.

*   **Implementation:** Defined in `Event` [src/google/adk/events/event.py:1-50]() and `EventActions` [src/google/adk/events/event_actions.py:1-50]().

Sources: [src/google/adk/runners.py:52-53]()

### Session & Session Services
A logical grouping of events and state representing a continuous conversation between a user and an agent. ADK provides several implementations for session persistence.

*   **Implementation:** Session base in `Session` [src/google/adk/sessions/session.py:1-50]() and session services in `BaseSessionService` [src/google/adk/sessions/base_session_service.py:1-61]().
    *   `InMemorySessionService`: An in-memory implementation suitable for testing and development [src/google/adk/sessions/in_memory_session_service.py:1-79]().
    *   `DatabaseSessionService`: A SQLAlchemy-backed service supporting various SQL databases like SQLite, PostgreSQL, MySQL [src/google/adk/sessions/database_session_service.py:1-188]().
    *   `VertexAiSessionService`: Connects to the Vertex AI Agent Engine Session Service.

Sources: [src/google/adk/sessions/base_session_service.py:59-61](), [src/google/adk/sessions/session.py:1-50](), [src/google/adk/sessions/in_memory_session_service.py:1-79](), [src/google/adk/sessions/database_session_service.py:1-188]()

### FeatureRegistry
Manages experimental features, capabilities, and feature flags within the ADK runtime, controlling access to preview plugins, workflows, and toolsets.

*   **Implementation:** Defined in feature management modules.

Sources: [src/google/adk/runners.py:163-180]()

---

## Workflow Engine (ADK 2.0)

The Workflow Engine enables non-linear, graph-based execution of agents and functions.

### Workflow, BaseNode, FunctionNode, JoinNode, and NodeTool
*   **Workflow:** The top-level container for a graph of nodes [src/google/adk/workflow/_workflow.py:141-148]().
*   **BaseNode:** The abstract base class for all nodes [src/google/adk/runners.py:71]().
*   **FunctionNode:** Allows standard Python callables to participate in workflows [src/google/adk/workflow/_function_node.py:1-50]().
*   **JoinNode:** Synchronization point used to fan-in multiple parallel execution paths [src/google/adk/workflow/_join_node.py:1-50]().
*   **NodeTool:** Wraps a `BaseNode` or `Workflow` as an LLM-callable tool with automatic `FunctionNode` inference [src/google/adk/agents/llm_agent.py:149-162]().

Sources: [src/google/adk/runners.py:71](), [src/google/adk/agents/llm_agent.py:149-162](), [src/google/adk/workflow/_workflow.py:141-148]()

### Resilience, Retries, Replay, and Dynamic Scheduling
*   **RetryConfig:** Configuration for node-level retries with exponential backoff and jitter [src/google/adk/workflow/_workflow.py:151]().
*   **ReplayManager / ReplaySequenceBarrier:** Manages replaying completed steps during session resumption or event rehydration [src/google/adk/workflow/_workflow.py:49-50]().
*   **DynamicNodeScheduler:** Dynamically schedules and executes runtime-generated nodes [src/google/adk/workflow/_dynamic_node_scheduler.py:39-41]().

Sources: [src/google/adk/workflow/_workflow.py:49-50](), [src/google/adk/workflow/_workflow.py:151](), [src/google/adk/workflow/_dynamic_node_scheduler.py:39-41]()

Sources: [src/google/adk/workflow/_workflow.py:141-148](), [src/google/adk/workflow/_workflow.py:49-50](), [src/google/adk/workflow/_dynamic_node_scheduler.py:39-41]()

---

## Agent Architecture

### BaseAgent & LlmAgent
*   **BaseAgent:** Foundation for all agent types [src/google/adk/agents/base_agent.py:126-127]().
*   **LlmAgent:** Primary agent type driven by LLM completions [src/google/adk/agents/llm_agent.py:64]().
*   **ManagedAgent:** Stateful agent backed by the Managed Agents / Interactions API.

Sources: [src/google/adk/agents/base_agent.py:126-127](), [src/google/adk/agents/llm_agent.py:64]()

### FallbackModel
`FallbackModel` wraps a primary LLM model with an ordered list of backup models, automatically failing over when errors or empty content responses occur to ensure high agent availability.

Sources: [src/google/adk/agents/llm_agent.py:64]()

### System Flow Diagram: Execution Request to Code Entities
Title: "System Flow Diagram: Execution Request to Code Entities"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserInput["UserInput"]
        RequestInput["RequestInput"]
    end

    subgraph "Orchestration_Space_Code"
        Runner["Runner (runners.py)"]
        InvocationContext["InvocationContext (invocation_context.py)"]
        NodeRunner["NodeRunner"]
    end

    subgraph "Agent_and_Workflow_Space"
        BaseAgent["BaseAgent (base_agent.py)"]
        LlmAgent["LlmAgent (llm_agent.py)"]
        ManagedAgent["ManagedAgent"]
        Workflow["Workflow"]
        BaseNode["BaseNode (runners.py)"]
        FallbackModel["FallbackModel"]
    end

    subgraph "Persistence_Space_Code"
        InMemorySessionService["InMemorySessionService (in_memory_session_service.py)"]
        DatabaseSessionService["DatabaseSessionService (database_session_service.py)"]
        VertexAiSessionService["VertexAiSessionService (vertex_ai_session_service.py)"]
        Event["Event"]
    end

    UserInput -->|"run_async()"| Runner
    Runner -->|"init"| InvocationContext
    Runner -->|"execute"| NodeRunner
    NodeRunner -->|"manages"| BaseNode
    BaseNode --> BaseAgent
    BaseNode --> LlmAgent
    BaseNode --> ManagedAgent
    BaseNode --> Workflow
    BaseAgent -->|"uses"| FallbackModel
    BaseAgent -->|"append"| Event
    Event -->|"save"| InMemorySessionService
    Event -->|"save"| DatabaseSessionService
    Event -->|"save"| VertexAiSessionService
    RequestInput -->|"triggers_resume"| Runner
```
Sources: [src/google/adk/runners.py:163-180](), [src/google/adk/agents/invocation_context.py:129-177](), [src/google/adk/agents/base_agent.py:126-127](), [src/google/adk/agents/llm_agent.py:64](), [src/google/adk/runners.py:71](), [src/google/adk/sessions/in_memory_session_service.py:1-79](), [src/google/adk/sessions/database_session_service.py:1-188]()

---

## Tools, Integrations, and Voice

### MCP (Model Context Protocol) & SDK 2.x
*   **McpToolset:** Connects to an MCP server to retrieve and wrap tools.
*   **MCPSessionManager / SessionContext:** Manages lifecycle of MCP sessions across transports and maintains session context.

Sources: [src/google/adk/agents/llm_agent.py:149-162]()

### SkillToolset & Skill Registry
Discovers, views, and executes agent skill bundles, referencing frontmatter and script definitions with lifecycle management (`EPHEMERAL`, `BOUNDED`, `PERSISTENT`).

*   **Implementation:** Defined in skill toolsets and registries.

Sources: [src/google/adk/agents/llm_agent.py:149-162]()

### LiveKit Runner (Voice & Telephony)
`LiveKitRunner` integrates with LiveKit to power real-time native voice and telephony agents.

Sources: [src/google/adk/runners.py:163-180]()

### Tool Abstraction and Execution Mapping (Natural Language to Code Entities)
Title: "Tool Abstraction and Execution Mapping"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserToolRequest["UserToolRequest"]
        PromptInvocation["PromptInvocation"]
    end

    subgraph "Tool_Abstraction_Code"
        BaseTool["BaseTool"]
        BaseToolset["BaseToolset"]
        FunctionTool["FunctionTool"]
    end

    subgraph "Specific_Toolsets_Code"
        McpToolset["McpToolset"]
        SkillToolset["SkillToolset"]
        EnvironmentToolset["EnvironmentToolset"]
        DataAgentToolset["DataAgentToolset"]
    end

    PromptInvocation --> BaseTool
    UserToolRequest --> BaseToolset
    BaseTool --> FunctionTool
    BaseToolset --> McpToolset
    BaseToolset --> SkillToolset
    BaseToolset --> EnvironmentToolset
    BaseToolset --> DataAgentToolset
```
Sources: [src/google/adk/agents/llm_agent.py:49-51](), [src/google/adk/agents/llm_agent.py:149-162]()

---

## Guardrails, Plugins, and Infrastructure

### ModelArmorPlugin
Guardrail integration providing prompt injection and output security checks via Google Cloud Model Armor.

### AutoTracingPlugin & Telemetry
Automatically instruments agent execution traces for OpenTelemetry and telemetry analysis.

### Trigger Routes & Agent Registry
*   **trigger_routes:** Provides webhook endpoints for event-driven Pub/Sub and Eventarc triggers (`/trigger/pubsub`, `/trigger/eventarc`).
*   **AgentRegistry:** Manages dynamic discovery and registration of agent definitions across apps.

Sources: [src/google/adk/runners.py:58-61]()

---

## Evaluation, Caching, and Configuration

### RubricBasedEvaluator & User Simulators
*   **RubricBasedEvaluator:** Evaluates agent trajectories and outputs against predefined qualitative rubrics.
*   **User Simulators:** Automated persona-driven simulators used during evaluation and testing loops.

### ContextCacheConfig, ResumabilityConfig, & EventsCompactionConfig
*   **ContextCacheConfig:** Controls static instruction caching and cache TTL parameters for LLMs [src/google/adk/agents/invocation_context.py:57]().
*   **ResumabilityConfig:** Configures session resumption behavior and invocation ID resolution [src/google/adk/agents/invocation_context.py:33]().
*   **EventsCompactionConfig:** Manages token-threshold and sliding-window event compaction to keep prompt context compact [src/google/adk/agents/invocation_context.py:32]().

Sources: [src/google/adk/agents/invocation_context.py:32-33](), [src/google/adk/agents/invocation_context.py:57]()

---

## Domain Abbreviations and Specialized Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **FallbackModel** | Model wrapper providing automatic failover between backup models. | [src/google/adk/agents/llm_agent.py:64]() |
| **LiveKitRunner** | Runner enabling real-time native voice and telephony interactions. | [src/google/adk/runners.py:163-180]() |
| **SkillToolset** | Toolset for discovering, inspecting, and running agent skills. | [src/google/adk/agents/llm_agent.py:149-162]() |
| **NodeTool** | Wraps a workflow node or graph as an LLM-callable tool. | [src/google/adk/agents/llm_agent.py:149-162]() |
| **InMemorySessionService** | An in-memory implementation of the session service for testing. | [src/google/adk/sessions/in_memory_session_service.py:1-79]() |
| **DatabaseSessionService** | A SQLAlchemy-backed session service supporting SQL databases. | [src/google/adk/sessions/database_session_service.py:1-188]() |
| **VertexAiSessionService** | Connects to the Vertex AI Agent Engine Session Service. | [src/google/adk/sessions/base_session_service.py:59-61]() |
| **ContextCacheConfig** | Configuration for static instruction caching. | [src/google/adk/agents/invocation_context.py:57]() |
| **ResumabilityConfig** | Configuration for session resumption. | [src/google/adk/agents/invocation_context.py:33]() |
| **EventsCompactionConfig** | Configuration for managing event compaction. | [src/google/adk/agents/invocation_context.py:32]() |

Sources: [src/google/adk/agents/llm_agent.py:149-162](), [src/google/adk/sessions/in_memory_session_service.py:1-79](), [src/google/adk/sessions/database_session_service.py:1-188](), [src/google/adk/agents/invocation_context.py:32-33](), [src/google/adk/agents/invocation_context.py:57]()