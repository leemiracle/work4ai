<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keystone · page 4 Target Architecture Support · fetched 2026-11-16 -->

# Target Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/keystone/keystone_const.go](bindings/go/keystone/keystone_const.go)
- [bindings/nodejs/consts/keystone.js](bindings/nodejs/consts/keystone.js)
- [bindings/powershell/Keystone/Const/keystone_h.cs](bindings/powershell/Keystone/Const/keystone_h.cs)
- [bindings/python/Makefile](bindings/python/Makefile)
- [bindings/python/keystone/keystone_const.py](bindings/python/keystone/keystone_const.py)
- [bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb](bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb)
- [include/keystone/keystone.h](include/keystone/keystone.h)
- [llvm/include/llvm/ADT/StringRef.h](llvm/include/llvm/ADT/StringRef.h)
- [llvm/keystone/ks.cpp](llvm/keystone/ks.cpp)
- [llvm/lib/MC/MCParser/AsmParser.cpp](llvm/lib/MC/MCParser/AsmParser.cpp)
- [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp](llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp](llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp)
- [suite/regress/x64_issue9.py](suite/regress/x64_issue9.py)
- [suite/regress/x64_rip_relative.py](suite/regress/x64_rip_relative.py)
- [suite/regress/x86_issue9.py](suite/regress/x86_issue9.py)
- [suite/regress/x86_jmp_0x33_08.py](suite/regress/x86_jmp_0x33_08.py)
- [suite/regress/x86_ss_default.py](suite/regress/x86_ss_default.py)
- [suite/test_xedparse.py](suite/test_xedparse.py)

</details>



