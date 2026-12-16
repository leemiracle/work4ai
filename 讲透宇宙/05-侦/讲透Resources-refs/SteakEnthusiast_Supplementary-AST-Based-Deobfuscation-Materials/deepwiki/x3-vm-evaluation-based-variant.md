<!-- source: DeepWiki mcp.deepwiki.com · repo SteakEnthusiast/Supplementary-AST-Based-Deobfuscation-Materials · extra page VM-Evaluation-Based Variant · fetched 2026-11-16 -->

# VM-Evaluation-Based Variant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/binaryAndUnaryProxyFuncsObfuscated.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/binaryAndUnaryProxyFuncsObfuscated.js)
- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js)
- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/output_vm.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/output_vm.js)

</details>



## Purpose and Scope
This section details the VM-evaluation-based deobfuscation variant located in `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:1-87](). Unlike pure AST-based simplification strategies that manually reconstruct or evaluate mathematical operations via AST node inspection, this approach leverages Node.js's built-in `vm` module (`vm`) to execute proxy function declarations and their associated call expressions directly within an isolated virtual context.

Sources: `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:1-87]()

---

## Architecture and Execution Pipeline

The script parses the obfuscated file using `@babel/parser`, traverses the AST with a `FunctionDeclaration` visitor named `simplifyBinaryExpressions`, and uses `vm` contexts to dynamically compute proxy function outputs.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual stages of VM-backed evaluation to the actual code structures and methods defined in `deobfuscator_vm.js` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:1-87]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AST Parsing"]
        B["Isolated Execution Context"]
        C["Constant Binding Validation"]
        D["Call Expression Evaluation"]
        E["AST Replacement & Cleanup"]
    end

    subgraph "CodeEntitySpace"
        A --> F["parser.parse(source)"]
        B --> G["vm.createContext()"]
        C --> H["scope.getBinding(id.name)"]
        D --> I["vm.runInContext(generate(parentPath.node).code, context)"]
        E --> J["parentPath.replaceWith(...) & path.remove()"]
    end
```
Sources: `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:20-56]()

---

## Detailed Implementation of `deobfuscator_vm.js`

### Visitor and Structural Validation
The `simplifyBinaryExpressions` visitor targets `FunctionDeclaration` nodes [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:24-27](). It inspects whether the body consists of a single `ReturnStatement` wrapping either a `BinaryExpression` or a `UnaryExpression` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:28-34]().

```mermaid
graph TD
    Node[FunctionDeclaration] --> BodyCheck["Check if body.body[0] is ReturnStatement"]
    BodyCheck --> ExprCheck["Check if argument is BinaryExpression or UnaryExpression"]
    ExprCheck -->|Valid Proxy| ContextInit["Create VM Context & Run Function"]
    ExprCheck -->|Invalid| Skip["Return / Skip"]
```
Sources: `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:24-34`()

### VM Context Initialization & Evaluation
Once a valid proxy function is identified:
1. A new sandbox context is created using `vm.createContext()` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:35-35]().
2. The function declaration itself is loaded into the VM via `vm.runInContext(generate(path.node).code, context)` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:37-37]().
3. The script retrieves the binding via `scope.getBinding(id.name)` to ensure the function is constant (`constant: true`) [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:38-39]().
4. For each reference path (`referencePaths`), it verifies if the parent is a `CallExpression` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:40-43]().
5. It evaluates the call expression string in the VM context (`vm.runInContext(generate(parentPath.node).code, context)`), wraps the result with `t.valueToNode(evaluatedValue)`, and replaces the call node [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:44-49]().
6. Finally, the proxy function declaration is pruned from the AST via `path.remove()` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:55-55]().

Sources: `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/deobfuscator_vm.js:35-56`()

---

## Input and Output Comparison

The technique transforms obfuscated code containing helper proxy functions and static calls into direct literal values.

### Input Fixture (`binaryAndUnaryProxyFuncsObfuscated.js`)
Defines helper functions like `add`, `subtract`, `falseUnary`, and performs assignments calling them [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/binaryAndUnaryProxyFuncsObfuscated.js:1-68]():
```javascript
function add(a, b) {
  return a + b;
}
let a = add(12, 45);
```
Sources: `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/binaryAndUnaryProxyFuncsObfuscated.js:1-68`()

### Output Fixture (`output_vm.js`)
After VM evaluation and replacement, proxy declarations are removed and calls are folded directly into their evaluated numeric or boolean values [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/output_vm.js:1-15]():
```javascript
let a = 57;
let k = true;
let m = 2;
```
Sources: `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST + VM-Evaluation-Based Simplfication/output_vm.js:1-15`()

---

