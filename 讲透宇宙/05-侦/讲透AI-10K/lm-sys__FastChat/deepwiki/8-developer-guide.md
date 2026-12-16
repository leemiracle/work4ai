<!-- source: DeepWiki mcp.deepwiki.com · repo lm-sys/FastChat · page 8 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docs/openai_api.md](docs/openai_api.md)
- [docs/vllm_integration.md](docs/vllm_integration.md)
- [playground/test_embedding/test_classification.py](playground/test_embedding/test_classification.py)
- [playground/test_embedding/test_semantic_search.py](playground/test_embedding/test_semantic_search.py)
- [playground/test_embedding/test_sentence_similarity.py](playground/test_embedding/test_sentence_similarity.py)
- [tests/launch_openai_api_test_server.py](tests/launch_openai_api_test_server.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_openai_api.py](tests/test_openai_api.py)

</details>



The FastChat Developer Guide provides essential information for developers who want to contribute to FastChat or build applications on top of it. This guide covers development environment setup, testing procedures, deployment options, and API integration patterns.

For general usage information, see [Overview](#1). For model-specific implementation details, see [Model System](#2). For serving infrastructure, see [Serving System](#3).

## Development Environment Setup

Setting up a proper development environment for FastChat enables efficient testing and contribution to the project.

### Local Development

For local development, we recommend:

1. Fork and clone the FastChat repository.
2. Install the development version with dependencies:
   ```bash
   pip install -e ".[dev,model_worker,webui]"
   ```
3. Install additional dependencies for specific components you're working with.

### Docker Development Environment

FastChat provides Docker configurations for containerized development using a multi-service architecture.

```mermaid
graph TD
    subgraph "Docker Compose Network"
        ["fastchat-controller"] -- "manages" --> ["fastchat-model-worker"]
        ["fastchat-api-server"] -- "queries" --> ["fastchat-controller"]
    end

    ["fastchat-controller"]:::codeEntity
    ["fastchat-model-worker"]:::codeEntity
    ["fastchat-api-server"]:::codeEntity

    classDef codeEntity font-family:monospace

    ["fastchat-controller"] -- "Port 21001" --> B_Entry["python3.9 -m fastchat.serve.controller"]
    ["fastchat-model-worker"] -- "Port 21002" --> C_Entry["python3.9 -m fastchat.serve.model_worker"]
    ["fastchat-api-server"] -- "Port 8000" --> D_Entry["python3.9 -m fastchat.serve.openai_api_server"]
    
    H_Vol["Shared Volume: huggingface"] -. "mounts to /root/.cache/huggingface" .-> ["fastchat-model-worker"]
```

The Docker environment consists of three primary services defined in `docker-compose.yml` [docker/docker-compose.yml:3-34]():
- **Controller service**: The central coordination point for worker registration [docker/docker-compose.yml:4-11]().
- **Model worker service**: Loads models (e.g., `vicuna-7b-v1.5`) and performs inference using NVIDIA GPUs [docker/docker-compose.yml:12-26]().
- **API server**: Provides OpenAI-compatible endpoints by communicating with the controller [docker/docker-compose.yml:27-34]().

Sources: [docker/Dockerfile:1-7](), [docker/docker-compose.yml:1-37]()

## Testing Infrastructure

FastChat includes comprehensive testing infrastructure for validating functionality across different components. For details, see [Testing](#8.1).

### Test Suites

```mermaid
graph LR
    A["Testing Infrastructure"] --> B["API Tests"]
    A --> C["CLI Tests"]
    
    B --> B1["test_openai_api.py<br>Tests OpenAI API compatibility"]
    B --> B2["test_sentence_similarity.py<br>Tests Embedding logic"]
    
    C --> C1["test_cli.py<br>Tests fastchat.serve.cli"]
    C1 --> C2["test_single_gpu"]
    C1 --> C3["test_multi_gpu"]
    C1 --> C4["test_8bit"]
```

### Running API Tests

The OpenAI API test server launches a complete FastChat stack with multiple model workers (e.g., `model_worker`, `vllm_worker`, `sglang_worker`) for testing API compatibility [tests/launch_openai_api_test_server.py:21-31]().

To run the API tests:
1. Launch the test server: `python3 tests/launch_openai_api_test_server.py` [tests/test_openai_api.py:5]()
2. Run the tests: `python3 tests/test_openai_api.py`

The `test_openai_api.py` script validates:
- Model listing via `openai.models.list()` [tests/test_openai_api.py:17-20]()
- Text completions [tests/test_openai_api.py:23-31]() and streaming [tests/test_openai_api.py:41-49]()
- Chat completions [tests/test_openai_api.py:63-69]() and streaming [tests/test_openai_api.py:72-85]()
- Embeddings [tests/test_openai_api.py:57-59]()

Sources: [tests/launch_openai_api_test_server.py:1-50](), [tests/test_openai_api.py:1-150]()

### Running CLI Tests

The CLI tests in `test_cli.py` validate model inference via `fastchat.serve.cli` [tests/test_cli.py:28-30](). These tests cover single GPU, multi-GPU (using `--num-gpus 2`), and 8-bit quantization (using `--load-8bit`) [tests/test_cli.py:46-62]().

Sources: [tests/test_cli.py:1-89]()

## Deployment Options

FastChat supports multiple deployment configurations to suit different requirements. For details, see [Deployment](#8.2).

### Integration with Inference Engines

FastChat supports integration with optimized inference engines like `vLLM` for improved throughput [docs/vllm_integration.md:1-4]().

```mermaid
graph TD
    A["Inference Engine Integration"] --> B["vllm_worker"]
    A --> C["model_worker"]
    A --> D["multi_model_worker"]
    
    B -- "Module" --> B_Mod["fastchat.serve.vllm_worker"]
    C -- "Module" --> C_Mod["fastchat.serve.model_worker"]
    D -- "Module" --> D_Mod["fastchat.serve.multi_model_worker"]
    
    B_Mod -- "Feature" --> F["Continuous Batching"]
    D_Mod -- "Feature" --> G["Load multiple models in one process"]
```

To use vLLM, replace the standard `model_worker` with `vllm_worker` [docs/vllm_integration.md:12-15]():
```bash
python3 -m fastchat.serve.vllm_worker --model-path lmsys/vicuna-7b-v1.5
```

For loading multiple models into the same accelerator/process, use `multi_model_worker` [docs/openai_api.md:114-119]().

Sources: [docs/vllm_integration.md:1-26](), [docs/openai_api.md:108-125]()

## API Integration

FastChat provides OpenAI-compatible APIs that follow the same patterns as the official OpenAI API. For details, see [API Integration](#8.3).

### Client Integration

Clients can integrate using the `openai` Python library by setting the `base_url` to the FastChat API server (default port 8000) and using `EMPTY` as the API key [docs/openai_api.md:43-47]().

```python
import openai
openai.api_key = "EMPTY"
openai.base_url = "http://localhost:8000/v1/"

# Chat completion example
completion = openai.chat.completions.create(
  model="vicuna-7b-v1.5",
  messages=[{"role": "user", "content": "Hello!"}]
)
```

### Embedding API

FastChat supports embeddings via `/v1/embeddings` [docs/openai_api.md:98-106](). Developers can adjust the embedding batch size using the `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` environment variable to prevent OOM errors [docs/openai_api.md:139-144]().

Testing scripts for embeddings include:
- `test_sentence_similarity.py`: Calculates cosine similarity between sentence embeddings [playground/test_embedding/test_sentence_similarity.py:32-41]().
- `test_semantic_search.py`: Demonstrates review search using embeddings [playground/test_embedding/test_semantic_search.py:57-73]().
- `test_classification.py`: Trains a `RandomForestClassifier` on embedding vectors [playground/test_embedding/test_classification.py:55-66]().

Sources: [docs/openai_api.md:1-153](), [playground/test_embedding/test_sentence_similarity.py:1-68](), [playground/test_embedding/test_semantic_search.py:1-100](), [playground/test_embedding/test_classification.py:1-84]()

## Debugging Tips

### Request Tracing and Timeouts

If model responses are slow, the worker timeout can be increased via `FASTCHAT_WORKER_API_TIMEOUT` (default is 100 seconds) [docs/openai_api.md:132-137]().

### Common Error Resolution

1. **OOM on Embeddings**: Set `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1` [docs/openai_api.md:143]().
2. **Nginx Proxy Issues**: If using Nginx, set `proxy_buffering off;` to support streaming [docs/openai_api.md:66]().
3. **Tokenizer Errors**: In `vllm_worker`, specify the tokenizer explicitly using `--tokenizer` [docs/vllm_integration.md:17-20]().

Sources: [docs/openai_api.md:66-144](), [docs/vllm_integration.md:17-20]()

---

