<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · page 2 Core Libraries · fetched 2026-11-16 -->

# Core Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [bddisasm/bddisasm.vcxproj](bddisasm/bddisasm.vcxproj)
- [bddisasm/bddisasm.vcxproj.filters](bddisasm/bddisasm.vcxproj.filters)
- [docs/source/index.rst](docs/source/index.rst)

</details>



This document covers the two foundational C libraries that power the bddisasm system: the **bddisasm** disassembler library and the **bdshemu** shellcode emulator library. These libraries provide the core functionality for x86/x64 instruction decoding and emulation with no external dependencies.

For information about command-line tools and applications built on these libraries, see [Tools and Applications](#3). For language bindings that wrap these core libraries, see [Language Bindings](#4).

## Overview

The bddisasm system consists of two complementary core libraries:

| Library | Purpose | Output | Dependencies |
|---------|---------|--------|--------------|
| **bddisasm** | x86/x64 instruction decoder | `INSTRUX` structures with complete instruction metadata | None |
| **bdshemu** | Lightweight shellcode emulator | Execution results and CPU state changes | bddisasm |

Both libraries are designed with the following characteristics:
- **Lightweight**: Written in C with no external dependencies
- **Fast**: Less than 300 CPU clocks per decoded instruction
- **Thread-safe**: No global state, no memory allocation
- **Portable**: Works in user/kernel/hypervisor environments on Windows and Linux

## Core Library Architecture

```mermaid
graph TB
    subgraph "Raw Input"
        bytes["Raw x86/x64<br/>Instruction Bytes"]
    end
    
    subgraph "bddisasm Library"
        decoder["bdx86_decoder.c<br/>NdDecodeWithContext()"]
        tables["Generated Tables<br/>bdx86_table_*.h"]
        formatter["bdx86_formatter.c<br/>NdToText()"]
        
        subgraph "API Layer"
            legacy_api["Legacy API<br/>NdDecode()<br/>NdDecodeEx()"]
            mini_api["Mini API<br/>NdDecodeMini()<br/>INSTRUX_MINI"]
        end
        
        instrux["INSTRUX Structure<br/>~480 bytes<br/>Complete metadata"]
        instrux_mini["INSTRUX_MINI Structure<br/>64 bytes<br/>Core info only"]
    end
    
    subgraph "bdshemu Library"
        emulator["ShemuEmulate()<br/>Instruction Emulator"]
        context["SHEMU_CONTEXT<br/>CPU State"]
        memory["Memory Management<br/>Stack/Shellcode"]
    end
    
    subgraph "Output"
        text_out["Assembly Text<br/>Intel Syntax"]
        exec_out["Emulation Results<br/>CPU State Changes"]
    end
    
    bytes --> decoder
    decoder --> tables
    tables --> legacy_api
    tables --> mini_api
    legacy_api --> instrux
    mini_api --> instrux_mini
    instrux --> formatter
    formatter --> text_out
    
    instrux --> emulator
    emulator --> context
    context --> memory
    emulator --> exec_out
```

**Sources**: [README.md:6-11](), [bddisasm/bddisasm.vcxproj:649-671]()

## bddisasm Library

The bddisasm library provides comprehensive x86/x64 instruction decoding through a table-driven approach. The library processes raw instruction bytes and produces richly detailed instruction metadata.

### Core Components

```mermaid
graph LR
    subgraph "Core Files"
        decoder["bdx86_decoder.c<br/>Main decode engine"]
        formatter["bdx86_formatter.c<br/>Text generation"]
        operand["bdx86_operand.c<br/>Operand analysis"]
        helpers["bdx86_helpers.c<br/>Utility functions"]
        idbe["bdx86_idbe.c<br/>Instruction database"]
        crt["bddisasm_crt.c<br/>CRT functions"]
    end
    
    subgraph "Generated Tables"
        table_root["bdx86_table_root.h<br/>Legacy instructions"]
        table_vex["bdx86_table_vex.h<br/>VEX encoded"]
        table_evex["bdx86_table_evex.h<br/>EVEX encoded"]
        table_xop["bdx86_table_xop.h<br/>XOP encoded"]
        instructions["bdx86_instructions.h<br/>Instruction definitions"]
        mnemonics["bdx86_mnemonics.h<br/>Mnemonic strings"]
    end
    
    subgraph "Public Headers"
        main_header["bddisasm.h<br/>Main API"]
        types_header["bddisasm_types.h<br/>Data structures"]
        core_header["bdx86_core.h<br/>Core definitions"]
    end
    
    decoder --> table_root
    decoder --> table_vex
    decoder --> table_evex
    decoder --> table_xop
    formatter --> mnemonics
    operand --> instructions
```

**Sources**: [bddisasm/bddisasm.vcxproj.filters:54-68](), [bddisasm/bddisasm.vcxproj:683-695]()

### API Structure

The bddisasm library provides two API variants for different performance and memory requirements:

#### Legacy API
The legacy API provides complete instruction information in a large `INSTRUX` structure:

- `NdDecode()` - Basic decode without length checking
- `NdDecodeEx()` - Decode with buffer length validation  
- `NdDecodeEx2()` - Decode with preferred vendor selection
- `NdDecodeWithContext()` - Full-featured decode with context

#### Mini API
The mini API provides core instruction information in a compact `INSTRUX_MINI` structure:

- `NdDecodeMini()` - Compact 64-byte decode result
- `NdDecodeWithContextMini()` - Context-aware mini decode
- `NdGetOperandMini()` - On-demand operand retrieval

**Sources**: [README.md:183-205](), [inc/bdx86_api_legacy.h](), [inc/bdx86_api_mini.h]()

## bdshemu Library  

The bdshemu library builds upon bddisasm to provide lightweight shellcode emulation capabilities. It implements a subset of x86/x64 instructions sufficient for analyzing common shellcode patterns.

### Emulation Architecture

```mermaid
graph TB
    subgraph "Input"
        shellcode["Shellcode Buffer<br/>Raw bytes to emulate"]
        initial_state["Initial CPU State<br/>Registers, flags"]
    end
    
    subgraph "bdshemu Core"
        shemu_ctx["SHEMU_CONTEXT<br/>CPU state tracking"]
        emulate_func["ShemuEmulate()<br/>Main emulation loop"]
        
        subgraph "Memory Management"
            stack_mem["Emulated Stack<br/>Local memory"]
            shellcode_mem["Shellcode Memory<br/>Read/write/execute"]
            external_mem["External Memory<br/>Limited access"]
        end
        
        subgraph "Instruction Processing"
            decode_step["Decode Step<br/>Uses bddisasm"]
            execute_step["Execute Step<br/>Instruction emulation"]
            state_update["State Update<br/>Registers, memory"]
        end
    end
    
    subgraph "Output"
        final_state["Final CPU State<br/>Modified registers"]
        memory_changes["Memory Changes<br/>Stack modifications"]
        execution_trace["Execution Trace<br/>Optional logging"]
    end
    
    shellcode --> shemu_ctx
    initial_state --> shemu_ctx
    shemu_ctx --> emulate_func
    emulate_func --> decode_step
    decode_step --> execute_step
    execute_step --> state_update
    state_update --> shemu_ctx
    
    emulate_func --> stack_mem
    emulate_func --> shellcode_mem
    emulate_func --> external_mem
    
    shemu_ctx --> final_state
    stack_mem --> memory_changes
    emulate_func --> execution_trace
```

**Sources**: [README.md:8](), [bdshemu/ directory structure]()

## Integration and Dependencies

The relationship between the core libraries follows a clear dependency hierarchy:

```mermaid
graph TB
    subgraph "External Dependencies"
        nd_vsnprintf["nd_vsnprintf_s()<br/>User-provided"]
        nd_memset["nd_memset()<br/>User-provided"]
    end
    
    subgraph "Generated Code"
        isagen["isagenerator<br/>Python scripts"]
        tables_gen["Generated Tables<br/>instructions.h<br/>mnemonics.h<br/>table_*.h"]
    end
    
    subgraph "bddisasm Library"
        bdd_core["Core Decoder<br/>bdx86_decoder.c"]
        bdd_formatter["Text Formatter<br/>bdx86_formatter.c"]
        bdd_api["Public API<br/>NdDecode family"]
    end
    
    subgraph "bdshemu Library"
        shemu_core["Emulation Engine<br/>ShemuEmulate()"]
        shemu_ctx["Context Management<br/>SHEMU_CONTEXT"]
    end
    
    subgraph "Build Outputs"
        lib_bdd["libbddisasm.a/.lib<br/>Static library"]
        lib_shemu["libbdshemu.a/.lib<br/>Static library"]
    end
    
    isagen --> tables_gen
    tables_gen --> bdd_core
    nd_vsnprintf --> bdd_formatter
    nd_memset --> bdd_core
    bdd_core --> bdd_api
    bdd_formatter --> bdd_api
    bdd_api --> lib_bdd
    
    lib_bdd --> shemu_core
    shemu_core --> shemu_ctx
    shemu_ctx --> lib_shemu
```

**Sources**: [README.md:102-104](), [README.md:216-230](), [CMakeLists.txt build configuration]()

## Build Configuration

Both libraries are built as static libraries with multiple configuration options:

| Configuration | Purpose | Preprocessor Defines |
|---------------|---------|---------------------|
| Debug | Development builds | `DEBUG`, `_DEBUG` |
| Release | Optimized builds | `NDEBUG` |
| DebugKernel | Windows kernel debug | `DEBUG` + kernel flags |
| ReleaseKernel | Windows kernel release | `NDEBUG` + kernel flags |

The libraries support multiple platforms:
- **Windows**: x86, x64, ARM64 (user and kernel mode)
- **Linux**: x86, x64, ARM64 (user mode)
- **Build Systems**: CMake, MSBuild, Make

**Sources**: [bddisasm/bddisasm.vcxproj:61-647](), [CMakeLists.txt configuration]()

## Key Data Structures

The core libraries work with several key data structures:

| Structure | Size | Purpose | Library |
|-----------|------|---------|---------|
| `INSTRUX` | ~480 bytes | Complete instruction metadata | bddisasm |
| `INSTRUX_MINI` | 64 bytes | Compact instruction info | bddisasm |
| `ND_CONTEXT` | Variable | Decode context and settings | bddisasm |
| `SHEMU_CONTEXT` | Variable | CPU emulation state | bdshemu |

These structures provide the interface between raw instruction bytes and higher-level analysis tools, forming the foundation for all disassembly and emulation operations in the bddisasm ecosystem.

**Sources**: [README.md:195-201](), [inc/bddisasm_types.h](), [inc/bdx86_core.h]()

---

