<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP · page 7 Glossary · fetched 2026-12-14 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/const.py](minimax_mcp/const.py)
- [minimax_mcp/exceptions.py](minimax_mcp/exceptions.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [minimax_mcp/utils.py](minimax_mcp/utils.py)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the MiniMax MCP Server. It serves as a reference for onboarding engineers to understand the mapping between high-level features and their technical implementations.

## Core Concepts

### Model Context Protocol (MCP)
A standard protocol that allows AI models (like Claude) to interact with external tools and data sources. This project implements an MCP server using the `FastMCP` framework [minimax_mcp/server.py:45-45]().

### Resource Mode
A configuration setting that determines how generated assets (audio, video, images) are delivered to the client.
*   **`url` (Default)**: The server returns a remote URL hosted by MiniMax [minimax_mcp/const.py:28-28]().
*   **`local`**: The server downloads the asset and saves it to the local file system [minimax_mcp/const.py:27-27]().

### Base Path
The root directory used for saving files when `RESOURCE_MODE` is set to `local`. It defaults to the user's Desktop if not specified via the `MINIMAX_MCP_BASE_PATH` environment variable [minimax_mcp/server.py:35-35]().

---

## Domain Terms

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **T2A** | Text-to-Audio. The process of converting text strings into speech assets. | `text_to_audio` [minimax_mcp/server.py:75-89]() |
| **T2V / I2V** | Text-to-Video and Image-to-Video generation. | `generate_video` [minimax_mcp/server.py:365-385]() |
| **Voice Cloning** | Creating a digital voice profile based on an uploaded sample audio file. | `voice_clone` [minimax_mcp/server.py:215-225]() |
| **Voice Design** | Generating a new voice profile based on a descriptive text prompt. | `voice_design` [minimax_mcp/server.py:280-287]() |
| **Trace-Id** | A unique identifier returned in MiniMax API headers used for debugging and tracking requests. | `MinimaxAPIClient._make_request` [minimax_mcp/client.py:71-81]() |

**Sources:** [minimax_mcp/server.py:35-89](), [minimax_mcp/const.py:27-28](), [minimax_mcp/client.py:71-81]()

---

## Technical Mapping Diagrams

### Request Flow: Natural Language to API Execution
This diagram shows how a user's natural language request in an MCP client (like Claude Desktop) triggers specific classes and methods in the codebase.

**User Request to Code Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Generate a video of a cat'"]
    end

    subgraph "MCP Server (Code Entity Space)"
        FastMCP["FastMCP Instance (server.py)"]
        ToolDec["@mcp.tool: generate_video"]
        Client["MinimaxAPIClient (client.py)"]
    end

    subgraph "MiniMax API Space"
        Endpoint["/v1/video_generation"]
    end

    UserReq -->|"MCP Protocol"| FastMCP
    FastMCP -->|"Dispatches to"| ToolDec
    ToolDec -->|"Calls post()"| Client
    Client -->|"_make_request()"| Endpoint
```
**Sources:** [minimax_mcp/server.py:45-49](), [minimax_mcp/server.py:365-408](), [minimax_mcp/client.py:25-44]()

### Resource Handling Logic
This diagram explains the decision logic for handling output data based on the `RESOURCE_MODE` configuration.

**Data Flow: API Response to Client Output**
```mermaid
graph TD
    subgraph "Response Processing"
        Resp["API JSON Response"]
        CheckMode{"RESOURCE_MODE?"}
    end

    subgraph "URL Mode"
        ReturnURL["Return TextContent(URL)"]
    end

    subgraph "Local Mode"
        BuildPath["build_output_path()"]
        BuildFile["build_output_file()"]
        Write["File.write()"]
        ReturnPath["Return TextContent(LocalPath)"]
    end

    Resp --> CheckMode
    CheckMode -- "url" --> ReturnURL
    CheckMode -- "local" --> BuildPath
    BuildPath --> BuildFile
    BuildFile --> Write
    Write --> ReturnPath
```
**Sources:** [minimax_mcp/server.py:111-138](), [minimax_mcp/utils.py:19-49](), [minimax_mcp/const.py:27-28]()

---

## Error Hierarchy

The server uses a structured exception hierarchy to map API failures to meaningful messages for the MCP client.

*   **`MinimaxAPIError`**: The base class for all API-related issues [minimax_mcp/exceptions.py:3-5]().
*   **`MinimaxAuthError`**: Triggered by API status code `1004` (Invalid API Key) [minimax_mcp/client.py:68-72]().
*   **`MinimaxRequestError`**: Triggered by general request failures or status code `2038` (Real-name verification required) [minimax_mcp/client.py:73-82]().
*   **`MinimaxMcpError`**: Used for local server-side errors, such as file system permission issues [minimax_mcp/utils.py:46-47]().

**Sources:** [minimax_mcp/exceptions.py:1-25](), [minimax_mcp/client.py:65-87](), [minimax_mcp/utils.py:46-47]()

---

## Key Utility Functions

| Function | File | Purpose |
| :--- | :--- | :--- |
| `build_output_path` | `utils.py` | Resolves the absolute path for saving files, handling `~` expansion and relative subdirectories [minimax_mcp/utils.py:28-49](). |
| `build_output_file` | `utils.py` | Generates a timestamped filename based on the tool name and a snippet of the input text [minimax_mcp/utils.py:19-25](). |
| `process_input_file` | `utils.py` | Validates that an input file (for cloning) exists and is a supported audio/video format [minimax_mcp/utils.py:118-140](). |
| `_make_request` | `client.py` | The central bottleneck for all HTTP communication, handling headers, session management, and status code mapping [minimax_mcp/client.py:25-87](). |

**Sources:** [minimax_mcp/utils.py:19-140](), [minimax_mcp/client.py:25-87]()