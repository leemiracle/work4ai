<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/jadx-ai-mcp · page 9 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)

</details>



This page provides technical solutions for common issues encountered when deploying and using the JADX-AI-MCP system. It covers diagnostic procedures for the Java plugin, the Python MCP server, and the integration with LLM clients like Claude Desktop.

## 🔍 Diagnostic Checklist

Before performing deep technical debugging, verify the following environmental prerequisites:

1.  **JADX Version**: Must be 1.5.1 or higher. Verify with `jadx --version` [docs/troubleshooting.md:9-9]().
2.  **Plugin Installation**: Ensure `jadx-ai-mcp.jar` exists in the `~/.jadx/plugins/` directory [docs/troubleshooting.md:10-10]().
3.  **Active Context**: The plugin requires an active project. Confirm an APK or DEX file is loaded in JADX-GUI [docs/troubleshooting.md:13-13](), [docs/troubleshooting.md:88-89]().
4.  **Port Alignment**: The `--jadx-port` flag used by the Python server must match the port configured in the JADX Plugin settings (default: 8650) [docs/troubleshooting.md:12-12]().

---

## Connection and Network Errors

Connectivity issues typically arise from port conflicts or incorrect binding addresses between the Python MCP server and the Java HTTP server hosted by the plugin.

### "Connection Refused" (Errno 111)
This occurs when the Python server (the client in this context) attempts to connect to the JADX plugin's HTTP server but finds no listener.

**Data Flow Diagnostic:**
The Python server uses `httpx` to communicate with the plugin's `JadxHttpServer`.

| Component | Status Check | Action |
| :--- | :--- | :--- |
| **JADX Plugin** | Plugins -> JADX-AI-MCP -> Status | Verify it says "Running on port 8650" [docs/troubleshooting.md:27-27](). |
| **Python Server** | CLI Arguments | Use `--jadx-host` if JADX is on a different machine [docs/troubleshooting.md:34-34](). |

### "Port Already in Use" (BindException)
This happens when the `JadxHttpServer` inside the JADX plugin cannot bind to its configured port because another process is using it.

**Resolution Steps:**
1. Identify the conflicting process: `lsof -i :8650` [docs/troubleshooting.md:43-43]().
2. Terminate the process: `kill -9 <PID>` [docs/troubleshooting.md:47-47]().
3. Alternatively, modify the port in the JADX Plugin UI and restart the server [docs/troubleshooting.md:49-49]().

### Connection Lifecycle Diagram
This diagram maps the connection lifecycle to specific code entities and error states.

**Connection Flow and Error Mapping**
```mermaid
sequenceDiagram
    participant LLM as "LLM Client (Claude)"
    participant PyServer as "jadx_mcp_server.py"
    participant Plugin as "JadxHttpServer (Java)"

    Note over PyServer, Plugin: Connection Initialization
    PyServer->>Plugin: HTTP GET /health
    alt Success
        Plugin-->>PyServer: 200 OK (Status: Running)
    else Connection Refused
        Note right of PyServer: httpx.ConnectError [docs/troubleshooting.md:20]
    else Port Conflict
        Note right of Plugin: BindException [docs/troubleshooting.md:38]
    end

    Note over LLM, PyServer: Tool Execution
    LLM->>PyServer: JSON-RPC Call (e.g., list_classes)
    PyServer->>Plugin: HTTP POST /class/list
    alt No APK Loaded
        Plugin-->>PyServer: 400 Bad Request (NO_APK_LOADED)
        PyServer-->>LLM: Error: NO_APK_LOADED [docs/troubleshooting.md:86]
    end
```
**Sources:** [docs/troubleshooting.md:19-50](), [docs/troubleshooting.md:85-90]()

---

## Python Server and Environment Issues

The Python server relies on the `fastmcp` framework and specific environment configurations.

### ModuleNotFound: 'fastmcp'
This indicates the execution environment lacks the required dependencies.
*   **Solution**: Use the `uv` package manager to ensure a consistent virtual environment: `uv pip install -r requirements.txt` [docs/troubleshooting.md:58-62]().

