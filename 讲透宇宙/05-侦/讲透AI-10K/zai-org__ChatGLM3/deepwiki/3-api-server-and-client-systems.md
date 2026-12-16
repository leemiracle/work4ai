<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM3 · page 3 API Server and Client Systems · fetched 2026-11-19 -->

# API Server and Client Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [openai_api_demo/api_server.py](openai_api_demo/api_server.py)
- [openai_api_demo/openai_api_request.py](openai_api_demo/openai_api_request.py)
- [openai_api_demo/utils.py](openai_api_demo/utils.py)

</details>



This document covers the OpenAI-compatible API server implementation and various client interaction patterns for ChatGLM3. The API server provides HTTP endpoints that enable external applications to interact with ChatGLM3 models through standardized interfaces, while client systems demonstrate different ways to consume these APIs.

For information about the underlying model and tokenizer systems that power these APIs, see [Model and Tokenizer System](#2.1). For details about tool integration and function calling capabilities, see [Tool Integration and Function Calling](#6.1).

## System Architecture Overview

The API server and client systems form a layered architecture that enables standardized access to ChatGLM3 models through HTTP endpoints compatible with OpenAI's API format.

**API Server Architecture**
```mermaid
graph TB
    subgraph "FastAPI Application"
        APP["FastAPI app"]
        MIDDLEWARE["CORSMiddleware"]
        LIFESPAN["lifespan context manager"]
    end
    
    subgraph "API Endpoints"
        HEALTH["/health endpoint"]
        MODELS["/v1/models endpoint"]
        CHAT["/v1/chat/completions endpoint"]
        EMBED["/v1/embeddings endpoint"]
    end
    
    subgraph "Core Processing"
        CHAT_PROC["create_chat_completion"]
        STREAM_PRED["predict_stream"]
        PREDICT["predict"]
        PARSE_OUTPUT["parse_output_text"]
    end
    
    subgraph "Model Layer"
        GLM3_MODEL["AutoModel ChatGLM3-6B"]
        TOKENIZER["AutoTokenizer"]
        EMBED_MODEL["SentenceTransformer BGE"]
    end
    
    subgraph "Utility Functions"
        UTILS_PROC["process_response"]
        STREAM_GEN["generate_stream_chatglm3"]
        GEN_CHATGLM3["generate_chatglm3"]
        MSG_PROC["process_chatglm_messages"]
    end
    
    APP --> MIDDLEWARE
    APP --> LIFESPAN
    APP --> HEALTH
    APP --> MODELS
    APP --> CHAT
    APP --> EMBED
    
    CHAT --> CHAT_PROC
    CHAT_PROC --> STREAM_PRED
    CHAT_PROC --> PREDICT
    CHAT_PROC --> PARSE_OUTPUT
    
    STREAM_PRED --> STREAM_GEN
    PREDICT --> STREAM_GEN
    CHAT_PROC --> GEN_CHATGLM3
    
    STREAM_GEN --> GLM3_MODEL
    STREAM_GEN --> TOKENIZER
    GEN_CHATGLM3 --> GLM3_MODEL
    GEN_CHATGLM3 --> TOKENIZER
    
    EMBED --> EMBED_MODEL
    
    CHAT_PROC --> UTILS_PROC
    STREAM_GEN --> MSG_PROC
```

Sources: [openai_api_demo/api_server.py:1-536](), [openai_api_demo/utils.py:1-192]()

## FastAPI Server Implementation

The API server is implemented using FastAPI and provides OpenAI-compatible endpoints for chat completions, embeddings, and model information.

### Core Server Configuration

The server configuration includes environment-based model paths and FastAPI application setup:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `MODEL_PATH` | ChatGLM3 model location | Environment variable or default `THUDM/chatglm3-6b` |
| `TOKENIZER_PATH` | Tokenizer location | Environment variable or inherits from `MODEL_PATH` |
| `EMBEDDING_PATH` | Embedding model location | Environment variable or default `BAAI/bge-m3` |
| `FastAPI app` | Web server framework | CORS enabled for cross-origin requests |
| `lifespan` | Resource management | GPU memory cleanup on shutdown |

**Model Loading and Lifecycle**
```mermaid
graph LR
    subgraph "Environment Variables"
        MODEL_PATH_ENV["MODEL_PATH"]
        TOKENIZER_PATH_ENV["TOKENIZER_PATH"] 
        EMBEDDING_PATH_ENV["EMBEDDING_PATH"]
    end
    
    subgraph "Model Initialization"
        LOAD_TOKENIZER["AutoTokenizer.from_pretrained"]
        LOAD_MODEL["AutoModel.from_pretrained"]
        LOAD_EMBED["SentenceTransformer"]
    end
    
    subgraph "Runtime Objects"
        TOKENIZER_OBJ["tokenizer object"]
        MODEL_OBJ["model object"]
        EMBED_OBJ["embedding_model object"]
    end
    
    subgraph "Lifecycle Management"
        LIFESPAN_MGR["lifespan async context manager"]
        CUDA_CLEANUP["torch.cuda.empty_cache"]
    end
    
    MODEL_PATH_ENV --> LOAD_TOKENIZER
    MODEL_PATH_ENV --> LOAD_MODEL
    EMBEDDING_PATH_ENV --> LOAD_EMBED
    
    LOAD_TOKENIZER --> TOKENIZER_OBJ
    LOAD_MODEL --> MODEL_OBJ
    LOAD_EMBED --> EMBED_OBJ
    
    LIFESPAN_MGR --> CUDA_CLEANUP
```

Sources: [openai_api_demo/api_server.py:54-66](), [openai_api_demo/api_server.py:529-536]()

### API Endpoints

The server exposes four main endpoints following OpenAI API conventions:

#### Health Check Endpoint
- **Route**: `GET /health`
- **Function**: `health()`
- **Purpose**: Service health monitoring
- **Response**: HTTP 200 status

#### Models Endpoint  
- **Route**: `GET /v1/models`
- **Function**: `list_models()`
- **Purpose**: List available models
- **Response**: `ModelList` containing `ModelCard` for `chatglm3-6b`

#### Chat Completions Endpoint
- **Route**: `POST /v1/chat/completions`
- **Function**: `create_chat_completion()`
- **Purpose**: Generate chat responses with optional streaming and tool calling
- **Request Model**: `ChatCompletionRequest`
- **Response Model**: `ChatCompletionResponse`

#### Embeddings Endpoint
- **Route**: `POST /v1/embeddings`
- **Function**: `get_embeddings()`
- **Purpose**: Generate text embeddings using BGE model
- **Request Model**: `EmbeddingRequest`
- **Response Model**: `EmbeddingResponse`

Sources: [openai_api_demo/api_server.py:172-222](), [openai_api_demo/api_server.py:225-341](), [openai_api_demo/api_server.py:178-212]()

### Request Processing Flow

**Chat Completion Processing Pipeline**
```mermaid
graph TD
    subgraph "Request Validation"
        REQ_IN["ChatCompletionRequest"]
        VALIDATE["Message validation"]
        GEN_PARAMS["Generate parameters dict"]
    end
    
    subgraph "Stream Decision"
        STREAM_CHECK{"request.stream?"}
        NON_STREAM["generate_chatglm3"]
        STREAM_FLOW["predict_stream"]
    end
    
    subgraph "Streaming Processing"
        STREAM_GEN["generate_stream_chatglm3"]
        FUNC_CHECK["contains_custom_function"]
        TOOL_PROC["Tool processing"]
        EVENT_RESPONSE["EventSourceResponse"]
    end
    
    subgraph "Non-Streaming Processing"
        PROCESS_RESP["process_response"]
        TOOL_PARSE["Tool call parsing"]
        CHAT_RESP["ChatCompletionResponse"]
    end
    
    subgraph "Utility Layer"
        MSG_PROCESSING["process_chatglm_messages"]
        TOKENIZE["tokenizer.build_chat_input"]
        MODEL_GEN["model.stream_generate"]
    end
    
    REQ_IN --> VALIDATE
    VALIDATE --> GEN_PARAMS
    GEN_PARAMS --> STREAM_CHECK
    
    STREAM_CHECK -->|true| STREAM_FLOW
    STREAM_CHECK -->|false| NON_STREAM
    
    STREAM_FLOW --> STREAM_GEN
    STREAM_GEN --> FUNC_CHECK
    FUNC_CHECK --> TOOL_PROC
    TOOL_PROC --> EVENT_RESPONSE
    
    NON_STREAM --> PROCESS_RESP
    PROCESS_RESP --> TOOL_PARSE
    TOOL_PARSE --> CHAT_RESP
    
    STREAM_GEN --> MSG_PROCESSING
    MSG_PROCESSING --> TOKENIZE
    TOKENIZE --> MODEL_GEN
```

Sources: [openai_api_demo/api_server.py:225-341](), [openai_api_demo/utils.py:45-120](), [openai_api_demo/utils.py:164-167]()

## Client Systems and Integration Patterns

The repository includes several client implementations and integration examples that demonstrate different ways to interact with the API server.

### OpenAI Client Integration

The primary client example uses the official OpenAI Python library, providing seamless integration with existing OpenAI-based applications.

**Client Configuration and Usage**
```mermaid
graph LR
    subgraph "Client Setup"
        BASE_URL["base_url = 'http://127.0.0.1:8000/v1/'"]
        CLIENT_INIT["OpenAI(api_key='EMPTY', base_url=base_url)"]
        CLIENT_OBJ["client object"]
    end
    
    subgraph "API Methods"
        CHAT_COMP["client.chat.completions.create"]
        EMBED_CREATE["client.embeddings.create"]
    end
    
    subgraph "Usage Patterns"
        SIMPLE_CHAT["simple_chat function"]
        FUNC_CHAT["function_chat function"]
        EMBEDDING["embedding function"]
    end
    
    subgraph "Response Handling"
        STREAM_RESP["Streaming response iteration"]
        SINGLE_RESP["Single response extraction"]
        EMBED_RESP["Embedding vector extraction"]
    end
    
    BASE_URL --> CLIENT_INIT
    CLIENT_INIT --> CLIENT_OBJ
    
    CLIENT_OBJ --> CHAT_COMP
    CLIENT_OBJ --> EMBED_CREATE
    
    CHAT_COMP --> SIMPLE_CHAT
    CHAT_COMP --> FUNC_CHAT
    EMBED_CREATE --> EMBEDDING
    
    SIMPLE_CHAT --> STREAM_RESP
    SIMPLE_CHAT --> SINGLE_RESP
    FUNC_CHAT --> SINGLE_RESP
    EMBEDDING --> EMBED_RESP
```

Sources: [openai_api_demo/openai_api_request.py:13-16](), [openai_api_demo/openai_api_request.py:55-84](), [openai_api_demo/openai_api_request.py:86-93]()

### Client Implementation Examples

The client implementations demonstrate three primary interaction patterns:

#### Simple Chat Pattern
- **Function**: `simple_chat(use_stream=True)`
- **Features**: Basic conversation with system prompts
- **Parameters**: Streaming support, temperature, max_tokens, top_p
- **Response**: Text content or streaming chunks

#### Function Calling Pattern  
- **Function**: `function_chat()`
- **Features**: Tool/function calling with structured schemas
- **Tools**: Weather lookup example with location and unit parameters
- **Response**: Function call results with structured parameters

#### Embedding Pattern
- **Function**: `embedding()`
- **Features**: Text embedding generation
- **Model**: Uses BGE embedding model
- **Response**: High-dimensional vector representations

Sources: [openai_api_demo/openai_api_request.py:19-53](), [openai_api_demo/openai_api_request.py:55-84](), [openai_api_demo/openai_api_request.py:86-93]()

## Streaming and Function Call Handling

The API server implements sophisticated streaming and function call handling to support real-time interactions and tool integration.

### Streaming Response Management

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `predict_stream()` | Stream compatibility for function calls | Detects function calls in first 7 characters |
| `predict()` | Standard streaming generator | Yields chat completion chunks |
| `EventSourceResponse` | SSE streaming transport | Server-sent events for real-time responses |
| `contains_custom_function()` | Function call detection | Simple pattern matching for 'get_' prefix |

### Tool Call Processing

The server supports OpenAI-compatible function calling through structured tool definitions and response parsing:

**Tool Call Processing Flow**
```mermaid
graph TD
    subgraph "Tool Definition"
        TOOLS_PARAM["tools parameter in request"]
        TOOL_SCHEMA["Tool schema with name, description, parameters"]
    end
    
    subgraph "Message Processing"
        SYSTEM_MSG["System message with tool descriptions"]
        USER_MSG["User message"]
        CHAT_INPUT["tokenizer.build_chat_input"]
    end
    
    subgraph "Generation and Detection"
        MODEL_GEN["model.stream_generate"]
        FUNC_DETECT["Function call detection"]
        PARSE_FUNC["process_response with use_tool=True"]
    end
    
    subgraph "Response Formatting"
        FUNC_CALL_RESP["FunctionCallResponse object"]
        TOOL_RESULT["Tool execution result"]
        FINAL_RESP["Final response with function call"]
    end
    
    TOOLS_PARAM --> TOOL_SCHEMA
    TOOL_SCHEMA --> SYSTEM_MSG
    SYSTEM_MSG --> CHAT_INPUT
    USER_MSG --> CHAT_INPUT
    
    CHAT_INPUT --> MODEL_GEN
    MODEL_GEN --> FUNC_DETECT
    FUNC_DETECT --> PARSE_FUNC
    
    PARSE_FUNC --> FUNC_CALL_RESP
    FUNC_CALL_RESP --> TOOL_RESULT
    TOOL_RESULT --> FINAL_RESP
```

Sources: [openai_api_demo/utils.py:122-161](), [openai_api_demo/api_server.py:255-291](), [openai_api_demo/utils.py:19-42]()

## Message Format and Protocol Handling

The API server handles message conversion between OpenAI format and ChatGLM3's native conversation format through utility functions.

### Message Processing Pipeline

The `process_chatglm_messages()` function transforms OpenAI-style messages into ChatGLM3-compatible format:

| Input Format | ChatGLM3 Format | Transformation |
|--------------|-----------------|----------------|
| `role: "system"` | `role: "system"` with tools | Adds tool descriptions when tools provided |
| `role: "function"` | `role: "observation"` | Function results become observations |
| `role: "assistant"` with function_call | `role: "assistant"` with metadata | Splits metadata and content |
| Standard user/assistant | Unchanged | Direct mapping |

### Token Management and Limits

The server implements careful token counting and limit management:

- **Input validation**: Checks against `model.config.seq_length`
- **Token counting**: Uses `tiktoken` for embeddings, native tokenizer for chat
- **Usage tracking**: Tracks prompt_tokens, completion_tokens, total_tokens
- **Memory management**: GPU cache cleanup after generation

Sources: [openai_api_demo/utils.py:122-161](), [openai_api_demo/api_server.py:186-212](), [openai_api_demo/utils.py:117-120]()

## Deployment and Configuration

The API server supports flexible deployment configurations through environment variables and runtime parameters.

### Environment Configuration

```bash
# Model paths
MODEL_PATH=THUDM/chatglm3-6b
TOKENIZER_PATH=${MODEL_PATH}  # Defaults to MODEL_PATH
EMBEDDING_PATH=BAAI/bge-m3

# Server configuration
HOST=0.0.0.0
PORT=8000
WORKERS=1
```

### Resource Requirements

| Component | GPU Memory | Purpose |
|-----------|------------|---------|
| ChatGLM3-6B FP16 | 12-13GB | Main language model |
| BGE Embedding Model | 2GB | Text embeddings |
| **Total Recommended** | **14-15GB** | Full API server |

### Startup and Lifecycle

The server initialization follows this sequence:
1. Load tokenizer via `AutoTokenizer.from_pretrained()`
2. Load model via `AutoModel.from_pretrained()` with `device_map="auto"`
3. Load embedding model via `SentenceTransformer()` with `device="cuda"`
4. Start FastAPI server via `uvicorn.run()`
5. Handle cleanup through `lifespan` context manager

Sources: [openai_api_demo/api_server.py:529-536](), [openai_api_demo/api_server.py:26-27](), [openai_api_demo/api_server.py:61-67]()

---

