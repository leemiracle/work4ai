<!-- source: DeepWiki mcp.deepwiki.com · repo capstone-engine/capstone · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog](ChangeLog)
- [MCInst.c](MCInst.c)
- [MCInst.h](MCInst.h)
- [Mapping.c](Mapping.c)
- [Mapping.h](Mapping.h)
- [SStream.c](SStream.c)
- [SStream.h](SStream.h)
- [arch/AArch64/AArch64InstPrinter.c](arch/AArch64/AArch64InstPrinter.c)
- [arch/AArch64/AArch64InstPrinter.h](arch/AArch64/AArch64InstPrinter.h)
- [arch/AArch64/AArch64Mapping.c](arch/AArch64/AArch64Mapping.c)
- [arch/AArch64/AArch64Mapping.h](arch/AArch64/AArch64Mapping.h)
- [arch/ARM/ARMBaseInfo.h](arch/ARM/ARMBaseInfo.h)
- [arch/ARM/ARMInstPrinter.c](arch/ARM/ARMInstPrinter.c)
- [arch/ARM/ARMInstPrinter.h](arch/ARM/ARMInstPrinter.h)
- [arch/ARM/ARMMapping.c](arch/ARM/ARMMapping.c)
- [arch/ARM/ARMMapping.h](arch/ARM/ARMMapping.h)
- [arch/Mips/MipsMapping.h](arch/Mips/MipsMapping.h)
- [arch/SystemZ/SystemZMapping.h](arch/SystemZ/SystemZMapping.h)
- [arch/TriCore/TriCoreDisassembler.c](arch/TriCore/TriCoreDisassembler.c)
- [arch/TriCore/TriCoreDisassembler.h](arch/TriCore/TriCoreDisassembler.h)
- [arch/TriCore/TriCoreGenAsmWriter.inc](arch/TriCore/TriCoreGenAsmWriter.inc)
- [arch/TriCore/TriCoreGenCSFeatureName.inc](arch/TriCore/TriCoreGenCSFeatureName.inc)
- [arch/TriCore/TriCoreGenCSMappingInsn.inc](arch/TriCore/TriCoreGenCSMappingInsn.inc)
- [arch/TriCore/TriCoreGenCSMappingInsnName.inc](arch/TriCore/TriCoreGenCSMappingInsnName.inc)
- [arch/TriCore/TriCoreGenCSMappingInsnOp.inc](arch/TriCore/TriCoreGenCSMappingInsnOp.inc)
- [arch/TriCore/TriCoreGenDisassemblerTables.inc](arch/TriCore/TriCoreGenDisassemblerTables.inc)
- [arch/TriCore/TriCoreGenInstrInfo.inc](arch/TriCore/TriCoreGenInstrInfo.inc)
- [arch/TriCore/TriCoreGenRegisterInfo.inc](arch/TriCore/TriCoreGenRegisterInfo.inc)
- [arch/TriCore/TriCoreInstPrinter.c](arch/TriCore/TriCoreInstPrinter.c)
- [arch/TriCore/TriCoreMapping.c](arch/TriCore/TriCoreMapping.c)
- [arch/TriCore/TriCoreMapping.h](arch/TriCore/TriCoreMapping.h)
- [arch/TriCore/TriCoreModule.c](arch/TriCore/TriCoreModule.c)
- [arch/X86/X86ATTInstPrinter.c](arch/X86/X86ATTInstPrinter.c)
- [arch/X86/X86Disassembler.c](arch/X86/X86Disassembler.c)
- [arch/X86/X86DisassemblerDecoder.c](arch/X86/X86DisassemblerDecoder.c)
- [arch/X86/X86DisassemblerDecoder.h](arch/X86/X86DisassemblerDecoder.h)
- [arch/X86/X86IntelInstPrinter.c](arch/X86/X86IntelInstPrinter.c)
- [arch/X86/X86Mapping.c](arch/X86/X86Mapping.c)
- [arch/X86/X86Mapping.h](arch/X86/X86Mapping.h)
- [bindings/java/capstone/M680x_const.java](bindings/java/capstone/M680x_const.java)
- [bindings/java/capstone/M68k_const.java](bindings/java/capstone/M68k_const.java)
- [bindings/java/capstone/Sparc_const.java](bindings/java/capstone/Sparc_const.java)
- [bindings/ocaml/m680x_const.ml](bindings/ocaml/m680x_const.ml)
- [bindings/ocaml/m68k_const.ml](bindings/ocaml/m68k_const.ml)
- [bindings/ocaml/sparc_const.ml](bindings/ocaml/sparc_const.ml)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [bindings/python/capstone/m68k_const.py](bindings/python/capstone/m68k_const.py)
- [bindings/python/capstone/sparc_const.py](bindings/python/capstone/sparc_const.py)
- [bindings/python/capstone/xtensa_const.py](bindings/python/capstone/xtensa_const.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cs_simple_types.h](cs_simple_types.h)
- [cstool/cstool.c](cstool/cstool.c)
- [cstool/cstool_tricore.c](cstool/cstool_tricore.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/arm.h](include/capstone/arm.h)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [include/capstone/tricore.h](include/capstone/tricore.h)
- [pkgconfig.mk](pkgconfig.mk)
- [suite/auto-sync/ARCHITECTURE.md](suite/auto-sync/ARCHITECTURE.md)
- [suite/auto-sync/README.md](suite/auto-sync/README.md)
- [suite/auto-sync/RefactorGuide.md](suite/auto-sync/RefactorGuide.md)
- [suite/auto-sync/intro.md](suite/auto-sync/intro.md)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)
- [tests/unit/include/unit_test.h](tests/unit/include/unit_test.h)
- [tests/unit/sstream.c](tests/unit/sstream.c)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts within the Capstone disassembly engine. It aims to provide an onboarding engineer with a comprehensive understanding of the terminology used throughout the project, including Capstone API types, internal abstractions, build flags, architecture terminology, and concepts related to the Auto-Sync system.

