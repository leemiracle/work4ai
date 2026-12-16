<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · extra page MCP Servers and Imported Skills · fetched 2026-11-19 -->

# MCP Servers and Imported Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/models/experimental/agentPlugins.js](frontend/src/models/experimental/agentPlugins.js)
- [frontend/src/pages/Admin/Agents/GenericSkillPanel/index.jsx](frontend/src/pages/Admin/Agents/GenericSkillPanel/index.jsx)
- [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx](frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx)
- [frontend/src/pages/Admin/Agents/Imported/SkillList/index.jsx](frontend/src/pages/Admin/Agents/Imported/SkillList/index.jsx)
- [frontend/src/pages/Admin/Agents/Imported/formatSkillName.js](frontend/src/pages/Admin/Agents/Imported/formatSkillName.js)
- [frontend/src/pages/Admin/Agents/SQLConnectorSelection/DBConnection.jsx](frontend/src/pages/Admin/Agents/SQLConnectorSelection/DBConnection.jsx)
- [frontend/src/pages/Admin/Agents/SQLConnectorSelection/index.jsx](frontend/src/pages/Admin/Agents/SQLConnectorSelection/index.jsx)
- [server/__tests__/endpoints/api/mcpServers.test.js](server/__tests__/endpoints/api/mcpServers.test.js)
- [server/__tests__/utils/MCP/identity.test.js](server/__tests__/utils/MCP/identity.test.js)
- [server/__tests__/utils/MCP/index.test.js](server/__tests__/utils/MCP/index.test.js)
- [server/__tests__/utils/agents/imported.test.js](server/__tests__/utils/agents/imported.test.js)
- [server/endpoints/api/embed/index.js](server/endpoints/api/embed/index.js)
- [server/endpoints/api/index.js](server/endpoints/api/index.js)
- [server/endpoints/api/mcpServers/index.js](server/endpoints/api/mcpServers/index.js)
- [server/endpoints/api/userManagement/index.js](server/endpoints/api/userManagement/index.js)
- [server/endpoints/experimental/imported-agent-plugins.js](server/endpoints/experimental/imported-agent-plugins.js)
- [server/models/temporaryAuthToken.js](server/models/temporaryAuthToken.js)
- [server/prisma/migrations/20241029203722_init/migration.sql](server/prisma/migrations/20241029203722_init/migration.sql)
- [server/swagger/index.js](server/swagger/index.js)
- [server/swagger/init.js](server/swagger/init.js)
- [server/swagger/utils.js](server/swagger/utils.js)
- [server/utils/MCP/hypervisor/index.js](server/utils/MCP/hypervisor/index.js)
- [server/utils/MCP/identity.js](server/utils/MCP/identity.js)
- [server/utils/MCP/index.js](server/utils/MCP/index.js)
- [server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/index.js](server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/index.js)
- [server/utils/agents/imported.js](server/utils/agents/imported.js)

</details>



## Purpose and scope

This page describes the MCP server manager and its agent-plugin compatibility layer, the available evidence about the MCP configuration API, and the local-storage lifecycle and frontend configuration of Community Hub–imported skills. MCP server definitions are stored as JSON; imported skills use a separate per-plugin directory containing configuration and a JavaScript handler. [server/utils/MCP/hypervisor/index.js:25-38]()[server/utils/agents/imported.js:6-23]()

Sources: [server/utils/MCP/hypervisor/index.js:25-38](), [server/utils/agents/imported.js:6-23]()

## MCP Hypervisor

`MCPHypervisor` manages MCP server definitions and connections. It is implemented as a singleton: its constructor returns the existing instance when present, initializes the configuration-file path, and logs initialization. Its documented responsibilities include booting, stopping, and reloading servers. The class warns that MCP servers may execute arbitrary code and that the user is responsible for the correctness, dependencies, and security of server definitions. [server/utils/MCP/hypervisor/index.js:25-39]()[server/utils/MCP/hypervisor/index.js:40-68]()

### Configuration file management

The hypervisor stores configuration in `plugins/anythingllm_mcp_servers.json`. In development, the path is resolved under the repository’s storage directory; otherwise it uses `STORAGE_DIR` when set, or a default storage directory. If the file does not exist, the hypervisor creates its parent directory and writes a JSON object with an empty `mcpServers` map. [server/utils/MCP/hypervisor/index.js:70-97]()

