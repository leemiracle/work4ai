<!-- source: DeepWiki mcp.deepwiki.com · repo unicorn-engine/unicorn · page 3 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qemu/aarch64.h](qemu/aarch64.h)
- [qemu/arm.h](qemu/arm.h)
- [qemu/m68k.h](qemu/m68k.h)
- [qemu/mips.h](qemu/mips.h)
- [qemu/mips64.h](qemu/mips64.h)
- [qemu/mips64el.h](qemu/mips64el.h)
- [qemu/mipsel.h](qemu/mipsel.h)
- [qemu/sparc.h](qemu/sparc.h)
- [qemu/sparc64.h](qemu/sparc64.h)
- [qemu/target/arm/cpu.c](qemu/target/arm/cpu.c)
- [qemu/target/arm/cpu64.c](qemu/target/arm/cpu64.c)
- [qemu/target/i386/cpu.c](qemu/target/i386/cpu.c)
- [qemu/target/m68k/cpu.c](qemu/target/m68k/cpu.c)
- [qemu/target/mips/cpu.c](qemu/target/mips/cpu.c)
- [qemu/target/ppc/translate_init.inc.c](qemu/target/ppc/translate_init.inc.c)
- [qemu/target/riscv/cpu.c](qemu/target/riscv/cpu.c)
- [qemu/target/s390x/cpu.c](qemu/target/s390x/cpu.c)
- [qemu/target/sparc/cpu.c](qemu/target/sparc/cpu.c)
- [qemu/target/sparc/cpu.h](qemu/target/sparc/cpu.h)
- [qemu/target/tricore/cpu.c](qemu/target/tricore/cpu.c)
- [qemu/x86_64.h](qemu/x86_64.h)
- [tests/regress/mips64.py](tests/regress/mips64.py)

</details>



This page provides an overview of the CPU architectures supported by Unicorn Engine, explaining how they are implemented and how to use different architectures in your emulation tasks. For information about specific architecture interfaces, see the respective architecture-specific pages.

## Supported Architectures

Unicorn Engine supports a wide range of CPU architectures through its modular design, allowing you to emulate various hardware platforms.

```mermaid
graph TB
    subgraph "Unicorn Core"
        UnicornAPI["Unicorn API"]
        MemMgmt["Memory Management"]
        EmuCtrl["Emulation Control"]
        HookSys["Hook System"]
    end
    
    subgraph "Architecture Implementation"
        ARM["ARM/ARM64<br>(target/arm/cpu.c)"]
        X86["x86/x86_64<br>(target/i386/cpu.c)"]
        MIPS["MIPS<br>(target/mips/cpu.c)"]
        RISCV["RISC-V<br>(target/riscv/cpu.c)"]
        PPC["PowerPC<br>(target/ppc/translate_init.inc.c)"]
        SPARC["SPARC<br>(target/sparc/cpu.c)"]
        M68K["M68K<br>(target/m68k/cpu.c)"]
        TRICORE["TriCore<br>(target/tricore/cpu.c)"]
        S390X["S390X<br>(target/s390x/cpu.c)"]
    end
    
    UnicornAPI --> ARM
    UnicornAPI --> X86
    UnicornAPI --> MIPS
    UnicornAPI --> RISCV
    UnicornAPI --> PPC
    UnicornAPI --> SPARC
    UnicornAPI --> M68K
    UnicornAPI --> TRICORE
    UnicornAPI --> S390X
```

Sources: [qemu/target/arm/cpu.c:21-41](), [qemu/target/i386/cpu.c:1-50](), [qemu/target/mips/cpu.c:1-50](), [qemu/target/riscv/cpu.c:1-40](), [qemu/target/ppc/translate_init.inc.c:1-30](), [qemu/target/sparc/cpu.c:1-30](), [qemu/target/m68k/cpu.c:1-20](), [qemu/target/tricore/cpu.c:1-30](), [qemu/target/s390x/cpu.c:1-20]()

The following table summarizes the key characteristics of each supported architecture family:

