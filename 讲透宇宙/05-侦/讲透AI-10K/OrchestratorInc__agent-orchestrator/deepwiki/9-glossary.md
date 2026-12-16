<!-- source: DeepWiki mcp.deepwiki.com · repo OrchestratorInc/agent-orchestrator · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/internal/daemon/daemon.go](backend/internal/daemon/daemon.go)
- [backend/internal/daemon/lifecycle_wiring.go](backend/internal/daemon/lifecycle_wiring.go)
- [backend/internal/daemon/wiring_test.go](backend/internal/daemon/wiring_test.go)
- [backend/internal/httpd/apispec/openapi.yaml](backend/internal/httpd/apispec/openapi.yaml)
- [backend/internal/httpd/apispec/specgen/build.go](backend/internal/httpd/apispec/specgen/build.go)
- [backend/internal/httpd/controllers/dto.go](backend/internal/httpd/controllers/dto.go)
- [backend/internal/httpd/controllers/sessions.go](backend/internal/httpd/controllers/sessions.go)
- [backend/internal/httpd/controllers/sessions_test.go](backend/internal/httpd/controllers/sessions_test.go)
- [backend/internal/service/session/service.go](backend/internal/service/session/service.go)
- [backend/internal/service/session/service_test.go](backend/internal/service/session/service_test.go)
- [backend/internal/service/session/workspace_files.go](backend/internal/service/session/workspace_files.go)
- [backend/internal/session_manager/manager.go](backend/internal/session_manager/manager.go)
- [backend/internal/session_manager/manager_test.go](backend/internal/session_manager/manager_test.go)
- [frontend/src/api/schema.ts](frontend/src/api/schema.ts)
- [frontend/src/renderer/hooks/useSessionWorkspaceFiles.test.ts](frontend/src/renderer/hooks/useSessionWorkspaceFiles.test.ts)
- [frontend/src/renderer/hooks/useSessionWorkspaceFiles.ts](frontend/src/renderer/hooks/useSessionWorkspaceFiles.ts)
- [frontend/src/renderer/i18n/de.json](frontend/src/renderer/i18n/de.json)
- [frontend/src/renderer/i18n/en.json](frontend/src/renderer/i18n/en.json)
- [frontend/src/renderer/i18n/es.json](frontend/src/renderer/i18n/es.json)
- [frontend/src/renderer/i18n/fr.json](frontend/src/renderer/i18n/fr.json)
- [frontend/src/renderer/i18n/ja.json](frontend/src/renderer/i18n/ja.json)
- [frontend/src/renderer/i18n/ko.json](frontend/src/renderer/i18n/ko.json)
- [frontend/src/renderer/i18n/pt-BR.json](frontend/src/renderer/i18n/pt-BR.json)
- [frontend/src/renderer/i18n/zh-CN.json](frontend/src/renderer/i18n/zh-CN.json)
- [translations/README.de.md](translations/README.de.md)
- [translations/README.es.md](translations/README.es.md)
- [translations/README.fr.md](translations/README.fr.md)
- [translations/README.ja.md](translations/README.ja.md)
- [translations/README.ko.md](translations/README.ko.md)
- [translations/README.pt-BR.md](translations/README.pt-BR.md)
- [translations/README.zh-CN.md](translations/README.zh-CN.md)

</details>



The purpose of this page is to define core terminology specific to the Agent Orchestrator (AO) architecture, mapping high-level natural language concepts to their exact Go and TypeScript code entities, file locations, and implementation mechanisms.

---

## Core Execution & Domain Concepts

### Worker
A **worker** represents the fundamental unit of execution in Agent Orchestrator: a single dedicated coding task driven by an isolated agent instance, operating on its own branch and workspace [README.md:57-61](). Workers are modeled in the backend via session records containing specific metadata flags (`domain.KindWorker`) [backend/internal/session_manager/manager.go:37-48]().

### Project Orchestrator
The **project orchestrator** is a specialized, persistent planning agent that operates at the repository level rather than on a single isolated task [README.md:65-71](). It coordinates product direction, decomposes high-level outcomes into discrete worker tasks, and delegates implementation to individual workers.