## Capstone API Types

### `cs_arch`
An enumeration representing the supported CPU architectures in Capstone.
Sources: [include/capstone/capstone.h:200-230](), [cstool/cstool.c:244-248]()

### `cs_mode`
A bitmask enumeration defining various modes for disassembly, such as endianness, bit width (16-bit, 32-bit, 64-bit), and architecture-specific features (e.g., ARM Thumb mode, MIPS16). These modes are combined to specify the exact disassembly context.
Sources: [include/capstone/capstone.h:232-340](), [cstool/cstool.c:43-241]()

### `cs_opt_type`
An enumeration for various options that can be set via `cs_option()`. These options control aspects like syntax, detail mode, memory allocation, and skipping data.
Sources: [include/capstone/capstone.h:342-360]()

### `cs_opt_value`
An enumeration for the values associated with `cs_opt_type` options. For example, `CS_OPT_SYNTAX` can take values like `CS_OPT_SYNTAX_INTEL` or `CS_OPT_SYNTAX_ATT`.
Sources: [include/capstone/capstone.h:362-390](), [cstool/cstool.c:26-78]()

### `cs_err`
An enumeration for error codes returned by Capstone API functions. `CS_ERR_OK` indicates success, while other values represent specific error conditions like memory allocation failure (`CS_ERR_MEM`) or invalid handle (`CS_ERR_HANDLE`).
Sources: [include/capstone/capstone.h:392-410]()

### `cs_insn`
The public structure representing a disassembled instruction. It contains fields for the instruction's ID, address, size, mnemonic, operands, and a pointer to `cs_detail` if detail mode is enabled.
Sources: [include/capstone/capstone.h:412-422]()

### `cs_detail`
A structure providing detailed information about an instruction, accessible when `CS_OPT_DETAIL` is enabled. It includes implicit registers read/written, instruction groups, and architecture-specific operand details.
Sources: [include/capstone/capstone.h:424-430]()

### `cs_struct`
The internal handle structure for a Capstone instance. It stores the architecture, mode, options, and pointers to architecture-specific disassembler and instruction printer functions. This structure is returned by `cs_open()` and passed to other API functions.
Sources: [cs.c:83-91](), [cs_priv.h:100-120]()

## Internal Abstractions

### `MCInst`
An internal representation of a machine instruction, derived from LLVM's `MCInst`. It holds the instruction's opcode and a list of `MCOperand` objects. This is a core data structure passed between the disassembler and the instruction printer.
Sources: [MCInst.h:30-35]()

### `MCOperand`
An internal representation of an instruction operand, derived from LLVM's `MCOperand`. It can represent a register, an immediate value, or an expression.
Sources: [MCInst.h:37-42]()

