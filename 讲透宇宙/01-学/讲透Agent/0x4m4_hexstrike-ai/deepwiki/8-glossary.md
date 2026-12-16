<!-- source: DeepWiki mcp.deepwiki.com · repo 0x4m4/hexstrike-ai · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hexstrike-ai-mcp.json](hexstrike-ai-mcp.json)
- [hexstrike_mcp.py](hexstrike_mcp.py)
- [hexstrike_server.py](hexstrike_server.py)
- [requirements.txt](requirements.txt)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts essential for engineers working on the HexStrike AI platform. HexStrike AI is a multi-agent system that bridges high-level AI reasoning with low-level security tool execution via the Model Context Protocol (MCP).

## Core System Terms

### Model Context Protocol (MCP)
The communication standard used to connect AI models (like Claude or GPT) to external tools and data sources. In this codebase, the MCP layer is implemented using the `FastMCP` framework [hexstrike_mcp.py:29-29]().

### FastMCP
A high-level Python framework for building MCP servers. HexStrike uses it to define tools that are exposed to AI agents via the `@mcp.tool` decorator [hexstrike_mcp.py:17-18]().

### HexStrike Server
The backend orchestration engine implemented in `hexstrike_server.py`. It manages tool execution, process lifecycles, and intelligence engines [hexstrike_server.py:1-19](). It exposes a REST API (default port 8888) that the MCP client communicates with [hexstrike_server.py:98-99]().

### HexStrike MCP Client
The bridge component (`hexstrike_mcp.py`) that translates MCP tool calls from an AI agent into REST API requests for the HexStrike Server [hexstrike_mcp.py:147-150]().

### Modern Visual Engine
A dedicated class within the server responsible for ANSI-colored terminal output, banners, and progress animations [hexstrike_server.py:105-171](). It uses a specific "Hacker Red" theme [hexstrike_server.py:109-132]().

**Sources:** `hexstrike_server.py`, `hexstrike_mcp.py`

---

## Intelligence & Logic Entities

### Intelligent Decision Engine
A conceptual subsystem within the server that analyzes target metadata to select optimal tools and parameters [README.md:64-71]().

### Failure Recovery System
Logic embedded within the server to handle tool timeouts or execution errors. It attempts to suggest alternative parameters or tools when a security scan fails [hexstrike_server.py:15-15]().

### Workflow Managers
Specialized classes in `hexstrike_server.py` that orchestrate multi-stage security operations.
*   **BugBountyWorkflowManager**: Manages reconnaissance and vulnerability hunting pipelines [README.md:72-72]().
*   **CTFWorkflowManager**: Automates capture-the-flag challenge solving [README.md:73-73]().

**Sources:** `hexstrike_server.py`, `README.md`

---

## Technical Mappings: Natural Language to Code

The following diagrams illustrate how abstract concepts described in the documentation map to specific classes and functions in the codebase.

### Diagram 1: Communication Flow & Tool Execution
This diagram maps the user's natural language request to the specific code entities that handle the request across the MCP-to-Server boundary.

```mermaid
graph TD
    subgraph "AI Client Space (e.g. Claude Desktop)"
        User["User Prompt: 'Scan example.com'"]
    end

    subgraph "hexstrike_mcp.py (MCP Client)"
        ToolDec["@mcp.tool decorator"]
        HSClient["class HexStrikeClient"]
        SafePost["HexStrikeClient.safe_post()"]
    end

    subgraph "hexstrike_server.py (Backend)"
        FlaskRoute["@app.route('/api/tools/execute')"]
        ToolRunner["class ToolExecutionManager"]
        ProcessExec["subprocess.Popen()"]
    end

    User --> ToolDec
    ToolDec --> HSClient
    HSClient --> SafePost
    SafePost -- "HTTP POST" --> FlaskRoute
    FlaskRoute --> ToolRunner
    ToolRunner --> ProcessExec
```
**Sources:** [hexstrike_mcp.py:147-150](), [hexstrike_mcp.py:18-18](), [hexstrike_server.py:42-42](), [hexstrike_server.py:25-25]()

### Diagram 2: Visual & Theme Management
This diagram shows how the system maintains visual consistency across the two-script architecture.

```mermaid
graph LR
    subgraph "Server Styling"
        MVE["class ModernVisualEngine"]
        MVE_C["MVE.COLORS"]
    end

    subgraph "Client Styling"
        HSC["class HexStrikeColors"]
        CF["class ColoredFormatter"]
    end

    MVE_C -- "Shared Color Logic" --> HSC
    HSC --> CF
    CF -- "Applies to" --> Logger["logging.getLogger()"]
```
**Sources:** [hexstrike_server.py:105-109](), [hexstrike_mcp.py:31-32](), [hexstrike_mcp.py:97-98]()

---

## Implementation Glossary Table

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| **API_PORT** | `hexstrike_server.py:98` | The port the Flask server listens on (default: 8888). |
| **FastMCP** | `hexstrike_mcp.py:29` | The core class used to instantiate the MCP server. |
| **HexStrikeClient** | `hexstrike_mcp.py:147` | The main class in the MCP script that handles HTTP sessions to the server. |
| **ModernVisualEngine** | `hexstrike_server.py:105` | Handles all terminal UI elements and "Hacker Red" branding. |
| **alwaysAllow** | `hexstrike-ai-mcp.json:12` | A configuration array in the MCP settings to permit autonomous execution without user prompts. |
| **hexstrike.log** | `hexstrike_server.py:79` | The default log file generated by the server for debugging. |
| **safe_post** | `hexstrike_mcp.py` | A wrapper method in `HexStrikeClient` that ensures robust communication with the server API. |

**Sources:** `hexstrike_server.py`, `hexstrike_mcp.py`, `hexstrike-ai-mcp.json`

---

## Domain Concepts

### Tool Arsenal
The collection of 150+ external binaries (e.g., `nmap`, `sqlmap`, `nuclei`) that HexStrike orchestrates. These are not part of the Python code but are called as subprocesses [requirements.txt:42-76]().

### Browser Agent
A subsystem requiring `selenium` and `chromium-browser` used for automating web interactions that simple HTTP requests cannot handle [requirements.txt:18-22](), [README.md:178-186]().

### Attack Chain Discovery
The process where the AI identifies a sequence of vulnerabilities (e.g., Recon -> Exploit -> Pivot) to achieve an objective [README.md:70-70]().

**Sources:** `requirements.txt`, `README.md`