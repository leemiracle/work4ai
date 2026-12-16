<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · extra page Admin / Core API Surface · fetched 2026-12-14 -->

# Admin / Core API Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/agents-api/admin-api.md](contracts/agents-api/admin-api.md)
- [contracts/agents-api/core-metrics.md](contracts/agents-api/core-metrics.md)
- [contracts/agents-api/core.openapi.yaml](contracts/agents-api/core.openapi.yaml)
- [contracts/agents-api/sessions-events.md](contracts/agents-api/sessions-events.md)
- [contracts/agents-api/zh/admin-api.md](contracts/agents-api/zh/admin-api.md)
- [contracts/agents-api/zh/core-metrics.md](contracts/agents-api/zh/core-metrics.md)
- [contracts/agents-api/zh/harness-catalog.md](contracts/agents-api/zh/harness-catalog.md)
- [contracts/agents-api/zh/sessions-events.md](contracts/agents-api/zh/sessions-events.md)
- [docs/zh/api/public-agent-api.md](docs/zh/api/public-agent-api.md)
- [packages/agents-client/src/generated/core-api.ts](packages/agents-client/src/generated/core-api.ts)
- [services/core/internal/api/admin_resources.go](services/core/internal/api/admin_resources.go)
- [services/core/internal/persistence/postgres/sessionpg/admin.go](services/core/internal/persistence/postgres/sessionpg/admin.go)
- [services/core/internal/persistence/postgres/sessionpg/admin_test.go](services/core/internal/persistence/postgres/sessionpg/admin_test.go)

</details>



This page details the administrative API surface of OpenAgentCore, accessible via the `/core/v1` endpoint. This API is designed for managing the OpenAgentCore installation, including projects, API keys, resource management, sandbox deployments, monitoring, and auditing. It is primarily consumed by the Web console for signed-in administrators and by operators scripting on the Core host. Applications should **never** call the `/core/v1` API; they interact with the system through the public Agents API (`/v1`).

The API contract is defined in `contracts/agents-api/core.openapi.yaml` [contracts/agents-api/core.openapi.yaml](). Further details and usage instructions are provided in `contracts/agents-api/admin-api.md` [contracts/agents-api/admin-api.md]().

## Authentication

All requests to `/core/v1` require authentication using a Core key. This key is a bearer token provided in the `Authorization` header [contracts/agents-api/admin-api.md:10-11]().

- Core validates the SHA-256 hash of the provided bearer token against the Core key digest loaded from `generated/core-key-digests.json` [contracts/agents-api/admin-api.md:12-13]().
- The Core key is exclusively for `/core/v1` access. Project API keys will receive a `401` error here, and the Core key will receive a `401` on `/v1` and `/api/v1` endpoints [contracts/agents-api/admin-api.md:15]().
- An optional `X-Core-Console-Actor` header can be sent to label the caller for audit purposes, but it is not used for authorization [contracts/agents-api/admin-api.md:16-17]().

## API Routes and Endpoints

The `/core/v1` API exposes a variety of endpoints for administrative tasks. These routes are handled by the `Handler` struct in `services/core/internal/api/admin_resources.go` [services/core/internal/api/admin_resources.go:15-19]().

### Core-Wide Endpoints

These endpoints provide information and management capabilities for the entire Core installation, not specific to a project.

