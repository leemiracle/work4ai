<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/HuixiangDou · page 5 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [huixiangdou/service/llm_server_hybrid.py](huixiangdou/service/llm_server_hybrid.py)
- [requirements.txt](requirements.txt)
- [tests/test_kimi.py](tests/test_kimi.py)
- [tests/test_pyppeteer.py](tests/test_pyppeteer.py)

</details>



This guide provides comprehensive technical information for developers working with HuixiangDou. It covers environment setup, system architecture, component development, and best practices for extending the system.

For configuration details, see [Configuration](#5.1). For testing methodologies, see [Testing and Evaluation](#5.2).

## Development Environment Setup

Before starting development with HuixiangDou, you need to set up your environment properly.

### Prerequisites

- Python 3.10 (recommended) or 3.8+
- CUDA-compatible GPU (for GPU acceleration)
- Git

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/InternLM/HuixiangDou.git
   cd HuixiangDou
   ```

2. Install system dependencies for document parsing:
   ```bash
   apt update
   apt install python-dev libxml2-dev libxslt1-dev antiword unrtf poppler-utils \
       pstotext tesseract-ocr flac ffmpeg lame libmad0 libsox-fmt-mp3 sox \
       libjpeg-dev swig libpulse-dev
   ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Login to Hugging Face (for model downloads):
   ```bash
   huggingface-cli login
   ```

Sources: [README.md:180-197](), [requirements.txt:1-41]()

## System Architecture for Developers

The following diagram illustrates the key components developers interact with most frequently:

```mermaid
graph TB
    subgraph "Development Components"
        Config["Configuration Files\nconfig.ini/config-cpu.ini"]
        FeatureStore["FeatureStore\nknowledge indexing & retrieval"]
        Pipeline["Pipeline System\nquery processing workflow"]
        LLMService["LLM Service Integration\nHybridLLMServer"]
        Interfaces["Frontend Interfaces\nAPI/Gradio/Web"]
    end

    Developer(["Developer"]) --> Config
    Developer --> FeatureStore
    Developer --> Pipeline
    Developer --> LLMService
    Developer --> Interfaces

    Config --> FeatureStore
    Config --> Pipeline
    Config --> LLMService
    Config --> Interfaces

    FeatureStore --> Pipeline
    LLMService --> Pipeline
    Pipeline --> Interfaces
```

Sources: [README.md:40-48](), [huixiangdou/service/llm_server_hybrid.py:158-166]()

### Core Development Components

HuixiangDou follows a modular architecture. The main components developers work with include:

1. **Feature Store** - Handles document ingestion, splitting, embedding, and indexing
2. **Pipeline System** - Processes queries through preprocessing, rejection, retrieval, and response generation
3. **LLM Service** - Provides unified interface to both local and remote LLM models
4. **Frontend Interfaces** - Web UI, API server, and integrations with messaging platforms

```mermaid
flowchart TD
    subgraph "Developer Workflow"
        direction LR
        UpdateDocs["Update Documents\nin repodir/"]
        BuildIndex["Build Feature Store\nfeature_store module"]
        ConfigureLLM["Configure LLM\nconfig.ini"]
        Test["Test Pipeline\nmain module"]
        Deploy["Deploy Interface\napi_server/gradio_ui"]
    end

    UpdateDocs --> BuildIndex
    BuildIndex --> ConfigureLLM
    ConfigureLLM --> Test
    Test --> Deploy

    subgraph "Code Components"
        direction TB
        FS["huixiangdou.service.feature_store"]
        LL["huixiangdou.service.llm_server_hybrid"]
        PP["huixiangdou.service.parallel_pipeline"]
        AS["huixiangdou.api_server"]
        GU["huixiangdou.gradio_ui"]
    end

    BuildIndex -.-> FS
    ConfigureLLM -.-> LL
    Test -.-> PP
    Deploy -.-> AS
    Deploy -.-> GU
```

Sources: [README.md:205-214](), [README.md:252-264]()

## Developing with Core Components

### LLM Integration Development

HuixiangDou uses a hybrid approach to LLM integration through the `HybridLLMServer` class, which supports both local and remote LLM models. This allows developers to use different backends based on requirements.

#### Adding a New LLM Provider

To add support for a new LLM provider, follow these steps:

1. Add the provider to the `backend2model` dictionary in `HybridLLMServer.__init__`
2. Create a new call method (e.g., `call_new_provider`) following the pattern of existing methods
3. Add the provider to the `map_fn` dictionary in `chat_stream`
4. If needed, add a base URL to the `map_base_url` dictionary

```mermaid
classDiagram
    class HybridLLMServer {
        +__init__(llm_config, device, retry)
        +chat_stream(prompt, history, backend)
        +chat(prompt, history, backend)
        -call_kimi(prompt, history, remote_api_key, model)
        -call_step(prompt, history, remote_api_key, model)
        -call_openai(prompt, history, remote_api_key, model, base_url, system)
    }

    class InferenceWrapper {
        +__init__(model_path)
        +chat_stream(prompt, history)
        +chat(prompt, history)
    }

    HybridLLMServer --> InferenceWrapper: uses for local LLM
```

Sources: [huixiangdou/service/llm_server_hybrid.py:158-482]()

### Knowledge Base Development

The Feature Store is responsible for processing documents and building indexes for retrieval. To develop with this component:

1. Place documents in the `repodir/` directory
2. Update positive examples in `resource/good_questions.json`
3. Update negative examples in `resource/bad_questions.json`
4. Run `python -m huixiangdou.service.feature_store` to build the index

The system supports multiple retrieval methods:
- Dense retrieval for documents (using FAISS)
- Sparse retrieval for code (using BM25)
- Knowledge graph retrieval 
- Image and text retrieval (with suitable configuration)

Sources: [README.md:205-214](), [README.md:97-143]()

### Pipeline Development

HuixiangDou provides two main pipeline implementations:

1. `chat_in_group` - Optimized for group chat scenarios with rejection filtering
2. `chat_with_repo` - Optimized for real-time streaming chat

To extend or modify pipeline behavior, you'll typically work with:

```mermaid
flowchart TD
    subgraph "Pipeline Development"
        PreProcess["Preprocessing\nIntent & Topic Extraction"]
        Rejection["Rejection Filter\nThreshold-based"]
        Retrieval["Retrieval System\nDense, Sparse, KG"]
        Reranker["Reranker\nRefine Results"]
        ResponseGen["Response Generation\nLLM Prompting"]
    end

    UserQuery["User Query"] --> PreProcess
    PreProcess --> Rejection
    Rejection -->|Accept| Retrieval
    Rejection -->|Reject| RejectResponse["Rejection Response"]
    Retrieval --> Reranker
    Reranker --> ResponseGen
    ResponseGen --> FinalResponse["Final Response"]
```

Sources: [README.md:43-46]()

## Frontend Integration Development

### API Server Development

HuixiangDou provides an API server at port 23333 that you can extend or integrate with:

1. **Stream API** - `/huixiangdou_stream` for asynchronous streaming responses
2. **Sync API** - `/huixiangdou_inference` for synchronous responses

Example for testing the API:
```bash
# Test streaming API
curl -X POST http://127.0.0.1:23333/huixiangdou_stream -H "Content-Type: application/json" -d '{"text": "query text", "image": ""}'

# Test sync API  
curl -X POST http://127.0.0.1:23333/huixiangdou_inference -H "Content-Type: application/json" -d '{"text": "query text", "image": ""}'
```

Sources: [README.md:274-282]()

### Web UI Development

For developing with the web user interface:

1. The project provides a simple Gradio UI:
   ```bash
   python -m huixiangdou.gradio_ui
   ```

2. For more advanced web interface development, the project includes TypeScript frontend and Python backend code in the `web/` directory:
   - Multi-tenant management
   - Zero-programming access to Feishu and WeChat
   - Kubernetes-compatible architecture

Sources: [README.md:266-270](), [README.md:295-303]()

## Testing and Debugging

### Local Testing

Use the following commands to test different components:

```bash
# Test basic functionality
python -m huixiangdou.main

# Test with specific configuration
python -m huixiangdou.main --config_path config-cpu.ini

# Test Gradio UI
python -m huixiangdou.gradio_ui

# Test LLM server directly
python -m huixiangdou.service.llm_server_hybrid --unittest
```

### Common Debug Points

- LLM integration issues: Check API keys, model names, and network connectivity
- Document retrieval problems: Verify document indexing and embedding model configuration
- Performance bottlenecks: Monitor memory usage, especially with large documents or complex queries

Sources: [huixiangdou/service/llm_server_hybrid.py:585-602](), [README.md:252-264](), [tests/test_kimi.py:1-48]()

## Deployment Workflows

### Local Development to Production

```mermaid
flowchart LR
    subgraph "Development Environment"
        Dev["Local Development\nPython Modules"]
        Test["Testing\nGradio UI"]
    end

    subgraph "Production Environment"
        API["API Server\nREST API"]
        Integration["Platform Integration\nWeChat/Feishu"]
        WebUI["Web UI\nFrontend+Backend"]
    end

    Dev --> Test
    Test --> API
    API --> Integration
    API --> WebUI
```

### Docker Deployment

For CPU-only deployment with Docker:

```bash
# Start container
docker run -v /path/to/huixiangdou:/huixiangdou -p 7860:7860 -p 23333:23333 -it continuumio/miniconda3 /bin/bash

# Install dependencies and build knowledge base
cd /huixiangdou
apt update
apt install python-dev libxml2-dev libxslt1-dev antiword unrtf poppler-utils pstotext tesseract-ocr flac ffmpeg lame libmad0 libsox-fmt-mp3 sox libjpeg-dev swig libpulse-dev
python3 -m pip install -r requirements-cpu.txt
python3 -m huixiangdou.service.feature_store --config_path config-cpu.ini

# Run server
python3 -m huixiangdou.api_server --config_path config-cpu.ini
```

Sources: [README.md:317-332]()

## Advanced Development Topics

### Extending the System for Multimodal Capabilities

For image and text retrieval (requires ~10GB GPU memory):

1. Download necessary models:
   - `bge-m3` and `Visualized_m3.pth`
   - Place in appropriate directories

2. Update configuration in `config-multimodal.ini`:
   ```ini
   embedding_model_path = "BAAI/bge-m3"
   reranker_model_path = "BAAI/bge-reranker-v2-minicpm-layerwise"
   ```

3. Install additional dependencies:
   ```bash
   pip install -r requirements/multimodal.txt
   ```

Sources: [README.md:335-355]()

### LLM Streaming Implementation

The LLM server supports streaming responses for both local and remote models. For local models, it uses the model's native streaming capabilities. For remote models, it connects to their APIs and forwards the streaming responses.

This is implemented in the `chat_stream` method of `HybridLLMServer` and exposed through the `stream` endpoint in the API server.

Sources: [huixiangdou/service/llm_server_hybrid.py:349-450](), [huixiangdou/service/llm_server_hybrid.py:540-551]()

## Troubleshooting Common Development Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Local LLM out of memory | Insufficient GPU memory | Use smaller models, enable quantization, or switch to remote LLM |
| Remote API errors | Incorrect API key or rate limiting | Check API key, implement retries with exponential backoff |
| Knowledge retrieval not working | Index not built properly | Rebuild the index with `feature_store` module |
| Rejection threshold too strict | Inappropriate threshold values | Update positive/negative examples and rebuild, or manually adjust `reject_throttle` |

Sources: [README.md:373-381]()

## Best Practices

1. **Document Management**:
   - Keep documents in `repodir/` focused on the domain knowledge
   - Remove irrelevant content to avoid confusing the model

2. **LLM Integration**:
   - Use the most appropriate backend for your use case
   - Implement proper error handling with retries

3. **Performance Optimization**:
   - Use streaming responses for better user experience
   - Consider chunking large documents appropriately

4. **Testing**:
   - Test with both in-domain and out-of-domain queries
   - Periodically update the positive and negative examples

Sources: [README.md:373-381](), [README.md:74-82]()

---

