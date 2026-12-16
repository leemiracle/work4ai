<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 9 Integration Guides · fetched 2026-11-22 -->

# Integration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/langchain_integration.md](FastChat/docs/langchain_integration.md)
- [FastChat/docs/openai_api.md](FastChat/docs/openai_api.md)

</details>



This document provides an overview of FastChat's integration capabilities with external tools, frameworks, and applications. FastChat implements an OpenAI-compatible API layer that enables seamless integration with third-party tools designed for OpenAI's API, allowing FastChat to serve as a local, open-source replacement for OpenAI services.

**Scope:** This page covers the general integration architecture, API compatibility layer, environment configuration, and common integration patterns. For specific framework integrations, see [LangChain Integration](#9.1) and [OpenAI SDK Compatibility](#9.2).

Related pages:
- For API endpoint specifications and request/response formats, see [OpenAI-Compatible API](#8.1)
- For deployment configurations, see [Deployment](#7)
- For production considerations, see [Production Best Practices](#7.3)

---

## Integration Architecture

FastChat's integration strategy centers on **OpenAI API compatibility**. By implementing OpenAI's REST API specification, FastChat enables any tool or framework designed for OpenAI to work with locally-hosted open-source models without code modifications.

### High-Level Integration Flow

```mermaid
graph TB
    subgraph "External Applications"
        LangChain["LangChain Framework<br/>langchain.chat_models.ChatOpenAI"]
        OpenAISDK["openai-python SDK<br/>openai.ChatCompletion.create()"]
        CustomApp["Custom Applications<br/>HTTP Clients, cURL"]
    end
    
    subgraph "FastChat Integration Layer"
        APIServer["openai_api_server.py<br/>Port 8000<br/>Endpoints: /v1/chat/completions<br/>/v1/completions<br/>/v1/embeddings"]
    end
    
    subgraph "FastChat Core"
        Controller["controller.py<br/>Worker Registry<br/>Request Router"]
        Worker1["model_worker.py<br/>Model: vicuna-7b-v1.3<br/>Aliases: gpt-3.5-turbo"]
        Worker2["vllm_worker.py<br/>Model: llama-2-13b<br/>Aliases: text-davinci-003"]
    end
    
    subgraph "Models"
        Model1["Vicuna 7B v1.3<br/>HuggingFace Weights"]
        Model2["Llama 2 13B<br/>Local Weights"]
    end
    
    LangChain -->|"HTTP POST<br/>base_url=localhost:8000"| APIServer
    OpenAISDK -->|"openai.api_base<br/>openai.api_key"| APIServer
    CustomApp -->|"REST API Calls"| APIServer
    
    APIServer -->|"generate_completion_stream()<br/>generate_embeddings()"| Controller
    Controller -->|"RPC: generate_stream()"| Worker1
    Controller -->|"RPC: generate_stream()"| Worker2
    
    Worker1 --> Model1
    Worker2 --> Model2
```

**Diagram: FastChat Integration Architecture**

**Key Integration Points:**

| Component | Module | Purpose |
|-----------|--------|---------|
| OpenAI API Server | `fastchat.serve.openai_api_server` | HTTP server implementing OpenAI API specification |
| Controller | `fastchat.serve.controller` | Worker registry and request routing |
| Model Workers | `fastchat.serve.model_worker`, `fastchat.serve.vllm_worker` | Model inference engines with model name aliasing |
| Client Applications | External | Any tool supporting OpenAI API format |

**Sources:** [FastChat/docs/openai_api.md:1-152](), [FastChat/docs/langchain_integration.md:1-91]()

---

## OpenAI-Compatible API Layer

The `openai_api_server` module provides a FastAPI-based HTTP server that implements the OpenAI API specification. This compatibility layer is the primary integration mechanism for external applications.

### Supported API Endpoints

```mermaid
graph LR
    subgraph "OpenAI API Specification"
        ChatCompletions["/v1/chat/completions<br/>Chat-based interactions"]
        Completions["/v1/completions<br/>Text completion"]
        Embeddings["/v1/embeddings<br/>Vector embeddings"]
        Models["/v1/models<br/>List available models"]
    end
    
    subgraph "FastChat Implementation"
        APIServerModule["openai_api_server.py<br/>app = FastAPI()"]
    end
    
    subgraph "Handler Functions"
        ChatHandler["create_chat_completion()<br/>generate_completion_stream()"]
        CompHandler["create_completion()<br/>generate_completion()"]
        EmbedHandler["create_embeddings()<br/>get_embedding()"]
        ModelHandler["show_available_models()"]
    end
    
    ChatCompletions --> APIServerModule
    Completions --> APIServerModule
    Embeddings --> APIServerModule
    Models --> APIServerModule
    
    APIServerModule --> ChatHandler
    APIServerModule --> CompHandler
    APIServerModule --> EmbedHandler
    APIServerModule --> ModelHandler
```

**Diagram: OpenAI API Endpoint Mapping**

| Endpoint | OpenAI Equivalent | Request Format | Response Format |
|----------|-------------------|----------------|-----------------|
| `POST /v1/chat/completions` | Chat Completions API | `{"model": str, "messages": list}` | `{"choices": [...], "usage": {...}}` |
| `POST /v1/completions` | Completions API | `{"model": str, "prompt": str}` | `{"choices": [...], "usage": {...}}` |
| `POST /v1/embeddings` | Embeddings API | `{"model": str, "input": str\|list}` | `{"data": [...], "usage": {...}}` |
| `GET /v1/models` | Models API | N/A | `{"data": [{"id": str, ...}]}` |

**Sources:** [FastChat/docs/openai_api.md:1-152]()

---

## Integration Patterns

FastChat supports multiple integration patterns depending on the use case and existing infrastructure.

### Pattern 1: Direct OpenAI SDK Replacement

External applications using the `openai-python` SDK can integrate with FastChat by changing two configuration parameters:

```mermaid
graph LR
    subgraph "Configuration Change"
        OriginalConfig["Original:<br/>openai.api_key = 'sk-...'<br/>openai.api_base = 'https://api.openai.com/v1'"]
        FastChatConfig["FastChat:<br/>openai.api_key = 'EMPTY'<br/>openai.api_base = 'http://localhost:8000/v1'"]
    end
    
    subgraph "Application Code"
        AppCode["openai.ChatCompletion.create()<br/>openai.Completion.create()<br/>openai.Embedding.create()"]
    end
    
    OriginalConfig -.->|"No code changes"| AppCode
    FastChatConfig -.->|"No code changes"| AppCode
```

**Diagram: Drop-in Replacement Pattern**

**Implementation Steps:**

1. Set `openai.api_base` to FastChat server URL
2. Set `openai.api_key` to `"EMPTY"` (or any string if `--api-keys` not used)
3. Application code remains unchanged

**Example Configuration:**
```python
import openai
openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"
# All subsequent openai.* calls use FastChat
```

**Sources:** [FastChat/docs/openai_api.md:32-63]()

---

### Pattern 2: LangChain Framework Integration

LangChain applications can use FastChat models through its OpenAI integration classes. The key is using **model name aliasing** to map local models to LangChain's expected OpenAI model names.

```mermaid
graph TB
    subgraph "LangChain Application"
        ChatModel["ChatOpenAI(model='gpt-3.5-turbo')"]
        Embeddings["OpenAIEmbeddings(model='text-embedding-ada-002')"]
        CompletionModel["OpenAI(model='text-davinci-003')"]
    end
    
    subgraph "Model Name Aliasing"
        WorkerConfig["model_worker.py<br/>--model-names<br/>'gpt-3.5-turbo,text-davinci-003,text-embedding-ada-002'"]
    end
    
    subgraph "Actual Model"
        ActualModel["--model-path<br/>lmsys/vicuna-7b-v1.3"]
    end
    
    ChatModel -->|"Requests model:<br/>gpt-3.5-turbo"| WorkerConfig
    Embeddings -->|"Requests model:<br/>text-embedding-ada-002"| WorkerConfig
    CompletionModel -->|"Requests model:<br/>text-davinci-003"| WorkerConfig
    
    WorkerConfig -->|"All aliases map to"| ActualModel
```

**Diagram: Model Name Aliasing for LangChain**

**Key Configuration:** The `--model-names` parameter in `model_worker` allows a single model to respond to multiple OpenAI-compatible model name requests.

**Sources:** [FastChat/docs/langchain_integration.md:16-23]()

---

### Pattern 3: REST API Integration (cURL/HTTP Clients)

Applications using raw HTTP clients can integrate by sending requests to FastChat's RESTful endpoints.

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant APIServer as openai_api_server
    participant Controller as controller
    participant Worker as model_worker
    
    Client->>APIServer: POST /v1/chat/completions<br/>{"model": "vicuna-7b-v1.3", "messages": [...]}
    APIServer->>Controller: get_worker_address(model_name)
    Controller-->>APIServer: worker_addr
    APIServer->>Worker: RPC: generate_stream(params)
    Worker-->>APIServer: Stream tokens
    APIServer-->>Client: {"choices": [...], "usage": {...}}
```

**Diagram: REST API Request Flow**

**Sources:** [FastChat/docs/openai_api.md:68-105]()

---

## Environment Configuration

FastChat provides environment variables to configure integration behavior without modifying code.

### Required Environment Variables

| Variable | Purpose | Example Value | Default |
|----------|---------|---------------|---------|
| `OPENAI_API_BASE` | Base URL for OpenAI SDK | `http://localhost:8000/v1` | N/A (OpenAI cloud) |
| `OPENAI_API_KEY` | API key (can be `EMPTY`) | `EMPTY` | N/A |

### Optional Tuning Variables

| Variable | Purpose | When to Use | Default |
|----------|---------|-------------|---------|
| `FASTCHAT_WORKER_API_TIMEOUT` | Model worker response timeout (seconds) | Slow models or hardware | 100 |
| `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` | Batch size for embeddings | Out-of-memory errors | Model-dependent |

**Configuration Example:**
```bash
export OPENAI_API_BASE=http://localhost:8000/v1
export OPENAI_API_KEY=EMPTY
export FASTCHAT_WORKER_API_TIMEOUT=200
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
```

**Sources:** [FastChat/docs/langchain_integration.md:31-53](), [FastChat/docs/openai_api.md:129-143]()

---

## Multi-Model Serving for Integrations

FastChat supports serving multiple models simultaneously through the `multi_model_worker`, enabling applications to switch between models via API calls.

```mermaid
graph TB
    subgraph "Client Requests"
        Req1["Request:<br/>model='vicuna-7b-v1.3'"]
        Req2["Request:<br/>model='longchat-7b-16k'"]
    end
    
    subgraph "Multi-Model Worker"
        MultiWorker["multi_model_worker.py<br/>--model-path lmsys/vicuna-7b-v1.3<br/>--model-names vicuna-7b-v1.3<br/>--model-path lmsys/longchat-7b-16k<br/>--model-names longchat-7b-16k"]
    end
    
    subgraph "Models in Same Process"
        Model1["Vicuna 7B v1.3<br/>Loaded in memory"]
        Model2["LongChat 7B 16K<br/>Loaded in memory"]
    end
    
    Req1 --> MultiWorker
    Req2 --> MultiWorker
    MultiWorker --> Model1
    MultiWorker --> Model2
```

**Diagram: Multi-Model Worker Architecture**

**Benefits:**
- Single accelerator shared across models
- Reduced memory overhead with PEFT models (shared base weights)
- Simplified deployment for multi-model scenarios

**Launch Command:**
```bash
python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --model-names vicuna-7b-v1.3 \
    --model-path lmsys/longchat-7b-16k \
    --model-names longchat-7b-16k
```

**Sources:** [FastChat/docs/openai_api.md:107-124]()

---

## Standard Integration Setup

The following sequence of commands establishes a FastChat server ready for external integrations:

```mermaid
graph LR
    Step1["1. Launch Controller<br/>python3 -m fastchat.serve.controller"]
    Step2["2. Launch Model Worker(s)<br/>python3 -m fastchat.serve.model_worker<br/>--model-path &lt;path&gt;<br/>--model-names &lt;aliases&gt;"]
    Step3["3. Launch API Server<br/>python3 -m fastchat.serve.openai_api_server<br/>--host localhost --port 8000"]
    Step4["4. Configure Client<br/>Set OPENAI_API_BASE<br/>Set OPENAI_API_KEY"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
```

**Diagram: Standard Integration Setup Sequence**

### Detailed Setup Commands

**Step 1: Controller**
```bash
python3 -m fastchat.serve.controller
```
Launches on default port 21001.

**Step 2: Model Worker with Aliases**
```bash
python3 -m fastchat.serve.model_worker \
    --model-names "gpt-3.5-turbo,text-davinci-003,text-embedding-ada-002" \
    --model-path lmsys/vicuna-7b-v1.3
```
Allows single model to serve requests for multiple OpenAI model names.

**Step 3: API Server**
```bash
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```
Launches OpenAI-compatible REST API on port 8000.

**Step 4: Client Configuration**
```bash
export OPENAI_API_BASE=http://localhost:8000/v1
export OPENAI_API_KEY=EMPTY
```

**Sources:** [FastChat/docs/langchain_integration.md:8-29](), [FastChat/docs/openai_api.md:12-28]()

---

## Integration Verification

After setup, verify integration functionality using these tests:

### Test 1: List Models Endpoint
```bash
curl http://localhost:8000/v1/models
```
**Expected Response:** JSON listing available models.

### Test 2: Chat Completions
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

### Test 3: OpenAI SDK
```python
import openai
openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

response = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```

**Sources:** [FastChat/docs/openai_api.md:68-105]()

---

## Common Integration Considerations

### API Key Authentication

FastChat's API server supports optional API key authentication via the `--api-keys` flag:

```bash
python3 -m fastchat.serve.openai_api_server \
    --host localhost --port 8000 \
    --api-keys sk-key1 sk-key2
```

When enabled, clients must provide a valid key via `openai.api_key` or `Authorization: Bearer <key>` header.

### Streaming Responses

FastChat supports streaming responses compatible with OpenAI's streaming format. This enables real-time token generation in client applications.

**Python SDK Example:**
```python
import openai
openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

for chunk in openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True
):
    print(chunk.choices[0].delta.get("content", ""), end="")
```

**Sources:** [FastChat/docs/openai_api.md:65-66]()

### Embeddings Batch Size

For embedding generation, large batch sizes may cause OOM errors. Reduce batch size via environment variable:

```bash
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
```

**Error Scenario:** Large document sets passed to `OpenAIEmbeddings` in LangChain.

**Sources:** [FastChat/docs/langchain_integration.md:47-53](), [FastChat/docs/openai_api.md:138-143]()

---

## Integration Limitations and Considerations

### Unsupported OpenAI Features

The following OpenAI API features are not currently implemented:

- `logprobs` parameter
- `logit_bias` parameter
- `user` parameter
- `presence_penalty` parameter
- `frequency_penalty` parameter
- Edits API
- Rate limiting

### Model Compatibility

Not all models support all endpoint types:
- **Chat Completions:** Models with chat templates
- **Completions:** All models
- **Embeddings:** Models with embedding capabilities (may require specific configuration)

### Performance Considerations

Integration performance depends on:
- Model size and quantization
- Worker type (`model_worker` vs `vllm_worker`)
- Hardware capabilities (GPU memory, compute)
- Request batching settings

**Recommendation:** For production integrations, see [Production Best Practices](#7.3) and [vLLM Integration](#4.5) for performance optimization strategies.

**Sources:** [FastChat/docs/openai_api.md:145-152]()

---

## Next Steps

For detailed framework-specific integration guides:
- **LangChain Applications:** See [LangChain Integration](#9.1) for RAG, agents, and chain examples
- **OpenAI SDK Migration:** See [OpenAI SDK Compatibility](#9.2) for migration patterns and code examples
- **API Specifications:** See [OpenAI-Compatible API](#8.1) for complete endpoint documentation
- **Deployment:** See [Docker Deployment](#7.1) for containerized integration setups

---

