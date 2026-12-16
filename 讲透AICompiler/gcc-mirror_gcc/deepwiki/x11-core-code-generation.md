<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Core Code Generation · fetched 2026-11-17 -->

# Core Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/config/riscv/autovec-opt.md](gcc/config/riscv/autovec-opt.md)
- [gcc/config/riscv/autovec.md](gcc/config/riscv/autovec.md)
- [gcc/config/riscv/bitmanip.md](gcc/config/riscv/bitmanip.md)
- [gcc/config/riscv/constraints.md](gcc/config/riscv/constraints.md)
- [gcc/config/riscv/genrvv-type-indexer.cc](gcc/config/riscv/genrvv-type-indexer.cc)
- [gcc/config/riscv/predicates.md](gcc/config/riscv/predicates.md)
- [gcc/config/riscv/riscv-cores.def](gcc/config/riscv/riscv-cores.def)
- [gcc/config/riscv/riscv-ext-spacemit.def](gcc/config/riscv/riscv-ext-spacemit.def)
- [gcc/config/riscv/riscv-opts.h](gcc/config/riscv/riscv-opts.h)
- [gcc/config/riscv/riscv-protos.h](gcc/config/riscv/riscv-protos.h)
- [gcc/config/riscv/riscv-string.cc](gcc/config/riscv/riscv-string.cc)
- [gcc/config/riscv/riscv-v.cc](gcc/config/riscv/riscv-v.cc)
- [gcc/config/riscv/riscv-vector-builtins-bases.cc](gcc/config/riscv/riscv-vector-builtins-bases.cc)
- [gcc/config/riscv/riscv-vector-builtins-bases.h](gcc/config/riscv/riscv-vector-builtins-bases.h)
- [gcc/config/riscv/riscv-vector-builtins-functions.def](gcc/config/riscv/riscv-vector-builtins-functions.def)
- [gcc/config/riscv/riscv-vector-builtins-types.def](gcc/config/riscv/riscv-vector-builtins-types.def)
- [gcc/config/riscv/riscv-vector-builtins.cc](gcc/config/riscv/riscv-vector-builtins.cc)
- [gcc/config/riscv/riscv-vector-builtins.h](gcc/config/riscv/riscv-vector-builtins.h)
- [gcc/config/riscv/riscv-vsetvl.cc](gcc/config/riscv/riscv-vsetvl.cc)
- [gcc/config/riscv/riscv-zicfilp.cc](gcc/config/riscv/riscv-zicfilp.cc)
- [gcc/config/riscv/riscv.cc](gcc/config/riscv/riscv.cc)
- [gcc/config/riscv/riscv.h](gcc/config/riscv/riscv.h)
- [gcc/config/riscv/riscv.md](gcc/config/riscv/riscv.md)
- [gcc/config/riscv/riscv.opt](gcc/config/riscv/riscv.opt)
- [gcc/config/riscv/riscv_vector.h](gcc/config/riscv/riscv_vector.h)
- [gcc/config/riscv/sync-rvwmo.md](gcc/config/riscv/sync-rvwmo.md)
- [gcc/config/riscv/sync-ztso.md](gcc/config/riscv/sync-ztso.md)
- [gcc/config/riscv/sync.md](gcc/config/riscv/sync.md)
- [gcc/config/riscv/tt-ascalon-d8.md](gcc/config/riscv/tt-ascalon-d8.md)
- [gcc/config/riscv/vector-iterators.md](gcc/config/riscv/vector-iterators.md)
- [gcc/config/riscv/vector.md](gcc/config/riscv/vector.md)
- [gcc/doc/riscv-mcpu.texi](gcc/doc/riscv-mcpu.texi)
- [gcc/doc/riscv-mtune.texi](gcc/doc/riscv-mtune.texi)
- [gcc/testsuite/g++.target/riscv/rvv/base/pr122448.C](gcc/testsuite/g++.target/riscv/rvv/base/pr122448.C)
- [gcc/testsuite/g++.target/riscv/zbs-branch-bext.C](gcc/testsuite/g++.target/riscv/zbs-branch-bext.C)
- [gcc/testsuite/gcc.dg/crc-builtin-const-fold-target32.c](gcc/testsuite/gcc.dg/crc-builtin-const-fold-target32.c)
- [gcc/testsuite/gcc.dg/crc-builtin-const-fold-target64.c](gcc/testsuite/gcc.dg/crc-builtin-const-fold-target64.c)
- [gcc/testsuite/gcc.dg/crc-builtin-rev-target32.c](gcc/testsuite/gcc.dg/crc-builtin-rev-target32.c)
- [gcc/testsuite/gcc.dg/crc-builtin-rev-target64.c](gcc/testsuite/gcc.dg/crc-builtin-rev-target64.c)
- [gcc/testsuite/gcc.dg/crc-builtin-target32.c](gcc/testsuite/gcc.dg/crc-builtin-target32.c)
- [gcc/testsuite/gcc.dg/crc-builtin-target64.c](gcc/testsuite/gcc.dg/crc-builtin-target64.c)
- [gcc/testsuite/gcc.target/aarch64/crc-builtin-pmul64.c](gcc/testsuite/gcc.target/aarch64/crc-builtin-pmul64.c)
- [gcc/testsuite/gcc.target/riscv/add-synthesis-3.c](gcc/testsuite/gcc.target/riscv/add-synthesis-3.c)
- [gcc/testsuite/gcc.target/riscv/and-synthesis-1.c](gcc/testsuite/gcc.target/riscv/and-synthesis-1.c)
- [gcc/testsuite/gcc.target/riscv/bitreverse-1-zbkb.c](gcc/testsuite/gcc.target/riscv/bitreverse-1-zbkb.c)
- [gcc/testsuite/gcc.target/riscv/bitreverse-2-zbkb.c](gcc/testsuite/gcc.target/riscv/bitreverse-2-zbkb.c)
- [gcc/testsuite/gcc.target/riscv/bitreverse-3-zbkb.c](gcc/testsuite/gcc.target/riscv/bitreverse-3-zbkb.c)
- [gcc/testsuite/gcc.target/riscv/crc-builtin-zbc32.c](gcc/testsuite/gcc.target/riscv/crc-builtin-zbc32.c)
- [gcc/testsuite/gcc.target/riscv/crc-builtin-zbc64.c](gcc/testsuite/gcc.target/riscv/crc-builtin-zbc64.c)
- [gcc/testsuite/gcc.target/riscv/load-zalasr.c](gcc/testsuite/gcc.target/riscv/load-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/load.c](gcc/testsuite/gcc.target/riscv/load.c)
- [gcc/testsuite/gcc.target/riscv/load32-zalasr.c](gcc/testsuite/gcc.target/riscv/load32-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/load32.c](gcc/testsuite/gcc.target/riscv/load32.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-sifive-p550.c](gcc/testsuite/gcc.target/riscv/mcpu-sifive-p550.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-sifive-p870-d.c](gcc/testsuite/gcc.target/riscv/mcpu-sifive-p870-d.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-spacemit-a100.c](gcc/testsuite/gcc.target/riscv/mcpu-spacemit-a100.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-spacemit-x60.c](gcc/testsuite/gcc.target/riscv/mcpu-spacemit-x60.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-xt-c9501fdvt.c](gcc/testsuite/gcc.target/riscv/mcpu-xt-c9501fdvt.c)
- [gcc/testsuite/gcc.target/riscv/pr108031.c](gcc/testsuite/gcc.target/riscv/pr108031.c)
- [gcc/testsuite/gcc.target/riscv/pr121982.c](gcc/testsuite/gcc.target/riscv/pr121982.c)
- [gcc/testsuite/gcc.target/riscv/pr126245-negcc.c](gcc/testsuite/gcc.target/riscv/pr126245-negcc.c)
- [gcc/testsuite/gcc.target/riscv/pr126873.c](gcc/testsuite/gcc.target/riscv/pr126873.c)
- [gcc/testsuite/gcc.target/riscv/predef-smt-1.c](gcc/testsuite/gcc.target/riscv/predef-smt-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-3.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-3.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-4.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-4.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-5.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-5.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr123910.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr123910.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr125670.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr125670.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126049.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126049.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550-2.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550-2.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127484.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127484.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127547.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127547.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/ternop/pr126932.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/ternop/pr126932.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/zvabd-1.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/zvabd-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/crc-builtin-zvbc.c](gcc/testsuite/gcc.target/riscv/rvv/base/crc-builtin-zvbc.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/intrinsic-detection.c](gcc/testsuite/gcc.target/riscv/rvv/base/intrinsic-detection.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122270-1.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122270-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-1.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-2.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-2.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122869.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122869.c)
- [gcc/testsuite/gcc.target/riscv/rvv/vsetvl/ffload-3.c](gcc/testsuite/gcc.target/riscv/rvv/vsetvl/ffload-3.c)
- [gcc/testsuite/gcc.target/riscv/rvv/xtheadvector/pr114194-rv32.c](gcc/testsuite/gcc.target/riscv/rvv/xtheadvector/pr114194-rv32.c)
- [gcc/testsuite/gcc.target/riscv/store-zalasr.c](gcc/testsuite/gcc.target/riscv/store-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/store.c](gcc/testsuite/gcc.target/riscv/store.c)
- [gcc/testsuite/gcc.target/riscv/store32-zalasr.c](gcc/testsuite/gcc.target/riscv/store32-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/xor-synthesis-2.c](gcc/testsuite/gcc.target/riscv/xor-synthesis-2.c)
- [gcc/testsuite/gcc.target/riscv/zbs-branch-bext.c](gcc/testsuite/gcc.target/riscv/zbs-branch-bext.c)

