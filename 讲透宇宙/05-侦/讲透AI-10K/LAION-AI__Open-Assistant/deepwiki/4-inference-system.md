<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/Open-Assistant · page 4 Inference System · fetched 2026-11-19 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/full-dev-setup.sh](inference/full-dev-setup.sh)
- [inference/server/main.py](inference/server/main.py)
- [inference/server/oasst_inference_server/auth.py](inference/server/oasst_inference_server/auth.py)
- [inference/server/oasst_inference_server/chat_repository.py](inference/server/oasst_inference_server/chat_repository.py)
- [inference/server/oasst_inference_server/database.py](inference/server/oasst_inference_server/database.py)
- [inference/server/oasst_inference_server/deps.py](inference/server/oasst_inference_server/deps.py)
- [inference/server/oasst_inference_server/models/chat.py](inference/server/oasst_inference_server/models/chat.py)
- [inference/server/oasst_inference_server/models/worker.py](inference/server/oasst_inference_server/models/worker.py)
- [inference/server/oasst_inference_server/queueing.py](inference/server/oasst_inference_server/queueing.py)
- [inference/server/oasst_inference_server/routes/auth.py](inference/server/oasst_inference_server/routes/auth.py)
- [inference/server/oasst_inference_server/routes/chats.py](inference/server/oasst_inference_server/routes/chats.py)
- [inference/server/oasst_inference_server/routes/workers.py](inference/server/oasst_inference_server/routes/workers.py)
- [inference/server/oasst_inference_server/schemas/chat.py](inference/server/oasst_inference_server/schemas/chat.py)
- [inference/server/oasst_inference_server/settings.py](inference/server/oasst_inference_server/settings.py)
- [inference/server/oasst_inference_server/user_chat_repository.py](inference/server/oasst_inference_server/user_chat_repository.py)
- [inference/server/oasst_inference_server/worker_utils.py](inference/server/oasst_inference_server/worker_utils.py)
- [inference/server/requirements.txt](inference/server/requirements.txt)
- [inference/text-client/__main__.py](inference/text-client/__main__.py)
- [inference/worker/__main__.py](inference/worker/__main__.py)
- [inference/worker/chat_chain.py](inference/worker/chat_chain.py)
- [inference/worker/chat_chain_prompts.py](inference/worker/chat_chain_prompts.py)
- [inference/worker/chat_chain_utils.py](inference/worker/chat_chain_utils.py)
- [inference/worker/requirements.txt](inference/worker/requirements.txt)
- [inference/worker/settings.py](inference/worker/settings.py)
- [inference/worker/utils.py](inference/worker/utils.py)
- [inference/worker/work.py](inference/worker/work.py)
- [oasst-shared/oasst_shared/model_configs.py](oasst-shared/oasst_shared/model_configs.py)
- [oasst-shared/oasst_shared/schemas/inference.py](oasst-shared/oasst_shared/schemas/inference.py)

</details>



The Inference System is the component of Open Assistant responsible for serving real-time AI-generated responses to user queries. It processes user messages through language models, manages workers that run these models, coordinates chat sessions, and handles streaming of generated responses. This page documents the architecture, components, and flow of the Inference System.

