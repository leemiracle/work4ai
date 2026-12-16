<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · extra page MethodDispatcher and JSON-RPC Pipeline · fetched 2026-11-16 -->

# MethodDispatcher and JSON-RPC Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/MCPToolRegistry.cpp](src/core/MCPToolRegistry.cpp)
- [src/core/MCPToolRegistry.h](src/core/MCPToolRegistry.h)
- [src/core/MethodDispatcher.cpp](src/core/MethodDispatcher.cpp)

</details>



The `MethodDispatcher` and its associated JSON-RPC pipeline form the central nervous system of the x64dbg-mcp plugin. This subsystem is responsible for receiving raw JSON requests from various transports (HTTP, SSE, or TCP), validating their structure, enforcing security permissions, and routing them to the appropriate business logic handlers.

### MethodDispatcher Architecture

The `MethodDispatcher` is implemented as a thread-safe singleton [src/core/MethodDispatcher.cpp:9-12](). It maintains a registry of string-based method names mapped to `MethodHandler` functional objects [src/core/MethodDispatcher.h:20-22]().

#### Key Lifecycle Methods
*   **`RegisterMethod`**: Associates a JSON-RPC method name (e.g., `debug.run`) with a C++ lambda or function pointer [src/core/MethodDispatcher.cpp:14-18]().
*   **`Dispatch`**: The primary entry point for a single `JSONRPCRequest`. It handles the entire execution flow from permission checking to exception translation [src/core/MethodDispatcher.cpp:31-54]().
*   **`DispatchBatch`**: Iterates through a collection of requests, aggregating responses for non-notification calls [src/core/MethodDispatcher.cpp:56-72]().
*   **`ExecuteMethod`**: The internal execution engine that performs the final lookup in the handler map and invokes the handler within a try-catch block to catch `json::exception` or standard exceptions [src/core/MethodDispatcher.cpp:123-147]().

#### Data Flow: Request to Response
The following diagram illustrates the path a request takes through the dispatcher:

**JSON-RPC Dispatch Pipeline**
```mermaid
graph TD
    A["Transport (HTTP/TCP)"] --> B["JSONRPCParser::Parse"]
    B --> C["RequestValidator::Validate"]
    C --> D["MethodDispatcher::Dispatch"]
    D --> E["PermissionChecker::IsMethodAllowed"]
    E -- "Denied" --> F["ResponseBuilder::CreateErrorResponse"]
    E -- "Allowed" --> G["MethodDispatcher::ExecuteMethod"]
    G --> H["Registered MethodHandler (Lambda)"]
    H -- "Success" --> I["ResponseBuilder::CreateSuccessResponse"]
    H -- "Throws MCPException" --> J["ResponseBuilder::CreateErrorResponseFromMCPException"]
    I --> K["JSONRPCResponse"]
    J --> K
    F --> K
    K --> L["Transport (Send String)"]
```
**Sources:** [src/core/MethodDispatcher.cpp:31-54](), [src/core/ResponseBuilder.h:15-35](), [src/core/PermissionChecker.h:18-20]()

---

### Built-in System Methods

The `MethodDispatcher` provides a set of core "system" methods that allow clients to introspect the server's state and capabilities. These are registered during the `RegisterDefaultMethods` phase [src/core/MethodDispatcher.cpp:74-108]().

| Method | Description | Return Data |
| :--- | :--- | :--- |
| `system.info` | Provides server identity and capabilities. | Name, version, protocol version, and capability flags (debug, memory, etc.) [src/core/MethodDispatcher.cpp:78-92](). |
| `system.methods` | Lists all currently registered JSON-RPC methods. | A string array of method names [src/core/MethodDispatcher.cpp:94-97](). |
| `system.ping` | Simple connectivity check. | `{"pong": true}` [src/core/MethodDispatcher.cpp:100-102](). |

**Sources:** [src/core/MethodDispatcher.cpp:74-108]()

---

### Security and Permission Checking