</details>



## Purpose and Scope

This page covers the core code generation infrastructure for the RISC-V backend in GCC. It describes how the backend translates RTL (Register Transfer Language) intermediate representation into RISC-V assembly code, including frame layout, calling conventions, instruction selection, address mode handling, constant materialization, and bitmanipulation/crypto extension patterns.

For RISC-V Vector Extension (RVV) code generation, see [Vector Extension (RVV)](#5.2.2). For processor-specific optimization and tuning parameters, see [ISA Extension Management and CPU Tuning](#5.2.3). For the general RTL and machine description framework, see [RTL and Machine Description System](#5.1).

---

## Code Generation Pipeline

The RISC-V backend transforms GIMPLE through RTL to assembly following GCC's standard backend pipeline, with RISC-V-specific customization at each stage (`gcc/config/riscv/riscv.cc`).

### High-Level Flow

```mermaid
graph TB
    GIMPLE["GIMPLE IR"] --> EXPAND["RTL Expansion<br/>riscv_expand_*"]
    EXPAND --> RTL["RTL IR<br/>riscv.md patterns"]
    RTL --> COMBINE["Combine Pass"]
    COMBINE --> REGALLOC["Register Allocation"]
    REGALLOC --> RELOAD["Reload/LRA"]
    RELOAD --> SCHED["Instruction Scheduling"]
    SCHED --> PROLOGUE["Prologue/Epilogue<br/>riscv_expand_prologue<br/>riscv_expand_epilogue"]
    PROLOGUE --> FINAL["Final Pass<br/>riscv_output_*"]
    FINAL --> ASM["Assembly Output"]
    
    TARGET["Target Macros<br/>riscv.h"] -.configures.-> EXPAND
    TARGET -.configures.-> REGALLOC
    TARGET -.configures.-> PROLOGUE
    
    MD["Machine Description<br/>riscv.md"] -.defines.-> RTL
    CONSTRAINTS["Constraints<br/>constraints.md"] -.validates.-> REGALLOC
    PREDICATES["Predicates<br/>predicates.md"] -.validates.-> RTL
```

**Sources:** `[gcc/config/riscv/riscv.cc:1-100]()`, `[gcc/config/riscv/riscv.md:1-50]()`

---

## Key Data Structures

### Frame Information Structure

The `riscv_frame_info` structure tracks all frame layout information for a function (`gcc/config/riscv/riscv.cc`).

```mermaid
graph TB
    subgraph "riscv_frame_info Structure"
        TOTAL["total_size<br/>poly_int64<br/>Total frame size"]
        MASK["mask<br/>unsigned int<br/>GPRs to save"]
        FMASK["fmask<br/>unsigned int<br/>FPRs to save"]
        VMASK["vmask<br/>unsigned int<br/>Vector regs to save"]
        
        GP_OFF["gp_sp_offset<br/>poly_int64<br/>GPR save area offset"]
        FP_OFF["fp_sp_offset<br/>poly_int64<br/>FPR save area offset"]
        V_OFF_TOP["v_sp_offset_top<br/>poly_int64<br/>Vector area top"]
        V_OFF_BOT["v_sp_offset_bottom<br/>poly_int64<br/>Vector area bottom"]
        
        FP_PTR["frame_pointer_offset<br/>poly_int64<br/>Virtual FP offset"]
        HARD_FP["hard_frame_pointer_offset<br/>poly_int64<br/>Hard FP offset"]
        ARG_PTR["arg_pointer_offset<br/>poly_int64<br/>Arg pointer offset"]
        
        LIBCALL["save_libcall_adjustment<br/>unsigned int<br/>Libcall adjustment"]
        ZCMP_ADJ["multi_push_adj_*<br/>unsigned int<br/>ZCMP push/pop"]
    end
```

**Sources:** `[gcc/config/riscv/riscv.cc:127-171]()`

### Machine Function Structure

The `machine_function` structure contains RISC-V-specific per-function data (`gcc/config/riscv/riscv.cc`).

| Field | Type | Purpose |
|-------|------|---------|
| `varargs_size` | `int` | Extra stack space for varargs |
| `naked_p` | `bool` | Naked function (no prologue/epilogue) |
| `interrupt_handler_p` | `bool` | Interrupt handler function |
| `interrupt_mode` | `enum riscv_privilege_levels` | Privilege level (M-mode, S-mode, etc.) |
| `far_jump_used` | `bool` | RA must be saved for far jumps |
| `frame` | `riscv_frame_info` | Frame layout information |
| `mode_sw_info` | `mode_switching_info` | FRM rounding mode state |

**Sources:** `[gcc/config/riscv/riscv.cc:196-224]()`

### Address Classification

The `riscv_address_info` structure classifies addressing modes (`gcc/config/riscv/riscv-protos.h`).

```mermaid
graph LR
    ADDR["riscv_address_info"] --> TYPE["type<br/>riscv_address_type"]
    ADDR --> REG["reg<br/>Base register"]
    ADDR --> OFFSET["offset<br/>Offset/Index"]
    ADDR --> SYM["symbol_type<br/>Symbol type"]
    ADDR --> SHIFT["shift<br/>Shift amount"]
    
    TYPE --> REG_TYPE["ADDRESS_REG<br/>reg + const offset"]
    TYPE --> REG_REG["ADDRESS_REG_REG<br/>reg + reg"]
    TYPE --> REG_UREG["ADDRESS_REG_UREG<br/>reg + zero-ext reg"]
    TYPE --> REG_WB["ADDRESS_REG_WB<br/>reg + imm writeback"]
    TYPE --> LO_SUM["ADDRESS_LO_SUM<br/>hi/lo split"]
    TYPE --> CONST_INT["ADDRESS_CONST_INT<br/>Small constant"]
    TYPE --> SYM_TYPE["ADDRESS_SYMBOLIC<br/>Symbol reference"]
```

**Sources:** `[gcc/config/riscv/riscv-protos.h:66-103]()`

---

## Bitmanipulation and Extension Patterns

The RISC-V backend provides comprehensive support for standard architecture extensions via dedicated machine description files such as `bitmanip.md` and helper routines in `riscv-string.cc`.

### Bitmanip Extension (`Zba`, `Zbb`, `Zbs`)
Patterns in `bitmanip.md` optimize shift-add operations (`sh1add`, `sh2add`, `sh3add`, `sh1add.uw`, etc.) and zero-extensions (`_zero_extendsidi2_bitmanip`) (`gcc/config/riscv/bitmanip.md`).

```mermaid
graph TB
    BITMANIP["Bitmanip Patterns<br/>bitmanip.md"] --> ZBA["Zba Extension<br/>sh1add, sh2add, sh3add<br/>shadd.uw"]
    BITMANIP --> ZBB["Zbb Extension<br/>orc.b, clz, ctz, rev8"]
    BITMANIP --> ZBS["Zbs Extension<br/>bset, bclr, bext"]
    
    ZBA --> OPT1["Combine add/shift<br/>shNadd instructions"]
    ZBB --> OPT2["String optimizations<br/>emit_strcmp_scalar_compare_word"]
    ZBS --> OPT3["Single-bit testing<br/>bext/bseti generation"]
```

**Sources:** `[gcc/config/riscv/bitmanip.md:1-125]()`, `[gcc/config/riscv/riscv-string.cc:156-202]()`

---

## Frame Layout and Stack Management

### Frame Structure

The RISC-V frame layout follows a specific organization from high to low addresses (`gcc/config/riscv/riscv.cc`).

```mermaid
graph TB
    subgraph "Stack Frame Layout"
        direction TB
        HIGH["High Address"]
        
        CALLER["Caller's Frame"]
        OUTGOING["Outgoing Arguments<br/>For callees"]
        
        LOCALS["Local Variables<br/>Spills, Temporaries"]
        
        SAVE_AREA["Register Save Area"]
        GPR["GPR Save Area<br/>gp_sp_offset"]
        FPR["FPR Save Area<br/>fp_sp_offset"]
        VEC["Vector Save Area<br/>v_sp_offset_*"]
        
        VARARGS["Varargs Save Area<br/>varargs_size"]
        
        SP["SP → Stack Pointer"]
        
        LOW["Low Address"]
    end
    
    HIGH --> CALLER --> OUTGOING --> LOCALS --> SAVE_AREA
    SAVE_AREA --> GPR --> FPR --> VEC --> VARARGS --> SP --> LOW
```

**Sources:** `[gcc/config/riscv/riscv.cc:127-171]()`

---

## Calling Convention (ABI)

RISC-V defines register usage and argument passing conventions in `gcc/config/riscv/riscv.h` and `gcc/config/riscv/riscv.cc`. Arguments are assigned to integer registers (`a0`-`a7`), floating-point registers (`fa0`-`fa7`), vector registers (`v8`-`v23`), or the stack depending on the active ABI (`ilp32`, `lp64`, etc.).

**Sources:** `[gcc/config/riscv/riscv.h:615-700]()`, `[gcc/config/riscv/riscv.cc:360-393]()`

---

## Symbol References and Code Models

Symbol references are classified via `riscv_classify_symbolic_expression()` in `riscv.cc` into absolute, PC-relative (`SYMBOL_PCREL`), GOT displacement (`SYMBOL_GOT_DISP`), and various TLS types (`SYMBOL_TLS_LE`, `SYMBOL_TLS_IE`, `SYMBOL_TLS_GD`, `SYMBOL_TLSDESC`) (`gcc/config/riscv/riscv.cc`). Large addresses are split into upper and lower components (`auipc` / `lui` followed by `addi`) to fit within RISC-V 12-bit immediate constraints.

**Sources:** `[gcc/config/riscv/riscv.cc:1600-1800]()`, `[gcc/config/riscv/riscv-protos.h:29-40]()`

---

## Sources
- `[gcc/config/riscv/riscv.cc:1-215]()`
- `[gcc/config/riscv/riscv.md:1-185]()`
- `[gcc/config/riscv/riscv-protos.h:66-103]()`
- `[gcc/config/riscv/bitmanip.md:1-125]()`
- `[gcc/config/riscv/riscv-string.cc:156-202]()`

---

