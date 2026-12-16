<!-- source: DeepWiki mcp.deepwiki.com · repo mindedsecurity/JStillery · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [html/static/js/jstillery.jQuery.js](html/static/js/jstillery.jQuery.js)
- [html/static/js/jstillery_panel.js](html/static/js/jstillery_panel.js)
- [src/jstiller.js](src/jstiller.js)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions and code pointers for core terminology, architectural components, internal variables, and configuration flags used throughout the JStillery codebase. It serves as a reference manual linking natural language concepts to their concrete code entities in `src/`, `server/`, `html/`, and `tests/`.

---

## Core Engine & AST Terms

### AST (Abstract Syntax Tree)
The hierarchical tree representation of JavaScript source code produced by the parser. In JStillery, the AST is parsed using `esprima` [src/jstiller.js:30](), manipulated and reduced iteratively, and finally converted back into source code via `escodegen` [src/jstiller.js:31]().

Sources:
- `[src/jstiller.js:30-31]()`

### Partial Evaluation
An optimization technique where JStillery statically evaluates expressions, constant folds binary/unary operations, and executes pure functions within a sandboxed virtual machine (`vm.runInNewContext`) to resolve obfuscated strings, calls, and array lookups at analysis time rather than runtime.

Sources:
- `[src/jstiller.js:32-32]()`

### ast_reduce
The core recursive AST reduction mechanism (and associated switch-case reduction logic) in the engine that inspects node types (binary/logical expressions, assignments, member expressions, conditionals, and functions) and simplifies them based on evaluated constants and purity analysis.

Sources:
- `[src/jstiller.js:207-218]()`

### gscope (Global Scope)
The top-level scope management structure tracking global variables, native objects (`window`, `document`, built-in constructors), and their state across the deobfuscation pipeline.

Sources:
- `[src/jstiller.js:89-101]()`

### CLOSED Scope
A functional or block scope where all referenced variables, parameters, and objects are fully resolved internally or known to be pure, allowing the engine to safely execute or evaluate the scope inside an isolated sandbox without external leakage or dependency errors.

Sources:
- `[src/jstiller.js:32-32]()`

### purity / purearg
Analysis flags and routines determining whether an expression, argument, or function call is free of side effects. Pure expressions can be safely evaluated multiple times, constant-folded, or executed inside the sandbox during partial evaluation.

Sources:
- `[src/jstiller.js:39-40]()`

### mkliteral
A helper utility function used to construct literal AST nodes (such as numeric, string, or boolean literals) directly from native JavaScript evaluated values during reduction.

Sources:
- `[src/jstiller.js:207-218]()`

---

## Internal Constants and Scope Properties

### PARAMS_NAME and OBJECTS_NAME
Internal property name constants (`'.params'` and `'.objects'`) used by the scope tracking and evaluation engine to namespace scope parameters and objects during ast transformation.

```javascript
const PARAMS_NAME = '.params';
const OBJECTS_NAME = '.objects';
```

Sources:
- `[src/jstiller.js:83-84]()`

### CURRENT_OBJ
An internal scope constant (`'.current'`) representing the current object context (`this` binding) during member expression evaluation and method resolution.

```javascript
const CURRENT_OBJ = '.current';
```

Sources:
- `[src/jstiller.js:87-87]()`

---

## Architecture Diagram: Engine Concepts

```mermaid
graph TD
    A["AST"] -->|Parsed by| B["esprima.parse"]
    B -->|Transformed by| C["ast_reduce"]
    C -->|Partial Evaluation| D["vm.runInNewContext"]
    D -->|Sandbox Execution| E["CLOSED scope"]
    C -->|Scope Tracking| F["gscope"]
    C -->|Purity Check| G["purity/purearg"]
    C -->|Literal Generation| H["mkliteral"]
```
Sources: `[src/jstiller.js:30-32]`, `[src/jstiller.js:89-101]`, `[src/jstiller.js:207-218]`

---

## Libraries, Tooling, and Deployment

### esprima / escodegen / esmangle
The foundational external parser, code generator, and normalizer libraries utilized in the pipeline. `esprima` parses source code into an AST [src/jstiller.js:30](), `escodegen` generates JavaScript text from the modified AST [src/jstiller.js:31](), and `esmangle` provides AST normalization passes.

Sources:
- `[src/jstiller.js:30-31]()`

### expected_acc
Baseline accumulator/expectation files used by the Mocha test suite (`tests/`) to compare the reduced/deobfuscated AST output against verified reference fixtures (`tests_OK`).

Sources:
- `[README.md:1-66]()`

### step panel
A Web UI component (`jstillery_panel.js`) that manages deobfuscation step tabs, allowing analysts to inspect intermediate states, logs, and code transformations across successive deobfuscation passes.

Sources:
- `[html/static/js/jstillery_panel.js:61-106]()`

### use_Remote
An environment or configuration flag dictating whether remote server execution or remote helper features are enabled during analysis.

Sources:
- `[src/jstiller.js:39-40]()`

### ALLOWED_ORIGIN_REGEXP
A security configuration parameter (typically defined in `server/config_server.json` and utilized in the Express REST server) governing CORS origin whitelisting for incoming API requests.

Sources:
- `[README.md:39-43]()`

### browserify bundle
The standalone browser bundle generated via Browserify that packs the deobfuscation engine and exposes `window.deobfuscate` for use in the static web REPL interface.

Sources:
- `[README.md:8-11]()`

---

## Architecture Diagram: UI and Deployment Concepts

```mermaid
graph TD
    I["Web UI"] -->|Step Tabs| J["step panel"]
    I -->|REST API| K["REST Server"]
    K -->|CORS Filter| L["ALLOWED_ORIGIN_REGEXP"]
    K -->|Config Options| M["use_Remote"]
    I -->|Standalone Build| N["browserify bundle"]
    N -->|Exposes| O["window.deobfuscate"]
    P["Test Suite"] -->|Baseline Files| Q["expected_acc"]
```
Sources: `[README.md:8-52]`, `[html/static/js/jstillery_panel.js:61-106]`