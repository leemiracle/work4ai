<!-- source: DeepWiki mcp.deepwiki.com · repo GaiZhenbiao/ChuanhuChatGPT · page 5 Knowledge Base and Agent System · fetched 2026-11-19 -->

# Knowledge Base and Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/index_func.py](modules/index_func.py)
- [modules/models/ChuanhuAgent.py](modules/models/ChuanhuAgent.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the knowledge base indexing system and AI agent capabilities that extend Chuanhu Chat beyond basic conversational interfaces. The system provides document processing, vector storage, retrieval-augmented generation (RAG), and autonomous tool-using agent functionality.

For basic model implementations and the chat interface, see [Model System](#4). For configuration of API keys and external service integration, see [Configuration and State Management](#6).

## System Overview

The knowledge base and agent system consists of two primary components:

1. **Document Processing and Indexing**: Handles file upload, text extraction, chunking, embedding generation, and vector storage for retrieval-augmented generation
2. **Agent Capabilities**: Provides autonomous tool-using functionality through the `ChuanhuAgent_Client` that can search the web, query knowledge bases, and interact with external APIs

```mermaid
graph TB
    subgraph "Document Processing Pipeline"
        UPLOAD["File Upload<br/>handle_file_upload()"]
        EXTRACT["Text Extraction<br/>get_documents()"]
        CHUNK["Text Splitting<br/>TokenTextSplitter"]
        EMBED["Embedding Generation<br/>OpenAIEmbeddings/HuggingFaceEmbeddings"]
        INDEX["Vector Storage<br/>FAISS.from_documents()"]
    end
    
    subgraph "Agent System Core"
        AGENT["ChuanhuAgent_Client<br/>BaseLLMModel implementation"]
        LLM["Language Model<br/>ChatOpenAI"]
        EXECUTOR["Agent Executor<br/>create_openai_tools_agent()"]
    end
    
    subgraph "Tool Integration Layer"
        SEARCH["Web Search<br/>DDGS/Google CSE"]
        KNOWLEDGE["Knowledge Base Query<br/>query_index()"]
        WEB["Web Browsing<br/>summary_url()/ask_url()"]
        EXTERNAL["External Tools<br/>arxiv/wikipedia/wolfram"]
    end
    
    subgraph "Storage Layer"
        CACHE["Index Cache<br/>./index/{hash}"]
        FAISS["FAISS Vector Store<br/>similarity search"]
        DOCS["Document Store<br/>metadata + content"]
    end
    
    UPLOAD --> EXTRACT
    EXTRACT --> CHUNK
    CHUNK --> EMBED
    EMBED --> INDEX
    INDEX --> CACHE
    INDEX --> FAISS
    FAISS --> DOCS
    
    AGENT --> LLM
    AGENT --> EXECUTOR
    EXECUTOR --> SEARCH
    EXECUTOR --> KNOWLEDGE
    EXECUTOR --> WEB
    EXECUTOR --> EXTERNAL
    
    KNOWLEDGE --> FAISS
    
    style AGENT fill:#f9f9f9
    style INDEX fill:#f0f8ff
    style EXECUTOR fill:#fff8dc
```

**Sources**: [modules/models/ChuanhuAgent.py:55-91](), [modules/index_func.py:106-165]()

## Document Processing and Indexing

### File Format Support and Text Extraction

The system supports multiple document formats through the `get_documents()` function, which handles text extraction and creates LangChain `Document` objects:

| File Type | Handler | Implementation |
|-----------|---------|----------------|
| PDF | PyPDF2/Advanced Parser | [modules/index_func.py:27-41]() |
| DOCX | UnstructuredWordDocumentLoader | [modules/index_func.py:42-48]() |
| PPTX | UnstructuredPowerPointLoader | [modules/index_func.py:49-55]() |
| EPUB | UnstructuredEPubLoader | [modules/index_func.py:56-61]() |
| XLSX | Custom Excel Parser | [modules/index_func.py:62-69]() |
| Text Files | TextLoader | [modules/index_func.py:87-92]() |

Each document is processed with a `TokenTextSplitter` configured with `chunk_size=500` and `chunk_overlap=30` to create manageable text chunks for embedding generation.

```mermaid
graph LR
    subgraph "File Processing Flow"
        FILE["File Upload<br/>gradio.File"]
        TYPE["File Type Detection<br/>os.path.splitext()"]
        LOADER["Document Loader<br/>format-specific"]
        SPLIT["Text Splitting<br/>TokenTextSplitter"]
        DOC["Document Objects<br/>page_content + metadata"]
    end
    
    FILE --> TYPE
    TYPE --> LOADER
    LOADER --> SPLIT
    SPLIT --> DOC
    
    subgraph "Loaders"
        PDF["PyPDF2.PdfReader<br/>parse_pdf()"]
        WORD["UnstructuredWordDocumentLoader"]
        PPT["UnstructuredPowerPointLoader"] 
        EXCEL["excel_to_string()"]
        TEXT["TextLoader"]
    end
    
    TYPE --> PDF
    TYPE --> WORD
    TYPE --> PPT
    TYPE --> EXCEL
    TYPE --> TEXT
```

**Sources**: [modules/index_func.py:11-103]()

### Vector Store Construction and Caching

The `construct_index()` function creates FAISS vector stores with embedding-based similarity search. The system supports both local and cloud-based embeddings:

- **Local Embeddings**: HuggingFace `sentence-transformers/distiluse-base-multilingual-cased-v2`
- **OpenAI Embeddings**: `text-embedding-3-large` model
- **Azure Embeddings**: Configurable deployment with Azure OpenAI

Index caching is implemented using file-based hashing with `get_file_hash()` to avoid reprocessing identical document sets. Cached indexes are stored in `./index/{hash}` directories.

```mermaid
graph TB
    subgraph "Index Construction Pipeline"
        HASH["get_file_hash(file_src)<br/>Generate cache key"]
        CACHE_CHECK["Cache Check<br/>os.path.exists(index_path)"]
        LOAD_CACHE["Load Cached Index<br/>FAISS.load_local()"]
        BUILD_NEW["Build New Index<br/>FAISS.from_documents()"]
        SAVE_CACHE["Save to Cache<br/>index.save_local()"]
    end
    
    subgraph "Embedding Selection"
        LOCAL_FLAG["local_embedding<br/>config flag"]
        HUGGING["HuggingFaceEmbeddings<br/>distiluse-base-multilingual"]
        OPENAI["OpenAIEmbeddings<br/>text-embedding-3-large"]
        AZURE["AzureOpenAIEmbeddings<br/>configurable deployment"]
    end
    
    HASH --> CACHE_CHECK
    CACHE_CHECK -->|exists| LOAD_CACHE
    CACHE_CHECK -->|missing| BUILD_NEW
    BUILD_NEW --> SAVE_CACHE
    
    LOCAL_FLAG -->|true| HUGGING
    LOCAL_FLAG -->|false| OPENAI
    LOCAL_FLAG -->|false| AZURE
    
    HUGGING --> BUILD_NEW
    OPENAI --> BUILD_NEW
    AZURE --> BUILD_NEW
```

**Sources**: [modules/index_func.py:106-165](), [modules/config.py:local_embedding]()

## Agent System Architecture

### ChuanhuAgent_Client Implementation

The `ChuanhuAgent_Client` class extends `BaseLLMModel` to provide autonomous agent capabilities using the LangChain framework. It combines language model reasoning with external tool access:

```mermaid
graph TB
    subgraph "ChuanhuAgent_Client Structure"
        BASE["BaseLLMModel<br/>inheritance"]
        INIT["__init__()<br/>tool initialization"]
        STREAM["get_answer_stream_iter()<br/>streaming responses"]
        BATCH["get_answer_at_once()<br/>batch processing"]
        UPLOAD["handle_file_upload()<br/>knowledge base integration"]
    end
    
    subgraph "Core Components"
        LLM["ChatOpenAI<br/>gpt-3.5-turbo/gpt-4-turbo"]
        CHEAP["Cheap LLM<br/>gpt-3.5-turbo for summaries"]
        SPLITTER["TokenTextSplitter<br/>chunk_size=500"]
        SUMMARIZER["Summarize Chain<br/>map_reduce pattern"]
    end
    
    subgraph "Agent Execution"
        PROMPT["ChatPromptTemplate<br/>system + history + tools"]
        AGENT_FUNC["create_openai_tools_agent()"]
        EXECUTOR["AgentExecutor<br/>tool orchestration"]
        CALLBACK["ChuanhuCallbackHandler<br/>streaming callback"]
    end
    
    BASE --> INIT
    INIT --> LLM
    INIT --> CHEAP
    INIT --> SPLITTER
    INIT --> SUMMARIZER
    
    STREAM --> PROMPT
    PROMPT --> AGENT_FUNC
    AGENT_FUNC --> EXECUTOR
    EXECUTOR --> CALLBACK
    
    style BASE fill:#f9f9f9
    style EXECUTOR fill:#fff8dc
```

**Sources**: [modules/models/ChuanhuAgent.py:55-91](), [modules/models/ChuanhuAgent.py:242-314]()

### Tool Integration System

The agent system dynamically loads tools based on available API keys and configuration. Tools are implemented as LangChain `Tool` objects with structured input schemas:

| Tool Category | Implementation | Condition |
|---------------|----------------|-----------|
| Web Search | DuckDuckGo/Google CSE | Always available/API key required |
| Knowledge Base | FAISS Query | When documents uploaded |
| Web Browsing | BeautifulSoup + Summarization | Always available |
| External APIs | LangChain tool loaders | API key dependent |

```mermaid
graph TB
    subgraph "Tool Loading Logic"
        CHECK_KEYS["Environment Check<br/>API key validation"]
        LOAD_STANDARD["load_tools()<br/>llm-math, arxiv, wikipedia"]
        ADD_SEARCH["Add Search Tool<br/>DDGS or Google CSE"]
        ADD_BROWSE["Add Browsing Tools<br/>summary_url, ask_url"]
        ADD_KB["Add Knowledge Base<br/>query_index (conditional)"]
    end
    
    subgraph "Search Tools"
        GOOGLE_CSE["google-search-results-json<br/>GOOGLE_CSE_ID + GOOGLE_API_KEY"]
        DDGS["ddg_search_json<br/>DDGS() fallback"]
        SERPAPI["serpapi<br/>SERPAPI_API_KEY"]
    end
    
    subgraph "External Service Tools"
        WOLFRAM["wolfram-alpha<br/>WOLFRAM_ALPHA_APPID"]
        ARXIV["arxiv<br/>paper search"]
        WIKIPEDIA["wikipedia<br/>knowledge lookup"]
        MATH["llm-math<br/>calculation tool"]
    end
    
    subgraph "Custom Tools"
        WEB_SUMMARY["summary_webpage<br/>WebBrowsingInput schema"]
        WEB_ASK["ask_webpage<br/>WebAskingInput schema"]
        KB_QUERY["query_knowledge_base<br/>KnowledgeBaseQueryInput schema"]
    end
    
    CHECK_KEYS --> LOAD_STANDARD
    CHECK_KEYS --> ADD_SEARCH
    LOAD_STANDARD --> ADD_BROWSE
    ADD_BROWSE --> ADD_KB
    
    CHECK_KEYS --> GOOGLE_CSE
    CHECK_KEYS --> DDGS
    CHECK_KEYS --> SERPAPI
    CHECK_KEYS --> WOLFRAM
    
    ADD_SEARCH --> GOOGLE_CSE
    ADD_SEARCH --> DDGS
    LOAD_STANDARD --> ARXIV
    LOAD_STANDARD --> WIKIPEDIA
    LOAD_STANDARD --> MATH
    
    ADD_BROWSE --> WEB_SUMMARY
    ADD_BROWSE --> WEB_ASK
    ADD_KB --> KB_QUERY
```

**Sources**: [modules/models/ChuanhuAgent.py:91-139](), [modules/models/ChuanhuAgent.py:275-284]()

### Web Browsing and Content Analysis

The agent provides sophisticated web content processing through two specialized tools:

1. **Web Summarization** (`summary_url`): Fetches webpage content and generates concise summaries
2. **Web Q&A** (`ask_url`): Creates temporary vector stores from webpage content to answer specific questions

```mermaid
sequenceDiagram
    participant Agent as "AgentExecutor"
    participant Tool as "Web Tool"
    participant Fetch as "fetch_url_content()"
    participant Parse as "BeautifulSoup"
    participant LLM as "Summarize Chain"
    participant Vector as "FAISS (temporary)"
    
    Agent->>Tool: summary_url(url)
    Tool->>Fetch: GET request
    Fetch->>Parse: HTML parsing
    Parse->>Tool: extracted text
    Tool->>LLM: summarize_chain()
    LLM->>Tool: summary text
    Tool->>Agent: formatted summary
    
    Agent->>Tool: ask_url(url, question)
    Tool->>Fetch: GET request
    Fetch->>Parse: HTML parsing
    Parse->>Tool: extracted text
    Tool->>Vector: create temporary FAISS
    Vector->>Tool: similarity search
    Tool->>LLM: QA with context
    LLM->>Tool: answer
    Tool->>Agent: formatted answer
```

**Sources**: [modules/models/ChuanhuAgent.py:191-228]()

### Knowledge Base Integration

When documents are uploaded via `handle_file_upload()`, the agent dynamically adds a knowledge base query tool to its available toolset. This tool uses vector similarity search to retrieve relevant document chunks:

```python
# Tool creation in thread_func()
tools.append(
    Tool.from_function(
        func=self.query_index,
        name="query_knowledge_base", 
        description=f"useful when you need to know about: {self.index_summary}",
        args_schema=KnowledgeBaseQueryInput,
    )
)
```

The `query_index()` method implements semantic search with configurable retrieval parameters and adds source citations to retrieved content.

**Sources**: [modules/models/ChuanhuAgent.py:150-161](), [modules/models/ChuanhuAgent.py:171-182](), [modules/models/ChuanhuAgent.py:275-284]()

## Streaming and Execution Flow

The agent system supports both streaming and batch execution modes. Streaming is implemented through a callback-based architecture that enables real-time response generation:

```mermaid
graph LR
    subgraph "Streaming Execution Flow"
        INPUT["User Input<br/>self.history[-1]"]
        THREAD["Thread Function<br/>thread_func()"]
        CALLBACK["CallbackToIterator<br/>it.callback()"]
        ITERATOR["Response Iterator<br/>yield partial_text"]
    end
    
    subgraph "Agent Execution Context"
        MESSAGES["Message History<br/>HumanMessage/AIMessage"]
        INVOKE["agent_executor.invoke()<br/>input + chat_history"]
        OUTPUT["Agent Output<br/>{'output': reply}"]
        MANAGER["BaseCallbackManager<br/>ChuanhuCallbackHandler"]
    end
    
    INPUT --> THREAD
    THREAD --> MESSAGES
    MESSAGES --> INVOKE
    INVOKE --> OUTPUT
    OUTPUT --> CALLBACK
    CALLBACK --> ITERATOR
    
    MANAGER --> CALLBACK
    THREAD --> MANAGER
```

**Sources**: [modules/models/ChuanhuAgent.py:242-314]()

## Dependencies and External Integrations

The knowledge base and agent system relies on several key dependencies for functionality:

| Component | Dependencies | Purpose |
|-----------|-------------|---------|
| Vector Store | `faiss-cpu==1.7.4` | Similarity search and indexing |
| Agent Framework | `langchain==0.1.14`, `langchain_community` | Tool orchestration and chains |
| Document Processing | `PyPDF2`, `python-docx`, `unstructured` | Multi-format text extraction |
| Web Search | `duckduckgo-search>=5.3.0`, `google-search-results` | Real-time information retrieval |
| External APIs | `arxiv`, `wikipedia`, `wolframalpha` | Specialized knowledge sources |
| Embeddings | `sentence-transformers` (local), OpenAI API | Text vectorization |

**Sources**: [requirements.txt:12-46]()

---

