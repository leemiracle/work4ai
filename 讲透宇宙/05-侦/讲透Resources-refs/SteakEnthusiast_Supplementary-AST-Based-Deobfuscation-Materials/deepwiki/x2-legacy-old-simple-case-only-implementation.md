<!-- source: DeepWiki mcp.deepwiki.com · repo SteakEnthusiast/Supplementary-AST-Based-Deobfuscation-Materials · extra page Legacy [OLD, Simple Case Only] Implementation · fetched 2026-11-16 -->

# Legacy [OLD, Simple Case Only] Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/binaryAndUnaryProxyFuncsObfuscated.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/binaryAndUnaryProxyFuncsObfuscated.js)
- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js)
- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/output.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/output.js)

</details>



The purpose of this section is to detail the legacy, simplified AST-based deobfuscation script (`deobfuscator.js`) found in the `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/` directory [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:1-170](). This implementation represents an early approach to handling binary and unary proxy functions before being superseded by more robust, generalized implementations. It illustrates the fundamental concepts of AST pattern matching and call-site substitution using `@babel/traverse` and `@babel/types`, while also highlighting its inherent structural limitations when encountering non-trivial proxy bodies.

---

## 1. Implementation Overview & Data Flow

The legacy deobfuscator processes an obfuscated source file by parsing it into an Abstract Syntax Tree (AST), visiting `FunctionDeclaration` nodes, verifying if the function conforms to a simple proxy pattern, inspecting its scope bindings, and replacing all call sites with equivalent primitive binary or unary expressions.

```
Title: "Legacy Deobfuscation Pipeline"
graph TD
    A["readFileSync('./binaryAndUnaryProxyFuncsObfuscated.js')"] -->|Source Code| B["parser.parse(source)"]
    B -->|AST| C["traverse(ast, simplifyBinaryExpressions)"]
    C -->|FunctionDeclaration| D["Check Body & Return Statement"]
    D -->|Valid Binary/Unary| E["scope.getBinding(id.name)"]
    E -->|Reference Paths| F["parentPath.replaceWith(...)"]
    F -->|Modified AST| G["generate(ast)"]
    G -->|Raw Code| H["beautify(deobfCode)"]
    H -->|Clean Code| I["writeCodeToFile('output.js')"]
```
*Sources: [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:19-153]()*

---

## 2. Key Functions and AST Visitor Logic

The core logic resides within the `simplifyBinaryExpressions` visitor object passed to `@babel/traverse` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:24-140]().

### Function Analysis & Validation
For every `FunctionDeclaration`, the visitor performs several checks:
1. **Immediate Return Check**: Assumes the function body contains a single statement which must be a `ReturnStatement` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:25-29]().
2. **Expression Type Check**: Ensures the return argument is either a `BinaryExpression` or a `UnaryExpression` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:31-36]().
3. **Parameter Matching**: 
   - For `BinaryExpression`, it requires exactly 2 parameters and determines whether parameter order is preserved (`leftParamFirst = true`) or inverted (`leftParamFirst = false`) by comparing parameter names against the expression operands [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:57-85]().
   - For `UnaryExpression`, it requires exactly 1 parameter [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:86-93]().

### Scope Binding and Call-Site Replacement
Once a valid function structure is identified, the script fetches its scope binding using `scope.getBinding(id.name)` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:95](). If the binding is constant, it iterates over `referencePaths` to transform each `CallExpression` parent [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:96-135]().

```
Title: "Visitor Scope and Reference Handling"
graph TD
    A["FunctionDeclaration(path)"] --> B["Extract node, scope, params"]
    B --> C{{"t.isBinaryExpression / UnaryExpression"}}
    C -->|Binary| D["Check params.length === 2"]
    C -->|Unary| E["Check params.length === 1"]
    D --> F["Determine leftParamFirst"]
    F --> G["Get scope.getBinding(id.name)"]
    E --> G
    G --> H{{"Is constant?"}}
    H -->|Yes| I["Iterate referencePaths"]
    I --> J["Inspect parentPath for CallExpression"]
    J --> K["Replace CallExpression with binary/unary expression node"]
    K --> L{{"shouldDelete?"}}
    L -->|Yes| M["path.remove()"]
```
*Sources: [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:24-139]()*

---

## 3. Limitations and Why It Was Superseded

While this implementation successfully simplifies basic arithmetic and logical wrappers (as seen in `output.js`), it exhibits significant rigidity:

1. **Strict Body Constraints**: It assumes the function body has a single statement (`body.body[0]`) that is a return statement [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:29](). Any extra logging, variable declarations, or block statements cause it to bail out.
2. **Binary Parameter Constraints**: It only maps direct parameter identifiers (`a` and `b`). It cannot handle complex expressions inside the return statement, such as `return a + !b;` (found in `multiple(a, b)`), logging an error: `Don't know how to handle:` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:70-79, 49-51]().
3. **Lack of VM Fallback**: Unlike VM-evaluation variants, this script relies purely on static AST node structure matching, making it incapable of resolving obfuscated expressions that require runtime evaluation or constant folding of internal helper calls.

Because of these limitations, this script was superseded by more robust AST-based and VM-evaluation-based deobfuscators [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:4-5]().

Sources:
- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/deobfuscator.js:1-170]()
- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/output.js:1-14]()
- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/[OLD, Simple Case Only ] AST-Based/binaryAndUnaryProxyFuncsObfuscated.js:1-68]()

---