Before any method is executed, the `MethodDispatcher` queries the `PermissionChecker` singleton [src/core/MethodDispatcher.cpp:36-38](). 

If `PermissionChecker::Instance().IsMethodAllowed(request.method)` returns `false`, the dispatcher immediately halts execution and throws a `PermissionDeniedException`. This exception is caught within the `Dispatch` method and converted into a standard JSON-RPC error response via the `ResponseBuilder` [src/core/MethodDispatcher.cpp:46-48]().

**Sources:** [src/core/MethodDispatcher.cpp:34-54](), [src/core/PermissionChecker.h:18-20]()

---

### JSON-RPC Support Classes

The pipeline relies on several utility classes to ensure compliance with the JSON-RPC 2.0 specification.

#### JSONRPCParser and RequestValidator
The `JSONRPCParser` (and associated validator) ensures that incoming payloads contain the required `jsonrpc`, `method`, and `id` fields. It distinguishes between:
*   **Requests**: Require an `id` and expect a response.
*   **Notifications**: Do not have an `id` and do not trigger a response in `DispatchBatch` [src/core/MethodDispatcher.cpp:66-68]().

#### ResponseBuilder
This class standardizes the creation of success and error objects. It maps C++ exceptions to specific JSON-RPC error codes:
*   **`MCPException`**: Mapped to specific codes defined in the exception hierarchy [src/core/MethodDispatcher.cpp:48]().
*   **`std::exception`**: Mapped to generic Internal Error (-32603) [src/core/MethodDispatcher.cpp:52]().
*   **`MethodNotFoundException`**: Mapped to -32601 [src/core/MethodDispatcher.cpp:129]().
*   **`InvalidParamsException`**: Mapped to -32602 [src/core/MethodDispatcher.cpp:143]().

**Sources:** [src/core/MethodDispatcher.cpp:46-53](), [src/core/MethodDispatcher.cpp:123-147]()

---

### Batch Request Handling

The `MethodDispatcher::DispatchBatch` method allows clients to send multiple requests in a single JSON array. 

1.  The dispatcher iterates through the `std::vector<JSONRPCRequest>` [src/core/MethodDispatcher.cpp:64]().
2.  Each request is processed via the standard `Dispatch` logic.
3.  If a request is a notification (no ID), it is executed but its result is discarded [src/core/MethodDispatcher.cpp:66-68]().
4.  All other responses are collected into a `std::vector<JSONRPCResponse>` and returned to the transport layer for serialization [src/core/MethodDispatcher.cpp:71]().

**Sources:** [src/core/MethodDispatcher.cpp:56-72]()

---

### Code Entity Mapping

The following diagram maps the logical JSON-RPC concepts to the specific C++ classes and files implementing them.

**Entity Mapping: JSON-RPC to Code**
```mermaid
classDiagram
    class JSON_RPC_Protocol {
        <<Interface>>
        +method_name
        +params
        +id
    }
    
    class MethodDispatcher {
        <<Singleton>>
        -m_handlers: map~string, MethodHandler~
        +RegisterMethod(method, handler)
        +Dispatch(request) JSONRPCResponse
        +ExecuteMethod(method, params) json
    }
    
    class ResponseBuilder {
        <<Static>>
        +CreateSuccessResponse(id, result)
        +CreateErrorResponseFromMCPException(id, ex)
    }
    
    class PermissionChecker {
        <<Singleton>>
        +IsMethodAllowed(method) bool
    }

    JSON_RPC_Protocol ..> MethodDispatcher : "Processed by"
    MethodDispatcher --> PermissionChecker : "Validates via"
    MethodDispatcher --> ResponseBuilder : "Constructs output with"
    
    style MethodDispatcher fill:transparent,stroke-dasharray: 5 5
```
**Sources:** [src/core/MethodDispatcher.h:11-45](), [src/core/ResponseBuilder.h:10-35](), [src/core/PermissionChecker.h:10-25]()

---

