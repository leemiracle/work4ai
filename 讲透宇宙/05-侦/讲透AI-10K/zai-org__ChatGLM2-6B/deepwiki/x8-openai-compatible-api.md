<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page OpenAI-Compatible API · fetched 2026-11-19 -->

# OpenAI-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [openai_api.py](openai_api.py)

</details>



The OpenAI-Compatible API provides a drop-in replacement for OpenAI's chat completion endpoint, enabling ChatGLM2-6B to integrate seamlessly with applications built for ChatGPT. This implementation follows the [OpenAI API specification](https://platform.openai.com/docs/api-reference/chat) and supports both streaming and non-streaming responses.

For the basic FastAPI server implementation without OpenAI compatibility, see [FastAPI Server](#3.3.1). For deployment configuration across different hardware, see [Hardware Deployment Configurations](#3.4).

**Sources:** [openai_api.py:1-5](), [README.md:281-284]()

## Architecture Overview

The OpenAI-compatible API is implemented as a FastAPI application that wraps ChatGLM2-6B's inference capabilities in OpenAI's request/response format. The server exposes RESTful endpoints that accept OpenAI-formatted chat completion requests and translate them into ChatGLM2-6B's `model.chat()` and `model.stream_chat()` methods.

```mermaid
graph TB
    Client["Client Application<br/>(ChatGPT-Next-Web, etc)"]
    
    subgraph "openai_api.py FastAPI Server"
        Models["/v1/models<br/>list_models()"]
        Completions["/v1/chat/completions<br/>create_chat_completion()"]
        
        subgraph "Request Processing"
            Parse["Parse ChatCompletionRequest<br/>Extract query & history"]
            System["Handle system message<br/>Prepend to query"]
            History["Convert messages to<br/>history: List[List[str]]"]
        end
        
        subgraph "Inference Modes"
            Stream["request.stream == True<br/>predict() generator"]
            NonStream["request.stream == False<br/>model.chat()"]
        end
        
        subgraph "Response Generation"
            SSE["EventSourceResponse<br/>Server-Sent Events"]
            JSON["ChatCompletionResponse<br/>JSON object"]
        end
    end
    
    subgraph "ChatGLM2-6B Model Layer"
        ChatMethod["model.chat(tokenizer, query, history)"]
        StreamMethod["model.stream_chat(tokenizer, query, history)"]
    end
    
    Client -->|"POST /v1/chat/completions"| Completions
    Client -->|"GET /v1/models"| Models
    
    Completions --> Parse
    Parse --> System
    System --> History
    
    History --> Stream
    History --> NonStream
    
    Stream --> StreamMethod
    NonStream --> ChatMethod
    
    StreamMethod --> SSE
    ChatMethod --> JSON
    
    SSE -->|"text/event-stream"| Client
    JSON -->|"application/json"| Client
    
    Models -->|"ModelList with gpt-3.5-turbo"| Client
```

**Diagram: OpenAI API Request Flow and Component Interaction**

**Sources:** [openai_api.py:97-126](), [openai_api.py:129-165]()

## Data Models and Pydantic Schemas

The API uses Pydantic models to enforce type safety and automatic validation for all requests and responses. These models mirror OpenAI's specification.

```mermaid
classDiagram
    class ChatMessage {
        +str role: "user" | "assistant" | "system"
        +str content
    }
    
    class DeltaMessage {
        +Optional[str] role
        +Optional[str] content
    }
    
    class ChatCompletionRequest {
        +str model
        +List[ChatMessage] messages
        +Optional[float] temperature
        +Optional[float] top_p
        +Optional[int] max_length
        +Optional[bool] stream
    }
    
    class ChatCompletionResponseChoice {
        +int index
        +ChatMessage message
        +str finish_reason: "stop" | "length"
    }
    
    class ChatCompletionResponseStreamChoice {
        +int index
        +DeltaMessage delta
        +Optional[str] finish_reason
    }
    
    class ChatCompletionResponse {
        +str model
        +str object: "chat.completion" | "chat.completion.chunk"
        +List[Choice] choices
        +int created
    }
    
    class ModelCard {
        +str id
        +str object: "model"
        +int created
        +str owned_by
    }
    
    class ModelList {
        +str object: "list"
        +List[ModelCard] data
    }
    
    ChatCompletionRequest --> ChatMessage : contains
    ChatCompletionResponseChoice --> ChatMessage : contains
    ChatCompletionResponseStreamChoice --> DeltaMessage : contains
    ChatCompletionResponse --> ChatCompletionResponseChoice : non-streaming
    ChatCompletionResponse --> ChatCompletionResponseStreamChoice : streaming
```

**Diagram: Pydantic Model Hierarchy for Request/Response Validation**

**Sources:** [openai_api.py:37-88]()

### Request Schema

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `model` | `str` | Yes | Model identifier (ignored, always uses loaded ChatGLM2-6B) |
| `messages` | `List[ChatMessage]` | Yes | Conversation history with roles and content |
| `temperature` | `float` | No | Sampling temperature (not currently used) |
| `top_p` | `float` | No | Nucleus sampling parameter (not currently used) |
| `max_length` | `int` | No | Maximum generation length (not currently used) |
| `stream` | `bool` | No | Enable streaming response (default: `false`) |

**Sources:** [openai_api.py:62-68]()

### Response Schema

**Non-streaming response:**
```json
{
  "model": "chatglm2-6b",
  "object": "chat.completion",
  "choices": [{
    "index": 0,
    "message": {
      "role": "assistant",
      "content": "Response text from model"
    },
    "finish_reason": "stop"
  }],
  "created": 1234567890
}
```

**Streaming response chunks:**
```json
{
  "model": "chatglm2-6b",
  "object": "chat.completion.chunk",
  "choices": [{
    "index": 0,
    "delta": {
      "content": "Incremental token"
    },
    "finish_reason": null
  }],
  "created": 1234567890
}
```

**Sources:** [openai_api.py:71-88](), [openai_api.py:120-126](), [openai_api.py:132-164]()

## API Endpoints

### GET /v1/models

Returns a list of available models. The implementation returns a single model card with ID `"gpt-3.5-turbo"` to maintain compatibility with OpenAI client libraries that expect this model name.

**Implementation:** [openai_api.py:90-94]()

**Response:**
```json
{
  "object": "list",
  "data": [{
    "id": "gpt-3.5-turbo",
    "object": "model",
    "created": 1234567890,
    "owned_by": "owner"
  }]
}
```

**Sources:** [openai_api.py:90-94](), [openai_api.py:37-49]()

### POST /v1/chat/completions

The main endpoint for chat completions. Processes a list of messages and returns the model's response, either as a complete JSON object or as a stream of Server-Sent Events.

**Implementation:** [openai_api.py:97-126]()

**Sources:** [openai_api.py:97-126]()

## Message History Processing

The API converts OpenAI's message format into ChatGLM2-6B's history format through a multi-step transformation process:

```mermaid
flowchart TD
    Input["ChatCompletionRequest.messages<br/>List of ChatMessage objects"]
    
    Extract["Extract last message<br/>request.messages[-1]"]
    ValidateRole{"Last message.role<br/>== 'user'?"}
    Error["HTTPException 400<br/>'Invalid request'"]
    
    Query["query = last_message.content"]
    PrevMsg["prev_messages = messages[:-1]"]
    
    CheckSystem{"prev_messages[0].role<br/>== 'system'?"}
    SystemPrepend["query = system.content + query<br/>prev_messages.pop(0)"]
    
    InitHistory["history = []"]
    CheckPairs{"len(prev_messages)<br/>% 2 == 0?"}
    
    IteratePairs["for i in range(0, len, 2):<br/>Validate user/assistant pairs"]
    ValidatePair{"messages[i].role == 'user'<br/>AND messages[i+1].role == 'assistant'?"}
    
    AppendHistory["history.append([<br/>user_content,<br/>assistant_content<br/>])"]
    
    FinalHistory["history: List[List[str]]<br/>Format for model.chat()"]
    
    Input --> Extract
    Extract --> ValidateRole
    ValidateRole -->|No| Error
    ValidateRole -->|Yes| Query
    Query --> PrevMsg
    
    PrevMsg --> CheckSystem
    CheckSystem -->|Yes| SystemPrepend
    CheckSystem -->|No| InitHistory
    SystemPrepend --> InitHistory
    
    InitHistory --> CheckPairs
    CheckPairs -->|Yes| IteratePairs
    CheckPairs -->|No| FinalHistory
    
    IteratePairs --> ValidatePair
    ValidatePair -->|Yes| AppendHistory
    ValidatePair -->|No| FinalHistory
    AppendHistory --> IteratePairs
    IteratePairs -->|Done| FinalHistory
```

**Diagram: Message History Conversion Algorithm**

The conversion logic implements the following rules:

1. **Query Extraction:** The last message must have role `"user"` and becomes the current query [openai_api.py:101-103]()
2. **System Message Handling:** If the first previous message has role `"system"`, its content is prepended to the query [openai_api.py:106-107]()
3. **History Pairing:** Previous messages are paired into `[user_content, assistant_content]` tuples, ensuring strict alternation between roles [openai_api.py:110-113]()

**Example transformation:**

```python
# Input messages
[
  {"role": "system", "content": "You are a helpful assistant."},
  {"role": "user", "content": "Hello"},
  {"role": "assistant", "content": "Hi there!"},
  {"role": "user", "content": "How are you?"}
]

# Converted to:
query = "You are a helpful assistant.How are you?"
history = [
  ["Hello", "Hi there!"]
]
```

**Sources:** [openai_api.py:101-113]()

## Streaming Implementation

Streaming responses use Server-Sent Events (SSE) via the `EventSourceResponse` class from the `sse-starlette` library. The `predict()` async generator yields JSON-formatted chunks as they are generated by `model.stream_chat()`.

```mermaid
sequenceDiagram
    participant Client
    participant create_chat_completion
    participant predict
    participant model.stream_chat
    participant EventSourceResponse
    
    Client->>create_chat_completion: POST with stream=true
    create_chat_completion->>predict: generate(query, history, model_id)
    create_chat_completion->>EventSourceResponse: EventSourceResponse(predict)
    
    Note over predict: Yield initial chunk with role
    predict->>EventSourceResponse: {"delta": {"role": "assistant"}}
    EventSourceResponse->>Client: data: {...}\n\n
    
    predict->>model.stream_chat: Iterate stream_chat(tokenizer, query, history)
    
    loop For each token chunk
        model.stream_chat->>predict: new_response (cumulative)
        Note over predict: Calculate delta:<br/>new_text = response[current_length:]
        predict->>EventSourceResponse: {"delta": {"content": "new_text"}}
        EventSourceResponse->>Client: data: {...}\n\n
    end
    
    Note over predict: Yield final chunk with finish_reason
    predict->>EventSourceResponse: {"delta": {}, "finish_reason": "stop"}
    EventSourceResponse->>Client: data: {...}\n\n
    predict->>EventSourceResponse: [DONE]
    EventSourceResponse->>Client: data: [DONE]\n\n
    
    EventSourceResponse-->>Client: Connection closed
```

**Diagram: Streaming Response Sequence with SSE**

### Key Implementation Details

**Incremental Delta Calculation:** The `predict()` generator tracks `current_length` to extract only new tokens from the cumulative response [openai_api.py:140-147]():
```python
current_length = 0
for new_response, _ in model.stream_chat(tokenizer, query, history):
    if len(new_response) == current_length:
        continue
    new_text = new_response[current_length:]
    current_length = len(new_response)
```

**Response Structure:** Each streaming chunk follows the `chat.completion.chunk` format with:
- Initial chunk: Sets `role: "assistant"` in the delta [openai_api.py:132-138]()
- Content chunks: Contains incremental `content` in the delta [openai_api.py:149-155]()
- Final chunk: Empty delta with `finish_reason: "stop"` [openai_api.py:158-164]()
- Termination: `[DONE]` marker signals stream completion [openai_api.py:165]()

**Sources:** [openai_api.py:129-165](), [openai_api.py:115-117]()

## Application Lifecycle Management

The FastAPI application uses an async context manager to handle GPU memory cleanup when the server shuts down.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
```

This ensures proper cleanup of CUDA resources when the server terminates, preventing memory leaks in production deployments.

**Sources:** [openai_api.py:19-24]()

## CORS Configuration

The server enables Cross-Origin Resource Sharing (CORS) to allow browser-based clients to access the API from different domains:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

This configuration permits requests from any origin, making the API accessible to web applications like ChatGPT-Next-Web.

**Sources:** [openai_api.py:29-35]()

## Deployment

### Basic Deployment

Start the server using the default configuration:

```bash
python openai_api.py
```

The server listens on `0.0.0.0:8000` by default, making it accessible from any network interface. The model is loaded from HuggingFace Hub identifier `THUDM/chatglm2-6b` and placed on CUDA device.

**Implementation:** [openai_api.py:169-177]()

**Sources:** [openai_api.py:169-177](), [README.md:282-284]()

### Multi-GPU Deployment

For models that exceed single GPU memory, uncomment the multi-GPU loading code:

```python
from utils import load_model_on_gpus
model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=2)
```

This uses the `load_model_on_gpus()` utility function to distribute the model across multiple GPUs. For details on multi-GPU configuration, see [Multi-GPU Setup](#3.4.4).

**Sources:** [openai_api.py:172-174]()

### Server Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `host` | `0.0.0.0` | Network interface to bind |
| `port` | `8000` | TCP port for HTTP server |
| `workers` | `1` | Number of uvicorn workers (must be 1 for model sharing) |

**Note:** The `workers` parameter must remain at 1 because the model is loaded globally and cannot be safely shared across multiple worker processes. For horizontal scaling, deploy multiple instances behind a load balancer.

**Sources:** [openai_api.py:177]()

## Client Integration

### OpenAI Python Library

The API is compatible with the official `openai` Python package:

```python
import openai

