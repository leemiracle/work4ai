<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · extra page Code Mangling and Clean Calls · fetched 2026-11-16 -->

# Code Mangling and Clean Calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/arch/aarch64/aarch64.asm](core/arch/aarch64/aarch64.asm)
- [core/arch/aarch64/asm_offsetsx.h](core/arch/aarch64/asm_offsetsx.h)
- [core/arch/aarch64/clean_call_opt.c](core/arch/aarch64/clean_call_opt.c)
- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarch64/mangle_aarch64.h](core/arch/aarch64/mangle_aarch64.h)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/arm.asm](core/arch/arm/arm.asm)
- [core/arch/arm/asm_offsetsx.h](core/arch/arm/asm_offsetsx.h)
- [core/arch/arm/clean_call_opt.c](core/arch/arm/clean_call_opt.c)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/asm_defines.asm](core/arch/asm_defines.asm)
- [core/arch/asm_offsets.c](core/arch/asm_offsets.c)
- [core/arch/asm_offsets.h](core/arch/asm_offsets.h)
- [core/arch/clean_call_opt_shared.c](core/arch/clean_call_opt_shared.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/riscv64/riscv64.asm](core/arch/riscv64/riscv64.asm)
- [core/arch/x86/clean_call_opt.c](core/arch/x86/clean_call_opt.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/arch/x86/x86.asm](core/arch/x86/x86.asm)
- [core/drlibc/drlibc_notdr_saferead.c](core/drlibc/drlibc_notdr_saferead.c)
- [core/drlibc/drlibc_xarch.asm](core/drlibc/drlibc_xarch.asm)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/translate.c](core/translate.c)
- [suite/tests/client-interface/cleancall-opt-1.c](suite/tests/client-interface/cleancall-opt-1.c)
- [suite/tests/client-interface/cleancall-opt-1.dll.c](suite/tests/client-interface/cleancall-opt-1.dll.c)
- [suite/tests/client-interface/cleancall-opt-shared.h](suite/tests/client-interface/cleancall-opt-shared.h)
- [suite/tests/client-interface/inline.c](suite/tests/client-interface/inline.c)
- [suite/tests/client-interface/inline.dll.c](suite/tests/client-interface/inline.dll.c)
- [suite/tests/client-interface/inline.template](suite/tests/client-interface/inline.template)
- [suite/tests/common/nzcv.c](suite/tests/common/nzcv.c)
- [suite/tests/common/nzcv.expect](suite/tests/common/nzcv.expect)

</details>



## Purpose and Scope

This document describes DynamoRIO's code mangling system and clean call mechanism. **Code mangling** is the process of transforming application instructions so they execute correctly within DynamoRIO's code cache, handling control flow redirection, register conflicts, and context preservation. **Clean calls** are a mechanism that allows instrumentation code to call arbitrary functions with full register state preservation and stack switching.

For information about the instruction representation used during mangling, see [Instruction Representation (IR)](3.2.1). For broader instrumentation framework concepts, see [Client API and Event Model](3.1).

## Code Mangling Overview

Code mangling transforms application instructions to execute correctly in the code cache. The mangling process handles several critical operations:

- **Control Transfer Instructions (CTIs)**: Branches, calls, and returns must be redirected to code cache addresses or exit stubs.
- **Register Conflicts**: Application code may use registers that DynamoRIO reserves (e.g., stolen register on ARM/AArch64).
- **Memory References**: Some memory operations require special handling for transparency (e.g., rip-relative addressing on x64).
- **System Calls**: System call instructions must be intercepted and processed via routines like `emit_syscall_routines` [core/arch/arch.c:104-105]().
- **Self-Modifying Code**: Requires sandboxing and special handling to maintain cache consistency [core/arch/emit_utils_shared.c:43-45]().

### Mangling Flow and Code Entities

