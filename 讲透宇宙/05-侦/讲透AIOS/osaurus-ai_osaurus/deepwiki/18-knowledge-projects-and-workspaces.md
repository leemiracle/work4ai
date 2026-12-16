<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 18 Knowledge, Projects, and Workspaces · fetched 2026-11-16 -->

# Knowledge, Projects, and Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Services/Router/WorkspaceRosterStore.swift](Packages/OsaurusCore/Services/Router/WorkspaceRosterStore.swift)
- [Packages/OsaurusCore/Services/Router/WorkspacesService.swift](Packages/OsaurusCore/Services/Router/WorkspacesService.swift)
- [Packages/OsaurusCore/Tests/Agent/AgentDescriptionPolicyTests.swift](Packages/OsaurusCore/Tests/Agent/AgentDescriptionPolicyTests.swift)
- [Packages/OsaurusCore/Tests/Router/OsaurusWorkspacesTests.swift](Packages/OsaurusCore/Tests/Router/OsaurusWorkspacesTests.swift)
- [Packages/OsaurusCore/Tests/Router/WorkspaceRosterStoreTests.swift](Packages/OsaurusCore/Tests/Router/WorkspaceRosterStoreTests.swift)
- [Packages/OsaurusCore/Views/Agent/AgentDetailChrome.swift](Packages/OsaurusCore/Views/Agent/AgentDetailChrome.swift)
- [Packages/OsaurusCore/Views/Agent/AgentReorderSheet.swift](Packages/OsaurusCore/Views/Agent/AgentReorderSheet.swift)
- [Packages/OsaurusCore/Views/Knowledge/KnowledgeView.swift](Packages/OsaurusCore/Views/Knowledge/KnowledgeView.swift)
- [Packages/OsaurusCore/Views/Memory/MemoryComponents.swift](Packages/OsaurusCore/Views/Memory/MemoryComponents.swift)
- [Packages/OsaurusCore/Views/Workspaces/WorkspaceDetailView.swift](Packages/OsaurusCore/Views/Workspaces/WorkspaceDetailView.swift)
- [docs/OSAURUS_WORKSPACES.md](docs/OSAURUS_WORKSPACES.md)

</details>





This page provides a high-level overview of Osaurus's grounding and collaboration layers. It introduces how knowledge is managed, how chat sessions are organized into projects, and how agents can collaborate in multi-peer workspaces. Detailed technical information for each of these areas is provided in their respective child pages.

## Knowledge Collections

Osaurus allows users to register folders of markdown and other document types as searchable knowledge collections. These collections serve as grounded context for agents, enabling them to retrieve relevant information on demand. The system supports various document formats, including Markdown, plain text, code, PDF, Word, Excel, and PowerPoint [Packages/OsaurusCore/Views/Knowledge/KnowledgeView.swift:84-85]().

Knowledge collections are managed by the `KnowledgeManager` and stored in the `KnowledgeDatabase` [Packages/OsaurusCore/Views/Knowledge/KnowledgeView.swift:37](). The `KnowledgeIndexService` handles indexing documents within a collection, while the `KnowledgeSearchService` facilitates hybrid BM25 and vector search [Packages/OsaurusCore/Tools/KnowledgeTools.swift:5-6](). Agents can interact with these collections using `KnowledgeTools` such as `search_knowledge`, `read_knowledge`, and `list_knowledge` [Packages/OsaurusCore/Tools/KnowledgeTools.swift:5-8](). Access to collections is controlled by agent grants and project assignments [Packages/OsaurusCore/Tools/KnowledgeTools.swift:59-68](). The `KnowledgeView` UI component provides the interface for managing these collections [Packages/OsaurusCore/Views/Knowledge/KnowledgeView.swift:34]().

