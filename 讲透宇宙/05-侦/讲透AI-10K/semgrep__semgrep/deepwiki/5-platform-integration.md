<!-- source: DeepWiki mcp.deepwiki.com · repo semgrep/semgrep · page 5 Platform Integration · fetched 2026-11-19 -->

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [mypy.ini](mypy.ini)
- [perf/bench/dogfood/prep](perf/bench/dogfood/prep)
- [perf/bench/dogfood/semgrep_r_all.yml.gz](perf/bench/dogfood/semgrep_r_all.yml.gz)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



## Purpose and Scope

This document describes how Semgrep integrates with the Semgrep App platform (semgrep.dev), the centralized service that provides enterprise features, rule management, and findings orchestration. Platform integration enables:

- **CI/CD scanning** with deployment-specific rules and centralized findings management
- **Metrics collection** for usage analytics and performance monitoring  
- **Authentication** and token-based API access
- **MCP (Model Context Protocol)** server for LLM/AI tool integration

For details on specific API endpoints and HTTP communication, see [Semgrep App API](#5.1). For metrics payload structure and telemetry configuration, see [Metrics and Telemetry](#5.2). For LLM integration capabilities, see [MCP Server](#5.3).

---

## Authentication and Token Management

Platform integration requires an authentication token stored in `~/.semgrep/settings.yml`. Users obtain tokens via `semgrep login`, which initiates an OAuth flow with the Semgrep App.

**Token Storage and Retrieval**

The `Auth` module ([src/osemgrep/configuring/Auth.ml]()) defines the `token` type and provides capability-based access control through the `cap_token` capability. Tokens are read from:

1. `SEMGREP_APP_TOKEN` environment variable
2. `~/.semgrep/settings.yml` file

```mermaid
graph TB
    User["User"]
    CLI["semgrep login<br/>cli/src/semgrep/commands/login.py"]
    Browser["Web Browser"]
    Backend["Semgrep App<br/>semgrep.dev"]
    Settings["~/.semgrep/settings.yml"]
    
    User -->|"1. Runs"| CLI
    CLI -->|"2. Opens URL"| Browser
    Browser -->|"3. OAuth flow"| Backend
    Backend -->|"4. Returns token"| Browser
    Browser -->|"5. Token displayed"| User
    User -->|"6. Enters token"| CLI
    CLI -->|"7. Saves token"| Settings
    
    subgraph "Token Usage"
        Scan["semgrep ci"]
        Settings2["~/.semgrep/settings.yml"]
        Env["SEMGREP_APP_TOKEN"]
        
        Scan -->|"Reads from"| Settings2
        Scan -->|"Or reads from"| Env
    end
```

**Token Validation**

The `deployment_config` function ([src/osemgrep/networking/Semgrep_App.ml:295-322]()) validates tokens by querying the `/api/agent/deployments/current` endpoint. This returns deployment metadata including the deployment name and ID, confirming the token is valid.

**Sources:** [src/osemgrep/configuring/Auth.ml](), [src/osemgrep/networking/Semgrep_App.ml:295-322](), [cli/src/semgrep/commands/login.py]()

---

## Communication Architecture

Platform integration involves three primary communication paths, each serving distinct purposes:

**Communication Paths Diagram**

```mermaid
graph LR
    subgraph "Semgrep CLI/Core"
        OSemgrep["osemgrep<br/>(OCaml)"]
        Pysemgrep["pysemgrep<br/>(Python)"]
        MCP["MCP Server<br/>mcp/server.py"]
    end
    
    subgraph "Semgrep App Platform"
        API["REST API<br/>semgrep.dev/api"]
        Metrics["Metrics Endpoint<br/>metrics.semgrep.dev"]
    end
    
    OSemgrep -->|"CI Scan Protocol<br/>start_scan, upload_findings"| API
    Pysemgrep -->|"CI Scan Protocol<br/>start_scan, upload_findings"| API
    OSemgrep -->|"Metrics Payload<br/>POST /metrics"| Metrics
    Pysemgrep -->|"Metrics Payload<br/>POST /metrics"| Metrics
    MCP -->|"Deployment Config<br/>Tool Execution"| API
    MCP -->|"Metrics + Traces"| Metrics
```

| Communication Path | Protocol | Purpose | Primary Module |
|-------------------|----------|---------|----------------|
| **CI Scan** | HTTP/JSON over `/api/cli/scans` and `/api/agent/scans/{id}` | Start scans, upload findings, report completion | `Semgrep_App.ml`, `Ci_subcommand.ml` |
| **Metrics** | HTTP/JSON to `metrics.semgrep.dev` | Usage analytics, performance data, telemetry | `Metrics_.ml`, `metrics.py` |
| **MCP** | RPC over stdin/stdout + HTTP to platform | LLM tool integration, scan execution | `mcp/server.py`, `mcp/semgrep.py` |

**Sources:** [src/osemgrep/networking/Semgrep_App.ml](), [src/osemgrep/cli_ci/Ci_subcommand.ml](), [cli/src/semgrep/mcp/server.py]()

---

## CI Scan Workflow

The `semgrep ci` command implements a three-phase protocol for communicating scan results to the platform:

### Phase 1: Scan Initialization

**Function:** `start_scan` ([src/osemgrep/networking/Semgrep_App.ml:144-189]())

The client sends a `scan_request` ([cli/src/semgrep/semgrep_interfaces/semgrep_output_v1.atd]()) containing:
- **Project metadata**: Git repository info, CI environment, branch/commit
- **Scan metadata**: CLI version, unique scan ID, requested products
- **Project config**: Optional `.semgrepconfig.yml` settings

The platform responds with a `scan_response` containing:
- **Scan ID**: Unique identifier for this scan
- **Deployment config**: Name, ID, display settings
- **Rules**: Complete rule set as JSON (may be 50MB+)
- **FIPS mode flag**: Whether to use FIPS-compliant hashing

```mermaid
sequenceDiagram
    participant CLI as semgrep ci<br/>Ci_subcommand.ml
    participant Meta as Project Metadata<br/>Git_metadata.ml
    participant App as Semgrep App<br/>/api/cli/scans
    
    CLI->>Meta: Generate project metadata<br/>(repo, branch, commit)
    Meta-->>CLI: project_metadata
    
    CLI->>CLI: Generate scan_metadata<br/>(cli_version, unique_id)
    
    CLI->>App: POST start_scan_route<br/>scan_request
    Note over CLI,App: Body: {project_metadata,<br/>scan_metadata, project_config}
    
    App-->>CLI: scan_response
    Note over CLI,App: {scan_id, deployment,<br/>rules (JSON), fips_mode}
    
    CLI->>CLI: Decode JSON rules<br/>decode_json_rules()
```

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:434-488](), [src/osemgrep/networking/Semgrep_App.ml:144-189]()

