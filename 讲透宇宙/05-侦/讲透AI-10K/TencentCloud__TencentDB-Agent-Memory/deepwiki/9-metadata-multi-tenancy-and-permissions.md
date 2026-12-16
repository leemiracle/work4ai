<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 9 Metadata, Multi-Tenancy, and Permissions · fetched 2026-11-19 -->

# Metadata, Multi-Tenancy, and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>



The metadata subsystem provides the foundational structural layer for the entire TencentDB Agent Memory ecosystem. It defines the relationships between users, teams, agents, and tasks, while enforcing a robust multi-tenant isolation model and granular Access Control Lists (ACL). This subsystem ensures that assets—such as Chat Memories, Skills, Wikis, and CodeGraphs—are only accessible to authorized entities based on their visibility levels and explicit permissions.

### System Architecture Overview

The metadata system is shared across all services (**MemoryCore**, **MemoryProxy**, **MemoryPanel**, and **MemoryKnowledge**). It abstracts the underlying storage (SQLite or MongoDB) through a unified service layer, allowing the system to scale from local single-user deployments to large-scale multi-tenant enterprise environments.

#### Natural Language to Code Entity Mapping

The following diagram maps high-level multi-tenancy concepts to their specific implementation entities within the codebase.

**Metadata Entity Mapping**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        User["User"]
        Group["Team/Organization"]
        Bot["AI Agent"]
        Work["Specific Task"]
        Secret["Access Key"]
        Asset["Asset (Skill/Wiki/etc)"]
    end

    subgraph "Code-Entity-Space-Metadata"
        UserEntity["meta_users"]
        TeamEntity["meta_teams"]
        AgentEntity["meta_agents"]
        TaskEntity["meta_tasks"]
        UserKey["meta_user_keys"]
        AssetEntity["meta_assets"]
    end

    User --- UserEntity
    Group --- TeamEntity
    Bot --- AgentEntity
    Work --- TaskEntity
    Secret --- UserKey
    Asset --- AssetEntity

    UserEntity -->|belongs_to| TeamEntity
    AgentEntity -->|owned_by| TeamEntity
    TaskEntity -->|runs_within| TeamEntity
    UserKey -->|authenticates| UserEntity
    AssetEntity -->|belongs_to| TeamEntity
```
**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:14-168](), [MemoryCore/scripts/db/mongodb-init.js:12-75]()

---

### Core Entities and Multi-Tenancy

Multi-tenancy is achieved through a hierarchical ownership model centered around the `TeamEntity`. All operational activities (tasks and agent interactions) occur within the context of a team, providing strict data isolation.

| Entity | Role | Key Code Reference |
| :--- | :--- | :--- |
| **User** | A physical person or system account. Supports `system_admin` role. | `meta_users` [MemoryCore/scripts/db/sqlite-init.sql:14-28]() |
| **Team** | The primary isolation boundary for agents and tasks. | `meta_teams` [MemoryCore/scripts/db/sqlite-init.sql:53-62]() |
| **Agent** | A configured AI entity with specific prompts and assets. | `meta_agents` [MemoryCore/scripts/db/sqlite-init.sql:79-91]() |
| **Task** | A logical execution unit (e.g., a coding session) with `status` and `risk_level`. | `meta_tasks` [MemoryCore/scripts/db/sqlite-init.sql:96-110]() |
| **UserKey** | Authentication tokens (`x-tdai-user-key`) mapped to users. | `meta_user_keys` [MemoryCore/scripts/db/sqlite-init.sql:36-48]() |

For a deep dive into how these entities interact, see [Entity Model and Visibility](#9.1).

---

### Permissions and Asset Visibility

The system employs a dual-layer security model: **Visibility Levels** (broad defaults) and **ACL** (granular overrides).

#### Asset Visibility Levels
Assets (Skills, Wiki pages, etc.) carry one of several visibility levels defined in the metadata schema:
*   **Private**: Visible only to the owner.
*   **Team**: Visible to all members of the owner's team.
*   **Restricted**: Access restricted to specific subjects.
*   **Agent/Task**: Scoped specifically to an agent or task instance.

#### Access Control Lists (ACL)
The `meta_asset_acl` table allows for explicit `allow` or `deny` rules targeting specific `subject_type` values (e.g., `user`, `team_role`, `agent`).

**Permission Enforcement Flow**
```mermaid
sequenceDiagram
    participant Client as "Client (MemoryProxy/Panel)"
    participant Router as "v3-meta-router.ts"
    participant Checker as "permission-checker.ts"
    participant Store as "MetadataStore (SQLite/Mongo)"

    Client->>Router: GET /v3/meta/assets/{id}
    Router->>Store: fetchAsset(asset_id)
    Store-->>Router: AssetEntity (Visibility=Restricted)
    Router->>Checker: checkPermission(user_id, asset_id, 'read')
    Checker->>Store: fetchACL(asset_id)
    Store-->>Checker: ACL Rules (Subject: User, Effect: Allow)
    alt Authorized
        Checker-->>Router: Access Granted
        Router-->>Client: 200 OK (Asset Data)
    else Unauthorized
        Checker-->>Router: Access Denied
        Router-->>Client: 403 Forbidden
    end
