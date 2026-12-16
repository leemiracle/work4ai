<!-- source: DeepWiki mcp.deepwiki.com · repo SteakEnthusiast/Supplementary-AST-Based-Deobfuscation-Materials · page 3 Expression Simplification Techniques · fetched 2026-11-16 -->

# Expression Simplification Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Constant Folding/Basic Example/deobfuscator.js](Constant Folding/Basic Example/deobfuscator.js)
- [Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js](Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js)
- [Sequence Expressions/General Sequence Expression Unroller/output.js](Sequence Expressions/General Sequence Expression Unroller/output.js)
- [Sequence Expressions/General Sequence Expression Unroller/sequenceExpr.js](Sequence Expressions/General Sequence Expression Unroller/sequenceExpr.js)

</details>



Expression Simplification Techniques encompass transformations that reduce complex, encoded, or obfuscated expressions into cleaner, canonical forms. This category covers evaluating static expressions at parse time (constant folding), replacing variable references with their literal initialization values (constant substitution), and flattening comma-separated comma expressions into sequential statements (sequence expression unrolling). 

As a parent overview, this page outlines the core simplification strategies implemented across the repository. For deep technical details, implementation steps, and edge cases, see the child pages:
- [Constant Folding](#3.1)
- [Constant Substitution](#3.2)
- [Sequence Expression Unrolling](#3.3)

Sources: `Constant Folding/Basic Example/deobfuscator.js:1-62`, `Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:1-95`

---

## 3.1 Constant Folding Overview

Constant folding evaluates static expressions during AST traversal and replaces them with their computed primitive values. In the basic implementation found in `Constant Folding/Basic Example/deobfuscator.js`, a `BinaryExpression` visitor utilizes Babel's `path.evaluate()` to determine if an expression is statically confident. If successful, `t.valueToNode()` generates a replacement literal node [Constant Folding/Basic Example/deobfuscator.js:23-32].

More advanced variants handle complex string concatenation chains and heavy encoding schemes such as JSFuck, resolving deeply nested structures back into readable literals.

For full implementation details, see [Constant Folding](#3.1).

```mermaid
graph TD
  subgraph CodeEntitySpace
    cf["Constant Folding/Basic Example/deobfuscator.js"]
    visitor["foldConstantsVisitor"]
    binExp["BinaryExpression(path)"]
    evalCall["path.evaluate()"]
    valToNode["t.valueToNode(value)"]
  end
  cf --> visitor
  visitor --> binExp
  binExp --> evalCall
  evalCall --> valToNode
```
*Diagram: Constant folding visitor evaluation pipeline.*

Sources: `Constant Folding/Basic Example/deobfuscator.js:23-32`

---

## 3.2 Constant Substitution Overview

Constant substitution targets literal-initialized variable bindings, tracking their usages across the scope via `referencePaths`. By substituting these reference paths with their initial literal values and subsequently removing the declarations, dead bindings and unnecessary variable indirection are eliminated. 

For complete documentation on the `replaceRefsToConstants` visitor, fixture transformations, and handling scope references, see [Constant Substitution](#3.2).

Sources: `Constant Folding/Basic Example/deobfuscator.js:1-62`

---

## 3.3 Sequence Expression Unrolling Overview

Sequence expressions (`SequenceExpression`) use the comma operator to chain multiple expressions into a single statement position, often used by obfuscators to conceal control flow or inline multiple side effects. 

The general sequence expression unroller (`Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js`) inspects the parent context of a `SequenceExpression` using `unrollSequenceExpressions`. Depending on whether the parent is a variable declarator, assignment, or return statement, expressions are extracted into preceding statements using `insertBefore()` or replaced via `replaceWithMultiple()` [Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:26-66].

For detailed parent-context analysis and specialized return-statement unrollers, see [Sequence Expression Unrolling](#3.3).

```mermaid
graph TD
  subgraph CodeEntitySpace
    seqScript["Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js"]
    unrollVis["unrollSequenceExpressions"]
    seqNode["SequenceExpression(path)"]
    parentCheck["parentPath check"]
    insertAction["insertBefore() / replaceWithMultiple()"]
  end
  seqScript --> unrollVis
  unrollVis --> seqNode
  seqNode --> parentCheck
  parentCheck --> insertAction
```
*Diagram: Sequence expression unrolling decision flow.*

Sources: `Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:26-66`

---

