<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/images/02-first-screen-v2.png](docs/images/02-first-screen-v2.png)
- [docs/images/task-run.png](docs/images/task-run.png)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [runner/server.py](runner/server.py)
- [ui/public/logos/deepseek.png](ui/public/logos/deepseek.png)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



Overview of the three-process container architecture (UI, Gateway, Runner), internal communication patterns, and data flow. For deep technical details, refer to the child pages linked throughout this document.

### Process Composition

The HarnessRouter Community Edition runs as a self-contained, all-in-one container supervised by `tini` [Dockerfile:1-9](). The container architecture relies on three primary processes communicating over loopback (`127.0.0.1`), maintaining clear separation between the presentation, orchestration, and execution planes [docker/entrypoint.sh:2-7]().

| Process | Role | Implementation / Source |
| :--- | :--- | :--- |
| **UI (Console)** | Next.js frontend application and authenticated API BFF proxy. | [Dockerfile:30-44]() |
| **Gateway** | UHP implementation, orchestration control plane, and storage management. | [gateway/app.py:1-13]() |
| **Runner** | Sandbox manager, workspace hydrator, and Agent CLI execution engine. | [runner/server.py:1-11]() |

**Process Architecture and Request Flow**

```mermaid
%% Title: Process Architecture and Request Flow
graph TD
    UI["ui/src/lib/harness.ts"] -->|"HTTP BFF Proxy"| GW["gateway/app.py"]
    GW -->|"Loopback Turn Request"| RN["runner/server.py"]
    RN -->|"POSIX Git and Files"| WS["docker/entrypoint.sh"]
    GW --> DB["backing.py SqliteGraphStore"]
```
Sources: [docker/entrypoint.sh:2-7](), [Dockerfile:30-44](), [gateway/app.py:1-13](), [runner/server.py:1-11]()

---

### Privilege Layout and Internal Communication

Communication within the container follows a strict security and permission hierarchy enforced at boot by [docker/entrypoint.sh:9-25](). 

1. **Root Entrypoint & Runner Supervision**: The container entrypoint starts as root to establish the write-wall and manage system-level prerequisites [docker/entrypoint.sh:22-25](). The runner process can switch execution context to isolated per-session user IDs (`20000+`) when `HR_SESSION_UIDS=1` is configured [docker/entrypoint.sh:107-115]().
2. **Client to Gateway**: The Next.js console communicates with the Gateway over loopback [docker/entrypoint.sh:108-109](). In self-hosted mode, internal calls are authenticated via keys generated dynamically at startup [docker/entrypoint.sh:103-105]().
3. **Gateway to Runner**: The Gateway dispatches turn execution tasks to the Runner using loopback HTTP calls pointing to `POOL_MGMT_ENDPOINT` [docker/entrypoint.sh:83-85]().

**Privilege and Process Isolation**

```mermaid
%% Title: Privilege and Process Isolation
graph TD
    ROOT["docker/entrypoint.sh"] -->|Supervises| GW_PROC["gateway/app.py"]
    ROOT -->|Runs as Root| RN_PROC["runner/server.py"]
    RN_PROC -->|Switches UID 20000+| AGENT_CLI["runner/server.py:turn"]
    AGENT_CLI -->|Accesses POSIX Tree| WORKSPACE["HARNESS_WORKSPACE"]
```
Sources: [docker/entrypoint.sh:9-25](), [runner/server.py:90-115]()

---

### Component Overview

#### Gateway
The Gateway acts as the control plane for Harness-as-a-Service, implementing the Unified Harness Protocol (UHP), request routing, credential brokering across vault connections, and event bus orchestration [gateway/app.py:1-13](). 
* For details, see [Gateway](#2.1).

#### Runner
The Runner executes agent CLI processes inside isolated environments, managing turn execution pipelines, workspace hydration and checkpointing, session UID isolation, and event stream normalization [runner/server.py:1-42]().
* For details, see [Runner](#2.2).
  * For supported agent backends, see [Agent Backend Drivers](#2.2.1).
  * For tool integration and MCP servers, see [MCP Bridging, Plugins and Skills](#2.2.2).

#### Storage and Persistence Layer
The storage tier provides a pluggable backing store abstraction supporting graph models, binary blobs, secrets, and workspace file synchronization [gateway/app.py:47-78](). In self-hosted mode, state is persisted in SQLite databases and local filesystem directories [docker/entrypoint.sh:73-76]().
* For details, see [Storage and Persistence Layer](#2.3).

#### Plugs, Browser and SQL Planes
Beyond media handling, the gateway architecture supports specialized tool planes including connected workspace services (`plugs_plane.py`), headless browser automation (`browser_plane.py`), and read-only data querying via the SQL data plane (`sql_plane.py`) [gateway/app.py:48-51]().
* For details, see [Plugs, Browser and SQL Planes](#2.4).

#### Environments
The Environments subsystem manages project files plus `pip`, `npm`, and `apt` dependencies built once and mounted read-only into sessions. This is implemented via [runner/environments.py]() and integrated through gateway endpoints and console management interfaces [runner/server.py:77-78]().
* For details, see [Environments](#2.5).

Sources: [gateway/app.py:1-78](), [runner/server.py:1-42](), [docker/entrypoint.sh:73-76]()

---