| Route | Purpose | OpenAPI Definition |
|---|---|---|
| `GET /metrics` | Reports Core's operational health, including process, execution, database, and job metrics. | `#/paths/~1core~1v1~1metrics` [contracts/agents-api/core.openapi.yaml]() |
| `GET /summary` | Provides session counts and usage aggregated by Project, Agent, or API key. | `#/paths/~1core~1v1~1summary` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/runtime-observations` | Lists current runtime observations across all sandboxes. | `#/paths/~1core~1v1~1sandbox~1runtime-observations` [contracts/agents-api/core.openapi.yaml]() |
| `GET /audit-log` | Retrieves a log of administrator write operations. | `#/paths/~1core~1v1~1audit-log` [contracts/agents-api/core.openapi.yaml]() |
| `GET /request-logs` | Provides a diagnostic log of recent public (`/v1`) and administration (`/core/v1`) HTTP requests. | `#/paths/~1core~1v1~1request-logs` [contracts/agents-api/core.openapi.yaml]() |
| `GET /harnesses` | Lists enabled harnesses and their default model configurations. | `#/paths/~1core~1v1~1harnesses` [contracts/agents-api/core.openapi.yaml]() |
| `GET /harnesses/{harness}/model-configuration` | Retrieves the deployment default model for a specific harness. | `#/paths/~1core~1v1~1harnesses~1{harness}~1model-configuration` [contracts/agents-api/core.openapi.yaml]() |
| `GET /installation` | Provides facts about the Core installation, such as public URL, API base URL, and source commit. | `#/paths/~1core~1v1~1installation` [contracts/agents-api/core.openapi.yaml]() |
| `GET /workspace-storage` | Reads the selected independent workspace filesystem configuration. | `#/paths/~1core~1v1~1workspace-storage` [contracts/agents-api/core.openapi.yaml]() |
| `PUT /workspace-storage` | Selects and configures the independent workspace filesystem. | `#/paths/~1core~1v1~1workspace-storage` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/deployment` | Retrieves sandbox provider, resources, runtime, and idle suspension policy. | `#/paths/~1core~1v1~1sandbox~1deployment` [contracts/agents-api/core.openapi.yaml]() |
| `POST /sandbox/deployment/reset` | Resets the sandbox deployment. | `#/paths/~1core~1v1~1sandbox~1deployment~1reset` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/providers/{provider}/discovery` | Discovers provider-specific configurations, such as E2B templates. | `#/paths/~1core~1v1~1sandbox~1providers~1{provider}~1discovery` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/enrollment-tokens` | Manages node enrollment tokens. | `#/paths/~1core~1v1~1sandbox~1enrollment-tokens` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/nodes` | Lists nodes and their allocations and host history. | `#/paths/~1core~1v1~1sandbox~1nodes` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/nodes/{node_id}` | Retrieves details for a specific node. | `#/paths/~1core~1v1~1sandbox~1nodes~1{node_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/nodes/{node_id}/allocations` | Lists allocations for a specific node. | `#/paths/~1core~1v1~1sandbox~1nodes~1{node_id}~1allocations` [contracts/agents-api/core.openapi.yaml]() |

Sources:
- `contracts/agents-api/admin-api.md` []()
- `contracts/agents-api/core.openapi.yaml` []()
- `services/core/internal/api/admin_resources.go` []()

### Project-Specific Endpoints

These endpoints manage resources within a specific project, identified by `{project_id}`. The `adminResourceScope` middleware [services/core/internal/api/admin_resources.go:21-29]() extracts the `project_id` from the request path and sets it in the request context for downstream handlers.

