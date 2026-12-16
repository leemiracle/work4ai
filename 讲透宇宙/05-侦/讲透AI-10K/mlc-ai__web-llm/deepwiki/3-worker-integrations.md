<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm · page 3 Worker Integrations · fetched 2026-11-19 -->

# Worker Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extension_service_worker.ts](src/extension_service_worker.ts)
- [src/message.ts](src/message.ts)
- [src/service_worker.ts](src/service_worker.ts)

</details>



This page documents WebLLM's worker integration system, which enables running language models in background threads or persistent service workers to maintain UI responsiveness in web applications. These integrations allow model inference to run outside the main thread, providing better performance and user experience.

For information about the core engine that powers these workers, see [MLCEngine](#2.1).

## Worker Integration Architecture

WebLLM provides three main worker integration options:

```mermaid
graph TB
    subgraph "Worker Options"
        direction TB
        W["Web Worker"] --- SW["Service Worker"]
        SW --- EW["Extension Worker"]
    end
    
    subgraph "Client Side Components"
        direction TB
        WE["WebWorkerMLCEngine"]
        SWE["ServiceWorkerMLCEngine"]
        ESWE["Extension ServiceWorkerMLCEngine"]
    end
    
    subgraph "Worker Side Components"
        direction TB
        WH["WebWorkerMLCEngineHandler"]
        SWH["ServiceWorkerMLCEngineHandler"]
        ESWH["Extension ServiceWorkerMLCEngineHandler"]
    end
    
    W --> WH
    SW --> SWH
    EW --> ESWH
    
    WE -->|"sends WorkerRequest"| W
    W -->|"returns WorkerResponse"| WE
    
    SWE -->|"sends WorkerRequest"| SW
    SW -->|"returns WorkerResponse"| SWE
    
    ESWE -->|"sends WorkerRequest"| EW
    EW -->|"returns WorkerResponse"| ESWE
```

Sources: [src/web_worker.ts](), [src/service_worker.ts:18-149](), [src/extension_service_worker.ts:18-102]()

## Communication Protocol

All worker integrations use a common message protocol for communication:

```mermaid
sequenceDiagram
    participant Client as "Client (Main Thread)"
    participant Worker as "Worker Thread"
    
    Client->>Worker: WorkerRequest {kind, uuid, content}
    Note right of Client: Request types: reload, chatCompletion, etc.
    
    alt One-time response
        Worker->>Client: WorkerResponse {kind: "return", uuid, content}
    else Error response
        Worker->>Client: WorkerResponse {kind: "throw", uuid, content}
    else Progress callback
        Worker->>Client: WorkerResponse {kind: "initProgressCallback", uuid, content}
    else Heartbeat (Service Worker only)
        Worker->>Client: WorkerResponse {kind: "heartbeat", uuid}
    end
```

Sources: [src/message.ts:15-163]()

## Web Worker Integration

The Web Worker integration allows running WebLLM in a dedicated background thread.

### Architecture

```mermaid
classDiagram
    class WebWorkerMLCEngine {
        -ChatWorker worker
        -Map~string, Promise~ pendingRequests
        +reload(modelId, chatOpts)
        +chatCompletion(request)
        +completion(request)
        +embedding(request)
        +onmessage(event)
    }
    
    class WebWorkerMLCEngineHandler {
        -MLCEngine engine
        -Map~string, AsyncGenerator~ generators
        -string[] modelId
        -ChatOptions[] chatOpts
        +onmessage(event)
        +handleTask(uuid, task)
        +postMessage(message)
    }
    
    WebWorkerMLCEngine ..> WebWorkerMLCEngineHandler : communicates via messages
```

### Key Features

1. **Asynchronous Model Loading**: Models are loaded in the background thread
2. **Promise-based Communication**: Uses a UUID-based message system with promises for request handling
3. **Multiple Model Support**: Can load and manage multiple models in the same worker

Sources: [src/web_worker.ts]()

## Service Worker Integration

Service Workers enable persistent background execution, allowing WebLLM models to continue running even when the page is not active.

### Architecture

```mermaid
classDiagram
    class ServiceWorkerMLCEngine {
        -missedHeartbeat
        +constructor(engineConfig, keepAliveMs)
        +onmessage(event)
    }
    
    class ServiceWorkerMLCEngineHandler {
        -Map clientRegistry
        -initRequestUuid
        +constructor()
        +postMessage(message)
        +onmessage(event, onComplete, onError)
    }
    
    class WebWorkerMLCEngine {
        <<parent class>>
    }
    
    class WebWorkerMLCEngineHandler {
        <<parent class>>
    }
    
    WebWorkerMLCEngine <|-- ServiceWorkerMLCEngine : extends
    WebWorkerMLCEngineHandler <|-- ServiceWorkerMLCEngineHandler : extends
    
    ServiceWorkerMLCEngine ..> ServiceWorkerMLCEngineHandler : communicates via messages
```

### Key Features

1. **Persistence**: Continues running in the background even when the browser tab is closed
2. **Heartbeat System**: Uses periodic messages to keep the service worker alive
3. **Client Registry**: Maintains a registry of connected clients to route messages
4. **State Maintenance**: Can maintain model state across page reloads

### Service Worker Lifecycle

```mermaid
stateDiagram-v2
    [*] --> "Create ServiceWorkerMLCEngine"
    "Create ServiceWorkerMLCEngine" --> "Register with ServiceWorker API"
    "Register with ServiceWorker API" --> "Connect to ServiceWorker"
    "Connect to ServiceWorker" --> "Load Model"
    "Load Model" --> "Ready"
    
    "Ready" --> "Process Requests"
    "Process Requests" --> "Ready"
    
    "Ready" --> "Send Heartbeat" : Every keepAliveMs
    "Send Heartbeat" --> "Ready"
    
    "Ready" --> "Disconnect"
    "Disconnect" --> [*]
```

Sources: [src/service_worker.ts:18-253]()

## Chrome Extension Integration

A specialized version of the Service Worker integration designed for Chrome extensions.

### Architecture

```mermaid
classDiagram
    class ServiceWorkerMLCEngine {
        -port
        -extensionId
        +constructor(engineConfig, keepAliveMs)
    }
    
    class ServiceWorkerMLCEngineHandler {
        -port
        +constructor(port)
        +setPort(port)
        +onPortDisconnect(port)
        +onmessage(event)
    }
    
    class PortAdapter {
        -port
        -_onmessage
        +constructor(port)
        +handleMessage(message)
        +onmessage
        +postMessage(message)
    }
    
    ServiceWorkerMLCEngine -- PortAdapter : uses
    ServiceWorkerMLCEngine ..> ServiceWorkerMLCEngineHandler : communicates via Port
```

### Key Features

1. **Chrome Extension API Integration**: Uses Chrome's `runtime.connect` API
2. **Port-based Communication**: Communicates via Chrome extension messaging ports
3. **Extension ID Support**: Optionally connects to external extensions via their ID
4. **Disconnect Callback**: Provides a callback mechanism when the port disconnects

Sources: [src/extension_service_worker.ts:1-195]()

## Creating Worker Instances

WebLLM provides factory functions to create each type of worker:

| Worker Type | Factory Function | Source File |
|-------------|------------------|-------------|
| Web Worker | `CreateWebWorkerMLCEngine` | web_worker.ts |
| Service Worker | `CreateServiceWorkerMLCEngine` | service_worker.ts |
| Extension Worker | `CreateServiceWorkerMLCEngine` | extension_service_worker.ts |

### Usage Example for Service Worker

The following outlines how to integrate a service worker with WebLLM:

1. Register a service worker in your web application
2. Create a ServiceWorkerMLCEngine instance
3. Use it like a regular MLCEngine

Sources: [src/service_worker.ts:192-213]()

## Request Handling Flow

```mermaid
flowchart TB
    subgraph "Client Side"
        A["Client calls method on MLCEngine"]
        B["WebWorkerMLCEngine creates WorkerRequest"]
        C["WebWorkerMLCEngine posts message to worker"]
        G["Client receives result or error"]
    end
    
    subgraph "Worker Side"
        D["Worker receives message"]
        E["*MLCEngineHandler processes request"]
        F["*MLCEngineHandler sends WorkerResponse"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

## Message Types

The worker integrations handle various message types:

| Request Kind | Description | Used In |
|--------------|-------------|---------|
| reload | Load or reload models | All workers |
| chatCompletionNonStreaming | Process non-streaming chat completion | All workers |
| chatCompletionStreamInit | Initialize streaming chat completion | All workers |
| completionStreamNextChunk | Get next chunk from streaming completion | All workers |
| keepAlive | Keep service worker active | Service/Extension workers |
| runtimeStatsText | Get runtime statistics | All workers |
| interruptGenerate | Interrupt ongoing generation | All workers |
| embedding | Generate embeddings | All workers |

Sources: [src/message.ts:18-37]()

## Comparison of Worker Types

| Feature | Web Worker | Service Worker | Extension Worker |
|---------|------------|----------------|------------------|
| Persistence | ❌ Terminates when page closes | ✅ Can persist after page closes | ✅ Can persist throughout browser session |
| Keep-alive | ❌ Not needed | ✅ Periodic heartbeat | ✅ Periodic heartbeat |
| Client tracking | ❌ Single client | ✅ Multiple clients | ✅ Multiple clients |
| Installation | No extra steps | Requires service worker registration | Requires Chrome extension |
| Use case | Complex web apps | PWAs, offline-capable apps | Browser extensions |

Sources: [src/web_worker.ts](), [src/service_worker.ts:18-253](), [src/extension_service_worker.ts:18-195]()

---