### Python Version Mismatch
The server utilizes modern Python features (type hinting, async/await). Ensure Python 3.10+ is used [docs/troubleshooting.md:68-71]().

### Tool Execution Failures
If a tool fails during execution:
1.  **Check Console Tracebacks**: The Python server logs detailed stack traces for failed requests [docs/troubleshooting.md:109-109]().
2.  **Pagination Limits**: Large APKs may cause timeouts. Reduce the `count` parameter in tool calls to utilize `PaginationUtils` logic effectively [docs/troubleshooting.md:110-110]().

---

## Plugin Integration Issues

### Plugin Not Appearing in JADX Menu
If the "JADX-AI-MCP" entry is missing from the Plugins menu:
*   **Cause**: Incompatible JADX version or a corrupt JAR file [docs/troubleshooting.md:78-78]().
*   **Fix**: Clear the plugin cache by deleting `~/.jadx/plugins/jadx-ai-mcp*` and reinstalling [docs/troubleshooting.md:82-83]().

### Verification Workflow
To verify a healthy installation, follow this sequence:
1.  Load a test APK (e.g., [Damn-Vulnerable-Android-Components](https://github.com/zinja-coder/Damn-Vulnerable-Android-Components/releases)) [TROUBLESHOOTING.md:8-8]().
2.  Check the JADX Log Viewer for exceptions during plugin initialization [TROUBLESHOOTING.md:9-9]().
3.  Manually run the server to check connectivity: `uv run jadx_mcp_server.py --jadx-port 8650` [TROUBLESHOOTING.md:18-18]().

---

## LLM Client Configuration (Claude Desktop)

When using Claude Desktop, configuration errors often prevent tools from appearing in the interface.

### Missing Tools in Claude
*   **Pathing**: Claude requires **absolute paths** for the Python executable and the script path in its `config.json` [docs/troubleshooting.md:100-100]().
*   **JSON Syntax**: Validate the configuration file using `jq` or a similar tool: `cat config.json | jq .` [docs/troubleshooting.md:99-99]().
*   **Logs**: Check client-side logs for MCP connection errors:
    *   **macOS**: `~/Library/Logs/Claude/` [docs/troubleshooting.md:102-102]()
    *   **Linux**: `~/.config/Claude/logs/` [docs/troubleshooting.md:103-103]()

### Diagnostic Mapping: Client to Code
This diagram shows how client-side configuration relates to the backend code entities.

**Configuration Mapping**
```mermaid
graph TD
    subgraph "Claude Config (config.json)"
        C1["mcpServers"] --> C2["jadx-server"]
        C2 --> C3["command: 'uv'"]
        C2 --> C4["args: ['run', '/ABS_PATH/jadx_mcp_server.py']"]
    end

    subgraph "Python Server Entity Space"
        P1["jadx_mcp_server.py"]
        P2["FastMCP Instance"]
        P3["Tool Definitions (@mcp.tool)"]
    end

    subgraph "Java Plugin Entity Space"
        J1["JadxHttpServer"]
        J2["Route Handlers (ClassRoutes, XrefRoutes)"]
        J3["JadxWrapper (JADX API Access)"]
    end

    C4 -.->|Invokes| P1
    P1 --> P2
    P2 --> P3
    P3 -->|HTTP Requests| J1
    J1 --> J2
    J2 --> J3
```
**Sources:** [docs/troubleshooting.md:95-104](), [TROUBLESHOOTING.md:16-18]()

## Summary of Diagnostic Commands

| Issue | Command |
| :--- | :--- |
| **Check Port Usage** | `lsof -i :8650` |
| **Verify Python Deps** | `uv pip install -r requirements.txt` |
| **Validate Claude Config** | `jq . ~/Library/Application\ Support/Claude/claude_desktop_config.json` |
| **Manual Server Test** | `uv run jadx_mcp_server.py --jadx-port 8650` |

**Sources:** [docs/troubleshooting.md:43-71](), [docs/troubleshooting.md:99-99](), [TROUBLESHOOTING.md:18-18]()

---

