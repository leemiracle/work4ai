<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 4 Tools — Executable Actions · fetched 2026-11-19 -->

# Tools — Executable Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/auto-label.yaml](.github/auto-label.yaml)
- [.github/blunderbuss.yml](.github/blunderbuss.yml)
- [.github/labels.yaml](.github/labels.yaml)
- [DEVELOPER.md](DEVELOPER.md)
- [GEMINI.md](GEMINI.md)
- [internal/server/api.go](internal/server/api.go)
- [internal/server/api_test.go](internal/server/api_test.go)
- [internal/server/common_test.go](internal/server/common_test.go)
- [internal/server/mcp.go](internal/server/mcp.go)
- [internal/server/mcp/v20241105/method.go](internal/server/mcp/v20241105/method.go)
- [internal/server/mcp/v20250326/method.go](internal/server/mcp/v20250326/method.go)
- [internal/server/mcp/v20250618/method.go](internal/server/mcp/v20250618/method.go)
- [internal/server/mcp/v20251125/method.go](internal/server/mcp/v20251125/method.go)
- [internal/server/mcp_test.go](internal/server/mcp_test.go)
- [internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go](internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go)
- [internal/tools/tools.go](internal/tools/tools.go)
- [internal/tools/tools_test.go](internal/tools/tools_test.go)
- [internal/util/parameters/parameters.go](internal/util/parameters/parameters.go)
- [internal/util/parameters/parameters_test.go](internal/util/parameters/parameters_test.go)
- [internal/util/util.go](internal/util/util.go)
- [internal/util/util_test.go](internal/util/util_test.go)
- [maintainer-playbook.md](maintainer-playbook.md)
- [tests/alloydb/alloydb_wait_for_operation_test.go](tests/alloydb/alloydb_wait_for_operation_test.go)

</details>



The **Tool** abstraction in MCP Toolbox represents an executable action that a Model Context Protocol (MCP) client or a Large Language Model (LLM) can invoke. Serving as the interface for interacting with databases, cloud services, and APIs, tools act as the “hands” of the agent, executing commands and queries on behalf of an LLM in a controlled and parameterized manner.

This page provides a high-level overview of the key constructs involved in tooling: how tools are defined, registered, executed, described, and embedded for prompt augmentation. It also explains the supporting concepts like manifest generation, parameter handling, error categorization, and tool grouping. For detailed, family-specific tool implementations and patterns, links to child pages are provided.

---

## Tool Abstraction & Lifecycle

The core tool pattern centers on two main interfaces:

- **ToolConfig**: Responsible for decoding tool YAML configurations and producing runnable Tool instances.
- **Tool**: The executable interface that implements the business logic and metadata for a tool.

More precisely, the interfaces are defined in [internal/tools/tools.go:68-71]() and [internal/tools/tools.go:125-142](), with tools registered via factories in a global registry.

Each tool type (like `postgres-sql`, `bigquery-forecast`) registers a `ToolConfigFactory` with the `toolRegistry` to enable dynamic deserialization of tool configs declared in `tools.yaml`. The `ToolConfig.Initialize()` method initializes a concrete `Tool` instance from its configuration.

```mermaid
%% Diagram: Code Entity Space to Natural Language Space mapping for Tool abstraction
graph TD
    subgraph "Code Entity Space"
        TC["ToolConfig [internal/tools/tools.go]"]
        T["Tool (Invoke) [internal/tools/tools.go]"]
        TR["toolRegistry [internal/tools/tools.go]"]
        M["Manifest (Tool Manifest) [internal/tools/tools.go]"]
    end

    subgraph "Natural Language Space"
        Config["YAML Tool Configuration (kind: tool)"]
        Execution["Execution Logic (Invoke method)"]
        Registry["Global Registry for Tool Factories"]
        Metadata["LLM-readable Metadata: Description, Parameters, Auth Required"]
    end

    TC -.->|Parses| Config
    T -.->|Executes| Execution
    TR -.->|Stores| TC
    M -.->|Describes| Metadata
```

Tools are invoked by the MCP protocol layer or the legacy REST interface by name and parameter map. The lifecycle includes:

1. **Parsing Parameters**: Tools parse and validate incoming parameters before execution.
2. **Embedding Parameters**: Optionally, tools may embed semantic vector representations of parameters for retrieval or relevance tasks.
3. **Invocation**: The tool’s `Invoke()` method implements the core logic, performing queries or commands against the backend source.
4. **Manifest Generation**: Describes the tool’s input schema, description, and authentication requirements to the caller.

---

## Tool Manifests & Parameter Handling

For tooling introspection and self-description, tools provide a well-defined **Manifest** (see `tools.Manifest` in [internal/tools/tools.go:153-157]()). This manifest exposes metadata crucial for agent understanding and validation:

- `Description`: A plain-language explanation of what the tool performs.
- `InputSchema`: JSON Schema describing expected parameters including type and structure.
- `AuthRequired`: List of authentication services required for invocation.
- Annotations/Hints: MCP-specific hints (e.g. read-only, destructive) signaling semantic behaviors.

Parameter binding, validation, and embedding are managed through:

- **JSON Schema**: Defines the shape and types of parameters tools accept.
- **Parameter Embedding**: Tools implementing the `EmbedParams` interface can convert input params into embeddings for semantic reasoning [internal/tools/tools.go:132-132](). The helper `parameters.EmbedParams` coordinates embedding calculations with an `EmbeddingModel` ([internal/util/parameters/parameters.go:177-240]() ).

The toolbox supports *ToolAnnotations* to provide hints to clients and agents about idempotency or side effects:

| Annotation          | Purpose                                     | Factory Method                |
|---------------------|---------------------------------------------|------------------------------|
| `ReadOnlyHint`      | Tool does not modify state                   | `NewReadOnlyAnnotations()`   |
| `IdempotentHint`    | Can be repeated without side effects        | (also in annotations)        |
| `DestructiveHint`   | Tool will modify or delete data              | `NewDestructiveAnnotations()`|

These annotations are surfaced in manifests and used to guide tooling usage or agent decision-making.

```mermaid
%% Diagram: Tool Manifest and Parameter Flow
graph LR
    YamlConfig["YAML Tool Config (params, auth, type)"]
    ToolConfig["ToolConfig (Decode)"]
    ToolInstance["Tool Interface (Invoke, Manifest, EmbedParams)"]
    Manifest["Tool Manifest (Description, Inputs, Annotations)"]
    Params["Parameters (JSON Schema)"]
    Embedding["EmbeddingModel (Optional Semantic Embeddings)"]

    YamlConfig --> ToolConfig
    ToolConfig --> ToolInstance
    ToolInstance --> Manifest
    ToolInstance --> Params
    Params --> Embedding
```

---

## Error Categorization in Tool Invocation

Robust agent workflows require clear error semantics. MCP Toolbox distinguishes two main error categories (see [DEVELOPER.md:143-162]()):

| Category       | Description                             | When to Use                                | Agent Behavior                     |
|----------------|---------------------------------------|--------------------------------------------|----------------------------------|
| **Agent Error**| Errors due to input or execution logic (SQL syntax error, invalid params) | Wrap using `util.NewAgentError`               | Agent attempts to correct input. |
| **Server Error**| Infrastructure or internal failures (DB down, auth failure)            | Wrap as `util.NewClientServerError`            | Hard stop, signal failure.       |

When implementing `Invoke()` or `ParseParams()`, tools must provide these errors, enabling agents to discern recoverable errors versus stoppable exceptions.

```go
// simple example invoking a tool with error wrapping
func (t *MyTool) Invoke(ctx context.Context, sp tools.SourceProvider, params parameters.ParamValues, token tools.AccessToken) (any, util.ToolboxError) {
    res, err := t.db.Exec(ctx, params.SQL)
    if err != nil {
        return nil, util.NewAgentError("SQL syntax or logic error", err)
    }
    return res, nil
}
```

---

## Toolsets (Groups) as Logical Collections of Tools

Tools are grouped into named collections called **toolsets** (internally implemented as `Group`) which scope tools, prompts, and resources. Toolsets support logical authorization and configuration segmentation. The server exposes toolsets and tools manifests via API endpoints.

```mermaid
%% Diagram: Toolset and Tool Relationships
graph LR
    PrimitiveMgr["PrimitiveManager [internal/server/primitives/primitives.go]"]
    Group["Group (Toolset) [internal/group/group.go]"]
    ToolA["Tool A"]
    ToolB["Tool B"]
    TSM["ToolsetManifest [internal/tools/tools.go]"]
    API["/api/toolset/{name} [internal/server/api.go]"]

    PrimitiveMgr -->|Contains| Group
    Group -->|Contains| ToolA
    Group -->|Contains| ToolB
    Group -->|Generates| TSM
    TSM -->|Served via| API
```

This organization supports multi-tenant and fine-grained control over tooling access.

---

## Tool Families: Links to Detailed Child Pages

MCP Toolbox implements a wide variety of tools, grouped into distinct families by the database or service type. This parent page links to these child pages which hold detailed design patterns and usage:

- **[SQL Tool Types](#4.1)**  
  Covers common SQL tool patterns like `*-sql`, `*-execute-sql`, `*-list-tables`, and introspection, including DB dialect nuances and read-only query modes.

- **[BigQuery Tools](#4.2)**  
  Includes BigQuery-specific tools, e.g., `bigquery-sql`, dry-run validations, forecast tools, conversational analytics, and metadata operations.

- **[NoSQL & Graph Tool Types](#4.3)**  
  Documents MongoDB CRUD, Neo4j Cypher, Dgraph DQL, Firestore, Redis, Cassandra CQL, Bigtable SQL, Elasticsearch ESQL, Couchbase, FalkorDB, and more.

- **[Cloud Service & Admin Tools](#4.4)**  
  Explains AlloyDB Admin tools, Cloud SQL Admin, Dataplex, Serverless Spark, Cloud Monitoring/Logging, Healthcare APIs, Cloud Storage, HTTP proxies, and vector assistance for PG.

- **[Looker Tools](#4.5)**  
  Comprehensive Looker tool suite including query execution, metadata getters, dashboard management, embedding URLs, conversational analytics, and validation.

Each family contains tailored tooling conventions and advanced features specific to that backend.

---

# Summary

The **Tool** abstraction in MCP Toolbox is a powerful, extensible system representing callable actions driven by configuration and implemented via registered Go tool types. The system cleanly separates configuration parsing (`ToolConfig`), runtime execution (`Tool` interface), introspection (`Manifest`), and parameter embedding. The tooling layer also defines semantics around error handling and annotations, enabling agents and clients to reason about tool capabilities and side effects.

Tools are grouped in **toolsets (Groups)**, mapped to manifests exposed over both the REST API and MCP JSON-RPC layers. Users and developers should consult the child pages by tool family to understand specific platform conventions, patterns, and capabilities.

---

**Sources:**  
- [internal/tools/tools.go:1-172]()  
- [DEVELOPER.md:94-175]()  
- [internal/tools/tools.go:153-157]()  
- [internal/tools/tools.go:74-104]()  
- [internal/util/parameters/parameters.go:177-240]()  
- [internal/server/api.go:36-199]()  
- [internal/group/group.go]()  
- [internal/server/server.go:75-75](), [internal/server/api.go:55-86](), [internal/server/mcp.go:120-123]()

---

