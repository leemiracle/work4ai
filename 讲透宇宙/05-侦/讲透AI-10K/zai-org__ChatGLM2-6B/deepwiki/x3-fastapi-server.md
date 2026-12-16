<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page FastAPI Server · fetched 2026-11-19 -->

# FastAPI Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api.py](api.py)

</details>



## Purpose and Scope

This document describes the basic FastAPI server implementation (`api.py`) that provides HTTP-based programmatic access to ChatGLM2-6B. This server exposes a simple JSON-based REST API for inference requests. For an OpenAI-compatible API with streaming support and ChatGPT-Next-Web integration, see [OpenAI-Compatible API](#3.3.2).

The FastAPI server provides:
- Single POST endpoint for chat completions
- JSON request/response format with conversation history
- Configurable generation parameters (max_length, top_p, temperature)
- GPU memory management between requests
- Optional multi-GPU deployment support

**Sources**: [api.py:1-61]()

## System Architecture

The FastAPI server follows a straightforward request-response pattern without streaming capabilities. Each request triggers a complete model inference cycle, followed by GPU memory cleanup.

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI app"
    participant Endpoint as "create_item()"
    participant Model as "model.chat()"
    participant GPU as "torch_gc()"
    
    Client->>FastAPI: POST / with JSON
    FastAPI->>Endpoint: Request object
    Endpoint->>Endpoint: Extract parameters
    Note over Endpoint: prompt, history,<br/>max_length, top_p,<br/>temperature
    Endpoint->>Model: model.chat(tokenizer, ...)
    Model->>Model: Generate response
    Model-->>Endpoint: response, updated history
    Endpoint->>Endpoint: Build answer dict
    Note over Endpoint: response, history,<br/>status=200, timestamp
    Endpoint->>GPU: torch_gc()
    GPU->>GPU: empty_cache()<br/>ipc_collect()
    Endpoint-->>Client: JSON response
```

**Sources**: [api.py:21-49]()

### Component Architecture

```mermaid
graph TB
    subgraph "api.py Module"
        AppInit["FastAPI app<br/>(line 18)"]
        Endpoint["@app.post('/')<br/>create_item()"]
        MemMgmt["torch_gc()"]
    end
    
    subgraph "Global State"
        Model["model<br/>AutoModel.from_pretrained()"]
        Tokenizer["tokenizer<br/>AutoTokenizer.from_pretrained()"]
        Device["CUDA_DEVICE<br/>'cuda:0'"]
    end
    
    subgraph "External Dependencies"
        FastAPILib["fastapi.FastAPI"]
        Transformers["transformers<br/>AutoTokenizer, AutoModel"]
        Uvicorn["uvicorn.run()"]
        TorchCUDA["torch.cuda"]
    end
    
    Endpoint-->Model
    Endpoint-->Tokenizer
    Endpoint-->MemMgmt
    MemMgmt-->Device
    MemMgmt-->TorchCUDA
    
    AppInit-->FastAPILib
    Model-->Transformers
    Tokenizer-->Transformers
    AppInit-->Uvicorn
```

**Sources**: [api.py:1-60]()

## Endpoint Specification

The server exposes a single endpoint at the root path:

| Property | Value |
|----------|-------|
| **Path** | `/` |
| **Method** | POST |
| **Handler** | `create_item(request: Request)` |
| **Content-Type** | `application/json` |

**Sources**: [api.py:21-49]()

### Request Format

The endpoint accepts JSON payloads with the following schema:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `prompt` | string | Yes | - | User input message |
| `history` | array | No | `null` | Conversation history as list of [user, assistant] pairs |
| `max_length` | integer | No | `2048` | Maximum generated tokens |
| `top_p` | float | No | `0.7` | Nucleus sampling probability threshold |
| `temperature` | float | No | `0.95` | Sampling temperature for randomness |

**Example Request**:
```json
{
  "prompt": "What is ChatGLM2?",
  "history": [],
  "max_length": 2048,
  "top_p": 0.7,
  "temperature": 0.95
}
```

**Sources**: [api.py:27-37]()

### Response Format

The endpoint returns a JSON object with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `response` | string | Model-generated response text |
| `history` | array | Updated conversation history including current turn |
| `status` | integer | HTTP status code (always `200` on success) |
| `time` | string | Timestamp in `YYYY-MM-DD HH:MM:SS` format |

**Example Response**:
```json
{
  "response": "ChatGLM2-6B is the second generation of the ChatGLM series...",
  "history": [
    ["What is ChatGLM2?", "ChatGLM2-6B is the second generation..."]
  ],
  "status": 200,
  "time": "2024-01-15 10:30:45"
}
```

**Sources**: [api.py:38-49]()

## Request Processing Pipeline

```mermaid
flowchart TD
    Start["POST / request arrives"]
    Parse["await request.json()"]
    Extract["Extract parameters:<br/>prompt, history,<br/>max_length, top_p, temperature"]
    SetDefaults["Apply defaults:<br/>max_length=2048<br/>top_p=0.7<br/>temperature=0.95"]
    Inference["model.chat(tokenizer, prompt,<br/>history, max_length,<br/>top_p, temperature)"]
    BuildResp["Build answer dict:<br/>response, history,<br/>status=200, timestamp"]
    Log["print(log message)"]
    Cleanup["torch_gc()"]
    Return["return answer"]
    
    Start-->Parse
    Parse-->Extract
    Extract-->SetDefaults
    SetDefaults-->Inference
    Inference-->BuildResp
    BuildResp-->Log
    Log-->Cleanup
    Cleanup-->Return
```

**Sources**: [api.py:22-49]()

### Parameter Handling

The endpoint implements defensive parameter handling with fallback defaults:

```python
# From api.py:32-37
max_length=max_length if max_length else 2048
top_p=top_p if top_p else 0.7
temperature=temperature if temperature else 0.95
```

This ensures that missing or `None` values are replaced with sensible defaults for the `model.chat()` method.

**Sources**: [api.py:32-37]()

## GPU Memory Management

The `torch_gc()` function performs GPU memory cleanup after each inference request to prevent memory leaks during long-running server operation.

### Memory Cleanup Function

```mermaid
graph LR
    Entry["torch_gc() called"]
    Check{"torch.cuda.<br/>is_available()?"}
    Context["with torch.cuda.device<br/>(CUDA_DEVICE)"]
    EmptyCache["torch.cuda.empty_cache()"]
    IPCCollect["torch.cuda.ipc_collect()"]
    Exit["Return"]
    
    Entry-->Check
    Check-->|Yes|Context
    Check-->|No|Exit
    Context-->EmptyCache
    EmptyCache-->IPCCollect
    IPCCollect-->Exit
```

**Sources**: [api.py:11-15]()

### CUDA Device Configuration

The server uses module-level constants to configure GPU device allocation:

| Constant | Default Value | Purpose |
|----------|---------------|---------|
| `DEVICE` | `"cuda"` | Device type (cuda/cpu) |
| `DEVICE_ID` | `"0"` | Specific GPU index |
| `CUDA_DEVICE` | `"cuda:0"` | Formatted device string |

The `CUDA_DEVICE` string is constructed as `f"{DEVICE}:{DEVICE_ID}"` and used in both model loading and memory management contexts.

**Sources**: [api.py:6-8]()

## Model Initialization

The server initializes the model and tokenizer at startup in the `__main__` block:

```mermaid
graph TD
    Start["if __name__ == '__main__'"]
    LoadTok["tokenizer = AutoTokenizer.from_pretrained<br/>('THUDM/chatglm2-6b',<br/>trust_remote_code=True)"]
    LoadModel["model = AutoModel.from_pretrained<br/>('THUDM/chatglm2-6b',<br/>trust_remote_code=True).cuda()"]
    SetEval["model.eval()"]
    RunServer["uvicorn.run(app, host='0.0.0.0',<br/>port=8000, workers=1)"]
    
    Start-->LoadTok
    LoadTok-->LoadModel
    LoadModel-->SetEval
    SetEval-->RunServer
```

**Sources**: [api.py:52-60]()

### Model Loading Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Model ID | `"THUDM/chatglm2-6b"` | HuggingFace model identifier |
| `trust_remote_code` | `True` | Allow custom modeling code execution |
| `.cuda()` | - | Move model to GPU device |
| `.eval()` | - | Set model to evaluation mode (disable dropout) |

**Sources**: [api.py:53-59]()

## Multi-GPU Deployment

The file includes commented-out code for multi-GPU deployment using the `load_model_on_gpus()` utility function:

```python
# From api.py:55-58 (commented)
# model_path = "THUDM/chatglm2-6b"
# tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
# model = load_model_on_gpus(model_path, num_gpus=2)
```

To enable multi-GPU support:
1. Replace the single-GPU model loading (lines 53-54) with the commented multi-GPU code
2. Import `load_model_on_gpus` from `utils.py`
3. Set `num_gpus` to the desired number of GPUs

For detailed multi-GPU configuration, see [Multi-GPU Setup](#3.4.4).

**Sources**: [api.py:55-58]()

## Server Configuration

### Uvicorn Server Settings

The server runs using uvicorn with the following configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `app` | FastAPI instance | The ASGI application |
| `host` | `'0.0.0.0'` | Bind to all network interfaces |
| `port` | `8000` | Server port |
| `workers` | `1` | Single worker process (model loaded once) |

The single-worker configuration is critical because:
- Each worker loads a complete model copy into GPU memory
- Multiple workers would cause GPU OOM errors
- Global model state (`model`, `tokenizer`) is shared within a single worker

**Sources**: [api.py:60]()

## Logging

The server logs each request with the following format:

```
[YYYY-MM-DD HH:MM:SS] ", prompt:"<user_prompt>", response:"<model_response>"
```

Example log output:
```
[2024-01-15 10:30:45] ", prompt:"What is ChatGLM2?", response:"ChatGLM2-6B is..."
```

The log is printed to stdout immediately before GPU cleanup.

**Sources**: [api.py:38-47]()

## Usage Example

### Starting the Server

```bash
python api.py
```

The server will:
1. Load the ChatGLM2-6B model onto GPU
2. Set model to evaluation mode
3. Start uvicorn server on `0.0.0.0:8000`

### Sending Requests

**Python Example**:
```python
import requests
import json

url = "http://localhost:8000/"
payload = {
    "prompt": "Explain quantum computing",
    "history": [],
    "max_length": 2048,
    "top_p": 0.7,
    "temperature": 0.95
}

response = requests.post(url, json=payload)
result = response.json()

print(result["response"])
print(result["time"])
```

**cURL Example**:
```bash
curl -X POST "http://localhost:8000/" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is machine learning?",
    "history": [],
    "max_length": 2048,
    "top_p": 0.7,
    "temperature": 0.95
  }'
