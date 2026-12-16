<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/HuixiangDou · page 4 Backend Systems · fetched 2026-11-19 -->

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [huixiangdou/__init__.py](huixiangdou/__init__.py)
- [huixiangdou/api_server.py](huixiangdou/api_server.py)
- [huixiangdou/service/llm.py](huixiangdou/service/llm.py)
- [web/config/env.py](web/config/env.py)
- [web/main.py](web/main.py)
- [web/model/integrate.py](web/model/integrate.py)
- [web/orm/redis.py](web/orm/redis.py)
- [web/proxy/logs/work.txt](web/proxy/logs/work.txt)
- [web/proxy/main.py](web/proxy/main.py)
- [web/proxy/test.py](web/proxy/test.py)
- [web/service/access.py](web/service/access.py)

</details>



This document provides an overview of the backend components that power HuixiangDou, focusing on the server architecture, task processing system, API endpoints, and service integrations. For information about frontend interfaces, see [Frontend Systems](#3), and for details about the knowledge retrieval system, see [Knowledge Management](#2.3).

## Architecture Overview

HuixiangDou's backend is built as a distributed system around asynchronous task processing using Redis queues, with several specialized services handling different types of operations.

### Backend Component Architecture

```mermaid
flowchart TB
    subgraph "Frontend Interfaces"
        WebUI["Web UI"]
        Wechat["WeChat"]
        Lark["Lark/Feishu"]
    end

    subgraph "Backend Systems"
        APIServer["API Server (FastAPI)"]
        TaskProcessor["Task Processor"]
        LLMServer["LLM Server"]
        QALibService["QA Library Service"]
        WebSearch["Web Search Service"]
        
        subgraph "Redis Queues"
            TaskQueue["Task Queue"]
            TaskResponseQueue["Task Response Queue"]
            ChatResponseQueue["Chat Response Queue"]
        end
    end

    subgraph "Data Storage"
        Redis[(Redis DB)]
        FeatureStore[(Feature Store)]
    end

    WebUI --> APIServer
    Wechat --> APIServer
    Lark --> APIServer
    
    APIServer --> TaskQueue
    TaskQueue --> TaskProcessor
    TaskProcessor --> TaskResponseQueue
    TaskProcessor --> ChatResponseQueue
    TaskProcessor --> LLMServer
    TaskProcessor --> QALibService
    TaskProcessor --> WebSearch
    TaskProcessor --> FeatureStore
    
    TaskResponseQueue --> APIServer
    ChatResponseQueue --> APIServer
    
    Redis --- TaskQueue
    Redis --- TaskResponseQueue
    Redis --- ChatResponseQueue
```

Sources: [web/proxy/main.py:350-387](), [web/main.py:1-107]()

## API Server

The API server provides RESTful endpoints for interfacing with HuixiangDou's functionality. It is built using FastAPI and serves as the main entry point for all frontend interfaces.

### Server Configuration

The API server runs with the following configuration:

- Default port: 23333 (configurable via environment variables)
- Multiple workers (default: 3)
- CORS enabled for all origins
- JWT-based authentication

```mermaid
flowchart TB
    subgraph "API Server"
        FastAPI["FastAPI App"]
        
        subgraph "Routers"
            AccessAPI["Access API"]
            QALibAPI["QA Library API"] 
            IntegrateAPI["Integration API"]
            StatisticAPI["Statistics API"]
            ChatAPI["Chat API"]
            MessageAPI["Message API"]
        end
        
        subgraph "Middleware"
            TokenMiddleware["Token Middleware"]
            CORSMiddleware["CORS Middleware"]
        end
    end
    
    Client["Client Requests"] --> FastAPI
    FastAPI --> Middleware
    Middleware --> Routers
    
    AccessAPI --> Authentication["Authentication Service"]
    QALibAPI --> QALibService["QA Library Service"]
    ChatAPI --> TaskQueue[(Redis Task Queue)]
    MessageAPI --> NotificationService["Notification Service"]
    IntegrateAPI --> ExternalServices["External Services"]
```

Sources: [web/main.py:7-56]()

### API Endpoints

The API server exposes the following main endpoints:

| Endpoint | Description | Authentication Required |
|----------|-------------|------------------------|
| `/api/v1/access` | Authentication and user management | No |
| `/api/v1/qalib` | QA library management and integration | Yes |
| `/api/v1/statistic` | Usage statistics and analytics | Partial |
| `/api/v1/chat` | Chat interface and history | Yes |
| `/api/v1/message` | Message handling and notifications | No |

Sources: [web/main.py:44-57]()

## Task Processing System

The task processing system is the core component of HuixiangDou's backend, handling asynchronous processing of various operations through Redis queues.

### Redis Queue Architecture

```mermaid
flowchart LR
    APIServer["API Server"] -->|Tasks| TaskQueue[("Task Queue\n(Redis)")]
    
    TaskQueue --> TaskProcessor["Task Processor"]
    
    TaskProcessor -->|Responses| TaskResponseQueue[("Task Response Queue\n(Redis)")]
    TaskProcessor -->|Chat Responses| ChatResponseQueue[("Chat Response Queue\n(Redis)")]
    
    TaskResponseQueue --> APIServer
    ChatResponseQueue --> APIServer
    
    TaskProcessor --> FeatureStore["Feature Store"]
    TaskProcessor --> WebSearchService["Web Search Service"]
    TaskProcessor --> ChatService["Chat Service"]
```

Sources: [web/proxy/main.py:1-20](), [web/proxy/main.py:350-387]()

### Task Types and Processing Flow

The task processing system handles four main types of tasks:

1. **FS_ADD_DOC**: Adding documents to the feature store
2. **FS_UPDATE_SAMPLE**: Updating samples for retrieval model training
3. **FS_UPDATE_PIPELINE**: Updating pipeline configurations (e.g., web search tokens)
4. **CHAT**: Processing chat requests

```mermaid
flowchart TB
    subgraph "Task Processing Pipeline"
        TaskQueue[("Task Queue")]
        
        subgraph "Task Processor"
            ProcessTask["Process Task"]
            TaskRouter{"Task Type?"}
        end
        
        ProcessTask --> TaskRouter
        
        TaskRouter -->|"FS_ADD_DOC"| BuildFeatureStore["Build Feature Store"]
        TaskRouter -->|"FS_UPDATE_SAMPLE"| UpdateSample["Update Sample"]
        TaskRouter -->|"FS_UPDATE_PIPELINE"| UpdatePipeline["Update Pipeline Config"]
        TaskRouter -->|"CHAT"| ChatWithFeatureStore["Chat With Feature Store"]
        
        BuildFeatureStore --> TaskCallback["Task Callback"]
        UpdateSample --> TaskCallback
        UpdatePipeline --> TaskCallback
        ChatWithFeatureStore --> ChatCallback["Chat Callback"]
        
        TaskCallback --> TaskResponseQueue[("Task Response Queue")]
        ChatCallback --> ChatResponseQueue[("Chat Response Queue")]
    end
```

Sources: [web/proxy/main.py:350-387](), [web/proxy/main.py:34-70]()

### Task Processing Implementation

The task processor continuously polls the task queue for new tasks, deserializes them, and routes them to the appropriate handler based on the task type. After processing, it sends responses back through dedicated response queues.

The core task processing loop:

```python
# Simplified representation of the task processing loop
def process():
    que = Queue(name='Task')
    fs_cache = CacheRetriever('config.ini')
    
    while True:
        msg_pop = que.get(timeout=16)
        if msg_pop is None:
            continue
        msg, error = parse_json_str(msg_pop)
        
        if msg.type == TaskCode.FS_ADD_DOC.value:
            build_feature_store(fs_cache, msg.payload)
        elif msg.type == TaskCode.FS_UPDATE_SAMPLE.value:
            update_sample(fs_cache, msg.payload)
        elif msg.type == TaskCode.FS_UPDATE_PIPELINE.value:
            update_pipeline(msg.payload)
        elif msg.type == TaskCode.CHAT.value:
            loop = always_get_an_event_loop()
            loop.run_until_complete(chat_with_featue_store(fs_cache, msg.payload))
```

Sources: [web/proxy/main.py:350-387]()

## QA Library Service

The QA Library Service manages question and answer pairs that form the knowledge base for HuixiangDou. It provides functionality for creating, updating, and querying QA libraries.

### QA Library Creation and Management

```mermaid
flowchart TB
    subgraph "QA Library Service"
        CreateQALib["Create QA Library"]
        InitQALibInfo["Initialize QA Library Info"]
        SetSuffixMapping["Set Suffix to QA Library Mapping"]
        
        AccessInfo[("Access Info DB")]
        QALibInfo[("QA Library Info DB")]
        SuffixMapping[("Suffix Mapping DB")]
    end
    
    LoginService["Login Service"] --> CreateQALib
    CreateQALib --> InitQALibInfo
    InitQALibInfo --> SetSuffixMapping
    
    CreateQALib -->|"Store"| AccessInfo
    InitQALibInfo -->|"Store"| QALibInfo
    SetSuffixMapping -->|"Store"| SuffixMapping
```

Sources: [web/service/access.py:39-71]()

Each QA library has an associated feature store ID, which is used to store the documents and knowledge base. When a user logs in, the system either retrieves their existing QA library or creates a new one if it doesn't exist.

## LLM Integration

HuixiangDou integrates with various Large Language Model (LLM) providers through a unified interface, enabling flexible switching between models and services.

### LLM Server Architecture

```mermaid
flowchart TB
    subgraph "LLM Integration"
        LLMServer["LLM Server"]
        
        subgraph "Backend Management"
            BackendRegistry["Backend Registry"]
            RateLimiter["Rate Limiter (RPM/TPM)"]
            TokenCounter["Token Counter"]
        end
        
        subgraph "LLM Backends"
            Kimi["Kimi API"]
            Step["Step API"]
            DeepSeek["DeepSeek API"]
            ZhipuAI["ZhipuAI"]
            SiliconCloud["SiliconCloud API"]
            Others["Other LLM APIs"]
        end
    end
    
    TaskProcessor["Task Processor"] --> LLMServer
    LLMServer --> BackendRegistry
    BackendRegistry --> LLMBackends{"Select Backend"}
    
    LLMBackends --> Kimi
    LLMBackends --> Step
    LLMBackends --> DeepSeek
    LLMBackends --> ZhipuAI
    LLMBackends --> SiliconCloud
    LLMBackends --> Others
    
    LLMServer --> RateLimiter
    LLMServer --> TokenCounter
```

Sources: [huixiangdou/service/llm.py:65-289]()

### LLM Backend Management

The LLM server supports multiple backends with automatic model selection based on token size requirements:

```python
def choose_model(self, backend: Backend, token_size: int) -> str:
    model = backend.model
    response_reserve_length = 2048
    # Automatically select appropriate model based on token size
    if backend.name == 'kimi' and model == 'auto':
        if token_size <= 8192 - response_reserve_length:
            model = 'moonshot-v1-8k'
        elif token_size <= 32768 - response_reserve_length:
            model = 'moonshot-v1-32k'
        elif token_size <= 128000 - response_reserve_length:
            model = 'moonshot-v1-128k'
        else:
            raise ValueError('Input token length exceeds 128k')
    # Similar logic for other backends...
    return model
```

Sources: [huixiangdou/service/llm.py:104-129]()

### LLM Request Handling

The LLM server handles both regular chat requests and streaming chat requests with retry logic and rate limiting:

- `chat()` - Standard chat request that returns a complete response
- `chat_stream()` - Streaming chat request that yields incremental response chunks

Both methods implement:
- Input token truncation if necessary
- Rate limiting (RPM and TPM)
- Retry logic for failures
- Token counting for usage tracking

Sources: [huixiangdou/service/llm.py:138-288]()

## Web Search Integration

HuixiangDou integrates with web search services to enhance its knowledge base with up-to-date information from the internet.

### Web Search Configuration

Web search integration is configured through the pipeline configuration and can be updated via the task processing system:

```python
def update_pipeline(payload: types.SimpleNamespace):
    fs_id = payload.feature_store_id
    token = payload.web_search_token
    
    # ...
    
    with open(configpath, encoding='utf8') as f:
        config = pytoml.load(f)
    config['web_search']['x_api_key'] = token
    with open(configpath, 'w', encoding='utf8') as f:
        pytoml.dump(config, f)
    task_state(code=ErrorCode.SUCCESS.value,
               state=ErrorCode.SUCCESS.describe())
```

Sources: [web/proxy/main.py:317-347]()

## Environment Configuration

HuixiangDou's backend services are configured through environment variables, which are managed by the `HuixiangDouEnv` class.

Key environment variables include:

| Variable | Description | Default |
|----------|-------------|---------|
| `SERVER_PORT` | API server port | 23333 |
| `JWT_SECRET` | JWT token secret | "HuixiangDou_is_awesome" |
| `REDIS_HOST` | Redis server host | "localhost" |
| `REDIS_PASSWORD` | Redis server password | "default_password" |
| `REDIS_PORT` | Redis server port | 6379 |
| `COOKIE_SECURE` | Use secure cookies | False |

Sources: [web/config/env.py:10-86]()

## Error Handling and Response Codes

The backend uses a standardized error code system to communicate the status of operations:

```mermaid
flowchart TD
    Operation["Operation"] --> Status{"Success?"}
    
    Status -->|"Yes"| SuccessCode["SUCCESS (Code 0)"]
    Status -->|"No"| ErrorType{"Error Type"}
    
    ErrorType -->|"Parameter"| ParameterError["PARAMETER_ERROR"]
    ErrorType -->|"Internal"| InternalError["INTERNAL_ERROR"]
    ErrorType -->|"Timeout"| TimeoutError["TIMEOUT_ERROR"]
    ErrorType -->|"Not Found"| NotFoundError["NOT_FOUND_ERROR"]
    ErrorType -->|"Auth"| AuthError["AUTH_ERROR"]
    
    SuccessCode --> Response["Response with Results"]
    ParameterError --> ErrorResponse["Error Response with Code/Message"]
    InternalError --> ErrorResponse
    TimeoutError --> ErrorResponse
    NotFoundError --> ErrorResponse
    AuthError --> ErrorResponse
```

Sources: [web/proxy/main.py:34-70](), [huixiangdou/__init__.py:4]()

---

The backend systems in HuixiangDou are designed as a modular, asynchronous architecture that efficiently handles various types of requests through specialized components. The use of Redis queues for task processing enables scalability and fault tolerance, while the flexible LLM integration allows for easy switching between different language model providers.

---

