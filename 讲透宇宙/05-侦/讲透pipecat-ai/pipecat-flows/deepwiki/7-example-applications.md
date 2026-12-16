<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-flows · page 7 Example Applications · fetched 2026-11-25 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/format.yaml](.github/workflows/format.yaml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [env.example](env.example)
- [examples/README.md](examples/README.md)
- [examples/quickstart/README.md](examples/quickstart/README.md)

</details>



This document provides an overview of the example applications included in the Pipecat Flows repository. Each example demonstrates specific features and patterns for building conversational AI applications. Detailed walkthroughs of individual examples are available in child pages: [Hello World](#7.1), [Patient Intake Bot](#7.2), [Food Ordering Bot](#7.3), [Restaurant Reservation Bot](#7.4), [Insurance Quote Bot](#7.5), [Warm Transfer Bot](#7.6), and [Podcast Interview Bot](#7.7).

For information about the core concepts used in these examples, see [Core Concepts](#2). For details on integrating these patterns into your own applications, see [Integration Guide](#6).

## Example Application Catalog

The examples directory contains several complete applications demonstrating various Pipecat Flows capabilities. The following table categorizes these examples by complexity and primary features demonstrated:

| Example | File | Primary Features | Complexity |
|---------|------|------------------|------------|
| Hello World | `examples/quickstart/hello_world.py` | Basic node transitions, simple function handlers | Beginner |
| Food Ordering | `examples/food_ordering.py` | Branching flows, `FlowsFunctionSchema`, pre-actions, global functions | Intermediate |
| Restaurant Reservation | `examples/restaurant_reservation.py` | External API integration, conditional branching | Intermediate |
| Restaurant Reservation (Direct) | `examples/restaurant_reservation_direct_functions.py` | Direct function pattern (`@flows_direct_function`) | Intermediate |
| Patient Intake | `examples/patient_intake.py` | Multi-step data collection, context strategies, verification loops | Advanced |
| Podcast Interview | `examples/podcast_interview.py` | Multi-stage dynamic question generation, topic selection | Advanced |
| LLM Switching | `examples/llm_switching.py` | Runtime LLM provider switching with `LLMSwitcher` | Advanced |
| Warm Transfer | `examples/warm_transfer.py` | Call transfer to human agents, participant permissions, hold music | Advanced |

**Sources:** [examples/README.md:13-28](), [examples/quickstart/README.md:42-44]()

## Application Architecture Patterns

All example applications follow a consistent architectural pattern that integrates `FlowManager` with the Pipecat `Pipeline`. The following diagram shows the common components and their relationships:

**Diagram: Common Example Application Architecture**

```mermaid
graph TB
    subgraph "ApplicationEntry"["Application Entry Point"]
        Main["main() or bot()<br/>Runner Entry"]
        Transport["create_transport()<br/>BaseTransport"]
    end
    
    subgraph "ServiceConfig"["Service Configuration"]
        STT["STT Service<br/>DeepgramSTTService or<br/>CartesiaSTTService"]
        TTS["TTS Service<br/>CartesiaTTSService"]
        LLM["LLM Service<br/>create_llm() or<br/>specific provider"]
    end
    
    subgraph "PipecatPipeline"["Pipecat Pipeline"]
        Pipeline["Pipeline([<br/>transport.input(),<br/>stt,<br/>context_aggregator.user(),<br/>llm,<br/>tts,<br/>transport.output(),<br/>context_aggregator.assistant()<br/>])"]
        Task["PipelineTask<br/>params=PipelineParams"]
        Context["LLMContext +<br/>LLMContextAggregatorPair"]
    end
    
    subgraph "FlowManagement"["Flow Management"]
        FlowMgr["FlowManager(<br/>task, llm,<br/>context_aggregator,<br/>transport<br/>)"]
        InitialNode["create_initial_node()<br/>Returns NodeConfig"]
        NodeFuncs["Node Creation Functions<br/>create_*_node()"]
        Handlers["Function Handlers<br/>async def handler(args, flow_manager)"]
    end
    
    subgraph "EventHandlers"["Event Handlers"]
        OnConnect["@transport.event_handler<br/>on_client_connected"]
        OnDisconnect["@transport.event_handler<br/>on_client_disconnected"]
    end
    
    Main --> Transport
    Main --> STT
    Main --> TTS
    Main --> LLM
    
    STT --> Pipeline
    TTS --> Pipeline
    LLM --> Pipeline
    Context --> Pipeline
    Transport --> Pipeline
    
    Pipeline --> Task
    
    Task --> FlowMgr
    LLM --> FlowMgr
    Context --> FlowMgr
    Transport --> FlowMgr
    
    OnConnect --> FlowMgr
    OnConnect -.->|"flow_manager.initialize()"| InitialNode
    OnDisconnect -.->|"task.cancel()"| Task
    
    InitialNode --> NodeFuncs
    NodeFuncs --> Handlers
    Handlers -.->|"return (result, next_node)"| NodeFuncs
```

**Sources:** [examples/quickstart/README.md:26-31](), [examples/README.md:96-129]()

## Function Registration Patterns

Examples demonstrate two primary approaches for defining and registering functions with nodes: explicit schema definition using `FlowsFunctionSchema` and direct function registration.

**Diagram: Function Pattern Implementations**

```mermaid
graph LR
    subgraph "FlowsFunctionSchemaPattern"["FlowsFunctionSchema Pattern"]
        Schema["FlowsFunctionSchema(<br/>name, handler,<br/>description,<br/>properties,<br/>required<br/>)"]
        SchemaHandler["async def handler(<br/>args: FlowArgs,<br/>flow_manager: FlowManager<br/>) -> tuple[Result, NodeConfig]"]
        SchemaNode["NodeConfig(<br/>functions=[schema_func]<br/>)"]
    end
    
    subgraph "DirectFunctionPattern"["Direct Function Pattern"]
        DirectFunc["async def function_name(<br/>flow_manager: FlowManager,<br/>param1: type,<br/>param2: type<br/>) -> tuple[Result, NodeConfig]"]
        Docstring["'''<br/>Description for LLM.<br/>Args:<br/>param1 (type): desc<br/>'''"]
        DirectNode["NodeConfig(<br/>functions=[function_name]<br/>)"]
    end
    
    subgraph "CodeExamples"["Code Examples"]
        FoodSchema["food_ordering.py<br/>Node and Edge Functions"]
        ReservDirect["restaurant_reservation_direct_functions.py<br/>Direct function registration"]
    end
    
    Schema --> SchemaHandler
    SchemaHandler --> SchemaNode
    SchemaNode --> FoodSchema
    
    DirectFunc --> Docstring
    Docstring --> DirectNode
    DirectNode --> ReservDirect
```

**Sources:** [examples/README.md:13-23](), [examples/quickstart/README.md:42-44]()

## Use Case to Implementation Mapping

Each example demonstrates specific real-world use cases and corresponding implementation techniques.

**Diagram: Use Case Implementation Matrix**

```mermaid
graph TB
    subgraph "SimpleInteraction"["Simple Interaction"]
        HelloUC["Single Question<br/>& Response"]
        HelloImpl["hello_world.py<br/>Quickstart basics"]
    end
    
    subgraph "BranchingConversations"["Branching Conversations"]
        FoodUC["Choice-Based<br/>Ordering"]
        FoodImpl["food_ordering.py<br/>Node/Edge transitions"]
    end
    
    subgraph "ExternalIntegration"["External Integration"]
        ReservUC["Availability<br/>Checking"]
        ReservImpl["restaurant_reservation.py<br/>Mock external system"]
    end
    
    subgraph "MultiStepCollection"["Multi-Step Collection"]
        IntakeUC["Sequential<br/>Data Gathering"]
        IntakeImpl["patient_intake.py<br/>Complex state management"]
    end
    
    subgraph "RuntimeSwitching"["Runtime Switching"]
        SwitchUC["Provider<br/>Flexibility"]
        SwitchImpl["llm_switching.py<br/>Switching providers mid-flow"]
    end
    
    subgraph "HumanHandoff"["Human Handoff"]
        TransferUC["Bot-to-Human<br/>Transfer"]
        TransferImpl["warm_transfer.py<br/>Call transfers"]
    end
    
    HelloUC --> HelloImpl
    FoodUC --> FoodImpl
    ReservUC --> ReservImpl
    IntakeUC --> IntakeImpl
    SwitchUC --> SwitchImpl
    TransferUC --> TransferImpl
```

**Sources:** [examples/README.md:7-28](), [examples/quickstart/README.md:42-44]()

## Node Configuration Patterns

Examples demonstrate various `NodeConfig` patterns for different conversation requirements.

| Pattern | Configuration | Used In | Purpose |
|---------|--------------|---------|---------|
| Basic Node | `role_message`, `task_messages`, `functions` | All examples | Standard conversation state |
| Pre-Actions | `pre_actions=[...]` | `food_ordering.py` | Execute logic before LLM processing |
| Context Reset | `context_strategy=RESET` | `patient_intake.py` | Clear history between sections |
| Summary Strategy | `context_strategy=RESET_WITH_SUMMARY` | `patient_intake.py` | Preserve key information via summary |
| Global Functions | `FlowManager(global_functions=[...])` | `food_ordering.py` | Functions available at all nodes |
| Direct Functions | `@flows_direct_function` | `*_direct_functions.py` | Pythonic function definitions |

**Sources:** [examples/README.md:13-23](), [examples/quickstart/README.md:42-44]()

## State Management and Data Flow

Examples demonstrate how to persist data across node transitions using `flow_manager.state`. This is particularly prominent in the `patient_intake.py` and `insurance_quote.py` examples where multi-step data collection is required.

**Sources:** [examples/README.md:17-18]()

## Multi-LLM Provider Support

All examples support multiple LLM providers through environment variable configuration. The `llm_switching.py` example explicitly demonstrates initializing and switching between these services at runtime.

| Provider | Environment Variable |
|----------|----------------------|
| OpenAI | `OPENAI_API_KEY` |
| Anthropic | `ANTHROPIC_API_KEY` |
| Google | `GOOGLE_API_KEY` |
| AWS Bedrock | `AWS_ACCESS_KEY_ID`, etc. |

**Sources:** [env.example:8-19](), [examples/README.md:30-31](), [examples/README.md:53-62]()

## Advanced Features Demonstrated

### LLM Runtime Switching
The `llm_switching.py` example demonstrates how to move a conversation from one provider to another mid-stream, allowing for cost optimization or capability-specific routing.

**Sources:** [examples/README.md:24]()

### Human Handoff
The `warm_transfer.py` example uses `DailyTransport` specific features to manage a transfer between a customer and a human agent.

**Sources:** [examples/README.md:28]()

### Context Control
The `patient_intake.py` example demonstrates sophisticated history management using `ContextStrategy` to manage long-running data collection sessions without hitting context window limits or confusing the LLM with stale data.

**Sources:** [examples/README.md:17]()

---

