<!-- source: DeepWiki mcp.deepwiki.com · repo mooncat-greenpy/Ghidra_GolangAnalyzerExtension · extra page Architecture-Specific Function Implementations · fetched 2026-11-16 -->

# Architecture-Specific Function Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java)

</details>



This page documents the four concrete subclasses of `GolangFunction` that handle ISA-specific register calling conventions and memory operation pattern matching: `GolangFunctionX86`, `GolangFunctionArm`, `GolangFunctionPpc`, and `GolangFunctionRiscv`. It covers the register argument arrays for each ISA, the `check_inst_builtin_reg_arg` / `check_inst_reg_arg` dispatch logic, the `runtime.duffcopy` and `runtime.duffzero` state machine implementations, and ARM-specific Thumb mode handling.

For the parent class structure and how parameters are assembled into Ghidra `VariableStorage` objects, see the broader Function Analysis and Modification description in [3.3](#3.3). For how these objects are instantiated during function table iteration, see [3.1](#3.1) and [3.2](#3.2).

---

## Class Hierarchy and Factory Dispatch

All architecture-specific classes extend `GolangFunction`. Concrete subclasses are never instantiated directly; two static factory methods on `GolangFunction` choose the correct subclass based on the target binary's architecture as reported by `GolangBinary`.

**Factory method dispatch diagram:**

```mermaid
flowchart TD
    CF["GolangFunction.create_function(go_bin, service, info, disasm_option)"]
    CCOF["GolangFunction.create_chk_copy_or_set_function(go_bin, service, func, disasm_option)"]

    CF --> X86C["GolangFunctionX86(go_bin, service, info, disasm_option)\nif go_bin.is_x86()"]
    CF --> ARMC["GolangFunctionArm(go_bin, service, info, disasm_option)\nif go_bin.is_arm()"]
    CF --> PPCC["GolangFunctionPpc(go_bin, service, info, disasm_option)\nif go_bin.is_ppc()"]
    CF --> RISCVC["GolangFunctionRiscv(go_bin, service, info, disasm_option)\nif go_bin.is_riscv()"]
    CF --> BASE["GolangFunction(go_bin, service, info, disasm_option)\nfallback"]

    CCOF --> X86D["GolangFunctionX86(go_bin, service, func, disasm_option)"]
    CCOF --> ARMD["GolangFunctionArm(go_bin, service, func, disasm_option)"]
    CCOF --> PPCD["GolangFunctionPpc(go_bin, service, func, disasm_option)"]
    CCOF --> RISCVD["GolangFunctionRiscv(go_bin, service, func, disasm_option)"]
    CCOF --> BASED["GolangFunction(go_bin, service, func, disasm_option)"]
```

- `create_function` is called for every entry in the Go function table (functab). See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:120-146]()
- `create_chk_copy_or_set_function` is called for existing Ghidra functions not found in the table, to attempt `runtime.duffcopy` / `runtime.duffzero` identification. See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:197-212]()

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:120-146](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:197-212]()

---

## Register Argument Arrays

Each subclass declares a static `reg_arg_str` array. This array defines the ordered sequence of registers used to pass integer/pointer arguments under Go's register-based calling convention (introduced in Go 1.17 for AMD64, Go 1.18 for the other ISAs).

| ISA | Class | `reg_arg_str` | Count |
|---|---|---|---|
| AMD64 | `GolangFunctionX86` | `RAX, RBX, RCX, RDI, RSI, R8, R9, R10, R11` | 9 |
| AArch64 | `GolangFunctionArm` | `x0, x1, x2, x3, x4, x5, x6, x7, x8, x9, x10, x11, x12, x13, x14, x15` | 16 |
| PowerPC64 | `GolangFunctionPpc` | `r3, r4, r5, r6, r7, r8, r9, r10, r14, r15, r16, r17` | 12 |
| RISC-V 64 | `GolangFunctionRiscv` | `a0, a1, a2, a3, a4, a5, a6, a7, s0, s1, s2, s3, s4, s5, s6, s7` | 16 |

