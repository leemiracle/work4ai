<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 11 Developer Guide & Contributing · fetched 2026-11-19 -->

# Developer Guide & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/evals.cloudbuild.yaml](.ci/evals.cloudbuild.yaml)
- [.ci/run_evals.sh](.ci/run_evals.sh)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/auto-label.yaml](.github/auto-label.yaml)
- [.github/blunderbuss.yml](.github/blunderbuss.yml)
- [.github/labels.yaml](.github/labels.yaml)
- [.github/workflows/schedule_reporter.yml](.github/workflows/schedule_reporter.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPER.md](DEVELOPER.md)
- [GEMINI.md](GEMINI.md)
- [evals/evalsets/bigquery.json](evals/evalsets/bigquery.json)
- [evals/evalsets/cloud-sql-mssql.json](evals/evalsets/cloud-sql-mssql.json)
- [evals/evalsets/cloud-sql-mysql.json](evals/evalsets/cloud-sql-mysql.json)
- [evals/evalsets/cloud-sql-postgres-admin.json](evals/evalsets/cloud-sql-postgres-admin.json)
- [evals/evalsets/cloud-sql-postgres-observability.json](evals/evalsets/cloud-sql-postgres-observability.json)
- [evals/evalsets/cloud-sql-postgres.json](evals/evalsets/cloud-sql-postgres.json)
- [evals/model_configs/claude_cli.yaml](evals/model_configs/claude_cli.yaml)
- [evals/model_configs/gemini_3.1_pro_model.yaml](evals/model_configs/gemini_3.1_pro_model.yaml)
- [evals/model_configs/gemini_cli.yaml](evals/model_configs/gemini_cli.yaml)
- [evals/run_configs/toolbox.yaml](evals/run_configs/toolbox.yaml)
- [evals/setup/bigquery.sh](evals/setup/bigquery.sh)
- [evals/setup/dispatch.sh](evals/setup/dispatch.sh)
- [evals/teardown/bigquery.sh](evals/teardown/bigquery.sh)
- [evals/teardown/cloud-sql-postgres-admin.sh](evals/teardown/cloud-sql-postgres-admin.sh)
- [evals/teardown/dispatch.sh](evals/teardown/dispatch.sh)
- [internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go](internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go)
- [maintainer-playbook.md](maintainer-playbook.md)
- [tests/alloydb/alloydb_wait_for_operation_test.go](tests/alloydb/alloydb_wait_for_operation_test.go)

</details>



This guide provides a high-level technical overview for developers looking to contribute to or extend the MCP Toolbox for Databases. It covers repository organization, coding and naming conventions, error handling, automation in issue triage and code review, and points to detailed child pages for extending Toolbox with new sources/tools and running evaluation harnesses.

---

## Repository Layout

The MCP Toolbox codebase is structured to cleanly separate core domains and facilitate modular development:

- `cmd/`: Application entry points, including the main `toolbox` server binary.  
- `internal/sources/`: Implementations and interface definitions for database and service connectors (Sources). Each source handles connection management and schema-specific behavior.  
- `internal/tools/`: Implementations of executable actions (Tools) that leverage Sources to perform SQL queries, CRUD operations, or metadata retrieval.  
- `internal/prebuiltconfigs/`: Embedded YAML manifest files defining prebuilt source+tool configurations ready for deployment.  
- `tests/`: Integration and end-to-end tests verifying source and tool behavior against real or emulated backend services.  
- `evals/`: Source and run configurations for automated evaluation harnesses using EvalBench (automated functional testing of prebuilt tool configs).  
- `docs/en/`: Developer and user documentation structured by topics (concepts, integrations, samples, references).

This modular layout fosters clear ownership, ease of adding new database backends (Sources) and capabilities (Tools), and strong testing infrastructure.  
Sources: [DEVELOPER.md:1-186](), [GEMINI.md:18-31](), [internal/sources/dataplex/dataplex.go:1-50]()

---

## Adding a New Source or Tool

### New Source

A **Source** represents a database or service connector supporting multiple tools. To add one:

1. Implement the `SourceConfig` interface: this struct declares YAML config parameters for connection and credentials.  
2. Implement the `Source` interface: manages the actual connection and client handles, exposes underlying APIs for tools.  
3. Register your source type with the global `sources.Register` map in an `init()` function.  
4. Implement an `Initialize()` method that sets up the connection using config parameters, often instrumented with telemetry (`sources.InitConnectionSpan`).  
5. Add the source's package import to `cmd/internal/imports.go` to ensure registration on binary startup.  

