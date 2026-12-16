<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/goomba · page 3 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goomba.cpp](goomba.cpp)
- [optimizer.hpp](optimizer.hpp)

</details>



This document provides a comprehensive overview of gooMBA's internal architecture, explaining how the plugin integrates with IDA Pro's Hex-Rays Decompiler and the relationships between its major components. It covers the plugin framework, optimization engine, expression processing pipeline, and supporting systems that enable Mixed Boolean-Arithmetic (MBA) deobfuscation.

For specific details about plugin integration mechanics, see [Plugin Integration](#3.1). For deep technical details about the optimization algorithms, see [Optimization Engine](#3.2).

## Core System Components

gooMBA is structured as a sophisticated IDA Pro plugin built around several interconnected systems that work together to identify, analyze, and simplify MBA expressions in decompiled code.

### Plugin Architecture Overview

```mermaid
graph TB
    subgraph "IDA_Pro_Environment" ["IDA Pro Environment"]
        IDA["IDA Pro/Teams"]
        SDK["Hex-Rays SDK 8.2+"]
        DECOMPILER["Hex-Rays Decompiler"]
    end
    
    subgraph "Plugin_Core" ["gooMBA Plugin Core"]
        PLUGMOD["plugin_ctx_t"]
        MAIN_CPP["goomba.cpp"]
        CONFIG["goomba.cfg"]
        ACTION_HANDLER["run_ah_t"]
    end
    
    subgraph "Optimization_Engine" ["Optimization Engine"]
        OPTIMIZER["optimizer_t"]
        OPT_HPP["optimizer.hpp"]
        INSN_OPTIMIZE["optimize_insn()"]
        INSN_RECURSE["optimize_insn_recurse()"]
    end
    
    subgraph "Expression_Processors" ["Expression Processing Systems"]
        LINEAR["linear_expr_t"]
        NONLINEAR["nonlin_expr_t"]
        LIN_CONJ["lin_conj_exprs.hpp"]
        SIMP_LIN_CONJ["simp_lin_conj_exprs.hpp"]
        EQUIV_CLASS["equiv_class_finder_t"]
    end
    
    subgraph "Verification_System" ["Formal Verification"]
        SMT_CONVERT["smt_convert.hpp"]
        Z3_SOLVER["Z3 SMT Solver"]
        PROOF_ENGINE["check_and_substitute()"]
    end
    
    IDA --> PLUGMOD
    SDK --> PLUGMOD
    DECOMPILER --> PLUGMOD
    
    PLUGMOD --> OPTIMIZER
    CONFIG --> PLUGMOD
    ACTION_HANDLER --> PLUGMOD
    
    OPTIMIZER --> LINEAR
    OPTIMIZER --> NONLINEAR
    OPTIMIZER --> LIN_CONJ
    OPTIMIZER --> SIMP_LIN_CONJ
    OPTIMIZER --> EQUIV_CLASS
    
    OPTIMIZER --> PROOF_ENGINE
    PROOF_ENGINE --> SMT_CONVERT
    SMT_CONVERT --> Z3_SOLVER
```

*Sources: [goomba.cpp:48-61](), [optimizer.hpp:26-34](), [optimizer.hpp:11-17](), [goomba.cpp:111-119]()*

### Plugin Lifecycle and Event Handling

gooMBA integrates with the Hex-Rays Decompiler through a sophisticated event-driven architecture that responds to decompilation stages and user interactions.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant PLUGMOD as "plugin_ctx_t"
    participant OPTIMIZER as "optimizer_t"
    participant CALLBACK as "callback()"
    participant ORACLE as "Oracle System"
    participant Z3 as "Z3 Solver"
    
    IDA->>PLUGMOD: "init()"
    PLUGMOD->>PLUGMOD: "install_hexrays_callback()"
    PLUGMOD->>PLUGMOD: "register_action()"
    
    IDA->>CALLBACK: "hxe_microcode event"
    CALLBACK->>PLUGMOD: "Set plugmod_active=true if auto mode"
    
    IDA->>CALLBACK: "hxe_glbopt event"
    CALLBACK->>PLUGMOD: "init_oracle()"
    PLUGMOD->>ORACLE: "Load equivalence classes"
    
    loop "For each minsn_t instruction"
        CALLBACK->>OPTIMIZER: "optimize_insn_recurse()"
        OPTIMIZER->>OPTIMIZER: "Generate candidates"
        OPTIMIZER->>Z3: "Verify equivalence"
        Z3-->>OPTIMIZER: "Proof result"
    end
    
    CALLBACK->>IDA: "MERR_LOOP if optimizations made"
    CALLBACK->>IDA: "MERR_OK if complete"
```

*Sources: [goomba.cpp:306-377](), [goomba.cpp:380-391](), [goomba.cpp:100-159](), [goomba.cpp:64-97](), [optimizer.hpp:33-34]()*

## Expression Processing Pipeline

The core of gooMBA's functionality lies in its multi-strategy approach to generating and verifying simplified candidates for MBA expressions.

### Candidate Generation Strategies

```mermaid
graph TD
    INPUT["Input: minsn_t MBA Expression"] --> DETECTION["is_mba() Detection"]
    
    DETECTION -->|"MBA Detected"| CANDIDATES["Candidate Generation"]
    DETECTION -->|"Not MBA"| SKIP["Skip Processing"]
    
    subgraph "Generation_Strategies" ["Candidate Generation Strategies"]
        LINEAR_GEN["linear_expr_t<br/>Naive Linear Guess"]
        NONLIN_GEN["nonlin_expr_t<br/>Non-linear MBA Solver"]
        ORACLE_GEN["equiv_class_finder_t<br/>Oracle Lookup"]
        SIMP_GEN["simp_lin_conj_expr_t<br/>SiMBA Algorithm"]
    end
    
    CANDIDATES --> LINEAR_GEN
    CANDIDATES --> NONLIN_GEN
    CANDIDATES --> ORACLE_GEN
    CANDIDATES --> SIMP_GEN
    
    LINEAR_GEN --> RANKING["Complexity Ranking<br/>minsn_complexity_cmptr_t"]
    NONLIN_GEN --> RANKING
    ORACLE_GEN --> RANKING
    SIMP_GEN --> RANKING
    
    RANKING --> VERIFICATION["check_and_substitute()"]
    VERIFICATION --> HEURISTIC["probably_equivalent()"]
    HEURISTIC --> Z3_VERIFY["Z3 Formal Verification"]
    Z3_VERIFY --> SUCCESS["substitute() if proven"]
    Z3_VERIFY --> NEXT["Try next candidate"]
    
    NEXT --> VERIFICATION
```

*Sources: [optimizer.hpp:32-34](), [optimizer.hpp:11-17](), [optimizer.hpp:18-23]()*

### Core Optimization Algorithm

The `optimizer_t::optimize_insn()` method implements the main optimization algorithm that orchestrates candidate generation and verification:

| Phase | Component | Purpose |
|-------|-----------|---------|
| Detection | `is_mba()` | Determine if instruction is MBA-obfuscated |
| Oracle Lookup | `equiv_classes->find_candidates()` | Generate candidates from pre-computed equivalences |
| Linear Guess | `linear_expr_t` | Generate naive linear approximation |
| SiMBA Algorithm | `simp_lin_conj_expr_t` | Apply simplified linear conjunction algorithm |
| Non-linear | `nonlin_expr_t` | Generate non-linear MBA simplifications |
| Ranking | `minsn_complexity_cmptr_t` | Sort candidates by complexity score |
| Verification | `check_and_substitute()` | Formally verify and apply best candidate |

*Sources: [optimizer.hpp:32-34](), [optimizer.hpp:11-17]()*

## Formal Verification Architecture

gooMBA ensures mathematical correctness through a robust formal verification system built on the Z3 SMT solver.

### Verification Pipeline

```mermaid
graph LR
    ORIGINAL["Original minsn_t"] --> COMPLEXITY["score_complexity()"]
    CANDIDATE["Candidate minsn_t"] --> COMPLEXITY
    
    COMPLEXITY --> HEURISTIC["probably_equivalent()"]
    HEURISTIC -->|"Likely Equivalent"| SMT_CONVERT["z3_converter_t"]
    HEURISTIC -->|"Not Equivalent"| REJECT["Reject Candidate"]
    
    SMT_CONVERT --> Z3_EXPR_ORIG["z3::expr (original)"]
    SMT_CONVERT --> Z3_EXPR_CAND["z3::expr (candidate)"]
    
    Z3_EXPR_ORIG --> Z3_SOLVER["Z3 Solver"]
    Z3_EXPR_CAND --> Z3_SOLVER
    
    Z3_SOLVER --> UNSAT["UNSAT: Proven Equivalent"]
    Z3_SOLVER --> SAT["SAT: Not Equivalent"]
    Z3_SOLVER --> UNKNOWN["UNKNOWN: Timeout"]
    
    UNSAT --> SUBSTITUTE["substitute() Apply Change"]
    SAT --> REJECT
    UNKNOWN --> TIMEOUT_POLICY["z3_assume_timeouts_correct"]
    TIMEOUT_POLICY -->|"true"| SUBSTITUTE
    TIMEOUT_POLICY -->|"false"| REJECT
```

*Sources: [optimizer.hpp:29-30](), [optimizer.hpp:31](), [optimizer.hpp:18-23]()*

## Configuration and Extensibility

The plugin supports extensive configuration through multiple mechanisms that control optimization behavior, timeouts, and feature enablement.

### Configuration System

| Configuration Source | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `goomba.cfg` | File-based configuration | `MBA_RUN_AUTOMATICALLY`, `MBA_Z3_TIMEOUT`, `MBA_ORACLE_PATH` |
| Environment Variables | Runtime control | `VD_MBA_AUTO`, `VD_MBA_SKIP_PROOFS`, `VD_MBA_LOG_PERF` |
| `optimizer_t` members | Runtime settings | `z3_timeout`, `z3_assume_timeouts_correct`, `equiv_classes` |

*Sources: [goomba.cpp:111-119](), [optimizer.hpp:29-31](), [goomba.cpp:24-28](), [goomba.cpp:50-52]()*

### Integration Points with IDA Pro

```mermaid
graph TB
    subgraph "IDA_Events" ["IDA Pro Events"]
        MICROCODE["hxe_microcode<br/>Microcode Generated"]
        GLBOPT["hxe_glbopt<br/>Global Optimization"]
        POPUP["hxe_populating_popup<br/>Context Menu"]
    end
    
    subgraph "Plugin_Responses" ["Plugin Response Handlers"]
        ACTIVATE["Set plugmod_active=true"]
        OPTIMIZE["Run optimization pass"]
        ADD_MENU["Add context menu action"]
    end
    
    subgraph "User_Actions" ["User Actions"]
        MANUAL["Manual activation"]
        AUTO["Automatic mode"]
        CONFIG_CTRL["Configuration control"]
    end
    
    MICROCODE --> ACTIVATE
    GLBOPT --> OPTIMIZE
    POPUP --> ADD_MENU
    
    MANUAL --> ACTIVATE
    AUTO --> ACTIVATE
    CONFIG_CTRL --> OPTIMIZE
```

*Sources: [goomba.cpp:306-377](), [goomba.cpp:24-28](), [goomba.cpp:49-56]()*

## Supporting Infrastructure

The architecture includes several supporting systems that enable the core functionality while maintaining performance and reliability.

### Oracle System Integration

The oracle system provides pre-computed equivalence classes for common MBA patterns, significantly improving performance for frequently encountered obfuscation patterns.

```mermaid
graph LR
    IDB_CHECK["Check for .disable_oracle file"] --> ORACLE_PATH["Get VD_MBA_ORACLE_PATH"]
    ORACLE_PATH --> FILE_LOAD["Load oracle file"]
    FILE_LOAD --> LAZY_LOADER["equiv_class_finder_lazy_t"]
    LAZY_LOADER --> OPTIMIZER["optimizer.equiv_classes"]
    
    OPTIMIZER --> FIND_CANDIDATES["find_candidates()"]
    FIND_CANDIDATES --> ORACLE_RESULTS["Pre-computed candidates"]
```

*Sources: [goomba.cpp:64-97](), [goomba.cpp:115]()*

### Error Handling and Robustness

The system includes comprehensive error handling to maintain stability during complex mathematical operations:

- **Exception Handling**: `vd_failure_t` exceptions are caught and logged.
- **Timeout Management**: Z3 solver timeouts are configurable via `z3_timeout` and handled gracefully using `z3_assume_timeouts_correct` ([optimizer.hpp:29-30]()).
- **Side Effect Detection**: Instructions with side effects are automatically skipped.
- **Verification Guards**: Multiple layers of verification prevent incorrect optimizations.

*Sources: [optimizer.hpp:29-31]()*

This architecture provides a robust, extensible foundation for MBA deobfuscation while maintaining integration with IDA Pro's decompilation pipeline and ensuring mathematical correctness through formal verification.

---

