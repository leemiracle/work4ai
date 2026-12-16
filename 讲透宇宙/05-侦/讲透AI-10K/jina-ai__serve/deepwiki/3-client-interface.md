<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/serve · page 3 Client Interface · fetched 2026-11-19 -->

# Client Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-rst.rst](docs/api-rst.rst)
- [jina/clients/__init__.py](jina/clients/__init__.py)
- [jina/clients/base/__init__.py](jina/clients/base/__init__.py)
- [jina/clients/base/grpc.py](jina/clients/base/grpc.py)
- [jina/clients/base/helper.py](jina/clients/base/helper.py)
- [jina/clients/base/http.py](jina/clients/base/http.py)
- [jina/clients/base/websocket.py](jina/clients/base/websocket.py)
- [jina/clients/grpc.py](jina/clients/grpc.py)
- [jina/clients/http.py](jina/clients/http.py)
- [jina/clients/mixin.py](jina/clients/mixin.py)
- [jina/clients/request/__init__.py](jina/clients/request/__init__.py)
- [jina/clients/request/asyncio.py](jina/clients/request/asyncio.py)
- [jina/clients/request/helper.py](jina/clients/request/helper.py)
- [jina/clients/websocket.py](jina/clients/websocket.py)
- [jina/logging/__init__.py](jina/logging/__init__.py)
- [jina/orchestrate/flow/asyncio.py](jina/orchestrate/flow/asyncio.py)
- [jina/parsers/client.py](jina/parsers/client.py)
- [jina/serve/runtimes/gateway/graph/topology_graph.py](jina/serve/runtimes/gateway/graph/topology_graph.py)
- [jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py](jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py)
- [jina/serve/runtimes/gateway/request_handling.py](jina/serve/runtimes/gateway/request_handling.py)
- [jina/serve/runtimes/worker/http_fastapi_app.py](jina/serve/runtimes/worker/http_fastapi_app.py)
- [jina/serve/stream/__init__.py](jina/serve/stream/__init__.py)
- [jina/serve/stream/helper.py](jina/serve/stream/helper.py)
- [jina/types/request/data.py](jina/types/request/data.py)
- [tests/integration/concurrent_clients/test_concurrent_clients.py](tests/integration/concurrent_clients/test_concurrent_clients.py)
- [tests/integration/docarray_v2/test_singleton.py](tests/integration/docarray_v2/test_singleton.py)
- [tests/integration/docarray_v2/test_streaming.py](tests/integration/docarray_v2/test_streaming.py)
- [tests/integration/streaming/test_streaming.py](tests/integration/streaming/test_streaming.py)
- [tests/integration/test_prefetch/__init__.py](tests/integration/test_prefetch/__init__.py)
- [tests/integration/test_prefetch/test_prefetch.py](tests/integration/test_prefetch/test_prefetch.py)
- [tests/unit/clients/python/test_client.py](tests/unit/clients/python/test_client.py)
- [tests/unit/clients/test_helper.py](tests/unit/clients/test_helper.py)
- [tests/unit/orchestrate/flow/flow-async/test_asyncflow.py](tests/unit/orchestrate/flow/flow-async/test_asyncflow.py)
- [tests/unit/serve/stream/test_helper.py](tests/unit/serve/stream/test_helper.py)
- [tests/unit/serve/stream/test_stream.py](tests/unit/serve/stream/test_stream.py)

</details>



The Client Interface in Jina-serve provides a standardized way for users to interact with Jina services, including Flows and Deployments. It offers communication capabilities through multiple protocols, comprehensive request handling, and support for streaming operations.