```mermaid
graph TB
    subgraph "Mangling Pipeline"
        APP_CODE["Application Instructions"]
        DECODE["Decode: decode_next_pc()"]
        MANGLE["Mangle: mangle_trace() / mangle_arch()"]
        ENCODE["Encode: instr_encode()"]
        
        APP_CODE --> DECODE
        DECODE --> MANGLE
        MANGLE --> ENCODE
    end
    
    subgraph "Mangling Logic"
        direction TB
        MANGLE_SHARED["mangle_shared.c"]
        MANGLE_X86["x86/mangle.c"]
        MANGLE_ARM["aarchxx/mangle.c"]
        
        MANGLE --> MANGLE_SHARED
        MANGLE_SHARED --> MANGLE_X86
        MANGLE_SHARED --> MANGLE_ARM
    end
    
    subgraph "Exit Mechanisms"
        DIRECT_EXIT["Direct Exit Stub: STUB_DIRECT_SIZE"]
        INDIRECT_EXIT["Indirect Exit Stub: STUB_INDIRECT_SIZE"]
        FCACHE_RETURN["fcache_return routine"]
        
        MANGLE_SHARED --> DIRECT_EXIT
        MANGLE_SHARED --> INDIRECT_EXIT
        DIRECT_EXIT --> FCACHE_RETURN
        INDIRECT_EXIT --> FCACHE_RETURN
    end
```
Sources: [core/arch/interp.c:97-98](), [core/arch/mangle_shared.c:40-42](), [core/arch/emit_utils_shared.c:121-144]()

## Clean Call Mechanism

Clean calls enable instrumentation code to call arbitrary functions while preserving complete application state. The mechanism performs context switching between application and DynamoRIO execution contexts.

### Core Components

```mermaid
graph LR
    subgraph "Clean Call Sequence"
        APP_STATE["Application Execution"]
        PREPARE["prepare_for_clean_call()"]
        CALL["Instrumentation Function"]
        CLEANUP["cleanup_after_clean_call()"]
        
        APP_STATE --> PREPARE
        PREPARE --> CALL
        CALL --> CLEANUP
        CLEANUP --> APP_STATE
    end
    
    subgraph "State Management"
        TLS_SPILL["spill_state_t (TLS slots)"]
        DSTACK["dcontext_t.dstack"]
        MCONTEXT["priv_mcontext_t on Stack"]
        
        PREPARE --> TLS_SPILL
        PREPARE --> DSTACK
        PREPARE --> MCONTEXT
    end
```

The key functions are:
- **`prepare_for_clean_call()`** at [core/arch/mangle_shared.c:193-346]() - Saves application state.
- **`cleanup_after_clean_call()`** at [core/arch/mangle_shared.c:348-445]() - Restores application state.

Sources: [core/arch/mangle_shared.c:59-445](), [core/arch/arch_exports.h:81-83]()

### Context Switching Process

The `prepare_for_clean_call()` function performs these operations in sequence:

1. **Stack Switch**: Saves application XSP and loads DynamoRIO stack pointer from `dstack_OFFSET` [core/arch/mangle_shared.c:92-94]().
2. **Register Save**: Pushes registers in `priv_mcontext_t` order. On x86, this uses `insert_push_all_registers` [core/arch/x86/mangle.c:141-145]().
3. **SIMD Register Save**: Conditionally saves SIMD registers if `clean_call_needs_simd()` returns true [core/arch/mangle_shared.c:133-139]().
4. **Stack Alignment**: Ensures ABI-required stack alignment via `get_ABI_stack_alignment()` [core/arch/mangle_shared.c:66-67]().
5. **Flag Clearing**: Clears flags for the callee via `insert_clear_eflags()` [core/arch/x86/mangle.c:113-129]().

Sources: [core/arch/mangle_shared.c:193-346](), [core/arch/x86/mangle.c:141-232]()

### Register Preservation Strategy

DynamoRIO uses different strategies per architecture to preserve registers:

| Architecture | GPR Save Mechanism | SIMD Save |
|--------------|-------------------|-----------|
| **x86-32** | `pusha` [core/arch/x86/mangle.c:156-158]() | `movups/vmovdqu` |
| **x86-64** | Individual `push` [core/arch/x86/mangle.c:153-155]() | `movdqu/vmovdqu` |
| **AArch64** | `stp` pairs [core/arch/aarchxx/mangle.c:147-150]() | `stp` (V regs) |
| **ARM** | `stm` or `str` [core/arch/arm/emit_utils.c:119-121]() | `vstr` |

On x86, preservation of SIMD registers (XMM/YMM/ZMM) is conditional. AVX-512 support is tracked via `d_r_avx512_code_in_use` [core/arch/arch.c:93-94]().

