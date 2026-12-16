<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/env.example](docker/env.example)
- [mirix/__init__.py](mirix/__init__.py)
- [mirix/client/__init__.py](mirix/client/__init__.py)
- [mirix/client/remote_client_terminal.py](mirix/client/remote_client_terminal.py)
- [mirix/server/rest_api_terminal.py](mirix/server/rest_api_terminal.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [samples/add_test_memory.py](samples/add_test_memory.py)
- [samples/langgraph_integration.py](samples/langgraph_integration.py)
- [samples/langgraph_integration_azure.py](samples/langgraph_integration_azure.py)
- [scripts/start_server.py](scripts/start_server.py)
- [tests/test_memory_integration.py](tests/test_memory_integration.py)
- [tests/test_memory_server.py](tests/test_memory_server.py)

</details>



This page provides a quick start guide for installing and using MIRIX, covering installation, basic configuration, and your first memory operations. For detailed architecture information, see [System Architecture](#3). For advanced client SDK usage, see [Client SDK](#4). For production deployment, see [Deployment](#12.4).

## Prerequisites

Before installing MIRIX, ensure you have:

- **Python 3.10 or higher** (MIRIX requires Python >=3.10,<4.0)
- **At least one LLM provider API key**:
  - OpenAI (`OPENAI_API_KEY`) - Recommended for default setup
  - Google Gemini (`GEMINI_API_KEY`) - Alternative option
  - Anthropic Claude (`ANTHROPIC_API_KEY`) - Alternative option
  - Azure OpenAI - Enterprise deployments

**Sources:** [pyproject.toml:33](), [README.md:1-28](), [docker/env.example:1-51]()

---

## Installation Options

MIRIX supports three deployment modes, each suited for different use cases:

```mermaid
graph TB
    subgraph "Deployment Options"
        Cloud["Option A: Cloud API<br/>(Hosted at app.mirix.io)"]
        LocalDash["Option B: Local Server + Dashboard<br/>(PostgreSQL + Redis + React UI)"]
        LocalMinimal["Option C: Local Server Only<br/>(PostgreSQL only, no dashboard)"]
    end
    
    subgraph "Client Package"
        PyPI["pip install mirix==0.1.6<br/>(MirixClient)"]
        Local["Run from project root<br/>(MirixClient or MirixTerminalClient)"]
    end
    
    subgraph "Use Cases"
        UC1["Production apps<br/>Managed infrastructure<br/>API key auth"]
        UC2["Development with UI<br/>Local testing<br/>Memory trace visualization"]
        UC3["CI/CD pipelines<br/>Minimal dependencies<br/>Client-ID auth"]
    end
    
    Cloud --> PyPI
    Cloud --> UC1
    
    LocalDash --> Local
    LocalDash --> UC2
    
    LocalMinimal --> Local
    LocalMinimal --> UC3
    
    style Cloud fill:#f9f9f9
    style LocalDash fill:#f9f9f9
    style LocalMinimal fill:#f9f9f9
```

**Sources:** [README.md:29-94](), [mirix/__init__.py:1-36](), [scripts/start_server.py:1-150]()

---

## Option A: Cloud Deployment (Hosted API)

The simplest way to get started is using the hosted MIRIX API at `app.mirix.io`.

### Step 1: Install Client Package

```bash
pip install mirix==0.1.6
```

### Step 2: Get API Key

1. Visit [https://app.mirix.io](https://app.mirix.io)
2. Create an account
3. Navigate to Settings → API Keys
4. Generate a new API key
5. Set environment variable:

```bash
export MIRIX_API_KEY="your-api-key-here"
```

### Step 3: Initialize Client

```python
from mirix import MirixClient

# Client automatically reads MIRIX_API_KEY from environment
client = MirixClient()

# Initialize meta agent with OpenAI provider
client.initialize_meta_agent(provider="openai")

# Add your first memory
client.add(
    user_id="demo-user",
    messages=[
        {
            "role": "user",
            "content": [{"type": "text", "text": "The moon now has a president."}]
        },
        {
            "role": "assistant",
            "content": [{"type": "text", "text": "Noted."}]
        }
    ]
)

# Retrieve memories
memories = client.retrieve_with_conversation(
    user_id="demo-user",
    messages=[
        {
            "role": "user",
            "content": [{"type": "text", "text": "What did we discuss about the moon?"}]
        }
    ],
    limit=5
)
print(memories)
```

**Sources:** [README.md:30-55](), [mirix/client/remote_client.py:1-1500]()

---

## Option B: Local Server + Dashboard

For development with visual memory trace monitoring, run both the backend server and React dashboard locally.

### Step 1: Install Dependencies

```bash
git clone https://github.com/Mirix-AI/MIRIX
cd MIRIX
pip install -r requirements.txt
```

### Step 2: Start Backend Server

```bash
# Terminal 1
python scripts/start_server.py
```

The server starts on `http://localhost:8531` by default.

### Step 3: Start Dashboard

```bash
# Terminal 2
cd dashboard
npm install
npm run dev
```

The dashboard runs on `http://localhost:5173`.

### Step 4: Create API Key

1. Open `http://localhost:5173` in your browser
2. Create an admin account
3. Navigate to Settings → API Keys
4. Generate API key
5. Set environment variable:

```bash
export MIRIX_API_KEY="your-generated-key"
```

### Step 5: Run Client Code

```python
from mirix import MirixClient

client = MirixClient(
    api_key="your-api-key",  # or use MIRIX_API_KEY env var
    base_url="http://localhost:8531"
)

client.initialize_meta_agent(
    config_path="mirix/configs/examples/mirix_openai.yaml"
)

# Now use client.add(), client.retrieve_with_conversation(), etc.
```

**Important:** When running locally, do NOT install the PyPI package. Always run from the project root so the local `mirix` module is imported:

```bash
# If you installed the package, uninstall it first:
pip uninstall mirix
```

**Sources:** [README.md:57-93](), [scripts/start_server.py:1-150](), [mirix/client/remote_client.py:40-250]()

---

## Option C: Local Server Only (No Dashboard)

For CI/CD pipelines or minimal setups, run just the backend server with terminal client authentication.

### Step 1: Install and Start Server

```bash
pip install -r requirements.txt
python scripts/start_server.py --allow-terminal-user-creation
```

The `--allow-terminal-user-creation` flag enables `MirixTerminalClient` to bootstrap clients without API keys.

### Step 2: Use Terminal Client

```python
from mirix import MirixTerminalClient

# Bootstrap client by name (auto-creates client + admin user)
client = MirixTerminalClient(
    client_name="my-ci-pipeline",
    base_url="http://localhost:8531"
)

# Or use explicit client_id
client = MirixTerminalClient(
    client_id="demo-client-id",
    base_url="http://localhost:8531"
)

# Initialize meta agent
client.initialize_meta_agent(
    config_path="mirix/configs/examples/mirix_gemini.yaml"
)

# Use client normally
client.add(user_id="demo-user", messages=[...])
```

**Sources:** [README.md:77-93](), [scripts/start_server.py:73-85](), [mirix/client/remote_client_terminal.py:1-217]()

---

## Client Initialization Flow

The following diagram shows how client initialization works, mapping natural language concepts to actual code entities:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Client as "MirixClient<br/>(mirix.client.remote_client)"
    participant API as "FastAPI Server<br/>(mirix.server.rest_api)"
    participant Auth as "inject_client_org_headers<br/>(middleware)"
    participant AgentMgr as "AgentManager<br/>(mirix.services.agent_manager)"
    participant DB as "PostgreSQL"
    
    App->>Client: MirixClient(api_key, base_url)
    Client->>Client: __init__()<br/>Create session with retry logic
    Client->>Client: Set header: Authorization: Bearer {api_key}
    
    App->>Client: initialize_meta_agent(config)
    Client->>Client: Load config from YAML or dict
    Client->>Client: Check if meta agent exists via<br/>list_agents(parent_id=None)
    
    Client->>API: GET /agents?limit=1000
    API->>Auth: Validate api_key → client_id, org_id
    Auth-->>API: X-Client-Id, X-Org-Id headers
    API->>AgentMgr: list_agents(actor=client)
    AgentMgr->>DB: SELECT * FROM agents<br/>WHERE organization_id=? AND is_deleted=false
    DB-->>AgentMgr: List of agents
    AgentMgr-->>API: AgentState[]
    API-->>Client: JSON: [{id, name, agent_type, ...}]
    
    alt Meta agent exists
        Client->>Client: Use existing meta_agent.id
        Client->>Client: Store in self._meta_agent
    else Meta agent not found
        Client->>API: POST /agents/meta<br/>{llm_config, embedding_config, agents[...]}
        API->>AgentMgr: create_meta_agent(CreateMetaAgent)
        AgentMgr->>DB: INSERT agents (meta + 6 sub-agents)
        DB-->>AgentMgr: agent_ids
        AgentMgr-->>API: AgentState (meta_agent)
        API-->>Client: JSON: {id, agent_type: "meta_memory_agent", ...}
        Client->>Client: Store in self._meta_agent
    end
    
    Client-->>App: Initialized (ready for add/retrieve)
```

**Key Code Entities:**

| Entity | File Path | Description |
|--------|-----------|-------------|
| `MirixClient.__init__()` | [mirix/client/remote_client.py:80-165]() | Client initialization with session setup |
| `MirixClient.initialize_meta_agent()` | [mirix/client/remote_client.py:400-520]() | Meta agent creation or loading |
| `inject_client_org_headers` | [mirix/server/rest_api.py:150-191]() | Authentication middleware |
| `AgentManager.list_agents()` | [mirix/services/agent_manager.py:200-350]() | Query agents from database |
| `AgentManager.create_meta_agent()` | [mirix/services/agent_manager.py:450-650]() | Create meta agent + sub-agents |
| `CreateMetaAgent` | [mirix/schemas/agent.py:200-250]() | Pydantic model for meta agent creation |

**Sources:** [mirix/client/remote_client.py:80-520](), [mirix/server/rest_api.py:150-650](), [mirix/services/agent_manager.py:200-650]()

---

## Configuration Files

MIRIX uses YAML configuration files to define LLM providers, embedding models, and memory settings. Example configurations are provided in `mirix/configs/examples/`.

### Configuration Structure

```yaml
# mirix/configs/examples/mirix_openai.yaml
llm_config:
  model: "gpt-4o-mini"
  model_endpoint_type: "openai"
  model_endpoint: "https://api.openai.com/v1"
  context_window: 128000
  # api_key is read from OPENAI_API_KEY env var

embedding_config:
  embedding_model: "text-embedding-3-small"
  embedding_endpoint_type: "openai"
  embedding_endpoint: "https://api.openai.com/v1"
  embedding_dim: 1536

build_embeddings_for_memory: true

meta_agent_config:
  agents:
    - "core_memory_agent"
    - "episodic_memory_agent"
    - "semantic_memory_agent"
    - "procedural_memory_agent"
    - "resource_memory_agent"
    - "knowledge_memory_agent"
    - "reflexion_agent"
    - "background_agent"
  
  memory:
    core:
      - label: "human"
        value: ""
      - label: "persona"
        value: "I am a helpful assistant."
    
    decay:
      fade_after_days: 30
      expire_after_days: 90
```

### Provider-Specific Configs

| Provider | Config File | Model | Embedding Support |
|----------|-------------|-------|-------------------|
| OpenAI | [mirix/configs/examples/mirix_openai.yaml]() | gpt-4o-mini | text-embedding-3-small |
| Google Gemini | [mirix/configs/examples/mirix_gemini.yaml]() | gemini-2.0-flash | text-embedding-004 |
| Anthropic Claude | [mirix/configs/examples/mirix_anthropic.yaml]() | claude-sonnet-4 | None (BM25 search only) |
| Azure OpenAI | [mirix/configs/examples/mirix_azure_example.yaml]() | Custom deployment | Custom deployment |

### Using Configs

```python
# Option 1: Load from file
client.initialize_meta_agent(
    config_path="mirix/configs/examples/mirix_gemini.yaml"
)

# Option 2: Use provider shorthand (OpenAI, Anthropic, Google AI)
client.initialize_meta_agent(provider="openai")

# Option 3: Pass config dict directly
client.initialize_meta_agent(
    config={
        "llm_config": {"model": "gpt-4o-mini", ...},
        "embedding_config": {"embedding_model": "text-embedding-3-small", ...},
        "meta_agent_config": {"agents": [...], "memory": {...}}
    }
)
```

**Sources:** [mirix/configs/examples/mirix_openai.yaml](), [mirix/configs/examples/mirix_gemini.yaml](), [mirix/client/remote_client.py:400-520]()

---

## Your First Memory Operations

This section demonstrates the three core operations: adding memories, retrieving with conversation context, and searching.

### Adding Memories with `client.add()`

The `add()` method processes conversation messages and extracts structured memories (episodic events, semantic concepts, procedures, etc.):

```python
from mirix import MirixClient

client = MirixClient()
client.initialize_meta_agent(provider="openai")

# Add a conversation that will be processed into multiple memory types
result = client.add(
    user_id="alice",
    messages=[
        {
            "role": "user",
            "content": [{
                "type": "text",
                "text": "Yesterday I met with Sarah from the design team at 2 PM. "
                        "We discussed the Q4 roadmap and decided to prioritize "
                        "the mobile app redesign. The new color scheme will be blue."
            }]
        },
        {
            "role": "assistant",
            "content": [{
                "type": "text",
                "text": "I've recorded your meeting with Sarah about the Q4 roadmap "
                        "and mobile app redesign with the blue color scheme."
            }]
        }
    ]
)

print(f"Success: {result['success']}")
print(f"Trace ID: {result['trace_id']}")
```

**Memory Extraction:** The meta agent automatically extracts:
- **Episodic Memory:** Meeting event on [yesterday] at 2 PM with Sarah
- **Semantic Memory:** "Q4 roadmap", "mobile app redesign", "blue color scheme"
- **Core Memory:** Updates to human profile (if first interaction with Alice)

**Sources:** [mirix/client/remote_client.py:700-850](), [samples/add_test_memory.py:26-100]()

---

### Memory Addition Flow (Code-Level)

```mermaid
sequenceDiagram
    participant App as "Your App"
    participant Client as "MirixClient.add()"
    participant API as "POST /memory/add"
    participant Trace as "MemoryQueueTraceManager"
    participant Queue as "QueueManager.put_messages()"
    participant Worker as "QueueWorker.consume()"
    participant Meta as "MetaAgent.step()"
    participant SubAgents as "Memory Sub-Agents<br/>(Episodic, Semantic, etc.)"
    participant Managers as "Memory Managers<br/>(insert_event, insert_semantic_item)"
    participant DB as "PostgreSQL + Redis"
    
    App->>Client: add(user_id, messages)
    Client->>API: POST /memory/add<br/>{messages, user_id, filter_tags}
    
    API->>Trace: create_trace(status='queued')
    Trace->>DB: INSERT memory_queue_trace
    Trace-->>API: trace_id
    
    API->>Queue: put_messages(actor, messages)
    Queue->>Queue: Enqueue to MemoryQueue
    Queue-->>API: Success
    
    API-->>Client: 202 Accepted {trace_id, success: true}
    Client-->>App: result dict
    
    Note over Worker,Meta: Asynchronous Processing
    
    Worker->>Queue: Consume message
    Worker->>Trace: mark_started(trace_id)
    Trace->>DB: UPDATE status='processing'
    
    Worker->>Meta: step(messages, filter_tags)
    Meta->>Meta: LLM analyzes conversation<br/>Determines relevant memory types
    
    Meta->>SubAgents: trigger_memory_update(memory_types)
    
    par Parallel Memory Extraction
        SubAgents->>SubAgents: Extract episodic events
        SubAgents->>SubAgents: Extract semantic concepts
        SubAgents->>SubAgents: Extract procedures
    end
    
    SubAgents->>Managers: insert_event(), insert_semantic_item(), etc.
    Managers->>DB: INSERT INTO episodic_memory, semantic_memory, etc.
    Managers->>DB: SET Redis cache keys
    
    Managers-->>SubAgents: Success
    SubAgents-->>Meta: Memory updated
    
    Meta->>Trace: mark_completed(success=true)
    Trace->>DB: UPDATE status='completed'
```

**Key Code Entities:**

| Entity | File Path | Description |
|--------|-----------|-------------|
| `MirixClient.add()` | [mirix/client/remote_client.py:700-850]() | Client-side add method |
| `POST /memory/add` | [mirix/server/rest_api.py:900-1050]() | API endpoint for memory addition |
| `MemoryQueueTraceManager` | [mirix/services/memory_queue_trace_manager.py:1-200]() | Tracks async job status |
| `QueueManager.put_messages()` | [mirix/queue/manager.py:100-200]() | Enqueue messages for processing |
| `QueueWorker.consume()` | [mirix/queue/worker.py:50-150]() | Worker thread consuming queue |
| `MetaAgent.step()` | [mirix/agent/meta_agent.py:200-400]() | Meta agent orchestration |
| `EpisodicMemoryManager.insert_event()` | [mirix/services/episodic_memory_manager.py:150-300]() | Insert episodic memory |

**Sources:** [mirix/client/remote_client.py:700-850](), [mirix/server/rest_api.py:900-1050](), [mirix/queue/manager.py:100-200](), [mirix/services/episodic_memory_manager.py:150-300]()

---

### Retrieving Memories with `retrieve_with_conversation()`

Retrieve relevant memories based on conversation context:

```python
# Retrieve memories relevant to a question
memories = client.retrieve_with_conversation(
    user_id="alice",
    messages=[
        {
            "role": "user",
            "content": [{
                "type": "text",
                "text": "What did we discuss about the mobile app redesign?"
            }]
        }
    ],
    limit=10
)

# Access different memory types
core_memory = memories["memories"]["core"]["items"]
episodic_events = memories["memories"]["episodic"]["items"]
semantic_concepts = memories["memories"]["semantic"]["items"]

print(f"Found {len(episodic_events)} relevant events")
print(f"Found {len(semantic_concepts)} relevant concepts")
```

**How it works:**
1. LLM extracts topics from the query ("mobile app redesign")
2. Searches across all memory types using embeddings or BM25
3. Returns results organized by memory type
4. Core memory (persona, human profile) is always included

**Sources:** [mirix/client/remote_client.py:1100-1300](), [samples/run_client.py:100-200]()

---

### Searching Memories with `search()`

For more targeted queries, use `search()` to query specific memory types with custom search methods:

```python
# Search episodic memory for meeting events
results = client.search(
    user_id="alice",
    query="team meeting design",
    memory_type="episodic",
    search_method="embedding",  # or "bm25"
    search_field="details",     # search in event details
    limit=5
)

print(f"Found {results['count']} matching events")
for item in results["results"]:
    print(f"- {item['summary']} ({item['occurred_at']})")
```

**Search Parameters:**

| Parameter | Options | Description |
|-----------|---------|-------------|
| `memory_type` | `"all"`, `"episodic"`, `"semantic"`, `"procedural"`, `"resource"`, `"knowledge"` | Memory type to search |
| `search_method` | `"embedding"`, `"bm25"`, `"string_match"` | Search algorithm |
| `search_field` | Varies by type (e.g., `"summary"`, `"details"`, `"content"`) | Which field to search |

**Sources:** [mirix/client/remote_client.py:1400-1600](), [tests/test_memory_integration.py:227-291]()

---

## Example: Complete Workflow

Here's a complete example showing initialization, memory addition, and retrieval:

```python
from mirix import MirixClient

# 1. Initialize client
client = MirixClient()
client.initialize_meta_agent(provider="openai")

# 2. Add user profile (core memory)
client.add(
    user_id="alice",
    messages=[{
        "role": "user",
        "content": [{
            "type": "text",
            "text": "My name is Alice Johnson. I'm a software engineer at TechCorp."
        }]
    }]
)

# 3. Add event (episodic memory)
client.add(
    user_id="alice",
    messages=[{
        "role": "user",
        "content": [{
            "type": "text",
            "text": "Yesterday I completed the database migration. It took 3 hours."
        }]
    }]
)

# 4. Add procedure (procedural memory)
client.add(
    user_id="alice",
    messages=[{
        "role": "user",
        "content": [{
            "type": "text",
            "text": "My deployment workflow: 1) Run tests 2) Create PR 3) Get review 4) Merge to main"
        }]
    }]
)

# 5. Retrieve relevant memories
memories = client.retrieve_with_conversation(
    user_id="alice",
    messages=[{
        "role": "user",
        "content": [{
            "type": "text",
            "text": "What's my deployment process?"
        }]
    }],
    limit=5
)

# 6. Access specific memory types
for item in memories["memories"]["procedural"]["items"]:
    print(f"Procedure: {item['summary']}")
    print(f"Steps: {', '.join(item['steps'])}")
```

**Sources:** [samples/add_test_memory.py:1-400](), [samples/run_client.py:1-300]()

---

## Environment Variables

MIRIX uses environment variables for configuration. Create a `.env` file in your project root:

```bash
# LLM Provider API Keys (at least one required)
OPENAI_API_KEY=sk-your-openai-key
GEMINI_API_KEY=your-gemini-key
ANTHROPIC_API_KEY=your-anthropic-key

# Mirix API (for cloud deployment)
MIRIX_API_KEY=your-mirix-api-key
MIRIX_API_URL=https://api.mirix.io  # or http://localhost:8531 for local

# Client ID (for terminal mode)
MIRIX_CLIENT_ID=demo-client-id

# Redis Cache (optional, for local server)
MIRIX_REDIS_ENABLED=true
MIRIX_REDIS_HOST=localhost
MIRIX_REDIS_PORT=6379

# Application Settings
MIRIX_LOG_LEVEL=INFO
```

**Sources:** [docker/env.example:1-51](), [mirix/settings.py:1-200]()

---

## LangGraph Integration Example

MIRIX integrates seamlessly with LangGraph for building stateful AI agents with memory:

```python
from typing import Annotated, List, TypedDict
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from mirix import MirixClient

# Initialize LLM and Mirix
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
client = MirixClient()
client.initialize_meta_agent(provider="google_ai")

class State(TypedDict):
    messages: Annotated[List[HumanMessage | AIMessage], add_messages]
    user_id: str

def chatbot(state: State):
    messages = state["messages"]
    user_id = state["user_id"]
    
    # Retrieve relevant memories
    memories = client.retrieve_with_conversation(
        user_id=user_id,
        messages=[{
            "role": "user",
            "content": [{"type": "text", "text": messages[-1].content}]
        }],
        limit=10
    )
    
    # Format memories for LLM context
    memory_context = format_memories(memories)
    system_message = f"You have these memories:\n{memory_context}"
    
    # Get LLM response
    response = llm.invoke([system_message] + messages)
    
    # Store interaction in Mirix
    client.add(
        user_id=user_id,
        messages=[
            {"role": "user", "content": [{"type": "text", "text": messages[-1].content}]},
            {"role": "assistant", "content": [{"type": "text", "text": response.content}]}
        ]
    )
    
    return {"messages": [response]}

graph = StateGraph(State)
graph.add_node("chatbot", chatbot)
graph.add_edge(START, "chatbot")
graph.add_edge("chatbot", "chatbot")
compiled_graph = graph.compile()
```

**Sources:** [samples/langgraph_integration.py:1-246]()

---

## Next Steps

Now that you have MIRIX running, explore these topics:

- **[System Architecture](#3)** - Understand the multi-agent architecture and memory types
- **[Client SDK](#4)** - Learn advanced SDK features and configuration options
- **[Agent System](#6)** - Deep dive into meta-agent orchestration and tool execution
- **[Memory System](#7)** - Explore the six memory types and retrieval strategies
- **[REST API Server](#5)** - API reference for server endpoints
- **[Deployment](#12.4)** - Production deployment with Docker and monitoring

**Sources:** [README.md:1-201]()

---

