<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · extra page MCP Server Management UI · fetched 2026-11-19 -->

# MCP Server Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/settings.json](.cursor/settings.json)
- [src/backend/base/langflow/alembic/versions/247308ce2598_add_mcp_server_table.py](src/backend/base/langflow/alembic/versions/247308ce2598_add_mcp_server_table.py)
- [src/backend/base/langflow/alembic/versions/3162e83e485f_add_auth_settings_to_folder_and_merge.py](src/backend/base/langflow/alembic/versions/3162e83e485f_add_auth_settings_to_folder_and_merge.py)
- [src/backend/base/langflow/api/utils/mcp/backfill.py](src/backend/base/langflow/api/utils/mcp/backfill.py)
- [src/backend/base/langflow/api/v1/mcp.py](src/backend/base/langflow/api/v1/mcp.py)
- [src/backend/base/langflow/api/v1/mcp_projects.py](src/backend/base/langflow/api/v1/mcp_projects.py)
- [src/backend/base/langflow/api/v2/files.py](src/backend/base/langflow/api/v2/files.py)
- [src/backend/base/langflow/api/v2/mcp.py](src/backend/base/langflow/api/v2/mcp.py)
- [src/backend/base/langflow/services/database/models/mcp_server/__init__.py](src/backend/base/langflow/services/database/models/mcp_server/__init__.py)
- [src/backend/base/langflow/services/database/models/mcp_server/model.py](src/backend/base/langflow/services/database/models/mcp_server/model.py)
- [src/backend/base/langflow/services/settings/feature_flags.py](src/backend/base/langflow/services/settings/feature_flags.py)
- [src/backend/base/langflow/services/storage/local.py](src/backend/base/langflow/services/storage/local.py)
- [src/backend/base/langflow/services/storage/s3.py](src/backend/base/langflow/services/storage/s3.py)
- [src/backend/base/langflow/services/storage/service.py](src/backend/base/langflow/services/storage/service.py)
- [src/backend/tests/integration/storage/test_s3_client_reuse.py](src/backend/tests/integration/storage/test_s3_client_reuse.py)
- [src/backend/tests/unit/api/utils/test_config_utils.py](src/backend/tests/unit/api/utils/test_config_utils.py)
- [src/backend/tests/unit/api/v1/test_mcp.py](src/backend/tests/unit/api/v1/test_mcp.py)
- [src/backend/tests/unit/api/v1/test_mcp_projects.py](src/backend/tests/unit/api/v1/test_mcp_projects.py)
- [src/backend/tests/unit/api/v1/test_mcp_pydantic_compat.py](src/backend/tests/unit/api/v1/test_mcp_pydantic_compat.py)
- [src/backend/tests/unit/api/v2/test_files.py](src/backend/tests/unit/api/v2/test_files.py)
- [src/backend/tests/unit/api/v2/test_mcp_db_store.py](src/backend/tests/unit/api/v2/test_mcp_db_store.py)
- [src/backend/tests/unit/api/v2/test_mcp_servers_file.py](src/backend/tests/unit/api/v2/test_mcp_servers_file.py)
- [src/backend/tests/unit/services/storage/test_local_storage_service.py](src/backend/tests/unit/services/storage/test_local_storage_service.py)
- [src/backend/tests/unit/services/storage/test_s3_storage_service.py](src/backend/tests/unit/services/storage/test_s3_storage_service.py)
- [src/bundles/toolguard/src/lfx_toolguard/components/models_and_agents/policies_component.py](src/bundles/toolguard/src/lfx_toolguard/components/models_and_agents/policies_component.py)
- [src/bundles/toolguard/tests/test_policies_component_full.py](src/bundles/toolguard/tests/test_policies_component_full.py)
- [src/frontend/src/components/core/folderSidebarComponent/components/sideBarFolderButtons/components/mcp-server-notice.tsx](src/frontend/src/components/core/folderSidebarComponent/components/sideBarFolderButtons/components/mcp-server-notice.tsx)
- [src/frontend/src/components/core/parameterRenderComponent/components/ToolsComponent/index.tsx](src/frontend/src/components/core/parameterRenderComponent/components/ToolsComponent/index.tsx)
- [src/frontend/src/components/core/parameterRenderComponent/components/mcpComponent/index.tsx](src/frontend/src/components/core/parameterRenderComponent/components/mcpComponent/index.tsx)
- [src/frontend/src/controllers/API/queries/mcp/__tests__/use-patch-mcp-server.test.ts](src/frontend/src/controllers/API/queries/mcp/__tests__/use-patch-mcp-server.test.ts)
- [src/frontend/src/controllers/API/queries/mcp/mcp-server-not-found-error.ts](src/frontend/src/controllers/API/queries/mcp/mcp-server-not-found-error.ts)
- [src/frontend/src/controllers/API/queries/mcp/use-get-flows-mcp.ts](src/frontend/src/controllers/API/queries/mcp/use-get-flows-mcp.ts)
- [src/frontend/src/controllers/API/queries/mcp/use-get-mcp-server.ts](src/frontend/src/controllers/API/queries/mcp/use-get-mcp-server.ts)
- [src/frontend/src/controllers/API/queries/mcp/use-get-mcp-servers.ts](src/frontend/src/controllers/API/queries/mcp/use-get-mcp-servers.ts)
- [src/frontend/src/controllers/API/queries/mcp/use-patch-flows-mcp.ts](src/frontend/src/controllers/API/queries/mcp/use-patch-flows-mcp.ts)
- [src/frontend/src/controllers/API/queries/mcp/use-patch-mcp-server.ts](src/frontend/src/controllers/API/queries/mcp/use-patch-mcp-server.ts)
- [src/frontend/src/modals/addMcpServerModal/__tests__/addMcpServerModal.test.tsx](src/frontend/src/modals/addMcpServerModal/__tests__/addMcpServerModal.test.tsx)
- [src/frontend/src/modals/addMcpServerModal/index.tsx](src/frontend/src/modals/addMcpServerModal/index.tsx)
- [src/frontend/src/modals/authModal/__tests__/AuthModal.test.tsx](src/frontend/src/modals/authModal/__tests__/AuthModal.test.tsx)
- [src/frontend/src/modals/authModal/index.tsx](src/frontend/src/modals/authModal/index.tsx)
- [src/frontend/src/modals/toolsModal/components/toolsTable/RequiresApprovalToggle.tsx](src/frontend/src/modals/toolsModal/components/toolsTable/RequiresApprovalToggle.tsx)
- [src/frontend/src/modals/toolsModal/components/toolsTable/__tests__/requiresApprovalToggle.test.tsx](src/frontend/src/modals/toolsModal/components/toolsTable/__tests__/requiresApprovalToggle.test.tsx)
- [src/frontend/src/modals/toolsModal/components/toolsTable/__tests__/toolsTable-pagination.test.tsx](src/frontend/src/modals/toolsModal/components/toolsTable/__tests__/toolsTable-pagination.test.tsx)
- [src/frontend/src/modals/toolsModal/components/toolsTable/index.tsx](src/frontend/src/modals/toolsModal/components/toolsTable/index.tsx)
- [src/frontend/src/modals/toolsModal/index.tsx](src/frontend/src/modals/toolsModal/index.tsx)
- [src/frontend/src/pages/MainPage/pages/homePage/components/McpServerTab.tsx](src/frontend/src/pages/MainPage/pages/homePage/components/McpServerTab.tsx)
- [src/frontend/src/pages/SettingsPage/pages/MCPServersPage/index.tsx](src/frontend/src/pages/SettingsPage/pages/MCPServersPage/index.tsx)
- [src/frontend/src/types/mcp/index.ts](src/frontend/src/types/mcp/index.ts)
- [src/frontend/src/utils/mcpUtils.ts](src/frontend/src/utils/mcpUtils.ts)
- [src/frontend/src/utils/stringManipulation.ts](src/frontend/src/utils/stringManipulation.ts)
- [src/frontend/tests/extended/features/edit-tools.spec.ts](src/frontend/tests/extended/features/edit-tools.spec.ts)
- [src/frontend/tests/extended/features/mcp-server-tab.spec.ts](src/frontend/tests/extended/features/mcp-server-tab.spec.ts)
- [src/frontend/tests/extended/features/mcp-server.spec.ts](src/frontend/tests/extended/features/mcp-server.spec.ts)
- [src/frontend/tests/utils/open-add-mcp-server-modal.ts](src/frontend/tests/utils/open-add-mcp-server-modal.ts)
- [src/lfx/src/lfx/services/storage/local.py](src/lfx/src/lfx/services/storage/local.py)
- [src/lfx/src/lfx/services/storage/service.py](src/lfx/src/lfx/services/storage/service.py)

