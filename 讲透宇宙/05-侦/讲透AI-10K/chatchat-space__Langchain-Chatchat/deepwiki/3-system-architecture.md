<!-- source: DeepWiki mcp.deepwiki.com · repo chatchat-space/Langchain-Chatchat · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Langchain-Chatchat system architecture, explaining how the major components interact to deliver RAG (Retrieval-Augmented Generation) and Agent capabilities. It covers the three-tier architecture, configuration management, and core execution flows.

For detailed information on specific subsystems:
- **Configuration details and YAML file structure**: See [Configuration System](#3.2)
- **Model backend integration and API compatibility**: See [Model Integration Layer](#3.3)  
- **Database schemas and file storage**: See [Data Layer and Persistence](#3.4)
- **Agent types and tool execution**: See [Agent and Tool System](#4)
- **Vector store implementations**: See [Knowledge Base System](#5)

## Architectural Overview

Langchain-Chatchat implements a **three-tier architecture** separating presentation, business logic, and data concerns:

```mermaid
graph TB
    subgraph "Presentation Layer"
        WebUI["WebUI (Streamlit)<br/>Port 8501<br/>dialogue_page.py<br/>mcp_management_page.py"]
    end
    
    subgraph "API Gateway Layer"
        APIServer["API Server (FastAPI)<br/>Port 7861<br/>chat_routes.py<br/>kb_routes.py<br/>mcp_routes.py"]
    end
    
    subgraph "Business Logic Layer"
        ChatEngine["Chat Engine<br/>chat.py<br/>file_chat.py"]
        AgentSystem["Agent System<br/>PlatformToolsRunnable<br/>agents_registry()"]
        KBService["KB Service<br/>KBService<br/>FaissKBService<br/>MilvusKBService"]
        ToolFactory["Tool Factory<br/>@regist_tool<br/>AdapterAllTool"]
        MCPClient["MCP Client<br/>MultiServerMCPClient<br/>MCPStructuredTool"]
    end
    
    subgraph "External Services"
        ModelBackends["Model Backends<br/>Xinference (Port 9997)<br/>Ollama (Port 11434)<br/>One API (Port 3000)"]
    end
    
    subgraph "Data Layer"
        DB["Database<br/>SQLALCHEMY_DATABASE_URI<br/>info.db"]
        VectorDB["Vector Stores<br/>FAISS/Milvus/ES<br/>KB_ROOT_PATH"]
        FileSystem["File Storage<br/>CHATCHAT_ROOT/data<br/>BASE_TEMP_DIR"]
    end
    
    subgraph "Configuration"
        Settings["Settings Classes<br/>BasicSettings<br/>ApiModelSettings<br/>KBSettings<br/>ToolSettings<br/>PromptSettings"]
    end
    
    WebUI -->|HTTP/SSE| APIServer
    APIServer --> ChatEngine
    APIServer --> KBService
    APIServer --> MCPClient
    
    ChatEngine --> AgentSystem
    ChatEngine --> KBService
    AgentSystem --> ToolFactory
    AgentSystem --> MCPClient
    
    ChatEngine -->|OpenAI API| ModelBackends
    AgentSystem -->|OpenAI API| ModelBackends
    
    ChatEngine --> DB
    KBService --> VectorDB
    KBService --> FileSystem
    ChatEngine --> FileSystem
    
    Settings -.->|Configures| APIServer
    Settings -.->|Configures| ChatEngine
    Settings -.->|Configures| AgentSystem
    Settings -.->|Configures| KBService
```

**Sources:** [README.md:1-372](), [libs/chatchat-server/chatchat/settings.py:1-99]()

## Component Layers

### Presentation Layer

The **WebUI** runs on Streamlit and provides the user interface on port 8501 by default. Key configuration:

| Setting | Default | Description |
|---------|---------|-------------|
| `DEFAULT_BIND_HOST` | `0.0.0.0` (Linux) / `127.0.0.1` (Windows) | Server bind address |
| `WEBUI_SERVER.port` | `8501` | WebUI server port |

The WebUI communicates with the API server using standard HTTP requests and receives streaming responses via Server-Sent Events (SSE).

**Sources:** [libs/chatchat-server/chatchat/settings.py:104-114]()

### API Gateway Layer

The **API Server** is built with FastAPI and exposes RESTful endpoints on port 7861. All routes follow OpenAI-compatible specifications where applicable:

| Route Module | Purpose | Key Endpoints |
|--------------|---------|---------------|
| `chat_routes.py` | LLM conversations | `/chat/completions`, `/chat/feedback` |
| `kb_routes.py` | Knowledge base operations | `/knowledge_base/create_kb`, `/knowledge_base/upload_docs` |
| `mcp_routes.py` | MCP connection management | `/mcp/connections`, `/mcp/profile` |
| `server_routes.py` | Server status | `/server/configs`, `/server/list_search_engines` |

**Sources:** [libs/chatchat-server/chatchat/settings.py:110-114]()

### Business Logic Layer

The business logic layer contains five major subsystems:

#### 1. Chat Engine
Coordinates conversation flow, manages history, and routes requests to appropriate handlers. Main entry point is the `chat()` function.

#### 2. Agent System  
The `PlatformToolsRunnable` class orchestrates agent execution:

```mermaid
graph LR
    AgentInput["Agent Input<br/>{input, chat_history,<br/>intermediate_steps}"]
    AgentRegistry["agents_registry()<br/>Factory Function"]
    AgentExecutor["PlatformToolsAgentExecutor<br/>Execution Loop"]
    OutputParser["PlatformToolsAgentOutputParser<br/>Parse LLM Output"]
    
    AgentInput --> AgentRegistry
    AgentRegistry -->|Returns| AgentExecutor
    AgentExecutor -->|Streams| OutputParser
    OutputParser -->|PlatformToolsAction<br/>PlatformToolsFinish| AgentInput
```

Supported agent types are registered via `agents_registry()`:
- `platform-knowledge-mode` - XML-based output format with MCP tool support
- `platform-agent` - Standard OpenAI function calling
- `glm3` - Optimized for ChatGLM3/GLM-4 models
- `qwen` - Optimized for Qwen series models
- `tool-calling` - Native function calling for compatible models

**Sources:** [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-226](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:114-158]()

#### 3. Knowledge Base Service
The `KBService` class hierarchy provides an abstraction over different vector stores:

```mermaid
classDiagram
    class KBService {
        <<abstract>>
        +kb_name: str
        +embed_model: str
        +vs_type() str
        +do_search(query, top_k, score_threshold)
        +do_add_doc(docs)
        +do_delete_doc(kb_file)
    }
    
    class FaissKBService {
        +vs_path: Path
        +db: FAISS
    }
    
    class MilvusKBService {
        +host: str
        +port: int
        +db: Milvus
    }
    
    class ESKBService {
        +es_client_python: Elasticsearch
        +db: ElasticsearchStore
    }
    
    class PGKBService {
        +connection_uri: str
        +db: PGVector
    }
    
    KBService <|-- FaissKBService
    KBService <|-- MilvusKBService
    KBService <|-- ESKBService
    KBService <|-- PGKBService
```

The active implementation is determined by `KBSettings.DEFAULT_VS_TYPE`.

**Sources:** [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py:24-134]()

#### 4. Tool Factory
Tools are registered using the `@regist_tool` decorator and wrapped in the `AdapterAllTool` class. The factory pattern in `PlatformToolsRunnable.paser_all_tools()` instantiates tools based on type configuration.

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:160-174]()

#### 5. MCP Client
The `MultiServerMCPClient` manages connections to external Model Context Protocol servers:

```mermaid
graph TB
    MCPClient["MultiServerMCPClient<br/>connections: dict"]
    StdioConn["StdioConnection<br/>command, args, env"]
    SSEConn["SSEConnection<br/>url, headers"]
    ClientSession["ClientSession<br/>read, write"]
    MCPStructuredTool["MCPStructuredTool<br/>server_name, name,<br/>args_schema"]
    
    MCPClient -->|Creates| StdioConn
    MCPClient -->|Creates| SSEConn
    StdioConn -->|Spawns| ClientSession
    SSEConn -->|Connects| ClientSession
    ClientSession -->|Loads| MCPStructuredTool
    MCPClient -->|get_tools()| MCPStructuredTool
```

MCP tools are dynamically loaded and wrapped as LangChain-compatible `BaseTool` instances.

**Sources:** [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py:66-119](), [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py:25-147]()

## Request Flow Through the System

The following sequence diagram shows a complete request flow from user input to streaming response, using actual class and function names:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as dialogue_page
    participant API as chat_routes
    participant Chat as chat.py::chat()
    participant AgentExec as PlatformToolsAgentExecutor
    participant LLM as ChatPlatformAI
    participant Tool as AdapterAllTool
    participant DB as SQLALCHEMY_DATABASE_URI
    
    User->>WebUI: Enter query
    WebUI->>WebUI: get_messages_history()
    WebUI->>API: POST /chat/completions
    
    API->>DB: add_message_to_db()
    API->>Chat: chat(query, history, tools)
    Chat->>Chat: create_models_from_config()
    Chat->>DB: filter_message(conversation_id)
    
    Chat->>AgentExec: ainvoke({input, chat_history,<br/>intermediate_steps})
    
    loop Agent Loop
        AgentExec->>LLM: Generate action
        LLM-->>AgentExec: PlatformToolsAction
        AgentExec->>Tool: _arun(**tool_input)
        Tool-->>AgentExec: BaseToolOutput
        AgentExec->>LLM: Process observation
    end
    
    AgentExec-->>Chat: PlatformToolsFinish
    
    loop SSE Stream
        Chat-->>API: callback.aiter()
        API-->>WebUI: Server-Sent Event
        WebUI->>WebUI: update_msg()
        WebUI-->>User: Display chunk
    end
    
    Chat->>DB: update_message()
```

**Key execution points:**

1. **WebUI** (`dialogue_page`) retrieves conversation history
2. **API** (`chat_routes.py`) receives OpenAI-format request, stores message
3. **Chat** (`chat.py::chat()`) creates model instances and agent executor
4. **AgentExecutor** (`PlatformToolsAgentExecutor`) runs the agent loop:
   - Calls `ChatPlatformAI` to generate actions
   - Executes tools via `AdapterAllTool._arun()`
   - Repeats until `PlatformToolsFinish` received
5. **Callback Handler** (`AgentExecutorAsyncIteratorCallbackHandler`) streams events
6. **API** converts events to SSE format
7. **WebUI** updates display incrementally

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:259-378](), [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-55]()

## Key Abstractions and Classes

| Class/Function | Location | Purpose |
|----------------|----------|---------|
| `PlatformToolsRunnable` | [langchain_chatchat/agents/platform_tools/base.py:114-379]() | Main orchestrator for agent execution, manages tools and MCP connections |
| `agents_registry()` | [chatchat/server/agents_registry/agents_registry.py:46-226]() | Factory function returning configured `AgentExecutor` based on agent type |
| `PlatformToolsAgentExecutor` | `langchain_chatchat/agents/all_tools_agent.py` | Extends LangChain `AgentExecutor` with custom tool handling |
| `PlatformToolsAgentOutputParser` | [langchain_chatchat/agents/output_parsers/platform_tools.py:60-108]() | Parses LLM output into `AgentAction` or `AgentFinish` objects |
| `MultiServerMCPClient` | [langchain_chatchat/agent_toolkits/mcp_kit/client.py:66-316]() | Manages multiple MCP server connections (stdio/SSE) |
| `MCPStructuredTool` | [langchain_chatchat/agent_toolkits/mcp_kit/tools.py:25-27]() | LangChain tool wrapper for MCP tools |
| `KBService` | `chatchat/server/knowledge_base/kb_service/base.py` | Abstract base for vector store implementations |
| `ChatPlatformAI` | `langchain_chatchat/chat_models/base.py` | OpenAI-compatible LLM wrapper |
| `AdapterAllTool` | `langchain_chatchat/agent_toolkits/all_tools/tool.py` | Base class for built-in tools |
| `Settings` classes | [chatchat/settings.py:25-617]() | Configuration management (Basic, KB, ApiModel, Tool, Prompt) |

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:1-379](), [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:1-227](), [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py:1-316]()

## Configuration Architecture

All configuration is managed through YAML files loaded into Pydantic settings classes:

| Settings Class | YAML File | Purpose |
|----------------|-----------|---------|
| `BasicSettings` | `basic_settings.yaml` | Server ports, paths, logging, CORS |
| `ApiModelSettings` | `model_settings.yaml` | LLM/embedding models, platform configs |
| `KBSettings` | `kb_settings.yaml` | Vector store type, chunking, retrieval params |
| `ToolSettings` | `tool_settings.yaml` | Tool enable/disable, API keys |
| `PromptSettings` | `prompt_settings.yaml` | System prompts, agent templates |

Configuration values are accessed via singleton pattern with automatic file monitoring for hot-reload:

```python
from chatchat.settings import Settings

# Access configuration
default_llm = Settings.model_settings.DEFAULT_LLM_MODEL
kb_root = Settings.basic_settings.KB_ROOT_PATH
```

The `CHATCHAT_ROOT` environment variable determines the base directory for all data and configuration files.

**Sources:** [libs/chatchat-server/chatchat/settings.py:14-617](), [libs/chatchat-server/chatchat/pydantic_settings_file.py:175-256]()

## Model Integration Strategy

Langchain-Chatchat achieves model-agnostic operation through **OpenAI API compatibility**:

```mermaid
graph TB
    Agent["Agent/Chat Logic"]
    ChatPlatformAI["ChatPlatformAI<br/>(OpenAI SDK)"]
    
    subgraph "Model Platforms"
        Xinference["Xinference<br/>localhost:9997/v1"]
        Ollama["Ollama<br/>localhost:11434/v1"]
        OneAPI["One API<br/>localhost:3000/v1"]
        OpenAI["OpenAI<br/>api.openai.com/v1"]
    end
    
    Agent -->|Uses| ChatPlatformAI
    ChatPlatformAI -->|api_base_url| Xinference
    ChatPlatformAI -->|api_base_url| Ollama
    ChatPlatformAI -->|api_base_url| OneAPI
    ChatPlatformAI -->|api_base_url| OpenAI
```

Each platform is configured in `MODEL_PLATFORMS` with:
- `api_base_url` - OpenAI-compatible endpoint
- `api_key` - Authentication token
- `llm_models` - Available LLM model names
- `embed_models` - Available embedding model names
- `auto_detect_model` - Whether to query platform for available models

**Sources:** [libs/chatchat-server/chatchat/settings.py:258-464]()

## Data Flow and Persistence

The system maintains three types of persistent state:

| Data Type | Storage | Location Variable | Purpose |
|-----------|---------|-------------------|---------|
| Conversation history | SQLite/PostgreSQL | `SQLALCHEMY_DATABASE_URI` | Message records, metadata |
| Vector embeddings | FAISS/Milvus/ES/PG | `KB_ROOT_PATH` | Semantic search indexes |
| Original documents | File system | `KB_ROOT_PATH` | Source files for knowledge bases |
| Temporary files | File system | `BASE_TEMP_DIR` | File upload staging, temp RAG |
| Generated media | File system | `MEDIA_PATH` | AI-generated images/audio |

The database schema tracks:
- `conversation_messages` - User/assistant messages
- `knowledge_file` - File metadata and processing status  
- `knowledge_base` - KB configuration and statistics
- `mcp_connection` - MCP server connection configs
- `mcp_profile` - Global MCP settings

**Sources:** [libs/chatchat-server/chatchat/settings.py:86-99]()

## Agent Output Streaming

Agent execution generates typed events streamed to the client:

```mermaid
graph LR
    AgentCallback["AgentExecutorAsync<br/>IteratorCallbackHandler"]
    
    Events["Event Types:<br/>- llm_start<br/>- llm_new_token<br/>- llm_end<br/>- agent_action<br/>- tool_start<br/>- tool_end<br/>- agent_finish"]
    
    Wrapper["PlatformToolsRunnable<br/>.invoke()"]
    
    TypedEvents["Typed Events:<br/>- PlatformToolsLLMStatus<br/>- PlatformToolsAction<br/>- PlatformToolsActionToolStart<br/>- PlatformToolsActionToolEnd<br/>- PlatformToolsFinish"]
    
    AgentCallback -->|callback.aiter()| Events
    Events --> Wrapper
    Wrapper -->|AsyncIterator| TypedEvents
```

This streaming architecture enables real-time UI updates showing:
- LLM reasoning process
- Tool calls being made
- Intermediate results
- Final answers

**Sources:** [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:259-378]()

---

