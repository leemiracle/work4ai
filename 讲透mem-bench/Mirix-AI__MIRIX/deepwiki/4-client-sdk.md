<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 4 Client SDK · fetched 2026-11-18 -->

# Client SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mirix/__init__.py](mirix/__init__.py)
- [mirix/client/remote_client.py](mirix/client/remote_client.py)
- [mirix/server/rest_api.py](mirix/server/rest_api.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [samples/run_client.py](samples/run_client.py)

</details>



The Client SDK provides Python client libraries for integrating MIRIX's memory-augmented AI agent system into applications. The SDK enables applications to communicate with MIRIX servers (either remote cloud deployments or local instances), manage agents, and perform memory operations.

This page provides an overview of the Client SDK architecture and capabilities. For detailed implementation information, see:
- [MirixClient (REST Client)](#4.1) - Remote server communication via REST API
- [MirixTerminalClient](#4.2) - Local server communication for development
- [SDK Configuration](#4.3) - Provider setup and initialization options
- [Integration Examples](#4.4) - Framework integration patterns

For server-side architecture and API endpoints, see [REST API Server](#5).

## SDK Architecture

The Client SDK provides two primary client implementations that serve different deployment scenarios:

```mermaid
graph TB
    subgraph "Client Application"
        App["Application Code"]
        SDK["mirix Package"]
        
        App --> SDK
    end
    
    subgraph "Client Implementations"
        MirixClient["MirixClient<br/>(Remote/REST)"]
        TermClient["MirixTerminalClient<br/>(Local/Direct)"]
    end
    
    subgraph "Communication Layer"
        HTTP["HTTP/REST<br/>requests.Session"]
        Direct["Direct Python<br/>Function Calls"]
    end
    
    subgraph "Server Layer"
        FastAPI["FastAPI REST API<br/>rest_api.py"]
        SyncServer["SyncServer<br/>server.py"]
    end
    
    subgraph "Backend Services"
        AgentMgr["AgentManager"]
        MemMgr["Memory Managers"]
        QueueMgr["QueueManager"]
    end
    
    SDK --> MirixClient
    SDK --> TermClient
    
    MirixClient --> HTTP
    TermClient --> Direct
    
    HTTP --> FastAPI
    Direct --> SyncServer
    
    FastAPI --> SyncServer
    
    SyncServer --> AgentMgr
    SyncServer --> MemMgr
    SyncServer --> QueueMgr
```

**Sources:** [mirix/__init__.py:1-36](), [mirix/client/remote_client.py:217-308]()

### MirixClient (Remote Deployment)

`MirixClient` communicates with a remote MIRIX server via HTTP/REST API. This is the **recommended client for production deployments** where the MIRIX server runs in the cloud or on a separate infrastructure.

Key characteristics:
- **HTTP-based**: Uses `requests.Session` with retry logic and connection pooling
- **Stateless**: Each request includes authentication headers (API key)
- **Multi-tenant**: API key identifies the client application and organization
- **Asynchronous operations**: Memory operations return immediately with trace IDs for status tracking

**Sources:** [mirix/client/remote_client.py:217-308](), [mirix/server/rest_api.py:1-204]()

### MirixTerminalClient (Local Development)

`MirixTerminalClient` directly instantiates and communicates with a local `SyncServer` instance. This is designed for **local development, testing, and single-machine deployments**.

Key characteristics:
- **Direct Python calls**: No HTTP overhead
- **Local server**: Runs `SyncServer` in the same process
- **Development-focused**: Faster iteration for testing and debugging
- **Synchronous operations**: Direct access to server methods

**Sources:** [mirix/__init__.py:6](), [samples/run_client.py:29-30]()

## Client Initialization and Authentication

The SDK uses different authentication mechanisms depending on the client type:

```mermaid
graph TB
    subgraph "MirixClient Initialization"
        RC_Init["MirixClient(api_key=...)"]
        RC_APIKey["X-API-Key Header"]
        RC_Resolve["Server resolves to:<br/>- client_id<br/>- organization_id"]
        
        RC_Init --> RC_APIKey
        RC_APIKey --> RC_Resolve
    end
    
    subgraph "MirixTerminalClient Initialization"
        TC_Init["MirixTerminalClient(client_id=...)"]
        TC_Server["SyncServer instance<br/>(local)"]
        TC_Direct["Direct client_id reference"]
        
        TC_Init --> TC_Server
        TC_Server --> TC_Direct
    end
    
    subgraph "Server-Side Resolution"
        Middleware["inject_client_org_headers<br/>middleware"]
        ClientMgr["ClientManager.<br/>get_client_by_api_key()"]
        Headers["X-Client-Id<br/>X-Org-Id<br/>headers injected"]
        
        RC_Resolve --> Middleware
        Middleware --> ClientMgr
        ClientMgr --> Headers
    end
    
    subgraph "Multi-Tenant Isolation"
        Filters["Filter Tags<br/>scope: client_scope"]
        OrgFilter["organization_id filter"]
        UserFilter["user_id filter"]
        
        Headers --> Filters
        Headers --> OrgFilter
        Filters --> UserFilter
    end
```

**Sources:** [mirix/client/remote_client.py:240-308](), [mirix/server/rest_api.py:148-204](), [mirix/server/rest_api.py:211-243]()

### API Key Structure

For `MirixClient`, the API key serves as the primary authentication credential:
- Generated by the server and associated with a specific `Client` entity
- Stored as bcrypt hash in the database for security
- Identifies both the client application and its parent organization
- Format: `sk-...` prefix (implementation-specific)

The middleware at [mirix/server/rest_api.py:148-204]() resolves the API key to `client_id` and `org_id` on every request.

**Sources:** [mirix/server/rest_api.py:211-243]()

## Core SDK Operations

Both client implementations provide the same interface for core operations:

```mermaid
graph LR
    subgraph "Agent Operations"
        A1["create_agent()"]
        A2["list_agents()"]
        A3["get_agent()"]
        A4["delete_agent()"]
        A5["update_system_prompt()"]
    end
    
    subgraph "Memory Operations"
        M1["add()"]
        M2["retrieve_with_conversation()"]
        M3["retrieve_with_topic()"]
        M4["search()"]
        M5["search_all_users()"]
    end
    
    subgraph "Meta Agent Management"
        MA1["initialize_meta_agent()"]
        MA2["setup_provider()"]
    end
    
    subgraph "User Management"
        U1["create_or_get_user()"]
    end
    
    subgraph "REST API Endpoints"
        E1["/agents"]
        E2["/agents/{agent_id}"]
        E3["/agents/by-name/{name}/system"]
        E4["/memory/add"]
        E5["/memory/retrieve-with-conversation"]
        E6["/memory/search"]
        E7["/users/create_or_get"]
    end
    
    A1 --> E1
    A2 --> E1
    A3 --> E2
    A4 --> E2
    A5 --> E3
    
    M1 --> E4
    M2 --> E5
    M3 --> E5
    M4 --> E6
    M5 --> E6
    
    U1 --> E7
```

**Sources:** [mirix/client/remote_client.py:465-1149](), [mirix/server/rest_api.py:467-1160]()

## Package Structure and Exports

The `mirix` package provides a clean public API through [mirix/__init__.py:1-36]():

| Export | Type | Purpose |
|--------|------|---------|
| `MirixClient` | Class | Remote server communication via REST API |
| `MirixTerminalClient` | Class | Local server communication |
| `Mirix` | Class | Server-only SDK (requires full installation) |
| `AgentState` | Schema | Agent state representation |
| `Block`, `Human`, `Persona` | Schemas | Core memory block types |
| `LLMConfig` | Schema | LLM provider configuration |
| `EmbeddingConfig` | Schema | Embedding model configuration |
| `Memory`, `ChatMemory` | Schemas | Memory container types |
| `Message`, `MirixMessage` | Schemas | Message representations |
| `Tool` | Schema | Tool definition |
| `User`, `Organization` | Schemas | Multi-tenancy entities |

**Sources:** [mirix/__init__.py:1-36]()

### Schema Availability

All schema classes are available in both client-only and full installations, enabling type-safe development:

```python
from mirix import (
    MirixClient,           # Client implementation
    AgentState,            # Agent schema
    LLMConfig,             # Configuration schemas
    EmbeddingConfig,
    Message,               # Data schemas
)
```

**Sources:** [mirix/__init__.py:16-35]()

## Installation

The SDK can be installed from PyPI:

```bash
# Install full package (includes server)
pip install mirix

# For client-only usage (future optimization)
# All dependencies in pyproject.toml are currently required
pip install mirix
```

The package structure defined in [pyproject.toml:1-129]() includes all necessary dependencies:

| Dependency Category | Key Packages |
|---------------------|--------------|
| **HTTP Client** | `requests` with retry support |
| **Schema Validation** | `pydantic`, `pydantic-settings` |
| **LLM Providers** | `openai`, `anthropic`, `google-genai` |
| **Async Support** | `fastapi`, `uvicorn`, `anyio` |
| **Data Processing** | `numpy`, `pandas` |

**Sources:** [pyproject.toml:33-89](), [requirements.txt:1-57]()

## Typical Client Workflow

The following diagram shows a typical workflow for using the Client SDK:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "MirixClient"
    participant Server as "MIRIX Server"
    participant Meta as "Meta Agent"
    participant DB as "PostgreSQL"
    
    Note over App,Client: 1. Initialization
    App->>Client: MirixClient(api_key=...)
    Client->>Server: Validate API key
    Server-->>Client: Client authenticated
    
    Note over App,Meta: 2. Setup Meta Agent
    App->>Client: initialize_meta_agent(config)
    Client->>Server: POST /admin/initialize-meta-agent
    Server->>Meta: Create meta agent + sub-agents
    Meta->>DB: Persist agent states
    DB-->>Meta: Agents created
    Meta-->>Server: Meta agent ready
    Server-->>Client: agent_id
    Client-->>App: Meta agent initialized
    
    Note over App,DB: 3. Create User
    App->>Client: create_or_get_user(user_id)
    Client->>Server: POST /users/create_or_get
    Server->>DB: INSERT/SELECT user
    DB-->>Server: user record
    Server-->>Client: user_id
    Client-->>App: User ready
    
    Note over App,DB: 4. Add Memory
    App->>Client: add(user_id, messages)
    Client->>Server: POST /memory/add
    Server->>Server: Enqueue to QueueManager
    Server-->>Client: 202 Accepted + trace_id
    Client-->>App: Success response
    
    Note over Server,DB: Async Processing
    Server->>Meta: Process messages
    Meta->>DB: Extract & store memories
    
    Note over App,DB: 5. Retrieve Memory
    App->>Client: retrieve_with_conversation(...)
    Client->>Server: POST /memory/retrieve-with-conversation
    Server->>DB: Query memories
    DB-->>Server: Memory results
    Server-->>Client: Structured memories
    Client-->>App: Memory data
```

**Sources:** [samples/run_client.py:371-437](), [mirix/client/remote_client.py:1171-1410]()

## Request/Response Flow

The Client SDK handles request serialization and response deserialization automatically:

```mermaid
graph TB
    subgraph "Client Side"
        Method["client.add(user_id, messages)"]
        Serialize["Serialize to JSON<br/>Pydantic model_dump()"]
        Request["HTTP POST<br/>with X-API-Key header"]
    end
    
    subgraph "Network"
        Transport["requests.Session<br/>Connection pool<br/>Retry logic"]
    end
    
    subgraph "Server Side"
        Endpoint["/memory/add endpoint"]
        Auth["inject_client_org_headers<br/>middleware"]
        Validate["Pydantic validation<br/>BaseModel parsing"]
        Process["Queue processing<br/>Memory extraction"]
    end
    
    subgraph "Response"
        ServerResp["JSON response<br/>{success, trace_id}"]
        Deserialize["Parse to Python dict"]
        Return["Return to caller"]
    end
    
    Method --> Serialize
    Serialize --> Request
    Request --> Transport
    Transport --> Endpoint
    Endpoint --> Auth
    Auth --> Validate
    Validate --> Process
    Process --> ServerResp
    ServerResp --> Transport
    Transport --> Deserialize
    Deserialize --> Return
```

**Sources:** [mirix/client/remote_client.py:406-459](), [mirix/server/rest_api.py:148-204]()

## Error Handling and Retries

The SDK implements robust error handling:

### Retry Strategy

The `MirixClient` uses [urllib3.util.retry.Retry](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html#urllib3.util.Retry) with:
- **Total retries**: 3 (configurable via `max_retries` parameter)
- **Backoff factor**: 1 second (exponential backoff)
- **Retry on status codes**: 429, 500, 502, 503, 504
- **Allowed methods**: All HTTP methods including POST

```python
retry_strategy = Retry(
    total=max_retries,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["HEAD", "GET", "PUT", "DELETE", "OPTIONS", "TRACE", "POST"],
)
```

**Sources:** [mirix/client/remote_client.py:289-306]()

### Exception Handling

HTTP errors are caught and re-raised with detailed error messages:
- Extracts `detail` field from JSON response when available
- Falls back to HTTP error message if JSON parsing fails
- Raises `requests.HTTPError` with descriptive message

**Sources:** [mirix/client/remote_client.py:446-454]()

## Provider Configuration System

The SDK includes built-in configurations for multiple LLM providers:

| Provider | Default Model | Embedding Model | Endpoint Type |
|----------|--------------|-----------------|---------------|
| **OpenAI** | `gpt-4o-mini` | `text-embedding-3-small` | `openai` |
| **Anthropic** | `claude-sonnet-4-20250514` | N/A (no embeddings) | `anthropic` |
| **Google AI** | `gemini-2.0-flash` | `text-embedding-004` | `google_ai` |

The `_get_provider_config()` helper function generates complete configuration dictionaries:

```python
config = _get_provider_config(
    provider="openai",  # or "anthropic", "google_ai"
    api_key="sk-...",   # Optional, can use env vars
    model="gpt-4o"      # Optional, overrides default
)
```

**Sources:** [mirix/client/remote_client.py:40-174]()

### Default Meta Agent Configuration

All provider configs include the same meta agent structure:

```python
DEFAULT_META_AGENT_CONFIG = {
    "system_prompts_folder": "mirix/prompts/system/base",
    "agents": [
        "core_memory_agent",
        "resource_memory_agent",
        "semantic_memory_agent",
        "episodic_memory_agent",
        "procedural_memory_agent",
        "knowledge_memory_agent",
        "reflexion_agent",
        "background_agent",
    ],
    "memory": {
        "core": [
            {"label": "human", "value": ""},
            {"label": "persona", "value": "I am a helpful assistant."},
        ],
        "decay": {
            "fade_after_days": 30,
            "expire_after_days": 90,
        },
    },
}
```

**Sources:** [mirix/client/remote_client.py:103-125]()

## Debug Logging

Both client implementations support debug mode via the `debug` parameter:

```python
client = MirixClient(
    api_key="sk-...",
    debug=True  # Enable debug logging
)
```

When enabled, the client logs:
- HTTP method and URL for each request
- Request body (JSON payload)
- User existence checks
- Other diagnostic information

**Sources:** [mirix/client/remote_client.py:244-245](), [mirix/client/remote_client.py:432-435]()

## Connection Configuration

The `MirixClient` constructor accepts several configuration options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `base_url` | `str` | `MIRIX_API_URL` env or `http://localhost:8531` | Server URL |
| `api_key` | `str` | `MIRIX_API_KEY` env | Authentication key |
| `debug` | `bool` | `False` | Enable debug logging |
| `timeout` | `int` | `60` | Request timeout in seconds |
| `max_retries` | `int` | `3` | Number of retry attempts |
| `headers` | `Dict` | `None` | Additional HTTP headers |

**Sources:** [mirix/client/remote_client.py:240-263]()

## Next Steps

For detailed information on specific client implementations and usage patterns:
- [MirixClient (REST Client)](#4.1) - Remote API communication details
- [MirixTerminalClient](#4.2) - Local development client details
- [SDK Configuration](#4.3) - Configuration options and provider setup
- [Integration Examples](#4.4) - Framework integration patterns

For information about the server-side API that clients communicate with:
- [REST API Server](#5) - FastAPI server architecture
- [API Endpoints Reference](#5.2) - Complete endpoint documentation
- [Authentication and Multi-Tenancy](#5.3) - Security and data isolation

---

