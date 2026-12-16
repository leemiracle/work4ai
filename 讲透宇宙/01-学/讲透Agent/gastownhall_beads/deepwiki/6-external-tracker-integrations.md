<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/beads · page 6 External Tracker Integrations · fetched 2026-11-13 -->

# External Tracker Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/linear.go](cmd/bd/linear.go)
- [cmd/bd/linear_test.go](cmd/bd/linear_test.go)
- [cmd/bd/sync_is_scoped_test.go](cmd/bd/sync_is_scoped_test.go)
- [cmd/bd/sync_push_pull.go](cmd/bd/sync_push_pull.go)
- [examples/linear-workflow/README.md](examples/linear-workflow/README.md)
- [internal/linear/client.go](internal/linear/client.go)
- [internal/linear/client_test.go](internal/linear/client_test.go)
- [internal/linear/fieldmapper.go](internal/linear/fieldmapper.go)
- [internal/linear/idempotency.go](internal/linear/idempotency.go)
- [internal/linear/idempotency_test.go](internal/linear/idempotency_test.go)
- [internal/linear/mapping.go](internal/linear/mapping.go)
- [internal/linear/mapping_test.go](internal/linear/mapping_test.go)
- [internal/linear/parent_reconcile.go](internal/linear/parent_reconcile.go)
- [internal/linear/parent_reconcile_test.go](internal/linear/parent_reconcile_test.go)
- [internal/linear/tracker.go](internal/linear/tracker.go)
- [internal/linear/tracker_test.go](internal/linear/tracker_test.go)
- [internal/linear/types.go](internal/linear/types.go)
- [internal/storage/dolt/metadata_schema_test.go](internal/storage/dolt/metadata_schema_test.go)
- [internal/tracker/engine.go](internal/tracker/engine.go)
- [internal/tracker/engine_test.go](internal/tracker/engine_test.go)
- [internal/tracker/tracker.go](internal/tracker/tracker.go)
- [internal/tracker/types.go](internal/tracker/types.go)
- [scripts/repro-dolt-hang/INCIDENT-REPORT.md](scripts/repro-dolt-hang/INCIDENT-REPORT.md)
- [scripts/repro-dolt-hang/main.go](scripts/repro-dolt-hang/main.go)

</details>



## Purpose and Scope

Beads provides a unified framework for bidirectional synchronization with third-party issue tracking systems. This integration layer enables teams to use `bd` locally with high performance and AI-friendly primitives while synchronizing seamlessly with centralized enterprise trackers. 

