<!-- source: DeepWiki mcp.deepwiki.com · repo rtfmkiesel/advantage · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida/rpc_dump_contracts.js](frida/rpc_dump_contracts.js)
- [frida/rpc_dump_requests.js](frida/rpc_dump_requests.js)
- [injector/inject.go](injector/inject.go)
- [injector/server.go](injector/server.go)
- [process/process.go](process/process.go)
- [process/wintrust/authenticode_windows.go.go](process/wintrust/authenticode_windows.go.go)
- [stub/main.go](stub/main.go)
- [web/server.go](web/server.go)

</details>



This glossary defines technical terms, domain concepts, and codebase-specific identifiers used in the `advantage` project. It serves as a reference for security researchers to understand the relationship between the Lenovo Vantage RPC architecture and the implementation details within this tool.

## Core Concepts

### RPC Authorization Model
Lenovo Vantage employs a trust-based authorization model for its Remote Procedure Call (RPC) interface. The RPC server validates that the calling process is a legitimate Lenovo-signed binary [README.md:5-7](). `advantage` bypasses this by injecting code into an existing trusted process to execute calls on the researcher's behalf [README.md:14-18]().

### Stage 1 (Shellcode Stub)
The initial payload injected into a target Lenovo process. It is a compiled Go binary (`stub.exe`) converted into position-independent shellcode using `donut` [README.md:24-37](). Its primary role is to act as a bridge between the Controller and the `VantageRpcClient.dll` [stub/main.go:61-115]().

### Stage 2 (RPC Payload)
The actual JSON data intended for the Lenovo RPC service. This payload contains the `contract`, `command`, and optional `payload` parameters [injector/inject.go:35-39](). It is fetched dynamically by the Stage 1 stub from the Controller's payload server [stub/main.go:15-29]().

### Relationship Diagram: Concepts to Code
The following diagram illustrates how natural language concepts map to specific entities and files in the codebase.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Target Process Discovery"]
        B["Shellcode Injection"]
        C["RPC Execution"]
        D["Result Retrieval"]
    end

    subgraph "Code Entity Space"
        A --> E["process.FindTargets()"]
        E --> F["process/process.go"]
        
        B --> G["injector.Injector.Inject()"]
        G --> H["injector/inject.go"]
        
        C --> I["stub.main()"]
        I --> J["stub/main.go"]
        J --> K["VantageRpcClient.dll!MakeRpcRequest"]
        
        D --> L["injector.readResponsePretty()"]
        L --> M["injector/server.go"]
    end
```
**Sources:** [README.md:11-19](), [process/process.go:125-171](), [injector/inject.go:48-99](), [stub/main.go:61-115](), [injector/server.go:78-109]()

---

## Technical Terms & Identifiers

### `VantageRpcClient.dll`
The client-side library used by Lenovo processes to communicate with the Vantage RPC service. It exports the critical `MakeRpcRequest` function [stub/main.go:89-90]().
*   **Location:** Usually found in the same directory as the target process or within versioned subdirectories of `C:\Program Files (x86)\Lenovo\VantageService` [stub/main.go:68-87]().

### `MakeRpcRequest`
The primary exported function in `VantageRpcClient.dll` used to dispatch commands.
*   **Signature:** It accepts a JSON request buffer, length, result callback, progress callback, and an endpoint GUID [stub/main.go:108-114]().
*   **Instrumentation:** This function is the primary target for Frida hooks to discover new contracts [frida/rpc_dump_contracts.js:11-18]().

### `loader.bin`
The shellcode representation of the `stub` package. It is embedded into the `advantage` binary using Go's `//go:embed` directive [injector/inject.go:17-18]().

### `resultChan`
A Go channel used by the `Injector` to synchronize the asynchronous HTTP response from the injected stub back to the main execution flow [injector/inject.go:32](), [injector/server.go:43]().

### `readResponsePretty`
A utility function that handles the recursive unwrapping of nested JSON strings often found in Lenovo RPC responses [injector/server.go:78-109]().

---

## Data Flow & System Architecture

The interaction between the Controller (the `advantage.exe` process) and the Target (the injected Lenovo process) follows a strict lifecycle.

**Execution Flow Diagram**
```mermaid
sequenceDiagram
    participant C as "advantage.exe (Controller)"
    participant T as "Lenovo Process (Target)"
    participant S as "Vantage RPC Service"

    C->>C: "process.FindTargets()"
    C->>T: "injector.Inject() (WriteProcessMemory/CreateRemoteThread)"
    Note over T: "loader.bin starts execution"
    T->>C: "GET /payload"
    C-->>T: "JSON {contract, command, payload}"
    Note over T: "stub/main.go calls MakeRpcRequest"
    T->>S: "RPC Call"
    S-->>T: "RPC Result"
    T->>C: "POST /result"
    Note over C: "injector.resultChan receives data"
    C->>C: "readResponsePretty()"
```
**Sources:** [process/process.go:125-171](), [injector/inject.go:48-99](), [stub/main.go:15-29](), [stub/main.go:108-114](), [injector/server.go:33-44]()

---

## Key File Pointers

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **Payload Server** | [injector/server.go:13-60]() | Ephemeral HTTP server on `127.0.0.1:31337`. |
| **Web UI Server** | [web/server.go:35-107]() | Management interface on `127.0.0.1:31338`. |
| **Authenticode Logic** | [process/wintrust/authenticode_windows.go.go:80-87]() | Logic to verify "Lenovo" signature subject. |
| **Process Enumeration** | [process/process.go:125-171]() | Uses `CreateToolhelp32Snapshot` to find targets. |
| **RPC Endpoint GUID** | [stub/main.go:93]() | `8EEFA2E8-D033-4A08-A484-139C0B09371D` |

**Sources:** [injector/server.go:47](), [web/server.go:94](), [process/wintrust/authenticode_windows.go.go:12-13](), [process/process.go:130](), [stub/main.go:93]()