### New Tool

A **Tool** is an executable action, such as a SQL query or data fetch, running atop a Source. To add one:

1. Implement the `ToolConfig` interface—handles YAML config parsing and tool initialization with sources.  
2. Implement the `Tool` interface—defines the core logic in `Invoke()` using an associated Source.  
3. Provide Manifest structs for both native (SDK) and MCP protocol exposure.  
4. Register and wire your tool in prebuilt configurations (`internal/prebuiltconfigs/`).  
5. Add to `imports.go` for tool registration.  

High-level Data Flow Diagrams:

**Source Initialization Flow**

```mermaid
graph TD
  subgraph "Configuration Space"
    YAML["tools.yaml (kind: source)"] --> DECODER["yaml.Decoder"]
  end

  subgraph "Code Entity Space"
    DECODER -->|Lookup 'type' key| REGISTRY["sources.Register() map"]
    REGISTRY -->|Factory creates| CONFIG_STRUCT["SourceConfig struct"]
    CONFIG_STRUCT -->|Initialize()| SOURCE_STRUCT["Source struct instance"]
  end

  subgraph "Resource Management"
    SOURCE_STRUCT -->|Stored in| RES_MGR["resources.ResourceManager"]
  end
```

**Tool Invocation Flow**

```mermaid
graph LR
  subgraph "Natural Language Space"
    REQ["LLM Request ('Search for sales data')"]
  end

  subgraph "Code Entity Space"
    REQ --> ROUTER["server.toolInvokeHandler"]
    ROUTER -->|GetTool| RES_MGR["resources.ResourceManager"]
    RES_MGR -->|Return tool instance| TOOL_INST["tools.Tool"]
    ROUTER -->|ParseParams| PARAM_PARSE["parameters.ParseParams()"]
    TOOL_INST -->|Invoke()| TOOL_IMP["Concrete Tool Implementation"]
    TOOL_IMP -->|Uses Source| SOURCE_PROV["tools.SourceProvider"]
    SOURCE_PROV -->|Calls client| DB_CLIENT["DB SDK Client"]
  end
```

