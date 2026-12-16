<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 8 API Reference · fetched 2026-11-22 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/openai_api.md](FastChat/docs/openai_api.md)

</details>



This document provides a complete technical reference for all programmatic interfaces exposed by FastChat. It covers the OpenAI-compatible RESTful API endpoints, command-line interface modules, and additional APIs for model inference.

**Scope**: This page documents API contracts, request/response formats, and invocation patterns. For information about integrating FastChat with external frameworks, see [Integration Guides](#9). For deployment configurations, see [Deployment](#7).

## API Architecture Overview

FastChat exposes multiple interface layers to accommodate different usage patterns and client types.

```mermaid
graph TB
    subgraph Clients["Client Layer"]
        OpenAISDK["openai-python SDK"]
        HTTPClient["HTTP/cURL Clients"]
        CLI["Python CLI Modules"]
        HFClient["Hugging Face Pipeline"]
    end
    
    subgraph APILayer["API Server Layer"]
        OpenAIAPI["openai_api_server.py<br/>/v1/* endpoints"]
        HFAPI["huggingface_api.py"]
        CLIModules["fastchat.serve.cli<br/>fastchat.serve.model_worker<br/>fastchat.serve.controller"]
    end
    
    subgraph Core["Core Services"]
        Controller["Controller<br/>port 21001"]
        Workers["Model Workers<br/>ports 31000+"]
    end
    
    OpenAISDK -->|"POST /v1/chat/completions"| OpenAIAPI
    HTTPClient -->|"POST /v1/completions"| OpenAIAPI
    HFClient --> HFAPI
    CLI --> CLIModules
    
    OpenAIAPI -->|"HTTP RPC"| Controller
    HFAPI --> Workers
    CLIModules --> Workers
    
    Controller --> Workers
    
    style OpenAIAPI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CLIModules fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [FastChat/README.md:225-232](), [FastChat/docs/openai_api.md:1-10]()

## OpenAI-Compatible RESTful API

FastChat implements an OpenAI-compatible HTTP API server that allows drop-in replacement of OpenAI services. The server is implemented in [fastchat/serve/openai_api_server.py]() and exposes endpoints matching the OpenAI API specification.

### Server Startup Sequence

The API server requires a multi-component architecture to be running:

```mermaid
sequenceDiagram
    participant User
    participant Controller as "Controller<br/>fastchat.serve.controller"
    participant Worker as "Model Worker<br/>fastchat.serve.model_worker"
    participant APIServer as "API Server<br/>fastchat.serve.openai_api_server"
    
    User->>Controller: python3 -m fastchat.serve.controller
    activate Controller
    Note over Controller: Listening on port 21001
    
    User->>Worker: python3 -m fastchat.serve.model_worker<br/>--model-path lmsys/vicuna-7b-v1.3
    activate Worker
    Worker->>Controller: Register worker metadata
    Note over Worker: Listening on port 31000
    
    User->>APIServer: python3 -m fastchat.serve.openai_api_server<br/>--host localhost --port 8000
    activate APIServer
    Note over APIServer: Listening on port 8000
    
    User->>APIServer: POST /v1/chat/completions
    APIServer->>Controller: Query available workers
    Controller-->>APIServer: Return worker addresses
    APIServer->>Worker: Forward inference request
    Worker-->>APIServer: Return completion
    APIServer-->>User: HTTP 200 + JSON response
```

**Sources**: [FastChat/docs/openai_api.md:11-28](), [FastChat/README.md:183-209]()

### Supported Endpoints

| Endpoint | Method | Purpose | OpenAI Reference |
|----------|--------|---------|------------------|
| `/v1/models` | GET | List available models | [Models API](https://platform.openai.com/docs/api-reference/models) |
| `/v1/chat/completions` | POST | Chat-based completions | [Chat Completions](https://platform.openai.com/docs/api-reference/chat) |
| `/v1/completions` | POST | Text completions | [Completions](https://platform.openai.com/docs/api-reference/completions) |
| `/v1/embeddings` | POST | Generate embeddings | [Embeddings](https://platform.openai.com/docs/api-reference/embeddings) |

**Sources**: [FastChat/docs/openai_api.md:6-9]()

### Endpoint: GET /v1/models

Lists all models currently registered with the controller.

**Request**:
```bash
curl http://localhost:8000/v1/models
```

**Response Format**:
```json
{
  "object": "list",
  "data": [
    {
      "id": "vicuna-7b-v1.3",
      "object": "model",
      "created": 1677610602,
      "owned_by": "fastchat",
      "permission": [],
      "root": "vicuna-7b-v1.3",
      "parent": null
    }
  ]
}
```

**Sources**: [FastChat/docs/openai_api.md:70-73]()

### Endpoint: POST /v1/chat/completions

Generates chat-based completions using conversational message format.

**Request Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model` | string | Yes | - | Model identifier (e.g., "vicuna-7b-v1.3") |
| `messages` | array | Yes | - | Array of message objects with `role` and `content` |
| `temperature` | number | No | 0.7 | Sampling temperature (0.0 to 2.0) |
| `top_p` | number | No | 1.0 | Nucleus sampling parameter |
| `n` | integer | No | 1 | Number of completions to generate |
| `stream` | boolean | No | false | Whether to stream responses |
| `stop` | string/array | No | null | Sequences where generation stops |
| `max_tokens` | integer | No | inf | Maximum tokens to generate |

**Request Example**:
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Hello! What is your name?"}
    ],
    "temperature": 0.7,
    "max_tokens": 100
  }'