```
**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:186-196](), [MemoryCore/scripts/db/mongodb-init.js:81-89]()

---

### Metadata Storage and API

The metadata subsystem supports two primary storage backends, selected based on the deployment scale:
*   **SQLite**: Used for local, single-instance deployments. Schema is defined in `sqlite-init.sql`.
*   **MongoDB**: Used for high-availability enterprise deployments. Indexing is managed via `mongodb-init.js`. The `start-all-mongo.sh` script facilitates enabling MongoDB as the backend, setting `MEMORY_CORE_STORE_MODE=mongodb` in the `.env` file. [INSTALL.md:80-85]()
    *   Note that switching storage backends does not automatically migrate existing data; manual migration is required. [INSTALL.md:99-108]()

#### The /v3/meta REST API
All metadata operations are exposed via the `/v3/meta` endpoint prefix. This API handles:
*   **Authentication**: Verifying `user_key` and returning user identity. The `start-all.sh` script generates an admin `user_key` and persists it to `./.admin-key` for initial access. [INSTALL.md:43-46]()
*   **Entity CRUD**: Managing users, teams, agents, and tasks. The Panel UI (`http://localhost:8125`) provides a graphical interface for these operations, with distinct roles for `admin` (organization-level actions like creating teams and users) and `normal` business users (managing assets within their teams). [INSTALL.md:132-157]()
*   **Asset Loadouts**: Configuring which memories or skills are "fixed" to an agent via `meta_agent_fixed_assets`. [MemoryCore/scripts/db/sqlite-init.sql:172-182]()
*   **Participation Logs**: Tracking which agents and users participated in specific tasks via `meta_participation_logs`. [MemoryCore/scripts/db/sqlite-init.sql:127-145]()
*   **Configuration**: Instance and user-level settings via `meta_config_params`. [MemoryCore/scripts/db/sqlite-init.sql:206-218]()

For details on API implementation and store adapters, see [Metadata API and Store Adapters](#9.2).

**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:1-218](), [MemoryCore/scripts/db/mongodb-init.js:1-101](), [INSTALL.md:43-46](), [INSTALL.md:80-85](), [INSTALL.md:99-108](), [INSTALL.md:132-157]()

---

## Child Pages

*   [Entity Model and Visibility](#9.1)
    Detailed documentation on `UserEntity`, `TeamEntity`, `AgentEntity`, `TaskEntity`, and `AssetVisibility` logic. Explains `InjectionMode` and the `permission-checker.ts` implementation.
*   [Metadata API and Store Adapters](#9.2)
    Technical reference for the `/v3/meta` router, `MetadataService`, and the differences between `SQLite` and `MongoDB` adapters. Includes configuration for `config-param-service`.

---

