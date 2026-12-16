<!-- source: DeepWiki mcp.deepwiki.com · repo netease-youdao/QAnything · page 7 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive reference for the QAnything REST API endpoints, their parameters, and response formats. The QAnything API allows you to programmatically manage knowledge bases, upload documents, perform question-answering operations, and configure custom bots.

## API Overview

The QAnything API is a RESTful web service that uses HTTP requests to access and manipulate data. All API endpoints use the same base URL and follow a standard response format.

```mermaid
graph TD
    User["External Client"] -->|HTTP Request| API["QAnything API Endpoints"]
    
    subgraph "API Endpoints"
        KBManagement["Knowledge Base Management<br/>/api/local_doc_qa/..."]
        DocManagement["Document Management<br/>/api/local_doc_qa/..."]
        QAInterface["Question Answering<br/>/api/local_doc_qa/local_doc_chat"]
        BotManagement["Bot Management<br/>/api/local_doc_qa/..."]
        Utilities["Utilities<br/>/api/local_doc_qa/..."]
    end
    
    API --> KBManagement
    API --> DocManagement
    API --> QAInterface
    API --> BotManagement
    API --> Utilities
    
    KBManagement -->|Handled by| Handler["handler.py"]
    DocManagement -->|Handled by| Handler
    QAInterface -->|Handled by| Handler
    BotManagement -->|Handled by| Handler
    Utilities -->|Handled by| Handler
    
    Handler -->|Uses| LocalDocQA["LocalDocQA Core"]
    
    style API fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: [qanything_kernel/qanything_server/sanic_api.py:72-100](), [qanything_kernel/qanything_server/handler.py:64-100]()

## Base URL and Response Format

**Base URL**: `http://{your_host}:8777/api/`

**Standard Response Format**:
```json
{
  "code": 200,           // Status code (200 for success, other for errors)
  "msg": "success",      // Status message
  "data": { ... }        // Response data (varies by endpoint)
}
```

## Common Parameters

Most API endpoints require the following parameters:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | Unique identifier for the user | String | Yes |
| `user_info` | Additional user information (typically a numeric ID) | String | No |
| `kb_id` | Knowledge base identifier | String | Required for most endpoints |

**Note**: To use the Web UI with the API, set `user_id` to "zzp" for compatibility.

## Knowledge Base Management API

### Create Knowledge Base

**Endpoint**: `POST /api/local_doc_qa/new_knowledge_base`

Creates a new knowledge base for storing and retrieving documents.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_name` | Name for the new knowledge base | String | Yes |
| `kb_id` | Custom KB identifier (generated if not provided) | String | No |
| `quick` | Whether this is a quick-start KB | Boolean | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success create knowledge base KBd728811ed16b46f9a2946e28dd5c9939",
  "data": {
    "kb_id": "KB4c50de98d6b548af9aa0bc5e10b2e3a7",
    "kb_name": "kb_test",
    "timestamp": "202401251057"
  }
}
```

Sources: [qanything_kernel/qanything_server/handler.py:64-94]()

### List Knowledge Bases

**Endpoint**: `POST /api/local_doc_qa/list_knowledge_base`

Retrieves a list of all knowledge bases owned by the user.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |

**Response Example**:
```json
{
  "code": 200,
  "data": [
    {
      "kb_id": "KB4c50de98d6b548af9aa0bc5e10b2e3a7",
      "kb_name": "kb_test"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:368-383]()

### Delete Knowledge Base

**Endpoint**: `POST /api/local_doc_qa/delete_knowledge_base`

Deletes one or more knowledge bases and all associated files.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_ids` | Array of knowledge base IDs to delete | Array | Yes |

**Response Example**:
```json
{
  "code": 200,
  "msg": "Knowledge Base ['KB4c50de98d6b548af9aa0bc5e10b2e3a7'] delete success"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:456-499]()

### Rename Knowledge Base

**Endpoint**: `POST /api/local_doc_qa/rename_knowledge_base`

Renames an existing knowledge base.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `new_kb_name` | New name for the knowledge base | String | Yes |

**Response Example**:
```json
{
  "code": 200,
  "msg": "Knowledge Base KB4c50de98d6b548af9aa0bc5e10b2e3a7 rename success"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:502-519]()

## Document Management API

### Upload Files

**Endpoint**: `POST /api/local_doc_qa/upload_files`