| Route | Purpose | OpenAPI Definition |
|---|---|---|
| `GET /projects` | Lists all projects. | `#/paths/~1core~1v1~1projects` [contracts/agents-api/core.openapi.yaml]() |
| `POST /projects` | Creates a new project. | `#/paths/~1core~1v1~1projects` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}` | Retrieves details for a specific project. | `#/paths/~1core~1v1~1projects~1{project_id}` [contracts/agents-api/core.openapi.yaml]() |
| `POST /projects/{project_id}` | Renames a project. | `#/paths/~1core~1v1~1projects~1{project_id}` [contracts/agents-api/core.openapi.yaml]() |
| `POST /projects/{project_id}/archive` | Archives a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1archive` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/keys` | Lists API keys for a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1keys` [contracts/agents-api/core.openapi.yaml]() |
| `POST /projects/{project_id}/keys` | Issues a new API key for a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1keys` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/keys/{key_id}` | Retrieves details for a specific API key. | `#/paths/~1core~1v1~1projects~1{project_id}~1keys~1{key_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/keys/{key_id}` | Deletes an API key. | `#/paths/~1core~1v1~1projects~1{project_id}~1keys~1{key_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/agents` | Lists agents within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1agents` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/agents/{agent_id}` | Retrieves details for a specific agent. | `#/paths/~1core~1v1~1projects~1{project_id}~1agents~1{agent_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/agents/{agent_id}` | Deletes an agent. | `#/paths/~1core~1v1~1projects~1{project_id}~1agents~1{agent_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/environment-templates` | Lists environment templates within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1environment-templates` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/environment-templates/{environment_template_id}` | Retrieves details for a specific environment template. | `#/paths/~1core~1v1~1projects~1{project_id}~1environment-templates~1{environment_template_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/environment-templates/{environment_template_id}` | Deletes an environment template. | `#/paths/~1core~1v1~1projects~1{project_id}~1environment-templates~1{environment_template_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills` | Lists skills within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills/{skill_id}` | Retrieves details for a specific skill. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/skills/{skill_id}` | Deletes a skill. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills/{skill_id}/content` | Retrieves the content of a skill. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}~1content` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills/{skill_id}/versions` | Lists versions of a skill. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}~1versions` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills/{skill_id}/versions/{version}` | Retrieves details for a specific skill version. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}~1versions~1{version}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/skills/{skill_id}/versions/{version}` | Deletes a skill version. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}~1versions~1{version}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills/{skill_id}/versions/{version}/content` | Retrieves the content of a skill version. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}~1versions~1{version}~1content` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/files` | Lists source files within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1files` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/files/{file_id}` | Retrieves details for a specific source file. | `#/paths/~1core~1v1~1projects~1{project_id}~1files~1{file_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/files/{file_id}` | Deletes a source file. | `#/paths/~1core~1v1~1projects~1{project_id}~1files~1{file_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/vaults` | Lists vaults within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/vaults/{vault_id}` | Retrieves details for a specific vault. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults~1{vault_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/vaults/{vault_id}` | Deletes a vault. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults~1{vault_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/vaults/{vault_id}/credentials` | Lists credentials within a vault. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults~1{vault_id}~1credentials` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/vaults/{vault_id}/credentials/{credential_id}` | Retrieves details for a specific credential. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults~1{vault_id}~1credentials~1{credential_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/vaults/{vault_id}/credentials/{credential_id}` | Deletes a credential. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults~1{vault_id}~1credentials~1{credential_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions` | Lists sessions within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}` | Retrieves details for a specific session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/diagnostics` | Retrieves diagnostics for a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1diagnostics` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/turns/{turn_id}/diagnostics` | Retrieves diagnostics for a specific turn within a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1turns~1{turn_id}~1diagnostics` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/sessions/{session_id}` | Deletes a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}` [contracts/agents-api/core.openapi.yaml]() |
| `POST /projects/{project_id}/sessions/{session_id}/archive` | Archives a hosted session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1archive` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/archive` | Retrieves a session archive. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1archive` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/turns` | Lists turns within a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1turns` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/turns/{turn_id}` | Retrieves details for a specific turn. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1turns~1{turn_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/items` | Lists items within a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1items` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/artifacts` | Lists artifacts for a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1artifacts` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}` | Retrieves details for a specific artifact. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1artifacts~1{artifact_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}` | Deletes an artifact. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1artifacts~1{artifact_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}/content` | Retrieves the content of an artifact. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1artifacts~1{artifact_id}~1content` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/execution-configuration` | Retrieves the frozen model, harness, and provider selection for a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1execution-configuration` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/runtime-observation` | Retrieves current runtime observations for a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1runtime-observation` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/runtime-history` | Retrieves stored runtime history for a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1runtime-history` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/resource-owners` | Identifies which API key created a resource. | `#/paths/~1core~1v1~1projects~1{project_id}~1resource-owners` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/write-operations` | Lists write operations by each API key. | `#/paths/~1core~1v1~1projects~1{project_id}~1write-operations` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/environments/{environment_id}/installation` | Provides installation commands for a `self_hosted` environment. | `#/paths/~1core~1v1~1projects~1{project_id}~1environments~1{environment_id}~1installation` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/environments/{environment_id}/executor-credentials` | Manages executor credentials for a `self_hosted` environment. | `#/paths/~1core~1v1~1projects~1{project_id}~1environments~1{environment_id}~1executor-credentials` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/environments/{environment_id}/executor-credentials/{key_id}` | Retrieves details for a specific executor credential. | `#/paths/~1core~1v1~1projects~1{project_id}~1environments~1{environment_id}~1executor-credentials~1{key_id}` [contracts/agents-api/core.openapi.yaml]() |

Sources:
- `contracts/agents-api/admin-api.md` []()
- `contracts/agents-api/core.openapi.yaml` []()
- `services/core/internal/api/admin_resources.go` []()

### Admin API Surface Diagram

The following diagram illustrates the relationship between the administrative API endpoints and the underlying data structures and services.

