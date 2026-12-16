<!-- source: DeepWiki mcp.deepwiki.com · repo apify/apify-mcp-server · page 4 Tools System · fetched 2026-11-13 -->

# Tools System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/index.ts](src/tools/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [tests/unit/utils.auth.test.ts](tests/unit/utils.auth.test.ts)

</details>



This document covers the Tools System, which is responsible for managing, creating, and executing tools within the Apify MCP Server. The system transforms Apify Actors into MCP-compatible tools, manages built-in helper tools, and provides dynamic tool loading capabilities. For information about the core server architecture, see [Core Server Components](#3.1). For details about specific tool categories and their usage, see [Tool Categories and Organization](#4.3).

## Tool Types and Architecture

The Tools System supports three distinct types of tools, each with different creation and execution patterns:

```mermaid
graph TD
    ToolSystem["Tools System"]
    
    subgraph "Tool Types"
        InternalTools["Internal Tools<br/>type: 'internal'"]
        ActorTools["Actor Tools<br/>type: 'actor'"]
        ActorMCPTools["Actor-MCP Tools<br/>type: 'actor-mcp'"]
    end
    
    subgraph "Internal Tool Sources"
        HelperFunctions["Helper Functions<br/>callActor, searchActors"]
        StaticDefinitions["Static Definitions<br/>addTool, fetchActorDetailsTool"]
    end
    
    subgraph "Actor Tool Sources"
        ApifyActors["Apify Actors<br/>getNormalActorsAsTools()"]
        SchemaTransform["Schema Transformation<br/>transformActorInputSchemaProperties()"]
    end
    
    subgraph "Actor-MCP Tool Sources"
        MCPServers["MCP Server Actors<br/>getMCPServersAsTools()"]
        ProxyConnection["Proxy Connection<br/>connectMCPClient()"]
    end
    
    ToolSystem --> InternalTools
    ToolSystem --> ActorTools  
    ToolSystem --> ActorMCPTools
    
    InternalTools --> HelperFunctions
    InternalTools --> StaticDefinitions
    
    ActorTools --> ApifyActors
    ActorTools --> SchemaTransform
    
    ActorMCPTools --> MCPServers
    ActorMCPTools --> ProxyConnection
```

**Sources:** [src/tools/actor.ts:154-200](), [src/tools/actor.ts:202-245](), [src/tools/helpers.ts:14-69](), [src/tools/index.ts:19-51]()

## Tool Categories and Organization

Tools are organized into categories that group related functionality and determine which tools are enabled by default:

| Category | Purpose | Default Enabled | Tools |
|----------|---------|-----------------|-------|
| `actors` | Actor discovery and execution | ✓ | `fetchActorDetailsTool`, `searchActors`, `callActor` |
| `docs` | Apify documentation access | ✓ | `searchApifyDocsTool`, `fetchApifyDocsTool` |
| `runs` | Actor run management | ✗ | `getActorRun`, `getUserRunsList`, `getActorRunLog` |
| `storage` | Data storage access | ✗ | `getDataset`, `getDatasetItems`, `getKeyValueStore` |
| `experimental` | Experimental features | ✗ | `addTool` |
| `dev` | Development utilities | ✗ | `getHtmlSkeleton` |

```mermaid
graph LR
    subgraph "Tool Loading Process"
        DefaultCategories["toolCategoriesEnabledByDefault<br/>['actors', 'docs']"]
        CategoryFilter["getExpectedToolsByCategories()"]
        DefaultTools["defaultTools"]
        DynamicLoading["Dynamic Actor Loading<br/>getActorsAsTools()"]
        FinalToolset["Complete Tool Set"]
    end
    
    DefaultCategories --> CategoryFilter
    CategoryFilter --> DefaultTools
    DefaultTools --> FinalToolset
    DynamicLoading --> FinalToolset
```

**Sources:** [src/tools/index.ts:19-58](), [src/tools/actor.ts:247-290]()

## Actor Tool Creation Process

The transformation of Apify Actors into MCP tools follows a structured pipeline that handles schema processing, validation, and tool configuration:

```mermaid
flowchart TD
    subgraph "Actor Discovery"
        ActorIdOrName["Actor ID/Name Input"]
        CacheCheck["actorDefinitionPrunedCache.get()"]
        FetchDefinition["getActorDefinition()"]
        CacheStore["actorDefinitionPrunedCache.set()"]
    end
    
    subgraph "Schema Processing Pipeline"
        RawSchema["Raw Actor Input Schema"]
        TransformSchema["transformActorInputSchemaProperties()"]
        AddSchemaId["Add $id: getToolSchemaID()"]
        CompileValidation["fixedAjvCompile(ajv, schema)"]
    end
    
    subgraph "Tool Creation"
        ToolEntry["ToolEntry Creation"]
        ToolName["actorNameToToolName()"]
        MemoryLimit["Memory: ACTOR_MAX_MEMORY_MBYTES"]
        Description["Actor Description + Instructions"]
    end
    
    ActorIdOrName --> CacheCheck
    CacheCheck -->|miss| FetchDefinition
    FetchDefinition --> CacheStore
    CacheCheck -->|hit| RawSchema
    CacheStore --> RawSchema
    
    RawSchema --> TransformSchema
    TransformSchema --> AddSchemaId
    AddSchemaId --> CompileValidation
    
    CompileValidation --> ToolEntry
    ToolEntry --> ToolName
    ToolEntry --> MemoryLimit
    ToolEntry --> Description
```

**Sources:** [src/tools/actor.ts:154-200](), [src/tools/actor.ts:247-290](), [src/tools/utils.ts](), [src/tools/build.ts]()

## Schema Processing Pipeline

Actor input schemas undergo comprehensive transformation to ensure MCP compatibility and optimal user experience:

```mermaid
graph TD
    subgraph "Schema Transformation Steps"
        InputSchema["Original Actor Schema"]
        MarkRequired["Mark Required Properties<br/>Add 'REQUIRED' prefix"]
        BuildNested["Build Nested Properties<br/>Handle proxy, requestListSources"]
        FilterProps["Filter Schema Properties<br/>Remove unsupported types"]
        ShortenProps["Shorten Properties<br/>Truncate long descriptions"]
        AddEnums["Add Enums to Descriptions<br/>Include examples"]
        FinalSchema["MCP-Compatible Schema"]
    end
    
    InputSchema --> MarkRequired
    MarkRequired --> BuildNested
    BuildNested --> FilterProps
    FilterProps --> ShortenProps
    ShortenProps --> AddEnums
    AddEnums --> FinalSchema
    
    subgraph "Schema Validation"
        JsonSchemaId["Add unique $id identifier"]
        AjvCompile["Compile AJV validator"]
        ValidationReady["Ready for Tool Use"]
    end
    
    FinalSchema --> JsonSchemaId
    JsonSchemaId --> AjvCompile
    AjvCompile --> ValidationReady
```

**Sources:** [src/tools/actor.ts:154-200](), [src/tools/utils.ts](), [src/utils/schema-generation.js]()

## Tool Execution Flow

The execution of tools varies by type, with actor tools following a comprehensive execution pattern that includes progress tracking and result processing:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "ActorsMcpServer"
    participant Tool as "Tool Handler"
    participant ApifyAPI as "Apify API"
    participant ProgressTracker as "ProgressTracker"
    
    Client->>Server: "Tool Call Request"
    Server->>Tool: "Validate Input Schema"
    Tool->>Tool: "ajvValidate(input)"
    Tool->>ApifyAPI: "actorClient.start(input)"
    ApifyAPI-->>Tool: "ActorRun Object"
    
    Tool->>ProgressTracker: "startActorRunUpdates()"
    ProgressTracker->>ApifyAPI: "Monitor Run Status"
    
    Tool->>ApifyAPI: "run.waitForFinish()"
    ApifyAPI-->>Tool: "Completed Run"
    
    Tool->>ApifyAPI: "dataset.listItems()"
    ApifyAPI-->>Tool: "Dataset Items"
    
    Tool->>Tool: "generateSchemaFromItems()"
    Tool->>Tool: "ensureOutputWithinCharLimit()"
    Tool->>Tool: "buildActorResponseContent()"
    Tool-->>Server: "Tool Response"
    Server-->>Client: "MCP Response"
```

**Sources:** [src/tools/actor.ts:58-132](), [src/tools/actor.ts:346-456](), [src/utils/progress.js](), [src/utils/actor-response.js]()

## Dynamic Tool Management

The system supports dynamic addition and management of tools during runtime, allowing users to expand available functionality:

```mermaid
graph TB
    subgraph "Dynamic Tool Loading"
        AddToolRequest["addTool Tool Call<br/>HelperTools.ACTOR_ADD"]
        ValidateActor["Parse addToolArgsSchema"]
        CheckExisting["apifyMcpServer.listAllToolNames()"]
        LoadNewTool["loadActorsAsTools([actorId])"]
        NotifyChange["sendNotification('tools/list_changed')"]
    end
    
    subgraph "Tool Categories Configuration"
        DefaultConfig["toolCategoriesEnabledByDefault"]
        RuntimeConfig["CLI Args: --tools"]
        URLParams["URL Params: ?tools=actors,docs"]
        FinalSelection["Selected Tool Categories"]
    end
    
    subgraph "Tool Discovery Methods"
        StaticTools["Static Tool Definitions"]
        ActorSearch["searchActorsByKeywords()"]
        UserInput["User-Specified Actors"]
        MCPServerProx["MCP Server Proxying"]
    end
    
    AddToolRequest --> ValidateActor
    ValidateActor --> CheckExisting
    CheckExisting --> LoadNewTool
    LoadNewTool --> NotifyChange
    
    DefaultConfig --> FinalSelection
    RuntimeConfig --> FinalSelection
    URLParams --> FinalSelection
    
    FinalSelection --> StaticTools
    FinalSelection --> ActorSearch
    FinalSelection --> UserInput
    FinalSelection --> MCPServerProx
```

**Sources:** [src/tools/helpers.ts:14-69](), [src/tools/store_collection.ts:70-114](), [src/tools/index.ts:52-58]()

## Call Actor Tool Implementation

The `callActor` tool implements a mandatory two-step process for safely executing any Actor from the Apify Store:

```mermaid
stateDiagram-v2
    [*] --> InfoStep: "step='info' (default)"
    InfoStep --> ValidateActor: "fetchActorDetails()"
    ValidateActor --> ReturnSchema: "Actor found"
    ValidateActor --> ErrorResponse: "Actor not found"
    ReturnSchema --> CallStep: "User calls with step='call'"
    
    CallStep --> ValidateInput: "Parse input against schema"
    ValidateInput --> ValidateSkyfireMode: "Check Skyfire requirements"
    ValidateSkyfireMode --> ExecuteActor: "callActorGetDataset()"
    ValidateSkyfireMode --> SkyfireInstructions: "Missing skyfire-pay-id"
    
    ExecuteActor --> MonitorProgress: "ProgressTracker.startActorRunUpdates()"
    MonitorProgress --> ProcessResults: "buildActorResponseContent()"
    ProcessResults --> [*]
    
    ErrorResponse --> [*]
    SkyfireInstructions --> [*]
```

**Sources:** [src/tools/actor.ts:315-456](), [src/tools/actor.ts:292-313]()

---

