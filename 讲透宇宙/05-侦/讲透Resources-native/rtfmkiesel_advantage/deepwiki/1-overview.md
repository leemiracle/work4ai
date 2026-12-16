<!-- source: DeepWiki mcp.deepwiki.com · repo rtfmkiesel/advantage · page 1 Overview · fetched 2026-11-16 -->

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

