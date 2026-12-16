<!-- source: DeepWiki mcp.deepwiki.com · repo netease-youdao/QAnything · page 10 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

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
- [scripts/list_files.py](scripts/list_files.py)
- [scripts/new_knowledge_base.py](scripts/new_knowledge_base.py)
- [scripts/stream_chat.py](scripts/stream_chat.py)
- [scripts/upload_files.py](scripts/upload_files.py)
- [scripts/weixiaobao.jpg](scripts/weixiaobao.jpg)

</details>



This document provides technical guidelines for developers interested in contributing to the QAnything project. It covers the development environment setup, codebase structure, contribution workflow, and examples of API usage to help new contributors get started quickly.

For information about how to use QAnything as an end-user, please refer to the [System Architecture](#2) and [Deployment Guide](#6) pages.

## Development Environment Setup

### Prerequisites

To develop and contribute to QAnything, you need the following prerequisites:

| Component | Minimum Requirement | Notes |
|---|---|---|
| RAM Memory | >= 20GB | Required for running all services |
| Docker | >= 20.10.5 | For containerized development |
| Docker Compose | >= 2.23.3 | For multi-container orchestration |
| Git | Any recent version | For version control |

### Development Environment Architecture

```mermaid
flowchart TD
    subgraph "Development Environment"
        Dev["Developer Workstation"] --> Git["Git Repository"]
        Git --> DockerEnv["Docker Environment"]
        
        subgraph "Docker Environment"
            direction LR
            DockerCompose["docker-compose.yaml"]
            QAnyContainer["QAnything Container"]
            MilvusContainer["Milvus Container"]
            MySQLContainer["MySQL Container"]
            ElasticContainer["Elasticsearch Container"]
            MinIOContainer["MinIO Container"]
            
            DockerCompose --> QAnyContainer
            DockerCompose --> MilvusContainer
            DockerCompose --> MySQLContainer
            DockerCompose --> ElasticContainer
            DockerCompose --> MinIOContainer
        end
        
        DockerEnv --> ApiAccess["API Access (Port 8777)"]
        Dev --> ApiAccess
    end
```

Sources: [README.md:313-326](), [README.md:331-342]()

### Setting Up Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/netease-youdao/QAnything.git
   ```

2. Navigate to the project directory:
   ```bash
   cd QAnything
   ```

3. Start the development environment:
   ```bash
   # For Linux
   docker compose -f docker-compose-linux.yaml up
   
   # For Mac
   docker compose -f docker-compose-mac.yaml up
   
   # For Windows
   docker compose -f docker-compose-win.yaml up
   ```

4. Access the API at `http://localhost:8777/api/`

Sources: [README.md:328-342]()

## Codebase Structure

QAnything's codebase is structured around a microservices architecture with several key components. The following diagram illustrates how these components interact:

```mermaid
flowchart TD
    subgraph "Code Components"
        direction TB
        
        subgraph "API Layer"
            ApiServer["API Server (Sanic)"]
            Handlers["API Handlers"]
            ApiServer --> Handlers
        end
        
        subgraph "Core Processing"
            LocalDocQA["LocalDocQA Core"]
            KBManager["KnowledgeBaseManager"]
            ParentRetriever["Parent Retriever"]
            
            LocalDocQA --> KBManager
            LocalDocQA --> ParentRetriever
        end
        
        subgraph "Document Processing"
            InsertServer["Insert Files Server"]
            EmbedServer["Embedding Server"]
            RerankServer["Rerank Server"]
            PDFServer["PDF Parser"]
            OCRServer["OCR Service"]
        end
        
        subgraph "Storage Layer"
            MilvusClient["VectorStoreMilvusClient"]
            FaissClient["VectorStoreFaissClient"]
            ElasticClient["StoreElasticSearchClient"]
            MySQLDB["MySQL Database"]
        end
        
        subgraph "LLM Integration"
            LLMConnector["LLM Connector"]
            OpenAIAPI["OpenAI API"]
            LocalLLM["Local LLM (FastChat)"]
        end
        
        Handlers --> LocalDocQA
        LocalDocQA --> InsertServer
        LocalDocQA --> EmbedServer
        LocalDocQA --> RerankServer
        LocalDocQA --> LLMConnector
        
        KBManager --> MySQLDB
        ParentRetriever --> MilvusClient
        ParentRetriever --> FaissClient
        ParentRetriever --> ElasticClient
        
        LLMConnector --> OpenAIAPI
        LLMConnector --> LocalLLM
        
        InsertServer --> PDFServer
        InsertServer --> OCRServer
    end
```

Sources: [README.md:116-128]()

### Key Components

The QAnything system comprises the following key components:

| Component | Description | Role |
|-----------|-------------|------|
| API Server | Sanic-based HTTP server | Handles all REST API endpoints |
| LocalDocQA | Core processing module | Orchestrates document retrieval and LLM generation |
| KnowledgeBaseManager | Database interface | Manages knowledge base metadata |
| Insert Files Server | Document processor | Processes uploaded files |
| Embedding Server | Vector encoder | Generates embeddings for text chunks |
| Rerank Server | Relevance improver | Performs second-stage retrieval ranking |
| Vector Storage | Milvus/FAISS | Stores and retrieves vector embeddings |

## Contribution Workflow

The following diagram illustrates the typical contribution workflow for the QAnything project:

```mermaid
flowchart LR
    Issue["Create/Find Issue"] --> Fork["Fork Repository"]
    Fork --> Branch["Create Branch"]
    Branch --> Develop["Make Changes"]
    Develop --> Test["Test Changes"]
    Test --> PR["Submit Pull Request"]
    PR --> Review["Code Review"]
    Review --> Feedback{"Feedback"}
    Feedback -->|"Changes Needed"| Develop
    Feedback -->|"Approved"| Merge["Merge PR"]
    Merge --> Closed["Close Issue"]
```

Sources: [README.md:88-97](), [.github/ISSUE_TEMPLATE/bug_report.yaml:1-100]()

### Bug Reporting

When reporting bugs, please use the bug report template provided in the repository. The template asks for:

1. Current behavior
2. Expected behavior
3. Environment details
4. Steps to reproduce
5. Logs and additional context

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:27-100]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test your changes
5. Submit a pull request
6. Respond to feedback and make necessary changes
7. Your PR will be merged once approved

