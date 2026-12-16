<!-- source: DeepWiki mcp.deepwiki.com · repo chatboxai/chatbox · page 7 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/i18n/locales/de/translation.json](src/renderer/i18n/locales/de/translation.json)
- [src/renderer/i18n/locales/en/translation.json](src/renderer/i18n/locales/en/translation.json)
- [src/renderer/i18n/locales/fr/translation.json](src/renderer/i18n/locales/fr/translation.json)
- [src/renderer/i18n/locales/ja/translation.json](src/renderer/i18n/locales/ja/translation.json)
- [src/renderer/i18n/locales/ko/translation.json](src/renderer/i18n/locales/ko/translation.json)
- [src/renderer/i18n/locales/ru/translation.json](src/renderer/i18n/locales/ru/translation.json)
- [src/renderer/i18n/locales/zh-Hans/translation.json](src/renderer/i18n/locales/zh-Hans/translation.json)
- [src/renderer/i18n/locales/zh-Hant/translation.json](src/renderer/i18n/locales/zh-Hant/translation.json)

</details>



Chatbox provides advanced capabilities that extend core chat functionality, including document-based knowledge retrieval (RAG), external tool integration via MCP, web search, file processing, custom AI personas, team sharing, and image generation. These features transform Chatbox from a simple chat interface into a comprehensive AI productivity platform.