### `SStream`
A utility structure for string manipulation, used by instruction printers to format the assembly output. It provides functions for concatenating strings and printing various data types.
Sources: [SStream.h:20-25](), [SStream.c:20-25]()

### `Mapping`
A module responsible for mapping internal instruction details (like registers and instruction groups) to the public `cs_detail` structure. Each architecture has its own mapping implementation.
Sources: [Mapping.h:18-23](), [Mapping.c:18-23]()

### `MCRegisterInfo`
An internal abstraction for register information, derived from LLVM. It provides methods to query register names and other properties.
Sources: [cs.c:17](), [arch/X86/X86IntelInstPrinter.c:44]()

### `InternalInstruction`
An internal structure used by the X86 disassembler to hold decoded instruction attributes and operands before they are translated into an `MCInst`.
Sources: [arch/X86/X86Disassembler.c:133-138]()

### `ModRMDecision`
A structure used in the X86 decoding tables to determine which instruction corresponds to a given ModR/M byte value.
Sources: [arch/X86/X86DisassemblerDecoder.h:39-42]()

### `OpcodeDecision`
A structure used in the X86 decoding tables to map an opcode to a set of `ModRMDecision` structures, based on the instruction context.
Sources: [arch/X86/X86DisassemblerDecoder.h:47-50]()

### `ContextDecision`
A structure used in the X86 decoding tables to map an instruction context (set of attributes) to an `OpcodeDecision` structure.
Sources: [arch/X86/X86DisassemblerDecoder.h:55-58]()

### `cs_arch_config`
A structure used internally in `cs.c` to store pointers to architecture-specific initialization and option-handling functions, along with a bitmask of disallowed modes.
Sources: [cs.c:83-91]()

#### Internal Abstractions Diagram

```mermaid
graph TD
    A[Capstone API] --> B(cs_struct);
    B --> C(cs_insn);
    C --> D(cs_detail);
    B --> E(MCInst);
    E --> F(MCOperand);
    E --> G(SStream);
    E --> H(Mapping);
    E --> I(MCRegisterInfo);

    subgraph "Capstone Core"
        B; C; D;
    end

    subgraph "Internal LLVM-derived"
        E; F; G; H; I;
    end

    subgraph "X86 Specific Decoding"
        J(InternalInstruction);
        K(ModRMDecision);
        L(OpcodeDecision);
        M(ContextDecision);
    end

    E -- "Decoded by" --> J;
    J -- "Uses" --> K;
    J -- "Uses" --> L;
    J -- "Uses" --> M;
    L -- "Contains" --> K;
    M -- "Contains" --> L;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
    style G fill:#bfb,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
    style J fill:#fbb,stroke:#333,stroke-width:2px
    style K fill:#fbb,stroke:#333,stroke-width:2px
    style L fill:#fbb,stroke:#333,stroke-width:2px
    style M fill:#fbb,stroke:#333,stroke-width:2px
```
Sources: [include/capstone/capstone.h:412-430](), [cs_priv.h:100-120](), [MCInst.h:30-42](), [SStream.h:20-25](), [Mapping.h:18-23](), [cs.c:17](), [arch/X86/X86IntelInstPrinter.c:44](), [arch/X86/X86Disassembler.c:133-138](), [arch/X86/X86DisassemblerDecoder.h:39-58]()

## Build Flags

### `CAPSTONE_BUILD_SHARED_LIBS`
CMake option to control whether to build Capstone as a shared library. Defaults to `OFF`.
Sources: [CMakeLists.txt:70]()

### `CAPSTONE_BUILD_STATIC_LIBS`
CMake option to control whether to build Capstone as a static library. Defaults to `ON`.
Sources: [CMakeLists.txt:71]()

### `CAPSTONE_BUILD_STATIC_MSVC_RUNTIME`
CMake option (Windows only) to embed the static MSVC runtime. Automatically set to `ON` if `CAPSTONE_BUILD_SHARED_LIBS` is `ON`.
Sources: [CMakeLists.txt:72]()

### `CAPSTONE_BUILD_MACOS_THIN`
CMake option to disable universal2 builds on macOS, resulting in a "thin" binary for a single architecture. Defaults to `OFF`.
Sources: [CMakeLists.txt:73]()

