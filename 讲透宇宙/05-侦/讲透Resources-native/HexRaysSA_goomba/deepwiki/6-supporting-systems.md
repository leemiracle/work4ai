<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/goomba · page 6 Supporting Systems · fetched 2026-11-16 -->

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [equiv_class.hpp](equiv_class.hpp)
- [heuristics.hpp](heuristics.hpp)
- [mcode_emu.hpp](mcode_emu.hpp)

</details>



This document covers the various supporting systems that enable gooMBA's core functionality. These systems provide essential services like MBA detection, expression evaluation, complexity analysis, and pre-computed optimizations that work together to make the optimization engine effective and efficient.

For details on formal verification using Z3, see [Formal Verification](#5). For information about specific expression processing algorithms, see [Expression Processing](#4).

## Overview

The gooMBA plugin relies on several interconnected supporting systems that provide critical functionality beyond the core optimization algorithms. These systems handle MBA detection, expression evaluation through emulation, heuristic analysis, and access to pre-computed optimization databases.

| System | Primary Purpose | Key Components |
|--------|----------------|----------------|
| Heuristics & Analysis | MBA detection and complexity scoring | `is_mba()`, `score_complexity()`, `probably_equivalent()` |
| Microcode Emulation | Expression evaluation and testing | `mcode_emulator_t`, `mcode_val_t` |
| Oracle System | Pre-computed equivalence classes | Oracle files, equivalence class lookup |
| SMT Conversion | Z3 solver integration | SMT-LIB format conversion |

## System Architecture

**Supporting Systems Architecture**

```mermaid
graph TB
    subgraph "Input Processing"
        INSN["minsn_t<br/>Input Expression"]
        DETECT["is_mba()<br/>MBA Detection"]
    end
    
    subgraph "Heuristic Analysis"
        SCORE["score_complexity()<br/>Complexity Scoring"]
        EQUIV["probably_equivalent()<br/>Quick Equivalence Test"]
        TESTGEN["mcode_emu_rand_vals_t<br/>Test Value Generation"]
    end
    
    subgraph "Microcode Emulation"
        EMULATOR["int64_emulator_t<br/>Abstract Emulator"]
        MCVAL["mcode_val_t<br/>Emulated Values"]
        BYTEMAP["byte_val_map_t<br/>Variable Value Mapping"]
    end
    
    subgraph "Oracle System"
        ORACLE["Oracle Files<br/>.oracle format"]
        LOOKUP["equiv_class_finder_t::find_equiv_class()<br/>Equivalence Class Lookup"]
        PRECOMP["Pre-computed Results"]
    end
    
    subgraph "Verification Support"
        SMT["SMT Conversion<br/>Z3 Format"]
        FORMAL["Formal Verification<br/>External Z3"]
    end
    
    INSN --> DETECT
    DETECT --> SCORE
    DETECT --> EQUIV
    
    SCORE --> EMULATOR
    EQUIV --> TESTGEN
    TESTGEN --> EMULATOR
    EMULATOR --> MCVAL
    EMULATOR --> BYTEMAP
    
    DETECT --> LOOKUP
    LOOKUP --> ORACLE
    ORACLE --> PRECOMP
    
    EQUIV --> SMT
    SMT --> FORMAL
    
    style INSN fill:#e1f5fe
    style ORACLE fill:#e8f5e8
    style FORMAL fill:#fff3e0
```

Sources: [mcode_emu.hpp:1-339](), [heuristics.hpp:1-165](), [equiv_class.hpp:1-208]()

## Heuristics and Analysis

The heuristic analysis system provides fast approximation algorithms for MBA detection, complexity assessment, and equivalence testing that guide the optimization process. This system is crucial for quickly identifying potential MBA expressions and filtering out unlikely candidates before more expensive formal verification. For details, see [Heuristics and Analysis](#6.1).

**Heuristic Analysis Pipeline**

```mermaid
flowchart TD
    INPUT["minsn_t<br/>Input Expression"]
    
    subgraph "MBA Detection"
        DETECT["is_mba()<br/>MBA Pattern Recognition"]
        BOOLOPS["MIN_MBA_BOOL_OPS<br/>Boolean Operation Count"]
        ARITHOPS["MIN_MBA_ARITH_OPS<br/>Arithmetic Operation Count"]
    end
    
    subgraph "Equivalence Testing"
        PROBEQUIV["probably_equivalent()<br/>Heuristic Equivalence"]
        TESTCASES["NUM_TEST_CASES<br/>Test Execution Count"]
        RANDVALS["mcode_emu_rand_vals_t<br/>Random Value Generator"]
    end
    
    subgraph "Complexity Analysis"
        SCORECPLX["score_complexity()<br/>Complexity Scoring"]
        RANKING["minsn_complexity_cmptr_t<br/>Candidate Ranking"]
    end
    
    subgraph "Test Value Generation"
        SPECIAL["SPECIAL[]<br/>Special Value Constants"]
        GENRAND["gen_rand_mcode_val()<br/>Random Value Generation"]
        PROBABILITY["SPECIAL_PROBABILITY<br/>Special Value Selection"]
    end
    
    INPUT --> DETECT
    DETECT --> BOOLOPS
    DETECT --> ARITHOPS
    
    INPUT --> PROBEQUIV
    PROBEQUIV --> TESTCASES
    PROBEQUIV --> RANDVALS
    
    INPUT --> SCORECPLX
    SCORECPLX --> RANKING
    
    RANDVALS --> SPECIAL
    RANDVALS --> GENRAND
    RANDVALS --> PROBABILITY
    
    style INPUT fill:#e1f5fe
    style DETECT fill:#fff3e0
    style PROBEQUIV fill:#e8f5e8
    style SCORECPLX fill:#f3e5f5
```

Sources: [heuristics.hpp:12-165]()

### Key Heuristic Constants

The system uses several tuned constants for analysis:

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIN_MBA_BOOL_OPS` | 1 | Minimum boolean operations for MBA classification [heuristics.hpp:19]() |
| `MIN_MBA_ARITH_OPS` | 1 | Minimum arithmetic operations for MBA classification [heuristics.hpp:20]() |
| `NUM_TEST_CASES` | 256 | Number of test cases for equivalence testing [heuristics.hpp:23]() |
| `SPECIAL_PROBABILITY` | 0.2 | Probability of using special values in testing [heuristics.hpp:15]() |

The `SPECIAL` array [heuristics.hpp:12]() contains commonly used values `{0, 1, 0xffffffffffffffff}` that are more likely to expose differences between non-equivalent expressions.

## Microcode Emulation

The microcode emulation system provides a framework for evaluating expressions with concrete values during optimization. This is essential for testing equivalence candidates and validating transformations. The `int64_emulator_t` class [equiv_class.hpp:61]() serves as the base for emulators, allowing for the evaluation of `minsn_t` objects. For details, see [Microcode Emulation](#6.2).

**Microcode Emulation Components**

```mermaid
graph TB
    subgraph "Value Representation"
        MCVAL["mcode_val_t<br/>Typed Values"]
        TRUNC["trunc()<br/>Value Truncation"]
        SEXT["sext()<br/>Sign Extension"]
        ZEXT["zext()<br/>Zero Extension"]
    end
    
    subgraph "Emulator Interface"
        BASE["int64_emulator_t<br/>Abstract Base Class"]
        GETMOPVAL["get_mop_value()<br/>Operand Evaluation"]
        MINSNVAL["minsn_value()<br/>Instruction Evaluation"]
    end
    
    subgraph "Operations Support"
        ARITH["Arithmetic Ops<br/>+, -, *, /, %"]
        LOGIC["Logical Ops<br/>&, |, ^, ~"]
        SHIFT["Shift Ops<br/><<, >>, sar"]
        COMPARE["Compare Ops<br/>==, <, >, <=, >="]
    end
    
    subgraph "Concrete Implementation"
        RANDEMU["mcode_emu_rand_vals_t<br/>Random Value Emulator"]
        HELPEREMU["equiv_class_finder_t::helper_emu_t<br/>Testcase-based Emulator"]
        BYTEMAP["byte_val_map_t<br/>Variable Storage"]
        CACHE["cache<br/>Memoization"]
    end
    
    BASE --> GETMOPVAL
    BASE --> MINSNVAL
    
    GETMOPVAL --> MCVAL
    MINSNVAL --> MCVAL
    
    MCVAL --> TRUNC
    MCVAL --> SEXT
    MCVAL --> ZEXT
    
    MCVAL --> ARITH
    MCVAL --> LOGIC
    MCVAL --> SHIFT
    MCVAL --> COMPARE
    
    RANDEMU --> BASE
    RANDEMU --> BYTEMAP
    BYTEMAP --> CACHE
    
    HELPEREMU --> BASE
    
    style BASE fill:#e1f5fe
    style MCVAL fill:#fff3e0
    style RANDEMU fill:#e8f5e8
    style HELPEREMU fill:#e8f5e8
```

Sources: [mcode_emu.hpp:22-339](), [equiv_class.hpp:61-81](), [heuristics.hpp:116-130]()

The `mcode_val_t` class [mcode_emu.hpp:22-227]() encapsulates values during emulation with proper size tracking and type-safe operations. It supports all standard arithmetic, logical, and comparison operations while maintaining size constraints.

The abstract `int64_emulator_t` class [equiv_class.hpp:61]() defines the interface for expression evaluation. Concrete implementations like `mcode_emu_rand_vals_t` [heuristics.hpp:116-130]() and `equiv_class_finder_t::helper_emu_t` [equiv_class.hpp:61-81]() provide variable value resolution. `mcode_emu_rand_vals_t` uses the `byte_val_map_t` system [heuristics.hpp:33-111]() to assign consistent random values to variables, while `helper_emu_t` uses pre-generated `testcase_t` values [equiv_class.hpp:58]().

## Oracle System

The Oracle System provides a mechanism for storing and retrieving pre-computed equivalence classes of `minsn_t` expressions. This system significantly speeds up the optimization process by allowing gooMBA to quickly look up known simplifications without re-computing them. For details, see [Oracle System](#6.3).

The core component is `equiv_class_finder_t` [equiv_class.hpp:56-163](), which manages `equiv_class_map_t` [equiv_class.hpp:24]() to store `minsn_set_t` [equiv_class.hpp:18()] (sets of equivalent `minsn_t` pointers) indexed by `func_fingerprint_t` [equiv_class.hpp:23](). Fingerprints are computed using `compute_fingerprint` [equiv_class.hpp:96-108]() based on the output behavior of an instruction across a set of `testcase_t` values [equiv_class.hpp:21]().

Oracle files are indexed by `equiv_class_idx_t` [equiv_class.hpp:178-207()], which contains `equiv_class_idx_entry_t` [equiv_class.hpp:166-176()] entries mapping fingerprints to offsets within the oracle file where the serialized `minsn_t` objects are stored.

**Oracle System Components**

```mermaid
graph TD
    subgraph "Equivalence Class Management"
        ECFINDER["equiv_class_finder_t<br/>Manages Equivalence Classes"]
        ECMAP["equiv_class_map_t<br/>Fingerprint to minsn_set_t"]
        MINSNSET["minsn_set_t<br/>Set of Equivalent minsn_t*"]
        FINGERPRINT["func_fingerprint_t<br/>Expression Fingerprint"]
    end

    subgraph "Fingerprint Computation"
        COMPFINGER["compute_fingerprint()<br/>Calculates Fingerprint"]
        OUTPUTBEHAVIOR["output_behavior_t<br/>Emulated Outputs"]
        TESTCASES["testcase_t<br/>Input Test Cases"]
        HELPEREMU["equiv_class_finder_t::helper_emu_t<br/>Testcase Emulator"]
        VARMAP["var_mapping_t<br/>Variable to Input Index"]
    end

    subgraph "Oracle File Indexing"
        ECIDX["equiv_class_idx_t<br/>Oracle File Index"]
        ECIDXENTRY["equiv_class_idx_entry_t<br/>Fingerprint & Offset"]
    end

    ECFINDER --> ECMAP
    ECMAP --> MINSNSET
    ECMAP --> FINGERPRINT

    ECFINDER --> COMPFINGER
    COMPFINGER --> OUTPUTBEHAVIOR
    COMPFINGER --> TESTCASES
    COMPFINGER --> HELPEREMU
    HELPEREMU --> VARMAP

    ECFINDER --> ECIDX
    ECIDX --> ECIDXENTRY

    style ECFINDER fill:#e1f5fe
    style FINGERPRINT fill:#fff3e0
    style ECIDX fill:#e8f5e8
```

Sources: [equiv_class.hpp:18-24](), [equiv_class.hpp:30-42](), [equiv_class.hpp:56-163](), [equiv_class.hpp:166-176](), [equiv_class.hpp:178-207]()

## Component Interaction Flow

The supporting systems work together in a coordinated flow during optimization:

**Supporting System Interaction Flow**

```mermaid
sequenceDiagram
    participant OPT as "Optimizer"
    participant HEUR as "Heuristics"
    participant EMU as "Emulator"
    participant ORACLE as "Oracle"
    participant SMT as "SMT Converter"
    
    OPT->>HEUR: is_mba(insn)
    HEUR-->>OPT: MBA classification
    
    alt MBA Expression Detected
        OPT->>ORACLE: find_candidates(insn)
        ORACLE->>ORACLE: compute_fingerprint(insn)
        ORACLE->>ORACLE: find_equiv_class(fingerprint)
        ORACLE-->>OPT: Candidate minsns (from oracle)
        
        loop For each candidate
            OPT->>HEUR: score_complexity(candidate)
            HEUR-->>OPT: Complexity score
        end
        
        OPT->>OPT: Sort by complexity
        
        loop For each candidate (best first)
            OPT->>HEUR: probably_equivalent(original, candidate)
            HEUR->>EMU: mcode_emu_rand_vals_t.minsn_value()
            EMU-->>HEUR: Test results
            HEUR-->>OPT: Equivalence probability
            
            alt Likely Equivalent
                OPT->>SMT: Convert for formal verification
                SMT-->>OPT: Z3 proof result
                
                alt Formally Verified
                    OPT->>OPT: Apply substitution
                else Verification Failed
                    OPT->>OPT: Try next candidate
                end
            else Likely Different
                OPT->>OPT: Skip candidate
            end
        end
    else Not MBA
        OPT->>OPT: Skip optimization
    end
```

Sources: [heuristics.hpp:133-141](), [mcode_emu.hpp:230-339](), [equiv_class.hpp:96-108](), [equiv_class.hpp:150-156](), [equiv_class.hpp:160-163]()

This coordinated approach ensures that expensive formal verification is only performed on candidates that pass both heuristic MBA detection and probabilistic equivalence testing, significantly improving optimization performance while maintaining correctness guarantees.

---

