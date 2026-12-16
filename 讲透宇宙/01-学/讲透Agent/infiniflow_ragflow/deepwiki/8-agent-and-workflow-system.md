<!-- source: DeepWiki mcp.deepwiki.com · repo infiniflow/ragflow · page 8 Agent and Workflow System · fetched 2026-11-13 -->

# Agent and Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/canvas/runner.go](internal/agent/canvas/runner.go)
- [internal/dao/api_for_conversation.go](internal/dao/api_for_conversation.go)
- [internal/dao/api_token_test.go](internal/dao/api_token_test.go)
- [internal/dao/canvas_template_seed.go](internal/dao/canvas_template_seed.go)
- [internal/dao/canvas_template_seed_test.go](internal/dao/canvas_template_seed_test.go)
- [internal/dao/conversation_history_benchmark_test.go](internal/dao/conversation_history_benchmark_test.go)
- [internal/dao/user_canvas.go](internal/dao/user_canvas.go)
- [internal/dao/user_canvas_test.go](internal/dao/user_canvas_test.go)
- [internal/entity/api_for_conversation.go](internal/entity/api_for_conversation.go)
- [internal/entity/api_token.go](internal/entity/api_token.go)
- [internal/entity/canvas.go](internal/entity/canvas.go)
- [internal/entity/tenant.go](internal/entity/tenant.go)
- [internal/entity/user_tenant.go](internal/entity/user_tenant.go)
- [internal/handler/agent.go](internal/handler/agent.go)
- [internal/handler/agent_openai.go](internal/handler/agent_openai.go)
- [internal/handler/agent_test.go](internal/handler/agent_test.go)
- [internal/handler/session_history_test.go](internal/handler/session_history_test.go)
- [internal/permission/database_source.go](internal/permission/database_source.go)
- [internal/permission/types.go](internal/permission/types.go)
- [internal/service/agent.go](internal/service/agent.go)
- [internal/service/agent_deferred_failure_test.go](internal/service/agent_deferred_failure_test.go)
- [internal/service/agent_run_e2e_test.go](internal/service/agent_run_e2e_test.go)
- [internal/service/agent_sessions.go](internal/service/agent_sessions.go)
- [internal/service/agent_test.go](internal/service/agent_test.go)
- [internal/service/bot_completion.go](internal/service/bot_completion.go)
- [internal/service/bot_completion_history_test.go](internal/service/bot_completion_history_test.go)
- [web/src/constants/agent.tsx](web/src/constants/agent.tsx)
- [web/src/pages/agent/canvas/index.tsx](web/src/pages/agent/canvas/index.tsx)
- [web/src/pages/agent/canvas/node/dropdown/accordion-operators.tsx](web/src/pages/agent/canvas/node/dropdown/accordion-operators.tsx)
- [web/src/pages/agent/canvas/node/dropdown/next-step-dropdown.tsx](web/src/pages/agent/canvas/node/dropdown/next-step-dropdown.tsx)
- [web/src/pages/agent/constant/index.tsx](web/src/pages/agent/constant/index.tsx)
- [web/src/pages/agent/context.ts](web/src/pages/agent/context.ts)
- [web/src/pages/agent/form-sheet/form-config-map.tsx](web/src/pages/agent/form-sheet/form-config-map.tsx)
- [web/src/pages/agent/form/agent-form/tool-popover/tool-command.tsx](web/src/pages/agent/form/agent-form/tool-popover/tool-command.tsx)
- [web/src/pages/agent/form/tool-form/constant.tsx](web/src/pages/agent/form/tool-form/constant.tsx)
- [web/src/pages/agent/hooks/use-add-node.ts](web/src/pages/agent/hooks/use-add-node.ts)
- [web/src/pages/agent/hooks/use-agent-tool-initial-values.ts](web/src/pages/agent/hooks/use-agent-tool-initial-values.ts)
- [web/src/pages/agent/hooks/use-cache-chat-log.ts](web/src/pages/agent/hooks/use-cache-chat-log.ts)
- [web/src/pages/agent/hooks/use-show-drawer.tsx](web/src/pages/agent/hooks/use-show-drawer.tsx)
- [web/src/pages/agent/log-sheet/index.tsx](web/src/pages/agent/log-sheet/index.tsx)
- [web/src/pages/agent/log-sheet/tool-timeline-item.tsx](web/src/pages/agent/log-sheet/tool-timeline-item.tsx)
- [web/src/pages/agent/log-sheet/workflow-timeline.tsx](web/src/pages/agent/log-sheet/workflow-timeline.tsx)

