<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Expansion, Optabs, and Builtins · fetched 2026-11-17 -->

# Expansion, Optabs, and Builtins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/builtins.cc](gcc/builtins.cc)
- [gcc/builtins.def](gcc/builtins.def)
- [gcc/builtins.h](gcc/builtins.h)
- [gcc/calls.cc](gcc/calls.cc)
- [gcc/config/nds32/nds32-utils.cc](gcc/config/nds32/nds32-utils.cc)
- [gcc/doc/md.texi](gcc/doc/md.texi)
- [gcc/except.cc](gcc/except.cc)
- [gcc/expmed.cc](gcc/expmed.cc)
- [gcc/expmed.h](gcc/expmed.h)
- [gcc/expr.cc](gcc/expr.cc)
- [gcc/expr.h](gcc/expr.h)
- [gcc/fold-const-call.cc](gcc/fold-const-call.cc)
- [gcc/function.cc](gcc/function.cc)
- [gcc/hwint.cc](gcc/hwint.cc)
- [gcc/hwint.h](gcc/hwint.h)
- [gcc/internal-fn.cc](gcc/internal-fn.cc)
- [gcc/internal-fn.def](gcc/internal-fn.def)
- [gcc/internal-fn.h](gcc/internal-fn.h)
- [gcc/lra-spills.cc](gcc/lra-spills.cc)
- [gcc/optabs-libfuncs.cc](gcc/optabs-libfuncs.cc)
- [gcc/optabs-libfuncs.h](gcc/optabs-libfuncs.h)
- [gcc/optabs.cc](gcc/optabs.cc)
- [gcc/optabs.def](gcc/optabs.def)
- [gcc/target-insns.def](gcc/target-insns.def)
- [gcc/testsuite/g++.dg/opt/mem-notrap-load-builtin.C](gcc/testsuite/g++.dg/opt/mem-notrap-load-builtin.C)
- [gcc/testsuite/g++.target/riscv/rvv/autovec/pr127323.C](gcc/testsuite/g++.target/riscv/rvv/autovec/pr127323.C)
- [gcc/testsuite/gcc.c-torture/compile/pr124250.c](gcc/testsuite/gcc.c-torture/compile/pr124250.c)
- [gcc/testsuite/gcc.c-torture/compile/pr124280.c](gcc/testsuite/gcc.c-torture/compile/pr124280.c)
- [gcc/testsuite/gcc.dg/builtin-bitreverse-1.c](gcc/testsuite/gcc.dg/builtin-bitreverse-1.c)
- [gcc/testsuite/gcc.dg/builtin-bitreverse-2.c](gcc/testsuite/gcc.dg/builtin-bitreverse-2.c)
- [gcc/testsuite/gcc.dg/pr122947.c](gcc/testsuite/gcc.dg/pr122947.c)
- [gcc/testsuite/gcc.dg/pr127336.c](gcc/testsuite/gcc.dg/pr127336.c)
- [gcc/testsuite/gcc.dg/torture/bitint-109.c](gcc/testsuite/gcc.dg/torture/bitint-109.c)
- [gcc/testsuite/gcc.dg/torture/pr125708-1.c](gcc/testsuite/gcc.dg/torture/pr125708-1.c)
- [gcc/testsuite/gcc.dg/torture/pr127474.c](gcc/testsuite/gcc.dg/torture/pr127474.c)
- [gcc/testsuite/gcc.dg/tree-ssa/pr86937.c](gcc/testsuite/gcc.dg/tree-ssa/pr86937.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-ccp-45.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-ccp-45.c)
- [gcc/testsuite/gcc.dg/warn-strnlen-no-nul.c](gcc/testsuite/gcc.dg/warn-strnlen-no-nul.c)
- [gcc/testsuite/gcc.target/aarch64/avoid-store-forwarding-be-2.c](gcc/testsuite/gcc.target/aarch64/avoid-store-forwarding-be-2.c)
- [gcc/testsuite/gcc.target/aarch64/pr123754.c](gcc/testsuite/gcc.target/aarch64/pr123754.c)
- [gcc/testsuite/gcc.target/aarch64/pr127445.c](gcc/testsuite/gcc.target/aarch64/pr127445.c)
- [gcc/testsuite/gcc.target/arm/divmod-order-1.c](gcc/testsuite/gcc.target/arm/divmod-order-1.c)
- [gcc/testsuite/gcc.target/arm/muldi-1.c](gcc/testsuite/gcc.target/arm/muldi-1.c)
- [gcc/testsuite/gcc.target/arm/pr71048.c](gcc/testsuite/gcc.target/arm/pr71048.c)
- [gcc/testsuite/gcc.target/avr/pr127031.c](gcc/testsuite/gcc.target/avr/pr127031.c)
- [gcc/testsuite/gcc.target/i386/bmi2-mulx-highpart-1.c](gcc/testsuite/gcc.target/i386/bmi2-mulx-highpart-1.c)
- [gcc/testsuite/gcc.target/i386/mulq-highpart.c](gcc/testsuite/gcc.target/i386/mulq-highpart.c)
- [gcc/testsuite/gcc.target/i386/pr108477.c](gcc/testsuite/gcc.target/i386/pr108477.c)
- [gcc/testsuite/gcc.target/i386/pr125708-2.c](gcc/testsuite/gcc.target/i386/pr125708-2.c)
- [gcc/testsuite/gcc.target/i386/pr126221-1.c](gcc/testsuite/gcc.target/i386/pr126221-1.c)
- [gcc/testsuite/gcc.target/i386/pr126221-2.c](gcc/testsuite/gcc.target/i386/pr126221-2.c)
- [gcc/testsuite/gcc.target/i386/pr48609-2.c](gcc/testsuite/gcc.target/i386/pr48609-2.c)
- [gcc/testsuite/gcc.target/i386/pr99668.c](gcc/testsuite/gcc.target/i386/pr99668.c)
- [gcc/testsuite/gcc.target/powerpc/pr124637.c](gcc/testsuite/gcc.target/powerpc/pr124637.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr118019-2.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr118019-2.c)
- [gcc/testsuite/gfortran.dg/pr126221.f90](gcc/testsuite/gfortran.dg/pr126221.f90)