Notes:
- PowerPC skips `r11`, `r12`, `r13`. The `reg_arg_str` array in `GolangFunctionPpc` jumps from `r10` to `r14`, reflecting the Go runtime's PPC64 register conventions.
- The base `GolangFunction` class implements `get_reg_arg_name()` returning `""` and `get_reg_arg_count()` returning `0`. Subclasses override both to expose their arrays.

`get_reg_arg_name(int arg_count)` is an index lookup into `reg_arg_str`. `get_reg_arg_count()` returns `reg_arg_str.length`. These are consumed inside `GolangFunction.init_regs_arg()` to populate the `reg_arg` list.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:25-25](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:27-27](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java:16-16](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java:16-16]()

---

## Calling Convention Detection

The base class `init_regs_arg()` drives two separate detection passes over the instructions of a function. Each pass calls an overridden hook method.

**Detection flow inside `init_regs_arg()`:**

```mermaid
flowchart TD
    START["init_regs_arg()"]
    ITER["Iterate instructions from func_addr\nwhile offset < func_addr + func_size"]
    BUILTIN["check_inst_builtin_reg_arg(inst, builtin_reg_state, builtin_reg_arg)\nISA-specific override"]
    REG["check_inst_reg_arg(inst, builtin_reg_state)\nISA-specific override"]
    DONE_ITER["End of instruction loop"]
    DECIDE["Determine which register list to use"]
    USE_BUILTIN["is_builtin_reg=true\nreg_arg = builtin_reg_arg"]
    USE_REG["is_reg_arg=true\nreg_arg = reg_arg_str[0..arg_num-1]"]
    EMPTY["reg_arg = empty list\n(stack-only or no args)"]

    START --> ITER
    ITER --> BUILTIN
    BUILTIN --> REG
    REG --> ITER
    ITER --> DONE_ITER
    DONE_ITER --> DECIDE
    DECIDE -->|"arg_num==0 && builtin_reg_arg.size>=2 && !is_reg_arg"| USE_BUILTIN
    DECIDE -->|"is_reg_arg==true"| USE_REG
    DECIDE -->|"neither"| EMPTY
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:425-467]()

### `check_inst_builtin_reg_arg` — Pre-Register-ABI Argument Detection

This method detects which registers are used as incoming arguments for functions compiled with Go's stack-based calling convention (before Go 1.17 on AMD64). It maintains a `builtin_reg_state` map tracking whether each base register has been **READ** (`REG_FLAG.READ`) or **WRITTEN** (`REG_FLAG.WRITE`). If a register is read before it has been recorded, it is treated as a function argument.

Only `GolangFunctionX86` and `GolangFunctionArm` override this method. The other ISA classes inherit the base no-op.

**X86 rules** ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:36-78]()):
- Returns `true` (signals "stop scanning") on `RET` or `JMP`.
- Skips registers involved in self-XOR (`XOR reg, reg`) — these are zero-idioms, not reads.
- Skips `PUSH` and `XCHG` input objects.
- Excludes: PC register, SP register, any register whose name contains "SP", `BP`, and `XMM15` (used as a zero register by the Go runtime).
- A register not yet in `builtin_reg_state` appearing as an input is added with `REG_FLAG.READ` and appended to `reg_arg`.
- Output registers not yet in `builtin_reg_state` are recorded with `REG_FLAG.WRITE`.

**ARM rules** ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:52-87]()):
- Returns `true` on `ret` or `b`.
- Excludes: PC register, SP register, `sp` string match, and the `lr` (link register).
- Otherwise applies the same read-before-write logic.

### `check_inst_reg_arg` — Register-ABI Activation

This method determines whether the function uses Go's register-based calling convention (Go 1.17+ on AMD64, Go 1.18+ on others). It returns a boolean; a `true` result causes `init_regs_arg()` to populate `reg_arg` from `reg_arg_str` rather than from `builtin_reg_arg`.

| Class | Version Gate | Pointer Size Gate | Logic |
|---|---|---|---|
| `GolangFunctionX86` | `>= GO_1_17_LOWEST` | `== 8` (64-bit only) | Returns `true` for non-assembly files. For `.s` assembly files: returns `true` only if instruction is `MOV [RSP+offset], reg` where `reg` is in `reg_arg_str` and not already written |
| `GolangFunctionArm` | `>= GO_1_18_LOWEST` | `== 8` | Always returns `true` when gates pass |
| `GolangFunctionPpc` | `>= GO_1_18_LOWEST` | `== 8` | Always returns `true` when gates pass |
| `GolangFunctionRiscv` | `>= GO_1_18_LOWEST` | `== 8` | Always returns `true` when gates pass |

The X86 case has additional nuance for assembly files: it scans for patterns like `MOV [RSP+disp], RAX` to confirm register argument usage, and excludes registers that have already been written to (to avoid false positives from spill code).

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:94-135](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:103-108](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java:44-50](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java:40-45]()

---

## PowerPC Stack Base Offset

`GolangFunctionPpc` also overrides `get_arg_stack_base()`:

```
@Override
int get_arg_stack_base() {
    return go_bin.get_pointer_size() * 3;
}
```

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java:40-43]().

This returns `pointer_size * 3` (24 bytes on 64-bit PPC). This offset accounts for the PPC64 ABI linkage area (back-chain, CR save, LR save slots) that precedes the first argument on the stack. The base class returns `0`, which is appropriate for x86, ARM, and RISC-V.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java:40-43](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:227-229]()

---

## ARM Thumb Mode Handling

`GolangFunctionArm` overrides `disassemble()` to set the `TMode` context register to `0` (ARM mode) before delegating to the base class disassembler. This prevents Ghidra from disassembling Go functions as Thumb instructions.

```
@Override
void disassemble() {
    Register tmode = go_bin.get_register("TMode").orElse(null);
    if (tmode != null) {
        go_bin.set_register_value(tmode, get_func_addr(), get_func_addr(), BigInteger.ZERO);
    }
    super.disassemble();
}
```

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:38-49]().

The comment in the source notes that calling `set_register_value` with a range of `(func_addr, func_addr.add(func_size))` causes a `NullPointerException` in some already-disassembled functions; therefore both start and end are set to `func_addr`.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:38-49]()

---

## `runtime.duffcopy` and `runtime.duffzero` Pattern Matching

Go's compiler can emit call-free inlined memory copy and memory zero loops using jump tables into `runtime.duffcopy` and `runtime.duffzero`. When `FunctionModifier.init_hardcode_functions()` encounters a Ghidra function not in the functab, it calls `create_chk_copy_or_set_function()`, which in turn calls the architecture-specific `check_memcopy()` and `check_memset()`.

Only `GolangFunctionX86` and `GolangFunctionArm` implement these; the PPC and RISC-V classes fall back to the base no-op (returning `false`).

### State Machine Overview

Both methods use a simple enum-based state machine walking forward from the function entry point until a return instruction is reached.

**Diagram: `check_memcopy` state machines**

```mermaid
stateDiagram-v2
    direction LR
    state "GolangFunctionX86.check_memcopy" as X86COPY {
        [*] --> GET_SRC
        GET_SRC --> ADD_SRC : "MOV tmp_reg, [SI+...]"
        ADD_SRC --> SET_DST : "ADD SI, imm"
        SET_DST --> ADD_DST : "MOV [DI+...], tmp_reg"
        ADD_DST --> GET_SRC : "ADD DI, imm"
        GET_SRC --> [*] : "RET"
    }

    state "GolangFunctionArm.check_memcopy" as ARMCOPY {
        [*] --> GET_SRC2
        GET_SRC2 --> SET_DST2 : "ldr/ldp"
        SET_DST2 --> GET_SRC2 : "str/stp"
        GET_SRC2 --> [*] : "ret"
    }
