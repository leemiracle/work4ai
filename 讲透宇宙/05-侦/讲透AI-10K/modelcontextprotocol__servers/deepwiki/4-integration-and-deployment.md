<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · page 4 Integration and Deployment · fetched 2026-11-19 -->

# Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



This document describes how to integrate MCP servers with client applications and deploy them in various runtime environments. It covers configuration formats, installation methods, transport mechanisms, and deployment patterns for the reference servers in this repository.

For details on configuring specific clients (Claude Desktop, VS Code, Zed), see [Client Configuration](#4.1). For Docker-specific deployment strategies including image builds and volume mapping, see [Docker Deployment](#4.2).

## Configuration Format and Structure

MCP servers are integrated with client applications through JSON configuration files that specify the server execution command, arguments, and environment variables. 

### Configuration Schema

```mermaid
graph TD
    subgraph ConfigFiles["Configuration File Locations"]
        Claude["claude_desktop_config.json<br/>(Claude Desktop)"]
        VSCode["settings.json / mcp.json<br/>(VS Code)"]
        Zed["settings.json<br/>(Zed Editor)"]
    end
    
    subgraph ConfigStructure["Configuration Structure"]
        McpServers["mcpServers: {}<br/>(Standard Key)"]
        
        ServerConfig["Server Configuration Object"]
        Command["command: string<br/>(e.g., 'npx', 'uvx', 'cmd')"]
        Args["args: string[]<br/>(e.g., ['-y', '@modelcontextprotocol/server-memory'])"]
        Env["env?: Record<string, string><br/>(e.g., {'GITHUB_PERSONAL_ACCESS_TOKEN': '...'})"]
    end
    
    Claude --> McpServers
    VSCode --> McpServers
    Zed --> McpServers
    
    McpServers --> ServerConfig
    
    ServerConfig --> Command
    ServerConfig --> Args
    ServerConfig --> Env
    
    subgraph ServerIdentity["Server Execution"]
        Npx["npx (TypeScript)<br/>[README.md:58-63]()"]
        Uvx["uvx (Python)<br/>[README.md:65-75]()"]
        Docker["docker run<br/>(e.g., src/git/Dockerfile)"]
    end
    
    Command -.->|"executes via"| Npx
    Command -.->|"executes via"| Uvx
    Command -.->|"executes via"| Docker
```

**Sources**: [README.md:80-135]()

### Client-Specific Configuration Patterns

The configuration is typically placed in a `mcpServers` object [README.md:84-91](). On Windows, `npx` commands must be wrapped with `cmd /c` to execute correctly within the shell environment [README.md:93-104]().

| Client | Configuration Access | Example Command |
|--------|---------------------|-----------------|
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` | `npx`, `uvx`, or `docker` |
| VS Code | MCP Extension Settings | `npx` or `uvx` |
| Zed | `settings.json` | `npx` or `uvx` |

**Sources**: [README.md:80-104](), [README.md:134-135]()

## Installation and Execution Methods

Reference servers support multiple execution patterns depending on their implementation language (TypeScript or Python). TypeScript-based servers use `npx` for zero-install execution [README.md:58](), while Python servers utilize `uvx` or `pip` [README.md:65-75]().

### Execution Pattern Mapping

```mermaid
graph TD
    subgraph "Language Implementation"
        TS["TypeScript Servers<br/>(Everything, Memory, etc.)"]
        PY["Python Servers<br/>(Git, Fetch, Time)"]
    end
    
    subgraph "Execution Commands"
        NPX_CMD["command: 'npx'<br/>args: ['-y', '@modelcontextprotocol/server-{name}']"]
        UVX_CMD["command: 'uvx'<br/>args: ['mcp-server-{name}']"]
        PIP_CMD["command: 'python'<br/>args: ['-m', 'mcp_server_{name}']"]
    end
    
    TS --> NPX_CMD
    PY --> UVX_CMD
    PY --> PIP_CMD
    
    subgraph "Process Runtime"
        STDIO["stdio Transport<br/>(Default)"]
    end
    
    NPX_CMD --> STDIO
    UVX_CMD --> STDIO
    PIP_CMD --> STDIO
```

**Sources**: [README.md:57-75](), [README.md:108-131]()

## Docker Deployment

Many reference servers include a `Dockerfile` for containerized execution. This ensures a consistent environment for Python-based servers like `git`, `fetch`, and `time` [src/git/Dockerfile:1-39](), [src/time/Dockerfile:1-39](), [src/fetch/Dockerfile:1-36]().

### Docker Runtime Architecture

```mermaid
graph TD
    subgraph "Build Stage (uv)"
        UV["ghcr.io/astral-sh/uv<br/>(e.g., src/git/Dockerfile:2)"]
        Sync["uv sync --locked<br/>(e.g., src/git/Dockerfile:17)"]
    end
    
    subgraph "Final Image"
        Runtime["python:3.12-slim<br/>(e.g., src/git/Dockerfile:25)"]
        Venv["/app/.venv<br/>(e.g., src/git/Dockerfile:33)"]
        Path["PATH='/app/.venv/bin:$PATH'<br/>(e.g., src/git/Dockerfile:36)"]
        Entry["ENTRYPOINT ['mcp-server-X']<br/>(e.g., src/git/Dockerfile:39)"]
    end
    
    UV --> Sync
    Sync --> Venv
    Venv --> Runtime
    Runtime --> Path
    Path --> Entry
```

**Sources**: [src/git/Dockerfile:1-39](), [src/time/Dockerfile:1-39](), [src/fetch/Dockerfile:1-36]()

### Deployment Considerations

Containerized servers often require host resource access via bind mounts or specific environment variables.

| Server | Configuration Requirement | Docker Consideration |
|--------|---------------------------|----------------------|
| **Git** | `--repository <path>` | Requires bind mount for host repo [README.md:116-118]() |
| **Filesystem** | `<allowed-directories>` | Requires volume mapping for access [README.md:111-114]() |
| **Time** | `LOCAL_TIMEZONE` env | Set via `ENV` or `--local-timezone` [src/time/Dockerfile:35-39]() |
| **Fetch** | Network Access | Standard container networking [src/fetch/Dockerfile:36]() |

## Testing and Quality Assurance

When integrating or contributing to reference servers, testing should follow the established framework for each language:

*   **TypeScript**: Use `vitest` as the primary test framework for modern ESM support [CONTRIBUTING.md:28]().
*   **Python**: Standard testing utilizes `pytest`, often managed via `uv` [src/git/Dockerfile:17]().
*   **Manual Testing**: Developers should verify changes with an LLM client (e.g., Claude Desktop) to ensure proper tool discovery and execution [README.md:19-20](), [.github/pull_request_template.md:37]().

**Sources**: [CONTRIBUTING.md:26-29](), [.github/pull_request_template.md:37-39]()

---

