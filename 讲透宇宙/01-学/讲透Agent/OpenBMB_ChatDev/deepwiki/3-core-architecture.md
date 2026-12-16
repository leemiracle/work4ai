<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 3 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [server_main.py](server_main.py)
- [tests/test_server_main_reload.py](tests/test_server_main_reload.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of ChatDev 2.0's modular architecture, explaining how the major system layers interact to enable zero-code multi-agent orchestration. The architecture consists of five primary layers: **Frontend Layer**, **Backend API Layer**, **Runtime Layer**, **Workflow Orchestration**, and **Entity System**.

For detailed information about specific layers:
- Frontend implementation details: see [Frontend Layer](#3.1)
- Backend API endpoints and responsibilities: see [Backend API Layer](#3.2)
- Agent abstraction and tool execution: see [Runtime Layer](#3.3)
- Multi-agent logic and context flow: see [Workflow Orchestration](#3.4)
- Configuration schemas and validation: see [Entity System](#3.5)
- Technology stack details: see [Technology Stack](#3.6)

---

## Architecture Overview

ChatDev 2.0 implements a **layered modular architecture** with clear separation of concerns. The system supports two distinct access patterns:

1. **Web Console Path**: Users interact through the Vue 3 frontend, which communicates with the FastAPI backend via HTTP/WebSocket
2. **Python SDK Path**: Users invoke the runtime directly through the `runtime.sdk` module, bypassing the web layer

Both paths converge at the **Runtime Layer** and **Workflow Orchestration** layer, which form the core execution engine.

### High-Level Layer Structure

```mermaid
graph TB
    subgraph "Presentation Layer"
        Frontend["frontend/<br/>Vue 3 Application"]
    end
    
    subgraph "API Gateway Layer"
        ServerMain["server_main.py<br/>FastAPI Entry Point"]
        ServerRoutes["server/<br/>Route Handlers"]
    end
    
    subgraph "SDK Layer"
        SDK["runtime/sdk.py<br/>run_workflow()"]
    end
    
    subgraph "Core Execution Layer"
        Runtime["runtime/<br/>Agent Abstraction<br/>Tool Execution<br/>Memory Management"]
        Workflow["workflow/<br/>Orchestration Engine<br/>Node Processing<br/>Context Flow"]
        Entity["entity/<br/>Configuration Schemas<br/>Type Definitions"]
    end
    
    subgraph "Extension Layer"
        Functions["functions/<br/>Custom Tools"]
        Providers["runtime/providers/<br/>LLM Integrations"]
    end
    
    subgraph "Configuration"
        YAML["yaml_instance/<br/>Workflow Definitions"]
        ENV[".env<br/>Environment Variables"]
    end
    
    Frontend -->|"HTTP/WebSocket"| ServerMain
    ServerMain --> ServerRoutes
    ServerRoutes --> Workflow
    
    SDK -->|"Direct Import"| Runtime
    SDK --> Workflow
    
    Workflow --> Runtime
    Workflow --> Entity
    Runtime --> Functions
    Runtime --> Providers
    
    Workflow -.->|"Loads"| YAML
    Workflow -.->|"Reads"| ENV
    Runtime -.->|"Reads"| ENV
    
    style Runtime fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Workflow fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Sources:** [README.md:186-191](), [README.md:102-136]()

---

## Dual-Path Access Architecture

ChatDev 2.0's architecture supports two distinct entry points, each optimized for different use cases.

### Access Pattern Comparison

| Aspect | Web Console Path | Python SDK Path |
|--------|-----------------|-----------------|
| **Entry Point** | `frontend/` (Vue 3 app) | `runtime/sdk.py` |
| **Transport** | HTTP REST + WebSocket | Direct Python import |
| **Use Case** | Interactive design, monitoring | Batch processing, automation |
| **State Management** | Server-side session tracking | In-process execution |
| **Real-time Updates** | WebSocket streaming | Synchronous return |
| **Human-in-the-Loop** | Supported via UI | Not supported |

### Execution Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "frontend/<br/>Vue 3 App"
    participant ServerMain as "server_main.py"
    participant ServerRoutes as "server/"
    participant SDK as "runtime/sdk.py"
    participant WorkflowEngine as "workflow/"
    participant RuntimeCore as "runtime/"
    
    rect rgb(245, 245, 245)
        Note over User,ServerRoutes: Web Console Path
        User->>Frontend: "Design workflow, launch"
        Frontend->>ServerMain: "POST /api/endpoint"
        ServerMain->>ServerRoutes: "Route to handler"
        ServerRoutes->>WorkflowEngine: "Initialize workflow"
        WorkflowEngine->>RuntimeCore: "Execute nodes"
        RuntimeCore-->>WorkflowEngine: "Node outputs"
        WorkflowEngine-->>ServerRoutes: "Results + logs"
        ServerRoutes-->>ServerMain: "Response"
        ServerMain-->>Frontend: "JSON + WebSocket stream"
        Frontend-->>User: "Display results"
    end
    
    rect rgb(250, 250, 250)
        Note over User,RuntimeCore: Python SDK Path (Bypasses Web Layer)
        User->>SDK: "run_workflow(yaml_file, task_prompt)"
        SDK->>WorkflowEngine: "Load YAML, initialize"
        WorkflowEngine->>RuntimeCore: "Execute nodes"
        RuntimeCore-->>WorkflowEngine: "Node outputs"
        WorkflowEngine-->>SDK: "Final results"
        SDK-->>User: "Return WorkflowResult object"
    end
```

**Sources:** [README.md:161-177](), [README-zh.md:136-140]()

---

## Core Layer Interactions

The three core layers (Runtime, Workflow, Entity) work together to execute multi-agent workflows.

### Layer Responsibilities

```mermaid
graph LR
    subgraph "Entity Layer (entity/)"
        EntityWorkflow["workflow.py<br/>WorkflowConfig schema"]
        EntityNode["node.py<br/>Node type definitions"]
        EntityContext["context.py<br/>Context data structures"]
        EntityMessage["message.py<br/>Message schemas"]
    end
    
    subgraph "Workflow Layer (workflow/)"
        WorkflowLoader["loader.py<br/>YAML parsing"]
        WorkflowEngine["engine.py<br/>Orchestration loop"]
        WorkflowContext["context_manager.py<br/>Data flow management"]
    end
    
    subgraph "Runtime Layer (runtime/)"
        RuntimeAgent["agent.py<br/>Agent abstraction"]
        RuntimeTool["tool_executor.py<br/>Tool invocation"]
        RuntimeMemory["memory.py<br/>State persistence"]
        RuntimeProvider["providers/<br/>LLM clients"]
    end
    
    WorkflowLoader -->|"Validates against"| EntityWorkflow
    WorkflowLoader -->|"Validates against"| EntityNode
    WorkflowEngine -->|"Creates instances from"| EntityNode
    WorkflowContext -->|"Manages"| EntityContext
    WorkflowContext -->|"Manages"| EntityMessage
    
    WorkflowEngine -->|"Instantiates"| RuntimeAgent
    RuntimeAgent -->|"Uses"| RuntimeProvider
    RuntimeAgent -->|"Executes"| RuntimeTool
    RuntimeAgent -->|"Reads/writes"| RuntimeMemory
    
    style EntityWorkflow fill:#fff,stroke:#333,stroke-width:2px
    style EntityNode fill:#fff,stroke:#333,stroke-width:2px
    style WorkflowEngine fill:#fff,stroke:#333,stroke-width:2px
    style RuntimeAgent fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:186-191]()

### Component Mapping Table

| Layer | Directory | Key Modules | Primary Responsibility |
|-------|-----------|-------------|----------------------|
| **Entity** | `entity/` | `workflow.py`, `node.py`, `context.py`, `message.py` | Define configuration schemas and data structures |
| **Workflow** | `workflow/` | `loader.py`, `engine.py`, `context_manager.py` | Parse YAML, orchestrate node execution, manage context flow |
| **Runtime** | `runtime/` | `agent.py`, `tool_executor.py`, `memory.py`, `providers/` | Abstract agent behavior, execute tools, manage memory, interface with LLMs |

---

## Module Hierarchy and Dependencies

The following diagram shows how major modules depend on each other, from top-level entry points down to core abstractions.

```mermaid
graph TB
    subgraph "Entry Points"
        ServerMain["server_main.py"]
        SDKModule["runtime/sdk.py<br/>run_workflow()"]
    end
    
    subgraph "Orchestration"
        WorkflowLoader["workflow/loader.py<br/>load_workflow()"]
        WorkflowEngine["workflow/engine.py<br/>WorkflowEngine class"]
        WorkflowExecutor["workflow/executor.py<br/>execute_node()"]
    end
    
    subgraph "Runtime Core"
        Agent["runtime/agent.py<br/>Agent class"]
        ToolExecutor["runtime/tool_executor.py<br/>execute_tool()"]
        MemoryManager["runtime/memory.py<br/>MemoryManager class"]
    end
    
    subgraph "Providers & Tools"
        BaseProvider["runtime/providers/base.py<br/>BaseProvider"]
        OpenAIProvider["runtime/providers/openai.py<br/>OpenAIProvider"]
        FunctionsDir["functions/<br/>Custom tool definitions"]
    end
    
    subgraph "Configuration"
        EntityWorkflow["entity/workflow.py<br/>WorkflowConfig"]
        EntityNode["entity/node.py<br/>NodeConfig"]
        YAMLFiles["yaml_instance/<br/>*.yaml files"]
    end
    
    ServerMain --> WorkflowLoader
    SDKModule --> WorkflowLoader
    
    WorkflowLoader --> EntityWorkflow
    WorkflowLoader --> YAMLFiles
    WorkflowEngine --> WorkflowExecutor
    WorkflowExecutor --> Agent
    
    Agent --> ToolExecutor
    Agent --> MemoryManager
    Agent --> BaseProvider
    
    BaseProvider <|-- OpenAIProvider
    ToolExecutor --> FunctionsDir
    
    WorkflowEngine --> EntityNode
    EntityWorkflow --> EntityNode
    
    style ServerMain fill:#fff,stroke:#333,stroke-width:2px
    style SDKModule fill:#fff,stroke:#333,stroke-width:2px
    style WorkflowEngine fill:#fff,stroke:#333,stroke-width:2px
    style Agent fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:186-191]()

---

## Configuration-Driven Architecture

ChatDev 2.0 follows a **configuration-driven design** where workflow behavior is defined in YAML files and validated by the Entity layer. This enables zero-code workflow creation.

### Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Sources"
        YAMLWorkflow["yaml_instance/*.yaml<br/>Workflow definitions"]
        EnvFile[".env<br/>API keys, URLs"]
    end
    
    subgraph "Loading & Validation"
        YAMLParser["workflow/loader.py<br/>parse_yaml()"]
        EnvResolver["workflow/variable_resolver.py<br/>resolve_variables()"]
        SchemaValidator["entity/workflow.py<br/>WorkflowConfig.validate()"]
    end
    
    subgraph "Runtime Instantiation"
        GraphBuilder["workflow/graph_builder.py<br/>build_dag()"]
        NodeFactory["workflow/node_factory.py<br/>create_node()"]
        AgentFactory["runtime/agent_factory.py<br/>create_agent()"]
    end
    
    YAMLWorkflow --> YAMLParser
    EnvFile --> EnvResolver
    
    YAMLParser --> SchemaValidator
    EnvResolver --> SchemaValidator
    
    SchemaValidator --> GraphBuilder
    GraphBuilder --> NodeFactory
    NodeFactory --> AgentFactory
    
    style YAMLWorkflow fill:#fff,stroke:#333,stroke-width:2px
    style SchemaValidator fill:#fff,stroke:#333,stroke-width:2px
    style AgentFactory fill:#fff,stroke:#333,stroke-width:2px
```

### Variable Substitution Process

ChatDev 2.0 uses `${VAR}` syntax in YAML files to reference environment variables. The substitution happens at workflow load time:

1. **Parse YAML**: [workflow/loader.py]() reads the raw YAML structure
2. **Resolve Variables**: Scans for `${VAR}` patterns and substitutes from `.env`
3. **Validate Schema**: [entity/workflow.py]() validates the resolved configuration
4. **Instantiate Runtime Objects**: Creates agent and node instances with resolved values

**Sources:** [README.md:138-142](), [README-zh.md:136-140]()

---

## Extension Points

The architecture provides well-defined extension points for customization without modifying core code.

### Extension Architecture

| Extension Type | Location | Interface | Usage |
|---------------|----------|-----------|-------|
| **Custom Tools** | `functions/` | `@tool` decorator | Add domain-specific Python functions |
| **LLM Providers** | `runtime/providers/` | `BaseProvider` class | Integrate new LLM APIs |
| **Custom Nodes** | User-defined | `NodeConfig` schema | Define new workflow node types |
| **Memory Backends** | `runtime/memory/` | `MemoryBackend` interface | Implement custom storage |

### Extension Registration Flow

```mermaid
graph TB
    subgraph "Extension Definition"
        CustomTool["functions/my_tool.py<br/>@tool decorator"]
        CustomProvider["runtime/providers/my_llm.py<br/>extends BaseProvider"]
    end
    
    subgraph "Discovery & Registration"
        ToolRegistry["runtime/tool_registry.py<br/>discover_tools()"]
        ProviderRegistry["runtime/provider_registry.py<br/>register_provider()"]
    end
    
    subgraph "Runtime Usage"
        ToolExecutor["runtime/tool_executor.py<br/>execute_tool(name)"]
        Agent["runtime/agent.py<br/>Agent.generate()"]
    end
    
    CustomTool --> ToolRegistry
    CustomProvider --> ProviderRegistry
    
    ToolRegistry --> ToolExecutor
    ProviderRegistry --> Agent
    
    style CustomTool fill:#fff,stroke:#333,stroke-width:2px
    style ToolRegistry fill:#fff,stroke:#333,stroke-width:2px
    style Agent fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:186-191]()

---

## Data Flow Through Layers

This section illustrates how data flows from user input through all layers to produce results.

### End-to-End Data Flow

```mermaid
sequenceDiagram
    participant User
    participant YAML as "yaml_instance/<br/>workflow.yaml"
    participant Loader as "workflow/loader.py"
    participant Entity as "entity/workflow.py"
    participant Engine as "workflow/engine.py"
    participant Agent as "runtime/agent.py"
    participant Provider as "runtime/providers/"
    participant Tool as "functions/"
    participant Memory as "runtime/memory.py"
    
    User->>YAML: "Define workflow structure"
    User->>Loader: "run_workflow(yaml_file, task_prompt)"
    Loader->>YAML: "Read YAML file"
    YAML-->>Loader: "Raw config dict"
    Loader->>Entity: "Validate against WorkflowConfig"
    Entity-->>Loader: "Validated WorkflowConfig object"
    Loader->>Engine: "Initialize WorkflowEngine(config)"
    
    loop For each node in workflow
        Engine->>Agent: "Create Agent(role, instructions)"
        Agent->>Memory: "Load previous context"
        Memory-->>Agent: "Historical messages"
        Agent->>Provider: "generate(messages, model)"
        Provider-->>Agent: "LLM response"
        
        opt If tool call required
            Agent->>Tool: "execute_tool(name, args)"
            Tool-->>Agent: "Tool result"
            Agent->>Provider: "generate(messages + tool_result)"
            Provider-->>Agent: "Final response"
        end
        
        Agent->>Memory: "Save response to memory"
        Agent-->>Engine: "Node output + updated context"
    end
    
    Engine-->>User: "WorkflowResult with final message"
```

**Sources:** [README.md:161-177]()

---

## File System Organization

The codebase is organized into clearly separated directories, each corresponding to an architectural layer.

### Directory Structure

```
ChatDev/
├── server_main.py              # FastAPI backend entry point
├── frontend/                   # Vue 3 web console
│   ├── src/
│   │   ├── components/         # UI components
│   │   └── views/              # Tutorial, Workflow, Launch pages
│   └── package.json
├── server/                     # Backend API routes
│   ├── routes/
│   └── handlers/
├── runtime/                    # Core runtime layer
│   ├── sdk.py                  # Python SDK entry point
│   ├── agent.py                # Agent abstraction
│   ├── tool_executor.py        # Tool execution
│   ├── memory.py               # Memory management
│   └── providers/              # LLM provider integrations
│       ├── base.py
│       └── openai.py
├── workflow/                   # Orchestration layer
│   ├── loader.py               # YAML parsing
│   ├── engine.py               # Workflow execution engine
│   ├── executor.py             # Node execution logic
│   └── context_manager.py      # Context flow management
├── entity/                     # Configuration schemas
│   ├── workflow.py             # WorkflowConfig schema
│   ├── node.py                 # NodeConfig schema
│   ├── context.py              # Context data structures
│   └── message.py              # Message schemas
├── functions/                  # Custom tools (extensions)
│   └── *.py                    # Domain-specific tools
├── yaml_instance/              # Workflow templates
│   ├── demo_*.yaml             # Feature demos
│   └── *.yaml                  # Full workflow implementations
└── .env                        # Environment configuration
```

**Sources:** [README.md:186-191]()

---

## Inter-Layer Communication Patterns

Different layers communicate using well-defined interfaces and data structures.

### Communication Protocols

| Source Layer | Target Layer | Interface | Data Format |
|-------------|-------------|-----------|-------------|
| Frontend → Backend | Vue 3 → FastAPI | HTTP REST + WebSocket | JSON |
| Backend → Workflow | `server/` → `workflow/` | Direct function call | `WorkflowConfig` object |
| SDK → Workflow | `runtime/sdk.py` → `workflow/` | Direct function call | `WorkflowConfig` object |
| Workflow → Runtime | `workflow/` → `runtime/` | Direct function call | `NodeConfig`, `Context` objects |
| Runtime → Providers | `runtime/agent.py` → `providers/` | `BaseProvider` interface | `Message` list |
| Runtime → Tools | `runtime/` → `functions/` | Function call via registry | `dict` (args) |
| All Layers → Entity | Any → `entity/` | Import and validation | Pydantic models |

---

## Separation of Concerns Summary

The architecture maintains clear separation of concerns across layers:

### Layer Boundaries

1.  **Presentation Layer** (`frontend/`):
    -   Responsibilities: UI rendering, user interaction, visual workflow design
    -   Does NOT: Execute workflows, manage agent state, call LLMs directly

2.  **API Gateway Layer** (`server_main.py`, `server/`):
    -   Responsibilities: HTTP routing, WebSocket streaming, session management, and server lifecycle management including reload tuning.
    -   Does NOT: Parse YAML, execute agents, manage workflow logic

3.  **Orchestration Layer** (`workflow/`):
    -   Responsibilities: Load YAML, build execution graph, sequence nodes, manage context flow
    -   Does NOT: Call LLMs directly, execute tools, manage memory

4.  **Runtime Layer** (`runtime/`):
    -   Responsibilities: Agent abstraction, LLM interaction, tool execution, memory management
    -   Does NOT: Parse workflows, manage node sequencing

5.  **Configuration Layer** (`entity/`):
    -   Responsibilities: Define schemas, validate configurations, type definitions
    -   Does NOT: Execute anything, manage state

This separation enables:
-   **Independent testing** of each layer
-   **Parallel development** by different teams
-   **Easy extension** without modifying core code
-   **Clear debugging boundaries** when issues arise

**Sources:** [README.md:186-191](), [server_main.py:1-168](), [tests/test_server_main_reload.py:1-181]()

---

For detailed documentation of each layer, see the child pages: [Frontend Layer](#3.1), [Backend API Layer](#3.2), [Runtime Layer](#3.3), [Workflow Orchestration](#3.4), [Entity System](#3.5), and [Technology Stack](#3.6).

---