## Client Scripts Examples

QAnything provides several example scripts that demonstrate how to interact with the API. These can be useful for development and testing purposes.

### Creating a Knowledge Base

```python
import requests
import json

url = "http://localhost:8777/api/local_doc_qa/new_knowledge_base"
headers = {
    "Content-Type": "application/json"
}
data = {
    "user_id": "zzp",
    "kb_name": "kb_test"
}

response = requests.post(url, headers=headers, data=json.dumps(data))
print(response.text)
```

Sources: [scripts/new_knowledge_base.py:1-17]()

### Uploading Files to a Knowledge Base

```python
import requests
import sys

kb_id = sys.argv[1]  # Pass knowledge base ID as argument
url = "http://localhost:8777/api/local_doc_qa/upload_files"
data = {
    "user_id": "zzp",
    "kb_id": kb_id
}

files = []
files.append(("files", open(sys.argv[2], "rb")))  # Pass file path as argument

response = requests.post(url, files=files, data=data)
print(response.text)
```

Sources: [scripts/upload_files.py:1-16]()

### Streaming Chat with Knowledge Base

```python
import json
import requests
import sys

kb_id = sys.argv[1]  # Pass knowledge base ID as argument

def stream_requests(data_raw):
    url = 'http://localhost:8777/api/local_doc_qa/local_doc_chat'
    response = requests.post(
        url,
        json=data_raw,
        timeout=60,
        stream=True
    )
    for line in response.iter_lines(decode_unicode=False, delimiter=b"\n\n"):
        if line:
            yield line

def test():
    data_raw = {
      "kb_ids": [kb_id],
      "question": "Your question here?",
      "user_id": "zzp",
      "streaming": True,
      "history": []
    }
    for i, chunk in enumerate(stream_requests(data_raw)):
        if chunk:
            chunkstr = chunk.decode("utf-8")[6:]
            chunkjs = json.loads(chunkstr)
            print(chunkjs)

if __name__ == '__main__':
    test()
```

Sources: [scripts/stream_chat.py:1-34]()

### Listing Files in a Knowledge Base