The `mcpServerConfigs` getter parses the file with `safeJsonParse`, using an empty `mcpServers` object as its fallback, and maps each entry to a `{ name, server }` pair. `writeMCPServerToConfig(name, server)` checks that the name is a non-empty string other than `__proto__`, that the definition is an object and not an array, and that it has a recognized server type before validating and writing it. It replaces an existing entry with the same name and returns `{ success, error }`. `removeMCPServerFromConfig(name)` deletes a configured entry and reports whether an entry was removed. [server/utils/MCP/hypervisor/index.js:103-116]()[server/utils/MCP/hypervisor/index.js:118-174]()

### Configuration and validation

The visible hypervisor code recognizes `stdio` and `http` as MCP server types in its `MCPServerTypes` typedef. The server definition is parsed to determine its type, then validated by type before it is persisted. The provided source excerpt does not include the implementations of `#parseServerType` or `#validateServerDefinitionByType`, so their detailed validation rules are not described here. [server/utils/MCP/hypervisor/index.js:21-23]()[server/utils/MCP/hypervisor/index.js:140-174]()

The `updateSuppressedTools(serverName, toolName, enabled)` method begins by reading the configuration and is documented as updating which tools are suppressed for a server. The exact mutation and persistence logic is outside the supplied excerpt. [server/utils/MCP/hypervisor/index.js:176-188]()

### MCP transport and server lifecycle

The hypervisor imports the MCP SDK client and transport classes for standard I/O, SSE, and Streamable HTTP. Its configuration and lifecycle logic therefore has the dependencies needed to connect through those transports. The supplied excerpt does not include the connection-creation or boot methods, so this page does not assert how each transport is selected or detail the start/stop/reload implementation. [server/utils/MCP/hypervisor/index.js:1-19]()

### MCP hypervisor and code-entity map

**Diagram: MCP configuration and transport dependencies**

Sources: [server/utils/MCP/hypervisor/index.js:1-19](), [server/utils/MCP/hypervisor/index.js:21-23](), [server/utils/MCP/hypervisor/index.js:40-68](), [server/utils/MCP/hypervisor/index.js:70-97]()

```mermaid
flowchart LR
    config["anythingllm_mcp_servers.json"] --> getter["MCPHypervisor.mcpServerConfigs"]
    getter --> manager["MCPHypervisor"]
    manager --> client["MCP SDK Client"]
    client --> stdio["StdioClientTransport"]
    client --> sse["SSEClientTransport"]
    client --> http["StreamableHTTPClientTransport"]
```

## MCP compatibility layer

`MCPCompatibilityLayer` extends `MCPHypervisor` and is itself a singleton. `activeMCPServers()` calls `bootMCPServers()` and returns the configured active server names as agent flow names in the `@@mcp_{name}` format. [server/utils/MCP/index.js:51-68]()

`convertServerToolsToPlugins(name, aibitat)` looks up the connected client in `this.mcps`; it returns `null` when the named server is not present. It resolves the MCP identity using `resolveMCPIdentity` and the server’s forwarded identity fields, then lists tools inside `withMCPIdentity`. Listing errors are logged and result in `null`; an empty tool list also returns `null`. [server/utils/MCP/index.js:70-94]()

Tool discovery uses `listAllMCPTools(mcp, _meta)`, which follows `nextCursor` until all pages have been collected. It tracks cursors and throws if a cursor repeats, avoiding an infinite pagination loop. `isMCPServerReachable(mcp)` treats a JSON-RPC `-32601` response to `ping` as reachable, because the server may be alive but not implement `ping`; other errors are rethrown. [server/utils/MCP/index.js:4-24]()[server/utils/MCP/index.js:26-49]()

After discovery, `convertServerToolsToPlugins` filters out names returned by `getSuppressedTools(name)`. Each remaining tool becomes an agent plugin with a name formed from the server name and tool name, the MCP tool description, and a JSON-schema parameter definition based on `tool.inputSchema`. Its handler verifies the server is still running, logs and introspects the call, invokes `currentMcp.callTool()` with the tool name and arguments, applies the server’s tool-call timeout, and converts the result through `MCPCompatibilityLayer.returnMCPResult()`. Errors are logged and returned to the agent as a failure message. [server/utils/MCP/index.js:96-110]()[server/utils/MCP/index.js:112-178]()

### Natural language to code-entity flow

**Diagram: MCP server tools exposed as agent-callable functions**

Sources: [server/utils/MCP/index.js:51-68](), [server/utils/MCP/index.js:70-94](), [server/utils/MCP/index.js:96-110](), [server/utils/MCP/index.js:112-178]()

