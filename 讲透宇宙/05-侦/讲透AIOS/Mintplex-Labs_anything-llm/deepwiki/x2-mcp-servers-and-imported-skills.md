<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · extra page MCP Servers and Imported Skills · fetched 2026-11-16 -->

# MCP Servers and Imported Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/media/agents/mcp-logo.svg](frontend/src/media/agents/mcp-logo.svg)
- [frontend/src/models/experimental/agentPlugins.js](frontend/src/models/experimental/agentPlugins.js)
- [frontend/src/models/mcpServers.js](frontend/src/models/mcpServers.js)
- [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx](frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx)
- [frontend/src/pages/Admin/Agents/Imported/SkillList/index.jsx](frontend/src/pages/Admin/Agents/Imported/SkillList/index.jsx)
- [frontend/src/pages/Admin/Agents/Imported/formatSkillName.js](frontend/src/pages/Admin/Agents/Imported/formatSkillName.js)
- [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx](frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx)
- [frontend/src/pages/Admin/Agents/MCPServers/index.jsx](frontend/src/pages/Admin/Agents/MCPServers/index.jsx)
- [server/__tests__/utils/MCP/hypervisor.test.js](server/__tests__/utils/MCP/hypervisor.test.js)
- [server/__tests__/utils/agents/imported.test.js](server/__tests__/utils/agents/imported.test.js)
- [server/endpoints/experimental/imported-agent-plugins.js](server/endpoints/experimental/imported-agent-plugins.js)
- [server/endpoints/mcpServers.js](server/endpoints/mcpServers.js)
- [server/utils/MCP/hypervisor/index.js](server/utils/MCP/hypervisor/index.js)
- [server/utils/MCP/index.js](server/utils/MCP/index.js)
- [server/utils/agents/imported.js](server/utils/agents/imported.js)

</details>



This page details the integration of Model Context Protocol (MCP) servers and community-imported agent plugins within AnythingLLM. It covers the `MCPHypervisor` responsible for managing MCP servers, the UI for configuring these servers, and the `ImportedPlugin` class that handles agent plugins loaded from local storage.

## MCP Hypervisor

The `MCPHypervisor` class [server/utils/MCP/hypervisor/index.js:35-553]() is a singleton responsible for managing MCP servers. It handles booting, stopping, and reloading MCP servers based on definitions stored in a JSON file. The hypervisor acts as the central point for AnythingLLM to interact with external MCP services.

### Configuration File Management

The `MCPHypervisor` manages a configuration file, `anythingllm_mcp_servers.json`, located in the `storage/plugins` directory [server/utils/MCP/hypervisor/index.js:67-78](). If this file does not exist, the hypervisor creates it with a blank `mcpServers` object [server/utils/MCP/hypervisor/index.js:80-85]().

The `mcpServerConfigs` getter [server/utils/MCP/hypervisor/index.js:100-109]() reads and parses this JSON file to retrieve the defined MCP server configurations.

### Server Lifecycle

The `MCPHypervisor` provides methods for managing the lifecycle of MCP servers:
*   `bootMCPServers()`: Initializes and starts all configured MCP servers [server/utils/MCP/hypervisor/index.js:200-200](). It iterates through the `mcpServerConfigs` and attempts to boot each server.
*   `stopMCPServers()`: Stops all currently running MCP servers [server/utils/MCP/hypervisor/index.js:300-300]().
*   `reloadMCPServers()`: Stops all servers, reloads the configuration, and then boots them again [server/utils/MCP/hypervisor/index.js:310-310]().
*   `toggleServerStatus(name)`: Starts or stops a specific MCP server by name [server/utils/MCP/hypervisor/index.js:320-320]().
*   `deleteServer(name)`: Removes an MCP server from the configuration file and stops it if running [server/utils/MCP/hypervisor/index.js:340-340]().

### MCP Server Definition and Connection

