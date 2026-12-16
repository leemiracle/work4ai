<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/markitdown · page 5 Integration and Deployment · fetched 2026-11-19 -->

# Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [packages/markitdown-mcp/README.md](packages/markitdown-mcp/README.md)
- [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py](packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py)

</details>



## Purpose and Scope

This section provides an overview of the deployment options and integration patterns available for MarkItDown. It covers the primary interfaces for using MarkItDown: the Python API, the Command-Line Interface (CLI), the Model Context Protocol (MCP) server, and Docker containerization. Each interface is designed for different use cases and provides access to the same underlying conversion engine with varying levels of configuration control.

For detailed documentation on specific deployment options, see:
- [MCP Server for AI Assistants](#5.1) — Documenting the `markitdown-mcp` package and its transport modes.
- [Docker Deployment](#5.2) — Explaining the root `Dockerfile` and containerized execution.
- [Python API Usage](#5.3) — Providing comprehensive examples of programmatic integration.

## Deployment Options Overview

MarkItDown provides four distinct deployment interfaces, each optimized for different integration scenarios. All interfaces ultimately invoke the same `MarkItDown` core engine, ensuring consistent conversion behavior regardless of the entry point.

### Deployment Interface Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Entry Point<br/>markitdown command"]
        API["Python API<br/>MarkItDown class"]
        MCP["MCP Server<br/>markitdown-mcp package"]
        Docker["Docker Container<br/>Dockerfile"]
    end
    
    subgraph "Configuration Layer"
        CLIArgs["CLI Arguments<br/>--use-plugins<br/>--docintel-endpoint"]
        APIConfig["Constructor Parameters<br/>enable_plugins<br/>llm_client, llm_model"]
        MCPConfig["MCP Tool Parameters<br/>convert_to_markdown(uri)"]
        DockerEnv["Docker Environment<br/>EXIFTOOL_PATH<br/>FFMPEG_PATH"]
    end
    
    subgraph "Core Engine"
        CoreEngine["MarkItDown Core<br/>MarkItDown class"]
        Registry["Converter Registry<br/>Priority-based selection"]
    end
    
    subgraph "Output Layer"
        CLIOut["STDOUT or file"]
        APIOut["DocumentConverterResult<br/>Python object"]
        MCPOut["JSON response<br/>MCP protocol"]
        DockerOut["STDOUT<br/>Container output"]
    end
    
    CLI --> CLIArgs
    API --> APIConfig
    MCP --> MCPConfig
    Docker --> DockerEnv
    
    CLIArgs --> CoreEngine
    APIConfig --> CoreEngine
    MCPConfig --> CoreEngine
    DockerEnv --> CLI
    
    CoreEngine --> Registry
    
    Registry --> CLIOut
    Registry --> APIOut
    Registry --> MCPOut
    Registry --> DockerOut
```

**Sources**: [packages/markitdown-mcp/README.md:11-13](), [Dockerfile:1-33](), [packages/markitdown/src/markitdown/_markitdown.py:70-138]()

### Interface Comparison

| Interface | Use Case | Configuration Method | Input Sources | Output Format | Plugin Support |
|-----------|----------|---------------------|---------------|---------------|----------------|
| **CLI** | Shell scripts, manual workflows | Command-line flags | File paths, STDIN, URIs | STDOUT or file | `--use-plugins` flag |
| **Python API** | Application integration | Constructor parameters | File paths, streams, URIs, `requests.Response` | `DocumentConverterResult` object | `enable_plugins` parameter |
| **MCP Server** | AI assistant integration (Claude, etc.) | Tool parameters via JSON-RPC | URIs (`http`, `https`, `file`, `data`) | Markdown string | `MARKITDOWN_ENABLE_PLUGINS` env var |
| **Docker** | Isolated environments, CI/CD | Env vars, volume mounts | STDIN, mounted files | STDOUT | Build-time configuration |

**Sources**: [packages/markitdown-mcp/README.md:11-13](), [packages/markitdown-mcp/README.md:25-36](), [Dockerfile:4-5]()

## Entry Point Mapping

The following diagram maps user-facing interfaces to their corresponding code implementations:

```mermaid
graph LR
    subgraph "User Commands"
        Cmd1["markitdown file.pdf"]
        Cmd2["from markitdown import MarkItDown"]
        Cmd3["markitdown-mcp --http"]
        Cmd4["docker run markitdown-mcp"]
    end
    
    subgraph "Entry Point Files"
        MainPy["markitdown package<br/>__main__.py"]
        InitPy["markitdown package<br/>__init__.py"]
        MCPMain["markitdown_mcp package"]
        Dockerfile["Dockerfile<br/>ENTRYPOINT"]
    end
    
    subgraph "Core Entities"
        MarkItDownCls["MarkItDown class<br/>_markitdown.py"]
        ConvertURI["convert_uri()<br/>_markitdown.py:175-189"]
        MCPTool["convert_to_markdown tool"]
    end
    
    Cmd1 --> MainPy
    Cmd2 --> InitPy
    Cmd3 --> MCPMain
    Cmd4 --> Dockerfile
    
    MainPy --> MarkItDownCls
    InitPy --> MarkItDownCls
    MCPMain --> MCPTool
    MCPTool --> MarkItDownCls
    Dockerfile --> MainPy
    
    MarkItDownCls --> ConvertURI
```

**Sources**: [packages/markitdown-mcp/README.md:11-13](), [Dockerfile:33](), [packages/markitdown/src/markitdown/_markitdown.py:70-138]()

## MCP Server for AI Assistants

The `markitdown-mcp` package provides a [Model Context Protocol](https://modelcontextprotocol.io/) server. This allows LLM-based agents (like Claude Desktop) to use MarkItDown as a tool.

- **Transports**: Supports STDIO (default), Streamable HTTP, and SSE [packages/markitdown-mcp/README.md:11-13]().
- **Tooling**: Exposes `convert_to_markdown(uri)` which handles `http:`, `https:`, `file:`, and `data:` URIs [packages/markitdown-mcp/README.md:13-14]().
- **Claude Integration**: Can be integrated into Claude Desktop by editing `claude_desktop_config.json` to point to the `markitdown-mcp` executable or a Docker container [packages/markitdown-mcp/README.md:57-79]().
- **Security**: By default, the HTTP/SSE server binds to `127.0.0.1`. Binding to other interfaces is discouraged due to the lack of built-in authentication [packages/markitdown-mcp/README.md:132-135]().

For details, see [MCP Server for AI Assistants](#5.1).

## Docker Deployment

The root `Dockerfile` provides a standardized environment for running MarkItDown, ensuring all system dependencies are available.

- **System Dependencies**: Pre-installs `ffmpeg` and `exiftool` which are required for media metadata extraction and processing [Dockerfile:8-10]().
- **Environment Variables**: Sets `EXIFTOOL_PATH` and `FFMPEG_PATH` so the core engine can locate these binaries regardless of the system PATH [Dockerfile:4-5]().
- **Volume Mounting**: To access local files from within the container, users must mount local directories (e.g., `-v /local/path:/workdir`) [packages/markitdown-mcp/README.md:49-55]().
- **Devcontainer**: A `.devcontainer/devcontainer.json` configuration is included to provide a consistent development environment using the project's Dockerfile and the `hatch` build tool [.devcontainer/devcontainer.json:3-19]().

For details, see [Docker Deployment](#5.2).

## Python API Usage

The Python API is the primary way to integrate MarkItDown into custom Python applications and workflows.

- **Initialization**: The `MarkItDown` class is the central orchestrator, initialized with optional LLM clients or Azure service endpoints [packages/markitdown/src/markitdown/_markitdown.py:70-138]().
- **Conversion Methods**: Provides specific methods for different input types, including `convert_local` for file paths, `convert_uri` for network resources, and `convert_stream` for raw binary data [packages/markitdown/src/markitdown/_markitdown.py:140-412]().
- **Results**: Methods return a `DocumentConverterResult` object, which encapsulates the generated `markdown` and associated metadata like the document `title` [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:122-125]().

For details, see [Python API Usage](#5.3).

---

