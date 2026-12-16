<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/ai-chat-ui · page 5 Backend Development · fetched 2026-11-25 -->

# Backend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chatbot/agent.py](agent/chatbot/agent.py)
- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)
- [agent/uv.lock](agent/uv.lock)

</details>



## Purpose and Scope

This document covers the Python backend implementation of the Pydantic AI Chat UI, including server configuration, agent orchestration, LLM integration, and the documentation search system. The backend processes chat requests, manages multiple LLM providers, and provides specialized tools for documentation retrieval and general-purpose tasks.

For frontend architecture and UI components, see [Frontend Development](#4). For server configuration details specifically, see [Server Configuration](#5.1). For agent implementation details, see [Pydantic AI Agent](#5.2). For LLM provider integration, see [LLM Integration & Tools](#5.3).

---

## System Overview

The backend is a Python application built on Starlette that exposes a Pydantic AI agent through HTTP and WebSocket interfaces. The system is instrumented with Logfire for observability and uses LanceDB as a vector database for documentation search.

### Backend Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        ServerPy["server.py<br/>Application Entry"]
    end
    
    subgraph "Web Layer"
        StarletteApp["Starlette ASGI App"]
        AgentToWeb["agent.to_web()<br/>Web Interface Generator"]
        LogfireMiddleware["Logfire Instrumentation"]
    end
    
    subgraph "Agent Layer"
        AgentPy["agent.py<br/>Agent Definition"]
        Instructions["Agent Instructions"]
        ModelRouter["Model Router"]
    end
    
    subgraph "Tools System"
        BuiltinTools["Built-in Tools"]
        WebSearch["WebSearchTool"]
        CodeExec["CodeExecutionTool"]
        ImageGen["ImageGenerationTool"]
        
        DocsTools["Documentation Tools"]
        SearchDocs["search_docs()"]
        GetFile["get_docs_file()"]
        GetTOC["get_table_of_contents()"]
    end
    
    subgraph "Data Layer"
        LanceDB["LanceDB Vector Store"]
        DataModule["data.py<br/>File System Access"]
        DBModule["db.py<br/>Vector Operations"]
    end
    
    subgraph "External Services"
        Anthropic["Anthropic Claude"]
        OpenAI["OpenAI GPT"]
        Google["Google Gemini"]
        LogfireService["Logfire Platform"]
    end
    
    ServerPy --> AgentToWeb
    ServerPy --> LogfireMiddleware
    AgentToWeb --> StarletteApp
    AgentToWeb --> AgentPy
    
    AgentPy --> Instructions
    AgentPy --> ModelRouter
    AgentPy --> DocsTools
    AgentToWeb --> BuiltinTools
    
    BuiltinTools --> WebSearch
    BuiltinTools --> CodeExec
    BuiltinTools --> ImageGen
    
    DocsTools --> SearchDocs
    DocsTools --> GetFile
    DocsTools --> GetTOC
    
    SearchDocs --> DBModule
    GetFile --> DataModule
    GetTOC --> DataModule
    
    DBModule --> LanceDB
    
    ModelRouter --> Anthropic
    ModelRouter --> OpenAI
    ModelRouter --> Google
    
    LogfireMiddleware --> LogfireService
    AgentPy --> LogfireService
```

**Sources:** [agent/chatbot/server.py:1-29](), [agent/chatbot/agent.py:1-59]()

---

## Core Components

### Server Application

The server application is defined in `server.py` and serves as the entry point for the backend. It performs four key functions:

1. **Logfire Configuration** - Sets up observability with conditional sending
2. **Agent Instrumentation** - Instruments Pydantic AI operations
3. **Web Interface Creation** - Converts the agent to a web-accessible application
4. **Starlette Instrumentation** - Adds request/response tracking

```mermaid
graph LR
    Configure["logfire.configure()<br/>Line 13"]
    InstrumentAI["logfire.instrument_pydantic_ai()<br/>Line 14"]
    ToWeb["agent.to_web()<br/>Lines 16-27"]
    InstrumentWeb["logfire.instrument_starlette()<br/>Line 28"]
    
    Configure --> InstrumentAI
    InstrumentAI --> ToWeb
    ToWeb --> InstrumentWeb
```

The `agent.to_web()` call accepts two critical configuration parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `models` | `dict[str, str]` | Maps display names to model identifiers for LLM provider selection |
| `builtin_tools` | `list` | Provides general-purpose tools available to all conversations |

**Sources:** [agent/chatbot/server.py:13-28]()

### Agent Definition

The agent is defined in `agent.py` using the Pydantic AI framework. The agent includes detailed instructions and three specialized tools for documentation access.

#### Agent Instructions

The agent is configured with comprehensive instructions that define:
- **Supported Products**: Pydantic AI and Pydantic Logfire
- **Primary Tool**: `search_docs` for hybrid semantic/keyword search
- **URL Mapping**: File path to documentation URL conversion
- **Tool Strategy**: Limit of 2-3 searches before using direct file retrieval
- **Response Requirements**: Must summarize search results for the user

**Sources:** [agent/chatbot/agent.py:9-11]()

#### Agent Initialization

```mermaid
graph TB
    AgentInit["pydantic_ai.Agent()<br/>Line 9"]
    Instructions["instructions=<br/>Documentation Q&A Strategy"]
    
    ToolPlain1["@agent.tool_plain<br/>get_table_of_contents<br/>Line 13"]
    ToolPlain2["@agent.tool_plain<br/>get_docs_file<br/>Lines 16-24"]
    ToolPlain3["@agent.tool_plain<br/>search_docs<br/>Lines 27-52"]
    
    AgentInit --> Instructions
    AgentInit --> ToolPlain1
    AgentInit --> ToolPlain2
    AgentInit --> ToolPlain3
```

**Sources:** [agent/chatbot/agent.py:9-11](), [agent/chatbot/agent.py:13](), [agent/chatbot/agent.py:16-24](), [agent/chatbot/agent.py:27-52]()

---

## Model Configuration

The backend supports three LLM providers, configured via the `models` dictionary passed to `agent.to_web()`:

| Display Name | Model Identifier | Provider |
|--------------|------------------|----------|
| Claude Sonnet 4.5 | `anthropic:claude-sonnet-4-5` | Anthropic |
| GPT 5 | `openai-responses:gpt-5` | OpenAI |
| Gemini 2.5 Pro | `google-gla:gemini-2.5-pro` | Google |

The model identifier format follows Pydantic AI's provider prefix convention, where the prefix before the colon indicates the provider SDK to use.

**Sources:** [agent/chatbot/server.py:17-21]()

---

## Built-in Tools System

Three general-purpose tools are registered via the `builtin_tools` parameter:

### Tool Implementations

```mermaid
graph LR
    subgraph "Built-in Tools"
        WST["WebSearchTool()<br/>Line 23"]
        CET["CodeExecutionTool()<br/>Line 24"]
        IGT["ImageGenerationTool()<br/>Line 25"]
    end
    
    subgraph "Capabilities"
        Web["Web Search<br/>Internet queries"]
        Code["Code Execution<br/>Python sandbox"]
        Image["Image Generation<br/>DALL-E/Imagen"]
    end
    
    WST --> Web
    CET --> Code
    IGT --> Image
```

| Tool | Class | Purpose |
|------|-------|---------|
| Web Search | `WebSearchTool` | Performs internet searches for current information |
| Code Execution | `CodeExecutionTool` | Executes Python code in a sandboxed environment |
| Image Generation | `ImageGenerationTool` | Generates images using LLM provider's image models |

These tools are provided by the `pydantic_ai.builtin_tools` module and are automatically registered with the agent.

**Sources:** [agent/chatbot/server.py:22-26]()

---

## Documentation Tools System

The agent provides three specialized tools for accessing documentation, defined as `@agent.tool_plain` decorated functions in `agent.py`.

### Documentation Tool Flow

```mermaid
sequenceDiagram
    participant Agent
    participant search_docs
    participant get_docs_file
    participant get_table_of_contents
    participant db_module["db.py"]
    participant data_module["data.py"]
    participant LanceDB
    
    Note over Agent: User asks question
    
    Agent->>search_docs: search_docs(repo, query)
    search_docs->>db_module: open_populated_table(repo)
    db_module-->>search_docs: Table reference
    search_docs->>LanceDB: .search(query, query_type='hybrid')
    LanceDB-->>search_docs: 10 results
    search_docs->>search_docs: Deduplicate by path+headers
    search_docs-->>Agent: Formatted search results
    
    opt If search incomplete
        Agent->>get_table_of_contents: get_table_of_contents(repo)
        get_table_of_contents->>data_module: Read file system
        data_module-->>get_table_of_contents: File list + headers
        get_table_of_contents-->>Agent: Formatted TOC
    end
    
    opt If specific file needed
        Agent->>get_docs_file: get_docs_file(repo, filename)
        get_docs_file->>data_module: get_markdown(path)
        data_module-->>get_docs_file: Full file content
        get_docs_file-->>Agent: Markdown text
    end
```

**Sources:** [agent/chatbot/agent.py:16-52]()

### search_docs Tool

**Function Signature:** `search_docs(repo: Repo, query: str)`

**Purpose:** Performs hybrid semantic and keyword search across documentation

**Implementation Details:**
1. Opens the populated LanceDB table for the specified repository
2. Executes hybrid search combining vector similarity and full-text search
3. Limits results to 10 documents
4. Deduplicates results where one result is a parent section of another
5. Returns concatenated text with separators

**Key Code Points:**
- Line 32: `open_populated_table(repo)` - Accesses vector database
- Line 33: `.search(query, query_type='hybrid')` - Hybrid search execution
- Line 35: `vector_column_name='vector'` - Vector column specification
- Line 36: `fts_columns='text'` - Full-text search column
- Line 38: `.limit(10)` - Result limit
- Lines 42-49: Deduplication logic based on path and header hierarchy

**Sources:** [agent/chatbot/agent.py:27-52]()

### get_docs_file Tool

**Function Signature:** `get_docs_file(repo: Repo, filename: str)`

**Purpose:** Retrieves complete documentation file content by filename

**Implementation Details:**
1. Automatically appends `.md` extension if not provided
2. Resolves path using `get_docs_dir(repo)`
3. Returns file contents or error message if file doesn't exist

**Key Code Points:**
- Lines 19-20: Extension normalization
- Line 21: Path construction using `get_docs_dir(repo)`
- Lines 22-23: Existence check
- Line 24: Returns markdown via `get_markdown(path)`

**Sources:** [agent/chatbot/agent.py:16-24]()

### get_table_of_contents Tool

**Function Signature:** `get_table_of_contents(repo: Repo)`

**Purpose:** Provides overview of documentation structure including files and section previews

This tool is registered via `agent.tool_plain(get_table_of_contents)` and is imported from the `chatbot.data` module.

**Sources:** [agent/chatbot/agent.py:13]()

---

## Vector Database Integration

The documentation search system uses LanceDB, a vector database optimized for hybrid search. The database is accessed through the `db.py` module (not shown in provided files but referenced in `agent.py`).

### Hybrid Search Configuration

```mermaid
graph TB
    Query["User Query"]
    
    subgraph "Search Execution"
        VectorSearch["Vector Search<br/>Semantic Similarity"]
        FTSSearch["Full-Text Search<br/>Keyword Matching"]
        HybridMerge["Hybrid Merge<br/>Combined Ranking"]
    end
    
    subgraph "LanceDB Table"
        VectorCol["vector Column<br/>Embeddings"]
        TextCol["text Column<br/>Raw Text"]
        PathCol["path Column<br/>File Path"]
        HeadersCol["headers Column<br/>Section Hierarchy"]
    end
    
    Query --> VectorSearch
    Query --> FTSSearch
    
    VectorSearch --> VectorCol
    FTSSearch --> TextCol
    
    VectorCol --> HybridMerge
    TextCol --> HybridMerge
    
    HybridMerge --> Results["Top 10 Results"]
```

The hybrid search configuration uses:
- **Vector Column**: `'vector'` - Contains document embeddings for semantic search
- **FTS Column**: `'text'` - Contains raw text for keyword search
- **Query Type**: `'hybrid'` - Combines both search strategies

**Sources:** [agent/chatbot/agent.py:32-38]()

---

## Dependencies

The backend dependencies are specified in `pyproject.toml` and managed by `uv`. Key dependencies include:

### Core Framework Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pydantic-ai-slim` | >=1.14.0 | Agent framework with LLM provider integrations |
| `fastapi` | >=0.117.1 | Web framework (used via Starlette) |
| `starlette` | >=0.48.0 | ASGI web server framework |
| `uvicorn` | >=0.37.0 | ASGI server implementation |

### LLM Provider Dependencies

Included via `pydantic-ai-slim[anthropic,google,openai]`:
- **anthropic**: Claude API client
- **google**: Gemini API client  
- **openai**: GPT API client

### Data & Storage Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `lancedb` | >=0.25.0 | Vector database for documentation search |
| `sentence-transformers` | >=5.1.1 | Text embedding models |

### Observability Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `logfire[fastapi,starlette]` | >=4.9.0 | Observability platform with web framework instrumentation |

### Utility Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `langchain-text-splitters` | >=0.3.11 | Document chunking for vector storage |
| `markdown2` | >=2.5.4 | Markdown processing |
| `python-frontmatter` | >=1.1.0 | YAML frontmatter parsing |
| `bs4` | >=0.0.2 | HTML parsing (BeautifulSoup) |
| `sse-starlette` | >=3.0.2 | Server-Sent Events for streaming |
| `watchfiles` | >=1.1.0 | File system watching for development |

**Sources:** [agent/pyproject.toml:5-21]()

---

## Request Processing Flow

When a chat request arrives, it flows through the following components:

```mermaid
graph TB
    Request["POST /api/chat<br/>HTTP Request"]
    
    subgraph "Starlette Layer"
        LogfireInbound["Logfire Inbound<br/>Request Logging"]
        Router["Starlette Router<br/>Route Matching"]
        LogfireOutbound["Logfire Outbound<br/>Response Logging"]
    end
    
    subgraph "Pydantic AI Layer"
        AgentToWebHandler["agent.to_web() Handler<br/>Request Processing"]
        AgentRun["agent.run()<br/>Execution"]
        ToolExecution["Tool Execution<br/>search_docs/builtin tools"]
        LLMCall["LLM Provider Call<br/>Streaming"]
    end
    
    subgraph "Data Access"
        VectorDB["LanceDB Query"]
        FileSystem["File System Read"]
    end
    
    Request --> LogfireInbound
    LogfireInbound --> Router
    Router --> AgentToWebHandler
    
    AgentToWebHandler --> AgentRun
    AgentRun --> ToolExecution
    ToolExecution --> VectorDB
    ToolExecution --> FileSystem
    
    ToolExecution --> LLMCall
    LLMCall --> AgentToWebHandler
    
    AgentToWebHandler --> LogfireOutbound
    LogfireOutbound --> Response["Streaming Response<br/>SSE"]
```

**Sources:** [agent/chatbot/server.py:16-28]()

---

## Observability Integration

Logfire provides comprehensive observability across all backend operations:

### Instrumentation Points

1. **Pydantic AI Instrumentation** (`line 14`)
   - Agent execution traces
   - Tool invocation tracking
   - LLM request/response logging
   - Token usage metrics

2. **Starlette Instrumentation** (`line 28`)
   - HTTP request/response logging
   - Request duration tracking
   - Error tracking
   - Route matching

3. **Configuration** (`line 13`)
   - `send_to_logfire='if-token-present'` enables conditional sending
   - No data sent if Logfire token not configured
   - Allows local development without Logfire account

**Sources:** [agent/chatbot/server.py:13-14](), [agent/chatbot/server.py:28]()

---

## Development Entry Points

The backend provides multiple entry points for development and testing:

### CLI Interface

The agent can be run as a command-line interface:

```python
if __name__ == '__main__':
    agent.to_cli_sync()
```

This is defined at the bottom of `agent.py` for testing agent behavior without running the full web server.

**Sources:** [agent/chatbot/agent.py:55-58]()

### Web Server

The web server is started via uvicorn, typically through the pnpm script `dev:server` which runs:
```bash
uvicorn chatbot.server:app --reload
```

The `app` variable exported from `server.py` is the Starlette application.

**Sources:** [agent/chatbot/server.py:16-27]()

---

