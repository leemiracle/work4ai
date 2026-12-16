<!-- source: DeepWiki mcp.deepwiki.com · repo semgrep/semgrep · page 3 Python-OCaml Interop · fetched 2026-11-19 -->

# Python-OCaml Interop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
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
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [release_changes.md](release_changes.md)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/core/Version.ml](src/core/Version.ml)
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

This document describes how Semgrep's Python CLI (pysemgrep) and OCaml core (semgrep-core) communicate across the language boundary. It covers the motivation for the hybrid architecture, the RPC mechanism that enables communication, and how type safety is maintained.

For details about:
- The specific RPC protocol format, see [RPC Protocol](#3.1)
- Type definitions and schema, see [ATD Type Definitions](#3.2)  
- Available RPC endpoints, see [RPC Handlers](#3.3)
- The Python CLI layer, see [CLI and Commands](#4)
- The OCaml core engine, see [Core Architecture](#2)

## Motivation for Hybrid Architecture

Semgrep uses a dual-language architecture where Python handles user interaction, configuration, and orchestration, while OCaml performs computationally intensive analysis tasks. This design provides several benefits:

| Aspect | Python Layer | OCaml Layer |
|--------|-------------|-------------|
| **Primary Role** | User interface, workflow orchestration | Pattern matching, parsing, analysis |
| **Performance** | Adequate for I/O and coordination | High performance for CPU-intensive work |
| **Ecosystem** | Rich libraries for CLI, HTTP, packaging | Strong type system, parser generators |
| **Distribution** | Easy PyPI packaging | Static binary compilation |
| **Migration Path** | Allows gradual migration to OCaml | Can incrementally take over Python features |

The RPC boundary allows functionality to be incrementally migrated from Python to OCaml without requiring a complete rewrite.

**Sources:** [CHANGELOG.md:1-773](), [Makefile:1-432](), [Dockerfile:1-438]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Python Process"
        CLI["cli.py<br/>Main Entry Point"]
        Commands["Command Handlers<br/>scan.py, ci.py"]
        RpcSession["RpcSession<br/>rpc.py"]
    end
    
    subgraph "RPC Protocol"
        Stdin["STDIN<br/>Length-Prefixed JSON"]
        Stdout["STDOUT<br/>Length-Prefixed JSON"]
    end
    
    subgraph "OCaml Subprocess"
        RpcDispatcher["RPC.handle_call()<br/>RPC.ml"]
        Handlers["RPC_return module<br/>Implementation"]
        Core["Core Engine<br/>Core_scan.ml, etc."]
    end
    
    CLI --> Commands
    Commands --> RpcSession
    RpcSession -->|"spawn --rpc"| RpcDispatcher
    RpcSession -->|"write packet"| Stdin
    Stdin --> RpcDispatcher
    RpcDispatcher --> Handlers
    Handlers --> Core
    Core --> Handlers
    Handlers --> RpcDispatcher
    RpcDispatcher -->|"write packet"| Stdout
    Stdout --> RpcSession
    
    style RpcSession fill:#e1f5ff
    style RpcDispatcher fill:#ffe1e1
```

**Communication Model:**
- Python spawns OCaml as a subprocess with the `--rpc` flag
- Communication occurs over stdin/stdout using length-prefixed JSON packets
- Multiple RPC calls can be made within a single session
- The subprocess is kept alive between calls for efficiency

**Sources:** [cli/src/semgrep/rpc.py:1-400](), [src/rpc/RPC.ml:1-157]()

## RPC Session Management

The Python side manages the lifecycle of the OCaml subprocess through the `RpcSession` class:

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Opening: __enter__()
    Opening --> Open: subprocess.Popen()
    Open --> Calling: rpc_call()
    Calling --> Open: response received
    Open --> Closing: __exit__()
    Closing --> Closed: proc.terminate()
    Closed --> [*]
    
    Open --> Error: timeout/error
    Error --> Closing
```

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `RpcSession` | [cli/src/semgrep/rpc.py:58-201]() | Context manager for subprocess lifecycle |
| `rpc_call()` | [cli/src/semgrep/rpc.py:204-283]() | Sends request, receives response |
| `--rpc` mode | OCaml binary flag | Enables RPC server mode |

**Session Lifecycle:**

1. **Initialization**: Python determines which binary to spawn (`semgrep-core` vs `osemgrep`)
2. **Spawning**: Subprocess created with `--rpc` flag
3. **Communication**: Multiple RPC calls exchanged via stdin/stdout
4. **Cleanup**: Subprocess terminated gracefully (with timeout)

**Sources:** [cli/src/semgrep/rpc.py:58-283]()

## Protocol Overview

The RPC protocol uses a simple framing mechanism to delimit messages:

```mermaid
sequenceDiagram
    participant P as Python<br/>RpcSession
    participant I as stdin
    participant O as stdout
    participant M as OCaml<br/>RPC.ml
    
    Note over P,M: Session Start
    P->>M: spawn with --rpc flag
    
    Note over P,M: RPC Call
    P->>P: Serialize FunctionCall to JSON
    P->>P: Prepend 4-byte length (big-endian)
    P->>I: Write length + JSON packet
    I->>M: Read 4-byte length
    M->>I: Read N bytes of JSON
    M->>M: Parse JSON to function_call
    M->>M: handle_call() dispatcher
    M->>M: Execute function
    M->>M: Serialize function_return to JSON
    M->>M: Prepend 4-byte length
    M->>O: Write length + JSON packet
    O->>P: Read 4-byte length
    P->>O: Read N bytes of JSON
    P->>P: Parse JSON to FunctionReturn
    P->>P: Return result
    
    Note over P,M: Session End
    P->>M: Close stdin
    M->>M: Exit gracefully
```

**Packet Format:**
- **Header**: 4 bytes, big-endian unsigned integer specifying payload length
- **Payload**: UTF-8 encoded JSON string

The protocol is stateless at the message level - each call is independent. For details, see [RPC Protocol](#3.1).

**Sources:** [cli/src/semgrep/rpc.py:286-372](), [src/rpc/RPC.ml:1-157]()

## Type Safety with ATD

Type safety across the Python-OCaml boundary is ensured using **ATD (Adjustable Type Definitions)**:

```mermaid
graph LR
    ATD["semgrep_output_v1.atd<br/>Type Definitions"]
    
    subgraph "Code Generation"
        ATDGen["atdgen compiler"]
    end
    
    subgraph "Python"
        PyTypes["semgrep_output_v1.py<br/>Generated Python types"]
        PyJSON["JSON serialization"]
    end
    
    subgraph "OCaml"
        MLTypes["Semgrep_output_v1_t.ml<br/>Generated OCaml types"]
        MLJSONWrite["Semgrep_output_v1_j.ml<br/>JSON writing"]
        MLJSONRead["Semgrep_output_v1_j.ml<br/>JSON reading"]
    end
    
    ATD --> ATDGen
    ATDGen -->|generate| PyTypes
    ATDGen -->|generate| MLTypes
    ATDGen -->|generate| MLJSONWrite
    ATDGen -->|generate| MLJSONRead
    
    PyTypes --> PyJSON
    PyJSON -.JSON.-> MLJSONRead
    MLJSONWrite -.JSON.-> PyJSON
```

**Key Characteristics:**
- Single source of truth for types in `.atd` files
- Both language bindings generated from same specification
- Compile-time type checking in both languages
- Automatic JSON serialization/deserialization
- Version compatibility through schema evolution

For details on ATD schemas, see [ATD Type Definitions](#3.2).

**Sources:** [cli/src/semgrep/semgrep_interfaces/](), [dune-project:1-603]()

## RPC Operations

The RPC interface exposes several categories of operations:

### Output Formatting

| Operation | Python Call | OCaml Handler | Purpose |
|-----------|-------------|---------------|---------|
| `format()` | [cli/src/semgrep/rpc_call.py:30-37]() | [src/rpc/RPC_return.ml]() | Format CLI output to text |
| `sarif_format()` | [cli/src/semgrep/rpc_call.py:52-61]() | [src/rpc/RPC_return.ml]() | Format output as SARIF |

### Code Modification

| Operation | Python Call | OCaml Handler | Purpose |
|-----------|-------------|---------------|---------|
| `apply_fixes()` | [cli/src/semgrep/rpc_call.py:41-48]() | [src/rpc/RPC_return.ml]() | Apply autofix edits to files |

### Metadata Collection

| Operation | Python Call | OCaml Handler | Purpose |
|-----------|-------------|---------------|---------|
| `contributions()` | [cli/src/semgrep/rpc_call.py:65-71]() | [src/rpc/RPC_return.ml]() | Get git contributor info |

### Validation

| Operation | Python Call | OCaml Handler | Purpose |
|-----------|-------------|---------------|---------|
| `validate()` | [cli/src/semgrep/rpc_call.py:75-85]() | [src/rpc/RPC_return.ml]() | Validate rule configuration |

### Supply Chain (Pro)

| Operation | Python Call | OCaml Handler | Purpose |
|-----------|-------------|---------------|---------|
| `resolve_dependencies()` | [cli/src/semgrep/rpc_call.py:89-106]() | [src/rpc/RPC.ml:85-99]() | Resolve package dependencies |
| `upload_symbol_analysis()` | [cli/src/semgrep/rpc_call.py:110-120]() | [src/rpc/RPC.ml:100-111]() | Upload symbol analysis results |

The dispatcher in [src/rpc/RPC.ml:58-159]() routes each `function_call` to the appropriate handler. For complete details, see [RPC Handlers](#3.3).

**Sources:** [cli/src/semgrep/rpc_call.py:1-160](), [src/rpc/RPC.ml:58-159]()

## Call/Response Flow

A typical RPC call follows this flow:

```mermaid
sequenceDiagram
    participant Cmd as Command Handler<br/>e.g., scan.py
    participant Wrap as RPC Wrapper<br/>rpc_call.py
    participant Sess as RpcSession<br/>rpc.py
    participant Disp as Dispatcher<br/>RPC.ml
    participant Hand as Handler<br/>RPC_return.ml
    
    Cmd->>Wrap: format(formatter, ctx, output)
    Wrap->>Wrap: Create CallFormatter
    Wrap->>Sess: rpc_call(call, RetFormatter)
    Sess->>Sess: Serialize to JSON
    Sess->>Sess: Write length + JSON to stdin
    Sess->>Disp: [via stdin]
    Disp->>Disp: Read length + JSON
    Disp->>Disp: Parse to function_call
    Disp->>Disp: Match `CallFormatter
    Disp->>Hand: format output_format ctx cli_output
    Hand->>Hand: Format output to string
    Hand-->>Disp: Return formatted string
    Disp->>Disp: Wrap in `RetFormatter
    Disp->>Disp: Serialize to JSON
    Disp->>Sess: Write length + JSON to stdout
    Sess->>Sess: Read length + JSON
    Sess->>Sess: Parse to function_return
    Sess->>Wrap: Extract RetFormatter.value
    Wrap-->>Cmd: Return formatted string
```

**Error Handling:**
- OCaml errors returned as `Error(string)` in result type
- Python logs warnings and may return None
- Subprocess failures trigger exceptions in Python
- Timeouts handled with graceful termination

**Sources:** [cli/src/semgrep/rpc_call.py:30-37](), [cli/src/semgrep/rpc.py:204-283](), [src/rpc/RPC.ml:58-159]()

## Binary Selection

The Python side determines which binary to invoke based on availability:

```mermaid
flowchart TD
    Start["RpcSession.__init__()"]
    CheckOSem{"osemgrep<br/>available?"}
    UseOSem["Use osemgrep"]
    CheckCore{"semgrep-core<br/>available?"}
    UseCore["Use semgrep-core"]
    Error["Raise Error:<br/>No binary found"]
    
    Start --> CheckOSem
    CheckOSem -->|Yes| UseOSem
    CheckOSem -->|No| CheckCore
    CheckCore -->|Yes| UseCore
    CheckCore -->|No| Error
    
    UseOSem --> Spawn["Spawn subprocess<br/>with --rpc"]
    UseCore --> Spawn
    Error --> End[["Error Exit"]]
    Spawn --> End[["Session Ready"]]
```

**Binary Priority:**
1. `osemgrep` (newer unified binary)
2. `semgrep-core` (legacy core-only binary)

**Sources:** [cli/src/semgrep/rpc.py:68-100]()

## Subprocess Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> NotStarted
    NotStarted --> Starting: __enter__()
    Starting --> Running: Popen() succeeds
    Starting --> Failed: Popen() fails
    
    Running --> Processing: rpc_call()
    Processing --> Running: call completes
    Processing --> Timeout: CALL_TIMEOUT exceeded
    Processing --> Error: exception raised
    
    Running --> Terminating: __exit__()
    Timeout --> Terminating: cleanup
    Error --> Terminating: cleanup
    
    Terminating --> TermWait: send terminate signal
    TermWait --> Killed: TERMINATE_TIMEOUT exceeded
    TermWait --> Terminated: clean exit
    Killed --> Terminated: send kill signal
    
    Failed --> [*]
    Terminated --> [*]
```

**Timeout Values:**

| Timeout | Location | Value | Purpose |
|---------|----------|-------|---------|
| `CALL_TIMEOUT` | [cli/src/semgrep/rpc.py:54]() | 10 seconds | Max time per RPC call |
| `TERMINATE_TIMEOUT` | [cli/src/semgrep/rpc.py:55]() | 2 seconds | Grace period before kill |

**Sources:** [cli/src/semgrep/rpc.py:58-283]()

## Capabilities and Security

The OCaml RPC handlers require specific capabilities to perform operations:

```mermaid
graph TB
    subgraph "Capability Types"
        Network["Cap.network<br/>HTTP requests"]
        Exec["Cap.exec<br/>Execute subprocesses"]
        Tmp["Cap.tmp<br/>Create temp files"]
        Readdir["Cap.readdir<br/>Read directories"]
        Random["Cap.random<br/>Random generation"]
        Chdir["Cap.chdir<br/>Change directory"]
    end
    
    subgraph "RPC Handlers"
        HandleCall["RPC.handle_call()"]
        Autofix["autofix()"]
        Sarif["sarif_format()"]
        Contrib["contributions()"]
        Resolve["resolve_dependencies()"]
    end
    
    HandleCall --> Autofix
    HandleCall --> Sarif
    HandleCall --> Contrib
    HandleCall --> Resolve
    
    Tmp --> Sarif
    Exec --> Contrib
    Exec --> Resolve
    Tmp --> Resolve
    Chdir --> Resolve
    Readdir --> Resolve
```

The capability system ensures that handlers only have access to the system resources they need.

**Sources:** [src/rpc/RPC.ml:45-53]()

## Metrics Collection

Both Python and OCaml collect metrics independently, which converge at the metrics endpoint:

```mermaid
graph TB
    subgraph "Python Metrics"
        PyMetrics["metrics.py<br/>Metrics class"]
        PyPayload["Payload<br/>Python-side data"]
    end
    
    subgraph "OCaml Metrics"
        MLMetrics["Metrics_.ml<br/>Metrics module"]
        MLPayload["payload<br/>OCaml-side data"]
    end
    
    subgraph "ATD Schema"
        MetricsSchema["semgrep_metrics.atd<br/>Payload type"]
    end
    
    subgraph "Backend"
        Endpoint["metrics.semgrep.dev"]
    end
    
    MetricsSchema --> PyPayload
    MetricsSchema --> MLPayload
    
    PyMetrics --> PyPayload
    MLMetrics --> MLPayload
    
    PyPayload -->|HTTP POST| Endpoint
    MLPayload -->|HTTP POST| Endpoint
```

Both layers construct metrics payloads using the same ATD schema, ensuring compatibility when sent to the telemetry endpoint.

**Sources:** [cli/src/semgrep/metrics.py:1-600](), [src/osemgrep/core/Metrics_.ml:1-600]()

## Migration Strategy

The RPC boundary enables incremental migration of features from Python to OCaml:

| Feature | Current Location | Notes |
|---------|-----------------|-------|
| Output formatting | OCaml | Migrated via RPC |
| Autofix application | OCaml | Migrated via RPC |
| Git contributions | OCaml | Migrated via RPC |
| Rule validation | OCaml | Migrated via RPC |
| Dependency resolution | OCaml (Pro) | Migrated via RPC |
| Symbol analysis | OCaml (Pro) | Migrated via RPC |
| Configuration loading | Python | Future migration candidate |
| Target management | Python | Future migration candidate |
| HTTP client (App) | Both | Separate implementations |

The pattern is to:
1. Define operation in `semgrep_output_v1.atd`
2. Generate types for both languages
3. Implement handler in OCaml
4. Add RPC dispatcher case
5. Create Python wrapper function
6. Replace Python implementation with RPC call

**Sources:** [cli/src/semgrep/rpc_call.py:1-160](), [src/rpc/RPC.ml:58-159](), [CHANGELOG.md:1-773]()

---