Sources: [core/arch/mangle_shared.c:133-139](), [core/arch/x86/mangle.c:141-290](), [core/arch/aarchxx/mangle.c:112-288]()

## Key Data Structures

### clean_call_info_t

The `clean_call_info_t` structure controls clean call optimization:

| Field | Purpose |
|-------|---------|
| `num_simd_skip` | Number of SIMD registers to skip saving [core/arch/mangle_shared.c:136-137]() |
| `num_regs_skip` | Number of GPRs to skip saving [core/arch/mangle_shared.c:158-159]() |
| `skip_save_flags` | Whether to skip saving EFLAGS/NZCV [core/arch/mangle_shared.c:154-155]() |
| `preserve_mcontext` | Whether full mcontext preservation is needed [core/arch/mangle_shared.c:135]() |

Sources: [core/arch/mangle_shared.c:59-160](), [core/arch/arch_exports.h:81-83]()

### spill_state_t

The `spill_state_t` structure defines TLS slots for register spilling:

```mermaid
classDiagram
    class spill_state_t {
        +reg_t xax / r0
        +reg_t xbx / r1
        +reg_t xcx / r2
        +reg_t xdx / r3
        +reg_t r4 / r5 (AArchXX/RISCV)
        +reg_t reg_stolen
        +dcontext_t dcontext
    }
    class local_state_t {
        +spill_state_t spill
    }
    class local_state_extended_t {
        +spill_state_t spill
        +table_stat_state_t stats
    }
    local_state_t --|> spill_state_t
    local_state_extended_t --|> spill_state_t
```
Sources: [core/arch/arch_exports.h:150-209]()

## Architecture-Specific Implementations

### ARM/AArch64 and Stolen Register Handling

ARM and AArch64 architectures reserve a "stolen register" (e.g., `r10` on ARM) for TLS access [core/arch/arm/emit_utils.c:60-61](). 
- Mangling must ensure application uses of the stolen register are redirected to a TLS slot: `TLS_REG_STOLEN_SLOT` [core/arch/arch.c:119-121]().
- AArch64 utilizes `stp` (Store Pair) for saving registers during clean calls [core/arch/aarchxx/mangle.c:147-150]().
- SVE (Scalable Vector Extension) registers are saved using `STR` with vector length multipliers [core/arch/aarchxx/mangle.c:78-80]().

Sources: [core/arch/arch.c:108-121](), [core/arch/aarchxx/mangle.c:75-150](), [core/arch/arm/emit_utils.c:114-131]()

### Indirect Branch Lookup (IBL) Routines

IBL routines are generated code used to perform fast hashtable lookups for indirect branches in the cache.
- Branch types include `IBL_RETURN`, `IBL_INDCALL`, and `IBL_INDJMP` [core/arch/arch_exports.h:84-96]().
- Lookups use `lookup_table_access_t` which contains the `hash_mask` and `lookuptable` pointer [core/arch/arch_exports.h:114-117]().
- These routines are emitted via `emit_ibl_routines()` [core/arch/arch.c:98-101]().

Sources: [core/arch/arch_exports.h:84-137](), [core/arch/arch.c:98-101]()

## System Call Interception

System calls are mangled to redirect execution to DynamoRIO's syscall handling routines.
- Methods include `SYSCALL_METHOD_SYSENTER`, `SYSCALL_METHOD_INT`, and others [core/arch/arch.c:82-83]().
- The `do_syscall` routine in `generated_code_t` is the target for mangled syscall instructions [core/arch/arch.c:170-171]().
- On Windows, routines like `shared_syscall` and `unlinked_shared_syscall` are used [core/arch/arch.c:158-161]().

Sources: [core/arch/arch.c:82-105](), [core/arch/arch.c:158-171]()

## Fault Translation

When a fault occurs in the code cache, DynamoRIO must translate the cache PC back to an application PC.
- `translate_walk_t` tracks the state of the translation process [core/translate.c:74-102]().
- It accounts for `xsp_adjust` caused by mangling-inserted pushes/pops [core/translate.c:91]().
- It tracks register spills via `reg_spill_offs` to restore application state [core/translate.c:85]().

Sources: [core/translate.c:59-102](), [core/translate.c:117-141]()

---

