<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · page 1 Overview · fetched 2026-11-19 -->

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

