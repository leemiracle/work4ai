<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · extra page Transform Routes · fetched 2026-11-16 -->

# Transform Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/routes/transform.js](server/routes/transform.js)

</details>



The `server/routes/transform.js` module provides the core REST API endpoints responsible for parsing JavaScript source code into Abstract Syntax Trees (AST), generating code from ASTs, executing single transforms, running multi-step transform recipe chains, analyzing scopes, and managing built-in transform routines. It also integrates safety guards to prevent stack overflow exceptions caused by maliciously or deeply nested code structures.

Sources: [server/routes/transform.js:1-192]()

## Core Endpoints Overview

The router exposes several primary HTTP POST endpoints under the transform route namespace:

- `POST /parse`: Accepts a JSON body containing `code`. It invokes `parser.parse()` from `@babel/parser` with unambiguous source type and plugins for `jsx`, `typescript`, and `decorators-legacy` [server/routes/transform.js:16-23](). If parsing triggers a stack overflow exception due to extreme nesting, it catches the error and responds with an HTTP 400 status code and diagnostic instructions [server/routes/transform.js:25-34]().
- `POST /generate`: Accepts an `ast` object in the request body and converts it back into source code using `generate()` from `@babel/generator` with comments enabled and compact mode disabled [server/routes/transform.js:38-49]().
- `POST /run`: Executes a single transform on provided code. It supports `builtin` transforms loaded from `builtInTransforms[transform.id]` as well as custom user, inline, script, example, plugin, or folder transforms executed via `directRunner.runTransform()` [server/routes/transform.js:52-71](). It returns the transformed code, execution statistics, logs, and duration [server/routes/transform.js:73-81]().

### Transform Request Execution Flow

```mermaid
graph TD
    Client["Client Request"] --> ParseRoute["router.post('/parse')"]
    Client --> GenerateRoute["router.post('/generate')"]
    Client --> RunRoute["router.post('/run')"]
    
    ParseRoute --> Parser["parser.parse()"]
    GenerateRoute --> Generator["generate()"]
    
    RunRoute --> CheckType{"transform.type"}
    CheckType -->|builtin| BuiltinFn["builtInTransforms[transform.id]"]
    CheckType -->|user/plugin/script| DirectRunner["directRunner.runTransform()"]
```
Sources: [server/routes/transform.js:16-85]()

## Optimized Recipe Chain Execution (`/run-chain`)

The `POST /run-chain` endpoint executes an ordered array of transform steps against a single input string [server/routes/transform.js:88-93](). To maximize performance, it parses the input code into an AST *once* at the beginning of the chain (`currentAST`), passes the AST directly between sequential transforms, and only regenerates source code or re-parses when structural mutations require it [server/routes/transform.js:115-182]().

Each entry in the `recipe` array is inspected; disabled steps are skipped [server/routes/transform.js:123-131](). Depending on whether a step is a `builtin` module or a user-defined script, the runner invokes the corresponding transform function with optimization flags (`inputIsAST: true`, `returnAST: true`) [server/routes/transform.js:139-183]().

### Recipe Chain Execution Architecture

```mermaid
graph TD
    Start["router.post('/run-chain')"] --> NestCheck["Nesting Depth Scan"]
    NestCheck --> InitialParse["parser.parse(code)"]
    InitialParse --> Loop{"For each recipe step"}
    
    Loop --> CheckEnabled{"transform.enabled"}
    CheckEnabled -->|No| Skip["Skip Step"] --> Loop
    CheckEnabled -->|Yes| CheckTypeChain{"transform.type"}
    
    CheckTypeChain -->|builtin| RunBuiltin["builtInTransforms[transform.id]()"]
    CheckTypeChain -->|user/plugin| RunDirect["directRunner.runTransform()"]
    
    RunBuiltin --> UpdateAST["Update currentAST / currentCode"]
    RunDirect --> UpdateAST
    
    UpdateAST --> CheckLast{"Is Last Step or stepMode"}
    CheckLast -->|Yes| GenCode["generate(currentAST)"]
    CheckLast -->|No| Loop
    GenCode --> End["Return Results"]
```
Sources: [server/routes/transform.js:88-192]()

## Nesting and Stack-Overflow Guards

Because obfuscated scripts (such as JSFuck or heavily packed payloads) frequently exceed JavaScript engine call-stack limits during parsing or traversal, `server/routes/transform.js` implements proactive heuristics:

1. **Preflight Character Scan**: In `/run-chain`, the engine scans up to the first `100,000` characters of the input string to calculate maximum nesting depth by tracking opening and closing brackets `[`, `(`, `{` vs `]`, `)`, `}` [server/routes/transform.js:95-106](). If `maxNesting > 500`, the route immediately short-circuits and returns an HTTP 400 error before invoking Babel parsers [server/routes/transform.js:108-113]().
2. **Parser Exception Interception**: The `/parse` endpoint explicitly inspects caught parsing error messages for the substring `'stack'` to identify stack overflow conditions, returning a descriptive error message [server/routes/transform.js:26-32]().

Sources: [server/routes/transform.js:25-34](), [server/routes/transform.js:95-113]()

---

