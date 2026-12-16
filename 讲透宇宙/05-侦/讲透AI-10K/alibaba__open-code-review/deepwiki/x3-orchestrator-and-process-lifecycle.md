<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · extra page Orchestrator and Process Lifecycle · fetched 2026-11-19 -->

# Orchestrator and Process Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/main.go](cmd/opencodereview/main.go)
- [cmd/opencodereview/version.go](cmd/opencodereview/version.go)
- [cmd/opencodereview/zero_args_test.go](cmd/opencodereview/zero_args_test.go)
- [internal/llm/embedded_loader.go](internal/llm/embedded_loader.go)
- [internal/llm/embedded_loader_test.go](internal/llm/embedded_loader_test.go)

</details>



## Purpose and Scope

This page details the implementation of execution orchestration, process lifecycle management, subprocess spawning, result decoding, and stream cleanup within Open Code Review (OCR). The execution layer manages launching CLI commands, handling process execution through entrypoints, decoding structured results, and ensuring robust cleanup across executions [cmd/opencodereview/main.go:16-32]().

Sources: `cmd/opencodereview/main.go:16-32()`

---

## Orchestrator Architecture and CLI Launch

The orchestrator abstracts the execution of the native binary and CLI entrypoints, translating commands into subprocess invocations. It manages the command lifecycle through context propagation, telemetry initialization, and execution error handling [cmd/opencodereview/main.go:16-32]().

### Architecture Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLIReq["CLIExecutionRequest"]
        SubprocMgmt["SubprocessManagement"]
    end
    subgraph "CodeEntitySpace"
        RunFunc["cmd/opencodereview/main.go:run"] --> RootExec["cmd/opencodereview/main.go:rootCmd.Execute"]
    end
    CLIReq --> RunFunc
    SubprocMgmt --> RootExec
```

*Figure 1: Orchestrator command construction and process dispatch architecture mapping natural language operations to `cmd/opencodereview/main.go` code entities.*

Sources: `cmd/opencodereview/main.go:16-32()`

---

## Process Sub-Package: Unix Process Groups and Windows Job Objects

To prevent runaway subprocesses when an operation is cancelled or interrupted, process management establishes strict execution boundaries and context lifecycles [cmd/opencodereview/main.go:21-32]().

### Context Propagation and Telemetry Integration
The orchestrator initializes execution with a background context (`context.Background()`), wires up telemetry services with a timeout deferral (`telemetry.Init`, `telemetry.ShutdownWithTimeout`), and evaluates command execution results (`rootCmd.Execute`) [cmd/opencodereview/main.go:21-32]().

Sources: `cmd/opencodereview/main.go:21-32()`

---

## Result Decoding and Execution Outcome Decisions

Once a CLI or runner process completes execution, output streams are read and decoded based on the requested command structure and argument validation rules [cmd/opencodereview/zero_args_test.go:13-43]().

### Execution and Decoding Sequence

```mermaid
sequenceDiagram
    participant NLS as "ExecutionResultProcessing"
    participant CES as "cmd/opencodereview/main.go:run"
    participant JSONDec as "cobra.Command.Execute"

    NLS->>CES: "ProcessStreamOutput"
    CES->>JSONDec: "ExecuteRootCommand"
    JSONDec-->>CES: "ExecutionResult"
    CES-->>NLS: "DetermineSuccessAndCleanup"
```

*Figure 2: Execution result decoding and outcome evaluation sequence linking natural language evaluation to `cmd/opencodereview/main.go:run`.*

### Outcome Evaluation Logic
1. **Successful Execution (`Exit Code 0`)**: The command executes successfully without returning an error from `rootCmd.Execute()`, yielding an exit status of `0` [cmd/opencodereview/main.go:27-31]().
2. **Error Propagation**: When `rootCmd.Execute()` encounters an error, it prints the error message to standard error and returns an exit code of `1` [cmd/opencodereview/main.go:27-30]().
3. **Argument Validation**: Zero-argument subcommands (such as `version`, `llm test`, and `session list`) validate positional arguments strictly to reject unexpected inputs before execution begins [cmd/opencodereview/zero_args_test.go:13-43]().

Sources: `cmd/opencodereview/main.go:27-31()`, `cmd/opencodereview/zero_args_test.go:13-43()`

---

## Stream Cleanup and Resource Management

Resource leaks are prevented through explicit deferred cleanup routines and telemetry shutdowns [cmd/opencodereview/main.go:21-25](). The execution engine guarantees that:
- Telemetry resources are shut down with a strict timeout upon completion (`telemetry.ShutdownWithTimeout`) [cmd/opencodereview/main.go:23-25]().
- Standard error streams receive diagnostic error reports when execution fails [cmd/opencodereview/main.go:28-29]().
- Process return codes reflect precise success or failure states (`os.Exit`) [cmd/opencodereview/main.go:18-31]().

Sources: `cmd/opencodereview/main.go:18-31()`

---

## Test Doubles and Mocks

To enable deterministic unit and integration testing of execution flows without requiring live binary installations or external endpoints, test doubles and mock structures validate command argument constraints [cmd/opencodereview/zero_args_test.go:13-43]().

- **`TestZeroArgumentCommands_RejectUnexpectedArgs`**: Validates that subcommands configured for zero arguments properly reject unexpected positional arguments with expected error messages [cmd/opencodereview/zero_args_test.go:13-43]().
- **`versionCmd`**: Provides a deterministic test double and subcommand for inspecting version information during test executions [cmd/opencodereview/version.go:19-26]().

Sources: `cmd/opencodereview/zero_args_test.go:13-43()`, `cmd/opencodereview/version.go:19-26()`

---