```mermaid
flowchart LR
    request["Agent needs an MCP capability"] --> active["MCPCompatibilityLayer.activeMCPServers"]
    active --> name["@@mcp_{name}"]
    name --> convert["MCPCompatibilityLayer.convertServerToolsToPlugins"]
    convert --> list["listAllMCPTools"]
    list --> suppress["getSuppressedTools"]
    suppress --> plugin["aibitat.function"]
    plugin --> handler["handler(args)"]
    handler --> call["currentMcp.callTool"]
    call --> result["MCPCompatibilityLayer.returnMCPResult"]
```

## MCP server configuration API

The developer endpoint registry imports and registers `apiMCPServerEndpoints` alongside the other developer API endpoint groups. Swagger generation also includes the MCP server endpoint module among its endpoint files. [server/endpoints/api/index.js:1-12]()[server/endpoints/api/index.js:16-29]()[server/swagger/init.js:31-43]()

The provided endpoint test exercises these paths: `GET /v1/mcp-servers`, `POST /v1/mcp-servers/new`, `POST /v1/mcp-servers/reload`, `POST /v1/mcp-servers/:name/update`, `POST /v1/mcp-servers/:name/toggle`, `POST /v1/mcp-servers/:name/toggle-tool`, and `DELETE /v1/mcp-servers/:name`. The test verifies that requests without a valid API key receive `403`, and that an unauthenticated add does not write a configuration file. These are test-verified behaviors; the implementation details and response schemas are not available in the supplied endpoint source. [server/__tests__/endpoints/api/mcpServers.test.js:149-179]()

The test’s setup mounts `apiMCPServerEndpoints` on an Express router under `/api`, and its test configuration is written to `plugins/anythingllm_mcp_servers.json`. It also verifies that creating a server writes the provided definition and that a `anythingllm.autoStart: false` option leaves the server stopped. [server/__tests__/endpoints/api/mcpServers.test.js:87-115]()[server/__tests__/endpoints/api/mcpServers.test.js:118-136]()[server/__tests__/endpoints/api/mcpServers.test.js:182-199]()

### UI and API boundary

The supplied source excerpts do not include the MCP server configuration UI or the implementation of `server/endpoints/api/mcpServers/index.js`. The API endpoint is registered and covered by the listed tests, but UI component names, frontend model methods, request payloads beyond the tested add case, and implementation-level route behavior cannot be established from the available contents. [server/endpoints/api/index.js:10-29]()[server/swagger/init.js:31-43]()[server/__tests__/endpoints/api/mcpServers.test.js:87-115]()

**Diagram: MCP API registration and test coverage**

Sources: [server/endpoints/api/index.js:10-29](), [server/swagger/init.js:31-43](), [server/__tests__/endpoints/api/mcpServers.test.js:149-179]()

```mermaid
flowchart LR
    registry["developerEndpoints"] --> register["apiMCPServerEndpoints"]
    swagger["swagger/init.js endpointsFiles"] --> endpoint["server/endpoints/api/mcpServers/index.js"]
    client["MCP server configuration client"] --> routes["/v1/mcp-servers routes"]
    routes --> auth["API key authentication tested"]
    auth --> config["anythingllm_mcp_servers.json"]
```

## Imported Agent Skills

Imported skills are represented by `ImportedPlugin` in `server/utils/agents/imported.js`. The class reads plugin configuration and loads the corresponding local JavaScript handler. Imported skills are separate from MCP server definitions: they use the `agent-skills` directory, while MCP server definitions use `anythingllm_mcp_servers.json`. [server/utils/agents/imported.js:6-23]()[server/utils/MCP/hypervisor/index.js:70-97]()

### Plugin storage and loading

The imported plugin directory is resolved to `storage/plugins/agent-skills` in development, or to `STORAGE_DIR/plugins/agent-skills` outside development. `checkPluginFolderExists()` creates the directory when absent. [server/utils/agents/imported.js:6-10]()[server/utils/agents/imported.js:52-59]()

Each plugin is loaded from a subdirectory containing `plugin.json` and `handler.js`. `loadPluginByHubId(hubId)` resolves the configuration path after normalizing the ID, verifies that it is within the plugin directory and exists, parses the configuration, and constructs an `ImportedPlugin`. The constructor resolves and validates the handler path, removes its entry from `require.cache`, loads it with `require`, sets the plugin name from `hubId`, and initializes `startupConfig.params`. [server/utils/agents/imported.js:12-28]()[server/utils/agents/imported.js:30-49]()

