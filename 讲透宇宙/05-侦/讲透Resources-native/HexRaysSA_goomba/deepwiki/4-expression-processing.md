<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/goomba · page 4 Expression Processing · fetched 2026-11-16 -->

# Expression Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linear_exprs.hpp](linear_exprs.hpp)
- [minsn_template.hpp](minsn_template.hpp)
- [nonlin_expr.hpp](nonlin_expr.hpp)

</details>



This document covers the expression processing subsystem of gooMBA, which handles the analysis, transformation, and optimization of different types of Mixed Boolean-Arithmetic (MBA) expressions. The system provides specialized algorithms for linear expressions, non-linear MBA expressions, and linear combinations of conjunctions.

For information about the formal verification of expression equivalence, see [Formal Verification](#5). For details about the optimization engine that coordinates expression processing, see [Optimization Engine](#3.2).

## Expression Types and Architecture

gooMBA processes MBA expressions through a unified candidate generation system that supports multiple expression types, each with specialized algorithms for detection, normalization, and simplification.

### Expression Candidate Architecture

```mermaid
classDiagram
    class candidate_expr_t {
        <<abstract>>
        +evaluate(int64_emulator_t) intval64_t
        +to_smt(z3_converter_t) z3::expr
        +to_minsn(ea_t) minsn_t*
        +dstr() const char*
    }
    
    class linear_expr_t {
        +intval64_t const_term
        +map~mop_t,intval64_t~ coeffs
        +set~mop_t~ sext
        +linear_expr_t(minsn_t)
    }
    
    class lin_conj_expr_t {
        #mopvec_t mops
        #coeff_vector_t coeffs
        #eval_trace_t eval_trace
        +compute_coeffs(coeff_vector_t, qvector~intval64_t~)
        +eliminate_variables()
    }
    
    class nonlin_expr_t {
        -mop_t one, two, minus_one
        -minsn_t* cur_mba
        -normal_mba_t nm_mba
        +recur_normalize(minsn_t*)
        +recur_mul_dist(minsn_t*)
        +normalize(minsn_t*)
    }
    
    class default_zero_mcode_emu_t {
        +map~mop_t,intval64_t~ assigned_vals
        +get_mop_value(mop_t) intval64_t
    }
    
    candidate_expr_t <|-- linear_expr_t
    candidate_expr_t <|-- lin_conj_expr_t
    candidate_expr_t <|-- nonlin_expr_t
    lin_conj_expr_t ..> default_zero_mcode_emu_t : uses
    linear_expr_t ..> default_zero_mcode_emu_t : uses
```

Sources: [linear_exprs.hpp:15-80](), [lin_conj_exprs.hpp:18-298](), [nonlin_expr.hpp:28-1007]()

### Expression Processing Pipeline

The expression processing follows a structured pipeline that generates multiple candidate expressions and selects the optimal one through formal verification.

```mermaid
flowchart TD
    A["minsn_t MBA Input"] --> B{"MBA Detection"}
    B -->|"is_mba = true"| C["Candidate Generation"]
    B -->|"is_mba = false"| D["Skip Processing"]
    
    C --> E["linear_expr_t<br/>Linear Candidate"]
    C --> F["lin_conj_expr_t<br/>Linear Conjunctive Candidate"]  
    C --> G["nonlin_expr_t<br/>Non-linear Candidate"]
    C --> H["equiv_class_finder_t<br/>Oracle Candidate"]
    
    E --> I["Complexity Scoring"]
    F --> I
    G --> I
    H --> I
    
    I --> J["Z3 Verification"]
    J --> K{"Equivalence Proven?"}
    K -->|"Yes"| L["Apply Substitution"]
    K -->|"No/Timeout"| M["Try Next Candidate"]
    
    M --> J
    L --> N["Optimized minsn_t"]
    
    subgraph "Expression Analysis"
        E1["default_zero_mcode_emu_t<br/>Variable Assignment"]
        E2["coefficient extraction"]
        E3["truth table evaluation"]
    end
    
    E1 --> E
    E1 --> F
    E2 --> E
    E3 --> F
```

Sources: [linear_exprs.hpp:46-65](), [lin_conj_exprs.hpp:143-173](), [nonlin_expr.hpp:233-281]()

## Expression Candidate System

The `candidate_expr_t` base class provides a uniform interface for all expression types, enabling the optimization engine to work with different algorithms transparently.

### Base Candidate Interface

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `evaluate()` | Evaluate expression with given variable assignments | `intval64_t` |
| `to_smt()` | Convert to Z3 SMT expression for verification | `z3::expr` |
| `to_minsn()` | Generate optimized microcode instruction | `minsn_t*` |
| `dstr()` | Debug string representation | `const char*` |

The emulation system uses `default_zero_mcode_emu_t` to automatically assign variables to zero values during the first evaluation pass, then allows modification of `assigned_vals` for subsequent coefficient extraction.

Sources: [linear_exprs.hpp:15-23](), [linear_exprs.hpp:46-65]()

## Linear Expression Processing

Linear expressions represent the simplest form of MBA expressions, handling cases where the expression can be reduced to a linear combination of variables plus a constant term.

### Linear Expression Structure

```mermaid
classDiagram
    class linear_expr_t {
        +intval64_t const_term
        +map~mop_t,intval64_t~ coeffs
        +set~mop_t~ sext
        +linear_expr_t(minsn_t)
        +evaluate(int64_emulator_t) intval64_t
        +to_minsn(ea_t) minsn_t*
    }
    
    class mop_t {
        +mopt_t t
        +int size
        +reg2_t r
    }
    
    class intval64_t {
        +int64 val
        +int size
    }
    
    linear_expr_t --> mop_t : coefficients map
    linear_expr_t --> intval64_t : coefficient values
```

The linear expression constructor analyzes a `minsn_t` instruction using emulation to extract:
- Constant term (`const_term`)
- Variable coefficients (`coeffs` map)
- Sign extension requirements (`sext` set)

For details, see [Linear Expressions](#4.1).

Sources: [linear_exprs.hpp:68-80]()

## Linear Conjunctive Expression Processing

Linear combinations of conjunctions handle expressions that can be represented as sums of products of Boolean variables, implementing the SiMBA algorithm for efficient MBA analysis.

### Truth Table-Based Analysis

```mermaid
flowchart TD
    A["minsn_t Input"] --> B["default_zero_mcode_emu_t<br/>Variable Discovery"]
    B --> C["Extract Variables<br/>assigned_vals map"]
    C --> D{"nvars <= LIN_CONJ_MAX_VARS?"}
    D -->|"No"| E["Throw Exception"]
    D -->|"Yes"| F["Generate Truth Table<br/>2^nvars assignments"]
    
    F --> G["For each assignment<br/>apply_assignment()"]
    G --> H["Evaluate minsn_value()"]
    H --> I["Store in eval_trace"]
    I --> J["compute_coeffs()<br/>Forward Substitution"]
    J --> K["Generate coeffs vector"]
    K --> L["eliminate_variables()<br/>Remove unused vars"]
    
    subgraph "Matrix Solving"
        J1["A*x = y equation"]
        J2["A[i,j] = (i & j) == j"]
        J3["Lower triangular matrix"]
        J4["Forward substitution"]
    end
    
    J1 --> J
    J2 --> J
    J3 --> J
    J4 --> J
```

The system uses a binary matrix approach where:
- Row numbers represent Boolean assignments
- Column numbers represent conjunctions
- Matrix element `A[i,j] = (i & j) == j`
- Forward substitution solves for coefficients since A is lower-triangular

### Variable Elimination

The `eliminate_variables()` function removes unnecessary variables by checking if all terms containing a variable have zero coefficients, reducing expression complexity.

For details, see [Linear Conjunctive Expressions](#4.3).

Sources: [lin_conj_exprs.hpp:143-173](), [lin_conj_exprs.hpp:85-110](), [lin_conj_exprs.hpp:129-139](), [lin_conj_exprs.hpp:261-297]()

## Non-Linear Expression Processing

Non-linear MBA expressions require sophisticated normalization algorithms that convert Boolean operations to arithmetic equivalents through pattern matching and algebraic manipulation.

### MBA Normalization Pipeline

```mermaid
flowchart TD
    A["minsn_t MBA Input"] --> B["recur_preprocess()<br/>Pattern Replacement"]
    B --> C["recur_normalize()<br/>Boolean to Arithmetic"]
    C --> D["recur_mul_dist()<br/>Distributive Law"]
    D --> E["apply_rm_par()<br/>Remove Parentheses"]
    E --> F["optimize_solo()"]
    F --> G{"is_normalized()?"}
    G -->|"Yes"| H["build_normal_mba()"]
    G -->|"No"| I["Mark as Failed"]
    
    H --> J["simp_nm_mba()<br/>Like-term Merging"]
    J --> K["Normalized Result"]
    
    subgraph "Normalization Rules"
        R1["(not x) and y = y - (x and y)"]
        R2["x xor y = x + y - 2*(x and y)"]
        R3["x or y = x + y - (x and y)"]
        R4["not x = -x - 1"]
    end
    
    C --> R1
    C --> R2
    C --> R3
    C --> R4
```

### MBA Term Structure

The normalization process converts expressions into a structured format using factors, products, and terms, defined within the `nonlin_expr_t` class:

```mermaid
classDiagram
    class normal_mba_t {
        +qvector~term_t~ terms
        +dump()
    }
    
    class term_t {
        +int coeff
        +product_t prod
        +term_t(mop_t, int)
        +to_mop(nonlin_expr_t) mop_t
    }
    
    class product_t {
        <<map~factor_t,int~>>
    }
    
    class factor_t {
        -factor_type_t t
        +set~mop_t~ ops
        +mop_t op
        +is_var() bool
        +is_and_expr() bool
    }
    
    normal_mba_t --> term_t
    term_t --> product_t
    product_t --> factor_t
```

**MBA Terminology:**
- **Factor**: A variable (`VAR`) or an AND expression (`AND_EXPR`) [nonlin_expr.hpp:51-56]()
- **Product**: The multiplication of factors, represented by a frequency map `std::map<factor_t, int>` [nonlin_expr.hpp:123-124]()
- **Term**: A signed coefficient (`coeff`) multiplied by a product (`prod`) [nonlin_expr.hpp:127-132]()
- **Normal MBA**: A list of terms (`qvector<term_t> terms`) representing the complete expression [nonlin_expr.hpp:214-217]()

### Boolean-to-Arithmetic Transformation Rules

The `normalize()` function implements 10 transformation rules to convert Boolean operations to arithmetic equivalents:

| Rule | Pattern | Transformation |
|------|---------|----------------|
| 1-2 | `(not x) and y`, `x and (not y)` | `y - (x and y)` |
| 3-4 | `(not x) or y`, `x or (not y)` | `-x + (x and y) - 1` |
| 5 | `not (x or y)` | `-x - y + (x and y) - 1` |
| 6 | `not (x xor y)` | `-x - y + 2*(x and y) - 1` |
| 7 | `not (x and y)` | `-(x and y) - 1` |
| 8 | `x xor y` | `x + y - 2*(x and y)` |
| 9 | `x or y` | `x + y - (x and y)` |
| 10 | `not x` | `-x - 1` |

For details, see [Non-linear Expressions](#4.2).

Sources: [nonlin_expr.hpp:39-47](), [nonlin_expr.hpp:51-116](), [nonlin_expr.hpp:127-211](), [nonlin_expr.hpp:214-227](), [nonlin_expr.hpp:233-281](), [nonlin_expr.hpp:411-421](), [nonlin_expr.hpp:287-297](), [nonlin_expr.hpp:423-565](), [nonlin_expr.hpp:629-655]()

## Equivalence Classes

gooMBA uses an equivalence class system to identify and manage semantically equivalent expressions. This system helps in avoiding redundant computations and applying known simplifications efficiently.

For details, see [Equivalence Classes](#4.4).

---