### `CAPSTONE_BUILD_DIET`
CMake option to build Capstone in "diet" mode. This reduces the library size by omitting certain features, such as instruction printing and some detail information. When enabled, the `CAPSTONE_DIET` preprocessor macro is defined.
Sources: [CMakeLists.txt:74](), [CMakeLists.txt:142-144](), [cs.c:52-54]()

### `CAPSTONE_BUILD_LEGACY_TESTS`
CMake option to build legacy tests. Defaults to `PROJECT_IS_TOP_LEVEL`.
Sources: [CMakeLists.txt:75]()

### `CAPSTONE_BUILD_CSTOOL`
CMake option to build the `cstool` utility. Defaults to `PROJECT_IS_TOP_LEVEL`.
Sources: [CMakeLists.txt:76]()

### `CAPSTONE_BUILD_CSTEST`
CMake option to build the `cstest` utility. Defaults to `OFF`.
Sources: [CMakeLists.txt:77]()

### `CAPSTONE_USE_DEFAULT_ALLOC`
CMake option to use default system memory allocation functions (`malloc`, `free`, etc.). When enabled, the `CAPSTONE_USE_SYS_DYN_MEM` preprocessor macro is defined.
Sources: [CMakeLists.txt:78](), [CMakeLists.txt:146-148]()

### `CAPSTONE_USE_ARCH_REGISTRATION`
CMake option to use explicit architecture registration. If `OFF` and `CAPSTONE_ARCHITECTURE_DEFAULT` is `ON`, architecture support is enabled via preprocessor definitions.
Sources: [CMakeLists.txt:79](), [CMakeLists.txt:150-161]()

### `CAPSTONE_ARCHITECTURE_DEFAULT`
CMake option controlling whether architectures are enabled by default.
Sources: [CMakeLists.txt:80]()

### `CAPSTONE_DEBUG`
CMake option to enable extra debug assertions. Automatically enabled if `CMAKE_BUILD_TYPE` is `Debug`.
Sources: [CMakeLists.txt:81]()

### `CAPSTONE_ASSERTION_WARNINGS`
CMake option to disable some assertions and warn instead when hit. Does not disable all assertions.
Sources: [CMakeLists.txt:82]()

### `CAPSTONE_INSTALL`
CMake option to generate the install target. Defaults to `PROJECT_IS_TOP_LEVEL`.
Sources: [CMakeLists.txt:83]()

### `ENABLE_ASAN`
CMake option to enable AddressSanitizer.
Sources: [CMakeLists.txt:84](), [CMakeLists.txt:91-95]()

### `ENABLE_COVERAGE`
CMake option to enable test coverage.
Sources: [CMakeLists.txt:85](), [CMakeLists.txt:98-102]()

### `CAPSTONE_X86_REDUCE`
CMake option to build X86 support with a reduced instruction set to minimize library size. When enabled, the `CAPSTONE_X86_REDUCE` preprocessor macro is defined, affecting which `X86GenInstrInfo.inc` and `X86GenDisassemblerTables.inc` files are included.
Sources: [CMakeLists.txt:138](), [CMakeLists.txt:163-165](), [arch/X86/X86IntelInstPrinter.c:51-53](), [arch/X86/X86ATTInstPrinter.c:53-55](), [arch/X86/X86DisassemblerDecoder.c:59-63](), [arch/X86/X86Disassembler.c:111-113]()

### `CAPSTONE_X86_ATT_DISABLE`
CMake option to disable X86 AT&T syntax support. When enabled, the `CAPSTONE_X86_ATT_DISABLE` preprocessor macro is defined, preventing the inclusion of `X86ATTInstPrinter.c`.
Sources: [CMakeLists.txt:139](), [CMakeLists.txt:167-169](), [arch/X86/X86ATTInstPrinter.c:19-20]()

### `CAPSTONE_OSXKERNEL_SUPPORT`
CMake option to enable support for embedding Capstone into OS X Kernel extensions.
Sources: [CMakeLists.txt:140]()

## Architecture Terminology

### `ARM_AM_ShiftOpc`
An enumeration in the ARM architecture module representing various shift operations (e.g., LSL, LSR, ASR, ROR, RRX).
Sources: [arch/ARM/ARMInstPrinter.c:76-77]()

### `ARMCC_CondCodes`
An enumeration in the ARM architecture module representing condition codes for conditional instructions.
Sources: [arch/ARM/ARMInstPrinter.c:100]()

