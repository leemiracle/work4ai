<!-- source: DeepWiki mcp.deepwiki.com · repo gradio-app/gradio · page 4 Client Libraries · fetched 2026-11-19 -->

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/smooth-gifts-accept.md](.changeset/smooth-gifts-accept.md)
- [client/js/src/client.ts](client/js/src/client.ts)
- [client/js/src/globals.d.ts](client/js/src/globals.d.ts)
- [client/js/src/helpers/api_info.ts](client/js/src/helpers/api_info.ts)
- [client/js/src/helpers/init_helpers.ts](client/js/src/helpers/init_helpers.ts)
- [client/js/src/test/api_info.test.ts](client/js/src/test/api_info.test.ts)
- [client/js/src/test/handlers.ts](client/js/src/test/handlers.ts)
- [client/js/src/test/init_helpers.test.ts](client/js/src/test/init_helpers.test.ts)
- [client/js/src/test/typing.test.ts](client/js/src/test/typing.test.ts)
- [client/js/src/test/upload_files.test.ts](client/js/src/test/upload_files.test.ts)
- [client/js/src/types.ts](client/js/src/types.ts)
- [client/js/src/utils/duplicate.ts](client/js/src/utils/duplicate.ts)
- [client/js/src/utils/predict.ts](client/js/src/utils/predict.ts)
- [client/js/src/utils/submit.ts](client/js/src/utils/submit.ts)
- [client/python/CHANGELOG.md](client/python/CHANGELOG.md)
- [client/python/gradio_client/CHANGELOG.md](client/python/gradio_client/CHANGELOG.md)
- [client/python/gradio_client/client.py](client/python/gradio_client/client.py)
- [client/python/gradio_client/package.json](client/python/gradio_client/package.json)
- [client/python/gradio_client/utils.py](client/python/gradio_client/utils.py)
- [client/python/test/conftest.py](client/python/test/conftest.py)
- [client/python/test/test_client.py](client/python/test/test_client.py)
- [client/python/test/test_utils.py](client/python/test/test_utils.py)
- [globals.d.ts](globals.d.ts)
- [gradio/server_messages.py](gradio/server_messages.py)
- [js/statustracker/static/ToastContent.svelte](js/statustracker/static/ToastContent.svelte)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the client libraries that enable programmatic interaction with Gradio applications. Gradio provides two client libraries:

