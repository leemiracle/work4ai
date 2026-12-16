<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/Yagi · page 7 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra/CMakeLists.txt](ghidra/CMakeLists.txt)
- [tests/MIPS_payload_32bits_test.cc](tests/MIPS_payload_32bits_test.cc)
- [tests/Sparc_payload_32bits_test.cc](tests/Sparc_payload_32bits_test.cc)

</details>



This document covers Yagi's multi-architecture support system, which enables the Ghidra decompiler to work with binaries from various processor architectures. The architecture support is implemented through Sleigh language definitions that describe processor instruction sets and semantics.

For information about architecture-specific actions and optimizations, see [Architecture-Specific Actions](#6.2). For details about the core decompilation process, see [Core Decompilation Engine](#3).

## Sleigh Language System

Yagi leverages Ghidra's Sleigh language system to provide processor-independent decompilation. Sleigh is a domain-specific language that describes processor instruction semantics, allowing the decompiler to understand how different architectures execute code.

```mermaid
graph TB
    subgraph "Sleigh Compilation Process"
        SLASPEC[".slaspec files<br/>(Architecture Definitions)"]
        SLEIGHC["sleighc<br/>(Sleigh Compiler)"]
        SLA[".sla files<br/>(Compiled Languages)"]
    end
    
    subgraph "Core Sleigh Libraries"
        LIBSLEIGH["libsleigh<br/>(Sleigh Runtime)"]
        LIBBASE["libbase<br/>(Base Components)"]
        SLEIGHARCH["sleigh_arch.cc"]
        SLGHSYMBOL["slghsymbol.cc"]
    end
    
    subgraph "Yagi Integration"
        YAGIARCH["YagiArchitecture"]
        SLEIGHARCHCLASS["SleighArchitecture"]
        GHIDRADECOMP["GhidraDecompiler"]
    end
    
    SLASPEC --> SLEIGHC
    SLEIGHC --> SLA
    
    LIBBASE --> LIBSLEIGH
    SLEIGHARCH --> LIBSLEIGH
    SLGHSYMBOL --> LIBSLEIGH
    
    SLA --> YAGIARCH
    LIBSLEIGH --> SLEIGHARCHCLASS
    SLEIGHARCHCLASS --> YAGIARCH
    YAGIARCH --> GHIDRADECOMP
```

**Sleigh Language Compilation Process**

Sources: [ghidra/CMakeLists.txt:71-82](), [ghidra/CMakeLists.txt:142-145]()

## Supported Architectures

Yagi supports a comprehensive range of processor architectures through their respective Sleigh language definitions. Each architecture includes support for different variants (endianness, bit width) where applicable.

| Architecture | Variants | Sleigh Files | Build Targets |
|--------------|----------|--------------|---------------|
| **x86** | 32-bit, 64-bit | `x86.slaspec`, `x86-64.slaspec` | `sla_x86`, `sla_x86_64` |
| **ARM** | 32-bit BE/LE | `ARM7_be.slaspec`, `ARM7_le.slaspec` | `sla_ARM_BE`, `sla_ARM_LE` |
| **AArch64** | 64-bit BE/LE | `AARCH64.slaspec`, `AARCH64BE.slaspec` | `sla_AARCH64_LE`, `sla_AARCH64_BE` |
| **PowerPC** | 32/64-bit BE/LE | `ppc_32_be.slaspec`, `ppc_32_le.slaspec`, `ppc_64_be.slaspec`, `ppc_64_le.slaspec` | `sla_PPC_BE_32`, `sla_PPC_LE_32`, `sla_PPC_BE_64`, `sla_PPC_LE_64` |
| **MIPS** | 32/64-bit BE/LE | `mips32be.slaspec`, `mips32le.slaspec`, `mips64be.slaspec`, `mips64le.slaspec` | `sla_MIPS_BE_32`, `sla_MIPS_LE_32`, `sla_MIPS_BE_64`, `sla_MIPS_LE_64` |
| **SPARC** | 32-bit, 64-bit | `SparcV9_32.slaspec`, `SparcV9_64.slaspec` | `sla_SPARC_32`, `sla_SPARC_64` |
| **AVR** | 8-bit, 32-bit, XMega | `avr8.slaspec`, `avr32a.slaspec`, `avr8xmega.slaspec` | `sla_ATMEL_8`, `sla_ATMEL_32`, `sla_ATMEL_8_XMEGA` |
| **6502** | 8-bit | `6502.slaspec` | `sla_6502` |
| **Z80** | 8-bit | `z80.slaspec` | `sla_Z80` |
| **eBPF** | Extended BPF | `eBPF.slaspec` | `sla_eBPF` |

Sources: [ghidra/CMakeLists.txt:159-315]()

## Build System Integration

The CMake build system handles the compilation of Sleigh language definitions and their integration into the plugin distribution. The `SLA_TARGET` macro automates the process of compiling `.slaspec` files into `.sla` binary files.

```mermaid
graph LR
    subgraph "Build Dependencies"
        BISON["Bison<br/>(Parser Generator)"]
        FLEX["Flex<br/>(Lexer Generator)"]
        GHIDRASRC["ghidra/ghidra<br/>(Submodule)"]
    end
    
    subgraph "Compilation Targets"
        SLEIGHC_BUILD["sleighc<br/>(Executable)"]
        SLA_TARGETS["SLA_TARGET<br/>(Macro)"]
    end
    
    subgraph "Generated Files"
        XMLY["xml.cpp<br/>(from xml.y)"]
        SLGHPARSE["slghparse.cpp<br/>(from slghparse.y)"]
        SLGHSCAN["slghscan.cpp<br/>(from slghscan.l)"]
    end
    
    subgraph "Installation"
        PLUGINS_DIR["plugins/Ghidra/Processors/"]
        SLA_FILES[".sla files"]
        LANG_DIRS["Language directories"]
    end
    
    BISON --> XMLY
    BISON --> SLGHPARSE
    FLEX --> SLGHSCAN
    GHIDRASRC --> SLEIGHC_BUILD
    
    SLEIGHC_BUILD --> SLA_TARGETS
    SLA_TARGETS --> SLA_FILES
    SLA_FILES --> PLUGINS_DIR
    LANG_DIRS --> PLUGINS_DIR
```

**Architecture Build and Installation Flow**

The build process follows this pattern for each architecture:

1. **Source Directory Installation**: Processor directories are copied from Ghidra source
2. **Sleigh Compilation**: `.slaspec` files are compiled to `.sla` files using `sleighc`
3. **Binary Installation**: Compiled `.sla` files are installed to the appropriate language directories

Sources: [ghidra/CMakeLists.txt:89-92](), [ghidra/CMakeLists.txt:154-156]()

## Architecture Detection and Configuration

Yagi includes sophisticated architecture detection capabilities that automatically determine the target processor, endianness, and calling conventions from IDA Pro's analysis.

```mermaid
graph TB
    subgraph "Architecture Detection"
        IDA_INFO["IDA Database Info"]
        COMPUTE_COMPILER["compute_compiler()<br/>(Function)"]
        ARCH_STRING["Architecture String<br/>(e.g., 'x86:LE:32:default')"]
    end
    
    subgraph "Compiler Detection"
        MSVC_DETECT["MSVC Detection"]
        GCC_DETECT["GCC Detection"]
        CALLING_CONV["Calling Convention<br/>(__stdcall, __cdecl, etc.)"]
    end
    
    subgraph "Architecture Configuration"
        YAGI_ARCH["YagiArchitecture<br/>(Constructor)"]
        SLEIGH_LOAD["Sleigh Language Load"]
        DECOMP_CONTEXT["Decompiler Context"]
    end
    
    IDA_INFO --> COMPUTE_COMPILER
    COMPUTE_COMPILER --> ARCH_STRING
    COMPUTE_COMPILER --> MSVC_DETECT
    COMPUTE_COMPILER --> GCC_DETECT
    
    MSVC_DETECT --> CALLING_CONV
    GCC_DETECT --> CALLING_CONV
    
    ARCH_STRING --> YAGI_ARCH
    CALLING_CONV --> YAGI_ARCH
    YAGI_ARCH --> SLEIGH_LOAD
    SLEIGH_LOAD --> DECOMP_CONTEXT
```

**Architecture Detection and Configuration Process**

Sources: Referenced in test files [tests/Sparc_payload_32bits_test.cc:26](), [tests/MIPS_payload_32bits_test.cc:29]()

## Architecture-Specific Features

Several architectures have specialized handling and optimization features:

### Windows Control Flow Guard (CFG)
For x86/x64 Windows binaries, Yagi can detect and handle Control Flow Guard protection mechanisms. See [Control Flow Guard Support](#7.2) for detailed information.

### MIPS T9 Register Optimization
MIPS architectures include specific optimizations for the T9 register, which is used in position-independent code for function addressing.

### eBPF Syscall Injection
The eBPF architecture support includes specialized actions for handling system call mechanisms specific to the extended Berkeley Packet Filter virtual machine.

```mermaid
graph TB
    subgraph "Architecture-Specific Actions"
        MIPS_T9["ActionMIPST9Optimization<br/>(MIPS only)"]
        CFG_PATCH["Windows CFG Patching<br/>(x86/x64 only)"]
        EBPF_SYS["ActionAddeBPFSyscall<br/>(eBPF only)"]
    end
    
    subgraph "Generic Actions"
        SYNC_STACK["ActionSyncStackVar"]
        RENAME_VAR["ActionRenameVar"]
        LOAD_SCOPE["ActionLoadLocalScope"]
    end
    
    subgraph "Architecture Detection"
        ARCH_CHECK["Architecture Check"]
    end
    
    ARCH_CHECK --> MIPS_T9
    ARCH_CHECK --> CFG_PATCH
    ARCH_CHECK --> EBPF_SYS
    
    MIPS_T9 --> SYNC_STACK
    CFG_PATCH --> RENAME_VAR
    EBPF_SYS --> LOAD_SCOPE
```

**Architecture-Specific Action Selection**

Sources: Referenced in context diagrams and architecture support matrix

## Testing Architecture Support

Yagi includes comprehensive testing for each supported architecture using binary payloads that exercise different instruction patterns and calling conventions.

### Test Structure
Each architecture has dedicated test files that:
- Load architecture-specific binary payloads
- Configure the `YagiArchitecture` with the appropriate Sleigh language string
- Execute decompilation and verify output correctness
- Test both with and without type information

### Example Architecture Strings
The test files demonstrate the format used for architecture identification:
- `"sparc:BE:32:default"` - 32-bit big-endian SPARC
- `"MIPS:BE:32:default"` - 32-bit big-endian MIPS
- `"x86:LE:32:default"` - 32-bit little-endian x86
- `"AARCH64:LE:64:default"` - 64-bit little-endian AArch64

Sources: [tests/Sparc_payload_32bits_test.cc:26](), [tests/MIPS_payload_32bits_test.cc:29]()

---

