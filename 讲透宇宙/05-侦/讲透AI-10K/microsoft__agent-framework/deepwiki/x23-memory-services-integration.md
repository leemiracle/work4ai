<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Memory Services Integration · fetched 2026-11-19 -->

# Memory Services Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [docs/features/vector-stores-and-embeddings/README.md](docs/features/vector-stores-and-embeddings/README.md)
- [dotnet/Directory.Packages.props](dotnet/Directory.Packages.props)
- [dotnet/agent-framework-dotnet.slnx](dotnet/agent-framework-dotnet.slnx)
- [dotnet/eng/verify-samples/AgentsSamples.cs](dotnet/eng/verify-samples/AgentsSamples.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/ProductCatalog.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/ProductCatalog.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/Program.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/Program.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/AgentWithMemory_Step07_FileMemoryProvider.csproj](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/AgentWithMemory_Step07_FileMemoryProvider.csproj)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/Program.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/Program.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/AgentWithMemory_Step08_MemoryUsingCosmosNoSql.csproj](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/AgentWithMemory_Step08_MemoryUsingCosmosNoSql.csproj)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/Program.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/Program.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step09_MemoryUsingMem0Sharp/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step09_MemoryUsingMem0Sharp/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/README.md](dotnet/samples/02-agents/AgentWithMemory/README.md)
- [dotnet/samples/AGENTS.md](dotnet/samples/AGENTS.md)
- [python/packages/azure-ai-search/AGENTS.md](python/packages/azure-ai-search/AGENTS.md)
- [python/packages/azure-ai-search/README.md](python/packages/azure-ai-search/README.md)
- [python/packages/azure-ai-search/agent_framework_azure_ai_search/__init__.py](python/packages/azure-ai-search/agent_framework_azure_ai_search/__init__.py)
- [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py](python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py)
- [python/packages/azure-ai-search/agent_framework_azure_ai_search/_vector_store.py](python/packages/azure-ai-search/agent_framework_azure_ai_search/_vector_store.py)
- [python/packages/azure-ai-search/agent_framework_azure_ai_search/py.typed](python/packages/azure-ai-search/agent_framework_azure_ai_search/py.typed)
- [python/packages/azure-ai-search/tests/test_aisearch_context_provider.py](python/packages/azure-ai-search/tests/test_aisearch_context_provider.py)
- [python/packages/azure-ai-search/tests/test_vector_store.py](python/packages/azure-ai-search/tests/test_vector_store.py)
- [python/packages/azure-ai-search/tests/test_vector_store_integration.py](python/packages/azure-ai-search/tests/test_vector_store_integration.py)
- [python/packages/core/agent_framework/_filesystem.py](python/packages/core/agent_framework/_filesystem.py)
- [python/packages/core/agent_framework/_harness/_memory.py](python/packages/core/agent_framework/_harness/_memory.py)
- [python/packages/core/agent_framework/_harness/_todo.py](python/packages/core/agent_framework/_harness/_todo.py)
- [python/packages/core/agent_framework/_in_memory.py](python/packages/core/agent_framework/_in_memory.py)
- [python/packages/core/agent_framework/_vector_filters.py](python/packages/core/agent_framework/_vector_filters.py)
- [python/packages/core/agent_framework/_vectors.py](python/packages/core/agent_framework/_vectors.py)
- [python/packages/core/tests/core/test_filesystem.py](python/packages/core/tests/core/test_filesystem.py)
- [python/packages/core/tests/core/test_harness_memory.py](python/packages/core/tests/core/test_harness_memory.py)
- [python/packages/core/tests/core/test_harness_todo.py](python/packages/core/tests/core/test_harness_todo.py)
- [python/packages/core/tests/core/test_in_memory.py](python/packages/core/tests/core/test_in_memory.py)
- [python/packages/core/tests/core/test_vectors.py](python/packages/core/tests/core/test_vectors.py)
- [python/samples/02-agents/context_providers/azure_ai_search/README.md](python/samples/02-agents/context_providers/azure_ai_search/README.md)
- [python/samples/02-agents/context_providers/azure_ai_search/search_context_agentic.py](python/samples/02-agents/context_providers/azure_ai_search/search_context_agentic.py)
- [python/samples/02-agents/declarative/README.md](python/samples/02-agents/declarative/README.md)
- [python/samples/02-agents/vector_stores/README.md](python/samples/02-agents/vector_stores/README.md)
- [python/samples/AGENTS.md](python/samples/AGENTS.md)