```

**Diagram: `check_memset` state machines**

```mermaid
stateDiagram-v2
    direction LR
    state "GolangFunctionX86.check_memset" as X86SET {
        [*] --> SCAN
        SCAN --> SCAN : "MOVUPS [DI+offset], XMM\nSTOSD\nLEA DI, [DI+imm]"
        SCAN --> [*] : "RET"
    }

    state "GolangFunctionArm.check_memset" as ARMSET {
        [*] --> SCAN2
        SCAN2 --> SCAN2 : "str reg, [base+offset]\nstp xzr, xzr, [base+offset]"
        SCAN2 --> [*] : "ret"
    }
```

### X86 `check_memcopy` Detail

- Registers used: `SI` (source), `DI` (destination).
- Stage `GET_SRC`: expects `MOV tmp_reg, [SI+...]`. Records `src_reg=SI`, saves the temp register name.
- Stage `ADD_SRC`: expects `ADD SI, imm`. Accumulates `imm` into `size`.
- Stage `SET_DST`: expects `MOV [DI+...], tmp_reg`. Records `dst_reg=DI` and `inner_datatype` based on register bit width (or 4 bytes for XMM).
- Stage `ADD_DST`: expects `ADD DI, imm`. Returns to `GET_SRC`.
- On success: sets `func_name` to `runtime.duffcopy_<hex_size>`, constructs `params` with two `PointerDataType` parameters mapped to `DI` and `SI`.

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:143-257]().

### X86 `check_memset` Detail

- Recognizes three instruction patterns for zeroing memory:
  - `STOSD` with `DI` as the destination.
  - `MOVUPS [DI+offset], XMM` (16-byte zero chunk).
  - `LEA DI, [DI+imm]` (advance pointer without writing).
- Tracks a `start` offset (from the first memory write) and accumulates `size`.
- On success: sets `func_name` to `runtime.duffzero_<hex_start>_<hex_size>`, constructs `params` with a destination pointer and a source value register.

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:259-372]().

### ARM `check_memcopy` Detail

- Two stages: `GET_SRC` (load via `ldr`/`ldp`) and `SET_DST` (store via `str`/`stp`).
- `ldr` handles single-register loads; `ldp` handles register-pair loads (two registers loaded simultaneously from a base+offset).
- `str`/`stp` mirror the load instructions for the destination.
- Size accumulated from scalar offset operands; for `stp` without an explicit scalar offset, 16 bytes is assumed.
- On success: `func_name` set to `runtime.duffcopy_<hex_size>`.

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:114-269]().

### ARM `check_memset` Detail

- Recognizes `str reg, [base+offset]` and `stp xzr, xzr, [base+offset]`.
- For `stp`, both source registers must be `xzr` (the AArch64 zero register).
- Size accumulated from scalar offset operands; defaults to 16 for `stp` without explicit offset.
- On success: `func_name` set to `runtime.duffzero_<hex_start>_<hex_size>`.

See [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:271-377]().

---

## Per-ISA Feature Matrix

The following table summarises which methods each class overrides and what conditions gate their behaviour.

| Feature | `GolangFunctionX86` | `GolangFunctionArm` | `GolangFunctionPpc` | `GolangFunctionRiscv` |
|---|---|---|---|---|
| `reg_arg_str` | 9 regs (RAX…R11) | 16 regs (x0…x15) | 12 regs (r3…r17) | 16 regs (a0…s7) |
| `check_inst_builtin_reg_arg` | ✓ (full scan) | ✓ (full scan) | ✗ (base no-op) | ✗ (base no-op) |
| `check_inst_reg_arg` | ✓ Go ≥ 1.17, 64-bit | ✓ Go ≥ 1.18, 64-bit | ✓ Go ≥ 1.18, 64-bit | ✓ Go ≥ 1.18, 64-bit |
| `get_arg_stack_base` | `0` (default) | `0` (default) | `pointer_size * 3` | `0` (default) |
| `disassemble` override | ✗ | ✓ (TMode = 0) | ✗ | ✗ |
| `check_memcopy` | ✓ | ✓ | ✗ | ✗ |
| `check_memset` | ✓ | ✓ | ✗ | ✗ |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionX86.java:1-373](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionArm.java:1-378](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionPpc.java:1-51](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunctionRiscv.java:1-46]()

---

