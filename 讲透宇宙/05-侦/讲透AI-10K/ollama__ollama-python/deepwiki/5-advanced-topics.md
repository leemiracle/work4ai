<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama-python · page 5 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ollama/_client.py](ollama/_client.py)
- [ollama/_types.py](ollama/_types.py)

</details>



This section covers advanced concepts and patterns in the ollama-python library for users who need deeper control over client behavior, configuration, and error handling. The material here goes beyond basic usage to explain internal architecture, performance considerations, and sophisticated integration patterns.

For basic usage examples, see [Usage Examples](#4). For complete API documentation, see [API Reference](#3).

## Overview

The ollama-python library is designed with flexibility in mind, providing multiple layers of abstraction and configuration. Advanced users can leverage:

- **Dual concurrency models**: Choose between synchronous (`Client`) and asynchronous (`AsyncClient`) implementations based on application requirements
- **Fine-grained configuration**: Control model behavior, HTTP settings, timeouts, and resource management
- **Robust error handling**: Distinguish between request errors, response errors, and connection failures
- **Type safety**: Leverage Pydantic models for validation and dictionary-like access patterns

These topics are covered in detail in the following subsections:
- [Synchronous vs. Asynchronous](#5.1) - Choosing and using `Client` vs `AsyncClient`
- [Configuration and Options](#5.2) - Detailed configuration reference
- [Error Handling](#5.3) - Exception types and recovery patterns

## Client Architecture

The library implements a three-tier inheritance hierarchy that separates configuration logic from execution patterns.

### Inheritance Structure

```mermaid
graph TB
    BaseClient["BaseClient<br/>(ollama/_client.py:79-125)"]
    Client["Client<br/>(ollama/_client.py:130-709)"]
    AsyncClient["AsyncClient<br/>(ollama/_client.py:711-1289)"]
    
    httpx_Client["httpx.Client"]
    httpx_AsyncClient["httpx.AsyncClient"]
    
    ContextManager["contextlib.AbstractContextManager"]
    AsyncContextManager["contextlib.AbstractAsyncContextManager"]
    
    BaseClient --> Client
    BaseClient --> AsyncClient
    
    Client --> httpx_Client
    AsyncClient --> httpx_AsyncClient
    
    BaseClient -.implements.-> ContextManager
    BaseClient -.implements.-> AsyncContextManager
    
    style BaseClient fill:#f9f9f9
    style Client fill:#f9f9f9
    style AsyncClient fill:#f9f9f9
```

**Sources**: [ollama/_client.py:79-125](), [ollama/_client.py:130-133](), [ollama/_client.py:711-713]()

### BaseClient Initialization

`BaseClient` handles all shared configuration logic, including:

| Configuration | Source | Priority |
|---------------|--------|----------|
| Host URL | Constructor `host` parameter | Highest |
| Host URL | `OLLAMA_HOST` environment variable | Fallback |
| API Key | `Authorization` header in constructor | Highest |
| API Key | `OLLAMA_API_KEY` environment variable | Fallback |
| User Agent | Automatically generated | Fixed |
| Content Type | Always `application/json` | Fixed |

The initialization process constructs HTTP headers and parses the host URL:

```mermaid
graph LR
    Init["__init__<br/>(ollama/_client.py:80-118)"]
    ParseHost["_parse_host<br/>(ollama/_client.py:1319-1406)"]
    Headers["Build Headers<br/>(ollama/_client.py:98-110)"]
    CreateClient["Create httpx Client<br/>(ollama/_client.py:112-118)"]
    
    Init --> Headers
    Init --> ParseHost
    Headers --> CreateClient
    ParseHost --> CreateClient
    
    EnvHost["OLLAMA_HOST"]
    EnvKey["OLLAMA_API_KEY"]
    
    EnvHost -.fallback.-> ParseHost
    EnvKey -.fallback.-> Headers
```

**Sources**: [ollama/_client.py:80-118](), [ollama/_client.py:1319-1406]()

### Request Execution Patterns

Both `Client` and `AsyncClient` implement identical request methods with different execution patterns:

```mermaid
graph TB
    subgraph "Client (Synchronous)"
        ClientReq["_request<br/>(ollama/_client.py:174-199)"]
        ClientReqRaw["_request_raw<br/>(ollama/_client.py:137-145)"]
        ClientStream["_client.stream<br/>(ollama/_client.py:184)"]
        ClientHTTP["_client.request<br/>(ollama/_client.py:139)"]
    end
    
    subgraph "AsyncClient (Asynchronous)"
        AsyncReq["_request<br/>(ollama/_client.py:755-780)"]
        AsyncReqRaw["_request_raw<br/>(ollama/_client.py:718-726)"]
        AsyncStream["_client.stream<br/>(ollama/_client.py:765)"]
        AsyncHTTP["_client.request<br/>(ollama/_client.py:720)"]
    end
    
    ClientReq --> ClientReqRaw
    ClientReq --> ClientStream
    ClientReqRaw --> ClientHTTP
    
    AsyncReq --> AsyncReqRaw
    AsyncReq --> AsyncStream
    AsyncReqRaw --> AsyncHTTP
    
    style ClientReq fill:#f9f9f9
    style AsyncReq fill:#f9f9f9
```

**Sources**: [ollama/_client.py:137-199](), [ollama/_client.py:718-780]()

The key difference is synchronous iteration (`Iterator[T]`) vs asynchronous iteration (`AsyncIterator[T]`) for streaming responses.

## Type System and Validation

The library uses Pydantic for request/response validation and provides dictionary-like access patterns through `SubscriptableBaseModel`.

### Base Model Hierarchy

```mermaid
graph TB
    Pydantic["pydantic.BaseModel"]
    SubscriptableBase["SubscriptableBaseModel<br/>(ollama/_types.py:19-101)"]
    
    BaseRequest["BaseRequest<br/>(ollama/_types.py:140-142)"]
    BaseStreamable["BaseStreamableRequest<br/>(ollama/_types.py:145-147)"]
    BaseGenerate["BaseGenerateRequest<br/>(ollama/_types.py:150-158)"]
    
    Options["Options<br/>(ollama/_types.py:104-137)"]
    Message["Message<br/>(ollama/_types.py:283-334)"]
    Tool["Tool<br/>(ollama/_types.py:337-363)"]
    
    Pydantic --> SubscriptableBase
    SubscriptableBase --> BaseRequest
    SubscriptableBase --> Options
    SubscriptableBase --> Message
    SubscriptableBase --> Tool
    
    BaseRequest --> BaseStreamable
    BaseStreamable --> BaseGenerate
    
    style SubscriptableBase fill:#f9f9f9
```

**Sources**: [ollama/_types.py:19-101](), [ollama/_types.py:104-158](), [ollama/_types.py:283-363]()

### Dictionary-Like Access

`SubscriptableBaseModel` implements `__getitem__`, `__setitem__`, `__contains__`, and `get` methods to enable both attribute and dictionary-style access:

| Operation | Syntax | Implementation |
|-----------|--------|----------------|
| Get item | `model['field']` | `__getitem__` (line 20-33) |
| Set item | `model['field'] = value` | `__setitem__` (line 35-47) |
| Check existence | `'field' in model` | `__contains__` (line 49-85) |
| Get with default | `model.get('field', default)` | `get` (line 87-101) |

**Sources**: [ollama/_types.py:19-101]()

This pattern allows seamless integration with code that expects dictionaries while maintaining type safety:

```python
# Both patterns work identically
response = client.chat(model='llama2', messages=[...])
content = response.message.content  # Attribute access
content = response['message']['content']  # Dictionary access
```

## Configuration Flow

Configuration data flows through multiple layers before reaching the HTTP client.

### Configuration Data Flow

```mermaid
graph LR
    subgraph "User Input"
        InitArgs["Constructor Args<br/>host, timeout, headers"]
        RequestArgs["Method Args<br/>options, keep_alive"]
        EnvVars["Environment<br/>OLLAMA_HOST, OLLAMA_API_KEY"]
    end
    
    subgraph "BaseClient"
        ParseHost["_parse_host<br/>(ollama/_client.py:1319)"]
        HeaderBuild["Build Headers<br/>(ollama/_client.py:98-110)"]
    end
    
    subgraph "Request Assembly"
        RequestModel["Request Model<br/>e.g. ChatRequest"]
        ModelDump["model_dump<br/>(exclude_none=True)"]
    end
    
    subgraph "HTTP Layer"
        HTTPXClient["httpx.Client<br/>or AsyncClient"]
    end
    
    InitArgs --> ParseHost
    InitArgs --> HeaderBuild
    EnvVars --> ParseHost
    EnvVars --> HeaderBuild
    
    ParseHost --> HTTPXClient
    HeaderBuild --> HTTPXClient
    
    RequestArgs --> RequestModel
    RequestModel --> ModelDump
    ModelDump --> HTTPXClient
```

**Sources**: [ollama/_client.py:80-118](), [ollama/_client.py:1319-1406](), [ollama/_client.py:276-293]()

### Options Object Structure

The `Options` class defines both load-time and runtime configuration:

```mermaid
graph TB
    Options["Options<br/>(ollama/_types.py:104-137)"]
    
    subgraph "Load Time Options"
        LoadOpts["numa, num_ctx, num_batch<br/>num_gpu, main_gpu, low_vram<br/>f16_kv, use_mmap, use_mlock<br/>(ollama/_types.py:106-118)"]
    end
    
    subgraph "Runtime Options"
        RuntimeOpts["seed, temperature, top_k<br/>top_p, num_predict, stop<br/>repeat_penalty, mirostat<br/>(ollama/_types.py:121-137)"]
    end
    
    Options --> LoadOpts
    Options --> RuntimeOpts
```

**Sources**: [ollama/_types.py:104-137]()

Options can be passed as either a Pydantic `Options` object or a plain dictionary, providing flexibility for different use cases.

## Error Handling Architecture

The library defines a clear exception hierarchy for distinguishing error types.

### Exception Hierarchy

```mermaid
graph TB
    Exception["Exception<br/>(built-in)"]
    
    RequestError["RequestError<br/>(ollama/_types.py:600-608)"]
    ResponseError["ResponseError<br/>(ollama/_types.py:611-630)"]
    ConnectionError["ConnectionError<br/>(built-in)"]
    
    Exception --> RequestError
    Exception --> ResponseError
    Exception --> ConnectionError
    
    HTTPStatusError["httpx.HTTPStatusError"]
    ConnectError["httpx.ConnectError"]
    
    HTTPStatusError -.converted to.-> ResponseError
    ConnectError -.converted to.-> ConnectionError
    
    style RequestError fill:#f9f9f9
    style ResponseError fill:#f9f9f9
```

**Sources**: [ollama/_types.py:600-630](), [ollama/_client.py:142-145](), [ollama/_client.py:724-726]()

### Error Raising Points

Errors are raised at specific points in the request lifecycle:

```mermaid
graph LR
    Request["API Method Call<br/>e.g. client.chat()"]
    RequestModel["Request Model<br/>Validation"]
    HTTPRequest["HTTP Request<br/>_request_raw"]
    HTTPResponse["HTTP Response<br/>Processing"]
    ResponseModel["Response Model<br/>Validation"]
    
    Request --> RequestModel
    RequestModel --> HTTPRequest
    HTTPRequest --> HTTPResponse
    HTTPResponse --> ResponseModel
    
    RequestModel -.ValidationError.-> PydanticError["pydantic.ValidationError"]
    HTTPRequest -.ConnectError.-> ConnError["ConnectionError<br/>(ollama/_client.py:145)"]
    HTTPResponse -.HTTPStatusError.-> RespError["ResponseError<br/>(ollama/_client.py:143)"]
    HTTPResponse -.Error in JSON.-> RespError2["ResponseError<br/>(ollama/_client.py:194)"]
    ResponseModel -.ValidationError.-> PydanticError2["pydantic.ValidationError"]
```

**Sources**: [ollama/_client.py:137-145](), [ollama/_client.py:183-195](), [ollama/_client.py:718-726]()

### ResponseError Details

`ResponseError` includes both the error message and HTTP status code:

| Attribute | Type | Description |
|-----------|------|-------------|
| `error` | `str` | Error message (JSON-parsed if possible) |
| `status_code` | `int` | HTTP status code (-1 if not applicable) |

**Sources**: [ollama/_types.py:611-630]()

The error message is automatically extracted from JSON responses when available (line 619-620), falling back to raw text if JSON parsing fails.

## Connection Management

The library supports context manager patterns for automatic resource cleanup.

### Context Manager Protocol

Both `Client` and `AsyncClient` implement context manager protocols through `BaseClient`:

```mermaid
graph LR
    BaseClient["BaseClient<br/>(ollama/_client.py:79)"]
    
    AbstractContextManager["contextlib.AbstractContextManager"]
    AbstractAsyncContextManager["contextlib.AbstractAsyncContextManager"]
    
    BaseClient -.implements.-> AbstractContextManager
    BaseClient -.implements.-> AbstractAsyncContextManager
    
    EnterExit["__enter__ / __exit__<br/>(ollama/_client.py:120-121)"]
    AsyncEnterExit["__aenter__ / __aexit__<br/>(ollama/_client.py:123-124)"]
    
    Close["close()<br/>(ollama/_client.py:134-135)"]
    AsyncClose["close()<br/>(ollama/_client.py:715-716)"]
    
    AbstractContextManager --> EnterExit
    AbstractAsyncContextManager --> AsyncEnterExit
    
    EnterExit --> Close
    AsyncEnterExit --> AsyncClose
```

**Sources**: [ollama/_client.py:79](), [ollama/_client.py:120-124](), [ollama/_client.py:134-135](), [ollama/_client.py:715-716]()

Usage patterns:

```python
# Synchronous context manager
with Client() as client:
    response = client.chat(model='llama2', messages=[...])

# Asynchronous context manager
async with AsyncClient() as client:
    response = await client.chat(model='llama2', messages=[...])
```

The context managers ensure the underlying `httpx.Client` or `httpx.AsyncClient` is properly closed, releasing connection pool resources.

## Advanced Request Patterns

### Streaming with Overloads

Methods that support streaming use Python's `@overload` decorator to provide precise type hints:

```mermaid
graph TB
    ChatMethod["chat method"]
    
    Overload1["@overload<br/>stream: Literal[False]<br/>→ ChatResponse"]
    Overload2["@overload<br/>stream: Literal[True]<br/>→ Iterator[ChatResponse]"]
    Implementation["Implementation<br/>stream: bool<br/>→ Union[ChatResponse, Iterator]"]
    
    ChatMethod --> Overload1
    ChatMethod --> Overload2
    ChatMethod --> Implementation
    
    style Overload1 fill:#f9f9f9
    style Overload2 fill:#f9f9f9
    style Implementation fill:#f9f9f9
```

**Sources**: [ollama/_client.py:296-327](), [ollama/_client.py:822-862]()

This pattern ensures IDEs and type checkers understand the return type based on the `stream` parameter's literal value.

### Host Parsing Logic

The `_parse_host` function implements sophisticated URL parsing with extensive test coverage:

| Input Format | Parsed Result |
|--------------|---------------|
| `None` or `''` | `http://127.0.0.1:11434` |
| `1.2.3.4` | `http://1.2.3.4:11434` |
| `:56789` | `http://127.0.0.1:56789` |
| `http://example.com` | `http://example.com:80` |
| `https://example.com:8443/path` | `https://example.com:8443/path` |
| `[::1]` | `http://[::1]:11434` |

**Sources**: [ollama/_client.py:1319-1406]()

The function handles IPv4, IPv6, hostnames, custom ports, schemes, and paths, ensuring consistent URL formatting for `httpx`.

## Performance Considerations

### Keep-Alive Duration

The `keep_alive` parameter controls how long models stay loaded in memory:

- **Type**: `Union[float, str]` (seconds or duration string like "5m")
- **Default**: Ollama server default (5 minutes)
- **Location**: Available on all generate/chat/embed methods
- **Impact**: Reduces latency for subsequent requests but consumes memory

**Sources**: [ollama/_types.py:157](), [ollama/_types.py:414]()

### Timeout Configuration

Timeouts are passed directly to `httpx.Client` during initialization:

```python
# No timeout (default)
client = Client()

# 30 second timeout
client = Client(timeout=30.0)

# Separate timeouts for connect/read
client = Client(timeout=httpx.Timeout(connect=5.0, read=30.0))
```

**Sources**: [ollama/_client.py:86](), [ollama/_client.py:112-118]()

### Connection Pooling

Connection pooling is handled automatically by `httpx.Client`. The `follow_redirects` parameter (default: `True`) affects how redirects are processed:

**Sources**: [ollama/_client.py:85](), [ollama/_client.py:114]()

## Summary

This overview has introduced the architectural patterns and advanced concepts used throughout the ollama-python library. For detailed information on specific topics:

- **Concurrency patterns**: See [Synchronous vs. Asynchronous](#5.1)
- **Configuration reference**: See [Configuration and Options](#5.2)
- **Error handling strategies**: See [Error Handling](#5.3)

The library's design prioritizes both ease of use (simple synchronous API) and power (full async support, fine-grained configuration, robust error handling) to accommodate a wide range of use cases from prototype scripts to production services.

---