```mermaid
graph TD
    subgraph "Admin API Surface (/core/v1)"
        A[GET /metrics] --> CM(Core Metrics)
        B[GET /summary] --> AS(Admin Summary)
        C[GET /sandbox/runtime-observations] --> ARTO(Admin Runtime Observations)
        D[GET /audit-log] --> AAO(Admin Audit Operations)
        E[GET /request-logs] --> RQL(Request Log)
        F[GET /harnesses] --> CHL(Core Harness List)
        G[GET /harnesses/{harness}/model-configuration] --> HMC(Harness Model Configuration)
        H[GET /installation] --> IF(Installation Facts)
        I[GET/PUT /workspace-storage] --> WS(Workspace Storage)
        J[GET /sandbox/deployment] --> SD(Sandbox Deployment)
        K[POST /sandbox/deployment/reset] --> SD
        L[GET /sandbox/providers/{provider}/discovery] --> SPD(Sandbox Provider Discovery)
        M[GET /sandbox/enrollment-tokens] --> SET(Sandbox Enrollment Tokens)
        N[GET /sandbox/nodes] --> SN(Sandbox Nodes)
        O[GET /sandbox/nodes/{node_id}] --> SN
        P[GET /sandbox/nodes/{node_id}/allocations] --> SN
        Q[GET /projects] --> PList(Project List)
        R[POST /projects] --> PCreate(Project Create)
        S[GET /projects/{project_id}] --> PGet(Project Get)
        T[POST /projects/{project_id}] --> PRename(Project Rename)
        U[POST /projects/{project_id}/archive] --> PArchive(Project Archive)
        V[GET /projects/{project_id}/keys] --> PKList(Project Key List)
        W[POST /projects/{project_id}/keys] --> PKIssue(Project Key Issue)
        X[GET /projects/{project_id}/keys/{key_id}] --> PKGet(Project Key Get)
        Y[DELETE /projects/{project_id}/keys/{key_id}] --> PKDelete(Project Key Delete)
        Z[GET /projects/{project_id}/agents] --> AList(Agent List)
        AA[GET /projects/{project_id}/agents/{agent_id}] --> AGet(Agent Get)
        AB[DELETE /projects/{project_id}/agents/{agent_id}] --> ADelete(Agent Delete)
        AC[GET /projects/{project_id}/environment-templates] --> ETList(Environment Template List)
        AD[GET /projects/{project_id}/environment-templates/{environment_template_id}] --> ETGet(Environment Template Get)
        AE[DELETE /projects/{project_id}/environment-templates/{environment_template_id}] --> ETDelete(Environment Template Delete)
        AF[GET /projects/{project_id}/skills] --> SList(Skill List)
        AG[GET /projects/{project_id}/skills/{skill_id}] --> SGet(Skill Get)
        AH[DELETE /projects/{project_id}/skills/{skill_id}] --> SDelete(Skill Delete)
        AI[GET /projects/{project_id}/skills/{skill_id}/content] --> SContent(Skill Content)
        AJ[GET /projects/{project_id}/skills/{skill_id}/versions] --> SVList(Skill Version List)
        AK[GET /projects/{project_id}/skills/{skill_id}/versions/{version}] --> SVGet(Skill Version Get)
        AL[DELETE /projects/{project_id}/skills/{skill_id}/versions/{version}] --> SVDelete(Skill Version Delete)
        AM[GET /projects/{project_id}/skills/{skill_id}/versions/{version}/content] --> SVContent(Skill Version Content)
        AN[GET /projects/{project_id}/files] --> FList(File List)
        AO[GET /projects/{project_id}/files/{file_id}] --> FGet(File Get)
        AP[DELETE /projects/{project_id}/files/{file_id}] --> FDelete(File Delete)
        AQ[GET /projects/{project_id}/vaults] --> VList(Vault List)
        AR[GET /projects/{project_id}/vaults/{vault_id}] --> VGet(Vault Get)
        AS[DELETE /projects/{project_id}/vaults/{vault_id}] --> VDelete(Vault Delete)
        AT[GET /projects/{project_id}/vaults/{vault_id}/credentials] --> CList(Credential List)
        AU[GET /projects/{project_id}/vaults/{vault_id}/credentials/{credential_id}] --> CGet(Credential Get)
        AV[DELETE /projects/{project_id}/vaults/{vault_id}/credentials/{credential_id}] --> CDelete(Credential Delete)
        AW[GET /projects/{project_id}/sessions] --> SesList(Session List)
        AX[GET /projects/{project_id}/sessions/{session_id}] --> SesGet(Session Get)
        AY[GET /projects/{project_id}/sessions/{session_id}/diagnostics] --> SesDiag(Session Diagnostics)
        AZ[GET /projects/{project_id}/sessions/{session_id}/turns/{turn_id}/diagnostics] --> TurnDiag(Turn Diagnostics)
        BA[DELETE /projects/{project_id}/sessions/{session_id}] --> SesDelete(Session Delete)
        BB[POST /projects/{project_id}/sessions/{session_id}/archive] --> SesArchive(Session Archive)
        BC[GET /projects/{project_id}/sessions/{session_id}/archive] --> SesArchiveGet(Session Archive Get)
        BD[GET /projects/{project_id}/sessions/{session_id}/turns] --> TurnList(Turn List)
        BE[GET /projects/{project_id}/sessions/{session_id}/turns/{turn_id}] --> TurnGet(Turn Get)
        BF[GET /projects/{project_id}/sessions/{session_id}/items] --> ItemList(Item List)
        BG[GET /projects/{project_id}/sessions/{session_id}/artifacts] --> ArtList(Artifact List)
        BH[GET /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}] --> ArtGet(Artifact Get)
        BI[DELETE /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}] --> ArtDelete(Artifact Delete)
        BJ[GET /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}/content] --> ArtContent(Artifact Content)
        BK[GET /projects/{project_id}/sessions/{session_id}/execution-configuration] --> SesExecConfig(Session Execution Configuration)
        BL[GET /projects/{project_id}/sessions/{session_id}/runtime-observation] --> SesRTO(Session Runtime Observation)
        BM[GET /projects/{project_id}/sessions/{session_id}/runtime-history] --> SesRTH(Session Runtime History)
        BN[GET /projects/{project_id}/resource-owners] --> RO(Resource Owners)
        BO[GET /projects/{project_id}/write-operations] --> WO(Write Operations)
        BP[GET /projects/{project_id}/environments/{environment_id}/installation] --> EnvInstall(Environment Installation)
        BQ[GET /projects/{project_id}/environments/{environment_id}/executor-credentials] --> EnvExecCred(Environment Executor Credentials)
        BR[GET /projects/{project_id}/environments/{environment_id}/executor-credentials/{key_id}] --> EnvExecCredGet(Environment Executor Credential Get)
    end

    subgraph "Core Internal Services"
        DB[(PostgreSQL Database)]
        ExecEngine[Execution Engine]
        SandboxMgr[Sandbox Manager]
        AuditLog[Audit Log Service]
        MetricsSvc[Metrics Service]
        RequestLogSvc[Request Log Service]
    end

    CM --> MetricsSvc
    AS --> DB
    ARTO --> SandboxMgr
    AAO --> AuditLog
    RQL --> RequestLogSvc
    CHL --> ExecEngine
    HMC --> ExecEngine
    IF --> DB
    WS --> DB
    SD --> SandboxMgr
    SPD --> SandboxMgr
    SET --> SandboxMgr
    SN --> SandboxMgr
    PList --> DB
    PCreate --> DB
    PGet --> DB
    PRename --> DB
    PArchive --> DB
    PKList --> DB
    PKIssue --> DB
    PKGet --> DB
    PKDelete --> DB
    AList --> DB
    AGet --> DB
    ADelete --> DB
    ETList --> DB
    ETGet --> DB
    ETDelete --> DB
    SList --> DB
    SGet --> DB
    SDelete --> DB
    SContent --> DB
    SVList --> DB
    SVGet --> DB
    SVDelete --> DB
    SVContent --> DB
    FList --> DB
    FGet --> DB
    FDelete --> DB
    VList --> DB
    VGet --> DB
    VDelete --> DB
    CList --> DB
    CGet --> DB
    CDelete --> DB
    SesList --> DB
    SesGet --> DB
    SesDiag --> DB
    TurnDiag --> DB
    SesDelete --> DB
    SesArchive --> DB
    SesArchiveGet --> DB
    TurnList --> DB
    TurnGet --> DB
    ItemList --> DB
    ArtList --> DB
    ArtGet --> DB
    ArtDelete --> DB
    ArtContent --> DB
    SesExecConfig --> DB
    SesRTO --> ExecEngine
    SesRTH --> DB
    RO --> DB
    WO --> DB
    EnvInstall --> DB
    EnvExecCred --> DB
    EnvExecCredGet --> DB

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef api fill:#f9f,stroke:#333,stroke-width:2px;
    classDef service fill:#9cf,stroke:#333,stroke-width:2px;
    classDef db fill:#9c9,stroke:#333,stroke-width:2px;

    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S,T,U,V,W,X,Y,Z,AA,AB,AC,AD,AE,AF,AG,AH,AI,AJ,AK,AL,AM,AN,AO,AP,AQ,AR,AS,AT,AU,AV,AW,AX,AY,AZ,BA,BB,BC,BD,BE,BF,BG,BH,BI,BJ,BK,BL,BM,BN,BO,BP,BQ,BR api;
    class CM,AS,ARTO,AAO,RQL,CHL,HMC,IF,WS,SD,SPD,SET,SN,PList,PCreate,PGet,PRename,PArchive,PKList,PKIssue,PKGet,PKDelete,AList,AGet,ADelete,ETList,ETGet,ETDelete,SList,SGet,SDelete,SContent,SVList,SVGet,SVDelete,SVContent,FList,FGet,FDelete,VList,VGet,VDelete,CList,CGet,CDelete,SesList,SesGet,SesDiag,TurnDiag,SesDelete,SesArchive,SesArchiveGet,TurnList,TurnGet,ItemList,ArtList,ArtGet,ArtDelete,ArtContent,SesExecConfig,SesRTO,SesRTH,RO,WO,EnvInstall,EnvExecCred,EnvExecCredGet service;
    class DB db;
```
Sources:
- `contracts/agents-api/admin-api.md` []()
- `contracts/agents-api/core.openapi.yaml` []()
- `services/core/internal/api/admin_resources.go` []()

