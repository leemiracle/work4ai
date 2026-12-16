<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/auto-label.yaml](.github/auto-label.yaml)
- [.github/blunderbuss.yml](.github/blunderbuss.yml)
- [.github/labels.yaml](.github/labels.yaml)
- [.golangci.yaml](.golangci.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [DEVELOPER.md](DEVELOPER.md)
- [GEMINI.md](GEMINI.md)
- [README.md](README.md)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [cmd/version.txt](cmd/version.txt)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [gemini-extension.json](gemini-extension.json)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/api.go](internal/server/api.go)
- [internal/server/api_test.go](internal/server/api_test.go)
- [internal/server/common_test.go](internal/server/common_test.go)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/mcp.go](internal/server/mcp.go)
- [internal/server/mcp/v20241105/method.go](internal/server/mcp/v20241105/method.go)
- [internal/server/mcp/v20250326/method.go](internal/server/mcp/v20250326/method.go)
- [internal/server/mcp/v20250618/method.go](internal/server/mcp/v20250618/method.go)
- [internal/server/mcp/v20251125/method.go](internal/server/mcp/v20251125/method.go)
- [internal/server/mcp_test.go](internal/server/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go](internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go)
- [internal/tools/tools.go](internal/tools/tools.go)
- [internal/tools/tools_test.go](internal/tools/tools_test.go)
- [internal/util/util.go](internal/util/util.go)
- [internal/util/util_test.go](internal/util/util_test.go)
- [maintainer-playbook.md](maintainer-playbook.md)
- [server.json](server.json)
- [tests/alloydb/alloydb_wait_for_operation_test.go](tests/alloydb/alloydb_wait_for_operation_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the MCP Toolbox for Databases project. It explains their roles, implementation details, data flows, and relationships among key entities with references to relevant source files and line ranges.

---

## Core Entities

### Source
- **Definition:** A **Source** represents a connection to a specific database or data backend. It abstracts low-level communication including authentication (IAM, OIDC, etc.), connection pooling, and driver interactions.
- **Implementation:** The `Source` interface is defined in `internal/sources/sources.go`. Initialization is performed via its `Initialize` method.
- **Configuration:** Sources are declared as `kind: source` in the `tools.yaml` file, represented by `SourceConfig` structures.
- **Registration:** Source implementations register themselves via their package `init()` functions and are instantiated by the server during startup.
- **Role:** Sources provide the connection handles that **Tools** use to interact with specific databases.

**Code Pointers:**
- Interfaces: [internal/sources/sources.go:40-80]()
- Initialization: `Server.InitializeConfigs` builds `sourcesMap` by calling `sc.Initialize()` for each source config [internal/server/server.go:110-130]().
- Config mapping: represented in `ServerConfig.SourceConfigs` [internal/server/config.go:171-177]().

---

### Tool
- **Definition:** A **Tool** is a runnable action exposed by the Toolbox server, performing operations such as SQL query execution, schema inspection, data aggregation, or external calls.
- **Implementation:** Defined by the `Tool` interface in `internal/tools/tools.go`. Tools encapsulate invocation logic through an `Invoke` method which executes the desired operation against a Source.
- **Name vs Type:** Toolbox differentiates **Tool Name** (unique identifier used by LLMs/clients) and **Tool Type** (category defining the implementation such as `postgres-sql`) with distinct naming conventions.
- **Invocation:** The `Invoke(ctx, SourceProvider, params, token)` method executes the action. Tools parse parameters, perform database operations, and return results or errors.
- **Error Handling:** Tools return typed errors (`AgentError` vs `ServerError`) to distinguish user-fixable errors from infrastructure failures.

**Code Pointers:**
- Interface and base implementations: [internal/tools/tools.go:10-85]()
- Invocation conventions and error categorization: [DEVELOPER.md:140-177]()
- Tool config schema: `kind: tool` and `toolConfigs` in `ServerConfig` [internal/server/config.go:174-178]()

---

### Toolset / Group
- **Definition:** A **Group** (previously called Toolset) is a logical collection of Tools and Prompts exposed to MCP clients as a coherent component.
- **Implementation:** Groups are represented by `Group` structs and configurations via `GroupConfig`. Legacy `kind: toolset` configs map into groups at unmarshalling.
- **Purpose:** Organizes multiple related Tools/Prompts for simplified discovery and invocation by agents.
- **Loading:** Groups are initialized at server startup and held in a registry for lookup.

**Code Pointers:**
- Group config and types: [internal/server/config.go:178-179]()
- Initialization: [internal/server/server.go:189-193]()

---

### Prompt
- **Definition:** A **Prompt** is a reusable text or templated instruction set intended to guide the behavior of LLMs during invocations, including system messages or conversation context.
- **Implementation:** The `Prompt` interface is implemented by prompt kinds under `internal/prompts`. Prompts can be regular or custom and support parameterization.
- **Management:** Prompts are configured in `tools.yaml` (`kind: prompt`) and initialized to concrete instances.
- **Usage:** Exposed via MCP for clients to retrieve and embed in AI workflows.

**Code Pointers:**
- Interface and configs: [internal/prompts/prompts.go:20-70]() (implied by imports)
- Configuration: [internal/server/config.go:175-176]()
- Initialization: [internal/server/server.go:193-207]()

---

### Resource & Resource Template
- **Resource:** Represents external data or files that may be referenced by Tools or Prompts. Includes file/text resources or UI resources.
- **ResourceTemplate:** Parameterized templates that generate concrete Resource instances dynamically.
- **Management:** Resources and Templates declared as `kind: resource` and `kind: resourceTemplate` respectively in `tools.yaml`.
- **Usage:** Enables referencing external data assets or UI elements in tool workflows.

**Code Pointers:**
- Resource configs: [internal/server/config.go:176-177]()
- Resource interface: [internal/resources/resources.go]()

---

### AuthService
- **Definition:** An **AuthService** abstracts authentication providers used by the server and tools to authorize access. Includes Google OIDC, generic JWT, and others.
- **Implementation:** Implementations reside under `internal/auth` subpackages and satisfy the `AuthService` interface.
- **Configuration:** Declared as `kind: authService` in configs with provider-specific fields.
- **Usage:** Used by Toolbox and Tools to validate credentials and enforce security.

**Code Pointers:**
- AuthService interface and configs: [internal/server/config.go:172-174]()
- Initialization: [internal/server/server.go:137-157]()

---

### AgentError
- **Definition:** An error type representing user-input or execution errors (e.g., malformed SQL, invalid params) that the LLM or agent can attempt to fix.
- **Contrast:** Contrasts with `ServerError` which are infrastructure or system failures.
- **Behavior:** When Tools return `AgentError`, the MCP response includes `isError: true`, signaling the client this is a recoverable problem.
- **Implementation:** Defined as typed errors in `internal/util/errors.go`.
- **Usage:** Tools are encouraged to wrap error cases accordingly in `Invoke` and `ParseParams`.

**Code Pointers:**
- Error types and usage: [DEVELOPER.md:145-177]() (section on error handling)
- Implementation hints: [internal/util/util.go]()

---

### writeMode
- **Definition:** A mode parameter that controls how write operations behave in some tools, e.g., insert vs update vs upsert or transactional behavior.
- **Context:** Commonly used in SQL execute tools for controlling data mutations safely.
- **Implementation:** Enumerated or string parameters passed via invocation parameters and enforced by tool logic.

**Code Pointers:**
- Usage in SQL execute tools: [internal/tools/postgres/postgresexecutesql/postgresexecutesql.go]() (implied)

---

### Template Parameters
- **Definition:** Dynamic placeholders allowed in Tool or Prompt configurations which are resolved dynamically at invocation time.
- **Usage:** Enables templated SQL or text containing variables substituted from invocation parameters.
- **Implementation:** Tools parse and render template parameters when building queries or prompt texts.

**Code Pointers:**
- Template param support in tools: [internal/tools/tools.go]()
- Template param evaluation: [tests/tool.go:40-80]() (test helpers)

---

### PRM (Protected Resource Metadata)
- **Definition:** A JSON-based metadata document following [RFC 9728](https://datatracker.ietf.org/doc/html/rfc9728) naming the protected resources offered by the server and their access methods.
- **Usage:** Exposed by MCP Toolbox via a dedicated MCP endpoint to facilitate authentication discovery by clients.
- **Implementation:** The server can auto-generate or serve a manual PRM file specified by config.

**Code Pointers:**
- PRM handling in server config: [internal/server/config.go:95-96]()
- MCP PRM endpoint enabled in server [internal/server/server.go:61,69-72]()

---

### Prebuilt Config
- **Definition:** Prepackaged YAML configurations for common databases and toolsets that are embedded and shipped with Toolbox. They can be enabled via `--prebuilt` CLI flag, providing ready-made tools and sources without manual config.
- **Examples:** `postgres`, `bigquery`, `alloydb-postgres`, `elasticsearch`.
- **Usage:** Enables quick startup with tested, generic tool configurations to interact with a given database.
- **Locations:** Embedded YAMLs reside under `internal/prebuiltconfigs/`.

**Code Pointers:**
- Reference: README [README.md:69-104]()
- Embedded YAMLs: [internal/prebuiltconfigs/]()

---

### EvalBench
- **Definition:** The evaluation harness under `evals/` designed for model and tool testing via defined `evalsets` and configurations to run test pipelines.
- **Purpose:** Allows automated correctness and performance benchmarking of tools and prompts using real or synthetic inputs.
- **Implementation:** Includes run configs, setup/teardown scripts, and CI integration.

**Code Pointers:**
- Dev Guide references: [DEVELOPER.md:300-340]() (implied)
- Tests invoking EvalBench: [tests/]()

---

## MCP Protocol and Server Infrastructure

### MCP (Model Context Protocol)
- **Definition:** MCP is a JSON-RPC based communication protocol standard enabling clients (LLM agents, IDEs) to interact with servers exposing data sources and tools.
- **Versioning:** The Toolbox supports multiple MCP spec versions: `v20241105`, `v20250326`, and `v20260728`.
- **Transport:** Supports HTTP-based JSON-RPC, SSE (Server-Sent Events), and stdio transports.
- **Implementation:** MCP protocol handling is located in `internal/server/mcp.go` and versioned subpackages.

**Code Pointers:**
- MCP handling and SSE sessions: [internal/server/mcp.go:30-123]()
- MCP version modules: [internal/server/mcp/v20241105/method.go]()

---

### PrimitiveManager
- **Definition:** Central registry used by the server to manage and look up instances of all running Primitives: Sources, Tools, AuthServices, EmbeddingModels, Prompts, Resources, and Groups.
- **Functionality:** Supports atomic updating/reloading of primitives on config changes, ensuring thread-safe consistent lookups during runtime invocations.
- **Implementation:** Implemented in [internal/server/primitives/primitives.go](), with accessors like `GetTool(name string)`.

**Code Pointers:**
- Setting primitives at reload: [cmd/root.go:142-150]()
- PrimitiveManager structure and methods: [internal/server/primitives/primitives.go]()

---

### Server
- **Role:** Main executable server struct maintaining HTTP listeners, routers, primitive manager, telemetry, and auth handling.
- **Lifecycle:** Initializes config primitives, sets up MCP transports, HTTP handlers, and starts listening.
- **Config:** Server config parameters defined in `ServerConfig` struct.
- **Instrumentation:** Integrates with OpenTelemetry for tracing and metrics.
- **Reloading:** Supports dynamic reloading of YAML config files with validation.

**Code Pointers:**
- Server struct and initialization: [internal/server/server.go:56-193]()
- Configuration struct: [internal/server/config.go:40-117]()
- Dynamic reload validation: [cmd/root.go:135-181]()

---

## Abbreviations and Terminology Table

| Term           | Description | Code Reference/Context                          |
|----------------|-------------|------------------------------------------------|
| **MCP**        | Model Context Protocol, JSON-RPC protocol spec implemented in Toolbox. | [internal/server/mcp.go]()           |
| **SSE**        | Server-Sent Events, MCP transport for streaming. | [internal/server/mcp.go:50-62]()         |
| **PRM**        | Protected Resource Metadata (RFC 9728) for auth resources exposure. | [internal/server/config.go:95-96]()  |
| **OIDC**       | OpenID Connect, used by Google and Generic AuthServices. | [internal/auth/google/google.go]()   |
| **AgentError** | Agent-fixable errors returned by Tools (syntax, missing data). | [DEVELOPER.md:148-159]()               |
| **ServerError**| Infrastructure or internal fatal errors from Tools. | [DEVELOPER.md:153-166]()               |
| **writeMode**  | Parameter controlling write operation behaviors in Tools. | Implied in tool exec code [internal/tools/]() |
| **EmbeddingModel** | Abstraction for vector embedding models used for semantic parameter embedding. | [internal/embeddingmodels/embeddingmodels.go]() |
| **Toolset/Group** | Grouping of Tools and Prompts exposed as a single logical entity. | [internal/group/group.go]()            |
| **Prompt**     | Template or instruction text guiding LLM responses. | [internal/prompts/prompts.go]()        |
| **Prebuilt Config** | Packaged YAML tool/source configurations included in the repo for quick start. | [internal/prebuiltconfigs/]()          |
| **EvalBench**  | Evaluation framework to run tests on models and tools. | [evals/] (context from DEVELOPER.md)  |

---

## Diagrams

### Diagram 1: Natural Language Space to Code Entities

```mermaid
graph TD
  subgraph "Natural Language Space"
    NLInput["User Input: 'Show me the top 10 orders'"]
  end

  subgraph "MCP Client Space"
    LLM["LLM Client selects Tool"]
  end

  subgraph "MCP Toolbox Server"
    MCPHandler["internal/server/mcp.go: MCP JSON-RPC Handler"]
    PrimitiveMgr["internal/server/primitives.PrimitiveManager"]
    ToolInvoker["internal/tools.Tool.Invoke()"]
    SourceConn["internal/sources.Source.Initialize()"]
  end

  subgraph "Database Backend"
    Database["Relational DB / NoSQL DB"]
  end

  NLInput --> LLM
  LLM -->|MCP RPC call| MCPHandler
  MCPHandler --> PrimitiveMgr
  PrimitiveMgr --> ToolInvoker
  ToolInvoker --> SourceConn
  SourceConn --> Database
```

**Sources:** [internal/server/mcp.go:150-193](), [internal/server/primitives/primitives.go](), [internal/tools/tools.go](), [internal/sources/sources.go](), [DEVELOPER.md:170-177]()

---

### Diagram 2: Configuration to Runtime Initialization

```mermaid
graph LR
  subgraph "Configuration Files / Flags"
    YAML_Config["tools.yaml / --prebuilt YAML"]
  end

  subgraph "Server Initialization"
    ParseConfig["server.UnmarshalPrimitiveConfig()"]
    InitConfigs["server.InitializeConfigs()"]
  end

  subgraph "Runtime Entities (PrimitiveManager)"
    Sources["sources.Source"]
    Tools["tools.Tool"]
    AuthServices["auth.AuthService"]
    Embeddings["embeddingmodels.EmbeddingModel"]
    Prompts["prompts.Prompt"]
    Resources["resources.Resource"]
    Groups["group.Group"]
  end

  YAML_Config --> ParseConfig
  ParseConfig --> InitConfigs
  InitConfigs --> Sources
  InitConfigs --> Tools
  InitConfigs --> AuthServices
  InitConfigs --> Embeddings
  InitConfigs --> Prompts
  InitConfigs --> Resources
  InitConfigs --> Groups

  Sources --> PrimitiveMgr["PrimitiveManager"]
  Tools --> PrimitiveMgr
  AuthServices --> PrimitiveMgr
  Embeddings --> PrimitiveMgr
  Prompts --> PrimitiveMgr
  Resources --> PrimitiveMgr
  Groups --> PrimitiveMgr
```

**Sources:** [internal/server/config.go:165-179](), [internal/server/server.go:110-193](), [cmd/root.go:142-150](), [internal/server/primitives/primitives.go]()

---

## Summary

This glossary defines the foundational entities and concepts in the MCP Toolbox codebase, showing how user input traverses through MCP clients to invoke configured tools backed by database sources, mediated by authenticated services and shaped by prompts and resource data. It clarifies error handling conventions and core implementation packages, serving as an essential reference for both users and contributors to the system.

---

# References
- Source interface and initialization: `internal/sources/` [internal/server/server.go:110-130](), [internal/sources/sources.go]()
- Tool interface and error handling: [internal/tools/tools.go](), [DEVELOPER.md:140-177]()
- Prompt and resource configuration: [internal/server/config.go:175-178](), [internal/prompts/prompts.go]()
- Auth service implementations: [internal/auth/google/google.go](), [internal/auth/generic/generic.go]()
- PrimitiveManager methods: [internal/server/primitives/primitives.go]()
- MCP protocol handling: [internal/server/mcp.go:50-123](), [internal/server/mcp/v20241105/method.go]()
- Prebuilt configs location: [internal/prebuiltconfigs/]()
- CLI root and reload logic: [cmd/root.go:135-181]()

**Sources:**  
[cmd/root.go:135-181](), [internal/server/server.go:56-193](), [internal/server/config.go:40-179](), [internal/tools/tools.go:1-85](), [DEVELOPER.md:98-177](), [internal/server/mcp.go:50-123](), [internal/server/primitives/primitives.go](), [internal/sources/sources.go](), [README.md:69-104](), [internal/prebuiltconfigs/]()