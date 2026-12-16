<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 3 Scopes, Resolution & Access Control · fetched 2026-11-19 -->

# Scopes, Resolution & Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/routes/admin-resources.ts](src/api/routes/admin-resources.ts)
- [src/resolution/config-store.ts](src/resolution/config-store.ts)
- [test/admin-resources.test.ts](test/admin-resources.test.ts)
- [test/webui-model-allowlist.test.ts](test/webui-model-allowlist.test.ts)

</details>



QM is designed to facilitate both private, individual work and collaborative, multi-user interaction within a single organization. This is achieved through a multi-layered scoping system that isolates data, permissions, and execution environments based on the context of the conversation.

This page provides a high-level overview of how QM identifies the actor, determines the active scope, and enforces access boundaries.

### Multi-Layered Isolation
Every interaction in QM—whether via Slack or the Web UI—is mapped to a specific `ScopeId` [src/resolution/config-store.ts:1-2](). This scope dictates the isolation of several key resources:
*   **Memory**: Each scope has its own notebook of facts and persistent context.
*   **Files**: Sandboxes are isolated per-scope, ensuring a user's private files are not accessible in a shared channel.
*   **Keychain**: Credentials can be scoped to a person or a group [src/api/routes/admin-resources.ts:139-148]().
*   **Permissions**: Security postures, egress rules, and command policies are resolved hierarchically through the `ScopedConfigStore` [src/resolution/config-store.ts:153-198]().

For a detailed breakdown of how these scopes are structured and resolved, see **[Scope Model & Resolution Service](#3.1)**.

### Code-to-System Mapping: Identity & Scoping
The following diagram illustrates how natural language concepts (like a Slack user or channel) map to specific code entities and data structures within the core configuration and resolution subsystems.

```mermaid
%% Title: Natural Language to Code Entity Mapping
graph TD
    subgraph "Natural Language Space"
        User["Slack User U1"]
        Channel["Slack Channel C1"]
        Org["Organization Default"]
    end

    subgraph "Code Entity Space"
        ScopeId["ScopeId (personal:U1 / channel:C1 / org:default-org)"]
        ConfigStore["ScopedConfigStore"]
        AdminRes["AdminResource"]
    end

    User -->|"resolves to"| ScopeId
    Channel -->|"resolves to"| ScopeId
    Org -->|"governed by"| ConfigStore
    ScopeId -.->|"config lookup"| ConfigStore
    ConfigStore -.->|"managed via"| AdminRes
```
Sources: [src/resolution/config-store.ts:153-198](), [src/api/routes/admin-resources.ts:158-171]()

---

### Scope Model & Resolution Service
The resolution subsystem maps actors and conversation contexts to a concrete `ScopeId` using the `ScopedConfigStore` interface [src/resolution/config-store.ts:153-198](). 

QM supports several hierarchical scope types:
*   **Personal**: Private workspace for a single user (e.g., `personal:alice`).
*   **Channel**: Shared workspace for participants in a specific room (e.g., `channel:C1`).
*   **Team/Group**: Workspaces for specific organizational units.
*   **Org**: The global workspace for the entire company (e.g., `org:default-org`).

Governance settings such as security postures, allowed models, and turn wall-clocks can be queried or updated per-scope via admin endpoints [src/api/routes/admin-resources.ts:158-171]().

For details, see **[Scope Model & Resolution Service](#3.1)**.

Sources: [src/resolution/config-store.ts:1-198](), [src/api/routes/admin-resources.ts:134-171]()

---

### ACL & Grant System
Access Control in QM is managed through an interface-driven `AclStore`. Unlike simple role-based access, QM uses a **Resource Reference** system to manage permissions for shared entities like skills, files, and deployments [src/api/routes/admin-resources.ts:36]().

Key features of the ACL system include:
*   **Grants**: Explicitly allowing a specific `Principal` or `ScopeId` to access a resource.
*   **Handle Resolution**: Mapping human-readable names to underlying resource IDs.
*   **Membership Checks**: Verifying if a user belongs to a scope before granting access to its sandbox or memory.

For details, see **[ACL & Grant System](#3.2)**.

Sources: [src/api/routes/admin-resources.ts:36]()

---

### Directory & Identity
The directory and identity services maintain the map of the organization. They track members, channels, and groups, often synchronizing this data from external providers like Slack. The identity service ensures that a `Principal` (the entity acting) is correctly identified across different surfaces.

The directory governs:
*   **Visibility Rules**: Who can see which channels or users.
*   **Principal Types**: Distinguishing between human users and automated app principals.
*   **Slack Mapping**: Translating Slack UIDs to internal QM identities.

For details, see **[Directory & Identity](#3.3)**.

Sources: [src/resolution/config-store.ts:153-198]()

---

### Resource Resolution Flow
This sequence diagram shows how the system moves from an incoming request to resolved configurations and access evaluations.

```mermaid
%% Title: Resource Resolution and Scoping Flow
sequenceDiagram
    participant Surface as "Surface/Client"
    participant RS as "ResolutionService"
    participant CS as "ScopedConfigStore"
    participant ACL as "AclStore"

    Surface->>RS: "resolve(principal, context)"
    RS-->>Surface: "ScopeId (org/team/channel/personal)"
    Surface->>CS: "getSecurityPosture(ScopeId)"
    CS-->>Surface: "SecurityPosture"
    Surface->>ACL: "checkAccess(Principal, ResourceRef)"
    ACL-->>Surface: "Grant Confirmed"
```
Sources: [src/resolution/config-store.ts:168-175](), [src/api/routes/admin-resources.ts:134-171]()

---