## Data Structures

The `core.openapi.yaml` [contracts/agents-api/core.openapi.yaml]() defines the data structures used by the Admin API. Key structures include:

- `adminaudit.Operation` [contracts/agents-api/core.openapi.yaml:3-37](): Represents an administrative audit operation, detailing the action, actor, resource, and timestamps.
- `adminaudit.Page` [contracts/agents-api/core.openapi.yaml:38-52](): A paginated list of `adminaudit.Operation` objects.
- `api.AdminRuntimeObservation` [contracts/agents-api/core.openapi.yaml:53-62](): An observation of a runtime, including its details and the associated project ID.
- `api.AdminRuntimeObservationDetail` [contracts/agents-api/core.openapi.yaml:63-162](): Detailed runtime observation, including CPU, disk, memory, lifecycle state, and provider information.
- `api.AdminRuntimeObservationList` [contracts/agents-api/core.openapi.yaml:163-187](): A paginated list of `api.AdminRuntimeObservation` objects.
- `api.AdminSessionArchiveRequest` [contracts/agents-api/core.openapi.yaml:188-194](): Request body for archiving a session.
- `api.AdminSessionCounts` [contracts/agents-api/core.openapi.yaml:195-213](): Counts of sessions by status (failed, idle, in_progress, requires_action, total).
- `api.AdminSummaryResponse` [contracts/agents-api/core.openapi.yaml:214-227](): A paginated list of `api.AdminSummaryRow` objects for summary data.
- `api.AdminSummaryRow` [contracts/agents-api/core.openapi.yaml:228-261](): A single row in the admin summary, containing agent ID, asset counts, usage coverage, session counts, and token usage.
- `api.AdminUsageCoverage` [contracts/agents-api/core.openapi.yaml:262-275](): Details on usage coverage, including measured and total sessions.
- `api.CoreAPIError` [contracts/agents-api/core.openapi.yaml:276-282](): Standard error response structure for the Core API.