</details>



The Agent and Workflow System is the core framework enabling visual creation and execution of AI-powered workflows and autonomous agents in RAGFlow. It integrates a visual canvas-based workflow design with a powerful Go-native runtime execution engine, supporting complex graph topologies, branching, loops, and multi-step reasoning. This system bridges the visual DSL-driven agent model with high-performance execution using the `eino` workflow framework [internal/service/agent.go:33-40]().

This system manages component orchestration, conversation state, variable resolution, and real-time streaming to achieve flexible and extensible agent behaviors. It also tightly interfaces with other subsystems including LLM integration ([LLM Integration System](#5)), REST API services ([Backend API System](#7)), and retrieval ([Retrieval and Search System](#9)).

The functional areas of the Agent and Workflow System are organized into several detailed child pages:

- [Canvas Engine and DSL](#8.1) — manages canvas DSL versions, JSON schema, canvas compile/decode, graph execution model, and workflow storage.
- [Component System Architecture](#8.2) — defines component base abstractions, parameter schemas and validation, registry and wiring, and backend/frontend form parity.
- [Built-in Components and Node Forms](#8.3) — describes standard components including LLM/Agent, Retrieval, Tool, Categorize, Message, Switch, Iteration, Invoke, Code, and Variable operations along with their canvas nodes and configuration forms.
- [Workflow Execution and Streaming](#8.4) — covers the eino-based scheduler, workflowx loop and parallel extensions, multibranch handling, SSE event generation, and frontend agent chat/debug streaming.
- [State and Variable Management](#8.5) — explains the `CanvasState` runtime, variable resolution with namespaces (`sys.*`, `env.*`, `component@output`), prompt editor integration, structured outputs, and global variables.
- [Agent Tools and ReAct Loop](#8.6) — details the internal agent tool registry with 20+ built-in tools, retrieval tool bridges, code execution sandbox tool, MCP tools, and the ReAct multi-step reasoning loop.
- [Canvas API, Templates and Management](#8.7) — provides canvas CRUD and versioning, agent sessions and logs, webhook integrations, sharing and embedding, and agent templates support on the frontend.

---

## Canvas DSL and Graph Model

At the heart of the system is a JSON-based Domain-Specific Language (DSL) persisted via `UserCanvasDAO` [internal/dao/user_canvas.go:70-76]() that describes AI workflows as directed acyclic graphs (DAGs). Each workflow, called a "canvas," contains nodes representing components, connected by edges forming execution paths that include conditionals, loops, and branches [web/src/pages/agent/canvas/index.tsx:86-114]().

The Go structure underlying this DSL is processed across packages such as `internal/agent/canvas` and `internal/service`. Nodes correspond to components defined in the component system; edges define upstream and downstream relations guiding execution order [internal/service/agent.go:76-97]().

### Natural Language to Code Entity Mapping: Canvas Model

```mermaid
graph TD
  subgraph "Natural Language Space"
    CanvasWorkflow["Visual Workflow Canvas (React)"]
    CanvasDSL["Serialized Canvas DSL (JSON)"]
    ExecutionPath["Execution Path (Graph Edges)"]
    CanvasWorkflow --> CanvasDSL
    CanvasDSL --> ExecutionPath
  end

  subgraph "Code Entity Space"
    UserCanvasDao["internal/dao/user_canvas.go::UserCanvasDAO"]
    AgentService["internal/service/agent.go::AgentService"]
    WorkflowRuntime["eino.compose.Workflow (runtime DAG)"]
    
    CanvasDSL --> UserCanvasDao
    UserCanvasDao --> AgentService
    AgentService --> WorkflowRuntime
  end
```

Sources: [internal/dao/user_canvas.go:70-113](), [internal/service/agent.go:76-97]()

For detailed DSL schemas, compilation steps, execution models, and workflow storage, see [Canvas Engine and DSL](#8.1).

---

## Component System Architecture

The component system provides modular units representing functional blocks or operations in workflows, such as LLM invocations, data retrieval, logic switches, and agent nodes [web/src/pages/agent/constant/index.tsx:62-71]().

Components are dynamically instantiated using a registry pattern. Each component defines parameter schemas that support validation, updating, and execution control [web/src/constants/agent.tsx:85-148]().

### Core Component Base

- `Operator` enum — defines standard operator types such as `Begin`, `Retrieval`, `Categorize`, `Message`, and `Switch` [web/src/constants/agent.tsx:85-148]().
- Component forms and node bindings — manage discrete execution units, input-output transformations, and state persistence across frontend components [web/src/pages/agent/canvas/index.tsx:86-114]().

### Natural Language to Code Entity Mapping: Component System

```mermaid
graph TD
  subgraph "Natural Language Space"
    ComponentDef["Visual Component Definition"]
    ParamValidation["Parameter Schema and Validation"]
    ExecutionLifecycle["Component Execution Lifecycle"]
    ComponentDef --> ParamValidation
    ParamValidation --> ExecutionLifecycle
  end

  subgraph "Code Entity Space"
    OperatorEnum["web/src/constants/agent.tsx::Operator"]
    InitialValues["web/src/pages/agent/constant/index.tsx::initialRetrievalValues"]
    NodeRegistry["web/src/pages/agent/canvas/index.tsx::nodeTypes"]

    ParamValidation --> OperatorEnum
    ExecutionLifecycle --> InitialValues
    InitialValues --> NodeRegistry
  end
```

Sources: [web/src/pages/agent/constant/index.tsx:58-112](), [web/src/constants/agent.tsx:85-148](), [web/src/pages/agent/canvas/index.tsx:86-114]()

For full component design, parameter schemas, dynamic registries, and backend/frontend form parity, see [Component System Architecture](#8.2).

---

## Built-in Components and Node Forms

RAGFlow provides a rich set of built-in components covering essential AI workflow patterns:

- **LLM / Agent** — text generation, multi-turn dialogues, reasoning [web/src/pages/agent/constant/index.tsx:62-71]().
- **Retrieval** — vector and keyword search over indexed datasets or memory [web/src/pages/agent/constant/index.tsx:83-112]().
- **Tool** — invocation of external or internal tools (30+ tool types) [web/src/pages/agent/constant/index.tsx:62-71]().
- **Categorize, Message** — data grouping and chat output formatting [web/src/pages/agent/constant/index.tsx:118-133]().
- **Switch, Iteration, Loop** — control flow structures [web/src/pages/agent/canvas/index.tsx:86-114]().
- **Invoke, Code, Variable Ops** — custom code execution and variable management [web/src/pages/agent/canvas/index.tsx:86-114]().

Each component corresponds to a node type on the visual canvas and is backed by configuration mappings enabling rich parameter editing [web/src/pages/agent/canvas/index.tsx:86-114]().

Sources: [web/src/pages/agent/constant/index.tsx:62-133](), [web/src/pages/agent/canvas/index.tsx:86-114]()

For a comprehensive list, parameter configurations, and UI node forms, see [Built-in Components and Node Forms](#8.3).

---

## Workflow Execution and Streaming

The execution engine evaluates visual canvas workflows as directed graphs, respecting concurrency, loops, and branches [internal/service/agent.go:90-97]().

- The core execution is implemented using the **eino** framework, a Go-native composable workflow engine supporting DAGs with lifecycle hooks [internal/service/agent.go:33-40]().
- Execution nodes invoke their corresponding component's logic, yielding streaming responses like partial LLM outputs or token deltas [internal/service/agent.go:165-203]().
- Streaming is delivered via Server-Sent Events (SSE) using specialized emitters like `agentMessageDeltaEmitter` and chatbot frame writers [internal/service/agent.go:172-185](), [internal/service/bot_completion.go:93-157](), enabling real-time chat and debugging experiences.

### Workflow Execution Flow

```mermaid
sequenceDiagram
  participant Frontend as Agent Canvas UI
  participant RESTAPI as Canvas REST API (internal/handler/agent.go)
  participant AgentService as AgentService (internal/service/agent.go)
  participant Workflow as eino.compose.Workflow
  participant Component as Component Instances

  Frontend->>RESTAPI: Run agent request
  RESTAPI->>AgentService: RunAgent(ctx, canvasID, ...)
  AgentService->>Workflow: Build workflow execution DAG
  Workflow->>Component: Execute node body / Invoke()
  Component-->>Workflow: Output events/results
  Workflow-->>AgentService: Streaming RunEvents
  AgentService-->>Frontend: SSE RunEvents stream
```

Sources: [internal/service/agent.go:90-97](), [internal/service/agent.go:172-185](), [internal/service/bot_completion.go:93-157]()

For details on the scheduler, parallel extensions, multibranch handling, and SSE generation, see [Workflow Execution and Streaming](#8.4).

---

## State and Variable Management

The runtime maintains a comprehensive state management layer across workflows:

- **Namespaces**:
  - `sys.*`: System variables like current query (`sys.query`), user ID (`sys.user_id`), conversation turns (`sys.conversation_turns`), files (`sys.files`), history (`sys.history`), and dates (`sys.date`) [web/src/constants/agent.tsx:46-53]().
  - `env.*`: User environment variables.
  - `component@outputKey`: Per-component outputs accessible by downstream nodes.
- Structured outputs and typed variables enable rich inter-component communication.

Sources: [web/src/constants/agent.tsx:46-53]()

For complete details on the `CanvasState` runtime and variable resolution, see [State and Variable Management](#8.5).

---

## Agent Tools and ReAct Loop

The agent leverages a tools ecosystem implementing the ReAct (Reasoning + Acting) pattern:

- Tools encapsulate external or internal functions triggered by the agent — retrieval access, code execution sandboxes, MCP protocol plugins, etc [web/src/pages/agent/constant/index.tsx:62-71]().
- An internal registry manages over 20 built-in tools, allowing dynamic lookup by name and instantiation during agent execution.
- The agent component composes LLM bundles and tool modules to form multi-step reasoning loops with observation and action cycles [internal/service/agent.go:40-45]().

Sources: [internal/service/agent.go:40-45](), [web/src/pages/agent/constant/index.tsx:62-71]()

For details on the tool registry, retrieval tool bridges, code sandbox, and the ReAct reasoning loop, see [Agent Tools and ReAct Loop](#8.6).

---

## Canvas API, Templates and Management

The Canvas API layer provides comprehensive REST handlers and backend services for managing agent canvases:

- CRUD operations and versioning for canvas documents with JSON DSL payloads via `UserCanvasDAO` [internal/dao/user_canvas.go:70-113]().
- Agent session logs and conversation histories via `ListAgentSessionsRequest` and related services [internal/service/agent_sessions.go:41-57]().
- REST endpoints exposed via `AgentHandler` for managing canvases, webhooks, and execution debugging [internal/handler/agent.go:75-108]().

Sources: [internal/dao/user_canvas.go:70-113](), [internal/handler/agent.go:75-108](), [internal/service/agent_sessions.go:41-57]()

For details on canvas CRUD, session management, webhooks, and agent templates, see [Canvas API, Templates and Management](#8.7).

---

## Summary

The Agent and Workflow System in RAGFlow offers an integrated environment for designing and running complex, AI-powered workflows using visual canvas editing backed by a robust Go-native runtime. It supports a variety of components, execution topologies including loops and branches, rich state and variable management, extensible tools, and real-time streaming interfaces.

For full technical details, please refer to the dedicated child pages:

- [Canvas Engine and DSL](#8.1)
- [Component System Architecture](#8.2)
- [Built-in Components and Node Forms](#8.3)
- [Workflow Execution and Streaming](#8.4)
- [State and Variable Management](#8.5)
- [Agent Tools and ReAct Loop](#8.6)
- [Canvas API, Templates and Management](#8.7)

---