### Phase 2: Results Upload

**Function:** `upload_findings` ([src/osemgrep/networking/Semgrep_App.ml:196-244]())

After completing the scan, the client uploads results in two requests:

1. **POST to `/api/agent/scans/{scan_id}/results`** with `ci_scan_results`:
   - `findings`: List of security findings with positions, severity, metadata
   - `ignores`: Findings marked with `nosemgrep` comments
   - `searched_paths`: All files successfully scanned
   - `skipped_paths`: Files that failed to scan (timeout, OOM, etc.)
   - `rule_ids`: All rule IDs that were executed
   - `contributions`: Git author statistics from last 30 days

2. **POST to `/api/agent/scans/{scan_id}/complete`** with `ci_scan_complete`:
   - `exit_code`: 0 if no blocking findings, 1 if blocking findings present
   - `stats`: Performance metrics (timing, parse rates, error counts)
   - `dependencies`: Package manager lockfile data (if SCA enabled)

**Finding Categorization**

Findings are categorized by the `partition_findings` function ([src/osemgrep/cli_ci/Ci_subcommand.ml:565-586]()):

```mermaid
graph TD
    AllMatches["All Matches<br/>Out.cli_match list"]
    
    AllMatches --> CheckIgnored{"extra.is_ignored?"}
    
    CheckIgnored -->|"Yes"| Ignored["Ignored Findings<br/>(nosemgrep comments)"]
    CheckIgnored -->|"No"| CheckCAI{"Rule ID matches<br/>r2c-internal-cai?"}
    
    CheckCAI -->|"Yes"| CAI["CAI Findings<br/>(internal rules)"]
    CheckCAI -->|"No"| CheckBlocking{"finding_is_blocking?<br/>(metadata checks)"}
    
    CheckBlocking -->|"Yes"| Blocking["Blocking Findings<br/>(dev.semgrep.actions=['block'])"]
    CheckBlocking -->|"No"| NonBlocking["Non-blocking Findings<br/>(warnings, informational)"]
    
    Blocking --> ExitCode1["Exit Code: 1"]
    NonBlocking --> ExitCode0["Exit Code: 0"]
    CAI --> NotReported["Not counted in exit code"]
    Ignored --> NotReported
```

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:711-885](), [src/osemgrep/networking/Semgrep_App.ml:196-244]()