### Session Mode & Epoch
A **session epoch** tracks the generation or restart cycle of a running agent process. Because agents undergo teardowns, restarts, or agent-switching sagas, sessions maintain monotonic revision integers and epoch markers to prevent stale message delivery or conflicting state writes [backend/internal/session_manager/manager.go:154-169]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["domain.SessionRecord"] --> B["sessionmanager.Manager"]
    B --> C["database.UpdateSession"]
    B --> D["database.SetSessionHibernated"]
    
    style A stroke:#000,stroke-width:2px
    style B stroke:#000,stroke-width:2px
    style C stroke:#000,stroke-width:2px
    style D stroke:#000,stroke-width:2px
```
*Figure 1: Session Management Data Flow from Natural Language Concepts to Code Entities.*

**Sources:** `README.md:57-71`, `backend/internal/session_manager/manager.go:37-169`

---

## Harnesses, Adapters & Protocols

### Harness
A **harness** refers to the underlying third-party coding agent binary or CLI environment (such as Claude Code, Codex, or Aider) integrated into the local system [README.md:53](). The daemon interacts with harnesses via structured command execution and protocol streams.

### Adapter
An **adapter** is the Go implementation conforming to the agent ports contract (`ports.Agent`) that abstracts a specific harness [backend/internal/session_manager/manager.go:49-55](). Adapters handle process launching, prompt injection, tool-call formatting, and local authentication probing.

### Chat Driver & ACP
A **chat driver** or **ACP (Agent Client Protocol)** driver implements the communication channel bridging AO's internal conversation storage with structured agent message streams [backend/internal/session_manager/manager.go:39](). Drivers map raw terminal output or JSON-RPC protocols into normalized conversation histories.

```mermaid
graph TD
    subcode2["Code Entity Space"]
    W["ports.Agent"] --> X["claudecode.Adapter"]
    W --> Y["codex.Adapter"]
    X --> Z["sessionmanager.Manager"]
    Y --> Z
    
    style W stroke:#000,stroke-width:2px
    style X stroke:#000,stroke-width:2px
    style Y stroke:#000,stroke-width:2px
    style Z stroke:#000,stroke-width:2px
```
*Figure 2: Harness and Adapter Interface Hierarchy.*

**Sources:** `README.md:53`, `backend/internal/session_manager/manager.go:39-55`, `backend/internal/session_manager/manager_test.go:21-30`

---

## Workspaces, State & Infrastructure

### Worktree
A **worktree** refers to a dedicated Git worktree (`git worktree`) provisioned automatically for worker sessions to isolate file modifications and prevent branch collisions [README.md:33](). Git worktrees are managed by the workspace adapter (`gitworktree`) [backend/internal/session_manager/manager_test.go:24]().

### Lifecycle Reducer
The **lifecycle reducer** is the domain logic component responsible for computing session state transitions (e.g., from `active` to `blocked`, `waiting_input`, or `exited`) based on process signals, terminal output heuristics, and API interactions [frontend/src/renderer/i18n/en.json:56-61]().

### Inspector
The **inspector** is a multi-tab panel in the Electron renderer UI (`SessionInspector`) that displays session telemetry, diffs, file explorers, reviews, and embedded browser previews [README.md:61]().

### Mux (Multiplexer)
The **mux** refers to the terminal protocol multiplexer layer (`tmuxbin` or `conpty`) that routes PTY streams between running agent processes, background daemons, and frontend `XtermTerminal` components [backend/internal/session_manager/manager.go:31-32]().

### Cloud Control Plane
The **cloud control plane** (`ao-cloud`) is the optional hosted service layer responsible for orchestrating remote workers, provisioning sandboxes (via integrations like Coder), managing user authentication via WorkOS, and handling repository webhooks [frontend/src/renderer/i18n/en.json:13]().

**Sources:** `README.md:33-61`, `backend/internal/session_manager/manager.go:31-32`, `backend/internal/session_manager/manager_test.go:24`, `frontend/src/renderer/i18n/en.json:13-61`