### `X86_REG_INVALID`
A constant representing an invalid X86 register. Used in register mapping tables.
Sources: [arch/X86/X86Mapping.c:34]()

### `X86_INS_LJMP`, `X86_INS_LCALL`, `X86_INS_SGDT`, `X86_INS_SIDT`, `X86_INS_LGDT`, `X86_INS_LIDT`
Specific X86 instruction IDs that require special handling for memory operand printing, particularly regarding operand size.
Sources: [arch/X86/X86IntelInstPrinter.c:90-92](), [arch/X86/X86ATTInstPrinter.c:84-86]()

### `AArch64_SYSxt`, `AArch64_SYSPxt`, `AArch64_SYSPxt_XZR`
Specific AArch64 instruction opcodes that are handled as aliases for system instructions.
Sources: [arch/AArch64/AArch64InstPrinter.c:106-116]()

### `AArch64_SBFMXri`, `AArch64_SBFMWri`, `AArch64_UBFMXri`, `AArch64_UBFMWri`
Specific AArch64 instruction opcodes for signed/unsigned bitfield move instructions, which are often aliased to more readable mnemonics like `sxtb`, `uxtb`, `sxth`, `uxth`, `sxtw`, and `lsl`.
Sources: [arch/AArch64/AArch64InstPrinter.c:136-145]()

### `ALL_SIB_BASES`, `ALL_EA_BASES`, `REGS_XMM`, `REGS_YMM`, `REGS_ZMM`
Macros used in X86 register mapping to define sets of registers for SIB (Scale-Index-Base) addressing and various vector registers.
Sources: [arch/X86/X86Mapping.c:36](), [arch/X86/X86Mapping.c:54]()

### `name_map`
A structure used in architecture-specific mapping files (e.g., `X86Mapping.c`) to associate register IDs with their string names.
Sources: [arch/X86/X86Mapping.c:79]()

#### Architecture Terminology Diagram

```mermaid
graph TD
    subgraph "Capstone Architecture Modules"
        ARM_Module[ARM Module]
        AArch64_Module[AArch64 Module]
        X86_Module[X86 Module]
    end

    ARM_Module --> ARM_AM_ShiftOpc;
    ARM_Module --> ARMCC_CondCodes;

    AArch64_Module --> AArch64_SYSxt;
    AArch64_Module --> AArch64_SYSPxt;
    AArch64_Module --> AArch64_SYSPxt_XZR;
    AArch64_Module --> AArch64_SBFMXri;
    AArch64_Module --> AArch64_SBFMWri;
    AArch64_Module --> AArch64_UBFMXri;
    AArch64_Module --> AArch64_UBFMWri;

    X86_Module --> X86_REG_INVALID;
    X86_Module --> X86_INS_LJMP;
    X86_Module --> X86_INS_LCALL;
    X86_Module --> X86_INS_SGDT;
    X86_Module --> X86_INS_SIDT;
    X86_Module --> X86_INS_LGDT;
    X86_Module --> X86_INS_LIDT;
    X86_Module --> ALL_SIB_BASES;
    X86_Module --> ALL_EA_BASES;
    X86_Module --> REGS_XMM;
    X86_Module --> REGS_YMM;
    X86_Module --> REGS_ZMM;
    X86_Module --> name_map;

    style ARM_Module fill:#cff,stroke:#333,stroke-width:2px
    style AArch64_Module fill:#cff,stroke:#333,stroke-width:2px
    style X86_Module fill:#cff,stroke:#333,stroke-width:2px
```
Sources: [arch/ARM/ARMInstPrinter.c:76-77](), [arch/ARM/ARMInstPrinter.c:100](), [arch/X86/X86Mapping.c:34](), [arch/X86/X86IntelInstPrinter.c:90-92](), [arch/X86/X86ATTInstPrinter.c:84-86](), [arch/AArch64/AArch64InstPrinter.c:106-116](), [arch/AArch64/AArch64InstPrinter.c:136-145](), [arch/X86/X86Mapping.c:36](), [arch/X86/X86Mapping.c:54](), [arch/X86/X86Mapping.c:79]()

## Auto-Sync Concepts

### Auto-Sync
A framework within Capstone designed to automatically synchronize architecture modules with their upstream LLVM counterparts. This process involves translating C++ code from LLVM into C code for Capstone. The `suite/auto-sync` directory contains tools and documentation related to this system.
Sources: [suite/auto-sync/README.md]()