```

**Response Format**:
```json
{
  "id": "chatcmpl-123",
  "object": "chat.completion",
  "created": 1677652288,
  "model": "vicuna-7b-v1.3",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Hello! I'm Vicuna, an AI assistant created by LMSYS."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 20,
    "completion_tokens": 15,
    "total_tokens": 35
  }
}
```

**Python SDK Usage**:
```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

completion = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[
        {"role": "user", "content": "Hello! What is your name?"}
    ]
)

print(completion.choices[0].message.content)
```

**Sources**: [FastChat/docs/openai_api.md:75-83](), [FastChat/docs/openai_api.md:40-63]()

### Endpoint: POST /v1/completions

Generates text completions from a prompt string.

**Request Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model` | string | Yes | - | Model identifier |
| `prompt` | string/array | Yes | - | Text prompt(s) to complete |
| `max_tokens` | integer | No | 16 | Maximum tokens to generate |
| `temperature` | number | No | 1.0 | Sampling temperature |
| `top_p` | number | No | 1.0 | Nucleus sampling parameter |
| `n` | integer | No | 1 | Number of completions |
| `stream` | boolean | No | false | Whether to stream responses |
| `stop` | string/array | No | null | Stop sequences |

**Request Example**:
```bash
curl http://localhost:8000/v1/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "prompt": "Once upon a time",
    "max_tokens": 41,
    "temperature": 0.5
  }'
```

**Response Format**:
```json
{
  "id": "cmpl-123",
  "object": "text_completion",
  "created": 1677652288,
  "model": "vicuna-7b-v1.3",
  "choices": [
    {
      "text": " in a kingdom far away, there lived a brave knight...",
      "index": 0,
      "logprobs": null,
      "finish_reason": "length"
    }
  ],
  "usage": {
    "prompt_tokens": 4,
    "completion_tokens": 41,
    "total_tokens": 45
  }
}
```

**Sources**: [FastChat/docs/openai_api.md:85-95]()

### Endpoint: POST /v1/embeddings

Generates vector embeddings for input text.

**Request Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model` | string | Yes | - | Model identifier |
| `input` | string/array | Yes | - | Text or array of texts to embed |

**Request Example**:
```bash
curl http://localhost:8000/v1/embeddings \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "input": "Hello world!"
  }'
```

**Response Format**:
```json
{
  "object": "list",
  "data": [
    {
      "object": "embedding",
      "embedding": [0.0023, -0.0012, ...],
      "index": 0
    }
  ],
  "model": "vicuna-7b-v1.3",
  "usage": {
    "prompt_tokens": 3,
    "total_tokens": 3
  }
}
```

**Sources**: [FastChat/docs/openai_api.md:97-105]()

### Streaming Responses

Both `/v1/chat/completions` and `/v1/completions` support streaming via Server-Sent Events (SSE) when `stream=true`.

**Streaming Request Example**:
```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

response = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.get("content"):
        print(chunk.choices[0].delta.content, end="")
```

**SSE Response Format**:
```
data: {"id":"chatcmpl-123","object":"chat.completion.chunk","created":1677652288,"model":"vicuna-7b-v1.3","choices":[{"index":0,"delta":{"content":"Once"},"finish_reason":null}]}

data: {"id":"chatcmpl-123","object":"chat.completion.chunk","created":1677652288,"model":"vicuna-7b-v1.3","choices":[{"index":0,"delta":{"content":" upon"},"finish_reason":null}]}

data: [DONE]
```

**Sources**: [FastChat/docs/openai_api.md:65]()

### Authentication

The API server supports optional API key authentication via the `--api-keys` flag.

**Server Launch with Authentication**:
```bash
python3 -m fastchat.serve.openai_api_server \
  --host localhost \
  --port 8000 \
  --api-keys sk-key1 sk-key2
```

**Authenticated Request**:
```python
import openai

openai.api_key = "sk-key1"  # Must match a key from --api-keys
openai.api_base = "http://localhost:8000/v1"

completion = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Hello"}]
)
```

**Sources**: [FastChat/docs/openai_api.md:42-44]()

### Environment Configuration

The API server behavior can be adjusted via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `FASTCHAT_WORKER_API_TIMEOUT` | 100 | Request timeout in seconds for worker communication |
| `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` | - | Batch size for embedding generation (useful for OOM issues) |

**Usage Example**:
```bash
export FASTCHAT_WORKER_API_TIMEOUT=300
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
python3 -m fastchat.serve.openai_api_server --port 8000
```

**Sources**: [FastChat/docs/openai_api.md:129-143]()

### Multi-Model Worker Configuration

To serve multiple models in a single worker process, use `multi_model_worker`:

```bash
python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --model-names vicuna-7b-v1.3 \
    --model-path lmsys/longchat-7b-16k \
    --model-names longchat-7b-16k
```

This is particularly efficient for PEFT (Parameter-Efficient Fine-Tuning) models that share base weights.

**Sources**: [FastChat/docs/openai_api.md:107-124]()

## Command-Line Interface

FastChat provides multiple Python modules that can be invoked via the command line for various serving and inference tasks.

### CLI Module Reference

```mermaid
graph LR
    subgraph CLIModules["fastchat.serve CLI Modules"]
        CLI["cli<br/>Interactive inference"]
        Controller["controller<br/>Worker registry"]
        ModelWorker["model_worker<br/>Single model serving"]
        VLLMWorker["vllm_worker<br/>High-performance serving"]
        MultiWorker["multi_model_worker<br/>Multiple models"]
        OpenAIServer["openai_api_server<br/>RESTful API"]
        GradioSingle["gradio_web_server<br/>Single chat UI"]
        GradioMulti["gradio_web_server_multi<br/>Arena UI"]
        TestMsg["test_message<br/>Worker connectivity test"]
    end
    
    CLI -.->|"direct inference"| LocalModel["Local Model"]
    
    ModelWorker -->|"registers with"| Controller
    VLLMWorker -->|"registers with"| Controller
    MultiWorker -->|"registers with"| Controller
    
    OpenAIServer -->|"queries"| Controller
    GradioSingle -->|"queries"| Controller
    GradioMulti -->|"queries"| Controller
    TestMsg -->|"tests"| Controller
    
    Controller -->|"routes to"| ModelWorker
    Controller -->|"routes to"| VLLMWorker
    Controller -->|"routes to"| MultiWorker
```

**Sources**: [FastChat/README.md:94-224]()

### Module: fastchat.serve.cli

Interactive command-line interface for single-model inference without requiring controller/worker architecture.

**Basic Usage**:
```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3
```

**Common Options**:

| Option | Type | Description |
|--------|------|-------------|
| `--model-path` | string | Path to model weights (local or HuggingFace repo) |
| `--device` | string | Device: `cuda`, `cpu`, `mps`, `xpu` |
| `--num-gpus` | integer | Number of GPUs for model parallelism |
| `--max-gpu-memory` | string | Max memory per GPU (e.g., "8GiB") |
| `--load-8bit` | flag | Enable 8-bit quantization |
| `--cpu-offloading` | flag | Offload weights to CPU when needed |
| `--style` | string | Output style: `simple` or `rich` |

**Hardware-Specific Examples**:

**Single GPU**:
```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3
```

**Multiple GPUs** (model parallelism):
```bash
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --num-gpus 2 \
  --max-gpu-memory 8GiB
