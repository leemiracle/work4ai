<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 13 MCP Server · fetched 2026-11-12 -->

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/mcp_server/__init__.py](financetoolkit/mcp_server/__init__.py)
- [financetoolkit/mcp_server/__main__.py](financetoolkit/mcp_server/__main__.py)
- [financetoolkit/mcp_server/coercion_model.py](financetoolkit/mcp_server/coercion_model.py)
- [financetoolkit/mcp_server/config.yaml](financetoolkit/mcp_server/config.yaml)
- [financetoolkit/mcp_server/formatting_model.py](financetoolkit/mcp_server/formatting_model.py)
- [financetoolkit/mcp_server/mcp_controller.py](financetoolkit/mcp_server/mcp_controller.py)
- [financetoolkit/mcp_server/mcpb/.mcpbignore](financetoolkit/mcp_server/mcpb/.mcpbignore)
- [financetoolkit/mcp_server/mcpb/LICENSE](financetoolkit/mcp_server/mcpb/LICENSE)
- [financetoolkit/mcp_server/mcpb/README.md](financetoolkit/mcp_server/mcpb/README.md)
- [financetoolkit/mcp_server/mcpb/build-mcpb.sh](financetoolkit/mcp_server/mcpb/build-mcpb.sh)
- [financetoolkit/mcp_server/mcpb/finance_toolkit_icon.png](financetoolkit/mcp_server/mcpb/finance_toolkit_icon.png)
- [financetoolkit/mcp_server/mcpb/manifest.json](financetoolkit/mcp_server/mcpb/manifest.json)
- [financetoolkit/mcp_server/mcpb/pyproject.toml](financetoolkit/mcp_server/mcpb/pyproject.toml)
- [financetoolkit/mcp_server/provider_model.py](financetoolkit/mcp_server/provider_model.py)
- [financetoolkit/mcp_server/registry_controller.py](financetoolkit/mcp_server/registry_controller.py)
- [financetoolkit/mcp_server/setup_model.py](financetoolkit/mcp_server/setup_model.py)
- [financetoolkit/mcp_server/tools_model.py](financetoolkit/mcp_server/tools_model.py)
- [server.json](server.json)

</details>



The **Model Context Protocol (MCP)** server for FinanceToolkit exposes over 500 financial methods to AI agents such as Claude Desktop, Cursor, and VS Code. It serves as a bridge between Natural Language (LLM prompts) and the library's high-level controllers, enabling agents to perform complex financial analysis, fetch historical data, and calculate technical indicators through a standardized interface [financetoolkit/mcp_server/mcpb/manifest.json:6-7]().

The server uses a **Router Pattern** to consolidate the vast number of available methods into 22 categorical "master tools" [financetoolkit/mcp_server/registry_controller.py:4-7](). This prevents overwhelming the LLM's context window while maintaining access to the full depth of the toolkit.

### Bridge: Natural Language to Code Entity Space

The following diagram illustrates how a user's natural language request is routed through the MCP server components to reach the underlying FinanceToolkit logic.

**Request Flow: From Prompt to Python**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'Calculate AAPL profitability'"]
    end

    subgraph "MCP Server Layer"
        MCP["FastMCP Server Instance"]
        TR["ToolRegistry (Router)"]
        TP["ToolkitProvider"]
    end

    subgraph "Code Entity Space (FinanceToolkit)"
        TC["Toolkit Controller"]
        RM["Ratios Module (Profitability)"]
        DA["Data Pipeline (FMP/Yahoo)"]
    end

    User -->|"Tool Call: profitability(indicator='get_return_on_equity') ID: 13.1"| MCP
    MCP -->|"dispatch()"| TR
    TR -->|"call_method()"| TP
    TP -->|"initialize / get_ratios"| TC
    TC -->|"calculate"| RM
    RM -->|"fetch data"| DA
```
Sources: [financetoolkit/mcp_server/mcp_controller.py:102-178](), [financetoolkit/mcp_server/registry_controller.py:3-7](), [financetoolkit/mcp_server/provider_model.py:111-156]().

---

### Core Components

The MCP implementation is divided into several specialized controllers and models that manage the lifecycle of a tool request:

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `FastMCP` | The core server instance managing transport (stdio/SSE). | [financetoolkit/mcp_server/mcp_controller.py:145-149]() |
| `ToolRegistry` | Dynamically registers tools and routes categorical calls to specific methods. | [financetoolkit/mcp_server/registry_controller.py:38-166]() |
| `ToolkitProvider` | A stateless provider that instantiates `Toolkit` objects and handles API keys. | [financetoolkit/mcp_server/provider_model.py:45-108]() |
| `UtilityToolRegistry` | Manages discovery tools like `search_metrics` and `search_instruments`. | [financetoolkit/mcp_server/tools_model.py:38-87]() |
| `ControllerInspector` | Reflects on toolkit classes to extract method signatures for tool definitions. | [financetoolkit/mcp_server/inspection_controller.py]() |

**Tool Mapping Logic**
The server maps logical names to fully-qualified class paths to facilitate dynamic loading of modules like `ratios`, `technicals`, and `economics` [financetoolkit/mcp_server/config.yaml:54-65]().

---

### Data Handling and Formatting

Because LLMs work best with structured text, the MCP server includes a specialized formatting layer. The `format_result` function converts complex `pandas.DataFrame` and `MultiIndex` objects into flat, JSON-serializable records [financetoolkit/mcp_server/formatting_model.py:155-172]().

**Entity Mapping: Data Transformation**
```mermaid
graph LR
    subgraph "Internal Data Representation"
        DF["pd.DataFrame (MultiIndex)"]
        PS["pd.Series"]
    end

    subgraph "Formatting Logic (formatting_model.py)"
        CL["_clean() - Type Coercion"]
        RC["_df_to_records() - Flattening"]
    end

    subgraph "LLM Output"
        JSON["JSON String (Records)"]
    end

    DF --> RC
    PS --> RC
    RC --> CL
    CL --> JSON
```
Sources: [financetoolkit/mcp_server/formatting_model.py:25-43](), [financetoolkit/mcp_server/formatting_model.py:68-84]().

---

### Child Pages

For detailed technical implementation, architecture diagrams, and setup guides, refer to the following child pages:

*   **[MCP Server Architecture](#13.1)**
    Covers the `FastMCP` integration, the dynamic registration pipeline, the coercion model for string-to-Python type conversion, and the categorical routing logic for the 22 master tools.
*   **[MCP Authentication and Client Setup](#13.2)**
    Details the setup wizard for Claude and VS Code, the `mcpb` bundle distribution format, and the OAuth 2.1 / API key resolution logic for both local and hosted deployments.

---

### Configuration and Discovery

The server is highly configurable via `config.yaml`, which defines which methods to skip (e.g., internal helpers like `collect_all_ratios`) and which parameters to handle at the wrapper level (e.g., `tickers`, `start_date`) [financetoolkit/mcp_server/config.yaml:80-128]().

Users can discover available capabilities using built-in utility tools:
*   `list_categories`: Shows high-level modules (e.g., `ratios`, `risk`) [financetoolkit/mcp_server/tools_model.py:129-150]().
*   `search_metrics`: Performs fuzzy keyword searches across all 500+ tools [financetoolkit/mcp_server/tools_model.py:202-230]().
*   `search_instruments`: Resolves names or ISINs to ticker symbols [financetoolkit/mcp_server/tools_model.py:232-262]().

Sources: [financetoolkit/mcp_server/config.yaml:19-25](), [financetoolkit/mcp_server/tools_model.py:1-16]().

---