</details>



## Purpose and Scope

This page documents Langflow’s frontend MCP server-management surfaces: `AddMcpServerModal`, `MCPServersPage`, `McpClientPage`, `McpServerTab`, `mcpComponent`, `ToolsComponent`, and `mcpUtils`. It details their implementation, data flows, state management, and interaction with the backend MCP API and LFX component runtime.

Sources:
- [src/frontend/src/modals/addMcpServerModal/index.tsx:1-190]()
- [src/frontend/src/pages/SettingsPage/pages/MCPServersPage/index.tsx:1-162]()
- [src/frontend/src/pages/MainPage/pages/homePage/components/McpServerTab.tsx:1-187]()

---

## System Boundary and Code Map

The management UI operates across settings administration, project-level tabs, modal configurations, and flow-builder component rendering surfaces. 

### Diagram: User Concepts Mapped to Management Code Entities

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Admin["Manage MCP servers"]
        Configure["Configure project MCP server"]
        Choose["Select MCP tool in flow"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MCPServersPage["MCPServersPage"] --> useGetMCPServers["useGetMCPServers()"]
        McpServerTab["McpServerTab"] --> useMcpServer["useMcpServer()"]
        AddMcpServerModal["AddMcpServerModal"] --> useAddMCPServer["useAddMCPServer()"]
        mcpComponent["mcpComponent"] --> MCPToolsComponent["MCPToolsComponent"]
    end

    Admin --> MCPServersPage
    Configure --> McpServerTab
    Choose --> mcpComponent
```

Sources:
- [src/frontend/src/pages/SettingsPage/pages/MCPServersPage/index.tsx:1-54]()
- [src/frontend/src/pages/MainPage/pages/homePage/components/McpServerTab.tsx:22-67]()
- [src/frontend/src/modals/addMcpServerModal/index.tsx:85-143]()

---

## MCP Server Administration: `MCPServersPage`

`MCPServersPage` renders the settings interface for cataloging and managing user-configured MCP servers [src/frontend/src/pages/SettingsPage/pages/MCPServersPage/index.tsx:1-54](). It fetches server state via `useGetMCPServers({ withCounts: true })` and handles deletions via `useDeleteMCPServer`.

### Diagram: Administration Data Flow to Backend API

```mermaid
sequenceDiagram
    participant User as "User"
    participant Page as "MCPServersPage"
    participant Hook as "useGetMCPServers"
    participant Router as "router (/api/v2/mcp)"
    participant Func as "get_server_list"
    participant DB as "MCPServer Table"

    User->>Page: "Navigate to MCP Settings"
    Page->>Hook: "Execute query with counts"
    Hook->>Router: "GET /api/v2/mcp/servers"
    Router->>Func: "Invoke get_server_list()"
    Func->>DB: "Query MCPServer by user_id"
    DB-->>Func: "Return database rows"
    Func-->>Router: "Return { mcpServers: { name: config } }"
    Router-->>Hook: "JSON response payload"
    Hook-->>Page: "Render server list rows"
```

Sources:
- [src/frontend/src/pages/SettingsPage/pages/MCPServersPage/index.tsx:13-54]()
- [src/backend/base/langflow/api/v2/mcp.py:132-152]()

---

AddMcpServerModal` supports local STDIO and remote HTTP transports, as well as bulk JSON imports [src/frontend/src/modals/addMcpServerModal/index.tsx:107-110]().

- **State Management**: Tracks fields for command, arguments (`stdioArgs`), environment (`stdioEnv`), and headers (`stdioHeaders`).
- **Payload Building**: Functions like `keyPairRowToObject` and `buildArgsPayload` clean empty values before dispatching mutations [src/frontend/src/modals/addMcpServerModal/index.tsx:51-83]().
- **Mutation Dispatch**: Switches between `useAddMCPServer` and `usePatchMCPServer` based on whether `initialData` is provided [src/frontend/src/modals/addMcpServerModal/index.tsx:135-143]().

Sources:
- [src/frontend/src/modals/addMcpServerModal/index.tsx:51-143]()

---

## Server Management Tab: `McpServerTab`

`McpServerTab` integrates project-level MCP server generation, auth configuration, and auto-install options within folder views [src/frontend/src/pages/MainPage/pages/homePage/components/McpServerTab.tsx:22-67]().

- **Hooks**: Relies on `useMcpServer` to orchestrate client installations, API key generation, and composer URL management [src/frontend/src/pages/MainPage/pages/homePage/components/McpServerTab.tsx:38-66]().
- **Modes**: Toggles between auto-install deployment views (`McpAutoInstallContent`) and raw JSON configuration views (`McpJsonContent`) [src/frontend/src/pages/MainPage/pages/homePage/components/McpServerTab.tsx:33-37]().

Sources:
- [src/frontend/src/pages/MainPage/pages/homePage/components/McpServerTab.tsx:22-182]()

---

## Flow Builder Components: `mcpComponent` and `ToolsComponent`

- **`mcpComponent`**: Renders MCP server parameters inside nodes on the canvas, interfacing with LFX's backend `MCPToolsComponent` [src/frontend/src/components/core/parameterRenderComponent/components/mcpComponent/index.tsx]().
- **`ToolsComponent`**: Manages tool selection grids and configuration parameters within tool invocation modals [src/frontend/src/components/core/parameterRenderComponent/components/ToolsComponent/index.tsx]().

Sources:
- [src/frontend/src/components/core/parameterRenderComponent/components/mcpComponent/index.tsx]()
- [src/frontend/src/components/core/parameterRenderComponent/components/ToolsComponent/index.tsx]()

---

AddMcpServerModal` and utility flows to parse, validate, and extract server dictionaries from raw text payloads [src/frontend/src/modals/addMcpServerModal/index.tsx:28-30]().

Sources:
- [src/frontend/src/modals/addMcpServerModal/index.tsx:28-30]()
- [src/frontend/src/utils/mcpUtils.ts]()

---

