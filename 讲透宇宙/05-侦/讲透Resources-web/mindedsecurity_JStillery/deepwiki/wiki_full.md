# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/jstiller.js](src/jstiller.js)

</details>



JStillery is an advanced AST-based JavaScript deobfuscator that uses partial evaluation to resolve obfuscated code, evaluate expressions, and simplify complex control structures [README.md:1-3](). Forked from `esdeobfuscate` and developed by Minded Security, JStillery parses JavaScript into an Abstract Syntax Tree (AST) using Esprima, normalizes and reduces nodes via partial evaluation within a simulated browser environment, and generates clean JavaScript code via Escodegen [src/jstiller.js:1-38](), [package.json:11-13]().

### Repository Layout

The codebase is organized into distinct directories separating the core reduction engine, server infrastructure, frontend interfaces, bundling scripts, and test suites:

* `src/`: Houses the core deobfuscation engine (`jstiller.js`), native browser property mappings, and helper libraries [src/jstiller.js:1-38]().
* `server/`: Contains the Express-based REST server configuration and routing [README.md:31-43]().
* `html/`: Holds the frontend static assets, CodeMirror integrations, and step panel interface components [README.md:53-56](), [package.json:22]().
* `standalone/`: Contains browserify entry points to expose the deobfuscator globally in browser environments [package.json:22]().
* `tests/`: Contains the Mocha test runner and regression fixtures checking deobfuscated outputs against expected baselines [package.json:20]().

### Main Interfaces

JStillery provides three primary delivery surfaces for users and automated pipelines:
1. **Command Line Interface (CLI)**: Executable via `./jstillery_cli.js` for local file processing or piped standard input [README.md:20-29]().
2. **REST Server**: An Express backend exposing an HTTP API endpoint (`/deobfuscate`) for remote deobfuscation tasks [README.md:47-52]().
3. **Web UI & Browser Bundle**: A client-side graphical interface backed by a Browserify bundle (`jstiller.browser.js`) and a hosted REPL [README.md:8-10](), [package.json:22]().

### System Architecture and Entry Points

```mermaid
graph TD
    CLI["jstillery_cli.js"] --> Engine["src/jstiller.js"]
    ServerREST["server/server.js"] --> Engine
    WebUI["html/index.html"] --> BrowserBundle["standalone/browserify.js"]
    BrowserBundle --> Engine
    Engine --> EsprimaParser["esprima"]
    Engine --> EscodegenGen["escodegen"]
    Engine --> NodeVM["vm"]
```
*Sources: [README.md:20-56](), [src/jstiller.js:30-33](), [package.json:20-24]() *

### High-Level Processing Pipeline

```mermaid
graph LR
    SourceCode["Raw Obfuscated Code"] --> EsprimaParse["esprima.parse"]
    EsprimaParse --> Normalization["custom_esmangle_pipeline.js"]
    Normalization --> DeobfuscationEngine["src/jstiller.js"]
    DeobfuscationEngine --> EscodegenGen["escodegen.generate"]
    EscodegenGen --> CleanCode["Deobfuscated Output"]
```
*Sources: [src/jstiller.js:30-38](), [package.json:11-13]()*

---

## Child Pages