</details>



## Purpose and Scope

The Agent Framework integrates with specialized memory and storage services to provide persistent, semantically rich state management for AI agents. These services power retrieval-augmented generation (RAG), long-term session histories, context enrichment pipelines, and workflow checkpointing. This page covers the implementation details, data flow, and key classes for:

- **Mem0**: Managed semantic memory service (`Mem0ContextProvider`) [python/packages/mem0/agent_framework_mem0/_context_provider.py:44-123]().
- **Redis**: High-performance context and history providers with vector indexing.
- **Azure Cosmos DB**: Durable NoSQL storage for chat history, workflow checkpointing, and agent memory (`CosmosMemoryContextProvider`) [python/packages/azure-cosmos-memory/agent_framework_azure_cosmos_memory/_context_provider.py:76-148]().
- **Azure AI Search**: Semantic and hybrid search powering context enrichment (`AzureAISearchContextProvider`) [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py:3-7]().
- **Foundry Memory Store**: Managed memory abstractions integrated within Azure AI Foundry projects.
- **Vector Stores**: Schema-driven vector collections (`BaseVectorStore`, `InMemoryCollection`, `VectorStoreField`) [python/packages/core/agent_framework/_in_memory.py:3-4](), [python/packages/core/agent_framework/_vectors.py:25-50]().

---

## Architecture: Natural Language to Code Entity Space

The following diagram bridges conceptual memory requirements to concrete codebase artifacts across .NET and Python implementations.

### Title: Memory Service to Code Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        SemanticMemory["Semantic Memory Services"]
        LongTermPersistence["Long-Term Persistence"]
        ContextInjection["Context Enrichment"]
        RAGSearch["Vector RAG Retrieval"]
        ChatHistory["Chat History & Checkpoints"]
    end

    subgraph DotNetCodeEntities[model=".NET Code Entities"]
        CHMP["ChatHistoryMemoryProvider"]
        M0P_NET["Mem0Provider"]
        CCHP["CosmosChatHistoryProvider"]
        CCP["CosmosCheckpointStore"]
    end

    subgraph PythonCodeEntities[model="Python Code Entities"]
        M0P_PY["Mem0ContextProvider"]
        AISCP["AzureAISearchContextProvider"]
        CMCP["CosmosMemoryContextProvider"]
        RCP["RedisContextProvider"]
        RHP["RedisHistoryProvider"]
        VCP["VectorCollectionContextProvider"]
        VS["BaseVectorStore"]
    end

    SemanticMemory --> CHMP
    SemanticMemory --> M0P_PY
    LongTermPersistence --> RCP
    LongTermPersistence --> M0P_NET
    ContextInjection --> AISCP
    ContextInjection --> CMCP
    RAGSearch --> VCP
    ChatHistory --> CCHP
    ChatHistory --> RHP
    ChatHistory --> CCP

    CHMP -.->|"delegates to"| VS
    M0P_PY -.->|"uses"| M0AsyncClient["mem0.AsyncMemoryClient"]
    CCHP -.->|"uses"| CosmosClient["Microsoft.Azure.Cosmos.CosmosClient"]
    AISCP -.->|"uses"| SearchClient["azure.search.documents.aio.SearchClient"]
    CMCP -.->|"uses"| CosmosMemoryClient["azure.cosmos.agent_memory.aio.AsyncCosmosMemoryClient"]
