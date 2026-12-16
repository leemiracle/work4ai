<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 5 Application Tracking & Lifecycle · fetched 2026-11-19 -->

# Application Tracking & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dedup-tracker.mjs](dedup-tracker.mjs)
- [merge-tracker.mjs](merge-tracker.mjs)
- [normalize-statuses.mjs](normalize-statuses.mjs)
- [templates/states.yml](templates/states.yml)
- [tests/board-title-entities.test.mjs](tests/board-title-entities.test.mjs)
- [tests/states-alias-coverage.test.mjs](tests/states-alias-coverage.test.mjs)
- [tests/system-layer-under-data-root.test.mjs](tests/system-layer-under-data-root.test.mjs)
- [tests/verifiers-plugin-providers.test.mjs](tests/verifiers-plugin-providers.test.mjs)
- [tests/verify-portals-help-flag.test.mjs](tests/verify-portals-help-flag.test.mjs)
- [tracker-parse.mjs](tracker-parse.mjs)
- [verify-pipeline.mjs](verify-pipeline.mjs)
- [verify-portals.mjs](verify-portals.mjs)

</details>



This page provides a high-level overview of the CareerOps application tracking system. The system is designed to manage the end-to-end lifecycle of a job application, from the initial AI evaluation to the final hiring outcome. It uses a local-first, flat-file database (`applications.md`) as the source of truth, supplemented by normalization scripts and integrity verifications [merge-tracker.mjs:3-12](), [verify-pipeline.mjs:3-21]().

## The Canonical Tracker (`applications.md`)

The primary data store for all application activity is `applications.md`. This file is a human-readable Markdown table that tracks key metrics including company, role, score, status, and links to evaluation reports [merge-tracker.mjs:6-12](). 

The system enforces a strict **Data Contract**:
- **System Layer**: Canonical statuses and rules are defined in `templates/states.yml` [templates/states.yml:2-14]().
- **User Layer**: The actual application data lives in the user's data directory, separate from the codebase [tests/system-layer-under-data-root.test.mjs:4-6]().

For details on the flat-file schema and core maintenance scripts, see **[Tracker Data Model & Core Scripts](#5.1)**.

### Lifecycle Statuses
The system uses a set of canonical statuses defined in `templates/states.yml` to track progress. These include `Evaluated`, `Applied`, `Responded`, `Interview`, `Offer`, `Hired`, `Rejected`, `Discarded`, and `SKIP` [templates/states.yml:17-74]().

## System Architecture

The following diagram illustrates how different code entities interact with the application data.

### Data Flow & Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Application Entry"]
        B["Job Evaluation"]
        C["Status Update"]
        D["Follow-up Alert"]
    end

    subgraph "Code Entity Space"
        direction TB
        E[("applications.md<br/>(Source of Truth)")]
        F[("applications.db<br/>(node:sqlite Index)")]
        G["merge-tracker.mjs"]
        H["tracker.mjs"]
        I["set-status.mjs"]
        J["followup-cadence.mjs"]
        K["templates/states.yml"]
    end

    A --> G
    G -- "Atomic Write" --> E
    B --> G
    E -- "Sync" --> H
    H -- "Query/History" --> F
    C --> I
    I -- "Log transition" --> L[("status-log.tsv")]
    I -- "Update Status" --> E
    D --> J
    J -- "Read" --> E
    J -- "Validate" --> K
    
    style E stroke-width:4px
    style F stroke-dasharray: 5 5
```
Sources: [merge-tracker.mjs:3-12](), [tracker-parse.mjs:18-20](), [templates/states.yml:1-14](), [verify-pipeline.mjs:3-21]()

## Subsystems

### 1. Tracker Data Model & Core Scripts
This subsystem manages the storage and indexing of application data. It handles the merging of new evaluations via `merge-tracker.mjs`, which supports multiple TSV formats and fuzzy role matching to prevent duplicates [merge-tracker.mjs:5-15](). It also maintains column parsing through `tracker-parse.mjs` and state consistency [tracker-parse.mjs:6-13]().
- For details, see **[Tracker Data Model & Core Scripts](#5.1)**.

### 2. Status Management & Follow-up Cadence
Once an application is in the tracker, this subsystem manages its progression. `set-status.mjs` is the primary CLI tool for updating application states, while `normalize-statuses.mjs` cleans non-canonical states against `templates/states.yml` [normalize-statuses.mjs:3-10]().
- For details, see **[Status Management & Follow-up Cadence](#5.2)**.

### 3. Pipeline Integrity & Verification
To prevent data corruption, `verify-pipeline.mjs` runs multiple distinct integrity checks, ensuring all statuses are canonical, report links are valid, and no duplicate company/role pairs exist [verify-pipeline.mjs:5-22](). The system also uses `dedup-tracker.mjs` to clean up redundant entries while preserving the most advanced pipeline status [dedup-tracker.mjs:3-8]().
- For details, see **[Pipeline Integrity & Verification](#5.3)**.

### 4. Analytics & Outcome Patterns
This subsystem provides insights into the job search funnel. It analyzes outcome buckets, conversion metrics, and uses verification mechanisms to evaluate process quality and rejection latency.
- For details, see **[Analytics & Outcome Patterns](#5.4)**.

Sources: [merge-tracker.mjs:3-15](), [normalize-statuses.mjs:3-10](), [verify-pipeline.mjs:5-22](), [dedup-tracker.mjs:3-8]()

## Lifecycle Logic

The system ranks statuses by "advancement" to ensure that critical information (like an active interview) is never accidentally overwritten by a lower-ranked status (like a new evaluation) during a merge or dedup operation [dedup-tracker.mjs:48-77]().

### Status Advancement Ranking
| Rank | Status (Canonical) | Description |
| :--- | :--- | :--- |
| 7 | `Hired` | Terminal success; protected from all overrides [dedup-tracker.mjs:60](). |
| 6 | `Offer` | Offer received [templates/states.yml:41-47](). |
| 5 | `Interview` | Active interview process [templates/states.yml:35-40](). |
| 4 | `Responded` | Recruiter contact established [templates/states.yml:29-34](). |
| 3 | `Applied` | Application submitted [templates/states.yml:23-28](). |
| 2 | `Evaluated` | Initial AI assessment completed [templates/states.yml:17-22](). |
| 1 | `Rejected` | Terminal rejection [templates/states.yml:48-54](). |
| 0 | `Discarded` / `SKIP` | Removed from active pipeline [templates/states.yml:55-68](). |

Sources: [dedup-tracker.mjs:48-77](), [templates/states.yml:17-74]()

## Concurrency and Locking
To prevent data loss during simultaneous writes (e.g., automated batch runners and manual CLI commands updating the tracker), the system uses a file-based locking mechanism. Scripts acquire locks via utilities defined in `tracker-utils.mjs` before writing atomically to `applications.md` [merge-tracker.mjs:33](), [dedup-tracker.mjs:19-20]().

Sources: [merge-tracker.mjs:33](), [dedup-tracker.mjs:19-20]()

---