MCP servers can be defined with different transport types:
*   `stdio`: Connects to a child process via standard I/O [server/utils/MCP/hypervisor/index.js:230-230]().
*   `sse` (Server-Sent Events): Connects to an HTTP endpoint for event streaming [server/utils/MCP/hypervisor/index.js:250-250]().
*   `streamable` (Streamable HTTP): Connects to an HTTP endpoint for streamable requests [server/utils/MCP/hypervisor/index.js:270-270]().

The `bootMCPServers` method determines the transport type based on the server configuration and initializes the appropriate `Client` from the `@modelcontextprotocol/sdk` [server/utils/MCP/hypervisor/index.js:220-280]().

### Tool Suppression

The hypervisor allows for suppressing specific tools exposed by an MCP server. The `updateSuppressedTools` method [server/utils/MCP/hypervisor/index.js:140-181]() modifies the `anythingllm.suppressedTools` array within a server's configuration in `anythingllm_mcp_servers.json`. This allows administrators to selectively enable or disable tools from an MCP server.

### MCP Compatibility Layer

The `MCPCompatibilityLayer` class [server/utils/MCP/index.js:3-10]() extends `MCPHypervisor` and provides methods to integrate MCP servers as agent plugins.
The `activeMCPServers()` method [server/utils/MCP/index.js:17-20]() boots all MCP servers and returns their names in the format `@@mcp_{name}` for use as agent plugins.
The `convertServerToolsToPlugins(name, _aibitat)` method [server/utils/MCP/index.js:28-127]() takes an MCP server name, lists its available tools using `mcp.listTools()`, filters out suppressed tools, and converts each active tool into an AnythingLLM agent plugin. Each plugin includes a `handler` function that calls the corresponding MCP tool via `currentMcp.callTool()` [server/utils/MCP/index.js:94-97]().

