<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/goomba · page 5 Formal Verification · fetched 2026-11-16 -->

# Formal Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [optimizer.cpp](optimizer.cpp)
- [smt_convert.hpp](smt_convert.hpp)

</details>



This document explains how gooMBA ensures mathematical correctness of MBA (Mixed Boolean-Arithmetic) expression optimizations through formal verification using the Z3 SMT solver. The formal verification system provides mathematical guarantees that proposed optimizations preserve the semantic meaning of expressions before they are applied to the decompiled code.

For detailed information about Z3 integration specifics, see [Z3 Integration](#5.1). For the technical details of converting expressions to SMT format, see [SMT Conversion](#5.2).

## Purpose and Scope

The formal verification system serves as the mathematical foundation that ensures all MBA optimizations are semantically correct. Without formal verification, expression simplifications could introduce subtle bugs that would corrupt the decompiled output. This system prevents false optimizations by proving mathematical equivalence between original and simplified expressions using satisfiability modulo theories (SMT) solving.

## Role in the Optimization Pipeline

The formal verification system operates as a critical gate in the MBA optimization pipeline. Every proposed optimization must pass through formal verification before being applied to the microcode.

### Verification Workflow

```mermaid
flowchart TD
    A["minsn_t original_expr"] --> B["Generate Candidates"]
    B --> C["candidate_1"]
    B --> D["candidate_2"]
    B --> E["candidate_n"]

    C --> F["z3_converter_t"]
    D --> F
    E --> F

    F --> G["Z3 SMT Expressions"]
    G --> H["z3::solver"]
    H --> I{"Equivalence Check"}

    I -->|"Proven Equivalent"| J["Apply Optimization"]
    I -->|"Not Equivalent"| K["Reject Candidate"]
    I -->|"Timeout/Unknown"| L["Conservative Rejection"]

    J --> M["Optimized Expression"]
    K --> N["Try Next Candidate"]
    L --> N

    N --> O{"More Candidates?"}
    O -->|"Yes"| F
    O -->|"No"| P["Keep Original Expression"]
```

The `check_and_substitute` function [optimizer.cpp:29-111]() is responsible for orchestrating the verification process. It compares the original instruction (`insn`) with a candidate simplified instruction (`cand_insn`) using Z3. If the candidate is simpler and proven equivalent, it is substituted. The `skip_proofs` function [optimizer.cpp:17-19]() allows bypassing the Z3 proof step for debugging or performance reasons.

Sources: [optimizer.cpp:29-111](), [optimizer.cpp:17-19]()

## Formal Verification Architecture

The formal verification system consists of two main components working together to provide mathematical guarantees:

### Core Components

| Component | Class/File | Purpose |
|-----------|------------|---------|
| SMT Converter | `z3_converter_t` | Converts Hex-Rays microcode to Z3 bitvector expressions |
| Z3 Context | `z3::context` | Manages Z3 solver instance and expression creation |
| Variable Mapping | `stk_map`, `glb_map`, `local_map`, `reg_map` | Maps program variables to Z3 bitvector variables |
| Expression Cache | `cache` | Optimizes conversion by caching previously converted expressions |

```mermaid
graph TB
    subgraph "Hex-Rays Microcode Domain"
        MINSN["minsn_t instructions"]
        MOP["mop_t operands"]
        VARS["Program Variables"]
    end

    subgraph "z3_converter_t Translation Layer"
        CACHE["cache"]
        STKMMAP["stk_map (Stack Variables)"]
        GLBMAP["glb_map (Global Variables)"]
        LOCALMAP["local_map (Local Variables)"]
        REGMAP["reg_map (Register Variables)"]
    end

    subgraph "Z3 SMT Domain"
        CONTEXT["z3::context"]
        BITVEC["Bitvector Expressions"]
        SOLVER["z3::solver"]
        PROOF["Equivalence Proofs"]
    end

    MINSN["minsn_t"] --> CONVERTER["z3_converter_t::minsn_to_expr()"]
    CONVERTER --> CACHE["cache"]
    CONVERTER --> MOP_TO_EXPR["z3_converter_t::mop_to_expr()"]
    MOP_TO_EXPR --> STKMMAP["stk_map"]
    MOP_TO_EXPR --> GLBMAP["glb_map"]
    MOP_TO_EXPR --> LOCALMAP["local_map"]
    MOP_TO_EXPR --> REGMAP["reg_map"]

    CACHE --> CONTEXT["z3::context"]
    STKMMAP --> CONTEXT
    GLBMAP --> CONTEXT
    LOCALMAP --> CONTEXT
    REGMAP --> CONTEXT

    CONTEXT --> BITVEC["z3::expr Bitvector"]
    BITVEC --> SOLVER["z3::solver"]
    SOLVER --> PROOF["z3::check_result"]
```

Sources: [smt_convert.hpp:14-148](), [smt_convert.hpp:43](), [smt_convert.hpp:30](), [smt_convert.hpp:31](), [smt_convert.hpp:32](), [smt_convert.hpp:33](), [smt_convert.hpp:35]()

## Z3 SMT Solver Integration

gooMBA integrates the Z3 theorem prover as an external dependency to perform formal verification of expression equivalences. Z3 operates on bitvector theories, making it well-suited for reasoning about fixed-width arithmetic operations common in MBA expressions.

### Integration Architecture

```mermaid
graph LR
    subgraph "gooMBA Plugin"
        CONV["z3_converter_t"]
        CACHE["cache"]
    end

    subgraph "Z3 External Library"
        CONTEXT["z3::context"]
        SOLVER["z3::solver"]
        BITVEC["Bitvector Theory"]
    end

    subgraph "Build System"
        Z3BUILD["Z3 Binary Build"]
        LIBZ3["libz3 Libraries"]
    end

    CONV --> CONTEXT
    CACHE --> CONTEXT
    CONTEXT --> SOLVER
    SOLVER --> BITVEC

    Z3BUILD --> LIBZ3
    LIBZ3 --> CONTEXT
```

The Z3 solver must be built separately and its binaries extracted to the `z3/` directory as indicated in the build documentation. The `z3_converter_t` class [smt_convert.hpp:14]() holds a `z3::context` [smt_convert.hpp:25]() instance to manage the Z3 environment. The `check_and_substitute` function [optimizer.cpp:29-111]() creates a `z3_converter_t` [optimizer.cpp:46]() and uses it to convert `minsn_t` objects into Z3 expressions [optimizer.cpp:56-57](), which are then passed to a `z3::solver` [optimizer.cpp:60]() for checking satisfiability.

Sources: [smt_convert.hpp:14](), [smt_convert.hpp:25](), [optimizer.cpp:29-111](), [optimizer.cpp:46](), [optimizer.cpp:56-57](), [optimizer.cpp:60]()

## Expression Conversion Process

The conversion from Hex-Rays microcode to Z3 expressions follows a systematic approach that preserves the bit-level semantics of operations while enabling formal reasoning.

### Conversion Pipeline

```mermaid
flowchart TD
    A["minsn_t instruction"] --> B["z3_converter_t::minsn_to_expr()"]
    B --> C["Process Operands"]
    C --> D["z3_converter_t::mop_to_expr()"]

    D --> E{"mop_t type?"}
    E -->|"mop_S"| F["Stack Variable"]
    E -->|"mop_v"| G["Global Variable"]
    E -->|"mop_l"| H["Local Variable"]
    E -->|"mop_r"| I["Register"]
    E -->|"mop_n"| J["Immediate Value"]

    F --> K["z3_converter_t::find_update(stk_map)"]
    G --> L["z3_converter_t::find_update(glb_map)"]
    H --> M["z3_converter_t::find_update(local_map)"]
    I --> N["z3_converter_t::find_update(reg_map)"]
    J --> O["z3_converter_t::intval64_to_expr()"]

    K --> P["z3::expr bitvector"]
    L --> P
    M --> P
    N --> P
    O --> P

    P --> Q["cache Result"]
    Q --> R["Return Z3 Expression"]
```

The `z3_converter_t::minsn_to_expr` [smt_convert.hpp:43]() and `z3_converter_t::mop_to_expr` [smt_convert.hpp:42]() methods are central to this process. They recursively convert microcode instructions and their operands into Z3 expressions. The `z3_converter_t::lookup` function [smt_convert.hpp:119-147]() handles the mapping of microcode operands (`mop_t`) to Z3 expressions, utilizing the internal `cache` [smt_convert.hpp:35]() to avoid redundant conversions.

### Variable Mapping Strategy

The conversion system addresses the overlapping variable problem by mapping each byte of program memory to individual 8-bit Z3 bitvectors. This approach ensures that operations on overlapping memory regions are correctly modeled in the SMT domain. The `z3_converter_t::find_update` function [smt_convert.hpp:93-116]() is responsible for creating and managing these byte-level mappings within `stk_map`, `glb_map`, `local_map`, and `reg_map`.

| Variable Type | Map | Address Resolution |
|---------------|-----|-------------------|
| Stack Variables | `stk_map` | `mop.s->off + byte_offset` |
| Global Variables | `glb_map` | `mop.g + byte_offset` |
| Local Variables | `local_map` | `mop.l->off + byte_offset` |
| Registers | `reg_map` | `mop.r + byte_offset` |

Sources: [smt_convert.hpp:42-43](), [smt_convert.hpp:93-116](), [smt_convert.hpp:119-147](), [smt_convert.hpp:30](), [smt_convert.hpp:31](), [smt_convert.hpp:32](), [smt_convert.hpp:33]()

## Verification Guarantees

The formal verification system provides strong mathematical guarantees about optimization correctness:

### Soundness Properties

1.  **Semantic Preservation**: Proven equivalent expressions produce identical outputs for all possible input values
2.  **Bit-level Accuracy**: Operations are modeled at the bit level, preserving overflow and underflow behavior
3.  **Conservative Safety**: Unproven equivalences are rejected, preventing incorrect optimizations
4.  **Timeout Handling**: Time limits prevent verification from blocking the optimization process indefinitely. The `z3_timeout` parameter [optimizer.cpp:32]() controls this behavior, and `z3_assume_timeouts_correct` [optimizer.cpp:33]() allows assuming correctness on timeouts.

### Bitvector Operations Support

The converter supports the full range of bitvector operations required for MBA verification:

```mermaid
graph TD
    subgraph "Bitvector Extensions"
        ZEXT["bv_zext_to_len() - Zero Extension"]
        SEXT["bv_sext_to_len() - Sign Extension"]
        RESIZE["bv_resize_to_len() - Resize with Extract"]
    end

    subgraph "Boolean Conversion"
        BOOL2BV["bool_to_bv() - Boolean to Bitvector"]
        ITE["z3::ite() - Conditional Selection"]
    end

    subgraph "Memory Assembly"
        CONCAT["z3::concat() - Byte Concatenation"]
        EXTRACT["extract() - Bit Range Selection"]
    end

    ZEXT --> RESIZE
    SEXT --> RESIZE
    BOOL2BV --> ITE
    CONCAT --> EXTRACT
```

These operations are implemented as helper functions within `z3_converter_t` [smt_convert.hpp:46-81]() and `z3_converter_t::intval64_to_expr` [smt_convert.hpp:84-87](), ensuring accurate representation of microcode semantics in the Z3 environment.

Sources: [smt_convert.hpp:46-81](), [smt_convert.hpp:84-87](), [optimizer.cpp:32](), [optimizer.cpp:33]()

---