### Phase 3: Error Handling

**Function:** `report_failure` ([src/osemgrep/networking/Semgrep_App.ml:251-281]())

If the scan fails at any point (parsing errors, network issues, semgrep-core crashes), the client sends a `ci_scan_failure` to `/api/agent/scans/{scan_id}/error` with:
- `exit_code`: The exit code that will be returned
- `stderr`: Error output (currently empty, TODO in code)

This allows the platform to record partial scan results and display appropriate error messages in the UI.

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:251-281](), [src/osemgrep/cli_ci/Ci_subcommand.ml:484-486]()

---

## Metrics Collection

Semgrep collects usage metrics in both Python and OCaml, converging to a single `Payload` structure defined in `semgrep_metrics.atd`. Metrics are sent to `https://metrics.semgrep.dev` after scan completion.

### Metrics Configuration

**MetricsState Enum** ([cli/src/semgrep/metrics.py:81-92](), [src/osemgrep/core/Metrics_.ml:138]())

| State | Behavior | Trigger Condition |
|-------|----------|-------------------|
| `ON` | Always send metrics | Explicitly set via `--metrics=on` |
| `OFF` | Never send metrics | Explicitly set via `--metrics=off` |
| `AUTO` | Send conditionally | Default; sends if using registry rules or logged in |

The `is_enabled` function ([cli/src/semgrep/metrics.py:601-626](), [src/osemgrep/core/Metrics_.ml:280-295]()) implements the AUTO logic:

```python
if self.metrics_state == MetricsState.AUTO:
    using_app = state.app_session.is_authenticated
    return self.is_using_registry or using_app
return self.metrics_state == MetricsState.ON
```

### Metrics Payload Structure

**Core Payload Components**

```mermaid
graph TB
    Payload["Payload<br/>semgrep_metrics.atd"]
    
    Payload --> Event["Event Metadata"]
    Payload --> Env["Environment"]
    Payload --> Perf["Performance"]
    Payload --> Value["Value"]
    Payload --> Errors["Errors"]
    Payload --> ParseRate["Parse Rate"]
    Payload --> Extension["Extension"]
    Payload --> MCP["MCP"]
    
    Event --> EventID["event_id: UUID"]
    Event --> UserID["anonymous_user_id: UUID"]
    Event --> Started["started_at: Timestamp"]
    Event --> Sent["sent_at: Timestamp"]
    
    Env --> Version["version: string"]
    Env --> OS["os: string"]
    Env --> CI["ci: string option"]
    Env --> Auth["isAuthenticated: bool"]
    Env --> Project["projectHash: SHA256 option"]
    Env --> Rules["rulesHash: SHA256 option"]
    
    Perf --> NumRules["numRules: int option"]
    Perf --> NumTargets["numTargets: int option"]
    Perf --> Bytes["totalBytesScanned: int option"]
    Perf --> FileStats["fileStats: file_stats list"]
    Perf --> RuleStats["ruleStats: rule_stats list"]
    
    Value --> Features["features: string list"]
    Value --> Findings["numFindings: int option"]
    Value --> Engine["engineRequested: string"]
```