openai.api_base = "http://localhost:8000/v1"
openai.api_key = "none"

for chunk in openai.ChatCompletion.create(
    model="chatglm2-6b",
    messages=[
        {"role": "user", "content": "你好"}
    ],
    stream=True
):
    if hasattr(chunk.choices[0].delta, "content"):
        print(chunk.choices[0].delta.content, end="", flush=True)
```

**Key points:**
- Set `api_base` to your server URL with `/v1` suffix
- `api_key` is ignored but must be set to any non-empty value
- `model` parameter is accepted but ignored (always uses loaded ChatGLM2-6B)
- Both streaming and non-streaming modes are supported

**Sources:** [README.md:285-300]()

### ChatGPT-Next-Web Integration

The OpenAI-compatible API serves as a drop-in backend for [ChatGPT-Next-Web](https://github.com/Yidadaa/ChatGPT-Next-Web) and similar ChatGPT-based applications. Configure the application to point to `http://localhost:8000` as the API endpoint.

**Sources:** [README.md:281]()

### cURL Examples

**Non-streaming request:**
```bash
curl -X POST "http://localhost:8000/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "chatglm2-6b",
    "messages": [
      {"role": "user", "content": "你好"}
    ],
    "stream": false
  }'
```

**Streaming request:**
```bash
curl -X POST "http://localhost:8000/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "chatglm2-6b",
    "messages": [
      {"role": "user", "content": "你好"}
    ],
    "stream": true
  }' \
  --no-buffer
```

**Sources:** [openai_api.py:97-126]()

## API Documentation

The FastAPI framework automatically generates interactive API documentation accessible at:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

These interfaces provide schema validation, example requests, and an interactive testing environment.

**Sources:** [openai_api.py:4]()

## Limitations and Differences from OpenAI API

While the implementation follows OpenAI's specification, several features are not currently supported:

| Feature | Status | Notes |
|---------|--------|-------|
| `temperature` | Ignored | Parameter accepted but not passed to model |
| `top_p` | Ignored | Parameter accepted but not passed to model |
| `max_length` | Ignored | Parameter accepted but not passed to model |
| `model` selection | Single model | Always uses the loaded ChatGLM2-6B model |
| Function calling | Not supported | Not implemented in ChatGLM2-6B base model |
| System prompts | Prepended to query | System message content is concatenated to first user query |
| Multiple choices | Single choice | Always returns `choices[0]` with `index=0` |

**Sources:** [openai_api.py:62-68](), [openai_api.py:106-107]()

## Credits

This OpenAI-compatible API implementation was contributed by [@hiyouga](https://github.com/hiyouga), enabling seamless integration with ChatGPT-based applications and client libraries.

**Sources:** [README.md:281]()

---