### `const_generator.py`
A Python script located in `suite/auto-sync` that generates constant definitions for various language bindings (e.g., Python, Java, OCaml) from the C header files. This ensures that constants like architecture IDs, modes, and error codes are consistent across all bindings.
Sources: [bindings/python/capstone/__init__.py:1-4](), [bindings/java/capstone/Sparc_const.java:1-4](), [bindings/ocaml/m68k_const.ml:1-4]()

### `CppTranslator`
A conceptual tool (or set of scripts/processes) that performs the C++ to C translation for architecture modules during the Auto-Sync process. This is crucial for maintaining compatibility with LLVM's evolving instruction sets while keeping Capstone's core in C.
Sources: [docs/cs_v6_release_guide.md:65-67]()

### `LLVM-commit` / `LLVM-tag`
Placeholders in auto-generated source files (e.g., `ARMInstPrinter.c`, `AArch64InstPrinter.c`) indicating the specific LLVM commit hash or tag from which the file was translated. This helps track the origin and version of the synchronized code.
Sources: [arch/ARM/ARMInstPrinter.c:6-7](), [arch/AArch64/AArch64InstPrinter.c:6-7]()

### `CAPSTONE_DIET`
A preprocessor macro related to the `CAPSTONE_BUILD_DIET` build flag. When defined, it indicates that Capstone is compiled in a reduced feature set, often impacting instruction printing and detail generation to save space.
Sources: [cs.c:52-54](), [arch/X86/X86IntelInstPrinter.c:51-53](), [arch/X86/X86ATTInstPrinter.c:19-20]()

### `CAPSTONE_X86_REDUCE`
A preprocessor macro related to the `CAPSTONE_X86_REDUCE` build flag. When defined, it indicates that the X86 module is built with a reduced instruction set, primarily by including smaller versions of generated instruction info and disassembler tables.
Sources: [arch/X86/X86IntelInstPrinter.c:51-53](), [arch/X86/X86ATTInstPrinter.c:53-55](), [arch/X86/X86DisassemblerDecoder.c:59-63](), [arch/X86/X86Disassembler.c:111-113]()

#### Auto-Sync Concepts Diagram

```mermaid
graph TD
    A[LLVM Upstream C++ Codebase] --> B(CppTranslator);
    B --> C[Capstone C Architecture Modules];
    C --> D[Capstone C Header Files];
    D --> E(const_generator.py);
    E --> F[Language Bindings Constants];

    subgraph "Auto-Sync Process"
        B; C; D; E; F;
    end

    C -- "Tracks origin via" --> G(LLVM-commit/LLVM-tag);
    C -- "Influenced by" --> H(CAPSTONE_DIET);
    C -- "Influenced by" --> I(CAPSTONE_X86_REDUCE);

    F -- "Example: Python" --> J[bindings/python/capstone/__init__.py];
    F -- "Example: Java" --> K[bindings/java/capstone/Sparc_const.java];
    F -- "Example: OCaml" --> L[bindings/ocaml/m68k_const.ml];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bfb,stroke:#333,stroke-width:2px
    style D fill:#bfb,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#cff,stroke:#333,stroke-width:2px
    style G fill:#fbb,stroke:#333,stroke-width:2px
    style H fill:#fbb,stroke:#333,stroke-width:2px
    style I fill:#fbb,stroke:#333,stroke-width:2px
    style J fill:#cff,stroke:#333,stroke-width:2px
    style K fill:#cff,stroke:#333,stroke-width:2px
    style L fill:#cff,stroke:#333,stroke-width:2px
```
Sources: [suite/auto-sync/README.md](), [bindings/python/capstone/__init__.py:1-4](), [bindings/java/capstone/Sparc_const.java:1-4](), [bindings/ocaml/m68k_const.ml:1-4](), [docs/cs_v6_release_guide.md:65-67](), [arch/ARM/ARMInstPrinter.c:6-7](), [arch/AArch64/AArch64InstPrinter.c:6-7](), [cs.c:52-54](), [arch/X86/X86IntelInstPrinter.c:51-53](), [arch/X86/X86ATTInstPrinter.c:19-20](), [arch/X86/X86DisassemblerDecoder.c:59-63](), [arch/X86/X86Disassembler.c:111-113]()