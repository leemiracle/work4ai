<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 12 SDKs · fetched 2026-11-19 -->

# SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



The TencentDB Agent Memory project provides official client SDKs to facilitate programmatic integration with its multi-service architecture. These SDKs allow developers to manage chat memories, reusable skills, and metadata (Teams, Agents, Users) directly from their applications.

The SDKs are designed to interact with the **MemoryCore** (for memory and skill operations) and the **Metadata Service** (for identity and access control) [CHANGELOG.md:7-8](). They support the **V3 Isolation Model**, which requires strict identification parameters (`teamId`, `agentId`, and `userId`) to ensure data privacy and correct asset loadout application [CHANGELOG.md:216-219]().

### SDK Interaction Overview

The following diagram illustrates how the SDKs bridge the gap between application code and the underlying service entities.

**Diagram: SDK to Service Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Application)"
        "AppCode"["Application Logic"]
        "UserSession"["User Session Context"]
    end

    subgraph "Code Entity Space (SDK Classes)"
        "AppCode" --> "MemClient"["MemoryClient"]
        "AppCode" --> "SkillClient"["SkillClient"]
        "AppCode" --> "MetaClient"["MetadataClient"]
    end

    subgraph "System Entity Space (Backend)"
        "MemClient" -- "v3/recall" --> "MemCore"["MemoryCore Service"]
        "SkillClient" -- "v3/skill" --> "MemCore"
        "MetaClient" -- "v3/meta" --> "MetaService"["Metadata Service"]
        
        "MemCore" --> "ChatMemory"["Chat Memory (L0-L3)"]
        "MemCore" --> "SOP"["Skill / SOP"]
        "MetaService" --> "Auth"["Team/Agent/User ACL"]
    end

    style "MemClient" stroke-dasharray: 5 5
    style "SkillClient" stroke-dasharray: 5 5
    style "MetaClient" stroke-dasharray: 5 5
```
**Sources:** [CHANGELOG.md:216-219](), [CHANGELOG.md:259-265]()

---

## Supported Platforms

The SDKs are currently available for two primary ecosystems:

| Platform | Package Name | Primary Use Case |
| :--- | :--- | :--- |
| **TypeScript** | `@tencentdb-agent-memory/memory-sdk-ts-v2` | Node.js backends, Web applications, and VS Code extensions. [CHANGELOG.md:259]() |
| **Python** | `tencentdb-agent-memory-sdk-python` | Data science pipelines, AI Agent frameworks (LangChain), and automation scripts. |

### Core Client Responsibilities

Across both platforms, the SDKs expose three specialized clients:

1.  **MemoryClient**: Handles the L0-L3 memory lifecycle, including raw conversation capture, extraction, and structured memory recall [CHANGELOG.md:201-204](), [CHANGELOG.md:261]().
2.  **SkillClient**: Manages Standard Operating Procedures (SOPs), including creation, versioning, and resource file attachments [CHANGELOG.md:205-207](), [CHANGELOG.md:261]().
3.  **MetadataClient**: Manages the organizational hierarchy, including Team creation, Agent configuration, and User permission verification [CHANGELOG.md:216-219](), [CHANGELOG.md:261]().

---

## SDK Integration Workflow

The SDKs act as a structured wrapper around the REST APIs, handling authentication via `apiKey` (or `x-tdai-user-key`) and ensuring that requests are properly scoped to the correct environment.

**Diagram: Request Flow through SDK**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant SDK as "SDK Client (TS/Py)"
    participant Core as "MemoryCore / Metadata"

    App->>SDK: new MemoryClient(config)
    Note over SDK: config includes:<br/>endpoint, apiKey,<br/>teamId, agentId, userId
    
    App->>SDK: recall(query)
    SDK->>SDK: Sign Request (API Key)
    SDK->>Core: POST /v3/recall
    Core-->>SDK: Memory Results
    SDK-->>App: Typed Memory Objects
```
**Sources:** [CHANGELOG.md:234-235](), [CHANGELOG.md:261-265]()

---

## Child Pages

For detailed installation instructions, API references, and code examples for specific languages, please refer to the following pages:

### [TypeScript SDK](#12.1)
Covers the `@tencentdb-agent-memory/memory-sdk-ts-v2` package. Includes details on the `MemoryClient`, `SkillClient`, and `MetadataClient` classes, V3 isolation parameters, and integration with Tencent Cloud Object Storage (COS) for skill assets.
For details, see [TypeScript SDK](#12.1).

### [Python SDK](#12.2)
Covers the `tencentdb-agent-memory-sdk-python` package. Includes details on the `tencentdb_agent_memory.v3` namespace, the HTTP transport layer, and the V2 compatibility layer for legacy migrations.
For details, see [Python SDK](#12.2).

---

