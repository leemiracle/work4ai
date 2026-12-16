<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 5 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/env.go](ast/env.go)
- [cmd/bench.go](cmd/bench.go)
- [cmd/bench_test.go](cmd/bench_test.go)
- [cmd/build.go](cmd/build.go)
- [cmd/build_test.go](cmd/build_test.go)
- [cmd/check.go](cmd/check.go)
- [cmd/check_test.go](cmd/check_test.go)
- [cmd/deps.go](cmd/deps.go)
- [cmd/eval.go](cmd/eval.go)
- [cmd/eval_test.go](cmd/eval_test.go)
- [cmd/filters.go](cmd/filters.go)
- [cmd/flags.go](cmd/flags.go)
- [cmd/run.go](cmd/run.go)
- [cmd/run_test.go](cmd/run_test.go)
- [cmd/sign.go](cmd/sign.go)
- [cmd/sign_test.go](cmd/sign_test.go)
- [compile/compile.go](compile/compile.go)
- [compile/compile_test.go](compile/compile_test.go)
- [internal/presentation/presentation.go](internal/presentation/presentation.go)
- [internal/presentation/presentation_test.go](internal/presentation/presentation_test.go)
- [internal/rego/opa/engine.go](internal/rego/opa/engine.go)
- [internal/runtime/init/init.go](internal/runtime/init/init.go)
- [internal/runtime/init/init_test.go](internal/runtime/init/init_test.go)
- [logging/logging.go](logging/logging.go)
- [logging/test/test.go](logging/test/test.go)
- [rego/errors.go](rego/errors.go)
- [repl/repl.go](repl/repl.go)
- [repl/repl_test.go](repl/repl_test.go)
- [runtime/logging.go](runtime/logging.go)
- [runtime/runtime.go](runtime/runtime.go)
- [server/buffer.go](server/buffer.go)
- [server/server.go](server/server.go)
- [server/types/types.go](server/types/types.go)
- [server/writer/writer.go](server/writer/writer.go)
- [test/e2e/testing.go](test/e2e/testing.go)
- [types/decode.go](types/decode.go)
- [types/types.go](types/types.go)

</details>



The OPA CLI provides commands for evaluating policies, running OPA as a server, building bundles, testing policies, and performing policy analysis. This document covers the overall command structure, shared flags, and common usage patterns across all CLI commands.

## CLI Architecture

The OPA CLI uses the Cobra framework to implement a hierarchical command structure. Each command is registered via an `init` function and consists of parameter structures, validation logic, and execution functions.

### CLI Command Registration and Execution

```mermaid
graph TD
    A["cobra.Command"] -->|"registers via"| B["initEval"]
    A -->|"registers via"| C["initBuild"]
    A -->|"registers via"| D["initCheck"]
    A -->|"registers via"| E["initBench"]
    A -->|"registers via"| F["initDeps"]
    A -->|"registers via"| G["initSign"]
    A -->|"registers via"| H["initRun"]
    
    B -->|"creates"| I["evalCommandParams"]
    B -->|"executes"| J["eval()"]
    
    C -->|"creates"| K["buildParams"]
    C -->|"executes"| L["dobuild()"]
    
    D -->|"creates"| M["checkParams"]
    D -->|"executes"| N["checkModules()"]
    
    H -->|"creates"| O["runCmdParams"]
    H -->|"starts"| P["Runtime"]
    
    subgraph "Command Initialization"
        B
        C
        D
        E
        F
        G
        H
    end
    
    subgraph "Parameter Structures"
        I
        K
        M
        O
    end
    
    subgraph "Execution Entities"
        J
        L
        N
        P
    end
```

Sources: [cmd/eval.go:193-373](), [cmd/build.go:75-287](), [cmd/check.go:176-220](), [cmd/run.go:71-188](), [cmd/bench.go:68-150](), [cmd/deps.go:53-115](), [cmd/sign.go:47-196]()

When you run an OPA command, the CLI follows these general steps:
1. Parse command-line arguments and flags into a command-specific params struct (e.g., `evalCommandParams`).
2. Validate provided parameters (e.g., `validateEvalParams`).
3. Load specified policies, data, and input using the `loader` package.
4. Execute the requested operation using core libraries like `rego`, `ast`, or `topdown`.
5. Format and present the results using the `presentation` package.

Sources: [cmd/eval.go:115-173](), [cmd/eval.go:375-468](), [cmd/check.go:61-121]()

## Command Structure

