<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/cloudflare-os · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/src/email.ts](packages/gatekeeper-email/src/email.ts)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/src/github.ts](packages/gatekeeper-github/src/github.ts)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/src/google.ts](packages/gatekeeper-google/src/google.ts)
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
- [packages/workshop-shared/src/gatekeeper.ts](packages/workshop-shared/src/gatekeeper.ts)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This page defines codebase-specific terminology, domain concepts, and abbreviations used throughout Cloudflare OS. It serves as a technical reference for onboarding engineers to map abstract concepts to specific implementation details in the code.

## Core System Concepts

### Workshop
The top-level application environment. It is a "fat client" SPA that manages the lifecycle of Gadgets, Agents, and Gatekeepers. It communicates with the backend via a stateful RPC-over-WebSocket connection [packages/workshop-shared/src/api.ts:1-24]().

### Gadget
A "Gadget" is a private, sandboxed application instance [README.md:54-57](). Technically, it is a **Workpiece** of type "gadget".
- **Frontend:** Runs in a null-origin `<iframe>` and communicates via `postMessage` RPC [packages/workshop-shared/src/api.ts:21-24]().
- **Backend:** Managed by the `OverseerDurableObject` [packages/workshop-backend/src/overseer.ts:9-24]().

### Workpiece
The generic internal term for any addressable entity managed by a workspace's Overseer. This includes Gadgets and Gatekeeper sessions [packages/workshop-backend/src/overseer.ts:3-3]().
- **WorkpieceId:** A unique identifier for a gadget or gatekeeper instance [packages/workshop-shared/src/api.ts:3-3]().

### Blueprint
A template for a Gadget. Unlike a simple document template, a Blueprint includes the application code, metadata, and required bindings [README.md:89-91]().
- **Archive:** Stored as `.gadget` files containing code and `BlueprintMetadata` [packages/workshop-shared/src/api.ts:3-3]().

### Gatekeeper
A capability-based security framework that moderates access to external services (e.g., Google, GitHub) [README.md:64-72]().
- **Vendor:** The service provider (e.g., `GatekeeperVendor` for Google) [packages/workshop-shared/src/gatekeeper.ts:38-71]().
- **User:** A specific account connection [packages/workshop-shared/src/gatekeeper.ts:1-161]().
- **Session:** A specific resource grant (e.g., access to one Google Doc) [packages/workshop-shared/src/gatekeeper.ts:1-17]().

Sources: [packages/workshop-shared/src/api.ts:1-24](), [packages/workshop-shared/src/gatekeeper.ts:1-161](), [README.md:54-91](), [packages/workshop-backend/src/overseer.ts:3-24]()

---

## Domain Specific Language (DSL)

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Overseer** | The Durable Object that owns a workspace's state, Yjs doc, and workpiece registry. | [packages/workshop-backend/src/overseer.ts:9-24]() |
| **Binding** | A named connection between a Gadget and a Workpiece (another Gadget or a Gatekeeper). | [packages/workshop-backend/src/agent.ts:1-92]() |
| **Capsule** | An instantiated resource or tool available to the AI agent. | [packages/workshop-backend/src/overseer.ts:3-3]() |
| **Compaction** | The process of summarizing old chat history to stay within LLM context limits. | [packages/workshop-backend/src/agent.ts:22-48]() |
| **Human-in-the-Loop** | The pattern where sensitive actions are queued for user approval. | [README.md:73-75]() |
| **Simulation** | Gatekeeper behavior where it "fakes" success of a pending action to let the agent continue. | [README.md:77-79]() |

Sources: [packages/workshop-backend/src/overseer.ts:3-24](), [packages/workshop-backend/src/agent.ts:1-92](), [README.md:73-79]()

---

## Technical Architecture Diagrams

### Workspace Lifecycle Mapping
This diagram bridges the conceptual "User Workspace" to the specific classes and interfaces that implement it.

"Workspace Lifecycle Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""My Workspace""]
        B[""The AI Agent""]
        C[""A Google Doc Connection""]
    end

    subgraph "CodeEntitySpace"
        A1["OverseerDurableObject"]
        B1["runAgent"]
        C1["GatekeeperSession"]
        D1["WorkpieceId"]
    end

    A -->|"Managed by"| A1
    B -->|"Executed via"| B1
    C -->|"Represented as"| C1
    A1 -->|"Tracks entities by"| D1
    C1 -->|"Is a type of"| D1
```
Sources: [packages/workshop-backend/src/overseer.ts:9-24](), [packages/workshop-backend/src/agent.ts:1-23](), [packages/workshop-shared/src/gatekeeper.ts:1-17]()

### Sandboxing and RPC Flow
This diagram shows how jargon like "RPC", "Stub", and "Sandbox" manifests in the code, bridging natural descriptions to entity names.

"Sandboxing and RPC Flow"
```mermaid
sequenceDiagram
    participant GUI as "Gadget UI (Iframe)"
    participant FW as "Frontend (AppShell)"
    participant BK as "Backend (OverseerDurableObject)"
    participant GK as "Gatekeeper Worker"

    Note over GUI, GK: Communication via Cap'n Web RPC

    GUI->>FW: postMessage(RpcRequest)
    Note right of GUI: [packages/workshop-shared/src/api.ts:21-24]
    FW->>BK: WebSocket RPC Call
    Note right of FW: [packages/workshop-shared/src/api.ts:14-19]
    BK->>GK: Service Binding RPC
    Note right of BK: [packages/workshop-shared/src/gatekeeper.ts:14-17]
    GK-->>BK: RpcStub<Gatekeeper>
    BK-->>FW: RpcStub<GadgetClient>
    FW-->>GUI: Proxy Stub
```
Sources: [packages/workshop-shared/src/api.ts:1-24](), [packages/workshop-shared/src/gatekeeper.ts:1-17](), [packages/workshop-backend/src/overseer.ts:9-24]()

---

## Jargon & Abbreviations

### Cap'n Web
The specific RPC protocol used in the project, built on top of Cloudflare Workers RPC. It allows passing "Stubs" (proxies) across the network [packages/workshop-shared/src/api.ts:14-16]().

### DO
**Durable Object.** The primary stateful primitive used for the `OverseerDurableObject` and `UserDurableObject` [packages/workshop-backend/wrangler.jsonc:54-61]().

### KV / R2
Cloudflare Storage primitives used for:
- **KV:** Blueprints and Avatars [packages/workshop-backend/wrangler.jsonc:29-38]().
- **R2:** Blueprint content archives [packages/workshop-backend/wrangler.jsonc:39-44]().

### MCP
**Model Context Protocol.** A standard used by Gatekeepers to expose tools and resources to LLMs.

### Yjs
The CRDT (Conflict-free Replicated Data Type) library used for real-time collaborative editing of Gadget code within the Overseer [packages/workshop-backend/src/overseer.ts:3-24]().

### SPA
**Single Page Application.** Refers to the React-based frontend in `packages/workshop-frontend` [packages/workshop-shared/src/api.ts:3-12]().

Sources: [packages/workshop-shared/src/api.ts:3-16](), [packages/workshop-backend/wrangler.jsonc:29-61](), [packages/workshop-backend/src/overseer.ts:3-24]()