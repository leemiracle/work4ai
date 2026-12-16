<!-- source: DeepWiki mcp.deepwiki.com · repo mindedsecurity/JStillery · page 2 Deobfuscation Engine (src/) · fetched 2026-11-16 -->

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

