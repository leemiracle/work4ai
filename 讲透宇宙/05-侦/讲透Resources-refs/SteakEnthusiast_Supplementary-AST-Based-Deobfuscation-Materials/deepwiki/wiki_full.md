# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The `Supplementary-AST-Based-Deobfuscation-Materials` repository serves as accompanying source material for the [ReverseJS](http://SteakEnthusiast.github.io) blog posts [README.md:1-3](). It provides concise, practical examples demonstrating how to manipulate Abstract Syntax Trees (ASTs) using Babel to deobfuscate JavaScript code [README.md:1-3](). While many auxiliary scripts in the repository are experimental or historical, they serve as valuable learning references for reverse engineers [README.md:13-15]().

Sources: [README.md:1-4](), [README.md:13-15]()

## Repository Layout and Demo Organization

The repository is organized around discrete obfuscation and deobfuscation techniques. Each technique typically resides in its own dedicated directory, containing an obfuscated input file, a transformation script (`deobfuscator.js`), and a generated result (`output.js`). 

```mermaid
graph TD
    Repo["Supplementary-AST-Based-Deobfuscation-Materials"] --> Documentation["README.md"]
    Repo --> TechniqueDir["Technique Folders"]
    TechniqueDir --> InputCode["Obfuscated Input Files"]
    TechniqueDir --> DeobScript["deobfuscator.js"]
    TechniqueDir --> OutputCode["output.js"]
```
Sources: [README.md:1-10]()

## Getting Started

Running the demos requires installing the project dependencies via `npm install` and executing the transformation scripts with Node.js [README.md:5-10](). 

For full details on setup, package dependencies, execution instructions, and repository hygiene, see [Getting Started](#1.1).

Sources: [README.md:5-10]()

## Common Deobfuscator Script Anatomy

Most deobfuscation demos in this repository share a common architectural pipeline: parsing source code into an AST using `@babel/parser`, walking and mutating the tree using `babel.traverse` with a custom visitor, generating code via `@babel/generator`, formatting the output with `js-beautify`, and writing the final result to disk.

```mermaid
graph TD
    Input["Obfuscated Source File"] --> Parser["@babel/parser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Traverse["babel.traverse(visitor)"]
    Traverse --> Generator["@babel/generator"]
    Generator --> Beautifier["js-beautify"]
    Beautifier --> Output["output.js"]
```

For detailed information on visitor patterns, scope bindings, and helper utility functions shared across scripts, see [Common Deobfuscator Script Anatomy](#1.2).

Sources: [README.md:1-15]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [package-lock.json](package-lock.json)

</details>



This page details the setup, dependency management, execution workflow, and repository exclusion rules required to run the AST-based deobfuscation demos provided in `Supplementary-AST-Based-Deobfuscation-Materials`. 

## Setup and Dependencies

To execute the deobfuscation scripts, Node.js environment setup is required. The project relies on Babel for AST manipulation and traversal, along with `js-beautify` for output formatting. 

Dependencies are managed via `package-lock.json` (which defines the locked dependency tree for the project root). The core runtime dependencies specified in the project configuration include:
- `@babel/core` (`[package-lock.json:12-12]()`): Provides the core parser (`@babel/parser`), traverse (`@babel/traverse`), generator (`@babel/generator`), and types (`@babel/types`) needed for AST transformations.
- `js-beautify` (`[package-lock.json:14-14]()`): Used to format and clean up the generated JavaScript code written to `output.js` after AST transformations.
- `fs` (`[package-lock.json:13-13]()`): Node.js file system module used to read obfuscated source inputs and write deobfuscated outputs.

Installation is performed via standard package management commands as outlined in the documentation:

```bash
npm install
```

Sources: `[package-lock.json:11-16]`, `[README.md:7-7]()`

```mermaid
graph TD
    A["UserCommand"] -->|Runs| B["npmInstall"]
    B -->|Resolves| C["package-lock.json"]
    C -->|Installs| D["NodeModulesFolder"]
    D -->|Includes| E["@babel/core"]
    D -->|Includes| F["js-beautify"]
    D -->|Includes| G["fs"]

    subgraph "Dependency Space"
    C
    D
    E
    F
    G
    end
```
*Figure 1: Dependency resolution and installation flow linking user commands to package configurations.*

Sources: `[README.md:5-8]`, `[package-lock.json:11-16]()`

## Running Demos

Each deobfuscation technique resides in its own isolated directory containing an obfuscated input file, a transformation script (`deobfuscator.js`), and an output target (`output.js`). 

To run a specific demo:
1. Navigate into the target technique directory `[README.md:9-9]()`.
2. Execute the deobfuscation script using Node.js:
   ```bash
   node deobfuscator.js
   ```

```mermaid
graph TD
    A["UserTerminal"] -->|CDToDirectory| B["DemoFolder"]
    B -->|ExecutesNode| C["deobfuscator.js"]
    C -->|ReadsInput| D["ObfuscatedInputScript"]
    C -->|TransformsAST| E["BabelTraverseCore"]
    C -->|WritesOutput| F["output.js"]

    subgraph "Execution Space"
    C
    D
    E
    F
    end
```
*Figure 2: Execution lifecycle of a demo script showing interactions between `deobfuscator.js` and input/output artifacts.*

Sources: `[README.md:5-10]()`

## `.gitignore` Configuration

The repository root includes a `.gitignore` file that excludes local dependency directories as well as specific experimental or bulky technique subdirectories (`[/.gitignore:1-3]()`). 

Specifically, the ignored patterns include:
- `**/Ternary Expression to If Statement/` (`[/.gitignore:1-1]()`)
- `**/Logical Expression to If Statement/` (`[/.gitignore:2-2]()`)
- `**/node_modules/` (`[/.gitignore:3-3]()`)

This ensures that local dependency caches and specialized work-in-progress directories are not tracked by version control.

Sources: `[/.gitignore:1-3]()`

---

# Page: Common Deobfuscator Script Anatomy

# Common Deobfuscator Script Anatomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Constant Substitution/constantReferencesObfuscated.js](Constant Substitution/constantReferencesObfuscated.js)
- [Constant Substitution/deobfuscator.js](Constant Substitution/deobfuscator.js)
- [Constant Substitution/original.js](Constant Substitution/original.js)
- [Constant Substitution/output.js](Constant Substitution/output.js)
- [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js](Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js)
- [Dead Code Removal/Removing Unreferenced Variables/output.js](Dead Code Removal/Removing Unreferenced Variables/output.js)
- [Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js](Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js)
- [Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js](Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js)
- [Sequence Expressions/General Sequence Expression Unroller/output.js](Sequence Expressions/General Sequence Expression Unroller/output.js)
- [Sequence Expressions/General Sequence Expression Unroller/sequenceExpr.js](Sequence Expressions/General Sequence Expression Unroller/sequenceExpr.js)

</details>



## Purpose and Scope
This page details the architectural design and execution pipeline common to nearly all deobfuscation scripts (`deobfuscator.js`) within the repository. Every demo follows a predictable pipeline: reading obfuscated source files, parsing them into an Abstract Syntax Tree (AST), traversing and mutating the AST using `@babel/traverse` visitors, generating raw JavaScript code via `@babel/generator`, formatting it with `js-beautify`, and writing the final result to `output.js`.

Sources: `[Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:1-92]`, `[Constant Substitution/deobfuscator.js:1-66]`, `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:1-61]`

---

## The Shared Execution Pipeline

The core deobfuscation workflow is encapsulated inside a main `deobfuscate(source)` function. Data flows linearly from file ingestion down to disk persistence.

```mermaid
graph TD
    SourceInput["Source File Input"] -->| "readFileSync()" | ParseAST["parser.parse()"]
    ParseAST -->| "AST Object" | TraverseAST["traverse()"]
    TraverseAST -->| "Modified AST" | GenerateCode["generate()"]
    GenerateCode -->| "Raw String" | BeautifyCode["beautify()"]
    BeautifyCode -->| "Formatted String" | WriteFile["writeCodeToFile()"]
    WriteFile -->| "output.js" | OutputTarget["Output File"]
```
*Figure 1: Data flow pipeline for deobfuscator scripts.*

Sources: `[Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:18-78]`, `[Constant Substitution/deobfuscator.js:18-52]`

---

## Core Modules and Dependencies

All demo scripts rely on a standardized set of npm packages for parsing, traversal, AST manipulation, code generation, formatting, and file I/O.

| Module | Package / Builtin | Role in Pipeline |
| :--- | :--- | :--- |
| `parser` | `@babel/parser` | Parses raw JavaScript source code into an AST. |
| `traverse` | `@babel/traverse` | Navigates the AST using visitor objects. |
| `t` | `@babel/types` | Helper utility for building and validating AST nodes. |
| `generate` | `@babel/generator` | Serializes the modified AST back into source code. |
| `beautify` | `js-beautify` | Restores readable indentation and layout to generated code. |
| `fs` | Node.js `fs` | Reads input fixtures and writes to `output.js`. |

Sources: `[Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:6-11]`, `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:6-11]`

---

## AST Parsing, Traversal, and Generation Mechanics

To bridge high-level deobfuscation concepts with concrete code entities, the pipeline delegates specific operations to dedicated functions and library methods.

```mermaid
graph TD
    ParserSystem["SourceParserSystem"] -->| "Invokes" | parserParse["parser.parse()"]
    VisitorSys["ASTVisitorSystem"] -->| "Invokes" | traverseAST["traverse()"]
    GeneratorSys["CodeGeneratorSystem"] -->| "Invokes" | generateCode["generate()"]
    BeautifierSys["CodeBeautifierSystem"] -->| "Invokes" | beautifyCode["beautify()"]
    WriterSys["FileSystemWriterSystem"] -->| "Invokes" | writeCodeToFileFunc["writeCodeToFile()"]
```
*Finding 2: Mapping architectural roles to implementation functions.*

### Key Implementation Steps
1. **Parsing:** `parser.parse(source)` converts the raw string into an AST (`[Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:20]()`).
2. **Traversal:** `traverse(ast, visitor)` executes visitor methods against matching AST node types (`[Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:68]()`).
3. **Code Generation:** `generate(ast, { comments: false })` serializes the mutated AST while stripping comments (`[Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:71]()`).
4. **Beautification:** `beautify(deobfCode, { indent_size: 2 })` normalizes indentation and spacing (`[Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:72-75]()`).
5. **File Output:** `writeCodeToFile(deobfCode)` writes the result to `output.js` using `writeFile` (`[Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:83-92]()`).

Sources: `[Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:18-92]`

---

## Visitors and Scope Bindings Conventions

Deobfuscators rely heavily on Babel's lexical scope and binding analysis to safely substitute constants, eliminate dead code, or inline variables without breaking variable shadowing or scope rules.

```mermaid
graph TD
    BindingLookup["ScopeBindingLookup"] -->| "Calls" | getBinding["path.scope.getBinding()"]
    ConstantCheck["ConstantCheck"] -->| "Inspects" | constantProp["binding.constant"]
    ReferenceIteration["ReferenceIteration"] -->| "Iterates" | refPaths["binding.referencePaths"]
    NodeMutation["NodeMutation"] -->| "Calls" | replaceWith["referencedPath.replaceWith()"]
    NodePruning["NodePruning"] -->| "Calls" | pathRemove["path.remove()"]
```
*Figure 3: Scope binding inspection and AST path manipulation flow.*

### Conventions in Practice
* **Scope Binding Queries:** Scripts inspect bindings via `path.scope.getBinding(id.name)` (`[Constant Substitution/deobfuscator.js:29]()`, `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:28]()`).
* **Constant & Reference Checks:** Checking `constant` and `referenced` flags ensures safe replacement or removal (`[Constant Substitution/deobfuscator.js:31]()`, `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:30]()`).
* **Reference Replacement:** Iterating over `referencePaths` allows replacing every usage of a variable with its initializer node (`[Constant Substitution/deobfuscator.js:33-35]()`).
* **Node Removal:** Once references are handled, declarations are pruned using `path.remove()` (`[Constant Substitution/deobfuscator.js:37]()`, `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:31]()`).

Sources: `[Constant Substitution/deobfuscator.js:24-38]`, `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-33]`

---

# Page: Proxy Function Deobfuscation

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

# Page: Binary & Unary Expression Proxy Functions (AST-Based)

# Binary & Unary Expression Proxy Functions (AST-Based)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/binaryAndUnaryProxyFuncsObfuscated.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/binaryAndUnaryProxyFuncsObfuscated.js)
- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js)
- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/output.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/output.js)

