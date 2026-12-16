<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · page 3 Graph Composition System · fetched 2026-11-19 -->

# Graph Composition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/generic_graph.go](compose/generic_graph.go)
- [compose/graph.go](compose/graph.go)
- [compose/graph_test.go](compose/graph_test.go)
- [compose/introspect.go](compose/introspect.go)

</details>



## Purpose and Scope

The Graph Composition System is the core of the Eino framework, providing a flexible, type-safe system for building and compiling computational graphs and workflows. It allows developers to connect diverse components—such as chat models, tools, retrievers, and custom logic—into cohesive execution units. The system handles data flow, concurrent execution, state management, and conditional routing.

This page serves as a high-level entry point for the composition system. For detailed information on specific subsystems, refer to the following child pages:
- **[Graph Construction and Node Types](#3.1)**: Details on `NewGraph`, adding various node types (ChatModel, Lambda, etc.), and managing edges. [compose/generic_graph.go:72](), [compose/graph.go:162]()
- **[Graph Compilation and Type System](#3.2)**: Documentation on the `Compile` method, type checking, DAG validation, and runtime converters. [compose/generic_graph.go:123](), [compose/introspect.go:55]()
- **[Workflow System and Field Mapping](#3.3)**: Explanation of the `Workflow` builder, `FieldMapping` (FromField, ToField), and cross-branch data flow. [compose/workflow.go:61](), [compose/field_mapping.go:65]()
- **[Branching and Conditional Execution](#3.4)**: Details on `GraphBranch`, `AddBranch`, and conditional routing logic. [compose/branch.go:25]()

---

## Core Abstractions

### Graph Structure

The foundational structure is the `graph` struct, which maintains the topology and metadata required for execution.

```go
type graph struct {
    nodes        map[string]*graphNode      // Node definitions and instances
    controlEdges map[string][]string        // Execution dependencies (A must run before B)
    dataEdges    map[string][]string        // Data flow (Output of A is input to B)
    branches     map[string][]*GraphBranch  // Conditional routing logic
    startNodes   []string                   // Entry points from START
    endNodes     []string                   // Exit points to END
    stateType    reflect.Type               // Type of the local state
    // ... validation and compilation state
}
```

| Concept | Description | Code Reference |
|---------|-------------|----------------|
| **START** | Reserved key representing the graph's input entry point. | [compose/graph.go:37]() |
| **END** | Reserved key representing the graph's final output point. | [compose/graph.go:40]() |
| **Node** | A wrapper around a component or lambda with specific input/output types. | [compose/graph.go:58]() |
| **Edge** | A connection defining data or control flow between nodes. | [compose/graph.go:59-60]() |
| **Branch** | A routing mechanism that dynamically selects the next node(s). | [compose/graph.go:61]() |

Sources: [compose/graph.go:36-89]()

### Natural Language to Code Entity Mapping

The following diagram bridges high-level workflow concepts to the specific code entities used in the Eino framework.

**Workflow Concept Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Design Space"
        Flow[""Process User Query""]
        Step1[""Format Prompt""]
        Step2[""Call LLM""]
        Decision[""Is tool needed?""]
    end

    subgraph "Code Entity Space"
        WfEntity["compose.Workflow[I, O]"]
        PromptNode["graph.AddChatTemplateNode()"]
        ModelNode["graph.AddChatModelNode()"]
        BranchEntity["compose.GraphBranch"]
    end

    Flow --> WfEntity
    Step1 --> PromptNode
    Step2 --> ModelNode
    Decision --> BranchEntity
```

Sources: [compose/graph.go:58-61](), [compose/workflow.go:61](), [compose/introspect.go:27-36]()

---

## Execution Modes

Eino supports two primary execution modes, which influence how nodes are triggered and whether cycles are permitted.

| Mode | Type Symbol | Description |
|------|-------------|-------------|
| **Pregel** | `runTypePregel` | Suitable for large-scale processing. Can have cycles. Node triggers on `AnyPredecessor`. | [compose/graph.go:47]() |
| **DAG** | `runTypeDAG` | Directed Acyclic Graph. Node triggers only when `AllPredecessor` complete. | [compose/graph.go:49]() |

**Mode Selection in Code**
```mermaid
graph LR
    Graph["compose.NewGraph()"] --> Pregel["runTypePregel<br/>(Default / Cyclic)"]
    Workflow["compose.NewWorkflow()"] --> DAG["runTypeDAG<br/>(Acyclic / AllPredecessor)"]
```

Sources: [compose/graph.go:45-50](), [compose/workflow.go:43-44]()

---

## Composition Variants

The system provides different entry points depending on the desired level of control and abstraction.

### 1. Graph
The `Graph` variant is the most flexible, allowing for manual edge management and cyclic structures.
- **Constructor**: `NewGraph[I, O](opts ...NewGraphOption)` [compose/generic_graph.go:72]()
- **Key Method**: `AddEdge(start, end)` [compose/generic_graph.go:106]()

### 2. Workflow
The `Workflow` variant focuses on declarative data dependencies and field mapping. It internally uses `runTypeDAG`.
- **Constructor**: `NewWorkflow[I, O](opts ...NewGraphOption)` [compose/workflow.go:61]()
- **Key Method**: `node.AddInput(from, ...FieldMapping)` [compose/workflow.go:179]()

### 3. Chain
A simplified linear graph for sequential processing using a builder pattern.
- **Constructor**: `NewChain[I, O](opts ...NewGraphOption)` [compose/chain.go:37]()
- **Key Method**: `AppendChatModel`, `AppendLambda`, `AppendParallel`, `AppendBranch` [compose/chain.go:165-224]()

---

## Data Flow and Field Mapping

In a `Workflow`, data flow is managed via `FieldMapping`. This allows a node to aggregate inputs from multiple predecessors by mapping specific fields or keys.

| Function | Purpose | Code Reference |
|----------|---------|----------------|
| `FromField(path)` | Maps a predecessor's field to the successor's entire input. | [compose/field_mapping.go:65]() |
| `ToField(path)` | Maps a predecessor's entire output to a specific field in the successor. | [compose/field_mapping.go:73]() |
| `MapFields(from, to)`| Maps a specific field from predecessor to a specific field in successor. | [compose/field_mapping.go:85]() |
| `FieldPath` | Represents a path to a nested field (struct field or map key). | [compose/field_mapping.go:125]() |

**Field Mapping Logic**
```mermaid
graph LR
    NodeA["Node A Output<br/>{ 'user_id': 123 }"]
    NodeB["Node B Output<br/>{ 'query': 'hello' }"]
    Mapping["FieldMapping"]
    NodeC["Node C Input<br/>{ 'id': 123, 'text': 'hello' }"]

    NodeA --> Mapping
    NodeB --> Mapping
    Mapping --> NodeC
    
    style Mapping stroke-dasharray: 5 5
```

Sources: [compose/field_mapping.go:31-90](), [compose/workflow.go:179-192]()

---

## Compilation and Execution

Before a graph can be executed, it must be compiled into a `Runnable`.

1. **Validation**: The system checks for type compatibility between nodes and ensures the graph structure matches the selected `graphRunType`. [compose/graph.go:199-230]()
2. **Runnable Interface**: The resulting `Runnable[I, O]` provides methods for different execution patterns:
   - `Invoke(ctx, input)`: Standard request-response. [compose/generic_graph.go:123]()
   - `Stream(ctx, input)`: Streaming output. [compose/generic_graph.go:123]()
   - `Collect(ctx, inputReader)`: Collect stream input to single output. [compose/generic_graph.go:123]()
   - `Transform(ctx, inputReader)`: Streaming input to streaming output. [compose/generic_graph.go:123]()

**Compilation Lifecycle**
```mermaid
sequenceDiagram
    participant User
    participant Graph as compose.Graph
    participant Compiler as compileAnyGraph
    participant Runnable as compose.Runnable

    User->>Graph: AddNode(), AddEdge()
    User->>Graph: Compile(ctx)
    Graph->>Compiler: compile(ctx, options)
    Compiler->>Compiler: Type Validation & DAG Check
    Compiler-->>Runnable: Return Compiled Instance
    User->>Runnable: Invoke / Stream
```

Sources: [compose/generic_graph.go:110-158](), [compose/graph_run.go:86-109]()

---

## State Management and Checkpointing

Graphs can maintain local state shared across nodes and support interruption/resumption via checkpoints.

- **State Generation**: A function `GenLocalState[S]` generates per-run local state. [compose/generic_graph.go:37-44]()
- **Handlers**: Nodes interact with state via `WithStatePreHandler` and `WithStatePostHandler`. [compose/graph.go:201-225]()
- **Checkpoints**: The system can persist graph execution state to a `CheckPointStore`. [compose/checkpoint.go:52-64]()
- **Interrupts**: External interrupts can be triggered using `WithGraphInterrupt`, which enables automatic input persistence for resumption. [compose/graph_call_options.go:72-85]()

**Checkpoint Data Structure**
| Field | Purpose | Code Reference |
|-------|---------|----------------|
| `Channels` | Persisted data in communication channels. | [compose/checkpoint.go:108]() |
| `Inputs` | Persisted node inputs for rerun/resume. | [compose/checkpoint.go:109]() |
| `State` | The local graph state object. | [compose/checkpoint.go:110]() |
| `SubGraphs` | Recursive checkpoints for nested graphs. | [compose/checkpoint.go:114]() |

Sources: [compose/generic_graph.go:31-62](), [compose/checkpoint.go:107-118](), [compose/graph_call_options.go:54-85]()

---

