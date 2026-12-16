<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 13 MCP Server · fetched 2026-11-19 -->

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The **Model Context Protocol (MCP)** server integration allows external AI agents and LLMs to interact directly with the Presenton engine. By exposing the core presentation generation and editing capabilities as standardized tools, Presenton can be used as a backend for autonomous agents that create, modify, and export professional presentations via a unified interface.

### Overview

Presenton implements an MCP server using the `fastmcp` framework, which bridges the existing FastAPI REST endpoints into the MCP tool space. This allows any MCP-compatible client (such as Claude Desktop or other agentic frameworks) to "call" Presenton functions as if they were native tools.

The MCP server runs as a separate process alongside the main backend and frontend services. It consumes an OpenAPI specification of the Presenton API to dynamically generate tool definitions, specifically referencing the structure defined in `openai_spec.json`.

### High-Level Architecture

The integration relies on a three-tier communication model:
1.  **MCP Client**: An external agent (e.g., Anthropic Claude) that sends tool execution requests.
2.  **MCP Server**: The `mcp_server.py` process which hosts the `FastMCP` instance.
3.  **API Backend**: The core FastAPI service that executes the actual business logic.

#### System Connectivity Diagram
The following diagram illustrates how the MCP server bridges the Natural Language Space (Agent) to the Code Entity Space (FastAPI Services).

**MCP Integration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Agent / LLM"]
        UserPrompt["'Create a slide about AI'"]
    end

    subgraph "MCP Bridge"
        MCPServer["mcp_server.py (FastMCP)"]
        OpenApiSpec["openai_spec.json"]
    end

    subgraph "Code Entity Space"
        FastAPI["PRESENTATION_ROUTER"]
        DB["sql_engine (AsyncEngine)"]
        Generator["PptxPresentationCreator"]
    end

    UserPrompt --> Agent
    Agent -- "Tool Call" --> MCPServer
    OpenApiSpec -- "Defines Tools" --> MCPServer
    MCPServer -- "HTTP Request" --> FastAPI
    FastAPI --> DB
    FastAPI --> Generator
```
Sources: [.github/workflows/test-all.yml:48-48](), [servers/fastapi/openai_spec.json:1-7]()

### MCP Server Components

| Component | Description | File Reference |
| :--- | :--- | :--- |
| **OpenAPI Spec** | A JSON definition of the Presenton API used to auto-generate tools, including the `generate_presentation` operation. | [servers/fastapi/openai_spec.json:12-12]() |
| **MCP Framework** | Uses `fastmcp` to register tools and handle the JSON-RPC communication layer. | [.github/workflows/test-all.yml:48-48]() |
| **Python Runtime** | The server is built as part of the FastAPI environment using Python 3.11. | [.github/workflows/test-all.yml:26-26]() |
| **Dependencies** | Includes core AI libraries like `anthropic`, `google-genai`, and `openai`. | [.github/workflows/test-all.yml:48-48]() |

For details on the bridging logic and fastmcp configuration, see **[MCP Architecture](#13.1)**.

### Tool Workflow

The MCP server exposes various "tools" that correspond to Presenton's internal services. When an agent requests a presentation, the MCP server facilitates a stateful workflow:
1.  **Discovery**: The agent queries available templates via the `templates_list` operation.
2.  **Generation**: The agent triggers `generate_presentation` with parameters like `n_slides` and `export_as`.
3.  **Export**: The agent receives a `PresentationPathAndEditPath` containing the final file location.

#### Code-to-Tool Mapping
This diagram maps the internal Python services to the tools exposed to the MCP client.

**Tool Mapping Architecture**
```mermaid
graph LR
    subgraph "MCP Interface"
        T1["generate_presentation"]
        T2["templates_list"]
    end

    subgraph "FastAPI Backend"
        direction TB
        R1["/api/v1/ppt/presentation/generate"]
        R2["/api/v1/ppt/template-management/summary"]
    end

    T1 --> R1
    T2 --> R2
```
Sources: [servers/fastapi/openai_spec.json:8-12](), [servers/fastapi/openai_spec.json:47-52]()

For a complete list of available tools and orchestration examples, see **[MCP Tools & Workflow](#13.2)**.

### Deployment and Orchestration

The MCP server is part of the broader Presenton ecosystem and relies on the shared infrastructure for data persistence and configuration.

*   **Database Connectivity**: The server shares the `DATABASE_URL` used by the main FastAPI application to ensure data consistency.
*   **Environment Handling**: Configuration is managed via environment variables such as `APP_DATA_DIRECTORY` and `TEMP_DIRECTORY`.
*   **Build Process**: The MCP server environment is validated during the CI process, ensuring all dependencies like `fastmcp` and `dirtyjson` are available.

Sources: [.github/workflows/test-all.yml:41-58]()

---

