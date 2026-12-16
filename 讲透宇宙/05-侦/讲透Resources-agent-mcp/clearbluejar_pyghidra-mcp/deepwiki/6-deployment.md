<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/pyghidra-mcp · page 6 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/pyghidra_mcp/server.py](src/pyghidra_mcp/server.py)
- [tests/integration/test_project_path_isolation.py](tests/integration/test_project_path_isolation.py)

</details>



This page covers production deployment strategies for `pyghidra-mcp` in various environments. It includes transport selection, project persistence, containerization, and operational considerations for running servers in automated pipelines.

## Deployment Architecture

`pyghidra-mcp` bridges the Ghidra JVM (via `jpype`) to the Model Context Protocol. The deployment topology depends on whether the client is a local agent (STDIO) or a remote service (HTTP/SSE).

```mermaid
graph TB
    subgraph "Clients"
        Agent["MCP Host (Claude Desktop/Cursor)"]
        CLI["pyghidra-mcp-cli"]
        WebUI["OpenWeb-UI / Custom Frontend"]
    end

    subgraph "pyghidra-mcp Process"
        Transport["FastMCP Transport Layer"]
        Context["PyGhidraContext"]
        JVM["Ghidra JVM (JPype)"]
        Tools["mcp_tools.py"]
    end

    subgraph "Persistence Layer"
        GPR["Ghidra Project (.gpr/.rep)"]
        Chroma["ChromaDB (Vector Index)"]
        GZFS["GZF Cache (Snapshots)"]
    end

    Agent -- "STDIO (stdin/stdout)" --> Transport
    CLI -- "HTTP POST" --> Transport
    WebUI -- "SSE / HTTP" --> Transport

    Transport --> Tools
    Tools --> Context
    Context --> JVM
    Context --> GPR
    Context --> Chroma
    Context --> GZFS
```

Sources: [src/pyghidra_mcp/server.py:44-66](), [src/pyghidra_mcp/server.py:114-129](), [README.md:50-77]()

---

## Transport Selection

Choosing the right transport is the first step in deployment. The transport is selected via the `-t` or `--transport` flag [src/pyghidra_mcp/server.py:163-170]().

| Transport | CLI Option | Use Case | Characteristics |
| :--- | :--- | :--- | :--- |
| **STDIO** | `-t stdio` | Local agents, IDEs | High performance, single-client, no network overhead. Logs must go to `stderr` [src/pyghidra_mcp/server.py:24-28](). |
| **Streamable HTTP** | `-t streamable-http` | Shared services, Web UIs | Supports multiple concurrent clients, standard REST patterns. |
| **SSE** | `-t sse` | Legacy integrations | Server-Sent Events for real-time tool output streaming. |

### Configuration Mapping

The server maps CLI arguments to the `FastMCP` runner and `PyGhidraContext` initialization.

```mermaid
sequenceDiagram
    participant CLI as "server.py (main)"
    participant MCP as "FastMCP Instance"
    participant PC as "PyGhidraContext"
    
    CLI->>PC: init_pyghidra_context(project_path, threaded, wait_for_analysis)
    PC->>PC: Load .gpr / Initialize ChromaDB
    CLI->>MCP: run(transport=transport, host=host, port=port)
    Note over MCP: Server begins listening
```

Sources: [src/pyghidra_mcp/server.py:114-129](), [src/pyghidra_mcp/server.py:198-210]()

---

## Project Persistence and Scaling

### Project Structure
Unlike many MCP servers that are stateless, `pyghidra-mcp` relies on persistent Ghidra projects. When deploying, you must manage three distinct data artifacts:
1.  **Ghidra Project**: The `.gpr` file and `.rep` directory containing the program database [src/pyghidra_mcp/server.py:114-116]().
2.  **ChromaDB**: Located in the project directory, storing semantic embeddings for `search_code` [src/pyghidra_mcp/server.py:117]().
3.  **GZF Cache**: Optional compressed snapshots for faster program switching [src/pyghidra_mcp/server.py:123]().

### Multi-Binary Projects
You can run multiple binaries in a single deployment by passing multiple paths or using the `import_binary` tool [src/pyghidra_mcp/server.py:65](). The server handles these concurrently if `--threaded` is enabled [src/pyghidra_mcp/server.py:124]().

### Automated Pipelines (`--wait-for-analysis`)
In CI/CD or automated reverse engineering pipelines, use the `--wait-for-analysis` flag. 
- **Disabled (Default)**: The server starts immediately. Analysis and semantic indexing happen in the background [src/pyghidra_mcp/server.py:165-170]().
- **Enabled**: The server blocks startup until all binaries are fully analyzed and indexed in ChromaDB [src/pyghidra_mcp/server.py:160-164](). This ensures that the first tool call from an agent has a complete view of the binary.

Sources: [src/pyghidra_mcp/server.py:114-129](), [src/pyghidra_mcp/server.py:157-171]()

---

## Containerized Deployment

The official Docker image uses a multi-stage build to minimize size while including the full Ghidra environment.

### Dockerfile Breakdown
The image is built in two stages:
1.  **UV Stage**: Uses `astral-sh/uv` to sync dependencies and build the Python virtual environment [Dockerfile:1-24]().
2.  **Runtime Stage**: Uses `clearbluejar/ghidra-python` as the base, providing the JVM and Ghidra binaries [Dockerfile:25-43]().

### Running the Container
To deploy as a shared service with persistent storage:

```bash
docker run -d \
  -p 8000:8000 \
  -e GHIDRA_INSTALL_DIR="/ghidra" \
  -v $(pwd)/my_projects:/app/projects \
  ghcr.io/clearbluejar/pyghidra-mcp:latest \
  -t streamable-http \
  --project-path /app/projects/prod_project.gpr \
  --threaded \
  --wait-for-analysis
```

**Key Environment Variables:**
- `MCP_HOST`: Set to `0.0.0.0` inside the container to allow external access [Dockerfile:38]().
- `GHIDRA_INSTALL_DIR`: Points to the Ghidra installation root [Dockerfile:40]().

Sources: [Dockerfile:1-43](), [.github/workflows/docker.yml:11-14]()

---

## Operational Considerations

### Resource Allocation
Ghidra analysis is CPU and memory intensive.
- **Memory**: Minimum 4GB for small binaries; 8GB-16GB recommended for large C++ targets or multi-binary projects.
- **CPU**: Use `--max-workers` to limit the number of concurrent analysis threads [src/pyghidra_mcp/server.py:125]().

### Logging and Debugging
When using the **STDIO** transport, all application logs **must** be directed to `stderr` to avoid corrupting the MCP JSON-RPC stream [src/pyghidra_mcp/server.py:24-28](). In containerized environments, these logs are captured by the container engine (e.g., `docker logs`).

### Project Isolation
The server uses absolute paths for project management to prevent collisions. Integration tests verify that fixtures use explicit, isolated project paths [tests/integration/test_project_path_isolation.py:34-43]().

Sources: [src/pyghidra_mcp/server.py:24-28](), [src/pyghidra_mcp/server.py:125](), [tests/integration/test_project_path_isolation.py:34-43]()

---

