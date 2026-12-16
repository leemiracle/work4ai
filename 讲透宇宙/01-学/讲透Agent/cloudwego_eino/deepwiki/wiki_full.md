# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codedev.yml](.github/.codedev.yml)
- [.github/static/img/eino/react.png](.github/static/img/eino/react.png)
- [.github/static/img/eino/simple_workflow.png](.github/static/img/eino/simple_workflow.png)
- [.github/static/img/eino/tool_call_graph.png](.github/static/img/eino/tool_call_graph.png)
- [README.md](README.md)
- [README.zh_CN.md](README.zh_CN.md)

</details>



## Purpose and Scope

Eino is an LLM (Large Language Model) application development framework implemented in Go. It provides abstractions and orchestration mechanisms for building AI agents, workflows, and composed AI systems. The framework draws architectural patterns from LangChain and Google ADK while adhering to Go language conventions and idioms [README.md:15-18]().

This document provides a high-level overview of the Eino framework, its ecosystem structure, core architectural layers, and primary development approaches. For detailed information about fundamental concepts like Components, Agents, Graphs, and streaming, see [Key Concepts](#1.1) (child page). For architectural details about how layers interact, see [Framework Architecture](#1.2) (child page). For getting started examples, see [Quick Start Guide](#1.3) (child page).

**Sources:** [README.md:15-24]()

## Eino Ecosystem

The Eino project consists of four interconnected repositories:

| Repository | Purpose | Contents |
|------------|---------|----------|
| **Eino** (this repository) | Core framework | Type definitions, interfaces, orchestration engine, agent implementations, aspect mechanisms [README.md:164]() |
| **EinoExt** | Concrete implementations | Component implementations for OpenAI, Ollama, Ark, Gemini, Claude, Elasticsearch; callback handlers; evaluators; prompt optimizers [README.md:166]() |
| **Eino Devops** | Development tools | Visualization and debugging tools for graph execution and agent behavior [README.md:168]() |
| **EinoExamples** | Reference applications | Working examples demonstrating patterns and real-world use cases [README.md:170]() |

This separation allows the core framework to remain stable and focused on abstractions while implementations evolve independently in EinoExt. Users typically import both repositories: Eino for abstractions and EinoExt for concrete implementations.

**Sources:** [README.md:158-171](), [README.zh_CN.md:158-171]()

## Repository Structure and Code Organization

**Natural Language to Code Entity Space: Repository Structure**

```mermaid
graph TB
    schema["schema/<br/>message.go: Message, RoleType<br/>tool.go: ToolInfo, ParameterInfo<br/>stream_reader.go: StreamReader[T]"]
    
    components["components/<br/>chatmodel/<br/>retriever/<br/>embedding/<br/>document/"]
    
    tool["components/tool/<br/>base.go: BaseTool<br/>utils/: InferTool, NewTool"]
    
    compose["compose/<br/>graph.go: NewGraph, AddNode<br/>workflow.go: NewWorkflow<br/>graph_run.go: runner struct<br/>tool_node.go: ToolsNode<br/>checkpoint.go: InterruptInfo"]
    
    adk["adk/<br/>chatmodel.go: NewChatModelAgent<br/>agent.go: Agent interface<br/>runner.go: Runner"]
    
    deep["adk/prebuilt/deep/<br/>deep.go: DeepAgent"]
    
    react["adk/react.go: State struct, AgentEvent"]
    
    callbacks["callbacks/<br/>manager.go: Handler interface<br/>handler.go: OnStart, OnEnd"]
    
    internal["internal/<br/>safe/: safe.go<br/>gmap/: map utilities"]
    
    schema --> compose
    schema --> components
    components --> compose
    tool --> compose
    
    compose --> adk
    adk --> deep
    adk --> react
    
    callbacks -.monitors.-> compose
    callbacks -.monitors.-> adk
    
    internal -.supports.-> compose
```

**Sources:** [README.md:164](), [README.zh_CN.md:164]()

**Key code locations:**

| Package | Key Files | Primary Types |
|---------|-----------|---------------|
| `schema/` | `message.go`, `tool.go`, `stream_reader.go` | `Message`, `ToolInfo`, `StreamReader[T]` |
| `components/` | `chatmodel/`, `tool/`, `retriever/`, `embedding/` | `ChatModel`, `BaseTool`, `Retriever`, `Embedding` |
| `compose/` | `graph.go`, `workflow.go`, `graph_run.go`, `tool_node.go` | `Graph[I,O]`, `Workflow`, `runner`, `ToolsNode` |
| `adk/` | `chatmodel.go`, `agent.go`, `runner.go`, `react.go` | `ChatModelAgent`, `Agent`, `Runner`, `State` |
| `adk/prebuilt/` | `deep/deep.go` | `DeepAgent` |
| `callbacks/` | `manager.go`, `handler.go` | `Handler`, `OnStart`, `OnEnd` |

**Sources:** [README.md:164](), [README.zh_CN.md:164]()

## Framework Architecture Overview

Eino is organized into five architectural layers, with external repositories providing implementations and tooling.

**Natural Language to Code Entity Space: Architectural Layers**

```mermaid
graph TB
    subgraph External["External Ecosystem"]
        EinoExt["eino-ext repository<br/>Component implementations:<br/>OpenAI, Claude, Gemini, Ollama"]
        EinoDevops["eino-devops<br/>Visualization & debugging tools"]
        EinoExamples["eino-examples<br/>Reference applications"]
    end
    
    subgraph Layer5["Cross-Cutting Concerns"]
        Streaming["schema.StreamReader[T]<br/>ConcatMessages, StreamReader.Copy"]
        Callbacks["callbacks.Handler<br/>OnStart, OnEnd, OnError"]
        Checkpoint["compose.CheckPoint<br/>InterruptInfo, Resume"]
        Serialization["schema.RegisterName<br/>gob.Register"]
    end
    
    subgraph Layer4["Agent System (ADK)"]
        ChatModelAgent["adk.ChatModelAgent<br/>NewChatModelAgent"]
        DeepAgent["adk.deep.DeepAgent<br/>Multi-agent orchestration"]
        AgentRunner["adk.Runner"]
    end
    
    subgraph Layer3["Composition System"]
        Graph["compose.Graph[I,O]<br/>NewGraph, AddNode, Compile"]
        Workflow["compose.Workflow<br/>Field mapping"]
        Runner["compose.runner<br/>Execution engine"]
        ToolsNode["compose.ToolsNode<br/>Tool executor"]
    end
    
    subgraph Layer2["Component Abstractions"]
        ChatModel["components.model.BaseChatModel<br/>ToolCallingChatModel"]
        Tool["components.tool.BaseTool<br/>InvokableTool, StreamableTool"]
        Retriever["components.retriever.Retriever"]
        Embedding["components.embedding.Embedder"]
    end
    
    subgraph Layer1["Schema Layer"]
        Message["schema.Message<br/>ToolCall, ResponseMeta"]
        ToolInfo["schema.ToolInfo<br/>ParameterInfo, JSONSchema"]
    end
    
    EinoExt -.implements.-> ChatModel
    EinoExt -.implements.-> Tool
    
    ChatModelAgent --> Graph
    DeepAgent --> ChatModelAgent
    ChatModelAgent --> ToolsNode
    
    Graph --> Runner
    Workflow --> Runner
    Runner --> ToolsNode
    
    ChatModel --> Message
    ToolsNode --> Tool
    Tool --> ToolInfo
    
    Runner -.uses.-> Streaming
    Runner -.uses.-> Callbacks
    Runner -.uses.-> Checkpoint
    
    AgentRunner --> ChatModelAgent
```

**Sources:** [README.md:158-171]()

**Layer descriptions:**

1. **Schema Layer** (`schema/`) - Core data structures: `Message`, `ToolInfo`, `StreamReader[T]`, multimodal content types.
2. **Component Abstractions** (`components/`, `tool/`) - Interfaces for AI capabilities: `ChatModel`, `Tool`, `Retriever`, `Embedding`. Concrete implementations in eino-ext [README.md:134-138]().
3. **Composition System** (`compose/`) - Graph and workflow orchestration: `Graph.Compile()`, `runner.run()`, `ToolsNode.Invoke()`, channel management, task scheduling [README.md:94-111]().
4. **Agent System** (`adk/`) - Pre-built agent patterns: `ChatModelAgent` with internal ReAct loop decide when to call tools and when to respond [README.md:31-67](), `DeepAgent` for delegation [README.md:71-92]().
5. **Cross-Cutting Concerns** - Streaming (`StreamReader.Copy`), callbacks (`Handler.OnStart`), checkpoints (`InterruptInfo`), serialization via `schema.RegisterName` and `gob.Register`.

The framework follows dependency inversion: higher layers depend on abstractions in lower layers. User applications interact primarily with Layer 4 (ADK) or Layer 3 (Composition).

**Sources:** [README.md:158-171]()

## Core Programming Model

Eino provides three primary abstractions for building LLM applications. These are introduced briefly here and covered in detail in [Key Concepts](#1.1):

1. **Components** - Interfaces for AI capabilities: `ChatModel`, `BaseTool`, `Retriever`, `Embedding`. Official implementations are available for OpenAI, Ollama, Claude, etc. [README.md:134-138]().
2. **Composition** - Orchestration via `compose.NewGraph[I, O]()` and `compose.Workflow`. Build Directed Acyclic Graphs (DAG) or graphs with cycles (Pregel mode) with nodes, edges, and branches [README.md:98-107](). Compile to a `Runnable` with `Invoke()`, `Stream()`, and `Transform()` methods [README.md:109-110]().
3. **Agents (ADK)** - Pre-built agent patterns: `adk.NewChatModelAgent` (ReAct loop) and `deep.New` (multi-agent orchestration). Agents can decide when to respond or call tools [README.md:31-92]().

**Data Flow:** Messages (`schema.Message`) flow through components and graphs. Tools (`schema.ToolInfo`) define callable functions. Streams (`schema.StreamReader[T]`) enable incremental processing [README.md:140-144]().

**Sources:** [README.md:19-24](), [README.md:31-92](), [README.md:94-111]()

## Development Approaches

Eino provides two complementary ways to build LLM applications, detailed in [Quick Start Guide](#1.3):

* **Approach 1: Agent Development Kit (ADK)** - Build conversational agents with automatic tool-calling loops. Use pre-built patterns like `ChatModelAgent` which decides when to call tools and when to respond internally [README.md:31-67]().
* **Approach 2: Composition Framework** - Build workflows with explicit control flow using graphs and workflows. Nodes are added via `AddLambdaNode`, `AddChatModelNode`, etc., and connected via `AddEdge` [README.md:98-107]().
* **Composability** - The two approaches integrate seamlessly: graphs can be exposed as tools for agents via `graphtool.NewInvokableGraphTool()`, bridging deterministic workflows with autonomous behavior [README.md:113-128]().

**Sources:** [README.md:28-130]()

## Key Framework Capabilities

* **Streaming** - First-class support for incremental processing via `schema.StreamReader[T]`. Eino automatically handles streaming throughout orchestration: concatenating, boxing, merging, and copying streams [README.md:140-144]().
* **Callbacks and Observability** - `callbacks.Handler` interface for lifecycle hooks like `OnStart`, `OnEnd`, `OnError`, `OnStartWithStreamInput`, and `OnEndWithStreamOutput` [README.md:146-150]().
* **Interrupt and Resume (Human-in-the-Loop)** - Any agent or tool can pause execution for human input and resume from a checkpoint. The framework handles state persistence and routing [README.md:152-156]().

**Sources:** [README.md:140-156]()

## Next Steps

- **[Key Concepts](#1.1)** — Deep dive into Components, Agents, Graphs, Tools, and streaming abstractions.
- **[Framework Architecture](#1.2)** — Detailed explanation of layered architecture and internal execution logic.
- **[Quick Start Guide](#1.3)** — Step-by-step examples for building simple agents and workflows.

---

# Page: Key Concepts

# Key Concepts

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

</details>



## Purpose and Scope

This page explains the fundamental concepts that underpin the Eino framework: components, composition, agents (ADK), streaming, callbacks, and human-in-the-loop capabilities. Understanding these core abstractions is essential before working with specific subsystems like graph orchestration, agent development, or tool invocation.

Sources: [README.md:15-24](), [README.md:132-156]()

---

## Conceptual Overview

Eino is built around core architectural modules that work together to enable robust LLM application development in Go:

```mermaid
graph TB
    subgraph "CoreConcepts"
        Components[""Components"<br/>"ChatModel, Tool, Retriever"<br/>"Reusable building blocks""]
        Composition[""Composition"<br/>"Graph, Workflow, Chain"<br/>"Connect components into flows""]
        Agents[""Agents (ADK)"<br/>"ChatModelAgent, DeepAgent"<br/>"Autonomous reasoning loops""]
        Streaming[""Streaming"<br/>"StreamReader, ConcatMessages"<br/>"Automatic stream handling""]
        Callbacks[""Callbacks"<br/>"Handler, OnStart, OnEnd"<br/>"Observability hooks""]
        HITL[""Human-in-the-Loop"<br/>"InterruptSignal, CheckPoint"<br/>"Pause and resume execution""]
    end
    
    Components -->|"assemble into"| Composition
    Components -->|"equipped to"| Agents
    Composition -->|"enables"| Agents
    Streaming -.supports.-> Composition
    Streaming -.supports.-> Agents
    Callbacks -.monitors.-> Composition
    Callbacks -.monitors.-> Agents
    HITL -.controls.-> Composition
    HITL -.controls.-> Agents
```
Sources: [README.md:15-24](), [README.md:132-156]()

---

## Components

**Components** are reusable building blocks that encapsulate specific AI capabilities. Each component implements a standardized Go interface, making them fully interchangeable across different backend providers (e.g., OpenAI, Ollama, Claude) [README.md:20-20]().

### Core Component Types

| Component Type | Interface | Purpose | Examples |
|----------------|-----------|---------|----------|
| **ChatModel** | `model.BaseChatModel` | LLM inference with message history | OpenAI GPT-4, Claude, Ollama [README.md:20-20]() |
| **Tool** | `tool.BaseTool` | Functions that agents can invoke | Web search, calculator, shell [README.md:20-20]() |
| **Retriever** | `retriever.Retriever` | Document/context retrieval | Vector DB search, Elasticsearch [README.md:20-20]() |
| **Embedding** | `embedding.Embedder` | Text-to-vector conversion | OpenAI embeddings, Ark [README.md:136-136]() |
| **ChatTemplate** | `prompt.ChatTemplate` | Message formatting with variables | FString, Jinja2, GoTemplate [README.md:20-20]() |

Sources: [README.md:20-20](), [README.md:136-136]()

### Bridging Natural Language Space to Component Code Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Desc[""Query user salary info""]
        NL_Prompt[""You are a helpful assistant""]
    end

    subgraph "CodeEntitySpace"
        Interface[""[tool.BaseTool]""]
        Invokable[""[tool.InvokableTool]""]
        Streamable[""[tool.StreamableTool]""]
        Info[""[schema.ToolInfo]""]
    end
    
    subgraph "ImplementationSpace"
        Concrete["ConcreteTool<br/>user_salary"]
        Logic["queryUserSalary"]
    end
    
    NL_Desc -.-> Info
    NL_Prompt -.-> Concrete
    
    Interface --> Invokable
    Interface --> Streamable
    Interface --> Info
    Concrete -.implements.-> Interface
    Concrete --> Logic
    
    subgraph "UsageSpace"
        Graph[""[compose.Graph]""]
        Agent["[adk.ChatModelAgent]"]
    end
    
    Interface -->|"used by"| Graph
    Interface -->|"used by"| Agent
```

**Key Implementation Details:**
- `schema.ToolInfo` provides metadata for tool discovery, parameter schema, and documentation [adk/react.go:39-41]().
- `schema.ToolCall` represents the LLM's structured request to execute a tool, including identifier and arguments.
- `compose.ToolsNode` executes these tools within a graph, supporting sequential and parallel execution modes.

Sources: [README.md:134-138](), [adk/chatmodel.go:34-40](), [adk/react.go:39-41]()

---

## Composition

**Composition** is the system for connecting components into executable workflows. Eino uses `Graph` and `Workflow` abstractions to build complex processing logic [README.md:94-97]().

### Composition Primitives

- **Graph**: A collection of nodes connected by directed edges. Supports complex topologies including cycles (`runTypePregel`) or strict DAGs (`runTypeDAG`).
- **Workflow**: A specialized graph builder that simplifies data flow through field mapping and dependency management [README.md:96-97]().

### Graph Construction and Compilation Pipeline

```mermaid
stateDiagram-v2
    [*] --> Construction
    
    state Construction {
        [*] --> NewGraph: "[compose.NewGraph]"
        NewGraph --> AddNodes: "[compose.AddChatModelNode]<br/>[compose.AddToolsNode]<br/>[compose.AddLambdaNode]"
        AddNodes --> AddEdges: "[compose.AddEdge]<br/>[compose.AddBranch]"
    }
    
    Construction --> Compile: "[compose.Graph.Compile]"
    
    state Compile {
        [*] --> TypeCheck: "Validate input/output types"
        TypeCheck --> BuildRunner: "Create internal runner"
    }
    
    Compile --> Runnable: "composableRunnable"
    
    state Runnable {
        [*] --> Execute
        Execute --> Invoke: "Synchronous [Invoke]"
        Execute --> Stream: "Streaming [Stream]"
        Execute --> Transform: "Stream transform [Transform]"
    }
    
    Runnable --> [*]
```

**Key Code Entities:**
- `compose.START` and `compose.END`: Reserved node keys for graph entry and exit boundaries.
- `compose.Graph`: The core generic structure used to define type-safe logic flows [README.md:99-99]().

Sources: [README.md:94-130](), [adk/chatmodel.go:37-37]()

---

## Agents (ADK)

**Agents** are autonomous systems combining `ChatModel` components with execution tools to solve open-ended tasks. The Agent Development Kit (ADK) provides structured agent patterns [README.md:21-21]().

### Bridging Natural Language Intents to Agent Code Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserIntent[""Analyze sales report and plot chart""]
        SubTask[""Research competitor pricing""]
    end

    subgraph "CodeEntitySpace"
        AgentInterface[""[adk.Agent]""]
        ChatModelAgent[""[adk.TypedChatModelAgent]""]
        DeepAgent[""[deep.New]""]
        Runner[""[adk.Runner]""]
    end
    
    subgraph "ConfigurationSpace"
        AgentConfig[""[adk.ChatModelAgentConfig]""]
        ToolsConfig[""[adk.ToolsConfig]""]
    end

    UserIntent -.-> Runner
    SubTask -.-> DeepAgent
    
    ChatModelAgent -.implements.-> AgentInterface
    DeepAgent -.implements.-> AgentInterface
    
    ChatModelAgentConfig --> ChatModelAgent
    ToolsConfig --> ChatModelAgent
    Runner -->|"queries"| AgentInterface
```

### ChatModelAgent ReAct Loop

The agent manages the continuous loop between model reasoning, tool invocation, and reflection [README.md:67-67]().

```mermaid
graph LR
    UserInput["User Input"]
    ModelThink["[model.BaseChatModel]<br/>Decide: tool or response"]
    ToolCall["[compose.ToolsNode]<br/>Execute tools"]
    ModelReflect["[model.BaseChatModel]<br/>Process results"]
    Response["Final Response"]
    
    UserInput --> ModelThink
    ModelThink -->|"tool_calls"| ToolCall
    ToolCall --> ModelReflect
    ModelReflect -->|"more tools needed"| ToolCall
    ModelThink -->|"direct response"| Response
    ModelReflect -->|"task complete"| Response
```

**Key Agent Data Structures:**
- `adk.TypedChatModelAgent`: The generic agent implementation supporting both standard messages and `AgenticMessage` [adk/chatmodel.go:42-43]().
- `adk.ChatModelAgentContext`: Provides runtime context for middleware execution, allowing instruction and tool modification [adk/handler.go:87-108]().
- `adk.typedState`: Manages agent execution history, tool lists, and iteration counters internally [adk/react.go:35-57]().

Sources: [README.md:29-92](), [adk/chatmodel.go:42-43](), [adk/react.go:35-63](), [adk/handler.go:87-108]()

---

## Streaming

**Streaming** is a first-class citizen in Eino. The framework automatically handles chunk aggregation, boxing, merging, and stream copying as data moves between graph nodes [README.md:140-142]().

### Stream Processing Architecture

Eino uses `schema.StreamReader[T]` to represent chunked data streams across components.

```mermaid
graph TB
    subgraph "StreamTypes"
        SR[""[schema.StreamReader[T]]<br/>Generic stream reader""]
        MessageStream["StreamReader[[]*schema.Message]<br/>LLM token stream"]
    end
    
    subgraph "StreamOperations"
        Concat["Stream Concatenation<br/>Merge chunks into single object"]
    end
    
    subgraph "AutomaticHandling"
        GraphExec["Graph.Stream()<br/>Auto-stream routing"]
    end
    
    MessageStream --> Concat
    SR --> GraphExec
    SR --> Concat
```

Sources: [README.md:140-144](), [adk/handler.go:38-42]()

---

## Callbacks and Human-in-the-Loop

### Callbacks and Aspect System
Callbacks allow injecting cross-cutting logic (logging, metrics, tracing) at fixed execution hooks: `OnStart`, `OnEnd`, `OnError`, `OnStartWithStreamInput`, and `OnEndWithStreamOutput` across components, graphs, and agents [README.md:146-150]().

### Human-in-the-Loop (HITL)
Eino supports pausing graph or agent execution when encountering safety barriers or requiring explicit human approvals, persisting state in checkpointers, and resuming execution transparently [README.md:152-155]().

Sources: [README.md:146-156](), [adk/chatmodel.go:125-134]()

---

# Page: Framework Architecture

# Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codedev.yml](.github/.codedev.yml)
- [.github/static/img/eino/react.png](.github/static/img/eino/react.png)
- [.github/static/img/eino/simple_workflow.png](.github/static/img/eino/simple_workflow.png)
- [.github/static/img/eino/tool_call_graph.png](.github/static/img/eino/tool_call_graph.png)
- [README.md](README.md)
- [README.zh_CN.md](README.zh_CN.md)
- [compose/generic_graph.go](compose/generic_graph.go)
- [compose/graph.go](compose/graph.go)
- [compose/graph_test.go](compose/graph_test.go)
- [compose/introspect.go](compose/introspect.go)

</details>



## Purpose and Scope

This document describes Eino's overall architectural design, explaining how its core pillars—Component Abstractions, Orchestration Framework, and Agent Development Kit (ADK)—interact with the underlying type system, schema layer, and cross-cutting services. It details the layered structure of the framework, repository boundaries, and the data flow patterns governing execution from raw components to compiled runnables.

**Sources:**
- [README.md:15-25]()
- [README.md:158-171]()

---

## Three-Pillar Architecture Overview

Eino is structured around three foundational pillars that compose hierarchically:

| Pillar | Purpose | Key Abstractions & Packages |
|--------|---------|----------------------------|
| **Component Abstractions** | Reusable, stateless or stateful building blocks for LLM tasks | `model.BaseChatModel`, `tool.BaseTool`, `retriever.Retriever`, `embedding.Embedder`, `prompt.ChatTemplate` |
| **Orchestration Framework** | Type-safe composition system for building chains, directed acyclic graphs (DAGs), and pregel cyclic execution networks | `compose.Chain`, `compose.Graph`, `compose.Workflow`, `compose.Runnable` |
| **Agent Development Kit (ADK)** | High-level autonomous agent runtime supporting ReAct loops, multi-agent coordination, and human-in-the-loop workflows | `adk.Agent`, `adk.Runner`, `adk.ChatModelAgent`, `deep.DeepAgent` |

Components serve as standalone units of execution, while the orchestration layer provides compile-time type verification, stream propagation, and concurrency control. The ADK leverages the orchestration engine to implement complex agentic behaviors.

**Sources:**
- [README.md:19-23]()
- [README.md:134-156]()

---

## Architectural Layer Diagram

The following diagram bridges the "Natural Language Space" of architectural concepts to the "Code Entity Space" of specific Go packages, interfaces, and types across the Eino repository ecosystem.

### Title: Eino Ecosystem and Core Stack Architecture

```mermaid
graph TB
    subgraph External["External Ecosystem"]
        EinoExt["eino-ext<br/>Component Implementations"]
        EinoDevops["eino-devops<br/>Visual Development Tools"]
        EinoExamples["eino-examples<br/>Application Examples"]
    end

    subgraph Core["Eino Core Repository"]
        subgraph Schema["Core Schema Layer"]
            Message["schema.Message<br/>(multimodal content)"]
            ToolInfo["schema.ToolInfo<br/>(tool schemas)"]
            StreamReader["schema.StreamReader[T]<br/>(async streaming)"]
            Callbacks["callbacks.Handler<br/>(aspect injection)"]
        end

        subgraph Components["Component Abstractions Layer"]
            ChatModel["model.BaseChatModel<br/>model.ToolCallingChatModel"]
            Tool["tool.BaseTool<br/>tool.InvokableTool"]
            Template["prompt.ChatTemplate"]
            Retriever["retriever.Retriever"]
            Embedder["embedding.Embedder"]
            Lambda["compose.AnyLambda"]
        end

        subgraph Orchestration["Orchestration Framework"]
            Chain["compose.Chain<br/>(sequential)"]
            Graph["compose.Graph<br/>(cyclic/acyclic DAG)"]
            Workflow["compose.Workflow<br/>(field mapping)"]
            Runnable["compose.Runnable<br/>(compiled output)"]
        end

        subgraph ADK["Agent Development Kit"]
            AgentInterface["adk.Agent<br/>(interface)"]
            Runner["adk.Runner<br/>(lifecycle)"]
            ChatModelAgent["adk.ChatModelAgent<br/>(ReAct)"]
            DeepAgent["deep.DeepAgent<br/>(task orchestration)"]
        end
    end

    Message --> ChatModel
    Message --> Tool
    Message --> Template
    ToolInfo --> Tool
    StreamReader --> ChatModel
    StreamReader --> Retriever
    Callbacks --> Orchestration

    ChatModel --> Graph
    Tool --> Graph
    Template --> Chain
    Retriever --> Graph
    Lambda --> Workflow

    Graph -.-> ChatModelAgent
    Graph -.-> DeepAgent
    Runnable --> AgentInterface

    EinoExt -.-> ChatModel
    EinoExt -.-> Tool
    EinoDevops -.-> Graph
    EinoExamples -.-> ChatModelAgent

    Runner --> AgentInterface
    AgentInterface --> ChatModelAgent
    AgentInterface --> DeepAgent
```

**Sources:**
- [README.md:158-171]()
- [compose/graph.go:57-89]()
- [compose/generic_graph.go:78-95]()

---

## Component Abstractions Layer

The Component Abstractions layer defines standard interfaces for fundamental LLM application blocks. Each component enforces distinct I/O signatures and streaming paradigms.

### Title: Component Abstraction Interfaces

```mermaid
graph LR
    subgraph ModelPkg["components/model"]
        BaseChatModel["model.BaseChatModel<br/>Generate(ctx, messages)"]
        ToolCallingChatModel["model.ToolCallingChatModel<br/>BindTools(tools)"]
    end

    subgraph ToolPkg["components/tool"]
        BaseTool["tool.BaseTool<br/>Info() ToolInfo"]
        InvokableTool["tool.InvokableTool<br/>InvokableRun(ctx, args)"]
        StreamableTool["tool.StreamableTool<br/>StreamableRun(ctx, args)"]
    end

    subgraph RetrieverPkg["components/retriever"]
        Retriever["retriever.Retriever<br/>Retrieve(ctx, query)"]
    end

    subgraph EmbeddingPkg["components/embedding"]
        Embedder["embedding.Embedder<br/>EmbedStrings(ctx, texts)"]
    end

    subgraph PromptPkg["components/prompt"]
        ChatTemplate["prompt.ChatTemplate<br/>Format(ctx, input)"]
    end

    subgraph ComposePkg["compose"]
        Lambda["compose.AnyLambda<br/>(Lambda Nodes)"]
    end

    ToolCallingChatModel -.-> BaseChatModel
    InvokableTool -.-> BaseTool
    StreamableTool -.-> BaseTool
```

### Component Characteristics

| Characteristic | Description | Implementation |
|----------------|-------------|----------------|
| **Type-Safe I/O** | Explicit input and output types via Go generics | Generic type parameters on component wrappers |
| **Streaming Support** | Framework-level stream handling and boxing | `schema.StreamReader[T]` and automatic concatenation |
| **Context Propagation** | Context flows through execution methods | `context.Context` as first parameter |
| **Option Pattern** | Runtime configuration injection | Variadic `...Option` parameters |
| **Callback Injection** | Aspect-oriented logging, metrics, and tracing | Via `callbacks.Handler` embedded in context |

**Sources:**
- [README.md:134-144]()
- [README.md:146-150]()
- [compose/graph.go:26-31]()

---

## Orchestration Framework

The Orchestration Framework provides robust APIs for combining components into executable pipelines and graphs. All composite constructs compile into a unified `compose.Runnable[I, O]` interface supporting four execution paradigms: `Invoke`, `Stream`, `Collect`, and `Transform`.

### Orchestration Paradigms

1.  **Chain**: Linear, sequential pipelines where each node's output feeds directly into the subsequent node.
2.  **Graph**: Complex networks supporting branching, loops, and arbitrary node connections. Supports `runTypePregel` for cyclic processing and `runTypeDAG` for directed acyclic execution [compose/graph.go:45-49]().
3.  **Workflow**: High-level builder utilizing field mapping (`FieldMapping`) to manage data flow between nodes with non-identical schema types.

### Title: Graph Orchestration and Execution Engine

The compilation process takes raw graph definitions, validates DAG structures and type compatibility via `compileAnyGraph` [compose/generic_graph.go:127-158](), triggers introspection callbacks via `GraphCompileCallback` [compose/introspect.go:55-57](), and instantiates a managed execution runner.

```mermaid
graph TB
    subgraph Construction["Graph Construction<br/>(compose.NewGraph)"]
        AddNode["AddChatModelNode<br/>AddToolsNode<br/>AddLambdaNode"]
        AddEdge["AddEdge(from, to)<br/>(compose.Graph.AddEdge)"]
        AddBranch["AddBranch(from, branch)"]
    end

    subgraph Compilation["Compilation<br/>(compose.Graph.Compile)"]
        Validate["DAG Validation<br/>Type Checking<br/>(compileAnyGraph)"]
        CreateRunner["runner struct<br/>(Execution Engine)"]
        CompileCB["GraphCompileCallback.OnFinish<br/>(introspect.go)"]
    end

    subgraph Execution["Runtime Execution<br/>(runner.run)"]
        TaskManager["taskManager<br/>(Concurrency Control)"]
        ChannelManager["channelManager<br/>(Data Routing)"]
        NodeLogic["Execute Node<br/>(Invoke/Stream)"]
    end

    AddNode --> AddEdge
    AddEdge --> AddBranch
    AddBranch --> Validate
    Validate --> CreateRunner
    CreateRunner --> TaskManager
    TaskManager --> ChannelManager
    ChannelManager --> NodeLogic
    Validate -.-> CompileCB
```

**Sources:**
- [compose/graph.go:43-89]()
- [compose/graph.go:162-230]()
- [compose/generic_graph.go:72-158]()
- [compose/introspect.go:55-57]()
- [README.md:94-111]()

---

## Agent Development Kit (ADK) System

The ADK provides high-level abstractions for building autonomous agents, multi-agent frameworks, and stateful human-in-the-loop workflows.

### Title: ADK Architecture and State Persistence

```mermaid
graph TB
    subgraph PublicAPI["adk Package"]
        Runner["adk.NewRunner<br/>(Lifecycle & Sessions)"]
        AgentInterface["adk.Agent<br/>(Interface)"]
    end

    subgraph AgentImpls["Agent Implementations"]
        ChatModelAgent["adk.NewChatModelAgent<br/>(ReAct Graph)"]
        DeepAgent["deep.New<br/>(Hierarchical Tasking)"]
    end

    subgraph State["State & Persistence"]
        Checkpoints["Checkpoint Store<br/>(Interrupt/Resume)"]
        History["Message History<br/>(Context Management)"]
        ReActState["adk.State<br/>(Runtime State)"]
    end

    Runner --> AgentInterface
    AgentInterface --> ChatModelAgent
    AgentInterface --> DeepAgent
    ChatModelAgent --> Checkpoints
    ChatModelAgent --> History
    ChatModelAgent --> ReActState
```

### Key ADK Constructs

*   **ChatModelAgent**: The standard agent implementation managing the ReAct loop (model evaluation, tool dispatch, response generation) internally via a compiled graph.
*   **DeepAgent**: Orchestrates complex problem decomposition, sub-agent delegation, and progress tracking across multi-agent setups [README.md:71-92]().
*   **Runner (`adk.Runner`)**: Manages agent lifecycle execution, session isolation, and event iterator streams [README.md:43-51]().
*   **Interrupt/Resume**: Pauses execution state for external approval and restores context precisely from persistent checkpoints [README.md:152-156]().

**Sources:**
- [README.md:21]()
- [README.md:29-92]()
- [README.md:152-156]()

---

## Core Schema Layer

The core schema layer provides unified data structures consumed across all framework layers, ensuring interoperability between components, graphs, and agents.

*   **`schema.Message`**: Represents multimodal content, roles (`User`, `Assistant`, `System`, `Tool`), and structured tool calls.
*   **`schema.ToolCall`**: Encapsulates tool invocation metadata including unique IDs, functions, and argument payloads.
*   **`schema.StreamReader[T]`**: The fundamental asynchronous stream reading primitive used throughout stream processing.
*   **`schema.FormatType`**: Specifies templating formats (`FString`, `GoTemplate`, `Jinja2`) for prompt construction.

**Sources:**
- [README.md:164]()
- [compose/graph_test.go:47-49]()

---

## Cross-Cutting Concerns

Cross-cutting services span across component boundaries, orchestration runners, and agent loops.

### Stream Processing

Eino's orchestration engine automatically manages stream transformations, including stream concatenation (`ConcatMessages`), boxing, merging, and copying as chunks propagate between graph nodes. Components implement only the streaming semantics relevant to their domain; the framework handles stream lifecycle and propagation.

### Callback and Aspect System

The callback framework enables tracing, metrics collection, and logging across execution boundaries via `callbacks.Handler`. Interceptors hook into distinct lifecycle stages (`OnStart`, `OnEnd`, `OnError`, `OnStartWithStreamInput`, `OnEndWithStreamOutput`) across components, graphs, and agent runners [README.md:146-150]().

### Ecosystem Modularization

The Eino framework is distributed across modular repositories:
*   **Eino Core (`github.com/cloudwego/eino`)**: Abstractions, orchestration engine, streaming, and ADK [README.md:164]().
*   **EinoExt (`github.com/cloudwego/eino-ext`)**: Official component integrations (OpenAI, Claude, Ollama, etc.) and handlers [README.md:166]().
*   **Eino Devops**: Visual development and inspection utilities [README.md:168]().
*   **EinoExamples**: Reference applications and integration patterns [README.md:170]().

**Sources:**
- [README.md:140-171]()
- [compose/graph_test.go:231-260]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codedev.yml](.github/.codedev.yml)
- [.github/static/img/eino/react.png](.github/static/img/eino/react.png)
- [.github/static/img/eino/simple_workflow.png](.github/static/img/eino/simple_workflow.png)
- [.github/static/img/eino/tool_call_graph.png](.github/static/img/eino/tool_call_graph.png)
- [README.md](README.md)
- [README.zh_CN.md](README.zh_CN.md)
- [components/prompt/callback_extra.go](components/prompt/callback_extra.go)
- [components/prompt/interface.go](components/prompt/interface.go)
- [components/types.go](components/types.go)
- [compose/chain.go](compose/chain.go)
- [compose/chain_branch.go](compose/chain_branch.go)
- [compose/chain_parallel.go](compose/chain_parallel.go)
- [compose/chain_test.go](compose/chain_test.go)
- [compose/component_to_graph_node.go](compose/component_to_graph_node.go)

</details>



This page provides practical examples for getting started with Eino. It demonstrates how to create agents and workflows using core APIs, bridging conceptual understanding with concrete code patterns.

## Prerequisites

To get started with Eino, ensure your environment meets the following requirements:
- Go version requirements [README.zh_CN.md:178-178]()
- Core and extension module dependencies [README.md:19-23]()

Install the packages via `go get`:
```bash
go get github.com/cloudwego/eino
go get github.com/cloudwego/eino-ext
```

Sources: [README.md:19-23](), [README.zh_CN.md:177-179]()

---

## Creating a Basic ChatModelAgent

The simplest way to initialize an agent in Eino is using `adk.NewChatModelAgent`. This sets up an agent backed by a chat model capable of multi-turn conversations and instruction-following.

### Instantiation Pattern

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt[""Who are you?""]
        SystemInstr[""You are a helpful assistant""]
    end

    subgraph "CodeEntitySpace"
        ModelConfig[""openai.ChatModelConfig(Model: 'gpt-4o')""]
        ChatModel[""openai.NewChatModel()""]
        AgentConfig[""adk.ChatModelAgentConfig(Model)""]
        Agent[""adk.NewChatModelAgent()""]
        Runner[""adk.NewRunner()""]
        
        ModelConfig --> ChatModel
        ChatModel --> AgentConfig
        AgentConfig --> Agent
        Agent --> Runner
    end
    
    SystemInstr -.->|"Instruction field"| AgentConfig
    UserPrompt -.->|"runner.Query()"| Runner
```
**Diagram: ChatModelAgent Creation Flow**

Sources: [README.md:33-52](), [README.zh_CN.md:33-52]()

### Code Usage Pattern

1. Initialize a chat model instance using `openai.NewChatModel` [README.md:34-37]().
2. Populate `adk.ChatModelAgentConfig` with the model reference [README.md:39-41]().
3. Call `adk.NewChatModelAgent()` to construct the agent entity [README.md:39-41]().
4. Wrap the agent in an `adk.NewRunner` to execute queries [README.md:43-44]().

Sources: [README.md:33-44](), [README.zh_CN.md:33-44]()

---

## Adding Tools to an Agent

Tools extend an agent's functional capabilities (such as fetching weather data or executing calculations). The agent automatically manages the ReAct loop to determine when tool invocation is required [README.md:54-67]().

### Tool Integration Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Capability[""Check the current weather in Tokyo""]
    end

    subgraph "CodeEntitySpace"
        Tool[""tool.BaseTool(weatherTool)""]
        TNConfig[""compose.ToolsNodeConfig(Tools)""]
        AgentConfig[""adk.ChatModelAgentConfig(ToolsConfig)""]
        Agent[""adk.ChatModelAgent""]
        
        Tool --> TNConfig
        TNConfig --> AgentConfig
        AgentConfig --> Agent
    end

    Capability -.->|"Tool schema description"| Tool
```
**Diagram: Tool Configuration and Entity Association**

Sources: [README.md:54-67](), [README.zh_CN.md:54-67](), [.github/.codedev.yml:30-31]()

### Configuration Example

Tools are passed through `ToolsConfig` within the agent configuration [README.md:56-65](). 

```go
agent, _ := adk.NewChatModelAgent(ctx, &adk.ChatModelAgentConfig{
    Model: chatModel,
    ToolsConfig: adk.ToolsConfig{
        ToolsNodeConfig: compose.ToolsNodeConfig{
            Tools: []tool.BaseTool{weatherTool, calculatorTool},
        },
    },
})
```

Sources: [README.md:56-65](), [README.zh_CN.md:56-65]()

---

## Running an Agent and Processing Results

Agents are executed via `adk.Runner`, which exposes a `Query` method returning an iterator for event streams [README.md:43-52]().

### Event Processing Pattern

```go
runner := adk.NewRunner(ctx, adk.RunnerConfig{Agent: agent})
iter := runner.Query(ctx, "Hello, who are you?")
for {
    event, ok := iter.Next()
    if !ok {
        break
    }
    fmt.Println(event.Message.Content)
}
```

Sources: [README.md:43-52](), [README.zh_CN.md:43-52]()

---

## Building Workflows with Compose

For precise deterministic execution control over data flows, Eino provides the `compose` package for building graphs and workflows [README.md:94-96]().

### Graph Construction Pattern

```mermaid
graph LR
    START[""compose.START""]
    Validate["""validate" LambdaNode""]
    Generate["""generate" ChatModelNode""]
    Format["""format" LambdaNode""]
    END[""compose.END""]
    
    START --> Validate
    Validate --> Generate
    Generate --> Format
    Format --> END
```
**Diagram: Simple Workflow Graph**

Sources: [README.md:98-107](), [README.zh_CN.md:98-107]()

### Manual Orchestration Example

1. Instantiate a graph using `compose.NewGraph[I, O]()` [README.md:99-99]().
2. Add nodes via methods like `AddLambdaNode` and `AddChatModelNode` [README.md:100-102]().
3. Connect nodes with `AddEdge` referencing `compose.START` and `compose.END` [README.md:104-107]().
4. Compile and invoke [README.md:109-110]().

```go
graph := compose.NewGraph[*Input, *Output]()
graph.AddLambdaNode("validate", validateFn)
graph.AddChatModelNode("generate", chatModel)
graph.AddLambdaNode("format", formatFn)

graph.AddEdge(compose.START, "validate")
graph.AddEdge("validate", "generate")
graph.AddEdge("generate", "format")
graph.AddEdge("format", compose.END)

runnable, _ := graph.Compile(ctx)
result, _ := runnable.Invoke(ctx, input)
```

Sources: [README.md:98-111](), [README.zh_CN.md:98-111]()

---

## Exposing Graphs as Tools

Eino allows wrapping compiled graphs as standard tools using `graphtool`, merging deterministic pipelines with autonomous agent decision-making [README.md:113-128]().

```go
tool, _ := graphtool.NewInvokableGraphTool(graph, "data_pipeline", "Process and validate data")

agent, _ := adk.NewChatModelAgent(ctx, &adk.ChatModelAgentConfig{
    Model: chatModel,
    ToolsConfig: adk.ToolsConfig{
        ToolsNodeConfig: compose.ToolsNodeConfig{
            Tools: []tool.BaseTool{tool},
        },
    },
})
```

Sources: [README.md:115-128](), [README.zh_CN.md:115-128]()

---

## Multi-Agent Orchestration with DeepAgent

For complex workflows, `DeepAgent` decomposes prompts into structured tasks, assigns them to specialized sub-agents, and tracks progress [README.md:71-74]().

```go
deepAgent, _ := deep.New(ctx, &deep.Config{
    ChatModel: chatModel,
    SubAgents: []adk.Agent{researchAgent, codeAgent},
    ToolsConfig: adk.ToolsConfig{
        ToolsNodeConfig: compose.ToolsNodeConfig{
            Tools: []tool.BaseTool{shellTool, pythonTool, webSearchTool},
        },
    },
})

runner := adk.NewRunner(ctx, adk.RunnerConfig{Agent: deepAgent})
iter := runner.Query(ctx, "Analyze the sales data in report.csv and generate a summary chart")
```

Sources: [README.md:76-88](), [README.zh_CN.md:76-88]()

---

## Next Steps

- **Component Ecosystem**: Review available implementations in [EinoExt](https://github.com/cloudwego/eino-ext) [README.md:134-138]().
- **Stream Processing**: Read about stream concatenation and management [README.md:140-144]().
- **Human-in-the-Loop**: Implement interruptions and resumption flows [README.md:152-156]().

Sources: [README.md:132-158](), [README.zh_CN.md:132-158]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/model/callback_extra.go](components/model/callback_extra.go)
- [schema/message.go](schema/message.go)
- [schema/message_test.go](schema/message_test.go)

</details>





## Purpose and Scope

This document provides a high-level overview of the fundamental data types and schemas that flow through the Eino system. These core structures form the foundation for conversational AI interactions, templating, tool invocations, stream processing, and advanced agentic protocols.

The core data structures are primarily defined in the `schema` package and are categorized into several functional areas:
- **Message Schema**: Conversational data, roles, multimodal inputs/outputs, and tool calls. For details, see [Message Schema](#2.1).
- **Message Formatting and Templating**: Rendering templates with variables using multiple template engines. For details, see [Message Formatting and Templating](#2.2).
- **Tool Schema and Parameters**: Defining tool interfaces and parameters compatible with OpenAPI and JSON Schema. For details, see [Tool Schema and Parameters](#2.3).
- **Stream Processing**: Stream readers and chunk concatenation functions for automatic stream handling. For details, see [Stream Processing](#2.4).
- **AgenticMessage Protocol**: Advanced message schemas supporting reasoning blocks, multi-tool workflows, and model-specific extensions. For details, see [AgenticMessage Protocol](#2.5).

Sources: [schema/message.go:1-120](), [schema/agentic_message.go:1-83](), [schema/tool.go:1-143]()

---

## Core Data Categories Overview

Eino organizes its data structures into distinct categories to support modular LLM application development:

| Category | Key Structures | Primary File | Purpose |
|----------|---------------|--------------|---------|
| **Message System** | `Message`, `RoleType`, `ToolCall` | [schema/message.go:92-145]() | Represents standard conversational exchanges and tool interactions. |
| **Agentic Protocol** | `AgenticMessage`, `ContentBlock`, `AgenticRoleType` | [schema/agentic_message.go:63-100]() | Advanced protocol for reasoning, MCP tools, and multimodal agent workflows. |
| **Message Formatting**| `MessagesTemplate`, `FormatType` | [schema/message.go:96-106]() | Defines how messages are rendered using engines like GoTemplate or Jinja2. |
| **Tool Definitions** | `ToolInfo`, `ParamsOneOf`, `ParameterInfo` | [schema/tool.go:128-143]() | Defines tool interfaces, parameters, and validation schemas. |
| **Stream Processing** | `StreamReader[T]`, `ConcatMessages` | [schema/message.go:40-48]() | Handling of streaming chunks and their reconstruction into complete objects. |

Sources: [schema/message.go:40-145](), [schema/agentic_message.go:38-100](), [schema/tool.go:31-143]()

---

## Message System Architecture

The Message system is the central data structure for all conversational interactions. It supports both standard LLM interactions and the structured `AgenticMessage` protocol.

### Diagram: Message System Code-to-Concept Mapping

```mermaid
graph TB
    subgraph "Code Entity Space: schema/message.go & agentic_message.go"
        Message["struct Message"]
        AgenticMessage["struct AgenticMessage"]
        RoleType["type RoleType string"]
        AgenticRoleType["type AgenticRoleType string"]
        ContentBlock["struct ContentBlock"]
        ToolCall["struct ToolCall"]
        
        Message --> RoleType
        Message --> ToolCall
        AgenticMessage --> AgenticRoleType
        AgenticMessage --> ContentBlock
    end
    
    subgraph "Natural Language Space"
        UserRole["User role"]
        AssistantRole["Assistant role"]
        ToolResult["Tool execution result"]
        Reasoning["Model internal reasoning"]
        MCP["MCP Tool Protocol"]
    end
    
    RoleType -.-> UserRole
    AgenticRoleType -.-> AssistantRole
    ToolCall -.-> ToolResult
    ContentBlock -.-> Reasoning
    ContentBlock -.-> MCP
```

For detailed specifications on the `Message` struct, roles, multimodal inputs, and tool calls, see [Message Schema](#2.1). For advanced agentic workflows involving reasoning and content blocks, see [AgenticMessage Protocol](#2.5).

Sources: [schema/message.go:108-120](), [schema/agentic_message.go:38-83]()

---

## Tool System Architecture

The Tool system defines how external functions are described and validated. It includes support for standard tool calling, parameter schemas, and tool choice configuration.

### Diagram: Tool Schema to OpenAPI Mapping

```mermaid
graph TB
    subgraph "Code Entity Space: schema/tool.go"
        ToolInfo["struct ToolInfo"]
        ParamsOneOf["struct ParamsOneOf"]
        ParameterInfo["struct ParameterInfo"]
        ToJSONSchema["func ToJSONSchema()"]
        DataType["type DataType string"]
        ToolChoice["type ToolChoice string"]
        
        ToolInfo --> ParamsOneOf
        ParamsOneOf --> ParameterInfo
        ParamsOneOf --> ToJSONSchema
        ParameterInfo --> DataType
    end
    
    subgraph "Natural Language Space"
        ToolDesc["Tool description and identity"]
        ArgSchema["Argument definitions"]
        OpenAPI["OpenAPI / JSON Schema output"]
        JsonTypes["Data type enumeration"]
        ForcedChoice["Forced tool calling rules"]
    end
    
    ToolInfo -.-> ToolDesc
    ParameterInfo -.-> ArgSchema
    ToJSONSchema -.-> OpenAPI
    DataType -.-> JsonTypes
    ToolChoice -.-> ForcedChoice
```

For complete documentation on parameter definitions, `ToolInfo`, and OpenAPI conversion, see [Tool Schema and Parameters](#2.3).

Sources: [schema/tool.go:31-65](), [schema/tool.go:121-143]()

---

## Stream Processing and Concatenation

Eino provides robust stream processing capabilities via `StreamReader[T]` and an automatic chunk concatenation mechanism. The framework registers concatenation functions for messages, message arrays, agentic messages, and tool results during package initialization [schema/message.go:40-48]().

For detailed mechanics on stream readers, concatenation algorithms, and stream handling throughout the framework, see [Stream Processing](#2.4).

Sources: [schema/message.go:40-48](), [schema/message_test.go:60-126]()

---

## Message Formatting and Templating

Eino decouples prompt definition from variable injection using the `MessagesTemplate` and `AgenticMessagesTemplate` interfaces. It supports multiple templating engines via `FormatType`, including `FString`, `GoTemplate`, and `Jinja2` [schema/message.go:96-106](). Templates also support dynamic message list placeholders.

For details on rendering templates with variables, see [Message Formatting and Templating](#2.2).

Sources: [schema/message.go:96-106](), [schema/message_test.go:30-58]()

---

# Page: Message Schema

# Message Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/model/callback_extra.go](components/model/callback_extra.go)
- [schema/message.go](schema/message.go)
- [schema/message_test.go](schema/message_test.go)

</details>



This page documents the core data structures used to represent messages flowing through the Eino framework. The `Message` struct serves as the fundamental unit of communication between users, models, and tools, supporting both text-only and multimodal content.

For information about tool schemas and parameters, see [Tool Schema and Parameters](#2.3). For stream processing of messages, see [Stream Processing](#2.4). For message templating and formatting patterns, see [Message Formatting and Templating](#2.2).

## Overview

The Message schema defines how data flows through chat models, agents, and graph nodes. Messages can represent:

- User input (text or multimodal)
- Model-generated responses (text or multimodal)
- Tool call requests and results
- System instructions

All message types use the same `Message` struct, differentiated by the `RoleType` field. The schema supports streaming scenarios where messages arrive in chunks that must be concatenated using `ConcatMessages` or `ConcatMessageArray` [schema/message.go:40-48]().

Sources: [schema/message.go:40-48](), [schema/message.go:108-120]()

## Message Structure and Code Mapping

### Core Message Type

The following diagram bridges the conceptual message representations in natural language to the concrete code entities defined in the `schema` package.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserMsg["User Request"]
        ModelResp["Model Response"]
        ToolResult["Tool Output"]
        SysPrompt["System Instruction"]
    end

    subgraph "Code Entity Space"
        Message["schema.Message struct<br/>(schema/message.go)"]
        
        Message --> Role["Role: schema.RoleType<br/>User|Assistant|System|Tool"]
        Message --> Content["Content: string<br/>Text content"]
        Message --> UserInputMultiContent["UserInputMultiContent<br/>[]schema.MessageInputPart"]
        Message --> AssistantGenMultiContent["AssistantGenMultiContent<br/>[]schema.MessageOutputPart"]
        Message --> ToolCalls["ToolCalls: []schema.ToolCall"]
        Message --> ResponseMeta["ResponseMeta<br/>*schema.ResponseMeta"]
    end

    UserMsg --> Message
    ModelResp --> Message
    ToolResult --> Message
    SysPrompt --> Message
```

Sources: [schema/message.go:40-120]()

### RoleType Enumeration

The `RoleType` defines the origin and purpose of a message:

| RoleType | Value | Description | Used By |
|----------|-------|-------------|---------|
| `Assistant` | `"assistant"` | Model-generated response | ChatModel outputs |
| `User` | `"user"` | User input message | User requests |
| `System` | `"system"` | System instructions | Prompts, context |
| `Tool` | `"tool"` | Tool execution result | Tool outputs |

Sources: [schema/message.go:108-120]()

## Multimodal Content

### Input Parts (User to Model)

User messages can contain multiple types of content using input parts. Each part has a type and corresponding data structures defined in `schema/message.go`.

```mermaid
graph LR
    subgraph "Code Entity Space: MessageInputPart"
        MessageInputPart["schema.MessageInputPart"]
        
        MessageInputPart --> Image["Image: *schema.MessageInputImage"]
        MessageInputPart --> Audio["Audio: *schema.MessageInputAudio"]
        MessageInputPart --> Video["Video: *schema.MessageInputVideo"]
    end
    
    subgraph "Common Fields: schema.MessagePartCommon"
        Image --> Common1["URL: *string<br/>Base64Data: *string<br/>MIMEType: string<br/>Extra: map[string]any"]
        Audio --> Common2["URL: *string<br/>Base64Data: *string<br/>MIMEType: string<br/>Extra: map[string]any"]
        Video --> Common3["URL: *string<br/>Base64Data: *string<br/>MIMEType: string<br/>Extra: map[string]any"]
    end
```

Sources: [schema/message.go:159-197]()

#### Image, Audio, and Video Input Structures

- `schema.MessageInputImage`: Represents an image part with quality hint `ImageURLDetail` (`ImageURLDetailHigh`, `ImageURLDetailLow`, `ImageURLDetailAuto`) [schema/message.go:147-157](), [schema/message.go:181-188]().
- `schema.MessageInputAudio`: Represents an audio part [schema/message.go:190-194]().
- `schema.MessageInputVideo`: Represents a video part [schema/message.go:196-197]().
- `schema.MessagePartCommon`: Provides common fields (`URL`, `Base64Data`, `FileID`, `MIMEType`, `Extra`) [schema/message.go:159-179]().

Sources: [schema/message.go:147-197]()

## Tool Calls and Functions

### ToolCall Structure

Tool calls represent function invocations requested by the model, mapping directly to `schema.ToolCall` and `schema.FunctionCall`.

```mermaid
graph LR
    subgraph "Code Entity Space"
        ToolCall["schema.ToolCall<br/>(schema/message.go:133)"]
        
        ToolCall --> Index["Index: *int<br/>Stream chunk ordering"]
        ToolCall --> ID["ID: string<br/>Unique identifier"]
        ToolCall --> Type["Type: string<br/>Default: 'function'"]
        ToolCall --> Function["Function: schema.FunctionCall"]
        ToolCall --> Extra["Extra: map[string]any"]
        
        Function --> Name["Name: string"]
        Function --> Arguments["Arguments: string<br/>JSON format"]
    end
```

Sources: [schema/message.go:122-145]()

## Response Metadata and Token Usage

### ResponseMeta and TokenUsage

Response metadata encapsulates information returned by the model after execution, including finish reasons and token usage breakdowns.

```mermaid
graph TB
    subgraph "Code Entity Space"
        ResponseMeta["ResponseMeta"] --> TokenUsage["Usage: *model.TokenUsage<br/>(components/model/callback_extra.go)"]
        
        TokenUsage --> PromptTokens["PromptTokens: int"]
        TokenUsage --> CompletionTokens["CompletionTokens: int"]
        TokenUsage --> TotalTokens["TotalTokens: int"]
        TokenUsage --> PromptDetails["PromptTokenDetails<br/>CachedTokens, CacheWriteTokens"]
        TokenUsage --> CompletionDetails["CompletionTokensDetails<br/>ReasoningTokens"]
    end
```

Sources: [components/model/callback_extra.go:24-51](), [schema/message_test.go:151-233]()

## Message Constructors and Concatenation

### ConcatMessages and Stream Processing

When consuming streaming chat models, chunks are received incrementally and assembled using `ConcatMessages` [schema/message.go:41](), `ConcatMessageArray` [schema/message.go:42](), or `ConcatToolResults` [schema/message.go:47](). These functions are registered automatically in `init()` [schema/message.go:40-48]().

Sources: [schema/message.go:40-94](), [schema/message_test.go:60-246]()

## Message Templating

### MessagesTemplate Interface and Formatting

Messages can act as templates supporting variable substitution across multiple format engines (`FString`, `GoTemplate`, `Jinja2`) [schema/message.go:96-106]().

```go
type MessagesTemplate interface {
    Format(ctx context.Context, vs map[string]any, formatType FormatType) ([]*Message, error)
}
```

The `MessagesPlaceholder` utility allows inserting arrays of messages dynamically [schema/message_test.go:48-58]().

Sources: [schema/message.go:96-106](), [schema/message_test.go:30-58]()

---

# Page: Message Formatting and Templating

# Message Formatting and Templating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/model/callback_extra.go](components/model/callback_extra.go)
- [components/prompt/chat_template.go](components/prompt/chat_template.go)
- [schema/message.go](schema/message.go)
- [schema/message_test.go](schema/message_test.go)

</details>



Message formatting and templating provides the mechanism for dynamically rendering message content with variable substitution. This system enables the creation of reusable prompt templates that can be populated with runtime values, supporting text, multimodal content, and dynamic message sequences.

For information about the `Message` struct itself and its core data structure, see [Message Schema](2.1). For tools that use messages as input/output, see [Tool Schema and Parameters](2.3).

---

## Overview

The templating system consists of two primary abstractions:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `MessagesTemplate` | Interface for renderable templates | Implemented by `Message` and `messagesPlaceholder` |
| `FormatType` | Specifies the templating engine | `FString`, `GoTemplate`, or `Jinja2` |
| `Format` method | Renders template with variables | Returns `[]*Message` with substituted values |

The system supports three distinct templating syntaxes to accommodate different use cases and ecosystem integrations.

Sources: [schema/message.go:90-106]()

---

## MessagesTemplate Interface

The `MessagesTemplate` interface defines the contract for any entity that can be rendered into a slice of messages.

### Core Characteristics

- **Context-aware**: Accepts `context.Context` for cancellation and deadlines.
- **Variable map**: Takes `map[string]any` for template variable substitution.
- **Format specification**: Requires explicit `FormatType` for syntax selection.
- **Message array output**: Returns fully rendered `[]*Message` slice.

### Implementations

Two concrete implementations exist in the codebase:

1. **`Message`** - Individual messages act as templates.
2. **`messagesPlaceholder`** - Placeholder for dynamic message injection.

### Natural Language to Code Entity Space: Template Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PromptTemplate["Prompt Template"]
        HistoryPlaceholder["History Placeholder"]
        VariableMap["Variable Map"]
    end

    subgraph "CodeEntitySpace"
        MT["interface MessagesTemplate"]
        M["struct Message"]
        MP["struct messagesPlaceholder"]
        FT["type FormatType"]
        
        MT --- M
        MT --- MP
        
        M -->|"Format()"| FT
        MP -->|"Format()"| FT
    end

    PromptTemplate -.-> M
    HistoryPlaceholder -.-> MP
    VariableMap -.->|"map[string]any"| MT
```

Sources: [schema/message.go:90-106]()

---

## Format Types

Three templating engines are supported, each with distinct syntax conventions. The `FormatType` enum determines which engine processes the template.

### FormatType Enum

```go
type FormatType uint8

const (
    // FString Supported by pyfmt(github.com/slongfield/pyfmt)
    FString    FormatType = 0
    // GoTemplate https://pkg.go.dev/text/template
    GoTemplate FormatType = 1
    // Jinja2 Supported by gonja(github.com/nikolalohinski/gonja)
    Jinja2     FormatType = 2
)
```

### Templating Engine Details

| FormatType | Syntax Example | Engine Library | Use Case |
|------------|---------------|----------------|----------|
| `FString` | `"{variable}"` | `github.com/slongfield/pyfmt` | Python ecosystem compatibility, simple substitution [schema/message.go:100-101]() |
| `GoTemplate` | `"{{.variable}}"` | `text/template` (stdlib) | Native Go integration, complex logic [schema/message.go:102-103]() |
| `Jinja2` | `"{{variable}}"` | `github.com/nikolalohinski/gonja` | LangChain/Python prompt compatibility [schema/message.go:104-105]() |

Sources: [schema/message.go:97-106](), [schema/message_test.go:30-46]()

---

## Message as Template

The `Message` struct implements `MessagesTemplate`, allowing individual messages to serve as templates with variable placeholders in their content.

### Format Method Implementation

When `Format` is called on a `Message`, it renders the `Content` field, `MultiContent` fields, and `UserInputMultiContent` fields using the specified `FormatType`, returning a single-element slice containing the rendered message.

### Data Flow: Message Rendering

```mermaid
graph TD
    Input["Message.Format(context.Context, map[string]any, FormatType)"]
    
    subgraph "RenderingLogic"
        C["formatContent"]
        MC["formatMultiContent"]
        UIMC["formatUserInputMultiContent"]
    end
    
    Copy["copied := *m"]
    
    Input --> Copy
    Copy --> C
    Copy --> MC
    Copy --> UIMC
    
    C --> Result["[]*Message"]
    MC --> Result
    UIMC --> Result
```

Sources: [schema/message.go:90-106]()

---

## MessagesPlaceholder

The `MessagesPlaceholder` creates a dynamic insertion point for message arrays within templates. This enables conversation history injection.

### Structure and Creation

The placeholder type stores a lookup key and an optional flag determining whether missing keys trigger errors.

### Format Behavior

The `Format` method looks up the key in the variable map, validates that the type is `[]*Message` (or convertible), and returns the message slice directly [schema/message_test.go:48-58]().

Sources: [schema/message.go:90-106](), [schema/message_test.go:48-58]()

---

## Multimodal Content Formatting

Both `MultiContent` and `UserInputMultiContent` fields support template variable substitution in their text and URL components.

### Formatting Logic

The system iterates through each part of the multimodal content, formatting text fields, URLs, and Base64 data strings using the selected `FormatType`.

Sources: [schema/message.go:90-106]()

---

## Integration with Prompt Component

The `components/prompt` package provides the `DefaultChatTemplate` which orchestrates multiple `MessagesTemplate` instances [components/prompt/chat_template.go:28-33]().

### DefaultChatTemplate

```go
type DefaultChatTemplate struct {
    templates  []schema.MessagesTemplate
    formatType schema.FormatType
}
```

### Format Pipeline

When `DefaultChatTemplate.Format` is called [components/prompt/chat_template.go:50-79]():
1. It initializes callbacks using `callbacks.EnsureRunInfo` and `callbacks.OnStart` [components/prompt/chat_template.go:52-56]().
2. It iterates through all internal `templates`.
3. It calls `template.Format` for each, passing the shared `formatType` and variable map [components/prompt/chat_template.go:65]().
4. It aggregates all resulting `[]*Message` into a single slice.
5. It triggers `callbacks.OnEnd` and returns the result [components/prompt/chat_template.go:73-78]().

### Natural Language to Code Entity Space: Prompt Component

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SystemPrompt["System Prompt"]
        UserQuery["User Query"]
        ChatHistory["Chat History"]
    end

    subgraph "CodeEntitySpace"
        DCT["struct DefaultChatTemplate"]
        SM["schema.SystemMessage()"]
        UM["schema.UserMessage()"]
        PH["schema.MessagesPlaceholder()"]
        
        DCT -->|"templates[0]"| SM
        DCT -->|"templates[1]"| PH
        DCT -->|"templates[2]"| UM
    end

    SystemPrompt -.-> SM
    ChatHistory -.-> PH
    UserQuery -.-> UM
```

Sources: [components/prompt/chat_template.go:27-79]()

---

## Error Handling

The templating system enforces strict error handling:

- **Missing Variables**: By default, engines are configured to error on missing keys.
- **Type Safety**: `MessagesPlaceholder` validates that provided variables match the expected `[]*Message` schema.
- **Concatenation**: If multiple message arrays are merged via `ConcatMessageArray`, array lengths are validated for alignment [schema/message.go:50-88]().

Sources: [schema/message.go:50-88](), [components/prompt/chat_template.go:50-79]()

---

# Page: Tool Schema and Parameters

# Tool Schema and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schema/agentic_message.go](schema/agentic_message.go)
- [schema/agentic_message_test.go](schema/agentic_message_test.go)
- [schema/claude/extension.go](schema/claude/extension.go)
- [schema/tool.go](schema/tool.go)
- [schema/tool_test.go](schema/tool_test.go)

</details>



This document details the core data structures used to define tool schemas in Eino (`schema.ToolInfo`, `schema.ParameterInfo`, `schema.ParamsOneOf`, and `schema.DataType`). These structures provide a standardized mechanism for describing executable tool capabilities and their parameter constraints, converting them into OpenAPI-compatible JSONSchema representations for language model integration.

For information on tool creation and execution, see [Tool Creation and Inference](5.1) and [ToolsNode Execution System](5.2). For integration within agents, see [ChatModelAgent and ReAct Pattern](6.1).

---

## 1. Tool Schema Architecture and Code Mapping

The Eino tool schema system maps conceptual model tool capabilities directly to Go code entities in the `schema` package. The top-level definition is orchestrated via `schema.ToolInfo`, holding an optional parameter union `schema.ParamsOneOf` which resolves either to a map of `schema.ParameterInfo` or a raw `jsonschema.Schema`.

Title: Tool Schema Code Entity Mapping
```mermaid
classDiagram
    class ToolInfo {
        +string Name
        +string Desc
        +map~string,any~ Extra
        +ParamsOneOf ParamsOneOf
        +MarshalJSON() ([]byte, error)
        +UnmarshalJSON(data []byte) error
        +GobEncode() ([]byte, error)
        +GobDecode(data []byte) error
    }
    
    class ParamsOneOf {
        -map~string,*ParameterInfo~ params
        -jsonschema.Schema jsonschema
        +ToJSONSchema() (*jsonschema.Schema, error)
    }
    
    class ParameterInfo {
        +DataType Type
        +*ParameterInfo ElemInfo
        +map~string,*ParameterInfo~ SubParams
        +string Desc
        +[]string Enum
        +bool Required
    }
    
    class DataType {
        <<enumeration>>
        Object
        Number
        Integer
        String
        Array
        Null
        Boolean
    }
    
    ToolInfo *-- ParamsOneOf : contains
    ParamsOneOf o-- ParameterInfo : params
    ParameterInfo --> DataType : uses
    ParameterInfo o-- ParameterInfo : ElemInfo/SubParams
```
Sources: [schema/tool.go:31-44](), [schema/tool.go:121-143]()

---

## 2. ToolInfo Structure

`ToolInfo` is the primary metadata container passed to a `ChatModel` via `ToolCallingChatModel.WithTools` or `ChatModel.BindTools` [schema/tool.go:121-123]().

| Field | Type | Description |
|-------|------|-------------|
| `Name` | `string` | Unique string identifier for the tool [schema/tool.go:128-130]() |
| `Desc` | `string` | Natural language description guiding the model on when and how to use the tool, including optional few-shot examples [schema/tool.go:131-133]() |
| `Extra` | `map[string]any` | Implementation-specific extra properties [schema/tool.go:134-135]() |
| `ParamsOneOf` | `*ParamsOneOf` | Parameter constraints; `nil` indicates the tool accepts no parameters [schema/tool.go:141-143]() |

`ToolInfo` implements custom `json.Marshaler`, `json.Unmarshaler`, `gob.GobEncoder`, and `gob.GobDecoder` routines to correctly preserve parameter representations during serialization [schema/tool.go:163-242]().

Sources: [schema/tool.go:121-143](), [schema/tool.go:163-242]()

---

## 3. DataType Enumeration

`DataType` mirrors the primitive and composite types defined in the JSONSchema specification [schema/tool.go:31-33]():

```go
type DataType string

const (
    Object  DataType = "object"
    Number  DataType = "number"
    Integer DataType = "integer"
    String  DataType = "string"
    Array   DataType = "array"
    Null    DataType = "null"
    Boolean DataType = "boolean"
)
```

Sources: [schema/tool.go:31-44]()

---

## 4. ParameterInfo Structure

`ParameterInfo` describes individual tool arguments recursively. 

| Field | Type | Description |
|-------|------|-------------|
| `Type` | `DataType` | The JSONSchema-compatible data type |
| `ElemInfo` | `*ParameterInfo` | Element type definition when `Type` is `Array` |
| `SubParams` | `map[string]*ParameterInfo` | Nested property definitions when `Type` is `Object` |
| `Desc` | `string` | Explanation of the parameter's purpose |
| `Enum` | `[]string` | Allowed string enumeration values |
| `Required` | `bool` | Indicates whether the parameter is mandatory |

Sources: [schema/tool.go:31-44]()

---

## 5. ParamsOneOf Union Type

`ParamsOneOf` encapsulates two mutually exclusive input schema definitions:
1. **Map-based representation (`params`)**: Constructed via `NewParamsOneOfByParams()`.
2. **Raw JSONSchema representation (`jsonschema`)**: Constructed via `NewParamsOneOfByJSONSchema()`.

Title: ParamsOneOf Construction Workflow
```mermaid
graph TD
    Start["Client Call"] --> Choice{"Input Type?"}
    Choice -->|map[string]*ParameterInfo| NewByParams["schema.NewParamsOneOfByParams"]
    Choice -->|*jsonschema.Schema| NewByJSON["schema.NewParamsOneOfByJSONSchema"]
    NewByParams --> Stored["Store in schema.ParamsOneOf"]
    NewByJSON --> Stored
    Stored --> InvokeToJSON["Call ToJSONSchema()"]
```
Sources: [schema/tool.go:121-143]()

---

## 6. ToJSONSchema Conversion and Code Entity Flow

The `ToJSONSchema()` method translates parameter configurations into OpenAPI-compliant `*jsonschema.Schema` instances suitable for LLM tool binding [schema/tool_test.go:31-47]().

Title: ToJSONSchema Execution Flow
```mermaid
flowchart TD
    Call["ParamsOneOf.ToJSONSchema()"] --> CheckNil{"p == nil?"}
    CheckNil -->|Yes| RetNil["Return nil, nil"]
    CheckNil -->|No| CheckRaw{"p.jsonschema != nil?"}
    CheckRaw -->|Yes| RetRaw["Return p.jsonschema"]
    CheckRaw -->|No| BuildObj["Initialize Object Schema"]
    
    BuildObj --> SortKeys["Sort Parameter Keys Alphabetically"]
    SortKeys --> Loop["For Each Key-Value Pair"]
    Loop --> CheckReq{"ParameterInfo.Required == true?"}
    CheckReq -->|Yes| AddReq["Append to Schema.Required"]
    CheckReq -->|No| SetProp["Set Schema.Properties[Key]"]
    AddReq --> SetProp
    SetProp --> Loop
    Loop -->|Finished| RetBuilt["Return Constructed *jsonschema.Schema"]
```
Sources: [schema/tool.go:121-143](), [schema/tool_test.go:31-138]()

---

## 7. ToolChoice Control

`ToolChoice` governs how a `ChatModel` selects and invokes bound tools during inference [schema/tool.go:46-48]().

| Constant | Value | Description | OpenAI Equivalent |
|----------|-------|-------------|-------------------|
| `ToolChoiceForbidden` | `"forbidden"` | Model must not call any tools [schema/tool.go:54]() | `"none"` |
| `ToolChoiceAllowed` | `"allowed"` | Model decides dynamically whether to call tools (default) [schema/tool.go:59]() | `"auto"` |
| `ToolChoiceForced` | `"forced"` | Model must invoke at least one tool [schema/tool.go:64]() | `"required"` |

For fine-grained control, `AgenticToolChoice` permits specifying explicit lists of `Allowed` or `Forced` tools across function tools, MCP servers, and server-side tools [schema/tool.go:67-119]().

Sources: [schema/tool.go:46-65](), [schema/tool.go:67-119]()

---

## 8. Parameter Definition Examples

### Parameter-Based Definition

```go
toolInfo := &schema.ToolInfo{
    Name: "update_user",
    Desc: "Update user information",
    ParamsOneOf: schema.NewParamsOneOfByParams(map[string]*schema.ParameterInfo{
        "name": {
            Type:     schema.String,
            Desc:     "User's full name",
            Required: true,
        },
        "age": {
            Type:     schema.Integer,
            Desc:     "User's age",
            Required: true,
        },
    }),
}
```
Sources: [schema/tool_test.go:141-153]()

### Direct JSONSchema Definition

```go
params := schema.NewParamsOneOfByJSONSchema(&jsonschema.Schema{
    Type:     "object",
    Required: []string{"query"},
})
```
Sources: [schema/tool_test.go:39-47]()

---

# Page: Stream Processing

# Stream Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/stream_concat_test.go](compose/stream_concat_test.go)
- [compose/values_merge.go](compose/values_merge.go)
- [compose/values_merge_test.go](compose/values_merge_test.go)
- [internal/concat.go](internal/concat.go)
- [internal/concat_test.go](internal/concat_test.go)
- [schema/select.go](schema/select.go)
- [schema/stream.go](schema/stream.go)
- [schema/stream_copy_external_test.go](schema/stream_copy_external_test.go)
- [schema/stream_test.go](schema/stream_test.go)

</details>



This document describes the stream processing system in Eino, which handles incremental outputs from language models and tools. Stream processing enables real-time response handling by allowing components to emit data in chunks rather than waiting for complete responses.

## Overview

Eino's stream processing system provides infrastructure for handling incremental data flows from components that support streaming (`ChatModels`, `Tools`, etc.). The core abstraction is `StreamReader[T]`, a generic type that wraps streaming data and provides utilities for merging, copying, and concatenating chunks.

The system handles two primary streaming scenarios:
- **Message Streaming**: Concatenating incremental text, tool calls, and multimodal content from language models.
- **Agentic Message Streaming**: Handling complex agentic outputs including reasoning blocks and tool call blocks.
- **Tool Result Streaming**: Merging structured multimodal outputs from tool executions.

### Natural Language to Code Entity Space: Stream Flow

This diagram bridges the conceptual "Stream Processing" space with the specific code entities in the `schema` and `compose` packages.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Input["StreamSources"]
        Ops["StreamOperations"]
        Concat["ConcatenationLogic"]
        Final["FinalResult"]
    end

    subgraph "CodeEntitySpace"
        Pipe["schema.Pipe[T]()"]
        SReader["schema.StreamReader[T]"]
        SWriter["schema.StreamWriter[T]"]
        
        subgraph "InternalImplementations"
            SRegistry["internal.RegisterStreamChunkConcatFunc"]
            VMerge["compose.RegisterValuesMergeFunc"]
        end

        subgraph "ConcreteConcatFunctions"
            CM["schema.ConcatMessages"]
            CTR["schema.ConcatToolResults"]
            CMA["schema.ConcatMessageArray"]
            CAM["schema.ConcatAgenticMessages"]
        end
    end

    Input --> Pipe
    Pipe --> SReader
    Pipe --> SWriter
    
    SReader --> Ops
    Ops --> SRegistry
    Ops --> VMerge
    
    SRegistry --> CM
    SRegistry --> CTR
    SRegistry --> CMA
    SRegistry --> CAM
    
    CM --> Final
    CTR --> Final
```
Sources: [schema/stream.go:99-102](), [internal/concat.go:71-73](), [compose/values_merge.go:29-31]()

---

## StreamReader and StreamWriter

The `StreamReader[T]` is the consumer side of an Eino stream, while `StreamWriter[T]` is the sender side. They are typically created together using the `Pipe[T]` function [schema/stream.go:99-102]().

### Core Implementation Details

*   **Read-Once**: A `StreamReader` is designed to be read once. Only one goroutine should call `Recv()` [schema/stream.go:145-147]().
*   **Closing**: Both the reader and writer must be closed. `StreamWriter.Close()` notifies the receiver of EOF [schema/stream.go:139-141](). `StreamReader.Close()` releases internal resources based on its specific `readerType` [schema/stream.go:229-244]().
*   **Copying**: To fan-out a stream to multiple consumers (e.g., a node and a callback), use `StreamReader.Copy(n)`. The original reader becomes unusable after the call [schema/stream.go:246-260]().
*   **Conversion**: `StreamReaderWithConvert` allows transforming stream elements or filtering them using `schema.ErrNoValue` [schema/stream.go:32-47]().

### Stream State Transitions

```mermaid
stateDiagram-v2
    state Idle as "Idle State"
    state Sending as "Sending State"
    state Receiving as "Receiving State"
    state Closed as "Closed State"
    state EOF as "EOF State"
    state Finished as "Finished State"

    [*] --> Idle: "Pipe[T] Created"
    Idle --> Sending: "StreamWriter.Send()"
    Sending --> Sending: "StreamWriter.Send()"
    Sending --> EOF: "StreamWriter.Close()"
    
    Idle --> Receiving: "StreamReader.Recv()"
    Receiving --> Receiving: "StreamReader.Recv()"
    Receiving --> Closed: "StreamReader.Close()"
    
    EOF --> Receiving: "Last chunks read"
    Receiving --> Finished: "io.EOF returned"
    Finished --> Closed: "StreamReader.Close()"
```
Sources: [schema/stream.go:126-141](), [schema/stream.go:182-210](), [schema/stream_test.go:31-63]()

---

## Stream Concatenation

Concatenation is the process of merging multiple chunks into a single final value. Eino provides specialized functions for common types and a registry for custom types via `internal.RegisterStreamChunkConcatFunc` [internal/concat.go:71-73]().

### Registered Concatenation Functions

| Function | Input Type | Output Type | Description |
| :--- | :--- | :--- | :--- |
| `ConcatMessages` | `[]*Message` | `*Message` | Merges text, tool calls, and metadata [schema/stream.go:168-180]() |
| `ConcatMessageArray` | `[][]*Message` | `[]*Message` | Merges aligned arrays of messages, concatenating at the same index [schema/stream.go:168-180]() |
| `ConcatToolResults` | `[]*ToolResult` | `*ToolResult` | Merges multimodal tool outputs [schema/stream.go:168-180]() |
| `ConcatAgenticMessages` | `[]*AgenticMessage` | `*AgenticMessage` | Merges agentic response blocks [schema/stream.go:168-180]() |

### Automatic Concatenation via Registry
The framework uses `internal.RegisterStreamChunkConcatFunc` to associate types with their concatenation logic during package initialization [internal/concat.go:71-73](). This is supported by `internal.ConcatItems`, which handles map merging and slice concatenation using these registered functions [internal/concat.go:91-111]().

Sources: [internal/concat.go:29-73](), [internal/concat.go:91-111]()

---

## Message Stream Processing

`ConcatMessages` handles the incremental assembly of LLM responses, merging fields based on their specific types.

### Concatenation Logic: Field by Field

| Field | Strategy | Implementation |
| :--- | :--- | :--- |
| **Content** | String concatenation | Incremental text append |
| **ToolCalls** | Merged by `Index` | `ToolCall.Index` identifies chunks for merging [schema/stream.go:168-180]() |
| **Extra** | Map merge | Merges metadata from multiple chunks |
| **ResponseMeta** | Merges Usage and Reason | Combines `TokenUsage` and `FinishReason` [schema/stream.go:168-180]() |

### Tool Call Merging Detail
Tool calls are often emitted across multiple chunks. `schema.ToolCall` uses the `Index` field in stream mode to identify which tool call chunk belongs to which call for merging.

```mermaid
graph LR
    subgraph "ChunkSource"
        TC1["ToolCallChunk1<br/>ID: 'call_1'<br/>Name: 'search'"]
        TC2["ToolCallChunk2<br/>Args: '{\"query\"'"]
        TC3["ToolCallChunk3<br/>Args: ': \"eino\"}'"]
    end

    subgraph "ConcatenationEngine"
        TC1 --> Result
        TC2 --> Result
        TC3 --> Result
    end

    subgraph "FinalMessage"
        Result["MergedToolCall<br/>ID: 'call_1'<br/>Name: 'search'<br/>Args: '{\"query\": \"eino\"}'"]
    end
```
Sources: [internal/concat.go:53-69](), [schema/stream.go:168-180]()

---

## Fan-in and Merging

When multiple streams converge (fan-in) in a Graph, Eino uses `mergeValues` to combine them [compose/values_merge.go:39-82]().

### mergeValues Logic
1.  **Custom Merge**: Checks if a merge function was registered via `RegisterValuesMergeFunc` [compose/values_merge.go:29-31]().
2.  **Stream Merge**: If the inputs are `StreamReader`s, it creates a merged stream that yields items from all sources as they arrive [compose/values_merge.go:48-79]().
3.  **Source Identification**: `MergeNamedStreamReaders` allows the receiver to identify which source produced a chunk via `schema.SourceEOF` [schema/stream.go:56-62]().

### Handling Multi-Stream Merging

```mermaid
graph TD
    S1["StreamReaderA"]
    S2["StreamReaderB"]
    S3["StreamReaderC"]
    
    subgraph "MergeExecution"
        MS["schema.MergeStreamReaders"]
    end
    
    S1 --> MS
    S2 --> MS
    S3 --> MS
    
    MS --> Out["CombinedStreamReader"]
    
    Out --> C1["Chunk from B"]
    Out --> C2["Chunk from A"]
    Out --> C3["io.EOF (all done)"]
```
Sources: [compose/values_merge.go:39-82](), [schema/stream.go:56-62](), [compose/values_merge_test.go:58-87]()

---

## Implementation Details: StreamReader Internals

The `StreamReader` is a wrapper around several internal reader types, determined by the `readerType` enum [schema/stream.go:168-180]():

*   **readerTypeStream**: Standard channel-based stream created by `Pipe` [schema/stream.go:197-198]().
*   **readerTypeArray**: Wraps a static slice as a stream for compatibility [schema/stream.go:199-200]().
*   **readerTypeMultiStream**: The result of merging multiple streams [schema/stream.go:201-202]().
*   **readerTypeWithConvert**: A stream that applies a transformation function to each chunk [schema/stream.go:203-204]().

### Performance: Selection Logic
For `readerTypeMultiStream`, Eino uses an optimized `receiveN` function that utilizes Go's `select` statement to poll up to 5 streams simultaneously without extra goroutines [schema/select.go:21-73]().

Sources: [schema/stream.go:168-210](), [schema/select.go:21-73]()

---

# Page: AgenticMessage Protocol

# AgenticMessage Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schema/agentic_message.go](schema/agentic_message.go)
- [schema/agentic_message_test.go](schema/agentic_message_test.go)
- [schema/claude/consts.go](schema/claude/consts.go)
- [schema/claude/extension.go](schema/claude/extension.go)
- [schema/openai/consts.go](schema/openai/consts.go)
- [schema/openai/extension.go](schema/openai/extension.go)
- [schema/openai/extension_test.go](schema/openai/extension_test.go)
- [schema/tool.go](schema/tool.go)
- [schema/tool_test.go](schema/tool_test.go)

</details>



The `AgenticMessage` protocol is a sophisticated messaging schema within the Eino framework designed to support multimodal, agentic workflows. Unlike the standard `Message` struct, `AgenticMessage` provides first-class support for reasoning chains, tool-call lifecycle management (including MCP and Server tools), and granular content block typing.

## Overview and Scope

The scope of this protocol covers structured agent communication, advanced model generation capabilities (such as reasoning and multimodal inputs), model provider extensions (OpenAI, Claude, Gemini), and stream chunk concatenation algorithms.

Sources: [schema/agentic_message.go:1-61]()

## AgenticMessage Structure

The `AgenticMessage` is the fundamental unit of communication for advanced agents. It decomposes a message into a sequence of `ContentBlock` objects, allowing a single message to contain a mix of text, media, reasoning, and multiple tool calls.

### Data Flow and Entity Mapping

The following diagram illustrates how the `AgenticMessage` struct bridges natural language interactions with technical execution entities.

**Diagram: AgenticMessage Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserInput(Text/Media)"]
        Reasoning["ModelReasoning(CoT)"]
        Response["AssistantResponse"]
    end

    subgraph "CodeEntitySpace"
        AM["AgenticMessageStruct"]
        CB["ContentBlockStruct"]
        ARM["AgenticResponseMetaStruct"]
        
        AM -->|contains| CB
        AM -->|metadata| ARM
        
        CB -->|type:reasoning| R_Entity["ReasoningStruct"]
        CB -->|type:function_tool_call| FTC["FunctionToolCallStruct"]
        CB -->|type:user_input_text| UIT["UserInputTextStruct"]
        CB -->|type:mcp_tool_call| MTC["MCPToolCallStruct"]
    end

    User -.-> UIT
    Reasoning -.-> R_Entity
    Response -.-> CB
```
Sources: [schema/agentic_message.go:71-83](), [schema/agentic_message.go:102-167]()

### Key Components

*   **Role**: Defined by `AgenticRoleType`, supporting `system`, `user`, and `assistant` [schema/agentic_message.go:63-69]().
*   **ContentBlocks**: A slice of `*ContentBlock`, each with a specific `ContentBlockType` [schema/agentic_message.go:75-76]().
*   **AgenticResponseMeta**: Stores model-specific extensions (OpenAI, Gemini, Claude) and token usage [schema/agentic_message.go:85-100]().

Sources: [schema/agentic_message.go:63-100]()

## ContentBlock Types and Tool Protocol

`ContentBlock` is a polymorphic container. The `Type` field determines which pointer field within the struct is populated.

| Type | Struct Field | Description |
| :--- | :--- | :--- |
| `reasoning` | `Reasoning` | Chain-of-thought or internal model reasoning [schema/agentic_message.go:105-106](). |
| `function_tool_call` | `FunctionToolCall` | Details for invoking user-defined tools [schema/agentic_message.go:135-136](). |
| `mcp_tool_call` | `MCPToolCall` | Model Context Protocol tool invocation [schema/agentic_message.go:152-153](). |
| `server_tool_call` | `ServerToolCall` | Provider built-in tools executed on the server [schema/agentic_message.go:146-147](). |
| `user_input_image` | `UserInputImage` | Multimodal image input (Base64 or URL) [schema/agentic_message.go:111-112](). |

Sources: [schema/agentic_message.go:38-61](), [schema/agentic_message.go:102-167]()

### Tool Protocol Extensions

The protocol supports three distinct types of tool interactions:

1.  **Function Tools**: Standard client-side tools defined in Eino.
2.  **Server Tools**: Tools provided and executed by the LLM provider.
3.  **MCP (Model Context Protocol) Tools**: Standardized tools managed by an MCP server, supporting complex lifecycles including `MCPToolApprovalRequest` and `MCPListToolsResult` [schema/agentic_message.go:56-60]().

**Diagram: Tool Execution Lifecycle**
```mermaid
sequenceDiagram
    participant CM as ChatModel
    participant AM as AgenticMessage
    participant TN as ToolsNode
    participant MCP as MCPServer

    CM->>AM: GenerateContentBlock(MCPToolCall)
    AM->>TN: DispatchCall
    TN->>MCP: CallToolRequest
    MCP-->>TN: ToolResult
    TN->>AM: ContentBlock(MCPToolResult)
    AM->>CM: ReturnResultForNextTurn
```
Sources: [schema/agentic_message.go:152-160]()

## Stream Processing: ConcatAgenticMessages

Eino provides a specialized utility, `ConcatAgenticMessages`, to handle streaming chunks of `AgenticMessage`. This function performs deep merging of content blocks based on their indices and types.

### Concatenation Logic
*   **Role Validation**: All messages in the stream must share the same role [schema/agentic_message_test.go:59-68]().
*   **Text/Reasoning Merging**: Text-based blocks are appended. If `StreamingMeta` indices are provided, blocks are merged by index [schema/agentic_message_test.go:70-103]().
*   **Tool Call Aggregation**: Partial tool call arguments (JSON strings) are concatenated across chunks until a complete tool call is formed.
*   **Extension Merging**: Model-specific extensions (like OpenAI's `annotations` or `refusal`) are merged using type-specific logic [schema/openai/extension.go:131-183]().

Sources: [schema/agentic_message_test.go:28-103](), [schema/openai/extension.go:131-183]()

## Provider Extensions and AgenticResponseMeta

The `AgenticResponseMeta` struct uses a specialized extension pattern to support provider-specific features without polluting the core schema.

*   **OpenAI**: Supports `ResponseStatus`, `IncompleteDetails`, and `ReasoningEffort` [schema/openai/extension.go:24-34]().
*   **Claude**: Supports `StopReason`, `StopSequence`, and detailed `Citations` [schema/claude/extension.go:23-28]().
*   **Gemini**: Included via `gemini.ResponseMetaExtension` [schema/agentic_message.go:92-93]().

Sources: [schema/agentic_message.go:85-100](), [schema/openai/extension.go:24-34](), [schema/claude/extension.go:23-28]()

## AgenticMessagesTemplate Interface

The `AgenticMessagesTemplate` interface extends Eino's templating capabilities to the agentic protocol. It allows developers to define dynamic message sequences using variables.

```go
type AgenticMessagesTemplate interface {
    Format(ctx context.Context, vars map[string]any) ([]*AgenticMessage, error)
}
```

This interface is crucial for multimodal workflows where system prompts or few-shot examples might include images, files, or pre-defined tool result blocks.

Sources: [schema/agentic_message.go:250-252]()

---

# Page: Graph Composition System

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

# Page: Graph Construction and Node Types

# Graph Construction and Node Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/prompt/callback_extra.go](components/prompt/callback_extra.go)
- [components/prompt/interface.go](components/prompt/interface.go)
- [components/types.go](components/types.go)
- [compose/chain.go](compose/chain.go)
- [compose/chain_branch.go](compose/chain_branch.go)
- [compose/chain_parallel.go](compose/chain_parallel.go)
- [compose/chain_test.go](compose/chain_test.go)
- [compose/component_to_graph_node.go](compose/component_to_graph_node.go)
- [compose/generic_graph.go](compose/generic_graph.go)
- [compose/graph.go](compose/graph.go)
- [compose/graph_test.go](compose/graph_test.go)
- [compose/introspect.go](compose/introspect.go)
- [compose/types_lambda.go](compose/types_lambda.go)

</details>



This page documents the graph construction phase of the Eino composition system, focusing on creating graph instances, adding various node types, connecting them with edges, and utilizing `Chain` and `Parallel` helpers. Graph construction is the declarative phase where developers define the computational graph structure before compilation and execution.

**Related Pages:**
- For graph compilation and type validation, see page 3.2 (Graph Compilation and Type System)
- For workflow-specific construction patterns, see page 3.3 (Workflow System and Field Mapping)
- For conditional routing and branches, see page 3.4 (Branching and Conditional Execution)
- For execution mechanics, see page 4.1 (Execution Engine and Runner)

## Graph Creation

The entry point for graph construction is the `NewGraph` function, which creates a generic graph parameterized by input type `I` and output type `O`.

### NewGraph Function

The `NewGraph[I, O]` function initializes an empty graph structure:

[compose/generic_graph.go:72-88]()
```go
graph := compose.NewGraph[InputType, OutputType](options...)
```

**Type Parameters:**
- `I`: Input type that the compiled graph will accept [compose/generic_graph.go:48]().
- `O`: Output type that the compiled graph will produce [compose/generic_graph.go:49]().

**Options:**
- `WithGenLocalState[S](genStateFunc)`: Provides a function to generate shared state across nodes during execution [compose/generic_graph.go:37-44]().

The function creates a `Graph[I, O]` wrapper around an internal `graph` struct that manages nodes, edges, branches, and type information [compose/generic_graph.go:78-87]().

**Example:**

[compose/graph_test.go:45-46]()
```go
g := NewGraph[map[string]any, *schema.Message]()
```

Sources: [compose/generic_graph.go:37-88](), [compose/graph.go:117-145]()

## START and END Reserved Nodes

Every graph has two special, pre-defined nodes that cannot be manually added:

| Constant | Value | Purpose |
|----------|-------|---------|
| `START` | `"start"` | Entry point for graph execution; receives graph input [compose/graph.go:36-37]() |
| `END` | `"end"` | Exit point for graph execution; produces graph output [compose/graph.go:39-40]() |

These nodes serve as anchors for the graph structure:
- Edges originating from `START` define which nodes execute first [compose/graph.go:36-37]().
- Edges terminating at `END` define which nodes produce final output [compose/graph.go:39-40]().
- Attempting to add nodes with keys `START` or `END` returns an error [compose/graph.go:177-179]().

Sources: [compose/graph.go:36-40](), [compose/graph.go:177-179]()

## Node Addition Methods and Component Mapping

Each component type in Eino has a dedicated `Add*Node` method that wraps the component in a `graphNode` structure using helper functions like `toChatModelNode`, `toToolsNode`, and `toRetrieverNode` [compose/component_to_graph_node.go:29-192](). 

### Natural Language Space to Code Entity Space: Node Addition Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserDef["User Application Code"]
        ChatModelComp["Chat Model Component"]
        RetrieverComp["Retriever Component"]
        ToolsComp["Tools Node Component"]
        LambdaComp["Custom Lambda Logic"]
    end

    subgraph "CodeEntitySpace"
        NewGraphFn["NewGraph[I, O]<br/>compose/generic_graph.go:72"]
        GraphStruct["graph<br/>compose/graph.go:57"]
        
        AddChatModel["AddChatModelNode<br/>compose/graph.go:350"]
        AddRetriever["AddRetrieverNode<br/>compose/graph.go:315"]
        AddTools["AddToolsNode<br/>compose/graph.go:375"]
        AddLambda["AddLambdaNode<br/>compose/graph.go:398"]
        
        ToChatModel["toChatModelNode<br/>compose/component_to_graph_node.go:93"]
        ToRetriever["toRetrieverNode<br/>compose/component_to_graph_node.go:60"]
        ToTools["toToolsNode<br/>compose/component_to_graph_node.go:147"]
        ToLambda["toLambdaNode<br/>compose/component_to_graph_node.go:169"]
        
        InternalAdd["addNode<br/>compose/graph.go:162"]
        NodesMap["graph.nodes<br/>map[string]*graphNode<br/>compose/graph.go:58"]
    end

    UserDef --> NewGraphFn
    NewGraphFn --> GraphStruct

    ChatModelComp --> AddChatModel
    RetrieverComp --> AddRetriever
    ToolsComp --> AddTools
    LambdaComp --> AddLambda

    AddChatModel --> ToChatModel
    AddRetriever --> ToRetriever
    AddTools --> ToTools
    AddLambda --> ToLambda

    ToChatModel --> InternalAdd
    ToRetriever --> InternalAdd
    ToTools --> InternalAdd
    ToLambda --> InternalAdd

    InternalAdd --> NodesMap
```

Sources: [compose/generic_graph.go:72-88](), [compose/graph.go:57-89](), [compose/graph.go:162-230](), [compose/component_to_graph_node.go:29-192]()

**Add Methods by Component Type:**

| Method | Component Interface | Typical Input → Output | Code Location | Usage |
|--------|-------------------|----------------------|---------------|-------|
| `AddChatModelNode` | `model.BaseChatModel` | `[]*schema.Message` → `*schema.Message` | [compose/graph.go:350-353]() | LLM chat completion |
| `AddChatTemplateNode` | `prompt.ChatTemplate` | `map[string]any` → `[]*schema.Message` | [compose/graph.go:364-367]() | Prompt formatting |
| `AddToolsNode` | `*ToolsNode` | `*schema.Message` → `[]*schema.Message` | [compose/graph.go:375-378]() | Tool execution |
| `AddEmbeddingNode` | `embedding.Embedder` | `[]string` → `[][]float64` | [compose/graph.go:304-307]() | Text embedding |
| `AddRetrieverNode` | `retriever.Retriever` | `string` → `[]*schema.Document` | [compose/graph.go:315-318]() | Document retrieval |
| `AddIndexerNode` | `indexer.Indexer` | `[]*schema.Document` → `[]string` | [compose/graph.go:337-340]() | Document indexing |
| `AddLoaderNode` | `document.Loader` | `string` → `[]*schema.Document` | [compose/graph.go:326-329]() | Document loading |
| `AddDocumentTransformerNode` | `document.Transformer` | `[]*schema.Document` → `[]*schema.Document` | [compose/graph.go:386-389]() | Document transformation |
| `AddLambdaNode` | `*Lambda` | Custom via generics | [compose/graph.go:398-401]() | Custom logic |
| `AddGraphNode` | `AnyGraph` | Nested graph I/O | [compose/graph.go:406-409]() | Graph composition |
| `AddPassthroughNode` | None (special) | Type inferred at compile | [compose/graph.go:416-419]() | Data forwarding |

Sources: [compose/graph.go:296-419](), [compose/component_to_graph_node.go:29-192]()

### Lambda Nodes for Custom Logic

Lambda nodes provide a way to add custom Go functions as graph nodes without implementing component interfaces. The `AddLambdaNode` method accepts a `*Lambda` created through helper functions that specify the execution mode [compose/types_lambda.go:56-66]().

**Lambda Creation Functions:**

| Function | Signature Type | When to Use | Code Location |
|----------|-----------|-------------|---------------|
| `InvokableLambda[I, O](fn)` | `InvokeWOOpt[I, O]` | Synchronous processing | [compose/types_lambda.go:105-111]() |
| `StreamableLambda[I, O](fn)` | `StreamWOOpt[I, O]` | Streaming output | [compose/types_lambda.go:119-127]() |
| `CollectableLambda[I, O](fn)` | `CollectWOOpt[I, O]` | Batch processing streams | [compose/types_lambda.go:135-143]() |
| `TransformableLambda[I, O](fn)` | `TransformWOOpts[I, O]` | Stream transformation | [compose/types_lambda.go:151-160]() |
| `AnyLambda[I, O](...)` | Multiple | Multiple execution modes | [compose/types_lambda.go:174-182]() |

Sources: [compose/types_lambda.go:99-182]()

### Common Add Node Options

All `Add*Node` methods accept `GraphAddNodeOpt` variadic options that configure node behavior:

| Option | Purpose | File Reference |
|--------|---------|----------------|
| `WithNodeName(name)` | Sets human-readable node name for callbacks/introspection | [compose/graph_add_node_options.go:50-54]() |
| `WithInputKey(key)` | Extracts input from `map[string]any` by key | [compose/graph_add_node_options.go:67-71]() |
| `WithOutputKey(key)` | Wraps output in `map[string]any` with key | [compose/graph_add_node_options.go:76-80]() |
| `WithStatePreHandler(fn)` | Transforms input using graph state before node execution | [compose/graph_add_node_options.go:96-102]() |
| `WithStatePostHandler(fn)` | Transforms output using graph state after node execution | [compose/graph_add_node_options.go:108-114]() |
| `WithGraphCompileOptions` | For nested graphs: passes compile options to subgraph | [compose/graph_add_node_options.go:86-90]() |

Sources: [compose/graph_add_node_options.go:49-142]()

### The addNode Internal Method

All public `Add*Node` methods delegate to the internal `addNode` method [compose/graph.go:162-230]().

**Validation performed by `addNode`:**
1. **Build Error Check**: Returns immediately if previous build errors exist [compose/graph.go:163-165]().
2. **Compiled Check**: Prevents modification after compilation [compose/graph.go:167-169]().
3. **Reserved Name Check**: Rejects `START` and `END` as node keys [compose/graph.go:177-179]().
4. **Duplicate Check**: Prevents adding same key twice [compose/graph.go:181-183]().
5. **State Validation**: If node needs state, ensures graph has state generator [compose/graph.go:186-190]().
6. **Pre/Post Handler Type Check**: Validates handler input/output types match node types [compose/graph.go:199-225]().

Sources: [compose/graph.go:162-230]()

## Chain and Parallel Helpers

Eino provides fluent builder helpers like `Chain` and `Parallel` to construct sequential and concurrent pipelines easily [compose/chain.go:37-72](), [compose/chain_parallel.go:30-53]().

### Chain Builder (`NewChain`)

`Chain` allows chaining components in a pipeline style (`AppendChatModel`, `AppendLambda`, `AppendParallel`, etc.) [compose/chain.go:37-72](). Under the hood, `Chain` wraps a `Graph` instance, making it fully compatible as a node in larger graphs (`AddGraphNode`) [compose/chain.go:64-71]().

Sources: [compose/chain.go:37-163]()

### Parallel Builder (`NewParallel`)

`Parallel` executes multiple nodes concurrently on the same input data, merging their outputs into a map keyed by output names [compose/chain_parallel.go:30-53]().

Sources: [compose/chain_parallel.go:30-53]()

## Edge Construction

Edges define data flow and control flow between nodes via `AddEdge` [compose/generic_graph.go:106-108]().

```go
err := graph.AddEdge(startNodeKey, endNodeKey)
```

### Edge Types and Internal Representation

The internal `addEdgeWithMappings` method manages two distinct edge types:
1. **Control Edges** (`controlEdges`): Define execution order dependencies [compose/graph.go:59]().
2. **Data Edges** (`dataEdges`): Define actual data flow paths [compose/graph.go:60]().

Sources: [compose/graph.go:57-89](), [compose/graph.go:232-294]()

## Graph Structure Internals

The internal `graph` struct maintains the graph definition [compose/graph.go:57-89]().

| Field | Type | Purpose |
|-------|------|---------|
| `nodes` | `map[string]*graphNode` | All added nodes [compose/graph.go:58](). |
| `controlEdges` | `map[string][]string` | Order dependencies [compose/graph.go:59](). |
| `dataEdges` | `map[string][]string` | Data connections [compose/graph.go:60](). |
| `branches` | `map[string][]*GraphBranch` | Conditional branches [compose/graph.go:61](). |

Sources: [compose/graph.go:57-89]()

## Build Error Handling

The graph accumulates construction errors in `buildError` [compose/graph.go:80](). Once set, all subsequent operations fail immediately [compose/graph.go:163-165]().

Sources: [compose/graph.go:80](), [compose/graph.go:163-165]()

---

# Page: Graph Compilation and Type System

# Graph Compilation and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/generic_graph.go](compose/generic_graph.go)
- [compose/graph.go](compose/graph.go)
- [compose/graph_compile_options.go](compose/graph_compile_options.go)
- [compose/graph_node.go](compose/graph_node.go)
- [compose/graph_test.go](compose/graph_test.go)
- [compose/introspect.go](compose/introspect.go)
- [compose/state.go](compose/state.go)
- [compose/state_test.go](compose/state_test.go)
- [compose/types.go](compose/types.go)
- [internal/callbacks/interface.go](internal/callbacks/interface.go)

</details>



This page documents the graph compilation process and type system in the Eino `compose` framework. Compilation transforms a user-defined computational graph structure (`Graph[I, O]`, `Chain`, or `Workflow`) into an executable `composableRunnable` via `compileAnyGraph` [compose/generic_graph.go:123-125](), while executing strict type checking, passthrough type inference, runtime type converter generation, and DAG validation.

## Overview

The compilation entry point is the `Compile` method on `Graph[I, O]`, which delegates to `compileAnyGraph` [compose/generic_graph.go:123-158](). The compilation sequence coordinates several internal subsystems defined in `compose/graph.go`:

1. **Structural Validation**: Validates reserved node names (`START`, `END`), verifies node existence, and determines graph run mode (`runTypeDAG` vs `runTypePregel`) [compose/graph.go:42-50], [compose/graph.go:162-183]().
2. **Type Inference & Validation**: Executes `updateToValidateMap` to iteratively infer passthrough node types and validate type assignability across data edges [compose/graph.go:526-602](), [compose/graph.go:1001-1040]().
3. **Runtime Converter Generation**: Generates `handlerPair` structures for edges requiring runtime type conversion [compose/graph.go:556-593]().
4. **Child Graph Compilation**: Compiles nested graphs recursively via `node.compileIfNeeded()` [compose/graph_node.go:121-149]().
5. **DAG Validation**: Checks for cycles using topological sorting when compiled in DAG mode [compose/graph.go:1042-1164]().
6. **Runner & Callback Initialization**: Constructs the execution runner and triggers `GraphCompileCallback.OnFinish` with `GraphInfo` [compose/generic_graph.go:127-158](), [compose/introspect.go:41-57]().

Once compiled, the graph structure becomes immutable; subsequent attempts to modify nodes or edges return `ErrGraphCompiled` [compose/graph.go:160-169]().

Sources: [compose/generic_graph.go:123-158](), [compose/graph.go:42-50](), [compose/graph.go:160-183](), [compose/graph.go:526-602](), [compose/graph_node.go:121-149]()

## Compilation Pipeline

The pipeline transforms graph definitions into an executable component.

```mermaid
graph TD
    GraphDef[""Graph[I, O] Definition""] --> Compile[""compileAnyGraph()""]
    Compile --> CheckStructure[""Structural & Run Mode Check""]
    CheckStructure --> TypeInfer[""Type Inference & Validation (updateToValidateMap)""]
    TypeInfer --> DAGCheck[""DAG Cycle Validation (validateDAG)""]
    DAGCheck --> HandlerGen[""Runtime Handler Generation (handlerPair)""]
    HandlerGen --> ChildCompile[""Nested Graph Compilation (compileIfNeeded)""]
    ChildCompile --> RunnerBuild[""Runner Construction (toGenericRunnable)""]
    RunnerBuild --> ComposableRun[""composableRunnable Product""]

    TypeInfer -. ""Iterates until stable"" .-> TypeInfer
```

**Graph Compilation Pipeline**

Sources: [compose/generic_graph.go:127-158](), [compose/graph.go:526-602](), [compose/graph.go:1042-1164](), [compose/graph_node.go:121-149]()

## Type System Architecture

The type system relies heavily on Go's `reflect.Type` to ensure type safety between producer nodes and consumer nodes.

### Core Type Structures

| Code Entity | Struct / Field | Role in Compilation |
| :--- | :--- | :--- |
| `graph` | `expectedInputType`, `expectedOutputType` | Graph-level expected types [compose/graph.go:74-75]() |
| `graphNode` | `inputType()`, `outputType()` | Resolves input/output `reflect.Type` for components and lambdas [compose/graph_node.go:93-119]() |
| `executorMeta` | `component`, `componentImplType` | Metadata for execution and callbacks [compose/graph_node.go:29-43]() |
| `composableRunnable` | `inputType`, `outputType` | Compiled execution unit metadata [compose/runnable.go:46-63]() |

Sources: [compose/graph.go:74-75](), [compose/graph_node.go:29-119](), [compose/runnable.go:46-63]()

### Type Assignability Logic

Type compatibility between nodes is evaluated during edge validation. The system classifies assignability into compile-time valid (`assignableTypeMustBe`), runtime-checked (`assignableTypeMay`), and invalid (`assignableTypeMustNot`).

```mermaid
graph TD
    Check[""checkAssignable(from, to)""] --> Identical{""Types Identical?"}
    Identical -->|Yes| MustBe[""assignableTypeMustBe""]
    Identical -->|No| AnyType{""Either is any?"}
    AnyType -->|Yes| May[""assignableTypeMay (Runtime Check)""]
    AnyType -->|No| Implements{""from implements to?"}
    Implements -->|Yes| MustBe
    Implements -->|No| MustNot[""assignableTypeMustNot (Compile Error)""]
```

**Type Assignability Decision Flow**

Sources: [compose/graph.go:556-593](), [compose/graph_test.go:137-180]()

## Type Validation and Passthrough Inference

Type validation and inference execute iteratively within `updateToValidateMap` [compose/graph.go:526-602]().

### Passthrough Node Type Inference

Passthrough nodes (created via `NewPassthroughNode()`, assigned `ComponentOfPassthrough`) have uninitialized input and output types (`nil`). The framework infers their types by inspecting adjacent nodes in data edges [compose/graph.go:1001-1040]().

```mermaid
graph LR
    NodeA[""NodeA (output: string)""] --> Pass1[""PassthroughNode (type: nil)""]
    Pass1 --> Pass2[""PassthroughNode (type: nil)""]
    Pass2 --> NodeB[""NodeB (input: string)""]

    subgraph "Inference Passes"
        Pass1 -.->|"Inferred as string"| Pass1
        Pass2 -.->|"Inferred as string"| Pass2
    end
```

**Passthrough Type Inference Propagation**

Sources: [compose/graph.go:526-602](), [compose/graph.go:1001-1040](), [compose/types.go:32]()

## Graph Run Modes and DAG Validation

Graphs operate under two execution modes: `runTypeDAG` and `runTypePregel` [compose/graph.go:43-50]().

### Run Mode Selection

```mermaid
graph TD
    Start[""compileOptions & Graph Type""] --> IsWorkflow{""Is Workflow or AllPredecessor?"}
    IsWorkflow -->|Yes| DAG[""runTypeDAG (Eager, AllPredecessor)""]
    IsWorkflow -->|No| Pregel[""runTypePregel (Lazy, AnyPredecessor)""]

    DAG --> ValidateDAG[""validateDAG() (Cycle Check)""]
    Pregel --> Skip[""Cycle Check Skipped (Cycles Allowed)""]
```

**Run Mode Selection Logic**

Sources: [compose/graph.go:43-50](), [compose/graph.go:644-665]()

### DAG Validation

When `runTypeDAG` is selected, `validateDAG` constructs a topological in-degree map to detect cycles [compose/graph.go:1042-1164](). If a cycle is detected, compilation halts and returns `DAGInvalidLoopErr`.

Sources: [compose/graph.go:1042-1164]()

## Handler Generation and Runtime Type Converters

When edge types cannot be statically verified at compile time (e.g., passing interface types or `any`), the compilation pipeline generates runtime type converters (`handlerPair`) stored in `handlerOnEdges`, `handlerPreNode`, and `handlerPreBranch` [compose/graph.go:86-89](), [compose/graph.go:556-593]().

```mermaid
graph TD
    Producer[""Producer Node Output""] --> EdgeHandler[""handlerOnEdges[start][end]""]
    EdgeHandler --> PreNode[""handlerPreNode[nodeKey]""]
    PreNode --> Consumer[""Consumer Node Input""]

    Producer --> PreBranch[""handlerPreBranch[start][idx]""]
    PreBranch --> BranchEval[""GraphBranch Evaluation""]
```

**Handler Insertion Architecture**

Sources: [compose/graph.go:86-89](), [compose/graph.go:556-593]()

## Compilation Callbacks (`GraphCompileCallback`)

The `GraphCompileCallback` interface enables inspection of the compiled graph structure [compose/introspect.go:54-57](). Upon successful compilation, `OnFinish` receives a populated `GraphInfo` structure [compose/introspect.go:41-52]().

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `Nodes` | `map[string]GraphNodeInfo` | Node instances, component types, and add-node options [compose/introspect.go:43]() |
| `Edges` | `map[string][]string` | Control flow edges [compose/introspect.go:44]() |
| `DataEdges` | `map[string][]string` | Data flow edges [compose/introspect.go:45]() |
| `Branches` | `map[string][]GraphBranch` | Conditional branches [compose/introspect.go:46]() |
| `InputType`, `OutputType` | `reflect.Type` | Graph boundary types [compose/introspect.go:47]() |

Sources: [compose/introspect.go:27-57](), [compose/graph.go:913-990]()

## State and Type Safety

When local state is enabled via `WithGenLocalState`, compilation validates state handlers (`StatePreHandler`, `StatePostHandler`) to ensure strict type matching between the graph state and the individual node handlers [compose/generic_graph.go:35-44](), [compose/graph.go:200-234]().

Sources: [compose/generic_graph.go:35-44](), [compose/graph.go:200-234](), [compose/state.go:175-196]()

## Error Handling

Compilation failures return explicit errors during the `Compile` call:
- `ErrGraphCompiled`: Returned when modifying a graph after compilation [compose/graph.go:160-169]().
- Type Mismatch Errors: Returned when `checkAssignable` encounters incompatible types between connected nodes [compose/graph.go:556-561]().
- `DAGInvalidLoopErr`: Returned when a cycle is detected in DAG mode [compose/graph.go:1042-1164]().
- State Type Mismatches: Returned when node state handlers violate graph state typing [compose/graph.go:200-234]().

Sources: [compose/graph.go:160-169](), [compose/graph.go:200-234](), [compose/graph.go:556-561](), [compose/graph.go:1042-1164]()

---

# Page: Workflow System and Field Mapping

# Workflow System and Field Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/field_mapping.go](compose/field_mapping.go)
- [compose/workflow.go](compose/workflow.go)
- [compose/workflow_test.go](compose/workflow_test.go)

</details>



## Purpose and Scope

This document describes the Workflow system, a higher-level abstraction over the Graph composition system that uses declarative field mappings to control data flow between nodes. Workflows provide a more intuitive interface for building data transformation pipelines by explicitly specifying how data from predecessor nodes should be mapped to successor nodes.

For information about the underlying Graph system and node types, see [Graph Construction and Node Types](3.1). For details on how compiled workflows execute, see [Execution Engine and Runner](4.1). For branching logic within workflows, see [Branching and Conditional Execution](3.4).

Sources: [compose/workflow.go:43-51](), [compose/field_mapping.go:31-37]()

---

## Workflow vs Graph Architecture

The Workflow is a wrapper around the Graph system that replaces low-level `AddEdge` calls with declarative dependency and field mapping declarations. Both compile to the same underlying execution engine.

Title: Workflow System Architecture with Code Entities
```mermaid
graph TB
    subgraph "User API Layer"
        WF["Workflow[I, O]"]
        WFNode["WorkflowNode"]
        FM["FieldMapping"]
    end
    
    subgraph "Mapping Declarations"
        AddInput["AddInput(fromKey, ...mappings)"]
        AddDep["AddDependency(fromKey)"]
        SetStatic["SetStaticValue(path, value)"]
    end
    
    subgraph "Internal Graph Layer"
        GraphStruct["graph struct"]
        CompileAny["compileAnyGraph[I, O]()"]
    end
    
    subgraph "Compiled Runtime"
        Runner["composableRunnable"]
    end
    
    WF -->|"NewWorkflow()"| WFNode
    WFNode --> AddInput
    WFNode --> AddDep
    WFNode --> SetStatic
    
    AddInput -->|"FromField/ToField/MapFields"| FM
    FM --> GraphStruct
    
    WF --"Compile()"--> CompileAny
    CompileAny --> GraphStruct
    GraphStruct --> Runner
```
Sources: [compose/workflow.go:43-84](), [compose/workflow.go:178-195]()

**Key Differences:**

| Aspect | Graph | Workflow |
|--------|-------|----------|
| Edge Creation | `AddEdge(from, to)` [compose/workflow.go:43-43]() | `node.AddInput(from, mappings)` [compose/workflow.go:178-181]() |
| Data Mapping | Implicit (entire output → entire input) | Explicit field mappings via `FieldMapping` [compose/field_mapping.go:31-37]() |
| Dependency Declaration | Edges only | Separated data/execution dependencies via `dependencyType` [compose/workflow.go:52-58]() |
| Trigger Mode | Configurable | Always `AllPredecessor` [compose/workflow.go:43-44]() |
| Cycles | Supported (with Pregel mode) | Not supported [compose/workflow.go:43-44]() |

Sources: [compose/workflow.go:43-58](), [compose/field_mapping.go:31-37]()

---

## WorkflowNode and Dependency Declaration

Each node addition method (e.g., `AddChatModelNode`, `AddLambdaNode`) returns a `WorkflowNode` [compose/workflow.go:33-41]() that provides fluent methods for declaring dependencies and mappings.

Title: WorkflowNode Dependency Management
```mermaid
graph LR
    subgraph "WorkflowNode Methods"
        AI["AddInput(fromKey, mappings)"]
        AD["AddDependency(fromKey)"]
        SV["SetStaticValue(path, value)"]
    end
    
    subgraph "Internal State"
        AddInputs["addInputs []func() error"]
        StaticVals["staticValues map[string]any"]
        MappedPaths["mappedFieldPath map[string]any"]
    end
    
    subgraph "Dependency Types"
        Normal["normalDependency"]
        NoDirect["noDirectDependency"]
        Branch["branchDependency"]
    end
    
    AI --> AddInputs
    AD --> AddInputs
    SV --> StaticVals
    
    AddInputs --"compile time"--> Normal
    AddInputs --"WithNoDirectDependency()"--> NoDirect
```
Sources: [compose/workflow.go:33-41](), [compose/workflow.go:178-296]()

### Basic Dependency Methods

- **`AddInput`**: Created via [compose/workflow.go:178-181]() to establish both data and execution dependencies. If no mappings are provided, the entire output of the predecessor is used.
- **`AddDependency`**: Created via [compose/workflow.go:250-252]() to establish execution-only dependencies without data transfer.
- **`SetStaticValue`**: Created via [compose/workflow.go:293-296]() to inject compile-time constants into specific fields of a node's input.

Sources: [compose/workflow.go:178-296]()

---

## Field Mapping System

Field mappings control how data flows from predecessor nodes to successor nodes, supporting struct fields, map keys, and nested paths.

Title: FieldMapping Code Entities and Transformation
```mermaid
graph TB
    subgraph "Creation Functions"
        FF["FromField(from)"]
        TF["ToField(to, opts)"]
        MF["MapFields(from, to)"]
        FFP["FromFieldPath(path)"]
        TFP["ToFieldPath(path, opts)"]
        MFP["MapFieldPaths(fromPath, toPath)"]
    end
    
    subgraph "Core Struct"
        FM["FieldMapping struct"]
    end
    
    subgraph "Runtime Converters"
        BC["buildFieldMappingConverter[I]()"]
        BSC["buildStreamFieldMappingConverter[I]()"]
    end
    
    FF --> FM
    TF --> FM
    MF --> FM
    FFP --> FM
    TFP --> FM
    MFP --> FM
    
    FM --> BC
    FM --> BSC
```
Sources: [compose/field_mapping.go:31-194](), [compose/field_mapping.go:212-235]()

### Basic Field Mappings

- **`FromField`**: Defined in [compose/field_mapping.go:65-69](), maps a single predecessor field to the entire successor input as an exclusive mapping.
- **`ToField`**: Defined in [compose/field_mapping.go:73-81](), maps the entire predecessor output to a single successor field.
- **`MapFields`**: Defined in [compose/field_mapping.go:85-90](), maps a single predecessor field to a single successor field.

### Nested Field Paths

`FieldPath` [compose/field_mapping.go:125-138]() represents a path to a nested struct field or map key using an internal unit separator (`\x1F`) [compose/field_mapping.go:142]().

Sources: [compose/field_mapping.go:65-142]()

---

## Field Mapping Compilation and Validation

Field mappings undergo type checking at compile time. If types are compatible, Eino builds optimized converters via `buildFieldMappingConverter` [compose/field_mapping.go:212-221]() and `buildStreamFieldMappingConverter` [compose/field_mapping.go:223-235]().

Sources: [compose/field_mapping.go:212-235]()

---

## Static Values

Static values allow users to set constant values for specific fields in a node's input using `SetStaticValue` [compose/workflow.go:293-296](), which are stored in `WorkflowNode.staticValues` [compose/workflow.go:38-41]() and merged with dynamic inputs at runtime.

Sources: [compose/workflow.go:38-41](), [compose/workflow.go:293-296]()

---

## Cross-Branch Data Flow

The `WithNoDirectDependency()` option [compose/workflow.go:185-187]() enables nodes to receive data from predecessor branches without enforcing strict execution blockages, facilitating cross-branch communication.

Sources: [compose/workflow.go:185-187]()

---

## Custom Extractors

Custom extractors can be attached to field mappings via `WithCustomExtractor` [compose/field_mapping.go:199-206]() to handle complex extraction logic via `func(input any) (any, error)`.

Sources: [compose/field_mapping.go:199-206]()

---

## Workflow Compilation Process

Compilation transforms the high-level `Workflow` into a runnable `graph` via `Workflow.Compile` [compose/workflow.go:82-84]().

Sources: [compose/workflow.go:82-84]()

---

## Complete Workflow Example

The following pattern demonstrates workflow construction with node inputs, state management, and field mappings as tested in `TestWorkflow` [compose/workflow_test.go:36-243]().

```go
w := NewWorkflow[*structA, *structEnd](WithGenLocalState(func(context.Context) *state { return &state{} }))

w.AddGraphNode("B", subGraph).
    AddInput(START, FromField("Field1"))

w.AddLambdaNode("E", lambda).
    AddInput("B", MapFields("Field1", "Field1")).
    AddInput("C", MapFields("Field1", "Field2"))

w.End().AddInput("F", ToField("Field1"))

compiled, err := w.Compile(ctx)
```
Sources: [compose/workflow_test.go:138-213]()

---

# Page: Branching and Conditional Execution

# Branching and Conditional Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.commit-rules.json](.github/.commit-rules.json)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.golangci.yaml](.golangci.yaml)
- [.licenserc.yaml](.licenserc.yaml)
- [_typos.toml](_typos.toml)
- [compose/branch.go](compose/branch.go)
- [compose/branch_test.go](compose/branch_test.go)
- [compose/chain_branch_test.go](compose/chain_branch_test.go)

</details>



This document details the branching and conditional execution mechanisms within Eino's `compose` package [compose/branch.go:17-17](), explaining how `GraphBranch`, `AddBranch`, conditional routing, stream-based branches, and `ChainBranch` control execution paths across graphs and workflows.

---

## 1. Purpose and Scope

Static edges in Eino graphs define fixed data and control flows between nodes. However, LLM applications frequently require dynamic routing—such as deciding whether to execute a tool, repeat a chat model turn, or fallback to an alternative path based on the output of a preceding node. 

The branching subsystem provides this capability through `GraphBranch`, supporting single-target and multi-target routing for both standard (invoke) inputs and streaming (`schema.StreamReader`) inputs [compose/branch.go:28-50]().

Sources: [compose/branch.go:17-50]()

---

## 2. Core Data Structures and Condition Signatures

Branches are defined by condition functions that inspect a node's output and return either a single target node key or a map of valid target nodes [compose/branch.go:28-38]().

### Condition Types

- **`GraphBranchCondition[T]`**: Evaluates a standard input of type `T` to return a single target node key (`string`) and an error [compose/branch.go:29-30]().
- **`StreamGraphBranchCondition[T]`**: Evaluates a `*schema.StreamReader[T]` to return a single target node key (`string`) and an error [compose/branch.go:31-32]().
- **`GraphMultiBranchCondition[T]`**: Evaluates a standard input of type `T` to return a map of multiple target node keys (`map[string]bool`) and an error [compose/branch.go:34-35]().
- **`StreamGraphMultiBranchCondition[T]`**: Evaluates a `*schema.StreamReader[T]` to return a map of multiple target node keys (`map[string]bool`) and an error [compose/branch.go:37-38]().

### The `GraphBranch` Struct

The `GraphBranch` struct encapsulates the closures, expected input type (`reflect.Type`), and permitted destination nodes (`endNodes`) [compose/branch.go:42-50]().

| Field | Type | Description |
|-------|------|-------------|
| `invoke` | `func(context.Context, any) ([]string, error)` | Standard invocation closure executing the condition and returning matched end nodes [compose/branch.go:43]() |
| `collect` | `func(context.Context, streamReader) ([]string, error)` | Stream collection closure processing a `StreamReader` input [compose/branch.go:44]() |
| `inputType` | `reflect.Type` | Expected reflection type for runtime type checking [compose/branch.go:45]() |
| `endNodes` | `map[string]bool` | Explicit whitelist of allowed destination node keys [compose/branch.go:47]() |

Sources: [compose/branch.go:28-50]()

---

## 3. Creating and Registering Branches

Branches are constructed using package-level factory functions and are registered to graphs using `AddBranch` [compose/branch.go:89-176]().

### Factory Functions

1. `NewGraphBranch[T any](condition GraphBranchCondition[T], endNodes map[string]bool) *GraphBranch` [compose/branch.go:145]()
2. `NewStreamGraphBranch[T any](condition StreamGraphBranchCondition[T], endNodes map[string]bool) *GraphBranch` [compose/branch.go:168]()
3. `NewGraphMultiBranch[T any](condition GraphMultiBranchCondition[T], endNodes map[string]bool) *GraphBranch` [compose/branch.go:89]()
4. `NewStreamGraphMultiBranch[T any](condition StreamGraphMultiBranchCondition[T], endNodes map[string]bool) *GraphBranch` [compose/branch.go:111]()

### Code Entity Architecture

Title: "Branching Code Entity Architecture"

```mermaid
classDiagram
    class GraphBranch {
        +invoke func(context.Context, any) ([]string, error)
        +collect func(context.Context, streamReader) ([]string, error)
        +inputType reflect.Type
        +endNodes map[string]bool
        +GetEndNode() map[string]bool
    }
    class Graph {
        +AddBranch(startNode string, branch *GraphBranch) error
    }
    class ChainBranch {
        -internalBranch *GraphBranch
        +AddLambda(key string, node AnyNode) ChainBranch
    }

    GraphBranch <-- NewGraphBranch : "creates"
    GraphBranch <-- NewGraphMultiBranch : "creates"
    GraphBranch <-- NewStreamGraphBranch : "creates"
    GraphBranch <-- NewStreamGraphMultiBranch : "creates"
    Graph "1" *-- "many" GraphBranch : "contains"
    ChainBranch o-- GraphBranch : "wraps"
```

Sources: [compose/branch.go:42-176](), [compose/chain_branch_test.go:50-100]()

---

## 4. Execution Flow and Routing Control

When a node preceding a branch finishes execution, the execution engine invokes the branch's routing logic [compose/branch.go:42-50]().

Title: "Branch Execution and Control Flow"

```mermaid
flowchart TD
    SourceNode["SourceNode"] --> EvaluateBranch["GraphBranch.invoke or collect"]
    EvaluateBranch --> CheckCondition{"Condition Evaluates"}
    CheckCondition -->|Single Key| ValidateSingle["Check if Key in endNodes"]
    CheckCondition -->|Multi Map| ValidateMulti["Check if All Keys in endNodes"]
    CheckCondition -->|Error| HandleError["Return Execution Error"]
    ValidateSingle --> Route["Route to Target Node(s)"]
    ValidateMulti --> Route
```

### Type Assertion and Safety

Inside `newGraphBranch`, inputs are type-asserted to target type `T`. If `input` is `nil` and `T` is an interface type, an explicit typed `nil` is instantiated to prevent assertion failures [compose/branch.go:57-73](). Furthermore, multi-branch returns are validated against the `endNodes` map; returning an unlisted node key triggers an error [compose/branch.go:97-100]().

Sources: [compose/branch.go:42-85](), [compose/branch.go:97-100]()

---

## 5. Chain and Workflow Integration

In sequential `Chain` structures, branching is supported via `ChainBranch` [compose/chain_branch_test.go:50-57](). It encapsulates an internal `GraphBranch` and provides fluent builder methods (such as `AddLambda`, `AddChatTemplate`, etc.) to register target nodes inline within the chain definition [compose/chain_branch_test.go:51-57]().

Sources: [compose/chain_branch_test.go:50-96]()

---

# Page: Graph Execution System

# Graph Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/agentic_react_test.go](adk/agentic_react_test.go)
- [compose/checkpoint.go](compose/checkpoint.go)
- [compose/checkpoint_test.go](compose/checkpoint_test.go)
- [compose/graph_call_options.go](compose/graph_call_options.go)
- [compose/graph_run.go](compose/graph_run.go)

</details>



This document describes the internal execution engine that runs compiled graphs in Eino. The execution system is responsible for scheduling nodes, managing data flow through channels, coordinating parallel/sequential execution, and handling interrupts and checkpoints. 

For information about constructing and compiling graphs, see [Graph Composition System](#3). For information about interrupt system architecture across all components, see [Interrupt System Architecture](#7.3). 

For deep technical details, refer to the child pages:
- **Execution Engine and Runner**: [Execution Engine and Runner](#4.1)
- **Task Manager and Channel System**: [Task Manager and Channel System](#4.2)
- **Checkpointing and Interrupts**: [Checkpointing and Interrupts](#4.3)
- **Serialization and State Persistence**: [Serialization and State Persistence](#4.4)

## Overview

The graph execution system transforms a compiled graph structure into a running computation. It operates as a state machine that iteratively determines node readiness, submits ready nodes as tasks, executes them concurrently or sequentially, updates channels, and checks for termination conditions or interrupts [compose/graph_run.go:109-359](), [compose/graph_manager.go:189-350]().

Sources: [compose/graph_run.go:109-359](), [compose/graph_manager.go:189-350]()

## Code Entity Space Mapping

The following diagrams map the conceptual execution flow and persistence models to specific Go entities and structures in the Eino codebase.

### Execution Coordinator Mapping
This diagram shows how execution orchestration components are represented by structs and interfaces in code.

```mermaid
graph LR
    subgraph "Execution Orchestration"
        Runner["runner struct<br/>(compose/graph_run.go)"]
        TaskManager["taskManager struct<br/>(compose/graph_manager.go)"]
        ChannelManager["channelManager struct<br/>(compose/graph_manager.go)"]
    end

    subgraph "Execution Units"
        Task["task struct<br/>(compose/graph_manager.go)"]
        ChanCall["chanCall struct<br/>(compose/graph_run.go)"]
        Runnable["composableRunnable struct<br/>(compose/graph_compile.go)"]
    end

    Runner -->|"owns"| TaskManager
    Runner -->|"owns"| ChannelManager
    Runner -->|"creates"| Task
    Task -->|"executes"| ChanCall
    ChanCall -->|"wraps"| Runnable
    TaskManager -->|"manages lifecycle of"| Task
```
Sources: [compose/graph_run.go:31-84](), [compose/graph_manager.go:115-283]()

### State and Interrupt Mapping
This diagram associates persistence and interrupt entities with their code definitions.

```mermaid
graph TD
    subgraph "Persistence Entities"
        CP["checkpoint struct<br/>(compose/checkpoint.go)"]
        Store["CheckPointStore interface<br/>(compose/checkpoint.go)"]
        Serializer["Serializer interface<br/>(compose/checkpoint.go)"]
    end

    subgraph "Interrupt Entities"
        Signal["InterruptSignal struct<br/>(internal/core/interrupt.go)"]
        Ctx["InterruptCtx struct<br/>(internal/core/interrupt.go)"]
        Address["Address type<br/>(internal/core/interrupt.go)"]
    end

    CP -->|"stored in"| Store
    CP -->|"marshaled by"| Serializer
    CP -->|"contains"| Address
    Signal -->|"produces"| Ctx
    Runner["runner"] -->|"returns"| Signal
```
Sources: [compose/checkpoint.go:51-117](), [compose/graph_run.go:226-234](), [compose/graph_call_options.go:72-85]()

## Core Subsystems

The graph execution system is organized into four major subsystems, detailed in their respective child pages:

### 1. Execution Engine and Runner
The `runner` struct coordinates the execution lifecycle [compose/graph_run.go:43-84](). It exposes synchronous (`invoke`) [compose/graph_run.go:85-87]() and streaming (`transform`) [compose/graph_run.go:89-96]() entry points, wrapping graph nodes into `composableRunnable` instances and supporting Pregel and DAG execution modes.
For details, see [Execution Engine and Runner](#4.1).

### 2. Task Manager and Channel System
The `taskManager` handles task submission, synchronization, and worker goroutine lifecycles [compose/graph_manager.go:269-283](). Concurrently, the `channelManager` manages data flow via the `channel` interface, supporting pre/post-handlers and fan-in merge configurations.
For details, see [Task Manager and Channel System](#4.2).

### 3. Checkpointing and Interrupts
The checkpointing system saves and restores graph execution state via `CheckPointStore` [compose/checkpoint.go:53](). It handles node-level interrupts via `Interrupt()` and `StatefulInterrupt()` [compose/interrupt.go:110-137]() as well as external graph cancellations via `WithGraphInterrupt` [compose/graph_call_options.go:78-88]().
For details, see [Checkpointing and Interrupts](#4.3).

### 4. Serialization and State Persistence
State persistence relies on `InternalSerializer` [compose/checkpoint.go:201]() and type registration mechanisms (`schema.Register` and `schema.RegisterName`) [compose/checkpoint.go:31-36]() to serialize checkpoints and channels reliably.
For details, see [Serialization and State Persistence](#4.4).

Sources: [compose/graph_run.go:31-96](), [compose/graph_manager.go:269-283](), [compose/checkpoint.go:31-65](), [compose/interrupt.go:110-137](), [compose/graph_call_options.go:78-88]()

---

# Page: Execution Engine and Runner

# Execution Engine and Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/agentic_react_test.go](adk/agentic_react_test.go)
- [compose/checkpoint.go](compose/checkpoint.go)
- [compose/checkpoint_test.go](compose/checkpoint_test.go)
- [compose/error.go](compose/error.go)
- [compose/error_test.go](compose/error_test.go)
- [compose/graph_call_options.go](compose/graph_call_options.go)
- [compose/graph_run.go](compose/graph_run.go)
- [compose/runnable.go](compose/runnable.go)

</details>



## Purpose and Scope

This document describes the execution engine that runs compiled graphs in Eino. It focuses on the `runner` struct, its execution lifecycle, entry points (`invoke` and `transform`), the `composableRunnable` wrapper, and the two execution modes: Pregel versus DAG.

For information about the channel system and task manager that the runner uses internally, see [Task Manager and Channel System (4.2)](). For details on checkpoint and interrupt handling, see [Checkpointing and Interrupts (4.3)](). For graph compilation and type systems, see [Graph Compilation and Type System (3.2)]().

Sources: [compose/graph_run.go:1-1054]()

---

## The Runner Structure

The `runner` struct is the primary execution engine created during graph compilation. It contains all the state necessary to execute a compiled graph, including graph topology, execution configurations, type information, and handlers.

```mermaid
graph TB
    subgraph "Runner Structure [compose/graph_run.go:43-84]"
        R["runner"]
        
        subgraph "Graph Topology"
            CS["chanSubscribeTo map[string]*chanCall"]
            SUCC["successors map[string][]string"]
            DPRED["dataPredecessors map[string][]string"]
            CPRED["controlPredecessors map[string][]string"]
        end
        
        subgraph "Execution Configuration"
            CB["chanBuilder"]
            EAGER["eager bool"]
            DAG["dag bool"]
            OPTS["options graphCompileOptions"]
        end
        
        subgraph "Type Information"
            IT["inputType reflect.Type"]
            OT["outputType reflect.Type"]
            GH["genericHelper"]
        end
        
        subgraph "Handlers and Managers"
            EHM["edgeHandlerManager"]
            PNHM["preNodeHandlerManager"]
            PBHM["preBranchHandlerManager"]
        end
        
        subgraph "Checkpoint and Interrupt"
            CP["checkPointer"]
            IBN["interruptBeforeNodes"]
            IAN["interruptAfterNodes"]
        end
        
        R --> CS
        R --> SUCC
        R --> DPRED
        R --> CPRED
        R --> CB
        R --> EAGER
        R --> DAG
        R --> IT
        R --> OT
        R --> GH
        R --> EHM
        R --> PNHM
        R --> PBHM
        R --> CP
        R --> IBN
        R --> IAN
    end
```

**Key Fields Explained:**

| Field | Type | Purpose |
|-------|------|---------|
| `chanSubscribeTo` | `map[string]*chanCall` | Maps node keys to their executable actions and output destinations [compose/graph_run.go:44]() |
| `successors` | `map[string][]string` | Forward edges in the graph [compose/graph_run.go:46]() |
| `dataPredecessors` | `map[string][]string` | Nodes that provide data inputs to each node [compose/graph_run.go:47]() |
| `controlPredecessors` | `map[string][]string` | Nodes that must complete before a node can execute [compose/graph_run.go:48]() |
| `eager` | `bool` | If false, waits for all parallel tasks to complete (Pregel mode) [compose/graph_run.go:53]() |
| `dag` | `bool` | If true, uses DAG execution mode (`AllPredecessor` trigger) [compose/graph_run.go:54]() |
| `chanBuilder` | `chanBuilder` | Factory function for creating channels [compose/graph_run.go:52]() |
| `inputType`, `outputType` | `reflect.Type` | Type information for runtime validation [compose/graph_run.go:60-61]() |

Sources: [compose/graph_run.go:43-84]()

---

## Execution Modes: Pregel vs DAG

The runner supports two execution modes that control task scheduling and channel behavior, initialized via `initChannelManager` [compose/graph_run.go:129]().

### Pregel Mode (Default)
- **Trigger:** Any predecessor completion can trigger a node.
- **Channel:** Uses `pregelChannel` implementation [compose/checkpoint.go:33]().
- **Parallelism:** Processes tasks as soon as any input arrives.
- **Implementation:** Focuses on data-driven execution where nodes fire as soon as they receive relevant input [compose/graph_run.go:53, 129]().

### DAG Mode (AllPredecessor)
- **Trigger:** Node executes only after ALL predecessors complete.
- **Channel:** Uses `dagChannel` implementation [compose/checkpoint.go:32]().
- **Parallelism:** Maximum parallelism when dependencies allow.
- **Implementation:** Ensures all dependencies (data and control) are met before a node starts [compose/graph_run.go:54, 129]().

```mermaid
graph LR
    subgraph "Mode Selection [compose/graph_run.go:129]"
        DAG_FLAG["dag bool"]
        EAGER_FLAG["eager bool"]
        CB["chanBuilder"]
    end
    
    subgraph "Pregel Mode"
        PREGEL["dag = false"]
        PREGEL_EXEC["Execute on ANY ready"]
    end
    
    subgraph "DAG Mode"
        DAG_M["dag = true"]
        DAG_EXEC["Execute when ALL complete"]
    end
    
    DAG_FLAG -->|false| PREGEL
    DAG_FLAG -->|true| DAG_M
    
    PREGEL --> PREGEL_EXEC
    DAG_M --> DAG_EXEC
```

Sources: [compose/graph_run.go:43-84](), [compose/graph_run.go:129](), [compose/checkpoint.go:30-36]()

---

## Invocation Entry Points

The runner provides two primary entry points that correspond to synchronous and streaming execution:

### invoke Method
```go
func (r *runner) invoke(ctx context.Context, input any, opts ...Option) (any, error)
```
Executes the graph synchronously, processing concrete values. Internally calls `run` with `isStream=false` [compose/graph_run.go:85-87]().

### transform Method
```go
func (r *runner) transform(ctx context.Context, input streamReader, opts ...Option) (streamReader, error)
```
Executes the graph in streaming mode, processing `streamReader` values. Internally calls `run` with `isStream=true` [compose/graph_run.go:89-96]().

### Runnable Call Wrappers
The runner uses function wrappers to unify invoke and transform execution paths:
```go
type runnableCallWrapper func(context.Context, *composableRunnable, any, ...any) (any, error)

func runnableInvoke(ctx context.Context, r *composableRunnable, input any, opts ...any) (any, error) // [compose/graph_run.go:100-102]()
func runnableTransform(ctx context.Context, r *composableRunnable, input any, opts ...any) (any, error) // [compose/graph_run.go:104-106]()
```

Sources: [compose/graph_run.go:85-107]()

---

## Execution Lifecycle

The `run` method implements the core execution loop, orchestrating initialization, task execution, and completion detection [compose/graph_run.go:108]().

### Lifecycle Phases

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    state Initialization {
        [*] --> SetupCallbacks
        SetupCallbacks --> InitManagers
        InitManagers --> ResolveOptions
        ResolveOptions --> CheckpointOrStart
        
        state CheckpointOrStart {
            [*] --> CheckCheckpoint
            CheckCheckpoint --> LoadFromStore: Checkpoint ID provided
            CheckCheckpoint --> LoadFromContext: In subgraph
            CheckCheckpoint --> InitializeFromSTART: No checkpoint
            
            LoadFromStore --> RestoreState
            LoadFromContext --> RestoreState
            RestoreState --> RestoreTasks
            
            InitializeFromSTART --> CalculateFirstTasks
            CalculateFirstTasks --> CheckInterruptBefore
        }
    }
    
    Initialization --> ExecutionLoop: nextTasks ready
    
    state ExecutionLoop {
        [*] --> CheckContext
        CheckContext --> SubmitTasks
        SubmitTasks --> WaitForCompletion
        WaitForCompletion --> HandleInterrupts
        HandleInterrupts --> CalculateNext
        CalculateNext --> CheckEnd
        
        CheckEnd --> [*]: END reached
        CheckEnd --> CheckContext: Continue
    }
    
    ExecutionLoop --> [*]: Return result
    ExecutionLoop --> InterruptError: Interrupt triggered
```

Sources: [compose/graph_run.go:108-360]()

---

## Composable Runnable Wrapper

The `toComposableRunnable` method converts a runner into a `composableRunnable`, which is the standard interface for all executable components in Eino [compose/runnable.go:46-63]().

```mermaid
graph LR
    RUNNER["runner [compose/graph_run.go:43]"]
    
    TO_COMP["toComposableRunnable()"]
    
    COMP_RUN["composableRunnable [compose/runnable.go:46]"]
    
    subgraph "Wrapped Methods"
        I_FUNC["i: func calls runner.invoke"]
        T_FUNC["t: func calls runner.transform"]
    end
    
    RUNNER --> TO_COMP
    TO_COMP --> COMP_RUN
    
    COMP_RUN --> I_FUNC
    COMP_RUN --> T_FUNC
```

**Key Characteristics:**
- **Option Transparency:** Sets `optionType` to forward all call-time options [compose/graph_run.go:1001]().
- **Type Preservation:** Preserves `inputType` and `outputType` for runtime validation [compose/graph_run.go:60-61]().
- **Generic Support:** Uses `genericHelper` to handle type assertions and conversions [compose/runnable.go:54]().

Sources: [compose/graph_run.go:43-84](), [compose/runnable.go:46-63]()

---

## Run Method Initialization

Before entering the main loop, the `run` method performs initialization based on checkpoint presence or start conditions [compose/graph_run.go:155]().

```mermaid
graph TB
    CHECK["Check for checkpoint [compose/graph_run.go:156]"]
    
    CTX_CP["getCheckPointFromCtx() [compose/graph_run.go:156]"]
    STORE_CP["getCheckPointFromStore() [compose/graph_run.go:179]"]
    
    RESTORE_STATE["restoreCheckPointState() [compose/graph_run.go:166]"]
    
    RESTORE_TASKS["restoreTasks() [compose/graph_run.go:174]"]
    
    START_TASKS["calculateNextTasks(START)"]
    
    CHECK --> CTX_CP
    CTX_CP -->|Yes| RESTORE_STATE
    CTX_CP -->|No| STORE_CP
    STORE_CP -->|Yes| RESTORE_STATE
    STORE_CP -->|No| START_TASKS
    
    RESTORE_STATE --> RESTORE_TASKS
    RESTORE_TASKS --> MAIN_LOOP["Enter main loop"]
```

Sources: [compose/graph_run.go:155-235]()

---

## Error Handling and Interrupts

The runner integrates error wrapping and interrupt detection into the execution loop [compose/graph_run.go:110-122, 266]().

```mermaid
graph TB
    WAIT["tm.wait()"]
    
    COLLECT["Collect completed tasks"]
    
    CHECK_INT["Check Interrupts [compose/graph_run.go:266]"]
    
    SUBGRAPH_INT["isSubGraphInterrupt()"]
    RERUN_INT["Rerun nodes extra?"]
    AFTER_INT["interruptAfterNodes?"]
    
    HANDLE_COMPLEX["handleInterruptWithSubGraphAndRerunNodes()"]
    
    WAIT --> COLLECT
    COLLECT --> CHECK_INT
    
    CHECK_INT --> SUBGRAPH_INT
    CHECK_INT --> RERUN_INT
    CHECK_INT --> AFTER_INT
    
    SUBGRAPH_INT -->|Yes| HANDLE_COMPLEX
    RERUN_INT -->|Yes| HANDLE_COMPLEX
    AFTER_INT -->|Yes| HANDLE_COMPLEX
```

**Error and Interrupt Mechanisms:**
1. **Internal Errors:** Wrapped via `internalError` carrying node path metadata [compose/error.go:54-77]().
2. **Subgraph Interrupts:** Captured via specialized error structures [compose/checkpoint.go:131]().
3. **Graph Interrupt Signal:** Controlled via `WithGraphInterrupt` contexts monitoring cancellation signals [compose/graph_call_options.go:72-88]().

Sources: [compose/graph_run.go:108-360](), [compose/error.go:54-77](), [compose/graph_call_options.go:72-88]()

---

# Page: Task Manager and Channel System

# Task Manager and Channel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/dag.go](compose/dag.go)
- [compose/graph_manager.go](compose/graph_manager.go)
- [compose/graph_manager_test.go](compose/graph_manager_test.go)
- [compose/pregel.go](compose/pregel.go)
- [internal/channel.go](internal/channel.go)
- [internal/channel_test.go](internal/channel_test.go)

</details>



The Task Manager and Channel System forms the execution engine's core, responsible for orchestrating node execution and managing data flow between nodes in compiled graphs. The `taskManager` schedules and executes graph nodes as tasks (supporting both parallel and sequential modes), while the `channelManager` tracks data dependencies and determines when nodes are ready to execute.

This page covers the internal execution machinery. For the higher-level execution lifecycle and entry points, see [Execution Engine and Runner](4.1). For checkpoint integration with the task system, see [Checkpointing and Interrupts](4.3).

---

## Channel System

### Channel Interface and Core Concepts

The `channel` interface abstracts data flow between nodes, tracking both **data predecessors** (nodes providing input values) and **control predecessors** (nodes controlling execution flow without data transfer). Each node in the graph has an associated channel that collects inputs and determines readiness.

**Channel System Architecture**
```mermaid
graph TB
    subgraph "Channel Interface [compose/graph_manager.go:29-38]"
        Interface["channel interface"]
        ReportValues["reportValues(map[string]any)<br/>Receive data from predecessors"]
        ReportDeps["reportDependencies([]string)<br/>Mark control dependencies satisfied"]
        ReportSkip["reportSkip([]string)<br/>Mark branches as skipped"]
        Get["get(isStream, nodeKey, edgeHandler)<br/>Retrieve value when ready"]
        Convert["convertValues(fn)<br/>Transform stored values"]
        Load["load(channel)<br/>Restore from checkpoint"]
        SetMerge["setMergeConfig(FanInMergeConfig)<br/>Configure multi-input merge"]
    end

    Interface --> ReportValues
    Interface --> ReportDeps
    Interface --> ReportSkip
    Interface --> Get
    Interface --> Convert
    Interface --> Load
    Interface --> SetMerge

    subgraph "Implementation Space"
        Pregel["pregelChannel [compose/pregel.go:25]<br/>Stores last value from each predecessor"]
        DAG["dagChannel [compose/dag.go:50]<br/>Requires all predecessors before ready"]
    end

    Interface -.implements.-> Pregel
    Interface -.implements.-> DAG
```

Sources: [compose/graph_manager.go:29-38](), [compose/pregel.go:25-29](), [compose/dag.go:50-60]()

The channel system distinguishes between two types of predecessor relationships:

| Predecessor Type | Purpose | Example |
|-----------------|---------|---------|
| **Data Predecessors** | Provide actual input values to the node | Edge from node A to node B transfers data [compose/graph_run.go:47]() |
| **Control Predecessors** | Gate execution without transferring data | Branch condition controls which nodes run [compose/graph_run.go:48]() |

Sources: [compose/graph_run.go:46-48](), [compose/graph_manager.go:120-121]()

### Channel Manager

The `channelManager` coordinates all channels in a graph, maintaining the network topology and orchestrating data flow updates.

**Channel Manager Internal Structure**
```mermaid
graph LR
    subgraph "channelManager Entity [compose/graph_manager.go:115-125]"
        CM["channelManager"]
        Channels["channels map[string]channel<br/>One channel per node"]
        Successors["successors map[string][]string<br/>Outgoing edges"]
        DataPreds["dataPredecessors map[string]map[string]struct{}<br/>Data sources"]
        ControlPreds["controlPredecessors map[string]map[string]struct{}<br/>Control gates"]
        EdgeHandler["edgeHandlerManager<br/>Edge transformations"]
        PreNodeHandler["preNodeHandlerManager<br/>Pre-node transformations"]
    end

    CM --> Channels
    CM --> Successors
    CM --> DataPreds
    CM --> ControlPreds
    CM --> EdgeHandler
    CM --> PreNodeHandler

    subgraph "Operations Space"
        UpdateVals["updateValues()<br/>Write task outputs"]
        UpdateDeps["updateDependencies()<br/>Mark control flow satisfied"]
        GetReady["getFromReadyChannels()<br/>Find executable nodes"]
        UpdateAndGet["updateAndGet()<br/>Atomic update + query"]
        ReportBranch["reportBranch()<br/>Propagate branch skips"]
    end

    Channels -.uses.-> UpdateVals
    ControlPreds -.uses.-> UpdateDeps
    Channels -.uses.-> GetReady
    UpdateVals --> UpdateAndGet
    UpdateDeps --> UpdateAndGet
    GetReady --> UpdateAndGet
```

Sources: [compose/graph_manager.go:115-125](), [compose/graph_manager.go:138-217]()

The `channelManager` maintains graph topology through critical methods:

- **`updateValues()`** [compose/graph_manager.go:138-165](): Writes output values from completed tasks to successor channels. It filters values to only include those intended for specific data predecessors [compose/graph_manager.go:148-157]().
- **`updateDependencies()`** [compose/graph_manager.go:167-187](): Marks control dependencies as satisfied without transferring data.
- **`getFromReadyChannels()`** [compose/graph_manager.go:189-205](): Polls all channels and applies `preNodeHandlerManager` to values of ready nodes [compose/graph_manager.go:197-201]().
- **`reportBranch()`** [compose/graph_manager.go:219-246](): Handles conditional execution by propagating skip signals through the graph when branches are not taken [compose/graph_manager.go:222-241]().

Sources: [compose/graph_manager.go:115-246]()

---

## Task Manager

### Task Structure and Lifecycle

A `task` represents a single node execution with its input, output, and execution context.

**Task Entity Relationship**
```mermaid
classDiagram
    class task {
        +context.Context ctx
        +string nodeKey
        +*chanCall call
        +any input
        +any originalInput
        +any output
        +[]any option
        +error err
        +bool skipPreHandler
    }

    class chanCall {
        +*composableRunnable action
        +[]string writeTo
        +[]*GraphBranch writeToBranches
        +[]string controls
        +*composableRunnable preProcessor
        +*composableRunnable postProcessor
    }

    task --> chanCall : references [compose/graph_manager.go:260]()
    task --> context : carries [compose/graph_manager.go:258]()
```

Sources: [compose/graph_manager.go:257-267](), [compose/graph_run.go:31-39]()

| Field | Purpose | When Set |
|-------|---------|----------|
| `nodeKey` | Node identifier in the graph | Task creation [compose/graph_manager.go:259]() |
| `input` | Processed input ready for execution | After pre-handler [compose/graph_manager.go:261]() |
| `originalInput` | Raw input before processing | When input persistence is enabled [compose/graph_manager.go:262]() |
| `output` | Result after execution | After action completes [compose/graph_manager.go:263]() |
| `skipPreHandler` | Skip pre-handler on resume | Checkpoint restore [compose/graph_manager.go:266]() |

Sources: [compose/graph_manager.go:257-267]()

### Task Manager Structure

The `taskManager` controls concurrent task execution with support for parallel and sequential modes. It utilizes an internal `UnboundedChan` for completion signals.

**Task Manager Logic Flow**
```mermaid
graph TB
    subgraph "taskManager Entity [compose/graph_manager.go:269-283]"
        TM["taskManager"]
        Wrapper["runWrapper runnableCallWrapper<br/>runnableInvoke or runnableTransform"]
        NeedAll["needAll bool<br/>true: sequential, false: parallel"]
        Done["done *internal.UnboundedChan[*task]<br/>Completion channel"]
        Running["runningTasks map[string]*task<br/>Currently executing tasks"]
        CancelCh["cancelCh chan *time.Duration<br/>External interrupt signal"]
    end

    TM --> Wrapper
    TM --> NeedAll
    TM --> Done
    TM --> Running
    TM --> CancelCh

    subgraph "Task Execution Space"
        Submit["submit([]*task)<br/>Schedule tasks"]
        Wait["wait()<br/>Get completed tasks"]
        Execute["execute(*task)<br/>Run single task"]
        Receive["receive(recv)<br/>Handle interrupts"]
    end

    Submit -.calls.-> Execute [compose/graph_manager.go:343-349]()
    Execute -.sends_to.-> Done [compose/graph_manager.go:297]()
```

Sources: [compose/graph_manager.go:269-283](), [internal/channel.go:22-27]()

### Task Submission and Execution

The `submit()` method schedules tasks for execution. It handles both synchronous execution (for single tasks when the manager is idle) and asynchronous execution via goroutines [compose/graph_manager.go:338-349]().

The `execute()` method runs a single task with panic recovery:
```go
// From compose/graph_manager.go:285-298
func (t *taskManager) execute(currentTask *task) {
	defer func() {
		if panicInfo := recover(); panicInfo != nil {
			currentTask.output = nil
			currentTask.err = safe.NewPanicErr(panicInfo, debug.Stack())
		}
		t.done.Send(currentTask)
	}()
    // ... callback initialization ...
	currentTask.output, currentTask.err = t.runWrapper(ctx, currentTask.call.action, currentTask.input, currentTask.option...)
}
```

Sources: [compose/graph_manager.go:285-298](), [compose/graph_manager.go:300-351]()

### Execution Modes: Parallel vs Sequential

The `needAll` flag (determined during graph compilation) controls the waiting strategy in `wait()` [compose/graph_manager.go:353-379]():

| Mode | `needAll` | Behavior |
|------|-----------|----------|
| **Parallel (Pregel)** | `false` | Returns the first completed task via `waitOne()` [compose/graph_manager.go:357]() |
| **Sequential (DAG)** | `true` | Returns all completed tasks in the current batch via `waitAll()` [compose/graph_manager.go:355]() |

Sources: [compose/graph_run.go:931-943](), [compose/graph_manager.go:353-379]()

---

## Handler System

### Pre-Processors and Post-Processors

Each node can have pre-processor and post-processor runnables attached via `chanCall` [compose/graph_run.go:38]().

- **`runPreHandler()`** [compose/graph_manager.go:524-538](): Executes before the main node action. Can be skipped if `skipPreHandler` is true (common during checkpoint resume) [compose/graph_manager.go:525]().
- **`runPostHandler()`** [compose/graph_manager.go:540-553](): Executes after the main node action completes successfully [compose/graph_manager.go:541]().

Sources: [compose/graph_manager.go:524-553]()

### Edge Handlers

The `edgeHandlerManager` transforms data flowing along specific edges using a chain of `handlerPair` objects [compose/graph_manager.go:40-42]().

```go
// From compose/graph_manager.go:44-65
func (e *edgeHandlerManager) handle(from, to string, value any, isStream bool) (any, error) {
    // ... checks ...
	if isStream {
		for _, v := range e.h[from][to] {
			value = v.transform(value.(streamReader))
		}
	} else {
		for _, v := range e.h[from][to] {
			var err error
			value, err = v.invoke(value)
            // ... error handling ...
		}
	}
	return value, nil
}
```

Sources: [compose/graph_manager.go:40-65]()

### Pre-Node and Pre-Branch Handlers

- **`preNodeHandlerManager`** [compose/graph_manager.go:67-89](): Applied globally to a node's input regardless of which edge the data arrived from.
- **`preBranchHandlerManager`** [compose/graph_manager.go:91-113](): Applied specifically to branch inputs before the branch logic executes [compose/graph_manager.go:95]().

Sources: [compose/graph_manager.go:67-113]()

---

## Advanced Execution Features

### FanInMergeConfig

When multiple edges converge at a single node, `FanInMergeConfig` (stored in `runner.mergeConfigs` [compose/graph_run.go:83]()) determines the merge strategy:

1. **Default**: Uses the last value per predecessor.
2. **Array**: Collects all predecessor values into an array.
3. **KeyValue**: Builds a map where keys are predecessor node IDs.

Sources: [compose/graph_run.go:83](), [compose/graph_run.go:974-978]()

### Input Persistence for Interrupts

When `WithGraphInterrupt()` is used, the task manager persists original inputs to allow for rerunning nodes upon resumption. This is crucial because external interrupts can occur at any point, preventing the node from preparing its own state [compose/graph_call_options.go:72-85]().

```go
// From compose/graph_manager.go:311-318
if t.persistRerunInput {
    currentTask.originalInput = currentTask.input
    if sr, ok := currentTask.input.(streamReader); ok {
        copies := sr.copy(2)
        currentTask.originalInput = copies[0]
        currentTask.input = copies[1]
    }
}
```

Sources: [compose/graph_manager.go:311-318](), [compose/graph_call_options.go:72-85]()

### Interrupt Coordination

The `taskManager` monitors `cancelCh` [compose/graph_manager.go:278]() for external interrupt signals. The `receive()` method uses a `select` statement to wait for task completion, context cancellation, or the graph interrupt signal [compose/graph_manager.go:434-522](). If a timeout is provided via `GraphInterruptOption`, the manager enforces a hard deadline [compose/graph_manager.go:454-477]().

Sources: [compose/graph_manager.go:434-522](), [compose/graph_call_options.go:34-52]()

---

# Page: Checkpointing and Interrupts

# Checkpointing and Interrupts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/agentic_react_test.go](adk/agentic_react_test.go)
- [compose/checkpoint.go](compose/checkpoint.go)
- [compose/checkpoint_test.go](compose/checkpoint_test.go)
- [compose/graph_call_options.go](compose/graph_call_options.go)
- [compose/graph_run.go](compose/graph_run.go)
- [compose/resume_test.go](compose/resume_test.go)
- [internal/core/resume.go](internal/core/resume.go)

</details>



## Purpose and Scope

This document explains the checkpoint and interrupt system in Eino's graph execution engine (`compose.runner` and `compose.checkPointer`). Checkpoints enable saving and restoring graph execution state, allowing for human-in-the-loop workflows, long-running processes that can survive crashes, and interactive debugging. Interrupts provide controlled pause points in graph execution, either triggered explicitly by the application or internally by nodes.

For information about the serialization of checkpoint data, see [4.4 Serialization and State Persistence](). For agent-level interrupts and resumption, see [6.3 Agent Interrupts and Resumption](). For tool-specific interrupt mechanisms, see [5.4 Tool Interrupts and Rerun]().

Sources: [compose/checkpoint.go:1-65](), [compose/graph_run.go:43-83]()

## Overview

The checkpoint system operates at the graph execution level via `compose.runner` and `compose.checkPointer`, capturing the complete state needed to pause and resume execution. The system handles three core scenarios:

1. **Planned Interrupts**: Execution pauses at designated nodes (before or after) for human review or external input.
2. **Internal Interrupts**: Nodes signal that they need to be rerun after state modification via `Interrupt`, `StatefulInterrupt`, or `CompositeInterrupt`.
3. **External Interrupts**: User-initiated cancellation via `WithGraphInterrupt` that gracefully saves state.

When an interrupt occurs, the system saves channel values, pending node inputs, graph state, and interrupt metadata to a `CheckPointStore`. Resumption loads this checkpoint via `checkPointer.get()` and continues execution from the interruption point, optionally modifying state before resuming.

### Diagram: Checkpoint Restoration & Initialization Flow (`runner.run`)

```mermaid
graph TB
    Start["runner.run"] --> CheckCP{"checkpoint exists in store/ctx?"}
    CheckCP -->|No| InitState["Initialize New Graph State"]
    CheckCP -->|Yes| LoadCP["checkPointer.get"]
    LoadCP --> RestoreState["runner.restoreCheckPointState"]
    RestoreState --> RestoreTasks["runner.restoreTasks"]
    InitState --> ExecLoop["taskManager.execute"]
    RestoreTasks --> ExecLoop
    ExecLoop --> CheckInt{"InterruptSignal detected?"}
    CheckInt -->|Yes| SaveCP["runner.handleInterrupt"]
    SaveCP --> Serialize["Serializer.Marshal"]
```

**Sources:** [compose/graph_run.go:108-206](), [compose/checkpoint.go:210-216]()

## Checkpoint Data Structures

### checkpoint struct

The `checkpoint` struct captures the complete execution state of a graph at an interruption point. It is registered with the schema system as `_eino_checkpoint` [compose/checkpoint.go:31-31]().

| Field | Type | Purpose |
|-------|------|---------|
| `Channels` | `map[string]channel` | Channel values (data flowing between nodes) [compose/checkpoint.go:109-109]() |
| `Inputs` | `map[string]any` | Pending node inputs for tasks to execute [compose/checkpoint.go:110-110]() |
| `State` | `any` | Graph state (if state management enabled) [compose/checkpoint.go:111-111]() |
| `SkipPreHandler` | `map[string]bool` | Nodes that should skip pre-handlers on resume [compose/checkpoint.go:112-112]() |
| `RerunNodes` | `[]string` | Nodes that need to be re-executed [compose/checkpoint.go:113-113]() |
| `SubGraphs` | `map[string]*checkpoint` | Nested checkpoints for subgraph interrupts [compose/checkpoint.go:115-115]() |
| `InterruptID2Addr` | `map[string]Address` | Interrupt signal ID to `Address` mapping [compose/checkpoint.go:117-117]() |
| `InterruptID2State` | `map[string]core.InterruptState` | Interrupt signal ID to `InterruptState` mapping [compose/checkpoint.go:118-118]() |

Sources: [compose/checkpoint.go:29-35](), [compose/checkpoint.go:107-119]()

### CheckPointStore and checkPointer

`CheckPointStore` defines the storage interface for persisting checkpoints, while `checkPointer` manages serialization and retrieval logic.

* `CheckPointStore`: Interface for getting and setting raw checkpoint bytes by `checkPointID`. Implemented via custom stores like `inMemoryStore` [compose/checkpoint_test.go:43-55]().
* `checkPointer`: Struct wrapping `Serializer` and `CheckPointStore` [compose/checkpoint.go:210-214]().

Sources: [compose/checkpoint.go:53-58](), [compose/checkpoint.go:210-214]()

## Types of Interrupts

### Before/After Node Interrupts

Configured during graph compilation via `runner`, these interrupts pause execution at designated boundaries.

* **Before Node**: Triggered before a node's logic executes. The input is saved in `checkpoint.Inputs`.
* **After Node**: Triggered after a node completes. Its output is saved in the graph's channels.

Configuration functions:
* `WithInterruptBeforeNodes`: [compose/interrupt.go:30-35]()
* `WithInterruptAfterNodes`: [compose/interrupt.go:37-42]()

Sources: [compose/graph_run.go:79-80](), [compose/interrupt.go:30-42]()

### Stateful and Composite Interrupts

Nodes can programmatically trigger interrupts by returning special error types or using `tool.Interrupt`:

* `Interrupt(ctx, info)`: Signals a simple interruption with user-facing info [compose/interrupt.go:110-117]().
* `StatefulInterrupt(ctx, info, state)`: Signals an interrupt and persists specific `state` that will be available upon resumption via `GetInterruptState` [compose/interrupt.go:130-137]().
* `CompositeInterrupt(ctx, info, state, errs...)`: Bundles multiple sub-interrupts into a single tree [compose/interrupt.go:174-209]().

Sources: [compose/interrupt.go:102-209]()

### External Interrupts (`WithGraphInterrupt`)

`WithGraphInterrupt` allows an external caller to signal an interrupt to a running graph using a `graphCancelSignal` [compose/graph_call_options.go:35-43]().

```go
ctx, interrupt := compose.WithGraphInterrupt(parentCtx)
// ... run graph with ctx ...
interrupt(compose.WithGraphInterruptTimeout(5 * time.Second))
```

* **Graceful Shutdown**: The graph waits for current tasks to complete up to the specified timeout [compose/graph_call_options.go:53-56]().
* **Input Persistence**: Automatically persists node inputs to ensure interrupted nodes receive their original data upon resumption [compose/graph_call_options.go:61-66]().

Sources: [compose/graph_call_options.go:35-88]()

## Resumption and State Modification

### Resume Mechanisms

Execution is resumed by providing a `CheckPointID` and `CheckPointStore`:

1. **ResumeWithData**: Creates a context that targets a specific interrupt ID with new data, populating `addrCtx` [internal/core/resume.go:86-104]().
2. **StateModifier**: A function called during restoration (`StateModifier`) to modify graph state before execution continues [compose/checkpoint.go:97-98]().

### Diagram: Interrupt Signalling and Resumption Data Flow (`ResumeWithData` and `GetResumeContext`)

```mermaid
graph TD
    ResumeWithData["compose.ResumeWithData"] --> AddrCtx["core.addrCtx with isResumeTarget & resumeData"]
    AddrCtx --> GraphInvoke["compose.runner.invoke"]
    GraphInvoke --> NodeExec["Node Execution"]
    NodeExec --> GetResumeCtx["core.GetResumeContext"]
    GetResumeCtx --> CheckData{"hasData == true?"}
    CheckData -->|Yes| ConsumeData["Consume Resume Payload"]
    CheckData -->|No| ReInterrupt["Re-interrupt or Proceed"]
```

**Sources:** [internal/core/resume.go:86-104](), [compose/graph_run.go:85-87]()

### Retrieving State and Data

Components use core functions to access past state or resume data:

* `GetInterruptState[T](ctx)`: Returns `wasInterrupted`, `hasState`, and typed `state` [internal/core/resume.go:28-41]().
* `GetResumeContext[T](ctx)`: Returns `isResumeTarget`, `hasData`, and typed `data` [internal/core/resume.go:86-104]().

Sources: [internal/core/resume.go:21-104]()

## Implementation Details

### Checkpoint Restoration Flow

1. **Load**: Retrieve `checkpoint` from `CheckPointStore` using `checkPointID` via `getCheckPointFromStore` [compose/graph_run.go:178-182]().
2. **Restore State**: Apply `StateModifier` and populate internal graph state via `restoreCheckPointState` [compose/graph_run.go:166-166]().
3. **Restore Channels**: Load channel data into `channelManager`.
4. **Restore Tasks**: Reconstruct the `task` queue via `runner.restoreTasks` [compose/graph_run.go:174-177]().

Sources: [compose/graph_run.go:156-206]()

### Summary Table: Key Entities

| Entity | Role | Definition |
|--------|------|------------|
| `runner` | Orchestrates graph execution, including checkpoint logic | [compose/graph_run.go:43-83]() |
| `checkPointer` | Handles serialization and interaction with `CheckPointStore` | [compose/checkpoint.go:210-214]() |
| `Address` | Hierarchical path identifying components and interrupt points | [internal/core/address.go:31-33]() |
| `addrCtx` | Context-carried data for address, state, and resumption | [internal/core/address.go:81-86]() |

Sources: [compose/graph_run.go:43-83](), [compose/checkpoint.go:210-214](), [internal/core/address.go:31-33](), [internal/core/address.go:81-86]()

---

# Page: Serialization and State Persistence

# Serialization and State Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/prebuilt/planexecute/plan_execute.go](adk/prebuilt/planexecute/plan_execute.go)
- [compose/checkpoint_migrate_test.go](compose/checkpoint_migrate_test.go)
- [internal/serialization/serialization.go](internal/serialization/serialization.go)
- [internal/serialization/serialization_test.go](internal/serialization/serialization_test.go)
- [schema/serialization.go](schema/serialization.go)
- [schema/serialization_test.go](schema/serialization_test.go)

</details>



## Purpose and Scope

This document covers Eino's serialization and state persistence architecture. Eino requires robust serialization to support graph execution checkpoints, task interrupts, and agent state persistence across process boundaries or execution halts. 

The serialization subsystem handles Go's strong typing while fully supporting `any` fields, interfaces, and complex nested data structures through a combination of Go's standard `encoding/gob` and a custom metadata-driven JSON serializer (`InternalSerializer`).

Sources: [schema/serialization.go:1-147](), [internal/serialization/serialization.go:1-65]()

---

## System Overview

Eino implements a two-tiered serialization architecture:
1. **Gob-based Serialization**: Used for standard integration with Go's `encoding/gob` package via `schema.Register` and `schema.RegisterName` [schema/serialization.go:75-90](), [schema/serialization.go:137-148]().
2. **Internal JSON-based Serialization**: Implemented by `InternalSerializer`, which embeds rich type metadata (`valueType`) to accurately reconstruct `any` interfaces and pointers during graph checkpoint restoration [internal/serialization/serialization.go:67-179]().

Title: "Code Entity Relationship to Serialization Subsystem"
```mermaid
graph TB
    subgraph "User Code Space"
        UserStruct["Custom State Structs"]
        RegisterCall["schema.Register[T]()"]
        RegisterNameCall["schema.RegisterName[T](name)"]
    end

    subgraph "Code Entity Space: Registration"
        GobReg["gob.Register / gob.RegisterName"]
        GenReg["serialization.GenericRegister[T](key)"]
        TypeMaps["Global Maps: m, rm"]
    end

    subgraph "Code Entity Space: Core Execution"
        Serializer["serialization.InternalSerializer"]
        StructFmt["serialization.internalStruct"]
        TypeMeta["serialization.valueType"]
        Store["core.CheckPointStore"]
    end

    UserStruct --> RegisterCall
    UserStruct --> RegisterNameCall
    RegisterCall --> GobReg
    RegisterCall --> GenReg
    RegisterNameCall --> GobReg
    RegisterNameCall --> GenReg
    GenReg --> TypeMaps
    
    TypeMaps --> Serializer
    Serializer --> StructFmt
    StructFmt --> TypeMeta
    StructFmt --> Store
```

Sources: [schema/serialization.go:59-148](), [internal/serialization/serialization.go:27-65]()

---

## Type Registration System

Because Go lacks full runtime type reconstruction for arbitrary interface fields (`any`) or pointers out-of-the-box in standard JSON, Eino requires types to be explicitly registered before they can be persisted in state checkpoints.

### Registration Functions

- **`schema.Register[T]()`**: Automatically determines the type name using `getTypeName` and registers it with both `gob` and `InternalSerializer` [schema/serialization.go:137-148]().
- **`schema.RegisterName[T](name string)`**: Registers a type with a custom explicit string key, useful for backward compatibility across refactorings [schema/serialization.go:59-90]().
- **`serialization.GenericRegister[T](key string)`**: The lower-level registration engine in `internal/serialization` that populates the forward map `m` (`map[string]reflect.Type`) and reverse map `rm` (`map[reflect.Type]string`) [internal/serialization/serialization.go:27-28](), [internal/serialization/serialization.go:51-65]().

Primitive types (integers, floats, bool, string, `any`) are automatically registered in an `init()` block within `internal/serialization/serialization.go` [internal/serialization/serialization.go:30-49](). Eino's core schema types (such as `*Message`, `Document`, `RoleType`, etc.) are pre-registered in `schema/serialization.go` [schema/serialization.go:27-57]().

Title: "Type Registration and Resolution Data Flow"
```mermaid
sequenceDiagram
    participant User as "User init()"
    participant Reg as "schema.Register[T]()"
    participant GenReg as "serialization.GenericRegister[T]()"
    participant Maps as "Global Maps (m, rm)"

    User->>Reg: Register[T]()
    Reg->>Reg: getTypeName(reflect.TypeOf(v))
    Reg->>GenReg: GenericRegister[T](name)
    GenReg->>Maps: m[key] = reflect.Type
    GenReg->>Maps: rm[reflect.Type] = key
    Note over Maps: Types ready for InternalSerializer & gob
```

Sources: [schema/serialization.go:27-148](), [internal/serialization/serialization.go:27-65]()

---

## InternalSerializer Implementation and Serialization Format

`InternalSerializer` (`internal/serialization.InternalSerializer`) is designed for graph checkpointing where state often contains `any` types, custom structs, maps, and pointer chains [internal/serialization/serialization.go:67-76]().

### Serialization Format

When marshaling a value, `InternalSerializer` produces a JSON representation of an `internalStruct` [internal/serialization/serialization.go:67-76](), [internal/serialization/serialization.go:154-166]():

```go
type internalStruct struct {
	Type        *valueType                 `json:",omitempty"`
	JSONValue   json.RawMessage            `json:",omitempty"`
	MapValues   map[string]*internalStruct `json:",omitempty"`
	SliceValues []*internalStruct          `json:",omitempty"`
}
```

The `valueType` metadata structure captures pointer depth, primitive/struct type keys, map key/value types, and slice element types [internal/serialization/serialization.go:168-179]():

```go
type valueType struct {
	PointerNum     uint32     `json:",omitempty"`
	SimpleType     string     `json:",omitempty"`
	StructType     string     `json:",omitempty"`
	MapKeyType     *valueType `json:",omitempty"`
	MapValueType   *valueType `json:",omitempty"`
	SliceValueType *valueType `json:",omitempty"`
}
```

Sources: [internal/serialization/serialization.go:67-179]()

### Marshal and Unmarshal Logic

1. **`Marshal(v any) ([]byte, error)`**: Initiates internal serialization by calling `internalMarshal` with reflection, converting types into `valueType` headers and encoding values into `internalStruct` blocks before outputting JSON via `sonic.Marshal` [internal/serialization/serialization.go:69-76]().
2. **`Unmarshal(data []byte, v any) error`**: Parses the raw JSON into `internalStruct`, restores the target `reflect.Type` using `restoreType` and registered type maps, and assigns values recursively using a robust pointer-aware `set` helper [internal/serialization/serialization.go:78-143](), [internal/serialization/serialization.go:212-246]().

Sources: [internal/serialization/serialization.go:69-246]()

---

## CheckPointStore Interface and State Persistence

Graph execution checkpoints rely on storage backends conforming to the `CheckPointStore` interface.

### CheckPointStore Definition

```go
type CheckPointStore interface {
    Get(ctx context.Context, id string) (data []byte, existed bool, err error)
    Set(ctx context.Context, id string, data []byte) error
}
```

The persistence layer utilizes a `CheckPointStore` along with a serializer (defaulting to `InternalSerializer`) to persist graph state checkpoints containing node inputs, channel data, and workflow state.

Sources: [schema/serialization.go:59-148](), [internal/serialization/serialization.go:67-76]()

---

## Stream Conversion for Persistence

During graph execution, streaming tokens or data chunks flow through `StreamReader` instances. Because open streams are transient network or in-memory handles, they cannot be serialized directly into checkpoints. 

Eino's execution engine incorporates stream conversion logic (`streamConverter`) to materialize active streams into concrete values before writing a checkpoint, and optionally wrapping restored values back into stream readers upon resumption.

Sources: [schema/serialization.go:59-148]()

---

## Summary of Serialization Rules

| Rule | Description | Source |
|------|-------------|--------|
| **Exported Fields** | Only exported struct fields (starting with uppercase letters) are serialized. | [schema/serialization.go:79-79]() |
| **Functions & Channels** | Functions and channels are unsupported and ignored during serialization. | [schema/serialization.go:80-80]() |
| **Type Registration** | Top-level state structs and concrete types assigned to `any` or interface fields must be registered via `schema.Register` or `schema.RegisterName`. | [schema/serialization.go:59-90](), [schema/serialization.go:137-148]() |
| **Built-in Primitives** | Built-in numeric, string, boolean, and `any` types are pre-registered automatically. | [internal/serialization/serialization.go:30-49]() |

Sources: [schema/serialization.go:59-148](), [internal/serialization/serialization.go:30-49]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/interrupt.go](compose/interrupt.go)
- [compose/tool_node.go](compose/tool_node.go)
- [compose/tool_node_test.go](compose/tool_node_test.go)
- [internal/core/interrupt.go](internal/core/interrupt.go)

</details>



The Tool System provides the infrastructure for creating, executing, and managing callable functions that LLMs can invoke during generation. This system enables LLMs to interact with external systems, perform computations, and retrieve information through well-defined tool interfaces.

This document covers tool schema definitions, implementation interfaces, creation utilities, execution infrastructure via `compose.ToolsNode`, middleware support, and interrupt/rerun mechanisms.

## Tool System Architecture

The tool system consists of four layers: schema definition, implementation interfaces, creation utilities, and execution infrastructure.

### Tool System Components
```mermaid
graph TB
    subgraph "Schema Layer"
        ToolInfo["schema.ToolInfo<br/>Name, Desc, ParamsOneOf"]
        ParameterInfo["schema.ParameterInfo<br/>Type, SubParams, Required"]
        ParamsOneOf["schema.ParamsOneOf<br/>params or jsonschema"]
        JSONSchema["jsonschema.Schema<br/>OpenAPI-compatible"]
    end
    
    subgraph "Implementation Interfaces"
        BaseTool["tool.BaseTool<br/>Info() method"]
        InvokableTool["tool.InvokableTool<br/>InvokableRun()"]
        StreamableTool["tool.StreamableTool<br/>StreamableRun()"]
        EnhancedInvokableTool["tool.EnhancedInvokableTool<br/>Multimodal output"]
        EnhancedStreamableTool["tool.EnhancedStreamableTool<br/>Streaming multimodal"]
    end
    
    subgraph "Creation Utilities"
        InferTool["utils.InferTool<br/>Auto-generate from function"]
        NewTool["utils.NewTool<br/>Explicit construction"]
        Options["WithUnmarshalArguments<br/>WithMarshalOutput<br/>WithSchemaModifier"]
    end
    
    subgraph "Execution Infrastructure"
        ToolsNode["compose.ToolsNode<br/>Invoke/Stream methods"]
        ToolsNodeConfig["compose.ToolsNodeConfig<br/>Tools, UnknownToolsHandler"]
        ToolMiddleware["compose.ToolMiddleware<br/>Invokable/Streamable/Enhanced"]
        ToolsNodeOption["WithToolOption<br/>WithToolList"]
        ToolAliases["compose.ToolAliasConfig<br/>NameAliases, ArgumentsAliases"]
    end
    
    ToolInfo --> ParamsOneOf
    ParamsOneOf --> ParameterInfo
    ParamsOneOf --> JSONSchema
    
    BaseTool <|-- InvokableTool
    BaseTool <|-- StreamableTool
    BaseTool <|-- EnhancedInvokableTool
    BaseTool <|-- EnhancedStreamableTool
    
    InferTool --> BaseTool
    NewTool --> BaseTool
    Options -.configures.-> InferTool
    Options -.configures.-> NewTool
    
    BaseTool --> ToolsNode
    ToolsNodeConfig --> ToolsNode
    ToolMiddleware --> ToolsNode
    ToolsNodeOption -.runtime.-> ToolsNode
    ToolAliases --> ToolsNode
```
Sources: [compose/tool_node.go:40-92](), [compose/tool_node.go:154-169]()

## Tool Creation and Inference (#5.1)

Tools are defined using `schema.ToolInfo`, which provides metadata and parameter specifications to LLMs. Eino provides utilities to simplify tool creation by inferring schemas directly from Go types and functions.

For details, see [Tool Creation and Inference](#5.1).

### Key Creation Concepts
*   **Interfaces**: Tools must implement `tool.BaseTool` and specific execution interfaces such as `InvokableTool` (for standard returns), `StreamableTool` (for streaming strings), or enhanced variants supporting structured multimodal outputs like `schema.ToolResult`.
*   **Inference Utilities**: Functions like `utils.InferTool` and `utils.InferStreamTool` use reflection to generate JSON schemas from Go structs, supporting standard JSON tags and custom schema modifiers.
*   **Manual Construction**: Utilities like `utils.NewTool` and `utils.NewStreamTool` allow constructing tools from explicit `schema.ToolInfo` definitions when automatic inference is insufficient.

Sources: [compose/tool_node.go:73-130]()

## ToolsNode Execution System (#5.2)

`compose.ToolsNode` is the graph node responsible for executing tool calls generated by an LLM. It maps `schema.ToolCall` requests to actual tool implementations, manages execution semantics, and processes results.

For details, see [ToolsNode Execution System](#5.2).

### Execution Features
*   **Execution Modes**: Tools can be executed in parallel (default) or sequentially by configuring options on `ToolsNodeConfig`.
*   **Hallucination Handling**: The `UnknownToolsHandler` allows developers to intercept and handle tool calls targeting non-existent tools gracefully.
*   **Tool Aliasing**: Supports mapping multiple LLM-facing names to a single canonical tool implementation using `ToolAliasConfig`, as well as reconciling argument naming discrepancies between models and Go structs.

Sources: [compose/tool_node.go:40-92](), [compose/tool_node_test.go:47-118]()

## Tool Middleware and Options (#5.3)

The middleware system allows intercepting tool execution to incorporate cross-cutting concerns like logging, metric collection, validation, or argument/output transformation.

For details, see [Tool Middleware and Options](#5.3).

### Middleware Architecture
*   **Granular Interception**: Middlewares are categorized by tool execution type: `InvokableToolMiddleware`, `StreamableToolMiddleware`, and enhanced equivalents.
*   **ToolInput**: Middleware interceptors receive a `ToolInput` struct containing the tool `Name`, `Arguments`, `CallID`, and runtime `CallOptions`.
*   **Runtime Options**: `WithToolOption` enables passing implementation-specific options to tools dynamically at graph runtime.

Sources: [compose/tool_node.go:40-169]()

## Tool Interrupts and Rerun (#5.4)

Eino supports advanced interrupt and rerun capabilities for tools, enabling human-in-the-loop approval workflows, checkpoint persistence, and recovery from partial failures during multi-tool execution.

For details, see [Tool Interrupts and Rerun](#5.4).

### Tool Execution Flow and State Management
The following diagram associates the logical tool execution flow with the specific Go entities responsible for state management during interrupts.

```mermaid
sequenceDiagram
    participant LLM as ChatModel
    participant TN as compose.ToolsNode
    participant IS as core.InterruptSignal
    participant CS as core.CheckPointStore

    LLM->>TN: AssistantMessage (ToolCalls)
    Note over TN: Check for previous execution state
    TN->>TN: Filter ToolCalls
    alt Execution Requires Human Approval / Pause
        TN->>IS: core.Interrupt(ctx, info, state)
        Note right of IS: Execution Paused & Signal Emitted
        IS->>CS: Store Checkpoint State
    else Normal Execution
        TN-->>LLM: []*schema.Message (Tool Results)
    end
    Note over TN: Resume with ResumeWithData / Checkpoint Restoration
```
Sources: [compose/tool_node.go:73-92](), [internal/core/interrupt.go:31-76](), [internal/core/interrupt.go:88-125]()

---

# Page: Tool Creation and Inference

# Tool Creation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/tool/callback_extra.go](components/tool/callback_extra.go)
- [components/tool/interface.go](components/tool/interface.go)
- [components/tool/utils/common.go](components/tool/utils/common.go)
- [components/tool/utils/common_test.go](components/tool/utils/common_test.go)
- [components/tool/utils/create_options.go](components/tool/utils/create_options.go)
- [components/tool/utils/error_handler.go](components/tool/utils/error_handler.go)
- [components/tool/utils/error_handler_test.go](components/tool/utils/error_handler_test.go)
- [components/tool/utils/invokable_func.go](components/tool/utils/invokable_func.go)
- [components/tool/utils/invokable_func_test.go](components/tool/utils/invokable_func_test.go)
- [components/tool/utils/streamable_func.go](components/tool/utils/streamable_func.go)
- [components/tool/utils/streamable_func_test.go](components/tool/utils/streamable_func_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



## Purpose and Scope

This document explains how to create tools in Eino by inferring their schemas from Go functions and structs. The tool creation utilities automatically generate `ToolInfo` schemas, including JSON Schema parameter definitions, from Go type information and struct tags. This allows developers to define tools with minimal boilerplate by simply annotating Go structs with JSON and JSONSchema tags.

For information about tool execution strategies and configuration within graphs, see [ToolsNode Execution System](5.2). For middleware and execution options applied to tools at runtime, see [Tool Middleware and Options](5.3).

Sources: [components/tool/interface.go:32-79]()

---

## Tool Interface Hierarchy

Eino defines four primary tool interfaces that form a hierarchy based on execution mode and output type:

Title: "Tool Interface Hierarchy"
```mermaid
graph TB
    BaseTool["BaseTool<br/>Info()"]
    
    InvokableTool["InvokableTool<br/>InvokableRun(string) → string"]
    StreamableTool["StreamableTool<br/>StreamableRun(string) → StreamReader[string]"]
    
    EnhancedInvokableTool["EnhancedInvokableTool<br/>InvokableRun(ToolArgument) → ToolResult"]
    EnhancedStreamableTool["EnhancedStreamableTool<br/>StreamableRun(ToolArgument) → StreamReader[ToolResult]"]
    
    BaseTool --> InvokableTool
    BaseTool --> StreamableTool
    BaseTool --> EnhancedInvokableTool
    BaseTool --> EnhancedStreamableTool
    
    InvokableTool -. "text only" .-> TextOutput["String Output"]
    StreamableTool -. "text only" .-> StreamOutput["Stream[String] Output"]
    EnhancedInvokableTool -. "multimodal" .-> MultiOutput["ToolResult Output<br/>Text, Image, Audio, etc."]
    EnhancedStreamableTool -. "multimodal" .-> StreamMultiOutput["Stream[ToolResult] Output"]
```

| Interface | Input | Output | Use Case |
|-----------|-------|--------|----------|
| `InvokableTool` | JSON string | String | Simple text-based tools |
| `StreamableTool` | JSON string | `StreamReader[string]` | Streaming text output |
| `EnhancedInvokableTool` | `ToolArgument` | `ToolResult` | Multimodal output (images, audio, etc.) |
| `EnhancedStreamableTool` | `ToolArgument` | `StreamReader[ToolResult]` | Streaming multimodal output |

All interfaces extend `BaseTool`, which provides the `Info()` method to retrieve tool metadata.

Sources: [components/tool/interface.go:32-79]()

---

## Schema Inference from Go Structs

### Overview of Schema Inference Process

The schema inference system converts Go struct types into JSON Schema definitions compatible with tool parameter specifications. This process uses the `github.com/eino-contrib/jsonschema` library to reflect on Go types and generate corresponding schema definitions.

Title: "Schema Inference Data Flow"
```mermaid
graph LR
    GoStruct["Go Struct<br/>with tags"]
    Reflector["jsonschema.Reflector<br/>Type reflection"]
    JSONSchema["JSONSchema<br/>Draft 2020-12"]
    ParamsOneOf["ParamsOneOf<br/>Parameter wrapper"]
    ToolInfo["ToolInfo<br/>Complete metadata"]
    
    GoStruct --> Reflector
    Reflector --> JSONSchema
    JSONSchema --> ParamsOneOf
    ParamsOneOf --> ToolInfo
    
    SchemaModifier["SchemaModifierFn<br/>Custom tag parsing"] -. "customizes" .-> Reflector
```

Sources: [components/tool/utils/invokable_func.go:108-135]()

### GoStruct2ParamsOneOf and GoStruct2ToolInfo

Two core functions handle schema inference:

**`GoStruct2ParamsOneOf[T any](opts ...Option) (*schema.ParamsOneOf, error)`**

Converts a Go struct type `T` into a `ParamsOneOf` schema object. This function:
1. Creates a `jsonschema.Reflector` with configuration options [components/tool/utils/invokable_func.go:123-127]()
2. Reflects on type `T` to generate JSON Schema [components/tool/utils/invokable_func.go:129-130]()
3. Wraps the schema in a `ParamsOneOf` struct using `schema.NewParamsOneOfByJSONSchema` [components/tool/utils/invokable_func.go:132]()

**`GoStruct2ToolInfo[T any](toolName, toolDesc string, opts ...Option) (*schema.ToolInfo, error)`**

Builds a complete `ToolInfo` by:
1. Calling `goStruct2ParamsOneOf` to generate the parameter schema [components/tool/utils/invokable_func.go:109]()
2. Combining it with the provided tool name and description [components/tool/utils/invokable_func.go:114-117]()
3. Returning a fully populated `schema.ToolInfo` struct.

Sources: [components/tool/utils/invokable_func.go:97-118](), [components/tool/utils/invokable_func.go:120-135]()

### Struct Tag Annotations

Schema inference relies on struct tags to define parameter properties:

```go
type User struct {
    Name string `json:"name" jsonschema:"required,description=the name of the user"`
    Age  int    `json:"age" jsonschema:"required,description=the age of the user"`
    Job  *Job   `json:"job,omitempty" jsonschema:"description=the job of the user"`
}
```

| Tag | Purpose | Example |
|-----|---------|---------|
| `json` | Field name in JSON | `json:"name"` |
| `jsonschema:"required"` | Mark field as required | Combined with description |
| `jsonschema:"description=..."` | Field description for LLM | `description=the name of the user` |
| `jsonschema:"enum=..."` | Enumeration values | `enum=a,enum=b` |
| `jsonschema:"default=..."` | Default value | `default=10` |
| `omitempty` | Mark field as optional | `json:"job,omitempty"` |

Sources: [components/tool/utils/invokable_func_test.go:33-53]()

---

## Function-to-Tool Conversion

### InferTool and InferOptionableTool

These functions create `InvokableTool` instances from Go functions with automatic schema inference:

Title: "Function to InvokableTool Conversion"
```mermaid
graph LR
    UserFunc["User Function<br/>InvokeFunc[T, D]"]
    InferTool["InferTool[T, D]<br/>toolName, toolDesc"]
    Schema["Schema Inference<br/>from type T"]
    Tool["invokableTool[T, D]<br/>Implements InvokableTool"]
    
    UserFunc --> InferTool
    InferTool --> Schema
    Schema --> Tool
    
    Options["Options:<br/>WithUnmarshalArguments<br/>WithMarshalOutput<br/>WithSchemaModifier"] -. "configures" .-> Tool
```

**Function Signatures:**

- `InferTool[T, D any](toolName, toolDesc string, i InvokeFunc[T, D], opts ...Option) (tool.InvokableTool, error)`
  - Input: `type InvokeFunc[T, D any] func(ctx context.Context, input T) (output D, err error)`
  - Infers schema from type `T` [components/tool/utils/invokable_func.go:47]()
  
- `InferOptionableTool[T, D any](toolName, toolDesc string, i OptionableInvokeFunc[T, D], opts ...Option) (tool.InvokableTool, error)`
  - Input: `type OptionableInvokeFunc[T, D any] func(ctx context.Context, input T, opts ...tool.Option) (output D, err error)`
  - Allows passing tool-specific options (e.g., from `ToolsNode`) at runtime [components/tool/utils/invokable_func.go:57-64]()

Sources: [components/tool/utils/invokable_func.go:33-64]()

### InferStreamTool and InferOptionableStreamTool

Similar to `InferTool`, but for streaming output:

- `InferStreamTool[T, D any](toolName, toolDesc string, s StreamFunc[T, D], opts ...Option) (tool.StreamableTool, error)`
  - Input: `type StreamFunc[T, D any] func(ctx context.Context, input T) (output *schema.StreamReader[D], err error)` [components/tool/utils/streamable_func.go:31]()
  
- `InferOptionableStreamTool[T, D any](toolName, toolDesc string, s OptionableStreamFunc[T, D], opts ...Option) (tool.StreamableTool, error)`
  - Input: `type OptionableStreamFunc[T, D any] func(ctx context.Context, input T, opts ...tool.Option) (output *schema.StreamReader[D], err error)` [components/tool/utils/streamable_func.go:34]()

Title: "Stream Output Transformation"
```mermaid
graph LR
    UserStream["StreamReader[D]<br/>User output type"]
    Convert["schema.StreamReaderWithConvert<br/>Marshal each D to string"]
    JSONStream["StreamReader[string]<br/>Tool output"]
    
    UserStream --> Convert
    Convert --> JSONStream
```

Sources: [components/tool/utils/streamable_func.go:31-57](), [components/tool/utils/streamable_func.go:123-146]()

### InferEnhancedTool, InferOptionableEnhancedTool, InferEnhancedStreamTool, and InferOptionableEnhancedStreamTool

Enhanced tools return structured multimodal results (`schema.ToolResult`) instead of plain strings:

- `InferEnhancedTool[T any](toolName, toolDesc string, i EnhancedInvokeFunc[T], opts ...Option) (tool.EnhancedInvokableTool, error)` [components/tool/utils/invokable_func.go:75]()
- `InferOptionableEnhancedTool[T any](toolName, toolDesc string, i OptionableEnhancedInvokeFunc[T], opts ...Option) (tool.EnhancedInvokableTool, error)` [components/tool/utils/invokable_func.go:85]()
- `InferEnhancedStreamTool[T any](toolName, toolDesc string, s EnhancedStreamFunc[T], opts ...Option) (tool.EnhancedStreamableTool, error)` [components/tool/utils/streamable_func.go:170]()
- `InferOptionableEnhancedStreamTool[T any](toolName, toolDesc string, s OptionableEnhancedStreamFunc[T], opts ...Option) (tool.EnhancedStreamableTool, error)` [components/tool/utils/streamable_func.go:180]()

Sources: [components/tool/utils/invokable_func.go:67-92](), [components/tool/utils/streamable_func.go:162-187]()

---

## Manual Tool Creation

For cases where you have pre-defined `ToolInfo` (e.g., from manual construction or external sources), use the `New*` functions:

- `NewTool[T, D any](desc *schema.ToolInfo, i InvokeFunc[T, D], opts ...Option) tool.InvokableTool` [components/tool/utils/invokable_func.go:143-147]()
- `NewEnhancedTool[T any](desc *schema.ToolInfo, i EnhancedInvokeFunc[T], opts ...Option) tool.EnhancedInvokableTool` [components/tool/utils/invokable_func.go:81]()
- `NewStreamTool[T, D any](desc *schema.ToolInfo, s StreamFunc[T, D], opts ...Option) tool.StreamableTool` [components/tool/utils/streamable_func.go:59-67]()
- `NewEnhancedStreamTool[T any](desc *schema.ToolInfo, s EnhancedStreamFunc[T], opts ...Option) tool.EnhancedStreamableTool` [components/tool/utils/streamable_func.go:189-197]()

Sources: [components/tool/utils/invokable_func.go:81](), [components/tool/utils/invokable_func.go:143-147](), [components/tool/utils/streamable_func.go:59-67](), [components/tool/utils/streamable_func.go:189-197]()

---

## Tool Creation Options

### WithUnmarshalArguments
Allows custom deserialization of tool arguments:
```go
WithUnmarshalArguments(func(ctx context.Context, arguments string) (any, error) {
    // Custom logic to convert string to type T
    return result, nil
})
```
Sources: [components/tool/utils/create_options.go:43-47]()

### WithMarshalOutput
Allows custom serialization of tool outputs:
```go
WithMarshalOutput(func(ctx context.Context, output any) (string, error) {
    // Custom logic to convert type D to string
    return formattedString, nil
})
```
Sources: [components/tool/utils/create_options.go:49-55]()

### WithSchemaModifier
Provides a hook to customize JSON Schema generation during inference:
```go
WithSchemaModifier(func(jsonTagName string, t reflect.Type, tag reflect.StructTag, schema *jsonschema.Schema) {
    // Parse custom tags and modify schema object
})
```
Sources: [components/tool/utils/create_options.go:57-71]()

---

## Error Handlers

Eino provides utilities to wrap tools with custom error handling via `ErrorHandler` functions [components/tool/utils/error_handler.go:27-28]():

- `WrapToolWithErrorHandler(t tool.BaseTool, h ErrorHandler) tool.BaseTool` [components/tool/utils/error_handler.go:42]()
- `WrapInvokableToolWithErrorHandler(t tool.InvokableTool, h ErrorHandler) tool.InvokableTool` [components/tool/utils/error_handler.go:81]()
- `WrapStreamableToolWithErrorHandler(t tool.StreamableTool, h ErrorHandler) tool.StreamableTool` [components/tool/utils/error_handler.go:102]()

When a tool returns an error, the error handler function converts it into a string response instead of propagating a failure back to the agent or graph execution, unless it's an interrupt rerun signal [components/tool/utils/error_handler.go:143-144]().

Sources: [components/tool/utils/error_handler.go:27-110]()

---

## Tool Implementation Structures

### invokableTool Structure

Title: "invokableTool Internal Structure"
```mermaid
graph TB
    invokableTool["invokableTool[T, D]"]
    
    info["info: *schema.ToolInfo<br/>Tool metadata"]
    um["um: UnmarshalArguments<br/>Custom deserializer"]
    m["m: MarshalOutput<br/>Custom serializer"]
    Fn["Fn: OptionableInvokeFunc[T, D]<br/>User function"]
    
    invokableTool --> info
    invokableTool --> um
    invokableTool --> m
    invokableTool --> Fn
    
    Info["Info() → ToolInfo"]
    InvokableRun["InvokableRun(args) → string"]
    
    invokableTool -. "implements" .-> Info
    invokableTool -. "implements" .-> InvokableRun
```

Sources: [components/tool/utils/invokable_func.go:160-209]()

### streamableTool Structure

Title: "streamableTool Internal Structure"
```mermaid
graph TB
    streamableTool["streamableTool[T, D]"]
    
    info["info: *schema.ToolInfo"]
    um["um: UnmarshalArguments"]
    m["m: MarshalOutput"]
    Fn["Fn: OptionableStreamFunc[T, D]<br/>Returns StreamReader[D]"]
    
    streamableTool --> info
    streamableTool --> um
    streamableTool --> m
    streamableTool --> Fn
    
    StreamableRun["StreamableRun(args) → StreamReader[string]<br/>Converts D → string per chunk"]
    
    streamableTool -. "implements" .-> StreamableRun
```

Sources: [components/tool/utils/streamable_func.go:82-147]()

---

## Complete Tool Creation Workflow

Title: "Tool Creation and Execution Lifecycle"
```mermaid
graph TB
    subgraph "1. Define Types"
        GoStruct["Go Struct<br/>with json/jsonschema tags"]
        Func["Go Function<br/>InvokeFunc[T, D]"]
    end
    
    subgraph "2. Schema Inference"
        Reflector["jsonschema.Reflector<br/>Reflect on T"]
        JSONSchema["Generate JSONSchema<br/>from struct tags"]
        ParamsOneOf["Wrap in ParamsOneOf"]
        ToolInfo["Create ToolInfo<br/>name + desc + schema"]
    end
    
    subgraph "3. Tool Wrapper"
        CreateWrapper["Create invokableTool[T,D]<br/>Store ToolInfo + Fn"]
        Impl["Implement interfaces:<br/>Info(), InvokableRun()"]
    end
    
    subgraph "4. Runtime Execution"
        Unmarshal["Unmarshal JSON → T"]
        Invoke["Call user Fn(ctx, T)"]
        Marshal["Marshal D → JSON"]
        Return["Return to agent"]
    end
    
    GoStruct --> Reflector
    Reflector --> JSONSchema
    JSONSchema --> ParamsOneOf
    ParamsOneOf --> ToolInfo
    
    ToolInfo --> CreateWrapper
    Func --> CreateWrapper
    CreateWrapper --> Impl
    
    Impl --> Unmarshal
    Unmarshal --> Invoke
    Invoke --> Marshal
    Marshal --> Return
    
    Options["Creation Options:<br/>WithUnmarshalArguments<br/>WithMarshalOutput<br/>WithSchemaModifier"] -. "customize" .-> Reflector
    Options -. "customize" .-> Unmarshal
    Options -. "customize" .-> Marshal
```

Sources: [components/tool/utils/invokable_func.go:38-57](), [components/tool/utils/invokable_func.go:160-209]()

---

# Page: ToolsNode Execution System

# ToolsNode Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/wrappers.go](adk/wrappers.go)
- [adk/wrappers_test.go](adk/wrappers_test.go)
- [compose/agentic_tools_node.go](compose/agentic_tools_node.go)
- [compose/agentic_tools_node_test.go](compose/agentic_tools_node_test.go)
- [compose/interrupt.go](compose/interrupt.go)
- [compose/tool_alias_test.go](compose/tool_alias_test.go)
- [compose/tool_node.go](compose/tool_node.go)
- [compose/tool_node_test.go](compose/tool_node_test.go)
- [internal/core/interrupt.go](internal/core/interrupt.go)

</details>



This document describes the `ToolsNode` execution system, which is responsible for executing tool calls within the Eino framework. `ToolsNode` serves as a graph node that receives `AssistantMessages` containing `ToolCalls` and executes the corresponding tools, returning `ToolMessages` with the results `[compose/tool_node.go:73-80]`.

For information about creating and configuring tools, see [Tool Creation and Inference](#5.1). For tool middleware details, see [Tool Middleware and Options](#5.3). For interrupt and rerun mechanisms, see [Tool Interrupts and Rerun](#5.4).

Sources: [compose/tool_node.go:73-80]()

## Purpose and Scope

`ToolsNode` is the execution engine for tools in Eino graphs. It:

- Accepts an `AssistantMessage` containing `ToolCalls` as input `[compose/tool_node.go:76-79]`
- Executes the corresponding tools in parallel or sequential order `[compose/tool_node.go:83-85]`
- Returns an array of `ToolMessages` where the order matches the input `ToolCalls` `[compose/tool_node.go:79-80]`
- Supports both synchronous (`Invoke`) and streaming (`Stream`) execution modes `[compose/tool_node.go:76-77]`
- Handles standard tools, enhanced tools, unknown tools, and interrupted tools `[compose/tool_node.go:81-90]`
- Supports tool name and argument aliases for LLM compatibility `[compose/tool_node.go:44-45]`
- Applies middleware to tool executions `[compose/tool_node.go:87-90]`
- Integrates with the graph checkpoint system for resumable execution `[internal/core/interrupt.go:31-34]`

Sources: [compose/tool_node.go:40-92](), [internal/core/interrupt.go:31-34]()

## Core Data Structures

### ToolsNode Structure

```mermaid
graph TB
    ToolsNode["ToolsNode"]
    tuple["toolsTuple<br/>Indexed tool collection"]
    config["Configuration fields"]
    middleware["Middleware chains"]
    
    ToolsNode --> tuple
    ToolsNode --> config
    ToolsNode --> middleware
    
    tuple --> indexes["indexes map[string]int<br/>Tool name to index"]
    tuple --> meta["meta []*executorMeta<br/>Execution metadata"]
    tuple --> endpoints["endpoints []InvokableToolEndpoint"]
    tuple --> streamEndpoints["streamEndpoints []StreamableToolEndpoint"]
    tuple --> enhancedInv["enhancedInvokableEndpoints"]
    tuple --> enhancedStream["enhancedStreamableEndpoints"]
    
    config --> unknownHandler["unknownToolHandler<br/>Handles hallucinated tools"]
    config --> executeSeq["executeSequentially bool<br/>Execution mode flag"]
    config --> argHandler["toolArgumentsHandler<br/>Argument preprocessing"]
    config --> aliases["toolAliasConfigs<br/>Name/Arg aliases"]
    
    middleware --> invMid["toolCallMiddlewares<br/>[]InvokableToolMiddleware"]
    middleware --> streamMid["streamToolCallMiddlewares<br/>[]StreamableToolMiddleware"]
    middleware --> enhInvMid["enhancedToolCallMiddlewares"]
    middleware --> enhStreamMid["enhancedStreamToolCallMiddlewares"]
```

Sources: [compose/tool_node.go:81-92]()

### ToolsNodeConfig & Options

Options for configuring a `ToolsNode` include:

| Option | Parameters | Description |
|-------|------|-------------|
| `WithToolOption` | `opts ...tool.Option` | Adds tool options to the `ToolsNode` `[compose/tool_node.go:51-55]` |
| `WithToolList` | `tool ...tool.BaseTool` | Sets the tool list for the `ToolsNode` `[compose/tool_node.go:57-62]` |
| `WithToolAliases` | `toolAliases map[string]ToolAliasConfig` | Sets tool aliases for name and argument mapping `[compose/tool_node.go:67-71]` |

Sources: [compose/tool_node.go:40-71]()

### ToolInput and ToolOutput

```go
// Input for a single tool call
type ToolInput struct {
    Name        string        // Tool name
    Arguments   string        // JSON-encoded arguments
    CallID      string        // Unique identifier
    CallOptions []tool.Option // Runtime options
}

// Outputs for different tool types
type ToolOutput struct {
    Result string  // Standard invokable tool result
}

type StreamToolOutput struct {
    Result *schema.StreamReader[string]  // Standard streamable tool result
}

type EnhancedInvokableToolOutput struct {
    Result *schema.ToolResult  // Enhanced invokable (multimodal)
}

type EnhancedStreamableToolOutput struct {
    Result *schema.StreamReader[*schema.ToolResult]  // Enhanced streamable
}
```

Sources: [compose/tool_node.go:93-130]()

## Tool Execution Flow

### Overall Execution Pipeline

```mermaid
graph TB
    Input["Input: *schema.Message<br/>(AssistantMessage with ToolCalls)"]
    
    CheckInterrupt["Check for interrupt state<br/>GetInterruptState"]
    LoadExecuted["Load executedTools map<br/>from checkpoint if present"]
    
    GenTasks["genToolCallTasks()<br/>Create toolCallTask for each ToolCall"]
    
    Decision{"executeSequentially?"}
    
    Parallel["parallelRunToolCall()<br/>Execute all tasks concurrently"]
    Sequential["sequentialRunToolCall()<br/>Execute tasks in order"]
    
    CollectResults["Collect results from tasks"]
    
    CheckErrors{"Any tool<br/>interrupts?"}
    
    BuildRerun["Build ToolsInterruptAndRerunExtra<br/>and toolsInterruptAndRerunState"]
    ReturnInterrupt["Return CompositeInterrupt"]
    
    BuildOutput["Build []*schema.Message<br/>ToolMessages in input order"]
    ReturnOutput["Return tool messages"]
    
    Input --> CheckInterrupt
    CheckInterrupt --> LoadExecuted
    LoadExecuted --> GenTasks
    GenTasks --> Decision
    
    Decision -->|false| Parallel
    Decision -->|true| Sequential
    
    Parallel --> CollectResults
    Sequential --> CollectResults
    
    CollectResults --> CheckErrors
    
    CheckErrors -->|yes| BuildRerun
    BuildRerun --> ReturnInterrupt
    
    CheckErrors -->|no| BuildOutput
    BuildOutput --> ReturnOutput
```

Sources: [compose/tool_node.go:739-885]()

### Task Generation, Alias Resolution, and Handlers

The alias resolution and task generation map natural language inputs and LLM variances into code entities:

```mermaid
graph TB
    Start["For each ToolCall in input.ToolCalls"]
    
    ResolveAlias["Resolve Tool Name Alias<br/>(natural language name -> canonical_name)"]
    
    CheckExecuted{"Already in<br/>executedTools or<br/>executedEnhancedTools?"}
    MarkExecuted["Mark task as executed<br/>Set output from cache"]
    
    LookupTool{"Tool exists in<br/>tuple.indexes?"}
    
    CheckUnknown{"unknownToolHandler<br/>configured?"}
    CreateUnknown["Create unknown tool task<br/>newUnknownToolTask()"]
    ReturnError["Return error:<br/>tool not found"]
    
    CreateNormal["Create normal tool task"]
    
    ResolveArgs["Resolve Argument Aliases<br/>(q -> query)"]
    
    CheckArgHandler{"toolArgumentsHandler<br/>configured?"}
    ProcessArgs["Process arguments through handler"]
    UseRawArgs["Use raw arguments from ToolCall"]
    
    AddTask["Add task to tasks array"]
    
    Start --> ResolveAlias
    ResolveAlias --> CheckExecuted
    CheckExecuted -->|yes| MarkExecuted
    CheckExecuted -->|no| LookupTool
    
    LookupTool -->|not found| CheckUnknown
    CheckUnknown -->|yes| CreateUnknown
    CheckUnknown -->|no| ReturnError
    
    LookupTool -->|found| CreateNormal
    CreateNormal --> ResolveArgs
    ResolveArgs --> CheckArgHandler
    
    CheckArgHandler -->|yes| ProcessArgs
    CheckArgHandler -->|no| UseRawArgs
    
    MarkExecuted --> AddTask
    CreateUnknown --> AddTask
    ProcessArgs --> AddTask
    UseRawArgs --> AddTask
```

Sources: [compose/tool_node.go:556-655]()

## Execution Modes

### Parallel Execution (Default)

When `executeSequentially` is false, tools run concurrently:

```mermaid
graph TB
    Tasks["toolCallTask array<br/>[task0, task1, task2, ...]"]
    
    MainGoroutine["Main goroutine"]
    Worker1["Goroutine 1"]
    Worker2["Goroutine 2"]
    WorkerN["Goroutine N-1"]
    
    Task0["Execute task[0]<br/>in main goroutine"]
    Task1["Execute task[1]"]
    Task2["Execute task[2]"]
    TaskN["Execute task[N-1]"]
    
    WaitGroup["sync.WaitGroup<br/>Wait for all goroutines"]
    
    Tasks --> MainGoroutine
    Tasks --> Worker1
    Tasks --> Worker2
    Tasks --> WorkerN
    
    MainGoroutine --> Task0
    Worker1 --> Task1
    Worker2 --> Task2
    WorkerN --> TaskN
    
    Task0 --> WaitGroup
    Task1 --> WaitGroup
    Task2 --> WaitGroup
    TaskN --> WaitGroup
```

**Implementation Details:**
- Spawns concurrent routines for multi-tool execution while leveraging the main goroutine for the first task `[compose/tool_node.go:751-783]`
- Each goroutine includes panic recovery utilizing `safe.NewPanicErr` `[compose/tool_node.go:769-772]`
- `sync.WaitGroup` synchronizes completion before results are gathered `[compose/tool_node.go:782-782]`

Sources: [compose/tool_node.go:751-783]()

### Sequential Execution

When `executeSequentially` is true, tools run one after another:

```mermaid
graph LR
    Task0["Execute task[0]"] --> Task1["Execute task[1]"]
    Task1 --> Task2["Execute task[2]"]
    Task2 --> TaskN["Execute task[N-1]"]
```

**Implementation Details:**
- Evaluated via a sequential loop over tasks `[compose/tool_node.go:740-748]`
- Automatically skips pre-executed tasks from checkpoint restorations `[compose/tool_node.go:660-660]`

Sources: [compose/tool_node.go:739-749]()

## Special Features

### Tool Aliases (Name and Arguments)

Bridging natural language user/LLM variations to precise code entity expectations:

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        hallucinated_name["'find_user' or alias"]
        alias_arg["'q': 'John'"]
    end
    
    subgraph "ToolsNodeResolution"
        NameResolver["ToolAliasConfig.NameAliases"]
        ArgResolver["ToolAliasConfig.ArgumentsAliases"]
    end
    
    subgraph "CodeEntitySpace"
        canonical_name["tool.BaseTool: 'search'"]
        canonical_arg["'query': 'John'"]
    end
    
    hallucinated_name --> NameResolver
    NameResolver --> canonical_name
    alias_arg --> ArgResolver
    ArgResolver --> canonical_arg
```

Sources: [compose/tool_node.go:44-45](), [compose/tool_alias_test.go:35-139]()

### UnknownToolsHandler and ToolArgumentsHandler

- **UnknownToolsHandler**: Intercepts requests where an LLM hallucinates a tool name not present in `tuple.indexes`, routing it through a fallback handler `[compose/tool_node.go:84-84]`
- **ToolArgumentsHandler**: Pre-processes argument strings before they reach the tool invocation target `[compose/tool_node.go:86-86]`

Sources: [compose/tool_node.go:84-86]()

## AgenticToolsNode

`AgenticToolsNode` wraps `ToolsNode` to support `schema.AgenticMessage` types, translating between agentic blocks and standard tool call messages.

```go
// NewAgenticToolsNode creates a new AgenticToolsNode wrapping a standard ToolsNode.
func NewAgenticToolsNode(ctx context.Context, conf *ToolsNodeConfig) (*AgenticToolsNode, error) {
    ...
}
```

Sources: [compose/agentic_tools_node.go:32-59]()

## Tool Middleware and Options

Tools support interception through `ToolMiddleware`, providing `Invokable`, `Streamable`, and enhanced variants:

```go
type ToolMiddleware struct {
    Invokable          InvokableToolMiddleware
    Streamable         StreamableToolMiddleware
    EnhancedInvokable  EnhancedInvokableToolMiddleware
    EnhancedStreamable EnhancedStreamableToolMiddleware
}
```

Sources: [compose/tool_node.go:154-164]()

## Interrupts and Resumption

`ToolsNode` uses checkpointing and `CompositeInterrupt` to handle pausing and resuming tool execution safely:

```mermaid
graph TB
    subgraph "Execution Context"
        Ctx["Context with Address"]
    end
    
    subgraph "Tool Interrupts"
        Err1["Tool 1: Interrupt Error"]
        Err2["Tool 2: StatefulInterrupt Error"]
    end
    
    Composite["CompositeInterrupt(ctx, state, err1, err2)"]
    
    Checkpoint["CheckPointStore"]
    
    Ctx --> Composite
    Err1 --> Composite
    Err2 --> Composite
    Composite --> Checkpoint
```

Sources: [compose/tool_node.go:1070-1101](), [internal/core/interrupt.go:31-34]()

---

# Page: Tool Middleware and Options

# Tool Middleware and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/tool/callback_extra.go](components/tool/callback_extra.go)
- [components/tool/interface.go](components/tool/interface.go)
- [components/tool/utils/invokable_func.go](components/tool/utils/invokable_func.go)
- [components/tool/utils/streamable_func.go](components/tool/utils/streamable_func.go)
- [components/tool/utils/streamable_func_test.go](components/tool/utils/streamable_func_test.go)
- [compose/interrupt.go](compose/interrupt.go)
- [compose/tool_node.go](compose/tool_node.go)
- [compose/tool_node_test.go](compose/tool_node_test.go)
- [internal/core/interrupt.go](internal/core/interrupt.go)

</details>



This document explains the middleware and options system for tool execution within the Eino framework. It covers how to intercept and customize tool calls, pass configuration to tools, control tool execution behavior at both configuration time and runtime, and handle interrupts within middleware.

For information about tool creation and the basic tool interfaces, see [Tool Creation and Inference (5.1)](). For details about ToolsNode execution mechanics, see [ToolsNode Execution System (5.2)]().

## Purpose and Scope

The tool middleware and options system provides three primary capabilities:

1. **Middleware (`ToolMiddleware`)**: Intercept tool execution to add pre-processing, post-processing, logging, error handling, or modify inputs/outputs across four execution modes (Invokable, Streamable, EnhancedInvokable, EnhancedStreamable).
2. **Options (`WithToolOption`, `tool.Option`)**: Pass configuration parameters to tools at both `ToolsNode` creation time and per-invocation via `ToolInput.CallOptions`.
3. **Aliases (`ToolAliasConfig`)**: Map alternative tool names or argument keys to canonical tool definitions to mitigate LLM hallucinations or schema evolution.

Sources: [compose/tool_node.go:40-164](), [components/tool/interface.go:32-79]()

---

## Middleware Architecture and Types

The middleware system defines four distinct types of middleware, corresponding to the four tool execution interfaces defined in the framework. Each middleware wraps an endpoint function representing the underlying execution unit.

**Natural Language Space to Code Entity Space: Middleware to Interfaces**

```mermaid
graph TB
    subgraph "ToolInterfaces"
        InvokableTool["tool.InvokableTool"]
        StreamableTool["tool.StreamableTool"]
        EnhancedInvokableTool["tool.EnhancedInvokableTool"]
        EnhancedStreamableTool["tool.EnhancedStreamableTool"]
    end
    
    subgraph "EndpointFunctions"
        InvokableEndpoint["InvokableToolEndpoint"]
        StreamableEndpoint["StreamableToolEndpoint"]
        EnhancedInvokableEndpoint["EnhancedInvokableToolEndpoint"]
        EnhancedStreamableEndpoint["EnhancedStreamableToolEndpoint"]
    end
    
    subgraph "MiddlewareTypes"
        InvokableMiddleware["InvokableToolMiddleware"]
        StreamableMiddleware["StreamableToolMiddleware"]
        EnhancedInvokableMiddleware["EnhancedInvokableToolMiddleware"]
        EnhancedStreamableMiddleware["EnhancedStreamableToolMiddleware"]
    end
    
    InvokableTool --> InvokableEndpoint
    StreamableTool --> StreamableEndpoint
    EnhancedInvokableTool --> EnhancedInvokableEndpoint
    EnhancedStreamableTool --> EnhancedStreamableEndpoint
    
    InvokableEndpoint --> InvokableMiddleware
    StreamableEndpoint --> StreamableMiddleware
    EnhancedInvokableEndpoint --> EnhancedInvokableMiddleware
    EnhancedStreamableEndpoint --> EnhancedStreamableMiddleware
```
Sources: [compose/tool_node.go:132-152](), [components/tool/interface.go:32-79]()

### Summary of Middleware and Endpoint Types

| Middleware Type | Wraps Endpoint Type | Tool Interface | Purpose |
| :--- | :--- | :--- | :--- |
| `InvokableToolMiddleware` [compose/tool_node.go:144-144]() | `InvokableToolEndpoint` [compose/tool_node.go:133-133]() | `tool.InvokableTool` [components/tool/interface.go:42-47]() | Intercept synchronous text-in/text-out tool execution |
| `StreamableToolMiddleware` [compose/tool_node.go:148-148]() | `StreamableToolEndpoint` [compose/tool_node.go:136-136]() | `tool.StreamableTool` [components/tool/interface.go:53-57]() | Intercept streaming text tool execution |
| `EnhancedInvokableToolMiddleware` [compose/tool_node.go:150-150]() | `EnhancedInvokableToolEndpoint` [compose/tool_node.go:138-138]() | `tool.EnhancedInvokableTool` [components/tool/interface.go:67-70]() | Intercept multimodal structured `schema.ToolResult` calls |
| `EnhancedStreamableToolMiddleware` [compose/tool_node.go:152-152]() | `EnhancedStreamableToolEndpoint` [compose/tool_node.go:140-140]() | `tool.EnhancedStreamableTool` [components/tool/interface.go:76-79]() | Intercept streaming multimodal structured tool outputs |

Sources: [compose/tool_node.go:132-152](), [components/tool/interface.go:32-79]()

### ToolMiddleware Configuration Structure

Middlewares are grouped in the `ToolMiddleware` struct, allowing developers to configure hooks for each interface independently:

```mermaid
graph LR
    subgraph "ToolMiddlewareStruct"
        TM["ToolMiddleware"]
        TM --> Invokable["Invokable: InvokableToolMiddleware"]
        TM --> Streamable["Streamable: StreamableToolMiddleware"]
        TM --> EnhancedInvokable["EnhancedInvokable: EnhancedInvokableToolMiddleware"]
        TM --> EnhancedStreamable["EnhancedStreamable: EnhancedStreamableToolMiddleware"]
    end
    
    subgraph "ToolsNodeConfiguration"
        Config["ToolsNodeConfig.ToolCallMiddlewares: []ToolMiddleware"]
    end
    
    Config --> TM
```
Sources: [compose/tool_node.go:154-164]()

> **Note**: Each middleware field in `ToolMiddleware` only applies to tools implementing the corresponding interface. A tool implementing solely `tool.InvokableTool` will ignore `Streamable` middleware hooks [compose/tool_node.go:157-162]().

Sources: [compose/tool_node.go:154-164]()

---

## Middleware Application and Execution Order

When a `ToolsNode` executes tool calls, it constructs a handler chain where middlewares wrap the underlying tool endpoint.

### Execution Flow

Middlewares are applied in **reverse configuration order**. The last middleware element in the `[]ToolMiddleware` array becomes the outermost wrapper (executing first).

```mermaid
graph LR
    subgraph "ConfigurationArray"
        C1["Middleware[0] (Inner-most)"]
        C2["Middleware[1]"]
        C3["Middleware[n] (Outer-most)"]
    end
    
    subgraph "RuntimeExecutionOrder"
        E3["Middleware[n] (Executes First)"]
        E2["Middleware[1]"]
        E1["Middleware[0] (Executes Last)"]
        CoreTool["Core Tool Endpoint"]
    end
    
    C1 -.-> C2 -.-> C3
    E3 --> E2 --> E1 --> CoreTool
```
Sources: [compose/tool_node.go:81-92]()

Sources: [compose/tool_node.go:81-92]()

---

## Tool Options System

The options system manages configuration propagation across component boundaries, node creation, and tool invocation time.

**Natural Language Space to Code Entity Space: Options Mapping**

```mermaid
graph TB
    subgraph "InvocationContext"
        Creation["Node Creation Time"]
        RunTime["Graph Invocation Time"]
        CallTime["Tool Execution Time"]
    end

    subgraph "ToolsNodeOptions"
        WithToolOpt["WithToolOption()"]
        WithToolLst["WithToolList()"]
        WithToolAls["WithToolAliases()"]
    end

    subgraph "ComponentOptions"
        ToolOpt["tool.Option"]
        ToolInput["ToolInput.CallOptions"]
    end

    Creation --> WithToolOpt
    RunTime --> WithToolOpt
    RunTime --> WithToolLst
    RunTime --> WithToolAls
    WithToolOpt --> ToolOpt
    ToolOpt --> ToolInput
```
Sources: [compose/tool_node.go:40-71](), [compose/tool_node.go:94-104]()

### ToolsNodeOption Functions

* **`WithToolOption`**: Appends `tool.Option` instances that apply to every tool execution within the `ToolsNode` [compose/tool_node.go:50-55]().
* **`WithToolList`**: Dynamically overrides or sets the active tool list for a specific graph invocation [compose/tool_node.go:57-62]().
* **`WithToolAliases`**: Configures tool and argument name mappings for the current invocation [compose/tool_node.go:64-71]().

Sources: [compose/tool_node.go:40-71]()

---

## Tool Input and Output Structures

The execution engine communicates with tool endpoints using normalized input and output data structures.

### `ToolInput` Structure
Passed to every tool endpoint and middleware execution context:

| Field | Type | Description |
| :--- | :--- | :--- |
| `Name` | `string` | Canonical name of the tool being executed [compose/tool_node.go:95-97]() |
| `Arguments` | `string` | JSON-encoded arguments string provided by the LLM [compose/tool_node.go:98-100]() |
| `CallID` | `string` | Unique identifier assigned to the tool call [compose/tool_node.go:101-103]() |
| `CallOptions` | `[]tool.Option` | Resolved tool options for this invocation [compose/tool_node.go:104-104]() |

Sources: [compose/tool_node.go:94-104]()

### Output Structures
* **`ToolOutput`**: Contains synchronous string execution results (`Result string`) [compose/tool_node.go:107-110]().
* **`StreamToolOutput`**: Contains a streaming reader over text chunks (`Result *schema.StreamReader[string]`) [compose/tool_node.go:113-116]().
* **`EnhancedInvokableToolOutput`**: Contains structured multimodal results (`Result *schema.ToolResult`) [compose/tool_node.go:118-123]().
* **`EnhancedStreamableToolOutput`**: Contains a streaming reader over multimodal chunks (`Result *schema.StreamReader[*schema.ToolResult]`) [compose/tool_node.go:125-130]().

Sources: [compose/tool_node.go:107-130]()

---

## Tool Aliases and Validation

`ToolAliasConfig` maps alternative names to canonical tools and their parameter fields, supporting backward compatibility and robustness against LLM variations.

* **NameAliases**: Alternative names that resolve to the target canonical tool name.
* **ArgumentsAliases**: A map linking canonical argument keys to slices of alternative argument names.

During `ToolsNode` initialization, alias configurations are validated to detect conflicts such as duplicate tool names, overlapping name aliases, or parameter collision issues [compose/tool_node.go:81-92]().

Sources: [compose/tool_node.go:81-92]()

---

## Interrupt Handling in Middleware

Middlewares that implement control flow interceptors (such as human-in-the-loop approvals or rate limiting) must properly handle interrupt signals. When a tool or middleware triggers an interrupt, it returns an error wrapped or recognized by `internal/core.InterruptSignal` [internal/core/interrupt.go:47-58]().

Middleware implementations can inspect or wrap errors using `compose.WrapInterruptAndRerunIfNeeded` or `compose.CompositeInterrupt` to propagate stateful interrupts back through the graph execution engine [compose/interrupt.go:75-100]().

Sources: [compose/interrupt.go:75-173](), [internal/core/interrupt.go:47-58]()

---

# Page: Tool Interrupts and Rerun

# Tool Interrupts and Rerun

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/prebuilt/integration_test.go](adk/prebuilt/integration_test.go)
- [adk/prebuilt/supervisor/supervisor_test.go](adk/prebuilt/supervisor/supervisor_test.go)
- [components/tool/interrupt.go](components/tool/interrupt.go)
- [components/tool/interrupt_test.go](components/tool/interrupt_test.go)
- [compose/interrupt.go](compose/interrupt.go)
- [compose/tool_node.go](compose/tool_node.go)
- [compose/tool_node_test.go](compose/tool_node_test.go)
- [internal/core/interrupt.go](internal/core/interrupt.go)

</details>



## Purpose and Scope

This document describes the tool-level interrupt and rerun mechanism in the Eino framework (`compose.ToolsNode`). When tools need to pause execution (e.g., to wait for human approval or external input), they can trigger an interrupt via `tool.Interrupt` or `tool.StatefulInterrupt`. The system saves the state of all tool executions and allows resuming later, re-executing only the interrupted tools while reusing results from successfully completed ones.

For agent-level interrupts and resumption, see [Agent Interrupts and Resumption](#6.3). For the broader interrupt system architecture, see [Interrupt System Architecture](#7.3). For general tool configuration, see [ToolsNode Execution System](#5.2).

**Sources:** [compose/tool_node.go:73-92](), [components/tool/interrupt.go:27-77]()

## Overview

The `ToolsNode` interrupt mechanism enables pausable tool execution within compiled graphs (`compose.Graph`). When a tool execution is interrupted:

1. **State Capture**: The system records which tools completed successfully and which require a rerun.
2. **Result Preservation**: Outputs from completed tools are cached inside `toolsInterruptAndRerunState` [compose/tool_node.go:262-267]().
3. **Selective Rerun**: On resume, only interrupted tools execute; completed tools return cached results [compose/tool_node.go:556-632]().
4. **Parallel Safety**: Works with both sequential and parallel tool execution modes (`ToolsNode` execution engine) [compose/tool_node.go:739-783]().

This is particularly useful for workflows requiring human-in-the-loop validation, external approvals, or multi-stage processing where some steps may fail but others should not be repeated.

**Sources:** [compose/tool_node.go:73-92](), [compose/tool_node.go:556-632](), [compose/tool_node.go:739-783]()

## Core Data Structures

### ToolsInterruptAndRerunExtra

The `ToolsInterruptAndRerunExtra` struct carries interrupt metadata exposed to users through the `InterruptSignal.Info` field:

```go
type ToolsInterruptAndRerunExtra struct {
    ToolCalls             []schema.ToolCall
    ExecutedTools         map[string]string
    ExecutedEnhancedTools map[string]*schema.ToolResult
    RerunTools            []string
    RerunExtraMap         map[string]any
}
```

| Field | Type | Description |
| :--- | :--- | :--- |
| `ToolCalls` | `[]schema.ToolCall` | All tool calls from the original assistant message |
| `ExecutedTools` | `map[string]string` | Mapping of tool call IDs to string output for successfully completed standard tools |
| `ExecutedEnhancedTools` | `map[string]*schema.ToolResult` | Mapping of tool call IDs to multimodal output for successfully completed enhanced tools |
| `RerunTools` | `[]string` | List of tool call IDs that need to be re-executed |
| `RerunExtraMap` | `map[string]any` | Additional metadata for each tool that needs rerun, keyed by tool call ID |

**Sources:** [compose/tool_node.go:239-255]()

### toolsInterruptAndRerunState

The `toolsInterruptAndRerunState` struct stores internal state for graph resumption:

```go
type toolsInterruptAndRerunState struct {
    Input                 *schema.Message
    ExecutedTools         map[string]string
    ExecutedEnhancedTools map[string]*schema.ToolResult
    RerunTools            []string
}
```

This structure is registered for serialization and persisted in checkpoints via `core.CheckPointStore`. The `Input` field preserves the original assistant message with all tool calls, enabling exact replay on resume.

**Sources:** [compose/tool_node.go:258-267](), [internal/core/interrupt.go:31-34]()

## Data Structure Relationships

Title: "Data Structure Relationships"

```mermaid
graph TB
    subgraph "User-Facing (schema.InterruptSignal.Info)"
        Extra["ToolsInterruptAndRerunExtra"]
        ToolCalls["ToolCalls: []schema.ToolCall"]
        ExecTools["ExecutedTools: map[string]string"]
        ExecEnhanced["ExecutedEnhancedTools: map[string]*schema.ToolResult"]
        RerunTools["RerunTools: []string"]
        RerunExtra["RerunExtraMap: map[string]any"]
    end
    
    subgraph "Internal State (schema.InterruptSignal.State)"
        State["toolsInterruptAndRerunState"]
        StateInput["Input: *schema.Message"]
        StateExecTools["ExecutedTools: map[string]string"]
        StateExecEnhanced["ExecutedEnhancedTools: map[string]*schema.ToolResult"]
        StateRerunTools["RerunTools: []string"]
    end
    
    subgraph "Graph System"
        Checkpoint["core.CheckPointStore"]
        InterruptError["core.InterruptSignal"]
    end
    
    Extra --> ToolCalls
    Extra --> ExecTools
    Extra --> ExecEnhanced
    Extra --> RerunTools
    Extra --> RerunExtra
    
    State --> StateInput
    State --> StateExecTools
    State --> StateExecEnhanced
    State --> StateRerunTools
    
    State -.persisted in.-> Checkpoint
    Extra -.attached to.-> InterruptError
    
    StateInput -."preserves original".-> ToolCalls
    StateExecTools -."mirrors".-> ExecTools
    StateExecEnhanced -."mirrors".-> ExecEnhanced
    StateRerunTools -."mirrors".-> RerunTools
```

**Sources:** [compose/tool_node.go:239-267](), [internal/core/interrupt.go:31-54]()

## Tool Interrupt API

Tools trigger interrupts using functions in the `tool` package (`components/tool/interrupt.go`). These functions return a `core.InterruptSignal` error which `ToolsNode` catches and processes.

| Function | Purpose |
| :--- | :--- |
| `tool.Interrupt(ctx, info)` | Pauses tool execution and signals the orchestration layer to checkpoint [components/tool/interrupt.go:44-50](). |
| `tool.StatefulInterrupt(ctx, info, state)` | Pauses tool execution with internal state preservation (restored via `tool.GetInterruptState`) [components/tool/interrupt.go:71-77](). |
| `tool.CompositeInterrupt(ctx, info, state, errs)` | Aggregates multiple sub-interrupts (e.g., from nested graphs inside a tool) [components/tool/interrupt.go:100-130](). |
| `tool.GetInterruptState[T](ctx)` | Checks if the tool was previously interrupted and retrieves saved state [components/tool/interrupt.go:150-152](). |
| `tool.GetResumeContext[T](ctx)` | Checks if this tool is the explicit target of a resume operation [components/tool/interrupt.go:183-185](). |

**Sources:** [components/tool/interrupt.go:44-185]()

## Interrupt Flow - Invoke Mode

Title: "Invoke Mode Interrupt Flow"

```mermaid
sequenceDiagram
    participant User
    participant ToolsNode as "compose.ToolsNode"
    participant TaskRunner as "runToolCallTaskByInvoke"
    participant Tool as "tool.InvokableTool"
    participant State as "tool.GetInterruptState"
    
    User->>ToolsNode: Invoke(ctx, message)
    ToolsNode->>ToolsNode: genToolCallTasks()
    Note over ToolsNode: Check for existing state
    ToolsNode->>State: GetInterruptState[toolsInterruptAndRerunState](ctx)
    State-->>ToolsNode: executedTools, executedEnhancedTools
    
    loop For each tool call
        ToolsNode->>TaskRunner: Execute task
        alt Tool already executed
            TaskRunner-->>ToolsNode: Use cached result
        else Tool needs execution
            TaskRunner->>Tool: InvokableRun(ctx, input)
            alt Tool succeeds
                Tool-->>TaskRunner: Result
            else Tool interrupts
                Tool-->>TaskRunner: tool.Interrupt(ctx, extra)
            end
        end
    end
    
    alt Any interrupts
        ToolsNode->>ToolsNode: Build rerunExtra + rerunState
        Note over ToolsNode: ExecutedTools: successful results<br/>RerunTools: interrupted IDs
        ToolsNode->>ToolsNode: tool.CompositeInterrupt(ctx, rerunExtra, rerunState, errs)
        ToolsNode-->>User: Interrupt Error (core.InterruptSignal)
    else All success
        ToolsNode-->>User: []*schema.Message
    end
```

**Key Code Segments:**

1. **State Retrieval**: Checks if resuming from an interrupt via `tool.GetInterruptState` [components/tool/interrupt.go:150-152]().
2. **Task Generation**: Creates tasks, marking executed ones based on existing state [compose/tool_node.go:556-632]().
3. **Task Execution**: Runs tasks sequentially or in parallel [compose/tool_node.go:739-783]().
4. **Error Collection**: Identifies interrupt errors vs regular errors [internal/core/interrupt.go:47-58]().
5. **Interrupt Composition**: Creates composite interrupt errors via `tool.CompositeInterrupt` [components/tool/interrupt.go:100-130]().

**Sources:** [compose/tool_node.go:556-783](), [components/tool/interrupt.go:100-152]()

## Interrupt Flow - Stream Mode

In stream mode, when interrupts occur, the system must **drain and concatenate** all streaming outputs from successfully executed tools before saving state. This ensures cached results are complete on resume.

**Stream-Specific Behavior:**

1. **Output Concatenation**: Streams from executed tools are drained and converted to strings/`ToolResult` structures [compose/tool_node.go:960-980]().
2. **Stream Wrapping**: Cached results are wrapped back into `schema.StreamReader` for stream consistency [compose/tool_node.go:579-583]().
3. **Stream Merging**: On success, parallel output streams are merged via stream handlers [compose/tool_node.go:985-1011]().

**Sources:** [compose/tool_node.go:579-583](), [compose/tool_node.go:960-1011]()

## Task Generation and Execution Logic

### genToolCallTasks

Title: "genToolCallTasks Execution Flow"

```mermaid
graph TB
    Input["Input: schema.Message<br/>executedTools: map[string]string<br/>executedEnhancedTools: map[string]*schema.ToolResult"]
    
    Loop["For each ToolCall<br/>in message.ToolCalls"]
    
    CheckEnhanced{"ToolCall.ID in<br/>executedEnhancedTools?"}
    CheckStandard{"ToolCall.ID in<br/>executedTools?"}
    CheckTool{"Tool in tuple.indexes?"}
    
    SetEnhancedCached["task.executed = true<br/>task.enhancedOutput = cached<br/>task.useEnhanced = true"]
    SetStandardCached["task.executed = true<br/>task.output = cached<br/>task.useEnhanced = false"]
    SetUnknown["Create unknown tool task<br/>using unknownToolHandler"]
    SetNormal["Set task endpoints<br/>from tuple.indexes<br/>Apply toolArgumentsHandler"]
    
    Output["[]toolCallTask"]
    
    Input --> Loop
    Loop --> CheckEnhanced
    CheckEnhanced -->|Yes| SetEnhancedCached
    CheckEnhanced -->|No| CheckStandard
    CheckStandard -->|Yes| SetStandardCached
    CheckStandard -->|No| CheckTool
    CheckTool -->|No| SetUnknown
    CheckTool -->|Yes| SetNormal
    
    SetEnhancedCached --> Output
    SetStandardCached --> Output
    SetUnknown --> Output
    SetNormal --> Output
```

**Key Logic Points:**

1. **Priority Order**: Enhanced tools checked before standard tools [compose/tool_node.go:572-584]().
2. **Task Marking**: `task.executed = true` prevents re-execution [compose/tool_node.go:576, 589]().
3. **Unknown Tool Handling**: Falls back to `unknownToolHandler` if tool not found [compose/tool_node.go:84-86]().
4. **Argument Processing**: Applies `toolArgumentsHandler` if configured [compose/tool_node.go:86-90]().

**Sources:** [compose/tool_node.go:73-92](), [compose/tool_node.go:556-632]()

## Execution Modes

`ToolsNode` supports two execution modes controlled by `executeSequentially` [compose/tool_node.go:85]():

### Sequential Execution

Executes tools one at a time in order, skipping tasks marked as `executed`.

**Sources:** [compose/tool_node.go:739-749]()

### Parallel Execution

- First task executes in the main goroutine.
- Remaining tasks spawn individual goroutines.
- Panic recovery per goroutine [compose/tool_node.go:25-26]().
- Synchronization via `sync.WaitGroup` [compose/tool_node.go:28]().

**Sources:** [compose/tool_node.go:751-783]()

## Usage Example: Stateful Tool Interrupt

The following example demonstrates how a tool can interrupt itself and be resumed with data using `tool.GetInterruptState` and `tool.GetResumeContext`:

```go
func (m *approvableTool) InvokableRun(ctx context.Context, argumentsInJSON string, _ ...tool.Option) (string, error) {
    // 1. Check if we were already interrupted
    wasInterrupted, _, storedArguments := tool.GetInterruptState[string](ctx)
    if !wasInterrupted {
        // First run - trigger interrupt and save arguments
        return "", tool.StatefulInterrupt(ctx, &approvalInfo{
            ToolName:        m.name,
            ArgumentsInJSON: argumentsInJSON,
            ToolCallID:      compose.GetToolCallID(ctx),
        }, argumentsInJSON)
    }

    // 2. Check if we are the target of the resume operation
    isResumeTarget, hasData, data := tool.GetResumeContext[*approvalResult](ctx)
    if !isResumeTarget {
        // Not our turn yet (another tool might be resuming) - re-interrupt
        return "", tool.StatefulInterrupt(ctx, &approvalInfo{
            ToolName:        m.name,
            ArgumentsInJSON: storedArguments,
            ToolCallID:      compose.GetToolCallID(ctx),
        }, storedArguments)
    }

    // 3. Process resume data
    if hasData && data.Approved {
        return fmt.Sprintf("Executed with: %s", storedArguments), nil
    }
    return "Disapproved", nil
}
```

**Sources:** [components/tool/interrupt.go:61-77](), [components/tool/interrupt.go:150-185]()

## Integration and Registration

Both the user-facing and internal state structures are registered for serialization to work with `core.CheckPointStore`:

```go
func init() {
    schema.RegisterName[*ToolsInterruptAndRerunExtra]("_eino_compose_tools_interrupt_and_rerun_extra")
    schema.RegisterName[*toolsInterruptAndRerunState]("_eino_compose_tools_interrupt_and_rerun_state")
}
```

**Sources:** [compose/tool_node.go:257-260]()

### Context Tracking

During tool execution, the system provides context about the current tool call, which tools can retrieve via helper functions such as `compose.GetToolCallID(ctx)`.

**Sources:** [compose/tool_node.go:101-104]()

---

# Page: Agent Development Kit (ADK)

# Agent Development Kit (ADK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/chatmodel.go](adk/chatmodel.go)
- [adk/handler.go](adk/handler.go)
- [adk/handler_test.go](adk/handler_test.go)
- [adk/react.go](adk/react.go)

</details>



The Agent Development Kit (ADK) provides a framework for building autonomous, stateful, and multi-agent applications in Eino. It combines large language models with tool execution capabilities, structured reasoning loops, checkpoints, interrupts, and extensible middleware.

This parent page provides a high-level overview of the ADK architecture and links to specialized child pages for deep technical details.

---

## Agent Abstraction and Lifecycle

At the core of the ADK is the generic `adk.TypedAgent[M]` interface [adk/interface.go:43-45](), which supports both standard messages (`*schema.Message`) and multimodal agentic messages (`*schema.AgenticMessage`) [adk/chatmodel.go:42-43](). Agents expose lifecycle methods like `Name`, `Description`, and `Run`, while resumable agents additionally implement `Resume` [adk/interface.go:247-261]().

Execution is managed by `adk.Runner` or `TypedRunner`, which orchestrates sessions, state persistence, checkpoint stores, and event streams (`TypedAgentEvent`) [adk/runner.go:55-59]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq[""User Request & Session Values""]
        AgentExec[""Autonomous Agent Execution""]
        AgentRes[""Agent Interruption & Resumption""]
    end

    subgraph "CodeEntitySpace"
        Runner[""adk.Runner / adk.TypedRunner""]
        Agent[""adk.TypedAgent[M]""]
        ResumableAgent[""adk.TypedResumableAgent[M]""]
        Event[""adk.TypedAgentEvent[M]""]
    end

    UserReq --> Runner
    Runner --> Agent
    Agent --> AgentExec
    AgentExec --> Event
    ResumableAgent --> AgentRes
```
Sources: [adk/interface.go:43-45](), [adk/runner.go:55-59](), [adk/chatmodel.go:42-43]()

For runner options, session management, and workflow agent composition, see [Agent Runner and Options](#6.7).

---

## ChatModelAgent and ReAct Pattern

The `TypedChatModelAgent` is the primary workhorse agent executing the ReAct (Reasoning and Acting) loop [adk/chatmodel.go:42-43](). It integrates a model with `ToolsConfig`, handling tool dispatch, `ReturnDirectly` flags, `TransferToAgent`, and retry/failover wrappers [adk/chatmodel.go:136-156]().

For detailed configuration, internal ReAct graph mechanics, model wrappers, and streaming, see [ChatModelAgent and ReAct Pattern](#6.1).

Sources: [adk/chatmodel.go:42-165](), [adk/react.go:35-57]()

---

## Agent Middleware and Configuration

To extend agent behavior without rewriting core logic, ADK provides middleware abstractions. The `TypedChatModelAgentMiddleware` interface enables hooks such as `BeforeAgent`, `BeforeModelRewriteState`, `AfterModelRewriteState`, `WrapModel`, and `WrapToolCall` [adk/handler.go:139-160]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InstructionHook[""Instruction & Tool Customization""]
        StateRewrite[""Model Input & State Modification""]
        CallInterception[""Model & Tool Execution Interception""]
    end

    subgraph "CodeEntitySpace"
        Middleware[""adk.TypedChatModelAgentMiddleware[M]""]
        BeforeAgent[""BeforeAgent Hook""]
        BeforeModel[""BeforeModelRewriteState Hook""]
        WrapTool[""WrapToolCall Hook""]
        WrapModel[""WrapModel Hook""]
    end

    Middleware --> BeforeAgent
    Middleware --> BeforeModel
    Middleware --> WrapTool
    Middleware --> WrapModel
    InstructionHook --> BeforeAgent
    StateRewrite --> BeforeModel
    CallInterception --> WrapTool
```
Sources: [adk/handler.go:139-160]()

For instruction handling, run-local values, and middleware extensions, see [Agent Middleware and Configuration](#6.2).

---

## Agent Interrupts and Resumption

ADK supports human-in-the-loop workflows through checkpoint-based interruption and resumption. Agents can suspend execution when encountering specific signals or tools, preserving their internal state (`ChatModelAgentInterruptInfo` and `ChatModelAgentResumeData`), and later resume via `Resume` [adk/chatmodel.go:42-43]().

For resume semantics, history/state modifiers, and nested graph interrupts, see [Agent Interrupts and Resumption](#6.3).

Sources: [adk/chatmodel.go:42-43](), [adk/react.go:35-57]()

---

## DeepAgent Multi-Agent Orchestration

The `DeepAgent` pattern enables complex multi-agent architectures where a lead agent orchestrates specialized sub-agents, delegates tasks through dedicated task tools (such as `write_todos`), and shares session state across agent boundaries [adk/chatmodel.go:42-43]().

For configuration, sub-agent delegation, and checkpoint compatibility, see [DeepAgent Multi-Agent Orchestration](#6.4).

Sources: [adk/chatmodel.go:42-43]()

---

## ReAct Agent (flow/agent)

In addition to `TypedChatModelAgent`, ADK provides explicit ReAct graph implementations under `flow/agent/react.Agent`. This provides explicit graph construction, state management, message rewriters, and custom `StreamToolCallChecker` logic [adk/react.go:35-57]().

For state management, message modifiers, and options, see [ReAct Agent (flow/agent)](#6.5).

Sources: [adk/react.go:35-57]()

---

## MultiAgent Host and Supervisor

Multi-agent coordination can be structured using the host-specialist pattern or the supervisor pattern (`supervisor.New`) [adk/chatmodel.go:42-43](). A central supervisor or host agent coordinates specialized sub-agents using deterministic transfer rules and unified tracing callbacks.

For specialist configuration, summarizers, and agent-as-tool patterns, see [MultiAgent Host and Supervisor](#6.6).

Sources: [adk/chatmodel.go:42-43]()

---

## ADK Middlewares

ADK includes a built-in ecosystem of specialized middlewares to handle common production challenges such as context window management, filesystem interactions, and tool discovery:

- **Summarization Middleware**: Dynamically triggers summarization based on token counts or message thresholds. For details, see [Summarization Middleware](#6.8.1).
- **Reduction and Skill Middlewares**: Offloads large tool results and loads YAML-defined agent skills. For details, see [Reduction and Skill Middlewares](#6.8.2).
- **AGENTS.md, Dynamic Tools, and Patch Tool Calls**: Loads repository context from `AGENTS.md`, discovers tools dynamically, and repairs dangling tool calls. For details, see [AGENTS.md, Dynamic Tools and Patch Tool Calls](#6.8.3).
- **Filesystem Middleware**: Equips agents with file operations (`ls`, `read_file`, `write_file`, `grep`, etc.) backed by extensible storage backends. For details, see [Filesystem Middleware](#6.12).

Sources: [adk/handler.go:139-160]()

---

## Plan-Execute Agent

The plan-execute pattern separates reasoning into an explicit planning phase and an execution phase. A Planner builds a structured `Plan`, and an Executor steps through the plan in a plan-execute-replan loop.

For plan interfaces, default plans, and comparison with ReAct, see [Plan-Execute Agent](#6.9).

Sources: [adk/chatmodel.go:42-43]()

---

## TurnLoop Event System

The `TurnLoop` provides a push-based event loop for interactive and long-running sessions. It manages request queues, preemption controllers (`preemptController`), stop controllers, and turn buffers [adk/chatmodel.go:42-43]().

For loop lifecycle management and typed resumable agents, see [TurnLoop Event System](#6.10).

Sources: [adk/chatmodel.go:42-43]()

---

## Agent Cancellation System

ADK features granular cancellation controls via `CancelMode` (`CancelImmediate`, `CancelAfterChatModel`, `CancelAfterToolCalls`), managed through `CancelHandle` and propagating cleanly through nested agent hierarchies.

For cancellation propagation and context handling, see [Agent Cancellation System](#6.11).

Sources: [adk/chatmodel.go:42-43]()

---

## Child Pages Index

- [ChatModelAgent and ReAct Pattern](#6.1)
- [Agent Middleware and Configuration](#6.2)
- [Agent Interrupts and Resumption](#6.3)
- [DeepAgent Multi-Agent Orchestration](#6.4)
- [ReAct Agent (flow/agent)](#6.5)
- [MultiAgent Host and Supervisor](#6.6)
- [Agent Runner and Options](#6.7)
- [ADK Middlewares](#6.8)
  - [Summarization Middleware](#6.8.1)
  - [Reduction and Skill Middlewares](#6.8.2)
  - [AGENTS.md, Dynamic Tools and Patch Tool Calls](#6.8.3)
- [Plan-Execute Agent](#6.9)
- [TurnLoop Event System](#6.10)
- [Agent Cancellation System](#6.11)
- [Filesystem Middleware](#6.12)

---

# Page: ChatModelAgent and ReAct Pattern

# ChatModelAgent and ReAct Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/chatmodel.go](adk/chatmodel.go)
- [adk/chatmodel_retry_test.go](adk/chatmodel_retry_test.go)
- [adk/chatmodel_test.go](adk/chatmodel_test.go)
- [adk/failover_chatmodel.go](adk/failover_chatmodel.go)
- [adk/failover_chatmodel_test.go](adk/failover_chatmodel_test.go)
- [adk/handler.go](adk/handler.go)
- [adk/handler_test.go](adk/handler_test.go)
- [adk/react.go](adk/react.go)
- [adk/retry_chatmodel.go](adk/retry_chatmodel.go)
- [adk/wrappers_failover_test.go](adk/wrappers_failover_test.go)
- [adk/wrappers_retry_failover_test.go](adk/wrappers_retry_failover_test.go)

</details>



## Purpose and Scope

This document details the architecture and implementation of `ChatModelAgent` and the `TypedChatModelAgent` variant within the Eino Agent Development Kit (ADK). It covers initialization via `NewChatModelAgent` and `NewTypedChatModelAgent`, configuration structures (`ChatModelAgentConfig` and `ToolsConfig`), the internal ReAct (Reasoning and Acting) execution loop, prompt and instruction rendering via `GenModelInput`, built-in action tools (`ExitTool` and `TransferToAgent`), retry and failover model wrapper subsystems, streaming execution, and checkpoint resumption.

Sources: [adk/chatmodel.go:1-40](), [adk/react.go:1-30]()

---

## Construction and Configuration

### Instantiation: `NewChatModelAgent` and `NewTypedChatModelAgent`

The ADK provides both standard and type-parameterized agent constructors. `NewChatModelAgent` initializes a default agent using `*schema.Message`, while `NewTypedChatModelAgent` supports generic message types implementing `MessageType` (such as `*schema.AgenticMessage`).

```mermaid
graph TB
    subgraph "Code Entity Space"
        User["UserCode"] -->|Calls| NCA["NewChatModelAgent / NewTypedChatModelAgent"]
        NCA -->|Validates & Builds| Config["ChatModelAgentConfig"]
        Config -->|Configures| Model["ToolCallingChatModel / BaseModel"]
        Config -->|Configures| TC["ToolsConfig"]
        NCA -->|Returns| Agent["TypedChatModelAgent[M]"]
    end
```
Sources: [adk/chatmodel.go:321-373]()

### Configuration Structures

The agent's behavior is controlled by `ChatModelAgentConfig` [adk/chatmodel.go:210-253]() and `ToolsConfig` [adk/chatmodel.go:136-156]().

| Field | Type | Description |
|-------|------|-------------|
| `Name` | `string` | Unique identifier for the agent [adk/chatmodel.go:211-211]() |
| `Description` | `string` | Capabilities description used in multi-agent handoffs [adk/chatmodel.go:212-212]() |
| `Instruction` | `string` | System prompt template or base text [adk/chatmodel.go:214-214]() |
| `Model` | `model.ToolCallingChatModel` | The underlying language model [adk/chatmodel.go:215-215]() |
| `ToolsConfig` | `ToolsConfig` | Tool definitions, execution parameters, and immediate return configuration [adk/chatmodel.go:216-216]() |
| `GenModelInput` | `TypedGenModelInput[M]` | Custom function to transform instructions and input into model messages [adk/chatmodel.go:218-218]() |
| `Exit` | `tool.BaseTool` | Optional termination tool [adk/chatmodel.go:221-221]() |
| `MaxIterations` | `int` | Maximum ReAct loop iterations before returning `ErrExceedMaxIterations` [adk/chatmodel.go:223-223]() |
| `ModelRetryConfig` | `*TypedModelRetryConfig[M]` | Configuration for model call retries [adk/chatmodel.go:235-235]() |
| `ModelFailoverConfig` | `*ModelFailoverConfig[M]` | Configuration for model failover strategies [adk/chatmodel.go:238-238]() |

The `ToolsConfig` type extends `compose.ToolsNodeConfig` with execution-controlling properties:
- `ReturnDirectly`: A map of tool names that cause the agent to terminate immediately upon invocation [adk/chatmodel.go:141-141]().
- `EmitInternalEvents`: Forwards internal events from nested agent tools to the parent agent [adk/chatmodel.go:145-155]().

Sources: [adk/chatmodel.go:136-156](), [adk/chatmodel.go:210-253]()

---

## Instruction Processing and `GenModelInput`

The agent transforms instructions and input messages using `TypedGenModelInput` [adk/chatmodel.go:162-162](). The default implementation (`defaultGenModelInput`) prepends the instruction as a system message [adk/chatmodel.go:167-185]().

```mermaid
graph LR
    subgraph "Natural Language & Code Space"
        Input["TypedAgentInput[M]"] -->|Combined with| Instruction["InstructionString"]
        Instruction -->|Evaluates| SessionVals["GetSessionValues(ctx)"]
        SessionVals -->|Interpolates via| FString["prompt.FromMessages(FString)"]
        FString -->|Generates| SystemMsg["schema.SystemMessage"]
        SystemMsg -->|Prepended to| InputMsgs["Input.Messages"]
        InputMsgs -->|Produces| ModelInput["[]M for Model Call"]
    end
```
Sources: [adk/chatmodel.go:162-193]()

---

## Internal ReAct Loop Architecture and State Management

Depending on whether tools are provided, `buildRunFunc` compiles either a direct chain or an internal ReAct graph [adk/chatmodel.go:802-991]().

### ReAct Graph and Execution Flow

When tools are present, the agent compiles a `compose.Graph` implementing the Reason-Act-Observe cycle [adk/react.go:228-232]().

```mermaid
graph TB
    subgraph "ReAct Graph Execution Space"
        START["STARTNode"] --> Model["ChatModelNode<br/>(with tools)"]
        Model --> Check{"ToolCallsPresent?"}
        Check -->|No| END["ENDNode"]
        Check -->|Yes| Tools["ToolsNode<br/>(parallel/sequential execution)"]
        Tools --> ReturnCheck{"ReturnDirectlyMatch?"}
        ReturnCheck -->|Yes| Converter["ToolNodeToEndConverter"]
        ReturnCheck -->|No| Model
        Converter --> END
    end
```
Sources: [adk/react.go:228-390](), [adk/chatmodel.go:802-991]()

### State Management: `typedState`

The ReAct graph persists execution state via `typedState[M]` [adk/react.go:35-57]() (aliased to `State` for backward compatibility [adk/react.go:63-63]()):

```go
type typedState[M MessageType] struct {
    Messages []M
    Extra    map[string]any
    ToolInfos []*schema.ToolInfo
    HasReturnDirectly bool
    ReturnDirectlyToolCallID string
    ToolGenActions map[string]*AgentAction
    AgentName string
    RemainingIterations int
    ReturnDirectlyEvent *TypedAgentEvent[M]
    RetryAttempt int
    ToolMsgIDs map[string]map[string]string
}
```

During execution, `modelPreHandle` decrements `RemainingIterations` [adk/react.go:281-285](), while `modelPostHandle` records assistant responses [adk/react.go:306-306]().

Sources: [adk/react.go:35-57](), [adk/react.go:274-321]()

---

## Built-in Tools and Actions

- **`ExitTool`**: Terminates agent execution immediately [adk/chatmodel.go:394-431](). It emits an `Exit` action [adk/chatmodel.go:414-414]().
- **`TransferToAgentTool`**: Facilitates multi-agent handoffs by emitting a `TransferToAgent` action [adk/chatmodel.go:433-460]().
- **`SendToolGenAction`**: Allows custom tool implementations to attach `AgentAction` metadata to execution results [adk/react.go:212-226]().

Sources: [adk/chatmodel.go:394-460](), [adk/react.go:212-226]()

---

## Model Wrappers: Retry and Failover Systems

The ADK wraps chat models to provide resilient execution through `ModelRetryConfig` and `ModelFailoverConfig` [adk/chatmodel.go:235-238]().

### Retry Architecture (`ModelRetryConfig`)

When a model call encounters a transient failure, the retry wrapper evaluates `IsRetryAble` [adk/retry_chatmodel.go:117-117]() and backs off via `BackoffFunc`. If retries are exhausted, it returns a `RetryExhaustedError` [adk/retry_chatmodel.go:51-54](). Middlewares and streams can observe retry attempts via `WillRetryError` [adk/retry_chatmodel.go:81-86]().

### Failover Architecture (`ModelFailoverConfig`)

If primary model attempts fail (or retry limits are reached), `ModelFailoverConfig` intercepts the error and calls `GetFailoverModel` to select an alternate model [adk/failover_chatmodel.go:125-165](). The helper `failoverProxyModel` delegates execution to the active model injected into the context via `typedSetFailoverCurrentModel` [adk/failover_chatmodel.go:34-92]().

```mermaid
graph TB
    subgraph "Model Wrapper Subsystem"
        ModelCall["ChatModel.Generate / Stream"] --> RetryWrap["TypedModelRetryWrapper"]
        RetryWrap -->|Exhausted / Error| FailoverWrap["FailoverModelWrapper"]
        FailoverWrap -->|ShouldFailover?| GetModel["GetFailoverModel(...)"]
        GetModel -->|Next Model| Proxy["failoverProxyModel"]
        Proxy --> ModelCall
    end
```
Sources: [adk/retry_chatmodel.go:51-172](), [adk/failover_chatmodel.go:34-165]()

---

## Middleware System

The agent supports two middleware abstractions:
1. **`AgentMiddleware`**: Struct-based hooks for static instruction and tool extensions [adk/handler.go:87-114]().
2. **`TypedChatModelAgentMiddleware[M]`**: Interface-based hooks supporting direct context propagation and endpoint wrapping (`WrapInvokableToolCall`, `WrapModel`, `BeforeModelRewriteState`) [adk/handler.go:139-166]().

Sources: [adk/handler.go:87-166]()

---

## Streaming Execution and Agent Events

Streaming execution relies on `AsyncGenerator` to push `TypedAgentEvent[M]` objects into an `AsyncIterator` [adk/chatmodel.go:45-50](). These events carry message chunks, token usage, tool call states, and completion errors.

Sources: [adk/chatmodel.go:45-56](), [adk/interface.go:224-239]()

---

## Interrupts and Resumption

`ChatModelAgent` supports checkpoint-based interruption and resumption [adk/chatmodel.go:1022-1074]() using `ChatModelAgentResumeData`:

```go
type ChatModelAgentResumeData struct {
    HistoryModifier func(ctx context.Context, history []Message) []Message
    StateModifier   func(ctx context.Context, state *ChatModelAgentState) error
}
```

The `Resume` method restores the persisted state and applies any registered `HistoryModifier` or `StateModifier` before continuing execution [adk/chatmodel.go:1022-1074]().

Sources: [adk/chatmodel.go:248-251](), [adk/chatmodel.go:1022-1074]()

---

# Page: Agent Middleware and Configuration

# Agent Middleware and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/callback.go](adk/callback.go)
- [adk/chatmodel.go](adk/chatmodel.go)
- [adk/handler.go](adk/handler.go)
- [adk/handler_test.go](adk/handler_test.go)
- [adk/instruction.go](adk/instruction.go)
- [adk/react.go](adk/react.go)
- [adk/wrappers.go](adk/wrappers.go)
- [adk/wrappers_test.go](adk/wrappers_test.go)
- [compose/agentic_tools_node.go](compose/agentic_tools_node.go)
- [compose/agentic_tools_node_test.go](compose/agentic_tools_node_test.go)

</details>



This page documents the middleware system for `ChatModelAgent` and its typed variant, which enables customization of agent behavior through hooks, instruction transformations, run-local values, and tool/model wrapping. It covers the `AgentMiddleware` struct, the interface-based `ChatModelAgentMiddleware`, state modification hooks, instruction handling, run-local values, and event emission.

For information about the basic ChatModelAgent structure and ReAct pattern, see [6.1 ChatModelAgent and ReAct Pattern](). For agent-specific run options, see [6.7 Agent Runner and Options]().

---

## 1. AgentMiddleware and ChatModelAgentMiddleware

Eino provides two approaches for implementing agent middleware:
1. **Struct-based `AgentMiddleware`**: Maintained primarily for backward compatibility and simple static additions (such as additional instructions and tools) [adk/handler.go:131-134]().
2. **Interface-based `ChatModelAgentMiddleware`**: Recommended for complex extensibility, context propagation, and fine-grained interception [adk/handler.go:124-130]().

### Struct-based AgentMiddleware
The `AgentMiddleware` struct provides fixed fields for static enhancements and lifecycle callbacks [adk/chatmodel.go:175-195]().

```mermaid
graph TB
    subgraph "AgentMiddleware_Definition [adk/chatmodel.go]"
        AI["AdditionalInstruction"]
        AT["AdditionalTools"]
        BCM["BeforeChatModel"]
        ACM["AfterChatModel"]
        WTC["WrapToolCall"]
    end
    
    subgraph "Execution_System [adk/chatmodel.go]"
        Config["ChatModelAgentConfig"]
        Agent["TypedChatModelAgent"]
    end
    
    Config --> Agent
    AI --> Agent
    AT --> Agent
    BCM --> Agent
    ACM --> Agent
    WTC --> Agent
```
Sources: [adk/chatmodel.go:175-195]()

### Interface-based ChatModelAgentMiddleware
The `ChatModelAgentMiddleware` interface allows for stateful components, error handling with context propagation, and dynamic modifications [adk/handler.go:124-139]().

```go
type ChatModelAgentMiddleware[M MessageType] interface {
    BeforeAgent(ctx context.Context, runCtx *ChatModelAgentContext) (context.Context, *ChatModelAgentContext, error)
    BeforeModelRewriteState(ctx context.Context, state *ChatModelAgentState, mc *ModelContext) (context.Context, *ChatModelAgentState, error)
    AfterModelRewriteState(ctx context.Context, state *ChatModelAgentState, mc *ModelContext) (context.Context, *ChatModelAgentState, error)
    WrapInvokableToolCall(ctx context.Context, endpoint InvokableToolCallEndpoint, tCtx *ToolContext) (InvokableToolCallEndpoint, error)
    WrapStreamableToolCall(ctx context.Context, endpoint StreamableToolCallEndpoint, tCtx *ToolContext) (StreamableToolCallEndpoint, error)
    WrapModel(ctx context.Context, m model.BaseChatModel, mc *ModelContext) (model.BaseChatModel, error)
}
```

Sources: [adk/handler.go:110-139]()

---

## 2. Middleware Hooks and Lifecycle

Middleware hooks execute at distinct stages of an agent turn loop:

1. **`BeforeAgent`**: Fires at the start of an agent run, allowing inspection and modification of `ChatModelAgentContext` (including `Instruction`, `Tools`, and `ReturnDirectly` mappings) [adk/handler.go:87-108]().
2. **`BeforeModelRewriteState`**: Intercepts state right before submitting messages to the underlying chat model, enabling history trimming or dynamic `ToolInfos` adjustments [adk/react.go:39-42]().
3. **`AfterModelRewriteState`**: Fires after the model returns its response, prior to tool execution or final output handling [adk/handler.go:106-113]().
4. **`WrapToolCall` / `WrapInvokableToolCall`**: Wraps individual tool execution endpoints to log inputs, modify arguments, or handle errors [adk/handler.go:32-48]().

```mermaid
sequenceDiagram
    participant Runner as AgentRunner [adk/chatmodel.go]
    participant Hook1 as BeforeAgent [adk/handler.go]
    participant Hook2 as BeforeModelRewriteState [adk/handler.go]
    participant Model as ChatModel [components/model]
    participant Hook3 as AfterModelRewriteState [adk/handler.go]

    Runner->>Hook1: "BeforeAgent(ctx, runCtx)"
    Hook1-->>Runner: "Updated runCtx"
    Runner->>Hook2: "BeforeModelRewriteState(ctx, state, mc)"
    Hook2-->>Runner: "Updated state"
    Runner->>Model: "Generate/Stream model output"
    Model-->>Runner: "Model response message"
    Runner->>Hook3: "AfterModelRewriteState(ctx, state, mc)"
    Hook3-->>Runner: "Final state"
```
Sources: [adk/handler.go:87-113](), [adk/react.go:35-46]()

---

## 3. Instruction Handling and `GenModelInput`

The agent instruction serves as the primary system prompt guiding model behavior. The framework manages instructions via `ChatModelAgentContext` and converts them to model inputs using `GenModelInput` [adk/chatmodel.go:158-166]().

### Instruction Construction Flow
1. **Base Instruction**: Defined in `ChatModelAgentConfig.Instruction` [adk/chatmodel.go:167-172]().
2. **Middleware Accumulation**: `BeforeAgent` hooks append or rewrite `runCtx.Instruction` dynamically [adk/handler.go:87-93]().
3. **Template Formatting**: The finalized instruction is passed to `GenModelInput`, which handles variable substitution (e.g., using `prompt.ChatTemplate` with `FString`) if session values are present [adk/chatmodel.go:167-180]().

```go
func defaultGenModelInput(ctx context.Context, instruction string, input *AgentInput) ([]Message, error) {
    msgs := make([]Message, 0, len(input.Messages)+1)
    if instruction != "" {
        sp := schema.SystemMessage(instruction)
        vs := GetSessionValues(ctx)
        if len(vs) > 0 {
            ct := prompt.FromMessages(schema.FString, sp)
            ms, err := ct.Format(ctx, vs)
            // ...
        }
    }
    // ...
}
```
Sources: [adk/chatmodel.go:158-180]()

---

## 4. Run-Local Values and Context Management

During execution, agents maintain run-local values and execution states via context injection.

- **`typedChatModelAgentExecCtx`**: Manages runtime metadata such as the active generator for streaming events, immediate cancellation signals, and execution flags [adk/chatmodel.go:45-59]().
- **Session Values**: Retrieved via `GetSessionValues(ctx)`, allowing middleware and templates to access scoped parameters across turns without mutating global configurations [adk/chatmodel.go:173-173]().

```mermaid
graph LR
    subgraph "Context_Propagation [adk/chatmodel.go]"
        Ctx["context.Context"] --> ExecCtx["typedChatModelAgentExecCtx"]
        Ctx --> SessionVals["SessionValues (GetSessionValues)"]
        ExecCtx --> Gen["AsyncGenerator Events"]
        ExecCtx --> Cancel["cancelContext"]
    end
```
Sources: [adk/chatmodel.go:45-84](), [adk/chatmodel.go:173-173]()

---

## 5. Tool Call and Model Wrappers

Middleware can decorate both model calls and tool invocations:

- **Model Wrappers (`WrapModel`)**: Intercepts the `model.BaseChatModel` instantiation to inject retry logic, failover handlers, or custom telemetry decorators [adk/handler.go:135-142]().
- **Tool Wrappers (`WrapInvokableToolCall`, `WrapStreamableToolCall`)**: Wraps `InvokableToolCallEndpoint` and `StreamableToolCallEndpoint` signatures to intercept tool execution arguments and results [adk/handler.go:32-42]().

```mermaid
graph TB
    subgraph "Tool_Wrapper_Chain [adk/handler.go]"
        Client["Agent Tool Execution"] --> MW1["Outer Middleware WrapInvokableToolCall"]
        MW1 --> MW2["Inner Middleware WrapInvokableToolCall"]
        MW2 --> Endpoint["InvokableToolCallEndpoint"]
    end
```
Sources: [adk/handler.go:32-48](), [adk/handler.go:135-142]()

---

## 6. Custom Event Emission

Middleware hooks and custom tools can emit real-time events to the agent's output stream using `SendEvent`. This relies on the execution context generator:

```mermaid
sequenceDiagram
    participant MW as Middleware Hook
    participant SE as SendEvent(ctx, event) [adk/utils.go]
    participant EC as typedChatModelAgentExecCtx [adk/chatmodel.go]
    participant Gen as AsyncGenerator [adk/utils.go]

    MW->>SE: "SendEvent(ctx, event)"
    SE->>EC: "getTypedChatModelAgentExecCtx(ctx)"
    EC->>Gen: "generator.trySend(event)"
```
Sources: [adk/chatmodel.go:45-69](), [adk/utils.go:31-56]()

---

# Page: Agent Interrupts and Resumption

# Agent Interrupts and Resumption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/chatmodel.go](adk/chatmodel.go)
- [adk/handler.go](adk/handler.go)
- [adk/handler_test.go](adk/handler_test.go)
- [adk/interrupt.go](adk/interrupt.go)
- [adk/interrupt_test.go](adk/interrupt_test.go)
- [adk/react.go](adk/react.go)
- [adk/react_test.go](adk/react_test.go)

</details>



This document describes the interrupt and resumption mechanism for `ChatModelAgent` in the Eino Agent Development Kit (ADK). This system enables agents to pause execution mid-run, persist their state, and resume from the exact same point later. The mechanism supports both simple and nested agent scenarios, including tool-level interrupts and state modification upon resumption.

## Purpose and Scope

This page covers:
- How `ChatModelAgent` detects and handles interrupts during execution [adk/chatmodel.go:1-40]().
- The role of `ChatModelAgentInterruptInfo` and `ChatModelAgentResumeData` [adk/chatmodel.go:736-755]().
- Implementation of the `Resume` method and state restoration [adk/interrupt.go:31-45]().
- State modification via `HistoryModifier` and `StateModifier` [adk/chatmodel.go:91-94]().
- Checkpoint-based resumption, including support for nested graph interrupts and legacy version compatibility [adk/react.go:67-104]().

Sources: [adk/chatmodel.go:1-40](), [adk/interrupt.go:31-56]()

## Interrupt and Resume Data Structures

The ADK defines specific structures to manage the data flow during an interruption and subsequent resumption.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User Prompt or Interrupted Action"] --> AgentExecution["Agent Execution Flow"]
    end

    subgraph "Code Entity Space"
        AgentExecution --> StatefulInterrupt["adk.StatefulInterrupt()"]
        StatefulInterrupt --> InterruptInfo["adk.InterruptInfo"]
        InterruptInfo --> ChatModelAgentInterruptInfo["adk.ChatModelAgentInterruptInfo"]
        ChatModelAgentInterruptInfo --> ResumeData["adk.ChatModelAgentResumeData"]
    end
```
**Diagram: Natural Language to Code Mapping for Interrupt Structures**  
Sources: [adk/chatmodel.go:736-741](), [adk/interrupt.go:119-126]()

### ChatModelAgentInterruptInfo
When a `ChatModelAgent` is interrupted, it emits an `AgentEvent` containing `ChatModelAgentInterruptInfo`. This structure holds the user-facing interrupt details and the serialized binary state required for resumption.

| Field | Type | Description |
|:---|:---|:---|
| `Info` | `any` | User-defined information describing the reason for the interrupt. |
| `Data` | `[]byte` | The serialized `State` of the agent at the time of interruption. |

Sources: [adk/chatmodel.go:736-741](), [adk/chatmodel.go:552-554]()

### ChatModelAgentResumeData
To resume an agent with modified behavior or history, the caller provides `ChatModelAgentResumeData` to the `Resume` method.

| Field | Type | Description |
|:---|:---|:---|
| `HistoryModifier` | `func(context.Context, []Message) []Message` | A function to transform the conversation history before execution continues. |

Sources: [adk/chatmodel.go:749-755]()

## The Resume Mechanism

The `Resume` method is the primary entry point for continuing an interrupted execution. It restores the agent's internal `State` from the provided checkpoint data and optionally applies modifications.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NLResume["User Approves and Resumes Task"] --> NLProcess["Continue Execution Loop"]
    end

    subgraph "Code Entity Space"
        NLResume --> ResumeCall["ResumableAgent.Resume()"]
        ResumeCall --> ResumeInfoStruct["adk.ResumeInfo"]
        ResumeInfoStruct --> RestoreState["RestoreState via Gob Decoder"]
        RestoreState --> ApplyModifier["HistoryModifier and StateModifier"]
        ApplyModifier --> RunGraph["reactGraph.Invoke or Stream"]
    end
```
**Diagram: Resume and State Modification Execution Flow**  
Sources: [adk/chatmodel.go:943-995](), [adk/react.go:35-57]()

### Resume Process Flow
- **`ResumeInfo` Struct**: Holds metadata including `EnableStreaming`, `WasInterrupted`, `InterruptState`, `IsResumeTarget`, and `ResumeData` [adk/interrupt.go:31-45]().
- **State Restoration**: The execution engine decodes the binary checkpoint state and reconstructs the agent's internal struct [adk/react.go:35-64]().
- **Re-Execution**: The graph resumes execution from the exact interrupted node using the restored state [adk/chatmodel.go:943-995]().

Sources: [adk/chatmodel.go:943-995](), [adk/react.go:35-57]()

### State Modification Implementation
When `HistoryModifier` is provided via `ChatModelAgentResumeData`, the agent uses `compose.WithStateModifier` to inject a callback into the graph execution. This callback casts the generic graph state to `*adk.typedState[M]` and applies the transformation to the `Messages` slice before the ReAct loop resumes [adk/chatmodel.go:959-976]().

Sources: [adk/chatmodel.go:959-976](), [adk/react.go:35-57]()

## Nested Graph Interrupts

Eino supports complex hierarchies where an agent may call another agent as a tool. When a nested agent interrupts, the signal must propagate up to the root caller.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLUser["Please invoke sub-agent tool"] --> NLParent["Parent Agent"]
        NLParent --> NLSubAgent["Nested Sub-Agent"]
    end

    subgraph "Code Entity Space"
        NLParent --> ParentAgent["adk.TypedChatModelAgent"]
        ParentAgent --> SubAgentTool["adk.ToolsConfig"]
        SubAgentTool --> ChildAgent["adk.TypedChatModelAgent Sub-Agent"]
        ChildAgent --> InternalInterrupt["core.Interrupt()"]
        InternalInterrupt --> CompositeInterrupt["adk.CompositeInterrupt()"]
        CompositeInterrupt --> AppendAddressSegment["adk.AppendAddressSegment()"]
    end
```
**Diagram: Nested Agent Interrupt Propagation to Address Segments**  
Sources: [adk/interrupt.go:129-159](), [adk/interrupt.go:176-179]()

### Composite Interrupts
The `CompositeInterrupt` function is used to wrap interrupts from sub-agents. It combines the `InterruptSignal` from the child with the parent's own state and context [adk/interrupt.go:129-159]().

- **Address Tracking**: Each interrupt context includes an `Address` (a slice of `AddressSegment`) that identifies exactly which agent or tool in the hierarchy triggered the interrupt [adk/interrupt.go:164-173]().
- **Root Cause**: The framework identifies the root cause interrupt in the chain, allowing callers to distinguish between the primary reason for pausing and the propagation path [adk/interrupt_test.go:118-121]().

Sources: [adk/interrupt.go:120-144](), [adk/interrupt.go:146-156](), [adk/interrupt_test.go:133-155]()

## Checkpoint Compatibility and Migration

As the ADK evolves, the internal structure of the `State` object may change. Eino maintains backward compatibility for checkpoints created with older versions (e.g., v0.7.x to v0.8.x).

### Legacy State Handling
The `adk/react.go` file includes mechanisms to decode legacy gob-encoded states:
- **Type Aliasing**: `stateV080` is used to decode checkpoints from versions 0.8.0-0.8.3 [adk/react.go:192-197]().
- **Byte Patching**: The `preprocessADKCheckpoint` function identifies legacy gob type names like `stateGobNameV07` and patches them in-memory to current compatible types like `stateGobNameV080` [adk/interrupt_test.go:51-63]().
- **Registration**: Multiple names are registered via `schema.RegisterName` to ensure the `gob` decoder can map wire names to correct local structs [adk/react.go:89-94]().

Sources: [adk/react.go:67-104](), [adk/react.go:198-208](), [adk/interrupt_test.go:41-60]()

## Tool-Level Resumption

Interrupts often occur during tool execution (e.g., requiring human approval for a database write).

### Stateful Tool Interrupts
Tools can use `adk.StatefulInterrupt` to save their own internal state. When the agent resumes, this state is retrieved via `ResumeInfo.InterruptState` [adk/interrupt.go:42]().

- **ChatModelAgent Integration**: The agent's `State` tracks `ToolGenActions` (keyed by `ToolCallID`). These actions are managed via `setToolGenAction` and `popToolGenAction` when the tool resumes [adk/react.go:135-149]().
- **ReturnDirectly**: If a tool is configured with `ReturnDirectly` in `ToolsConfig`, the agent terminates the ReAct loop and returns the tool's output as the final agent result immediately after execution [adk/chatmodel.go:139-142]().

Sources: [adk/react.go:131-149](), [adk/chatmodel.go:136-156]()

### Key Resumption Functions

| Function | Role | Source |
|:---|:---|:---|
| `adk.Interrupt` | Creates a basic interrupt event without state. | [adk/interrupt.go:88-90]() |
| `adk.StatefulInterrupt` | Creates an interrupt event and serializes a state object. | [adk/interrupt.go:119-125]() |
| `adk.AppendAddressSegment` | Adds context to the hierarchical address of the interrupt. | [adk/interrupt.go:175-178]() |

Sources: [adk/interrupt.go:19-181]()

---

# Page: DeepAgent Multi-Agent Orchestration

# DeepAgent Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/prebuilt/deep/checkpoint_compat_resume_test.go](adk/prebuilt/deep/checkpoint_compat_resume_test.go)
- [adk/prebuilt/deep/deep.go](adk/prebuilt/deep/deep.go)
- [adk/prebuilt/deep/deep_test.go](adk/prebuilt/deep/deep_test.go)
- [adk/prebuilt/deep/prompt.go](adk/prebuilt/deep/prompt.go)
- [adk/prebuilt/deep/task_tool.go](adk/prebuilt/deep/task_tool.go)
- [adk/prebuilt/deep/task_tool_test.go](adk/prebuilt/deep/task_tool_test.go)
- [adk/prebuilt/deep/testdata/_gen/generate_test.go](adk/prebuilt/deep/testdata/_gen/generate_test.go)
- [adk/prebuilt/deep/testdata/checkpoint_data_v0.7.37.bin](adk/prebuilt/deep/testdata/checkpoint_data_v0.7.37.bin)
- [adk/prebuilt/deep/testdata/checkpoint_data_v0.8.2.bin](adk/prebuilt/deep/testdata/checkpoint_data_v0.8.2.bin)
- [adk/prebuilt/deep/testdata/checkpoint_data_v0.8.3.bin](adk/prebuilt/deep/testdata/checkpoint_data_v0.8.3.bin)
- [adk/prebuilt/deep/testdata/checkpoint_data_v0.8.4.bin](adk/prebuilt/deep/testdata/checkpoint_data_v0.8.4.bin)
- [adk/prebuilt/deep/types.go](adk/prebuilt/deep/types.go)

</details>



This document covers the **DeepAgent** system (`adk/prebuilt/deep`), a prebuilt multi-agent orchestration implementation that enables hierarchical agent structures by wrapping sub-agents as tools. DeepAgent delegates complex tasks to specialized agents while maintaining centralized coordination and shared state.

For basic ChatModelAgent implementation and the ReAct pattern, see [ChatModelAgent and ReAct Pattern](#6.1). For explicit ReAct graph implementations, see [ReAct Agent (flow/agent)](#6.5). For the supervisor pattern with specialist delegation, see [MultiAgent Host and Supervisor](#6.6).

Sources: `[adk/prebuilt/deep/deep.go:17-18]()`

## Overview and Purpose

DeepAgent provides a high-level abstraction for building multi-agent systems where a coordinator agent can delegate tasks to specialized sub-agents. Unlike simple tool-calling agents, DeepAgent treats entire agents as invokable tools through a **task tool** mechanism, enabling complex hierarchical orchestration patterns.

Key capabilities:
- **Sub-agent Delegation**: Wraps arbitrary `adk.TypedAgent` instances as tools that can be invoked by the coordinator via the `task` tool `[adk/prebuilt/deep/task_tool.go:114-121]()`.
- **Session Value Sharing**: Automatically propagates session context across agent boundaries `[adk/prebuilt/deep/deep_test.go:153-198]()`.
- **Built-in Task Management**: Includes a `write_todos` tool for task planning and tracking, which can be disabled via configuration `[adk/prebuilt/deep/deep.go:79-80]()`.
- **Typed Message Support**: Supports both standard `*schema.Message` and agentic `*schema.AgenticMessage` through Go generics (`TypedConfig[M]`) `[adk/prebuilt/deep/deep.go:40-44]()`.
- **Filesystem & Shell Integration**: Optional registration of filesystem and shell execution tools (`read_file`, `write_file`, `edit_file`, `glob`, `grep`, and `execute`) `[adk/prebuilt/deep/deep.go:66-77]()`.

### Code Entity Association: Orchestration Logic

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Coord["Coordinator Agent"]
        SubDelegation["Sub-Agent Delegation"]
        TaskPlanning["Task Planning"]
        SharedState["Shared State"]
    end

    subgraph "Code_Entity_Space"
        NewAgent["deep.NewTyped() / deep.New()"]
        ConfigStruct["deep.TypedConfig[M]"]
        TaskTool["deep.typedTaskTool struct"]
        WriteTodos["write_todos tool middleware"]
        SessionTodos["deep.SessionKeyTodos constant"]
    end

    Coord --- NewAgent
    SubDelegation --- TaskTool
    TaskPlanning --- WriteTodos
    SharedState --- SessionTodos
    ConfigStruct --- NewAgent
```
Sources: `[adk/prebuilt/deep/deep.go:44-108]()`, `[adk/prebuilt/deep/task_tool.go:126-149]()`, `[adk/prebuilt/deep/types.go:27-34]()`

## Configuration Structure

DeepAgent is configured through the `deep.TypedConfig[M]` struct, which extends the basic agent configuration with multi-agent orchestration features.

### Core Configuration Fields

| Field | Type | Purpose |
|-------|------|---------|
| `Name` | `string` | Identifier for the DeepAgent instance `[adk/prebuilt/deep/deep.go:46-46]()`. |
| `ChatModel` | `model.BaseModel[M]` | LLM for reasoning. Must support `model.WithTools` call option `[adk/prebuilt/deep/deep.go:50-53]()`. |
| `SubAgents` | `[]adk.TypedAgent[M]` | Specialized agents available for delegation via the `task` tool `[adk/prebuilt/deep/deep.go:58-60]()`. |
| `Backend` | `filesystem.Backend` | Enables filesystem tools (`read_file`, `write_file`, `edit_file`, `glob`, `grep`) `[adk/prebuilt/deep/deep.go:66-69]()`. |
| `Shell` | `filesystem.Shell` | Enables `execute` tool for shell commands `[adk/prebuilt/deep/deep.go:70-73]()`. |
| `WithoutGeneralSubAgent` | `bool` | Disables the default general-purpose subagent `[adk/prebuilt/deep/deep.go:81-82]()`. |
| `TaskToolDescriptionGenerator` | `func` | Customizes the `task` tool description based on available subagents `[adk/prebuilt/deep/deep.go:83-85]()`. |
| `OutputKey` | `string` | If set, stores the final response in the session under this key `[adk/prebuilt/deep/deep.go:105-107]()`. |

Sources: `[adk/prebuilt/deep/deep.go:44-108]()`

## Creation and Initialization

DeepAgent is created through `deep.NewTyped[M]()` (or the `*schema.Message` alias `deep.New()`), which initializes built-in tools, creates the orchestration `task` tool, and returns a configured `adk.TypedChatModelAgent` `[adk/prebuilt/deep/deep.go:116-166]()`.

### Initialization Flow

```mermaid
graph TD
    Start["deep.NewTyped(ctx, cfg)"] --> BuildMiddlewares["buildTypedBuiltinAgentMiddlewares()"]
    BuildMiddlewares --> CheckTodos["Add write_todos tool if !cfg.WithoutWriteTodos"]
    BuildMiddlewares --> CheckFS["Add filesystem/shell tools if Backend/Shell set"]
    CheckFS --> TaskToolCheck{"SubAgents exist or !cfg.WithoutGeneralSubAgent?"}
    TaskToolCheck -- Yes --> NewTaskTool["typedTaskToolMiddleware()"]
    TaskToolCheck -- No --> CreateBase["adk.NewTypedChatModelAgent()"]
    NewTaskTool --> CreateBase
    CreateBase --> End["Return TypedResumableAgent[M]"]
```
Sources: `[adk/prebuilt/deep/deep.go:113-166]()`, `[adk/prebuilt/deep/deep.go:177-187]()`

## Task Tool: Sub-Agent Delegation

The `task` tool is the core mechanism for hierarchical orchestration. It allows the coordinator to launch short-lived sub-agents that handle isolated tasks autonomously `[adk/prebuilt/deep/prompt.go:28-40]()`.

### Task Tool Implementation

The `typedTaskTool[M]` struct manages a map of `InvokableTool` instances, where each tool is a wrapped `adk.TypedAgent` created via `adk.NewTypedAgentTool` `[adk/prebuilt/deep/task_tool.go:126]()`.

- **Name**: `task` `[adk/prebuilt/deep/types.go:27-30]()`
- **Arguments**: `subagent_type` (the identifier of the subagent) and `description` (the task instructions) `[adk/prebuilt/deep/task_tool.go:151-154]()`.
- **Execution**: `InvokableRun` unmarshals the JSON arguments, locates the subagent in the internal map, and executes it using the provided description as the request `[adk/prebuilt/deep/task_tool.go:156-175]()`.

### Task Tool Description Generator

The `TaskToolDescriptionGenerator` allows users to customize how sub-agents are described to the coordinator LLM. The `typedDefaultTaskToolDescription` iterates through available agents and formats their names and descriptions into a prompt using the `taskToolDescription` template `[adk/prebuilt/deep/task_tool.go:177-191]()`.

Sources: `[adk/prebuilt/deep/task_tool.go:126-191]()`

## Built-in Tools and Middlewares

DeepAgent includes specialized tools to assist in complex orchestration and task tracking.

### write_todos Tool

The `write_todos` tool allows the agent to maintain a persistent list of tasks throughout the session.
- **Data Structure**: A `TODO` struct containing `Content`, `ActiveForm`, and `Status` (`pending`, `in_progress`, `completed`) `[adk/prebuilt/deep/deep.go:36-38]()`.
- **Session Storage**: It stores the todo list in the session context using the key `deep_agent_session_key_todos` `[adk/prebuilt/deep/types.go:32-34]()`.

### Filesystem and Shell Middlewares

When a `Backend`, `Shell`, or `StreamingShell` is provided in the configuration, DeepAgent automatically registers filesystem middlewares. This provides tools like `read_file`, `write_file`, `edit_file`, `glob`, `grep`, and `execute` for shell commands `[adk/prebuilt/deep/deep.go:66-77]()`.

Sources: `[adk/prebuilt/deep/deep.go:36-80]()`, `[adk/prebuilt/deep/types.go:32-34]()`

## Session Value and State Sharing

DeepAgent ensures that state is preserved across agent boundaries through session value sharing.

### Session Sharing Mechanism

Sub-agents invoked via the `task` tool share the same context as the parent. Values set in the parent's session (via `adk.WithSessionValues`) are accessible to sub-agents via session value lookup mechanisms `[adk/prebuilt/deep/deep_test.go:153-198]()`.

```mermaid
sequenceDiagram
    participant P as Parent_DeepAgent
    participant T as Task_Tool_typedTaskTool
    participant S as SubAgent_TypedAgent
    
    P->>T: "InvokableRun(subagent_type, description)"
    Note over T: Context includes session values
    T->>S: "Run(ctx, input)"
    S->>S: "GetSessionValue(ctx, parent_key)"
    S-->>T: "Return Result"
    T-->>P: "Return Tool Result"
```
Sources: `[adk/prebuilt/deep/deep_test.go:153-198]()`

## Hierarchical Agent Structures and Checkpoint Compatibility

DeepAgent supports complex hierarchies, including nesting other prebuilt agents or custom `adk.Agent` implementations.

### Resumption and Checkpointing

DeepAgent supports stateful resumption across hierarchical boundaries. It can resume from checkpoints even if the interruption occurred deep within a sub-agent's tool call `[adk/prebuilt/deep/checkpoint_compat_resume_test.go:89-168]()`.

- **Checkpoint Compatibility Testdata**: DeepAgent maintains test fixtures and compatibility tests for checkpoints generated by different Eino versions (e.g., `v0.7.37`, `v0.8.2`, `v0.8.3`, `v0.8.4`), verified in `checkpoint_compat_resume_test.go` and stored under `testdata/` `[adk/prebuilt/deep/checkpoint_compat_resume_test.go:170-203]()`.
- **Nested Interrupts**: If a sub-agent is interrupted (e.g., requiring human approval for a tool), the entire hierarchy can be resumed from the `CheckPointStore` `[adk/prebuilt/deep/testdata/_gen/generate_test.go:92-176]()`.

Sources: `[adk/prebuilt/deep/checkpoint_compat_resume_test.go:89-203]()`, `[adk/prebuilt/deep/testdata/_gen/generate_test.go:92-176]()`

---

# Page: ReAct Agent (flow/agent)

# ReAct Agent (flow/agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/model/interface.go](components/model/interface.go)
- [flow/agent/multiagent/host/callback.go](flow/agent/multiagent/host/callback.go)
- [flow/agent/multiagent/host/compose.go](flow/agent/multiagent/host/compose.go)
- [flow/agent/multiagent/host/compose_test.go](flow/agent/multiagent/host/compose_test.go)
- [flow/agent/multiagent/host/types.go](flow/agent/multiagent/host/types.go)
- [flow/agent/react/option.go](flow/agent/react/option.go)
- [flow/agent/react/option_test.go](flow/agent/react/option_test.go)
- [flow/agent/react/react.go](flow/agent/react/react.go)
- [flow/agent/react/react_test.go](flow/agent/react/react_test.go)
- [flow/agent/utils.go](flow/agent/utils.go)

</details>



## Purpose and Scope
The Flow ReAct Agent (`flow/agent/react`) provides an explicit, graph-based implementation of the ReAct (Reasoning and Acting) pattern. Unlike ADK's `ChatModelAgent` which abstracts the ReAct loop behind a runner interface, this implementation exposes the full `compose.Graph` structure, giving developers direct control over node configuration, branching logic, and state management.

**Key Characteristics:**
- **Explicit Graph Construction**: Users can inspect and modify the underlying graph structure via `ExportGraph()` [flow/agent/react/react.go:489-491]().
- **Lightweight Interface**: Simple `Generate()` and `Stream()` methods without event streaming overhead [flow/agent/react/react.go:479-487]().
- **Direct Control**: Access to pre/post handlers, branch conditions, and state transformations [flow/agent/react/react.go:284-444]().
- **Graph Composability**: Easily embed the agent as a node in larger workflows [flow/agent/react/react.go:358-362]().

This implementation is suitable for developers who want to understand and customize the ReAct loop internals or compose agents with other graph operations.

Sources: [flow/agent/react/react.go:19-27](), [flow/agent/react/react.go:261-277](), [flow/agent/react/react.go:489-492]()

## Architecture Overview
The Flow ReAct Agent constructs an explicit `compose.Graph` with cyclic edges to implement the ReAct loop. The graph structure is visible and modifiable, exposing the complete execution flow from construction to runtime.

### High-Level Graph Structure

```mermaid
graph TB
    subgraph "Construction Phase"
        Config["AgentConfig<br/>ToolCallingModel<br/>ToolsConfig<br/>MessageModifier"]
        NewAgent["react.NewAgent(ctx, config)"]
        GraphBuilder["compose.NewGraph<br/>[]*Message → *Message"]
        
        Config --> NewAgent
        NewAgent --> GraphBuilder
    end
    
    subgraph "Graph Topology"
        START["START"]
        ChatModelNode["nodeKeyModel='chat'<br/>AddChatModelNode<br/>WithStatePreHandler"]
        ToolsNode["nodeKeyTools='tools'<br/>WithStatePreHandler"]
        DirectReturnNode["nodeKeyDirectReturn='direct_return'<br/>AddLambdaNode<br/>directReturn lambda"]
        END["END"]
        
        START --> ChatModelNode
        ChatModelNode -->|"StreamGraphBranch<br/>modelPostBranchCondition"| ToolsNode
        ChatModelNode -->|"no tool calls"| END
        ToolsNode -->|"StreamGraphBranch<br/>ReturnDirectlyToolCallID set"| DirectReturnNode
        ToolsNode -->|"continue loop"| ChatModelNode
        DirectReturnNode --> END
    end
    
    subgraph "Compiled Execution"
        CompileGraph["graph.Compile(ctx, opts...)"]
        Runnable["composableRunnable"]
        AgentStruct["react.Agent<br/>.runnable<br/>.graph<br/>.graphAddNodeOpts"]
        
        GraphBuilder --> CompileGraph
        CompileGraph --> Runnable
        Runnable --> AgentStruct
        AgentStruct -->|"Generate(ctx, msgs, opts)"| Invoke
        AgentStruct -->|"Stream(ctx, msgs, opts)"| Stream
        
        Invoke["Invoke Mode"]
        Stream["Stream Mode"]
    end
    
    subgraph "State Management"
        StateStruct["state struct<br/>Messages []*Message<br/>ReturnDirectlyToolCallID string"]
        Accumulate["Accumulated across cycles"]
        
        StateStruct --> Accumulate
        Accumulate -.feeds into.-> ChatModelNode
        ChatModelNode -.updates.-> StateStruct
        ToolsNode -.updates.-> StateStruct
    end
```

**Key Graph Components:**
- **Node Keys**: `nodeKeyModel="chat"`, `nodeKeyTools="tools"`, `nodeKeyDirectReturn="direct_return"` [flow/agent/react/react.go:127-130](), [flow/agent/react/react.go:273-277]().
- **Branch Functions**: `modelPostBranchCondition` [flow/agent/react/react.go:375-384](), `directReturn` lambda [flow/agent/react/react.go:400-420]().
- **State PreHandlers**: `modelPreHandle` [flow/agent/react/react.go:333-347](), `toolsNodePreHandle` [flow/agent/react/react.go:357-364]().
- **Compilation Options**: `WithMaxRunSteps(MaxStep)`, `WithNodeTriggerMode(AnyPredecessor)` [flow/agent/react/react.go:386]().

Sources: [flow/agent/react/react.go:284-396](), [flow/agent/react/react.go:127-130](), [flow/agent/react/react.go:273-277]()

## Configuration

### AgentConfig Structure
The `AgentConfig` struct defines all parameters for constructing a ReAct agent:

| Field | Type | Purpose |
|-------|------|---------|
| `ToolCallingModel` | `model.ToolCallingChatModel` | Recommended: Chat model with safe tool binding [flow/agent/react/react.go:139](). |
| `Model` | `model.ChatModel` | Deprecated: Legacy model interface with in-place BindTools [flow/agent/react/react.go:142](). |
| `ToolsConfig` | `compose.ToolsNodeConfig` | Configuration for the tools node (tools, middlewares, etc.) [flow/agent/react/react.go:145](). |
| `MessageModifier` | `MessageModifier` | Modifies input messages before each model call [flow/agent/react/react.go:149](). |
| `MessageRewriter` | `MessageModifier` | Modifies accumulated state messages before model call [flow/agent/react/react.go:156](). |
| `MaxStep` | `int` | Maximum number of graph execution steps (default: 12) [flow/agent/react/react.go:160](). |
| `ToolReturnDirectly` | `map[string]struct{}` | Tools that trigger early termination [flow/agent/react/react.go:164](). |
| `StreamToolCallChecker` | `func` | Custom logic to detect tool calls in streaming output [flow/agent/react/react.go:176](). |

Sources: [flow/agent/react/react.go:136-181]()

### Modifier vs Rewriter
The distinction between `MessageModifier` and `MessageRewriter` is critical for history management:

- **MessageRewriter**: Called first, modifies the `state.Messages` directly. Changes persist across model calls. Useful for compressing history [flow/agent/react/react.go:151-154]().
- **MessageModifier**: Called second, receives a copy of messages. Changes only affect the current model call. Useful for adding transient system prompts [flow/agent/react/react.go:148-149]().
- **Execution Order**: If both are set, `MessageRewriter` is called before `MessageModifier` [flow/agent/react/react.go:155]().

Sources: [flow/agent/react/react.go:147-157](), [flow/agent/react/react.go:333-347]()

## Graph Construction Details

### Node Setup and PreHandlers
The graph nodes are registered with `compose.WithStatePreHandler` to transform inputs and manage state before node execution.

```mermaid
flowchart TB
    subgraph "Node Registration"
        AddChatModel["graph.AddChatModelNode<br/>nodeKeyModel='chat'<br/>compose.WithStatePreHandler(modelPreHandle)"]
        AddTools["graph.AddToolsNode<br/>nodeKeyTools='tools'<br/>compose.WithStatePreHandler(toolsNodePreHandle)"]
        AddDirectReturn["graph.AddLambdaNode<br/>nodeKeyDirectReturn='direct_return'<br/>compose.TransformableLambda(directReturn)"]
    end
    
    subgraph "modelPreHandle Logic"
        MH1["state.Messages = append(state.Messages, input...)"]
        MH2["if MessageRewriter != nil:<br/>state.Messages = MessageRewriter(ctx, state.Messages)"]
        MH3["if MessageModifier != nil:<br/>copy state.Messages<br/>return MessageModifier(ctx, copy)"]
        MH4["else: return state.Messages"]
        
        MH1 --> MH2 --> MH3 --> MH4
    end
    
    subgraph "toolsNodePreHandle Logic"
        TH1["if input == nil: return state.Messages[last]<br/>(for rerun interrupt resume)"]
        TH2["state.Messages = append(state.Messages, input)"]
        TH3["state.ReturnDirectlyToolCallID =<br/>getReturnDirectlyToolCallID(input, ToolReturnDirectly)"]
        TH4["return input"]
        
        TH1 --> TH2 --> TH3 --> TH4
    end
    
    subgraph "directReturn Lambda"
        DR1["Receive *StreamReader[[]*Message] from ToolsNode"]
        DR2["Convert to single *Message<br/>matching state.ReturnDirectlyToolCallID"]
        DR3["Return message or schema.ErrNoValue"]
        
        DR1 --> DR2 --> DR3
    end
    
    AddChatModel -.uses.-> MH1
    AddTools -.uses.-> TH1
    AddDirectReturn -.uses.-> DR1
```

**modelPreHandle Implementation** [flow/agent/react/react.go:333-347]():
1. Appends all input messages to `state.Messages` [flow/agent/react/react.go:334]().
2. If `MessageRewriter` is configured, it modifies state in-place [flow/agent/react/react.go:336-338]().
3. If `MessageModifier` is configured, it copies state messages and applies the modifier [flow/agent/react/react.go:340-346]().

**toolsNodePreHandle Implementation** [flow/agent/react/react.go:357-364]():
1. Handles nil input for interrupt resume by returning the last message from state [flow/agent/react/react.go:358-360]().
2. Appends assistant message (with tool calls) to state [flow/agent/react/react.go:361]().
3. Sets `state.ReturnDirectlyToolCallID` which determines if the agent should exit after this tool call [flow/agent/react/react.go:362]().

Sources: [flow/agent/react/react.go:333-347](), [flow/agent/react/react.go:357-364](), [flow/agent/react/react.go:400-420]()

### Branching Logic
Two key branches control the loop:

1. **modelPostBranchCondition** [flow/agent/react/react.go:375-384](): Uses `StreamToolCallChecker` to decide between `nodeKeyTools` or `END`. By default, it checks if the first chunk contains tool calls [flow/agent/react/react.go:176-179]().
2. **Tools Node Exit**: Determines if execution continues to `nodeKeyModel` or routes to `nodeKeyDirectReturn` based on whether `state.ReturnDirectlyToolCallID` is set [flow/agent/react/react.go:394-414]().

Sources: [flow/agent/react/react.go:375-384](), [flow/agent/react/react.go:394-414](), [flow/agent/react/react.go:176-179]()

## State Management
The agent maintains a local state throughout execution:

```go
type state struct {
	Messages                 []*schema.Message
	ReturnDirectlyToolCallID string
}
```
[flow/agent/react/react.go:56-59]()

**Serialization Registration**: The state is registered with `schema.RegisterName` using the key `_eino_react_state` to support checkpointing and persistence [flow/agent/react/react.go:61-63]().

Sources: [flow/agent/react/react.go:56-63]()

## Options and Helpers

### WithTools Helper
`WithTools` is a convenience function that configures both the chat model with tool schemas and the ToolsNode with implementations [flow/agent/react/option.go:49-91](). It performs two essential operations:
1. Extracts tool information for the chat model to understand available tools via `tl.Info(ctx)` [flow/agent/react/option.go:93-101]().
2. Registers the actual tool implementations for execution in the `ToolsNode` [flow/agent/react/option.go:105]().

```go
agentOptions, err := WithTools(ctx, myTool1, myTool2)
// Use agentOptions with Generate or Stream
```
[flow/agent/react/option.go:92-107]()

### WithMessageFuture
Allows asynchronous retrieval of all messages (including intermediate tool calls/results) produced during execution [flow/agent/react/option.go:146-150](). It utilizes a `cbHandler` and `toolResultSenders` (created via `newToolResultCollectorMiddleware`) to capture messages generated during both standard and streaming execution [flow/agent/react/react.go:65-125](), [flow/agent/react/option.go:152-185]().

- `GetMessages()`: Returns an `Iterator` for `Generate` calls [flow/agent/react/option.go:137]().
- `GetMessageStreams()`: Returns an `Iterator` for `Stream` calls [flow/agent/react/option.go:140]().

Sources: [flow/agent/react/option.go:33-107](), [flow/agent/react/option.go:146-185](), [flow/agent/react/react.go:65-125]()

## Comparison with ADK ChatModelAgent

| Feature | Flow ReAct Agent (`flow/agent/react`) | ADK ChatModelAgent (`adk`) |
| :--- | :--- | :--- |
| **Structure** | Explicit `compose.Graph` [flow/agent/react/react.go:284]() | Abstracted Runner |
| **Loop Logic** | Visible Graph Edges/Branches [flow/agent/react/react.go:390-444]() | Internal loop implementation |
| **Output** | Final `*Message` or stream [flow/agent/react/react.go:479-487]() | `AsyncIterator[AgentEvent]` |
| **State** | `state` struct in graph [flow/agent/react/react.go:56]() | `ChatModelAgentState` |
| **Extension** | Graph node composition [flow/agent/react/react.go:489-491]() | Agent middleware |

Sources: [flow/agent/react/react.go:261-277](), [flow/agent/react/react.go:489-492](), [flow/agent/react/react.go:284-444]()

---

# Page: MultiAgent Host and Supervisor

# MultiAgent Host and Supervisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/agent_tool.go](adk/agent_tool.go)
- [adk/agent_tool_test.go](adk/agent_tool_test.go)
- [adk/flow.go](adk/flow.go)
- [adk/flow_test.go](adk/flow_test.go)
- [adk/prebuilt/integration_test.go](adk/prebuilt/integration_test.go)
- [adk/prebuilt/supervisor/supervisor_test.go](adk/prebuilt/supervisor/supervisor_test.go)
- [components/tool/interrupt.go](components/tool/interrupt.go)
- [components/tool/interrupt_test.go](components/tool/interrupt_test.go)
- [flow/agent/multiagent/host/callback.go](flow/agent/multiagent/host/callback.go)
- [flow/agent/multiagent/host/compose.go](flow/agent/multiagent/host/compose.go)
- [flow/agent/multiagent/host/compose_test.go](flow/agent/multiagent/host/compose_test.go)
- [flow/agent/multiagent/host/types.go](flow/agent/multiagent/host/types.go)
- [flow/agent/react/react.go](flow/agent/react/react.go)
- [flow/agent/react/react_test.go](flow/agent/react/react_test.go)
- [flow/agent/utils.go](flow/agent/utils.go)

</details>



## Purpose and Scope
This page documents the multi-agent orchestration patterns available in the Eino framework: the **MultiAgent Host Pattern** implemented in the `flow/agent/multiagent/host` package, and the **Supervisor Pattern** implemented in the `adk/prebuilt/supervisor` package. It covers host-specialist routing, specialist configurations, summarizers, callback handling with `MultiAgentCallback` and `HandOffInfo`, agent-as-tool integration (`adk`), and supervisor-based hierarchical coordination.

---

## 1. MultiAgent Host Pattern

The host pattern coordinates a central "Host" agent and one or more domain-specific "Specialist" agents. The Host evaluates user input and decides which specialist(s) to invoke by triggering tool calls (hand-off).

### Architecture and Data Flow

```mermaid
graph TB
    subgraph "Code Entity Space: flow/agent/multiagent/host"
        UQ["User Query ([]*schema.Message)"]
        MA["MultiAgent"]
        CFG["MultiAgentConfig"]
        HostNode["Host Agent (model.BaseChatModel)"]
        SpecNode["Specialist (ChatModel / Lambda)"]
        ColNode["SpecialistsAnswersCollector (Passthrough)"]
        SumNode["Summarizer / Single Answer Node"]
        
        UQ --> MA
        MA -->|"Compile Graph"| HostNode
        HostNode -->|"Tool Call Hand-Off"| SpecNode
        SpecNode --> ColNode
        ColNode --> SumNode
    end
```
Sources: [flow/agent/multiagent/host/compose.go:49-152](), [flow/agent/multiagent/host/types.go:32-39]()

### Natural Language Space to Code Entity Space Mapping

```mermaid
graph TB
    subgraph "Natural Language & System Domain"
        NLHost["Central Routing Agent"]
        NLSpec["Specialist Domain Agent"]
        NLSum["Result Summarizer"]
    end
    
    subgraph "Code Entity Space: flow/agent/multiagent/host"
        CodeHost["Host struct / NewMultiAgent()"] --> CodeChatModel["model.ToolCallingChatModel"]
        CodeSpec["Specialist struct"] --> CodeLambda["compose.AnyLambda / ChatModel"]
        CodeSum["Summarizer struct"] --> CodeSumNode["addMultiIntentsSummarizeNode()"]
    end

    NLHost ==> CodeHost
    NLSpec ==> CodeSpec
    NLSum ==> CodeSum
```
Sources: [flow/agent/multiagent/host/compose.go:49-136](), [flow/agent/multiagent/host/types.go:75-164]()

### Core Types and Configuration

#### MultiAgent
`MultiAgent` wraps the compiled graph and exposes `Generate` and `Stream` methods for invoking the multi-agent flow [flow/agent/multiagent/host/types.go:32-51]().

```go
type MultiAgent struct {
	runnable         compose.Runnable[[]*schema.Message, *schema.Message]
	graph            *compose.Graph[[]*schema.Message, *schema.Message]
	graphAddNodeOpts []compose.GraphAddNodeOpt
}
```
Sources: [flow/agent/multiagent/host/types.go:32-39]()

#### MultiAgentConfig
Defines the parameters required to initialize a host multi-agent system [flow/agent/multiagent/host/types.go:75-102]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `Host` | `Host` | Configuration for the host routing agent |
| `Specialists` | `[]*Specialist` | List of available specialist sub-agents |
| `Name` | `string` | System identifier |
| `HostNodeName` | `string` | Graph node key for the host (default `"host"`) |
| `StreamToolCallChecker` | `func(...)` | Custom checker for detecting tool calls in streaming mode |
| `Summarizer` | `*Summarizer` | Optional summarizer for multi-specialist responses |

Sources: [flow/agent/multiagent/host/types.go:75-102]()

#### Host and Specialist
* **`Host`**: Configures either a `ToolCallingChatModel` (preferred) or a deprecated `ChatModel`, along with an optional `SystemPrompt` [flow/agent/multiagent/host/types.go:150-156]().
* **`Specialist`**: Combines `AgentMeta` (name and `IntendedUse`) with execution targets (`ChatModel`, `Invokable`, or `Streamable`) [flow/agent/multiagent/host/types.go:158-164]().

Sources: [flow/agent/multiagent/host/types.go:150-164]()

---

## 2. Hand-Off Mechanism and Callbacks

When the Host model selects a specialist, it invokes it via a generated tool call schema where the tool name corresponds to the specialist's name [flow/agent/multiagent/host/compose.go:89-98]().

### MultiAgentCallback and HandOffInfo
Monitoring hand-offs is accomplished using the `MultiAgentCallback` interface [flow/agent/multiagent/host/callback.go:30-39]().

```go
type MultiAgentCallback interface {
	OnHandOff(ctx context.Context, info *HandOffInfo) context.Context
}

type HandOffInfo struct {
	ToAgentName string
	Argument    string
}
```
Sources: [flow/agent/multiagent/host/callback.go:30-39]()

---

## 3. Agent-As-Tool Integration

The `adk` package allows wrapping any `Agent` or `TypedAgent` into a standard `tool.BaseTool` via `NewAgentTool` or `NewTypedAgentTool` [adk/agent_tool.go:93-118]().

```mermaid
graph TB
    subgraph "Code Entity Space: adk"
        Parent["Parent Agent / Runner"] -->|"NewAgentTool"| AT["agentTool / typedAgentTool"]
        AT -->|"InvokableRun"| InnerAgent["Inner Agent (adk.Agent)"]
        InnerAgent -->|"CompositeInterrupt / Events"| AT
    end
```
Sources: [adk/agent_tool.go:93-118]()

---

## 4. Supervisor Pattern (`supervisor.New`)

The supervisor pattern (`adk/prebuilt/supervisor`) coordinates a central supervisor agent and multiple sub-agents [adk/prebuilt/supervisor/supervisor_test.go:93-98]().

```mermaid
graph TB
    subgraph "Code Entity Space: adk/prebuilt/supervisor"
        Sup["Supervisor Agent"] -->|"Deterministic Transfer"| Sub1["Sub-Agent 1"]
        Sup -->|"Deterministic Transfer"| Sub2["Sub-Agent 2"]
        Sub1 -->|"Return via Tool Call"| Sup
        Sub2 -->|"Return via Tool Call"| Sup
    end
```
Sources: [adk/prebuilt/supervisor/supervisor_test.go:93-98]()

### Key Functions
* `supervisor.New(ctx, conf)`: Binds sub-agents to the supervisor with automatic deterministic return transfers [adk/prebuilt/supervisor/supervisor_test.go:93-98]().

Sources: [adk/prebuilt/supervisor/supervisor_test.go:93-98]()

---

# Page: Agent Runner and Options

# Agent Runner and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/agentic_test.go](adk/agentic_test.go)
- [adk/call_option.go](adk/call_option.go)
- [adk/deterministic_transfer.go](adk/deterministic_transfer.go)
- [adk/interface.go](adk/interface.go)
- [adk/prebuilt/supervisor/supervisor.go](adk/prebuilt/supervisor/supervisor.go)
- [adk/runctx.go](adk/runctx.go)
- [adk/runner.go](adk/runner.go)
- [adk/runner_test.go](adk/runner_test.go)
- [adk/turn_loop.go](adk/turn_loop.go)
- [adk/turn_loop_test.go](adk/turn_loop_test.go)
- [adk/utils.go](adk/utils.go)
- [adk/utils_test.go](adk/utils_test.go)
- [adk/workflow.go](adk/workflow.go)
- [adk/workflow_test.go](adk/workflow_test.go)

</details>



The `adk.Runner` (and its generic counterpart `adk.TypedRunner[M]`) provides the primary execution interface for agents, handling agent invocation, streaming output delivery, and session management [adk/runner.go:50-58](). The `AgentRunOption` system enables flexible configuration of agent execution through a type-safe option pattern that supports option routing to specific agents in multi-agent workflows [adk/call_option.go:21-48]().

This document details the `Runner` struct, execution methods (`Run`, `Query`, `Resume`, `ResumeWithParams`), the `AgentRunOption` pattern, session value management, run context initialization, deterministic transfer mechanics, `workflowAgent` execution modes, and the `flowAgent` composition hierarchy.

---

## 1. Runner Structure and Execution Methods

The `TypedRunner[M]` wraps a `TypedAgent[M]` to provide a consistent execution interface with streaming mode control and optional checkpoint persistence [adk/runner.go:55-60]().

### Runner Configuration

The `TypedRunnerConfig[M]` struct specifies all parameters required to instantiate a runner [adk/runner.go:68-73]():

| Field | Type | Purpose | Code Reference |
|-------|------|---------|----------------|
| `Agent` | `TypedAgent[M]` | The underlying agent to execute | [adk/runner.go:69]() |
| `EnableStreaming` | `bool` | Whether to enable streaming mode globally for execution | [adk/runner.go:70]() |
| `CheckPointStore` | `CheckPointStore` | Optional storage backend for checkpoint persistence and interruption recovery | [adk/runner.go:72]() |

**Diagram: Runner Architecture & Code Mapping**
```mermaid
graph TB
    subgraph "Code Entity Space [adk/runner.go]"
        TRC["TypedRunnerConfig[M]<br/>{Agent, EnableStreaming, CheckPointStore}"] -->|Passed to| NR["NewTypedRunner(conf)<br/>NewRunner(conf)"]
        NR --> TR["TypedRunner[M]<br/>{a: TypedAgent[M], enableStreaming: bool, store: CheckPointStore}"]
        
        TR --> Run["Run(ctx, messages, opts...)"]
        TR --> Query["Query(ctx, query, opts...)"]
        TR --> Resume["Resume(ctx, checkPointID, opts...)"]
        TR --> ResumeWithParams["ResumeWithParams(ctx, checkPointID, params, opts...)"]
    end
    
    subgraph "Execution Pipeline [adk/flow.go]"
        Run --> TF["typedRunnerRunImpl()<br/>toFlowAgent(ctx, a)"]
        TF --> FA["flowAgent.Run(ctx, input, opts...)"]
    end
```
Sources: [adk/runner.go:55-100](), [adk/runner.go:156-167]()

### Execution Methods

1. **`Run(ctx, messages, opts...) *AsyncIterator[*TypedAgentEvent[M]]`**: Starts a new execution session with a provided slice of messages (`[]M`). It extracts common options, wraps the agent into a `flowAgent` pipeline, initializes a new run context, and returns an asynchronous event iterator [adk/runner.go:102-105](), [adk/runner.go:156-175]().
2. **`Query(ctx, query, opts...) *AsyncIterator[*TypedAgentEvent[M]]`**: A convenience wrapper that converts a single user query string into a message variant (`UserMessage` or `UserAgenticMessage`) before invoking `Run` [adk/runner.go:108-115]().
3. **`Resume(ctx, checkPointID, opts...) (*AsyncIterator[*TypedAgentEvent[M]], error)`**: Resumes an interrupted execution using an "Implicit Resume All" strategy where all interrupted points proceed without specific input data [adk/runner.go:124-127]().
4. **`ResumeWithParams(ctx, checkPointID, params, opts...) (*AsyncIterator[*TypedAgentEvent[M]], error)`**: Resumes an execution from a checkpoint by targeting specific component addresses via `ResumeParams.Targets` (`map[string]any`) [adk/runner.go:129-149]().

Sources: [adk/runner.go:102-154]()

---

## 2. AgentRunOption System and Routing

The `AgentRunOption` type provides a type-safe option pattern for configuring agent executions [adk/call_option.go:21-48]().

### Option Structure and Filtering

An `AgentRunOption` encapsulates a type-erased option modifier function (`implSpecificOptFn`) and an optional list of target agent names (`agentNames`) [adk/call_option.go:31-36]():
* **`DesignateAgent(name ...string) AgentRunOption`**: Restricts the option's application to specific agents matching the provided names [adk/call_option.go:38-41](). If `agentNames` is empty, the option applies globally to all agents in the hierarchy.

### Built-in Options
* **`WithSessionValues(v map[string]any)`**: Sets initial or runtime session-scoped key-value pairs [adk/call_option.go:52-56]().
* **`WithCallbacks(handlers ...callbacks.Handler)`**: Registers callback handlers for agent lifecycle observation [adk/call_option.go:78-82]().
* **`WithSkipTransferMessages()`**: Omits transfer messages during agent handoffs [adk/call_option.go:63-67]().

Sources: [adk/call_option.go:21-82](), [adk/call_option.go:192-211]()

---

## 3. Session Management and Run Context

Session management and execution contexts are governed by `runSession` and `runContext` structures [adk/runctx.go:33-46]().

### Session State (`runSession`)
The `runSession` struct stores shared session-level variables and event histories across multi-agent turns [adk/runctx.go:34-46]():
* `Values map[string]any`: Arbitrary key-value store accessible across agent boundaries via `GetSessionValues(ctx)` [adk/runctx.go:35](), [adk/runctx.go:203]().
* `valuesMtx *sync.Mutex`: Protects concurrent reads and writes to `Values` during parallel or nested agent invocations [adk/runctx.go:36]().

### Run Context Initialization
When an agent execution starts, `ctxWithNewTypedRunCtx` (or equivalent initialization helpers) sets up a `runContext` embedding the `runSession`, root input, and active execution path (`RunPath`), ensuring proper hierarchical tracking and session scoping [adk/runctx.go:183-187]() (see also [adk/runner.go:172]()).

Sources: [adk/runctx.go:33-206](), [adk/runner.go:172-174]()

---

## 4. Deterministic Transfer

Deterministic transfer allows agents to transition control to predefined destination agents without relying entirely on LLM tool-calling decisions.

### Implementation Details
* **`AgentWithDeterministicTransferTo(ctx, config *DeterministicTransferConfig) Agent`**: Wraps an agent (`Agent` or `ResumableAgent`) to append deterministic transfer events after normal execution concludes [adk/deterministic_transfer.go:38-54]().
* **State Persistence**: Uses `deterministicTransferState` registered via `schema.RegisterName[*deterministicTransferState]` to persist event histories during checkpointing and resumption [adk/deterministic_transfer.go:30-36]().
* **Isolated Sessions**: When wrapping a `flowAgent`, `runFlowAgentWithIsolatedSession` inherits parent session values under a shared synchronization mutex while isolating local event lanes [adk/deterministic_transfer.go:166-187]().

**Diagram: Deterministic Transfer Data Flow**
```mermaid
graph TB
    subgraph "Deterministic Transfer [adk/deterministic_transfer.go]"
        Call["AgentWithDeterministicTransferTo()"] --> CheckAgent{"Is ResumableAgent?"}
        CheckAgent -->|Yes| Resumable["resumableAgentWithDeterministicTransferTo"]
        CheckAgent -->|No| Standard["agentWithDeterministicTransferTo"]
        
        Standard --> Run["Run(ctx, input, opts...)"]
        Resumable --> Run
        
        Run --> CheckFlow{"Is flowAgent?"}
        CheckFlow -->|Yes| Isolated["runFlowAgentWithIsolatedSession()"]
        CheckFlow -->|No| Fwd["forwardEventsAndAppendTransfer()"]
        
        Isolated --> Send["sendTransferEvents(generator, toAgentNames)"]
        Fwd --> Send
    end
```
Sources: [adk/deterministic_transfer.go:38-195]()

---

## 5. WorkflowAgent Modes (Sequential, Parallel, Loop)

The `workflowAgent` orchestrates multiple sub-agents under distinct execution semantics determined by `workflowAgentMode` [adk/workflow.go:30-47]().

| Mode | Constant | Execution Semantics | State Struct |
|------|----------|---------------------|--------------|
| **Sequential** | `workflowAgentModeSequential` | Executes sub-agents one after another in linear order, threading output messages forward [adk/workflow.go:34](). | `sequentialWorkflowState` [adk/workflow.go:104-106]() |
| **Parallel** | `workflowAgentModeParallel` | Executes all sub-agents concurrently across goroutines, merging their event streams [adk/workflow.go:36](). | `parallelWorkflowState` [adk/workflow.go:108-110]() |
| **Loop** | `workflowAgentModeLoop` | Repeatedly cycles through sub-agents until `maxIterations` is reached or an exit condition is met [adk/workflow.go:35](). | `loopWorkflowState` [adk/workflow.go:112-115]() |

All workflow states are registered via `init()` for gob serialization support [adk/workflow.go:117-121]().

Sources: [adk/workflow.go:30-158](), [adk/workflow.go:177-360]()

---

## 6. FlowAgent Hierarchy and Transfers

The `flowAgent` struct is the foundational composite wrapper enabling agent hierarchies, sub-agent delegation, history rewriting, and context propagation [adk/flow.go:42-52]().

### Hierarchy and Sub-Agents
* **`SetSubAgents(ctx, agent, subAgents) (ResumableAgent, error)`**: Converts standard agents into `flowAgent` nodes, establishes parent-child relationships, and validates against duplicate parent assignments [adk/flow.go:75](), [adk/flow.go:132-172]().
* **`WithDisallowTransferToParent()`**: Option to prevent sub-agents from transferring execution control back to their parent agent [adk/flow.go:86-90]().

### History Rewriting
When transferring control between agents in a flow, `HistoryRewriter` transforms the accumulated conversation history into a format suitable for the destination agent [adk/flow.go:40](), [adk/flow.go:92-102](). The default rewriter (`buildDefaultHistoryRewriter`) converts assistant responses and tool outputs into user-context text blocks (`rewriteMessage`) while dropping internal reasoning blocks [adk/flow.go:188-218]().

**Diagram: flowAgent Hierarchy and History Flow**
```mermaid
graph TD
    subgraph "Hierarchy Setup [adk/flow.go]"
        FA["toFlowAgent(ctx, agent)<br/>{flowAgent}"] --> SS["SetSubAgents(ctx, parent, subAgents)"]
        SS --> Link["parentAgent <---> subAgents[]"]
    end
    
    subgraph "Message Translation [adk/flow.go]"
        Msg["Message / ToolCall"] --> RW["rewriteMessage(msg, agentName)<br/>Transforms to schema.UserMessage"]
        RW --> Dest["Destination Agent Context Window"]
    end
```
Sources: [adk/flow.go:42-218](), [adk/flow_test.go:95-155]()

---

# Page: ADK Middlewares

# ADK Middlewares

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [adk/middlewares/summarization/consts.go](adk/middlewares/summarization/consts.go)
- [adk/middlewares/summarization/finalizer_builder.go](adk/middlewares/summarization/finalizer_builder.go)
- [adk/middlewares/summarization/finalizer_builder_test.go](adk/middlewares/summarization/finalizer_builder_test.go)
- [adk/middlewares/summarization/prompt.go](adk/middlewares/summarization/prompt.go)
- [adk/middlewares/summarization/summarization.go](adk/middlewares/summarization/summarization.go)
- [adk/middlewares/summarization/summarization_test.go](adk/middlewares/summarization/summarization_test.go)

</details>



The Agent Development Kit (ADK) middleware ecosystem in Eino provides a modular interceptor pattern to extend agent execution logic without modifying core agent loops. Middlewares hook into various phases of agent lifecycle events—such as before model invocation (`BeforeModelRewriteState`), before agent runs (`BeforeAgent`), and during tool execution (`WrapToolCall`)—to handle cross-cutting concerns like context window management, dynamic tool discovery, tool call patching, and state persistence.

This page provides a high-level overview of the built-in ADK middleware packages. For deep technical details, refer to the child pages linked below.

Sources: [adk/middlewares/summarization/summarization.go:17-19](), [adk/middlewares/patchtoolcalls/patchtoolcalls.go:17-18](), [adk/middlewares/plantask/plantask.go:28-32]()

---

## 6.8.1. Summarization Middleware

The summarization middleware automatically compresses conversation history when token counts or message lengths exceed configured thresholds, preventing context window overflow in long-running `ChatModelAgent` sessions.

### Overview
Configured via `TypedConfig[M]` [adk/middlewares/summarization/summarization.go:56-151](), the middleware evaluates `TriggerCondition` metrics (such as `ContextTokens` or `ContextMessages`) before model calls [adk/middlewares/summarization/summarization.go:76-78](). When triggered, it invokes a summary model, processes the output, and replaces the historical message window while preserving vital instructions and recent user inputs.

For detailed documentation on `TypedConfig`, trigger evaluation, retry and failover mechanisms, `TypedFinalizerBuilder`, `PreserveSkills`, and localized prompt management, see [Summarization Middleware](#6.8.1).

### Summarization Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["LargeConversationHistory"]
    end

    subgraph "Code Entity Space"
        MW["summarization.TypedMiddleware"]
        TC["TriggerCondition"]
        Model["model.BaseModel"]
        FB["TypedFinalizerBuilder"]
        State["adk.TypedChatModelAgentState"]

        NL --> MW
        MW --> TC
        TC -- "ExceedsThreshold" --> Model
        Model -- "SummaryOutput" --> FB
        FB -- "ProcessedMessages" --> State
    end
```
Sources: [adk/middlewares/summarization/summarization.go:56-151](), [adk/middlewares/summarization/finalizer_builder.go:56-85]()

---

## 6.8.2. Reduction and Skill Middlewares

This group of middlewares optimizes large payloads and equips agents with structured operational capabilities:
- **Reduction Middleware**: Intercepts tool outputs to offload bulky text or multimodal results to a storage backend when exceeding length or token thresholds, reducing prompt bloat.
- **Skill Middleware**: Implements progressive disclosure for agent capabilities defined in YAML or Markdown files, allowing agents to fetch specialized instructions on-demand via external backends.
- **PlanTask Middleware**: Injects task management tools (`TaskCreate`, `TaskGet`, `TaskUpdate`, `TaskList`) into the agent's context for structured, multi-turn task tracking [adk/middlewares/plantask/plantask.go:34-36]().

For detailed configuration guides, backend implementations, and execution modes, see [Reduction and Skill Middlewares](#6.8.2).

### Tool Result Offloading & Task Management Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        TaskPrompt["ExecuteLargeDataProcessingAndTrackTasks"]
    end

    subgraph "Code Entity Space"
        Tool["tool.BaseTool"]
        RedMW["reduction.TypedMiddleware"]
        Backend["reduction.Backend"]
        PlanMW["plantask.typedMiddleware"]
        Agent["adk.TypedChatModelAgent"]

        Agent --> RedMW
        RedMW --> Tool
        Tool -- "LargeOutput" --> RedMW
        RedMW -- "OffloadBlob" --> Backend
        Agent --> PlanMW
        PlanMW -- "InjectTaskTools" --> Agent
    end

    TaskPrompt -.-> Agent
```
Sources: [adk/middlewares/plantask/plantask.go:34-36](), [adk/middlewares/plantask/plantask.go:60-81]()

---

## 6.8.3. AGENTS.md, Dynamic Tools and Patch Tool Calls

This category encompasses context injection, dynamic tool discovery, and message integrity patching:
- **AgentsMD Middleware**: Transients injects repository instructions from `Agents.md` files at model call time without persisting them into historical state [adk/middlewares/agentsmd/agentsmd.go:17-20]().
- **Dynamic Tool Search (`dynamictool/toolsearch`)**: Solves context limits for large tool registries by introducing a meta-search tool that registers matching tools lazily [adk/middlewares/dynamictool/toolsearch/toolsearch.go:126-132]().
- **Patch Tool Calls (`patchtoolcalls`)**: Scans message history prior to model execution, identifying "dangling" assistant tool calls that lack corresponding tool result messages and generating placeholder responses [adk/middlewares/patchtoolcalls/patchtoolcalls.go:17-27, 87-101]().

For implementation details on recursive `@import` handling, regex tool lookups, and custom placeholder generators, see [AGENTS.md, Dynamic Tools and Patch Tool Calls](#6.8.3).

Sources: [adk/middlewares/patchtoolcalls/patchtoolcalls.go:17-27](), [adk/middlewares/patchtoolcalls/patchtoolcalls.go:87-101]()

---

# Page: Summarization Middleware

# Summarization Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [adk/middlewares/summarization/consts.go](adk/middlewares/summarization/consts.go)
- [adk/middlewares/summarization/finalizer_builder.go](adk/middlewares/summarization/finalizer_builder.go)
- [adk/middlewares/summarization/finalizer_builder_test.go](adk/middlewares/summarization/finalizer_builder_test.go)
- [adk/middlewares/summarization/prompt.go](adk/middlewares/summarization/prompt.go)
- [adk/middlewares/summarization/summarization.go](adk/middlewares/summarization/summarization.go)
- [adk/middlewares/summarization/summarization_test.go](adk/middlewares/summarization/summarization_test.go)

</details>



This page details the implementation and configuration of the summarization middleware in the CloudWeGo Eino Agent Development Kit (ADK). The summarization middleware automatically condenses conversation history when token counts or message quantities exceed configured thresholds, preventing context window overflow during long-running agent executions [adk/middlewares/summarization/summarization.go:17-19]().

---

## 1. Core Configuration (`TypedConfig` and `Config`)

The summarization middleware configuration is defined by `TypedConfig[M adk.MessageType]`, which is generic over the message type `M`. For standard schema messages, `Config` serves as a backward-compatible type alias [adk/middlewares/summarization/summarization.go:54-154]().

### Key Configuration Fields

- **`Model`**: The `model.BaseModel[M]` instance used specifically to generate conversation summaries [adk/middlewares/summarization/summarization.go:57-58]().
- **`ModelOptions`**: Optional slice of `model.Option` applied during summary generation [adk/middlewares/summarization/summarization.go:60-62]().
- **`TokenCounter`**: A `TypedTokenCounterFunc[M]` callback used to compute token counts. If omitted, it falls back to a default baseline calculation using the last assistant message and incremental estimates (~4 characters/token) [adk/middlewares/summarization/summarization.go:72-74]().
- **`Trigger`**: A `TriggerCondition` pointer determining when summarization activates [adk/middlewares/summarization/summarization.go:76-78]().
- **`EmitInternalEvents`**: A boolean flag enabling internal event tracing (`ActionTypeBeforeSummarize`, `ActionTypeGenerateSummary`, `ActionTypeAfterSummarize`) [adk/middlewares/summarization/summarization.go:81-89]().
- **`UserInstruction`**: Custom text instructing the model how to summarize the conversation [adk/middlewares/summarization/summarization.go:91-95]().
- **`TranscriptFilePath`**: Path to a full transcript file appended to the summary when `Finalize` is unset [adk/middlewares/summarization/summarization.go:97-101]().
- **`GenModelInput`**: Custom input builder function `TypedGenModelInputFunc[M]` [adk/middlewares/summarization/summarization.go:117]().
- **`Finalize`**: Custom finalizer function `TypedFinalizeFunc[M]` [adk/middlewares/summarization/summarization.go:132]().
- **`Callback`**: Read-only state inspection callback `TypedCallbackFunc[M]` [adk/middlewares/summarization/summarization.go:142]().
- **`Retry` & `Failover`**: Fault tolerance configurations via `TypedRetryConfig[M]` and `TypedFailoverConfig[M]` [adk/middlewares/summarization/summarization.go:146-150]().

```mermaid
graph TD
    UserReq["Natural Language User Request"] --> StateUpdate["ChatModelAgentState Update"]
    StateUpdate --> CheckTrigger["TriggerCondition Evaluation"]
    CheckTrigger -->|Exceeds Threshold| GenInput["TypedGenModelInputFunc Execution"]
    GenInput --> ModelGen["BaseModel.Generate Summary"]
    ModelGen --> FinalizeStep["TypedFinalizerBuilder / DefaultFinalize"]
    FinalizeStep --> NewState["Truncated & Summarized State"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Mapping Natural Language State Flow to `TypedConfig` Execution Entities (`TypedMiddleware`, `TriggerCondition`, `BaseModel`)*

Sources: [adk/middlewares/summarization/summarization.go:54-154]()

---

## 2. Trigger Conditions (`TriggerCondition`)

The `TriggerCondition` struct defines activation criteria for summarization. Summarization triggers if *any* of the configured conditions evaluate to true [adk/middlewares/summarization/summarization.go:167-168]().

- **`ContextTokens`**: Triggers when estimated or calculated context tokens exceed the specified integer limit [adk/middlewares/summarization/summarization.go:170-172]().
- **`Messages`**: Triggers when the total count of messages in the session exceeds the specified integer limit [adk/middlewares/summarization/summarization.go:174-176]().

Sources: [adk/middlewares/summarization/summarization.go:167-176]()

---

## 3. Retry and Failover Configurations

To handle failures during summary generation, the middleware integrates retry and failover capabilities through typed configurations [adk/middlewares/summarization/summarization.go:144-151]().

- **`TypedRetryConfig`**: Manages retry attempts, backoff strategies, and error evaluation for primary summarization model calls.
- **`TypedFailoverConfig`**: Integrates `TypedGetFailoverModelFunc[M]`, which allows falling back to an alternative `model.BaseModel[M]` and custom input message sets when the primary model fails [adk/middlewares/summarization/summarization.go:44-45]().

Sources: [adk/middlewares/summarization/summarization.go:44-50](), [adk/middlewares/summarization/summarization.go:144-151]()

---

## 4. Finalizer Builder and `PreserveSkills`

The finalizer processes the generated summary and merges it back into the conversation history. `TypedFinalizerBuilder[M]` provides a fluent builder pattern to chain custom finalization steps [adk/middlewares/summarization/finalizer_builder.go:54-85]().

### `DefaultFinalize`
`DefaultFinalize` performs standard post-processing:
1. Splits system messages from context messages [adk/middlewares/summarization/finalizer_builder.go:38]().
2. Replaces `<all_user_messages>` tags with recent original user messages [adk/middlewares/summarization/finalizer_builder.go:33-36]().
3. Wraps the summary with standard preambles and postambles, returning a consolidated message list [adk/middlewares/summarization/finalizer_builder.go:35-51]().

### `PreserveSkills`
The `PreserveSkills` method integrates skill tool outputs into the finalization phase so that loaded agent skills are not lost during summarization [adk/middlewares/summarization/finalizer_builder.go:174-190]().

- **`PreserveSkillsConfig` Fields**:
  - `SkillToolName`: Tool name for loading skills (defaults to `"skill"`) [adk/middlewares/summarization/finalizer_builder.go:151]().
  - `MaxSkills`: Maximum number of skills to preserve (defaults to `5`) [adk/middlewares/summarization/finalizer_builder.go:156]().
  - `MaxTokensPerSkill`: Token limit per skill before truncation (defaults to `5000`) [adk/middlewares/summarization/finalizer_builder.go:164]().
  - `SkillsTokenBudget`: Total combined token budget for preserved skills (defaults to `25000`) [adk/middlewares/summarization/finalizer_builder.go:171]().

```mermaid
graph TD
    RawMsgs["Original Conversation Messages"] --> SplitSys["splitSystemAndContextMsgs"]
    SplitSys --> ChainHandlers["TypedFinalizerBuilder Handlers"]
    ChainHandlers --> PreserveSkills["PreserveSkills Filter"]
    PreserveSkills --> PostProcess["postProcessSummary"]
    PostProcess --> FinalOutput["Consolidated System + Skills + Summary Messages"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Mapping Finalization Processing to `TypedFinalizerBuilder` and `PreserveSkills` Code Structures*

Sources: [adk/middlewares/summarization/finalizer_builder.go:37-189]()

---

## 5. Prompts and Model Input Generation

The middleware uses internal localized prompts (supporting English and Chinese) to instruct the summarization model [adk/middlewares/summarization/prompt.go:27-74]().

### Key Prompt Components
- **`getSystemInstruction`**: Defines the summarization system role [adk/middlewares/summarization/prompt.go:27-32]().
- **`getUserSummaryInstruction`**: Mandates text-only output, prohibiting tool calls during summarization, and outlines required structural sections (Primary Request, Key Technical Concepts, Files and Code Sections, Errors and Fixes, All User Messages, Pending Tasks, Current Work, and Optional Next Steps) [adk/middlewares/summarization/prompt.go:34-39]().
- **`getSummaryPreamble`**: Prepares the model context frame [adk/middlewares/summarization/prompt.go:41-46]().

Sources: [adk/middlewares/summarization/prompt.go:27-74]()

---

# Page: Reduction and Skill Middlewares

# Reduction and Skill Middlewares

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/middlewares/plantask/plantask.go](adk/middlewares/plantask/plantask.go)
- [adk/middlewares/plantask/plantask_test.go](adk/middlewares/plantask/plantask_test.go)
- [adk/middlewares/plantask/task_create.go](adk/middlewares/plantask/task_create.go)
- [adk/middlewares/plantask/task_update_test.go](adk/middlewares/plantask/task_update_test.go)
- [adk/middlewares/reduction/consts.go](adk/middlewares/reduction/consts.go)
- [adk/middlewares/reduction/reduction.go](adk/middlewares/reduction/reduction.go)
- [adk/middlewares/reduction/reduction_generic_test.go](adk/middlewares/reduction/reduction_generic_test.go)
- [adk/middlewares/reduction/reduction_test.go](adk/middlewares/reduction/reduction_test.go)
- [adk/middlewares/skill/doc.go](adk/middlewares/skill/doc.go)
- [adk/middlewares/skill/prompt.go](adk/middlewares/skill/prompt.go)
- [adk/middlewares/skill/skill.go](adk/middlewares/skill/skill.go)
- [adk/middlewares/skill/skill_test.go](adk/middlewares/skill/skill_test.go)
- [adk/middlewares/summarization/customized_action.go](adk/middlewares/summarization/customized_action.go)

</details>



This page documents the internal architecture, configuration models, and execution workflows for Eino's advanced agent middlewares: the **Reduction Middleware** for large tool result offloading and token budgeting, the **Skill Middleware** for YAML-defined agent skills with filesystem backends, and **PlanTask** structured task management [adk/middlewares/reduction/reduction.go:38-54](), [adk/middlewares/skill/doc.go:17-47](), [adk/middlewares/plantask/task_create.go:18-86]().

---

## 1. Reduction Middleware (Large Tool Result Offloading)

The reduction middleware (`adk/middlewares/reduction`) manages tool outputs and conversation context windows to prevent token exhaustion and context overflow [adk/middlewares/reduction/reduction.go:38-54](). It operates via two complementary phases: **Truncation** and **Clear**.

### Phase 1: Truncation Phase
Triggered immediately after a tool execution completes. If a tool's output size exceeds `MaxLengthForTrunc` (default: 50,000 characters), the full content is offloaded to a storage `Backend` (such as an in-memory or filesystem backend), and the active tool output is replaced with a concise preview notice containing character counts and instructions to use the `read_file` tool [adk/middlewares/reduction/reduction.go:41-46]().

### Phase 2: Clear Phase
Triggered prior to forwarding messages to the chat model (`BeforeModelRewriteState`). If the aggregate token count (calculated via `TokenCounter`) exceeds `MaxTokensForClear`, historical tool calls and their results are evaluated [adk/middlewares/reduction/reduction.go:47-53](). Messages outside the retention window defined by `ClearRetentionSuffixLimit` are cleared or offloaded to persistent storage, ensuring the model stays within context limits while retaining access via retrieval tools [adk/middlewares/reduction/reduction.go:107-118]().

### Key Configuration Structs
- `TypedConfig[M adk.MessageType]`: Defines the global configuration including the storage `Backend`, truncation thresholds (`MaxLengthForTrunc`), token limits (`MaxTokensForClear`), retention suffix limits (`ClearRetentionSuffixLimit`), and custom rewriters (`ClearMessageRewriter`) [adk/middlewares/reduction/reduction.go:54-144]().
- `ToolReductionConfig`: Per-tool override configurations [adk/middlewares/reduction/reduction.go:142-144]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ToolExecutionResultTooLarge"] --> B["TruncationPhase"]
        C["ConversationExceedsTokenLimit"] --> D["ClearPhase"]
    end

    subgraph "Code Entity Space"
        B --> E["reduction.TypedConfig.WrapInvokableToolCall"]
        E --> F["filesystem.Backend.Write"]
        D --> G["BeforeModelRewriteState"]
        G --> H["TokenCounter"]
        H --> I["ClearRetentionSuffixLimit"]
    end
```
Sources: [adk/middlewares/reduction/reduction.go:38-144](), [adk/middlewares/reduction/reduction_test.go:133-169]()

---

## 2. Skill Middleware and Filesystem Backend

The skill middleware (`adk/middlewares/skill`) implements a progressive disclosure pattern for agent capabilities [adk/middlewares/skill/doc.go:17-47](). Skills are defined as standalone markdown files (`SKILL.md`) containing YAML frontmatter and instructional bodies.

### Core Data Structures
- `FrontMatter`: Parses the skill metadata including `name`, `description`, `context` execution mode, associated `agent`, and `model` [adk/middlewares/skill/skill.go:48-54]().
- `Skill`: Combines `FrontMatter`, markdown `Content`, and the absolute `BaseDirectory` path [adk/middlewares/skill/skill.go:57-63]().
- `Backend`: Interface responsible for listing and retrieving skills (`List`, `Get`) [adk/middlewares/skill/skill.go:66-69]().

### Execution Modes
Skill execution behavior is governed by the `ContextMode` frontmatter field [adk/middlewares/skill/doc.go:29-35]():
- `ContextMode` ("inline"): Returns skill content directly as the tool response within the current agent scope [adk/middlewares/skill/skill.go:40]().
- `ContextModeFork` ("fork"): Instantiates an isolated sub-agent via `TypedAgentHub` without parent message history [adk/middlewares/skill/skill.go:41-42]().
- `ContextModeForkWithContext` ("fork_with_context"): Instantiates a sub-agent carrying parent message history [adk/middlewares/skill/skill.go:43-45]().

### Filesystem Backend
The filesystem backend scans first-level subdirectories under a designated `BaseDir`, parsing each child `SKILL.md` file after stripping line numbers [adk/middlewares/skill/filesystem_backend.go:32-64]() [adk/middlewares/skill/filesystem_backend.go:123-150]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UserRequestsTaskRequiringSpecializedSkill"] --> B["AgentReadsSkillMetadataList"]
        B --> C["AgentInvokesSkillTool"]
        C --> D["SubAgentOrInlineExecution"]
    end

    subgraph "Code Entity Space"
        B --> E["skill.Backend.List"]
        E --> F["skill.filesystemBackend.List"]
        F --> G["filesystem.Backend.GlobInfo"]
        C --> H["skill.typedSkillTool.InvokableRun"]
        D --> I["skill.TypedAgentHub.Get"]
    end
```
Sources: [adk/middlewares/skill/skill.go:37-97](), [adk/middlewares/skill/filesystem_backend.go:32-150]()

---

## 3. Plantask Structured Task Management

The `plantask` middleware provides structured task management tools that enable agents to plan, track progress, and organize multi-step coding sessions or complex workflows [adk/middlewares/plantask/task_create.go:18-86]().

### Task Creation and Storage
- `taskCreateTool`: Exposes the `TaskCreate` tool to generate sequential task items (`{id}.json`) inside a designated task directory [adk/middlewares/plantask/task_create.go:36-86]().
- **Highwatermark Tracking**: Uses a `highwatermark.json` state file protected by a synchronization mutex (`*sync.Mutex`) to ensure thread-safe, monotonically increasing task IDs across concurrent tool invocations [adk/middlewares/plantask/task_create.go:105-125]() [adk/middlewares/plantask/task_update_test.go:31-34]().
- `task`: Internal struct tracking task properties including `ID`, `Subject`, `Description`, `Status` (`pending`, `in_progress`, `completed`), `Blocks`, `BlockedBy`, `ActiveForm`, and arbitrary `Metadata` [adk/middlewares/plantask/task_update_test.go:35-42]() [adk/middlewares/plantask/task_create.go:135-144]().

---

## Summary of Cited Files
- `adk/middlewares/reduction/reduction.go` [adk/middlewares/reduction/reduction.go:1-2084]()
- `adk/middlewares/reduction/consts.go` [adk/middlewares/reduction/consts.go:1-122]()
- `adk/middlewares/reduction/reduction_test.go` [adk/middlewares/reduction/reduction_test.go:1-3591]()
- `adk/middlewares/skill/skill.go` [adk/middlewares/skill/skill.go:1-711]()
- `adk/middlewares/skill/doc.go` [adk/middlewares/skill/doc.go:1-47]()
- `adk/middlewares/skill/filesystem_backend.go` [adk/middlewares/skill/filesystem_backend.go:1-186]()
- `adk/middlewares/plantask/task_create.go` [adk/middlewares/plantask/task_create.go:1-265]()
- `adk/middlewares/plantask/task_update_test.go` [adk/middlewares/plantask/task_update_test.go:1-739]()

---

# Page: AGENTS.md, Dynamic Tools and Patch Tool Calls

# AGENTS.md, Dynamic Tools and Patch Tool Calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/middlewares/agentsmd/agentsmd.go](adk/middlewares/agentsmd/agentsmd.go)
- [adk/middlewares/agentsmd/agentsmd_generic_test.go](adk/middlewares/agentsmd/agentsmd_generic_test.go)
- [adk/middlewares/agentsmd/agentsmd_test.go](adk/middlewares/agentsmd/agentsmd_test.go)
- [adk/middlewares/agentsmd/loader.go](adk/middlewares/agentsmd/loader.go)
- [adk/middlewares/dynamictool/toolsearch/prompt.go](adk/middlewares/dynamictool/toolsearch/prompt.go)
- [adk/middlewares/dynamictool/toolsearch/toolsearch.go](adk/middlewares/dynamictool/toolsearch/toolsearch.go)
- [adk/middlewares/dynamictool/toolsearch/toolsearch_generic_test.go](adk/middlewares/dynamictool/toolsearch/toolsearch_generic_test.go)
- [adk/middlewares/dynamictool/toolsearch/toolsearch_test.go](adk/middlewares/dynamictool/toolsearch/toolsearch_test.go)
- [adk/middlewares/patchtoolcalls/patchtoolcalls.go](adk/middlewares/patchtoolcalls/patchtoolcalls.go)
- [adk/middlewares/patchtoolcalls/patchtoolcalls_test.go](adk/middlewares/patchtoolcalls/patchtoolcalls_test.go)
- [schema/message_file_id_test.go](schema/message_file_id_test.go)

</details>



This page documents three advanced Agent Development Kit (ADK) middleware packages in Eino:
1. **`agentsmd`**: Automatically loads and injects project instruction files (`AGENTS.md`) into conversation state transiently.
2. **`toolsearch` (`dynamictool`)**: Manages large tool libraries by offering deferred tool discovery via a meta-tool (`tool_search`) and query parsing.
3. **`patchtoolcalls`**: Detects and patches dangling tool calls in conversation history prior to model invocations.

---

## 1. AGENTS.md Context Loading Middleware (`agentsmd`)

The `agentsmd` package provides a middleware that automatically loads `AGENTS.md` (or other instruction documentation files) and injects them into the model input messages. The injection is transient—it is prepended at model call time (`BeforeModelRewriteState`) and is never persisted to the primary conversation state, ensuring it is naturally excluded from context compression and summarization.

### Configuration and File Loading

The middleware behavior is controlled by `Config`, which requires a `Backend` for file access, an ordered list of file paths (`AgentsMDFiles`), and size limits (`AllAgentsMDMaxBytes`, `PerAgentsMDMaxBytes`) [adk/middlewares/agentsmd/agentsmd.go:31-62]().

```go
type Config struct {
	Backend Backend
	AgentsMDFiles []string
	AllAgentsMDMaxBytes int
	PerAgentsMDMaxBytes int
	OnLoadWarning func(filePath string, err error)
}
```

The loader supports recursive `@import` syntax (up to a maximum depth of 5) to include sub-files (`@path/to/file`) [adk/middlewares/agentsmd/loader.go:34-56](). The `Backend` interface defines how files are read:

```go
type Backend interface {
	Read(ctx context.Context, req *ReadRequest) (*FileContent, error)
}
```
If a file does not exist, implementations must return an error wrapping `os.ErrNotExist`, allowing the loader to silently skip missing files or invoke `OnLoadWarning` [adk/middlewares/agentsmd/loader.go:70-77]().

### Transient Injection Flow and Code Entity Mapping

The following diagram bridges the natural language concepts of file loading and transient injection to their precise code entities in `adk/middlewares/agentsmd/`.

```mermaid
graph TD
    A["Model Invocation Event"] --> B["agentsmd.typedMiddleware.BeforeModelRewriteState"]
    B --> C{"hasAgentsMDExtra()?"}
    C -- Yes --> D["Return State Unchanged"]
    C -- No --> E["loaderConfig.load()"]
    E --> F["Backend.Read() & loader.loadFile()"]
    F --> G["agentsmd.typedInsertBeforeFirstUser()"]
    G --> H["makeUserMsgWithExtra()"]
    H --> I["Prepend Synthetic User Message to State"]

    sub: "Sources: adk/middlewares/agentsmd/agentsmd.go:103-122, adk/middlewares/agentsmd/loader.go:122-178"
```

Sources: `adk/middlewares/agentsmd/agentsmd.go:31-122`, `adk/middlewares/agentsmd/loader.go:34-152`

---

## 2. Dynamic Tool Discovery Middleware (`dynamictool/toolsearch`)

When an agent has access to a massive library of tools, passing all tool schemas to the LLM simultaneously can overwhelm context limits. The `toolsearch` middleware solves this by hiding dynamic tools initially and injecting a `tool_search` meta-tool [adk/middlewares/dynamictool/toolsearch/toolsearch.go:100-122]().

### Architecture and Query Modes

The middleware is configured via `Config`, containing a list of `DynamicTools` and a boolean `UseModelToolSearch` flag [adk/middlewares/dynamictool/toolsearch/toolsearch.go:36-50]().

When `BeforeAgent` executes, it appends the `tool_search` meta-tool and all dynamic tools (or handles them via model-native tool search if `UseModelToolSearch` is true) into the runtime context `ChatModelAgentContext` [adk/middlewares/dynamictool/toolsearch/toolsearch.go:137-151]().

The `tool_search` meta-tool supports three query modes:
1. **Keyword search**: Searches tool names and descriptions for space-separated keywords, returning up to 5 ranked results.
2. **Direct selection (`select:<tool_name>`)**: Instantly resolves explicitly named tools or comma-separated lists of tools (e.g., `select:NotebookEdit,Read`) [adk/middlewares/dynamictool/toolsearch/toolsearch_test.go:75-183]().
3. **Required keyword (`+`)**: Filters search results strictly to tools matching a required service prefix (e.g., `+slack send`) [adk/middlewares/dynamictool/toolsearch/toolsearch_test.go:75-183]().

### Discovery and Loading Sequence with Code Entity Mapping

The execution flow associates high-level tool discovery phases with their underlying functions in `adk/middlewares/dynamictool/toolsearch/`.

```mermaid
graph TD
    A["adk.Runner Execution"] --> B["toolsearch.typedMiddleware.BeforeAgent"]
    B --> C["toolsearch.newToolSearchTool()"]
    C --> D["Inject <available-deferred-tools> via ensureReminder()"]
    D --> E["LLM Invokes tool_search Meta-Tool"]
    E --> F["toolsearch.search() parses Query / select: / +prefix"]
    F --> G["Mark Dynamic Tools Available in Context"]
    G --> H["LLM Directly Invokes Discovered tool.BaseTool"]

    sub: "Sources: adk/middlewares/dynamictool/toolsearch/toolsearch.go:137-190, adk/middlewares/dynamictool/toolsearch/toolsearch_test.go:75-183"
```

Sources: `adk/middlewares/dynamictool/toolsearch/toolsearch.go:36-151`, `adk/middlewares/dynamictool/toolsearch/toolsearch_test.go:75-183`, `adk/middlewares/dynamictool/toolsearch/prompt.go:19-86`

---

## 3. Dangling Tool Call Patching Middleware (`patchtoolcalls`)

In multi-turn agent execution, abrupt interruptions, prompt compression, or context truncation can result in an Assistant message containing `ToolCall` blocks that lack matching subsequent `Tool` response messages. LLM APIs consider this malformed and return validation errors. The `patchtoolcalls` middleware automatically scans conversation state before model calls and injects placeholder tool responses for any dangling tool calls [adk/middlewares/patchtoolcalls/patchtoolcalls.go:17-101]().

### Configuration and Result Generators

The middleware accepts a `Config` struct containing custom generators for plain content or EnhancedTool multimodal results [adk/middlewares/patchtoolcalls/patchtoolcalls.go:39-80]().

```go
type Config struct {
	PatchedContentGenerator    func(ctx context.Context, toolName, toolCallID string) (string, error)
	PatchedToolResultGenerator func(ctx context.Context, toolName, toolCallID string, toolArgument *schema.ToolArgument) (*PatchedToolResult, error)
}

type PatchedToolResult struct {
	Content    string
	ToolResult *schema.ToolResult
}
```

### Execution Flow

The `BeforeModelRewriteState` hook inspects the message history (`state.Messages`), bifurcating based on whether the message type is standard `*schema.Message` or `*schema.AgenticMessage` [adk/middlewares/patchtoolcalls/patchtoolcalls.go:116-132]().

```mermaid
graph TD
    A["BeforeModelRewriteState"] --> B{"Message Type"}
    B -- "*schema.Message" --> C["patchtoolcalls.patchToolCallsForMessage()"]
    B -- "*schema.AgenticMessage" --> D["patchtoolcalls.patchToolCallsForAgenticMessage()"]
    C --> E["Iterate state.Messages"]
    D --> E
    E --> F{"Assistant Message with ToolCalls?"}
    F -- Yes --> G{"hasCorrespondingToolMessage() in Subseq History?"}
    G -- No --> H["createPatchedToolMessage() via PatchedToolResultGenerator"]
    H --> I["Append Synthetic Tool Response to History"]
    G -- Yes --> J["Skip"]
    F -- No --> J

    sub: "Sources: adk/middlewares/patchtoolcalls/patchtoolcalls.go:116-190"
```

Sources: `adk/middlewares/patchtoolcalls/patchtoolcalls.go:17-190`

---

# Page: Plan-Execute Agent

# Plan-Execute Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/prebuilt/planexecute/plan_execute.go](adk/prebuilt/planexecute/plan_execute.go)
- [adk/prebuilt/planexecute/utils_test.go](adk/prebuilt/planexecute/utils_test.go)
- [internal/serialization/serialization.go](internal/serialization/serialization.go)
- [internal/serialization/serialization_test.go](internal/serialization/serialization_test.go)
- [schema/serialization.go](schema/serialization.go)
- [schema/serialization_test.go](schema/serialization_test.go)

</details>



This page documents the `planexecute` prebuilt agent pattern [adk/prebuilt/planexecute/plan_execute.go:17-18]() within the Eino Agent Development Kit (ADK). It covers core data structures and interfaces (`Plan`, `defaultPlan`, `ExecutedStep`), the plan-execute-replan execution loop, configuration options for Planners, Executors, and Replanners, prompt templates, and an architectural comparison against the standard ReAct agent pattern.

---

## 1. Overview and Data Flow

The Plan-Execute agent is a prebuilt agent pattern that implements a structured "plan–execute–replan" control flow [adk/prebuilt/planexecute/plan_execute.go:17-18](). Unlike the standard ReAct loop—which evaluates and selects tools iteratively on a step-by-step basis—the Plan-Execute agent builds a complete roadmap upfront, executes each scheduled step sequentially through an underlying executor, and invokes a replanner to dynamically update or complete the plan based on intermediate execution observations.

The architecture coordinates three specialized roles:
1. **Planner**: Analyzes the initial objective and produces a structured `Plan` containing an ordered sequence of steps [adk/prebuilt/planexecute/plan_execute.go:146-175]().
2. **Executor**: Pulls the `FirstStep()` from the current plan and executes it via an underlying agent or tool suite [adk/prebuilt/planexecute/plan_execute.go:45-55](), [adk/prebuilt/planexecute/plan_execute.go:179-188]().
3. **Replanner**: Inspects the history of executed steps and results (`ExecutedStep`) to determine whether to revise the remaining plan or finalize the user response [adk/prebuilt/planexecute/plan_execute.go:39-41](), [adk/prebuilt/planexecute/plan_execute.go:190-218]().

Title: "Plan-Execute Natural Language to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserObjective["User Objective / Goal"]
        ActionableSteps["Actionable Step List"]
        ToolObservation["Execution Result / Observation"]
    end

    subgraph "Code Entity Space"
        InputMessage["schema.Message"] --> PlannerComponent["Planner Agent"]
        PlannerComponent -- "returns" --> PlanInterface["Plan Interface"]
        PlanInterface -- "FirstStep()" --> ExecutorComponent["Executor Agent"]
        ExecutorComponent -- "runs" --> ExecutedStepStruct["ExecutedStep"]
        ExecutedStepStruct --> ReplannerComponent["Replanner Agent"]
        
        ReplannerComponent -- "revises" --> PlanInterface
        ReplannerComponent -- "completes" --> ResponseStruct["Response Struct"]
    end

    UserObjective -.-> InputMessage
    ActionableSteps -.-> PlanInterface
    ToolObservation -.-> ExecutedStepStruct
```
Sources: [adk/prebuilt/planexecute/plan_execute.go:17-18](), [adk/prebuilt/planexecute/plan_execute.go:39-55](), [adk/prebuilt/planexecute/plan_execute.go:104-108](), [adk/prebuilt/planexecute/plan_execute.go:146-218]()

---

## 2. Core Interfaces and Data Structures

The plan-execute package defines explicit data contracts to ensure reliable serialization and state persistence across graph checkpoints and ADK turns. Types such as `defaultPlan` and `ExecutedStep` are registered during initialization [adk/prebuilt/planexecute/plan_execute.go:37-41]().

### Plan Interface
The `Plan` interface abstracts execution plans, enforcing JSON marshaling and unmarshaling so that structured chat model outputs or tool arguments map cleanly into executable representations [adk/prebuilt/planexecute/plan_execute.go:45-55]().

```go
type Plan interface {
	FirstStep() string
	json.Marshaler
	json.Unmarshaler
}
```
Sources: [adk/prebuilt/planexecute/plan_execute.go:45-55]()

### defaultPlan
`defaultPlan` is the standard implementation of the `Plan` interface, backed by an ordered string slice representing discrete actions [adk/prebuilt/planexecute/plan_execute.go:77-81]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `Steps` | `[]string` | Ordered list of actions to take. Each step must be clear, actionable, and logically sequenced [adk/prebuilt/planexecute/plan_execute.go:78-81](). |

Sources: [adk/prebuilt/planexecute/plan_execute.go:77-81]()

### ExecutedStep
The `ExecutedStep` struct records historical tracking between a planned task and its execution outcome [adk/prebuilt/planexecute/plan_execute.go:39-41](). It is serialized and passed into the replanner context to evaluate progress against the overarching objective.

Sources: [adk/prebuilt/planexecute/plan_execute.go:37-41]()

---

## 3. System Architecture and Component Interaction

The prebuilt agent organizes its sub-components around distinct tool schemas (`PlanToolInfo` and `RespondToolInfo`) that guide model tool-calling behavior during planning and replanning phases [adk/prebuilt/planexecute/plan_execute.go:113-142]().

Title: "Plan-Execute Component Architecture and Tool Mapping"
```mermaid
graph LR
    subgraph "Configuration Space"
        PlannerConfigObj["PlannerConfig"]
        ExecutorConfigObj["ExecutorConfig"]
        ReplannerConfigObj["ReplannerConfig"]
    end

    subgraph "Runtime Code Entity Space"
        PlannerInstance["NewPlanner()"]
        ExecutorInstance["NewExecutor()"]
        ReplannerInstance["NewReplanner()"]
        
        PlannerInstance -->|"PlanToolInfo"| ExecutorInstance
        ExecutorInstance -->|"ExecutedStep"| ReplannerInstance
        ReplannerInstance -->|"ReplannerPrompt"| PlannerInstance
    end

    PlannerConfigObj --> PlannerInstance
    ExecutorConfigObj --> ExecutorInstance
    ReplannerConfigObj --> ReplannerInstance
    
    subgraph "Tool Schema Space"
        PlanTool["PlanToolInfo"]
        RespondTool["RespondToolInfo"]
    end
    
    ReplannerInstance -.-> PlanTool
    ReplannerInstance -.-> RespondTool
```
Sources: [adk/prebuilt/planexecute/plan_execute.go:113-142](), [adk/prebuilt/planexecute/plan_execute.go:345-455]()

---

## 4. Planner, Executor, and Replanner Configuration

Each phase of the plan-execute-replan loop operates via discrete component wrappers:

* **Planner Configuration**: Takes the user objective and decomposes it into steps. It supports tool-calling chat models using `PlanToolInfo` or structured model outputs [adk/prebuilt/planexecute/plan_execute.go:113-126](), [adk/prebuilt/planexecute/plan_execute.go:345-360]().
* **Executor Configuration**: Executes the current step extracted via `FirstStep()`. It is typically bound to an underlying ReAct agent (`adk.Agent`) or tool execution unit [adk/prebuilt/planexecute/plan_execute.go:45-55](), [adk/prebuilt/planexecute/plan_execute.go:403-415]().
* **Replanner Configuration**: Inspects execution history (`ExecutedStep` slice) and uses `PlanToolInfo` or `RespondToolInfo` to decide whether to update the remaining plan or return a final answer [adk/prebuilt/planexecute/plan_execute.go:39-41](), [adk/prebuilt/planexecute/plan_execute.go:113-142](), [adk/prebuilt/planexecute/plan_execute.go:441-455]().

Sources: [adk/prebuilt/planexecute/plan_execute.go:39-41](), [adk/prebuilt/planexecute/plan_execute.go:45-55](), [adk/prebuilt/planexecute/plan_execute.go:113-142](), [adk/prebuilt/planexecute/plan_execute.go:345-455]()

---

## 5. Comparison: Plan-Execute vs. ReAct

| Feature | ReAct Agent | Plan-Execute Agent |
| :--- | :--- | :--- |
| **Decision Granularity** | Iterative step-by-step (Model → Tool → Model) | Batch planning (Plan → [Step → Result] × N → Replan) |
| **Task Scope** | Best for dynamic, short-horizon tasks | Optimized for long-running, multi-step workflows |
| **Goal Drift Risk** | Higher risk of drifting from long-term goals | Lower risk due to explicit upfront roadmap and replanning |
| **Round-Trip Overhead** | Higher frequency of model calls per incremental action | Controlled batch planning with targeted execution |

Sources: [adk/prebuilt/planexecute/plan_execute.go:17-18](), [adk/prebuilt/planexecute/plan_execute.go:146-175]()

---

## 6. Prompt Templates

The package defines system prompts to guide each specialized agent role [adk/prebuilt/planexecute/plan_execute.go:146-218]():
* **PlannerPrompt**: Instructs the model to act as an expert planner, producing specific, self-contained, and logically sequenced steps [adk/prebuilt/planexecute/plan_execute.go:146-175]().
* **ExecutorPrompt**: Focuses the executor strictly on the current step while providing broader plan context [adk/prebuilt/planexecute/plan_execute.go:179-188]().
* **ReplannerPrompt**: Guides the replanner to review completed work against objectives and choose between replanning or responding [adk/prebuilt/planexecute/plan_execute.go:190-218]().

Sources: [adk/prebuilt/planexecute/plan_execute.go:146-218]()

---

## 7. Usage Example

```go
planner, _ := planexecute.NewPlanner(ctx, &planexecute.PlannerConfig{
    ToolCallingChatModel: myModel,
})

executor, _ := planexecute.NewExecutor(ctx, &planexecute.ExecutorConfig{
    Agent: myReActAgent,
})

replanner, _ := planexecute.NewReplanner(ctx, &planexecute.ReplannerConfig{
    ToolCallingChatModel: myModel,
})

agent, err := planexecute.New(ctx, &planexecute.Config{
    Planner:   planner,
    Executor:  executor,
    Replanner: replanner,
})
```
Sources: [adk/prebuilt/planexecute/plan_execute.go:345-455]()

---

# Page: TurnLoop Event System

# TurnLoop Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/interface.go](adk/interface.go)
- [adk/internal/message_id.go](adk/internal/message_id.go)
- [adk/internal/message_id_test.go](adk/internal/message_id_test.go)
- [adk/message_id_test.go](adk/message_id_test.go)
- [adk/runner.go](adk/runner.go)
- [adk/turn_buffer.go](adk/turn_buffer.go)
- [adk/turn_loop.go](adk/turn_loop.go)
- [adk/turn_loop_test.go](adk/turn_loop_test.go)

</details>



## Purpose and Scope

This document details the architecture and implementation of the **TurnLoop** event system within Eino's Agent Development Kit (ADK). The TurnLoop provides a push-based, long-running event processing loop designed for managing asynchronous inputs, agent state management, lifecycle controls (such as preemption and stopping), and checkpoint-based resumption.

---

## 1. Overview and Key Components

The TurnLoop allows developers to asynchronously "push" items into a processing queue (`turnBuffer`) and have an agent process them in discrete "turns." It is designed for multi-turn dialogues, event-driven streaming agents, and human-in-the-loop interactions.

### Core Components

| Component | Code Symbol / Type | Description |
|-----------|-------------------|-------------|
| **Turn Loop Engine** | `TurnLoop[T, M MessageType]` | The main execution engine orchestrating the turn lifecycle [adk/turn_loop.go:943-965](). |
| **Configuration** | `TurnLoopConfig[T, M]` | Configuration structure defining input generation, agent preparation, and persistence stores [adk/turn_loop.go:943-965](). |
| **Thread-Safe Buffer** | `turnBuffer[T]` | An internal thread-safe queue holding incoming items [adk/turn_buffer.go:21-27](). |
| **Preemption Controller** | `preemptController` | Manages turn-targeted preemption requests and push synchronization [adk/turn_loop.go:179-210](). |
| **Stop Controller** | `stopController` | Manages graceful and immediate shutdown phases (`stopOpen`, `stopIdleWaiting`, `stopCommitted`) [adk/turn_loop.go:33-40](). |
| **Persistence Bridge** | `bridgeStore` | Manages the serialization and storage of state via a `CheckPointStore` [adk/turn_loop.go:943-965](). |

### Natural Language to Code Entity Mapping

The following diagram bridges conceptual lifecycle phases with their corresponding code entities in the ADK.

**Turn Lifecycle Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Input["Input_Received"]
        Plan["Planning_Turn"]
        Active["Active_Execution"]
        Interrupt["Preemption_Or_Stop"]
    end

    subgraph "Code_Entity_Space"
        Push["TurnLoop.Push(item)"]
        BeginPlan["preemptController.beginPlanningTurn()"]
        BeginActive["preemptController.beginActiveTurn(ctx, tc)"]
        Preempt["preemptController.requestPreempt(opts)"]
        Stop["stopController.stop(mode)"]
    end

    Input --> Push
    Plan --> BeginPlan
    Active --> BeginActive
    Interrupt --> Preempt
    Interrupt --> Stop
```

Sources: [adk/turn_loop.go:33-40](), [adk/turn_loop.go:179-210](), [adk/turn_buffer.go:21-27]()

---

## 2. TurnLoop Lifecycle (`Push`, `Stop`, `Wait`)

The TurnLoop operates via an asynchronous event loop controlled by three primary methods: `Push`, `Stop`, and `Wait`.

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle: Run() called
    Idle --> Planning: Items in turnBuffer
    Planning --> Active: GenInput & PrepareAgent success
    Active --> Idle: Turn Finished
    Active --> Planning: Preempted (New Item)
    Active --> Stopping: Stop() called
    Stopping --> [*]: Wait() returns
```

### Lifecycle Methods

- **`Run(ctx context.Context)`**: Spawns the background worker goroutine that drains the `turnBuffer` and executes agent turns [adk/turn_loop.go:1042-1045]().
- **`Push(item T)`**: Enqueues a new item into the `turnBuffer`. If the loop is idle or waiting, it wakes up the loop to begin a new turn [adk/turn_loop.go:1115-1123]().
- **`Stop(opts ...AgentCancelOption)`**: Initiates termination using the `stopController`. Supports various cancellation modes such as `CancelImmediate` or `CancelAfterChatModel` [adk/turn_loop.go:1152-1155]().
- **`Wait()`**: Blocks until the background loop completely terminates and all pending resources release [adk/turn_loop.go:1186-1189]().

Sources: [adk/turn_loop.go:33-40](), [adk/turn_loop.go:1042-1189]()

---

## 3. Preemption and Control (`preemptController`)

The `preemptController` coordinates turn-targeted preemption requests, ensuring that newly pushed items can interrupt or replace a currently executing agent turn safely.

### Preemption Phases
The controller enforces a strict state machine on turn phases (`preemptTurnPhase`):
1. `preemptTurnIdle`: No agent turn is currently running [adk/turn_loop.go:44]().
2. `preemptTurnPlanning`: The loop is generating input and preparing the agent instance [adk/turn_loop.go:45]().
3. `preemptTurnActive`: The agent's `Run` or `Resume` method is actively executing [adk/turn_loop.go:46]().

### Preempt Request Flow
When a preemption is triggered:
1. `Push` captures a snapshot of the current turn state (including `turnID`) via `beginPush` [adk/turn_loop.go:179-210]().
2. `requestPreempt` binds to the captured `turnID`. If the turn has already advanced, the request becomes a no-op [adk/turn_loop.go:179-210]().
3. During the `active` phase, `receivePreempt` routes the cancellation request to the active run context watcher [adk/turn_loop.go:179-210]().

Sources: [adk/turn_loop.go:41-60](), [adk/turn_loop.go:179-210]()

---

## 4. Checkpointing and Resumption

The TurnLoop supports persistent state management via `bridgeStore`, which integrates with Eino's `CheckPointStore` interface [adk/runner.go:64]().

### Configuration and State Data Structures

- **`TurnLoopConfig[T, M]`**: Configures the underlying checkpoint store, namespace, input generator (`GenInput`), and agent initializer (`PrepareAgent`) [adk/turn_loop.go:943-965]().
- **`GenInputResult[T, M]`**: Returned by `GenInput`, detailing which items were consumed, which remain, and what agent input should be constructed [adk/turn_loop.go:926-931]().

### Resumption Flow
1. Upon initialization, the loop queries the `CheckPointStore` for existing serialized checkpoints [adk/turn_loop.go:1210-1215]().
2. If found, it restores the `turnBuffer` contents and pending queue state [adk/turn_loop.go:1238-1245]().
3. The agent is rebuilt using `PrepareAgent` and resumed from its persisted execution point.

Sources: [adk/turn_loop.go:920-965](), [adk/turn_loop.go:1210-1250]()

---

## 5. TypedAgent, Resumable Agent, and Message IDs

The TurnLoop interacts with agents through standard ADK interfaces supporting execution and resumption.

### Agent Interfaces

| Interface | Method Signature | Purpose |
|-----------|-----------------|---------|
| `TypedAgent[M]` | `Run(ctx, input, opts...) *AsyncIterator[*TypedAgentEvent[M]]` | Executes standard agent turns. |
| `TypedResumableAgent[M]` | `Resume(ctx, data, opts...) *AsyncIterator[*TypedAgentEvent[M]]` | Resumes an agent execution from saved checkpoint data. |

### Message ID Management
To guarantee message traceability across turns, reconnections, and checkpoint resumptions, the ADK automatically ensures unique message identifiers via `internal.EnsureMessageID` [adk/internal/message_id.go:53-58]().

Sources: [adk/interface.go:43-98](), [adk/internal/message_id.go:21-58]()

---

## 6. Internal Data Flow

The following diagram illustrates data flow from an external `Push` call through the `turnBuffer` into the execution loop and persistence layer.

**TurnLoop Internal Data Flow**
```mermaid
graph LR
    User["User_Or_System"] -- "Push(item)" --> TB["turnBuffer[T]"]
    
    subgraph "TurnLoop_Main_Goroutine"
        Loop["Execution_Loop"]
        Gen["GenInput()"]
        Prep["PrepareAgent()"]
        Agent["Agent.Run()_Or_Resume()"]
    end
    
    TB -- "Receive()" --> Loop
    Loop --> Gen
    Gen -- "AgentInput" --> Prep
    Prep -- "Agent_Instance" --> Agent
    Agent -- "AgentEvent" --> Output["Event_Iterator"]
    
    subgraph "Persistence"
        Store["CheckPointStore"]
    end
    
    Agent -. "Save_Checkpoint" .-> Store
    Store -. "Restore_State" .-> Loop
```

Sources: [adk/turn_loop.go:1042-1110](), [adk/turn_buffer.go:60-78](), [adk/turn_loop.go:1210-1250]()

---

# Page: Agent Cancellation System

# Agent Cancellation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/cancel.go](adk/cancel.go)
- [adk/cancel_edge_test.go](adk/cancel_edge_test.go)
- [adk/cancel_recursive_test.go](adk/cancel_recursive_test.go)
- [adk/cancel_stream_race_test.go](adk/cancel_stream_race_test.go)
- [adk/cancel_test.go](adk/cancel_test.go)
- [adk/prebuilt/planexecute/plan_execute_test.go](adk/prebuilt/planexecute/plan_execute_test.go)

</details>



The Agent Cancellation System in Eino provides a robust mechanism for interrupting autonomous agent execution at predefined safe-points or immediately. It supports hierarchical cancellation across nested agents (`AgentTools`), ensures consistent state through checkpointing even during interrupts, and provides a unified interface for managing cancellation lifecycles (`[adk/cancel.go:39-140]()`).

## Core Data Structures and Enums

The cancellation system revolves around several core types defined in the `adk` package that configure and manage the interruption workflow.

### CancelMode

`CancelMode` specifies when an agent should be canceled. Modes can be combined using bitwise OR operations to cancel at multiple safe-points `[adk/cancel.go:39-44]()`:

*   `CancelImmediate` (`0`): Cancels the agent as soon as the signal is received, without waiting for a model or tool safe-point `[adk/cancel.go:46-55]()`.
*   `CancelAfterChatModel` (`1 << iota`): Cancels after the root agent's next `ChatModel` call completes `[adk/cancel.go:56-62]()`.
*   `CancelAfterToolCalls`: Cancels after the root agent's next set of tool calls completes `[adk/cancel.go:63-67]()`.

### CancelHandle and AgentCancelFunc

When cancellation is requested via `AgentCancelFunc`, it returns a `*CancelHandle`. The handle exposes a `Wait()` method to block until cancellation reaches a terminal outcome `[adk/cancel.go:69-86]()`:
- `nil`: Cancellation succeeded (including business interrupts absorbed into `CancelError`).
- `ErrCancelTimeout`: Safe-point cancellation timed out and escalated to immediate.
- `ErrExecutionEnded`: Execution completed before cancellation took effect.

### AgentCancelOption

Options configure cancellation behavior via `AgentCancelOption` `[adk/cancel.go:98-105]()`:
- `WithAgentCancelMode(mode CancelMode)`: Sets the target safe-points `[adk/cancel.go:107-112]()`.
- `WithAgentCancelTimeout(timeout time.Duration)`: Sets a timeout for safe-point modes; escalates to `CancelImmediate` on expiration `[adk/cancel.go:120-124]()`.
- `WithRecursive()`: Opts into recursive cancel propagation through checkpoint-aware ADK sub-agent boundaries `[adk/cancel.go:150-154]()`.

Sources: `[adk/cancel.go:39-154]()`

---

## Architecture and Entity Mapping

The internal implementation relies on `cancelContext`, which is propagated via `context.Context` to coordinate state across components.

**Cancellation Entity Mapping**
```mermaid
graph TD
    UserCode["UserCode"] -->|calls| CancelOpt["adk.WithCancel"]
    CancelOpt -->|returns| CancelFn["adk.AgentCancelFunc"]
    CancelFn -->|invokes| CCtx["adk.cancelContext"]
    Runner["adk.Runner"] -->|injects| CCtx
    Agent["adk.ChatModelAgent"] -->|polls| CCtx
    CCtx -->|triggers| CErr["adk.CancelError"]
    CErr -->|contains| CInfo["adk.AgentCancelInfo"]
```
Sources: `[adk/cancel.go:34-161](), [adk/chatmodel.go:45-84]()`

### The `cancelContext` Mechanism

`cancelContext` tracks cancellation flags, mode bitmasks, `cancelChan` for safe-points, and `immediateChan` for immediate teardown `[adk/cancel.go:190-201]()`. It coordinates local graph interrupts and stream monitoring via helper wrappers `[adk/cancel_stream_race_test.go:75-105]()`.

Sources: `[adk/cancel.go:190-201](), [adk/cancel_stream_race_test.go:75-105]()`

---

## Recursive Cancellation Propagation

By default, cancellation modes only affect the root agent. When `WithRecursive()` is invoked, cancellation signals propagate through checkpoint-aware ADK sub-agent boundaries (`[adk/cancel.go:126-146]()`).

**Recursive Cancellation Flow**
```mermaid
sequenceDiagram
    participant Root as adk.Runner
    participant AT as AgentTool
    participant Child as adk.ChatModelAgent

    Note over Root: User invokes AgentCancelFunc(adk.WithRecursive())
    Root->>Root: cancelContext.setRecursive(true)
    Root->>AT: deriveAgentToolCancelContext(ctx)
    AT->>Child: Pass derived cancelContext
    Note over Child: Child reaches safe-point
    Child->>Child: Trigger adk.CancelError
    Child-->>AT: Return InterruptSignal
    AT-->>Root: Cascade Interrupt upward
    Note over Root: Root produces Composite Checkpoint
```
Sources: `[adk/cancel.go:126-154](), [adk/cancel_recursive_test.go:40-62]()`

### Key Implementation Details
- **Monotonic Escalation**: Once `WithRecursive()` is set, the flag stays set for the entire cancel lifecycle `[adk/cancel.go:148-154]()`.
- **Context Derivation**: `deriveCheckpointAwareCancelContext` links parent cancellation state to descendants, notifying them immediately if the parent is already canceled `[adk/cancel_recursive_test.go:40-48]()`.

Sources: `[adk/cancel.go:126-154](), [adk/cancel_recursive_test.go:40-62]()`

---

## Interrupt Absorption and Error Handling

When an agent is canceled, it emits a `CancelError` via the event stream (`[adk/cancel.go:163-171]()`). 

### Interrupt Absorption Logic

If `shouldCancel()` is true, any concurrent business-logic interrupt (such as `tool.Interrupt`) is intercepted and absorbed into a `CancelError` (`[adk/cancel.go:156-165]()`). This guarantees uniform error semantics for cancellations while preserving the underlying business interrupt inside the checkpoint hierarchy for subsequent resumption via `Runner.Resume` (`[adk/cancel.go:116-119]()`).

Sources: `[adk/cancel.go:34-38](), [adk/cancel.go:156-171]()`

---

# Page: Filesystem Middleware

# Filesystem Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/filesystem/backend.go](adk/filesystem/backend.go)
- [adk/filesystem/backend_inmemory.go](adk/filesystem/backend_inmemory.go)
- [adk/filesystem/backend_inmemory_test.go](adk/filesystem/backend_inmemory_test.go)
- [adk/middlewares/filesystem/backend.go](adk/middlewares/filesystem/backend.go)
- [adk/middlewares/filesystem/filesystem.go](adk/middlewares/filesystem/filesystem.go)
- [adk/middlewares/filesystem/filesystem_test.go](adk/middlewares/filesystem/filesystem_test.go)
- [adk/middlewares/filesystem/large_tool_result.go](adk/middlewares/filesystem/large_tool_result.go)
- [adk/middlewares/filesystem/large_tool_result_test.go](adk/middlewares/filesystem/large_tool_result_test.go)
- [adk/middlewares/filesystem/prompt.go](adk/middlewares/filesystem/prompt.go)
- [adk/middlewares/skill/filesystem_backend.go](adk/middlewares/skill/filesystem_backend.go)

</details>



The Filesystem Middleware provides a comprehensive suite of tools and mechanisms for LLMs to interact with a filesystem. It includes a standard set of file manipulation tools (`ls`, `read_file`, `write_file`, `edit_file`, `glob`, `grep`, `execute`), shell execution capabilities, and an automatic offloading system for handling large tool results that would otherwise exceed model context limits.

## Architecture and Data Flow

The middleware operates by wrapping an agent and injecting a set of tools that communicate with a defined `Backend`. It also applies a `ToolMiddleware` to the agent's tools to intercept large outputs.

### Natural Language to Code Entity Mapping

The following diagram shows how high-level filesystem operations map to specific code interfaces and implementations.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["List Files"]
        B["Read/Write Content"]
        C["Search Patterns"]
        D["Execute Commands"]
    end

    subgraph "Code Entity Space"
        direction TB
        E["Backend Interface"]
        F["ls tool (newLsTool)"]
        G["read_file tool (newReadFileTool)"]
        H["grep tool (newGrepTool)"]
        I["execute tool (newExecuteTool)"]
        J["Shell Interface"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    F --> E
    G --> E
    H --> E
    I --> J
```
Sources: [adk/middlewares/filesystem/filesystem.go:39-47](), [adk/middlewares/filesystem/filesystem.go:75-91]()

### Data Flow for Large Result Offloading

When a tool returns a result exceeding a configured threshold, the middleware automatically saves the content to the backend and returns a pointer to the file path instead of the raw content.

**Tool Execution Flow**
```mermaid
sequenceDiagram
    participant LLM as "ChatModel"
    participant TN as "ToolsNode"
    participant MW as "toolResultOffloading"
    participant T as "Tool Implementation"
    participant BE as "Backend"

    LLM->>TN: Call Tool (e.g. grep)
    TN->>MW: Invoke Tool
    MW->>T: Execute Tool Logic
    T-->>MW: Return Large Result (> TokenLimit)
    MW->>BE: Write(path, full_content)
    BE-->>MW: Success
    MW-->>TN: Return "Result too large, saved at {path}..."
    TN-->>LLM: Tool Result Message
```
Sources: [adk/middlewares/filesystem/large_tool_result.go:71-83](), [adk/middlewares/filesystem/large_tool_result.go:103-136]()

## Core Interfaces and Backends

The system relies on primary interfaces to abstract the underlying environment.

### Backend Interface
Defines core filesystem operations. Eino provides an `InMemoryBackend` for testing and transient storage.
- `LsInfo(ctx, req)`: Lists files and directories [adk/filesystem/backend.go:56-59]().
- `Read(ctx, req)`: Reads file content with pagination (offset/limit) [adk/filesystem/backend.go:61-76]().
- `Write(ctx, req)`: Writes or overwrites a file [adk/filesystem/backend.go:152-159]().
- `Edit(ctx, req)`: Performs exact string replacements [adk/filesystem/backend.go:161-178]().
- `GrepRaw(ctx, req)`: Searches for patterns using regex [adk/filesystem/backend.go:87-136]().
- `GlobInfo(ctx, req)`: Pattern matching for file paths [adk/filesystem/backend.go:138-150]().

### InMemoryBackend
The `InMemoryBackend` structure stores files in an in-memory map protected by a read-write mutex (`sync.RWMutex`), making it safe for concurrent use in tests and isolated agent sessions [adk/filesystem/backend_inmemory.go:37-49]().

### Shell & StreamingShell
- `Shell`: For synchronous command execution [adk/middlewares/filesystem/filesystem.go:81-85]().
- `StreamingShell`: For long-running commands that return a stream of output [adk/middlewares/filesystem/filesystem.go:86-90]().

Sources: [adk/filesystem/backend.go:26-178](), [adk/filesystem/backend_inmemory.go:37-49](), [adk/middlewares/filesystem/filesystem.go:75-91]()

## Configuration and ToolConfig Customization

The `Config` struct allows fine-grained control over which tools are registered and how they behave. Each tool can be customized via individual `ToolConfig` options.

### ToolConfig Struct
The `ToolConfig` struct governs individual tool instances:
- `Name`: Overrides the tool name used in tool registration [adk/middlewares/filesystem/filesystem.go:54-56]().
- `Desc`: Overrides the default tool description [adk/middlewares/filesystem/filesystem.go:58-60]().
- `CustomTool`: Provides a custom implementation instead of the default backend-associated tool [adk/middlewares/filesystem/filesystem.go:62-66]().
- `Disable`: Disables the tool registration entirely if set to `true` [adk/middlewares/filesystem/filesystem.go:68-71]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `Backend` | `filesystem.Backend` | **Required.** Provides storage for tools and offloading [adk/middlewares/filesystem/filesystem.go:75-80](). |
| `Shell` / `StreamingShell` | Interface | Optional. Enables the `execute` tool [adk/middlewares/filesystem/filesystem.go:81-90](). |
| `LsToolConfig` | `*ToolConfig` | Customizes the `ls` tool (name, description, or disable) [adk/middlewares/filesystem/filesystem.go:92-94](). |
| `ReadFileToolConfig` | `*ToolConfig` | Customizes the `read_file` tool [adk/middlewares/filesystem/filesystem.go:95-99](). |
| `WriteFileToolConfig` | `*ToolConfig` | Customizes the `write_file` tool [adk/middlewares/filesystem/filesystem.go:101-102](). |
| `EditFileToolConfig` | `*ToolConfig` | Customizes the `edit_file` tool [adk/middlewares/filesystem/filesystem.go:103-105](). |
| `GlobToolConfig` | `*ToolConfig` | Customizes the `glob` tool [adk/middlewares/filesystem/filesystem.go:106-108](). |
| `GrepToolConfig` | `*ToolConfig` | Customizes the `grep` tool [adk/middlewares/filesystem/filesystem.go:109-111](). |
| `WithoutLargeToolResultOffloading` | `bool` | If true, disables automatic saving of large results [adk/middlewares/filesystem/filesystem.go:113-115](). |
| `LargeToolResultOffloadingTokenLimit`| `int` | Threshold (default 20,000) to trigger offloading [adk/middlewares/filesystem/filesystem.go:116-118](). |
| `LargeToolResultOffloadingPathGen` | `func` | Generates custom write paths for offloaded results [adk/middlewares/filesystem/filesystem.go:119-121](). |

Sources: [adk/middlewares/filesystem/filesystem.go:52-151]()

## Filesystem Tool Suite

The middleware automatically provisions up to 7 distinct tools when configured with a `Backend` and `Shell`/`StreamingShell`:

### ls
Lists directory contents. It is recommended to use this before `read_file` or `edit_file` to explore the workspace [adk/middlewares/filesystem/prompt.go:44-50]().

### read_file
Reads file content.
- **Pagination**: Supports `offset` and `limit` to prevent context overflow [adk/filesystem/backend.go:61-76]().
- **Default Limit**: The tool layer applies a default limit of 2000 lines if not specified [adk/middlewares/filesystem/filesystem_test.go:201-209]().
- **Multi-modal**: Supports reading images and PDFs (via `MultiModalReadRequest`) if the backend supports it [adk/middlewares/filesystem/prompt.go:92-96]().

### write_file
Writes complete file contents to the filesystem, creating or overwriting existing paths [adk/middlewares/filesystem/prompt.go:121-125]().

### edit_file
Performs exact string replacement.
- **Safety**: Fails if `old_string` is not unique in the file, unless `ReplaceAll` is true [adk/filesystem/backend.go:161-178]().
- **Pre-requisite**: The LLM must have called `read_file` at least once before editing to ensure it has current context [adk/middlewares/filesystem/prompt.go:104-104]().

### glob
Performs wildcard-based pattern matching on file paths across the directory tree using `doublestar` syntax [adk/filesystem/backend.go:138-150]().

### grep
Performs regex-based pattern searching over file contents with optional context lines (`BeforeLines` / `AfterLines`) [adk/filesystem/backend.go:87-136]().

### execute
Runs shell commands. It is mutually exclusive between standard `Shell` and `StreamingShell` implementations [adk/middlewares/filesystem/filesystem.go:153-164]().

Sources: [adk/middlewares/filesystem/filesystem.go:39-47](), [adk/filesystem/backend.go:61-178](), [adk/middlewares/filesystem/prompt.go:44-125]()

## Large Tool Result Offloading

The `toolResultOffloading` middleware monitors tool outputs and optimizes context consumption [adk/middlewares/filesystem/large_tool_result.go:42-63]().

1. **Threshold Check**: If `len(result) > TokenLimit * 4` (approximate byte-to-token ratio), offloading is triggered [adk/middlewares/filesystem/large_tool_result.go:104-104]().
2. **Path Generation**: A file path is generated via `LargeToolResultOffloadingPathGen`, defaulting to `/large_tool_result/{ToolCallID}` [adk/middlewares/filesystem/large_tool_result.go:53-57]().
3. **Persistence**: The full result is written to the `Backend` [adk/middlewares/filesystem/large_tool_result.go:124-130]().
4. **LLM Notification**: The LLM receives a message explaining that the result was too large, providing the file path, and a 10-line sample of the content [adk/middlewares/filesystem/large_tool_result.go:103-122]().

Sources: [adk/middlewares/filesystem/large_tool_result.go:42-136](), [adk/middlewares/filesystem/prompt.go:27-34]()

---

# Page: Cross-Cutting Concerns

# Cross-Cutting Concerns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [callbacks/handler_builder.go](callbacks/handler_builder.go)
- [callbacks/interface.go](callbacks/interface.go)
- [callbacks/interface_test.go](callbacks/interface_test.go)
- [components/document/callback_extra_loader.go](components/document/callback_extra_loader.go)
- [components/embedding/callback_extra.go](components/embedding/callback_extra.go)
- [components/indexer/callback_extra.go](components/indexer/callback_extra.go)
- [components/retriever/callback_extra.go](components/retriever/callback_extra.go)
- [flow/agent/react/callback.go](flow/agent/react/callback.go)

</details>



This document describes systems that span multiple layers of the Eino architecture, providing capabilities that apply uniformly across components, graphs, agents, and tools. These systems enable observability, configuration, state management, and control flow without requiring changes to core business logic.

Cross-cutting concerns in Eino include:
- **Callback System**: Aspect-oriented monitoring and instrumentation (detailed in [Callback and Aspect System](#7.1))
- **Options Pattern**: Hierarchical configuration propagation (detailed in [Options and Configuration System](#7.2))
- **Interrupt Architecture**: Unified pause/resume capabilities (detailed in [Interrupt System Architecture](#7.3))

For information about graph execution and state persistence, see [Graph Execution System](#4). For tool-specific middleware, see [Tool Middleware and Options](#5.3). For agent-specific middleware, see [Agent Middleware and Configuration](#6.2).

## Architecture Overview

The cross-cutting systems integrate at multiple levels of the framework, from low-level component execution to high-level agent orchestration.

Title: "Cross-Cutting Systems Integration Overview"
```mermaid
graph TB
    subgraph "ApplicationLayer"
        UserCode["User Application Code"]
        SessionVals["Session Values map[string]any"]
    end
    
    subgraph "AgentLayer"
        AgentRun["Agent.Run() adk/chatmodel.go"]
        AgentMiddleware["AgentMiddleware BeforeChatModel, AfterChatModel"]
        AgentOpts["AgentRunOption WithSessionValues"]
    end
    
    subgraph "GraphComposition"
        GraphRun["Graph.Invoke/Stream compose/graph_run.go"]
        GraphOpts["compose.Option DesignateNode"]
        BranchLogic["Branch Logic Conditional Routing"]
    end
    
    subgraph "ComponentExecution"
        ChatModel["ChatModel.Generate components/model"]
        ToolNode["ToolsNode.Invoke compose/tool_node.go"]
        Lambda["Lambda Functions"]
    end
    
    subgraph "CallbackSystem"
        InitCB["callbacks.InitCallbacks callbacks/aspect_inject.go"]
        OnStart["OnStart/OnEnd/OnError internal/callbacks/inject.go"]
        HandlerChain["Handler Chain Global + Local"]
        CBManager["manager struct internal/callbacks/manager.go"]
    end
    
    subgraph "ContextInfrastructure"
        CtxProp["Context Propagation context.Context"]
        RunInfo["callbacks.RunInfo Name, Type, Component"]
        SessionCtx["Session Context AddSessionValue/GetSessionValue"]
    end
    
    UserCode --> AgentRun
    UserCode --> GraphRun
    SessionVals --> AgentOpts
    
    AgentRun --> AgentMiddleware
    AgentRun --> SessionCtx
    AgentOpts --> GraphOpts
    
    AgentMiddleware --> GraphRun
    GraphRun --> BranchLogic
    GraphRun --> ChatModel
    GraphRun --> ToolNode
    GraphRun --> Lambda
    
    ChatModel --> OnStart
    ToolNode --> OnStart
    Lambda --> OnStart
    
    InitCB --> CBManager
    CBManager --> HandlerChain
    HandlerChain --> OnStart
    
    OnStart --> RunInfo
    RunInfo --> CtsProp[CtxProp]
    SessionCtx --> CtsProp
    
    CtsProp --> ChatModel
    CtsProp --> ToolNode
    CtsProp --> Lambda
```
Sources: [compose/utils.go:1-175](), [internal/callbacks/inject.go:1-105](), [callbacks/aspect_inject.go:1-174](), [internal/callbacks/manager.go:1-70]()

---

## 7.1. Callback and Aspect System

The callback system provides aspect-oriented programming (AOP) capabilities for monitoring, logging, and modifying execution at well-defined lifecycle points. Handlers implement the `callbacks.Handler` interface [callbacks/interface.go:85]() and can be registered globally via `callbacks.AppendGlobalHandlers` [callbacks/interface.go:103]() or per-invocation using compose options. Developers can also construct custom handlers using `callbacks.HandlerBuilder` [callbacks/handler_builder.go:54]() and `callbacks.NewHandlerBuilder` [callbacks/handler_builder.go:107]().

For deep technical details on the `callbacks.Handler` interface, `OnStart`/`OnEnd`/`OnError`/stream variants, `callbacks.HandlerBuilder`, aspect injection, global handlers (`callbacks.GlobalHandlers`), template helpers (`utils/callbacks`), and component `callback_extra` types (such as `embedding.CallbackInput` [components/embedding/callback_extra.go:50]() and `retriever.CallbackInput` [components/retriever/callback_extra.go:25]()), see [Callback and Aspect System](#7.1).

Title: "Callback Processing and Handler Execution Lifecycle"
```mermaid
graph TB
    subgraph "CallbackInitialization"
        GlobalCB["callbacks.GlobalHandlers []Handler"]
        InitCB["InitCallbacks callbacks/aspect_inject.go"]
        Manager["manager struct internal/callbacks/manager.go"]
    end
    
    subgraph "ExecutionFlow"
        GraphStart["Graph Execution Start"]
        NodeInit["initNodeCallbacks compose/utils.go"]
        CompExec["Component Execute"]
    end
    
    subgraph "CallbackInvocation"
        OnStartCall["OnStart callbacks/aspect_inject.go"]
        OnEndCall["OnEnd callbacks/aspect_inject.go"]
        OnErrorCall["OnError callbacks/aspect_inject.go"]
        StreamStart["OnStartWithStreamInput callbacks/aspect_inject.go"]
        StreamEnd["OnEndWithStreamOutput callbacks/aspect_inject.go"]
    end
    
    subgraph "HandlerProcessing"
        ExtractH["Extract Handlers internal/callbacks/inject.go"]
        CheckTiming["TimingChecker.Needed callbacks/handler_builder.go"]
        InvokeH["handler.OnStart/OnEnd/OnError internal/callbacks/inject.go"]
    end
    
    subgraph "ContextManagement"
        RunInfo["callbacks.RunInfo Name, Type, Component"]
        ManagerCtx["Manager in Context"]
        PropagateCtx["Context Propagation"]
    end
    
    GlobalCB --> Manager
    InitCB --> Manager
    Manager --> ManagerCtx
    
    GraphStart --> NodeInit
    NodeInit --> ManagerCtx
    NodeInit --> RunInfo
    
    NodeInit --> CompExec
    CompExec --> OnStartCall
    CompExec --> OnEndCall
    CompExec --> OnErrorCall
    CompExec --> StreamStart
    CompExec --> StreamEnd
    
    OnStartCall --> ExtractH
    OnEndCall --> ExtractH
    OnErrorCall --> ExtractH
    
    ExtractH --> CheckTiming
    CheckTiming --> InvokeH
    
    InvokeH --> PropagateCtx
    PropagateCtx --> CompExec
```
Sources: [callbacks/interface.go:85-105](), [callbacks/handler_builder.go:54-163](), [internal/callbacks/inject.go:74-105](), [callbacks/aspect_inject.go:54-174]()

---

## 7.2. Options and Configuration System

The options pattern enables hierarchical configuration where options can be specified at the top level and automatically propagated to nested components. It supports component-specific options (such as `WithChatModelOption` or `WithToolOption`) and targeted node designation via `DesignateNode` or `DesignateNodeWithPath` in graph composition.

For detailed documentation on the Option pattern, graph add-node options, and `GetImplSpecificOptions`, see [Options and Configuration System](#7.2).

Sources: [compose/utils.go:177-207](), [callbacks/interface.go:43-60](), [components/embedding/callback_extra.go:49-97]()

---

## 7.3. Interrupt System Architecture

Eino provides a unified interrupt architecture across graphs, tools, and agents. This system allows pausing execution (e.g., for human-in-the-loop approval or tool rerun state) and resuming with saved state using `InterruptSignal` types, address segments, and interrupt contexts.

For the full architecture of signals, propagation, `CompositeInterrupt`, and the human-in-the-loop pattern, see [Interrupt System Architecture](#7.3).

Sources: [callbacks/interface.go:17-145](), [internal/callbacks/inject.go:163-193](), [compose/utils.go:177-207]()

---

# Page: Callback and Aspect System

# Callback and Aspect System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [callbacks/aspect_inject.go](callbacks/aspect_inject.go)
- [callbacks/aspect_inject_test.go](callbacks/aspect_inject_test.go)
- [callbacks/doc.go](callbacks/doc.go)
- [callbacks/handler_builder.go](callbacks/handler_builder.go)
- [callbacks/interface.go](callbacks/interface.go)
- [callbacks/interface_test.go](callbacks/interface_test.go)
- [components/document/callback_extra_loader.go](components/document/callback_extra_loader.go)
- [components/embedding/callback_extra.go](components/embedding/callback_extra.go)
- [components/indexer/callback_extra.go](components/indexer/callback_extra.go)
- [components/model/agentic_callback_extra.go](components/model/agentic_callback_extra.go)
- [components/model/agentic_callback_extra_test.go](components/model/agentic_callback_extra_test.go)
- [components/prompt/agentic_callback_extra.go](components/prompt/agentic_callback_extra.go)
- [components/prompt/agentic_callback_extra_test.go](components/prompt/agentic_callback_extra_test.go)
- [components/prompt/agentic_chat_template.go](components/prompt/agentic_chat_template.go)
- [components/prompt/callback_extra_test.go](components/prompt/callback_extra_test.go)
- [components/retriever/callback_extra.go](components/retriever/callback_extra.go)
- [compose/utils.go](compose/utils.go)
- [flow/agent/react/callback.go](flow/agent/react/callback.go)
- [internal/callbacks/inject.go](internal/callbacks/inject.go)
- [internal/callbacks/manager.go](internal/callbacks/manager.go)
- [utils/callbacks/template.go](utils/callbacks/template.go)
- [utils/callbacks/template_test.go](utils/callbacks/template_test.go)

</details>



The callback and aspect system provides an aspect-oriented programming (AOP) mechanism for observing and executing custom logic at key lifecycle points (start, end, error, and stream variants) for components, graph nodes, and agents throughout the Eino framework without modifying their core implementations.

---

## 1. Core Callback Interfaces and Data Structures

The foundation of the callback system lies in the `callbacks.Handler` interface and associated data structures that track execution context, component identity, and lifecycle timings.

### `callbacks.Handler` and `CallbackTiming`

The `callbacks.Handler` interface defines five callback methods corresponding to different lifecycle events [callbacks/interface.go:62-85]():

- `OnStart(ctx, runInfo, input)`: Invoked before non-streaming component execution begins.
- `OnEnd(ctx, runInfo, output)`: Invoked after successful non-streaming execution.
- `OnError(ctx, runInfo, err)`: Invoked when component execution returns a non-nil error.
- `OnStartWithStreamInput(ctx, runInfo, streamInput)`: Invoked before streaming input is consumed (Collect/Transform paradigms).
- `OnEndWithStreamOutput(ctx, runInfo, streamOutput)`: Invoked after streaming output is produced (Stream/Transform paradigms).

These events are driven by the `CallbackTiming` enumeration [callbacks/interface.go:107-134]():

```go
const (
	TimingOnStart CallbackTiming = iota
	TimingOnEnd
	TimingOnError
	TimingOnStartWithStreamInput
	TimingOnEndWithStreamOutput
)
```

### `RunInfo` Structure

`RunInfo` metadata describes the entity that triggered a callback, allowing handlers to filter execution based on node names, implementation types, or component categories [callbacks/interface.go:23-41]():

- `Name` (`string`): Business-meaningful name (e.g., node name in a graph).
- `Type` (`string`): Implementation identity (e.g., `"OpenAI"`), set via `components.Typer`.
- `Component` (`components.Component`): Category constant (e.g., `components.ComponentOfChatModel`, `components.ComponentOfGraph`).

Title: Code Entity Space Bridge: Callback Interfaces and Handlers
```mermaid
graph TB
    subgraph "Interface_Definitions [callbacks/interface.go]"
        Handler["callbacks.Handler"]
        Timing["callbacks.CallbackTiming"]
        RunInfo["callbacks.RunInfo"]
    end
    
    subgraph "Builders_And_Helpers [utils/callbacks, callbacks]"
        HandlerBuilder["NewHandlerBuilder()"]
        HandlerHelper["utils/callbacks.HandlerHelper"]
    end
    
    subgraph "Execution_Engine [internal/callbacks]"
        OnEngine["callbacks.On(...)"]
        Manager["internal/callbacks.manager"]
    end
    
    HandlerBuilder -->|"Produces"| Handler
    HandlerHelper -->|"Produces"| Handler
    Handler --> OnEngine
    RunInfo --> OnEngine
    Timing --> OnEngine
    Manager -->|"Stores"| RunInfo
```
Sources: [callbacks/interface.go:23-134](), [callbacks/aspect_inject.go:74-129]()

---

## 2. Aspect Injection and Lifecycle Execution

Component implementations and graph runners invoke callbacks using aspect injection functions provided by the `callbacks` package [callbacks/aspect_inject.go:74-129]() and internal helpers [internal/callbacks/inject.go:74-203]().

### Aspect Injection Functions

Component developers invoke these wrappers inside their execution methods to trigger registered handlers:

```go
// Example: Manual aspect injection inside a component
ctx = callbacks.OnStart(ctx, &model.CallbackInput{Messages: input})
resp, err := m.doGenerate(ctx, input, opts...)
if err != nil {
    callbacks.OnError(ctx, err)
    return nil, err
}
callbacks.OnEnd(ctx, &model.CallbackOutput{Message: resp})
```

The underlying execution engine `callbacks.On` [internal/callbacks/inject.go:74-105]() extracts the callback manager from the context, evaluates whether the handler requires the specific timing via `TimingChecker`, and dispatches the execution:
- `OnStart` and `OnStartWithStreamInput` execute handlers in **reverse registration order** (LIFO) to match middleware wrapping conventions [callbacks/aspect_inject.go:59-60]().
- `OnEnd`, `OnError`, and `OnEndWithStreamOutput` execute handlers in **normal registration order** (FIFO) [callbacks/aspect_inject.go:81-82]().

Title: Code Entity Space Bridge: Execution and Stream Flows
```mermaid
graph TB
    subgraph "Composition_Layer [compose/utils.go]"
        RunWithCB["compose.runWithCallbacks"]
        InvokeWithCB["compose.invokeWithCallbacks"]
        StreamWithCB["compose.streamWithCallbacks"]
    end
    
    subgraph "Aspect_Injection [callbacks/aspect_inject.go]"
        CBStart["callbacks.OnStart"]
        CBEnd["callbacks.OnEnd"]
        CBError["callbacks.OnError"]
    end
    
    subgraph "Internal_Engine [internal/callbacks/inject.go]"
        InternalOn["internal/callbacks.On"]
        StartHandle["internal/callbacks.OnStartHandle"]
        EndHandle["internal/callbacks.OnEndHandle"]
        StreamHandle["internal/callbacks.OnWithStreamHandle"]
    end
    
    RunWithCB --> CBStart
    RunWithCB --> CBEnd
    RunWithCB --> CBError
    CBStart --> InternalOn
    CBEnd --> InternalOn
    InternalOn --> StartHandle
    InternalOn --> EndHandle
    InternalOn --> StreamHandle
```
Sources: [callbacks/aspect_inject.go:74-129](), [internal/callbacks/inject.go:72-203](), [compose/utils.go:100-150]()

---

## 3. Context Management and Global Handlers

The callback infrastructure maintains state via `context.Context` keys (`CtxManagerKey`, `CtxRunInfoKey`) managed through immutable context transformations [internal/callbacks/manager.go:21-70]().

### Initialization and Propagation

- `callbacks.InitCallbacks(ctx, info, handlers...)`: Completely replaces any existing callback manager in the context with a new one containing the specified `RunInfo` and handlers [internal/callbacks/inject.go:27-34]().
- `callbacks.ReuseHandlers(ctx, info)`: Creates a new context inheriting existing handlers while updating the `RunInfo` [callbacks/aspect_inject.go:156-158]().
- `callbacks.EnsureRunInfo(ctx, typ, comp)`: Ensures a valid `RunInfo` exists in the context, initializing one if absent [callbacks/aspect_inject.go:139-141]().

### Global Handlers

Process-wide instrumentation (such as metrics or tracing) can be registered globally via `callbacks.AppendGlobalHandlers` [callbacks/interface.go:103-105]():

```go
// Register global handlers at program initialization
callbacks.AppendGlobalHandlers(myTracingHandler)
```

Global handlers are automatically prepended to any per-invocation handlers created via `compose.WithCallbacks` [internal/callbacks/manager.go:32-45]().

Sources: [callbacks/aspect_inject.go:131-174](), [internal/callbacks/inject.go:27-70](), [internal/callbacks/manager.go:24-70]()

---

## 4. Handler Builders and Template Helpers

### `HandlerBuilder`

The `HandlerBuilder` allows developers to implement only the callback methods they need without boilerplate. It automatically implements `TimingChecker` to disable unused timings, avoiding unnecessary overhead [callbacks/interface.go:136-141]():

```go
handler := callbacks.NewHandlerBuilder().
    OnStartFn(func(ctx context.Context, info *callbacks.RunInfo, input callbacks.CallbackInput) context.Context {
        // Custom on-start logic
        return ctx
    }).
    Build()
```

### `utils/callbacks.HandlerHelper`

For complex workflows involving diverse component types, `utils/callbacks.NewHandlerHelper()` provides a fluent builder to route callback events to component-specific sub-handlers [utils/callbacks/template.go:37-78]():

```go
helper := utils.NewHandlerHelper().
    ChatModel(&ModelCallbackHandler{
        OnStart: func(ctx context.Context, runInfo *callbacks.RunInfo, input *model.CallbackInput) context.Context {
            // Chat model specific handling
            return ctx
        },
    }).
    Tool(&ToolCallbackHandler{...}).
    Handler()
```

Sources: [utils/callbacks/template.go:37-78](), [callbacks/interface.go:136-141]()

---

## 5. Component Callback Extra Types and Type Conversion

Because `CallbackInput` and `CallbackOutput` are generic `any` values (`callbacks.CallbackInput` / `callbacks.CallbackOutput`), component packages provide concrete typed extra structures and conversion helpers [components/model/agentic_callback_extra.go:36-94](), [components/prompt/agentic_callback_extra.go:25-70]().

### Model Callback Extras

For chat models and agentic models, inputs and outputs are wrapped with configuration and token usage details:

```go
// Example conversion in a callback handler
modelInput := model.ConvCallbackInput(input)
if modelInput != nil {
    // Access messages, tools, extra
}

agenticInput := model.ConvAgenticCallbackInput(input)
if agenticInput != nil {
    // Access agentic messages and config
}
```

### Prompt Callback Extras

Prompt and chat template components provide similar conversion helpers for variables and template definitions:

```go
promptInput := prompt.ConvCallbackInput(input)
// or for agentic prompts:
agenticPromptInput := prompt.ConvAgenticCallbackInput(input)
```

Sources: [components/model/agentic_callback_extra.go:36-94](), [components/prompt/agentic_callback_extra.go:25-70]()

---

# Page: Options and Configuration System

# Options and Options and Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/embedding/option.go](components/embedding/option.go)
- [components/indexer/interface.go](components/indexer/interface.go)
- [components/indexer/option.go](components/indexer/option.go)
- [components/indexer/option_test.go](components/indexer/option_test.go)
- [components/model/option.go](components/model/option.go)
- [components/model/option_test.go](components/model/option_test.go)
- [components/retriever/option.go](components/retriever/option.go)
- [compose/graph_add_node_options.go](compose/graph_add_node_options.go)
- [compose/graph_call_options_test.go](compose/graph_call_options_test.go)

</details>



## Purpose and Scope

This document describes the Options and Configuration System in Eino, which provides a unified mechanism for passing runtime configuration to components, nodes, and agents. The system follows the **Option Pattern**, enabling hierarchical targeting of configurations to specific execution contexts while supporting both common (standardized) and implementation-specific (vendor-specific) settings.

The system integrates deeply with the graph execution engine (`compose`), allowing options to flow from a top-level `Invoke` or `Stream` call down to individual components like `ChatModel`, `Retriever`, `Indexer`, or custom `Lambda` nodes.

Sources: [components/model/option.go:22-58](), [components/model/option.go:60-68]()

---

## Option Type Hierarchy

The framework defines several layers of option types, moving from high-level graph execution options down to low-level component implementation configs.

Title: Option Layering and Association Bridging to Code Entities
```mermaid
graph TD
    subgraph "Graph Execution Layer"
        ComposeOption["compose.Option"]
        ComposeOption --> options["options: []any"]
        ComposeOption --> handler["handler: []callbacks.Handler"]
        ComposeOption --> paths["paths: []*NodePath"]
    end
    
    subgraph "Component Interface Layer"
        ModelOpt["model.Option"]
        RetrieverOpt["retriever.Option"]
        EmbeddingOpt["embedding.Option"]
        IndexerOpt["indexer.Option"]
    end
    
    subgraph "Implementation Layer"
        ImplOpt["ImplSpecificOptFn (WrapImplSpecificOptFn)"]
    end

    ComposeOption -- "Wraps" --> ModelOpt
    ComposeOption -- "Wraps" --> RetrieverOpt
    ModelOpt -- "Can contain" --> ImplOpt
    RetrieverOpt -- "Can contain" --> ImplOpt
```

Sources: [components/model/option.go:64-68](), [components/model/option.go:196-200]()

---

## Component-Specific Options and Graph Add-Node Options

Each component type in Eino defines its own `Option` struct and standard constructor functions. These options are divided into **Common Options** (available across all implementations) and **Implementation-Specific Options**. Additionally, graph construction accepts `GraphAddNodeOpt` to configure node-level behavior.

### ChatModel Options
Common options for chat models include temperature, max tokens, tool configuration, and tool choice. These are encapsulated in the `model.Options` struct [components/model/option.go:22-58]().

| Option Constructor | Description | File Reference |
|--------------------|-------------|----------------|
| `WithTemperature(float32)` | Controls randomness of the model | [components/model/option.go:70-77]() |
| `WithMaxTokens(int)` | Limits the length of generated output | [components/model/option.go:79-86]() |
| `WithModel(string)` | Overrides the model name at runtime | [components/model/option.go:88-95]() |
| `WithTools([]*schema.ToolInfo)` | Sets available tools for the call | [components/model/option.go:115-125]() |
| `WithToolChoice(schema.ToolChoice, ...string)` | Constrains tool selection and allowed names | [components/model/option.go:157-164]() |
| `WithAgenticToolChoice(*schema.AgenticToolChoice)` | Sets tool choice specifically for agentic models | [components/model/option.go:168-174]() |
| `WithDeferredTools([]*schema.ToolInfo)` | Tools for server-side search (`defer_loading=true`) | [components/model/option.go:143-152]() |

### Graph Add-Node Options (`GraphAddNodeOpt`)
When assembling graphs, nodes can be configured using options defined in `compose/graph_add_node_options.go`:
- `WithNodeName(string)`: Sets the runtime name of the node [compose/graph_add_node_options.go:49-54]().
- `WithNodeKey(string)`: Sets the node key for chains [compose/graph_add_node_options.go:56-62]().
- `WithInputKey(string)` / `WithOutputKey(string)`: Transforms node input/output mapping against map-based contexts [compose/graph_add_node_options.go:64-80]().
- `WithGraphCompileOptions`: Sets compilation options when a node is an inner `AnyGraph` [compose/graph_add_node_options.go:82-90]().
- `WithStatePreHandler` / `WithStatePostHandler`: Intercepts and modifies node input/output using graph local state [compose/graph_add_node_options.go:92-114]().

Sources: [components/model/option.go:22-58](), [components/model/option.go:70-174](), [compose/graph_add_node_options.go:32-114]()

---

## Hierarchical Targeting with DesignateNode and DesignateNodeWithPath

Options in a graph can be global (applying to all matching components) or targeted (applying only to specific nodes via `DesignateNode` or `DesignateNodeWithPath`). This allows different nodes of the same component type within a single graph (e.g., two different `ChatModel` nodes) to receive distinct configurations.

Title: Option Routing and Node Targeting in Code Entities
```mermaid
graph LR
    subgraph "Execution Runner"
        Invoke["Runner.Invoke(ctx, input, opts...)"]
    end

    subgraph "Targeting Filter"
        Extract["extractOption()"]
        Filter["Filter by NodePath / NodeKey"]
    end

    subgraph "Target Nodes"
        NodeA["ChatModelNode: '2'"]
        NodeB["ChatModelNode: '3'"]
    end

    Invoke --> Extract
    Extract --> Filter
    Filter -- "DesignateNode('2')" --> NodeA
    Filter -- "DesignateNode('3')" --> NodeB
```

Sources: [components/model/option.go:64-68](), [compose/graph_call_options_test.go:136-158]()

---

## Implementation-Specific Options Pattern

Eino allows component implementors (e.g., an OpenAI ChatModel vs. an Anthropic ChatModel) to expose vendor-specific parameters without breaking the common interface.

### The `Wrap` and `Get` Flow
1. **Definition:** Implementors use `WrapImplSpecificOptFn` to wrap a function that modifies their internal config struct [components/model/option.go:196-200]().
2. **Usage:** Users call the vendor-specific option (e.g., `WithUserID(101)`).
3. **Extraction:** Inside the component's implementation, it calls `GetImplSpecificOptions` to retrieve its custom settings [components/model/option_test.go:127-136](), [components/indexer/option.go:95-113]().

```go
// Example of how an implementor uses GetImplSpecificOptions
func (m *MyModel) Generate(ctx context.Context, input []*schema.Message, opts ...model.Option) (*schema.Message, error) {
    // Extract standard options
    common := model.GetCommonOptions(&model.Options{Temperature: &m.defaultTemp}, opts...)
    
    // Extract implementation-specific options
    myOpts := model.GetImplSpecificOptions(&MyOptions{MyParam: "default"}, opts...)
    
    // use common.Temperature, myOpts.MyParam, etc.
}
```

Sources: [components/model/option.go:176-200](), [components/model/option_test.go:110-136](), [components/indexer/option.go:87-113]()

---

## Data Flow: From Call to Component

The following sequence describes how an option provided at the top level reaches the underlying component implementation during execution.

Title: Option Data Flow Sequence
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Graph as "Graph Runner"
    participant Node as "ChatModelNode"
    participant Impl as "Model Implementation"

    User->>Graph: Invoke(ctx, input, WithChatModelOption(WithTemperature(0.7)))
    Graph->>Graph: extractOption(nodeKey, opts...)
    Graph->>Node: runWrapper(ctx, node, input, nodeOpts)
    Node->>Impl: Generate(ctx, messages, modelOpts...)
    Impl->>Impl: GetCommonOptions(base, modelOpts...)
    Impl->>Impl: GetImplSpecificOptions(customBase, modelOpts...)
```

Sources: [components/model/option.go:211-228](), [compose/graph_call_options_test.go:136-161]()

---

## Summary of Key Functions

| Function | Role | Location |
|----------|------|----------|
| `GetCommonOptions` | Merges standard options for a component (Model, Retriever, Indexer, etc.) | [components/model/option.go:211](), [components/indexer/option.go:72]() |
| `GetImplSpecificOptions` | Merges vendor-specific options into a custom struct | [components/indexer/option.go:97](), [components/model/option_test.go:129]() |
| `WrapImplSpecificOptFn` | Allows vendors to create custom options that fit the interface | [components/model/option.go:196](), [components/indexer/option.go:87]() |
| `WithTools` | Standard option to attach tool definitions to a model call | [components/model/option.go:115]() |
| `WithAgenticToolChoice` | Sets specific tool calling behavior for agentic models | [components/model/option.go:168]() |
| `WithInputKey` / `WithOutputKey` | Graph add-node options for key-based data mapping | [compose/graph_add_node_options.go:64-80]() |

Sources: [components/model/option.go](), [components/indexer/option.go](), [compose/graph_add_node_options.go](), [compose/graph_call_options_test.go]()

---

# Page: Interrupt System Architecture

# Interrupt System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/interrupt.go](adk/interrupt.go)
- [adk/interrupt_test.go](adk/interrupt_test.go)
- [adk/react_test.go](adk/react_test.go)
- [compose/interrupt.go](compose/interrupt.go)
- [compose/tool_node.go](compose/tool_node.go)
- [compose/tool_node_test.go](compose/tool_node_test.go)
- [internal/core/address.go](internal/core/address.go)
- [internal/core/interrupt.go](internal/core/interrupt.go)

</details>



## Purpose and Scope

The **Interrupt System** in Eino provides a unified architecture for pausing execution at specific points and resuming later with preserved state. This is a cross-cutting concern that spans the Compose layer (`Graphs`, `Workflows`, `ToolsNode`), Component layer (`Tools`), and the Agent Development Kit (`ADK`).

The system enables:
- **Hierarchical Addressing**: Uniquely identifying execution points across nested graphs, agents, and tool calls using `core.Address` and `core.AddressSegment` [internal/core/address.go:32]().
- **Resumable Primitives**: Three interrupt functions (`Interrupt`, `StatefulInterrupt`, `CompositeInterrupt`) for different component types [compose/interrupt.go:110]().
- **State Persistence**: Checkpoint serialization of graph channels, pending inputs, and component-specific states via `CheckPointStore` [internal/core/interrupt.go:31]().
- **Targeted Resumption**: Allowing users to provide new data to specific interrupted components (e.g., human-in-the-loop approvals) via `ResumeWithData` and context propagation [internal/core/address.go:118]().
- **Safe-Point Cancellation**: Integration with the ADK cancellation system to trigger interrupts at logical boundaries (after model calls or tool calls) [adk/cancel.go:43-63]().

**Related Documentation**: For graph-level checkpointing, see section 4.3. For tool-specific rerun logic, see section 5.4. For agent resumption, see section 6.3.

Sources: [internal/core/address.go:32](), [compose/interrupt.go:110](), [internal/core/interrupt.go:31](), [internal/core/address.go:118](), [adk/cancel.go:43-63]()

---

## Address System

Every execution point in Eino is identified by a hierarchical **Address**. This address is essential for matching resume data to the correct component in a nested execution tree.

### Address Structure

An `Address` is a sequence of `AddressSegment` objects that uniquely locate nodes, agents, or tool calls.

Title: Address Segment Structure and Code Entities
```mermaid
graph TB
    subgraph AddressStructure["Address Type Space"]
        Address["Address (type Address []AddressSegment)"]
        Seg1["AddressSegment[0]"]
        Seg2["AddressSegment[1]"]
    end
    
    subgraph CodeEntities["Code Entity Space"]
        ID["ID: string (internal/core/address.go:71)"]
        Type["Type: AddressSegmentType (internal/core/address.go:73)"]
        SubID["SubID: string (internal/core/address.go:76)"]
        GetCurrentAddress["internal/core/address.go:GetCurrentAddress"]
        AppendAddressSegment["internal/core/address.go:AppendAddressSegment"]
    end
    
    Address --> Seg1
    Address --> Seg2
    Seg1 --> ID
    Seg1 --> Type
    Seg1 --> SubID
    GetCurrentAddress -.-> Address
    AppendAddressSegment -.-> Address
```

**Code Entity Mapping**:
- `Address`: Defined as `[]AddressSegment` in [internal/core/address.go:32]().
- `AddressSegment`: Struct containing `ID`, `Type`, and `SubID` in [internal/core/address.go:69-77]().
- `GetCurrentAddress`: Function to retrieve the current path from `context.Context` [internal/core/address.go:102-108]().
- `AppendAddressSegment`: Extends the context with a new segment and determines if the new path is a resume target [internal/core/address.go:118-187]().

Sources: [internal/core/address.go:28-187]()

---

## Interrupt Primitives

The framework provides three main ways to signal an interruption. All of them return a special error that the execution engine (Graph Runner or Agent Runner) catches to save a checkpoint.

| Primitive | Function | Use Case |
|-----------|----------|----------|
| **Simple Interrupt** | `compose.Interrupt(ctx, info)` | Pauses execution with a user-facing message. No internal state is saved. [compose/interrupt.go:110]() |
| **Stateful Interrupt** | `compose.StatefulInterrupt(ctx, info, state)` | Pauses execution and saves a serializable `state` object to be restored on resume. [compose/interrupt.go:130]() |
| **Composite Interrupt** | `compose.CompositeInterrupt(ctx, info, state, errs...)` | Used by "orchestrator" nodes (like `ToolsNode`) to aggregate multiple sub-interrupts into a single tree. [compose/interrupt.go:139-173]() |

### The Interrupt Signal Tree

Internally, these primitives create a `core.InterruptSignal`. In composite scenarios (like parallel tool calls), these signals form a tree.

Title: Interrupt Signal and Context Flow
```mermaid
graph TD
    subgraph InternalEntity["Code Entity: core.InterruptSignal"]
        IS_ID["ID: string (internal/core/interrupt.go:48)"]
        IS_Addr["Address: Address (internal/core/interrupt.go:49)"]
        IS_Info["InterruptInfo: Info (internal/core/interrupt.go:50)"]
        IS_State["InterruptState: State, LayerSpecificPayload (internal/core/interrupt.go:51)"]
        IS_Subs["Subs: []*InterruptSignal (internal/core/interrupt.go:52)"]
    end

    subgraph UserFacing["Code Entity: core.InterruptCtx"]
        IC_ID["ID: string (internal/core/interrupt.go:132)"]
        IC_Info["Info: any (internal/core/interrupt.go:136)"]
        IC_Root["IsRootCause: bool (internal/core/interrupt.go:138)"]
        IC_Parent["Parent: *InterruptCtx (internal/core/interrupt.go:141)"]
    end

    InternalEntity --"core.ToInterruptContexts"--> UserFacing
```

Sources: [internal/core/interrupt.go:43-54](), [internal/core/interrupt.go:124-138](), [compose/interrupt.go:102-173]()

---

## Resumption Logic

Resuming an interrupted execution involves two distinct concepts: restoring **State** and providing **Resume Data**.

### Retrieving State and Data

Components use core runtime mechanisms to determine their behavior during a resume flow:
- `GetCurrentAddress` / `AppendAddressSegment`: Locates the current position in the execution tree and checks `id2Addr` or `id2ResumeData` in `globalResumeInfo` [internal/core/address.go:102-187]().
- `GetNextResumptionPoints`: Discovers immediate child resumption points under a parent address [internal/core/address.go:189-234]().

### Decision Matrix for Components

When a component starts, it should check its resume context:

| `isResumeTarget` | `hasData` | Action |
|------------------|-----------|--------|
| `false` | `false` | **Re-interrupt**: Return `StatefulInterrupt` to preserve state, as this branch isn't being resumed yet. |
| `true` | `true` | **Direct Resume**: Consume the provided data and continue. |
| `true` | `false` | **Conduit**: This is a composite node (e.g., Graph). Execute children so the resume signal can reach a descendant. |

Sources: [internal/core/address.go:102-234]()

---

## Agent Cancellation and Interrupts

In the ADK (Agent Development Kit), the interrupt system is used to implement **Safe-Point Cancellation**. Instead of a hard kill, the agent can be requested to cancel at the next logical boundary, which triggers an interrupt and saves a checkpoint.

### Cancel Modes
Defined in `adk.CancelMode`:
- `CancelImmediate`: Interrupts as soon as possible.
- `CancelAfterChatModel`: Completes the current LLM call, then interrupts.
- `CancelAfterToolCalls`: Completes the current batch of tool executions, then interrupts.

### Interrupt Absorption
When a cancel signal is active, any business-logic interrupt (like a tool interrupt) is absorbed into the cancellation workflow, ensuring that the resulting checkpoint captures the state of the system during cancellation.

Sources: [adk/interrupt.go:59-159]()

---

## Implementation in ToolsNode

The `ToolsNode` is a primary user of `CompositeInterrupt`. It manages multiple `ToolCall` executions in parallel or sequence.

1.  **Execution**: `ToolsNode` iterates through `ToolCalls` in an `AssistantMessage` [compose/tool_node.go:71-79]().
2.  **Interruption**: If one or more tools return an interrupt error (e.g., via `tool.Interrupt`), the `ToolsNode` collects these errors.
3.  **Aggregation**: It calls `compose.CompositeInterrupt` to bundle all tool-level interrupts, including the `ToolsNode`'s own state (the input message), into a single signal [compose/interrupt.go:139-173]().
4.  **Resumption**: On resume, the `ToolsNode` identifies which specific tool calls need to be re-executed and which can be skipped via address tracking.

Sources: [compose/tool_node.go:71-120](), [compose/interrupt.go:139-173]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/dag.go](compose/dag.go)
- [compose/graph_manager.go](compose/graph_manager.go)
- [compose/graph_manager_test.go](compose/graph_manager_test.go)
- [compose/pregel.go](compose/pregel.go)

</details>



This page covers advanced implementation details and internal mechanisms of the Eino framework. These topics are essential for developers who need to:
- Debug complex execution issues
- Optimize graph performance
- Extend the framework with custom components
- Understand checkpoint/resume internals
- Implement custom concurrency patterns

For basic graph construction and execution patterns, see [Graph Composition System](#3). For checkpoint usage from an application perspective, see [Checkpointing and Interrupts](#4.3).

---

## Architecture Overview

The graph execution system consists of four core subsystems that coordinate concurrent execution, data flow, stream processing, and state persistence. The following diagram maps these system components to their concrete code entities in the codebase:

```mermaid
graph TB
    subgraph "Execution Control Space"
        Runner["runner (compose/graph_run.go)"]
        TaskMgr["taskManager (compose/graph_manager.go)"]
        ChanMgr["channelManager (compose/graph_manager.go)"]
    end
    
    subgraph "Channel Implementation Space"
        Chan["channel interface (compose/graph_manager.go)"]
        DagChan["dagChannel (compose/dag.go)"]
        PregelChan["pregelChannel (compose/pregel.go)"]
    end
    
    subgraph "Persistence Space"
        Ser["InternalSerializer (internal/serialization/)"]
        CP["checkPointer (compose/checkpoint.go)"]
    end
    
    Runner --> TaskMgr
    Runner --> ChanMgr
    ChanMgr --> Chan
    Chan --> DagChan
    Chan --> PregelChan
    Runner -.-> CP
    CP -.-> Ser
```

**Sources**: [compose/graph_manager.go:29-125](), [compose/dag.go:23-60](), [compose/pregel.go:21-34]()

---

## Task Manager Concurrency Model

The `taskManager` coordinates concurrent node execution within a compiled graph. It manages goroutine lifecycles, task submission queues, and completion channels. 

For a deep dive into taskManager internals, task submission queues, parallel vs sequential execution, `cancelCh` monitoring, `needAll` flags, panic recovery, and goroutine lifecycle management, see [Task Manager Concurrency Model](#8.1).

### Core Concurrency Structures

```mermaid
graph LR
    subgraph "Code Entities"
        TM["taskManager (compose/graph_manager.go)"]
        T["task struct (compose/graph_manager.go)"]
        UC["UnboundedChan (internal/)"]
    end
    
    TM -->|"manages runningTasks"| T
    TM -->|"pushes to done queue"| UC
    UC -->|"receives completed"| T
```

**Sources**: [compose/graph_manager.go:269-283](), [compose/graph_run.go:122-130]()

---

## Channel Implementation Details

Channels manage data routing and readiness states between graph nodes. Eino implements distinct channel strategies for different execution semantics (such as DAG vs Pregel models).

For details on the `channel` interface implementation [compose/graph_manager.go:29-38](), `dagChannel` [compose/dag.go:50-60]() vs `pregelChannel` [compose/pregel.go:25-29](), `reportValues`/`reportDependencies`, data vs control predecessors, `FanInMergeConfig` variants [compose/dag.go:62-64](), value merging, and readiness calculation, see [Channel Implementation Details](#8.2).

### Channel State Management

```mermaid
graph TB
    subgraph "Channel Routing Entities"
        CM["channelManager (compose/graph_manager.go)"]
        DC["dagChannel (compose/dag.go)"]
        PC["pregelChannel (compose/pregel.go)"]
        EHM["edgeHandlerManager (compose/graph_manager.go)"]
    end
    
    CM -->|"loads/updates"| DC
    CM -->|"loads/updates"| PC
    DC -->|"handles edges via"| EHM
    PC -->|"handles edges via"| EHM
```

**Sources**: [compose/graph_manager.go:29-125](), [compose/dag.go:23-60](), [compose/pregel.go:21-34]()

---

## Stream Processing Internals

Stream processing allows node outputs to be consumed incrementally without buffering complete results in memory. 

For documentation on `StreamReader.Copy` mechanics, stream concatenation algorithms, `ConcatMessages` implementation, partial tool calls in streams, selection, and stream boxing/merging, see [Stream Processing Internals](#8.3).

**Sources**: [compose/graph_run.go:60-97](), [compose/stream_concat.go:50-88]()

---

## Type System and Validation

The framework performs both compile-time static type checking and runtime dynamic validation to guarantee type safety across graph edges and node boundaries, while the serialization system handles checkpoint persistence.

For details on compile-time type checking, passthrough type inference, `updateToValidateMap`, runtime type converters for `any`-type edges, field mapping validation, error types, and `assignableType` logic, see [Type System and Validation](#8.4).

### Serialization Architecture

```mermaid
graph TB
    subgraph "Type & Serialization Entities"
        CP["checkPointer (compose/checkpoint.go)"]
        Ser["InternalSerializer (internal/serialization/)"]
        Reg["schema.Register (schema/serialization.go)"]
    end
    
    CP -->|"marshals state"| Ser
    Ser -->|"resolves types"| Reg
```

**Sources**: [compose/checkpoint.go:29-118](), [compose/checkpoint.go:186-216]()

---

## Summary

The advanced systems work together to provide robust execution guarantees:

| System | Responsibility | Key Code Entity |
|--------|---------------|-----------------|
| **Task Manager** | Concurrent execution control | `taskManager`, `task` [compose/graph_manager.go]() |
| **Channel System** | Data routing and readiness | `channelManager`, `dagChannel`, `pregelChannel` [compose/graph_manager.go](), [compose/dag.go](), [compose/pregel.go]() |
| **Stream Processing** | Incremental data flow | `streamReader`, stream concat utilities [compose/stream_concat.go]() |
| **Type & Serialization** | Persistence and Safety | `InternalSerializer`, `checkPointer` [compose/checkpoint.go]() |

**Sources**: [compose/graph_manager.go](), [compose/dag.go](), [compose/pregel.go](), [compose/checkpoint.go]()

---

# Page: Task Manager Concurrency Model

# Task Manager Concurrency Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/dag.go](compose/dag.go)
- [compose/graph_manager.go](compose/graph_manager.go)
- [compose/graph_manager_test.go](compose/graph_manager_test.go)
- [compose/graph_run_panic_test.go](compose/graph_run_panic_test.go)
- [compose/pregel.go](compose/pregel.go)

</details>



## Purpose and Scope

This document provides a deep dive into the `taskManager` implementation (`[compose/graph_manager.go]()`), which is the core concurrency control mechanism in Eino's graph execution system. The task manager is responsible for submitting tasks to goroutines, monitoring their completion, and coordinating parallel versus sequential execution modes. It also handles cancellation signals, timeout management, and input persistence for resumable execution.

For information about the overall graph execution lifecycle, see [Execution Engine and Runner](4.1). For details on how tasks are created and channel state is managed, see [Task Manager and Channel System](4.2). For checkpoint and interrupt handling from a higher-level perspective, see [Checkpointing and Interrupts](4.3).

**Sources:** [compose/graph_manager.go:269-554](), [compose/graph_run.go:931-944]()

---

## Task Manager Structure

The `taskManager` struct (`[compose/graph_manager.go]()`) coordinates concurrent task execution within a graph run. It manages goroutine lifecycle, tracks running tasks, and handles cancellation signals.

Title: Task Manager and Task Entity Relationship
```mermaid
graph TB
    subgraph "taskManager_Struct_[compose/graph_manager.go]"
        runWrapper["runWrapper<br/>runnableCallWrapper<br/>(runnableInvoke or runnableTransform)"]
        opts["opts<br/>[]Option<br/>(runtime options)"]
        needAll["needAll<br/>bool<br/>(parallel vs sequential)"]
        num["num<br/>uint32<br/>(running task count)"]
        done["done<br/>*internal.UnboundedChan[*task]<br/>(completion channel)"]
        runningTasks["runningTasks<br/>map[string]*task<br/>(nodeKey → task)"]
        cancelCh["cancelCh<br/>chan *time.Duration<br/>(interrupt signal)"]
        canceled["canceled<br/>bool<br/>(interrupt received)"]
        deadline["deadline<br/>*time.Time<br/>(interrupt timeout)"]
        persistRerunInput["persistRerunInput<br/>bool<br/>(save inputs for rerun)"]
    end
    
    subgraph "task_Struct_[compose/graph_manager.go]"
        ctx["ctx<br/>context.Context"]
        nodeKey["nodeKey<br/>string"]
        call["call<br/>*chanCall"]
        input["input<br/>any"]
        originalInput["originalInput<br/>any<br/>(for persistence)"]
        output["output<br/>any"]
        option["option<br/>[]any"]
        err["err<br/>error"]
        skipPreHandler["skipPreHandler<br/>bool"]
    end
    
    runWrapper --> "task"
    runningTasks --> "task"
    done --> "task"
```

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `runWrapper` | `runnableCallWrapper` | Function pointer to `runnableInvoke` or `runnableTransform` for executing nodes [compose/graph_run.go:99-107]() |
| `needAll` | `bool` | When `true`, waits for all tasks to complete (sequential/DAG mode); when `false`, proceeds as soon as any task completes (Pregel mode) [compose/graph_manager.go:272]() |
| `num` | `uint32` | Count of currently running goroutines [compose/graph_manager.go:274]() |
| `done` | `*internal.UnboundedChan[*task]` | Unbounded channel receiving completed tasks from goroutines [compose/graph_manager.go:275]() |
| `runningTasks` | `map[string]*task` | Maps node keys to their in-flight tasks for tracking [compose/graph_manager.go:276]() |
| `cancelCh` | `chan *time.Duration` | Receives interrupt signals from `WithGraphInterrupt` context [compose/graph_manager.go:278]() |
| `canceled` | `bool` | Set to `true` when interrupt signal is received [compose/graph_manager.go:279]() |
| `deadline` | `*time.Time` | Computed deadline for forced timeout after interrupt [compose/graph_manager.go:280]() |
| `persistRerunInput` | `bool` | When `true`, copies task inputs for restoration after cancellation [compose/graph_manager.go:282]() |

**Sources:** [compose/graph_manager.go:269-283](), [compose/graph_manager.go:257-267](), [compose/graph_run.go:931-944]()

---

## Execution Modes

The task manager (`[compose/graph_manager.go]()`) supports two execution modes controlled by the `needAll` flag, which is derived from the graph's `eager` compilation setting.

### Pregel Mode (needAll = false)

In Pregel mode (`[compose/graph_manager.go]()`), the task manager proceeds as soon as **any single task** completes. This enables iterative execution where each step can trigger the next without waiting for parallel branches to complete.

- **Use Case:** Cyclic graphs, iterative agents, reactive workflows.
- **Behavior:** `wait()` calls `waitOne()` which returns after the first task completion [compose/graph_manager.go:353-379]().
- **Set By:** Default mode or `WithNodeTriggerMode(FirstPredecessor)`.

### DAG Mode (needAll = true)

In DAG mode (`[compose/graph_manager.go]()`), the task manager waits for **all submitted tasks** to complete before proceeding. This ensures all parallel branches finish before the next step.

- **Use Case:** Directed acyclic graphs, parallel fan-out workflows.
- **Behavior:** `wait()` calls `waitAll()` which returns after all tasks complete [compose/graph_manager.go:415-432]().
- **Set By:** `WithNodeTriggerMode(AllPredecessor)`.

Title: Task Manager Wait Logic
```mermaid
stateDiagram-v2
    [*] --> SubmitTasks
    
    state "Pregel_Mode_(needAll=false)" as Pregel {
        SubmitTasks --> WaitOne: "submit(tasks)"
        WaitOne --> ProcessOne: "first task completes"
        ProcessOne --> CalculateNext
    }
    
    state "DAG_Mode_(needAll=true)" as DAG {
        SubmitTasks --> WaitAll: "submit(tasks)"
        WaitAll --> WaitNext: "task completes"
        WaitNext --> WaitAll: "more tasks running"
        WaitNext --> ProcessAll: "all tasks complete"
        ProcessAll --> CalculateNext
    }
    
    CalculateNext --> [*]
```

**Sources:** [compose/graph_manager.go:353-378](), [compose/graph_run.go:931-944]()

---

## Task Submission Flow

The `submit` method (`[compose/graph_manager.go]`) coordinates task submission with several optimizations for common cases.

Title: taskManager.submit Execution Logic
```mermaid
flowchart TD
    Start["submit(tasks)"] --> PreHandler["Run runPreHandler()<br/>for each task"]
    PreHandler --> PreCheck{Pre-handler<br/>failed?}
    PreCheck -->|Yes| MarkFailed["Mark task as failed<br/>Send to done channel"]
    PreCheck -->|No| AddToRunning["Add to runningTasks map"]
    MarkFailed --> AddToRunning
    
    AddToRunning --> AllPreFailed{All tasks<br/>pre-failed?}
    AllPreFailed -->|Yes| Return["return"]
    AllPreFailed -->|No| CheckSync{"num==0 AND<br/>(1 task OR needAll)<br/>AND no cancelCh?"}
    
    CheckSync -->|Yes| SyncExec["Execute first task<br/>synchronously<br/>t.execute(task)"]
    CheckSync -->|No| AsyncAll["For each task:<br/>num++<br/>go t.execute(task)"]
    
    SyncExec --> RemainAsync["For remaining tasks:<br/>num++<br/>go t.execute(task)"]
    RemainAsync --> Return
    AsyncAll --> Return
```

**Synchronous Optimization:**

When conditions are met, the first task executes synchronously (same goroutine as the caller) to avoid goroutine overhead for simple sequential workflows [compose/graph_manager.go:336-350]():

- **Condition 1:** No tasks are currently running (`num == 0`).
- **Condition 2:** Either only one task is submitted, or we're in DAG mode (`needAll`).
- **Condition 3:** No cancellation support is enabled (`cancelCh == nil`).

This optimization is significant for linear chains where each step produces exactly one successor.

**Input Persistence:**

When `persistRerunInput` is `true` (enabled by `WithGraphInterrupt`), task inputs are copied before execution [compose/graph_manager.go:311-318]():

```go
if t.persistRerunInput {
    if sr, ok := currentTask.input.(streamReader); ok {
        copies := sr.copy(2)
        currentTask.originalInput, currentTask.input = copies[0], copies[1]
    } else {
        currentTask.originalInput = currentTask.input
    }
}
```

This allows the graph to restore interrupted tasks with their original inputs during checkpoint resumption.

**Sources:** [compose/graph_manager.go:300-351](), [compose/graph_manager.go:310-318](), [compose/graph_manager.go:336-350]()

---

## Task Execution Lifecycle

Each task executes via the `execute` method (`[compose/graph_manager.go]`), which handles panics and coordinates with the completion channel.

Title: task.execute Lifecycle
```mermaid
stateDiagram-v2
    [*] --> Execute: "t.execute(task)"
    
    state Execute {
        [*] --> InitCallbacks: "initNodeCallbacks"
        InitCallbacks --> RunWrapper: "runWrapper(ctx, action, input, opts)"
        RunWrapper --> Complete: "output, err"
        Complete --> [*]
    }
    
    Execute --> CheckPanic{Panic<br/>occurred?}
    CheckPanic -->|Yes| WrapPanic["output=nil<br/>err=PanicErr"]
    CheckPanic -->|No| SendDone
    WrapPanic --> SendDone
    SendDone["done.Send(task)"] --> [*]
```

**Panic Recovery:**

The `execute` method uses `defer recover()` to catch panics and convert them to errors [compose/graph_manager.go:286-294]():

```go
defer func() {
    panicInfo := recover()
    if panicInfo != nil {
        currentTask.output = nil
        currentTask.err = safe.NewPanicErr(panicInfo, debug.Stack())
    }
    t.done.Send(currentTask)
}()
```

This ensures that panics in node implementations don't crash the entire graph execution.

**Callback Integration:**

Before executing the task, the task manager initializes callback handlers for the current node using `initNodeCallbacks`, which sets up `OnStart`, `OnEnd`, and `OnError` hooks [compose/graph_manager.go:296]().

**Sources:** [compose/graph_manager.go:285-298](), [compose/graph_manager.go:286-294]()

---

## Task Waiting Strategies

The task manager (`[compose/graph_manager.go]()`) provides waiting methods with different semantics.

### wait() - Mode-Dependent Waiting

The `wait()` method delegates to either `waitOne()` or `waitAll()` based on the `needAll` flag [compose/graph_manager.go:353-379]().

**Sources:** [compose/graph_manager.go:353-379]()

### waitOne() - Single Task Completion

Title: waitOne Internal Flow
```mermaid
flowchart TD
    WaitOne["waitOne()"] --> CheckNum{num == 0?}
    CheckNum -->|true| ReturnEmpty["return nil, false, false"]
    CheckNum -->|false| Receive["receive()"]
    
    Receive --> CheckCanceled{canceled<br/>timeout?}
    CheckCanceled -->|true| ReturnCanceled["return nil, false, true"]
    CheckCanceled -->|false| GotTask["task, closed"]
    
    GotTask --> DecNum["num--"]
    DecNum --> DelRunning["delete(runningTasks, key)"]
    DelRunning --> CleanOriginal{originalInput != nil<br/>AND not interrupt?}
    CleanOriginal -->|true| CloseInput["close stream input"]
    CleanOriginal -->|false| CheckError
    
    CloseInput --> CheckError{task.err != nil?}
    CheckError -->|true| SkipPost["return task, true, false"]
    CheckError -->|false| RunPost["runPostHandler()"]
    RunPost --> SkipPost
```

**Key Behaviors:**

1. Returns immediately if no tasks are running [compose/graph_manager.go:382-384]().
2. Waits for one task completion via `receive()` [compose/graph_manager.go:386]().
3. Handles cancellation timeout [compose/graph_manager.go:387-389]().
4. Cleans up `originalInput` streams if not needed for interrupts [compose/graph_manager.go:400-405]().
5. Skips post-handler if task has errors [compose/graph_manager.go:407-409]().
6. Runs post-handler for successful tasks [compose/graph_manager.go:411]().

**Sources:** [compose/graph_manager.go:381-413]()

### waitAll() - Complete Task Set

The `waitAll()` method loops until all running tasks are processed. When a cancellation timeout occurs during `waitAll()`, all remaining running tasks are collected as `canceledTasks` and returned separately from successfully completed tasks [compose/graph_manager.go:415-432]().

**Sources:** [compose/graph_manager.go:415-432]()

---

## Cancellation and Interrupt Mechanism

The task manager supports external interrupts via the `cancelCh` channel, which is populated when `WithGraphInterrupt` is used [compose/graph_call_options.go:72-85]().

### receive() - Interrupt-Aware Reception

The `receive()` method handles interrupt signals while waiting for task completion. It uses three reception modes [compose/graph_manager.go:434-452]():

1. **With Deadline:** When `deadline` is set, uses `receiveWithDeadline()` to enforce timeout [compose/graph_manager.go:454-477]().
2. **With Listening:** When `cancelCh` exists but no deadline, uses `receiveWithListening()` to wait for either task completion or interrupt signal [compose/graph_manager.go:479-522]().
3. **Direct:** When no cancellation support, directly receives from `done` channel via `UnboundedChan.Receive()` [compose/graph_manager.go:434-452]().

**Sources:** [compose/graph_manager.go:434-452](), [compose/graph_manager.go:454-477](), [compose/graph_manager.go:479-522]()

### receiveWithListening() - Dual Channel Wait

This function waits on both the `done` channel and `cancelCh` simultaneously using a `select` statement [compose/graph_manager.go:490-521](). It operates in two phases:
1. **Phase 1:** Wait for either task completion or interrupt signal.
2. **Phase 2:** If interrupted, wait for either task completion or timeout (if timeout specified).

**Sources:** [compose/graph_manager.go:479-522]()

---

## Pre/Post Handler Execution

The task manager executes pre-handlers before task submission and post-handlers after successful completion.

### Pre-Handler Flow

The `runPreHandler()` function executes the `preProcessor` runnable [compose/graph_manager.go:524-538](). It uses `defer recover()` to catch panics and converts them to errors. The `skipPreHandler` flag allows checkpoint restoration to skip pre-handlers for rerun nodes [compose/graph_manager.go:321-323]().

**Sources:** [compose/graph_manager.go:524-538](), [compose/graph_manager.go:320-328]()

### Post-Handler Flow

The `runPostHandler()` function executes the `postProcessor` runnable [compose/graph_manager.go:540-553](). If a task already has an error, the post-handler is skipped to prevent processing invalid output [compose/graph_manager.go:407-409]().

**Sources:** [compose/graph_manager.go:540-553](), [compose/graph_manager.go:407-412]()

---

## Input Persistence for Interrupts

When `WithGraphInterrupt` is used, the task manager automatically enables input persistence via the `persistRerunInput` flag [compose/graph_run.go:931-944]().

### Persistence Mechanism

For streaming inputs, `sr.copy(2)` creates two independent stream readers from the original: one is stored in `originalInput` for checkpoint restoration, and the other is used for actual node execution [compose/graph_manager.go:311-318](). For non-streaming inputs, the reference is copied directly to `originalInput`.

### Cleanup After Completion

After task completion, if the task did **not** result in an interrupt error, the `originalInput` is cleaned up. Stream readers are closed to free resources, and the `originalInput` field is set to `nil` [compose/graph_manager.go:400-405]().

**Sources:** [compose/graph_manager.go:311-318](), [compose/graph_manager.go:400-405]()

---

## Integration with Runner

The `runner` initializes the task manager during each graph execution via `initTaskManager()` [compose/graph_run.go:931-944]().

**Mode Selection:**
The `needAll` flag is set based on the graph's `eager` property. If the graph is compiled with `WithNodeTriggerMode(AllPredecessor)`, `eager=false`, so `needAll=true` (DAG mode) [compose/graph_run.go:931-944]().

**Cancellation Support:**
The `cancelVal` is extracted from the context via `getGraphCancel(ctx)`. If `WithGraphInterrupt` was used, `cancelVal` contains the `cancelCh`, which automatically enables `persistRerunInput` for all tasks [compose/graph_run.go:936-942]().

**Sources:** [compose/graph_run.go:931-944](), [compose/graph_call_options.go:72-93]()

---

## Summary

The task manager implements a sophisticated concurrency model that balances performance, flexibility, and robustness:

- **Dual Execution Modes:** Supports both Pregel (reactive) and DAG (parallel) execution patterns.
- **Synchronous Optimization:** Avoids goroutine overhead for simple sequential cases.
- **Graceful Interruption:** Supports external cancellation with configurable timeout behavior.
- **Panic Recovery:** Converts panics to errors to prevent graph-wide failures.
- **Input Persistence:** Automatically preserves inputs for resumable execution after interrupts.
- **Pre/Post Processing:** Coordinates handler execution with proper error handling.

**Sources:** [compose/graph_manager.go:269-554](), [compose/graph_run.go:931-944]()

---

# Page: Channel Implementation Details

# Channel Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/dag.go](compose/dag.go)
- [compose/dag_test.go](compose/dag_test.go)
- [compose/graph_manager.go](compose/graph_manager.go)
- [compose/graph_manager_test.go](compose/graph_manager_test.go)
- [compose/pregel.go](compose/pregel.go)
- [internal/channel.go](internal/channel.go)
- [internal/channel_test.go](internal/channel_test.go)

</details>



This document explains the internal implementation of the channel system that manages data and control flow between nodes in the Eino graph execution engine. Channels are the core abstraction enabling both Pregel-style and DAG execution modes, branch-aware routing, and checkpoint-based resumption.

For information about the higher-level execution system that uses channels, see [Execution Engine and Runner](4.1). For checkpoint mechanics that persist channel state, see [Checkpointing and Interrupts](4.3).

## Channel Interface and Core Types

The `channel` interface defines the contract for managing input values and readiness state for a single graph node `[compose/graph_manager.go:29-38]()`. Each channel tracks values from predecessor nodes, control dependencies, and branch skip states to determine when its associated node is ready to execute.

### Diagram: Channel Interface Implementations
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        Channel["channel interface [compose/graph_manager.go:29]"]
        DagCh["dagChannel struct [compose/dag.go:50]"]
        PregelCh["pregelChannel struct [compose/pregel.go:25]"]
        
        ReportValues["reportValues() [compose/graph_manager.go:30]"]
        ReportDeps["reportDependencies() [compose/graph_manager.go:31]"]
        ReportSkip["reportSkip() [compose/graph_manager.go:32]"]
        Get["get() [compose/graph_manager.go:33]"]
        Convert["convertValues() [compose/graph_manager.go:34]"]
        Load["load() [compose/graph_manager.go:35]"]
        SetMerge["setMergeConfig() [compose/graph_manager.go:37]"]
    end
    
    Channel -. "implemented by" .-> DagCh
    Channel -. "implemented by" .-> PregelCh
    
    DagCh --> ReportValues
    DagCh --> ReportDeps
    DagCh --> ReportSkip
    DagCh --> Get
    DagCh --> Convert
    DagCh --> Load
    DagCh --> SetMerge
    
    PregelCh --> ReportValues
    PregelCh --> ReportDeps
    PregelCh --> ReportSkip
    PregelCh --> Get
    PregelCh --> Convert
    PregelCh --> Load
    PregelCh --> SetMerge
```
Sources: [compose/graph_manager.go:29-38](), [compose/dag.go:50-195](), [compose/pregel.go:25-95]()

### Channel Implementations
Eino provides two distinct channel implementations corresponding to execution paradigms:
- `dagChannel`: Enforces strict dependency ordering where all control and data predecessors must report before readiness [compose/dag.go:50-60]().
- `pregelChannel`: Operates via Pregel semantics where incoming values from active predecessors immediately trigger execution without waiting for static dependency topological closure [compose/pregel.go:25-29]().

Sources: [compose/dag.go:50-60](), [compose/pregel.go:25-29]()

## Channel Manager Architecture

The `channelManager` orchestrates all channels in a graph execution, maintaining the topology and coordinating value and dependency updates across graph nodes `[compose/graph_manager.go:115-125]()`.

### Diagram: Channel Manager and Handlers
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        CM["channelManager [compose/graph_manager.go:115]"]
        Channels["channels map[string]channel [compose/graph_manager.go:117]"]
        Successors["successors map[string][]string [compose/graph_manager.go:119]"]
        DataPred["dataPredecessors map[string]map[string]struct{} [compose/graph_manager.go:120]"]
        ControlPred["controlPredecessors map[string]map[string]struct{} [compose/graph_manager.go:121]"]
        EdgeHandlers["edgeHandlerManager [compose/graph_manager.go:123]"]
        PreNodeHandlers["preNodeHandlerManager [compose/graph_manager.go:124]"]
        
        UpdateValues["updateValues() [compose/graph_manager.go:138]"]
        UpdateDeps["updateDependencies() [compose/graph_manager.go:167]"]
        GetReady["getFromReadyChannels() [compose/graph_manager.go:189]"]
        UpdateAndGet["updateAndGet() [compose/graph_manager.go:207]"]
        ReportBranch["reportBranch() [compose/graph_manager.go:219]"]
    end
    
    CM --> Channels
    CM --> Successors
    CM --> DataPred
    CM --> ControlPred
    CM --> EdgeHandlers
    CM --> PreNodeHandlers
    
    UpdateValues -. "calls" .-> Channels
    UpdateDeps -. "calls" .-> Channels
    GetReady -. "calls" .-> Channels
    UpdateAndGet --> UpdateValues
    UpdateAndGet --> UpdateDeps
    UpdateAndGet --> GetReady
    ReportBranch -. "calls" .-> Channels
```
Sources: [compose/graph_manager.go:115-246]()

### Initialization and Loading
Channels are loaded into the manager via `loadChannels`, which iterates over the registered channel map and invokes `load` on individual channel instances `[compose/graph_manager.go:127-136]()`.

Sources: [compose/graph_manager.go:127-136]()

## Data Flow Mechanics

### Reporting Values
When tasks complete, their output values are sent to successor channels via `updateValues` `[compose/graph_manager.go:138-164]()`. Values are filtered against `dataPredecessors` to drop unexpected outputs and close unused streams `[compose/graph_manager.go:148-156]()`.

### Sequence Diagram: Reporting Values
```mermaid
sequenceDiagram
    participant CM as "channelManager [compose/graph_manager.go:115]"
    participant Ch as "dagChannel [compose/dag.go:50]"
    participant St as "streamReader"
    
    CM->>Ch: reportValues(ins map[string]any) [compose/dag.go:78]
    alt Channel Skipped
        Ch-->>CM: return nil [compose/dag.go:79]
    else Active Channel
        Ch->>Ch: Verify DataPredecessors [compose/dag.go:84]
        Ch->>Ch: Store in Values map [compose/dag.go:88]
    end
```
Sources: [compose/graph_manager.go:138-165](), [compose/dag.go:78-91]()

### Data vs Control Predecessors
The execution engine maintains a strict separation between data and control predecessors:
- **Data Predecessors (`dataPredecessors`)**: Pass payload values into the target channel (`Values map[string]any`) `[compose/dag.go:55]()`.
- **Control Predecessors (`controlPredecessors`)**: Dictate execution sequencing without passing data payloads, tracked via `dependencyState` (`dependencyStateWaiting`, `dependencyStateReady`, `dependencyStateSkipped`) `[compose/dag.go:42-48]`, `[compose/dag.go:54]()`.

Sources: [compose/graph_manager.go:119-121](), [compose/dag.go:42-60]()

## Readiness Calculation

Readiness determines when a node is eligible to execute. The `channelManager` calls `get` on each channel via `getFromReadyChannels` `[compose/graph_manager.go:189-205]()`.

### DAG Channel Readiness (`dagChannel.get`)
A `dagChannel` becomes ready only when:
1. All entries in `ControlPredecessors` are in `dependencyStateReady`.
2. All entries in `DataPredecessors` have been reported (`true`) `[compose/dag.go:138-147]()`.

```go
for _, state := range ch.ControlPredecessors {
    if state == dependencyStateWaiting {
        return nil, false, nil
    }
}
for _, ready := range ch.DataPredecessors {
    if !ready {
        return nil, false, nil
    }
}
```

### Pregel Channel Readiness (`pregelChannel.get`)
A `pregelChannel` becomes ready as long as its `Values` map is non-empty `[compose/pregel.go:57-59]()`.

Sources: [compose/dag.go:128-191](), [compose/pregel.go:55-88]()

## Value Merging and FanInMergeConfig

When multiple predecessors provide inputs to a single node, `mergeValues` combines them according to `FanInMergeConfig` and active merge options `[compose/dag.go:182-190]`, `[compose/pregel.go:79-87]()`.

Supported variants configured via `setMergeConfig` `[compose/dag.go:62]`, `[compose/pregel.go:31]()` include:
- Single value passthrough (when length of values is 1) `[compose/dag.go:178]`, `[compose/pregel.go:74]()`.
- Multi-input aggregation (concatenation, map construction, or replacement based on stream merge parameters like `StreamMergeWithSourceEOF`) `[compose/dag.go:182-190]`, `[compose/pregel.go:79-87]()`.

Sources: [compose/dag.go:59-64](), [compose/dag.go:172-191](), [compose/pregel.go:28-33](), [compose/pregel.go:74-88]()

## Branch Skip Propagation

When conditional execution paths bypass certain nodes, skip signals propagate through `reportSkip` and `reportBranch` `[compose/graph_manager.go:219-246]`, `[compose/dag.go:106-126]()`.

### Sequence Diagram: Skip Propagation
```mermaid
sequenceDiagram
    participant CM as "channelManager [compose/graph_manager.go:115]"
    participant Ch as "dagChannel [compose/dag.go:50]"
    
    CM->>Ch: reportSkip(keys []string) [compose/graph_manager.go:222]
    Ch->>Ch: Mark ControlPredecessors as skipped [compose/dag.go:108]
    Ch->>Ch: Mark DataPredecessors as reported [compose/dag.go:111]
    Ch->>Ch: Evaluate allSkipped condition [compose/dag.go:116]
    Ch-->>CM: return allSkipped bool [compose/dag.go:125]
```
Sources: [compose/graph_manager.go:219-246](), [compose/dag.go:106-126]()

## Task Manager and Unbounded Channels

The internal task scheduling queue utilizes `UnboundedChan` to buffer completed tasks without blocking sender goroutines `[internal/channel.go:21-34]()`.

- `Send` / `TrySend`: Appends items to `buffer` and signals the condition variable `notEmpty` `[internal/channel.go:36-62]()`.
- `Receive`: Blocks on `notEmpty` until items are available or the channel is closed `[internal/channel.go:67-83]()`.
- `Close`: Sets `closed = true` and broadcasts to all waiting receivers `[internal/channel.go:86-94]()`.

Sources: [internal/channel.go:21-94]()

---

# Page: Stream Processing Internals

# Stream Processing Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/generic_helper.go](compose/generic_helper.go)
- [compose/stream_concat.go](compose/stream_concat.go)
- [compose/stream_concat_test.go](compose/stream_concat_test.go)
- [compose/stream_reader.go](compose/stream_reader.go)
- [compose/values_merge.go](compose/values_merge.go)
- [compose/values_merge_test.go](compose/values_merge_test.go)
- [schema/select.go](schema/select.go)
- [schema/stream.go](schema/stream.go)
- [schema/stream_copy_external_test.go](schema/stream_copy_external_test.go)
- [schema/stream_oneof_test.go](schema/stream_oneof_test.go)
- [schema/stream_test.go](schema/stream_test.go)

</details>



## Purpose and Scope

This document details the internal implementation of Eino's stream processing mechanisms, focusing on `schema.StreamReader` and `schema.StreamWriter` lifecycle management, fan-out mechanics (`StreamReader.Copy`), stream multiplexing via `schema/select.go`, stream boxing and merging (`compose.streamReader` and `compose/values_merge.go`), and chunk concatenation algorithms (`compose/stream_concat.go`) including message aggregation and partial tool call handling.

---

## Streaming Architecture and StreamReader

Eino defines its streaming primitives in `schema/stream.go`. The core abstractions are `StreamReader[T]` and `StreamWriter[T]`, which are created via `Pipe[T]` [schema/stream.go:99-102]().

### Reader Types and Internal Dispatch

A `StreamReader[T]` acts as a unified consumer handle that delegates operations to underlying stream implementations based on its `typ` (`readerType`) field [schema/stream.go:168-180]():

| Reader Type | Enum Constant | Implementation Structure | Creation Method |
| :--- | :--- | :--- | :--- |
| **Stream** | `readerTypeStream` | `stream[T]` | `Pipe[T]()` [schema/stream.go:99-102]() |
| **Array** | `readerTypeArray` | `arrayReader[T]` | `StreamReaderFromArray()` [schema/stream.go:166-167]() |
| **MultiStream** | `readerTypeMultiStream` | `multiStreamReader[T]` | `MergeStreamReaders()` [schema/stream.go:167]() |
| **Convert** | `readerTypeWithConvert` | `streamReaderWithConvert[T]` | `StreamReaderWithConvert()` [schema/stream.go:167]() |
| **Child** | `readerTypeChild` | `childStreamReader[T]` | `StreamReader.Copy()` [schema/stream.go:166]() |

Calls to `Recv()` [schema/stream.go:195-210]() and `Close()` [schema/stream.go:230-244]() are dynamically dispatched to the active internal reader instance.

**Sources:** [schema/stream.go:99-102](), [schema/stream.go:168-244]()

---

## Stream Fan-out Mechanics (`StreamReader.Copy`)

The `Copy(n)` method on `StreamReader[T]` allows a single stream to be fanned out into `n` independent consumer streams. Once `Copy` is called, the original reader becomes a multi-consumer coordinator, and direct calls to its `Recv()` should be avoided.

### Implementation and Backpressure

1. **Shared Buffer (`copyMemo`)**: `Copy` allocates a shared memoization structure that intercepts chunks read from the parent source and buffers them.
2. **Independent Consumption**: Each child reader (`childStreamReader[T]`) reads from the shared `copyMemo`. If a child lags behind, chunks accumulate in the buffer.
3. **Automatic Lifecycle Cleanup**: When `SetAutomaticClose()` is configured, the underlying source stream automatically closes once all child readers have either closed or reached `io.EOF` [schema/stream.go:291]().

```mermaid
graph TD
    Parent["schema.StreamReader[T]"] -->|Copy(n)| Memo["schema.copyMemo[T]"]
    Memo --> CSR1["schema.childStreamReader[T] (Index 0)"]
    Memo --> CSR2["schema.childStreamReader[T] (Index 1)"]
    Memo --> CSRN["schema.childStreamReader[T] (Index N)"]

    subgraph "Code Entity Space"
        Parent
        Memo
        CSR1
        CSR2
        CSRN
    end
```

**Sources:** [schema/stream.go:246-281](), [schema/stream_test.go:122-350](), [schema/stream_copy_external_test.go:32-155]()

---

## Stream Selection and Multiplexing (`schema/select.go`)

To handle concurrent reception from multiple streams (up to `maxSelectNum = 5`) [schema/select.go:19](), Eino implements an internal multiplexing helper `receiveN` [schema/select.go:21-73]().

### Multiplexing Algorithm

`receiveN` dynamically selects an active stream from a list of chosen stream indices using a jump table indexed by `len(chosenList)` [schema/select.go:72]. For `n > 1`, it uses Go's native `select` block over the underlying `items` channels (`<-ss[chosenList[i]].items`) [schema/select.go:29-35]().

```mermaid
graph TD
    Call["schema.receiveN()"] --> CheckLen["Evaluate len(chosenList)"]
    CheckLen --> Case1["Case 1: Direct Read"]
    CheckLen --> Case2["Case 2-5: Go select statement"]
    Case2 --> Chan1["<-ss[chosenList[0]].items"]
    Case2 --> Chan2["<-ss[chosenList[1]].items"]

    subgraph "Code Entity Space"
        Call
        CheckLen
        Case1
        Case2
        Chan1
        Chan2
    end
```

**Sources:** [schema/select.go:19-73]()

---

## Stream Boxing, Merging, and Named Stream Readers

In the graph composition layer (`compose`), streams are boxed into the internal `streamReader` interface to enable type erasure and uniform graph routing [compose/stream_reader.go:26-35]().

### Stream Boxing Interface

The `streamReader` interface defines operations required by graph nodes for fan-in, transformation, and key binding [compose/stream_reader.go:26-35]():
- `copy(n int) []streamReader` [compose/stream_reader.go:27]()
- `getChunkType() reflect.Type` [compose/stream_reader.go:29]()
- `merge([]streamReader) streamReader` [compose/stream_reader.go:30]()
- `mergeWithNames([]streamReader, []string) streamReader` [compose/stream_reader.go:34]()

Concrete streams are wrapped via `streamReaderPacker[T]` [compose/stream_reader.go:37-39]().

### Value and Stream Merging

When multiple graph branches converge, `mergeValues` handles merging either direct values or `streamReader` instances [compose/values_merge.go:39-82](). 
- **Standard Merge**: `s.merge(ss)` combines multiple stream readers into a single unified stream yielding chunks in arrival order [compose/values_merge.go:76].
- **Named Merge with Source EOF**: When `streamMergeWithSourceEOF` is enabled, `mergeWithNames` tracks source identifiers, emitting `SourceEOF` errors so consumers can identify which upstream branch completed [schema/stream.go:56-62](), [compose/values_merge.go:71-74]().

```mermaid
graph TD
    MV["compose.mergeValues()"] --> CheckType{"Is vs[0] streamReader?"}
    CheckType -->|Yes| Unpack["Unpack & Verify Chunk Types"]
    Unpack --> CheckNamed{"streamMergeWithSourceEOF?"}
    CheckNamed -->|Yes| MergeNames["s.mergeWithNames()"]
    CheckNamed -->|No| MergeStandard["s.merge()"]
    CheckType -->|No| MergeDirect["Invoke registered merge func"]

    subgraph "Code Entity Space"
        MV
        CheckType
        Unpack
        CheckNamed
        MergeNames
        MergeStandard
        MergeDirect
    end
```

**Sources:** [compose/values_merge.go:39-82](), [compose/stream_reader.go:26-129]()

---

## Stream Concatenation and ConcatMessages Implementation

Stream concatenation transforms a stream of incremental chunks (e.g., LLM token streams) into a single aggregated result value via `concatStreamReader` [compose/stream_concat.go:50-52]() and `internal.ConcatItems` [compose/stream_concat.go:89]().

### Concatenation Registry and Strategies

The framework maintains a global registry managed through `RegisterStreamChunkConcatFunc` [compose/stream_concat.go:44-46]() mapping types to custom concatenation functions.
- **Strings**: Uses `strings.Builder` with pre-allocated capacity for efficiency.
- **Primitives**: Employs aggregation strategies over items [compose/stream_concat_test.go:43-50]().
- **Maps**: Recursively merges map entries [compose/stream_concat_test.go:121-178]().

### Message Concatenation (`*schema.Message`)

When concatenating streams of `*schema.Message` chunks (e.g., chat model outputs via `concatStreamReader`):
1. **Content Accumulation**: String contents are concatenated sequentially [compose/stream_concat_test.go:92-118]().
2. **Extra Fields**: Map entries in `Message.Extra` are recursively merged [compose/stream_concat_test.go:98-117]().
3. **Tool Calls**: Tool call fragments are tracked by index, accumulating arguments across chunks.

**Sources:** [compose/stream_concat.go:27-95](), [compose/stream_concat_test.go:30-218]()

---

## Partial Tool Calls in Streams

LLM chat models frequently stream tool calls incrementally across multiple chunks. Eino's stream concatenation and tool-handling layers reconstruct these partial calls:

1. **Fragment Identification**: Each tool call chunk carries an index identifying which tool call invocation it belongs to.
2. **Argument String Concatenation**: As argument JSON string fragments arrive across stream iterations, they are appended to the corresponding tool call's argument buffer.
3. **Final Unmarshaling**: Once the stream signals completion (`io.EOF`), the fully concatenated JSON argument string is validated and prepared for execution.

**Sources:** [compose/stream_concat.go:50-95](), [compose/stream_concat_test.go:92-118]()

---

# Page: Type System and Validation

# Type System and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose/error.go](compose/error.go)
- [compose/error_test.go](compose/error_test.go)
- [compose/generic_graph.go](compose/generic_graph.go)
- [compose/graph.go](compose/graph.go)
- [compose/graph_test.go](compose/graph_test.go)
- [compose/introspect.go](compose/introspect.go)
- [compose/runnable.go](compose/runnable.go)
- [compose/utils_test.go](compose/utils_test.go)
- [internal/merge.go](internal/merge.go)

</details>



## Purpose and Scope

This document details the type system, compile-time type checking, passthrough type inference, runtime type conversion, field mapping validation, and error handling mechanisms within Eino's composition layer (`compose`). It covers how the framework guarantees type safety across static graph definitions, dynamically inferred passthrough nodes, and `any`-typed boundaries using internal classes and helper functions.

Sources: [compose/graph.go:1-1219](), [compose/runnable.go:1-539](), [compose/error.go:1-111]()

---

## Type Compatibility Model (`assignableType`)

When building graphs or chains, Eino validates edge type compatibility statically during compilation using `checkAssignable` and classifies type relationships into discrete compatibility states [compose/graph.go:557-568](), [compose/utils_test.go:47-104]().

### assignableType States

```mermaid
graph TB
    Sub["Predecessor Output Type"] --> Check["checkAssignable(input, arg)"]
    SubSucc["Successor Input Type"] --> Check
    
    Check -->|Direct Match or Assignable| Must["assignableTypeMust<br/>(Guaranteed Compatible)"]
    Check -->|Interface or any-type Involved| May["assignableTypeMay<br/>(Runtime Check Required)"]
    Check -->|Incompatible Types| MustNot["assignableTypeMustNot<br/>(Compilation Failure)"]
    
    Must --> DirectPass["Direct Pass-Through<br/>No Wrapper Needed"]
    May --> RuntimeConv["Insert Runtime Type Converter<br/>handled via composableRunnable"]
    MustNot --> CompileErr["Abort Compilation<br/>Type Mismatch Error"]
```

**Sources:** [compose/graph.go:557-568](), [compose/utils_test.go:47-104]()

### Compatibility Matrix

The framework evaluates type pairs using reflection (`reflect.Type`) via `checkAssignable`:

| Predecessor Output | Successor Input | Result State | Action Taken |
|--------------------|-----------------|--------------|--------------|
| Identical Type (`T`) | Identical Type (`T`) | `assignableTypeMust` | Direct data passing |
| Implements Interface | Interface Definition | `assignableTypeMust` | Direct data passing |
| Successor is `any` | Any Type | `assignableTypeMust` | Direct data passing |
| Predecessor is `any` | Concrete Type | `assignableTypeMay` | Insert runtime type assertion |
| Both are interfaces | Interface compatibility | `assignableTypeMay` | Insert runtime interface check |
| Mismatched concrete types | Incompatible | `assignableTypeMustNot` | Fail compilation immediately |

Sources: [compose/graph.go:557-568](), [compose/utils_test.go:47-104]()

---

## Passthrough Node Type Inference and `updateToValidateMap()`

Passthrough nodes (`NewPassthroughNode`) do not declare static input and output types upon instantiation. Instead, Eino infers their types dynamically during graph compilation using the `updateToValidateMap` algorithm [compose/graph.go:524-602]().

### Passthrough Type Propagation Flow

```mermaid
graph TB
    Start["Graph Compilation Initiated"] --> InitMap["Populate toValidateMap<br/>with un-resolved nodes"]
    
    InitMap --> Loop["updateToValidateMap() Iteration Loop"]
    
    Loop --> CheckKnown{Are Both Input &<br/>Output Known?}
    
    CheckKnown -->|Yes| RemoveMap["Remove from toValidateMap<br/>Set hasChanged = true"]
    CheckKnown -->|No| NextEntry["Inspect Adjacent Nodes"]
    
    RemoveMap --> PredNull{Predecessor Type<br/>is nil?}
    
    PredNull -->|Yes| InferFromSucc["Infer Type from Successor:<br/>node.inputType = successor.inputType<br/>node.outputType = node.inputType"]
    PredNull -->|No| SuccNull{Successor Type<br/>is nil?}
    
    SuccNull -->|Yes| InferFromPred["Infer Type from Predecessor:<br/>node.inputType = predecessor.outputType<br/>node.outputType = node.inputType"]
    SuccNull -->|No| ValidateTypes["Validate Compatibility via checkAssignable()"]
    
    InferFromSucc --> Loop
    InferFromPred --> Loop
    ValidateTypes --> Loop
    
    Loop --> HasChanged{hasChanged == true?}
    HasChanged -->|Yes| Loop
    HasChanged -->|No| FinalCheck{toValidateMap Empty?}
    
    FinalCheck -->|Yes| Success["Type Inference Complete"]
    FinalCheck -->|No| Error["Compilation Error:<br/>Cannot Infer Node Types"]
```

**Sources:** [compose/graph.go:524-602]()

---

## Runtime Type Converters and Any-Type Edges

When static analysis yields `assignableTypeMay` (due to `any` types or interface boundaries), Eino wraps execution units in a `composableRunnable` struct that enforces runtime type safety [compose/runnable.go:46-164]().

### Runtime Type Assertion and Nil Handling

During execution (`Invoke`, `Stream`, `Collect`, `Transform`), `runnablePacker` transforms generic inputs into concrete types expected by downstream nodes [compose/runnable.go:81-164](). If an `any` type or untyped `nil` is encountered, `isNilAssignableType` determines whether `nil` is a valid zero value for the target type `I` [compose/runnable.go:72-79](), [compose/runnable.go:120-132]().

```mermaid
graph TB
    InvokeEntry["Invoke(ctx, input any, opts...)"] --> TypeAssert["Assert input.(I)"]
    
    TypeAssert --> Success{Success?}
    
    Success -->|Yes| Execute["Execute Underlying Runnable"]
    Success -->|No| CheckNil{input == nil &&<br/>isNilAssignableType(I)?}
    
    CheckNil -->|Yes| ZeroVal["Initialize Zero Value for I<br/>var i I; in = i"]
    CheckNil -->|No| PanicError["Panic / Error:<br/>newUnexpectedInputTypeErr(inputType, gotType)"]
    
    ZeroVal --> Execute
    PanicError --> ReturnError["Return Type Mismatch Error"]
```

**Sources:** [compose/runnable.go:46-164]()

---

## Field Mapping Validation and Merging

For workflows (`ComponentOfWorkflow`) and structured data routing, Eino validates field mappings (`FieldMapping`, `FromField`, `ToField`, `MapFields`) registered on edges or nodes [compose/graph.go:65-79](). 

When multiple branches converge or fields are aggregated, value merging is handled via `GetMergeFunc` and `RegisterValuesMergeFunc` located in `internal/merge.go` [internal/merge.go:28-60](). If map fields are merged across branches, `mergeMap` validates key uniqueness to prevent runtime overwrite collisions [internal/merge.go:62-81]().

Sources: [compose/graph.go:65-79](), [internal/merge.go:28-81]()

---

## Error Types and Diagnostics (`internalError`)

Error propagation in Eino's composition layer is standardized through `internalError` and helper functions defined in `compose/error.go` [compose/error.go:54-111]().

### Error Propagation Architecture

```mermaid
graph TB
    NodeExec["Node Execution Failure"] --> CheckErr{Is Interrupt Error?}
    
    CheckErr -->|Yes| PassThrough["Return Interrupt Signal Directly"]
    CheckErr -->|No| CheckInternal{Errors.As internalError?}
    
    CheckInternal -->|No| NewIE["Create internalError{<br/>typ: internalErrorTypeNodeRun,<br/>nodePath: [nodeKey],<br/>origError: err}"]
    CheckInternal -->|Yes| Prepend["Prepend nodeKey to<br/>internalError.nodePath"]
    
    NewIE --> Format["Format Error Output:<br/>[NodeRunError] origError<br/>node path: [node1, node2]"]
    Prepend --> Format
```

**Key Error Functions:**
1. **`newUnexpectedInputTypeErr`**: Formats expected vs. received types when type assertions fail [compose/error.go:29-31]().
2. **`wrapGraphNodeError`**: Recursively wraps node failures with hierarchical execution path tracking (`NodePath`) [compose/error.go:62-77]().
3. **`ErrExceedMaxSteps`**: Halts graph execution when step budgets are exhausted [compose/error.go:26-27]().

Sources: [compose/error.go:26-111](), [compose/error_test.go:30-137]()

---

## DAG Cycle and Topological Validation

When compiled in DAG mode (`runTypeDAG`), Eino executes strict structural verification via `validateDAG` [compose/graph.go:48-49](), [compose/graph.go:1042-1091](). If cycles are detected, `findLoops` performs depth-first searches (DFS) to locate the exact cyclic path, aborting compilation and reporting the looping node sequence [compose/graph.go:1096-1147]().

Sources: [compose/graph.go:48-49](), [compose/graph.go:1042-1091](), [compose/graph.go:1096-1147]()

---

# Page: Component Interfaces

# Component Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/model/option.go](components/model/option.go)
- [components/model/option_test.go](components/model/option_test.go)

</details>



This page provides a high-level overview of the standard component interfaces defined in Eino for LLM building blocks. Eino defines standard contracts for components such as chat models, vector embedders, retrievers, indexers, document transformers, prompts, and tools. These interfaces ensure that distinct provider implementations can be swapped seamlessly within graphs and agents while benefiting from automatic streaming, callback instrumentation, and type-safe composition.

## Overview of Component Types

Eino categorizes components into distinct functional roles, identified by the `Component` string enumeration [components/types.go:64-83](). 

| Component Type | Role | Key Interface |
|:---|:---|:---|
| **ChatModel** | Interacts with LLMs for text generation and tool calling. | `model.BaseChatModel` |
| **Embedding** | Converts text into vector representations. | `embedding.Embedder` |
| **Retriever** | Fetches relevant documents based on a query. | `retriever.Retriever` |
| **Indexer** | Stores documents in a vector database or search engine. | `indexer.Indexer` |
| **Loader** | Reads raw content from external sources. | `document.Loader` |
| **Transformer** | Processes, splits, or filters documents. | `document.Transformer` |
| **Tool** | Executable functions that LLMs can invoke. | `tool.BaseTool` |

### Metadata and Control Interfaces

In addition to core execution signatures, components can implement control interfaces:
*   **Typer**: Provides a human-readable identifier name (e.g., "OpenAI") used by DevOps tools and visualizers. The full display name resolves to `{GetType()}{ComponentKind}` [components/types.go:29-31]().
*   **Checker**: Allows a component to declare that it handles its own callback triggers, bypassing the framework's automatic wrappers [components/types.go:50-52]().

### Mapping Natural Language Concepts to Code Entities (Part 1)

The following diagram associates high-level cognitive concepts with their underlying Eino code entities.

**Core Interface Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""TheBrain(LLM)""]
        B[""TheMemory(KnowledgeBase)""]
        C[""TheSenses(DataIngestion)""]
    end

    subgraph "CodeEntitySpace"
        A --> ChatModel[""model.BaseChatModel""]
        A --> ToolCalling[""model.ToolCallingChatModel""]
        
        B --> Retriever[""retriever.Retriever""]
        B --> Indexer[""indexer.Indexer""]
        B --> Embedder[""embedding.Embedder""]
        
        C --> Loader[""document.Loader""]
        C --> Transformer[""document.Transformer""]
    end
```
Sources: [components/types.go:64-83](), [components/document/interface.go:43-45](), [components/document/interface.go:53-55]()

---

## ChatModel and Embedding Interfaces

The `ChatModel` is the foundational component for text generation, supporting both single/batch generation and streaming, alongside tool-calling extensions. Eino uses a robust `Option` pattern that supports both common options (`Temperature`, `MaxTokens`, `TopP`, `Tools`) and implementation-specific options [components/model/option.go:22-58]().

*   **Options & Composability**: Options are immutable and composable [components/model/option.go:60-68](), allowing callers to mix standard parameters (via `GetCommonOptions`) with provider-specific parameters (via `WrapImplSpecificOptFn`) [components/model/option.go:176-200]().
*   **Embeddings**: The `Embedder` interface vectorizes texts to maintain compatibility between storage indexers and query retrievers.

For detailed interface definitions, model variants, and option propagation flows, see [ChatModel and Embedding Interfaces](#9.1).

Sources: [components/model/option.go:22-200]()

---

## Retriever, Indexer, and Document Interfaces

The RAG (Retrieval-Augmented Generation) subsystem defines how raw data sources are ingested, parsed, transformed into chunks, indexed, and retrieved.

### Document Processing Pipeline

The following flow illustrates how documents move through loaders, transformers, and indexers:

**Document Pipeline Diagram**
```mermaid
graph LR
    Source[""document.Source""] --> Loader[""document.Loader.Load()""]
    Loader --> Docs[""[]schema.Document""]
    Docs --> Transformer[""document.Transformer.Transform()""]
    Transformer --> FinalDocs[""[]schema.Document""]
    FinalDocs --> Indexer[""indexer.Indexer.Store()""]
    
    Query[""string""] --> Retriever[""retriever.Retriever.Retrieve()""]
    Retriever --> Docs
```
Sources: [components/document/interface.go:27-29](), [components/document/interface.go:43-45](), [components/document/interface.go:53-55](), [components/indexer/interface.go:38-41]()

*   **Loader & Transformer**: `Loader` fetches raw source bytes or streams [components/document/interface.go:27-45](), while `Transformer` chunks or enriches the resulting documents [components/document/interface.go:53-55]().
*   **Indexer & Retriever**: `Indexer` persists documents to vector stores, and `Retriever` queries them using options like `TopK` and `ScoreThreshold` [components/retriever/option.go:27-37]().

For details on the RAG component ecosystem, schema designs, and utility flows, see [Retriever, Indexer, and Document Interfaces](#9.2).

Sources: [components/document/interface.go:27-55](), [components/indexer/interface.go:38-41](), [components/retriever/option.go:27-37]()

---

## Prompt and ChatTemplate Components

Prompts and chat templates bridge raw user inputs and structured message lists for chat models. They render parameterized templates into concrete `schema.Message` sequences with variable substitution.

### Mapping Prompt Concepts to Code Entities

**Prompt Interface Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""TemplateString""]
        B[""ConversationHistory""]
    end

    subgraph "CodeEntitySpace"
        A --> ChatTemplate[""prompt.ChatTemplate""]
        B --> AgenticChatTemplate[""prompt.AgenticChatTemplate""]
        B --> FromMessages[""prompt.FromMessages""]
    end
```
Sources: [components/prompt/interface.go]()

*   **ChatTemplate**: Provides string or structured template rendering (supporting Go templates, FString, or Jinja2 formats).
*   **Integration**: Templates compile directly into execution graphs as functional nodes, mapping map-based variables to strongly typed message collections.

For details on template interfaces, rendering options, and callback behaviors, see [Prompt and ChatTemplate Components](#9.3).

Sources: [components/prompt/interface.go]()

---
**Sources:**
* [components/types.go:1-84]()
* [components/document/interface.go:27-55]()
* [components/model/option.go:22-200]()
* [components/indexer/interface.go:38-41]()
* [components/retriever/option.go:27-37]()
* [components/prompt/interface.go]()

---

# Page: ChatModel and Embedding Interfaces

# ChatModel and Embedding Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/embedding/interface.go](components/embedding/interface.go)
- [components/model/callback_extra.go](components/model/callback_extra.go)
- [components/model/option.go](components/model/option.go)
- [components/model/option_test.go](components/model/option_test.go)
- [schema/message.go](schema/message.go)
- [schema/message_test.go](schema/message_test.go)

</details>



This page provides a technical overview of the core model and embedding interfaces in Eino, including `model.BaseChatModel`, `model.ToolCallingChatModel`, agentic chat models, `model.Option`, `model.CallbackExtra`, and `embedding.Embedder`. It explains interface definitions, the option system for passing parameters, and how data and options flow through components within the Eino graph and agent systems.

---

## ChatModel Interfaces

Eino defines a tiered set of interfaces for Chat Models to support basic generation, streaming, and advanced tool-calling capabilities.

### Interface Hierarchy

1. **`BaseModel[M]`**: The generic root interface parameterized by message type `M` [components/model/interface.go:36-39]().
2. **`BaseChatModel`**: A type alias for `BaseModel[*schema.Message]`. It provides fundamental `Generate` and `Stream` methods. `Generate` blocks until a complete response is received, while `Stream` returns a `schema.StreamReader` for incremental processing [components/model/interface.go:71-72]().
3. **`ToolCallingChatModel`**: Extends `BaseChatModel` with the capability to bind and call tools, returning a new immutable instance to ensure thread safety when different toolsets are needed for concurrent requests [components/model/interface.go:99-103]().
4. **`AgenticModel`**: A type alias for `BaseModel[*schema.AgenticMessage]`. It uses the `AgenticMessage` protocol for multimodal and reasoning-heavy workflows [components/model/interface.go:109]().

### Data Flow and Interaction

Diagram: "ChatModel Component Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["UserMessages"]
        LLMResponse["AssistantResponse"]
    end

    subgraph "CodeEntitySpace"
        BCM["BaseChatModel"]
        TCCM["ToolCallingChatModel"]
        AM["AgenticModel"]
        
        BCM -->|Generate| LLMResponse
        BCM -->|Stream| Stream["schema.StreamReader"]
        TCCM -->|WithTools| NewTCCM["NewToolCallingChatModel"]
        AM -->|Generate| AgenticResponse["schema.AgenticMessage"]
    end

    UserPrompt --> BCM
    UserPrompt --> AM
    Stream --> LLMResponse
```
Sources: [components/model/interface.go:31-109]()

---

## Model Options and Configuration System

Eino uses a functional option pattern via `Option` and `Options` for both common LLM parameters and implementation-specific settings.

### Common Options
Standard parameters such as `Temperature`, `MaxTokens`, `Model` name, `TopP`, `Stop` words, and `Tools` are defined in the `Options` struct [components/model/option.go:22-58](). These are applied using functional options like `WithTemperature` [components/model/option.go:70-77](), `WithMaxTokens` [components/model/option.go:79-86](), or `WithTools` [components/model/option.go:115-125]().

Specialized tool options include:
* **`WithDeferredTools`**: Registers deferred tools for server-side tool search capabilities [components/model/option.go:138-152]().
* **`WithToolChoice`**: Constrains tool selection in standard ChatModels [components/model/option.go:154-164]().
* **`WithAgenticToolChoice`**: Controls tool execution in AgenticModels [components/model/option.go:166-174]().

### Implementation-Specific Options
Model providers can define custom parameters by wrapping them in `WrapImplSpecificOptFn` [components/model/option.go:196-200](). This allows callers to mix standard Eino options with provider-specific configuration structs in the same call site [components/model/option_test.go:110-136]().

Sources: [components/model/option.go:22-200](), [components/model/option_test.go:27-136]()

---

## Callback Extra and Metadata System

The model component interacts with Eino's callback system using specialized input/output structures to capture execution metadata.

### `CallbackInput` and `CallbackOutput`
* **`TokenUsage` & Details**: `TokenUsage`, `PromptTokenDetails`, and `CompletionTokensDetails` (including `ReasoningTokens`) capture token consumption metrics during generation [components/model/callback_extra.go:25-51]().
* **`Config`**: Defines snapshot parameters like `Model`, `MaxTokens`, `Temperature`, `TopP`, and `Stop` [components/model/callback_extra.go:54-65]().
* **`CallbackInput` / `CallbackOutput`**: Hold messages, tools, tool choices, configurations, and raw extras [components/model/callback_extra.go:68-91]().
* **Conversion Helpers**: `ConvCallbackInput` and `ConvCallbackOutput` allow the execution engine to safely cast generic callback data into model-specific types [components/model/callback_extra.go:93-119]().

Sources: [components/model/callback_extra.go:25-119]()

---

## Embedding Interface (`embedding.Embedder`)

The `Embedder` component is responsible for converting text batches into dense vector representations.

### `Embedder` Interface Definition
Defined in the `embedding` package, it exposes the `EmbedStrings` method [components/embedding/interface.go:37-39]().

| Method | Input Signature | Output Signature | Purpose |
| :--- | :--- | :--- | :--- |
| `EmbedStrings` | `ctx context.Context, texts []string, opts ...Option` | `[][]float64, error` | Converts a batch of strings into dense vector representations. |

### Key Requirements
* **Consistency**: Both `Indexer` and `Retriever` use an `Embedder` to convert documents and queries into vectors. They must share the exact same model instance to prevent dimension or model family mismatches [components/embedding/interface.go:32-34]().
* **Output Ordering**: The returned `embeddings[i]` corresponds directly to `texts[i]`, where the length of each vector matches the underlying model's dimension [components/embedding/interface.go:23-30]().

Sources: [components/embedding/interface.go:17-39]()

---

## Component Options Flow in Graphs and Agents

Options are passed to components across different levels of the Eino hierarchy, propagating through graph nodes and agent wrappers.

### Option Routing in Agents
ReAct agents utilize agent-level options to route configurations to internal components such as `ToolCallingChatModel` and `ToolsNode` [flow/agent/react/option.go:32-172]().

Diagram: "Option Routing in Code Entity Space"
```mermaid
graph TD
    subgraph "ExecutionTrigger"
        Run["agent.Generate"]
    end

    subgraph "OptionRouting"
        WCMO["WithChatModelOptions"]
        WTO["WithToolOptions"]
        WTLS["WithTools"]
    end

    subgraph "InternalComponents"
        CM["ToolCallingChatModel"]
        TN["ToolsNode"]
    end

    Run --> WCMO
    Run --> WTO
    Run --> WTLS
    WCMO -->|ChatModelOption| CM
    WTO -->|ToolsNodeOption| TN
    WTLS -->|WithTools| CM
    WTLS -->|WithToolList| TN
```
Sources: [flow/agent/react/option.go:32-172]()

---

# Page: Retriever, Indexer, and Document Interfaces

# Retriever, Indexer, and Document Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/document/interface.go](components/document/interface.go)
- [components/document/option.go](components/document/option.go)
- [components/document/option_test.go](components/document/option_test.go)
- [components/document/parser/ext_parser.go](components/document/parser/ext_parser.go)
- [components/document/parser/parser_test.go](components/document/parser/parser_test.go)
- [components/embedding/option.go](components/embedding/option.go)
- [components/indexer/interface.go](components/indexer/interface.go)
- [components/indexer/option.go](components/indexer/option.go)
- [components/indexer/option_test.go](components/indexer/option_test.go)
- [components/retriever/interface.go](components/retriever/interface.go)
- [components/retriever/option.go](components/retriever/option.go)
- [flow/indexer/parent/parent.go](flow/indexer/parent/parent.go)
- [flow/indexer/parent/parent_test.go](flow/indexer/parent/parent_test.go)
- [flow/retriever/multiquery/multi_query.go](flow/retriever/multiquery/multi_query.go)
- [flow/retriever/parent/parent.go](flow/retriever/parent/parent.go)
- [flow/retriever/parent/parent_test.go](flow/retriever/parent/parent_test.go)
- [flow/retriever/router/router.go](flow/retriever/router/router.go)
- [flow/retriever/utils/utils.go](flow/retriever/utils/utils.go)
- [internal/gmap/gmap.go](internal/gmap/gmap.go)
- [internal/mock/components/document/document_mock.go](internal/mock/components/document/document_mock.go)
- [schema/document.go](schema/document.go)
- [schema/document_test.go](schema/document_test.go)

</details>



This page documents the core components and data structures used for document management, indexing, and retrieval within the Eino framework. It covers the `schema.Document` definition, the standard component interfaces (`Retriever`, `Indexer`, `Loader`, `Transformer`, `Parser`), and advanced retrieval/indexing utilities (`flow/retriever`, `flow/indexer`).

---

## Document Schema

The `Document` struct is the fundamental unit of information exchange between components in the Eino data pipeline. [schema/document.go:28-29]()

### Document Structure
A `Document` consists of a unique identifier, text content, and an extensible metadata map (`map[string]any`) that preserves provenance across pipeline stages. [schema/document.go:31-47]()

| Field | Type | Description |
| :--- | :--- | :--- |
| `ID` | `string` | Unique identifier for the document. [schema/document.go:42-42]() |
| `Content` | `string` | The actual text content. [schema/document.go:44-44]() |
| `MetaData` | `map[string]any` | A map for storing arbitrary additional information. [schema/document.go:46-46]() |

### Metadata Accessors
Eino provides typed accessor methods to manage well-known metadata keys without requiring manual string key management [schema/document.go:31-36]():

*   **Score**: Relevance score typically assigned by a `Retriever` after ranking results [schema/document.go:83-95](). Accessed via `Document.Score()` and set via `Document.WithScore()`.
*   **SubIndexes**: Routing information for vector stores to partition documents [schema/document.go:54-66](). Accessed via `Document.SubIndexes()` and set via `Document.WithSubIndexes()`.
*   **DenseVector**: `[]float64` representing the document's dense embedding [schema/document.go:168-178](). Accessed via `Document.DenseVector()` and set via `Document.WithDenseVector()`.
*   **SparseVector**: Map of indices (`map[int]float64`) for sparse embeddings [schema/document.go:195-206](). Accessed via `Document.SparseVector()` and set via `Document.WithSparseVector()`.
*   **DSLInfo**: Structured query descriptions for backends supporting filtered search [schema/document.go:139-151](). Accessed via `Document.DSLInfo()` and set via `Document.WithDSLInfo()`.
*   **ExtraInfo**: Additional string-based information [schema/document.go:112-122](). Accessed via `Document.ExtraInfo()` and set via `Document.WithExtraInfo()`.

Sources: [schema/document.go:19-47](), [schema/document.go:54-220]()

---

## Component Interfaces

Eino defines standard component interfaces for the document processing lifecycle.

### Retriever
The `Retriever` fetches relevant documents from a store based on a natural-language query [components/retriever/interface.go:27-32]().

*   **Signature**: `Retrieve(ctx context.Context, query string, opts ...Option) ([]*schema.Document, error)` [components/retriever/interface.go:48-50]()
*   **Behavior**: Returns matching documents ordered by relevance. If `Options.Embedding` is provided, the retriever converts the query to a vector before searching [components/retriever/interface.go:34-36]().

Sources: [components/retriever/interface.go:27-50]()

### Indexer
The `Indexer` stores documents (and optionally their vector embeddings) in a backend for later retrieval [components/indexer/interface.go:25-26]().

*   **Signature**: `Store(ctx context.Context, docs []*schema.Document, opts ...Option) (ids []string, err error)` [components/indexer/interface.go:38-41]()
*   **Behavior**: Accepts a batch of documents and returns assigned IDs [components/indexer/interface.go:28-29](). When `Options.Embedding` is provided, vectors are generated prior to storage [components/indexer/interface.go:29-31]().

Sources: [components/indexer/interface.go:25-41]()

### Document Processing: Loader, Transformer, and Parser
These components handle data ingestion and transformation [components/document/option.go:19-24]():
*   **Loader**: Ingests external raw sources into `Document` instances.
*   **Transformer**: Modifies lists of documents (e.g., chunking, metadata enrichment).
*   **Parser**: Converts raw input formats into structured content, configured via `LoaderOptions.ParserOptions`.

Sources: [components/document/option.go:19-24]()

---

## Data Flow: Ingestion and Retrieval Architecture

The following diagrams bridge the Natural Language Space to the Code Entity Space for both document indexing and query retrieval.

Title: "Document Ingestion Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["RawDocumentSource"]
    end

    subgraph "CodeEntitySpace"
    B["document.Loader"]
    C["document.Parser"]
    D["document.Transformer"]
    E["indexer.Indexer"]
    F["schema.Document"]
    end

    A -- "IngestData" --> B
    B -- "ParseBytes" --> C
    C -- "Produces" --> F
    F -- "ChunkAndProcess" --> D
    D -- "BatchStore" --> E
```
Sources: [components/document/option.go:21-24](), [components/indexer/interface.go:28-41](), [schema/document.go:28-29]()

Title: "Retrieval Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["UserNaturalLanguageQuery"]
    end

    subgraph "CodeEntitySpace"
    B["retriever.Retriever"]
    C["embedding.Embedder"]
    D["schema.Document"]
    E["router.routerRetriever"]
    F["multiquery.multiQueryRetriever"]
    end

    A -- "RouteQuery" --> E
    A -- "ExpandQuery" --> F
    E -- "InvokeRetrieve" --> B
    F -- "ConcurrentRetrieve" --> B
    B -- "EmbedQuery" --> C
    B -- "FetchMatching" --> D
```
Sources: [components/retriever/interface.go:27-50](), [flow/retriever/multiquery/multi_query.go:59-163](), [flow/retriever/router/router.go:77-122]()

---

## Retrieval Utilities (`flow/retriever` and `flow/indexer`)

Eino provides high-level composition flows and utilities built on top of the base component interfaces.

### Multi-Query Retriever
The `multiquery.NewRetriever` expands a single user query into multiple variants using an LLM or custom handler to improve recall [flow/retriever/multiquery/multi_query.go:59-69]():
1.  **Rewrite Chain**: Uses a `ChatModel` (or `RewriteHandler`) to generate alternative queries based on a prompt template [flow/retriever/multiquery/multi_query.go:81-105]().
2.  **Concurrent Execution**: Queries the original retriever (`OrigRetriever`) in parallel for each variant via `utils.ConcurrentRetrieveWithCallback` [flow/retriever/multiquery/multi_query.go:171-176]().
3.  **Fusion**: Merges and deduplicates results using a `FusionFunc` (defaulting to ID-based deduplication) [flow/retriever/multiquery/multi_query.go:45-57](), [flow/retriever/multiquery/multi_query.go:186-194]().

Sources: [flow/retriever/multiquery/multi_query.go:35-194]()

### Router Retriever
The `router.NewRetriever` routes queries to specialized retrievers based on routing logic and merges results [flow/retriever/router/router.go:67-77]():
*   **Router Function**: Evaluates the query to select a subset of registered retrievers [flow/retriever/router/router.go:109-110]().
*   **Fusion Strategy**: Defaults to Reciprocal Rank Fusion (`rrf`) to re-rank and combine retrieved documents across different sources [flow/retriever/router/router.go:33-65]().

Sources: [flow/retriever/router/router.go:33-113]()

### Parent-Child Retrieval and Indexing
This pattern handles the trade-off between small chunks needed for high-precision vector search and large parent documents needed for context generation:
*   **Indexer (`flow/indexer/parent`)**: Splits parent documents into sub-documents via a `Transformer`, assigns sub-IDs, and links them back to the parent ID in metadata.
*   **Retriever (`flow/retriever/parent`)**: Searches for relevant sub-documents and resolves them back to their full parent documents using an `OrigDocGetter`.

Sources: [flow/indexer/parent/parent.go:31-63](), [flow/retriever/parent/parent.go:28-48]()

---

## Concurrency and Callbacks

Eino ensures that complex retrieval flows remain observable and performant through callback integration.

### Concurrent Retrieval
The `utils.ConcurrentRetrieveWithCallback` function executes multiple `RetrieveTask` jobs concurrently, wrapping each execution with `callbacks.OnStart`, `callbacks.OnError`, and `callbacks.OnEnd` [flow/retriever/utils/utils.go:44-72]().

Title: "Retrieval Task Execution Flow"
```mermaid
sequenceDiagram
    participant U as "flow/retriever/utils"
    participant R as "retriever.Retriever"
    participant C as "callbacks.Handler"

    U->>U: "ConcurrentRetrieveWithCallback"
    loop "ForEachRetrieveTask"
        U->>R: "Retriever.Retrieve(ctx, query)"
        activate R
        U->>C: "callbacks.OnStart(ctx, query)"
        R-->>U: "[]*schema.Document, error"
        U->>C: "callbacks.OnEnd(ctx, docs)"
        deactivate R
    end
    U->>U: "sync.WaitGroup.Wait()"
```
Sources: [flow/retriever/utils/utils.go:34-72]()

---

## Component Options Handling

Eino implements a standardized "Wrap/Get" pattern for component options, enabling custom implementations to define their own configuration parameters while exposing a uniform interface signature [components/document/option.go:26-33]().

1.  **Definition**: Implementation defines a private options struct.
2.  **Wrapping**: Option functions use wrappers like `WrapImplSpecificOptFn` or `WrapLoaderImplSpecificOptFn` [components/document/option.go:51-55](), [components/indexer/option.go:87-93](), [components/retriever/option.go:121-127]().
3.  **Extraction**: Inside component methods (`Store`, `Retrieve`, `Load`), implementations extract settings using `GetImplSpecificOptions` alongside `GetCommonOptions` [components/indexer/option.go:65-113](), [components/retriever/option.go:100-147]().

Sources: [components/document/option.go:26-167](), [components/indexer/option.go:21-113](), [components/retriever/option.go:21-147]()

---

# Page: Prompt and ChatTemplate Components

# Prompt and ChatTemplate Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/model/agentic_callback_extra.go](components/model/agentic_callback_extra.go)
- [components/model/agentic_callback_extra_test.go](components/model/agentic_callback_extra_test.go)
- [components/prompt/agentic_callback_extra.go](components/prompt/agentic_callback_extra.go)
- [components/prompt/agentic_callback_extra_test.go](components/prompt/agentic_callback_extra_test.go)
- [components/prompt/agentic_chat_template.go](components/prompt/agentic_chat_template.go)
- [components/prompt/agentic_chat_template_test.go](components/prompt/agentic_chat_template_test.go)
- [components/prompt/callback_extra_test.go](components/prompt/callback_extra_test.go)
- [components/prompt/chat_template.go](components/prompt/chat_template.go)
- [components/prompt/chat_template_test.go](components/prompt/chat_template_test.go)

</details>



## Purpose and Scope
This page documents the prompt and chat template components in the Eino framework (`prompt.ChatTemplate`, `AgenticChatTemplate`, and their default implementations), message formatting mechanics using `FromMessages` and `FromAgenticMessages`, callback extras (`CallbackInput`, `CallbackOutput`, `AgenticCallbackInput`, `AgenticCallbackOutput`), and how chat templates integrate seamlessly into computational graphs and chains (`compose.NewChain` or graph nodes).

---

## 1. Core Interfaces and Structures

Eino defines chat templates as components that take runtime variables (`map[string]any`) and render static message templates into concrete slices of `*schema.Message` or `*schema.AgenticMessage`.

### ChatTemplate (`prompt.ChatTemplate`)
The standard chat template component interface handles text-based messages, multimodal content, and placeholders.

```go
type ChatTemplate interface {
    Format(ctx context.Context, vs map[string]any, opts ...Option) ([]*schema.Message, error)
}
```
* **File Location**: `components/prompt/chat_template.go` (and interface definitions in `schema`)

### DefaultChatTemplate (`prompt.DefaultChatTemplate`)
`DefaultChatTemplate` is the standard implementation of `ChatTemplate` provided by `components/prompt`. It aggregates multiple `schema.MessagesTemplate` items and applies a unified formatting strategy.

```go
type DefaultChatTemplate struct {
    templates  []schema.MessagesTemplate
    formatType schema.FormatType
}
```
* **File Location**: [components/prompt/chat_template.go:28-33]()

### Creation via `FromMessages`
Templates are instantiated using `FromMessages`, which accepts a `schema.FormatType` (`FString`, `GoTemplate`, or `Jinja2`) and a variadic slice of `schema.MessagesTemplate` (such as `schema.SystemMessage`, `schema.UserMessage`, or `schema.MessagesPlaceholder`) [components/prompt/chat_template.go:42-47]():

```go
template := prompt.FromMessages(
    schema.FString,
    schema.SystemMessage("You are a helpful assistant. Context: {context}"),
    schema.MessagesPlaceholder("chat_history", true),
    schema.UserMessage("Question: {question}"),
)
```

Sources: [components/prompt/chat_template.go:27-47]()

---

## 2. Message Formatting and Templating

Eino supports three primary templating syntaxes via `schema.FormatType`:
1. **`schema.FString`**: Python-style `{variable}` formatting.
2. **`schema.GoTemplate`**: Go `text/template` style `{{.variable}}` formatting.
3. **`schema.Jinja2`**: Jinja2-style `{{variable}}` formatting.

### Templating Data Flow
When `Format` is invoked, the template cycles through each `schema.MessagesTemplate`, evaluates variables from the `map[string]any` context, handles placeholder expansions (like injection of history message slices or documents), and produces the final message list.

```mermaid
graph TD
    A["map[string]any (Variables)"] --> C["DefaultChatTemplate.Format()"]
    B["[]schema.MessagesTemplate"] --> C
    C --> D["Iterate Templates"]
    D --> E["FormatType Evaluation (FString / GoTemplate / Jinja2)"]
    E --> F["MessagesPlaceholder Expansion"]
    F --> G["[]*schema.Message Result"]

    sub-Title ["Formatting Data Flow"]
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
Sources: [components/prompt/chat_template.go:49-79](), [components/prompt/chat_template_test.go:28-84]()

---

## 3. Agentic Chat Templates (`AgenticChatTemplate`)

For advanced agent workflows involving structured reasoning, tool calls, and content blocks, Eino provides agentic chat templates.

### Interface & Implementation
* **`AgenticMessagesTemplate`**: Interface implemented by individual agentic message templates.
* **`DefaultAgenticChatTemplate`**: Standard implementation located in `components/prompt/agentic_chat_template.go`.

```go
type DefaultAgenticChatTemplate struct {
    templates  []schema.AgenticMessagesTemplate
    formatType schema.FormatType
}
```
* **File Location**: [components/prompt/agentic_chat_template.go:41-44]()

Created via `FromAgenticMessages`:
```go
at := prompt.FromAgenticMessages(schema.FString, schema.UserAgenticMessage("Hello {val}"))
res, err := at.Format(ctx, map[string]any{"val": "world"})
```
Sources: [components/prompt/agentic_chat_template.go:34-84](), [components/prompt/agentic_chat_template_test.go:41-52]()

---

## 4. Callback Integration and Extras

`DefaultChatTemplate` and `DefaultAgenticChatTemplate` fully integrate with Eino's callback and aspect system (`callbacks` package). 

### Callback Inputs, Outputs, and Conversion Helpers
During formatting, lifecycle hooks are triggered with specialized callback structs:
* **`CallbackInput` / `CallbackOutput`**: Standard chat template callback structures containing `Variables`, `Templates`, and `Result`.
* **`AgenticCallbackInput` / `AgenticCallbackOutput`**: Agentic chat template callback structures containing `Variables`, `Templates`, and `Result` (`[]*schema.AgenticMessage`) [components/prompt/agentic_callback_extra.go:24-42]().
* **Conversion Functions**: `ConvAgenticCallbackInput` and `ConvAgenticCallbackOutput` safely cast raw `callbacks.CallbackInput` and `callbacks.CallbackOutput` interfaces into typed pointers [components/prompt/agentic_callback_extra.go:44-70]().

```mermaid
sequenceDiagram
    participant Caller as Graph / Chain Node
    participant Tpl as DefaultChatTemplate
    participant CB as callbacks Manager

    Caller->>Tpl: Format(ctx, variables)
    Note over Tpl: EnsureRunInfo (ComponentOfPrompt)
    Tpl->>CB: OnStart(ctx, &CallbackInput{Variables, Templates})
    loop For each sub-template
        Tpl->>Tpl: template.Format()
    end
    alt Success
        Tpl->>CB: OnEnd(ctx, &CallbackOutput{Result, Templates})
        Tpl-->>Caller: []*schema.Message, nil
    else Error
        Tpl->>CB: OnError(ctx, err)
        Tpl-->>Caller: nil, err
    end

    sub-Title ["ChatTemplate Callback Lifecycle Sequence"]
    style Caller fill:none,stroke:#000,stroke-width:1px
    style Tpl fill:none,stroke:#000,stroke-width:1px
    style CB fill:none,stroke:#000,stroke-width:1px
```
Sources: [components/prompt/chat_template.go:50-79](), [components/prompt/agentic_callback_extra.go:24-70](), [components/prompt/agentic_chat_template_test.go:70-125]()

---

## 5. Integration into Graphs and Chains

Chat templates act as fundamental nodes in Eino's composition system. They bridge raw input data (such as maps or retrieval results) into structured message slices consumable by `ChatModel` components.

### Chain Composition Example
Using `compose.NewChain`, a chat template can be appended directly between an input map and a chat model:

```go
chain := compose.NewChain[map[string]any, []*schema.Message]()
chain.AppendChatTemplate(template)
chain.AppendChatModel(chatModel)
```

```mermaid
graph LR
    Input["Input (map[string]any)"] --> CT["ChatTemplate Node\n(prompt.DefaultChatTemplate)"]
    CT --> CM["ChatModel Node\n(model.ChatModel)"]
    CM --> Output["Output (*schema.Message)"]

    sub-Title ["Template Integration in Eino Chains"]
    style Input fill:none,stroke:#000,stroke-width:1px
    style CT fill:none,stroke:#000,stroke-width:1px
    style CM fill:none,stroke:#000,stroke-width:1px
    style Output fill:none,stroke:#000,stroke-width:1px
```
Sources: [components/prompt/chat_template.go:35-47]()

---

# Page: Project Infrastructure and Contributing

# Project Infrastructure and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.commit-rules.json](.github/.commit-rules.json)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.golangci.yaml](.golangci.yaml)
- [.licenserc.yaml](.licenserc.yaml)
- [_typos.toml](_typos.toml)
- [compose/branch.go](compose/branch.go)

</details>



This section provides an overview of the repository's tooling, continuous integration (CI) pipelines, linting configurations, testing infrastructure, and project contribution standards for the Eino framework. 

As a PARENT page, this document summarizes the high-level architecture of the project's infrastructure and links to detailed child pages:
- For CI, automated testing, and linting rules, see [CI, Linting, and Testing Infrastructure](#10.1).
- For contribution guidelines, licensing, and commit rules, see [Contributing and Project Conventions](#10.2).

---

## 10.1. CI, Linting, and Testing Infrastructure

The Eino repository uses GitHub Actions for automated unit testing, benchmark evaluations, cross-version compatibility checks, API stability analysis, and pull request compliance validation [.github/workflows/tests.yml:1-110](), [.github/workflows/pr-check.yml:1-42](). Static analysis is enforced using `golangci-lint` [.golangci.yaml:1-148](), license header verification (`skywalking-eyes`) [.github/workflows/pr-check.yml:11-15](), and typo checks (`typos`) [_typos.toml:1-14]().

```mermaid
title "CI Workflow Pipeline and Validation Components"
graph TD
    PR["Pull Request Event"] --> TestWorkflow["GitHub Action: Eino Tests\n.github/workflows/tests.yml"]
    PR --> CheckWorkflow["GitHub Action: Pull Request Check\n.github/workflows/pr-check.yml"]
    
    TestWorkflow --> UnitJob["unit-test\ngo test -race"]
    TestWorkflow --> BenchJob["benchmark-test\ngo test -bench"]
    TestWorkflow --> CompatJob["compatibility-test\nGo 1.19-1.24"]
    TestWorkflow --> ApiDiff["api-compatibility\ngo-apidiff"]

    CheckWorkflow --> LicenseJob["Check License Header\n.licenserc.yaml"]
    CheckWorkflow --> SpellJob["Check Spell\n_typos.toml"]
    CheckWorkflow --> LintJob["Golang CI Lint\n.golangci.yaml"]
    CheckWorkflow --> CommitJob["Commit Message Check\n.commit-rules.json"]
```
*Sources: [.github/workflows/tests.yml:1-110](), [.github/workflows/pr-check.yml:1-42](), [.golangci.yaml:1-148](), [_typos.toml:1-14](), [.licenserc.yaml:1-27]()*

For detailed documentation on coverage thresholds, mock structures under `internal/mock`, and script utilities, refer to [CI, Linting, and Testing Infrastructure](#10.1).

---

## 10.2. Contributing and Project Conventions

Contributions to Eino must adhere to structured commit message conventions, semantic PR titles, and licensing headers [.github/workflows/pr-check.yml:43-156](). The project maintains a strict commit ruleset defining allowed types (`feat`, `fix`, `docs`, `refactor`, etc.) and allowed scopes (`adk`, `compose`, `schema`, `callbacks`, etc.) via `.github/.commit-rules.json` [.github/.commit-rules.json:1-41]().

```mermaid
title "Contribution Governance to Code Subsystems"
graph TD
    Contributor["Developer Contribution"] --> CommitMsg["Commit Message Validation\n.github/.commit-rules.json"]
    CommitMsg --> TypeCheck["Allowed Types:\nfeat, fix, refactor, test, docs"]
    CommitMsg --> ScopeCheck["Allowed Scopes:\nadk, compose, schema, tools"]
    
    Contributor --> PRValidation["PR Title & Semantic Check\naction-semantic-pull-request"]
    Contributor --> LicenseCheck["Apache 2.0 Header Check\n.licenserc.yaml"]
```
*Sources: [.github/workflows/pr-check.yml:43-156](), [.github/.commit-rules.json:1-41](), [.licenserc.yaml:1-27]()*

For detailed instructions on submitting issues, setting up Go module workspaces, and code-of-conduct policies, refer to [Contributing and Project Conventions](#10.2).

---

# Page: CI, Linting, and Testing Infrastructure

# CI, Linting, and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.commit-rules.json](.github/.commit-rules.json)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/tag-notification.yml](.github/workflows/tag-notification.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.golangci.yaml](.golangci.yaml)
- [.licenserc.yaml](.licenserc.yaml)
- [_typos.toml](_typos.toml)
- [compose/branch.go](compose/branch.go)
- [internal/mock/components/model/ChatModel_mock.go](internal/mock/components/model/ChatModel_mock.go)

</details>



## Purpose and Scope
This page documents the Continuous Integration (CI), static analysis, linting, code formatting, licensing, and testing infrastructure utilized across the Eino repository ecosystem. Eino employs a robust suite of GitHub Actions workflows, `golangci-lint` rules, automated license and typo scanners, commit message guardrails, and generated mock frameworks (`internal/mock/`) to ensure code quality, prevent breaking API changes, and maintain rigorous test coverage.

---

## 1. GitHub Actions Workflows

Eino relies on primary GitHub Actions workflow configurations located in `.github/workflows/`:
1. **`tests.yml`**: Manages unit tests, race-condition detection, benchmarks, multi-version compatibility matrices, code coverage aggregation, and automated API compatibility checks.
2. **`pr-check.yml`**: Enforces pull-request compliance including Apache-2.0 license headers, spell checking, Go linting, commit message structure, and semantic PR titles.
3. **`tag-notification.yml`**: Handles automated notifications upon pushing tagged releases (`v*`).

### Unit Testing and Go Workspaces (`tests.yml`)
The `unit-test` job in `[.github/workflows/tests.yml:13-50]()` runs on `ubuntu-latest` and dynamically discovers all Go modules within the repository. It initializes a Go workspace using `go work init` and adds each module to the workspace so that multi-module testing can occur concurrently:

```bash
modules=`find . -name "go.mod" -exec dirname {} \;`
if [[ ! -f "go.work" ]];then go work init;fi
for module in $modules; do go work use $module; list=$module"/... "$list; coverpkg=$module"/...,"$coverpkg; done
go work sync
go test -race -v -coverprofile=coverage.out -gcflags="all=-l -N" -coverpkg=$coverpkg $list
```

The test runner enables race detection (`-race`), turns off inlining and optimizations (`-gcflags="all=-l -N"`), and produces a unified coverage profile (`coverage.out`) uploaded via `codecov/codecov-action` (`[.github/workflows/tests.yml:40-49]`).

### Benchmarks and Compatibility Matrices
In addition to standard unit tests, `tests.yml` runs benchmark tests (`[.github/workflows/tests.yml:51-66]()`) using `go test -bench=. -benchmem -run=none ./...` and validates compatibility across a matrix of Go versions (`1.19`, `1.20`, `1.21`, `1.22`, `1.23`, `1.24`) under `[.github/workflows/tests.yml:67-88]()`.

### API Compatibility Checks
The `api-compatibility` job (`[.github/workflows/tests.yml:89-134]()`) triggers on pull requests to detect breaking changes using `go-apidiff`. It compares the `HEAD` commit against the base branch SHA (`${{ github.event.pull_request.base.sha }}`). If breaking changes are found (`Incompatible changes:`), it extracts the breaking package and comments directly on the pull request via GitHub scripts (`[.github/workflows/tests.yml:135-211]()`).

```mermaid
graph TD
    PR["PullRequestEvent"] --> CheckJob["api-compatibility-check"]
    CheckJob --> Fetch["FetchBaseAndHeadSHAs"]
    Fetch --> Apidiff["RunGoApidiff"]
    Apidiff --> HasBreak{"HasBreakingChanges?"}
    HasBreak -- Yes --> Script["ExecuteGithubScript"]
    Script --> CreateReview["CreateReviewThreadOnPR"]
    HasBreak -- No --> Pass["PassJob"]

    subCode["Code Entities involved:"]
    subCode --> ApidiffEntity["go-apidiff CLI"]
    subCode --> GithubScript["actions/github-script@v7"]
```
> **Diagram 1:** API Compatibility Check Data Flow
> Sources: `[.github/workflows/tests.yml:89-211]()`

### PR Compliance Checks (`pr-check.yml`)
The `pr-check` workflow (`[.github/workflows/pr-check.yml:1-156]()`) enforces strict formatting and validation rules before a PR can be merged:
* **License Verification**: Uses `apache/skywalking-eyes/header` to verify that all source files contain the correct Apache-2.0 header (`[.github/workflows/pr-check.yml:11-15]()`).
* **Spell Check**: Uses `crate-ci/typos` to flag spelling errors (`[.github/workflows/pr-check.yml:16-18]()`).
* **Linting**: Runs `golangci-lint` with a 5-minute timeout (`[.github/workflows/pr-check.yml:19-42]()`).
* **Commit Message Validation**: Uses `.github/.commit-rules.json` to enforce conventional commit formats (`<type>(scope): <description>`) with strict lists of allowed types and scopes (`[.github/workflows/pr-check.yml:43-122]()`).
* **PR Title Check**: Uses `amannn/action-semantic-pull-request` to validate PR titles against the same rules (`[.github/workflows/pr-check.yml:123-156]()`).

### Tag Notification (`tag-notification.yml`)
The `tag-notification` workflow (`[.github/workflows/tag-notification.yml:1-120]()`) triggers on pushed tags matching `v*`. It extracts the git tag message (`git tag -l --format='%(contents)'`) and dispatches an interactive JSON card payload via `curl` to a configured Feishu webhook (`[.github/workflows/tag-notification.yml:21-120]()`).

---
Sources: `[.github/workflows/tests.yml:1-211]()`, `[.github/workflows/pr-check.yml:1-156]()`, `[.github/workflows/tag-notification.yml:1-120]()`

---

## 2. Linting and Static Analysis Configuration (`.golangci.yaml`)

Eino uses a centralized linter configuration (`.golangci.yaml`) version 2 (`[.golangci.yaml:1-148]()`). 

### Enabled and Disabled Linters
* **Enabled Linters**: `revive`, `godoclint`, `funlen`, `cyclop` (`[.golangci.yaml:7-11]()`).
* **Disabled Linters**: `errcheck`, `staticcheck`, `unused`, `ineffassign` (`[.golangci.yaml:12-16]()`).

### Exclusions and Rule Overrides
The linter config defines explicit exclusions for generated files (`*_test.go`, `*_mock.go`) and relaxes certain rules for internal packages or specific complex modules (`[.golangci.yaml:17-71]()`):
* **Revive Exported Comments**: Exported types and methods require comments, but checks are disabled on constants, variables, types, and methods inside `internal/` packages (`[.golangci.yaml:83-94]()`).
* **Variable Naming (`var-naming`)**: Permits specific underscore-laden or domain-specific names via an allowlist (`[.golangci.yaml:97-101]()`):
  `["utils", "s_", "err_", "err__", "plan_", "userInput_", "executedSteps_", "executedStep_", "iterator_", "in_", "out_"]`
* **Argument Limits**: Limits function arguments to a maximum of 6 (`[.golangci.yaml:107-108]()`), with explicit path-level exceptions for complex signature handlers like `adk/prebuilt/deep/task_tool.go`, `compose.NewGraphNode`, and `adk/workflow.go` (`[.golangci.yaml:36-51]()`).
* **Complexity and Length**: Sets maximum cyclomatic complexity to `40` (with package average `20`), and function length limits to 200 lines / 120 statements (`[.golangci.yaml:114-120]()`), bypassing specific core engine functions like `compile` and `run` in `compose/graph.go` and `compose/graph_run.go` (`[.golangci.yaml:52-71]()`).

### Formatters (`gci` and `gofmt`)
The formatter section enforces import grouping and code simplification (`[.golangci.yaml:121-148]()`):
* **`gofmt`**: Simplifies code with `-s` and applies rewrite rules, replacing `interface{}` with `any` and slice expressions like `a[b:len(a)]` with `a[b:]` (`[.golangci.yaml:126-137]()`).
* **`gci`**: Custom order enforces standard library imports (`standard`), default third-party imports (`default`), and local module imports (`localmodule`) (`[.golangci.yaml:138-148]()`).

---
Sources: `[.golangci.yaml:1-148]()`

---

## 3. License, Typo, and Commit Rules Enforcement

### License Header Template (`.licenserc.yaml`)
All `.go` and `.s` files must carry the Apache-2.0 copyright header belonging to CloudWeGo Authors (`[.licenserc.yaml:1-27]()`):
```go
/*
 * Copyright 2025 CloudWeGo Authors
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     https://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */
```

### Typo Dictionary Extensions (`_typos.toml`)
To prevent false positives on Eino-specific terminology, `[_typos.toml:1-14]()` extends standard dictionary words:
```toml
[default.extend-words]
Invokable = "Invokable"
invokable = "invokable"
InvokableLambda = "InvokableLambda"
InvokableRun = "InvokableRun"
typ = "typ"
byted = "byted"
cpy = "cpy"
mak = "mak"
```
Files such as `go.mod`, `go.sum`, and `check_branch_name.sh` are excluded from typo scanning (`[_typos.toml:13-14]()`).

### Commit Rules and Scopes (`.github/.commit-rules.json`)
Commit messages and PR titles are validated against allowed types (`feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`) and scoped modules (`adk`, `callbacks`, `components`, `compose`, `schema`, `serialization`, etc.) (`[.github/.commit-rules.json:1-41]()`).

---
Sources: `[.licenserc.yaml:1-27]`, `[_typos.toml:1-15]`, `[.github/.commit-rules.json:1-41]()`

---

## 4. Testing Infrastructure and Mocks (`internal/mock/`)

### Mock Generation with `gomock`
Eino utilizes `gomock` (`go.uber.org/mock/gomock`) to generate component test doubles. Mocks for core interfaces such as `BaseChatModel`, `ChatModel`, and `ToolCallingChatModel` are stored under `internal/mock/components/model/` (`[internal/mock/components/model/ChatModel_mock.go:1-193]()`).

These mocks are generated via `mockgen` commands pointing to source component interfaces (`[internal/mock/components/model/ChatModel_mock.go:17-23]()`). For instance, `MockBaseChatModel` records and replays expected calls to `Generate` and `Stream`:

```go
// MockBaseChatModel is a mock of BaseChatModel interface.
type MockBaseChatModel struct {
	ctrl     *gomock.Controller
	recorder *MockBaseChatModelMockRecorder
	isgomock struct{}
}
```
*(Source: `[internal/mock/components/model/ChatModel_mock.go:37-43]()`)*

### Testing Pipeline Code-Entity Mapping
The following diagram maps high-level testing and quality infrastructure components to their respective implementation code entities in the repository.

```mermaid
graph TD
    CI["CITestingAndLintingSystems"] --> UnitTests["UnitTestRunner"]
    CI --> LintEngine["StaticAnalysisEngine"]
    CI --> MockFramework["MockGenerator"]

    UnitTests --> GoTestCmd["go test -race -coverpkg (tests.yml)"]
    LintEngine --> GolangCI["golangci-lint (.golangci.yaml)"]
    LintEngine --> Typos["crate-ci/typos (_typos.toml)"]
    LintEngine --> LicenseCheck["skywalking-eyes (.licenserc.yaml)"]
    MockFramework --> ModelMocks["MockBaseChatModel (ChatModel_mock.go)"]

    subgraph "Code Entity Space"
        GoTestCmd
        GolangCI
        Typos
        LicenseCheck
        ModelMocks
    end
```
> **Diagram 2:** Mapping CI Infrastructure Systems to Code Entities
> Sources: `[.github/workflows/tests.yml:31-41]()`, `[.github/workflows/pr-check.yml:11-41]()`, `[.golangci.yaml:1-148]()`, `[_typos.toml:1-14]()`, `[.licenserc.yaml:1-27]()`, `[internal/mock/components/model/ChatModel_mock.go:37-43]()`

---
Sources: `[internal/mock/components/model/ChatModel_mock.go:1-193]()`

---

# Page: Contributing and Project Conventions

# Contributing and Project Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE-APACHE](LICENSE-APACHE)
- [components/tool/utils/create_options.go](components/tool/utils/create_options.go)
- [components/tool/utils/invokable_func_test.go](components/tool/utils/invokable_func_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



## Purpose and Scope
This document outlines the operational, procedural, and governance standards for contributing to the Eino framework (`github.com/cloudwego/eino`). It details contribution workflows, issue tracking procedures, Pull Request (PR) conventions, community codes of conduct, licensing terms via Apache 2.0, and Go module dependency management as defined by the repository's infrastructure files.

Sources: `CONTRIBUTING.md:1-52` [CONTRIBUTING.md](), `CODE_OF_CONDUCT.md:1-129` [CODE_OF_CONDUCT.md]()

---

## 1. Contribution Workflow and Branch Strategy
Eino follows a Feature-Driven Development (FDD) model using Git Flow principles (`git checkout -b my-fix-branch develop`) `[CONTRIBUTING.md:6-8, 29-32]` [CONTRIBUTING.md](). Contributors are expected to maintain clean branch origins derived from the `develop` branch and adhere to standardized commit specifications to support automated release note generation `[CONTRIBUTING.md:35-36]` [CONTRIBUTING.md]().

```mermaid
graph TD
    A["ForkRepo"] --> B["CheckoutDevelopBranch"]
    B --> C["CreateFeatureBranch"]
    C --> D["WriteCodeAndTests"]
    D --> E["RunLintAndFormat"]
    E --> F["CommitWithConvention"]
    F --> G["PushToGitHub"]
    G --> H["SubmitPullRequest"]
```
Sources: `CONTRIBUTING.md:24-41` [CONTRIBUTING.md]()

---

## 2. Issue Reporting and Bug Management
Public issue tracking utilizes GitHub Issues `[CONTRIBUTING.md:10-11]` [CONTRIBUTING.md](). Contributors reporting issues should provide minimized reproduction cases (via Golang Playground or direct code snippets) `[CONTRIBUTING.md:14-16]` [CONTRIBUTING.md](). 

Bug report templates enforce structured data collection including environment parameters (`go env`), reproduction steps, expected behaviors, and version tracking `[.github/ISSUE_TEMPLATE/bug_report.md:1-40]` [.github/ISSUE_TEMPLATE/bug_report.md](). Feature requests follow a separate design-centric template detailing problem statements and proposed solutions `[.github/ISSUE_TEMPLATE/feature_request.md:1-24]` [.github/ISSUE_TEMPLATE/feature_request.md]().

Security vulnerabilities must **not** be disclosed via public GitHub issues; instead, they should be reported directly to the support channel at `conduct@cloudwego.io` `[CONTRIBUTING.md:18-19, CODE_OF_CONDUCT.md:63]` [CONTRIBUTING.md](), [CODE_OF_CONDUCT.md]().

Sources: `CONTRIBUTING.md:9-20` [CONTRIBUTING.md](), `.github/ISSUE_TEMPLATE/bug_report.md:1-41` [.github/ISSUE_TEMPLATE/bug_report.md](), `.github/ISSUE_TEMPLATE/feature_request.md:1-25` [.github/ISSUE_TEMPLATE/feature_request.md]()

---

## 3. Pull Request Guidelines and Templates
Pull Requests submitted to the repository must target the `develop` branch and comply with user-oriented title formatting rules `[.github/PULL_REQUEST_TEMPLATE.md:1-49]` [.github/PULL_REQUEST_TEMPLATE.md]().

### PR Title Convention
Titles must follow the Conventional Commits format:
$$\text{<type>}(\text{optional scope}): \text{<description>}$$

Valid types include: `build`, `ci`, `docs`, `feat`, `optimize`, `fix`, `perf`, `refactor`, `style`, `test`, and `chore` `[.github/PULL_REQUEST_TEMPLATE.md:1-16]` [.github/PULL_REQUEST_TEMPLATE.md](). If a change introduces user-facing behavior alterations, a companion PR must be submitted to the user documentation repository (`cloudwego/cloudwego.github.io`) `[.github/PULL_REQUEST_TEMPLATE.md:26]` [.github/PULL_REQUEST_TEMPLATE.md]().

```mermaid
graph TD
    A["PRSubmission"] --> B{"CheckTypeMatch"}
    B -->|Yes| C{"TitleUserOriented"}
    B -->|No| D["RejectOrRequestChanges"]
    C -->|Yes| E{"DocsUpdatedIfRequired"}
    C -->|No| D
    E -->|Yes| F["CodeReviewAndCI"]
    E -->|No| D
    F --> G["MergeToDevelop"]
```
Sources: `.github/PULL_REQUEST_TEMPLATE.md:1-50` [.github/PULL_REQUEST_TEMPLATE.md]()

---

## 4. Code of Conduct and Governance
The Eino community adheres to the Contributor Covenant Code of Conduct (v2.0) `[CODE_OF_CONDUCT.md:1-119]` [CODE_OF_CONDUCT.md](). Community leaders enforce behavioral standards through an impact-based escalation ladder `[CODE_OF_CONDUCT.md:39-49, 71-114]` [CODE_OF_CONDUCT.md]():

1. **Correction**: Private written warning for minor unprofessional behavior `[CODE_OF_CONDUCT.md:74-81]` [CODE_OF_CONDUCT.md]().
2. **Warning**: Formal restriction on interactions following repeated infractions `[CODE_OF_CONDUCT.md:83-94]` [CODE_OF_CONDUCT.md]().
3. **Temporary Ban**: Suspension from community spaces for a specified duration `[CODE_OF_CONDUCT.md:95-105]` [CODE_OF_CONDUCT.md]().
4. **Permanent Ban**: Exclusion from all public project interactions due to sustained harassment or violations `[CODE_OF_CONDUCT.md:106-114]` [CODE_OF_CONDUCT.md]().

Reports of abusive or harassing behavior are handled confidentially via `conduct@cloudwego.io` `[CODE_OF_CONDUCT.md:61-67]` [CODE_OF_CONDUCT.md]().

Sources: `CODE_OF_CONDUCT.md:1-129` [CODE_OF_CONDUCT.md]()

---

## 5. Licensing
The Eino codebase is licensed under the **Apache License, Version 2.0** `[LICENSE-APACHE:1-3]` [LICENSE-APACHE](). This license grants a perpetual, worldwide, non-exclusive, royalty-free copyright and patent license to use, reproduce, modify, and distribute source and object forms of the software, subject to retaining copyright notices, license texts, and attribution indicators in modified files `[LICENSE-APACHE:2-125]` [LICENSE-APACHE]().

Sources: `LICENSE-APACHE:1-125` [LICENSE-APACHE]()

---

## 6. Go Module Dependencies
Eino manages its dependencies via Go Modules (`go.mod`) with Go version `1.18` `[go.mod:1-3]` [go.mod](). The core module imports essential third-party utilities for serialization, JSON schema generation, and template rendering `[go.mod:5-17]` [go.mod]().

```mermaid
graph TD
    A["go.mod"] --> B["github.com/bytedance/sonic"]
    A --> C["github.com/nikolalohinski/gonja"]
    A --> D["github.com/eino-contrib/jsonschema"]
    A --> E["github.com/wk8/go-ordered-map/v2"]
    A --> F["github.com/slongfield/pyfmt"]
    A --> G["go.uber.org/mock"]
```
Sources: `go.mod:1-48` [go.mod]()

### Core Direct Dependencies
* **`github.com/bytedance/sonic`**: High-performance JSON encoder/decoder used throughout message and tool parameter parsing `[go.mod:7]` [go.mod]().
* **`github.com/nikolalohinski/gonja`**: Jinja2-compatible template engine integration for advanced prompt template rendering `[go.mod:10]` [go.mod]().
* **`github.com/eino-contrib/jsonschema`**: Extended JSON Schema construction utilities for tool definitions and parameter constraints `[go.mod:8]` [go.mod]().
* **`github.com/wk8/go-ordered-map/v2`**: Ordered map implementation supporting deterministic schema and property generation `[go.mod:14]` [go.mod]().
* **`github.com/slongfield/pyfmt`**: Python-style format string interpolation support for cross-language prompt templates `[go.mod:11]` [go.mod]().

Sources: `go.mod:5-17` [go.mod]()

---

# Page: Glossary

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