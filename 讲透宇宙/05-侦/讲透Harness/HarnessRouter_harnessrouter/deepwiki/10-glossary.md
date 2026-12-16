<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docs/environments.md](docs/environments.md)
- [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- [gateway/app.py](gateway/app.py)
- [gateway/tests/test_environments.py](gateway/tests/test_environments.py)
- [protocol/CHANGELOG.md](protocol/CHANGELOG.md)
- [protocol/conformance/README.md](protocol/conformance/README.md)
- [protocol/conformance/pyproject.toml](protocol/conformance/pyproject.toml)
- [protocol/conformance/uhp_conformance/checks.py](protocol/conformance/uhp_conformance/checks.py)
- [protocol/conformance/uhp_conformance/uhp-2026-09-28.schema.json](protocol/conformance/uhp_conformance/uhp-2026-09-28.schema.json)
- [protocol/schema/uhp-2026-09-28.openapi.yaml](protocol/schema/uhp-2026-09-28.openapi.yaml)
- [protocol/schema/uhp-2026-09-28.schema.json](protocol/schema/uhp-2026-09-28.schema.json)
- [protocol/versions/2026-09-28/environments.md](protocol/versions/2026-09-28/environments.md)
- [runner/environments.py](runner/environments.py)
- [runner/server.py](runner/server.py)
- [runner/tests/test_environments.py](runner/tests/test_environments.py)
- [ui/src/app/(app)/integrations/page.tsx](ui/src/app/(app)/integrations/page.tsx)
- [ui/src/app/v2.css](ui/src/app/v2.css)
- [ui/src/components/HarnessSettings.tsx](ui/src/components/HarnessSettings.tsx)
- [ui/src/components/revamp/Shell.tsx](ui/src/components/revamp/Shell.tsx)
- [ui/src/lib/edition.ts](ui/src/lib/edition.ts)
- [ui/src/lib/harness.ts](ui/src/lib/harness.ts)

</details>



This glossary defines the fundamental domain objects, technical abbreviations, and codebase-specific concepts used throughout the HarnessRouter project. It provides a detailed reference for onboarding engineers to understand how core ideas map to code artifacts, their implementation, and the system's architecture.

---

## Core Domain Entities

### Harness
A **Harness** is a persistent configuration object representing an agent template. It defines the agent backend (such as Claude Code or Codex), the default model to use, system prompts, MCP servers, built-in skills, and optionally plugins. Custom harnesses can extend or override the out-of-the-box harnesses.

- **Implementation Details:**
  - Harness data is fully managed on the server side and not hardcoded in the UI.
  - The `CustomHarness` interface declares fields including `id`, `name`, `base` (base harness id), `defaultModel`, `systemPrompt`, `skills`, and `mcpServers`.
  - Built-in harnesses are called "OOB" (Out-of-the-box) and delivered with known backends and models.
  - Plugins are integrated with a harness additively, without duplicating MCP servers or skills, to avoid conflicts.
- **Key Code References:**
  - `CustomHarness` and related types: [ui/src/lib/harness.ts:36-66]()
  - OOB harness definitions: [ui/src/lib/harness.ts:73-88]()
  - Server is authoritative for harness data: [ui/src/lib/harness.ts:1-8]()

---

### Task
A **Task** represents a single unit of work executed by an agent harness. It is the actionable entity that a user interacts with (e.g., "Fix the login bug"). Tasks are containers of one or more sessions that capture the conversational state.

- **Behavior:**
  - A client initiates a Task with inputs, which runs against a Harness and selected model.
  - Task execution spans one or more **Sessions**, capturing conversation states and workspace changes.
- **Code Reference:**
  - Used by the UHP conformance test suite to verify agent interoperability: [protocol/conformance/uhp_conformance/checks.py:40-40]()

---

### Session
A **Session** is the isolated runtime context for a Task execution. It encapsulates the workspace (filesystem), all conversation turns, and execution state.

- **Isolation Mechanisms:**
  - In hosted deployments, each Session is a Hyper-V-isolated container allocated by the ACA Dynamic Sessions pool.
  - In self-hosted environments, Sessions use UID isolation where each session’s processes run as a unique OS user, enforcing a "write-wall".
- **Persistent State:**
  - Session metadata and state live externally in VectorGraph (gateway).
  - Session workspace lives on POSIX filesystems, under a root defined by `HARNESS_WORKSPACE` (default `/workspace`).
- **Code References:**
  - Session state externalization: [gateway/app.py:9-10]()
  - Session workspace and UID isolation: [runner/server.py:90-119]()

---

### Turn
A **Turn** is a single interaction within a Session, corresponding to one request/response cycle between client and agent. A Turn includes sending a prompt and streaming back the sequence of events until completion or cancellation.

- **Key Details:**
  - Turns are proxied from the Gateway into the Runner, which runs the agent CLI backend.
  - Events from multiple backends are normalized into a canonical event schema.
- **Code References:**
  - Gateway proxy and turn routing: [gateway/app.py:4-6]()
  - Backend CLI invocation and event normalization: [runner/server.py:9-10]()

---

### Workspace
The **Workspace** is the agent's working directory, typically a local POSIX filesystem workspace containing the source code, `.git` version control folder, and temporary output files.

- **Details:**
  - The Runner maintains the workspace under `/workspace/{session_id}` or a UID-specific directory.
  - Workspaces can be checkpointed (saved) and hydrated (restored) from tarball archives.
- **Code References:**
  - Workspace root path: [runner/server.py:90]()
  - Workspace checkpoint/hydrate logic: [runner/server.py:124-126]()
  - Workspace file abstractions in tests: [gateway/tests/test_media_mcp.py:35]()

---

### Skill
A **Skill** is a packaged set of capabilities (scripts, tools, or documentation) installable into a Harness to enhance functionality.

- **Usage:**
  - Skills can be defined inline or offloaded as blobs, resolved on demand.
  - Skills participate in the UHP plugin system and are validated by the conformance suite.
- **Code References:**
  - Skill type definition and management: [ui/src/lib/harness.ts:47]()
  - Skill folder round-trip conformance: [protocol/conformance/README.md:105-108]()

---

## System Components and Abbreviations

### UHP (Unified Harness Protocol)
The open HTTP standard defining how clients interact with HarnessRouter-compatible servers to manage tasks, sessions, harnesses, plugins, and media.

- **Features:**
  - Version negotiation.
  - Streaming event model.
  - Optional capabilities (files IO, session listing, harness management, plugins).
- **References:**
  - Protocol conformance suite documentation: [protocol/conformance/README.md:1-107]()

---

### Gateway
The stateless control plane of HarnessRouter.

- **Responsibilities:**
  - Allocates isolated Sessions from the ACA pool.
  - Brokers credentials securely via Vault.
  - Proxies Turn requests to Runner.
  - Externalizes session state to VectorGraph.
- **Implementation:**
  - Written in FastAPI.
  - Uses pluggable backing stores (VectorGraph or local SQLite).
- **Code Reference:**
  - Main app and control flow: [gateway/app.py:1-140]()

---

### Runner
The execution engine running inside an isolated sandbox per Session.

- **Responsibilities:**
  - Runs the agent CLI backends.
  - Manages workspace hydration, checkpointing, and workspace-level isolation.
  - Supports multiple backends (claude-code, codex, hermes, pi, dsh).
  - Ensures process-level UID isolation or per-session sandbox according to deployment.
- **Code Reference:**
  - Runner server implementation: [runner/server.py:1-128]()

---

### MCP (Model Context Protocol)
A protocol to connect agents to external tooling and data sources via servers exposing tools over HTTP or stdio.

- **Use in HarnessRouter:**
  - Harnesses declare MCP servers as tools.
  - Plugins may embed MCP servers (local processes).
  - The media subsystem exposes an MCP server interface for multi-modal generation.
- **Code References:**
  - MCP server interface type: [ui/src/lib/harness.ts:31-34]()
  - Media MCP server implementation: [gateway/media_plane.py:5-8]()
  - Database MCP tests: [gateway/tests/test_database_mcp.py:1]()

---

### Media Plane
Subsystem handling multi-modal media generation (image, video, speech).

- **Features:**
  - Capability-driven provider selection.
  - Candidate filtering based on policy, quota, and capability.
  - Integration with external providers like TokenRouter, Vercel.
  - Manages asynchronous media jobs and timelines.
- **Code Reference:**
  - Media plane core logic: [gateway/media_plane.py:1-121]()
  - Media MCP server and canvas integration: [gateway/media_plane.py:40-54]()
  - Media plane test coverage: [gateway/tests/test_media_mcp.py:1-17]()

---

## Technical Terms

| Term            | Definition                                                                                                      | Code Source                           |
| ----------------| ----------------------------------------------------------------------------------------------------------------|-------------------------------------|
| **Backing**     | Pluggable storage abstraction layer for graph, blob, and secrets stores.                                     | [gateway/app.py:75-77]()             |
| **Hydrate**     | Restoring a workspace from a checkpoint archive (tarball).                                                  | [runner/server.py:124-126]()         |
| **Checkpoint**  | Serialized archive of workspace and agent state for durability and reuse.                                     | [runner/server.py:124-126]()         |
| **Quarantine**  | Temporarily disabling a media model/provider candidate after billable failures to prevent further usage.      | [gateway/media_plane.py:107-111]()   |
| **Spool**       | Temporary disk location used for intermediate storage during long-running file or checkpoint transfers.       | [runner/server.py:124-126]()         |
| **OOB**         | "Out-of-the-box" built-in harnesses installed with the system.                                              | [ui/src/lib/harness.ts:73-88]()      |
| **OpsDrops**    | Cumulative drop counter with rate-limited logging for lossy paths (e.g., billing event failures).             | [gateway/app.py:84-99]()              |
| **Write-Wall**  | Security boundary enforcing session workspace ownership at the OS UID level to prevent cross-session access. | [runner/server.py:103-116]()          |

---

## Conceptual Architecture Mapping

### Mapping User Intent to Code Entities

This diagram shows how the user's high-level interaction cascades down through system components and code artifacts.

```mermaid
flowchart TD
    User[("User (UI)")] -->|Clicks "Run Task"| TaskPage["ui/src/app/(app)/tasks/page.tsx"]
    TaskPage -->|HTTP POST /v1/responses| Gateway["gateway/app.py"]
    Gateway -->|Lookup Harness| BackingStore["backing.py (GraphStore / Local)"]
    Gateway -->|Proxy Turn request| Runner["runner/server.py"]
    Runner -->|Spawn CLI| AgentProcess["Agent CLI backend (claude, codex, pi, etc.)"]
    AgentProcess -->|Reads/Writes| Workspace["/data/workspaces/{session_id}"]

    subgraph "Natural Language Space"
        User
    end

    subgraph "Code Entity Space"
        TaskPage
        Gateway
        BackingStore
        Runner
        AgentProcess
        Workspace
    end
```
**Sources:** [gateway/app.py:4-10](), [runner/server.py:90](), [gateway/app.py:75-77](), [ui/src/lib/harness.ts:73-88]()

---

### Media Capability to Provider Resolution

This diagram maps how a media generation request flows through the Media Plane and onto an external provider.

```mermaid
flowchart LR
    Agent[("Agent (Tool Call)")] -->|generate_video(prompt)| MediaMCP["gateway/media_plane.py (Media MCP Server)"]
    MediaMCP -->|Lookup Capability| MediaCatalog["gateway/media_catalog.json"]
    MediaCatalog -->|Candidate Selection| CandidateSelection["gateway/media_plane.py (Candidate Selection Logic)"]
    CandidateSelection -->|Check Credentials| VaultService["backing.py (SecretStore)"]
    CandidateSelection -->|POST /generations| ProviderAPI["External Provider APIs (TokenRouter, Vercel, etc.)"]

    subgraph "Code Entities"
        MediaMCP
        MediaCatalog
        CandidateSelection
        VaultService
    end
```
**Sources:** [gateway/media_plane.py:14-19](), [gateway/media_catalog.json:45-53](), [gateway/app.py:75-77]()

---

## Configuration Constants and Environment Variables

| Name                   | Description                                                                                      | File Reference                 |
|------------------------|------------------------------------------------------------------------------------------------|-------------------------------|
| `HR_DATA_DIR`          | Root directory for application data volume (default `/data`).                                  | [docker/entrypoint.sh:29-29]() |
| `HARNESS_WORKSPACE`    | Directory for session workspaces, usually `$HR_DATA_DIR/workspaces`.                           | [docker/entrypoint.sh:35-36]() |
| `HR_BACKING`           | Selects backing store implementation — `vg` (VectorGraph) or `local` (SQLite + FS).           | [docker/entrypoint.sh:74-74]() |
| `POOL_MGMT_ENDPOINT`   | Endpoint for ACA Dynamic Sessions pool management.                                             | [gateway/app.py:56-56]()       |
| `VAULT_URL`            | URL of the Vault service for credential brokering.                                            | [gateway/app.py:57-57]()       |
| `VG_GATEWAY_URL`       | URL of the VectorGraph gateway for session state.                                             | [gateway/app.py:59-59]()       |
| `BILLING_HARVEST_URL`  | URL to the billing harvest service for usage metering.                                        | [gateway/app.py:63-63]()       |
| `ENGINE_URL`           | Base URL for engine environment used for pricing fetch.                                       | [gateway/app.py:68-68]()       |
| `HR_SANDBOX_PER_SESSION` | Enables per-session container sandbox isolation (ACA Dynamic Sessions).                     | [runner/server.py:96-99]()     |
| `HR_SESSION_UIDS`      | Enables per-session UID isolation for the processes inside the Runner.                         | [runner/server.py:103-119]()   |

---

## References and Further Reading

- Gateway main: [gateway/app.py](gateway/app.py)
- Runner main: [runner/server.py](runner/server.py)
- Harness types: [ui/src/lib/harness.ts](ui/src/lib/harness.ts)
- Media plane: [gateway/media_plane.py](gateway/media_plane.py)
- UHP Protocol Conformance Suite and Specification: [protocol/conformance/README.md](protocol/conformance/README.md)
- Self-hosting setup guide: [docs/self-hosting-guide.md](docs/self-hosting-guide.md)
- Docker Entrypoint and Privilege Model: [docker/entrypoint.sh](docker/entrypoint.sh)

---

This glossary offers a foundation to understand the core concepts and code entities of HarnessRouter. For more detailed subsystem explanations, see corresponding wiki pages under System Architecture, UHP Specification, and User Interface.

**Sources:**  
[gateway/app.py:1-140](), [runner/server.py:1-128](), [ui/src/lib/harness.ts:1-88](), [gateway/media_plane.py:1-121](), [docker/entrypoint.sh:1-113](), [protocol/conformance/README.md:1-107]()