```

**CPU Only**:
```bash
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --device cpu
```

**Apple Silicon (MPS)**:
```bash
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --device mps \
  --load-8bit
```

**Intel XPU** (Data Center GPUs):
```bash
source /opt/intel/oneapi/setvars.sh
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --device xpu
```

**8-bit Quantization** (reduces memory ~50%):
```bash
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --load-8bit
```

**CPU Offloading** (requires 8-bit, Linux only):
```bash
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --load-8bit \
  --cpu-offloading
```

**Sources**: [FastChat/README.md:94-168]()

### Module: fastchat.serve.controller

Central registry and routing service for distributed model workers.

**Basic Usage**:
```bash
python3 -m fastchat.serve.controller
```

**Options**:

| Option | Default | Description |
|--------|---------|-------------|
| `--host` | `0.0.0.0` | Host address to bind |
| `--port` | `21001` | Port number |
| `--dispatch-method` | `lottery` | Worker selection: `lottery` or `shortest_queue` |

**Default Endpoint**: `http://localhost:21001`

**Sources**: [FastChat/README.md:183-188](), [FastChat/docs/openai_api.md:12-16]()

### Module: fastchat.serve.model_worker

Standard model worker for serving a single model.

**Basic Usage**:
```bash
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.3
```

**Options**:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--model-path` | string | - | Model path (required) |
| `--model-names` | string | Auto | Model name(s) to register |
| `--controller-address` | string | `http://localhost:21001` | Controller URL |
| `--worker-address` | string | `http://localhost:31000` | This worker's URL |
| `--host` | string | `0.0.0.0` | Host to bind |
| `--port` | integer | `31000` | Port number |
| `--num-gpus` | integer | 1 | Number of GPUs |
| `--device` | string | `cuda` | Device type |

**Multi-Worker Setup** (distributed serving):
```bash
# Worker 0 - Vicuna-7B on GPU 0
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.3 \
  --controller http://localhost:21001 \
  --port 31000 \
  --worker http://localhost:31000

# Worker 1 - FastChat-T5 on GPU 1
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/fastchat-t5-3b-v1.0 \
  --controller http://localhost:21001 \
  --port 31001 \
  --worker http://localhost:31001
```

**Sources**: [FastChat/README.md:190-219](), [FastChat/docs/openai_api.md:18-22]()

### Module: fastchat.serve.vllm_worker

High-performance worker using vLLM engine for continuous batching and PagedAttention.

**Basic Usage**:
```bash
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-7b-v1.3
```

**Additional vLLM Options**:

| Option | Type | Description |
|--------|------|-------------|
| `--tokenizer` | string | Tokenizer path (if different from model) |
| `--trust-remote-code` | flag | Trust remote code in model |
| `--gpu-memory-utilization` | float | GPU memory fraction (default: 0.9) |

**Sources**: [FastChat/README.md:169-173]()

### Module: fastchat.serve.multi_model_worker

Serves multiple models in a single process with shared resources.

**Basic Usage**:
```bash
python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --model-names vicuna-7b-v1.3 \
    --model-path lmsys/longchat-7b-16k \
    --model-names longchat-7b-16k
```

Particularly efficient for PEFT models sharing base weights.

**Sources**: [FastChat/docs/openai_api.md:107-124]()

### Module: fastchat.serve.openai_api_server

RESTful API server providing OpenAI-compatible endpoints.

**Basic Usage**:
```bash
python3 -m fastchat.serve.openai_api_server \
  --host localhost \
  --port 8000
```

**Options**:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--host` | string | `localhost` | Host address |
| `--port` | integer | `8000` | Port number |
| `--controller-address` | string | `http://localhost:21001` | Controller URL |
| `--api-keys` | string[] | None | API keys for authentication |

**Sources**: [FastChat/docs/openai_api.md:24-28]()

### Module: fastchat.serve.gradio_web_server

Single-tab Gradio web interface for chatting with models.

