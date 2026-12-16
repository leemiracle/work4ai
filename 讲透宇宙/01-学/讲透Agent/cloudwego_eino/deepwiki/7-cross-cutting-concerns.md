<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · page 7 Cross-Cutting Concerns · fetched 2026-11-13 -->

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