These OpenAPI definitions are used to generate client-side types, such as those found in `packages/agents-client/src/generated/core-api.ts` [packages/agents-client/src/generated/core-api.ts](). For example, `AdminRuntimeObservation` [packages/agents-client/src/generated/core-api.ts:22-25]() and `AdminSummaryRow` [packages/agents-client/src/generated/core-api.ts:81-91]() are directly derived from the OpenAPI specification.

Sources:
- `contracts/agents-api/core.openapi.yaml` []()
- `packages/agents-client/src/generated/core-api.ts` []()

## Admin Summary and Runtime Handlers

The `Admin` interface [services/core/internal/api/admin_resources.go:15-19]() defines methods for reading cross-project session views, including `ReadAdminSummary` and `ListAdminRuntimeTargets`.

### Admin Summary

The `GET /core/v1/summary` endpoint provides an overview of session counts and usage. The `ReadAdminSummary` method [services/core/internal/api/admin_resources.go:17]() in the `Admin` interface is responsible for fetching this data.

The implementation in `sessionpg.Store` [services/core/internal/persistence/postgres/sessionpg/admin.go:58-100]() retrieves asset counts and iterates through sessions based on provided filters. It uses `sqlc.AdminAssetCounts` and `sqlc.AdminSummarySessions` queries to gather the data from the PostgreSQL database.