```python
import requests
import json
import sys

kb_id = sys.argv[1]  # Pass knowledge base ID as argument
url = "http://localhost:8777/api/local_doc_qa/list_files"
headers = {
    "Content-Type": "application/json"
}
data = {
    "user_id": "zzp",
    "kb_id": kb_id
}

response = requests.post(url, headers=headers, data=json.dumps(data))
print(response.text)
```

Sources: [scripts/list_files.py:1-19]()

## Detailed API Reference

QAnything provides a comprehensive API for interacting with the system. The full API reference is available in the API documentation. Here's a summary of the main API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/local_doc_qa/new_knowledge_base` | POST | Create a new knowledge base |
| `/api/local_doc_qa/upload_files` | POST | Upload files to a knowledge base |
| `/api/local_doc_qa/upload_weblink` | POST | Upload web pages to a knowledge base |
| `/api/local_doc_qa/list_knowledge_base` | POST | List all knowledge bases |
| `/api/local_doc_qa/list_files` | POST | List files in a knowledge base |
| `/api/local_doc_qa/local_doc_chat` | POST | Ask questions to a knowledge base |
| `/api/local_doc_qa/delete_files` | POST | Delete files from a knowledge base |
| `/api/local_doc_qa/delete_knowledge_base` | POST | Delete a knowledge base |

For detailed parameter requirements and response formats, refer to the [API Reference](#7) page.

Sources: [docs/API.md:1-107]()

## Testing and Debugging

### Log Files

When developing or troubleshooting QAnything, you can check the log files in the `logs/debug_logs` directory:

| Log File | Contents |
|----------|----------|
| `debug.log` | User request processing log |
| `sanic_api.log` | Backend service running log |
| `llm_embed_rerank_tritonserver.log` | LLM embedding and rerank service logs (single card) |
| `llm_tritonserver.log` | LLM tritonserver logs (multi-card) |
| `embed_rerank_tritonserver.log` | Embedding and rerank logs |
| `rerank_server.log` | Rerank service logs |
| `ocr_server.log` | OCR service logs |
| `npm_server.log` | Frontend service logs |
| `llm_server_entrypoint.log` | LLM intermediate server logs |
| `fastchat_logs/*.log` | FastChat service logs |

Sources: [README.md:357-379]()

### Common Issues and Solutions

During development, you might encounter some common issues. Here's how to address them:

1. **Memory Issues**: Many errors, including large model unresponsiveness or file upload failures, are due to insufficient memory. Try freeing memory or closing unnecessary services.

2. **Connection Errors with Ollama**: When using the Ollama local service, you might see "Connection error" messages. These happen because Ollama runs on 127.0.0.1:11434 by default, which isn't accessible from inside Docker containers.
   - Solution: Bind Ollama to 0.0.0.0:11434 or use host network mode.

3. **Poor QA Performance with Ollama**: Ollama has a default context length of 2048 tokens, which may result in information being truncated.
   - Solution: Create a custom model with increased context length.

Sources: [FAQ_zh.md:1-27]()

## Custom Integrations

For developers looking to create custom integrations with QAnything, the API provides all the necessary functionality. You can:

1. Create knowledge bases programmatically
2. Upload and manage documents
3. Ask questions and retrieve answers
4. Manage bots and FAQs

The QAnything API is designed to support both synchronous and streaming responses, making it suitable for a wide range of applications.

For more detailed information on custom integrations, refer to the [Custom Integrations](#10.2) page.

Sources: [docs/API.md:1-107]()

## Advanced Development

### Adding Support for New File Types

QAnything currently supports multiple file formats including PDF, Word, PPT, Excel, Markdown, Email, TXT, Images, CSV, and Web links. If you want to add support for additional file types, you would need to:

1. Create a new parser in the document processing pipeline
2. Register the new file extension in the upload handler
3. Implement the necessary conversion logic to extract text and metadata

### Customizing LLM Integration

QAnything supports both OpenAI API and other LLM services. If you want to integrate a different LLM:

1. Make sure it's compatible with the OpenAI API format
2. Configure the API base URL, API key, and model name in the frontend settings
3. For completely custom LLM integration, you may need to modify the LLM connector code

## Conclusion

This document provided an overview of how to develop and contribute to the QAnything project. By following the guidelines and examples presented here, you should be able to set up your development environment, understand the codebase structure, and make meaningful contributions to the project.

For any questions or issues, please refer to the project's GitHub issues page or join the community discussion forums.

---