For information about how models are trained, see [Model Training](#5). For details on the web frontend that connects to this system, see [Web Frontend](#2).

## Architecture Overview

The Inference System consists of two main components:

1. **Inference Server**: A FastAPI application that handles client requests, manages chat sessions, and coordinates work distribution.
2. **Worker Nodes**: Processes that run language models to generate responses based on chat history.

These components communicate through WebSockets and use Redis for work distribution and response streaming.

```mermaid
graph TD
    subgraph "Inference System Architecture"
        Client["Client/Frontend"] --> |"Chat API\nRequests"| Server
        
        subgraph "Server Components"
            Server["Inference Server\nFastAPI + Redis"] --> |"Queue\nWork"| WorkQueue["Redis Work Queues"]
            Server --> DB[(PostgreSQL\nDatabase)]
            Server --> MsgQueue["Redis Message Queues"]
        end
        
        WorkQueue --> |"Dequeue\nWork"| Workers
        Workers["Worker Nodes"] --> |"Stream\nTokens"| MsgQueue
        MsgQueue --> |"Stream\nEvents"| Server
        Server --> |"Stream\nSSE Response"| Client
        
        Workers --> |"Generate\nText"| ModelServer["Model Inference\nService"]
        Workers --> |Optional| SafetyServer["Safety\nService"]
    end
```

Sources: 
- [inference/server/main.py:1-151]()
- [inference/worker/__main__.py:1-133]()
- [inference/server/oasst_inference_server/routes/chats.py:1-382]()

## Inference Protocol

The Inference System uses a well-defined protocol for communication between components. This protocol is version-controlled to ensure compatibility between server and workers.

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Server as "Inference Server"
    participant WorkQueue as "Redis Work Queue"
    participant Worker as "Worker Node"
    participant Model as "Model Server"
    participant MsgQueue as "Redis Message Queue"
    
    Client->>Server: POST /chats/{chat_id}/assistant_message
    Server->>DB: Create pending assistant message
    Server->>WorkQueue: Enqueue message_id with compat_hash
    Server->>Client: Return message with pending state
    
    Client->>Server: GET /chats/{chat_id}/messages/{message_id}/events
    Server->>Client: SSE Connection Established
    
    Worker->>WorkQueue: Poll for work
    WorkQueue->>Worker: message_id
    Worker->>Server: Request work details via WebSocket
    Server->>Worker: WorkRequest with thread history
    
    Worker->>Model: Request text generation
    
    loop Token Generation
        Model->>Worker: Generated token
        Worker->>Server: TokenResponse via WebSocket
        Server->>MsgQueue: Enqueue token event
        Server->>Client: Stream token event via SSE
    end
    
    Model->>Worker: Generation complete
    Worker->>Server: GeneratedTextResponse via WebSocket
    Server->>DB: Update message as complete
    Server->>MsgQueue: Enqueue completion event
    Server->>Client: Stream completion event via SSE
```

Sources:
- [oasst-shared/oasst_shared/schemas/inference.py:1-414]()
- [inference/server/oasst_inference_server/routes/workers.py:1-447]()
- [inference/server/oasst_inference_server/routes/chats.py:131-301]()

## Communication Protocol

The system uses a standardized schema-based communication protocol defined in `inference.py`. The protocol version is checked during worker connection to ensure compatibility.

Key message types include:

| Request Type | Description | Source |
|--------------|-------------|--------|
| WorkRequest | Request for a worker to generate text | inference.py:294-301 |
| PingRequest | Health check for workers | inference.py:304-306 |
| TerminateRequest | Signal to shut down worker | inference.py:321-323 |

| Response Type | Description | Source |
|---------------|-------------|--------|
| TokenResponse | Single token from generation | inference.py:351-356 |
| GeneratedTextResponse | Complete generated text | inference.py:358-363 |
| SafePromptResponse | Response after safety filtering | inference.py:334-340 |
| ErrorResponse | Error information | inference.py:377-381 |

Sources:
- [oasst-shared/oasst_shared/schemas/inference.py:13-414]()
- [inference/worker/__main__.py:24-25]()

## Inference Server

The Inference Server is a FastAPI application that handles API requests, manages the database, and coordinates workers.

### Server Components

```mermaid
graph TD
    subgraph "Inference Server Components"
        API["FastAPI Application"]
        API --> Routes
        
        subgraph "Routes"
            ChatRouter["Chats Router\n/chats/*"]
            WorkerRouter["Workers Router\n/workers/*"]
            ConfigRouter["Configs Router"]
            AuthRouter["Auth Router"]
        end
        
        API --> Middleware
        
        subgraph "Middleware"
            CORS["CORS"]
            Session["Session"]
            RateLimiter["Rate Limiter"]
        end
        
        API --> DB[(PostgreSQL\nDatabase)]
        API --> Redis[("Redis\nfor queues")]
        
        ChatRouter --> ChatRepo["Chat Repository"]
        ChatRouter --> UserChatRepo["User Chat Repository"]
        WorkerRouter --> WorkerMgmt["Worker Management"]
        
        ChatRepo --> DB
        UserChatRepo --> ChatRepo
        WorkerMgmt --> Redis
    end
```

Sources:
- [inference/server/main.py:20-144]()
- [inference/server/oasst_inference_server/routes/chats.py:15-381]()
- [inference/server/oasst_inference_server/routes/workers.py:28-447]()

### Server Settings

The server behavior is controlled by numerous settings in `settings.py`, including:

- Redis configuration for queues
- Rate limiting parameters
- Database connection details
- Authentication settings
- Queue and message timeout settings

Sources:
- [inference/server/oasst_inference_server/settings.py:1-132]()

### Database Models

Key database models for the Inference System:

| Model | Description |
|-------|-------------|
| DbChat | Represents a chat session |
| DbMessage | Message in a chat (prompter or assistant) |
| DbWorker | Worker registration information |
| DbUser | User information |

Sources:
- [inference/server/oasst_inference_server/models/chat.py:1-118]()
- [inference/server/oasst_inference_server/models/worker.py:14-66]()

## Chat Processing Flow

### Message States

A message in the system progresses through several states:

```mermaid
stateDiagram-v2
    [*] --> manual: User creates prompter message
    manual --> pending: Create assistant message
    pending --> in_progress: Worker starts processing
    in_progress --> complete: Generation finished
    in_progress --> aborted_by_worker: Error in worker
    pending --> cancelled: User cancels or creates new request
    pending --> timeout: Message times out
```

Sources:
- [oasst-shared/oasst_shared/schemas/inference.py:234-241]()
- [inference/server/oasst_inference_server/chat_repository.py:40-118]()

### Creating Assistant Messages

When a user sends a message, the server:

1. Creates a new assistant message in the `pending` state
2. Determines which worker type can handle it (compatibility hash)
3. Enqueues the message ID in the appropriate work queue
4. Returns the pending message to the client
5. Client opens an SSE connection to stream the response

Sources:
- [inference/server/oasst_inference_server/routes/chats.py:130-168]()
- [inference/server/oasst_inference_server/user_chat_repository.py:168-239]()

### Streaming Message Generation

The message generation flow:

1. Client establishes SSE connection
2. Server sends position in queue
3. Worker dequeues message ID, requests work details
4. Server sends thread history to worker
5. Worker processes the request, streams tokens
6. Server forwards tokens to client
7. Worker sends completion, server updates message state

Sources:
- [inference/server/oasst_inference_server/routes/chats.py:193-301]()
- [inference/server/oasst_inference_server/routes/workers.py:88-273]()

## Worker System

Workers connect to the Inference Server via WebSockets and process inference requests.

### Worker Components

```mermaid
graph TD
    subgraph "Worker Components"
        Main["Worker Main Loop"]
        Main --> WebSocketClient["WebSocket Client"]
        Main --> TokenizerMgmt["Tokenizer Management"]
        
        WebSocketClient <--> Request["Request Handling"]
        WebSocketClient <--> Response["Response Management"]
        
        Request --> WorkHandler["Work Request Handler"]
        WorkHandler --> ModelInterface["Model Interface"]
        WorkHandler --> SafetyCheck["Safety Check\n(Optional)"]
        WorkHandler --> PluginHandler["Plugin Handler\n(Optional)"]
        
        ModelInterface --> TextGeneration["Text Generation\nRequests"]
        
        TokenBuffer["Token Buffer"] --> Response
    end
```

Sources:
- [inference/worker/__main__.py:23-133]()
- [inference/worker/work.py:24-310]()
- [inference/worker/utils.py:37-67]()

### Worker Configuration

Workers are configured with:

- Model settings from `ModelConfig`
- Connection details to the Inference Server
- API keys for authentication
- Safety settings (optional)
- Plugin settings (optional)

Sources:
- [inference/worker/settings.py:1-37]()
- [oasst-shared/oasst_shared/model_configs.py:4-158]()
- [inference/worker/__main__.py:55-76]()

### Work Processing

The work processing flow:

1. Worker receives a `WorkRequest` from the server
2. Worker prepares the prompt based on chat history
3. Worker checks safety if enabled
4. Worker processes plugins if present
5. Worker sends the prompt to the model service
6. Worker streams tokens back to the server
7. Worker sends completion message

Sources:
- [inference/worker/work.py:98-225]()
- [inference/worker/utils.py:108-166]()

### Safety Checking

If safety checking is enabled:

1. Worker sends prompt to safety service
2. Safety service returns a safety label and rule of thumb
3. If safety is triggered, the prompt is modified
4. Worker informs server of the safety intervention

Sources:
- [inference/worker/work.py:125-145]()
- [inference/worker/work.py:74-87]()

## Queue Management

The system uses Redis for queue management with several queue types:

```mermaid
graph TD
    subgraph "Redis Queue System"
        Redis[("Redis Database")]
        
        Redis --> WorkQueues["Work Queues\nwork:{compat_hash}"]
        Redis --> MessageQueues["Message Queues\nmessage:{message_id}"]
        Redis --> SessionStore["Worker Sessions\nworker_session:{id}"]
        Redis --> CounterStore["Counters\nctr_enq/ctr_deq"]
        Redis --> PositionStore["Position Tracking\npos:{message_id}"]
    end
    
    Server["Inference Server"] --> |"Enqueue work"| WorkQueues
    Server --> |"Store/read sessions"| SessionStore
    Server --> |"Dequeue message events"| MessageQueues
    
    Workers["Worker Nodes"] --> |"Dequeue work"| WorkQueues
    Workers --> |"Enqueue message events"| MessageQueues
    
    Client["Client"] --> |"SSE Connection"| Server
```

Sources:
- [inference/server/oasst_inference_server/queueing.py:1-93]()
- [inference/server/oasst_inference_server/routes/workers.py:209-216]()
- [inference/server/oasst_inference_server/routes/chats.py:209-236]()

### Queue Types

| Queue Type | Purpose | Key Format |
|------------|---------|------------|
| Work Queue | Distribute work to compatible workers | `work:{compat_hash}` |
| Message Queue | Stream events for a specific message | `message:{message_id}` |
| Compliance Queue | Handle worker compliance checks | `compliance:{worker_id}` |

Sources:
- [inference/server/oasst_inference_server/queueing.py:74-92]()

## Plugin System

The Inference System supports plugins that provide external capabilities to the language model.

### Plugin Flow

When a plugin is used:

1. Worker receives work request with plugin configuration
2. Worker prepares tools based on plugin OpenAPI spec
3. Worker uses a specialized prompt template for plugin usage
4. Worker executes the language model in a thought-action-observation loop
5. Worker makes HTTP requests to the plugin when needed
6. Worker streams intermediate plugin steps to the client
7. After reaching a conclusion or max depth, worker generates final response

Sources:
- [inference/worker/chat_chain.py:104-307]()
- [inference/worker/chat_chain_utils.py:237-320]()

## Deployment Configuration

The Inference System can be deployed with different model configurations:

```mermaid
graph TD
    subgraph "Deployment Configuration"
        Config["Model Config"] --> |"Controls"| ModelParams["Model Parameters\n- max_input_length\n- max_total_length\n- quantized"]
        
        Config --> |"Determines"| CompatHash["Compatibility Hash\n{model_id}-{max_total_length}-{max_input_length}-{quantization}"]
        
        CompatHash --> |"Used for"| WorkerMatching["Worker-Work Matching"]
        
        Config --> ModelType["Model Type\n- LLaMA\n- Lorem (test)"]
    end
```

Sources:
- [oasst-shared/oasst_shared/model_configs.py:4-21]()
- [oasst-shared/oasst_shared/model_configs.py:23-158]()
- [inference/full-dev-setup.sh:1-48]()

## Development Setup

For development and testing, a script is provided to set up all components:

```bash
export MODEL_CONFIG_NAME=distilgpt2
./inference/full-dev-setup.sh
```

This script starts:
- PostgreSQL database
- Redis instance
- Text generation inference service
- Inference server
- Text client
- Worker instances

Sources:
- [inference/full-dev-setup.sh:1-48]()

## Authentication System

The Inference System includes an authentication system to secure access:

- OAuth-based authentication for users (Discord, GitHub, Google)
- API key authentication for workers
- Token-based auth with refresh capability
- Rate limiting to prevent abuse

Sources:
- [inference/server/oasst_inference_server/auth.py:1-189]()
- [inference/server/oasst_inference_server/routes/auth.py:1-270]()

---

