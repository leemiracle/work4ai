<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 5 REST API Server · fetched 2026-11-18 -->

# REST API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/env.example](docker/env.example)
- [mirix/client/__init__.py](mirix/client/__init__.py)
- [mirix/client/remote_client.py](mirix/client/remote_client.py)
- [mirix/client/remote_client_terminal.py](mirix/client/remote_client_terminal.py)
- [mirix/server/rest_api.py](mirix/server/rest_api.py)
- [mirix/server/rest_api_terminal.py](mirix/server/rest_api_terminal.py)
- [samples/run_client.py](samples/run_client.py)
- [scripts/start_server.py](scripts/start_server.py)

</details>



The REST API Server is a FastAPI-based HTTP service that wraps the `SyncServer` functionality, providing REST endpoints for remote clients to interact with the MIRIX memory system. This server enables cloud deployments where clients connect via `MirixClient` (with API key authentication) or `MirixTerminalClient` (with client ID authentication).

The REST API server provides endpoints for agent management, memory operations, authentication, and queue-based asynchronous processing. All memory operations are processed through a queue system with trace tracking for monitoring and debugging.

For information about the agent system, see [Agent System (6)](#6). For memory system details, see [Memory System (7)](#7). For queue processing, see [Asynchronous Processing (8)](#8).

## Server Architecture and Initialization

The REST API server is implemented in `mirix/server/rest_api.py` as a FastAPI application. It wraps a singleton `SyncServer` instance and provides HTTP endpoints for all operations.

### FastAPI Application Structure

```mermaid
graph TB
    subgraph "FastAPI Application"
        APP["app = FastAPI()"]
        ROUTER["router = APIRouter()"]
        LIFESPAN["lifespan context manager"]
        MIDDLEWARE["CORS + Auth Middleware"]
    end
    
    subgraph "Initialization (Startup)"
        INIT["initialize()"]
        SERVER["get_server()"]
        SYNCSERVER["_server = SyncServer()"]
        QUEUE["initialize_queue()"]
        WORKERS["QueueManager workers"]
    end
    
    subgraph "Cleanup (Shutdown)"
        CLEANUP["cleanup()"]
        QMGR["get_queue_manager()"]
        STOP["queue_manager.cleanup()"]
    end
    
    APP --> LIFESPAN
    APP --> MIDDLEWARE
    APP --> ROUTER
    
    LIFESPAN --> INIT
    INIT --> SERVER
    SERVER --> SYNCSERVER
    INIT --> QUEUE
    QUEUE --> WORKERS
    
    LIFESPAN --> CLEANUP
    CLEANUP --> QMGR
    QMGR --> STOP
```

**Sources:** [mirix/server/rest_api.py:112-145](), [mirix/server/rest_api.py:62-97]()

### Server Singleton Pattern

The REST API uses a singleton pattern for the `SyncServer` instance, ensuring all requests share the same server state:

```python
# Global singleton instance
_server: Optional[SyncServer] = None

def get_server() -> SyncServer:
    """Get or create the singleton SyncServer instance."""
    global _server
    if _server is None:
        logger.info("Creating SyncServer instance")
        _server = SyncServer()
    return _server
```

This pattern ensures consistent access to managers and database connections across all API endpoints.

**Sources:** [mirix/server/rest_api.py:58-68]()

### Lifespan Management

The server uses FastAPI's lifespan context manager to handle startup and shutdown:

```mermaid
sequenceDiagram
    participant App as "FastAPI App"
    participant Lifespan as "lifespan()"
    participant Init as "initialize()"
    participant Server as "SyncServer"
    participant Queue as "QueueManager"
    
    App->>Lifespan: Application startup
    Lifespan->>Init: await initialize()
    Init->>Server: get_server()
    Note over Server: Create singleton instance
    Init->>Queue: initialize_queue(server, num_workers)
    Note over Queue: Start worker threads
    Init-->>Lifespan: Initialization complete
    
    Note over App: Server runs and handles requests
    
    App->>Lifespan: Application shutdown
    Lifespan->>Init: await cleanup()
    Init->>Queue: queue_manager.cleanup()
    Note over Queue: Stop worker threads
    Init-->>Lifespan: Cleanup complete
```

The `initialize()` function:
- Creates the singleton `SyncServer` instance
- Initializes the queue system with configurable worker count (default from `settings.memory_queue_num_workers`)
- Starts background worker threads for async memory processing

**Sources:** [mirix/server/rest_api.py:71-124]()

### CORS and Middleware Configuration

The server includes CORS middleware for cross-origin requests and custom authentication middleware:

| Middleware | Purpose | Configuration |
|------------|---------|---------------|
| CORSMiddleware | Cross-origin requests | `allow_origins=["*"]`, all methods/headers enabled |
| inject_client_org_headers | Authentication | Resolves API key or JWT to client_id/org_id headers |

**Sources:** [mirix/server/rest_api.py:138-145](), [mirix/server/rest_api.py:148-203]()

## API Endpoints Reference

The REST API provides comprehensive endpoints organized into functional categories. All endpoints require authentication via API key (X-API-Key header) or JWT (Authorization header).

### Endpoint Categories

#### Agent Management Endpoints

```mermaid
graph LR
    subgraph "Agent Endpoints"
        LIST["GET /agents"]
        CREATE["POST /agents"]
        GET["GET /agents/{agent_id}"]
        UPDATE["PATCH /agents/{agent_id}"]
        DELETE["DELETE /agents/{agent_id}"]
        UPDATE_SYS["PATCH /agents/{agent_id}/system"]
        UPDATE_NAME["PATCH /agents/by-name/{agent_name}/system"]
    end
    
    subgraph "Request Models"
        CREATE_REQ["CreateAgentRequest"]
        UPDATE_REQ["UpdateAgentRequest"]
        SYS_REQ["UpdateSystemPromptRequest"]
    end
    
    subgraph "Operations"
        CREATE --> CREATE_REQ
        UPDATE --> UPDATE_REQ
        UPDATE_SYS --> SYS_REQ
        UPDATE_NAME --> SYS_REQ
    end
```

| Endpoint | Method | Purpose | Authentication |
|----------|--------|---------|----------------|
| `/agents` | GET | List all agents | X-API-Key or JWT |
| `/agents` | POST | Create new agent | X-API-Key or JWT |
| `/agents/{agent_id}` | GET | Get agent by ID | X-API-Key or JWT |
| `/agents/{agent_id}` | DELETE | Delete agent | X-API-Key or JWT |
| `/agents/{agent_id}/system` | PATCH | Update system prompt by ID | X-API-Key or JWT |
| `/agents/by-name/{agent_name}/system` | PATCH | Update system prompt by name | X-API-Key or JWT |

**Sources:** [mirix/server/rest_api.py:468-784]()

#### Memory Operation Endpoints

The memory endpoints handle message sending and queue-based async processing:

```mermaid
graph TB
    subgraph "Memory Message Flow"
        CLIENT["POST /agents/{agent_id}/messages"]
        REQ["SendMessageRequest"]
        QUEUE["put_messages()"]
        TRACE["MemoryQueueTrace"]
        RESPONSE["MirixResponse (202 Accepted)"]
    end
    
    CLIENT --> REQ
    REQ --> QUEUE
    QUEUE --> TRACE
    TRACE --> RESPONSE
```

The `/agents/{agent_id}/messages` endpoint accepts messages and queues them for async processing. Key fields:
- `message`: Message text content
- `role`: Message role (user/assistant)
- `user_id`: Optional end-user ID for attribution
- `filter_tags`: Optional tags for data isolation
- `use_cache`: Control Redis cache behavior

**Sources:** [mirix/server/rest_api.py:789-858]()

#### Tool Management Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/tools` | GET | List all tools |
| `/tools/{tool_id}` | GET | Get tool by ID |
| `/tools` | POST | Create new tool |
| `/tools/{tool_id}` | DELETE | Delete tool |

**Sources:** [mirix/server/rest_api.py:866-917]()

#### Block (Core Memory) Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/blocks` | GET | List blocks (filtered by label) |
| `/blocks/{block_id}` | GET | Get block by ID |
| `/blocks` | POST | Create new block |
| `/blocks/{block_id}` | DELETE | Delete block |

**Sources:** [mirix/server/rest_api.py:925-980]()

#### Configuration Endpoints

Configuration endpoints provide LLM model and embedding configuration information:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/config/llm` | GET | List available LLM configurations |
| `/config/llm/supported-models` | GET | List models with pricing configured |
| `/config/embedding` | GET | List available embedding configurations |

**Sources:** [mirix/server/rest_api.py:988-1046]()

#### Organization and User Management

```mermaid
graph TB
    subgraph "Multi-Tenant Hierarchy"
        ORG["Organizations<br/>/organizations"]
        CLIENT["Clients<br/>/clients"]
        USER["Users<br/>/users"]
        API_KEY["API Keys<br/>/clients/{id}/api-keys"]
    end
    
    ORG --> CLIENT
    CLIENT --> USER
    CLIENT --> API_KEY
```

Organization endpoints:
- `GET /organizations`: List organizations
- `POST /organizations`: Create organization
- `POST /organizations/create_or_get`: Create or retrieve organization

User endpoints:
- `GET /users/{user_id}`: Get user by ID
- `POST /users/create_or_get`: Create or retrieve user
- `DELETE /users/{user_id}`: Soft delete user
- `DELETE /users/{user_id}/memories`: Hard delete user memories

**Sources:** [mirix/server/rest_api.py:1048-1136](), [mirix/server/rest_api.py:1138-1243]()

#### Meta Agent Initialization

The meta agent initialization endpoint creates the hierarchical memory agent system:

```mermaid
graph LR
    POST["POST /memory/meta-agent/initialize"]
    REQ["InitializeMetaAgentRequest"]
    CONFIG["llm_config<br/>embedding_config<br/>meta_agent_config"]
    AGENTS["Create/Update Agents"]
    META["meta_memory_agent"]
    SUBS["Sub-agents:<br/>episodic, semantic,<br/>core, procedural,<br/>resource, knowledge"]
    
    POST --> REQ
    REQ --> CONFIG
    CONFIG --> AGENTS
    AGENTS --> META
    AGENTS --> SUBS
```

This endpoint:
1. Validates LLM and embedding configurations
2. Creates or updates the meta memory agent
3. Creates or updates all specialized sub-agents (episodic, semantic, etc.)
4. Loads system prompts from the configured folder
5. Sets up memory decay configuration

**Sources:** [mirix/server/rest_api.py:1245-1467]()

#### Memory Search and Retrieval

The memory retrieval endpoints support multiple search methods:

```mermaid
graph TB
    subgraph "Memory Retrieval Endpoints"
        CONV["POST /memory/retrieve/conversation"]
        TOPIC["POST /memory/retrieve/topic"]
        SEARCH["POST /memory/search"]
        SEARCH_ALL["POST /memory/search-all-users"]
    end
    
    subgraph "Search Methods"
        BM25["BM25 Full-text"]
        EMBED["Embedding Vector"]
        STRING["String Match"]
    end
    
    CONV --> BM25
    CONV --> EMBED
    TOPIC --> BM25
    TOPIC --> EMBED
    SEARCH --> BM25
    SEARCH --> EMBED
    SEARCH --> STRING
    SEARCH_ALL --> BM25
    SEARCH_ALL --> EMBED
```

| Endpoint | Purpose | Key Features |
|----------|---------|-------------|
| `/memory/retrieve/conversation` | Context-based retrieval | Extracts topics and temporal info from conversation |
| `/memory/retrieve/topic` | Topic-based retrieval | Direct topic and date range specification |
| `/memory/search` | Advanced search | Supports all search methods, per-user scope |
| `/memory/search-all-users` | Cross-user search | Searches across all users in organization/client scope |

**Sources:** [mirix/server/rest_api.py:1469-1904]()

#### Memory Queue Trace Endpoints

Trace endpoints enable monitoring of async memory processing:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/memory/queue-traces` | GET | List queue traces with pagination |
| `/memory/queue-traces/{trace_id}` | GET | Get specific trace with details |
| `/memory/queue-traces/{trace_id}/agent-traces` | GET | Get agent sub-traces for a queue trace |

**Sources:** [mirix/server/rest_api.py:1906-2099]()

### Helper Functions

The REST API includes several helper functions for common operations:

#### Topic and Temporal Extraction

```python
extract_topics_and_temporal_info(
    messages: List[Dict[str, Any]],
    llm_config: LLMConfig,
    client_id: Optional[str] = None,
    org_id: Optional[str] = None,
) -> tuple[Optional[str], Optional[str]]
```

Uses LLM to extract both topics and temporal expressions (e.g., "yesterday", "last week") from conversation messages for enhanced memory retrieval.

**Sources:** [mirix/server/rest_api.py:260-410]()

#### Embedding Configuration Validation

```python
validate_embedding_config(embedding_config: EmbeddingConfig) -> None
```

Validates embedding configuration by performing a test embedding request with a sample sentence.

**Sources:** [mirix/server/rest_api.py:245-257]()

## Service Management

### Provider and Model Management

The backend implements a flexible provider system supporting multiple AI model endpoints with automatic API key management and model capability detection:

```mermaid
graph LR
    subgraph "Provider Management Flow"
        ENV["Environment Variables<br/>API Keys"]
        DB_KEYS["Database Overrides<br/>ProviderManager.get_*_override_key()"]
        FACTORY["Provider Factory<br/>_enabled_providers"]
        
        subgraph "Provider Types"
            OPENAI_P["OpenAI<br/>api_key, base_url"]
            ANTHROPIC_P["Anthropic<br/>api_key"]
            GOOGLE_P["Google AI<br/>api_key"]
            AZURE_P["Azure<br/>api_key, base_url, version"]
            OLLAMA_P["Ollama<br/>base_url"]
        end
        
        MODELS["Model Listing<br/>list_llm_models()"]
        EMBEDDINGS["Embedding Models<br/>list_embedding_models()"]
    end
    
    ENV --> DB_KEYS
    DB_KEYS --> FACTORY
    FACTORY --> OPENAI_P
    FACTORY --> ANTHROPIC_P
    FACTORY --> GOOGLE_P
    FACTORY --> AZURE_P
    FACTORY --> OLLAMA_P
    OPENAI_P --> MODELS
    ANTHROPIC_P --> MODELS
    GOOGLE_P --> MODELS
    AZURE_P --> MODELS
    OLLAMA_P --> MODELS
    MODELS --> EMBEDDINGS
```

**Sources:** [mirix/server/server.py:435-516](), [mirix/server/fastapi_server.py:381-412]()

### Tool Execution and Sandbox Management

The server provides secure tool execution through sandboxed environments with proper isolation and resource management:

**Sources:** [mirix/server/server.py:1100-1148]()

### Concurrent Access and Locking

The system implements sophisticated locking mechanisms to handle concurrent agent operations safely:

```mermaid
graph TB
    subgraph "Concurrency Management"
        LOCK["PerAgentLockManager<br/>per_agent_lock_manager"]
        AGENT_LOCK["Agent Lock<br/>get_lock(agent_id)"]
        
        subgraph "Database Concurrency"
            RETRY["Retry Decorator<br/>@retry_db_operation"]
            BACKOFF["Exponential Backoff<br/>base_delay * backoff_factor"]
            TIMEOUT["Database Timeout<br/>@handle_db_timeout"]
        end
        
        subgraph "Transaction Management"
            TRANS["Transaction Retry<br/>@transaction_retry"]
            ROLLBACK["Automatic Rollback<br/>session.rollback()"]
            COMMIT["Safe Commit<br/>session.commit()"]
        end
    end
    
    LOCK --> AGENT_LOCK
    AGENT_LOCK --> RETRY
    RETRY --> BACKOFF
    RETRY --> TIMEOUT
    TIMEOUT --> TRANS
    TRANS --> ROLLBACK
    TRANS --> COMMIT
```

**Sources:** [mirix/orm/sqlalchemy_base.py:39-153](), [mirix/server/server.py:414-415]()

### Health Monitoring and Status Management

The backend includes comprehensive health monitoring and status reporting capabilities:

**Sources:** [mirix/server/fastapi_server.py:515-522]()

---

