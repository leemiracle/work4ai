<!-- source: DeepWiki mcp.deepwiki.com · repo zilliztech/claude-context · page 4 MCP Integration · fetched 2026-11-19 -->

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/CONTRIBUTING.md](packages/mcp/CONTRIBUTING.md)
- [packages/mcp/README.md](packages/mcp/README.md)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/vscode-extension/src/commands/indexCommand.ts](packages/vscode-extension/src/commands/indexCommand.ts)

</details>



This document provides comprehensive documentation of Claude Context's integration with AI coding assistants through the Model Context Protocol (MCP). It covers the MCP server architecture, stdio transport mechanism, tool registration, and configuration patterns for various AI assistant clients.

The `@zilliz/claude-context-mcp` package implements a complete MCP server that exposes semantic code search capabilities as standardized tools that AI assistants can invoke. This enables any MCP-compatible client to access Claude Context's indexing and search functionality.

For detailed technical implementation of the MCP protocol and request handlers, see [MCP Protocol Implementation](#4.1). For client-specific configuration examples, see [Supported AI Assistants](#4.2). For multi-project management capabilities, see [Multi-Project Context Management](#4.3).

## MCP Server Architecture Overview

The MCP integration is implemented in the `@zilliz/claude-context-mcp` package, which creates a `ContextMcpServer` instance that wraps the `Server` class from the `@modelcontextprotocol/sdk` package.

### Component Architecture

#### MCP Server Initialization Flow

The initialization process sets up the core engine and its dependencies before establishing the transport layer.

```mermaid
graph TB
    EntryPoint["index.ts main()<br/>Entry point"]
    
    ConfigCreate["createMcpConfig()<br/>Parse environment variables"]
    
    ServerInit["new ContextMcpServer(config)<br/>Server initialization"]
    
    subgraph "ContextMcpServer Class"
        MCPServer["new Server()<br/>@modelcontextprotocol/sdk"]
        EmbeddingInit["createEmbeddingInstance(config)<br/>OpenAI/VoyageAI/Gemini/Ollama"]
        VectorDBInit["new MilvusVectorDatabase()<br/>gRPC client"]
        ContextInit["new Context()<br/>Core indexing engine"]
        ManagerInit["Initialize managers:<br/>• SnapshotManager<br/>• SyncManager<br/>• ToolHandlers"]
        SetupTools["setupTools()<br/>Register 4 MCP tools"]
    end
    
    Transport["new StdioServerTransport()<br/>stdio communication"]
    Connect["server.connect(transport)<br/>Start listening"]
    
    EntryPoint --> ConfigCreate
    ConfigCreate --> ServerInit
    ServerInit --> MCPServer
    ServerInit --> EmbeddingInit
    ServerInit --> VectorDBInit
    ServerInit --> ContextInit
    ServerInit --> ManagerInit
    ServerInit --> SetupTools
    ServerInit --> Transport
    Transport --> Connect
```

Sources: [packages/mcp/src/index.ts:34-83](), [packages/mcp/src/index.ts:28-32]()

#### Stdio Transport and Message Handling

The MCP server uses stdio transport for all communication with AI assistant clients. This design ensures compatibility across different platforms and AI assistant implementations without requiring network ports.

**Critical Implementation Detail**: The server redirects all `console.log` and `console.warn` output to `stderr` immediately to prevent interference with the MCP JSON protocol on `stdout`.

```mermaid
sequenceDiagram
    participant Client as "AI Assistant<br/>(Claude Code, Cursor, etc.)"
    participant Stdio as "StdioServerTransport<br/>stdin/stdout"
    participant Server as "Server instance<br/>@modelcontextprotocol/sdk"
    participant Handler as "ContextMcpServer<br/>Request handlers"
    participant Core as "Context class<br/>Core engine"
    
    Note over Client,Core: Server Initialization
    Client->>Stdio: spawn npx @zilliz/claude-context-mcp@latest
    Stdio->>Server: server.connect(transport)
    Server->>Handler: Initialize request handlers
    Handler->>Handler: setupTools()
    Handler-->>Client: Server ready
    
    Note over Client,Core: Tool Discovery
    Client->>Stdio: JSON-RPC: ListToolsRequest
    Stdio->>Server: Parse request
    Server->>Handler: ListToolsRequestSchema handler
    Handler-->>Server: Tool definitions array
    Server-->>Stdio: JSON-RPC response
    Stdio-->>Client: 4 tools returned
    
    Note over Client,Core: Tool Execution
    Client->>Stdio: JSON-RPC: CallToolRequest<br/>{name: "search_code", args: {...}}
    Stdio->>Server: Parse request
    Server->>Handler: CallToolRequestSchema handler
    Handler->>Handler: Route to toolHandlers.handleSearchCode(args)
    Handler->>Core: context.semanticSearch(...)
    Core-->>Handler: SearchResult[]
    Handler-->>Server: Formatted response
    Server-->>Stdio: JSON-RPC response
    Stdio-->>Client: Code snippets with metadata
```

Sources: [packages/mcp/src/index.ts:3-17](), [packages/mcp/src/index.ts:121-163](), [packages/mcp/src/index.ts:228-246]()

### MCP Tool Definitions and Schemas

The `ContextMcpServer.setupTools()` method registers four tools with the MCP server using `server.setRequestHandler()`:

#### Tool Registration Implementation

| Tool Name | Input Schema | Handler Method | Core Engine Method |
|-----------|-------------|----------------|-------------------|
| `index_codebase` | `{path, force?, splitter?, customExtensions?, ignorePatterns?}` | `toolHandlers.handleIndexCodebase()` | `context.indexCodebase()` |
| `search_code` | `{path, query, limit?, extensionFilter?}` | `toolHandlers.handleSearchCode()` | `context.semanticSearch()` |
| `clear_index` | `{path}` | `toolHandlers.handleClearIndex()` | `context.clearIndex()` |
| `get_indexing_status` | `{path}` | `toolHandlers.handleGetIndexingStatus()` | `context.getIndexingStatus()` |

#### Tool Schema Registration

The server defines detailed schemas for each tool to guide the LLM on proper parameter usage, particularly regarding absolute paths.

```mermaid
graph TB
    SetupTools["setupTools() method<br/>packages/mcp/src/index.ts:86"]
    
    subgraph "ListToolsRequestSchema Handler"
        ToolDefs["Return tool definitions array<br/>4 tools with inputSchema"]
        
        IndexSchema["index_codebase schema<br/>• path: string (required)<br/>• force: boolean<br/>• splitter: enum[ast, langchain]<br/>• customExtensions: string[]<br/>• ignorePatterns: string[]"]
        
        SearchSchema["search_code schema<br/>• path: string (required)<br/>• query: string (required)<br/>• limit: number (max 50)<br/>• extensionFilter: string[]"]
        
        ClearSchema["clear_index schema<br/>• path: string (required)"]
        
        StatusSchema["get_indexing_status schema<br/>• path: string (required)"]
    end
    
    subgraph "CallToolRequestSchema Handler"
        Router["Switch on tool name<br/>Route to appropriate handler"]
        
        IndexHandler["toolHandlers.handleIndexCodebase(args)"]
        SearchHandler["toolHandlers.handleSearchCode(args)"]
        ClearHandler["toolHandlers.handleClearIndex(args)"]
        StatusHandler["toolHandlers.handleGetIndexingStatus(args)"]
    end
    
    SetupTools --> ToolDefs
    ToolDefs --> IndexSchema
    ToolDefs --> SearchSchema
    ToolDefs --> ClearSchema
    ToolDefs --> StatusSchema
    
    SetupTools --> Router
    Router --> IndexHandler
    Router --> SearchHandler
    Router --> ClearHandler
    Router --> StatusHandler
```

Sources: [packages/mcp/src/index.ts:86-226](), [packages/mcp/src/index.ts:228-246]()

#### Input Schema Validation

All tools require an absolute `path` parameter. The MCP protocol enforces schema validation before tool execution:

- **Path validation**: Tools require absolute paths to ensure the correct codebase context is retrieved [packages/mcp/src/index.ts:132-133]().
- **Type checking**: Input parameters are validated against JSON Schema types [packages/mcp/src/index.ts:127-163]().
- **Enum constraints**: `splitter` parameter only accepts `"ast"` or `"langchain"` [packages/mcp/src/index.ts:142]().
- **Range constraints**: `limit` parameter for searches defaults to 10 with a maximum of 50 [packages/mcp/CONTRIBUTING.md:71]().

Sources: [packages/mcp/src/index.ts:121-224]()

## Standard Configuration Pattern

All MCP clients configure the Claude Context server using a common pattern: specify the command to launch the server and provide environment variables for authentication and configuration.

### Basic Configuration Structure

Users typically configure the server via an `mcpServers` JSON object in their assistant's configuration file.

```json
{
  "mcpServers": {
    "claude-context": {
      "command": "node",
      "args": ["/absolute/path/to/claude-context/packages/mcp/dist/index.js"],
      "env": {
        "OPENAI_API_KEY": "sk-your-openai-api-key",
        "MILVUS_TOKEN": "your-zilliz-cloud-api-key"
      }
    }
  }
}
```

### Configuration Elements

| Element | Description | Implementation |
|---------|-------------|----------------|
| `command: "node"` | Node.js runtime | Executes the compiled JavaScript entry point |
| `args: ["path/to/index.js"]` | Script identifier | Points to the built MCP server package [packages/mcp/CONTRIBUTING.md:92]() |
| `env.OPENAI_API_KEY` | Embedding provider authentication | Required for OpenAI provider [packages/mcp/README.md:48]() |
| `env.MILVUS_TOKEN` | Vector database authentication | Used by `MilvusVectorDatabase` constructor [packages/mcp/src/index.ts:65]() |
| `env.EMBEDDING_PROVIDER` | Optional provider override | Defaults to `"OpenAI"` if not specified [packages/mcp/README.md:38]() |
| `env.EMBEDDING_MODEL` | Optional model override | Provider-specific default if not set [packages/mcp/README.md:51]() |

Sources: [packages/mcp/CONTRIBUTING.md:87-101](), [packages/mcp/src/index.ts:55-72]()

## Environment Variable Configuration

The MCP server configuration is managed by `createMcpConfig()` which reads environment variables and applies defaults. This configuration is passed to `ContextMcpServer` on initialization.

### Configuration Resolution Chain

The server resolves configuration from environment variables before initializing the embedding and database layers.

```mermaid
graph TB
    EnvVars["Environment Variables<br/>Set by MCP client"]
    
    ConfigCreate["createMcpConfig()<br/>packages/mcp/src/config.ts"]
    
    subgraph "Configuration Object (ContextMcpConfig)"
        Name["name: 'context-mcp'"]
        Version["version: from package.json"]
        EmbedProvider["embeddingProvider:<br/>env.EMBEDDING_PROVIDER || 'OpenAI'"]
        EmbedModel["embeddingModel:<br/>Provider-specific default or env.EMBEDDING_MODEL"]
        MilvusAddr["milvusAddress:<br/>env.MILVUS_ADDRESS || 'https://api.cloud.zilliz.com'"]
        MilvusToken["milvusToken:<br/>env.MILVUS_TOKEN"]
        BatchSize["batchSize:<br/>env.EMBEDDING_BATCH_SIZE || 100"]
    end
    
    subgraph "Embedding Provider Initialization"
        CreateEmbed["createEmbeddingInstance(config)<br/>packages/mcp/src/embedding.ts"]
        
        OpenAI["new OpenAIEmbedding()<br/>if provider === 'OpenAI'"]
        VoyageAI["new VoyageAIEmbedding()<br/>if provider === 'VoyageAI'"]
        Gemini["new GeminiEmbedding()<br/>if provider === 'Gemini'"]
        Ollama["new OllamaEmbedding()<br/>if provider === 'Ollama'"]
    end
    
    EnvVars --> ConfigCreate
    ConfigCreate --> Name
    ConfigCreate --> Version
    ConfigCreate --> EmbedProvider
    ConfigCreate --> EmbedModel
    ConfigCreate --> MilvusAddr
    ConfigCreate --> MilvusToken
    ConfigCreate --> BatchSize
    
    EmbedProvider --> CreateEmbed
    EmbedModel --> CreateEmbed
    CreateEmbed --> OpenAI
    CreateEmbed --> VoyageAI
    CreateEmbed --> Gemini
    CreateEmbed --> Ollama
```

Sources: [packages/mcp/src/index.ts:28-29](), [packages/mcp/src/index.ts:41-66](), [packages/mcp/README.md:30-185]()

### Required Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI embedding authentication | `sk-proj-...` [packages/mcp/README.md:48]() |
| `VOYAGEAI_API_KEY` | VoyageAI authentication | `pa-...` [packages/mcp/README.md:76]() |
| `GEMINI_API_KEY` | Gemini authentication | Your Gemini API key [packages/mcp/README.md:101]() |
| `MILVUS_TOKEN` | Zilliz Cloud or Milvus authentication | API key for vector database [packages/mcp/README.md:164]() |

### Optional Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `EMBEDDING_PROVIDER` | `"OpenAI"` | Choose from: `OpenAI`, `VoyageAI`, `Gemini`, `Ollama` [packages/mcp/README.md:38]() |
| `EMBEDDING_MODEL` | Provider-specific | Override default model for selected provider [packages/mcp/README.md:51]() |
| `MILVUS_ADDRESS` | `https://api.cloud.zilliz.com` | Zilliz Cloud endpoint or self-hosted Milvus address |
| `EMBEDDING_BATCH_SIZE` | `100` | Number of chunks to batch per embedding API call [packages/mcp/README.md:175]() |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Ollama server endpoint [packages/mcp/README.md:132]() |
| `CUSTOM_EXTENSIONS` | `[]` | Additional file extensions to index [packages/mcp/README.md:184]() |
| `CUSTOM_IGNORE_PATTERNS` | `[]` | Additional ignore patterns [packages/mcp/README.md:187]() |
| `CODE_CHUNKS_COLLECTION_NAME_OVERRIDE` | `undefined` | Custom prefix for Milvus collections [packages/mcp/README.md:198]() |

Sources: [packages/mcp/README.md:30-199](), [packages/mcp/src/index.ts:55-72]()

## Supported AI Assistant Categories

The Claude Context MCP server supports multiple categories of AI assistant clients:

### Standalone CLI Clients  
- **Claude Code**: Integrated using `claude mcp add` with environment variable flags [packages/mcp/CONTRIBUTING.md:104]().
- **Cursor**: Configured via the MCP server settings or `mcpServers` JSON in configuration [packages/mcp/CONTRIBUTING.md:87-99]().

### IDE-Integrated Clients
- **Cursor**: Compatible with the protocol via local server configuration.
- **Windsurf**: Compatible with MCP server configuration.
- **VS Code Extensions**: Compatible with extensions like Cline, Roo Code, and Zencoder that support the Model Context Protocol.

For comprehensive configuration examples for each assistant, see [Supported AI Assistants](#4.2).

Sources: [packages/mcp/CONTRIBUTING.md:83-106](), [packages/mcp/README.md:15-16]()

---