```mermaid
graph TD
    subgraph "Admin Summary Data Flow"
        A[GET /core/v1/summary] --> B{Handler.adminSummary}
        B --> C{Admin.ReadAdminSummary(ctx, tenantID, filter, visitFunc)}
        C --> D{sessionpg.Store.ReadAdminSummary}
        D --> E{sqlc.New(tx).AdminAssetCounts}
        D --> F{sqlc.New(tx).AdminSummarySessions}
        E --> G[AdminAssetCounts]
        F --> H[Session Data]
        H --> I{loadSessionActivity}
        I --> J[AdminSummaryRow]
        J --> K{visitFunc(session, creator)}
        K --> L[AdminSummaryResponse]
    end
```
Sources:
- `services/core/internal/api/admin_resources.go` []()
- `services/core/internal/persistence/postgres/sessionpg/admin.go` []()
- `services/core/internal/persistence/postgres/sessionpg/admin_test.go` []()

### Admin Runtime Observations

The `GET /core/v1/sandbox/runtime-observations` endpoint provides a list of current runtime observations. The `ListAdminRuntimeTargets` method [services/core/internal/api/admin_resources.go:18]() in the `Admin` interface is used for this purpose.

The `sessionpg.Store.ListAdminRuntimeTargets` function [services/core/internal/persistence/postgres/sessionpg/admin.go:15-56]() retrieves live session runtime targets from the database. It supports pagination and sorting.

Sources:
- `services/core/internal/api/admin_resources.go` []()
- `services/core/internal/persistence/postgres/sessionpg/admin.go` []()
- `services/core/internal/persistence/postgres/sessionpg/admin_test.go` []()

## Core Metrics Endpoint

The `GET /core/v1/metrics` endpoint provides operational metrics for the Core service itself. This includes:

- **Service Status**: `running` or `degraded`, along with revision and start time.
- **Execution Metrics**: Slots in use, total slots, queued/in-progress turns, connected daemons, queue wait times, and interrupted/unavailable execution counts.
- **Database Metrics**: Ping latency, connection pool usage, and database size.
- **Process Metrics**: Memory usage (Go heap, RSS), goroutine count, CPU usage, and cgroup limits.
- **Background Jobs**: Status and statistics for scheduler, runtime sampler, and cleanup jobs.

The `range` query parameter (`1h`, `6h`, `24h`, `7d`) controls the time window and resolution of the historical data [contracts/agents-api/core-metrics.md:5]().

Sources:
- `contracts/agents-api/core-metrics.md` []()
- `contracts/agents-api/core.openapi.yaml` []()

## Request Log Endpoint

The `GET /core/v1/request-logs` endpoint provides a diagnostic log of recent HTTP requests to both the public (`/v1`) and administration (`/core/v1`) APIs [contracts/agents-api/admin-api.md:44-46]().

- Each API instance retains the most recent 1,000 started requests for each surface (`public` and `admin`) independently [contracts/agents-api/admin-api.md:50]().
- Query parameters allow filtering by `surface`, `limit`, `request_id`, `outcome` (all, errors, active), and `method` [contracts/agents-api/admin-api.md:50-52]().
- The response includes `object: "core.request_log.list"`, instance identifiers, surface, capacity, and a `data` array of request records [contracts/agents-api/admin-api.md:54]().
- Each record contains `request_id`, `trace_id`, `started_at`, `method`, `route`, `state`, `status`, `duration_ms`, `response_bytes`, and `error_code` [contracts/agents-api/admin-api.md:54]().
- Sensitive information like request bodies, headers, credentials, prompts, and file contents are not logged [contracts/agents-api/admin-api.md:56]().

Sources:
- `contracts/agents-api/admin-api.md` []()
- `contracts/agents-api/core.openapi.yaml` []()

---

