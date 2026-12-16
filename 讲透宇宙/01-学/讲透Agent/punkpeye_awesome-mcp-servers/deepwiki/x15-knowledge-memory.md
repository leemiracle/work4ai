<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Knowledge & Memory · fetched 2026-11-13 -->

# Knowledge & Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-pt_BR.md](README-pt_BR.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



This document covers MCP servers that provide persistent memory storage, knowledge management, and context retention capabilities for AI models. These servers enable AI assistants to maintain structured information across sessions using knowledge graphs, vector databases, and RAG (Retrieval-Augmented Generation) systems.

For information about database storage systems, see [Databases](#3.2.1). For search and retrieval capabilities, see [Search & Data Extraction](#3.5.2).

## Overview

Knowledge & Memory servers solve the fundamental challenge of maintaining context and information across AI conversations. Unlike stateless interactions, these servers provide:

- **Persistent Memory**: Store conversation history, user preferences, and learned information
- **Knowledge Graphs**: Structure relationships between entities for semantic understanding
- **Vector Search**: Enable semantic similarity matching for relevant context retrieval
- **RAG Systems**: Augment LLM responses with retrieved relevant documentation
- **Cross-Session Context**: Maintain continuity across multiple conversation sessions

Sources: [README.md:420-439]()

## System Architecture

```mermaid
graph TB
    subgraph "AI Client Layer"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        OtherClients["Other MCP Clients"]
    end
    
    subgraph "MCP Protocol"
        MCPInterface["MCP Interface<br/>Tools & Resources"]
    end
    
    subgraph "Memory Server Types"
        KnowledgeGraph["Knowledge Graph Servers<br/>server-memory<br/>MemoryMesh<br/>cognee"]
        VectorRAG["Vector/RAG Servers<br/>mcp-ragdocs<br/>ApeRAG<br/>graphlit-mcp-server"]
        PersistentMem["Persistent Memory<br/>mem0-mcp<br/>memory-mcp<br/>context-keeper"]
        DocProcessing["Document Processing<br/>mcp-zotero<br/>mcp-summarizer"]
    end
    
    subgraph "Storage Backends"
        GraphDB["Graph Databases<br/>Neo4j, Knowledge Graphs"]
        VectorDB["Vector Stores<br/>Pinecone, Chroma, Qdrant"]
        MongoDB["MongoDB<br/>JSON Documents"]
        CloudStorage["Cloud Storage<br/>S3, Google Drive"]
    end
    
    Claude --> MCPInterface
    Cursor --> MCPInterface
    OtherClients --> MCPInterface
    
    MCPInterface --> KnowledgeGraph
    MCPInterface --> VectorRAG
    MCPInterface --> PersistentMem
    MCPInterface --> DocProcessing
    
    KnowledgeGraph --> GraphDB
    VectorRAG --> VectorDB
    PersistentMem --> MongoDB
    DocProcessing --> CloudStorage
    DocProcessing --> VectorDB
```

**Memory Server Architecture**

This diagram shows the four primary categories of Knowledge & Memory servers: knowledge graph implementations for structured relationships, vector/RAG servers for semantic search, persistent memory systems for conversation storage, and document processing servers for content ingestion.

Sources: [README.md:420-439]()

## Memory Types and Implementations

### Knowledge Graph-Based Memory

Knowledge graph servers maintain structured entity-relationship models for semantic understanding:

**`@modelcontextprotocol/server-memory`**
- Official TypeScript implementation
- Graph-based long-term memory system
- Maintains entity relationships across sessions
- Location: `servers-archived/tree/main/src/memory`

**`MemoryMesh`** ([CheMiguel23/MemoryMesh]())
- Enhanced graph-based memory
- Specialized for AI role-playing scenarios
- Story generation with persistent character/world state
- TypeScript implementation

**`cognee`** ([topoteretes/cognee]())
- Memory manager for AI applications and agents
- Multiple graph store support (Neo4j, etc.)
- Multiple vector store support
- Data ingestion from 30+ sources
- Location: `cognee/tree/dev/cognee-mcp`

Sources: [README.md:421-424]()

### Vector Search and RAG Systems

Vector-based servers enable semantic similarity search and context augmentation:

```mermaid
graph LR
    subgraph "RAG Pipeline"
        Ingest["Document Ingestion"]
        Chunk["Text Chunking"]
        Embed["Embedding Generation"]
        Store["Vector Store"]
        Query["Query Processing"]
        Retrieve["Semantic Retrieval"]
        Augment["Context Augmentation"]
    end
    
    subgraph "RAG Servers"
        ApeRAG["ApeRAG<br/>Graph+Vector+FTS"]
        Graphlit["graphlit-mcp-server<br/>Multi-source ingestion"]
        RAGDocs["mcp-ragdocs<br/>Documentation search"]
        Ragie["ragie-mcp-server<br/>Knowledge base"]
    end
    
    Ingest --> Chunk
    Chunk --> Embed
    Embed --> Store
    Query --> Retrieve
    Store --> Retrieve
    Retrieve --> Augment
    
    ApeRAG -.Implements.-> Ingest
    ApeRAG -.Implements.-> Retrieve
    Graphlit -.Implements.-> Ingest
    RAGDocs -.Implements.-> Retrieve
    Ragie -.Implements.-> Retrieve
```

**RAG Pipeline and Server Implementations**

**`ApeRAG`** ([apecloud/ApeRAG]())
- Production-grade RAG platform
- Combines Graph RAG, vector search, and full-text search
- Python implementation (🐍)
- Supports both cloud (☁️) and local (🏠) deployment
- Best choice for custom Knowledge Graph construction

**`graphlit-mcp-server`** ([graphlit/graphlit-mcp-server]())
- Multi-source ingestion: Slack, Discord, websites, Google Drive, Linear, GitHub
- Centralized knowledge project management
- Search and retrieval within MCP clients (Cursor, Windsurf, Cline)
- TypeScript implementation

**`mcp-ragdocs`** ([@hannesrudolph/mcp-ragdocs]())
- Documentation-focused retrieval
- Vector search for relevant context
- Augments AI responses with documentation
- Python implementation (🐍), local deployment (🏠)

**`ragie-mcp-server`** ([@ragieai/mcp-server]())
- Integration with Ragie RAG knowledge base
- Connects to Google Drive, Notion, JIRA
- TypeScript implementation (📇), cloud service (☁️)

Sources: [README.md:427-431]()

### Persistent Conversation Memory

Servers that store and manage conversation history across sessions:

**`mem0-mcp`** ([@mem0ai/mem0-mcp]())
- Manages coding preferences and patterns
- Stores code implementations and best practices
- Semantic processing of technical documentation
- Optimized for IDEs (Cursor, Windsurf)
- Python implementation (🐍), local (🏠)

**`memory-mcp`** ([JamesANZ/memory-mcp]())
- MongoDB-backed memory storage
- Multi-LLM support with identification
- Tools: save, retrieve, add, clear memories
- Timestamp tracking
- TypeScript implementation (📇), local (🏠)

**`context-keeper`** ([redleaves/context-keeper]())
- LLM-driven intelligent context management
- Wide recall + precision ranking RAG architecture
- Multi-dimensional retrieval:
  - Vector similarity
  - Timeline-based
  - Knowledge graph traversal
- Short-term to long-term memory conversion
- Go implementation (🏎️)
- Full MCP protocol support (HTTP/WebSocket/SSE)
- Cross-platform (🍎 🪟 🐧)

**`cross-llm-mcp`** ([JamesANZ/cross-llm-mcp]())
- Cross-LLM communication and memory sharing
- Enables collaboration between different AI models
- Context sharing across conversations
- TypeScript implementation (📇), local (🏠)

Sources: [README.md:432-437]()

## Memory Architecture Patterns

```mermaid
graph TB
    subgraph "Short-Term Memory Pattern"
        STM_Input["User Input"]
        STM_Buffer["Conversation Buffer<br/>Recent messages"]
        STM_Working["Working Memory<br/>Active context"]
        STM_Response["LLM Response"]
        
        STM_Input --> STM_Buffer
        STM_Buffer --> STM_Working
        STM_Working --> STM_Response
    end
    
    subgraph "Long-Term Memory Pattern"
        LTM_Consolidate["Memory Consolidation"]
        LTM_Graph["Knowledge Graph<br/>Entity relationships"]
        LTM_Vector["Vector Store<br/>Semantic embeddings"]
        LTM_Retrieve["Retrieval Query"]
        
        STM_Buffer -.Consolidate.-> LTM_Consolidate
        LTM_Consolidate --> LTM_Graph
        LTM_Consolidate --> LTM_Vector
        LTM_Retrieve --> LTM_Graph
        LTM_Retrieve --> LTM_Vector
        LTM_Graph --> STM_Working
        LTM_Vector --> STM_Working
    end
    
    subgraph "Hybrid Memory Pattern"
        Hybrid["context-keeper<br/>Hybrid Architecture"]
        Timeline["Timeline Index"]
        Graph["Graph Index"]
        Vector["Vector Index"]
        SmartConvert["Short→Long Conversion"]
        
        Hybrid --> Timeline
        Hybrid --> Graph
        Hybrid --> Vector
        Timeline --> SmartConvert
        Graph --> SmartConvert
        Vector --> SmartConvert
    end
```

**Memory Storage and Retrieval Patterns**

Three primary architectural patterns exist in Knowledge & Memory servers:

1. **Short-Term Memory**: Maintains recent conversation context in a buffer (typically last N messages)
2. **Long-Term Memory**: Consolidates and stores information in knowledge graphs or vector databases for retrieval
3. **Hybrid Memory**: Combines multiple indexing strategies (timeline, graph, vector) with intelligent conversion between short-term and long-term storage

Sources: [README.md:432-437]()

## Document Processing and Ingestion

Several servers specialize in document processing and knowledge extraction:

| Server | Input Sources | Processing | Output Format | Language |
|--------|--------------|------------|---------------|----------|
| `mcp-zotero` | Zotero Cloud | Literature management | Structured metadata | 📇 TypeScript |
| `mcp-summarizer` | Text, PDF, EPUB, HTML | AI summarization | Summary text | Cloud (☁️) |
| `markmap-mcp-server` | Markdown | Mind map generation | PNG/JPG/SVG | 📇 TypeScript |
| `context7` | Code repositories | Documentation extraction | LLM-optimized docs | 📇 TypeScript |

**`mcp-zotero`** ([@kaliaboi/mcp-zotero]())
- Connector for literature collections on Zotero Cloud
- Enables LLM interaction with research papers
- Bibliography management
- TypeScript (📇), cloud service (☁️)

**`mcp-summarizer`** ([0xshellming/mcp-summarizer]())
- Multi-format AI summarization
- Supports: plain text, web pages, PDF, EPUB, HTML
- Cloud-based processing (☁️)

**`markmap-mcp-server`** ([jinzcdev/markmap-mcp-server]())
- Converts Markdown to interactive mind maps
- Based on the `markmap` library
- Export formats: PNG/JPG/SVG
- Browser preview, one-click Markdown copy
- Dynamic visualization
- TypeScript (📇), local (🏠)

**`context7`** ([@upstash/context7]())
- Up-to-date code documentation for LLMs
- Optimized for AI code editors
- TypeScript (📇), cloud service (☁️)

Sources: [README.md:425-434]()

## Storage Backend Integration

```mermaid
graph LR
    subgraph "Memory Servers"
        ServerMemory["server-memory"]
        MemoryMesh["MemoryMesh"]
        Cognee["cognee"]
        ApeRAG["ApeRAG"]
        MemoryMCP["memory-mcp"]
        ContextKeeper["context-keeper"]
    end
    
    subgraph "Graph Storage"
        Neo4j["Neo4j"]
        CustomGraph["Custom Graph DB"]
    end
    
    subgraph "Vector Storage"
        Pinecone["Pinecone"]
        Chroma["Chroma"]
        Qdrant["Qdrant"]
        CustomVector["Custom Vector DB"]
    end
    
    subgraph "Document Storage"
        MongoDB["MongoDB"]
        ElasticSearch["ElasticSearch<br/>Full-Text Search"]
    end
    
    ServerMemory --> CustomGraph
    MemoryMesh --> CustomGraph
    Cognee --> Neo4j
    Cognee --> Pinecone
    ApeRAG --> Neo4j
    ApeRAG --> Chroma
    ApeRAG --> ElasticSearch
    MemoryMCP --> MongoDB
    ContextKeeper --> CustomVector
    ContextKeeper --> CustomGraph
```

**Storage Backend Integration Patterns**

Memory servers integrate with various storage backends based on their memory model:

- **Knowledge Graph Servers** → Neo4j, custom graph databases
- **Vector/RAG Servers** → Pinecone, Chroma, Qdrant
- **Persistent Memory** → MongoDB (document store)
- **Hybrid Systems** → Multiple backends (e.g., ApeRAG uses Neo4j + vector + ElasticSearch)

Sources: [README.md:420-437]()

## Common Use Cases

### Code Context Management

Servers like `mem0-mcp` and `context7` specialize in maintaining coding context:

- Store frequently used code patterns
- Remember user's coding style preferences
- Retrieve relevant technical documentation
- Maintain best practices for specific frameworks

### Research and Documentation

Literature and documentation management with `mcp-zotero` and `mcp-ragdocs`:

- Academic paper organization
- Citation management
- Documentation search across multiple sources
- Relevant context retrieval for technical questions

### Conversational Memory

Long-running conversations with `memory-mcp` and `cross-llm-mcp`:

- User preference tracking
- Conversation history across sessions
- Cross-LLM context sharing
- Multi-user memory isolation

### Content Summarization

Processing and extracting key information with `mcp-summarizer`:

- Long document summarization
- Multi-format content processing (PDF, EPUB, HTML)
- Web page content extraction
- AI-generated summaries

### Knowledge Base Construction

Building production RAG systems with `ApeRAG` and `graphlit-mcp-server`:

- Multi-source data ingestion (Slack, Discord, GitHub, etc.)
- Hybrid search (graph + vector + full-text)
- Enterprise knowledge management
- Custom knowledge graph construction

Sources: [README.md:420-437]()

## Integration Patterns

### MCP Tool-Based Access

Memory servers expose tools through the MCP protocol for AI clients to invoke:

```
Tools exposed by memory servers:
- store_memory(content, metadata)
- retrieve_memory(query, filters)
- search_context(semantic_query)
- update_memory(memory_id, updates)
- clear_memory(scope)
```

### Resource-Based Access

Some servers expose knowledge as MCP resources that AI clients can read:

```
Resources exposed:
- memory://recent_conversations
- knowledge://graph/entities
- docs://search_results
- context://user_preferences
```

### Transport Protocol Support

Advanced servers like `context-keeper` support multiple MCP transports:

- **HTTP**: RESTful API access
- **WebSocket**: Real-time bidirectional communication
- **SSE (Server-Sent Events)**: Streaming updates

Sources: [README.md:432-437]()

## Implementation Languages

The Knowledge & Memory category demonstrates language diversity:

| Language | Count | Example Servers |
|----------|-------|----------------|
| TypeScript (📇) | 8 | `server-memory`, `MemoryMesh`, `graphlit-mcp-server` |
| Python (🐍) | 4 | `ApeRAG`, `mem0-mcp`, `mcp-ragdocs` |
| Go (🏎️) | 1 | `context-keeper` |

**Language Selection Considerations:**

- **TypeScript**: Preferred for official implementations and browser-based clients
- **Python**: Common for ML/AI-heavy workloads (embeddings, vector operations)
- **Go**: Used for high-performance, multi-protocol servers

Sources: [README.md:420-437]()

## Deployment Models

Memory servers support various deployment configurations:

### Local Deployment (🏠)

- Direct file system access
- Local database connections
- No network latency
- Privacy-preserving (data stays local)
- Examples: `mem0-mcp`, `memory-mcp`, `mcp-ragdocs`

### Cloud Deployment (☁️)

- Remote API access
- Scalable infrastructure
- Multi-user support
- Managed services
- Examples: `ragie-mcp-server`, `context7`, `mcp-summarizer`

### Hybrid Deployment (🏠 ☁️)

- Flexible configuration
- Local processing with cloud backup
- Mixed data sources
- Examples: `ApeRAG`, `context-keeper`, `cognee`

Sources: [README.md:420-437]()

## Performance Considerations

### Memory Consolidation

Efficient memory systems implement smart consolidation strategies:

1. **Threshold-based**: Move to long-term storage after N messages
2. **Importance-based**: Consolidate based on information importance scores
3. **Time-based**: Periodic consolidation on schedule
4. **Event-triggered**: Consolidate on specific events (end of task, user request)

### Retrieval Optimization

RAG and vector search servers optimize retrieval through:

- **Hybrid search**: Combine vector similarity with keyword matching
- **Reranking**: Apply precision ranking after wide recall
- **Caching**: Cache frequent queries and embeddings
- **Index partitioning**: Split large knowledge bases for faster search

### Scalability Patterns

Production servers like `ApeRAG` and `context-keeper` implement:

- **Horizontal scaling**: Distribute across multiple nodes
- **Read replicas**: Separate read and write operations
- **Asynchronous consolidation**: Background memory processing
- **Tiered storage**: Hot/warm/cold data separation

Sources: [README.md:427-434]()

---