**Privacy-Preserving Data Collection**

All sensitive data is hashed or anonymized before collection:

1. **Project URLs**: SHA256 hash of normalized URL ([src/osemgrep/core/Metrics_.ml:400-411]())
2. **Rule Content**: SHA256 hash of rule text ([src/osemgrep/core/Metrics_.ml:421-446]())
3. **Config Names**: SHA256 hash of config string ([src/osemgrep/core/Metrics_.ml:413-419]())
4. **User ID**: Random UUID generated once and stored in settings ([src/osemgrep/core/Metrics_.ml:326-341]())

**What is NOT collected:**
- Source code content
- File paths (only file sizes and extension counts)
- Rule match content (only rule IDs and counts)
- Environment variables (except `CI` presence)
- Git commit messages or author names (only anonymized contribution counts)

**Sources:** [cli/src/semgrep/metrics.py:118-154](), [src/osemgrep/core/Metrics_.ml:159-242]()

### Metrics Pipeline

```mermaid
sequenceDiagram
    participant CLI as Semgrep CLI
    participant Metrics as Metrics Module<br/>(Python or OCaml)
    participant Gateway as API Gateway<br/>Telemetry
    participant Lambda as Lambda Function<br/>metrics-handler
    participant Kinesis as Kinesis Stream<br/>semgrep-cli-telemetry
    participant S3 as S3 Bucket<br/>semgrep-cli-metrics
    participant Snow as Snowflake<br/>SEMGREP_CLI_TELEMETRY
    
    CLI->>Metrics: Collect metrics during scan
    Note over Metrics: add_configs, add_rules,<br/>add_targets, add_findings
    
    CLI->>Metrics: prepare_to_send()<br/>(set sent_at timestamp)
    
    CLI->>Gateway: POST https://metrics.semgrep.dev
    Note over CLI,Gateway: Headers:<br/>- Content-Type: application/json<br/>- User-Agent: Semgrep/version<br/>- X-Semgrep-Scan-ID: uuid
    
    Gateway->>Lambda: Forward JSON payload
    Lambda->>Lambda: Add IP, User-Agent<br/>to payload
    Lambda->>Kinesis: Write to stream
    
    Kinesis->>S3: Backup payload
    Kinesis->>Snow: Stream to table
    
    Note over Snow: Available for<br/>Metabase queries
```

**Sources:** [cli/src/semgrep/metrics.py:646-693](), [src/osemgrep/core/Metrics_.ml:342-343](), [src/osemgrep/networking/Semgrep_Metrics.ml]()

---

## MCP (Model Context Protocol) Integration

The MCP server ([cli/src/semgrep/mcp/server.py]()) enables LLM tools like Claude to execute Semgrep scans and retrieve findings. It runs as a FastMCP server that communicates with Semgrep via RPC and the platform via HTTP.

### MCP Architecture

```mermaid
graph TB
    subgraph "LLM Client (Claude, etc.)"
        LLM["LLM Agent"]
    end
    
    subgraph "MCP Server Process"
        FastMCP["FastMCP Server<br/>mcp/server.py"]
        Tools["MCP Tools<br/>semgrep_scan,<br/>semgrep_rule_schema,<br/>get_supported_languages"]
        Context["SemgrepContext<br/>RPC Session, Token, Span"]
    end
    
    subgraph "Semgrep Execution"
        RPC["RPC Client<br/>rpc.py"]
        Core["semgrep-core<br/>(OCaml)"]
    end
    
    subgraph "Platform"
        AppAPI["Semgrep App API<br/>/api/agent/deployments"]
        MetricsAPI["Metrics API<br/>metrics.semgrep.dev"]
    end
    
    LLM <-->|"MCP Protocol<br/>(stdin/stdout)"| FastMCP
    FastMCP --> Tools
    Tools --> Context
    Context --> RPC
    RPC <-->|"RPC Protocol"| Core
    FastMCP -->|"HTTP/REST"| AppAPI
    FastMCP -->|"Metrics + Traces"| MetricsAPI
```