| Architecture | Word Size | Endianness | Mode Constants | Child Page |
|--------------|-----------|------------|----------------|------------|
| x86 / x86_64 | 16/32/64-bit | Little | `UC_MODE_16`, `UC_MODE_32`, `UC_MODE_64` | [x86/x86_64 Architecture](#3.1) |
| ARM / ARM64 | 32/64-bit | Little/Big | `UC_MODE_ARM`, `UC_MODE_THUMB`, `UC_MODE_MCLASS` | [ARM/ARM64 Architecture](#3.2) |
| MIPS | 32/64-bit | Little/Big | `UC_MODE_MIPS32`, `UC_MODE_MIPS64` | [MIPS Architecture](#3.3) |
| Other (RISC-V, PPC, etc.) | Varies | Varies | `UC_MODE_RISCV32`, `UC_MODE_PPC64`, etc. | [Other Architectures](#3.4) |

Sources: [qemu/arm.h:11-16](), [qemu/x86_64.h:11-16](), [qemu/mips.h:11-16](), [qemu/m68k.h:11-16]()

## Architecture Implementation Pattern

Each architecture in Unicorn Engine follows a common implementation pattern. Unicorn uses an "Autogen" header system to map generic engine functions to architecture-specific implementations via the `UNICORN_ARCH_POSTFIX` macro.

```mermaid
graph LR
    subgraph "Symbol Mapping (Autogen)"
        UC_INIT["uc_init"] -- "Maps to" --> UC_INIT_ARCH["uc_init_x86_64"]
        REG_READ["reg_read"] -- "Maps to" --> REG_READ_ARCH["reg_read_arm"]
        REG_WRITE["reg_write"] -- "Maps to" --> REG_WRITE_ARCH["reg_write_mips"]
    end

    subgraph "Target Entities"
        UC_INIT_ARCH --> CPU_STATE["CPUState / CPUPPCState"]
        REG_READ_ARCH --> ENV["CPUArchState (env)"]
    end
```

Sources: [qemu/x86_64.h:5-11](), [qemu/arm.h:5-11](), [qemu/mips64.h:5-11](), [qemu/target/arm/cpu.c:31-41]()

Key components of each architecture implementation:

1. **CPU Initialization**: Logic found in `<arch>_cpu_reset` functions initializes the `env` structure. [qemu/target/arm/cpu.c:150-160]()
2. **Program Counter Management**: Handled by `<arch>_cpu_set_pc`. [qemu/target/arm/cpu.c:29-41]()
3. **Register Operations**: `reg_read` and `reg_write` macros map to target-specific accessors that manipulate the `env` state. [qemu/aarch64.h:9-10]()

## CPU Model Selection

Most architectures support multiple CPU models. You can select a specific CPU model using `uc_ctl_set_cpu_model()`. This influences feature flags like `ARM_FEATURE_V8` or `ARM_FEATURE_M`.

Example of CPU feature checking in ARM:
```c
if (arm_feature(env, ARM_FEATURE_AARCH64)) {
    env->aarch64 = 1;
    // ...
}
```
Sources: [qemu/target/arm/cpu.c:176-188](), [qemu/target/ppc/translate_init.inc.c:23-28]()

## Summary of Architectures

### x86/x86_64 Architecture
Supports 16, 32, and 64-bit modes. Includes complex features like segmentation, MSRs, and advanced instruction sets (AVX/SSE).
For details, see [x86/x86_64 Architecture](#3.1).
Sources: [qemu/x86_64.h:1-25]()

### ARM/ARM64 Architecture
Covers AArch32 (ARM/Thumb/Cortex-M) and AArch64. Includes VFP/Neon and system control coprocessors (CP15).
For details, see [ARM/ARM64 Architecture](#3.2).
Sources: [qemu/arm.h:1-25](), [qemu/target/arm/cpu.c:195-210]()

### MIPS Architecture
Supports MIPS32 and MIPS64 with both Little-Endian (`mipsel`) and Big-Endian (`mips`) variants.
For details, see [MIPS Architecture](#3.3).
Sources: [qemu/mips.h:1-10](), [qemu/mipsel.h:1-10](), [qemu/mips64el.h:1-10]()

### Other Architectures
Unicorn also provides support for:
- **PowerPC**: 32/64-bit variants with Special Purpose Registers (SPR). [qemu/target/ppc/translate_init.inc.c:44-65]()
- **SPARC**: SPARC32 and SPARC64. [qemu/sparc64.h:1-10]()
- **RISC-V**: RV32 and RV64. [qemu/target/riscv/cpu.c:1-20]()
- **M68K, S390X, TriCore**: Specialized architectures for embedded and mainframe emulation. [qemu/m68k.h:1-10](), [qemu/target/s390x/cpu.c:1-10]()

For details, see [Other Architectures](#3.4).

---