For detailed instructions on installation, running scripts, and hosting configurations, see [Getting Started](#1.1).

For a thorough walkthrough of the parsing, normalization, partial evaluation, and code generation sequence, see [Pipeline Architecture](#1.2).

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope
This page details the installation procedures, available npm build and execution scripts, command-line interface usage (`jstillery_cli.js`), server deployment workflows, test suite execution, and the hosted REPL environment for JStillery. 

Sources: [README.md:1-57](), [package.json:20-26]()

---

## Installation

To set up JStillery locally, ensure Node.js is installed, clone the repository, and install the required dependencies via npm:

```bash
npm install
```

This installs core AST parsers and transformation libraries including `esprima`, `escodegen`, `esmangle`, `express`, `browserify`, and testing tools like `mocha` and `chai` [package.json:6-19]().

Sources: [README.md:12-16](), [package.json:6-19]()

---

## NPM Scripts and Workflow

The project defines several automation scripts in `package.json` to handle testing, server compilation, and CLI execution [package.json:20-26]().

| Script Name | Command | Description |
| :--- | :--- | :--- |
| `npm run test` | `mocha tests/tests.js` | Executes the test suite using Mocha against baseline fixtures [package.json:21](). |
| `npm run build_server` | `rsync -rv html/ build_html; browserify standalone/browserify.js > ./build_html/static/js/jstiller.browser.js` | Synchronizes web assets and bundles the standalone browser interface using Browserify [package.json:22](). |
| `npm run start_server` | `cd server; npm start` | Changes directory to the server module and launches the Express backend [package.json:23](). |
| `npm run cli` | `./jstillery_cli.js "$@"` | Invokes the command-line deobfuscator script [package.json:24](). |

### Diagram: Build and Execution Pipeline
```mermaid
graph TD
    A["package.json"] -->|"npm run build_server"| B["browserify standalone/browserify.js"]
    B --> C["build_html/static/js/jstiller.browser.js"]
    A -->|"npm run start_server"| D["server/server.js"]
    A -->|"npm run test"| E["mocha tests/tests.js"]
    A -->|"npm run cli"| F["jstillery_cli.js"]
```
Sources: [package.json:20-26]()

---

## Running the Command Line Interface (CLI)

The CLI script `jstillery_cli.js` accepts obfuscated JavaScript either via a target file path or through standard input (stdin) [README.md:20-29]().

### Deobfuscating a File
```bash
./jstillery_cli.js filename.js
```

### Deobfuscating via Stdin
```bash
echo 'a = String.fromCharCode(41); b = a;' | ./jstillery_cli.js
```

### Diagram: CLI Execution Architecture
```mermaid
graph TD
    CLI["jstillery_cli.js"] -->|"Reads Source"| SRC["File or Stdin Input"]
    SRC -->|"Passes AST"| ENG["src/jstiller.js"]
    ENG -->|"Deobfuscated Output"| OUT["Stdout Print"]
```
Sources: [README.md:20-29]()

---

## Server Deployment and Hosted REPL

### Local REST Server and Web UI
To run the local server component:
1. Build the server assets:
   ```bash
   npm run build_server
   ```
2. (Optional) Modify configuration parameters in `server/config_server.json` [README.md:39-43]().
3. Start the server:
   ```bash
   npm run start_server
   ```
4. Access the Web UI or REST endpoint at `http://localhost:3001/` [README.md:45-56]().

Example REST request using `curl`:
```bash
curl 'http://localhost:3001/deobfuscate' -d '{"source":"a=1"}' -H 'Content-type: application/json'
```
Response:
```json
{"source":"a = 1;"}
```
Sources: [README.md:31-52]()

### Hosted REPL
An official hosted online version of the JStillery REPL is available for quick testing without local installation:
* URL: `https://mindedsecurity.github.io/jstillery/` [README.md:8-11]()

Sources: [README.md:8-11]()

---

# Page: Pipeline Architecture

# Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/server.js](server/server.js)
- [src/jstiller.js](src/jstiller.js)
- [standalone/browserify.js](standalone/browserify.js)

</details>



### Purpose and Scope
This page details the end-to-end data flow and architectural pipeline of JStillery. The pipeline is responsible for ingesting obfuscated JavaScript source code, transforming its Abstract Syntax Tree (AST) through normalization and partial evaluation, and generating clean, readable output code. This shared pipeline is utilized uniformly across all execution surfaces: the Command Line Interface (CLI), the REST server, and the browser bundle.

Sources: `standalone/browserify.js:1-43` [()](standalone/browserify.js:1-43), `server/server.js:48-80` [()](server/server.js:48-80)

---

## End-to-End Pipeline Flow

The transformation pipeline executes in four sequential stages:
1. **Parsing**: Converts raw source strings into an ESTree-compliant AST using `esprima`.
2. **Normalization (Optional)**: Applies a tailored set of optimization passes using `esmangle` and `src/custom_esmangle_pipeline.js` to simplify structures before deobfuscation.
3. **Deobfuscation**: Runs JStillery's core partial evaluation and AST reduction engine implemented in `src/jstiller.js`.
4. **Code Generation**: Serializes the resulting AST back into formatted JavaScript text using `escodegen`.

### Pipeline Architecture and Code Mapping

```mermaid
graph TD
    InputCode["RawSourceString"] -->|esprima.parse| ParseAST[ParsedAST]
    ParseAST -->|Optional Normalization| NormalMangle["esmangle.optimize + src/custom_esmangle_pipeline.js"]
    NormalMangle -->|Core Deobfuscation| JStillerEngine["esdeob.deobfuscate src/jstiller.js"]
    JStillerEngine -->|escodegen.generate| OutputCode["GeneratedJavaScript"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```

Sources: `standalone/browserify.js:8-42` [()](standalone/browserify.js:8-42), `server/server.js:51-65` [()](server/server.js:51-65), `src/jstiller.js:30-31` [()](src/jstiller.js:30-31)

---

## Stage 1: Parsing (`esprima`)

The pipeline begins by invoking `esprima.parse()` (or custom wrappers configured with location tracking) to convert incoming JavaScript source text into an AST. 

In both the REST server (`server/server.js`) and the browser bundle (`standalone/browserify.js`), the source is parsed directly:
- Server parsing: `server/server.js:51` [()](server/server.js:51)
- Browser parsing: `standalone/browserify.js:19` [()](standalone/browserify.js:19)

Sources: `server/server.js:51-51` [()](server/server.js:51-51), `standalone/browserify.js:19-21` [()](standalone/browserify.js:19-21)

---

## Stage 2: Normalization (`esmangle`)

Before the core deobfuscator processes the AST, an optional normalization phase can be executed using `esmangle.optimize()`. This phase utilizes a custom pass configuration defined in `src/custom_esmangle_pipeline.js` (referenced via `pass()`). 

If normalization fails due to syntax or optimization errors, the error is caught, logged, and the un-mangled AST is forwarded directly to the deobfuscation engine:
- Server normalization block: `server/server.js:52-59` [()](server/server.js:52-59)
- Browser normalization block: `standalone/browserify.js:23-32` [()](standalone/browserify.js:23-32)

Sources: `server/server.js:52-59` [()](server/server.js:52-59), `standalone/browserify.js:23-32` [()](standalone/browserify.js:23-32)

---

## Stage 3: Core Deobfuscation (`src/jstiller.js`)

The core engine requires initialization via `esdeob.init()` before executing the main transformation routine `esdeob.deobfuscate(ast, null, true)`. 

### Execution Context Setup
Prior to running reductions, JStillery initializes a simulated browser environment (`initiateEnvironment`) that sets up mock global objects (`window`, `document`, `btoa`, `atob`) to allow safe evaluation of sandboxable, pure expressions during partial evaluation.

```mermaid
graph TD
    InitEnv["initiateEnvironment src/jstiller.js"] --> InitCall["esdeob.init src/jstiller.js"]
    InitCall --> DeobfCall["esdeob.deobfuscate src/jstiller.js"]
    DeobfCall --> ASTReduce["ast_reduce switch/recursion"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```

Sources: `src/jstiller.js:52-79` [()](src/jstiller.js:52-79), `src/jstiller.js:33-35` [()](src/jstiller.js:33-35), `standalone/browserify.js:33-35` [()](standalone/browserify.js:33-35), `server/server.js:60-61` [()](server/server.js:60-61)

---

## Stage 4: Code Generation (`escodegen`)

Once the AST has been fully reduced and deobfuscated by `src/jstiller.js`, it is serialized back into human-readable JavaScript using `escodegen.generate()`. Comment preservation options (`comment: true`) are typically enabled to retain developer comments or annotations surviving the reduction process.

- Server generation: `server/server.js:63-65` [()](server/server.js:63-65)
- Browser generation: `standalone/browserify.js:40-42` [()](standalone/browserify.js:40-42)

Sources: `server/server.js:63-65` [()](server/server.js:63-65), `standalone/browserify.js:40-42` [()](standalone/browserify.js:40-42)

---

## Uniformity Across Interfaces

The pipeline architecture is decoupled from any specific user interface. Whether invoked through the CLI (`jstillery_cli.js`), the Express REST endpoint (`server/server.js`), or the browser bundle (`standalone/browserify.js`), the exact sequence of dependencies (`esprima`, `esmangle`, `src/jstiller.js`, `escodegen`) remains invariant.

Sources: `server/server.js:1-14` [()](server/server.js:1-14), `standalone/browserify.js:1-6` [()](standalone/browserify.js:1-6)

---

# Page: Deobfuscation Engine (src/)

# Deobfuscation Engine (src/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jstiller.js](src/jstiller.js)

</details>



The core deobfuscation engine of JStillery resides within `src/jstiller.js` [src/jstiller.js:1-3345]() and its surrounding support modules. The engine combines static Abstract Syntax Tree (AST) reduction, partial evaluation, lexical scoping, and a simulated browser environment to resolve obfuscated JavaScript constructs into readable, canonical code. 

```mermaid
graph TD
    subgraph "Engine Core Space"
      JStiller["src/jstiller.js"]
      InitEnv["initiateEnvironment()"]
      BOps["boperators"]
      UOps["uoperators"]
      FindProp["findPropFromAST()"]
    end

    JStiller --> InitEnv
    JStiller --> BOps
    JStiller --> UOps
    JStiller --> FindProp

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [src/jstiller.js:1-218]()

---

## 2.1 AST Reduction (`ast_reduce`)

The heart of the transformation process is the recursive reduction engine, which inspects AST nodes and simplifies them based on known operators, constant folding rules, and purity checks. Binary and logical expressions, assignments, member expressions, and conditional statements are evaluated and rewritten in-place when their inputs can be statically resolved.

For deep technical details regarding the recursive `ast_reduce` switch, constant folding logic, and purity flags, see [AST Reduction (ast_reduce)](#2.1).

Sources: [src/jstiller.js:82-198]()

---

## 2.2 Scopes and Partial Evaluation

Variable resolution and function execution in JStillery rely on a hierarchical scope system. The global scope (`gscope`) tracks standard global variables and built-ins [src/jstiller.js:89-101](), while child scopes manage local bindings. Special internal identifiers such as `.params` (`PARAMS_NAME`), `.objects` (`OBJECTS_NAME`), and `.current` (`CURRENT_OBJ`) govern scope state [src/jstiller.js:83-87](). When pure closed functions are encountered, the engine leverages `vm.runInNewContext` to safely evaluate expressions inside the sandbox.

For complete coverage of scope management, closed scopes, and partial evaluation strategies, see [Scopes and Partial Evaluation](#2.2).

Sources: [src/jstiller.js:82-101]()

---

## 2.3 Simulated Browser Environment and Native Props

To execute obfuscated scripts that interact with DOM elements or browser APIs, `src/jstiller.js` initializes a mock browser context via `initiateEnvironment()` [src/jstiller.js:52-79](). This setup provides mock `window` and `document` objects, native string functions, base64 conversion helpers (`b64.js`), HTML parsing routines (`htmlParse.js`), and object cycle detection (`cycle.js`). Native properties and methods are stubbed to mimic standard browser behavior during partial evaluation.

```mermaid
graph TD
    subgraph "Environment and Support Space"
      InitEnv["initiateEnvironment()"]
      Natives["native_props.js (natives)"]
      B64["libs/b64.js"]
      HTMLParse["libs/htmlParse.js"]
      Cycle["libs/cycle.js"]
    end

    InitEnv --> B64
    InitEnv --> Natives
    InitEnv --> HTMLParse
    InitEnv --> Cycle

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [src/jstiller.js:34-79]()

For details on window/document stubs and support libraries, see [Simulated Browser Environment and Native Props](#2.3).

---

## 2.4 Custom esmangle Normalization Pipeline

Before the core deobfuscation engine processes an AST, the code undergoes pre-processing normalization. This phase applies a custom configuration of `esmangle` passes to strip dead code, flatten variable declarations, and normalize syntax structures into a predictable form that the reduction engine can effectively parse and simplify.

For specific details on which `esmangle` passes are enabled or disabled, see [Custom esmangle Normalization Pipeline](#2.4).

Sources: [src/jstiller.js:30-31]()

---

# Page: AST Reduction (ast_reduce)

# AST Reduction (ast_reduce)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jstiller.js](src/jstiller.js)

</details>



## Purpose and Scope
This page details the AST reduction subsystem implemented in JStillery via `src/jstiller.js`. The recursive reduction engine processes Abstract Syntax Tree (AST) nodes by performing constant folding, evaluating binary and unary expressions, resolving member expressions, handling assignments, conditionals, and functions, and managing purity flags during partial evaluation.

Sources: `[src/jstiller.js:1-82]()`

---

## Operator Tables and Constant Folding
The reduction engine uses static lookup tables for binary operators (`boperators`) and unary operators (`uoperators`) to perform constant folding on primitive values during AST traversal [src/jstiller.js:103-198](). 

Binary operators such as arithmetic (`+`, `-`, `*`, `/`, `**`, `%`), bitwise (`|`, `&`, `^`, `<<`, `>>`, `>>>`), logical (`||`, `&&`), and comparison operators (`==`, `===`, `!=`, `!==`, `<`, `>`, `<=`, `>=`) are mapped to JavaScript native functions that execute on folded literal operands [src/jstiller.js:103-175](). Similarly, unary operators (`!`, `~`, `+`, `-`, `--`, `++`, `typeof`) are mapped via `uoperators` to evaluate single-argument expressions [src/jstiller.js:176-198]().

```mermaid
Title: "BinaryAndUnaryOperatorFolding"
graph TD
    ASTNode["BinaryExpression/UnaryExpression"] --> CheckOp["Check boperators or uoperators"]
    CheckOp -->|MatchFound| EvalOp["Evaluate with native JS function"]
    CheckOp -->|NoMatch| Fallback["Return unreduced AST node"]
    EvalOp --> FoldedLiteral["Return Literal AST node"]
```
Sources: `[src/jstiller.js:103-198]()`

---

## Simulated Execution Environment
To support partial evaluation of functions and built-in methods, JStillery initializes a mocked execution environment upon loading `src/jstiller.js` [src/jstiller.js:52-79](). The `initiateEnvironment` IIFE defines global mocks including `window`, `document`, `btoa`, and `atob`, attaching custom `toString` handlers to mimic native browser objects [src/jstiller.js:41-79]().

```mermaid
Title: "NaturalLanguageToCodeEntitySpaceEnvironmentSetup"
graph TD
    Environment["initiateEnvironment()"] --> MockB64["b64.btoa / b64.atob"]
    Environment --> MockDoc["document object with head/body/write"]
    Environment --> MockWin["window object referencing self/top/parent"]
    MockDoc --> StringTag["genToStringObj('Document')"]
    MockB64 --> NativeTag["genToStringNativeFun('btoa')"]
    MockWin --> GlobalScope["Attached to global context for vm evaluation"]
```
Sources: `[src/jstiller.js:41-79]()`

---

## Property Resolution and AST Lookup
Property access expressions are analyzed using `findPropFromAST(propObj, proparr)`, which traverses AST object properties or array elements to resolve nested property paths statically [src/jstiller.js:207-218](). It inspects whether the target object is an array or object literal and iterates through property keys to return either a fully resolved result or a native property flag [src/jstiller.js:207-218]().

```mermaid
Title: "NaturalLanguageToCodeEntitySpacePropertyResolution"
graph TD
    Call["findPropFromAST(propObj, proparr)"] --> GetType["getType(propObj)"]
    GetType --> CheckType["Array or Object Literal?"]
    CheckType -->|Array| IterateArr["Iterate elements with elements array"]
    CheckType -->|Object| IterateObj["Iterate properties with properties array"]
    IterateArr --> Resolve["Return {result, isNative}"]
    IterateObj --> Resolve
```
Sources: `[src/jstiller.js:207-218]()`

---

# Page: Scopes and Partial Evaluation

# Scopes and Partial Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jstiller.js](src/jstiller.js)

</details>



## Purpose and Scope
This page details the scope management and partial evaluation mechanisms implemented in JStillery's core engine (`src/jstiller.js`). It covers how variable environments are tracked using global (`gscope`) and child scopes, the special property identifiers used for scope state (`.params`, `.objects`, `.current`), the concept of `CLOSED` scopes, and how pure closed functions are evaluated inside a secure Node.js sandbox via `vm.runInNewContext`.

---

## Scope Hierarchy and `gscope`
JStillery maintains lexical environments during AST reduction to resolve variable references, track local versus global declarations, and determine whether expressions can be partially evaluated. 

The root of this hierarchy is the global scope (`gscope`), which pre-populates standard JavaScript built-ins, global objects, and browser environment mocks (such as `window`, `document`, `setTimeout`, `btoa`, `atob`, etc.). As the reduction engine traverses functions, block statements, and variable declarations, it instantiates child scopes linked to their parent lexical environment.

Sources: `[src/jstiller.js:81-101]()`

---

## Special Scope Identifiers
To manage parameters, object bindings, execution context (`this`), and reference resolution within scopes, the engine utilizes internal property names prefixed with dots. These prevent collisions with user-defined identifiers in the target AST.

| Constant Name | Value | Role in Scope Management |
| --- | --- | --- |
| `PARAMS_NAME` | `'.params'` | Tracks function parameters and local arguments within a scope. |
| `OBJECTS_NAME` | `'.objects'` | Stores object instances and property mappings created during evaluation. |
| `EXP_THIS_OBJ` | `'.this'` | Represents the bound `this` context (`Scope[THIS]`) for the current execution frame. |
| `EXP_MAYBE_EXP_THIS_OBJ` | `'.maybe_this'` | Tentative `this` binding initialized when entering a new scope candidate. |
| `CURRENT_OBJ` | `'.current'` | Points to the object currently being evaluated in member expressions or context chains. |

Additionally, a comprehensive whitelist of built-in global identifiers is maintained in `global_vars` to distinguish between local lexical variables and known global environment references.

```mermaid
graph TD
    A["gscope"] --> B["ChildScope"]
    B --> C["ScopeProperties"]
    C --> D1["PARAMS_NAME \".params\""]
    C --> D2["OBJECTS_NAME \".objects\""]
    C --> D3["EXP_THIS_OBJ \".this\""]
    C --> D4["CURRENT_OBJ \".current\""]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Scope hierarchy and internal property mapping.*

Sources: `[src/jstiller.js:81-101]()`

---

## `CLOSED` Scopes and Purity
A scope is designated as `CLOSED` when all variable references, function calls, and object property lookups within that scope can be fully resolved statically without depending on outer, unresolvable runtime mutations or missing external bindings.

- **Purity Checking**: The reduction engine inspects expressions to verify if they are free of side-effects and rely solely on deterministic operations or known constants.
- **Closed Functions**: If a function scope is `CLOSED`, all of its internal variables and dependencies are known. This allows JStillery to safely extract and execute the function in isolation rather than keeping obfuscated wrapper logic.

Sources: `[src/jstiller.js:81-101]()`

---

## Sandbox Evaluation via `vm.runInNewContext`
When a scope or function is recognized as `CLOSED` and partial evaluation (`USE_PARTIAL`) is enabled, JStillery leverages Node.js's `vm` module to execute the code snippet inside a controlled, isolated sandbox environment.

```mermaid
graph TD
    A["ASTNode"] --> B["ast_reduce"]
    B --> C{"IsScopeClosed?"}
    C -- Yes --> D["vm.runInNewContext"]
    D --> E["initiateEnvironment"]
    E --> F["MockWindowAndDocument"]
    D --> G["EvaluatedLiteralResult"]
    C -- No --> H["RetainASTNode"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Partial evaluation data flow utilizing `vm.runInNewContext` and mock environment initialization.*

1. **Environment Initialization (`initiateEnvironment`)**: Before evaluation occurs, mock global objects such as `window`, `document`, `btoa`, and `atob` are set up in the execution context to handle obfuscated scripts that interact with browser APIs or string encoding utilities.
2. **Execution**: The closed AST subtree is converted back into source code via `escodegen` or evaluated directly, then passed to `vm.runInNewContext`.
3. **Replacement**: If execution succeeds without throwing an error, the resulting primitive value replaces the complex AST subtree with a simplified literal node.

Sources: `[src/jstiller.js:31-79](), [src/jstiller.js:81-101]()`

---

# Page: Simulated Browser Environment and Native Props

# Simulated Browser Environment and Native Props

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jstiller.js](src/jstiller.js)

</details>



## Purpose and Scope
This page details how JStillery establishes a controlled execution and simulation environment (`initiateEnvironment`) within `src/jstiller.js` [src/jstiller.js:52-79]. It covers the mock browser APIs (`window`, `document`, `btoa`, `atob`), the native property mappings in `src/native_props.js`, and the support libraries (`libs/b64.js`, `libs/htmlParse.js`, and `libs/cycle.js`) used during partial evaluation to safely execute obfuscated payloads that expect browser DOM and encoding primitives.

---

## 1. Environment Initialization (`initiateEnvironment`)

When the deobfuscator loads or evaluates code, it initializes a mock browser context via the self-invoking `initiateEnvironment` function in `src/jstiller.js` [src/jstiller.js:52-79]. This environment provides stubs for standard browser globals so that scripts referencing `window`, `document`, or base64 routines do not throw ReferenceErrors during partial evaluation.

Key components initialized:
* **Base64 Utilities**: `btoa` and `atob` are wired directly to `b64.btoa` and `b64.atob` [src/jstiller.js:53-55].
* **Native String Stubs**: Functions like `genToStringObj` [src/jstiller.js:41-45] and `genToStringNativeFun` [src/jstiller.js:46-50] ensure that `toString()` calls on mock objects and native functions return realistic strings (e.g., `[native code]` or `[object Document]`), defeating basic anti-deobfuscation environment checks.
* **Mock Document**: `document` provides a rudimentary DOM structure including `head`, `body` (with `textContent` and `innerHTML`), and a functional `write` method that appends arguments to `body.innerHTML` [src/jstiller.js:58-70].
* **Mock Window**: `window` references `document`, while circular self-references (`window.top`, `window.content`, `window.parent`, `window.self`) are established to mimic real browser frames [src/jstiller.js:71-78].

```mermaid
graph TD
    sub-A["Environment Initialization Flow"]
    init["initiateEnvironment()"] --> b64Bind["Bind btoa/atob to libs/b64.js"]
    init --> docMock["Construct document object with head/body/write"]
    init --> winMock["Construct window object referencing document"]
    winMock --> selfRef["Set window.self/top/parent/content = window"]
    b64Bind --> nativeStr["Apply genToStringNativeFun() stubs"]
    docMock --> docStr["Apply genToStringObj() stubs"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[src/jstiller.js:41-79]()`

---

## 2. Native Property Database (`native_props.js`)

JStillery relies on a registry of native JavaScript and browser properties (`natives`) imported from `src/native_props.js` into `src/jstiller.js` [src/jstiller.js:35]. This database allows the partial evaluator to distinguish between custom user-defined objects and built-in native APIs, determining whether property lookups and method invocations are pure or can be resolved statically without executing arbitrary side-effecting code.

Sources: `[src/jstiller.js:35]`, `[src/native_props.js:1-1]()`

---

## 3. Support Libraries (`b64.js`, `htmlParse.js`, `cycle.js`)

The deobfuscator incorporates dedicated helper modules located under `src/libs/` to handle specific data transformation and parsing tasks required during evaluation:

* **`src/libs/b64.js`**: Provides robust base64 encoding (`btoa`) and decoding (`atob`) routines consumed by `initiateEnvironment()` [src/jstiller.js:34,53-55]. This allows obfuscated strings encoded in base64 to be transparently decoded during constant folding and partial evaluation.
* **`src/libs/htmlParse.js`**: Exposes `collectHTMLData`, which parses HTML strings [src/jstiller.js:37]. This is useful when obfuscated scripts inject HTML or JavaScript via document writing methods or dynamic script tags.
* **`src/libs/cycle.js`**: Loaded via a side-effect require in `src/jstiller.js` [src/jstiller.js:36], this library handles cyclic object graphs, ensuring that JSON serialization, cloning, or AST traversal operations do not crash when encountering circular references commonly used in anti-analysis structures.

```mermaid
graph TD
    sub-B["Support Libraries Integration"]
    jstiller[("src/jstiller.js")] -->|Requires| b64["src/libs/b64.js"]
    jstiller -->|Requires| htmlParse["src/libs/htmlParse.js"]
    jstiller -->|Requires| cycle["src/libs/cycle.js"]
    jstiller -->|Requires| natives["src/native_props.js"]

    b64 -->|Provides| btoaAtob["btoa() & atob()"]
    htmlParse -->|Provides| collectHTML["collectHTMLData()"]
    cycle -->|Handles| circular["Cyclic Object Graphs"]
    natives -->|Defines| nativeProps["Native Property Registry"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[src/jstiller.js:34-37]`, `[src/libs/b64.js:1-1]`, `[src/libs/htmlParse.js:1-1]`, `[src/libs/cycle.js:1-1]`, `[src/native_props.js:1-1]()`

---

# Page: Custom esmangle Normalization Pipeline

# Custom esmangle Normalization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/server.js](server/server.js)
- [src/jstiller.js](src/jstiller.js)
- [standalone/browserify.js](standalone/browserify.js)

</details>



## Purpose and Scope
This page details the custom normalization pipeline implemented via `src/custom_esmangle_pipeline.js` (referenced in `server/server.js` and `standalone/browserify.js`). The normalization pipeline acts as a pre-processor phase utilizing the `esmangle` optimizer framework. By executing specific AST transformation and optimization passes prior to running the core partial evaluation engine (`src/jstiller.js`), JStillery standardizes obfuscated constructs, simplifies control flow, and strips away redundant wrappers that might otherwise impede deeper AST reduction.

Sources: `server/server.js:1-80`[], `standalone/browserify.js:1-43`[]

---

## Pipeline Pre-Processing Architecture
Before the core deobfuscation engine processes an Abstract Syntax Tree (AST), the raw source code is parsed by `esprima` and optionally normalized using `esmangle` configured with a custom pass collection. 

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub5 --> A["esprima.parse(req.body.source)"]
    A --> B["esmangle.optimize(ast, pass(), {destructive: true})"]
    B --> C["custom_esmangle_pipeline.js:createPipeline"]
    C --> D["esdeob.deobfuscate(ast, null, true)"]
    D --> E["escodegen.generate(ast, {comment: true})"]
```
*Figure 1: Normalization and Deobfuscation Data Flow*

Sources: `server/server.js:50-61`[], `standalone/browserify.js:22-38`[]

---

## Integration with Delivery Surfaces
Both the REST server and the standalone browser bundle integrate the normalization pipeline identically before invoking `esdeob.init()` and `esdeob.deobfuscate()`. 

| Delivery Surface | Integration File | Pipeline Invocation |
| :--- | :--- | :--- |
| REST Server | `server/server.js` | `esmangle.optimize(ast, pass(), { destructive: true })` |
| Browser Bundle | `standalone/browserify.js` | `esmangle.optimize(ast, pass(), { destructive: true })` |

Sources: `server/server.js:52-55`[], `standalone/browserify.js:23-27`[]

---

## Error Handling and Fallback Mechanics
Because aggressive mangling or malformed obfuscated scripts can occasionally cause exceptions within `esmangle`, the pipeline execution is wrapped in a `try/catch` block. If normalization fails, an error message is logged, and the un-normalized AST is passed directly to JStillery to ensure resilience.

```mermaid
graph TD
    sub6["Code Entity Space"]
    sub6 --> F["esmangle.optimize"]
    F --> G{"Try / Catch"}
    G -- "Success" --> H["Normalized AST"]
    G -- "Error" --> I["Fallback: Raw AST"]
    H --> J["esdeob.deobfuscate"]
    I --> J
```
*Figure 2: Normalization Error Fallback Flow*

Sources: `server/server.js:51-61`[], `standalone/browserify.js:23-38`[]

---

# Page: Interfaces and Deployment

# Interfaces and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/server.js](server/server.js)
- [standalone/browserify.js](standalone/browserify.js)

</details>



This page provides a high-level overview of the three primary delivery surfaces provided by JStillery: the Command Line Interface (CLI), the REST server backend, and the standalone browser bundle with its corresponding Web UI [README.md:20-56]. These interfaces act as wrappers around the core AST parsing, normalization, and deobfuscation engine [standalone/browserify.js:1-43], [server/server.js:1-80].

For deep technical details, see the child pages:
- [REST Server](#3.1)
- [CLI and Standalone Browser Bundle](#3.2)
- [Web UI](#3.3)

```mermaid
graph TD
    subgraph "DeliverySurfaces"
        CLI["jstillery_cli.js"]
        Server["server/server.js"]
        Bundle["standalone/browserify.js"]
    end

    subgraph "CoreEngine"
        Parser["esprima.parse"]
        Mangle["custom_esmangle_pipeline.js"]
        Deob["src/jstiller.js"]
        Gen["escodegen.generate"]
    end

    CLI --> Parser
    Server --> Parser
    Bundle --> Parser
    Parser --> Mangle
    Mangle --> Deob
    Deob --> Gen
```
*Figure 1: Architectural mapping of delivery surfaces to core code entities.*

Sources: `README.md:1-67`, `standalone/browserify.js:1-43`, `server/server.js:1-85`

---

## 3.1 REST Server

The REST server is implemented as an Express application located in `[server/server.js:16-85]()`. It loads configuration parameters from `server_config.json` [server/server.js:18-20] to set up ports, routing paths, and CORS policies via `ALLOWED_ORIGIN_REGEXP` [server/server.js:20-33]. 

The server exposes a static asset route serving the frontend user interface [server/server.js:23-23] and a dedicated POST endpoint `[server/server.js:36-80]()` that accepts JSON payloads containing obfuscated source code (`{source: "code"}`), processes them through the AST reduction pipeline, and returns the deobfuscated output.

For deep technical details, see [REST Server](#3.1).

Sources: `server/server.js:1-85`

---

## 3.2 CLI and Standalone Browser Bundle

JStillery provides offline and embedded execution paths through its CLI wrapper script and a browserify-based standalone bundle `[standalone/browserify.js:7-43]`. The CLI utility handles file path arguments and standard input streams to perform batch or piped deobfuscation tasks [README.md:22-29].

The standalone script `[standalone/browserify.js:7-43]` compiles the dependencies (`esprima`, `esmangle`, `escodegen`, and `src/jstiller.js`) into a browser-compatible module that exposes `window.deobfuscate(code, normalizejs)` [standalone/browserify.js:7-7].

```mermaid
graph TD
    subgraph "CLIandBrowserSurface"
        CLI_In["jstillery_cli.js stdin/file"] --> ParseCLI["esprima.parse"]
        Browser_In["standalone/browserify.js window.deobfuscate"] --> ParseBrowser["esprima.parse"]
    end

    subgraph "Execution"
        ParseCLI --> Pipeline["esdeob.deobfuscate"]
        ParseBrowser --> Pipeline
        Pipeline --> Output["escodegen.generate"]
    end
```
*Figure 2: CLI and browser bundle execution flow mapping to code execution symbols.*

For deep technical details, see [CLI and Standalone Browser Bundle](#3.2).

Sources: `README.md:20-29`, `standalone/browserify.js:1-43`

---

## 3.3 Web UI

The Web UI resides in the `html/` directory [README.md:10] and is served directly by the Express backend [server/server.js:23-23]. It provides an interactive debugging and deobfuscation panel using CodeMirror editor plugins (`jstillery.jQuery.js`), step-by-step execution history tabs (`jstillery_panel.js`), logging utilities, and vendor assets [README.md:53-56].

Users can paste obfuscated scripts into the upper text area, trigger execution via keyboard shortcuts (CTRL-ENTER), and examine transformation steps [README.md:53-56].

For deep technical details, see [Web UI](#3.3).

Sources: `README.md:53-56`, `server/server.js:22-24`

---

# Page: REST Server

# REST Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/server.js](server/server.js)
- [server/server_config.json](server/server_config.json)
- [standalone/browserify.js](standalone/browserify.js)

</details>



## Purpose and Scope
The REST Server component provides an HTTP interface for JStillery, enabling clients to submit obfuscated JavaScript code and receive deobfuscated output via a JSON API. Implemented as an Express application in `server/server.js` [server/server.js:1-87] and configured through `server/server_config.json` [server/server_config.json:1-6], it handles static file serving [server/server.js:23-23], response compression [server/server.js:25-25], JSON payload parsing [server/server.js:26-28], configurable CORS origin whitelisting [server/server.js:31-43], and executes the complete AST deobfuscation pipeline (`esprima`, `esmangle`, `jstiller`, and `escodegen`) upon request [server/server.js:48-80].

Sources: `server/server.js`, `server/server_config.json`

---

## Server Configuration
The runtime behavior of the REST server is governed by `server/server_config.json` [server/server_config.json:1-6]. The server reads these configuration parameters upon startup to initialize routing, port binding, and security rules:

| Configuration Key | Type | Default Value | Description |
|---|---|---|---|
| `allowed_origins` | String (RegExp) | `.*` | Regular expression pattern used to validate incoming `Origin` headers for CORS. |
| `static_html` | String Path | `/../build_html/` | Relative directory path for serving static frontend assets. |
| `rest_api_deobfuscate` | String Route | `/deobfuscate` | HTTP endpoint path for the deobfuscation API. |
| `port` | Number | `3001` | TCP port on which the Express application listens. |

```json
{
  "allowed_origins": ".*",
  "static_html": "/../build_html/",
  "rest_api_deobfuscate": "/deobfuscate",
  "port": 3001
}
```

Sources: `server/server_config.json`

---

## Express Application Setup and Middleware
The application initializes an Express instance (`app`), reads configuration values from `server/server_config.json` [server/server_config.js:18-20], and mounts core middleware stacks [server/server.js:23-28]:

1. **Static Asset Middleware**: Serves the frontend UI files from the directory computed relative to `__dirname` and `server_config.static_html` [server/server.js:23-23].
2. **Compression Middleware**: Applies gzip/deflate compression via `compression()` to optimize response sizes [server/server.js:25-25].
3. **JSON Body Parser**: Configures `bodyParser.json()` to parse incoming requests with the `application/json` content type [server/server.js:26-28].

```mermaid
graph TD
    Config["server_config.json"] -->|load properties| Server["server/server.js"]
    Server -->|express.static| StaticAssets["Static HTML UI"]
    Server -->|compression| Comp["Compression Middleware"]
    Server -->|bodyParser.json| BodyParser["JSON Body Parser"]
    Server -->|app.listen| Listen["HTTP Port 3001"]

    Sources: server/server.js, server/server_config.json
```

Sources: `server/server.js`, `server/server_config.json`

---

## CORS Policy and Origin Whitelisting
To control cross-origin access to the deobfuscation service, the server evaluates the `Origin` header against `ALLOWED_ORIGIN_REGEXP` compiled from `server_config.allowed_origins` [server/server.js:20-20, 31-33].

The `isOriginAllowed(origin)` function validates the origin string:
```javascript
function isOriginAllowed(origin) { 
  return ALLOWED_ORIGIN_REGEXP.test(origin);
}
```
[server/server.js:31-33]

When a request is made to the `/deobfuscate` route, an `app.all` middleware interceptor checks the origin [server/server.js:36-43]. If `isOriginAllowed(req.headers.origin)` evaluates to `true`, the server responds with the corresponding `Access-Control-Allow-Origin` and `Access-Control-Allow-Headers` response headers [server/server.js:37-41].

```mermaid
graph TD
    Req["Incoming HTTP Request"] --> CheckOrigin["app.all(/deobfuscate)"]
    CheckOrigin --> TestOrigin["isOriginAllowed(req.headers.origin)"]
    TestOrigin -->|True| SetHeaders["Set Access-Control-Allow-Origin Headers"]
    TestOrigin -->|False| SkipHeaders["Skip CORS Headers"]
    SetHeaders --> Next["next()"]
    SkipHeaders --> Next

    Sources: server/server.js
```

Sources: `server/server.js`

---

## Deobfuscate REST Endpoint Pipeline
The core functionality is exposed via a HTTP `POST` route registered at `server_config.rest_api_deobfuscate` [server/server.js:48-80]. It expects a JSON payload containing a `source` property and returns the processed script [server/server.js:46-47].

### Pipeline Execution Steps
1. **AST Parsing**: The raw source string (`req.body.source`) is parsed into an Abstract Syntax Tree using `esprima.parse()` [server/server.js:51-51].
2. **Normalization**: The AST is optionally optimized and normalized using `esmangle.optimize()` with a custom pipeline from `src/custom_esmangle_pipeline.js` [server/server.js:13-13, 53-55]. Failures during normalization are caught, logged, and bypassed, falling back to the raw AST [server/server.js:56-59].
3. **Deobfuscation Engine**: The engine state is initialized via `esdeob.init()`, and partial evaluation / reduction is executed via `esdeob.deobfuscate(ast, null, true)` [server/server.js:12-12, 60-61].
4. **Code Generation**: The reduced AST is transformed back into JavaScript source code via `escodegen.generate()`, preserving comments [server/server.js:63-65].
5. **Response Handling**: A `200 OK` status is returned with a JSON object containing the reduced source string [server/server.js:67-71]. Exceptions result in an error JSON response [server/server.js:72-76].

```mermaid
graph TD
    ClientReq["Client POST /deobfuscate"] --> Parse["esprima.parse(req.body.source)"]
    Parse --> Mangle["esmangle.optimize(ast, pass())"]
    Mangle -->|Catch Error on Fail| Init["esdeob.init()"]
    Init --> Deob["esdeob.deobfuscate(ast, null, true)"]
    Deob --> Gen["escodegen.generate(ast, {comment: true})"]
    Gen --> SuccessResp["res.json({source: reduced})"]
    Parse -->|Exception| ErrorResp["res.json({error: e})"]

    Sources: server/server.js, src/custom_esmangle_pipeline.js, src/jstiller.js
```

Sources: `server/server.js`, `src/custom_esmangle_pipeline.js`, `src/jstiller.js`

---

# Page: CLI and Standalone Browser Bundle

# CLI and Standalone Browser Bundle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [server/server.js](server/server.js)
- [standalone/browserify.js](standalone/browserify.js)

</details>



## Purpose and Scope

This section covers the delivery and execution surfaces designed for offline and non-server environments: the command-line interface (`jstillery_cli.js`) for shell-based workflows and file/stdin processing, and the standalone browser bundle (`standalone/browserify.js`) packaged via Browserify to expose deobfuscation capabilities directly in browser contexts [README.md:18-29, package.json:22-24, standalone/browserify.js:7-43]().

---

## CLI Interface

The command-line interface allows users to process obfuscated JavaScript files or read directly from standard input (`stdin`) [README.md:20-29](). The execution entry point is mapped via npm scripts [package.json:24-24]().

- **File Input**: Invoked by passing a target filename as an argument [README.md:22-25]().
- **Stdin Input**: Processes piped data streams directly, making it suitable for shell pipelines and automated scripting [README.md:26-29]().

Sources: [README.md:18-29](), [package.json:20-26]()

---

## Standalone Browser Bundle & Browserify

The standalone browser bundle packages the core engine, parser, generator, and normalization passes into a single browser-compatible script (`jstiller.browser.js`) using Browserify [package.json:22-22]().

### Build Process

The build script copies static assets and invokes `browserify` on `standalone/browserify.js`, outputting the bundled distribution to `./build_html/static/js/jstiller.browser.js` [package.json:22-22]().

```javascript
browserify standalone/browserify.js > ./build_html/static/js/jstiller.browser.js
```

Sources: [package.json:20-26]()

### Global Exposure (`window.deobfuscate`)

In `standalone/browserify.js`, the module requires the parser (`esprima`), code generator (`escodegen`), optimizer (`esmangle`), and the core deobfuscator (`src/jstiller.js`), exposing a global `window.deobfuscate` function [standalone/browserify.js:1-7]().

```javascript
window.deobfuscate = function deob(code, normalizejs) {
  // ...
}
```

The function performs the following sequence:
1. Parses source code into an AST using `esprima.parse()` [standalone/browserify.js:8-22]().
2. Optionally normalizes the AST using `esmangle.optimize()` with a custom pipeline (`src/custom_esmangle_pipeline.js`) if `normalizejs` is truthy [standalone/browserify.js:23-32]().
3. Initializes the deobfuscator via `esdeob.init()` [standalone/browserify.js:33-33]().
4. Executes partial evaluation via `esdeob.deobfuscate()` [standalone/browserify.js:34-38]().
5. Generates the final source code using `escodegen.generate()` [standalone/browserify.js:40-43]().

Sources: [standalone/browserify.js:1-43]()

---

## Architecture & Data Flow Diagrams

### Diagram 1: Standalone Browser Bundle Execution Flow

This diagram bridges natural language descriptions of the browser bundle pipeline to the precise code entities invoked within `standalone/browserify.js`.

```mermaid
graph TD
    InputCode[""Input Source Code""] --> Parse[""esprima.parse()""]
    Parse --> CheckNormalize{""normalizejs flag?"}
    CheckNormalize -- Yes --> Mangle[""esmangle.optimize()""]
    CheckNormalize -- No --> InitDeob[""esdeob.init()""]
    Mangle --> InitDeob
    InitDeob --> Deob[""esdeob.deobfuscate()""]
    Deob --> Gen[""escodegen.generate()""]
    Gen --> OutputCode[""Deobfuscated Source""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [standalone/browserify.js:7-43]()

### Diagram 2: Interface Deployment Mapping

This diagram maps deployment channels (Natural Language Space) to their corresponding build configurations and execution entry points (Code Entity Space).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CLI[""Command Line Interface""]
        BrowserUI[""Web Browser UI Bundle""]
    end

    subgraph "CodeEntitySpace"
        CLIscript[""./jstillery_cli.js""]
        NpmCli[""package.json cli script""]
        BrowserifySrc[""standalone/browserify.js""]
        BuildScript[""package.json build_server script""]
        BrowserGlobal[""window.deobfuscate()""]
    end

    CLI --> NpmCli
    NpmCli --> CLIscript
    BrowserUI --> BuildScript
    BuildScript --> BrowserifySrc
    BrowserifySrc --> BrowserGlobal

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [package.json:20-26](), [standalone/browserify.js:7-43]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [html/index.html](html/index.html)
- [html/static/js/jstillery.jQuery.js](html/static/js/jstillery.jQuery.js)
- [html/static/js/jstillery_panel.js](html/static/js/jstillery_panel.js)

</details>



## Purpose and Scope
This section covers the implementation details of the JStillery Web User Interface located in the `html/` directory. It encompasses the layout structure defined in `html/index.html`, the custom jQuery plugin managing CodeMirror editor instances and logging (`html/static/js/jstillery.jQuery.js`), the multi-step tab manager and API integrations (`html/static/js/jstillery_panel.js`), and associated vendor assets.

Sources: `[html/index.html:1-99]()`, `[html/static/js/jstillery.jQuery.js:1-212]()`, `[html/static/js/jstillery_panel.js:1-184]()`

---

## Frontend Layout Structure (`html/index.html`)
The main entry point for the browser-based interface is `html/index.html`. It establishes a Bootstrap-based layout including a top navigation bar, a notifications container, a dynamic tabbable interface for analysis steps, and a notes markdown editor tab [html/index.html:25-77]().

Key layout regions defined in the DOM include:
- `.navbar`: Contains branding images (`static/img/mindedlogo.png`, `static/img/jstillery-lw-full.png`) and the global `#save-button` trigger [html/index.html:25-46]().
- `#notifications`: Target container for dynamic alert banners [html/index.html:50-52]().
- `#steps-tabs` and `#steps-tabs-content`: Dynamic tab strip and content panels housing individual deobfuscation steps and the persistent notes editor [html/index.html:56-77]().
- `#help-modal`: Modal dialog displaying keyboard shortcuts (`ctrl+f`, `ctrl+shift+r`) [html/index.html:82-96]().

```mermaid
graph TD
    sub5["HTML DOM Structure"]
    sub5 --> index["html/index.html"]
    index --> navbar["Navbar & Save Button"]
    index --> notif["#notifications Container"]
    index --> tabs["#steps-tabs & #steps-tabs-content"]
    index --> modal["#help-modal"]
    tabs --> notes["#notes-editor-tab (Markdown)"]
    tabs --> steppane["#steps-tab-{id} (Code & Logs)"]
```
Sources: `[html/index.html:1-99]()`

---

## CodeMirror Editor and jQuery Plugin (`html/static/js/jstillery.jQuery.js`)
The `JStillery` jQuery plugin (`html/static/js/jstillery.jQuery.js`) wraps CodeMirror editors, layout panels, and logging facilities into reusable UI components [html/static/js/jstillery.jQuery.js:3-116]().

### Initialization and Panels
- `_initEditorPanel(element)`: Appends the panel header, action buttons (Beautify, Deobfuscate, Dynamic POC), and instantiates dual CodeMirror instances (`this.current_editor` for raw/input code and `this.deob_editor` for output code) from underlying textareas [html/static/js/jstillery.jQuery.js:24-80]().
- `_initLogPanel(element)`: Constructs the log panel component that records asynchronous operations and diagnostic messages [html/static/js/jstillery.jQuery.js:118-139]().
- Editor wrappers are made resizable using jQuery UI `.resizable()` bindings [html/static/js/jstillery.jQuery.js:90-107]().

### Logging and Keyboard Shortcuts
- `log(message, type)`: Appends an HTML-escaped log entry to the log panel with color-coding based on type (`0` for error, `1` for success, default for info) and auto-scrolls the panel view to the bottom [html/static/js/jstillery.jQuery.js:142-178]().
- Shortcut bindings on `this.current_editor` handle `Ctrl-Enter` to trigger deobfuscation and update the browser `location.hash` using base64-encoded URI components [html/static/js/jstillery.jQuery.js:83-88]().

```mermaid
graph TD
    sub2["Code Entity Bridge: jQuery Plugin"]
    sub2 --> plugin["jstillery.jQuery.js"]
    plugin --> constructor["JStillery Constructor"]
    constructor --> initEditor["_initEditorPanel()"]
    constructor --> initLog["_initLogPanel()"]
    initEditor --> cm1["CodeMirror.fromTextArea (current_editor)"]
    initEditor --> cm2["CodeMirror.fromTextArea (deob_editor)"]
    plugin --> logFunc["log(message, type)"]
```
Sources: `[html/static/js/jstillery.jQuery.js:1-212]()`

---

## Step and Tab Management (`html/static/js/jstillery_panel.js`)
The `jstillery_panel.js` script manages the lifecycle of multi-step analysis tabs, notifications, and interaction with the server API [html/static/js/jstillery_panel.js:1-184]().

### Tab Lifecycle and State
- `new_jstillery_panel(id, code)`: Dynamically generates a new step tab (`#steps-tab-{id}`), appends a close button with a bound `close_tab` handler, and instantiates a `.code-panel` element via the `jstillery` jQuery plugin [html/static/js/jstillery_panel.js:61-106]().
- `setCode(code)`: Updates the active JStillery editor instance with new code or creates a new panel if none exists [html/static/js/jstillery_panel.js:50-60]().
- Initialization routine extracts base64/URL-encoded payloads from `location.hash` on page load to prepopulate the initial workspace [html/static/js/jstillery_panel.js:142-155]().

### Save API Integration
- `save()`: Collects markdown content from the notes editor (`#notes-editor`), iterates over all `.code-panel` instances to extract step identifiers, code content, and logs, and issues an HTTP POST request to `/api/save` [html/static/js/jstillery_panel.js:108-124]().
- Notifications are managed via `add_notification(message, type)`, which injects Bootstrap alert banners into `#notifications` with automated fade-out timers [html/static/js/jstillery_panel.js:4-16]().

```mermaid
graph TD
    sub3["Code Entity Bridge: Panel & API Flow"]
    sub3 --> paneljs["jstillery_panel.js"]
    paneljs --> newPanel["new_jstillery_panel(id, code)"]
    paneljs --> saveAPI["save()"]
    paneljs --> notify["add_notification(message, type)"]
    save --> postAPI["$.post('/api/save')"]
    newPanel --> jqueryPlugin["$('.code-panel').jstillery()"]
```
Sources: `[html/static/js/jstillery_panel.js:1-184]()`

---

## Vendor Assets and Styling
The web UI relies on several vendor frameworks and custom stylesheet rules loaded in `html/index.html`:
- **CSS**: Bootstrap (`static/css/bootstrap.min.css`), CodeMirror (`static/css/codemirror.css`), jQuery UI (`static/css/jquery-ui.min.css`), Font Awesome (`static/css/font-awesome.min.css`), Bootstrap Markdown (`static/css/bootstrap-markdown.min.css`), and custom styling (`static/css/jstillery.css`) [html/index.html:5-10]().
- **JavaScript Vendors**: jQuery (`static/js/vendor/jquery-1.11.2.min.js`), jQuery UI (`static/js/vendor/jquery-ui.min.js`), Bootstrap (`static/js/vendor/bootstrap.min.js`), JS Beautify (`static/js/vendor/beautify.js`), and CodeMirror (`static/js/vendor/codemirror.min.js`) [html/index.html:13-17]().
- **Core Engine & UI Scripts**: `static/js/jstiller.browser.js`, `static/js/jstillery.jQuery.js`, and `static/js/jstillery_panel.js` [html/index.html:19-21]().

Sources: `[html/index.html:1-22]()`

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tests.js](tests/tests.js)
- [tests/tests_OK/Infinity_NaN.js](tests/tests_OK/Infinity_NaN.js)
- [tests/tests_OK/expected_acc/Infinity_NaN.js](tests/tests_OK/expected_acc/Infinity_NaN.js)

</details>



The test suite validates the correctness and regression resistance of the deobfuscation engine. It relies on a Mocha-based runner located in `tests/tests.js` that scans a directory of input fixtures, deobfuscates each fixture through the engine, and compares the resulting code against accumulated expected baseline outputs.

```mermaid
graph TD
    A["tests/tests.js"] --> B["tests/tests_OK/"]
    A --> C["tests/tests_OK/expected_acc/"]
    B --> D["Input Fixture (.js)"]
    C --> E["Expected Baseline (.js)"]
    D --> F["esdeob.deobfuscate()"]
    F --> G["escodegen.generate()"]
    G --> H["Chai Expect Assertion"]
    E --> H
    
    classDef default stroke:#000,fill:none;
```
*Figure 4.1: Test execution pipeline matching input fixtures against expected accumulators.*

Sources: [tests/tests.js:1-52]()

---

## 4.1. Test Runner and Fixture Convention

The test infrastructure is coordinated by `tests/tests.js`, which uses Mocha and Chai to automate integration testing. The runner reads fixtures from `tests/tests_OK/` and compares their processed outputs against corresponding baseline files in `tests/tests_OK/expected_acc/`.

For details, see [Test Runner and Fixture Convention](#4.1).

Sources: [tests/tests.js:1-52]()

---

## 4.2. Obfuscation Test Cases

JStillery includes various representative test cases targeting common obfuscation techniques. These fixtures ensure that patterns such as heavy coercion, `eval` abstractions, prototype manipulation, global-to-window transformations, and array reversals are correctly simplified.

For details, see [Obfuscation Test Cases](#4.2).

Sources: [tests/tests_OK/expected_acc/Infinity_NaN.js:1-4]()

---

## 4.3. Language Semantics Test Cases

To maintain fidelity with standard JavaScript execution semantics, the test suite covers language edge cases, handling of runtime errors, control flow sequences, and modern ES6 constructs like template literals and tagged templates.

For details, see [Language Semantics Test Cases](#4.3).

Sources: [tests/tests_OK/Infinity_NaN.js:1-4](), [tests/tests_OK/expected_acc/Infinity_NaN.js:1-4]()

---

# Page: Test Runner and Fixture Convention

# Test Runner and Fixture Convention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tests.js](tests/tests.js)
- [tests/tests_OK/expected_acc/return_and_sequence.js](tests/tests_OK/expected_acc/return_and_sequence.js)
- [tests/tests_OK/return_and_sequence.js](tests/tests_OK/return_and_sequence.js)

</details>



This page details the testing infrastructure implemented in `tests/tests.js`. JStillery uses Mocha alongside Chai assertions to validate the end-to-end deobfuscation engine against a collection of known JavaScript test fixtures. The test framework automatically discovers fixtures, parses them into Abstract Syntax Trees (ASTs), executes the reduction pipeline, and compares the generated output against accumulated expected results.

---

## 1. Test Discovery and Fixture Pairing Convention

The test suite relies on a strict directory convention under the `tests/` directory. Input obfuscated code snippets reside in `tests/tests_OK/`, while corresponding expected deobfuscated outputs are stored in `tests/tests_OK/expected_acc/`.

The test runner dynamically scans the expected results directory via `fs.readdirSync()`, establishing a one-to-one test case for every `.js` file found within `expected_acc/`. 

```mermaid
graph TD
    A["ExpectedDirectory (\"tests/tests_OK/expected_acc/\")"] -->|fs.readdirSync| B["FileDiscoveryLoop (\"tests/tests.js\")"]
    B -->|Filter .js files| C["TestCase (\"describe\")"]
    C -->|Read Baseline| D["ExpectedString (\"expected_acc/*.js\")"]
    C -->|Read Input| E["InputFile (\"tests/tests_OK/*.js\")"]

    style A fill:none,stroke:black,stroke-width:1px
    style B fill:none,stroke:black,stroke-width:1px
    style C fill:none,stroke:black,stroke-width:1px
    style D fill:none,stroke:black,stroke-width:1px
    style E fill:none,stroke:black,stroke-width:1px
```

Sources: `tests/tests.js:27-39`

---

## 2. AST Loading Utility (`astFromFile`)

Before evaluation, source fixtures are transformed into an AST using `esprima`. This process is encapsulated by the helper function `astFromFile()`, which handles file reading and option configuration (such as location tracking parameters).

```mermaid
graph TD
    A["InputPath (\"tests/tests_OK/*.js\")"] -->|fs.readFileSync| B["FileBuffer"]
    B -->|esprima.parse| C["ParsedAST (\"esprima\")"]
    C -->|Return AST Object| D["testRunner (\"tests/tests.js\")"]

    style A fill:none,stroke:black,stroke-width:1px
    style B fill:none,stroke:black,stroke-width:1px
    style C fill:none,stroke:black,stroke-width:1px
    style D fill:none,stroke:black,stroke-width:1px
```

The `astFromFile` utility function accepts a filename, an optional location boolean, and an optional options object to extend `esprima` parsing parameters:

* `tests/tests.js:11-24`: Defines `astFromFile(filename, loc, obj)` combining `esprima.parse` and `fs.readFileSync`.

Sources: `tests/tests.js:11-24`

---

## 3. Test Execution Pipeline and Assertion Logic

For each discovered fixture, Mocha executes an asynchronous test case (`it('should be reduced correctly', ...)`). The test runner enforces a 5-second timeout to accommodate complex partial evaluation loops.

The test execution pipeline follows these steps:
1. **Initialization:** Calls `esdeob.init()` to reset global scopes and environment states.
2. **Deobfuscation:** Invokes `esdeob.deobfuscate(ast, null, true)` to run the reduction engine.
3. **Code Generation:** Converts the reduced AST back into source text using `escodegen.generate(ast)`.
4. **Assertion:** Trims whitespace from both the generated output and the baseline expected file (`tests/tests_OK/expected_acc/`), asserting strict equality via `chai.expect`.

### Example Fixture Pairing

* **Input Fixture:** `tests/tests_OK/return_and_sequence.js` containing comma operators inside a return statement.
* **Expected Accumulation:** `tests/tests_OK/expected_acc/return_and_sequence.js` containing the flattened block statement output produced by JStillery.

Sources: 
- `tests/tests.js:40-48`
- `tests/tests_OK/return_and_sequence.js:1-3`
- `tests/tests_OK/expected_acc/return_and_sequence.js:1-8`

---

# Page: Obfuscation Test Cases

# Obfuscation Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tests_OK/__proto__.js](tests/tests_OK/__proto__.js)
- [tests/tests_OK/array_concat_reverse.js](tests/tests_OK/array_concat_reverse.js)
- [tests/tests_OK/eval.js](tests/tests_OK/eval.js)
- [tests/tests_OK/expected_acc/__proto__.js](tests/tests_OK/expected_acc/__proto__.js)
- [tests/tests_OK/expected_acc/array_concat_reverse.js](tests/tests_OK/expected_acc/array_concat_reverse.js)
- [tests/tests_OK/expected_acc/eval.js](tests/tests_OK/expected_acc/eval.js)
- [tests/tests_OK/expected_acc/global_to_window.js](tests/tests_OK/expected_acc/global_to_window.js)
- [tests/tests_OK/expected_acc/katakana.js](tests/tests_OK/expected_acc/katakana.js)
- [tests/tests_OK/expected_acc/typeof_and_bools.js](tests/tests_OK/expected_acc/typeof_and_bools.js)
- [tests/tests_OK/global_to_window.js](tests/tests_OK/global_to_window.js)
- [tests/tests_OK/katakana.js](tests/tests_OK/katakana.js)
- [tests/tests_OK/typeof_and_bools.js](tests/tests_OK/typeof_and_bools.js)

</details>



## Purpose and Scope
This section details the representative obfuscation fixtures used to validate the JStillery deobfuscation engine. These test cases—stored in `tests/tests_OK/` and paired with expected accumulated outcomes in `tests/tests_OK/expected_acc/`—exercise specific partial evaluation paths, including JSFuck-style type coercion, dynamic `eval` resolution, prototype chain manipulation, global context resolution (`top`/`window`), array operations, and type operator folding [tests/tests_OK/katakana.js:1-8](), [tests/tests_OK/expected_acc/katakana.js:1-9]().

---

## 1. Katakana and JSFuck-Style Coercion
JSFuck-style obfuscation relies entirely on implicit type coercion using primitive wrappers, empty arrays, booleans, and string indexing. The `katakana.js` fixture uses non-ASCII characters (katakana symbols) as variable names while performing standard JSFuck arithmetic and string construction [tests/tests_OK/katakana.js:1-8]().

### Fixture Comparison
* **Obfuscated Input**: `tests/tests_OK/katakana.js` [tests/tests_OK/katakana.js:1-8]()
* **Expected Output**: `tests/tests_OK/expected_acc/katakana.js` [tests/tests_OK/expected_acc/katakana.js:1-9]()

```javascript
// Input snippet
ウ=""   ,ア=     !ウ+     ウ,ネ     =!ア     +ウ,    ホ=ウ
+{},    ヌ=ア    [ウ++    ],セ=     ア[ミ    =ウ]    ,ハ=
++ミ    +ウ,     ヘ=ホ    [ミ+ハ    ],ア[    ヘ+=    ホ[ウ
]+(ホ  .ホ+ホ    )[ウ]    +ネ[ハ    ]+ヌ+    セ+ア   [ミ]+
ヘ+ヌ            +ホ[     ウ]+セ    ][ヘ]    (ネ[
ウ+             ネ[ミ              ]+ア     [ハ]+
                 セ+ヌ+            "(ウ)"
                 )()
```

```javascript
// Deobfuscated Output
ウ = '';
ア = 'true';
ネ = 'false';
ホ = '[object Object]';
ヌ = 't';
セ = 'true'[ミ = 1];
ハ = 3;
ヘ = 'c';
'true'[ヘ = 'constructor'].constructor('alert(ウ)')();
```

Sources: `tests/tests_OK/katakana.js`, `tests/tests_OK/expected_acc/katakana.js`

---

## 2. Dynamic Evaluation (`eval`)
The engine evaluates constant expressions passed into `eval` during partial evaluation, reducing safe dynamic strings into literal values or executing inline transformations [tests/tests_OK/eval.js:1-4](), [tests/tests_OK/expected_acc/eval.js:1-4]().

### Fixture Comparison
* **Obfuscated Input**: `tests/tests_OK/eval.js` [tests/tests_OK/eval.js:1-4]()
* **Expected Output**: `tests/tests_OK/expected_acc/eval.js` [tests/tests_OK/expected_acc/eval.js:1-4]()

```javascript
eval("5") + "test";
eval("") + "test";
([] + eval("5 + 5"))[0];
eval("") + 3;
```

Deobfuscates into constant string concatenations and numeric resolutions:
```javascript
'5test';
'undefinedtest';
'1';
NaN;
```

Sources: `tests/tests_OK/eval.js`, `tests/tests_OK/expected_acc/eval.js`

---

## 3. Prototype Access (`__proto__`)
Obfuscators frequently query internal properties like `__proto__` to extract constructor strings or methods without invoking standard globals directly [tests/tests_OK/__proto__.js:1](), [tests/tests_OK/expected_acc/__proto__.js:1-3]().

### Fixture Comparison
* **Obfuscated Input**: `tests/tests_OK/__proto__.js` [tests/tests_OK/__proto__.js:1]()
* **Expected Output**: `tests/tests_OK/expected_acc/__proto__.js` [tests/tests_OK/expected_acc/__proto__.js:1-3]()

```javascript
[].__proto__;a=String.fromCharCode(41);b=a
```

Reduced:
```javascript
[].__proto__;
a = ')';
b = ')';
```

Sources: `tests/tests_OK/__proto__.js`, `tests/tests_OK/expected_acc/__proto__.js`

---

## 4. Global Scope to Window Resolution (`global_to_window`)
Scripts often evade detection by deriving global constructor or function names dynamically from built-in objects or context references like `top` [tests/tests_OK/global_to_window.js:1-1](), [tests/tests_OK/expected_acc/global_to_window.js:1-2]().

### Fixture Comparison
* **Obfuscated Input**: `tests/tests_OK/global_to_window.js` [tests/tests_OK/global_to_window.js:1-1]()
* **Expected Output**: `tests/tests_OK/expected_acc/global_to_window.js` [tests/tests_OK/expected_acc/global_to_window.js:1-2]()

```javascript
x = 'al'+(top+0)[4]+'r'+(top+0)[6];eval(x)(1);
```

Reduced:
```javascript
x = 'alert';
alert(1);
```

Sources: `tests/tests_OK/global_to_window.js`, `tests/tests_OK/expected_acc/global_to_window.js`

---

## 5. Array Manipulation (`array_concat_reverse`)
Chained array operations used to construct obfuscated character lookup tables or bytecode arrays are evaluated and folded into literal arrays [tests/tests_OK/array_concat_reverse.js:1-1](), [tests/tests_OK/expected_acc/array_concat_reverse.js:1-13]().

### Fixture Comparison
* **Obfuscated Input**: `tests/tests_OK/array_concat_reverse.js` [tests/tests_OK/array_concat_reverse.js:1-1]()
* **Expected Output**: `tests/tests_OK/expected_acc/array_concat_reverse.js` [tests/tests_OK/expected_acc/array_concat_reverse.js:1-13]()

```javascript
[1,2,3,4].concat( 5,6,7,8,9,[10,11]).reverse();
```

Reduced:
```javascript
[
    11,
    10,
    9,
    8,
    7,
    6,
    5,
    4,
    3,
    2,
    1
];
```

Sources: `tests/tests_OK/array_concat_reverse.js`, `tests/tests_OK/expected_acc/array_concat_reverse.js`

---

## 6. Type Operators and Booleans (`typeof_and_bools`)
Unary operators (`!`, `typeof`) operating on literals, `this`, and uninitialized scopes are folded during constant evaluation [tests/tests_OK/typeof_and_bools.js:1-4](), [tests/tests_OK/expected_acc/typeof_and_bools.js:1-4]().

### Fixture Comparison
* **Obfuscated Input**: `tests/tests_OK/typeof_and_bools.js` [tests/tests_OK/typeof_and_bools.js:1-4]()
* **Expected Output**: `tests/tests_OK/expected_acc/typeof_and_bools.js` [tests/tests_OK/expected_acc/typeof_and_bools.js:1-4]()

```javascript
!this
typeof!this;
!Function;
typeof!Function;
```

Reduced:
```javascript
false;
'boolean';
false;
'boolean';
```

Sources: `tests/tests_OK/typeof_and_bools.js`, `tests/tests_OK/expected_acc/typeof_and_bools.js`

---

## Architectural Mapping

### Test Execution Flow (Natural Language to Code Entity Space)
The following diagram maps the test fixture verification process from test files to the assertion runner.

```mermaid
graph TD
    TestFile["tests/tests_OK/*.js"] --> AstReader["astFromFile"]
    ExpectedFile["tests/tests_OK/expected_acc/*.js"] --> ExpectedAst["esprima.parse"]
    AstReader --> DeobfuscateEngine["esdeob.deobfuscate"]
    DeobfuscateEngine --> GeneratedCode["escodegen.generate"]
    GeneratedCode --> Comparison["AssertEqual"]
    ExpectedAst --> Comparison
```

Sources: `tests/tests_OK/katakana.js`, `tests/tests_OK/expected_acc/katakana.js`

### AST Reduction Pipeline for Obfuscated Fixtures
The engine processes incoming fixtures through scope initialization and recursive AST reduction passes.

```mermaid
graph TD
    InputFixture["FixtureContent"] --> EsprimaParse["esprima.parse"]
    EsprimaParse --> InitEnv["initiateEnvironment"]
    InitEnv --> AstReduce["ast_reduce"]
    AstReduce --> PartialEval["vm.runInNewContext"]
    PartialEval --> EscodegenGen["escodegen.generate"]
    EscodegenGen --> FinalOutput["ReducedOutput"]
```

Sources: `tests/tests_OK/eval.js`, `tests/tests_OK/expected_acc/eval.js`

---

# Page: Language Semantics Test Cases

# Language Semantics Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tests_OK/Infinity_NaN.js](tests/tests_OK/Infinity_NaN.js)
- [tests/tests_OK/URIError.js](tests/tests_OK/URIError.js)
- [tests/tests_OK/expected_acc/Infinity_NaN.js](tests/tests_OK/expected_acc/Infinity_NaN.js)
- [tests/tests_OK/expected_acc/URIError.js](tests/tests_OK/expected_acc/URIError.js)
- [tests/tests_OK/expected_acc/return_and_sequence.js](tests/tests_OK/expected_acc/return_and_sequence.js)
- [tests/tests_OK/expected_acc/tagged_template_expression.js](tests/tests_OK/expected_acc/tagged_template_expression.js)
- [tests/tests_OK/expected_acc/template_literal.js](tests/tests_OK/expected_acc/template_literal.js)
- [tests/tests_OK/return_and_sequence.js](tests/tests_OK/return_and_sequence.js)
- [tests/tests_OK/tagged_template_expression.js](tests/tests_OK/tagged_template_expression.js)
- [tests/tests_OK/template_literal.js](tests/tests_OK/template_literal.js)

</details>



This section details the test fixtures categorized under language semantics within the JStillery test suite located in `tests/tests_OK/`. These fixtures validate the partial evaluation engine's capability to correctly handle JavaScript language features, including numeric edge cases, runtime error conditions during evaluation, sequence expressions, and modern ES6 syntax such as template literals and tagged templates.

---

## 1. Numeric Edge Cases (`Infinity_NaN`)

The numeric edge cases fixture evaluates how JStillery handles arithmetic involving special numeric values such as `NaN` and `Infinity`, as well as operations resulting from type coercion (e.g., `undefined + 2`).

Input fixture:
```javascript
undefined + 2;
NaN + 2;
Infinity + 2;
2/0;
```
[tests/tests_OK/Infinity_NaN.js:1-4]()

Expected accumulated output:
```javascript
NaN;
NaN;
Infinity;
Infinity;
```
[tests/tests_OK/expected_acc/Infinity_NaN.js:1-4]()

During partial evaluation, operations involving `undefined` and invalid numeric combinations correctly fold into `NaN`, while divisions by zero and unbounded arithmetic reduce to `Infinity`.

Sources: [tests/tests_OK/Infinity_NaN.js:1-4](), [tests/tests_OK/expected_acc/Infinity_NaN.js:1-4]()

---

## 2. Error Handling and Controlled Exceptions (`URIError`)

The `URIError` fixture exercises scenarios where malformed URI components or dynamic evaluations are processed. Specifically, it tests how the engine handles built-in string transformations and potential runtime errors (e.g., `decodeURIComponent('%xx')`) alongside dynamic `eval` calls.

Input fixture:
```javascript
eval(String.fromCharCode(97,108,101,114,116))(1);decodeURIComponent('%xx');
```
[tests/tests_OK/URIError.js:1]()

Expected accumulated output:
```javascript
alert(1);
decodeURIComponent('%xx');
```
[tests/tests_OK/expected_acc/URIError.js:1-2]()

The engine partially evaluates the `String.fromCharCode` conversion into the string `alert`, evaluates the inner `eval` call where safe, but preserves expressions like `decodeURIComponent('%xx')` which would otherwise throw a runtime `URIError` if forced in an unsafe evaluation context.

Sources: [tests/tests_OK/URIError.js:1](), [tests/tests_OK/expected_acc/URIError.js:1-2]()

---

## 3. Sequence Expressions and Return Statements (`return_and_sequence`)

JavaScript sequence expressions (comma operators) combined with `return` statements require precise AST structuring to maintain correct execution order and scoping semantics.

Input fixture:
```javascript
function x(){
  return a=2,b=a,c;
}
```
[tests/tests_OK/return_and_sequence.js:1-3]()

Expected accumulated output:
```javascript
function x() {
    {
        a = 2;
        b = a;
        return c;
    }
}
```
[tests/tests_OK/expected_acc/return_and_sequence.js:1-7]()

The AST reduction pass unpacks the sequence expression inside the return statement, transforming the comma-separated expressions into sequential statement blocks prior to returning the final identifier `c`.

Sources: [tests/tests_OK/return_and_sequence.js:1-3](), [tests/tests_OK/expected_acc/return_and_sequence.js:1-7]()

---

## 4. ES6 Syntax: Template Literals and Tagged Templates

JStillery supports modern ECMAScript features, notably template literals with expression interpolation and tagged template expressions.

### Template Literals

Input fixture:
```javascript
e="e";
l="l";
arg=`\x61${l+e}rt`;
setTimeout(arg)
```
[tests/tests_OK/template_literal.js:1-4]()

Expected accumulated output:
```javascript
e = 'e';
l = 'l';
arg = 'alert';
setTimeout('alert');
```
[tests/tests_OK/expected_acc/template_literal.js:1-4]()

Interpolated expressions like `\x61` and `l + e` are evaluated and concatenated, reducing the template literal back into a standard string literal (`'alert'`), which then propagates into the argument of `setTimeout`.

Sources: [tests/tests_OK/template_literal.js:1-4](), [tests/tests_OK/expected_acc/template_literal.js:1-4]()

### Tagged Templates

Input fixture:
```javascript
e = 'e';
l = 'l';
setTimeout`\x61${l+e}rt`;
a=(x) => {return String.fromCharCode`${x}`};
b=a(41);
```
[tests/tests_OK/tagged_template_expression.js:1-5]()

Expected accumulated output:
```javascript
e = 'e';
l = 'l';
setTimeout`a${ 'le' }rt`;
a = x => {
    return String.fromCharCode`${ 41 }`;
};
b = ')';
```
[tests/tests_OK/expected_acc/tagged_template_expression.js:1-7]()

Tagged template expressions preserve the tag function structure while partially evaluating constant parts of the template array and interpolated expressions (such as reducing `l+e` to `'le'` and evaluating `String.fromCharCode`${ 41 }``).

Sources: [tests/tests_OK/tagged_template_expression.js:1-5](), [tests/tests_OK/expected_acc/tagged_template_expression.js:1-7]()

---

## 5. Architectural Mapping of Language Semantics Tests

The following diagrams illustrate the mapping between the natural language concepts of language semantics testing and the concrete code entities within the JStillery test and reduction pipeline.

### Diagram: Test Fixture to Evaluation Pipeline Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Numeric Edge Cases"] --> B["Error Handling"]
        B --> C["Sequence Expressions"]
        C --> D["ES6 Template Literals"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["tests/tests_OK/Infinity_NaN.js"]
        F["tests/tests_OK/URIError.js"]
        G["tests/tests_OK/return_and_sequence.js"]
        H["tests/tests_OK/template_literal.js"]
        I["tests/tests_OK/tagged_template_expression.js"]
        J["tests/tests_OK/expected_acc/"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    D --> I
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

Sources: [tests/tests_OK/Infinity_NaN.js:1-4](), [tests/tests_OK/URIError.js:1](), [tests/tests_OK/return_and_sequence.js:1-3](), [tests/tests_OK/template_literal.js:1-4](), [tests/tests_OK/tagged_template_expression.js:1-5](), [tests/tests_OK/expected_acc/Infinity_NaN.js:1-4]()

### Diagram: Semantic AST Reduction Flow

```mermaid
graph TD
    T1["TemplateLiteralNode"] --> R1["ast_reduce"]
    T2["SequenceExpressionNode"] --> R1
    T3["BinaryExpressionNode"] --> R1
    
    R1 --> S1["Constant Folding"]
    R1 --> S2["Scope Evaluation"]
    
    S1 --> O1["Expected Acc Output"]
    S2 --> O1
```

Sources: [tests/tests_OK/expected_acc/return_and_sequence.js:1-7](), [tests/tests_OK/expected_acc/template_literal.js:1-4]()

---

# Page: Glossary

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