`activeImportedPlugins()` scans plugin folders and returns `@@{hubId}` names for configurations with `active` set. `listImportedPlugins()` scans the same location and returns the parsed configurations. Both methods skip entries whose configuration path is invalid. [server/utils/agents/imported.js:61-104]()

`updateImportedPlugin(hubId, config)` reads the existing configuration, removes `hubId` from the supplied update object, merges the remaining values over the current configuration, and writes the result back to `plugin.json`. `deletePlugin(hubId)` validates the target folder and removes it recursively. `validateImportedPluginHandler(hubId)` checks whether the handler file exists within the allowed plugin directory. [server/utils/agents/imported.js:106-158]()

The plugin path checks use `normalizePath` and `isWithin` to prevent resolved configuration and handler paths from escaping `pluginsPath`. The handler is loaded as executable JavaScript using `require`, so imported plugins should be treated as trusted code. [server/utils/agents/imported.js:3-4]()[server/utils/agents/imported.js:15-23]()[server/utils/agents/imported.js:35-49]()

### Setup arguments and approval

The visible `parseCallOptions()` method initializes an empty options object and returns it when `config.setup_args` is absent or not an object. The remainder of its implementation is outside the supplied excerpt, so additional option parsing behavior is not specified here. [server/utils/agents/imported.js:197-201]()

`createToolApprovalFn(aibitat, skillName)` returns a closure named `requestToolApproval`. If the supplied `aibitat` has no `requestToolApproval` function, the closure resolves as approved with a message that approval is not required in that context. Otherwise it forwards `skillName`, `payload`, and `description` to the aibitat approval function. Capturing the skill name in the closure ensures the name used for approval comes from the skill identity. [server/utils/agents/imported.js:160-195]()

### Frontend management

`ImportedSkillList` renders the supplied skill configurations, displaying each skill’s formatted name and active state; clicking a row invokes `handleClick` with the configuration and `imported: true`. When the list is empty, it displays an empty-state message. [frontend/src/pages/Admin/Agents/Imported/SkillList/index.jsx:4-25]()[frontend/src/pages/Admin/Agents/Imported/SkillList/index.jsx:28-63]()

`ImportedSkillConfig` displays a selected skill’s metadata and active toggle. Toggling calls `System.experimentalFeatures.agentPlugins.updatePluginConfig()` with the skill’s `hubId` and new `active` value, then updates the local skill list and component state. [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:35-64]()

When `setup_args` are present, the component builds inputs from their configured values or defaults. On submission it checks required values and JavaScript types, updates the local configuration, and persists it through `updatePluginConfig`. The component also includes a `ManageSkillMenu`; the visible delete handler confirms with the user and calls `System.experimentalFeatures.agentPlugins.deletePlugin(config.hubId)`. [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:13-29]()[frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:66-101]()[frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:145-185]()[frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:192-206]()

The supplied excerpts show the frontend calling `System.experimentalFeatures.agentPlugins`, but do not include the client model or the server implementation of those imported-plugin routes. [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:49-57]()[frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:89-99]()[frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:196-206]()

### Imported skill data flow

**Diagram: local imported skill discovery, configuration, and execution boundary**

Sources: [server/utils/agents/imported.js:6-28](), [server/utils/agents/imported.js:30-49](), [server/utils/agents/imported.js:61-104](), [frontend/src/pages/Admin/Agents/Imported/SkillList/index.jsx:28-63](), [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:49-64](), [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:66-101]()

```mermaid
flowchart LR
    storage["storage/plugins/agent-skills/{hubId}"] --> config["plugin.json"]
    storage --> handlerFile["handler.js"]
    config --> discovery["ImportedPlugin.activeImportedPlugins"]
    discovery --> agentName["@@{hubId}"]
    config --> list["ImportedPlugin.listImportedPlugins"]
    list --> uiList["ImportedSkillList"]
    uiList --> configUI["ImportedSkillConfig"]
    configUI --> update["System.experimentalFeatures.agentPlugins.updatePluginConfig"]
    update --> config
    agentName --> loader["ImportedPlugin.loadPluginByHubId"]
    loader --> pathCheck["isWithin and normalizePath"]
    pathCheck --> requireHandler["require(handler.js)"]
```

Sources: [server/utils/agents/imported.js:6-28](), [server/utils/agents/imported.js:30-49](), [server/utils/agents/imported.js:61-104](), [frontend/src/pages/Admin/Agents/Imported/SkillList/index.jsx:28-63](), [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:49-64](), [frontend/src/pages/Admin/Agents/Imported/ImportedSkillConfig/index.jsx:66-101]()

---

