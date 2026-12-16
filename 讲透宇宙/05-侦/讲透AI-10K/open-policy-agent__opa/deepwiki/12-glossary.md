<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 12 Glossary · fetched 2026-11-19 -->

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