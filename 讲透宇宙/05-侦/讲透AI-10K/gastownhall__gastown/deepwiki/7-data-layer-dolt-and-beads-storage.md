<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 7 Data Layer: Dolt and Beads Storage · fetched 2026-11-19 -->

# Data Layer: Dolt and Beads Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contrib-harnesses/README.md](docs/contrib-harnesses/README.md)
- [docs/contrib-harnesses/polecat-pr-flow/README.md](docs/contrib-harnesses/polecat-pr-flow/README.md)
- [docs/contrib-harnesses/polecat-pr-flow/mol-polecat-work.toml](docs/contrib-harnesses/polecat-pr-flow/mol-polecat-work.toml)
- [docs/contrib-harnesses/polecat-pr-flow/polecat.md](docs/contrib-harnesses/polecat-pr-flow/polecat.md)
- [docs/design/architecture.md](docs/design/architecture.md)
- [docs/design/directives-and-overlays.md](docs/design/directives-and-overlays.md)
- [docs/design/dolt-storage.md](docs/design/dolt-storage.md)
- [docs/design/formula-resolution.md](docs/design/formula-resolution.md)
- [docs/design/mol-mall-design.md](docs/design/mol-mall-design.md)
- [docs/design/property-layers.md](docs/design/property-layers.md)
- [docs/design/scheduler.md](docs/design/scheduler.md)
- [docs/design/witness-at-team-lead.md](docs/design/witness-at-team-lead.md)
- [internal/cmd/dolt.go](internal/cmd/dolt.go)
- [internal/daemon/dolt.go](internal/daemon/dolt.go)
- [internal/daemon/dolt_backoff_test.go](internal/daemon/dolt_backoff_test.go)
- [internal/doctor/migration_check.go](internal/doctor/migration_check.go)
- [internal/doctor/migration_check_test.go](internal/doctor/migration_check_test.go)
- [internal/doltserver/doltserver.go](internal/doltserver/doltserver.go)
- [internal/doltserver/doltserver_test.go](internal/doltserver/doltserver_test.go)

</details>



The Gas Town data layer provides a version-controlled, relational storage system for "Beads" (work units) and "Wisps" (ephemeral messages). It leverages **Dolt**, a SQL database with Git-like versioning capabilities, to ensure data integrity, auditability, and multi-agent concurrency [docs/design/dolt-storage.md:11-16]().

## Dolt SQL Backend

Gas Town uses Dolt as its primary structured storage engine. Unlike traditional SQL databases, Dolt allows the system to branch, merge, and diff the database state. This is critical for managing agent workflows where work may be staged or rolled back [docs/design/dolt-storage.md:171-182]().

### Server vs. Embedded Mode
The system supports two operational modes:
1.  **Server Mode (Default):** A centralized `dolt sql-server` runs on port `3307` [internal/doltserver/doltserver.go:139-140](). This allows multiple agents (Witness, Refinery, Polecats) to connect simultaneously via the MySQL protocol [internal/doltserver/doltserver.go:3-4]().
2.  **Embedded Mode:** Used for local CLI operations where no server is running, though it is limited by single-writer locks [internal/cmd/dolt.go:135-143]().

### Database Topology
All data is centralized in the `.dolt-data/` directory at the Town root [internal/doltserver/doltserver.go:9-17](). Each Rig (e.g., `hq`, `gastown`, `beads`) is provisioned with its own dedicated database within this directory [internal/cmd/dolt.go:33-35](). The daemon manages the server lifecycle, including auto-start and health checks every 30 seconds [internal/daemon/dolt.go:22-26]().

### Dolt and Beads Mapping
The following diagram illustrates how the logical "Beads" system maps to the physical Dolt infrastructure.

**Diagram: Data Layer Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Work Unit (Bead)"] -- "maps to" --> B1["Issue Row"]
        ["Message (Wisp)"] -- "maps to" --> B2["Ignored Issue Row"]
        ["Rig Storage"] -- "maps to" --> B3["Dolt Database"]
    end

    subgraph "Code Entity Space"
        B1 -- "defined in" --> D["internal/beads.Issue"]
        B2 -- "managed via" --> E["dolt_ignore table"]
        B3 -- "managed by" --> F["internal/daemon.DoltServerManager"]
        G[".dolt-data/"] -- "contains" --> B3
    end