- **Python Client** (`gradio_client`) - Detailed in [Python Client](#4.1)
- **JavaScript Client** (`@gradio/client`) - Detailed in [JavaScript Client](#4.2)

Both clients allow developers to call Gradio app endpoints programmatically, handle streaming responses, upload/download files, and monitor execution status. For information about how Gradio apps expose their APIs, see [Routes and Server](#2.5).

## Overview

The client libraries provide a programmatic interface to interact with any Gradio application, whether hosted locally, on Hugging Face Spaces, or on custom servers. They abstract away the complexity of HTTP requests, Server-Sent Events (SSE) communication, file handling, and authentication.

### Key Features

Both client libraries share the following capabilities:

| Feature | Description |
|---------|-------------|
| **Connection Management** | Connect to Gradio apps via URL or Space name |
| **Prediction Methods** | `predict()` for blocking calls, `submit()` for background jobs |
| **File Handling** | Automatic upload/download of files with local caching |
| **Authentication** | Support for HTTP auth and HuggingFace tokens |
| **Status Tracking** | Real-time status updates via SSE |
| **API Introspection** | `view_api()` to discover available endpoints |
| **Session Management** | Maintain state across multiple calls |

Sources: [client/python/gradio_client/client.py:60-76](), [client/js/src/client.ts:44-54]()

## Client Architecture

The following diagram shows how client libraries fit into the Gradio ecosystem:

```mermaid
graph TB
    subgraph "Client Libraries"
        PythonClient["Python Client<br/>gradio_client.Client<br/>class"]
        JSClient["JavaScript Client<br/>@gradio/client<br/>Client class"]
    end
    
    subgraph "Client Core Methods"
        Predict["predict()<br/>Blocking call"]
        Submit["submit()<br/>Background job"]
        ViewAPI["view_api()<br/>Introspection"]
        Upload["upload_files()<br/>File handling"]
    end
    
    subgraph "Communication Layer"
        HTTP["HTTP Requests<br/>/api/predict<br/>/queue/join"]
        SSE["Server-Sent Events<br/>/queue/data<br/>Status streaming"]
        FileUpload["File Upload<br/>/upload"]
    end
    
    subgraph "Gradio Server"
        Routes["FastAPI Routes<br/>App class"]
        Queue["Event Queue<br/>Processing"]
        Components["Component System<br/>Preprocessing"]
    end
    
    PythonClient --> Predict
    PythonClient --> Submit
    PythonClient --> ViewAPI
    PythonClient --> Upload
    
    JSClient --> Predict
    JSClient --> Submit
    JSClient --> ViewAPI
    JSClient --> Upload
    
    Predict --> HTTP
    Submit --> SSE
    ViewAPI --> HTTP
    Upload --> FileUpload
    
    HTTP --> Routes
    SSE --> Routes
    FileUpload --> Routes
    
    Routes --> Queue
    Routes --> Components
```

**Client Architecture Overview**

This diagram maps the client library classes and methods to the underlying communication protocols and server components.

Sources: [client/python/gradio_client/client.py:61-76](), [client/js/src/client.ts:44-148](), [client/js/src/utils/submit.ts:31-38]()

## Connection and Initialization

Both clients follow a similar initialization pattern:

### Python Client Initialization

The Python `Client` class accepts a source URL or Space name and initializes connection to the Gradio app:

```mermaid
graph LR
    Init["Client.__init__()"] --> ParseSrc["Parse src parameter"]
    ParseSrc --> CheckSpace["Check if HF Space"]
    CheckSpace --> |"Space name"| SpaceURL["_space_name_to_src()"]
    CheckSpace --> |"URL"| DirectURL["Use URL directly"]
    SpaceURL --> GetConfig["_get_config()"]
    DirectURL --> GetConfig
    GetConfig --> GetAPIInfo["_get_api_info()"]
    GetAPIInfo --> CreateEndpoints["Create Endpoint objects"]
    CreateEndpoints --> StartHeartbeat["Start heartbeat thread"]
```

**Python Client Initialization Flow**

Sources: [client/python/gradio_client/client.py:78-211]()

### JavaScript Client Initialization

The JavaScript client uses a static `connect()` method to create and initialize instances:

```mermaid
graph LR
    Connect["Client.connect()"] --> Constructor["new Client()"]
    Constructor --> Init["init()"]
    Init --> ResolveAuth["resolve_cookies()"]
    ResolveAuth --> ResolveConfig["_resolve_config()"]
    ResolveConfig --> ResolveHeartbeat["_resolve_heartbeat()"]
    ResolveHeartbeat --> ViewAPI["view_api()"]
    ViewAPI --> MapIDs["map_names_to_ids()"]
```

**JavaScript Client Initialization Flow**

Sources: [client/js/src/client.ts:186-224](), [client/js/src/client.ts:264-276]()

## Prediction Methods

Both clients provide two primary methods for invoking Gradio endpoints:

### predict() - Blocking Call

The `predict()` method makes a synchronous call and blocks until the result is ready:

| Aspect | Python | JavaScript |
|--------|--------|------------|
| Method Signature | `predict(*args, api_name, fn_index, headers, **kwargs)` | `predict(endpoint, data, event_data)` |
| Return Type | `Any` (direct result) | `Promise<PredictReturn>` |
| Implementation | Calls `submit().result()` | Uses `post_data()` for non-queued |
| File Path | [client/python/gradio_client/client.py:471-498]() | [client/js/src/utils/predict.ts]() |

Sources: [client/python/gradio_client/client.py:471-498](), [client/js/src/client.ts:178-182]()

### submit() - Asynchronous Job

The `submit()` method returns a `Job` object (Python) or `SubmitIterable` (JavaScript) that can be used to track progress and retrieve results:

```mermaid
graph TB
    Submit["submit()"] --> CreateJob["Create Job object"]
    CreateJob --> InferFnIndex["_infer_fn_index()"]
    InferFnIndex --> ConstructArgs["construct_args()"]
    ConstructArgs --> MakeEndToEnd["endpoint.make_end_to_end_fn()"]
    MakeEndToEnd --> ExecutorSubmit["executor.submit()"]
    ExecutorSubmit --> Job["Return Job/SubmitIterable"]
    
    Job --> Status["job.status()"]
    Job --> Result["job.result()"]
    Job --> Cancel["job.cancel()"]
    Job --> Outputs["job.outputs()"]
```

**Submit Method Flow**

Sources: [client/python/gradio_client/client.py:511-589](), [client/js/src/utils/submit.ts:31-137]()

## Communication Protocols

The client libraries support multiple protocols for communicating with Gradio servers:

### Protocol Support Matrix

| Protocol | Python Client | JavaScript Client | Use Case |
|----------|--------------|-------------------|----------|
| `sse` | ✓ | ✓ | Legacy SSE v0 |
| `sse_v1` | ✓ | ✓ | SSE with single stream |
| `sse_v2` | ✓ | ✓ | SSE with diff streaming |
| `sse_v2.1` | ✓ | ✓ | SSE v2 improvements |
| `sse_v3` | ✓ | ✓ | Latest SSE protocol |
| `ws` | Deprecated | Not supported | WebSocket (legacy) |

Sources: [client/python/gradio_client/client.py:163-165](), [client/js/src/types.ts:197]()

### Server-Sent Events (SSE) Flow

Both clients use SSE for streaming responses and status updates:

```mermaid
sequenceDiagram
    participant Client
    participant QueueJoin as "/queue/join"
    participant QueueData as "/queue/data"
    participant SSEStream as "SSE Stream"
    
    Client->>QueueJoin: POST data + session_hash
    QueueJoin-->>Client: event_id
    Client->>SSEStream: GET /queue/data?session_hash
    
    loop Status Updates
        SSEStream-->>Client: estimation message
        SSEStream-->>Client: process_starts message
        SSEStream-->>Client: progress message (optional)
        SSEStream-->>Client: process_generating (for generators)
    end
    
    SSEStream-->>Client: process_completed message
    Client->>Client: Close stream
```

**SSE Communication Pattern**

Sources: [client/python/gradio_client/utils.py:484-570](), [client/js/src/utils/submit.ts:387-476]()

## File Handling

Both clients provide automatic file upload and download capabilities:

### File Upload Process

```mermaid
graph LR
    FileData["FileData object"] --> CheckLocal["Check if local file"]
    CheckLocal --> |"Local"| ReadFile["Read file to bytes"]
    CheckLocal --> |"URL"| DownloadFile["Download from URL"]
    ReadFile --> UploadEndpoint["/upload endpoint"]
    DownloadFile --> UploadEndpoint
    UploadEndpoint --> ServerStorage["Server file storage"]
    ServerStorage --> ReturnPath["Return file path"]
```

**File Upload Flow**

The Python client uses `handle_file()` to wrap file paths:

```python
from gradio_client import Client, handle_file

client = Client("space_name")
result = client.predict(
    handle_file("path/to/image.jpg"),
    api_name="/predict"
)
```

Sources: [client/python/gradio_client/client.py:356-365](), [client/js/src/upload.ts](), [client/js/src/utils/upload_files.ts:5-64]()

### File Download Process

When the server returns file references, clients automatically download them to a local cache directory:

| Client | Default Location | Configuration |
|--------|-----------------|---------------|
| Python | `GRADIO_TEMP_DIR` or `/tmp/gradio` | `download_files` parameter |
| JavaScript | Browser-dependent | N/A (in-memory) |

Sources: [client/python/gradio_client/client.py:55-57](), [client/python/gradio_client/client.py:88-132]()

## Status Tracking

Clients provide real-time status updates for submitted jobs through the `JobStatus` system:

### Status Update Types

```mermaid
graph TB
    Start["Job Submitted"] --> Starting["Status.STARTING"]
    Starting --> JoiningQueue["Status.JOINING_QUEUE"]
    JoiningQueue --> InQueue["Status.IN_QUEUE"]
    InQueue --> SendingData["Status.SENDING_DATA"]
    SendingData --> Processing["Status.PROCESSING"]
    Processing --> Progress["Status.PROGRESS<br/>(optional)"]
    Progress --> Iterating["Status.ITERATING<br/>(for generators)"]
    Iterating --> Finished["Status.FINISHED"]
    Processing --> Finished
    
    InQueue --> Cancelled["Status.CANCELLED"]
    Processing --> Cancelled
    
    JoiningQueue --> QueueFull["Status.QUEUE_FULL"]
```

**Job Status State Machine**

Sources: [client/python/gradio_client/utils.py:139-189](), [client/js/src/types.ts:375-399]()

### Status Classes and Structures

**Python Status Classes:**

| Class | Location | Purpose |
|-------|----------|---------|
| `Status` | [client/python/gradio_client/utils.py:139-189]() | Enum of status codes |
| `StatusUpdate` | [client/python/gradio_client/utils.py:213-226]() | Update message with metadata |
| `ProgressUnit` | [client/python/gradio_client/utils.py:191-211]() | Progress bar information |
| `JobStatus` | [client/python/gradio_client/utils.py:253-262]() | Current job state |
| `Communicator` | [client/python/gradio_client/utils.py:264-277]() | Thread communication helper |

**JavaScript Status Interface:**

```typescript
interface Status {
    queue: boolean;
    code?: string;
    success?: boolean;
    stage: "pending" | "error" | "complete" | "generating" | "streaming";
    duration?: number;
    eta?: number;
    progress_data?: ProgressUnit[];
}
```

Sources: [client/js/src/types.ts:375-399]()

## API Introspection

The `view_api()` method allows clients to discover available endpoints and their parameters:

### API Information Structure

```mermaid
graph TB
    ViewAPI["view_api()"] --> FetchInfo["Fetch /info endpoint"]
    FetchInfo --> ParseInfo["Parse API info"]
    ParseInfo --> NamedEndpoints["named_endpoints"]
    ParseInfo --> UnnamedEndpoints["unnamed_endpoints"]
    
    NamedEndpoints --> EndpointInfo["EndpointInfo"]
    UnnamedEndpoints --> EndpointInfo
    
    EndpointInfo --> Parameters["parameters[]"]
    EndpointInfo --> Returns["returns[]"]
    EndpointInfo --> Types["types (generator/cancel)"]
    
    Parameters --> ParamInfo["ParameterInfo<br/>- label<br/>- parameter_name<br/>- python_type<br/>- component"]
```

**API Information Structure**

Sources: [client/python/gradio_client/client.py:591-743](), [client/js/src/utils/view_api.ts:7-59]()

### Example API Information

The API info includes parameter details, types, and default values:

```python
{
    'named_endpoints': {
        '/predict': {
            'parameters': [
                {
                    'label': 'input',
                    'parameter_name': 'text',
                    'python_type': {'type': 'str', 'description': 'string value'},
                    'component': 'Textbox',
                    'parameter_has_default': False
                }
            ],
            'returns': [
                {
                    'label': 'output',
                    'python_type': {'type': 'str', 'description': 'string value'},
                    'component': 'Textbox'
                }
            ]
        }
    }
}
```

Sources: [client/python/gradio_client/client.py:647-714]()

## Authentication and Security

Both clients support multiple authentication mechanisms:

### Authentication Methods

| Method | Python Client | JavaScript Client | Use Case |
|--------|--------------|-------------------|----------|
| HF Token | `token` parameter | `token` option | Access private Spaces |
| HTTP Auth | `auth` parameter | `auth` option | Basic authentication |
| Custom Headers | `headers` parameter | `headers` option | Custom auth mechanisms |
| Cookies | `httpx_kwargs["cookies"]` | Automatic | Session persistence |

Sources: [client/python/gradio_client/client.py:81-119](), [client/js/src/client.ts:186-196]()

### Space State Handling

Clients automatically handle Space states (building, running, paused):

```mermaid
graph LR
    Connect["Connect to Space"] --> CheckState["_get_space_state()"]
    CheckState --> |"BUILDING"| Wait["Wait for build"]
    CheckState --> |"RUNNING"| Proceed["Continue initialization"]
    CheckState --> |"PAUSED/ERROR"| Fail["Raise ValueError"]
    Wait --> CheckState
```

**Space State Handling**

Sources: [client/python/gradio_client/client.py:144-155](), [client/python/gradio_client/utils.py:61-67]()

## Session Management

Clients maintain sessions using a `session_hash` to preserve state across requests:

### Session Hash Generation

- **Python**: `str(uuid.uuid4())` generated in `__init__`
- **JavaScript**: `Math.random().toString(36).substring(2)` generated in constructor

Sources: [client/python/gradio_client/client.py:190](), [client/js/src/client.ts:53]()

### Session Reset

Both clients provide methods to reset the session and clear server-side state:

```python
# Python
client.reset_session()  # Generates new session_hash, clears state
```

```javascript
// JavaScript
client.session_hash = Math.random().toString(36).substring(2);
```

Sources: [client/python/gradio_client/client.py:744-746](), [client/js/src/client.ts:53]()

## Heartbeat Connection

For apps with stateful components, clients maintain a heartbeat connection:

```mermaid
sequenceDiagram
    participant Client
    participant HeartbeatURL as "/heartbeat/{session_hash}"
    participant Server
    
    Client->>Client: Check config.connect_heartbeat
    Client->>HeartbeatURL: GET (streaming connection)
    
    loop While connected
        HeartbeatURL-->>Client: Heartbeat event
        Client->>Client: Check _kill_heartbeat flag
    end
    
    Client->>Client: Session ended
    Client->>HeartbeatURL: Close stream
```

**Heartbeat Connection Flow**

Sources: [client/python/gradio_client/client.py:207-243](), [client/js/src/client.ts:226-262]()

## Error Handling

Clients provide specific exception types for different error scenarios:

### Python Client Exceptions

| Exception | Location | When Raised |
|-----------|----------|-------------|
| `AppError` | [client/python/gradio_client/exceptions.py]() | App-level errors |
| `AuthenticationError` | [client/python/gradio_client/exceptions.py]() | Auth failures |
| `ValidationError` | [client/python/gradio_client/exceptions.py]() | Input validation errors |
| `QueueError` | [client/python/gradio_client/utils.py:104-108]() | Queue full or issues |

### JavaScript Client Error Handling

The JavaScript client uses typed status messages to communicate errors:

```typescript
interface StatusMessage {
    type: "status";
    stage: "pending" | "error" | "complete" | "generating";
    message?: string | ValidationError[];
    broken?: boolean;
}
```

Sources: [client/js/src/types.ts:401-406]()

## Protocol Version Compatibility

Clients detect and adapt to the server's protocol version:

### Protocol Detection

```mermaid
graph LR
    GetConfig["Get /config"] --> CheckProtocol["Check config.protocol"]
    CheckProtocol --> |"sse"| SSEV0["Use SSE v0"]
    CheckProtocol --> |"sse_v1"| SSEV1["Use SSE v1"]
    CheckProtocol --> |"sse_v2"| SSEV2["Use SSE v2 (diffs)"]
    CheckProtocol --> |"sse_v2.1"| SSEV21["Use SSE v2.1"]
    CheckProtocol --> |"sse_v3"| SSEV3["Use SSE v3"]
    CheckProtocol --> |"ws"| Deprecated["WebSocket (deprecated)"]
```

**Protocol Version Detection**

Sources: [client/python/gradio_client/client.py:163-165](), [client/js/src/types.ts:197]()

## Common Client Patterns

Both client libraries support common usage patterns:

### Pattern 1: Simple Prediction

```python
# Python
client = Client("space/name")
result = client.predict(input_data, api_name="/predict")
```

```javascript
// JavaScript
const client = await Client.connect("space/name");
const result = await client.predict("/predict", { data: input_data });
```

### Pattern 2: Streaming Results

```python
# Python
for output in client.submit(input_data, api_name="/generate"):
    print(output)
```

```javascript
// JavaScript
const job = client.submit("/generate", { data: input_data });
for await (const message of job) {
    console.log(message.data);
}
```

### Pattern 3: Status Monitoring

```python
# Python
job = client.submit(data, api_name="/predict")
while not job.done():
    status = job.status()
    print(f"Progress: {status.code}, ETA: {status.eta}")
    time.sleep(0.1)
result = job.result()
```

Sources: [client/python/test/test_client.py:223-239](), [client/js/src/utils/submit.ts:100-163]()

---

