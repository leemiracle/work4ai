<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP · page 4 Client Integration · fetched 2026-12-14 -->

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [mcp_server_config_demo.json](mcp_server_config_demo.json)

</details>



This page provides guidance on integrating MCP clients with the MiniMax MCP Server. It covers general integration workflows, required configuration parameters, and provides entry points for specific client setups like Claude Desktop and Cursor.

## Integration Overview

The MiniMax MCP Server acts as a bridge between MCP-compliant clients and the MiniMax generation APIs. Integration typically involves configuring the client to launch the server using `uvx` or a local Python environment, providing necessary environment variables for authentication and resource handling.

```mermaid
flowchart TD
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        Windsurf["Windsurf"]
    end
    
    subgraph "MiniMax MCP Server [minimax_mcp]"
        FastMCP["FastMCP Instance"]
        Client["MinimaxAPIClient"]
    end

    subgraph "MiniMax Cloud"
        T2A["/v1/t2a_v2"]
        Video["/v1/video_generation"]
        Image["/v1/image_generation"]
    end

    Claude & Cursor & Windsurf -- "stdio / SSE" --> FastMCP
    FastMCP -- "Internal Call" --> Client
    Client -- "HTTPS / API_KEY" --> T2A & Video & Image
```

Sources: [README.md:34-36](), [minimax_mcp/client.py:20-40]()

## Configuration Parameters

All integrations require a set of environment variables to function correctly. These are passed to the server process by the client.

| Variable | Description | Requirement |
|:---|:---|:---|
| `MINIMAX_API_KEY` | Your MiniMax API key from the platform. | **Required** |
| `MINIMAX_API_HOST` | Regional API endpoint (Global vs Mainland). | **Required** |
| `MINIMAX_MCP_BASE_PATH` | Local directory for saving generated assets. | **Required** |
| `MINIMAX_API_RESOURCE_MODE` | Determines if assets are returned as `url` or `local` paths. | Optional (Default: `url`) |

### Regional Host Mapping
The `MINIMAX_API_KEY` must match the `MINIMAX_API_HOST`. Mixing keys from the Global platform with the Mainland host will result in authentication failures.

| Region | Host URL | Source Platform |
|:---|:---|:---|
| **Global** | `https://api.minimax.io` | [MiniMax Global](https://www.minimax.io/platform/user-center/basic-information/interface-key) |
| **Mainland** | `https://api.minimaxi.com` | [MiniMax Mainland](https://platform.minimaxi.com/user-center/basic-information/interface-key) |

Sources: [README.md:45-52](), [README.md:78-82](), [mcp_server_config_demo.json:8-13]()

## Supported Clients

### Claude Desktop Integration
Claude Desktop is the primary reference implementation for MCP. It uses the `stdio` transport by default. Integration involves modifying the `claude_desktop_config.json` file. On Windows, users must also enable "Developer Mode" in the Help menu.

For details, see [Claude Desktop Integration](#4.1).

Sources: [README.md:55-84]()

### Cursor Integration
Cursor supports MCP servers through its graphical settings interface. It allows for both `stdio` and `SSE` transport configurations. Because Cursor handles long-running tasks differently, specific rules for video polling are recommended.

For details, see [Cursor Integration](#4.2).

Sources: [README.md:87-88]()

## Transport and Execution Logic

The server is typically executed via `uvx minimax-mcp`. This ensures a clean environment and automatic dependency management.

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Claude/Cursor)"
    participant UVX as "uvx Process"
    participant Server as "minimax_mcp (FastMCP)"
    participant FS as "Local File System"

    Client->>UVX: Spawn minimax-mcp with ENV vars
    UVX->>Server: Initialize stdio transport
    Server->>Client: List available tools
    Client->>Server: Call tool (e.g., text_to_image)
    Server->>FS: If local mode, write to MINIMAX_MCP_BASE_PATH
    Server-->>Client: Return JSON result (URL or File Path)
```

Sources: [README.md:60-77](), [minimax_mcp/__main__.py:33-64]()

## Troubleshooting Common Integration Issues

| Symptom | Probable Cause | Resolution |
|:---|:---|:---|
| `API Error: invalid api key` | Host/Key mismatch | Check if using `api.minimax.io` (Global) vs `api.minimaxi.com` (Mainland). |
| Server fails to start | Missing `uv` | Ensure `uv` is installed via `curl -LsSf https://astral.sh/uv/install.sh \| sh`. |
| Assets not appearing | `MINIMAX_MCP_BASE_PATH` | Verify the path exists and is writable by the client process. |
| No tools visible | JSON config error | Validate `claude_desktop_config.json` for syntax errors or missing commas. |

Sources: [README.md:45-52](), [README.md:78-82]()

---