```
Sources: [internal/doltserver/doltserver.go:1-27](), [internal/daemon/dolt.go:115-160](), [internal/cmd/dolt.go:20-36](), [docs/design/dolt-storage.md:160-163]()

---

## Beads Storage System

Beads are the fundamental unit of work tracking. The storage layer ensures that every change to a bead is recorded as an event, providing a full audit trail [docs/design/dolt-storage.md:139-141]().

### Data Model
The storage layer manages several primary entities represented in the SQL schema:
*   **Issues:** The core bead record containing `id`, `title`, `status`, `assignee`, and `metadata` JSON [docs/design/dolt-storage.md:103-122]().
*   **Dependencies:** Relationships between beads, such as `blocks` or `parent-child` [docs/design/dolt-storage.md:125-130]().
*   **Events:** A ledger of state transitions and agent audit trails, recording `old_value` and `new_value` [docs/design/dolt-storage.md:141]().
*   **Labels:** Categorization tags associated with beads [docs/design/dolt-storage.md:133-137]().

### Routing and Metadata
Agents locate their database via `metadata.json` files located in their respective `.beads/` directories [internal/doctor/migration_check.go:25-32](). This file specifies the `backend` (dolt), `dolt_mode` (server), and the specific `dolt_database` name [internal/doctor/migration_check.go:149-168]().

**Diagram: Storage Component Interaction**
```mermaid
graph LR
    subgraph "Agent Process"
        H["internal/beads.Store"]
        L["internal/beads.SDK"]
    end

    subgraph "Dolt Infrastructure"
        I["dolt sql-server"]
        J["metadata.json"]
        K[".dolt-data/"]
    end

    H -- "reads config" --> J
    L -- "executes" --> M["bd command"]
    M -- "SQL via MySQL Protocol" --> I
    I -- "persists to" --> K
```
Sources: [internal/doltserver/doltserver.go:1-17](), [internal/doctor/migration_check.go:141-161](), [internal/cmd/dolt.go:135-143](), [docs/design/dolt-storage.md:42-46]()

---

## Lifecycle and Maintenance

Management of the data layer is split between the background Daemon and manual CLI commands.

### 7.1 Dolt Server: Lifecycle and Health Management
The `DoltServerManager` in the daemon handles the automated startup, health probing, and crash restart with exponential backoff [internal/daemon/dolt.go:116-132](). It includes logic to detect "imposter" servers hijacking the port [internal/cmd/dolt.go:89-105]() and handles read-only recovery by restarting the server if write probes fail [internal/cmd/dolt.go:201-215]().
For details, see [Dolt Server: Lifecycle and Health Management](#7.1).

### 7.2 Backup, Compaction, and Dolt Plugins
To prevent database bloat and ensure durability, Gas Town employs a JSONL-based backup system. Maintenance is supported by the `gt dolt init` command which repairs broken workspace configurations [internal/cmd/dolt.go:38-54]() and the `gt compact` suite.
For details, see [Backup, Compaction, and Dolt Plugins](#7.2).

### Migration and Health Checks
The `gt doctor` framework includes a `DoltMetadataCheck` to ensure all rigs are correctly pointed at the centralized server rather than isolated local databases [internal/doctor/migration_check.go:25-45](). The `gt dolt migrate` command facilitates moving legacy local databases from `.beads/dolt/` into the centralized `.dolt-data/` structure [internal/cmd/dolt.go:168-184]().

| Command | Purpose |
| :--- | :--- |
| `gt dolt start` | Manually starts the Dolt SQL server [internal/cmd/dolt.go:56-63]() |
| `gt dolt status` | Checks server connectivity and database list [internal/cmd/dolt.go:109-114]() |
| `gt dolt migrate` | Moves local `.beads/dolt` data to centralized storage [internal/cmd/dolt.go:168-184]() |
| `gt dolt sql` | Opens an interactive SQL shell to the active backend [internal/cmd/dolt.go:135-143]() |
| `gt dolt init-rig` | Initializes a new rig database in the data directory [internal/cmd/dolt.go:145-159]() |

Sources: [internal/cmd/dolt.go:1-200](), [internal/doctor/migration_check.go:1-131](), [internal/daemon/dolt.go:1-160](), [docs/design/dolt-storage.md:58-70]()

---