This page serves as a high-level overview of the external tracker integrations supported by Beads, explaining how the shared synchronization engine [internal/tracker/engine.go:115-132]() coordinates with tracker-specific adapters [internal/linear/tracker.go:25-32](). Detailed implementation guides, command references, and field mapping specifics are maintained on the child pages:
- **[Jira Integration](#6.1)**
- **[GitLab, Linear, GitHub, Azure DevOps, and Notion Integrations](#6.2)**

---

## Integration Architecture Overview

Beads uses a common synchronization engine (`tracker.Engine`) that implements a standardized **Pull → Detect → Resolve → Push** workflow across all supported backends [internal/tracker/engine.go:112-146](). Each third-party platform provides a dedicated adapter implementing the `tracker.IssueTracker` interface, handling platform-specific APIs, authentication modes, and type mappings [internal/linear/tracker.go:25-32]().

The relationship between user interaction, execution entrypoints, and core engine code entities is illustrated below:

**Integration Component Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserCmd["User CLI Command (e.g., bd linear sync)"]
        ExternalAPI["External Tracker API (Linear GraphQL API)"]
    end

    subgraph "Code_Entity_Space"
        RunSync["cmd/bd/linear.go: runLinearSync"]
        Engine["internal/tracker/engine.go: Engine"]
        TrackerInterface["internal/tracker/tracker.go: IssueTracker"]
        LinearTracker["internal/linear/tracker.go: Tracker"]
        LinearClient["internal/linear/client.go: Client"]
        Store["internal/storage/storage.go: Storage"]
    end

    UserCmd --> RunSync
    RunSync --> Engine
    Engine --> TrackerInterface
    TrackerInterface <|-- LinearTracker
    LinearTracker --> LinearClient
    LinearClient --> ExternalAPI
    Engine --> Store
```
Sources: [cmd/bd/linear.go:95-158](), [internal/tracker/engine.go:112-146](), [internal/linear/tracker.go:25-32](), [internal/linear/client.go:131-158]()

---

## Sync Engine Core Pattern

The shared `tracker.Engine` coordinates all synchronization steps, ensuring consistent behavior across different issue tracking platforms [internal/tracker/engine.go:112-146](). It relies on optional callback structs (`PullHooks` and `PushHooks`) to customize behavior per tracker, such as content hashing to prevent API quota exhaustion [internal/tracker/engine.go:43-110]().

| Phase | Description | Code Reference |
| :--- | :--- | :--- |
| **Detect** | Identifies local and remote updates since the last synchronization timestamp. | [internal/tracker/engine.go:115-132]() |
| **Resolve** | Evaluates conflicts using timestamp ordering, explicit flags (`--prefer-local`), or remote overrides. | [internal/tracker/types.go:181-187]() |
| **Pull** | Imports remote issues, mapping their fields and relationships into local beads storage. | [internal/tracker/engine.go:43-64]() |
| **Push** | Exports local issues to the external tracker, applying exclusions and caching state IDs. | [internal/tracker/engine.go:66-110]() |

Sources: [internal/tracker/engine.go:43-132](), [internal/tracker/types.go:181-187]()

---

## Supported Third-Party Trackers

### Jira Integration
The Jira integration supports bidirectional synchronization with Jira Cloud and On-Premise instances using REST APIs, handling Atlassian Document Format (ADF) for rich text descriptions and custom JQL filter queries.
*   **Commands**: `bd jira sync`, `bd jira status`, `bd jira push`, `bd jira pull` [cmd/bd/sync_push_pull.go:53-75]()
*   For details, see [Jira Integration](#6.1).

Sources: [cmd/bd/sync_push_pull.go:53-75]()

### GitLab, Linear, GitHub, Azure DevOps, and Notion Integrations
These platforms share the same underlying `tracker.Engine` architecture while providing tailored clients and mappers:
*   **Linear**: Supports multi-team configurations (`linear.team_ids`), OAuth client-credentials or API key authentication, milestone reconstruction, and rate-limit circuit breakers [cmd/bd/linear.go:27-52](), [internal/linear/tracker.go:44-117](), [internal/linear/client.go:238-257]().
*   **GitHub / GitLab**: Supports repository-scoped issue and merge request synchronization.
*   **Azure DevOps (ADO)**: Integrates work item tracking fields with beads types.
*   **Notion**: Maps database properties and page content to local issues.
*   For details, see [GitLab, Linear, GitHub, Azure DevOps, and Notion Integrations](#6.2).

Sources: [cmd/bd/linear.go:27-52](), [internal/linear/tracker.go:44-117](), [internal/linear/client.go:238-257]()

---

 సౌ**Configuration and Initialization Flow**

External trackers are initialized dynamically based on project configuration (`bd config`) or environment variables [internal/linear/tracker.go:44-117](). The initialization workflow loads authentication tokens, resolves project or team selectors, and constructs the mapping config layer.

**Tracker Initialization and Config Architecture**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        Storage["internal/storage/storage.go: Storage"]
        IssueTracker["internal/tracker/tracker.go: IssueTracker"]
        LinearTracker["internal/linear/tracker.go: Tracker"]
        MappingCfg["internal/linear/mapping.go: MappingConfig"]
    end

    IssueTracker <|-- LinearTracker : "implements"
    LinearTracker --> Storage : "GetConfig"
    LinearTracker --> MappingCfg : "LoadMappingConfig"
```
Sources: [internal/linear/tracker.go:44-117](), [internal/tracker/tracker.go:1-25]()

---

# Child Pages

- **[Jira Integration](#6.1)** — Bidirectional sync with Jira: `bd jira` commands, client implementations, field mapping, conflict resolution, and the tracker engine interface.
- **[GitLab, Linear, GitHub, Azure DevOps, and Notion Integrations](#6.2)** — Bidirectional sync with GitLab (`bd gitlab`), Linear (`bd linear`), GitHub (`bd github`), Azure DevOps (`bd ado`), and Notion (`bd notion`): client implementations, type mapping, conflict handling, sync commands, and configuration.

---

