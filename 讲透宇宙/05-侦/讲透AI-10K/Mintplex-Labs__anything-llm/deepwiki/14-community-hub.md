<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 14 Community Hub · fetched 2026-11-19 -->

# Community Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/LLMSelector/ChatModelSelection/index.jsx](frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/LLMSelector/ChatModelSelection/index.jsx)
- [frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/LLMSelector/LLMSelector/index.jsx](frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/LLMSelector/LLMSelector/index.jsx)
- [frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/LLMSelector/SetupProvider/index.jsx](frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/LLMSelector/SetupProvider/index.jsx)
- [frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/ToolsMenu/Tabs/SlashCommands/SlashPresets/AddPresetModal.jsx](frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/ToolsMenu/Tabs/SlashCommands/SlashPresets/AddPresetModal.jsx)
- [frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/ToolsMenu/Tabs/SlashCommands/SlashPresets/EditPresetModal.jsx](frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/ToolsMenu/Tabs/SlashCommands/SlashPresets/EditPresetModal.jsx)
- [frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/ToolsMenu/Tabs/SlashCommands/SlashPresets/constants.js](frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/ToolsMenu/Tabs/SlashCommands/SlashPresets/constants.js)
- [frontend/src/components/WorkspaceChat/ChatContainer/SourcesSidebar/MobileCitationModal/index.jsx](frontend/src/components/WorkspaceChat/ChatContainer/SourcesSidebar/MobileCitationModal/index.jsx)
- [frontend/src/models/communityHub.js](frontend/src/models/communityHub.js)
- [server/__tests__/utils/chats/index.test.js](server/__tests__/utils/chats/index.test.js)
- [server/endpoints/agentFileServer.js](server/endpoints/agentFileServer.js)
- [server/endpoints/browserExtension.js](server/endpoints/browserExtension.js)
- [server/models/communityHub.js](server/models/communityHub.js)
- [server/utils/browserExtension/interactiveAgent.js](server/utils/browserExtension/interactiveAgent.js)

</details>



The AnythingLLM Community Hub is an integration layer that allows users to extend their instance by sharing and importing community-created assets. It supports various item types including **Agent Skills**, **System Prompts**, **Slash Commands**, and **Agent Flows**. The system provides a unified interface for authenticating with hub accounts, browsing available items, and managing secure imports and local installations.

### System Overview

The Community Hub integration bridges the local AnythingLLM instance with the remote Hub API managed via `server/models/communityHub.js` and `frontend/src/models/communityHub.js`. It enables users to discover new capabilities and provides developers with a mechanism to distribute plugins and configurations. While public items can be pulled without an account, private items and team-shared assets require a connection key.

Sources: [server/models/communityHub.js:1-12](), [frontend/src/models/communityHub.js:4-24]()

### Item Types and Integration

The Hub supports several distinct item types, each interacting with different parts of the AnythingLLM ecosystem:

| Item Type | Description | Local Integration |
| :--- | :--- | :--- |
| `system-prompt` | Pre-configured persona or instruction sets. | Applied to specific workspaces via `destinationWorkspaceSlug` [server/models/communityHub.js:112-123]() |
| `agent-skill` | Custom JavaScript tools that extend `@agent` capabilities. | Installed as local plugins via `ImportedPlugin.importCommunityItemFromUrl` [server/models/communityHub.js:156-161]() |
| `slash-command` | Custom commands for the chat interface. | Registered through `SlashCommandPresets.create` [server/models/communityHub.js:125-142]() |
| `agent-flow` | Multi-step visual workflows for agents. | Imported into the Agent Flow builder [server/models/communityHub.js:12-12]() |

Sources: [server/models/communityHub.js:12-148]()

### Architecture and Data Flow

The following diagram illustrates the relationship between the frontend UI components, the `CommunityHub` model, and the remote Hub API during the import and fetch processes, bridging natural language concepts to execution functions in code.

Diagram: Community Hub Integration Flow
```mermaid
graph TD
    subgraph "Frontend Space"
        A["CommunityHubImportItemFlow"] --> B["Introduction"]
        B --> C["PullAndReviewStep"]
        C --> D["CommunityHub.getItemFromImportId"]
    end

    subgraph "Hub API Space"
        D -- "POST /community-hub/item" --> E["CommunityHub.getBundleItem"]
        E -- "fetch" --> F["apiBase /pull"]
    end

    subgraph "Local Installation Logic"
        C --> G["CommunityHub.importBundleItem"]
        G --> H["ImportedPlugin.importCommunityItemFromUrl"]
    end
```
Sources: [server/models/communityHub.js:38-167](), [frontend/src/models/communityHub.js:10-24]()

### Security and Verification

Because items like `agent-skill` can execute code on the host instance, the system implements a strict review and validation process. The `validateImportId` function parses and checks string formatting before interacting with external endpoints, and reserved commands are protected against name collisions.

Diagram: Entity Mapping: Natural Language to Code Entity Space
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["Hub Identity Verification"]
        NL2["User Items Fetch"]
        NL3["Workspace Association"]
        NL4["Slash Command Check"]
    end

    subgraph "Code Entity Space"
        CE1["CommunityHub.validateImportId"]
        CE2["CommunityHub.fetchUserItems"]
        CE3["Workspace.get"]
        CE4["isReservedCommand"]
    end

    NL1 --- CE1
    NL2 --- CE2
    NL3 --- CE3
    NL4 --- CE4
```
Sources: [server/models/communityHub.js:19-32](), [server/models/communityHub.js:169-184](), [server/models/communityHub.js:116-120](), [frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/ToolsMenu/Tabs/SlashCommands/SlashPresets/constants.js:6-8]()

---

### Detailed Documentation

- **[Hub Authentication and Browsing](#14.1)**: Detailed guide on configuring the connection key, authenticating hub accounts to access team items, and browsing explore endpoints. For details, see [Hub Authentication and Browsing](#14.1).
- **[Importing Hub Items](#14.2)**: Technical breakdown of the import wizard, `importId` validation, pull-and-review flow, and how imported agent skills are installed as local plugins. For details, see [Importing Hub Items](#14.2).

Sources: [server/models/communityHub.js:1-168](), [frontend/src/models/communityHub.js:1-114]()

---

