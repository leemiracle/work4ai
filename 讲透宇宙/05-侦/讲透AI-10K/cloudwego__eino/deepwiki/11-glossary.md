<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codedev.yml](.github/.codedev.yml)
- [.github/static/img/eino/react.png](.github/static/img/eino/react.png)
- [.github/static/img/eino/simple_workflow.png](.github/static/img/eino/simple_workflow.png)
- [.github/static/img/eino/tool_call_graph.png](.github/static/img/eino/tool_call_graph.png)
- [README.md](README.md)
- [README.zh_CN.md](README.zh_CN.md)
- [adk/chatmodel.go](adk/chatmodel.go)
- [adk/handler.go](adk/handler.go)
- [adk/handler_test.go](adk/handler_test.go)
- [adk/react.go](adk/react.go)
- [components/model/callback_extra.go](components/model/callback_extra.go)
- [compose/generic_graph.go](compose/generic_graph.go)
- [compose/graph.go](compose/graph.go)
- [compose/graph_test.go](compose/graph_test.go)
- [compose/introspect.go](compose/introspect.go)
- [schema/message.go](schema/message.go)
- [schema/message_test.go](schema/message_test.go)

</details>



## Purpose and Scope
This wiki page defines codebase-specific terms, jargon, abbreviations, and domain concepts that an onboarding engineer needs to know when working with the Eino framework, accompanied by precise code pointers and architectural mappings.

---

## Core Concepts

### Component
The fundamental building block in Eino. Components are modular units that implement specific AI capabilities like `ChatModel`, `Retriever`, or `Embedder`. They follow standard interfaces defined in the component packages and are used as nodes within a graph.
*   **Sources:** [README.md:19-21](), [README.md:134-138]()

### Graph (Orchestration)
A system for connecting multiple components into a directed execution flow. Eino supports both `DAG` (Directed Acyclic Graph) and `Pregel` (supporting cycles) execution modes managed via `runner`. Graphs are defined by adding nodes and connecting them with edges.
*   **Sources:** [compose/graph.go:43-55](), [README.md:94-112]()

### Workflow
A specialized version of a Graph that simplifies data flow through field mapping. Instead of passing a single object between nodes, a Workflow allows for granular mapping of fields from one node's output to another's input using field paths and mapping definitions.
*   **Sources:** [README.md:94-112](), [compose/graph.go:60-61]()

### Agent (ADK)
A higher-level abstraction that uses a `ChatModel` and a set of `Tools` to perform autonomous tasks. The Agent Development Kit (ADK) provides pre-built patterns like `ChatModelAgent` (internal ReAct loop) and `DeepAgent` (hierarchical multi-agent orchestration).
*   **Sources:** [adk/chatmodel.go:39-44](), [README.md:21-23]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ADK** | Agent Development Kit. Tools for building autonomous agents. | [adk/chatmodel.go:39-44]() |
| **FString** | Python-style string formatting (`{variable}`) used in templates. | [schema/message.go:100-101](), [adk/chatmodel.go:171-176]() |
| **Pregel** | A graph execution mode that allows for iterative loops and cycles. | [compose/graph.go:46-47]() |
| **DAG** | Directed Acyclic Graph. A linear or branching flow without cycles. | [compose/graph.go:48-49]() |
| **Lambda** | A custom function wrapped as a graph node. | [compose/graph_test.go:139-141]() |
| **ReAct** | Reason + Act. A pattern where agents alternate between reasoning and tool execution. | [adk/react.go:35-57](), [README.md:67-68]() |
| **SessionValues** | Key-value pairs stored in the context to share data across nodes or format prompts. | [adk/chatmodel.go:173-174]() |
| **ReturnDirectly** | A tool configuration that causes an agent to exit immediately upon tool execution. | [adk/chatmodel.go:139-141](), [adk/react.go:49-50]() |

*   **Sources:** [schema/message.go:100-106](), [compose/graph.go:43-55](), [adk/chatmodel.go:39-141](), [adk/react.go:35-57](), [compose/graph_test.go:139-141]()

---

## Code Entity Mapping

### Natural Language Space to Code Entity Space

The following diagrams map high-level natural language concepts to their specific Go code structures and types within the Eino codebase.

**Message and Tool Concept Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MessageHistory"]
        B["ToolDefinition"]
        C["ExecutionRunner"]
        D["HumanInTheLoop"]
    end

    subgraph "CodeEntitySpace"
        A1["schema.Message"]
        A2["schema.AgenticMessage"]
        B1["schema.ToolInfo"]
        B2["schema.ParamsOneOf"]
        C1["compose.runner"]
        D1["adk.ResumableAgent"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    D --> D1
```
*   **Sources:** [schema/message.go:108-145](), [adk/chatmodel.go:42-44]()

**Agent State and Execution Concept Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        E["AgentState"]
        F["GraphCheckpoint"]
        G["ModelCallbackExtra"]
        H["ToolExecution"]
    end

    subgraph "CodeEntitySpace"
        E1["adk.typedState"]
        F1["compose.checkpoint"]
        G1["model.TokenUsage"]
        H1["adk.InvokableToolCallEndpoint"]
    end

    E --> E1
    F --> F1
    G --> G1
    H --> H1
```
*   **Sources:** [adk/react.go:35-57](), [components/model/callback_extra.go:25-36](), [adk/handler.go:32-35]()

---

## Execution Components

### Task Manager (`taskManager`)
The internal engine responsible for goroutine lifecycle management and node execution. It manages the submission queue and monitors for termination signals across graph runs.
*   **Sources:** [compose/generic_graph.go:123-125]()

### Runner
The compiled instance of a Graph or Workflow (`runner`). It encapsulates the execution logic and provides the primary entry points (`Invoke`, `Transform`) for users.
*   **Sources:** [compose/generic_graph.go:123-157]()

**Data Flow: Graph Invocation & Execution**
```mermaid
sequenceDiagram
    participant U as User
    participant R as "compose.runner"
    participant CM as "channelManager"
    participant TM as "taskManager"

    U->>R: "Invoke(ctx, input, opts...)"
    R->>CM: "initChannelManager(isStream)"
    R->>TM: "initTaskManager(runWrapper, cancel, opts...)"
    R->>TM: "Restore or Start Tasks"
    TM-->>R: "Execution Complete"
    R-->>U: "Result / Error"
```
*   **Sources:** [compose/generic_graph.go:123-157]()

---

## Schema Definitions

### Message Roles
Defined by the `RoleType` string, providing standard roles for conversational messages: `Assistant`, `User`, `System`, and `Tool`.
*   **Sources:** [schema/message.go:108-120]()

### Tool Schema & Parameters
Tools are defined using `ToolInfo`. Parameter requirements are specified via `ParamsOneOf`, supporting OpenAPI-compatible structure conversion.
*   **Sources:** [schema/message.go:131-145]()

### Agent State Persistence
The ADK uses `typedState` (alias `State` for schema messages) to track the internal progress of an agent's ReAct loop, including message history, tool execution results, and remaining iteration counts.
*   **Sources:** [adk/react.go:35-64]()

*   **Sources:** [schema/message.go:108-145](), [adk/react.go:35-64]()