For basic chat functionality, see [Session and Message Management](#6). For AI provider configuration, see [AI Model Integration](#4).

## Knowledge Base System

The Knowledge Base feature implements Retrieval-Augmented Generation (RAG), allowing AI models to answer questions based on your documents. Documents are processed into chunks, embedded into vectors, and semantically searched during conversations.

### Knowledge Base Architecture

```mermaid
graph TB
    subgraph "Document Ingestion"
        UPLOAD["File Upload<br/>PDF, DOC, TXT, Code"]
        PARSE["Document Parsing<br/>extractText()"]
        CHUNK["Text Chunking<br/>split by token limit"]
    end
    
    subgraph "Vector Storage"
        EMBED["Embedding Generation<br/>text-embedding models"]
        VECTORDB["Vector Database<br/>libsql storage"]
        METADATA["File Metadata<br/>KnowledgeBaseFile"]
    end
    
    subgraph "Query Processing"
        USER_QUERY["User Message"]
        SEMANTIC_SEARCH["Semantic Search<br/>vector similarity"]
        RERANK["Reranking<br/>rerank models"]
        RESULTS["KnowledgeBaseSearchResult[]"]
    end
    
    subgraph "Context Injection"
        CONTEXT_BUILD["constructMessagesWithKnowledgeBaseResults()"]
        PROMPT_ENHANCEMENT["Add relevant chunks to context"]
        MODEL_CALL["AI Model Generation"]
    end
    
    UPLOAD --> PARSE
    PARSE --> CHUNK
    CHUNK --> EMBED
    EMBED --> VECTORDB
    VECTORDB --> METADATA
    
    USER_QUERY --> SEMANTIC_SEARCH
    SEMANTIC_SEARCH --> VECTORDB
    VECTORDB --> RERANK
    RERANK --> RESULTS
    
    RESULTS --> CONTEXT_BUILD
    CONTEXT_BUILD --> PROMPT_ENHANCEMENT
    PROMPT_ENHANCEMENT --> MODEL_CALL
```

Sources: [src/renderer/i18n/locales/en/translation.json:12-12](), [src/renderer/i18n/locales/en/translation.json:111-115]()

### Knowledge Base Data Structures

| Entity | Description |
|--------|-------------|
| `KnowledgeBase` | Knowledge base configuration including `embeddingModel` and `rerankModel`. |
| `KnowledgeBaseFile` | Tracked document metadata including `filename`, `filepath`, and `status`. |
| `KnowledgeBaseSearchResult` | Search result containing `text` and relevance `score`. |

Sources: [src/renderer/i18n/locales/en/translation.json:111-125]()

### Model Configuration

Knowledge bases require specialized model types for processing:

1. **Embedding Model**: Converts text to vectors for semantic search.
2. **Rerank Model**: Re-scores search results for better relevance.
3. **Vision Model**: Processes images and PDF layouts in documents via OCR.

Default models are automatically configured for Chatbox AI users. Custom providers must specify compatible models in their settings.

Sources: [src/renderer/i18n/locales/en/translation.json:93-94](), [src/renderer/i18n/locales/en/translation.json:344-346]()

For details, see [Knowledge Base System](#7.1).

## MCP Server Integration

Chatbox implements the Model Context Protocol (MCP), enabling AI models to access external tools and data sources through standardized interfaces. MCP servers can be local command-line tools (stdio transport) or remote HTTP/SSE services.

### MCP Architecture

```mermaid
graph TB
    subgraph "Chatbox Client"
        MCP_UI["MCP Settings UI"]
        MCP_STATUS["useMCPServerStatus"]
        MCP_CTRL["mcpController"]
    end
    
    subgraph "Server Management"
        BUILTIN_MCP["BUILTIN_MCP_SERVERS"]
        CUSTOM_MCP["Custom Server Configs"]
        MCP_INST["MCPServer Instances"]
    end
    
    subgraph "Transport Layer"
        STDIO_TRANS["stdio transport<br/>(Local Binary)"]
        HTTP_TRANS["http transport<br/>(Remote URL)"]
    end
    
    MCP_UI --> MCP_STATUS
    MCP_STATUS --> MCP_CTRL
    MCP_CTRL --> MCP_INST
    MCP_INST --> STDIO_TRANS
    MCP_INST --> HTTP_TRANS
```

Sources: [src/renderer/i18n/locales/en/translation.json:10-10](), [src/renderer/i18n/locales/en/translation.json:38-46]()

For details, see [MCP Server Integration](#7.2).

## Web Search and Browsing

Chatbox provides real-time internet access for AI models through integrated web search capabilities. The system supports multiple search providers and automatically determines when to search based on user queries or explicit tool calls.

### Search Flow Architecture

```mermaid
graph TB
    subgraph "User Interaction"
        MSG_INPUT["User Message"]
        BROWSE_SET["webBrowsing Setting"]
    end
    
    subgraph "Search Logic"
        TOOL_CHECK["isSupportToolUse()"]
        SEARCH_TOOL["websearchToolSet"]
        PROMPT_FALLBACK["searchByPromptEngineering()"]
    end
    
    subgraph "Execution"
        SEARCH_PROV["Web Search Provider"]
        TAVILY_API["Tavily"]
        BING_API["Bing"]
        GOOGLE_API["Google"]
    end
    
    MSG_INPUT --> BROWSE_SET
    BROWSE_SET --> TOOL_CHECK
    TOOL_CHECK -->|"Native"| SEARCH_TOOL
    TOOL_CHECK -->|"Fallback"| PROMPT_FALLBACK
    
    SEARCH_TOOL --> SEARCH_PROV
    PROMPT_FALLBACK --> SEARCH_PROV
    SEARCH_PROV --> TAVILY_API
    SEARCH_PROV --> BING_API
    SEARCH_PROV --> GOOGLE_API
```

Sources: [src/renderer/i18n/locales/en/translation.json:813-817](), [src/renderer/i18n/locales/en/translation.json:843-845]()

For details, see [Web Search and Browsing](#7.3).

## File and Media Handling

Chatbox supports attaching files and links to messages. Files are processed into text and injected into message context for models without native file support. Large files are handled via specialized tools like `read_file` and `search_file_content`.

### File Processing Strategy

| File Type | Handling Method |
|-----------|-----------------|
| Text/Code | Inline injection or `readFileTool` for large files. |
| Images | Native Vision or `imageOCR` processing. |
| PDFs | Text extraction or Vision-based parsing. |

Sources: [src/renderer/i18n/locales/en/translation.json:5-9](), [src/renderer/i18n/locales/en/translation.json:49-51]()

For details, see [File and Media Handling](#7.4).

## AI Copilots System

The Copilots feature allows users to create, configure, and use custom AI personas. These personas can have specialized system prompts, model configurations, and skills (tools).

For details, see [AI Copilots System](#7.5).

## Team Collaboration and Sharing

Chatbox provides team sharing capabilities that allow organizations to share AI resources without exposing API keys to individual team members via a specialized proxy server or license management system.

For details, see [Team Collaboration and Sharing](#7.6).

## Image Generation

Chatbox integrates with image generation models like DALL-E-3 to provide image generation workflows directly within the chat interface, supporting reference images and prompt-based generation.

### Image Generation Flow

```mermaid
graph LR
    P_INPUT["User Prompt"]
    S_TYPE["SessionType: 'picture'"]
    GEN_ACTION["generateImage()"]
    UI_LOAD["createLoadingPictures()"]
    
    P_INPUT --> S_TYPE
    S_TYPE --> GEN_ACTION
    GEN_ACTION --> UI_LOAD
```

Sources: [src/renderer/i18n/locales/en/translation.json:20-24](), [src/renderer/i18n/locales/en/translation.json:312-315]()

For details, see [Image Generation](#7.7).

---

