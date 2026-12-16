<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 1 Spectral Overview · fetched 2026-11-16 -->

# Spectral Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [assets/demo.gif](assets/demo.gif)
- [cli/main.py](cli/main.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



Spectral is a four-stage pipeline designed to automatically discover, document, and expose web application APIs to AI agents. It captures network traffic from web, mobile, and desktop applications, uses Large Language Models (LLMs) to understand the business semantics of that traffic, and generates Model Context Protocol (MCP) tools that allow agents to interact with these private APIs directly.

The core innovation of Spectral is its ability to correlate UI actions with network traffic [CLAUDE.md:32-33](), allowing it to infer the "business meaning" of endpoints rather than just their technical schema.

## The End-to-End Pipeline

Spectral operates through a structured lifecycle that moves from raw network data to functional AI tools.

```mermaid
graph TD
    subgraph "Capture Space"
        A["Chrome Extension"] -- "Native Messaging" --> E["CaptureBundle"]
        B["MITM Proxy"] -- "CaptureAddon" --> E
        C["WireGuard VPN"] -- "Traffic" --> B
        D["Android Device"] -- "ADB/Patch" --> B
    end

    subgraph "Analysis Space (LLM Assisted)"
        E --> F["analyze.py"]
        F -- "Correlation" --> G["Schema Inference"]
        G --> H["Tool Generation"]
    end

    subgraph "Execution Space"
        H --> I["ToolDefinition"]
        J["Auth Script"] --> K["MCP Server"]
        I --> K
        K -- "stdio" --> L["AI Agent (Claude)"]
    end
    
    style E stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
**Sources:** [CLAUDE.md:26-31](), [cli/main.py:53-62](), [README.md:66-71]()

### 1. Capture
Spectral records HTTPS traffic and UI context. It supports multiple capture methods:
*   **Chrome Extension:** Uses the Chrome DevTools Protocol (`chrome.debugger`) to record web traffic [CLAUDE.md:70]().
*   **MITM Proxy:** A `mitmproxy`-based engine for capturing traffic from desktop apps and CLI tools [cli/commands/capture/proxy.py]().
*   **Android:** Automates pulling, patching (via `apk-mitm-python`), and reinstalling APKs to bypass certificate pinning [CHANGELOG.md:76-81]().
*   **WireGuard VPN:** A specialized mode for capturing traffic from apps that bypass system proxies, such as Flutter applications [CHANGELOG.md:94-98]().

### 2. Analyze
The analysis engine processes `CaptureBundle` data [cli/formats/capture_bundle.py](). It uses an LLM to:
*   Correlate user actions (clicks, navigation) with specific API traces.
*   Infer endpoint patterns and dynamic path parameters.
*   Generate business-friendly descriptions for tools and arguments.
*   Produce OpenAPI 3.1 specs or GraphQL SDL schemas [CLAUDE.md:29-30]().

### 3. Authenticate
Spectral detects the application's authentication flow (e.g., Bearer tokens, Cookies, or POST-based login) and generates a standalone Python script (`auth_acquire.py`) to handle session maintenance [CHANGELOG.md:8-14]().

### 4. Use
The final output is an MCP server that exposes the discovered tools. When an AI agent calls a tool, the server executes a direct HTTP request. If a request fails, Spectral can use an auto-correction loop to patch the tool definition at runtime [README.md:40-41]().

## Key Concepts and Code Entities

The following diagram bridges the high-level pipeline concepts to the specific classes and files within the codebase.

```mermaid
classDiagram
    class CaptureBundle {
        +CaptureManifest manifest
        +List~Trace~ traces
        +List~Context~ contexts
    }
    class ToolDefinition {
        +str name
        +str description
        +ToolRequest request
        +AuthRequirement auth
    }
    class Conversation {
        +ask_text()
        +ask_json()
        +record_usage()
    }
    class MCPServer {
        +handle_list_tools()
        +handle_call_tool()
    }

    CaptureBundle --* Trace : contains
    ToolDefinition --* ToolRequest : defines
    MCPServer ..> ToolDefinition : serves
    Conversation ..> ToolDefinition : generates
```
**Sources:** [cli/formats/capture_bundle.py:1-50](), [cli/formats/mcp_tool.py:1-40](), [cli/helpers/llm/_client.py:1-100](), [cli/commands/mcp/server.py:1-50]()

### Core Data Models
*   **`CaptureBundle`**: The primary storage format for recorded sessions, containing traces, WebSocket connections, and UI metadata [cli/formats/capture_bundle.py]().
*   **`ToolDefinition`**: The Pydantic model representing a discovered API action, including its JSON schema and HTTP template [cli/formats/mcp_tool.py]().
*   **`TokenState`**: Manages persisted authentication credentials and session headers [cli/formats/mcp_tool.py]().

## Navigation Guide

This wiki is organized to follow the Spectral pipeline from setup to advanced usage.

| Section | Description |
| :--- | :--- |
| **[Getting Started](#1.1)** | Installation via `install.sh`, configuration of LLM providers (Anthropic, OpenAI, etc.), and initial setup. |
| **[Architecture and Pipeline](#1.2)** | Technical deep dive into the four-stage pipeline and the managed storage layout in `~/.local/share/spectral/`. |
| **Traffic Capture** | Details on MITM proxy, WireGuard, Chrome Extension, and Android patching. |
| **Analysis Pipelines** | How Spectral generates MCP tools, OpenAPI specs, and GraphQL schemas. |
| **Authentication** | Deep dive into auth script generation and the runtime auth cascade. |
| **MCP Server** | Implementation of the stdio server and request execution logic. |
| **LLM Integration** | The provider abstraction layer and investigation tools used by the LLM. |

**Sources:** [pyproject.toml:5-39](), [CLAUDE.md:35-59](), [README.md:48-64]()

---