For a detailed step-by-step guide on adding new sources or tools, see the child page **[Adding a New Source or Tool](#11.1)**.  
Sources: [internal/sources/dataplex/dataplex.go:55-82, 83-129, 133-140, 183-184](), [DEVELOPER.md:181-213](), [GEMINI.md:18-31](), [internal/prebuiltconfigs/tools/dataplex.yaml:1-30]()

---

## Error Categorization & Handling

Proper error categorization aligns with MCP and improves agentic workflows. Toolbox classifies errors into two types:

| Category     | Type                    | Description                                 | MCP & HTTP Behavior           |
|--------------|-------------------------|---------------------------------------------|------------------------------|
| Agent Error  | `util.AgentError`        | Input or execution errors fixable by LLM (e.g. SQL syntax mistake, missing parameter) | Returns `isError: true` with HTTP 200, enabling LLM to retry. |
| Server Error | `util.ClientServerError` | Infrastructure errors requiring human action (e.g. DB down, auth failure) | Returns JSON-RPC error and HTTP 500, halting invocation. |

Tool implementations **must** return these typed errors from their `Invoke()` and `ParseParams()` methods to signal LLM-friendly errors vs. hard failures.

**Error Wrapping Example:**

```go
func (t *MyTool) Invoke(ctx context.Context, sp tools.SourceProvider, params parameters.ParamValues, token tools.AccessToken) (any, util.ToolboxError) {
    res, err := t.db.Exec(ctx, params.SQL)
    if err != nil {
        // Syntax or query error likely fixable by LLM
        return nil, util.NewAgentError("error executing SQL query", err)
    }
    return res, nil
}
```

For full conventions on error categorization in tools and parameters, see the detailed notes in the developer guide and child page **[Adding a New Source or Tool](#11.1)**.  
Sources: [DEVELOPER.md:145-178]()

---

## Naming Conventions

Consistent naming conventions optimize clarity and LLM usability.

| Aspect         | Definition                                  | Convention                                                                                     |
|----------------|---------------------------------------------|------------------------------------------------------------------------------------------------|
| Tool Name      | Identifier the LLM uses to invoke a tool. | Use `snake_case` with underscores, no product prefix. Example: `list_collections`             |
| Tool Type      | Categorizes a tool in YAML configs.        | Use `kebab-case` with hyphens, include product name prefix. Example: `firestore-list-collections` |

Tool names **should not** contain product names; tool types **should** include them. Changing tool type is a breaking change, while tool name changes are non-breaking.

Example snippet:

```yaml
kind: tool
name: cancel_hotel          # tool name (snake_case, no product prefix)
type: postgres-sql          # tool type (kebab-case, product-prefixed)
source: my_pg_source
```

Sources: [DEVELOPER.md:98-142](), [GEMINI.md:86-91]()

---

## Development Environment Setup & Building

Prerequisites:

- Install [Go 1.23+](https://go.dev/doc/install)  
- Configure access to required databases for integration testing  
- Manage dependencies via:  
  ```bash
  go get
  go mod tidy
  ```

Building and running:

- Run the server locally with:  
  ```bash
  go run .
  ```
- List CLI flags and options via:  
  ```bash
  go run . --help
  ```
- Test server endpoint via:  
  ```bash
  curl http://127.0.0.1:5000
  ```

### Cross-Compiling for Windows

Requires the Zig compiler (for CGO C/C++ cross compiling):

1. Download Zig for your platform.  
2. Build with environment variables:  
   ```bash
   GOOS=windows GOARCH=amd64 CGO_ENABLED=1 \
   CC="$HOME/zig-x86_64-linux-0.15.2/zig cc -target x86_64-windows-gnu" \
   CXX="$HOME/zig-x86_64-linux-0.15.2/zig c++ -target x86_64-windows-gnu" \
   go build -o toolbox.exe
   ```

Sources: [DEVELOPER.md:1-79]()

---

## Automated Issue & PR Triage

The project uses automated GitHub workflows and bots to assign issues and pull requests to relevant teams and maintainers:

- `.github/blunderbuss.yml` configures automatic assignment by product labels to specific owner teams and maintainers.  
- Labels defined in `.github/labels.yaml` categorize issues by type, priority, status, and product, enabling filtering and triage workflows.  
- PR template and contribution guide enforce best practices and conventional commit formats.  
- Gemini Code Assist bot provides automated code reviews and feedback on PRs, triggered by comments such as `/gemini review`.

---

## Testing

- Unit tests are co-located with source code and run with:  
  ```bash
  go test -race -v ./cmd/... ./internal/...
  ```
- Integration tests live in `tests/`, organized per source backend, requiring appropriate environment variables for credentials.  
- EvalBench harness in `evals/` runs automated scenario tests on prebuilt configurations, orchestrated by CI with Cloud Build steps described in `.ci/evals.cloudbuild.yaml` and helper script `.ci/run_evals.sh`.

For details on the evaluation harness setup and sample test pipelines, see the child page **[Evaluation Harness (evals/) & Sample Tests](#11.2)**.

---

## Contribution Process

- Contributions require signing the Google Contributor License Agreement (CLA) if not done previously.  
- Follow community guidelines as in the `CONTRIBUTING.md`, including PR size, scope, commit message format (Conventional Commits), testing, and documentation updates.  
- All contributions undergo review; maintainers aim for 2-5 day turnaround with possible automated bot feedback.  
- Use the label and assignment automation to properly surface issues and PRs to teams.  
- Maintainers follow a defined playbook for bug triage, including labeling, prioritization, and closure targets.

For in-depth implementation guidance on new Sources or Tools, testing, and documentation, see **[Adding a New Source or Tool](#11.1)**. For PR processes and community norms, consult the formal **[CONTRIBUTING.md](./CONTRIBUTING.md)** and maintainer playbook.

---

## Summary

This high-level overview introduces core topics critical for developers contributing to or extending the MCP Toolbox:

- Organized repo layout for modular development  
- Clear conventions for naming, error handling, and interfaces  
- Automation in issue/PR assignment and code review with Gemini  
- Thorough testing strategies including EvalBench harnesses  
- Stepwise expansion covered in detailed child pages  

For implementation details and hands-on guides, consult the following child pages:

- [Adding a New Source or Tool](#11.1)  
- [Evaluation Harness (evals/) & Sample Tests](#11.2)

These child pages contain technical instructions, sample code references, and walkthroughs essential for developing and verifying new sources, tools, and configurations.

---

**Sources:**  
[DEVELOPER.md:1-186](), [GEMINI.md:18-103](), [.github/blunderbuss.yml:1-202](), [CONTRIBUTING.md:1-122](), [.ci/evals.cloudbuild.yaml:1-178](), [.ci/run_evals.sh:1-155]()

---

