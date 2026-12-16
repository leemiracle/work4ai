<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · page 6 Code Generation · fetched 2026-11-16 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp](src/boomerang-plugins/codegen/c/CCodeGenerator.cpp)
- [src/boomerang-plugins/codegen/c/CCodeGenerator.h](src/boomerang-plugins/codegen/c/CCodeGenerator.h)
- [src/boomerang/decomp/IndirectJumpAnalyzer.cpp](src/boomerang/decomp/IndirectJumpAnalyzer.cpp)
- [src/boomerang/decomp/IndirectJumpAnalyzer.h](src/boomerang/decomp/IndirectJumpAnalyzer.h)
- [src/boomerang/decomp/InterferenceFinder.cpp](src/boomerang/decomp/InterferenceFinder.cpp)
- [src/boomerang/decomp/LivenessAnalyzer.cpp](src/boomerang/decomp/LivenessAnalyzer.cpp)

</details>



## Purpose and Scope

The code generation stage represents the final phase of the Boomerang decompiler pipeline. Its primary responsibility is to transform fully analyzed, type-recovered, and SSA-deconstructed intermediate representation (`IR`) procedures back into readable, high-level source code—predominantly C [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:55-57](). 

This phase bridges the gap between low-level control flow graphs and structured programming language constructs by executing two core sub-tasks:
1. **Control Flow Structuring**: Analyzing unstructured machine-code jumps and transforming them into structured statements like `if-else` conditionals, `while` loops, `do-while` loops, and `switch-case` blocks.
2. **Code Emission and Formatting**: Traversing the structured nodes, formatting expressions, statements, and type declarations, and writing the final output to disk via specialized writers [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:55-118]().

For deep technical details, see the child pages:
- [Control Flow Structuring](#6.1)
- [C Code Generator and Output](#6.2)

```mermaid
graph TD
    A["Analyzed Procedures (UserProc)"] --> B["Control Flow Structuring (ControlFlowAnalyzer)"]
    B --> C["Structured CFG Nodes"]
    C --> D["C Code Emission (CCodeGenerator)"]
    D --> E["File Output (CodeWriter)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `src/boomerang-plugins/codegen/c/CCodeGenerator.cpp`, `src/boomerang-plugins/codegen/c/CCodeGenerator.h`*

---

## 6.1 Control Flow Structuring

Unstructured machine code often contains arbitrary jumps (`goto` equivalents), loops with multiple entries or exits, and complex conditional branches. Before generating clean C code, Boomerang must reconstruct a hierarchy of structured control flow nodes from the low-level `ProcCFG` and `IRFragment` structures.

The structuring engine identifies intervals, detects loop headers, classifies loops (pretested, posttested, and endless), and structures multi-way conditionals. This hierarchy of structured nodes replaces the flat block-and-jump topology, directly dictating the nested block layout that the code generator will subsequently print.

For detailed algorithms, interval analysis, and structured node types, see [Control Flow Structuring](#6.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        L1["Loop Detection & Classification"]
        L2["Conditional Structuring"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C1["ControlFlowAnalyzer"]
        C2["IRFragment"]
        C3["ProcCFG"]
    end

    L1 --> C1
    L2 --> C1
    C1 --> C2
    C1 --> C3

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `src/boomerang-plugins/codegen/c/CCodeGenerator.h`*

---

## 6.2 C Code Generator and Output

Once the control flow is structured, the back end invokes the C code generator plugin (`CCodeGenerator`) to emit valid C syntax [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:49-52](). The generator iterates through the program's modules, procedures, and global variables [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:55-118](), handling items such as:
- **Prototypes and Declarations**: Forward declarations for functions and definitions of global variables [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:61-88]().
- **Expressions and Operators**: Translating Boomerang expression trees (`Exp`, `Binary`, `Unary`, `TypedExp`, etc.) into properly parenthesized C expressions using operator precedence rules (`OpPrec`) [src/boomerang-plugins/codegen/c/CCodeGenerator.h:37-81]().
- **Statements and Types**: Emitting assignments, memory references (`m[...]`), function calls, and return statements mapped to their corresponding C type representations [src/boomerang-plugins/codegen/c/CCodeGenerator.cpp:121-206]().

The output stream is managed by helper classes like `CodeWriter` to ensure proper formatting, indentation, and file writing.

For detailed information on emission visitors, statement translation, and formatting options, see [C Code Generator and Output](#6.2).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N1["Expression Formatting"]
        N2["Statement Emission"]
        N3["File Stream Writing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E1["CCodeGenerator"]
        E2["CodeWriter"]
        E3["OpPrec"]
    end

    N1 --> E1
    N2 --> E1
    N3 --> E2
    E1 --> E3

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `src/boomerang-plugins/codegen/c/CCodeGenerator.cpp`, `src/boomerang-plugins/codegen/c/CCodeGenerator.h`*

---