Uploads one or more files to a knowledge base.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `files` | Files to upload | Form-data files | Yes |
| `mode` | Upload mode ("soft" or "strong") | String | No |
| `chunk_size` | Size of text chunks for processing | Integer | No |
| `use_local_file` | Whether to use local files | String | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success，后台正在飞速上传文件，请耐心等待",
  "data": [
    {
      "file_id": "f1234567890abcdef",
      "file_name": "example.pdf",
      "status": "gray",
      "bytes": 1024,
      "timestamp": "202401251057",
      "estimated_chars": 5000
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:181-276]()

### Upload Web Links

**Endpoint**: `POST /api/local_doc_qa/upload_weblink`

Uploads web pages by URL to a knowledge base.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `url` | Single URL to upload | String | Conditional |
| `urls` | Array of URLs to upload | Array | Conditional |
| `title` | Title for the URL (when using `url`) | String | No |
| `titles` | Array of titles (when using `urls`) | Array | No |
| `mode` | Upload mode ("soft" or "strong") | String | No |
| `chunk_size` | Size of text chunks for processing | Integer | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success，后台正在飞速上传文件，请耐心等待",
  "data": [
    {
      "file_id": "f1234567890abcdef",
      "file_name": "example.web",
      "file_url": "https://example.com",
      "status": "gray",
      "bytes": 0,
      "timestamp": "202401251057"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:98-178]()

### List Files

**Endpoint**: `POST /api/local_doc_qa/list_files`

Lists files in a knowledge base with pagination support.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `file_id` | Optional file ID to filter results | String | No |
| `page_id` | Page number (default: 1) | Integer | No |
| `page_limit` | Files per page (default: 10) | Integer | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total_page": 1,
    "total": 1,
    "status_count": {
      "gray": 0,
      "yellow": 0,
      "green": 1,
      "red": 0
    },
    "details": [
      {
        "file_id": "f1234567890abcdef",
        "file_name": "example.pdf",
        "status": "green",
        "bytes": 1024,
        "content_length": 5000,
        "timestamp": "202401251057",
        "file_location": "/path/to/file",
        "file_url": "",
        "chunks_number": 10,
        "msg": "success"
      }
    ],
    "page_id": 1,
    "page_limit": 10
  }
}
```

Sources: [qanything_kernel/qanything_server/handler.py:387-453]()

### Delete Files

**Endpoint**: `POST /api/local_doc_qa/delete_files`

Deletes specified files from a knowledge base.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `file_ids` | Array of file IDs to delete | Array | Yes |

**Response Example**:
```json
{
  "code": 200,
  "msg": "documents ['f1234567890abcdef'] delete success"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:523-570]()

## Question Answering API

### Ask Question

**Endpoint**: `POST /api/local_doc_qa/local_doc_chat`

Asks a question against one or more knowledge bases and returns an answer.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_ids` | Array of knowledge base IDs | Array | Conditional |
| `bot_id` | Bot ID (if using a bot) | String | Conditional |
| `question` | Question to ask | String | Yes |
| `streaming` | Whether to return streaming response | Boolean | No |
| `history` | Previous conversation history | Array | No |
| `custom_prompt` | Custom prompt template | String | No |
| `rerank` | Whether to use reranking | Boolean | No |
| `only_need_search_results` | Return only search results | Boolean | No |
| `need_web_search` | Include web search results | Boolean | No |
| `hybrid_search` | Use hybrid search (vector + keyword) | Boolean | No |
| `api_base` | LLM API base URL | String | No |
| `api_key` | LLM API key | String | No |
| `api_context_length` | LLM context length | Integer | No |
| `top_p` | LLM sampling parameter | Float | No |
| `temperature` | LLM temperature | Float | No |
| `top_k` | Number of retrieved documents | Integer | No |
| `model` | LLM model name | String | No |
| `max_token` | Maximum response tokens | Integer | No |
| `chunk_size` | Size of text chunks | Integer | No |

**Response Example (Non-streaming)**:
```json
{
  "code": 200,
  "data": {
    "response": "Based on the provided information, QAnything is a local knowledge base question-answering system...",
    "history": [["What is QAnything?", "Based on the provided information..."]],
    "source_documents": [
      {
        "file_id": "f1234567890abcdef",
        "file_name": "README.md",
        "content": "QAnything is a local knowledge base question-answering system...",
        "retrieval_query": "What is QAnything?",
        "score": "0.95",
        "doc_id": "d1234567890abcdef",
        "headers": {"title": "What is QAnything?"}
      }
    ]
  }
}
```

**Streaming Response Format**:
```
data: {"answer": "Based on "}
data: {"answer": "the provided "}
data: {"answer": "information, "}
...
data: [DONE]
```

Sources: [qanything_kernel/qanything_server/handler.py:644-932](), [qanything_kernel/core/local_doc_qa.py:418-759]()

## Bot Management API

### Create Bot

**Endpoint**: `POST /api/local_doc_qa/new_bot`

Creates a custom bot with specific knowledge bases and configurations.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `bot_name` | Name for the bot | String | Yes |
| `description` | Bot description | String | No |
| `image` | Bot image (base64 or URL) | String | No |
| `prompt` | Custom prompt template | String | No |
| `welcome` | Welcome message | String | No |
| `kb_ids` | Knowledge bases for the bot | Array | Yes |
| `llm_setting` | LLM configuration (JSON) | String | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "bot_id": "BOT_12345abcde",
    "bot_name": "QAnything Assistant",
    "description": "A bot that answers questions about QAnything",
    "image": "",
    "prompt": "You are an AI assistant...",
    "welcome": "Hello! How can I help you?",
    "kb_ids_str": "KB123456,KB789012",
    "llm_setting": "{\"model\":\"gpt-4o-mini\",\"temperature\":0.5}"
  }
}
```