This page documents the architecture support in the Keystone Assembler Engine, explaining which CPU architectures are supported, how they are initialized, and how to use architecture-specific features. For information about the core API, see [Core API](#2).

## Overview of Supported Architectures

Keystone supports multiple CPU architectures through a modular design built on LLVM's Machine Code (MC) layer. Each architecture is represented by an enumeration value in the `ks_arch` type defined in the public API.

```mermaid
graph TD
    A["Keystone Engine"] --> B["Architecture Support"]
    B --> C1["KS_ARCH_ARM"]
    B --> C2["KS_ARCH_ARM64"]
    B --> C3["KS_ARCH_MIPS"]
    B --> C4["KS_ARCH_X86"]
    B --> C5["KS_ARCH_PPC"]
    B --> C6["KS_ARCH_SPARC"]
    B --> C7["KS_ARCH_SYSTEMZ"]
    B --> C8["KS_ARCH_HEXAGON"]
    B --> C9["KS_ARCH_EVM"]
    B --> C10["KS_ARCH_RISCV"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C1 fill:#f9f9f9,stroke:#333
    style C2 fill:#f9f9f9,stroke:#333
    style C3 fill:#f9f9f9,stroke:#333
    style C4 fill:#f9f9f9,stroke:#333
    style C5 fill:#f9f9f9,stroke:#333
    style C6 fill:#f9f9f9,stroke:#333
    style C7 fill:#f9f9f9,stroke:#333
    style C8 fill:#f9f9f9,stroke:#333
    style C9 fill:#f9f9f9,stroke:#333
    style C10 fill:#f9f9f9,stroke:#333
```

Sources: [include/keystone/keystone.h:57-69](), [llvm/keystone/ks.cpp:155-187]()

## Architecture and Mode Combinations

Each architecture supports specific modes that can be combined with the architecture when initializing the engine. The available modes include endianness options and architecture-specific settings.

| Architecture | Supported Modes | Description |
|--------------|----------------|-------------|
| ARM | `KS_MODE_ARM`, `KS_MODE_THUMB`, `KS_MODE_V8`, `KS_MODE_LITTLE_ENDIAN`, `KS_MODE_BIG_ENDIAN` | ARM 32-bit with various execution states |
| ARM64 | `KS_MODE_LITTLE_ENDIAN` | AArch64 architecture |
| MIPS | `KS_MODE_MIPS32`, `KS_MODE_MIPS64`, `KS_MODE_LITTLE_ENDIAN`, `KS_MODE_BIG_ENDIAN` | MIPS 32/64-bit with endianness options |
| X86 | `KS_MODE_16`, `KS_MODE_32`, `KS_MODE_64` | X86 with different bit widths |
| PPC | `KS_MODE_PPC32`, `KS_MODE_PPC64`, `KS_MODE_LITTLE_ENDIAN`, `KS_MODE_BIG_ENDIAN` | PowerPC 32/64-bit with endianness options |
| SPARC | `KS_MODE_SPARC32`, `KS_MODE_SPARC64`, `KS_MODE_BIG_ENDIAN` | SPARC architecture |
| SystemZ | - | S390X architecture |
| Hexagon | - | Hexagon architecture |
| EVM | - | Ethereum Virtual Machine architecture |
| RISCV | `KS_MODE_RISCV32`, `KS_MODE_RISCV64`, `KS_MODE_LITTLE_ENDIAN` | RISC-V 32/64-bit |

Sources: [include/keystone/keystone.h:72-100](), [llvm/keystone/ks.cpp:274-417]()

## Architecture Initialization Process

The architecture initialization happens in the `ks_open()` function. This process involves several steps to set up the appropriate LLVM backend components for the specified architecture.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant ksOpen as "ks_open()"
    participant ksStruct as "ks_struct"
    participant InitKs as "InitKs()"
    participant LLVMComponents as "LLVM Components"
    
    User->>ksOpen: Call with arch, mode, &ks
    ksOpen->>ksStruct: Create new engine instance
    ksOpen->>ksOpen: Validate architecture and mode
    ksOpen->>ksOpen: Determine triple name based on arch/mode
    ksOpen->>InitKs: Initialize backend components
    InitKs->>LLVMComponents: createMCRegInfo
    InitKs->>LLVMComponents: createMCAsmInfo
    InitKs->>LLVMComponents: createMCInstrInfo
    InitKs->>LLVMComponents: createMCSubtargetInfo
    InitKs->>LLVMComponents: createMCAsmBackend
    InitKs-->>ksOpen: Return initialization status
    ksOpen-->>User: Return engine handle or error
```

Sources: [llvm/keystone/ks.cpp:203-255](), [llvm/keystone/ks.cpp:259-525]()

Key components initialized for each architecture:

1. **MCRegisterInfo** - Register definitions and information
2. **MCAsmInfo** - Assembly syntax information 
3. **MCInstrInfo** - Instruction definitions
4. **MCSubtargetInfo** - CPU features and capabilities
5. **MCAsmBackend** - Assembly backend for instruction encoding

## Architecture-Specific Assembly Process

When the user calls `ks_asm()` to convert assembly code to machine code, the engine uses the following components to handle architecture-specific assembly:

```mermaid
flowchart TD
    A["ks_asm()"] --> B["Initialize MCContext"]
    B --> C["Create MCCodeEmitter"]
    C --> D["Create MCObjectStreamer"]
    D --> E["Create MCAsmParser"]
    E --> F["Create MCTargetAsmParser"]
    F --> G["Configure syntax options"]
    G --> H["Run parser on assembly string"]
    H --> I["Encode instructions to machine code"]
    I --> J["Return encoded bytes"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
    style J fill:#f9f9f9,stroke:#333
```

Sources: [llvm/keystone/ks.cpp:604-716](), [llvm/lib/MC/MCParser/AsmParser.cpp:674-768]()

The architecture-specific parsers (like `X86AsmParser` for x86) handle the assembly syntax recognition and conversion to LLVM's internal MCInst representation. The architecture-specific code emitters (like `X86MCCodeEmitter`) then convert these instructions to the final machine code.

## Special Architecture Handling

### EVM (Ethereum Virtual Machine)

EVM is handled differently from other architectures. Instead of using LLVM's machine code infrastructure, Keystone directly maps EVM opcodes to their binary representations.

```c
// EVM special handling in ks_asm()
if (ks->arch == KS_ARCH_EVM) {
    unsigned short opcode = EVM_opcode(assembly);
    if (opcode == (unsigned short)-1) {
        return -1;
    }
    *insn_size = 1;
    *stat_count = 1;
    encoding = (unsigned char *)malloc(*insn_size);
    encoding[0] = opcode;
    *insn = encoding;
    return 0;
}
```

Source: [llvm/keystone/ks.cpp:617-631]()

### X86 Architecture

X86 supports multiple assembly syntax styles that can be configured using `ks_option()`:

- Intel syntax: `KS_OPT_SYNTAX_INTEL` (default)
- AT&T syntax: `KS_OPT_SYNTAX_ATT`
- NASM syntax: `KS_OPT_SYNTAX_NASM`

Example:
```c
ks_option(ks, KS_OPT_SYNTAX, KS_OPT_SYNTAX_ATT);
```

Source: [llvm/keystone/ks.cpp:555-592]()

## Architecture Detection and Validation

You can check if a particular architecture is supported at runtime using the `ks_arch_supported()` function:

```c
if (ks_arch_supported(KS_ARCH_X86)) {
    // X86 is supported
}
```

This function checks if the architecture was enabled during the build of Keystone:

```c
bool ks_arch_supported(ks_arch arch) {
    switch (arch) {
#ifdef LLVM_ENABLE_ARCH_ARM
        case KS_ARCH_ARM:   return true;
#endif
        // ... other architectures ...
        default:            return false;
    }
}
```

Source: [llvm/keystone/ks.cpp:152-188]()

## Architecture-Specific Error Codes

Some errors are specific to certain architectures. These errors have codes starting from `KS_ERR_ASM_ARCH (512)`:

| Error Code | Description |
|------------|-------------|
| `KS_ERR_ASM_INVALIDOPERAND` | Invalid operand for the architecture |
| `KS_ERR_ASM_MISSINGFEATURE` | Missing CPU feature required for the instruction |
| `KS_ERR_ASM_MNEMONICFAIL` | Invalid mnemonic for the architecture |

Source: [include/keystone/keystone.h:156-160]()

## Architecture Registration and Initialization

When Keystone starts, it initializes support for all enabled architectures through LLVM's target registration mechanism:

```c
static ks_err InitKs(int arch, ks_engine *ks, std::string TripleName) {
    static bool initialized = false;
    if (!initialized) {
        initialized = true;
        // Initialize targets and assembly parsers.
        llvm_ks::InitializeAllTargetInfos();
        llvm_ks::InitializeAllTargetMCs();
        llvm_ks::InitializeAllAsmParsers();
    }
    // ... architecture-specific initialization ...
}
```

Source: [llvm/keystone/ks.cpp:203-255]()

## Using Multiple Architectures

To use multiple architectures in your application, you can create multiple engine instances with different architecture/mode combinations:

```c
ks_engine *ks_x86, *ks_arm, *ks_arm64;

// Initialize X86 engine in 32-bit mode
ks_open(KS_ARCH_X86, KS_MODE_32, &ks_x86);

// Initialize ARM engine in Thumb mode
ks_open(KS_ARCH_ARM, KS_MODE_THUMB, &ks_arm);

// Initialize ARM64 engine
ks_open(KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN, &ks_arm64);

// Clean up when done
ks_close(ks_x86);
ks_close(ks_arm);
ks_close(ks_arm64);
```

Each engine instance maintains its own internal state for the specific architecture, allowing you to assemble code for different CPUs concurrently.

Sources: [include/keystone/keystone.h:243-244](), [include/keystone/keystone.h:258-260]()

---

