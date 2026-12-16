<!-- source: DeepWiki mcp.deepwiki.com · repo rtfmkiesel/advantage · page 2 Architecture & Execution Flow · fetched 2026-11-16 -->

# Architecture & Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



The `advantage` tool employs a multi-stage injection architecture designed to bypass the Lenovo Vantage RPC authorization model. Because the Vantage RPC server validates that requests originate from a Lenovo-signed process, `advantage` acts as a controller that orchestrates the injection of a specialized stub into a legitimate Lenovo process to execute RPC commands on behalf of the researcher.

## System Overview

The execution flow involves three primary components:
1.  **The Controller (`advantage.exe`)**: Manages process discovery, hosts an ephemeral payload server, and performs the initial shellcode injection.
2.  **The Shellcode Stub (`loader.bin`)**: A PIC (Position Independent Code) blob generated from `stub/main.go` that runs inside the target process.
3.  **The RPC Client (`VantageRpcClient.dll`)**: A legitimate Lenovo library already present in the target process which the stub utilizes to communicate with the Vantage service.

### High-Level Interaction Diagram

This diagram illustrates the relationship between the controller's internal components and the target process.

```mermaid
graph TD
    subgraph "Controller (advantage.exe)"
        Main["main.go"]
        Discovery["process.FindTargets()"]
        Server["injector.PayloadServer"]
        Inj["injector.Inject()"]
    end

    subgraph "Target Lenovo Process (e.g., LenovoVantage.exe)"
        Stub["loader.bin (Stage 1)"]
        RPC["VantageRpcClient.dll"]
    end

    Main --> Discovery
    Main --> Server
    Main --> Inj
    Inj -- "CreateRemoteThread" --> Stub
    Stub -- "HTTP GET /payload" --> Server
    Stub -- "MakeRpcRequest()" --> RPC
    RPC -- "Progress/Result" --> Stub
    Stub -- "HTTP POST /result" --> Server
```
**Sources:** [README.md:11-19](), [main.go:62-84]()

---

## Component Roles

### Controller & Entry Point
The entry point in `main.go` handles CLI flag parsing and determines the execution mode: Diagnostic (`-targets`), Web UI (`-web`), or CLI-based injection. It orchestrates the `process` package for target identification and the `injector` package for the actual exploitation.
For details, see [Controller & Entry Point (main.go)](#2.1).

**Sources:** [main.go:26-33](), [main.go:35-84]()

### Process Discovery & Signature Verification
To ensure the injection target is valid, the `process` package enumerates running processes and filters them based on two criteria: they must be owned by the current user and must carry a valid Lenovo Authenticode signature. This prevents injection into system-level processes or non-Lenovo binaries.
For details, see [Process Discovery & Signature Verification](#2.2).

**Sources:** [main.go:42-50](), [main.go:65-72]()

### Shellcode Injection
The `injector` package encapsulates the logic for memory manipulation. It uses the standard Win32 API sequence—`OpenProcess`, `VirtualAllocEx`, `WriteProcessMemory`, and `CreateRemoteThread`—to execute the embedded `loader.bin` within the target's address space.
For details, see [Shellcode Injection (injector package)](#2.3).

**Sources:** [injector/injector.go:45-100](), [README.md:35-37]()

### Payload Server & Stage Communication
Communication between the injected stub and the controller is handled via an ephemeral HTTP server (defaulting to `localhost:31337`). This server serves the Stage 2 JSON payload (the RPC command details) and receives progress updates and the final execution result from the stub.
For details, see [Payload Server & Stage Communication](#2.4).

**Sources:** [README.md:13-18](), [injector/server.go:16-25]()

### Shellcode Stub
The stub is the "brain" inside the target process. It is a Go-based binary (`stub/main.go`) compiled and converted to shellcode using `donut`. Once running, it dynamically locates `VantageRpcClient.dll`, resolves the `MakeRpcRequest` export, and executes the requested command while streaming results back to the controller.
For details, see [Shellcode Stub (stub/main.go)](#2.5).

**Sources:** [README.md:24-33](), [stub/main.go:19-50]()

---

## Code Entity Map

The following diagram maps the logical execution stages to specific code entities and functions within the repository.

```mermaid
sequenceDiagram
    participant M as main.go
    participant P as process/targets.go
    participant I as injector/injector.go
    participant S as injector/server.go
    participant ST as stub/main.go

    M->>P: FindFirstTarget()
    P-->>M: Target PID
    M->>S: NewPayloadServer(RpcPayload)
    M->>I: Inject(pid)
    I->>ST: Write loader.bin & CreateRemoteThread
    activate ST
    ST->>S: GET /payload
    S-->>ST: RpcPayload (JSON)
    ST->>ST: Call VantageRpcClient.dll!MakeRpcRequest
    ST->>S: POST /result
    deactivate ST
    S-->>M: resultChan synchronization
```
**Sources:** [main.go:64-84](), [injector/injector.go:45-55](), [injector/server.go:60-90](), [stub/main.go:60-120]()

---