```

**Sources**: [api.py:1-61]()

## Limitations and Considerations

### No Streaming Support

Unlike the OpenAI-compatible API (see [OpenAI-Compatible API](#3.3.2)), this server does not support streaming responses. Each request blocks until the complete response is generated.

### Single Request Processing

With `workers=1`, the server processes requests sequentially. Concurrent requests will queue, causing latency for subsequent requests. Consider using a load balancer with multiple server instances for high-traffic scenarios.

### Memory Management

The `torch_gc()` call after each request adds latency but prevents GPU memory fragmentation over time. For performance-critical applications, consider reducing cleanup frequency or using a connection pool pattern.

### No Input Validation

The endpoint performs minimal input validation. Production deployments should add:
- Maximum prompt length limits
- History depth constraints
- Parameter range validation (e.g., `0 < top_p <= 1.0`)

**Sources**: [api.py:1-61]()

## Comparison with OpenAI-Compatible API

| Feature | FastAPI Server (`api.py`) | OpenAI-Compatible API (`openai_api.py`) |
|---------|---------------------------|------------------------------------------|
| Endpoint Path | `/` | `/v1/chat/completions` |
| Request Format | Custom JSON | OpenAI messages format |
| Streaming | No | Yes (SSE) |
| ChatGPT-Next-Web | Not compatible | Fully compatible |
| History Format | List of pairs | Messages array |
| Response Format | Custom | OpenAI-compatible |
| Use Case | Simple integration | Drop-in OpenAI replacement |

For applications requiring streaming or OpenAI compatibility, use the OpenAI-compatible API documented in [OpenAI-Compatible API](#3.3.2).

**Sources**: [api.py:1-61]()

---