</details>



This page details the middle-end subsystem responsible for translating GIMPLE intermediate representation into Register Transfer Language (RTL) instruction sequences. It covers the core expansion driver routines in `gcc/expr.cc` and `gcc/function.cc`, the abstract operation table (`optabs`) infrastructure, internal functions (`internal-fn.cc`), and the builtin function lowering machinery (`builtins.cc`).

---

## 1. GIMPLE-to-RTL Expansion Architecture

The transition from GIMPLE tree representation to RTL generation marks the boundary between target-independent high-level optimizations and target-dependent code generation. The expansion pass iterates over the Control Flow Graph (CFG) of a function, translating individual GIMPLE statements (`gimple *`) into RTL instruction lists (`rtx_insn *`).

The function expansion lifecycle is initialized and managed through target hooks and helper functions defined in `gcc/function.cc` and `gcc/expr.cc`. During this phase, virtual registers are mapped to pseudo-registers, stack slots are assigned for local variables via `assign_stack_local`, and control flow statements are lowered into conditional jumps and jump tables.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["pass_expand::execute"] --> B["init_expr_target"]
        B --> C["expand_function_start"]
        C --> D["gimple_expand_cfg"]
        D --> E["expand_gimple_stmt"]
        E --> F["emit_insn"]
    end
    
    sublang["Natural Language Space"]
        A_desc["Compiler Pass Entry"] --> B_desc["Initialize Target Modes"]
        B_desc --> C_desc["Set Up Stack & Frame Ptrs"]
        C_desc --> D_desc["CFG Basic Block Traversal"]
        D_desc --> E_desc["Statement Translation"]
        E_desc --> F_desc["RTL Sequence Generation"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Expansion Pipeline Bridge from GIMPLE CFG to RTL Instruction Lists.*

Sources: `gcc/expr.cc:119-206` (), `gcc/function.cc:20-74` ()

---

## 2. Operation Tables (Optabs) and Machine Descriptions

The `optabs` (operation tables) mechanism provides the bridge between high-level generic arithmetic/logical operations and the target-specific instruction patterns defined in machine description (`.md`) files.

### Optab Categories
Optabs are defined centrally in `gcc/optabs.def` and are categorized by their operand modes and libcall behaviors:
* **Conversion Optabs (`C`)**: Use two distinct modes (e.g., widening or truncation), with associated libcall entries (`gcc/optabs.def:21-23` ()).
* **Normal Optabs (`N`)**: Operate on a single mode and may have fallback libcalls (`gcc/optabs.def:22` ()).
* **Direct Optabs (`D`)**: Operate on a single mode directly without fallback libcalls (`gcc/optabs.def:23` ()).
* **Overflow Optabs (`V`)**: Similar to normal optabs but do not record their codes in `code_to_optab` (`gcc/optabs.def:24-25` ()).

### Machine Descriptions and `gen_*` Routines
Target instruction patterns (`define_insn`, `define_expand`) in `.md` files are parsed by build tools to generate C++ functions (`gen_*`) and instruction codes (`CODE_FOR_*`). When an expander executes, it queries optabs to locate the appropriate target pattern and invokes the generator to emit RTL sequences.

```mermaid
graph TD
    subcode["Code Entity Space"]
        MD["machine description .md"] -->|gen-rtl tools| GEN["insn-output.cc / insn-emit.cc"]
        GEN --> CODE["enum insn_code CODE_FOR_*"]
        GEN --> FUNC["rtx gen_*(rtx, rtx)"]
        OPTAB["optabs.def / optabs.cc"] -->|lookup| CODE
        EXP["expr.cc / optabs.cc"] -->|calls| FUNC
    end

    sublang["Natural Language Space"]
        MD_desc["Target Instruction Pattern"] --> GEN_desc["C++ Code Generator Functions"]
        CODE_desc["Unique Instruction Identifier"] --> FUNC_desc["RTL Instruction Emitter"]
        OPTAB_desc["Operation Mapping Table"] --> EXP_desc["Expression Lowering Logic"]
    end

    style MD fill:#fff,stroke:#333,stroke-width:2px
    style GEN fill:#fff,stroke:#333,stroke-width:2px
    style CODE fill:#fff,stroke:#333,stroke-width:2px
    style FUNC fill:#fff,stroke:#333,stroke-width:2px
    style OPTAB fill:#fff,stroke:#333,stroke-width:2px
    style EXP fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Optab and Machine Description Code Generation Architecture.*

Sources: `gcc/doc/md.texi:1-147` (), `gcc/optabs.def:1-135` (), `gcc/optabs.cc:74-171` ()

---

## 3. Internal Functions

Internal functions represent operations synthesized entirely by GCC that do not correspond to user-visible frontend functions or library calls. They are represented in GIMPLE via `GIMPLE_CALL` statements referencing an internal function enumeration rather than a `tree` function decl (`gcc/internal-fn.def:20-28` ()).

### Classification and Expansion
Internal functions are defined in `gcc/internal-fn.def` using categories such as:
* `DEF_INTERNAL_OPTAB_FN`: Maps directly to a direct optab based on input/output modes (`gcc/internal-fn.def:49-54` ()).
* `DEF_INTERNAL_SIGNED_OPTAB_FN`: Selects between signed and unsigned optabs based on input signedness (`gcc/internal-fn.def:93-98` ()).
* `DEF_INTERNAL_COND_FN`: Defines conditional (masked or length-predicated) operations (`gcc/internal-fn.def:135-141` ()).

During expansion, `expand_internal_call` dispatches to specific expansion handlers in `gcc/internal-fn.cc` or generic direct optab expanders.

| Macro Type in `internal-fn.def` | Target Optab Association | Example Use Case |
|---------------------------------|--------------------------|------------------|
| `DEF_INTERNAL_OPTAB_FN` | Direct Optab (`unary`, `binary`, `ternary`) | Vector operations, memory loads/stores |
| `DEF_INTERNAL_SIGNED_OPTAB_FN` | Signed/Unsigned Optab pair | Widening multiplication, conversions |
| `DEF_INTERNAL_FLT_FN` | Floating-point Math Optab | `sin`, `cos`, `sqrt` (errno-free) |
| `DEF_INTERNAL_COND_FN` | Conditional Optab (`vcond`) | Predicated/masked loop vectorization |

Sources: `gcc/internal-fn.def:20-146` (), `gcc/internal-fn.cc:65-207` ()

---

## 4. Builtin Function Machinery

Builtin functions bridge standard language library calls (such as C library routines or compiler-specific builtins like `__builtin_constant_p`) to low-level RTL expansion or constant folding.

### Folding vs. Expansion
* **Constant Folding (`fold-const-call.cc`)**: Compile-time evaluation of pure builtin functions using MPFR for floating-point arithmetic or host-wide-int operations (`gcc/fold-const-call.cc:82-141` ()).
* **RTL Expansion (`builtins.cc`)**: Complex builtins (such as `__builtin_memcpy`, `__builtin_va_start`, or target-specific instruction intrinsics) are lowered into explicit RTL sequences or libcalls via expand routines like `expand_builtin_memcpy` or `expand_builtin_va_start` (`gcc/builtins.cc:112-152` ()).

Legacy builtin simplifications are strictly separated from RTL expansion; expression folding occurs primarily via `match.pd` or `gimple-fold.cc`, while `builtins.cc` focuses on final target-dependent expansion (`gcc/builtins.cc:20-23` ()).

Sources: `gcc/builtins.cc:1-177` (), `gcc/fold-const-call.cc:1-220` ()

---

