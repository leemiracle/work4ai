<!-- source: DeepWiki mcp.deepwiki.com · repo eyaltoledano/claude-task-master · page 5 MCP Server · fetched 2026-11-19 -->

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/mcp.json](.cursor/mcp.json)
- [mcp-server/server.js](mcp-server/server.js)
- [mcp-server/src/index.js](mcp-server/src/index.js)
- [mcp-server/src/logger.js](mcp-server/src/logger.js)
- [mcp-server/src/tools/utils.js](mcp-server/src/tools/utils.js)

</details>



The MCP Server provides a Model Context Protocol implementation that exposes Task Master functionality as structured tools for AI IDE clients. It serves as a bridge between AI development environments (Claude Code, Cursor, Windsurf, VS Code, etc.) and the core business logic, allowing AI agents to manage tasks, parse requirements, and analyze complexity directly within the developer's workflow.

For detailed tool specifications and parameters, see [MCP Tools Reference](#5.1). For client-side integration patterns, see [IDE Integration](#5.3). For context optimization strategies, see [Tool Loading and Optimization](#5.4).

---

## Architecture Overview

The MCP Server is implemented using the `FastMCP` library and provides a suite of tools organized into functional categories. The system follows a layered architecture that separates protocol concerns from business logic, enabling code reuse between the CLI and MCP server.

### MCP Server Entry Points

```mermaid
graph TB
    subgraph "Entry Points"
        ServerJS["mcp-server/server.js<br/>Executable script"]
        IndexJS["mcp-server/src/index.js<br/>TaskMasterMCPServer class"]
    end
    
    subgraph "Server Implementation"
        FastMCP["FastMCP Instance<br/>fastmcp library"]
        
        subgraph "Tool Layer"
            ToolsDir["mcp-server/src/tools/index.js<br/>Tool registration logic"]
            ToolUtils["mcp-server/src/tools/utils.js<br/>getProjectRoot, getTagInfo,<br/>processMCPResponseData"]
        end
        
        subgraph "Core Integration"
            ProviderReg["ProviderRegistry<br/>src/provider-registry/index.js"]
            MCPProvider["MCPProvider<br/>mcp-server/src/providers/mcp-provider.js"]
            TmCore["tm-core logic<br/>Shared business logic"]
        end
    end
    
    ServerJS --> IndexJS
    IndexJS --> FastMCP
    IndexJS --> ToolsDir
    IndexJS --> ProviderReg
    ToolsDir --> ToolUtils
    ProviderReg --> MCPProvider
    IndexJS --> TmCore
```

**Sources:**
- [mcp-server/server.js:1-39]() - Server entry point and environment setup
- [mcp-server/src/index.js:29-59]() - `TaskMasterMCPServer` class definition
- [mcp-server/src/index.js:149-155]() - Registration of `MCPProvider` with `ProviderRegistry`
- [mcp-server/src/tools/index.js:1-15]() - Tool registration exports

### Execution Flow

The server initializes by configuring the tool mode (core, standard, or all) and registering the corresponding tools with the `FastMCP` instance. Upon connection, it registers an `MCPProvider` which allows the server to leverage the client's AI sampling capabilities if supported.

**Sources:**
- [mcp-server/src/index.js:64-99]() - `init()` method and tool registration
- [mcp-server/src/index.js:132-173]() - `registerRemoteProvider()` logic

---

## Project Root Detection

The MCP server implements a sophisticated multi-source project root detection system in `mcp-server/src/tools/utils.js` to ensure consistent operation across different IDE environments and terminal contexts.

### Project Root Resolution Precedence

```mermaid
graph TD
    Start["Request Project Root"] --> Env["1. TASK_MASTER_PROJECT_ROOT<br/>Env Var Override"]
    Env -- "Not Set" --> Args["2. Explicit Argument<br/>projectRoot in tool call"]
    Args -- "Not Provided" --> Session["3. MCP Session Roots<br/>session.roots[0].uri"]
    Session -- "Not Found" --> Cached["4. Last Known Root<br/>lastFoundProjectRoot"]
    Cached -- "Not Cached" --> Markers["5. Current Directory<br/>Check for .taskmaster or .git"]
    Markers -- "No Markers" --> Fallback["6. process.cwd()<br/>With Warning"]

    Env -- "Found" --> Normalize["Normalize Path"]
    Args -- "Found" --> Normalize
    Session -- "Found" --> Normalize
    Cached -- "Found" --> Normalize
    Markers -- "Found" --> Normalize
    Fallback --> Normalize
    
    Normalize --> Final["Absolute Path"]
```

**Sources:**
- [mcp-server/src/tools/utils.js:107-167]() - `getProjectRoot` precedence logic
- [mcp-server/src/tools/utils.js:175-276]() - `getProjectRootFromSession` implementation
- [mcp-server/src/tools/utils.js:15-18]() - Import of `PROJECT_MARKERS` and `lastFoundProjectRoot`

---

## Tool Loading and Context Optimization

To manage the context window of AI models effectively, the server supports different loading modes. This prevents "context bloat" by only exposing necessary tools.

| Mode | Description | Key Tools Included |
| :--- | :--- | :--- |
| **Core** | Essential task viewing and status updates | `get_tasks`, `set_status`, `next_task` |
| **Standard** | Common development workflow tools | Core + `add_task`, `update_task`, `analyze_complexity` |
| **All** | Full feature set | Standard + `parse_prd`, `research`, `tags`, etc. |

The `TASK_MASTER_TOOLS` environment variable controls this behavior. Additionally, the server supports **deferred loading**, allowing tools to be discovered dynamically.

For details, see [Tool Loading and Optimization](#5.4).

**Sources:**
- [mcp-server/src/index.js:67-75]() - Tool mode initialization
- [mcp-server/src/tools/index.js:12-15]() - Tool registration function

---

## Request Processing and Response Formatting

The server standardizes how data is returned to AI agents to ensure brevity and relevance.

### Response Data Processing
The `processMCPResponseData` utility automatically strips verbose fields like `details` and `testStrategy` from task objects unless explicitly requested. This optimization significantly reduces token consumption in long conversations.

### Metadata Injection
Every successful response is wrapped with metadata including:
- **Version**: Current server version from `package.json`.
- **Tag Info**: The currently active tag and a list of available tags in the project.

**Sources:**
- [mcp-server/src/tools/utils.js:29-41]() - `getVersionInfo` implementation
- [mcp-server/src/tools/utils.js:49-99]() - `getTagInfo` implementation
- [mcp-server/src/tools/utils.js:286-325]() - `handleApiResult` for metadata injection

---

## Configuration and IDE Integration

The MCP server is typically configured via an `mcp.json` file (e.g., in `.cursor/mcp.json`) or via environment variables.

### Example Configuration
```json
{
  "mcpServers": {
    "task-master-ai": {
      "command": "node",
      "args": ["./dist/mcp-server.js"],
      "env": {
        "ANTHROPIC_API_KEY": "...",
        "TASK_MASTER_TOOLS": "standard"
      }
    }
  }
}
```

For detailed setup instructions for specific IDEs like Cursor, Windsurf, and VS Code, see [IDE Integration](#5.3). For comprehensive environment variable and configuration options, see [MCP Server Configuration](#5.2).

**Sources:**
- [.cursor/mcp.json:1-21]() - Example MCP server configuration
- [mcp-server/src/index.js:17-20]() - Environment variable loading via `dotenv`

---

