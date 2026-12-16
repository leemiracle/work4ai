<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/server.go](cli/server.go)
- [cli/server_test.go](cli/server_test.go)
- [cli/testdata/coder_server_--help.golden](cli/testdata/coder_server_--help.golden)
- [cli/testdata/server-config.yaml.golden](cli/testdata/server-config.yaml.golden)
- [coderd/apidoc/docs.go](coderd/apidoc/docs.go)
- [coderd/apidoc/swagger.json](coderd/apidoc/swagger.json)
- [coderd/coderd.go](coderd/coderd.go)
- [coderd/database/dbauthz/dbauthz.go](coderd/database/dbauthz/dbauthz.go)
- [coderd/database/dbauthz/dbauthz_test.go](coderd/database/dbauthz/dbauthz_test.go)
- [coderd/database/dbgen/dbgen.go](coderd/database/dbgen/dbgen.go)
- [coderd/database/dbmetrics/querymetrics.go](coderd/database/dbmetrics/querymetrics.go)
- [coderd/database/dbmock/dbmock.go](coderd/database/dbmock/dbmock.go)
- [coderd/database/dump.sql](coderd/database/dump.sql)
- [coderd/database/models.go](coderd/database/models.go)
- [coderd/database/querier.go](coderd/database/querier.go)
- [coderd/database/querier_test.go](coderd/database/querier_test.go)
- [coderd/database/queries.sql.go](coderd/database/queries.sql.go)
- [coderd/database/queries/chats.sql](coderd/database/queries/chats.sql)
- [coderd/exp_chats.go](coderd/exp_chats.go)
- [coderd/exp_chats_test.go](coderd/exp_chats_test.go)
- [coderd/x/chatd/chatd.go](coderd/x/chatd/chatd.go)
- [coderd/x/chatd/chatd_internal_test.go](coderd/x/chatd/chatd_internal_test.go)
- [coderd/x/chatd/chatd_test.go](coderd/x/chatd/chatd_test.go)
- [coderd/x/chatd/chattool/skill.go](coderd/x/chatd/chattool/skill.go)
- [coderd/x/chatd/chattool/skill_test.go](coderd/x/chatd/chattool/skill_test.go)
- [coderd/x/chatd/quickgen.go](coderd/x/chatd/quickgen.go)
- [coderd/x/chatd/quickgen_internal_test.go](coderd/x/chatd/quickgen_internal_test.go)
- [coderd/x/chatd/title_override_internal_test.go](coderd/x/chatd/title_override_internal_test.go)
- [codersdk/chats.go](codersdk/chats.go)
- [codersdk/deployment.go](codersdk/deployment.go)
- [docs/admin/integrations/nix.md](docs/admin/integrations/nix.md)
- [docs/ai-coder/agent-relay/claude-code.md](docs/ai-coder/agent-relay/claude-code.md)
- [docs/ai-coder/agent-relay/cursor.md](docs/ai-coder/agent-relay/cursor.md)
- [docs/ai-coder/agent-relay/index.md](docs/ai-coder/agent-relay/index.md)
- [docs/ai-coder/agents/acp-subagents.md](docs/ai-coder/agents/acp-subagents.md)
- [docs/ai-coder/agents/bring-your-own-mcp-servers.md](docs/ai-coder/agents/bring-your-own-mcp-servers.md)
- [docs/ai-coder/agents/extending-agents.md](docs/ai-coder/agents/extending-agents.md)
- [docs/ai-coder/agents/projects.md](docs/ai-coder/agents/projects.md)
- [docs/ai-coder/ai-governance.md](docs/ai-coder/ai-governance.md)
- [docs/ai-coder/best-practices.md](docs/ai-coder/best-practices.md)
- [docs/ai-coder/index.md](docs/ai-coder/index.md)
- [docs/images/guides/ai-agents/acp-context-popup.png](docs/images/guides/ai-agents/acp-context-popup.png)
- [docs/images/guides/ai-agents/acp-delegation.png](docs/images/guides/ai-agents/acp-delegation.png)
- [docs/images/guides/ai-agents/agent-relay-stack.png](docs/images/guides/ai-agents/agent-relay-stack.png)
- [docs/images/guides/ai-agents/agent-relay-workflow.png](docs/images/guides/ai-agents/agent-relay-workflow.png)
- [docs/manifest/ai-coder/agents.yml](docs/manifest/ai-coder/agents.yml)
- [docs/reference/api/chats.md](docs/reference/api/chats.md)
- [docs/reference/api/enterprise.md](docs/reference/api/enterprise.md)
- [docs/reference/api/general.md](docs/reference/api/general.md)
- [docs/reference/api/schemas.md](docs/reference/api/schemas.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [enterprise/cli/testdata/coder_server_--help.golden](enterprise/cli/testdata/coder_server_--help.golden)
- [site/src/api/typesGenerated.ts](site/src/api/typesGenerated.ts)

</details>



## Purpose and scope

This page defines Coder-specific terms and abbreviations and maps product language to code entities. It focuses on names that are useful when searching the repository; the cited definitions and interfaces are starting points for tracing implementation. `coderd` imports many of these subsystems as part of its server wiring. [coderd/coderd.go:45-120]()

Sources: [coderd/coderd.go:45-120]()

---

## Control plane and data access

### `coderd`

`coderd` is the service started by `coder server`. Its API description characterizes it as the service connecting workspaces, provisioners, and users, storing state in Postgres, and serving as the only service that communicates with Postgres. Its server options include database and pubsub dependencies. [coderd/apidoc/swagger.json:1-16]() [coderd/coderd.go:158-173]()

Sources: [coderd/apidoc/swagger.json:1-16]() [coderd/coderd.go:158-173]()

### `dbauthz`

`dbauthz` is an authorization wrapper around `database.Store`. `dbauthz.New` avoids wrapping a store twice; its `querier` expects an authorization actor in the request context and calls the RBAC authorizer before returning data. Missing actors produce `ErrNoActor`; denials are represented by `NotAuthorizedError`, which HTTP layers can map to a 404 so a denied resource is not distinguished from a missing one. [coderd/database/dbauthz/dbauthz.go:32-75]() [coderd/database/dbauthz/dbauthz.go:106-149]()

| Code entity | Meaning |
|---|---|
| `dbauthz.New` | Creates the authorization-wrapped store and prevents double wrapping. [coderd/database/dbauthz/dbauthz.go:120-132]() |
| `authorizeContext` | Reads the actor from context and calls `rbac.Authorizer.Authorize`. [coderd/database/dbauthz/dbauthz.go:138-149]() |
| `NotAuthorizedError` | Wraps RBAC denial information and implements the unauthorized-error interface. [coderd/database/dbauthz/dbauthz.go:37-64]() |

**Diagram: Request actor to protected database operation**

```mermaid
flowchart TD
    Request["API request"] --> Context["Context with RBAC actor"]
    Context --> Wrapper["dbauthz.querier"]
    Wrapper --> Check["authorizeContext"]
    Check --> Authorizer["rbac.Authorizer"]
    Authorizer -->| "Allowed" | Store["Underlying database.Store"]
    Store --> Postgres["PostgreSQL"]
    Authorizer -->| "Denied" | Denial["NotAuthorizedError"]
    Wrapper -->| "Actor absent" | NoActor["ErrNoActor"]
```

Sources: [coderd/database/dbauthz/dbauthz.go:32-75]() [coderd/database/dbauthz/dbauthz.go:106-149]()

### RBAC subject

An RBAC subject is the actor whose permissions are evaluated. The database authorization wrapper retrieves the actor from context; a test subject includes an ID, roles, groups, and a scope. [coderd/database/dbauthz/dbauthz.go:138-149]() [coderd/database/dbauthz/dbauthz_test.go:129-136]()

Sources: [coderd/database/dbauthz/dbauthz.go:138-149]() [coderd/database/dbauthz/dbauthz_test.go:129-136]()

### `database.Store`, sqlc, and query metrics

`database.Store` is the storage interface wrapped by authorization and metrics layers. The generated sqlc querier exposes typed query methods, including workspace activity, chat, prebuild, and AI Gateway operations. `dbmetrics.NewQueryMetrics` wraps a store to record query latency and counts, with route, method, and query labels. [coderd/database/querier.go:14-54]() [coderd/database/dbmetrics/querymetrics.go:32-61]()

Sources: [coderd/database/querier.go:14-54]() [coderd/database/dbmetrics/querymetrics.go:32-61]()

---

## Workspaces and provisioning

### `wsbuilder`

`wsbuilder` is the workspace-building subsystem package wired into `coderd`. The server imports it alongside `wsbuildorchestrator`; these references are useful entry points for tracing workspace build behavior. [coderd/coderd.go:98-104]()

Sources: [coderd/coderd.go:98-104]()

### `provisionerd`

`provisionerd` refers to the provisioning worker subsystem. `coderd` imports `provisionerdserver` and `provisionersdk`, and the database interface includes `AcquireProvisionerJob`, which acquires eligible jobs while avoiding duplicate acquisition through database locking. [coderd/coderd.go:83-86]() [coderd/coderd.go:113-115]() [coderd/database/querier.go:35-41]()

Sources: [coderd/coderd.go:83-86]() [coderd/coderd.go:113-115]() [coderd/database/querier.go:35-41]()

### Prebuilds

Prebuilt workspaces are handled differently from ordinary workspace activity bumps. The activity-bump query excludes system-owned prebuild workspaces; the database interface includes `ClaimPrebuiltWorkspace`; and `coderd` wires the `prebuilds` package. [coderd/database/queries.sql.go:65-71]() [coderd/database/querier.go:87-92]() [coderd/coderd.go:81-85]()

Sources: [coderd/database/queries.sql.go:65-71]() [coderd/database/querier.go:87-92]() [coderd/coderd.go:81-85]()

---

## Networking

### Tailnet and DERP

`tailnet` is Coder’s networking package, imported by `coderd` alongside DERP libraries and metrics. The server also wires tailnet-related health checks. [coderd/coderd.go:38-42]() [coderd/coderd.go:71-73]() [coderd/coderd.go:115-117]()

Sources: [coderd/coderd.go:38-42]() [coderd/coderd.go:71-73]() [coderd/coderd.go:115-117]()

### Workspace proxy

A workspace proxy belongs to Coder’s workspace connectivity and application-routing architecture. `coderd` imports `workspaceapps`, `workspaceconnwatcher`, and `proxyhealth`; these are starting points for tracing application access and proxy health. [coderd/coderd.go:86-87]() [coderd/coderd.go:98-101]()

Sources: [coderd/coderd.go:86-87]() [coderd/coderd.go:98-101]()

---

## AI agents and tools

### `chatd`

`chatd` is the AI chat runtime hosted within `coderd`. Its `Server` handles background processing of pending chats; the implementation imports the chat loop, providers, state, tools, and MCP client packages. The runtime defines pending-chat acquisition, stale-chat recovery, and heartbeat intervals. [coderd/coderd.go:105-108]() [coderd/x/chatd/chatd.go:61-103]() [coderd/x/chatd/chatd.go:154-170]()

Sources: [coderd/coderd.go:105-108]() [coderd/x/chatd/chatd.go:61-103]() [coderd/x/chatd/chatd.go:154-170]()

### MCP (Model Context Protocol)

MCP is the protocol and integration category used for connecting chat agents with MCP servers and tools. The server imports `coderd/mcp`, while the chat runtime imports `mcpclient`; the API schema documents an MCP server OAuth2 callback route. [coderd/coderd.go:76-78]() [coderd/x/chatd/chatd.go:47-53]() [coderd/apidoc/swagger.json:256-263]()

Sources: [coderd/coderd.go:76-78]() [coderd/x/chatd/chatd.go:47-53]() [coderd/apidoc/swagger.json:256-263]()

### Subagent

A subagent is a delegated chat agent. `chatd` defines `defaultSubagentInstruction`, which identifies the chat as a delegated sub-agent and instructs it to complete the task and provide a concise response for its parent agent. [coderd/x/chatd/chatd.go:97-109]()

Sources: [coderd/x/chatd/chatd.go:97-109]()

### Quickgen

`quickgen` is a chat-related code entity in `coderd/x/chatd`; its implementation and tests are in `quickgen.go` and `quickgen_internal_test.go`. The provided file excerpts identify those files but do not show their function-level behavior. [coderd/x/chatd/quickgen.go]() [coderd/x/chatd/quickgen_internal_test.go]()

Sources: [coderd/x/chatd/quickgen.go]() [coderd/x/chatd/quickgen_internal_test.go]()

### Plan mode

Plan mode is a chat-related concept. `chatd` defines a bounded timeout for resolving a per-chat plan path: the lookup dials the workspace agent to read its home directory, and the timeout is set longer than the default agent-dial timeout. [coderd/x/chatd/chatd.go:71-79]()

Sources: [coderd/x/chatd/chatd.go:71-79]()

### Session and thread (AI Gateway)

An AI Gateway **session** records an interaction period, including initiator, providers, models, timestamps, thread count, and token-use summary. `AIBridgeAgenticAction` represents data from one interception, including token usage, thinking, and tool calls. The generated API type identifies a session-thread response for `GET /api/v2/ai-gateway/sessions/{session_id}`. [site/src/api/typesGenerated.ts:15-35]() [site/src/api/typesGenerated.ts:157-179]() [site/src/api/typesGenerated.ts:202-205]()

Sources: [site/src/api/typesGenerated.ts:15-35]() [site/src/api/typesGenerated.ts:157-179]() [site/src/api/typesGenerated.ts:202-205]()

### Reasoning effort

Reasoning effort is an AI model configuration concept in the chat/provider area. The supplied excerpts establish the `chatprovider` package’s use by `chatd`, but do not show a reasoning-effort field or how such a setting is applied. [coderd/x/chatd/chatd.go:43-53]()

Sources: [coderd/x/chatd/chatd.go:43-53]()

---

## AI Gateway and governance

### `aibridge` / AI Gateway

`aibridge` is the AI Gateway implementation integrated into `coderd`. The server imports `coderd/aibridge` and `aibridgedserver`. The generated configuration type includes enablement, concurrency and rate limits, BYOK allowance, budgets, circuit-breaker settings, and content-recording controls. [coderd/coderd.go:49-51]() [site/src/api/typesGenerated.ts:44-92]()

Sources: [coderd/coderd.go:49-51]() [site/src/api/typesGenerated.ts:44-92]()

### BYOK (Bring Your Own Key)

BYOK means allowing a user to supply their own provider key rather than relying only on deployment-configured provider credentials. In the generated API type, `AIBridgeConfig.allow_byok` is the configuration flag for allowing BYOK. [site/src/api/typesGenerated.ts:44-65]()

Sources: [site/src/api/typesGenerated.ts:44-65]()

### Interception

An interception is a recorded AI request/action. `AIBridgeAgenticAction` associates an interception ID with a model, attribution, token usage, optional priced-model information, model thoughts, and tool calls. Configuration can disable recording prompt and reasoning content while retaining interception and token-usage records. [site/src/api/typesGenerated.ts:15-35]() [site/src/api/typesGenerated.ts:86-92]()

Sources: [site/src/api/typesGenerated.ts:15-35]() [site/src/api/typesGenerated.ts:86-92]()

### Entitlements

Entitlements are the licensing and feature-availability subsystem represented by `coderd/entitlements`, which is imported by `coderd`. The supplied excerpts identify package wiring but do not show entitlement computation or individual feature rules. [coderd/coderd.go:64-67]()

Sources: [coderd/coderd.go:64-67]()

---

## Development and command-line terms

### Dogfood

“Dogfood” is included in the repository’s development and deployment vocabulary. The supplied excerpts do not define the term or establish a specific runtime behavior, so consult the repository’s dogfood workflows and image definitions for its intended use.

Sources: [coderd/coderd.go:1-173]()

### Serpent

Serpent is the command framework imported by the server package as `github.com/coder/serpent`. The supplied excerpt establishes the dependency but does not include command-tree definitions or CLI behavior. [coderd/coderd.go:118-121]()

Sources: [coderd/coderd.go:118-121]()

---

## Natural-language terms to code entities

This map connects subsystem names used in documentation and discussion to code identifiers that can be searched in the repository. `coderd` imports these packages as part of server wiring; the other identifiers point to their definitions or generated API representations. [coderd/coderd.go:45-120]() [coderd/x/chatd/chatd.go:154-170]() [coderd/database/dbauthz/dbauthz.go:106-149]()

**Diagram: Coder subsystem names mapped to implementation entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural language space"]
        N1["Control plane"]
        N2["Chat runtime"]
        N3["AI Gateway"]
        N4["Database authorization"]
        N5["Workspace builds"]
        N6["Provisioning workers"]
        N7["Workspace network"]
        N8["Prebuilt workspaces"]
    end

    subgraph CodeEntitySpace["Code entity space"]
        C1["coderd.Options"]
        C2["chatd.Server"]
        C3["coderd/aibridge"]
        C4["dbauthz.querier"]
        C5["coderd/wsbuilder"]
        C6["coderd/provisionerdserver"]
        C7["tailnet"]
        C8["ClaimPrebuiltWorkspace"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4
    N5 --> C5
    N6 --> C6
    N7 --> C7
    N8 --> C8
```

Sources: [coderd/coderd.go:45-120]() [coderd/x/chatd/chatd.go:154-170]() [coderd/database/dbauthz/dbauthz.go:106-149]() [coderd/database/querier.go:87-92]()

**Diagram: AI chat and AI Gateway vocabulary mapped to code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural language space"]
        A1["Chat runtime"]
        A2["Delegated subagent"]
        A3["MCP integration"]
        A4["AI interaction session"]
        A5["Recorded interception"]
        A6["BYOK configuration"]
    end

    subgraph CodeEntitySpace["Code entity space"]
        B1["chatd.Server"]
        B2["defaultSubagentInstruction"]
        B3["mcpclient"]
        B4["AIBridgeSession"]
        B5["AIBridgeAgenticAction"]
        B6["AIBridgeConfig.allow_byok"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A6 --> B6
```

Sources: [coderd/x/chatd/chatd.go:97-109]() [coderd/x/chatd/chatd.go:154-170]() [coderd/x/chatd/chatd.go:47-53]() [site/src/api/typesGenerated.ts:15-35]() [site/src/api/typesGenerated.ts:44-65]() [site/src/api/typesGenerated.ts:157-179]()