</details>



## Purpose and Scope

This page outlines the AST-based deobfuscation approach for binary and unary expression proxy functions. Proxy functions are small helper routines generated during obfuscation to wrap standard JavaScript operators (such as arithmetic, bitwise, comparison, and unary operations), thereby obscuring direct evaluation. 

The primary implementation is located in `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:1-118](). 

As a parent page, this document provides a high-level architectural overview of the visitor pipeline, scope binding checks, argument substitution mechanics, and the `CantBeRemoved` integrity-check safeguard. For specialized variants and historical implementations, refer to the child pages:
- [VM-Evaluation-Based Variant](#2.1.1)
- [Legacy [OLD, Simple Case Only] Implementation](#2.1.2)

---

## AST Visitor Pipeline (`simplifyBinaryAndUnaryProxyFunctions`)

The core deobfuscation engine parses the source code into an Abstract Syntax Tree (AST) and traverses it using a visitor named `simplifyBinaryAndUnaryProxyFunctions` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:20-23](). 

The visitor targets `FunctionDeclaration` nodes, validating that the function body consists of a single return statement whose argument is strictly a `BinaryExpression` or a `UnaryExpression` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:24-35]().

```mermaid
graph TD
    A["ParserParse"] --> B["TraversalAST"]
    B --> C["FunctionDeclarationVisitor"]
    C --> D{"SingleReturnStatement?"}
    D -- Yes --> E{"BinaryOrUnaryExpression?"}
    E -- Yes --> F["AnalyzeScopeAndReferences"]
    D -- No --> G["SkipNode"]
    E -- No --> G
```
*Sources: `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:20-35`()*

---

## Scope Binding, Reference Checks, and `CantBeRemoved`

Before any proxy function can be safely inlined and removed from the AST, the deobfuscator inspects its scope bindings using `scope.getBinding(id.name)` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:40]().

1. **Constant Check**: If the function binding is modified or redefined elsewhere, deobfuscation is aborted (`if (!constant) return`) [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:41-42]().
2. **Reference Analysis**: The visitor iterates over all `referencePaths` to ensure every reference occurs strictly as the callee of a `CallExpression` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:46-59]().
3. **Integrity Checks (`CantBeRemoved`)**: If a function is referenced outside of a `CallExpression` context—such as being passed as an object reference or invoked via `.toString()` (as seen with `CantBeRemoved`)—the `shouldDelete` flag is set to `false` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:37-58, binaryAndUnaryProxyFuncsObfuscated.js:1-3, 76-81](). In such cases, all call sites are still inlined, but the function declaration itself is preserved in `output.js` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/output.js:1-3, 20-23]().

```mermaid
graph TD
    A["ScopeGetBinding"] --> B{"IsConstant?"}
    B -- No --> C["AbortProcessing"]
    B -- Yes --> D["IterateReferencePaths"]
    D --> E{"ParentIsCallExpression?"}
    E -- No --> F["SetShouldDeleteFalse"]
    E -- Yes --> G["InlineProxyArguments"]
    F --> H["KeepFunctionDeclaration"]
    G --> I["RemoveFunctionIfShouldDeleteTrue"]
```
*Sources: `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:37-87`, `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/binaryAndUnaryProxyFuncsObfuscated.js:1-3, 76-81`()*

---

## Argument Substitution and Inlining

When a valid `CallExpression` reference is encountered, the deobfuscator clones the proxy expression into an independent sub-AST [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:61-64](). 

It then executes an inner `Identifier` visitor (`replaceVarsInExpressionWithArguments`) that matches formal function parameters (`params`) with the actual passed arguments (`parentPath.node.arguments`), maintaining correct evaluation order [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:67-76](). Finally, `parentPath.replaceInline()` substitutes the call expression with the modified proxy expression [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:81-82]().

*Sources: `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:61-83`()*

---

## Input and Output Fixtures

The behavior of this deobfuscator is validated against specialized fixtures containing binary, unary, and complex multi-operator expressions, alongside integrity checks.

| Fixture File | Role / Description |
| :--- | :--- |
| `binaryAndUnaryProxyFuncsObfuscated.js` | Input sample containing proxy functions for arithmetic, bitwise operations, unary negation/plus, and the `CantBeRemoved` integrity check fixture [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/binaryAndUnaryProxyFuncsObfuscated.js:1-84]() |
| `output.js` | Expected output after visitor execution, showing inlined operations and preserved integrity-check declarations [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/output.js:1-25]() |

*Sources: `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/binaryAndUnaryProxyFuncsObfuscated.js:1-84`, `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/output.js:1-25`()*

---

## Related Variants & Child Pages

For more advanced or alternative implementations of proxy function removal, refer to the child documentation pages:
- **[VM-Evaluation-Based Variant](#2.1.1)**: Details how `deobfuscator_vm.js` leverages virtual machine evaluation to resolve proxy functions that cannot be reduced via static AST analysis alone.
- **[Legacy [OLD, Simple Case Only] Implementation](#2.1.2)**: Documents the earlier, restricted implementation and why it was superseded by the current visitor framework.

---

# Page: VM-Evaluation-Based Variant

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

# Page: Legacy [OLD, Simple Case Only] Implementation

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

# Page: Variable Assignment Proxy Functions

# Variable Assignment Proxy Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/binaryAndUnaryProxyFuncsObfuscated.js](Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/binaryAndUnaryProxyFuncsObfuscated.js)
- [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js](Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js)
- [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/output.js](Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/output.js)
- [Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/binaryAndUnaryProxyFuncsObfuscated.js](Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/binaryAndUnaryProxyFuncsObfuscated.js)
- [Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/deobfuscator.js](Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/deobfuscator.js)
- [Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/output.js](Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/output.js)

</details>



## Purpose and Scope

Variable assignment proxy functions are an obfuscation pattern where multi-variable updates or initializations are wrapped inside a helper function. Instead of assigning values directly at the usage site, the obfuscator routes assignments through proxy functions (e.g., `assignmentProxyNoParam` or `assignmentProxyWithParam`). 

The deobfuscation material provided in the repository targets this pattern via Babel-based AST transformation visitors. Specifically, it identifies `FunctionDeclaration` nodes containing exclusively assignment expressions, determines whether function parameters are referenced in the body, and inlines the assignments directly into the caller context (`parentPath`), subsequently removing the proxy function declaration.

Sources:
- `Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:1-110`
- `Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/deobfuscator.js:1-63`

---

## AST Analysis and Validation Pipeline

The deobfuscation script parses the target source code using `@babel/parser` and initiates a traversal using `@babel/traverse` with the `simplifyAssignmentProxyFunctions` visitor object [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:18-113]().

### Visitor Structure (`simplifyAssignmentProxyFunctions`)
For every `FunctionDeclaration` encountered during AST traversal, the visitor executes the following validation checks:
1. **Binding & Reference Check**: Retrieves binding details via `scope.getBinding(node.id.name)`. If the function is unreferenced, it is pruned as dead code (`path.remove()`) [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:29-34]().
2. **Body Structure Validation**: Iterates through all statements in the function body (`bodyPath.get("body")`) to verify that *every* inner statement is an `ExpressionStatement` whose expression is an `AssignmentExpression` [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:37-45](). If any non-assignment statement is found, the visitor aborts processing for that function.

```mermaid
graph TD
  Start["FunctionDeclaration"] --> CheckRef["scope.getBinding(node.id.name)"]
  CheckRef --> IsRef{"Referenced?"}
  IsRef -->|No| RemoveFunc["path.remove()"]
  IsRef -->|Yes| CheckBody["Iterate bodyPath.get(body)"]
  CheckBody --> AllAssign{"All statements are ExpressionStatement & AssignmentExpression?"}
  AllAssign -->|No| Abort["Return / Skip"]
  AllAssign -->|Yes| EvalParams["Evaluate paramsReferenced"]
```

Sources:
- `Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:23-45`
- `Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/deobfuscator.js:23-45`

---

## The `paramsReferenced` Decision & Variants

Depending on whether the proxy function parameters are utilized within the body assignments, the deobfuscator dispatches one of two inlining strategies.

### 1. Without Referenced Parameters Variant
In simpler obfuscation instances, parameters are either omitted or declared but ignored inside the proxy body (e.g., setting global state variables `a`, `b`, `c`, `d` to hardcoded literals) [Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/binaryAndUnaryProxyFuncsObfuscated.js:1-7]().

* **Implementation Detail**: The visitor checks if any parameter has a binding inside the body scope (`bodyPath.scope.getBinding(param.name)`) [Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/deobfuscator.js:48-52](). If parameters are referenced when they shouldn't be for this variant, processing aborts. Otherwise, for each reference path whose parent is a `CallExpression`, the call is replaced with the raw body statements via `parentPath.replaceWithMultiple(bodyPath.node.body)` [Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/deobfuscator.js:55-60]().

### 2. With Referenced Parameters Variant
When proxy functions accept parameters that actively influence the assigned values (e.g., `assignmentProxyWithParam(z)` computing `a = 14 + z`), a direct copy of the body statements is insufficient because parameter references must be substituted with the exact arguments passed at each call site [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/binaryAndUnaryProxyFuncsObfuscated.js:2-7]().

* **Implementation Detail**: 
  1. `paramsReferenced` is set to `true` if parameter bindings exist within the body scope [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:49-54]().
  2. For each `referencePath`, if the parent is not a `CallExpression`, `shouldDelete` is toggled to `false` [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:59-64]().
  3. The body is cloned using `parser.parse(generate(bodyPath.node).code)` [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:69-71]().
  4. An inner visitor (`replaceVarsInExpressionWithArguments`) traverses the cloned AST, matching `Identifier` nodes against parameter names and replacing them with `parentPath.node.arguments[i]` [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:74-89]().
  5. The `CallExpression` `parentPath` is replaced with the modified statements using `parentPath.replaceWithMultiple(...)` [Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:91-93]().

```mermaid
graph TD
  ParamsEval["Evaluate paramsReferenced"] --> Check{Params Referenced?}
  Check -->|No| NoParamPath["parentPath.replaceWithMultiple(bodyPath.node.body)"]
  Check -->|Yes| CloneBody["Clone body AST via parser.parse & generate"]
  CloneBody --> Visitor["Run replaceVarsInExpressionWithArguments visitor"]
  Visitor --> MatchIdent["Match Identifier with params[i].name"]
  MatchIdent --> ReplaceArg["_path.replaceWith(parentPath.node.arguments[i])"]
  ReplaceArg --> ReplaceMulti["parentPath.replaceWithMultiple(clonedBody)"]
```

Sources:
- `Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:47-105`
- `Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/deobfuscator.js:47-61`

---

## Data Flow and Transformation Architecture

The overall data flow from obfuscated source input to deobfuscated output via Babel AST manipulation is illustrated below.

```mermaid
graph TD
  SourceFile["binaryAndUnaryProxyFuncsObfuscated.js"] --> Parser["parser.parse(source)"]
  Parser --> AST["AST Representation"]
  AST --> Traverse["traverse(ast, simplifyAssignmentProxyFunctions)"]
  Traverse --> FuncDecl["FunctionDeclaration Visitors"]
  FuncDecl --> ScopeCheck["scope.getBinding(node.id.name)"]
  ScopeCheck --> Inliner["parentPath.replaceWithMultiple()"]
  Inliner --> Gen["generate(ast)"]
  Gen --> Beautify["beautify(deobfCode)"]
  Beautify --> OutputFile["output.js"]