**Basic Usage**:
```bash
python3 -m fastchat.serve.gradio_web_server
```

**Default URL**: `http://localhost:7860`

**Sources**: [FastChat/README.md:202-209]()

### Module: fastchat.serve.gradio_web_server_multi

Multi-tab Gradio interface including Chatbot Arena tabs.

**Basic Usage**:
```bash
python3 -m fastchat.serve.gradio_web_server_multi
```

**Sources**: [FastChat/README.md:220-223]()

### Module: fastchat.serve.test_message

Tests connectivity between controller and model workers.

**Basic Usage**:
```bash
python3 -m fastchat.serve.test_message --model-name vicuna-7b-v1.3
```

**Options**:

| Option | Type | Description |
|--------|------|-------------|
| `--model-name` | string | Name of model to test |
| `--controller-address` | string | Controller URL |

**Expected Output**: Brief test completion message indicating successful communication.

**Sources**: [FastChat/README.md:196-200]()

## Hugging Face Generation API

FastChat provides a simpler Python API for direct model inference using Hugging Face conventions.

**Implementation**: [fastchat/serve/huggingface_api.py]()

This API bypasses the controller/worker architecture for direct local inference.

**Sources**: [FastChat/README.md:231-232]()

## API Command Execution Flow

The following diagram illustrates how different CLI commands interact with the FastChat architecture:

```mermaid
flowchart TB
    subgraph Commands["CLI Command Execution"]
        CLICmd["python3 -m fastchat.serve.cli"]
        ControllerCmd["python3 -m fastchat.serve.controller"]
        WorkerCmd["python3 -m fastchat.serve.model_worker"]
        APICmd["python3 -m fastchat.serve.openai_api_server"]
        GradioCmd["python3 -m fastchat.serve.gradio_web_server"]
    end
    
    subgraph Processes["Running Processes"]
        CLIProcess["CLI Process<br/>Direct model loading"]
        ControllerProcess["Controller Process<br/>port 21001"]
        WorkerProcess["Worker Process<br/>port 31000<br/>Model in memory"]
        APIProcess["API Server Process<br/>port 8000"]
        GradioProcess["Gradio Process<br/>port 7860"]
    end
    
    subgraph Communication["Inter-Process Communication"]
        RegisterRPC["Worker Registration<br/>HTTP RPC"]
        InferenceRPC["Inference Requests<br/>HTTP RPC"]
    end
    
    CLICmd -->|"starts"| CLIProcess
    ControllerCmd -->|"starts"| ControllerProcess
    WorkerCmd -->|"starts"| WorkerProcess
    APICmd -->|"starts"| APIProcess
    GradioCmd -->|"starts"| GradioProcess
    
    WorkerProcess -->|"register_worker()"| RegisterRPC
    RegisterRPC --> ControllerProcess
    
    APIProcess -->|"query workers"| ControllerProcess
    GradioProcess -->|"query workers"| ControllerProcess
    
    ControllerProcess -->|"return worker addr"| APIProcess
    ControllerProcess -->|"return worker addr"| GradioProcess
    
    APIProcess -->|"generate()"| InferenceRPC
    GradioProcess -->|"generate()"| InferenceRPC
    InferenceRPC --> WorkerProcess
    
    CLIProcess -.->|"standalone,<br/>no network"| LocalInference["Local Model Inference"]
```

**Sources**: [FastChat/README.md:175-224](), [FastChat/docs/openai_api.md:11-28]()

## Error Handling and Status Codes

The OpenAI-compatible API returns standard HTTP status codes:

| Status Code | Meaning | Common Causes |
|-------------|---------|---------------|
| 200 | Success | Request completed successfully |
| 400 | Bad Request | Invalid parameters or malformed JSON |
| 401 | Unauthorized | Invalid or missing API key (when authentication enabled) |
| 404 | Not Found | Model not found or endpoint doesn't exist |
| 500 | Internal Server Error | Model inference failure or worker timeout |
| 503 | Service Unavailable | No workers available for requested model |

**Timeout Errors**: If workers don't respond within `FASTCHAT_WORKER_API_TIMEOUT` seconds (default: 100), the API returns a 500 error. Increase this for slower models/hardware.

**Sources**: [FastChat/docs/openai_api.md:129-136]()

---

