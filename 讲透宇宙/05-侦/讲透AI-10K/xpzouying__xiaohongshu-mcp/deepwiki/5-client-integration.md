<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 5 Client Integration · fetched 2026-11-19 -->

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DONATIONS.md](DONATIONS.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [donate/DONATIONS2025.md](donate/DONATIONS2025.md)

</details>



This page describes how external clients connect to the `xiaohongshu-mcp` service. It covers the transport protocol, the single endpoint that all clients share, how to verify connectivity, and a summary of each supported client type. This is a high-level overview; for detailed configuration snippets, see [AI Client Configuration](#5.1). For the full parameter schemas of every tool, see [Available MCP Tools](#5.2).

---

## Connection Model

The `xiaohongshu-mcp` service listens on port `18060` by default and exposes a single MCP endpoint using the **MCP Streamable HTTP** transport. While the service also runs a Gin-based REST API at `/api/v1` [internal/server/server.go:50-65](), MCP clients exclusively interact with the `/mcp` route [internal/server/server.go:67]().

```
http://localhost:18060/mcp
```

**Diagram: Client Connection Topology**

```mermaid
graph TD
    EP["\"http://localhost:18060/mcp\""]

    subgraph "Natural Language Space (AI Clients)"
        CC["\"Claude Code CLI\""]
        CUR["\"Cursor IDE\""]
        VS["\"VSCode\""]
        GEM["\"Gemini CLI\""]
        CLINE["\"Cline / Roo Code\""]
        OC["\"OpenCode CLI\""]
    end

    subgraph "Code Entity Space (Server Implementation)"
        S["\"server.NewServer\""]
        R["\"setupRoutes\""]
        H["\"mcpHandler\""]
        M["\"mcp.NewServer\""]
    end

    CC --> EP
    CUR --> EP
    VS --> EP
    GEM --> EP
    CLINE --> EP
    OC --> EP
    
    EP --> R
    R --> H
    H --> M
    M --> S
```

Sources: [internal/server/server.go:37-68](), [README.md:542-827]()

---

## Verifying Connectivity

Before configuring complex AI clients, verify the service is accepting JSON-RPC 2.0 requests over HTTP. A manual `initialize` call confirms the `mcpHandler` [internal/server/server.go:121-143]() is active:

```bash
curl -X POST http://localhost:18060/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"initialize","params":{},"id":1}'
```

You can also use the **MCP Inspector** for a graphical debugging interface:
```bash
npx @modelcontextprotocol/inspector http://localhost:18060/mcp
```

Sources: [README.md:479-493](), [internal/server/server.go:121-143]()

---

## Supported Clients Overview

The service supports a wide range of IDEs and CLI tools. For concrete configuration snippets for every supported client, see [AI Client Configuration](#5.1).

| Client | Connection Type | Primary Configuration File |
|---|---|---|
| **Claude Code** | Native HTTP | `claude mcp add` |
| **Cursor** | Native HTTP | `.cursor/mcp.json` |
| **VSCode** | Native HTTP | `.vscode/mcp.json` |
| **Gemini CLI** | Native HTTP | `~/.gemini/settings.json` |
| **Cline** | Streamable HTTP | Extension Settings |
| **OpenClaw** | Bridge (MCPorter) | `npx mcporter` |
| **Cherry Studio** | Native HTTP | UI Settings |

Sources: [README.md:552-827]()

---

## Tool Dependency Chain

The 13 tools exposed by the server [internal/mcp/mcp_server.go:43-145]() have an implicit data dependency. Engagement tools (like, favorite, comment) require a `feed_id` and `xsec_token` which must be retrieved from discovery tools first.

**Diagram: Tool Data Flow**

```mermaid
graph LR
    subgraph "Discovery (Input Providers)"
        LF["\"list_feeds\""]
        SF["\"search_feeds\""]
    end

    subgraph "Engagement (Data Consumers)"
        GD["\"get_feed_detail\""]
        PC["\"post_comment_to_feed\""]
        LFED["\"like_feed\""]
        FFED["\"favorite_feed\""]
    end

    subgraph "User Context"
        UP["\"user_profile\""]
    end

    LF -->|"feed_id + xsec_token"| GD
    LF -->|"feed_id + xsec_token"| PC
    LF -->|"feed_id + xsec_token"| LFED
    SF -->|"feed_id + xsec_token"| FFED
    SF -->|"user_id + xsec_token"| UP
    GD -->|"comment_id"| RC["\"reply_comment_in_feed\""]
```

Sources: [internal/mcp/mcp_server.go:43-145](), [README.md:829-867]()

For the full list of tools and their JSON schemas, see [Available MCP Tools](#5.2).

---

## Special Considerations

### Docker Host Resolution
If your AI client (e.g., Cursor or VSCode) is running in a context where `localhost` does not point to the host machine, use `host.docker.internal` to reach the `xiaohongshu-mcp` service:
`http://host.docker.internal:18060/mcp`

### Domestic Model Support
For users of **Claude Code** in mainland China who require domestic model compatibility (e.g., Kimi-K2), refer to the specialized integration guide in the `examples/` directory. For details, see [AI Client Configuration](#5.1).

Sources: [README.md:952-958](), [examples/claude-code/claude-code-kimi-k2.md:1-20]()

---

