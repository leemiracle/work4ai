# Page: Overview of OPA

# Overview of OPA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [ADOPTERS.md](ADOPTERS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [ast/builtins.go](ast/builtins.go)
- [ast/capabilities.go](ast/capabilities.go)
- [builtin_metadata.json](builtin_metadata.json)
- [capabilities.json](capabilities.json)
- [capabilities/v0.66.0.json](capabilities/v0.66.0.json)
- [capabilities/v0.68.0.json](capabilities/v0.68.0.json)
- [capabilities/v0.69.0.json](capabilities/v0.69.0.json)
- [capabilities/v0.70.0.json](capabilities/v0.70.0.json)
- [docs/docs/contrib-code.md](docs/docs/contrib-code.md)
- [docs/docs/contrib-docs.md](docs/docs/contrib-docs.md)
- [docs/docs/editor-and-ide-support.md](docs/docs/editor-and-ide-support.md)
- [docs/src/data/ecosystem/entries/fiber.md](docs/src/data/ecosystem/entries/fiber.md)
- [docs/src/data/ecosystem/entries/lula.md](docs/src/data/ecosystem/entries/lula.md)
- [docs/src/data/ecosystem/entries/tavoai.md](docs/src/data/ecosystem/entries/tavoai.md)
- [docs/src/data/ecosystem/entries/terraform-cloud.md](docs/src/data/ecosystem/entries/terraform-cloud.md)
- [internal/cmd/genopacapabilities/main.go](internal/cmd/genopacapabilities/main.go)
- [version/version.go](version/version.go)

</details>



This page introduces the Open Policy Agent (OPA) project — its purpose, the problems it solves, and how the codebase is organized at a high level. It is the entry point for understanding the entire repository.

For the detailed architecture of individual subsystems, see:
- [Architecture Overview](#1.1) — High-level architecture, major subsystems, and data flow.
- [Key Components](#1.2) — Descriptions of core packages like `ast`, `topdown`, and `rego`.
- [Version History and Release Management](#1.3) — How versions, the `CHANGELOG.md`, and capabilities are managed.
- [Dependencies and Module Structure](#1.4) — Go module layout and external dependencies.

---

## What is OPA?

Open Policy Agent (OPA) is an open-source, general-purpose policy engine that enables unified, context-aware policy enforcement across the entire stack. It decouples policy decisions from application code by providing a declarative language, **Rego**, to author rules that are evaluated against structured input data.

OPA is a graduated project in the Cloud Native Computing Foundation (CNCF).

Services integrate with OPA to answer questions such as:

| Example Question | Typical Enforcer |
|---|---|
| Can user X call operation Y on resource Z? | API gateway, microservice |
| What clusters should workload W be deployed to? | Kubernetes scheduler |
| What tags must be set on resource R before it's created? | CI/CD pipeline, Admission Controller |

*Sources: [README.md:5-79](), [ADOPTERS.md:1-60]()*

---

## Core Concept: The Policy Decision Loop

The fundamental workflow OPA implements is the decoupling of policy decision-making from policy enforcement. Services query OPA with an `input` JSON, and OPA evaluates that input against policies and local `data` to return a decision.

**Policy Decision Diagram (Request Lifecycle)**

```mermaid
sequenceDiagram
    participant S as "Service (PEP)"
    participant O as "OPA Server / Library"
    participant P as "Rego Policy Store"
    participant D as "External Data (input)"

    S->>O: "Query (input JSON)"
    O->>P: "Load compiled ast.Module"
    O->>D: "Bind input document"
    O->>O: "topdown.Eval(query, bindings)"
    O-->>S: "Decision (JSON Result)"
```

*Sources: [README.md:48-78](), [ast/builtins.go:1-20]()*

---

## Repository Structure

The repository at `github.com/open-policy-agent/opa` is a Go project containing a main module and an `e2e/` submodule. The top-level packages map to the major subsystems of the engine.

**Top-Level Package Map**

```mermaid
graph TD
    cmd["cmd/\n(CLI entry points)"]
    server["server/\n(HTTP REST API)"]
    runtime["runtime/\n(Runtime lifecycle)"]
    rego["rego/\n(High-level Go API)"]
    topdown["topdown/\n(Evaluator)"]
    ast["ast/\n(Parser + Compiler + AST)"]
    bundle["bundle/\n(Bundle I/O)"]
    plugins["plugins/\n(Plugin framework)"]
    storage["storage/inmem\n(Data store)"]
    format["format/\n(Rego formatter)"]
    wasm["internal/compiler/wasm/\n(WASM compiler)"]
    sdk["sdk/\n(Go SDK)"]
    version["version/\n(Build metadata)"]
    config["config/\n(Configuration loader)"]

    cmd --> runtime
    cmd --> server
    cmd --> rego
    runtime --> plugins
    runtime --> bundle
    server --> topdown
    rego --> topdown
    rego --> ast
    topdown --> ast
    topdown --> storage
    ast --> format
    plugins --> bundle
    plugins --> storage
    sdk --> runtime
    version --> runtime
    config --> runtime
```

*Sources: [Makefile:1-180](), [version/version.go:1-27]()*

---

## Deployment Modes

OPA is designed to be highly flexible in how it is integrated into a system:

| Mode | Entry Point | Key Package |
|---|---|---|
| **REST API Server** (`opa run`) | `cmd/` → `runtime.NewRuntime` | `runtime/`, `server/` |
| **Go Library** (High-level) | `sdk.New()` | `sdk/` |
| **Go Library** (Low-level) | `rego.New()` | `rego/` |
| **WASM-compiled Policy** | `opa build --target wasm` | `internal/compiler/wasm/` |
| **CLI one-shot** (`opa eval`) | `cmd/` → eval command | `cmd/` |

*Sources: [README.md:33-38](), [Makefile:115-165]()*

---

## Major Subsystems at a Glance

The following diagram bridges natural language concepts to the concrete Go entities used within the OPA codebase.

**Subsystem-to-Code Mapping**

```mermaid
graph LR
    subgraph "Language Processing"
        A1["ast.Module\nast.Rule\nast.Compiler"]
        A2["ast.Parser\n(parser/parser.peg)"]
        A3["format.Source()\nformat.AstWithOpts()"]
    end

    subgraph "Policy Evaluation"
        B1["topdown.Query\ntopdown.Eval()"]
        B2["topdown.BuiltinContext\nast.Builtin"]
        B3["rego.New()\nrego.PrepareForEval()"]
    end

    subgraph "Server & Runtime"
        C1["server.Server\nserver.New()"]
        C2["runtime.Runtime\nruntime.NewRuntime()"]
        C3["plugins.Manager"]
    end

    subgraph "Bundle System"
        D1["bundle.Bundle\nbundle.Reader"]
        D2["plugins/bundle.Plugin"]
        D3["download.Downloader"]
    end

    subgraph "Storage"
        E1["storage.Store\nstorage/inmem"]
        E2["storage.Transaction"]
    end

    subgraph "SDK"
        F1["sdk.OPA\nsdk.New()"]
    end

    A2 --> A1
    A1 --> B1
    B2 --> B1
    B3 --> B1
    B1 --> E1
    C1 --> B3
    C2 --> C1
    C2 --> C3
    C3 --> D2
    D2 --> D1
    D3 --> D1
    D1 --> E1
    F1 --> C2
```

*Sources: [ast/builtins.go:11-28](), [version/version.go:1-27](), [Makefile:128-140]()*

---

## Version Management

OPA follows [Semantic Versioning](http://semver.org/). Build-time information is injected into the binary via linker flags in the `Makefile` [Makefile:73-75]().

The `version` package exposes these details:
- `version.Version`: The canonical version string [version/version.go:13]().
- `version.GoVersion`: The Go version used for the build [version/version.go:16]().
- `version.Platform`: The target OS and architecture [version/version.go:19]().

Release notes and breaking changes are documented in `CHANGELOG.md` [CHANGELOG.md:1-20](). OPA also maintains a `capabilities.json` file to track which features and built-ins are available in specific versions [capabilities.json:1-100](), which is managed via the `ast` package [ast/capabilities.go:35-38]().

*Sources: [version/version.go:1-27](), [CHANGELOG.md:1-20](), [ast/capabilities.go:1-50]()*

---

## Build System Summary

OPA uses a `Makefile` to manage its build lifecycle, including WASM library compilation and Docker image creation.

| Target | Description |
|---|---|
| `make build` | Compiles the OPA binary [Makefile:102-103](). |
| `make test` | Runs Go unit tests and WASM tests [Makefile:114-115](). |
| `make generate` | Runs `go generate` and builds the WASM runtime library [Makefile:95-100](). |
| `make wasm-lib-build` | Builds the `opa.wasm` binary used by the WASM compiler [Makefile:219-227](). |
| `make image` | Builds the OPA Docker image [Makefile:105-109](). |
| `make e2e` | Runs end-to-end tests located in the `e2e/` directory [Makefile:117-123](). |
| `make check` | Runs `golangci-lint` via Docker [Makefile:160-166](). |

*Sources: [Makefile:1-250]()*

---

## Related Pages

| Topic | Page |
|---|---|
| Architecture and data flow detail | [Architecture Overview](#1.1) |
| Package-by-package descriptions | [Key Components](#1.2) |
| CHANGELOG and capabilities versioning | [Version History and Release Management](#1.3) |
| Go module layout, vendor, dependencies | [Dependencies and Module Structure](#1.4) |
| Rego language and AST | [Core Language System](#2) |
| Topdown evaluator | [Policy Evaluation](#3) |
| HTTP server and REST API | [Server and Runtime](#4) |
| CLI commands | [Command Line Interface](#5) |
| WASM compilation | [WebAssembly Support](#6) |
| Plugin system | [Plugin System](#7) |
| Bundle format and distribution | [Bundle Management](#8) |
| Go SDK | [SDK and Integrations](#10) |

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [ADOPTERS.md](ADOPTERS.md)
- [README.md](README.md)
- [cmd/run.go](cmd/run.go)
- [cmd/run_test.go](cmd/run_test.go)
- [docs/docs/contrib-code.md](docs/docs/contrib-code.md)
- [docs/docs/contrib-docs.md](docs/docs/contrib-docs.md)
- [docs/docs/editor-and-ide-support.md](docs/docs/editor-and-ide-support.md)
- [docs/src/data/ecosystem/entries/fiber.md](docs/src/data/ecosystem/entries/fiber.md)
- [docs/src/data/ecosystem/entries/lula.md](docs/src/data/ecosystem/entries/lula.md)
- [docs/src/data/ecosystem/entries/tavoai.md](docs/src/data/ecosystem/entries/tavoai.md)
- [docs/src/data/ecosystem/entries/terraform-cloud.md](docs/src/data/ecosystem/entries/terraform-cloud.md)
- [logging/logging.go](logging/logging.go)
- [logging/test/test.go](logging/test/test.go)
- [rego/rego.go](rego/rego.go)
- [rego/rego_test.go](rego/rego_test.go)
- [repl/repl.go](repl/repl.go)
- [repl/repl_test.go](repl/repl_test.go)
- [runtime/logging.go](runtime/logging.go)
- [runtime/runtime.go](runtime/runtime.go)
- [server/buffer.go](server/buffer.go)
- [server/server.go](server/server.go)
- [server/types/types.go](server/types/types.go)
- [server/writer/writer.go](server/writer/writer.go)
- [test/e2e/testing.go](test/e2e/testing.go)
- [topdown/builtins.go](topdown/builtins.go)
- [topdown/cache/cache.go](topdown/cache/cache.go)
- [topdown/copypropagation/copypropagation.go](topdown/copypropagation/copypropagation.go)
- [topdown/http.go](topdown/http.go)
- [topdown/query.go](topdown/query.go)
- [topdown/trace.go](topdown/trace.go)

</details>



This page describes the high-level structure of OPA: its major subsystems, how they relate to each other, and the path data takes from a policy source file to an evaluation result.

## Module Layout

The repository is structured as a single Go module (`github.com/open-policy-agent/opa`). The root-level packages (`ast`, `rego`, `server`, `runtime`, `topdown`, `repl`, etc.) serve as thin compatibility wrappers that delegate entirely to their counterparts under `v1/`.

| Root package | Delegates to | Role |
|---|---|---|
| `ast` | `v1/ast` | Parser, compiler, and AST types |
| `rego` | `v1/rego` | High-level evaluation API (`rego.Rego`) |
| `topdown` | `v1/topdown` | Query evaluation engine and built-ins |
| `server` | `v1/server` | HTTP REST API server implementation |
| `runtime` | `v1/runtime` | OPA instance lifecycle and plugin management |
| `repl` | `v1/repl` | Interactive shell implementation |
| `bundle` | `v1/bundle` | Bundle loading, verification, and signing |
| `storage` | `v1/storage` | Data storage interface and in-memory implementation |
| `plugins` | `v1/plugins` | Plugin framework and manager |

Sources: [rego/rego.go:17-24](), [server/server.go:8-13](), [runtime/runtime.go:10-12](), [repl/repl.go:14-16](), [topdown/query.go:3-6](), [server/types/types.go:9-11]()

---

## Subsystem Map

The diagram below shows the major subsystems and how they depend on each other.

**OPA Subsystem Dependency Graph**

```mermaid
graph TD
    CLI["cmd (cobra CLI)"]
    Runtime["runtime.Runtime"]
    Server["server.Server"]
    REPL["repl.REPL"]
    Plugins["plugins.Manager"]
    Bundle["bundle (loader/reader/writer)"]
    Storage["storage.Store / inmem"]
    RegoAPI["rego.Rego (high-level API)"]
    Topdown["topdown (evaluator)"]
    AST["ast (parser + compiler)"]
    Config["config (YAML/JSON loader)"]

    CLI --> Runtime
    Runtime --> Server
    Runtime --> REPL
    Runtime --> Plugins
    Runtime --> Config
    Plugins --> Bundle
    Plugins --> Storage
    Server --> RegoAPI
    Server --> Storage
    REPL --> RegoAPI
    REPL --> Storage
    RegoAPI --> Topdown
    RegoAPI --> AST
    Topdown --> AST
    Topdown --> Storage
    Bundle --> AST
    Bundle --> Storage
```

Sources: [runtime/runtime.go:33-40](), [server/server.go:47-65](), [repl/repl.go:19-26](), [rego/rego.go:5-24](), [topdown/query.go:15-24](), [cmd/run.go:71-188]()

---

## Data Flow: Policy Source to Evaluation Result

The following describes what happens when OPA evaluates a policy against input using the high-level `rego` API.

**Policy Evaluation Data Flow**

```mermaid
sequenceDiagram
    participant Caller as "Caller (CLI/REST/SDK)"
    participant RegoAPI as "rego.Rego"
    participant Parser as "ast.Parser"
    participant Compiler as "ast.Compiler"
    participant Store as "storage.Store"
    participant Topdown as "topdown.Query"
    participant Builtins as "Built-in Functions"

    Caller->>RegoAPI: "New(Query(...), Module(...), Input(...))"
    RegoAPI->>Parser: "ParseModule()"
    Parser-->>RegoAPI: "ast.Module"
    RegoAPI->>Compiler: "Compile(modules)"
    Compiler-->>RegoAPI: "compiled ast.Compiler"
    RegoAPI->>Store: "NewTransaction(Read)"
    RegoAPI->>Topdown: "NewQuery(body).Run()"
    Topdown->>Store: "data lookups"
    Topdown->>Builtins: "built-in calls"
    Topdown-->>RegoAPI: "topdown.QueryResultSet"
    RegoAPI-->>Caller: "rego.ResultSet"
```

Sources: [rego/rego.go:192-200](), [topdown/query.go:21-24](), [server/types/types.go:130-132](), [rego/rego.go:45-68]()

---

## Key Code Entities by Subsystem

### Language Frontend: `ast` package

The `ast` package handles the conversion of Rego source text into a structured format and validates it through a compilation pipeline.

| Type / Function | Purpose |
|---|---|
| `ast.Module` | Represents a parsed Rego file (package, imports, rules). |
| `ast.Compiler` | Manages the compilation of one or more modules into an executable state. |
| `ast.Value` | Interface for Rego values (scalars, objects, arrays, sets). |
| `ast.Ref` | Represents a reference to data or rules (e.g., `data.foo.bar`). |

Sources: [rego/rego.go:12-14](), [server/types/types.go:9-11](), [topdown/query.go:4-6]()

### Evaluation Engine: `topdown` package

The `topdown` package implements the evaluation logic for Rego queries. It traverses the AST and resolves references against the `storage.Store`.

| Type / Function | File | Purpose |
|---|---|---|
| `Query` | [topdown/query.go:15-16]() | The primary interface for performing evaluation. |
| `NewQuery` | [topdown/query.go:21-24]() | Entry point to create a query from an `ast.Body`. |
| `Event` | [server/types/types.go:130-132]() | Represents a step in evaluation used for tracing and explanations. |
| `Builtin` | [topdown/query.go:18-19]() | Definition for a built-in function callable during evaluation. |

Sources: [topdown/query.go:1-25](), [topdown/http.go:11-17](), [topdown/builtins.go:1-10]()

### High-Level API: `rego` package

The `rego` package is the recommended way to integrate OPA as a library. It abstracts the complexities of the compiler and evaluator.

| Type / Function | Purpose |
|---|---|
| `rego.New` | Constructs a new Rego object with options like `rego.Query` or `rego.Store`. |
| `rego.PreparedEvalQuery` | [rego/rego.go:175-177]() | A pre-compiled query that can be executed multiple times with different inputs. |
| `rego.EvalInput` | [rego/rego.go:46-48]() | Option to set the `input` document for evaluation. |
| `rego.EvalMetrics` | [rego/rego.go:56-58]() | Option to capture performance metrics during evaluation. |

Sources: [rego/rego.go:5-197]()

---

### Server and Runtime: `server` and `runtime` packages

**Server and Runtime Relationship**

```mermaid
graph LR
    RunCmd["cmd/run.go\ninitRun()"]
    RuntimeStruct["runtime.Runtime\nNewRuntime()"]
    PluginManager["plugins.Manager"]
    ServerStruct["server.Server\nv1.New()"]
    REPLStruct["repl.REPL\nv1.New()"]
    
    RunCmd -->|"NewRuntime(ctx, params)"| RuntimeStruct
    RuntimeStruct -->|"New()"| ServerStruct
    RuntimeStruct -->|"New()"| REPLStruct
    RuntimeStruct --> PluginManager
```

- `runtime.Runtime`: [runtime/runtime.go:33-34]() Represents a single OPA instance. It manages the lifecycle of the server, REPL, and plugins.
- `server.Server`: [server/server.go:47-48]() Implements the REST API. It supports various `AuthenticationScheme` (Token, TLS) and `AuthorizationScheme` (Basic).
- `repl.REPL`: [repl/repl.go:19-20]() Implements the interactive shell. It is initialized with a `storage.Store`.

Sources: [runtime/runtime.go:1-41](), [server/server.go:11-65](), [repl/repl.go:1-27](), [cmd/run.go:60-188]()

### REST API and Types

The REST API layer uses types defined in `server/types` to model requests and responses.

| Type | Purpose |
|---|---|
| `DataRequestV1` | [server/types/types.go:74-75]() Model for Data API POST requests. |
| `DataResponseV1` | [server/types/types.go:77-78]() Model for Data API responses. |
| `ErrorV1` | [server/types/types.go:26-27]() Standard error response format. |
| `ExplainModeV1` | [server/types/types.go:103-104]() Enum for trace verbosity (Off, Full, Notes, Fails, Debug). |

Sources: [server/types/types.go:1-197]()

---

## Plugin System

OPA's extensibility is handled by the plugin system. Plugins are registered with the `runtime` and managed by a `plugins.Manager`.

| Function | Purpose |
|---|---|
| `runtime.RegisterPlugin` | [runtime/runtime.go:18-20]() Idempotently registers a plugin factory. |
| `plugins.Factory` | Interface for creating plugin instances based on configuration. |

Sources: [runtime/runtime.go:10-20]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/check.go](ast/check.go)
- [ast/compare.go](ast/compare.go)
- [ast/compile.go](ast/compile.go)
- [ast/compile_test.go](ast/compile_test.go)
- [ast/parser.go](ast/parser.go)
- [ast/parser_ext.go](ast/parser_ext.go)
- [ast/parser_test.go](ast/parser_test.go)
- [ast/policy.go](ast/policy.go)
- [ast/policy_test.go](ast/policy_test.go)
- [ast/term.go](ast/term.go)
- [ast/transform.go](ast/transform.go)
- [ast/visit.go](ast/visit.go)
- [bundle/bundle.go](bundle/bundle.go)
- [bundle/bundle_test.go](bundle/bundle_test.go)
- [download/download.go](download/download.go)
- [loader/errors.go](loader/errors.go)
- [loader/loader.go](loader/loader.go)
- [loader/loader_test.go](loader/loader_test.go)
- [plugins/bundle/config.go](plugins/bundle/config.go)
- [plugins/bundle/plugin.go](plugins/bundle/plugin.go)
- [plugins/bundle/status.go](plugins/bundle/status.go)
- [plugins/discovery/discovery.go](plugins/discovery/discovery.go)
- [plugins/logs/plugin.go](plugins/logs/plugin.go)
- [plugins/plugins.go](plugins/plugins.go)
- [plugins/plugins_test.go](plugins/plugins_test.go)
- [plugins/rest/rest.go](plugins/rest/rest.go)
- [plugins/status/metrics.go](plugins/status/metrics.go)
- [plugins/status/plugin.go](plugins/status/plugin.go)
- [rego/rego.go](rego/rego.go)
- [rego/rego_test.go](rego/rego_test.go)
- [topdown/builtins.go](topdown/builtins.go)
- [topdown/cache/cache.go](topdown/cache/cache.go)
- [topdown/copypropagation/copypropagation.go](topdown/copypropagation/copypropagation.go)
- [topdown/http.go](topdown/http.go)
- [topdown/query.go](topdown/query.go)
- [topdown/trace.go](topdown/trace.go)

</details>



This page describes the major subsystems of OPA: the Abstract Syntax Tree (AST) system, compiler, evaluation engine, server, plugin system, and WebAssembly support. Each section identifies key code entities and their interactions.

## System Overview

OPA consists of six major subsystems that process policies from source code to runtime evaluation:

```mermaid
graph TB
    subgraph "Language Processing"
        Parser["ast.Parser<br/>RegoVersion"]
        Compiler["ast.Compiler<br/>CompilerStage"]
        WASMCompiler["internal/compiler/wasm<br/>Planner → IR → WASM"]
    end
    
    subgraph "Evaluation"
        RegoAPI["rego.Rego<br/>PreparedEvalQuery"]
        TopDown["topdown.Query<br/>BuiltinFunc"]
        WASMRuntime["wasm/src/value.c<br/>opa_eval"]
    end
    
    subgraph "Runtime & APIs"
        Runtime["runtime.Runtime<br/>Params"]
        Server["server.Server<br/>AuthenticationScheme"]
        REPL["repl.REPL"]
    end
    
    subgraph "Extensions"
        PluginMgr["plugins.Manager<br/>Factory"]
        Builtins["ast.Builtins<br/>RegisterBuiltin"]
        Storage["storage.Store"]
    end
    
    Parser --> Compiler
    Compiler --> RegoAPI
    Compiler --> WASMCompiler
    RegoAPI --> TopDown
    WASMCompiler --> WASMRuntime
    TopDown --> Builtins
    Runtime --> Server
    Runtime --> REPL
    Runtime --> PluginMgr
    RegoAPI --> Storage
```

**Diagram: OPA Major Subsystems and Code Entities**

Sources: [ast/parser.go:37-45](), [ast/compile.go:15-16](), [rego/rego.go:193-193](), [plugins/plugins.go:19-25]()

## Abstract Syntax Tree (AST)

The AST subsystem converts Rego source code into a structured tree representation. The `ast.Parser` type ([ast/parser.go:37]()) produces `ast.Module` instances containing policy definitions.

### Parser and Module Structure

```mermaid
graph TD
    Parser["ast.Parser<br/>WithRegoVersion()"] --> Module["ast.Module"]
    Parser --> ParserOptions["ParserOptions<br/>RegoVersion"]
    
    Module --> Package["ast.Package<br/>Path: Ref"]
    Module --> Imports["ast.Import[]<br/>Path, Alias"]
    Module --> Rules["ast.Rule[]"]
    Module --> Comments["ast.Comment[]"]
    
    Rules --> Head["ast.Head<br/>Name/Ref, Args, Value, Key"]
    Rules --> Body["ast.Body<br/>[]ast.Expr"]
    
    Body --> Expr["ast.Expr<br/>Terms, With, Index"]
    Expr --> Terms["[]*ast.Term"]
    
    Terms --> Term["ast.Term<br/>Value, Location"]
    Term --> Value["ast.Value<br/>(interface)"]
    
    Value --> Scalar["Null, Boolean<br/>Number, String"]
    Value --> Composite["Array, Object<br/>Set"]
    Value --> Special["Var, Ref, Call<br/>Comprehensions"]
```

**Diagram: AST Type Hierarchy**

Sources: [ast/parser.go:37-45](), [ast/policy.go:118-155](), [ast/term.go:100-307]()

### Key AST Types

| Type | Location | Description |
|------|----------|-------------|
| `ast.Parser` | [ast/parser.go:37]() | Parses Rego text into AST; configurable via `ParserOptions` |
| `ast.Module` | [ast/policy.go:118]() | Top-level container: Package, Imports, Rules, Comments |
| `ast.Rule` | [ast/policy.go:133]() | Policy rule with Head (signature) and Body (conditions) |
| `ast.Term` | [ast/term.go:100]() | Wrapper for `ast.Value` with location metadata |
| `ast.Value` | [ast/term.go:22-30]() | Interface for all value types (scalars, composites, vars) |
| `ast.RegoVersion` | [ast/parser.go:13-30]() | Enum: RegoV0, RegoV0CompatV1, RegoV1 |

The `ast.RegoVersion` type ([ast/parser.go:13-30]()) controls syntax compatibility. `RegoV0` is the default ([ast/parser.go:16]()), while `RegoV1` enforces stricter rules (e.g., `if` and `contains` keywords required).

Sources: [ast/parser.go:13-50](), [ast/policy.go:104-155](), [ast/term.go:14-307]()

## Compiler

The `ast.Compiler` type ([ast/compile.go:16]()) validates and transforms AST modules into an executable form. It orchestrates multiple compilation stages and builds indexes for efficient evaluation.

### Compilation Pipeline

```mermaid
graph LR
    Input["map[string]*ast.Module"] --> NewCompiler["ast.NewCompiler()"]
    NewCompiler --> Compiler["ast.Compiler"]
    
    Compiler --> Compile["Compile(modules)"]
    
    Compile --> Stages["CompilerStage pipeline"]
    Stages --> ResolveRefs["Resolve references"]
    Stages --> InitLocalVars["Initialize local vars"]
    Stages --> RewriteLocalVars["Rewrite local vars"]
    Stages --> CheckSafety["Safety checking"]
    Stages --> RewriteDynamicTerms["Rewrite dynamic terms"]
    Stages --> CheckTypes["Type checking"]
    Stages --> BuildRuleIndices["Build rule indices"]
    Stages --> BuildComprehensionIndices["Build comprehension indices"]
    
    Compile --> Output["Compiled state:<br/>ModuleTreeNode<br/>TreeNode<br/>Graph"]
```

**Diagram: Compiler Execution Flow**

Sources: [ast/compile.go:64-66](), [ast/compile.go:15-20]()

### Compiler Components

| Component | Location | Description |
|-----------|----------|-------------|
| `ast.Compiler` | [ast/compile.go:16]() | Orchestrates compilation; maintains error limit (default: 10) |
| `ast.CompilerStage` | [ast/compile.go:18]() | Interface for pipeline stages (type checking, safety, etc.) |
| `ast.ModuleTreeNode` | [ast/compile.go:84-86]() | Tree indexed by package path |
| `ast.TreeNode` | [ast/compile.go:88-90]() | Tree indexed by rule path; used for rule lookup |
| `ast.Graph` | [ast/compile.go:98-100]() | Dependency graph between rules |
| `ast.QueryCompiler` | [ast/compile.go:55]() | Compiles ad-hoc queries in context of a package |
| `ast.CompilerEvalMode` | [ast/compile.go:21-34]() | EvalModeTopdown (build indices) or EvalModeIR (skip indices) |

### Compilation Features

The compiler enforces **safety**: all variables in rule bodies must be bound to concrete values ([ast/compile.go:72-76]()). It builds **rule indices** ([ast/compile.go:77-82]()) for efficient lookup during evaluation. The `NewCompiler()` function ([ast/compile.go:64-66]()) creates a compiler with `RegoV0` as the default Rego version.

Sources: [ast/compile.go:11-128](), [ast/compile_test.go:12-74]()

## Policy Evaluation

Policy evaluation executes compiled Rego queries against input data and stored documents. The high-level API is `rego.Rego`, which wraps the lower-level `topdown` evaluation engine.

### Evaluation Architecture

```mermaid
graph TD
    subgraph "High-Level API"
        Rego["rego.Rego<br/>New(), PrepareForEval()"]
        PreparedQuery["rego.PreparedEvalQuery<br/>Eval(ctx, options)"]
        ResultSet["rego.ResultSet<br/>Expressions, Bindings"]
    end
    
    subgraph "Evaluation Engine"
        TopDown["topdown.Query<br/>Iter(ctx, iterator)"]
        BuiltinFunc["topdown.BuiltinFunc<br/>RegisterBuiltinFunc()"]
        BuiltinContext["topdown.BuiltinContext<br/>Cache, QueryTracer"]
    end
    
    subgraph "Built-in Registry"
        ASTBuiltins["ast.Builtins<br/>RegisterBuiltin()"]
        BuiltinMap["ast.BuiltinMap"]
    end
    
    Rego --> PreparedQuery
    PreparedQuery --> TopDown
    TopDown --> BuiltinFunc
    BuiltinFunc --> ASTBuiltins
    TopDown --> BuiltinContext
    
    Compiler["ast.Compiler"] --> Rego
    Store["storage.Store"] --> Rego
    Input["Input: map[string]interface{}"] --> PreparedQuery
```

**Diagram: Evaluation Components**

Sources: [topdown/builtins.go:11-53](), [ast/builtins.go:11-635](), [rego/rego.go:175-197]()

### Evaluation API Types

| Type | Location | Description |
|------|----------|-------------|
| `rego.Rego` | [rego/rego.go:193]() | High-level evaluation API; constructed via `New()` |
| `rego.PreparedEvalQuery` | [rego/rego.go:177]() | Pre-processed query; call `Eval()` with input |
| `rego.Function` | [rego/rego.go:196]() | Represents a built-in function callable in Rego |
| `topdown.BuiltinFunc` | [topdown/builtins.go:29-34]() | Interface for implementing built-in functions |
| `topdown.BuiltinContext` | [topdown/builtins.go:25-27]() | Context passed to built-ins (cache, tracer, etc.) |

### Built-in Function System

OPA includes 400+ built-in functions registered via `ast.RegisterBuiltin()` ([ast/builtins.go:16-18]()). The registry `ast.Builtins` ([ast/builtins.go:13]()) and `ast.BuiltinMap` ([ast/builtins.go:27]()) map function names to declarations.

Implementations are registered with `topdown.RegisterBuiltinFunc()` ([topdown/builtins.go:37-39]()). Each built-in receives a `topdown.BuiltinContext` and invokes an iterator for each result.

Sources: [ast/builtins.go:11-635](), [topdown/builtins.go:6-53]()

## Plugin System

The plugin system extends OPA with custom functionality. Plugins are managed by a `plugins.Manager` ([plugins/plugins.go:19]()) which handles the lifecycle and configuration of all active plugins.

### Plugin Architecture

```mermaid
graph TB
    Manager["plugins.Manager<br/>New(), Start(), Stop()"]
    Factory["plugins.Factory<br/>Validate(), New()"]
    Plugin["plugins.Plugin<br/>Start(), Stop()<br/>Reconfigure()"]
    
    Manager --> Factory
    Factory --> Plugin
    
    subgraph "Built-in Plugins"
        BundlePlugin["plugins/bundle.Plugin"]
        StatusPlugin["plugins/status.Plugin"]
        LogsPlugin["plugins/logs.Plugin"]
        DiscoveryPlugin["plugins/discovery.Discovery"]
    end
    
    Plugin --> BundlePlugin
    Plugin --> StatusPlugin
    Plugin --> LogsPlugin
    Plugin --> DiscoveryPlugin
```

**Diagram: Plugin System Structure**

Sources: [plugins/plugins.go:19-25](), [plugins/logs/plugin.go:39-41](), [plugins/bundle/plugin.go:21-23]()

### Plugin Components

| Component | Location | Description |
|-----------|----------|-------------|
| `plugins.Manager` | [plugins/plugins.go:19]() | Orchestrates plugin lifecycle and service registration |
| `plugins.Plugin` | [plugins/plugins.go:25]() | Interface for plugins: `Start()`, `Stop()`, `Reconfigure()` |
| `logs.Plugin` | [plugins/logs/plugin.go:39]() | Implements decision log buffering and uploading |
| `logs.EventV1` | [plugins/logs/plugin.go:20]() | Represents a single decision log event |
| `bundle.Plugin` | [plugins/bundle/plugin.go:21]() | Manages policy/data bundle downloading and activation |

The `plugins.Manager` maintains a set of `services` ([plugins/plugins.go:19]()) used by plugins to communicate with external control planes.

Sources: [plugins/plugins.go:6-25](), [plugins/logs/plugin.go:6-65](), [plugins/bundle/plugin.go:6-33]()

## Bundle Management

Bundles are the primary mechanism for distributing policies and data to OPA. The `bundle` package defines the structure and loading logic for these artifacts.

### Bundle Structure and Loading

| Type | Location | Description |
|------|----------|-------------|
| `bundle.Bundle` | [bundle/bundle.go:25]() | Represents a collection of policies, data, and metadata |
| `bundle.Manifest` | [bundle/bundle.go:22]() | Metadata about the bundle (roots, wasm modules, etc.) |
| `loader.Result` | [loader/loader.go:18]() | Output of the loader: bundles, modules, and raw data |
| `download.Downloader` | [download/download.go:16]() | Handles HTTP polling and downloading of bundles |

Bundles are typically loaded using the `loader` package, which can process directories or tarballs ([loader/loader.go:11-18]()). The `download` package provides a `Downloader` ([download/download.go:16]()) that periodically polls remote services for updates.

Sources: [bundle/bundle.go:6-30](), [loader/loader.go:6-20](), [download/download.go:6-25]()

## WebAssembly Support

OPA can compile policies to WebAssembly (WASM) for portable, sandboxed execution. The compilation path is: Rego → AST → Compiler → Planner → IR → WASM.

### WASM Components

| Component | Location | Description |
|-----------|----------|-------------|
| `planner.Planner` | [internal/planner/planner.go:32]() | Converts compiled AST to IR (intermediate representation) |
| `planner.QuerySet` | [internal/planner/planner.go:21]() | Input: queries + rewritten vars |
| `wasm.Compiler` | [internal/compiler/wasm/wasm.go:6]() | Backend that generates WASM bytecode from IR |

The `planner` ([internal/planner/planner.go:32]()) is responsible for transforming the high-level Rego logic into a set of procedural instructions suitable for WASM generation.

Sources: [internal/planner/planner.go:6-132](), [internal/compiler/wasm/wasm.go:6-25]()

## Summary

OPA's architecture is a modular pipeline:
1.  **AST/Parser**: Converts source to objects.
2.  **Compiler**: Validates and indexes policies.
3.  **Topdown/Rego**: Executes queries against data.
4.  **Plugins**: Handle external concerns like logging and bundle updates.
5.  **Bundles/Loader**: Manage the artifact lifecycle.

---

# Page: Version History and Release Management

# Version History and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [ast/builtins.go](ast/builtins.go)
- [ast/capabilities.go](ast/capabilities.go)
- [build/changelog.py](build/changelog.py)
- [build/check-working-copy.sh](build/check-working-copy.sh)
- [build/commit-wasm-bins.sh](build/commit-wasm-bins.sh)
- [build/gen-dev-patch.sh](build/gen-dev-patch.sh)
- [build/gen-release-patch.sh](build/gen-release-patch.sh)
- [build/get-build-version.sh](build/get-build-version.sh)
- [build/release-patcher-Dockerfile](build/release-patcher-Dockerfile)
- [build/update-version.sh](build/update-version.sh)
- [builtin_metadata.json](builtin_metadata.json)
- [capabilities.json](capabilities.json)
- [capabilities/v0.23.1.json](capabilities/v0.23.1.json)
- [capabilities/v0.23.2.json](capabilities/v0.23.2.json)
- [capabilities/v0.36.0.json](capabilities/v0.36.0.json)
- [capabilities/v0.44.0.json](capabilities/v0.44.0.json)
- [capabilities/v0.66.0.json](capabilities/v0.66.0.json)
- [capabilities/v0.68.0.json](capabilities/v0.68.0.json)
- [capabilities/v0.69.0.json](capabilities/v0.69.0.json)
- [capabilities/v0.70.0.json](capabilities/v0.70.0.json)
- [capabilities/v1.11.0.json](capabilities/v1.11.0.json)
- [capabilities/v1.12.0.json](capabilities/v1.12.0.json)
- [capabilities/v1.13.0.json](capabilities/v1.13.0.json)
- [capabilities/v1.14.0.json](capabilities/v1.14.0.json)
- [capabilities/v1.15.0.json](capabilities/v1.15.0.json)
- [capabilities/v1.7.0.json](capabilities/v1.7.0.json)
- [capabilities/v1.9.0.json](capabilities/v1.9.0.json)
- [cmd/capabilities_test.go](cmd/capabilities_test.go)
- [docs/devel/RELEASE.md](docs/devel/RELEASE.md)
- [internal/cmd/genbuiltinmetadata/main.go](internal/cmd/genbuiltinmetadata/main.go)
- [internal/cmd/genopacapabilities/main.go](internal/cmd/genopacapabilities/main.go)
- [internal/cmd/genversionindex/main.go](internal/cmd/genversionindex/main.go)
- [internal/semver/semver.go](internal/semver/semver.go)
- [internal/semver/semver_test.go](internal/semver/semver_test.go)
- [v1/ast/capabilities.go](v1/ast/capabilities.go)
- [v1/ast/version_index.json](v1/ast/version_index.json)
- [v1/topdown/semver.go](v1/topdown/semver.go)
- [v1/version/version.go](v1/version/version.go)
- [version/version.go](version/version.go)

</details>



This page describes how OPA versions are defined in code, how the `CHANGELOG.md` is structured and generated, how the capabilities versioning system tracks built-in function availability per release, and how releases are staged and published. For the detailed step-by-step process performed by maintainers, see page [11.5](). For the capabilities system as it relates to policy compilation, see [2.7]().

---

## Version Tracking in Code

The canonical version string lives in `v1/version/version.go`. The top-level shim at `version/version.go` re-exports all symbols from that package.

| Symbol | Type | Description |
|---|---|---|
| `Version` | `string` | Semantic version, e.g. `"1.16.0-dev"` [v1/version/version.go:13-13]() |
| `GoVersion` | `string` | Go toolchain version used at build time [v1/version/version.go:16-16]() |
| `Platform` | `string` | `GOOS/GOARCH` at build time [v1/version/version.go:19-19]() |
| `Vcs` | `string` | VCS commit hash (injected at build) [v1/version/version.go:24-24]() |
| `Timestamp` | `string` | Build timestamp [v1/version/version.go:25-25]() |
| `Hostname` | `string` | Build host (injected via `-ldflags`) [v1/version/version.go:26-26]() |

The `Makefile` reads the version at build time using a shell script:

[Makefile:5-5]()
```makefile
VERSION := $(shell ./build/get-build-version.sh)
```

`Hostname` is injected via linker flags defined in the `Makefile`:

[Makefile:73-74]()
```makefile
LDFLAGS := "$(VERSION_CHECK_SERVICE_FLAG) \
	-X github.com/open-policy-agent/opa/version.Hostname=$(BUILD_HOSTNAME)"
```

Version strings are updated by `build/update-version.sh`, which uses `perl` to replace the `Version` assignment in-place within `v1/version/version.go`.

**Diagram: Version string flow from source to binary**

```mermaid
flowchart LR
  A["v1/version/version.go\n(var Version = ...)"] -->|"read by"| B["build/get-build-version.sh"]
  B -->|"sets Makefile VERSION"| C["Makefile"]
  C -->|"-ldflags -X version.Hostname"| D["compiled OPA binary"]
  E["build/update-version.sh"] -->|"perl in-place edit"| A
```

Sources: [version/version.go:12-27](), [v1/version/version.go:13-27](), [Makefile:5,73-74](), [build/update-version.sh:1-10]()

---

## Versioning Scheme

OPA follows [Semantic Versioning](http://semver.org/). Two version tracks are maintained simultaneously:

| Track | Format | Example | Purpose |
|---|---|---|---|
| Stable | `vX.Y.Z` | `v1.15.0` | Production use [docs/devel/RELEASE.md:25-25]() |
| Release Candidate | `vX.Y.Z-rc.A` | `v1.15.0-rc.0` | Pre-release testing [docs/devel/RELEASE.md:24-24]() |
| Dev (in-flight) | `X.Y.Z-dev` | `1.16.0-dev` | Between releases on `main` [v1/version/version.go:13-13]() |
| Edge | `edge` | — | Continuous build from `main` |

A new version of OPA is scheduled to release on the last Friday of every month [docs/devel/RELEASE.md:27-27](). At the beginning of that week, a release candidate branch (e.g., `release-1.15-rc.0`) is created from `main` [docs/devel/RELEASE.md:28-29]().

Sources: [CHANGELOG.md:4-4](), [docs/devel/RELEASE.md:22-35](), [v1/version/version.go:13-13]()

---

## CHANGELOG Structure and Generation

`CHANGELOG.md` at the repository root is the authoritative change log. It adheres to a fixed structure with categorized sections:

```markdown
# Change Log
## Unreleased
## 1.15.0
### Logger Plugin Support (#8434)
### Runtime, SDK, Tooling
### Compiler, Topdown and Rego
### Docs, Website, Ecosystem
### Miscellaneous
```

The `## Unreleased` section acts as a staging area between releases [CHANGELOG.md:6-6]().

### Automated Entry Generation

`build/changelog.py` generates changelog text from git commit history. It:
1. Calls `git log` between a from-tag and `HEAD` to collect commit IDs [build/changelog.py:20-24]().
2. For each commit, fetches GitHub metadata via the GitHub API [build/changelog.py:33-47]().
3. Detects `Fixes: #NNN` in commit messages to cross-reference issues [build/changelog.py:99-103]().
4. Groups output into `### Fixes` and `### Miscellaneous` sections [build/changelog.py:158-170]().

`build/gen-release-patch.sh` orchestrates the full release preparation:

[build/gen-release-patch.sh:85-91]()
```bash
main() {
    update_version
    update_changelog
    update_capabilities
    update_metadata
    git --no-pager diff --no-color
}
```

| Function | Action |
|---|---|
| `update_version` | Calls `build/update-version.sh` [build/gen-release-patch.sh:45-47]() |
| `update_changelog` | Splices generated changelog into `CHANGELOG.md` [build/gen-release-patch.sh:49-71]() |
| `update_capabilities` | Copies `capabilities.json` to `capabilities/vX.Y.Z.json` [build/gen-release-patch.sh:73-78]() |
| `update_metadata` | Runs `make generate` to update `builtin_metadata.json` [build/gen-release-patch.sh:80-83]() |

**Diagram: Release patch generation pipeline**

```mermaid
flowchart TD
  A["make release-patch VERSION=X.Y.Z"] --> B["build/gen-release-patch.sh"]
  B --> C["build/update-version.sh\n(edits v1/version/version.go)"]
  B --> D["build/changelog.py\n(git log + GitHub API)"]
  D --> E["CHANGELOG.md\n(## X.Y.Z section added)"]
  B --> F["capabilities.json\n→ capabilities/vX.Y.Z.json"]
  B --> G["make generate\n→ builtin_metadata.json"]
```

Sources: [CHANGELOG.md:1-21](), [build/changelog.py:1-174](), [build/gen-release-patch.sh:1-93](), [docs/devel/RELEASE.md:63-68]()

---

## Capabilities Versioning System

Every OPA release has a corresponding JSON snapshot of its supported features and built-ins stored in `capabilities/vX.Y.Z.json`. These are used to ensure policy compatibility across different OPA versions.

### File Format

Each capabilities file contains a `"builtins"` array. Each element declares a function name and its type signature. Example excerpt from `capabilities.json`:

[capabilities.json:2-16]()
```json
{
  "builtins": [
    {
      "name": "abs",
      "decl": {
        "args": [{ "type": "number" }],
        "result": { "type": "number" },
        "type": "function"
      }
    }
  ]
}
```

The root-level `capabilities.json` contains the capabilities for the current development version.

### builtin_metadata.json

`builtin_metadata.json` is a derived artifact generated by `internal/cmd/genbuiltinmetadata/main.go`. It aggregates per-builtin availability data across all versioned capabilities files.

For each built-in function, it records:
- `introduced`: The first version where the builtin appeared [internal/cmd/genbuiltinmetadata/main.go:62-62]().
- `available`: A list of all versions where it is supported [internal/cmd/genbuiltinmetadata/main.go:63-63]().
- `wasm`: Boolean indicating if it is enabled for WASM [internal/cmd/genbuiltinmetadata/main.go:64-64]().

### Generation Process

`internal/cmd/genbuiltinmetadata/main.go` uses the `ast` package to load and sort all versioned capabilities:

[internal/cmd/genbuiltinmetadata/main.go:134-151]()
```go
func sortedCaps() []versionedCaps {
	vers, err := ast.LoadCapabilitiesVersions()
    // ...
	for i, v := range vers {
		caps, err := ast.LoadCapabilitiesVersion(v)
		sorted[i] = versionedCaps{version: v, caps: caps}
	}
	return sorted
}
```

**Diagram: Capabilities version index build**

```mermaid
flowchart LR
  A["capabilities/vX.Y.Z.json\n(one per release)"] --> B["ast.LoadCapabilitiesVersions()"]
  B --> C["ast.LoadCapabilitiesVersion(v)"]
  D["ast.CapabilitiesForThisVersion()"] -->|"+ edge entry"| E["internal/cmd/genbuiltinmetadata"]
  C --> E
  E --> F["builtin_metadata.json\n(introduced / available arrays)"]
```

Sources: [capabilities.json:1-300](), [builtin_metadata.json:1-251](), [internal/cmd/genbuiltinmetadata/main.go:18-100](), [ast/capabilities.go:36-58]()

---

## Release Artifacts

The `Makefile` defines the targets for building release artifacts.

| Artifact Type | Makefile Target | Output Location |
|---|---|---|
| OPA Binary | `go-build` | `opa_$(GOOS)_$(GOARCH)` [Makefile:128-130]() |
| WASM Library | `wasm-lib-build` | `internal/compiler/wasm/opa/opa.wasm` [Makefile:219-227]() |
| Docker Image | `image` | `openpolicyagent/opa` [Makefile:105-109]() |
| Debian Package | `deb` | via `build/gen-deb.sh` [Makefile:206-208]() |

Release binaries are built with specific linker flags to include version metadata:
[Makefile:73-74]()
```makefile
LDFLAGS := "$(VERSION_CHECK_SERVICE_FLAG) \
	-X github.com/open-policy-agent/opa/version.Hostname=$(BUILD_HOSTNAME)"
```

Sources: [Makefile:55, 105-109, 128-130, 219-227](), [version/version.go:23-27]()

---

## Release Process Flow

**Diagram: Standard release workflow (git + Makefile)**

```mermaid
sequenceDiagram
    participant M as "Maintainer"
    participant GH as "GitHub / Actions"
    participant R as "gen-release-patch.sh"
    participant S as "Docker Hub / S3"

    M->>R: "make release-patch VERSION=X.Y.Z"
    R->>R: "update-version.sh (v1/version/version.go)"
    R->>R: "changelog.py (git log + GitHub API)"
    R->>R: "cp capabilities.json → capabilities/vX.Y.Z.json"
    R->>R: "make generate (builtin_metadata.json)"
    M->>GH: "Open PR with release patch"
    GH->>GH: "CI passes (all tests)"
    M->>GH: "Merge PR"
    M->>GH: "git tag vX.Y.Z && git push upstream vX.Y.Z"
    GH->>GH: "GitHub Actions release workflow"
    GH->>S: "Push Docker image & Binaries"
    M->>M: "make dev-patch VERSION=X.Y.Z+1 (next cycle)"
```

### Bugfix Release Process
If a critical bug is found, a bugfix release is created from a release branch:
1. Create branch `release-0.14` from tag `v0.14.0` [docs/devel/RELEASE.md:176-177]().
2. Cherry-pick required commits using `git cherry-pick -x` [docs/devel/RELEASE.md:191-191]().
3. Update `VERSION` in `Makefile` and `CHANGELOG.md` using the standard `make release-patch` workflow [docs/devel/RELEASE.md:196-199]().

Sources: [docs/devel/RELEASE.md:1-137, 162-232](), [Makefile:84-100](), [build/gen-release-patch.sh:85-91]()

---

# Page: Dependencies and Module Structure

# Dependencies and Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/policy-reference/builtins/time.mdx](docs/docs/policy-reference/builtins/time.mdx)
- [e2e/go.mod](e2e/go.mod)
- [e2e/go.sum](e2e/go.sum)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [main.go](main.go)
- [v1/test/cases/internal/fmtcases/main.go](v1/test/cases/internal/fmtcases/main.go)
- [v1/test/cases/testdata/v0/time/test-time-0950.yaml](v1/test/cases/testdata/v0/time/test-time-0950.yaml)
- [v1/topdown/durationparser/duration.peg](v1/topdown/durationparser/duration.peg)
- [v1/topdown/durationparser/duration_parser.go](v1/topdown/durationparser/duration_parser.go)
- [v1/topdown/durationparser/types.go](v1/topdown/durationparser/types.go)
- [v1/topdown/time.go](v1/topdown/time.go)
- [v1/topdown/time_test.go](v1/topdown/time_test.go)

</details>



This page documents the Go module layout for OPA, the relationship between the main module and the end-to-end test module, how internal packages are organized under the `v1/` path prefix, and what each major external dependency provides.

---

## Module Layout

OPA uses two distinct Go modules. Both reside within the same repository checkout but are versioned and depended upon independently.

| Module Path | File | Purpose |
|---|---|---|
| `github.com/open-policy-agent/opa` | [go.mod:1-137]() | Main module. Contains all core OPA packages, the CLI binary, and the server. |
| `github.com/open-policy-agent/opa/e2e` | [e2e/go.mod:1-145]() | End-to-end test module. Tests OPA against real databases and containers. |

Both modules declare `go 1.25.0` or higher as their minimum toolchain version.

**Module relationship diagram:**

```mermaid
graph TD
  e2e["github.com/open-policy-agent/opa/e2e\n(e2e/go.mod)"]
  main["github.com/open-policy-agent/opa\n(go.mod)"]
  e2e -->|"replace github.com/open-policy-agent/opa => ../"|main
  e2e -->|"direct dep: github.com/open-policy-agent/opa v1.8.0"|main
```

The `replace` directive in [e2e/go.mod:6]() ensures that when tests run locally, the `e2e` module always imports the local version of OPA from the same repository checkout rather than fetching from a module proxy.

Sources: [go.mod:1-5](), [e2e/go.mod:1-17]()

---

## Internal Package Path Convention

OPA uses a `v1/` subdirectory as the home for core implementation packages. Top-level packages often act as shims or entry points that delegate to the `v1/` implementations. Internal utilities and test case formatters import directly from these `v1/` paths.

**Code Entity Space Mapping:**

```mermaid
graph LR
  subgraph "Entry Points"
    Main["main.go"]
    FmtCases["v1/test/cases/internal/fmtcases/main.go"]
  end

  subgraph "Implementation (v1/)"
    V1_AST["v1/ast"]
    V1_Format["v1/format"]
    V1_Topdown["v1/topdown"]
    V1_Duration["v1/topdown/durationparser"]
  end

  Main -->|"calls"| CMD["github.com/open-policy-agent/opa/cmd"]
  FmtCases -->|"imports"| V1_AST
  FmtCases -->|"imports"| V1_Format
  V1_Topdown -->|"imports"| V1_Duration
```

For example, the time-related built-ins in [v1/topdown/time.go:19-22]() import both the core AST package and specialized internal parsers like `durationparser`.

Sources: [main.go:11-12](), [v1/test/cases/internal/fmtcases/main.go:14-17](), [v1/topdown/time.go:19-22]()

---

## Key External Dependencies

The following tables cover direct dependencies declared in [go.mod:5-63](), grouped by subsystem.

### CLI and Configuration

| Dependency | Version | Used For |
|---|---|---|
| `github.com/spf13/cobra` | v1.10.2 | CLI command framework [go.mod:31]() |
| `github.com/spf13/pflag` | v1.0.10 | POSIX-compliant flags for Cobra [go.mod:32]() |
| `github.com/spf13/viper` | v1.21.0 | Configuration management [go.mod:33]() |
| `github.com/peterh/liner` | v1.2.2 | REPL line editing [go.mod:25]() |
| `github.com/olekukonko/tablewriter` | v1.1.0 | ASCII table generation for CLI output [go.mod:22]() |

### Policy Evaluation and AST

| Dependency | Version | Used For |
|---|---|---|
| `github.com/gobwas/glob` | v0.2.3 | Glob pattern matching [go.mod:16]() |
| `github.com/yashtewari/glob-intersection` | v0.2.0 | Checking intersection of glob patterns [go.mod:37]() |
| `github.com/cespare/xxhash/v2` | v2.3.0 | Fast non-cryptographic hashing [go.mod:8]() |
| `github.com/tchap/go-patricia/v2` | v2.3.3 | Patricia trie for routing [go.mod:34]() |
| `github.com/hashicorp/golang-lru/v2` | v2.0.7 | Fixed-size LRU caches [go.mod:19]() |
| `github.com/vektah/gqlparser/v2` | v2.5.32 | GraphQL parsing for built-ins [go.mod:35]() |
| `github.com/huandu/go-sqlbuilder` | v1.40.0 | SQL query construction [go.mod:20]() |

### Cryptography and Tokens

| Dependency | Version | Used For |
|---|---|---|
| `github.com/lestrrat-go/jwx/v3` | v3.0.13 | JWT and JWK handling [go.mod:21]() |

### Bundle and OCI Registry

| Dependency | Version | Used For |
|---|---|---|
| `github.com/containerd/containerd/v2` | v2.2.2 | OCI content management [go.mod:9]() |
| `oras.land/oras-go/v2` | v2.6.0 | OCI Registry client [go.mod:61]() |
| `github.com/fsnotify/fsnotify` | v1.9.0 | File system watching [go.mod:14]() |

### Observability and Metrics

| Dependency | Version | Used For |
|---|---|---|
| `github.com/prometheus/client_golang` | v1.23.2 | Prometheus metrics exposition [go.mod:26]() |
| `go.opentelemetry.io/otel` | v1.43.0 | OpenTelemetry instrumentation [go.mod:40]() |
| `github.com/rcrowley/go-metrics` | v0.0.0 | Application-level metrics [go.mod:28]() |

### WebAssembly

| Dependency | Version | Used For |
|---|---|---|
| `github.com/bytecodealliance/wasmtime-go/v43` | v43.0.2 | Wasmtime runtime for Rego-to-WASM [go.mod:7]() |

Sources: [go.mod:5-63]()

---

## E2E Module Additional Dependencies

The `e2e` module includes specialized dependencies for testing against external systems and databases.

| Dependency | Used For |
|---|---|
| `github.com/testcontainers/testcontainers-go` | Orchestrating Docker containers for integration tests [e2e/go.mod:15]() |
| `github.com/go-sql-driver/mysql` | MySQL database driver [e2e/go.mod:10]() |
| `github.com/lib/pq` | PostgreSQL database driver [e2e/go.mod:12]() |
| `github.com/microsoft/go-mssqldb` | Microsoft SQL Server driver [e2e/go.mod:13]() |
| `modernc.org/sqlite` | CGO-free SQLite implementation [e2e/go.mod:16]() |

Sources: [e2e/go.mod:8-17]()

---

## Specialized Parsers: Duration Parsing

OPA implements an extended duration parser to support units not found in standard Go (like days, weeks, years). This is implemented using `pigeon` to generate a parser from a PEG grammar.

**Data Flow: Duration Parsing**

```mermaid
graph LR
  Input["String (e.g. '1d2h')"]
  Pigeon["durationparser.Parse()"]
  Result["durationparser.Result"]
  Rewrite["rewriteDuration()"]
  GoTime["time.ParseDuration()"]
  Final["int64 (nanoseconds)"]

  Input --> Pigeon
  Pigeon --> Result
  Result --> Rewrite
  Rewrite -->|"rewritten to '24h2h'"| GoTime
  GoTime --> Final
```

The parser is generated from `v1/topdown/durationparser/duration.peg` [main.go:32](). The implementation in `v1/topdown/time.go` uses `rewriteSegment` to convert extended units like `d` (24 hours) into standard Go duration strings [v1/topdown/time.go:97-109]().

Sources: [v1/topdown/time.go:42-76](), [v1/topdown/time.go:97-109](), [v1/topdown/durationparser/types.go:4-13](), [main.go:32]()

---

# Page: Core Language System

# Core Language System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/check.go](ast/check.go)
- [ast/compare.go](ast/compare.go)
- [ast/compile.go](ast/compile.go)
- [ast/compile_test.go](ast/compile_test.go)
- [ast/parser.go](ast/parser.go)
- [ast/parser_ext.go](ast/parser_ext.go)
- [ast/parser_test.go](ast/parser_test.go)
- [ast/policy.go](ast/policy.go)
- [ast/policy_test.go](ast/policy_test.go)
- [ast/term.go](ast/term.go)
- [ast/transform.go](ast/transform.go)
- [ast/visit.go](ast/visit.go)
- [v1/ast/annotations.go](v1/ast/annotations.go)
- [v1/ast/capabilities_test.go](v1/ast/capabilities_test.go)
- [v1/ast/compile.go](v1/ast/compile.go)
- [v1/ast/compile_stage_test.go](v1/ast/compile_stage_test.go)
- [v1/ast/compile_test.go](v1/ast/compile_test.go)
- [v1/ast/conflicts.go](v1/ast/conflicts.go)
- [v1/ast/parser.go](v1/ast/parser.go)
- [v1/ast/parser_bench_test.go](v1/ast/parser_bench_test.go)
- [v1/ast/parser_test.go](v1/ast/parser_test.go)
- [v1/ast/policy.go](v1/ast/policy.go)
- [v1/ast/policy_bench_test.go](v1/ast/policy_bench_test.go)
- [v1/ast/schema_test.go](v1/ast/schema_test.go)
- [v1/ast/slices.go](v1/ast/slices.go)
- [v1/ast/unify.go](v1/ast/unify.go)
- [v1/ast/varset.go](v1/ast/varset.go)
- [v1/ast/visit.go](v1/ast/visit.go)

</details>



This document provides an overview of OPA's Rego language implementation stack: the AST data model, parser, compiler, code formatter, built-in function registry, and capabilities framework. All of these components live primarily in the `ast/`, `v1/ast/`, and `v1/format/` packages.

For how compiled policies are *evaluated* at runtime, see [Policy Evaluation](#3). For the CLI commands that invoke these components (`opa fmt`, `opa check`, `opa build`), see [Command Line Interface](#5).

---

## Package Organization

The codebase maintains two parallel copies of the core language packages:

| Package | Root Path | Default `RegoVersion` | Role |
|---|---|---|---|
| `ast` | `ast/` | `RegoV0` | Compatibility shim — re-exports `v1/ast` types with v0 defaults |
| `v1/ast` | `v1/ast/` | `RegoV1` | Canonical implementation of all AST types and logic |
| `v1/format` | `v1/format/` | N/A | Rego source code formatter |

Files in `ast/` (e.g., `ast/parser.go`, `ast/compile.go`, `ast/term.go`) declare their types entirely as aliases pointing into `v1/ast`. The only substantive difference is that the outer package overrides `DefaultRegoVersion` to `RegoV0` for backward compatibility.

**Diagram: Shim Package Forwarding**

```mermaid
graph LR
    subgraph "ast/ (compat shim)"
        AP["ast/parser.go\nDefaultRegoVersion=RegoV0"]
        AC["ast/compile.go"]
        AT["ast/term.go"]
        APo["ast/policy.go"]
        AV["ast/visit.go"]
    end
    subgraph "v1/ast/ (implementation)"
        VP["v1/ast/parser.go\nDefaultRegoVersion=RegoV1"]
        VC["v1/ast/compile.go"]
        VT["v1/ast/term.go"]
        VPo["v1/ast/policy.go"]
        VV["v1/ast/visit.go"]
    end
    AP -->|"type Parser = v1.Parser"| VP
    AC -->|"type Compiler = v1.Compiler"| VC
    AT -->|"type Term = v1.Term"| VT
    APo -->|"type Module = v1.Module"| VPo
    AV -->|"type GenericVisitor = v1.GenericVisitor"| VV
```

Sources: [ast/parser.go:37-45](), [ast/compile.go:15-66](), [ast/term.go:22-105](), [ast/policy.go:104-155](), [ast/visit.go:9-127]()

---

## Rego Version Model

The `RegoVersion` type (defined in `v1/ast/parser.go`) controls which syntax features are recognized by the parser and which checks are enforced by the compiler.

| Constant | Integer | Description |
|---|---|---|
| `RegoUndefined` | 0 | Sentinel — fall back to the package's `DefaultRegoVersion` |
| `RegoV0` | 1 | Original Rego syntax. `if`/`contains` optional; fewer strict checks |
| `RegoV0CompatV1` | 2 | Module must comply with both v0 and v1 syntax; requires `import rego.v1` or `import future.keywords` |
| `RegoV1` | 3 | OPA 1.0 syntax. `if`/`contains` required; future keywords built-in |

The outer `ast` package sets `DefaultRegoVersion = RegoV0` [ast/parser.go:16]() while `v1/ast` sets `DefaultRegoVersion = RegoV1` [v1/ast/parser.go:45]().

`NewParser()` in the outer package explicitly applies the v0 default [ast/parser.go:43-45]():

```go
func NewParser() *Parser {
	return v1.NewParser().WithRegoVersion(DefaultRegoVersion)
}
```

Similarly, `NewCompiler()` in the outer package calls `WithDefaultRegoVersion(DefaultRegoVersion)` [ast/compile.go:63-66]().

Sources: [ast/parser.go:13-45](), [v1/ast/parser.go:42-59](), [ast/compile.go:63-66](), [ast/compile_test.go:12-74]()

---

## Subsystem Overview and Data Flow

**Diagram: Source to Compiled Module Pipeline**

```mermaid
flowchart TD
    src["Source Text (.rego file)"]
    parser["Parser\nv1/ast/parser.go\nNewParser().Parse()"]
    module["Module AST\nv1/ast/policy.go\nModule struct"]
    compiler["Compiler\nv1/ast/compile.go\nNewCompiler().Compile()"]
    compiled["Compiled Module\n(rule index, module tree, dep graph)"]
    formatter["Formatter\nv1/format/format.go\nSourceWithOpts() / AstWithOpts()"]
    formatted["Formatted Source Bytes"]

    src --> parser
    parser --> module
    module --> compiler
    compiler --> compiled
    module --> formatter
    formatter --> formatted
```

Sources: [v1/ast/parser.go:143-208](), [ast/compile.go:63-96](), [ast/parser_ext.go:189-198]()

---

## AST Data Model

The fundamental building block is the `Term` struct, which pairs a `Value` with an optional source `Location`. The `Value` interface is implemented by every Rego value type.

**Diagram: AST Value Type Hierarchy**

```mermaid
classDiagram
    class Term {
        +Value Value
        +Location *Location
    }
    class Value {
        <<interface>>
    }
    class Null
    class Boolean
    class Number
    class String
    class Var
    class Ref
    class Array
    class Set
    class Object
    class ArrayComprehension
    class ObjectComprehension
    class SetComprehension
    class Call

    Term --> Value
    Value <|-- Null
    Value <|-- Boolean
    Value <|-- Number
    Value <|-- String
    Value <|-- Var
    Value <|-- Ref
    Value <|-- Array
    Value <|-- Set
    Value <|-- Object
    Value <|-- ArrayComprehension
    Value <|-- ObjectComprehension
    Value <|-- SetComprehension
    Value <|-- Call
```

Sources: [ast/term.go:15-30](), [ast/term.go:99-105](), [v1/ast/parser.go:65-74]()

### Module and Rule Structure

A `Module` is the top-level AST node produced by parsing a `.rego` file. It contains a `Package`, optional `Import` declarations, and a list of `Rule` nodes.

**Diagram: Module AST Structure**

```mermaid
classDiagram
    class Module {
        +Package *Package
        +Imports []*Import
        +Rules []*Rule
        +Comments []*Comment
    }
    class Package {
        +Path Ref
    }
    class Import {
        +Path *Term
        +Alias Var
    }
    class Rule {
        +Head *Head
        +Body Body
        +Else *Rule
    }
    class Head {
        +Name Var
        +Args Args
        +Key *Term
        +Value *Term
    }
    class Body
    class Expr {
        +Terms any
        +Negated bool
        +Index int
    }

    Module --> Package
    Module --> "*" Import
    Module --> "*" Rule
    Rule --> Head
    Rule --> Body
    Rule --> "0..1" Rule : Else
    Body --> "*" Expr
```

Sources: [ast/policy.go:104-155](), [v1/ast/compile.go:36-163]()

### Document Root Variables

The policy language treats everything as a document. The root documents are global `*Term` variables:

| Variable | Value | Usage |
|---|---|---|
| `DefaultRootDocument` | `data` | Root of the storage layer |
| `InputRootDocument` | `input` | Root of query input |
| `SchemaRootDocument` | `schema` | Root for external schemas |
| `FutureRootDocument` | `future` | Gateway for `import future.keywords` |
| `RegoRootDocument` | `rego` | Gateway for `import rego.v1` |

Sources: [ast/policy.go:12-35](), [ast/policy.go:44-59]()

### Visitor Patterns

The `ast/visit.go` package provides several traversal utilities:

| Function / Type | Purpose |
|---|---|
| `GenericVisitor` | Walk any AST node with a closure; return `true` to stop descent |
| `NewGenericVisitor(f)` | Constructor for `GenericVisitor` |
| `WalkVars(x, f)` | Visit every `Var` under `x` |
| `WalkRefs(x, f)` | Visit every `Ref` under `x` |
| `WalkTerms(x, f)` | Visit every `*Term` under `x` |
| `WalkExprs(x, f)` | Visit every `*Expr` under `x` |
| `WalkRules(x, f)` | Visit every `*Rule` under `x` |
| `WalkBodies(x, f)` | Visit every `Body` under `x` |

Sources: [ast/visit.go:27-102](), [ast/visit.go:119-127]()

---

## Parser

The `Parser` (implemented in `v1/ast/parser.go`) converts Rego source text into a slice of `Statement` nodes. The primary entry point is `Parser.Parse()`, which returns `([]Statement, []*Comment, Errors)`.

`ParserOptions` controls parser behavior:

| Field | Type | Purpose |
|---|---|---|
| `RegoVersion` | `RegoVersion` | Syntax version to parse |
| `Capabilities` | `*Capabilities` | Controls available built-ins and future keywords |
| `ProcessAnnotation` | `bool` | Parse `# METADATA` comment blocks into `Annotations` |
| `SkipRules` | `bool` | Skip rule parsing (used when parsing query bodies) |

Convenience entry points in `ast/parser_ext.go` wrap `Parser` for common use cases:

| Function | Returns |
|---|---|
| `ParseModule(filename, input)` | `*Module, error` |
| `ParseModuleWithOpts(filename, input, opts)` | `*Module, error` |
| `ParseBody(input)` | `Body, error` |
| `ParseExpr(input)` | `*Expr, error` |
| `ParseTerm(input)` | `*Term, error` |
| `ParseRef(input)` | `Ref, error` |
| `ParseRule(input)` | `*Rule, error` |

Sources: [v1/ast/parser.go:143-208](), [ast/parser_ext.go:14-110](), [ast/parser_ext.go:182-210]()

For full parser documentation, see [Parser System](#2.3).

---

## Compiler

The `Compiler` processes a map of `*Module` values through a series of named stages. `NewCompiler()` returns a fresh compiler configured with default versioning.

`CompilerEvalMode` allows toggling stages:

| Constant | Effect |
|---|---|
| `EvalModeTopdown` | Default. Builds rule and comprehension indices for topdown evaluation |
| `EvalModeIR` | Skips index-building stages; used for intermediate representation compilation |

The compiler also builds several data structures:

| Type | Description |
|---|---|
| `ModuleTreeNode` | Tree keyed by package path over all loaded modules |
| `TreeNode` | Rule tree keyed by rule path |
| `Graph` | Directed dependency graph between rules |
| `TypeEnv` | Holds type information inferred by the compiler |

Sources: [ast/compile.go:15-34](), [ast/compile.go:63-66](), [ast/compile.go:84-120](), [v1/ast/compile.go:36-163]()

For full compiler documentation, see [Compilation Process](#2.4).

---

## Code Formatting

The formatter operates on either source bytes or an existing AST node.

**Entry points:**

| Function | Input | Description |
|---|---|---|
| `Source(filename, src)` | `[]byte` | Parse and format; returns canonical bytes |
| `Ast(x)` | AST node | Format any AST node to bytes |

`ParserOptions` can be passed to formatting routines to ensure the correct `RegoVersion` is used during the initial parse.

Sources: [ast/parser.go:40-45](), [ast/policy_test.go:9-61]()

For full formatter documentation, see [Code Formatting](#2.5).

---

## Type System and Static Analysis

The compiler performs static analysis to ensure policy safety and correctness.

| Type | Description |
|---|---|
| `UnificationErrDetail` | Describes type mismatch during unification (e.g., `x = [1,2]`) |
| `RefErrInvalidDetail` | Describes invalid references (e.g., missing object key) |
| `RefErrUnsupportedDetail`| Describes references on types that don't support it (e.g., scalars) |

The `TypeEnv` is populated during compilation to track inferred types of variables and expressions.

Sources: [ast/check.go:11-23](), [v1/ast/compile.go:119-121]()

For full type system documentation, see [Type System and Static Analysis](#2.6).

---

## Capabilities

The capabilities framework controls which built-in functions and language features are available. The `Capabilities` struct is used by both the parser and compiler to validate the policy against a target OPA version.

Sources: [v1/ast/parser.go:181-190](), [v1/ast/compile.go:126-128]()

For full capabilities documentation, see [Capabilities System](#2.7).

---

# Page: Rego Policy Language

# Rego Policy Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/check.go](ast/check.go)
- [ast/compare.go](ast/compare.go)
- [ast/compile.go](ast/compile.go)
- [ast/compile_test.go](ast/compile_test.go)
- [ast/parser.go](ast/parser.go)
- [ast/parser_ext.go](ast/parser_ext.go)
- [ast/parser_test.go](ast/parser_test.go)
- [ast/policy.go](ast/policy.go)
- [ast/policy_test.go](ast/policy_test.go)
- [ast/term.go](ast/term.go)
- [ast/transform.go](ast/transform.go)
- [ast/visit.go](ast/visit.go)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/philosophy/index.md](docs/docs/philosophy/index.md)
- [docs/docs/policy-language.md](docs/docs/policy-language.md)
- [docs/docs/policy-performance.md](docs/docs/policy-performance.md)
- [docs/docs/policy-reference/index.md](docs/docs/policy-reference/index.md)
- [docs/docs/policy-testing.md](docs/docs/policy-testing.md)
- [docs/docusaurus.config.js](docs/docusaurus.config.js)
- [docs/glossary.yaml](docs/glossary.yaml)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/src/components/BuiltinSearch/styles.module.css](docs/src/components/BuiltinSearch/styles.module.css)
- [docs/src/components/GlossaryTooltip/index.jsx](docs/src/components/GlossaryTooltip/index.jsx)
- [docs/src/theme/MDXComponents.js](docs/src/theme/MDXComponents.js)
- [v1/ast/annotations.go](v1/ast/annotations.go)
- [v1/ast/parser.go](v1/ast/parser.go)
- [v1/ast/parser_bench_test.go](v1/ast/parser_bench_test.go)
- [v1/ast/parser_test.go](v1/ast/parser_test.go)
- [v1/ast/policy.go](v1/ast/policy.go)
- [v1/ast/policy_bench_test.go](v1/ast/policy_bench_test.go)
- [v1/ast/slices.go](v1/ast/slices.go)

</details>



The Rego Policy Language is OPA's purpose-built declarative language designed for expressing and evaluating policy as code. Rego enables you to specify policy as a set of logical rules that can be evaluated against structured data to make policy decisions. This document provides a comprehensive overview of Rego's core concepts, syntax, and features. For information about how Rego policies are compiled and executed, see [Abstract Syntax Tree (AST)](#2.2) and [Parser System](#2.3).

## Rego in OPA Architecture

Rego is the core language that powers OPA's policy evaluation. Understanding how it fits into the overall architecture helps grasp its purpose and capabilities.

Title: Rego Language Processing Flow
```mermaid
graph TD
    subgraph "Language Processing"
        Parser["ast.Parser"] --> AST["ast.Module"]
        AST --> Compiler["ast.Compiler"]
    end
    
    subgraph "Evaluation"
        Compiler --> Evaluator["topdown.Eval"]
        InputData["Input (ast.Term)"] --> Evaluator
        DataDocs["Data Documents (ast.Term)"] --> Evaluator
        Evaluator --> Decision["Policy Decision"]
    end
```

Sources: [ast/parser.go:37-45](), [ast/compile.go:15-16](), [ast/policy.go:114-118]()

## Design Philosophy and Language Versions

Rego was inspired by Datalog, a well-established query language, and extends it to support structured document models like JSON. Rego is declarative, meaning policy authors focus on what policies should return rather than how they should be executed. This approach allows OPA to optimize policy evaluation for performance.

### Rego Versions

OPA supports multiple versions of the Rego language syntax through the `ast.RegoVersion` type. The version determines which keywords are available and which syntax rules are enforced during parsing and compilation.

Title: Rego Versioning and Compatibility
```mermaid
graph TD
    RegoVersion["ast.RegoVersion Type"]
    
    RegoVersion --> RegoV0["ast.RegoV0 = 1"]
    RegoVersion --> RegoV0CompatV1["ast.RegoV0CompatV1 = 2"]
    RegoVersion --> RegoV1["ast.RegoV1 = 3"]
    
    RegoV0 --> V0Behavior["Original syntax<br/>No 'if'/'contains' required<br/>Keywords imported via future.keywords"]
    RegoV0CompatV1 --> CompatBehavior["Both V0 and V1 valid<br/>Must import rego.v1<br/>or future.keywords"]
    RegoV1 --> V1Behavior["Strict V1 syntax<br/>'if' and 'contains' required<br/>All keywords available"]
```

| Constant | Value | Description | Example | When Used |
|----------|-------|-------------|---------|-----------|
| `ast.RegoV0` | 1 | Default, original Rego syntax | `p[x] { x = "a" }` | Default in OPA 0.x |
| `ast.RegoV0CompatV1` | 2 | Requires modules comply with both V0 and V1 | Module with `import rego.v1` | When `rego.v1` or `future.keywords` imported |
| `ast.RegoV1` | 3 | Enforced in OPA 1.0; stricter syntax | `p contains x if { x = "a" }` | Enforced by OPA 1.0 |

**Setting Rego Version**

The Rego version can be specified in several ways:

1. **Default version**: Set by `ast.DefaultRegoVersion` constant (currently `ast.RegoV0`).
2. **Parser options**: Via `ast.ParserOptions.RegoVersion` when parsing modules.
3. **Module configuration**: Automatically upgraded to `RegoV0CompatV1` when `RegoV1CompatibleRef` (rego.v1) is imported.

```go
// Example: Parsing with specific Rego version
parser := ast.NewParser().
    WithRegoVersion(ast.RegoV1).
    WithFilename("policy.rego")
```

Sources: [ast/parser.go:13-30](), [ast/parser.go:42-45](), [ast/compile.go:63-66](), [ast/compile_test.go:12-74](), [v1/ast/parser.go:41-59]()

## Core Language Concepts

### Syntax Structure

Rego policies are organized into a hierarchical structure of components that map to specific code entities in the OPA codebase.

Title: Rego Module AST Hierarchy
```mermaid
graph TD
    Module["ast.Module"] --> Package["ast.Package"]
    Module --> Imports["ast.Import[]"]
    Module --> Rules["ast.Rule[]"]
    
    Rules --> Head["ast.Head"]
    Rules --> Body["ast.Body"]
    
    Head --> RuleName["Name (ast.Var)"]
    Head --> RuleKey["Key (ast.Term)"]
    Head --> RuleValue["Value (ast.Term)"]
    
    Body --> Expressions["ast.Expr[]"]
    Expressions --> Terms["ast.Term"]
    
    Terms --> Scalars["Scalar Values"]
    Terms --> Composites["Composite Values"]
    Terms --> Variables["ast.Var"]
    Terms --> References["ast.Ref"]
```

Sources: [ast/policy.go:114-146](), [ast/term.go:22-30](), [ast/parser.go:37-45]()

### Values and Types

Rego supports both scalar and composite values that are represented as specific AST node types in the implementation. All values implement the `ast.Value` interface.

Title: Rego Value Type System
```mermaid
graph TD
    Term["ast.Term"] --> Value["ast.Value"]
    
    Value --> ScalarValues["Scalar Values"]
    Value --> CompositeValues["Composite Values"]
    Value --> SpecialValues["Special Values"]
    
    ScalarValues --> String["ast.String"]
    ScalarValues --> Number["ast.Number"]
    ScalarValues --> Boolean["ast.Boolean"]
    ScalarValues --> Null["ast.Null"]
    
    CompositeValues --> Object["ast.Object"]
    CompositeValues --> Array["ast.Array"]
    CompositeValues --> Set["ast.Set"]
    
    SpecialValues --> Var["ast.Var"]
    SpecialValues --> Ref["ast.Ref"]
    SpecialValues --> Call["ast.Call"]
    SpecialValues --> Comprehensions["Comprehensions"]
    
    Comprehensions --> ArrayComp["ast.ArrayComprehension"]
    Comprehensions --> SetComp["ast.SetComprehension"]
    Comprehensions --> ObjectComp["ast.ObjectComprehension"]
```

| Type | Description | Creation Function |
|------|-------------|-------------------|
| `ast.String` | String values | `ast.StringTerm("value")` |
| `ast.Number` | Numeric values | `ast.NumberTerm(json.Number("123"))` |
| `ast.Boolean` | Boolean values | `ast.BooleanTerm(true)` |
| `ast.Null` | Null value | `ast.NullTerm()` |
| `ast.Array` | Ordered collection | `ast.ArrayTerm(items...)` |
| `ast.Set` | Unordered collection | `ast.NewSet(items...)` |
| `ast.Var` | Variable | `ast.VarTerm("x")` |
| `ast.Ref` | Reference | `ast.RefTerm(terms...)` |

Sources: [ast/term.go:22-30](), [ast/term.go:137-178](), [ast/term.go:218-244](), [ast/term.go:246-267]()

### Rules

Rules are the fundamental building blocks of Rego policies, represented by the `ast.Rule` type. Each rule defines a virtual document that is computed during policy evaluation. Rules consist of a head (`ast.Head`) that declares what is being defined, and a body (`ast.Body`) containing expressions that determine when the rule applies.

Title: Rule Anatomy and Document Kinds
```mermaid
graph TD
    Rule["ast.Rule Type"] --> Head["ast.Head"]
    Rule --> Body["ast.Body"]
    Rule --> RuleKind["RuleKind"]
    
    Head --> Name["Name: ast.Var"]
    Head --> Key["Key: *ast.Term"]
    Head --> Value["Value: *ast.Term"]
    
    Body --> Exprs["[]*ast.Expr"]
    
    RuleKind --> SingleValue["ast.SingleValue"]
    RuleKind --> MultiValue["ast.MultiValue"]
    
    Head --> DocKind["DocKind()"]
    DocKind --> CompleteDoc["ast.CompleteDoc"]
    DocKind --> PartialSetDoc["ast.PartialSetDoc"]
    DocKind --> PartialObjectDoc["ast.PartialObjectDoc"]
```

| DocKind Constant | RuleKind | Description | V0 Syntax | V1 Syntax |
|-----------------|----------|-------------|-----------|-----------|
| `ast.CompleteDoc` | `SingleValue` | Assigns a single value | `p = 1 { true }` | `p := 1 if { true }` |
| `ast.PartialSetDoc` | `MultiValue` | Incrementally builds a set | `p[x] { x = 1 }` | `p contains x if { x = 1 }` |
| `ast.PartialObjectDoc` | `MultiValue` | Incrementally builds an object | `p[k] = v { ... }` | `p[k] = v if { ... }` |

Sources: [ast/policy.go:131-136](), [ast/policy.go:168-184](), [ast/policy.go:186-205](), [ast/policy_test.go:9-61]()

## Language Features

### Variables and References

Variables (`ast.Var`) store values and are the basic unit of binding in Rego. References (`ast.Ref`) provide access to nested data structures using a sequence of terms.

Title: Data Access and Root Documents
```mermaid
graph TD
    DataAccess["Data Access in Rego"]
    
    DataAccess --> Variables["ast.Var Type"]
    DataAccess --> References["ast.Ref Type"]
    
    Variables --> VarUsage["Usage Patterns"]
    VarUsage --> Wildcard["Wildcard: _ (ast.Wildcard)"]
    
    subgraph "Root Document Constants"
        DefaultRoot["ast.DefaultRootRef<br/>= data"]
        InputRoot["ast.InputRootRef<br/>= input"]
        SchemaRoot["ast.SchemaRootRef<br/>= schema"]
    end
```

Rego has several reserved identifiers defined as constants in `ast/policy.go`:

| Constant | Value | Type | Description |
|----------|-------|------|-------------|
| `ast.DefaultRootDocument` | `"data"` | String | Default root document name |
| `ast.InputRootDocument` | `"input"` | String | Input document name |
| `ast.DefaultRootRef` | `Ref{VarTerm("data")}` | Ref | Reference to data root |
| `ast.InputRootRef` | `Ref{VarTerm("input")}` | Ref | Reference to input root |
| `ast.Wildcard` | `Var("_")` | Var | Wildcard variable |

Sources: [ast/term.go:184-213](), [ast/policy.go:12-73]()

### Built-in Functions

Built-in functions are represented as `ast.Call` expressions. They are identified by their reference (e.g., `data.count`) and operate on a set of operands.

| Category | Examples |
|----------|----------|
| Comparison | `eq`, `neq`, `gt`, `lt` |
| Arithmetic | `plus`, `minus`, `mul`, `div` |
| Aggregation | `count`, `sum`, `max`, `min` |

Sources: [ast/term.go:22-30](), [ast/policy.go:213-217]()

### Comprehensions

Comprehensions provide a concise way to build composite values from subqueries.

| Comprehension Type | Rego Syntax | AST Type |
|-------------------|-------------|----------|
| Array | `[ x \| ... ]` | `ast.ArrayComprehension` |
| Object | `{ k: v \| ... }` | `ast.ObjectComprehension` |
| Set | `{ x \| ... }` | `ast.SetComprehension` |

Sources: [ast/term.go:22-30](), [ast/compile.go:77-82]()

## Parser and Parsing

The Rego parser converts source code text into an AST. The `ast.Parser` type provides the parsing interface with configurable options through `ast.ParserOptions`.

Title: Parser Entry Points and Options
```mermaid
graph TD
    ParserConfig["ast.Parser Configuration"]
    
    ParserConfig --> NewParser["ast.NewParser()"]
    NewParser --> Options["Configuration Methods"]
    
    Options --> RegoVer["WithRegoVersion(ast.RegoVersion)"]
    Options --> Filename["WithFilename(string)"]
    Options --> Reader["WithReader(io.Reader)"]
    
    subgraph "Parsing Functions"
        ParseModule["ast.ParseModule(filename, input)"]
        ParseBody["ast.ParseBody(input)"]
        ParseStatement["ast.ParseStatement(input)"]
        ParseTerm["ast.ParseTerm(input)"]
    end
```

The parser respects the `RegoVersion` setting, which determines if V1 keywords like `if` and `contains` are recognized as keywords or interpreted as identifiers.

Sources: [ast/parser.go:13-49](), [ast/parser_ext.go:14-311](), [ast/parser_test.go:12-52]()

## Scoping and Namespaces

Rego uses packages to organize rules into namespaces. The `ast.Package` type represents a package declaration, while `ast.Import` allows referring to documents outside the local namespace.

Title: Module Organization
```mermaid
graph TD
    Module["ast.Module"]
    
    Module --> Package["ast.Package"]
    Module --> Imports["[]*ast.Import"]
    Module --> Rules["[]*ast.Rule"]
    
    Package --> Path["Path: ast.Ref"]
    
    subgraph "Import Aliasing"
        Import["ast.Import"]
        Import --> ImportPath["Path: ast.Term"]
        Import --> Alias["Alias: ast.Var"]
    end
```

Sources: [ast/policy.go:114-129](), [ast/parser_ext.go:162-167]()

---

# Page: Abstract Syntax Tree (AST)

# Abstract Syntax Tree (AST)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/annotations.go](ast/annotations.go)
- [ast/check.go](ast/check.go)
- [ast/compare.go](ast/compare.go)
- [ast/compile.go](ast/compile.go)
- [ast/compile_test.go](ast/compile_test.go)
- [ast/index.go](ast/index.go)
- [ast/parser.go](ast/parser.go)
- [ast/parser_ext.go](ast/parser_ext.go)
- [ast/parser_test.go](ast/parser_test.go)
- [ast/policy.go](ast/policy.go)
- [ast/policy_test.go](ast/policy_test.go)
- [ast/term.go](ast/term.go)
- [ast/transform.go](ast/transform.go)
- [ast/visit.go](ast/visit.go)
- [v1/ast/interning.go](v1/ast/interning.go)
- [v1/ast/term.go](v1/ast/term.go)
- [v1/ast/term_bench_test.go](v1/ast/term_bench_test.go)
- [v1/ast/term_test.go](v1/ast/term_test.go)
- [v1/format/format.go](v1/format/format.go)
- [v1/format/format_test.go](v1/format/format_test.go)
- [v1/format/testdata/bench.rego](v1/format/testdata/bench.rego)
- [v1/format/testfiles/v1/test_issue_7565.rego](v1/format/testfiles/v1/test_issue_7565.rego)
- [v1/format/testfiles/v1/test_issue_7565.rego.formatted](v1/format/testfiles/v1/test_issue_7565.rego.formatted)
- [v1/format/testfiles/v1/test_issue_nested_comment.rego](v1/format/testfiles/v1/test_issue_nested_comment.rego)
- [v1/format/testfiles/v1/test_issue_nested_comment.rego.formatted](v1/format/testfiles/v1/test_issue_nested_comment.rego.formatted)
- [v1/storage/internal/ptr/ptr.go](v1/storage/internal/ptr/ptr.go)
- [v1/storage/internal/ptr/ptr_bench_test.go](v1/storage/internal/ptr/ptr_bench_test.go)

</details>



## Purpose and Scope

This document describes the Abstract Syntax Tree (AST) representation used throughout the OPA codebase. The AST is the internal data structure that represents parsed Rego policy modules and queries. It serves as the foundation for all downstream processing including compilation, type checking, optimization, and evaluation.

For information about parsing Rego source code into AST, see [Parser System](#2.3). For details on how the AST is compiled and validated, see [Compilation Process](#2.4). For the Rego language syntax and semantics, see [Rego Policy Language](#2.1).

---

## Overview

The AST package (`ast/`) defines the complete structure of Rego programs as a tree of strongly-typed nodes. Every syntactic element in Rego—from simple scalar values to complex rule definitions—has a corresponding AST node type. The AST representation is location-aware (tracking source file, line, and column positions) and designed to be immutable once constructed.

The AST implementation is located in the `v1/ast` package, with the `ast/` package serving as a compatibility layer that sets default values like `RegoVersion`.

**Sources:** [ast/policy.go:1-155](), [ast/term.go:1-240](), [ast/compile.go:1-128]()

---

## AST Node Hierarchy

The following diagram illustrates the primary AST node types and their relationships:

```mermaid
graph TB
    Node["Node<br/>(interface)<br/>All AST elements"]
    
    Statement["Statement<br/>(interface)<br/>Top-level declarations"]
    
    Module["Module<br/>Complete policy file"]
    Package["Package<br/>Namespace declaration"]
    Import["Import<br/>Dependency declaration"]
    Rule["Rule<br/>Policy rule definition"]
    Comment["Comment<br/>Documentation text"]
    
    Head["Head<br/>Rule head with name/key/value"]
    Args["Args<br/>Function parameters"]
    Body["Body<br/>[]Expr slice"]
    Expr["Expr<br/>Single expression/statement"]
    
    Term["Term<br/>Wraps Value + Location"]
    Value["Value<br/>(interface)<br/>All term values"]
    
    Scalars["Scalar Values<br/>Null, Boolean<br/>Number, String"]
    Collections["Collections<br/>Array, Object, Set"]
    Variables["Variables<br/>Var, Ref"]
    Comprehensions["Comprehensions<br/>ArrayComprehension<br/>ObjectComprehension<br/>SetComprehension"]
    Call["Call<br/>Function call"]
    
    Node -.implements.-> Statement
    Statement -.implemented by.-> Module
    Statement -.implemented by.-> Package
    Statement -.implemented by.-> Import
    Statement -.implemented by.-> Rule
    Statement -.implemented by.-> Comment
    
    Module -->|contains| Package
    Module -->|contains| Import
    Module -->|contains| Rule
    Module -->|contains| Comment
    
    Rule -->|has| Head
    Rule -->|has| Body
    Head -->|has| Args
    Body -->|contains| Expr
    
    Expr -->|references| Term
    Expr -->|has| With["With<br/>Modifier"]
    
    Term -->|wraps| Value
    Value -.implemented by.-> Scalars
    Value -.implemented by.-> Collections
    Value -.implemented by.-> Variables
    Value -.implemented by.-> Comprehensions
    Value -.implemented by.-> Call
    
    Collections -->|contains| Term
    Comprehensions -->|contains| Body
```

**Sources:** [ast/policy.go:104-155](), [ast/term.go:22-30](), [v1/ast/term.go:52-69]()

---

## Core AST Structures

### Module

A `Module` represents a complete Rego source file. It is the top-level container for all policy elements.

```mermaid
graph LR
    Module["ast.Module"]
    Module --> Package["Package<br/>Namespace"]
    Module --> Imports["[]*Import<br/>Dependencies"]
    Module --> Rules["[]*Rule<br/>Policy definitions"]
    Module --> Comments["[]*Comment<br/>Documentation"]
```

| Field | Type | Description |
|-------|------|-------------|
| `Package` | `*Package` | Namespace for rules in this module |
| `Imports` | `[]*Import` | External document dependencies |
| `Rules` | `[]*Rule` | Policy rule definitions |
| `Comments` | `[]*Comment` | Inline and block comments |

**Sources:** [ast/policy.go:118-130]()

---

### Package and Import

A `Package` declares the namespace for rules within a module. All package paths are implicitly prefixed with `data.` (the `DefaultRootDocument`).

```mermaid
graph LR
    Package["ast.Package"]
    Import["ast.Import"]
    
    Package -->|has| Path["Path: Ref<br/>e.g., data.example.policy"]
    Import -->|has| ImportPath["Path: Term<br/>e.g., data.users"]
    Import -->|has| Alias["Alias: Var<br/>Optional short name"]
```

**Example:**
- Package: `package example.policy` → Path: `data.example.policy`
- Import: `import data.users as u` → Path: `data.users`, Alias: `u`

**Sources:** [ast/policy.go:12-47](), [ast/policy.go:125-130]()

---

### Rule

A `Rule` defines policy logic. Rules can produce complete documents, partial sets, or partial objects depending on their structure.

```mermaid
graph TB
    Rule["ast.Rule"]
    Rule --> Head["Head<br/>Name, key, value, args"]
    Rule --> Body["Body<br/>Conditions/expressions"]
    
    Head --> Name["Name/Ref<br/>Rule identifier"]
    Head --> Key["Key *Term<br/>For partial docs"]
    Head --> Value["Value *Term<br/>Rule output"]
    Head --> Args["Args<br/>Function parameters"]
    
    Body --> Expr1["Expr[0]"]
    Body --> Expr2["Expr[1]"]
```

**Rule Kinds:**

| DocKind | Description | Example |
|---------|-------------|---------|
| `CompleteDoc` | Defines entire value | `allow = true { ... }` |
| `PartialSetDoc` | Adds elements to set | `users[name] { ... }` |
| `PartialObjectDoc` | Adds key-value to object | `users[id] = name { ... }` |

**Sources:** [ast/policy.go:133-156](), [ast/policy.go:186-198]()

---

### Head, Args, and Body

The `Head` specifies what a rule produces. The `Body` contains the conditions that must be satisfied.

```mermaid
graph LR
    Head["ast.Head"]
    Args["ast.Args"]
    Body["ast.Body"]
    
    Head -->|Name| NameVar["Var or Ref"]
    Head -->|Key| KeyTerm["*Term (optional)"]
    Head -->|Value| ValueTerm["*Term"]
    Head -->|Args| ArgsRef["Args"]
    
    Args -->|contains| ArgTerms["[]*Term"]
    
    Body -->|is| ExprSlice["[]*Expr slice"]
```

**Function Example:**
```
# Rule: f(x, y) = x + y if { y > 0 }
Head.Name  = "f"
Head.Args  = [Var("x"), Var("y")]
Head.Value = Ref[Var("x"), "+", Var("y")]
Body       = [Expr(Ref[Var("y"), ">", Number(0)])]
```

**Sources:** [ast/policy.go:136-143](), [ast/policy.go:170-184]()

---

### Expression (Expr)

An `Expr` represents a single logical statement in a rule body. Each expression contains terms and optional modifiers.

```mermaid
graph TB
    Expr["ast.Expr"]
    
    Expr --> Terms["Terms<br/>any type"]
    Expr --> With["With []*With<br/>Modifiers"]
    Expr --> Location["Location<br/>Source position"]
    Expr --> Negated["Negated bool<br/>NOT operator"]
    
    Terms -->|can be| SingleTerm["*Term<br/>Simple term"]
    Terms -->|can be| MultiTerm["[]*Term<br/>Function call"]
    Terms -->|can be| SomeDecl["*SomeDecl<br/>Variable declaration"]
    Terms -->|can be| Every["*Every<br/>Universal quantifier"]
```

**Sources:** [ast/policy.go:146-155](), [ast/policy.go:212-216]()

---

## Term and Value System

The `Term` type is the fundamental unit of data in the AST. Every `Term` wraps a `Value` and includes source location information.

```mermaid
graph TB
    Term["ast.Term<br/>Wrapper + Location"]
    Value["ast.Value<br/>(interface)"]
    
    Term -->|Value| Value
    Term -->|Location| Loc["*Location<br/>File, line, col"]
    
    Value -.->|Scalars| Null["Null"]
    Value -.->|Scalars| Boolean["Boolean"]
    Value -.->|Scalars| Number["Number<br/>json.Number"]
    Value -.->|Scalars| String["String"]
    
    Value -.->|Collections| Array["Array<br/>[]*Term"]
    Value -.->|Collections| Object["Object<br/>map-like structure"]
    Value -.->|Collections| Set["Set<br/>unique terms"]
    
    Value -.->|Variables| Var["Var<br/>Variable identifier"]
    Value -.->|Variables| Ref["Ref<br/>[]*Term reference"]
```

**Sources:** [ast/term.go:22-30](), [ast/term.go:99-105](), [v1/ast/term.go:52-69]()

---

### Scalar Values

Scalar values represent JSON-compatible primitive types:

| Type | Go Type | Description | Example |
|------|---------|-------------|---------|
| `Null` | `struct{}` | JSON null | `null` |
| `Boolean` | `bool` | true/false | `true`, `false` |
| `Number` | `json.Number` | Numeric value | `42`, `3.14`, `-5` |
| `String` | `string` | Text value | `"hello"`, `"world"` |

**Constructor Functions:**
- `NullTerm()` → Creates `*Term` with `Null` value [ast/term.go:141-143]()
- `BooleanTerm(b bool)` → Creates `*Term` with `Boolean` value [ast/term.go:148-151]()
- `NumberTerm(n json.Number)` → Creates `*Term` with `Number` value [ast/term.go:156-159]()
- `StringTerm(s string)` → Creates `*Term` with `String` value [ast/term.go:179-182]()

**Sources:** [ast/term.go:137-182]()

---

### Collection Values

Collections contain other terms and support iteration:

```mermaid
graph LR
    Array["Array<br/>[]*Term ordered"]
    Object["Object<br/>Key-value pairs"]
    Set["Set<br/>Unique terms"]
    
    Array -->|NewArray| CreateArray["ast.NewArray(terms...)"]
    
    Object -->|NewObject| CreateObject["ast.NewObject(pairs...)"]
    
    Set -->|NewSet| CreateSet["ast.NewSet(terms...)"]
```

**Array:** Ordered sequence of terms. Indexed by integers starting at 0. [ast/term.go:218-232]()

**Object:** Unordered key-value pairs. Keys must be comparable. [ast/term.go:234-235]()

**Set:** Unordered collection of unique terms. [ast/term.go:238-240]()

**Sources:** [ast/term.go:218-240]()

---

### Variables and References

**Variable (`Var`):** A symbolic identifier that can be bound to values during evaluation. [ast/term.go:184-190]()

**Reference (`Ref`):** A sequence of terms representing a path into a document. [ast/term.go:192-209]()

```mermaid
graph LR
    Ref["Ref = []*Term"]
    Ref --> Head["Head<br/>Base identifier"]
    Ref --> Component1["Component 1"]
    Ref --> ComponentN["Component n"]
```

**Reserved Variables:**
- `data` - Root of policy data [ast/policy.go:47]()
- `input` - Query input document [ast/policy.go:49]()
- Wildcard `_` - Anonymous variable [ast/policy.go:73]()

**Sources:** [ast/term.go:184-214](), [ast/policy.go:44-77]()

---

## AST Manipulation and Traversal

### Visitor Pattern

The AST package provides multiple visitor implementations for traversing and analyzing AST structures:

```mermaid
graph TB
    GenericVisitor["GenericVisitor<br/>Closure-based"]
    BeforeAfterVisitor["BeforeAfterVisitor<br/>Two-phase traversal"]
    VarVisitor["VarVisitor<br/>Variable collection"]
    
    GenericVisitor -->|Function| VisitFunc["func(x any) bool"]
    VarVisitor -->|Collects| VarSet["VarSet"]
```

**Traversal Functions:**

| Function | Purpose |
|----------|---------|
| `WalkVars(x, f)` | Visit all variables |
| `WalkRefs(x, f)` | Visit all references |
| `WalkTerms(x, f)` | Visit all terms |
| `WalkExprs(x, f)` | Visit all expressions |
| `WalkBodies(x, f)` | Visit all bodies |
| `WalkRules(x, f)` | Visit all rules |

**Sources:** [ast/visit.go:1-128]()

---

## AST in the Compilation Pipeline

The following diagram shows how AST fits into OPA's processing pipeline:

```mermaid
graph LR
    Source["Rego Source"]
    
    Parser["ast.Parser"]
    AST1["ast.Module<br/>Raw AST"]
    
    Compiler["ast.Compiler"]
    AST2["ast.Module<br/>Validated AST"]
    
    Source --> Parser
    Parser --> AST1
    AST1 --> Compiler
    Compiler --> AST2
```

**Pipeline Stages:**
1. **Parsing** [ast/parser.go:36-45](): Converts text → AST.
2. **Compilation** [ast/compile.go:63-66](): Validates and indexes AST.

**Sources:** [ast/parser.go:36-45](), [ast/compile.go:15-66]()

---

## Rego Version Compatibility

The AST respects the `RegoVersion` setting which controls syntax requirements:

| RegoVersion | Description | Default |
|-------------|-------------|------------|
| `RegoV0` | Original Rego syntax | `DefaultRegoVersion` |
| `RegoV1` | OPA 1.0 strict syntax | - |

**Sources:** [ast/parser.go:13-34](), [ast/parser_test.go:12-52]()

---

## Summary

The AST package provides:
1. **Strongly-typed representation** of Rego programs.
2. **Location tracking** for error reporting.
3. **Visitor patterns** for analysis.
4. **Version compatibility** for Rego evolution.

**Sources:** [ast/term.go:1-240](), [ast/policy.go:1-236](), [ast/compile.go:1-128](), [ast/visit.go:1-128](), [ast/parser.go:1-50]()

---

# Page: Parser System

# Parser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/check.go](ast/check.go)
- [ast/compare.go](ast/compare.go)
- [ast/compile.go](ast/compile.go)
- [ast/compile_test.go](ast/compile_test.go)
- [ast/parser.go](ast/parser.go)
- [ast/parser_ext.go](ast/parser_ext.go)
- [ast/parser_test.go](ast/parser_test.go)
- [ast/policy.go](ast/policy.go)
- [ast/policy_test.go](ast/policy_test.go)
- [ast/term.go](ast/term.go)
- [ast/transform.go](ast/transform.go)
- [ast/visit.go](ast/visit.go)
- [v1/ast/annotations.go](v1/ast/annotations.go)
- [v1/ast/parser.go](v1/ast/parser.go)
- [v1/ast/parser_bench_test.go](v1/ast/parser_bench_test.go)
- [v1/ast/parser_test.go](v1/ast/parser_test.go)
- [v1/ast/policy.go](v1/ast/policy.go)
- [v1/ast/policy_bench_test.go](v1/ast/policy_bench_test.go)
- [v1/ast/slices.go](v1/ast/slices.go)

</details>



This page documents the Rego parser: how source text is lexed and parsed into an AST, the `ParserOptions` struct, `RegoVersion` handling, and the available parse entry points. For information about the AST data structures that the parser produces, see [2.2](). For how the resulting AST is compiled, see [2.4]().

---

## Overview

The parser converts Rego source text into an AST. It is a hand-written recursive-descent parser backed by a custom lexer (scanner). The implementation lives in two layers:

- **`v1/ast/parser.go`** — canonical implementation for `v1` semantics (`RegoV1` default).
- **`ast/parser.go`** — compatibility shim that re-exports the `v1` types with `RegoV0` as the default version.

All public API types (`Parser`, `ParserOptions`, `RegoVersion`) are defined as type aliases or wrappers delegating to the `v1/ast` package.

---

## RegoVersion

`RegoVersion` is an `int` type defined in [v1/ast/parser.go:43-59]() with four named values:

| Constant | Value | Meaning |
|---|---|---|
| `RegoUndefined` | 0 | Not set; resolved to the default at parse time |
| `RegoV0` | 1 | Original Rego syntax; `if`/`contains` optional; future keywords not default |
| `RegoV0CompatV1` | 2 | Module must be syntactically valid for both v0 and v1; requires explicit `rego.v1`/`future.keywords` imports |
| `RegoV1` | 3 | OPA 1.0 syntax; `if`/`contains` required in rule heads; all future keywords are active by default |

**Default version by package:**

| Package | `DefaultRegoVersion` |
|---|---|
| `v1/ast` | `RegoV1` [v1/ast/parser.go:45-45]() |
| `ast` (compat) | `RegoV0` [ast/parser.go:16-16]() |

The `ast` compat package's `NewParser()` calls the `v1` parser with `WithRegoVersion(DefaultRegoVersion)` (i.e., `RegoV0`). See [ast/parser.go:43-45]().

---

## ParserOptions

`ParserOptions` is the primary configuration struct, defined in [v1/ast/parser.go:181-190]():

```go
type ParserOptions struct {
	Capabilities      *Capabilities
	ProcessAnnotation bool
	AllFutureKeywords bool
	FutureKeywords    []string
	SkipRules         bool
	// RegoVersion is the version of Rego to parse for.
	RegoVersion        RegoVersion
	unreleasedKeywords bool // TODO(sr): cleanup
}
```

| Field | Purpose |
|---|---|
| `Capabilities` | Restricts which built-ins and features are available; defaults to `CapabilitiesForThisVersion` if nil |
| `ProcessAnnotation` | If true, parses YAML metadata blocks in comments into `Annotations` nodes |
| `AllFutureKeywords` | Equivalent to `import future.keywords` — enables all v0 future keywords |
| `FutureKeywords` | Selectively enables specific future keywords, e.g., `["in", "every"]` |
| `SkipRules` | If true, the parser will not attempt to parse rule statements (used for body-only input) |
| `RegoVersion` | Which Rego syntax version to parse; see table above |

`EffectiveRegoVersion()` resolves `RegoUndefined` to `DefaultRegoVersion` at parse time [v1/ast/parser.go:193-198]().

---

## Parser Struct and Builder API

The `Parser` struct [v1/ast/parser.go:144-152]() holds:

- `r io.Reader` — source input
- `s *state` — current lexer/parser state (tokens, errors, comments, location)
- `po ParserOptions` — options
- `cache parsedTermCache` — memoization of term parses at byte offsets
- `recursionDepth` / `maxRecursionDepth` — guards against stack overflow on deeply nested input

### Construction and Configuration

**Parser construction and option-setting diagram**

```mermaid
flowchart LR
  N["NewParser()"] --> P["*Parser"]
  P --> WR["WithReader(io.Reader)"]
  P --> WF["WithFilename(string)"]
  P --> WRV["WithRegoVersion(RegoVersion)"]
  P --> WPA["WithProcessAnnotation(bool)"]
  P --> WAF["WithAllFutureKeywords(bool)"]
  P --> WFK["WithFutureKeywords(...string)"]
  P --> WMR["WithMaxRecursionDepth(int)"]
  WR --> Parse["Parse()"]
  WF --> Parse
  WRV --> Parse
  WPA --> Parse
  WAF --> Parse
  WFK --> Parse
  WMR --> Parse
```

Sources: [v1/ast/parser.go:200-291]()

Each builder method returns `*Parser`, enabling fluent chaining:

```go
stmts, comments, errs := ast.NewParser().
    WithFilename("policy.rego").
    WithReader(r).
    WithRegoVersion(ast.RegoV1).
    WithProcessAnnotation(true).
    Parse()
```

---

## The Parse() Method

`Parse()` [v1/ast/parser.go:352-531]() is the core entry point. It returns:

```go
([]Statement, []*Comment, Errors)
```

**Parse() execution flow diagram**

```mermaid
flowchart TD
  A["Parse() called"] --> B["Resolve Capabilities\n(nil → CapabilitiesForThisVersion)"]
  B --> C["Build allowedFutureKeywords map\nbased on RegoVersion + Capabilities"]
  C --> D["scanner.New(p.r)\n(initialize lexer)"]
  D --> E["p.scan() — read first token"]
  E --> F{"p.s.tok != tokens.EOF?"}
  F -- yes --> G["save() parser state"]
  G --> H["parsePackage()"]
  H -- success --> F
  H -- nil --> I["restore(s)\nparseImport()"]
  I -- success --> J{"rego.v1 or future.*?"}
  J -- yes --> K["regoV1Import / futureImport\n(update keyword set)"]
  K --> F
  I -- nil --> L["restore(s)\nparseRules() if !SkipRules"]
  L -- success --> F
  L -- nil --> M["restore(s)\nparseQuery()"]
  M -- success --> F
  M -- nil --> N["break (unrecoverable)"]
  F -- no --> O{"ProcessAnnotation?"}
  O -- yes --> P["parseAnnotations(comments)"]
  O -- no --> Q["return stmts, comments, errors"]
  P --> Q
```

Sources: [v1/ast/parser.go:352-531]()

### Internal Parse State

The `state` struct [v1/ast/parser.go:110-122]() carries lexer state that is checkpointed and rolled back during speculative parsing:

| Field | Role |
|---|---|
| `s *scanner.Scanner` | The underlying lexer |
| `tok tokens.Token` | Current token |
| `lit string` | Current token literal text |
| `loc Location` | Current source location |
| `errors Errors` | Accumulated parse errors |
| `comments []*Comment` | Accumulated comments |
| `wildcard int` | Counter for generating unique wildcard variable names |

`save()` and `restore()` enable backtracking when a parse attempt fails.

---

## Future Keywords and Version Negotiation

The parser handles future keywords in two ways:

1. **Explicit via `ParserOptions`**: `AllFutureKeywords` or `FutureKeywords` fields.
2. **Implicit via imports**: When the parser sees `import future.keywords.X` or `import rego.v1`, it calls `futureImport()` or `regoV1Import()` which adds the corresponding tokens to the scanner's active keyword set.

For `RegoV1`, all future-v0 keywords (`if`, `contains`, `in`, `every`) are active from the start [v1/ast/parser.go:58-58]().

The scanner's keyword set governs whether a string like `if` is tokenized as `tokens.If` (a keyword) or `tokens.Ident` (an identifier). This is why `RegoV0` code can use `if` as a variable name while `RegoV1` code cannot [ast/parser_test.go:27-35]().

**Keyword activation diagram**

```mermaid
flowchart LR
  PO["ParserOptions.RegoVersion"] -- "RegoV1" --> AK["All futureKeywordsV0\nactivated immediately"]
  PO -- "RegoV0" --> NK["No future keywords\nactivated by default"]
  NK --> IMP["import future.keywords.X\n→ futureImport()"]
  NK --> IMPV1["import rego.v1\n→ regoV1Import()"]
  IMP --> SK["scanner.AddKeyword(tok)"]
  IMPV1 --> SK
  PO -- "AllFutureKeywords=true" --> AK
  AK --> SK
```

Sources: [v1/ast/parser.go:358-461](), [ast/parser.go:47-49]()

---

## Parse Entry Points

OPA exposes a set of convenience functions that wrap `NewParser().Parse()`. These all live in `ast/parser_ext.go` (compat shim) and the equivalent `v1/ast/parser_ext.go`.

**Entry point function map diagram**

```mermaid
flowchart TD
  subgraph "High-level functions (ast/parser_ext.go)"
    PM["ParseModule(filename, input)"]
    PMO["ParseModuleWithOpts(filename, input, ParserOptions)"]
    PB["ParseBody(input)"]
    PBO["ParseBodyWithOpts(input, ParserOptions)"]
    PE["ParseExpr(input)"]
    PT["ParseTerm(input)"]
    PR["ParseRef(input)"]
    PRU["ParseRule(input)"]
    PRUO["ParseRuleWithOpts(input, ParserOptions)"]
    PS["ParseStatement(input)"]
    PSO["ParseStatementWithOpts(input, ParserOptions)"]
    PStmts["ParseStatements(filename, input)"]
    PImp["ParseImports(input)"]
    PPkg["ParsePackage(input)"]
  end
  subgraph "Core parser (v1/ast/parser.go)"
    NP["NewParser().WithReader().Parse()"]
  end
  PM --> PMO
  PMO --> NP
  PB --> PBO
  PBO --> NP
  PE --> PB
  PT --> PB
  PR --> PT
  PRU --> PRUO
  PRUO --> NP
  PS --> PSO
  PSO --> NP
  PStmts --> NP
  PImp --> NP
  PPkg --> NP
```

Sources: [ast/parser_ext.go:186-311]()

### Return Types by Entry Point

| Function | Returns | Notes |
|---|---|---|
| `ParseModule` | `(*Module, error)` | Full module with package, imports, rules [ast/parser_ext.go:189-191]() |
| `ParseModuleWithOpts` | `(*Module, error)` | Same, with explicit options [ast/parser_ext.go:196-198]() |
| `ParseBody` | `(Body, error)` | Sets `SkipRules: true` by default [ast/parser_ext.go:202-204]() |
| `ParseBodyWithOpts` | `(Body, error)` | Respects caller's options [ast/parser_ext.go:208-210]() |
| `ParseExpr` | `(*Expr, error)` | Fails if body has ≠ 1 expression [ast/parser_ext.go:215-224]() |
| `ParseTerm` | `(*Term, error)` | Fails if body has ≠ 1 term-expression [ast/parser_ext.go:242-251]() |
| `ParseRef` | `(Ref, error)` | Fails if term is not a `Ref` [ast/parser_ext.go:256-265]() |
| `ParseRule` / `ParseRuleWithOpts` | `(*Rule, error)` | [ast/parser_ext.go:268-276]() |
| `ParseStatement` | `(Statement, error)` | Fails if ≠ 1 statement [ast/parser_ext.go:279-288]() |
| `ParseStatements` | `([]Statement, []*Comment, error)` | The raw output of `Parse()` [ast/parser_ext.go:292-294]() |
| `ParseImports` | `([]*Import, error)` | [ast/parser_ext.go:182-184]() |
| `ParsePackage` | `(*Package, error)` | [ast/parser_ext.go:297-304]() |

### Must* Variants

Each major entry point has a `Must*` counterpart that panics on error instead of returning it. These are intended for tests and static initialization:

- `MustParseModule`, `MustParseModuleWithOpts` [ast/parser_ext.go:48-56]()
- `MustParseBody`, `MustParseBodyWithOpts` [ast/parser_ext.go:16-24]()
- `MustParseExpr` [ast/parser_ext.go:28-34]()
- `MustParseRule`, `MustParseRuleWithOpts` [ast/parser_ext.go:102-116]()
- `MustParseTerm` [ast/parser_ext.go:118-126]()
- `MustParseRef` [ast/parser_ext.go:92-100]()
- `MustParseStatement`, `MustParseStatementWithOpts` [ast/parser_ext.go:80-90]()
- `MustParseStatements` [ast/parser_ext.go:70-77]()
- `MustParseImports` [ast/parser_ext.go:36-44]()
- `MustParsePackage` [ast/parser_ext.go:58-66]()

Sources: [ast/parser_ext.go:14-126]()

---

## Default RegoVersion and the Compatibility Shim

The `ast` package (at the repo root) is a backward-compatibility shim over `v1/ast`. The critical difference is `DefaultRegoVersion`:

```go
// ast/parser.go
const DefaultRegoVersion = RegoV0 // [ast/parser.go:16-16]()

func NewParser() *Parser {
	return v1.NewParser().WithRegoVersion(DefaultRegoVersion) // [ast/parser.go:43-45]()
}
```

The `setDefaultRegoVersion` helper [ast/parser_ext.go:306-311]() is used by all `ParseXxx` functions in the compat layer to inject `RegoV0` when `RegoVersion == RegoUndefined` in the caller's `ParserOptions`.

This means code importing `github.com/open-policy-agent/opa/ast` gets `RegoV0` semantics by default, while code importing `github.com/open-policy-agent/opa/v1/ast` gets `RegoV1` semantics by default [v1/ast/parser.go:45-45]().

---

## The Scanner

The parser delegates tokenization to `v1/ast/internal/scanner`. The `Parser` creates a scanner instance in `Parse()` via `scanner.New(p.r)` [v1/ast/parser.go:425-434]().

The scanner is stateful and supports dynamic keyword sets. Tokens are defined in `v1/ast/internal/tokens`. Examples: `tokens.Package`, `tokens.Import`, `tokens.Ident`, `tokens.If`, `tokens.Contains`, `tokens.EOF`.

---

## Annotation Parsing

When `ParserOptions.ProcessAnnotation` is `true`, the parser post-processes the collected `[]*Comment` list after the main parse loop. Comments with a line starting with `METADATA` are parsed as YAML blocks into `*Annotations` nodes [v1/ast/parser.go:533-577]().

The YAML parsing uses a `metadataParser` obtained from a `metadataParserPool` (a `sync.Pool`) to avoid allocation per-parse [v1/ast/parser.go:76-77]().

---

## Error Handling

Parse errors are accumulated into a slice of `*Error` values rather than stopping at the first error, allowing the parser to report multiple issues at once.

`Errors` (type `[]*Error`) satisfies the `error` interface. Each `*Error` has:
- `Code string` — always `"rego_parse_error"` for parser errors.
- `Message string` — human-readable description.
- `Location *Location` — file, row, column of the error.

The parser supports "hints" in error messages — when a parse failure might be caused by a missing future keyword import, the parser will suggest enabling it [v1/ast/parser.go:323-329]().

---

## Recursion Depth Guard

The parser tracks recursion depth to prevent stack overflow on pathologically nested input. The default maximum is `DefaultMaxParsingRecursionDepth = 100000` [v1/ast/parser.go:34-34](). This can be customized:

```go
p := ast.NewParser().
    WithReader(r).
    WithMaxRecursionDepth(500) // [v1/ast/parser.go:211-214]()
```

If the limit is exceeded, `ErrMaxParsingRecursionDepthExceeded` is returned [v1/ast/parser.go:38-38]().

---

## Relationship to Other Systems

```mermaid
flowchart LR
  SRC["Rego source text\n(io.Reader or string)"] --> Scanner["scanner.New()\nv1/ast/internal/scanner"]
  Scanner --> Tokens["tokens.Token stream\nv1/ast/internal/tokens"]
  Tokens --> PMain["Parser.Parse()\nv1/ast/parser.go"]
  PMain --> Stmts["[]Statement\n(*Module, *Rule, Body, ...)"]
  Stmts --> Compiler["Compiler\nv1/ast/compile.go"]
  PMain --> Comments["[]*Comment"]
  Comments --> Annotations["*Annotations\n(if ProcessAnnotation=true)"]
  Annotations --> Compiler
```

Sources: [v1/ast/parser.go:352-531](), [ast/compile.go:64-66](), [v1/ast/parser.go:144-152]()

---

# Page: Compilation Process

# Compilation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/check.go](ast/check.go)
- [ast/compare.go](ast/compare.go)
- [ast/compile.go](ast/compile.go)
- [ast/compile_test.go](ast/compile_test.go)
- [ast/parser.go](ast/parser.go)
- [ast/parser_ext.go](ast/parser_ext.go)
- [ast/parser_test.go](ast/parser_test.go)
- [ast/policy.go](ast/policy.go)
- [ast/policy_test.go](ast/policy_test.go)
- [ast/term.go](ast/term.go)
- [ast/transform.go](ast/transform.go)
- [ast/visit.go](ast/visit.go)
- [cmd/bench.go](cmd/bench.go)
- [cmd/bench_test.go](cmd/bench_test.go)
- [cmd/build.go](cmd/build.go)
- [cmd/build_test.go](cmd/build_test.go)
- [cmd/check.go](cmd/check.go)
- [cmd/check_test.go](cmd/check_test.go)
- [cmd/filters.go](cmd/filters.go)
- [cmd/flags.go](cmd/flags.go)
- [cmd/sign.go](cmd/sign.go)
- [cmd/sign_test.go](cmd/sign_test.go)
- [compile/compile.go](compile/compile.go)
- [compile/compile_test.go](compile/compile_test.go)
- [internal/runtime/init/init.go](internal/runtime/init/init.go)
- [internal/runtime/init/init_test.go](internal/runtime/init/init_test.go)
- [v1/ast/capabilities_test.go](v1/ast/capabilities_test.go)
- [v1/ast/compile.go](v1/ast/compile.go)
- [v1/ast/compile_stage_test.go](v1/ast/compile_stage_test.go)
- [v1/ast/compile_test.go](v1/ast/compile_test.go)
- [v1/ast/conflicts.go](v1/ast/conflicts.go)
- [v1/ast/policy_appenders.go](v1/ast/policy_appenders.go)
- [v1/ast/policy_appenders_test.go](v1/ast/policy_appenders_test.go)
- [v1/ast/policy_test.go](v1/ast/policy_test.go)
- [v1/ast/schema_test.go](v1/ast/schema_test.go)
- [v1/ast/string_length.go](v1/ast/string_length.go)
- [v1/ast/term_appenders.go](v1/ast/term_appenders.go)
- [v1/ast/term_appenders_test.go](v1/ast/term_appenders_test.go)
- [v1/ast/unify.go](v1/ast/unify.go)
- [v1/ast/varset.go](v1/ast/varset.go)
- [v1/ast/visit.go](v1/ast/visit.go)
- [v1/compile/compile.go](v1/compile/compile.go)
- [v1/compile/compile_test.go](v1/compile/compile_test.go)

</details>



This page documents the Rego compilation pipeline: how a set of parsed `ast.Module` values is transformed into a validated, rewritten, and indexed form ready for evaluation. It covers the `Compiler` struct, the ordered stage pipeline, module loading, safety checks, index building, and the ad-hoc `QueryCompiler`.

For Rego source text parsing (the step before compilation), see [Parser System](#2.3). For the evaluation engine that consumes compiled output, see [Evaluation Engine](#3.1). For static type checking performed within the pipeline, see [Type System and Static Analysis](#2.6). For the capabilities system that controls which built-ins are available, see [Capabilities System](#2.7).

---

## Compiler Overview

`Compiler` in [v1/ast/compile.go:36-163]() holds all state for a compilation run. After `Compile()` finishes, its public fields contain the pipeline outputs consumed by the evaluator.

### Key Public Fields

| Field | Type | Purpose |
|-------|------|---------|
| `Errors` | `Errors` | All errors encountered; check `Failed()` |
| `Modules` | `map[string]*Module` | Compiled modules keyed by filename |
| `ModuleTree` | `*ModuleTreeNode` | Modules organized by package path |
| `RuleTree` | `*TreeNode` | Rules organized by rule path; holds rule indices |
| `Graph` | `*Graph` | Rule dependency edges; `(u,v)` means `u` refers to virtual doc `v` |
| `TypeEnv` | `*TypeEnv` | Type information inferred by the type checker |
| `RewrittenVars` | `map[Var]Var` | Maps generated variable names back to original names |
| `Required` | `*Capabilities` | Capabilities actually required by the compiled modules |

**Compiler struct and its outputs:**

Title: Compiler Output Architecture
```mermaid
graph TD
    Compiler["ast.Compiler\nv1/ast/compile.go"]

    subgraph "Public Output Fields"
        Modules["Compiler.Modules\nmap[string]*Module"]
        ModuleTree["Compiler.ModuleTree\n*ModuleTreeNode"]
        RuleTree["Compiler.RuleTree\n*TreeNode\n(holds rule indices)"]
        Graph["Compiler.Graph\n*Graph\n(rule dependencies)"]
        TypeEnv["Compiler.TypeEnv\n*TypeEnv"]
        RewrittenVars["Compiler.RewrittenVars\nmap[Var]Var"]
        Required["Compiler.Required\n*Capabilities"]
        Errors["Compiler.Errors\nErrors"]
    end

    Compiler --> Modules
    Compiler --> ModuleTree
    Compiler --> RuleTree
    Compiler --> Graph
    Compiler --> TypeEnv
    Compiler --> RewrittenVars
    Compiler --> Required
    Compiler --> Errors
```

Sources: [v1/ast/compile.go:36-163](), [ast/compile.go:15-16]()

---

## Creating and Configuring a Compiler

Two `NewCompiler` functions exist in separate packages with different default Rego versions:

| Package | Entry Point | Default Rego Version |
|---------|------------|----------------------|
| `ast` (compatibility) | `NewCompiler()` [ast/compile.go:64-66]() | `RegoV0` |
| `v1/ast` | `NewCompiler()` [v1/ast/compile.go:416-479]() | `RegoV1` |

`ast.NewCompiler()` delegates to `v1.NewCompiler().WithDefaultRegoVersion(DefaultRegoVersion)` where `DefaultRegoVersion = RegoV0` in the `ast` package [ast/parser.go:16-16]().

### Configuration Methods

All `With*` and `Set*` methods return `*Compiler` for chaining. They invalidate any cached execution plan.

| Method | Description |
|--------|-------------|
| `SetErrorLimit(limit int)` | Max errors before aborting. Default: `CompileErrorLimitDefault = 10` [ast/compile.go:11-13]() |
| `WithCapabilities(c *Capabilities)` | Available built-in functions and language features |
| `WithStrict(strict bool)` | Enable additional strict-mode checks |
| `WithEnablePrintStatements(yes bool)` | If `false` (default), `print()` calls are erased at compile time |
| `WithModuleLoader(l ModuleLoader)` | Lazy module loader invoked during reference resolution [ast/compile.go:68-70]() |
| `WithMetrics(m metrics.Metrics)` | Collect per-stage timing metrics |
| `WithDebug(sink io.Writer)` | Emit internal debug information |
| `WithKeepModules(y bool)` | Retain pre-processed modules in `ParsedModules()` |
| `WithEvalMode(mode CompilerEvalMode)` | Controls index building (see [Evaluation Mode](#evaluation-mode-compilerevalmode)) [ast/compile.go:21-24]() |
| `WithDefaultRegoVersion(v RegoVersion)` | Rego version for modules without an explicit version |

Sources: [v1/ast/compile.go:481-620](), [ast/compile.go:63-66]()

---

## Compilation Pipeline

The compiler runs a fixed ordered sequence of stages defined in the `v1/ast` package. Each stage is identified by a `StageID` string constant.

### Stage Reference Table

| `StageID` Constant | Internal Method | Description |
|-------------------|----------------|-------------|
| `StageResolveRefs` | `resolveAllRefs` | Resolves all refs; invokes `ModuleLoader` if set |
| `StageCheckKeywordOverrides` | `checkKeywordOverrides` | Rejects variable names that shadow keywords |
| `StageSetModuleTree` | `setModuleTree` | Builds `Compiler.ModuleTree` [ast/compile.go:84-86]() |
| `StageSetRuleTree` | `setRuleTree` | Builds `Compiler.RuleTree` [ast/compile.go:88-90]() |
| `StageRewriteLocalVars` | `rewriteLocalVars` | Renames local vars; populates `RewrittenVars` |
| `StageSetGraph` | `setGraph` | Builds `Compiler.Graph` [ast/compile.go:98-99]() |
| `StageCheckSafetyRuleHeads` | `checkSafetyRuleHeads` | Ensures all head variables are bound by the rule body |
| `StageCheckSafetyRuleBodies` | `checkSafetyRuleBodies` | Ensures all body variables are safe (bound before use) |
| `StageCheckTypes` | `checkTypes` | Static type checking |
| `StageBuildRuleIndices` | `buildRuleIndices` | Builds index structures on `RuleTree` nodes |
| `StageBuildComprehensionIndices` | `buildComprehensionIndices` | Builds `comprehensionIndices` map on compiler |

Sources: [v1/ast/compile.go:179-257](), [v1/ast/compile.go:435-476]()

---

## Safety Checks

Two stages enforce variable safety. The helper functions `OutputVarsFromBody` and `OutputVarsFromExpr` [ast/compile.go:118-127]() compute which variables would be bound ("output") by evaluating a given body or expression.

`SafetyCheckVisitorParams` [ast/compile.go:75]() defines the AST visitor parameters used for collecting variables during safety checks. This is relied on by the copy propagation implementation in topdown.

Sources: [ast/compile.go:72-75](), [ast/compile.go:118-127]()

---

## Tree Structures and Indices

### Module Tree and Rule Tree
The `ModuleTree` is keyed by package path [ast/compile.go:84-86](). The `RuleTree` is keyed by rule path and populated using `NewRuleTree` [ast/compile.go:94-96]().

### Comprehension Index
`ComprehensionIndex` [ast/compile.go:77-82]() specifies how comprehension terms can be indexed, telling the evaluator what variables to use for indexing.

Title: AST Tree and Index Construction
```mermaid
graph TD
    "v1.ModuleTreeNode"["ModuleTreeNode\nast/compile.go"]
    "v1.TreeNode"["TreeNode (Rule Tree)\nast/compile.go"]
    "v1.ComprehensionIndex"["ComprehensionIndex\nast/compile.go"]
    "v1.Graph"["Graph (Dependency)\nast/compile.go"]

    "v1.NewRuleTree"["NewRuleTree()\nast/compile.go"]
    "v1.NewGraph"["NewGraph()\nast/compile.go"]

    "v1.ModuleTreeNode" --> "v1.NewRuleTree"
    "v1.NewRuleTree" --> "v1.TreeNode"
    "v1.TreeNode" --> "v1.ComprehensionIndex"
    "v1.NewGraph" --> "v1.Graph"
```

Sources: [ast/compile.go:82-105]()

---

## Evaluation Mode (`CompilerEvalMode`)

`CompilerEvalMode` [ast/compile.go:21-24]() allows toggling stages that are only needed for certain modes:

| Constant | Value | Effect |
|----------|-------|--------|
| `EvalModeTopdown` | `v1.EvalModeTopdown` | Default; builds rule and comprehension indices for topdown evaluation [ast/compile.go:26-29]() |
| `EvalModeIR` | `v1.EvalModeIR` | Skips index building stages; used for Intermediate Representation (WASM) [ast/compile.go:31-33]() |

Sources: [ast/compile.go:21-34]()

---

## Bundle Compilation

The `compile` package implements bundle-specific compilation and linking. The `compile.Compiler` [compile/compile.go:32-32]() supports different targets:

| Target | Description |
|--------|-------------|
| `TargetRego` | Default; emits rewritten Rego source [compile/compile.go:14-17]() |
| `TargetWasm` | Compiles policy into a WASM module [compile/compile.go:19-21]() |
| `TargetPlan` | Compiles policy into an imperative query plan [compile/compile.go:23-26]() |

`compile.New()` initializes a bundle compiler with `ast.DefaultRegoVersion` [compile/compile.go:35-37]().

Sources: [compile/compile.go:13-37]()

---

## Ad-hoc Query Compilation

`QueryCompiler` [ast/compile.go:55-55]() defines the interface for compiling ad-hoc queries. These queries can be run in a `QueryContext` [ast/compile.go:43-47](), which provides package and import context.

| Entity | Purpose |
|--------|---------|
| `QueryContext` | Contextual info (package/imports) for ad-hoc queries [ast/compile.go:43-47]() |
| `QueryCompilerStage` | Interface for stages in the query compiler [ast/compile.go:57-58]() |
| `NewQueryContext()` | Returns a new `QueryContext` [ast/compile.go:50-52]() |

Sources: [ast/compile.go:43-61]()

---

# Page: Code Formatting

# Code Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/fmt.go](cmd/fmt.go)
- [cmd/fmt_test.go](cmd/fmt_test.go)
- [format/format.go](format/format.go)
- [format/format_test.go](format/format_test.go)
- [v1/ast/interning.go](v1/ast/interning.go)
- [v1/ast/term.go](v1/ast/term.go)
- [v1/ast/term_bench_test.go](v1/ast/term_bench_test.go)
- [v1/ast/term_test.go](v1/ast/term_test.go)
- [v1/format/format.go](v1/format/format.go)
- [v1/format/format_test.go](v1/format/format_test.go)
- [v1/format/testdata/bench.rego](v1/format/testdata/bench.rego)
- [v1/format/testfiles/v1/test_future_kw_import.rego](v1/format/testfiles/v1/test_future_kw_import.rego)
- [v1/format/testfiles/v1/test_future_kw_import.rego.formatted](v1/format/testfiles/v1/test_future_kw_import.rego.formatted)
- [v1/format/testfiles/v1/test_issue_7565.rego](v1/format/testfiles/v1/test_issue_7565.rego)
- [v1/format/testfiles/v1/test_issue_7565.rego.formatted](v1/format/testfiles/v1/test_issue_7565.rego.formatted)
- [v1/format/testfiles/v1/test_issue_nested_comment.rego](v1/format/testfiles/v1/test_issue_nested_comment.rego)
- [v1/format/testfiles/v1/test_issue_nested_comment.rego.formatted](v1/format/testfiles/v1/test_issue_nested_comment.rego.formatted)
- [v1/format/testfiles/v1/test_rego_v1.rego](v1/format/testfiles/v1/test_rego_v1.rego)
- [v1/format/testfiles/v1/test_rego_v1.rego.formatted](v1/format/testfiles/v1/test_rego_v1.rego.formatted)
- [v1/storage/internal/ptr/ptr.go](v1/storage/internal/ptr/ptr.go)
- [v1/storage/internal/ptr/ptr_bench_test.go](v1/storage/internal/ptr/ptr_bench_test.go)

</details>



## Purpose and Scope

Code formatting in OPA provides automatic standardization of Rego policy code. The formatting system parses Rego source code, constructs an AST representation, and outputs canonically formatted code according to OPA's style conventions. This ensures consistency across policy codebases and simplifies code review processes.

The formatter is implemented in the `format` package, with the core logic residing in `v1/format` to support both legacy and modern Rego syntax. It provides entry points for formatting raw source bytes or existing AST structures.

---

## Format Package Overview

The `format` package provides the primary API for formatting Rego source files. It acts as a wrapper around the `v1/format` implementation, providing sensible defaults for Rego versions.

### Core Formatting Entry Points

The package provides several functions to handle different input types and requirements:

| Function | Input Type | Description |
| :--- | :--- | :--- |
| `Source(filename string, src []byte)` | `[]byte` | Formats a complete Rego module using default options. [format/format.go:20-27]() |
| `SourceWithOpts(filename string, src []byte, opts Opts)` | `[]byte` | Formats source bytes with specific `RegoVersion` and `ParserOptions`. [format/format.go:29-41]() |
| `Ast(x any)` | `any` (AST node) | Formats an individual AST element (Module, Rule, Expr, etc.). [format/format.go:66-70]() |
| `AstWithOpts(x any, opts Opts)` | `any` (AST node) | Formats an AST element with specific version options. [format/format.go:72-78]() |

### Data Flow Architecture

The following diagram illustrates how source text is transformed into formatted output:

```mermaid
graph TD
    subgraph "Input Space"
        Src["Source Bytes ([]byte)"]
        Filename["Filename (string)"]
        Opts["format.Opts"]
    end

    subgraph "Processing Space (format/format.go)"
        SWithOpts["SourceWithOpts()"]
        AWithOpts["AstWithOpts()"]
    end

    subgraph "Parser Space (v1/ast)"
        Parse["ast.ParseModuleWithOpts()"]
        CheckV1["ast.CheckRegoV1WithOptions()"]
    end

    subgraph "V1 Formatter (v1/format/format.go)"
        V1Source["v1.SourceWithOpts()"]
        V1Ast["v1.AstWithOpts()"]
        Serializer["AST Serializer / Pretty Printer"]
    end

    Src --> SWithOpts
    Filename --> SWithOpts
    Opts --> SWithOpts

    SWithOpts --> V1Source
    V1Source --> Parse
    Parse --> CheckV1
    CheckV1 --> V1Ast
    V1Ast --> Serializer
    Serializer --> Out["Formatted Bytes ([]byte)"]

    AWithOpts --> V1Ast
```

**Sources:** [format/format.go:29-41](), [v1/format/format.go:73-115]()

---

## Formatting Options (`Opts`)

The `format.Opts` struct (aliased from `v1.Opts`) controls the behavior of the formatter, particularly regarding version compatibility and AST preservation.

| Field | Type | Description |
| :--- | :--- | :--- |
| `RegoVersion` | `ast.RegoVersion` | The target version for the output (e.g., `RegoV0`, `RegoV1`). [v1/format/format.go:42]() |
| `ParserOptions` | `*ast.ParserOptions` | Options used during the initial parse of the source. [v1/format/format.go:45]() |
| `IgnoreLocations` | `bool` | If true, the formatter ignores original source positions (useful for partial eval results). [v1/format/format.go:39]() |
| `DropV0Imports` | `bool` | If true, removes redundant `rego.v1` or `future.keywords` imports when targeting V1. [v1/format/format.go:49]() |
| `SkipDefensiveCopying` | `bool` | Optimization to avoid deep-copying the AST if mutations are acceptable. [v1/format/format.go:54]() |

**Sources:** [format/format.go:15](), [v1/format/format.go:34-57]()

---

## Rego Version Handling

The formatter is central to OPA's transition from Rego v0 to v1. It can "upgrade" code by parsing it as v0 and outputting it as v1.

### Version Conversion Logic

When `SourceWithOpts` is called with `RegoVersion: ast.RegoV1`, the formatter performs additional checks:
1. It parses the module using the provided `ParserOptions`. [v1/format/format.go:92]()
2. If the target is `RegoV1` or `RegoV0CompatV1`, it runs `ast.CheckRegoV1WithOptions` to ensure the code is compatible with v1 semantics (e.g., checking for reserved keywords). [v1/format/format.go:97-107]()
3. During serialization, it applies v1-specific syntax, such as adding the `if` keyword to rules. [v1/format/format.go:197-201]()

### Formatting Logic Diagram

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        v0["Rego v0 (Legacy)"]
        v1["Rego v1 (Modern)"]
        fmt["Standard Format"]
    end

    subgraph "Code Entity Space"
        AV0["ast.RegoV0"]
        AV1["ast.RegoV1"]
        AV0C1["ast.RegoV0CompatV1"]
        FmtOpts["format.fmtOpts"]
    end

    v0 -.-> AV0
    v1 -.-> AV1
    fmt -.-> FmtOpts

    AV0 --> FmtOpts
    AV1 --> FmtOpts
    AV0C1 --> FmtOpts

    FmtOpts -->|"ifs: true"| RuleHead["ast.RuleHead Serializer"]
    FmtOpts -->|"contains: true"| SetRule["Partial Set Serializer"]
```

**Sources:** [v1/format/format.go:143-168](), [v1/format/format.go:197-201]()

---

## CLI Integration: `opa fmt`

The `opa fmt` command provides the user-facing interface for the formatter. It supports file overwriting, diff generation, and batch processing of directories.

### Command Parameters

The `fmtCommandParams` struct maps CLI flags to formatting logic:
- `--overwrite` (`-w`): Overwrites the source file. [cmd/fmt.go:179-189]()
- `--diff` (`-d`): Displays a diff between original and formatted code. [cmd/fmt.go:166-177]()
- `--list` (`-l`): Lists files that would be changed. [cmd/fmt.go:155-164]()
- `--rego-v1`: Forces formatting for Rego v1. [cmd/fmt.go:51-53]()

### CLI Processing Flow

```mermaid
sequenceDiagram
    participant CLI as opa fmt CLI
    participant Walk as filepath.Walk
    participant Fmt as format.SourceWithOpts
    participant Diff as diffmatchpatch

    CLI->>Walk: Scan directories/files
    Walk->>CLI: process file.rego
    CLI->>Fmt: Call with params.regoVersion()
    Fmt-->>CLI: Formatted Bytes
    alt --diff flag set
        CLI->>Diff: Generate Diff String
        Diff-->>CLI: Text Diff
    else --overwrite flag set
        CLI->>CLI: Write to file
    end
```

**Sources:** [cmd/fmt.go:64-97](), [cmd/fmt.go:117-137]()

---

## Implementation Details

### AST Mutation and Copying
By default, `AstWithOpts` performs a deep copy of the input AST using `ast.Copy(x)` to prevent side effects, as formatting may involve "sugarizing" certain expressions (like converting `internal.member_2` calls to `in` operators). This can be disabled via `SkipDefensiveCopying`. [v1/format/format.go:178-184]()

### Handling Missing Locations
If AST nodes are provided without source location information (common during programmatic AST construction or partial evaluation), the formatter uses a `defaultLocationFile` (`__format_default__`) to ensure the serialization logic doesn't crash. [v1/format/format.go:26-27](), [format/format.go:63-65]()

### Arity Checks
The formatter includes `ArityFormatMismatchError` to catch incorrect argument counts for built-in functions during the formatting phase, before the full compiler runs. [format/format.go:81-86]()

**Sources:** [format/format.go:72-78](), [v1/format/format.go:188-192]()

---

## Summary of Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `SourceWithOpts` | [format/format.go:29]() | Main entry point for formatting source strings. |
| `AstWithOpts` | [v1/format/format.go:178]() | Core logic for serializing AST nodes to bytes. |
| `formatFile` | [cmd/fmt.go:99]() | CLI helper for processing individual files and handling diffs/overwrites. |
| `regoVersion` | [cmd/fmt.go:49]() | Resolves the target `ast.RegoVersion` from CLI flags. |

**Sources:** [format/format.go:1-87](), [cmd/fmt.go:1-250](), [v1/format/format.go:1-228]()

---

# Page: Type System and Static Analysis

# Type System and Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/unify.go](ast/unify.go)
- [dependencies/deps.go](dependencies/deps.go)
- [dependencies/doc.go](dependencies/doc.go)
- [v1/ast/check.go](v1/ast/check.go)
- [v1/ast/check_test.go](v1/ast/check_test.go)
- [v1/ast/env.go](v1/ast/env.go)
- [v1/ast/rego_v1.go](v1/ast/rego_v1.go)
- [v1/ast/strings.go](v1/ast/strings.go)
- [v1/ast/transform.go](v1/ast/transform.go)
- [v1/profiler/profiler.go](v1/profiler/profiler.go)
- [v1/profiler/profiler_test.go](v1/profiler/profiler_test.go)
- [v1/topdown/print.go](v1/topdown/print.go)
- [v1/topdown/template_string.go](v1/topdown/template_string.go)
- [v1/topdown/template_string_test.go](v1/topdown/template_string_test.go)
- [v1/types/types.go](v1/types/types.go)
- [v1/types/types_test.go](v1/types/types_test.go)

</details>



This page documents the static type system used to analyze Rego policies at compile time: the `types` package type hierarchy, the `TypeEnv` type environment, the type-checking compiler stage, and the error detail types that describe type failures. It also covers the `opa deps` command for dependency analysis.

For the compilation pipeline that runs type checking as a stage, see [Compilation Process](#2.4). For the built-in function registry that uses these types in its signatures, see [Built-in Functions](#3.3). For the `opa check` CLI command that surfaces type errors to users, see [Check Command (check)](#5.4).

---

## The `types` Package

The `types` package ([v1/types/types.go:7-8]()) declares the Go type hierarchy used to describe Rego value types. Every type in the system implements the `Type` interface ([v1/types/types.go:45-49]()).

The concrete types and their constructors are:

| Type | Constructor | Description |
|---|---|---|
| `Null` | `NewNull()` | The JSON null type ([v1/types/types.go:62-67]()) |
| `Boolean` | `NewBoolean()` | Boolean (`true`/`false`) ([v1/types/types.go:131-136]()) |
| `Number` | `NewNumber()` | Numeric value (JSON number) ([v1/types/types.go:169-175]()) |
| `String` | `NewString()` | String value ([v1/types/types.go:151-156]()) |
| `Array` | `NewArray(static []Type, dynamic Type)` | Array with optional per-index static types and a fallback dynamic element type ([v1/types/types.go:189-201]()) |
| `Set` | `NewSet(of Type)` | Set whose elements are all of type `of` ([v1/types/types.go:260-269]()) |
| `Object` | `NewObject(static []*StaticProperty, dynamic *DynamicProperty)` | Object with known keys (`StaticProperty`) and/or unknown keys (`DynamicProperty`) ([v1/types/types.go:323-333]()) |
| `Any` | `NewAny(of ...Type)` | Union type; with no arguments represents the top type (all values) ([v1/types/types.go:474-482]()) |
| `Function` | `NewFunction(args []Type, result Type)` | Function signature ([v1/types/types.go:550-557]()) |
| `NamedType` | `Named(name string, t Type)` | Named alias used for built-in function argument documentation ([v1/types/types.go:71-108]()) |

Convenience singleton instances `types.B`, `types.N`, `types.S`, and `types.A` hold pre-constructed `Boolean`, `Number`, `String`, and `Any` values respectively ([v1/types/types.go:20-34]()).

**Type System Hierarchy**

```mermaid
classDiagram
    class Type {
        <<interface>>
        +String() string
        +typeMarker() string
    }
    class Null
    class Boolean
    class Number
    class String
    class Array {
        "static []Type"
        "dynamic Type"
    }
    class Set {
        "of Type"
    }
    class Object {
        "static []*StaticProperty"
        "dynamic *DynamicProperty"
    }
    class Any {
        "of []Type"
    }
    class Function {
        "args []Type"
        "result Type"
        "variadic bool"
    }
    class NamedType {
        "name string"
        "descr string"
        "typ Type"
    }
    class StaticProperty {
        "key any"
        "value Type"
    }
    class DynamicProperty {
        "key Type"
        "value Type"
    }

    Type <|-- "Null"
    Type <|-- "Boolean"
    Type <|-- "Number"
    Type <|-- "String"
    Type <|-- "Array"
    Type <|-- "Set"
    Type <|-- "Object"
    Type <|-- "Any"
    Type <|-- "Function"
    Type <|-- "NamedType"
    "Object" --> "StaticProperty"
    "Object" --> "DynamicProperty"
```

Sources: [v1/types/types.go:45-557]()

---

## TypeEnv

`TypeEnv` ([v1/ast/env.go:16-20]()) is the type environment maintained during static analysis. It maps references and variables to their inferred or declared types using a `typeTreeNode` structure ([v1/ast/env.go:238-242]()).

The environment supports nested scoping through the `next` field ([v1/ast/env.go:18]()), allowing for shadowing and closure analysis. Key methods include:
* `GetByValue(v Value)`: Resolves the type of a Rego value, handling scalars, composites, and comprehensions ([v1/ast/env.go:47-147]()).
* `GetByRef(ref Ref)`: Traverses the `typeTreeNode` tree to resolve the type of a reference ([v1/ast/env.go:150-157]()).

**Type Resolution Data Flow**

```mermaid
flowchart LR
    subgraph "v1/ast/env.go"
        TypeEnv["TypeEnv"]
        TreeNode["typeTreeNode"]
    end
    subgraph "v1/types"
        TypeI["Type interface"]
    end
    subgraph "v1/ast/check.go"
        TC["typeChecker"]
    end
    TC -->|"CheckBody"| TypeEnv
    TypeEnv -->|"tree"| TreeNode
    TreeNode -->|"Value()"| TypeI
    TypeEnv -->|"GetByRef"| TypeI
```

Sources: [v1/ast/env.go:15-242](), [v1/ast/check.go:118-121]()

---

## Static Type Checking in the Compiler

Type checking is implemented via the `typeChecker` struct ([v1/ast/check.go:22-32]()). It accumulates errors so a single run can report multiple issues ([v1/ast/check.go:19-21]()).

### Key Functions
* `CheckBody`: Runs type checking on a Rego body and returns a `TypeEnv` if successful. It uses a `refChecker` and `GenericVisitor` to traverse expressions ([v1/ast/check.go:118-153]()).
* `CheckTypes`: Checks a set of rules, often sorted by dependency ([v1/ast/check.go:158-165]()).
* `checkClosures`: Handles nested scopes for array, set, and object comprehensions by creating a copy of the type checker ([v1/ast/check.go:167-193]()).

**Type Checking Process**

```mermaid
flowchart TD
    subgraph "v1/ast/check.go"
        TC["typeChecker"]
        CheckBody["CheckBody()"]
        CheckExpr["checkExpr()"]
        RefChecker["refChecker"]
    end
    subgraph "v1/ast/env.go"
        TE["TypeEnv"]
    end
    
    CheckBody -->|"1. NewEnv"| TE
    CheckBody -->|"2. Visit Refs"| RefChecker
    CheckBody -->|"3. checkExpr"| CheckExpr
    CheckExpr -->|"Unify Types"| TE
    CheckExpr -->|"Report Errors"| TC
```

Sources: [v1/ast/check.go:22-193]()

---

## Type Error Detail Types

When the type checker detects a mismatch, it produces structured error details to provide actionable feedback.

### `UnificationErrDetail`
Describes a type mismatch during unification (e.g., `x = 1; x = "foo"`). It contains the `have` (actual) and `want` (expected) types.

### `RefErrInvalidDetail`
Occurs when a reference is invalid for the underlying type, such as indexing an object with a non-existent key when the schema is known.

### `RefErrUnsupportedDetail`
Occurs when an operation is performed on a type that does not support it, such as attempting to index into a boolean value.

Sources: [v1/ast/check.go:135-152]()

---

## Dependency Analysis

Dependency analysis determines which documents (base or virtual) a Rego element depends on. This is used by the `opa deps` CLI command.

The `dependencies` package provides several analysis functions:
* `All(x any)`: Returns all `ast.Ref` dependencies ([dependencies/deps.go:13-15]()).
* `Minimal(x any)`: Returns dependencies, collapsing them to the shortest prefix (e.g., `data.x` instead of `data.x.y`) ([dependencies/deps.go:23-25]()).
* `Base(compiler, x)`: Identifies constant base document dependencies, truncated at dynamic segments ([dependencies/deps.go:31-33]()).
* `Virtual(compiler, x)`: Identifies virtual document (rule) dependencies ([dependencies/deps.go:40-42]()).

**Dependency Analysis Logic**

```mermaid
flowchart TD
    subgraph "dependencies/deps.go"
        DepsAll["All()"]
        DepsBase["Base()"]
        DepsVirtual["Virtual()"]
    end
    subgraph "v1/ast/compiler.go"
        Comp["ast.Compiler"]
    end

    DepsBase -->|"inspects"| Comp
    DepsVirtual -->|"inspects"| Comp
    DepsAll -->|"traverses"| AST["AST Node"]
```

Sources: [dependencies/deps.go:7-42]()

---

## Summary: Key Code Entities

| Entity | File Path | Role |
|---|---|---|
| `Type` | `v1/types/types.go` | Interface for all Rego types |
| `TypeEnv` | `v1/ast/env.go` | Storage for inferred types during analysis |
| `typeChecker` | `v1/ast/check.go` | Core logic for verifying type safety |
| `Unify` | `ast/unify.go` | Calculates unified variables between terms |
| `dependencies` | `dependencies/deps.go` | API for static dependency tracking |

Sources: [v1/types/types.go:45](), [v1/ast/env.go:16](), [v1/ast/check.go:22](), [ast/unify.go:12](), [dependencies/deps.go:5]()

---

# Page: Capabilities System

# Capabilities System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [ast/builtins.go](ast/builtins.go)
- [ast/capabilities.go](ast/capabilities.go)
- [build/release-patcher-Dockerfile](build/release-patcher-Dockerfile)
- [builtin_metadata.json](builtin_metadata.json)
- [bundle/file.go](bundle/file.go)
- [bundle/filefs.go](bundle/filefs.go)
- [capabilities.json](capabilities.json)
- [capabilities/capabilities.go](capabilities/capabilities.go)
- [capabilities/v0.66.0.json](capabilities/v0.66.0.json)
- [capabilities/v0.68.0.json](capabilities/v0.68.0.json)
- [capabilities/v0.69.0.json](capabilities/v0.69.0.json)
- [capabilities/v0.70.0.json](capabilities/v0.70.0.json)
- [capabilities/v1.11.0.json](capabilities/v1.11.0.json)
- [capabilities/v1.12.0.json](capabilities/v1.12.0.json)
- [capabilities/v1.13.0.json](capabilities/v1.13.0.json)
- [capabilities/v1.14.0.json](capabilities/v1.14.0.json)
- [capabilities/v1.15.0.json](capabilities/v1.15.0.json)
- [capabilities/v1.7.0.json](capabilities/v1.7.0.json)
- [capabilities/v1.9.0.json](capabilities/v1.9.0.json)
- [cmd/capabilities_test.go](cmd/capabilities_test.go)
- [internal/cmd/genopacapabilities/main.go](internal/cmd/genopacapabilities/main.go)
- [internal/cmd/genversionindex/main.go](internal/cmd/genversionindex/main.go)
- [internal/semver/semver.go](internal/semver/semver.go)
- [internal/semver/semver_test.go](internal/semver/semver_test.go)
- [v1/ast/capabilities.go](v1/ast/capabilities.go)
- [v1/ast/version_index.json](v1/ast/version_index.json)
- [v1/bundle/filefs.go](v1/bundle/filefs.go)
- [v1/bundle/filefs_test.go](v1/bundle/filefs_test.go)
- [v1/capabilities/capabilities.go](v1/capabilities/capabilities.go)
- [v1/capabilities/capabilities_test.go](v1/capabilities/capabilities_test.go)
- [v1/topdown/http_fixup.go](v1/topdown/http_fixup.go)
- [v1/topdown/http_fixup_darwin.go](v1/topdown/http_fixup_darwin.go)
- [v1/topdown/semver.go](v1/topdown/semver.go)
- [v1/version/version.go](v1/version/version.go)
- [version/version.go](version/version.go)

</details>



The Capabilities System defines what built-in functions, language features, and WASM ABI versions are available for a given OPA release. It is used by the compiler, type checker, and CLI tools to validate that policies only use features present in a specified target version of OPA. This page covers the data structures, JSON format, versioned file artifacts, code generation pipeline, and the public API for loading and querying capabilities.

For information on how capabilities interact with the compilation pipeline, see [Compilation Process](#2.4). For how the `opa check` and `opa build` commands use capabilities files as flags, see [Check Command (check)](#5.4) and [Build Command (build)](#5.3).

---

## Purpose

The capabilities system answers two questions:

1. **What does the current OPA binary support?** — answered by `CapabilitiesForThisVersion()`.
2. **What did a specific past version of OPA support?** — answered by `LoadCapabilitiesVersion(version)` using versioned snapshot files in the `capabilities/` directory.

This allows policy authors and tool integrators to check whether a policy compiled or evaluated against a specific OPA version will succeed.

Sources: [ast/capabilities.go:35-58](), [v1/ast/capabilities.go:130-211]()

---

## Core Data Structures

The primary types are defined in the `v1/ast` package. The `ast` package re-exports them as type aliases.

### `Capabilities`

The `Capabilities` struct describes everything supported by a particular OPA version:

| Field | Description |
|---|---|
| `Builtins` | Slice of `*Builtin` describing all available built-in functions |
| `FutureKeywords` | List of keyword strings that can be unlocked with `import future.keywords` |
| `WasmABIVersions` | Slice of `WasmABIVersion` indicating supported WASM ABI versions |
| `Features` | List of supported language feature strings (e.g., `rego_v1`) |
| `AllowNet` | Optional list of hostnames/IPs OPA is allowed to connect to for schema fetching |

Defined in [v1/ast/capabilities.go:84-101](); aliased in [ast/capabilities.go:29-29]().

### `WasmABIVersion`

```go
type WasmABIVersion struct {
    Version int `json:"version"`
    Minor   int `json:"minor_version"`
}
```

`Minor` is used to indicate backwards-compatible changes within a major version.

Defined in [v1/ast/capabilities.go:105-108](); aliased in [ast/capabilities.go:33-33]().

### `VersionIndex`

An index mapping built-in function names, language features, and keywords to the version number where they were first introduced.

```go
type VersionIndex struct {
	Builtins map[string]semver.Version `json:"builtins"`
	Features map[string]semver.Version `json:"features"`
	Keywords map[string]semver.Version `json:"keywords"`
}
```

Defined in [v1/ast/capabilities.go:28-32](); aliased in [ast/capabilities.go:16-16]().

### Named Feature Constants

These constants identify named language features tracked in `Capabilities.Features`. They are used by the compiler to check cross-version compatibility.

| Constant | Value | Purpose |
|---|---|---|
| `FeatureRefHeads` | `rule_head_refs` | Policies using ref-head rules (e.g., `a.b.c { ... }`) |
| `FeatureRefHeadStringPrefixes` | `rule_head_ref_string_prefixes` | Ref heads starting with string components |
| `FeatureRegoV1` | `rego_v1` | Full Rego v1 semantics |
| `FeatureRegoV1Import` | `rego_v1_import` | Support for `import rego.v1` |
| `FeatureTemplateStrings` | `template_strings` | Support for backtick template strings |

Sources: [v1/ast/capabilities.go:56-61](), [ast/capabilities.go:22-25]()

---

## Capabilities JSON Format

The `capabilities.json` file at the project root represents the capabilities for the current OPA build. Each versioned snapshot (e.g., `capabilities/v1.14.0.json`) follows the same schema.

**Top-level keys:**

| Key | Type | Description |
|---|---|---|
| `builtins` | array | All built-in function declarations |
| `future_keywords` | array of strings | Keywords available via `import future.keywords` |
| `wasm_abi_versions` | array | `{ "version": int, "minor_version": int }` objects |
| `features` | array of strings | List of supported feature identifiers |

**Per-builtin object shape:**

| Key | Required | Description |
|---|---|---|
| `name` | yes | Fully-qualified builtin name (e.g., `"array.concat"`) |
| `decl` | yes | Function type declaration (args and result) |
| `deprecated` | no | Boolean flag; present only if deprecated |
| `infix` | no | Infix operator string (e.g., `":="` for `assign`) |

**Example builtin entry (from `capabilities.json`):**

```json
{
  "name": "array.flatten",
  "decl": {
    "args": [ { "dynamic": { "type": "any" }, "type": "array" } ],
    "result": { "dynamic": { "type": "any" }, "type": "array" },
    "type": "function"
  }
}
```

Sources: [capabilities.json:1-137](), [v1/ast/capabilities.go:84-101]()

---

## File Artifacts and Generation

Several files are generated to maintain the capabilities system. These are produced by `go generate` using tools in `internal/cmd`.

**Diagram: Capabilities Generation Data Flow**

```mermaid
flowchart TD
    subgraph "Internal Command Space"
        GOC["genopacapabilities"]
        GVI["genversionindex"]
    end

    subgraph "Registry Space"
        BREG["ast.Builtins Registry"]
        WABI["capabilities.ABIVersions()"]
    end

    subgraph "File Space"
        CAPJ["capabilities.json"]
        VINDEX["v1/ast/version_index.json"]
        BMETA["builtin_metadata.json"]
    end

    BREG --> GOC
    WABI --> GOC
    GOC --> CAPJ
    
    BMETA --> GVI
    GVI --> VINDEX
```

| Artifact | Purpose | Source |
|---|---|---|
| `capabilities.json` | The default capabilities for the current build. | [capabilities.json:1-5]() |
| `builtin_metadata.json` | Detailed metadata (categories, version history) for documentation and index generation. | [builtin_metadata.json:1-10]() |
| `v1/ast/version_index.json` | Embedded JSON used to populate `VersionIndex` at runtime. | [v1/ast/version_index.json:1-10]() |

Sources: [Makefile:95-100](), [v1/ast/capabilities.go:34-40](), [ast/capabilities.go:13-16]()

---

## Public API

All public-facing capability functions are exposed from the `ast` package as thin delegating wrappers to the `v1` implementation.

**Diagram: Code Entity Association**

```mermaid
flowchart LR
    subgraph "Natural Language: API Call"
        L1["Get capabilities for current OPA"]
        L2["Load specific OPA version caps"]
        L3["Load from external file"]
    end

    subgraph "Code Entity Space: ast package"
        F1["ast.CapabilitiesForThisVersion()"]
        F2["ast.LoadCapabilitiesVersion(version)"]
        F3["ast.LoadCapabilitiesFile(path)"]
    end

    subgraph "Code Entity Space: v1/ast package"
        V1F1["v1/ast.CapabilitiesForThisVersion()"]
        V1F2["v1/ast.LoadCapabilitiesVersion()"]
        V1F3["v1/ast.LoadCapabilitiesJSON()"]
    end

    L1 --> F1 --> V1F1
    L2 --> F2 --> V1F2
    L3 --> F3 --> V1F3
```

### Function Descriptions

| Function | Returns | Description |
|---|---|---|
| `CapabilitiesForThisVersion()` | `*Capabilities` | Returns capabilities of the running OPA binary. It respects the `DefaultRegoVersion`. |
| `LoadCapabilitiesVersion(version)` | `(*Capabilities, error)` | Loads capabilities for a past OPA version (e.g., "v0.68.0") from embedded files. |
| `LoadCapabilitiesFile(path)` | `(*Capabilities, error)` | Loads a JSON capabilities file from the filesystem. |
| `LoadCapabilitiesJSON(reader)` | `(*Capabilities, error)` | Decodes capabilities from an `io.Reader`. |

Sources: [ast/capabilities.go:35-58](), [v1/ast/capabilities.go:130-221]()

---

## Version Indexing and Feature Tracking

The `VersionIndex` is a pre-computed map embedded in the OPA binary via `v1/ast/version_index.json`. It allows the compiler to determine if a specific built-in or feature was available in a target version of OPA.

**Implementation Detail:**
The index is unmarshaled on demand using `sync.OnceValue` to minimize startup cost.

```go
var minVersionIndexOnce = sync.OnceValue(func() VersionIndex {
	var vi VersionIndex
	if err := json.Unmarshal(versionIndexBs, &vi); err != nil {
		panic(err)
	}
	return vi
})
```

### `builtin_metadata.json` Structure
This file contains the "truth" for the versioning system, mapping built-ins to categories and their availability history.

```json
{
  "_categories": {
    "aggregates": ["count", "max", "min", "product", "sort", "sum"]
  },
  "abs": {
    "args": [{ "description": "...", "name": "x", "type": "number" }],
    "available": ["v0.17.0", "v0.17.1", ...]
  }
}
```

Sources: [v1/ast/capabilities.go:44-50](), [v1/ast/version_index.json:1-10](), [builtin_metadata.json:1-20]()

---

## Capabilities and Rego Versions

The capabilities returned by `CapabilitiesForThisVersion()` vary depending on whether the OPA instance is configured for `RegoV0` or `RegoV1`.

1. **RegoV0/RegoV0CompatV1**: Includes `future_keywords` (except `not`) and features like `rule_head_refs`.
2. **RegoV1 (Default)**: Includes the `rego_v1` feature and a different set of `future_keywords`.

The logic for this selection resides in the `switch co.regoVersion` block within the `v1/ast` package.

Sources: [v1/ast/capabilities.go:147-177](), [ast/capabilities.go:36-38]()

---

# Page: Policy Evaluation

# Policy Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rego/rego.go](rego/rego.go)
- [rego/rego_test.go](rego/rego_test.go)
- [topdown/builtins.go](topdown/builtins.go)
- [topdown/cache/cache.go](topdown/cache/cache.go)
- [topdown/copypropagation/copypropagation.go](topdown/copypropagation/copypropagation.go)
- [topdown/http.go](topdown/http.go)
- [topdown/query.go](topdown/query.go)
- [topdown/trace.go](topdown/trace.go)
- [v1/rego/rego.go](v1/rego/rego.go)
- [v1/rego/rego_bench_test.go](v1/rego/rego_bench_test.go)
- [v1/rego/rego_test.go](v1/rego/rego_test.go)
- [v1/server/authorizer/authorizer_test.go](v1/server/authorizer/authorizer_test.go)
- [v1/server/types/types.go](v1/server/types/types.go)
- [v1/topdown/copypropagation/copypropagation.go](v1/topdown/copypropagation/copypropagation.go)
- [v1/topdown/eval.go](v1/topdown/eval.go)
- [v1/topdown/eval_bench_test.go](v1/topdown/eval_bench_test.go)
- [v1/topdown/query.go](v1/topdown/query.go)
- [v1/topdown/save.go](v1/topdown/save.go)
- [v1/topdown/topdown_bench_test.go](v1/topdown/topdown_bench_test.go)
- [v1/topdown/topdown_partial_test.go](v1/topdown/topdown_partial_test.go)
- [v1/topdown/topdown_test.go](v1/topdown/topdown_test.go)
- [v1/topdown/trace_test.go](v1/topdown/trace_test.go)

</details>



This page provides an overview of OPA's policy evaluation system: how compiled Rego policies are executed against input and data to produce results. It covers the high-level `rego` API, the `topdown` evaluator, the built-in function system, partial evaluation, and query tracing.

For details on how policies are parsed and compiled before evaluation, see the [Core Language System](#2) and [Compilation Process](#2.4) pages. For the server-side REST endpoints that invoke evaluation, see [REST API](#4.4).

---

## Evaluation Pipeline

When OPA evaluates a policy, it moves data through a pipeline: raw configuration and policy strings are parsed, compiled, and handed off to the topdown evaluator, which resolves the query against the data store and returns a `ResultSet`.

**Evaluation Pipeline: rego API to ResultSet**

```mermaid
flowchart TD
    opts["rego.New(v1.Rego)"] --> regoObj["rego.Rego"]
    regoObj --> pfe["rego.PrepareForEval(ctx)\n→ rego.PreparedEvalQuery"]
    regoObj --> pfpe["rego.PrepareForPartialEval(ctx)\n→ rego.PreparedPartialQuery"]
    pfe --> eval["rego.PreparedEvalQuery.Eval(ctx, ...rego.EvalOption)"]
    pfpe --> peval["rego.PreparedPartialQuery.PartialEval(ctx, ...rego.EvalOption)"]
    eval --> rs["rego.ResultSet\n([]rego.Result)"]
    peval --> pq["rego.PartialQueries\n(Queries + Support)"]
    rs --> result["rego.Result\n  rego.Vars (Bindings)\n  []rego.ExpressionValue"]
    pq --> residual["Residual Rego queries\nfor downstream evaluation"]
```

Sources: [rego/rego.go:1-193](), [v1/rego/rego.go:50-128]()

At the core, the topdown evaluator resolves queries by working top-down through rule bodies, unifying variables with values from the `data` document, the `input` document, and built-in function results.

---

## The `rego` Package: High-Level API

The `rego` package ([rego/rego.go]()) is the primary API for embedding policy evaluation into Go programs. It provides a simplified wrapper around the underlying `v1/rego` implementation.

### Construction and Preparation

The `Rego` object is constructed by `New()` with functional options and then prepared for one of two evaluation modes:

| Method | Returns | Use case |
|---|---|---|
| `PrepareForEval(ctx)` | `PreparedEvalQuery` | Full evaluation with known inputs |
| `PrepareForPartialEval(ctx)` | `PreparedPartialQuery` | Partial evaluation with unknown inputs |

`PreparedEvalQuery` and `PreparedPartialQuery` cache compiled state so that repeated evaluations against changing inputs avoid re-compiling policies.

### Configuration Options

Options are passed to `rego.New()` as functional arguments. Key categories include policy sources (e.g., `rego.Module`, `rego.Load`), data sources (`rego.Input`, `rego.Store`), and diagnostic tools (`rego.Metrics`, `rego.Instrument`).

Sources: [rego/rego.go:192-200](), [v1/rego/rego.go:197-225]()

### Evaluation Options (`EvalOption`)

At evaluation time, `PreparedEvalQuery.Eval()` accepts `EvalOption` arguments that override certain options without rebuilding the prepared query:

| EvalOption | Purpose | File Reference |
|---|---|---|
| `EvalInput` | Set the input document | [rego/rego.go:46-48]() |
| `EvalMetrics` | Collect timing and counter metrics | [rego/rego.go:55-58]() |
| `EvalTransaction` | Specify storage transaction | [rego/rego.go:60-63]() |
| `EvalQueryTracer` | Attach a query tracer | [rego/rego.go:77-80]() |
| `EvalTime` | Override wall clock time for `time.now_ns()` | [rego/rego.go:119-123]() |
| `EvalInterQueryBuiltinCache` | Shared cache across queries | [rego/rego.go:131-135]() |
| `EvalRuleIndexing` | Enable/disable rule indexing optimization | [rego/rego.go:107-111]() |
| `EvalEarlyExit` | Enable/disable early-exit optimization | [rego/rego.go:113-117]() |

### Result Types

An empty `ResultSet` (length 0) means the query was **undefined** — no rule produced a result. A non-empty `ResultSet` contains one `Result` per successful evaluation path, containing variable bindings and expression values.

Sources: [rego/rego.go:175-184](), [v1/rego/rego.go:50-61]()

---

## Topdown Evaluator

The topdown evaluator lives in the `topdown` package. It is the engine that resolves Rego queries by recursively evaluating rule bodies.

**Topdown Package: Core Types**

```mermaid
flowchart LR
    body["ast.Body\n(query)"] --> nq["topdown.NewQuery(ast.Body)\n→ *topdown.Query"]
    nq --> run["topdown.Query.Run(ctx)\n→ topdown.QueryResultSet, error"]
    run --> qrs["topdown.QueryResultSet\n([]topdown.QueryResult)"]
    qrs --> qr["topdown.QueryResult\n  map[ast.Var]*ast.Term"]
```

Sources: [topdown/query.go:1-24](), [v1/topdown/eval.go:73-127]()

The `topdown.Query` type (via `NewQuery`) is the lower-level API used internally by the `rego` package. It operates directly on `ast.Body` objects and returns `QueryResultSet` containing variable bindings as `ast.Term` values. The core execution loop is managed by the internal `eval` struct.

For details on the evaluation algorithm, bindings, and evaluation modes, see [Evaluation Engine](#3.1).

---

## Built-in Functions

OPA ships a large library of built-in functions. Their implementation is managed via the `BuiltinFunc` interface and a registration system.

**Built-in Function Registration Flow**

```mermaid
flowchart TD
    impl["topdown.BuiltinFunc\nfunc(BuiltinContext, []*ast.Term, func(*ast.Term) error) error"] --> rg["topdown.RegisterBuiltinFunc(name, BuiltinFunc)"]
    rg --> v1rg["v1.RegisterBuiltinFunc(name, f)"]
    v1rg --> eval["v1.topdown.eval.builtinFunc(name)\n(dispatches calls at runtime)"]
```

Sources: [topdown/builtins.go:28-39](), [v1/topdown/eval.go:207-222]()

### `BuiltinFunc` Interface

The interface that all built-in implementations satisfy is defined in [topdown/builtins.go:33-33]():

```go
type BuiltinFunc = v1.BuiltinFunc
```

- `BuiltinContext` provides access to the request `context.Context`, inter-query cache, and other evaluator state.
- `operands` are the plugged (unified) argument terms at the call site.
- `iter` is called once per output value; returning without calling `iter` means the built-in is undefined for those inputs.

For a full treatment of built-in registration, caching, and categories, see [Built-in Functions](#3.3).

---

## Partial Evaluation

Partial evaluation allows OPA to evaluate a query against partially-known inputs, producing residual queries.

**Partial Evaluation Flow**

```mermaid
flowchart TD
    ppeq["rego.PreparedPartialQuery"] --> pe["PartialEval(ctx, ...EvalOption)\n→ rego.PartialQueries"]
    pe --> pq["rego.PartialQueries\n  Queries []ast.Body\n  Support []*ast.Module"]
    pq --> cp["copypropagation.CopyPropagator\n→ optimized residual query"]
```

Sources: [rego/rego.go:30-36](), [topdown/copypropagation/copypropagation.go:12-34]()

`CopyPropagator` (in `topdown/copypropagation`) performs a post-processing pass on the partial evaluation result, removing intermediate variables where possible. For example, a residual query `input.x = a; a > 1` is simplified to `input.x > 1`.

For the full treatment of partial evaluation, see [Partial Evaluation](#3.5).

---

## Tracing and Debugging

The topdown evaluator emits structured trace events during evaluation. These events can be consumed by any implementation of the `QueryTracer` interface.

**Trace Event Types**

| Event Op | Description | File Reference |
|---|---|---|
| `EnterOp` | Emitted when a new query is about to be evaluated | [topdown/trace.go:18-18]() |
| `ExitOp` | Emitted when a query has evaluated to true | [topdown/trace.go:21-21]() |
| `EvalOp` | Emitted when an expression is about to be evaluated | [topdown/trace.go:24-24]() |
| `FailOp` | Emitted when an expression evaluates to false | [topdown/trace.go:34-34]() |
| `RedoOp` | Emitted when an expression is being re-evaluated | [topdown/trace.go:27-27]() |

Sources: [topdown/trace.go:13-56]()

### Inter-Query Cache

Built-in functions can use a shared `InterQueryCache` to avoid redundant calls across multiple evaluations. This is configured via `EvalInterQueryBuiltinCache`.

Sources: [topdown/cache/cache.go:32-45](), [rego/rego.go:131-135]()

For full details on tracing, profiling, and coverage, see [Tracing and Debugging](#3.6).

---

## Subpages

| Page | Topic |
|---|---|
| [Evaluation Engine](#3.1) | Topdown evaluator internals: `eval.go` execution loop, bindings, and evaluation modes. |
| [Rego API](#3.2) | Full `rego.New()` high-level API reference, `PreparedEvalQuery`, and `ResultSet`. |
| [Built-in Functions](#3.3) | Built-in registry, `BuiltinFunc` interface, and inter-query caching. |
| [Query Execution](#3.4) | `topdown.NewQuery`, query result sets, and interaction with the data store. |
| [Partial Evaluation](#3.5) | Unknowns, residual queries, and the `CopyPropagator`. |
| [Tracing and Debugging](#3.6) | `QueryTracer`, event types, and pretty-printing traces. |

---

# Page: Evaluation Engine

# Evaluation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rego/rego.go](rego/rego.go)
- [rego/rego_test.go](rego/rego_test.go)
- [topdown/builtins.go](topdown/builtins.go)
- [topdown/cache.go](topdown/cache.go)
- [topdown/cache/cache.go](topdown/cache/cache.go)
- [topdown/copypropagation/copypropagation.go](topdown/copypropagation/copypropagation.go)
- [topdown/errors.go](topdown/errors.go)
- [topdown/http.go](topdown/http.go)
- [topdown/query.go](topdown/query.go)
- [topdown/trace.go](topdown/trace.go)
- [v1/rego/rego.go](v1/rego/rego.go)
- [v1/rego/rego_bench_test.go](v1/rego/rego_bench_test.go)
- [v1/rego/rego_test.go](v1/rego/rego_test.go)
- [v1/server/authorizer/authorizer_test.go](v1/server/authorizer/authorizer_test.go)
- [v1/server/types/types.go](v1/server/types/types.go)
- [v1/topdown/copypropagation/copypropagation.go](v1/topdown/copypropagation/copypropagation.go)
- [v1/topdown/eval.go](v1/topdown/eval.go)
- [v1/topdown/eval_bench_test.go](v1/topdown/eval_bench_test.go)
- [v1/topdown/query.go](v1/topdown/query.go)
- [v1/topdown/save.go](v1/topdown/save.go)
- [v1/topdown/topdown_bench_test.go](v1/topdown/topdown_bench_test.go)
- [v1/topdown/topdown_partial_test.go](v1/topdown/topdown_partial_test.go)
- [v1/topdown/topdown_test.go](v1/topdown/topdown_test.go)
- [v1/topdown/trace_test.go](v1/topdown/trace_test.go)

</details>



This page documents the **topdown evaluation engine**: the component that resolves Rego queries against compiled policies, data, and input. It covers the execution loop, bindings, evaluation modes, save sets, and copy propagation.

For the high-level query API (`rego.New`, `PreparedEvalQuery`, `PreparedPartialQuery`) see [Rego API](#3.2). For partial evaluation concepts see [Partial Evaluation](#3.5). For tracing and the `QueryTracer` interface see [Tracing and Debugging](#3.6).

---

## Overview

OPA evaluates Rego policies using a **top-down, recursive query resolution** strategy. A query is a sequence of expressions (`ast.Body`). The evaluator works through each expression in order, binding variables as it goes. When an expression refers to a virtual document (a rule), the evaluator recursively evaluates the rule's body. On failure, the evaluator backtracks and tries alternative rules. All solutions that fully satisfy the query are collected into a `QueryResultSet`.

The primary implementation lives in `v1/topdown/`. The entry point for callers is `topdown.NewQuery`, which produces a configurable `*Query` that can be executed via `.Run(ctx)` for full evaluation or `.PartialRun(ctx)` for partial evaluation.

**Core packages:**

| Package | Role |
|---|---|
| `v1/topdown` | Evaluation engine: `Query`, `eval.go`, bindings, save sets, caching |
| `v1/topdown/copypropagation` | Post-processes partial evaluation results to remove intermediate variables |
| `v1/topdown/builtins` | Built-in function dispatch and caching types (`NDBCache`) |
| `v1/topdown/cache` | `InterQueryCache` / `InterQueryValueCache` interfaces |
| `v1/topdown/print` | `Hook` interface for `print()` statements |
| `v1/ast` | `Compiler`, `Body`, `Rule`, `RuleTree` — compiled policy structures consumed by the evaluator |
| `v1/storage` | `Store` / `Transaction` — base document access |

---

## Evaluation Model

The evaluator processes a compiled `ast.Body` (the query). Each `ast.Expr` within the body is dispatched based on its type. The central execution logic is contained within the `eval` struct in `v1/topdown/eval.go`.

- **Unification / equality** — binds variables directly via `biunify`.
- **Built-in call** — dispatched to a registered Go function via `evalBuiltin`.
- **Ref to a base document** — read from the `storage.Store` via an active `storage.Transaction`.
- **Ref to a virtual document** — triggers rule lookup and recursive body evaluation.
- **Negation** (`not`) — evaluated in a nested scope; succeeds if the inner query produces zero results.
- **Comprehensions** (`[x | ...]`, `{k: v | ...}`, `{x | ...}`) — evaluated with an isolated binding environment; results are collected into a value.
- **`with` modifier** — temporarily overrides a document or built-in for the duration of the expression.

**Diagram: Topdown Execution Dispatch**

```mermaid
flowchart TD
    Body["ast.Body (query)"] --> ExprLoop["eval.eval() loop\nv1/topdown/eval.go"]
    ExprLoop --> Dispatch{"ast.Expr type"}
    Dispatch -->|"equality / unification"| Unify["biunify()\neval.go"]
    Dispatch -->|"built-in call"| Builtin["evalBuiltin()\neval.go"]
    Dispatch -->|"base doc ref"| BaseDoc["evalBaseRef()\neval.go"]
    Dispatch -->|"virtual doc ref"| VirtDoc["evalVirtual()\neval.go"]
    Dispatch -->|"negation"| Neg["evalNot()\neval.go"]
    Dispatch -->|"comprehension"| Comp["evalComprehension()\neval.go"]
    Dispatch -->|"with modifier"| With["evalWith()\neval.go"]
    BaseDoc --> Store["storage.Store / Transaction"]
    VirtDoc --> RuleIndex["ast.RuleIndex\n(from Compiler.RuleTree)"]
    RuleIndex --> EvalRule["evalRule()\neval.go"]
    EvalRule --> Body
    Unify --> Bindings["bindings.go\nvariable bindings"]
    Builtin --> BuiltinFunc["topdown.BuiltinFunc\nregistered Go function"]
```

Sources: `v1/topdown/eval.go:177-190()`, `v1/topdown/eval.go:73-127()`, `topdown/query.go:21-24()`

---

## The `Query` Type

`topdown.Query` (defined in `v1/topdown/`) is the direct interface for running queries against the engine. It is constructed via `topdown.NewQuery` and configured with method chaining before being executed.

```go
topdown.NewQuery(ast.Body) *Query
```

**Configuration methods (via `EvalOption` in the high-level API):**

| Method | What it sets |
|---|---|
| `EvalInput` | The `input` document [rego/rego.go:46-48]() |
| `EvalMetrics` | Per-stage timing and counter metrics [rego/rego.go:55-57]() |
| `EvalRuleIndexing` | Enable/disable rule indexing optimizations [rego/rego.go:109-111]() |
| `EvalEarlyExit` | Enable/disable 'early exit' for complete rules [rego/rego.go:114-116]() |
| `EvalInterQueryBuiltinCache` | Cache shared across different evaluations [rego/rego.go:133-135]() |
| `EvalVirtualCache` | Per-query virtual document cache [rego/rego.go:171-173]() |

**Execution results:**

The evaluator returns a `QueryResultSet` [topdown/query.go:9-9](), which is a collection of `QueryResult` [topdown/query.go:13-13](). Each result contains bindings for all variables that appear in the query.

Sources: `topdown/query.go:1-25()`, `rego/rego.go:42-173()`

---

## Bindings and Variable Management

The evaluator maintains a **binding environment** as it resolves queries. This is encapsulated in the `bindings` type in `v1/topdown/eval.go`.

When a variable is bound to a value, subsequent references to that variable are replaced with the value. Bindings flow down through recursive calls (e.g., when evaluating a rule body) and are rolled back on backtracking. The engine uses a `queryIDFactory` [v1/topdown/eval.go:31-33]() to generate unique identifiers for different branches of evaluation, ensuring bindings remain isolated where necessary.

The engine also performs **copy propagation** via the `CopyPropagator` [topdown/copypropagation/copypropagation.go:28-28]() to remove intermediate variables in partial evaluation results, simplifying the output.

Sources: `v1/topdown/eval.go:87-90()`, `topdown/copypropagation/copypropagation.go:12-28()`

---

## Evaluation Modes and Optimizations

The evaluator supports several modes and optimizations to improve performance:

### Rule Indexing and Early Exit
To avoid evaluating every rule that might match a reference, OPA uses rule indices.
- **Indexing**: Uses pre-calculated indices to jump to relevant rules [rego/rego.go:109-111]().
- **Early Exit**: Aborts evaluation of a rule once the first result is found, provided the rule is "complete" (not a set or object) [rego/rego.go:114-116]().

### Caching
- **`VirtualCache`**: Caches the result of rule evaluations within a single query execution [rego/rego.go:171-173]().
- **`InterQueryCache`**: Caches results (like HTTP responses or JWT decodes) across different query evaluations [topdown/cache/cache.go:36-36]().
- **`NDBCache`**: Specifically for non-deterministic built-ins [rego/rego.go:145-147]().

---

## Evaluation Context (`EvalContext`)

The `EvalContext` struct (defined in `v1/rego/rego.go`) aggregates all runtime evaluation options. It is the primary vehicle for passing configuration from the high-level `rego` package to the `topdown` engine.

[v1/rego/rego.go:95-128]()

**Diagram: EvalContext and Query assembly**

```mermaid
flowchart LR
    EvalOpts["EvalOption functions\n(rego package)"] --> EC["EvalContext\nv1/rego/rego.go"]
    EC --> IQ["internal r.eval(ctx, ectx)\nor r.partial(ctx, ectx)"]
    IQ --> Q2["topdown.Query\nv1/topdown/"]
    Q2 --> Run["Query.Run(ctx)\nor Query.PartialRun(ctx)"]
    Run --> QRS["QueryResultSet\nor PartialResult"]
    PreparedEvalQuery["PreparedEvalQuery.Eval()"] --> EC
    PreparedPartialQuery["PreparedPartialQuery.Partial()"] --> EC
```

Sources: `v1/rego/rego.go:95-128()`, `rego/rego.go:38-40()`

---

## Partial Evaluation and Save Sets

During **Partial Evaluation**, the engine encounters "unknown" values. Instead of failing, it "saves" the expression for later resolution. This state is managed using a `saveSet` [v1/topdown/eval.go:103-103]().

The trace op `SaveOp` is emitted when an expression is saved rather than evaluated:
[topdown/trace.go:29-31]()

The `CopyPropagator` is then used to clean up the residual queries by removing intermediate variables [topdown/copypropagation/copypropagation.go:12-18]().

---

## Tracing Events

The evaluator emits structured trace events during execution via the `QueryTracer` interface [topdown/trace.go:73-73]().

[topdown/trace.go:16-56]()

| Op Constant | Meaning |
|---|---|
| `EnterOp` | New query evaluation starts |
| `ExitOp` | Query evaluated to true |
| `EvalOp` | Expression evaluation starts |
| `RedoOp` | Backtracking to re-evaluate |
| `SaveOp` | Expression saved (Partial Eval) |
| `FailOp` | Expression evaluated to false |
| `UnifyOp` | Two terms unified |

Sources: `topdown/trace.go:13-56()`, `v1/topdown/eval.go:183-189()`

---

## Summary: Key Code Entities

**Diagram: Code entity map for the evaluation engine**

```mermaid
graph TB
    subgraph "v1/topdown (evaluation core)"
        NQ["NewQuery(ast.Body)\ntopdown/query.go"]
        QT["Query struct\nv1/topdown/query.go"]
        EvalLoop["eval.Run()\nv1/topdown/eval.go"]
        Bind["bindings struct\nv1/topdown/eval.go"]
        SaveSet["saveSet struct\nv1/topdown/eval.go"]
        Tracer["QueryTracer interface\ntopdown/trace.go"]
    end
    subgraph "v1/topdown/copypropagation"
        CP["CopyPropagator\ntopdown/copypropagation/copypropagation.go"]
    end
    subgraph "v1/rego"
        EC["EvalContext\nv1/rego/rego.go"]
        Rego["Rego struct\nv1/rego/rego.go"]
    end
    subgraph "v1/topdown/cache"
        IQC["InterQueryCache\ntopdown/cache/cache.go"]
    end

    Rego --> EC
    EC --> QT
    NQ --> QT
    QT --> EvalLoop
    EvalLoop --> Bind
    EvalLoop --> SaveSet
    EvalLoop --> Tracer
    SaveSet --> CP
    EC --> IQC
```

Sources: `v1/topdown/eval.go:73-127()`, `topdown/query.go:1-25()`, `v1/rego/rego.go:95-128()`, `topdown/copypropagation/copypropagation.go:28-35()`

---

# Page: Rego API

# Rego API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rego/rego.go](rego/rego.go)
- [rego/rego_test.go](rego/rego_test.go)
- [topdown/builtins.go](topdown/builtins.go)
- [topdown/cache/cache.go](topdown/cache/cache.go)
- [topdown/copypropagation/copypropagation.go](topdown/copypropagation/copypropagation.go)
- [topdown/http.go](topdown/http.go)
- [topdown/query.go](topdown/query.go)
- [topdown/trace.go](topdown/trace.go)
- [v1/rego/rego.go](v1/rego/rego.go)
- [v1/rego/rego_bench_test.go](v1/rego/rego_bench_test.go)
- [v1/rego/rego_test.go](v1/rego/rego_test.go)
- [v1/server/authorizer/authorizer_test.go](v1/server/authorizer/authorizer_test.go)
- [v1/server/types/types.go](v1/server/types/types.go)
- [v1/topdown/copypropagation/copypropagation.go](v1/topdown/copypropagation/copypropagation.go)
- [v1/topdown/eval.go](v1/topdown/eval.go)
- [v1/topdown/eval_bench_test.go](v1/topdown/eval_bench_test.go)
- [v1/topdown/query.go](v1/topdown/query.go)
- [v1/topdown/save.go](v1/topdown/save.go)
- [v1/topdown/topdown_bench_test.go](v1/topdown/topdown_bench_test.go)
- [v1/topdown/topdown_partial_test.go](v1/topdown/topdown_partial_test.go)
- [v1/topdown/topdown_test.go](v1/topdown/topdown_test.go)
- [v1/topdown/trace_test.go](v1/topdown/trace_test.go)

</details>



This page documents the `rego` package — OPA's high-level Go API for evaluating Rego policies from application code. It covers `rego.New()`, all configuration options, the `PreparedEvalQuery` and `PreparedPartialQuery` workflow, `ResultSet` types, and custom built-in function registration.

For the underlying evaluation engine that the `rego` package drives, see [Evaluation Engine](3.1). For partial evaluation semantics, see [Partial Evaluation](3.5). For the lower-level `topdown.Query` interface, see [Query Execution](3.4). For the `sdk` package, which wraps this API for long-running OPA instances, see [Go SDK](10.1).

---

## Package Structure

The `rego` package at [rego/rego.go:1-24]() is a **compatibility shim** over the canonical implementation in `v1/rego`. Almost every exported symbol is a type alias or thin wrapper delegating to `v1.Rego`. This allows callers to import `github.com/open-policy-agent/opa/rego` while the actual logic lives in `github.com/open-policy-agent/opa/v1/rego`.

**Diagram: rego package delegation**

```mermaid
graph LR
    caller["Caller\n(application code)"]
    rego["rego.New()\nrego/rego.go"]
    v1rego["v1.New()\nv1/rego/rego.go"]
    topdown["topdown evaluator\nv1/topdown/eval.go"]
    storage["storage.Store\nv1/storage"]

    caller --> rego
    rego --> v1rego
    v1rego --> topdown
    v1rego --> storage
```

Sources: [rego/rego.go:5-40](), [v1/rego/rego.go:5-40]()

---

## Core Types

| Type | Defined In | Description |
|---|---|---|
| `Rego` | [rego/rego.go:193]() | Query builder; holds all configuration options |
| `PreparedEvalQuery` | [rego/rego.go:177]() | Pre-compiled query ready for repeated full evaluation |
| `PreparedPartialQuery` | [rego/rego.go:181]() | Pre-compiled query ready for repeated partial evaluation |
| `EvalContext` | [rego/rego.go:40]() | Holds options passed at `Eval()` call time |
| `EvalOption` | [rego/rego.go:43]() | `func(*EvalContext)` functional option for `Eval()` |
| `PartialResult` | [rego/rego.go:36]() | Result of `PartialResult()`: a new `Rego` with unknowns substituted |
| `PartialQueries` | [rego/rego.go:32]() | Residual queries and support modules from partial evaluation |
| `CompileResult` | [rego/rego.go:28]() | Output of `Compile()`: an executable plan (e.g., WASM) |
| `Errors` | [rego/rego.go:184]() | Collection of evaluation errors |

**Diagram: Result type hierarchy**

```mermaid
graph TD
    ResultSet["ResultSet\n= []Result"]
    Result["Result\n.Expressions []*ExpressionValue\n.Bindings Vars"]
    ExpressionValue["ExpressionValue\n.Value any\n.Text string\n.Location *Location"]
    Vars["Vars\n= map[string]any"]

    ResultSet --> Result
    Result --> ExpressionValue
    Result --> Vars
```

Sources: [rego/rego.go:28-193](), [v1/rego/rego.go:52-128]()

---

## Typical Usage Flow

The `rego` API has three main usage patterns:

**Pattern 1 — One-shot evaluation:**
```
rego.New(options...) → *Rego → .Eval(ctx) → ResultSet
```

**Pattern 2 — Prepared evaluation (recommended for hot paths):**
```
rego.New(options...) → *Rego → .PrepareForEval(ctx) → PreparedEvalQuery → .Eval(ctx, evalOptions...) → ResultSet
```

**Pattern 3 — Partial evaluation:**
```
rego.New(options...) → *Rego → .PrepareForPartialEval(ctx) → PreparedPartialQuery → .PartialResult(ctx, evalOptions...) → PartialQueries
```

**Diagram: Full API call graph**

```mermaid
flowchart TD
    New["rego.New(options...)"]
    Rego["*Rego"]
    Eval["Rego.Eval(ctx)"]
    PFE["Rego.PrepareForEval(ctx)"]
    PFPE["Rego.PrepareForPartialEval(ctx)"]
    PEQ["PreparedEvalQuery"]
    PPQ["PreparedPartialQuery"]
    PEQEval["PreparedEvalQuery.Eval(ctx, EvalOptions...)"]
    PPQPartial["PreparedPartialQuery.PartialResult(ctx, EvalOptions...)"]
    RS["ResultSet"]
    PQ["PartialQueries"]

    New --> Rego
    Rego --> Eval --> RS
    Rego --> PFE --> PEQ
    Rego --> PFPE --> PPQ
    PEQ --> PEQEval --> RS
    PPQ --> PPQPartial --> PQ
```

Sources: [v1/rego/rego.go:73-91](), [rego/rego_test.go:89-109]()

---

## `rego.New()` Configuration Options

All options are functions passed to `rego.New()`. They configure the initial state of the `Rego` object.

### Input and Data
| Option | Description |
|---|---|
| `Input(x any)` | Set the input document (native Go value) |
| `ParsedInput(x ast.Value)` | Set a pre-parsed input |
| `Store(s storage.Store)` | Set a custom storage backend |
| `Transaction(txn storage.Transaction)` | Use an existing storage transaction |

Sources: [v1/rego/rego.go:198-225]()

### Compilation and Target
| Option | Description |
|---|---|
| `Compiler(c *ast.Compiler)` | Provide a pre-built compiler (skips internal compilation) |
| `Capabilities(c *ast.Capabilities)` | Override the compiler's capability set |
| `Target(t string)` | Choose evaluation target (`rego` or `wasm`) |

Sources: [v1/rego/rego.go:46-48](), [v1/rego/rego.go:174-181]()

### Caching and Randomization
| Option | Description |
|---|---|
| `InterQueryBuiltinCache(c cache.InterQueryCache)` | Shared cache for built-in calls across queries |
| `InterQueryBuiltinValueCache(c cache.InterQueryValueCache)` | Value cache for built-in calls |
| `NDBuiltinCache(c builtins.NDBCache)` | Cache for non-deterministic built-in calls |
| `Time(x time.Time)` | Fix `time.now_ns()` wall clock value |
| `Seed(r io.Reader)` | Seed randomization for built-in functions |

Sources: [rego/rego.go:119-147](), [v1/rego/rego.go:146-168]()

---

## `PreparedEvalQuery`

`PreparedEvalQuery` holds the prepared Rego state that has been pre-processed for subsequent evaluations. This is the primary entry point for high-performance evaluation.

### `EvalOption` Functions
These are passed to `PreparedEvalQuery.Eval()` to set per-call options:

| `EvalOption` | Description |
|---|---|
| `EvalInput(input any)` | Input document for this evaluation |
| `EvalParsedInput(input ast.Value)` | Pre-parsed input |
| `EvalMetrics(m metrics.Metrics)` | Per-call metrics collection |
| `EvalTransaction(txn storage.Transaction)` | Storage transaction for the call |
| `EvalQueryTracer(t topdown.QueryTracer)` | Per-call query tracer |
| `EvalTime(x time.Time)` | Fix wall clock time for the call |
| `EvalInterQueryBuiltinCache(c cache.InterQueryCache)` | Per-call built-in cache |
| `EvalRuleIndexing(enabled bool)` | Toggle rule index optimizations (debug only) |
| `EvalEarlyExit(enabled bool)` | Toggle early exit optimizations (debug only) |
| `EvalSortSets(yes bool)` | Sort sets before returning as JSON arrays |
| `EvalCopyMaps(yes bool)` | Copy `map[string]any` before returning |
| `EvalPrintHook(ph print.Hook)` | Print statement hook |
| `EvalVirtualCache(vc topdown.VirtualCache)` | Custom virtual document cache |

Sources: [rego/rego.go:46-173](), [v1/rego/rego.go:198-225]()

---

## Partial Evaluation API

Partial evaluation allows OPA to simplify a policy based on partially known inputs.

### `PreparedPartialQuery`
Returned by `Rego.PrepareForPartialEval()`. It allows generating `PartialQueries` or a new `Rego` object from the result.

| Function | Description |
|---|---|
| `PartialResult(ctx, ...EvalOption)` | Returns residual queries and support modules |
| `Rego(...Option)` | Returns a new `Rego` object representing the residual policy |

Sources: [v1/rego/rego.go:58-72](), [rego/rego.go:181]()

### Partial Eval Options
- `EvalUnknowns(unknowns []string)`: Declare unknown refs for partial evaluation [rego/rego.go:91-93]().
- `EvalDisableInlining(paths []ast.Ref)`: Exclude paths from inlining during partial evaluation [rego/rego.go:97-99]().
- `EvalPartialNamespace(ns string)`: Set the namespace for partial evaluation results [rego/rego.go:85-87]().

---

## Implementation Details: `topdown.eval`

The high-level Rego API eventually calls into the `topdown` evaluator. The `eval` struct is the core engine state.

**Diagram: High-level API to topdown.eval Mapping**

```mermaid
graph TD
    Rego["v1.Rego\nv1/rego/rego.go"]
    Prepared["PreparedEvalQuery\nv1/rego/rego.go"]
    EvalStruct["topdown.eval\nv1/topdown/eval.go"]
    
    Rego -- "PrepareForEval()" --> Prepared
    Prepared -- "Eval()" --> EvalStruct
    
    subgraph "eval state (v1/topdown/eval.go)"
        EvalStruct -- "ctx" --> Context["context.Context"]
        EvalStruct -- "bindings" --> Bindings["*bindings"]
        EvalStruct -- "store" --> Store["storage.Store"]
        EvalStruct -- "builtins" --> BuiltinMap["map[string]*Builtin"]
    end
```

Sources: [v1/topdown/eval.go:73-127](), [v1/rego/rego.go:88-91]()

### Optimization Toggles
The API allows fine-grained control over the evaluator's internal optimizations:
- **Rule Indexing**: Enabled/Disabled via `EvalRuleIndexing` [rego/rego.go:109-111]().
- **Early Exit**: Enabled/Disabled via `EvalEarlyExit` [rego/rego.go:113-115]().
- **Copy Propagation**: Used in partial evaluation to remove intermediate variables [topdown/copypropagation/copypropagation.go:12-28]().

---

## Custom Built-in Functions

Custom built-ins can be registered globally or per-query.

- `RegisterBuiltinFunc(name string, f BuiltinFunc)`: Adds a new built-in function to the global evaluation engine [topdown/builtins.go:37-39]().
- `GetBuiltin(name string)`: Retrieves a built-in function implementation [topdown/builtins.go:62-64]().

Built-ins receive a `BuiltinContext` containing the evaluator state [topdown/builtins.go:26]().

Sources: [topdown/builtins.go:1-64]()

---

# Page: Built-in Functions

# Built-in Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [ast/builtins.go](ast/builtins.go)
- [ast/capabilities.go](ast/capabilities.go)
- [builtin_metadata.json](builtin_metadata.json)
- [capabilities.json](capabilities.json)
- [capabilities/v0.66.0.json](capabilities/v0.66.0.json)
- [capabilities/v0.68.0.json](capabilities/v0.68.0.json)
- [capabilities/v0.69.0.json](capabilities/v0.69.0.json)
- [capabilities/v0.70.0.json](capabilities/v0.70.0.json)
- [internal/cmd/genopacapabilities/main.go](internal/cmd/genopacapabilities/main.go)
- [internal/edittree/bitvector/bitvector.go](internal/edittree/bitvector/bitvector.go)
- [internal/edittree/edittree.go](internal/edittree/edittree.go)
- [internal/edittree/edittree_test.go](internal/edittree/edittree_test.go)
- [topdown/builtins/builtins.go](topdown/builtins/builtins.go)
- [v1/ast/builtins.go](v1/ast/builtins.go)
- [v1/ast/builtins_test.go](v1/ast/builtins_test.go)
- [v1/ast/interning_test.go](v1/ast/interning_test.go)
- [v1/ast/oracle/target_test.go](v1/ast/oracle/target_test.go)
- [v1/ast/syncpools.go](v1/ast/syncpools.go)
- [v1/test/cases/testdata/v0/array/flatten.yaml](v1/test/cases/testdata/v0/array/flatten.yaml)
- [v1/test/cases/testdata/v0/numbersrange/test-numbersrange-0258.yaml](v1/test/cases/testdata/v0/numbersrange/test-numbersrange-0258.yaml)
- [v1/test/cases/testdata/v0/numbersrangestep/test-numbersrangestep.yaml](v1/test/cases/testdata/v0/numbersrangestep/test-numbersrangestep.yaml)
- [v1/test/cases/testdata/v1/array/flatten.yaml](v1/test/cases/testdata/v1/array/flatten.yaml)
- [v1/test/cases/testdata/v1/numbersrange/test-numbersrange-0258.yaml](v1/test/cases/testdata/v1/numbersrange/test-numbersrange-0258.yaml)
- [v1/test/cases/testdata/v1/numbersrange/test-numbersrange-issue-7269.yaml](v1/test/cases/testdata/v1/numbersrange/test-numbersrange-issue-7269.yaml)
- [v1/test/cases/testdata/v1/numbersrangestep/test-numbersrangestep.yaml](v1/test/cases/testdata/v1/numbersrangestep/test-numbersrangestep.yaml)
- [v1/test/cases/testdata/v1/strings/test-strings-0903.yaml](v1/test/cases/testdata/v1/strings/test-strings-0903.yaml)
- [v1/topdown/aggregates.go](v1/topdown/aggregates.go)
- [v1/topdown/aggregates_bench_test.go](v1/topdown/aggregates_bench_test.go)
- [v1/topdown/array.go](v1/topdown/array.go)
- [v1/topdown/builtins/builtins.go](v1/topdown/builtins/builtins.go)
- [v1/topdown/builtins_test.go](v1/topdown/builtins_test.go)
- [v1/topdown/cache/cache.go](v1/topdown/cache/cache.go)
- [v1/topdown/cache/cache_test.go](v1/topdown/cache/cache_test.go)
- [v1/topdown/crypto.go](v1/topdown/crypto.go)
- [v1/topdown/crypto_test.go](v1/topdown/crypto_test.go)
- [v1/topdown/encoding_bench_test.go](v1/topdown/encoding_bench_test.go)
- [v1/topdown/errors.go](v1/topdown/errors.go)
- [v1/topdown/exported_test.go](v1/topdown/exported_test.go)
- [v1/topdown/glob.go](v1/topdown/glob.go)
- [v1/topdown/http.go](v1/topdown/http.go)
- [v1/topdown/http_test.go](v1/topdown/http_test.go)
- [v1/topdown/json.go](v1/topdown/json.go)
- [v1/topdown/json_bench_test.go](v1/topdown/json_bench_test.go)
- [v1/topdown/numbers.go](v1/topdown/numbers.go)
- [v1/topdown/numbers_bench_test.go](v1/topdown/numbers_bench_test.go)
- [v1/topdown/providers.go](v1/topdown/providers.go)
- [v1/topdown/regex.go](v1/topdown/regex.go)
- [v1/topdown/sink.go](v1/topdown/sink.go)
- [v1/topdown/strings.go](v1/topdown/strings.go)
- [v1/topdown/strings_bench_test.go](v1/topdown/strings_bench_test.go)
- [v1/topdown/tokens.go](v1/topdown/tokens.go)
- [v1/topdown/tokens_bench_test.go](v1/topdown/tokens_bench_test.go)
- [v1/topdown/tokens_test.go](v1/topdown/tokens_test.go)
- [v1/topdown/walk.go](v1/topdown/walk.go)
- [v1/util/hashmap.go](v1/util/hashmap.go)
- [v1/util/performance.go](v1/util/performance.go)
- [v1/util/performance_test.go](v1/util/performance_test.go)
- [v1/util/test/populate.go](v1/util/test/populate.go)
- [version/version.go](version/version.go)

</details>



## Purpose and Scope

This document describes OPA's built-in function system, which provides over 400 pre-implemented functions that can be called from Rego policies. Built-in functions perform operations ranging from basic arithmetic to cryptographic operations, HTTP requests, and JSON manipulation. This page covers the built-in registry system, function categories, declaration format, and the implementation architecture including the inter-query cache.

For information about how built-in functions are invoked during policy evaluation, see [Evaluation Engine](#3.1). For WASM-specific built-in implementations, see [WASM Built-in Functions](#6.3).

## Built-in Registry System

OPA maintains a global registry of built-in functions that is populated at initialization time. The registry is the single source of truth for which functions are available during policy compilation and evaluation.

### Registry Structure

```mermaid
graph TB
    Builtins["ast.Builtins<br/>Global Registry<br/>[]*Builtin"]
    DefaultBuiltins["ast.DefaultBuiltins<br/>Default Set<br/>[]*Builtin"]
    BuiltinMap["ast.BuiltinMap<br/>Name→Definition<br/>map[string]*Builtin"]
    
    RegisterBuiltin["ast.RegisterBuiltin()<br/>Add Function"]
    Builtin["ast.Builtin<br/>Function Definition"]
    
    Decl["Decl Declaration<br/>Type signature"]
    Name["Name string<br/>Unique identifier"]
    Properties["Properties<br/>Infix, Nondeterministic"]
    
    RegisterBuiltin --> Builtins
    RegisterBuiltin --> BuiltinMap
    
    Builtin --> Decl
    Builtin --> Name
    Builtin --> Properties
    
    Builtins --> DefaultBuiltins
```

**Sources:** [ast/builtins.go:11-27](), [v1/ast/builtins.go:13-15](), [v1/ast/builtins.go:42-45]()

The registry consists of three main components:

| Component | Type | Purpose |
|-----------|------|---------|
| `ast.Builtins` | `[]*Builtin` | Complete list of all registered built-ins. |
| `ast.DefaultBuiltins` | `[]*Builtin` | Built-ins included by default in OPA, updated when adding new core functions. |
| `ast.BuiltinMap` | `map[string]*Builtin` | Fast lookup by function name or infix operator. |

### Registration API

Built-in functions are registered using the `RegisterBuiltin` function. This process populates the `BuiltinMap` and ensures that infix operators (like `+`, `-`, `in`) are correctly mapped to their function definitions. It also performs string interning for performance.

```mermaid
sequenceDiagram
    participant User
    participant RegisterBuiltin["ast.RegisterBuiltin()"]
    participant Builtins["ast.Builtins"]
    participant BuiltinMap["ast.BuiltinMap"]
    participant Intern["Interning System"]
    
    User->>RegisterBuiltin: &Builtin{Name, Decl, ...}
    RegisterBuiltin->>Builtins: Append to slice
    RegisterBuiltin->>BuiltinMap: Add to map[name]
    opt Infix present
        RegisterBuiltin->>BuiltinMap: Add to map[infix]
    end
    RegisterBuiltin->>Intern: InternStringTerm(name)
    RegisterBuiltin-->>User: Registered
```

**Sources:** [ast/builtins.go:15-18](), [v1/ast/builtins.go:22-40]()

## Built-in Declaration Format

Each built-in function is defined by a `Builtin` structure. The `capabilities.json` file provides the canonical list of all built-in declarations used by the compiler and external tools.

### Builtin Structure

```mermaid
classDiagram
    class Builtin {
        +string Name
        +*types.Function Decl
        +string Infix
        +bool Nondeterministic
        +bool Deprecated
        +bool CanSkipBctx
    }
    
    class Function {
        +[]Type Args
        +Type Result
    }
    
    Builtin --> Function : contains
```

**Sources:** [v1/ast/builtins.go:350-358](), [capabilities.json:1-end]()

### Declaration Properties

| Property | Description | Example |
|----------|-------------|---------|
| `name` | Unique function identifier. | `"concat"`, `"http.send"` |
| `decl` | Type signature (args and result types). | `function(string, array[string]) -> string` |
| `infix` | Infix operator notation. | `"="`, `"+"`, `":="`, `"in"` |
| `nondeterministic` | Produces non-reproducible results. | `true` for `rand.intn`, `time.now_ns` |
| `deprecated` | Whether function is deprecated. | `true` for `any`, `all` |
| `CanSkipBctx` | Optimization: function doesn't need full context. | `true` for `Equality`, `Assign` |

**Sources:** [v1/ast/builtins.go:350-387](), [capabilities.json:17-45]()

## Categories of Built-in Functions

OPA's built-in functions are organized into functional categories. The `builtin_metadata.json` file defines these categories for documentation and tooling.

### Comparison and Logic

| Function | Infix | Category |
|----------|-------|----------|
| `eq` | `=` | Unification |
| `assign` | `:=` | Assignment |
| `internal.member_2` | `in` | Membership (2-arg) |
| `internal.member_3` | `in` | Membership (3-arg: `k, v in obj`) |
| `gt`, `gte`, `lt`, `lte` | `>`, `>=`, `<`, `<=` | Comparisons |

**Sources:** [ast/builtins.go:38-67](), [v1/ast/builtins.go:349-410](), [builtin_metadata.json:25-32]()

### Numeric and Arithmetic

| Category | Functions |
|----------|-----------|
| **Arithmetic** | `plus`, `minus`, `mul`, `div`, `rem` |
| **Rounding** | `round`, `ceil`, `floor`, `abs` |
| **Bitwise** | `bits.and`, `bits.or`, `bits.xor`, `bits.negate`, `bits.lsh`, `bits.rsh` |
| **Aggregation** | `count`, `sum`, `product`, `max`, `min` |
| **Ranges** | `numbers.range`, `numbers.range_step` |

**Sources:** [ast/builtins.go:69-128](), [builtin_metadata.json:110-123](), [builtin_metadata.json:17-24]()

### String and Pattern Matching

| Category | Functions |
|----------|-----------|
| **Transformation** | `lower`, `upper`, `trim`, `replace`, `reverse` |
| **Search** | `contains`, `startswith`, `endswith`, `indexof` |
| **Formatting** | `sprintf`, `format_int`, `strings.render_template` |
| **Regex** | `regex.match`, `regex.find`, `regex.split`, `regex.template_match` |
| **Glob** | `glob.match`, `glob.quote_meta` |

**Sources:** [ast/builtins.go:181-232](), [v1/topdown/strings.go:23-245](), [builtin_metadata.json:144-153](), [builtin_metadata.json:170-196]()

### Encoding and Security

| Format | Functions |
|--------|-----------|
| **JSON/YAML** | `json.marshal`, `json.unmarshal`, `yaml.marshal`, `yaml.unmarshal` |
| **Base64/Hex** | `base64.encode`, `base64.decode`, `hex.encode`, `hex.decode` |
| **JWT** | `io.jwt.decode`, `io.jwt.verify_rs256`, `io.jwt.encode_sign` |
| **Crypto** | `crypto.sha256`, `crypto.hmac.sha256`, `crypto.x509.parse_certificates` |

**Sources:** [ast/builtins.go:292-330](), [builtin_metadata.json:53-73](), [builtin_metadata.json:36-52](), [builtin_metadata.json:209-229]()

## Implementation Architecture

Built-in functions are implemented in the `topdown` package. They interact with the evaluation engine via the `BuiltinFunc` interface and `BuiltinContext`.

### BuiltinFunc and Context

```mermaid
classDiagram
    class BuiltinFunc {
        <<interface>>
        +Call(bctx BuiltinContext, operands []*ast.Term, iter func(*ast.Term) error) error
    }
    
    class BuiltinContext {
        +Context context.Context
        +Cancel context.CancelFunc
        +Cache InterQueryCache
        +Time time.Time
        +Seed io.Reader
        +Metrics metrics.Metrics
        +Logger logging.Logger
        +HTTPClient *http.Client
    }
    
    BuiltinFunc --> BuiltinContext : uses
```

**Sources:** [topdown/builtins/builtins.go:15-18](), [v1/topdown/http_test.go:39-41]()

### Execution Flow

When the evaluator encounters a built-in call, it looks up the implementation and invokes `Call`.
1. **Operand Extraction:** Functions use helpers like `builtins.StringOperand` or `builtins.NumberOperand` to validate and cast Rego terms to Go types.
2. **Computation:** The core logic is executed (e.g., `strings.HasPrefix` for `startswith`).
3. **Result Iteration:** The result is converted back to an `ast.Term` (often using `ast.InternedTerm`) and passed to the `iter` callback.

**Sources:** [v1/topdown/strings.go:23-55](), [topdown/builtins/builtins.go:52-90]()

## Inter-Query Cache

To optimize expensive or nondeterministic operations (like `http.send`), OPA provides an inter-query cache mechanism.

### Cache Types

OPA utilizes two primary cache structures:
1. **InterQueryCache:** A size-based cache that tracks bytes and uses FIFO eviction with stale entry cleanup.
2. **InterQueryValueCache:** A count-based cache that tracks the number of entries.

```mermaid
graph LR
    subgraph "topdown/cache"
        ByteCache["InterQueryCache<br/>(Size-based)"]
        ValueCache["InterQueryValueCache<br/>(Count-based)"]
    end
    
    subgraph "Configuration"
        Config["cache.Config<br/>max_size_bytes<br/>max_num_entries"]
    end
    
    Config --> ByteCache
    Config --> ValueCache
```

**Sources:** [v1/topdown/cache/cache.go:14-26](), [v1/topdown/http_test.go:39]()

### Caching in http.send

The `http.send` built-in heavily utilizes this system. Users can specify a `cache` key in the request object. If present, OPA checks the `InterQueryBuiltinCache` before performing the network request.

**Sources:** [v1/topdown/http_test.go:88-97](), [v1/topdown/http.go:1-end]()

## Nondeterminism and Partial Evaluation

Built-ins marked as nondeterministic (e.g., `rand.intn`, `time.now_ns`, `http.send`) are treated specially during partial evaluation.

| Function | Category | Reason for Nondeterminism |
|----------|----------|---------------------------|
| `rand.intn` | Numbers | Relies on internal RNG. |
| `uuid.rfc4122` | UUID | Relies on internal RNG. |
| `time.now_ns` | Time | Depends on the clock at execution time. |
| `http.send` | HTTP | Depends on external network state. |
| `opa.runtime` | OPA | Depends on the specific OPA instance environment. |

**Sources:** [ast/builtins.go:238-260](), [v1/ast/builtins.go:333-343]()

During partial evaluation, these functions are typically ignored or preserved as residuals because their values cannot be safely pre-computed.

**Sources:** [ast/builtins.go:29-32]()

## Utility and Performance

OPA employs several strategies to ensure built-in functions are performant:
- **String Interning:** Common strings and function names are interned to reduce allocations. [v1/ast/builtins.go:28-39]()
- **Sync Pools:** Heavy objects are recycled using `util.SyncPool`. [v1/util/performance.go:15-37]()
- **Slice Pooling:** Slices used for operands or results are managed via `util.SlicePool`. [v1/util/performance.go:129-172]()
- **Allocation-free Conversions:** Unsafe conversions between `[]byte` and `string` are used where safe. [v1/util/performance.go:60-70]()

**Sources:** [v1/util/performance.go:1-172](), [v1/ast/syncpools.go:1-end]()

---

# Page: Query Execution

# Query Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rego/rego.go](rego/rego.go)
- [rego/rego_test.go](rego/rego_test.go)
- [topdown/builtins.go](topdown/builtins.go)
- [topdown/cache/cache.go](topdown/cache/cache.go)
- [topdown/copypropagation/copypropagation.go](topdown/copypropagation/copypropagation.go)
- [topdown/http.go](topdown/http.go)
- [topdown/query.go](topdown/query.go)
- [topdown/trace.go](topdown/trace.go)
- [v1/rego/rego.go](v1/rego/rego.go)
- [v1/rego/rego_bench_test.go](v1/rego/rego_bench_test.go)
- [v1/rego/rego_test.go](v1/rego/rego_test.go)
- [v1/server/authorizer/authorizer_test.go](v1/server/authorizer/authorizer_test.go)
- [v1/server/types/types.go](v1/server/types/types.go)
- [v1/topdown/bindings.go](v1/topdown/bindings.go)
- [v1/topdown/bindings_alloc_bench_test.go](v1/topdown/bindings_alloc_bench_test.go)
- [v1/topdown/bindings_test.go](v1/topdown/bindings_test.go)
- [v1/topdown/comprehension_bindings_bench_test.go](v1/topdown/comprehension_bindings_bench_test.go)
- [v1/topdown/comprehension_comparison_bench_test.go](v1/topdown/comprehension_comparison_bench_test.go)
- [v1/topdown/copypropagation/copypropagation.go](v1/topdown/copypropagation/copypropagation.go)
- [v1/topdown/eval.go](v1/topdown/eval.go)
- [v1/topdown/eval_bench_test.go](v1/topdown/eval_bench_test.go)
- [v1/topdown/query.go](v1/topdown/query.go)
- [v1/topdown/rules_bindings_bench_test.go](v1/topdown/rules_bindings_bench_test.go)
- [v1/topdown/save.go](v1/topdown/save.go)
- [v1/topdown/topdown_bench_test.go](v1/topdown/topdown_bench_test.go)
- [v1/topdown/topdown_partial_test.go](v1/topdown/topdown_partial_test.go)
- [v1/topdown/topdown_test.go](v1/topdown/topdown_test.go)
- [v1/topdown/trace_test.go](v1/topdown/trace_test.go)

</details>



This page documents the low-level `topdown` query system: the `Query` type, its builder API, result types, tracing, instrumentation, and storage interaction. For the higher-level `rego.Rego` API that wraps query execution, see [Rego API (3.2)](). For detailed coverage of the tracing subsystem, see [Tracing and Debugging (3.6)](). For partial evaluation semantics, see [Partial Evaluation (3.5)]().

---

## Overview

Query execution in OPA is performed by the `topdown` package. The entry point is `NewQuery`, which takes a compiled `ast.Body` and returns a `*Query` object configured via a builder-style API. Calling `Run` executes the query against a storage transaction and returns a `QueryResultSet` — one entry per solution, with variable bindings for each query variable.

The `rego.Rego` high-level API builds on top of this system: `PreparedEvalQuery.Eval` ultimately constructs and executes a `topdown.Query`.

Sources: [topdown/query.go:1-24](), [v1/topdown/eval.go:1-23]()

---

## The `Query` Type

`Query` is defined in `v1/topdown` and re-exported from `topdown/query.go`. It is the central type for programmatic query execution.

```go
func NewQuery(query ast.Body) *Query
```

Once created, the query is configured with `With*` methods and then executed with `Run` or `PartialRun`.

### Builder Pattern

**Query Lifecycle Diagram**

```mermaid
flowchart TD
    A["ast.Body (compiled query)"] --> B["topdown.NewQuery(body)"]
    B --> C["*topdown.Query"]
    C --> D1["WithCompiler(c)"]
    C --> D2["WithStore(s)"]
    C --> D3["WithTransaction(txn)"]
    C --> D4["WithInput(term)"]
    C --> D5["WithQueryTracer(t)"]
    C --> D6["WithInstrumentation(i)"]
    C --> D7["WithUnknowns(terms)"]
    C --> D8["WithMetrics(m)"]
    D1 & D2 & D3 & D4 & D5 & D6 & D7 & D8 --> E["Run(ctx) / PartialRun(ctx)"]
    E --> F["topdown.QueryResultSet"]
    E --> G["Partial Result (Residuals)"]
```

Sources: [topdown/query.go:21-24](), [v1/topdown/eval.go:73-127]()

### Configuration Options

The `Query` object (specifically the internal `eval` struct) holds the state required for execution.

| Method | Description |
|---|---|
| `WithCompiler(c *ast.Compiler)` | Required. The compiled policy modules used for rule resolution. |
| `WithStore(s storage.Store)` | The base data store. |
| `WithTransaction(txn storage.Transaction)` | The open transaction for the evaluation. |
| `WithInput(term *ast.Term)` | Sets the `input` document for the query. |
| `WithQueryTracer(t QueryTracer)` | Attaches a tracer to receive evaluation events. |
| `WithInstrumentation(i *Instrumentation)` | Enables performance instrumentation. |
| `WithMetrics(m metrics.Metrics)` | Collects counters and timers into the provided metrics object. |
| `WithUnknowns(terms []*ast.Term)` | Defines terms to treat as unknown during partial evaluation. |
| `WithTime(t *ast.Term)` | Sets the value returned by `time.now_ns()`. |
| `WithInterQueryBuiltinCache(c cache.InterQueryCache)` | Provides a cache for built-in functions to persist data across queries. |

Sources: [v1/topdown/eval.go:73-127](), [rego/rego.go:38-173]()

---

## Query Results

Query results are structured as sets of variable bindings.

**Natural Language to Code Entity Space: Results**

```mermaid
flowchart LR
    subgraph "Natural Language"
    NL1["A collection of all solutions"]
    NL2["A single valid assignment"]
    NL3["Variable name to value mapping"]
    end

    subgraph "Code Entity Space"
    CE1["topdown.QueryResultSet"]
    CE2["topdown.QueryResult"]
    CE3["topdown.bindings"]
    end

    NL1 <--> CE1
    NL2 <--> CE2
    NL3 <--> CE3
```

### `QueryResult` and `QueryResultSet`

`QueryResult` is a map of variables to their bound values. `QueryResultSet` is a slice of these maps, representing every way the query could be satisfied.

```go
// topdown/query.go
type QueryResult = v1.QueryResult // map[ast.Var]*ast.Term
type QueryResultSet = v1.QueryResultSet // []QueryResult
```

Sources: [topdown/query.go:8-14](), [v1/topdown/eval.go:90-91]()

---

## Query Tracing

The `topdown` package emits structured trace events during evaluation. These events can be consumed by any `QueryTracer` implementation.

### Trace Operation Types

Each `Event` carries an `Op` field indicating what triggered it.

| `Op` Constant | When Emitted |
|---|---|
| `EnterOp` | A new query or rule body is about to be evaluated. |
| `ExitOp` | A query or rule body evaluated to true. |
| `EvalOp` | An expression is about to be evaluated. |
| `RedoOp` | An expression, rule, or query is being re-evaluated (backtracking). |
| `FailOp` | An expression evaluated to false. |
| `IndexOp` | Emitted during rule indexing matches. |
| `UnifyOp` | Emitted when two terms are unified. |
| `NoteOp` | Emitted when a policy invokes the `trace()` built-in. |

Sources: [topdown/trace.go:16-56]()

### `QueryTracer` Interface

The `QueryTracer` interface allows custom logic to process `Event` objects.

```go
// topdown/trace.go
type QueryTracer = v1.QueryTracer

type Event struct {
    Op       Op
    Node     ast.Node
    QueryID  uint64
    ParentID uint64
    Bindings *bindings
    // ...
}
```

Sources: [topdown/trace.go:62-73](), [v1/topdown/eval.go:113-114]()

---

## Execution Internals: The `eval` Struct

The actual work of query execution happens within the `eval` struct in `v1/topdown/eval.go`. This struct is not exported but is instantiated by `Query.Run`.

**Execution Logic Flow**

```mermaid
sequenceDiagram
    participant Q as topdown.Query
    participant E as topdown.eval
    participant B as topdown.bindings
    participant S as storage.Store

    Q->>E: Run(ctx)
    E->>E: traceEnter(query)
    loop For each Expression in Body
        E->>E: evalExpr(expr)
        alt is Unification
            E->>B: Bind(var, value)
        else is Built-in
            E->>E: evalBuiltin(expr)
        else is Data Reference
            E->>S: Read(path)
        end
    end
    E-->>Q: QueryResultSet
```

### Key Internal Functions
- `eval.Run(iter evalIterator)`: The main loop that drives evaluation [v1/topdown/eval.go:177-190]().
- `eval.builtinFunc(name string)`: Resolves a built-in function name to its implementation [v1/topdown/eval.go:207-222]().
- `eval.childWithBindingSizeHint(...)`: Creates a sub-evaluator for nested scopes (like functions or comprehensions) [v1/topdown/eval.go:235-243]().

Sources: [v1/topdown/eval.go:73-127](), [v1/topdown/eval.go:177-250]()

---

## Integration with Storage

The query system interacts with the `storage.Store` via the `eval` struct. It uses the provided `storage.Transaction` to ensure a consistent view of data during the entire evaluation process.

- **Data Fetching**: When a reference like `data.users[i]` is encountered, the evaluator calls the store's `Read` method [v1/topdown/eval.go:79-80]().
- **Virtual Documents**: If a reference points to a Rego rule rather than base data, the evaluator recursively starts a new evaluation for that rule [v1/topdown/eval.go:81-82]().

Sources: [v1/topdown/eval.go:79-82](), [rego/rego.go:60-63]()

---

## Instrumentation

Instrumentation provides fine-grained timing and counters for query execution, useful for profiling.

- `topdown.Instrumentation`: Holds the counters for different evaluation phases [v1/topdown/eval.go:97]().
- `EvalInstrument(bool)`: A `rego.EvalOption` to enable or disable this feature during `rego.Eval()` [rego/rego.go:66-68]().

Sources: [rego/rego.go:66-68](), [v1/topdown/eval.go:97]()

---

## Copy Propagation

During partial evaluation, OPA uses a `CopyPropagator` to simplify the resulting residual queries by removing intermediate variables.

```go
// topdown/copypropagation/copypropagation.go
type CopyPropagator = v1.CopyPropagator

func New(livevars ast.VarSet) *CopyPropagator {
    return v1.New(livevars)
}
```

This ensures that a query like `x = 1; x > 0` is simplified to `1 > 0` in the output if `x` is not a required output variable.

Sources: [topdown/copypropagation/copypropagation.go:12-34]()

---

# Page: Partial Evaluation

# Partial Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rego/rego.go](rego/rego.go)
- [rego/rego_test.go](rego/rego_test.go)
- [topdown/builtins.go](topdown/builtins.go)
- [topdown/cache/cache.go](topdown/cache/cache.go)
- [topdown/copypropagation/copypropagation.go](topdown/copypropagation/copypropagation.go)
- [topdown/http.go](topdown/http.go)
- [topdown/query.go](topdown/query.go)
- [topdown/trace.go](topdown/trace.go)
- [v1/rego/rego.go](v1/rego/rego.go)
- [v1/rego/rego_bench_test.go](v1/rego/rego_bench_test.go)
- [v1/rego/rego_test.go](v1/rego/rego_test.go)
- [v1/server/authorizer/authorizer_test.go](v1/server/authorizer/authorizer_test.go)
- [v1/server/types/types.go](v1/server/types/types.go)
- [v1/topdown/copypropagation/copypropagation.go](v1/topdown/copypropagation/copypropagation.go)
- [v1/topdown/eval.go](v1/topdown/eval.go)
- [v1/topdown/eval_bench_test.go](v1/topdown/eval_bench_test.go)
- [v1/topdown/query.go](v1/topdown/query.go)
- [v1/topdown/save.go](v1/topdown/save.go)
- [v1/topdown/topdown_bench_test.go](v1/topdown/topdown_bench_test.go)
- [v1/topdown/topdown_partial_test.go](v1/topdown/topdown_partial_test.go)
- [v1/topdown/topdown_test.go](v1/topdown/topdown_test.go)
- [v1/topdown/trace_test.go](v1/topdown/trace_test.go)

</details>



This page documents OPA's partial evaluation (PE) system: what it does, how unknowns and inlining work, the copy propagation optimization, namespace handling, and the API surface for invoking it. For general query execution without unknowns see [Query Execution](#3.4). For the high-level `rego.New()` API that drives PE see [Rego API](#3.2). For the REST API endpoints that expose PE see [REST API](#4.4).

---

## What Partial Evaluation Does

Standard evaluation requires all inputs to be known before a query can be run. Partial evaluation relaxes this requirement: selected sub-trees of the policy (typically `input`) are declared **unknown**, and the evaluator produces a **residual policy** — a simplified version of the original that still needs to be evaluated once those unknowns become concrete.

The primary use cases are:

| Use Case | Why PE Helps |
|---|---|
| Repeated evaluation against changing `input` | Amortize the cost of policy compilation and data-dependent simplification |
| Compiling Rego to another target (e.g., SQL, WASM) | Produce a clean, simplified query for the target system |
| Sidecar / edge enforcement | Pre-compile a server-side policy; ship residual queries to edge nodes |
| Non-OPA consumers | Output residual policies that don't require OPA to execute |

---

## Core Concepts

### Unknowns

An *unknown* is a ref that the evaluator treats as opaque during PE. Rather than looking up its value, the evaluator records any expression that touches an unknown into the residual output.

By default, `input` is the only unknown. Callers can override this:

```go
rego.New(
    rego.Query("data.example.allow"),
    rego.Unknowns([]string{"input", "data.external"}),
)
```

Any sub-tree of `data` or `input` can be declared unknown. The evaluator resolves everything that is *not* unknown and leaves the rest in the residual.

### Save Set and Residual Queries

Internally the evaluator maintains a **save set** — the set of refs that must be treated as unknown. When an expression is evaluated:

- If it can be fully resolved against known data → result is inlined.
- If it touches a save-set ref → the expression is **saved** (emitted as a `SaveOp` trace event, [topdown/trace.go:29-31]()) and placed into the residual output.

The residual output is a `PartialQueries` value containing:
- **Queries** — a set of partially-evaluated `ast.Body` values; the conjunction of these must hold for the original query to be true.
- **Support** — zero or more `ast.Module` values containing support rules generated from policy rules that could not be fully evaluated.

Sources: [rego/rego.go:30-36](), [v1/rego/rego.go:58-61](), [topdown/trace.go:29-31]()

### Shallow Inlining

By default the evaluator fully inlines rules that depend on unknowns (performing aggressive inlining). **Shallow inlining** changes this: rules that themselves depend on unknown values are *not* inlined; only rules whose bodies are entirely known are simplified.

This produces a larger residual that retains the original rule structure, which is useful when the consumer needs recognizable policy shape (e.g., for audit or for systems that understand OPA rule names).

Enabled via the `rego.ShallowInlining(bool)` option.

### Copy Propagation

After PE the evaluator runs **copy propagation** to eliminate unnecessary intermediate variables from the residual queries.

**Without copy propagation:**
```rego
__local0__ = input.x; __local0__ > 1
```

**After copy propagation:**
```rego
input.x > 1
```

The `CopyPropagator` [topdown/copypropagation/copypropagation.go:28]() walks the residual queries and replaces variables that have a single binding with their bound term, preserving only variables that are *live* (i.e., used as ref heads after a built-in call).

Sources: [topdown/copypropagation/copypropagation.go:12-28](), [v1/topdown/eval.go:18-19]()

### Namespace Handling

Support rules generated during PE are placed into a **namespace** (a synthetic package path) to prevent collisions with real policy packages. The default namespace is `partial`.

Options:
- `EvalPartialNamespace(ns string)` — change the namespace [rego/rego.go:85-87]()
- `SkipPartialNamespace(yes bool)` — disable namespacing of policy-derived support rules; synthetic rules are still namespaced.

Sources: [v1/rego/rego.go:43-43](), [v1/rego/rego.go:105-105]()

---

## PE Pipeline

The diagram below bridges the natural language concept of "Saving" expressions to the `SaveOp` events and `saveSet` structures in the `topdown` package.

**Partial Evaluation Pipeline**

```mermaid
flowchart TD
    A["rego.New() with\nUnknowns / ShallowInlining"] --> B["PrepareForPartialEval()"]
    B --> C["topdown.eval\n(v1/topdown/eval.go)"]
    C --> D{"eval.unknown() checks\nagainst saveSet?"}
    D -- "No" --> E["Fully evaluate &\ninline result"]
    D -- "Yes" --> F["Emit SaveOp event\n(topdown/trace.go)"]
    E --> G["Continue evaluation"]
    F --> G
    G --> H["Collect residual\nPartialQueries"]
    H --> I["copypropagation.CopyPropagator\n(topdown/copypropagation)"]
    I --> J["Namespace support\nrules (v1/rego/rego.go)"]
    J --> K["PartialQueries returned\nto caller"]
```

Sources: [v1/topdown/eval.go:73-127](), [v1/rego/rego.go:58-61](), [topdown/copypropagation/copypropagation.go:12-28](), [topdown/trace.go:29-31]()

---

## API Reference

### Configuration Options (`rego.New`)

These options are set when constructing a `rego.Rego` and control PE behavior.

| Option | Description |
|---|---|
| `Unknowns` | Refs to treat as unknown (string form) |
| `ParsedUnknowns` | Refs to treat as unknown (parsed `ast.Term` form) |
| `ShallowInlining` | Prevent inlining of rules that depend on unknowns |
| `PartialNamespace` | Namespace for support rules (default: `"partial"`) |

### Eval-Time Options (`EvalOption`)

These are passed to `PreparedPartialQuery.Partial()` and override construction-time options.

| Option | Signature | Description |
|---|---|---|
| `EvalUnknowns` | `EvalUnknowns([]string)` | Override unknowns at eval time [rego/rego.go:91-93]() |
| `EvalParsedUnknowns` | `EvalParsedUnknowns([]*ast.Term)` | Override unknowns (parsed) [rego/rego.go:103-105]() |
| `EvalDisableInlining` | `EvalDisableInlining([]ast.Ref)` | Specific paths to exclude from inlining [rego/rego.go:97-99]() |
| `EvalPartialNamespace` | `EvalPartialNamespace(string)` | Override namespace [rego/rego.go:85-87]() |

---

## Key Types

The following diagram maps high-level API types to their internal implementation relationships.

**Type Relationships in Partial Evaluation**

```mermaid
classDiagram
    class Rego {
        +PrepareForPartialEval(ctx) PreparedPartialQuery
    }
    class PreparedPartialQuery {
        +Partial(ctx, opts...) PartialQueries
    }
    class PartialQueries {
        +Queries []ast.Body
        +Support []*ast.Module
    }
    class PartialResult {
        +Rego(opts...) Rego
    }
    class CopyPropagator {
        +New(livevars)
    }

    Rego ..> PreparedPartialQuery : "creates via PrepareForPartialEval"
    PreparedPartialQuery ..> PartialQueries : "executes via Partial()"
    PartialResult ..> Rego : "can generate new evaluator"
    PartialQueries ..> CopyPropagator : "optimized by"
```

Sources: [rego/rego.go:30-36](), [rego/rego.go:179-181](), [v1/rego/rego.go:58-61](), [v1/rego/rego.go:65-71]()

### `PartialQueries`
Aliased from `v1.PartialQueries` [rego/rego.go:32-32](). It contains the resulting `Queries` (slices of `ast.Body`) and `Support` modules generated from rules that could not be fully inlined [v1/rego/rego.go:58-61]().

### `PartialResult`
Aliased from `v1.PartialResult` [rego/rego.go:34-36](). This structure wraps the compiler and store. It provides a `.Rego()` method to return a new `rego.Rego` object that can be used to evaluate the residual policy once unknowns are available [v1/rego/rego.go:74-82]().

### `PreparedPartialQuery`
Aliased from `v1.PreparedPartialQuery` [rego/rego.go:179-181](). This is the prepared state for subsequent partial evaluations. It allows for faster repeated PE by pre-processing the query and modules.

### `IsPartialEvaluationNotEffectiveErr`
A helper function that returns true if partial evaluation did not result in any simplification of the policy [rego/rego.go:188-190]().

---

## `CopyPropagator` Implementation

The `CopyPropagator` is located in `topdown/copypropagation/copypropagation.go`. It implements an optimization to remove intermediate variables that are introduced during the evaluation of unknown paths.

**Cases where copy propagation cannot remove a variable:**
- The variable is used as a ref head after a built-in call (e.g., `sort(input, x); x[0] == 1`). Replacing `x[0]` with a complex expression is not legal Rego [topdown/copypropagation/copypropagation.go:23-27]().
- The variable is part of the `livevars` set provided during initialization [topdown/copypropagation/copypropagation.go:32-34]().

Sources: [topdown/copypropagation/copypropagation.go:12-34]()

---

## Trace Events During PE

During partial evaluation, the `topdown` engine emits specific events to the `QueryTracer`.

| Event Op | Constant | Meaning in PE |
|---|---|---|
| `SaveOp` | `topdown.SaveOp` | Emitted when an expression is saved to the residual [topdown/trace.go:29-31](). |
| `EvalOp` | `topdown.EvalOp` | Emitted when an expression is about to be evaluated [topdown/trace.go:23-24](). |
| `UnifyOp` | `topdown.UnifyOp` | Emitted when two terms are unified [topdown/trace.go:54-54](). |

Sources: [topdown/trace.go:13-56]()

---

# Page: Tracing and Debugging

# Tracing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debug/breakpoint.go](debug/breakpoint.go)
- [debug/debugger.go](debug/debugger.go)
- [debug/event.go](debug/event.go)
- [debug/frame.go](debug/frame.go)
- [debug/thread.go](debug/thread.go)
- [debug/variable.go](debug/variable.go)
- [rego/rego.go](rego/rego.go)
- [rego/rego_test.go](rego/rego_test.go)
- [topdown/builtins.go](topdown/builtins.go)
- [topdown/cache/cache.go](topdown/cache/cache.go)
- [topdown/copypropagation/copypropagation.go](topdown/copypropagation/copypropagation.go)
- [topdown/http.go](topdown/http.go)
- [topdown/query.go](topdown/query.go)
- [topdown/trace.go](topdown/trace.go)
- [v1/ast/check.go](v1/ast/check.go)
- [v1/ast/check_test.go](v1/ast/check_test.go)
- [v1/ast/env.go](v1/ast/env.go)
- [v1/ast/rego_v1.go](v1/ast/rego_v1.go)
- [v1/ast/strings.go](v1/ast/strings.go)
- [v1/ast/transform.go](v1/ast/transform.go)
- [v1/profiler/profiler.go](v1/profiler/profiler.go)
- [v1/profiler/profiler_test.go](v1/profiler/profiler_test.go)
- [v1/topdown/print.go](v1/topdown/print.go)
- [v1/topdown/template_string.go](v1/topdown/template_string.go)
- [v1/topdown/template_string_test.go](v1/topdown/template_string_test.go)
- [v1/types/types.go](v1/types/types.go)
- [v1/types/types_test.go](v1/types/types_test.go)

</details>



This page covers OPA's tracing and debugging subsystem: how query evaluation events are captured via the `QueryTracer` interface, how trace output is formatted and filtered, how `print()` statements work, how coverage is tracked with `cover.Cover`, and how the `profiler.Profiler` measures expression-level performance. It also introduces the experimental `debug` package which provides a DAP-style interface for interactive debugging.

---

## The QueryTracer Interface

The central abstraction is `QueryTracer`, defined in the `v1/topdown` package and re-exported from `topdown/trace.go`. Every component that observes evaluation — coverage, profiling, pretty-printing, custom inspection — implements this interface.

| Symbol | File | Description |
|--------|------|-------------|
| `QueryTracer` | [topdown/trace.go:71-73]() | Current tracer interface for top-down evaluation. |
| `Tracer` | [topdown/trace.go:65-68]() | Deprecated predecessor to `QueryTracer`. |
| `TraceConfig` | [topdown/trace.go:75-76]() | Configuration struct returned by a tracer to modify evaluator behavior. |
| `WrapLegacyTracer` | [topdown/trace.go:78-82]() | Adapts a `Tracer` to a `QueryTracer`. |

A `QueryTracer` implementation provides methods to receive events and configure the evaluator's verbosity. The evaluator calls `Config()` once per query to determine if it should emit expensive events like `IndexOp` or `UnifyOp`.

Sources: [topdown/trace.go:65-82]()

---

## Event Types

Each `Event` (re-exported at [topdown/trace.go:63]()) has an `Op` field. The evaluator emits a specific `Op` at each decision point during evaluation.

| `Op` Constant | When Emitted |
|---------------|-------------|
| `EnterOp` | A new query or rule body begins evaluation. |
| `EvalOp` | An individual expression is about to be evaluated. |
| `ExitOp` | A query or rule body evaluated to true. |
| `RedoOp` | A query or expression is retried during backtracking. |
| `FailOp` | An expression evaluated to false. |
| `SaveOp` | An expression was saved rather than evaluated (partial evaluation). |
| `DuplicateOp` | A query produced a duplicate result; search backtracks. |
| `NoteOp` | An expression invokes a tracing built-in function (e.g., `trace()`). |
| `IndexOp` | A rule index lookup match occurred. |
| `WasmOp` | A ref was resolved using an external Resolver. |
| `UnifyOp` | Two terms were unified (emits an equality expression). |
| `FailedAssertionOp` | A policy assertion failed. |

Sources: [topdown/trace.go:13-56]()

Each `Event` carries metadata including the AST `Node`, `Locals` (variable bindings), `Location` info, and `QueryID`/`ParentID` to reconstruct the call stack.

Sources: [topdown/trace.go:62-63]()

---

## Event Flow and System Architecture

**QueryTracer implementations and their consumers:**

```mermaid
flowchart TD
    Eval["topdown.Query (topdown/query.go)"] -->|"TraceEvent(Event)"| QT["QueryTracer interface"]
    QT -->|implements| BT["BufferTracer\n(topdown/trace.go)"]
    QT -->|implements| COV["cover.Cover\n(v1/cover/cover.go)"]
    QT -->|implements| PROF["profiler.Profiler\n(v1/profiler/profiler.go)"]
    QT -->|implements| CUSTOM["user-defined QueryTracer"]
    
    BT -->|"[]*Event"| PT["PrettyTrace / PrettyTraceWithLocation"]
    PT --> W["io.Writer"]
    
    COV --> CR["cover.Report"]
    PROF --> PR["profiler.Report"]
```

Sources: [topdown/trace.go:84-101](), [topdown/query.go:15-24](), [rego/rego.go:77-80]()

---

## BufferTracer and Formatting

`BufferTracer` ([topdown/trace.go:84-91]()) is the standard in-memory tracer. It accumulates all events into a `[]*Event` slice. OPA provides several functions to format these traces for human consumption.

| Function | Description |
|----------|-------------|
| `PrettyTrace(w, trace)` | Formats trace to writer. |
| `PrettyTraceWithLocation(w, trace)` | Includes source location information. |
| `PrettyTraceWithOpts(w, trace, opts)` | Advanced formatting via `PrettyTraceOptions`. |
| `PrettyEvent(w, e, opts)` | Formats a single event. |

Sources: [topdown/trace.go:93-113]()

---

## Enabling Tracing via the Rego API

Tracing is configured via `rego.EvalOption` functions passed to `rego.New()` or `PreparedEvalQuery.Eval()`.

| Option | File | Description |
|--------|------|-------------|
| `EvalQueryTracer(t)` | [rego/rego.go:78-80]() | Configures a tracer for evaluation. |
| `EvalRuleIndexing(bool)` | [rego/rego.go:109-111]() | Disable indexing to see all candidate rules in trace. |
| `EvalEarlyExit(bool)` | [rego/rego.go:115-117]() | Disable early exit to see full evaluation of all branches. |

Sources: [rego/rego.go:70-117]()

---

## Print Statements

The `print()` built-in allows policies to output messages without affecting evaluation logic. This requires a `print.Hook` to be registered.

| Symbol | File | Description |
|--------|------|-------------|
| `EvalPrintHook(ph)` | [rego/rego.go:165-167]() | Sets the `print.Hook` for an evaluation. |
| `print.Hook` | [rego/rego.go:165]() | Interface for handling `print()` output. |

Sources: [rego/rego.go:165-167]()

---

## Experimental Debug Package

The `debug` package provides a more interactive debugging experience, supporting concepts like threads, stack frames, and breakpoints, similar to the Debug Adapter Protocol (DAP).

| Component | File | Description |
|-----------|------|-------------|
| `Debugger` | [debug/debugger.go]() | High-level interface for managing debug sessions. |
| `Session` | [debug/debugger.go]() | Represents an active debugging context. |
| `Thread` | [debug/thread.go:14]() | Represents a single execution flow. |
| `Scope` | [debug/thread.go:17]() | Represents variable state within a stack frame. |
| `Breakpoint` | [debug/breakpoint.go]() | Defines locations where execution should pause. |

Sources: [debug/thread.go:11-17]()

---

## Code Entity Space Mapping

**Associating evaluation state with tracing entities:**

```mermaid
flowchart LR
    subgraph "Topdown Evaluation"
        Query["topdown.Query"]
        Builtin["topdown.BuiltinContext"]
    end

    subgraph "Tracing Entities"
        Event["topdown.Event"]
        Op["topdown.Op"]
        QT["topdown.QueryTracer"]
    end

    subgraph "Debug Space"
        Thread["debug.Thread"]
        Frame["debug.StackFrame"]
        Scope["debug.Scope"]
    end

    Query -- emits --> Event
    Builtin -- provides context to --> Op
    Event -- contains --> Op
    QT -- receives --> Event
    
    Thread -- contains --> Frame
    Frame -- provides --> Scope
```

Sources: [topdown/trace.go:13-73](), [topdown/query.go:15-24](), [debug/thread.go:11-17]()

---

## Performance Profiling and Coverage

OPA includes specialized `QueryTracer` implementations for performance and quality analysis.

- **Profiler**: `profiler.Profiler` ([v1/profiler/profiler.go]()) tracks time spent in expressions.
- **Coverage**: `cover.Cover` (used in `opa test`) tracks which lines were executed.

| Feature | Tracer Implementation | Output Type |
|---------|-----------------------|-------------|
| Profiling | `profiler.Profiler` | `profiler.Report` |
| Coverage | `cover.Cover` | `cover.Report` |

Sources: [rego/rego.go:56-58](), [v1/profiler/profiler.go:13]()

---

# Page: Server and Runtime

# Server and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/run.go](cmd/run.go)
- [cmd/run_test.go](cmd/run_test.go)
- [logging/logging.go](logging/logging.go)
- [logging/test/test.go](logging/test/test.go)
- [repl/repl.go](repl/repl.go)
- [repl/repl_test.go](repl/repl_test.go)
- [runtime/logging.go](runtime/logging.go)
- [runtime/runtime.go](runtime/runtime.go)
- [server/buffer.go](server/buffer.go)
- [server/server.go](server/server.go)
- [server/types/types.go](server/types/types.go)
- [server/writer/writer.go](server/writer/writer.go)
- [test/e2e/testing.go](test/e2e/testing.go)
- [v1/config/config.go](v1/config/config.go)
- [v1/plugins/plugins.go](v1/plugins/plugins.go)
- [v1/plugins/plugins_test.go](v1/plugins/plugins_test.go)
- [v1/runtime/runtime.go](v1/runtime/runtime.go)
- [v1/runtime/runtime_test.go](v1/runtime/runtime_test.go)
- [v1/server/server.go](v1/server/server.go)
- [v1/server/server_test.go](v1/server/server_test.go)
- [v1/test/e2e/h2c/h2c_test.go](v1/test/e2e/h2c/h2c_test.go)
- [v1/test/e2e/metrics/metrics_test.go](v1/test/e2e/metrics/metrics_test.go)
- [v1/util/read_gzip_body.go](v1/util/read_gzip_body.go)
- [v1/util/read_gzip_body_test.go](v1/util/read_gzip_body_test.go)

</details>



This document provides detailed information about OPA's Server and Runtime components, which form the core operational infrastructure for the Open Policy Agent. It covers how OPA operates in both server mode (exposing HTTP APIs) and interactive mode (REPL), along with the underlying runtime that powers both modes.

For details on server-specific logic, see [Server Architecture](#4.1). For runtime management and startup, see [Runtime System](#4.2). For interactive usage, see [Read-Eval-Print Loop (REPL)](#4.3). For API specifications, see [REST API](#4.4). For security setup, see [Security Configuration](#4.5).

## Overview

The Server and Runtime components of OPA provide the foundation for running policy engines, either as an interactive shell or as a server exposing policy APIs. These components handle:

- Starting OPA in server or REPL mode [cmd/run.go:75-94]()
- Managing the lifecycle of OPA instances [runtime/runtime.go:33-40]()
- Plugin registration and orchestration [runtime/runtime.go:14-20]()
- HTTP API exposure and routing [v1/server/server.go:112-157]()
- Authentication and authorization [server/server.go:11-30]()
- Health monitoring and diagnostics [v1/server/server.go:83-95]()

Sources: [server/server.go:1-65](), [runtime/runtime.go:1-40](), [cmd/run.go:71-213]()

## Architecture

The Server and Runtime architecture consists of several interconnected components that work together to provide OPA's functionality.

### Component Relationship

The following diagram bridges the high-level system components to the specific code entities that implement them.

```mermaid
flowchart TD
    subgraph "CLI Entrypoint"
        RUN["cmd.initRun()"]
    end

    subgraph "Runtime Layer"
        RT["v1/runtime.Runtime"]
        RP["v1/runtime.Params"]
        PM["v1/plugins.Manager"]
    end

    subgraph "Execution Modes"
        SVR["v1/server.Server"]
        RPL["v1/repl.REPL"]
    end

    RUN -- "Configures" --> RP
    RP -- "Initializes" --> RT
    RT -- "Owns" --> PM
    RT -- "Starts (Server Mode)" --> SVR
    RT -- "Starts (REPL Mode)" --> RPL

    SVR -- "Uses" --> PM
    RPL -- "Uses" --> STORE["v1/storage.Store"]
```

Sources: [cmd/run.go:71-75](), [runtime/runtime.go:33-40](), [v1/runtime/runtime.go:108-182](), [v1/server/server.go:112-157](), [repl/repl.go:19-26]()

### Runtime Component

The Runtime component represents a single OPA instance. It is responsible for initializing the engine, loading policies/data, and managing plugins. The main entry point is `runtime.Runtime` [runtime/runtime.go:33-34](), which delegates to the `v1/runtime` implementation.

```mermaid
classDiagram
    class Runtime {
        +Store storage.Store
        +Manager *plugins.Manager
        +Params Params
        +NewRuntime(ctx, params)
    }
    
    class Params {
        +ID string
        +Addrs *[]string
        +Authentication AuthenticationScheme
        +Authorization AuthorizationScheme
        +Certificate *tls.Certificate
        +Paths []string
        +BundleMode bool
        +Watch bool
    }
    
    Runtime --> Params : initialized with
```

Sources: [runtime/runtime.go:22-40](), [v1/runtime/runtime.go:108-182]()

### Server Component

The Server component [server/server.go:48]() exposes OPA via HTTP. It handles API routing, authentication (Token, TLS), and authorization (Basic). The `server.Server` struct contains the primary HTTP `Handler` and a `DiagnosticHandler` for health/metrics [v1/server/server.go:112-114]().

For details, see [Server Architecture](#4.1).

Sources: [server/server.go:11-48](), [v1/server/server.go:112-157]()

### REPL Component

The REPL (Read-Eval-Print Loop) provides an interactive shell [repl/repl.go:5-9](). It is created via `repl.New` [repl/repl.go:23-26]() and allows for one-shot execution of Rego queries against a storage backend [repl/repl_test.go:102-103]().

For details, see [Read-Eval-Print Loop (REPL)](#4.3).

Sources: [repl/repl.go:19-26](), [repl/repl_test.go:17-123]()

## Startup Flow

When the `opa run` command is executed, the system follows a specific sequence to transition from CLI parameters to a running engine.

```mermaid
sequenceDiagram
    participant CLI as "cmd.initRun"
    participant RT as "v1/runtime.NewRuntime"
    participant PM as "v1/plugins.Manager"
    participant SVR as "v1/server.New"

    CLI->>RT: NewRuntime(ctx, Params)
    RT->>PM: NewManager(config, id, store)
    Note over PM: Load Plugins (Bundle, Logs, etc.)
    
    alt Server Mode (-s)
        CLI->>SVR: server.New()
        SVR->>SVR: Init(ctx)
        Note over SVR: Register HTTP Handlers
    else REPL Mode
        CLI->>RT: StartREPL(ctx)
    end
```

Sources: [cmd/run.go:71-128](), [runtime/runtime.go:38-40](), [v1/runtime/runtime.go:392-410](), [v1/server/server.go:187-196]()

## Server Mode and REST API

When running as a server, OPA exposes a REST API for policy management and data evaluation. These endpoints are mapped to internal handler names for metrics tracking [server/server.go:33-45]().

| API Endpoint | Purpose | Handler Constant |
| :--- | :--- | :--- |
| `/v1/data` | Policy evaluation / Data access | `PromHandlerV1Data` |
| `/v1/policies` | Policy management | `PromHandlerV1Policies` |
| `/v1/query` | Ad-hoc query execution | `PromHandlerV1Query` |
| `/v1/compile` | Partial evaluation / Compilation | `PromHandlerV1Compile` |
| `/health` | Health checks | `PromHandlerHealth` |

For details, see [REST API](#4.4).

Sources: [server/server.go:33-45](), [server/types/types.go:53-169](), [v1/server/server.go:85-95]()

## Security and Configuration

OPA's security model is built into the server and runtime initialization. It supports:

- **Authentication**: Determining client identity via `AuthenticationToken` or `AuthenticationTLS` [server/server.go:11-20]().
- **Authorization**: Controlling access to the OPA API via `AuthorizationBasic` [server/server.go:22-30]().
- **TLS**: Encrypting traffic and verifying clients using `TLSConfig` [server/server.go:54-57]().

The `Params` struct in the runtime [v1/runtime/runtime.go:108-182]() acts as the primary container for these security settings during the bootstrap process.

For details, see [Security Configuration](#4.5).

Sources: [server/server.go:11-30](), [v1/runtime/runtime.go:124-150](), [cmd/run.go:60-69]()

## Runtime Management

The runtime manages the lifecycle of the engine, including:
- **File Watching**: Automatically reloading policies when files change on disk [v1/runtime/runtime.go:171-176]().
- **Plugin Lifecycle**: Starting and stopping plugins via the `plugins.Manager` [v1/plugins/plugins.go:191-205]().
- **Storage Backend**: Initializing the data store (defaults to `inmem`) [v1/runtime/runtime.go:101-105]().

For details, see [Runtime System](#4.2) and [Plugin System](#7).

Sources: [runtime/runtime.go:14-20](), [v1/runtime/runtime.go:108-182](), [v1/plugins/plugins.go:88-109]()

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/run.go](cmd/run.go)
- [cmd/run_test.go](cmd/run_test.go)
- [logging/logging.go](logging/logging.go)
- [logging/test/test.go](logging/test/test.go)
- [plugins/server/decoding/config.go](plugins/server/decoding/config.go)
- [repl/repl.go](repl/repl.go)
- [repl/repl_test.go](repl/repl_test.go)
- [runtime/logging.go](runtime/logging.go)
- [runtime/runtime.go](runtime/runtime.go)
- [server/authorizer/authorizer.go](server/authorizer/authorizer.go)
- [server/buffer.go](server/buffer.go)
- [server/handlers/decoding.go](server/handlers/decoding.go)
- [server/identifier/certs.go](server/identifier/certs.go)
- [server/identifier/identifier.go](server/identifier/identifier.go)
- [server/identifier/tls.go](server/identifier/tls.go)
- [server/identifier/token.go](server/identifier/token.go)
- [server/server.go](server/server.go)
- [server/types/types.go](server/types/types.go)
- [server/writer/writer.go](server/writer/writer.go)
- [test/e2e/testing.go](test/e2e/testing.go)
- [util/decoding/context.go](util/decoding/context.go)
- [util/read_gzip_body.go](util/read_gzip_body.go)
- [v1/config/config.go](v1/config/config.go)
- [v1/plugins/plugins.go](v1/plugins/plugins.go)
- [v1/plugins/plugins_test.go](v1/plugins/plugins_test.go)
- [v1/runtime/runtime.go](v1/runtime/runtime.go)
- [v1/runtime/runtime_test.go](v1/runtime/runtime_test.go)
- [v1/server/server.go](v1/server/server.go)
- [v1/server/server_test.go](v1/server/server_test.go)
- [v1/test/e2e/h2c/h2c_test.go](v1/test/e2e/h2c/h2c_test.go)
- [v1/test/e2e/metrics/metrics_test.go](v1/test/e2e/metrics/metrics_test.go)
- [v1/util/read_gzip_body.go](v1/util/read_gzip_body.go)
- [v1/util/read_gzip_body_test.go](v1/util/read_gzip_body_test.go)

</details>



## Purpose and Scope

This page documents the OPA HTTP server implementation centered around the `server.Server` type. It covers authentication and authorization schemes, TLS configuration, HTTP handler registration, the middleware stack, and metrics integration.

- For the full runtime startup lifecycle and plugin management, see [Runtime System](4.2).
- For REST API endpoint details and request/response formats, see [REST API](4.4).
- For security configuration details (token policies, certificate management), see [Security Configuration](4.5).

---

## Package Layout

| Package path | Key file | Role |
|---|---|---|
| `server` | [server/server.go:1-65]() | Compatibility shim; re-exports `v1/server` types via type aliases. |
| `v1/server` | [v1/server/server.go:1-192]() | Core HTTP server implementation and router logic. |
| `server/types` | [server/types/types.go:1-190]() | Request/response types and error codes. |
| `runtime` | [runtime/logging.go:1-21]() | Compatibility shim for HTTP logging middleware. |
| `v1/runtime` | [v1/runtime/runtime.go:108-200]() | `Params` struct defining server configuration. |

The `server` package at the repo root is a thin shim. Every exported symbol is a type alias or forwarding call to `v1/server`. For example, `server.New()` simply calls `v1.New()`.

Sources: [server/server.go:1-65](), [v1/server/server.go:1-192]()

---

## Core Types

| Type | Location | Description |
|---|---|---|
| `Server` | [server/server.go:48]() | Main OPA HTTP server struct, wrapping a router and listener state. |
| `Metrics` | [server/server.go:51-52]() | Interface for recording per-handler HTTP metrics and instrumenting handlers. |
| `TLSConfig` | [server/server.go:54-57]() | TLS cert/key file paths used to configure file watchers for reloading. |
| `Loop` | [server/server.go:60-61]() | A function type representing an active listening loop. |
| `Params` | [runtime/runtime.go:23]() | Configuration parameters for the OPA instance, including server settings. |

**Core Entity Relationships:**

```mermaid
graph TD
    subgraph "Code Entity Space"
        RT["runtime.Runtime\n(runtime/runtime.go)"]
        SRV["server.Server\n(server/server.go)"]
        V1SRV["v1.Server\n(v1/server/server.go)"]
        PARAMS["runtime.Params\n(v1/runtime/runtime.go)"]
        METRICS["server.Metrics\n(v1/server/server.go)"]
    end

    RT -->|"contains"| SRV
    SRV -->|"aliased to"| V1SRV
    RT -->|"initialized with"| PARAMS
    V1SRV -->|"uses"| METRICS
    PARAMS -->|"configures"| V1SRV
```

Sources: [server/server.go:47-65](), [runtime/runtime.go:33-40](), [v1/runtime/runtime.go:108-190]()

---

## Authentication Schemes

`AuthenticationScheme` determines how client identities are established. This is configured via the `Authentication` field in `runtime.Params`.

| Constant | Value | Description |
|---|---|---|
| `AuthenticationOff` | `0` | No authentication; all requests are anonymous. |
| `AuthenticationToken` | `1` | Bearer token validation via OPA policy. |
| `AuthenticationTLS` | `2` | Mutual TLS; client certificate establishes identity. |

Sources: [server/server.go:11-20](), [v1/server/server.go:62-71](), [v1/runtime/runtime.go:125-126]()

---

## Authorization Schemes

`AuthorizationScheme` controls access control after identity is established.

| Constant | Value | Description |
|---|---|---|
| `AuthorizationOff` | `0` | No authorization; all authenticated requests allowed. |
| `AuthorizationBasic` | `1` | Evaluates `data.system.authz.allow` for each request. |

Sources: [server/server.go:22-30](), [v1/server/server.go:73-81](), [v1/runtime/runtime.go:128-129]()

---

## TLS Configuration

The server supports dynamic TLS certificate reloading and minimum version enforcement.

| Parameter | Source | Description |
|---|---|---|
| `MinTLSVersion` | [v1/runtime/runtime.go:149]() | Minimum TLS version (default 1.2). |
| `CertificateFile` | [v1/runtime/runtime.go:138]() | Path to the server certificate. |
| `CertificateRefresh`| [v1/runtime/runtime.go:140]() | Interval to check for certificate changes on disk. |
| `CipherSuites` | [v1/server/server.go:152]() | Allowed TLS cipher suites. |

Supported versions include `tls.VersionTLS10` through `tls.VersionTLS13`.

Sources: [v1/server/server.go:104-105](), [v1/runtime/runtime.go:130-152]()

---

## HTTP Handler Registration

OPA uses specific labels for Prometheus metrics to categorize HTTP traffic. These labels are mapped to routes during server initialization.

**Route to Metric Label Mapping:**

```mermaid
graph TD
    subgraph "API Routes"
        R1["/v1/data"]
        R2["/v1/query"]
        R3["/v1/policies"]
        R4["/health"]
    end

    subgraph "PromHandler Labels"
        L1["PromHandlerV1Data"]
        L2["PromHandlerV1Query"]
        L3["PromHandlerV1Policies"]
        L4["PromHandlerHealth"]
    end

    R1 --> L1
    R2 --> L2
    R3 --> L3
    R4 --> L4
```

| Label Constant | Path / Role |
|---|---|
| `PromHandlerV1Data` | `/v1/data` |
| `PromHandlerV1Query` | `/v1/query` |
| `PromHandlerV1Policies` | `/v1/policies` |
| `PromHandlerV1Compile` | `/v1/compile` |
| `PromHandlerHealth` | `/health` |
| `PromHandlerAPIAuthz` | Internal authorization checks |

Sources: [server/server.go:33-45](), [v1/server/server.go:83-95]()

---

## Metrics Integration

The `Metrics` interface allows the server to record performance data. The implementation typically instruments handlers to track duration and request counts.

- **`RegisterEndpoints`**: Registers the `/metrics` endpoint with the server's router.
- **`InstrumentHandler`**: Wraps an `http.Handler` with middleware that records latency and status codes using the provided label.

Sources: [server/server.go:51-52](), [v1/server/server.go:159-164]()

---

## Error Response Format

The server returns structured error responses using the `ErrorV1` type.

```go
type ErrorV1 struct {
    Code    string   `json:"code"`
    Message string   `json:"message"`
    Errors  []any    `json:"errors,omitempty"`
}
```

Common error codes defined in `server/types` include:
- `CodeInternal`: [server/types/types.go:16]()
- `CodeEvaluation`: [server/types/types.go:17]()
- `CodeUnauthorized`: [server/types/types.go:18]()
- `CodeResourceNotFound`: [server/types/types.go:21]()

Sources: [server/types/types.go:14-24](), [server/types/types.go:27-32]()

---

## Server Initialization

The server is initialized via `New()` and the `Init()` method. `Init()` sets up the internal routers and hooks.

```mermaid
sequenceDiagram
    participant R as Runtime
    participant S as Server
    participant M as Metrics

    R->>S: New()
    R->>S: Init(ctx)
    S->>S: initRouters(ctx)
    S->>M: RegisterEndpoints(registrar)
    S->>S: Setup pprof (if enabled)
```

Sources: [server/server.go:63-65](), [v1/server/server.go:187-197]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/run.go](cmd/run.go)
- [cmd/run_test.go](cmd/run_test.go)
- [logging/logging.go](logging/logging.go)
- [logging/test/test.go](logging/test/test.go)
- [repl/repl.go](repl/repl.go)
- [repl/repl_test.go](repl/repl_test.go)
- [runtime/logging.go](runtime/logging.go)
- [runtime/runtime.go](runtime/runtime.go)
- [server/buffer.go](server/buffer.go)
- [server/server.go](server/server.go)
- [server/types/types.go](server/types/types.go)
- [server/writer/writer.go](server/writer/writer.go)
- [test/e2e/testing.go](test/e2e/testing.go)
- [v1/config/config.go](v1/config/config.go)
- [v1/logging/buffered_logger.go](v1/logging/buffered_logger.go)
- [v1/logging/buffered_logger_test.go](v1/logging/buffered_logger_test.go)
- [v1/logging/logging.go](v1/logging/logging.go)
- [v1/logging/test/test.go](v1/logging/test/test.go)
- [v1/plugins/logs/logger_plugin_integration_test.go](v1/plugins/logs/logger_plugin_integration_test.go)
- [v1/plugins/plugins.go](v1/plugins/plugins.go)
- [v1/plugins/plugins_test.go](v1/plugins/plugins_test.go)
- [v1/runtime/logging.go](v1/runtime/logging.go)
- [v1/runtime/runtime.go](v1/runtime/runtime.go)
- [v1/runtime/runtime_test.go](v1/runtime/runtime_test.go)
- [v1/server/server.go](v1/server/server.go)
- [v1/server/server_test.go](v1/server/server_test.go)
- [v1/test/e2e/h2c/h2c_test.go](v1/test/e2e/h2c/h2c_test.go)
- [v1/test/e2e/metrics/metrics_test.go](v1/test/e2e/metrics/metrics_test.go)
- [v1/util/read_gzip_body.go](v1/util/read_gzip_body.go)
- [v1/util/read_gzip_body_test.go](v1/util/read_gzip_body_test.go)

</details>



This page documents the `runtime` package, which is the top-level orchestrator for a running OPA instance. It covers the `Runtime` struct, the `Params` configuration object, startup sequences for both server and REPL modes, plugin lifecycle management, and file watching.

- For the HTTP server itself (`server.Server`), see [Server Architecture](#4.1).
- For the interactive shell, see [Read-Eval-Print Loop (REPL)](#4.3).
- For the plugin framework (`plugins.Manager`, `Plugin`, `Factory`), see [Plugin Architecture](#7.1).
- For configuration file loading and overrides, see [Configuration Loading](#9.1).

---

## Overview

The `runtime` package provides the `Runtime` type, which acts as the root container for one OPA process. It owns:

- The `plugins.Manager` (plugin lifecycle, shared storage, compiler)
- The loaded configuration (from file + CLI overrides)
- The set of listening addresses
- References to all built-in and custom plugins

The package-level `runtime/runtime.go` shim re-exports everything from the versioned `v1/runtime` package.

**Runtime Diagram: Core Types and Entry Points**

```mermaid
graph TD
    A["runtime.NewRuntime(ctx, Params)"] --> B["runtime.Runtime"]
    B --> C["plugins.Manager"]
    B --> D["rt.Serve(ctx)"]
    B --> E["rt.StartREPL(ctx)"]
    C --> F["storage.Store"]
    C --> G["ast.Compiler"]
    C --> H["Plugin instances"]
    D --> I["server.Server"]
    E --> J["repl.REPL"]
```

Sources: [runtime/runtime.go:33-40](), [v1/runtime/runtime.go:34-65]()

---

## The `Params` Struct

`Params` is the single configuration object passed to `NewRuntime`. It is populated entirely before `NewRuntime` is called. `NewParams()` returns a zero-value struct with sensible defaults.

| Field | Type | Purpose |
|---|---|---|
| `ID` | `string` | Globally unique identifier for this OPA instance |
| `Addrs` | `*[]string` | HTTP listening addresses (e.g. `localhost:8181`) |
| `DiagnosticAddrs` | `*[]string` | Read-only diagnostic addresses (health, metrics only) |
| `H2CEnabled` | `bool` | Enable HTTP/2 cleartext |
| `Authentication` | `server.AuthenticationScheme` | `off`, `token`, or `tls` |
| `Authorization` | `server.AuthorizationScheme` | `off` or `basic` |
| `Certificate` | `*tls.Certificate` | Loaded TLS certificate |
| `CertificateFile` | `string` | Path to TLS certificate file |
| `CertificateKeyFile` | `string` | Path to TLS private key file |
| `CertificateRefresh` | `time.Duration` | Cert reload period (file watching) |
| `CertPool` | `*x509.CertPool` | CA certificate pool |
| `CertPoolFile` | `string` | Path to CA certificate file |
| `MinTLSVersion` | `uint16` | Minimum TLS version |
| `HistoryPath` | `string` | REPL history file path |
| `OutputFormat` | `string` | REPL output format (`pretty`, `json`) |
| `Paths` | `[]string` | Policy/data paths to load at startup |
| `Filter` | `loader.Filter` | File exclusion function |
| `BundleMode` | `bool` | Treat paths as bundles |
| `Watch` | `bool` | Enable filesystem watch for hot-reload |
| `ErrorLimit` | `int` | Maximum compile errors to report |
| `PprofEnabled` | `bool` | Expose pprof endpoints |
| `DecisionIDFactory` | `func() string` | Factory for Data API decision IDs |
| `Logging` | `LoggingConfig` | Log level, format, timestamp format |

Sources: [v1/runtime/runtime.go:108-189](), [runtime/runtime.go:22-31]()

---

## `LoggingConfig`

`LoggingConfig` is a sub-struct embedded in `Params` that controls OPA's structured logger.

| Field | Values |
|---|---|
| `Level` | `debug`, `info`, `error` |
| `Format` | `text`, `json`, `json-pretty` |
| `TimestampFormat` | Any Go time layout string |

Sources: [v1/runtime/runtime.go:192-196](), [runtime/runtime.go:25-26]()

---

## Startup Sequence

The `opa run` CLI command drives the full startup through `cmd/run.go`. It initializes parameters and invokes the runtime creation.

**Startup Sequence Diagram**

```mermaid
sequenceDiagram
    participant CLI as "cmd/run.go"
    participant RT as "runtime.NewRuntime()"
    participant MGR as "plugins.Manager"
    participant SRV as "v1/server.New()"

    CLI->>RT: "NewRuntime(ctx, Params)"
    RT->>MGR: "New(rawConfig, id, store, opts...)"
    MGR->>MGR: "load config, init plugins"
    RT-->>CLI: "*Runtime"
    CLI->>SRV: "server.New() (if -s flag set)"
```

Sources: [cmd/run.go:60-70](), [runtime/runtime.go:38-40](), [server/server.go:62-65]()

---

## Plugin Registration

Custom plugins must be registered before `NewRuntime` is called, using `runtime.RegisterPlugin`. The function is idempotent and stores factories in a global map.

```go
runtime.RegisterPlugin(name string, factory plugins.Factory)
```

**Plugin Registration and Instantiation**

```mermaid
flowchart LR
    A["runtime.RegisterPlugin(name, factory)"] --> B["registeredPlugins map"]
    C["runtime.NewRuntime(ctx, Params)"] --> D["plugins.Manager"]
    B --> D
    D --> E["Factory.Validate(config)"]
    E --> F["Factory.New(manager, config)"]
    F --> G["Plugin instance"]
```

Sources: [v1/runtime/runtime.go:88-96](), [runtime/runtime.go:14-20](), [v1/plugins/plugins.go:88-91]()

---

## The `plugins.Manager`

The `plugins.Manager` is the shared hub through which all plugins interact with OPA internals. It is created inside `NewRuntime` and exposed on `Runtime.Manager`.

| Capability | Description |
|---|---|
| `storage.Store` | Shared in-memory or disk-backed policy/data store |
| `Config` | Distributes parsed config sections to each plugin |
| `ID` | Unique instance identifier |
| `compiler` | Shared compiled policy state |

Sources: [v1/plugins/plugins.go:191-203]()

---

## Built-in Plugins Initialized by the Runtime

The runtime utilizes a set of built-in plugins for core management functions.

| Plugin | Package | Purpose |
|---|---|---|
| Bundle | `v1/plugins/bundle` | Downloads and activates policy bundles |
| Status | `v1/plugins/status` | Reports OPA state to external endpoints |
| Decision Logs | `v1/plugins/logs` | Buffers and uploads decision log events |
| Discovery | `v1/plugins/discovery` | Downloads config bundles to reconfigure OPA |

Sources: [v1/runtime/runtime.go:52-55](), [v1/server/server.go:41-45]()

---

## File Watching

When `Params.Watch` is `true`, the runtime monitors paths for filesystem changes using `fsnotify`. On detecting a change, it reloads the affected policies and data files into the store. This behavior is typically used during development.

Sources: [v1/runtime/runtime.go:171-175](), [v1/runtime/runtime_test.go:54-83]()

---

## Diagnostic Address

`DiagnosticAddrs` is a separate set of listening addresses (configured via `Params`) that expose read-only diagnostic APIs like `/health` and `/metrics`. This separation allows securing the main policy API while leaving diagnostics accessible to monitoring systems.

Sources: [v1/runtime/runtime.go:116-118](), [v1/server/server.go:114-118]()

---

## Versioned Package Delegation

The `runtime` package at the root is a thin compatibility shim. All substantive logic resides in `v1/runtime`. This mirrors the pattern used throughout the OPA codebase.

```mermaid
graph LR
    A["runtime.NewRuntime()"] --> B["v1/runtime.NewRuntime()"]
    C["runtime.RegisterPlugin()"] --> D["v1/runtime.RegisterPlugin()"]
    E["runtime.Params"] --> F["v1/runtime.Params (type alias)"]
    G["runtime.Runtime"] --> H["v1/runtime.Runtime (type alias)"]
```

Sources: [runtime/runtime.go:11-40](), [runtime/logging.go:11-21]()

---

# Page: Read-Eval-Print Loop (REPL)

# Read-Eval-Print Loop (REPL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/run.go](cmd/run.go)
- [cmd/run_test.go](cmd/run_test.go)
- [logging/logging.go](logging/logging.go)
- [logging/test/test.go](logging/test/test.go)
- [repl/repl.go](repl/repl.go)
- [repl/repl_test.go](repl/repl_test.go)
- [runtime/logging.go](runtime/logging.go)
- [runtime/runtime.go](runtime/runtime.go)
- [server/buffer.go](server/buffer.go)
- [server/server.go](server/server.go)
- [server/types/types.go](server/types/types.go)
- [server/writer/writer.go](server/writer/writer.go)
- [test/e2e/testing.go](test/e2e/testing.go)
- [v1/ast/performance.go](v1/ast/performance.go)
- [v1/ast/performance_test.go](v1/ast/performance_test.go)
- [v1/rego/plugins_test.go](v1/rego/plugins_test.go)
- [v1/repl/repl.go](v1/repl/repl.go)
- [v1/repl/repl_test.go](v1/repl/repl_test.go)

</details>



This page documents the OPA interactive shell (REPL): how it is structured internally, how it processes input, what commands it supports, and how it can be embedded as a library. For information about starting the REPL from the command line via `opa run`, see [CLI Overview](#5.1). For information about the runtime that launches the REPL, see [Runtime System](#4.2).

---

## Purpose

The REPL provides an interactive prompt for evaluating Rego expressions, defining rules incrementally, and inspecting the storage layer without running OPA as a full HTTP server. It is the mode selected when `opa run` is invoked without the `--server` flag.

---

## Package Structure

The REPL lives in two packages that follow OPA's v0/v1 compatibility split:

| Package | File | Role |
|---|---|---|
| `v1/repl` | [v1/repl/repl.go]() | Full implementation |
| `repl` | [repl/repl.go]() | Public API shim; delegates to `v1/repl` and sets `DefaultRegoVersion` |

The `repl.REPL` type is a type alias for `v1.REPL` [repl/repl.go:20-20](). The shim's `New` function calls `v1.New(…).WithRegoVersion(ast.DefaultRegoVersion)` so that the public API matches the current default Rego version [repl/repl.go:23-26]().

Sources: [repl/repl.go:1-27](), [v1/repl/repl.go:1-17]()

---

## How the REPL Starts

**Diagram: REPL startup path from CLI to interactive loop**

```mermaid
flowchart TD
    A["\"opa run\" (cmd/run.go)"] --> B["initRuntime()"]
    B --> C["runtime.NewRuntime(ctx, params)"]
    A --> D["startRuntime(ctx, rt, serverMode=false)"]
    D --> E["rt.StartREPL(ctx)"]
    E --> F["repl.New(store, historyPath, output, outputFormat, errLimit, banner)"]
    F --> G["v1/repl.New(...).WithRegoVersion(DefaultRegoVersion)"]
    G --> H["REPL.Loop(ctx)"]
    H --> I["liner (peterh/liner)"]
    H --> J["REPL.OneShot(ctx, line)"]
```

Sources: [cmd/run.go:82-83](), [runtime/runtime.go:38-40](), [repl/repl.go:23-26]()

The `run` command starts an instance of the OPA runtime [cmd/run.go:88-89](). When started as a shell, users can define rules and evaluate expressions interactively [cmd/run.go:91-92](). The default history file is `.opa_history` [cmd/run.go:31-31]().

---

## The `REPL` Struct

**Diagram: `REPL` struct fields and their dependency packages**

```mermaid
classDiagram
    class REPL {
        +io.Writer output
        +io.Writer stderr
        +storage.Store store
        +ast.Term runtime
        +map~string~ast.Module~ modules
        +string currentModuleID
        +[]string buffer
        +storage.Transaction txn
        +metrics.Metrics metrics
        +bool profiler
        +bool strictBuiltinErrors
        +ast.Capabilities capabilities
        +ast.RegoVersion regoVersion
        +map~string~bundle.Bundle~ initBundles
        +string outputFormat
        +explainMode explain
        +bool instrument
        +string historyPath
        +string initPrompt
        +string bufferPrompt
        +string banner
        +bool types
        +[]*ast.Term unknowns
        +bool bufferDisabled
        +bool undefinedDisabled
        +int errLimit
        +int prettyLimit
        +string target
        +sync.Mutex mtx
    }
    REPL --> "storage.Store" : store
    REPL --> "ast.Module" : modules
    REPL --> "metrics.Metrics" : metrics
    REPL --> "ast.Capabilities" : capabilities
```

Sources: [repl/repl.go:20-20](), [v1/repl/repl.go:1-17]()

Key fields and parameters in `New`:

| Parameter | Source | Purpose |
|---|---|---|
| `store` | [repl/repl.go:23-23]() | Storage engine for policy and data |
| `historyPath` | [repl/repl.go:23-23]() | Path to the `.opa_history` file |
| `output` | [repl/repl.go:23-23]() | Where results are written |
| `outputFormat` | [repl/repl.go:23-23]() | Default formatting (e.g., `pretty`, `json`) |
| `errLimit` | [repl/repl.go:23-23]() | Maximum number of errors to report |
| `banner` | [repl/repl.go:23-23]() | Greeting text shown on startup |

---

## Input Processing

**Diagram: How `OneShot` routes a single line of input**

```mermaid
flowchart TD
    A["REPL.OneShot(ctx, line)"] --> B{"Is it a REPL command?"}
    B -- "yes (e.g. 'show', 'unset', 'format ...')" --> C["cmdXxx() handler"]
    B -- "no" --> D{"buffer empty?"}
    D -- "no (continuation)" --> E["Append to buffer\nChange prompt to '| '"]
    E --> F{"Buffer complete?"}
    F -- "no" --> G["Wait for more input"]
    F -- "yes" --> H["Compile buffered input\nast.ParseModule / ast.ParseBody"]
    D -- "yes" --> H
    H --> I{"Is it a Rule/Import/Package?"}
    I -- "yes" --> J["Store in modules map\nUpdate currentModuleID"]
    I -- "no (query body)" --> K["rego.New(…).Eval(ctx)"]
    K --> L["Format output\n(pretty / json / bindings / values / raw)"]
    L --> M["Write to output io.Writer"]
```

Sources: [repl/repl_test.go:102-102](), [repl/repl.go:23-26]()

### OneShot Evaluation

The `OneShot` method allows evaluating a single line of input against the REPL state [repl/repl_test.go:102-102](). This is used extensively in testing to verify that rules are correctly defined and queries return expected results [repl/repl_test.go:17-123]().

---

## REPL Commands Reference

Commands are entered at the prompt. Unrecognized lines are treated as Rego queries.

| Command | Description |
|---|---|
| `show` | Print rules defined in the current package [repl/repl_test.go:33-33]() |
| `import` | Add an import to the current module [repl/repl_test.go:61-61]() |
| `help input` | See options for setting input documents [cmd/run.go:126-126]() |

Sources: [repl/repl_test.go:17-123](), [cmd/run.go:126-126]()

---

## Rego Version Handling

The REPL respects the active Rego version. In the public `repl` package, `New` always calls `WithRegoVersion(ast.DefaultRegoVersion)` [repl/repl.go:23-26]().

- **Rego v1 Keywords**: If the default version is v1, keywords like `contains` and `if` are supported [repl/repl_test.go:41-47]().
- **Imports**: Users can explicitly import `future.keywords` [repl/repl_test.go:61-61]() or `rego.v1` [repl/repl_test.go:73-73]() to enable specific syntax features.
- **Compatibility**: The `--v0-compatible` flag can be used to run the REPL in v0 mode [cmd/run.go:188-188]().

Sources: [repl/repl.go:23-26](), [repl/repl_test.go:17-123](), [cmd/run.go:188-188]()

---

## Using the REPL as a Library

The `repl` package can be used as a library [repl/repl.go:7-7]().

1. Create a `storage.Store` (e.g., `inmem.NewFromObject`) [repl/repl_test.go:137-160]().
2. Initialize the REPL with `repl.New` [repl/repl_test.go:133-134]().
3. Use `OneShot(ctx, line)` to evaluate expressions or define rules programmatically [repl/repl_test.go:102-102]().

```go
// Example from repl/repl_test.go
store := inmem.NewFromObject(data)
var buffer bytes.Buffer
repl := New(store, "", &buffer, "", 0, "")
err := repl.OneShot(ctx, "x = 1; x == 1")
```

Sources: [repl/repl.go:7-7](), [repl/repl_test.go:132-160]()

---

## Loading Initial Data

When the runtime is initialized with files, OPA recursively loads all Rego, JSON, and YAML files [cmd/run.go:100-101]().

- **Input Document**: To set a data file as the `input` document in the REPL, use the `repl.input:` path prefix: `opa run repl.input:input.json` [cmd/run.go:115-118](). This loads the file at path `data.repl.input` [cmd/run.go:124-124]().
- **Watch Mode**: The `--watch` flag can be used to monitor policy and data changes, which are reloaded into the REPL's storage [cmd/run.go:180-183]().

Sources: [cmd/run.go:100-124](), [cmd/run.go:180-183]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/run.go](cmd/run.go)
- [cmd/run_test.go](cmd/run_test.go)
- [docs/docs/cli.md](docs/docs/cli.md)
- [docs/docs/debugging/index.md](docs/docs/debugging/index.md)
- [docs/docs/faq.md](docs/docs/faq.md)
- [docs/docs/rest-api.md](docs/docs/rest-api.md)
- [docs/docs/style-guide.md](docs/docs/style-guide.md)
- [docs/src/components/CommandDoc/styles.module.css](docs/src/components/CommandDoc/styles.module.css)
- [docs/src/components/CommandList/styles.module.css](docs/src/components/CommandList/styles.module.css)
- [docs/src/components/SidebarTitle/index.js](docs/src/components/SidebarTitle/index.js)
- [docs/src/data/ecosystem/entries/oidc.md](docs/src/data/ecosystem/entries/oidc.md)
- [docs/src/lib/sidebars.js](docs/src/lib/sidebars.js)
- [e2e/api/compile/logs_test.go](e2e/api/compile/logs_test.go)
- [internal/compile/compile.go](internal/compile/compile.go)
- [logging/logging.go](logging/logging.go)
- [logging/test/test.go](logging/test/test.go)
- [repl/repl.go](repl/repl.go)
- [repl/repl_test.go](repl/repl_test.go)
- [runtime/logging.go](runtime/logging.go)
- [runtime/runtime.go](runtime/runtime.go)
- [server/buffer.go](server/buffer.go)
- [server/server.go](server/server.go)
- [server/types/types.go](server/types/types.go)
- [server/writer/writer.go](server/writer/writer.go)
- [test/e2e/testing.go](test/e2e/testing.go)
- [v1/config/config.go](v1/config/config.go)
- [v1/plugins/plugins.go](v1/plugins/plugins.go)
- [v1/plugins/plugins_test.go](v1/plugins/plugins_test.go)
- [v1/rego/compile/compile.go](v1/rego/compile/compile.go)
- [v1/runtime/runtime.go](v1/runtime/runtime.go)
- [v1/runtime/runtime_test.go](v1/runtime/runtime_test.go)
- [v1/server/compile_handler.go](v1/server/compile_handler.go)
- [v1/server/compile_handler_test.go](v1/server/compile_handler_test.go)
- [v1/server/server.go](v1/server/server.go)
- [v1/server/server_test.go](v1/server/server_test.go)
- [v1/test/e2e/h2c/h2c_test.go](v1/test/e2e/h2c/h2c_test.go)
- [v1/test/e2e/metrics/metrics_test.go](v1/test/e2e/metrics/metrics_test.go)
- [v1/util/read_gzip_body.go](v1/util/read_gzip_body.go)
- [v1/util/read_gzip_body_test.go](v1/util/read_gzip_body_test.go)

</details>



This page documents the OPA REST API surface: endpoint groups, request and response types, error formats, query parameters, and API versioning. It covers the types defined in [server/types/types.go]() and the handler categories in [server/server.go]().

For details on server startup, TLS, and authentication configuration, see [Server Architecture](#4.1) and [Security Configuration](#4.5). For the runtime that starts the server, see [Runtime System](#4.2).

---

## Overview

OPA exposes an HTTP REST API when started in server mode (`opa run -s`). The API is the primary integration surface for policy enforcement. It is versioned — modern endpoints live under `/v1/`, and a legacy `/v0/` data endpoint is retained for backward compatibility.

The default listening address is `localhost:8181` (v1 mode) or `:8181` (v0-compatible mode) [cmd/run.go:29-30](). These are configurable via parameters passed to the `Server` or via CLI flags.

**API endpoint groups:**

| Group | Path Prefix | Description |
|---|---|---|
| Data API | `/v1/data/` | Read and write the data document |
| Policy API | `/v1/policies/` | Manage Rego policy modules |
| Query API | `/v1/query` | Ad-hoc query execution |
| Compile API | `/v1/compile` | Partial evaluation |
| Config API | `/v1/config` | Read runtime configuration |
| Status API | `/v1/status` | Plugin and bundle status |
| Health API | `/health` | Liveness and readiness probes |
| Legacy Data | `/v0/data/` | Backward-compatible data read |

Sources: [server/server.go:33-45](), [cmd/run.go:28-32](), [v1/server/server.go:84-95]()

---

## API Versioning

OPA's REST API follows a `v1` versioning scheme. All modern endpoints are prefixed `/v1/`. A `v0`-compatible mode can be enabled at startup for legacy integrations. This affects:

- The listening address default (`:8181` instead of `localhost:8181`) [cmd/run.go:29-30]().
- The availability of `/v0/data/` as a primary path [server/server.go:34]().

The Prometheus metrics handler names in [server/server.go:33-45]() and [v1/server/server.go:84-95]() enumerate the instrumented handler groups:

```go
PromHandlerV0Data     = "v0/data"
PromHandlerV1Data     = "v1/data"
PromHandlerV1Query    = "v1/query"
PromHandlerV1Policies = "v1/policies"
PromHandlerV1Compile  = "v1/compile"
PromHandlerV1Config   = "v1/config"
PromHandlerV1Status   = "v1/status"
PromHandlerHealth     = "health"
```

Sources: [server/server.go:33-45](), [v1/server/server.go:84-95](), [cmd/run.go:28-32]()

---

## Request and Response Types

All request/response structures are defined in [server/types/types.go](). This file re-exports from `v1/server/types`.

### Data API

| Type | Purpose |
|---|---|
| `DataRequestV1` | Body for POST requests to `/v1/data/`; carries the `input` document [server/types/types.go:75]() |
| `DataResponseV1` | Response containing `result`, optional metrics, explanation, provenance [server/types/types.go:78]() |
| `Warning` | Embedded in `DataResponseV1` to signal API usage issues [server/types/types.go:81]() |

### Policy API

| Type | Purpose |
|---|---|
| `PolicyV1` | Represents a stored policy module (id + raw Rego source) [server/types/types.go:66]() |
| `PolicyListResponseV1` | Response to `GET /v1/policies` [server/types/types.go:54]() |
| `PolicyGetResponseV1` | Response to `GET /v1/policies/{id}` [server/types/types.go:57]() |
| `PolicyPutResponseV1` | Response to `PUT /v1/policies/{id}` [server/types/types.go:59]() |
| `PolicyDeleteResponseV1` | Response to `DELETE /v1/policies/{id}` [server/types/types.go:62]() |

### Query API

| Type | Purpose |
|---|---|
| `QueryRequestV1` | Body for `POST /v1/query`; carries query string [server/types/types.go:158]() |
| `QueryResponseV1` | Response containing result set, metrics, trace [server/types/types.go:97]() |
| `AdhocQueryResultSetV1` | The result set embedded in `QueryResponseV1` [server/types/types.go:101]() |

### Compile API

| Type | Purpose |
|---|---|
| `CompileRequestV1` | Body for `POST /v1/compile`; carries query, input, unknowns [server/types/types.go:149]() |
| `CompileResponseV1` | Response containing the partial evaluation result [server/types/types.go:152]() |
| `PartialEvaluationResultV1` | Residual queries and support modules from partial eval [server/types/types.go:156]() |

Sources: [server/types/types.go:50-168]()

---

## Query Parameters

These URL parameters are accepted by various API endpoints and are defined as constants in [server/types/types.go:170-226]().

| Constant | Parameter Name | Description |
|---|---|---|
| `ParamQueryV1` | `q` | Rego query string for Query API [server/types/types.go:173]() |
| `ParamInputV1` | `input` | Inline input document for Data API [server/types/types.go:177]() |
| `ParamPrettyV1` | `pretty` | Request pretty-printed response [server/types/types.go:181]() |
| `ParamExplainV1` | `explain` | Request trace explanation [server/types/types.go:185]() |
| `ParamMetricsV1` | `metrics` | Include performance metrics [server/types/types.go:189]() |
| `ParamInstrumentV1` | `instrument` | Include detailed instrumentation [server/types/types.go:193]() |
| `ParamProvenanceV1` | `provenance` | Include OPA version/build info [server/types/types.go:197]() |
| `ParamBundlesActivationV1` | `bundles` | Check bundle activation status in Health API [server/types/types.go:206]() |

Sources: [server/types/types.go:170-226]()

---

## Explain Modes

The `explain` parameter accepts the values enumerated by `ExplainModeV1` [server/types/types.go:103]():

| Constant | Value | Description |
|---|---|---|
| `ExplainOffV1` | `off` | No explanation (default) [server/types/types.go:108]() |
| `ExplainFullV1` | `full` | Full trace of all evaluation events [server/types/types.go:109]() |
| `ExplainNotesV1` | `notes` | Only `print()` statement events [server/types/types.go:110]() |
| `ExplainFailsV1` | `fails` | Only failed expression events [server/types/types.go:111]() |
| `ExplainDebugV1` | `debug` | Full trace including debug events [server/types/types.go:112]() |

Sources: [server/types/types.go:103-113]()

---

## Error Format

All error responses use `ErrorV1` as the envelope [server/types/types.go:27]().

**Error codes:**

| Constant | Meaning |
|---|---|
| `CodeInternal` | Internal server error [server/types/types.go:16]() |
| `CodeEvaluation` | Error during policy evaluation [server/types/types.go:17]() |
| `CodeUnauthorized` | Authentication or authorization failure [server/types/types.go:18]() |
| `CodeInvalidParameter` | Malformed request parameter [server/types/types.go:19]() |
| `CodeResourceNotFound` | Referenced resource does not exist [server/types/types.go:21]() |
| `CodeUndefinedDocument` | Policy query result is `undefined` [server/types/types.go:23]() |

Sources: [server/types/types.go:15-24](), [server/types/types.go:27-32]()

---

## Data Flow and Endpoint Mapping

The following diagram bridges the REST API request space to the Go types used in implementation.

### Endpoint to Type Mapping

```mermaid
graph TD
  subgraph "REST_API_Request_Space"
    R1["POST /v1/data/{path}"]
    R2["PUT /v1/policies/{id}"]
    R3["POST /v1/query"]
    R4["POST /v1/compile"]
  end

  subgraph "Code_Entity_Space (server/types/types.go)"
    T1["DataRequestV1"]
    T2["PolicyV1"]
    T3["QueryRequestV1"]
    T4["CompileRequestV1"]
    
    RESP1["DataResponseV1"]
    RESP2["PolicyPutResponseV1"]
    RESP3["QueryResponseV1"]
    RESP4["CompileResponseV1"]
  end

  R1 -- "Unmarshals to" --> T1
  R2 -- "Unmarshals to" --> T2
  R3 -- "Unmarshals to" --> T3
  R4 -- "Unmarshals to" --> T4

  T1 -- "Evaluation result" --> RESP1
  T2 -- "Storage confirmation" --> RESP2
  T3 -- "Adhoc result" --> RESP3
  T4 -- "Partial result" --> RESP4
```

Sources: [server/types/types.go:50-168](), [v1/server/server.go:46-51]()

### Response Structure Composition

This diagram illustrates how a `DataResponseV1` is composed of sub-entities based on query parameters.

```mermaid
graph TD
  DR["DataResponseV1 (server/types/types.go)"]
  
  DR --> RES["result (any)"]
  DR --> MET["metrics (MetricsV1)"]
  DR --> EXP["explanation (TraceV1)"]
  DR --> PROV["provenance (ProvenanceV1)"]
  
  EXP --> RAW["TraceV1Raw (TraceEventV1[])"]
  EXP --> PRETTY["TraceV1Pretty (string[])"]
  
  PROV --> BUND["ProvenanceBundleV1"]
```

Sources: [server/types/types.go:78-132](), [v1/server/server.go:112-157]()

---

## Health API Detail

`GET /health` is used for liveness and readiness probes. It evaluates the status of internal components and plugins [v1/server/server_test.go:76-139]().

| Parameter | Code Entity | Description |
|---|---|---|
| `bundles=true` | `ParamBundlesActivationV1` | Returns 500 if any bundle is not `StateOK` [v1/server/server_test.go:103]() |
| `plugins=true` | `ParamPluginsV1` | Returns 500 if any plugin is in `StateErr` [v1/server/server_test.go:168-212]() |
| `exclude-plugin`| `ParamExcludePluginV1` | Ignores the specified plugin in health checks [server/types/types.go:214]() |

Sources: [server/types/types.go:167-222](), [v1/server/server_test.go:76-139](), [v1/plugins/plugins.go:128-145]()

---

## Legacy v0 Data API

The `/v0/data/{path}` endpoint provides a simplified interface where the request body is treated as the raw `input` document (not wrapped in a JSON object) and the response returns the result directly [server/server.go:34]().

Sources: [server/server.go:34](), [v1/server/server.go:85]()

---

# Page: Security Configuration

# Security Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/run.go](cmd/run.go)
- [cmd/run_test.go](cmd/run_test.go)
- [docs/docs/configuration.md](docs/docs/configuration.md)
- [logging/logging.go](logging/logging.go)
- [logging/test/test.go](logging/test/test.go)
- [plugins/server/decoding/config.go](plugins/server/decoding/config.go)
- [repl/repl.go](repl/repl.go)
- [repl/repl_test.go](repl/repl_test.go)
- [runtime/logging.go](runtime/logging.go)
- [runtime/runtime.go](runtime/runtime.go)
- [server/authorizer/authorizer.go](server/authorizer/authorizer.go)
- [server/buffer.go](server/buffer.go)
- [server/handlers/decoding.go](server/handlers/decoding.go)
- [server/identifier/certs.go](server/identifier/certs.go)
- [server/identifier/identifier.go](server/identifier/identifier.go)
- [server/identifier/tls.go](server/identifier/tls.go)
- [server/identifier/token.go](server/identifier/token.go)
- [server/server.go](server/server.go)
- [server/types/types.go](server/types/types.go)
- [server/writer/writer.go](server/writer/writer.go)
- [test/e2e/testing.go](test/e2e/testing.go)
- [util/decoding/context.go](util/decoding/context.go)
- [util/read_gzip_body.go](util/read_gzip_body.go)
- [v1/plugins/rest/auth.go](v1/plugins/rest/auth.go)
- [v1/plugins/rest/auth_test.go](v1/plugins/rest/auth_test.go)
- [v1/plugins/rest/auth_tls.go](v1/plugins/rest/auth_tls.go)
- [v1/plugins/rest/auth_tls_test.go](v1/plugins/rest/auth_tls_test.go)
- [v1/plugins/rest/aws.go](v1/plugins/rest/aws.go)
- [v1/plugins/rest/aws_test.go](v1/plugins/rest/aws_test.go)
- [v1/plugins/rest/azure.go](v1/plugins/rest/azure.go)
- [v1/plugins/rest/rest.go](v1/plugins/rest/rest.go)
- [v1/plugins/rest/rest_test.go](v1/plugins/rest/rest_test.go)

</details>



This page documents OPA's security configuration capabilities for both server mode and client operations. It covers authentication and authorization mechanisms, TLS setup, REST client security, and AWS credential management.

---

## Overview

OPA provides multiple layers of security configuration:

1.  **Server authentication**: Control how clients authenticate to OPA's HTTP API.
2.  **Server authorization**: Control access to OPA's HTTP API endpoints using Rego policies.
3.  **TLS configuration**: Secure transport for HTTP communications with support for certificate reloading and minimum version enforcement.
4.  **REST client security**: Authenticate OPA's outbound connections (e.g., for bundles or logs) to remote services.
5.  **AWS integration**: Sign requests using AWS SigV4/SigV4a and integrate with KMS for cryptographic operations.

---

## Authentication Schemes

OPA supports three authentication schemes for its HTTP server, configured via the `--authentication` flag or `runtime.Params`. The authentication scheme determines how client identities are established.

### Supported Authentication Modes

| Scheme | Constant | Description |
| :--- | :--- | :--- |
| Off | `AuthenticationOff` | No authentication required (default). |
| Token | `AuthenticationToken` | Bearer token authentication. |
| TLS | `AuthenticationTLS` | Client certificate authentication (mTLS). |

**Authentication Configuration Mapping**

```mermaid
graph LR
    subgraph "server/server.go"
        AuthOff["AuthenticationOff"]
        AuthToken["AuthenticationToken"]
        AuthTLS["AuthenticationTLS"]
    end
    
    subgraph "v1/runtime/runtime.go"
        Params["Params struct"]
        AuthField["Params.Authentication"]
    end
    
    subgraph "cmd/run.go"
        RunParams["runCmdParams.authentication"]
        Init["newRunParams()"]
    end
    
    AuthOff --> AuthField
    AuthToken --> AuthField
    AuthTLS --> AuthField
    
    Init --> RunParams
    RunParams -- "CLI Flag Parsing" --> AuthField
```

**Sources:** [server/server.go:11-20](), [runtime/runtime.go:22-31](), [cmd/run.go:34-45](), [cmd/run.go:60-69]()

### Authentication Flow

When a request hits the OPA server, it passes through an authentication handler before reaching the API logic.

```mermaid
sequenceDiagram
    participant Client
    participant Server as "server.Server"
    participant Auth as "Authentication Handler"
    participant API as "REST API Handlers"
    
    Client->>Server: HTTP Request
    Server->>Auth: Identify Client
    
    alt AuthenticationToken
        Auth->>Auth: Extract 'Authorization: Bearer <token>'
        Note over Auth: Validate against configured token
    else AuthenticationTLS
        Auth->>Auth: Verify Client Certificate
        Note over Auth: Extract Identity from Subject
    end
    
    alt Success
        Auth->>API: Forward with Identity
        API-->>Client: 200 OK
    else Failure
        Auth-->>Client: 401 Unauthorized (CodeUnauthorized)
    end
```

**Sources:** [server/server.go:47-48](), [server/types/types.go:18-19](), [cmd/run.go:60-69]()

---

## Authorization Schemes

Authorization determines how access to OPA's API is controlled after a client identity is established.

### Supported Authorization Modes

| Scheme | Constant | Description |
| :--- | :--- | :--- |
| Off | `AuthorizationOff` | No authorization checks (default). |
| Basic | `AuthorizationBasic` | Policy-based authorization using a Rego policy (typically `system.authz`). |

**Sources:** [server/server.go:22-30](), [cmd/run.go:64-64]()

### Basic Authorization (Policy-Based)

When `AuthorizationBasic` is enabled, OPA uses the `server/authorizer` package to wrap API handlers. The `authorizer.Basic` type implements `http.Handler` and evaluates a policy for every incoming request.

**Authorization Code Entities**

```mermaid
graph TD
    subgraph "server/authorizer/authorizer.go"
        Basic["Basic struct"]
        NewBasic["NewBasic()"]
        SetCtx["SetBodyOnContext()"]
    end
    
    subgraph "Evaluation Input"
        Input["input object"]
        Identity["input.identity"]
        Method["input.method"]
        Path["input.path"]
    end
    
    subgraph "Storage"
        Store["storage.Store"]
    end

    NewBasic --> Basic
    Basic -- "Wraps" --> InnerHandler["API Handler"]
    Basic -- "Triggers" --> Eval["Rego Evaluation"]
    Eval -- "Reads" --> Store
    Eval -- "Provides" --> Input
```

**Sources:** [server/authorizer/authorizer.go:19-20](), [server/authorizer/authorizer.go:57-59](), [server/authorizer/authorizer.go:63-65]()

---

## TLS Configuration

OPA provides granular control over TLS for the server, including minimum versions and cipher suites.

### TLS Server Configuration

The `server.TLSConfig` represents the configuration used to secure the OPA listener. OPA supports reloading certificates from disk without restarting the process.

| Parameter | CLI Flag | Description |
| :--- | :--- | :--- |
| `tlsCertFile` | `--tls-cert-file` | Path to the server's certificate. |
| `tlsPrivateKeyFile` | `--tls-private-key-file` | Path to the server's private key. |
| `tlsCACertFile` | `--tls-ca-cert-file` | Path to the CA certificate for client cert validation. |
| `minTLSVersion` | `--min-tls-version` | Minimum TLS version (1.0, 1.1, 1.2, 1.3). |
| `cipherSuites` | `--tls-cipher-suites` | List of allowed cipher suites (for TLS < 1.3). |

**Sources:** [server/server.go:54-57](), [cmd/run.go:34-58](), [cmd/run.go:65-65]()

### Certificate Management

OPA can be configured to refresh TLS certificates periodically. This is managed via the `tlsCertRefresh` parameter.

```mermaid
graph TD
    subgraph "Certificate Loading"
        CertFile["--tls-cert-file"]
        KeyFile["--tls-private-key-file"]
        Refresh["--tls-cert-refresh-period"]
    end
    
    subgraph "v1/server/server.go"
        TLSConfig["TLSConfig struct"]
        Loop["Loop struct"]
    end
    
    CertFile --> TLSConfig
    KeyFile --> TLSConfig
    Refresh --> TLSConfig
    TLSConfig --> Loop
    Note right of Loop: Manages file watchers for certificate rotation
```

**Sources:** [server/server.go:54-60](), [cmd/run.go:36-39]()

---

## REST Client Security

When OPA acts as a client (e.g., downloading bundles via the `bundle` plugin or reporting status), it uses the `rest.Client` system. This system supports various authentication methods for outbound requests.

### Outbound Authentication Methods

1.  **Bearer Token**: Configured via `services[_].credentials.bearer`.
2.  **Client TLS**: Configured via `services[_].credentials.client_tls`.
3.  **AWS SigV4**: For authenticating with AWS services (S3, etc.).
4.  **OAuth2**: Support for client credentials flow.

**Sources:** [docs/docs/configuration.md:145-166](), [docs/docs/configuration.md:31-37]()

---

## AWS Integration Security

OPA includes specialized providers for AWS security, specifically for request signing and KMS integration.

### AWS Request Signing (SigV4/SigV4a)

OPA can sign requests to AWS services using the `internal/providers/aws` package. This is used by the REST client when `aws_sigv4` is configured.

| Feature | Description |
| :--- | :--- |
| **SigV4** | Standard AWS signature version 4 using HMAC-SHA256. |
| **SigV4a** | Multi-region signature support using asymmetric ECDSA. |
| **KMS** | Integration for signing digests using AWS KMS managed keys. |

**Sources:** [docs/docs/configuration.md:81-91](), [cmd/run.go:145-173]()

---

## Error Handling and Response Security

Security-related errors in the OPA server are returned using standardized error codes to avoid leaking sensitive system information while providing actionable feedback to clients.

| Error Code | Constant | HTTP Status |
| :--- | :--- | :--- |
| `unauthorized` | `CodeUnauthorized` | 401 |
| `internal_error` | `CodeInternal` | 500 |

**Sources:** [server/types/types.go:15-24](), [server/writer/writer.go:23-36]()

### Security Response Logic

```mermaid
graph LR
    subgraph "server/writer/writer.go"
        ErrorAuto["ErrorAuto()"]
        ErrorString["ErrorString()"]
        JSON["JSON()"]
    end
    
    subgraph "server/types/types.go"
        ErrorV1["ErrorV1 struct"]
        MsgAuth["MsgUnauthorizedError"]
    end
    
    ErrorV1 --> ErrorAuto
    MsgAuth --> ErrorV1
    ErrorAuto -- "Sets Status" --> Response["http.ResponseWriter"]
```

**Sources:** [server/writer/writer.go:21-36](), [server/types/types.go:26-48]()

---

# Page: Command Line Interface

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

# Page: CLI Overview

# CLI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bench.go](cmd/bench.go)
- [cmd/bench_test.go](cmd/bench_test.go)
- [cmd/build.go](cmd/build.go)
- [cmd/build_test.go](cmd/build_test.go)
- [cmd/check.go](cmd/check.go)
- [cmd/check_test.go](cmd/check_test.go)
- [cmd/filters.go](cmd/filters.go)
- [cmd/flags.go](cmd/flags.go)
- [cmd/run.go](cmd/run.go)
- [cmd/run_test.go](cmd/run_test.go)
- [cmd/sign.go](cmd/sign.go)
- [cmd/sign_test.go](cmd/sign_test.go)
- [cmd/version.go](cmd/version.go)
- [cmd/version_test.go](cmd/version_test.go)
- [compile/compile.go](compile/compile.go)
- [compile/compile_test.go](compile/compile_test.go)
- [internal/runtime/init/init.go](internal/runtime/init/init.go)
- [internal/runtime/init/init_test.go](internal/runtime/init/init_test.go)
- [logging/logging.go](logging/logging.go)
- [logging/test/test.go](logging/test/test.go)
- [repl/repl.go](repl/repl.go)
- [repl/repl_test.go](repl/repl_test.go)
- [runtime/logging.go](runtime/logging.go)
- [runtime/runtime.go](runtime/runtime.go)
- [server/buffer.go](server/buffer.go)
- [server/server.go](server/server.go)
- [server/types/types.go](server/types/types.go)
- [server/writer/writer.go](server/writer/writer.go)
- [test/e2e/testing.go](test/e2e/testing.go)
- [version/wasm.go](version/wasm.go)

</details>



## Purpose and Scope

This page covers the structure of the OPA command-line interface: how commands are built and registered using cobra, what the shared flag infrastructure looks like, and how the `run` command maps to operating modes. It also covers the `runCmdParams` type and the `initRuntime`/`startRuntime` flow in detail.

For documentation on individual commands, see:
- `eval`: [Evaluation Command (eval)](#5.2)
- `build`: [Build Command (build)](#5.3)
- `check`: [Check Command (check)](#5.4)
- `test`: [Test Command (test)](#5.5)
- `exec`: [Exec Command (exec)](#5.6)
- `fmt`, `deps`, `bench`, `sign`, `inspect`, `version`: [Other Commands](#5.7)

For the server and runtime systems that the `run` command starts, see [Server Architecture](#4.1) and [Runtime System](#4.2).

---

## CLI Framework

The CLI lives in the `cmd` package and is built with [cobra](https://github.com/spf13/cobra). Each subcommand is defined in its own file (`cmd/run.go`, `cmd/eval.go`, etc.) and registered into a root `*cobra.Command` via an `init*` function that accepts the root command and a `brand` string. The `brand` string allows the help text to be customized for downstream distributions that embed OPA under a different name. The root command name is accessible via `root.Name()` and is used in help examples.

Sources: [cmd/run.go:71-73](), [cmd/build.go:75-76](), [cmd/check.go:176-177]()

---

## Command List

| Command | Registration Function | Params Struct | Source File |
|---|---|---|---|
| `run` | `initRun` | `runCmdParams` | `cmd/run.go` |
| `build` | `initBuild` | `buildParams` | `cmd/build.go` |
| `check` | `initCheck` | `checkParams` | `cmd/check.go` |
| `sign` | `initSign` | — | `cmd/sign.go` |
| `version` | `initVersion` | — | `cmd/version.go` |

Sources: [cmd/run.go:71](), [cmd/build.go:75](), [cmd/check.go:176](), [cmd/version.go:19]()

---

**CLI Command Tree with Registration Functions**

Title: CLI Command Registration Hierarchy
```mermaid
graph LR
    root["cobra.Command (opa)"]

    root --> run_n["run\ninitRun()"]
    root --> build_n["build\ninitBuild()"]
    root --> check_n["check\ninitCheck()"]
    root --> sign_n["sign\ninitSign()"]
    root --> version_n["version\ninitVersion()"]
```

Sources: [cmd/run.go:71-283](), [cmd/build.go:75-287](), [cmd/check.go:176-220](), [cmd/version.go:19-35]()

---

## Command Registration Pattern

Every `init*` function follows the same pattern:

1. Create a params struct instance (e.g., `newRunParams()`, `newBuildParams()`, `newCheckParams()`).
2. Create a `cobra.Command` with `Use`, `Short`, `Long`, `PreRunE`, and `RunE`.
3. Attach flags to the command using helper functions from `cmd/flags.go`.
4. Call `root.AddCommand(...)`.

`PreRunE` typically calls `env.CmdFlags.CheckEnvironmentVariables(cmd)`, which maps `OPA_*` environment variables to their corresponding flag values before execution. `RunE` sets `cmd.SilenceErrors = true` and `cmd.SilenceUsage = true` to suppress cobra's automatic error printing, then handles errors directly.

Sources: [cmd/run.go:73-202](), [cmd/build.go:78-236](), [cmd/check.go:177-205]()

---

## The `run` Command

The `run` command starts OPA either as an HTTP server (`-s/--server`) or as an interactive REPL (default). It is the only command that starts a long-running process.

### `runCmdParams`

[cmd/run.go:34-58]()

| Field | Type | CLI Flag | Default |
|---|---|---|---|
| `rt` | `runtime.Params` | (delegates) | — |
| `serverMode` | `bool` | `-s/--server` | `false` |
| `tlsCertFile` | `string` | `--tls-cert-file` | `""` |
| `tlsPrivateKeyFile` | `string` | `--tls-private-key-file` | `""` |
| `tlsCACertFile` | `string` | `--tls-ca-cert-file` | `""` |
| `tlsCertRefresh` | `time.Duration` | `--tls-cert-refresh-period` | `0` |
| `authentication` | `*util.EnumFlag` | `--authentication` | `off` |
| `authorization` | `*util.EnumFlag` | `--authorization` | `off` |
| `minTLSVersion` | `*util.EnumFlag` | `--min-tls-version` | `1.2` |
| `logLevel` | `*util.EnumFlag` | `-l/--log-level` | `info` |
| `logFormat` | `*util.EnumFlag` | `--log-format` | `json` |
| `skipVersionCheck` | `bool` | `--skip-version-check` | `false` |
| `skipBundleVerify` | `bool` | `--skip-verify` | `false` |

Authentication enum values: `token`, `tls`, `off` [cmd/run.go:63]()
Authorization enum values: `basic`, `off` [cmd/run.go:64]()
Min TLS version values: `1.0`, `1.1`, `1.2`, `1.3` [cmd/run.go:65]()

Sources: [cmd/run.go:34-69]()

### Default Listening Address

Two constants control the default address:

```go
defaultAddr        = ":8181"          // default listening address for server
defaultLocalAddr   = "localhost:8181" // default listening address for server bound to localhost
```

Sources: [cmd/run.go:29-30]()

---

**`run` Command Flow: CLI Flags → Runtime Mode**

Title: Run Command Execution Flow
```mermaid
flowchart TD
    flags["CLI flags\ne.g. -s, --addr"]
    rcp["runCmdParams"]
    initR["initRun()"]
    rtParams["runtime.Params"]
    newRT["runtime.NewRuntime(ctx, params.rt)"]
    rt["*runtime.Runtime"]
    startR["StartServer() / StartREPL()"]
    server["runtime.Runtime.StartServer()\nHTTP server"]
    repl["runtime.Runtime.StartREPL()\nREPL loop"]

    flags --> rcp
    rcp --> initR
    initR --> rtParams
    rtParams --> newRT
    newRT --> rt
    rt --> startR
    startR -->|"serverMode == true"| server
    startR -->|"serverMode == false"| repl
```

Sources: [cmd/run.go:71-283](), [runtime/runtime.go:33-40]()

---

## Shared Flag Infrastructure

Flag registration helpers are defined in `cmd/flags.go`. Each function attaches a flag to a `*pflag.FlagSet`. Shared flags are called from multiple `init*` functions, ensuring consistent naming across commands.

### Flag Helper Functions

| Helper Function | Long Flag | Short | Used in Commands |
|---|---|---|---|
| `addBundleModeFlag` | `--bundle` | `-b` | `run`, `build`, `check` |
| `addOutputFormat` | `--format` | `-f` | `check`, etc. |
| `addCapabilitiesFlag` | `--capabilities` | — | `build`, `check`, etc. |
| `addIgnoreFlag` | `--ignore` | — | `build`, `check`, `run`, etc. |
| `addSchemaFlags` | `--schema` | `-s` | `check`, etc. |
| `addStrictFlag` | `--strict` | `-S` | `check`, etc. |
| `addV0CompatibleFlag` | `--v0-compatible` | — | `build`, `check`, `run` |
| `addV1CompatibleFlag` | `--v1-compatible` | — | `build`, `check`, `run` |
| `addConfigFileFlag` | `--config-file` | `-c` | `run` |
| `addConfigOverrides` | `--set` | — | `run` |
| `addMaxErrorsFlag` | `--max-errors` | `-m` | `check`, `run` |

Sources: [cmd/flags.go:26-181]()

---

**Shared Flag Functions → Commands Mapping**

Title: Shared Flag Distribution
```mermaid
graph LR
    subgraph "cmd/flags.go helpers"
        addCapabilitiesFlag["addCapabilitiesFlag()"]
        addIgnoreFlag["addIgnoreFlag()"]
        addV0CompatibleFlag["addV0CompatibleFlag()"]
        addBundleModeFlag["addBundleModeFlag()"]
    end

    subgraph "Commands"
        build_c["build\ninitBuild"]
        check_c["check\ninitCheck"]
        run_c["run\ninitRun"]
    end

    addCapabilitiesFlag --> build_c
    addCapabilitiesFlag --> check_c
    addIgnoreFlag --> build_c
    addIgnoreFlag --> check_c
    addIgnoreFlag --> run_c
    addV0CompatibleFlag --> build_c
    addV0CompatibleFlag --> check_c
    addV0CompatibleFlag --> run_c
    addBundleModeFlag --> run_c
    addBundleModeFlag --> build_c
    addBundleModeFlag --> check_c
```

Sources: [cmd/run.go:222-271](), [cmd/build.go:267-285](), [cmd/check.go:207-218]()

---

### Custom Flag Types

Custom types in `cmd/flags.go` implement `pflag.Value` for non-standard flag behavior:

**`capabilitiesFlag`** ([cmd/flags.go:138-140](), [cmd/flags.go:199-233]())  
Accepts either a file path or a version string. On `Set(s)`, it tries to load capabilities from the specified version or file.

**`stringptrFlag`** ([cmd/flags.go:235-255]())  
Wraps a `*string` to distinguish "not set" (nil) from empty string. Used by `--revision` in the build command.

Sources: [cmd/flags.go:199-256]()

---

## Rego Version Compatibility Flags

Three flags control which version of Rego syntax OPA accepts. They appear on major commands that load or evaluate policies:

| Flag | `addXxx` Helper | Resulting `ast.RegoVersion` |
|---|---|---|
| `--v0-compatible` | `addV0CompatibleFlag` | `ast.RegoV0` |
| `--v1-compatible` | `addV1CompatibleFlag` | `ast.RegoV1` |
| `--v0-v1` (alias `--rego-v1`) | `addRegoV0V1FlagWithDescription` | `ast.RegoV0CompatV1` |
| (none of the above) | — | `ast.DefaultRegoVersion` |

Each params struct that supports version selection implements a `regoVersion()` method that encodes precedence. For example, in `checkParams`, `--rego-v1` takes precedence over `--v1-compatible`, and `--v0-compatible` takes precedence over `--v1-compatible`.

Sources: [cmd/build.go:64-73](), [cmd/check.go:46-59](), [cmd/flags.go:166-181]()

---

## Output Format and Presentation

Output format selection is managed via `util.EnumFlag`. For the `check` command, formats are defined in `cmd/formats`.

| Constant | String Value |
|---|---|
| `formats.JSON` | `json` |
| `formats.Pretty` | `pretty` |

Formatting logic for errors and results often uses the `internal/presentation` package to ensure consistent output across different CLI commands.

Sources: [cmd/check.go:38-44](), [cmd/check.go:160-174](), [cmd/formats/formats.go:11-20]()

---

# Page: Evaluation Command (eval)

# Evaluation Command (eval)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/env.go](ast/env.go)
- [cmd/deps.go](cmd/deps.go)
- [cmd/eval.go](cmd/eval.go)
- [cmd/eval_test.go](cmd/eval_test.go)
- [internal/presentation/presentation.go](internal/presentation/presentation.go)
- [internal/presentation/presentation_test.go](internal/presentation/presentation_test.go)
- [internal/rego/opa/engine.go](internal/rego/opa/engine.go)
- [rego/errors.go](rego/errors.go)
- [types/decode.go](types/decode.go)
- [types/types.go](types/types.go)

</details>



This document describes the `eval` command in the Open Policy Agent (OPA), which allows users to evaluate Rego queries against policy and data. For information about other CLI commands, see [CLI Overview](#5.1).

## Purpose and Features

The `eval` command provides a way to execute Rego queries from the command line and view the results in various formats. It offers a powerful way to test policies, debug issues, and understand policy behavior without integrating into a larger system.

Key capabilities include:
- Evaluating queries against loaded policy and data files.
- Supporting multiple input sources (files, stdin, bundles).
- Offering various output formats (JSON, pretty, raw, etc.).
- Providing debugging tools like profiling, coverage analysis, and explanation tracing.
- Supporting schema validation and type checking.
- Performing partial evaluation of queries.

### Evaluation Command Architecture

```mermaid
flowchart TD
    Q["Query Input"] -->|"Parsed by AST"| E["Evaluation Engine"]
    D["Data Sources"] -->|"Loading"| E
    P["Policy Modules"] -->|"Compilation"| E
    I["Input Document"] -->|"Parsed"| E
    
    E -->|"Execution"| R["Results"]
    R -->|"Formatting"| O["Output"]
    
    subgraph "Configuration Options"
        M["Metrics"]
        Pr["Profiling"]
        C["Coverage"]
        Ex["Explanations"]
        S["Schema"]
    end
    
    M --> E
    Pr --> E
    C --> E
    Ex --> E
    S --> E
    
    subgraph "Output Formats"
        J["JSON"]
        PO["Pretty"]
        RO["Raw"] 
        BO["Bindings"]
        VO["Values"]
        SO["Source"]
        DO["Discard"]
    end
    
    O --> J
    O --> PO
    O --> RO
    O --> BO
    O --> VO
    O --> SO
    O --> DO
```

Sources: [cmd/eval.go:198-246](), [cmd/eval.go:360-453](), [cmd/eval.go:94-113]()

## Basic Usage

```bash
opa eval <query>
```

Where `<query>` is a Rego expression or rule to evaluate. The command returns the result of evaluating the query.

Examples:
```bash
# Simple expression evaluation
opa eval 'x := 1; y := 2; x < y'

# Query with data
opa eval --data policy.rego 'data.policy.allow'

# Loading input
opa eval --input input.json 'input.user.role == "admin"'
```

Sources: [cmd/eval.go:202-218]()

## Command Workflow

### Evaluation Process Flow

```mermaid
flowchart LR
    A["Command Invocation"] --> B["Parameter Validation"]
    B --> C["Setup Evaluation Context"]
    C --> D["Load Data/Bundles"]
    D --> E["Parse Query"]
    E --> F["Prepare Evaluation"]
    F --> G["Execute Query"]
    G --> H["Format Results"]
    H --> I["Output"]
    
    subgraph "evalContext Setup"
        C1["Create Compiler"]
        C2["Configure Tracer"]
        C3["Set up Metrics"]
        C4["Initialize Profiler"]
        C5["Set up Coverage"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
```

Sources: [cmd/eval.go:360-453](), [cmd/eval.go:538-712]()

The evaluation command follows these general steps:
1. Validate command parameters and arguments using `validateEvalParams` [cmd/eval.go:115-173]().
2. Set up the evaluation context with all required components in `eval` [cmd/eval.go:360-453]().
3. Prepare the query for evaluation using the `rego` package [cmd/eval.go:455-525]().
4. Execute the query against policy and data.
5. Format and display the results using the `presentation` package [internal/presentation/presentation.go:118-129]().

### Configuration and Parameters

The `eval` command accepts numerous flags that control its behavior. These parameters are stored in the `evalCommandParams` struct:

| Category | Key Flags | Description |
|----------|-----------|-------------|
| Input | `--data`, `--bundle`, `--input`, `--stdin` | Control data and policy sources [cmd/eval.go:53-58](). |
| Output | `--format`, `--pretty-limit` | Control result formatting [cmd/eval.go:63-68](). |
| Evaluation | `--partial`, `--unknowns`, `--strict-builtin-errors` | Control evaluation behavior [cmd/eval.go:44-52](). |
| Analysis | `--coverage`, `--profile`, `--metrics`, `--explain` | Enable analysis features [cmd/eval.go:43-64](). |
| Optimization | `--optimize`, `--disable-indexing` | Control optimization level [cmd/eval.go:49-75](). |
| Schema | `--schema`, `--capabilities` | Schema validation options [cmd/eval.go:42-72](). |
| Version | `--v0-compatible`, `--v1-compatible` | Control Rego language version [cmd/eval.go:78-79](). |

Sources: [cmd/eval.go:41-82](), [cmd/eval.go:94-113]()

## Input Sources

The `eval` command can load data and policies from various sources:

### Query Input
- **Command line argument**: Directly provide the query as a command-line argument.
- **Standard input**: Use `--stdin` to read the query from standard input [cmd/eval.go:57]().

### Data Sources
- **Data files/directories**: Use `--data` to load data files and Rego modules [cmd/eval.go:53]().
- **Bundles**: Use `--bundle` to load policy bundles (compressed archives or directory structures) [cmd/eval.go:71]().

### Input Document
- **Input file**: Use `--input` to specify a JSON file as the input document [cmd/eval.go:54]().
- **Standard input**: Use `--stdin-input` to read input document from standard input [cmd/eval.go:58]().

### Input Source Flow

```mermaid
flowchart TD
    CLI["Command Line"] --> Q["Query"]
    STD["Standard Input"] -->|"--stdin"| Q
    
    DF["Data Files"] -->|"--data"| D["Data & Policy"]
    BF["Bundle Files"] -->|"--bundle"| D
    
    IF["Input Files"] -->|"--input"| I["Input Document"]
    STDIN["Standard Input"] -->|"--stdin-input"| I
    
    Q --> E["Evaluation Engine"]
    D --> E
    I --> E
    
    E --> R["Results"]
```

Sources: [cmd/eval.go:115-131](), [cmd/eval.go:741-752]()

## Evaluation Options

### Partial Evaluation
The `--partial` flag enables partial evaluation mode, which allows evaluating a query with incomplete information [cmd/eval.go:44](). Specify unknown terms with `--unknowns` [cmd/eval.go:45]().

```bash
opa eval --partial --unknowns input.user data.authz.allow
```

Sources: [cmd/eval.go:139-155](), [cmd/eval.go:665-671]()

### Coverage Analysis
The `--coverage` flag enables coverage analysis via the `cover` package [cmd/eval.go:43]().

```bash
opa eval --data policy/ --coverage 'data.policy.allow'
```

Sources: [cmd/eval.go:672-676](), [v1/cover/cover.go]()

### Profiling
The `--profile` flag enables the `profiler` to collect execution statistics [cmd/eval.go:64]().

```bash
opa eval --data policy/ --profile 'data.policy.allow'
```

Sources: [cmd/eval.go:163-168](), [cmd/eval.go:659-664]()

### Metrics
The `--metrics` flag enables collection of performance metrics [cmd/eval.go:60]().

```bash
opa eval --data policy/ --metrics 'data.policy.allow'
```

Sources: [cmd/eval.go:169-172](), [cmd/eval.go:645-652]()

## Output Formats

The `eval` command supports several output formats defined in `cmd/formats` [cmd/eval.go:96-104]():

| Format | Description |
|--------|-------------|
| `json` | Raw JSON output of query results. |
| `values` | JSON arrays of expression values, one per line. |
| `bindings` | JSON objects with variable bindings, one per line. |
| `pretty` | Human-readable output with indentation. |
| `source` | Output partial evaluation results in source format. |
| `raw` | Values from results in a scripting-friendly format. |
| `discard` | Discards the output (useful for performance testing). |

Sources: [cmd/eval.go:96-104](), [internal/presentation/presentation.go:245-426]()

## Evaluation Context

The `eval` command creates an `evalContext` that manages components like the compiler, metrics, and tracers.

### Evaluation Context Structure

```mermaid
classDiagram
    class evalContext {
        +evalCommandParams params
        +metrics.Metrics metrics
        +resettableProfiler profiler
        +cover.Cover cover
        +topdown.BufferTracer tracer
        +regoArgs []func(*rego.Rego)
        +evalArgs []rego.EvalOption
    }
    
    class regoArgs {
        +Query(string)
        +Load([]string, filter)
        +ParsedInput(ast.Value)
        +Capabilities(*ast.Capabilities)
        +SetRegoVersion(ast.RegoVersion)
    }
    
    class evalArgs {
        +EvalEarlyExit(bool)
        +EvalQueryTracer(tracer)
        +EvalMetrics(metrics)
    }
    
    evalContext --> regoArgs
    evalContext --> evalArgs
```

Sources: [cmd/eval.go:527-536](), [cmd/eval.go:538-712]()

## Implementation Details

### Query Evaluation Process
The core logic resides in `evalOnce` [cmd/eval.go:455-525](), which:
1. Instantiates `rego.New()` with arguments from `evalContext`.
2. Calls `PrepareForEval` or `PrepareForPartialEval` [cmd/eval.go:474-482]().
3. Executes the query and populates the `presentation.Output` struct [cmd/eval.go:484-521]().

### Exit Code Behavior
- **0**: Success.
- **1**: Result is undefined (if `--fail` is set) or defined (if `--fail-defined` is set) [cmd/eval_test.go:83-112]().
- **2**: Execution error.

Sources: [cmd/eval.go:299-310](), [cmd/eval_test.go:83-112]()

## Integration with OPA System

The `eval` command utilizes several core packages:
- **`ast`**: For parsing and compiling policies [cmd/eval.go:24]().
- **`topdown`**: For query resolution and tracing [cmd/eval.go:34]().
- **`rego`**: High-level API for evaluation [cmd/eval.go:32]().
- **`loader`**: For reading files and bundles [cmd/eval.go:29]().

### System Integration

```mermaid
flowchart TD
    E["cmd.eval"] -->|"rego.New"| R["rego.Rego"]
    R -->|"ast.NewCompiler"| C["ast.Compiler"]
    R -->|"topdown.Eval"| T["topdown.Evaluator"]
    E -->|"loader.NewFileLoader"| L["loader.Loader"]
    
    L -->|"Data/Policy"| R
    T -->|"Results"| E
```

Sources: [cmd/eval.go:360-453](), [cmd/eval.go:741-752](), [cmd/eval.go:815-853]()

---

# Page: Build Command (build)

# Build Command (build)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bench.go](cmd/bench.go)
- [cmd/bench_test.go](cmd/bench_test.go)
- [cmd/build.go](cmd/build.go)
- [cmd/build_test.go](cmd/build_test.go)
- [cmd/check.go](cmd/check.go)
- [cmd/check_test.go](cmd/check_test.go)
- [cmd/filters.go](cmd/filters.go)
- [cmd/flags.go](cmd/flags.go)
- [cmd/sign.go](cmd/sign.go)
- [cmd/sign_test.go](cmd/sign_test.go)
- [compile/compile.go](compile/compile.go)
- [compile/compile_test.go](compile/compile_test.go)
- [internal/runtime/init/init.go](internal/runtime/init/init.go)
- [internal/runtime/init/init_test.go](internal/runtime/init/init_test.go)

</details>



This page documents the `opa build` CLI command: its flags, build targets, optimization levels, and the internal compilation pipeline it invokes. For evaluation of policies at runtime, see [5.2](). For the underlying bundle file format, see [8.1](). For WASM compilation internals, see [6.1]().

---

## Purpose

`opa build` compiles one or more Rego policy files (and optionally data files) into a **bundle**: a gzipped tar archive (`.tar.gz`) that can be distributed to OPA instances, loaded into the OPA server, or evaluated directly. Depending on the selected target, the output bundle may contain rewritten Rego, a compiled WebAssembly module, or an intermediate query plan.

---

## Command Entry Point

The command is registered in `cmd/build.go` by the `initBuild` function, which creates a `cobra.Command` and attaches it to the root command. Configuration is captured in the `buildParams` struct.

**Diagram: CLI Entry to Compiler**

```mermaid
flowchart LR
    root["root cobra.Command"]
    initBuild["initBuild()"]
    buildCmd["buildCommand cobra.Command"]
    buildParams["buildParams struct"]
    doBuild["dobuild(params, args)"]
    compilerNew["compile.New()"]
    compilerBuild["Compiler.Build(ctx)"]

    root --> initBuild
    initBuild --> buildCmd
    initBuild --> buildParams
    buildCmd -->|"RunE"| doBuild
    doBuild --> compilerNew
    doBuild --> compilerBuild
```

Sources: [cmd/build.go:75-80](), [cmd/build.go:219-224](), [compile/compile.go:34-37]()

---

## Parameters Struct

All CLI state for the build command is held in `buildParams` ([cmd/build.go:29-54]()):

| Field | Type | Corresponding Flag | Description |
|---|---|---|---|
| `capabilities` | `*capabilitiesFlag` | `--capabilities` | Restrict available built-ins |
| `target` | `*util.EnumFlag` | `-t, --target` | Output target: `rego`, `wasm`, `plan` |
| `bundleMode` | `bool` | `-b, --bundle` | Treat paths as existing bundles |
| `pruneUnused` | `bool` | `--prune-unused` | Remove rules not reachable from entrypoints |
| `optimizationLevel` | `int` | `-O` | Optimization level (0–2) |
| `entrypoints` | `repeatedStringFlag` | `-e, --entrypoint` | Policy entry points (slash-separated paths) |
| `outputFile` | `string` | `-o, --output` | Output path (default: `bundle.tar.gz`) |
| `revision` | `stringptrFlag` | `-r, --revision` | Bundle manifest revision field |
| `ignore` | `[]string` | `--ignore` | File patterns to ignore |
| `debug` | `bool` | `-d, --debug` | Emit debug info during compilation |
| `algorithm` | `string` | `--signing-alg` | Signature algorithm (e.g., `RS256`) |
| `key` | `string` | `--signing-key` | Signing key path or value |
| `scope` | `string` | `--signing-scope` | Signature scope |
| `pubKey` | `string` | `--verification-key` | Public key for bundle verification |
| `pubKeyID` | `string` | `--verification-key-id` | Verification key ID (default: `"default"`) |
| `claimsFile` | `string` | `--claims-file` | JWT claims file for signing |
| `excludeVerifyFiles` | `[]string` | `--exclude-verify-files` | Files excluded from signature verification |
| `plugin` | `string` | `--plugin` | Custom bundle plugin name |
| `ns` | `string` | `--partial-namespace` | Namespace for partial evaluation results |
| `v0Compatible` | `bool` | `--v0-compatible` | Parse/compile in RegoV0 mode |
| `v1Compatible` | `bool` | `--v1-compatible` | Parse/compile in RegoV1 mode |
| `followSymlinks` | `bool` | `--follow-symlinks` | Follow symbolic links when loading |
| `wasmIncludePrint` | `bool` | `--wasm-include-print` | Include `print` built-in in WASM output |

Sources: [cmd/build.go:29-54]()

---

## Rego Version Resolution

The `regoVersion()` method on `buildParams` maps `--v0-compatible` and `--v1-compatible` flags to `ast.RegoVersion` values. `v0Compatible` takes precedence over `v1Compatible`.

```
--v0-compatible  →  ast.RegoV0
--v1-compatible  →  ast.RegoV1
(neither)        →  ast.DefaultRegoVersion
```

Sources: [cmd/build.go:64-73]()

---

## Build Targets

The `compile` package (a thin shim over `v1/compile`) defines three target constants:

| Constant | Value | Description |
|---|---|---|
| `compile.TargetRego` | `"rego"` | Default. Copies/rewrites Rego into bundle. Supports base documents. |
| `compile.TargetWasm` | `"wasm"` | Compiles policy to a WebAssembly module. Requires entrypoints. |
| `compile.TargetPlan` | `"plan"` | Compiles to an imperative IR query plan. Can be further transpiled. |

Sources: [compile/compile.go:13-26]()

**Diagram: Target Selection and Pipeline**

```mermaid
flowchart TD
    input["Input: .rego + data files"]
    loader["loader.FileLoader"]
    compiler["v1/compile.Compiler"]

    input --> loader
    loader --> compiler

    compiler -->|"TargetRego"| regoBundle["Bundle with rewritten .rego files"]
    compiler -->|"TargetWasm"| plannerStep
    compiler -->|"TargetPlan"| planBundle["Bundle with plan.json"]

    subgraph "WASM pipeline"
        plannerStep["planner.Planner.Plan()"]
        irPolicy["ir.Policy"]
        wasmCompiler["wasm.Compiler"]
        wasmModule["opa.wasm module"]

        plannerStep --> irPolicy
        irPolicy --> wasmCompiler
        wasmCompiler --> wasmModule
    end

    wasmModule --> wasmBundle["Bundle with policy.wasm"]
```

Sources: [compile/compile.go:13-26](), [compile/compile.go:32-37]()

---

## Optimization Levels

The `-O` flag controls how aggressively the compiler rewrites and inlines policies before producing the bundle. Higher levels trade compile time for smaller, faster output.

| Level | Effect |
|---|---|
| `-O 0` | No optimization. Source is bundled as-is (for `rego` target). |
| `-O 1` | Performs partial evaluation. Entrypoints required. |
| `-O 2` | Additional rewriting: dead rule pruning, copy propagation, etc. Entrypoints required. |

When optimization is enabled, at least one entrypoint must be supplied via `-e` or via `entrypoint` annotations in the policy.

Sources: [cmd/build.go:122-130](), [cmd/build.go:147-152]()

---

## Entrypoints

Entrypoints tell the compiler which rules are the "roots" of evaluation. They are required for optimization and for the `wasm` and `plan` targets.

Specified as slash-separated policy paths:

```
opa build -t wasm -e 'authz/allow' policy.rego
opa build -O 1 -e 'app/policy' .
```

Entrypoints can also be declared in the policy itself using the `entrypoint` annotation, which the compiler discovers automatically.

Sources: [cmd/build.go:35](), [cmd/build.go:147-152]()

---

## Bundle Mode (`-b`)

When `-b` is set, all input paths are treated as existing bundle files or directories following the bundle structure (with a `.manifest` file). Multiple bundles are merged. Merge conflicts (e.g., conflicting roots) cause the build to fail.

Flags that set manifest fields (like `--revision`) override the values read from input bundle manifests.

Sources: [cmd/build.go:32](), [cmd/build.go:116-121]()

---

## Bundle Signing

`opa build` can produce a signed bundle by specifying signing key material. The resulting bundle includes a `signatures.json` file. See [8.4]() for full detail on the signing mechanism.

Key flags:
- `--signing-key` — path to private key
- `--signing-alg` — algorithm (e.g., `RS256`, `ES256`)
- `--scope` — limits what is signed
- `--claims-file` — adds custom JWT claims to the signature

Sources: [cmd/build.go:40-47](), [cmd/flags.go:110-128]()

---

## Internal Compilation Flow

**Diagram: Compiler Internals**

```mermaid
sequenceDiagram
    participant build as "dobuild (cmd/build.go)"
    participant C as "v1/compile.Compiler"
    participant loader as "loader.FileLoader"
    participant ast_comp as "ast.Compiler"
    participant bundle_pkg as "bundle.Bundle"

    build->>C: "New().WithPaths().WithTarget()"
    C->>loader: "load .rego + data files"
    loader-->>C: "ast.Module list"
    C->>ast_comp: "Compile modules"
    ast_comp-->>C: "compiled modules"
    Note over C: "Target logic (Rego/Wasm/Plan)"
    C->>bundle_pkg: "Generate result bundle"
    build->>build: "Write bundle.tar.gz"
```

Sources: [compile/compile.go:34-37](), [cmd/build.go:219-224](), [internal/runtime/init/init.go:160-178]()

### Bundle Loading and Verification

The build command utilizes `initload.LoadPaths` (from `internal/runtime/init`) to handle file discovery and bundle loading. If bundle mode is enabled, it uses `loader.AsBundle` to process the input paths.

Sources: [internal/runtime/init/init.go:135-145](), [internal/runtime/init/init.go:160-178]()

---

## Output File

The default output file is `bundle.tar.gz` in the current directory. Controlled with `-o`:

```
opa build -o my_policy.tar.gz .
```

The file is a gzipped tar archive conforming to the OPA bundle format. See [8.1]() for the bundle structure specification.

---

## Example Invocations

```sh
# Basic bundle creation from current directory
opa build -b .

# Optimize at level 1 with an entrypoint
opa build -O 1 -e 'authz/allow' policy.rego

# Compile to WebAssembly
opa build -t wasm -e 'authz/allow' -o policy.wasm.tar.gz .

# Load existing bundles and merge
opa build -b bundle1.tar.gz bundle2.tar.gz -o merged.tar.gz

# Sign the bundle
opa build --signing-key private.pem --signing-alg RS256 .
```

Sources: [cmd/build.go:83-130]()

---

## Relationship to Other Commands

| Command | Difference from `build` |
|---|---|
| `opa eval` | Evaluates a query directly; can apply optimization, but does not produce a bundle artifact |
| `opa check` | Only validates Rego syntax/semantics; no bundle output |
| `opa sign` | Signs an existing bundle without compiling |
| `opa run` | Loads a pre-built bundle for serving or evaluation |

For `opa eval` with optimization, see [5.2](). For `opa check`, see [5.4](). For `opa sign`, see [5.7]().

---

# Page: Check Command (check)

# Check Command (check)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bench.go](cmd/bench.go)
- [cmd/bench_test.go](cmd/bench_test.go)
- [cmd/build.go](cmd/build.go)
- [cmd/build_test.go](cmd/build_test.go)
- [cmd/check.go](cmd/check.go)
- [cmd/check_test.go](cmd/check_test.go)
- [cmd/filters.go](cmd/filters.go)
- [cmd/flags.go](cmd/flags.go)
- [cmd/sign.go](cmd/sign.go)
- [cmd/sign_test.go](cmd/sign_test.go)
- [compile/compile.go](compile/compile.go)
- [compile/compile_test.go](compile/compile_test.go)
- [internal/runtime/init/init.go](internal/runtime/init/init.go)
- [internal/runtime/init/init_test.go](internal/runtime/init/init_test.go)

</details>



## Purpose and Scope

The `check` command provides syntax validation and static analysis for Rego policy files. It parses and compiles source files without executing them, reporting any errors found during these phases. This document covers the implementation and behavior of the `opa check` command, including its integration with OPA's capabilities system, JSON Schema validation, and bundle processing.

For policy evaluation, see [Evaluation Command (eval)](#5.2). For bundle compilation and optimization, see [Build Command (build)](#5.3).

**Sources:** [cmd/check.go:1-221]()

---

## Command Overview

The `check` command validates Rego source files through parsing and compilation without performing evaluation. It exits with a non-zero status code if any errors are detected, making it suitable for CI/CD pipelines and pre-commit hooks.

### High-Level Execution Flow

```mermaid
graph TB
    User["User invokes 'opa check'"]
    Init["initCheck() [cmd/check.go:176-220]"]
    Validate["PreRunE: validate args [cmd/check.go:188-193]"]
    Execute["RunE: checkModules() [cmd/check.go:61-121]"]
    Output["outputErrors() [cmd/check.go:160-174]"]
    Exit["Exit with status"]
    
    User --> Init
    Init --> Validate
    Validate --> Execute
    Execute --> Output
    Output --> Exit
    
    Execute --> |"Parse/Compile errors"| Output
    Execute --> |"Success"| Exit
```

**Sources:** [cmd/check.go:61-121](), [cmd/check.go:176-220]()

---

## Command Parameters

The check command is configured through the `checkParams` struct, which defines validation options and output formatting.

### Parameter Structure

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `format` | `*util.EnumFlag` | `Pretty` | Output format (`pretty` or `json`) |
| `errLimit` | `int` | `ast.CompileErrorLimitDefault` | Maximum errors before early termination |
| `ignore` | `[]string` | `[]` | File patterns to exclude |
| `bundleMode` | `bool` | `false` | Load paths as bundles |
| `capabilities` | `*capabilitiesFlag` | `nil` | OPA capabilities definition |
| `schema` | `*schemaFlags` | `nil` | JSON Schema for validation |
| `strict` | `bool` | `false` | Enable strict compiler mode |
| `regoV1` | `bool` | `false` | Check v0/v1 compatibility |
| `v0Compatible` | `bool` | `false` | Use Rego v0 |
| `v1Compatible` | `bool` | `false` | Use Rego v1 |

### Rego Version Resolution

The `regoVersion()` method on `checkParams` determines the version used for parsing and compilation based on provided flags.

```mermaid
graph LR
    checkParams["checkParams [cmd/check.go:25-36]"]
    regoVersion["regoVersion() [cmd/check.go:46-59]"]
    
    checkParams --> |"regoV1=true"| regoVersion
    checkParams --> |"v0Compatible=true"| regoVersion
    checkParams --> |"v1Compatible=true"| regoVersion
    
    regoVersion --> |"Returns"| V0CV1["ast.RegoV0CompatV1"]
    regoVersion --> |"Returns"| V0["ast.RegoV0"]
    regoVersion --> |"Returns"| V1["ast.RegoV1"]
    regoVersion --> |"Returns"| Default["ast.DefaultRegoVersion"]
```

**Sources:** [cmd/check.go:25-59](), [cmd/check.go:38-44]()

---

## Execution Logic: checkModules

The core logic resides in `checkModules`. It handles both standard file loading and bundle-mode loading, then invokes the OPA compiler.

### Bundle Mode vs File Mode

```mermaid
graph TB
    Start["checkModules() entry [cmd/check.go:61]"]
    BundleCheck{"params.bundleMode? [cmd/check.go:89]"}
    
    subgraph "Bundle Mode Path"
        LoadBundle["loader.AsBundle(path) [cmd/check.go:92]"]
        MergeBundles["bundle.Merge(bundles) [cmd/check.go:98]"]
        ConflictCheck["compiler.WithPathConflictsCheck() [cmd/check.go:105]"]
    end
    
    subgraph "File Mode Path"
        LoadFiles["loader.Filtered() [cmd/check.go:108]"]
    end
    
    subgraph "Validation"
        SetupCompiler["ast.NewCompiler() [cmd/check.go:79-85]"]
        Compile["compiler.Compile(modules) [cmd/check.go:116]"]
    end
    
    Start --> BundleCheck
    BundleCheck --> |"true"| LoadBundle
    LoadBundle --> MergeBundles
    MergeBundles --> ConflictCheck
    ConflictCheck --> SetupCompiler
    
    BundleCheck --> |"false"| LoadFiles
    LoadFiles --> SetupCompiler
    
    SetupCompiler --> Compile
```

### Path Conflict Detection
In bundle mode, `checkModules` uses `mapFinder` to emulate storage checks for data/policy conflicts. If a bundle contains data at a path that would be shadowed or conflicted by a rule, the compiler reports a `rego_compile_error`.

**Sources:** [cmd/check.go:61-121](), [cmd/check.go:124-152]()

---

## Loader and Compiler Configuration

The command configures OPA's internal components (`loader` and `ast.Compiler`) with the specified constraints.

### Loader Configuration
The `loader.FileLoader` is initialized with:
- **Rego Version**: Derived from `checkParams.regoVersion()`.
- **Annotations**: Enabled via `WithProcessAnnotation(true)`.
- **Capabilities**: Custom capabilities or defaults for the selected version.
- **Bundle Mode**: Conditional lazy loading based on file extensions.

### Compiler Configuration
The `ast.Compiler` is initialized with:
- **Strict Mode**: Enabled via `WithStrict(params.strict)`.
- **Schemas**: Loaded from `params.schema.path` using `loader.Schemas()`.
- **Type Checking**: Enabled via `WithUseTypeCheckAnnotations(true)`.
- **Print Statements**: Enabled to allow `print()` in checked modules.

**Sources:** [cmd/check.go:68-86](), [cmd/flags.go:95-100]()

---

## Error Handling and Output

If compilation fails, errors are returned as an `ast.Errors` slice and formatted for the user.

### Output Rendering

```mermaid
graph TB
    Err["compiler.Errors [cmd/check.go:117]"]
    OutFunc["outputErrors() [cmd/check.go:160]"]
    FormatCheck{"format? [cmd/check.go:166]"}
    
    JSON["pr.JSON() [cmd/check.go:168]"]
    Pretty["fmt.Fprintln() [cmd/check.go:172]"]
    
    Err --> OutFunc
    OutFunc --> FormatCheck
    FormatCheck --> |"JSON"| JSON
    FormatCheck --> |"Pretty"| Pretty
```

The JSON output utilizes the `internal/presentation` package (`pr`) to serialize error details, including location and error codes.

**Sources:** [cmd/check.go:160-174](), [cmd/check.go:199-202]()

---

## Command Registration and Flags

The `initCheck` function registers the command with Cobra and binds CLI flags to the `checkParams` struct.

### Flag Mapping

| Flag | Function | Parameter |
|------|----------|-----------|
| `--max-errors` | `addMaxErrorsFlag` | `params.errLimit` |
| `--ignore` | `addIgnoreFlag` | `params.ignore` |
| `--format` | `addOutputFormat` | `params.format` |
| `--bundle` | `addBundleModeFlag` | `params.bundleMode` |
| `--capabilities`| `addCapabilitiesFlag` | `params.capabilities` |
| `--schema` | `addSchemaFlags` | `params.schema` |
| `--strict` | `addStrictFlag` | `params.strict` |
| `--v0-v1` | `addRegoV0V1FlagWithDescription` | `params.regoV1` |
| `--v0-compatible`| `addV0CompatibleFlag` | `params.v0Compatible` |

**Sources:** [cmd/check.go:207-217](), [cmd/flags.go:26-181]()

---

# Page: Test Command (test)

# Test Command (test)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/formats/formats.go](cmd/formats/formats.go)
- [cmd/test.go](cmd/test.go)
- [cmd/test_test.go](cmd/test_test.go)
- [cover/cover.go](cover/cover.go)
- [profiler/profiler.go](profiler/profiler.go)
- [tester/reporter.go](tester/reporter.go)
- [tester/runner.go](tester/runner.go)
- [tester/runner_test.go](tester/runner_test.go)
- [v1/tester/fixture_test.go](v1/tester/fixture_test.go)
- [v1/tester/reporter.go](v1/tester/reporter.go)
- [v1/tester/reporter_test.go](v1/tester/reporter_test.go)
- [v1/tester/runner.go](v1/tester/runner.go)
- [v1/tester/runner_test.go](v1/tester/runner_test.go)
- [v1/tester/testdata/JSONReporter.json](v1/tester/testdata/JSONReporter.json)
- [v1/tester/testdata/JSONReporter_sorted.json](v1/tester/testdata/JSONReporter_sorted.json)

</details>



The `opa test` command provides a built-in framework for verifying policy behavior. It supports test discovery, execution, benchmarking, and coverage reporting. The command is primarily implemented in `cmd/test.go`, leveraging the `v1/tester` package for core logic.

## Command Architecture

The `test` command follows a lifecycle of loading, compilation, execution, and reporting.

```mermaid
flowchart TD
    subgraph "CLI Layer (cmd/test.go)"
        TestCmd["opa test"] --> NewParams["newTestCommandParams()"]
        NewParams --> OPATest["opaTest()"]
        OPATest --> Load["tester.LoadWithParserOptions()"]
        Load --> CompileSetup["compileAndSetupTests()"]
        CompileSetup --> RunTestsLoop["runTests() Loop"]
    end

    subgraph "Execution Layer (v1/tester/runner.go)"
        RunTestsLoop --> RunnerRun["Runner.RunTests()"]
        RunnerRun --> FindTests["Find test_ rules"]
        FindTests --> EvalTest["rego.Eval()"]
        EvalTest --> ResultChan["Result Channel"]
    end

    subgraph "Reporting Layer (v1/tester/reporter.go)"
        ResultChan --> Reporter["Reporter.Report()"]
        Reporter --> Pretty["PrettyReporter"]
        Reporter --> JSON["JSONReporter"]
        Reporter --> Cov["JSONCoverageReporter"]
    end

    OPATest -- "watch=true" --> Watcher["startWatcher()"]
    Watcher --> Load
```
Sources: [cmd/test.go:97-185](), [v1/tester/runner.go:262-271](), [v1/tester/reporter.go:24-28]().

## Test Discovery and Execution

OPA identifies tests based on naming conventions in Rego modules.

### Discovery Logic
- **Prefix Requirement**: Rules must start with `test_` to be considered test cases [v1/tester/runner.go:37-38]().
- **Skipping**: Rules starting with `todo_test_` are discovered but marked as skipped [v1/tester/runner.go:40-41]().
- **Sub-tests**: OPA supports table-driven or "sub-tests" if a rule generates multiple results (e.g., using `some x in ...` in the rule head) [v1/tester/runner.go:65-70]().

### Implementation Space Mapping

| Natural Language Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| Test Discovery Prefix | `TestPrefix` | [v1/tester/runner.go:37-38]() |
| Execution Engine | `Runner` struct | [v1/tester/runner.go:262-271]() |
| Test Result | `Result` struct | [v1/tester/runner.go:137-150]() |
| Benchmark Logic | `Runner.RunBenchmarks` | [v1/tester/runner.go:300-310]() |

## Coverage Reporting

The `test` command integrates with the `cover` package to provide line-level coverage analysis.

### Coverage Flow
1. **Tracer Setup**: When `--coverage` is enabled, a `cover.Cover` object is initialized and passed to the `Runner` as a `QueryTracer` [cmd/test.go:46](), [v1/tester/runner_test.go:42-45]().
2. **Event Collection**: During evaluation, the topdown engine sends events to the coverage tracer [v1/tester/runner.go:265-265]().
3. **Threshold Validation**: If `--threshold` is provided, the command compares the calculated coverage against the threshold and exits with code 2 if it falls short [cmd/test.go:107-110](), [cmd/test.go:230-233]().

```mermaid
flowchart LR
    Eval["Topdown Evaluator"] -- "Events" --> Tracer["cover.Cover (Tracer)"]
    Tracer -- "Report()" --> Reporter["JSONCoverageReporter"]
    Reporter -- "Calculate %" --> Threshold["Threshold Check"]
    Threshold -- "< Threshold" --> Exit2["Exit Code 2"]
```
Sources: [cmd/test.go:47-47](), [cmd/test.go:230-233](), [cover/cover.go:13-13]().

## Benchmarking

When the `--bench` flag is used, OPA switches from standard test execution to a benchmarking mode using Go's `testing.B` infrastructure.

- **Initialization**: Calls `testing.Init()` to set up Go's internal benchmarking flags [cmd/test.go:194-194]().
- **Memory Profiling**: If `--benchmem` is enabled, the `BenchmarkOptions` struct is configured to report allocations [cmd/test.go:196-198]().
- **Output Formats**: Supports standard OPA formats or `gobench` format for compatibility with tools like `benchstat` [cmd/test.go:74-74](), [v1/tester/reporter.go:236-253]().

Sources: [cmd/test.go:51-52](), [cmd/test.go:190-199](), [v1/tester/reporter.go:38-38]().

## Output Formats and Filtering

The command supports multiple output reporters via the `Reporter` interface [v1/tester/reporter.go:24-28]().

### Reporters
- **PrettyReporter**: Human-readable output with optional verbose details, failure lines, and local variable values [v1/tester/reporter.go:31-39]().
- **JSONReporter**: Machine-readable array of test results [v1/tester/reporter.go:264-267]().

### Trace Filtering
When tests fail, OPA can provide a "Pretty Trace." The `filterTrace` function in `cmd/test.go` refines this output based on the `--explain` flag (e.g., `fails`, `full`, `notes`) [cmd/test.go:246-255]().

```mermaid
flowchart TD
    Result["Test Result (Fail)"] --> Filter["filterTrace()"]
    Filter -- "explain=fails" --> FailsOnly["Filter to FailOp events"]
    Filter -- "explain=notes" --> NotesOnly["Filter to Note events"]
    Filter -- "verbose=true" --> FullTrace["Full Lineage"]
    FullTrace --> PrettyTrace["topdown.PrettyTrace()"]
```
Sources: [cmd/test.go:246-255](), [cmd/test_test.go:29-153](), [v1/tester/reporter.go:199-230]().

## Watch Mode

The `--watch` flag enables continuous testing.

- **Watcher**: Uses `fsnotify` via the `pathwatcher` internal package to monitor the filesystem [cmd/test.go:20-21]().
- **Re-execution**: When a file change is detected, the command re-loads the modules and re-runs the test suite [cmd/test.go:163-184]().
- **Store Handling**: In watch mode, OPA typically uses an in-memory store that is refreshed on each run [cmd/test.go:168-175]().

Sources: [cmd/test.go:60-61](), [cmd/test.go:163-184]().

---

# Page: Exec Command (exec)

# Exec Command (exec)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yaml](.golangci.yaml)
- [cmd/exec.go](cmd/exec.go)
- [cmd/exec_test.go](cmd/exec_test.go)
- [cmd/internal/exec/exec.go](cmd/internal/exec/exec.go)
- [cmd/internal/exec/exec_test.go](cmd/internal/exec/exec_test.go)
- [cmd/internal/exec/json_reporter.go](cmd/internal/exec/json_reporter.go)
- [cmd/internal/exec/json_reporter_test.go](cmd/internal/exec/json_reporter_test.go)
- [cmd/internal/exec/params.go](cmd/internal/exec/params.go)
- [cmd/internal/exec/params_test.go](cmd/internal/exec/params_test.go)
- [cmd/internal/exec/parser.go](cmd/internal/exec/parser.go)
- [cmd/internal/exec/parser_test.go](cmd/internal/exec/parser_test.go)
- [cmd/internal/exec/std_in_reader.go](cmd/internal/exec/std_in_reader.go)
- [v1/test/e2e/distributedtracing/distributedtracing_test.go](v1/test/e2e/distributedtracing/distributedtracing_test.go)

</details>



This page documents the `opa exec` command: its purpose, flags, execution model, output format, and exit code behavior. The `exec` command is distinct from `opa eval` (see [Evaluation Command (eval)](#5.2)) in that it operates in batch mode against a set of input files, uses the full OPA plugin lifecycle via the SDK, and is controlled by an OPA configuration file rather than direct CLI flags. For the SDK internals used by `exec`, see [Go SDK](#10.1).

---

## Purpose

`opa exec` evaluates a configured OPA policy against one or more input files in a single-shot (non-server) run. It is suited for CI pipelines, local testing against collections of input documents, or any scenario requiring batch evaluation without standing up an OPA server.

Key distinguishing behaviors:
- Accepts a directory of input files (`.json`, `.yaml`, `.yml`) and processes each one recursively.
- Loads policy via an OPA configuration file or `--bundle`, not inline `--data` flags.
- Runs the plugin lifecycle (Discovery → Bundle → Status → Decision → Decision Logs) exactly once.
- Outputs a structured JSON report keyed by file path.

---

## Command Registration

The command is defined in `cmd/exec.go` and registered under the root cobra command by `initExec`.

**Entry point flow:**

```mermaid
flowchart TD
    A["initExec(root *cobra.Command)"] --> B["cobra.Command{Use: exec}"]
    B --> C["RunE calls runExec(params)"]
    C --> D["runExec: sets timeout context"]
    D --> E["runExecWithContext(ctx, params)"]
    E --> F["validateMinimumInput(params)"]
    F --> G["setupLogging(...)"]
    G --> H["setupConfig(...)"]
    H --> I["sdk.New(ctx, sdk.Options{...})"]
    I --> J["triggerPlugins: discovery.Name, bundle.Name, status.Name"]
    J --> K["wait on <-ready channel"]
    K --> L["exec.Exec(ctx, opa, params)"]
    L --> M["triggerPlugins: logs.Name"]
    M --> N["opa.Stop(ctx)"]
```

Sources: [cmd/exec.go:28-96](), [cmd/exec.go:98-168]()

---

## Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--bundle` / `-b` | `string[]` | — | Load bundle from path(s). |
| `--config-file` / `-c` | `string` | — | OPA configuration file. |
| `--set` | `string[]` | — | Override config values inline. |
| `--set-file` | `string[]` | — | Override config values from files. |
| `--decision` | `string` | `""` | Set decision to evaluate (overrides default). |
| `--fail` | `bool` | `false` | Exits with non-zero exit code on undefined/empty result and errors. |
| `--fail-defined` | `bool` | `false` | Exits with non-zero exit code on defined/non-empty result and errors. |
| `--fail-non-empty` | `bool` | `false` | Exits with non-zero exit code on non-empty result and errors. |
| `--stdin-input` / `-I` | `bool` | `false` | Read input document from stdin rather than a static file. |
| `--timeout` | `duration` | `0` | Set exec timeout (e.g., '5m'). |
| `--log-level` / `-l` | `enum` | `error` | Set log level (debug, info, error). |
| `--log-format` | `enum` | `json` | Set log format (text, json, json-pretty). |
| `--v0-compatible` | `bool` | `false` | Use OPA v0 semantics. |
| `--v1-compatible` | `bool` | `false` | Use OPA v1 semantics. |

Sources: [cmd/exec.go:78-94](), [cmd/internal/exec/params.go:13-33]()

---

## Params Struct

The `exec.Params` struct is the central configuration object passed from the cobra layer into the core execution logic.

```mermaid
classDiagram
    class Params {
        +Paths []string
        +Output io.Writer
        +ConfigFile string
        +ConfigOverrides []string
        +BundlePaths []string
        +Decision string
        +Fail bool
        +FailDefined bool
        +FailNonEmpty bool
        +StdIn bool
        +Timeout time.Duration
        +V0Compatible bool
        +V1Compatible bool
        +validateParams() error
    }
    class NewParams {
        <<factory>>
        +NewParams(w io.Writer) *Params
    }
    NewParams ..> Params : creates
```

`NewParams(w io.Writer)` initializes `OutputFormat` as JSON and sets the default log level to `error`.

Sources: [cmd/internal/exec/params.go:13-33](), [cmd/internal/exec/params.go:35-42]()

---

## Execution Model

The `exec` command starts a minimal OPA runtime using the SDK and then drives the plugin lifecycle manually, since there is no persistent server.

**Plugin lifecycle (one-shot):**

```mermaid
sequenceDiagram
    participant CLI as "runExecWithContext"
    participant SDK as "sdk.New"
    participant Disc as "discovery"
    participant Bndl as "bundle"
    participant Stat as "status"
    participant Exec as "exec.Exec"
    participant Logs as "logs"

    CLI->>SDK: "New(ctx, sdk.Options{...})"
    CLI->>CLI: "triggerPlugins([discovery, bundle, status])"
    CLI->>SDK: "wait on <-ready"
    CLI->>Exec: "Exec(ctx, opa, params)"
    Exec-->>CLI: "results written to Output"
    CLI->>CLI: "triggerPlugins([logs])"
    CLI->>SDK: "opa.Stop(ctx)"
```

The `ready` channel is provided to `sdk.New`; `runExecWithContext` blocks on it until OPA has loaded all configured bundles. If the context deadline is exceeded before `ready` fires, it returns an error.

Sources: [cmd/exec.go:129-168](), [cmd/exec.go:170-179]()

---

## Core Exec Logic (`cmd/internal/exec`)

The package `cmd/internal/exec` contains the actual evaluation loop, decoupled from the cobra CLI layer.

### Input Dispatch

```mermaid
flowchart TD
    A["Exec(ctx, opa, params)"] --> B{"params.StdIn?"}
    B -- "true" --> C["execOnStdIn()"]
    B -- "false" --> D["execOnInputFiles(params)"]
    C --> E["stdInReader reads os.Stdin"]
    E --> F["utilParser.Parse(...)"]
    F --> G["r.StoreDecision(&input, '--stdin-input')"]
    D --> H["listAllPaths(params.Paths)"]
    H --> I["parse(item.Path)"]
    I --> J{"extension matches?"}
    J -- ".json/.yaml/.yml" --> K["utilParser.Parse(...)"]
    J -- "no match" --> L["skip file"]
    K --> M["r.StoreDecision(input, path)"]
    G --> N["r.Close()"]
    M --> N
    N --> O["r.ReportFailure()"]
```

### File Format Support

Only files with extensions registered in the `parsers` map are processed; all others are ignored.

| Extension | Parser | Implementation |
|-----------|--------|----------------|
| `.json` | `utilParser` | `util.Unmarshal` |
| `.yaml` | `utilParser` | `util.Unmarshal` |
| `.yml` | `utilParser` | `util.Unmarshal` |

Sources: [cmd/internal/exec/exec.go:14-21](), [cmd/internal/exec/exec.go:32-54](), [cmd/internal/exec/parser.go:13-23]()

---

## JSON Reporter (`jsonReporter`)

The `jsonReporter` buffers results and executes decisions using the SDK.

**`result` struct fields:**

```mermaid
classDiagram
    class result {
        +DecisionID string
        +Path string
        +Error error
        +Result *any
    }
    class jsonReporter {
        -w io.Writer
        -buf []result
        -errorCount int
        -failCount int
        -decisionFunc func(...)
        +StoreDecision(input *any, itemPath string)
        +Close() error
        +ReportFailure() error
    }
    jsonReporter "1" *-- "many" result : "collects"
```

`StoreDecision` calls `opa.Decision`, wraps the outcome in a `result`, and appends it to `buf`. On `Close()`, the buffer is serialized as `{"result": [...]}`.

Sources: [cmd/internal/exec/json_reporter.go:13-29](), [cmd/internal/exec/json_reporter.go:45-72]()

---

## Exit Codes and Failure Logic

The `ReportFailure()` method on `jsonReporter` evaluates if the command should exit with a non-zero status based on the flags:

| Flag | Logic |
|------|-------|
| `--fail` | Increments `failCount` if `rs.Result == nil` (undefined). |
| `--fail-defined` | Increments `failCount` if `rs.Result != nil`. |
| `--fail-non-empty` | Increments `failCount` if result is a non-empty array or non-nil value. |

If any of these flags are set and `failCount > 0` or `errorCount > 0`, `ReportFailure()` returns a formatted error which causes the CLI to exit with code 1.

Sources: [cmd/internal/exec/json_reporter.go:51-71](), [cmd/internal/exec/json_reporter.go:74-86]()

---

## Stdin Input Handling

When `--stdin-input` is enabled, `stdInReader` consumes lines from `os.Stdin` until an empty line is encountered or EOF is reached.

```go
func (sr *stdInReader) ReadInput() string {
	var lines []string
	in := bufio.NewScanner(sr.Reader)
	for {
		in.Scan()
		line := in.Text()
		if len(line) == 0 {
			break
		}
		lines = append(lines, line)
	}
	return strings.Join(lines, "\n")
}
```

Sources: [cmd/internal/exec/std_in_reader.go:9-25](), [cmd/internal/exec/exec.go:56-68]()

---

## Comparison: `exec` vs `eval`

| Feature | `opa exec` | `opa eval` |
|---------|-----------|-----------|
| **Input** | Batch (Files/Dirs) or Stdin | Single `--input` or Stdin |
| **Policy** | Configuration/Bundles | `--data`, `--bundle`, or inline query |
| **Lifecycle** | SDK Plugins (Discovery, Bundles) | Manual load |
| **Output** | JSON Report (Batch) | Multiple (JSON, Pretty, etc.) |
| **Failure Flags** | `--fail`, `--fail-defined`, `--fail-non-empty` | Exit code based on undefined result |

Sources: [cmd/exec.go:38-57](), [cmd/internal/exec/params.go:13-33]()

---

# Page: Other Commands

# Other Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/env.go](ast/env.go)
- [cmd/deps.go](cmd/deps.go)
- [cmd/eval.go](cmd/eval.go)
- [cmd/eval_test.go](cmd/eval_test.go)
- [cmd/fmt.go](cmd/fmt.go)
- [cmd/fmt_test.go](cmd/fmt_test.go)
- [cmd/inspect.go](cmd/inspect.go)
- [cmd/inspect_test.go](cmd/inspect_test.go)
- [cmd/oracle.go](cmd/oracle.go)
- [cmd/oracle_test.go](cmd/oracle_test.go)
- [cmd/parse.go](cmd/parse.go)
- [cmd/parse_test.go](cmd/parse_test.go)
- [cmd/refactor.go](cmd/refactor.go)
- [cmd/refactor_test.go](cmd/refactor_test.go)
- [cmd/version.go](cmd/version.go)
- [cmd/version_test.go](cmd/version_test.go)
- [internal/bundle/inspect/inspect.go](internal/bundle/inspect/inspect.go)
- [internal/bundle/inspect/inspect_test.go](internal/bundle/inspect/inspect_test.go)
- [internal/presentation/presentation.go](internal/presentation/presentation.go)
- [internal/presentation/presentation_test.go](internal/presentation/presentation_test.go)
- [internal/rego/opa/engine.go](internal/rego/opa/engine.go)
- [refactor/refactor.go](refactor/refactor.go)
- [rego/errors.go](rego/errors.go)
- [types/decode.go](types/decode.go)
- [types/types.go](types/types.go)
- [v1/format/testfiles/v1/test_future_kw_import.rego](v1/format/testfiles/v1/test_future_kw_import.rego)
- [v1/format/testfiles/v1/test_future_kw_import.rego.formatted](v1/format/testfiles/v1/test_future_kw_import.rego.formatted)
- [v1/format/testfiles/v1/test_rego_v1.rego](v1/format/testfiles/v1/test_rego_v1.rego)
- [v1/format/testfiles/v1/test_rego_v1.rego.formatted](v1/format/testfiles/v1/test_rego_v1.rego.formatted)
- [version/wasm.go](version/wasm.go)

</details>



This page documents the remaining OPA CLI commands not covered by dedicated pages: `opa fmt` (formatting), `opa deps` (dependency analysis), `opa bench` (benchmarking), `opa sign` (bundle signing), `opa inspect` (bundle inspection), `opa oracle` (query analysis), `opa refactor` (code modification), and `opa version`.

---

## Command Overview

The OPA CLI is built using the `cobra` library. Each command is initialized in a dedicated `init<Command>` function and added to the root command.

| Command | Source File | Primary Purpose |
|---|---|---|
| `opa fmt` | [cmd/fmt.go]() | Reformat Rego source files to canonical style |
| `opa deps` | [cmd/deps.go]() | Analyze base and virtual document dependencies |
| `opa bench` | [cmd/bench.go]() | Benchmark Rego queries or E2E evaluation |
| `opa sign` | [cmd/sign.go]() | Generate digital signatures for bundles |
| `opa inspect` | [cmd/inspect.go]() | Inspect bundle manifest, namespaces, and WASM |
| `opa oracle` | [cmd/oracle.go]() | Answer questions about Rego (find definition, etc.) |
| `opa refactor` | [cmd/refactor.go]() | Apply automated refactorings (e.g., package renaming) |
| `opa version` | [cmd/version.go]() | Print build and version metadata |

**CLI Registration Flow**

```mermaid
flowchart LR
    root["root cobra.Command"]
    root --> initFmt["initFmt()"]
    root --> initDeps["initDeps()"]
    root --> initBench["initBench()"]
    root --> initSign["initSign()"]
    root --> initInspect["initInspect()"]
    root --> initOracle["initOracle()"]
    root --> initRefactor["initRefactor()"]
    root --> initVersion["initVersion()"]

    initFmt --> fmtCmd["fmt Command"]
    initDeps --> depsCmd["deps Command"]
    initBench --> benchCmd["bench Command"]
    initSign --> signCmd["sign Command"]
    initInspect --> inspectCmd["inspect Command"]
    initOracle --> oracleCmd["oracle Command"]
    initRefactor --> refactorCmd["refactor Command"]
    initVersion --> versionCmd["version Command"]
```
Sources: [cmd/fmt.go:252-270](), [cmd/deps.go:53-115](), [cmd/bench.go:68-150](), [cmd/sign.go:47-130](), [cmd/inspect.go:130-155](), [cmd/oracle.go:58-95](), [cmd/refactor.go:54-95](), [cmd/version.go:34-60]()

---

## `opa fmt`

The `fmt` command reformats Rego source files. It can overwrite files in-place, list files requiring changes, or output a diff.

### Implementation Details
The command uses `fmtCommandParams` to manage state [cmd/fmt.go:23-34](). It relies on the `v1/format` package for the actual transformation logic.

*   **Entry Point**: `opaFmt` [cmd/fmt.go:64-97]() iterates through provided paths and calls `formatFile`.
*   **Logic**: `formatFile` [cmd/fmt.go:99-197]() reads the file, configures `format.Opts` based on the requested Rego version (V0 vs V1), and calls `format.SourceWithOpts`.
*   **Validation**: If `--check-result` is enabled, the formatted output is parsed again via `ast.ParseModuleWithOpts` to ensure the formatter did not produce invalid syntax [cmd/fmt.go:139-145]().

### Format Pipeline

```mermaid
flowchart TD
    CLI["opa fmt CLI"] --> Params["fmtCommandParams"]
    Params --> Version["regoVersion() Logic"]
    Version --> Opts["format.Opts"]
    Opts --> Core["format.SourceWithOpts"]
    Core --> Diff["doDiff() (Optional)"]
    Core --> Write["os.Write (Optional Overwrite)"]
```
Sources: [cmd/fmt.go:49-62](), [cmd/fmt.go:117-137](), [cmd/fmt.go:230-234]()

---

## `opa deps`

Analyzes a Rego query to determine which **Base Documents** (external data/input) and **Virtual Documents** (rules) are required for evaluation.

### Dependency Analysis Logic
1.  **Parse**: The query is parsed into an `ast.Body` [cmd/deps.go:118-121]().
2.  **Load**: Policies are loaded from `--data` or `--bundle` paths using `loader.NewFileLoader()` [cmd/deps.go:125-147]().
3.  **Compile**: An `ast.Compiler` processes the modules [cmd/deps.go:149-152]().
4.  **Analyze**:
    *   `dependencies.Base(compiler, query)`: Identifies external data references [cmd/deps.go:154-157]().
    *   `dependencies.Virtual(compiler, query)`: Identifies rule dependencies [cmd/deps.go:159-162]().
5.  **Present**: Results are wrapped in `presentation.DepAnalysisOutput` and rendered as JSON or a Pretty table [cmd/deps.go:164-175]().

Sources: [cmd/deps.go:117-175](), [internal/presentation/presentation.go:41-44]()

---

## `opa bench`

Benchmarks query performance. It supports two modes:
1.  **Local Mode**: Evaluates the query repeatedly using Go's `testing.Benchmark` infrastructure.
2.  **E2E Mode**: Starts an embedded OPA server and benchmarks full HTTP request/response cycles [cmd/bench.go:152-165]().

### Performance Metrics
The output includes standard benchmark metrics (`ns/op`, `B/op`, `allocs/op`) and can include detailed OPA metrics (e.g., `timer_rego_query_eval_ns`) if the `--metrics` flag is set [cmd/bench.go:56-66]().

Sources: [cmd/bench.go:46-54](), [cmd/bench.go:156-165]()

---

## `opa sign`

Generates digital signatures for bundles to ensure integrity and authenticity.

### Signing Process
The command uses `signCmdParams` [cmd/sign.go:26-33]().
1.  **Load**: Loads files from the specified paths.
2.  **Hash**: Computes SHA-256 hashes for all files in the bundle [cmd/sign.go:36-39]().
3.  **Sign**: Generates a JWT containing the file hashes, signed using the specified algorithm (default `RS256`) and key [cmd/sign.go:47-130]().
4.  **Output**: Writes the JWT to a `.signatures.json` file in the bundle root.

Sources: [cmd/sign.go:47-130](), [cmd/flags.go:102-104]()

---

## `opa inspect`

Provides a technical summary of bundle contents.

### Data Flow
The command calls `inspect.FileForRegoVersion` [internal/bundle/inspect/inspect.go:37-43](), which:
1.  **Loads Bundle**: Uses `loader.AsBundle` with lazy loading enabled [internal/bundle/inspect/inspect.go:46-54]().
2.  **Extracts Metadata**: Parses the `Manifest`, extracts `WasmModules`, and maps `Namespaces` (package paths to file paths) [internal/bundle/inspect/inspect.go:58-64]().
3.  **Analyzes Annotations**: If requested, builds an `ast.AnnotationSet` and flattens it for display [internal/bundle/inspect/inspect.go:66-89]().
4.  **Checks Capabilities**: Compiles the modules to determine required OPA capabilities [internal/bundle/inspect/inspect.go:118-125]().

Sources: [internal/bundle/inspect/inspect.go:24-31](), [cmd/inspect.go:103-128]()

---

## `opa oracle`

An experimental command for IDE-like features. It can perform various "questions" against a codebase:
*   `find-definition`: Locate where a reference is defined.
*   `find-usages`: Find all references to a specific rule or variable.
*   `type-at`: Determine the inferred type of an expression.

Sources: [cmd/oracle.go:58-95]()

---

## `opa refactor`

Automates code transformations. Currently supports package renaming.
*   **Logic**: Uses the `refactor` package to parse modules, identify package declarations, and update them while maintaining correct references across the workspace.

Sources: [cmd/refactor.go:54-95](), [refactor/refactor.go:1-20]()

---

## `opa version`

Displays detailed build information.

### Version Metadata
The command outputs a `Version` struct containing:
*   `Version`: The OPA release version.
*   `BuildCommit`: The Git SHA of the build.
*   `BuildTimestamp`: When the binary was compiled.
*   `GoVersion`: The version of Go used for compilation.
*   `Platform`: Target OS and Architecture.

Sources: [cmd/version.go:18-32](), [cmd/version.go:62-108]()

---

# Page: WebAssembly Support

# WebAssembly Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/compiler/wasm/opa/callgraph.csv](internal/compiler/wasm/opa/callgraph.csv)
- [internal/compiler/wasm/opa/opa.go](internal/compiler/wasm/opa/opa.go)
- [internal/compiler/wasm/opa/opa.wasm](internal/compiler/wasm/opa/opa.wasm)
- [internal/compiler/wasm/optimizations.go](internal/compiler/wasm/optimizations.go)
- [internal/compiler/wasm/wasm.go](internal/compiler/wasm/wasm.go)
- [internal/planner/planner.go](internal/planner/planner.go)
- [internal/planner/planner_test.go](internal/planner/planner_test.go)
- [v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml](v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml)
- [wasm/Dockerfile](wasm/Dockerfile)
- [wasm/Makefile](wasm/Makefile)
- [wasm/src/json.c](wasm/src/json.c)
- [wasm/src/json.h](wasm/src/json.h)
- [wasm/src/lib/math.h](wasm/src/lib/math.h)
- [wasm/src/lib/wctype.h](wasm/src/lib/wctype.h)
- [wasm/src/libc++/__config_site](wasm/src/libc++/__config_site)
- [wasm/src/libc++/__threading_support](wasm/src/libc++/__threading_support)
- [wasm/src/libc++/hash.cc](wasm/src/libc++/hash.cc)
- [wasm/src/libc++/minimal.cc](wasm/src/libc++/minimal.cc)
- [wasm/src/malloc.c](wasm/src/malloc.c)
- [wasm/src/malloc.h](wasm/src/malloc.h)
- [wasm/src/value.c](wasm/src/value.c)
- [wasm/src/value.h](wasm/src/value.h)
- [wasm/tests/test.c](wasm/tests/test.c)

</details>



## Purpose and Scope

This document describes the WebAssembly (Wasm) support in the Open Policy Agent (OPA), detailing how Rego policies are compiled to WebAssembly modules and how these modules are executed. It covers the architecture, the compilation pipeline from Rego to WASM, the C/C++ runtime library, and integration points.

This is a high-level overview. For deep technical details, see the following child pages:
- [WASM Compilation Pipeline](#6.1) — Details on the IR Planner (`planner.go`), Intermediate Representation (`ir.go`), and the WASM Compiler (`wasm.go`).
- [WASM Runtime](#6.2) — Details on the `opa.wasm` C/C++ runtime, memory management (`opa_malloc`), and the evaluation entry point.
- [WASM Built-in Functions](#6.3) — Details on the implementation of built-in functions in C/C++ and the host dispatch mechanism.
- [WASM Integration](#6.4) — Details on `wasmtime-go` integration, SDK usage, and the plugin system.

## System Architecture

The OPA WebAssembly system bridges the high-level Rego language with low-level binary execution. The process involves translating Rego AST into a flat Intermediate Representation (IR), which is then compiled into WASM bytecode that links against a pre-compiled C/C++ runtime.

### Rego to WASM Entity Mapping

The following diagram maps natural language concepts to the specific code entities that implement them.

**Rego to WASM Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Policy["Rego Policy"]
        Intermediate["Intermediate Representation"]
        Binary["WASM Binary"]
        Host["Host Integration"]
    end

    subgraph "Code Entity Space"
        Planner["internal/planner/Planner"]
        IRPolicy["v1/ir/Policy"]
        WasmCompiler["internal/compiler/wasm/Compiler"]
        OpaWasm["internal/compiler/wasm/opa/opa.wasm"]
        WasmTime["wasmtime-go (external)"]
    end

    Policy --> Planner
    Planner --> IRPolicy
    IRPolicy --> WasmCompiler
    WasmCompiler --> OpaWasm
    OpaWasm --> Host
    Host --> WasmTime
```
Sources: [internal/planner/planner.go:32-50](), [internal/compiler/wasm/wasm.go:27-79](), [internal/compiler/wasm/opa/opa.go:5-21]()

## IR Planner

Before compilation to WASM, Rego policies are transformed into a simplified Intermediate Representation (IR). The `planner.Planner` (defined in `internal/planner/planner.go`) is responsible for this stage. It processes a `QuerySet` [internal/planner/planner.go:21-25]() and a set of `ast.Module` objects to produce an `ir.Policy` [v1/ir/ir.go:1-50]().

The planner performs several critical tasks:
1.  **Rule Organization**: It builds a trie of functions based on package paths [internal/planner/planner.go:134-161]().
2.  **Variable Mapping**: It maps Rego variables to flat IR `Local` slots [internal/planner/planner.go:76-79]().
3.  **Built-in Resolution**: It identifies which built-in functions are required (`externs`) and which are provided by the environment (`decls`) [internal/planner/planner.go:38-39]().

For details, see [WASM Compilation Pipeline](#6.1).

## WASM Compiler

The `wasm.Compiler` (defined in `internal/compiler/wasm/wasm.go`) translates the `ir.Policy` into a functional WebAssembly module. It does not compile from scratch; instead, it uses a pre-compiled base module called `opa.wasm` [internal/compiler/wasm/opa/opa.wasm:1-13]() as a template.

The compiler performs the following:
- **String Interning**: Static strings from the policy are embedded into the WASM data segments [internal/compiler/wasm/wasm.go:35-45]().
- **Function Translation**: IR instructions are mapped to WASM opcodes using the `internal/wasm/instruction` package [internal/compiler/wasm/wasm.go:18-20]().
- **ABI Versioning**: It exports `opa_wasm_abi_version` (Major: 1, Minor: 3) to ensure compatibility with host runtimes [internal/compiler/wasm/wasm.go:28-33]().

Sources: [internal/compiler/wasm/wasm.go:1-80](), [internal/compiler/wasm/opa/opa.go:12-21]()

## WASM Runtime (C/C++ Library)

The core of OPA's WASM support is a C/C++ runtime library located in the `wasm/src/` directory. This library provides the fundamental data structures and memory management required for policy evaluation.

### Memory and Value Management
The runtime implements a custom memory allocator (`opa_malloc` and `opa_free`) [wasm/src/malloc.c:134-150]() and a comprehensive value system. Every Rego value (Object, Array, Set, Number, etc.) is represented as an `opa_value` struct [wasm/src/value.h:27-30]().

**WASM Runtime Entry Points**
```mermaid
classDiagram
    class OpaWasmRuntime {
        +opa_malloc(size)
        +opa_free(ptr)
        +opa_eval(ctx)
        +opa_value_parse(json)
        +opa_json_dump(value)
    }
    class MemoryManager {
        +opa_heap_ptr_get()
        +opa_heap_ptr_set(ptr)
        +opa_heap_blocks_stash()
    }
    class ValueSystem {
        +opa_value_add_path()
        +opa_value_remove_path()
        +opa_value_compare()
    }
    OpaWasmRuntime --> MemoryManager : "uses"
    OpaWasmRuntime --> ValueSystem : "manipulates"
```
Sources: [internal/compiler/wasm/opa/opa.wasm:11-12](), [wasm/src/malloc.c:134-150](), [wasm/src/value.h:119-131]()

### Built-in Function Dispatch
The runtime includes native implementations for many built-ins (arithmetic, aggregates, etc.) [internal/compiler/wasm/wasm.go:81-121](). For built-ins not implemented in C, the runtime uses a dispatch mechanism (`opa_builtin0` through `opa_builtin4`) to call back into the host environment [internal/compiler/wasm/opa/opa.wasm:1-2]().

For details, see [WASM Runtime](#6.2) and [WASM Built-in Functions](#6.3).

## Integration and Execution

WASM modules are typically integrated into OPA via the `wasmtime-go` runtime. This allows OPA to execute compiled policies at high speeds outside of the standard Go `topdown` evaluator.

Key integration points include:
- **OPA Build**: The `opa build -t wasm` command triggers the entire pipeline [internal/compiler/wasm/wasm.go:311-322]().
- **SDK**: The OPA Go SDK can load WASM modules for policy evaluation [internal/compiler/wasm/opa/opa.go:19-21]().
- **Embedded Bytecode**: The `internal/compiler/wasm/opa` package embeds the base `opa.wasm` binary using `go:embed` [internal/compiler/wasm/opa/opa.go:12-13]().

For details, see [WASM Integration](#6.4).

## Build System

The WASM library is built using a `Makefile` in the `wasm/` directory [wasm/Makefile:1-5](). It supports both local builds (using `clang` and `wasm-ld`) and Docker-based builds using the `openpolicyagent/opa-wasm-builder` image [wasm/Makefile:10-12]().

Sources: [wasm/Makefile:1-20](), [wasm/Makefile:184-191]()

---

# Page: WASM Compilation Pipeline

# WASM Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/compiler/wasm/opa/callgraph.csv](internal/compiler/wasm/opa/callgraph.csv)
- [internal/compiler/wasm/opa/opa.go](internal/compiler/wasm/opa/opa.go)
- [internal/compiler/wasm/opa/opa.wasm](internal/compiler/wasm/opa/opa.wasm)
- [internal/compiler/wasm/wasm.go](internal/compiler/wasm/wasm.go)
- [internal/planner/planner.go](internal/planner/planner.go)
- [internal/planner/planner_test.go](internal/planner/planner_test.go)
- [internal/planner/rules.go](internal/planner/rules.go)
- [internal/planner/rules_test.go](internal/planner/rules_test.go)
- [v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml](v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml)
- [v1/test/cases/testdata/v1/withkeyword/test-with-builtin-mock.yaml](v1/test/cases/testdata/v1/withkeyword/test-with-builtin-mock.yaml)
- [v1/test/cases/testdata/v1/withkeyword/test-with-function-mock.yaml](v1/test/cases/testdata/v1/withkeyword/test-with-function-mock.yaml)
- [wasm/src/json.c](wasm/src/json.c)
- [wasm/src/json.h](wasm/src/json.h)
- [wasm/src/malloc.c](wasm/src/malloc.c)
- [wasm/src/malloc.h](wasm/src/malloc.h)
- [wasm/src/value.c](wasm/src/value.c)
- [wasm/src/value.h](wasm/src/value.h)
- [wasm/tests/test.c](wasm/tests/test.c)

</details>



This document explains the compilation process that transforms Rego policies into WebAssembly (WASM) modules. The pipeline consists of three main stages: parsing Rego into an Abstract Syntax Tree (AST), converting the AST to an Intermediate Representation (IR) using the planner, and compiling the IR into a WASM module. For information about the runtime environment and executing compiled modules, see [WASM Runtime](6.2).

## Overview

The WASM compilation pipeline transforms Rego policies into executable WebAssembly modules through a three-stage process:

1.  **Parsing**: Rego source code is parsed into an Abstract Syntax Tree (`ast.Module`).
2.  **IR Generation**: The planner (`internal/planner`) converts the AST into an Intermediate Representation (`ir.Policy`).
3.  **WASM Compilation**: The WASM compiler (`internal/compiler/wasm`) transforms the IR into a WASM module.

Each stage performs specific transformations that prepare the policy for efficient execution in a WASM environment. The planner is responsible for query planning, rule compilation, and initial optimization. The WASM compiler generates WASM instructions, manages the memory layout, and links against a pre-compiled base WASM module (`opa.wasm`) that provides runtime support functions.

## Compilation Pipeline Architecture

The compilation pipeline consists of three main components that transform Rego policies into executable WASM modules:

**Compilation Pipeline Overview**

```mermaid
flowchart TD
    A["Rego Source"] --> B["ast.Parser"]
    B --> C["ast.Module"]
    C --> D["planner.Planner"]
    D --> E["ir.Policy"]
    E --> F["wasm.Compiler"]
    G["opa.wasm\n(Base Module)"] --> F
    F --> H["WASM Binary"]
    
    subgraph "Stage 1: Parsing"
    B
    C
    end
    
    subgraph "Stage 2: IR Generation"
    D
    E
    end
    
    subgraph "Stage 3: WASM Compilation"
    F
    G
    H
    end
```

### Stage 1: Parsing (AST Generation)
The `ast.Parser` transforms Rego source code into an Abstract Syntax Tree. The AST represents the syntactic structure of the policy with nodes for rules, queries, expressions, and terms.

### Stage 2: IR Generation (Planning)
The `planner.Planner` converts the AST into an Intermediate Representation (IR) defined in `v1/ir`. This stage resolves variable scopes, transforms rules into functions, and linearizes query execution.

### Stage 3: WASM Compilation
The `wasm.Compiler` transforms the IR into WASM bytecode. It utilizes a pre-compiled core library (`internal/compiler/wasm/opa/opa.wasm`) which contains the OPA value model and built-in function implementations.

Sources:
- [internal/planner/planner.go:32-50]()
- [internal/compiler/wasm/wasm.go:8-25]()
- [internal/compiler/wasm/opa/opa.go:12-21]()

## The IR Planner

The IR planner is implemented by the `planner.Planner` struct, which converts AST modules and queries into an `ir.Policy`.

**Planner Structure and State**

The `Planner` maintains several data structures during planning:

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `policy` | `*ir.Policy` | Result of planning - contains all IR functions and plans [internal/planner/planner.go:33]() |
| `queries` | `[]QuerySet` | Input queries to plan [internal/planner/planner.go:34]() |
| `modules` | `[]*ast.Module` | Input modules containing rules [internal/planner/planner.go:35]() |
| `rules` | `*ruletrie` | Trie structure for rule lookup [internal/planner/planner.go:40]() |
| `funcs` | `*funcstack` | Stack of functions being planned [internal/planner/planner.go:42]() |
| `vars` | `*varstack` | Variable bindings in current scope [internal/planner/planner.go:45]() |
| `lnext` | `ir.Local` | Next variable ID to allocate [internal/planner/planner.go:47]() |

**Planning Process**

```mermaid
flowchart TD
    A["Planner.Plan()"] --> B["buildFunctrie()"]
    B --> C["planQueries()"]
    C --> D["planExterns()"]
    
    subgraph "Rule Handling"
    B --> E["planRules()"]
    E --> F["ir.Func"]
    end
    
    subgraph "Query Handling"
    C --> G["planQuery()"]
    G --> H["ir.Plan"]
    end
```

### Rule Planning
The planner converts Rego rules into IR functions. For each rule, it:
1.  **Creates function signature**: Allocates parameters for `data` and `input`. By default, `input` is mapped to `ir.Input` (0) and `data` to `ir.Data` (1) [internal/planner/planner.go:76-79]().
2.  **Plans rule body**: Converts Rego expressions into IR statements.
3.  **Generates return logic**: Sets up the return value based on rule kind (complete, partial set, partial object) [internal/planner/planner.go:163-225]().

Rules are organized in a `ruletrie` structure that allows efficient lookup by path during the `buildFunctrie` phase [internal/planner/planner.go:134-161]().

Sources:
- [internal/planner/planner.go:32-85]()
- [internal/planner/planner.go:117-132]()
- [internal/planner/planner.go:163-225]()

## Intermediate Representation (IR)

The IR is a platform-agnostic, low-level representation of the policy. It is defined in the `ir` package.

### IR Data Structures

**Policy (`ir.Policy`)**
The top-level container for a planned policy, including static data, plans (entrypoints), and functions (rules) [internal/planner/planner.go:67-71]().

**Locals (`ir.Local`)**
Local variables are represented as integers.
- `ir.Input`: Mapping to the `input` document [internal/planner/planner.go:77]().
- `ir.Data`: Mapping to the `data` document [internal/planner/planner.go:78]().

**Operands (`ir.Operand`)**
Operands can be local variables or constant values (strings, numbers, booleans, etc.).

Sources:
- [internal/planner/planner.go:67-85]()
- [internal/planner/planner.go:209-225]()

## The WASM Compiler

The `wasm.Compiler` transforms IR into WASM bytecode by linking against the `opa.wasm` base module.

### ABI Versioning
The compiler records the WASM ABI version in exported global variables to ensure compatibility with the runtime:
- `opa_wasm_abi_version`: Set to `1` [internal/compiler/wasm/wasm.go:29]().
- `opa_wasm_abi_minor_version`: Set to `3` [internal/compiler/wasm/wasm.go:31]().

### Built-in Function Mapping
The compiler maps Rego built-in names to their corresponding C-implemented WASM function names in the base module:

| Rego Built-in | WASM C Function |
| :--- | :--- |
| `plus` | `opa_arith_plus` [internal/compiler/wasm/wasm.go:82]() |
| `count` | `opa_agg_count` [internal/compiler/wasm/wasm.go:114]() |
| `json.marshal` | `opa_json_marshal` [internal/compiler/wasm/wasm.go:137]() |
| `regex.match` | `opa_regex_match` [internal/compiler/wasm/wasm.go:161]() |

### Base Module (opa.wasm)
The `internal/compiler/wasm/opa/opa.wasm` binary contains the core logic for:
- **Memory Management**: `opa_malloc` and `opa_free` [internal/compiler/wasm/opa/opa.wasm:12]().
- **Value Model**: Logic for `opa_value` types (Null, Boolean, Number, String, Array, Object, Set) [internal/compiler/wasm/wasm.go:36-45]().
- **Parsing**: `opa_json_parse` and `opa_value_parse` [internal/compiler/wasm/opa/opa.wasm:12]().

Sources:
- [internal/compiler/wasm/wasm.go:27-45]()
- [internal/compiler/wasm/wasm.go:81-165]()
- [internal/compiler/wasm/opa/opa.wasm:11-12]()

## C Runtime Implementation (wasm/src)

The base module is compiled from C sources that implement the OPA data model and heap.

### Memory Management (`malloc.c`)
The heap is managed starting from `__heap_base` (set by the linker) [wasm/src/malloc.c:11]().
- **Stashing**: The runtime supports stashing and restoring free lists via `opa_heap_blocks_stash` and `opa_heap_blocks_restore` [wasm/src/malloc.c:181-203](). This is used during evaluation to manage memory pressure.
- **Allocation**: `opa_malloc` handles requests by checking fixed-size free lists (4, 8, 16, 64 bytes) or a varying list for larger blocks [wasm/src/malloc.c:32-38]().

### Value System (`value.c`, `value.h`)
The `opa_value` struct uses a `type` byte to distinguish between Rego types [wasm/src/value.h:27-30]().
- **Interning**: Optimized types for `OPA_STRING_INTERNED` and `OPA_BOOLEAN_INTERNED` exist to reduce allocation overhead [wasm/src/value.h:19-20]().
- **Iteration**: Functions like `opa_value_iter` provide a unified way to traverse Arrays, Objects, and Sets [wasm/src/value.c:244-260]().

### JSON Engine (`json.c`)
The WASM runtime includes a JSON lexer and parser to handle input and data.
- **Lexing**: `opa_json_lex_read` identifies tokens like `null`, `true`, `false`, and handles string escaping [wasm/src/json.c:258-308]().
- **Set Literals**: The lexer has an optional mode for `set()` literals [wasm/src/json.c:230-256]().

Sources:
- [wasm/src/malloc.c:9-46]()
- [wasm/src/malloc.c:181-203]()
- [wasm/src/value.h:12-25]()
- [wasm/src/value.c:244-260]()
- [wasm/src/json.c:258-308]()

## Built-in Call Dispatching

When the WASM module executes a built-in, it calls out to the host environment via import functions if the built-in is not implemented natively in C.

```mermaid
flowchart LR
    A["Compiled WASM Logic"] --> B["opa_builtinX dispatcher"]
    B --> C["Host Environment (Go/Node)"]
    
    subgraph "Imports"
    D["env.opa_builtin0"]
    E["env.opa_builtin1"]
    F["env.opa_builtin2"]
    G["env.opa_builtin3"]
    H["env.opa_builtin4"]
    end
    
    B --- D
    B --- E
    B --- F
    B --- G
    B --- H
```

The `opa.wasm` module exports these imports as part of its environment requirements [internal/compiler/wasm/opa/opa.wasm:1]().

Sources:
- [internal/compiler/wasm/opa/opa.wasm:1]()
- [internal/compiler/wasm/opa/callgraph.csv:225-229]()

---

# Page: WASM Runtime

# WASM Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/compiler/wasm/opa/callgraph.csv](internal/compiler/wasm/opa/callgraph.csv)
- [internal/compiler/wasm/opa/opa.go](internal/compiler/wasm/opa/opa.go)
- [internal/compiler/wasm/opa/opa.wasm](internal/compiler/wasm/opa/opa.wasm)
- [internal/compiler/wasm/optimizations.go](internal/compiler/wasm/optimizations.go)
- [internal/compiler/wasm/wasm.go](internal/compiler/wasm/wasm.go)
- [internal/planner/planner.go](internal/planner/planner.go)
- [internal/planner/planner_test.go](internal/planner/planner_test.go)
- [v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml](v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml)
- [wasm/Dockerfile](wasm/Dockerfile)
- [wasm/Makefile](wasm/Makefile)
- [wasm/README.md](wasm/README.md)
- [wasm/src/arithmetic.c](wasm/src/arithmetic.c)
- [wasm/src/arithmetic.h](wasm/src/arithmetic.h)
- [wasm/src/bits-builtins.c](wasm/src/bits-builtins.c)
- [wasm/src/bits-builtins.h](wasm/src/bits-builtins.h)
- [wasm/src/json.c](wasm/src/json.c)
- [wasm/src/json.h](wasm/src/json.h)
- [wasm/src/lib/bits.h](wasm/src/lib/bits.h)
- [wasm/src/lib/ctype.h](wasm/src/lib/ctype.h)
- [wasm/src/lib/errno.h](wasm/src/lib/errno.h)
- [wasm/src/lib/locale.h](wasm/src/lib/locale.h)
- [wasm/src/lib/math.h](wasm/src/lib/math.h)
- [wasm/src/lib/printf.h](wasm/src/lib/printf.h)
- [wasm/src/lib/signal.h](wasm/src/lib/signal.h)
- [wasm/src/lib/stdio.h](wasm/src/lib/stdio.h)
- [wasm/src/lib/stdlib.h](wasm/src/lib/stdlib.h)
- [wasm/src/lib/string.h](wasm/src/lib/string.h)
- [wasm/src/lib/wctype.h](wasm/src/lib/wctype.h)
- [wasm/src/libc++/__config_site](wasm/src/libc++/__config_site)
- [wasm/src/libc++/__threading_support](wasm/src/libc++/__threading_support)
- [wasm/src/libc++/hash.cc](wasm/src/libc++/hash.cc)
- [wasm/src/libc++/minimal.cc](wasm/src/libc++/minimal.cc)
- [wasm/src/malloc.c](wasm/src/malloc.c)
- [wasm/src/malloc.h](wasm/src/malloc.h)
- [wasm/src/mpd.c](wasm/src/mpd.c)
- [wasm/src/mpd.h](wasm/src/mpd.h)
- [wasm/src/std.h](wasm/src/std.h)
- [wasm/src/str.h](wasm/src/str.h)
- [wasm/src/value.c](wasm/src/value.c)
- [wasm/src/value.h](wasm/src/value.h)
- [wasm/tests/test.c](wasm/tests/test.c)

</details>



## Purpose and Scope

This page documents the `opa.wasm` C/C++ runtime library: the pre-compiled WebAssembly module that provides the execution substrate for OPA WASM policies. It covers the `opa_value` in-memory data model, the custom heap allocator (`opa_malloc`/`opa_free`), heap snapshot primitives for multi-evaluation reuse, the exported evaluation API, and how the compiled binary is embedded in Go.

For how Rego is compiled into IR and then into a WASM module that *links against* this runtime, see [WASM Compilation Pipeline](#6.1). For the `opa_builtin0`–`opa_builtin4` dispatch mechanism and specific C/C++ built-in implementations, see [WASM Built-in Functions](#6.3). For how the final `.wasm` bundle is loaded and executed in Go, see [WASM Integration](#6.4).

---

## Source Layout

The runtime source lives under the `wasm/` directory. The compiled binary and its companion call graph are checked in under `internal/compiler/wasm/opa/`.

| Path | Language | Purpose |
|---|---|---|
| `wasm/src/value.h`, `wasm/src/value.c` | C | `opa_value` type definitions and operations |
| `wasm/src/malloc.h`, `wasm/src/malloc.c` | C | Custom heap allocator |
| `wasm/src/json.h`, `wasm/src/json.c` | C | JSON lexer, parser, and serializer |
| `wasm/src/object.h`, `wasm/src/object.c` | C | Object-specific built-in helpers |
| `wasm/src/regex.cc` | C++ | RE2-based regex operations |
| `wasm/Makefile` | Make | Build and test orchestration |
| `wasm/tests/test.c` | C | Unit tests (executed via Node.js) |
| `internal/compiler/wasm/opa/opa.go` | Go | Embeds `opa.wasm` and `callgraph.csv` |
| `internal/compiler/wasm/opa/callgraph.csv` | CSV | Call graph of all runtime functions |

Sources: [wasm/src/value.h:1-31](), [wasm/src/malloc.h:1-20](), [wasm/src/json.h:1-15](), [internal/compiler/wasm/opa/opa.go:1-27]()

---

## Go Binary Embedding

The compiled `opa.wasm` binary and `callgraph.csv` are embedded directly into the Go binary at build time using Go's `embed` package.

[internal/compiler/wasm/opa/opa.go:1-27]()

| Symbol | Type | Description |
|---|---|---|
| `wasmBase` | `[]byte` | Raw WASM bytecode embedded via `//go:embed opa.wasm` |
| `callGraphCSV` | `[]byte` | Caller→callee CSV embedded via `//go:embed callgraph.csv` |
| `Bytes()` | `func() []byte` | Returns WASM bytecode to the IR compiler |
| `CallGraphCSV()` | `func() []byte` | Returns the call graph; used to determine reachable built-ins |

The `callgraph.csv` is used by `internal/compiler/wasm/wasm.go` to decide which RE2-related functions are reachable, enabling dead-code elimination from policies that do not use regex built-ins.

**Diagram: Binary Embedding Flow**

```mermaid
flowchart LR
    wasm_src["wasm/src/*.c, *.cc"]
    opawasm["internal/compiler/wasm/opa/opa.wasm"]
    callgraph["internal/compiler/wasm/opa/callgraph.csv"]
    opago["internal/compiler/wasm/opa/opa.go\n//go:embed"]
    wasmBase["wasmBase []byte"]
    callGraphCSV_var["callGraphCSV []byte"]
    Bytes_fn["Bytes() []byte"]
    CallGraphCSV_fn["CallGraphCSV() []byte"]
    wasmcompiler["internal/compiler/wasm/wasm.go"]

    wasm_src -->|"make build"| opawasm
    wasm_src -->|"make build"| callgraph
    opawasm --> opago
    callgraph --> opago
    opago --> wasmBase
    opago --> callGraphCSV_var
    wasmBase --> Bytes_fn
    callGraphCSV_var --> CallGraphCSV_fn
    Bytes_fn --> wasmcompiler
    CallGraphCSV_fn --> wasmcompiler
```

Sources: [internal/compiler/wasm/opa/opa.go:1-27](), [internal/compiler/wasm/wasm.go:1-30](), [wasm/Makefile:96-103]()

---

## ABI Versioning

The WASM module exports two global variables that identify the ABI version. The IR compiler (`wasm.go`) checks these when loading the base module.

| Exported Global | Value | Constant in `wasm.go` |
|---|---|---|
| `opa_wasm_abi_version` | `1` (major) | `opaWasmABIVersionVal` |
| `opa_wasm_abi_minor_version` | `3` (minor) | `opaWasmABIMinorVersionVal` |

Sources: [internal/compiler/wasm/wasm.go:28-33]()

---

## `opa_value` Data Model

All OPA values inside the WASM module are represented as `opa_value *` pointers. The first byte of every heap-allocated value is a `type` discriminant. Each concrete type begins with an `opa_value hdr` field, making them castable from a base pointer.

### Type Constants

Defined in `wasm/src/value.h`:

| Constant | Integer | Concrete Type |
|---|---|---|
| `OPA_NULL` | 1 | — (no data) |
| `OPA_BOOLEAN` | 2 | `opa_boolean_t` |
| `OPA_NUMBER` | 3 | `opa_number_t` |
| `OPA_STRING` | 4 | `opa_string_t` |
| `OPA_ARRAY` | 5 | `opa_array_t` |
| `OPA_OBJECT` | 6 | `opa_object_t` |
| `OPA_SET` | 7 | `opa_set_t` |
| `OPA_STRING_INTERNED` | 8 | (treated as `OPA_STRING` by `opa_value_type()`) |
| `OPA_BOOLEAN_INTERNED` | 9 | (treated as `OPA_BOOLEAN` by `opa_value_type()`) |

The matching type constants in the Go IR compiler are `opaTypeNull` through `opaTypeBooleanInterned` in `wasm.go`.

Numbers have two internal representations:

| Constant | Value | Meaning |
|---|---|---|
| `OPA_NUMBER_REPR_INT` | 1 | Native integer (fits in 64-bit integer) |
| `OPA_NUMBER_REPR_REF` | 2 | Arbitrary-precision string reference (via `mpdecimal`) |

Interned strings and booleans are deduplicated singletons. `opa_value_type()` normalizes them to `OPA_STRING` / `OPA_BOOLEAN`, but `opa_value_free()` and `opa_value_shallow_copy()` inspect `node->type` directly to avoid freeing interned constants.

Sources: [wasm/src/value.h:1-50](), [wasm/src/value.c:30-47](), [internal/compiler/wasm/wasm.go:36-46]()

**Diagram: `opa_value` Type Hierarchy**

```mermaid
graph TD
    base["opa_value\nunsigned char type"]
    bool_t["opa_boolean_t\nOPA_BOOLEAN = 2\nbool v"]
    num_t["opa_number_t\nOPA_NUMBER = 3\nint repr\nint v (REPR_INT)\nconst char* s + len (REPR_REF)"]
    str_t["opa_string_t\nOPA_STRING = 4\nconst char* v, size_t len"]
    arr_t["opa_array_t\nOPA_ARRAY = 5\nopa_value** elems\nlen, cap (initial cap = 10)"]
    obj_t["opa_object_t\nOPA_OBJECT = 6\nhash-map, load_factor = 0.7\nmin_buckets = 8"]
    set_t["opa_set_t\nOPA_SET = 7\nhash-set, load_factor = 0.7\nmin_buckets = 8"]
    interned_s["OPA_STRING_INTERNED = 8\n(dedup constant)"]
    interned_b["OPA_BOOLEAN_INTERNED = 9\n(dedup constant)"]

    base --> bool_t
    base --> num_t
    base --> str_t
    base --> arr_t
    base --> obj_t
    base --> set_t
    str_t -.->|"variant"| interned_s
    bool_t -.->|"variant"| interned_b
```

Sources: [wasm/src/value.h:1-50](), [wasm/src/value.c:1-15]()

### Key `opa_value` Operations

| Function | Description |
|---|---|
| `opa_value_type(v)` | Returns canonical type integer |
| `opa_value_compare(a, b)` | Compares two values; returns negative/zero/positive |
| `opa_value_get(v, key)` | Looks up a key in array, object, or set |
| `opa_value_iter(v, prev)` | Iterates over elements; pass `NULL` to start |
| `opa_value_length(v)` | Returns element count |
| `opa_value_merge(a, b)` | Deep-merges two objects |
| `opa_value_shallow_copy(v)` | Produces a shallow copy |
| `opa_value_free(v)` | Frees a value and its children |
| `opa_value_add_path(base, path, val)` | Inserts a value at the given path |
| `opa_value_remove_path(base, path)` | Removes a value at the given path |

Sources: [wasm/src/value.c:30-100](), [wasm/src/value.h:1-60]()

---

## Memory Management

The runtime uses a custom heap allocator operating within WASM linear memory. No system `malloc` is used.

### Heap Layout

```
__heap_base          heap_ptr          heap_top
     |                   |                |
     v                   v                v
     [=== allocated =====>|--- free gap ---|--- WASM pages --->]
```

- `__heap_base` — set by the LLD linker; marks the start of the heap region
- `heap_ptr` — advances monotonically as blocks are allocated from the top
- `heap_top` — boundary of committed WASM memory pages (each page = 65536 bytes)

When `heap_ptr` reaches `heap_top`, `opa_malloc` calls `memory.grow` to commit additional pages.

Sources: [wasm/src/malloc.c:6-12]()

### Free Lists

Freed memory is tracked in segregated free lists to reduce fragmentation. `opa_free` coalesces adjacent free blocks. Block splitting occurs when a free block is significantly larger than the requested size; if the remainder would be too small, the entire oversized block is returned unsplit.

| Category | Block Size |
|---|---|
| Fixed | 4 bytes |
| Fixed | 8 bytes |
| Fixed | 16 bytes |
| Fixed | 64 bytes |
| Variable | 128 bytes or more |

Each `heap_block` carries a `size`, a `prev` pointer, and a `next` pointer (doubly-linked list). The minimum allocation size is 4 bytes; smaller requests are rounded up.

Sources: [wasm/src/malloc.c:14-40]()

### Allocator API

| Function | Signature | Description |
|---|---|---|
| `opa_malloc` | `(size_t size) -> void*` | Allocates `size` bytes; grows WASM pages if needed |
| `opa_free` | `(void *ptr)` | Returns block to free list; merges adjacent free blocks |
| `opa_realloc` | `(void *ptr, size_t size) -> void*` | Resize an existing allocation |
| `opa_free_bulk` | `(void *ptr)` | Marks block for deferred release |
| `opa_free_bulk_commit` | `()` | Commits all pending deferred frees |

Sources: [wasm/src/malloc.h:1-20](), [wasm/src/malloc.c:1-100]()

### Heap Snapshot / Restore

A key performance design is checkpoint-based heap management. The host loads the data document once, saves a heap checkpoint, then resets after each evaluation to discard per-eval allocations without a full GC sweep.

| Function | Description |
|---|---|
| `opa_heap_ptr_get()` | Returns the current heap allocation pointer |
| `opa_heap_ptr_set(ptr)` | Resets the heap pointer; discards all allocations above it |
| `opa_heap_top_get()` | Returns the top of committed WASM memory pages |
| `opa_heap_blocks_stash()` | Saves the current free block list and clears it |
| `opa_heap_blocks_restore()` | Restores the previously stashed free block list |
| `opa_heap_stash_clear()` | Discards the stash without restoring (abandons saved state) |

All six are exported from the WASM module and called by the host runtime.

Sources: [wasm/src/malloc.h:10-25](), [wasm/src/malloc.c:1-100](), [wasm/tests/test.c:217-248]()

---

## JSON Parsing and Serialization

The runtime includes a hand-written JSON lexer/parser. The lexer context `opa_json_lex` holds the input buffer pointer, current position, and length. Parsing returns an `opa_value *` tree allocated on the WASM heap.

| Function | Description |
|---|---|
| `opa_json_parse(str, len)` | Parses a JSON byte string into an `opa_value *` tree |
| `opa_json_dump(v)` | Serializes an `opa_value *` tree to a null-terminated, heap-allocated JSON string |
| `opa_value_parse(str, len)` | Alternate parse entry point (also exported) |
| `opa_value_dump(v)` | Alternate dump entry point (also exported) |

Sources: [wasm/src/json.h:1-20](), [wasm/src/json.c:1-50]()

---

## Exported Evaluation API

The base `opa.wasm` module exports a set of functions that the host calls to drive evaluation. In addition, it *imports* a set of built-in dispatch functions that the host must implement.

### Host-Provided Imports

The WASM module declares these imports under the `env` namespace, which the host must supply:

| Import | Purpose |
|---|---|
| `env.opa_builtin0(id, ctx)` | Dispatch a built-in with 0 arguments |
| `env.opa_builtin1(id, ctx, arg0)` | Dispatch a built-in with 1 argument |
| `env.opa_builtin2(id, ctx, arg0, arg1)` | Dispatch a built-in with 2 arguments |
| `env.opa_builtin3(id, ctx, arg0, arg1, arg2)` | Dispatch a built-in with 3 arguments |
| `env.opa_builtin4(id, ctx, arg0, arg1, arg2, arg3)` | Dispatch a built-in with 4 arguments |
| `env.opa_abort(msg_ptr)` | Abort on unrecoverable error |

Sources: [internal/compiler/wasm/opa/opa.wasm:1-3]()

### Exported Functions

| Export | Description |
|---|---|
| `memory` | The WASM linear memory (shared with host) |
| `opa_eval_ctx_new` | Allocates and returns a new evaluation context |
| `opa_eval_ctx_set_input(ctx, val)` | Sets the input `opa_value *` on the context |
| `opa_eval_ctx_set_data(ctx, val)` | Sets the data `opa_value *` on the context |
| `opa_eval_ctx_set_entrypoint(ctx, id)` | Sets the entrypoint index to evaluate |
| `opa_eval(ctx)` | Executes policy evaluation; returns `0` on success |
| `opa_eval_ctx_get_result(ctx)` | Returns the result `opa_value *` |
| `opa_json_parse(str, len)` | Parses a JSON string into an `opa_value *` |
| `opa_json_dump(v)` | Serializes `opa_value *` to a heap-allocated JSON string |
| `opa_malloc(size)` | Allocates bytes |
| `opa_free(ptr)` | Frees bytes |
| `opa_value_free(v)` | Frees a value tree |
| `opa_heap_ptr_get` | Gets the current heap pointer |
| `opa_heap_ptr_set(ptr)` | Sets the heap pointer |
| `opa_heap_blocks_stash` | Saves the free block list |
| `opa_heap_blocks_restore` | Restores the free block list |
| `opa_heap_stash_clear` | Clears the stash without restoring |
| `opa_value_add_path(base, path, val)` | Adds a value at a path |
| `opa_value_remove_path(base, path)` | Removes a value at a path |

Sources: [internal/compiler/wasm/opa/opa.wasm:11-12](), [internal/compiler/wasm/wasm.go:49-80]()

### Evaluation Sequence

**Diagram: Host–Runtime Evaluation Sequence**

```mermaid
sequenceDiagram
    participant H as "Host (Go/JS)"
    participant W as "opa.wasm"

    H->>W: opa_json_parse(data_bytes, len)
    W-->>H: data_val (opa_value*)
    H->>W: opa_heap_ptr_get()
    W-->>H: heap_snapshot (uint32)
    H->>W: opa_heap_blocks_stash()

    loop "Per evaluation"
        H->>W: opa_eval_ctx_new()
        W-->>H: ctx (opa_value*)
        H->>W: opa_json_parse(input_bytes, len)
        W-->>H: input_val
        H->>W: opa_eval_ctx_set_input(ctx, input_val)
        H->>W: opa_eval_ctx_set_data(ctx, data_val)
        H->>W: opa_eval_ctx_set_entrypoint(ctx, ep_id)
        H->>W: opa_eval(ctx)
        W-->>H: 0 (success)
        H->>W: opa_eval_ctx_get_result(ctx)
        W-->>H: result_val
        H->>W: opa_json_dump(result_val)
        W-->>H: json_string (char* in WASM memory)
        H->>W: opa_heap_ptr_set(heap_snapshot)
        H->>W: opa_heap_blocks_restore()
    end
```

Sources: [internal/compiler/wasm/opa/opa.wasm:11-12](), [wasm/src/malloc.h:10-25]()

### Incremental Data Updates

`opa_value_add_path` and `opa_value_remove_path` allow the host to apply incremental patches to the loaded data document without re-parsing the entire JSON blob. This is used when the bundle plugin updates individual data paths.

---

## Internal Runtime Functions

In addition to the host-facing exports, the runtime exposes internal C functions called by IR-compiled policy code. These are linked into the policy-specific section appended by `wasm.go`.

| Category | Functions |
|---|---|
| Constructors | `opa_null`, `opa_boolean`, `opa_number_int`, `opa_number_ref`, `opa_string_terminated`, `opa_array_with_cap`, `opa_object`, `opa_set` |
| Mutators | `opa_array_append`, `opa_object_insert`, `opa_set_add`, `opa_value_number_set_int` |
| Memoization | `opa_memoize_init`, `opa_memoize_push`, `opa_memoize_pop`, `opa_memoize_insert`, `opa_memoize_get` |
| Entrypoint dispatch | `opa_mapping_init`, `opa_mapping_lookup` |
| Error handling | `opa_abort`, `opa_runtime_error` |
| Arithmetic (via mpdecimal) | `opa_number_to_bf`, `opa_bf_to_number`, `opa_mpd_init` |
| Alloc init | `opa_malloc_init` |

The `opa_mapping_init` and `opa_mapping_lookup` functions implement the entrypoint dispatch table that routes an integer entrypoint ID to the compiled plan function for that policy query.

The memoize functions implement per-evaluation result caching for rule calls, so that recursive or multiply-referenced rules are not evaluated more than once per evaluation.

Sources: [internal/compiler/wasm/wasm.go:49-80](), [internal/compiler/wasm/opa/callgraph.csv:1-50]()

---

## Build System

The `opa.wasm` binary is built from the C/C++ sources using Clang targeting `wasm32-unknown-unknown-wasm`.

| Aspect | Value |
|---|---|
| C Compiler | Clang |
| C++ Compiler | Clang++ |
| Target triple | `wasm32-unknown-unknown-wasm` |
| C++ standard | C++17 |
| Optimization (release) | `-O3` |
| Optimization (debug) | `-O1 -gdwarf -DDEBUG` |
| Builder image | `openpolicyagent/opa-wasm-builder:1.7` |
| Primary output | `_obj/opa.wasm` |
| Call graph output | `_obj/callgraph.csv` |
| Test binary | `_obj/opa-test.wasm` (run by `node test.js`) |

Key compiler flags restrict the WASM feature set to maximize host compatibility:

| Flag | Purpose |
|---|---|
| `-nodefaultlibs` | No system libraries |
| `-mno-bulk-memory` | No WASM bulk memory proposal |
| `-mno-multivalue` | No multi-value returns |
| `-mno-reference-types` | No reference types |
| `-mno-sign-ext` | No sign-extension ops |
| `-fno-exceptions` / `-fno-rtti` | No C++ exceptions or RTTI |

The C++ sources (`regex.cc` and supporting RE2 files) are compiled with additional flags to disable threading and localization (`-D_LIBCPP_HAS_NO_THREADS`, `-D_LIBCPP_HAS_NO_LOCALIZATION`).

The `callgraph.csv` is generated as a build artifact alongside `opa.wasm` and committed to the repository. The Go build system then picks it up via `go:embed` in `opa.go`.

Sources: [wasm/Makefile:1-160]()

---

## Relationship to the IR Compiler

The IR compiler in `internal/compiler/wasm/wasm.go` calls `opa.Bytes()` to retrieve the base `opa.wasm` binary, parses it as a WASM module, and appends policy-specific function sections. These functions reference the internal runtime functions above by name.

The `builtinsFunctions` map in `wasm.go` specifies the mapping from Rego built-in names to their C runtime function names (for example, `ast.Plus.Name` → `"opa_arith_plus"`). The `IsWasmEnabled` function checks this map to determine whether a built-in can be compiled to WASM.

The `builtinsUsingRE2` array (implied by callgraph usage) pulls in the RE2 library. At link time, `CallGraphCSV()` is used to check if any of these are transitively reachable; if not, the RE2 code is excluded.

Sources: [internal/compiler/wasm/wasm.go:82-194](), [internal/compiler/wasm/opa/opa.go:15-26]()

---

# Page: WASM Built-in Functions

# WASM Built-in Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/compiler/wasm/opa/callgraph.csv](internal/compiler/wasm/opa/callgraph.csv)
- [internal/compiler/wasm/opa/opa.go](internal/compiler/wasm/opa/opa.go)
- [internal/compiler/wasm/opa/opa.wasm](internal/compiler/wasm/opa/opa.wasm)
- [internal/compiler/wasm/wasm.go](internal/compiler/wasm/wasm.go)
- [internal/planner/planner.go](internal/planner/planner.go)
- [internal/planner/planner_test.go](internal/planner/planner_test.go)
- [v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml](v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml)
- [wasm/src/aggregates.c](wasm/src/aggregates.c)
- [wasm/src/glob-compiler.cc](wasm/src/glob-compiler.cc)
- [wasm/src/glob-compiler.h](wasm/src/glob-compiler.h)
- [wasm/src/glob-lexer.cc](wasm/src/glob-lexer.cc)
- [wasm/src/glob-lexer.h](wasm/src/glob-lexer.h)
- [wasm/src/glob-parser.cc](wasm/src/glob-parser.cc)
- [wasm/src/glob-parser.h](wasm/src/glob-parser.h)
- [wasm/src/glob.cc](wasm/src/glob.cc)
- [wasm/src/json.c](wasm/src/json.c)
- [wasm/src/json.h](wasm/src/json.h)
- [wasm/src/malloc.c](wasm/src/malloc.c)
- [wasm/src/malloc.h](wasm/src/malloc.h)
- [wasm/src/object.c](wasm/src/object.c)
- [wasm/src/object.h](wasm/src/object.h)
- [wasm/src/regex.cc](wasm/src/regex.cc)
- [wasm/src/strings.c](wasm/src/strings.c)
- [wasm/src/strings.h](wasm/src/strings.h)
- [wasm/src/value.c](wasm/src/value.c)
- [wasm/src/value.h](wasm/src/value.h)
- [wasm/tests/test-glob.cc](wasm/tests/test-glob.cc)
- [wasm/tests/test.c](wasm/tests/test.c)
- [wasm/tests/test.h](wasm/tests/test.h)

</details>



This page documents how Rego built-in functions are implemented and dispatched within the OPA WebAssembly runtime. It covers the two-tier dispatch model (`opa_builtin0`–`opa_builtin4` for host-provided externals vs. native WASM implementations), the `builtinsFunctions` mapping table, the C/C++ source files that implement native built-ins, the RE2 integration, and the callgraph mechanism.

For the overall compilation pipeline that produces the WASM module, see [6.1](). For how the compiled module is loaded and executed at runtime, see [6.2](). For how WASM policies are wired into the OPA plugin system, see [6.4]().

---

## Overview: Two Tiers of Built-in Dispatch

Not every Rego built-in function has a native implementation compiled into `opa.wasm`. The WASM compiler splits built-ins into two categories:

| Category | Description | Dispatch |
|---|---|---|
| **Native** | Implemented in C/C++, compiled into `opa.wasm` | Direct WASM `call` instruction |
| **External** | Implemented in Go (topdown), called back from WASM | `opa_builtin0` – `opa_builtin4` imports |

The deciding factor is whether a built-in name appears as a key in `builtinsFunctions` in [internal/compiler/wasm/wasm.go:81-179](). If it does, the WASM compiler emits a direct call. If it does not, the built-in is registered as an `externalFunc` and called through one of the five dispatcher imports.

---

## The `builtinsFunctions` Map

[internal/compiler/wasm/wasm.go:81-179]() defines `builtinsFunctions`, a `map[string]string` from Rego built-in name to the C function symbol name inside `opa.wasm`. For example:

```go
ast.Plus.Name:                       "opa_arith_plus",
ast.RegexMatch.Name:                  "opa_regex_match",
ast.ObjectFilter.Name:               "builtin_object_filter",
ast.JSONMarshal.Name:                "opa_json_marshal",
```

The helper function `IsWasmEnabled(bi string) bool` at [internal/compiler/wasm/wasm.go:191-194]() is used by other subsystems to test whether a built-in has a native WASM implementation.

**WASM-native built-ins by category:**

| Category | Rego Built-ins (examples) | WASM Symbol (examples) |
|---|---|---|
| Arithmetic | `plus`, `minus`, `multiply`, `divide` | `opa_arith_plus`, `opa_arith_minus` [internal/compiler/wasm/wasm.go:82-85]() |
| Bitwise | `bits.or`, `bits.and`, `bits.xor` | `opa_bits_or`, `opa_bits_and` [internal/compiler/wasm/wasm.go:108-111]() |
| Aggregates | `count`, `sum`, `max`, `min`, `sort` | `opa_agg_count`, `opa_agg_sum` [internal/compiler/wasm/wasm.go:114-119]() |
| Arrays | `array.concat`, `array.slice`, `array.reverse` | `opa_array_concat`, `opa_array_slice` [internal/compiler/wasm/wasm.go:91-94]() |
| Sets | `and`, `or`, `intersection`, `union` | `opa_set_intersection`, `opa_set_union` [internal/compiler/wasm/wasm.go:96-99]() |
| Strings | `concat`, `lower`, `upper`, `trim`, `split` | `opa_strings_concat`, `opa_strings_lower` [internal/compiler/wasm/wasm.go:146-156]() |
| Regex | `regex.match`, `regex.is_valid` | `opa_regex_match`, `opa_regex_is_valid` [internal/compiler/wasm/wasm.go:164-165]() |
| JSON encoding | `json.marshal`, `json.unmarshal`, `json.is_valid` | `opa_json_marshal`, `opa_json_unmarshal` [internal/compiler/wasm/wasm.go:137-139]() |
| Base64 | `base64.encode`, `base64.decode` | `opa_base64_encode`, `opa_base64_decode` [internal/compiler/wasm/wasm.go:123-124]() |
| Object | `object.filter`, `object.get`, `object.keys` | `builtin_object_filter`, `builtin_object_get` [internal/compiler/wasm/wasm.go:140-142]() |
| Networking | `net.cidr_contains`, `net.cidr_intersects` | `opa_cidr_contains`, `opa_cidr_intersects` [internal/compiler/wasm/wasm.go:127-129]() |
| Comparison | `gt`, `lt`, `eq`, `neq` | `opa_cmp_gt`, `opa_cmp_lt` [internal/compiler/wasm/wasm.go:130-135]() |

Sources: [internal/compiler/wasm/wasm.go:81-179]()

---

## External Dispatch: `opa_builtin0` – `opa_builtin4`

Built-ins **not** in `builtinsFunctions` (e.g., `http.send`, `time.now_ns`, JWT operations, GraphQL, crypto) cannot run inside a sandboxed WASM module and must call back into the host. Five import symbols handle this, one per arity:

```
opa_builtin0   # 0 opa_value* arguments
opa_builtin1   # 1 opa_value* argument
opa_builtin2   # 2 opa_value* arguments
opa_builtin3   # 3 opa_value* arguments
opa_builtin4   # 4 opa_value* arguments
```

These are declared as imports in the WASM binary [internal/compiler/wasm/opa/opa.wasm:1-2]() and defined in the Go compiler backend at [internal/compiler/wasm/wasm.go:201-207]():

```go
var builtinDispatchers = [...]string{
	"opa_builtin0",
	"opa_builtin1",
	"opa_builtin2",
	"opa_builtin3",
	"opa_builtin4",
}
```

Each is a WASM import (`env` namespace). The host environment (e.g., the Go wasmtime SDK) provides concrete implementations. At runtime, WASM passes a numeric built-in ID (assigned during compilation) and the argument pointers; the host uses the ID to dispatch to the appropriate Go implementation.

**Dispatch flow diagram:**

```mermaid
flowchart TD
    RC["Rego built-in call\n(e.g. http.send, regex.match)"]
    RC --> CHK{"In builtinsFunctions?\n(wasm.go)"}
    CHK -->|"Yes"| DIRECT["emit direct WASM call\nto C symbol\n(e.g. opa_regex_match)"]
    CHK -->|"No"| EXT["register in externalFuncs\nassign numeric ID\n(externalFunc.ID)"]
    DIRECT --> NATIVE["opa.wasm\nC/C++ implementation"]
    EXT --> DISP["opa_builtin0..opa_builtin4\n(WASM import from host)"]
    DISP --> HOST["Host runtime\n(wasmtime-go SDK)"]
    HOST --> GO["Go built-in impl\n(topdown package)"]
```

Sources: [internal/compiler/wasm/wasm.go:81-207](), [internal/compiler/wasm/opa/opa.wasm:1-2]()

---

## C/C++ Source File Layout

The WASM runtime library lives in `wasm/src/`. Each file implements a logical group of built-ins.

**Mapping from C/C++ source files to built-in categories:**

```mermaid
flowchart LR
    subgraph "wasm/src/ C sources"
        A["arithmetic.c\nopa_arith_plus\nopa_arith_minus"]
        B["aggregates.c\nopa_agg_count\nopa_agg_sum"]
        C["array.c\nopa_array_concat\nopa_array_slice"]
        D["object.c\nbuiltin_object_filter\nbuiltin_object_get"]
        E["json.c\nopa_json_marshal\nopa_json_unmarshal"]
        F["value.c\nopa_value_get\nopa_value_compare"]
        G["strings.c\nopa_strings_lower\nopa_strings_concat"]
        H["encoding.c\nopa_base64_encode"]
        I["cidr.c\nopa_cidr_contains"]
        J["bits-builtins.c\nopa_bits_or\nopa_bits_and"]
        M["types.c\nopa_types_is_number"]
    end
    subgraph "wasm/src/ C++ sources"
        N["regex.cc\nopa_regex_match\nopa_regex_is_valid"]
    end
    subgraph "wasm/src/re2/"
        O["re2/\nRE2 C++ library"]
    end
    N --> O
```

Sources: [wasm/tests/test.c:3-23](), [wasm/src/value.c:1-7](), [wasm/src/json.c:1-8]()

---

## Selected C/C++ Implementation Details

### JSON (`wasm/src/json.c`)

Implements a custom JSON lexer (`opa_json_lex`) and parser that produces `opa_value*` trees.

Functions:
- `opa_json_lex_read` — Lexes the input buffer into tokens like `OPA_JSON_TOKEN_NUMBER` or `OPA_JSON_TOKEN_STRING` [wasm/src/json.c:258-308]().
- `opa_json_lex_init` — Initializes the lexer context with the input buffer and length [wasm/src/json.c:310-318]().
- `opa_json_lex_read_string` — Handles JSON string parsing including escape sequences [wasm/src/json.c:143-228]().

Sources: [wasm/src/json.c:1-320]()

### Value (`wasm/src/value.c` and `wasm/src/value.h`)

Provides the fundamental `opa_value` type system. Type constants from [wasm/src/value.h:12-20]():

```c
#define OPA_NULL      (1)
#define OPA_BOOLEAN   (2)
#define OPA_NUMBER    (3)
#define OPA_STRING    (4)
#define OPA_ARRAY     (5)
#define OPA_OBJECT    (6)
#define OPA_SET       (7)
```

Key functions used by all built-ins:
- `opa_value_type(opa_value*)` — returns the logical type, normalizing interned types [wasm/src/value.c:30-45]().
- `opa_value_get(opa_value*, opa_value*)` — performs lookup in arrays, objects, or sets [wasm/src/value.c:89-104]().
- `opa_value_iter(opa_value*, opa_value*)` — provides an iterator over collection keys [wasm/src/value.c:244-260]().
- `opa_value_length(opa_value*)` — returns the length/size of the value [wasm/src/value.c:283-298]().

Sources: [wasm/src/value.h:12-20](), [wasm/src/value.c:1-300]()

### Regex (`wasm/src/regex.cc`)

Implemented in C++ using the RE2 library. RE2 avoids catastrophic backtracking and is safe for untrusted patterns.

The `builtinsUsingRE2` array at [internal/compiler/wasm/wasm.go:183-189]() lists the functions that depend on RE2:

```go
var builtinsUsingRE2 = [...]string{
	"opa_regex_is_valid",
	"opa_regex_match",
	"opa_regex_match",
	"opa_regex_find_all_string_submatch",
	"opa_glob_match",
}
```

Sources: [internal/compiler/wasm/wasm.go:183-189]()

---

## Callgraph and Code Size Optimization

The callgraph is captured in `callgraph.csv` and embedded in the Go binary via `//go:embed`. It allows the compiler to strip unreachable code (like the heavy RE2 library) if no regex built-ins are used.

```go
// internal/compiler/wasm/opa/opa.go
//go:embed opa.wasm
var wasmBase []byte

//go:embed callgraph.csv
var callGraphCSV []byte
```

`CallGraphCSV()` at [internal/compiler/wasm/opa/opa.go:25-27]() returns the CSV data. Each line is `caller,callee` — for example:

```csv
opa_agg_count,opa_value_type
opa_agg_sum,mpd_qnew
opa_arith_plus,opa_number_to_bf
```

Sources: [internal/compiler/wasm/opa/opa.go:12-27](), [internal/compiler/wasm/opa/callgraph.csv:1-100]()

---

## Planner Integration

The IR Planner at [internal/planner/planner.go]() tracks external built-ins in the `externs` field:

```go
// internal/planner/planner.go:38
externs map[string]*ast.Builtin // built-in functions that are required in execution environment
```

When `Plan()` is called, it executes `planExterns()` to identify functions that must be provided by the host [internal/planner/planner.go:128-130](). `WithBuiltinDecls(decls)` at [internal/planner/planner.go:89-92]() allows the caller to specify which built-ins are already available in the environment (e.g., the native WASM ones).

**Planner → Compiler flow for built-ins:**

```mermaid
sequenceDiagram
    participant PL as "Planner\n(planner.go)"
    participant IR as "ir.Policy\n(ir.go)"
    participant WC as "wasm.Compiler\n(wasm.go)"
    participant WM as "opa.wasm\n(C functions)"
    participant HO as "Host\n(opa_builtinN)"

    PL->>IR: "emit CallStmt for built-in"
    PL->>IR: "planExterns() — add externs list"
    IR->>WC: "compile IR to WASM"
    WC->>WC: "check builtinsFunctions map"
    alt "found in builtinsFunctions"
        WC->>WM: "emit direct WASM call instruction"
    else "not found"
        WC->>WC: "assign external ID"
        WC->>HO: "emit opa_builtinN import call"
    end
```

Sources: [internal/planner/planner.go:32-50](), [internal/planner/planner.go:89-92](), [internal/planner/planner.go:117-132]()

---

# Page: WASM Integration

# WASM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/generate-extended-cases/exceptions.yaml](build/generate-extended-cases/exceptions.yaml)
- [build/generate-extended-cases/extended_cases.go](build/generate-extended-cases/extended_cases.go)
- [build/generate-extended-cases/extended_cases_test.go](build/generate-extended-cases/extended_cases_test.go)
- [build/generate-extended-cases/testdata/plus_sign_builtin_only.json](build/generate-extended-cases/testdata/plus_sign_builtin_only.json)
- [features/wasm/wasm.go](features/wasm/wasm.go)
- [internal/bundle/utils.go](internal/bundle/utils.go)
- [internal/rego/opa/options.go](internal/rego/opa/options.go)
- [internal/wasm/encoding/encoding_test.go](internal/wasm/encoding/encoding_test.go)
- [internal/wasm/encoding/reader.go](internal/wasm/encoding/reader.go)
- [internal/wasm/encoding/writer.go](internal/wasm/encoding/writer.go)
- [internal/wasm/instruction/control.go](internal/wasm/instruction/control.go)
- [internal/wasm/module/module.go](internal/wasm/module/module.go)
- [internal/wasm/sdk/examples/basic/main.go](internal/wasm/sdk/examples/basic/main.go)
- [internal/wasm/sdk/examples/loaders/main.go](internal/wasm/sdk/examples/loaders/main.go)
- [internal/wasm/sdk/internal/wasm/bindings.go](internal/wasm/sdk/internal/wasm/bindings.go)
- [internal/wasm/sdk/internal/wasm/pool.go](internal/wasm/sdk/internal/wasm/pool.go)
- [internal/wasm/sdk/internal/wasm/pool_test.go](internal/wasm/sdk/internal/wasm/pool_test.go)
- [internal/wasm/sdk/internal/wasm/vm.go](internal/wasm/sdk/internal/wasm/vm.go)
- [internal/wasm/sdk/opa/config.go](internal/wasm/sdk/opa/config.go)
- [internal/wasm/sdk/opa/opa.go](internal/wasm/sdk/opa/opa.go)
- [internal/wasm/sdk/opa/opa_bench_test.go](internal/wasm/sdk/opa/opa_bench_test.go)
- [internal/wasm/sdk/opa/opa_test.go](internal/wasm/sdk/opa/opa_test.go)
- [internal/wasm/sdk/test/e2e/exceptions.yaml](internal/wasm/sdk/test/e2e/exceptions.yaml)
- [internal/wasm/sdk/test/e2e/external_test.go](internal/wasm/sdk/test/e2e/external_test.go)
- [resolver/wasm/wasm.go](resolver/wasm/wasm.go)
- [v1/ast/fuzz_test.go](v1/ast/fuzz_test.go)
- [v1/debug/thread.go](v1/debug/thread.go)
- [v1/rego/example_test.go](v1/rego/example_test.go)
- [v1/rego/plugins.go](v1/rego/plugins.go)
- [v1/resolver/wasm/wasm.go](v1/resolver/wasm/wasm.go)
- [v1/test/cases/cases.go](v1/test/cases/cases.go)
- [v1/test/cases/testdata/testdata.go](v1/test/cases/testdata/testdata.go)

</details>



## Purpose and Scope

This page documents how WASM-compiled OPA policies are integrated and executed within the OPA Go runtime. It covers the `wasmtime-go` integration, the high-level SDK for WASM evaluation, the instance pooling mechanism for concurrency, and the host-side built-in function dispatching.

For the compilation pipeline from Rego to WASM IR, see [6.1](). For the C/C++ runtime internals, see [6.2](). For the implementation of specific built-in functions in WASM, see [6.3]().

---

## Architecture Overview

The WASM integration layer bridges OPA's Go environment with the WebAssembly modules produced by the OPA compiler. It uses the `wasmtime-go` library as the underlying engine to instantiate modules and manage linear memory.

**WASM Integration Stack**

```mermaid
graph TD
    subgraph "Go Host Space"
        SDK["internal/wasm/sdk/opa/opa.go (OPA struct)"]
        Pool["internal/wasm/sdk/internal/wasm/pool.go (Pool struct)"]
        VM["internal/wasm/sdk/internal/wasm/vm.go (VM struct)"]
        Dispatcher["internal/wasm/sdk/internal/wasm/bindings.go (builtinDispatcher)"]
    end

    subgraph "Wasmtime Runtime"
        Engine["wasmtime.Engine"]
        Store["wasmtime.Store"]
        Instance["wasmtime.Instance"]
    end

    subgraph "WASM Module Space"
        Policy["Compiled Rego Policy"]
        CRuntime["opa.wasm C Runtime"]
        Exports["opa_eval, opa_malloc, etc."]
    end

    SDK -->|Acquire| Pool
    Pool -->|Contains| VM
    VM -->|Wraps| Instance
    Instance -->|Calls| Exports
    Exports -->|Import Call| Dispatcher
    Dispatcher -->|Executes| GoBuiltins["OPA Go Built-ins"]
```

Sources: [internal/wasm/sdk/opa/opa.go:27-37](), [internal/wasm/sdk/internal/wasm/vm.go:30-66](), [internal/wasm/sdk/internal/wasm/pool.go:22-38](), [internal/wasm/sdk/internal/wasm/bindings.go:70-73]()

---

## The VM Wrapper

The `VM` struct in `internal/wasm/sdk/internal/wasm/vm.go` is the primary interface for interacting with a single WebAssembly instance. It encapsulates the `wasmtime` artifacts and maps Go functions to WASM exports.

### Key VM Components
- **`instance`**: The underlying `wasmtime.Instance` [internal/wasm/sdk/internal/wasm/vm.go:34]().
- **`memory`**: The linear memory shared between Go and WASM [internal/wasm/sdk/internal/wasm/vm.go:38]().
- **Function Mappings**: The struct contains Go field functions like `eval`, `malloc`, and `jsonParse` which are bound to the module's exported symbols during `newVM` [internal/wasm/sdk/internal/wasm/vm.go:137-180]().

### ABI Version Validation
During instantiation, the VM verifies the ABI version of the loaded module. OPA currently supports ABI version 1.1 and 1.3. If the module exports a different version, initialization fails [internal/wasm/sdk/internal/wasm/vm.go:118-124]().

Sources: [internal/wasm/sdk/internal/wasm/vm.go:30-66](), [internal/wasm/sdk/internal/wasm/vm.go:118-124]()

---

## Instance Pooling

Because WASM instances are not thread-safe and instantiation can be expensive, OPA implements a `Pool` to manage a collection of `VM` instances.

**Pool Lifecycle and Data Flow**

```mermaid
sequenceDiagram
    participant App as Application
    participant SDK as opa.OPA
    participant P as wasm.Pool
    participant V as wasm.VM

    App->>SDK: Eval(ctx, opts)
    SDK->>P: Acquire(ctx, metrics)
    P->>P: Check available channel
    alt No VM available
        P->>V: newVM(policy, data)
    else VM available
        P->>V: Get from vms slice
    end
    P-->>SDK: return VM
    SDK->>V: Eval(ctx, entrypoint, input, ...)
    V-->>SDK: return result bytes
    SDK->>P: Release(VM, metrics)
    P-->>App: return Result
```

### Pool Management Functions
- **`Acquire`**: Retrieves an available VM or creates a new one if the pool has not reached its capacity [internal/wasm/sdk/internal/wasm/pool.go:84-129]().
- **`Release`**: Returns a VM to the pool and signals availability via the `available` channel [internal/wasm/sdk/internal/wasm/pool.go:132-159]().
- **`SetPolicyData`**: Atomically updates the policy and data for all VMs in the pool. It uses a `dataMtx` to ensure thread-safe updates [internal/wasm/sdk/internal/wasm/pool.go:166-215]().

Sources: [internal/wasm/sdk/internal/wasm/pool.go:41-59](), [internal/wasm/sdk/internal/wasm/pool.go:84-129](), [internal/wasm/sdk/internal/wasm/pool.go:166-215]()

---

## Host Built-in Dispatcher

WASM modules often need to call back into the Go host for complex built-in functions (e.g., `http.send` or `crypto` operations). This is handled by the `builtinDispatcher`.

### Dispatcher Mechanism
1. **Import Binding**: The `opaFunctions` function binds WASM imports like `opa_builtin1` to the `dispatcher.Call` method [internal/wasm/sdk/internal/wasm/bindings.go:29-41]().
2. **Context Bridging**: The `Reset` method prepares a `topdown.BuiltinContext`, including metrics, seed, and time, which is used during the subsequent evaluation [internal/wasm/sdk/internal/wasm/bindings.go:84-116]().
3. **Execution**: When WASM calls a built-in, `Call` converts WASM memory pointers to OPA `ast.Term` objects, executes the Go implementation, and writes the result back into WASM memory [internal/wasm/sdk/internal/wasm/bindings.go:118-207]().

**Dispatcher Bridge Logic**
```mermaid
flowchart LR
    WASM["WASM Module"] -- "opa_builtin1(id, ctx, arg)" --> Dispatcher["builtinDispatcher.Call"]
    Dispatcher -- "fromWasmValue" --> Args["ast.Term Arguments"]
    Args -- "Lookup Builtin ID" --> Registry["topdown.Builtins"]
    Registry -- "Execute Go Code" --> Result["ast.Term Result"]
    Result -- "toWasmValue" --> WASM_Mem["WASM Linear Memory"]
    WASM_Mem -- "return pointer" --> WASM
```

Sources: [internal/wasm/sdk/internal/wasm/bindings.go:29-44](), [internal/wasm/sdk/internal/wasm/bindings.go:118-207](), [internal/wasm/sdk/internal/wasm/bindings.go:84-116]()

---

## SDK Usage and Examples

The `opa` package provides a high-level SDK for users to integrate WASM policies without managing the underlying VM pool directly.

### Initialization and Evaluation
Users create an `OPA` instance, configure it with policy bytes and data, and call `Init()` to prepare the pool [internal/wasm/sdk/opa/opa.go:49-78]().

```go
// Example flow based on internal/wasm/sdk/opa/opa_test.go
instance := opa.New().WithPolicyBytes(wasmBytes).WithDataJSON(data)
instance, err := instance.Init()
result, err := instance.Eval(ctx, opa.EvalOpts{Input: &myInput})
```

### Incremental Updates
The SDK supports updating data at specific paths without reloading the entire policy:
- **`SetDataPath`**: Updates a value at a specific path in the WASM memory [internal/wasm/sdk/opa/opa.go:102-104]().
- **`RemoveDataPath`**: Removes a value at a specific path [internal/wasm/sdk/opa/opa.go:109-111]().

Sources: [internal/wasm/sdk/opa/opa.go:49-78](), [internal/wasm/sdk/opa/opa.go:102-111](), [internal/wasm/sdk/opa/opa_test.go:29-112]()

---

## WASM Resolver in Plugin System

In the OPA plugin architecture, the WASM resolver allows OPA to use WASM modules for specific entrypoints while maintaining the standard `resolver.Resolver` interface.

The `Resolver` (implemented in `v1/resolver/wasm/wasm.go`) wraps the WASM evaluation logic, allowing it to be used as a drop-in replacement for the standard Rego interpreter for specific queries [resolver/wasm/wasm.go:14-23]().

Sources: [resolver/wasm/wasm.go:14-23](), [v1/resolver/wasm/wasm.go:11-12]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/discovery/discovery.go](plugins/discovery/discovery.go)
- [plugins/logs/plugin.go](plugins/logs/plugin.go)
- [plugins/plugins.go](plugins/plugins.go)
- [plugins/plugins_test.go](plugins/plugins_test.go)
- [plugins/rest/rest.go](plugins/rest/rest.go)
- [plugins/status/metrics.go](plugins/status/metrics.go)
- [plugins/status/plugin.go](plugins/status/plugin.go)
- [v1/config/config.go](v1/config/config.go)
- [v1/plugins/plugins.go](v1/plugins/plugins.go)
- [v1/plugins/plugins_test.go](v1/plugins/plugins_test.go)
- [v1/runtime/runtime.go](v1/runtime/runtime.go)
- [v1/runtime/runtime_test.go](v1/runtime/runtime_test.go)
- [v1/server/server.go](v1/server/server.go)
- [v1/server/server_test.go](v1/server/server_test.go)
- [v1/test/e2e/h2c/h2c_test.go](v1/test/e2e/h2c/h2c_test.go)
- [v1/test/e2e/metrics/metrics_test.go](v1/test/e2e/metrics/metrics_test.go)
- [v1/util/read_gzip_body.go](v1/util/read_gzip_body.go)
- [v1/util/read_gzip_body_test.go](v1/util/read_gzip_body_test.go)

</details>



This page provides an overview of OPA's plugin architecture: the core interfaces, the `Manager`, plugin lifecycle, plugin states, and the built-in plugin implementations. For details on specific plugins, see the child pages: [Plugin Architecture](#7.1), [Decision Logs Plugin](#7.2), [Status Plugin](#7.3), [Bundle Plugin](#7.4), and [Discovery Plugin](#7.5). For how plugins are initialized at runtime, see [Runtime System](#4.2).

---

## Purpose

The plugin system gives OPA a structured extension point. Both OPA's own internal subsystems (bundle downloading, decision logging, status reporting, discovery) and user-defined components are managed as plugins. The `Manager` acts as the central coordinator: it holds shared resources (storage, compiler, configuration), manages plugin lifecycle, and routes status updates.

---

## Core Concepts

The plugin system is defined in [plugins/plugins.go](), which re-exports types from the canonical implementation in `v1/plugins`.

### Key Interfaces and Types

| Type | Role |
|------|------|
| `Factory` | Defines the interface OPA uses to instantiate a plugin from configuration. [v1/plugins/plugins.go:88-91]() |
| `Plugin` | Defines the lifecycle interface for starting, stopping, and reconfiguring plugins. [v1/plugins/plugins.go:105-109]() |
| `Triggerable` | Optional interface for plugins that support manual trigger signals (e.g., forced bundle download). [v1/plugins/plugins.go:112-114]() |
| `Manager` | Implements lifecycle management and gives plugins access to engine-wide components like storage. [v1/plugins/plugins.go:191-224]() |
| `State` | Enum representing a plugin's current health state (OK, Error, Warning, etc.). [v1/plugins/plugins.go:126-145]() |
| `Status` | Carries a `State` value plus an optional human-readable message. [v1/plugins/plugins.go:169-172]() |
| `TriggerMode` | Controls whether plugin activity (like log uploads) is periodic, immediate, or manual. [v1/plugins/plugins.go:149-163]() |

Sources: [plugins/plugins.go:26-141](), [v1/plugins/plugins.go:88-163]()

---

### Plugin States

Plugins report their current condition via `State`. The `Manager` aggregates these for the status plugin to expose.

| Constant | Meaning |
|----------|---------|
| `StateNotReady` | Indicates the plugin is not in an error state but isn't ready for operation (initialization time). [v1/plugins/plugins.go:132-132]() |
| `StateOK` | Signifies that the plugin is operating normally. [v1/plugins/plugins.go:135-135]() |
| `StateErr` | Indicates the plugin is in an error state and is not functional. [v1/plugins/plugins.go:139-139]() |
| `StateWarn` | Indicates the plugin is operating but in a degraded or noteworthy state. [v1/plugins/plugins.go:144-144]() |

Sources: [plugins/plugins.go:96-113](), [v1/plugins/plugins.go:128-145]()

---

### Trigger Modes

| Constant | Behavior |
|----------|----------|
| `TriggerPeriodic` | Represents periodic polling mechanism. [v1/plugins/plugins.go:157-157]() |
| `TriggerImmediate` | Represents uploading/processing chunks when ready, flushed by periodic polling. [v1/plugins/plugins.go:153-154]() |
| `TriggerManual` | Represents manual triggering mechanism. [v1/plugins/plugins.go:160-160]() |
| `DefaultTriggerMode` | Set to `periodic` by default. [v1/plugins/plugins.go:163-163]() |

Sources: [plugins/plugins.go:116-131](), [v1/plugins/plugins.go:149-163]()

---

## Factory and Plugin Interfaces

**Plugin Registration and Instantiation Flow**

```mermaid
sequenceDiagram
    participant "v1/runtime" as "v1/runtime"
    participant "Manager" as "v1/plugins.Manager"
    participant "Factory" as "v1/plugins.Factory"
    participant "Plugin" as "v1/plugins.Plugin"

    "v1/runtime"->>+"Manager": "New(raw, id, store, opts...)"
    "Manager"-->>-"v1/runtime": "*Manager"
    "v1/runtime"->>+"Manager": "RegisterPlugin(name, factory)"
    Note over "v1/runtime", "Manager": via runtime.RegisterPlugin [v1/runtime/runtime.go:92-96]
    "Manager"->>+"Factory": "Validate(manager, config_bytes)"
    "Factory"-->>-"Manager": "parsed_config, error"
    "Manager"->>+"Factory": "New(manager, parsed_config)"
    "Factory"-->>-"Manager": "Plugin instance"
    "Manager"->>+"Plugin": "Start(ctx)"
    "Plugin"-->>-"Manager": "error"
```

Sources: [plugins/plugins.go:26-88](), [v1/plugins/plugins.go:88-109](), [v1/runtime/runtime.go:92-96]()

The `Factory` interface is invoked in two steps:

1. **`Validate(manager *Manager, config []byte) (any, error)`** — Deserializes and validates the raw config section. Returns a typed config object. [v1/plugins/plugins.go:89-89]()
2. **`New(manager *Manager, config any) Plugin`** — Constructs the plugin from the validated config object. [v1/plugins/plugins.go:90-90]()

The `Plugin` interface requires:

- **`Start(ctx context.Context) error`** — Called once at startup to spawn goroutines or perform initialization. [v1/plugins/plugins.go:106-106]()
- **`Stop(ctx context.Context)`** — Called during graceful shutdown. [v1/plugins/plugins.go:107-107]()
- **`Reconfigure(ctx context.Context, config any)`** — Called when discovery delivers new configuration. [v1/plugins/plugins.go:108-108]()

---

## Manager

The `Manager` is the central hub of the plugin system. It is created via `New(raw []byte, id string, store storage.Store, opts ...func(*Manager))` in [v1/plugins/plugins.go:344-365]().

**Manager responsibilities:**

- Holds a reference to the storage layer (`storage.Store`) and the shared `ast.Compiler`. [v1/plugins/plugins.go:192-198]()
- Owns the map of registered `Factory` and live `Plugin` instances. [v1/plugins/plugins.go:211-212]()
- Propagates `Status` updates from plugins to `StatusListener` callbacks. [v1/plugins/plugins.go:187-187]()
- Provides shared logger, Prometheus registerer, and OpenTelemetry tracer to plugins. [v1/plugins/plugins.go:203-207]()
- Manages `TriggerMode` per plugin. [v1/plugins/plugins.go:213-213]()
- Stores runtime information for `opa.runtime()` built-in calls via the `Info` field. [v1/plugins/plugins.go:195-195]()

**Manager option functions** (defined in [v1/plugins/plugins.go:231-342]()):

| Option Function | Effect |
|-----------------|--------|
| `Info(term)` | Sets `opa.runtime()` data. [v1/plugins/plugins.go:231-233]() |
| `InitBundles(bundles)` | Provides initial bundles at startup. [v1/plugins/plugins.go:238-240]() |
| `InitFiles(result)` | Provides initial data/policy files. [v1/plugins/plugins.go:245-247]() |
| `MaxErrors(n)` | Sets compiler error limit. [v1/plugins/plugins.go:252-254]() |
| `GracefulShutdownPeriod(n)` | Sets shutdown timeout. [v1/plugins/plugins.go:259-261]() |
| `Logger(logger)` | Sets structured logger. [v1/plugins/plugins.go:266-268]() |
| `ConsoleLogger(logger)` | Sets console logger for plugins. [v1/plugins/plugins.go:273-275]() |
| `EnablePrintStatements(bool)` | Enables `print()` in policies. [v1/plugins/plugins.go:280-282]() |
| `PrintHook(hook)` | Sets print statement hook. [v1/plugins/plugins.go:287-289]() |
| `WithRouter(mux)` | Injects HTTP router. [v1/plugins/plugins.go:294-296]() |
| `WithPrometheusRegister(reg)` | Sets Prometheus registerer. [v1/plugins/plugins.go:301-303]() |
| `WithTracerProvider(tp)` | Sets OpenTelemetry tracer provider. [v1/plugins/plugins.go:308-310]() |
| `WithParserOptions(opts)` | Sets Rego parser options. [v1/plugins/plugins.go:315-317]() |
| `WithHooks(hooks)` | Injects lifecycle hooks. [v1/plugins/plugins.go:333-335]() |

Sources: [plugins/plugins.go:139-281](), [v1/plugins/plugins.go:191-342]()

---

## Built-in Plugin Implementations

OPA ships with several built-in plugins. Each lives in its own sub-package and delegates to the `v1/plugins/` implementation.

**Built-in Plugin Overview**

```mermaid
graph TD
    Manager["v1/plugins.Manager\n(v1/plugins/plugins.go)"]

    Manager --> DecisionLogs["DecisionLogs Plugin\n(plugins/logs/plugin.go)"]
    Manager --> Status["Status Plugin\n(plugins/status/plugin.go)"]
    Manager --> Bundle["Bundle Plugin\n(v1/plugins/bundle/)"]
    Manager --> Discovery["Discovery Plugin\n(plugins/discovery/discovery.go)"]

    DecisionLogs --> LogsConfig["v1/plugins/logs.Config\n(logs.Config)"]
    DecisionLogs --> EventV1["v1/plugins/logs.EventV1\n(logs.EventV1)"]
    DecisionLogs --> LogsLogger["v1/plugins/logs.Logger\n(logs.Logger)"]

    Status --> StatusConfig["v1/plugins/status.Config\n(status.Config)"]
    Status --> UpdateRequestV1["v1/plugins/status.UpdateRequestV1\n(status.UpdateRequestV1)"]
    Status --> StatusLogger["v1/plugins/status.Logger\n(status.Logger)"]
    Status --> PrometheusConfig["v1/plugins/status.PrometheusConfig\n(status.PrometheusConfig)"]

    Discovery --> DiscoveryConfig["v1/plugins/discovery.Config\n(discovery.Config)"]
    Discovery --> DiscoveryFactories["v1/plugins/discovery.Factories\n(discovery.Factories)"]
```

Sources: [plugins/logs/plugin.go](), [plugins/status/plugin.go](), [plugins/discovery/discovery.go](), [plugins/status/metrics.go]()

---

### Decision Logs Plugin (`plugins/logs`)

Registered under the name stored in `logs.Name`. Buffers and uploads decision log events to a configured service.

| Symbol | Purpose |
|--------|---------|
| `Logger` | Interface for decision logging plugins. [plugins/logs/plugin.go:14-14]() |
| `EventV1` | Represents a single decision log event. [plugins/logs/plugin.go:20-20]() |
| `BundleInfoV1` | Describes a bundle associated with an event. [plugins/logs/plugin.go:23-23]() |
| `RequestContext` / `HTTPRequestContext` | Context carried in an event. [plugins/logs/plugin.go:25-27]() |
| `Config` / `ReportingConfig` | Plugin and reporting behavior configuration. [plugins/logs/plugin.go:30-37]() |
| `Plugin` | Implements decision log buffering and uploading. [plugins/logs/plugin.go:40-40]() |
| `New(parsedConfig, manager)` | Returns a new Plugin with the given config. [plugins/logs/plugin.go:55-57]() |
| `Lookup(manager)` | Returns the decision logs plugin registered with the manager. [plugins/logs/plugin.go:63-65]() |
| `ParseConfig(config, services, pluginList)` | Validates and parses raw config bytes. [plugins/logs/plugin.go:42-44]() |

Sources: [plugins/logs/plugin.go]()

---

### Status Plugin (`plugins/status`)

Registered under `status.Name`. Reports plugin and bundle health to external HTTP endpoints or Prometheus.

| Symbol | Purpose |
|--------|---------|
| `Logger` | Interface for status plugins. [plugins/status/plugin.go:14-14]() |
| `UpdateRequestV1` | Payload sent to remote HTTP endpoints. [plugins/status/plugin.go:18-18]() |
| `Config` | Plugin configuration. [plugins/status/plugin.go:24-24]() |
| `PrometheusConfig` / `Collectors` | Prometheus settings and collectors. [plugins/status/metrics.go:7-9]() |
| `Plugin` | Implements status reporting. [plugins/status/plugin.go:21-21]() |
| `New(parsedConfig, manager)` | Constructs the plugin instance. [plugins/status/plugin.go:43-45]() |
| `Lookup(manager)` | Retrieves the registered instance. [plugins/status/plugin.go:51-53]() |
| `ParseConfig(config, services, pluginsList)` | Validates and injects defaults. [plugins/status/plugin.go:30-32]() |

Sources: [plugins/status/plugin.go](), [plugins/status/metrics.go]()

---

### Discovery Plugin (`plugins/discovery`)

Registered under `discovery.Name`. Periodically downloads a discovery bundle and reconfigures OPA based on its contents.

| Symbol | Purpose |
|--------|---------|
| `Discovery` | Implements configuration discovery. [plugins/discovery/discovery.go:23-23]() |
| `New(manager, opts...)` | Returns a new discovery plugin. [plugins/discovery/discovery.go:45-47]() |
| `Lookup(manager)` | Retrieves the discovery plugin from the manager. [plugins/discovery/discovery.go:49-52]() |
| `Factories(fs)` | Option func: sets factory functions for custom plugins. [plugins/discovery/discovery.go:27-29]() |
| `Metrics(m)` | Option func: provides a metrics provider. [plugins/discovery/discovery.go:32-34]() |
| `Hooks(hs)` | Option func: injects lifecycle hooks. [plugins/discovery/discovery.go:36-38]() |
| `BootConfig(bootConfig)` | Option func: sets initial boot configuration. [plugins/discovery/discovery.go:40-42]() |

Sources: [plugins/discovery/discovery.go]()

---

## Plugin Lifecycle

**Full Plugin Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> "StateNotReady": "Factory.New() called"
    "StateNotReady" --> "StateOK": "Plugin.Start() succeeds"
    "StateNotReady" --> "StateErr": "Plugin.Start() fails"
    "StateOK" --> "StateErr": "Operational error"
    "StateOK" --> "StateWarn": "Degraded condition"
    "StateWarn" --> "StateOK": "Condition resolved"
    "StateErr" --> "StateOK": "Error resolved"
    "StateOK" --> "StateOK": "Plugin.Reconfigure() on new config"
    "StateOK" --> [*]: "Plugin.Stop() called"
```

Sources: [plugins/plugins.go:75-113](), [v1/plugins/plugins.go:128-145]()

1. **Validate** — `Factory.Validate()` parses and validates the raw config section from the OPA config file. [v1/plugins/plugins.go:89-89]()
2. **New** — `Factory.New()` constructs the plugin object. [v1/plugins/plugins.go:90-90]()
3. **Start** — `Manager` calls `Plugin.Start(ctx)` for each registered plugin on OPA startup. [v1/plugins/plugins.go:106-106]()
4. **Reconfigure** — When discovery delivers new config, `Manager` calls `Factory.Validate()` then `Plugin.Reconfigure(ctx, config)`. [v1/plugins/plugins.go:108-108]()
5. **Stop** — `Manager` calls `Plugin.Stop(ctx)` on graceful shutdown. [v1/plugins/plugins.go:107-107]()

---

## Compiler and WASM Resolver Context Helpers

The plugin package provides helpers that allow bundle activation to pass a pre-compiled `ast.Compiler` or WASM resolvers through a `storage.Context`, avoiding redundant compilation:

- `SetCompilerOnContext(context, compiler)` / `GetCompilerOnContext(context)` — Attach or retrieve a compiled `ast.Compiler` on a storage context. [plugins/plugins.go:147-154]()
- `SetWasmResolversOnContext(context, rs)` — Attach pre-initialized `wasm.Resolver` instances on a storage context. [plugins/plugins.go:160-162]()

Sources: [plugins/plugins.go:144-162]()

---

## Package Structure Summary

```mermaid
graph LR
    plugins["plugins/\nplugins.go"]
    v1plugins["v1/plugins/\nplugins.go"]
    logs["plugins/logs/\nplugin.go"]
    status["plugins/status/\nplugin.go"]
    discovery["plugins/discovery/\ndiscovery.go"]

    plugins -- "re-exports via alias" --> v1plugins
    logs -- "re-exports via alias" --> v1plugins
    status -- "re-exports via alias" --> v1plugins
    discovery -- "re-exports via alias" --> v1plugins
```

All types in `plugins/` are type aliases or thin wrappers delegating to their counterparts in `v1/plugins/`. This ensures backward-compatible import paths while keeping the canonical implementation in the versioned `v1/` tree.

Sources: [plugins/plugins.go:23-24](), [plugins/logs/plugin.go:9-10](), [plugins/status/plugin.go:9-10](), [plugins/discovery/discovery.go:9-12]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/discovery/discovery.go](plugins/discovery/discovery.go)
- [plugins/logs/plugin.go](plugins/logs/plugin.go)
- [plugins/plugins.go](plugins/plugins.go)
- [plugins/plugins_test.go](plugins/plugins_test.go)
- [plugins/rest/rest.go](plugins/rest/rest.go)
- [plugins/status/metrics.go](plugins/status/metrics.go)
- [plugins/status/plugin.go](plugins/status/plugin.go)
- [v1/config/config.go](v1/config/config.go)
- [v1/plugins/plugins.go](v1/plugins/plugins.go)
- [v1/plugins/plugins_test.go](v1/plugins/plugins_test.go)
- [v1/runtime/runtime.go](v1/runtime/runtime.go)
- [v1/runtime/runtime_test.go](v1/runtime/runtime_test.go)
- [v1/server/server.go](v1/server/server.go)
- [v1/server/server_test.go](v1/server/server_test.go)
- [v1/test/e2e/h2c/h2c_test.go](v1/test/e2e/h2c/h2c_test.go)
- [v1/test/e2e/metrics/metrics_test.go](v1/test/e2e/metrics/metrics_test.go)
- [v1/util/read_gzip_body.go](v1/util/read_gzip_body.go)
- [v1/util/read_gzip_body_test.go](v1/util/read_gzip_body_test.go)

</details>



This page documents OPA's plugin framework: the core interfaces, the `Manager`, plugin lifecycle methods, and how to register custom plugins. It covers the abstractions in `plugins/plugins.go` and `v1/runtime/runtime.go`.

For documentation on individual built-in plugin implementations, see:
- Decision Logs: [7.2]()
- Status Plugin: [7.3]()
- Bundle Plugin: [7.4]()
- Discovery Plugin: [7.5]()

For how the runtime initializes and manages plugins, see [4.2]().

---

## Overview

OPA's plugin system provides a uniform mechanism to extend OPA with custom behaviors for bundle downloading, decision logging, status reporting, and configuration discovery. All plugins are registered against a named key in the OPA configuration file and are managed through a central `Manager` that provides shared access to the policy engine's internals.

**Plugin Architecture Diagram**

```mermaid
graph TD
    subgraph "Code Entity Space"
        REG["runtime.RegisterPlugin(name, Factory)"]
        MGR["plugins.Manager"]
        PLG["Plugin (Interface)"]
        STR["storage.Store"]
        CMP["ast.Compiler"]
        LOG["logging.Logger"]
    end

    subgraph "Natural Language Space"
        Init["Plugin Registration"]
        Coord["Central Coordinator"]
        Lifecycle["Lifecycle Methods"]
        Engine["Engine Components"]
    end

    Init --> REG
    Coord --> MGR
    Lifecycle --> PLG
    Engine --> STR
    Engine --> CMP
    Engine --> LOG

    REG --> MGR
    MGR --> PLG
    MGR --> STR
    MGR --> CMP
    MGR --> LOG
    PLG -- "implements" --> S1["Start()"]
    PLG -- "implements" --> S2["Stop()"]
    PLG -- "implements" --> S3["Reconfigure()"]
```

Sources: [plugins/plugins.go:26-141](), [v1/runtime/runtime.go:88-96]()

---

## Core Interfaces

### `Plugin`

Defined as a type alias for `v1.Plugin` in [plugins/plugins.go:87](). The implementation resides in [v1/plugins/plugins.go:105-109]().

Every plugin must implement three lifecycle methods:

| Method | Signature | Called When |
|--------|-----------|-------------|
| `Start` | `Start(ctx context.Context) error` | OPA starts or a new plugin is created via discovery |
| `Stop` | `Stop(ctx context.Context)` | OPA shuts down |
| `Reconfigure` | `Reconfigure(ctx context.Context, config interface{})` | OPA receives new configuration via discovery |

### `Factory`

Defined as a type alias for `v1.Factory` in [plugins/plugins.go:73](). The implementation resides in [v1/plugins/plugins.go:88-91]().

Factories are responsible for parsing configuration and constructing plugin instances. OPA calls a factory in two steps:

| Method | Signature | Role |
|--------|-----------|------|
| `Validate` | `Validate(manager *Manager, config []byte) (interface{}, error)` | Deserialize and validate config; return a parsed config object |
| `New` | `New(manager *Manager, config interface{}) Plugin` | Construct and return the plugin instance |

The `Validate` step is also called on every subsequent reconfiguration before `Reconfigure` is invoked on the plugin itself [v1/plugins/plugins.go:41-91]().

### `Triggerable`

Defined as a type alias for `v1.Triggerable` in [plugins/plugins.go:90]().

Plugins that support manual triggering (e.g., force an immediate bundle download or log flush) implement `Triggerable` [v1/plugins/plugins.go:112-114](). This enables operators or tests to trigger plugin actions outside of their normal scheduling.

---

## Plugin Manager

`Manager` (type alias for `v1.Manager`, [plugins/plugins.go:141]()) is the central coordinator of all plugins. It exposes shared engine resources to every plugin and manages their lifecycle.

**What the Manager provides to plugins:**

| Resource | Access Method |
|----------|---------------|
| Policy storage | `manager.Store` [v1/plugins/plugins.go:192]() |
| Compiled policy | via `SetCompilerOnContext` / `GetCompilerOnContext` [plugins/plugins.go:147-154]() |
| Logger | `manager.Logger()` [v1/plugins/plugins.go:210]() |
| Runtime info (for `opa.runtime()`) | `manager.Info` [v1/plugins/plugins.go:195]() |

### Creating a Manager

The `Manager` is typically initialized by the runtime using parameters from the configuration. It handles the instantiation of all registered plugins that have a corresponding configuration entry [v1/plugins/plugins.go:41-58]().

**Manager Functional Options**

| Option Function | File Reference | Effect |
|-----------------|----------------|--------|
| `Info(term)` | [plugins/plugins.go:171]() | Sets runtime info returned by `opa.runtime()` built-in |
| `InitBundles(b)` | [plugins/plugins.go:176]() | Provides initial bundle set at startup |
| `InitFiles(f)` | [plugins/plugins.go:181]() | Provides initial data/policy files at startup |
| `MaxErrors(n)` | [plugins/plugins.go:185]() | Sets maximum compiler errors |

Sources: [plugins/plugins.go:169-281](), [v1/plugins/plugins.go:191-205]()

---

## Plugin Lifecycle

**Plugin Lifecycle Flow**

```mermaid
sequenceDiagram
    participant R as "v1/runtime.Runtime"
    participant M as "v1/plugins.Manager"
    participant F as "v1/plugins.Factory"
    participant P as "v1/plugins.Plugin"

    R->>M: "New Manager"
    M->>F: "Validate(manager, configBytes)"
    F-->>M: "parsedConfig"
    M->>F: "New(manager, parsedConfig)"
    F-->>M: "Plugin instance"
    M->>P: "Start(ctx)"
    P-->>M: "UpdatePluginStatus(StateOK)"
    Note over M,P: "Normal operation..."
    R->>M: "Reconfigure(ctx, newConfig)"
    M->>F: "Validate(manager, newConfigBytes)"
    F-->>M: "newParsedConfig"
    M->>P: "Reconfigure(ctx, newParsedConfig)"
    R->>M: "Stop(ctx)"
    M->>P: "Stop(ctx)"
```

Sources: [v1/plugins/plugins.go:88-109](), [v1/runtime/runtime.go:88-105]()

---

## Plugin States and Status

Plugins communicate their health to the Manager via `Manager.UpdatePluginStatus`. The `Status` type ([plugins/plugins.go:169]()) carries a `State` and an optional message.

### States

| Constant | Value | Meaning |
|----------|-------|---------|
| `StateNotReady` | `"NOT_READY"` | Initializing; not yet ready for normal operation [v1/plugins/plugins.go:132]() |
| `StateOK` | `"OK"` | Operating normally [v1/plugins/plugins.go:133]() |
| `StateErr` | `"ERROR"` | In an error state; not functional [v1/plugins/plugins.go:137]() |
| `StateWarn` | `"WARN"` | Operating but degraded [v1/plugins/plugins.go:144]() |

### `StatusListener`

Callers can register a `StatusListener` (type alias for `v1.StatusListener`, [plugins/plugins.go:137]()) with the manager to receive notifications whenever any plugin's status changes. This is used by the server to report health [v1/server/server_test.go:99-111]().

---

## Trigger Modes

Plugins that perform periodic work (e.g., bundle polling, log uploading) support configurable `TriggerMode` values [v1/plugins/plugins.go:147-163]().

| Constant | Behavior |
|----------|----------|
| `TriggerPeriodic` | Plugin activates on a periodic timer |
| `TriggerImmediate` | Plugin flushes immediately when data is ready |
| `TriggerManual` | Plugin only activates when explicitly triggered |

`ValidateAndInjectDefaultsForTriggerMode` ([plugins/plugins.go:165]()) is used to sanitize these configurations.

---

## Registering Custom Plugins

Custom plugins are registered before OPA starts via `runtime.RegisterPlugin`.

```go
runtime.RegisterPlugin(name string, factory plugins.Factory)
```

Defined at [v1/runtime/runtime.go:92-96]().

**Registration and Configuration Flow**

```mermaid
flowchart TD
    subgraph "Registration Phase"
        REG["runtime.RegisterPlugin"]
        MAP["registeredPlugins map"]
    end

    subgraph "Initialization Phase"
        CONF["OPA Config File"]
        MGR["plugins.Manager"]
        VAL["Factory.Validate"]
        NEW["Factory.New"]
    end

    REG -->|adds to| MAP
    MAP -->|read by| MGR
    CONF -->|keys match| MGR
    MGR --> VAL
    VAL --> NEW
    NEW -->|creates| P["Plugin Instance"]
```

The `name` must match a key under `plugins:` in the OPA configuration. If no configuration entry exists for the name, the factory is not invoked [plugins/plugins.go:28-43]().

Sources: [v1/runtime/runtime.go:88-96](), [plugins/plugins.go:26-73]()

---

## Context Helpers

The `plugins` package provides helpers for attaching shared objects to a `storage.Context`, used during policy and bundle commit transactions.

| Function | Purpose |
|----------|---------|
| `SetCompilerOnContext` | Attach a pre-built `*ast.Compiler` to a context [plugins/plugins.go:147]() |
| `GetCompilerOnContext` | Retrieve an `*ast.Compiler` from a context [plugins/plugins.go:152]() |
| `SetWasmResolversOnContext` | Attach pre-initialized Wasm resolvers to a context [plugins/plugins.go:161]() |

---

## Built-in Plugin Lookup Pattern

Each built-in plugin exposes a typed `Lookup` function that retrieves the plugin instance from the Manager by its registered name.

| Plugin | Package | Lookup Function | Registered Name |
|--------|---------|-----------------|-----------------|
| Decision Logs | `plugins/logs` | `logs.Lookup(manager)` [plugins/logs/plugin.go:63]() | `logs.Name` |
| Status | `plugins/status` | `status.Lookup(manager)` [plugins/status/plugin.go:51]() | `status.Name` |
| Discovery | `plugins/discovery` | `discovery.Lookup(manager)` [plugins/discovery/discovery.go:49]() | `discovery.Name` |

Sources: [plugins/logs/plugin.go:60-65](), [plugins/status/plugin.go:48-53](), [plugins/discovery/discovery.go:15-52]()

---

# Page: Decision Logs Plugin

# Decision Logs Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/discovery/discovery.go](plugins/discovery/discovery.go)
- [plugins/logs/plugin.go](plugins/logs/plugin.go)
- [plugins/plugins.go](plugins/plugins.go)
- [plugins/plugins_test.go](plugins/plugins_test.go)
- [plugins/rest/rest.go](plugins/rest/rest.go)
- [plugins/status/metrics.go](plugins/status/metrics.go)
- [plugins/status/plugin.go](plugins/status/plugin.go)
- [v1/plugins/bundle/config_test.go](v1/plugins/bundle/config_test.go)
- [v1/plugins/logs/README.md](v1/plugins/logs/README.md)
- [v1/plugins/logs/buffer.go](v1/plugins/logs/buffer.go)
- [v1/plugins/logs/encoder.go](v1/plugins/logs/encoder.go)
- [v1/plugins/logs/encoder_test.go](v1/plugins/logs/encoder_test.go)
- [v1/plugins/logs/eventBuffer.go](v1/plugins/logs/eventBuffer.go)
- [v1/plugins/logs/eventBuffer_test.go](v1/plugins/logs/eventBuffer_test.go)
- [v1/plugins/logs/plugin.go](v1/plugins/logs/plugin.go)
- [v1/plugins/logs/plugin_test.go](v1/plugins/logs/plugin_test.go)
- [v1/plugins/logs/sizeBuffer.go](v1/plugins/logs/sizeBuffer.go)
- [v1/plugins/logs/sizeBuffer_test.go](v1/plugins/logs/sizeBuffer_test.go)
- [v1/server/buffer.go](v1/server/buffer.go)

</details>



This page documents the decision logs plugin (`plugins/logs`), which captures policy evaluation events, buffers them, and uploads them to a configured remote service. For information about the general plugin lifecycle and the `Manager` that hosts plugins, see [Plugin Architecture](#7.1).

---

## Overview

When OPA evaluates a policy query, the decision logs plugin can record a structured event describing the input, output, and metadata of that decision. These events are buffered in memory and periodically flushed to a remote HTTP endpoint, written to the console, or delivered to a custom `Logger` implementation.

The public API lives in `plugins/logs/plugin.go`, which re-exports all types and functions from `v1/plugins/logs`. All substantive logic is in the `v1` package.

---

## Key Types

| Type | Description |
|------|-------------|
| `EventV1` | Represents one decision log event [plugins/logs/plugin.go:20]() |
| `BundleInfoV1` | Bundle metadata attached to an event [plugins/logs/plugin.go:23]() |
| `RequestContext` | High-level context for an incoming request [plugins/logs/plugin.go:25]() |
| `HTTPRequestContext` | HTTP-specific fields within a request context [plugins/logs/plugin.go:27]() |
| `Logger` | Interface for custom decision log backends [plugins/logs/plugin.go:14]() |
| `Config` | Top-level plugin configuration [plugins/logs/plugin.go:37]() |
| `ReportingConfig` | Controls buffering and upload behavior [plugins/logs/plugin.go:30]() |
| `Plugin` | The plugin struct implementing buffering and uploading [plugins/logs/plugin.go:40]() |

Sources: [plugins/logs/plugin.go:13-60]()

---

## EventV1 Structure

`EventV1` is the central data structure. One is produced per policy decision.

```go
type EventV1 struct {
    Labels              map[string]string       `json:"labels"`
    DecisionID          string                  `json:"decision_id"`
    BatchDecisionID     string                  `json:"batch_decision_id,omitempty"`
    TraceID             string                  `json:"trace_id,omitempty"`
    SpanID              string                  `json:"span_id,omitempty"`
    Bundles             map[string]BundleInfoV1 `json:"bundles,omitempty"`
    Path                string                  `json:"path,omitempty"`
    Query               string                  `json:"query,omitempty"`
    Input               *any                    `json:"input,omitempty"`
    Result              *any                    `json:"result,omitempty"`
    IntermediateResults map[string]any          `json:"intermediate_results,omitempty"`
    MappedResult        *any                    `json:"mapped_result,omitempty"`
    NDBuiltinCache      *any                    `json:"nd_builtin_cache,omitempty"`
    Erased              []string                `json:"erased,omitempty"`
    Masked              []string                `json:"masked,omitempty"`
    Error               error                   `json:"error,omitempty"`
    RequestedBy         string                  `json:"requested_by,omitempty"`
    Timestamp           time.Time               `json:"timestamp"`
    Metrics             map[string]any          `json:"metrics,omitempty"`
    RequestID           uint64                  `json:"req_id,omitempty"`
    RequestContext      *RequestContext         `json:"request_context,omitempty"`
    Custom              map[string]any          `json:"custom,omitempty"`
}
```

> **Warning:** The `AST()` function for `EventV1` must be kept in sync with the struct. Any changes here MUST be reflected in the `AST()` implementation. [v1/plugins/logs/plugin.go:46-48]()

**Diagram: EventV1 Fields**

```mermaid
classDiagram
    class EventV1 {
        +string DecisionID
        +string BatchDecisionID
        +string TraceID
        +string SpanID
        +string Path
        +string Query
        +any Input
        +any Result
        +[]string Erased
        +[]string Masked
        +time.Time Timestamp
        +map Metrics
        +map Bundles
        +RequestContext RequestContext
        +map Custom
    }
    class BundleInfoV1 {
        +string Revision
    }
    class RequestContext {
        +HTTPRequestContext HTTP
    }
    class HTTPRequestContext {
        +map Headers
    }
    EventV1 --> BundleInfoV1 : "Bundles map"
    EventV1 --> RequestContext : "RequestContext"
    RequestContext --> HTTPRequestContext : "HTTP"
```

Sources: [v1/plugins/logs/plugin.go:49-88]()

---

## Logger Interface

`Logger` is an interface that custom decision log backends implement. A plugin can register a custom `Logger` instead of (or in addition to) the built-in HTTP upload mechanism.

```go
type Logger interface {
	plugins.Plugin
	Log(context.Context, EventV1) error
}
```

Sources: [v1/plugins/logs/plugin.go:39-43]()

---

## Buffering and Upload Mechanism

The plugin uses two specialized buffer implementations depending on configuration: `eventBuffer` (event-count based) and `sizeBuffer` (byte-size based).

### eventBuffer
Stores and uploads a gzip-compressed JSON array of `EventV1` entries. It supports `TriggerImmediate` mode by launching a `read()` goroutine that constantly monitors the buffer for new items to upload. [v1/plugins/logs/eventBuffer.go:27-56]()

### sizeBuffer
Used when `buffer_size_limit_bytes` is configured. It manages an internal `logBuffer` and uses a `chunkEncoder` to prepare compressed chunks for upload. [v1/plugins/logs/sizeBuffer.go:16-37]()

**Diagram: Plugin Lifecycle and Data Flow**

```mermaid
sequenceDiagram
    participant Runtime
    participant Manager
    participant Plugin as "logs.Plugin"
    participant Buffer as "eventBuffer/sizeBuffer"
    participant Service as "rest.Client"

    Runtime->>Manager: "Start all plugins"
    Manager->>Plugin: "Start(ctx)"
    Plugin->>Buffer: "newEventBuffer() / newSizeBuffer()"
    
    note over Plugin,Buffer: "On each policy decision:"
    Runtime->>Plugin: "Log(ctx, EventV1)"
    Plugin->>Plugin: "apply mask_decision (rego.Eval)"
    Plugin->>Buffer: "Push(event)"

    note over Plugin,Service: "Upload Trigger (Periodic/Immediate/Manual):"
    Plugin->>Buffer: "Upload(ctx)"
    Buffer->>Buffer: "chunkEncoder.Flush()"
    Buffer->>Service: "uploadChunk(POST /logs)"
    Service-->>Buffer: "HTTP 200"
```

Sources: [v1/plugins/logs/plugin.go:420-450](), [v1/plugins/logs/eventBuffer.go:240-265](), [v1/plugins/logs/sizeBuffer.go:167-185]()

---

## Configuration Options

### Top-Level Config
| Field | Type | Description |
|-------|------|-------------|
| `service` | `string` | Name of the service to upload logs to. [v1/plugins/logs/plugin.go:115]() |
| `partition_name` | `string` | Path suffix appended to the upload URL. [v1/plugins/logs/plugin.go:116]() |
| `mask_decision` | `string` | Rego rule path evaluated to mask/erase fields. [v1/plugins/logs/plugin.go:121]() |
| `plugin` | `string` | Name of a custom `Logger` plugin to use instead. [v1/plugins/logs/plugin.go:122]() |

### ReportingConfig
| Field | Type | Description |
|-------|------|-------------|
| `buffer_size_limit_bytes` | `int64` | Maximum buffer size in bytes. [v1/plugins/logs/plugin.go:101]() |
| `upload_size_limit_bytes` | `int64` | Maximum size of a single upload chunk. [v1/plugins/logs/plugin.go:102]() |
| `trigger_mode` | `TriggerMode` | `periodic`, `manual`, or `immediate`. [v1/plugins/logs/plugin.go:105]() |

Sources: [v1/plugins/logs/plugin.go:90-125]()

---

## Field Masking

The `mask_decision` configuration names a Rego rule evaluated before uploading each event. The rule receives the `EventV1` (converted to AST) as input and returns operations to `upsert` or `erase` fields. [v1/plugins/logs/plugin.go:453-480]()

Masked fields are recorded in `EventV1.Masked`, and erased fields are recorded in `EventV1.Erased`. [v1/plugins/logs/plugin.go:64-65]()

Sources: [v1/plugins/logs/plugin.go:453-530]()

---

## Public API and Code Entity Map

**Diagram: Code Entity Space**

```mermaid
flowchart TB
    subgraph "plugins/logs/plugin.go (Entry)"
        New["New()"]
        ParseConfig["ParseConfig()"]
        Lookup["Lookup()"]
    end

    subgraph "v1/plugins/logs (Core Logic)"
        V1Plugin["Plugin struct"]
        V1Event["EventV1 struct"]
        V1Logger["Logger interface"]
        EB["eventBuffer"]
        SB["sizeBuffer"]
        CE["chunkEncoder"]
    end

    subgraph "plugins/plugins.go (Framework)"
        PManager["Manager"]
        PPlugin["Plugin interface"]
    end

    New -->|"returns"| V1Plugin
    V1Plugin -->|"implements"| PPlugin
    V1Plugin -->|"manages"| EB
    V1Plugin -->|"manages"| SB
    EB -->|"uses"| CE
    SB -->|"uses"| CE
    V1Plugin -->|"calls"| V1Logger
    V1Plugin -->|"processes"| V1Event
    Lookup -->|"queries"| PManager
```

Sources: [plugins/logs/plugin.go:13-65](), [v1/plugins/logs/plugin.go:39-43](), [v1/plugins/logs/eventBuffer.go:27-40](), [v1/plugins/logs/sizeBuffer.go:16-27]()

### Key Functions
- `New(parsedConfig *Config, manager *plugins.Manager) *Plugin`: Instantiates the plugin and initializes the appropriate buffer (size-based or count-based). [v1/plugins/logs/plugin.go:167-180]()
- `(p *Plugin) Log(ctx context.Context, event EventV1) error`: The primary entry point for recording a decision. It handles masking and pushes the event to the internal buffer. [v1/plugins/logs/plugin.go:420-440]()
- `(p *Plugin) Start(ctx context.Context) error`: Launches the upload loop goroutine. [v1/plugins/logs/plugin.go:281-300]()
- `(p *Plugin) Stop(ctx context.Context)`: Flushes the buffer and shuts down background loops. [v1/plugins/logs/plugin.go:312-330]()

Sources: [v1/plugins/logs/plugin.go:167-440]()

---

# Page: Status Plugin

# Status Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/discovery/discovery.go](plugins/discovery/discovery.go)
- [plugins/logs/plugin.go](plugins/logs/plugin.go)
- [plugins/plugins.go](plugins/plugins.go)
- [plugins/plugins_test.go](plugins/plugins_test.go)
- [plugins/rest/rest.go](plugins/rest/rest.go)
- [plugins/status/metrics.go](plugins/status/metrics.go)
- [plugins/status/plugin.go](plugins/status/plugin.go)
- [v1/dependencies/deps_test.go](v1/dependencies/deps_test.go)
- [v1/plugins/bundle/status.go](v1/plugins/bundle/status.go)
- [v1/plugins/discovery/discovery.go](v1/plugins/discovery/discovery.go)
- [v1/plugins/discovery/discovery_test.go](v1/plugins/discovery/discovery_test.go)
- [v1/plugins/logs/status/status.go](v1/plugins/logs/status/status.go)
- [v1/plugins/status/plugin.go](v1/plugins/status/plugin.go)
- [v1/plugins/status/plugin_test.go](v1/plugins/status/plugin_test.go)
- [v1/util/channel.go](v1/util/channel.go)

</details>



The Status Plugin implements health monitoring and status reporting for OPA instances. It collects runtime information, plugin states, and bundle activation data, then transmits this information to configured remote endpoints. The plugin also provides Prometheus metrics integration for monitoring OPA deployments at scale.

For information about the overall plugin architecture and lifecycle management, see [Plugin Architecture](#7.1). For decision logging and audit trails, see [Decision Logs Plugin](#7.2).

## Purpose and Scope

The Status Plugin serves several key functions in OPA deployments:

- **Health Monitoring**: Tracks the operational state of OPA and all active plugins [v1/plugins/status/plugin.go:41-49]().
- **Status Reporting**: Sends periodic status updates to remote HTTP endpoints via the `rest.Client` [v1/plugins/status/plugin.go:193-205]().
- **Prometheus Integration**: Exposes metrics for monitoring systems, including bundle loading durations and plugin states [plugins/status/metrics.go:1-10]().
- **Bundle Tracking**: Reports bundle activation status and timing information through `BulkUpdateBundleStatus` [v1/plugins/status/plugin_test.go:71-73]().
- **Operational Visibility**: Provides insight into OPA's runtime state for centralized management.

## Plugin Architecture

The Status Plugin integrates with OPA's plugin system through the standard plugin interfaces. It receives status updates from the plugin manager and forwards them to configured endpoints.

### Status Plugin Components

**Status plugin types and their relationships:**

```mermaid
graph TB
    subgraph "plugins.Manager"
        Manager["plugins.Manager"]
        StatusListenerType["plugins.StatusListener"]
    end

    subgraph "plugins/status/plugin.go"
        Plugin["status.Plugin"]
        Config["status.Config"]
        LoggerIface["status.Logger"]
        UpdateRequestV1["status.UpdateRequestV1"]
        BundleLoadDurationNS["status.BundleLoadDurationNanoseconds"]
        Name["status.Name (const)"]
    end

    subgraph "plugins/status/metrics.go"
        PrometheusConfig["status.PrometheusConfig"]
        Collectors["status.Collectors"]
    end

    subgraph "Output"
        HTTPEndpoint["Remote HTTP Endpoint"]
        PrometheusExporter["Prometheus /metrics"]
    end

    Manager --> StatusListenerType
    StatusListenerType --> Plugin

    Plugin --> Config
    Plugin --> UpdateRequestV1
    Plugin --> LoggerIface
    Config --> PrometheusConfig
    PrometheusConfig --> Collectors
    PrometheusConfig --> BundleLoadDurationNS

    Plugin --> HTTPEndpoint
    Plugin --> PrometheusExporter
```

Sources: [plugins/status/plugin.go:1-54](), [plugins/status/metrics.go:1-10](), [plugins/plugins.go:133-141]()

### Status Update Flow

**Flow from plugin state change to status upload:**

```mermaid
sequenceDiagram
    participant OtherPlugins as "Bundle/Logs/Discovery Plugin"
    participant Manager as "plugins.Manager"
    participant StatusPlugin as "v1.plugins.status.Plugin"
    participant Endpoint as "Remote HTTP Endpoint"
    participant Prometheus as "Prometheus Registry"

    OtherPlugins->>Manager: "UpdatePluginStatus(name, Status)"
    Manager->>StatusPlugin: "StatusListener notification"
    
    Note over StatusPlugin: "v1.plugins.status.Plugin.bulkBundleCh"

    StatusPlugin->>StatusPlugin: "Build UpdateRequestV1"
    StatusPlugin->>Endpoint: "POST /status"
    
    Note over StatusPlugin: "Update Prometheus Collectors"
    StatusPlugin->>Prometheus: "plugin_status gauge, etc."
```

Sources: [v1/plugins/status/plugin.go:52-72](), [v1/plugins/status/plugin_test.go:179-202](), [plugins/plugins.go:136-137]()

## Status Data Model

### UpdateRequestV1 Structure

`UpdateRequestV1` is the JSON payload POSTed to configured remote endpoints. It captures a point-in-time snapshot of the OPA instance state:

| Field Category | Description |
|----------------|-------------|
| `Labels` | User-defined metadata for instance classification |
| `Bundles` | Map of active bundle statuses including activation timestamps and revisions |
| `Discovery` | Configuration discovery state status |
| `DecisionLogs` | Current state of the decision logging plugin |
| `Metrics` | Performance counters and timing data |
| `Plugins` | `State` value for all registered plugins (`StateOK`, `StateErr`, etc.) |

Sources: [v1/plugins/status/plugin.go:41-49]()

### Plugin State Enumeration

The Status Plugin reports plugin states using the constants defined in `plugins/plugins.go`:

| State | Constant | Description |
|-------|----------|-------------|
| Not Ready | `StateNotReady` | Initializing; not yet operational |
| OK | `StateOK` | Operating normally |
| Error | `StateErr` | In an error state; non-functional |
| Warning | `StateWarn` | Operational but degraded or noteworthy |

Sources: [plugins/plugins.go:96-113]()

## Configuration

### Status Plugin Configuration

`Config` is parsed from OPA's configuration YAML. Two construction paths are available:

**Configuration construction paths:**

```mermaid
graph LR
    subgraph "Input"
        ConfigFile["config.yaml / env vars"]
    end

    subgraph "plugins/status/plugin.go"
        ParseConfig["status.ParseConfig"]
        NewConfigBuilder["status.NewConfigBuilder"]
        ConfigBuilder["status.ConfigBuilder"]
        Config["status.Config"]
    end

    subgraph "Config fields"
        Service["Service (upload target)"]
        PrometheusConfig["PrometheusConfig"]
        Trigger["TriggerMode"]
    end

    ConfigFile --> ParseConfig
    ParseConfig --> Config
    NewConfigBuilder --> ConfigBuilder
    ConfigBuilder --> Config
    Config --> Service
    Config --> PrometheusConfig
    Config --> Trigger
```

Sources: [plugins/status/plugin.go:23-45](), [v1/plugins/status/plugin.go:75-83]()

### Configuration Options

`ParseConfig` validates configuration and injects defaults:

```go
func ParseConfig(config []byte, services []string, pluginsList []string) (*Config, error)
```

| Parameter | Description |
|-----------|-------------|
| `config` | Raw JSON/YAML configuration bytes |
| `services` | Available service names for status upload |
| `pluginsList` | Registered plugin names for validation |

Sources: [plugins/status/plugin.go:30-32](), [v1/plugins/status/plugin.go:125-128]()

### ConfigBuilder Pattern

`NewConfigBuilder()` returns a `ConfigBuilder` for incremental programmatic configuration. This is used extensively in discovery and tests to dynamically assemble plugin configurations.

Sources: [plugins/status/plugin.go:34-40](), [v1/plugins/status/plugin.go:131-165]()

## Prometheus Integration

### Prometheus Metrics Configuration

**Prometheus type hierarchy in the status plugin:**

```mermaid
graph TB
    subgraph "plugins/status/metrics.go"
        PrometheusConfig["status.PrometheusConfig"]
        Collectors["status.Collectors"]
    end

    subgraph "v1/plugins/status/plugin.go"
        BundleLoadDurationNS["v1.status.BundleLoadDurationNanoseconds"]
        Config["v1.status.Config"]
    end

    subgraph "Metric categories"
        BundleLoad["bundle_loading_duration_ns histogram"]
        PluginState["opa_plugin_status gauge"]
        LastRequest["opa_status_last_request_timestamp gauge"]
    end

    Config --> PrometheusConfig
    PrometheusConfig --> Collectors
    PrometheusConfig --> BundleLoadDurationNS
    Collectors --> PluginState
    Collectors --> LastRequest
    BundleLoadDurationNS --> BundleLoad
```

Sources: [plugins/status/metrics.go:1-10](), [v1/plugins/status/plugin.go:86-88](), [v1/plugins/status/plugin_test.go:179-202]()

### Bundle Loading Duration Metrics

`BundleLoadDurationNanoseconds` controls the histogram bucket configuration for bundle load timing. If not specified, OPA uses `defaultBundleLoadStageBuckets`.

Sources: [v1/plugins/status/plugin.go:86-88](), [v1/plugins/status/plugin_test.go:107-110]()

## Plugin Lifecycle

### Initialization and Registration

**Lifecycle from configuration to running plugin:**

```mermaid
sequenceDiagram
    participant Config as "config.yaml"
    participant Manager as "plugins.Manager"
    participant StatusPlugin as "v1.plugins.status.Plugin"

    Config->>Manager: "Load status config"
    Manager->>StatusPlugin: "status.New(parsedConfig, manager)"
    
    Note over StatusPlugin: "Initialize bulkBundleCh (limit 1)"
    
    Manager->>StatusPlugin: "Start(ctx)"
    StatusPlugin->>StatusPlugin: "Register collectors with Prometheus"
    StatusPlugin->>Manager: "UpdatePluginStatus(Name, StateOK)"
```

Sources: [v1/plugins/status/plugin.go:193-210](), [v1/plugins/status/plugin_test.go:154-167]()

### Plugin Lookup and Name

The plugin registers itself under the identifier `Name` (the constant `"status"`). Other components retrieve the running instance via `Lookup`.

Sources: [plugins/status/plugin.go:48-53](), [v1/plugins/status/plugin.go:27]()

## Logger Interface

`Logger` is the interface components use to submit status data without coupling to the concrete `Plugin` type. It extends the base `plugins.Plugin` interface with a `Log` method for `UpdateRequestV1`.

Sources: [plugins/status/plugin.go:13-14](), [v1/plugins/status/plugin.go:32-37]()

## Trigger Modes

The Status plugin respects the `TriggerMode` defined in `plugins/plugins.go`:

| Constant | Behavior |
|----------|----------|
| `TriggerPeriodic` | Upload on a regular polling interval (Default) |
| `TriggerManual` | Upload only when explicitly triggered via `Triggerable` interface |
| `TriggerImmediate` | Upload as soon as a status change occurs |

Sources: [plugins/plugins.go:115-131](), [v1/plugins/status/plugin.go:82]()

## Implementation Notes

### Version 1 Delegation Pattern

The Status Plugin uses a delegation pattern where the top-level package acts as a wrapper for the versioned implementation:

```
plugins/status/plugin.go (wrapper) -> v1/plugins/status/plugin.go (implementation)
```

This ensures that while the internal implementation evolves (e.g., adding bulk bundle status support in `bulkBundleCh`), the public API remains stable.

Sources: [plugins/status/plugin.go:1-54](), [v1/plugins/status/plugin.go:52-72]()

### Buffer Management

To prevent memory leaks during network partitions, the status plugin uses a limited buffer for updates (`statusBufferLimit = 1`). If the buffer is full, older updates are dropped in favor of newer ones, and a drop counter is incremented.

Sources: [v1/plugins/status/plugin.go:27-30](), [v1/plugins/status/plugin_test.go:42-87]()

---

# Page: Bundle Plugin

# Bundle Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundle/bundle.go](bundle/bundle.go)
- [bundle/bundle_test.go](bundle/bundle_test.go)
- [download/download.go](download/download.go)
- [loader/errors.go](loader/errors.go)
- [loader/loader.go](loader/loader.go)
- [loader/loader_test.go](loader/loader_test.go)
- [plugins/bundle/config.go](plugins/bundle/config.go)
- [plugins/bundle/plugin.go](plugins/bundle/plugin.go)
- [plugins/bundle/status.go](plugins/bundle/status.go)
- [v1/bundle/bundle.go](v1/bundle/bundle.go)
- [v1/bundle/file.go](v1/bundle/file.go)
- [v1/bundle/store.go](v1/bundle/store.go)
- [v1/bundle/store_test.go](v1/bundle/store_test.go)
- [v1/plugins/bundle/plugin.go](v1/plugins/bundle/plugin.go)
- [v1/plugins/bundle/plugin_test.go](v1/plugins/bundle/plugin_test.go)
- [v1/test/cases/internal/keywordrefs/main.go](v1/test/cases/internal/keywordrefs/main.go)
- [v1/test/e2e/testing.go](v1/test/e2e/testing.go)
- [v1/util/test/zeroreader.go](v1/util/test/zeroreader.go)

</details>



This page documents the bundle plugin (`plugins/bundle`), which is responsible for downloading, activating, and managing bundles at runtime within a running OPA instance. The bundle plugin handles the full lifecycle from fetching bundle content from a remote source to writing policies and data into the storage layer.

For information about the **bundle file format** (`.manifest`, data files, Rego files), see [Bundle Structure](#8.1). For the **loading and reading** of bundle files, see [Bundle Loading](#8.2). For the **downloader** and distribution details, see [Bundle Distribution](#8.3). For the overall plugin lifecycle (Start/Stop/Reconfigure), see [Plugin Architecture](#7.1).

---

## Overview

The bundle plugin is identified by the constant `Name` in [plugins/bundle/plugin.go:26-26]() and is one of OPA's core built-in plugins. Its responsibilities are:

1. **Polling or receiving** bundle content from configured sources (HTTP, disk, OCI).
2. **Activating** bundles by writing their policies and data into the storage layer.
3. **Tracking status** of each bundle (active revision, errors, timestamps).
4. **Handling deltas** — applying incremental patch operations against existing data, in addition to full snapshot replacements.
5. **Notifying** the status plugin and other listeners when bundle state changes.

The public-facing Go package at `plugins/bundle/` is a thin wrapper that delegates to the implementation in `v1/plugins/bundle/`.

**Component map:**

```mermaid
graph TD
    PluginFile["v1/plugins/bundle/plugin.go\n(Plugin, Loader, New, Lookup, Name)"]
    ConfigFile["v1/plugins/bundle/config.go\n(Config, Source, ConfigBuilder,\nParseBundlesConfig, ParseConfig)"]
    StatusFile["v1/plugins/bundle/status.go\n(Status)"]
    DownloadPkg["v1/download/download.go\n(Downloader, Update, Config)"]
    BundlePkg["v1/bundle/bundle.go\n(Bundle, Manifest, Patch,\nSnapshotBundleType, DeltaBundleType)"]
    Manager["v1/plugins/plugins.go\n(Manager)"]
    Store["v1/bundle/store.go\n(WriteManifestToStore, EraseManifestFromStore)"]

    PluginFile -->|"uses"| ConfigFile
    PluginFile -->|"uses"| StatusFile
    PluginFile -->|"drives"| DownloadPkg
    PluginFile -->|"activates"| BundlePkg
    PluginFile -->|"registered on"| Manager
    PluginFile -->|"persists to"| Store
```
Sources: [plugins/bundle/plugin.go:1-32](), [v1/plugins/bundle/plugin.go:58-95](), [v1/bundle/store.go:131-163]()

---

## Configuration

### Config and Source

The plugin's configuration is represented by the `Config` type (alias for `v1.Config`) defined in [plugins/bundle/config.go:40-40](). A `Config` holds a map of named bundle sources, each described by a `Source` (alias for `v1.Source`) [plugins/bundle/config.go:43-43]().

| Field | Type | Description |
|---|---|---|
| `Config.Bundles` | `map[string]*Source` | Named map of bundle sources to download and activate |
| `Source.Service` | `string` | Name of the configured REST service to download from |
| `Source.Resource` | `string` | Path on the service to the bundle resource |
| `Source.URL` | `string` | Direct URL (used when no service is specified) |
| `Source.Persist` | `bool` | Whether to persist the bundle to disk on download |

### Parsing Configuration

Two parsing entry points exist in [plugins/bundle/config.go]():

- **`ParseBundlesConfig(config []byte, services []string) (*Config, error)`** — the current preferred entry point; parses a `bundles:` map in the OPA config [plugins/bundle/config.go:23-25]().
- **`ParseConfig(config []byte, services []string) (*Config, error)`** — a deprecated legacy path for the old single-bundle configuration format; it inserts the single bundle into the `Bundles` map for backward compatibility [plugins/bundle/config.go:16-18]().

The `ConfigBuilder` type (alias for `v1.ConfigBuilder`) provides a fluent API for constructing `Config` objects programmatically, returned by `NewConfigBuilder()` [plugins/bundle/config.go:28-33]().

Sources: [plugins/bundle/config.go:1-44](), [v1/plugins/bundle/plugin.go:83-91]()

---

## Plugin Lifecycle

The `Plugin` type (alias for `v1.Plugin`) is created by `New(parsedConfig *Config, manager *plugins.Manager) *Plugin` in [plugins/bundle/plugin.go:21-23](). The plugin can be retrieved after registration using `Lookup(manager *plugins.Manager) *Plugin` [plugins/bundle/plugin.go:29-31]().

The plugin follows the standard OPA plugin lifecycle (see [Plugin Architecture](#7.1)):

| Method | Description |
|---|---|
| `Start(ctx)` | Starts background goroutines for each configured bundle source; begins polling or waiting for triggers [v1/plugins/bundle/plugin.go:111-130]() |
| `Stop(ctx)` | Gracefully shuts down all downloaders and background goroutines [v1/plugins/bundle/plugin.go:133-145]() |
| `Reconfigure(ctx, config)` | Applies a new `Config`; starts/stops/updates downloaders for each source as needed [v1/plugins/bundle/plugin.go:150-220]() |

### Activation Retry Logic
The plugin implements a retry mechanism for activating persisted bundles on startup. This is controlled by `maxActivationRetry = 10` [v1/plugins/bundle/plugin.go:43-43](). This handles cases where multiple persisted bundles have inter-dependencies, as OPA does not guarantee the load order of bundles from disk [v1/plugins/bundle/plugin.go:33-42]().

Sources: [v1/plugins/bundle/plugin.go:111-220](), [plugins/bundle/plugin.go:21-31]()

---

## Bundle Downloading

The `Loader` interface (alias for `v1.Loader`, defined in [plugins/bundle/plugin.go:15-15]()) abstracts how a bundle source is fetched. This allows the plugin to drive HTTP downloading, local disk loading, or OCI registry fetching using the same interface [v1/plugins/bundle/plugin.go:49-55]().

For HTTP-backed sources, the plugin creates a `Downloader` (from [download/download.go:22-22]()) for each source. The `Downloader` runs a polling loop and emits `Update` values whenever new bundle content is available.

```mermaid
sequenceDiagram
    participant "Plugin" as plugin
    participant "Downloader\n(v1/download/download.go)" as dl
    participant "HTTP Service" as svc
    participant "Activation" as act

    plugin ->> dl: "Start(ctx)"
    loop "polling interval"
        dl ->> svc: "GET /bundle.tar.gz"
        svc -->> dl: "Update{Bundle, ETag, Error}"
        dl ->> plugin: "on Update"
        plugin ->> act: "oneShot(ctx, name, update)"
    end
```

The `Update` struct in [download/download.go:16-16]() carries:

| Field | Type | Description |
|---|---|---|
| `Bundle` | `*bundle.Bundle` | The downloaded bundle (nil if not modified) |
| `Error` | `error` | Non-nil if the download failed |

Sources: [download/download.go:1-30](), [v1/plugins/bundle/plugin.go:124-129](), [v1/plugins/bundle/plugin.go:49-55]()

---

## Bundle Activation and Storage

Activation is the process of taking a downloaded `Bundle` and writing its contents into OPA's storage layer. The plugin calls `oneShot` to handle a single bundle update [v1/plugins/bundle/plugin_test.go:79-79]().

### Snapshot vs Delta Bundles

Bundles carry a type field in their `Manifest`. The constants `SnapshotBundleType` and `DeltaBundleType` are defined in [bundle/bundle.go:24-25]().

| Type | Constant | Behavior |
|---|---|---|
| Snapshot | `SnapshotBundleType` | Replaces the entire data and policy scope owned by the bundle's roots [bundle/bundle.go:25-25]() |
| Delta | `DeltaBundleType` | Carries a `Patch` with `PatchOperation` entries (add, remove, replace) applied incrementally [bundle/bundle.go:24-24]() |

### Storage Integration

The plugin persists bundle metadata to specific paths in the storage layer:
- **Manifests**: `/system/bundles/<name>/manifest` [v1/bundle/store.go:45-47]()
- **Etags**: `/system/bundles/<name>/etag` [v1/bundle/store.go:49-52]()
- **WASM Modules**: `/system/bundles/<name>/wasm` [v1/bundle/store.go:66-68]()

When a bundle is activated, the plugin writes the manifest to store using `WriteManifestToStore` [v1/bundle/store.go:131-133]() and the etag using `WriteEtagToStore` [v1/bundle/store.go:135-138](). If a bundle is removed, `EraseManifestFromStore` is called to clean up metadata [v1/bundle/store.go:159-163]().

**Entity Association Diagram:**

```mermaid
graph TD
    subgraph "Code Space: v1/bundle/store.go"
        WMT["WriteManifestToStore()"]
        WET["WriteEtagToStore()"]
        EMF["EraseManifestFromStore()"]
        BBP["BundlesBasePath: /system/bundles"]
    end

    subgraph "Natural Space: Storage Layer"
        MB["Manifest Blob"]
        EB["Etag String"]
    end

    WMT -->|"/manifest"| MB
    WET -->|"/etag"| EB
    EMF -->|REMOVE| BBP
```

Sources: [v1/bundle/store.go:38-163](), [bundle/bundle.go:24-26](), [v1/plugins/bundle/plugin_test.go:49-124]()

---

## Status Tracking

Each bundle source gets its own `Status` value. The plugin updates and reports status after every download attempt, whether successful or not.

Key status-related actions:
- **Initialization**: `New()` creates initial status entries for all configured bundles [v1/plugins/bundle/plugin.go:76-81]().
- **Reporting**: Status updates are pushed to the `Manager`, which can then be consumed by the Status Plugin [v1/plugins/bundle/plugin.go:93-94]().

Sources: [v1/plugins/bundle/plugin.go:75-95](), [plugins/bundle/plugin.go:21-23]()

---

## Bundle Persistence on Disk

When `Source.Persist` is enabled, bundles are saved to a local path. On startup, the plugin calls `loadAndActivateBundlesFromDisk(ctx)` [v1/plugins/bundle/plugin.go:122-122](). This allows OPA to remain operational using the last known good bundle even if the remote service is unreachable at startup.

The persistence path is determined by `getBundlePersistPath()` [v1/plugins/bundle/plugin.go:117-120]().

Sources: [v1/plugins/bundle/plugin.go:111-130]()

---

## Merging Bundles

The `bundle` package provides utilities for merging multiple bundles into a single logical bundle. This is primarily used when OPA is configured to load policies from multiple sources that need to be treated as a single unit.

- **`Merge(bundles []*Bundle)`**: Merges bundles using the default Rego version [bundle/bundle.go:102-108]().
- **`MergeWithRegoVersion(...)`**: Merges bundles while allowing specification of a target Rego version for the result [bundle/bundle.go:118-124]().

Conflicts during merge (e.g., overlapping roots) result in an error [bundle/bundle.go:102-105]().

Sources: [bundle/bundle.go:102-124]()

---

# Page: Discovery Plugin

# Discovery Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/discovery/config.go](plugins/discovery/config.go)
- [plugins/discovery/discovery.go](plugins/discovery/discovery.go)
- [plugins/logs/plugin.go](plugins/logs/plugin.go)
- [plugins/plugins.go](plugins/plugins.go)
- [plugins/plugins_test.go](plugins/plugins_test.go)
- [plugins/rest/rest.go](plugins/rest/rest.go)
- [plugins/status/metrics.go](plugins/status/metrics.go)
- [plugins/status/plugin.go](plugins/status/plugin.go)
- [v1/dependencies/deps_test.go](v1/dependencies/deps_test.go)
- [v1/plugins/bundle/status.go](v1/plugins/bundle/status.go)
- [v1/plugins/discovery/discovery.go](v1/plugins/discovery/discovery.go)
- [v1/plugins/discovery/discovery_test.go](v1/plugins/discovery/discovery_test.go)
- [v1/plugins/logs/status/status.go](v1/plugins/logs/status/status.go)
- [v1/plugins/status/plugin.go](v1/plugins/status/plugin.go)
- [v1/plugins/status/plugin_test.go](v1/plugins/status/plugin_test.go)
- [v1/util/channel.go](v1/util/channel.go)

</details>



## Purpose and Scope

The Discovery Plugin enables dynamic configuration management for OPA deployments. It periodically downloads configuration bundles from remote sources and reconfigures the running OPA instance without requiring a restart. This allows centralized control over distributed OPA instances by updating their plugin configurations, service definitions, and operational parameters at runtime.

For information about the plugin system architecture and lifecycle management, see [Plugin Architecture](). For bundle structure and distribution mechanisms, see [Bundle Management]().

---

## Overview

The Discovery Plugin implements OPA's dynamic configuration capability. Unlike static configuration loaded at startup, discovery enables OPA to:

1.  **Poll for configuration updates** from remote HTTP endpoints or bundle servers.
2.  **Download configuration bundles** containing new operational parameters.
3.  **Reconfigure plugins dynamically** without restarting the OPA process.
4.  **Update its own configuration**, creating a self-modifying feedback loop.

The plugin is defined in `plugins/discovery/discovery.go` as a thin wrapper around `v1/plugins/discovery`. The `Discovery` type [plugins/discovery/discovery.go:23]() is aliased directly from `v1.Discovery` [v1/plugins/discovery/discovery.go:54](). Configuration is managed via the `Config` and `ConfigBuilder` types defined in `plugins/discovery/config.go`.

**Sources:** [plugins/discovery/discovery.go:1-53](), [plugins/discovery/config.go:1-25](), [v1/plugins/discovery/discovery.go:54-70]()

---

## Architecture

### Plugin Structure

**`plugins/discovery` package type aliases and entry points**

```mermaid
graph TB
    subgraph "plugins/discovery (public API)"
        Discovery["Discovery\n= v1.Discovery"]
        Config["Config\n= v1.Config"]
        ConfigBuilder["ConfigBuilder\n= v1.ConfigBuilder"]
        NewFunc["New(manager, opts...) (*Discovery, error)"]
        LookupFunc["Lookup(manager) *Discovery"]
        NewConfigBuilderFunc["NewConfigBuilder() *ConfigBuilder"]
        ParseConfigFunc["ParseConfig(bs, services) (*Config, error)"]
        OptionFuncs["Option funcs:\nFactories / Metrics / Hooks / BootConfig"]
    end

    subgraph "v1/plugins/discovery (implementation)"
        V1Discovery["v1.Discovery"]
        V1Config["v1.Config"]
        V1ConfigBuilder["v1.ConfigBuilder"]
    end

    subgraph "plugins (manager)"
        Manager["plugins.Manager\n= v1.Manager"]
        PluginFactory["plugins.Factory\n= v1.Factory"]
    end

    Discovery --> V1Discovery
    Config --> V1Config
    ConfigBuilder --> V1ConfigBuilder
    NewFunc --> V1Discovery
    OptionFuncs --> NewFunc
    Manager --> NewFunc
    PluginFactory --> OptionFuncs
```

**Discovery Plugin Components**

| Symbol | Source | Purpose |
| :--- | :--- | :--- |
| `Discovery` | [plugins/discovery/discovery.go:23]() | Main plugin type, alias of `v1.Discovery` |
| `Config` | [plugins/discovery/config.go:12]() | Plugin configuration, alias of `v1.Config` |
| `ConfigBuilder` | [plugins/discovery/config.go:15]() | Fluent builder for plugin config |
| `Name` | [plugins/discovery/discovery.go:17]() | Registration key for plugin manager lookup (`"discovery"`) |
| `New` | [plugins/discovery/discovery.go:45-47]() | Plugin constructor |
| `Lookup` | [plugins/discovery/discovery.go:50-52]() | Retrieve instance from `plugins.Manager` |
| `NewConfigBuilder` | [plugins/discovery/config.go:18-20]() | Create a new `ConfigBuilder` |
| `ParseConfig` | [plugins/discovery/config.go:23-25]() | Parse raw bytes into `Config` with defaults |
| `Factories` | [plugins/discovery/discovery.go:27-29]() | Option: supply custom `plugins.Factory` map |
| `Metrics` | [plugins/discovery/discovery.go:32-34]() | Option: attach `metrics.Metrics` provider |
| `Hooks` | [plugins/discovery/discovery.go:36-38]() | Option: attach `hooks.Hooks` handlers |
| `BootConfig` | [plugins/discovery/discovery.go:40-42]() | Option: supply initial boot configuration |

**Sources:** [plugins/discovery/discovery.go:15-52](), [plugins/discovery/config.go:1-25](), [plugins/plugins.go:139-141]()

---

## Instantiation and Lifecycle

### Plugin Creation

The discovery plugin is instantiated through the `New` function with functional option arguments [plugins/discovery/discovery.go:45](). It initializes a `downloader` based on the configuration type (e.g., standard HTTP or OCI) [v1/plugins/discovery/discovery.go:131-148]().

**Instantiation and registration flow**

```mermaid
sequenceDiagram
    participant Runtime as "runtime.Runtime"
    participant NewFunc as "discovery.New()"
    participant OptionFuncs as "Functional options\n(Factories/Metrics/Hooks/BootConfig)"
    participant V1New as "v1.New()"
    participant Manager as "plugins.Manager"

    Runtime->>NewFunc: "New(manager, opts...)"
    NewFunc->>OptionFuncs: "apply each func(*Discovery)"
    OptionFuncs-->>NewFunc: "discovery configured"
    NewFunc->>V1New: "delegate to v1.New()"
    V1New->>Manager: "register under Name constant"
    V1New-->>NewFunc: "*Discovery, error"
    NewFunc-->>Runtime: "*Discovery, error"
```

**Lifecycle Methods:**
*   **Start**: [v1/plugins/discovery/discovery.go:160-192]() Handles loading persisted bundles from disk if enabled, initializing plugins, and starting the `downloader`.
*   **Stop**: [v1/plugins/discovery/discovery.go:195-201]() Stops the `downloader` and updates the plugin status to `StateNotReady`.
*   **Reconfigure**: [v1/plugins/discovery/discovery.go:204-205]() Currently a no-op as the plugin is reconfigured via its own discovery process.

**Sources:** [plugins/discovery/discovery.go:27-47](), [v1/plugins/discovery/discovery.go:105-205]()

---

## Configuration Discovery Process

### Processing Bundles

The core logic for applying new configurations resides in `processBundle` [v1/plugins/discovery/discovery_test.go:146](). This method:
1.  Evaluates the downloaded bundle to find configuration data (often under `data.discovery.config` or similar) [v1/plugins/discovery/discovery_test.go:91]().
2.  Performs environment variable substitution on the configuration string [v1/plugins/discovery/discovery_test.go:188-250]().
3.  Determines which plugins need to be started for the first time and which need to be reconfigured [v1/plugins/discovery/discovery_test.go:151-170]().

**Reconfiguration Execution**
The discovery plugin uses a `getPluginSet` helper to resolve the list of plugins and their configurations from the bundle. It compares the new configuration against the active one to trigger `Start` or `Reconfigure` on individual plugins.

**Sources:** [v1/plugins/discovery/discovery_test.go:56-186](), [v1/plugins/discovery/discovery.go:116-157]()

---

## Configuration

### Config and ConfigBuilder

The `Config` type holds the parsed discovery configuration, including the service to poll and the path to the discovery bundle.

| Symbol | File | Purpose |
| :--- | :--- | :--- |
| `Config` | [plugins/discovery/config.go:12]() | Parsed discovery plugin configuration |
| `ConfigBuilder` | [plugins/discovery/config.go:15]() | Fluent builder for `Config` |
| `NewConfigBuilder()` | [plugins/discovery/config.go:18-20]() | Returns a new `ConfigBuilder` instance |
| `ParseConfig(bs, services)` | [plugins/discovery/config.go:23-25]() | Parse raw bytes into `Config`, inject defaults |

**Sources:** [plugins/discovery/config.go:1-25](), [v1/plugins/discovery/discovery.go:117-128]()

---

## Plugin Lookup and Registry

`Lookup` retrieves the discovery instance registered with a `plugins.Manager`:

```mermaid
graph LR
    CallerCode["caller code"]
    LookupFunc["discovery.Lookup(manager)\nplugins/discovery/discovery.go:49-52"]
    V1LookupFunc["v1.Lookup(manager)\nv1/plugins/discovery/discovery.go:208-213"]
    ManagerRegistry["plugins.Manager\n(plugin registry by Name)"]
    DiscoveryInstance["*Discovery instance"]

    CallerCode --> LookupFunc
    LookupFunc --> V1LookupFunc
    V1LookupFunc --> ManagerRegistry
    ManagerRegistry --> DiscoveryInstance
```

**Sources:** [plugins/discovery/discovery.go:49-52](), [v1/plugins/discovery/discovery.go:208-213]()

---

## Integration with Status and Logs

The discovery plugin interacts closely with other management plugins:
*   **Status Plugin**: Discovery reports its own state (e.g., success or failure of a bundle download) to the status plugin [v1/plugins/status/plugin.go:45]().
*   **Decision Logs Plugin**: Configuration for logging can be dynamically updated via discovery bundles [v1/plugins/discovery/discovery_test.go:136]().

**Status Update Structure** [v1/plugins/status/plugin.go:41-49]():
```go
type UpdateRequestV1 struct {
    Labels       map[string]string          `json:"labels"`
    Bundles      map[string]*bundle.Status  `json:"bundles,omitempty"`
    Discovery    *bundle.Status             `json:"discovery,omitempty"`
    DecisionLogs *lstat.Status              `json:"decision_logs,omitempty"`
    Plugins      map[string]*plugins.Status `json:"plugins,omitempty"`
}
```

**Sources:** [v1/plugins/status/plugin.go:41-49](), [v1/plugins/discovery/discovery_test.go:131-140]()

---

## Summary

The Discovery Plugin provides OPA's dynamic configuration capability, enabling runtime reconfiguration without process restarts. It leverages the `download` package to fetch bundles and the `plugins.Manager` to lifecycle-manage the resulting plugin set.

**Key characteristics:**
*   **Self-Modifying**: Can update its own configuration through discovery bundles.
*   **Resilient**: Supports bundle persistence to disk to survive restarts when the control plane is unreachable [v1/plugins/discovery/discovery.go:167-168]().
*   **Extensible**: Allows injecting custom `factories` for third-party plugins [plugins/discovery/discovery.go:27-29]().

**Sources:** [plugins/discovery/discovery.go:1-53](), [v1/plugins/discovery/discovery.go:1-220]()

---

# Page: Bundle Management

# Bundle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundle/bundle.go](bundle/bundle.go)
- [bundle/bundle_test.go](bundle/bundle_test.go)
- [bundle/store.go](bundle/store.go)
- [bundle/store_test.go](bundle/store_test.go)
- [download/download.go](download/download.go)
- [loader/errors.go](loader/errors.go)
- [loader/loader.go](loader/loader.go)
- [loader/loader_test.go](loader/loader_test.go)
- [plugins/bundle/config.go](plugins/bundle/config.go)
- [plugins/bundle/plugin.go](plugins/bundle/plugin.go)
- [plugins/bundle/status.go](plugins/bundle/status.go)
- [storage/disk/disk.go](storage/disk/disk.go)
- [storage/errors.go](storage/errors.go)
- [storage/inmem/inmem.go](storage/inmem/inmem.go)
- [storage/interface.go](storage/interface.go)
- [storage/storage.go](storage/storage.go)

</details>



This page provides an overview of OPA's bundle system: what bundles are, how they are structured, how they are loaded from disk or downloaded from remote sources, and how they are managed at runtime by the bundle plugin. For deeper treatment of each area, see the child pages:

- [Bundle Structure](#8.1) — internal format, manifest, file types
- [Bundle Loading](#8.2) — reading bundles from disk or tarball
- [Bundle Distribution](#8.3) — HTTP and OCI download, activation, merging
- [Bundle Verification](#8.4) — signing, signature checking, key configuration

For the runtime plugin that manages bundle lifecycle, see [Bundle Plugin](#7.4). For the discovery plugin which itself uses bundles to deliver OPA configuration, see [Discovery Plugin](#7.5).

---

## What Is a Bundle?

A **bundle** is a packaged artifact containing Rego policy files, structured data files, optional WebAssembly modules, and a manifest. OPA instances can consume bundles either at startup (from local paths) or continuously from remote HTTP or OCI endpoints. The bundle mechanism is the primary way to distribute policy and data to OPA at scale.

Bundles come in two types:

| Type | Constant | Description |
|------|----------|-------------|
| Snapshot | `SnapshotBundleType` | Full replacement of a policy/data scope |
| Delta | `DeltaBundleType` | Incremental patch applied on top of existing state |

These constants are declared in [bundle/bundle.go:24-25]().

---

## Key Packages

| Package | Path | Role |
|---------|------|------|
| `bundle` | `bundle/bundle.go` | Core types: `Bundle`, `Manifest`, `Reader`, `Writer` |
| `loader` | `loader/loader.go` | High-level file loading: `FileLoader`, `AsBundle`, `AllRegos` |
| `plugins/bundle` | `plugins/bundle/plugin.go` | Runtime bundle `Plugin`, `Loader` interface |
| `plugins/bundle` (config) | `plugins/bundle/config.go` | `Config`, `Source`, `ConfigBuilder` |
| `download` | `download/download.go` | `Downloader`, `Update` type |

All of these packages in the root module are thin shims that delegate to their counterparts under `v1/` (e.g., `github.com/open-policy-agent/opa/v1/bundle`), applying the `DefaultRegoVersion` where needed [bundle/bundle.go:80-86](), [loader/loader.go:41]().

---

## System Architecture

**Bundle system component relationships:**

```mermaid
graph TD
    A["Remote HTTP / OCI Endpoint"] -->|"HTTP poll/trigger"| B["download.Downloader"]
    C["Local Filesystem"] -->|"path"| D["bundle.DirectoryLoader\n/ NewTarballLoaderWithBaseURL"]
    B -->|"download.Update"| E["plugins/bundle.Plugin"]
    D -->|"bundle.DirectoryLoader"| F["bundle.NewCustomReader"]
    F -->|"bundle.Bundle"| E
    E -->|"Activate()"| G["storage.Store"]
    E -->|"report status"| H["plugins.Manager"]
    I["loader.FileLoader"] -->|"AsBundle()"| F
    J["bundle.NewWriter"] -->|"NewWriter()"| K["io.Writer"]
```

Sources: [bundle/bundle.go:76-100](), [plugins/bundle/plugin.go:17-31](), [download/download.go:16-27](), [loader/loader.go:95-102](), [bundle/store.go:90-92]()

---

## Core Types

**Mapping of named concepts to code entities:**

```mermaid
graph LR
    subgraph "bundle package"
        B["Bundle struct"]
        M["Manifest struct"]
        R["Reader struct"]
        W["Writer struct"]
        MF["ModuleFile struct"]
        WF["WasmModuleFile struct"]
        PF["PlanModuleFile struct"]
        SC["SignaturesConfig struct"]
        DS["DecodedSignature struct"]
        FI["FileInfo struct"]
    end

    subgraph "plugins/bundle package"
        PL["Plugin struct"]
        CFG["Config struct"]
        SRC["Source struct"]
        CB["ConfigBuilder struct"]
        LDR["Loader interface"]
    end

    subgraph "download package"
        DW["Downloader struct"]
        UP["Update struct"]
    end

    B --> M
    B --> MF
    B --> WF
    B --> PF
    B --> SC
    R -->|"produces"| B
    W -->|"serializes"| B
    PL -->|"configured by"| CFG
    CFG -->|"contains"| SRC
    PL -->|"uses"| LDR
    DW -->|"emits"| UP
    UP -->|"carries"| B
```

Sources: [bundle/bundle.go:28-77](), [plugins/bundle/plugin.go:13-26](), [plugins/bundle/config.go:33-43](), [download/download.go:16-22]()

---

## Bundle Contents

A bundle archive (typically a `.tar.gz`) may contain the following recognized file types:

| File Extension / Name | Constant | Content |
|-----------------------|----------|---------|
| `.rego` | `RegoExt` | Rego policy source files |
| `/policy.wasm` | `WasmFile` | Compiled WebAssembly module |
| `/plan.json` | `PlanFile` | Compiled plan (IR) |
| `/.manifest` | `ManifestExt` | Metadata: revision, roots, rego version |
| `/signatures.json` | `SignaturesFile` | JWTs covering file digests |

All constants are declared in [bundle/bundle.go:16-26]().

The `Manifest` type records metadata such as the bundle revision and owned roots [bundle/bundle.go:55-57](). The `DefaultSizeLimitBytes` constant caps individual file sizes during reading [bundle/bundle.go:23]().

---

## Loading and Activating Bundles

### Bundle Loading
The `loader` package provides high-level entry points for assembling bundles from various sources [loader/loader.go:5-16]():
- `FileLoader.AsBundle(path)` — loads a path as a bundle (tarball or directory) [loader/loader.go:100-102]().
- `AllRegos(paths)` — loads only `.rego` files into a `Result` [loader/loader.go:106-110]().
- `GetBundleDirectoryLoader(path)` — returns a loader for files in a directory [loader/loader.go:45-47]().

A `Reader` is used to finalize the loading process:
- `NewCustomReader(loader)` — preferred; uses a `DirectoryLoader` implementation [bundle/bundle.go:85-87]().

### Bundle Activation
Once loaded, a bundle is "activated" into the OPA storage layer using the `bundle.Activate` function [bundle/store.go:90-92](). This process:
1. Loads policies and data into the `storage.Store`.
2. Records the manifest in storage at `BundlesBasePath` [bundle/store.go:16-17]().
3. Compiles the policies using the provided `ast.Compiler`.

---

## Writing and Merging Bundles

### Writing
`NewWriter(w io.Writer)` returns a `Writer` that serializes a `Bundle` to a gzipped tar stream [bundle/bundle.go:98-100]().

### Merging
When OPA receives multiple bundle sources, it can merge them into a single result:
- `Merge(bundles []*Bundle)` — Merges bundles using `DefaultRegoVersion` [bundle/bundle.go:106-108]().
- `MergeWithRegoVersion(bundles, regoVersion, usePath)` — Merges and sets per-file rego version annotations in the result manifest [bundle/bundle.go:118-124]().

Conflict detection for merging relies on root path analysis:
- `RootPathsOverlap(pathA, pathB string) bool` [bundle/bundle.go:127-129]().
- `RootPathsContain(roots []string, path string) bool` [bundle/bundle.go:132-134]().

---

## Runtime Distribution via Plugin

The `plugins/bundle` package houses the runtime bundle management plugin [plugins/bundle/plugin.go:18-19]().

**Bundle plugin activation flow:**

```mermaid
sequenceDiagram
    participant "plugins/bundle.Plugin" as P
    participant "download.Downloader" as D
    participant "bundle.Bundle" as B
    participant "storage.Store" as S

    P->>D: "Start() — begin polling"
    D-->>P: "Update{Bundle: b}"
    P->>P: "Verify signatures (if configured)"
    P->>S: "Activate(ActivateOpts{Bundles: b})"
    S-->>P: "Success"
    loop "Polling Interval"
        D-->>P: "Next Update"
    end
```

Sources: [plugins/bundle/plugin.go:17-31](), [download/download.go:16-27](), [bundle/store.go:90-92]()

### Plugin Configuration
The `Config` type ([plugins/bundle/config.go:40]()) maps bundle names to `Source` objects. Each `Source` ([plugins/bundle/config.go:43]()) defines where and how to download bundles from remote services.

Configuration is parsed via:
- `ParseBundlesConfig(config, services)` — Parse the modern `bundles:` config map [plugins/bundle/config.go:23-25]().
- `NewConfigBuilder()` — Fluent builder for constructing `Config` [plugins/bundle/config.go:28-30]().

---

## Download Mechanism

The `download` package provides the low-level HTTP polling mechanism.

`New(config Config, client rest.Client, path string)` creates a `Downloader` [download/download.go:25-27](). The downloader:
1. Issues HTTP GET requests against the configured `path`.
2. Emits `Update` values containing either a `*Bundle` or an `Error` [download/download.go:16-22]().
3. Respects cache headers (like ETags) to minimize bandwidth.

---

## Rego Version Handling

Every bundle reader applies a `RegoVersion` so that `.rego` files are parsed with the correct language rules. `NewReader` and `NewCustomReader` in [bundle/bundle.go:79-87]() apply `ast.DefaultRegoVersion`. 

When loading via the `loader` package, `NewFileLoader()` also defaults to `ast.DefaultRegoVersion` [loader/loader.go:39-41](). If specific versions are required for individual files, they can be specified in the `.manifest` or via `RegoWithOpts` [loader/loader.go:118-124]().

---

# Page: Bundle Structure

# Bundle Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundle/bundle.go](bundle/bundle.go)
- [bundle/bundle_test.go](bundle/bundle_test.go)
- [bundle/file.go](bundle/file.go)
- [bundle/filefs.go](bundle/filefs.go)
- [capabilities/capabilities.go](capabilities/capabilities.go)
- [download/download.go](download/download.go)
- [loader/errors.go](loader/errors.go)
- [loader/loader.go](loader/loader.go)
- [loader/loader_test.go](loader/loader_test.go)
- [plugins/bundle/config.go](plugins/bundle/config.go)
- [plugins/bundle/plugin.go](plugins/bundle/plugin.go)
- [plugins/bundle/status.go](plugins/bundle/status.go)
- [v1/bundle/filefs.go](v1/bundle/filefs.go)
- [v1/bundle/filefs_test.go](v1/bundle/filefs_test.go)
- [v1/capabilities/capabilities.go](v1/capabilities/capabilities.go)
- [v1/capabilities/capabilities_test.go](v1/capabilities/capabilities_test.go)
- [v1/topdown/http_fixup.go](v1/topdown/http_fixup.go)
- [v1/topdown/http_fixup_darwin.go](v1/topdown/http_fixup_darwin.go)

</details>



This document describes the structure and format of OPA bundles, which are the primary mechanism for packaging and distributing policies, data, and compiled artifacts. Bundles are typically distributed as gzipped tar archives (`.tar.gz`) containing policies, data, metadata, and optional signatures.

For information about loading bundles from disk or remote sources, see [Bundle Loading](#8.2). For details on downloading and updating bundles, see [Bundle Distribution](#8.3). For signature verification, see [Bundle Verification](#8.4).

## Bundle Format Overview

A bundle is a structured archive containing policies, data, and metadata organized in a specific format. Bundles serve as the distribution unit for OPA policy and data, enabling consistent deployment across environments.

**Bundle archive file layout** — file names correspond to constants defined in [bundle/bundle.go:16-26]():

```mermaid
graph TB
    Archive["Bundle Archive (.tar.gz)"]
    Manifest["ManifestExt = \".manifest\""]
    Policies["RegoExt = \".rego\" (policy files)"]
    Data["data.json / data.yaml (data files)"]
    Wasm["WasmFile = \"policy.wasm\""]
    Plan["PlanFile = \"plan\""]
    Signatures["SignaturesFile = \".signatures.json\""]

    Archive --> Manifest
    Archive --> Policies
    Archive --> Data
    Archive --> Wasm
    Archive --> Plan
    Archive --> Signatures

    Manifest --> Revision["revision: string"]
    Manifest --> Roots["roots: []string"]
    Manifest --> Metadata["metadata: map"]
    Manifest --> WasmResolvers["wasm_resolvers: []WasmResolver"]
    Manifest --> FileRegoVersions["file_rego_versions: map"]

    Policies --> ModuleFile["ModuleFile struct"]
    Data --> Raw["Raw struct"]
    Wasm --> WasmModuleFile["WasmModuleFile struct"]
    Plan --> PlanModuleFile["PlanModuleFile struct"]
    Signatures --> SignaturesConfig["SignaturesConfig struct"]
```

Sources: [bundle/bundle.go:16-26](), [bundle/bundle.go:28-73]()

## Core Bundle Constants

OPA defines standard file extensions and names for bundle components:

| Constant | Value | Description |
|----------|-------|-------------|
| `RegoExt` | `.rego` | File extension for Rego policy files |
| `WasmFile` | `policy.wasm` | Standard name for compiled WASM module |
| `PlanFile` | `plan` | Standard name for compiled plan module |
| `ManifestExt` | `.manifest` | File extension for bundle manifest |
| `SignaturesFile` | `.signatures.json` | Standard name for signature file |
| `DefaultSizeLimitBytes` | 1GB | Default size limit for bundles |
| `DeltaBundleType` | `"delta"` | Identifier for incremental update bundles |
| `SnapshotBundleType` | `"snapshot"` | Identifier for full state replacement bundles |

**Sources:** [bundle/bundle.go:16-26]()

## Bundle Type Definition

The `Bundle` type (re-exported as `v1.Bundle`) represents a loaded bundle and all its components. All types below are aliases defined in [bundle/bundle.go:28-73]() pointing to their canonical implementations in the `v1/bundle` package.

**Bundle type hierarchy** — maps Go type names to their fields and relationships:

```mermaid
classDiagram
    class Bundle {
        +Manifest Manifest
        +[]ModuleFile Modules
        +[]Raw Data
        +[]WasmModuleFile Wasm
        +[]PlanModuleFile Plan
        +Patch Patch
        +string Etag
    }

    class Manifest {
        +string Revision
        +[]string Roots
        +map~string~interface Metadata
        +[]WasmResolver WasmResolvers
        +map~string~int FileRegoVersions
        +int RegoVersion
    }

    class ModuleFile {
        +string Path
        +string URL
        +ast.Module Parsed
        +[]byte Raw
    }

    class WasmModuleFile {
        +string Path
        +string URL
        +[]byte Raw
        +[]WasmResolver Entrypoints
    }

    class WasmResolver {
        +string Entrypoint
        +ast.Ref Ref
    }

    class PlanModuleFile {
        +string Path
        +string URL
        +[]byte Raw
    }

    class Raw {
        +string Path
        +[]byte Value
    }

    class Patch {
        +[]PatchOperation Data
    }

    class PatchOperation {
        +string Op
        +ast.Ref Path
        +interface Value
    }

    Bundle --> Manifest
    Bundle --> ModuleFile : "Modules []ModuleFile"
    Bundle --> WasmModuleFile : "Wasm []WasmModuleFile"
    Bundle --> PlanModuleFile : "Plan []PlanModuleFile"
    Bundle --> Raw : "Data []Raw"
    Bundle --> Patch
    Manifest --> WasmResolver
    WasmModuleFile --> WasmResolver
    Patch --> PatchOperation
```

Sources: [bundle/bundle.go:28-73]()

## Manifest File Structure

The manifest file (`.manifest`) contains metadata about the bundle including revision information, root paths, and WASM module configuration.

### Manifest Fields

| Field | Type | Description |
|-------|------|-------------|
| `revision` | `string` | Bundle revision identifier for tracking updates |
| `roots` | `[]string` | Root paths defining the namespace scope of the bundle |
| `metadata` | `map[string]interface{}` | Arbitrary metadata key-value pairs |
| `wasm_resolvers` | `[]WasmResolver` | Mappings from WASM modules to entrypoint references |
| `file_rego_versions` | `map[string]RegoVersion` | Per-file Rego version overrides |
| `rego_version` | `int` | The default Rego version for the bundle |

The manifest enables OPA to validate bundle contents, track versions, and configure WASM module execution. The `roots` field is particularly important as it defines which portion of the data namespace the bundle controls.

**Sources:** [bundle/bundle.go:55-57](), [bundle/bundle.go:102-124]()

## Policy Files

Policy files contain Rego source code and are identified by the `RegoExt` (`.rego`) extension. Each policy file in a bundle is represented by a `ModuleFile` struct:

| Field | Type | Description |
|-------|------|-------------|
| `Path` | `string` | File path within the bundle archive |
| `URL` | `string` | Unique identifier used as module reference |
| `Parsed` | `*ast.Module` | Parsed Abstract Syntax Tree (see page [Abstract Syntax Tree (AST)](#2.2)) |
| `Raw` | `[]byte` | Original source text |

The `Parsed` field is populated during bundle loading from the raw source bytes. The `URL` is used as the module identifier when compiling. Bundle readers default to `ast.DefaultRegoVersion` unless specified otherwise [bundle/bundle.go:78-87]().

Sources: [bundle/bundle.go:62-63](), [bundle/bundle.go:80-81]()

## Data Files

Data files provide base documents loaded into OPA's storage layer. They can be in JSON or YAML format and are represented by the `Raw` type:

| Field | Type | Description |
|-------|------|-------------|
| `Path` | `string` | Path within the bundle (determines storage location) |
| `Value` | `[]byte` | Raw JSON or YAML bytes |

Data files are loaded at the storage path derived from their location in the bundle tree. For example, a file at `/authz/users.json` inside a bundle with root `authz` would be stored at `data.authz.users`.

Sources: [bundle/bundle.go:31-32]()

## Compiled Artifacts

Bundles can contain pre-compiled artifacts for faster evaluation or restricted execution environments.

### WASM Modules (`WasmModuleFile`)

The file named by the `WasmFile` constant (`policy.wasm`) contains a compiled WebAssembly module:

| Field | Type | Description |
|-------|------|-------------|
| `Path` | `string` | Location of the WASM file in the bundle |
| `URL` | `string` | Unique identifier for the module |
| `Raw` | `[]byte` | Raw WASM binary |
| `Entrypoints` | `[]WasmResolver` | Exported entrypoints mapped to Rego refs |

Each `WasmResolver` maps an `Entrypoint` string to an `ast.Ref` that OPA uses to route query evaluation to the WASM module [bundle/bundle.go:59-60](). See page [WebAssembly Support](#6) for the full WebAssembly pipeline.

Sources: [bundle/bundle.go:59-66]()

### Plan Modules (`PlanModuleFile`)

The file named by the `PlanFile` constant (`plan`) contains an opaque compiled plan:

| Field | Type | Description |
|-------|------|-------------|
| `Path` | `string` | Location of the plan file |
| `URL` | `string` | Unique identifier |
| `Raw` | `[]byte` | Opaque binary plan data |

Plan modules are currently treated as opaque blobs. The comment in [bundle/bundle.go:68-73]() notes that future versions may inject entrypoints to allow in-process execution.

Sources: [bundle/bundle.go:68-73]()

## Signature File Structure

The file named by `SignaturesFile` (`.signatures.json`) contains JWT signatures that verify bundle authenticity. See page [Bundle Verification](#8.4) for verification details.

**Signature types and relationships** (code entities: `SignaturesConfig`, `DecodedSignature`, `FileInfo`):

```mermaid
graph TB
    SignaturesFile["SignaturesFile = \".signatures.json\""]
    SignaturesConfig["SignaturesConfig\n([]string of JWTs)"]
    DecodedSignature["DecodedSignature\n(decoded JWT payload)"]
    Files["files: []FileInfo"]
    FileInfo["FileInfo"]

    SignaturesFile --> SignaturesConfig
    SignaturesConfig --> DecodedSignature
    DecodedSignature --> Files
    Files --> FileInfo

    FileInfo --> Name["name: string (file path)"]
    FileInfo --> Hash["hash: string (digest)"]
    FileInfo --> Algorithm["algorithm: string (hash alg)"]
```

`FileInfo` is constructed using `NewFile(name, hash, alg string) FileInfo` ([bundle/bundle.go:51-53]()).

Sources: [bundle/bundle.go:41-53]()

## Bundle Types

OPA supports two bundle types controlled by the constants `SnapshotBundleType` and `DeltaBundleType`:

| Constant | Description |
|----------|-------------|
| `SnapshotBundleType` | Complete bundle replacing all policies and data within its roots [bundle/bundle.go:25]() |
| `DeltaBundleType` | Incremental update expressed as a `Patch` on the existing state [bundle/bundle.go:24]() |

Delta bundles carry a `Patch` field on the `Bundle` struct containing `PatchOperation` entries:

| `PatchOperation` field | Type | Description |
|------------------------|------|-------------|
| `Op` | `string` | One of `add`, `remove`, `replace` |
| `Path` | `ast.Ref` | Target document path |
| `Value` | `interface{}` | New value (for `add`/`replace`) |

Sources: [bundle/bundle.go:24-25](), [bundle/bundle.go:34-39]()

## File Organization

### `DirectoryLoader` Interface

`DirectoryLoader` is the abstraction used by `Reader` to iterate over bundle files, regardless of whether they come from a directory on disk or a tar archive.

**`DirectoryLoader` implementations and how to construct them** (code-level bridge):

```mermaid
graph TB
    DirectoryLoader["DirectoryLoader (interface)"]
    Descriptor["Descriptor\n(Path, URL, io.Reader)"]
    NewDescriptor["NewDescriptor(url, path, reader)"]

    NewDirectoryLoader["bundle.NewDirectoryLoader(root string)\n→ filesystem directory"]
    NewTarballLoaderWithBaseURL["bundle.NewTarballLoaderWithBaseURL(r io.Reader, baseURL string)\n→ .tar.gz archive"]
    GetBundleDirectoryLoader["loader.GetBundleDirectoryLoader(path string)\n→ auto-detects dir or tarball"]
    GetBundleDirectoryLoaderFS["loader.GetBundleDirectoryLoaderFS(fsys fs.FS, path, filter)\n→ fs.FS source"]
    NewFSLoader["bundle.NewFSLoader(filesystem fs.FS)\n→ fs.FS implementation"]

    NewDirectoryLoader --> DirectoryLoader
    NewTarballLoaderWithBaseURL --> DirectoryLoader
    GetBundleDirectoryLoader --> DirectoryLoader
    GetBundleDirectoryLoaderFS --> DirectoryLoader
    NewFSLoader --> DirectoryLoader
    DirectoryLoader --> Descriptor
    NewDescriptor --> Descriptor
```

Each `Descriptor` exposes `Path`, `URL`, and implements `io.Reader` so the `Reader` can stream file contents without loading everything into memory at once [bundle/file.go:10-16]().

Sources: [bundle/file.go:10-50](), [loader/loader.go:44-59](), [bundle/filefs.go:9-19]()

### `PathFormat`

The `PathFormat` type controls how paths in `Descriptor` objects are interpreted:

| Constant | Description |
|----------|-------------|
| `Chrooted` | Paths are relative to a root directory |
| `SlashRooted` | Paths begin with `/` |
| `Passthrough` | Paths are used as-is |

Sources: [bundle/file.go:18-24]()

## Bundle Reading and Writing

### Reading Bundles

The `Reader` type handles bundle deserialization. Two constructors are available:

| Constructor | Use case |
|-------------|----------|
| `NewReader(r io.Reader)` | Deprecated; reads a `.tar.gz` archive from an `io.Reader`. Applies `ast.DefaultRegoVersion` [bundle/bundle.go:78-81](). |
| `NewCustomReader(loader DirectoryLoader)` | Preferred; accepts any `DirectoryLoader` implementation. Defaults to `ast.DefaultRegoVersion` [bundle/bundle.go:85-87](). |

**Bundle reading flow** (constructor → loader → output type):

```mermaid
graph LR
    ioReader["io.Reader (.tar.gz)"]
    loader["DirectoryLoader"]
    NewReader["NewReader(io.Reader)"]
    NewCustomReader["NewCustomReader(loader DirectoryLoader)"]
    Reader["bundle.Reader"]
    Read["Reader.Read()"]
    Bundle["*Bundle"]

    ioReader --> NewReader
    loader --> NewCustomReader
    NewReader --> Reader
    NewCustomReader --> Reader
    Reader --> Read
    Read --> Bundle
```

Sources: [bundle/bundle.go:76-87]()

### Writing Bundles

The `Writer` type serializes a `Bundle` to a gzipped tar archive:

| Entry point | Description |
|-------------|-------------|
| `NewWriter(w io.Writer) *Writer` | Returns a new writer targeting `w` [bundle/bundle.go:98-100]() |
| `Write(w io.Writer, bundle Bundle) error` | Deprecated convenience wrapper [bundle/bundle.go:90-92]() |

The writer streams each bundle component (manifest, modules, data, WASM, plan, signatures) as individual tar entries.

Sources: [bundle/bundle.go:89-100]()

## Bundle Merging

Multiple bundles are combined via `Merge` or `MergeWithRegoVersion`:

| Function | Signature | Notes |
|----------|-----------|-------|
| `Merge` | `([]*Bundle) (*Bundle, error)` | Uses `ast.DefaultRegoVersion` [bundle/bundle.go:106-108]() |
| `MergeWithRegoVersion` | `([]*Bundle, ast.RegoVersion, usePath bool) (*Bundle, error)` | Explicit version; `usePath` controls whether per-file version uses `ModuleFile.Path` or `ModuleFile.URL` [bundle/bundle.go:118-124]() |

The merge operation validates that no bundle roots overlap (using `RootPathsOverlap`), then combines modules, data, WASM, and plan artifacts into a single `Bundle`. Per-file `RegoVersion` overrides from each source bundle's `Manifest.FileRegoVersions` are preserved in the result.

Sources: [bundle/bundle.go:102-124]()

## Root Path Management

Bundle roots define namespace ownership:

| Function | Purpose |
|----------|---------|
| `RootPathsOverlap(pathA, pathB)` | Check if two root paths overlap [bundle/bundle.go:127-129]() |
| `RootPathsContain(roots, path)` | Check if a path is within any root [bundle/bundle.go:131-133]() |

Root path overlaps are detected to prevent bundles from conflicting over the same data namespace. For example, roots `/a/b` and `/a/b/c` would overlap, while `/a/b` and `/a/c` would not.

**Sources:** [bundle/bundle.go:126-134]()

## Size Limits

The `DefaultSizeLimitBytes` constant (1GB) defines the default maximum bundle size. This limit prevents resource exhaustion when loading bundles. The actual size limit can be configured when creating a bundle reader.

**Sources:** [bundle/bundle.go:23]()

---

# Page: Bundle Loading

# Bundle Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundle/bundle.go](bundle/bundle.go)
- [bundle/bundle_test.go](bundle/bundle_test.go)
- [download/download.go](download/download.go)
- [internal/pathwatcher/utils.go](internal/pathwatcher/utils.go)
- [internal/pathwatcher/utils_test.go](internal/pathwatcher/utils_test.go)
- [loader/errors.go](loader/errors.go)
- [loader/loader.go](loader/loader.go)
- [loader/loader_test.go](loader/loader_test.go)
- [plugins/bundle/config.go](plugins/bundle/config.go)
- [plugins/bundle/plugin.go](plugins/bundle/plugin.go)
- [plugins/bundle/status.go](plugins/bundle/status.go)
- [v1/bundle/bundle_ext_test.go](v1/bundle/bundle_ext_test.go)
- [v1/loader/loader.go](v1/loader/loader.go)
- [v1/loader/loader_test.go](v1/loader/loader_test.go)

</details>



This page documents the bundle loading subsystem: how OPA reads policies and data from the filesystem and tarballs into in-memory `Bundle` and `Result` structures. It covers the `bundle` package's `DirectoryLoader` and `Reader` types, and the `loader` package's `FileLoader` and related utilities.

For how bundles are transmitted over the network and activated at runtime, see [Bundle Distribution](#8.3). For the `Bundle` struct itself and what it contains, see [Bundle Structure](#8.1). For bundle signing and verification, see [Bundle Verification](#8.4).

---

## Architecture Overview

Bundle loading spans two packages: `bundle` (low-level iteration and parsing) and `loader` (higher-level file discovery and conversion).

**Loading Pipeline: from source to Bundle**

```mermaid
flowchart TD
    src1["Filesystem directory"]
    src2["Gzipped tarball (io.Reader)"]
    src3["fs.FS"]

    DL["DirectoryLoader\n(bundle/file.go)"]
    CR["NewCustomReader\n(bundle/bundle.go)"]
    R["Reader.Read()"]
    B["Bundle struct\n(bundle/bundle.go)"]

    FL["FileLoader\n(loader/loader.go)"]
    Res["Result struct\n(loader/loader.go)"]
    RF["RegoFile\n(loader/loader.go)"]

    src1 --> |"NewDirectoryLoader()"| DL
    src2 --> |"NewTarballLoaderWithBaseURL()"| DL
    src3 --> |"GetBundleDirectoryLoaderFS()"| DL

    DL --> CR
    CR --> R
    R --> B

    DL --> |"FileLoader.AsBundle()"| FL
    FL --> Res
    FL --> |"Rego()/RegoWithOpts()"| RF
```

Sources: [bundle/bundle.go:75-87](), [loader/loader.go:37-124]()

---

## DirectoryLoader — File Iteration Interface

`DirectoryLoader` is the central abstraction for iterating over files in a bundle source. It is defined in `bundle/file.go` and is implemented for source types like local directories and tarballs.

```mermaid
classDiagram
    class DirectoryLoader {
        <<interface>>
        +NextFile() (*Descriptor, error)
    }
    class Descriptor {
        +URL string
        +Path string
        +Reader io.Reader
    }
    class directoryLoader {
        root string
    }
    class tarballLoader {
        reader io.Reader
        baseURL string
    }

    DirectoryLoader <|.. directoryLoader : "NewDirectoryLoader()"
    DirectoryLoader <|.. tarballLoader : "NewTarballLoaderWithBaseURL()"
    DirectoryLoader --> Descriptor : "yields"
```

Sources: [bundle/bundle.go:85-87](), [loader/loader.go:45-59]()

### Implementations

| Constructor | Source | Notes |
|---|---|---|
| `GetBundleDirectoryLoader(path string)` | Local filesystem | Returns a `DirectoryLoader` for the given path. [loader/loader.go:45-47]() |
| `GetBundleDirectoryLoaderFS(fsys, path, filter)` | `fs.FS` | Returns a `DirectoryLoader` using a virtual filesystem. [loader/loader.go:57-59]() |

---

## Bundle Reader — Assembling a Bundle

The `Reader` type (aliased from `v1/bundle.Reader`) consumes a `DirectoryLoader` and assembles a `Bundle` struct by parsing `.rego` files, reading `data.json`, loading `.wasm` modules, and reading the `.manifest` file.

### Constructors

| Function | Description |
|---|---|
| `NewReader(r io.Reader)` | **Deprecated.** Wraps an `io.Reader` in a tarball loader then creates a `Reader` with the default Rego version. [bundle/bundle.go:78-81]() |
| `NewCustomReader(loader DirectoryLoader)` | Preferred. Accepts any `DirectoryLoader` and applies the default Rego version. [bundle/bundle.go:85-87]() |

### Reading Flow

**Sequence: NewCustomReader → Read()**

```mermaid
sequenceDiagram
    participant caller as "Caller"
    participant NCR as "NewCustomReader()"
    participant R as "Reader"
    participant DL as "DirectoryLoader"
    participant B as "Bundle"

    caller->>NCR: "pass DirectoryLoader"
    NCR->>R: "configure Reader"
    caller->>R: "Read()"
    loop "for each file"
        R->>DL: "NextFile()"
        DL-->>R: "*Descriptor"
        R->>R: "dispatch by extension (.rego / data.json / .wasm / .manifest)"
    end
    R->>B: "assemble and return Bundle"
    B-->>caller: "*Bundle, error"
```

Sources: [bundle/bundle.go:75-87](), [bundle/bundle_test.go:57-61]()

---

## FileLoader — Higher-Level File Loading

The `FileLoader` interface ([loader/loader.go:34-36]()) is the primary entry point for loading arbitrary collections of Rego files and data documents from the local filesystem. It is more flexible than `NewCustomReader` when you need to load loose files rather than a structured bundle.

```mermaid
classDiagram
    class FileLoader {
        <<interface>>
        +All(paths []string) (*Result, error)
        +Filtered(paths []string, filter Filter) (*Result, error)
        +AsBundle(path string) (*Bundle, error)
        +WithRegoVersion(v ast.RegoVersion) FileLoader
        +WithProcessAnnotation(bool) FileLoader
    }
    class Result {
        +Modules map~string~*RegoFile~
        +Documents map~string~any~
    }
    class RegoFile {
        +Name string
        +Parsed *ast.Module
        +Raw []byte
    }

    FileLoader --> Result
    Result --> RegoFile
```

Sources: [loader/loader.go:19-41](), [v1/loader/loader.go:33-75]()

### FileLoader Methods

| Method | Description |
|---|---|
| `All(paths []string)` | Loads all supported files (Rego + data) from the given paths recursively. [v1/loader/loader.go:212-214]() |
| `Filtered(paths []string, filter Filter)` | Same as `All`, but applies a `Filter` to exclude files. [v1/loader/loader.go:217-219]() |
| `AsBundle(path string)` | Loads a path as a `*bundle.Bundle`. A tarball is treated as a tarball bundle; a directory is treated as an unzipped bundle tree. [v1/loader/loader.go:95]() |

### Filter

`Filter` is a function type that controls which files are excluded during loading:

```go
type Filter = v1.Filter
```

If `Filter` returns `true`, the file or directory is excluded. The built-in helper `GlobExcludeName(pattern string, minDepth int)` returns a `Filter` that excludes files whose names match a shell-glob pattern at or below `minDepth`. ([loader/loader.go:30-32]())

---

## Convenience Functions

The `loader` package exposes several convenience functions. Most are thin wrappers over `NewFileLoader()`.

| Function | Status | Description |
|---|---|---|
| `All(paths []string)` | Deprecated | Calls `NewFileLoader().Filtered(paths, nil)`. [loader/loader.go:82-84]() |
| `Filtered(paths, filter)` | Deprecated | Calls `NewFileLoader().Filtered(paths, filter)`. [loader/loader.go:91-93]() |
| `AsBundle(path)` | Deprecated | Calls `NewFileLoader().AsBundle(path)`. [loader/loader.go:100-102]() |
| `AllRegos(paths []string)` | Active | Loads only `.rego` files; non-directory, non-`.rego` files are filtered out. [loader/loader.go:106-110]() |
| `Rego(path)` | Deprecated | Calls `RegoWithOpts` with default `ParserOptions`. [loader/loader.go:113-115]() |
| `RegoWithOpts(path, opts)` | Active | Returns a single `*RegoFile` from the given path. [loader/loader.go:118-124]() |

---

## Path Utilities

The `loader` package also includes utilities for path manipulation:

| Function | Description |
|---|---|
| `CleanPath(path)` | Returns the normalized version of a path that can be used as an identifier. [loader/loader.go:127-129]() |
| `Paths(path, recurse)` | Returns a sorted list of files at `path`; if `recurse` is true, walks subdirectories. [loader/loader.go:134-136]() |
| `Dirs(paths)` | Resolves filepaths to directories. It will return a list of unique directories. [loader/loader.go:140-142]() |
| `SplitPrefix(path)` | Splits a path of the form `prefix:filepath` into a document prefix slice and file path. [loader/loader.go:146-148]() |

---

## Rego Version Handling

Both `NewReader` and `NewCustomReader` automatically apply `ast.DefaultRegoVersion` when parsing Rego files ([bundle/bundle.go:79-87]()). Similarly, `NewFileLoader` applies `ast.DefaultRegoVersion` ([loader/loader.go:39-41]()).

`RegoWithOpts` accepts explicit `ast.ParserOptions` including `RegoVersion`. If `RegoVersion` is `ast.RegoUndefined`, it is set to `ast.DefaultRegoVersion` before parsing ([loader/loader.go:118-124]()).

The bundle's `.manifest` file may declare a `rego_version` that overrides the default for all (or specific) files in the bundle. The `Reader` respects this when it is present.

Sources: [bundle/bundle.go:79-87](), [loader/loader.go:39-41](), [loader/loader.go:118-124](), [bundle/bundle_test.go:14-84]()

---

## Error Handling

The `loader` package defines `Errors` ([loader/errors.go:1-13]()) as a wrapper for multiple simultaneous loader errors. When loading multiple files, all parse/read errors are collected and returned together rather than stopping at the first failure.

Sources: [loader/errors.go:1-13]()

---

## Key Type Summary

```mermaid
flowchart LR
    subgraph "bundle package"
        DL["DirectoryLoader\n(interface)"]
        R["Reader\n(bundle/bundle.go)"]
        B["Bundle\n(bundle/bundle.go)"]
    end

    subgraph "loader package"
        FL["FileLoader\n(loader/loader.go)"]
        Res["Result\n(loader/loader.go)"]
        RF["RegoFile\n(loader/loader.go)"]
        Filt["Filter\n(loader/loader.go)"]
    end

    R --> |"consumes"| DL
    R --> |"produces"| B
    FL --> |"produces"| Res
    FL --> |"produces"| RF
    FL --> |"accepts"| Filt
    FL --> |"produces"| B
```

Sources: [bundle/bundle.go:28-87](), [loader/loader.go:19-41]()

| Type | Package | Role |
|---|---|---|
| `DirectoryLoader` | `bundle` | Interface for iterating files from a source. |
| `Reader` | `bundle` | Assembles a `Bundle` from a `DirectoryLoader`. [bundle/bundle.go:76]() |
| `Bundle` | `bundle` | In-memory representation of a loaded bundle. [bundle/bundle.go:29]() |
| `FileLoader` | `loader` | High-level loader for arbitrary paths. [loader/loader.go:36]() |
| `Result` | `loader` | Collected modules and data from `FileLoader`. [loader/loader.go:19]() |
| `RegoFile` | `loader` | A single parsed `.rego` file. [loader/loader.go:22]() |
| `Filter` | `loader` | Predicate function for excluding files. [loader/loader.go:26]() |
| `Errors` | `loader` | Aggregated collection of load errors. [loader/errors.go:12]() |

---

# Page: Bundle Distribution

# Bundle Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundle/bundle.go](bundle/bundle.go)
- [bundle/bundle_test.go](bundle/bundle_test.go)
- [docs/docs/ir.md](docs/docs/ir.md)
- [docs/docs/management-bundles/index.md](docs/docs/management-bundles/index.md)
- [docs/docs/management-discovery.md](docs/docs/management-discovery.md)
- [docs/docs/ocp/api-reference.md](docs/docs/ocp/api-reference.md)
- [docs/docs/ocp/authentication.md](docs/docs/ocp/authentication.md)
- [docs/docs/ocp/concepts.md](docs/docs/ocp/concepts.md)
- [docs/docs/ocp/configuration.md](docs/docs/ocp/configuration.md)
- [docs/docs/ocp/guide-deploy-as-a-service.md](docs/docs/ocp/guide-deploy-as-a-service.md)
- [docs/docs/ocp/index.md](docs/docs/ocp/index.md)
- [docs/docs/v0-upgrade/index.md](docs/docs/v0-upgrade/index.md)
- [docs/projects/regal/configuration/ignore-rules.md](docs/projects/regal/configuration/ignore-rules.md)
- [docs/src/lib/sidebar-auto.js](docs/src/lib/sidebar-auto.js)
- [download/download.go](download/download.go)
- [download/oci_download.go](download/oci_download.go)
- [download/oci_downloader.go](download/oci_downloader.go)
- [loader/errors.go](loader/errors.go)
- [loader/loader.go](loader/loader.go)
- [loader/loader_test.go](loader/loader_test.go)
- [plugins/bundle/config.go](plugins/bundle/config.go)
- [plugins/bundle/plugin.go](plugins/bundle/plugin.go)
- [plugins/bundle/status.go](plugins/bundle/status.go)

</details>



This page describes the mechanisms and code entities involved in distributing policy bundles to OPA instances. Bundle distribution enables centralized policy management and consistent policy enforcement across distributed OPA deployments. For details on bundle structure, see page [8.1], and for bundle loading, see page [8.2].

## Overview of Bundle Distribution

OPA supports automated, periodic, or manual retrieval of policy bundles from remote sources. The primary transport is HTTP, with OCI registry support also available. This allows OPA to keep policy and data current without restarts.

### High-Level Distribution Flow

**Diagram: Bundle distribution from a remote service to multiple OPA instances**

```mermaid
flowchart LR
    subgraph "Remote_Bundle_Service"
        "HTTPEndpoint"["HTTP/OCI Endpoint"]
    end

    subgraph "OPA_Instance_A"
        "PluginA"["bundle.Plugin"]
        "DownloaderA"["download.Downloader"]
        "StorageA"["storage.Store"]
        "PluginA" --> "DownloaderA"
        "DownloaderA" --> "StorageA"
    end

    subgraph "OPA_Instance_B"
        "PluginB"["bundle.Plugin"]
        "DownloaderB"["download.Downloader"]
        "StorageB"["storage.Store"]
        "PluginB" --> "DownloaderB"
        "DownloaderB" --> "StorageB"
    end

    "HTTPEndpoint" -- "HTTP GET (tarball)" --> "DownloaderA"
    "HTTPEndpoint" -- "HTTP GET (tarball)" --> "DownloaderB"
```

Sources: [plugins/bundle/plugin.go:17-31](), [download/download.go:18-27]()

## Bundle Distribution Architecture

Bundle distribution is implemented as a plugin. The following code entities coordinate download, verification, and activation.

**Diagram: Code entities involved in bundle distribution**

```mermaid
flowchart TD
    "Manager"["plugins.Manager"]
    "BundlePlugin"["plugins/bundle.Plugin"]
    "BundleConfig"["plugins/bundle.Config"]
    "Source"["plugins/bundle.Source"]
    "Loader"["plugins/bundle.Loader"]
    "Downloader"["download.Downloader"]
    "Update"["download.Update"]
    "RestClient"["rest.Client"]
    "BundleStore"["storage.Store"]

    "Manager" --> "BundlePlugin"
    "BundleConfig" --> "BundlePlugin"
    "BundleConfig" --> "Source"
    "Source" -- "per-source" --> "Downloader"
    "Downloader" -- "uses" --> "RestClient"
    "Downloader" -- "emits" --> "Update"
    "BundlePlugin" -- "implements" --> "Loader"
    "BundlePlugin" -- "activates_into" --> "BundleStore"
```

Sources: [plugins/bundle/plugin.go:15-31](), [plugins/bundle/config.go:33-44](), [download/download.go:16-27](), [download/oci_download.go:12-14]()

**Process Summary:**

1. `Plugin` ([plugins/bundle/plugin.go:18]()) is registered with `plugins.Manager` and initialized with a `Config` ([plugins/bundle/config.go:40]()).
2. Each bundle source defined in `Config` has a corresponding `Source` ([plugins/bundle/config.go:43]()) and a `download.Downloader` ([download/download.go:22]()).
3. `Downloader` is constructed via `download.New(config Config, client rest.Client, path string)` ([download/download.go:25-27]()).
4. On each download cycle, `Downloader` emits a `download.Update` ([download/download.go:16]()) to the plugin with the fetched bundle or an error.
5. The plugin verifies and activates the bundle into `storage.Store`.

## Bundle Service API

OPA expects the bundle service to expose an HTTP endpoint serving bundles as gzipped tarballs.

### Request and Response

- **Request:** OPA constructs a GET request to the resource path defined in the bundle `Source` ([plugins/bundle/config.go:43]()).
- **Response:** The server should respond with `application/gzip` ([docs/docs/management-bundles/index.md:83-86]()). The `Downloader` constructs a `download.Update` ([download/download.go:16]()) from the response. If the server returns an error, `Update` contains an `HTTPError` ([download/download.go:29]()).

### Caching and Long Polling

- **Caching:** OPA uses the `Etag` header and `If-None-Match` for conditional requests to reduce bandwidth ([docs/docs/management-bundles/index.md:158-164]()).
- **HTTP Long Polling:** OPA supports long polling to reduce latency and overhead, where the server defers the response until an update is available ([docs/docs/management-bundles/index.md:175-179]()).

### OCI Registry Support

OPA supports retrieving bundles from OCI registries using `download.NewOCI` ([download/oci_download.go:12-14]()). This allows bundles to be stored as OCI artifacts.

Sources: [download/download.go:16-30](), [download/oci_download.go:12-14](), [docs/docs/management-bundles/index.md:158-179]()

## Bundle Plugin

The bundle plugin is the primary component managing bundle distribution. It is registered under the name `bundle.Name` ([plugins/bundle/plugin.go:26]()) with the `plugins.Manager`.

### Responsibilities

- Periodically or manually downloading bundles from configured `Source` entries.
- Activating bundles into the OPA storage layer.
- Managing the lifecycle of snapshot and delta bundles.

### Construction and Configuration

- `New(parsedConfig *Config, manager *plugins.Manager) *Plugin` ([plugins/bundle/plugin.go:21-23]()) — creates a plugin from a parsed `Config`.
- `ParseBundlesConfig(config []byte, services []string) (*Config, error)` ([plugins/bundle/config.go:23-25]()) — parses the `bundles:` section of the OPA config.
- `ParseConfig(...)` ([plugins/bundle/config.go:16-18]()) — legacy single-bundle config parser; deprecated in favor of `ParseBundlesConfig`.
- `Lookup(manager *plugins.Manager) *Plugin` ([plugins/bundle/plugin.go:29-31]()) — retrieves the registered plugin from the manager.

### Bundle Persistence

When persistence is enabled, OPA saves activated bundles to disk (default path: `./.opa/bundles/<bundle-name>/bundle.tar.gz`). On startup, OPA attempts to load these persisted bundles if the remote service is unavailable ([docs/docs/management-bundles/index.md:141-151]()).

Sources: [plugins/bundle/plugin.go:18-31](), [plugins/bundle/config.go:11-44](), [docs/docs/management-bundles/index.md:141-151]()

## Delta Bundles

OPA supports two bundle types, identified by constants in `bundle/bundle.go`:

| Constant | Value | Description |
| :--- | :--- | :--- |
| `SnapshotBundleType` | `"snapshot"` | Full policy and data replacement ([bundle/bundle.go:25]()) |
| `DeltaBundleType` | `"delta"` | Incremental data-only patch operations ([bundle/bundle.go:24]()) |

### Delta Bundle Structure

Delta bundles contain a `Patch` ([bundle/bundle.go:36]()) which is an array of `PatchOperation` ([bundle/bundle.go:39]()) objects. These operations allow for granular updates to the data stored in OPA without re-downloading the entire dataset.

**Diagram: Delta bundle type relationships**

```mermaid
flowchart LR
    "Bundle"["bundle.Bundle"]
    "DeltaBundleType"["bundle.DeltaBundleType"]
    "SnapshotBundleType"["bundle.SnapshotBundleType"]
    "Patch"["bundle.Patch"]
    "PatchOperation"["bundle.PatchOperation"]

    "Bundle" -- "type" --> "DeltaBundleType"
    "Bundle" -- "type" --> "SnapshotBundleType"
    "Bundle" -- "contains" --> "Patch"
    "Patch" -- "elements" --> "PatchOperation"
```

Sources: [bundle/bundle.go:24-40]()

## Merging Bundles

The `bundle` package provides functions for combining multiple bundles into one. This is used when OPA is configured to load multiple bundles that must be reconciled.

### `Merge` and `MergeWithRegoVersion`

- `Merge(bundles []*Bundle) (*Bundle, error)` ([bundle/bundle.go:106-108]()): Combines a set of bundles. If there are conflicts (e.g., overlapping roots), an error is returned.
- `MergeWithRegoVersion(bundles []*Bundle, regoVersion ast.RegoVersion, usePath bool) (*Bundle, error)` ([bundle/bundle.go:118-124]()): Merges bundles while ensuring the resulting bundle adheres to a specific Rego version. It handles per-file Rego version overrides in the manifest.

### Root Path Utilities

- `RootPathsOverlap(pathA string, pathB string) bool` ([bundle/bundle.go:127-129]()): Checks if two bundle root paths overlap.
- `RootPathsContain(roots []string, path string) bool` ([bundle/bundle.go:131-133]()): Checks if a path is contained within a set of roots.

Sources: [bundle/bundle.go:102-133]()

## Bundle Loading and Result Types

The `loader` package provides high-level utilities for converting files and directories into bundles.

- `AsBundle(path string)` ([loader/loader.go:100-102]()): Loads a path as a bundle. If it's a file, it's treated as a tarball; if a directory, it's loaded as an unzipped tree.
- `AllRegos(paths []string)` ([loader/loader.go:106-110]()): Recursively loads all Rego source files from the specified paths into a `Result` ([loader/loader.go:19]()).
- `NewFileLoader()` ([loader/loader.go:39-41]()): Returns a `FileLoader` ([loader/loader.go:36]()) for processing OPA data and policies.

Sources: [loader/loader.go:19-110]()

---

# Page: Bundle Verification

# Bundle Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundle/bundle.go](bundle/bundle.go)
- [bundle/bundle_test.go](bundle/bundle_test.go)
- [cmd/bench.go](cmd/bench.go)
- [cmd/bench_test.go](cmd/bench_test.go)
- [cmd/build.go](cmd/build.go)
- [cmd/build_test.go](cmd/build_test.go)
- [cmd/check.go](cmd/check.go)
- [cmd/check_test.go](cmd/check_test.go)
- [cmd/filters.go](cmd/filters.go)
- [cmd/flags.go](cmd/flags.go)
- [cmd/sign.go](cmd/sign.go)
- [cmd/sign_test.go](cmd/sign_test.go)
- [compile/compile.go](compile/compile.go)
- [compile/compile_test.go](compile/compile_test.go)
- [download/download.go](download/download.go)
- [internal/runtime/init/init.go](internal/runtime/init/init.go)
- [internal/runtime/init/init_test.go](internal/runtime/init/init_test.go)
- [loader/errors.go](loader/errors.go)
- [loader/loader.go](loader/loader.go)
- [loader/loader_test.go](loader/loader_test.go)
- [plugins/bundle/config.go](plugins/bundle/config.go)
- [plugins/bundle/plugin.go](plugins/bundle/plugin.go)
- [plugins/bundle/status.go](plugins/bundle/status.go)

</details>



## Purpose and Scope

This document describes OPA's bundle verification system, which provides cryptographic signature validation for policy bundles to ensure authenticity and integrity. Bundle verification allows organizations to verify that bundles have not been tampered with during distribution.

For information about bundle structure and format, see [Bundle Structure (8.1)](). For details on how bundles are loaded and distributed, see [Bundle Loading (8.2)]() and [Bundle Distribution (8.3)](). For building signed bundles, see [Build Command (5.3)]().

## Overview

Bundle verification uses digital signatures to verify bundle authenticity. When enabled, OPA validates that a bundle's signature matches its contents before activating the bundle. The verification process uses public key cryptography (RSA, ECDSA) or HMAC-based signing.

### Logic Flow and Code Entities

The following diagram maps the natural language verification process to the specific structures and functions defined in the OPA codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Bundle["Bundle Archive"]
        Signatures["Digital Signatures"]
        Config["Verification Configuration"]
    end

    subgraph "Code Entity Space"
        B_Struct["bundle.Bundle"]
        S_File[".signatures.json"]
        S_Config["bundle.SignaturesConfig"]
        V_Config["bundle.BundleVerificationConfig"]
        D_Sig["bundle.DecodedSignature"]
        F_Info["bundle.FileInfo"]
    end

    Bundle --- B_Struct
    Signatures --- S_File
    S_File --- S_Config
    S_Config --- D_Sig
    D_Sig --- F_Info
    Config --- V_Config
    
    B_Struct -->|contains| S_Config
    V_Config -->|validates| D_Sig
```

**Diagram: Mapping Verification Concepts to Code Entities**

Sources: [bundle/bundle.go:21-48](), [cmd/build.go:153-165]()

## Signature Format

Bundle signatures are stored in a `.signatures.json` file within the bundle. This file contains JWT tokens that encapsulate cryptographic signatures over the bundle contents.

### Structure

The signatures file uses the `SignaturesConfig` type, which contains an array of JWT tokens:

| Field | Type | Description |
|-------|------|-------------|
| `signatures` | `[]string` | Array of JWT signature tokens |

Each JWT token, when decoded, becomes a `DecodedSignature` with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `files` | `[]FileInfo` | List of files with their hashes |
| `keyid` | `string` | Identifier for the signing key |
| `scope` | `string` | Verification scope (optional) |

The `FileInfo` structure for each file contains:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Relative file path |
| `hash` | `string` | Hex-encoded file hash |
| `algorithm` | `string` | Hash algorithm (e.g., "SHA-256") |

Sources: [bundle/bundle.go:41-48](), [bundle/bundle.go:21]()

## Verification Configuration

Verification is governed by configuration structures that define which keys are trusted and which files should be checked.

```mermaid
graph LR
    subgraph "Config Entities"
        BVC["bundle.BundleVerificationConfig"]
        KC["keys.Config"]
    end

    BVC -->|Uses| KC
    BVC -->|"Configured by Flags"| Flags["cmd/flags.go"]
    
    Flags -->|"addVerificationKeyFlag"| VKey["--verification-key"]
    Flags -->|"addVerificationKeyIDFlag"| VKeyID["--verification-key-id"]
    Flags -->|"addBundleVerificationScopeFlag"| VScope["--scope"]
    Flags -->|"addBundleVerificationExcludeFilesFlag"| VExclude["--exclude-files-verify"]
```

**Diagram: Verification Configuration Entities**

### Key Configuration Parameters

The CLI provides several flags to populate the verification configuration:

| Flag | Function | Purpose |
|-----------|---------|---------|
| `--verification-key` | `addVerificationKeyFlag` | Path to PEM file or HMAC secret |
| `--verification-key-id` | `addVerificationKeyIDFlag` | Identifier for this key (default: "default") |
| `--signing-alg` | `addSigningAlgFlag` | Signing algorithm (RS256, ES256, HS256, etc.) |
| `--scope` | `addBundleVerificationScopeFlag` | Verification scope filter |
| `--exclude-files-verify` | `addBundleVerificationExcludeFilesFlag` | Files to exclude from verification |

Sources: [cmd/flags.go:102-136](), [cmd/build.go:27-46]()

## Verification Process

The verification process occurs during bundle loading. The `bundle.Reader` or `loader.FileLoader` checks for the existence of signatures and validates them against the provided configuration.

### Implementation Entry Points

Verification can be controlled or skipped via specific API methods:

- **Skip Verification**: Use `WithSkipBundleVerification(true)` on a `FileLoader` instance to bypass checks.
- **Manual Verification**: The `opa sign` command allows for explicit signature generation and verification of existing bundles.

```go
// From loader/loader.go:92 (usage in cmd/check.go)
l := loader.NewFileLoader().
    WithSkipBundleVerification(true).
    AsBundle(path)
```

Sources: [loader/loader.go:39-41](), [cmd/check.go:92-93]()

## CLI Commands

### Build Command (opa build)

The `build` command can verify the signature of a source bundle and generate a new signature for the output bundle.

- If the directory paths provided contain a `.signatures.json` file, OPA attempts to verify them using the key provided by `--verification-key`.
- If verification succeeds, the command writes an updated `.signatures.json` to the output using the key specified by `--signing-key`.

Sources: [cmd/build.go:153-195]()

### Sign Command (opa sign)

The `opa sign` command is a dedicated utility for managing bundle signatures. It can sign a bundle directory or a gzipped tarball.

Key configuration fields in `signCmdParams`:

| Parameter | Source |
|-----------|--------|
| `signing-alg` | `addSigningAlgFlag` |
| `signing-key` | `addSigningKeyFlag` |
| `claims-file` | `addClaimsFileFlag` |
| `signing-plugin` | `addSigningPluginFlag` |

Sources: [cmd/sign.go:26-45](), [cmd/flags.go:102-116]()

## Supported Algorithms

OPA supports standard JWT signing algorithms. The default configuration uses RSA with SHA-256.

| Algorithm | Type | Implementation |
|-----------|------|----------------|
| `RS256` | RSA | Default for signing |
| `SHA-256` | Hashing | Default for file digests |

Sources: [cmd/build.go:186](), [bundle/bundle.go:51-53]()

## Error Handling

Verification failures result in the bundle being rejected. Common errors include:

1. **rego_parse_error**: If the signature file or bundle contents are malformed.
2. **Hash Mismatch**: If a file's computed digest does not match the value in `.signatures.json`.
3. **Signature Invalid**: If the JWT signature cannot be verified with the provided public key.

Sources: [loader/loader_test.go:45-50](), [bundle/bundle_test.go:41-47]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.go](config/config.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config_test.go](internal/config/config_test.go)
- [internal/strvals/doc.go](internal/strvals/doc.go)
- [internal/strvals/parser.go](internal/strvals/parser.go)
- [internal/strvals/parser_test.go](internal/strvals/parser_test.go)

</details>



## Purpose and Scope

The Configuration System manages how OPA loads, processes, and applies runtime configuration from various sources including files, environment variables, and command-line parameters. It handles service definitions for external communication, authentication mechanisms, and deployment-specific settings.

For information about plugin configuration and lifecycle management, see [Plugin Architecture](#7.1). For bundle configuration specifics, see [Bundle Management](#8). For server-specific settings, see [Server Architecture](#4.1).

---

## Configuration File Format

OPA accepts configuration in YAML or JSON format. Configuration files define services, plugins, decision logging, bundle sources, and other runtime behaviors.

**Basic Configuration Structure:**

```yaml
services:
  acmecorp:
    url: https://example.com/api/v1
    credentials:
      bearer:
        token: "secret-token"

bundles:
  authz:
    service: acmecorp
    resource: bundles/http/example/authz.tar.gz

decision_logs:
  service: acmecorp
  reporting:
    min_delay_seconds: 300
    max_delay_seconds: 600
```

Configuration files can be specified at runtime using the `--config` or `-c` flag when starting OPA.

Sources: [internal/config/config_test.go:312-358]()

---

## Configuration Loading Pipeline

### Load Function

The `config.Load()` function implements a three-stage loading pipeline that processes base files and applies overrides.

```mermaid
graph TB
    ConfigFile["Configuration File<br/>(YAML/JSON)"]
    EnvSub["subEnvVars()<br/>Environment Variable Substitution"]
    BaseConf["Base Configuration<br/>map[string]any"]
    OverrideArgs["--set Parameters<br/>(strvals.ParseInto)"]
    OverrideFiles["--set-file Parameters<br/>(strvals.ParseIntoFile)"]
    OverrideConf["Override Configuration<br/>map[string]any"]
    Merge["mergeValues()<br/>Recursive merge"]
    Final["Final Configuration<br/>(YAML bytes)"]
    
    ConfigFile --> EnvSub
    EnvSub --> BaseConf
    OverrideArgs --> OverrideConf
    OverrideFiles --> OverrideConf
    BaseConf --> Merge
    OverrideConf --> Merge
    Merge --> Final
```

**Stage 1: File Loading and Environment Substitution**

Configuration files are read from disk and processed through `subEnvVars()` to replace `${VARIABLE_NAME}` placeholders with environment variable values.

Sources: [internal/config/config.go:80-97]()

**Stage 2: Override Processing**

Command-line overrides are parsed using the `strvals` package and merged into an override configuration map. `--set` uses `strvals.ParseInto` for string values, while `--set-file` uses `strvals.ParseIntoFile` to read content from disk.

Sources: [internal/config/config.go:99-119](), [internal/strvals/parser.go:72-85]()

**Stage 3: Recursive Merging**

The `mergeValues()` function recursively merges the override configuration into the base configuration, preferring override values when keys conflict.

Sources: [internal/config/config.go:121-125](), [internal/config/config.go:160-184]()

### Configuration Merge Behavior

| Scenario | Base Value | Override Value | Result |
|----------|------------|----------------|--------|
| New key | (none) | `"value"` | `"value"` |
| Simple override | `"old"` | `"new"` | `"new"` |
| Nested map merge | `{a: 1, b: 2}` | `{b: 3, c: 4}` | `{a: 1, b: 3, c: 4}` |
| List replacement | `[1, 2, 3]` | `[4, 5]` | `[4, 5]` |

Sources: [internal/config/config.go:160-184](), [internal/config/config_test.go:135-309]()

---

## Environment Variable Substitution

### Substitution Syntax

Configuration files support environment variable substitution using the `${VAR_NAME}` syntax. During loading, the `subEnvVars()` function replaces these placeholders with actual environment values.

**Example Configuration:**

```yaml
services:
  - name: acmecorp
    url: ${SERVICE_URL}
    credentials:
      bearer:
        token: "${BEARER_TOKEN}"
```

### Substitution Rules

```mermaid
graph LR
    Input["Configuration String"]
    Regex["envRegex<br/>${.*}"]
    Lookup["os.LookupEnv()"]
    Found{"Variable<br/>Found?"}
    Replace["Replace with value"]
    Keep["Keep ${...} as-is"]
    Output["Processed String"]
    
    Input --> Regex
    Regex --> Lookup
    Lookup --> Found
    Found -->|Yes| Replace
    Found -->|No| Keep
    Replace --> Output
    Keep --> Output
```

**Behavior:**
- **Undefined variables:** Preserved as-is (e.g., `${UNDEFINED}` remains `${UNDEFINED}`)
- **Empty variables:** Replaced with empty string (`""`)
- **Special case:** `${}` (empty variable name) becomes `""`

Sources: [internal/config/config.go:129-157](), [internal/config/config_test.go:26-133]()

---

## Command-Line Configuration Overrides

### Strvals Format

OPA uses the "strvals" format (derived from Helm) for command-line configuration overrides. This format provides a compact syntax for setting nested configuration values.

**Basic Syntax:**

| Format | Equivalent YAML |
|--------|----------------|
| `key=value` | `key: value` |
| `outer.inner=value` | `outer:`<br/>&nbsp;&nbsp;`inner: value` |
| `list[0]=value` | `list:`<br/>&nbsp;&nbsp;`- value` |
| `key={a,b,c}` | `key: [a, b, c]` |

### Strvals Parser Architecture

```mermaid
graph TB
    Input["Strvals String<br/>key1=val1,key2=val2"]
    Scanner["bytes.Buffer<br/>Scanner"]
    Parser["parser.parse()"]
    Key["key(data)<br/>Parse key path"]
    Index{"keyIndex()<br/>Array Index?"}
    Dot{"last == '.'<br/>Nested Object?"}
    Equals{"last == '='<br/>Value Assignment?"}
    Val["val()<br/>Parse value"]
    ValList["valList()<br/>Parse {a,b,c}"]
    TypedVal["typedVal()<br/>Convert types"]
    Output["map[string]any<br/>Configuration"]
    
    Input --> Scanner
    Scanner --> Parser
    Parser --> Key
    Key --> Index
    Index -->|Yes [n]| Key
    Index -->|No| Dot
    Dot -->|Yes .| Key
    Dot -->|No| Equals
    Equals -->|Yes =| Val
    Equals -->|Yes =| ValList
    Val --> TypedVal
    ValList --> TypedVal
    TypedVal --> Output
```

Sources: [internal/strvals/parser.go:46-95](), [internal/strvals/parser.go:121-211](), [internal/strvals/doc.go:16-32]()

### Type Inference

The `typedVal()` function automatically infers types during parsing:

| Input | Type | Parsed Value |
|-------|------|--------------|
| `key=true` | boolean | `true` |
| `key=false` | boolean | `false` |
| `key=null` | empty map | `map[string]any{}` |
| `key=123` | int64 | `123` |
| `key=0123` | string | `"0123"` (leading zero) |
| `key=text` | string | `"text"` |

Sources: [internal/strvals/parser.go:112](), [internal/strvals/parser_test.go:100-181]()

---

## Service Configuration

### Service Definition Structure

Services define remote endpoints that OPA communicates with for bundles, decision logs, status updates, and discovery. The `ServiceOptions` struct encapsulates parameters for parsing these definitions.

Sources: [internal/config/config.go:26-34]()

### Service Parsing Modes

The `ParseServicesConfig()` function accepts services in two formats to accommodate different deployment tools (like Helm):

**Array Format (standard):**
```yaml
services:
  - name: acmecorp
    url: https://example.com
```

**Map Format (Helm-friendly):**
```yaml
services:
  acmecorp:
    url: https://example.com
```

Both formats utilize `rest.New` to instantiate named service clients.

Sources: [internal/config/config.go:40-75]()

### Service Client Creation

```mermaid
sequenceDiagram
    participant Caller
    participant PSC as ParseServicesConfig
    participant RN as rest.New
    participant RC as rest.Client
    
    Caller->>PSC: ServiceOptions
    PSC->>RN: config, keys, options...
    Note over RN: Configures TLS, Logger,<br/>Auth, and Tracing
    RN-->>PSC: rest.Client
    PSC-->>Caller: map[string]rest.Client
```

Sources: [internal/config/config.go:46-68]()

---

## Child Pages

For detailed documentation on specific configuration subsystems, see the following pages:

- [Configuration Loading](#9.1) — Detailed look at `config.Load`, `--set`/`--set-file` mechanics, and the `strvals` parser implementation.
- [REST Client Configuration](#9.2) — Deep dive into `rest.Client`, TLS settings, and the authentication plugin system.
- [AWS Integration](#9.3) — Technical details on AWS SigV4/SigV4a signing, KMS integration, and credential providers.
- [Deployment Patterns](#9.4) — Reference configurations for sidecars, standalone servers, and Kubernetes admission controllers.

---

## Related Systems

- **Plugin System**: See [Plugin Architecture](#7.1) for how plugins consume configuration.
- **Bundle Management**: See [Bundle Structure](#8.1) for bundle-specific configuration.
- **Server Runtime**: See [Runtime System](#4.2) for how configuration affects server initialization.
- **Discovery**: See [Discovery Plugin](#7.5) for dynamic configuration updates.

Sources: [config/config.go:12-19](), [internal/config/config.go:1-184](), [internal/strvals/parser.go:1-95]()

---

# Page: Configuration Loading

# Configuration Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.go](config/config.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config_test.go](internal/config/config_test.go)
- [internal/strvals/doc.go](internal/strvals/doc.go)
- [internal/strvals/parser.go](internal/strvals/parser.go)
- [internal/strvals/parser_test.go](internal/strvals/parser_test.go)

</details>



This document explains how OPA loads and processes configuration files, including environment variable substitution, command-line overrides, and the merging mechanisms that combine these sources.

## Configuration Loading Process

OPA loads configuration through a multi-stage pipeline that supports flexible deployment scenarios. The core logic resides in `internal/config.Load`, which orchestrates the reading of base files and the application of overrides. [internal/config/config.go:80-126]()

### Data Flow Diagram: Natural Language to Code Entity Space

This diagram maps the logical steps of configuration loading to the specific functions and packages in the OPA codebase.

```mermaid
flowchart TD
    subgraph "Input Sources"
        A["Config File (-c)"]
        B["Overrides (--set)"]
        C["Override Files (--set-file)"]
    end

    subgraph "Processing Logic (internal/config)"
        D["subEnvVars()"]
        E["yaml.Unmarshal()"]
        F["strvals.ParseInto()"]
        G["strvals.ParseIntoFile()"]
        H["mergeValues()"]
    end

    subgraph "Output"
        I["v1.ParseConfig()"]
        J["config.Config Struct"]
    end

    A --> D
    D --> E
    E --> H
    
    B --> F
    F --> H
    
    C --> G
    G --> H
    
    H --> I
    I --> J
```
Sources: [internal/config/config.go:80-126](), [config/config.go:17-19]()

## Environment Variable Substitution

OPA performs environment variable substitution on the raw configuration text before it is parsed as YAML or JSON. This allows users to inject secrets or environment-specific metadata into the configuration dynamically. [internal/config/config.go:133-157]()

### Substitution Syntax and Rules
The system uses the `envRegex` variable, which targets the `${VAR_NAME}` notation. [internal/config/config.go:129]()

*   **Syntax**: `${VAR_NAME}`.
*   **Undefined Variables**: If a variable is not found in the environment via `os.LookupEnv`, OPA leaves the string as-is (e.g., `${MISSING}` remains `${MISSING}`). [internal/config/config.go:150-153]()
*   **Empty Variables**: If a variable is set to an empty string, it is replaced with `""`. [internal/config/config.go:150-152]()
*   **Scope**: Substitution is performed on the base configuration file [internal/config/config.go:92]() and on every individual `--set` override string. [internal/config/config.go:103]()

Sources: [internal/config/config.go:129-157](), [internal/config/config_test.go:26-133]()

## Command-Line Overrides

OPA provides two mechanisms for overriding configuration values without modifying the base file: `--set` and `--set-file`. Both rely on the `internal/strvals` package.

### The strvals Parser
The `strvals` package implements a parser for a compressed configuration format (similar to Helm's). It supports nested keys using dot notation (e.g., `a.b.c=v`) and list indices (e.g., `list[0]=v`). [internal/strvals/doc.go:16-32]()

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Inline Overrides** | `strvals.ParseInto` | Parses `key=value` strings into a destination map. [internal/strvals/parser.go:72-76]() |
| **File Overrides** | `strvals.ParseIntoFile` | Parses a key and reads the value from a specified file path. [internal/strvals/parser.go:81-85]() |
| **Type Inference** | `typedVal` | Automatically converts values to `int`, `bool`, or `null` (empty map) unless forced to string. [internal/strvals/parser.go:111-113]() |
| **List Support** | `setIndex` | Handles array assignments with a maximum index of 65536. [internal/strvals/parser.go:221-244]() |

### Implementation of Overrides
In `internal/config.Load`:
1.  **--set**: The string is first passed through `subEnvVars`, then parsed into the `overrideConf` map using `strvals.ParseInto`. [internal/config/config.go:102-107]()
2.  **--set-file**: A reader function is defined to perform `os.ReadFile` and `strings.TrimSpace` on the target file. This is passed to `strvals.ParseIntoFile`. [internal/config/config.go:110-119]()

Sources: [internal/config/config.go:101-119](), [internal/strvals/parser.go:1-85]()

## Configuration Merging

Once the base configuration and the override map are prepared, they are combined using a deep merge. [internal/config/config.go:122]()

### Deep Merge Logic (`mergeValues`)
The `mergeValues(dest, src)` function merges the `src` map into the `dest` map with the following priority rules: [internal/config/config.go:160-184]()

1.  **New Keys**: If a key exists in `src` but not `dest`, it is added to `dest`. [internal/config/config.go:163-165]()
2.  **Recursive Merge**: If a key exists in both and both values are maps, `mergeValues` is called recursively. [internal/config/config.go:182]()
3.  **Override**: If the values are not both maps, the value from `src` completely replaces the value in `dest`. [internal/config/config.go:169-171]()
4.  **Lists**: Lists are treated as scalars during merging; a list in `src` will replace a list in `dest` rather than appending to it. [internal/config/config_test.go:238-275]()

### Implementation of mergeValues

```mermaid
graph TD
    A["mergeValues(dest, src)"] --> B{"For each k, v in src"}
    B --> C{"k exists in dest?"}
    C -- "No" --> D["dest[k] = v"]
    C -- "Yes" --> E{"Are both v and dest[k] maps?"}
    E -- "Yes" --> F["dest[k] = mergeValues(dest[k], v)"]
    E -- "No" --> G["dest[k] = v (Overwrite)"]
```
Sources: [internal/config/config.go:160-184](), [internal/config/config_test.go:135-275]()

## Service Configuration Parsing

A specialized component of configuration loading is `ParseServicesConfig`, which handles the `services` section of the OPA config. [internal/config/config.go:40-75]()

OPA supports two formats for defining services:
1.  **Array Format**: A list of service objects. [internal/config/config.go:53-60]()
2.  **Object Format**: A map where keys are service names (often used for compatibility with tools like Helm). [internal/config/config.go:61-68]()

The function iterates through the raw JSON/YAML and initializes `rest.Client` instances for each entry, injecting global options like `MinTLSVersion` and `AuthPlugin`. [internal/config/config.go:46-51]()

Sources: [internal/config/config.go:25-75]()

---

# Page: REST Client Configuration

# REST Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/configuration.md](docs/docs/configuration.md)
- [internal/providers/aws/kms.go](internal/providers/aws/kms.go)
- [internal/providers/aws/kms_test.go](internal/providers/aws/kms_test.go)
- [plugins/rest/auth.go](plugins/rest/auth.go)
- [v1/plugins/rest/auth.go](v1/plugins/rest/auth.go)
- [v1/plugins/rest/auth_test.go](v1/plugins/rest/auth_test.go)
- [v1/plugins/rest/auth_tls.go](v1/plugins/rest/auth_tls.go)
- [v1/plugins/rest/auth_tls_test.go](v1/plugins/rest/auth_tls_test.go)
- [v1/plugins/rest/aws.go](v1/plugins/rest/aws.go)
- [v1/plugins/rest/aws_test.go](v1/plugins/rest/aws_test.go)
- [v1/plugins/rest/azure.go](v1/plugins/rest/azure.go)
- [v1/plugins/rest/rest.go](v1/plugins/rest/rest.go)
- [v1/plugins/rest/rest_test.go](v1/plugins/rest/rest_test.go)

</details>



## Purpose and Scope

This document describes how OPA configures and manages REST clients for communicating with remote services. REST clients are used throughout OPA's plugin system to interact with external endpoints for bundle distribution, decision logging, status reporting, and discovery. For information about the plugin system that uses these REST clients, see [Plugin Architecture](#7.1). For AWS-specific authentication details, see [AWS Integration](#9.3).

The REST client configuration system provides:
- Service endpoint definitions with authentication
- TLS/SSL certificate management
- HTTP client customization (timeouts, headers, credentials)
- Environment variable substitution in configuration
- Configuration override mechanisms for deployment flexibility
- Integration with authentication plugins including OAuth2, Client Certificates, and AWS SigV4 signing

---

## REST Client Architecture

The REST client system is built around the `rest.Client` struct, which provides HTTP communication capabilities to OPA plugins. Each client is configured through a `rest.Config` object and can be customized with authentication plugins implementing the `HTTPAuthPlugin` interface.

**REST Client System: Configuration to Transport**

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigFile["config.yaml / JSON config"]
        EnvVars["Environment Variables: ${VAR_NAME}"]
        Overrides["CLI: --set / --set-file"]
    end

    subgraph "Parsing Layer"
        Load["config.Load()"]
        SubEnvVars["subEnvVars()"]
        ParseServices["ParseServicesConfig()"]
    end

    subgraph "REST Client Layer"
        RestNew["rest.New()"]
        RestConfig["rest.Config"]
        RestClient["rest.Client"]
    end

    subgraph "Authentication Layer"
        AuthPlugin["HTTPAuthPlugin Interface"]
        AuthLookup["AuthPluginLookupFunc"]
        DefaultTLS["DefaultTLSConfig()"]
    end

    subgraph "Transport Layer"
        HTTPClient["http.Client"]
        RoundTripper["DefaultRoundTripperClient()"]
        TLSConfig["tls.Config"]
    end

    ConfigFile --> Load
    EnvVars --> SubEnvVars
    Overrides --> Load

    Load --> SubEnvVars
    SubEnvVars --> ParseServices

    ParseServices --> RestNew
    RestNew --> RestConfig
    RestConfig --> RestClient

    RestNew --> AuthLookup
    AuthLookup --> AuthPlugin

    RestConfig --> DefaultTLS
    DefaultTLS --> TLSConfig
    TLSConfig --> RoundTripper
    RoundTripper --> HTTPClient

    RestClient --> HTTPClient
    AuthPlugin --> HTTPClient
```

Sources: [v1/plugins/rest/rest.go:54-75](), [v1/plugins/rest/rest.go:191-222](), [v1/plugins/rest/auth_tls.go:26-67](), [v1/plugins/rest/auth_tls.go:70-83]()

---

## Service Configuration Format

REST clients are configured through service definitions in the OPA configuration. Services can be specified as either an array or a map (object).

### Configuration Structure

| Configuration Field | Type | Description |
|-------------------|------|-------------|
| `services` | array or object | Service definitions for REST clients [docs/docs/configuration.md:104-120]() |
| `services[].url` | string | Base URL for the service [v1/plugins/rest/rest.go:56]() |
| `services[].credentials` | object | Authentication credentials [v1/plugins/rest/rest.go:61-69]() |
| `services[].headers` | object | Custom HTTP headers [v1/plugins/rest/rest.go:57]() |
| `services[].tls` | object | TLS/SSL configuration [v1/plugins/rest/rest.go:60]() |
| `services[].allow_insecure_tls` | boolean | Skip TLS verification [v1/plugins/rest/rest.go:58]() |
| `services[].response_header_timeout_seconds` | integer | HTTP response timeout [v1/plugins/rest/rest.go:59]() |

### Credential Mechanisms

Each service can specify a single credential mechanism. Specifying more than one results in a configuration error [v1/plugins/rest/rest.go:110-112]().

| Plugin Type | Config Key | Implementation Class |
|-------------|------------|----------------------|
| Bearer Token | `bearer` | `bearerAuthPlugin` [v1/plugins/rest/auth.go:62]() |
| OAuth2 | `oauth2` | `oauth2ClientCredentialsAuthPlugin` [v1/plugins/rest/auth.go:236]() |
| Client TLS | `client_tls` | `clientTLSAuthPlugin` [v1/plugins/rest/auth_tls.go:91]() |
| AWS Signing | `s3_signing` | `awsSigningAuthPlugin` [v1/plugins/rest/rest.go:65]() |
| GCP Metadata | `gcp_metadata` | `gcpMetadataAuthPlugin` [v1/plugins/rest/rest.go:66]() |
| Azure Managed Identity | `azure_managed_identity` | `azureManagedIdentitiesAuthPlugin` [v1/plugins/rest/azure.go:49]() |

Sources: [v1/plugins/rest/rest.go:61-69](), [v1/plugins/rest/rest.go:88-121]()

---

## Authentication Plugins

### Bearer Token
The `bearerAuthPlugin` handles authentication via the `Authorization` header. It supports static tokens or tokens read from a file path on every request [v1/plugins/rest/auth.go:105-111](). If the service type is `oci`, the token is base64 encoded [v1/plugins/rest/auth.go:113-115]().

### OAuth2 Client Credentials
The `oauth2ClientCredentialsAuthPlugin` implements the OAuth2 client credentials flow. It supports:
- Standard `client_id` and `client_secret` [v1/plugins/rest/auth.go:240-241]().
- Client assertions using JWTs signed by AWS KMS or Azure Key Vault [v1/plugins/rest/auth.go:246-247]().
- Automatic token caching and refresh based on the `expires_in` field in the token response [v1/plugins/rest/auth.go:346-352]().

### Client TLS Certificate
The `clientTLSAuthPlugin` presents a client certificate during the TLS handshake.
- **Certificate Rotation**: OPA can periodically re-read certificate files from disk without restarting, controlled by `cert_reread_interval_seconds` [v1/plugins/rest/auth_tls.go:107-121]().
- **Encrypted Keys**: Supports password-protected private keys [v1/plugins/rest/auth_tls.go:151-166]().
- **CA Validation**: Allows specifying a custom CA for the service, optionally combined with the system trust store [v1/plugins/rest/auth_tls.go:50-63]().

Sources: [v1/plugins/rest/auth.go:62-124](), [v1/plugins/rest/auth.go:236-352](), [v1/plugins/rest/auth_tls.go:91-241]()

---

## TLS and HTTP Client Configuration

OPA provides standard defaults for secure communication via `DefaultTLSConfig` and `DefaultRoundTripperClient`.

**REST Client Code Entities**

```mermaid
classDiagram
    class Config {
        +string Name
        +string URL
        +map Headers
        +serverTLSConfig TLS
        +uint16 minTLSVersion
        +AuthPlugin() HTTPAuthPlugin
    }
    class Client {
        -Config config
        -clientCache cache
        +Do(ctx, request)
        -ensureHTTPClient()
    }
    class HTTPAuthPlugin {
        <<interface>>
        +NewClient(Config) *http.Client
        +Prepare(*http.Request)
    }
    class clientCache {
        -sync.Mutex mu
        -http.Client httpClient
        -HTTPAuthPlugin authPlugin
    }

    Client *-- clientCache
    Client o-- Config
    Config ..> HTTPAuthPlugin : creates
    HTTPAuthPlugin <|-- bearerAuthPlugin
    HTTPAuthPlugin <|-- oauth2ClientCredentialsAuthPlugin
    HTTPAuthPlugin <|-- clientTLSAuthPlugin
```

### TLS Defaults
- **Minimum TLS Version**: Defaults to TLS 1.2 [v1/plugins/rest/auth_tls.go:28]().
- **Insecure TLS**: Can be enabled via `allow_insecure_tls: true` for development [v1/plugins/rest/auth_tls.go:40-41]().
- **System CAs**: Can be explicitly required alongside custom CAs using `system_ca_required: true` [v1/plugins/rest/auth_tls.go:50-54]().

### HTTP Transport Settings
The `DefaultRoundTripperClient` clones the `http.DefaultTransport` to inherit optimized connection pooling and then applies OPA-specific settings [v1/plugins/rest/auth_tls.go:76-78]():
- `ResponseHeaderTimeout`: Configured via `response_header_timeout_seconds` (default: 10s) [v1/plugins/rest/rest.go:29]().
- `TLSClientConfig`: Attached from the parsed service configuration.

Sources: [v1/plugins/rest/auth_tls.go:26-83](), [v1/plugins/rest/rest.go:191-222](), [v1/plugins/rest/rest.go:224-253]()

---

## AWS Integration

OPA supports AWS SigV4 signing for services like S3, ECR, and API Gateway.

### Credential Providers
The `awsSigningAuthPlugin` can resolve credentials from:
1. **Environment Variables**: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, etc. [v1/plugins/rest/aws.go:77-101]().
2. **AWS Profiles**: Reading from `~/.aws/credentials` [v1/plugins/rest/aws.go:204-230]().
3. **EC2/ECS Metadata**: Automatically fetching temporary credentials from the Instance Metadata Service (IMDS) [v1/plugins/rest/aws.go:31-42]().
4. **Web Identity**: Supporting OIDC/EKS pod identities [v1/plugins/rest/rest_test.go:247-269]().

### ECR and OCI Support
When the service type is set to `oci`, OPA automatically configures the AWS signing plugin for ECR if S3 signing is specified [v1/plugins/rest/auth_test.go:13-39]().

Sources: [v1/plugins/rest/aws.go:1-230](), [v1/plugins/rest/auth_test.go:13-39](), [v1/plugins/rest/rest_test.go:151-215]()

---

## Data Flow: Request Execution

When a plugin performs a request using the `rest.Client`, the following flow occurs:

1. **Lazy Initialization**: `ensureHTTPClient()` is called. It uses a `sync.Mutex` to safely initialize the `http.Client` and `HTTPAuthPlugin` once [v1/plugins/rest/rest.go:224-253]().
2. **Plugin Preparation**: Before the request is sent, `authPlugin.Prepare(req)` is invoked. This is where per-request headers (like dynamic Bearer tokens or SigV4 signatures) are added [v1/plugins/rest/rest.go:268-271]().
3. **Request Execution**: The request is executed via the cached `http.Client`.
4. **Response Handling**: If the response is a redirect, OPA's auth plugins may skip attaching sensitive headers to the subsequent request for security [v1/plugins/rest/auth.go:117-122]().

Sources: [v1/plugins/rest/rest.go:224-280](), [v1/plugins/rest/auth.go:117-122]()

---

# Page: AWS Integration

# AWS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/configuration.md](docs/docs/configuration.md)
- [internal/providers/aws/NOTICE.txt](internal/providers/aws/NOTICE.txt)
- [internal/providers/aws/crypto/compare.go](internal/providers/aws/crypto/compare.go)
- [internal/providers/aws/crypto/compare_test.go](internal/providers/aws/crypto/compare_test.go)
- [internal/providers/aws/crypto/ecc.go](internal/providers/aws/crypto/ecc.go)
- [internal/providers/aws/crypto/ecc_test.go](internal/providers/aws/crypto/ecc_test.go)
- [internal/providers/aws/signing_v4.go](internal/providers/aws/signing_v4.go)
- [internal/providers/aws/signing_v4a.go](internal/providers/aws/signing_v4a.go)
- [internal/providers/aws/v4/const.go](internal/providers/aws/v4/const.go)
- [internal/providers/aws/v4/header_rules.go](internal/providers/aws/v4/header_rules.go)
- [internal/providers/aws/v4/headers.go](internal/providers/aws/v4/headers.go)
- [internal/providers/aws/v4/util_test.go](internal/providers/aws/v4/util_test.go)
- [v1/cover/cover.go](v1/cover/cover.go)
- [v1/plugins/rest/auth.go](v1/plugins/rest/auth.go)
- [v1/plugins/rest/auth_test.go](v1/plugins/rest/auth_test.go)
- [v1/plugins/rest/auth_tls.go](v1/plugins/rest/auth_tls.go)
- [v1/plugins/rest/auth_tls_test.go](v1/plugins/rest/auth_tls_test.go)
- [v1/plugins/rest/aws.go](v1/plugins/rest/aws.go)
- [v1/plugins/rest/aws_test.go](v1/plugins/rest/aws_test.go)
- [v1/plugins/rest/azure.go](v1/plugins/rest/azure.go)
- [v1/plugins/rest/rest.go](v1/plugins/rest/rest.go)
- [v1/plugins/rest/rest_test.go](v1/plugins/rest/rest_test.go)

</details>



OPA provides AWS integration capabilities to enable secure communication with AWS services. This integration supports AWS Signature Version 4 (SigV4) and Version 4a (SigV4a) request signing, AWS Key Management Service (KMS) operations for OAuth2 client assertions, and comprehensive credential management. These features are primarily utilized by the REST client system when OPA needs to authenticate requests for bundle downloads, status reporting, or decision logging to AWS services like S3 or CloudWatch.

## AWS Credentials

The `Credentials` struct is the central data structure for AWS authentication, containing the necessary keys and region information for signing operations.

**Credentials Structure**

| Field | Type | Description |
|-------|------|-------------|
| `AccessKey` | `string` | AWS access key ID. |
| `SecretKey` | `string` | AWS secret access key. |
| `RegionName` | `string` | AWS region for the request. |
| `SessionToken` | `string` | Temporary session token (for ephemeral credentials). |

`CredentialsFromObject()` extracts these credentials from a Rego `ast.Object`, mapping field names `aws_access_key`, `aws_secret_access_key`, `aws_region`, and `aws_session_token` to the struct fields.

**Credential Extraction from AST**

```mermaid
graph LR
    ASTObj["ast.Object"]
    CredFunc["CredentialsFromObject()"]
    AccessKey["Credentials.AccessKey"]
    SecretKey["Credentials.SecretKey"]
    Region["Credentials.RegionName"]
    Token["Credentials.SessionToken"]

    ASTObj -->|"Get(aws_access_key)"| CredFunc
    ASTObj -->|"Get(aws_secret_access_key)"| CredFunc
    ASTObj -->|"Get(aws_region)"| CredFunc
    ASTObj -->|"Get(aws_session_token)"| CredFunc
    CredFunc --> AccessKey
    CredFunc --> SecretKey
    CredFunc --> Region
    CredFunc --> Token
```

Sources: [internal/providers/aws/signing_v4.go:42-63]()

## Credential Sources and Providers

OPA implements several credential providers to support diverse AWS deployment environments. These are managed via the `awsCredentialService` interface.

### Supported Credential Services

| Provider Class | Configuration Key | Description |
|---|---|---|
| `awsEnvironmentCredentialService` | `environment_credentials` | Reads `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, and `AWS_SESSION_TOKEN` (or `AWS_SECURITY_TOKEN`) from environment variables. |
| `awsProfileCredentialService` | `profile_credentials` | Reads from `~/.aws/credentials` or `~/.aws/config`. Supports `AWS_PROFILE` and `AWS_SHARED_CREDENTIALS_FILE` environment variables. |
| `awsMetadataCredentialService` | `metadata_credentials` | Fetches credentials from EC2 Instance Metadata Service (IMDSv1/v2) at `http://169.254.169.254`. |
| `awsECSRoleCredentialService` | `ecs_role_credentials` | Fetches credentials for ECS Tasks using `AWS_CONTAINER_CREDENTIALS_RELATIVE_URI` or `AWS_CONTAINER_CREDENTIALS_FULL_URI`. |
| `awsWebIdentityCredentialService`| `web_identity_credentials`| Supports IAM Roles for Service Accounts (IRSA) via `AWS_WEB_IDENTITY_TOKEN_FILE` and `AWS_ROLE_ARN`. |
| `awsSSOCredentialsService` | `sso_credentials` | Supports AWS SSO (Identity Center) cached credentials from `~/.aws/sso/cache`. |

**Credential Provider Interface**

```mermaid
classDiagram
    class awsCredentialService {
        <<interface>>
        +credentials(context.Context) Credentials
    }
    class awsEnvironmentCredentialService {
        +credentials(context.Context)
    }
    class awsProfileCredentialService {
        +Path string
        +Profile string
        +credentials(context.Context)
    }
    class awsMetadataCredentialService {
        +IAMRole string
        +credentials(context.Context)
    }
    awsCredentialService <|-- awsEnvironmentCredentialService
    awsCredentialService <|-- awsProfileCredentialService
    awsCredentialService <|-- awsMetadataCredentialService
```

Sources: [v1/plugins/rest/aws.go:68-101](), [v1/plugins/rest/aws.go:117-202](), [v1/plugins/rest/aws.go:30-65]()

## Request Signing Architecture

OPA implements both SigV4 (single-region) and SigV4a (multi-region) protocols. The entry point is `SignRequest`, which modifies an `http.Request` in-place.

### AWS Signature Version 4 (SigV4)

`SignV4()` implements the standard HMAC-SHA256 signing process. It constructs a canonical request, generates a string-to-sign, and derives a signing key through a chain of HMAC operations.

**SigV4 Signing Key Derivation Chain**

```mermaid
graph LR
    InputKey["AWS4 + Credentials.SecretKey"]
    DateKey["sha256MAC(dateNow)"]
    RegionKey["sha256MAC(RegionName)"]
    ServiceKey["sha256MAC(service)"]
    SigningKey["sha256MAC(aws4_request)"]
    Signature["sha256MAC(strToSign) = Signature"]

    InputKey -->|"HMAC-SHA256"| DateKey
    DateKey -->|"HMAC-SHA256"| RegionKey
    RegionKey -->|"HMAC-SHA256"| ServiceKey
    ServiceKey -->|"HMAC-SHA256"| SigningKey
    SigningKey -->|"HMAC-SHA256"| Signature
```

**Ignored Headers (`awsSigv4IgnoredHeaders`)**
To prevent signature mismatch when requests pass through proxies or AWS infrastructure, the following headers are excluded from the canonical request:
* `authorization`
* `user-agent`
* `x-amzn-trace-id`

Sources: [internal/providers/aws/signing_v4.go:36-40](), [internal/providers/aws/signing_v4.go:108-198]()

### AWS Signature Version 4a (SigV4a)

`SignV4a()` utilizes ECDSA with the NIST P-256 curve for asymmetric signing, enabling multi-region support (e.g., for S3 Multi-Region Access Points).

**Key Derivation and Caching**
SigV4a derives a private key from symmetric credentials using `deriveKeyFromAccessKeyPair`. OPA caches these derived keys in `credsCache` (using `atomic.Value`) to avoid expensive re-computation until the symmetric credentials change.

```mermaid
graph TB
    subgraph "signing_v4a.go"
        retrievePrivateKey["retrievePrivateKey()"]
        deriveKey["deriveKeyFromAccessKeyPair()"]
        Cache["credsCache (atomic.Value)"]
    end
    
    retrievePrivateKey --> Cache
    Cache -->|"miss"| deriveKey
    deriveKey -->|"P-256 Private Key"| Cache
```

Sources: [internal/providers/aws/signing_v4a.go:77-133](), [internal/providers/aws/signing_v4a.go:144-174]()

## KMS Integration

OPA integrates with AWS KMS primarily for OAuth2 `client_assertion` signing. When an `oauth2` credential configuration includes `aws_kms`, OPA uses the KMS `Sign` API to generate JWT signatures.

### KMS Signing Flow

1.  **Digest Generation**: OPA computes the SHA-256 (or 384/512) digest of the JWT payload locally via `messageDigest`.
2.  **KMS Request**: A `KMSSignRequest` is constructed with `MessageType: "DIGEST"`.
3.  **Authentication**: The request to the KMS endpoint (e.g., `kms.us-east-1.amazonaws.com`) is signed using OPA's standard `awsSigningAuthPlugin`.
4.  **Signature Conversion**: KMS returns a DER-encoded signature. OPA converts this to the raw `R || S` format required for JWS using `convertSignatureToBase64`.

**KMS Code Entities**

| Entity | Role |
|---|---|
| `awsKmsKeyConfig` | Configuration for the KMS Key ARN and algorithm. |
| `KMSSignRequest` | JSON payload for the AWS KMS `Sign` action. |
| `kmsSignPlugin` | Implements JWT signing by delegating to AWS KMS. |
| `pointsFromDER` | Unmarshals ASN.1 DER signatures from KMS into BigInts. |

Sources: [v1/plugins/rest/auth.go:132-135](), [v1/plugins/rest/auth.go:159-176](), [v1/plugins/rest/auth.go:213-232]()

## AWS Provider Configuration

AWS integration is configured within the `services` block of the OPA configuration file. The `s3_signing` key (historically named for S3 but used for all AWS services) contains the AWS-specific parameters.

### Example Configuration

```yaml
services:
  aws_service:
    url: https://my-bucket.s3.us-west-2.amazonaws.com
    credentials:
      s3_signing:
        environment_credentials: {}
        service: s3
        region: us-west-2
        signature_version: 4a
```

### Configuration Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `service` | `string` | No (Default: `s3`) | The AWS service code (e.g., `s3`, `execute-api`, `kms`). |
| `region` | `string` | No | Overrides the region detected from credential providers. |
| `signature_version` | `string` | No (Default: `4`) | Either `4` or `4a`. |
| `aws_access_key` | `string` | No | Static access key. |
| `aws_secret_access_key` | `string` | No | Static secret key. |

Sources: [docs/docs/configuration.md:168-215](), [v1/plugins/rest/auth.go:39-41]()

## OCI and ECR Integration

OPA supports downloading bundles from Amazon Elastic Container Registry (ECR). When a service `type` is set to `oci` and `s3_signing` credentials are provided, OPA automatically configures an `ecrAuthPlugin`. This plugin handles the ECR `GetAuthorizationToken` call to convert AWS credentials into a standard Docker/OCI bearer token.

Sources: [v1/plugins/rest/auth_test.go:13-39]()

---

# Page: Deployment Patterns

# Deployment Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/contrib-development.md](docs/docs/contrib-development.md)
- [docs/docs/deploy/k8s/index.mdx](docs/docs/deploy/k8s/index.mdx)
- [docs/docs/external-data/index.md](docs/docs/external-data/index.md)
- [docs/docs/http-api-authorization.md](docs/docs/http-api-authorization.md)
- [docs/docs/ir.md](docs/docs/ir.md)
- [docs/docs/management-bundles/index.md](docs/docs/management-bundles/index.md)
- [docs/docs/management-discovery.md](docs/docs/management-discovery.md)
- [docs/docs/ocp/api-reference.md](docs/docs/ocp/api-reference.md)
- [docs/docs/ocp/authentication.md](docs/docs/ocp/authentication.md)
- [docs/docs/ocp/concepts.md](docs/docs/ocp/concepts.md)
- [docs/docs/ocp/configuration.md](docs/docs/ocp/configuration.md)
- [docs/docs/ocp/guide-deploy-as-a-service.md](docs/docs/ocp/guide-deploy-as-a-service.md)
- [docs/docs/ocp/index.md](docs/docs/ocp/index.md)
- [docs/docs/terraform.md](docs/docs/terraform.md)
- [docs/docs/v0-upgrade/index.md](docs/docs/v0-upgrade/index.md)
- [docs/docs/wasm.md](docs/docs/wasm.md)
- [docs/projects/regal/configuration/ignore-rules.md](docs/projects/regal/configuration/ignore-rules.md)
- [docs/src/lib/sidebar-auto.js](docs/src/lib/sidebar-auto.js)

</details>



This page documents the primary ways OPA can be deployed, the runtime components each pattern activates, and how configuration adapts to each scenario. It covers standalone server, sidecar, embedded SDK, and WASM deployment modes, along with their associated plugin and bundle configurations.

- For the internal startup sequence and `runtime.Runtime`, see [4.2]().
- For REST API surface and endpoint details, see [4.4]().
- For security (TLS, auth), see [4.5]().
- For bundle distribution mechanics, see [8.3]().
- For the Go SDK embedding pattern, see [10.1]().
- For configuration file format and overrides, see [9.1]().

---

## Deployment Mode Overview

OPA supports several broad deployment modes. Each activates a different set of code components. In addition to the core OPA project, the OPA Control Plane (OCP) provides a centralized management system to control how OPAs receive policies and data [docs/docs/ocp/index.md:8-10]().

**Deployment Modes and Their Code Entity Associations**

```mermaid
graph TD
    subgraph "CLI Entry Points"
        RUN["opa run --server"]
        BUILD["opa build --target wasm"]
    end

    subgraph "Code Entity Space"
        RT["runtime.NewRuntime()"]
        SRV["server.Server"]
        PM["plugins.Manager"]
        SDK["sdk.New()"]
        WASM["WASM module"]
    end

    RUN --> RT
    RT --> SRV
    RT --> PM
    SDK --> PM
    BUILD --> WASM

    subgraph "Plugin Implementations"
        BP["bundle.BundlePlugin"]
        DLP["logs.DecisionLogsPlugin"]
        SP["status.StatusPlugin"]
        DP["discovery.DiscoveryPlugin"]
    end

    PM --> BP
    PM --> DLP
    PM --> SP
    PM --> DP
```

Sources: [v1/runtime/runtime.go](), [v1/server/server.go](), [v1/sdk/sdk.go](), [v1/plugins/plugins.go](), [docs/docs/ocp/index.md:8-10]()

| Mode | Entry Point | HTTP Server | Plugin Manager | Use Case |
|---|---|---|---|---|
| Standalone server | `opa run --server` | Yes | Yes | Central policy service / OCP [docs/docs/ocp/guide-deploy-as-a-service.md:68-69]() |
| Sidecar server | `opa run --server` | Yes | Yes | Kubernetes co-located container [docs/docs/deploy/k8s/index.mdx:74-76]() |
| Embedded SDK | `sdk.New()` | No (optional) | Yes | Go application library [v1/sdk/sdk.go]() |
| WASM module | `opa build --target wasm` | No | No | Edge / in-process evaluation [docs/docs/wasm.md:17-21]() |
| REPL / one-shot | `opa run`, `opa eval` | No | No | Development and CI |

---

## Standalone Server

OPA runs as a long-lived HTTP server that external services query via the REST API. This is the pattern used when deploying OPA as a service, often managed by a control plane like OCP to handle Git-based policy management and external datasources [docs/docs/ocp/index.md:12-15]().

**Standalone Server Data Flow**

```mermaid
sequenceDiagram
    participant "Client App" as app
    participant "opa run --server" as srv
    participant "Bundle Service" as bs
    participant "Decision Log Service" as dl

    bs-->>srv: "Bundle download (polling)"
    app->>srv: "POST /v1/data/policy/allow"
    srv-->>app: "{result: true}"
    srv->>dl: "Decision log upload"
```

Sources: [v1/server/server.go](), [v1/plugins/bundle/bundle.go](), [v1/plugins/logs/plugin.go](), [docs/docs/ocp/index.md:16-18]()

### Startup Sequence

`runtime.NewRuntime()` accepts a `Params` struct and produces a `Runtime` object. `Runtime.Init()` loads configuration, instantiates the plugin manager, starts each plugin, and finally starts `server.Server` if `--server` is set.

Key `Params` fields that control server behavior:

| Field | CLI Flag | Effect |
|---|---|---|
| `Addrs` | `--addr` | Listen addresses (e.g., `0.0.0.0:8181`) |
| `H2CEnabled` | `--h2c` | Enable HTTP/2 cleartext |
| `UnixSocket` | `--addr unix:///path/opa.sock` | Unix domain socket |
| `ConfigFile` | `--config-file` | Configuration YAML path |
| `ConfigOverrides` | `--set` | Inline key=value overrides |

Sources: [v1/runtime/runtime.go](), [docs/docs/ocp/guide-deploy-as-a-service.md:89-100]()

---

## Sidecar Pattern (Kubernetes)

OPA runs as a container in the same pod as an application. This pattern supports per-application OPA configuration, is network fault tolerant, and scales with the application [docs/docs/deploy/k8s/index.mdx:18-19]().

**Sidecar Topology**

```mermaid
graph LR
    subgraph "Kubernetes Pod"
        AppContainer["App Container (PEP)"] -- "POST /v1/data\n(localhost:8181)" --> OPASidecar["OPA Sidecar\n(PDP)"]
    end
    BundleService["Bundle Service\n(S3, HTTP, OCI)"] -- "bundle download" --> OPASidecar
    LogService["Decision Log Service"] <-- "log upload" --- OPASidecar
```

Sources: [docs/docs/deploy/k8s/index.mdx:90-103](), [v1/plugins/bundle/bundle.go](), [v1/plugins/logs/plugin.go]()

### Sidecar-Specific Considerations

- **Shared network namespace**: The application and OPA share the loopback interface, allowing communication on `localhost:8181` [docs/docs/deploy/k8s/index.mdx:105-108]().
- **Configuration via Secrets**: In Kubernetes, OPA is often configured using a `Secret` resource mounted into the container [docs/docs/deploy/k8s/index.mdx:55-56]().
- **Readiness Probes**: `GET /health` is used to verify server readiness [docs/docs/ocp/api-reference.md:32-34]().

---

## Kubernetes Admission Controller

OPA can be deployed as a cluster-level service to respond to Kubernetes Admission Review requests [docs/docs/deploy/k8s/index.mdx:28-29]().

**Admission Control Data Flow**

```mermaid
sequenceDiagram
    participant "K8s API Server" as k8s
    participant "OPA (Webhook)" as opa
    participant "Object Storage" as s3

    s3-->>opa: "Bundle download (S3/GCS/Azure)"
    k8s->>opa: "POST /v1/data/k8s/admission (AdmissionReview)"
    opa-->>k8s: "{allowed: true}"
```

Sources: [docs/docs/deploy/k8s/index.mdx:28-32](), [docs/docs/ocp/concepts.md:29-30]()

### Bundle Distribution for Admission Control
For cluster-wide enforcement, OCP can build bundles and push them to external object storage (S3, GCS, Azure) [docs/docs/ocp/concepts.md:10-11](). OPA instances in the cluster are then configured to download these bundles directly from storage.

---

## WebAssembly / Edge Pattern

OPA compiles Rego policies into executable Wasm modules [docs/docs/wasm.md:17-18](). This is not the OPA server running in Wasm, but a planned evaluation path for a specific policy and query [docs/docs/wasm.md:19-20]().

**WASM Integration Code Entities**

```mermaid
graph TD
    subgraph "Build Phase"
        CLI["opa build -t wasm"]
        PLAN["IR Planner"]
        WCOMP["WASM Compiler"]
    end

    CLI --> PLAN
    PLAN --> WCOMP
    WCOMP --> MOD["policy.wasm"]

    subgraph "Runtime Phase"
        MOD --> EVAL["opa_eval()"]
        MOD --> HEAP["opa_malloc() / opa_free()"]
        EVAL --> RES["Policy Result"]
    end
```

Sources: [docs/docs/wasm.md:31-35](), [docs/docs/wasm.md:149-152]()

### WASM Use Cases
- **Low Latency**: In-process evaluation without RPC overhead.
- **Edge Deployment**: Running policies in environments where a Go runtime is unavailable (e.g., browsers, CDNs).
- **Service Mesh**: Using `opa-envoy-plugin` for L7 policy enforcement [docs/docs/deploy/k8s/index.mdx:20-24]().

---

## Bundle Management and Discovery

Regardless of deployment pattern, OPA relies on bundles for policy and data distribution.

### Discovery Service
The discovery feature allows OPA to periodically download a _discovery bundle_ to centrally manage configuration for features like bundle downloading, status reporting, and log uploading [docs/docs/management-discovery.md:5-9]().

### External Data Replication
Data can be replicated into OPA using several options depending on size and consistency needs:
1. **JWT Tokens**: Passing data via authentication tokens [docs/docs/external-data/index.md:10-12]().
2. **Overloading `input`**: Including relevant metadata in the query request [docs/docs/external-data/index.md:57-59]().
3. **Bundle API**: Replicating data in bulk via periodic bundle downloads [docs/docs/external-data/index.md:97-99]().

Sources: [docs/docs/management-discovery.md:11-14](), [docs/docs/external-data/index.md:6-8](), [docs/docs/management-bundles/index.md:16-19]()

---

# Page: SDK and Integrations

# SDK and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/generate-cli-docs/generate.go](build/generate-cli-docs/generate.go)
- [internal/distributedtracing/distributedtracing.go](internal/distributedtracing/distributedtracing.go)
- [internal/distributedtracing/distributedtracing_test.go](internal/distributedtracing/distributedtracing_test.go)
- [internal/gojsonschema/schema.go](internal/gojsonschema/schema.go)
- [internal/gojsonschema/subSchema.go](internal/gojsonschema/subSchema.go)
- [internal/gojsonschema/testdata/draft4/pattern.json](internal/gojsonschema/testdata/draft4/pattern.json)
- [internal/gojsonschema/testdata/draft6/pattern.json](internal/gojsonschema/testdata/draft6/pattern.json)
- [internal/gojsonschema/testdata/draft7/pattern.json](internal/gojsonschema/testdata/draft7/pattern.json)
- [internal/gojsonschema/validation.go](internal/gojsonschema/validation.go)
- [internal/metricsexport/metricsexport.go](internal/metricsexport/metricsexport.go)
- [internal/metricsexport/metricsexport_test.go](internal/metricsexport/metricsexport_test.go)
- [internal/prometheus/prometheus.go](internal/prometheus/prometheus.go)
- [internal/tlsutil/tlsutil.go](internal/tlsutil/tlsutil.go)
- [internal/tlsutil/tlsutil_test.go](internal/tlsutil/tlsutil_test.go)
- [sdk/opa.go](sdk/opa.go)
- [sdk/opa_test.go](sdk/opa_test.go)
- [sdk/test/test.go](sdk/test/test.go)
- [v1/hooks/hooks.go](v1/hooks/hooks.go)
- [v1/runtime/info/info.go](v1/runtime/info/info.go)
- [v1/sdk/opa.go](v1/sdk/opa.go)
- [v1/sdk/opa_internal_test.go](v1/sdk/opa_internal_test.go)
- [v1/sdk/opa_test.go](v1/sdk/opa_test.go)
- [v1/sdk/options.go](v1/sdk/options.go)

</details>



This page provides an overview of how OPA exposes its functionality to external consumers via the Go SDK, how it emits metrics for monitoring systems, and how it connects to the broader ecosystem of integrations.

- For details on the Go SDK API, see [Go SDK](#10.1).
- For Prometheus metrics and monitoring configuration, see [Metrics and Monitoring](#10.2).
- For community integrations and the integrations registry, see [Ecosystem and Integrations](#10.3).

---

## Overview

OPA's integration surface has three main layers:

| Layer | Primary Package | Purpose |
|---|---|---|
| Go SDK | `sdk/`, `v1/sdk/` | Embed OPA policy evaluation in a Go application |
| Metrics | `internal/prometheus/` | Expose runtime metrics via Prometheus |
| Ecosystem | `integrations/` | Community-maintained plugins and adopters |

The SDK is intended for applications that want to embed OPA directly (rather than run it as a separate server). The REST API (covered in [REST API](#4.4)) is the alternative integration path for non-Go languages.

---

## Component Map

**SDK and Integrations – Component Overview**

```mermaid
graph TD
    subgraph "SDK Space"
        A["Application Code"] --> B["sdk.New()"]
        B --> C["v1/sdk.OPA (struct)"]
        C --> D["plugins.Manager"]
        C --> E["bundle.Plugin"]
        C --> F["topdown.Evaluator"]
        C --> G["storage.Store"]
    end
    
    subgraph "Testing Space"
        H["sdk/test.MustNewServer()"] --> I["v1/sdk/test.Server (mock HTTP)"]
        I -.->|"serves bundles to"| E
    end

    subgraph "Monitoring Space"
        J["Prometheus Scraper"] --> K["prometheus.Provider"]
        K --> L["metrics.Metrics (inner)"]
        K --> M["server.Server (HTTP /metrics)"]
    end
```

Sources: [sdk/opa.go:1-42](), [sdk/test/test.go:1-65](), [internal/prometheus/prometheus.go:28-34]()

---

## SDK Package Structure

The root-level `sdk` package is a **compatibility shim** that delegates entirely to `v1/sdk`. Its primary responsibility is setting a default `RegoVersion` when none is specified before calling into the versioned implementation.

**Type aliases in `sdk/opa.go`**

```mermaid
classDiagram
    class "sdk.OPA" {
        <<type alias>>
        = v1.OPA
    }
    class "sdk.Options" {
        <<type alias>>
        = v1.Options
        RegoVersion ast.RegoVersion
        Config io.Reader
        V1Compatible bool
    }
    class "sdk.DecisionOptions" {
        <<type alias>>
        = v1.DecisionOptions
        Path string
        Input interface{}
    }
    class "sdk.DecisionResult" {
        <<type alias>>
        = v1.DecisionResult
        Result interface{}
    }
    class "sdk.PartialOptions" {
        <<type alias>>
        = v1.PartialOptions
    }
    class "sdk.PartialResult" {
        <<type alias>>
        = v1.PartialResult
    }

    "sdk.OPA" --> "sdk.Options" : "created via sdk.New()"
    "sdk.OPA" --> "sdk.DecisionOptions" : "Decision(ctx, opts)"
    "sdk.OPA" --> "sdk.DecisionResult" : "returns"
```

Sources: [sdk/opa.go:14-31]()

### `sdk.New()` Entry Point

`sdk.New()` in [sdk/opa.go:32-37]() performs one operation before calling `v1.New()`: if `opts.RegoVersion` is `ast.RegoUndefined`, it sets it to `ast.DefaultRegoVersion`. This ensures callers using the compatibility shim always get a defined Rego version.

### `IsUndefinedErr()`

[sdk/opa.go:39-41]() exports `IsUndefinedErr()` as a thin delegation to `v1.IsUndefinedErr()`. Use this to distinguish "policy evaluated but was undefined" from a genuine evaluation error.

Sources: [sdk/opa.go:1-42]()

---

## SDK Test Helper

The `sdk/test` package provides a mock HTTP server that simulates a bundle service, enabling integration tests without a real OPA server or bundle endpoint.

**Test Server option functions**

| Function | Description |
|---|---|
| `MustNewServer(opts...)` | Returns a `*Server` or panics [sdk/test/test.go:31-34]() |
| `MockBundle(file, policies)` | Registers a `.tar.gz` bundle at the given path [sdk/test/test.go:10-12]() |
| `MockOCIBundle(ref, policies)` | Registers an OCI-format bundle [sdk/test/test.go:16-18]() |
| `RawBundles(bool)` | Controls bundle serving mode [sdk/test/test.go:41-43]() |
| `Ready(ch)` | Gates server readiness via a channel [sdk/test/test.go:24-26]() |

`sdk/test.MustNewServer()` appends a finalizer option (via `setRegoVersion`) that sets the parser's Rego version to `ast.DefaultRegoVersion` if none has been explicitly specified [sdk/test/test.go:50-65]().

**SDK Test Flow**

```mermaid
sequenceDiagram
    participant T as "Test Code"
    participant S as "sdk/test.Server"
    participant O as "sdk.OPA"
    participant B as "bundle.Plugin"

    T->>S: "MustNewServer(MockBundle(...))"
    S-->>T: "server.URL()"
    T->>O: "sdk.New(ctx, Options{Config: ...})"
    O->>B: "activate bundle from server.URL()"
    B-->>O: "bundle loaded"
    T->>O: "opa.Decision(ctx, DecisionOptions{Path: ...})"
    O-->>T: "DecisionResult{Result: ...}"
    T->>O: "opa.Stop(ctx)"
```

Sources: [sdk/test/test.go:1-65](), [sdk/opa_test.go:17-86]()

---

## Metrics and Monitoring Integration

OPA provides built-in support for Prometheus metrics through the `prometheus.Provider` struct [internal/prometheus/prometheus.go:28-34]().

### Prometheus Provider
The provider wraps a standard `metrics.Metrics` interface and instruments HTTP handlers.
- **`InstrumentHandler`**: Wraps HTTP handlers to record duration and cancellation counts [internal/prometheus/prometheus.go:82-98]().
- **`RegisterEndpoints`**: Adds `/metrics` and `/metrics/alloc_bytes` to the server [internal/prometheus/prometheus.go:76-79]().
- **Default Metrics**: Tracks `http_request_duration_seconds` and `http_request_cancellations` [internal/prometheus/prometheus.go:42-60]().

### Distributed Tracing
OPA supports OpenTelemetry for distributed tracing. The initialization logic resides in `internal/distributedtracing`, supporting both `grpc` and `http` exporters [internal/distributedtracing/distributedtracing.go:129-139]().

Sources: [internal/prometheus/prometheus.go:1-228](), [internal/distributedtracing/distributedtracing.go:98-166]()

---

## Ecosystem

The ecosystem encompasses community-maintained plugins and integrations. These often leverage the `plugins.Manager` to extend OPA's functionality. For example, the SDK itself initializes a `plugins.Manager` to handle background tasks like bundle downloading and status reporting [v1/sdk/opa.go:191-199]().

- For details on how to register an integration, see [Ecosystem and Integrations](#10.3).
- For plugin lifecycle details, see [Plugin Architecture](#7.1).

---

# Page: Go SDK

# Go SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/generate-cli-docs/generate.go](build/generate-cli-docs/generate.go)
- [internal/gojsonschema/schema.go](internal/gojsonschema/schema.go)
- [internal/gojsonschema/subSchema.go](internal/gojsonschema/subSchema.go)
- [internal/gojsonschema/testdata/draft4/pattern.json](internal/gojsonschema/testdata/draft4/pattern.json)
- [internal/gojsonschema/testdata/draft6/pattern.json](internal/gojsonschema/testdata/draft6/pattern.json)
- [internal/gojsonschema/testdata/draft7/pattern.json](internal/gojsonschema/testdata/draft7/pattern.json)
- [internal/gojsonschema/validation.go](internal/gojsonschema/validation.go)
- [sdk/opa.go](sdk/opa.go)
- [sdk/opa_test.go](sdk/opa_test.go)
- [sdk/test/test.go](sdk/test/test.go)
- [v1/hooks/hooks.go](v1/hooks/hooks.go)
- [v1/runtime/info/info.go](v1/runtime/info/info.go)
- [v1/sdk/opa.go](v1/sdk/opa.go)
- [v1/sdk/opa_internal_test.go](v1/sdk/opa_internal_test.go)
- [v1/sdk/opa_test.go](v1/sdk/opa_test.go)
- [v1/sdk/options.go](v1/sdk/options.go)

</details>



This page covers the `sdk` package, which provides a high-level Go API for embedding OPA policy evaluation directly in Go applications. It handles OPA lifecycle, bundle loading, and policy evaluation in a single coherent interface.

For the lower-level evaluation API that operates directly on compiled queries, see the `rego` package documented in [Rego API](#3.2). For the plugin system used underneath, see [Plugin Architecture](#7.1). For server and REST API usage, see [Server Architecture](#4.1).

---

## Package Structure

The `sdk` package at the repository root is a **compatibility shim** that re-exports all types and functions from `github.com/open-policy-agent/opa/v1/sdk`. The actual implementation lives in the `v1` module.

**Package layout:**

| Package | Path | Role |
|---|---|---|
| `sdk` | `sdk/opa.go` | Compat shim; sets default `RegoVersion` |
| `sdk/test` | `sdk/test/test.go` | Test helper server for bundle mocking |
| `v1/sdk` | `v1/sdk/opa.go` | Core implementation |

The shim overrides one behavior: if `Options.RegoVersion` is `ast.RegoUndefined`, `sdk.New` sets it to `ast.DefaultRegoVersion` before delegating to `v1.New`. This ensures backward-compatible Rego version handling for callers on the pre-v1 import path.

Sources: [sdk/opa.go:1-42](), [sdk/test/test.go:1-65](), [v1/sdk/opa.go:1-39]()

---

## Type Aliases

All public types in the `sdk` package are direct aliases of their `v1/sdk` counterparts.

| `sdk` Type | Underlying Type | Purpose |
|---|---|---|
| `OPA` | `v1.OPA` | The running OPA instance |
| `Options` | `v1.Options` | Initialization options for `sdk.New` |
| `DecisionOptions` | `v1.DecisionOptions` | Per-call options for `Decision` |
| `DecisionResult` | `v1.DecisionResult` | Result returned by `Decision` |
| `PartialOptions` | `v1.PartialOptions` | Options for partial evaluation |
| `PartialResult` | `v1.PartialResult` | Result of partial evaluation |
| `PartialQueryMapper` | `v1.PartialQueryMapper` | Maps partial query outputs |
| `RawMapper` | `v1.RawMapper` | Maps raw evaluation outputs |
| `Error` | `v1.Error` | SDK-specific error type |

Sources: [sdk/opa.go:14-30]()

---

## OPA Instance Lifecycle

**Lifecycle diagram: `sdk.New` → `OPA` → `opa.Stop`**

```mermaid
flowchart TD
    A["sdk.New(ctx, Options)"] --> B["RegoVersion check\n(sets DefaultRegoVersion\nif RegoUndefined)"]
    B --> C["v1.New(ctx, opts)"]
    C --> D["OPA instance\n(v1.OPA)"]
    D --> E["opa.Decision(ctx, DecisionOptions)"]
    D --> F["opa.Partial(ctx, PartialOptions)"]
    D --> G["opa.Stop(ctx)"]
    E --> H["DecisionResult"]
    F --> I["PartialResult"]
```

Sources: [sdk/opa.go:32-37](), [sdk/opa_test.go:58-85](), [v1/sdk/opa.go:43-131]()

---

## Initialization: `sdk.New`

```go
func New(ctx context.Context, opts Options) (*OPA, error)
```

`sdk.New` is the single entry point for creating an OPA instance. It accepts an `Options` struct and a `context.Context`.

**Key `Options` fields** (defined in `v1/sdk`):

| Field | Type | Description |
|---|---|---|
| `Config` | `io.Reader` | OPA configuration (JSON/YAML). Controls services, bundles, plugins. |
| `RegoVersion` | `ast.RegoVersion` | Rego language version. Defaults to `ast.DefaultRegoVersion` if unset. |
| `Plugins` | `map[string]plugins.Factory` | Custom plugin factories to register. |
| `Logger` | `logging.Logger` | Logger instance. |
| `ConsoleLogger` | `logging.Logger` | Logger for `print()` statements. |
| `V0Compatible` | `bool` | Force Rego v0 compatibility. |
| `V1Compatible` | `bool` | Force Rego v1 compatibility. |
| `Store` | `storage.Store` | Backing storage for policies/data. |

The `Config` reader accepts the same JSON configuration format used by the OPA server, including `services`, `bundles`, `decision_logs`, and `discovery` sections. Bundle downloads are initiated asynchronously after `New` returns.

Sources: [sdk/opa.go:32-37](), [v1/sdk/options.go:36-97](), [v1/sdk/opa.go:66-131]()

---

## Decision Evaluation

```go
func (opa *OPA) Decision(ctx context.Context, opts DecisionOptions) (*DecisionResult, error)
```

**`DecisionOptions` fields** (defined in `v1/sdk`):

| Field | Type | Description |
|---|---|---|
| `Path` | `string` | Policy path to evaluate, e.g. `"/system/main"`. Defaults to the system `main` entrypoint if empty. |
| `Input` | `interface{}` | The input document. Accepts any Go value that marshals to JSON. |
| `NDBCache` | `NDBuiltinCache` | Non-deterministic built-in cache for stable evaluation. |
| `Instrument` | `bool` | Enable detailed metrics instrumentation. |
| `Metrics` | `metrics.Metrics` | External metrics collector. |
| `Tracer` | `topdown.QueryTracer` | Attach a query tracer for debugging. |

**`DecisionResult` fields:**

| Field | Type | Description |
|---|---|---|
| `Result` | `interface{}` | The policy decision value. `nil` if undefined. |
| `ID` | `string` | Decision ID used in decision log events. |
| `Metrics` | `metrics.Metrics` | Metrics if instrumentation was enabled. |

**Usage pattern from tests:**

```go
result, err := opa.Decision(ctx, sdk.DecisionOptions{})
// result.Result is the value of data.system.main

result, err := opa.Decision(ctx, sdk.DecisionOptions{
    Path:  "/system/str",
})
// result.Result is the value of data.system.str

result, err := opa.Decision(ctx, sdk.DecisionOptions{
    Path:  "/system/loopback",
    Input: map[string]any{"foo": "bar"},
})
// result.Result reflects the input
```

Sources: [sdk/opa_test.go:67-85](), [v1/sdk/opa.go:18-20]()

---

## Error Handling

```go
func IsUndefinedErr(err error) bool
```

`IsUndefinedErr` returns `true` when `Decision` returns an error because the queried path is undefined (no rule matched). This is distinct from a runtime error. Callers should check this to distinguish a policy "deny by default" result from an actual failure.

Sources: [sdk/opa.go:39-41](), [v1/sdk/opa.go:40-41]()

---

## Test Helper: `sdk/test`

The `sdk/test` package provides a mock HTTP server for testing code that uses the SDK. The server simulates bundle endpoints so that tests do not require a real bundle registry.

**Key types and functions:**

| Symbol | Description |
|---|---|
| `Server` | Alias for `v1.Server`. A mock HTTP server with bundle endpoints. |
| `MustNewServer(opts...)` | Creates and starts a `Server`; panics on error. |
| `NewServer(opts...)` | Creates and starts a `Server`; returns an error. |
| `MockBundle(file, policies)` | Option: registers a bundle at the given URL path containing the provided `.rego` files. |
| `MockOCIBundle(ref, policies)` | Option: registers an OCI-format bundle for the given registry reference. |
| `RawBundles(raw)` | Option: serve bundles as raw tar (skip pre-compilation). |
| `ParserOptions(popts)` | Option: set `ast.ParserOptions` (including `RegoVersion`) for parsing bundle modules. |
| `Ready(ch)` | Option: provide a channel to gate the server's health/readiness responses. |

The `sdk/test` shim also injects a default `RegoVersion` (`ast.DefaultRegoVersion`) if none is specified via `ParserOptions`, mirroring the behavior of `sdk.New`.

Sources: [sdk/test/test.go:1-65](), [sdk/opa_test.go:17-86]()

---

## Component Relationships

**Diagram: SDK package structure and dependencies**

```mermaid
flowchart LR
    caller["Caller\n(Go application)"]
    sdkpkg["sdk package\nsdk/opa.go"]
    sdktestpkg["sdk/test package\nsdk/test/test.go"]
    v1sdk["v1/sdk\n(v1.OPA, v1.Options,\nv1.DecisionOptions,\nv1.DecisionResult)"]
    v1sdktest["v1/sdk/test\n(v1.Server,\nv1.MockBundle,\nv1.MustNewServer)"]
    plugins["plugins.Manager"]
    bundles["Bundle Plugin\nbundle/plugin"]
    storage["Storage Layer"]

    caller --> sdkpkg
    caller --> sdktestpkg
    sdkpkg -->|"type aliases +\nRegoVersion shim"| v1sdk
    sdktestpkg -->|"type aliases +\nRegoVersion shim"| v1sdktest
    v1sdk --> plugins
    v1sdk --> storage
    plugins --> bundles
    bundles --> storage
    v1sdktest -->|"mock HTTP bundle server"| v1sdk
```

Sources: [sdk/opa.go:1-42](), [sdk/test/test.go:1-65](), [v1/sdk/opa.go:113-199]()

---

## RegoVersion Handling

The `sdk` shim and the `sdk/test` shim both apply a consistent rule: if `RegoVersion` is `ast.RegoUndefined`, it is set to `ast.DefaultRegoVersion` before any processing.

```mermaid
flowchart TD
    entry["sdk.New(ctx, opts)"]
    check{{"opts.RegoVersion\n== ast.RegoUndefined?"}}
    setDefault["Set opts.RegoVersion\n= ast.DefaultRegoVersion"]
    v1new["v1.New(ctx, opts)"]

    entry --> check
    check -->|"yes"| setDefault
    setDefault --> v1new
    check -->|"no"| v1new
```

The same logic is applied in `sdk/test.setRegoVersion` [sdk/test/test.go:50-65](), which appends a final option to the server's option list that sets `RegoVersion` to `ast.DefaultRegoVersion` if none was provided via `ParserOptions`.

This behavior ensures that code using the non-v1 import path (`github.com/open-policy-agent/opa/sdk`) receives Rego v0 semantics by default, preserving backward compatibility.

Sources: [sdk/opa.go:32-37](), [sdk/test/test.go:50-65](), [v1/sdk/options.go:99-108]()

---

# Page: Metrics and Monitoring

# Metrics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/distributedtracing/distributedtracing.go](internal/distributedtracing/distributedtracing.go)
- [internal/distributedtracing/distributedtracing_test.go](internal/distributedtracing/distributedtracing_test.go)
- [internal/metricsexport/metricsexport.go](internal/metricsexport/metricsexport.go)
- [internal/metricsexport/metricsexport_test.go](internal/metricsexport/metricsexport_test.go)
- [internal/prometheus/prometheus.go](internal/prometheus/prometheus.go)
- [internal/tlsutil/tlsutil.go](internal/tlsutil/tlsutil.go)
- [internal/tlsutil/tlsutil_test.go](internal/tlsutil/tlsutil_test.go)
- [metrics/metrics.go](metrics/metrics.go)
- [v1/ast/strings_bench_test.go](v1/ast/strings_bench_test.go)
- [v1/bundle/file_bench_test.go](v1/bundle/file_bench_test.go)
- [v1/metrics/metrics.go](v1/metrics/metrics.go)
- [v1/metrics/metrics_bench_test.go](v1/metrics/metrics_bench_test.go)
- [v1/metrics/metrics_test.go](v1/metrics/metrics_test.go)
- [v1/server/authorizer/authorizer.go](v1/server/authorizer/authorizer.go)
- [v1/server/server_bench_test.go](v1/server/server_bench_test.go)

</details>



This page documents OPA's metrics collection and monitoring infrastructure, including the Prometheus integration, HTTP handler instrumentation, exposed endpoints, Go runtime metric collection, and distributed tracing capabilities.

For information about the status plugin's broader role in OPA's operational reporting, see [Status Plugin](#7.3). For the plugin manager's lifecycle and configuration, see [Plugin Architecture](#7.1).

---

## Overview

OPA's metrics system consists of two primary layers:

1.  **`metrics.Metrics` interface** (`v1/metrics`): An internal, format-agnostic interface for timers, counters, and histograms used throughout the OPA codebase during evaluation, compilation, and bundle loading.
2.  **Prometheus `Provider`** (`internal/prometheus`): Wraps the inner `metrics.Metrics` instance, augments it with a Prometheus registry, instruments HTTP handlers, and exposes the `/metrics` HTTP endpoint.

Additionally, OPA supports **Distributed Tracing** and **Metrics Export** via OpenTelemetry (OTLP), allowing for pushes to collectors like Jaeger or Honeycomb.

**Architecture diagram — layers and ownership:**

```mermaid
flowchart TD
    subgraph "internal/prometheus"
        P["Provider"]
        DR["durationHistogram\n(http_request_duration_seconds)"]
        CC["cancellationCounters\n(http_request_cancellations)"]
        REG["prometheus.Registry"]
    end

    subgraph "v1/metrics"
        MM["metrics.Metrics\n(interface)"]
        MImpl["metrics.New()\n(default impl)"]
    end

    subgraph "internal/metricsexport"
        ME["metricsexport.Init()"]
        MP["metric.MeterProvider"]
    end

    subgraph "internal/distributedtracing"
        DT["distributedtracing.Init()"]
        TP["trace.TracerProvider"]
    end

    subgraph "HTTP Server"
        SRV["/metrics endpoint"]
        ALLOC["/metrics/alloc_bytes endpoint"]
        IH["InstrumentHandler()"]
    end

    P -->|"wraps"| MM
    MImpl -->|"implements"| MM
    P --> DR
    P --> CC
    P --> REG
    P -->|"RegisterEndpoints"| SRV
    P -->|"RegisterEndpoints"| ALLOC
    P -->|"instruments"| IH
    ME -->|"uses"| REG
    ME --> MP
    DT --> TP
```

Sources: [metrics/metrics.go:34-43](), [internal/prometheus/prometheus.go:28-68](), [internal/metricsexport/metricsexport.go:125-138](), [internal/distributedtracing/distributedtracing.go:98-111]()

---

## `metrics.Metrics` Interface

The `metrics.Metrics` interface (defined in `v1/metrics`) is the abstraction used across OPA internals. The Prometheus `Provider` implements this same interface, so it can be used as a drop-in replacement anywhere OPA accepts a metrics provider.

### Well-Known Metric Names
OPA defines standard keys for performance tracking:
*   `RegoQueryEval`: Time spent in the top-down evaluator. [metrics/metrics.go:19]()
*   `RegoQueryCompile`: Time spent in the compiler. [metrics/metrics.go:18]()
*   `RegoQueryParse`: Time spent parsing Rego queries. [metrics/metrics.go:20]()
*   `RegoLoadBundles`: Time spent loading and activating bundles. [metrics/metrics.go:27]()
*   `ServerHandler`: Total duration of server request handling. [metrics/metrics.go:15]()

### Interface Definition
| Method | Description |
|---|---|
| `Timer(name string) Timer` | Returns a named timer, tracking elapsed time in nanoseconds. [v1/metrics/metrics.go:126]() |
| `Counter(name string) Counter` | Returns a named counter, accumulating increments. [v1/metrics/metrics.go:148]() |
| `Histogram(name string) Histogram` | Returns a named histogram for recording value distributions. [v1/metrics/metrics.go:137]() |
| `All() map[string]any` | Returns a snapshot of all current metric values. [v1/metrics/metrics.go:160]() |
| `Clear()` | Resets all metric values. [v1/metrics/metrics.go:186]() |

Sources: [v1/metrics/metrics.go:52-60](), [metrics/metrics.go:14-29]()

---

## Prometheus `Provider`

The `Provider` struct in `internal/prometheus` is the core Prometheus integration. It manages an isolated `prometheus.Registry` to avoid conflicts with other Go libraries.

### Construction
```go
// Signature from internal/prometheus/prometheus.go:39
func New(inner metrics.Metrics, logger loggerFunc, httpRequestBuckets []float64) *Provider
```
On creation, `New()`:
1.  Creates a new `prometheus.Registry`. [internal/prometheus/prometheus.go:40]()
2.  Registers a `collector()` which provides default Go runtime metrics. [internal/prometheus/prometheus.go:41]()
3.  Registers the `http_request_duration_seconds` histogram vector with labels `code`, `handler`, and `method`. [internal/prometheus/prometheus.go:42-49]()
4.  Registers the `http_request_cancellations` counter vector. [internal/prometheus/prometheus.go:52-60]()

### HTTP Handler Instrumentation
`InstrumentHandler(handler http.Handler, label string) http.Handler` wraps any `http.Handler` to record per-request metrics. [internal/prometheus/prometheus.go:82-98]()

*   **Duration**: Recorded via `promhttp.InstrumentHandlerDuration`.
*   **Cancellations**: Incremented if `r.Context().Err() != nil` after the handler returns, indicating the client disconnected. [internal/prometheus/prometheus.go:94-96]()
*   **Hijacker Support**: The wrapper detects if the `ResponseWriter` implements `http.Hijacker` (common for WebSockets) and preserves this capability. [internal/prometheus/prometheus.go:88-92]()

Sources: [internal/prometheus/prometheus.go:28-68](), [internal/prometheus/prometheus.go:82-98]()

---

## HTTP Endpoints

The `RegisterEndpoints` method installs two standard routes: [internal/prometheus/prometheus.go:76-79]()

| Path | Method | Description |
|---|---|---|
| `/metrics` | `GET` | Full Prometheus text/protobuf format exposition, served via `promhttp.HandlerFor`. |
| `/metrics/alloc_bytes` | `GET` | Returns current total memory allocation (Heap + Stack + Cache + Span). |

The `/metrics/alloc_bytes` endpoint reads `runtime.MemStats` directly. [internal/prometheus/prometheus.go:214-217]() If the query parameter `pretty=true` is provided, it returns a human-readable string (e.g., "15.4MB") via `prettyByteSize`. [internal/prometheus/prometheus.go:220-221]()

Sources: [internal/prometheus/prometheus.go:76-79](), [internal/prometheus/prometheus.go:202-228]()

---

## Distributed Tracing (OTLP)

OPA supports distributed tracing using OpenTelemetry. It can be initialized via `distributedtracing.Init`. [internal/distributedtracing/distributedtracing.go:98]()

### Configuration
The tracing system supports both `grpc` and `http` exporters. [internal/distributedtracing/distributedtracing.go:109]()
*   **Address**: Default `localhost:4317` (gRPC) or `localhost:4318` (HTTP). [internal/distributedtracing/distributedtracing.go:38-40]()
*   **Encryption**: Supports `off`, `tls`, and `mtls`. [internal/distributedtracing/distributedtracing.go:56-58]()
*   **Sample Rate**: Configurable percentage of traces to capture. [internal/distributedtracing/distributedtracing.go:88]()

### Resource Attributes
Traces are enriched with resource information such as `service_name`, `service_version`, and `deployment_environment`. [internal/distributedtracing/distributedtracing.go:141-163]()

Sources: [internal/distributedtracing/distributedtracing.go:84-170]()

---

## Metrics Export (OTLP)

Beyond the pull-based `/metrics` endpoint, OPA can push metrics to an OTLP-compatible collector. This is handled by the `metricsexport` package. [internal/metricsexport/metricsexport.go:125]()

### Initialization Flow
```mermaid
sequenceDiagram
    participant C as "Config"
    participant I as "metricsexport.Init()"
    participant G as "prometheus.Gatherer"
    participant P as "MetricProducer"
    participant R as "PeriodicReader"

    C->>I: "Provide OTLP config & Registry"
    I->>G: "Wrap Registry in Producer"
    I->>P: "NewMetricProducer(WithGatherer)"
    I->>R: "NewPeriodicReader(exporter, interval, producer)"
    R->>G: "Gather() every interval"
    R->>I: "Export to OTLP endpoint"
```

The `Init` function creates a `PeriodicReader` that uses a `MetricProducer` to bridge OPA's Prometheus metrics into the OpenTelemetry metric SDK. [internal/metricsexport/metricsexport.go:184-192]()

Sources: [internal/metricsexport/metricsexport.go:125-197](), [internal/metricsexport/metricsexport.go:36-46]()

---

## Implementation Details

### Timer Implementation
The `timer` struct uses `sync.Mutex` for thread safety and `time.Since` for delta calculation. [v1/metrics/metrics.go:219-224]()
*   **`Start()`**: Captures `time.Now()`. [v1/metrics/metrics.go:225-229]()
*   **`Stop()`**: Calculates nanoseconds since start and adds to the accumulated `value`. It resets the start time to zero to prevent double-counting if `Stop()` is called twice. [v1/metrics/metrics.go:231-244]()

### Histogram Implementation
OPA histograms wrap `github.com/rcrowley/go-metrics`. They use an `ExpDecaySample` (Exponentially Decaying Reservoir) with a default size of 1028 and an alpha of 0.015. [v1/metrics/metrics.go:262-273]()

Sources: [v1/metrics/metrics.go:219-273]()

---

# Page: Ecosystem and Integrations

# Ecosystem and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [ADOPTERS.md](ADOPTERS.md)
- [README.md](README.md)
- [docs/docs/contrib-code.md](docs/docs/contrib-code.md)
- [docs/docs/contrib-docs.md](docs/docs/contrib-docs.md)
- [docs/docs/editor-and-ide-support.md](docs/docs/editor-and-ide-support.md)
- [docs/docs/extensions.md](docs/docs/extensions.md)
- [docs/docs/integration.md](docs/docs/integration.md)
- [docs/imported.json](docs/imported.json)
- [docs/projects/regal/adopters.md](docs/projects/regal/adopters.md)
- [docs/projects/regal/cicd.md](docs/projects/regal/cicd.md)
- [docs/projects/regal/configuration/capabilities.md](docs/projects/regal/configuration/capabilities.md)
- [docs/projects/regal/rules/bugs/import-shadows-rule.md](docs/projects/regal/rules/bugs/import-shadows-rule.md)
- [docs/projects/regal/rules/bugs/invalid-regexp.md](docs/projects/regal/rules/bugs/invalid-regexp.md)
- [docs/projects/regal/rules/bugs/redundant-loop-count.md](docs/projects/regal/rules/bugs/redundant-loop-count.md)
- [docs/projects/regal/rules/custom/naming-convention.md](docs/projects/regal/rules/custom/naming-convention.md)
- [docs/projects/regal/rules/idiomatic/superfluous-object-get.md](docs/projects/regal/rules/idiomatic/superfluous-object-get.md)
- [docs/projects/regal/rules/imports/confusing-alias.md](docs/projects/regal/rules/imports/confusing-alias.md)
- [docs/projects/regal/rules/imports/pointless-import.md](docs/projects/regal/rules/imports/pointless-import.md)
- [docs/src/data/ecosystem/entries/fiber.md](docs/src/data/ecosystem/entries/fiber.md)
- [docs/src/data/ecosystem/entries/lula.md](docs/src/data/ecosystem/entries/lula.md)
- [docs/src/data/ecosystem/entries/tavoai.md](docs/src/data/ecosystem/entries/tavoai.md)
- [docs/src/data/ecosystem/entries/terraform-cloud.md](docs/src/data/ecosystem/entries/terraform-cloud.md)
- [v1/download/config.go](v1/download/config.go)
- [v1/download/config_test.go](v1/download/config_test.go)
- [v1/download/download.go](v1/download/download.go)
- [v1/download/download_test.go](v1/download/download_test.go)
- [v1/download/oci_download.go](v1/download/oci_download.go)
- [v1/download/oci_download_test.go](v1/download/oci_download_test.go)
- [v1/download/oci_downloader.go](v1/download/oci_downloader.go)
- [v1/download/testharness.go](v1/download/testharness.go)
- [v1/test/e2e/print/print_test.go](v1/test/e2e/print/print_test.go)
- [v1/util/backoff.go](v1/util/backoff.go)

</details>



This page describes the broader OPA ecosystem: how third-party projects register integrations, the structure of ecosystem entries in the repository, the categories of integrations that exist, known production adopters, and editor/IDE support. For details on embedding OPA in Go code, see [Go SDK](#10.1). For Prometheus metrics integration, see [Metrics and Monitoring](#10.2).

---

## Overview

OPA has a large ecosystem of community-maintained integrations spanning Kubernetes controllers, CI/CD tools, authorization sidecars, editor plugins, cloud providers, and policy management platforms. These integrations are tracked in two primary ways:

| Resource | Purpose |
|---|---|
| `ADOPTERS.md` | Organizations using OPA in production |
| `docs/src/data/ecosystem/entries/` | Curated ecosystem directory entries |
| `docs/static/img/ecosystem-entry-logos/` | Logos for ecosystem entries |
| `docs/docs/editor-and-ide-support.md` | Editor and IDE integrations |

The OPA website renders the ecosystem directory at `/ecosystem/` by processing the markdown files in `docs/src/data/ecosystem/entries/`. The website source code manages filtering by label, feature, and inventor.

Sources: [README.md:26-29](), [docs/docs/contrib-docs.md:53-60](), [docs/docs/contrib-docs.md:135-150]()

---

## Ecosystem Entry Format

Each integration in the ecosystem directory is represented as a Markdown file with structured YAML frontmatter. The file is stored at `docs/src/data/ecosystem/entries/<id>.md` and a corresponding logo at `docs/static/img/ecosystem-entry-logos/<id>.{png|svg}`.

**Example: Terraform Cloud entry**
[docs/src/data/ecosystem/entries/terraform-cloud.md:1-36]()

**Example: Fiber web framework entry**
[docs/src/data/ecosystem/entries/fiber.md:1-16]()

**Example: Lula compliance engine entry**
[docs/src/data/ecosystem/entries/lula.md:1-18]()

### Frontmatter Schema

| Field | Type | Description |
|---|---|---|
| `title` | string | Display name of the project |
| `subtitle` | string | Optional short description |
| `software` | list | Tags for associated software (e.g. `terraform`, `kubernetes`) |
| `labels.category` | string | Category classification (e.g. `compliance`, `application`, `publiccloud`) |
| `labels.layer` | string | Architecture layer (e.g. `library`, `orchestration`) |
| `tutorials` | list | URLs to tutorials |
| `videos` | list | Video entries with `title`, `speakers`, `venue`, `link` |
| `inventors` | list | GitHub organization IDs of creators |
| `code` | list | Links to source repositories |
| `docs_features` | map | Feature tags linking to OPA docs sections (e.g. `go-integration`, `terraform`) |

The `docs_features` map ties an entry to a specific OPA documentation feature area. This is used by the website to cross-link ecosystem entries with relevant documentation sections.

**Ecosystem entry file structure**

```
docs/
  src/
    data/
      ecosystem/
        entries/
          <id>.md          ← frontmatter + description
  static/
    img/
      ecosystem-entry-logos/
        <id>.png           ← logo (same id as entry file)
        <id>.svg
```

Sources: [docs/src/data/ecosystem/entries/terraform-cloud.md:1-36](), [docs/src/data/ecosystem/entries/fiber.md:1-16](), [docs/src/data/ecosystem/entries/lula.md:1-18](), [docs/docs/contrib-docs.md:135-150]()

---

## Integration Patterns

OPA integrations generally follow patterns based on the interface used: the REST API, the Go SDK, or WebAssembly.

**Integration pattern overview**

```mermaid
flowchart TD
    PEP["Policy_Enforcement_Point"]

    subgraph "Go_Process"
        GoSDK["sdk.New() / rego.New()"]
        GoLib["Go_library_embedded"]
    end

    subgraph "Sidecar_Network"
        RestAPI["server.Server\n/v1/data/{path}"]
        WASM["WASM_module\nopa_eval()"]
    end

    PEP -->|"in-process_Go"| GoSDK
    PEP -->|"low-level_Go_API"| GoLib
    PEP -->|"HTTP_POST"| RestAPI
    PEP -->|"in-process_WASM"| WASM

    GoSDK --> OPA["OPA_Engine"]
    GoLib --> OPA
    RestAPI --> OPA
    WASM --> OPA
```

| Pattern | Entry Point | When to Use |
|---|---|---|
| Go SDK | `sdk.New` in `sdk/` package | Go services requiring clean high-level API with management |
| Go low-level API | `rego.New` in `rego/` package | Go services needing fine-grained control over evaluation |
| REST API | `POST /v1/data/{path}` | Non-Go services, polyglot environments, sidecar deployments |
| WASM | `opa_eval` in compiled `.wasm` | Edge deployments, browser, non-Go runtimes requiring high performance |

Sources: [README.md:31-38](), [docs/docs/integration.md:10-37](), [docs/docs/integration.md:182-195]()

---

## Sub-projects and Tools

Several sub-projects and tools are closely related to OPA but are maintained in separate repositories or as distinct CLI tools.

**OPA Tooling and Sub-project Map**

```mermaid
graph TD
    OPA["OPA_Core\ngithub.com/open-policy-agent/opa"]

    Gatekeeper["Gatekeeper\nKubernetes_Admission_Control"]
    Conftest["Conftest\nConfig_file_validation"]
    Regal["Regal\nRego_Linter"]
    Library["Library\nReusable_Rego_policies"]

    OPA --> Gatekeeper
    OPA --> Conftest
    OPA --> Regal
    OPA --> Library
```

| Sub-project / Tool | Purpose |
|---|---|
| **Gatekeeper** | Kubernetes admission controller using OPA; CRD-based policy management. |
| **Conftest** | Validates structured config files (YAML, HCL, Dockerfile) using Rego policies. |
| **Regal** | A linter for Rego. Uses OPA capabilities for version-specific linting. |
| **Library** | Shared Rego policy library for Kubernetes, HTTP authz, and more. |

Sources: [docs/docs/contrib-docs.md:151-160](), [docs/projects/regal/adopters.md:23-38](), [docs/projects/regal/configuration/capabilities.md:10-26]()

---

## Production Adopters

Production adopters are tracked in `ADOPTERS.md`. Each entry describes the organization, its use case, and links to relevant blog posts or talks.

**Common use cases among adopters**

```mermaid
graph LR
    OPA_Core["OPA_Engine"]

    K8s["Kubernetes_Admission_Control\n(Intuit, Capital_One, Goldman_Sachs)"]
    Microauth["Microservice_Authorization\n(Netflix, Atlassian, Pinterest, Appsflyer)"]
    CICD["CI/CD_Policy_Enforcement\n(Plex_Systems, ControlPlane)"]
    Cloud["Cloud_Security_Compliance\n(Elastic, Fugue/Snyk, Cloudsmith)"]
    IAM["IAM_Fine-grained_AuthZ\n(Chef_Automate, APIwiz)"]

    OPA_Core --> K8s
    OPA_Core --> Microauth
    OPA_Core --> CICD
    OPA_Core --> Cloud
    OPA_Core --> IAM
```

**Selected adopters by deployment pattern**

| Organization | Deployment Pattern | Notes |
|---|---|---|
| **Netflix** | Sidecar | Thousands of instances, polyglot services. |
| **Atlassian** | Per-host sidecar | Policies distributed via S3; custom log infrastructure. |
| **Pinterest** | Sidecar | High-scale Kafka authorization. |
| **Capital One** | Admission Controller | Enforces image registry allowlisting and resource requirements. |
| **Chef Automate** | Embedded (Go API) | Uses OPA's Partial Evaluation to reduce evaluation time. |
| **Elastic** | Embedded | CSPM and KSPM solutions tracking misconfigurations on AWS, GCP, and Azure. |

Sources: [ADOPTERS.md:1-106]()

---

## Editor and IDE Support

Editor integrations provide syntax highlighting, diagnostics, and debugging for Rego.

| Editor | Integration | Features |
|---|---|---|
| **VS Code** | `tsandall.opa` extension | Language server, debug adapter, live diagnostics, formatting. |
| **Neovim** | `tree-sitter-rego` | Syntax highlighting and LSP support via OPA. |
| **Vim** | `tsandall/vim-rego` | Syntax highlighting. |
| **IntelliJ IDEA** | `opa-idea-plugin` | Syntax support. |

The **Rego Playground** (`play.openpolicyagent.org`) provides a browser-based editor for experimenting with and sharing policies.

Sources: [README.md:11-12](), [docs/docs/editor-and-ide-support.md:1-36]()

---

## Adding an Integration to the Ecosystem Directory

To register a project in the OPA Ecosystem Directory, submit a PR to the OPA repository with two files:

1. A Markdown file at `docs/src/data/ecosystem/entries/<id>.md`
2. A logo at `docs/static/img/ecosystem-entry-logos/<id>.{png|svg}`

**Process flow for ecosystem additions**

```mermaid
sequenceDiagram
    participant C as Contributor
    participant R as OPA_Repository
    participant N as Netlify_Preview
    participant W as OPA_Website

    C->>R: PR: add <id>.md and <id>.png
    R->>N: Trigger preview build
    N-->>C: Preview URL for review
    R->>R: Maintainer merges PR
    R->>W: Netlify deploys to production
```

Sources: [docs/docs/contrib-docs.md:135-150](), [docs/docs/contrib-docs.md:115-123]()

---

## Community Channels

| Channel | Purpose |
|---|---|
| **OPA Slack** | Primary chat for users (`#help`) and contributors (`#contributors`). |
| **GitHub Discussions** | Asynchronous questions and community discussions. |
| **Slack `#ecosystem`** | Sharing talks, blogs, and ecosystem projects. |

Sources: [README.md:20-23](), [docs/docs/contrib-docs.md:131-134]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/link-checker.yaml](.github/workflows/link-checker.yaml)
- [.github/workflows/nightly.yaml](.github/workflows/nightly.yaml)
- [.github/workflows/post-merge.yaml](.github/workflows/post-merge.yaml)
- [.github/workflows/post-tag.yaml](.github/workflows/post-tag.yaml)
- [.github/workflows/pull-request.yaml](.github/workflows/pull-request.yaml)
- [.github/workflows/release-vulnerability-check.yaml](.github/workflows/release-vulnerability-check.yaml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.go-version](.go-version)
- [COMMUNITY_GUIDELINES.md](COMMUNITY_GUIDELINES.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [build/gen-windows-versioninfo.sh](build/gen-windows-versioninfo.sh)
- [docs/devel/DEVELOPMENT.md](docs/devel/DEVELOPMENT.md)
- [internal/prometheus/prometheus_go1.17.go](internal/prometheus/prometheus_go1.17.go)
- [internal/prometheus/prometheus_test.go](internal/prometheus/prometheus_test.go)
- [logo/logo.ico](logo/logo.ico)
- [main_windows.go](main_windows.go)
- [test/cases/cases.go](test/cases/cases.go)

</details>



This page provides an overview of the OPA development workflow: how to build from source, the CI/CD automation, code quality tooling, the release process, and the contribution model. Detailed documentation for each area is in the child pages:

- Build system targets and cross-compilation: see [Build System](#11.1)
- Unit, integration, and end-to-end tests: see [Testing Framework](#11.2)
- GitHub Actions pipeline details: see [CI/CD Pipeline](#11.3)
- Linting, SAST, and security scanning: see [Code Quality and Security](#11.4)
- Step-by-step release checklist: see [Release Process](#11.5)
- Commit messages, PR templates, adding built-ins: see [Contributing Guidelines](#11.6)

---

## Development Environment

OPA is a Go project. The required Go version is recorded in `.go-version` and read automatically by all CI jobs. As of the current version, the project uses Go 1.26.2.

Building the WASM components requires Docker (used to run the WASM builder image). Most targets detect Docker availability and skip WASM steps if Docker is not running.

**Key environment variables:**

| Variable | Default | Purpose |
|---|---|---|
| `CGO_ENABLED` | `1` | Required for WASM-enabled builds and race detection |
| `WASM_ENABLED` | `1` | Adds `-tags=opa_wasm` to Go build/test |
| `GOFLAGS` | `-buildmode=exe` | Forces executable output mode |
| `DOCKER_RUNNING` | auto-detected | Skips Docker-dependent targets when `0` |

Sources: [.go-version:1-1](), [.github/workflows/nightly.yaml:24-24]()

---

## Build System

The `Makefile` is the single entry point for all build, test, and release operations. It coordinates the generation of WASM binaries and Go code.

**Primary development targets:**

| Target | Description |
|---|---|
| `build` | Compiles the OPA binary for the host platform |
| `generate` | Runs `wasm-lib-build` and `go generate` to sync artifacts |
| `test` | Runs the full Go test suite including WASM-tagged tests |
| `image` | Builds the OPA Docker image |
| `wasm-lib-build` | Builds the WASM runtime library using the WASM builder |

Sources: [.github/workflows/pull-request.yaml:109-109](), [.github/workflows/post-merge.yaml:25-25](), [.github/workflows/post-tag.yaml:25-25]()

---

## CI/CD Pipeline

OPA uses GitHub Actions exclusively. The system is designed to be modular and parallelized.

| Workflow File | Trigger | Primary Purpose |
|---|---|---|
| `.github/workflows/pull-request.yaml` | `pull_request`, `merge_group` | Validate all PR changes with parallel jobs |
| `.github/workflows/post-merge.yaml` | Push to `main` | Build/deploy edge release and update generated code |
| `.github/workflows/post-tag.yaml` | Push any tag | Build and publish versioned release artifacts |
| `.github/workflows/nightly.yaml` | Schedule (Sun–Thu) | Race detector, fuzzer, perf, and vulnerability scans |
| `.github/workflows/benchmarks.yaml` | Push to `main`, manual | Track performance benchmarks over time |
| `.github/workflows/codeql-analysis.yml` | Push to `main`/`release-*` | Static security analysis for multiple languages |
| `.github/workflows/scorecards.yml` | Weekly, push to `main` | OpenSSF supply-chain security analysis |
| `.github/workflows/release-vulnerability-check.yaml` | Schedule (Sun–Thu) | Scan the latest stable release for new vulnerabilities |

**Workflow Event Routing:**

```mermaid
graph TD
    PR["Pull Request Event"] --> PR_WF[".github/workflows/pull-request.yaml"]
    PUSH_MAIN["Push to main"] --> PM_WF[".github/workflows/post-merge.yaml"]
    PUSH_MAIN --> BENCH_WF[".github/workflows/benchmarks.yaml"]
    PUSH_TAG["Push Tag (v*)"] --> PT_WF[".github/workflows/post-tag.yaml"]
    CRON["Scheduled (Nightly)"] --> NIGHT_WF[".github/workflows/nightly.yaml"]
    CRON --> VULN_WF[".github/workflows/release-vulnerability-check.yaml"]

    PM_WF --> EDGE_REL["Edge Release (Docker/S3)"]
    PT_WF --> STABLE_REL["Stable Release (GitHub/Docker)"]
```

Sources: [.github/workflows/pull-request.yaml:1-3](), [.github/workflows/post-merge.yaml:1-6](), [.github/workflows/post-tag.yaml:6-9](), [.github/workflows/nightly.yaml:2-5](), [.github/workflows/release-vulnerability-check.yaml:2-5]()

---

### PR Check: Rego-Driven Job Selection

The `pull-request.yaml` workflow uses a specialized `check-changes` job to optimize CI runtime. It uses `opa eval` with a Rego policy `build/policy/pr-check/pr_check.rego` to determine which test suites need to run based on the files modified in the PR.

**PR Job Selection Logic:**

```mermaid
graph TD
    GIT_DIFF["git diff / GitHub API"] --> OPA_EVAL["opa eval --data build/policy/pr-check/pr_check.rego"]
    OPA_EVAL --> OUTPUTS["Outputs: go, wasm, docs, rego, yaml"]
    
    OUTPUTS -- "go=true" --> GO_JOBS["Go Build, Test, Lint, Race Detector"]
    OUTPUTS -- "wasm=true" --> WASM_JOBS["WASM Runtime Build & Test"]
    OUTPUTS -- "docs=true" --> DOCS_JOBS["Docs Build & Link Check"]
    OUTPUTS -- "rego=true" --> REGO_JOBS["Rego Check PR"]
```

Sources: [.github/workflows/pull-request.yaml:70-86](), [.github/workflows/pull-request.yaml:101-101](), [.github/workflows/pull-request.yaml:123-123]()

---

## Code Quality and Security

OPA employs a multi-layered security and quality strategy:

| Tool | Purpose | Frequency |
|---|---|---|
| `golangci-lint` | Go linting and style checks | Every PR |
| `CodeQL` | Static analysis for `cpp`, `go`, `javascript`, `python` | Every Push |
| `govulncheck` | Scan for known Go vulnerabilities | Nightly & Release |
| `Trivy` | Vulnerability scanning for images and repo | Nightly |
| `Scorecard` | Supply-chain security (OSSF) | Weekly |
| `zizmor` | GitHub Actions workflow security linting | Internal |

Sources: [.github/workflows/codeql-analysis.yml:33-33](), [.github/workflows/nightly.yaml:114-115](), [.github/workflows/scorecards.yml:35-39](), [.github/workflows/release-vulnerability-check.yaml:50-51]()

---

## Release Process

The release process is semi-automated, triggered by git tags.

1. **Tagging**: A maintainer pushes a tag (e.g., `v1.2.3`).
2. **Build**: `post-tag.yaml` triggers, building binaries for Linux, Windows, and Darwin (amd64 and arm64).
3. **Artifacts**: Binaries are uploaded to GitHub Releases and Docker images are pushed to Docker Hub.
4. **Verification**: The `release-vulnerability-check.yaml` workflow monitors the release for new CVEs post-deployment.

**Release Automation Entities:**

```mermaid
graph LR
    subgraph "Automation Scripts"
        G_REL["build/github-release.sh"]
        C_WASM["build/commit-wasm-bins.sh"]
        C_DOCS["build/commit-cli-docs.sh"]
    end

    TAG["Git Tag"] --> PT_WF[".github/workflows/post-tag.yaml"]
    PT_WF --> G_REL
    G_REL --> GH_ASSETS["GitHub Release Assets"]
    
    PM_WF[".github/workflows/post-merge.yaml"] --> C_WASM
    PM_WF --> C_DOCS
```

Sources: [.github/workflows/post-tag.yaml:146-150](), [.github/workflows/post-merge.yaml:43-43](), [.github/workflows/post-merge.yaml:64-64]()

---

## Contributing Guidelines

Contributions are managed through GitHub Pull Requests. Key requirements include:
- **DCO/Sign-off**: Commits must be signed.
- **Dependency Updates**: Managed via Dependabot for `gomod`, `npm`, and `github-actions`.
- **Documentation**: Changes to CLI commands require updating documentation, which is automated via `docs-generate-cli-docs`.

Sources: [.github/dependabot.yml:1-39](), [.github/workflows/post-merge.yaml:25-25]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [ast/builtins.go](ast/builtins.go)
- [ast/capabilities.go](ast/capabilities.go)
- [builtin_metadata.json](builtin_metadata.json)
- [capabilities.json](capabilities.json)
- [capabilities/v0.66.0.json](capabilities/v0.66.0.json)
- [capabilities/v0.68.0.json](capabilities/v0.68.0.json)
- [capabilities/v0.69.0.json](capabilities/v0.69.0.json)
- [capabilities/v0.70.0.json](capabilities/v0.70.0.json)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/functions/badge.ts](docs/functions/badge.ts)
- [internal/cmd/genopacapabilities/main.go](internal/cmd/genopacapabilities/main.go)
- [internal/compiler/wasm/optimizations.go](internal/compiler/wasm/optimizations.go)
- [netlify.toml](netlify.toml)
- [version/version.go](version/version.go)
- [wasm/Dockerfile](wasm/Dockerfile)
- [wasm/Makefile](wasm/Makefile)
- [wasm/src/lib/math.h](wasm/src/lib/math.h)
- [wasm/src/lib/wctype.h](wasm/src/lib/wctype.h)
- [wasm/src/libc++/__config_site](wasm/src/libc++/__config_site)
- [wasm/src/libc++/__threading_support](wasm/src/libc++/__threading_support)
- [wasm/src/libc++/hash.cc](wasm/src/libc++/hash.cc)
- [wasm/src/libc++/minimal.cc](wasm/src/libc++/minimal.cc)

</details>



This page documents OPA's Makefile-based build system: how to build the OPA binary from source, run tests, build Docker images, and produce release artifacts. It covers the key `Makefile` targets, build variables, platform targets, and the code generation step that must precede compilation.

For the GitHub Actions workflows that invoke these targets, see [11.3](). For the release process specifically, see [11.5](). For the testing infrastructure details, see [11.2]().

---

## Overview

The build system is controlled from the root [Makefile:1-571](). It coordinates:

- Code generation (WASM binary embedding, `go generate`)
- Go compilation for multiple platforms
- WASM library building via Docker
- Docker image construction in several variants
- Linting and code quality checks
- Release artifact production

Almost all meaningful work is delegated to `go`, `docker`, and shell scripts under the `build/` directory.

**Build System Architecture**

```mermaid
flowchart TD
    Makefile["Makefile"]
    generate["generate"]
    go_build["go-build"]
    wasm_lib_build["wasm-lib-build"]
    go_generate["go generate"]
    go_test["go-test"]
    wasm_test["wasm-test"]
    check["check"]
    image["image"]
    image_quick["image-quick"]
    ci_targets["ci-go-%"]
    release_dir["_release/VERSION/"]
    docker_hub["Docker Hub\nopenpolicyagent/opa"]
    s3["S3\nopa-releases"]

    Makefile --> generate
    generate --> wasm_lib_build
    generate --> go_generate
    wasm_lib_build --> |"copies opa.wasm"| internal_wasm["internal/compiler/wasm/opa/opa.wasm"]
    go_build --> generate
    go_test --> generate
    Makefile --> go_build
    Makefile --> go_test
    Makefile --> wasm_test
    Makefile --> check
    Makefile --> image
    image --> go_build
    image --> image_quick
    image_quick --> |"docker build"| docker_hub
    ci_targets --> |"docker run golang:VERSION"| Makefile
    go_build --> |"opa_OS_ARCH"| release_dir
    release_dir --> docker_hub
    release_dir --> s3
```

Sources: [Makefile:1-571]()

---

## Key Build Variables

These variables control the build's behavior and are set at the top of the `Makefile`.

| Variable | Default | Purpose |
|---|---|---|
| `VERSION` | from `build/get-build-version.sh` | OPA version string embedded in binary [Makefile:5-5]() |
| `CGO_ENABLED` | `1` | Enables CGO; required for WASM builds [Makefile:7-7]() |
| `WASM_ENABLED` | `1` | Adds `-tags=opa_wasm` to Go build [Makefile:8-8]() |
| `GOFLAGS` | `"-buildmode=exe"` | Passed to all `go` invocations [Makefile:9-9]() |
| `GOVERSION` | from `.go-version` file | Go toolchain version used for builds [Makefile:18-18]() |
| `GOARCH` | from `go env GOARCH` | Target architecture [Makefile:19-19]() |
| `GOOS` | from `go env GOOS` | Target OS [Makefile:20-20]() |
| `GO_TAGS` | `opa_wasm` (when WASM_ENABLED=1) | Build tags passed to Go compiler [Makefile:22-27]() |
| `BIN` | `opa_$(GOOS)_$(GOARCH)` | Output binary name [Makefile:55-55]() |
| `RELEASE_DIR` | `_release/$(VERSION)` | Where release artifacts are placed [Makefile:67-67]() |
| `RELEASE_BUILD_IMAGE` | `golang:$(GOVERSION)-trixie` | Docker image for CI builds [Makefile:65-65]() |
| `DOCKER_IMAGE` | `openpolicyagent/opa` | Docker image name [Makefile:58-58]() |
| `DOCKER_PLATFORMS` | `linux/amd64,linux/arm64` | Platforms for manifest list pushes [Makefile:53-53]() |
| `GOLANGCI_LINT_VERSION` | `v2.9.0` | golangci-lint version run in Docker [Makefile:29-29]() |
| `LDFLAGS` | version strings | Embeds `Hostname` and `VERSION_CHECK_URL` [Makefile:73-75]() |

The `LDFLAGS` variable injects build-time values into `version.Hostname` in `version/version.go` and the internal version check URL [version/version.go:23-27]().

Sources: [Makefile:1-75](), [version/version.go:1-27]()

---

## Build Tags

OPA uses Go build tags to control feature inclusion.

| Tag | Effect |
|---|---|
| `opa_wasm` | Includes WASM policy evaluation support [Makefile:25-25]() |
| `opa_no_oci` | Excludes OCI registry bundle download support |
| `slow` | Enables slow-running tests (used in `go-test`) [Makefile:134-134]() |
| `noisy` | Enables noisy benchmark tests [Makefile:154-154]() |
| `wasm_sdk_e2e` | Enables WASM SDK end-to-end tests [Makefile:158-158]() |

Sources: [Makefile:23-27](), [Makefile:134-158]()

---

## Development Targets

These are the targets used day-to-day during development.

**Development Target Flow**

```mermaid
flowchart LR
    all["all"]
    build["build"]
    test["test"]
    perf["perf"]
    wasm_sdk_e2e["wasm-sdk-e2e-test"]
    check["check"]
    go_build["go-build"]
    go_test["go-test"]
    go_test_short["go-test-short"]
    wasm_test["wasm-test"]
    wasm_lib_test["wasm-lib-test"]
    wasm_rego_test["wasm-rego-test"]
    race_detector["race-detector"]
    test_coverage["test-coverage"]
    generate["generate"]
    fmt["fmt"]
    clean["clean"]
    fuzz["fuzz"]

    all --> build
    all --> test
    all --> perf
    all --> wasm_sdk_e2e
    all --> check
    build --> go_build
    go_build --> generate
    test --> go_test
    test --> wasm_test
    wasm_test --> wasm_lib_test
    wasm_test --> wasm_rego_test
    go_test --> generate
    go_test_short --> generate
    race_detector --> generate
    test_coverage --> generate
    perf --> generate
    wasm_sdk_e2e --> generate
```

Sources: [Makefile:83-182]()

### Common Targets

| Target | Command Invoked | Description |
|---|---|---|
| `all` | — | Runs `build test perf wasm-sdk-e2e-test check` [Makefile:85-85]() |
| `generate` | `wasm-lib-build` then `go generate` | Generates all code-generated files [Makefile:95-100]() |
| `build` | `go-build` | Builds the OPA binary for the current platform [Makefile:102-103]() |
| `install` | `go install` | Installs OPA into `$GOPATH/bin` [Makefile:110-112]() |
| `test` | `go-test wasm-test` | Runs all unit tests [Makefile:114-115]() |
| `test-short` | `go test -short` | Runs tests with the `-short` flag [Makefile:125-126]() |
| `go-test` | `go test -tags=...,slow ./...` | Runs Go tests with slow tests enabled [Makefile:132-134]() |
| `go-test-short` | `go test -tags=... -short ./...` | Runs Go tests without slow tests [Makefile:137-138]() |
| `race-detector` | `go test -race` | Runs tests with Go's race detector [Makefile:140-142]() |
| `test-coverage` | `go test -coverprofile` | Generates `coverage.txt` [Makefile:144-146]() |
| `perf` | `go test -bench=.` | Runs all Go benchmarks [Makefile:148-150]() |
| `check` | `golangci-lint run` in Docker | Runs the linter [Makefile:160-166]() |
| `fmt` | `golangci-lint run --fix` in Docker | Auto-fixes lint issues [Makefile:168-174]() |
| `clean` | `rm -f opa_*_*` | Removes built binaries [Makefile:176-178]() |
| `fuzz` | `go test -fuzz ...` | Runs the AST fuzzer for `FUZZ_TIME` [Makefile:180-182]() |

The `check` and `fmt` targets run `golangci/golangci-lint` in Docker. If Docker is not running, they print a warning and skip [Makefile:165-174]().

Sources: [Makefile:83-182]()

---

## Code Generation

The `generate` target is a prerequisite for almost all build and test targets.

```mermaid
flowchart TD
    generate["make generate"]
    wasm_lib_build["wasm-lib-build"]
    docker_wasm["Docker: wasm/Makefile ensure-builder build"]
    copy_wasm["cp wasm/_obj/opa.wasm\ninternal/compiler/wasm/opa/opa.wasm"]
    copy_callgraph["cp wasm/_obj/callgraph.csv\ninternal/compiler/wasm/opa/callgraph.csv"]
    go_generate["go generate ./..."]
    goversioninfo["goversioninfo (Windows only)"]

    generate --> wasm_lib_build
    wasm_lib_build --> docker_wasm
    docker_wasm --> copy_wasm
    docker_wasm --> copy_callgraph
    generate --> goversioninfo
    generate --> go_generate
```

What `generate` does:

1. **`wasm-lib-build`**: Runs `make ensure-builder build` inside the `wasm/` subdirectory [Makefile:222-222](), inside Docker [wasm/Makefile:98-103](). This compiles the C/C++ WASM runtime using LLVM. The resulting `opa.wasm` and `callgraph.csv` are copied into `internal/compiler/wasm/opa/` [Makefile:223-224]() where they are embedded into the Go binary via `go:embed`.
2. **`goversioninfo`** (Windows only): Installs and runs `goversioninfo` to produce `resource.syso`, which embeds Windows version metadata into the binary [Makefile:97-99]().
3. **`go generate`**: Runs all `//go:generate` directives found in the codebase [Makefile:100-100]().

If Docker is not running, `wasm-lib-build` is skipped with a warning [Makefile:226-226](). Any pre-existing `opa.wasm` in the repository is used instead.

Sources: [Makefile:95-101](), [Makefile:219-227](), [wasm/Makefile:97-103]()

---

## WASM Targets

| Target | Description |
|---|---|
| `wasm-test` | Runs `wasm-lib-test` and `wasm-rego-test` [Makefile:216-217]() |
| `wasm-lib-build` | Builds the C/C++ WASM runtime in Docker [Makefile:219-227]() |
| `wasm-lib-test` | Tests the C/C++ WASM runtime in Docker [Makefile:229-235]() |
| `wasm-rego-test` | Runs Rego-level WASM tests via `build/run-wasm-rego-tests.sh` [Makefile:237-243]() |
| `wasm-lib-clean` | Cleans the `wasm/_obj/` directory [Makefile:245-246]() |
| `wasm-sdk-e2e-test` | Runs `internal/wasm/sdk/test/e2e` with the `wasm_sdk_e2e` tag [Makefile:156-158]() |
| `wasm-rego-testgen-install` | Installs the `wasm-rego-testgen` CLI tool [Makefile:249-251]() |

All WASM targets that require Docker will skip with a warning if Docker is not available [Makefile:234-243]().

Sources: [Makefile:215-252]()

---

## Cross-Compilation Targets

OPA produces binaries for multiple platforms. These are controlled by the `ci-build-*` targets.

**Cross-Compilation Target Map**

```mermaid
flowchart LR
    build_all["build-all-platforms"]

    linux["ci-build-linux\n(CGO, dynamic)"]
    linux_static["ci-build-linux-static\n(CGO_ENABLED=0, WASM_ENABLED=0)"]
    darwin["ci-build-darwin\n(CGO, dynamic)"]
    darwin_arm64_static["ci-build-darwin-arm64-static\n(CGO_ENABLED=0, WASM_ENABLED=0)"]
    windows["ci-build-windows\n(zig cc cross-compiler)"]

    release_dir["_release/VERSION/"]

    build_all --> linux
    build_all --> linux_static
    build_all --> darwin
    build_all --> darwin_arm64_static
    build_all --> windows

    linux --> release_dir
    linux_static --> release_dir
    darwin --> release_dir
    darwin_arm64_static --> release_dir
    windows --> release_dir
```

| Target | Platform | Suffix | CGO | WASM |
|---|---|---|---|---|
| `ci-build-linux` | `linux/GOARCH` | _(none)_ | 1 | 1 |
| `ci-build-linux-static` | `linux/GOARCH` | `_static` | 0 | 0 |
| `ci-build-darwin` | `darwin/GOARCH` | _(none)_ | 1 | 1 |
| `ci-build-darwin-arm64-static` | `darwin/arm64` | `_static` | 0 | 0 |
| `ci-build-windows` | `windows/amd64` | `.exe` | 1 | 1 |

Each target calls `make build` with appropriate `GOOS`, `GOARCH`, `CGO_ENABLED`, and `WASM_ENABLED` [Makefile:287-339](), moves the binary to `$(RELEASE_DIR)/`, and produces a `.sha256` checksum file.

Sources: [Makefile:287-339]()

---

## Docker Image Targets

Four image variants are produced for each release.

| Variant | Base Image | Binary Suffix | Tag Suffix |
|---|---|---|---|
| Standard (dynamic) | `chainguard/glibc-dynamic` | _(none)_ | _(none)_ |
| Debug | `chainguard/glibc-dynamic:latest-dev` | _(none)_ | `-debug` |
| Static | `chainguard/static:latest` | `_static` | `-static` |
| Static-debug | `chainguard/busybox:latest-glibc` | `_static` | `-static-debug` |

The `Dockerfile` accepts `BASE`, `BIN_DIR`, `BIN_SUFFIX`, `TARGETOS`, and `TARGETARCH` build arguments [Dockerfile:5-23](). It uses Docker BuildKit's automatic platform injection (`TARGETOS`, `TARGETARCH`) to select the correct binary from `BIN_DIR` [Dockerfile:20-24]().

**Image Build Flow**

```mermaid
flowchart TD
    image["make image"]
    ci_build_linux["ci-go-ci-build-linux"]
    ci_build_linux_static["ci-go-ci-build-linux-static"]
    image_quick["image-quick\n(image-quick-ARCH)"]
    docker_build_standard["docker build\nBASE=chainguard/glibc-dynamic"]
    docker_build_debug["docker build\nBASE=chainguard/glibc-dynamic:latest-dev"]
    docker_build_static["docker build\nBASE=chainguard/static:latest\nBIN_SUFFIX=_static"]
    docker_build_static_debug["docker build\nBASE=chainguard/busybox:latest-glibc\nBIN_SUFFIX=_static"]

    image --> ci_build_linux
    image --> ci_build_linux_static
    image --> image_quick
    image_quick --> docker_build_standard
    image_quick --> docker_build_debug
    image_quick --> docker_build_static
    image_quick --> docker_build_static_debug
```

Sources: [Makefile:341-427](), [Dockerfile:1-28]()

---

## Version Embedding

The OPA version is determined at build time by `build/get-build-version.sh`, which reads git tags [Makefile:5-5](). It is injected via linker flags [Makefile:73-75]().

The `version` package re-exports these from `v1/version`:

- `version.Version` — the OPA semver string [version/version.go:13-13]()
- `version.GoVersion` — Go runtime version [version/version.go:16-16]()
- `version.Platform` — `GOOS/GOARCH` [version/version.go:19-19]()
- `version.Hostname` — injected at link time from `$(BUILD_HOSTNAME)` [version/version.go:26-26]()
- `version.Vcs`, `version.Timestamp` — VCS info [version/version.go:24-25]()

Sources: [version/version.go:1-27](), [Makefile:5-74]()

---

## Documentation and Packaging Targets

| Target | Description |
|---|---|
| `docs-%` | Delegates to `docs/Makefile` [Makefile:192-194]() |
| `man` | Generates man pages via `build/gen-man.sh` into `man/` [Makefile:196-198]() |
| `deb` | Generates a Debian package via `build/gen-deb.sh` [Makefile:206-208]() |
| `netlify-latest` | Builds the production docs site for Netlify [netlify.toml:3-3]() |

The `docs/Makefile` manages the Docusaurus-based documentation website [docs/Makefile:1-76](). Key targets include `docs-install`, `docs-build`, and `docs-fmt` [docs/Makefile:1-38]().

Sources: [Makefile:189-211](), [docs/Makefile:1-76](), [netlify.toml:1-41]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/generate-extended-cases/exceptions.yaml](build/generate-extended-cases/exceptions.yaml)
- [build/generate-extended-cases/extended_cases.go](build/generate-extended-cases/extended_cases.go)
- [build/generate-extended-cases/extended_cases_test.go](build/generate-extended-cases/extended_cases_test.go)
- [build/generate-extended-cases/testdata/plus_sign_builtin_only.json](build/generate-extended-cases/testdata/plus_sign_builtin_only.json)
- [cmd/formats/formats.go](cmd/formats/formats.go)
- [cmd/test.go](cmd/test.go)
- [cmd/test_test.go](cmd/test_test.go)
- [cover/cover.go](cover/cover.go)
- [e2e/api/compile/prisma/.gitignore](e2e/api/compile/prisma/.gitignore)
- [e2e/api/compile/prisma/index.js](e2e/api/compile/prisma/index.js)
- [e2e/api/compile/prisma/package-lock.json](e2e/api/compile/prisma/package-lock.json)
- [e2e/api/compile/prisma/package.json](e2e/api/compile/prisma/package.json)
- [e2e/api/compile/prisma/prisma.config.ts](e2e/api/compile/prisma/prisma.config.ts)
- [e2e/api/compile/prisma/prisma/schema.prisma](e2e/api/compile/prisma/prisma/schema.prisma)
- [e2e/go.mod](e2e/go.mod)
- [e2e/go.sum](e2e/go.sum)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/wasm/sdk/test/e2e/exceptions.yaml](internal/wasm/sdk/test/e2e/exceptions.yaml)
- [internal/wasm/sdk/test/e2e/external_test.go](internal/wasm/sdk/test/e2e/external_test.go)
- [profiler/profiler.go](profiler/profiler.go)
- [tester/reporter.go](tester/reporter.go)
- [tester/runner.go](tester/runner.go)
- [tester/runner_test.go](tester/runner_test.go)
- [v1/ast/fuzz_test.go](v1/ast/fuzz_test.go)
- [v1/rego/plugins.go](v1/rego/plugins.go)
- [v1/test/cases/cases.go](v1/test/cases/cases.go)
- [v1/test/cases/internal/fmtcases/main.go](v1/test/cases/internal/fmtcases/main.go)
- [v1/test/cases/testdata/testdata.go](v1/test/cases/testdata/testdata.go)
- [v1/tester/fixture_test.go](v1/tester/fixture_test.go)
- [v1/tester/reporter.go](v1/tester/reporter.go)
- [v1/tester/reporter_test.go](v1/tester/reporter_test.go)
- [v1/tester/runner.go](v1/tester/runner.go)
- [v1/tester/runner_test.go](v1/tester/runner_test.go)
- [v1/tester/testdata/JSONReporter.json](v1/tester/testdata/JSONReporter.json)
- [v1/tester/testdata/JSONReporter_sorted.json](v1/tester/testdata/JSONReporter_sorted.json)

</details>



This page documents OPA's testing infrastructure: how Go unit tests, Rego-based policy tests, end-to-end tests, benchmarks, and fuzz tests are organized and executed. For the `opa test` CLI command's user-facing behavior, see [5.5](). For how CI workflows execute these tests, see [11.3]().

---

## Overview

OPA's testing infrastructure spans several distinct layers:

| Layer | Location | Purpose |
|---|---|---|
| Go unit tests | `*_test.go` throughout repo | Test individual Go packages |
| Rego policy tests | `tester/` package | Discover and run `test_`-prefixed Rego rules |
| End-to-end tests | `e2e/` (separate module) | Full stack integration against live OPA server and databases |
| CLI script tests | `*.txtar` files in `*/script/` dirs | Test CLI commands via `testscript` |
| WASM conformance tests | `test/cases/`, `v1/test/cases/` | YAML-encoded test cases for WASM evaluation |
| Fuzz tests | `ast/` package | Go native fuzzer for parser and compiler |
| Benchmarks | `*_bench_test.go` throughout repo | Performance regression tracking |

---

## Go Unit Tests

Standard Go test files (`*_test.go`) exist in every package. The primary test helper utilities live in `v1/util/test/` and are imported throughout the codebase. The project requires Go 1.25.0 as of the current `go.mod` [go.mod:3-3]().

---

## The `tester` Package (Rego Test Runner)

The `tester` package implements the discovery and execution engine for Rego-based policy tests. It is the engine behind both `opa test` and the `tester.Run` Go API.

**Test Discovery Convention:**

- Rules with names prefixed `test_` are executed as test cases [v1/tester/runner.go:37-37]().
- Rules with names prefixed `todo_test_` are discovered but skipped [v1/tester/runner.go:40-40]().

These are exposed as constants in the public `tester` package [tester/runner.go:19-22]().

### `Runner`

`Runner` (aliased to `v1.Runner` [tester/runner.go:42-42]()) is the central type for test execution. `NewRunner()` creates a `Runner` with `ast.DefaultRegoVersion` set [tester/runner.go:45-47]().

**Runner execution methods:**

| Method | Returns | Description |
|---|---|---|
| `RunTests(ctx, txn)` | `chan *Result, error` | Executes standard Rego tests [v1/tester/runner.go:54-54]() |
| `RunBenchmarks(ctx, txn, opts)` | `chan *Result, error` | Executes tests as benchmarks [cmd/test.go:199-199]() |

### `Result`

Each `*tester.Result` represents one test execution [v1/tester/runner.go:137-150](). It tracks the location, package, name, duration, and whether it failed or was skipped. It also contains `SubResults` for tests that use nested or parameterized evaluation [v1/tester/runner.go:149-149]().

### Loading Modules and Bundles

The `tester` package provides high-level helpers to prepare the environment:

| Function | Description |
|---|---|
| `tester.Load(args, filter)` | Load Rego files from paths into modules + in-memory store [tester/runner.go:52-54]() |
| `tester.LoadWithRegoVersion(args, filter, version)` | Same, with explicit `RegoVersion` [tester/runner.go:58-60]() |
| `tester.LoadBundles(args, filter)` | Load paths as bundles [tester/runner.go:63-65]() |

**Test Runner Data Flow Diagram**

```mermaid
flowchart TD
    A["opaTest() (cmd/test.go)"] --> B["compileAndSetupTests()"]
    B --> C["ast.NewCompiler()"]
    B --> D["tester.NewRunner() (tester/runner.go)"]
    D --> E["runner.SetCompiler()"]
    D --> F["runner.SetStore()"]
    D --> G["runner.SetModules() / SetBundles()"]
    D --> H["runner.SetCoverageQueryTracer()"]
    A --> I["runner.RunTests() OR runner.RunBenchmarks()"]
    I --> J["chan *tester.Result"]
    J --> K["filterTrace() (cmd/test.go)"]
    K --> L["Reporter.Report()"]
    L --> M["PrettyReporter (v1/tester/reporter.go)"]
    L --> N["JSONReporter"]
    L --> O["JSONCoverageReporter"]
```

Sources: [cmd/test.go:97-157](), [tester/runner.go:25-71](), [v1/tester/runner.go:262-275]()

---

## Reporters

Reporter implementations are defined in `tester/reporter.go`, aliased from `v1/tester` [tester/reporter.go:1-22]().

| Type | Output Format |
|---|---|
| `PrettyReporter` | Human-readable text; supports verbose, benchmark, and variable display modes. |
| `JSONReporter` | JSON array of test results. |
| `JSONCoverageReporter` | JSON coverage report; includes threshold enforcement. |

`JSONCoverageReporter` raises a `cover.CoverageThresholdError` if the coverage percentage is below the threshold [cmd/test.go:230-233]().

---

## Coverage Tracking (`cover` Package)

The `cover` package implements `topdown.QueryTracer` to collect coverage data during evaluation [cover/cover.go:1-37]().

| Type | Purpose |
|---|---|
| `cover.Cover` | Collects raw coverage data during evaluation. |
| `cover.Report` | Aggregated coverage report across multiple files. |
| `cover.CoverageThresholdError` | Returned when coverage is below the configured threshold [cmd/test.go:230-231](). |

---

## `testCommandParams` and CLI Logic

The `opa test` command is backed by `testCommandParams` [cmd/test.go:41-69]().

**Trace Filtering**
`filterTrace()` applies an explain-mode filter to the raw `[]*topdown.Event` trace attached to a failing test result [cmd/test.go:246-270](). It defaults to showing both notes and fail events if verbose is set [cmd/test.go:250-251]().

**Watch Mode**
When `--watch` is set, `startWatcher()` creates a watcher over input paths [cmd/test.go:177-177](). On file changes, tests are automatically re-run.

---

## End-to-End Tests (`e2e/` module)

The `e2e/` directory is a **separate Go module** [e2e/go.mod:1-1](). It uses a `replace` directive to point back to the local OPA checkout [e2e/go.mod:6-6]().

It leverages `testcontainers-go` [e2e/go.mod:15-15]() to spin up live database containers for integration testing, including:
- **MySQL**: via `go-sql-driver/mysql` [e2e/go.mod:10-10]()
- **PostgreSQL**: via `lib/pq` [e2e/go.mod:12-12]()
- **SQL Server**: via `microsoft/go-mssqldb` [e2e/go.mod:13-13]()
- **SQLite**: via `modernc.org/sqlite` [e2e/go.mod:16-16]()

**Module Relationship Diagram**

```mermaid
flowchart LR
    subgraph "E2E Module (e2e/go.mod)"
        E2ETests["End-to-End Tests"]
        TC["testcontainers-go"]
        DBDrivers["mysql, pq, mssqldb, sqlite drivers"]
    end

    subgraph "Main Module (go.mod)"
        TesterPkg["tester package"]
        Topdown["topdown engine"]
        Storage["storage/inmem"]
    end

    E2ETests -->|"replace github.com/open-policy-agent/opa => ../"| MainModule
    E2ETests --> TC
    E2ETests --> DBDrivers
    MainModule --> TesterPkg
    MainModule --> Topdown
```

Sources: [e2e/go.mod:1-17](), [go.mod:1-63]()

---

## Benchmarking

Rego-level benchmarks are executed via `runner.RunBenchmarks()` [cmd/test.go:199-199](). 
- `testing.Init()` is called to ensure default values for flags are set, preventing panics during standalone benchmark execution [cmd/test.go:191-194]().
- `BenchmarkOptions` allow for reporting memory allocations via `benchMem` [cmd/test.go:196-198]().

---

## Fuzz Testing

OPA uses Go's native fuzzing. A key fuzzer exists in the `ast` package [v1/ast/fuzz_test.go:1-20](). These tests are typically run nightly to identify edge cases in the parser and compiler.

---

## Test Infrastructure Component Map

This diagram maps key code entities to their implementation files:

```mermaid
flowchart TD
    subgraph "CLI Entry"
        opaTest["opaTest()\ncmd/test.go"]
        params["testCommandParams\ncmd/test.go"]
    end

    subgraph "Core Tester"
        Runner["v1.Runner\nv1/tester/runner.go"]
        Result["v1.Result\nv1/tester/runner.go"]
        Load["v1.LoadWithRegoVersion()\nv1/tester/runner.go"]
    end

    subgraph "Reporters"
        PrettyRep["PrettyReporter\nv1/tester/reporter.go"]
        JSONRep["JSONReporter\nv1/tester/reporter.go"]
    end

    subgraph "Coverage"
        CoverTracer["cover.Cover\nv1/cover/cover.go"]
    end

    opaTest --> params
    opaTest --> Runner
    Runner --> Result
    Runner --> Load
    opaTest --> PrettyRep
    opaTest --> JSONRep
    Runner --> CoverTracer
```

Sources: [cmd/test.go:41-157](), [v1/tester/runner.go:42-262](), [v1/tester/reporter.go:1-20](), [v1/cover/cover.go:1-30]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/link-checker.yaml](.github/workflows/link-checker.yaml)
- [.github/workflows/nightly.yaml](.github/workflows/nightly.yaml)
- [.github/workflows/post-merge.yaml](.github/workflows/post-merge.yaml)
- [.github/workflows/post-tag.yaml](.github/workflows/post-tag.yaml)
- [.github/workflows/pull-request.yaml](.github/workflows/pull-request.yaml)
- [.github/workflows/release-vulnerability-check.yaml](.github/workflows/release-vulnerability-check.yaml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [build/policy/pr-check/pr_check.rego](build/policy/pr-check/pr_check.rego)
- [build/policy/pr-check/pr_check_test.rego](build/policy/pr-check/pr_check_test.rego)
- [docs/docs/cicd.md](docs/docs/cicd.md)
- [docs/docs/contrib-adding-builtin-functions.md](docs/docs/contrib-adding-builtin-functions.md)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Open Policy Agent (OPA) project. It details the automated workflows for code validation, testing, building, and release.

## Pipeline Overview

OPA uses GitHub Actions as its CI/CD platform. The pipeline is composed of several workflows, each triggered by specific repository events:

| Workflow File | Trigger | Purpose |
|---|---|---|
| `pull-request.yaml` | `pull_request`, `merge_group` | Validates code before merging; uses dynamic check selection |
| `post-merge.yaml` | `push` to `main` | Syncs generated code/docs, runs coverage, deploys edge release |
| `post-tag.yaml` | `push` of any tag | Builds release artifacts, creates GitHub release, publishes images |
| `nightly.yaml` | Schedule (Sun–Thu 08:00 UTC) | Extended tests, race detection, fuzzing, and performance benchmarks |
| `benchmarks.yaml` | `push` to `main` | Runs Go benchmarks and publishes results to the `benchmarks` branch |
| `codeql-analysis.yml` | `push` to `main`/`release-*` | CodeQL static analysis across cpp, go, javascript, and python |
| `scorecards.yml` | Schedule (weekly) + `push` | OSSF Scorecard supply chain security checks |
| `release-vulnerability-check.yaml` | Schedule (Sun–Thu 08:00 UTC) | Vulnerability scans against the latest published release |
| `link-checker.yaml` | Schedule (monthly) | Checks for broken documentation links in the repo and site |

**Sources:** [ .github/workflows/pull-request.yaml:1-3 ](), [ .github/workflows/post-merge.yaml:1-6 ](), [ .github/workflows/post-tag.yaml:1-9 ](), [ .github/workflows/nightly.yaml:1-5 ](), [ .github/workflows/benchmarks.yaml:1-6 ](), [ .github/workflows/codeql-analysis.yml:14-17 ](), [ .github/workflows/scorecards.yml:8-11 ](), [ .github/workflows/release-vulnerability-check.yaml:1-5 ](), [ .github/workflows/link-checker.yaml:1-7 ]()

### Workflow Event Flow

```mermaid
flowchart TD
    "PR_Event"["pull_request / merge_group"] --> "pull-request.yaml"
    "Push_Main"["push to main"] --> "post-merge.yaml"
    "Push_Main" --> "benchmarks.yaml"
    "Push_Tag"["push tag '*'"] --> "post-tag.yaml"
    "Cron_Nightly"["Schedule (Nightly)"] --> "nightly.yaml"
    "Cron_Nightly" --> "release-vulnerability-check.yaml"

    subgraph "pull-request.yaml"
        "check-changes" --> "DynamicJobs"["Parallel Test/Build Jobs"]
    end

    subgraph "post-merge.yaml"
        "gen"["generate"] --> "deploy-edge"
        "gen" --> "deploy-wasm-builder"
    end

    subgraph "post-tag.yaml"
        "tag-gen"["generate"] --> "release-builds"
        "release-builds" --> "publish-release"
    end
```

**Sources:** [ .github/workflows/pull-request.yaml ](), [ .github/workflows/post-merge.yaml ](), [ .github/workflows/post-tag.yaml ](), [ .github/workflows/nightly.yaml ]()

---

## Pull Request Workflow

The `pull-request.yaml` workflow is designed for high efficiency by only running jobs relevant to the files changed in a PR.

### Dynamic Check Selection via Rego

The `check-changes` job [ .github/workflows/pull-request.yaml:17-18 ]() determines which test suites to run. It fetches the list of changed files and evaluates them using a Rego policy located at `build/policy/pr-check/pr_check.rego` [ .github/workflows/pull-request.yaml:70-74 ]().

The policy `package policy["pr-check"]` [ build/policy/pr-check/pr_check.rego:1 ]() categorizes changes into five categories:
- **`go`**: Triggered by `.go` files, `go.mod`, `Makefile`, or files in `internal/`, `v1/`, etc. [ build/policy/pr-check/pr_check.rego:73-83 ]()
- **`wasm`**: Triggered by changes in `wasm/`, `ast/`, `internal/compiler/wasm/`, etc. [ build/policy/pr-check/pr_check.rego:85-91 ]()
- **`docs`**: Triggered by changes in `docs/` or root files like `netlify.toml` [ build/policy/pr-check/pr_check.rego:65-71 ]()
- **`rego`**: Triggered by `.rego` files or the root `Makefile` [ build/policy/pr-check/pr_check.rego:93-99 ]()
- **`yaml`**: Triggered by `.yaml` or `.yml` files [ build/policy/pr-check/pr_check.rego:101-104 ]()

### PR Workflow Execution Logic

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions Runner
    participant API as GitHub API
    participant OPA as OPA CLI (eval)
    participant Rego as pr_check.rego

    GHA->>API: Fetch changed files (pull_request/merge_group)
    API-->>GHA: changed_files.json
    GHA->>OPA: opa eval --input changed_files.json --data pr_check.rego
    OPA->>Rego: Evaluate changes[type]
    Rego-->>OPA: { "changes": { "go": true, "wasm": false, ... } }
    OPA-->>GHA: opa_result.json
    GHA->>GHA: Set outputs (go, wasm, docs, rego, yaml)
```

**Sources:** [ .github/workflows/pull-request.yaml:50-86 ](), [ build/policy/pr-check/pr_check.rego:65-104 ]()

### Key Jobs in PR Check

| Job | Dependency / `if` Condition | Purpose |
|---|---|---|
| `generate` | `needs.check-changes.outputs.go == 'true'` | Runs `make clean generate` to verify code generation [ .github/workflows/pull-request.yaml:101-109 ]() |
| `go-build` | `needs.check-changes.outputs.go == 'true'` | Matrix build for Linux, Windows, and Darwin (amd64/arm64) [ .github/workflows/pull-request.yaml:120-154 ]() |
| `go-test` | `needs.check-changes.outputs.go == 'true'` | Runs `make test-coverage` and `make e2e` [ .github/workflows/pull-request.yaml:193-214 ]() |
| `wasm` | `needs.check-changes.outputs.wasm == 'true'` | Runs `make ci-wasm` and WASM SDK E2E tests [ .github/workflows/pull-request.yaml:318-333 ]() |
| `rego-check-pr` | `needs.check-changes.outputs.rego == 'true'` | Runs `opa test` and `regal lint` on internal policies [ .github/workflows/pull-request.yaml:500-510 ]() |
| `gh-actions-lint`| `needs.check-changes.outputs.yaml == 'true'`| Runs `zizmor` to lint GitHub Actions workflows [ .github/workflows/pull-request.yaml:475-485 ]() |

---

## Post-Merge and Release Workflows

### Post-Merge (Edge Release)
When code is merged to `main`, the `post-merge.yaml` workflow:
1. **Syncs Generated Code**: Runs `make clean generate docs-generate-cli-docs`. If changes are detected (e.g., in WASM binaries or CLI docs), the `wasm-updater` or `cli-docs-updater` bot commits and pushes them back to `main` [ .github/workflows/post-merge.yaml:15-73 ]().
2. **Builds Binaries**: Compiles OPA for all supported platforms [ .github/workflows/post-merge.yaml:89-170 ]().
3. **Deploys Edge**: Runs `make deploy-ci` to push the `edge` Docker images and upload binaries to the S3 release bucket [ .github/workflows/post-merge.yaml:171-205 ]().

### Post-Tag (Version Release)
The `post-tag.yaml` workflow handles official releases:
1. **Artifact Generation**: Builds binaries for Linux, Windows, and Darwin [ .github/workflows/post-tag.yaml:27-109 ]().
2. **Docker Deployment**: Runs `make release-ci` to build and push versioned Docker images [ .github/workflows/post-tag.yaml:136-144 ]().
3. **GitHub Release**: Executes `./build/github-release.sh` to create the GitHub release and attach the compiled assets [ .github/workflows/post-tag.yaml:146-150 ]().

---

## Nightly and Security Scans

### Nightly Validation
The `nightly.yaml` workflow performs intensive testing that is too slow for PRs:
- **Race Detection**: Runs `make ci-go-race-detector` with `CGO_ENABLED=1` [ .github/workflows/nightly.yaml:14-24 ]().
- **Native Fuzzing**: Runs `go test ./ast -fuzz FuzzParseStatementsAndCompileModules` for 1 hour to find parser crashes [ .github/workflows/nightly.yaml:37-56 ]().
- **Performance**: Runs `make ci-go-perf` to track performance regressions [ .github/workflows/nightly.yaml:73-83 ]().
- **Vulnerability Checks**: Runs `govulncheck ./...` and Trivy scans on the `edge` image and repo filesystem [ .github/workflows/nightly.yaml:98-115 ](), [ .github/workflows/nightly.yaml:189-216 ]().

### Release Vulnerability Check
The `release-vulnerability-check.yaml` workflow specifically targets the **latest stable release** rather than the current `main` branch. It fetches the latest release tag via the GitHub API and runs `govulncheck` and Trivy scans against that specific version [ .github/workflows/release-vulnerability-check.yaml:14-62 ]().

---

## Benchmarking Pipeline

The `benchmarks.yaml` workflow automates performance tracking:
1. **Change Detection**: Like the PR workflow, it uses `pr_check.rego` to see if Go code changed [ .github/workflows/benchmarks.yaml:13-65 ]().
2. **Execution**: Calls the reusable `.github/workflows/run-benchmarks.yaml` workflow [ .github/workflows/benchmarks.yaml:66-76 ]().
3. **Notebook Update**: Updates a performance notebook and pushes the results to the `benchmarks` branch [ .github/workflows/benchmarks.yaml:77-117 ]().

---

## Dependency Management

### Dependabot
OPA uses Dependabot [ .github/dependabot.yml ]() to manage updates for:
- **Go Modules**: Scans `/` and `/e2e` directories monthly [ .github/dependabot.yml:3-8 ]().
- **GitHub Actions**: Updates workflow actions monthly [ .github/dependabot.yml:30-33 ]().
- **NPM**: Manages dependencies in the E2E Prisma test directory [ .github/dependabot.yml:20-23 ]().

### Link Checker
The `link-checker.yaml` workflow runs monthly to ensure documentation integrity. it uses `lychee` to check both the generated documentation site (`docs/build`) and the raw repository files [ .github/link-checker.yaml:25-42 ](). If broken links are found, it automatically creates a GitHub issue [ .github/link-checker.yaml:58-65 ]().

**Sources:** [ .github/workflows/nightly.yaml ](), [ .github/workflows/benchmarks.yaml ](), [ .github/workflows/release-vulnerability-check.yaml ](), [ .github/workflows/link-checker.yaml ](), [ .github/dependabot.yml ]()

---

# Page: Code Quality and Security

# Code Quality and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/link-checker.yaml](.github/workflows/link-checker.yaml)
- [.github/workflows/nightly.yaml](.github/workflows/nightly.yaml)
- [.github/workflows/post-merge.yaml](.github/workflows/post-merge.yaml)
- [.github/workflows/post-tag.yaml](.github/workflows/post-tag.yaml)
- [.github/workflows/pull-request.yaml](.github/workflows/pull-request.yaml)
- [.github/workflows/release-vulnerability-check.yaml](.github/workflows/release-vulnerability-check.yaml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.golangci.yaml](.golangci.yaml)
- [cmd/exec.go](cmd/exec.go)
- [cmd/exec_test.go](cmd/exec_test.go)
- [cmd/internal/exec/exec.go](cmd/internal/exec/exec.go)
- [cmd/internal/exec/exec_test.go](cmd/internal/exec/exec_test.go)
- [cmd/internal/exec/json_reporter.go](cmd/internal/exec/json_reporter.go)
- [cmd/internal/exec/json_reporter_test.go](cmd/internal/exec/json_reporter_test.go)
- [cmd/internal/exec/params.go](cmd/internal/exec/params.go)
- [cmd/internal/exec/params_test.go](cmd/internal/exec/params_test.go)
- [cmd/internal/exec/parser.go](cmd/internal/exec/parser.go)
- [cmd/internal/exec/parser_test.go](cmd/internal/exec/parser_test.go)
- [cmd/internal/exec/std_in_reader.go](cmd/internal/exec/std_in_reader.go)
- [v1/test/e2e/distributedtracing/distributedtracing_test.go](v1/test/e2e/distributedtracing/distributedtracing_test.go)

</details>



This page documents the tools, workflows, and configurations OPA uses to maintain code quality and security across the codebase. It covers static analysis, linting, vulnerability scanning, supply chain security checks, and dependency management.

For information about the CI/CD pipeline that runs these tools, see [CI/CD Pipeline](#11.3). For information about the test framework itself, see [Testing Framework](#11.2).

---

## Overview

OPA applies several automated quality and security checks at different points in the development lifecycle: on every pull request, on every merge to `main`, on a nightly schedule, and against published releases. Each check is implemented as a distinct GitHub Actions workflow job.

**Tool-to-workflow mapping:**

| Tool | Trigger | Workflow File |
|---|---|---|
| `golangci-lint` | Pull Request | [.github/workflows/pull-request.yaml]() |
| `yamllint` | Pull Request | [.github/workflows/pull-request.yaml]() |
| `zizmor` | Pull Request | [.github/workflows/pull-request.yaml]() |
| Regal (Rego lint) | Pull Request | [.github/workflows/pull-request.yaml]() |
| Go race detector | Pull Request, Nightly | [.github/workflows/pull-request.yaml](), [.github/workflows/nightly.yaml]() |
| Go fuzzer | Nightly | [.github/workflows/nightly.yaml]() |
| CodeQL | Push to `main`/`release-*` | [.github/workflows/codeql-analysis.yml]() |
| Trivy (image + fs) | Nightly, Release | [.github/workflows/nightly.yaml](), [.github/workflows/release-vulnerability-check.yaml]() |
| `govulncheck` | Nightly, Release | [.github/workflows/nightly.yaml](), [.github/workflows/release-vulnerability-check.yaml]() |
| OpenSSF Scorecard | Weekly, Push to `main` | [.github/workflows/scorecards.yml]() |
| Dependabot | Monthly | [.github/dependabot.yml]() |

---

## Static Analysis and Linting

### Go Linting (`golangci-lint`)

The `go-lint` job in [.github/workflows/pull-request.yaml:230-243]() runs `make check` on every pull request that modifies Go-related files. The `make check` target invokes `golangci-lint` using the configuration in `.golangci.yaml`.

This job runs only when the `check-changes` step determines that Go files have changed [.github/workflows/pull-request.yaml:101]().

### YAML Linting (`yamllint`)

The `yaml-lint` job [.github/workflows/pull-request.yaml:245-258]() runs `make check-yaml-tests` when `.yaml` or `.yml` files change. The lint format is set to `github` for inline PR annotations via the `YAML_LINT_FORMAT` environment variable [.github/workflows/pull-request.yaml:254]().

### GitHub Actions Linting (`zizmor`)

The `gh-actions-lint` job [.github/workflows/pull-request.yaml:262-275]() runs `zizmor` against all workflow files whenever YAML files change. `zizmor` detects security issues specific to GitHub Actions syntax, such as template injection vulnerabilities. The workflow itself contains `# zizmor: ignore[...]` annotations in places where known-safe patterns would otherwise trigger false positives [.github/workflows/pull-request.yaml:40]().

### Rego Policy Linting (Regal)

The `rego-check-pr` job [.github/workflows/pull-request.yaml:472-508]() handles three checks for Rego files:

1. **Unit tests** — runs `opa test --schema build/policy/schema --bundle build/policy` [.github/workflows/pull-request.yaml:494]()
2. **File policy checks** — evaluates `data.files.deny[message]` against the PR's changed file list using `--fail-defined` [.github/workflows/pull-request.yaml:495-502]()
3. **Regal lint** — runs `regal lint --format github .` across the repository [.github/workflows/pull-request.yaml:504-507]()

---

## Pull Request Check Selection via Rego Policy

The PR workflow uses a Rego policy to decide which check jobs to run based on which files changed. This avoids running every check on documentation-only or YAML-only PRs.

**PR check selection flow:**

```mermaid
flowchart TD
    PR["Pull Request event"] --> fetch["Fetch changed files\n(GitHub API or git diff)"]
    fetch --> eval["opa eval\nbuild/policy/pr-check/pr_check.rego"]
    eval --> go_out["changes.go"]
    eval --> wasm_out["changes.wasm"]
    eval --> docs_out["changes.docs"]
    eval --> rego_out["changes.rego"]
    eval --> yaml_out["changes.yaml"]
    go_out -->|"true"| golint["go-lint\ngo-test\ngo-build\nrace-detector"]
    wasm_out -->|"true"| wasmjob["wasm"]
    docs_out -->|"true"| docsjobs["docs-build\ndocs-lint-check\ndocs-spell-check"]
    rego_out -->|"true"| regojob["rego-check-pr"]
    yaml_out -->|"true"| yamljob["yaml-lint\ngh-actions-lint"]
```

Sources: [.github/workflows/pull-request.yaml:14-94]()

The `check-changes` job fetches the list of files modified in the PR [.github/workflows/pull-request.yaml:50-59]() and passes them as input to `opa eval` using the policy at `build/policy/pr-check/pr_check.rego` [.github/workflows/pull-request.yaml:70-74]().

---

## Go Race Detector

The Go race detector is run in two contexts:

- **Pull requests** — the `race-detector` job [.github/workflows/pull-request.yaml:324-343]() runs `make ci-go-race-detector`.
- **Nightly** — [.github/workflows/nightly.yaml:14-35]() runs the same target with `CGO_ENABLED=1` explicitly set.

Both use the generated artifacts from the `generate` step to ensure they test against the current state of generated code [.github/workflows/pull-request.yaml:336]().

---

## Go Fuzzer

The `native-fuzzer` job [.github/workflows/nightly.yaml:37-72]() runs a one-hour fuzz session targeting `FuzzParseStatementsAndCompileModules` in the `ast` package:

```bash
go test ./ast -fuzz FuzzParseStatementsAndCompileModules -fuzztime 1h -v -run '^$'
```

If the fuzzer finds a crash, the job dumps the contents of `ast/testdata/fuzz` for inspection [.github/workflows/nightly.yaml:58-60](). A Slack notification is sent on failure [.github/workflows/nightly.yaml:62-71]().

---

## CodeQL Analysis

The CodeQL workflow [.github/workflows/codeql-analysis.yml]() runs on pushes to `main` and `release-*` branches. It analyzes four language targets in parallel:

| Language | Reason |
|---|---|
| `go` | Core OPA runtime and CLI |
| `cpp` | WASM C/C++ runtime |
| `javascript` | JS tooling and WASM SDK |
| `python` | Build scripts |

The workflow [.github/workflows/codeql-analysis.yml:54-71]() initializes the CodeQL tools and performs analysis after a `make build` step.

**CodeQL workflow structure:**

```mermaid
flowchart LR
    push["Push to main\nor release-*"] --> matrix["Strategy matrix\nlanguage: cpp, go, javascript, python"]
    matrix --> init["Initialize CodeQL\ngithub/codeql-action/init"]
    init --> build["make build"]
    build --> analyze["Perform CodeQL Analysis\ngithub/codeql-action/analyze"]
    analyze --> dashboard["GitHub Security\ncode-scanning dashboard"]
```

Sources: [.github/workflows/codeql-analysis.yml:15-71]()

---

## Vulnerability Scanning

### `govulncheck`

`govulncheck` from `golang.org/x/vuln` is run in two workflows:

**Nightly** [.github/workflows/nightly.yaml:98-127]():
```bash
go install golang.org/x/vuln/cmd/govulncheck@latest
govulncheck ./...
```
This checks the current `main` branch against the Go vulnerability database.

**Release vulnerability check** [.github/workflows/release-vulnerability-check.yaml:30-63]():
The same steps are run against the latest published release tag [.github/workflows/release-vulnerability-check.yaml:38](). A Slack notification is sent if vulnerabilities are found [.github/workflows/release-vulnerability-check.yaml:53-62]().

### Trivy Scanning

Trivy scans are integrated into the nightly and release processes (referenced via `make` targets and CI scripts) to identify vulnerabilities in container images and the filesystem.

---

## OpenSSF Scorecard

The Scorecard workflow [.github/workflows/scorecards.yml]() runs on three triggers:
- Weekly (Monday at 06:17 UTC) [.github/workflows/scorecards.yml:9]()
- Branch protection rule changes [.github/workflows/scorecards.yml:5]()
- Push to `main` [.github/workflows/scorecards.yml:11]()

Results are published in SARIF format and uploaded to GitHub's code-scanning dashboard via `github/codeql-action/upload-sarif` [.github/workflows/scorecards.yml:66-70]().

**Scorecard checks evaluated include:** `Branch-Protection`, `Maintained`, `Vulnerabilities`, `Code-Review`, `CI-Tests`, and others defined by the OSSF Scorecard project.

---

## Dependabot

[.github/dependabot.yml]() configures automated dependency updates for three package ecosystems:

| Ecosystem | Directories | Groups |
|---|---|---|
| `gomod` | `/`, `/e2e` | `go.opentelemetry.io/*` (separate), all others together |
| `npm` | `/e2e/api/compile/prisma` | `e2e/prisma` |
| `github-actions` | `/` | `gha-dependencies` |

A 7-day cooldown (`default-days: 7`) is applied to all groups before a PR is opened [.github/dependabot.yml:18-19](). The `go.opentelemetry.io` packages are grouped separately from other Go dependencies to avoid large mixed-ecosystem update PRs [.github/dependabot.yml:10-12]().

---

## Nightly Workflow Summary

The nightly workflow consolidates several security and performance checks that are too heavy for every PR.

```mermaid
flowchart TD
    schedule["Nightly schedule\n(Sun-Thu 08:00 UTC)\nor workflow_dispatch"] --> race["race-detector\nmake ci-go-race-detector"]
    schedule --> fuzz["native-fuzzer\ngo test ./ast\n-fuzz FuzzParseStatementsAndCompileModules"]
    schedule --> perf["go-perf\nmake ci-go-perf"]
    schedule --> vuln["govulncheck\ngovulncheck ./..."]
    schedule --> goget["go-get-test\ngo get github.com/open-policy-agent/opa@main"]
    race -->|"failure"| slack["Slack notification\nSLACK_NOTIFICATION_WEBHOOK"]
    fuzz -->|"failure"| slack
    perf -->|"failure"| slack
    vuln -->|"failure"| slack
    goget -->|"failure"| slack
```

Sources: [.github/workflows/nightly.yaml:1-188]()

---

## Release Vulnerability Check Summary

The `release-vulnerability-check.yaml` workflow targets the latest published release rather than the `main` branch to ensure that existing users are notified of newly discovered vulnerabilities in their current version.

```mermaid
flowchart TD
    trigger["Schedule or workflow_dispatch"] --> fetch["fetch-release-info\ncurl GitHub API\nget latest release tag"]
    fetch --> govuln["govulncheck-latest-release\ngit checkout release tag\ngovulncheck ./..."]
    govuln -->|"failure"| slack["Slack\n'Vulnerabilities found in latest release'"]
```

Sources: [.github/workflows/release-vulnerability-check.yaml:1-63]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build-release.sh](build/build-release.sh)
- [build/changelog.py](build/changelog.py)
- [build/check-working-copy.sh](build/check-working-copy.sh)
- [build/commit-wasm-bins.sh](build/commit-wasm-bins.sh)
- [build/gen-deb.sh](build/gen-deb.sh)
- [build/gen-dev-patch.sh](build/gen-dev-patch.sh)
- [build/gen-release-patch.sh](build/gen-release-patch.sh)
- [build/get-build-version.sh](build/get-build-version.sh)
- [build/github-release.sh](build/github-release.sh)
- [build/latest-release-notes.sh](build/latest-release-notes.sh)
- [build/release-patcher-Dockerfile](build/release-patcher-Dockerfile)
- [build/update-version.sh](build/update-version.sh)
- [capabilities/v0.23.1.json](capabilities/v0.23.1.json)
- [capabilities/v0.23.2.json](capabilities/v0.23.2.json)
- [capabilities/v0.36.0.json](capabilities/v0.36.0.json)
- [capabilities/v0.44.0.json](capabilities/v0.44.0.json)
- [capabilities/v1.11.0.json](capabilities/v1.11.0.json)
- [capabilities/v1.12.0.json](capabilities/v1.12.0.json)
- [capabilities/v1.13.0.json](capabilities/v1.13.0.json)
- [capabilities/v1.14.0.json](capabilities/v1.14.0.json)
- [capabilities/v1.15.0.json](capabilities/v1.15.0.json)
- [capabilities/v1.7.0.json](capabilities/v1.7.0.json)
- [capabilities/v1.9.0.json](capabilities/v1.9.0.json)
- [cmd/capabilities_test.go](cmd/capabilities_test.go)
- [docs/devel/RELEASE.md](docs/devel/RELEASE.md)
- [internal/cmd/genbuiltinmetadata/main.go](internal/cmd/genbuiltinmetadata/main.go)
- [internal/cmd/genversionindex/main.go](internal/cmd/genversionindex/main.go)
- [internal/semver/semver.go](internal/semver/semver.go)
- [internal/semver/semver_test.go](internal/semver/semver_test.go)
- [v1/ast/capabilities.go](v1/ast/capabilities.go)
- [v1/ast/version_index.json](v1/ast/version_index.json)
- [v1/topdown/semver.go](v1/topdown/semver.go)
- [v1/version/version.go](v1/version/version.go)

</details>



This page documents the end-to-end process for releasing OPA: the version tracking convention, the files that must be updated, the tooling that automates preparation, and the CI/CD steps that produce and publish artifacts. For background on how the CI/CD pipeline operates day-to-day, see [11.3](). For information on the capabilities versioning system that is updated per release, see [2.7]().

---

## Overview

The release process has two distinct phases:

1. **Versioning** — Preparing source files and a Git tag.
2. **Publishing** — Uploading binaries and creating a GitHub Release.

The authoritative reference document is [docs/devel/RELEASE.md]().

---

## Release Cadence

OPA targets a release on the **last Friday of every month**. Two version tracks exist:

| Track | Format | Purpose |
|---|---|---|
| Release Candidate | `vX.Y.Z-rc.A` | Pre-release testing; branch `release-<major>.<minor>-rc.0` |
| Stable | `vX.Y.Z` | Production use |

The RC is created at the beginning of the release week from `main`. If regressions are found in the RC, they are fixed before cutting the stable release. The stable release may be identical to the RC if no further changes land on `main`.

Sources: [docs/devel/RELEASE.md:22-35]()

---

## Files Updated Per Release

Every release modifies a specific set of files. The `make release-patch` target generates a patch that covers all of them automatically.

| File | What Changes |
|---|---|
| `v1/version/version.go` | `Version` string updated to new semver |
| `CHANGELOG.md` | New section added for the release |
| `capabilities/v<VERSION>.json` | Snapshot of current `capabilities.json` |
| `builtin_metadata.json` | Regenerated by `make generate` |

After the release is published, a **dev patch** (`make dev-patch`) sets the version back to `<next>-dev` and adds a new `## Unreleased` section to `CHANGELOG.md`.

Sources: [docs/devel/RELEASE.md:7-14](), [build/gen-release-patch.sh:45-91](), [build/gen-dev-patch.sh:43-66]()

---

## Version String Management

The authoritative version string lives in one file:

```go
// v1/version/version.go
var Version = "1.16.0-dev"
```
[v1/version/version.go:13-13]()

- **Reading the version**: `build/get-build-version.sh` uses `awk` to extract it.
- **Writing the version**: `build/update-version.sh` uses `perl -pi -e` to replace it in-place.
- **Used in Makefile**: `VERSION` is typically derived from these scripts during the build process.
- **Runtime Metadata**: The `version` package also captures `GoVersion`, `Platform`, `Vcs` revision, and `Timestamp` using `runtime/debug.ReadBuildInfo()` in its `init()` function. [v1/version/version.go:15-58]()

**Diagram: Version String Flow**

```mermaid
flowchart LR
  A["v1/version/version.go\n(var Version)"] -->|"awk extract"| B["build/get-build-version.sh"]
  B -->|"$(VERSION)"| C["Makefile"]
  C -->|"release-patch target"| D["build/gen-release-patch.sh"]
  D -->|"update-version.sh + perl"| A
  C -->|"-ldflags Version"| E["opa binary"]
  A -->|"debug.ReadBuildInfo()"| F["runtime metadata\n(Vcs, Timestamp)"]
```

Sources: [v1/version/version.go:13-58](), [build/gen-release-patch.sh:45-47](), [docs/devel/RELEASE.md:10-10]()

---

## CHANGELOG Generation

CHANGELOG entries are auto-generated from Git commit history using `build/changelog.py`.

The script:
1. Calls `git log --format=%H --no-merges <from>..<to>` to enumerate commits. [build/changelog.py:20-24]()
2. For each commit, calls the GitHub API to resolve the author's login via `get_github_id`. [build/changelog.py:71-84]()
3. If a commit message matches `Fixes:? #(\d+)`, fetches the issue reporter from the GitHub API using `get_issue_reporter`. [build/changelog.py:91-102]()
4. Emits either a `### Fixes` section or a `### Miscellaneous` section. [build/changelog.py:158-170]()

The script requires a `GITHUB_TOKEN` environment variable with the `read:org` scope. [build/changelog.py:127-132]()

`build/gen-release-patch.sh` calls `build/changelog.py` and wraps the output between the existing `## Unreleased` header and the previous release section in `CHANGELOG.md`. [build/gen-release-patch.sh:49-71]()

Sources: [build/changelog.py:1-173](), [build/gen-release-patch.sh:49-71]()

---

## Capabilities File Update

Each release produces a **snapshot** of the built-in function capabilities for that version. This snapshot is used by the capabilities system so that policies can be validated against a specific OPA version's feature set.

`build/gen-release-patch.sh` handles this:

```bash
update_capabilities() {
    mkdir -p capabilities
    cp capabilities.json capabilities/v$VERSION.json
    # Use --intent-to-add so that new file shows up in git diff
    git add --intent-to-add capabilities/v$VERSION.json
}
```
[build/gen-release-patch.sh:73-78]()

The resulting file, e.g. `capabilities/v1.16.0.json`, contains all built-in function declarations for that version. These files accumulate in the `capabilities/` directory over time.

`builtin_metadata.json` is also regenerated. The tool `internal/cmd/genbuiltinmetadata/main.go` reads all versioned capabilities files via `sortedCaps()` (which calls `ast.LoadCapabilitiesVersions`) to produce the `available` list for each built-in. [internal/cmd/genbuiltinmetadata/main.go:18-83](), [internal/cmd/genbuiltinmetadata/main.go:134-151]()

Sources: [build/gen-release-patch.sh:73-83](), [internal/cmd/genbuiltinmetadata/main.go:18-151](), [v1/ast/capabilities.go:186-224]()

---

## Versioning Phase: Step-by-Step

**Diagram: Release Preparation Workflow**

```mermaid
sequenceDiagram
  participant Dev as "Developer"
  participant Fork as "Git Fork"
  participant Upstream as "upstream/main"
  participant GH as "GitHub API"

  Dev->>Fork: git checkout -b release-vX.Y.Z origin/main
  Dev->>GH: Create PAT (read:org scope)
  Dev->>Dev: make release-patch VERSION=X.Y.Z
  Note over Dev: gen-release-patch.sh runs
  Note over Dev: update-version.sh patches v1/version/version.go
  Note over Dev: changelog.py queries GitHub API
  Note over Dev: capabilities/vX.Y.Z.json created
  Note over Dev: builtin_metadata.json regenerated
  Dev->>Dev: patch -p1 < release.patch
  Dev->>Dev: manual review and edit of CHANGELOG.md
  Dev->>Fork: git push origin release-vX.Y.Z
  Fork->>Upstream: Open Pull Request
  Upstream-->>Dev: PR merged
  Dev->>Upstream: git tag vX.Y.Z upstream/main
  Dev->>Fork: git checkout -b dev-vNEXT origin/main
  Dev->>Dev: make dev-patch VERSION=NEXT
  Dev->>Fork: git push origin dev-vNEXT
```

Sources: [docs/devel/RELEASE.md:38-127](), [build/gen-release-patch.sh:85-91](), [build/gen-dev-patch.sh:60-66]()

The `make release-patch` target typically utilizes a Docker environment defined in `build/release-patcher-Dockerfile` which includes `python3` for the changelog script. [build/release-patcher-Dockerfile:1-7]()

The `make dev-patch` target calls `build/gen-dev-patch.sh`, which sets the version to `$VERSION-dev` and restores the `## Unreleased` section. [build/gen-dev-patch.sh:43-58]()

---

## Publishing Phase

After the release preparation PR merges and the tag is pushed to upstream:

```bash
git push upstream vX.Y.Z
```
[docs/devel/RELEASE.md:131-134]()

Pushing the tag triggers the CI/CD pipeline, which uses `build/build-release.sh` to produce artifacts. This script clones the repo at the specific version tag and runs `make build-all-platforms`. [build/build-release.sh:44-59]()

The maintainer then reviews the draft release on GitHub, ensures everything looks OK, and publishes it. [docs/devel/RELEASE.md:139-144]()

Sources: [docs/devel/RELEASE.md:129-144](), [build/build-release.sh:1-61]()

---

## Bugfix Release Process

For patch releases (e.g. `v0.14.1`):

1. If the bugfix branch doesn't exist, create it from the release tag:
   ```bash
   git checkout -b release-0.14 v0.14.0
   git push upstream release-0.14
   ```
2. Cherry-pick the required commits from `main` using `git cherry-pick -x <commit-id>`.
3. Run `make release-patch VERSION=X.Y.Z` against the bugfix branch.
4. Open a PR against the release branch.
5. Tag and publish following the same steps as a normal release.

Sources: [docs/devel/RELEASE.md:162-200]()

---

## Post-Release Automation

After publication, several processes run automatically:

| System | Trigger | Notes |
|---|---|---|
| Docker Image | Tag push → CI | `openpolicyagent/opa` image published to Docker Hub. [docs/devel/RELEASE.md:148-150]() |
| Docs / Website | Tag push → CI | Netlify build triggered automatically. [docs/devel/RELEASE.md:151-157]() |
| Search Index | Daily at 20:30 UTC | Algolia search index updated by crawler. [docs/devel/RELEASE.md:158-161]() |

Sources: [docs/devel/RELEASE.md:147-161]()

---

## Key Scripts and Tooling Summary

**Diagram: Release Tooling Relationships**

```mermaid
flowchart TD
  subgraph "Release Preparation"
    GRP["build/gen-release-patch.sh"]
    CL["build/changelog.py"]
    UV["build/update-version.sh"]
    GBM["internal/cmd/genbuiltinmetadata"]
  end

  subgraph "Artifact Production"
    BR["build/build-release.sh"]
    GRD["build/gen-deb.sh"]
    CWB["build/commit-wasm-bins.sh"]
  end

  GRP --> UV
  GRP --> CL
  GRP --> GBM
  GBM -->|"writes"| BM["builtin_metadata.json"]
  UV -->|"updates"| VV["v1/version/version.go"]
  BR -->|"calls"| MAP["make build-all-platforms"]
  CWB -->|"git add"| WF["internal/compiler/wasm/opa/opa.wasm"]
```

Sources: [build/gen-release-patch.sh:85-91](), [build/build-release.sh:44-46](), [internal/cmd/genbuiltinmetadata/main.go:85-100](), [build/commit-wasm-bins.sh:7-15]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.go-version](.go-version)
- [ADOPTERS.md](ADOPTERS.md)
- [COMMUNITY_GUIDELINES.md](COMMUNITY_GUIDELINES.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [build/gen-windows-versioninfo.sh](build/gen-windows-versioninfo.sh)
- [build/policy/pr-check/pr_check.rego](build/policy/pr-check/pr_check.rego)
- [build/policy/pr-check/pr_check_test.rego](build/policy/pr-check/pr_check_test.rego)
- [docs/devel/DEVELOPMENT.md](docs/devel/DEVELOPMENT.md)
- [docs/docs/cicd.md](docs/docs/cicd.md)
- [docs/docs/contrib-adding-builtin-functions.md](docs/docs/contrib-adding-builtin-functions.md)
- [docs/docs/contrib-code.md](docs/docs/contrib-code.md)
- [docs/docs/contrib-docs.md](docs/docs/contrib-docs.md)
- [docs/docs/editor-and-ide-support.md](docs/docs/editor-and-ide-support.md)
- [docs/src/data/ecosystem/entries/fiber.md](docs/src/data/ecosystem/entries/fiber.md)
- [docs/src/data/ecosystem/entries/lula.md](docs/src/data/ecosystem/entries/lula.md)
- [docs/src/data/ecosystem/entries/tavoai.md](docs/src/data/ecosystem/entries/tavoai.md)
- [docs/src/data/ecosystem/entries/terraform-cloud.md](docs/src/data/ecosystem/entries/terraform-cloud.md)
- [internal/prometheus/prometheus_go1.17.go](internal/prometheus/prometheus_go1.17.go)
- [internal/prometheus/prometheus_test.go](internal/prometheus/prometheus_test.go)
- [logo/logo.ico](logo/logo.ico)
- [main_windows.go](main_windows.go)
- [test/cases/cases.go](test/cases/cases.go)

</details>



This page documents how to contribute to the OPA project: the GitHub fork workflow, commit message conventions, PR requirements, documentation contributions, and how to add new built-in functions. For information about setting up a local build environment, see [Build System](#11.1). For details on the CI/CD pipeline that validates contributions, see [CI/CD Pipeline](#11.3).

---

## Contribution Scope

OPA accepts contributions across several areas:

| Area | Entry Point |
|---|---|
| Bug fixes and features | GitHub Issues + Pull Requests |
| Documentation | `docs/docs/` markdown files |
| Built-in functions | `v1/ast/builtins.go`, `v1/topdown/` |
| Ecosystem integrations | `docs/src/data/ecosystem/entries/` |
| Adopter listing | `ADOPTERS.md` |

---

## Getting Started: Fork Workflow

The development guide (previously at `docs/devel/DEVELOPMENT.md`) now lives in the Contributing documentation on the OPA website [[docs/devel/DEVELOPMENT.md:1-5]()]. The standard GitHub fork workflow applies:

**Contribution flow diagram:**

```mermaid
flowchart TD
    A["Fork open-policy-agent/opa on GitHub"] --> B["git clone your fork locally"]
    B --> C["git remote add upstream git@github.com:open-policy-agent/opa.git"]
    C --> D["Create a feature branch"]
    D --> E["Implement changes with tests"]
    E --> F["git commit -s (DCO sign-off)"]
    F --> G["git push origin feature-branch"]
    G --> H["Open Pull Request on GitHub"]
    H --> I["CI checks run automatically"]
    I --> J{"Checks pass?"}
    J -- "No" --> E
    J -- "Yes" --> K["Code review by maintainers"]
    K --> L{"Approved?"}
    L -- "No: address comments" --> E
    L -- "Yes" --> M["Squash and merge"]
```

Sources: [[docs/docs/contrib-docs.md:83-87](), [docs/docs/contrib-code.md:12-16]()]

---

## Commit Message Standards

Commit messages must explain *why* changes were made, not only what was changed [[.github/PULL_REQUEST_TEMPLATE.md:17-19]()]. The expected format is:

```
<package or directory>: Description under 50 characters

More detail explaining background, the issue, and how changes
address it. Wrap lines at 72 characters.

Fixes #<ISSUE_NUMBER>

Signed-off-by: Random J Developer <random@developer.example.org>
```

**Rules:**
- Use active voice in the subject line [[.github/PULL_REQUEST_TEMPLATE.md:18-18]()].
- Keep the subject line to 50 characters or fewer [[docs/docs/contrib-code.md:45-45]()].
- If the change is scoped to a specific package or directory, prefix with that path (e.g., `ast:`, `topdown:`, `docs/website:`) [[docs/docs/contrib-code.md:59-65]()].
- Reference closed issues with `Fixes #<number>` at the end of the body [[docs/docs/contrib-code.md:52-57]()].

**Examples from `docs/docs/contrib-code.md`:**

```
ast: Fix X when Y happens

<Details...>

Fixes: #123
Signed-off-by: Random J Developer <random@developer.example.org>
```

```
docs/website: Add X to homepage for Y

<Details...>

Fixes: #456
Signed-off-by: Random J Developer <random@developer.example.org>
```

Sources: [[docs/docs/contrib-code.md:39-88](), [.github/PULL_REQUEST_TEMPLATE.md:17-19]()]

---

## Developer Certificate of Origin (DCO)

All commits must be signed off. This is a CNCF requirement implemented via the [Developer Certificate of Origin](https://developercertificate.org/) [[docs/docs/contrib-code.md:89-98]()].

Sign off using:

```sh
git commit -s -m 'This is my commit message'
```

This appends the following to the commit message [[docs/docs/contrib-code.md:109-113]()]:

```
Signed-off-by: Random J Developer <random@developer.example.org>
```

> **Note:** All commits must be signed off by a *human author*, including those assisted by AI tools [[docs/docs/contrib-code.md:115-120]()]. The OPA maintainers reserve the right to request additional information about a patch's origin.

Sources: [[docs/docs/contrib-code.md:89-125](), [.github/PULL_REQUEST_TEMPLATE.md:20-22]()]

---

## Pull Request Requirements

The PR template is located at [.github/PULL_REQUEST_TEMPLATE.md]() and requires the author to address the following checklist before opening a PR:

| Requirement | Detail |
|---|---|
| **Tests** | All code changes must include tests. If no test changes, explain why [[.github/PULL_REQUEST_TEMPLATE.md:7-11]()]. |
| **Docs for public APIs** | Built-in functions, config fields, exported Go types/functions must have docs [[.github/PULL_REQUEST_TEMPLATE.md:13-15]()]. |
| **Commit message style** | Explains *why*, active voice, subject under 50 characters [[.github/PULL_REQUEST_TEMPLATE.md:17-19]()]. |
| **DCO sign-off** | All commits signed off by the author [[.github/PULL_REQUEST_TEMPLATE.md:20-22]()]. |
| **AI tool disclosure** | Follow the project's [AI guidelines](#ai-guidelines-section) [[.github/PULL_REQUEST_TEMPLATE.md:24-26]()]. |

The PR template prompts for four sections:

1. **Why the changes in this PR are needed?** — motivation and background [[.github/PULL_REQUEST_TEMPLATE.md:35-39]()].
2. **What are the changes in this PR?** — concise description of the diff [[.github/PULL_REQUEST_TEMPLATE.md:41-45]()].
3. **Notes to assist PR review** — any context to help the reviewer [[.github/PULL_REQUEST_TEMPLATE.md:47-51]()].
4. **Further comments** — links to resources or discussion of alternatives [[.github/PULL_REQUEST_TEMPLATE.md:53-57]()].

Sources: [[.github/PULL_REQUEST_TEMPLATE.md:1-58]()]

---

## Code Review Process

```mermaid
sequenceDiagram
    participant "Author"
    participant "CI"
    participant "Reviewer"
    participant "Maintainer"

    "Author"->>"CI": Opens PR
    "CI"->>"Author": Runs checks (lint, test, vuln scan)
    "Author"->>"Reviewer": Requests review
    "Reviewer"->>"Author": Posts review comments
    Note over "Author","Reviewer": Do NOT squash during review
    "Author"->>"Reviewer": Amends commits (label: squash before merge)
    "Reviewer"->>"Maintainer": Approves
    "Maintainer"->>"Maintainer": Squash and merge
```

**Key rules:**
- Do **not** squash commits during review — reviewers need to see incremental changes [[docs/docs/contrib-code.md:129-134]()].
- Label temporary fix commits clearly, e.g.: `Fixup into commit <id> (squash before merge)` or `Fixed changes requested by @username (squash before merge)` [[docs/docs/contrib-code.md:136-145]()].
- Squash only after approval [[docs/docs/contrib-code.md:15-16]()].
- Small PRs may be squashed throughout review at the author's discretion [[docs/docs/contrib-code.md:152-155]()].

Sources: [[docs/docs/contrib-code.md:128-155]()]

---

## General Code Contribution Guidelines

| Guideline | Details |
|---|---|
| **Testing** | Almost all changes need tests. All CI checks must pass [[docs/docs/contrib-code.md:11-12]()]. |
| **Exported APIs** | Prefer unexported types/functions. Use `internal/` for logic shared across OPA packages [[docs/docs/contrib-code.md:17-24]()]. |
| **Dependencies** | Avoid adding new third-party dependencies (vendoring). OPA is designed to stay minimal [[docs/docs/contrib-code.md:25-29]()]. |
| **Issue first** | For large or unclear changes, open a GitHub Issue before starting work [[docs/docs/contrib-code.md:52-57]()]. |

The `github.com/open-policy-agent/opa/internal` package is not exported and is the preferred place for cross-package logic that should not be part of the public API [[docs/docs/contrib-code.md:21-24]()].

Sources: [[docs/docs/contrib-code.md:9-33]()]

---

## Vulnerability Scanning

Each PR is scanned using [Trivy](https://trivy.dev/) [[docs/docs/contrib-code.md:163-165]()]. False positives are documented in `.trivyignore` [[docs/docs/contrib-code.md:178-179]()].

Run locally before opening a PR:

```sh
# Scan the codebase
trivy fs .

# Scan the container image
trivy image <image-tag>
```

Sources: [[docs/docs/contrib-code.md:157-179]()]

---

## AI Guidelines

The project allows use of generative AI tooling under specific conditions [[docs/docs/contrib-code.md:182-186]()]:

1. Follow the [Linux Foundation Guidelines](https://www.linuxfoundation.org/legal/generative-ai): verify the AI tool's terms don't conflict with OPA's Apache 2 license, and ensure proper permissions exist for any third-party content in the generated output [[docs/docs/contrib-code.md:187-196]()].
2. Respect maintainer time:
   - Open an issue with a clear proposal before starting large AI-assisted work.
   - Start with small, single-issue PRs.
   - **Never** use LLM output to respond to maintainer review comments. Reviewers want *your* reasoning.
3. All commits must be signed off by a human (see DCO above) [[docs/docs/contrib-code.md:115-120]()].

Sources: [[docs/docs/contrib-code.md:181-237](), [.github/PULL_REQUEST_TEMPLATE.md:24-26]()]

---

## Documentation Contributions

Documentation lives under `docs/docs/` as Markdown files served by Docusaurus [[docs/docs/contrib-docs.md:53-53]()].

**Directory layout [[docs/docs/contrib-docs.md:51-64]()]:**

```
docs/
├── docs/          # Main documentation content (Markdown)
├── src/
│   ├── pages/     # Custom non-doc pages
│   ├── lib/       # JS utilities, sidebar configuration
│   ├── theme/     # Docusaurus theme overrides
│   └── data/
│       ├── cli.json           # Auto-generated from make generate-cli-docs
│       └── ecosystem/entries/ # OPA Ecosystem entries
├── static/
│   └── img/ecosystem-entry-logos/  # Ecosystem logos
└── functions/     # Netlify edge functions
```

**Local development workflow [[docs/docs/contrib-docs.md:10-26]()]:**

```sh
cd docs
make install   # Install Node dependencies
make dev       # Start live-reload dev server
make build     # Full build, checks for broken links
```

**Updating existing docs:** Find the Markdown file in `docs/docs/`, confirm its YAML frontmatter `title`, and edit [[docs/docs/contrib-docs.md:88-96]()].

**Adding new pages:** Create a Markdown file with YAML frontmatter. Update `src/lib/sidebars.js` to place it in the correct nav position [[docs/docs/contrib-docs.md:98-106]()].

Sources: [[docs/docs/contrib-docs.md:1-134]()]

---

## OPA Ecosystem Additions

To add a project to the [OPA Ecosystem](https://www.openpolicyagent.org/ecosystem/):

1. Create a Markdown file in `docs/src/data/ecosystem/entries/<id>.md` [[docs/docs/contrib-docs.md:141-141]()].
2. Add an icon to `docs/static/img/ecosystem-entry-logos/<id>.{png|svg}` [[docs/docs/contrib-docs.md:142-142]()].
3. Both files must share the same `id` [[docs/docs/contrib-docs.md:144-146]()].

Sources: [[docs/docs/contrib-docs.md:135-150]()]

---

## ADOPTERS.md

Organizations using OPA in production can add themselves to `ADOPTERS.md` [[README.md:28-29]()]. Submit a PR adding your organization in alphabetical order with a short description of your OPA use case [[ADOPTERS.md:1-10]()].

Sources: [[ADOPTERS.md:1-10](), [README.md:28-29]()]

---

## Adding New Built-in Functions

Adding a built-in function involves registering the metadata in the AST and implementing the logic in the evaluator.

**Key files and registration points:**

| File | Purpose |
|---|---|
| `v1/ast/builtins.go` | Definition of `Builtin` struct and registration via `RegisterBuiltinFunc` [[v1/ast/builtins.go]()] |
| `v1/topdown/` | Per-category implementation files (e.g., `strings.go`, `numbers.go`) [[v1/topdown/]()] |
| `capabilities.json` | Records available built-ins per version [[build/policy/pr-check/pr_check.rego:46-46]()]. |
| `builtin_metadata.json` | Records argument types, categories, and WASM support [[build/policy/pr-check/pr_check.rego:45-45]()]. |

**Workflow Diagram:**

```mermaid
flowchart TD
    A["1. Define Builtin in v1/ast/builtins.go"] --> B["2. Implement logic in v1/topdown/builtins_category.go"]
    B --> C["3. Add unit tests in v1/topdown/builtins_category_test.go"]
    C --> D["4. Run 'make generate' to update metadata"]
    D --> E["5. Update docs in docs/docs/policy-reference.md"]
```

**PR Validation Policy:**
The OPA repository uses Rego policies to determine which CI checks to run based on changed files [[build/policy/pr-check/pr_check.rego:1-105]()].

Sources: [[build/policy/pr-check/pr_check.rego:1-105](), [build/policy/pr-check/pr_check_test.rego:1-97]()]

---

## Community and Support Channels

| Channel | Purpose |
|---|---|
| `#help` on OPA Slack | User questions and support [[README.md:22-22]()]. |
| `#contributors` on OPA Slack | Contributor discussion [[README.md:43-43]()]. |
| GitHub Issues | Bug reports, feature requests [[README.md:44-44]()]. |
| GitHub Discussions | Broader community questions [[README.md:23-23]()]. |

Sources: [[README.md:20-45](), [COMMUNITY_GUIDELINES.md:1-62]()]

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [ast/builtins.go](ast/builtins.go)
- [ast/capabilities.go](ast/capabilities.go)
- [ast/check.go](ast/check.go)
- [ast/compare.go](ast/compare.go)
- [ast/compile.go](ast/compile.go)
- [ast/compile_test.go](ast/compile_test.go)
- [ast/parser.go](ast/parser.go)
- [ast/parser_ext.go](ast/parser_ext.go)
- [ast/parser_test.go](ast/parser_test.go)
- [ast/policy.go](ast/policy.go)
- [ast/policy_test.go](ast/policy_test.go)
- [ast/term.go](ast/term.go)
- [ast/transform.go](ast/transform.go)
- [ast/visit.go](ast/visit.go)
- [builtin_metadata.json](builtin_metadata.json)
- [bundle/bundle.go](bundle/bundle.go)
- [bundle/bundle_test.go](bundle/bundle_test.go)
- [capabilities.json](capabilities.json)
- [capabilities/v0.66.0.json](capabilities/v0.66.0.json)
- [capabilities/v0.68.0.json](capabilities/v0.68.0.json)
- [capabilities/v0.69.0.json](capabilities/v0.69.0.json)
- [capabilities/v0.70.0.json](capabilities/v0.70.0.json)
- [download/download.go](download/download.go)
- [internal/cmd/genopacapabilities/main.go](internal/cmd/genopacapabilities/main.go)
- [internal/compiler/wasm/opa/callgraph.csv](internal/compiler/wasm/opa/callgraph.csv)
- [internal/compiler/wasm/opa/opa.go](internal/compiler/wasm/opa/opa.go)
- [internal/compiler/wasm/opa/opa.wasm](internal/compiler/wasm/opa/opa.wasm)
- [internal/compiler/wasm/wasm.go](internal/compiler/wasm/wasm.go)
- [internal/planner/planner.go](internal/planner/planner.go)
- [internal/planner/planner_test.go](internal/planner/planner_test.go)
- [loader/errors.go](loader/errors.go)
- [loader/loader.go](loader/loader.go)
- [loader/loader_test.go](loader/loader_test.go)
- [plugins/bundle/config.go](plugins/bundle/config.go)
- [plugins/bundle/plugin.go](plugins/bundle/plugin.go)
- [plugins/bundle/status.go](plugins/bundle/status.go)
- [plugins/discovery/discovery.go](plugins/discovery/discovery.go)
- [plugins/logs/plugin.go](plugins/logs/plugin.go)
- [plugins/plugins.go](plugins/plugins.go)
- [plugins/plugins_test.go](plugins/plugins_test.go)
- [plugins/rest/rest.go](plugins/rest/rest.go)
- [plugins/status/metrics.go](plugins/status/metrics.go)
- [plugins/status/plugin.go](plugins/status/plugin.go)
- [rego/rego.go](rego/rego.go)
- [rego/rego_test.go](rego/rego_test.go)
- [topdown/builtins.go](topdown/builtins.go)
- [topdown/cache/cache.go](topdown/cache/cache.go)
- [topdown/copypropagation/copypropagation.go](topdown/copypropagation/copypropagation.go)
- [topdown/http.go](topdown/http.go)
- [topdown/query.go](topdown/query.go)
- [topdown/trace.go](topdown/trace.go)
- [v1/ast/interning.go](v1/ast/interning.go)
- [v1/ast/term.go](v1/ast/term.go)
- [v1/ast/term_bench_test.go](v1/ast/term_bench_test.go)
- [v1/ast/term_test.go](v1/ast/term_test.go)
- [v1/format/format.go](v1/format/format.go)
- [v1/format/format_test.go](v1/format/format_test.go)
- [v1/format/testdata/bench.rego](v1/format/testdata/bench.rego)
- [v1/format/testfiles/v1/test_issue_7565.rego](v1/format/testfiles/v1/test_issue_7565.rego)
- [v1/format/testfiles/v1/test_issue_7565.rego.formatted](v1/format/testfiles/v1/test_issue_7565.rego.formatted)
- [v1/format/testfiles/v1/test_issue_nested_comment.rego](v1/format/testfiles/v1/test_issue_nested_comment.rego)
- [v1/format/testfiles/v1/test_issue_nested_comment.rego.formatted](v1/format/testfiles/v1/test_issue_nested_comment.rego.formatted)
- [v1/storage/internal/ptr/ptr.go](v1/storage/internal/ptr/ptr.go)
- [v1/storage/internal/ptr/ptr_bench_test.go](v1/storage/internal/ptr/ptr_bench_test.go)
- [v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml](v1/test/cases/testdata/v1/planner-ir/test-call-dynamic.yaml)
- [version/version.go](version/version.go)
- [wasm/src/json.c](wasm/src/json.c)
- [wasm/src/json.h](wasm/src/json.h)
- [wasm/src/malloc.c](wasm/src/malloc.c)
- [wasm/src/malloc.h](wasm/src/malloc.h)
- [wasm/src/value.c](wasm/src/value.c)
- [wasm/src/value.h](wasm/src/value.h)
- [wasm/tests/test.c](wasm/tests/test.c)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the OPA project. It serves as a technical reference for onboarding engineers to navigate the relationship between Rego language concepts and their implementation in Go and WebAssembly.

## Core Language & AST

### Abstract Syntax Tree (AST)
The internal representation of Rego code after parsing. The AST is composed of nodes representing modules, rules, expressions, and terms.
*   **Module**: The top-level structure representing a single Rego file [ast/policy.go:1]().
*   **Rule**: A conditional assignment or set/array generation logic [ast/policy.go:1]().
*   **Term**: The basic unit of data in the AST, wrapping a `Value` with a `Location` [ast/term.go:99-105]().
*   **Value**: An interface implemented by all Rego data types (Null, Boolean, Number, String, Object, Array, Set, Variables, Refs) [ast/term.go:22-30]().

### RegoVersion
A configuration that determines which syntax rules the parser and compiler enforce.
*   **RegoV0**: The legacy syntax (default) [ast/parser.go:16-21]().
*   **RegoV1**: The syntax enforced in OPA 1.0, where keywords like `if` and `contains` are mandatory [ast/parser.go:25-30]().
*   **Sources**: [ast/parser.go:13-30](), [ast/parser_test.go:12-52]()

### Compiler
The component responsible for validating the AST, performing safety checks, and building indices for evaluation. It transforms a raw AST into a state ready for the `topdown` engine [ast/compile.go:15-17]().
*   **CompilerEvalMode**: Toggles whether the compiler builds indices for `topdown` evaluation or skips them for `IR` (Intermediate Representation) generation [ast/compile.go:24-34]().
*   **Sources**: [ast/compile.go:11-128](), [ast/compile_test.go:12-74]()

## Evaluation Engine

### Topdown
The primary evaluation engine in OPA. It performs a recursive, depth-first search (top-down) to resolve queries against the data store and loaded policies.
*   **Query**: A sequence of expressions evaluated to produce a `ResultSet`.
*   **Bindings**: A mapping of variables to values established during evaluation.
*   **Copy Propagation**: An optimization where variable references are replaced with their underlying values to reduce lookup overhead [topdown/copypropagation/copypropagation.go:1]().
*   **Sources**: [rego/rego.go:19-22](), [topdown/query.go:1]()

### Partial Evaluation
An evaluation mode where some inputs are "unknown". Instead of a final boolean or value result, OPA returns a simplified set of Rego queries that represent the remaining logic once the unknowns are provided [rego/rego.go:30-37]().
*   **Sources**: [rego/rego.go:82-105]()

### Built-in Functions
Functions provided by the OPA runtime (e.g., `http.send`, `json.marshal`).
*   **Builtin Registry**: A global map of function signatures and implementations [ast/builtins.go:11-13]().
*   **Nondeterministic**: Built-ins that may return different values for the same input (e.g., `rand.intn`, `time.now_ns`) and are handled specially during partial evaluation [ast/builtins.go:237-260]().
*   **Sources**: [ast/builtins.go:1-350](), [builtin_metadata.json:1-251]()

## WebAssembly (WASM)

### IR (Intermediate Representation)
A simplified, linear representation of Rego logic used as a bridge between the AST and the WASM compiler.
*   **Planner**: The component that converts AST rules into IR [internal/planner/planner.go:1]().
*   **Sources**: [ast/compile.go:33](), [internal/planner/planner.go:1]()

### OPA-WASM Runtime
A C-based runtime embedded in WASM modules that provides memory management and value manipulation for compiled policies.
*   **opa_malloc / opa_free**: Manual memory management within the WASM linear memory [wasm/src/malloc.c:1]().
*   **opa_value**: The C representation of Rego values in WASM [wasm/src/value.c:1]().
*   **Sources**: [internal/compiler/wasm/opa/opa.wasm:1-13](), [Makefile:219-227]()

## System Components

### Bundle
A compressed archive containing policies (Rego files), data (JSON/YAML), and an optional manifest.
*   **Manifest**: A JSON file describing bundle metadata, such as roots and versioning [bundle/bundle.go:1]().
*   **Bundle Plugin**: Manages the lifecycle of downloading, verifying, and activating bundles [plugins/bundle/plugin.go:1]().
*   **Sources**: [bundle/bundle.go:1](), [plugins/bundle/plugin.go:1]()

### Plugin Manager
The central orchestrator for OPA's extensibility points, including status reporting, decision logging, and bundle management.
*   **Lifecycle**: Plugins transition through `Start`, `Stop`, and `Reconfigure` states [plugins/plugins.go:1]().
*   **Sources**: [plugins/plugins.go:1](), [CHANGELOG.md:28-65]()

## Entity Mapping Diagrams

### From Rego Source to Evaluation
This diagram bridges the natural language concepts of "Writing a Policy" to the specific Go types and packages involved in processing it.

Title: Rego Processing Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Rego Source Code" --> "Policy Validation"
        "Policy Validation" --> "Policy Execution"
    end

    subgraph "Code Entity Space"
        "Rego Source Code" --> P["ast.Parser"]
        P --> M["ast.Module"]
        M --> C["ast.Compiler"]
        C --> R["rego.PreparedEvalQuery"]
        R --> T["topdown.Query"]
    end

    subgraph "Data Structures"
        M -.-> |contains| RU["ast.Rule"]
        RU -.-> |contains| E["ast.Expr"]
        E -.-> |contains| TE["ast.Term"]
    end
```
**Sources**: [ast/parser.go:37-45](), [ast/compile.go:15-17](), [rego/rego.go:175-177](), [ast/policy.go:1]()

### WASM Compilation Flow
This diagram maps the high-level "WASM Support" to the internal planning and compilation entities.

Title: Rego to WASM Entity Map
```mermaid
graph LR
    subgraph "Input"
        A["ast.Module"]
    end

    subgraph "Internal Transformation"
        A --> PL["planner.Planner"]
        PL --> IR["ir.Policy"]
    end

    subgraph "WASM Artifact"
        IR --> WC["wasm.Compiler"]
        WC --> B["opa.wasm (Binary)"]
    end

    subgraph "Runtime"
        B --> RE["wasm.Runtime"]
        RE --> CV["wasm/src/value.c"]
    end
```
**Sources**: [internal/planner/planner.go:1](), [internal/compiler/wasm/wasm.go:1](), [internal/compiler/wasm/opa/opa.wasm:1-13](), [Makefile:219-227]()

## Glossary Table

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **Capabilities** | `capabilities.json` | Defines which built-ins and language features are available for a specific OPA version. |
| **Decision Log** | [plugins/logs/plugin.go:1]() | The record of a policy evaluation, including input, result, and metadata. |
| **Discovery** | [plugins/discovery/discovery.go:1]() | A mechanism for OPA to dynamically download its own configuration via a bundle. |
| **Location** | [ast/term.go:15-20]() | A struct (file, row, col) identifying the source of an AST node for error reporting. |
| **Ref** | [ast/term.go:193-209]() | A reference to a value, such as `data.users[i].name`. |
| **Store** | `storage.Store` | The in-memory database where OPA holds `data` and policy state. |
| **Tracer** | [topdown/trace.go:1]() | Interface for capturing events during evaluation (e.g., Enter, Exit, Redo). |

**Sources**: [ast/term.go:1-210](), [capabilities.json:1](), [plugins/logs/plugin.go:1](), [plugins/discovery/discovery.go:1]()