```mermaid
graph TD
    A[AnythingLLM Server] --> B{MCPCompatibilityLayer};
    B --> C[MCPHypervisor Singleton];
    C -- Reads/Writes --> D[storage/plugins/anythingllm_mcp_servers.json];

    subgraph MCP Server Management
        C -- "bootMCPServers()" --> E{MCP Server Config};
        E -- "type: stdio" --> F[StdioClientTransport];
        E -- "type: sse" --> G[SSEClientTransport];
        E -- "type: streamable" --> H[StreamableHTTPClientTransport];
        F & G & H --> I[MCP Client SDK];
        I -- "listTools(), callTool()" --> J[External MCP Server];
    end

    subgraph Agent Plugin Integration
        B -- "activeMCPServers()" --> K[List of active MCP servers];
        B -- "convertServerToolsToPlugins(name, aibitat)" --> L[MCP Server Tools];
        L -- Filter suppressed tools --> M[Enabled MCP Tools];
        M -- Convert to --> N[AnythingLLM Agent Plugins];
        N -- "handler()" --> I;
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#fcf,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: MCP Hypervisor and Agent Plugin Integration**
Sources:
*   [server/utils/MCP/hypervisor/index.js:35-553]()
*   [server/utils/MCP/hypervisor/index.js:67-78]()
*   [server/utils/MCP/hypervisor/index.js:80-85]()
*   [server/utils/MCP/hypervisor/index.js:100-109]()
*   [server/utils/MCP/hypervisor/index.js:140-181]()
*   [server/utils/MCP/hypervisor/index.js:200-200]()
*   [server/utils/MCP/hypervisor/index.js:220-280]()
*   [server/utils/MCP/hypervisor/index.js:230-230]()
*   [server/utils/MCP/hypervisor/index.js:250-250]()
*   [server/utils/MCP/hypervisor/index.js:270-270]()
*   [server/utils/MCP/hypervisor/index.js:300-300]()
*   [server/utils/MCP/hypervisor/index.js:310-310]()
*   [server/utils/MCP/hypervisor/index.js:320-320]()
*   [server/utils/MCP/hypervisor/index.js:340-340]()
*   [server/utils/MCP/index.js:3-10]()
*   [server/utils/MCP/index.js:17-20]()
*   [server/utils/MCP/index.js:28-127]()
*   [server/utils/MCP/index.js:94-97]()

## MCP Server Configuration UI

The frontend provides an interface for managing MCP servers.
The `MCPServers` model [frontend/src/models/mcpServers.js:4-95]() handles API calls to the backend for MCP server management.

### Listing and Refreshing Servers

The `MCPServerHeader` component [frontend/src/pages/Admin/Agents/MCPServers/index.jsx:10-86]() fetches and displays the list of configured MCP servers using `MCPServers.listServers()` [frontend/src/pages/Admin/Agents/MCPServers/index.jsx:20-20](). It also provides a "Refresh" button that calls `MCPServers.forceReload()` [frontend/src/pages/Admin/Agents/MCPServers/index.jsx:35-35]() to restart all MCP servers and reload their tools.

The `MCPServersList` component [frontend/src/pages/Admin/Agents/MCPServers/index.jsx:89-147]() renders each MCP server as an `MCPServerItem` [frontend/src/pages/Admin/Agents/MCPServers/index.jsx:132-138]().

### Server Details and Actions

The `ServerPanel` component [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx:107-159]() displays detailed information about a selected MCP server, including its startup command and status.
It also includes a `ManageServerMenu` [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx:10-104]() with options to:
*   **Toggle Server**: Calls `MCPServers.toggleServer(server.name)` [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx:42-42]() to start or stop the server.
*   **Delete Server**: Calls `MCPServers.deleteServer(server.name)` [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx:23-23]() to remove the server from the configuration.

### Tool Management

Within the `ServerPanel`, the `RenderServerTools` component [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx:209-314]() lists all tools exposed by the MCP server. Each tool has a toggle switch that calls `MCPServers.toggleTool(serverName, tool.name, enabled)` [frontend/src/models/mcpServers.js:82-82]() to enable or disable (suppress) it.

```mermaid
graph TD
    A[Admin UI: Agents Page] --> B[MCPServerHeader];
    B -- "useEffect: fetchMCPServers()" --> C[MCPServers.listServers()];
    B -- "refreshMCPServers()" --> D[MCPServers.forceReload()];

    C & D -- API Call --> E[GET /mcp-servers/list];
    D -- API Call --> F[GET /mcp-servers/force-reload];

    E & F --> G[MCPCompatibilityLayer.servers()];
    G --> H[MCPCompatibilityLayer.bootMCPServers()];
    H --> I[MCPHypervisor];

    B --> J[MCPServersList];
    J -- "handleClick(server)" --> K[ServerPanel];

    K --> L[ManageServerMenu];
    L -- "handleToggleServer()" --> M[MCPServers.toggleServer(name)];
    L -- "deleteServer()" --> N[MCPServers.deleteServer(name)];

    K --> O[RenderServerTools];
    O -- "onToggleTool(serverName, toolName, enabled)" --> P[MCPServers.toggleTool(serverName, toolName, enabled)];

    M & N & P -- API Call --> Q[POST /mcp-servers/toggle];
    M & N & P -- API Call --> R[POST /mcp-servers/delete];
    M & N & P -- API Call --> S[POST /mcp-servers/toggle-tool];

    Q & R & S --> T[MCPCompatibilityLayer];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#bbf,stroke:#333,stroke-width:2px
    style P fill:#ccf,stroke:#333,stroke-width:2px
    style Q fill:#ccf,stroke:#333,stroke-width:2px
    style R fill:#ccf,stroke:#333,stroke-width:2px
    style S fill:#ccf,stroke:#333,stroke-width:2px
    style T fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: MCP Server UI Interaction Flow**
Sources:
*   [frontend/src/models/mcpServers.js:4-95]()
*   [frontend/src/models/mcpServers.js:82-82]()
*   [frontend/src/pages/Admin/Agents/MCPServers/index.jsx:10-86]()
*   [frontend/src/pages/Admin/Agents/MCPServers/index.jsx:20-20]()
*   [frontend/src/pages/Admin/Agents/MCPServers/index.jsx:35-35]()
*   [frontend/src/pages/Admin/Agents/MCPServers/index.jsx:89-147]()
*   [frontend/src/pages/Admin/Agents/MCPServers/index.jsx:132-138]()
*   [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx:10-104]()
*   [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx:23-23]()
*   [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx:42-42]()
*   [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx:107-159]()
*   [frontend/src/pages/Admin/Agents/MCPServers/ServerPanel.jsx:209-314]()

