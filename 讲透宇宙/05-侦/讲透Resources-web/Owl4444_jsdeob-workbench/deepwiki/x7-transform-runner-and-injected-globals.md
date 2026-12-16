<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · extra page Transform Runner and Injected Globals · fetched 2026-11-16 -->

# Transform Runner and Injected Globals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/transforms/helpers.js](server/transforms/helpers.js)
- [server/transforms/runner.js](server/transforms/runner.js)

</details>



This page covers the core execution engine of the deobfuscation workbench backend, located primarily in `server/transforms/runner.js` and `server/transforms/helpers.js`. It details the `runTransform` pipeline, sandbox injection via `new Function`, console capture, smart traversal helpers, and syntax validation.

---

## 1. The `runTransform` Pipeline and Data Flow

The `runTransform` function accepts code strings or existing Abstract Syntax Trees (ASTs), parses them when necessary via `@babel/parser`, executes user-provided transform scripts within a sandboxed environment, and produces modified code or AST output alongside execution statistics, console logs, and modification flags [server/transforms/runner.js:19-128]().

```mermaid
graph TD
    sub:Input["Input (\"string\" or AST)"] --> parse[parser.parse]
    parse --> ast["AST Object"]
    ast --> sandbox["new Function() Sandbox"]
    sandbox --> visitorCheck["module.exports Visitor Check"]
    visitorCheck --> traverse["smartTraverse()"]
    traverse --> output["generate(ast) or AST"]
    output --> result["Return { code, ast, stats, logs, modified }"]

    Sources: server/transforms/runner.js:19-128
```

### Pipeline Steps

1. **Input Parsing:** Checks `options.inputIsAST`. If false or if input is a string, parses code using `@babel/parser` with `sourceType: 'unambiguous'` and plugins (`jsx`, `typescript`, `decorators-legacy`) [server/transforms/runner.js:20-31]().
2. **Context Initialization:** Instantiates an empty `stats` dictionary, a `logs` array for console capture, and a `modified` boolean flag [server/transforms/runner.js:33-35]().
3. **Sandbox Execution:** Compiles and executes the user's script using JavaScript's built-in `new Function` mechanism with a rich set of injected globals [server/transforms/runner.js:96-109]().
4. **Export Resolution:** If the user script assigns an AST visitor object to `module.exports`, `smartTraverse` is automatically invoked [server/transforms/runner.js:112-116]().
5. **Output Generation:** Serializes the modified AST back into a code string unless `options.returnAST` is enabled [server/transforms/runner.js:121-127]().

Sources: [server/transforms/runner.js:19-128]()

---

## 2. Injected Globals and Sandbox Environment

To allow user transform scripts to inspect and manipulate ASTs safely and conveniently, `runTransform` builds a dynamic execution scope using `new Function`. 

```mermaid
graph TD
    sub:UserScript["User Transform Script"] --> fn["new Function Scope"]
    fn --> ast["ast"]
    fn --> smartTraverse["traverse (smartTraverse)"]
    fn --> types["t / types"]
    fn --> config["config"]
    fn --> stats["stats"]
    fn --> customConsole["console"]
    fn --> wrappers["parser / generate / run"]
    fn --> builtins["Built-ins: JSON, Math, eval, etc."]

    Sources: server/transforms/runner.js:96-109
```

### Injected Parameters and Helpers

| Parameter Name | Code Entity / Role | Description |
| --- | --- | --- |
| `ast` | AST Root Node | The working Abstract Syntax Tree for the target script [server/transforms/runner.js:97](). |
| `traverse` | `smartTraverse` | Custom wrapper around `@babel/traverse` that auto-sets the `modified` flag [server/transforms/runner.js:46-60,97](). |
| `t`, `types` | `@babel/types` | Babel types library for creating and asserting AST nodes [server/transforms/runner.js:9,97](). |
| `config` | User Configuration | Runtime parameters passed into the transform [server/transforms/runner.js:15,97](). |
| `stats` | Statistics Object | Accumulator for transform metrics (e.g., replacement counts) [server/transforms/runner.js:33,97](). |
| `console` | `customConsole` | Intercepts `log`, `warn`, `error`, and `info` calls into the `logs` array [server/transforms/runner.js:38-43,97](). |
| `parser` | `parserWrapper` | Safe sub-parser configured with default plugins [server/transforms/runner.js:69-76,108](). |
| `generate` | `generateWrapper` | Code generator wrapper preserving comments and formatting [server/transforms/runner.js:79-83,108](). |
| `run` | `eval` wrapper | Safely evaluates obfuscated expressions or strings with error capture [server/transforms/runner.js:87-94,108](). |
| Standard JS Objects | `JSON`, `Math`, `String`, `RegExp`, etc. | Standard built-in global objects for data manipulation [server/transforms/runner.js:98-99](). |

Sources: [server/transforms/runner.js:38-109]()

---

## 3. Shared Helpers and AST Management

The module `server/transforms/helpers.js` provides higher-order utility wrappers like `createTransform` and `createASTTransform` to standardize transform definitions across the workbench.

```mermaid
graph TD
    sub:Input["Input String / AST"] --> wrapper["createTransform() / createASTTransform()"]
    wrapper --> parseCode["parseCode()"]
    parseCode --> transformFn["transformFn(ast, config)"]
    transformFn --> formatOutput["formatOutput() / generateCode()"]
    formatOutput --> Result["{ code, stats } or { ast, stats }"]

    Sources: server/transforms/helpers.js:23-92
```

### Key Functions in `helpers.js`

- **`createTransform(meta, transformFn)`:** Wraps a transform function, handling incoming code or AST inputs, executing the underlying logic, and serializing the resulting AST back to code unless `returnAST` is requested [server/transforms/helpers.js:23-65]().
- **`createASTTransform(meta, transformFn)`:** Designed for AST-native passes that do not require re-parsing [server/transforms/helpers.js:71-92]().
- **`parseCode(code)`:** Parses raw source code using standard `PARSE_OPTIONS` (unambiguous sourceType, JSX, TypeScript, legacy decorators) [server/transforms/helpers.js:9-12,95-97]().
- **`generateCode(ast)`:** Generates code from an AST with built-in stack-overflow protection. If deep nesting triggers a stack overflow exception during generation, it retries in compact minified mode before throwing [server/transforms/helpers.js:100-114]().

Sources: [server/transforms/helpers.js:1-158]()

---

## 4. Syntax Validation

Before executing user scripts, `validateTransform` checks the syntax validity of the transform code string [server/transforms/runner.js:133-143]().

```mermaid
graph TD
    sub:Validate["validateTransform(transformCode)"] --> parse["parser.parse(transformCode)"]
    parse -->|Success| valid["Return { valid: true }"]
    parse -->|SyntaxError| invalid["Return { valid: false, error: message }"]

    Sources: server/transforms/runner.js:133-143
```

- **Implementation:** Uses `@babel/parser` with unambiguous source type and standard plugins to parse the user transform code [server/transforms/runner.js:134-142]().
- **Error Handling:** Catches parsing exceptions and formats them into an error object returned to the API layer [server/transforms/runner.js:140-142]().

Sources: [server/transforms/runner.js:133-143]()

---