```

Sources:
- `Proxy Functions/Variable Assignment Proxy Functions/With Referenced Parameters/deobfuscator.js:18-123`
- `Proxy Functions/Variable Assignment Proxy Functions/Without Referenced Parameters/deobfuscator.js:18-76`

---

# Page: Literal-Argument Proxy Call Simplification

# Literal-Argument Proxy Call Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Proxy Functions/Literal Arguments/deobfuscator.js](Proxy Functions/Literal Arguments/deobfuscator.js)
- [Proxy Functions/Literal Arguments/output.js](Proxy Functions/Literal Arguments/output.js)
- [Proxy Functions/Literal Arguments/proxyFuncsObfuscated.js](Proxy Functions/Literal Arguments/proxyFuncsObfuscated.js)

</details>



## Purpose and Scope
This section covers the technical implementation of literal-argument proxy call simplification as demonstrated in `Proxy Functions/Literal Arguments/deobfuscator.js`. The purpose of this script is to target proxy functions whose call sites pass literal values or evaluable binary expressions, evaluate those expressions, resolve the callee function binding via Babel scope analysis, substitute the parameters with the provided arguments, and inline the proxy return expression directly into the call site.

Sources: `[Proxy Functions/Literal Arguments/deobfuscator.js:1-139]()`

---

## Implementation Architecture

The core of the deobfuscation script relies on a Babel traversal visitor named `simplifyProxyCalls` that inspects `CallExpression` nodes [Proxy Functions/Literal Arguments/deobfuscator.js:25-108](). 

### Argument Evaluation and Validation
When visiting a `CallExpression` where the callee is an identifier [Proxy Functions/Literal Arguments/deobfuscator.js:30](), the visitor loops through all arguments (`args`) [Proxy Functions/Literal Arguments/deobfuscator.js:37-39](). 
- If an argument is a `BinaryExpression`, it attempts constant evaluation using `.evaluate()` [Proxy Functions/Literal Arguments/deobfuscator.js:40-41](). If successful and confident, the binary expression is replaced with its resulting primitive value node via `t.valueToNode(value)` [Proxy Functions/Literal Arguments/deobfuscator.js:42-43]().
- If the argument is neither a `Literal`, a `UnaryExpression`, nor an successfully evaluated binary expression, the traversal aborts for this node [Proxy Functions/Literal Arguments/deobfuscator.js:44-45]().

### Binding Resolution
Once arguments are normalized, the visitor climbs the AST to find the nearest scopable parent and uses Babel's scope API to retrieve the binding for the callee identifier (`node.callee.name`) [Proxy Functions/Literal Arguments/deobfuscator.js:47-51](). 
- It checks whether the binding is constant (`constant`) and has an initialization path (`initPath`) [Proxy Functions/Literal Arguments/deobfuscator.js:54-56]().
- It supports both `FunctionDeclaration` and `VariableDeclarator` initializations to extract the function body and parameters (`params`, `body`) [Proxy Functions/Literal Arguments/deobfuscator.js:60-69]().

### Parameter Substitution and Inlining
The proxy function must consist of a single `ReturnStatement` [Proxy Functions/Literal Arguments/deobfuscator.js:70-72](). A copy of the return argument's AST is generated and parsed [Proxy Functions/Literal Arguments/deobfuscator.js:76-78](), and a nested visitor (`replaceVarsInExpressionWithArguments`) iterates over all `Identifier` nodes [Proxy Functions/Literal Arguments/deobfuscator.js:82-93](). Any identifier matching a parameter name is replaced with the corresponding literal argument node [Proxy Functions/Literal Arguments/deobfuscator.js:85-89](). Finally, `path.replaceWithMultiple()` replaces the original `CallExpression` with the unpacked expression body, followed by a scope crawl [Proxy Functions/Literal Arguments/deobfuscator.js:101-103]().

Sources: `[Proxy Functions/Literal Arguments/deobfuscator.js:25-108]()`

---

## Data Flow & Transformation Pipeline

The following diagram illustrates how source code flows through the parser, the `simplifyProxyCalls` visitor, and the generation phase within `deobfuscator.js`.

```mermaid
graph TD
  InputCode["proxyFuncsObfuscated.js"] --> Parser["parser.parse()"]
  Parser --> AstTree["AST Root Node"]
  AstTree --> Visitor["simplifyProxyCalls (CallExpression)"]
  
  subgraph VisitorExecution ["Visitor Processing"]
    Visitor --> EvalArgs["Evaluate Binary Arguments (.evaluate())"]
    EvalArgs --> ResolveBinding["parentPath.scope.getBinding()"]
    ResolveBinding --> CheckBody["Verify Single ReturnStatement"]
    CheckBody --> SubParams["replaceVarsInExpressionWithArguments Visitor"]
  end
  
  Visitor --> Replacer["path.replaceWithMultiple()"]
  Replacer --> Crawl["scope.crawl()"]
  Crawl --> Generator["generate() & js-beautify"]
  Generator --> OutputFile["output.js"]

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[Proxy Functions/Literal Arguments/deobfuscator.js:20-136]()`

---

## Parameter Substitution Mapping

This diagram maps the natural-language concepts of argument passing and substitution to the specific code entities and visitors inside `deobfuscator.js`.

```mermaid
graph TD
  CallExpr["CallExpression Node (w(1, 4, 3, 2))"] --> ArgList["args Array Collection"]
  
  subgraph SubstitutionScope ["Parameter Substitution Scope"]
    ArgList --> ValueCheck["t.isBinaryExpression() / evaluate()"]
    FuncBody["FunctionBody (returnExpression)"] --> InnerVisitor["Identifier(_path) Visitor"]
    InnerVisitor --> ParamMatch["Compare _path.node.name with params[i].name"]
    ParamMatch --> ReplaceOp["_path.replaceWith(args[i].node)"]
  end

  ValueCheck --> SubstitutionScope
  SubstitutionScope --> FinalAst["Parsed & Substituted Program Body"]

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[Proxy Functions/Literal Arguments/deobfuscator.js:37-99]()`

---

## Fixture Transformation Analysis

### Obfuscated Input
The obfuscated fixture defines a chain of proxy functions where calls pass literal values and binary expressions [Proxy Functions/Literal Arguments/proxyFuncsObfuscated.js:1-18]().
- Target invocation: `w(1, 4, 3, 2)` [Proxy Functions/Literal Arguments/proxyFuncsObfuscated.js:17]()
- Functions `w`, `x`, `y`, and `z` act as nested proxies forwarding arguments with arithmetic offsets.

### Deobfuscated Output
After running `deobfuscator.js`, the proxy invocations that can be fully evaluated or unrolled are simplified, leaving the evaluated constant result at the top level while preserving unresolvable function declarations [Proxy Functions/Literal Arguments/output.js:1-17]().

Sources: 
`[Proxy Functions/Literal Arguments/proxyFuncsObfuscated.js:1-18]`, 
`[Proxy Functions/Literal Arguments/output.js:1-17]()`

---

# Page: Expression Simplification Techniques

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

# Page: Constant Folding

# Constant Folding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Constant Folding/A More Complicated Case/deobfuscator.js](Constant Folding/A More Complicated Case/deobfuscator.js)
- [Constant Folding/A More Complicated Case/output.js](Constant Folding/A More Complicated Case/output.js)
- [Constant Folding/A More Complicated Case/splitStringsObfuscated.js](Constant Folding/A More Complicated Case/splitStringsObfuscated.js)
- [Constant Folding/Basic Example/deobfuscator.js](Constant Folding/Basic Example/deobfuscator.js)
- [Constant Folding/Basic Example/output.js](Constant Folding/Basic Example/output.js)
- [Constant Folding/Basic Example/splitConstantsObfuscated.js](Constant Folding/Basic Example/splitConstantsObfuscated.js)

</details>



## Purpose and Scope

Constant folding simplifies arithmetic, logical, and string concatenation expressions that consist entirely of static values or predictable sub-expressions at compile time. Within this repository, constant folding techniques range from basic built-in evaluation using Babel's path evaluation engine to custom AST transformations capable of handling fragmented string concatenations where identifiers are interspersed. 

For advanced, heavily-encoded expression folding such as JSFuck, see [JSFuck Deobfuscation](#3.1.1).

Sources: 
- `Constant Folding/Basic Example/deobfuscator.js`
- `Constant Folding/A More Complicated Case/deobfuscator.js`

---

## Basic Constant and String Folding

Basic constant folding targets `BinaryExpression` nodes where operands can be safely evaluated to a static primitive. By invoking `path.evaluate()` on a binary expression node, Babel attempts to compute the runtime value statically. If successful, `t.valueToNode(value)` converts the resulting scalar value back into an AST literal node, which replaces the original binary expression via `path.replaceWith(actualVal)`.

```mermaid
graph TD
    sub5[""BinaryExpression Node""] --> sub6[""path.evaluate()""]
    sub6 --> sub7{""confident?"}
    sub7 -->|Yes| sub8[""t.valueToNode(value)""]
    sub7 -->|No| sub9[""Skip Node""]
    sub8 --> sub10[""path.replaceWith(actualVal)""]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Basic Constant Folding Pipeline mapping evaluation paths to Babel traversal methods.*

Sources: 
- `Constant Folding/Basic Example/deobfuscator.js:23-31`

---

## Complex Right-Edge Concatenation Handling

When obfuscators split string literals across complex AST structures containing both literals and variable identifiers (such as `this.name`), standard `path.evaluate()` fails due to non-constant references. To resolve this, a specialized visitor checks if the `BinaryExpression` has a literal on the right and another binary expression on the left. It targets the right-most edge of the left-side expression, concatenates its value with the current right-side literal, and removes the redundant right node.

```mermaid
graph TD
    sub11[""foldConstantsVisitor""] --> sub12[""BinaryExpression Path""]
    sub12 --> sub13[""CheckLiteralTypes""]
    sub13 --> sub14[""EvaluateRightMostEdge""]
    sub14 --> sub15[""left.get(right).replaceWith(concatResult)""]
    sub15 --> sub16[""right.remove()""]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Complex String Concatenation mapping string fragmentation logic to AST modification calls.*

Sources: 
- `Constant Folding/A More Complicated Case/deobfuscator.js:23-60`

---

## Child Pages

For details on parsing and evaluating heavily encoded non-alphanumeric code structures, refer to the child page:
- [JSFuck Deobfuscation](#3.1.1)

Sources: 
- `Constant Folding/A More Complicated Case/deobfuscator.js`

---

# Page: JSFuck Deobfuscation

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

# Page: Constant Substitution

# Constant Substitution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Constant Substitution/constantReferencesObfuscated.js](Constant Substitution/constantReferencesObfuscated.js)
- [Constant Substitution/deobfuscator.js](Constant Substitution/deobfuscator.js)
- [Constant Substitution/original.js](Constant Substitution/original.js)
- [Constant Substitution/output.js](Constant Substitution/output.js)

</details>



## Purpose and Scope
This section details the AST-based technique for reversing variable constant extraction obfuscation. When source code is obfuscated to hide literal values (such as strings, numbers, or booleans), literals are frequently extracted into top-level or block-scoped variable declarations with randomized identifiers. These variables are then referenced throughout the codebase. The `replaceRefsToConstants` visitor automates locating these literal-initialized constant bindings, replacing every reference point with the original literal value, and removing the now-redundant variable declarations.

Sources: [`Constant Substitution/deobfuscator.js:18-39`]()

---

## Implementation of `replaceRefsToConstants`

The core logic for constant substitution is implemented inside the `deobfuscate` function within `deobfuscator.js`. It defines a Babel visitor targeting `VariableDeclarator` nodes [`Constant Substitution/deobfuscator.js:24-39`]().

```mermaid
---
title: "Binding Analysis and Replacement Flow"
---
graph TD
    VariableDeclarator["VariableDeclarator(path)"] --> CheckLiteral["t.isLiteral(init)"]
    CheckLiteral --> GetBinding["path.scope.getBinding(id.name)"]
    GetBinding --> CheckConstant["constant === true"]
    CheckConstant --> LoopRefs["referencePaths.forEach"]
    LoopRefs --> Replace["referencedPath.replaceWith(init)"]
    Replace --> Remove["path.remove()"]
```

Sources: [`Constant Substitution/deobfuscator.js:24-39`]()

### Step-by-Step Visitor Mechanics
1. **Node Extraction**: The visitor intercepts each `VariableDeclarator` node, destructuring its identifier (`id`) and initialization expression (`init`) [`Constant Substitution/deobfuscator.js:25-26`]().
2. **Literal Validation**: It checks whether `init` is a literal node using `t.isLiteral(init)`. If the variable is initialized to a non-literal expression (e.g., a function call or binary expression), execution aborts [`Constant Substitution/deobfuscator.js:28`]().
3. **Scope and Binding Inspection**: It queries the lexical scope using `path.scope.getBinding(id.name)` to retrieve the binding metadata, explicitly verifying that the variable is marked as `constant` [`Constant Substitution/deobfuscator.js:29-31`]().
4. **Reference Substitution**: It loops through all items in `referencePaths`, invoking `referencedPath.replaceWith(init)` to substitute each identifier reference back with the literal node [`Constant Substitution/deobfuscator.js:33-35`]().
5. **Declarator Pruning**: Finally, it invokes `path.remove()` to prune the `VariableDeclarator` from the AST [`Constant Substitution/deobfuscator.js:37`]().

Sources: [`Constant Substitution/deobfuscator.js:24-39`]()

---

## Data Flow and Transformation Pipeline

The execution pipeline reads the obfuscated source file, parses it into an Abstract Syntax Tree (AST), traverses the tree with the `replaceRefsToConstants` visitor, generates updated JavaScript code, beautifies it, and writes the output file [`Constant Substitution/deobfuscator.js:18-66`]().

```mermaid
---
title: "Deobfuscation Pipeline Execution Flow"
---
graph TD
    ReadSource["readFileSync(constantReferencesObfuscated.js)"] --> ParseAST["parser.parse(source)"]
    ParseAST --> RunVisitor["traverse(ast, replaceRefsToConstants)"]
    RunVisitor --> GenCode["generate(ast)"]
    GenCode --> BeautifyCode["beautify(deobfCode)"]
    BeautifyCode --> WriteOutput["writeCodeToFile(output.js)"]
```

Sources: [`Constant Substitution/deobfuscator.js:18-66`]()

---

## Fixture Analysis

To observe the effect of the constant substitution visitor, compare the obfuscated fixture [`Constant Substitution/constantReferencesObfuscated.js:1-72`]() with the deobfuscated output [`Constant Substitution/output.js:1-30`]().

| State | File Path | Characteristics |
| :--- | :--- | :--- |
| **Original** | `Constant Substitution/original.js` | Clean code with inline literals and simple variables [`Constant Substitution/original.js:1-37`]() |
| **Obfuscated** | `Constant Substitution/constantReferencesObfuscated.js` | Literal values extracted into randomized `const` / `let` declarations [`Constant Substitution/constantReferencesObfuscated.js:6-41`]() referenced throughout [`Constant Substitution/constantReferencesObfuscated.js:44-61`]() |
| **Output** | `Constant Substitution/output.js` | Constants removed, literals successfully inlined back into usage sites [`Constant Substitution/output.js:1-30`]() |

Sources: [`Constant Substitution/original.js:1-37`][], [`Constant Substitution/constantReferencesObfuscated.js:1-72`][], [`Constant Substitution/output.js:1-30`]()

---

# Page: Sequence Expression Unrolling

# Sequence Expression Unrolling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js](Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js)
- [Sequence Expressions/General Sequence Expression Unroller/output.js](Sequence Expressions/General Sequence Expression Unroller/output.js)
- [Sequence Expressions/General Sequence Expression Unroller/sequenceExpr.js](Sequence Expressions/General Sequence Expression Unroller/sequenceExpr.js)
- [Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js](Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js)
- [Sequence Expressions/Sequence Expressions in Return Statements/output.js](Sequence Expressions/Sequence Expressions in Return Statements/output.js)
- [Sequence Expressions/Sequence Expressions in Return Statements/sequenceExprInReturn.js](Sequence Expressions/Sequence Expressions in Return Statements/sequenceExprInReturn.js)

</details>



## Purpose and Scope

Sequence expressions (comma-operator expressions) are commonly used in JavaScript obfuscation to pack multiple side-effects, variable assignments, and evaluations into a single expression statement or declaration. This section details two AST-based unrolling strategies implemented with `@babel/traverse`: a general sequence expression unroller that handles parent contexts to unpack expressions correctly, and a specialized return-statement unroller that transforms comma-separated return arguments into sequential statements followed by a clean return.

Sources:
- `Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:1-95`
- `Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js:1-70`

---

## General Sequence Expression Unroller

The general sequence expression unroller targets `SequenceExpression` nodes across various parent contexts. Depending on where the sequence expression resides (e.g., inside a `VariableDeclarator`, `IfStatement`, or `AssignmentExpression`), the transformation requires different AST insertion strategies.

In `Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js`, the visitor `unrollSequenceExpressions` intercepts `SequenceExpression` nodes [Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:26-27] and inspects their parent node type [Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:29-30].

```javascript
const unrollSequenceExpressions = {
  SequenceExpression(path) {
    let replaceOneLevelAboveParent = false;
    const parentPath = path.parentPath;
    const { node } = parentPath;
    const { expressions } = path.node;
    ...
```
[Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:26-31]

### Parent-Context Analysis and Insertion Strategy

When a sequence expression is nested within a `VariableDeclarator` (such as `var x = (expr1, expr2, val);`), inserting statements directly before `parentPath` would place them inside the declarator rather than before the `VariableDeclaration`. To solve this, `replaceOneLevelAboveParent` is set to `true` [Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:33-35], causing insertions to occur one level higher using `parentPath.parentPath.insertBefore(expression)` [Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:46].

For statement-level contexts like `IfStatement`, `ReturnStatement`, or `AssignmentExpression`, intermediate expressions are inserted before the parent statement, while the final expression replaces the sequence node entirely via `path.replaceWithMultiple(expression)` [Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:37-51]. Certain contexts where comma expressions are syntactically required or act atomically (such as `ConditionalExpression`, `LogicalExpression`, `For`, `While`, `CallExpression`, `ArrayExpression`) are explicitly ignored [Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:52-60].

### Architecture Bridge: General Unroller

```mermaid
graph TD
    A["Natural Language Space: General Unroller Pipeline"] --> B["Code Entity Space: deobfuscate()"]
    B --> C["Code Entity Space: parser.parse()"]
    C --> D["Code Entity Space: traverse(ast, unrollSequenceExpressions)"]
    D --> E["Code Entity Space: SequenceExpression(path)"]
    E --> F["Code Entity Space: parentPath check"]
    F --> G["Code Entity Space: insertBefore() or replaceWithMultiple()"]
    G --> H["Code Entity Space: generate() and beautify()"]
```
Sources:
- `Sequence Expressions/General Sequence Expression Unroller/deobfuscator.js:18-78`

---

## Specialized Return-Statement Unroller

When sequence expressions appear within a `ReturnStatement` argument (e.g., `return (x = {}, x.a = "123", x.a + x.b);`), the general unroller can be complemented or replaced by a dedicated visitor. 

In `Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js`, the `replaceSequenceInReturn` visitor targets `ReturnStatement` nodes [Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js:24-25].

```javascript
const replaceSequenceInReturn = {
  ReturnStatement(path) {
    const { node } = path;

    if (t.isSequenceExpression(node.argument)) {
      const expressionArr = [];
      const { expressions } = node.argument;
      expressions.forEach((node, indx) => {
        if (indx !== expressions.length - 1) {
          expressionArr.push(node);
        } else {
          expressionArr.push(t.returnStatement(node));
        }
      });
      path.replaceWithMultiple(expressionArr);
    }
  },
};
```
[Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js:24-40]

### Mechanism of Return Unrolling

1. **Argument Validation**: The visitor checks whether `node.argument` is an instance of `SequenceExpression` using `t.isSequenceExpression(node.argument)` [Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js:28].
2. **Iteration & Transformation**: It loops through the `expressions` array [Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js:31]. All expressions except the last one are pushed as raw expression statements into `expressionArr` [Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js:31-34].
3. **Final Return Construction**: The final expression (which provides the return value) is wrapped in a `t.returnStatement(node)` [Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js:35].
4. **Replacement**: `path.replaceWithMultiple(expressionArr)` substitutes the single compressed return statement with the unrolled statement sequence [Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js:38].

### Architecture Bridge: Return-Statement Unroller

```mermaid
graph TD
    A["Natural Language Space: Return Sequence Unroller"] --> B["Code Entity Space: deobfuscate()"]
    B --> C["Code Entity Space: traverse(ast, replaceSequenceInReturn)"]
    C --> D["Code Entity Space: ReturnStatement(path)"]
    D --> E["Code Entity Space: t.isSequenceExpression(node.argument)"]
    E --> F["Code Entity Space: t.returnStatement(node)"]
    F --> G["Code Entity Space: path.replaceWithMultiple(expressionArr)"]
```
Sources:
- `Sequence Expressions/Sequence Expressions in Return Statements/deobfuscator.js:18-44`

---

# Page: Dead Code Removal

# Dead Code Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js](Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js)
- [Dead Code Removal/Removing Unreferenced Variables/output.js](Dead Code Removal/Removing Unreferenced Variables/output.js)
- [Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js](Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js)

</details>



## Purpose and Scope
This section covers techniques for eliminating dead, unreachable, or unreferenced code from JavaScript Abstract Syntax Trees (ASTs). Obfuscators frequently inject decoy variables, unreachable conditional blocks, empty statements, and constant expressions that never execute. Removing these artifacts reduces script size and simplifies downstream deobfuscation passes. 

The demos in this category utilize Babel's traversal and scope analysis APIs to identify safe-to-remove nodes without altering program semantics. For detailed implementations, refer to the child pages linked below.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DeadCodeElimination"] --> B["UnreferencedVariables"]
        A --> C["EmptyConstructs"]
        A --> D["UnreachableBranches"]
    end
    subgraph "CodeEntitySpace"
        B --> E["removedUnusedVariablesVisitor"]
        C --> F["EmptyStatement"]
        D --> G["evaluate()"]
    end
```
**Sources:**
- `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-37]()`

---

## 4.1 Removing Unreferenced Variables and Functions

Unreferenced variable declarations, function declarations, and uncalled expressions clutter the AST. The deobfuscator inspects each variable declarator and function declaration node, querying Babel's scope engine to check if the binding is referenced anywhere else in its scope. If a binding is marked as constant (`constant: true`) but has zero references (`referenced: false`), the node is pruned from the tree using `path.remove()`.

For detailed implementation, visitor structures, and before/after fixtures, see [Removing Unreferenced Variables and Functions](#4.1).

**Sources:**
- `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-34]()`

---

## 4.2 Empty Statements and Empty If/Else Branches

Obfuscation scripts often leave behind artifacts such as stray semicolons resulting in `EmptyStatement` nodes, or conditional blocks where the consequent or alternate branches have been emptied. These constructs carry no runtime behavior and serve only to inflate the AST. Pass visitors target these redundant syntactic constructs for structural cleanup.

For detailed visitor logic, node patterns, and before/after fixtures, see [Empty Statements and Empty If/Else Branches](#4.2).

**Sources:**
- `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-47]()`

---

## 4.3 If Statement & Logical Expression Simplification

Conditional blocks controlled by static, hardcoded boolean tests (e.g., `if (false)` or `if (true)`) create permanently unreachable execution paths. Similarly, logical expressions involving short-circuiting (`&&`, `||`) with constant operands can be evaluated statically. This sub-topic explores evaluating condition tests at deobfuscation time, unwrapping always-true branches, and discarding dead alternate branches.

For detailed evaluation strategies and transformation rules, see [If Statement & Logical Expression Simplification](#4.3).

**Sources:**
- `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:20-37]()`

---

```mermaid
graph TD
    subgraph "PipelineWorkflow"
        P1["Parser.parse"] --> P2["traverse(removedUnusedVariablesVisitor)"]
        P2 --> P3["scope.getBinding"]
        P3 --> P4["path.remove"]
        P4 --> P5["generate & beautify"]
    end
```
**Sources:**
- `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:20-47]()`

---

# Page: Removing Unreferenced Variables and Functions

# Removing Unreferenced Variables and Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js](Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js)
- [Dead Code Removal/Removing Unreferenced Variables/output.js](Dead Code Removal/Removing Unreferenced Variables/output.js)
- [Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js](Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js)

</details>



## Purpose and Scope
This section details the implementation of dead code elimination through the `removedUnusedVariablesVisitor` located in `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js]`. The primary goal is to analyze AST scopes using Babel's binding mechanism to identify and prune variable declarators and function declarations that are declared but never referenced throughout the script execution.

---

## Pipeline & Data Flow
The deobfuscation script loads an obfuscated file containing unreferenced variables and functions (`[Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js]()`), parses it into an Abstract Syntax Tree (AST), traverses the nodes to prune dead code, and writes clean code to `[Dead Code Removal/Removing Unreferenced Variables/output.js]()`.

```mermaid
graph TD
    Input["unreferencedVariablesObfuscated.js"] -->|parser.parse| AST["BabelAST"]
    AST -->|traverse| Visitor["removedUnusedVariablesVisitor"]
    Visitor -->|scope.getBinding| Scope["ScopeBindings"]
    Scope -->|constant && !referenced| Prune["path.remove()"]
    Prune -->|generate & beautify| Output["output.js"]
```
*Sources: [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:20-47]()*, *[Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js:1-44]()*

---

## Visitor Implementation and Scope Binding Analysis
The core logic resides in `removedUnusedVariablesVisitor`, which intercepts both `VariableDeclarator` and `FunctionDeclaration` node types `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-34]()`.

For each matching node, the visitor queries the current lexical scope using `scope.getBinding(node.id.name)` to retrieve binding metadata `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:27-28]()`. It specifically inspects two properties:
1. `constant`: A boolean flag indicating whether the binding's value is constant or reassigned.
2. `referenced`: A boolean flag indicating whether the binding has any active references in its scope or child scopes.

If a binding is evaluated as `constant` and `!referenced`, `path.remove()` is executed to excise the node from the AST `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:29-32]`.

```mermaid
graph TD
    NodeMatch["VariableDeclarator | FunctionDeclaration"] --> GetBinding["scope.getBinding(node.id.name)"]
    GetBinding --> CheckFlags{"constant && !referenced?"}
    CheckFlags -->|Yes| RemovePath["path.remove()"]
    CheckFlags -->|No| KeepNode["Preserve Node in AST"]
```
*Sources: [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-34]()*

---

## Input and Output Comparison
In `[Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js]()`, multiple unreferenced variables (such as `var a = 3;`, `var b;`, and function `useless1`) are introduced alongside actively referenced variables (such as `u`, `i`, and `sayHello`) `[Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js:6-42]()`. 

After traversal and pruning by `removedUnusedVariablesVisitor`, the resulting file `[Dead Code Removal/Removing Unreferenced Variables/output.js]()` retains only the necessary declarations required for script execution:

```javascript
const u = "My favourite";
let dgajd = "is";
var i = "Hello";
var fg = "steak";
var lmaod = "!";
const el = "food";

const sayHello = function() {
  console.log(i + lmaod, u, el, dgajd, fg + lmaod);
};

sayHello();
```
*Sources: [Dead Code Removal/Removing Unreferenced Variables/output.js:1-12]()*, *[Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js:1-44]()*

---

# Page: Empty Statements and Empty If/Else Branches

# Empty Statements and Empty If/Else Branches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js](Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js)
- [Dead Code Removal/Empty If&Else Statement Branches/emptyIfElseBranches.js](Dead Code Removal/Empty If&Else Statement Branches/emptyIfElseBranches.js)
- [Dead Code Removal/Empty If&Else Statement Branches/output.js](Dead Code Removal/Empty If&Else Statement Branches/output.js)
- [Dead Code Removal/Removing Empty Statements/deobfuscator.js](Dead Code Removal/Removing Empty Statements/deobfuscator.js)
- [Dead Code Removal/Removing Empty Statements/emptyStatementSrc.js](Dead Code Removal/Removing Empty Statements/emptyStatementSrc.js)
- [Dead Code Removal/Removing Empty Statements/output.js](Dead Code Removal/Removing Empty Statements/output.js)

</details>



## Purpose and Scope
This section covers techniques for removing redundant `EmptyStatement` nodes (extra semicolons) and pruning empty `IfStatement` consequent/alternate branches from the Abstract Syntax Tree (AST). Obfuscators frequently inject arbitrary semicolons and empty conditional blocks to inflate file size and impede manual analysis. The pipeline utilizes `@babel/parser` [Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js:6-6] to build the AST, custom visitors to evaluate and mutate nodes, and `@babel/generator` [Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js:9-9] combined with `js-beautify` [Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js:10-10] to output clean code.

Sources:
- `Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js:6-11`
- `Dead Code Removal/Removing Empty Statements/deobfuscator.js:6-11`

---

## Removing Empty Statements
In obfuscated scripts, sequences of semicolons translate to `EmptyStatement` nodes in the Babel AST. The deobfuscator uses a straightforward visitor pattern to locate and purge these nodes without affecting surrounding syntax.

```mermaid
graph TD
    A["parser.parse(source)"] --> B["traverse(ast, deleteEmptyStatementsVisitor)"]
    B --> C["EmptyStatement(path)"]
    C --> D["path.remove()"]
    D --> E["generate(ast)"]
    E --> F["beautify(deobfCode)"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Data flow for empty statement removal visiting `EmptyStatement` nodes in `deobfuscator.js`.*

Sources:
- `Dead Code Removal/Removing Empty Statements/deobfuscator.js:18-30`

The implementation defines `deleteEmptyStatementsVisitor`, which matches any `EmptyStatement` node and calls `path.remove()` [Dead Code Removal/Removing Empty Statements/deobfuscator.js:23-27]. 

```javascript
  const deleteEmptyStatementsVisitor = {
    EmptyStatement(path) {
      path.remove();
    },
  };
```
*(Reference: [Dead Code Removal/Removing Empty Statements/deobfuscator.js:23-27]())*

Sources:
- `Dead Code Removal/Removing Empty Statements/deobfuscator.js:23-27`

---

## Pruning Empty If/Else Branches
Conditional branches containing only empty statements, empty blocks, or nested empty constructs are dead code. The deobfuscator implements a recursive helper `shouldRemove(node)` alongside an `IfStatement` exit visitor and a block cleanup visitor [Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js:23-53].

```mermaid
graph TD
    A["IfStatement.exit(path)"] --> B["shouldRemove(alternate)"]
    B -->|True| C["delete path.node.alternate"]
    A --> D["shouldRemove(consequent)"]
    D -->|True & Alternate != null| E["Invert Test & Replace Alternate"]
    D -->|True & Alternate == null| F["path.remove()"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Control flow for `removeDeadIfBranch` handling `IfStatement` nodes inside `deobfuscator.js`.*

Sources:
- `Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js:23-48`

### Key Functions and AST Mutation Logic
1. **`shouldRemove(node)`**: Recursively determines whether a block or statement evaluates to empty structure. It inspects whether `BlockStatement` bodies are empty, consist entirely of `EmptyStatement` nodes, or recursively satisfy `shouldRemove` [Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js:54-68].
2. **`IfStatement: exit(path)`**: Analyzes the `test`, `consequent`, and `alternate` properties. If the consequent is empty but an alternate exists, the test condition is negated using `t.unaryExpression("!", test)` and replaced with the alternate branch [Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js:24-46].
3. **`removeEmptyBlockStatements`**: A secondary traversal pass that cleans up any `BlockStatement` instances left with a zero-length body (`path.node.body.length == 0`) following branch removal [Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js:49-53].

Sources:
- `Dead Code Removal/Empty If&Else Statement Branches/deobfuscator.js:23-68`

---

## Fixture Analysis

### Empty Statements Fixture
Input containing multiple extraneous semicolons:
```javascript
;;;;;;;;;;;;;;
const a = 2;;;;;;;;;
console.log("a is", a);;;;;;;;;;;;;;;
```
*(Reference: [Dead Code Removal/Removing Empty Statements/emptyStatementSrc.js:5-21]())*

Output after executing `deleteEmptyStatementsVisitor`:
```javascript
const a = 2;
console.log("a is", a, "b is", b);
```
*(Reference: [Dead Code Removal/Removing Empty Statements/output.js:1-3]())*

Sources:
- `Dead Code Removal/Removing Empty Statements/emptyStatementSrc.js:5-21`
- `Dead Code Removal/Removing Empty Statements/output.js:1-3`

### Empty If/Else Branches Fixture
Input containing nested empty conditional structures:
```javascript
function test_1() {
  if (yes4) {
    doSomething4;
    if (no17) {
    } else if (no18) {
      if (no19) {
      } else if (no20) {
      } else {
      }
    } else {
    }
  }
}
```
*(Reference: [Dead Code Removal/Empty If&Else Statement Branches/emptyIfElseBranches.js:1-13]())*

Output after prune passes and block cleanup:
```javascript
function test_1() {
  if (yes4) {
    doSomething4;
  }
}
```
*(Reference: [Dead Code Removal/Empty If&Else Statement Branches/output.js:1-5]())*

Sources:
- `Dead Code Removal/Empty If&Else Statement Branches/emptyIfElseBranches.js:1-13`
- `Dead Code Removal/Empty If&Else Statement Branches/output.js:1-5`

---

# Page: If Statement & Logical Expression Simplification

# If Statement & Logical Expression Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js](Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js)
- [Dead Code Removal/If Statement and Logical Expression Simplification/unreachableLogicalCodeObfuscated.js](Dead Code Removal/If Statement and Logical Expression Simplification/unreachableLogicalCodeObfuscated.js)

</details>



## Purpose and Scope

This page documents the technical implementation of static evaluation for conditional expressions and if statements within the dead code removal pipeline. Obfuscators frequently inject constant boolean checks (`!![]`, `40 > 80`, static comparisons) into conditional statements (`IfStatement` and `ConditionalExpression`) to create opaque predicates and unreachable code branches. The deobfuscator script in this directory evaluates these test expressions statically and replaces the control flow construct with the viable branch, entirely stripping out dead code.

Sources:
- `Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:1-74`
- `Dead Code Removal/If Statement and Logical Expression Simplification/unreachableLogicalCodeObfuscated.js:1-24`

---

## Implementation Details

The core logic resides in `simplifyIfAndLogicalVisitor`, which targets both `ConditionalExpression` (ternary operators) and `IfStatement` nodes during AST traversal (`Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:23-43`).

### Key Functions and Control Flow

1. **Test Expression Extraction**: For every matched node, the visitor isolates the test clause using `path.get("test")` (`Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:26`).
2. **Truthiness Evaluation**: It invokes `testPath.evaluateTruthy()` to determine if the expression statically resolves to `true`, `false`, or an unknown/computed value (`Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:27`).
3. **Branch Replacement (True Case)**: If `value === true`, the consequent body is evaluated. If the consequent is wrapped in a `BlockStatement`, its inner body nodes are extracted (`t.isBlockStatement(consequent)`), and `path.replaceWithMultiple(consequent)` swaps the conditional structure with the executable statements (`Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:28-32`).
4. **Branch Replacement / Removal (False Case)**: If `value === false`, the script checks if an alternate branch (`else` or ternary false expression) exists (`Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:33-34`). If present, block statements are unwrapped and replaced using `path.replaceWithMultiple(alternate)` (`Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:35-38`). If no alternate exists, the entire statement is pruned via `path.remove()` (`Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:40`).

### Architecture and Data Flow

Diagram Title: "AST Traversal and Evaluation Flow in deobfuscator.js"

```mermaid
graph TD
    Parser["parser.parse(source)"] --> Traverse["traverse(ast, simplifyIfAndLogicalVisitor)"]
    Traverse --> Match["ConditionalExpression | IfStatement Node"]
    Match --> GetTest["path.get('test')"]
    GetTest --> Eval["testPath.evaluateTruthy()"]
    Eval --> CheckVal{Value}
    CheckVal -->|true| ConsequentPath["Extract consequent body"]
    CheckVal -->|false| AlternatePath["Check alternate existence"]
    ConsequentPath --> ReplaceMultiC["path.replaceWithMultiple(consequent)"]
    AlternatePath -->|Exists| UnwrapAlt["Extract alternate body"]
    AlternatePath -->|Null| RemoveNode["path.remove()"]
    UnwrapAlt --> ReplaceMultiA["path.replaceWithMultiple(alternate)"]
```

Sources:
- `Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:18-47`

---

## Conditional Branch Resolution Logic

Diagram Title: "Control Flow Resolution Logic for IfStatement and ConditionalExpression"

```mermaid
graph TD
    Node["ConditionalExpression | IfStatement"] --> Test["testPath.evaluateTruthy()"]
    Test -->|True| IsBlockC["t.isBlockStatement(consequent)"]
    IsBlockC -->|Yes| UnwrapC["consequent = consequent.body"]
    IsBlockC -->|No| ReplaceC["path.replaceWithMultiple(consequent)"]
    UnwrapC --> ReplaceC
    Test -->|False| HasAlt["alternate != null"]
    HasAlt -->|Yes| IsBlockA["t.isBlockStatement(alternate)"]
    IsBlockA -->|Yes| UnwrapA["alternate = alternate.body"]
    IsBlockA -->|No| ReplaceA["path.replaceWithMultiple(alternate)"]
    UnwrapA --> ReplaceA
    HasAlt -->|No| Remove["path.remove()"]
```

Sources:
- `Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:23-43`

---

## Obfuscation Patterns and Fixtures

Obfuscated files use constant structural markers or static inequalities (`40 > 80`, `!![]`) to obscure control flow paths. 

For instance, input files contain nested ternaries and statements like:
- `if (!![])` evaluating directly to truthy.
- `if (40 > 80)` evaluating directly to falsy, triggering alternate branch evaluation or removal.
- Chained ternary expressions (`![] ? ... : (false) ? ... : (40 < 20) ? ...`) which are systematically simplified as the visitor walks through conditional boundaries.

Sources:
- `Dead Code Removal/If Statement and Logical Expression Simplification/unreachableLogicalCodeObfuscated.js:1-24`
- `Dead Code Removal/If Statement and Logical Expression Simplification/deobfuscator.js:23-43`

---

# Page: String Concealing & Member Access Normalization

# String Concealing & Member Access Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [String Concealing/String Array/deobfuscator.js](String Concealing/String Array/deobfuscator.js)
- [String Concealing/String Array/output.js](String Concealing/String Array/output.js)

</details>



## Purpose and Scope

String concealing and member access normalization techniques are designed by obfuscators to break up plain-text readable strings, shift string data into centralized data structures, or cloak property lookups behind computed bracket expressions. This repository provides demonstration modules showcasing how these obfuscations are implemented and how static AST analysis using Babel can reverse them. 

This parent page provides a high-level architectural overview of string-level deobfuscation and property normalization strategies. For deep implementation details, refer to the child pages:
- [String Array Deobfuscation](#5.1)
- [String Concatenation & Escape Sequences](#5.2)
- [String Encryption](#5.3)
- [Bracket Notation to Dot Notation](#5.4)

---

## 5.1 String Array Deobfuscation

Obfuscators frequently store all string literals in a centralized array (`VariableDeclaration`) and replace individual string usages with computed member expressions referencing array indices (e.g., `arr[0]`). The deobfuscator detects these arrays by inspecting variable declarations whose initializer is an `ArrayExpression` containing exclusively `StringLiteral` nodes [String Concealing/String Array/deobfuscator.js:24-43]().

```mermaid
graph TD
  A["stringArrayObfuscated.js"] -->|Parser| B["AST"]
  B --> C["deobfuscateStringArrayVisitor"]
  C -->|VariableDeclaration| D{"Is ArrayExpression?"}
  D -- Yes --> E{"All Elements StringLiterals?"}
  E -- Yes --> F["Validate constant & numeric MemberExpression references"]
  F -->|Replace| G["Inline actual string literals"]
  G --> H["output.js"]
```
*Sources: [String Concealing/String Array/deobfuscator.js:24-91]()*

Once an array is validated as constant via its scope binding (`binding.constant`), the visitor iterates through all `referencePaths`, confirming that each reference resides inside a computed `MemberExpression` with a numeric literal property index [String Concealing/String Array/deobfuscator.js:45-88](). If valid, the member expression is replaced directly with the target string element, and the original array declaration is removed [String Concealing/String Array/deobfuscator.js:87-90]().

For details, see [String Array Deobfuscation](#5.1).

*Sources: [String Concealing/String Array/deobfuscator.js:24-92]()*

---

## 5.2 String Concatenation & Escape Sequences

Codebases often fragment literal strings across multiple binary addition expressions or obscure characters using hexadecimal and unicode escape sequences. Static analysis handles these patterns by folding concatenated components and normalizing escape sequences back to standard UTF-8 representations.

```mermaid
graph TD
  A["FragmentedStringOrEscape"] -->|Visitor| B["BinaryExpressionOrLiteral"]
  B --> C["Evaluate Concatenation"]
  C --> D["NormalizedPlainString"]
```
*Sources: [String Concealing/String Array/deobfuscator.js:101-105]()*

For details, see [String Concatenation & Escape Sequences](#5.2).

*Sources: [String Concealing/String Array/deobfuscator.js:101-105]()*

---

## 5.3 String Encryption

More advanced obfuscation suites replace plain strings entirely with encrypted byte arrays or output generated by custom encryption routines (such as RC4, XOR cipher blocks, or custom shift functions). Reversing these requires isolating the encryption/decryption helper functions and programmatically executing or inlining their inverse transformations against the ciphertext.

```mermaid
graph TD
  A["EncryptedLiteral"] -->|deobber.js| B["DecryptorFunction"]
  B --> C["PlaintextStringLiteral"]
```
*Sources: [String Concealing/String Array/deobfuscator.js:19-108]()*

For details, see [String Encryption](#5.3).

*Sources: [String Concealing/String Array/deobfuscator.js:19-108]()*

---

## 5.4 Bracket Notation to Dot Notation

Obfuscators frequently normalize object property lookups into computed bracket notation (e.g., transforming `console.log("Hello")` into `console["log"]("Hello")` as seen in `output.js`) to impede static analysis and keyword searching. 

```mermaid
graph TD
  A["MemberExpression"] -->|ComputedProperty| B{"Is StringLiteral?"}
  B -- Yes --> C["Convert to Dot Notation"]
  C --> D["CleanCodeOutput"]
```
*Sources: [String Concealing/String Array/output.js:3-16]()*

Normalizing these back to standard dot notation (`console.log`) greatly improves readability for subsequent analysis passes and human code reviews.

For details, see [Bracket Notation to Dot Notation](#5.4).

*Sources: [String Concealing/String Array/output.js:1-26]()*

---

# Page: String Array Deobfuscation

# String Array Deobfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [String Concealing/String Array/deobfuscator.js](String Concealing/String Array/deobfuscator.js)
- [String Concealing/String Array/output.js](String Concealing/String Array/output.js)
- [String Concealing/String Array/stringArrayObfuscated.js](String Concealing/String Array/stringArrayObfuscated.js)

</details>



## Purpose and Scope

String array obfuscation replaces literal strings throughout a script with indexed lookups from a centralized array (often given randomized hexadecimal names like `_0xcd45`). This technique hides string semantics and increases the cognitive load of static analysis. 

The scope of this page covers the AST-based implementation used to detect these centralized string arrays, validate their constant integrity, resolve computed numeric member expressions, substitute references with their original string literals, and safely prune the unused array declaration.

Sources: `[String Concealing/String Array/deobfuscator.js:1-125]()`, `[String Concealing/String Array/stringArrayObfuscated.js:1-41]()`

---

## Implementation of `deobfuscateStringArrayVisitor`

The core logic resides in `deobfuscateStringArrayVisitor`, which intercepts `VariableDeclaration` nodes within the Babel traversal phase `[String Concealing/String Array/deobfuscator.js:24-92]()`. 

### Validation & Safety Checks

Before any substitution occurs, the visitor performs strict structural checks on the candidate `VariableDeclaration` to ensure it matches the pattern of a string array lookup table:
1. **Single Declaration Check**: The node must declare exactly one variable (`declarations.length === 1`) `[String Concealing/String Array/deobfuscator.js:25-29]()`.
2. **Array Expression Check**: The initializer must be an `ArrayExpression` (`t.isArrayExpression(declarations[0].init)`) `[String Concealing/String Array/deobfuscator.js:30-32]()`.
3. **Homogeneous String Literals**: Every element within the `ArrayExpression` elements array must be of type `StringLiteral` (`t.isStringLiteral(elementNode)`) `[String Concealing/String Array/deobfuscator.js:35-43]()`.
4. **Constant Scope Binding**: The array identifier's binding (`binding`) must be marked as constant (`constant === true`) to ensure its elements are never mutated at runtime `[String Concealing/String Array/deobfuscator.js:48-56]().`

```mermaid
graph TD
  Start["VariableDeclaration"] --> CheckLen["declarations.length === 1"]
  CheckLen --> CheckInit["init is ArrayExpression"]
  CheckInit --> CheckElements["All elements are StringLiteral"]
  CheckElements --> CheckBinding["binding.constant === true"]
  CheckBinding --> ValidArray["String Array Confirmed"]
  
  CheckLen -- No --> Skip["Return / Skip"]
  CheckInit -- No --> Skip
  CheckElements -- No --> Skip
  CheckBinding -- No --> Skip

  subD["Code Entity Space: deobfuscator.js"]
  style subD fill:none,stroke:none
```
Sources: `[String Concealing/String Array/deobfuscator.js:24-56]()`

### Reference Resolution and Replacement

Once the string array is validated, the visitor inspects all references (`referencePaths`) retrieved from the variable binding `[String Concealing/String Array/deobfuscator.js:53-61]()`. 

For each reference, it validates the parent node structure to confirm it is a safe computed member expression accessing a literal index:
- The parent node must be a `MemberExpression` (`t.isMemberExpression(refParentPath.node)`) `[String Concealing/String Array/deobfuscator.js:69-71]()`.
- The `object` of the member expression must reference the array identifier (`object === referencePath.node`) `[String Concealing/String Array/deobfuscator.js:72]()`.
- The access must use computed bracket notation (`computed === true`) `[String Concealing/String Array/deobfuscator.js:73]()`.
- The property must be a numeric literal (`t.isNumericLiteral(property)`) allowing direct index mapping `[String Concealing/String Array/deobfuscator.js:74]()`.

If any reference fails these criteria, `shouldRemove` is set to `false`, preventing the removal of the array declaration because unresolvable references still depend on it `[String Concealing/String Array/deobfuscator.js:77-81]()`. If all references are valid, `refParentPath.replaceWith(stringArrayElements[property.value])` substitutes the lookup expression with the raw string literal `[String Concealing/String Array/deobfuscator.js:87]()`. Finally, if `shouldRemove` remains true, `path.remove()` deletes the array declaration `[String Concealing/String Array/deobfuscator.js:90]()`.

```mermaid
graph TD
  RefLoop["For each referencePath"] --> GetParent["parentPath: refParentPath"]
  GetParent --> CheckMember["t.isMemberExpression"]
  CheckMember --> CheckObj["object === referencePath.node"]
  CheckObj --> CheckComp["computed === true"]
  CheckComp --> CheckProp["t.isNumericLiteral(property)"]
  
  CheckProp -- Yes --> Replace["refParentPath.replaceWith stringArrayElements[property.value]"]
  CheckProp -- No --> Unsafe["shouldRemove = false"]
  
  Replace --> CheckRemove{"shouldRemove === true?"}
  Unsafe --> CheckRemove
  CheckRemove -- Yes --> RemoveNode["path.remove()"]
  CheckRemove -- No --> End["Continue Traversal"]

  subRef["Code Entity Space: deobfuscateStringArrayVisitor"]
  style subRef fill:none,stroke:none
```
Sources: `[String Concealing/String Array/deobfuscator.js:59-91]()`

---

## Complete Pipeline Integration

The deobfuscation script loads the obfuscated file, parses it into an AST via `@babel/parser`, applies `deobfuscateStringArrayVisitor` via `@babel/traverse`, generates updated code using `@babel/generator`, formats it with `js-beautify`, and writes the clean output to `output.js` `[String Concealing/String Array/deobfuscator.js:7-124]()`.

```mermaid
graph TD
  Input["stringArrayObfuscated.js"] --> Parser["parser.parse"]
  Parser --> AST["AST Representation"]
  AST --> Traverse["traverse(ast, deobfuscateStringArrayVisitor)"]
  Traverse --> Generator["generate(ast)"]
  Generator --> Beautify["beautify(deobfCode)"]
  Beautify --> Output["writeCodeToFile output.js"]

  subPipe["Code Entity Space: deobfuscate()"]
  style subPipe fill:none,stroke:none
```
Sources: `[String Concealing/String Array/deobfuscator.js:19-125]()`

---

## Transformation Fixtures

### Obfuscated Input Sample
The obfuscated code initializes a large string array (`_0xcd45`) and accesses properties and arguments using computed indices like `_0xcd45[0]` and `_0xcd45[3]` `[String Concealing/String Array/stringArrayObfuscated.js:8-40]()`.

```javascript
var _0xcd45 = [
    "name",
    "school",
    "favAnimal",
    "Hello, my name is ",
    ...
  ];
  class Person {
    constructor(name, school, animal) {
      this[_0xcd45[0]] = name;
      this[_0xcd45[1]] = school;
      this[_0xcd45[2]] = animal;
    }
    sayHello() {
      let helloStatement = _0xcd45[3] + this[_0xcd45[0]] + ...;
      console[_0xcd45[6]](helloStatement);
    }
  }
  const examplePerson = new Person(_0xcd45[7], _0xcd45[8], _0xcd45[9]);
  examplePerson[_0xcd45[10]]();
```
Sources: `[String Concealing/String Array/stringArrayObfuscated.js:8-40]()`

### Deobfuscated Output Sample
After processing, the array references are replaced with inline string literals, and the array declaration `_0xcd45` is completely removed `[String Concealing/String Array/output.js:1-26]()`.

```javascript
class Person {
  constructor(name, school, animal) {
    this["name"] = name;
    this["school"] = school;
    this["favAnimal"] = animal;
  }

  sayHello() {
    let helloStatement =
      "Hello, my name is " +
      this["name"] +
      ". I go to " +
      this["school"] +
      " and my favourite animal is a " +
      this["favAnimal"];
    console["log"](helloStatement);
  }
}

const examplePerson = new Person(
  "David",
  "University of Obfuscation",
  "Penguin"
);
examplePerson["sayHello"]();
```
Sources: `[String Concealing/String Array/output.js:1-26]()`

---

# Page: String Concatenation & Escape Sequences

# String Concatenation & Escape Sequences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [String Concealing/Hexadecimal & Unicode Escape Sequences/deobfuscator.js](String Concealing/Hexadecimal & Unicode Escape Sequences/deobfuscator.js)
- [String Concealing/Hexadecimal & Unicode Escape Sequences/original.js](String Concealing/Hexadecimal & Unicode Escape Sequences/original.js)
- [String Concealing/Hexadecimal & Unicode Escape Sequences/output.js](String Concealing/Hexadecimal & Unicode Escape Sequences/output.js)
- [String Concealing/Hexadecimal & Unicode Escape Sequences/stringescapeob.js](String Concealing/Hexadecimal & Unicode Escape Sequences/stringescapeob.js)
- [String Concealing/String Concatenation/deobfuscator.js](String Concealing/String Concatenation/deobfuscator.js)
- [String Concealing/String Concatenation/output.js](String Concealing/String Concatenation/output.js)
- [String Concealing/String Concatenation/stringConcatenationObfuscated.js](String Concealing/String Concatenation/stringConcatenationObfuscated.js)
- [String Concealing/String Concatenation/stringConcatenationObfuscatedWithBrackets.js](String Concealing/String Concatenation/stringConcatenationObfuscatedWithBrackets.js)

</details>



## Purpose and Scope
This page details the implementation strategies for reversing two common string-concealing obfuscation techniques: string splitting/concatenation (including bracket-notation grouping variants) and hexadecimal/unicode escape sequences. Obfuscators frequently break literal strings into fragmented binary addition expressions or obscure characters using low-level hex and unicode representations to hinder static analysis. The provided deobfuscation scripts leverage `@babel/parser`, `@babel/traverse`, and Babel's built-in evaluation utilities to fold these fragments back into readable literal representations.

Sources: 
- `String Concealing/String Concatenation/deobfuscator.js:1-62`
- `String Concealing/Hexadecimal & Unicode Escape Sequences/deobfuscator.js:1-59`

---

## 1. String Concatenation Reversal
Obfuscators often fracture string literals into individual characters or small segments joined by the addition operator (`+`), both in variable assignments and property keys (e.g., `"D"+"a"+"vi"+"d"`). 

The deobfuscation script implements a `BinaryExpression` visitor that intercepts additive operations, evaluates them using Babel's path evaluation engine, and replaces confident expression trees with consolidated `StringLiteral` nodes.

```javascript
const deobfuscateStringConcatVisitor = {
  BinaryExpression(path) {
    let { confident, value } = path.evaluate(); // Evaluate the binary expression
    if (!confident) return; // Skip if not confident
    if (typeof value == "string") {
      path.replaceWith(t.stringLiteral(value)); // Substitute the simplified value
    }
  },
};
```

When applied to deeply nested or bracketed concatenation expressions (such as those found in `stringConcatenationObfuscatedWithBrackets.js`), `path.evaluate()` traverses parenthesized sub-expressions recursively, computing the final string value regardless of AST grouping depth.

Sources:
- `String Concealing/String Concatenation/deobfuscator.js:19-27`
- `String Concealing/String Concatenation/stringConcatenationObfuscated.js:1-27`
- `String Concealing/String Concatenation/stringConcatenationObfuscatedWithBrackets.js:1-27`

### Diagram: String Concatenation Processing Pipeline
The following diagram maps high-level reversal concepts to the actual code entities and functions in `String Concealing/String Concatenation/deobfuscator.js`.

```mermaid
graph TD
    ParserSpace["Parser Initialization"] --> ParserCode["parser.parse(source)"]
    TraversalSpace["AST Traversal Phase"] --> TraverseCode["traverse(ast, deobfuscateStringConcatVisitor)"]
    VisitorSpace["Binary Expression Visitor"] --> VisitorCode["BinaryExpression(path)"]
    EvaluationSpace["Path Evaluation & Replacement"] --> EvalCode["path.evaluate() & t.stringLiteral(value)"]
    
    ParserCode --> TraverseCode
    TraverseCode --> VisitorCode
    VisitorCode --> EvalCode

    subD1["Natural Language to Code Space Mapping"]
    classDef default stroke:#000,fill:#fff;
```
Sources:
- `String Concealing/String Concatenation/deobfuscator.js:6-33`

---

## 2. Hexadecimal & Unicode Escape Sequences
Another common string obfuscation pattern replaces readable characters with hexadecimal (`\x48`) or unicode (`\u002e`, `\uD83E\uDD2A`) escape sequences, both inside standard string literals and within computed object property lookups (`this["\x6e\x61\x6d\x65"]`).

Babel's parser preserves original string extra properties (`path.node.extra`) containing raw representation metadata. To clean and normalize these nodes, the deobfuscator targets `StringLiteral` nodes and purges the `.extra` property, forcing generator output to render strings in their natural text format where possible.

```javascript
  const deobfuscateEncodedStringVisitor = {
    StringLiteral(path) {
      if (path.node.extra) delete path.node.extra;
    },
  };
```

Sources:
- `String Concealing/Hexadecimal & Unicode Escape Sequences/deobfuscator.js:22-26`
- `String Concealing/Hexadecimal & Unicode Escape Sequences/stringescapeob.js:1-26`

### Diagram: Escape Sequence Normalization Data Flow
The diagram below connects the conceptual transformation of encoded strings to the specific Babel visitor and property deletion methods implemented in `String Concealing/Hexadecimal & Unicode Escape Sequences/deobfuscator.js`.

```mermaid
graph TD
    RawAST["Raw Obfuscated AST"] --> VisitorTrigger["StringLiteral(path) Visitor"]
    VisitorTrigger --> CheckExtra["Check path.node.extra"]
    CheckExtra --> DeleteExtra["delete path.node.extra"]
    DeleteExtra --> CodeGen["generate(ast) & beautify()"]
    CodeGen --> OutputFile["writeCodeToFile(deobfCode)"]

    subD2["Escape Sequence Data Flow Mapping"]
    classDef default stroke:#000,fill:#fff;
```
Sources:
- `String Concealing/Hexadecimal & Unicode Escape Sequences/deobfuscator.js:22-42`

---

## 3. Comparison of Obfuscated and Output Fixtures

| Obfuscation Technique | Input Sample Pattern | Deobfuscation Mechanism | Output Behavior |
| :--- | :--- | :--- | :--- |
| **String Concatenation** | `"D" + "a" + "vi" + "d"` | `path.evaluate()` via `BinaryExpression` visitor | Replaced with `"David"` literal via `t.stringLiteral()` |
| **Bracket Concatenation** | `(". I g" + "o t" + "o ")` | Recursive expression evaluation via `path.evaluate()` | Consolidated string literal inside parenthesized contexts |
| **Hex / Unicode Escapes** | `\x48\x65\x6c\x6c\x6f` | Deleting `path.node.extra` on `StringLiteral` | Strips raw formatting flags to expose normalized text |

Sources:
- `String Concealing/String Concatenation/stringConcatenationObfuscated.js:14-25`
- `String Concealing/String Concatenation/output.js:8-15`
- `String Concealing/Hexadecimal & Unicode Escape Sequences/stringescapeob.js:8-23`
- `String Concealing/Hexadecimal & Unicode Escape Sequences/output.js:8-16`

---

# Page: String Encryption

# String Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [String Concealing/String Encryption/Encrypter.js](String Concealing/String Encryption/Encrypter.js)
- [String Concealing/String Encryption/deobber.js](String Concealing/String Encryption/deobber.js)
- [String Concealing/String Encryption/output.js](String Concealing/String Encryption/output.js)
- [String Concealing/String Encryption/stringEncryptionObfuscated.js](String Concealing/String Encryption/stringEncryptionObfuscated.js)

</details>



This page details the implementation of XOR-based string and member-access encryption provided by `Encrypter.js` and the corresponding AST-based deobfuscation and Node.js VM evaluation workflow in `deobber.js`.

Sources: `String Concealing/String Encryption/Encrypter.js:1-97` [String Concealing/String Encryption/Encrypter.js:1-97](), `String Concealing/String Encryption/deobber.js:1-79` [String Concealing/String Encryption/deobber.js:1-79]()

---

## 1. Encryption Scheme (`Encrypter.js`)

The `Encrypter.js` script obfuscates literal strings and object property identifiers using an XOR transformation paired with a pseudo-random key.

### Core Functions and Visitors
* `xorCrypt(str, key)`: Iterates over the characters of `str`, applying a bitwise XOR with `key` via `String.fromCharCode(key ^ str.charCodeAt(i))` [String Concealing/String Encryption/Encrypter.js:13-25]().
* `encrypt(source)`: Parses `source` into an AST using `@babel/parser`, applies the `encryptStrings` visitor, generates code with `@babel/generator`, and beautifies it [String Concealing/String Encryption/Encrypter.js:31-80]().
* `StringLiteral(path)` visitor: Generates a random integer (`rand`), encrypts `path.node.value`, and replaces the node with a `CallExpression` to `_0x2720d7(obbedString, rand)` [String Concealing/String Encryption/Encrypter.js:36-46]().
* `MemberExpression(path)` visitor: Encrypts identifier properties of member expressions, transforming them into computed member expressions utilizing `_0x2720d7` [String Concealing/String Encryption/Encrypter.js:47-64]().

Sources: `String Concealing/String Encryption/Encrypter.js:1-97` [String Concealing/String Encryption/Encrypter.js:1-97]()

---

## 2. Deobfuscation and VM Evaluation (`deobber.js`)

The `deobber.js` script reverses the encryption by extracting the decryption routine (`_0x2720d7`), hosting it in an isolated Node.js `vm` context, and evaluating encrypted call expressions at compile time.

### Pipeline Implementation
* `deobfuscate(source)`: Parses the source code, creates a sandbox context via `vm.createContext()`, runs visitors, and serializes the resulting AST [String Concealing/String Encryption/deobber.js:19-62]().
* `createDecryptFuncCtxVisitor`: Locates the `FunctionDeclaration` named `_0x2720d7`, generates its source code, injects it into `decryptFuncCtx` using `vm.runInContext()`, and removes the function definition from the AST [String Concealing/String Encryption/deobber.js:25-36]().
* `deobfuscateEncryptedStringsVisitor`: Matches `CallExpression` nodes where `node.callee.name == "_0x2720d7"`, evaluates them inside `decryptFuncCtx` via `vm.runInContext()`, and replaces the call expression with the evaluated plain-text value using `t.valueToNode(value)` [String Concealing/String Encryption/deobber.js:39-48]().

Sources: `String Concealing/String Encryption/deobber.js:1-79` [String Concealing/String Encryption/deobber.js:1-79]()

---

## 3. Architecture and Data Flow

The following diagrams illustrate the transformation pipeline from plaintext source code to encrypted output via `Encrypter.js`, and the recovery process back to clean code via `deobber.js`.

### Diagram 1: Encryption Data Flow (`Encrypter.js`)
This diagram bridges the conceptual encryption process to the actual code entities within `Encrypter.js`.

```mermaid
graph TD
    Input["input.js"] --> Parser["parser.parse()"]
    Parser --> AST["AST Representation"]
    AST --> Visitor["encryptStrings Visitor"]
    Visitor --> SL["StringLiteral Handler"]
    Visitor --> ME["MemberExpression Handler"]
    SL --> XOR["xorCrypt()"]
    ME --> XOR
    XOR --> Replace["path.replaceWith(_0x2720d7)"]
    Replace --> Gen["generate(ast)"]
    Gen --> Beautify["beautify()"]
    Beautify --> Output["output1.js"]
```
Sources: `String Concealing/String Encryption/Encrypter.js:31-80` [String Concealing/String Encryption/Encrypter.js:31-80]()

### Diagram 2: Deobfuscation Data Flow (`deobber.js`)
This diagram maps the deobfuscation stages to the specific visitor functions and VM context operations used in `deobber.js`.

```mermaid
graph TD
    ObbedInput["stringEncryptionObfuscated.js"] --> ParseDeob["parser.parse()"]
    ParseDeob --> ASTDeob["AST Representation"]
    ASTDeob --> Ctx["vm.createContext()"]
    Ctx --> V1["createDecryptFuncCtxVisitor"]
    V1 --> ExtFunc["FunctionDeclaration: _0x2720d7"]
    ExtFunc --> RunCtx["vm.runInContext() & path.remove()"]
    ASTDeob --> V2["deobfuscateEncryptedStringsVisitor"]
    V2 --> CallExpr["CallExpression: _0x2720d7"]
    CallExpr --> Eval["vm.runInContext(expressionCode)"]
    Eval --> ValNode["t.valueToNode(value)"]
    ValNode --> GenDeob["generate(ast)"]
    GenDeob --> BeautifyDeob["beautify()"]
    BeautifyDeob --> FinalOutput["output.js"]
```
Sources: `String Concealing/String Encryption/deobber.js:19-62` [String Concealing/String Encryption/deobber.js:19-62]()

---

# Page: Bracket Notation to Dot Notation

# Bracket Notation to Title: Bracket Notation to Dot Notation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Bracket Notation to Dot Notation/deobfuscator.js](Bracket Notation to Dot Notation/deobfuscator.js)
- [Bracket Notation to Dot Notation/obfuscated.js](Bracket Notation to Dot Notation/obfuscated.js)
- [Bracket Notation to Dot Notation/output.js](Bracket Notation to Dot Notation/output.js)

</details>



## Purpose and Scope

The purpose of this page is to document the technique used to convert computed member expressions containing string literal properties into cleaner dot notation. In obfuscated JavaScript, property access is frequently obfuscated using bracket notation (e.g., `window["navigator"]["userAgent"]` or `Date["now"]()`), which hinders readability. The script in this section parses the AST, identifies computed member expressions where the property is a valid identifier string literal, and transforms them into standard member expressions (`Identifier` properties with dot notation). Numeric indices (such as `foo[3]`) are preserved.

Sources: [`Bracket Notation to Dot Notation/deobfuscator.js:1-21`](), [`Bracket Notation to Dot Notation/obfuscated.js:1-4`](), [`Bracket Notation to Dot Notation/output.js:1-4`]()

---

## Technical Implementation and Pipeline

The deobfuscation pipeline for bracket notation normalization follows the standard Babel traversal model. The script reads the obfuscated source code, parses it into an AST via `@babel/parser`, traverses the tree using `@babel/traverse`, modifies computed member expressions, generates updated code with `@babel/generator`, beautifies it using `js-beautify`, and writes the result to `output.js`.

### Natural Language Space to Code Entity Space Mapping

The following diagram maps the conceptual transformation steps to their concrete file and function entities within the codebase.

```mermaid
graph TD
    A["NaturalLanguage:SourceCodeInput"] -->|Reads| B["CodeEntity:obfuscated.js"]
    B -->|ParsedBy| C["CodeEntity:parser.parse"]
    C -->|TraversedBy| D["CodeEntity:traverse"]
    D -->|TransformsMemberExpressions| E["CodeEntity:deobfuscate"]
    E -->|GeneratesOutput| F["CodeEntity:output.js"]

    sub:Sources["Sources: Bracket Notation to Dot Notation/deobfuscator.js, Bracket Notation to Dot Notation/obfuscated.js, Bracket Notation to Dot Notation/output.js"]
```

Sources: [`Bracket Notation to Dot Notation/deobfuscator.js:1-21`](), [`Bracket Notation to Dot Notation/obfuscated.js:1-4`](), [`Bracket Notation to Dot Notation/output.js:1-4`]()

---

## Member Expression Transformation Flow

During traversal, member expressions (`MemberExpression`) are inspected to determine if they meet the criteria for conversion:
1. The expression is computed (`computed: true`).
2. The property is a string literal (`StringLiteral`).
3. The value of the string literal matches a valid JavaScript identifier (checked via `validIdentifierRegex`).

```mermaid
graph TD
    Start["Start Traverse"] --> CheckComputed["Check MemberExpression computed=true"]
    CheckComputed --> CheckLiteral{"Is Property a StringLiteral?"}
    CheckLiteral -->|Yes| CheckRegex{"Matches validIdentifierRegex?"}
    CheckLiteral -->|No| Skip["Skip Node"]
    CheckRegex -->|Yes| Transform["Convert to Dot Notation: computed=false, property=Identifier"]
    CheckRegex -->|No| Skip
    Transform --> End["Continue Traversal"]

    sub:Sources["Sources: Bracket Notation to Dot Notation/deobfuscator.js:1-21"]
```

Sources: [`Bracket Notation to Dot Notation/deobfuscator.js:1-21`]()

---

## Input and Output Fixtures

To understand the transformation practically, observe the transformation from `obfuscated.js` to `output.js`.

### Obfuscated Input
```javascript
let foo = [1,2,3,4,5,6,7,8,9]
let bar = window["navigator"]["userAgent"]
let baz = Date["now"]()
let qux = foo[3]
```
Sources: [`Bracket Notation to Dot Notation/obfuscated.js:1-4`]()

### Deobfuscated Output
```javascript
let foo = [1, 2, 3, 4, 5, 6, 7, 8, 9];
let bar = window.navigator.userAgent;
let baz = Date.now();
let qux = foo[3];
```
Sources: [`Bracket Notation to Dot Notation/output.js:1-4`]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js](Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js)
- [Dead Code Removal/Removing Unreferenced Variables/output.js](Dead Code Removal/Removing Unreferenced Variables/output.js)
- [Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js](Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js)
- [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js](Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js)
- [README.md](README.md)

</details>



## Purpose and Scope

This wiki page defines the core Abstract Syntax Tree (AST), Babel compiler architecture, and JavaScript obfuscation/deobfuscation terms used across the codebase. It details how these concepts map to specific implementation structures within demo scripts such as `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js` and `Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js`.

Sources: [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:1-118](), [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:1-64]()

---

## Core Babel & AST Terminology

### Abstract Syntax Tree (AST)
A tree representation of the syntactic structure of source code written in a programming language. Each node in the tree denotes a construct occurring in the source code. Parsed using `@babel/parser` as seen in `Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js` (`[Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:6-20]()`).

### Visitor
An object pattern used by `@babel/traverse` to define operations on specific AST node types. Visitors contain methods named after node types (e.g., `FunctionDeclaration`, `VariableDeclarator`) that execute when the traverser encounters matching nodes [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:23-88](), [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-34]().

### Path (`path`)
An object in Babel that represents the reactive link between two nodes, containing metadata about the node's context, parent, scope, and methods to modify or replace the node (e.g., `path.remove()`, `parentPath.replaceInline()`) [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:24-87](), [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:26-33]().

### Binding (`binding`)
An association between an identifier and its value/declaration within a specific lexical scope. Retrieved via `scope.getBinding(id.name)` to inspect properties like `constant` and `referenced` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:40](), [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:28]().

### Reference Paths (`referencePaths`)
An array of path objects pointing to every location where a specific variable or function binding is referenced within its scope [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:40-46]().

### Scope Crawling (`scope.crawl`)
An operation used to recalculate and refresh scope and binding information after significant AST mutations have been performed.

### Replacement with Multiple (`replaceWithMultiple`)
A Babel path mutation method used to substitute a single AST node with an array of multiple sibling nodes (such as unrolling sequence expressions into statement lists).

### Code Beautification (`js-beautify`)
A post-processing formatting utility used to restore indentation and readability to code generated by `@babel/generator` [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:9-10](), [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:93-98]().

Sources: [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:6-98](), [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-44]()

---

## Obfuscation & Deobfuscation Techniques

### Constant Folding
The process of recognizing and evaluating constant expressions at compile time (or deobfuscation time) rather than computing them at runtime.

### Proxy Function
A wrapper function designed to obscure simple operations (like binary or unary expressions) by routing calls through an intermediary function [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:23-35]().

### Sequence Expression (`comma operator`)
An expression combining multiple sub-expressions separated by commas, evaluating each in left-to-right order and returning the value of the last.

### JSFuck
An esoteric and extremely obfuscated subset of JavaScript that relies entirely on six characters (`[`, `]`, `(`, `)`, `!`, `+`) to execute arbitrary code.

### String Array
An array containing obfuscated string literals, typically indexed via computed member expressions or decoded dynamically at runtime.

### Dead Code Removal (DCE)
The elimination of code segments that do not affect program execution, such as unreferenced variables, functions, or unreachable branches [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-34]().

### CantBeRemoved / Integrity Check
A safety condition in proxy function deobfuscators where a proxy function reference is discovered outside of a direct `CallExpression` (e.g., passed as a callback or checked via integrity hashing), preventing the deletion of the original function declaration while still allowing inline call simplification [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:37-59]().

Sources: [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:23-87](), [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-34]()

---

## Technical Mapping & Architecture Diagrams

### Natural Language to Code Entity Space: Terminology Mapping

```mermaid
graph TD
  NLP1["Visitor Pattern"] --> Code1["FunctionDeclaration(path) / removedUnusedVariablesVisitor"]
  NLP2["Scope Binding"] --> Code2["scope.getBinding(node.id.name)"]
  NLP3["Reference Tracking"] --> Code3["referencePaths iteration"]
  NLP4["Integrity Check"] --> Code4["shouldDelete flag & parentPath check"]

  style NLP1 fill:none,stroke:#000,stroke-width:1px
  style NLP2 fill:none,stroke:#000,stroke-width:1px
  style NLP3 fill:none,stroke:#000,stroke-width:1px
  style NLP4 fill:none,stroke:#000,stroke-width:1px
  style Code1 fill:none,stroke:#000,stroke-width:1px
  style Code2 fill:none,stroke:#000,stroke-width:1px
  style Code3 fill:none,stroke:#000,stroke-width:1px
  style Code4 fill:none,stroke:#000,stroke-width:1px
```

Sources: [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:23-59](), [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-34]()

### Pipeline Data Flow: From Source to Deobfuscated Output

```mermaid
graph TD
  Source["obfuscated.js"] --> Parser["parser.parse(source)"]
  Parser --> AST["AST Representation"]
  AST --> Traverse["traverse(ast, visitor)"]
  Traverse --> ScopeCheck["scope.getBinding() & referencePaths"]
  ScopeCheck --> Mutate["path.replaceInline() / path.remove()"]
  Mutate --> Generator["generate(ast)"]
  Generator --> Beautify["beautify(deobfCode)"]
  Beautify --> Output["writeFile(output.js)"]

  style Source fill:none,stroke:#000,stroke-width:1px
  style Parser fill:none,stroke:#000,stroke-width:1px
  style AST fill:none,stroke:#000,stroke-width:1px
  style Traverse fill:none,stroke:#000,stroke-width:1px
  style ScopeCheck fill:none,stroke:#000,stroke-width:1px
  style Mutate fill:none,stroke:#000,stroke-width:1px
  style Generator fill:none,stroke:#000,stroke-width:1px
  style Beautify fill:none,stroke:#000,stroke-width:1px
  style Output fill:none,stroke:#000,stroke-width:1px
```

Sources: [Proxy Functions/Binary Expression & Unary Expression Proxy Functions/AST-Based Simplfication/deobfuscator.js:6-101](), [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:20-46]()