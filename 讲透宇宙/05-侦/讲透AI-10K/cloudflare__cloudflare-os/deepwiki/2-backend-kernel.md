<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/cloudflare-os · page 2 Backend Kernel · fetched 2026-11-19 -->

# Backend Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/workshop-backend/src/agent.ts](packages/workshop-backend/src/agent.ts)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/src/overseer.ts](packages/workshop-backend/src/overseer.ts)
- [packages/workshop-backend/src/server.ts](packages/workshop-backend/src/server.ts)
- [packages/workshop-backend/src/user.ts](packages/workshop-backend/src/user.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [packages/workshop-frontend/src/ChatInterface.tsx](packages/workshop-frontend/src/ChatInterface.tsx)
- [packages/workshop-frontend/src/Connections.tsx](packages/workshop-frontend/src/Connections.tsx)
- [packages/workshop-frontend/src/GadgetEditor.tsx](packages/workshop-frontend/src/GadgetEditor.tsx)
- [packages/workshop-shared/src/api.ts](packages/workshop-shared/src/api.ts)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



The **Backend Kernel** is the core of Cloudflare OS, implemented within the `workshop-backend` package. It manages the lifecycle of workspaces, user accounts, and AI agent execution environments. Built on Cloudflare Workers and Durable Objects, it provides a persistent, stateful runtime where the operating system logic resides.

The backend exposes an RPC surface using [Cap'n Web](https://github.com/cloudflare/capnweb), allowing the frontend to interact with system services over WebSockets [packages/workshop-shared/src/api.ts:14-19]().

### Core Architecture

The backend coordinates workloads across specialized Durable Objects:

| Durable Object | Responsibility |
| :--- | :--- |
| `OverseerDurableObject` | Manages an individual workspace, its filesystem (Yjs), and AI chat sessions [packages/workshop-backend/src/overseer.ts:20-24](). |
| `UserDurableObject` | Manages user profiles, connected accounts, and global user states [packages/workshop-backend/src/user.ts:22-25](). |
| `AdminSettings` | Handles system-wide configuration parameters and blueprint deployments [packages/workshop-backend/src/server.ts:20-22](). |
| `PendingLogin` | Manages transient state for OAuth and password-based login handoffs [packages/workshop-backend/src/server.ts:11-16](). |

The main entry point for the backend is `server.ts`, which routes incoming RPC connections and HTTP requests to the correct Durable Object namespaces [packages/workshop-backend/src/server.ts:75-88]().

### Natural Language to Code Entity Mapping

The following diagrams map high-level system components to code-level entities.

#### System Services & RPC Stubs
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["WorkspaceService"]
        B["UserService"]
        C["AuthService"]
    end

    subgraph "CodeEntitySpace"
        A -->|"Implements"| D["Overseer"]
        B -->|"Implements"| E["AuthenticatedApi"]
        C -->|"Implements"| F["PublicApi"]
        
        D -.->|"ManagedBy"| G["OverseerDurableObject"]
        E -.->|"ManagedBy"| H["UserDurableObject"]
        F -.->|"RoutedIn"| I["server.ts"]
    end
```
**Sources:** [packages/workshop-shared/src/api.ts:44-105](), [packages/workshop-backend/src/server.ts:75-92](), [packages/workshop-backend/src/overseer.ts:1-11]()

#### Workspace Data Lifecycle
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Req["UserEditsCode"]
        AI["AgentProposesChange"]
    end

    subgraph "CodeEntitySpace"
        Req --> J["YDoc"]
        AI --> K["ChangeBatch"]
        
        J --> L["storagePut"]
        K --> M["foldProposedChanges"]
        
        L --> N["DurableObjectKV"]
        M --> N
    end
```
**Sources:** [packages/workshop-backend/src/overseer.ts:12-25](), [packages/workshop-backend/src/agent-compaction.ts:23-38]()

---

### Subsystem Overviews

#### Overseer & Workspace Management
The `OverseerDurableObject` acts as the primary coordinator for individual workspaces. It maintains a Yjs-backed virtual filesystem, interfaces with the git object store for version history, and streams `ChangeBatch` edits generated during AI agent runs.
* For details, see [Overseer & Workspace Management](#2.1)
* **Sources:** [packages/workshop-backend/src/overseer.ts:1-35](), [packages/workshop-backend/src/git-store.ts:1-15]()

#### User Management & Authentication
The `UserDurableObject` tracks user identities, preferences, and security credentials. It handles credential verification, OAuth vendor handoffs via `PendingLogin`, and administrative policies.
* For details, see [User Management & Authentication](#2.2)
* **Sources:** [packages/workshop-backend/src/user.ts:1-25](), [packages/workshop-backend/src/auth/login-flow.ts:1-15]()

#### AI Agent & Model Routing
The agent execution loop is orchestrated by `runAgent`, invoking tools such as file mutators, workspace search, and web fetchers. It manages model endpoint routing, cost tracking via AI Gateway integration, and chat compaction.
* For details, see [AI Agent & Model Routing](#2.3)
* **Sources:** [packages/workshop-backend/src/agent.ts:1-20](), [packages/workshop-backend/src/ai-gateway.ts:25-35]()

#### Blueprints & Output Formats
The Blueprint subsystem handles template instantiation, parsing `.gadget` archives and mapping output formats like Docs, Slides, and Sheets into usable workpieces.
* For details, see [Blueprints & Output Formats](#2.4)
* **Sources:** [packages/workshop-backend/src/blueprint-archive.ts:1-25](), [packages/workshop-backend/src/admin-config.ts:1-15]()

#### Sharing, Collaboration & Observer Verification
Collaboration permissions are managed via `SharingManager`, establishing role hierarchies (build vs. use) and enforcing Observer Verification protocols for safe external integrations.
* For details, see [Sharing, Collaboration & Observer Verification](#2.5)
* **Sources:** [packages/workshop-backend/src/sharing.ts:1-55]()

#### Supporting Backend Infrastructure
The kernel includes foundational modules for typed durable storage, telemetry logging, error reporting, feature flag resolution, and durable object retry helpers.
* For details, see [Supporting Backend Infrastructure](#2.6)
* **Sources:** [packages/workshop-backend/src/observability.ts:1-52](), [packages/workshop-backend/src/do-retry.ts:1-35]()

#### Notifications & Push Delivery
The notification subsystem handles device registration, browser push integration, and notification routing to user chats and workspace endpoints.
* For details, see [Notifications & Push Delivery](#2.7)
* **Sources:** [packages/workshop-backend/src/user.ts:23-25]()

---