Sources: [qanything_kernel/configs/model_config.py:227-234](), [qanything_kernel/qanything_server/handler.py:80-100]()

### Get Bot Info

**Endpoint**: `POST /api/local_doc_qa/get_bot_info`

Retrieves information about bots.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `bot_id` | Bot ID (if omitted, returns all bots) | String | No |

**Response Example**:
```json
{
  "code": 200,
  "data": [
    {
      "bot_id": "BOT_12345abcde",
      "bot_name": "QAnything Assistant",
      "description": "A bot that answers questions about QAnything",
      "image": "",
      "prompt": "You are an AI assistant...",
      "welcome": "Hello! How can I help you?",
      "kb_ids_str": "KB123456,KB789012",
      "llm_setting": "{\"model\":\"gpt-4o-mini\",\"temperature\":0.5}"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:98-99]()

### Update Bot

**Endpoint**: `POST /api/local_doc_qa/update_bot`

Updates an existing bot's configuration.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `bot_id` | Bot ID to update | String | Yes |
| `bot_name` | New name for the bot | String | No |
| `description` | New description | String | No |
| `image` | New image | String | No |
| `prompt` | New prompt template | String | No |
| `welcome` | New welcome message | String | No |
| `kb_ids` | New knowledge base IDs | Array | No |
| `llm_setting` | New LLM settings | String | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "bot_id": "BOT_12345abcde",
    "bot_name": "Updated QAnything Assistant",
    "description": "An updated bot",
    "image": "",
    "prompt": "You are an updated AI assistant...",
    "welcome": "Hello! How can I help you today?",
    "kb_ids_str": "KB123456,KB789012,KB345678",
    "llm_setting": "{\"model\":\"gpt-4o\",\"temperature\":0.7}"
  }
}
```

Sources: [qanything_kernel/qanything_server/handler.py:97-98]()

### Delete Bot

**Endpoint**: `POST /api/local_doc_qa/delete_bot`

Deletes a bot.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `bot_id` | Bot ID to delete | String | Yes |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success delete bot BOT_12345abcde"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:96-97]()

## FAQ Management API

### Upload FAQs

**Endpoint**: `POST /api/local_doc_qa/upload_faqs`

Uploads frequently asked questions and answers to a knowledge base.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `faqs` | Array of FAQ objects | Array | Conditional |
| `files` | Excel files with FAQs | Form-data files | Conditional |
| `chunk_size` | Size of text chunks | Integer | No |

**FAQ Object Format**:
```json
{
  "question": "What is QAnything?",
  "answer": "QAnything is a question-answering system..."
}
```

