<!-- source: DeepWiki mcp.deepwiki.com · repo SteakEnthusiast/Supplementary-AST-Based-Deobfuscation-Materials · page 2 Proxy Function Deobfuscation · fetched 2026-11-16 -->

# Proxy Function Deobfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js)
- [Proxy Functions/Literal Arguments/deobfuscator.js](Proxy Functions/Literal Arguments/deobfuscator.js)
- [Proxy Functions/Literal Arguments/output.js](Proxy Functions/Literal Arguments/output.js)
- [Proxy Functions/Literal Arguments/proxyFuncsObfuscated.js](Proxy Functions/Literal Arguments/proxyFuncsObfuscated.js)

</details>



## Purpose and Scope
This page provides a high-level overview of proxy-function obfuscation techniques and the four primary demo variants implemented in the repository. Proxy functions obscure program logic by routing calls through layers of helper functions, wrapping expressions, or delegating operations to intermediate scopes. 

For detailed technical breakdowns, code implementations, and fixtures, refer to the child pages linked throughout this document.

Sources: 
- `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:1-118`
- `Proxy Functions/Literal Arguments/deobfuscator.js:1-139`

---

## Overview of Proxy-Function Obfuscation
Proxy-function obfuscation introduces layers of abstraction by replacing direct operations or function calls with intermediary helper functions. These helpers often evaluate simple binary or unary expressions [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:31-35] or forward arguments through variable assignments. 

To reverse this pattern, static analysis tools utilize AST visitors to resolve bindings [Proxy Functions/Literal Arguments/deobfuscator.js:51-54], substitute arguments into expression trees [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:67-75], and inline the results directly into call sites `[Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:82]`.

```mermaid
graph TD
  sub5[""Natural Language & Obfuscation Concepts""] --> sub6[""Code Entity Space Implementation""]
  sub6 --> nodeA[""simplifyBinaryAndUnaryProxyFunctions Visitor""]
  sub6 --> nodeB[""simplifyProxyCalls Visitor""]
  nodeA --> nodeC[""Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:23""]
  nodeB --> nodeD[""Proxy Functions/Literal Arguments/deobfuscator.js:25""]
```
Sources: 
- `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:23-88`
- `Proxy Functions/Literal Arguments/deobfuscator.js:25-109`

---

## 2.1 Binary & Unary Expression Proxy Functions (AST-Based)
This variant targets function declarations where the body consists of a single return statement containing a `BinaryExpression` or `UnaryExpression` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:28-35]. The deobfuscator inspects scope bindings, tracks reference paths [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:40], and safely substitutes parameters with actual arguments `[Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:67-75]`. It also handles integrity-check cases (`CantBeRemoved`) where proxy functions cannot be safely deleted `[Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:52-59]`.

For details, see [Binary & Unary Expression Proxy Functions (AST-Based)](#2.1).

### 2.1.1 VM-Evaluation-Based Variant
The VM-evaluation-based variant extends AST analysis by executing complex proxy computations inside a sandboxed JavaScript virtual machine environment, handling obfuscation layers that resist pure static AST rewrites.

For details, see [Binary & Unary Expression Proxy Functions (AST-Based)](#2.1).

### 2.1.2 Legacy [OLD, Simple Case Only] Implementation
The earlier legacy implementation provides a baseline approach to proxy function removal but lacks support for multi-parameter operations and complex expression nesting, leading to its supersession by the modern AST visitor.

For details, see [Binary & Unary Expression Proxy Functions (AST-Based)](#2.1).

Sources: 
- `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:23-88`

---

## 2.2 Variable Assignment Proxy Functions
Variable assignment proxy functions involve closures or identifiers assigned to variables that serve exclusively to forward parameters or wrap other calls. Deobfuscation requires differentiating between variants with referenced parameters versus those without, utilizing `paramsReferenced` checks to determine whether parameters can be safely inlined or if wrapper logic must be preserved.

For details, see [Variable Assignment Proxy Functions](#2.2).

Sources: 
- `Proxy Functions/Literal Arguments/deobfuscator.js:62-64`

---

## 2.3 Literal-Argument Proxy Call Simplification
When proxy functions receive literal or evaluatable binary arguments, the `simplifyProxyCalls` visitor evaluates constant expressions at the call site using `path.evaluate()` [Proxy Functions/Literal Arguments/deobfuscator.js:41], resolves variable and function bindings [Proxy Functions/Literal Arguments/deobfuscator.js:51], substitutes parameters [Proxy Functions/Literal Arguments/deobfuscator.js:82-93], and triggers `scope.crawl()` to maintain AST integrity `[Proxy Functions/Literal Arguments/deobfuscator.js:103]`.

```mermaid
graph TD
  sub7[""Call Expression Traversal Space""] --> sub8[""Babel AST API Calls""]
  sub8 --> nodeE[""path.get('arguments')""]
  sub8 --> nodeF[""argVal.evaluate()""]
  sub8 --> nodeG[""parentPath.scope.getBinding()""]
  sub8 --> nodeH[""path.replaceWithMultiple()""]
  nodeE --> nodeI[""Proxy Functions/Literal Arguments/deobfuscator.js:37""]
  nodeF --> nodeJ[""Proxy Functions/Literal Arguments/deobfuscator.js:41""]
  nodeG --> nodeK[""Proxy Functions/Literal Arguments/deobfuscator.js:51""]
  nodeH --> nodeL[""Proxy Functions/Literal Arguments/deobfuscator.js:102""]
```
Sources: 
- `Proxy Functions/Literal Arguments/deobfuscator.js:25-109`

For details, see [Literal-Argument Proxy Call Simplification](#2.3).

---

