<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 1 Overview of OPA · fetched 2026-11-19 -->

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