**Response Example**:
```json
{
  "code": 200,
  "msg": "success，后台正在飞速上传文件，请耐心等待",
  "data": [
    {
      "file_id": "f1234567890abcdef",
      "file_name": "FAQ_What_is_QAnything.faq",
      "status": "gray",
      "length": 100,
      "timestamp": "202401251057"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:279-365]()

## Utility Endpoints

### Get Rerank Results

**Endpoint**: `POST /api/local_doc_qa/get_rerank_results`

Reranks documents based on relevance to a query.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `query` | Query to rerank against | String | Yes |
| `doc_ids` | Document IDs to rerank | Array | Conditional |
| `doc_strs` | Document strings to rerank | Array | Conditional |

**Response Example**:
```json
{
  "code": 200,
  "data": [
    {
      "doc_id": "d1234567890abcdef",
      "content": "Document content...",
      "score": 0.95,
      "metadata": {
        "file_id": "f1234567890abcdef",
        "file_name": "example.pdf"
      }
    }
  ]
}
```

Sources: [qanything_kernel/core/local_doc_qa.py:229-273]()

### Update Chunks

**Endpoint**: `POST /api/local_doc_qa/update_chunks`

Updates the content of a document chunk.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `doc_id` | Document ID to update | String | Yes |
| `content` | New content for the document | String | Yes |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success update chunk"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:99-100]()

## API Flow Diagrams

### Document Upload and Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "handler.py"
    participant LocalDocQA as "LocalDocQA"
    participant InsertServer as "Insert Files Server"
    participant EmbedServer as "Embedding Server"
    participant Storage as "DB Storage"

    Client->>Handler: POST /api/local_doc_qa/upload_files
    Handler->>LocalDocQA: Create LocalFile objects
    Handler->>Storage: Add file metadata to MySQL
    Handler-->>Client: Return success response (async)
    
    Note over Handler,InsertServer: Asynchronous background processing starts
    InsertServer->>Storage: Poll for new files with "gray" status
    InsertServer->>InsertServer: Set file status to "yellow"
    
    alt PDF File
        InsertServer->>PDFParser: Parse PDF
    else Image File
        InsertServer->>OCR: Process image with OCR
    else Text/Markdown
        InsertServer->>TextParser: Parse Text
    else Excel/Word
        InsertServer->>OfficeParser: Parse Office document
    else URL
        InsertServer->>URLFetcher: Fetch and parse URL
    end
    
    InsertServer->>EmbedServer: Generate embeddings for chunks
    EmbedServer->>Storage: Store vectors in Milvus
    EmbedServer->>Storage: Index text in ElasticSearch
    InsertServer->>Storage: Update file status to "green"
```

Sources: [qanything_kernel/qanything_server/handler.py:181-276](), [qanything_kernel/core/local_file.py:8-41]()

### Question Answering Flow

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "handler.py"
    participant LocalDocQA as "local_doc_qa.py"
    participant Retriever as "ParentRetriever"
    participant Milvus as "Milvus Vector DB"
    participant ES as "ElasticSearch"
    participant Rerank as "Rerank Server"
    participant LLM as "LLM Service"
    
    Client->>Handler: POST /api/local_doc_qa/local_doc_chat
    Handler->>LocalDocQA: get_knowledge_based_answer()
    
    alt Has Chat History
        LocalDocQA->>LocalDocQA: Rewrite question using history
    end
    
    LocalDocQA->>Retriever: get_source_documents()
    
    Retriever->>Milvus: Vector search
    Milvus-->>Retriever: Vector search results
    
    alt Hybrid Search Enabled
        Retriever->>ES: Keyword search
        ES-->>Retriever: Keyword search results
        Retriever->>Retriever: Merge results
    end
    
    Retriever-->>LocalDocQA: Retrieved documents
    
    alt Rerank Enabled
        LocalDocQA->>Rerank: arerank_documents()
        Rerank-->>LocalDocQA: Reranked documents
    end
    
    LocalDocQA->>LocalDocQA: prepare_source_documents()
    LocalDocQA->>LocalDocQA: generate_prompt()
    
    LocalDocQA->>LLM: Call LLM with prepared prompt
    
    alt Streaming Enabled
        loop For each token
            LLM-->>LocalDocQA: Return token
            LocalDocQA-->>Handler: Stream token
            Handler-->>Client: Stream token
        end
    else No Streaming
        LLM-->>LocalDocQA: Complete response
        LocalDocQA-->>Handler: Return response
        Handler-->>Client: Return complete response
    end
```

Sources: [qanything_kernel/qanything_server/handler.py:644-932](), [qanything_kernel/core/local_doc_qa.py:418-759]()

## Error Handling

The API uses standard HTTP status codes and returns detailed error messages in the response body:

| Code | Description |
|------|-------------|
| 200 | Success |
| 2001 | Invalid user ID or user information |
| 2002 | Resource limits exceeded (e.g., file too large) |
| 2003 | Resource not found (e.g., knowledge base not found) |
| 2004 | File not found |
| 2005 | Too many resources (e.g., too many knowledge bases) |
| 2006 | Invalid parameter combination |

Example error response:
```json
{
  "code": 2003,
  "msg": "fail, knowledge Base [KB1234567] not found"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:60-90]()

## Conclusion

This API reference provides a comprehensive guide to interacting with the QAnything system programmatically. For implementation examples, refer to the sample client scripts in the repository.

For more information about system architecture, see [System Architecture](#2) and for information about the core components, see [Core Components](#3).

---

