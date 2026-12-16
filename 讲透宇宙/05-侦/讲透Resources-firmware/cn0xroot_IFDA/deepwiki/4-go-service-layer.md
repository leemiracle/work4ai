<!-- source: DeepWiki mcp.deepwiki.com · repo cn0xroot/IFDA · page 4 Go Service Layer · fetched 2026-11-16 -->

# Go Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROGRESS.md](PROGRESS.md)
- [service/README.md](service/README.md)
- [service/go.mod](service/go.mod)

</details>



The **Go Service Layer** (`ifda-service`) is the orchestration tier of the IFDA hybrid architecture. It acts as a robust wrapper around the Python analysis core, providing a multi-user web interface, a job management system, and persistent storage for analysis results and triage decisions. While the Python core handles the "heavy lifting" of binary reverse engineering and vulnerability detection, the Go service manages the lifecycle of these tasks, concurrency, and data presentation.

```mermaid
graph TD
    subgraph "Go Service (ifda-service)"
        A["Web UI (Alpine.js)"] -- "REST API" --> B["API Handler (api.go)"]
        B -- "Submit" --> C["Worker Pool (job.go)"]
        C -- "Exec Subprocess" --> D["Python Core (ifda.cli)"]
        D -- "@@IFDA@@ Events" --> C
        C -- "Store Report" --> E[("SQLite (reportdb.go)")]
        B -- "Triage Updates" --> F["Triage Store (triage.go)"]
        B -- "Auth/Session" --> G["Auth Store (auth.go)"]
    end
    
    subgraph "Persistence"
        E
        F
        H[("Job Registry (jobs.json)")]
    end
```
**Sources:** [service/README.md:1-19](), [service/api.go:1-50]()

## Core Orchestration Role
The service's primary responsibility is to bridge the gap between the stateless Python CLI and a stateful, multi-user environment. It eliminates the need for a persistent Python daemon by using a subprocess execution model where the Go worker captures real-time progress via a specialized protocol.

- **Subprocess Wrapper**: The service invokes the Python core using `python3 -m ifda.cli analyze --progress` [service/README.md:10-14]().
- **Progress Parsing**: It monitors `stderr` for `@@IFDA@@<json>` lines to update job state without waiting for completion [service/README.md:16-19]().
- **Concurrency Control**: A configurable worker pool manages how many Python instances run simultaneously to prevent CPU exhaustion [service/README.md:30-33]().

## System Architecture & Components

### Job Lifecycle & Worker Pool
The service implements a state machine for analysis tasks: `queued → running → completed | failed | cancelled`. It features a deduplication cache that prevents redundant scans of the same firmware by fingerprinting the target path, size, and modification time.
- For details, see [Job Lifecycle & Worker Pool (#4.2)](#).

### Report Database (SQLite)
Unlike the Python core which outputs flat JSON files, the Go service ingests these reports into a structured SQLite database. This enables high-performance features like server-side pagination, complex filtering (e.g., finding all "Critical" vulnerabilities across all binaries), and statistical aggregation for the dashboard.
- For details, see [Report Database (SQLite)](#4.3).

### Authentication & Security
Access to the service is protected by a built-in authentication system. It supports PBKDF2-based password hashing, session management, and brute-force protection. The service can be seeded with initial credentials via CLI flags.
- For details, see [Authentication & Security (#4.4)](#).

### Triage & Persistence
Triage decisions (e.g., marking a finding as a "False Positive") are decoupled from the raw analysis reports. They are stored in a dedicated `TriageStore` and overlaid onto reports at runtime, ensuring that a decision made on one scan persists even if the firmware is re-scanned later.
- For details, see [Triage Persistence (#4.5)](#).

## Web Interface
The service embeds a single-page application (SPA) built with Alpine.js. This UI provides:
- **Real-time Dashboard**: Visual summaries of vulnerabilities, components, and network services [PROGRESS.md:27-32]().
- **Interactive Findings**: Filtering by severity, confidence, and triage state [service/README.md:103-108]().
- **Binary/Script Analysis**: Deep dives into mitigations (NX, Canary, PIE) and file content previews with syntax highlighting [PROGRESS.md:112-117]().

## Code Entity Map

The following diagram maps high-level service concepts to their specific Go implementations and data structures.

```mermaid
classDiagram
    class JobStore {
        <<service/job.go>>
        +Jobs map[string]*Job
        +Submit(target)
        +Cancel(id)
    }
    class ReportDB {
        <<service/reportdb.go>>
        +Ingest(report)
        +ListFindings(query)
        +GetSummary()
    }
    class AuthStore {
        <<service/auth.go>>
        +CheckLogin(user, pass)
        +CreateSession(user)
    }
    class TriageStore {
        <<service/triage.go>>
        +SetTriage(finding_id, state)
        +GetStates()
    }
    
    JobStore --> ReportDB : "triggers Ingest() on completion"
    JobStore --> TriageStore : "overlays states on GetReport()"
    JobStore ..> AuthStore : "requires session for POST /api/jobs"
```
**Sources:** [service/api.go:1-100](), [service/job.go:1-50](), [service/reportdb.go:1-50](), [service/triage.go:1-30](), [service/auth.go:1-40]()

## Child Pages
- [4.1 REST API Reference](#) — Complete documentation of all endpoints.
- [4.2 Job Lifecycle & Worker Pool](#) — Deep dive into the task execution engine.
- [4.3 Report Database (SQLite)](#) — Schema details and ingestion pipeline.
- [4.4 Authentication & Security](#) — Implementation of the security layer.
- [4.5 Triage Persistence](#) — How triage decisions are tracked and re-applied.

---