For information about Flow components, see [Flow](#2.3), and for Executor details, see [Executor](#2.2).

## Client Types

Jina-serve supports three main client types, each using a different communication protocol:

```mermaid
graph TD
    subgraph "Client Types"
        gRPC["GRPCClient"]
        HTTP["HTTPClient"]
        WebSocket["WebSocketClient"]
    end
    subgraph "Communication Patterns"
        SyncBlocking["Synchronous Blocking"]
        AsyncStreaming["Asynchronous Streaming"]
        DocLevelStreaming["Document-level Streaming"]
    end
    
    gRPC --> SyncBlocking
    gRPC --> AsyncStreaming
    gRPC --> DocLevelStreaming
    
    HTTP --> SyncBlocking
    HTTP --> AsyncStreaming
    HTTP --> DocLevelStreaming
    
    WebSocket --> SyncBlocking
    WebSocket --> AsyncStreaming
    WebSocket --> DocLevelStreaming
    
    subgraph "Client Creation"
        ClientFactory["Client Factory Function"]
    end
    
    ClientFactory -->|"protocol='grpc'"| gRPC
    ClientFactory -->|"protocol='http'"| HTTP
    ClientFactory -->|"protocol='websocket'"| WebSocket
```

1. **gRPC Client**: Uses Google's Remote Procedure Call framework for high-performance binary communication.
2. **HTTP Client**: Uses standard HTTP requests for web compatibility.
3. **WebSocket Client**: Uses WebSocket protocol for bi-directional communication.

Each client type offers both synchronous and asynchronous variants:
- **Synchronous**: Blocks until response is received, simpler to use
- **Asynchronous**: Uses Python's `async/await` pattern for non-blocking operation

Sources: [jina/clients/__init__.py:29-126](jina/clients/__init__.py:29-126), [jina/clients/grpc.py:11-31](jina/clients/grpc.py:11-31), [jina/clients/http.py:15-36](jina/clients/http.py:15-36), [jina/clients/websocket.py:12-33](jina/clients/websocket.py:12-33)

## Client Creation and Configuration

Clients are created using the `Client` factory function, which instantiates the appropriate client based on the specified protocol:

```python
from jina import Client

# Default gRPC client
client = Client(host='localhost', port=12345)

# HTTP client
client = Client(host='localhost', port=12345, protocol='http')

# Asynchronous WebSocket client
client = Client(host='localhost', port=12345, protocol='websocket', asyncio=True)
```

The `Client` function accepts various configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `host` | Gateway host address | '0.0.0.0' |
| `port` | Gateway port | None (required) |
| `protocol` | Protocol ('grpc', 'http', 'websocket') | 'grpc' |
| `asyncio` | Use asynchronous mode | False |
| `prefetch` | Number of requests to prefetch | 1000 |
| `tracing` | Enable OpenTelemetry tracing | False |
| `metrics` | Enable OpenTelemetry metrics | False |
| `tls` | Use TLS encryption | False |
| `reuse_session` | Reuse HTTP client session | False |

Sources: [jina/clients/__init__.py:18-75](jina/clients/__init__.py:18-75), [jina/parsers/client.py:3-89](jina/parsers/client.py:3-89)

## Client Architecture

The client architecture follows a modular design with base classes, specific implementations, and mixins:

```mermaid
graph TD
    Client["Client Factory"] --> |creates| SpecificClients
    
    subgraph "SpecificClients"
        GRPCClient["GRPCClient"]
        AsyncGRPCClient["AsyncGRPCClient"]
        HTTPClient["HTTPClient"]
        AsyncHTTPClient["AsyncHTTPClient"]
        WebSocketClient["WebSocketClient"]
        AsyncWebSocketClient["AsyncWebSocketClient"]
    end
    
    subgraph "Base Classes"
        BaseClient["BaseClient"] --> GRPCBaseClient["GRPCBaseClient"]
        BaseClient --> HTTPBaseClient["HTTPBaseClient"]
        BaseClient --> WebSocketBaseClient["WebSocketBaseClient"]
    end
    
    subgraph "Protocol Implementations"
        GRPCBaseClient --> GRPCClient
        GRPCBaseClient --> AsyncGRPCClient
        HTTPBaseClient --> HTTPClient
        HTTPBaseClient --> AsyncHTTPClient
        WebSocketBaseClient --> WebSocketClient
        WebSocketBaseClient --> AsyncWebSocketClient
    end
    
    subgraph "Functionality Mixins"
        PostMixin["PostMixin"]
        AsyncPostMixin["AsyncPostMixin"]
        HealthCheckMixin["HealthCheckMixin"]
        AsyncHealthCheckMixin["AsyncHealthCheckMixin"]
        ProfileMixin["ProfileMixin"]
        AsyncProfileMixin["AsyncProfileMixin"]
    end
    
    PostMixin --> GRPCClient
    HealthCheckMixin --> GRPCClient
    ProfileMixin --> GRPCClient
    
    AsyncPostMixin --> AsyncGRPCClient
    AsyncHealthCheckMixin --> AsyncGRPCClient
    AsyncProfileMixin --> AsyncGRPCClient
    
    PostMixin --> HTTPClient
    HealthCheckMixin --> HTTPClient
    ProfileMixin --> HTTPClient
    
    AsyncPostMixin --> AsyncHTTPClient
    AsyncHealthCheckMixin --> AsyncHTTPClient
    AsyncProfileMixin --> AsyncHTTPClient
```

This architecture provides a flexible approach to supporting different protocols and operation modes while maintaining consistent behavior.

Sources: [jina/clients/base/__init__.py:24-198](jina/clients/base/__init__.py:24-198), [jina/clients/base/grpc.py:25-323](jina/clients/base/grpc.py:25-323), [jina/clients/base/http.py:24-317](jina/clients/base/http.py:24-317), [jina/clients/base/websocket.py:23-235](jina/clients/base/websocket.py:23-235)

## Request Handling

### Basic Request Methods

The client provides several methods for sending requests:

```python
# General request method
client.post(on='/endpoint', inputs=docs, parameters={'param': 'value'})

# Convenience methods for common operations
client.index(inputs=docs)    # Equivalent to post('/index', inputs=docs)
client.search(inputs=docs)   # Equivalent to post('/search', inputs=docs)
client.update(inputs=docs)   # Equivalent to post('/update', inputs=docs)
client.delete(inputs=docs)   # Equivalent to post('/delete', inputs=docs)
```

These methods accept various parameters to control request behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `on` | Endpoint to call | '/' |
| `inputs` | Input data (Documents, DocumentArrays) | None |
| `parameters` | Additional parameters | None |
| `target_executor` | Regex pattern for executor selection | None |
| `request_size` | Documents per request | 100 |
| `show_progress` | Show progress bar | False |
| `continue_on_error` | Continue after errors | False |
| `return_responses` | Return Response objects not Documents | False |
| `max_attempts` | Number of retry attempts | 1 |
| `results_in_order` | Return results in input order | False |
| `stream` | Use streaming interface | True |
| `prefetch` | Override prefetch value | None |
| `return_type` | DocList or BaseDoc type to return | DocumentArray |

Sources: [jina/clients/mixin.py:216-454](jina/clients/mixin.py:216-454), [jina/clients/mixin.py:457-590](jina/clients/mixin.py:457-590)

### Request Flow

The request flow through the client interface follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant RequestGenerator
    participant Gateway
    participant TopologyGraph
    participant Executor
    
    User->>Client: post(on='/endpoint', inputs=docs)
    Client->>RequestGenerator: _get_requests(inputs)
    RequestGenerator-->>Client: request_iterator, inputs_length
    
    loop For each request
        Client->>Gateway: send request
        Gateway->>TopologyGraph: route_request
        TopologyGraph->>Executor: process_request
        Executor-->>TopologyGraph: response
        TopologyGraph-->>Gateway: response
        Gateway-->>Client: response
        
        alt Callback provided
            Client->>Client: callback_exec(response)
        else Return value needed
            Client->>Client: collect_response
        end
    end
    
    Client-->>User: return results
```

1. User calls a client method (`post`, `index`, etc.)
2. Client converts inputs to a request iterator
3. Client sends requests to the Gateway
4. Gateway routes requests to the appropriate Executors
5. Executors process requests and return responses
6. Gateway sends responses back to the client
7. Client processes responses (via callbacks or return values)

Sources: [jina/clients/base/grpc.py:70-182](jina/clients/base/grpc.py:70-182), [jina/clients/base/http.py:125-274](jina/clients/base/http.py:125-274), [jina/serve/runtimes/gateway/request_handling.py:20-328](jina/serve/runtimes/gateway/request_handling.py:20-328)

## Response Handling

Clients provide multiple ways to handle responses:

1. **Return values**: By default, methods return processed results
   ```python
   results = client.post('/endpoint', inputs=docs)
   ```

2. **Callbacks**: Functions called on specific events
   ```python
   client.post(
       '/endpoint', 
       inputs=docs, 
       on_done=lambda resp: process_success(resp),
       on_error=lambda err: handle_error(err),
       on_always=lambda resp: cleanup()
   )
   ```

3. **Iterative processing**: Process responses as they arrive
   ```python
   for response in client.post('/endpoint', inputs=docs):
       process_response(response)
   ```

Sources: [jina/clients/mixin.py:344-426](jina/clients/mixin.py:344-426), [jina/clients/helper.py:131-155](jina/clients/helper.py:131-155)

## Streaming

Jina-serve supports several streaming options for processing large datasets or real-time data:

### 1. Batch Streaming

Process requests in batches for better throughput:

```python
# Synchronous batch streaming
for response in client.post('/endpoint', inputs=docs, stream=True):
    process_response(response)

# Asynchronous batch streaming
async for response in async_client.post('/endpoint', inputs=docs):
    await process_response(response)
```

### 2. Document Streaming

The `stream_doc` method enables single-document streaming, where you send one document and receive a stream of documents in response:

```python
# Document streaming (send one, receive many)
async for doc in async_client.stream_doc(
    on='/generate', 
    inputs=Document(text='Generate 10 variations of this sentence'),
    return_type=Document
):
    print(doc.text)
```

This is particularly useful for generative AI applications, chatbots, or any scenario where a single input triggers multiple outputs over time.

Sources: [jina/clients/mixin.py:553-584](jina/clients/mixin.py:553-584), [jina/clients/base/grpc.py:248-262](jina/clients/base/grpc.py:248-262), [jina/clients/base/http.py:197-217](jina/clients/base/http.py:197-217), [jina/serve/stream/__init__.py:116-225](jina/serve/stream/__init__.py:116-225)

## Health Checking

Clients provide methods to check if a Flow or Deployment is ready to receive requests:

```python
# Synchronous check
is_ready = client.is_flow_ready()

# Asynchronous check
is_ready = await async_client.is_flow_ready()
```

This is useful for ensuring services are fully initialized before sending requests.

Sources: [jina/clients/mixin.py:102-113](jina/clients/mixin.py:102-113), [jina/clients/mixin.py:116-127](jina/clients/mixin.py:116-127)

## Example Usage

Here's a complete example demonstrating key client features:

```python
from jina import Client, Document, DocumentArray

# Create a client (assuming a Flow running on port 12345)
client = Client(host='localhost', port=12345)

# Basic request
results = client.post('/search', DocumentArray([
    Document(text='query text')
]))

# Batch processing with callbacks
def on_done(response):
    print(f'Processed {len(response.docs)} documents')

client.index(
    inputs=[Document(text=f'doc {i}') for i in range(100)],
    on_done=on_done,
    request_size=10  # Process in batches of 10
)

# Asynchronous streaming
async_client = Client(host='localhost', port=12345, asyncio=True)

async def process():
    async for doc in async_client.stream_doc(
        on='/generate',
        inputs=Document(text='Generate a story'),
        return_type=Document
    ):
        print(doc.text)
        # Each chunk of the story comes as a separate document
```

Sources: [tests/unit/clients/python/test_client.py:82-123](tests/unit/clients/python/test_client.py:82-123), [tests/integration/streaming/test_streaming.py:21-91](tests/integration/streaming/test_streaming.py:21-91), [tests/integration/docarray_v2/test_streaming.py:52-91](tests/integration/docarray_v2/test_streaming.py:52-91)

## Conclusion

The client interface in Jina-serve provides a flexible and powerful way to interact with Jina services. It supports multiple protocols, synchronous and asynchronous operation modes, and various streaming options to fit different application requirements. The unified API makes it easy to switch between protocols or operation modes without changing the core interaction pattern.

---

