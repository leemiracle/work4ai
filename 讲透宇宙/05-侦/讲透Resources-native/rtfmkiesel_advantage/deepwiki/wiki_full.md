# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [image.png](image.png)

</details>



`advantage` is a security auditing tool designed to facilitate research into the Lenovo Vantage RPC (Remote Procedure Call) mechanism. It allows researchers to execute arbitrary RPC commands by proxying them through legitimate, Lenovo-signed processes to satisfy authorization requirements.

### Purpose and Scope
The primary goal of `advantage` is to bypass the PID-based trust model used by Lenovo Vantage add-ins. Because the Vantage RPC server only accepts requests from processes signed by Lenovo, traditional auditing tools cannot interact with the service directly. `advantage` automates the process of discovering a suitable Lenovo process, injecting a shellcode stub into it, and using that stub to trigger RPC calls from a "trusted" context [README.md:3-7]().

For a deeper dive into the security model and the research that inspired this tool, see [Background & Security Research Context](#1.1).

---

### System Architecture
The tool operates using a multi-stage execution flow involving a controller (the main executable), an ephemeral payload server, and an injected shellcode stub.

#### Logic Flow: Controller to Target
The following diagram illustrates how the `advantage` controller interacts with the Windows environment and the target process.

**Diagram: System Component Interaction**
```mermaid
graph TD
    subgraph "advantage.exe (Controller Space)"
        [main.main] -- "orchestrates" --> [injector.Inject]
        [main.main] -- "starts" --> [PayloadServer]
    end

    subgraph "Windows OS Space"
        [injector.Inject] -- "WriteProcessMemory" --> [TargetProcess]
        [injector.Inject] -- "CreateRemoteThread" --> [TargetProcess]
    end

    subgraph "Target Process (Lenovo Signed)"
        [TargetProcess] -- "runs" --> [stub.exe/shellcode]
        [stub.exe/shellcode] -- "HTTP GET /payload" --> [PayloadServer]
        [stub.exe/shellcode] -- "LoadLibrary" --> [VantageRpcClient.dll]
        [stub.exe/shellcode] -- "MakeRpcRequest" --> [LenovoVantageService]
    end

    [PayloadServer] -- "Serves Stage 2 JSON" --> [stub.exe/shellcode]
```
**Sources:** [README.md:11-18](), [stub/main.go:1-100]()

---

### Core Components

#### 1. The Controller (`advantage.exe`)
The controller is the central orchestrator. It handles process discovery, signature verification, and the injection sequence. It can be operated via a command-line interface or a local web UI [README.md:58-74]().
*   **Process Discovery**: Uses the `process` package to find running binaries signed by Lenovo.
*   **Injection**: Uses the `injector` package to deploy `loader.bin` into the target memory space.

#### 2. The Payload Server
Upon execution, `advantage` spins up a temporary HTTP server on `localhost:31337` [README.md:13](). This server acts as a bridge to provide the RPC parameters (Contract, Command, and Payload) to the injected stub and receive the results.

#### 3. The Shellcode Stub (`stub.exe`)
The stub is a Go-based binary compiled and converted to shellcode using `donut` [README.md:30-33](). Once running inside a Lenovo process, it:
1.  Downloads the RPC details from the Payload Server.
2.  Locates `VantageRpcClient.dll` within the process.
3.  Invokes the RPC call.
4.  Reports the response back to the controller.

---

### Operational Modes
`advantage` supports two primary modes of operation to suit different auditing workflows.

| Mode | Trigger | Use Case |
| :--- | :--- | :--- |
| **CLI Mode** | `-contract`, `-command` | Automated testing, scripting, and quick single-command execution [README.md:76-81](). |
| **Web UI** | `-web` | Interactive exploration of targets and manual payload testing via a browser [README.md:84-93](). |

---

### Getting Started
To begin using the tool, you must first compile the stub and the main controller. This involves a specific build pipeline where the stub is transformed into shellcode.

For step-by-step instructions on compilation and environment setup, see [Build & Setup](#1.2).

**Diagram: Build Pipeline**
```mermaid
graph LR
    [stub/main.go] -- "go build" --> [stub.exe]
    [stub.exe] -- "donut" --> [loader.bin]
    [loader.bin] -- "embed" --> [injector/injector.go]
    [main.go] -- "go build" --> [advantage.exe]
```
**Sources:** [README.md:24-43]()

---
**Sources:**
*   [README.md:1-93]()
*   [stub/main.go:1-100]()

---

# Page: Background & Security Research Context

# Background & Security Research Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida/rpc_dump_contracts.js](frida/rpc_dump_contracts.js)
- [frida/rpc_dump_requests.js](frida/rpc_dump_requests.js)

</details>



The `advantage` tool is designed to facilitate security auditing of the Lenovo Vantage ecosystem. This ecosystem relies on a complex inter-process communication (IPC) model where various system components and "Add-ins" communicate via a centralized RPC mechanism.

## Lenovo Vantage RPC Authorization Model

Lenovo Vantage utilizes an RPC server to handle sensitive operations and configuration changes. Access to this RPC server is not open to all processes on the system. Instead, the server implements a strict authorization model based on process identity and authenticity.

### The Trust Constraint
The core security boundary is defined by the origin of the RPC call. The Vantage RPC server validates that any incoming request originates from a process whose executable binary is:
1.  **Currently Running**: The request must come from a valid Process ID (PID).
2.  **Trusted and Signed**: The binary associated with that PID must carry a valid Authenticode signature from **Lenovo**.

If a non-signed or third-party process attempts to communicate with the RPC server directly, the request is rejected. This prevents arbitrary user-mode applications from manipulating system settings or exploiting Vantage Add-ins.

### Implementation Detail: VantageRpcClient.dll
Communication with the RPC server is typically mediated through a specific library: `VantageRpcClient.dll`. This DLL exports a critical function used for all communications: `MakeRpcRequest`.

| Component | Role |
| :--- | :--- |
| **RPC Server** | Validates the calling process's signature and executes commands. |
| **VantageRpcClient.dll** | The client-side library used by Lenovo applications to format and send requests. |
| **MakeRpcRequest** | The primary exported function that handles the serialization and transmission of JSON-based RPC payloads. |

**Sources:**
- [README.md:5-9]()
- [frida/rpc_dump_contracts.js:7-11]()
- [frida/rpc_dump_requests.js:34-38]()

## Research Challenges

Auditing this system presents two primary challenges for security researchers:
1.  **Authorization Bypass**: To test the RPC surface, a researcher must find a way to issue commands from a "trusted" context.
2.  **API Discovery**: The RPC contracts (the valid combinations of `contract` and `command` strings) are not publicly documented and must be discovered through instrumentation.

## The Advantage Approach

`advantage` addresses the authorization constraint by using **Reflective Code Injection**. Rather than attempting to spoof a signature or bypass the server's validation logic, it injects a small stub into an existing, already-trusted Lenovo process.

### Execution Strategy
1.  **Discovery**: The tool scans for running processes signed by Lenovo (e.g., `LenovoVantage.exe`, `ImController.Service.exe`).
2.  **Injection**: It injects a Stage 1 shellcode stub into the target process.
3.  **Proxying**: The stub, now running inside a trusted PID, fetches a Stage 2 JSON payload from the `advantage` controller and invokes `MakeRpcRequest` within the context of the trusted process.

### System Interaction Diagram
The following diagram illustrates how `advantage` bridges the gap between the researcher's input and the authorized RPC environment.

**Advantage Authorization Proxy Flow**
```mermaid
graph TD
    subgraph "Researcher Space"
        A["advantage.exe (Controller)"]
    end

    subgraph "Trusted Process (e.g. LenovoVantage.exe)"
        B["loader.bin (Shellcode)"]
        C["stub.exe (Stage 2 Payload)"]
        D["VantageRpcClient.dll"]
    end

    subgraph "System Services"
        E["Vantage RPC Server"]
    end

    A -- "1. Inject Shellcode" --> B
    B -- "2. Fetch JSON Command" --> A
    B -- "3. Load/Execute" --> C
    C -- "4. MakeRpcRequest(JSON)" --> D
    D -- "5. Authorized RPC Call" --> E
    E -- "6. Result" --> D
    D -- "7. Return Data" --> C
    C -- "8. Report Result" --> A
```
**Sources:**
- [README.md:11-18]()
- [stub/main.go:1-10]() (Referenced via context of `MakeRpcRequest` usage)

## Reconnaissance & Discovery

Before a researcher can use `advantage` to trigger a specific command, they must identify the available `contract` and `command` pairs. The project provides Frida scripts to intercept calls to `VantageRpcClient.dll!MakeRpcRequest` in real-time.

### Contract Discovery (`rpc_dump_contracts.js`)
This script hooks the `MakeRpcRequest` function and extracts the `contract` and `command` fields from the JSON buffer passed as the first argument. It uses a `Set` called `knownCC` to deduplicate findings and print a clean list of available APIs.

### Request Normalization (`rpc_dump_requests.js`)
Vantage often uses nested JSON (JSON strings inside JSON fields). The `rpc_dump_requests.js` script provides a recursive normalization pipeline:
- **`tryParseJSON`**: Attempts to parse a string as JSON.
- **`unwrapJSON`**: Recursively traverses objects and arrays to find and parse nested JSON strings, providing a "fully unwrapped" view of the RPC data.

**API Discovery Logic**
```mermaid
graph LR
    subgraph "VantageRpcClient.dll"
        MRR["MakeRpcRequest(requestPtr, length)"]
    end

    subgraph "Frida Instrumentation"
        Hook["Interceptor.attach"]
        Parse["JSON.parse(strData)"]
        Unwrap["unwrapJSON()"]
        Set["knownCC (Deduplication)"]
    end

    MRR --> Hook
    Hook --> Parse
    Parse --> Unwrap
    Parse --> Set
    Set --> Output["Console: 'Contract:Command'"]
```

**Sources:**
- [frida/rpc_dump_contracts.js:1-35]()
- [frida/rpc_dump_requests.js:1-28]()
- [frida/rpc_dump_requests.js:45-57]()

---

# Page: Build & Setup

# Build & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [stub/go.mod](stub/go.mod)

</details>



This page provides detailed technical instructions for building the `advantage` toolkit. The build process is a multi-stage pipeline that involves compiling a Go-based injection stub, transforming it into position-independent shellcode using `donut`, and embedding that shellcode into the final controller binary.

## Build Process Overview

The `advantage` tool operates by injecting code into a trusted Lenovo process to bypass RPC authorization checks. To achieve this, the build process follows a specific sequence:

1.  **Stub Compilation**: The `stub/main.go` file is compiled into a standalone Windows executable (`stub.exe`).
2.  **Shellcode Conversion**: `stub.exe` is processed by `donut` to create `loader.bin`, a shellcode blob.
3.  **Static Embedding**: The `loader.bin` file is placed in the `injector` directory where it is embedded into the main Go package via `//go:embed`.
4.  **Controller Compilation**: The main project is compiled into `advantage.exe`.

### Build Workflow Diagram

This diagram illustrates the transformation of source code into the final operational artifacts.

**Advantage Build Pipeline**
```mermaid
graph TD
    subgraph "Stage 1: Stub Development"
        A["stub/main.go"] -- "go build" --> B["stub.exe"]
    end

    subgraph "Stage 2: Shellcode Generation"
        B -- "donut (amd64)" --> C["loader.bin"]
    end

    subgraph "Stage 3: Controller Integration"
        C -- "Move to ./injector/" --> D["injector/loader.bin"]
        D -- "//go:embed" --> E["injector package"]
        F["main.go"] -- "imports" --> E
        E -- "go build" --> G["advantage.exe"]
    end
```
Sources: [README.md:20-43](), [injector/injector.go:1-15]() (Note: `injector.go` content inferred from README build instructions and typical Go embedding patterns).

---

## Step-by-Step Instructions

### 1. Compiling the Stub
The stub is a lightweight Go program designed to run inside the memory space of a Lenovo process. It handles fetching the RPC payload and executing the `MakeRpcRequest` via `VantageRpcClient.dll`.

**Windows (PowerShell):**
```ps1
go build -ldflags="-s -w" -o .\stub.exe .\stub\main.go
```

**Linux (Cross-Compilation):**
```sh
GOOS=windows GOARCH=amd64 go build -ldflags="-s -w" -o ./stub.exe ./stub/main.go
```
The `-ldflags="-s -w"` flags are used to strip symbol tables and debug information, reducing the size of the resulting binary before it is converted to shellcode.

Sources: [README.md:24-28](), [README.md:49-50](), [stub/go.mod:1-4]()

### 2. Converting to Shellcode with Donut
The `stub.exe` cannot be injected directly as a PE file using simple memory writing. It must be converted into position-independent shellcode (PIC). The project uses `donut` for this purpose.

**Command:**
```sh
donut --arch:amd64 --method:RunProcess --input:stub.exe -b 1 -x 1 -y -t
```

| Flag | Purpose |
| :--- | :--- |
| `--arch:amd64` | Targets 64-bit Lenovo processes. |
| `--method:RunProcess` | Execution method for the PE. |
| `-b 1` | Entropy level (1 = none/low). |
| `-x 1` | Exit thread after completion. |
| `-y` | Create a new thread for the payload. |
| `-t` | Run as a background thread. |

After generation, the resulting `loader.bin` must be moved to the `injector/` directory.

Sources: [README.md:30-37](), [README.md:51-52]()

### 3. Building the Advantage Controller
The final step builds the `advantage.exe` controller. This binary contains the logic for process discovery, the payload server, and the injector that uses the embedded `loader.bin`.

**Windows (PowerShell):**
```ps1
go build -ldflags="-s -w" -o .\advantage.exe .
```

**Linux (Cross-Compilation):**
```sh
GOOS=windows GOARCH=amd64 go build -ldflags="-s -w" -o ./advantage.exe .
```

Sources: [README.md:39-43](), [README.md:53-54]()

---

## Data Flow: From Build to Execution

The following diagram maps the build-time entities to their runtime counterparts, showing how the embedded shellcode eventually reaches the target process.

**Build Entity to Runtime Execution Map**
```mermaid
graph LR
    subgraph "Build Time (Local Machine)"
        S1["stub.exe"]
        L1["loader.bin (Shellcode)"]
        A1["advantage.exe (Controller)"]
    end

    subgraph "Runtime (Target Machine)"
        A2["advantage.exe Process"]
        P1["Payload Server (localhost:31337)"]
        T1["Target Lenovo Process (PID)"]
    end

    L1 -- "Embedded via go:embed" --> A1
    A1 -- "Spawns" --> A2
    A2 -- "Starts" --> P1
    A2 -- "WriteProcessMemory(loader.bin)" --> T1
    T1 -- "Fetch Stage 2" --> P1
```
Sources: [README.md:11-19](), [README.md:35-43]()

## Requirements & Dependencies

The project requires **Go 1.25 or newer**. External dependencies are managed via `go.mod` and include low-level Windows system access libraries.

| Dependency | Purpose |
| :--- | :--- |
| `golang.org/x/sys` | Win32 API access for injection and process management. |
| `github.com/dblohm7/wingoes` | Windows-specific utility functions. |
| `donut` | External tool required for PE-to-Shellcode conversion. |

Sources: [README.md:22](), [go.mod:1-11]()

---

# Page: Architecture & Execution Flow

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

# Page: Controller & Entry Point (main.go)

# Controller & Entry Point (main.go)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



The `main.go` file serves as the primary entry point for the `advantage` tool. It is responsible for parsing command-line interface (CLI) flags, determining the operational mode, and orchestrating the discovery of suitable Lenovo-signed processes for shellcode injection.

## Overview and Initialization

The application is constrained to the Windows platform via build tags [main.go:1](). It imports internal packages for process discovery (`process`), shellcode injection (`injector`), and the web interface (`web`) [main.go:12-14]().

The execution flow begins with the definition of several global configuration variables that map directly to CLI flags:
* `pid`: The specific Process ID to target.
* `contract`: The Lenovo RPC contract name.
* `command`: The specific command within the RPC contract.
* `payloadBody`: The JSON-formatted data for the RPC call.
* `listproc`: A boolean flag to trigger diagnostic target listing.
* `webui`: A boolean flag to launch the browser-based interface.

### Flag Parsing and Validation
The `main()` function initializes these flags using the standard `flag` package [main.go:27-33](). Before proceeding, the controller validates that if the user is not listing targets or starting the web UI, both `-contract` and `-command` must be provided [main.go:35-38]().

Sources: [main.go:1-38]()

## Operational Modes

The controller operates in one of three distinct modes based on the provided flags.

### 1. Target Listing Mode (`-targets`)
When the `-targets` flag is set, the controller calls `process.FindTargets()` [main.go:42](). This function returns a slice of processes that are both owned by the current user and verified with a Lenovo Authenticode signature. The controller iterates through this list and prints the PID and binary path for each candidate [main.go:48-50]().

### 2. Web UI Mode (`-web`)
In web mode, the controller instantiates a new server via `web.NewServer()` and invokes `server.Start()` [main.go:54-55](). It then enters a blocking state using a signal channel (`chanSignal`) to wait for termination signals (`SIGINT`, `SIGTERM`), ensuring a clean shutdown via `server.Stop()` [main.go:56-61]().

### 3. CLI Injection Mode (Default)
This is the primary automated mode for security auditing.
1. **Auto-Discovery**: If no PID is specified (`pid == 0`), the controller calls `process.FindFirstTarget()` to automatically select the first available Lenovo-signed process [main.go:64-72]().
2. **Orchestration**: It initializes an `injector.RpcPayload` with the provided contract, command, and payload [main.go:74-78]().
3. **Execution**: It creates an injector instance and calls `in.Inject(pid)`, which handles the memory allocation, shellcode writing, and thread execution in the target process [main.go:80-83]().

### Execution Flow Diagram
The following diagram illustrates the decision logic within `main.go` and how it interacts with other packages.

**Main Execution Logic**
```mermaid
graph TD
    START["main.go:main()"] --> FLAGS["Parse CLI Flags"]
    FLAGS --> MODE_CHECK{"Check Flags"}
    
    MODE_CHECK -- "-targets" --> LIST_PROC["process.FindTargets()"]
    LIST_PROC --> PRINT_TARGETS["Print PIDs and Binaries"]
    
    MODE_CHECK -- "-web" --> WEB_START["web.NewServer()"]
    WEB_START --> WEB_RUN["server.Start()"]
    WEB_RUN --> WAIT_SIG["Wait for SIGINT/SIGTERM"]
    
    MODE_CHECK -- "Default (CLI)" --> PID_CHECK{"pid == 0?"}
    PID_CHECK -- "Yes" --> FIND_ONE["process.FindFirstTarget()"]
    PID_CHECK -- "No" --> PREP_INJECT["injector.New(RpcPayload)"]
    FIND_ONE --> PREP_INJECT
    PREP_INJECT --> DO_INJECT["injector.Inject(pid)"]
```
Sources: [main.go:40-84]()

## Data Flow and Entity Mapping

The controller acts as a bridge between the user's intent (CLI arguments) and the low-level injection logic. It transforms raw string inputs into structured `RpcPayload` objects required by the injection subsystem.

### Controller to Injector Mapping
| Code Entity | Source | Role |
| :--- | :--- | :--- |
| `contract` | [main.go:19]() | User-supplied string identifying the RPC interface. |
| `command` | [main.go:20]() | User-supplied string identifying the RPC function. |
| `payloadBody` | [main.go:21]() | User-supplied JSON string for the RPC arguments. |
| `injector.RpcPayload` | [injector/injector.go]() | Struct that bundles the above for the payload server. |
| `in.Inject(pid)` | [main.go:80]() | Orchestration call to perform the cross-process injection. |

### Component Interaction Diagram
This diagram shows the relationship between the `main` package entities and the external packages they control.

**Package Orchestration**
```mermaid
graph LR
    subgraph "Main Package (main.go)"
        M_PID["pid (var)"]
        M_PAYLOAD["payloadBody (var)"]
        M_MAIN["main()"]
    end

    subgraph "Process Package"
        P_FIND["process.FindTargets()"]
        P_FIRST["process.FindFirstTarget()"]
    end

    subgraph "Injector Package"
        I_NEW["injector.New()"]
        I_INJECT["injector.Inject()"]
        I_STRUCT["injector.RpcPayload"]
    end

    M_MAIN --> P_FIND
    M_MAIN --> P_FIRST
    P_FIRST --> M_PID
    M_PAYLOAD --> I_STRUCT
    M_PID --> I_INJECT
    I_NEW --> I_INJECT
```
Sources: [main.go:17-33](), [main.go:64-83]()

---

# Page: Process Discovery & Signature Verification

# Process Discovery & Signature Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [process/process.go](process/process.go)
- [process/wintrust/authenticode_windows.go.go](process/wintrust/authenticode_windows.go.go)
- [process/wintrust/zsyscall_windows.go.go](process/wintrust/zsyscall_windows.go.go)

</details>



The `process` package is responsible for identifying valid injection targets on the host system. Because the Lenovo Vantage RPC service validates that callers are signed by Lenovo, the discovery logic must verify the Authenticode signatures of running processes and ensure they are executing within the current user's session to allow for successful cross-process interaction.

## Process Enumeration & Filtering

The discovery mechanism uses the Windows Toolhelp32 API to snapshot running processes. It applies a multi-stage filter to identify suitable candidates for shellcode injection.

### Target Selection Criteria
A process is considered a valid target if it meets the following three conditions:
1. **Signature Match**: The process binary must have an Authenticode signature containing the string "lenovo" [process/process.go:122-123]().
2. **Session Ownership**: The process must be owned by the same user running `advantage.exe` [process/process.go:117-119]().
3. **Exclusion List**: Processes matching `GenericMessagingAddin` are explicitly ignored due to observed stability issues with shellcode execution [process/process.go:155]().

### Discovery Logic Flow
The following diagram illustrates the data flow from the system process list to the filtered `Process` structs used by the injector.

**Process Discovery Pipeline**
```mermaid
graph TD
    subgraph "Windows System Space"
        A["System Process List"]
    end

    subgraph "Code Entity Space: process package"
        B["FindTargets() / FindFirstTarget()"]
        C["syscall.CreateToolhelp32Snapshot"]
        D["gatherProcInfos()"]
        E["getProcessOwner()"]
        F["getExePath()"]
        G["authenticode.QueryCertSubject()"]
        H["Filter: 'lenovo' && currentUser"]
    end

    A --> C
    C --> B
    B --> D
    D --> E
    D --> F
    D --> G
    G --> H
    E --> H
    H -- "Match Found" --> I["Process Struct"]
```
Sources: [process/process.go:24-45](), [process/process.go:125-171](), [process/process.go:173-213]()

## Authenticode Signature Verification

The `wintrust` sub-package (aliased as `authenticode`) provides the technical implementation for extracting certificate information from PE (Portable Executable) files. It handles both embedded signatures and those stored in external catalog files.

### Key Functions and Data Structures
- **`QueryCertSubject(path string)`**: The primary entry point used by the process scanner. It attempts to resolve the certificate subject name and indicates if the signature was `SigProvEmbedded` or `SigProvCatalog` [process/wintrust/authenticode_windows.go.go:80-87]().
- **`queryPE(utf16Path, verify)`**: Internal orchestrator that first checks for embedded signatures via `queryEmbeddedCertSubject` and falls back to `queryCatalogCertSubject` if none are found [process/wintrust/authenticode_windows.go.go:89-106]().
- **`objectQuery`**: A helper struct used to manage handles for `crypt32.dll` operations, specifically `certStore` and `cryptMsg` [process/wintrust/authenticode_windows.go.go:173-177]().

### Signature Extraction Process
The package interacts with several Windows system DLLs to perform verification:
- **`crypt32.dll`**: Used for querying certificate objects and retrieving signer parameters [process/wintrust/zsyscall_windows.go.go:42]().
- **`wintrust.dll`**: Used for catalog-based signature lookups (e.g., `CryptCATAdminAcquireContext2`) [process/wintrust/zsyscall_windows.go.go:44]().
- **`msi.dll`**: Used specifically for verifying Windows Installer packages if encountered [process/wintrust/zsyscall_windows.go.go:43]().

**Signature Resolution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Path["File Path"]
        Sub["Subject Name"]
    end

    subgraph "Code Entity Space: authenticode package"
        QS["QueryCertSubject()"]
        QPE["queryPE()"]
        OQ["objectQuery struct"]
        CQO["windows.CryptQueryObject"]
        CMP["cryptMsgGetParam()"]
        GNS["windows.CertGetNameString"]
    end

    Path --> QS
    QS --> QPE
    QPE --> OQ
    OQ --> CQO
    CQO --> CMP
    CMP --> GNS
    GNS --> Sub
```
Sources: [process/wintrust/authenticode_windows.go.go:89-106](), [process/wintrust/authenticode_windows.go.go:179-198](), [process/wintrust/authenticode_windows.go.go:218-256](), [process/wintrust/zsyscall_windows.go.go:41-56]()

## Process Metadata Extraction

The `Process` struct [process/process.go:16-22]() aggregates various system attributes required for the injection decision:

| Field | Source Function | Description |
| :--- | :--- | :--- |
| `PID` | `syscall.ProcessEntry32` | The unique Process Identifier [process/process.go:150](). |
| `Owner` | `getProcessOwner` | The Domain\User string associated with the process token [process/process.go:70](). |
| `Exe` | `getExePath` | The full absolute path to the process image [process/process.go:114](). |
| `CertSubject` | `QueryCertSubject` | The "Simple Display Name" of the certificate signer [process/wintrust/authenticode_windows.go.go:145-152](). |

### Security Context Resolution
To determine if a process is "owned" by the current user, the package:
1. Opens the process with `PROCESS_QUERY_INFORMATION` [process/process.go:48]().
2. Retrieves the Process Token via `OpenProcessToken` [process/process.go:55]().
3. Calls `GetTokenInformation` to extract the `TokenUser` [process/process.go:86]().
4. Uses `LookupAccount` to convert the SID (Security Identifier) into a human-readable `domain\user` string [process/process.go:65]().

Sources: [process/process.go:47-72](), [process/process.go:82-97](), [process/process.go:99-115]()

---

# Page: Shellcode Injection (injector package)

# Shellcode Injection (injector package)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [injector/inject.go](injector/inject.go)
- [injector/server.go](injector/server.go)

</details>



The `injector` package is responsible for the core exploitation mechanic of `advantage`: injecting a malicious stub into a legitimate, Lenovo-signed process to bypass RPC authorization checks. It manages the lifecycle of the injection process, from Win32 API orchestration to hosting an ephemeral C2-style server for stage delivery and result collection.

### Shellcode Embedding

The package utilizes Go's `//go:embed` directive to include the pre-compiled shellcode directly within the `advantage` binary [injector/inject.go:17-18](). 

The embedded file, `loader.bin`, is a position-independent version of the `stub/` project. It is generated by compiling `stub/main.go` and then processing it with `donut` using specific parameters to ensure it can execute within the memory space of a remote process [injector/inject.go:15-16]().

### Win32 API Orchestration

The injection follows a classic remote thread injection pattern. The package uses `syscall.NewLazyDLL` to load `kernel32.dll` and retrieves function pointers for the necessary Win32 procedures [injector/inject.go:22-27]().

| API Function | Role in `injector` |
| :--- | :--- |
| `OpenProcess` | Obtains a handle to the target PID with `PROCESS_ALL_ACCESS` (0x001F0FFF) [injector/inject.go:54-58](). |
| `VirtualAllocEx` | Allocates a memory region in the target process with `PAGE_EXECUTE_READWRITE` (0x40) [injector/inject.go:65-71](). |
| `WriteProcessMemory` | Copies the `stubshellcode` byte slice into the allocated memory [injector/inject.go:77](). |
| `CreateRemoteThread` | Initiates execution by creating a thread at the start address of the shellcode [injector/inject.go:83-91](). |

**Injection Logic Flow**
The following diagram illustrates the transition from the Go `Injector` struct to the system-level Win32 calls.

Title: Injection Execution Flow
```mermaid
graph TD
    subgraph "injector Package"
        A["Injector.Inject(pid)"] --> B["startPayloadServer()"]
        B --> C["Win32 API Chain"]
    end

    subgraph "Win32 API (kernel32.dll)"
        C --> D["openProcess.Call()"]
        D --> E["virtualAllocEx.Call()"]
        E --> F["writeProcessMemory.Call()"]
        F --> G["createRemoteThread.Call()"]
    end

    subgraph "Target Process"
        G -.-> H["loader.bin Execution"]
    end

    H -- "GET /payload" --> B
```
Sources: [injector/inject.go:48-99](), [injector/server.go:13-22]()

### Payload Server & Stage Synchronization

The `injector` does not just "fire and forget." It coordinates a two-stage execution via an internal HTTP server running on `127.0.0.1:31337` [injector/server.go:47]().

1.  **Stage 1 (Payload Delivery):** The injected shellcode reaches back to the `/payload` endpoint to fetch the `RpcPayload` (Contract, Command, and Data) [injector/server.go:17-22]().
2.  **Stage 2 (Result Reporting):** After the stub executes the RPC call inside the Lenovo process, it sends the result back to the `/result` endpoint [injector/server.go:33-44]().

Synchronization is handled via `injector.resultChan` [injector/inject.go:32](). The `Inject` function blocks on `waitForResponse()`, which waits for either a message on the channel or a 10-second timeout [injector/server.go:69-76]().

Title: Data Flow and Entity Mapping
```mermaid
sequenceDiagram
    participant I as "Injector (injector/inject.go)"
    participant S as "HTTPServer (injector/server.go)"
    participant T as "Target Process (Remote)"

    I->>S: "startPayloadServer()"
    I->>T: "CreateRemoteThread(loader.bin)"
    Note over T: Shellcode starts running
    T->>S: "GET /payload"
    S-->>T: "JSON(RpcPayload)"
    Note over T: Executes RPC Request
    T->>S: "POST /result"
    S->>I: "resultChan <- output"
    I-->>I: "stopPayloadServer()"
```
Sources: [injector/inject.go:48-50](), [injector/server.go:33-44](), [injector/server.go:73]()

### Handle Management and Error Handling

The package implements strict cleanup and error checking to prevent resource leaks and crashes:

*   **Handle Lifecycle:** Both the process handle (`hProc`) and the remote thread handle (`hThread`) are closed using `syscall.CloseHandle` via `defer` or immediate calls once they are no longer needed [injector/inject.go:62](), [injector/inject.go:95]().
*   **Concurrency Control:** A `sync.Mutex` (`muInjector`) ensures that only one payload server instance is active at a time, preventing port binding conflicts [injector/inject.go:20](), [injector/server.go:14](), [injector/server.go:63]().
*   **Win32 Error Pattern:** Because `syscall.NewLazyDLL` returns "The operation completed successfully" as an error even on success, the code explicitly checks for this string to avoid false positives [injector/inject.go:59](), [injector/inject.go:72](), [injector/inject.go:78]().

### Response Normalization

The `readResponsePretty` function handles the complexity of nested JSON returned by Lenovo RPC services. It reads the raw response, unmarshals it, and specifically looks for a `payload` field. If that field contains a stringified JSON object (a common pattern in Lenovo's architecture), it recursively unmarshals it before re-encoding the entire response with indentation for display [injector/server.go:78-109]().

Sources: [injector/inject.go:1-100](), [injector/server.go:1-110]()

---

# Page: Payload Server & Stage Communication

# Payload Server & Stage Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [injector/inject.go](injector/inject.go)
- [injector/server.go](injector/server.go)

</details>



This page details the ephemeral HTTP server mechanism used by `advantage` to communicate with the injected shellcode. This server acts as the bridge between the controller (running as the user) and the Stage 2 payload (running inside the Lenovo-signed process), facilitating the delivery of RPC instructions and the retrieval of results.

## Overview

The communication lifecycle is divided into two primary stages:
1.  **Stage 1 (Payload Delivery):** The injected shellcode fetches the specific RPC contract, command, and parameters from the controller.
2.  **Stage 2 (Result Reporting):** The shellcode executes the RPC call via `VantageRpcClient.dll` and reports progress and final results back to the controller.

The controller hosts an HTTP server on `127.0.0.1:31337` to facilitate this exchange [injector/server.go:46-49]().

## The Payload Server

The `Injector` struct manages the lifecycle of the HTTP server [injector/inject.go:29-33](). When `Inject(pid)` is called, it starts the server before triggering the remote thread [injector/inject.go:48-50]().

### Endpoints

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/payload` | `GET` | Serves the `RpcPayload` (Contract, Command, and JSON parameters) to the injected stub [injector/server.go:17-22](). |
| `/progress` | `POST` | Receives intermediate updates from the stub during long-running RPC operations [injector/server.go:23-32](). |
| `/result` | `POST` | Receives the final RPC response and triggers the `resultChan` synchronization [injector/server.go:33-44](). |

### Entity Mapping: Communication Flow

The following diagram maps the logical stages of execution to the specific Go functions and HTTP routes.

**Stage 1 & Stage 2 Lifecycle**
```mermaid
sequenceDiagram
    participant C as Injector (Controller)
    participant S as Injected Stub (Stage 1/2)
    
    Note over C: startPayloadServer()
    C->>C: ListenAndServe("127.0.0.1:31337")
    
    Note over S: Stage 1: Fetch Config
    S->>C: GET /payload
    C-->>S: 200 OK (JSON: RpcPayload)
    
    Note over S: Stage 2: Execute RPC
    S->>S: Call VantageRpcClient!MakeRpcRequest
    
    opt Intermediate Progress
        S->>C: POST /progress (JSON: Progress Data)
        C->>C: readResponsePretty()
    end
    
    Note over S: Final Result
    S->>C: POST /result (JSON: RPC Output)
    C->>C: readResponsePretty()
    C->>C: resultChan <- output
    
    Note over C: waitForResponse() returns
    C->>C: stopPayloadServer()
```
Sources: [injector/server.go:13-60](), [injector/inject.go:48-50](), [injector/server.go:69-76]()

## Synchronization Pattern

The `Injector` uses a channel-based synchronization pattern to bridge the asynchronous nature of the HTTP server with the synchronous `Inject` method.

1.  **Initialization:** The `Injector` is initialized with a `resultChan` [injector/inject.go:41-46]().
2.  **Waiting:** After injecting the shellcode, the `Inject` function calls `waitForResponse()` [injector/inject.go:98]().
3.  **Blocking:** `waitForResponse()` utilizes a `select` statement to wait for either a message on `resultChan` or a 10-second timeout [injector/server.go:69-76]().
4.  **Completion:** When the `/result` handler receives a POST request, it writes the response body to `resultChan`, unblocking the main execution thread [injector/server.go:43]().

## Response Processing

The Vantage RPC system often returns nested JSON strings (where a JSON field value is itself a string containing JSON). The `readResponsePretty` function handles this to ensure logs and CLI output are readable.

### Nested-JSON Unwrapping Logic

The function `readResponsePretty` performs the following steps [injector/server.go:78-109]():
1.  **Read:** Reads the raw bytes from the request body.
2.  **Initial Unmarshal:** Attempts to parse the data into a generic `any` interface.
3.  **Recursive Check:** If the object is a map and contains a key named `"payload"`, it checks if that value is a string [injector/server.go:90-92]().
4.  **Deep Parse:** If the `"payload"` value is a string, it attempts to `json.Unmarshal` that string into a nested object [injector/server.go:95-98]().
5.  **Re-serialization:** Marshals the final (potentially modified) object back to JSON with indentation using `json.MarshalIndent` [injector/server.go:103]().

**Entity Mapping: Response Pipeline**
```mermaid
graph TD
    A["HTTP Request Body (io.Reader)"] --> B["io.ReadAll()"]
    B --> C["json.Unmarshal() into 'response'"]
    C --> D{Check if Map?}
    D -- "Yes" --> E{Has 'payload' key?}
    E -- "Yes" --> F{Is 'payload' a String?}
    F -- "Yes" --> G["json.Unmarshal(payloadStr)"]
    G --> H["Replace String with Object"]
    H --> I["json.MarshalIndent()"]
    D -- "No" --> I
    E -- "No" --> I
    F -- "No" --> I
    I --> J["Return Pretty JSON []byte"]
```
Sources: [injector/server.go:78-109]()

## Server Concurrency Control

To prevent port conflicts and race conditions when multiple injection attempts occur, the `injector` package uses a global mutex `muInjector` [injector/inject.go:20](). 

-   `startPayloadServer()` acquires the lock [injector/server.go:14]().
-   `stopPayloadServer()` releases the lock using a `defer` statement after shutting down the server [injector/server.go:62-65]().
-   The server is shut down gracefully using `context.Background()` to ensure all pending requests are handled before the controller continues [injector/server.go:65]().

Sources: [injector/inject.go:20](), [injector/server.go:13-14](), [injector/server.go:62-67]()

---

# Page: Shellcode Stub (stub/main.go)

# Shellcode Stub (stub/main.go)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stub/go.mod](stub/go.mod)
- [stub/main.go](stub/main.go)

</details>



The Shellcode Stub is a specialized Go binary designed to be compiled into an executable, converted into shellcode (via tools like Donut), and injected into a Lenovo-signed process. Its primary responsibility is to act as a bridge between the Advantage Controller and the `VantageRpcClient.dll` library already present on the target system. By running inside a legitimate Lenovo process, the stub inherits the necessary Authenticode permissions to successfully authorize RPC requests to the Lenovo Vantage service.

## Execution Lifecycle

The stub follows a linear execution flow once the injector triggers its entry point in the remote process. It operates by communicating back to the ephemeral payload server hosted by the controller on `127.0.0.1:31337`.

### 1. Payload Acquisition
Upon startup, the stub calls `fetchPayload()` [stub/main.go:62-62](). This function performs an HTTP GET request to `http://127.0.0.1:31337/payload` [stub/main.go:17-17](). The controller responds with the Stage 2 JSON payload (containing the contract, command, and arguments) [stub/main.go:15-29]().

### 2. Library Discovery
The stub must locate `VantageRpcClient.dll` to access the `MakeRpcRequest` export. It attempts two locations:
1.  **Relative Path**: It first checks the current working directory of the injected process [stub/main.go:69-70]().
2.  **Service Directory**: If not found, it traverses `C:\Program Files (x86)\Lenovo\VantageService` to find the versioned subdirectory and targets the `x64` DLL path [stub/main.go:75-86]().

### 3. RPC Invocation
The stub loads the DLL using `syscall.NewLazyDLL` and retrieves the address of `MakeRpcRequest` [stub/main.go:89-90](). It then prepares the RPC call:
*   **Endpoint**: A hardcoded GUID `8EEFA2E8-D033-4A08-A484-139C0B09371D` [stub/main.go:93-93]().
*   **Callbacks**: It creates two Windows callbacks using `syscall.NewCallback` to handle asynchronous responses from the RPC engine [stub/main.go:99-106]().

### 4. Reporting
When the RPC engine executes, it invokes the provided callbacks. The stub wraps these callbacks to transmit data back to the controller via HTTP POST requests to `/result` or `/progress` [stub/main.go:31-40]().

**Sources:**
* [stub/main.go:15-115]()

## Data Flow Architecture

The following diagram illustrates the interaction between the injected stub, the local controller, and the Lenovo DLL.

### Logic Flow and Network Communication
"The Stub acts as an HTTP client to the Controller and a C-API client to the Vantage DLL."

```mermaid
graph TD
    subgraph "Injected Lenovo Process"
        STUB["stub/main.go (Main)"]
        DLL["VantageRpcClient.dll"]
        RESULT_CB["resultCallback"]
        PROG_CB["progressCallback"]
    end

    subgraph "Advantage Controller (127.0.0.1:31337)"
        SRV_PAYLOAD["/payload"]
        SRV_RESULT["/result"]
        SRV_PROG["/progress"]
    end

    STUB -- "GET" --> SRV_PAYLOAD
    SRV_PAYLOAD -- "Stage 2 JSON" --> STUB
    STUB -- "procMakeRpcRequest.Call()" --> DLL
    DLL -- "Async Result" --> RESULT_CB
    DLL -- "Async Progress" --> PROG_CB
    RESULT_CB -- "POST (JSON)" --> SRV_RESULT
    PROG_CB -- "POST (JSON)" --> SRV_PROG
```
**Sources:**
* [stub/main.go:17-17]()
* [stub/main.go:33-33]()
* [stub/main.go:54-59]()
* [stub/main.go:108-114]()

## Key Functions

### Callback Implementation
The stub implements two callback functions required by the Lenovo RPC signature. Both functions utilize `unsafe.Slice` to convert the raw C-style pointers and lengths provided by the DLL into Go byte slices for transmission [stub/main.go:46-47](), [stub/main.go:56-57]().

| Function | Purpose | Controller Endpoint |
| :--- | :--- | :--- |
| `progressCallback` | Handles intermediate status updates from the RPC service. [stub/main.go:44-51]() | `/progress` |
| `resultCallback` | Handles the final JSON response from the requested contract. [stub/main.go:54-59]() | `/result` |

### MakeRpcRequest Signature
The stub interacts with the DLL using the following signature mapping [stub/main.go:108-114]():

```go
_, _, _ = procMakeRpcRequest.Call(
    uintptr(unsafe.Pointer(&payload[0])), // [1] Pointer to Stage 2 JSON
    uintptr(len(payload)),                // [2] Length of JSON
    resultCallbackPtr,                   // [3] Function pointer for results
    progressCallbackPtr,                 // [4] Function pointer for progress
    uintptr(unsafe.Pointer(endpointUTF16)), // [5] UTF16 Endpoint GUID
)
```

**Sources:**
* [stub/main.go:42-59]()
* [stub/main.go:89-114]()

## Component Mapping

This diagram bridges the conceptual RPC flow to the specific Go entities in `stub/main.go`.

```mermaid
classDiagram
    class StubMain {
        +fetchPayload()
        +sendResponse()
        +main()
    }
    class Callbacks {
        +progressCallback(data, length)
        +resultCallback(data, length)
    }
    class Win32_Interop {
        +syscall.NewLazyDLL
        +syscall.NewCallback
        +procMakeRpcRequest.Call
    }

    StubMain --> Win32_Interop : "Loads VantageRpcClient.dll"
    Win32_Interop --> Callbacks : "Wraps via syscall.NewCallback"
    Callbacks --> StubMain : "Calls sendResponse()"
```

**Sources:**
* [stub/main.go:15-15]()
* [stub/main.go:31-31]()
* [stub/main.go:44-44]()
* [stub/main.go:54-54]()
* [stub/main.go:89-91]()
* [stub/main.go:99-106]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [web/index.html](web/index.html)
- [web/server.go](web/server.go)

</details>



The `advantage` tool provides two distinct interfaces for orchestrating shellcode injection and executing RPC commands within Lenovo-signed processes. While both interfaces ultimately utilize the same underlying `injector` package to perform the work, they cater to different research workflows: a headless, scriptable CLI for automation, and an interactive Web UI for exploratory auditing.

### Interface Selection

The execution mode is determined by the presence of the `-web` flag at the entry point in `main.go`.

| Mode | Trigger | Primary Use Case |
| :--- | :--- | :--- |
| **CLI** | Default (no `-web` flag) | Scripted audits, CI/CD pipelines, and one-off command execution. |
| **Web UI** | `-web` flag | Interactive exploration, visual target selection, and payload management. |

Sources: [README.md:58-74](), [main.go:48-55]()

---

### CLI Mode

The Command Line Interface (CLI) is the primary mode for researchers who already have specific RPC contracts and commands identified. It handles the full lifecycle of the attack: starting the payload server, discovering a suitable Lenovo process (if a PID is not provided), and injecting the shellcode stub.

A critical aspect of CLI usage is the handling of the `-payload` flag. Because Lenovo RPC commands often require nested JSON objects, users must be careful with shell-specific escaping characters [README.md:76-82]().

For detailed usage instructions, flag definitions, and escaping examples, see [CLI Mode](#3.1).

**CLI Interaction Flow**

The following diagram illustrates how the CLI flags map to the internal `injector.RpcPayload` structure and the discovery logic in the `process` package.

**Diagram: CLI Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "User Input (CLI)"
        A["-contract"]
        B["-command"]
        C["-payload"]
        D["-pid"]
    end

    subgraph "advantage.exe (Controller)"
        E["main.go: main()"]
        F["injector.RpcPayload struct"]
        G["process.FindFirstTarget()"]
        H["injector.Injector.Inject(pid)"]
    end

    A & B & C --> F
    D --> G
    F --> H
    G --> H
```
Sources: [main.go:17-31](), [main.go:62-95](), [injector/injector.go:21-25]()

---

### Web UI Mode

The Web UI mode transforms `advantage` into a local web server, accessible at `http://localhost:31338` [web/server.go:94-106](). This mode is implemented in the `web` package and features a single-page application (SPA) embedded directly into the binary using Go's `//go:embed` directive [web/server.go:18-20]().

The interface provides a dashboard to:
1.  **Scan for Targets**: Dynamically list running Lenovo processes via the `/targets` endpoint [web/server.go:45-58]().
2.  **Compose Payloads**: An interactive editor for JSON payloads.
3.  **Execute & Monitor**: Trigger the injection via the `/inject` endpoint and view the RPC response in real-time [web/server.go:60-91]().

For details on the server implementation and the API endpoints, see [Web UI Mode](#3.2).

**Web UI Architecture**

The Web UI acts as a wrapper around the `injector` and `process` packages, exposing their functionality over HTTP.

**Diagram: Web UI Endpoint to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Browser (index.html)"
        UI["SPA Interface"]
    end

    subgraph "web/server.go (Server Struct)"
        T["GET /targets"]
        I["POST /inject"]
    end

    subgraph "Core Logic"
        P["process.FindTargets()"]
        INJ["injector.New()"]
        EXEC["injector.Injector.Inject()"]
    end

    UI -- "Fetch Processes" --> T
    UI -- "Send Payload" --> I
    T -- "Calls" --> P
    I -- "Initializes" --> INJ
    I -- "Triggers" --> EXEC
```
Sources: [web/server.go:31-91](), [web/index.html:1-100]()

---

# Page: CLI Mode

# CLI Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



The Command Line Interface (CLI) mode of `advantage` allows security researchers to perform one-off RPC audits against Lenovo Vantage components directly from the terminal. This mode automates the entire lifecycle: process discovery, payload server initialization, shellcode injection, and result retrieval in a single execution flow.

## Command Line Arguments

The CLI behavior is governed by flags defined in `main.go` using the standard `flag` package [main.go:27-33]().

| Flag | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `-contract` | `string` | Yes | The name of the target Lenovo Add-in contract (e.g., "GenericSettings"). |
| `-command` | `string` | Yes | The specific command within the contract to execute. |
| `-payload` | `string` | No | A JSON-formatted string containing the arguments for the command. |
| `-pid` | `int` | No | Explicit PID of a Lenovo-signed process to inject into. Defaults to auto-discovery. |
| `-targets` | `bool` | No | Diagnostic flag to list all valid, signed Lenovo processes available for injection. |

### Data Flow: CLI Execution
The following diagram illustrates how the CLI flags are processed and handed off to the injection and server subsystems.

**CLI to Internal Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language / User Input"
        USER_CMD["advantage.exe -contract X -command Y"]
        PL_JSON["-payload '{...}'"]
    end

    subgraph "Code Entity Space (main.go)"
        FLAGS["flag.Parse()"]
        MAIN_LOGIC["main() func"]
        RPC_STRUCT["injector.RpcPayload struct"]
    end

    subgraph "Subsystems"
        INJECTOR["injector.New()"]
        PROC_FINDER["process.FindFirstTarget()"]
    end

    USER_CMD --> FLAGS
    PL_JSON --> FLAGS
    FLAGS --> MAIN_LOGIC
    MAIN_LOGIC -- "if pid == 0" --> PROC_FINDER
    MAIN_LOGIC -- "Initialize" --> RPC_STRUCT
    RPC_STRUCT --> INJECTOR
```
Sources: [main.go:26-85](), [injector/injector.go:24-28]()

---

## Process Discovery & Target Listing

Before executing an injection, `advantage` must identify a suitable host process. This is because the Lenovo RPC server validates that the calling process is signed by Lenovo [README.md:7-9]().

### The `-targets` Flag
When the `-targets` flag is provided, the tool calls `process.FindTargets()` [main.go:42](). This function enumerates running processes and filters them based on their Authenticode signature. The CLI then prints the PID and binary path for each valid target [main.go:48-50]().

### Auto-Discovery Logic
If `-pid` is omitted during a standard CLI run, the tool invokes `process.FindFirstTarget()` [main.go:65](). It automatically selects the first available signed Lenovo process owned by the current user to serve as the injection host [main.go:71]().

---

## Execution Workflow

When running in CLI mode (without `-web` or `-targets`), the program follows a strict linear execution path:

1.  **Validation**: Ensures `-contract` and `-command` are present [main.go:35-38]().
2.  **Targeting**: Resolves the PID via auto-discovery or the `-pid` flag [main.go:64-72]().
3.  **Initialization**: Creates a new `injector` instance, encapsulating the `RpcPayload` (Contract, Command, and Payload) [main.go:74-78]().
4.  **Injection & Execution**: Calls `in.Inject(pid)` [main.go:80](). This method:
    *   Starts the ephemeral payload server on `localhost:31337`.
    *   Injects the `loader.bin` (Stage 1 shellcode) into the target PID.
    *   Waits for the injected stub to call back, execute the RPC, and return the result.

**CLI Component Interaction**
```mermaid
sequenceDiagram
    participant User
    participant M as main.go
    participant P as process package
    participant I as injector package
    participant T as Target Process (Lenovo)

    User->>M: advantage.exe -contract "..." -command "..."
    M->>P: FindFirstTarget()
    P-->>M: PID 1234
    M->>I: New(RpcPayload)
    M->>I: Inject(1234)
    Note over I: Starts Payload Server (31337)
    I->>T: VirtualAllocEx / WriteProcessMemory / CreateRemoteThread
    Note over T: Stage 1 Stub Runs
    T->>I: GET /payload
    I-->>T: Stage 2 (RPC JSON)
    T->>T: Call VantageRpcClient.dll
    T->>I: POST /result
    I-->>M: RPC Response Data
    M->>User: Print Pretty-JSON Result
```
Sources: [main.go:63-84](), [README.md:13-19]()

---

## Usage Examples & Caveats

### Basic Command
```ps1
.\advantage.exe -contract "SystemInformation" -command "GetMachineType"
```

### With JSON Payload
When passing payloads, ensure the JSON is valid.
```ps1
.\advantage.exe -contract "MyContract" -command "MyCommand" -payload '{"key":"value"}'
```

### JSON Escaping Caveats
As noted in the documentation [README.md:78-82](), shell-specific escaping is the most common cause of failure in CLI mode. 
*   **PowerShell**: Requires single quotes around the entire payload and potentially escaping internal double quotes if the JSON itself contains nested strings.
*   **CMD**: May require different escaping rules for double quotes.

If the payload is improperly escaped, the `RpcPayload` struct in the injector will receive malformed JSON, causing the Stage 2 execution inside the Lenovo process to fail when calling the RPC client [README.md:78-82]().

Sources: [README.md:60-82](), [main.go:26-33]()

---

# Page: Web UI Mode

# Web UI Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/index.html](web/index.html)
- [web/server.go](web/server.go)

</details>



The Web UI Mode provides a graphical, browser-based interface for interacting with the `advantage` framework. It serves as a wrapper around the `injector` and `process` packages, allowing researchers to discover Lenovo-signed processes and trigger RPC injections through a single-page application (SPA). The server listens exclusively on `127.0.0.1:31338` [web/server.go:94-94]().

## Server Implementation

The web server is implemented in the `web` package and utilizes a standard `http.ServeMux` to route requests [web/server.go:36-36](). It leverages Go's `//go:embed` directive to bundle the frontend assets directly into the binary [web/server.go:18-19]().

### Key Components

| Component | Type | Description |
| :--- | :--- | :--- |
| `Server` | `struct` | Manages the lifecycle of the `http.Server` instance [web/server.go:22-24](). |
| `injectRequest` | `struct` | Defines the JSON schema for incoming injection requests, containing a PID and an `injector.RpcPayload` [web/server.go:26-29](). |
| `pageBytes` | `[]byte` | Embedded content of `index.html` [web/server.go:19-19](). |

### API Endpoints

The server exposes three primary routes:

1.  **`/` (GET)**: Serves the embedded `index.html` file with `text/html` content type [web/server.go:39-43]().
2.  **`/targets` (GET)**: Invokes `process.FindTargets()` to enumerate running processes signed by Lenovo and returns them as a JSON array [web/server.go:45-58]().
3.  **`/inject` (POST)**: Accepts a JSON body containing a `pid` and RPC details. It initializes a new `injector.New()` instance and calls `in.Inject(req.Pid)` to perform the cross-process RPC call [web/server.go:60-91]().

**Sources:**
- [web/server.go:18-107]()

## Data Flow: Web UI to Injector

The following diagram illustrates the transition from a browser-initiated request to the core injection logic.

### Web Request Execution Flow
```mermaid
sequenceDiagram
    participant B as Browser (index.html)
    participant S as web.Server
    participant P as process.FindTargets
    participant I as injector.Injector

    B->>S: GET /targets
    S->>P: Call FindTargets()
    P-->>S: []process.Target
    S-->>B: JSON Target List

    Note over B: User selects PID and enters Contract/Command

    B->>S: POST /inject {pid, rpcpayload}
    S->>S: Unmarshal to injectRequest
    S->>I: New(&req.RpcPayload)
    S->>I: Inject(req.Pid)
    I-->>S: Result String (JSON)
    S-->>B: HTTP 200 (Raw Result)
```
**Sources:**
- [web/server.go:45-58]()
- [web/server.go:60-91]()
- [web/index.html:1-311]()

## Frontend Interface

The frontend is a self-contained SPA within `web/index.html`. It uses monospace styling to maintain a "terminal-like" aesthetic [web/index.html:15-17]().

### Interface Features
*   **Target Selection**: Automatically populates a list of valid injection targets by polling the `/targets` endpoint.
*   **RPC Editor**: Provides fields for `Contract`, `Command`, and a `Payload` textarea for JSON data [web/index.html:163-180]().
*   **Response Viewer**: Displays the raw JSON response from the injected process, often color-coded or formatted for readability [web/index.html:231-248]().

**Sources:**
- [web/index.html:7-280]()

## Code Entity Mapping

This diagram bridges the Natural Language concepts of the Web UI to the specific Go types and functions used in the implementation.

### Web UI Entity Map
```mermaid
graph TD
    subgraph "Web Package (web/server.go)"
        "NewServer()" --> S["type Server struct"]
        S --> "Start()"
        S --> "Stop()"
        "Start()" --> MUX["http.NewServeMux"]
    end

    subgraph "Endpoint Handlers"
        MUX -- "/" --> INDEX["index.html Handler"]
        MUX -- "/targets" --> T_HAND["Targets Handler"]
        MUX -- "/inject" --> I_HAND["Inject Handler"]
    end

    subgraph "External Integration"
        T_HAND --> FIND["process.FindTargets()"]
        I_HAND --> INJ_NEW["injector.New()"]
        I_HAND --> INJ_RUN["injector.Inject(pid)"]
    end

    subgraph "Data Models"
        I_HAND -.-> REQ["type injectRequest struct"]
        REQ -.-> PAYLOAD["injector.RpcPayload"]
    end
```
**Sources:**
- [web/server.go:22-33]()
- [web/server.go:35-107]()
- [web/server.go:26-29]()

## Operational Lifecycle

1.  **Initialization**: The `Start()` method initializes the `http.Server` on the loopback interface and runs it in a background goroutine [web/server.go:93-103]().
2.  **Concurrency**: Each request to `/inject` creates a unique `injector` instance [web/server.go:80-81](). This allows the server to handle multiple sequential or concurrent auditing tasks, though the underlying `injector` package manages its own synchronization for the ephemeral payload server.
3.  **Shutdown**: The `Stop()` method performs a graceful shutdown using `context.Background()` to ensure active connections are closed properly [web/server.go:109-112]().

**Sources:**
- [web/server.go:98-112]()

---

# Page: Frida Instrumentation Scripts

# Frida Instrumentation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida/rpc_dump_contracts.js](frida/rpc_dump_contracts.js)
- [frida/rpc_dump_requests.js](frida/rpc_dump_requests.js)

</details>



The `frida/` directory contains JavaScript instrumentation scripts designed for reconnaissance and reverse engineering of the Lenovo Vantage RPC mechanism. These scripts leverage the Frida dynamic instrumentation toolkit to intercept calls within the `VantageRpcClient.dll` module. 

By monitoring the communication between legitimate Lenovo components, researchers can discover the available RPC surface area—specifically "Contracts" and "Commands"—which are required parameters for the `advantage` tool.

### Reconnaissance Workflow

Before using `advantage` to trigger an RPC call, a researcher must identify a valid target. The Frida scripts facilitate this by hooking the primary export used for RPC communication.

**System to Code Mapping: RPC Interception**

The following diagram illustrates how the Frida scripts bridge the gap between a running process and the underlying code entities in `VantageRpcClient.dll`.

| System Concept | Code Entity |
| :--- | :--- |
| **RPC Entry Point** | `MakeRpcRequest` (Exported Function) |
| **Module Target** | `VantageRpcClient.dll` |
| **Data Format** | UTF-8 Encoded JSON Strings |
| **Hooking Engine** | `Interceptor.attach` |

**RPC Hooking Architecture**
```mermaid
graph TD
    subgraph "Target Process (e.g., LenovoVantage.exe)"
        A["VantageRpcClient.dll"] -- "Exports" --> B["MakeRpcRequest"]
    end

    subgraph "Frida Script Context"
        C["Process.enumerateModules()"] -- "Locates" --> A
        D["mod.getExportByName('MakeRpcRequest')"] -- "Resolves" --> B
        E["Interceptor.attach(exp, ...)"] -- "Hooks" --> B
    end

    B -- "Intercepts args[0] (Pointer)" --> F["requestPtr.readUtf8String(length)"]
    F --> G["JSON.parse(strData)"]
    G --> H["Data Processing (Deduplication or Unwrapping)"]
```
Sources: [frida/rpc_dump_contracts.js:4-18](), [frida/rpc_dump_requests.js:31-45]()

---

### Contract and Command Discovery

The `rpc_dump_contracts.js` script is used to map the available API surface. It specifically targets the `contract` and `command` fields within the JSON request objects passed to `MakeRpcRequest`. To prevent log spam, it maintains an internal state to ensure each unique pair is only logged once.

For details, see [rpc_dump_contracts.js — Contract Discovery](#4.1).

**Discovery Logic Flow**
```mermaid
graph LR
    subgraph "JSON Request Structure"
        JSON["{ 'contract': '...', 'command': '...', 'payload': '...' }"]
    end

    subgraph "rpc_dump_contracts.js"
        P["JSON.parse(strData)"]
        S["knownCC (Set)"]
        L["console.log(cc)"]
    end

    JSON --> P
    P -- "Extract" --> CC["contract:command"]
    CC --> S
    S -- "New Unique Pair?" --> L
```
Sources: [frida/rpc_dump_contracts.js:1-1, 28-35]()

---

### Full Request Analysis

While discovering contracts is useful for mapping, understanding the structure of the `payload` requires deeper inspection. `rpc_dump_requests.js` provides a more verbose output by recursively unwrapping the JSON data. This is necessary because the Lenovo RPC protocol often embeds JSON strings within other JSON strings (nested serialization).

The script utilizes a normalization pipeline consisting of `tryParseJSON` and `unwrapJSON` to produce a human-readable, pretty-printed representation of the entire request.

For details, see [rpc_dump_requests.js — Full Request Logging](#4.2).

**Data Normalization Pipeline**
| Function | Responsibility |
| :--- | :--- |
| `tryParseJSON` | Attempts to parse a string as JSON; returns the original value if parsing fails. |
| `unwrapJSON` | Recursively traverses objects and arrays, applying `tryParseJSON` to every string field. |
| `JSON.stringify` | Outputs the fully expanded object with indentation for analysis. |

Sources: [frida/rpc_dump_requests.js:1-28, 55-57]()

---

# Page: rpc_dump_contracts.js — Contract Discovery

# rpc_dump_contracts.js — Contract Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida/rpc_dump_contracts.js](frida/rpc_dump_contracts.js)

</details>



The `rpc_dump_contracts.js` script is a Frida-based instrumentation tool designed for reconnaissance within the Lenovo Vantage ecosystem. Its primary purpose is to observe and enumerate the available RPC (Remote Procedure Call) API surface by intercepting calls made through the standard client library. By monitoring the communication between Lenovo components, it builds a unique list of "Contract" and "Command" pairs, which are essential parameters for utilizing the `advantage` tool in CLI or Web modes.

## Implementation Overview

The script operates by dynamically injecting into a process that loads `VantageRpcClient.dll` and hooking the exported function responsible for dispatching RPC requests. It focuses on deduplicating the observed calls to provide a clean list of available API endpoints.

### Module and Export Resolution
The script begins by enumerating all modules loaded in the target process to locate `VantageRpcClient.dll` [frida/rpc_dump_contracts.js:4-9](). Once the module is identified, it resolves the memory address of the `MakeRpcRequest` export [frida/rpc_dump_contracts.js:11-14]().

### Interception Logic
Using the Frida `Interceptor` API, the script attaches to `MakeRpcRequest`. This function is the primary gateway for RPC communication in Lenovo Vantage applications.

1.  **Argument Extraction**: The script captures the first argument (`args[0]`), which is a pointer to the request buffer, and the second argument (`args[1]`), which specifies the length of that buffer [frida/rpc_dump_contracts.js:20-21]().
2.  **Data Retrieval**: It reads the UTF-8 string from the memory location pointed to by the request pointer [frida/rpc_dump_contracts.js:25]().
3.  **JSON Parsing**: The retrieved string is parsed as JSON. The script specifically extracts the `contract` and `command` fields from the root of the JSON object [frida/rpc_dump_contracts.js:28-30]().

### Deduplication Mechanism
To prevent log spam and provide a concise list of the API surface, the script maintains a `knownCC` (Known Contract-Command) `Set` [frida/rpc_dump_contracts.js:1]().
*   It constructs a unique identifier string in the format `contract:command` [frida/rpc_dump_contracts.js:31]().
*   It checks if this identifier exists in the `knownCC` set. If not, it adds the identifier to the set and logs the discovery to the console [frida/rpc_dump_contracts.js:32-35]().

**Sources:**
* [frida/rpc_dump_contracts.js:1-50]()

## Data Flow and Logic

The following diagram illustrates how the script moves from a raw memory address in `VantageRpcClient.dll` to a human-readable list of RPC contracts.

### RPC Discovery Flow
| Step | Code Entity | Action |
| :--- | :--- | :--- |
| 1 | `Process.enumerateModules()` | Scans the process for `VantageRpcClient.dll` [frida/rpc_dump_contracts.js:4-7](). |
| 2 | `mod.getExportByName("MakeRpcRequest")` | Locates the function entry point for hooking [frida/rpc_dump_contracts.js:11](). |
| 3 | `Interceptor.attach` | Hooks the function to intercept the `onEnter` event [frida/rpc_dump_contracts.js:18-19](). |
| 4 | `requestPtr.readUtf8String(length)` | Reads the raw RPC payload from process memory [frida/rpc_dump_contracts.js:25](). |
| 5 | `JSON.parse(strData)` | Converts the raw string into a structured object to extract keys [frida/rpc_dump_contracts.js:28](). |
| 6 | `knownCC.has(cc)` | Filters out previously seen `contract:command` pairs [frida/rpc_dump_contracts.js:32](). |

### Logical Component Mapping
This diagram bridges the Frida instrumentation logic to the data structures found within the Lenovo RPC protocol.

```mermaid
graph TD
    subgraph "Frida Instrumentation Space"
        [Interceptor] -- "hooks" --> [MakeRpcRequest_Export]
        [MakeRpcRequest_Export] -- "provides" --> [args_0_Pointer]
        [args_0_Pointer] -- "readUtf8String" --> [Raw_JSON_String]
    end

    subgraph "Data Entity Space"
        [Raw_JSON_String] -- "JSON.parse" --> [Parsed_Object]
        [Parsed_Object] --> [contract_Field]
        [Parsed_Object] --> [command_Field]
    end

    subgraph "Deduplication & Output"
        [contract_Field] & [command_Field] --> [CC_String_Combination]
        [CC_String_Combination] -- "Check" --> [knownCC_Set]
        [knownCC_Set] -- "New Pair" --> [Console_Log]
    end
```
**Sources:**
* [frida/rpc_dump_contracts.js:1-47]()

## Hooking Details

The script targets the `MakeRpcRequest` function, which is the standard export used by Lenovo processes to send data to the `VantageService`.

### Function Signature Mapping
While the script interacts with the function at a low level via `args`, the conceptual mapping to the underlying C++ export in `VantageRpcClient.dll` is as follows:

| Frida Argument | Code Entity | Description |
| :--- | :--- | :--- |
| `args[0]` | `requestPtr` | Pointer to the JSON-formatted request string [frida/rpc_dump_contracts.js:20](). |
| `args[1]` | `length` | Integer representing the size of the buffer in bytes [frida/rpc_dump_contracts.js:21](). |

### Error Handling
The script implements multiple `try-catch` blocks to ensure stability during the instrumentation process:
*   **Module Level**: Catches failures in module enumeration or export resolution [frida/rpc_dump_contracts.js:3-48]().
*   **Data Level**: Catches errors during memory reads (e.g., if a pointer becomes invalid) [frida/rpc_dump_contracts.js:39-41]().
*   **Parsing Level**: Catches errors if the intercepted data is not valid JSON or lacks the expected fields [frida/rpc_dump_contracts.js:36-38]().

```mermaid
graph LR
    subgraph "VantageRpcClient.dll"
        [MakeRpcRequest]
    end

    subgraph "rpc_dump_contracts.js Logic"
        [onEnter] --> [Read_Memory]
        [Read_Memory] --> [Parse_JSON]
        [Parse_JSON] --> [Update_Set]
        [Update_Set] --> [Log_to_Stdout]
    end

    [MakeRpcRequest] -- "Intercepted by Frida" --> [onEnter]
```

**Sources:**
* [frida/rpc_dump_contracts.js:18-46]()

---

# Page: rpc_dump_requests.js — Full Request Logging

# rpc_dump_requests.js — Full Request Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida/rpc_dump_requests.js](frida/rpc_dump_requests.js)

</details>



The `rpc_dump_requests.js` script is a Frida instrumentation tool designed to intercept, normalize, and log the complete content of RPC requests made via `VantageRpcClient.dll`. Unlike simple contract discovery, this script focuses on the data payloads, specifically handling the deeply nested and string-escaped JSON structures common in Lenovo Vantage communication.

## Purpose and Scope

In the Lenovo Vantage architecture, RPC requests are often passed as JSON strings where specific fields (like `payload`) contain further JSON-encoded strings rather than native JSON objects. This "double-encoding" makes manual analysis difficult. `rpc_dump_requests.js` addresses this by:
1.  Hooking the primary RPC entry point in `VantageRpcClient.dll`.
2.  Extracting the raw memory buffer containing the request.
3.  Recursively unwrapping any nested JSON strings into a single, clean object.
4.  Pretty-printing the result for researcher review.

## Implementation Details

### Module and Export Discovery
The script begins by enumerating loaded modules to locate `VantageRpcClient.dll` [frida/rpc_dump_requests.js:31-36](). Once found, it resolves the memory address of the `MakeRpcRequest` export [frida/rpc_dump_requests.js:38-41]().

### Interception Logic
The script uses the Frida `Interceptor.attach` API to hook `MakeRpcRequest`.

| Parameter Index | Description | Usage in Script |
| :--- | :--- | :--- |
| `args[0]` | `requestPtr` (Pointer) | Points to the UTF-8 string buffer containing the JSON request [frida/rpc_dump_requests.js:47](). |
| `args[1]` | `length` (Int32) | Specifies the size of the request buffer [frida/rpc_dump_requests.js:48](). |

On invocation (`onEnter`), the script reads the memory at `args[0]` as a UTF-8 string [frida/rpc_dump_requests.js:52]().

### Data Flow: Normalization Pipeline
The core value of this script lies in its recursive normalization pipeline, which transforms raw, escaped strings into readable objects.

#### The `unwrapJSON` Pipeline
1.  **`tryParseJSON(value)`**: Attempts to parse a string as JSON. If it fails (not a string or invalid JSON), it returns the original value [frida/rpc_dump_requests.js:1-10]().
2.  **`unwrapJSON(value)`**: 
    *   Calls `tryParseJSON` on the input [frida/rpc_dump_requests.js:13]().
    *   If the result is an Array, it maps `unwrapJSON` over every element [frida/rpc_dump_requests.js:15-17]().
    *   If the result is an Object, it iterates through all keys and recursively calls `unwrapJSON` on the values [frida/rpc_dump_requests.js:19-25]().
    *   This continues until no more stringified JSON remains in the structure.

**Sources:**
*   [frida/rpc_dump_requests.js:1-28]() (Normalization functions)
*   [frida/rpc_dump_requests.js:45-68]() (Interceptor logic)

## Logical Flow Diagram

The following diagram illustrates how the script bridges the gap between raw memory in `VantageRpcClient.dll` and the formatted output.

**RPC Request Extraction and Normalization**
```mermaid
graph TD
    subgraph "Code Entity Space: VantageRpcClient.dll"
        A["MakeRpcRequest(args[0], args[1])"] --> B["Interceptor.attach.onEnter"]
    end

    subgraph "Code Entity Space: rpc_dump_requests.js"
        B --> C["requestPtr.readUtf8String(length)"]
        C --> D["JSON.parse(strData)"]
        D --> E["unwrapJSON(parsed)"]
        
        subgraph "Recursive Pipeline"
            E --> F["tryParseJSON"]
            F -- "isObject?" --> G["Iterate Keys"]
            G --> E
            F -- "isArray?" --> H["Map Elements"]
            H --> E
        end
        
        E --> I["JSON.stringify(..., null, 2)"]
    end

    subgraph "Natural Language Space"
        I --> J["Pretty-printed Console Log"]
    end
```
**Sources:**
*   [frida/rpc_dump_requests.js:1-28]()
*   [frida/rpc_dump_requests.js:45-65]()

## Component Mapping

This table maps the conceptual steps of request logging to the specific code entities in the script.

| Conceptual Step | Code Entity | File Reference |
| :--- | :--- | :--- |
| Locate RPC Target | `mod.getExportByName("MakeRpcRequest")` | [frida/rpc_dump_requests.js:38]() |
| Capture Buffer | `requestPtr.readUtf8String(length)` | [frida/rpc_dump_requests.js:52]() |
| Entry Point for Normalization | `unwrapJSON(parsed)` | [frida/rpc_dump_requests.js:56]() |
| Recursive JSON Parsing | `tryParseJSON(value)` | [frida/rpc_dump_requests.js:1]() |
| Final Output | `console.log(JSON.stringify(fullyUnwrapped, null, 2))` | [frida/rpc_dump_requests.js:57]() |

**Sources:**
*   [frida/rpc_dump_requests.js:1-60]()

## Usage and Error Handling

The script includes basic error handling to prevent the instrumentation from crashing the target process:
*   **Null Checks**: It verifies `requestPtr` is not null and `length` is greater than zero before attempting to read memory [frida/rpc_dump_requests.js:50]().
*   **Parsing Fallback**: If `JSON.parse` fails on the initial string, the script logs the raw string data instead of throwing an error [frida/rpc_dump_requests.js:58-60]().
*   **Global Try-Catch**: The entire module enumeration and attachment logic is wrapped in a try-catch block to handle unexpected environment issues [frida/rpc_dump_requests.js:30-72]().

**Sources:**
*   [frida/rpc_dump_requests.js:30-72]()

---

# Page: Registry & Diagnostic Helpers

# Registry & Diagnostic Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [registry/enable_vantage_cdp.reg](registry/enable_vantage_cdp.reg)
- [registry/enable_vantage_logs.reg](registry/enable_vantage_logs.reg)

</details>



The `registry/` directory contains supplementary configuration files used to augment the visibility of Lenovo Vantage internal operations during security research. These helpers facilitate debugging by exposing internal communication ports and increasing the verbosity of the service's telemetry.

### Overview of Diagnostic Capabilities

When auditing the Lenovo Vantage RPC surface, the default service configuration often suppresses detailed error messages and internal state transitions. The provided `.reg` files modify the behavior of the `VantageService` to assist in:
*   **Dynamic Analysis**: Enabling remote debugging interfaces for the core service.
*   **Forensics & Correlation**: Generating high-resolution trace logs to verify if an RPC command triggered the expected internal logic.

### Diagnostic Architecture

The following diagram illustrates how these registry modifications affect the `VantageService` environment and interact with the research workflow.

**Vantage Diagnostic Flow**
```mermaid
graph TD
    subgraph "Windows Registry (HKLM)"
        REG_CDP["WOW6432Node\Lenovo\VantageService"]
        REG_LOG["VantageService\FileLogger"]
    end

    subgraph "Lenovo Vantage Service"
        SVC_CORE["VantageService.exe"]
        CDP_SERVER["Chrome DevTools / Debug Port"]
        TRACE_ENG["Trace Logging Engine"]
    end

    REG_CDP -- "DebuggingPortEnabled='true'" --> CDP_SERVER
    REG_LOG -- "AllLogs='Trace'" --> TRACE_ENG
    
    RESEARCHER((Researcher)) -- "Inspect State" --> CDP_SERVER
    TRACE_ENG -- "Write to Disk" --> LOG_FILES[".log Files"]
    RESEARCHER -- "Analyze Logs" --> LOG_FILES
```
Sources: [registry/enable_vantage_cdp.reg:3-4](), [registry/enable_vantage_logs.reg:3-4]()

---

### Registry Components

| File | Registry Key | Value | Purpose |
| :--- | :--- | :--- | :--- |
| `enable_vantage_cdp.reg` | `...\Lenovo\VantageService` | `DebuggingPortEnabled="true"` | Enables the Chrome DevTools Protocol (CDP) port for the service. |
| `enable_vantage_logs.reg` | `...\VantageService\FileLogger` | `AllLogs="Trace"` | Sets the global logging level to the most verbose ("Trace") level. |

#### enable_vantage_cdp.reg — Debug Port {#5.1}

This helper targets the `HKLM\SOFTWARE\WOW6432Node\Lenovo\VantageService` key. By setting `DebuggingPortEnabled` to `"true"`, the Vantage service is instructed to open a debugging port. This is particularly useful for researchers who need to attach debuggers or inspect the internal state of the service's web-based components or orchestration logic.

For details on implementation and usage, see [enable_vantage_cdp.reg — Debug Port](#5.1).

**Sources:**
*   [registry/enable_vantage_cdp.reg:3-4]()

#### enable_vantage_logs.reg — Verbose Logging {#5.2}

This helper modifies the `FileLogger` subkey. Setting `AllLogs` to `"Trace"` overrides the default logging filters. In a research context, this is applied before executing commands via `advantage.exe` to capture the service's reaction to specific RPC payloads. It allows for the correlation of `MakeRpcRequest` calls with backend service errors or file system activities.

For details on log locations and correlation techniques, see [enable_vantage_logs.reg — Verbose Logging](#5.2).

**Sources:**
*   [registry/enable_vantage_logs.reg:3-4]()

### Research Session Integration

These helpers are typically applied at the start of a research session. Because they modify `HKEY_LOCAL_MACHINE`, administrative privileges are required to merge them. After merging, the `VantageService` usually requires a restart to pick up the new configuration.

**Typical Workflow:**
1.  Apply `enable_vantage_logs.reg`.
2.  Restart `VantageService`.
3.  Execute `advantage.exe -contract <C> -command <M>`.
4.  Examine logs for `Trace` level entries corresponding to the command execution.

**Sources:**
*   [registry/enable_vantage_cdp.reg:1-4]()
*   [registry/enable_vantage_logs.reg:1-4]()

---

# Page: enable_vantage_cdp.reg — Debug Port

# enable_vantage_cdp.reg — Debug Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [registry/enable_vantage_cdp.reg](registry/enable_vantage_cdp.reg)

</details>



The `enable_vantage_cdp.reg` file is a diagnostic helper used to modify the configuration of the Lenovo Vantage service. Its primary purpose is to enable the **Chrome DevTools Protocol (CDP)** debugging port within the Vantage environment. This is a critical step for security researchers who need to inspect the state of the Vantage service or its underlying web-based components during an audit.

### Purpose and Scope

In its default configuration, the Lenovo Vantage service operates in a hardened state where internal debugging interfaces are disabled. To facilitate deeper analysis—specifically for observing how the service handles web-based requests or internal state transitions—the `DebuggingPortEnabled` flag must be set in the Windows Registry.

This registry modification targets the `Lenovo.Vantage.Service.exe` (or associated processes) which host the core logic and RPC interfaces interacted with by the `advantage` toolset.

### Registry Implementation

The configuration is applied to the 32-bit registry hive (WOW6432Node) on 64-bit Windows systems, as the Vantage service components typically run as 32-bit processes.

| Registry Path | `HKLM\SOFTWARE\WOW6432Node\Lenovo\VantageService` |
| :--- | :--- |
| **Value Name** | `DebuggingPortEnabled` |
| **Value Type** | `REG_SZ` (String) |
| **Value Data** | `"true"` |

**Source:** [registry/enable_vantage_cdp.reg:1-4]()

### Data Flow: Enabling the Debug Port

When the Vantage service initializes, it checks specific registry keys to determine its operational mode. Setting this value triggers the service to open a listening port (typically on the localhost interface) that speaks the Chrome DevTools Protocol.

#### Logic Flow Diagram: Registry Effect on Vantage Service

```mermaid
graph TD
    subgraph "Windows Registry"
        REG["HKLM\...\VantageService"] -- "DebuggingPortEnabled = true" --> SVC
    end

    subgraph "Lenovo Vantage Service"
        SVC["Service Initialization"] --> CHECK{"Check Registry Key"}
        CHECK -- "true" --> OPEN["Open CDP Port (Localhost)"]
        CHECK -- "false/missing" --> NORMAL["Normal Execution (No Debug Port)"]
    end

    subgraph "Researcher Tools"
        OPEN -. "Connect" .-> BROWSER["Chrome/Edge DevTools"]
        OPEN -. "Inspect" .-> FRIDA["Frida Scripts"]
    end

    style REG stroke-dasharray: 5 5
```

**Sources:** [registry/enable_vantage_cdp.reg:3-4]()

### Interaction with `advantage`

While the `advantage` tool focuses on injecting shellcode into Lenovo-signed processes to invoke RPC methods via `VantageRpcClient.dll`, enabling the debug port provides a parallel channel for reconnaissance.

1.  **Reconnaissance**: By enabling the CDP port, researchers can use a browser (via `chrome://inspect`) to view the JavaScript environment of Vantage components. This helps identify the JSON structures used in RPC calls before attempting to replicate them using the `advantage` CLI or Web UI.
2.  **State Monitoring**: While `advantage` executes commands like `GetSystemInformation` or `SetCoolingMode`, the debug port allows for real-time observation of how the service's internal state changes.
3.  **Synchronization**: This registry key is often used in conjunction with `enable_vantage_logs.reg` to provide a complete view of the service's behavior (Internal State + RPC Traffic + Log Output).

### Technical Context: Registry to Code Mapping

The following diagram maps the registry configuration to the logical entities involved in the Vantage service's debugging architecture.

#### Entity Mapping: Debug Configuration

```mermaid
classDiagram
    class RegistryKey {
        <<Registry>>
        HKLM\SOFTWARE\WOW6432Node\Lenovo\VantageService
        DebuggingPortEnabled: "true"
    }

    class VantageService {
        <<Process>>
        Lenovo.Vantage.Service.exe
        InitializeComponent()
    }

    class DebuggingInterface {
        <<Interface>>
        Chrome DevTools Protocol (CDP)
        Port: Dynamic/Standard
    }

    RegistryKey --> VantageService : "Read on Startup"
    VantageService --> DebuggingInterface : "Spawns Listener"
```

**Sources:** [registry/enable_vantage_cdp.reg:3-4]()

### Usage Instructions

To apply this configuration:
1.  Navigate to the `registry/` directory.
2.  Right-click `enable_vantage_cdp.reg` and select **Merge**, or execute `reg import enable_vantage_cdp.reg` from an administrative command prompt.
3.  **Restart the Lenovo Vantage Service**: The registry check typically occurs only during service initialization. You can restart it via the Services snap-in (`services.msc`) by locating "Lenovo Vantage Service" and selecting Restart.

**Sources:** [registry/enable_vantage_cdp.reg:1-4]()

---

# Page: enable_vantage_logs.reg — Verbose Logging

# enable_vantage_logs.reg — Verbose Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [registry/enable_vantage_logs.reg](registry/enable_vantage_logs.reg)

</details>



This page details the configuration and impact of the `enable_vantage_logs.reg` registry file. This helper utility is used during security research to force the `Lenovo.Vantage.Service.exe` and its associated modules to emit high-granularity trace logs, which are essential for debugging RPC communication and verifying the internal state of the service after an injection via `advantage`.

## Registry Configuration

The configuration targets the `FileLogger` subkey within the Lenovo Vantage Service registry hive. By setting the logging level to `Trace`, the service exposes internal execution details that are otherwise suppressed in production environments.

### Key Details
| Attribute | Value |
| :--- | :--- |
| **Registry Path** | `HKLM\SOFTWARE\WOW6432Node\Lenovo\VantageService\FileLogger` |
| **Value Name** | `AllLogs` |
| **Value Type** | `REG_SZ` (String) |
| **Value Data** | `Trace` |

**Source:** [registry/enable_vantage_logs.reg:3-4]()

## Implementation & Data Flow

When the Lenovo Vantage Service starts, it initializes its logging subsystem by reading the configuration from the registry. Setting `AllLogs` to `Trace` impacts how the service handles events internally. This is particularly useful when using `advantage` because it allows researchers to see how the service processes the `MakeRpcRequest` calls initiated by the injected `stub.exe`.

### Log Correlation Flow
The following diagram illustrates how enabling verbose logs bridges the gap between the `advantage` controller and the internal service state.

**Figure 1: RPC Execution and Log Correlation**
```mermaid
graph TD
    subgraph "Advantage Environment"
        A["main.go (Controller)"] -- "Injects" --> B["stub.exe (Injected)"]
        B -- "MakeRpcRequest()" --> C["VantageRpcClient.dll"]
    end

    subgraph "Lenovo Vantage Service (Target)"
        C -- "ALPC/RPC" --> D["Lenovo.Vantage.Service.exe"]
        D -- "Check Registry" --> E["HKLM\...\FileLogger"]
        E -- "AllLogs=Trace" --> F["Internal Logger"]
        F -- "Write" --> G["Logs: C:\ProgramData\Lenovo\Vantage\Logs"]
    end

    subgraph "Research Analysis"
        G -- "Correlate" --> H["Trace Logs (Contract/Command)"]
        A -- "Compare" --> H
    end
```
**Sources:** [registry/enable_vantage_logs.reg:3-4](), [stub/main.go:1-50]()

## Log Content & RPC Correlation

When `Trace` logging is enabled, the Vantage Service typically records the following information for every incoming RPC request:
1.  **Contract Name:** The identifier for the service module being invoked (e.g., `SystemUpdate`).
2.  **Command Name:** The specific function within that contract.
3.  **Input Parameters:** The JSON-serialized arguments passed to the command.
4.  **Authorization Results:** Whether the service accepted the caller's identity (which, when using `advantage`, should succeed as the caller is a signed Lenovo process).

### Mapping Code Entities to Log Entries

The `advantage` tool interacts with the same symbols that appear in the trace logs.

| Code Entity | Logic in `advantage` | Appearance in Trace Logs |
| :--- | :--- | :--- |
| **Contract** | `-contract` flag in `main.go` | `ContractName` or `Namespace` |
| **Command** | `-command` flag in `main.go` | `MethodName` or `Action` |
| **Request Payload** | `MakeRpcRequest` argument in `stub/main.go` | `RequestJSON` or `Payload` |

**Sources:** [stub/main.go:40-45](), [registry/enable_vantage_logs.reg:4-4]()

## Usage in Research Workflow

1.  **Apply Registry Patch:** Import `enable_vantage_logs.reg` into the Windows Registry.
2.  **Restart Service:** Restart the `Lenovo Vantage Service` (via `services.msc` or `sc stop`/`sc start`) to ensure the new logging level is initialized.
3.  **Execute Injection:** Run `advantage.exe` with the desired `-contract` and `-command`.
4.  **Inspect Logs:** Monitor the files in `%ProgramData%\Lenovo\Vantage\Logs\` (typically `VantageService.log`).

**Figure 2: Diagnostic Data Flow**
```mermaid
graph LR
    subgraph "System Registry"
        REG["FileLogger\AllLogs = Trace"]
    end

    subgraph "Service Execution"
        SVC["Lenovo.Vantage.Service.exe"]
        RPC["RPC Dispatcher"]
    end

    subgraph "Filesystem"
        LOG["VantageService.log"]
    end

    REG -->|Read at Startup| SVC
    SVC --> RPC
    RPC -->|Log Trace Event| LOG
```
**Sources:** [registry/enable_vantage_logs.reg:1-4](), [stub/main.go:42-48]()

---

# Page: Glossary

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