```

Sources:
- [python/packages/mem0/agent_framework_mem0/_context_provider.py:44-123]()
- [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py:35-50]()
- [python/packages/azure-cosmos-memory/agent_framework_azure_cosmos_memory/_context_provider.py:76-148]()
- [python/packages/core/agent_framework/_vectors.py:25-50]()
- [python/packages/core/agent_framework/_in_memory.py:27-40]()

---

## Mem0 Integration

Mem0 provides managed semantic memory with separation of storage and retrieval scopes.

### Implementation Details (`Mem0ContextProvider`)

- **Base Abstraction:** Inherits from `ContextProvider` to participate in session run lifecycles (`before_run`) [python/packages/mem0/agent_framework_mem0/_context_provider.py:44-62]().
- **Client Management:** Wraps `mem0.AsyncMemoryClient` or OSS `mem0.AsyncMemory`, instantiating default clients if omitted [python/packages/mem0/agent_framework_mem0/_context_provider.py:67-123]().
- **Scope Partitioning:** Distinguishes persistence scope (`application_id`, `agent_id`, `user_id`) from query scope (`search_application_id`, `search_agent_id`, `search_user_id`) [python/packages/mem0/agent_framework_mem0/_context_provider.py:50-62]().
- **Context Injection:** Queries stored memories using input user messages, formatting results into a system context message injected into `SessionContext.context_messages` [python/packages/mem0/agent_framework_mem0/_context_provider.py:119-186]().

### Title: Data Flow for Mem0 Context Injection

```mermaid
flowchart TD
    UserInput["InputUserMessages"] --> ExtractQuery["ConcatenateQueryText"]
    ExtractQuery --> SearchMem0["SearchMem0MemoriesAPI"]
    SearchMem0 --> ReceiveMatches["ReceiveMatchingMemories"]
    ReceiveMatches --> FormatContext["FormatAsSystemMessage"]
    FormatContext --> InjectContext["InjectIntoSessionContextMessages"]
    InjectContext --> AgentRun["AgentExecution"]
```

Sources:
- [python/packages/mem0/agent_framework_mem0/_context_provider.py:44-186]()

---

## Azure AI Search Integration

The `AzureAISearchContextProvider` supports advanced search retrieval backed by `azure.search.documents.aio.SearchClient` [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py:35-36]().

### Search Modes

- **Semantic Mode:** Executes hybrid vector and keyword searches with semantic ranking on search indices [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py:175-185]().
- **Agentic Mode:** Utilizes Knowledge Base retrieval contracts with multi-hop query intent processing [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py:180-250]().

### SDK Version Detection

- Inspects installed `azure-search-documents` library versions at runtime via `_installed_search_documents_version` [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py:144-150]().
- Conditionally enables extended reasoning and preview features based on availability checks [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py:70-130]().

Sources:
- [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py:35-250]()

---

## Azure Cosmos DB History, Checkpoint, and Memory Providers

Azure Cosmos DB provides durable NoSQL persistence for multi-turn sessions, workflow checkpoints, and agent memory.

### Key Components

- **`CosmosMemoryContextProvider`:** Leverages `AsyncCosmosMemoryClient` for fact extraction, episodic memory categorization (`fact`, `procedural`, `episodic`), and consolidation [python/packages/azure-cosmos-memory/agent_framework_azure_cosmos_memory/_context_provider.py:35-81]().
- **Chat History & Checkpoint Providers:** .NET implementations such as `CosmosChatHistoryProvider` and `CosmosCheckpointStore` use `Microsoft.Azure.Cosmos` to persist state across distributed agent runs [dotnet/Directory.Packages.props:23-45]().
- **Processor Configuration:** Automated background extraction intervals and thresholds managed via `ProcessorConfig` [python/packages/azure-cosmos-memory/agent_framework_azure_cosmos_memory/_context_provider.py:62-74]().

### Title: Cosmos Memory Data Flow

```mermaid
flowchart TD
    SessionMsgs["SessionInputMessages"] --> CosmosProvider["CosmosMemoryContextProvider"]
    CosmosProvider --> AsyncClient["AsyncCosmosMemoryClient"]
    AsyncClient --> CosmosContainer["AzureCosmosDbContainer"]
    CosmosContainer --> AsyncClient
    AsyncClient --> CosmosProvider
    CosmosProvider --> EnrichedCtx["InjectExtractedMemoriesIntoContext"]