The OPA CLI provides a range of commands for different operations. For details on the overall structure and the `run` command, see [CLI Overview](#5.1).

### Evaluation Commands
*   **eval**: Evaluate Rego queries against policies and data. Supports partial evaluation, profiling, and tracing. For details, see [Evaluation Command (eval)](#5.2).
*   **bench**: Benchmark the performance of Rego queries. For details, see [Other Commands](#5.7).

### Development and Build Commands
*   **build**: Package policies and data into gzipped tarball bundles. Supports optimization and WASM targets. For details, see [Build Command (build)](#5.3).
*   **check**: Verify Rego source files for parse and compilation errors. For details, see [Check Command (check)](#5.4).
*   **test**: Run unit tests defined with the `test_` prefix. For details, see [Test Command (test)](#5.5).
*   **fmt**: Format Rego source files for consistent style. For details, see [Other Commands](#5.7).

### Runtime and Analysis Commands
*   **run**: Start OPA as an interactive REPL or an HTTP server. For details, see [CLI Overview](#5.1).
*   **exec**: Execute policies against a set of input files in batch mode. For details, see [Exec Command (exec)](#5.6).
*   **deps**: Analyze and print dependencies of a Rego query. For details, see [Other Commands](#5.7).
*   **sign**: Generate digital signatures for policy bundles. For details, see [Other Commands](#5.7).

## Common CLI Patterns

### Shared Flags and Input Handling
Most OPA commands support shared flags for loading data and configuring the environment. These are defined as reusable components in the `cmd` package.

| Flag | Purpose | Implementation |
| :--- | :--- | :--- |
| `--data` / `-d` | Load policy or data files | `addDataFlag` [cmd/flags.go:42-44]() |
| `--bundle` / `-b` | Load paths as bundles | `addBundleFlag` [cmd/flags.go:46-48]() |
| `--input` / `-i` | Set input file path | `addInputFlag` [cmd/flags.go:54-56]() |
| `--format` / `-f` | Set output format (json, pretty) | `addOutputFormat` [cmd/flags.go:78-80]() |
| `--ignore` | Skip files during loading | `addIgnoreFlag` [cmd/flags.go:98-100]() |
| `--v0-compatible` | Use Rego v0 syntax | `addV0CompatibleFlag` [cmd/flags.go:174-176]() |
| `--v1-compatible` | Use Rego v1 syntax | `addV1CompatibleFlag` [cmd/flags.go:178-181]() |

### Rego Versioning
OPA supports multiple versions of the Rego language (v0 and v1). The CLI determines the version to use based on flags like `--v0-compatible` or `--v1-compatible`. This selection is handled by the `regoVersion()` method implemented on most command parameter structs.

```go
func (p *evalCommandParams) regoVersion() ast.RegoVersion {
	if p.v0Compatible {
		return ast.RegoV0
	} else if p.v1Compatible {
		return ast.RegoV1
	}
	return ast.DefaultRegoVersion
}
```
Sources: [cmd/eval.go:84-91](), [cmd/build.go:64-73](), [cmd/check.go:46-59]()

### Output Formatting
The CLI uses a standard presentation layer to ensure consistent output across commands. The `presentation` package handles JSON encoding, pretty-printing, and error reporting.

```mermaid
graph LR
    A["Command Result"] --> B["presentation.Output"]
    B --> C["JSON Formatter"]
    B --> D["Pretty Formatter"]
    C --> E["Stdout/Stderr"]
    D --> E
```
Sources: [cmd/eval.go:430-450](), [cmd/check.go:160-174](), [internal/presentation/presentation.go:117-435]()

## Runtime Modes

The `opa run` command acts as the entry point for the OPA runtime. It can operate in two primary modes:
1.  **Interactive REPL**: When started without `-s`, OPA provides a shell for interactive policy development.
2.  **Server Mode**: When started with `-s`, OPA initializes a `server.Server` and exposes the REST API.

Both modes share the same initialization logic via `runtime.NewRuntime`, which handles plugin registration, configuration loading, and file watching.

Sources: [cmd/run.go:75-188](), [runtime/runtime.go:33-40](), [server/server.go:62-65](), [repl/repl.go:23-26]()

For more details on specific commands, refer to the child pages:
*   [CLI Overview](#5.1)
*   [Evaluation Command (eval)](#5.2)
*   [Build Command (build)](#5.3)
*   [Check Command (check)](#5.4)
*   [Test Command (test)](#5.5)
*   [Exec Command (exec)](#5.6)
*   [Other Commands](#5.7)

---