**MCP Tools Available**

| Tool | Purpose | Implementation |
|------|---------|----------------|
| `semgrep_scan` | Execute scan on code files | [cli/src/semgrep/mcp/server.py:610-732]() |
| `semgrep_scan_local_files` | Scan local filesystem paths | [cli/src/semgrep/mcp/server.py:735-841]() |
| `semgrep_rule_schema` | Get rule schema for validation | [cli/src/semgrep/mcp/server.py:453-479]() |
| `get_supported_languages` | List supported languages | [cli/src/semgrep/mcp/server.py:483-493]() |
| `findings_elicitation` | Interactive finding triage | [cli/src/semgrep/mcp/server.py:379-425]() |

### MCP Scan Execution

When an LLM requests a scan via `semgrep_scan`, the MCP server:

1. **Validates input** using Pydantic models ([cli/src/semgrep/mcp/models.py]())
2. **Creates temporary files** from code content ([cli/src/semgrep/mcp/server.py:164-215]())
3. **Invokes semgrep** via `run_semgrep_via_rpc` ([cli/src/semgrep/mcp/semgrep.py:139-282]())
4. **Parses output** as `SemgrepScanResult` ([cli/src/semgrep/mcp/models.py:73-104]())
5. **Collects metrics** with span tracing ([cli/src/semgrep/mcp/utilities/tracing.py:97-117]())
6. **Returns findings** to the LLM

**Security Considerations**

Path traversal protection is enforced in `safe_join` ([cli/src/semgrep/mcp/server.py:90-120]()) and `validate_absolute_path` ([cli/src/semgrep/mcp/server.py:124-146]()). All file paths are normalized and checked against the base directory to prevent escapes.

**Sources:** [cli/src/semgrep/mcp/server.py](), [cli/src/semgrep/mcp/semgrep.py](), [cli/src/semgrep/mcp/utilities/tracing.py]()

---

## Data Flow Summary

The following table summarizes what data flows between Semgrep and the platform:

| Data Type | Direction | Content | Privacy | Module |
|-----------|-----------|---------|---------|--------|
| **Authentication Token** | Platform → CLI | API token string | Stored in `~/.semgrep/settings.yml` | `Auth.ml` |
| **Deployment Config** | Platform → CLI | Deployment name, ID, display settings | Not sensitive | `Semgrep_App.ml` |
| **Rules** | Platform → CLI | Complete rule set as JSON (may be 50MB) | Not sensitive | `Semgrep_App.ml` |
| **Findings** | CLI → Platform | Matches with positions, severity, rule IDs | No source code sent | `Ci_subcommand.ml` |
| **Scan Metadata** | CLI → Platform | CLI version, scan ID, requested products | Not sensitive | `Ci_subcommand.ml` |
| **Project Metadata** | CLI → Platform | Hashed repo URL, branch name, commit SHA | URL hashed | `Git_metadata.ml` |
| **Metrics Payload** | CLI → Platform | Performance stats, rule/config hashes, feature flags | All sensitive data hashed | `Metrics_.ml`, `metrics.py` |
| **Contributions** | CLI → Platform | Anonymized git author stats (last 30 days) | No names or emails | `Parse_contribution.ml` |
| **MCP Traces** | MCP → Platform | OpenTelemetry spans with metrics | No source code sent | `mcp/utilities/tracing.py` |

**Sources:** [src/osemgrep/networking/Semgrep_App.ml](), [src/osemgrep/cli_ci/Ci_subcommand.ml](), [src/osemgrep/core/Metrics_.ml](), [cli/src/semgrep/metrics.py]()

---