```

Sources:
- [python/packages/azure-cosmos-memory/agent_framework_azure_cosmos_memory/_context_provider.py:35-148]()
- [dotnet/Directory.Packages.props:23-45]()

---

## Redis Context and History Providers

Redis provides high-performance data structures for low-latency context caching, conversation history, and vector similarity search.

### Implementation Roles

- **`RedisContextProvider`:** Caches active session context, summary buffers, and frequently accessed state variables in Redis hashes.
- **`RedisHistoryProvider`:** Stores serialized conversation transcripts using Redis string/list structures, mapping session identifiers to ordered chat messages.
- **Vector Indexing:** Utilizes Redis Search vector fields (`HNSW` or `FLAT`) to execute fast approximate nearest neighbor (ANN) searches for context retrieval.

Sources:
- [python/packages/core/agent_framework/_vectors.py:25-50]()

---

## Foundry Memory Store

The Foundry Memory Store provides managed memory capabilities integrated within Azure AI Foundry projects.

### Integration Mechanics

- **Project-Scoped Client:** Connects to Azure AI Foundry endpoints via `FoundryChatClient` or project memory REST APIs.
- **Session Isolation:** Automatically associates agent memory namespaces with project session identifiers, ensuring secure multi-tenant memory boundaries.
- **Semantic Sync:** Synchronizes local conversation memory state with managed cloud stores during checkpointing phases.

Sources:
- [python/samples/AGENTS.md:75-97]()

---

## Vector Stores and Context Providers

Vector stores generalize vector collection management and distance calculations across storage backends (`BaseVectorStore`, `BaseVectorCollection`, `InMemoryCollection`) [python/packages/core/agent_framework/_in_memory.py:27-30](), [python/packages/core/agent_framework/_vectors.py:25-30]().

### Core Abstractions

- **VectorStore Models:** Schema definitions annotated with field metadata via `@vectorstoremodel` and `VectorStoreField` [python/packages/core/tests/core/test_vectors.py:57-86]().
- **`InMemoryCollection`:** Dependency-free vector store implementation supporting collection lifecycle methods (`ensure_collection_exists`, `upsert`, `get`, `delete`) and distance functions (`cosine_similarity`, `euclidean_distance`) [python/packages/core/agent_framework/_in_memory.py:82-156]().
- **Portable Filters:** Composable filter syntax evaluated in-memory or translated to backend query filters (`Filter`, `FilterGroup`) [python/packages/core/agent_framework/_vector_filters.py:39-62]().

### Title: Vector Store and Indexing Architecture

```mermaid
graph TD
    subgraph StorageSpace["Vector Storage Space"]
        VS["BaseVectorStore"]
        VC["BaseVectorCollection"]
        IMC["InMemoryCollection"]
        AZSC["AzureAISearchCollection"]
    end

    subgraph QueryExecution["Query and Filtering"]
        FilterExpr["FilterExpression"]
        FilterGrp["FilterGroup"]
        DistCalc["_calculate_score"]
    end

    VS --> VC
    VC --> IMC
    VC --> AZSC
    IMC --> FilterExpr
    IMC --> FilterGrp
    IMC --> DistCalc
```

Sources:
- [python/packages/core/agent_framework/_vectors.py:25-50]()
- [python/packages/core/agent_framework/_in_memory.py:27-156]()
- [python/packages/core/agent_framework/_vector_filters.py:21-40]()

---

## Summary Matrix

| Service | Primary Language | Purpose | Key Classes |
| --- | --- | --- | --- |
| Mem0 | Python | Semantic memory with separated scopes | `Mem0ContextProvider` [python/packages/mem0/agent_framework_mem0/_context_provider.py:44-62]() |
| Azure Cosmos DB | Python / .NET | Long-term memory, history, checkpoints | `CosmosMemoryContextProvider` [python/packages/azure-cosmos-memory/agent_framework_azure_cosmos_memory/_context_provider.py:35-81]() |
| Azure AI Search | Python | Hybrid semantic search & Knowledge Base retrieval | `AzureAISearchContextProvider` [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py:35-36]() |
| Redis | Python / .NET | Low-latency context caching and history | `RedisContextProvider`, `RedisHistoryProvider` |
| Vector Stores | Python | Schema-driven vector models and collections | `InMemoryCollection`, `VectorStoreField` [python/packages/core/agent_framework/_in_memory.py:82-88]() |

Sources:
- [python/packages/mem0/agent_framework_mem0/_context_provider.py:44-62]()
- [python/packages/azure-cosmos-memory/agent_framework_azure_cosmos_memory/_context_provider.py:35-81]()
- [python/packages/azure-ai-search/agent_framework_azure_ai_search/_context_provider.py:35-36]()
- [python/packages/core/agent_framework/_in_memory.py:82-88]()

---

