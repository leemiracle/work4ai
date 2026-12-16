<!-- source: DeepWiki mcp.deepwiki.com · repo SteakEnthusiast/Supplementary-AST-Based-Deobfuscation-Materials · extra page JSFuck Deobfuscation · fetched 2026-11-16 -->

# JSFuck Deobfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Constant Folding/JSFuck/JSFuck with a Twist/deobfuscator.js](Constant Folding/JSFuck/JSFuck with a Twist/deobfuscator.js)
- [Constant Folding/JSFuck/JSFuck with a Twist/jsFuckObfuscated.js](Constant Folding/JSFuck/JSFuck with a Twist/jsFuckObfuscated.js)
- [Constant Folding/JSFuck/JSFuck with a Twist/output.js](Constant Folding/JSFuck/JSFuck with a Twist/output.js)
- [Constant Folding/JSFuck/Simple/deobfuscator.js](Constant Folding/JSFuck/Simple/deobfuscator.js)
- [Constant Folding/JSFuck/Simple/jsFuckObfuscated.js](Constant Folding/JSFuck/Simple/jsFuckObfuscated.js)
- [Constant Folding/JSFuck/Simple/output.js](Constant Folding/JSFuck/Simple/output.js)

</details>



## Purpose and Scope
This page details the implementation of JSFuck deobfuscation techniques used to reduce heavily-encoded JavaScript expressions—which rely exclusively on a subset of characters (`[]`, `!`, `+`, `~`) and implicit type coercions—back into clean, readable literals. It covers two primary variations provided in the codebase: the standard **Simple** JSFuck demo and the **JSFuck with a Twist** demo, which introduces handling for sparse arrays during evaluation.

---

## 1. Simple JSFuck Evaluation

The standard JSFuck deobfuscator processes expressions consisting of nested unary operators (`!`, `+`, `~`), empty arrays (`[]`), and binary arithmetic operations. Because JSFuck code relies heavily on constant expressions evaluated at runtime, Babel's AST evaluation capabilities can fold the entire structure down to a single primitive value.

### Implementation Details
The script reads `jsFuckObfuscated.js` [Constant Folding/Simple/deobfuscator.js:65](), parses it into an Abstract Syntax Tree (AST) using `@babel/parser` [Constant Folding/Simple/deobfuscator.js:20](), and executes a traversal visitor targeting binary and unary expressions [Constant Folding/Simple/deobfuscator.js:24-37]().

```mermaid
graph TD
  A["SourceCode"] -->|parser.parse| B["AST"]
  B -->|traverse| C["constantFold Visitor"]
  C -->|path.evaluate| D["Computed Value"]
  D -->|t.valueToNode| E["Literal Replacement"]
  E -->|generate & beautify| F["output.js"]

  sub-sections
  classDef default fill:none,stroke:none;
```
*Sources: [Constant Folding/Simple/deobfuscator.js:18-49]()*

The `constantFold` visitor targets `BinaryExpression` and `UnaryExpression` nodes [Constant Folding/Simple/deobfuscator.js:24]():
- Unary operators `-` and `void` are explicitly ignored to prevent undesired transformations [Constant Folding/Simple/deobfuscator.js:26-30]().
- `path.evaluate()` is invoked on the node to calculate the constant expression value [Constant Folding/Simple/deobfuscator.js:31]().
- If the evaluation is confident and yields a finite number, `t.valueToNode(value)` generates an explicit literal replacement [Constant Folding/Simple/deobfuscator.js:32-35]().

*Sources: [Constant Folding/Simple/deobfuscator.js:22-37]()*

---

## 2. JSFuck "With a Twist" (Sparse Array Handling)

The "with a Twist" variation handles obfuscated expressions that include sparse arrays or empty array slots (e.g., `[[[[[]], , ,]]]] != 0`) [Constant Folding/JSFuck/JSFuck with a Twist/jsFuckObfuscated.js:6](). Standard AST evaluators fail on sparse array elements unless they are explicitly normalized.

### Array Normalization Visitor
Before constant folding is applied, a preliminary traversal visitor named `fixArrays` inspects `ArrayExpression` nodes [Constant Folding/JSFuck/JSFuck with a Twist/deobfuscator.js:22-30](). It checks each element in the array path; if an element node is missing (indicating an empty slot), it replaces the slot with an explicit `undefined` literal node via `t.valueToNode(undefined)` [Constant Folding/JSFuck/JSFuck with a Twist/deobfuscator.js:24-28]().

```mermaid
graph TD
  A["ArrayExpression"] -->|path.get(elements)| B["elem.node Check"]
  B -->|Missing Node| C["t.valueToNode(undefined)"]
  C -->|elem.replaceWith| D["Normalized ArrayExpression"]
  D -->|traverse| E["constantFold Visitor"]
  E -->|path.evaluate| F["output.js"]

  sub-sections
  classDef default fill:none,stroke:none;
```
*Sources: [Constant Folding/JSFuck/JSFuck with a Twist/deobfuscator.js:22-51]()*

Once sparse arrays are normalized into explicit `undefined`-populated structures, the standard `constantFold` visitor evaluates the expression safely and converts it into its final literal representation (`1`) [Constant Folding/JSFuck/JSFuck with a Twist/output.js:1]().

*Sources: [Constant Folding/JSFuck/JSFuck with a Twist/deobfuscator.js:22-60](), [Constant Folding/JSFuck/JSFuck with a Twist/output.js:1-1]()*

---