For details, see [Knowledge Collections](#18.1).

## Projects

Projects in Osaurus provide a way to group chat sessions under a shared scope. This includes shared instructions, knowledge collections, memory namespaces, and default working folders. The `Project` model and `ProjectManager` are central to this organization, allowing for a more structured and context-rich interaction with agents. Projects also integrate with the `RecentFoldersPanel` for easy access to project-specific directories.

For details, see [Projects](#18.2).

## Workspaces and Remote Agent Collaboration

Osaurus Workspaces enable multi-peer collaboration, allowing agents to interact across different instances of Osaurus. The `OsaurusIDService` manages user identities and session stores [Packages/OsaurusCore/Views/Identity/IdentityView.swift:18](), while the `WorkspacesService` handles the overall workspace state, including creation, activation, and membership management [Packages/OsaurusCore/Services/Router/WorkspacesService.swift:15](). The `WorkspaceRosterStore` maintains a view of all workspaces and shared agents, including their online presence [Packages/OsaurusCore/Services/Router/WorkspaceRosterStore.swift:28](). `WorkspaceSyncService` ensures that workspace data remains consistent across peers. Remote agents are represented by `RemoteAgent` models and their interactions are facilitated through `RemoteAgentViews` [Packages/OsaurusCore/Views/Agent/RemoteAgentViews.swift:20](). The `WorkspaceDetailView` provides a detailed view of a selected workspace, including members, shared agents, and audit information [Packages/OsaurusCore/Views/Workspaces/WorkspaceDetailView.swift:16]().

For details, see [Workspaces and Remote Agent Collaboration](#18.3).

### System Overview: Knowledge, Projects, and Workspaces

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL[("User Intent: Organize and Collaborate")]
        NL --> K[("Knowledge Collections: Guides, Docs, Code")]
        NL --> P[("Projects: Group Conversations, Share Context")]
        NL --> W[("Workspaces: Multi-Peer Agent Collaboration")]
    end

    subgraph "Code Entity Space"
        direction LR
        subgraph "Knowledge Layer"
            KM[KnowledgeManager]
            KC[KnowledgeCollection]
            KD[KnowledgeDatabase]
            KIS[KnowledgeIndexService]
            KSS[KnowledgeSearchService]
            KT[KnowledgeTools]
            KV[KnowledgeView]
            KC -- "Manages" --> KM
            KM -- "Stores data in" --> KD
            KM -- "Indexes via" --> KIS
            KM -- "Searches via" --> KSS
            KT -- "Uses" --> KSS
            KT -- "Uses" --> KIS
            KV -- "Displays" --> KM
        end

        subgraph "Project Layer"
            PM[ProjectManager]
            P_M[Project Model]
            CS[ChatSession]
            RF[RecentFoldersPanel]
            P_M -- "Manages" --> PM
            CS -- "Belongs to" --> P_M
            P_M -- "Integrates with" --> RF
        end

        subgraph "Workspace Layer"
            OIDS[OsaurusIDService]
            WS[WorkspacesService]
            WRS[WorkspaceRosterStore]
            WSS[WorkspaceSyncService]
            RA[RemoteAgent]
            RAV[RemoteAgentViews]
            WDV[WorkspaceDetailView]
            OIDS -- "Manages Identity for" --> WS
            WS -- "Maintains" --> WRS
            WS -- "Syncs via" --> WSS
            WRS -- "Stores" --> RA
            RAV -- "Displays" --> RA
            WDV -- "Displays details for" --> WS
        end

        K --> KM
        P --> PM
        W --> WS
    end

    style NL fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style W fill:#fff,stroke:#333,stroke-width:2px
    style KM fill:#f9f,stroke:#333,stroke-width:2px
    style KC fill:#f9f,stroke:#333,stroke-width:2px
    style KD fill:#f9f,stroke:#333,stroke-width:2px
    style KIS fill:#f9f,stroke:#333,stroke-width:2px
    style KSS fill:#f9f,stroke:#333,stroke-width:2px
    style KT fill:#f9f,stroke:#333,stroke-width:2px
    style KV fill:#f9f,stroke:#333,stroke-width:2px
    style PM fill:#9cf,stroke:#333,stroke-width:2px
    style P_M fill:#9cf,stroke:#333,stroke-width:2px
    style CS fill:#9cf,stroke:#333,stroke-width:2px
    style RF fill:#9cf,stroke:#333,stroke-width:2px
    style OIDS fill:#ffc,stroke:#333,stroke-width:2px
    style WS fill:#ffc,stroke:#333,stroke-width:2px
    style WRS fill:#ffc,stroke:#333,stroke-width:2px
    style WSS fill:#ffc,stroke:#333,stroke-width:2px
    style RA fill:#ffc,stroke:#333,stroke-width:2px
    style RAV fill:#ffc,stroke:#333,stroke-width:2px
    style WDV fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- [Packages/OsaurusCore/Views/Identity/IdentityView.swift:18]()
- [Packages/OsaurusCore/Tools/KnowledgeTools.swift:5-8]()
- [Packages/OsaurusCore/Tools/KnowledgeTools.swift:59-68]()
- [Packages/OsaurusCore/Views/Knowledge/KnowledgeView.swift:34]()
- [Packages/OsaurusCore/Views/Knowledge/KnowledgeView.swift:37]()
- [Packages/OsaurusCore/Views/Knowledge/KnowledgeView.swift:84-85]()
- [Packages/OsaurusCore/Services/Router/WorkspacesService.swift:15]()
- [Packages/OsaurusCore/Services/Router/WorkspaceRosterStore.swift:28]()
- [Packages/OsaurusCore/Views/Agent/RemoteAgentViews.swift:20]()
- [Packages/OsaurusCore/Views/Workspaces/WorkspaceDetailView.swift:16]()

### Workspace Collaboration Flow

```mermaid
graph TD
    subgraph "User A (Local Osaurus)"
        A_UI["User A UI (e.g., Chat Window)"]
        A_OIDS[OsaurusIDService.shared]
        A_WS[WorkspacesService.shared]
        A_WRS[WorkspaceRosterStore.shared]
        A_WSS[WorkspaceSyncService]
        A_RA[RemoteAgent]
        A_RAV[RemoteAgentViews]
    end

    subgraph "Osaurus Router (Cloud Service)"
        OR_API[OsaurusRouterAPIClient]
        OR_WS[Router Workspace Service]
        OR_RS[Router Roster Service]
    end

    subgraph "User B (Remote Osaurus)"
        B_UI["User B UI (e.g., Chat Window)"]
        B_OIDS[OsaurusIDService.shared]
        B_WS[WorkspacesService.shared]
        B_WRS[WorkspaceRosterStore.shared]
        B_WSS[WorkspaceSyncService]
        B_RA[RemoteAgent]
        B_RAV[RemoteAgentViews]
    end

    A_UI -- "Initiates Workspace Action (e.g., Join, Share Agent)" --> A_WS
    A_WS -- "Authenticates with" --> A_OIDS
    A_WS -- "Sends Request" --> OR_API
    OR_API -- "Processes Request" --> OR_WS
    OR_WS -- "Updates Workspace State" --> OR_RS

    OR_RS -- "Sends Roster Updates" --> A_WSS
    A_WSS -- "Updates Local Roster" --> A_WRS
    A_WRS -- "Notifies UI" --> A_RAV
    A_RAV -- "Displays Remote Agents" --> A_UI

    OR_RS -- "Sends Roster Updates" --> B_WSS
    B_WSS -- "Updates Local Roster" --> B_WRS
    B_WRS -- "Notifies UI" --> B_RAV
    B_RAV -- "Displays Remote Agents" --> B_UI

    A_UI -- "Chat with Remote Agent" --> A_RA
    A_RA -- "Routes via Relay" --> OR_API
    OR_API -- "Forwards to" --> B_RA
    B_RA -- "Receives Message" --> B_UI

    style A_UI fill:#fff,stroke:#333,stroke-width:2px
    style A_OIDS fill:#ffc,stroke:#333,stroke-width:2px
    style A_WS fill:#ffc,stroke:#333,stroke-width:2px
    style A_WRS fill:#ffc,stroke:#333,stroke-width:2px
    style A_WSS fill:#ffc,stroke:#333,stroke-width:2px
    style A_RA fill:#ffc,stroke:#333,stroke-width:2px
    style A_RAV fill:#ffc,stroke:#333,stroke-width:2px

    style OR_API fill:#e0e0e0,stroke:#333,stroke-width:2px
    style OR_WS fill:#e0e0e0,stroke:#333,stroke-width:2px
    style OR_RS fill:#e0e0e0,stroke:#333,stroke-width:2px

    style B_UI fill:#fff,stroke:#333,stroke-width:2px
    style B_OIDS fill:#ffc,stroke:#333,stroke-width:2px
    style B_WS fill:#ffc,stroke:#333,stroke-width:2px
    style B_WRS fill:#ffc,stroke:#333,stroke-width:2px
    style B_WSS fill:#ffc,stroke:#333,stroke-width:2px
    style B_RA fill:#ffc,stroke:#333,stroke-width:2px
    style B_RAV fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- [Packages/OsaurusCore/Views/Identity/IdentityView.swift:18]()
- [Packages/OsaurusCore/Services/Router/WorkspacesService.swift:15]()
- [Packages/OsaurusCore/Services/Router/WorkspaceRosterStore.swift:28]()
- [Packages/OsaurusCore/Views/Agent/RemoteAgentViews.swift:20]()
- [Packages/OsaurusCore/Views/Workspaces/WorkspaceDetailView.swift:27-28]()

---