## Imported Agent Skills

AnythingLLM supports importing agent skills (plugins) from the Community Hub or local storage. These skills are managed by the `ImportedPlugin` class [server/utils/agents/imported.js:12-365]().

### Plugin Storage and Loading

Imported plugins are stored in the `storage/plugins/agent-skills` directory [server/utils/agents/imported.js:6-9](). Each plugin resides in its own subdirectory, identified by its `hubId`, and contains a `plugin.json` configuration file and a `handler.js` file [server/utils/agents/imported.js:18-19]().

The `ImportedPlugin.loadPluginByHubId(hubId)` static method [server/utils/agents/imported.js:35-44]() loads a specific plugin by reading its `plugin.json` and dynamically requiring its `handler.js`.
`ImportedPlugin.activeImportedPlugins()` [server/utils/agents/imported.js:66-80]() scans the `agent-skills` directory and returns a list of active plugin names (those with `active: true` in their `plugin.json`).

### Plugin Structure and Execution

An `ImportedPlugin` instance wraps the loaded configuration and handler. The `handler.js` file typically exports a `runtime` object containing the actual skill logic.
When an agent uses an imported skill, the `plugin()` method of `ImportedPlugin` is called, which then sets up the skill's functions with the `aibitat` instance. The `handler` function within the plugin's setup is responsible for executing the skill's logic.

### Tool Approval for Imported Skills

Imported skills can include a `requestToolApproval` function [server/utils/agents/imported.js:178-194]() to prompt the user for approval before performing potentially destructive actions. This function is bound to the `aibitat` instance and the skill's `hubId` to prevent spoofing. If no approval channel exists (e.g., in scheduled jobs), it automatically resolves as approved.

### Frontend Management of Imported Skills

The frontend provides an interface for managing imported skills:
*   **SkillList**: The `ImportedSkillList` component [frontend/src/pages/Admin/Agents/Imported/SkillList/index.jsx:4-61]() displays a list of all imported skills.
*   **Skill Configuration**: The `ImportedSkillConfig` component [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:35-189]() allows users to view and modify the configuration of a selected imported skill.
    *   It displays the skill's name (formatted by `formatSkillName` [frontend/src/pages/Admin/Agents/Imported/formatSkillName.js:35-39]()), description, and author.
    *   A `Toggle` component [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:122-125]() allows activating or deactivating the skill by calling `System.experimentalFeatures.agentPlugins.updatePluginConfig()` [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:52-54]().
    *   If the skill has `setup_args` defined in its `plugin.json`, the UI dynamically generates input fields for these arguments [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:146-170](). Changes are saved via `System.experimentalFeatures.agentPlugins.updatePluginConfig()` [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:89-91]().
    *   The `ManageSkillMenu` [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:192-251]() provides an option to delete a skill using `System.experimentalFeatures.agentPlugins.deletePlugin()` [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:203-205]().

Sources:
*   [frontend/src/pages/Admin/Agents/Imported/formatSkillName.js:35-39]()
*   [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:35-189]()
*   [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:52-54]()
*   [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:89-91]()
*   [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:122-125]()
*   [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:146-170]()
*   [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:192-251]()
*   [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:203-205]()
*   [frontend/src/pages/Admin/Agents/Imported/SkillList/index.jsx:4-61]()
*   [server/utils/agents/imported.js:6-9]()
*   [server/utils/agents/imported.js:12-365]()
*   [server/utils/agents/imported.js:18-19]()
*   [server/utils/agents/imported.js:35-44]()
*   [server/utils/agents/imported.js:66-80]()
*   [server/utils/agents/imported.js:178-194]()

---

