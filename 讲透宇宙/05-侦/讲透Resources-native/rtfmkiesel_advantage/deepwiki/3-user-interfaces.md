<!-- source: DeepWiki mcp.deepwiki.com · repo rtfmkiesel/advantage · page 3 User Interfaces · fetched 2026-11-16 -->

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

