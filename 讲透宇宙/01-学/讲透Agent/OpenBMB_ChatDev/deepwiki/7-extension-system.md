<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 7 Extension System · fetched 2026-11-13 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entity/configs/node/__init__.py](entity/configs/node/__init__.py)
- [entity/configs/node/agent.py](entity/configs/node/agent.py)
- [functions/function_calling/code_executor.py](functions/function_calling/code_executor.py)
- [runtime/node/agent/__init__.py](runtime/node/agent/__init__.py)
- [runtime/node/agent/skills/__init__.py](runtime/node/agent/skills/__init__.py)

</details>



The Extension System provides a plugin architecture that allows developers to extend ChatDev 2.0 with custom functionality without modifying core code. This system defines four primary extension points: Custom Nodes, Custom Providers, Custom Tools, and Memory Backends. Each extension type implements a specific interface contract, enabling the platform to support diverse domains (data analysis, 3D generation, research) through modular extensions. Additionally, agents can be equipped with custom skills.

This page documents the extension architecture, interface contracts, and integration mechanisms. For information about using pre-built workflows, see [Workflow System](#6). For runtime execution details, see [Runtime Layer](#3.3).

---

## Extension Architecture Overview

The extension system follows a plugin pattern with well-defined interfaces. Extensions are discovered through a registry system, validated against schemas, and dynamically loaded into the runtime.

### Extension System Components

```mermaid
graph TB
    subgraph "Core Platform - Stable"
        CoreRuntime["runtime/<br/>Agent Lifecycle<br/>Tool Executor<br/>Memory Manager"]
        CoreWorkflow["workflow/<br/>Orchestrator<br/>Context Engine"]
        EntitySchemas["entity/<br/>Configuration Schemas<br/>Type Definitions"]
    end
    
    subgraph "Extension Points"
        CustomNodes["Custom Nodes<br/>New Workflow Components"]
        CustomProviders["Custom Providers<br/>LLM Integrations"]
        CustomTools["Custom Tools<br/>functions/*.py<br/>Domain-Specific Logic"]
        CustomMemory["Custom Memory<br/>Storage Backends"]
        AgentSkills["Agent Skills<br/>.agents/skills/*.md<br/>Pre-defined behaviors"]
    end
    
    subgraph "Extension Interfaces"
        NodeInterface["Node Interface<br/>execute()<br/>validate()"]
        ProviderInterface["Provider Interface<br/>generate()<br/>stream()"]
        ToolInterface["Tool Interface<br/>@tool decorator<br/>Input/Output Schemas"]
        MemoryInterface["Memory Interface<br/>store()<br/>retrieve()"]
        SkillInterface["Skill Interface<br/>SKILL.md format<br/>AgentSkillManager"]
    end
    
    subgraph "Registry System"
        Registry["Component Registry<br/>Plugin Discovery<br/>Validation"]
        DynamicLoader["Dynamic Loader<br/>Import System"]
    end
    
    CustomNodes -->|implements| NodeInterface
    CustomProviders -->|implements| ProviderInterface
    CustomTools -->|implements| ToolInterface
    CustomMemory -->|implements| MemoryInterface
    AgentSkills -->|defines| SkillInterface
    
    NodeInterface --> Registry
    ProviderInterface --> Registry
    ToolInterface --> Registry
    MemoryInterface --> Registry
    SkillInterface --> Registry
    
    Registry --> DynamicLoader
    DynamicLoader --> CoreRuntime
    
    CoreRuntime --> CustomTools
    CoreRuntime --> CustomProviders
    CoreRuntime --> AgentSkills
    CoreWorkflow --> CoreRuntime
    EntitySchemas -.->|validates| Registry
```

**Extension Flow Diagram**

Sources: [README.md:186-191](), [README-zh.md:184-189]()

The extension system provides five distinct extension points, each with its own interface contract. The registry system handles discovery and validation, ensuring extensions conform to expected schemas before integration into the runtime.

---

## Extension Points

### 1. Custom Nodes

Custom nodes extend the workflow system with new component types beyond the built-in agent nodes. Each custom node implements a standard interface that defines execution logic and parameter validation. For details, see [Custom Nodes](#7.1).

#### Node Interface Contract

```mermaid
classDiagram
    class NodeInterface {
        <<interface>>
        +execute() Dict
        +validate() bool
        +get_schema() Dict
    }
    
    class CustomNodeImplementation {
        +execute() Dict
        +validate() bool
        +get_schema() Dict
        +custom_logic()
    }
    
    class WorkflowOrchestrator {
        +process_node()
        +validate_topology()
    }
    
    class EntitySchemas {
        +node_schema
        +validate_config()
    }
    
    NodeInterface <|-- CustomNodeImplementation
    WorkflowOrchestrator --> NodeInterface
    EntitySchemas -.-> NodeInterface : validates
```

**Node Extension Interface**

Custom nodes must implement three core methods:
- `execute()`: Processes input context and returns output
- `validate()`: Validates node configuration against schema
- `get_schema()`: Returns JSON schema for node parameters

Sources: [README.md:189-190](), Diagram 5 from overview

#### Node Registration

Custom nodes are registered through the workflow configuration system. The `entity/` module contains schema definitions that validate node structures.

| Method | Description | Required |
|--------|-------------|----------|
| `execute()` | Execute node logic with input context | Yes |
| `validate()` | Validate node configuration | Yes |
| `get_schema()` | Return parameter schema | Yes |

Sources: [README.md:189]()

---

### 2. Custom Providers

Custom providers integrate new LLM backends into the platform. The provider interface abstracts model-specific implementation details, enabling uniform access to diverse language models. For details, see [Custom Providers](#7.2).

#### Provider Interface Contract

```mermaid
graph LR
    subgraph "Provider Interface"
        ProviderBase["Provider Base Class<br/>generate()<br/>stream()<br/>supports_model()"]
    end
    
    subgraph "Built-in Providers"
        OpenAIProvider["OpenAIProvider<br/>GPT-3.5, GPT-4"]
        AnthropicProvider["AnthropicProvider<br/>Claude Models"]
    end
    
    subgraph "Custom Providers"
        CustomProvider1["Custom Provider A<br/>Local Models"]
        CustomProvider2["Custom Provider B<br/>Custom API"]
    end
    
    subgraph "Runtime System"
        AgentRuntime["runtime/<br/>Agent Execution"]
    end
    
    ProviderBase --> OpenAIProvider
    ProviderBase --> AnthropicProvider
    ProviderBase --> CustomProvider1
    ProviderBase --> CustomProvider2
    
    AgentRuntime --> ProviderBase
```

**Provider Interface Hierarchy**

Sources: Diagram 5 from overview, [README.md:189]()

#### Provider Implementation Requirements

Custom providers must implement:

```mermaid
sequenceDiagram
    participant Agent as "Agent (runtime/)"
    participant Provider as "Custom Provider"
    participant LLM as "External LLM API"
    
    Agent->>Provider: generate(prompt, model, params)
    Provider->>Provider: validate_model()
    Provider->>Provider: format_request()
    Provider->>LLM: API call
    LLM-->>Provider: Response
    Provider->>Provider: parse_response()
    Provider-->>Agent: Formatted output
```

**Provider Execution Flow**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `generate()` | Generate text completion | `str` or `Message` |
| `stream()` | Stream completion tokens | `Iterator[str]` |
| `supports_model()` | Check model availability | `bool` |
| `get_available_models()` | List supported models | `List[str]` |

Sources: Diagram 5 from overview

#### Environment Configuration

Providers access configuration through environment variables referenced in `.env`:

```yaml
# In YAML workflow (yaml_instance/*.yaml)
provider:
  api_key: ${API_KEY}
  base_url: ${BASE_URL}
```

Variable substitution occurs during workflow loading. See [Configuration Reference](#9) for complete environment variable reference.

Sources: [README.md:139-141](), [README-zh.md:137-140]()

---

### 3. Custom Tools

Custom tools in `functions/` provide domain-specific functionality that agents can invoke during workflow execution. This is the most commonly used extension point. For details, see [Custom Tools](#7.3).

#### Tool Interface Contract

```mermaid
graph TB
    subgraph "functions/ Directory"
        ToolFileA["tool_module_a.py<br/>@tool decorator<br/>Function definitions"]
        ToolFileB["tool_module_b.py<br/>@tool decorator<br/>Function definitions"]
    end
    
    subgraph "Tool Decorator System"
        ToolDecorator["@tool<br/>Schema Generation<br/>Input/Output Validation"]
        ToolRegistry["Tool Registry<br/>Discovers @tool functions<br/>Builds callable map"]
    end
    
    subgraph "Runtime Execution"
        ToolExecutor["runtime/tool_manager.py<br/>Invokes tools<br/>Handles errors"]
        AgentNode["Agent Node<br/>Requests tool execution"]
    end
    
    subgraph "External Services"
        Blender["Blender MCP<br/>3D Generation"]
        Serper["Serper API<br/>Web Search"]
        Jina["Jina AI<br/>Embeddings"]
    end
    
    ToolFileA --> ToolDecorator
    ToolFileB --> ToolDecorator
    ToolDecorator --> ToolRegistry
    ToolRegistry --> ToolExecutor
    AgentNode --> ToolExecutor
    
    ToolFileA -.->|integrates| Blender
    ToolFileB -.->|integrates| Serper
    ToolFileB -.->|integrates| Jina
```

**Tool Extension Architecture**

Sources: [README.md:191](), [README-zh.md:189](), Diagram 5 from overview

#### Tool Definition Pattern

Custom tools use the `@tool` decorator to define callable functions with automatic schema generation:

```python
# Example structure in functions/ directory
from runtime.decorators import tool

@tool
def custom_domain_function(param1: str, param2: int) -> dict:
    """
    Tool description for LLM to understand when to use this tool.
    
    Args:
        param1: Description of parameter 1
        param2: Description of parameter 2
        
    Returns:
        Result dictionary with processed data
    """
    # Tool implementation
    return {"result": "processed_data"}
```

The `@tool` decorator:
1. Extracts function signature to generate JSON schema
2. Validates input parameters at runtime
3. Registers the function in the tool registry
4. Provides error handling and logging

Sources: [README.md:191](), Diagram 5 from overview

#### Tool Discovery and Loading

```mermaid
sequenceDiagram
    participant Startup as "System Startup"
    participant Loader as "Dynamic Loader"
    participant FunctionsDir as "functions/ Directory"
    participant Registry as "Tool Registry"
    participant Runtime as "runtime/<br/>Tool Executor"
    
    Startup->>Loader: Initialize extensions
    Loader->>FunctionsDir: Scan *.py files
    FunctionsDir-->>Loader: Module list
    loop For each module
        Loader->>FunctionsDir: Import module
        FunctionsDir->>Registry: Register @tool functions
        Registry->>Registry: Build schema
        Registry->>Registry: Validate signature
    end
    Registry-->>Runtime: Tool map available
    
    Note over Runtime: Tools ready for agent invocation
```

**Tool Loading Sequence**

Sources: Diagram 5 from overview, [README.md:191]()

#### Built-in vs Custom Tools

| Category | Location | Purpose |
|----------|----------|---------|
| Built-in Tools | Bundled with `runtime/` | Core functionality (file ops, web search, code execution) |
| Custom Tools | `functions/` directory | Domain-specific logic |
| External Integrations | Via custom tools | Third-party services (Blender, Serper, Jina) |

Sources: [README.md:191](), [README-zh.md:189]()

#### Tool Integration Examples

The platform includes domain-specific workflows that demonstrate tool integration:

| Domain | Workflow File | Required Tools/Services |
|--------|---------------|------------------------|
| 3D Generation | `blender_3d_builder_hub.yaml` | Blender, blender-mcp |
| Data Visualization | `data_visualization_enhanced.yaml` | Pandas, Matplotlib, Seaborn |
| Deep Research | `deep_research_v1.yaml` | Serper API (web search) |

Sources: [README.md:204-211](), [README-zh.md:204-211]()

---

### 4. Memory Backends

Custom memory backends implement persistent storage for agent state, conversation history, and accumulated knowledge. The memory interface allows swapping storage implementations without modifying agent logic. For details, see [Memory Backends](#7.4).

#### Memory Interface Contract

```mermaid
graph TB
    subgraph "Memory Interface"
        MemoryBase["MemoryBase<br/>store()<br/>retrieve()<br/>search()<br/>clear()"]
    end
    
    subgraph "Built-in Backends"
        InMemory["InMemory<br/>Dict-based<br/>No persistence"]
        FileBackend["FileBackend<br/>JSON storage<br/>Local persistence"]
    end
    
    subgraph "Custom Backends"
        VectorDB["Vector DB Backend<br/>Embedding search<br/>Semantic retrieval"]
        ExternalDB["External DB Backend<br/>PostgreSQL/MongoDB<br/>Distributed storage"]
    end
    
    subgraph "Runtime Usage"
        MemoryManager["runtime/memory_manager.py<br/>Agent State<br/>Context History"]
    end
    
    MemoryBase --> InMemory
    MemoryBase --> FileBackend
    MemoryBase --> VectorDB
    MemoryBase --> ExternalDB
    
    MemoryManager --> MemoryBase
```

**Memory Backend Architecture**

Sources: Diagram 5 from overview, [README.md:188]()

#### Memory Backend Methods

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `store()` | Persist data | `key: str, value: Any` | `None` |
| `retrieve()` | Fetch data | `key: str` | `Any` |
| `search()` | Query data | `query: str, limit: int` | `List[Any]` |
| `clear()` | Remove data | `key: Optional[str]` | `None` |

Sources: Diagram 5 from overview

#### Memory Configuration

Memory backends are configured in workflow YAML files and can be overridden per-agent:

```yaml
# In yaml_instance/*.yaml
agent_config:
  memory_backend: "vector_db"  # or "file", "in_memory", custom
  memory_params:
    collection_name: "agent_history"
    embedding_model: "text-embedding-ada-002"
```

Sources: [README.md:189]()

---

### 5. Authoring Agent Skills

Agent skills allow defining reusable, pre-packaged behaviors for agents. These are typically markdown files (`SKILL.md`) located under `.agents/skills/` that describe a skill and provide examples of its usage. For details, see [Authoring Agent Skills](#7.5).

#### Skill Definition

Skills are defined in `SKILL.md` files, which are parsed by the `AgentSkillManager` [runtime/node/agent/skills/manager.py:1-1](). These files contain metadata and instructions that guide an agent's behavior.

Sources: [runtime/node/agent/skills/__init__.py:1-1](), [runtime/node/agent/__init__.py:1-5]()

#### Skill Configuration

Skills are enabled and configured within an agent's `AgentSkillsConfig` [entity/configs/node/agent.py:28-28](). This configuration specifies which skills an agent has access to and how they should be used.

Sources: [entity/configs/node/agent.py:28-28](), [entity/configs/node/__init__.py:8-8]()

---

## Extension Registration and Discovery

### Component Registry System

The registry system manages extension lifecycle: discovery, validation, registration, and activation.

```mermaid
graph TB
    subgraph "Discovery Phase"
        ScanFS["Scan Filesystem<br/>functions/<br/>.agents/skills/<br/>Custom modules"]
        ImportModules["Import Modules<br/>Dynamic loading"]
    end
    
    subgraph "Validation Phase"
        ExtractMetadata["Extract Metadata<br/>Decorators<br/>Interface compliance"]
        SchemaValidation["Schema Validation<br/>entity/ schemas<br/>Type checking"]
    end
    
    subgraph "Registration Phase"
        Registry["Component Registry<br/>Maintains extension map<br/>key: name<br/>value: callable"]
        BuildCallableMap["Build Callable Map<br/>Function references<br/>Class instances"]
    end
    
    subgraph "Activation Phase"
        RuntimeIntegration["Runtime Integration<br/>Make available to agents"]
    end
    
    ScanFS --> ImportModules
    ImportModules --> ExtractMetadata
    ExtractMetadata --> SchemaValidation
    SchemaValidation -->|Pass| BuildCallableMap
    SchemaValidation -->|Fail| ErrorLog["Error Log<br/>Extension skipped"]
    BuildCallableMap --> Registry
    Registry --> RuntimeIntegration
```

**Extension Registration Pipeline**

Sources: Diagram 5 from overview, [README.md:186-191]()

### Registry Implementation

The registry maintains mappings between extension names and their implementations:

| Registry Type | Key | Value | Access Pattern |
|--------------|-----|-------|----------------|
| Tool Registry | Function name | Callable reference | `registry.get_tool(name)` |
| Provider Registry | Provider ID | Provider instance | `registry.get_provider(id)` |
| Node Registry | Node type | Node class | `registry.get_node_type(type)` |
| Memory Registry | Backend name | Backend class | `registry.get_memory(name)` |
| Skill Registry | Skill ID | Skill metadata | `registry.get_skill(id)` |

Sources: Diagram 5 from overview

---

## Extension Best Practices

### Tool Development Guidelines

1. **Schema Completeness**: Provide detailed docstrings—LLMs use them to understand when to invoke tools
2. **Error Handling**: Implement robust error handling with clear error messages
3. **Type Annotations**: Use Python type hints for automatic schema generation
4. **Idempotency**: Design tools to be safe for retry (where applicable)
5. **Logging**: Use structured logging for debugging

### Provider Integration Guidelines

1. **Rate Limiting**: Implement client-side rate limiting for API calls
2. **Retry Logic**: Handle transient failures with exponential backoff
3. **Streaming Support**: Implement streaming for real-time feedback
4. **Model Validation**: Verify model availability before execution
5. **Cost Tracking**: Log token usage for cost monitoring

### Memory Backend Guidelines

1. **Persistence**: Clearly document persistence guarantees
2. **Concurrency**: Handle concurrent access safely
3. **Cleanup**: Implement cleanup for stale data
4. **Size Limits**: Enforce memory limits to prevent unbounded growth
5. **Search Performance**: Optimize query performance for large datasets

### Skill Authoring Guidelines

1. **Clarity**: Write clear and concise skill descriptions in `SKILL.md`.
2. **Examples**: Provide concrete examples of how the skill should be used.
3. **References**: Link to relevant documentation or external resources.
4. **Modularity**: Design skills to be focused on a single, well-defined task.

Sources: [README.md:184-195](), [README-zh.md:182-193]()

---

## Extension Examples by Domain

### Data Visualization Domain

Workflows like `data_visualization_enhanced.yaml` use custom tools for data processing:

```mermaid
graph LR
    CSVTool["CSV Reader Tool<br/>functions/data_tools.py<br/>Read/parse CSV"]
    AnalysisTool["Analysis Tool<br/>functions/data_tools.py<br/>Statistical analysis"]
    ChartTool["Chart Generation Tool<br/>functions/data_tools.py<br/>Matplotlib/Seaborn"]
    
    Agent["Data Analyst Agent"] --> CSVTool
    Agent --> AnalysisTool
    Agent --> ChartTool
    
    CSVTool -.-> Pandas["Pandas Library"]
    ChartTool -.-> Matplotlib["Matplotlib Library"]
    ChartTool -.-> Seaborn["Seaborn Library"]
```

**Data Visualization Extension Stack**

Sources: [README.md:207](), [README-zh.md:207]()

### 3D Generation Domain

The `blender_3d_builder_hub.yaml` workflow integrates external 3D software through custom tools:

```mermaid
graph LR
    BlenderTool["Blender Tool<br/>functions/blender_tools.py<br/>3D operations wrapper"]
    MCPBridge["MCP Bridge<br/>Model Context Protocol<br/>IPC with Blender"]
    BlenderApp["Blender Application<br/>External Process"]
    
    Agent["3D Modeler Agent"] --> BlenderTool
    BlenderTool --> MCPBridge
    MCPBridge --> BlenderApp
```

**3D Generation Extension Stack**

Sources: [README.md:209](), [README-zh.md:209]()

### Research Domain

The `deep_research_v1.yaml` workflow uses web search integration:

```mermaid
graph LR
    SearchTool["Web Search Tool<br/>functions/search_tools.py<br/>API wrapper"]
    SerperAPI["Serper API<br/>Web search service"]
    
    JinaTool["Jina Tool<br/>functions/embedding_tools.py<br/>Embedding generation"]
    JinaAPI["Jina AI API<br/>Embedding service"]
    
    Agent["Research Agent"] --> SearchTool
    Agent --> JinaTool
    SearchTool --> SerperAPI
    JinaTool --> JinaAPI
```

**Research Domain Extension Stack**

Environment variables required:
- `SERPER_DEV_API_KEY`: For web search functionality
- `JINA_API_KEY`: For embedding generation

Sources: [README.md:211](), [README-zh.md:211](), [README.md:141]()

---

## Extension Configuration Reference

### Environment Variables for Extensions

Extensions access API keys and configuration through environment variables defined in `.env`:

| Variable | Purpose | Required By |
|----------|---------|-------------|
| `API_KEY` | Primary LLM provider API key | All workflows |
| `BASE_URL` | LLM provider base URL | All workflows |
| `SERPER_DEV_API_KEY` | Web search API key | Research workflows |
| `JINA_API_KEY` | Embedding API key | Research workflows |

Variable substitution uses `${VAR}` syntax in YAML files. See [Configuration Reference](#9) for complete details.

Sources: [README.md:139-142](), [README-zh.md:137-140]()

### Extension Loading Order

```mermaid
graph TB
    Start["System Startup"] --> LoadEnv["Load .env<br/>Environment variables"]
    LoadEnv --> LoadSchemas["Load entity/ Schemas<br/>Validation rules"]
    LoadSchemas --> ScanExtensions["Scan extensions<br/>functions/ directory<br/>.agents/skills/ directory"]
    ScanExtensions --> ValidateExt["Validate Extensions<br/>Against schemas"]
    ValidateExt --> RegisterExt["Register Extensions<br/>Build registry"]
    RegisterExt --> InitRuntime["Initialize Runtime<br/>Make available"]
    InitRuntime --> Ready["System Ready"]
```

**Extension Loading Sequence**

Sources: [README.md:186-191](), Diagram 5 from overview

---

## Summary

The Extension System provides five primary extension points:

1.  **Custom Nodes**: Extend workflow components with new node types. For details, see [Custom Nodes](#7.1).
2.  **Custom Providers**: Integrate additional LLM backends. For details, see [Custom Providers](#7.2).
3.  **Custom Tools** (`functions/`): Add domain-specific functionality (most common). For details, see [Custom Tools](#7.3).
4.  **Memory Backends**: Implement custom storage solutions. For details, see [Memory Backends](#7.4).
5.  **Authoring Agent Skills**: Define reusable agent behaviors. For details, see [Authoring Agent Skills](#7.5).

Each extension type implements a standard interface, validated by the `entity/` schemas and registered through a discovery system. The modular architecture enables ChatDev 2.0 to support diverse domains (data analysis, 3D generation, research) without core code modifications.

Sources: [README.md:186-195](), [README-zh.md:184-193](), Diagram 5 from overview

---

