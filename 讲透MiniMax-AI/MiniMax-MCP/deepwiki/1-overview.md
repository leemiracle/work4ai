<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [minimax_mcp/__init__.py](minimax_mcp/__init__.py)

</details>



The MiniMax Model Context Protocol (MCP) Server is a middleware system that enables seamless interaction between MCP clients and MiniMax's AI generation capabilities. This server acts as a bridge connecting client applications like Claude Desktop, Cursor, Windsurf, and OpenAI Agents with MiniMax's powerful generation services including text-to-speech, voice cloning, video generation, image generation, and music generation [README.md:34-36]().

For installation instructions, see [Installation](#1.1). For configuration details, see [Configuration](#1.2).

## Purpose and Key Features

The MiniMax MCP Server provides:

1.  A standardized interface for accessing MiniMax's AI generation capabilities [README.md:34-36]().
2.  Support for multiple transport types (`stdio` and `SSE`) [README.md:92-100]().
3.  Flexible resource handling options (`url` mode and `local` mode) [README.md:71-72]().
4.  Regional API configurations for Global and Mainland China usage [README.md:49-53]().
5.  A comprehensive set of tools for multimedia generation including Music-2.6 [README.md:112-114]().

## System Architecture

The following diagram illustrates how the `minimax-mcp` package bridges natural language clients to the underlying MiniMax API infrastructure.

**MiniMax MCP Entity Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (Clients)"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        Windsurf["Windsurf"]
    end
    
    subgraph "Code Entity Space (minimax-mcp)"
        Server["FastMCP Server Instance"]
        Client["MinimaxAPIClient (minimax_mcp/client.py)"]
        
        subgraph "Tools (minimax_mcp/server.py)"
            T2A["text_to_audio"]
            VC["voice_clone"]
            VG["generate_video"]
            MG["music_generation"]
        end
    end
    
    subgraph "MiniMax API Space"
        API_T2A["/v1/t2a_v2"]
        API_VG["/v1/video_generation"]
        API_MG["/v1/music_generation"]
    end
    
    Claude --> Server
    Cursor --> Server
    
    Server --> T2A
    Server --> VC
    Server --> VG
    Server --> MG
    
    T2A --> Client
    VC --> Client
    VG --> Client
    MG --> Client
    
    Client --> API_T2A
    Client --> API_VG
    Client --> API_MG
```
Sources: [README.md:34-36](), [README.md:101-114]()

## Available Tools

The server exposes several methods (tools) that client applications can invoke. These tools are defined in the server implementation and mapped to specific MiniMax API endpoints.

**Tool to API Mapping**
```mermaid
graph LR
    subgraph "MCP Tools"
        T2A["text_to_audio()"]
        VC["voice_clone()"]
        VG["generate_video()"]
        IG["text_to_image()"]
        MG["music_generation()"]
    end
    
    subgraph "API Client Methods"
        Post["MinimaxAPIClient.post()"]
    end

    T2A --> Post
    VC --> Post
    VG --> Post
    IG --> Post
    MG --> Post
```
Sources: [README.md:101-114]()

| Tool | Description |
|------|-------------|
| `text_to_audio` | Convert text to audio with a given voice via `/v1/t2a_v2` [README.md:102]() |
| `list_voices` | List all available voices [README.md:103]() |
| `voice_clone` | Clone a voice using provided audio files [README.md:104]() |
| `generate_video` | Generate a video from a prompt or image [README.md:107]() |
| `text_to_image` | Generate an image from a prompt via `/v1/image_generation` [README.md:110]() |
| `music_generation` | Generate music with lyrics using `music-2.6` [README.md:112]() |

## Transport Types

The MCP server supports two transport mechanisms [README.md:92-100]():

| Transport | Description | Use Case |
|-----------|-------------|----------|
| `stdio` | Communication through standard input/output | Local execution (e.g., Claude Desktop) |
| `SSE` | Communication through Server-Sent Events | Networked/Cloud deployment |

Sources: [README.md:92-100]()

## Resource Handling

The server provides two modes for handling generated resources, controlled by the `MINIMAX_API_RESOURCE_MODE` environment variable [README.md:71-72]().

| Mode | Description | Requirement |
|------|-------------|-------------|
| `url` (default) | Returns direct URLs to the generated resources hosted by MiniMax | None |
| `local` | Downloads resources to the local filesystem | `MINIMAX_MCP_BASE_PATH` must be set |

Sources: [README.md:69-72]()

## Regional Configuration

The server must be configured with the correct `MINIMAX_API_HOST` to match the `MINIMAX_API_KEY` region [README.md:49-53]().

| Region | API Host |
|--------|----------|
| Global | `https://api.minimax.io` |
| Mainland China | `https://api.minimaxi.com` |

Sources: [README.md:49-54](), [README.md:79-82]()

## Integration Quickstart

### Claude Desktop
Add the following to `claude_desktop_config.json` [README.md:58-75]():
```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-mcp", "-y"],
      "env": {
        "MINIMAX_API_KEY": "your-key",
        "MINIMAX_API_HOST": "https://api.minimax.io",
        "MINIMAX_MCP_BASE_PATH": "/path/to/downloads"
      }
    }
  }
}
```

## System Version

The current version of the MiniMax MCP Server package is `0.0.18`.

Sources: [minimax_mcp/__init__.py:3]()

---

