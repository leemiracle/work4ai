<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 4 Serving and Clients · fetched 2026-11-19 -->

# Serving and Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [serve/frontend.py](serve/frontend.py)
- [serve/server.py](serve/server.py)
- [serve/test_dsv41.py](serve/test_dsv41.py)
- [serve/test_history_tools.py](serve/test_history_tools.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [serve/test_param_end_options.py](serve/test_param_end_options.py)
- [serve/test_parser_call_scan.py](serve/test_parser_call_scan.py)
- [serve/test_parser_markdown_code.py](serve/test_parser_markdown_code.py)
- [serve/test_parser_track.py](serve/test_parser_track.py)
- [serve/test_quoted_call_values.py](serve/test_quoted_call_values.py)
- [serve/test_stop_holdback.py](serve/test_stop_holdback.py)
- [serve/test_tool_search.py](serve/test_tool_search.py)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)

</details>



This page provides a high-level overview of how Strata exposes its language model capabilities to users through the user-facing HTTP server, web-based user interface, and terminal chat client. These components coordinate to accept requests via standard AI APIs, interactive client applications, and tool integrations, passing them to the underlying resident Strata engine process [serve/server.py:1-25]().

As a parent page, this document outlines the architecture at a macro level. For deep technical implementation details, see the child pages:
- [HTTP Server and API Compatibility](#4.1) — OpenAI and Anthropic endpoints, structured outputs, replicas, and reasoning/tool calling (`serve/server.py`, `serve/frontend.py`, `serve/responses.py`, `serve/structured.py`, `serve/replicas.py`).
- [Web UI and Terminal Chat](#4.2) — Browser-based interface (`serve/web/app.js`, `serve/web/index.html`) and the terminal chat client.
- [MCP Integration and Process Control](#4.3) — Model Control Protocol hub (`serve/mcp.py`, `tools/strata_mcp.py`) and Windows job object process containerization.
- [Vision, Images and Multimodal Input](#4.4) — Multimodal input processing via `tools/vision/strata_vision.cpp` and image generation endpoints (`serve/ds_pictures.py`).

Sources:
- [serve/server.py:1-25]()
- [serve/frontend.py:1-25]()

---

## HTTP Server and API Compatibility

The Strata server implementation in `serve/server.py` exposes standard AI service endpoints, including OpenAI's `/v1/chat/completions` and Anthropic's `/v1/messages` APIs, supporting streaming and non-streaming completions [serve/server.py:1-10](). Additional management endpoints cover model discovery (`/v1/models`), runtime properties (`/props`, `/slots`), health checks (`/health`), and MCP tools (`/mcp`) [serve/server.py:6-7](). 

The HTTP server coordinates with `serve/frontend.py` to normalize request formats, render Jinja-based chat templates consistent with Hugging Face configurations, and incrementally parse streamed outputs into reasoning blocks (`<think>`), tool calls, and text content [serve/frontend.py:1-15](). Advanced features such as logit bias enforcement, batch routing via `serve/replicas.py`, and structured schema-constrained decoding via `serve/structured.py` are managed directly within the serving layer.

For details, see [HTTP Server and API Compatibility](#4.1).

Sources:
- [serve/server.py:1-25]()
- [serve/frontend.py:1-15]()

---

## Web UI and Terminal Chat

Strata offers graphical and command-line user surfaces for interactive inference. The web UI is served using static files residing in `serve/web/` (`app.js`, `index.html`, and localized CSS files), providing a browser interface that communicates with the HTTP endpoints for chat, serving telemetry, and configuration management [serve/web/app.js:1-50](). 

The terminal chat client provides an interactive command-line interface supporting runtime commands, managing distinct content streams and token usage metrics directly in the terminal environment.

For details, see [Web UI and Terminal Chat](#4.2).

### Client-Server Interaction Diagram

```mermaid
graph TD
    User["User"] --> WebUI["serve_web_app_js"]
    User --> TermClient["Terminal_Chat"]

    WebUI -- "HTTP" --> HTTPServer["serve_server_py"]
    TermClient -- "HTTP" --> HTTPServer

    subgraph Endpoints ["API_Router"]
        HTTPServer --> OpenAI["v1_chat_completions"]
        HTTPServer --> Anthropic["v1_messages"]
        HTTPServer --> Models["v1_models"]
    end

    OpenAI --> Engine["StrataEngine"]
    Anthropic --> Engine

    Engine -- "stdio" --> CoreProcess["strata_serve"]
    Engine -- "stdio" --> VisionProcess["tools_vision_strata_vision_cpp"]
```

Sources:
- [serve/server.py:1-25]()

---

## MCP Integration and Process Control

Strata integrates with the Model Control Protocol (MCP) via `serve/mcp.py`, allowing external assistant platforms and tools to dynamically discover and execute backend functions [serve/server.py:11-12](). MCP tools are exposed conditionally when requested via the API configuration (`"strata_mcp": true`) [serve/server.py:11-12]().

For process reliability and sandboxing, particularly on Windows hosts, server execution utilizes job object management wrappers to supervise child processes, enforce resource limits, and handle cleanup upon termination.

For details, see [MCP Integration and Process Control](#4.3).

Sources:
- [serve/server.py:11-15]()

---

## Vision, Images and Multimodal Input

Multimodal processing is natively supported for prompts containing images. Incoming `image_url` payload blocks or Anthropic-style base64 partitions are routed through a dedicated encoder subprocess instantiated from `tools/vision/strata_vision.cpp` [serve/server.py:13-16](). 

The vision subsystem reads standard image formats (JPEG, PNG, BMP, GIF) directly or converts unsupported formats via Pillow, projecting visual features into text-aligned token embeddings (`GENI`) that feed directly into the execution engine.

For details, see [Vision, Images and Multimodal Input](#4.4).

Sources:
- [serve/server.py:13-20]()

---

## Natural Language Space to Code Entity Space Bridge

The following diagram maps high-level user interface actions and API formats to specific internal Python and C++ code entities in the repository.

```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural_Language_Space"]
        ChatReq["OpenAI_v1_chat_completions"]
        AnthropicReq["Anthropic_v1_messages"]
        VisionReq["Multimodal_image_url"]
        MCPCall["MCP_Tool_Request"]
    end

    subgraph CodeEntitySpace ["Code_Entity_Space"]
        ServerPy["serve_server_py"]
        FrontendPy["serve_frontend_py"]
        VisionCpp["tools_vision_strata_vision_cpp"]
        McpPy["serve_mcp_py"]
        EngineProxy["StrataEngine"]
    end

    ChatReq -->|Dispatched| ServerPy
    AnthropicReq -->|Dispatched| ServerPy
    VisionReq -->|Parsed| ServerPy
    MCPCall -->|Handled| McpPy

    ServerPy --> FrontendPy
    ServerPy --> VisionCpp
    McpPy --> ServerPy
    FrontendPy --> EngineProxy
```

Sources:
- [serve/server.py:1-25]()
- [serve/frontend.py:1-25]()
- [serve/mcp.py:1-20]()

---

