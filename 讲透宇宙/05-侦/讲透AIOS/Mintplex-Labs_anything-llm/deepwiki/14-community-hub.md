<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 14 Community Hub · fetched 2026-11-16 -->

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
- [server/models/communityHub.js](server/models/communityHub.js)

</details>



The AnythingLLM Community Hub is an integration layer that allows users to extend their instance by sharing and importing community-created assets. It supports various item types including **Agent Skills**, **System Prompts**, **Slash Commands**, and **Agent Flows**. The system provides a unified interface for authenticating with hub accounts, browsing available items, and a multi-step wizard for secure import and local installation.

### System Overview

The Community Hub integration bridges the local AnythingLLM instance with the remote Hub API. It enables users to discover new capabilities and provides developers with a mechanism to distribute plugins and configurations. While public items can be pulled without an account, private items and team-shared assets require a connection key [frontend/src/pages/GeneralSettings/CommunityHub/Authentication/index.jsx:151-155]().

#### Core Components
*   **Authentication**: Manages the `hub_api_key` storage via `CommunityHub.updateSettings` to access private or team-specific items [frontend/src/pages/GeneralSettings/CommunityHub/Authentication/index.jsx:29-47]().
*   **Import Wizard**: A structured UI flow (`CommunityHubImportItemFlow`) that handles item identification, remote fetching, security review, and final installation [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/index.jsx:70-106]().
*   **Item Review**: A critical safety layer where users must review code (for skills) or prompt text before applying them to the system [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/PullAndReview/HubItem/AgentSkill.jsx:40-56]().

### Item Types and Integration

The Hub supports several distinct item types, each interacting with different parts of the AnythingLLM ecosystem:

| Item Type | Description | Local Integration |
| :--- | :--- | :--- |
| `system-prompt` | Pre-configured persona or instruction sets. | Applied to specific workspaces via `destinationWorkspaceSlug` [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/PullAndReview/HubItem/SystemPrompt.jsx:76-94](). |
| `agent-skill` | Custom JavaScript tools that extend `@agent` capabilities. | Installed as local plugins and requires manifest file review [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/PullAndReview/HubItem/AgentSkill.jsx:116-148](). |
| `slash-command` | Custom commands for the chat interface. | Registered in the command dispatcher. |
| `agent-flow` | Multi-step visual workflows for agents. | Imported into the Agent Flow builder. |

### Architecture and Data Flow

The following diagram illustrates the relationship between the Frontend UI components, the `CommunityHub` model, and the remote Hub API during the import process.

**Community Hub Integration Flow**
```mermaid
graph TD
    subgraph "Frontend Space"
        A["CommunityHubImportItemFlow"] --> B["Introduction (Item ID)"]
        B --> C["PullAndReview Step"]
        C --> D["CommunityHub.getItemFromImportId"]
    end

    subgraph "Hub API Space (Remote)"
        D -- "Fetch Metadata" --> E["Hub API Service"]
        E -- "Return Manifest" --> D
    end

    subgraph "Local Installation Logic"
        C -- "importBundleItem" --> F["CommunityHub Model (Local)"]
        F -- "System Prompt" --> G["Workspace.update"]
        F -- "Agent Skill" --> H["Plugin Installation"]
    end
```
Sources: [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/index.jsx:9-45](), [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/PullAndReview/index.jsx:7-27](), [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/PullAndReview/HubItem/SystemPrompt.jsx:22-37]()

### Security and Verification

Because items like `agent-skill` can execute code on the host instance, the system implements a strict review process. The `FileReview` component allows users to inspect `manifest.files` (supporting `.js`, `.json`, and `.md` formats) before committing to the import [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/PullAndReview/HubItem/AgentSkill.jsx:128-140](). Additionally, items are marked as "Verified" or "Not Verified" based on their origin in the hub [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/PullAndReview/HubItem/AgentSkill.jsx:75-82]().

**Entity Mapping: Code to Logic**
```mermaid
graph LR
    subgraph "Natural Language"
        "Hub Identity"
        "User Items"
        "Workspace Link"
        "Slash Command Reservation"
    end

    subgraph "Code Entities"
        "Hub Identity" --- importId["settings.itemId"]
        "User Items" --- userItems["useUserItems hook"]
        "Workspace Link" --- wsSlug["destinationWorkspaceSlug"]
        "Slash Command Reservation" --- isReservedCommand["isReservedCommand(command)"]
    end

    subgraph "Data Structures"
        importId --> MAN["Item Manifest"]
        userItems --> UIM["createdByMe / teamItems"]
        wsSlug --> WSP["Workspace Model"]
        isReservedCommand --> RESERVED_COMMANDS["RESERVED_COMMANDS (constants.js)"]
    end
```
Sources: [frontend/src/pages/GeneralSettings/CommunityHub/Authentication/UserItems/index.jsx:8-9](), [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/Introduction/index.jsx:8-13](), [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/PullAndReview/HubItem/SystemPrompt.jsx:10-20](), [frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/ToolsMenu/Tabs/SlashCommands/SlashPresets/constants.js:5](), [frontend/src/components/WorkspaceChat/ChatContainer/PromptInput/ToolsMenu/Tabs/SlashCommands/SlashPresets/constants.js:6-8]()

---

### Detailed Documentation

- **[Hub Authentication and Browsing](#14.1)**: Detailed guide on configuring the `hub_api_key`, connecting hub accounts to access `teamItems`, and browsing the "Created by me" section. For details, see [Hub Authentication and Browsing](#14.1).
- **[Importing Hub Items](#14.2)**: Technical breakdown of the `ImportItem` multi-step wizard, including `itemId` validation, the `PullAndReview` logic, and how `SystemPrompt` items are applied to workspaces. For details, see [Importing Hub Items](#14.2).

Sources: [frontend/src/pages/GeneralSettings/CommunityHub/Authentication/index.jsx:1-95](), [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/index.jsx:70-106](), [frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/PullAndReview/HubItem/AgentSkill.jsx:17-32]()

---

