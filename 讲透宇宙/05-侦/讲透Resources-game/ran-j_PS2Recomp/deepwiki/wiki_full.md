# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ps2xRecomp/example_config.toml](ps2xRecomp/example_config.toml)
- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)

</details>



## Purpose and Scope

This document provides a high-level introduction to PS2Recomp, a static recompilation system that transforms PlayStation 2 ELF binaries into native C++ code. PS2Recomp enables PlayStation 2 games to run natively on modern platforms without traditional emulation by performing ahead-of-time translation of MIPS R5900 assembly instructions to equivalent C++ operations.

For detailed information about the static recompilation subsystem, see [ps2xRecomp: Static Recompilation System](#3). For runtime environment details, see [ps2xRuntime: Execution Environment](#4). For analysis tools, see [ps2xAnalyzer: Analysis Tools](#5).

Sources: [README.md:1-25]()

## System Architecture Overview

PS2Recomp consists of three main subsystems that work together to provide a complete static recompilation toolchain:

```mermaid
graph TB
    subgraph "PS2Recomp Toolchain"
        subgraph "ps2xAnalyzer"
            ElfAnalyzer["ElfAnalyzer"]
            StaticAnalysis["Static Analysis"]
            TomlGen["TOML Generator"]
        end
        
        subgraph "ps2xRecomp"
            PS2Recompiler["PS2Recompiler"]
            ElfParser["ElfParser"]
            R5900Decoder["R5900Decoder"] 
            CodeGenerator["CodeGenerator"]
        end
        
        subgraph "ps2xRuntime"
            PS2Runtime["PS2Runtime"]
            PS2Memory["PS2Memory"]
            R5900Context["R5900Context"]
            Syscalls["System Call Handlers"]
        end
    end
    
    PS2Elf["PS2 ELF Binary"] --> ElfAnalyzer
    ElfAnalyzer --> TomlConfig["TOML Configuration"]
    TomlConfig --> PS2Recompiler
    PS2Elf --> PS2Recompiler
    
    PS2Recompiler --> ElfParser
    PS2Recompiler --> R5900Decoder
    PS2Recompiler --> CodeGenerator
    
    CodeGenerator --> CppCode["Generated C++ Code"]
    CppCode --> Compiler["C++20 Compiler"]
    Compiler --> NativeExe["Native Executable"]
    
    NativeExe --> PS2Runtime
    PS2Runtime --> PS2Memory
    PS2Runtime --> R5900Context
    PS2Runtime --> Syscalls
```

**PS2Recomp Toolchain Architecture**

This architecture provides a complete workflow from PlayStation 2 binaries to native executables through three distinct phases: analysis, recompilation, and execution.

Sources: [CMakeLists.txt:7-9](), [README.md:18-24]()

## Core Subsystems

The PS2Recomp project is organized into three main subsystems, each with specific responsibilities:

| Subsystem | Primary Purpose | Key Components |
|-----------|-----------------|----------------|
| **ps2xRecomp** | Static recompilation of PS2 MIPS code to C++ | `PS2Recompiler`, `R5900Decoder`, `CodeGenerator` |
| **ps2xRuntime** | Execution environment for recompiled code | `PS2Runtime`, `PS2Memory`, `R5900Context` |
| **ps2xAnalyzer** | Analysis and configuration generation | `ElfAnalyzer`, static analysis tools |

```mermaid
graph LR
    subgraph "Data Flow"
        Input["PS2 ELF Binary"] --> Analysis["ps2xAnalyzer"]
        Analysis --> Config["TOML Configuration"]
        Config --> Recomp["ps2xRecomp"]
        Input --> Recomp
        Recomp --> Generated["Generated C++ Code"]
        Generated --> Compile["C++ Compilation"]
        Compile --> Runtime["ps2xRuntime Execution"]
    end
```

**Data Flow Between Subsystems**

Sources: [CMakeLists.txt:7-9](), [README.md:47-54]()

## Recompilation Process

PS2Recomp performs static recompilation using a literal translation approach where each MIPS R5900 instruction maps directly to equivalent C++ operations:

```mermaid
flowchart TD
    ElfFile["PS2 ELF File"] --> Parse["ELF Parsing"]
    Parse --> Functions["Extract Functions & Symbols"]
    Functions --> Decode["R5900 Instruction Decoding"]
    Decode --> Translate["C++ Code Generation"]
    
    TomlConfig["TOML Configuration"] --> Parse
    TomlConfig --> Decode
    TomlConfig --> Translate
    
    InstructionSet["MIPS R5900 Instruction Set"] --> Decode
    RuntimeMacros["Runtime Macros"] --> Translate
    
    Translate --> CppFiles["Generated C++ Files"]
    CppFiles --> Headers["ps2_runtime_macros.h"]
    CppFiles --> Source["recompiled.cpp"]
    CppFiles --> Register["register_functions.cpp"]
```

**Recompilation Pipeline**

The recompilation process translates MIPS instructions to C++ operations with a 1:1 mapping. For example, the MIPS instruction `addiu $r4, $r4, 0x20` becomes the C++ operation `ctx->r4 = ADD32(ctx->r4, 0X20);`.

Sources: [README.md:20-25]()

## Key Features and Capabilities

PS2Recomp supports the full range of PlayStation 2 architecture features required for game compatibility:

### Processor Support
- **MIPS R5900 CPU**: Complete instruction set translation including 64-bit operations
- **128-bit MMI Instructions**: PlayStation 2's multimedia instructions for SIMD operations  
- **VU0 Macro Mode**: Vector Unit 0 operations when used as a coprocessor

### Memory and System Features
- **Relocations and Overlays**: Dynamic code loading and address resolution
- **System Call Handling**: PS2 BIOS and kernel function emulation
- **Memory Management**: RDRAM, scratchpad, and I/O register emulation

### Configuration and Flexibility
- **TOML Configuration**: Fine-grained control over recompilation behavior
- **Function Stubbing**: Replace specific functions with custom implementations
- **Instruction Patches**: Modify specific instructions during recompilation
- **Multi-file Output**: Generate organized C++ source file structure

Sources: [README.md:9-16](), [README.md:57-82]()

## Technical Requirements

PS2Recomp requires modern development tools and hardware capabilities:

| Requirement | Specification | Purpose |
|-------------|---------------|---------|
| **CMake** | Version 3.20+ | Build system management |
| **C++ Compiler** | C++20 compatible | Modern language features for generated code |
| **CPU Extensions** | SSE4/AVX support | 128-bit operations for PS2 vector processing |
| **Architecture** | x86-64 recommended | Tested platform for compatibility |

The system generates C++20 code that relies on modern compiler optimizations and SIMD instruction sets to achieve performance comparable to the original PlayStation 2 hardware.

Sources: [README.md:27-31](), [CMakeLists.txt:1]()

## Project Status and Limitations

PS2Recomp is currently in experimental development with several important limitations:

### Current Limitations
- **VU1 Microcode**: Limited support for Vector Unit 1 programs
- **Graphics Synthesizer**: Requires external implementation for rendering
- **Hardware Components**: Some PS2-specific features need additional development
- **Compatibility**: Not all games are guaranteed to work correctly

### Development Status
The project is actively seeking contributions and is not considered production-ready. Users should expect ongoing development and potential breaking changes.

Sources: [README.md:1-3](), [README.md:93-97]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [ps2xAnalyzer/CMakeLists.txt](ps2xAnalyzer/CMakeLists.txt)
- [ps2xRecomp/example_config.toml](ps2xRecomp/example_config.toml)

</details>



This page guides you through building PS2Recomp, analyzing a PS2 ELF binary, configuring the recompilation process, generating C++ code, and compiling the final executable. For architectural details about how the system works internally, see [System Architecture](#3). For detailed information about configuration options, see [Configuration File Format](#4.2).

---

## Prerequisites

Before building PS2Recomp, ensure your system meets the following requirements:

| Requirement | Version/Details |
|-------------|----------------|
| **CMake** | 3.21 or higher |
| **C++ Compiler** | C++20 support required |
| **Build Tool** | Ninja (Linux) or native toolchain |
| **Platform** | Linux (GCC/Clang), Windows (MSVC), or ARM64 |

### Platform-Specific Dependencies

**Linux:**
- `ninja-build`
- `libgl-dev`, `libx11-dev`, `libxrandr-dev`, `libxinerama-dev`, `libxcursor-dev`, `libxi-dev` (for Raylib graphics)

**Windows:**
- Visual Studio 2019+ with C++ desktop development workload

**ARM64 (macOS/Linux/Windows):**
- Automatically uses `sse2neon` for SIMD compatibility
- No additional dependencies required beyond base requirements

Sources: [.github/workflows/build.yml:19-22](), [CMakeLists.txt:1-44](), [README.md:46-50]()

---

## Building PS2Recomp

### Clone Repository with Submodules

The project uses several external libraries (ELFIO, toml11, fmt, Raylib) as git submodules.

```bash
git clone --recurse-submodules https://github.com/ran-j/PS2Recomp.git
cd PS2Recomp
```

### Configure Build

**Linux (GCC):**
```bash
export CC=gcc
export CXX=g++
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_FLAGS=-msse4.1 -DCMAKE_CXX_FLAGS=-msse4.1
```

**Linux (Clang):**
```bash
export CC=clang
export CXX=clang++
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_FLAGS=-msse4.1 -DCMAKE_CXX_FLAGS=-msse4.1
```

**Windows (MSVC):**
```cmd
cmake -B build
```

### Build Executables

```bash
cmake --build build --config Release
```

This produces three main executables:
- `ps2_analyzer` - ELF analysis tool
- `ps2_recomp` - Recompilation engine
- `ps2x_tests` - Test suite

Sources: [.github/workflows/build.yml:24-36](), [README.md:52-60](), [CMakeLists.txt:46-51]()

---

## Workflow Overview

The following diagram illustrates the complete workflow from PS2 ELF binary to native executable:

```mermaid
flowchart TD
    Start["PS2 ELF Binary<br/>(game.elf)"]
    
    Step1["ps2_analyzer<br/>ELF Analysis"]
    Config["config.toml<br/>Configuration File"]
    
    Step2["ps2_recomp<br/>Recompilation"]
    
    Generated["Generated C++ Files<br/>- ps2_recompiled_functions.cpp<br/>- ps2_recompiled_functions.h<br/>- ps2_recompiled_stubs.h<br/>- register_functions.cpp"]
    
    Runtime["ps2xRuntime<br/>Libraries"]
    
    Compile["C++ Compiler<br/>(g++/clang++/MSVC)"]
    
    Executable["Native Executable<br/>(your_game)"]
    
    Execute["Execution<br/>with Raylib Window"]
    
    Start --> Step1
    Step1 --> Config
    Config -->|Edit/Review| Step2
    Start --> Step2
    Step2 --> Generated
    Generated --> Compile
    Runtime --> Compile
    Compile --> Executable
    Executable --> Execute
    
    style Step1 fill:#e1f5ff
    style Step2 fill:#ffe1e1
    style Runtime fill:#e1ffe1
    style Config fill:#fff4e1
```

**Workflow Stages:**

1. **Analysis**: `ps2_analyzer` scans the ELF to identify functions, detect patterns, and generate initial configuration
2. **Configuration**: Edit `config.toml` to mark functions as stubs, skips, or patches
3. **Recompilation**: `ps2_recomp` translates R5900 MIPS instructions to C++ code
4. **Compilation**: Standard C++ compiler links generated code with `ps2xRuntime`
5. **Execution**: Native executable runs with PS2 memory/syscall emulation and Raylib graphics

Sources: [README.md:24-30](), [README.md:64-78]()

---

## Step 1: Analyze ELF Binary

The `ps2_analyzer` tool examines the ELF structure and generates a starting configuration file.

### Basic Usage

```bash
./build/ps2xAnalyzer/ps2_analyzer your_game.elf config.toml
```

### With Ghidra Integration (Recommended)

For retail/stripped games without symbols, Ghidra can improve function detection:

1. Open the ELF in Ghidra and perform auto-analysis
2. Export function information: `Window → Functions → Export to CSV`
3. Run analyzer with Ghidra output:

```bash
./build/ps2xAnalyzer/ps2_analyzer your_game.elf config.toml --ghidra functions.csv
```

### What the Analyzer Detects

```mermaid
graph TB
    ElfInput["ELF Binary"]
    
    subgraph "ps2_analyzer"
        Parse["ElfParser<br/>Extract Structure"]
        Decode["R5900Decoder<br/>Decode Instructions"]
        Analyze["ElfAnalyzer<br/>Pattern Detection"]
    end
    
    Detection["Detection Results"]
    
    subgraph "Categorization"
        LibFuncs["Library Functions<br/>(printf, malloc, etc.)"]
        SysFuncs["System Functions<br/>(BIOS, hardware)"]
        GameCode["Game Code<br/>(to recompile)"]
    end
    
    Output["config.toml<br/>Initial Configuration"]
    
    ElfInput --> Parse
    Parse --> Decode
    Decode --> Analyze
    Analyze --> Detection
    
    Detection --> LibFuncs
    Detection --> SysFuncs
    Detection --> GameCode
    
    LibFuncs --> Output
    SysFuncs --> Output
    GameCode --> Output
```

The analyzer examines:
- Function boundaries and control flow
- Call patterns to detect library/system functions
- Jump tables and indirect control flow
- Entry points beyond the ELF entry

Sources: [README.md:64-69](), [ps2xAnalyzer/CMakeLists.txt:7-28]()

---

## Step 2: Configure Recompilation

After analysis, edit `config.toml` to control recompilation behavior. The configuration has several key sections:

### Configuration Structure

```mermaid
graph LR
    ConfigFile["config.toml"]
    
    subgraph "Sections"
        General["[general]<br/>Input/Output Paths<br/>Stub/Skip Lists<br/>Patch Flags"]
        Patches["[patches]<br/>Instruction Replacements<br/>Address Bindings"]
    end
    
    subgraph "Function Categorization"
        Stubs["stubs = []<br/>Functions → Runtime Handlers"]
        Skips["skip = []<br/>Functions → TODO Wrappers"]
        Regular["<default><br/>Functions → Full Recompilation"]
    end
    
    ConfigFile --> General
    ConfigFile --> Patches
    
    General --> Stubs
    General --> Skips
    General --> Regular
```

### Essential Configuration Fields

| Field | Purpose | Example |
|-------|---------|---------|
| `general.input` | Source ELF path | `"path/to/game.elf"` |
| `general.output` | Generated C++ output directory | `"output/"` |
| `general.single_file_output` | Generate one .cpp or multiple | `true` / `false` |
| `general.stubs` | Functions to dispatch to runtime | `["printf", "malloc"]` |
| `general.skip` | Functions to skip (TODO wrapper) | `["abort", "exit"]` |
| `general.patch_cop0` | Patch COP0 instructions | `true` |
| `general.patch_cache` | Patch CACHE instructions | `true` |

### Address Binding (Stripped Games)

When symbols are absent, bind addresses directly to runtime handlers:

```toml
[general]
stubs = [
    "printf",                    # Named function
    "sceCdRead@0x00123456",     # Bind address to handler
    "SifLoadModule@0x00127890", # Another address binding
    "ret0@0x001D9410",          # Generic return-0 handler
]
```

### Instruction Patches

Replace specific instructions at runtime:

```toml
[patches]
instructions = [
    { address = "0x100004", value = "0x00000000" },  # NOP instruction
    { address = "0x100104", value = "0x24040000" },  # Modify immediate
]
```

Sources: [ps2xRecomp/example_config.toml:1-60](), [README.md:79-132]()

---

## Step 3: Run Recompiler

Execute `ps2_recomp` with the configuration file:

```bash
./build/ps2xRecomp/ps2_recomp config.toml
```

### Generated Artifacts

The recompiler produces four main files in the output directory:

```mermaid
graph TB
    Recompiler["ps2_recomp"]
    
    subgraph "Generated Files"
        FuncH["ps2_recompiled_functions.h<br/>Function Declarations"]
        FuncCPP["ps2_recompiled_functions.cpp<br/>Translated C++ Implementation"]
        StubH["ps2_recompiled_stubs.h<br/>Stub Function Declarations"]
        RegCPP["register_functions.cpp<br/>Runtime Registration Code"]
    end
    
    subgraph "Function Types"
        Recompiled["func_ADDR_0xXXXXXX<br/>Full Translation"]
        Stubs["Stub Wrappers<br/>→ Runtime Handlers"]
        Skipped["TODO_NAMED<br/>Placeholder Wrappers"]
        Entry["entry_ADDR_0xXXXXXX<br/>Internal Entry Points"]
    end
    
    Recompiler --> FuncH
    Recompiler --> FuncCPP
    Recompiler --> StubH
    Recompiler --> RegCPP
    
    FuncCPP --> Recompiled
    FuncCPP --> Entry
    StubH --> Stubs
    FuncCPP --> Skipped
```

**File Purposes:**

- **ps2_recompiled_functions.h**: Declares all recompiled functions with signature `void func_ADDR_0xXXXXXX(uint8_t* rdram, R5900Context* ctx)`
- **ps2_recompiled_functions.cpp**: Contains C++ translations of R5900 instructions
- **ps2_recompiled_stubs.h**: Declares stub wrappers for library functions
- **register_functions.cpp**: Implements `registerAllFunctions()` to populate the runtime function dispatch table

Sources: [README.md:71-75](), [.gitignore:16-20]()

---

## Step 4: Build and Link with Runtime

The generated C++ files must be compiled with the `ps2xRuntime` library.

### Integration Structure

```mermaid
graph TB
    subgraph "Generated Code"
        GenFunc["ps2_recompiled_functions.cpp"]
        GenReg["register_functions.cpp"]
        GenHeaders["ps2_recompiled_functions.h<br/>ps2_recompiled_stubs.h"]
    end
    
    subgraph "ps2xRuntime Components"
        Runtime["PS2Runtime"]
        Memory["PS2Memory"]
        Context["R5900Context"]
        Syscalls["Syscall Dispatcher"]
        Stubs["Stub Handlers"]
        GS["GS Emulation"]
        Raylib["Raylib Graphics"]
    end
    
    subgraph "Your Application"
        Main["main.cpp<br/>Initialize Runtime<br/>Load ELF<br/>Start Dispatch Loop"]
    end
    
    Compiler["C++ Compiler"]
    Executable["game_executable"]
    
    GenFunc --> Compiler
    GenReg --> Compiler
    GenHeaders --> Compiler
    
    Runtime --> Compiler
    Memory --> Compiler
    Context --> Compiler
    Syscalls --> Compiler
    Stubs --> Compiler
    GS --> Compiler
    Raylib --> Compiler
    
    Main --> Compiler
    
    Compiler --> Executable
```

### Example CMake Integration

```cmake
# Add generated sources
set(GENERATED_SOURCES
    output/ps2_recompiled_functions.cpp
    output/register_functions.cpp
)

# Create executable
add_executable(my_game
    ${GENERATED_SOURCES}
    src/main.cpp
)

# Link runtime
target_link_libraries(my_game PRIVATE
    ps2_runtime
)

# Include generated headers
target_include_directories(my_game PRIVATE
    output
)
```

### Minimal main.cpp

```cpp
#include "ps2_runtime.h"
#include "ps2_recompiled_functions.h"

extern void registerAllFunctions(PS2Runtime* runtime);

int main(int argc, char** argv) {
    PS2Runtime runtime;
    
    // Load ELF into runtime memory
    runtime.loadELF("game.elf");
    
    // Register recompiled functions
    registerAllFunctions(&runtime);
    
    // Start execution
    runtime.dispatchLoop();
    
    return 0;
}
```

Sources: [README.md:77](), [CMakeLists.txt:46-48]()

---

## Step 5: Execute and Debug

Run the compiled executable:

```bash
./my_game
```

### Execution Flow

```mermaid
sequenceDiagram
    participant Exe as "Executable"
    participant Runtime as "PS2Runtime"
    participant FuncTable as "Function Table"
    participant GenCode as "Generated Code"
    participant Display as "Raylib Window"
    
    Exe->>Runtime: Initialize
    Exe->>Runtime: loadELF("game.elf")
    Runtime->>Runtime: Map segments to memory
    Exe->>Runtime: registerAllFunctions()
    Runtime->>FuncTable: Populate address → function map
    
    Exe->>Runtime: dispatchLoop()
    
    loop Execution Cycle
        Runtime->>FuncTable: lookupFunction(ctx->pc)
        FuncTable->>GenCode: Execute func_ADDR_0xXXXXXX()
        GenCode->>Runtime: Access memory/registers
        GenCode->>Runtime: handleSyscall() if needed
        GenCode->>GenCode: Update ctx->pc
        Runtime->>Display: Upload framebuffer (if changed)
    end
```

### Common Startup Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Function not found at 0xXXXXXX" | Address not in function table | Add to `stubs` or check ELF entry point |
| "TODO: Unimplemented syscall" | Syscall not implemented | Implement handler in `ps2_syscalls` namespace |
| Black screen | GS not uploading frames | Check GS register writes and framebuffer logic |
| Immediate crash | Invalid memory access | Check address translation in `PS2Memory` |

Sources: [README.md:134-143](), [README.md:162-169]()

---

## Testing Your Build

Validate the build with the test suite:

```bash
# Linux/macOS
./build/ps2xTest/ps2x_tests

# Windows
.\build\ps2xTest\Release\ps2x_tests.exe
```

The test suite validates:
- R5900 instruction decoding
- Code generation correctness
- Recompiler functionality
- Runtime memory operations

Sources: [.github/workflows/build.yml:38-39](), [.github/workflows/build.yml:69-72]()

---

## Next Steps

After successfully building and running your first recompiled game:

1. **Refine Configuration**: Iteratively identify and categorize more functions - see [Configuration File Format](#4.2)
2. **Implement Stubs**: Add missing runtime handlers for game-specific functions - see [Stub Handlers](#6.4)
3. **Debug Issues**: Use the iterative workflow described in [README.md:162-169]()
4. **Explore Architecture**: Understand the internal systems - see [System Architecture](#3)

Sources: [README.md:162-176]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xAnalyzer/src/elf_analyzer.cpp](ps2xAnalyzer/src/elf_analyzer.cpp)
- [ps2xRecomp/src/lib/ps2_recompiler.cpp](ps2xRecomp/src/lib/ps2_recompiler.cpp)
- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)

</details>



This document describes the complete system architecture of PS2Recomp, including the three major components (analyzer, recompiler, runtime), their interactions, data flow through the pipeline, and key classes responsible for transforming PS2 ELF binaries into executable host code.

For details on building and using the tools, see [Getting Started](#2). For implementation details of individual components, see [ps2xAnalyzer](#4), [ps2xRecomp](#5), and [ps2xRuntime](#6).

---

## System Overview

PS2Recomp implements a three-stage pipeline for static recompilation of PlayStation 2 executables:

1. **Analysis Stage**: `ElfAnalyzer` scans the PS2 ELF binary to identify functions, detect patterns, and generate initial configuration
2. **Recompilation Stage**: `PS2Recompiler` translates R5900 machine code to C++ source files using configuration guidance
3. **Execution Stage**: `PS2Runtime` provides the execution environment for recompiled code, including CPU state, memory management, and system services

The configuration layer (TOML files) serves as the control interface between stages, allowing manual refinement of recompilation strategy.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:681-850](), [ps2xAnalyzer/src/elf_analyzer.cpp:30-91](), [ps2xRuntime/include/ps2_runtime.h:345-504]()

---

## Component Architecture

```mermaid
graph TB
    subgraph Input["Input Files"]
        ELF["PS2 ELF Binary<br/>(game.elf)"]
        GhidraCSV["Ghidra Function Map<br/>(optional CSV)"]
    end
    
    subgraph AnalyzerComp["ps2xAnalyzer Component"]
        ElfAnalyzer["ElfAnalyzer"]
        AnalyzerParser["ElfParser"]
        AnalyzerDecoder["R5900Decoder"]
        
        ElfAnalyzer -->|"parse()"| AnalyzerParser
        ElfAnalyzer -->|"decodeInstruction()"| AnalyzerDecoder
    end
    
    subgraph ConfigLayer["Configuration Layer"]
        ConfigTOML["config.toml<br/>- general.input/output<br/>- stubs array<br/>- skip array<br/>- patches.instructions<br/>- mmio table<br/>- jump_tables"]
        ConfigMgr["ConfigManager<br/>loadConfig()"]
        
        ConfigMgr -->|"reads"| ConfigTOML
    end
    
    subgraph RecompComp["ps2xRecomp Component"]
        PS2Recomp["PS2Recompiler"]
        RecompParser["ElfParser"]
        RecompDecoder["R5900Decoder"]
        CodeGen["CodeGenerator"]
        
        PS2Recomp -->|"parse()"| RecompParser
        PS2Recomp -->|"decodeInstruction()"| RecompDecoder
        PS2Recomp -->|"generateFunction()"| CodeGen
        PS2Recomp -->|"initialize()"| ConfigMgr
    end
    
    subgraph GenArtifacts["Generated C++ Files"]
        FuncH["ps2_recompiled_functions.h<br/>Function declarations"]
        FuncCPP["ps2_recompiled_functions.cpp<br/>Function implementations"]
        StubsH["ps2_recompiled_stubs.h<br/>Stub declarations"]
        RegCPP["register_functions.cpp<br/>registerAllFunctions()"]
    end
    
    subgraph RuntimeComp["ps2xRuntime Component"]
        PS2Runtime["PS2Runtime<br/>- m_cpuContext: R5900Context<br/>- m_memory: PS2Memory<br/>- m_functionTable"]
        R5900Ctx["R5900Context<br/>- r[32]: __m128i<br/>- pc, hi, lo<br/>- cop0/cop1/cop2 state"]
        PS2Mem["PS2Memory<br/>- rdram[PS2_RAM_SIZE]<br/>- scratchpad<br/>- gs_vram"]
        
        PS2Runtime -->|"contains"| R5900Ctx
        PS2Runtime -->|"contains"| PS2Mem
    end
    
    subgraph HostExec["Host Compilation & Execution"]
        CppCompiler["C++ Compiler<br/>(GCC/Clang/MSVC)"]
        Executable["Native Executable"]
        
        CppCompiler -->|"links"| Executable
    end
    
    ELF --> ElfAnalyzer
    GhidraCSV -.->|"optional"| ElfAnalyzer
    ElfAnalyzer -->|"generateToml()"| ConfigTOML
    
    ConfigMgr --> PS2Recomp
    ELF --> PS2Recomp
    
    PS2Recomp -->|"generateOutput()"| FuncH
    PS2Recomp -->|"generateOutput()"| FuncCPP
    PS2Recomp -->|"generateStubHeader()"| StubsH
    PS2Recomp -->|"generateOutput()"| RegCPP
    
    FuncH --> CppCompiler
    FuncCPP --> CppCompiler
    StubsH --> CppCompiler
    RegCPP --> CppCompiler
    PS2Runtime --> CppCompiler
    
    Executable -->|"calls"| PS2Runtime
    
    style ElfAnalyzer fill:#e1f5ff,stroke:#333,stroke-width:2px
    style PS2Recomp fill:#ffe1e1,stroke:#333,stroke-width:2px
    style PS2Runtime fill:#e1ffe1,stroke:#333,stroke-width:2px
    style ConfigTOML fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Component Architecture with Key Classes**

This diagram shows the actual classes involved in each component and their interactions. The analyzer produces configuration, the recompiler generates C++ code guided by that configuration, and the runtime provides the execution environment after host compilation.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:681-686](), [ps2xAnalyzer/src/elf_analyzer.cpp:30-38](), [ps2xRuntime/include/ps2_runtime.h:345-358]()

---

## ps2xAnalyzer Component

The `ElfAnalyzer` class orchestrates the analysis phase. It performs:

| Analysis Pass | Purpose | Key Methods |
|---------------|---------|-------------|
| Entry Point Analysis | Identifies execution entry and called functions | `analyzeEntryPoint()` |
| Library Detection | Identifies standard library and PS2 API functions | `analyzeLibraryFunctions()`, `isLibraryFunction()` |
| Control Flow | Builds CFGs and identifies call graphs | `analyzeControlFlow()`, `buildCFG()` |
| Jump Table Detection | Detects switch statement jump tables | `detectJumpTables()`, `detectJumpTablesForHeuristics()` |
| Data Usage | Tracks global pointer and MMIO accesses | `analyzeDataUsage()` |
| Pattern Recognition | Identifies memcpy/memset patterns | `identifyMemcpyPattern()`, `identifyMemsetPattern()` |
| Patch Identification | Detects self-modifying code | `identifyPotentialPatches()`, `tryPatchSelfModifyingStore()` |

The analyzer maintains several internal data structures:

- `m_libFunctions`: Functions to stub (e.g., standard library calls)
- `m_skipFunctions`: Functions to skip (e.g., hardware I/O, BIOS calls)
- `m_patches`: Instruction-level patches (address → replacement)
- `m_jumpTables`: Detected jump table structures
- `m_mmioByInstructionAddress`: MMIO access locations

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:41-91](), [ps2xAnalyzer/src/elf_analyzer.cpp:93-300]()

---

## ps2xRecomp Component

The `PS2Recompiler` class coordinates the recompilation process:

```mermaid
graph TB
    Init["initialize()<br/>Load config & ELF"]
    Decode["recompile()<br/>Decode all functions"]
    Discovery["discoverAdditionalEntryPoints()<br/>Find mid-function targets"]
    Reslice["resliceEntryFunctionsImpl()<br/>Adjust function boundaries"]
    Generate["generateOutput()<br/>Produce C++ files"]
    
    Init --> Decode
    Decode --> Discovery
    Discovery --> Reslice
    Reslice --> Generate
    
    subgraph FunctionProcessing["Function Processing Loop"]
        CheckStub{"isStubFunction()"}
        CheckSkip{"shouldSkipFunction()"}
        DecodeFunc["decodeFunction()<br/>R5900Decoder"]
        
        CheckStub -->|"yes"| MarkStub["function.isStub = true"]
        CheckStub -->|"no"| CheckSkip
        CheckSkip -->|"yes"| MarkSkip["function.isSkipped = true"]
        CheckSkip -->|"no"| DecodeFunc
        DecodeFunc --> MarkRecomp["function.isRecompiled = true"]
    end
    
    Decode --> FunctionProcessing
    
    subgraph CodeGeneration["Code Generation Phase"]
        GenHeader["generateFunctionHeader()<br/>ps2_recompiled_functions.h"]
        GenStubs["Generate stub wrappers<br/>ps2_syscalls/ps2_stubs dispatch"]
        GenCode["CodeGenerator::generateFunction()<br/>MIPS → C++ translation"]
        GenReg["generateFunctionRegistration()<br/>register_functions.cpp"]
    end
    
    Generate --> GenHeader
    Generate --> GenStubs
    Generate --> GenCode
    Generate --> GenReg
    
    style Init fill:#e1f5ff,stroke:#333,stroke-width:2px
    style DecodeFunc fill:#ffcccc,stroke:#333,stroke-width:2px
    style GenCode fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**PS2Recompiler Processing Pipeline**

The recompiler processes functions in multiple passes: initial decoding categorizes functions as stub/skip/recompile, entry point discovery identifies jump targets within functions, and code generation produces appropriate C++ for each category.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:681-850](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:852-912](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:914-1148]()

### Function Categorization

Each `Function` object is categorized during recompilation:

- **Recompiled** (`isRecompiled = true`): Regular game code translated to C++
- **Stub** (`isStub = true`): Library functions dispatched to runtime handlers via `ps2_syscalls::` or `ps2_stubs::`
- **Skipped** (`isSkipped = true`): Hardware/system functions wrapped with `ps2_stubs::TODO_NAMED()`

Configuration controls this categorization:

```toml
# config.toml structure
[general]
input = "game.elf"
output = "output/"
single_file_output = false

stubs = ["malloc", "printf", "CreateThread@0x00123456"]
skip = ["FlushCache", "DIntr"]

[patches]
instructions = [
  { address = "0x100234", value = "0x00000000" }  # NOP syscall
]

[mmio]
"0x100580" = "0x10008000"  # Instruction at 0x100580 accesses MMIO 0x10008000
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:688-750](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1347-1355](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1357-1369]()

### Entry Point Discovery

The `discoverAdditionalEntryPoints()` method identifies mid-function jump targets:

1. Scans all decoded instructions for `J`/`JAL` targets
2. Checks if target address falls within an existing function
3. If so, creates an `entry_` function starting at that address
4. Slices instructions from containing function
5. Repeats until no new entries are found

This handles cases where the linker places multiple entry points within a single symbol, common in PS2 executables.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1241-1263](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:244-513]()

---

## ps2xRuntime Component

The `PS2Runtime` class provides the execution environment for recompiled code:

```mermaid
graph TB
    subgraph RuntimeCore["PS2Runtime Core"]
        Runtime["PS2Runtime"]
        FuncTable["m_functionTable<br/>unordered_map&lt;uint32_t, RecompiledFunction*&gt;"]
        StopFlag["m_stopRequested<br/>atomic&lt;bool&gt;"]
        
        Runtime -->|"contains"| FuncTable
        Runtime -->|"contains"| StopFlag
    end
    
    subgraph CPUState["CPU State"]
        R5900["R5900Context<br/>m_cpuContext"]
        GPRs["r[32]: __m128i<br/>128-bit GPRs"]
        Control["pc, hi, lo, sa"]
        VU0["vu0_vf[32]: __m128<br/>vu0_q, vu0_acc"]
        COP0["cop0_status, cop0_cause<br/>cop0_epc, cop0_index"]
        COP1["f[32]: float<br/>fcr31"]
        COP2["cop2_ccr[32]"]
        
        R5900 -->|"contains"| GPRs
        R5900 -->|"contains"| Control
        R5900 -->|"contains"| VU0
        R5900 -->|"contains"| COP0
        R5900 -->|"contains"| COP1
        R5900 -->|"contains"| COP2
        
        Runtime -->|"m_cpuContext"| R5900
    end
    
    subgraph MemorySubsys["Memory Subsystem"]
        PS2Mem["PS2Memory<br/>m_memory"]
        RDRAM["rdram: uint8_t[PS2_RAM_SIZE]<br/>32MB main memory"]
        Scratch["scratchpad: uint8_t[16KB]"]
        GSVRAM["gs_vram: uint8_t[4MB]"]
        
        PS2Mem -->|"contains"| RDRAM
        PS2Mem -->|"contains"| Scratch
        PS2Mem -->|"contains"| GSVRAM
        
        Runtime -->|"m_memory"| PS2Mem
    end
    
    subgraph GuestHeap["Guest Heap Manager"]
        HeapBlocks["m_guestHeapBlocks<br/>vector&lt;GuestHeapBlock&gt;"]
        HeapBase["m_guestHeapBase"]
        HeapEnd["m_guestHeapEnd"]
        HeapMutex["m_guestHeapMutex"]
        
        Runtime -->|"manages"| HeapBlocks
        Runtime -->|"tracks"| HeapBase
        Runtime -->|"tracks"| HeapEnd
        Runtime -->|"protects with"| HeapMutex
    end
    
    subgraph Execution["Execution Loop"]
        DispatchLoop["dispatchLoop()"]
        LookupFunc["lookupFunction(pc)"]
        Execute["RecompiledFunction(rdram, ctx, runtime)"]
        
        DispatchLoop -->|"loop"| LookupFunc
        LookupFunc -->|"if found"| Execute
        Execute -->|"updates pc"| DispatchLoop
    end
    
    Runtime -->|"calls"| DispatchLoop
    DispatchLoop -->|"reads"| R5900
    LookupFunc -->|"queries"| FuncTable
    Execute -->|"accesses"| PS2Mem
    Execute -->|"modifies"| R5900
    
    style Runtime fill:#e1ffe1,stroke:#333,stroke-width:2px
    style R5900 fill:#ffcccc,stroke:#333,stroke-width:2px
    style PS2Mem fill:#ccffcc,stroke:#333,stroke-width:2px
```

**PS2Runtime Class Structure**

The runtime maintains CPU state in `R5900Context`, guest memory in `PS2Memory`, and the function dispatch table. The execution loop continuously fetches PC and dispatches to recompiled functions.

Sources: [ps2xRuntime/include/ps2_runtime.h:345-504](), [ps2xRuntime/include/ps2_runtime.h:39-160]()

### R5900Context Structure

The `R5900Context` struct mirrors the PS2's Emotion Engine CPU state:

- **General Purpose Registers**: `r[32]` as 128-bit `__m128i` (supporting PS2's 128-bit GPRs)
- **Program Counter**: `pc` (uint32_t)
- **Multiply/Divide**: `hi`, `lo`, `hi1`, `lo1` (64-bit)
- **VU0 Macro Mode**: `vu0_vf[32]` (vector float), `vi[16]` (vector integer), `vu0_acc`, `vu0_q`
- **COP0 System Control**: `cop0_status`, `cop0_cause`, `cop0_epc`, `cop0_entryhi`, etc.
- **COP1 FPU**: `f[32]` (float), `fcr31` (control/status)
- **COP2 VU0 Control**: `cop2_ccr[32]`

Helper functions provide register access:
- `getRegU32(ctx, reg)` - Read GPR as 32-bit unsigned
- `setReturnU32(ctx, value)` - Set `$v0` return register
- `setReturnU64(ctx, value)` - Set 64-bit return (`$v0`/`$v1`)

Sources: [ps2xRuntime/include/ps2_runtime.h:38-160](), [ps2xRuntime/include/ps2_runtime.h:162-189]()

### Memory Management

The `PS2Memory` class provides:

- **Main RAM**: 32MB `rdram` buffer masked to `PS2_RAM_MASK`
- **Scratchpad**: 16KB fast local memory at `PS2_SCRATCHPAD_BASE`
- **GS VRAM**: 4MB graphics memory at `PS2_GS_VRAM_BASE`
- **MMIO Regions**: I/O registers, timers, DMA controllers

The `PS2Runtime` provides access methods that handle address translation and special regions:

- `Load8/Load16/Load32/Load64/Load128()` - Memory loads with MMIO handling
- `Store8/Store16/Store32/Store64/Store128()` - Memory stores with MMIO handling
- `isSpecialAddress()` - Checks for BIOS, scratchpad, I/O, VU memory regions

Guest heap management supports PS2-side dynamic allocation:

- `configureGuestHeap(base, limit)` - Set heap region in guest address space
- `guestMalloc(size, alignment)` - Allocate guest memory, returns guest address
- `guestFree(guestAddr)` - Free guest memory block
- `guestRealloc(guestAddr, newSize)` - Reallocate guest block

Sources: [ps2xRuntime/include/ps2_runtime.h:24](), [ps2xRuntime/include/ps2_runtime.h:391-412](), [ps2xRuntime/include/ps2_runtime.h:414-444](), [ps2xRuntime/include/ps2_runtime.h:453-484]()

### Function Dispatch

The runtime uses a PC-based dispatch model:

1. **Registration**: `registerFunction(address, func)` populates `m_functionTable`
2. **Lookup**: `lookupFunction(pc)` returns `RecompiledFunction*` from table
3. **Execution**: Function pointer is invoked with signature:
   ```cpp
   using RecompiledFunction = void (*)(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
   ```
4. **Dispatch Loop**: `dispatchLoop()` continuously fetches `ctx->pc` and dispatches

The generated `registerAllFunctions()` function in `register_functions.cpp` populates the dispatch table:

```cpp
void registerAllFunctions(PS2Runtime* runtime) {
    runtime->registerFunction(0x00100000, func_main_0x00100000);
    runtime->registerFunction(0x00100120, func_helper_0x00100120);
    // ... all recompiled, stub, and skip functions
}
```

Sources: [ps2xRuntime/include/ps2_runtime.h:365-369](), [ps2xRuntime/include/ps2_runtime.h:398]()

---

## Configuration Layer

The TOML configuration file bridges the analyzer and recompiler:

| Section | Purpose | Example |
|---------|---------|---------|
| `[general]` | Input/output paths, compilation options | `input = "game.elf"`<br/>`output = "output/"`<br/>`single_file_output = false` |
| `stubs` | Functions to dispatch to runtime handlers | `["malloc", "CreateThread@0x123456"]` |
| `skip` | Functions to wrap with TODO stubs | `["FlushCache", "DIntr"]` |
| `[patches]` | Instruction-level replacements | `{ address = "0x100234", value = "0x0" }` |
| `[mmio]` | MMIO access annotations | `"0x100580" = "0x10008000"` |
| `[jump_tables]` | Switch statement jump tables | `[[jump_tables.table]]`<br/>`address = "0x102000"`<br/>`entries = [...]` |

The `ConfigManager` class loads and validates configuration:

- `loadConfig()` - Parses TOML using toml11 library
- Validates address formats and instruction patches
- Resolves function selectors (`"name@0xADDR"` syntax)
- Builds lookup maps for `m_stubFunctions`, `m_skipFunctions`, `m_patches`

Patch policy flags control automatic transformation:

- `patch_syscalls = false` - Preserve `SYSCALL` instructions for runtime handling
- `patch_cop0 = true` - Replace COP0 privileged instructions with NOPs
- `patch_cache = true` - Replace cache control instructions with NOPs

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:688-750](), [ps2xAnalyzer/src/elf_analyzer.cpp:93-300]()

---

## Data Flow Through System

```mermaid
sequenceDiagram
    participant User
    participant Analyzer as ElfAnalyzer
    participant ConfigFile as config.toml
    participant Recomp as PS2Recompiler
    participant CodeGen as CodeGenerator
    participant CppFiles as Generated C++ Files
    participant Compiler as Host C++ Compiler
    participant Runtime as PS2Runtime
    participant Exec as dispatchLoop()
    
    User->>Analyzer: ./ps2_analyzer game.elf config.toml
    activate Analyzer
    Analyzer->>Analyzer: parse()<br/>extractFunctions()
    Analyzer->>Analyzer: analyzeControlFlow()<br/>detectJumpTables()
    Analyzer->>Analyzer: analyzeLibraryFunctions()<br/>categorizeFunction()
    Analyzer->>ConfigFile: generateToml()
    deactivate Analyzer
    
    User->>ConfigFile: Edit stubs/skip/patches
    
    User->>Recomp: ./ps2_recomp config.toml
    activate Recomp
    Recomp->>ConfigFile: loadConfig()
    Recomp->>Recomp: initialize()<br/>parse ELF
    Recomp->>Recomp: recompile()<br/>decodeFunction() for each
    Recomp->>Recomp: discoverAdditionalEntryPoints()<br/>resliceEntryFunctionsImpl()
    
    loop For each function
        alt isStub
            Recomp->>CodeGen: Generate stub wrapper<br/>ps2_syscalls/stubs dispatch
        else isSkipped
            Recomp->>CodeGen: Generate TODO_NAMED wrapper
        else isRecompiled
            Recomp->>CodeGen: generateFunction()<br/>MIPS → C++ translation
        end
    end
    
    Recomp->>CppFiles: Write ps2_recompiled_functions.h/.cpp
    Recomp->>CppFiles: Write ps2_recompiled_stubs.h
    Recomp->>CppFiles: Write register_functions.cpp
    deactivate Recomp
    
    User->>Compiler: Build generated code + ps2xRuntime
    activate Compiler
    Compiler->>Compiler: Compile C++ files with SSE4.1/-msse4.1
    Compiler->>Compiler: Link with Raylib, ELFIO, etc.
    Compiler->>Runtime: Produce executable
    deactivate Compiler
    
    User->>Runtime: Run executable
    activate Runtime
    Runtime->>Runtime: initialize()<br/>loadELF()<br/>registerAllFunctions()
    Runtime->>Exec: run() → dispatchLoop()
    activate Exec
    
    loop Execution
        Exec->>Exec: pc = ctx->pc
        Exec->>Runtime: lookupFunction(pc)
        Runtime->>Exec: RecompiledFunction*
        Exec->>Exec: func(rdram, ctx, runtime)
        Exec->>Exec: Update ctx->pc
        
        opt Memory Access
            Exec->>Runtime: Load/Store operations
        end
        
        opt Syscall
            Exec->>Runtime: handleSyscall(ctx)
        end
    end
    
    deactivate Exec
    deactivate Runtime
```

**Complete Data Flow from Analysis to Execution**

This sequence shows how the user interacts with each tool in sequence: the analyzer produces configuration, the user refines it, the recompiler generates C++ code, the host compiler builds it, and finally the runtime executes the translated code via the dispatch loop.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:41-91](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:852-912](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:914-1148]()

---

## Generated Artifacts

The recompiler produces four primary C++ files:

### ps2_recompiled_functions.h

Contains forward declarations for all recompiled functions:

```cpp
#ifndef PS2_RECOMPILED_FUNCTIONS_H
#define PS2_RECOMPILED_FUNCTIONS_H

#include <cstdint>

struct R5900Context;
class PS2Runtime;

void func_main_0x00100000(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
void func_helper_0x00100120(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
void entry_0x00100240_0x00100280(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
// ... all functions

#endif
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1201-1239]()

### ps2_recompiled_functions.cpp

Contains implementations of recompiled functions. In single-file mode, all functions are combined here. Otherwise, each function gets its own `.cpp` file:

```cpp
#include "ps2_recompiled_functions.h"
#include "ps2_runtime_macros.h"
#include "ps2_runtime.h"

void func_main_0x00100000(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime) {
    // Generated C++ code from R5900 instructions
    // Uses PS2_* macros for operations
    // Handles branch delay slots, jump tables, etc.
}
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1037-1086]()

### ps2_recompiled_stubs.h

Contains declarations for stub and skip function wrappers:

```cpp
#pragma once

#include <cstdint>
#include "ps2_runtime.h"
#include "ps2_syscalls.h"

void func_malloc_0x00101000(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
void func_FlushCache_0x00101020(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
// ... all stubs and skips
```

Each stub/skip function body dispatches to the appropriate runtime handler:

```cpp
void func_malloc_0x00101000(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime) {
    const uint32_t __entryPc = ctx->pc;
    ps2_stubs::malloc(rdram, ctx, runtime);  // or ps2_syscalls::CreateThread, etc.
    if (ctx->pc == __entryPc) {
        ctx->pc = getRegU32(ctx, 31);  // Default return via $ra
    }
}
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1150-1199](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:979-1033]()

### register_functions.cpp

Contains the `registerAllFunctions()` implementation that populates the runtime's dispatch table:

```cpp
#include "ps2_runtime.h"
#include "ps2_recompiled_functions.h"

void registerAllFunctions(PS2Runtime* runtime) {
    runtime->registerFunction(0x00100000, func_main_0x00100000);
    runtime->registerFunction(0x00100120, func_helper_0x00100120);
    runtime->registerFunction(0x00100240, entry_0x00100240_0x00100280);
    runtime->registerFunction(0x00101000, func_malloc_0x00101000);
    // ... all functions (recompiled, stubs, skips)
}
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1133-1141]()

---

## Key Interfaces and Types

### Function Type

The `Function` struct represents a function during analysis and recompilation:

```cpp
struct Function {
    std::string name;              // Symbol name or "func_0xADDR"
    uint32_t start;                // Start address
    uint32_t end;                  // End address (exclusive)
    bool isRecompiled;             // True if generating C++ translation
    bool isStub;                   // True if dispatching to stub handler
    bool isSkipped;                // True if wrapping with TODO_NAMED
    std::vector<Instruction> instructions;  // Decoded instructions (analyzer)
};
```

Sources: Referenced in [ps2xRecomp/src/lib/ps2_recompiler.cpp:75-78](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:860-887]()

### Instruction Type

The `Instruction` struct represents a decoded R5900 instruction:

```cpp
struct Instruction {
    uint32_t address;              // Instruction address
    uint32_t raw;                  // Raw 32-bit instruction word
    uint32_t opcode;               // Primary opcode (bits 26-31)
    uint32_t rs, rt, rd;           // Register fields
    uint32_t sa;                   // Shift amount
    uint32_t function;             // Function field (R-type)
    uint32_t immediate;            // 16-bit immediate
    uint32_t target;               // 26-bit jump target
    
    bool isBranch;                 // Branch instruction
    bool isJump;                   // Jump instruction
    bool isCall;                   // JAL/JALR
    bool isReturn;                 // JR $ra
    bool hasDelaySlot;             // Has branch delay slot
    bool isMMI;                    // MMI extension instruction
    bool isVU;                     // VU0 macro mode instruction
    bool isMultimedia;             // MMI or VU instruction
    bool isMmio;                   // Accesses MMIO (from config)
    uint32_t mmioAddress;          // MMIO target address
};
```

Sources: Referenced in [ps2xRecomp/src/lib/ps2_recompiler.cpp:1309-1319](), [ps2xAnalyzer/src/elf_analyzer.cpp:692-693]()

### RecompiledFunction Type

The function pointer type used for all generated functions:

```cpp
using RecompiledFunction = void (*)(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
```

All generated functions match this signature:
- `rdram`: Pointer to guest main memory (32MB)
- `ctx`: Pointer to CPU state (registers, PC, coprocessor state)
- `runtime`: Pointer to runtime services (syscalls, memory management, dispatch)

Sources: [ps2xRuntime/include/ps2_runtime.h:365]()

### Section and Symbol Types

The `Section` struct represents ELF sections:

```cpp
struct Section {
    std::string name;              // Section name (.text, .data, etc.)
    uint32_t address;              // Load address
    uint32_t size;                 // Size in bytes
    bool isCode;                   // True for executable sections
    bool isBSS;                    // True for BSS sections
};
```

The `Symbol` struct represents ELF symbols:

```cpp
struct Symbol {
    std::string name;              // Symbol name
    uint32_t address;              // Symbol address
    uint32_t size;                 // Symbol size
    bool isFunction;               // True for function symbols
};
```

Sources: Referenced in [ps2xRecomp/src/lib/ps2_recompiler.cpp:749-752](), [ps2xAnalyzer/src/elf_analyzer.cpp:52-54]()

---

## Summary

The PS2Recomp system architecture implements a three-stage pipeline:

1. **ElfAnalyzer** extracts and analyzes functions, identifying patterns and generating initial configuration
2. **PS2Recompiler** translates R5900 machine code to C++ based on configuration, categorizing functions and discovering entry points
3. **PS2Runtime** executes recompiled code via PC-based dispatch, providing CPU state, memory management, and system services

The configuration layer provides manual control over the recompilation strategy, allowing users to refine stub/skip categorization and apply instruction patches. Generated C++ files link with the runtime to produce a native executable that can run PS2 software on the host platform.

For detailed information on each component, see [ps2xAnalyzer](#4), [ps2xRecomp](#5), and [ps2xRuntime](#6).

---

# Page: ps2xAnalyzer: ELF Analysis and Configuration

# ps2xAnalyzer: ELF Analysis and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ps2xAnalyzer/src/elf_analyzer.cpp](ps2xAnalyzer/src/elf_analyzer.cpp)
- [ps2xRecomp/example_config.toml](ps2xRecomp/example_config.toml)

</details>



## Purpose and Scope

The ps2xAnalyzer component performs automated static analysis of PS2 ELF binaries to extract metadata, identify code patterns, and generate an initial configuration file for the recompiler. This analysis phase helps bridge the gap between raw machine code and a structured recompilation strategy by detecting library functions, control flow patterns, jump tables, and other PS2-specific constructs.

This page covers the analyzer's architecture, analysis algorithms, and configuration generation. For the actual recompilation process that consumes this configuration, see [ps2xRecomp: Static Recompilation System](#5). For the configuration file format details, see [Configuration File Format](#4.2). For the detailed analysis process, see [ELF Analysis Process](#4.1).

## Analyzer Architecture

The `ElfAnalyzer` class coordinates multiple analysis passes over a PS2 ELF binary, accumulating metadata that informs recompilation decisions.

```mermaid
graph TB
    subgraph "Input Layer"
        ELF["PS2 ELF Binary"]
        GhidraCSV["Ghidra Function Map<br/>(Optional CSV)"]
    end
    
    subgraph "ElfAnalyzer Class"
        Parser["ElfParser<br/>m_elfParser"]
        Decoder["R5900Decoder<br/>m_decoder"]
        
        Analyzer["ElfAnalyzer<br/>Main Coordinator"]
        
        Analyzer --> Parser
        Analyzer --> Decoder
    end
    
    subgraph "Analysis Passes"
        Entry["analyzeEntryPoint()"]
        DataUse["analyzeDataUsage()"]
        Patches["identifyPotentialPatches()"]
        CFG["analyzeControlFlow()"]
        JumpTbl["detectJumpTables()"]
        LibFunc["analyzeLibraryFunctions()"]
        Perf["analyzePerformanceCriticalPaths()"]
        Recur["identifyRecursiveFunctions()"]
        RegUse["analyzeRegisterUsage()"]
        Sig["analyzeFunctionSignatures()"]
        OptPatch["optimizePatches()"]
    end
    
    subgraph "Internal State"
        Functions["m_functions<br/>Function List"]
        Symbols["m_symbols<br/>Symbol Table"]
        Sections["m_sections<br/>Section Info"]
        Relocs["m_relocations<br/>Relocation Table"]
        
        LibSet["m_libFunctions<br/>Stub Candidates"]
        SkipSet["m_skipFunctions<br/>Skip Candidates"]
        PatchMap["m_patches<br/>Instruction Patches"]
        JumpTables["m_jumpTables<br/>Jump Table Info"]
        MMIO["m_mmioByInstructionAddress<br/>MMIO Access Map"]
    end
    
    subgraph "Output"
        TOML["config.toml<br/>Recompiler Configuration"]
    end
    
    ELF --> Parser
    GhidraCSV -.-> Analyzer
    Parser --> Functions
    Parser --> Symbols
    Parser --> Sections
    Parser --> Relocs
    
    Decoder --> Entry
    Decoder --> DataUse
    Decoder --> Patches
    Decoder --> CFG
    Decoder --> JumpTbl
    Decoder --> Perf
    Decoder --> Recur
    Decoder --> RegUse
    Decoder --> Sig
    
    Entry --> LibSet
    Entry --> SkipSet
    LibFunc --> LibSet
    LibFunc --> SkipSet
    DataUse --> MMIO
    Patches --> PatchMap
    JumpTbl --> JumpTables
    OptPatch --> PatchMap
    OptPatch --> SkipSet
    
    LibSet --> TOML
    SkipSet --> TOML
    PatchMap --> TOML
    JumpTables --> TOML
    MMIO --> TOML
    
    Analyzer -.->|"analyze()"| Entry
    Entry --> DataUse
    DataUse --> Patches
    Patches --> CFG
    CFG --> JumpTbl
    JumpTbl --> Perf
    Perf --> Recur
    Recur --> RegUse
    RegUse --> Sig
    Sig --> LibFunc
    LibFunc --> OptPatch
    
    Analyzer -.->|"generateToml()"| TOML
```

**Analyzer Component Structure and Data Flow**

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:30-91]()

## Core Analysis Pipeline

The `analyze()` method orchestrates a sequence of specialized analysis passes, each building on the results of previous passes.

```mermaid
sequenceDiagram
    participant Client
    participant Analyzer as ElfAnalyzer
    participant Parser as ElfParser
    participant Decoder as R5900Decoder
    participant State as Internal State
    
    Client->>Analyzer: analyze()
    Analyzer->>Parser: parse()
    Parser-->>Analyzer: success/failure
    
    Analyzer->>Parser: extractFunctions()
    Parser-->>State: m_functions
    
    Analyzer->>Parser: extractSymbols()
    Parser-->>State: m_symbols
    
    Analyzer->>Parser: getSections()
    Parser-->>State: m_sections
    
    Analyzer->>Parser: getRelocations()
    Parser-->>State: m_relocations
    
    Note over Analyzer: Begin Analysis Passes
    
    Analyzer->>Analyzer: analyzeEntryPoint()
    Note over Analyzer: Identifies entry function<br/>Forces recompilation<br/>Detects system calls
    
    Analyzer->>Analyzer: analyzeDataUsage()
    Note over Analyzer: Tracks global data<br/>Detects MMIO access<br/>Identifies array patterns
    
    Analyzer->>Analyzer: identifyPotentialPatches()
    Note over Analyzer: Finds self-modifying code<br/>Records patch candidates
    
    Analyzer->>Analyzer: analyzeControlFlow()
    Note over Analyzer: Builds CFGs<br/>Maps function calls
    
    Analyzer->>Analyzer: detectJumpTables()
    Note over Analyzer: Switch statement detection<br/>Records table entries
    
    Analyzer->>Analyzer: analyzePerformanceCriticalPaths()
    Note over Analyzer: Identifies tight loops<br/>Flags SIMD usage
    
    Analyzer->>Analyzer: identifyRecursiveFunctions()
    Note over Analyzer: SCC detection<br/>Mutual recursion
    
    Analyzer->>Analyzer: analyzeRegisterUsage()
    Note over Analyzer: Calling convention<br/>Stack frame detection
    
    Analyzer->>Analyzer: analyzeFunctionSignatures()
    Note over Analyzer: Parameter counting<br/>Return value detection
    
    Analyzer->>Analyzer: analyzeLibraryFunctions()
    Note over Analyzer: Classify stubs vs skips<br/>Known library patterns
    
    Analyzer->>Analyzer: optimizePatches()
    Note over Analyzer: Consolidate patches<br/>Suggest skip candidates
    
    loop For Each Function
        Analyzer->>Analyzer: categorizeFunction()
        alt Library Function
            Analyzer-->>State: m_libFunctions.insert()
        else System Function
            Analyzer-->>State: m_skipFunctions.insert()
        else Regular Function
            Analyzer->>Decoder: decodeFunction()
            Decoder-->>State: func.instructions
        end
    end
    
    Analyzer-->>Client: analysis complete
```

**Analysis Pass Execution Sequence**

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:41-91]()

## Key Data Structures

The analyzer maintains several internal maps and sets that accumulate classification decisions across analysis passes.

| Data Structure | Type | Purpose | Populated By |
|---|---|---|---|
| `m_functions` | `std::vector<Function>` | All extracted functions | ElfParser |
| `m_symbols` | `std::vector<Symbol>` | Symbol table entries | ElfParser |
| `m_sections` | `std::vector<Section>` | ELF section metadata | ElfParser |
| `m_relocations` | `std::vector<Relocation>` | Relocation entries | ElfParser |
| `m_libFunctions` | `std::unordered_set<std::string>` | Functions to stub | `analyzeLibraryFunctions()`, `categorizeFunction()` |
| `m_skipFunctions` | `std::unordered_set<std::string>` | Functions to skip | `analyzeLibraryFunctions()`, `optimizePatches()` |
| `m_patches` | `std::map<uint32_t, uint32_t>` | Address → replacement instruction | `identifyPotentialPatches()` |
| `m_patchReasons` | `std::map<uint32_t, std::string>` | Address → reason string | `identifyPotentialPatches()` |
| `m_jumpTables` | `std::vector<JumpTable>` | Detected jump tables | `detectJumpTables()` |
| `m_mmioByInstructionAddress` | `std::map<uint32_t, uint32_t>` | Instruction addr → MMIO addr | `analyzeDataUsage()` |
| `m_functionCFGs` | `std::map<uint32_t, CFG>` | Function start → control flow graph | `analyzeControlFlow()` |
| `m_functionCalls` | `std::map<uint32_t, std::vector<FunctionCall>>` | Caller → callees | `analyzeControlFlow()` |
| `m_functionDataUsage` | `std::map<std::string, std::set<std::string>>` | Function → data symbols | `analyzeDataUsage()` |
| `m_commonDataAccess` | `std::map<uint32_t, std::string>` | Address → data name | `analyzeDataUsage()` |
| `m_forceRecompileStarts` | `std::unordered_set<uint32_t>` | Functions to force recompile | `analyzeEntryPoint()` |
| `m_knownLibNames` | `std::unordered_set<std::string>` | Known library function names | `initializeLibraryFunctions()` |

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1-1900]()

## Entry Point Analysis

The `analyzeEntryPoint()` method locates the program's main entry function and analyzes its early behavior to identify system initialization functions.

```mermaid
flowchart TD
    Start["analyzeEntryPoint()"] --> GetEntry["getEntryPoint()<br/>from ELF header"]
    GetEntry --> FindFunc["findEntryFunctionIndexForHeuristics()"]
    
    FindFunc -->|Found| MarkRecomp["m_forceRecompileStarts.insert()"]
    FindFunc -->|Not Found| TryFallback["findFallbackEntryFunctionIndexForHeuristics()<br/>Try 0x100000 or 0x80100000"]
    
    TryFallback -->|Found| MarkRecomp
    TryFallback -->|Not Found| Done["End"]
    
    MarkRecomp --> RemoveSkip["m_skipFunctions.erase()<br/>Entry function name"]
    RemoveSkip --> DecodeEntry["decodeFunction()<br/>Entry instructions"]
    
    DecodeEntry --> LoopInst["For each instruction"]
    
    LoopInst --> CheckJAL{"Opcode == JAL?"}
    CheckJAL -->|Yes| DecodeTarget["decodeAbsoluteJumpTarget()"]
    CheckJAL -->|No| LoopInst
    
    DecodeTarget --> FindTarget["Find function at target"]
    FindTarget -->|Found| CheckSystem{"isSystemFunction()?<br/>hasReliableSymbolName()?"}
    
    CheckSystem -->|Yes| AddSkip["m_skipFunctions.insert()<br/>System function name"]
    CheckSystem -->|No| LoopInst
    
    AddSkip --> LoopInst
    LoopInst --> Done
```

**Entry Point Analysis Logic Flow**

The analyzer prioritizes the ELF header entry point but falls back to common PS2 load addresses (0x100000 or 0x80100000) if the header value is unmapped. Early JAL instructions from the entry point are examined to detect system initialization calls.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:387-443](), [ps2xAnalyzer/src/elf_analyzer.cpp:353-385]()

## Library Function Classification

The `analyzeLibraryFunctions()` and `categorizeFunction()` methods classify functions into three categories: **library stubs**, **system skips**, and **regular recompilable code**.

### Classification Algorithm

```mermaid
flowchart TD
    Start["For each Symbol/Function"] --> HasName{"hasReliableSymbolName()?"}
    
    HasName -->|No| Next["Skip classification"]
    HasName -->|Yes| CheckLib{"isLibraryFunction()?"}
    
    CheckLib -->|Yes| AddLib["m_libFunctions.insert()"]
    CheckLib -->|No| CheckSys{"isSystemFunction()?"}
    
    CheckSys -->|Yes| AddSkip["m_skipFunctions.insert()"]
    CheckSys -->|No| Next
    
    AddLib --> Next
    AddSkip --> Next
    Next --> Done["Continue to next"]
    
    subgraph "isLibraryFunction() Checks"
        LibChecks["• Known C stdlib name<br/>• hasPs2ApiPrefix()<br/>• Pattern matching:<br/>  - 'sce.*'<br/>  - 'sif.*'<br/>  - 'lib.*'"]
    end
    
    subgraph "isSystemFunction() Checks"
        SysChecks["• System prefixes:<br/>  - '__'<br/>  - '_start'<br/>  - 'kernel'<br/>• Hardware related:<br/>  - 'dma.*'<br/>  - 'gs.*'<br/>  - 'vu.*'<br/>  - 'cop.*'"]
    end
    
    CheckLib -.-> LibChecks
    CheckSys -.-> SysChecks
```

**Function Classification Decision Tree**

### Known Library Functions

The analyzer includes a comprehensive list of standard C library functions that are automatically classified as stubs:

- **I/O**: `printf`, `sprintf`, `fprintf`, `scanf`, `puts`, `fopen`, `fread`, `fwrite`, etc.
- **Memory**: `malloc`, `free`, `calloc`, `realloc`, `memcpy`, `memset`, `memmove`, etc.
- **String**: `strcpy`, `strcat`, `strcmp`, `strlen`, `strstr`, `strchr`, `strtok`, etc.
- **Math**: `sqrt`, `pow`, `sin`, `cos`, `tan`, `floor`, `ceil`, `abs`, etc.
- **Time**: `time`, `clock`, `gettimeofday`, `nanosleep`, etc.
- **Process**: `exit`, `abort`, `system`, `fork`, `waitpid`, etc.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:302-351](), [ps2xAnalyzer/src/elf_analyzer.cpp:445-483]()

## Jump Table Detection

The `detectJumpTables()` method identifies switch statement implementations through pattern matching on instruction sequences.

### Detection Pattern

Jump tables on PS2 typically follow this pattern:
1. `SLTIU` - bounds check: `if (index < numEntries)`
2. `BNE/BEQ` - conditional branch to default case
3. `LUI` + `ADDIU/ORI` - load table base address
4. `LW/LD` - index into table: `target = table[index]`
5. `JR` - indirect jump to target

```mermaid
flowchart TD
    Start["For each function"] --> ScanInst["Scan decoded instructions"]
    
    ScanInst --> FindSLTIU{"Find SLTIU<br/>instruction"}
    FindSLTIU -->|Not Found| Next["Next function"]
    FindSLTIU -->|Found| CheckBranch{"Next is BNE/BEQ?"}
    
    CheckBranch -->|No| ScanInst
    CheckBranch -->|Yes| ScanLoad["Scan next 10 instructions<br/>for LW/LD + JR pair"]
    
    ScanLoad --> FindPair{"Found LW/LD + JR<br/>with matching register?"}
    FindPair -->|No| ScanInst
    FindPair -->|Yes| ExtractEntries["numEntries = SLTIU.immediate"]
    
    ExtractEntries --> FindBase["Backtrack to find<br/>LUI + ADDIU/ORI<br/>for base address"]
    
    FindBase -->|Found| TryBuild["tryBuildTable()<br/>Read table entries<br/>Validate code targets"]
    FindBase -->|Not Found| ScanInst
    
    TryBuild --> Validate{"Valid table?<br/>• >= 2 entries<br/>• >= 2 code targets<br/>• 50%+ valid ratio"}
    
    Validate -->|Yes| AddTable["m_jumpTables.push_back()"]
    Validate -->|No| ScanInst
    
    AddTable --> ScanInst
    ScanInst --> Done["End"]
```

**Jump Table Detection Algorithm**

The algorithm validates detected tables by reading entries from memory and checking whether they point to valid code sections. It supports both 4-byte (LW) and 8-byte (LD) table strides.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1135-1169](), [ps2xAnalyzer/src/elf_analyzer.cpp:884-1133]()

## MMIO and Data Access Detection

The `analyzeDataUsage()` method tracks memory accesses to identify MMIO operations and global data usage patterns.

### MMIO Address Ranges

| Range | Purpose |
|---|---|
| `0x10000000 - 0x14000000` | I/O registers (GS, VIF, DMA, etc.) |
| `0x70000000 - 0x70004000` | Scratchpad RAM |

### Detection Strategy

```mermaid
flowchart TD
    Start["For each function"] --> DecodeF["decodeFunction()"]
    DecodeF --> ScanMem["Scan memory instructions<br/>LW, SW, LB, SB, LH, SH, LQ, SQ"]
    
    ScanMem --> CheckGP{"Base register == $gp?"}
    CheckGP -->|Yes| CalcGP["targetAddr = gpValue + offset"]
    CheckGP -->|No| CheckLUI["Look for LUI pattern"]
    
    CalcGP --> FindSym["Find symbol at targetAddr"]
    FindSym --> RecordUsage["m_functionDataUsage[func][symbol]"]
    
    CheckLUI --> BackTrack["Backtrack up to 5 instructions<br/>Find LUI for base register"]
    BackTrack -->|Found| CalcLUI["targetAddr = (LUI.imm << 16) + offset"]
    BackTrack -->|Not Found| ScanMem
    
    CalcLUI --> CheckMMIO{"targetAddr in<br/>MMIO range?"}
    CheckMMIO -->|Yes| RecordMMIO["m_mmioByInstructionAddress[inst] = targetAddr"]
    CheckMMIO -->|No| CheckSection{"targetAddr in<br/>data section?"}
    
    RecordMMIO --> ScanMem
    CheckSection -->|Yes| RecordUsage
    CheckSection -->|No| ScanMem
    
    RecordUsage --> ScanMem
    ScanMem --> CommonData["Aggregate accesses<br/>Identify common data<br/>(>3 functions)"]
    
    CommonData --> Done["End"]
```

**Data Access Pattern Detection**

The analyzer specifically detects direct memory addressing patterns (LUI + ADDIU/ORI combinations) and MMIO accesses, which require special handling during recompilation.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:485-679]()

## Patch Identification

The `identifyPotentialPatches()` method detects code patterns that require patching, primarily self-modifying code sequences.

### Self-Modifying Code Detection

The analyzer looks for the pattern:
1. `SW` - store word to code address
2. `J/JAL` - jump/call instruction immediately after

This pattern indicates potential runtime code modification, which cannot be preserved in static recompilation.

```mermaid
flowchart TD
    Start["For each function"] --> DecodeF["decodeFunction()"]
    DecodeF --> ScanPair["Scan instruction pairs"]
    
    ScanPair --> CheckSW{"Current == SW?"}
    CheckSW -->|No| ScanPair
    CheckSW -->|Yes| CheckNext{"Next == J or JAL?"}
    
    CheckNext -->|No| ScanPair
    CheckNext -->|Yes| ResolveAddr["tryResolveBasePlusOffset()<br/>Calculate store target"]
    
    ResolveAddr -->|Failed| ScanPair
    ResolveAddr -->|Success| CheckCode{"isCodeAddress()?<br/>Target in .text?"}
    
    CheckCode -->|No| ScanPair
    CheckCode -->|Yes| CheckJump{"Jump target also<br/>in code section?"}
    
    CheckJump -->|No| ScanPair
    CheckJump -->|Yes| RecordPatch["m_patches[storeAddr] = 0x00000000<br/>m_patchReasons[...] = 'Self-modifying code'"]
    
    RecordPatch --> ScanPair
    ScanPair --> Done["End"]
```

**Self-Modifying Code Detection Logic**

Detected patches are recorded as NOPs (0x00000000) in the configuration, preventing the self-modification behavior which is incompatible with static recompilation.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:681-699](), [ps2xAnalyzer/src/elf_analyzer.cpp:701-743]()

## Configuration Generation

The `generateToml()` method produces a TOML configuration file containing all analysis results and policy settings.

### TOML Structure

```toml
[general]
input = "path/to/game.elf"
ghidra_output = ""
output = "output/"
single_file_output = false
patch_syscalls = false
patch_cop0 = true
patch_cache = true

stubs = [
  "functionName",
  "anotherFunction@0x00123456",  # Address-qualified selector
]

skip = [
  "systemFunction",
]

[mmio]
"0x00100234" = "0x10008000"  # Instruction addr -> MMIO addr

[[jump_tables.table]]
address = "0x00200000"
entries = [
  { index = 0, target = "0x00200100" },
  { index = 1, target = "0x00200200" },
]

[patches]
instructions = [
  { address = "0x00100004", value = "0x00000000" },  # NOP patch
]

[performance]
critical = [
  "renderFunction",  # Uses SIMD instructions
  "physicsLoop",     # Contains heavy loops
]
```

### Address-Qualified Function Selectors

When multiple functions share the same name, the analyzer generates address-qualified selectors using the format `name@0xADDRESS`:

```cpp
auto makeSelector = [&](const std::string &name, uint32_t start) -> std::string
{
    if (functionNameCounts[name] <= 1) {
        return name;  // Unique name, no qualification needed
    }
    
    // Multiple functions with same name
    std::stringstream selector;
    selector << name << "@0x"
             << std::hex << std::uppercase << std::setw(8) << std::setfill('0')
             << start;
    return selector.str();
};
```

This ensures unambiguous function identification in stripped or duplicate-symbol ELFs.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:93-300](), [ps2xAnalyzer/src/elf_analyzer.cpp:151-164]()

## Performance Analysis

The `analyzePerformanceCriticalPaths()` method identifies functions that may require optimization attention.

### Critical Path Indicators

| Indicator | Detection Method | Significance |
|---|---|---|
| Tight loops | Backward branch with < 20 instructions | High iteration count likely |
| MMI instructions | PS2 SIMD operations | Vector processing |
| VU0 macro mode | COP2 instructions | Vector unit usage |
| Recursive calls | SCC detection in call graph | Stack-intensive |
| Heavy register usage | > 16 registers read/written | Complex computation |

```mermaid
flowchart TD
    Start["analyzePerformanceCriticalPaths()"] --> ScanFunc["For each function"]
    
    ScanFunc --> DecodeF["decodeFunction()"]
    DecodeF --> ScanInst["Scan instructions"]
    
    ScanInst --> CheckBranch{"Is branch<br/>instruction?"}
    CheckBranch -->|No| ScanInst
    CheckBranch -->|Yes| CalcTarget["targetAddr = addr + 4 + (offset << 2)"]
    
    CalcTarget --> CheckBack{"targetAddr < inst.address?<br/>(Backward branch)"}
    CheckBack -->|No| ScanInst
    CheckBack -->|Yes| CalcSize["loopSize = (addr - target) / 4 + 1"]
    
    CalcSize --> CheckTight{"loopSize < 20?"}
    CheckTight -->|No| ScanInst
    CheckTight -->|Yes| ReportLoop["Report tight loop"]
    
    ReportLoop --> CheckMMI["Scan loop body<br/>for MMI/VU instructions"]
    CheckMMI -->|Found| ReportSIMD["Flag SIMD usage"]
    CheckMMI -->|Not Found| ScanInst
    
    ReportSIMD --> ScanInst
    ScanInst --> Done["End"]
```

**Performance-Critical Path Detection**

Functions flagged as performance-critical are included in the `[performance]` section of the generated TOML for manual review.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1171-1225]()

## Recursive Function Detection

The `identifyRecursiveFunctions()` method uses Tarjan's strongly connected components (SCC) algorithm to detect both direct and mutual recursion.

### SCC Algorithm

```mermaid
flowchart TD
    Start["Build call graph<br/>(eligible functions only)"] --> TarjanInit["Initialize index/lowlink maps"]
    
    TarjanInit --> ForEach["For each unvisited node"]
    ForEach --> Strongconnect["strongconnect(node)"]
    
    Strongconnect --> SetIndex["index[v] = currentIndex<br/>lowlink[v] = currentIndex"]
    SetIndex --> PushStack["Push v onto stack<br/>Mark v as onStack"]
    
    PushStack --> ForSuccessor["For each successor w"]
    ForSuccessor --> CheckVisited{"w visited?"}
    
    CheckVisited -->|No| RecurseW["strongconnect(w)"]
    RecurseW --> UpdateLow1["lowlink[v] = min(lowlink[v], lowlink[w])"]
    UpdateLow1 --> ForSuccessor
    
    CheckVisited -->|Yes| CheckStack{"w on stack?"}
    CheckStack -->|Yes| UpdateLow2["lowlink[v] = min(lowlink[v], index[w])"]
    CheckStack -->|No| ForSuccessor
    
    UpdateLow2 --> ForSuccessor
    ForSuccessor --> CheckRoot{"lowlink[v] == index[v]?<br/>(Root of SCC)"}
    
    CheckRoot -->|No| Return["Return"]
    CheckRoot -->|Yes| PopSCC["Pop stack until v<br/>Collect SCC members"]
    
    PopSCC --> AddSCC["Add SCC to results"]
    AddSCC --> Return
    
    Return --> ForEach
    ForEach --> AnalyzeSccs["Analyze SCCs:<br/>size > 1 = mutual recursion<br/>self-edge = direct recursion"]
    
    AnalyzeSccs --> Done["Report recursive functions"]
```

**Tarjan's SCC Algorithm for Recursion Detection**

SCCs with more than one node indicate mutual recursion cycles. Single-node SCCs with a self-edge indicate direct recursion.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1333-1397](), [ps2xAnalyzer/src/elf_analyzer.cpp:1227-1331]()

## Function Signature Analysis

The `analyzeFunctionSignatures()` method infers function signatures by examining register usage patterns and calling conventions.

### Register Convention Detection

| Register | MIPS ABI Role | Detection Strategy |
|---|---|---|
| `$a0-$a3` (r4-r7) | Arguments | Check for reads in function body |
| `$v0-$v1` (r2-r3) | Return values | Check for writes before return |
| `$sp` (r29) | Stack pointer | Detect frame allocation/deallocation |
| `$fp` (r30) | Frame pointer | Check for save/restore |
| `$ra` (r31) | Return address | Check for save/restore |
| `$gp` (r28) | Global pointer | Check for data access base |

```mermaid
flowchart TD
    Start["For each function"] --> DecodeF["decodeFunction()"]
    DecodeF --> InitSets["Initialize:<br/>regsRead = {}<br/>regsWritten = {}"]
    
    InitSets --> ScanInst["Scan instructions"]
    ScanInst --> TrackRegs["Track register usage:<br/>• rs, rt reads<br/>• rd writes<br/>• Special cases (JAL writes $ra)"]
    
    TrackRegs --> CheckProlog["Check function prologue<br/>(first 10 instructions)"]
    CheckProlog --> DetectStack{"ADDIU $sp, $sp, -X?"}
    DetectStack -->|Yes| MarkStack["hasStackOps = true"]
    
    MarkStack --> CheckFP{"SW $fp, X($sp)?"}
    CheckFP -->|Yes| MarkFP["savesFP = true"]
    
    MarkFP --> CheckRA{"SW $ra, X($sp)?"}
    CheckRA -->|Yes| MarkRA["savesRA = true"]
    
    MarkRA --> CountParams["paramCount = max(arg reg index)<br/>a0-a3 usage"]
    
    CountParams --> CheckFPU["Scan for COP1 instructions"]
    CheckFPU -->|Found| MarkFPU["usesFloatingPoint = true"]
    
    MarkFPU --> Check64["Scan for 64-bit ops<br/>LD, SD, DSLL, etc."]
    Check64 -->|Found| Mark64["usesDoublewords = true"]
    
    Mark64 --> CheckReturn["Check for v0/v1 writes"]
    CheckReturn -->|Found| MarkRet["returnsSomething = true"]
    
    MarkRet --> Report["Report signature:<br/>• Parameter count<br/>• FP usage<br/>• 64-bit usage<br/>• Return value"]
    
    Report --> Done["End"]
```

**Function Signature Inference Pipeline**

The analyzer attempts to infer high-level function signatures from low-level register usage, helping developers understand function interfaces.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1498-1578]()

## Patch Optimization

The `optimizePatches()` method consolidates and rationalizes detected patches, potentially converting heavily-patched functions to skip candidates.

### Optimization Strategy

```mermaid
flowchart TD
    Start["optimizePatches()"] --> Group["Group patches by function<br/>functionPatches map"]
    
    Group --> ForFunc["For each function with patches"]
    ForFunc --> CountPatch{"patchCount > 3?"}
    
    CountPatch -->|No| CheckSeq["Check for sequential patches"]
    CountPatch -->|Yes| Evaluate["shouldSkipForPatchDensityForHeuristics()"]
    
    Evaluate --> CheckDensity{"High patch density?"}
    CheckDensity -->|Yes| Convert["Add to m_skipFunctions<br/>Remove all patches"]
    CheckDensity -->|No| CheckSeq
    
    Convert --> ForFunc
    
    CheckSeq --> SortAddr["Sort patch addresses"]
    SortAddr --> ScanSeq["Scan for sequential addresses<br/>(addr[i] + 4 == addr[i+1])"]
    
    ScanSeq --> CheckNop{"Both patches are NOPs?"}
    CheckNop -->|Yes| FlagCombine["Flag for potential<br/>combined recompilation"]
    CheckNop -->|No| ScanSeq
    
    FlagCombine --> ScanSeq
    ScanSeq --> Done["End"]
```

**Patch Consolidation and Optimization Logic**

Functions with excessive patches (> 3) may be better served by skipping entirely rather than attempting patched recompilation, especially for library functions.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1580-1659]()

## Integration Points

### Input Requirements

- PS2 ELF binary (any section layout)
- Optional: Ghidra-exported function map CSV for enhanced symbol recovery

### Output Artifacts

- `config.toml` - Complete recompiler configuration
- Console output - Detailed analysis report with statistics

### Usage Pattern

```bash
# Basic analysis
./ps2_analyzer game.elf config.toml

# With Ghidra integration (improved symbol recovery)
./ps2_analyzer game.elf config.toml ghidra_symbols.csv
```

After generation, the TOML configuration can be manually edited to:
- Adjust stub/skip classifications
- Add missing library function bindings
- Fine-tune patch policies
- Add address-qualified bindings for stripped functions

Sources: [README.md:64-78](), [ps2xAnalyzer/src/elf_analyzer.cpp:30-40]()

## Heuristic Tuning

The analyzer uses various thresholds and heuristics that can affect classification accuracy:

| Heuristic | Default | Purpose | Location |
|---|---|---|---|
| Jump table min entries | 2 | Minimum valid table size | [ps2xAnalyzer/src/elf_analyzer.cpp:1010-1022]() |
| Jump table max entries | 1000 | Maximum reasonable table size | [ps2xAnalyzer/src/elf_analyzer.cpp:1063-1066]() |
| Jump table valid ratio | 50% | Minimum code target ratio | [ps2xAnalyzer/src/elf_analyzer.cpp:1014-1016]() |
| Tight loop threshold | 20 instructions | Performance-critical loop size | [ps2xAnalyzer/src/elf_analyzer.cpp:1196]() |
| Common data threshold | 3 functions | Shared data access count | [ps2xAnalyzer/src/elf_analyzer.cpp:627]() |
| Patch density skip | > 3 patches | Heavy patch function skip | [ps2xAnalyzer/src/elf_analyzer.cpp:1610-1622]() |
| LUI backtrack limit | 5-8 instructions | Address resolution search window | [ps2xAnalyzer/src/elf_analyzer.cpp:567](), [ps2xAnalyzer/src/elf_analyzer.cpp:770]() |
| Prologue scan depth | 10 instructions | Stack frame detection window | [ps2xAnalyzer/src/elf_analyzer.cpp:1452]() |

These values represent conservative defaults suitable for most PS2 games. Manual TOML editing allows override of analyzer decisions.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1-1900]()

---

# Page: ELF Analysis Process

# ELF Analysis Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xAnalyzer/src/elf_analyzer.cpp](ps2xAnalyzer/src/elf_analyzer.cpp)

</details>



## Purpose and Scope

This document details the internal analysis process performed by the `ElfAnalyzer` component. The analyzer scans PS2 ELF binaries to extract functions, analyze control flow patterns, detect jump tables, identify library functions, and categorize code for recompilation strategy. This information is used to generate the initial TOML configuration file that guides the recompiler.

For information about the TOML configuration format itself, see [Configuration File Format](#4.2). For the recompilation process that uses this analysis, see [ps2xRecomp: Static Recompilation System](#5).

---

## Analysis Pipeline Overview

The `ElfAnalyzer` class orchestrates a multi-phase analysis process that progressively builds knowledge about the ELF binary's structure and behavior.

### Main Analysis Workflow

```mermaid
flowchart TD
    Init["ElfAnalyzer Constructor<br/>Initialize ElfParser & R5900Decoder"]
    Parse["ElfParser::parse()<br/>Extract ELF structure"]
    Extract["Extract Functions, Symbols,<br/>Sections, Relocations"]
    
    Entry["analyzeEntryPoint()<br/>Identify program entry"]
    DataUsage["analyzeDataUsage()<br/>Track memory accesses"]
    Patches["identifyPotentialPatches()<br/>Detect self-modifying code"]
    ControlFlow["analyzeControlFlow()<br/>Build CFGs & call graph"]
    JumpTables["detectJumpTables()<br/>Find switch statements"]
    PerfPaths["analyzePerformanceCriticalPaths()<br/>Identify tight loops"]
    Recursive["identifyRecursiveFunctions()<br/>Find recursion cycles"]
    RegUsage["analyzeRegisterUsage()<br/>Calling conventions"]
    Signatures["analyzeFunctionSignatures()<br/>Parameter detection"]
    LibFuncs["analyzeLibraryFunctions()<br/>Match known APIs"]
    Optimize["optimizePatches()<br/>Consolidate patches"]
    
    Categorize["categorizeFunction()<br/>For each function"]
    Decode["decodeFunction()<br/>R5900 instruction decode"]
    
    Output["generateToml()<br/>Write configuration"]
    
    Init --> Parse
    Parse --> Extract
    Extract --> Entry
    Entry --> DataUsage
    DataUsage --> Patches
    Patches --> ControlFlow
    ControlFlow --> JumpTables
    JumpTables --> PerfPaths
    PerfPaths --> Recursive
    Recursive --> RegUsage
    RegUsage --> Signatures
    Signatures --> LibFuncs
    LibFuncs --> Optimize
    Optimize --> Categorize
    Categorize --> Decode
    Categorize --> Output
    
    style Init fill:#e1f5ff
    style Parse fill:#ffe1e1
    style Categorize fill:#fff4e1
    style Output fill:#e1ffe1
```

**Analysis Flow**: The analyzer performs 12 distinct analysis passes, each building on previous results. Function categorization happens last, using accumulated knowledge to make classification decisions.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:41-91]()

---

## Initialization and Function Extraction

### ElfAnalyzer Construction

The `ElfAnalyzer` constructor initializes two critical components:

| Component | Type | Purpose |
|-----------|------|---------|
| `m_elfParser` | `std::unique_ptr<ElfParser>` | Parses ELF file structure, extracts sections and symbols |
| `m_decoder` | `std::unique_ptr<R5900Decoder>` | Decodes R5900 MIPS instructions into structured `Instruction` objects |
| `m_knownLibNames` | `std::unordered_set<std::string>` | Pre-populated with 100+ standard C library function names |

The `initializeLibraryFunctions()` method populates `m_knownLibNames` with standard C library functions including I/O operations (`printf`, `scanf`), memory management (`malloc`, `free`), string manipulation (`strcpy`, `strcmp`), file operations, math functions, and time functions.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:30-37](), [ps2xAnalyzer/src/elf_analyzer.cpp:302-351]()

### Function and Symbol Extraction

```mermaid
flowchart LR
    ELF["ELF Binary File"]
    Parser["ElfParser"]
    
    Functions["m_functions<br/>vector&lt;Function&gt;"]
    Symbols["m_symbols<br/>vector&lt;Symbol&gt;"]
    Sections["m_sections<br/>vector&lt;Section&gt;"]
    Relocations["m_relocations<br/>vector&lt;Relocation&gt;"]
    
    ELF --> Parser
    Parser -->|"extractFunctions()"| Functions
    Parser -->|"extractSymbols()"| Symbols
    Parser -->|"getSections()"| Sections
    Parser -->|"getRelocations()"| Relocations
    
    Functions --> Analysis["Analysis Passes"]
    Symbols --> Analysis
    Sections --> Analysis
    Relocations --> Analysis
```

**Data Extraction**: The `ElfParser` extracts four fundamental data structures that serve as input to all subsequent analysis passes.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:51-59]()

---

## Entry Point Analysis

The `analyzeEntryPoint()` method identifies the program's starting function and analyzes its call pattern to detect system initialization functions.

### Entry Point Discovery Logic

```mermaid
flowchart TD
    Start["Get entry point from ELF header"]
    FindFunc["findEntryFunctionIndexForHeuristics()"]
    
    Found{"Entry function<br/>found?"}
    MarkEntry["Mark function start<br/>for forced recompilation"]
    DecodeEntry["Decode entry function instructions"]
    ScanCalls["Scan for JAL instructions"]
    
    CheckCall{"Called function<br/>is system API?"}
    MarkSkip["Add to m_skipFunctions"]
    
    NotFound["Entry not in function list"]
    Fallback["findFallbackEntryFunctionIndexForHeuristics()<br/>Look for 0x100000 / 0x80100000"]
    
    Start --> FindFunc
    FindFunc --> Found
    
    Found -->|Yes| MarkEntry
    MarkEntry --> DecodeEntry
    DecodeEntry --> ScanCalls
    ScanCalls --> CheckCall
    CheckCall -->|Yes| MarkSkip
    CheckCall -->|No| ScanCalls
    
    Found -->|No| NotFound
    NotFound --> Fallback
```

**Entry Point Heuristics**: The analyzer first tries to match the ELF entry point to an extracted function. If not found, it falls back to common PS2 entry addresses (`0x100000` or `0x80100000`). Functions called from the entry point are checked against `hasReliableSymbolName()` and `isSystemFunction()` to determine if they should be skipped.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:387-443]()

---

## Control Flow Analysis

### CFG Construction

The `analyzeControlFlow()` method builds a Control Flow Graph (CFG) for each function and tracks inter-function call relationships.

```mermaid
graph TB
    subgraph "CFG Building Process"
        BuildCFG["buildCFG(function)"]
        Leaders["Identify basic block leaders<br/>- Function entry<br/>- Branch targets<br/>- Instructions after branches"]
        CreateBlocks["Create CFGNode for each block"]
        LinkEdges["Link successor/predecessor edges"]
    end
    
    subgraph "CFG Data Structures"
        CFGMap["m_functionCFGs<br/>map&lt;uint32_t, CFG&gt;"]
        CFG["CFG = map&lt;uint32_t, CFGNode&gt;"]
        Node["CFGNode:<br/>- startAddress<br/>- endAddress<br/>- instructions[]<br/>- successors[]<br/>- predecessors[]"]
    end
    
    subgraph "Call Graph"
        CallMap["m_functionCalls<br/>map&lt;uint32_t, vector&lt;FunctionCall&gt;&gt;"]
        FuncCall["FunctionCall:<br/>- callerAddress<br/>- calleeAddress<br/>- calleeName"]
    end
    
    BuildCFG --> Leaders
    Leaders --> CreateBlocks
    CreateBlocks --> LinkEdges
    LinkEdges --> CFGMap
    CFGMap --> CFG
    CFG --> Node
    
    BuildCFG --> CallMap
    CallMap --> FuncCall
```

**CFG Node Identification**: Basic block leaders are identified by finding function entry points, branch target addresses, and fall-through instructions after control flow changes. The analyzer handles branch delay slots correctly by considering the delay slot instruction part of the branching block.

### Branch and Jump Handling

The `buildCFG()` implementation handles multiple control flow patterns:

| Instruction Type | Successor Logic | Special Handling |
|-----------------|-----------------|------------------|
| **Conditional Branch** (`BEQ`, `BNE`, `BGTZ`, etc.) | Two successors: target and fall-through | Delay slot included in current block |
| **Likely Branch** (`BEQL`, `BNEL`, etc.) | Only target successor (no fall-through) | Delay slot skipped if branch not taken |
| **Direct Jump** (`J`, `JAL`) | Single successor at decoded target | Only if target within function bounds |
| **Indirect Jump** (`JR`, `JALR`) | No static successors | Cannot determine target statically |
| **Return** | No successors | Marks end of control flow |

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:829-882](), [ps2xAnalyzer/src/elf_analyzer.cpp:1819-1985]()

---

## Jump Table Detection

The `detectJumpTables()` method identifies switch statement implementations by recognizing the pattern of bounds checking followed by indexed memory loads.

### Jump Table Detection Pattern

```mermaid
flowchart TD
    SLTIU["SLTIU rt, rs, immediate<br/>Check index bounds"]
    Branch["BEQ/BNE rt, $zero, label<br/>Branch if out of bounds"]
    LUI["LUI tmp, hi_addr<br/>Load table address high"]
    ADDIU["ADDIU/ORI base, tmp, lo_addr<br/>Complete table address"]
    Load["LW/LD rt, offset(base)<br/>Load jump target from table"]
    JR["JR rt<br/>Jump to target"]
    
    SLTIU --> Branch
    Branch --> LUI
    LUI --> ADDIU
    ADDIU --> Load
    Load --> JR
    
    style SLTIU fill:#ffe1e1
    style Load fill:#fff4e1
    style JR fill:#e1ffe1
```

**Pattern Recognition**: The detector scans for `SLTIU` (bounds check) followed by a conditional branch, then looks ahead for `LW`/`LD` + `JR` pairs. The table base address is reconstructed by finding the corresponding `LUI` and `ADDIU`/`ORI` instructions.

### Jump Table Data Structure

```cpp
struct JumpTable {
    uint32_t address;          // Base address of jump table in memory
    uint32_t baseRegister;     // Register holding table base
    vector<JumpTableEntry> entries;  // Individual table entries
};

struct JumpTableEntry {
    uint32_t index;    // Entry index (0, 1, 2, ...)
    uint32_t target;   // Jump target address
};
```

The `detectJumpTablesForHeuristics()` function reads table entries from memory and validates them against code sections to ensure they are legitimate jump targets. It supports both 4-byte (`LW`) and 8-byte (`LD`) stride tables.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1135-1169](), [ps2xAnalyzer/src/elf_analyzer.cpp:884-1133]()

---

## Library Function Identification

### Identification Heuristics

The `analyzeLibraryFunctions()` method identifies library and system functions using multiple heuristics:

```mermaid
flowchart TD
    Symbol["Function/Symbol Name"]
    
    CheckReliable{"hasReliableSymbolName()?<br/>Not auto-generated"}
    
    CheckKnown{"In m_knownLibNames?<br/>Standard C library"}
    MarkLib1["Add to m_libFunctions"]
    
    CheckPrefix{"hasPs2ApiPrefix()?<br/>sce*, sif*, pad*, gs*, etc."}
    MarkLib2["Add to m_libFunctions"]
    
    CheckSystem{"isSystemFunction()?<br/>entry, _init, __*, etc."}
    MarkSkip["Add to m_skipFunctions"]
    
    End["Continue"]
    
    Symbol --> CheckReliable
    CheckReliable -->|No| End
    CheckReliable -->|Yes| CheckKnown
    
    CheckKnown -->|Yes| MarkLib1
    CheckKnown -->|No| CheckPrefix
    
    CheckPrefix -->|Yes| MarkLib2
    CheckPrefix -->|No| CheckSystem
    
    CheckSystem -->|Yes| MarkSkip
    CheckSystem -->|No| End
    
    MarkLib1 --> End
    MarkLib2 --> End
    MarkSkip --> End
```

**Name Reliability**: The `hasReliableSymbolName()` helper rejects auto-generated names like `sub_`, `FUN_`, `func_`, `LAB_`, and hex-only names. Only symbols with meaningful alphabetic characters are considered.

### PS2 API Prefix Detection

The `hasPs2ApiPrefix()` function checks for Sony PS2 library prefixes:

| Prefix Pattern | Library Category |
|----------------|-----------------|
| `sce*`, `Sce*`, `SCE*` | Sony system libraries |
| `sif*`, `Sif*`, `SIF*` | Sub-system Interface (IOP communication) |
| `pad*`, `Pad*`, `PAD*` | Controller/gamepad functions |
| `gs*`, `Gs*`, `GS*` | Graphics Synthesizer |
| `dma*`, `Dma*`, `DMA*` | DMA controller |
| `iop*`, `Iop*`, `IOP*` | I/O Processor functions |
| `vif*`, `Vif*`, `VIF*` | VIF (Vector Interface) |
| `spu*`, `Spu*`, `SPU*` | Sound Processing Unit |
| `mc*`, `Mc*`, `MC*` | Memory Card operations |

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:445-483](), [ps2xAnalyzer/src/elf_analyzer.cpp:2000-2033](), [ps2xAnalyzer/src/elf_analyzer.cpp:2044-2088]()

---

## Function Categorization

### Categorization Decision Tree

Every function extracted from the ELF is categorized into one of three groups:

```mermaid
flowchart TD
    Function["Function"]
    
    CheckDoNotSkip{"isDoNotSkipOrStub()?<br/>Whitelist check"}
    KeepRecomp1["Keep for recompilation"]
    
    CheckLib{"isLibraryFunction()?<br/>Known C lib or PS2 API"}
    MarkStub["Add to m_libFunctions<br/>Generate stub dispatcher"]
    
    CheckSystem{"isSystemFunction()?<br/>ELF infrastructure"}
    MarkSkip1["Add to m_skipFunctions<br/>Generate TODO wrapper"]
    
    CheckSelfMod{"isSelfModifyingCode()?<br/>Writes to code section"}
    CheckAutoSkip1{"shouldAutoSkipByHeuristic()?<br/>Unreliable symbol name"}
    MarkSkip2["Add to m_skipFunctions"]
    
    CheckHardwareIO{"hasHardwareIOSignalForHeuristics()?<br/>MMIO access detected"}
    CheckAutoSkip2{"shouldAutoSkipByHeuristic()?"}
    MarkSkip3["Add to m_skipFunctions"]
    LogKeep1["Log: Keeping despite I/O<br/>reliable game symbol"]
    
    CheckComplexMMI{"hasLargeComplexMMISignalForHeuristics()?<br/>Large + MMI instructions"}
    CheckAutoSkip3{"shouldAutoSkipByHeuristic()?"}
    MarkSkip4["Add to m_skipFunctions"]
    LogKeep2["Log: Keeping despite MMI<br/>reliable game symbol"]
    
    Recompile["Recompile function"]
    
    Function --> CheckDoNotSkip
    CheckDoNotSkip -->|Yes| KeepRecomp1
    CheckDoNotSkip -->|No| CheckLib
    
    CheckLib -->|Yes| MarkStub
    CheckLib -->|No| CheckSystem
    
    CheckSystem -->|Yes| MarkSkip1
    CheckSystem -->|No| CheckSelfMod
    
    CheckSelfMod -->|Yes| CheckAutoSkip1
    CheckAutoSkip1 -->|Yes| MarkSkip2
    CheckAutoSkip1 -->|No| Recompile
    CheckSelfMod -->|No| CheckHardwareIO
    
    CheckHardwareIO -->|Yes| CheckAutoSkip2
    CheckAutoSkip2 -->|Yes| MarkSkip3
    CheckAutoSkip2 -->|No| LogKeep1
    LogKeep1 --> CheckComplexMMI
    CheckHardwareIO -->|No| CheckComplexMMI
    
    CheckComplexMMI -->|Yes| CheckAutoSkip3
    CheckAutoSkip3 -->|Yes| MarkSkip4
    CheckAutoSkip3 -->|No| LogKeep2
    CheckComplexMMI -->|No| Recompile
    LogKeep2 --> Recompile
    
    style MarkStub fill:#ffe1e1
    style MarkSkip1 fill:#fff4e1
    style MarkSkip2 fill:#fff4e1
    style MarkSkip3 fill:#fff4e1
    style MarkSkip4 fill:#fff4e1
    style Recompile fill:#e1ffe1
```

**Categorization Priority**: The decision tree has three priority levels: (1) whitelist override, (2) library/system identification, (3) heuristic-based pattern detection. Functions with reliable symbol names (game logic) are preserved even when they contain hardware I/O or complex MMI operations.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:2399-2418](), [ps2xAnalyzer/src/elf_analyzer.cpp:2354-2397]()

---

## Data Usage Analysis

The `analyzeDataUsage()` method tracks how functions access global data and detect MMIO (Memory-Mapped I/O) patterns.

### Memory Access Tracking

```mermaid
flowchart LR
    subgraph "Global Pointer Access"
        GP["LW/SW with $gp<br/>Register 28"]
        CalcAddr["targetAddr = gpValue + offset"]
        FindSym["Match to data symbol"]
    end
    
    subgraph "Direct Addressing"
        LUI["LUI rt, hi_addr"]
        ADDIU["ADDIU/ORI base, rt, lo_addr"]
        Access["LW/SW data(base)"]
        FullAddr["targetAddr = hi_addr << 16 + lo_addr"]
    end
    
    subgraph "MMIO Detection"
        CheckRange{"Address in range?<br/>0x10000000-0x14000000<br/>0x70000000-0x70004000"}
        RecordMMIO["m_mmioByInstructionAddress[instAddr] = targetAddr"]
    end
    
    subgraph "Data Symbol Tracking"
        Track["m_functionDataUsage[funcName]<br/>.insert(symbolName)"]
        Common["m_commonDataAccess[addr]<br/>Accessed by 3+ functions"]
    end
    
    GP --> CalcAddr
    CalcAddr --> FindSym
    FindSym --> Track
    
    LUI --> ADDIU
    ADDIU --> Access
    Access --> FullAddr
    FullAddr --> CheckRange
    CheckRange -->|Yes| RecordMMIO
    CheckRange -->|No| FindSym
    
    Track --> Common
```

**MMIO Address Ranges**: The analyzer detects hardware I/O accesses by checking if computed addresses fall within PS2 I/O regions (`0x10000000-0x14000000`) or scratchpad RAM (`0x70000000-0x70004000`). These are recorded in `m_mmioByInstructionAddress` for potential patching.

### Address Computation Tracking

The analyzer reconstructs full 32-bit addresses by looking back up to 5 instructions for `LUI` instructions that set up the high 16 bits. This handles the common MIPS pattern:

```
LUI  $t0, 0x1000      # Load upper 16 bits
ADDIU $t1, $t0, 0x234 # Add lower 16 bits (sign-extended)
LW   $v0, 0($t1)      # Access memory at 0x10000234
```

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:485-679]()

---

## Performance Analysis

### Critical Path Detection

The `analyzePerformanceCriticalPaths()` method identifies tight loops that may require optimization:

```mermaid
flowchart TD
    ScanInst["Scan function instructions"]
    
    CheckBranch{"Instruction is branch?"}
    CalcTarget["target = address + 4 + (offset << 2)"]
    
    CheckBackward{"target < address?<br/>Backward branch = loop"}
    CalcSize["loopSize = (address - target) / 4 + 1"]
    
    CheckTight{"loopSize < 20?<br/>Tight loop"}
    
    ScanLoopInst["Scan instructions<br/>in loop range"]
    CheckMMI{"Has isMultimedia flag?<br/>MMI or VU instructions"}
    
    LogTight["Log: Tight loop found<br/>Size, address range"]
    LogMMI["Log: Loop contains<br/>multimedia instructions"]
    
    Continue["Continue scanning"]
    
    ScanInst --> CheckBranch
    CheckBranch -->|No| Continue
    CheckBranch -->|Yes| CalcTarget
    CalcTarget --> CheckBackward
    CheckBackward -->|No| Continue
    CheckBackward -->|Yes| CalcSize
    CalcSize --> CheckTight
    CheckTight -->|No| Continue
    CheckTight -->|Yes| LogTight
    LogTight --> ScanLoopInst
    ScanLoopInst --> CheckMMI
    CheckMMI -->|Yes| LogMMI
    CheckMMI -->|No| Continue
    LogMMI --> Continue
    Continue --> ScanInst
```

**Tight Loop Criteria**: Loops with fewer than 20 instructions are flagged as performance-critical. Additional analysis checks if these loops contain multimedia instructions (MMI, VU0), which suggests SIMD-optimized code that may need special attention during recompilation.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1171-1225]()

### Recursive Function Detection

The `identifyRecursiveFunctions()` method uses Tarjan's strongly connected components algorithm to find recursive and mutually recursive function cycles:

```mermaid
flowchart TD
    BuildGraph["Build call graph<br/>caller → callee edges"]
    
    RunTarjan["Tarjan's SCC Algorithm<br/>findRecursiveFunctionsForHeuristics()"]
    
    FindSCC["Find strongly connected<br/>components (SCCs)"]
    
    CheckSize{"SCC size > 1?"}
    MarkMutual["Mark all functions in SCC<br/>as mutually recursive"]
    
    CheckSelf{"Function calls itself?"}
    MarkDirect["Mark as directly recursive"]
    
    Continue["Continue"]
    
    BuildGraph --> RunTarjan
    RunTarjan --> FindSCC
    FindSCC --> CheckSize
    CheckSize -->|Yes| MarkMutual
    CheckSize -->|No| CheckSelf
    CheckSelf -->|Yes| MarkDirect
    CheckSelf -->|No| Continue
    MarkMutual --> Continue
    MarkDirect --> Continue
```

**SCC Detection**: Tarjan's algorithm identifies all cycles in the call graph. Single-node SCCs that contain a self-edge represent direct recursion, while multi-node SCCs represent mutual recursion patterns.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1333-1397](), [ps2xAnalyzer/src/elf_analyzer.cpp:1227-1331]()

---

## Register and Signature Analysis

### Register Usage Patterns

The `analyzeRegisterUsage()` method examines register access patterns to validate calling convention adherence:

| Pattern | Registers | Significance |
|---------|-----------|--------------|
| **Stack Frame Allocation** | `ADDIU $sp, $sp, -X` | Function uses stack for local variables |
| **Frame Pointer Save** | `SW $fp, X($sp)` | Preserves frame pointer (register 30) |
| **Return Address Save** | `SW $ra, X($sp)` | Preserves return address (register 31) |
| **Argument Registers** | `$a0-$a3` (r4-r7) | Function reads parameters |
| **Return Value Registers** | `$v0-$v1` (r2-r3) | Function produces return value |
| **JAL Instruction** | Writes to `$ra` (r31) | Function makes calls |

### Function Signature Inference

The `analyzeFunctionSignatures()` method infers function prototypes by observing:

```mermaid
flowchart TD
    ScanInst["Scan instructions"]
    
    CheckArgRegs{"Uses $a0-$a3?<br/>Registers 4-7"}
    CountParams["paramCount = max(reg - 3)"]
    
    CheckCOP1{"COP1 instruction?"}
    MarkFloat["usesFloatingPoint = true"]
    
    CheckDWord{"LD, SD, or<br/>64-bit shift?"}
    MarkDWord["usesDoublewords = true"]
    
    CheckRetRegs{"Writes to $v0-$v1?<br/>Registers 2-3"}
    MarkReturn["returnsSomething = true"]
    
    Output["Report inferred signature:<br/>- Parameter count<br/>- Floating point usage<br/>- 64-bit operations<br/>- Return value presence"]
    
    ScanInst --> CheckArgRegs
    CheckArgRegs -->|Yes| CountParams
    ScanInst --> CheckCOP1
    CheckCOP1 -->|Yes| MarkFloat
    ScanInst --> CheckDWord
    CheckDWord -->|Yes| MarkDWord
    ScanInst --> CheckRetRegs
    CheckRetRegs -->|Yes| MarkReturn
    
    CountParams --> Output
    MarkFloat --> Output
    MarkDWord --> Output
    MarkReturn --> Output
```

**Signature Heuristics**: Parameter count is estimated by finding the highest argument register accessed. Floating-point usage is detected via `COP1` instructions. 64-bit operations are identified through `LD`/`SD` and double-word shift instructions. Return value detection checks for writes to `$v0` or `$v1`.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1399-1496](), [ps2xAnalyzer/src/elf_analyzer.cpp:1498-1578]()

---

## Patch Identification and Optimization

### Self-Modifying Code Detection

The `identifyPotentialPatches()` method scans for self-modifying code patterns:

```mermaid
flowchart TD
    ScanFunc["Scan function instructions"]
    
    FindStore["Find SW instruction"]
    CheckNext{"Next instruction<br/>is J or JAL?"}
    
    ResolveAddr["tryResolveBasePlusOffset()<br/>Compute store target address"]
    
    CheckCodeAddr{"Target is in<br/>code section?"}
    
    DecodeJump["Decode jump target"]
    CheckJumpCode{"Jump target is<br/>in code section?"}
    
    CreatePatch["m_patches[storeAddr] = 0x00000000<br/>m_patchReasons[storeAddr] = reason"]
    
    Continue["Continue"]
    
    ScanFunc --> FindStore
    FindStore --> CheckNext
    CheckNext -->|No| Continue
    CheckNext -->|Yes| ResolveAddr
    ResolveAddr --> CheckCodeAddr
    CheckCodeAddr -->|No| Continue
    CheckCodeAddr -->|Yes| DecodeJump
    DecodeJump --> CheckJumpCode
    CheckJumpCode -->|No| Continue
    CheckJumpCode -->|Yes| CreatePatch
    CreatePatch --> Continue
```

**Self-Modification Pattern**: The analyzer looks for stores (`SW`) immediately followed by jumps (`J`/`JAL`). It resolves the store target address by tracking back through `LUI` and `ADDIU`/`ORI` instructions. If the store writes to a code section, it's flagged as potential self-modifying code and patched with a `NOP` (`0x00000000`).

### Patch Optimization

The `optimizePatches()` method consolidates patches and suggests alternative strategies:

```cpp
// Patch density check
if (patchCount > 3 && shouldSkipForPatchDensityForHeuristics(
    funcName, functionSize, patchCount, isLibrary)) {
    // Too many patches - add to skip list instead
    m_skipFunctions.insert(funcName);
    // Remove all patches for this function
    for (const auto& addr : patchAddrs) {
        m_patches.erase(addr);
        m_patchReasons.erase(addr);
    }
}
```

**Density Threshold**: If a function has more than 3 patches and the patch density exceeds 20% of instructions, it's often better to skip the entire function rather than apply many patches. The analyzer moves high-patch-density functions to the skip list.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:681-699](), [ps2xAnalyzer/src/elf_analyzer.cpp:701-743](), [ps2xAnalyzer/src/elf_analyzer.cpp:1580-1659]()

---

## Pattern Recognition for Known Function Types

The analyzer includes specialized heuristics to identify common function implementations:

### Memory Operation Patterns

```mermaid
graph TD
    subgraph "memcpy Pattern"
        MC1["Has backward branch loop"]
        MC2["Contains load instructions"]
        MC3["Contains store instructions"]
        MC4["Increments pointer by 4/8/16"]
        MC1 & MC2 & MC3 & MC4 --> MCResult["identifyMemcpyPattern() = true"]
    end
    
    subgraph "memset Pattern"
        MS1["Has backward branch loop"]
        MS2["Uses constant value<br/>LUI, ORI, ADDIU, ANDI"]
        MS3["Contains store instructions"]
        MS4["Increments pointer by 4/8/16"]
        MS1 & MS2 & MS3 & MS4 --> MSResult["identifyMemsetPattern() = true"]
    end
    
    subgraph "String Operation Pattern"
        SO1["Has backward branch loop"]
        SO2["Checks for zero<br/>BEQ with $zero or SLT"]
        SO3["Loads/stores bytes<br/>LB, LBU, SB"]
        SO1 & SO2 & SO3 --> SOResult["identifyStringOperationPattern() = true"]
    end
    
    subgraph "Math Pattern"
        MA1["30%+ instructions are<br/>ADD, SUB, MULT, DIV"]
        MA2["Uses COP1 floating-point"]
        MA1 | MA2 --> MAResult["identifyMathPattern() = true"]
    end
```

**Pattern Detection**: These pattern recognition functions analyze instruction sequences to identify common library function implementations. While not currently used for automatic categorization, they provide valuable analysis data for manual review.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1661-1703](), [ps2xAnalyzer/src/elf_analyzer.cpp:1705-1746](), [ps2xAnalyzer/src/elf_analyzer.cpp:1748-1786](), [ps2xAnalyzer/src/elf_analyzer.cpp:1788-1817]()

---

## TOML Configuration Generation

The `generateToml()` method outputs the accumulated analysis results in structured TOML format:

### Output Structure

| TOML Section | Content | Source Data |
|--------------|---------|-------------|
| `[general]` | Input ELF path, output directory, patch policies | Command-line arguments, defaults |
| `stubs = [...]` | Functions to stub (library APIs) | `m_libFunctions` set |
| `skip = [...]` | Functions to skip (system infrastructure) | `m_skipFunctions` set |
| `[mmio]` | MMIO access locations | `m_mmioByInstructionAddress` map |
| `[[jump_tables.table]]` | Detected jump tables with entries | `m_jumpTables` vector |
| `[patches]` | Instruction patches for self-modifying code | `m_patches` and `m_patchReasons` maps |
| `[performance]` | Functions using SIMD or heavy loops | Computed from instruction analysis |

### Function Selector Format

When multiple functions share the same name (common in stripped binaries), the analyzer generates disambiguated selectors:

```toml
# Single instance - use name only
stubs = [
  "printf",
]

# Multiple instances - add address suffix
stubs = [
  "sub_12345@0x00012345",
  "sub_12345@0x00067890",
]
```

**Selector Logic**: The `makeSelector()` lambda checks if a function name appears multiple times in `functionNameCounts`. If so, it appends `@0xADDRESS` to create unique selectors.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:93-300]()

---

## Instruction Decoding

The `decodeFunction()` method translates raw binary instructions into structured `Instruction` objects:

```mermaid
sequenceDiagram
    participant Analyzer as ElfAnalyzer
    participant Parser as ElfParser
    participant Decoder as R5900Decoder
    
    Analyzer->>Analyzer: For each address in function range
    Analyzer->>Parser: tryReadWord(address, &rawInstruction)
    Parser-->>Analyzer: Return 32-bit instruction word
    
    Analyzer->>Decoder: decodeInstruction(address, rawInstruction)
    Decoder->>Decoder: Parse opcode, registers, immediate
    Decoder->>Decoder: Set instruction flags:<br/>isBranch, isJump, isMMI, isVU, etc.
    Decoder-->>Analyzer: Return Instruction object
    
    Analyzer->>Analyzer: instructions.push_back(inst)
    
    Note over Analyzer: Handle decode errors,<br/>log and continue
```

**Error Handling**: The decoder wraps each decode operation in a try-catch block. If decoding fails (corrupted data, unrecognized instruction), it logs the error and continues with the next instruction rather than failing the entire analysis.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:2281-2306]()

---

## Heuristic Functions Reference

The analyzer uses numerous static helper functions and class methods to implement categorization heuristics:

### Symbol Name Heuristics

| Function | Purpose | Returns True If |
|----------|---------|----------------|
| `hasReliableSymbolName()` | Validates symbol authenticity | Name has alphabetic chars, not auto-generated pattern |
| `hasPs2ApiPrefix()` | Detects PS2 SDK functions | Starts with `sce`, `sif`, `pad`, `gs`, `dma`, etc. |
| `isDoNotSkipOrStub()` | Whitelist override | Name in hardcoded whitelist (`topThread`, `cmd_sem_init`) |
| `isSystemSymbolNameForHeuristics()` | Detects ELF infrastructure | System symbols like `_start`, `__ctor_list`, etc. |
| `isLibrarySymbolNameForHeuristics()` | Detects C library | In `m_knownLibNames` or matches C lib regex |

### Instruction Pattern Heuristics

| Function | Purpose | Returns True If |
|----------|---------|----------------|
| `hasHardwareIOSignalForHeuristics()` | Detects MMIO access | `LUI` with I/O address range (0x10000000-0x14000000) |
| `hasLargeComplexMMISignalForHeuristics()` | Detects complex SIMD | Function > threshold size and contains MMI instructions |
| `hasSelfModifyingSignalForHeuristics()` | Detects code modification | Store instruction writes to code section |
| `shouldSkipForPatchDensityForHeuristics()` | Checks patch overload | Patch count > 5 and density > 20% |

### Auto-Skip Decision

```mermaid
flowchart TD
    CheckName["Check function name"]
    
    Whitelist{"isDoNotSkipOrStub()?"}
    KeepFunc["Return false<br/>Do not auto-skip"]
    
    Reliable{"hasReliableSymbolName()?"}
    AutoSkip1["Return true<br/>Auto-skip"]
    
    System{"isSystemSymbolNameForHeuristics()?"}
    AutoSkip2["Return true<br/>Auto-skip"]
    
    KeepByName["Return false<br/>Keep for recompile"]
    
    CheckName --> Whitelist
    Whitelist -->|Yes| KeepFunc
    Whitelist -->|No| Reliable
    Reliable -->|No| AutoSkip1
    Reliable -->|Yes| System
    System -->|Yes| AutoSkip2
    System -->|No| KeepByName
```

**Auto-Skip Logic**: `shouldAutoSkipNameForHeuristics()` implements conservative recompilation: only skip functions with unreliable names or explicit system infrastructure symbols. Game logic functions with meaningful names are always kept for recompilation.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:2090-2132](), [ps2xAnalyzer/src/elf_analyzer.cpp:2168-2184](), [ps2xAnalyzer/src/elf_analyzer.cpp:2186-2206](), [ps2xAnalyzer/src/elf_analyzer.cpp:2208-2249](), [ps2xAnalyzer/src/elf_analyzer.cpp:2251-2279]()

---

## Data Structures Summary

### Key Analyzer State

```cpp
class ElfAnalyzer {
private:
    // Core components
    std::unique_ptr<ElfParser> m_elfParser;
    std::unique_ptr<R5900Decoder> m_decoder;
    std::string m_elfPath;
    
    // Extracted data
    std::vector<Function> m_functions;
    std::vector<Symbol> m_symbols;
    std::vector<Section> m_sections;
    std::vector<Relocation> m_relocations;
    
    // Categorization results
    std::unordered_set<std::string> m_libFunctions;      // Stub candidates
    std::unordered_set<std::string> m_skipFunctions;     // Skip candidates
    std::unordered_set<std::string> m_knownLibNames;     // C library catalog
    
    // Analysis artifacts
    std::unordered_map<uint32_t, CFG> m_functionCFGs;
    std::unordered_map<uint32_t, std::vector<FunctionCall>> m_functionCalls;
    std::vector<JumpTable> m_jumpTables;
    std::map<uint32_t, uint32_t> m_patches;              // address → replacement
    std::map<uint32_t, std::string> m_patchReasons;
    std::map<uint32_t, uint32_t> m_mmioByInstructionAddress;
    
    // Data usage tracking
    std::map<std::string, std::set<std::string>> m_functionDataUsage;
    std::map<uint32_t, std::string> m_commonDataAccess;
    
    // Entry point tracking
    std::unordered_set<uint32_t> m_forceRecompileStarts;
};
```

Sources: Throughout [ps2xAnalyzer/src/elf_analyzer.cpp]()

---

# Page: Configuration File Format

# Configuration File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ps2xAnalyzer/src/elf_analyzer.cpp](ps2xAnalyzer/src/elf_analyzer.cpp)
- [ps2xRecomp/example_config.toml](ps2xRecomp/example_config.toml)

</details>



This document describes the TOML configuration file format used by ps2xRecomp to control the static recompilation process. The configuration file is generated by ps2xAnalyzer (see [4.1](#4.1)) and consumed by ps2xRecomp (see [5](#5)) to determine how functions should be categorized and translated.

The configuration file serves as the primary control interface between analysis and recompilation, allowing both automated generation and manual refinement of the recompilation strategy.

---

## Configuration File Overview

The configuration file uses TOML format and consists of several sections that control different aspects of the recompilation process. Each section serves a specific purpose in guiding how the recompiler handles different parts of the PS2 ELF binary.

### Configuration Flow Through the System

```mermaid
graph TB
    subgraph "Analysis Phase"
        ElfAnalyzer["ElfAnalyzer::analyze()"]
        Generate["ElfAnalyzer::generateToml()"]
        
        ElfAnalyzer --> Generate
    end
    
    subgraph "Configuration File"
        General["[general]<br/>Input/Output paths<br/>Policy flags"]
        Stubs["stubs array<br/>Library functions"]
        Skip["skip array<br/>System functions"]
        Patches["[patches]<br/>Instruction replacements"]
        MMIO["[mmio]<br/>Hardware access points"]
        JumpTables["[jump_tables]<br/>Switch statement tables"]
        Performance["[performance]<br/>Critical functions"]
    end
    
    subgraph "Recompilation Phase"
        PS2Recomp["PS2Recompiler::recompile()"]
        ConfigLoader["Load TOML configuration"]
        Categorize["Categorize functions"]
        CodeGen["Generate C++ code"]
        
        ConfigLoader --> Categorize
        Categorize --> CodeGen
    end
    
    Generate --> General
    Generate --> Stubs
    Generate --> Skip
    Generate --> Patches
    Generate --> MMIO
    Generate --> JumpTables
    Generate --> Performance
    
    General --> ConfigLoader
    Stubs --> ConfigLoader
    Skip --> ConfigLoader
    Patches --> ConfigLoader
    MMIO --> ConfigLoader
    JumpTables --> ConfigLoader
    Performance --> ConfigLoader
    
    PS2Recomp --> ConfigLoader
```

**Sources:** [ps2xAnalyzer/src/elf_analyzer.cpp:93-300](), [README.md:79-132]()

---

## General Section

The `[general]` section contains global configuration settings that control the recompilation process.

### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `input` | String | Yes | Path to the input PS2 ELF file |
| `ghidra_output` | String | No | Path to optional Ghidra function map CSV for enhanced symbol information |
| `output` | String | Yes | Path to output directory for generated C++ files |
| `single_file_output` | Boolean | No | If `true`, generates a single combined C++ file; if `false`, generates one file per function (default: `false`) |
| `patch_syscalls` | Boolean | No | If `true`, applies instruction patches to `SYSCALL` instructions (default: `false`, not recommended) |
| `patch_cop0` | Boolean | No | If `true`, applies instruction patches to COP0 coprocessor instructions (default: `true`) |
| `patch_cache` | Boolean | No | If `true`, applies instruction patches to CACHE instructions (default: `true`) |

### Example

```toml
[general]
input = "game.elf"
ghidra_output = ""
output = "output/"
single_file_output = false
patch_syscalls = false
patch_cop0 = true
patch_cache = true
```

### Patch Policy Flags

The patch policy flags control how the recompiler handles specific instruction categories:

- **`patch_syscalls`**: When `false`, `SYSCALL` instructions are translated to runtime dispatcher calls rather than being patched. This is the recommended approach as it allows runtime flexibility.
- **`patch_cop0`**: COP0 instructions typically access kernel-mode registers. Setting this to `true` allows the recompiler to replace these with NOPs or appropriate emulation code.
- **`patch_cache`**: CACHE instructions manipulate CPU caches. Setting this to `true` allows these to be replaced with NOPs as cache behavior is not relevant in recompiled code.

**Sources:** [ps2xAnalyzer/src/elf_analyzer.cpp:123-139](), [README.md:82-92]()

---

## Stubs Array

The `stubs` array lists functions that should be stubbed rather than recompiled. Stubbed functions generate wrapper code that dispatches to runtime handler implementations in `ps2xRuntime`.

### Syntax

Stubs can be specified in three forms:

1. **Function name**: `"functionName"`
2. **Address binding**: `"handlerName@0xADDRESS"`
3. **Generic handler**: `"ret0@0xADDRESS"`, `"ret1@0xADDRESS"`, `"reta0@0xADDRESS"`

### Function Name Stubs

When a function name is provided, the recompiler generates a stub that calls the corresponding runtime handler by name. The handler must exist in either `PS2_SYSCALL_LIST` or `PS2_STUB_LIST` in the runtime.

```toml
stubs = [
  "printf",
  "malloc",
  "free",
  "memcpy",
  "memset",
]
```

### Address Binding for Stripped ELFs

For stripped or retail game builds where symbol names are unavailable, functions can be bound directly by their start address. This allows mapping a specific function address to a named runtime handler.

```toml
stubs = [
  "sceCdRead@0x00123456",
  "SifLoadModule@0x00127890",
  "FlushCache@0x00100ABC",
]
```

**Important constraints for address bindings:**
- The address must be the exact function entry point in the specific ELF build
- Addresses are not portable across different game versions, regions, or builds
- The handler name must match an entry in `PS2_SYSCALL_LIST` or `PS2_STUB_LIST`

### Generic Return Handlers

For rapid prototyping or identifying function importance, generic return handlers are available:

- **`ret0@0xADDRESS`**: Function returns 0
- **`ret1@0xADDRESS`**: Function returns 1
- **`reta0@0xADDRESS`**: Function returns the value of argument register `a0`

```toml
stubs = [
  "ret0@0x001D9410",  # Function that should return 0
  "ret1@0x001D5BC8",  # Function that should return 1
  "reta0@0x0024B7C0", # Function that echoes first parameter
]
```

### Address Binding Resolution Flow

```mermaid
flowchart TD
    Start["Function at 0xADDRESS<br/>needs binding"]
    CheckConfig{"Address in<br/>stubs array?"}
    ParseBinding["Parse binding<br/>handlerName@0xADDRESS"]
    CheckHandler{"Handler exists<br/>in runtime?"}
    GenerateStub["Generate stub calling<br/>ps2_stubs::handlerName()"]
    CheckReloc{"Relocation symbol<br/>available?"}
    UseReloc["Use relocation symbol<br/>for runtime lookup"]
    FallbackDispatch["Generate runtime->lookupFunction()<br/>fallback call"]
    
    Start --> CheckConfig
    CheckConfig -->|Yes| ParseBinding
    CheckConfig -->|No| CheckReloc
    ParseBinding --> CheckHandler
    CheckHandler -->|Yes| GenerateStub
    CheckHandler -->|No| FallbackDispatch
    CheckReloc -->|Yes| UseReloc
    CheckReloc -->|No| FallbackDispatch
```

**Sources:** [ps2xAnalyzer/src/elf_analyzer.cpp:217-223](), [README.md:94-103]()

---

## Skip Array

The `skip` array lists functions that should not be recompiled at all. For these functions, the recompiler generates explicit `ps2_stubs::TODO_NAMED(...)` wrapper functions that log unimplemented calls.

### Syntax

Skip entries use the same selector format as stubs:

```toml
skip = [
  "functionName",
  "functionName@0xADDRESS",
]
```

### When to Use Skip

Functions should be added to the `skip` array when:

- The function accesses hardware that cannot be emulated
- The function contains self-modifying code that cannot be statically translated
- The function has excessive complexity that makes recompilation impractical
- The function is system-level code that should be replaced by runtime equivalents

### Function Selector Disambiguation

For ELF files with duplicate function names at different addresses, the analyzer automatically generates disambiguated selectors using the format `functionName@0xADDRESS`. This ensures each function instance can be individually controlled.

The analyzer's `makeSelector()` lambda implements this logic:

```
If function name appears only once:
    selector = "functionName"
Else:
    selector = "functionName@0xADDRESS"
```

### Skip vs. Stub Decision

```mermaid
graph TB
    Function["Function"]
    IsLibrary{"Standard library<br/>function?"}
    IsSystem{"System/kernel<br/>function?"}
    HasSymbol{"Has reliable<br/>symbol name?"}
    CanRecompile{"Can statically<br/>recompile?"}
    
    Stub["Add to stubs array<br/>Call runtime handler"]
    Skip["Add to skip array<br/>Generate TODO wrapper"]
    Recompile["Recompile normally"]
    
    Function --> HasSymbol
    HasSymbol -->|Yes| IsLibrary
    HasSymbol -->|No| CanRecompile
    IsLibrary -->|Yes| Stub
    IsLibrary -->|No| IsSystem
    IsSystem -->|Yes| Skip
    IsSystem -->|No| CanRecompile
    CanRecompile -->|Yes| Recompile
    CanRecompile -->|No| Skip
```

**Sources:** [ps2xAnalyzer/src/elf_analyzer.cpp:225-231](), [ps2xAnalyzer/src/elf_analyzer.cpp:141-212]()

---

## Patches Section

The `[patches]` section specifies raw instruction replacements to apply during recompilation. This allows working around problematic code patterns that cannot be directly translated.

### Structure

```toml
[patches]
instructions = [
  { address = "0xADDRESS", value = "0xINSTRUCTION" },
]
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `address` | Hex String | Virtual address of the instruction to patch |
| `value` | Hex String | 32-bit replacement instruction word |

### Common Patch Patterns

**NOP instruction (0x00000000):**
```toml
{ address = "0x100004", value = "0x00000000" }
```

**Replace immediate value:**
```toml
{ address = "0x100104", value = "0x24040000" }  # ADDIU $a0, $zero, 0
```

### Patch Generation

The analyzer automatically identifies potential patches during analysis, particularly for:

- **Self-modifying code**: Stores to code addresses followed by jumps
- **MMIO accesses**: Detected hardware register accesses
- **Problematic instruction sequences**: Patterns that cause translation issues

The analyzer stores patch candidates in two maps:
- `m_patches`: Maps address to replacement instruction value
- `m_patchReasons`: Maps address to human-readable reason string

### Patch Optimization

The analyzer's `optimizePatches()` method performs post-analysis optimization:

1. Groups patches by containing function
2. If a function has >3 patches, considers moving it to `skip` array
3. Identifies sequential NOP patches that could be combined
4. Removes patches for functions moved to `skip`

**Sources:** [ps2xAnalyzer/src/elf_analyzer.cpp:268-280](), [ps2xAnalyzer/src/elf_analyzer.cpp:681-743](), [ps2xAnalyzer/src/elf_analyzer.cpp:1580-1659]()

---

## MMIO Section

The `[mmio]` section documents detected Memory-Mapped I/O (MMIO) accesses. Each entry maps an instruction address to the hardware register address it accesses.

### Structure

```toml
[mmio]
"0xINSTRUCTION_ADDR" = "0xMMIO_ADDR"
```

### MMIO Address Ranges

The analyzer detects accesses to these PS2 hardware ranges:

| Range | Description |
|-------|-------------|
| 0x10000000-0x14000000 | I/O registers (GS, VIF, IPU, etc.) |
| 0x70000000-0x70004000 | Scratchpad RAM |

### Detection Logic

MMIO detection occurs in `analyzeDataUsage()`:

1. Look for `LUI` instruction setting up high 16 bits of address
2. Find subsequent `LW`/`SW` using that register with offset
3. Compute full target address: `(lui_immediate << 16) + sign_extend(offset)`
4. If address falls in MMIO range, record the mapping

### Example

```toml
[mmio]
"0x00100234" = "0x10003000"  # GS register access
"0x00100450" = "0x70000000"  # Scratchpad access
```

This information helps runtime developers understand which instructions interact with hardware and may need special handling.

**Sources:** [ps2xAnalyzer/src/elf_analyzer.cpp:233-243](), [ps2xAnalyzer/src/elf_analyzer.cpp:589-596]()

---

## Jump Tables Section

The `[jump_tables]` section documents detected jump tables (switch statement implementations). Each table entry specifies the base address, indexed entries, and target addresses.

### Structure

```toml
[[jump_tables.table]]
address = "0xTABLE_ADDR"
entries = [
  { index = 0, target = "0xCASE_0" },
  { index = 1, target = "0xCASE_1" },
  # ...
]
```

### Jump Table Detection Pattern

The analyzer's `detectJumpTablesForHeuristics()` method identifies jump tables by recognizing this common MIPS pattern:

```
SLTIU  $temp, $index, NUM_ENTRIES  # Bounds check
BEQ/BNE $temp, $zero, default      # Branch if out of range
...
LUI    $base, table_hi             # Load table address high
ADDIU/ORI $base, $base, table_lo   # Add/or table address low
SLL    $temp, $index, 2/3          # Scale index (×4 or ×8)
ADDU   $addr, $base, $temp         # Compute entry address
LW     $target, 0($addr)           # Load target address
JR     $target                     # Jump to case
```

### Detection Algorithm

```mermaid
flowchart TD
    Start["Scan function<br/>instructions"]
    FindSLTIU["Find SLTIU instruction<br/>(bounds check)"]
    FindBranch["Find BNE/BEQ<br/>(range check)"]
    FindLoad["Find LW/LD + JR pair<br/>(load and jump)"]
    ExtractCount["Extract entry count<br/>from SLTIU immediate"]
    FindBase["Backtrack to find<br/>LUI + ADDIU/ORI<br/>(table base address)"]
    ValidateEntries["Read table entries<br/>from memory"]
    CheckTargets{"Enough valid<br/>code targets?"}
    AddTable["Add to jump tables list"]
    Continue["Continue scan"]
    
    Start --> FindSLTIU
    FindSLTIU --> FindBranch
    FindBranch --> FindLoad
    FindLoad --> ExtractCount
    ExtractCount --> FindBase
    FindBase --> ValidateEntries
    ValidateEntries --> CheckTargets
    CheckTargets -->|Yes| AddTable
    CheckTargets -->|No| Continue
    AddTable --> Continue
    Continue --> Start
```

### Entry Validation

The detector validates jump table entries by:

1. Reading each potential entry address from ELF memory
2. Checking if the value looks like a valid code address (falls within code sections)
3. Requiring at least 2 valid entries
4. Requiring >50% of entries to be valid code targets

### Use in Recompilation

Jump table information is consumed by the recompiler to:

- Generate appropriate entry point wrappers for each case target
- Understand mid-function entry points that aren't normal function calls
- Properly handle control flow in switch statements

**Sources:** [ps2xAnalyzer/src/elf_analyzer.cpp:245-266](), [ps2xAnalyzer/src/elf_analyzer.cpp:884-1133](), [ps2xAnalyzer/src/elf_analyzer.cpp:1135-1169]()

---

## Performance Section

The `[performance]` section identifies functions that may require special attention or manual optimization due to performance-critical characteristics.

### Structure

```toml
[performance]
critical = [
  "functionName",  # Comment describing why it's critical
]
```

### Criticality Criteria

The analyzer marks functions as performance-critical based on:

1. **SIMD instruction usage**: Functions using MMI (Multimedia Instructions) or VU0 macro instructions
2. **Tight loops**: Functions containing small backward-branching loops

### Detection Methods

**SIMD Instructions:**

The analyzer checks if a function uses:
- MMI instructions via `hasMMIInstructions(func)`
- VU0 instructions via `hasVUInstructions(func)`

```toml
critical = [
  "vectorTransform",  # Uses SIMD instructions
]
```

**Loop Detection:**

The analyzer's `isLoopHeavyFunction()` and `analyzePerformanceCriticalPaths()` identify tight loops by:

1. Finding backward branches (target address < current address)
2. Computing loop size in instructions
3. Flagging loops with <20 instructions as "tight"
4. Checking for multimedia instructions within loop body

```toml
critical = [
  "innerLoop",  # Contains heavy loops
]
```

### Purpose

This section serves as a hint to developers that these functions:
- May benefit from manual inspection and optimization
- Could be candidates for hand-written assembly or intrinsics
- Should be profiled in the final recompiled application
- Might need special handling for SIMD operations

**Sources:** [ps2xAnalyzer/src/elf_analyzer.cpp:282-296](), [ps2xAnalyzer/src/elf_analyzer.cpp:1171-1225]()

---

## Complete Configuration Example

Here is a complete example configuration file showing all sections with realistic values:

```toml
# PS2Recomp configuration for: game.elf
# Generated by ElfAnalyzer

[general]
# Path to input ELF file
input = "game.elf"

# Path to Ghidra exported function map (optional CSV)
ghidra_output = ""

# Path to output directory
output = "output/"

# Single file output mode (recommended for large games)
single_file_output = false

# Patch policy (instruction-driven handling is preferred for syscalls)
patch_syscalls = false
patch_cop0 = true
patch_cache = true

# Functions to stub (these will generate empty implementations)
stubs = [
  "printf",
  "malloc",
  "free",
  "memcpy",
  "memset",
  "sceCdRead@0x00123456",
  "SifLoadModule@0x00127890",
  "ret0@0x001D9410",
]

# Functions to skip (these will not be recompiled)
skip = [
  "abort",
  "exit",
  "_exit",
  "FlushCache",
  "SyncDCache",
]

# Detected MMIO accesses
[mmio]
"0x00100234" = "0x10003000"
"0x00100450" = "0x70000000"

# Jump tables detected in the program
[[jump_tables.table]]
address = "0x00200000"
entries = [
  { index = 0, target = "0x00200100" },
  { index = 1, target = "0x00200200" },
  { index = 2, target = "0x00200300" },
]

[[jump_tables.table]]
address = "0x00300000"
entries = [
  { index = 0, target = "0x00300100" },
  { index = 1, target = "0x00300150" },
]

# Patches to apply during recompilation
[patches]
# Individual instruction patches
instructions = [
  { address = "0x00100004", value = "0x00000000" },  # Potential self-modifying code
  { address = "0x00100450", value = "0x00000000" },  # Potential self-modifying code
]

# Performance critical functions (may need manual optimization)
[performance]
critical = [
  "vectorTransform",  # Uses SIMD instructions
  "matrixMultiply",   # Uses SIMD instructions
  "innerLoop",        # Contains heavy loops
]
```

### Configuration File Generation Process

```mermaid
sequenceDiagram
    participant User
    participant Analyzer as "ElfAnalyzer"
    participant Parser as "ElfParser"
    participant Decoder as "R5900Decoder"
    participant TOML as "config.toml"
    
    User->>Analyzer: analyze()
    Analyzer->>Parser: extractFunctions()
    Analyzer->>Parser: extractSymbols()
    Analyzer->>Decoder: decodeFunction()
    
    Analyzer->>Analyzer: analyzeEntryPoint()
    Analyzer->>Analyzer: analyzeLibraryFunctions()
    Analyzer->>Analyzer: analyzeDataUsage()
    Analyzer->>Analyzer: detectJumpTables()
    Analyzer->>Analyzer: identifyPotentialPatches()
    Analyzer->>Analyzer: analyzePerformanceCriticalPaths()
    
    Analyzer->>Analyzer: categorizeFunction()
    Note over Analyzer: Populate m_libFunctions<br/>Populate m_skipFunctions<br/>Populate m_patches<br/>Populate m_jumpTables
    
    User->>Analyzer: generateToml(outputPath)
    
    Analyzer->>TOML: Write [general] section
    Analyzer->>TOML: Write stubs array
    Analyzer->>TOML: Write skip array
    Analyzer->>TOML: Write [mmio] section
    Analyzer->>TOML: Write [jump_tables] section
    Analyzer->>TOML: Write [patches] section
    Analyzer->>TOML: Write [performance] section
    
    TOML-->>User: config.toml ready
```

**Sources:** [ps2xAnalyzer/src/elf_analyzer.cpp:93-300](), [ps2xRecomp/example_config.toml:1-60]()

---

# Page: ps2xRecomp: Static Recompilation System

# ps2xRecomp: Static Recompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRecomp/include/ps2recomp/ps2_recompiler.h](ps2xRecomp/include/ps2recomp/ps2_recompiler.h)
- [ps2xRecomp/src/lib/ps2_recompiler.cpp](ps2xRecomp/src/lib/ps2_recompiler.cpp)

</details>



## Purpose and Scope

The ps2xRecomp subsystem transforms PlayStation 2 ELF executables into C++ source code that can be compiled to native machine code. The system reads PS2 MIPS R5900 binary instructions and generates functionally equivalent C++ statements using runtime macros and helper functions.

This document covers the `PS2Recompiler` orchestrator class, instruction decoding workflow, function discovery mechanisms, code generation pipeline, and output file structure. Child pages cover specific subsystems:
- [PS2Recompiler Orchestrator](#5.1) - Main coordination class
- [R5900 Instruction Decoding](#5.2) - MIPS instruction decoding
- [Code Generation Pipeline](#5.3) - C++ code generation
- [Function Discovery and Classification](#5.4) - Entry point discovery and function categorization
- [Data Structures and Types](#5.5) - Core data structures

## System Overview

The ps2xRecomp system implements a multi-stage recompilation pipeline coordinated by the `PS2Recompiler` class. The pipeline processes PS2 ELF binaries through parsing, configuration loading, instruction decoding, function discovery, and C++ code generation phases.

### Component Architecture

```mermaid
graph TB
    subgraph "PS2Recompiler Class"
        Recompiler["PS2Recompiler"]
        Recompiler --> ConfigMgr["m_configManager<br/>ConfigManager"]
        Recompiler --> ElfParser["m_elfParser<br/>ElfParser*"]
        Recompiler --> Decoder["m_decoder<br/>R5900Decoder*"]
        Recompiler --> CodeGen["m_codeGenerator<br/>CodeGenerator*"]
    end
    
    subgraph "Input Data"
        Config["config.toml"]
        ElfFile["PS2 ELF Binary"]
        GhidraMap["Ghidra Map<br/>(optional)"]
    end
    
    subgraph "Internal State"
        Functions["m_functions<br/>vector<Function>"]
        Symbols["m_symbols<br/>vector<Symbol>"]
        Sections["m_sections<br/>vector<Section>"]
        Decoded["m_decodedFunctions<br/>map<addr, vector<Instruction>>"]
        Skip["m_skipFunctions<br/>m_skipFunctionStarts"]
        Stubs["m_stubFunctions<br/>m_stubFunctionStarts"]
        Renames["m_functionRenames<br/>map<addr, string>"]
    end
    
    subgraph "Output Files"
        HeaderFile["ps2_recompiled_functions.h"]
        ImplFile["ps2_recompiled_functions.cpp"]
        StubHeader["ps2_recompiled_stubs.h"]
        RegFile["register_functions.cpp"]
    end
    
    Config --> ConfigMgr
    ElfFile --> ElfParser
    GhidraMap --> ElfParser
    
    ElfParser --> Functions
    ElfParser --> Symbols
    ElfParser --> Sections
    
    Functions --> Decoder
    Decoder --> Decoded
    
    Decoded --> CodeGen
    Symbols --> CodeGen
    Functions --> CodeGen
    Renames --> CodeGen
    
    CodeGen --> HeaderFile
    CodeGen --> ImplFile
    CodeGen --> StubHeader
    CodeGen --> RegFile
```

The `PS2Recompiler` class orchestrates the entire pipeline, maintaining internal state maps for function categorization, decoded instructions, and name sanitization.

Sources: [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:24-74](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:681-850]()

## Core Components

### PS2Recompiler Class Structure

The `PS2Recompiler` class coordinates the complete recompilation workflow through three public methods:

```mermaid
graph TB
    Init["initialize()"]
    Recomp["recompile()"]
    GenOut["generateOutput()"]
    
    Init --> LoadConfig["Load config.toml"]
    Init --> ParseELF["Parse ELF structure"]
    Init --> CreateDecoder["Create R5900Decoder"]
    Init --> CreateCodeGen["Create CodeGenerator"]
    Init --> ExtractBootstrap["Extract bootstrap info<br/>(entry, bss, gp)"]
    
    Recomp --> ProcessFuncs["Process each function"]
    ProcessFuncs --> CheckStub["isStubFunction()"]
    ProcessFuncs --> CheckSkip["shouldSkipFunction()"]
    ProcessFuncs --> DecodeFn["decodeFunction()"]
    Recomp --> DiscoverEntries["discoverAdditionalEntryPoints()"]
    
    GenOut --> RenameMap["Build m_functionRenames"]
    GenOut --> GenStubs["Generate stub wrappers"]
    GenOut --> GenHeader["generateFunctionHeader()"]
    GenOut --> GenImpls["Generate implementations"]
    GenOut --> GenRegister["Generate register_functions.cpp"]
    GenOut --> GenStubHeader["generateStubHeader()"]
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:688-850](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:852-912](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:914-1148]()

### Internal State Maps

The recompiler maintains several internal state maps for tracking function categorization and metadata:

| Data Structure | Type | Purpose |
|---|---|---|
| `m_functions` | `std::vector<Function>` | All extracted functions with metadata |
| `m_symbols` | `std::vector<Symbol>` | Symbol table entries |
| `m_sections` | `std::vector<Section>` | ELF section information |
| `m_decodedFunctions` | `std::unordered_map<uint32_t, std::vector<Instruction>>` | Decoded instruction sequences keyed by start address |
| `m_skipFunctions` | `std::unordered_map<std::string, bool>` | Functions to wrap with TODO_NAMED |
| `m_skipFunctionStarts` | `std::unordered_set<uint32_t>` | Skip functions identified by address |
| `m_stubFunctions` | `std::unordered_set<std::string>` | Stub functions by name |
| `m_stubFunctionStarts` | `std::unordered_set<uint32_t>` | Stub functions by address |
| `m_stubHandlerBindingsByStart` | `std::unordered_map<uint32_t, std::string>` | Maps function addresses to handler names |
| `m_generatedStubs` | `std::map<uint32_t, std::string>` | Generated stub/skip wrapper code |
| `m_functionRenames` | `std::unordered_map<uint32_t, std::string>` | Sanitized C++ function names |
| `m_bootstrapInfo` | `CodeGenerator::BootstrapInfo` | Entry point, BSS range, and GP register |

Sources: [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:44-63]()

### Function Selection and Categorization

Functions are selected for processing based on TOML configuration using the `FunctionSelector` syntax, which supports both name-based and address-based selection:

```mermaid
graph LR
    Input["Config Entry"]
    Parse["parseFunctionSelector()"]
    Selector["FunctionSelector struct"]
    
    Input --> Parse
    Parse --> Selector
    
    Selector --> Name["name: string"]
    Selector --> Start["start: optional<uint32_t>"]
    
    Name --> Example1["'functionName'"]
    Start --> Example2["'0x100000'"]
    Name -.-> Example3["'functionName@0x100000'"]
    Start -.-> Example3
```

The selector format supports three patterns:
- **Name only**: `"functionName"` - matches by symbol name
- **Address only**: `"0x100000"` - matches by start address (hex or decimal)
- **Name and address**: `"functionName@0x100000"` - matches by both

This selector is parsed by `parseFunctionSelector()` and used to populate `m_skipFunctions`, `m_stubFunctions`, and their corresponding address-based maps.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:194-236](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:699-735]()

### Function Classification Workflow

During `recompile()`, each function is classified into one of three categories:

```mermaid
graph TB
    Function["Function"]
    
    Function --> CheckStub{"isStubFunction()"}
    CheckStub -->|Yes| MarkStub["function.isStub = true"]
    CheckStub -->|No| CheckSkip{"shouldSkipFunction()"}
    
    CheckSkip -->|Yes| MarkSkip["function.isSkipped = true"]
    CheckSkip -->|No| Decode["decodeFunction()"]
    
    Decode -->|Success| MarkRecomp["function.isRecompiled = true"]
    Decode -->|Failure| MarkSkipFail["function.isSkipped = true"]
    
    MarkStub --> StubWrapper["Generate stub dispatch wrapper"]
    MarkSkip --> TodoWrapper["Generate TODO_NAMED wrapper"]
    MarkRecomp --> FullRecomp["Full C++ translation"]
```

Classification logic:
- **Stub functions**: Dispatch to runtime handlers in `ps2_syscalls::` or `ps2_stubs::` namespace
- **Skip functions**: Wrapped with `ps2_stubs::TODO_NAMED()` for unimplemented functionality
- **Recompiled functions**: Full instruction-by-instruction C++ translation

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:862-895](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1347-1369](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:979-1033]()

## Recompilation Pipeline

### Initialization Sequence

The `initialize()` method establishes the complete processing context:

```mermaid
sequenceDiagram
    participant Main
    participant PR as "PS2Recompiler"
    participant CM as "m_configManager"
    participant EP as "m_elfParser"
    participant Maps as "Internal Maps"
    participant Decoder as "m_decoder"
    participant CodeGen as "m_codeGenerator"
    
    Main->>PR: initialize()
    PR->>CM: loadConfig()
    CM-->>PR: m_config (RecompilerConfig)
    
    PR->>Maps: Populate skip/stub maps
    Note over PR,Maps: Parse function selectors<br/>Build m_skipFunctions, m_stubFunctions<br/>Build m_stubHandlerBindingsByStart
    
    PR->>EP: parse()
    EP-->>PR: Success/Failure
    PR->>EP: loadGhidraFunctionMap() [optional]
    PR->>EP: extractFunctions()
    EP-->>PR: m_functions
    PR->>EP: extractSymbols()
    EP-->>PR: m_symbols
    PR->>EP: getSections()
    EP-->>PR: m_sections
    PR->>EP: getRelocations()
    EP-->>PR: m_relocations
    
    PR->>PR: Extract bootstrap info
    Note over PR: Find entry point, BSS range, _gp symbol
    
    PR->>Decoder: Create R5900Decoder
    PR->>CodeGen: Create CodeGenerator
    PR->>CodeGen: setRelocationCallNames()
    PR->>CodeGen: setBootstrapInfo()
    
    PR-->>Main: true (success)
```

The initialization process builds several critical mappings:
- **Skip/stub function maps**: Populated from `m_config.skipFunctions` and `m_config.stubImplementations` arrays
- **Stub handler bindings**: Maps function addresses to specific handler names for dispatch resolution
- **Relocation call names**: Maps instruction addresses to symbol names for call resolution
- **Bootstrap info**: Extracts entry point, BSS memory range, and global pointer register value

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:688-850]()

### Function Decoding Process

The `decodeFunction()` method processes each 4-byte instruction in the function's address range, applying patches and MMIO annotations:

```mermaid
graph TB
    Start["decodeFunction(Function&)"]
    Start --> Loop["For address in [start, end)"]
    
    Loop --> ValidCheck["m_elfParser->isValidAddress()"]
    ValidCheck -->|Invalid| Truncate["Truncate and return"]
    ValidCheck -->|Valid| Read["readWord(address)"]
    
    Read --> CheckPatch{"m_config.patches<br/>contains address?"}
    CheckPatch -->|Yes| ClassifyPatch["classifyPatchedInstruction()"]
    ClassifyPatch --> ShouldApply{"shouldApplyConfiguredPatch()?"}
    ShouldApply -->|Yes| ApplyPatch["Use patched value"]
    ShouldApply -->|No| UseOriginal["Use original"]
    CheckPatch -->|No| UseOriginal
    
    ApplyPatch --> Decode["m_decoder->decodeInstruction()"]
    UseOriginal --> Decode
    
    Decode --> CheckMmio{"m_config.mmioByInstructionAddress<br/>contains address?"}
    CheckMmio -->|Yes| SetMmio["inst.isMmio = true<br/>inst.mmioAddress = ..."]
    CheckMmio -->|No| Store["instructions.push_back(inst)"]
    SetMmio --> Store
    
    Store --> Loop
    
    Loop --> Done["m_decodedFunctions[start] = instructions"]
    Done --> Return["return true"]
```

Patch classification determines whether to apply a configured patch based on instruction type:
- **Syscall patches**: Controlled by `config.patchSyscalls`
- **COP0 patches**: Controlled by `config.patchCop0`
- **Cache patches**: Controlled by `config.patchCache`
- **Generic patches**: Always applied

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1265-1345](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:80-119]()

## Function Discovery System

### Additional Entry Point Discovery

The recompiler performs multi-pass entry point discovery to identify jump table targets and mid-function entry points that are not captured by ELF symbol tables:

```mermaid
graph TB
    Start["discoverAdditionalEntryPoints()"]
    Start --> Impl["discoverAdditionalEntryPointsImpl()"]
    
    Impl --> BuildExisting["Build existingStarts set"]
    Impl --> WhileLoop["while (true)"]
    
    WhileLoop --> ScanFuncs["Scan all recompiled functions"]
    ScanFuncs --> CheckJumps["Find J/JAL instructions"]
    CheckJumps --> DecodeTarget["decodeAbsoluteJumpTarget()"]
    
    DecodeTarget --> Validate{"Valid executable address?<br/>Not in existingStarts?"}
    Validate -->|No| NextInst["Next instruction"]
    Validate -->|Yes| FindContainer["findContainingFunction()"]
    
    FindContainer --> InSameFunc{"target in same function?"}
    InSameFunc -->|Yes| SkipInternal["Skip (internal branch)"]
    InSameFunc -->|No| CreateEntry["Create entry_0xXXXX function"]
    
    CreateEntry --> SliceOrDecode{"Contained in<br/>existing function?"}
    SliceOrDecode -->|Yes| Slice["Slice instructions from container"]
    SliceOrDecode -->|No| DecodeNew["decodeFunction(entry)"]
    
    Slice --> AddToNew["Add to newEntries"]
    DecodeNew --> AddToNew
    
    NextInst --> CheckMore{"More instructions?"}
    CheckMore -->|Yes| ScanFuncs
    CheckMore -->|No| CheckNewEntries{"newEntries empty?"}
    
    CheckNewEntries -->|Yes| Break["break"]
    CheckNewEntries -->|No| MergeEntries["Merge into m_functions<br/>Update existingStarts"]
    
    MergeEntries --> WhileLoop
    
    Break --> Reslice["resliceEntryFunctionsImpl()"]
    Reslice --> Return["Return stats"]
```

Discovery algorithm details:
- **Static jump target extraction**: Analyzes `J` and `JAL` instructions to find compile-time target addresses
- **Containment checking**: Determines if targets lie within existing function boundaries
- **Internal vs external targets**: Internal branches are handled as labels; external targets become new functions
- **Multi-pass discovery**: Iterates until no new entry points are found
- **Instruction slicing**: Entry points within existing functions share decoded instructions

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:244-513](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1241-1263]()

### Function Reslicing

After discovery, entry functions are resliced to ensure proper boundary alignment:

```mermaid
graph TB
    Start["resliceEntryFunctionsImpl()"]
    Start --> BuildBounds["Build boundaryStarts from all functions"]
    
    BuildBounds --> ForEach["For each entry_* function"]
    ForEach --> FindContainer["findContainingFunction()"]
    
    FindContainer --> DetermineEnd["Determine sliceEndAddress"]
    DetermineEnd --> SetEnd["min(containingEnd, nextBoundaryStart)"]
    
    SetEnd --> FindSource{"Has containing function?"}
    FindSource -->|Yes| GetContaining["Use containing function's instructions"]
    FindSource -->|No| GetOwn["Use own decoded instructions"]
    
    GetContaining --> SliceRange["Slice from start to sliceEndAddress"]
    GetOwn --> SliceRange
    
    SliceRange --> UpdateDecoded["m_decodedFunctions[start] = sliced"]
    UpdateDecoded --> UpdateEnd["function.end = sliceEndAddress"]
    
    UpdateEnd --> CountChange{"Changed?"}
    CountChange -->|Yes| IncrCount["++reslicedCount"]
    CountChange -->|No| NextFunc["Next function"]
    IncrCount --> NextFunc
    
    NextFunc --> ForEach
    
    ForEach --> Return["Return reslicedCount"]
```

Reslicing ensures that:
- Entry functions have correct end boundaries
- No instruction overlap between adjacent functions
- Decoded instruction sequences are properly segmented

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:520-678]()

## Stub and Skip Function Generation

### Stub Dispatch Wrapper Generation

Stub functions dispatch to runtime handler implementations in the `ps2_syscalls::` or `ps2_stubs::` namespaces:

```mermaid
graph TB
    GenStub["Generate stub wrapper for function"]
    GenStub --> SavePC["Save entry PC: __entryPc = ctx->pc"]
    
    SavePC --> ResolveHandler["Resolve handler name"]
    ResolveHandler --> CheckBinding{"m_stubHandlerBindingsByStart<br/>has binding?"}
    CheckBinding -->|Yes| UseBinding["Use configured binding"]
    CheckBinding -->|No| UseFuncName["Use function.name"]
    
    UseBinding --> ResolveSyscall["ps2_runtime_calls::resolveSyscallName()"]
    UseFuncName --> ResolveSyscall
    
    ResolveSyscall --> CheckSyscall{"Found syscall?"}
    CheckSyscall -->|Yes| CallSyscall["ps2_syscalls::handlerName(...)"]
    CheckSyscall -->|No| ResolveStub["ps2_runtime_calls::resolveStubName()"]
    
    ResolveStub --> CheckStubName{"Found stub?"}
    CheckStubName -->|Yes| CallStub["ps2_stubs::handlerName(...)"]
    CheckStubName -->|No| CallTODO["ps2_stubs::TODO_NAMED(dispatchName, ...)"]
    
    CallSyscall --> CheckPCChanged{"ctx->pc == __entryPc?"}
    CallStub --> CheckPCChanged
    CallTODO --> CheckPCChanged
    
    CheckPCChanged -->|Yes| SetReturn["ctx->pc = getRegU32(ctx, 31)"]
    CheckPCChanged -->|No| KeepPC["Handler modified PC, keep it"]
    
    SetReturn --> StoreCode["m_generatedStubs[start] = wrapper"]
    KeepPC --> StoreCode
```

The generated wrapper structure:
```cpp
void func_name_0xADDRESS(uint8_t* rdram, R5900Context* ctx, PS2Runtime *runtime) {
    const uint32_t __entryPc = ctx->pc;
    ps2_syscalls::HandlerName(rdram, ctx, runtime); // or ps2_stubs::, or TODO_NAMED
    if (ctx->pc == __entryPc) {
        ctx->pc = getRegU32(ctx, 31);  // Return to caller
    }
}
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:979-1033]()

### Skip Function TODO Wrapper Generation

Skip functions are wrapped with `TODO_NAMED` to indicate unimplemented functionality:

```mermaid
graph TB
    SkipFunc["function.isSkipped = true"]
    SkipFunc --> GenWrapper["Generate TODO wrapper"]
    
    GenWrapper --> SavePC["Save __entryPc"]
    GenWrapper --> CallTODO["ps2_stubs::TODO_NAMED(function.name, ...)"]
    CallTODO --> CheckPC["Check if PC unchanged"]
    CheckPC --> SetReturn["Set return PC if unchanged"]
    
    SetReturn --> Store["Store in m_generatedStubs"]
```

The TODO wrapper logs the unimplemented function name at runtime and allows the system to continue execution with a default return behavior.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:991-993]()

## Output Generation

### File Generation Workflow

The `generateOutput()` method generates all output files:

```mermaid
graph TB
    Start["generateOutput()"]
    Start --> BuildRenames["Build m_functionRenames map"]
    BuildRenames --> SanitizeNames["Sanitize function names<br/>sanitizeFunctionName()"]
    
    SanitizeNames --> CheckBootstrap{"m_bootstrapInfo.valid?"}
    CheckBootstrap -->|Yes| SetEntryName["Set bootstrapInfo.entryName"]
    CheckBootstrap -->|No| GenStubCode["Generate stub/skip wrappers"]
    SetEntryName --> GenStubCode
    
    GenStubCode --> PopulateStubs["Populate m_generatedStubs map"]
    
    PopulateStubs --> GenHeader["generateFunctionHeader()"]
    GenHeader --> OutputHeader["ps2_recompiled_functions.h"]
    
    GenHeader --> CheckMode{"config.singleFileOutput?"}
    CheckMode -->|Yes| CombinedFile["Generate combined file"]
    CheckMode -->|No| IndividualFiles["Generate individual files"]
    
    CombinedFile --> WriteCombined["ps2_recompiled_functions.cpp"]
    IndividualFiles --> WriteIndividual["func_name_0xADDR.cpp"]
    
    WriteCombined --> GenReg["m_codeGenerator->generateFunctionRegistration()"]
    WriteIndividual --> GenReg
    
    GenReg --> WriteReg["register_functions.cpp"]
    WriteReg --> GenStubHdr["generateStubHeader()"]
    GenStubHdr --> WriteStubHdr["ps2_recompiled_stubs.h"]
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:914-1148]()

### Function Name Sanitization

Function names from ELF symbols must be sanitized to valid C++ identifiers:

```mermaid
graph TB
    Input["Function name"]
    Input --> SanitizeBody["sanitizeIdentifierBody()"]
    
    SanitizeBody --> ReplaceChars["Replace non-alnum chars with '_'"]
    ReplaceChars --> CheckFirst["Ensure first char is alpha or '_'"]
    
    CheckFirst --> CheckMain{"name == 'main'?"}
    CheckMain -->|Yes| UsePS2Main["Return 'ps2_main'"]
    CheckMain -->|No| CheckKeyword{"In kKeywords set?"}
    
    CheckKeyword -->|Yes| PrefixPS2["Return 'ps2_' + name"]
    CheckKeyword -->|No| CheckReserved["isReservedCxxIdentifier()?"]
    
    CheckReserved -->|Yes| PrefixPS2
    CheckReserved -->|No| AddressSuffix["Append '_0x' + hex(start)"]
    
    PrefixPS2 --> AddressSuffix
    UsePS2Main --> AddressSuffix
    
    AddressSuffix --> Store["m_functionRenames[start] = name"]
```

Sanitization rules:
- Replace invalid characters with underscores
- Prefix with underscore if starting with digit
- Rename `main` to `ps2_main` to avoid conflict
- Prefix C++ keywords with `ps2_`
- Prefix reserved identifiers (`__*`, `_[A-Z]*`) with `ps2_`
- Append `_0x{address}` suffix for uniqueness

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:30-73](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1431-1450](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:920-950]()

### Generated File Structure

The recompilation produces multiple output files:

| File | Purpose | Generated By | Content |
|---|---|---|---|
| `ps2_recompiled_functions.h` | Function declarations | `generateFunctionHeader()` | Forward declarations for all functions with signature `void func(uint8_t* rdram, R5900Context* ctx, PS2Runtime *runtime)` |
| `ps2_recompiled_functions.cpp` | Combined implementation | `generateOutput()` (single-file mode) | All recompiled functions and stubs in one file |
| `func_name_0xADDR.cpp` | Individual implementations | `generateOutput()` (multi-file mode) | One function per file |
| `ps2_recompiled_stubs.h` | Stub declarations | `generateStubHeader()` | Forward declarations for stub and skip wrapper functions |
| `register_functions.cpp` | Function registration | `m_codeGenerator->generateFunctionRegistration()` | Calls to `registerAllFunctions()` to populate runtime dispatch table |

Single-file vs multi-file mode is controlled by `config.singleFileOutput`:
- **Single-file mode**: All functions written to `ps2_recompiled_functions.cpp`, faster compilation
- **Multi-file mode**: Each function in separate `.cpp` file, better incremental builds

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1037-1131](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1201-1238](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1150-1199]()

## Configuration System

### TOML Configuration Processing

The recompiler accepts TOML configuration files that control various aspects of the recompilation process:

```mermaid
graph LR
    A["TOML Config"] --> B[ConfigManager]
    B --> C[RecompilerConfig]
    C --> D["skipFunctions"]
    C --> E["patches"]
    C --> F["inputPath"]
    C --> G["outputPath"]
    C --> H["singleFileOutput"]
```

Configuration options directly influence the recompilation behavior, allowing selective function processing and instruction patching.

Sources: [ps2xRecomp/src/ps2_recompiler.cpp:14-28](), [ps2xRecomp/src/ps2_recompiler.cpp:240-245]()

### Function Filtering and Patching

The system supports runtime function filtering and instruction-level patching:

```mermaid
graph TB
    A["Function Processing"] --> B["shouldSkipFunction()"]
    B -->|Check| C["m_skipFunctions map"]
    C -->|Found| D["Skip Function"]
    C -->|Not Found| E["Process Function"]
    
    E --> F["Read Instruction"]
    F --> G["Check patches map"]
    G -->|Patch Found| H["Apply Patch"]
    G -->|No Patch| I["Use Original"]
    H --> J["Decode Modified"]
    I --> J
```

This flexibility allows for targeted modification of specific functions or instructions without modifying the source ELF file.

Sources: [ps2xRecomp/src/ps2_recompiler.cpp:264-267](), [ps2xRecomp/src/ps2_recompiler.cpp:240-245]()

---

# Page: PS2Recompiler Orchestrator

# PS2Recompiler Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRecomp/include/ps2recomp/ps2_recompiler.h](ps2xRecomp/include/ps2recomp/ps2_recompiler.h)
- [ps2xRecomp/src/lib/ps2_recompiler.cpp](ps2xRecomp/src/lib/ps2_recompiler.cpp)

</details>



## Purpose and Scope

The `PS2Recompiler` class is the central orchestrator of the ps2xRecomp component, coordinating all phases of static recompilation from PS2 ELF binary to generated C++ source code. This document covers the orchestrator's architecture, workflow, and coordination of subordinate components.

For details on the instruction decoding process, see [R5900 Instruction Decoding](#5.2). For code generation specifics, see [Code Generation Pipeline](#5.3). For function discovery algorithms, see [Function Discovery and Classification](#5.4).

**Sources:** [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:24-74]()

---

## Class Overview

The `PS2Recompiler` class manages the complete recompilation pipeline through three principal phases: initialization, recompilation, and output generation. It delegates specialized tasks to four subordinate components while maintaining central control over data flow and processing state.

### Component Architecture

```mermaid
graph TB
    subgraph "PS2Recompiler Orchestrator"
        Config["ConfigManager<br/>m_configManager"]
        ElfP["ElfParser<br/>m_elfParser"]
        Decoder["R5900Decoder<br/>m_decoder"]
        CodeGen["CodeGenerator<br/>m_codeGenerator"]
    end
    
    subgraph "Input Data"
        ConfigFile["config.toml<br/>Configuration File"]
        ElfFile["PS2 ELF Binary"]
        GhidraMap["Ghidra Symbol Map<br/>Optional"]
    end
    
    subgraph "Internal State"
        Functions["m_functions<br/>vector&lt;Function&gt;"]
        Symbols["m_symbols<br/>vector&lt;Symbol&gt;"]
        Sections["m_sections<br/>vector&lt;Section&gt;"]
        Relocations["m_relocations<br/>vector&lt;Relocation&gt;"]
        Decoded["m_decodedFunctions<br/>map&lt;uint32_t, vector&lt;Instruction&gt;&gt;"]
    end
    
    subgraph "Classification Tables"
        SkipFuncs["m_skipFunctions<br/>m_skipFunctionStarts"]
        StubFuncs["m_stubFunctions<br/>m_stubFunctionStarts"]
        StubBindings["m_stubHandlerBindingsByStart"]
        Renames["m_functionRenames"]
    end
    
    subgraph "Output Data"
        GenStubs["m_generatedStubs<br/>map&lt;uint32_t, string&gt;"]
        OutputFiles["Generated C++ Files"]
    end
    
    ConfigFile --> Config
    ElfFile --> ElfP
    GhidraMap -.-> ElfP
    
    Config --> Functions
    Config --> SkipFuncs
    Config --> StubFuncs
    
    ElfP --> Functions
    ElfP --> Symbols
    ElfP --> Sections
    ElfP --> Relocations
    
    Functions --> Decoder
    Decoder --> Decoded
    
    Decoded --> CodeGen
    Functions --> CodeGen
    Symbols --> CodeGen
    
    CodeGen --> GenStubs
    CodeGen --> OutputFiles
```

**Sources:** [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:44-63](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:681-686]()

---

## Three-Phase Workflow

The recompiler executes in three sequential phases, each with distinct responsibilities and outputs.

### Phase Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> Initialize
    
    state Initialize {
        [*] --> LoadConfig
        LoadConfig --> ParseELF
        ParseELF --> ExtractMetadata
        ExtractMetadata --> BuildClassificationTables
        BuildClassificationTables --> InitializeComponents
        InitializeComponents --> [*]
    }
    
    Initialize --> Recompile: initialize() returns true
    
    state Recompile {
        [*] --> DecodeAllFunctions
        DecodeAllFunctions --> ClassifyFunctions
        ClassifyFunctions --> DiscoverEntries
        DiscoverEntries --> ResliceEntries
        ResliceEntries --> [*]
    }
    
    Recompile --> GenerateOutput
    
    state GenerateOutput {
        [*] --> BuildFunctionRenames
        BuildFunctionRenames --> GenerateStubCode
        GenerateStubCode --> GenerateFunctionHeader
        GenerateFunctionHeader --> GenerateFunctionCpp
        GenerateFunctionCpp --> GenerateStubHeader
        GenerateStubHeader --> GenerateRegistration
        GenerateRegistration --> [*]
    }
    
    GenerateOutput --> [*]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:688-850](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:852-912](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:914-1148]()

---

## Phase 1: Initialization

The `initialize()` method establishes the recompiler's runtime environment by loading configuration, parsing the ELF binary, and constructing internal data structures.

### Initialization Sequence

| Step | Component | Action | Output |
|------|-----------|--------|--------|
| 1 | `ConfigManager` | Load `config.toml` | `m_config` populated |
| 2 | Classification | Parse skip/stub selectors | `m_skipFunctions`, `m_stubFunctions` populated |
| 3 | `ElfParser` | Parse ELF structure | `m_elfParser` initialized |
| 4 | `ElfParser` | Load Ghidra map (optional) | Enhanced symbol names |
| 5 | `ElfParser` | Extract functions | `m_functions` populated |
| 6 | `ElfParser` | Extract symbols | `m_symbols` populated |
| 7 | `ElfParser` | Extract sections | `m_sections` populated |
| 8 | `ElfParser` | Extract relocations | `m_relocations` populated |
| 9 | Bootstrap Analysis | Determine entry point, BSS, GP | `m_bootstrapInfo` populated |
| 10 | Component Init | Create decoder and code generator | `m_decoder`, `m_codeGenerator` ready |

### Function Selector Parsing

The initialization phase parses function selectors from the configuration, which can specify functions by name, address, or both using the syntax `name@0xADDRESS`.

```mermaid
graph LR
    Input["Function Selector String"]
    Parse["parseFunctionSelector"]
    
    Input --> Parse
    
    Parse --> NameOnly["Name Only<br/>selector.name set"]
    Parse --> AddressOnly["Address Only<br/>selector.start set"]
    Parse --> NameAndAddr["Name @ Address<br/>Both set"]
    
    NameOnly --> SkipTable["m_skipFunctions<br/>or m_stubFunctions"]
    AddressOnly --> StartTable["m_skipFunctionStarts<br/>or m_stubFunctionStarts"]
    NameAndAddr --> SkipTable
    NameAndAddr --> StartTable
    NameAndAddr --> BindingTable["m_stubHandlerBindingsByStart"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:194-236](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:699-735]()

### Bootstrap Information Extraction

During initialization, the orchestrator extracts bootstrap metadata from the ELF file to enable proper program initialization at runtime.

```mermaid
graph TB
    ElfParser["ELF Parser"]
    
    ElfParser --> Entry["Entry Point<br/>m_elfParser->getEntryPoint()"]
    ElfParser --> BSS["BSS Sections<br/>Scan m_sections for isBSS"]
    ElfParser --> GP["Global Pointer<br/>Find _gp symbol"]
    
    Entry --> Bootstrap["m_bootstrapInfo"]
    BSS --> BSSRange["bssStart, bssEnd"]
    GP --> Bootstrap
    BSSRange --> Bootstrap
    
    Bootstrap --> CodeGen["CodeGenerator<br/>setBootstrapInfo()"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:761-811](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:838-840]()

---

## Phase 2: Recompilation

The `recompile()` method processes each function through instruction decoding, categorization, and multi-pass entry point discovery.

### Recompilation Loop

The main recompilation loop processes functions in three stages: categorization, decoding, and marking.

```mermaid
flowchart TD
    Start["recompile() Entry"]
    
    Start --> IterateFunctions["For each function in m_functions"]
    
    IterateFunctions --> CheckStub{"isStubFunction()?"}
    CheckStub -->|Yes| MarkStub["function.isStub = true<br/>function.isSkipped = false<br/>Continue"]
    
    CheckStub -->|No| CheckSkip{"shouldSkipFunction()?"}
    CheckSkip -->|Yes| MarkSkip["function.isSkipped = true<br/>function.isStub = false<br/>Continue"]
    
    CheckSkip -->|No| DecodeFunc["decodeFunction(function)"]
    
    DecodeFunc -->|Success| MarkRecomp["function.isRecompiled = true"]
    DecodeFunc -->|Failure| MarkSkipDecode["function.isSkipped = true<br/>failedCount++"]
    
    MarkStub --> IterateFunctions
    MarkSkip --> IterateFunctions
    MarkRecomp --> IterateFunctions
    MarkSkipDecode --> IterateFunctions
    
    IterateFunctions --> DiscoverEntries["discoverAdditionalEntryPoints()"]
    DiscoverEntries --> Complete["Return true"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:852-912]()

### Function Decoding Process

The `decodeFunction()` method reads instructions from the ELF file, applies patches, and decodes them into `Instruction` objects.

```mermaid
flowchart TD
    Start["decodeFunction(function)"]
    
    Start --> InitVec["Create instructions vector<br/>truncated = false"]
    
    InitVec --> Loop["For address = start to end<br/>Step 4 bytes"]
    
    Loop --> ValidCheck{"isValidAddress()?"}
    ValidCheck -->|No| Truncate["truncated = true<br/>Break"]
    
    ValidCheck -->|Yes| ReadWord["rawInstruction = readWord(address)"]
    
    ReadWord --> CheckPatch{"Patch exists at<br/>m_config.patches?"}
    CheckPatch -->|Yes| ClassifyPatch["classifyPatchedInstruction()"]
    ClassifyPatch --> ShouldApply{"shouldApplyConfiguredPatch()?"}
    ShouldApply -->|Yes| ApplyPatch["Replace rawInstruction<br/>with patch value"]
    ShouldApply -->|No| UsOriginal["Use original instruction"]
    ApplyPatch --> Decode["m_decoder->decodeInstruction()"]
    UsOriginal --> Decode
    
    CheckPatch -->|No| Decode
    
    Decode --> CheckMMIO{"MMIO mapping exists<br/>at address?"}
    CheckMMIO -->|Yes| MarkMMIO["inst.isMmio = true<br/>inst.mmioAddress = mapped"]
    CheckMMIO -->|No| AddInst["Add to instructions"]
    MarkMMIO --> AddInst
    
    AddInst --> Loop
    
    Truncate --> CheckEmpty{"instructions.empty()?"}
    Loop --> CheckEmpty
    
    CheckEmpty -->|Yes| ReturnFalse["Return false"]
    CheckEmpty -->|No| AdjustEnd["If truncated:<br/>function.end = last address + 4"]
    
    AdjustEnd --> StoreDecoded["m_decodedFunctions[start] = instructions"]
    StoreDecoded --> ReturnTrue["Return true"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:1265-1345]()

### Patch Classification

Patches are classified to respect configuration flags that selectively enable/disable certain types of patches.

| Patch Class | Detection Criteria | Config Flag |
|-------------|-------------------|-------------|
| `Syscall` | `OPCODE_SPECIAL && SPECIAL_SYSCALL` | `config.patchSyscalls` |
| `Cop0` | `OPCODE_COP0` | `config.patchCop0` |
| `Cache` | `OPCODE_CACHE` | `config.patchCache` |
| `Generic` | All other instructions | Always applied |

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:80-119]()

### Entry Point Discovery

After initial decoding, the orchestrator performs multi-pass discovery to identify additional entry points within existing functions (e.g., targets of jump tables or mid-function calls).

```mermaid
flowchart TD
    Start["discoverAdditionalEntryPoints()"]
    
    Start --> CallImpl["discoverAdditionalEntryPointsImpl(<br/>m_functions,<br/>m_decodedFunctions,<br/>m_sections,<br/>decodeExternalFunction)"]
    
    CallImpl --> LoopStart["Discovery Pass Loop"]
    
    LoopStart --> ScanFunctions["Scan all recompiled functions<br/>for static jump/call targets"]
    
    ScanFunctions --> FindTargets["Extract targets from<br/>J, JAL instructions"]
    
    FindTargets --> FilterTargets["Filter: executable, aligned,<br/>not existing, not internal branch"]
    
    FilterTargets --> CheckContaining{"Target inside<br/>existing function?"}
    
    CheckContaining -->|Yes| SliceFunc["Create entry slice<br/>from containing function"]
    CheckContaining -->|No| DecodeNew["Decode new function<br/>via decodeExternalFunction"]
    
    SliceFunc --> AddEntry["Add to newEntries list"]
    DecodeNew --> AddEntry
    
    AddEntry --> CheckMore{"newEntries.empty()?"}
    CheckMore -->|No| MergeFuncs["Merge into m_functions<br/>Sort by start address"]
    MergeFuncs --> LoopStart
    
    CheckMore -->|Yes| Reslice["resliceEntryFunctionsImpl()"]
    
    Reslice --> Complete["Return stats"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:244-513](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1241-1263]()

### Entry Function Reslicing

After discovery, entry functions are resliced to ensure their boundaries are correct relative to newly discovered entry points.

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:520-678](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1257-1262]()

---

## Phase 3: Output Generation

The `generateOutput()` method produces all C++ artifacts required for compilation: function implementations, headers, stubs, and runtime registration code.

### Output Generation Workflow

```mermaid
flowchart TD
    Start["generateOutput()"]
    
    Start --> ClearRenames["m_functionRenames.clear()"]
    
    ClearRenames --> BuildNames["For each function:<br/>Generate C++ function name"]
    
    BuildNames --> SetRenames["m_codeGenerator->setRenamedFunctions()"]
    
    SetRenames --> SetBootstrap["Update bootstrap entry name<br/>m_codeGenerator->setBootstrapInfo()"]
    
    SetBootstrap --> GenStubs["Generate stub code for<br/>isStub and isSkipped functions"]
    
    GenStubs --> GenFuncHeader["generateFunctionHeader()<br/>ps2_recompiled_functions.h"]
    
    GenFuncHeader --> CheckMode{"m_config.singleFileOutput?"}
    
    CheckMode -->|Yes| SingleFile["Generate combined<br/>ps2_recompiled_functions.cpp"]
    CheckMode -->|No| MultiFile["Generate individual<br/>function .cpp files"]
    
    SingleFile --> GenReg["generateFunctionRegistration()<br/>register_functions.cpp"]
    MultiFile --> GenReg
    
    GenReg --> GenStubHeader["generateStubHeader()<br/>ps2_recompiled_stubs.h"]
    
    GenStubHeader --> Complete["Output Generation Complete"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:914-1148]()

### Function Name Sanitization

Function names from the ELF are sanitized to produce valid C++ identifiers.

| Original | Sanitization Rule | Result |
|----------|------------------|--------|
| `my-func` | Non-alphanumeric → `_` | `my_func_0xADDR` |
| `123func` | Prepend `_` if starts with digit | `_123func_0xADDR` |
| `main` | Reserved name | `ps2_main_0xADDR` |
| `__reserved` | C++ reserved identifier | `ps2___reserved_0xADDR` |
| `entry_0x12340000` | Entry function | `entry_0x12340000_0x12340100` (includes end) |

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:1431-1450](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:920-943]()

### Stub Code Generation

Stub and skip functions are wrapped in runtime dispatch code that invokes appropriate handlers.

```mermaid
graph TB
    StubGen["Stub Generation Logic"]
    
    StubGen --> CheckType{"Function Type?"}
    
    CheckType -->|isSkipped| GenTODO["TODO_NAMED wrapper<br/>ps2_stubs::TODO_NAMED(name)"]
    
    CheckType -->|isStub| CheckBinding{"Stub handler<br/>binding exists?"}
    
    CheckBinding -->|Yes| UseBinding["Use bound handler name"]
    CheckBinding -->|No| UseName["Use function.name"]
    
    UseBinding --> Resolve["Resolve handler namespace"]
    UseName --> Resolve
    
    Resolve --> IsSyscall{"resolveSyscallName()?"}
    IsSyscall -->|Found| GenSyscall["ps2_syscalls::NAME()"]
    
    IsSyscall -->|Not found| IsStub{"resolveStubName()?"}
    IsStub -->|Found| GenStub["ps2_stubs::NAME()"]
    IsStub -->|Not found| GenTODO
    
    GenTODO --> WrapPC["Wrap in PC return logic:<br/>if (ctx->pc == __entryPc)<br/>  ctx->pc = $ra"]
    GenSyscall --> WrapPC
    GenStub --> WrapPC
    
    WrapPC --> StoreStub["m_generatedStubs[start] = code"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:979-1033]()

### Generated File Outputs

| File | Purpose | Content |
|------|---------|---------|
| `ps2_recompiled_functions.h` | Function declarations | Forward declarations for all generated functions |
| `ps2_recompiled_functions.cpp` | Function implementations | Combined or individual function C++ code |
| `ps2_recompiled_stubs.h` | Stub declarations | Declarations for stub/skip wrapper functions |
| `register_functions.cpp` | Runtime registration | Code to populate function dispatch table |

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:1037-1131](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1201-1238](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1150-1199]()

---

## Key Data Structures

The orchestrator maintains several critical data structures that track recompilation state.

### Function Tracking Structures

```mermaid
graph TB
    subgraph "Source Data"
        Functions["m_functions<br/>vector&lt;Function&gt;<br/>Extracted from ELF"]
    end
    
    subgraph "Decoding State"
        Decoded["m_decodedFunctions<br/>map&lt;uint32_t, vector&lt;Instruction&gt;&gt;<br/>Address → Decoded instructions"]
    end
    
    subgraph "Classification State"
        SkipMap["m_skipFunctions<br/>map&lt;string, bool&gt;<br/>Function names to skip"]
        SkipStarts["m_skipFunctionStarts<br/>set&lt;uint32_t&gt;<br/>Function addresses to skip"]
        StubSet["m_stubFunctions<br/>set&lt;string&gt;<br/>Function names as stubs"]
        StubStarts["m_stubFunctionStarts<br/>set&lt;uint32_t&gt;<br/>Function addresses as stubs"]
        StubBindings["m_stubHandlerBindingsByStart<br/>map&lt;uint32_t, string&gt;<br/>Address → Handler name"]
    end
    
    subgraph "Output State"
        Renames["m_functionRenames<br/>map&lt;uint32_t, string&gt;<br/>Address → C++ name"]
        GenStubs["m_generatedStubs<br/>map&lt;uint32_t, string&gt;<br/>Address → Stub code"]
    end
    
    Functions --> Decoded
    Functions --> Renames
    
    SkipMap --> Functions
    SkipStarts --> Functions
    StubSet --> Functions
    StubStarts --> Functions
    
    Functions --> GenStubs
    Renames --> GenStubs
    StubBindings --> GenStubs
```

**Sources:** [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:50-63]()

### Bootstrap Information

The `BootstrapInfo` structure captures metadata required to initialize the PS2 program at runtime.

| Field | Type | Purpose |
|-------|------|---------|
| `valid` | `bool` | Whether bootstrap info was successfully extracted |
| `entry` | `uint32_t` | ELF entry point address |
| `entryName` | `string` | Generated C++ name for entry function |
| `bssStart` | `uint32_t` | Start of BSS segment |
| `bssEnd` | `uint32_t` | End of BSS segment |
| `gp` | `uint32_t` | Global pointer register initial value |

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:761-811]()

---

## Static Utility Methods

The `PS2Recompiler` class exposes two static methods for external use by tests and analyzers.

### DiscoverAdditionalEntryPoints

```cpp
static size_t DiscoverAdditionalEntryPoints(
    std::vector<Function> &functions,
    std::unordered_map<uint32_t, std::vector<Instruction>> &decodedFunctions,
    const std::vector<Section> &sections);
```

Performs entry point discovery without requiring a full `PS2Recompiler` instance. Returns the count of discovered entry points. This method is used by the test suite to validate discovery algorithms.

**Sources:** [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:35-38](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1452-1464]()

### ResliceEntryFunctions

```cpp
static size_t ResliceEntryFunctions(
    std::vector<Function> &functions,
    std::unordered_map<uint32_t, std::vector<Instruction>> &decodedFunctions);
```

Reslices entry functions to correct their boundaries. Returns the count of resliced functions.

**Sources:** [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:39-41](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1466-1471]()

### resolveStubTarget

```cpp
static StubTarget resolveStubTarget(const std::string& name);
```

Determines whether a given name resolves to a syscall handler, stub handler, or is unknown. Returns one of: `StubTarget::Syscall`, `StubTarget::Stub`, or `StubTarget::Unknown`.

**Sources:** [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:34](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1473-1484]()

---

## Integration with Subordinate Components

The orchestrator delegates specialized tasks to four key components while maintaining overall control.

### Component Responsibilities

| Component | Created In | Primary Responsibility | Key Interface |
|-----------|-----------|------------------------|---------------|
| `ConfigManager` | Constructor | Configuration loading and parsing | `loadConfig()` |
| `ElfParser` | `initialize()` | ELF file parsing and metadata extraction | `parse()`, `extractFunctions()`, `readWord()` |
| `R5900Decoder` | `initialize()` | MIPS instruction decoding | `decodeInstruction()` |
| `CodeGenerator` | `initialize()` | C++ code generation from instructions | `generateFunction()`, `generateFunctionRegistration()` |

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:681-686](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:737-819]()

### Data Flow Between Components

```mermaid
flowchart LR
    ConfigMgr["ConfigManager"]
    ElfPrs["ElfParser"]
    Decoder["R5900Decoder"]
    CodeGen["CodeGenerator"]
    
    ConfigMgr -->|"RecompilerConfig"| Orchestrator["PS2Recompiler"]
    ElfPrs -->|"Functions, Symbols,<br/>Sections, Relocations"| Orchestrator
    
    Orchestrator -->|"Address, RawInstruction"| Decoder
    Decoder -->|"Instruction"| Orchestrator
    
    Orchestrator -->|"Function, Instructions,<br/>Symbols, Relocations"| CodeGen
    CodeGen -->|"C++ Code String"| Orchestrator
    
    Orchestrator -->|"Write to<br/>Output Directory"| Files["Generated C++ Files"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:818-840](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1309](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1065-1066]()

---

## Error Handling Strategy

The orchestrator implements a fail-safe strategy where decoding failures do not halt the entire recompilation process.

### Decode Failure Handling

When `decodeFunction()` fails:
1. The failure is logged to stderr
2. The function is marked `isSkipped = true`
3. A counter `failedCount` is incremented
4. Processing continues with the next function
5. A summary is printed at completion

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:879-884](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:899-902]()

### Invalid Address Truncation

When an invalid address is encountered during decoding:
1. The error is logged with the address and function name
2. The `truncated` flag is set
3. Decoding stops at the last valid instruction
4. `function.end` is adjusted to the last decoded address
5. The partial function is still stored in `m_decodedFunctions`

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:1277-1284](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1337-1340]()

---

# Page: R5900 Instruction Decoding

# R5900 Instruction Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRecomp/include/ps2recomp/instructions.h](ps2xRecomp/include/ps2recomp/instructions.h)
- [ps2xRecomp/src/lib/r5900_decoder.cpp](ps2xRecomp/src/lib/r5900_decoder.cpp)
- [ps2xTest/src/code_generator_tests.cpp](ps2xTest/src/code_generator_tests.cpp)
- [ps2xTest/src/r5900_decoder_tests.cpp](ps2xTest/src/r5900_decoder_tests.cpp)

</details>



## Purpose and Scope

This document describes the R5900 instruction decoding system, which converts binary MIPS machine code from PS2 ELF files into structured `Instruction` objects. The decoder is a critical component of the recompilation pipeline, responsible for extracting semantic information from raw 32-bit instruction words and classifying them according to the R5900 instruction set architecture.

For information about how decoded instructions are translated into C++ code, see [Code Generation Pipeline](#5.3). For details about the overall recompilation orchestration, see [PS2Recompiler Orchestrator](#5.1).

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:1-1009]()

---

## Overview of the Decoding System

The R5900 instruction decoder consists of three primary components:

| Component | Purpose | Location |
|-----------|---------|----------|
| `R5900Decoder` | Main decoder class with instruction parsing logic | [ps2xRecomp/src/lib/r5900_decoder.cpp:8-1009]() |
| `Instruction` struct | Structured representation of decoded instruction | [ps2xRecomp/include/ps2recomp/types.h]() |
| Instruction enums | Opcode and function definitions for R5900 ISA | [ps2xRecomp/include/ps2recomp/instructions.h:1-778]() |

The decoder leverages the Rabbitizer library for initial MIPS disassembly, then applies PS2-specific decoding logic for multimedia (MMI) instructions and VU0 macro operations.

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:1-14](), [ps2xRecomp/include/ps2recomp/instructions.h:1-10]()

---

## Instruction Structure

The `Instruction` struct contains all decoded information about a single R5900 instruction. Key fields include:

### Basic Fields

| Field | Type | Description |
|-------|------|-------------|
| `address` | `uint32_t` | Virtual address of the instruction |
| `raw` | `uint32_t` | Raw 32-bit instruction word |
| `opcode` | `uint8_t` | Primary opcode (bits 31-26) |
| `rs`, `rt`, `rd` | `uint8_t` | Register operands |
| `sa` | `uint8_t` | Shift amount |
| `function` | `uint8_t` | Function field (bits 5-0) |
| `immediate` | `uint16_t` | Immediate value (unsigned) |
| `simmediate` | `uint32_t` | Immediate value (sign-extended) |
| `target` | `uint32_t` | Jump target (26-bit) |

### Classification Flags

| Flag | Purpose |
|------|---------|
| `isBranch` | Conditional branch instruction |
| `isJump` | Unconditional jump instruction |
| `isCall` | Function call (JAL, JALR, BGEZAL, etc.) |
| `isReturn` | Function return (JR $ra, ERET) |
| `hasDelaySlot` | Instruction has a branch delay slot |
| `isLoad` / `isStore` | Memory access operations |
| `isMMI` | PS2-specific MMI instruction |
| `isVU` | VU0 macro instruction |
| `isMultimedia` | Any multimedia/SIMD instruction |

### PS2-Specific Fields

| Field | Type | Description |
|-------|------|-------------|
| `mmiType` | `uint8_t` | MMI subgroup (0=MMI0, 1=MMI1, 2=MMI2, 3=MMI3) |
| `mmiFunction` | `uint8_t` | Specific MMI operation |
| `pmfhlVariation` | `uint8_t` | PMFHL instruction variant |
| `vuFunction` | `uint8_t` | VU0 macro function code |
| `vectorInfo` | struct | Vector operation metadata (field mask, Q/P usage) |

### Modification Tracking

The `modificationInfo` substruct tracks what architectural state the instruction modifies:

```
modificationInfo.modifiesGPR      // General-purpose registers
modificationInfo.modifiesFPR      // Floating-point registers
modificationInfo.modifiesVFR      // VU vector float registers
modificationInfo.modifiesVIR      // VU integer registers
modificationInfo.modifiesVIC      // VU control registers
modificationInfo.modifiesMemory   // RAM/VRAM
modificationInfo.modifiesControl  // PC, HI/LO, COP0 state
```

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:18-63]()

---

## R5900Decoder Class API

### Primary Decoding Method

```cpp
Instruction decodeInstruction(uint32_t address, uint32_t rawInstruction) const
```

This is the main entry point that:
1. Extracts basic instruction fields using macros (`OPCODE()`, `RS()`, `RT()`, etc.)
2. Initializes all flags and metadata to default values
3. Invokes Rabbitizer for initial classification
4. Applies PS2-specific decoding for MMI and VU0 instructions
5. Returns a fully-populated `Instruction` struct

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:16-174]()

### Query Methods

| Method | Returns | Purpose |
|--------|---------|---------|
| `isBranchInstruction()` | `bool` | Check if instruction is a branch |
| `isJumpInstruction()` | `bool` | Check if instruction is a jump |
| `isCallInstruction()` | `bool` | Check if instruction is a call |
| `isReturnInstruction()` | `bool` | Check if instruction is a return |
| `isMMIInstruction()` | `bool` | Check if instruction is MMI |
| `isVUInstruction()` | `bool` | Check if instruction is VU0 |
| `isStore()` / `isLoad()` | `bool` | Check memory access type |
| `hasDelaySlot()` | `bool` | Check for branch delay slot |
| `getBranchTarget()` | `uint32_t` | Compute branch target address |
| `getJumpTarget()` | `uint32_t` | Compute jump target address |

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:928-1007]()

---

## Instruction Decoding Flow

**Diagram: R5900 Instruction Decoding Pipeline**

```mermaid
flowchart TD
    Raw["Raw Instruction<br/>(uint32_t)"] --> Init["Initialize Instruction struct<br/>Extract fields via macros"]
    Init --> Rabbitizer["RabbitizerInstructionR5900_init<br/>RabbitizerInstructionR5900_processUniqueId"]
    
    Rabbitizer --> BaseFlags["Set base flags from<br/>Rabbitizer descriptor:<br/>isBranch, isJump, isCall,<br/>isReturn, hasDelaySlot,<br/>isLoad, isStore"]
    
    BaseFlags --> CheckOpcode{"Check Opcode"}
    
    CheckOpcode -->|"OPCODE_SPECIAL"| DecodeSpecial["decodeSpecial()<br/>JR, JALR, syscall, etc."]
    CheckOpcode -->|"OPCODE_REGIMM"| DecodeRegimm["decodeRegimm()<br/>BLTZ, BGEZAL, MTSAB, etc."]
    CheckOpcode -->|"OPCODE_MMI"| DecodeMMI["decodeMMI()<br/>Dispatch to MMI0/1/2/3"]
    CheckOpcode -->|"OPCODE_COP0"| DecodeCOP0["decodeCOP0()<br/>MFC0, MTC0, ERET, etc."]
    CheckOpcode -->|"OPCODE_COP1"| DecodeCOP1["decodeCOP1()<br/>FPU operations"]
    CheckOpcode -->|"OPCODE_COP2"| DecodeCOP2["decodeCOP2()<br/>VU0 macro ops"]
    CheckOpcode -->|"Other"| Other["Standard MIPS ops<br/>Already handled by Rabbitizer"]
    
    DecodeSpecial --> ModFlags["Update modification flags"]
    DecodeRegimm --> ModFlags
    DecodeMMI --> ModFlags
    DecodeCOP0 --> ModFlags
    DecodeCOP1 --> ModFlags
    DecodeCOP2 --> ModFlags
    Other --> ModFlags
    
    ModFlags --> Return["Return populated<br/>Instruction struct"]
    
    style Rabbitizer fill:#f9f9f9
    style DecodeCOP2 fill:#f9f9f9
    style DecodeMMI fill:#f9f9f9
```

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:16-174]()

---

## Instruction Field Extraction Macros

The decoder uses bitfield extraction macros defined in the instruction header:

| Macro | Bits | Description |
|-------|------|-------------|
| `OPCODE(inst)` | 31-26 | Primary opcode |
| `RS(inst)` | 25-21 | Source register |
| `RT(inst)` | 20-16 | Target register |
| `RD(inst)` | 15-11 | Destination register |
| `SA(inst)` | 10-6 | Shift amount |
| `FUNCTION(inst)` | 5-0 | Function field (R-type) |
| `IMMEDIATE(inst)` | 15-0 | Immediate value |
| `SIMMEDIATE(inst)` | 15-0 | Sign-extended immediate |
| `TARGET(inst)` | 25-0 | Jump target field |

For VU0 instructions, additional macros extract vector-specific fields:

| Macro | Bits | Description |
|-------|------|-------------|
| `VU_DEST(inst)` | 21-24 | Destination field mask (xyzw) |
| `VU_FSF(inst)` | 11-10 | Source field selector |
| `VU_FTF(inst)` | 9-8 | Target field selector |
| `VU_FD(inst)` | 15-11 | Destination VF register |
| `VU_FS(inst)` | 10-6 | Source VF register |
| `VU_FT(inst)` | 4-0 | Target VF register |

Sources: [ps2xRecomp/include/ps2recomp/instructions.h:743-775]()

---

## Integration with Rabbitizer

The decoder uses Rabbitizer, an external MIPS disassembly library, as a foundation for basic instruction classification:

**Rabbitizer Integration Steps:**

1. **Initialization**: `RabbitizerInstructionR5900_init(&rabbitizerInst, rawInstruction, address)`
2. **Classification**: `RabbitizerInstructionR5900_processUniqueId(&rabbitizerInst)` assigns a unique instruction ID
3. **Descriptor Query**: Access `rabbitizerInst.descriptor` for instruction properties
4. **Flag Extraction**: Use `RabbitizerInstrDescriptor_*` functions to query characteristics

**Information Extracted from Rabbitizer:**

| Property | Rabbitizer Function |
|----------|---------------------|
| Branch instruction | `RabbitizerInstrDescriptor_isBranch(desc)` |
| Jump instruction | `RabbitizerInstrDescriptor_isJump(desc)` |
| Function call | `RabbitizerInstruction_isFunctionCall(&inst)` |
| Return instruction | `RabbitizerInstruction_isReturn(&inst)` |
| Has delay slot | `RabbitizerInstruction_hasDelaySlot(&inst)` |
| Load operation | `RabbitizerInstrDescriptor_doesLoad(desc)` |
| Store operation | `RabbitizerInstrDescriptor_doesStore(desc)` |
| Modifies registers | `RabbitizerInstrDescriptor_modifiesRs/Rt/Rd(desc)` |

The R5900Decoder then augments this information with PS2-specific details that Rabbitizer doesn't understand (MMI, VU0 macro, exception behavior).

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:65-76](), [ps2xRecomp/src/lib/r5900_decoder.cpp:88-172]()

---

## SPECIAL Opcode Decoding

Instructions with `OPCODE_SPECIAL` use the `function` field (bits 5-0) to determine the actual operation. The `decodeSpecial()` method handles these:

**Diagram: SPECIAL Function Dispatch**

```mermaid
graph TB
    Special["OPCODE_SPECIAL<br/>(opcode=0x00)"] --> CheckFunc{"function field<br/>(bits 5-0)"}
    
    CheckFunc -->|"SPECIAL_JR<br/>(0x08)"| JR["Jump Register<br/>isJump=true<br/>isReturn=true if rs=31"]
    CheckFunc -->|"SPECIAL_JALR<br/>(0x09)"| JALR["Jump And Link Register<br/>isJump=true<br/>isCall=true<br/>modifiesGPR=true"]
    CheckFunc -->|"SPECIAL_SYSCALL<br/>(0x0C)"| Syscall["System Call<br/>modifiesControl=true"]
    CheckFunc -->|"SPECIAL_MFHI/MFLO<br/>(0x10/0x12)"| MoveFrom["Move From HI/LO<br/>modifiesGPR=true if rd!=0"]
    CheckFunc -->|"SPECIAL_MTHI/MTLO<br/>(0x11/0x13)"| MoveTo["Move To HI/LO<br/>modifiesControl=true"]
    CheckFunc -->|"SPECIAL_MULT/DIV<br/>(0x18-0x1B)"| MulDiv["Multiply/Divide<br/>modifiesControl=true<br/>writes HI/LO"]
    CheckFunc -->|"SPECIAL_ADD/SUB/AND/OR<br/>(0x20-0x27)"| ALU["ALU Operations<br/>modifiesGPR=true if rd!=0"]
    CheckFunc -->|"SPECIAL_SLL/SRL/SRA<br/>(0x00-0x07)"| Shift["Shift Operations<br/>modifiesGPR=true if rd!=0"]
    CheckFunc -->|"SPECIAL_SLT/SLTU<br/>(0x2A/0x2B)"| Compare["Set On Less Than<br/>modifiesGPR=true if rd!=0"]
    CheckFunc -->|"SPECIAL_TGE/TLT/TEQ<br/>(0x30-0x36)"| Trap["Trap Instructions<br/>modifiesControl=true"]
    CheckFunc -->|"SPECIAL_MFSA<br/>(0x28)"| MFSA["Move From SA<br/>PS2-specific<br/>modifiesGPR=true if rd!=0"]
    CheckFunc -->|"SPECIAL_MTSA<br/>(0x29)"| MTSA["Move To SA<br/>PS2-specific<br/>modifiesControl=true"]
```

**Special Cases:**

- **JR $ra**: Detected as a function return when `rs == 31` (register $ra)
- **JALR with rd=0**: Treated as an indirect jump without link
- **64-bit operations**: DADD, DSUB, DSLL, DSRA, etc. handled identically to 32-bit variants
- **SYNC**: Marked as modifying control (memory barrier semantics)

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:205-344](), [ps2xRecomp/include/ps2recomp/instructions.h:87-156]()

---

## REGIMM Opcode Decoding

Instructions with `OPCODE_REGIMM` use the `rt` field (bits 20-16) as a secondary opcode. The `decodeRegimm()` method handles branch-and-link instructions and PS2-specific SA register operations:

| RT Field | Instruction | Classification |
|----------|-------------|----------------|
| `REGIMM_BLTZ` (0x00) | Branch on Less Than Zero | `isBranch=true`, `hasDelaySlot=true` |
| `REGIMM_BGEZ` (0x01) | Branch on Greater/Equal Zero | `isBranch=true`, `hasDelaySlot=true` |
| `REGIMM_BLTZAL` (0x10) | BLTZ and Link | `isBranch=true`, `isCall=true`, `modifiesGPR=true` |
| `REGIMM_BGEZAL` (0x11) | BGEZ and Link | `isBranch=true`, `isCall=true`, `modifiesGPR=true` |
| `REGIMM_MTSAB` (0x18) | Move To SA Byte (PS2) | `isMultimedia=true`, `modifiesControl=true` |
| `REGIMM_MTSAH` (0x19) | Move To SA Halfword (PS2) | `isMultimedia=true`, `modifiesControl=true` |

**Likely Variants:**

- `REGIMM_BLTZL`, `REGIMM_BGEZL`, `REGIMM_BLTZALL`, `REGIMM_BGEZALL` use the "likely" branch semantics where the delay slot is only executed if the branch is taken.

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:346-396](), [ps2xRecomp/include/ps2recomp/instructions.h:158-181]()

---

## MMI (Multimedia Instruction) Decoding

The PS2's R5900 includes a set of parallel SIMD instructions known as MMI (MultiMedia Instructions). These use `OPCODE_MMI` (0x1C) and are further categorized into four subgroups.

**Diagram: MMI Instruction Hierarchy**

```mermaid
graph TB
    MMI["OPCODE_MMI<br/>(0x1C)"] --> CheckFunc{"function field<br/>(bits 5-0)"}
    
    CheckFunc -->|"MMI_MMI0<br/>(0x08)"| MMI0["decodeMMI0()<br/>sa field selects op"]
    CheckFunc -->|"MMI_MMI1<br/>(0x28)"| MMI1["decodeMMI1()<br/>sa field selects op"]
    CheckFunc -->|"MMI_MMI2<br/>(0x09)"| MMI2["decodeMMI2()<br/>sa field selects op"]
    CheckFunc -->|"MMI_MMI3<br/>(0x29)"| MMI3["decodeMMI3()<br/>sa field selects op"]
    CheckFunc -->|"MMI_PMFHL<br/>(0x30)"| PMFHL["decodePMFHL()<br/>sa field selects variant:<br/>LW, UW, SLW, LH, SH"]
    CheckFunc -->|"MMI_MADD/MADDU<br/>(0x00/0x01)"| MulAdd["Multiply-Add to HI/LO<br/>modifiesControl=true"]
    CheckFunc -->|"MMI_PSLLH/PSRLH<br/>(0x34/0x36)"| Shift["Parallel Shift Halfword<br/>modifiesGPR=true"]
    CheckFunc -->|"Other"| OtherMMI["Other MMI operations"]
    
    MMI0 --> MMI0Ops["PADDW, PSUBW, PCGTW,<br/>PMAXW, PADDH, PSUBH,<br/>PEXTLW, PPACW, etc."]
    MMI1 --> MMI1Ops["PABSW, PCEQW, PMINW,<br/>PADDUW, PSUBUW, QFSRV, etc."]
    MMI2 --> MMI2Ops["PMADDW, PMSUBW, PINTH,<br/>PMULTW, PDIVW, PAND, PXOR, etc."]
    MMI3 --> MMI3Ops["PMADDUW, PSRAVW, PMTHI,<br/>PMTLO, PINTEH, PMULTUW, etc."]
```

### MMI Subgroup Decoding

Each MMI subgroup (MMI0/1/2/3) uses the `sa` field (bits 10-6) to specify the actual operation:

**MMI0 Operations** (Packed Arithmetic and Data Movement):
- `MMI0_PADDW`, `MMI0_PSUBW`: Parallel add/subtract word
- `MMI0_PCGTW`, `MMI0_PMAXW`: Parallel compare/max word
- `MMI0_PEXTLW`, `MMI0_PPACW`: Pack/unpack words
- All write to `rd` and set `modifiesGPR=true` (unless `rd==0`)

**MMI1 Operations** (Unsigned and Equality):
- `MMI1_PABSW`, `MMI1_PABSH`: Absolute value
- `MMI1_PCEQW`, `MMI1_PCEQH`, `MMI1_PCEQB`: Parallel equality comparison
- `MMI1_PADDUW`, `MMI1_PSUBUW`: Unsigned add/subtract
- `MMI1_QFSRV`: Quadword funnel shift right variable

**MMI2 Operations** (Multiply and Logical):
- `MMI2_PMADDW`, `MMI2_PMSUBW`: Parallel multiply-add/sub to HI/LO (sets `modifiesControl=true`)
- `MMI2_PMFHI`, `MMI2_PMFLO`: Move from HI/LO
- `MMI2_PAND`, `MMI2_PXOR`: Parallel logical operations
- `MMI2_PINTH`, `MMI2_PCPYLD`: Data interleave/copy

**MMI3 Operations** (Unsigned Multiply and Control):
- `MMI3_PMADDUW`, `MMI3_PMULTUW`: Unsigned multiply operations (sets `modifiesControl=true`)
- `MMI3_PMTHI`, `MMI3_PMTLO`: Move to HI/LO (sets `modifiesControl=true`, `modifiesGPR=false`)
- `MMI3_POR`, `MMI3_PNOR`: Parallel logical operations
- `MMI3_PCPYH`, `MMI3_PEXCH`: Data permutation

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:398-722](), [ps2xRecomp/include/ps2recomp/instructions.h:183-331]()

---

## COP0 (System Control Coprocessor) Decoding

COP0 instructions control system-level functionality like TLB, exceptions, and interrupts. The `rs` field (bits 25-21) determines the format:

| RS (Format) | Description | Examples |
|-------------|-------------|----------|
| `COP0_MF` (0x00) | Move From COP0 | MFC0: read COP0 register to GPR |
| `COP0_MT` (0x04) | Move To COP0 | MTC0: write GPR to COP0 register |
| `COP0_BC` (0x08) | Branch on COP0 | BC0F, BC0T: branch on condition |
| `COP0_CO` (0x10) | COP0 Operation | ERET, TLBWI, DI, EI |

**COP0 Registers** (accessed via MFC0/MTC0):

| Register | Name | Purpose |
|----------|------|---------|
| 12 | `COP0_REG_STATUS` | Processor status and control |
| 13 | `COP0_REG_CAUSE` | Exception cause information |
| 14 | `COP0_REG_EPC` | Exception program counter |
| 8 | `COP0_REG_BADVADDR` | Bad virtual address |
| 9 | `COP0_REG_COUNT` | Timer count |
| 30 | `COP0_REG_ERROREPC` | Error exception PC |

**Special Handling:**

- **ERET** (Exception Return): Marked as `isReturn=true`, `hasDelaySlot=false` (exception: ERET doesn't use delay slot)
- **BC0** branches: Set `isBranch=true`, `hasDelaySlot=true`

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:724-743](), [ps2xRecomp/include/ps2recomp/instructions.h:333-395]()

---

## COP1 (Floating-Point Unit) Decoding

COP1 instructions handle single-precision floating-point operations. The PS2's FPU does not support double-precision.

| RS (Format) | Description | Modification Flags |
|-------------|-------------|-------------------|
| `COP1_MF` (0x00) | Move From FPU | `modifiesGPR=true` if rt≠0 |
| `COP1_CF` (0x02) | Move From FCR | `modifiesGPR=true` if rt≠0 |
| `COP1_MT` (0x04) | Move To FPU | `modifiesFPR=true` |
| `COP1_CT` (0x06) | Move To FCR | `modifiesControl=true` (FCR31) |
| `COP1_BC` (0x08) | Branch on FPU | `isBranch=true`, `hasDelaySlot=true` |
| `COP1_S` (0x10) | Single FP Operation | `modifiesFPR=true` |
| `COP1_W` (0x14) | Word Integer Operation | `modifiesFPR=true` |

**COP1_S Function Examples:**
- `COP1_S_ADD`, `COP1_S_SUB`, `COP1_S_MUL`, `COP1_S_DIV`: Basic arithmetic
- `COP1_S_SQRT`, `COP1_S_RSQRT`: Square root operations
- `COP1_S_CVT_W`: Convert float to integer
- `COP1_S_C_EQ`, `COP1_S_C_LT`: Comparison (sets FCR31 condition bit, `modifiesControl=true`)

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:745-767](), [ps2xRecomp/include/ps2recomp/instructions.h:397-487]()

---

## COP2 (VU0 Macro Mode) Decoding

COP2 instructions provide access to the VU0 (Vector Unit 0) in macro mode. This is one of the most complex areas of R5900 decoding due to the dual-table structure of VU0 operations.

**Diagram: COP2/VU0 Instruction Decoding**

```mermaid
graph TB
    COP2["OPCODE_COP2<br/>(0x12)"] --> CheckRS{"rs field<br/>(bits 25-21)"}
    
    CheckRS -->|"COP2_QMFC2<br/>(0x01)"| QMFC2["Move Quadword From COP2<br/>modifiesGPR=true if rt!=0"]
    CheckRS -->|"COP2_CFC2<br/>(0x02)"| CFC2["Move From VU Control<br/>modifiesGPR=true if rt!=0"]
    CheckRS -->|"COP2_QMTC2<br/>(0x05)"| QMTC2["Move Quadword To COP2<br/>modifiesVFR=true"]
    CheckRS -->|"COP2_CTC2<br/>(0x06)"| CTC2["Move To VU Control<br/>modifiesControl=true"]
    CheckRS -->|"COP2_BC<br/>(0x08)"| BC2["Branch on VU Condition<br/>isBranch=true<br/>hasDelaySlot=true"]
    CheckRS -->|"COP2_CO<br/>(≥0x10)"| VUMacro["VU0 Macro Operation"]
    
    VUMacro --> ExtractFunc["Extract function field<br/>bits 5-0"]
    ExtractFunc --> CheckSpecial{"function ≥ 0x3C?"}
    
    CheckSpecial -->|"No"| Special1["Special1 Table<br/>function = bits[5:0]"]
    CheckSpecial -->|"Yes"| Special2["Special2 Table<br/>function = bits[10:6,1:0]"]
    
    Special1 --> S1Ops["VADD, VSUB, VMUL, VMAX,<br/>VMINI, VMADD, VMSUB,<br/>VIADD, VISUB, VIADDI,<br/>VIAND, VIOR, etc."]
    
    Special2 --> S2Ops["VADDA, VSUBA, VMULA,<br/>VMADDA, VMSUBA,<br/>VDIV, VSQRT, VRSQRT,<br/>VABS, VMOVE, VMR32,<br/>VLQI, VSQI, VLQD, VSQD,<br/>VMTIR, VMFIR, etc."]
    
    S1Ops --> SetFlags1["Set vectorInfo.vectorField<br/>modifiesVFR=true<br/>modifiesControl=true"]
    S2Ops --> SetFlags2["Set vectorInfo fields<br/>Check for Q/P/R usage<br/>Set modification flags"]
```

### VU0 Special1 Table

Special1 instructions use the lower 6 bits directly as the function code. These typically operate on vector float registers (VF) or vector integer registers (VI):

**Field Mapping for Special1:**
- `fd` = `sa` field (bits 10-6): destination VF register
- `fs` = `rd` field (bits 15-11): source VF register  
- `ft` = `rt` field (bits 20-16): target VF register
- Destination mask = bits 24-21 (xyzw field selection)

**Operation Categories:**
- **Vector arithmetic**: `VADD`, `VSUB`, `VMUL`, `VMAX`, `VMINI` (3-operand VF register ops)
- **Broadcast variants**: `VADDx/y/z/w`, `VSUBx/y/z/w`, etc. (broadcast one component)
- **Q/i variants**: `VADDq`, `VMULq`, `VADDi`, `VMULi` (use Q or I special registers)
- **Multiply-add**: `VMADD`, `VMSUB`, `VMADDq`, `VMSUBi`
- **Integer ops**: `VIADD`, `VISUB`, `VIADDI`, `VIAND`, `VIOR` (use VI registers, set `modifiesVIR=true`)

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:809-896](), [ps2xRecomp/include/ps2recomp/instructions.h:510-568]()

### VU0 Special2 Table

Special2 instructions have `function >= 0x3C`, and the actual operation is encoded in bits [10:6,1:0]. These include accumulator operations and special VU state management:

**Field Mapping for Special2:**
- `fd` or `ft` = `rt` field: destination (varies by instruction)
- `fs` = `rd` field: source VF register
- For memory ops: `rd` field = VI base register

**Operation Categories:**
- **Accumulator ops**: `VADDA`, `VSUBA`, `VMULA`, `VMADDA`, `VMSUBA` (write to VU ACC, set `modifiesControl=true`)
- **Conversion**: `VITOF0/4/12/15`, `VFTOI0/4/12/15` (integer↔float with scaling)
- **Q register ops**: `VDIV`, `VSQRT`, `VRSQRT` (set `vectorInfo.usesQReg=true`)
- **Data movement**: `VABS`, `VMOVE`, `VMR32` (only set `modifiesVFR=true`, not control)
- **Memory**: `VLQI`, `VSQI`, `VLQD`, `VSQD` (load/store with VI increment/decrement)
- **VI ops**: `VMTIR` (VF→VI, set `modifiesVIC=true`), `VMFIR` (VI→VF)
- **R register**: `VRINIT`, `VRXOR`, `VRNEXT`, `VRGET` (random number generator state)
- **Clipping**: `VCLIPw` (updates clip flags, only `modifiesControl=true`)
- **No-op**: `VNOP` (sets both `modifiesVFR=false` and `modifiesControl=false`)

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:831-882](), [ps2xRecomp/include/ps2recomp/instructions.h:570-638]()

### VU0 Control Registers

CFC2/CTC2 instructions access VU0 control registers:

| Register | Name | Description |
|----------|------|-------------|
| 0 | `VU0_CR_STATUS` | VU status/control flags |
| 1 | `VU0_CR_MAC` | MAC flags register |
| 3 | `VU0_CR_R` | Random number register |
| 4 | `VU0_CR_I` | I register (broadcast immediate) |
| 5 | `VU0_CR_CLIP` | Clipping flags |
| 28 | `VU0_CR_ITOP` | Integer top register |

Sources: [ps2xRecomp/include/ps2recomp/instructions.h:673-704]()

---

## Branch and Jump Target Calculation

### Branch Target Calculation

Branch instructions encode the target as a signed 16-bit word offset in the `immediate` field:

```
target_address = (instruction_address + 4) + (sign_extend(immediate) << 2)
```

The decoder's `getBranchTarget()` method implements this:

```cpp
int32_t offset = inst.simmediate << 2;
return inst.address + 4 + offset;
```

This correctly handles:
- **Forward branches**: Positive offsets
- **Backward branches**: Negative offsets (sign-extended from 16 bits)
- **PC-relative addressing**: Offset is relative to the delay slot (address + 4)

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:973-982]()

### Jump Target Calculation

**J/JAL Instructions** (absolute jumps):

```
target_address = (PC+4)[31:28] || target[25:0] << 2
```

The upper 4 bits come from the delay slot PC, and the lower 28 bits come from the instruction encoding:

```cpp
uint32_t pc_upper = (inst.address + 4) & 0xF0000000;
return pc_upper | (inst.target << 2);
```

**JR/JALR Instructions** (register-indirect jumps):

These cannot be determined statically, so `getJumpTarget()` returns `0` to indicate a dynamic target.

Sources: [ps2xRecomp/src/lib/r5900_decoder.cpp:984-1007]()

---

## Usage Example

The decoder is typically used in the recompilation pipeline as follows:

```cpp
R5900Decoder decoder;

// Decode a single instruction
uint32_t address = 0x00100000;
uint32_t rawInstruction = 0x0C000000; // JAL example
Instruction inst = decoder.decodeInstruction(address, rawInstruction);

// Query instruction properties
if (inst.isCall) {
    uint32_t target = decoder.getJumpTarget(inst);
    // Process function call...
}

if (inst.hasDelaySlot) {
    // Fetch and process delay slot instruction...
}

if (inst.modificationInfo.modifiesGPR) {
    // Track GPR modifications...
}
```

In practice, the `PS2Recompiler` class uses the decoder to process entire functions, building a map of decoded instructions indexed by address. See [PS2Recompiler Orchestrator](#5.1) for details on this integration.

Sources: [ps2xTest/src/r5900_decoder_tests.cpp:10-194]()

---

## Testing and Validation

The decoder includes comprehensive unit tests covering:

| Test Category | Coverage |
|---------------|----------|
| Basic decoding | JAL, J, JR, JALR, branches (BEQ, BNE, BGTZ, etc.) |
| Target calculation | Forward/backward branches, J/JAL upper bits, dynamic targets |
| Load/Store detection | LW, SW, LQ, SQ, LL, SC flags |
| Return detection | JR $ra, ERET special handling |
| MMI instructions | MMI0/1/2/3 subgroups, PMFHL variants |
| COP2/VU0 | Special1/Special2 tables, vector field masks, Q register usage |
| Control flow | Branch-and-link, likely branches, delay slots |
| Modification tracking | GPR, FPR, VFR, control register changes |

Tests validate both flag setting and target address computation to ensure the decoder correctly interprets all R5900 instruction formats.

Sources: [ps2xTest/src/r5900_decoder_tests.cpp:1-196](), [ps2xTest/src/code_generator_tests.cpp:13-100]()

---

# Page: Code Generation Pipeline

# Code Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRecomp/include/ps2recomp/code_generator.h](ps2xRecomp/include/ps2recomp/code_generator.h)
- [ps2xRecomp/src/lib/code_generator.cpp](ps2xRecomp/src/lib/code_generator.cpp)

</details>



## Purpose and Scope

The Code Generation Pipeline is the component within **ps2xRecomp** that transforms decoded R5900 instructions into executable C++ source code. It translates MIPS machine code semantics into host-compatible C++ statements, manages control flow structures (branches, jumps, delay slots), and generates function dispatch infrastructure. This pipeline produces the C++ files that will be compiled alongside **ps2xRuntime** to create the final recompiled executable.

For information about the instruction decoding process that precedes code generation, see [R5900 Instruction Decoding](#5.2). For details on how functions are discovered and classified before generation, see [Function Discovery and Classification](#5.4).

## CodeGenerator Class Overview

The `CodeGenerator` class orchestrates the entire code generation process. It maintains symbol tables, manages function name resolution, and provides specialized translation methods for each R5900 instruction category.

```mermaid
graph TB
    subgraph "CodeGenerator State"
        SymbolMap["m_symbols<br/>(address → Symbol)"]
        RenamedFuncs["m_renamedFunctions<br/>(address → name)"]
        RelocationNames["m_relocationCallNames<br/>(address → stub name)"]
        BootstrapInfo["m_bootstrapInfo<br/>(entry, bss, gp)"]
    end
    
    subgraph "Public Interface"
        GenerateFunc["generateFunction()"]
        GenerateFuncReg["generateFunctionRegistration()"]
        HandleBranch["handleBranchDelaySlots()"]
        CollectTargets["collectInternalBranchTargets()"]
    end
    
    subgraph "Translation Layer"
        TranslateInst["translateInstruction()"]
        TranslateSpecial["translateSpecialInstruction()"]
        TranslateMMI["translateMMIInstruction()"]
        TranslateFPU["translateFPUInstruction()"]
        TranslateVU["translateVUInstruction()"]
        TranslateCOP0["translateCOP0Instruction()"]
    end
    
    subgraph "Utility Methods"
        GetFuncName["getFunctionName()"]
        SanitizeName["sanitizeFunctionName()"]
        FindSymbol["findSymbolByAddress()"]
    end
    
    GenerateFunc --> CollectTargets
    GenerateFunc --> TranslateInst
    GenerateFunc --> HandleBranch
    
    TranslateInst --> TranslateSpecial
    TranslateInst --> TranslateMMI
    TranslateInst --> TranslateFPU
    TranslateInst --> TranslateVU
    TranslateInst --> TranslateCOP0
    
    HandleBranch --> TranslateInst
    
    GetFuncName --> SymbolMap
    GetFuncName --> RenamedFuncs
    SanitizeName --> GetFuncName
```

**Sources:** [ps2xRecomp/include/ps2recomp/code_generator.h:20-166](), [ps2xRecomp/src/lib/code_generator.cpp:101-122]()

### Key Members

| Member | Type | Purpose |
|--------|------|---------|
| `m_symbols` | `std::unordered_map<uint32_t, Symbol>` | Maps addresses to symbol metadata for function naming |
| `m_renamedFunctions` | `std::unordered_map<uint32_t, std::string>` | User-specified function name overrides |
| `m_relocationCallNames` | `std::unordered_map<uint32_t, std::string>` | Maps call sites to library/syscall names |
| `m_bootstrapInfo` | `BootstrapInfo` | ELF entry point, BSS region, and GP register initialization |

**Sources:** [ps2xRecomp/include/ps2recomp/code_generator.h:47-51]()

## Function Generation Pipeline

The main entry point `generateFunction()` orchestrates the complete transformation from a `Function` object and its decoded instructions to a complete C++ function definition.

```mermaid
flowchart TD
    Start["generateFunction(function, instructions, useHeaders)"] --> Headers{useHeaders?}
    Headers -->|true| EmitHeaders["Emit #include directives"]
    Headers -->|false| SkipHeaders["Skip headers"]
    EmitHeaders --> CollectTargets
    SkipHeaders --> CollectTargets
    
    CollectTargets["collectInternalBranchTargets()"] --> BuildTargetSet["Build set of internal<br/>branch/jump destinations"]
    BuildTargetSet --> EmitComment["Emit function comment<br/>with address range"]
    
    EmitComment --> SanitizeName["sanitizeFunctionName(function.name)"]
    SanitizeName --> EmitSignature["Emit function signature:<br/>void funcName(uint8_t* rdram,<br/>R5900Context* ctx,<br/>PS2Runtime* runtime)"]
    
    EmitSignature --> EmitPrologue["Emit prologue:<br/>ctx->pc = function.start"]
    
    EmitPrologue --> LoopStart{For each instruction i}
    
    LoopStart --> CheckLabel{Is inst.address<br/>in internalTargets?}
    CheckLabel -->|Yes| EmitLabel["Emit label_ADDR:"]
    CheckLabel -->|No| SkipLabel["Skip label"]
    
    EmitLabel --> EmitInstComment
    SkipLabel --> EmitInstComment
    EmitInstComment["Emit comment with<br/>address and raw bytes"]
    
    EmitInstComment --> CheckDelaySlot{inst.hasDelaySlot<br/>AND i+1 exists?}
    
    CheckDelaySlot -->|Yes| CheckDelayLabel{Is delaySlot.address<br/>in internalTargets?}
    CheckDelaySlot -->|No| SingleInst["translateInstruction(inst)"]
    
    CheckDelayLabel -->|Yes| EmitDelayLabel["Emit delay slot label"]
    CheckDelayLabel -->|No| SkipDelayLabel["Skip delay label"]
    
    EmitDelayLabel --> HandleBranch
    SkipDelayLabel --> HandleBranch
    HandleBranch["handleBranchDelaySlots(branch, delay)"] --> IncrementI["i++; // Skip delay slot"]
    
    SingleInst --> UpdatePC["Emit: ctx->pc = inst.address"]
    IncrementI --> LoopStart
    UpdatePC --> EmitInst["Emit translated instruction"]
    
    EmitInst --> LoopStart
    
    LoopStart -->|Done| EmitEpilogue["Emit closing brace"]
    EmitEpilogue --> Return["Return generated string"]
```

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:631-719]()

### Generated Function Signature

Every recompiled function has the same signature to enable uniform dispatch:

```cpp
void functionName(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime)
```

- `rdram`: Pointer to the emulated 32MB PS2 main memory
- `ctx`: CPU state including GPRs, COP0/1/2 registers, PC, HI/LO
- `runtime`: Runtime services for syscalls, function lookup, MMIO handlers

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:660]()

## Instruction Translation Architecture

The `translateInstruction()` method dispatches to specialized translators based on instruction opcode. Each translator returns a C++ statement string that implements the instruction's semantics.

```mermaid
graph TB
    TranslateInst["translateInstruction(inst)"]
    
    TranslateInst --> CheckMMI{inst.isMMI?}
    CheckMMI -->|Yes| TranslateMMI["translateMMIInstruction()"]
    CheckMMI -->|No| SwitchOpcode["Switch on inst.opcode"]
    
    SwitchOpcode --> OpcodeSpecial["OPCODE_SPECIAL"]
    SwitchOpcode --> OpcodeRegimm["OPCODE_REGIMM"]
    SwitchOpcode --> OpcodeCOP0["OPCODE_COP0"]
    SwitchOpcode --> OpcodeCOP1["OPCODE_COP1"]
    SwitchOpcode --> OpcodeCOP2["OPCODE_COP2"]
    SwitchOpcode --> OpcodeImmediate["Immediate opcodes<br/>(ADDI, LW, SW, etc.)"]
    
    OpcodeSpecial --> TranslateSpecial["translateSpecialInstruction()"]
    OpcodeRegimm --> TranslateRegimm["translateRegimmInstruction()"]
    OpcodeCOP0 --> TranslateCOP0["translateCOP0Instruction()"]
    OpcodeCOP1 --> TranslateFPU["translateFPUInstruction()"]
    OpcodeCOP2 --> TranslateVU["translateVUInstruction()"]
    
    TranslateSpecial --> SpecialFuncs["SPECIAL_SLL, SPECIAL_ADD,<br/>SPECIAL_JR, SPECIAL_MULT, etc."]
    TranslateFPU --> FPUFuncs["COP1_S_ADD, COP1_S_DIV,<br/>COP1_S_C_EQ, etc."]
    TranslateVU --> VUFuncs["VU0_S1_VADD, VU0_S2_VADDA,<br/>QMFC2, CTC2, etc."]
    TranslateMMI --> MMISubFuncs["MMI0, MMI1, MMI2, MMI3,<br/>PMFHL, PMTHL"]
    
    MMISubFuncs --> MMI0["translateMMI0Instruction()"]
    MMISubFuncs --> MMI1["translateMMI1Instruction()"]
    MMISubFuncs --> MMI2["translateMMI2Instruction()"]
    MMISubFuncs --> MMI3["translateMMI3Instruction()"]
    
    SpecialFuncs --> ReturnCpp["Return C++ statement string"]
    FPUFuncs --> ReturnCpp
    VUFuncs --> ReturnCpp
    MMI0 --> ReturnCpp
    MMI1 --> ReturnCpp
    MMI2 --> ReturnCpp
    MMI3 --> ReturnCpp
    OpcodeImmediate --> ReturnCpp
```

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:721-926]()

### Translation Examples

| Instruction | Generated C++ |
|-------------|---------------|
| `ADDU $t0, $t1, $t2` | `SET_GPR_U32(ctx, 8, ADD32(GPR_U32(ctx, 9), GPR_U32(ctx, 10)));` |
| `LW $t0, 4($sp)` | `SET_GPR_U32(ctx, 8, READ32(ADD32(GPR_U32(ctx, 29), 4)));` |
| `SW $t0, 8($sp)` | `WRITE32(ADD32(GPR_U32(ctx, 29), 8), GPR_U32(ctx, 8));` |
| `MULT $t0, $t1` | `{ int64_t result = (int64_t)GPR_S32(ctx, 8) * (int64_t)GPR_S32(ctx, 9); ctx->lo = (uint32_t)result; ctx->hi = (uint32_t)(result >> 32); }` |

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:1000](), [ps2xRecomp/src/lib/code_generator.cpp:789](), [ps2xRecomp/src/lib/code_generator.cpp:800](), [ps2xRecomp/src/lib/code_generator.cpp:967]()

### MMIO Detection

Memory accesses are marked with `inst.isMmio` during decoding if they target hardware registers. The code generator routes these through runtime MMIO handlers instead of direct memory access:

```cpp
// Regular memory access
READ32(addr)  // Direct RDRAM access

// MMIO access (inst.isMmio == true)
runtime->Load32(rdram, ctx, addr)  // Dispatches to MMIO handler
```

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:728-744]()

## Branch and Delay Slot Handling

The R5900 architecture features branch delay slots: the instruction immediately following a branch always executes before the branch takes effect. `handleBranchDelaySlots()` implements this complex behavior while generating optimal C++ control flow.

```mermaid
flowchart TD
    Start["handleBranchDelaySlots(branchInst, delaySlot)"] --> CheckValid{Is delay slot valid?<br/>Not a NOP?}
    
    CheckValid -->|Yes| TranslateDelay["translateInstruction(delaySlot)"]
    CheckValid -->|No| SkipDelay["delaySlotCode = empty"]
    
    TranslateDelay --> StoreDelay["Store delaySlotCode string"]
    SkipDelay --> StoreDelay
    
    StoreDelay --> CheckDelayTarget{Is delaySlot.address<br/>an internal target?}
    
    CheckDelayTarget -->|Yes| EmitDelayIfCheck["Emit: if (ctx->pc == delaySlot.address)<br/>execute delay, update PC, goto fallthrough"]
    CheckDelayTarget -->|No| SkipDelayIf["Skip delay slot if-check"]
    
    EmitDelayIfCheck --> SetBranchPC
    SkipDelayIf --> SetBranchPC
    
    SetBranchPC["Emit: ctx->pc = branchInst.address"]
    
    SetBranchPC --> BranchType{Branch instruction type}
    
    BranchType -->|J/JAL| HandleStaticJump["Handle static jump"]
    BranchType -->|JR/JALR| HandleRegisterJump["Handle register jump"]
    BranchType -->|Conditional| HandleConditionalBranch["Handle conditional branch"]
    
    HandleStaticJump --> CheckJAL{Is JAL?}
    CheckJAL -->|Yes| SetRA["Emit: SET_GPR_U32(ctx, 31, fallthroughPC)"]
    CheckJAL -->|No| SkipRA["Skip RA setting"]
    
    SetRA --> ExecDelay1
    SkipRA --> ExecDelay1
    ExecDelay1["Execute delay slot code"]
    
    ExecDelay1 --> CheckInternal1{Is target internal?}
    CheckInternal1 -->|Yes| EmitGoto["Emit: goto label_TARGET"]
    CheckInternal1 -->|No| CheckReloc{Is relocation call?}
    
    CheckReloc -->|Yes| EmitRelocCall["Emit syscall/stub dispatch"]
    CheckReloc -->|No| EmitLookup["Emit: runtime->lookupFunction(target)"]
    
    EmitGoto --> UpdateFallthroughPC
    EmitRelocCall --> UpdateFallthroughPC
    EmitLookup --> UpdateFallthroughPC
    
    HandleRegisterJump --> SetLink{Is JALR?}
    SetLink -->|Yes| SetRD["Emit: SET_GPR_U32(ctx, rd, fallthroughPC)"]
    SetLink -->|No| SkipLink["Skip link register"]
    
    SetRD --> ExecDelay2
    SkipLink --> ExecDelay2
    ExecDelay2["Execute delay slot code"]
    
    ExecDelay2 --> CheckInternalSwitch{Has internal targets?}
    CheckInternalSwitch -->|Yes| EmitSwitch["Emit: switch (jumpTarget)<br/>with cases for each internal target"]
    CheckInternalSwitch -->|No| SkipSwitch["Skip switch"]
    
    EmitSwitch --> CheckJR
    SkipSwitch --> CheckJR
    CheckJR{Is JR?}
    CheckJR -->|Yes| EmitReturn["Emit: return"]
    CheckJR -->|No| EmitCallLookup["Emit: runtime->lookupFunction(jumpTarget)"]
    
    HandleConditionalBranch --> BuildCondition["Build condition string from opcode"]
    BuildCondition --> CheckLikely{Is likely branch?}
    
    CheckLikely -->|Yes| EmitLikelyIf["Emit: if (condition) {<br/>  execute delay slot<br/>  goto target or return<br/>}"]
    CheckLikely -->|No| EmitNormalBranch["Emit: execute delay slot<br/>if (condition) {<br/>  goto target or return<br/>}"]
    
    EmitLikelyIf --> UpdateFallthroughPC
    EmitNormalBranch --> UpdateFallthroughPC
    EmitReturn --> UpdateFallthroughPC
    EmitCallLookup --> UpdateFallthroughPC
    
    UpdateFallthroughPC["Emit: ctx->pc = fallthroughPC"]
    UpdateFallthroughPC --> Return["Return generated code string"]
```

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:163-558]()

### Branch Categories

**Static Jumps (J, JAL)**

Fixed target addresses computed at recompile time. If the target is within the current function, emit a `goto` to its label. Otherwise, perform a function call or runtime lookup.

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:228-324]()

**Register Jumps (JR, JALR)**

Target computed at runtime from a register. For known internal targets (detected during control flow analysis), emit a `switch` statement. Otherwise, dispatch through `runtime->lookupFunction()`.

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:328-374]()

**Conditional Branches (BEQ, BNE, BGTZ, etc.)**

Evaluate condition, execute delay slot, then branch. Likely branches (`BEQL`, `BNEL`, etc.) only execute the delay slot if the condition is true.

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:378-538]()

### Delay Slot Execution Timing

The generated code carefully manages PC updates to ensure correct delay slot semantics:

1. Set `ctx->pc` to branch instruction address
2. For JAL/JALR, set link register
3. Set `ctx->pc` to delay slot address
4. Execute delay slot instruction
5. Set `ctx->pc` to branch target or fallthrough

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:224](), [ps2xRecomp/src/lib/code_generator.cpp:238]()

## Control Flow Management

### Internal Branch Target Collection

Before generating a function, `collectInternalBranchTargets()` identifies all addresses within the function that are branch/jump destinations. These receive labels in the generated C++ code.

```mermaid
flowchart TD
    Start["collectInternalBranchTargets(function, instructions)"] --> InitSets["Initialize:<br/>targets (output set)<br/>instructionAddresses (all inst addrs)<br/>hasIndirectRegisterJump (bool)"]
    
    InitSets --> ScanForIndirect["Scan all instructions"]
    ScanForIndirect --> CheckJR{Found JR/JALR<br/>with non-RA register?}
    CheckJR -->|Yes| SetIndirect["hasIndirectRegisterJump = true"]
    CheckJR -->|No| ContinueScan
    
    SetIndirect --> ScanBranches
    ContinueScan --> ScanBranches
    
    ScanBranches["For each instruction"] --> CheckBranchType{Instruction type}
    
    CheckBranchType -->|Conditional Branch| ComputeBranchTarget["target = PC + 4 + (offset << 2)"]
    CheckBranchType -->|J/JAL| ComputeJumpTarget["target = (PC+4 & 0xF0000000) | (imm << 2)"]
    CheckBranchType -->|Other| NextInst
    
    ComputeBranchTarget --> ValidateTarget{target in function range<br/>AND in instructionAddresses?}
    ComputeJumpTarget --> ValidateTarget
    
    ValidateTarget -->|Yes| AddTarget["Add target to targets set"]
    ValidateTarget -->|No| NextInst
    
    AddTarget --> CheckJALReturn{Is JAL?}
    CheckJALReturn -->|Yes| AddReturnAddr["Add returnAddr (PC+8) to targets"]
    CheckJALReturn -->|No| NextInst
    
    AddReturnAddr --> NextInst
    NextInst["Process next instruction"]
    
    NextInst --> CheckMoreInst{More instructions?}
    CheckMoreInst -->|Yes| CheckBranchType
    CheckMoreInst -->|No| CheckIndirect{hasIndirectRegisterJump?}
    
    CheckIndirect -->|Yes| AddAllInsts["Add ALL instruction addresses<br/>to targets (conservative)"]
    CheckIndirect -->|No| ReturnTargets["Return targets set"]
    
    AddAllInsts --> ReturnTargets
```

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:562-629]()

### Label Generation

Labels are emitted in lowercase hexadecimal format: `label_1234abc:`. This enables direct `goto` jumps within the function body.

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:671]()

### Conservative Analysis for Indirect Jumps

If a function contains register-indirect jumps (JR/JALR with non-return-address registers), the analyzer conservatively marks **all** instruction addresses as potential targets. This ensures correct behavior for jump tables and computed jumps.

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:617-626]()

## Function Registration Generation

`generateFunctionRegistration()` produces the `register_functions.cpp` file that populates the runtime's function dispatch table.

```mermaid
flowchart TD
    Start["generateFunctionRegistration(functions, stubs)"] --> EmitIncludes["Emit #include directives"]
    
    EmitIncludes --> EmitFuncSignature["Emit: void registerAllFunctions(PS2Runtime& runtime)"]
    
    EmitFuncSignature --> CategorizeLoop["For each function"] --> CheckCategory{Function category}
    
    CheckCategory -->|isSkipped| AddToLibrary["Add to libraryFunctions list"]
    CheckCategory -->|isStub + Syscall| AddToSyscall["Add to systemCallFunctions list"]
    CheckCategory -->|isStub + Other| AddToStub["Add to stubFunctions list"]
    CheckCategory -->|isRecompiled| AddToNormal["Add to normalFunctions list"]
    
    AddToLibrary --> NextFunc
    AddToSyscall --> NextFunc
    AddToStub --> NextFunc
    AddToNormal --> NextFunc
    
    NextFunc --> MoreFuncs{More functions?}
    MoreFuncs -->|Yes| CheckCategory
    MoreFuncs -->|No| CheckBootstrap{m_bootstrapInfo.valid?}
    
    CheckBootstrap -->|Yes| EmitEntry["Emit: runtime.registerFunction(entryAddr, entryName)"]
    CheckBootstrap -->|No| SkipEntry["Skip entry registration"]
    
    EmitEntry --> EmitNormalSection
    SkipEntry --> EmitNormalSection
    
    EmitNormalSection["Emit comment: Register recompiled functions"]
    EmitNormalSection --> LoopNormal["For each normalFunctions entry"]
    LoopNormal --> EmitNormalReg["Emit: runtime.registerFunction(addr, funcName)"]
    EmitNormalReg --> MoreNormal{More normal functions?}
    MoreNormal -->|Yes| LoopNormal
    MoreNormal -->|No| EmitStubSection
    
    EmitStubSection["Emit comment: Register stub functions"]
    EmitStubSection --> LoopStubs["For each stubFunctions entry"]
    LoopStubs --> EmitStubReg["Emit: runtime.registerFunction(addr, stubName)"]
    EmitStubReg --> MoreStubs{More stubs?}
    MoreStubs -->|Yes| LoopStubs
    MoreStubs -->|No| EmitSyscallSection
    
    EmitSyscallSection["Emit comment: Register system call stubs"]
    EmitSyscallSection --> LoopSyscalls["For each systemCallFunctions entry"]
    LoopSyscalls --> EmitSyscallReg["Emit: runtime.registerFunction(addr, syscallName)"]
    EmitSyscallReg --> MoreSyscalls{More syscalls?}
    MoreSyscalls -->|Yes| LoopSyscalls
    MoreSyscalls -->|No| EmitLibrarySection
    
    EmitLibrarySection["Emit comment: Register library stubs"]
    EmitLibrarySection --> LoopLibrary["For each libraryFunctions entry"]
    LoopLibrary --> EmitLibraryReg["Emit: runtime.registerFunction(addr, libraryName)"]
    EmitLibraryReg --> MoreLibrary{More library functions?}
    MoreLibrary -->|Yes| LoopLibrary
    MoreLibrary -->|No| EmitClosingBrace["Emit closing brace"]
    
    EmitClosingBrace --> Return["Return generated code string"]
```

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:3199-3306]()

### Function Categories

| Category | Condition | Generated Handler |
|----------|-----------|-------------------|
| ELF Entry | `m_bootstrapInfo.entry` | Directly named recompiled function |
| Recompiled | `function.isRecompiled` | User function (e.g., `func_ADDR_0x00100000`) |
| System Call Stub | `function.isStub && resolveStubTarget() == Syscall` | `ps2_syscalls::handlerName` wrapper |
| Library Stub | `function.isStub && resolveStubTarget() != Syscall` | `ps2_stubs::handlerName` wrapper |
| Skipped/TODO | `function.isSkipped` | `TODO_NAMED_handlerName` placeholder |

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:3244-3261]()

### Deduplication

The registration code tracks emitted addresses in `registeredAddresses` to avoid duplicate registrations when functions are referenced multiple times.

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:3204-3214]()

## Symbol Management and Name Sanitization

### Symbol Resolution

Function names are resolved through a priority hierarchy:

```mermaid
flowchart TD
    GetFuncName["getFunctionName(address)"] --> CheckRenamed{address in<br/>m_renamedFunctions?}
    
    CheckRenamed -->|Yes| ReturnRenamed["Return m_renamedFunctions[address]"]
    CheckRenamed -->|No| FindSymbol["findSymbolByAddress(address)"]
    
    FindSymbol --> CheckSymbol{Symbol found<br/>AND isFunction?}
    CheckSymbol -->|Yes| Sanitize["sanitizeFunctionName(symbol.name)"]
    CheckSymbol -->|No| ReturnEmpty["Return empty string"]
    
    Sanitize --> ReturnSanitized["Return sanitized name"]
```

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:124-139]()

### Name Sanitization

`sanitizeFunctionName()` ensures generated function names are valid C++ identifiers:

1. **Character Sanitization**: Replace non-alphanumeric characters (except `_`) with underscores
2. **Leading Character Fix**: Prepend `_` if the name starts with a digit
3. **C++ Keyword Collision**: Prepend `ps2_` to reserved keywords (`if`, `class`, `return`, etc.)
4. **Reserved Identifier Protection**: Prepend `ps2_` to identifiers starting with `_` or containing `__`
5. **Special Case**: Rename `main` to `ps2_main`

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:141-161](), [ps2xRecomp/src/lib/code_generator.cpp:55-85](), [ps2xRecomp/src/lib/code_generator.cpp:87-99]()

### C++ Keyword Set

The system maintains a comprehensive set of C++ keywords to avoid collisions:

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:17-29]()

## Generated Code Structure

### File Organization

The code generator produces multiple C++ files:

| File | Content | Generated By |
|------|---------|--------------|
| `ps2_recompiled_functions.h` | Function declarations | Header output from `generateFunction()` |
| `ps2_recompiled_functions.cpp` | Function implementations | Implementation output from `generateFunction()` |
| `ps2_recompiled_stubs.h` | TODO/stub function declarations | Stub infrastructure (external) |
| `register_functions.cpp` | Runtime registration logic | `generateFunctionRegistration()` |

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:640-645](), [ps2xRecomp/src/lib/code_generator.cpp:3217-3221]()

### Function Template

Each generated function follows this template:

```cpp
// Function: originalName
// Address: 0xSTART - 0xEND
void sanitizedName(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime) {
    ctx->pc = 0xSTART;
    
label_ADDR1:
    // 0xADDR1: 0xRAWINSTRUCTION
    ctx->pc = 0xADDR1;
    TRANSLATED_INSTRUCTION;
    
    // Branch with delay slot handling...
    ctx->pc = 0xBRANCH_ADDR;
    // Complex branch logic here
    
    ctx->pc = 0xFALLTHROUGH;
}
```

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:649-663]()

### Include Dependencies

Generated functions rely on these runtime macros and types:

- `ps2_runtime_macros.h`: `GPR_U32()`, `SET_GPR_U32()`, `READ32()`, `WRITE32()`, etc.
- `ps2_runtime.h`: `PS2Runtime`, `R5900Context` types
- `ps2_syscalls.h`: System call handlers
- `ps2_stubs.h`: Library stub handlers

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:640-645]()

### Control Flow Patterns

**Internal Jump (within function)**
```cpp
ctx->pc = 0xTARGET;
goto label_TARGET;
```

**External Call (to known function)**
```cpp
ctx->pc = 0xTARGET;
targetFunctionName(rdram, ctx, runtime);
if (ctx->pc == 0xTARGET) { ctx->pc = 0xRETURN_ADDR; }
if (ctx->pc != 0xRETURN_ADDR) { return; }
```

**Runtime Dispatch (unknown target)**
```cpp
auto targetFn = runtime->lookupFunction(targetAddr);
const uint32_t __entryPc = ctx->pc;
targetFn(rdram, ctx, runtime);
if (ctx->pc == __entryPc) { ctx->pc = 0xRETURN_ADDR; }
if (ctx->pc != 0xRETURN_ADDR) { return; }
```

**Sources:** [ps2xRecomp/src/lib/code_generator.cpp:246-248](), [ps2xRecomp/src/lib/code_generator.cpp:262-268](), [ps2xRecomp/src/lib/code_generator.cpp:308-320]()

---

# Page: Function Discovery and Classification

# Function Discovery and Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRecomp/src/lib/ps2_recompiler.cpp](ps2xRecomp/src/lib/ps2_recompiler.cpp)
- [ps2xTest/CMakeLists.txt](ps2xTest/CMakeLists.txt)
- [ps2xTest/src/main.cpp](ps2xTest/src/main.cpp)
- [ps2xTest/src/ps2_recompiler_tests.cpp](ps2xTest/src/ps2_recompiler_tests.cpp)

</details>



## Purpose and Scope

This document describes the function discovery and classification system in ps2xRecomp, which determines how each function in a PS2 ELF binary should be handled during recompilation. The system performs three main tasks:

1. **Classification**: Categorizing functions as stubs, skips, or regular recompiled functions based on configuration
2. **Discovery**: Finding additional entry points within functions (e.g., jump table targets, mid-function branches)
3. **Reslicing**: Adjusting function boundaries after discovery to avoid overlaps

For information about how classified functions are translated to C++ code, see [Code Generation Pipeline](#5.3). For details on the configuration format that controls classification, see [Configuration File Format](#4.2).

## Overview

The function discovery and classification process operates as a three-phase pipeline within the `PS2Recompiler` class:

```mermaid
flowchart TD
    Input["Functions from ELF<br/>(extractFunctions)"]
    Config["Configuration<br/>(stubs, skip arrays)"]
    
    Input --> Phase1["Phase 1: Initial Classification"]
    Config --> Phase1
    
    Phase1 --> ClassifyStub{"isStubFunction()"}
    Phase1 --> ClassifySkip{"shouldSkipFunction()"}
    Phase1 --> ClassifyRecomp["Default: Recompiled"]
    
    ClassifyStub -->|Yes| StubSet["function.isStub = true"]
    ClassifySkip -->|Yes| SkipSet["function.isSkipped = true"]
    ClassifyRecomp --> RecompSet["function.isRecompiled = true"]
    
    StubSet --> Phase2
    SkipSet --> Phase2
    RecompSet --> Phase2
    
    Phase2["Phase 2: Entry Point Discovery<br/>(discoverAdditionalEntryPoints)"]
    Phase2 --> Scan["Scan J/JAL instructions"]
    Scan --> FindTargets["Find mid-function targets"]
    FindTargets --> CreateEntries["Create entry_XXXX functions"]
    
    CreateEntries --> Phase3["Phase 3: Function Reslicing<br/>(resliceEntryFunctions)"]
    Phase3 --> AdjustBoundaries["Adjust function.end values"]
    AdjustBoundaries --> SliceInstructions["Update decodedFunctions slices"]
    
    SliceInstructions --> Output["Classified Functions"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:852-912]()

## Function Classification

### Classification Categories

Functions are classified into three mutually exclusive categories, represented by boolean flags in the `Function` structure:

| Category | Flag | Purpose | Code Generation |
|----------|------|---------|----------------|
| **Stub** | `isStub = true` | Library/API functions that dispatch to runtime handlers | Wrapper calling `ps2_syscalls::` or `ps2_stubs::` namespace |
| **Skip** | `isSkipped = true` | System/hardware functions not yet implemented | Wrapper calling `ps2_stubs::TODO_NAMED()` |
| **Recompiled** | `isRecompiled = true` | Regular game code | Full C++ translation of R5900 instructions |

**Sources:** [ps2xRecomp/include/ps2recomp/types.h:30-38]()

### Classification Process

The classification occurs during the `PS2Recompiler::recompile()` method:

```mermaid
flowchart TD
    Start["For each function in m_functions"]
    Start --> CheckStub{"isStubFunction(function)"}
    
    CheckStub -->|true| SetStub["function.isStub = true<br/>function.isSkipped = false"]
    CheckStub -->|false| CheckSkip{"shouldSkipFunction(function)"}
    
    CheckSkip -->|true| SetSkip["function.isSkipped = true<br/>function.isStub = false"]
    CheckSkip -->|false| Decode["decodeFunction(function)"]
    
    Decode -->|success| SetRecomp["function.isRecompiled = true"]
    Decode -->|failure| SetSkipOnError["function.isSkipped = true"]
    
    SetStub --> Continue
    SetSkip --> Continue
    SetRecomp --> Continue
    SetSkipOnError --> Continue
    
    Continue["Continue to next function"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:860-895]()

### Function Selectors

Functions can be identified in configuration using the `FunctionSelector` format, which supports matching by name, address, or both:

| Format | Example | Meaning |
|--------|---------|---------|
| Name only | `"printf"` | Match function named `printf` at any address |
| Address only | `"0x100400"` | Match function at address `0x100400` with any name |
| Name @ Address | `"printf@0x100400"` | Match function named `printf` at specific address `0x100400` |

The parser handles both decimal and hexadecimal literals (with `0x` prefix):

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:194-236]()

### Stub Function Classification

Stub functions are identified by:

1. **Name matching**: Function name appears in `m_stubFunctions` set (from `config.stubImplementations` array)
2. **Address matching**: Function start address appears in `m_stubFunctionStarts` set

The `isStubFunction()` method checks both conditions:

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:1246-1256]()

Stub bindings can map addresses to handler names, allowing address-based selectors to specify which handler to use:

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:721-734]()

### Skip Function Classification

Skip functions are identified similarly:

1. **Name matching**: Function name appears in `m_skipFunctions` map (from `config.skipFunctions` array)
2. **Address matching**: Function start address appears in `m_skipFunctionStarts` set

The `shouldSkipFunction()` method checks both conditions:

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:1258-1268]()

## Additional Entry Point Discovery

### Motivation

PS2 binaries often contain jump tables, computed jumps, and mid-function entry points that are not captured by symbol information alone. For example:

- **Jump tables**: Switch statements compiled as indexed jumps into the middle of a function
- **Multiple entry points**: Functions with alternative entry points for specialized behavior
- **Tail calls**: Jumps to the middle of another function as an optimization

The discovery process identifies these hidden entry points and creates wrapper functions for them.

### Discovery Algorithm

The `discoverAdditionalEntryPointsImpl()` function performs iterative multi-pass discovery:

```mermaid
flowchart TD
    Start["Initialize existingStarts from functions"]
    Start --> Pass["Discovery Pass (iterates until no new entries)"]
    
    Pass --> ScanFuncs["Scan all recompiled functions"]
    ScanFuncs --> FindJumps["Find J/JAL instructions"]
    
    FindJumps --> ExtractTarget["Extract absolute target address"]
    ExtractTarget --> Validate{"Target valid?"}
    
    Validate -->|"Unaligned (target & 0x3)"| Skip1["Skip"]
    Validate -->|"Not executable"| Skip2["Skip"]
    Validate -->|"Already exists"| Skip3["Skip"]
    Validate -->|"Internal branch"| Skip4["Skip (handled as label)"]
    
    Validate -->|"Valid new target"| CreateEntry["Create PendingEntry"]
    
    CreateEntry --> FindContainer["findContainingFunction(target)"]
    FindContainer -->|"Found"| SetContainer["Set containingStart, containingEnd"]
    FindContainer -->|"Not found"| NoContainer["No container info"]
    
    SetContainer --> Collect
    NoContainer --> Collect
    
    Collect["Collect all pending entries"]
    Collect --> Sort["Sort by target address"]
    
    Sort --> ProcessPending["For each pending entry"]
    ProcessPending --> HasContainer{"Has containing function?"}
    
    HasContainer -->|"Yes"| SliceContainer["Slice from containing decoded instructions"]
    HasContainer -->|"No"| DecodeExternal["decodeExternalFunction()"]
    
    SliceContainer --> FindNextBoundary["findNextBoundaryStart(target)"]
    DecodeExternal --> FindNextBoundary
    
    FindNextBoundary --> DetermineEnd["Determine entry.end<br/>(min of containingEnd, nextBoundary)"]
    DetermineEnd --> CreateFunc["Create entry_XXXX function"]
    
    CreateFunc --> AddToFuncs["Add to functions list"]
    AddToFuncs --> UpdateExisting["Update existingStarts"]
    
    UpdateExisting --> CheckMore{"More pending entries?"}
    CheckMore -->|"Yes"| ProcessPending
    CheckMore -->|"No"| CheckPass{"New entries created?"}
    
    CheckPass -->|"Yes"| Pass
    CheckPass -->|"No"| Done["Return stats"]
    
    Skip1 --> Collect
    Skip2 --> Collect
    Skip3 --> Collect
    Skip4 --> Collect
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:244-513]()

### Static Entry Target Extraction

The discovery process only considers statically determinable targets from absolute jump instructions:

```mermaid
graph LR
    Inst["Instruction"]
    Inst --> CheckJ{"opcode == J<br/>or JAL?"}
    
    CheckJ -->|"Yes"| ExtractTarget["decodeAbsoluteJumpTarget()<br/>((address + 4) & 0xF0000000) | (target << 2)"]
    CheckJ -->|"No"| CheckJR{"function == JR<br/>or JALR?"}
    
    CheckJR -->|"Yes"| NoTarget["Return nullopt<br/>(indirect jump)"]
    CheckJR -->|"No"| NoTarget
    
    ExtractTarget --> Target["Return target address"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:272-286](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:25-28]()

### Boundary Detection and Slicing

When an entry point is discovered within a containing function, the discovery algorithm must determine where the entry function ends:

```mermaid
flowchart TD
    DiscoveredTarget["Entry target address (e.g., 0x1008)"]
    DiscoveredTarget --> FindContainer["Find containing function"]
    
    FindContainer --> ContainerFound{"Container exists?"}
    
    ContainerFound -->|"Yes"| GetContainerEnd["sliceEndAddress = container.end"]
    ContainerFound -->|"No"| GetNextBoundary1["sliceEndAddress = findNextBoundaryStart()"]
    
    GetContainerEnd --> FindNextBoundary2["nextBoundary = findNextBoundaryStart(target)"]
    FindNextBoundary2 --> CompareNext{"nextBoundary < sliceEndAddress?"}
    
    CompareNext -->|"Yes"| UseNext["sliceEndAddress = nextBoundary"]
    CompareNext -->|"No"| UseContainer["Keep sliceEndAddress = container.end"]
    
    UseNext --> SliceInstructions
    UseContainer --> SliceInstructions
    GetNextBoundary1 --> SliceInstructions
    
    SliceInstructions["Slice instructions from container<br/>or decode new range"]
    SliceInstructions --> Store["Store in decodedFunctions[target]"]
    Store --> SetEnd["Set entry.end = sliceEndAddress"]
```

The `findNextBoundaryStart()` helper uses a sorted list of all known function starts (both existing and pending) to find the next boundary:

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:406-421](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:438-493]()

### Entry Naming Convention

Discovered entry points are named using the pattern `entry_<hex_address>`:

```cpp
name << "entry_" << std::hex << target;
// Example: "entry_1008"
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:430-432]()

### Iterative Discovery

The discovery process runs in multiple passes because:

1. New entry points may reference other undiscovered entry points
2. The set of boundaries changes as entries are discovered
3. Slicing depends on the complete set of known boundaries

The loop continues until a pass discovers no new entries:

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:328-512]()

## Function Reslicing

### Purpose

After the discovery phase, entry functions may need boundary adjustments because:

1. Later discoveries reveal new boundaries between earlier entries
2. Multiple entries may overlap within the same containing function
3. Entry function ends were initially set to the containing function end

The reslicing process ensures that:
- Entry functions do not overlap
- Each entry contains only the instructions it should execute
- Decoded instruction slices match the adjusted boundaries

### Reslicing Algorithm

The `resliceEntryFunctionsImpl()` function processes all entry functions (those with names starting with `entry_`):

```mermaid
flowchart TD
    Start["Build sorted boundaryStarts list<br/>(all recompiled function starts)"]
    Start --> ForEach["For each function with isEntryFunctionName()"]
    
    ForEach --> FindContainer["findContainingFunction(entry.start)"]
    FindContainer --> GetInitialEnd{"Has container?"}
    
    GetInitialEnd -->|"Yes"| UseContainerEnd["sliceEndAddress = container.end"]
    GetInitialEnd -->|"No"| UseEntryEnd["sliceEndAddress = entry.end"]
    
    UseContainerEnd --> FindNext
    UseEntryEnd --> FindNext
    
    FindNext["nextBoundary = upper_bound(boundaryStarts, entry.start)"]
    FindNext --> CompareNext{"nextBoundary < sliceEndAddress?"}
    
    CompareNext -->|"Yes"| TrimEnd["sliceEndAddress = nextBoundary"]
    CompareNext -->|"No"| KeepEnd["Keep current sliceEndAddress"]
    
    TrimEnd --> LocateSource
    KeepEnd --> LocateSource
    
    LocateSource["Locate source instructions<br/>(from container or entry's own decoded list)"]
    LocateSource --> SliceRange["Find slice range:<br/>sliceBeginIt = find(entry.start)<br/>sliceEndIt = find(>= sliceEndAddress)"]
    
    SliceRange --> CopySlice["Copy instruction slice"]
    CopySlice --> CheckChanged{"Boundaries or slice changed?"}
    
    CheckChanged -->|"Yes"| IncrementCount["++reslicedCount"]
    CheckChanged -->|"No"| SkipCount["No change"]
    
    IncrementCount --> UpdateEntry
    SkipCount --> UpdateEntry
    
    UpdateEntry["entry.end = sliceEndAddress<br/>decodedFunctions[entry.start] = slice"]
    UpdateEntry --> NextFunc{"More entry functions?"}
    
    NextFunc -->|"Yes"| ForEach
    NextFunc -->|"No"| Return["Return reslicedCount"]
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:520-678]()

### Containing Function Lookup

The reslicing process distinguishes between entries with and without containing functions:

```mermaid
graph TD
    EntryFunc["Entry function (e.g., entry_1008)"]
    EntryFunc --> CheckAll["Check all non-entry recompiled functions"]
    
    CheckAll --> CheckBounds{"entry.start in [func.start, func.end)?"}
    CheckBounds -->|"No"| NextFunc["Try next function"]
    NextFunc --> CheckAll
    
    CheckBounds -->|"Yes"| CheckDecoded{"decodedFunctions[func.start] exists?"}
    CheckDecoded -->|"No"| NextFunc
    
    CheckDecoded -->|"Yes"| CheckAddress{"Decoded instructions contain entry.start?"}
    CheckAddress -->|"No"| NextFunc
    
    CheckAddress -->|"Yes"| FoundContainer["Found containing function"]
    FoundContainer --> CheckBest{"func.start > best.start?"}
    
    CheckBest -->|"Yes"| UpdateBest["Update best = func"]
    CheckBest -->|"No"| KeepBest["Keep current best"]
    
    UpdateBest --> CheckAll
    KeepBest --> CheckAll
```

This ensures that the most specific (innermost) containing function is selected when multiple candidates exist.

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:538-579]()

### Entry Function Identification

The helper function `isEntryFunctionName()` identifies entry functions by checking if the name starts with `"entry_"`:

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:515-518]()

## Public Interface

The `PS2Recompiler` class exposes static methods for testing and debugging:

### DiscoverAdditionalEntryPoints

```cpp
static size_t DiscoverAdditionalEntryPoints(
    std::vector<Function>& functions,
    std::unordered_map<uint32_t, std::vector<Instruction>>& decodedFunctions,
    const std::vector<Section>& sections);
```

Discovers new entry points by scanning jump targets and creates entry functions. Returns the total number of entries discovered across all passes.

**Sources:** [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:28-31]()

### ResliceEntryFunctions

```cpp
static size_t ResliceEntryFunctions(
    std::vector<Function>& functions,
    std::unordered_map<uint32_t, std::vector<Instruction>>& decodedFunctions);
```

Adjusts boundaries and instruction slices for entry functions after discovery. Returns the number of entry functions that had their boundaries modified.

**Sources:** [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:33-35]()

## Integration with Recompilation Pipeline

The discovery and reslicing process is invoked from the main recompilation workflow:

```mermaid
sequenceDiagram
    participant RC as PS2Recompiler::recompile()
    participant CF as Classification
    participant DF as Decode Functions
    participant DE as Discovery Engine
    participant RS as Reslicing
    
    RC->>CF: For each function
    CF->>CF: isStubFunction() / shouldSkipFunction()
    CF->>DF: decodeFunction() for recompiled
    DF-->>RC: m_decodedFunctions populated
    
    RC->>DE: discoverAdditionalEntryPoints()
    
    loop Multi-pass iteration
        DE->>DE: Scan J/JAL instructions
        DE->>DE: Create PendingEntry list
        DE->>DE: Process pending entries
        DE->>DE: Create entry_XXXX functions
        DE->>DE: Update m_decodedFunctions
        DE->>DE: Add to m_functions
    end
    
    DE-->>RC: Stats (discoveredCount, passCount)
    
    RC->>RS: resliceEntryFunctions() (internal)
    
    loop For each entry function
        RS->>RS: Find containing function
        RS->>RS: Determine slice end boundary
        RS->>RS: Extract instruction slice
        RS->>RS: Update function.end
        RS->>RS: Update m_decodedFunctions
    end
    
    RS-->>RC: Complete
```

**Sources:** [ps2xRecomp/src/lib/ps2_recompiler.cpp:852-912](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:897]()

## Testing

The test suite validates the discovery and reslicing algorithms:

### Test Cases

| Test Case | Validates |
|-----------|-----------|
| `"additional entries split at nearest discovered boundary"` | Entry functions are correctly bounded by later discoveries |
| `"entry reslice trims earlier entries after late discovery"` | Reslicing adjusts earlier entry ends when new entries are found |
| `"entry reslice handles entries without containing function"` | Standalone entry functions are handled correctly |
| `"non-executable section targets are ignored"` | Jumps to data sections do not create entry functions |

**Sources:** [ps2xTest/src/ps2_recompiler_tests.cpp:44-297]()

### Example: Boundary Splitting Test

The test creates a scenario where two entry points are discovered within a containing function:

```mermaid
graph TD
    Container["container<br/>0x1000 - 0x1018<br/>(6 instructions)"]
    Caller["caller<br/>0x2000 - 0x2010"]
    
    Caller -->|"JAL 0x1008"| Entry1["entry_1008<br/>Created by discovery"]
    Caller -->|"J 0x100C"| Entry2["entry_100c<br/>Created by discovery"]
    
    Container -.->|"Contains"| Entry1
    Container -.->|"Contains"| Entry2
    
    Entry1 -->|"end adjusted to"| Boundary1["0x100C"]
    Entry2 -->|"end remains"| Boundary2["0x1018"]
```

The test verifies:
- `entry_1008.end == 0x100C` (trimmed to next boundary)
- `entry_100c.end == 0x1018` (extends to container end)
- Decoded slices match the adjusted boundaries

**Sources:** [ps2xTest/src/ps2_recompiler_tests.cpp:48-121]()

---

# Page: Data Structures and Types

# Data Structures and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRecomp/include/ps2recomp/instructions.h](ps2xRecomp/include/ps2recomp/instructions.h)
- [ps2xRecomp/include/ps2recomp/ps2_recompiler.h](ps2xRecomp/include/ps2recomp/ps2_recompiler.h)

</details>



This section documents the core data structures and types used throughout the PS2Recomp static recompilation system. These data types form the foundation for representing PS2 MIPS instructions, functions, symbols, and configuration data during the recompilation process.

For information about runtime data structures used during execution, see [Runtime Core](#4.1). For details on how these structures are used in the instruction processing pipeline, see [Instruction Processing](#3.2).

## Core Instruction Representation

The `Instruction` struct serves as the primary data structure for representing decoded PS2 MIPS instructions throughout the recompilation pipeline. This comprehensive structure captures all aspects of PS2 instruction encoding and semantics.

### Instruction Structure Components

```mermaid
graph TD
    Instruction["Instruction"] --> BasicFields["Basic MIPS Fields"]
    Instruction --> TypeFlags["Instruction Type Flags"]
    Instruction --> PS2Specific["PS2-Specific Fields"]
    Instruction --> VectorInfo["Vector Operation Info"]
    Instruction --> ModInfo["Modification Info"]
    
    BasicFields --> address["address: uint32_t"]
    BasicFields --> opcode["opcode: uint32_t"]
    BasicFields --> registers["rs, rt, rd: uint32_t"]
    BasicFields --> immediate["immediate: uint32_t"]
    BasicFields --> target["target: uint32_t"]
    BasicFields --> raw["raw: uint32_t"]
    
    TypeFlags --> isBranch["isBranch: bool"]
    TypeFlags --> isJump["isJump: bool"]
    TypeFlags --> isCall["isCall: bool"]
    TypeFlags --> hasDelaySlot["hasDelaySlot: bool"]
    TypeFlags --> isStore["isStore: bool"]
    TypeFlags --> isLoad["isLoad: bool"]
    
    PS2Specific --> isMMI["isMMI: bool"]
    PS2Specific --> isVU["isVU: bool"]
    PS2Specific --> mmiType["mmiType: uint8_t"]
    PS2Specific --> vuFunction["vuFunction: uint8_t"]
    
    VectorInfo --> isVector["isVector: bool"]
    VectorInfo --> usesQReg["usesQReg: bool"]
    VectorInfo --> vectorField["vectorField: uint8_t"]
    
    ModInfo --> modifiesGPR["modifiesGPR: bool"]
    ModInfo --> modifiesFPR["modifiesFPR: bool"]
    ModInfo --> modifiesMemory["modifiesMemory: bool"]
```

The `Instruction` struct contains several categories of information:

| Field Category | Purpose | Key Fields |
|---|---|---|
| Basic MIPS Fields | Standard MIPS instruction encoding | `address`, `opcode`, `rs`, `rt`, `rd`, `immediate` |
| Type Classification | Instruction behavior classification | `isBranch`, `isJump`, `isCall`, `hasDelaySlot` |
| PS2 Extensions | PlayStation 2-specific instruction types | `isMMI`, `isVU`, `mmiType`, `vuFunction` |
| Vector Operations | Vector unit operation details | `isVector`, `usesQReg`, `vectorField` |
| Side Effects | What the instruction modifies | `modifiesGPR`, `modifiesFPR`, `modifiesMemory` |

**Sources:** [ps2xRecomp/include/ps2recomp/types.h:14-77]()

## Function and Symbol Representation

### Function Structure

The `Function` struct represents a complete function extracted from the PS2 binary, containing its instructions and call relationship information.

```mermaid
graph LR
    Function["Function"] --> name["name: string"]
    Function --> boundaries["start/end: uint32_t"]
    Function --> instructions["instructions: vector&lt;Instruction&gt;"]
    Function --> callGraph["callers/callees: vector&lt;uint32_t&gt;"]
    Function --> flags["isRecompiled/isStub: bool"]
```

**Sources:** [ps2xRecomp/include/ps2recomp/types.h:80-90]()

### Symbol Structure

The `Symbol` struct represents symbols extracted from the ELF file's symbol table, providing name-to-address mappings and classification information.

```mermaid
graph LR
    Symbol["Symbol"] --> name["name: string"]
    Symbol --> location["address/size: uint32_t"]
    Symbol --> classification["isFunction/isImported/isExported: bool"]
```

**Sources:** [ps2xRecomp/include/ps2recomp/types.h:93-101]()

## Control Flow Analysis Structures

The recompiler uses several structures to analyze and represent control flow within functions.

### Control Flow Graph Representation

```mermaid
graph TB
    CFG["CFG (unordered_map)"] --> CFGNode["CFGNode"]
    
    CFGNode --> boundaries["startAddress/endAddress"]
    CFGNode --> content["instructions: vector&lt;Instruction&gt;"]
    CFGNode --> connections["predecessors/successors: vector&lt;uint32_t&gt;"]
    CFGNode --> jumpInfo["isJumpTarget/hasJumpTable: bool"]
    CFGNode --> jumpTable["jumpTable: JumpTable"]
    
    jumpTable --> JumpTableEntry["JumpTableEntry"]
    JumpTableEntry --> index["index: uint32_t"]
    JumpTableEntry --> target["target: uint32_t"]
```

The control flow graph (`CFG`) is implemented as an unordered map from addresses to `CFGNode` structures, where each node represents a basic block of instructions with single entry and exit points.

**Sources:** [ps2xRecomp/include/ps2recomp/types.h:143-155]()

### Jump Table Analysis

Jump tables are analyzed and represented using dedicated structures to handle indirect jumps commonly found in switch statements.

```mermaid
graph LR
    JumpTable["JumpTable"] --> address["address: uint32_t"]
    JumpTable --> baseReg["baseRegister: uint32_t"]
    JumpTable --> entries["entries: vector&lt;JumpTableEntry&gt;"]
    
    entries --> JumpTableEntry["JumpTableEntry"]
    JumpTableEntry --> index["index: uint32_t"]
    JumpTableEntry --> target["target: uint32_t"]
```

**Sources:** [ps2xRecomp/include/ps2recomp/types.h:128-140]()

## Binary Format Structures

### Section Representation

The `Section` struct represents ELF sections with their memory layout and properties.

| Field | Type | Purpose |
|---|---|---|
| `name` | `std::string` | Section name from ELF |
| `address` | `uint32_t` | Virtual memory address |
| `size` | `uint32_t` | Section size in bytes |
| `offset` | `uint32_t` | File offset |
| `isCode/isData/isBSS` | `bool` | Section type classification |
| `data` | `uint8_t*` | Raw section data |

**Sources:** [ps2xRecomp/include/ps2recomp/types.h:104-115]()

### Relocation Handling

The `Relocation` struct captures ELF relocation entries needed for address resolution during recompilation.

```mermaid
graph LR
    Relocation["Relocation"] --> offset["offset: uint32_t"]
    Relocation --> info["info: uint32_t"]
    Relocation --> symbol["symbol: uint32_t"]
    Relocation --> type["type: uint32_t"]
    Relocation --> addend["addend: int32_t"]
```

**Sources:** [ps2xRecomp/include/ps2recomp/types.h:118-125]()

## Configuration Structures

### Recompiler Configuration

The `RecompilerConfig` struct contains all configuration parameters that control the recompilation process.

```mermaid
graph TB
    RecompilerConfig["RecompilerConfig"] --> paths["Input/Output Paths"]
    RecompilerConfig --> options["Compilation Options"]
    RecompilerConfig --> customizations["Function Customizations"]
    
    paths --> inputPath["inputPath: string"]
    paths --> outputPath["outputPath: string"]
    
    options --> singleFileOutput["singleFileOutput: bool"]
    
    customizations --> skipFunctions["skipFunctions: vector&lt;string&gt;"]
    customizations --> patches["patches: unordered_map&lt;uint32_t, string&gt;"]
    customizations --> stubImplementations["stubImplementations: map&lt;string, string&gt;"]
```

This configuration structure allows fine-grained control over:
- **Function Skipping**: Functions to exclude from recompilation
- **Patches**: Address-specific code patches to apply
- **Stub Implementations**: Custom implementations for stubbed functions

**Sources:** [ps2xRecomp/include/ps2recomp/types.h:166-174]()

## Data Structure Relationships

The following diagram shows how the main data structures relate to each other in the recompilation pipeline:

```mermaid
graph TB
    ELF["PS2 ELF Binary"] --> Section["Section"]
    ELF --> Symbol["Symbol"]
    ELF --> Relocation["Relocation"]
    
    Section --> Function["Function"]
    Symbol --> Function
    Function --> Instruction["Instruction"]
    
    Function --> CFGNode["CFGNode"]
    CFGNode --> Instruction
    CFGNode --> JumpTable["JumpTable"]
    JumpTable --> JumpTableEntry["JumpTableEntry"]
    
    Function --> FunctionCall["FunctionCall"]
    
    RecompilerConfig["RecompilerConfig"] --> Function
    RecompilerConfig --> patches["Address Patches"]
    RecompilerConfig --> stubs["Function Stubs"]
    
    subgraph "Analysis Phase"
        Section
        Symbol
        Relocation
    end
    
    subgraph "Function Analysis"
        Function
        Instruction
        FunctionCall
    end
    
    subgraph "Control Flow Analysis"
        CFGNode
        JumpTable
        JumpTableEntry
    end
    
    subgraph "Configuration"
        RecompilerConfig
        patches
        stubs
    end
```

This relationship diagram illustrates the data flow from binary parsing through function analysis to code generation, with configuration data influencing the entire process.

**Sources:** [ps2xRecomp/include/ps2recomp/types.h:1-178]()

---

# Page: ps2xRuntime: Execution Environment

# ps2xRuntime: Execution Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)
- [ps2xRuntime/src/lib/ps2_runtime.cpp](ps2xRuntime/src/lib/ps2_runtime.cpp)

</details>



The ps2xRuntime component provides the execution environment for running recompiled PlayStation 2 code on native x86/x64 and ARM64 platforms. This runtime system acts as the bridge between generated C++ code (produced by ps2xRecomp) and the PlayStation 2 hardware abstraction, managing CPU state, memory, system services, and hardware emulation.

## Overview

The runtime system consists of several integrated subsystems, each documented in detail in the following child pages:

- **[6.1 Runtime Core and R5900Context](#6.1)** - CPU state management and main dispatch loop
- **[6.2 Memory Management](#6.2)** - RDRAM, scratchpad, guest heap allocation
- **[6.3 System Services and Syscalls](#6.3)** - Thread management, I/O, semaphores
- **[6.4 Stub Handlers](#6.4)** - Library function stubs and unimplemented function handling
- **[6.5 ELF Loading and Function Registration](#6.5)** - Binary loading and function dispatch table
- **[6.6 Exception Handling](#6.6)** - TLB, address errors, integer overflow
- **[6.7 Graphics and Frame Rendering](#6.7)** - GS emulation and Raylib integration

This page provides an architectural overview of how these subsystems work together to enable PS2 code execution.

## Runtime System Architecture

The ps2xRuntime provides a complete PlayStation 2 hardware abstraction layer centered around the `PS2Runtime` class. This class orchestrates all execution activities by managing the CPU context (`R5900Context`), memory subsystem (`PS2Memory`), and the function dispatch table (`m_functionTable`).

**PS2Runtime Core Architecture**

```mermaid
graph TB
    subgraph Generated["Generated Code Layer"]
        GenFunc["RecompiledFunction<br/>(rdram, ctx, runtime)"]
        RegFunc["registerAllFunctions()"]
    end
    
    subgraph Runtime["PS2Runtime Class"]
        PS2RT["PS2Runtime"]
        FuncTable["m_functionTable<br/>unordered_map<uint32_t, RecompiledFunction>"]
        DispatchLoop["dispatchLoop()"]
        SysHandler["handleSyscall()<br/>handleBreak()<br/>SignalException()"]
    end
    
    subgraph State["CPU State"]
        Context["R5900Context<br/>m_cpuContext"]
        GPR["r[32]: __m128i"]
        PC["pc: uint32_t"]
        COP0["cop0_status<br/>cop0_cause<br/>cop0_epc"]
        VU0["vu0_vf[32]: __m128"]
    end
    
    subgraph Memory["Memory Subsystem"]
        PS2Mem["PS2Memory<br/>m_memory"]
        RDRAM["RDRAM: 32MB"]
        Scratch["Scratchpad: 16KB"]
        GSVRAM["GS VRAM: 4MB"]
        Heap["GuestHeapBlock[]<br/>m_guestHeapBlocks"]
    end
    
    subgraph Hardware["Hardware Emulation"]
        GS["GSRegisters"]
        VIF["VIFRegisters"]
        DMA["DMARegisters"]
    end
    
    RegFunc --> FuncTable
    GenFunc --> DispatchLoop
    DispatchLoop --> FuncTable
    DispatchLoop --> Context
    GenFunc --> Context
    GenFunc --> PS2Mem
    GenFunc --> SysHandler
    
    PS2RT --> Context
    PS2RT --> PS2Mem
    PS2RT --> FuncTable
    PS2RT --> DispatchLoop
    PS2RT --> SysHandler
    
    Context --> GPR
    Context --> PC
    Context --> COP0
    Context --> VU0
    
    PS2Mem --> RDRAM
    PS2Mem --> Scratch
    PS2Mem --> GSVRAM
    PS2Mem --> Heap
    PS2Mem --> GS
    PS2Mem --> VIF
    PS2Mem --> DMA
```

Sources: [ps2xRuntime/include/ps2_runtime.h:345-504](), [ps2xRuntime/include/ps2_runtime.h:39-160](), [ps2xRuntime/src/lib/ps2_runtime.cpp:242-273]()

## Core Components

The runtime is implemented through three primary components, each with distinct responsibilities:

### PS2Runtime Class

The `PS2Runtime` class is the central orchestrator that manages all aspects of PS2 program execution. It maintains ownership of the CPU context, memory subsystem, and function dispatch table.

**Key Member Variables:**

| Member | Type | Purpose |
|--------|------|---------|
| `m_cpuContext` | `R5900Context` | Complete CPU state including registers |
| `m_memory` | `PS2Memory` | Memory subsystem and hardware registers |
| `m_functionTable` | `unordered_map<uint32_t, RecompiledFunction>` | Function dispatch by address |
| `m_guestHeapBlocks` | `vector<GuestHeapBlock>` | Guest heap allocation tracking |
| `m_loadedModules` | `vector<LoadedModule>` | Loaded ELF module metadata |
| `m_stopRequested` | `atomic<bool>` | Execution control flag |

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `initialize()` | Initialize memory and Raylib window |
| `loadELF()` | Load PS2 ELF binary into memory |
| `registerFunction()` | Register recompiled function by address |
| `lookupFunction()` | Retrieve function pointer for execution |
| `dispatchLoop()` | Main execution loop (see [6.1](#6.1)) |
| `handleSyscall()` | System call dispatcher (see [6.3](#6.3)) |
| `Load8/16/32/64/128()` | Memory read operations with exception handling |
| `Store8/16/32/64/128()` | Memory write operations with exception handling |
| `guestMalloc/Free()` | Guest heap management (see [6.2](#6.2)) |

Sources: [ps2xRuntime/include/ps2_runtime.h:345-504](), [ps2xRuntime/src/lib/ps2_runtime.cpp:242-273]()

### R5900Context Structure

The `R5900Context` structure maintains the complete CPU state for the PlayStation 2's R5900 processor. This includes 128-bit general-purpose registers, floating-point unit state, VU0 macro mode registers, and COP0 system control registers. See [6.1 Runtime Core and R5900Context](#6.1) for detailed documentation.

**Register Categories:**

| Category | Count | Type | Purpose |
|----------|-------|------|---------|
| `r[32]` | 32 | `__m128i` | 128-bit general purpose registers |
| `f[32]` | 32 | `float` | FPU floating-point registers |
| `vu0_vf[32]` | 32 | `__m128` | VU0 vector float registers |
| `vi[16]` | 16 | `uint16_t` | VU0 vector integer registers |
| `cop0_*` | 20+ | `uint32_t` | System control and TLB registers |
| Control regs | 6 | Various | `pc`, `hi`, `lo`, `hi1`, `lo1`, `sa` |

Sources: [ps2xRuntime/include/ps2_runtime.h:39-160]()

### PS2Memory Class

The `PS2Memory` class provides the memory abstraction layer, managing RDRAM, scratchpad, hardware registers, and address translation. See [6.2 Memory Management](#6.2) for detailed documentation on memory layout, guest heap allocation, and MMIO handling.

Sources: [ps2xRuntime/include/ps2_memory.h]() (referenced but not provided in files)

## Execution Model

The runtime uses a function table-based dispatch model where each recompiled function is registered by its original PS2 address. During execution, the `dispatchLoop()` continuously fetches the program counter, looks up the corresponding recompiled function, and executes it. This model maintains the original program structure while enabling native execution speeds.

**Execution Flow**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant RT as "PS2Runtime"
    participant RegFuncs as "registerAllFunctions()"
    participant Loop as "dispatchLoop()"
    participant FTable as "m_functionTable"
    participant Func as "RecompiledFunction"
    participant CTX as "R5900Context"
    
    Main->>RT: initialize()
    Main->>RT: loadELF(elfPath)
    RT->>CTX: pc = header.entry
    
    Main->>RegFuncs: Register all functions
    loop For each function
        RegFuncs->>RT: registerFunction(addr, func)
        RT->>FTable: m_functionTable[addr] = func
    end
    
    Main->>RT: run()
    RT->>Loop: dispatchLoop(rdram, ctx)
    
    loop Until stop requested
        Loop->>CTX: Read pc
        Loop->>FTable: lookupFunction(pc)
        FTable-->>Loop: Return func pointer
        Loop->>Func: func(rdram, ctx, runtime)
        Func->>CTX: Update pc (jump/branch)
        Func->>CTX: Modify registers
        Func-->>Loop: Return
    end
    
    Loop-->>RT: Exit loop
    RT-->>Main: Execution complete
```

**Function Dispatch Mechanism**

The `lookupFunction()` method performs address-based dispatch:

```cpp
// ps2xRuntime/src/lib/ps2_runtime.cpp:582-600
RecompiledFunction lookupFunction(uint32_t address) {
    auto it = m_functionTable.find(address);
    if (it != m_functionTable.end()) {
        return it->second;
    }
    // Returns default error handler if function not found
}
```

The `dispatchLoop()` is documented in detail in [6.1 Runtime Core and R5900Context](#6.1).

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:1151-1191](), [ps2xRuntime/src/lib/ps2_runtime.cpp:572-600](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1344-1476]()

## PS2 Address Space and Memory Regions

The runtime implements the complete PS2 memory map, including RDRAM, scratchpad, hardware registers, and memory-mapped I/O. The `PS2Memory` class handles address translation and provides transparent access to all memory regions. See [6.2 Memory Management](#6.2) for complete documentation.

**PS2 Memory Map**

| Address Range | Region | Size | Purpose |
|---------------|--------|------|---------|
| `0x00000000 - 0x01FFFFFF` | RDRAM | 32 MB | Main system memory |
| `0x70000000 - 0x70003FFF` | Scratchpad | 16 KB | Fast local memory |
| `0x10000000 - 0x1000FFFF` | EE I/O | 64 KB | Timers, DMAC, INTC |
| `0x11000000 - 0x11001FFF` | VU0 Code | 8 KB | VU0 microcode memory |
| `0x11004000 - 0x11004FFF` | VU0 Data | 4 KB | VU0 data memory |
| `0x11008000 - 0x1100BFFF` | VU1 Code | 16 KB | VU1 microcode memory |
| `0x1100C000 - 0x1100FFFF` | VU1 Data | 16 KB | VU1 data memory |
| `0x12000000 - 0x12001FFF` | GS Privileged | 8 KB | Graphics Synthesizer registers |
| `0x1FC00000 - 0x1FFFFFFF` | BIOS | 4 MB | System BIOS ROM |

**Special Address Detection**

The `isSpecialAddress()` method identifies addresses requiring special handling:

```cpp
// ps2xRuntime/include/ps2_runtime.h:414-444
static inline bool isSpecialAddress(uint32_t addr) {
    // BIOS, Scratchpad, EE MMIO, GS registers, VU memory, etc.
}
```

The Graphics Synthesizer, VIF, and DMA register emulation is documented in [6.7 Graphics and Frame Rendering](#6.7).

Sources: [ps2xRuntime/include/ps2_runtime.h:414-444](), [ps2xRuntime/include/ps2_memory.h]() (definitions referenced)

## ELF Loading and Initialization

The runtime loads PS2 ELF executables using the `loadELF()` method, which parses the ELF structure, loads program segments into memory, and initializes the CPU context. This process is documented in detail in [6.5 ELF Loading and Function Registration](#6.5).

**ELF Loading Process**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant RT as "PS2Runtime"
    participant ELF as "ELF File"
    participant MEM as "PS2Memory"
    participant CTX as "R5900Context"
    
    Main->>RT: loadELF(elfPath)
    RT->>RT: configureIoPathsFromElf()
    RT->>ELF: Open and read ElfHeader
    
    alt Valid ELF
        RT->>CTX: Set pc = header.entry
        
        loop For each PT_LOAD segment
            RT->>ELF: Read ProgramHeader
            RT->>MEM: translateAddress(ph.vaddr)
            RT->>MEM: Copy segment data to RDRAM/Scratchpad
            
            alt Executable segment
                RT->>MEM: registerCodeRegion(vaddr, end)
            end
        end
        
        RT->>RT: Calculate suggested heap base
        RT->>RT: Apply game-specific overrides
        RT-->>Main: Return success
    else Invalid ELF
        RT-->>Main: Return failure
    end
```

**Program Segment Loading**

The loader handles multiple segment types and memory regions:

```cpp
// ps2xRuntime/src/lib/ps2_runtime.cpp:358-474
for (uint16_t i = 0; i < header.phnum; i++) {
    if (ph.type != PT_LOAD || ph.memsz == 0u) continue;
    
    // Translate virtual address to physical
    uint32_t physAddr = m_memory.translateAddress(ph.vaddr);
    
    // Determine destination (RDRAM or Scratchpad)
    uint8_t *dest = scratch ? m_memory.getScratchpad() 
                            : m_memory.getRDRAM();
    
    // Load file data and zero BSS
    // Register executable regions for code execution
}
```

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:290-515](), [ps2xRuntime/src/lib/ps2_runtime.cpp:358-474]()

## Integration with Generated Code

The runtime provides the execution environment for C++ code generated by the ps2xRecomp static recompiler. Generated functions follow a specific calling convention and interact with the runtime through well-defined interfaces.

**Generated Code Integration Pattern**

```mermaid
graph TB
    subgraph "Generated C++ Function"
        A["RecompiledFunction"] --> B["(uint8_t* rdram,<br/>R5900Context* ctx,<br/>PS2Runtime* runtime)"]
        B --> C["Access CPU registers<br/>via ctx->r[n]"]
        B --> D["Memory operations<br/>via rdram pointer"]
        B --> E["System calls<br/>via runtime methods"]
    end
    
    subgraph "Runtime Interface Methods"
        F["handleSyscall()"] --> G["System call dispatch"]
        H["handleBreak()"] --> I["Debug breakpoints"]
        J["SignalException()"] --> K["Exception handling"]
        L["executeVU0Microprogram()"] --> M["VU0 execution"]
    end
    
    subgraph "Helper Functions"
        N["getRegU32(ctx, reg)"] --> O["Register value extraction"]
        P["setReturnU32(ctx, val)"] --> Q["Return value setting"]
        R["getMemPtr(rdram, addr)"] --> S["Memory pointer calculation"]
    end
    
    C --> N
    C --> P
    D --> R
    E --> F
    E --> H
    E --> J
    E --> L
```

Sources: [ps2xRuntime/include/ps2_runtime.h:387](), [ps2xRuntime/include/ps2_runtime.h:201-229](), [ps2xRuntime/src/ps2_runtime.cpp:200-253]()

---

# Page: Runtime Core and R5900Context

# Runtime Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)
- [ps2xRuntime/src/lib/ps2_runtime.cpp](ps2xRuntime/src/lib/ps2_runtime.cpp)

</details>



This document covers the foundational components of the PS2Recomp execution environment, specifically the `PS2Runtime` and `R5900Context` classes that provide the core PlayStation 2 hardware emulation. This includes CPU context management, ELF binary loading, function registration, and basic exception handling.

For detailed memory management including RDRAM, scratchpad, and I/O register handling, see [Memory Management](#4.2). For system call implementations and hardware abstraction services, see [System Services](#4.3). For the mechanics of how recompiled functions are registered and dispatched, see [Function Registration and Execution](#4.4).

## Runtime Architecture Overview

The runtime core consists of three primary components that work together to execute recompiled PlayStation 2 code on the host system:

```mermaid
graph TB
    subgraph "Runtime Core Components"
        A[PS2Runtime] --> B[R5900Context]
        A --> C[PS2Memory]
        A --> D["m_functionTable<br/>(std::unordered_map)"]
    end
    
    subgraph "External Interfaces"
        E["ELF Binary"] --> A
        F["Recompiled Functions"] --> D
        G["Generated C++ Code"] --> A
    end
    
    subgraph "Execution Flow"
        H["loadELF()"] --> I["initialize()"]
        I --> J["registerFunction()"]
        J --> K["run()"]
        K --> L["lookupFunction()"]
        L --> M["RecompiledFunction"]
    end
    
    A --> H
    B --> N["CPU State Management"]
    C --> O["Memory Emulation"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

**Sources:** [ps2xRuntime/include/ps2_runtime.h:377-429](), [ps2xRuntime/src/ps2_runtime.cpp:50-276]()

## PS2Runtime Class

The `PS2Runtime` class serves as the primary orchestrator for executing recompiled PlayStation 2 code. It manages the CPU context, memory subsystem, and function dispatch table.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `m_cpuContext` | `R5900Context` | CPU state including registers and control registers |
| `m_memory` | `PS2Memory` | Memory subsystem for RDRAM, scratchpad, and I/O |
| `m_functionTable` | `std::unordered_map<uint32_t, RecompiledFunction>` | Maps addresses to recompiled function pointers |
| `m_loadedModules` | `std::vector<LoadedModule>` | Tracks loaded ELF modules |

**Sources:** [ps2xRuntime/include/ps2_runtime.h:414-428]()

### Function Registration System

The runtime uses a function pointer-based dispatch system where recompiled functions have the signature:

```cpp
using RecompiledFunction = void (*)(uint8_t *, R5900Context *, PS2Runtime *);
```

```mermaid
graph LR
    A["Address 0x80001000"] --> B["registerFunction()"]
    B --> C["m_functionTable"]
    D["lookupFunction()"] --> C
    C --> E["RecompiledFunction*"]
    E --> F["Generated C++ Function"]
    
    G["run()"] --> D
    H["Entry Point PC"] --> G
    
    style C fill:#f9f9f9
    style E fill:#f9f9f9
```

**Sources:** [ps2xRuntime/include/ps2_runtime.h:387-390](), [ps2xRuntime/src/ps2_runtime.cpp:151-172]()

## R5900Context CPU State

The `R5900Context` structure maintains the complete state of the PlayStation 2's R5900 CPU, including the Emotion Engine's 128-bit registers and various coprocessor states.

### Register Architecture

```mermaid
graph TB
    subgraph "R5900Context Structure"
        A["r[32]<br/>(__m128i)<br/>128-bit GPRs"] 
        B["pc, hi, lo, sa<br/>(uint32_t)<br/>Control Registers"]
        C["vu0_vf[32]<br/>(__m128)<br/>VU0 Vector Registers"]
        D["cop0_*<br/>(uint32_t)<br/>System Control"]
        E["f[32], fcr31<br/>(float, uint32_t)<br/>FPU Registers"]
    end
    
    subgraph "Initialization"
        F["R5900Context()"] --> G["Zero all registers"]
        G --> H["Set cop0_status = 0x400000"]
        G --> I["Set cop0_prid = 0x00002e20"]
        G --> J["Set vu0_q = 1.0f"]
    end
    
    A --> K["getRegU32()"]
    K --> L["Register Access"]
    
    style A fill:#f9f9f9
    style F fill:#f9f9f9
```

**Sources:** [ps2xRuntime/include/ps2_runtime.h:59-199]()

### Key Register Groups

| Register Group | Count | Type | Purpose |
|----------------|-------|------|---------|
| General Purpose (`r`) | 32 | `__m128i` | 128-bit main registers |
| VU0 Vector Float (`vu0_vf`) | 32 | `__m128` | Vector unit floating point |
| VU0 Vector Integer (`vi`) | 16 | `uint16_t` | Vector unit integer |
| COP0 System (`cop0_*`) | 20+ | `uint32_t` | Memory management, exceptions |
| FPU (`f`) | 32 | `float` | Floating point unit |

**Sources:** [ps2xRuntime/include/ps2_runtime.h:61-112]()

## ELF Loading Process

The runtime loads PlayStation 2 ELF executables through a structured process that parses the ELF headers and loads program segments into emulated memory.

```mermaid
flowchart TD
    A["loadELF(elfPath)"] --> B["Read ElfHeader"]
    B --> C["Validate ELF_MAGIC"]
    C --> D["Check EM_MIPS & ET_EXEC"]
    D --> E["Set m_cpuContext.pc = header.entry"]
    
    E --> F["Process Program Headers"]
    F --> G["For each PT_LOAD segment"]
    G --> H["Read segment data"]
    H --> I["translateAddress(ph.vaddr)"]
    I --> J["memcpy to RDRAM"]
    J --> K["Zero remaining memsz"]
    
    K --> L["Create LoadedModule"]
    L --> M["Add to m_loadedModules"]
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style I fill:#f9f9f9
```

**Sources:** [ps2xRuntime/src/ps2_runtime.cpp:82-149]()

### ELF Header Validation

The loader performs several validation steps:

1. **Magic Number Check**: Validates `ELF_MAGIC` (0x464C457F)
2. **Architecture Check**: Ensures `machine == EM_MIPS` (8)
3. **Type Check**: Verifies `type == ET_EXEC` (2)

**Sources:** [ps2xRuntime/src/ps2_runtime.cpp:7-11](), [ps2xRuntime/src/ps2_runtime.cpp:94-104]()

## Exception Handling

The runtime provides basic exception handling for common PlayStation 2 CPU exceptions, particularly integer overflow conditions.

### Exception Processing Flow

```mermaid
graph TD
    A["SignalException()"] --> B["Check Exception Type"]
    B --> C["EXCEPTION_INTEGER_OVERFLOW"]
    C --> D["HandleIntegerOverflow()"]
    
    D --> E["Set cop0_epc = current PC"]
    D --> F["Set cop0_cause exception code"]
    D --> G["Jump to handler at 0x80000000"]
    
    H["check_overflow flag"] --> I["Runtime overflow checking"]
    I --> A
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
```

**Sources:** [ps2xRuntime/include/ps2_runtime.h:53-56](), [ps2xRuntime/include/ps2_runtime.h:409](), [ps2xRuntime/src/ps2_runtime.cpp:174-253]()

## Execution Entry Point

The `run()` method serves as the main execution entry point, setting up the initial CPU state and transferring control to the recompiled code.

### Execution Initialization

The runtime initializes several key registers before beginning execution:

- **A0 Register (`r[4]`)**: Set to 0 (argc parameter)
- **A1 Register (`r[5]`)**: Set to 0 (argv parameter)  
- **Stack Pointer (`r[29]`)**: Set to 0x02000000 (top of RAM)
- **Program Counter**: Set from ELF entry point

**Sources:** [ps2xRuntime/src/ps2_runtime.cpp:255-276]()

## Helper Functions

The runtime core provides several utility functions for register access and memory pointer calculation:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `getRegU32(ctx, reg)` | Extract 32-bit value from 128-bit register | `uint32_t` |
| `setReturnU32(ctx, value)` | Set return value in `$v0` register | `void` |
| `getMemPtr(rdram, addr)` | Get memory pointer with address masking | `uint8_t*` |

**Sources:** [ps2xRuntime/include/ps2_runtime.h:201-229]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)
- [ps2xRuntime/src/lib/ps2_runtime.cpp](ps2xRuntime/src/lib/ps2_runtime.cpp)

</details>



This document describes the PS2 memory management system, which encompasses both the low-level `PS2Memory` class for emulating PlayStation 2 memory architecture and the high-level guest heap allocator for managing dynamic memory allocation within the emulated environment. The system provides address translation, memory region emulation, and a complete malloc/free implementation for guest code.

For information about how this memory system integrates with the overall runtime environment, see page 6.1. For details about system services that use this memory system, see page 6.3.

## System Overview

The PS2 memory management system consists of two primary layers:

1. **PS2Memory**: Low-level memory emulation providing address translation and hardware region access
2. **Guest Heap Manager**: High-level dynamic memory allocator (`guestMalloc`, `guestFree`, `guestRealloc`, `guestCalloc`)

The `PS2Runtime` class integrates both layers, with `m_memory` (PS2Memory instance) handling hardware memory access and guest heap functions managing dynamic allocations for recompiled code.

**Memory System Architecture**

```mermaid
graph TB
    subgraph RuntimeLayer["PS2Runtime Memory Interface"]
        LoadStore["Load8/16/32/64/128<br/>Store8/16/32/64/128"]
        HeapAPI["guestMalloc<br/>guestFree<br/>guestRealloc<br/>guestCalloc"]
        SpecialCheck["isSpecialAddress()"]
    end
    
    subgraph PS2MemoryLayer["PS2Memory (m_memory)"]
        Translate["translateAddress()"]
        ReadWrite["read8/16/32/64/128<br/>write8/16/32/64/128"]
        TLB["TLB Management<br/>tlbRead/Write/Probe"]
    end
    
    subgraph GuestHeap["Guest Heap Manager"]
        Blocks["m_guestHeapBlocks<br/>vector&lt;GuestHeapBlock&gt;"]
        Config["m_guestHeapBase<br/>m_guestHeapEnd<br/>m_guestHeapLimit"]
        Mutex["m_guestHeapMutex"]
    end
    
    subgraph PhysicalRegions["Physical Memory Regions"]
        RDRAM["RDRAM<br/>getRDRAM()"]
        Scratchpad["Scratchpad<br/>getScratchpad()"]
        GSVRAM["GS VRAM<br/>getGSVRAM()"]
        BIOS["BIOS ROM"]
    end
    
    LoadStore --> SpecialCheck
    LoadStore --> Translate
    HeapAPI --> Blocks
    HeapAPI --> Config
    Blocks --> RDRAM
    
    Translate --> RDRAM
    Translate --> Scratchpad
    Translate --> GSVRAM
    Translate --> BIOS
    ReadWrite --> Translate
    TLB --> Translate
```

Sources: [ps2xRuntime/include/ps2_runtime.h:24-506](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1-1477]()

## Memory Regions

The PS2 memory system emulates multiple distinct memory regions, each serving a specific hardware function.

### Core Memory Regions

| Region | Address Range | Size | Purpose |
|--------|---------------|------|---------|
| RDRAM | 0x00000000-0x01FFFFFF | 32MB | Main system RAM (accessed via `m_memory.getRDRAM()`) |
| Scratchpad | 0x70000000-0x70003FFF | 16KB | Fast local memory (accessed via `m_memory.getScratchpad()`) |
| BIOS ROM | 0x1FC00000-0x1FC3FFFF | 256KB | Boot ROM (PS2_BIOS_BASE) |
| GS VRAM | Variable | 4MB | Graphics Synthesizer video memory (accessed via `m_memory.getGSVRAM()`) |
| I/O Registers | 0x10000000-0x1000FFFF | 64KB | Hardware control registers (PS2_IO_BASE) |
| GS Privileged | 0x12000000-0x12001FFF | 8KB | GS privileged registers (PS2_GS_PRIV_REG_BASE) |
| VU Memory | 0x11000000-0x1100FFFF | Variable | VU0/VU1 micro/data memory |

### Special Address Detection

The `PS2Runtime::isSpecialAddress()` function identifies memory addresses requiring special handling beyond simple RDRAM access:

```cpp
static inline bool isSpecialAddress(uint32_t addr)
{
    // BIOS (physical + cached/uncached aliases)
    // Scratchpad (16KB)
    // EE MMIO window (Timers, DMAC, INTC, etc)
    // GS privileged regs
    // KSEG2/KSEG3 (TLB mapped)
    // VU Memory (Micro/Data) mapped into EE space
}
```

This function is used by memory access operations to route requests to appropriate handlers (PS2Memory vs direct RDRAM access).

Sources: [ps2xRuntime/include/ps2_runtime.h:414-444](), [ps2xRuntime/include/ps2_memory.h:10-37]()

## Address Translation

The `PS2Memory::translateAddress()` method converts PlayStation 2 virtual addresses to physical addresses, handling MIPS address segments and TLB mappings.

### MIPS Address Segments

| Segment | Virtual Range | Translation | Cacheability |
|---------|---------------|-------------|--------------|
| KUSEG | 0x00000000-0x7FFFFFFF | TLB mapped or direct | Varies |
| KSEG0 | 0x80000000-0x9FFFFFFF | Physical = VA & 0x1FFFFFFF | Cached |
| KSEG1 | 0xA0000000-0xBFFFFFFF | Physical = VA & 0x1FFFFFFF | Uncached |
| KSEG2 | 0xC0000000-0xFFFFFFFF | TLB mapped | Varies |

**Address Translation Flow**

```mermaid
flowchart TD
    VA["Virtual Address (vaddr)"]
    
    VA --> SCRATCHPAD{"Scratchpad Range?<br/>(0x70000000-0x70003FFF)"}
    SCRATCHPAD -->|Yes| SP_CALC["physAddr = vaddr - PS2_SCRATCHPAD_BASE"]
    
    SCRATCHPAD -->|No| KSEG0_1{"KSEG0/KSEG1?<br/>(0x80000000-0xBFFFFFFF)"}
    KSEG0_1 -->|Yes| KSEG_MASK["physAddr = vaddr & 0x1FFFFFFF"]
    
    KSEG0_1 -->|No| KSEG2{"KSEG2?<br/>(>= 0xC0000000)"}
    KSEG2 -->|Yes| TLB_LOOKUP["tlbTranslate(vaddr)"]
    TLB_LOOKUP --> TLB_RESULT{"TLB Hit?"}
    TLB_RESULT -->|Yes| TLB_PHYS["physAddr from TLB entry"]
    TLB_RESULT -->|No| EXCEPTION["throw exception<br/>(TLB miss)"]
    
    KSEG2 -->|No| KUSEG_MASK["physAddr = vaddr & 0x1FFFFFFF"]
    
    SP_CALC --> BOUNDS["Check bounds"]
    KSEG_MASK --> BOUNDS
    TLB_PHYS --> BOUNDS
    KUSEG_MASK --> BOUNDS
    BOUNDS --> RETURN["Return physAddr"]
```

The translation handles scratchpad memory specially due to its distinct address range, applies KSEG segment masks for kernel addresses, and invokes TLB translation for KSEG2/unmapped addresses.

Sources: [ps2xRuntime/include/ps2_memory.h:55-70](), [ps2xRuntime/src/lib/ps2_runtime.cpp:402-412]()

## Memory Access Operations

Memory access is performed through `PS2Runtime` methods that delegate to the `m_memory` (PS2Memory) instance, with exception handling integrated into the runtime.

### Runtime Load/Store Interface

The `PS2Runtime` class provides these memory access methods used by recompiled code:

**Load Operations**

```mermaid
graph LR
    RecompiledCode["Recompiled Function"] --> Load8["PS2Runtime::Load8()"]
    RecompiledCode --> Load16["PS2Runtime::Load16()"]
    RecompiledCode --> Load32["PS2Runtime::Load32()"]
    RecompiledCode --> Load64["PS2Runtime::Load64()"]
    RecompiledCode --> Load128["PS2Runtime::Load128()"]
    
    Load8 --> MemRead8["m_memory.read8()"]
    Load16 --> MemRead16["m_memory.read16()"]
    Load32 --> MemRead32["m_memory.read32()"]
    Load64 --> MemRead64["m_memory.read64()"]
    Load128 --> MemRead128["m_memory.read128()"]
    
    MemRead8 --> Exception{"Exception?"}
    MemRead16 --> Exception
    MemRead32 --> Exception
    MemRead64 --> Exception
    MemRead128 --> Exception
    
    Exception -->|Yes| Signal["SignalException(ctx,<br/>EXCEPTION_ADDRESS_ERROR_LOAD)"]
    Exception -->|No| Return["Return Value"]
```

**Store Operations**

```mermaid
graph LR
    RecompiledCode["Recompiled Function"] --> Store8["PS2Runtime::Store8()"]
    RecompiledCode --> Store16["PS2Runtime::Store16()"]
    RecompiledCode --> Store32["PS2Runtime::Store32()"]
    RecompiledCode --> Store64["PS2Runtime::Store64()"]
    RecompiledCode --> Store128["PS2Runtime::Store128()"]
    
    Store8 --> Trace8["ps2TraceGuestWrite()"]
    Store16 --> Trace16["ps2TraceGuestWrite()"]
    Store32 --> Trace32["ps2TraceGuestWrite()"]
    Store64 --> Trace64["ps2TraceGuestWrite()"]
    Store128 --> Trace128["ps2TraceGuestWrite()"]
    
    Trace8 --> MemWrite8["m_memory.write8()"]
    Trace16 --> MemWrite16["m_memory.write16()"]
    Trace32 --> MemWrite32["m_memory.write32()"]
    Trace64 --> MemWrite64["m_memory.write64()"]
    Trace128 --> MemWrite128["m_memory.write128()"]
    
    MemWrite8 --> Exception{"Exception?"}
    MemWrite16 --> Exception
    MemWrite32 --> Exception
    MemWrite64 --> Exception
    MemWrite128 --> Exception
    
    Exception -->|Yes| Signal["SignalException(ctx,<br/>EXCEPTION_ADDRESS_ERROR_STORE)"]
```

All load/store operations include exception handling, converting PS2Memory exceptions into PS2 CPU exceptions (EXCEPTION_ADDRESS_ERROR_LOAD/STORE) that update COP0 registers appropriately.

### Memory Access Function Signatures

| Function | Parameters | Return | Exception on Error |
|----------|------------|--------|-------------------|
| `Load8` | `rdram, ctx, vaddr` | `uint8_t` | ADDRESS_ERROR_LOAD |
| `Load16` | `rdram, ctx, vaddr` | `uint16_t` | ADDRESS_ERROR_LOAD |
| `Load32` | `rdram, ctx, vaddr` | `uint32_t` | ADDRESS_ERROR_LOAD |
| `Load64` | `rdram, ctx, vaddr` | `uint64_t` | ADDRESS_ERROR_LOAD |
| `Load128` | `rdram, ctx, vaddr` | `__m128i` | ADDRESS_ERROR_LOAD |
| `Store8` | `rdram, ctx, vaddr, value` | `void` | ADDRESS_ERROR_STORE |
| `Store16` | `rdram, ctx, vaddr, value` | `void` | ADDRESS_ERROR_STORE |
| `Store32` | `rdram, ctx, vaddr, value` | `void` | ADDRESS_ERROR_STORE |
| `Store64` | `rdram, ctx, vaddr, value` | `void` | ADDRESS_ERROR_STORE |
| `Store128` | `rdram, ctx, vaddr, value` | `void` | ADDRESS_ERROR_STORE |

Sources: [ps2xRuntime/include/ps2_runtime.h:402-412](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1193-1323]()

## Guest Heap Management

The runtime provides a complete dynamic memory allocator for guest code, enabling PS2 programs to allocate and free memory at runtime. This system manages a heap within the emulated RDRAM.

### Guest Heap Data Structures

**GuestHeapBlock Structure**

```cpp
struct GuestHeapBlock
{
    uint32_t addr;  // Block start address in guest memory
    uint32_t size;  // Block size in bytes
    bool free;      // true = available, false = allocated
};
```

The heap manager maintains a vector of `GuestHeapBlock` instances (`m_guestHeapBlocks`) representing both allocated and free memory regions.

**Heap State Variables**

| Member Variable | Type | Purpose |
|-----------------|------|---------|
| `m_guestHeapBlocks` | `vector<GuestHeapBlock>` | List of all heap blocks (free and allocated) |
| `m_guestHeapBase` | `uint32_t` | Start of heap region |
| `m_guestHeapEnd` | `uint32_t` | High-water mark of heap usage |
| `m_guestHeapLimit` | `uint32_t` | Maximum allowed heap address |
| `m_guestHeapMutex` | `mutex` | Protects heap data structures |
| `m_guestHeapConfigured` | `bool` | Whether heap has been explicitly configured |
| `m_guestHeapSuggestedBase` | `uint32_t` | Suggested base address (determined by ELF loading) |

### Heap Initialization

The heap is initialized lazily on first allocation or explicitly via `configureGuestHeap()`. During ELF loading, the system calculates a suggested heap base address just beyond loaded segments:

```cpp
// From loadELF():
const uint32_t paddedEnd = (maxLoadedRdramEnd > (PS2_RAM_SIZE - kGuestHeapSafetyPad))
                               ? PS2_RAM_SIZE
                               : (maxLoadedRdramEnd + kGuestHeapSafetyPad);
const uint32_t suggestedHeapBase = alignGuestHeapValue(paddedEnd, kGuestHeapDefaultAlignment);
```

Default heap parameters:
- **Default base**: `0x00100000` (1MB)
- **Default alignment**: 16 bytes
- **Safety padding**: 4KB above loaded segments
- **Hard limit**: `0x01F00000` (31MB, leaving space for stack/framebuffer)

Sources: [ps2xRuntime/include/ps2_runtime.h:454-484](), [ps2xRuntime/src/lib/ps2_runtime.cpp:64-70, 353-501]()

### Memory Allocation Algorithm

**guestMalloc() Flow**

```mermaid
flowchart TD
    Start["guestMalloc(size, alignment)"]
    Start --> Lock["Lock m_guestHeapMutex"]
    Lock --> EnsureInit["ensureGuestHeapInitializedLocked()"]
    EnsureInit --> Normalize["Normalize alignment<br/>(minimum 16 bytes)"]
    Normalize --> AlignSize["Align size to 16-byte boundary"]
    
    AlignSize --> Search["Search m_guestHeapBlocks"]
    Search --> CheckBlock{"For each block:<br/>Is free?"}
    CheckBlock -->|No| NextBlock["Next block"]
    NextBlock --> CheckBlock
    
    CheckBlock -->|Yes| CalcAlign["Calculate aligned address<br/>within block"]
    CalcAlign --> FitsCheck{"Aligned allocation<br/>fits in block?"}
    FitsCheck -->|No| NextBlock
    
    FitsCheck -->|Yes| Split["Split block into:<br/>1. Prefix (if any)<br/>2. Allocated block<br/>3. Suffix (if any)"]
    Split --> UpdateEnd["Update m_guestHeapEnd"]
    UpdateEnd --> ReturnAddr["Return allocated address"]
    
    CheckBlock -->|No more| ReturnNull["Return 0 (failure)"]
```

The allocator uses a first-fit strategy, searching for the first free block that can accommodate the requested size with proper alignment.

### Memory Deallocation

**guestFree() Flow**

```mermaid
flowchart TD
    Start["guestFree(guestAddr)"]
    Start --> Check0{"addr == 0?"}
    Check0 -->|Yes| Return["Return (no-op)"]
    
    Check0 -->|No| Lock["Lock m_guestHeapMutex"]
    Lock --> EnsureInit["ensureGuestHeapInitializedLocked()"]
    EnsureInit --> Find["findGuestHeapBlockIndexLocked(guestAddr)"]
    
    Find --> Found{"Block found?"}
    Found -->|No| Return
    Found -->|Yes| MarkFree["Mark block as free"]
    MarkFree --> Coalesce["coalesceGuestHeapLocked()"]
    
    Coalesce --> MergeLoop["Merge adjacent free blocks"]
    MergeLoop --> Return
```

After marking a block as free, the system calls `coalesceGuestHeapLocked()` to merge adjacent free blocks, reducing fragmentation.

### Memory Reallocation

**guestRealloc() Optimization Strategy**

```mermaid
flowchart TD
    Start["guestRealloc(addr, newSize, alignment)"]
    Start --> Check0{"addr == 0?"}
    Check0 -->|Yes| Malloc["Return guestMalloc(newSize)"]
    
    Check0 -->|No| CheckSize{"newSize == 0?"}
    CheckSize -->|Yes| Free["guestFree(addr)<br/>Return 0"]
    
    CheckSize -->|No| Lock["Lock mutex"]
    Lock --> FindBlock["Find block by address"]
    FindBlock --> Found{"Block found?"}
    Found -->|No| Fail["Return 0"]
    
    Found -->|Yes| Compare{"newSize vs oldSize?"}
    Compare -->|Smaller| Shrink["Shrink block,<br/>create free tail block"]
    Compare -->|Same| KeepAddr["Return original address"]
    
    Compare -->|Larger| CheckNext{"Can expand into<br/>next free block?"}
    CheckNext -->|Yes| Expand["Expand in-place,<br/>consume next block"]
    CheckNext -->|No| AllocNew["Allocate new block<br/>Copy data<br/>Free old block"]
    
    Shrink --> CoalesceShrink["coalesceGuestHeapLocked()"]
    Expand --> ReturnAddr["Return original address"]
    AllocNew --> ReturnNewAddr["Return new address"]
    CoalesceShrink --> ReturnAddr
    KeepAddr --> ReturnAddr
```

`guestRealloc()` implements several optimizations:
1. **Shrinking**: Creates a free tail block and coalesces
2. **In-place expansion**: If next block is free and large enough, consumes it
3. **Relocation**: Only allocates new memory if in-place expansion fails

### Heap Functions Summary

| Function | Parameters | Return | Purpose |
|----------|------------|--------|---------|
| `configureGuestHeap` | `guestBase, guestLimit` | `void` | Explicitly configure heap bounds |
| `guestMalloc` | `size, alignment=16` | `uint32_t` | Allocate aligned memory block |
| `guestCalloc` | `count, size, alignment=16` | `uint32_t` | Allocate zeroed memory array |
| `guestRealloc` | `guestAddr, newSize, alignment=16` | `uint32_t` | Resize existing allocation |
| `guestFree` | `guestAddr` | `void` | Free allocated memory block |
| `guestHeapBase` | none | `uint32_t` | Query heap base address |
| `guestHeapEnd` | none | `uint32_t` | Query current heap high-water mark |

All heap functions are thread-safe, protected by `m_guestHeapMutex`.

Sources: [ps2xRuntime/include/ps2_runtime.h:391-397](), [ps2xRuntime/src/lib/ps2_runtime.cpp:773-1149]()

## TLB Management

The PS2Memory class maintains a Translation Lookaside Buffer (TLB) for virtual-to-physical address mapping, primarily used for KSEG2 addresses (>= 0xC0000000).

### TLB Operations

The PS2Runtime provides these TLB manipulation methods called by recompiled COP0 instructions:

**TLB Functions**

```mermaid
graph TB
    subgraph COP0Instructions["COP0 TLB Instructions"]
        TLBR["TLBR<br/>(TLB Read)"]
        TLBWI["TLBWI<br/>(TLB Write Indexed)"]
        TLBWR["TLBWR<br/>(TLB Write Random)"]
        TLBP["TLBP<br/>(TLB Probe)"]
    end
    
    subgraph RuntimeHandlers["PS2Runtime Handlers"]
        HandleTLBR["handleTLBR(rdram, ctx)"]
        HandleTLBWI["handleTLBWI(rdram, ctx)"]
        HandleTLBWR["handleTLBWR(rdram, ctx)"]
        HandleTLBP["handleTLBP(rdram, ctx)"]
    end
    
    subgraph PS2MemoryOps["PS2Memory TLB Operations"]
        TLBRead["tlbRead(index, vpn, pfn, mask, valid)"]
        TLBWrite["tlbWrite(index, vpn, pfn, mask, valid)"]
        TLBProbe["tlbProbe(vpn)"]
    end
    
    subgraph COP0Regs["COP0 Registers"]
        Index["cop0_index"]
        Random["cop0_random"]
        EntryHi["cop0_entryhi"]
        EntryLo0["cop0_entrylo0"]
        PageMask["cop0_pagemask"]
        Wired["cop0_wired"]
    end
    
    TLBR --> HandleTLBR
    TLBWI --> HandleTLBWI
    TLBWR --> HandleTLBWR
    TLBP --> HandleTLBP
    
    HandleTLBR --> TLBRead
    HandleTLBWI --> TLBWrite
    HandleTLBWR --> TLBWrite
    HandleTLBP --> TLBProbe
    
    TLBRead --> EntryHi
    TLBRead --> EntryLo0
    TLBRead --> PageMask
    
    TLBWrite --> Index
    TLBWrite --> EntryHi
    TLBWrite --> EntryLo0
    TLBWrite --> PageMask
    
    TLBProbe --> Index
    
    HandleTLBWR --> Random
    HandleTLBWR --> Wired
```

### TLB Handler Implementations

**handleTLBWI (TLB Write Indexed)**
- Extracts VPN from `cop0_entryhi` (bits 12-31)
- Extracts PFN from `cop0_entrylo0` (bits 6-25)
- Extracts page mask from `cop0_pagemask`
- Writes entry at index specified by `cop0_index`

**handleTLBWR (TLB Write Random)**
- Same as TLBWI but uses `cop0_random` register
- Respects `cop0_wired` limit (never writes below wired entries)
- Decrements `cop0_random` after write

**handleTLBR (TLB Read)**
- Reads TLB entry at index specified by `cop0_index`
- Updates `cop0_entryhi`, `cop0_entrylo0`, and `cop0_pagemask`

**handleTLBP (TLB Probe)**
- Searches TLB for entry matching `cop0_entryhi` VPN
- Sets `cop0_index` to matching entry index
- Sets bit 31 of `cop0_index` if no match found

Sources: [ps2xRuntime/include/ps2_runtime.h:385-389](), [ps2xRuntime/src/lib/ps2_runtime.cpp:683-764]()

## Code Region Management

The PS2Memory class supports registering executable code regions to enable optimization and self-modifying code detection.

### Code Region Registration

During ELF loading, executable segments (with PF_X flag) are registered as code regions:

```cpp
// From loadELF():
if (ph.flags & 0x1u) // PF_X = executable
{
    const uint64_t execEnd = static_cast<uint64_t>(ph.vaddr) + static_cast<uint64_t>(ph.memsz);
    if (execEnd <= std::numeric_limits<uint32_t>::max())
    {
        m_memory.registerCodeRegion(ph.vaddr, static_cast<uint32_t>(execEnd));
    }
}
```

The `PS2Memory::registerCodeRegion()` method records the start and end addresses of executable code, potentially enabling:
- Code modification detection for self-modifying code
- JIT cache invalidation
- Memory protection

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:457-464]()

## Memory Constants and Masks

The memory system uses constants defined in `ps2_memory.h` to maintain consistent memory layout:

| Constant | Value | Purpose |
|----------|-------|---------|
| `PS2_RAM_SIZE` | 0x02000000 (32MB) | RDRAM size |
| `PS2_RAM_MASK` | PS2_RAM_SIZE - 1 | Wrapping mask for RDRAM |
| `PS2_SCRATCHPAD_SIZE` | 0x4000 (16KB) | Scratchpad size |
| `PS2_SCRATCHPAD_BASE` | 0x70000000 | Scratchpad base address |
| `PS2_BIOS_SIZE` | 0x00040000 (256KB) | BIOS ROM size |
| `PS2_BIOS_BASE` | 0x1FC00000 | BIOS physical base address |
| `PS2_IO_BASE` | 0x10000000 | I/O register base |
| `PS2_IO_SIZE` | 0x00010000 (64KB) | I/O register window size |
| `PS2_GS_PRIV_REG_BASE` | 0x12000000 | GS privileged register base |
| `PS2_GS_PRIV_REG_SIZE` | 0x00002000 (8KB) | GS register window size |
| `PS2_GS_VRAM_SIZE` | 0x00400000 (4MB) | Graphics Synthesizer VRAM |
| `PS2_VU0_CODE_BASE` | 0x11000000 | VU0 microcode memory base |
| `PS2_VU1_DATA_BASE` | 0x1100C000 | VU1 data memory base |
| `PS2_VU1_DATA_SIZE` | 0x00004000 (16KB) | VU1 data memory size |

### Usage in Address Wrapping

The `PS2_RAM_MASK` is frequently used to wrap guest addresses into valid RDRAM range:

```cpp
const uint32_t physAddr = guestAddr & PS2_RAM_MASK;
```

This ensures that accesses to aliased addresses (e.g., KSEG0/KSEG1 cached/uncached views) correctly map to the same physical location.

Sources: [ps2xRuntime/include/ps2_memory.h:10-37](), [ps2xRuntime/include/ps2_runtime.h:196-199]()

## Integration with Runtime System

The `PS2Memory` class integrates closely with other runtime components:

- **PS2Runtime**: Uses memory system for ELF loading and execution
- **R5900Context**: Accesses memory through PS2Memory interface
- **System Calls**: Use memory system for parameter and return value handling
- **Generated Code**: Calls memory access functions through runtime macros

This tight integration ensures that all memory access within the recompiled code goes through the proper emulation layer, maintaining PlayStation 2 compatibility and enabling features like code modification detection.

Sources: [ps2xRuntime/src/ps2_memory.cpp:1-610]()

---

# Page: System Services and Syscalls

# System Services and Syscalls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)
- [ps2xRuntime/src/lib/ps2_syscalls.cpp](ps2xRuntime/src/lib/ps2_syscalls.cpp)

</details>



This document describes the PS2 system call (syscall) infrastructure in the ps2xRuntime component. It covers how PS2 operating system services are emulated, including the syscall dispatch mechanism, thread management, synchronization primitives (semaphores and event flags), interrupt handling, timers, and file I/O.

For information about the runtime core and CPU state management, see [Runtime Core and R5900Context](#6.1). For memory management services including guest heap allocation, see [Memory Management](#6.2). For exception handling that occurs outside of syscalls, see [Exception Handling](#6.6).

## Overview

The PS2 operating system provides services to games through the `syscall` instruction. When recompiled code executes a syscall, the runtime intercepts it and dispatches to a host-side implementation that emulates the PS2 behavior. The syscall system supports over 100 different service functions organized into several categories: thread management, synchronization, interrupt handling, timers, file I/O, and system configuration.

The implementation is structured around a central dispatcher that routes syscall numbers to specific handler functions. Most syscalls are implemented in a host-threaded model where PS2 threads map to native OS threads, and PS2 synchronization primitives use native equivalents (mutexes, condition variables).

## Syscall Triggering and Exception Mechanism

When the recompiler encounters a `syscall` instruction in PS2 code, it generates a call to `PS2Runtime::handleSyscall()`. The R5900 architecture encodes the syscall number directly in the instruction bits, which the recompiler extracts and passes to the runtime.

```mermaid
flowchart TD
    Recomp["Generated Recompiled Code<br/>func_ADDR_0xXXXXXX()"] -->|"Encounters syscall instruction"| Extract["Extract syscall number<br/>from instruction encoding"]
    Extract --> Call["runtime->handleSyscall(rdram, ctx, syscallId)"]
    Call --> Handler["PS2Runtime::handleSyscall()"]
    Handler --> SetExcCode["Set COP0 Cause exception code<br/>EXCEPTION_SYSCALL (0x08)"]
    SetExcCode --> Dispatch["dispatchNumericSyscall()"]
    Dispatch --> Route{Route by syscall number}
    Route -->|"0x20"| CreateThread["ps2_syscalls::CreateThread()"]
    Route -->|"0x40"| CreateSema["ps2_syscalls::CreateSema()"]
    Route -->|"0x50"| CreateEventFlag["ps2_syscalls::CreateEventFlag()"]
    Route -->|"0x10"| AddIntcHandler["ps2_syscalls::AddIntcHandler()"]
    Route -->|"Other"| OtherSyscalls["Other syscall handlers..."]
    CreateThread --> Return["Return to recompiled code"]
    CreateSema --> Return
    CreateEventFlag --> Return
    AddIntcHandler --> Return
    OtherSyscalls --> Return
```

**Sources:** [ps2xRuntime/include/ps2_runtime.h:26-36](), [ps2xRuntime/include/ps2_runtime.h:381-383](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:42-294]()

The `PS2Exception` enum defines the syscall exception code as `EXCEPTION_SYSCALL = 0x08`. This value is stored in the COP0 Cause register during exception processing, though for syscalls the primary action is dispatching to the handler rather than jumping to an exception vector.

[ps2xRuntime/include/ps2_runtime.h:26-36]()

## Syscall Dispatcher Architecture

The central dispatch mechanism is implemented in `ps2_syscalls::dispatchNumericSyscall()`, which routes syscall numbers to their corresponding handler functions. The dispatcher uses a large switch statement to map syscall numbers (both positive and negative/interrupt variants) to specific implementations.

```mermaid
graph TB
    subgraph "PS2Runtime Class"
        HandleSyscall["handleSyscall(rdram, ctx)<br/>handleSyscall(rdram, ctx, syscallId)"]
    end
    
    subgraph "ps2_syscalls Namespace"
        Dispatch["dispatchNumericSyscall(syscallNumber, rdram, ctx, runtime)"]
        
        subgraph "Thread Syscalls"
            CreateThread["CreateThread (0x20)"]
            DeleteThread["DeleteThread (0x21)"]
            StartThread["StartThread (0x22)"]
            ExitThread["ExitThread (0x23, 0x04)"]
            TerminateThread["TerminateThread (0x25, -0x26)"]
            SleepThread["SleepThread (0x32)"]
            WakeupThread["WakeupThread (0x33)"]
            SuspendThread["SuspendThread (0x37, -0x38)"]
            ResumeThread["ResumeThread (0x39, -0x3A)"]
            ReferThreadStatus["ReferThreadStatus (0x30, -0x31)"]
            GetThreadId["GetThreadId (0x2F, -0x2F)"]
        end
        
        subgraph "Semaphore Syscalls"
            CreateSema["CreateSema (0x40)"]
            DeleteSema["DeleteSema (0x41)"]
            SignalSema["SignalSema (0x42)"]
            WaitSema["WaitSema (0x44)"]
            PollSema["PollSema (0x45)"]
            ReferSemaStatus["ReferSemaStatus (0x47)"]
            iSignalSema["iSignalSema (-0x43)"]
            iPollSema["iPollSema (-0x46)"]
        end
        
        subgraph "Event Flag Syscalls"
            CreateEventFlag["CreateEventFlag (0x50)"]
            DeleteEventFlag["DeleteEventFlag (0x51)"]
            SetEventFlag["SetEventFlag (0x52)"]
            ClearEventFlag["ClearEventFlag (0x54)"]
            WaitEventFlag["WaitEventFlag (0x56)"]
            PollEventFlag["PollEventFlag (0x57)"]
            ReferEventFlagStatus["ReferEventFlagStatus (0x59)"]
        end
        
        subgraph "Interrupt/DMA Syscalls"
            AddIntcHandler["AddIntcHandler (0x10)"]
            RemoveIntcHandler["RemoveIntcHandler (0x11)"]
            AddDmacHandler["AddDmacHandler (0x12)"]
            RemoveDmacHandler["RemoveDmacHandler (0x13)"]
            EnableIntc["EnableIntc (0x14)"]
            DisableIntc["DisableIntc (0x15)"]
            EnableDmac["EnableDmac (0x16)"]
            DisableDmac["DisableDmac (0x17)"]
        end
        
        subgraph "Timer/Alarm Syscalls"
            SetAlarm["SetAlarm (0x18, 0xFC)"]
            CancelAlarm["CancelAlarm (0x19, 0xFE)"]
            iSetAlarm["iSetAlarm (-0x1E, -0xFD)"]
            iCancelAlarm["iCancelAlarm (-0x1F, -0xFF)"]
        end
        
        subgraph "System/Config Syscalls"
            ResetEE["ResetEE (0x01)"]
            FlushCache["FlushCache (0x64)"]
            SetupHeap["SetupHeap (0x3D)"]
            EndOfHeap["EndOfHeap (0x3E)"]
            SetMemoryMode["SetMemoryMode (0x85)"]
            QueryBootMode["QueryBootMode (0x5A)"]
        end
    end
    
    HandleSyscall --> Dispatch
    Dispatch --> CreateThread
    Dispatch --> CreateSema
    Dispatch --> CreateEventFlag
    Dispatch --> AddIntcHandler
    Dispatch --> SetAlarm
    Dispatch --> ResetEE
```

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:42-294]()

Note that some syscalls have multiple numeric codes. For example, `SetAlarm` responds to both `0x18` and `0xFC`. Negative syscall numbers (like `-0x43` for `iSignalSema`) indicate interrupt-safe variants that can be called from interrupt handlers.

## Thread Management Syscalls

The runtime implements a full PS2 threading model where each PS2 thread is backed by a native OS thread. Thread state is tracked in `ThreadInfo` structures stored in a global map `g_threads`. Thread syscalls manipulate this state and control native thread execution through condition variables.

### Thread Creation and Lifecycle

| Syscall | Number | Description |
|---------|--------|-------------|
| `CreateThread` | 0x20 | Allocates a thread structure and returns thread ID |
| `DeleteThread` | 0x21 | Deallocates thread structure (thread must not be running) |
| `StartThread` | 0x22 | Creates native thread and begins execution at entry point |
| `ExitThread` | 0x23, 0x04 | Terminates calling thread |
| `ExitDeleteThread` | 0x24 | Combines ExitThread and DeleteThread |
| `TerminateThread` | 0x25, -0x26 | Forces another thread to terminate |
| `SetupThread` | 0x3C | Initializes thread parameters from structure |

```mermaid
stateDiagram-v2
    [*] --> NotCreated
    NotCreated --> Dormant: CreateThread
    Dormant --> Ready: StartThread
    Ready --> Running: Scheduled
    Running --> Ready: Preempted
    Running --> Waiting: WaitSema/WaitEventFlag/SleepThread
    Waiting --> Ready: Signaled/Awakened
    Running --> Suspended: SuspendThread
    Suspended --> Ready: ResumeThread
    Running --> Terminated: ExitThread/TerminateThread
    Dormant --> Terminated: DeleteThread
    Terminated --> [*]
```

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:95-164]()

### Thread State Query and Control

| Syscall | Number | Description |
|---------|--------|-------------|
| `GetThreadId` | 0x2F, -0x2F | Returns ID of calling thread |
| `ReferThreadStatus` | 0x30, -0x31 | Queries thread state and priority |
| `ChangeThreadPriority` | 0x29, -0x2A | Modifies thread priority |
| `RotateThreadReadyQueue` | 0x2B, -0x2C | Rotates ready queue at priority level |
| `ReleaseWaitThread` | 0x2D | Wakes a waiting thread with a release code |
| `iReleaseWaitThread` | -0x2E | Interrupt-safe version |

### Thread Synchronization

| Syscall | Number | Description |
|---------|--------|-------------|
| `SleepThread` | 0x32 | Puts calling thread to sleep |
| `WakeupThread` | 0x33 | Wakes a sleeping thread |
| `iWakeupThread` | -0x34 | Interrupt-safe wakeup |
| `CancelWakeupThread` | 0x35 | Cancels pending wakeup request |
| `iCancelWakeupThread` | -0x36 | Interrupt-safe cancel wakeup |
| `SuspendThread` | 0x37, -0x38 | Suspends thread execution |
| `ResumeThread` | 0x39, -0x3A | Resumes suspended thread |

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:114-158]()

The thread implementations are located in included file `syscalls/ps2_syscalls_thread.inl`. Each thread function reads parameters from CPU registers (typically `$a0`, `$a1`, etc.), manipulates the global thread state under mutex protection, and returns results in `$v0`.

[ps2xRuntime/src/lib/ps2_syscalls.cpp:296]()

## Semaphore Syscalls

Semaphores are the primary synchronization primitive for mutual exclusion and signaling. Each semaphore has a count, initial count, maximum count, and a wait queue. The runtime implements semaphores using native mutexes and condition variables stored in `SemaInfo` structures.

### Semaphore Operations

| Syscall | Number | Description |
|---------|--------|-------------|
| `CreateSema` | 0x40 | Creates a semaphore with initial/max count |
| `DeleteSema` | 0x41 | Destroys a semaphore |
| `iDeleteSema` | -0x49 | Interrupt-safe delete |
| `SignalSema` | 0x42 | Increments semaphore count, wakes waiter |
| `iSignalSema` | -0x43 | Interrupt-safe signal |
| `WaitSema` | 0x44 | Decrements count, blocks if zero |
| `PollSema` | 0x45 | Non-blocking wait, returns error if unavailable |
| `iPollSema` | -0x46 | Interrupt-safe poll |
| `ReferSemaStatus` | 0x47 | Queries semaphore state |
| `iReferSemaStatus` | -0x48 | Interrupt-safe query |

```mermaid
flowchart LR
    subgraph "Semaphore Lifecycle"
        Create["CreateSema<br/>- initCount<br/>- maxCount<br/>- option<br/>Returns sema ID"]
        Use["Active Use"]
        Delete["DeleteSema<br/>Frees sema ID"]
        
        Create --> Use
        Use --> Delete
    end
    
    subgraph "Semaphore Operations"
        Signal["SignalSema<br/>count++<br/>notify waiter"]
        Wait["WaitSema<br/>count--<br/>block if count=0"]
        Poll["PollSema<br/>count-- if available<br/>return error if not"]
        Query["ReferSemaStatus<br/>return count, waiters"]
        
        Signal -.->|"Wakes"| Wait
        Wait -.->|"Blocks until"| Signal
    end
    
    subgraph "Global State: g_semas"
        MapEntry["std::unordered_map<int32_t, SemaInfo>"]
        SemaInfo["SemaInfo<br/>- count<br/>- initCount<br/>- maxCount<br/>- waitThreads<br/>- mutex<br/>- condition_variable"]
    end
    
    Create --> MapEntry
    Signal --> SemaInfo
    Wait --> SemaInfo
    Poll --> SemaInfo
    Query --> SemaInfo
```

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:168-198]()

The `i`-prefixed variants (like `iSignalSema`) are safe to call from interrupt handlers because they do not block. They are used when an interrupt handler needs to signal a waiting thread without risking deadlock.

Semaphore state is managed in the global `g_semas` map, protected by `g_sema_map_mutex`. The implementations are in `syscalls/ps2_syscalls_thread.inl`.

## Event Flag Syscalls

Event flags provide bit-mask-based synchronization where threads can wait for specific bit patterns to be set or cleared. Each event flag has a 32-bit pattern and supports wait modes (AND/OR) and clear modes (auto-clear after wait).

### Event Flag Operations

| Syscall | Number | Description |
|---------|--------|-------------|
| `CreateEventFlag` | 0x50 | Creates event flag with initial pattern |
| `DeleteEventFlag` | 0x51 | Destroys event flag |
| `SetEventFlag` | 0x52 | Sets bits in pattern (OR operation) |
| `iSetEventFlag` | 0x53 | Interrupt-safe set |
| `ClearEventFlag` | 0x54 | Clears bits in pattern (AND-NOT operation) |
| `iClearEventFlag` | -0x55 | Interrupt-safe clear |
| `WaitEventFlag` | 0x56 | Blocks until pattern matches condition |
| `PollEventFlag` | 0x57 | Non-blocking wait |
| `iPollEventFlag` | -0x58 | Interrupt-safe poll |
| `ReferEventFlagStatus` | 0x59 | Queries event flag state |
| `iReferEventFlagStatus` | -0x5A | Interrupt-safe query |

```mermaid
flowchart TD
    subgraph "Event Flag Structure"
        EF["EventFlagInfo"]
        Pattern["bits: uint32_t<br/>Current pattern"]
        Init["initBits: uint32_t<br/>Initial pattern"]
        Option["option: uint32_t<br/>Configuration flags"]
        Waiters["waitThreads: vector<int><br/>Waiting thread IDs"]
        CV["cv: condition_variable"]
        
        EF --> Pattern
        EF --> Init
        EF --> Option
        EF --> Waiters
        EF --> CV
    end
    
    subgraph "Wait Modes"
        WaitAnd["WaitEventFlag<br/>mode=AND<br/>Wait until ALL bits set"]
        WaitOr["WaitEventFlag<br/>mode=OR<br/>Wait until ANY bits set"]
    end
    
    subgraph "Bit Manipulation"
        Set["SetEventFlag<br/>bits |= mask"]
        Clear["ClearEventFlag<br/>bits &= ~mask"]
    end
    
    Set --> Pattern
    Clear --> Pattern
    Pattern --> WaitAnd
    Pattern --> WaitOr
    WaitAnd -.->|"Check and wait"| CV
    WaitOr -.->|"Check and wait"| CV
    Set -.->|"notify_all"| CV
```

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:204-236]()

Event flags are stored in the global `g_eventFlags` map, protected by `g_event_flag_map_mutex`. The implementations are in `syscalls/ps2_syscalls_flags.inl`.

[ps2xRuntime/src/lib/ps2_syscalls.cpp:297]()

## Interrupt and DMA Handler Registration

The PS2 has two interrupt systems: INTC (general interrupts like timer, IOP, etc.) and DMAC (DMA channel completion interrupts). Games register handler functions for specific interrupt sources, and the runtime invokes these handlers when interrupts are triggered.

### Interrupt Handler Syscalls

| Syscall | Number | Description |
|---------|--------|-------------|
| `AddIntcHandler` | 0x10 | Registers handler for INTC interrupt |
| `RemoveIntcHandler` | 0x11 | Unregisters INTC handler |
| `EnableIntc` | 0x14 | Enables specific INTC interrupt |
| `DisableIntc` | 0x15 | Disables specific INTC interrupt |
| `EnableIntcHandler` | 0x5C, -0x5C | Enables specific handler |
| `DisableIntcHandler` | 0x5D, -0x5D | Disables specific handler |

### DMA Handler Syscalls

| Syscall | Number | Description |
|---------|--------|-------------|
| `AddDmacHandler` | 0x12 | Registers handler for DMAC channel |
| `RemoveDmacHandler` | 0x13 | Unregisters DMAC handler |
| `EnableDmac` | 0x16 | Enables DMAC channel interrupts |
| `DisableDmac` | 0x17 | Disables DMAC channel interrupts |
| `EnableDmacHandler` | 0x5E, -0x5E | Enables specific handler |
| `DisableDmacHandler` | 0x5F, -0x5F | Disables specific handler |

```mermaid
graph TB
    subgraph "Interrupt Handler Registration"
        AddIntc["AddIntcHandler(cause, handler, arg)<br/>Returns handler ID"]
        AddDmac["AddDmacHandler(channel, handler, arg)<br/>Returns handler ID"]
    end
    
    subgraph "Global Handler State"
        IntcHandlers["g_intcHandlers<br/>map<int32_t, InterruptHandlerInfo>"]
        DmacHandlers["g_dmacHandlers<br/>map<int32_t, InterruptHandlerInfo>"]
        EnabledIntcMask["g_enabled_intc_mask: uint32_t"]
        EnabledDmacMask["g_enabled_dmac_mask: uint32_t"]
    end
    
    subgraph "Interrupt Worker Thread"
        Worker["Interrupt Worker Thread"]
        CheckVBlank["Check VBlank timing"]
        TriggerHandlers["Trigger registered handlers"]
        InvokeCallback["Invoke guest handler function<br/>via function dispatch"]
    end
    
    AddIntc --> IntcHandlers
    AddDmac --> DmacHandlers
    Worker --> CheckVBlank
    CheckVBlank --> TriggerHandlers
    TriggerHandlers --> IntcHandlers
    TriggerHandlers --> DmacHandlers
    TriggerHandlers --> InvokeCallback
    
    subgraph "Handler Info Structure"
        HandlerInfo["InterruptHandlerInfo"]
        HandlerAddr["handler: uint32_t<br/>Guest function address"]
        HandlerArg["arg: uint32_t<br/>User data"]
        HandlerEnabled["enabled: bool"]
        
        HandlerInfo --> HandlerAddr
        HandlerInfo --> HandlerArg
        HandlerInfo --> HandlerEnabled
    end
```

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:56-78](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:245-258]()

The interrupt handler implementations are in `syscalls/ps2_syscalls_interrupt.inl`. The runtime maintains a background thread that simulates interrupt timing (particularly VBlank interrupts) and invokes registered guest handlers by looking up their addresses in the function table and calling them.

[ps2xRuntime/src/lib/ps2_syscalls.cpp:38]()

## Timer and Alarm Services

The PS2 provides alarm services for scheduled callbacks. Alarms can be set with a delay (in clock ticks) and optionally repeat. The runtime maintains a list of active alarms and uses a background thread to trigger them at appropriate times.

### Alarm Syscalls

| Syscall | Number | Description |
|---------|--------|-------------|
| `SetAlarm` | 0x18, 0xFC | Sets alarm with callback and delay |
| `iSetAlarm` | -0x1E, -0xFD | Interrupt-safe set alarm |
| `CancelAlarm` | 0x19, 0xFE | Cancels pending alarm |
| `iCancelAlarm` | -0x1F, -0xFF | Interrupt-safe cancel |

Alarms are stored in the global `g_alarms` list, protected by `g_alarm_mutex`. A condition variable `g_alarm_cv` coordinates the alarm worker thread.

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:79-94]()

## File I/O and RPC Syscalls

Some syscalls provide file system access and remote procedure call (RPC) services, particularly for communicating with the IOP (Input/Output Processor). These include SIF (Sub-system InterFace) DMA operations and file operations.

### SIF DMA Syscalls

| Syscall | Number | Description |
|---------|--------|-------------|
| `sceSifDmaStat` | 0x76, -0x76 | Queries SIF DMA status |
| `sceSifSetDma` | 0x77, -0x77 | Initiates SIF DMA transfer |
| `sceSifSetDChain` | 0x78, -0x78 | Sets up SIF DMA chain |

These syscalls are forwarded to the `ps2_stubs` namespace, which provides stub implementations that simulate successful completion without actual IOP communication.

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:276-287]()

File I/O syscalls are implemented in `syscalls/ps2_syscalls_fileio.inl`, providing host file system access with path translation from PS2 conventions to host paths.

[ps2xRuntime/src/lib/ps2_syscalls.cpp:299]()

## System Configuration Syscalls

Several syscalls handle system-level configuration, cache management, and initialization.

### Configuration and Setup

| Syscall | Number | Description |
|---------|--------|-------------|
| `ResetEE` | 0x01 | Resets Emotion Engine state |
| `GsSetCrt` | 0x02 | Configures graphics display mode |
| `FlushCache` | 0x64 | Flushes instruction/data caches |
| `SetMemoryMode` | 0x85 | Configures memory access mode |
| `QueryBootMode` | 0x5A | Queries boot mode (HDD, CD, etc.) |
| `SetupHeap` | 0x3D | Initializes guest heap allocator |
| `EndOfHeap` | 0x3E | Queries heap end address |
| `GetThreadTLS` | 0x5B | Retrieves thread-local storage pointer |

### Graphics System Syscalls

| Syscall | Number | Description |
|---------|--------|-------------|
| `GsGetIMR` | 0x70, -0x70 | Reads GS interrupt mask register |
| `GsPutIMR` | 0x71, -0x71 | Writes GS interrupt mask register |
| `SetVSyncFlag` | 0x73 | Registers VBlank callback handler |
| `RegisterExitHandler` | 0x74 | Registers exit callback |

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:46-51](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:163-167](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:199-202](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:259-276](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:288-290]()

The implementations are in `syscalls/ps2_syscalls_system.inl`.

[ps2xRuntime/src/lib/ps2_syscalls.cpp:39]()

## Syscall Implementation Structure

The syscall system is organized into multiple included files to separate concerns by category:

```mermaid
graph TB
    Main["ps2_syscalls.cpp<br/>Main dispatcher"]
    
    subgraph "Helper Files"
        PathHelper["syscalls/helpers/ps2_syscalls_helpers_path.inl<br/>Path translation utilities"]
        StateHelper["syscalls/helpers/ps2_syscalls_helpers_state.inl<br/>Global state declarations"]
        LoaderHelper["syscalls/helpers/ps2_syscalls_helpers_loader.inl<br/>Module loading"]
        RuntimeHelper["syscalls/helpers/ps2_syscalls_helpers_runtime.inl<br/>Runtime utilities"]
    end
    
    subgraph "Syscall Implementation Files"
        Interrupt["syscalls/ps2_syscalls_interrupt.inl<br/>INTC/DMAC handlers"]
        System["syscalls/ps2_syscalls_system.inl<br/>System configuration"]
        Thread["syscalls/ps2_syscalls_thread.inl<br/>Thread/semaphore ops"]
        Flags["syscalls/ps2_syscalls_flags.inl<br/>Event flags"]
        RPC["syscalls/ps2_syscalls_rpc.inl<br/>RPC services"]
        FileIO["syscalls/ps2_syscalls_fileio.inl<br/>File I/O"]
    end
    
    Main --> PathHelper
    Main --> StateHelper
    Main --> LoaderHelper
    Main --> RuntimeHelper
    Main --> Interrupt
    Main --> System
    Main --> Thread
    Main --> Flags
    Main --> RPC
    Main --> FileIO
```

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:29-34](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:38-39](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:296-299]()

### Helper Utilities

- **Path Helpers** (`ps2_syscalls_helpers_path.inl`): Functions like `translatePs2Path()` that convert PS2 paths (like `host0:/path`) to host filesystem paths
- **State Helpers** (`ps2_syscalls_helpers_state.inl`): Global state declarations for threads, semaphores, event flags, alarms, and interrupt handlers
- **Loader Helpers** (`ps2_syscalls_helpers_loader.inl`): Module and library loading utilities
- **Runtime Helpers** (`ps2_syscalls_helpers_runtime.inl`): Common runtime operations

## Global State Management

The syscall system maintains several global data structures that track the state of PS2 OS objects:

| Global Structure | Type | Purpose | Mutex |
|------------------|------|---------|-------|
| `g_threads` | `unordered_map<int32_t, shared_ptr<ThreadInfo>>` | Thread state tracking | `g_thread_map_mutex` |
| `g_semas` | `unordered_map<int32_t, shared_ptr<SemaInfo>>` | Semaphore state | `g_sema_map_mutex` |
| `g_eventFlags` | `unordered_map<int32_t, shared_ptr<EventFlagInfo>>` | Event flag state | `g_event_flag_map_mutex` |
| `g_intcHandlers` | `unordered_map<int32_t, InterruptHandlerInfo>` | INTC handlers | `g_irq_handler_mutex` |
| `g_dmacHandlers` | `unordered_map<int32_t, InterruptHandlerInfo>` | DMAC handlers | `g_irq_handler_mutex` |
| `g_alarms` | `vector<AlarmInfo>` | Active alarms | `g_alarm_mutex` |
| `g_vsync_registration` | `VsyncFlagRegistration` | VBlank callback | `g_vsync_flag_mutex` |

All access to these structures must be protected by their corresponding mutexes to ensure thread safety, as multiple native threads may be executing syscalls concurrently.

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:301-381]()

## Runtime Shutdown and Cleanup

When the runtime stops (via `PS2Runtime::requestStop()`), the syscall system performs comprehensive cleanup through `ps2_syscalls::notifyRuntimeStop()`:

1. **Stop background workers**: Halts the interrupt worker thread
2. **Clear handler registrations**: Removes all INTC and DMAC handlers
3. **Release blocked threads**: Forces all waiting threads to unblock by setting their `forceRelease` and `terminated` flags, then notifying condition variables
4. **Clear synchronization objects**: Notifies all semaphores and event flags to release waiters
5. **Clear alarms**: Removes all pending alarms and notifies the alarm worker thread

This ensures clean shutdown without deadlocks or hanging threads.

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:301-381]()

## Summary

The PS2Recomp syscall infrastructure provides a comprehensive emulation of PS2 operating system services. It implements over 100 syscalls across thread management, synchronization primitives, interrupt handling, timers, and file I/O. The implementation uses a host-threaded model where PS2 threads map to native threads, and PS2 synchronization primitives are backed by native mutexes and condition variables. The central dispatcher routes syscall numbers to category-specific handler functions, organized into separate implementation files for maintainability. Global state structures track all OS objects with proper mutex protection for thread safety.

---

# Page: Stub Handlers and Unimplemented Functions

# Stub Handlers and Unimplemented Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRuntime/src/lib/ps2_stubs.cpp](ps2xRuntime/src/lib/ps2_stubs.cpp)
- [ps2xRuntime/src/lib/ps2_syscalls.cpp](ps2xRuntime/src/lib/ps2_syscalls.cpp)

</details>



## Purpose and Scope

This document explains the stub handler system in ps2xRuntime, which provides placeholder implementations for PS2 library functions and system services that cannot be fully emulated or are not yet implemented. It covers the `TODO_NAMED` mechanism for tracking unimplemented function calls, the warning suppression system to prevent log spam, and how stub functions integrate with the recompiled code execution model.

For information about syscall dispatching and system services implementation, see [System Services and Syscalls](#6.3). For details on how recompiled code calls into the runtime, see [Runtime Core and R5900Context](#6.1).

---

## Stub System Overview

The stub system serves as a compatibility layer between recompiled PS2 code and the host runtime environment. When the recompiler encounters calls to PS2 library functions or system services that have no direct host equivalent, it generates calls to stub handlers rather than attempting to translate the implementation.

```mermaid
graph TB
    subgraph "Recompiled Code"
        RecompFunc["Recompiled Function<br/>func_ADDR_0x..."]
    end
    
    subgraph "ps2xRuntime"
        StubDispatch["Stub Dispatcher"]
        SyscallDispatch["dispatchNumericSyscall"]
        
        subgraph "ps2_stubs Namespace"
            LibcStubs["LIBC Stubs<br/>printf, malloc, etc."]
            PS2Stubs["PS2-Specific Stubs<br/>sceSif*, sceGs*, etc."]
            MiscStubs["Misc Stubs<br/>Game-specific"]
            TODOStub["TODO_NAMED<br/>Unimplemented Handler"]
        end
        
        subgraph "ps2_syscalls Namespace"
            ThreadSyscalls["Thread Management"]
            SemaSyscalls["Semaphore/EventFlag"]
            IOSyscalls["File I/O"]
            InterruptSyscalls["Interrupt Handlers"]
        end
    end
    
    RecompFunc -->|"Function Call"| StubDispatch
    RecompFunc -->|"syscall Instruction"| SyscallDispatch
    
    StubDispatch --> LibcStubs
    StubDispatch --> PS2Stubs
    StubDispatch --> MiscStubs
    StubDispatch --> TODOStub
    
    SyscallDispatch --> ThreadSyscalls
    SyscallDispatch --> SemaSyscalls
    SyscallDispatch --> IOSyscalls
    SyscallDispatch --> InterruptSyscalls
    SyscallDispatch -->|"Some syscalls"| PS2Stubs
    
    TODOStub -.->|"Warning Suppression"| WarningSystem["Warning Count Tracker"]
```

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:23-74](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:36-294]()

---

## Stub Function Categories

The runtime organizes stub handlers into several categories based on their purpose and origin:

| Category | Namespace | File Location | Purpose |
|----------|-----------|---------------|---------|
| LIBC Functions | `ps2_stubs` | `stubs/ps2_stubs_libc.inl` | Standard C library functions (printf, malloc, string functions) |
| PS2-Specific APIs | `ps2_stubs` | `stubs/ps2_stubs_ps2.inl` | PS2 SDK functions (sceSif*, sceGs*, scePad*) |
| Miscellaneous | `ps2_stubs` | `stubs/ps2_stubs_misc.inl` | Utility functions and game-specific helpers |
| Graphics Synthesizer | `ps2_stubs` | `stubs/ps2_stubs_gs.inl` | GS-related library functions |
| Game-Specific Stubs | `ps2_stubs` | `stubs/ps2_stubs_*.inl` | Per-game custom implementations (e.g., Resident Evil) |
| System Calls | `ps2_syscalls` | `syscalls/ps2_syscalls_*.inl` | Kernel services (threads, semaphores, interrupts, file I/O) |

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:25-30](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:36-299]()

---

## The TODO Mechanism for Unimplemented Functions

### TODO and TODO_NAMED Functions

When a stub function is not yet implemented, it calls `TODO_NAMED` to log the unimplemented call and return a safe error value. The `TODO` function is a convenience wrapper that delegates to `TODO_NAMED` with an "unknown" name.

```mermaid
graph TD
    RecompCode["Recompiled Code<br/>Calls Stub Function"]
    
    StubFunc["Stub Function<br/>Not Yet Implemented"]
    
    TODO["TODO()"]
    TODONamed["TODO_NAMED(name, rdram, ctx, runtime)"]
    
    CheckCount{"Warning Count<br/>< kMaxStubWarningsPerName?"}
    
    IncrementCount["Increment g_stubWarningCount[name]"]
    LogWarning["Log Warning Message:<br/>- Stub name<br/>- PC and RA registers<br/>- Argument registers<br/>- Stub number from $v0"]
    LogSuppression["Log Suppression Notice<br/>Once per stub"]
    SetError["setReturnS32(ctx, -1)"]
    
    RecompCode --> StubFunc
    StubFunc --> TODO
    TODO -->|"name = 'unknown'"| TODONamed
    StubFunc -.->|"Optional: Direct call"| TODONamed
    
    TODONamed --> IncrementCount
    IncrementCount --> CheckCount
    
    CheckCount -->|"Yes"| LogWarning
    CheckCount -->|"No, first time exceeded"| LogSuppression
    CheckCount -->|"No, already suppressed"| SetError
    
    LogWarning --> SetError
    LogSuppression --> SetError
```

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:32-72]()

### Implementation Details

The `TODO_NAMED` function provides detailed diagnostic information for debugging:

```
Warning: Unimplemented PS2 stub called. name=<function_name>
  PC=0x<program_counter>, RA=0x<return_address>
  Stub# guess (from $v0)=0x<stub_number>
  Args: $a0=0x<arg0>, $a1=0x<arg1>, $a2=0x<arg2>, $a3=0x<arg3>
```

The function extracts context from the R5900Context:
- **PC** (program counter): Current execution address
- **RA** (register 31): Return address of the caller
- **$v0** (register 2): Often contains a stub identifier or function number
- **$a0-$a3** (registers 4-7): Standard MIPS calling convention argument registers

After logging, the function sets the return value to `-1` (error) using `setReturnS32(ctx, -1)`, allowing the recompiled code to continue execution with an error indication rather than crashing.

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:37-72]()

---

## Warning Suppression System

### Purpose and Design

To prevent log spam when the same unimplemented stub is called repeatedly (e.g., in a game loop), the runtime implements a per-stub warning suppression mechanism.

```mermaid
graph TB
    subgraph "Thread-Safe Tracking"
        Mutex["g_stubWarningMutex"]
        CountMap["g_stubWarningCount<br/>std::unordered_map<std::string, uint32_t>"]
        Threshold["kMaxStubWarningsPerName<br/>Constant Threshold"]
    end
    
    subgraph "Call Sequence"
        Call1["First Call:<br/>callCount = 1"]
        Call2["Second Call:<br/>callCount = 2"]
        CallN["Nth Call:<br/>callCount = N"]
        CallThreshold["Threshold Call:<br/>callCount = kMax + 1"]
        CallAfter["Subsequent Calls:<br/>callCount > kMax + 1"]
    end
    
    subgraph "Logging Behavior"
        NormalLog["Log Full Warning"]
        SuppressionLog["Log 'Further calls suppressed' Message"]
        SilentReturn["Silent Return with -1"]
    end
    
    Call1 --> NormalLog
    Call2 --> NormalLog
    CallN --> NormalLog
    CallThreshold --> SuppressionLog
    CallAfter --> SilentReturn
    
    Mutex -->|"Protects"| CountMap
    CountMap -->|"Lookup by stub name"| Threshold
```

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:37-55]()

### Thread Safety

The warning suppression system uses a mutex (`g_stubWarningMutex`) to protect the shared `g_stubWarningCount` map from concurrent access. This ensures thread-safe operation when multiple PS2 threads (emulated as host threads) call unimplemented stubs simultaneously.

The typical suppression message appears after the threshold is exceeded:

```
Warning: Further calls to PS2 stub '<function_name>' are suppressed after <N> warnings
```

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:42-52]()

---

## Integration with Syscall Dispatcher

Some system calls that lack full implementation delegate to stub handlers. The `dispatchNumericSyscall` function routes syscall numbers to either implemented handlers or stub functions.

### Syscall-to-Stub Delegation Example

```mermaid
graph LR
    SyscallInstr["syscall Instruction<br/>in Recompiled Code"]
    
    Dispatcher["dispatchNumericSyscall<br/>(syscallNumber, rdram, ctx, runtime)"]
    
    SwitchCase["switch(syscallNumber)"]
    
    Implemented["Implemented Syscall<br/>e.g., CreateThread<br/>WaitSema<br/>FlushCache"]
    
    Delegated["Delegated to Stub<br/>e.g., sceSifDmaStat<br/>sceSifSetDma<br/>sceSifSetDChain"]
    
    StubHandler["ps2_stubs::sceSifDmaStat<br/>ps2_stubs::sceSifSetDma<br/>ps2_stubs::sceSifSetDChain"]
    
    ReturnTrue["return true;<br/>Syscall Handled"]
    ReturnFalse["return false;<br/>Unknown Syscall"]
    
    SyscallInstr --> Dispatcher
    Dispatcher --> SwitchCase
    
    SwitchCase -->|"case 0x20, 0x44, 0x64, ..."| Implemented
    SwitchCase -->|"case 0x76, 0x77, 0x78, ..."| Delegated
    SwitchCase -->|"default"| ReturnFalse
    
    Implemented --> ReturnTrue
    Delegated --> StubHandler
    StubHandler --> ReturnTrue
```

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:42-294]()

### Example Syscall Delegations

The following syscalls delegate to stub handlers instead of implementing full functionality:

| Syscall Number | Positive | Negative (Interrupt Context) | Stub Function | Purpose |
|----------------|----------|------------------------------|---------------|---------|
| 0x76 | Yes | Yes (-0x76) | `ps2_stubs::sceSifDmaStat` | Check SIF DMA transfer status |
| 0x77 | Yes | Yes (-0x77) | `ps2_stubs::sceSifSetDma` | Initiate SIF DMA transfer |
| 0x78 | Yes | Yes (-0x78) | `ps2_stubs::sceSifSetDChain` | Initiate SIF DMA chain transfer |

These syscalls interact with the Sub-System Interface (SIF), which handles communication between the Emotion Engine (EE) and the Input/Output Processor (IOP). Since full IOP emulation is not implemented, these calls route to stub handlers that provide minimal functionality or TODO placeholders.

**Sources:** [ps2xRuntime/src/lib/ps2_syscalls.cpp:276-287]()

---

## Stub Declaration and Registration

### Generated Stub Header

The recompiler generates `ps2_recompiled_stubs.h` containing declarations for all identified stub functions. These declarations follow a consistent signature:

```cpp
// Example stub declarations
void stub_function_name(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
```

The three parameters provide:
- **rdram**: Pointer to emulated PS2 memory for reading/writing guest data
- **ctx**: CPU context containing register state (GPRs, COP0/1/2, PC, etc.)
- **runtime**: Runtime environment for accessing services (memory management, threading, etc.)

### Stub Implementation Pattern

Stub implementations typically follow this pattern:

1. **Extract arguments** from R5900Context registers using helper functions
2. **Perform host-side operations** (if possible) or call `TODO_NAMED`
3. **Set return values** in R5900Context registers
4. **Update CPU state** if necessary (PC, status flags, etc.)

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:1-74](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:1-382]()

---

## Stub Helper Functions

The runtime provides helper functions for common stub operations, included from `stubs/helpers/ps2_stubs_helpers.inl`. These helpers abstract register access and type conversions:

| Category | Helper Functions | Purpose |
|----------|------------------|---------|
| Register Access | `getRegU32`, `getRegS32`, `getRegU64`, `getRegS64` | Read integer values from GPRs |
| Return Values | `setReturnU32`, `setReturnS32`, `setReturnU64`, `setReturnS64` | Write return values to $v0/$v1 |
| Memory Access | `readU32`, `readU64`, `writeU32`, `writeU64` | Access guest memory through rdram pointer |
| String Operations | `readString`, `translatePs2Path` | Handle PS2 string data and path conversion |
| Pointer Validation | `isValidGuestPtr`, `toHostPtr` | Convert and validate guest pointers |

These helpers ensure consistent behavior across all stub implementations and reduce code duplication.

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:21](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:29-34]()

---

## Warning Suppression State Management

The warning suppression system maintains global state that persists across the runtime lifetime:

```mermaid
graph TB
    subgraph "Global State Variables"
        Mutex["g_stubWarningMutex<br/>std::mutex"]
        CountMap["g_stubWarningCount<br/>std::unordered_map<std::string, uint32_t>"]
        Threshold["kMaxStubWarningsPerName<br/>Configuration Constant"]
    end
    
    subgraph "Lifecycle Events"
        Init["Runtime Initialization"]
        Execution["Execution Phase:<br/>Multiple Stub Calls"]
        Cleanup["Runtime Cleanup:<br/>notifyRuntimeStop()"]
    end
    
    subgraph "State Operations"
        IncrementOp["Increment Count:<br/>++g_stubWarningCount[name]"]
        QueryOp["Query Count:<br/>Check against threshold"]
        ClearOp["Clear State:<br/>Map remains allocated"]
    end
    
    Init -.->|"Implicit: Static initialization"| Mutex
    Init -.->|"Implicit: Static initialization"| CountMap
    
    Execution --> IncrementOp
    Execution --> QueryOp
    
    IncrementOp -->|"Thread-safe"| Mutex
    QueryOp -->|"Thread-safe"| Mutex
    
    Cleanup -.->|"No explicit cleanup<br/>for stub warning state"| ClearOp
```

The warning count map persists for the runtime lifetime and is not explicitly cleared during `notifyRuntimeStop()`, unlike other runtime state (threads, semaphores, event flags, etc.). This design is intentional: warning suppression tracks diagnostic behavior rather than emulation state.

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:37-55](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:301-381]()

---

## Practical Example: Stub Call Flow

The following diagram shows the complete flow when recompiled code calls an unimplemented library function:

```mermaid
sequenceDiagram
    participant RecompCode as "Recompiled Function"
    participant Runtime as "PS2Runtime"
    participant StubFunc as "Stub Function<br/>(Not Implemented)"
    participant TODO as "TODO_NAMED"
    participant Mutex as "g_stubWarningMutex"
    participant Logger as "std::cerr<br/>(Console Output)"
    participant Context as "R5900Context"
    
    RecompCode->>Runtime: "Call stub by function pointer"
    Runtime->>StubFunc: "Execute stub handler"
    StubFunc->>TODO: "TODO_NAMED('function_name', rdram, ctx, runtime)"
    
    TODO->>Mutex: "Lock mutex"
    TODO->>TODO: "Increment g_stubWarningCount['function_name']"
    TODO->>TODO: "Get call count for this stub"
    TODO->>Mutex: "Unlock mutex"
    
    alt "Call count <= kMaxStubWarningsPerName"
        TODO->>Context: "Extract PC, RA, $v0, $a0-$a3"
        TODO->>Logger: "Log full warning with context"
    else "Call count == kMaxStubWarningsPerName + 1"
        TODO->>Logger: "Log suppression notice"
    else "Call count > kMaxStubWarningsPerName + 1"
        TODO->>TODO: "Silent (no log output)"
    end
    
    TODO->>Context: "setReturnS32(ctx, -1)"
    TODO->>StubFunc: "Return"
    StubFunc->>Runtime: "Return to dispatcher"
    Runtime->>RecompCode: "Continue execution with error code"
```

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:32-72]()

---

## Summary

The stub handler system provides essential compatibility infrastructure for ps2xRuntime:

1. **Placeholder Implementations**: Stub functions provide minimal or no-op implementations for library functions that cannot be fully emulated
2. **Diagnostic Logging**: The `TODO_NAMED` mechanism logs unimplemented function calls with detailed context for debugging
3. **Warning Suppression**: Per-stub call counting prevents log spam while preserving diagnostic value
4. **Thread Safety**: Mutex protection ensures correct operation in multi-threaded execution
5. **Error Handling**: Stubs return safe error values (-1) to allow continued execution
6. **Hybrid Dispatch**: System calls can route to either full implementations or stub placeholders based on complexity

This design allows ps2xRuntime to execute PS2 binaries even when complete emulation is not possible, while providing clear diagnostics about missing functionality.

**Sources:** [ps2xRuntime/src/lib/ps2_stubs.cpp:1-74](), [ps2xRuntime/src/lib/ps2_syscalls.cpp:1-382]()

---

# Page: ELF Loading and Function Registration

# ELF Loading and Function Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)
- [ps2xRuntime/src/lib/ps2_runtime.cpp](ps2xRuntime/src/lib/ps2_runtime.cpp)

</details>



This document covers the ELF loading process and function registration system within ps2xRuntime. The system loads PS2 ELF executables into emulated memory, maps their segments to appropriate memory regions, and registers recompiled functions to enable execution dispatch.

## Overview

The ELF loading and function registration pipeline consists of four main phases:

1. **ELF Parsing**: Read and validate the ELF file structure (magic number, headers, segments)
2. **Segment Loading**: Map PT_LOAD segments to PS2 memory (RDRAM, scratchpad, etc.)
3. **Function Registration**: Register recompiled C++ functions with the runtime at their PS2 addresses
4. **Execution Dispatch**: Look up and execute registered functions based on program counter values

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:290-515](), [ps2xRuntime/include/ps2_runtime.h:362-369]()

## ELF File Structure

The runtime defines two key structures to parse PS2 ELF files: `ElfHeader` and `ProgramHeader`. These match the standard 32-bit ELF format used by PS2 executables.

### ELF Header Structure

| Field | Type | Description |
|-------|------|-------------|
| `magic` | `uint32_t` | Must be `0x464C457F` ("\x7FELF") |
| `elf_class` | `uint8_t` | Must be 1 (32-bit) |
| `endianness` | `uint8_t` | Must be 1 (little-endian) |
| `machine` | `uint16_t` | Must be 8 (EM_MIPS) |
| `type` | `uint16_t` | Must be 2 (ET_EXEC) |
| `entry` | `uint32_t` | Program entry point address |
| `phoff` | `uint32_t` | Program header table offset |
| `phnum` | `uint16_t` | Number of program headers |

### Program Header Structure

| Field | Type | Description |
|-------|------|-------------|
| `type` | `uint32_t` | Segment type (PT_LOAD = 1) |
| `offset` | `uint32_t` | File offset of segment data |
| `vaddr` | `uint32_t` | Virtual address to load segment |
| `paddr` | `uint32_t` | Physical address (ignored) |
| `filesz` | `uint32_t` | Size of segment in file |
| `memsz` | `uint32_t` | Size of segment in memory |
| `flags` | `uint32_t` | Segment flags (PF_X = 0x1 for executable) |

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:28-62]()

## ELF Loading Process

The `PS2Runtime::loadELF` method implements the complete ELF loading pipeline. The process validates the ELF structure, loads segments into appropriate memory regions, and configures the guest heap.

**ELF Loading Pipeline**
```mermaid
flowchart TD
    A["PS2Runtime::loadELF(elfPath)"] --> B["configureIoPathsFromElf()"]
    B --> C["Read ElfHeader"]
    C --> D{"Validate ELF"}
    
    D -->|Invalid| E["Return false"]
    D -->|Valid| F["Set m_cpuContext.pc = header.entry"]
    
    F --> G["For each Program Header"]
    G --> H{"ph.type == PT_LOAD?"}
    
    H -->|No| G
    H -->|Yes| I["translateAddress(ph.vaddr)"]
    
    I --> J{"Scratchpad or RDRAM?"}
    J -->|Scratchpad| K["Load to m_memory.getScratchpad()"]
    J -->|RDRAM| L["Load to m_memory.getRDRAM()"]
    
    K --> M["Copy ph.filesz bytes from file"]
    L --> M
    M --> N["Zero-fill remaining ph.memsz bytes"]
    
    N --> O{"ph.flags & PF_X?"}
    O -->|Yes| P["registerCodeRegion()"]
    O -->|No| G
    P --> G
    
    G --> Q["Calculate guest heap base"]
    Q --> R["applyGameOverrides()"]
    R --> S["Return true"]
```

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:290-515]()

### ELF Validation

The loading process performs extensive validation to ensure the ELF file is compatible:

| Check | Validation | Error Condition |
|-------|------------|-----------------|
| Magic number | `header.magic == 0x464C457F` | Invalid ELF file |
| Class/endianness | `elf_class == 1 && endianness == 1` | Not 32-bit little-endian |
| Machine/type | `machine == EM_MIPS && type == ET_EXEC` | Not MIPS executable |
| Program headers | `phoff + phnum * phentsize <= fileSize` | Headers out of range |
| Segment bounds | `offset + filesz <= fileSize` | Segment exceeds file |
| Memory bounds | `physAddr + memsz <= region_size` | Segment exceeds memory |

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:317-420]()

## Segment Mapping to Memory Regions

Segments are mapped to different PS2 memory regions based on their virtual addresses. The `PS2Memory::translateAddress` method converts virtual addresses to physical offsets.

**Memory Region Mapping**
```mermaid
graph TB
    A["ELF Segment vaddr"] --> B{"translateAddress()"}
    
    B --> C{"vaddr range?"}
    
    C -->|"0x00000000-0x01FFFFFF"| D["RDRAM (32MB)<br/>physAddr = vaddr & 0x01FFFFFF"]
    C -->|"0x70000000-0x70003FFF"| E["Scratchpad (16KB)<br/>physAddr = vaddr & 0x3FFF"]
    C -->|"0x80000000-0x81FFFFFF"| F["KSEG0 cached<br/>physAddr = vaddr & 0x01FFFFFF"]
    C -->|"0xA0000000-0xA1FFFFFF"| G["KSEG1 uncached<br/>physAddr = vaddr & 0x01FFFFFF"]
    C -->|Other| H["Throw exception"]
    
    D --> I["m_memory.getRDRAM() + physAddr"]
    E --> J["m_memory.getScratchpad() + physAddr"]
    F --> I
    G --> I
    
    I --> K["memcpy segment data"]
    J --> K
```

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:399-428]()

### Segment Loading Details

For each PT_LOAD segment, the loader:

1. **Translates address**: Converts `ph.vaddr` to physical address and determines target region (RDRAM or scratchpad)
2. **Validates bounds**: Ensures `physAddr + memsz` doesn't exceed region size
3. **Copies file data**: Reads `ph.filesz` bytes from file offset `ph.offset` to memory
4. **Zero-fills BSS**: Sets remaining `ph.memsz - ph.filesz` bytes to zero (for `.bss` sections)
5. **Registers code regions**: If `ph.flags & 0x1` (executable), calls `m_memory.registerCodeRegion(ph.vaddr, endAddr)`

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:430-464]()

### Guest Heap Configuration

After loading all segments, the runtime configures the guest heap allocator to start after the highest loaded RDRAM segment:

```
maxLoadedRdramEnd = max(segment ends in RDRAM)
paddedEnd = maxLoadedRdramEnd + kGuestHeapSafetyPad (0x1000)
suggestedHeapBase = align(paddedEnd, 16)
```

This ensures `guestMalloc()` allocations don't overwrite loaded code or data.

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:452-501]()

## Function Registration System

The `registerAllFunctions` function (generated by ps2xRecomp) registers all recompiled C++ functions with the runtime by calling `PS2Runtime::registerFunction` for each function.

### Registration API

The runtime provides three methods for function registration and lookup:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `registerFunction` | `void registerFunction(uint32_t address, RecompiledFunction func)` | Register a recompiled function at a PS2 address |
| `lookupFunction` | `RecompiledFunction lookupFunction(uint32_t address)` | Look up function by address, returns default error handler if not found |
| `hasFunction` | `bool hasFunction(uint32_t address) const` | Check if a function is registered at an address |

The `RecompiledFunction` type is defined as:
```cpp
using RecompiledFunction = void (*)(uint8_t *, R5900Context *, PS2Runtime *);
```

Each recompiled function receives RDRAM pointer, CPU context, and runtime instance.

Sources: [ps2xRuntime/include/ps2_runtime.h:365-369](), [ps2xRuntime/src/lib/ps2_runtime.cpp:572-600]()

### Internal Function Table

The runtime maintains an `std::unordered_map<uint32_t, RecompiledFunction>` called `m_functionTable` that maps PS2 addresses to function pointers. This provides O(1) lookup during execution dispatch.

**Function Registration and Lookup**
```mermaid
flowchart LR
    A["registerAllFunctions(runtime)"] --> B["runtime.registerFunction(0x00100000, func_ADDR_0x00100000)"]
    B --> C["m_functionTable[0x00100000] = func_ptr"]
    
    D["dispatchLoop()"] --> E["lookupFunction(ctx->pc)"]
    E --> F["m_functionTable.find(ctx->pc)"]
    F --> G{"Found?"}
    G -->|Yes| H["Return function pointer"]
    G -->|No| I["Return default error handler"]
    
    H --> J["fn(rdram, ctx, this)"]
    I --> K["Log error, requestStop()"]
```

Sources: [ps2xRuntime/include/ps2_runtime.h:486](), [ps2xRuntime/src/lib/ps2_runtime.cpp:572-600]()

## Execution Dispatch Model

After ELF loading and function registration, the runtime enters the main execution loop via `PS2Runtime::dispatchLoop`. This method continuously fetches the program counter (PC), looks up the corresponding function, and executes it.

### Dispatch Loop Implementation

The `dispatchLoop` method implements the core execution model:

```
while (!isStopRequested()) {
    pc = ctx->pc
    fn = lookupFunction(pc)
    fn(rdram, ctx, this)
    
    if (ctx->pc == 0) break
}
```

**Execution Dispatch Flow**
```mermaid
flowchart TD
    A["dispatchLoop(rdram, ctx)"] --> B["while !isStopRequested()"]
    B --> C["pc = ctx->pc"]
    C --> D["fn = lookupFunction(pc)"]
    
    D --> E["m_functionTable.find(pc)"]
    E --> F{"Function found?"}
    
    F -->|Yes| G["Return registered function"]
    F -->|No| H["Log warning<br/>Return default handler"]
    
    G --> I["fn(rdram, ctx, this)"]
    H --> J["Log error<br/>requestStop()"]
    
    I --> K{"ctx->pc == 0?"}
    K -->|Yes| L["Break loop"]
    K -->|No| B
    
    J --> L
```

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:1151-1191]()

### Function Execution Model

Each recompiled function receives three parameters:

1. `uint8_t *rdram`: Pointer to PS2 RDRAM for memory access
2. `R5900Context *ctx`: CPU context with all registers, PC, and coprocessor state
3. `PS2Runtime *runtime`: Runtime instance for system service calls

Functions execute their translated R5900 instructions and update `ctx->pc` to the next function address. The dispatch loop then fetches the next function and continues execution.

### Unregistered Address Handling

If `lookupFunction` cannot find a function for the current PC, it returns a default error handler that:

1. Logs an error with the PC value
2. Calls `runtime->requestStop()` to halt execution
3. Returns control to the dispatch loop, which exits

This prevents crashes when encountering unexpected code paths not covered by the recompiler.

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:582-600](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1151-1191]()

### PC Update and Control Flow

Recompiled functions handle control flow by updating `ctx->pc`:

- **Sequential execution**: `ctx->pc += 4` (next instruction)
- **Branch/jump**: `ctx->pc = target_address`
- **Function call**: Save `$ra`, set `ctx->pc = function_address`
- **Function return**: `ctx->pc = ctx->r[31]` (return address in $ra)

The dispatch loop automatically handles these transitions by looking up the new PC value after each function executes.

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:1151-1191]()

## Initialization Sequence

The complete initialization sequence integrates ELF loading, function registration, and execution dispatch:

| Step | Function Call | Action |
|------|---------------|--------|
| 1 | `runtime.initialize(title)` | Initialize PS2Memory, create Raylib window |
| 2 | `registerAllFunctions(runtime)` | Register all recompiled functions to `m_functionTable` |
| 3 | `runtime.loadELF(elfPath)` | Parse ELF, load segments, set `m_cpuContext.pc` |
| 4 | `runtime.run()` | Start `dispatchLoop` in game thread, render frames in main thread |

**Complete Initialization Flow**
```mermaid
flowchart TD
    A["main(argc, argv)"] --> B["Parse command line<br/>Get elfPath"]
    B --> C["PS2Runtime runtime"]
    C --> D["runtime.initialize(title)"]
    
    D --> E["m_memory.initialize()"]
    E --> F["InitWindow(640, 448, title)"]
    
    F --> G["registerAllFunctions(runtime)"]
    G --> H["Generated calls to<br/>runtime.registerFunction()"]
    H --> I["Populate m_functionTable"]
    
    I --> J["runtime.loadELF(elfPath)"]
    J --> K["Parse ElfHeader"]
    K --> L["Load PT_LOAD segments"]
    L --> M["Set m_cpuContext.pc = header.entry"]
    
    M --> N["runtime.run()"]
    N --> O["Start game thread<br/>dispatchLoop()"]
    O --> P["Main thread:<br/>Render frames with Raylib"]
```

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:275-288](), [ps2xRuntime/src/lib/ps2_runtime.cpp:290-515](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1344-1476]()

## System Integration

The function registration and execution system integrates with several other runtime components:

- **PS2Runtime**: Provides the execution environment and maintains the function registry
- **PS2Memory**: Manages memory state that functions access during execution  
- **System Services**: Handles cases where registered functions call system services or stubs

**Component Integration**
```mermaid
graph TB
    subgraph "Function Registration & Execution"
        A["registerAllFunctions()"]
        B["Function Registry"]
        C["Function Dispatch"]
    end
    
    subgraph "PS2Runtime Core"
        D["PS2Runtime"]
        E["R5900Context"]
        F["PS2Memory"]
    end
    
    subgraph "Generated Code"
        G["register_functions.cpp"]
        H["recompiled.cpp"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    
    G --> A
    H --> B
    
    I["main()"] --> A
    I --> D
```

This integration ensures that recompiled functions can execute with full access to the emulated PS2 hardware environment while maintaining proper isolation and state management.

Sources: [ps2xRuntime/src/main.cpp:1-2](), [ps2xRuntime/include/register_functions.h:4]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)
- [ps2xRuntime/src/lib/ps2_runtime.cpp](ps2xRuntime/src/lib/ps2_runtime.cpp)

</details>



## Purpose and Scope

This document describes the PS2 exception handling system implemented in ps2xRuntime. It covers how the runtime emulates the R5900 COP0 exception mechanism, including exception types, COP0 register manipulation, exception vector selection, and integration with memory operations and system instructions. For information about syscall dispatching, see [System Services and Syscalls](#6.3). For details on the runtime execution loop, see [Runtime Core and R5900Context](#6.1).

## Overview

The PS2Recomp runtime implements exception handling that mirrors the MIPS R5900 hardware behavior. When an exceptional condition occurs (such as an address error, integer overflow, or trap instruction), the runtime updates COP0 control registers, selects an appropriate exception vector, and redirects execution to allow guest exception handlers to process the condition. The implementation provides faithful emulation of PS2 exception semantics while operating within the host environment.

**Sources:** [ps2xRuntime/include/ps2_runtime.h:26-36](), [ps2xRuntime/src/lib/ps2_runtime.cpp:71-95]()

## Exception Types

The runtime defines eight primary exception types that correspond to R5900 hardware exceptions:

| Exception Type | Code | Enum Value | Triggered By |
|----------------|------|------------|--------------|
| TLB Refill | 0x02 | `EXCEPTION_TLB_REFILL` | TLB miss during address translation |
| Address Error (Load) | 0x04 | `EXCEPTION_ADDRESS_ERROR_LOAD` | Misaligned or invalid load address |
| Address Error (Store) | 0x05 | `EXCEPTION_ADDRESS_ERROR_STORE` | Misaligned or invalid store address |
| Syscall | 0x08 | `EXCEPTION_SYSCALL` | SYSCALL instruction execution |
| Breakpoint | 0x09 | `EXCEPTION_BREAKPOINT` | BREAK instruction execution |
| Reserved Instruction | 0x0A | `EXCEPTION_RESERVED_INSTRUCTION` | Invalid or unimplemented instruction |
| Integer Overflow | 0x0C | `EXCEPTION_INTEGER_OVERFLOW` | Arithmetic overflow in signed operations |
| Trap | 0x0D | `EXCEPTION_TRAP` | Trap instruction condition met |

Each exception code is stored in the COP0 Cause register's exception code field (bits 2-6) when the exception occurs.

**Sources:** [ps2xRuntime/include/ps2_runtime.h:26-36]()

## COP0 Exception Mechanism

```mermaid
graph TB
    Trigger["Exception Triggered"]
    SignalExc["SignalException(ctx, exceptionCode)"]
    CheckOverflow{"exceptionCode ==<br/>INTEGER_OVERFLOW?"}
    HandleOverflow["HandleIntegerOverflow(ctx)"]
    RaiseCop0["raiseCop0Exception(ctx, code, tlbRefill)"]
    
    UpdateEPC["cop0_epc = pc"]
    UpdateCause["cop0_cause = (cause & mask) | (code << 2)"]
    SetEXL["cop0_status |= EXL (0x00000002)"]
    SelectVector["vector = selectExceptionVector(ctx, tlbRefill)"]
    UpdatePC["pc = vector"]
    
    Trigger --> SignalExc
    SignalExc --> CheckOverflow
    CheckOverflow -->|"Yes"| HandleOverflow
    CheckOverflow -->|"No"| RaiseCop0
    HandleOverflow --> RaiseCop0
    
    RaiseCop0 --> UpdateEPC
    UpdateEPC --> UpdateCause
    UpdateCause --> SetEXL
    SetEXL --> SelectVector
    SelectVector --> UpdatePC
    
    style Trigger fill:#f9f9f9
    style SignalExc fill:#f9f9f9
    style RaiseCop0 fill:#f9f9f9
```

### COP0 Registers Modified During Exceptions

The exception mechanism updates three primary COP0 registers:

**cop0_epc (Exception Program Counter)**
- Stores the address where execution was interrupted
- Set to the current `pc` value when exception occurs
- Used by ERET instruction to return from exception handler

**cop0_cause (Cause Register)**
- Bits 2-6: Exception code (masked with `0x0000007Cu`)
- Bit 31: Branch Delay (BD) flag (currently unused in implementation)
- Preserves other bits during exception

**cop0_status (Status Register)**
- Bit 1: EXL (Exception Level) flag set to 1 during exception
- Bit 22: BEV (Bootstrap Exception Vector) determines vector selection
- Controls processor operating mode

**Sources:** [ps2xRuntime/include/ps2_runtime.h:84-107](), [ps2xRuntime/src/lib/ps2_runtime.cpp:88-95]()

## Exception Vector Selection

The runtime selects one of three exception vectors based on processor state:

```mermaid
flowchart TD
    Start["selectExceptionVector(ctx, tlbRefill)"]
    CheckBEV{"cop0_status &<br/>COP0_STATUS_BEV<br/>(0x00400000)"}
    CheckTLB{"tlbRefill == true?"}
    
    BootVector["Return EXCEPTION_VECTOR_BOOT<br/>(0xBFC00200)"]
    TLBVector["Return EXCEPTION_VECTOR_TLB_REFILL<br/>(0x80000000)"]
    GeneralVector["Return EXCEPTION_VECTOR_GENERAL<br/>(0x80000080)"]
    
    Start --> CheckBEV
    CheckBEV -->|"BEV set<br/>(bootstrap mode)"| BootVector
    CheckBEV -->|"BEV clear<br/>(normal mode)"| CheckTLB
    CheckTLB -->|"Yes"| TLBVector
    CheckTLB -->|"No"| GeneralVector
    
    style Start fill:#f9f9f9
    style BootVector fill:#f9f9f9
    style TLBVector fill:#f9f9f9
    style GeneralVector fill:#f9f9f9
```

**Exception Vectors:**
- **EXCEPTION_VECTOR_BOOT** (`0xBFC00200`): Used during early boot when BEV bit is set
- **EXCEPTION_VECTOR_TLB_REFILL** (`0x80000000`): Dedicated fast vector for TLB refill exceptions
- **EXCEPTION_VECTOR_GENERAL** (`0x80000080`): Standard vector for all other exceptions

The BEV bit is typically set during BIOS initialization and cleared after the system transitions to normal operation. In the runtime, `cop0_status` is initialized to `0x00000000` (BEV clear), assuming post-BIOS operation.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:71-86](), [ps2xRuntime/include/ps2_runtime.h:126-133]()

## Exception Handling Flow

```mermaid
sequenceDiagram
    participant Code as "Recompiled Code"
    participant Runtime as "PS2Runtime"
    participant Memory as "PS2Memory"
    participant Context as "R5900Context"
    
    Code->>Runtime: Store32(rdram, ctx, vaddr, value)
    Runtime->>Memory: write32(vaddr, value)
    
    alt Address Translation Fails
        Memory-->>Runtime: throw exception
        Runtime->>Runtime: SignalException(ctx, EXCEPTION_ADDRESS_ERROR_STORE)
        Runtime->>Runtime: raiseCop0Exception(ctx, 0x05, false)
        Runtime->>Context: cop0_epc = pc
        Runtime->>Context: cop0_cause = (cause & ~mask) | (0x05 << 2)
        Runtime->>Context: cop0_status |= EXL
        Runtime->>Runtime: vector = selectExceptionVector(ctx, false)
        Runtime->>Context: pc = vector (0x80000080)
        Runtime-->>Code: return (exception signaled)
        Note over Code,Context: PC now points to exception handler
    else Write Succeeds
        Memory-->>Runtime: success
        Runtime-->>Code: return
    end
```

The exception flow follows these steps:

1. **Exception Trigger**: An operation detects an exceptional condition
2. **SignalException**: The runtime's public exception interface is called
3. **Special Handling**: Integer overflow receives special treatment
4. **raiseCop0Exception**: Core exception logic executes:
   - Save current PC to `cop0_epc`
   - Update `cop0_cause` with exception code
   - Set EXL bit in `cop0_status`
   - Select appropriate exception vector
   - Update PC to vector address
5. **Dispatch Continues**: The dispatch loop fetches the exception handler function

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:602-612](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1258-1323]()

## Memory Access Exceptions

All load and store operations in the runtime are protected with exception handling. The `PS2Memory` subsystem throws C++ exceptions when address translation fails or accesses invalid regions, which the runtime catches and converts to PS2 exceptions.

### Load Operations

The runtime provides five load operations, each with exception protection:

- **Load8**: 8-bit unsigned load → `EXCEPTION_ADDRESS_ERROR_LOAD` on failure
- **Load16**: 16-bit unsigned load → `EXCEPTION_ADDRESS_ERROR_LOAD` on failure
- **Load32**: 32-bit unsigned load → `EXCEPTION_ADDRESS_ERROR_LOAD` on failure
- **Load64**: 64-bit unsigned load → `EXCEPTION_ADDRESS_ERROR_LOAD` on failure
- **Load128**: 128-bit SIMD load → `EXCEPTION_ADDRESS_ERROR_LOAD` on failure

All load operations return zero values when exceptions occur, preventing undefined behavior in the recompiled code.

### Store Operations

The runtime provides five store operations with exception protection:

- **Store8**: 8-bit store → `EXCEPTION_ADDRESS_ERROR_STORE` on failure
- **Store16**: 16-bit store → `EXCEPTION_ADDRESS_ERROR_STORE` on failure
- **Store32**: 32-bit store → `EXCEPTION_ADDRESS_ERROR_STORE` on failure
- **Store64**: 64-bit store → `EXCEPTION_ADDRESS_ERROR_STORE` on failure
- **Store128**: 128-bit SIMD store → `EXCEPTION_ADDRESS_ERROR_STORE` on failure

Store operations include optional tracing via `ps2TraceGuestWrite` before attempting the write, useful for debugging memory corruption.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:1193-1323](), [ps2xRuntime/include/ps2_runtime.h:402-412]()

## Arithmetic Exceptions

### Integer Overflow

The R5900 supports signed arithmetic overflow detection for specific instructions (ADD, SUB, ADDI). When overflow occurs in recompiled code, it calls `SignalException` with `EXCEPTION_INTEGER_OVERFLOW`.

The implementation provides special routing through `HandleIntegerOverflow`, which then invokes the standard `raiseCop0Exception` mechanism. This indirection allows for future extension of overflow handling if needed.

### Trap Instructions

Trap instructions (TEQ, TNE, TGE, etc.) conditionally raise exceptions when their comparison conditions are met. The runtime provides `handleTrap` which directly raises `EXCEPTION_TRAP` without condition checking—the recompiled code is responsible for evaluating trap conditions and calling this handler only when the trap should fire.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:602-612](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1339-1342](), [ps2xRuntime/src/lib/ps2_runtime.cpp:678-681]()

## TLB-Related Exceptions

The runtime implements four TLB manipulation instructions that can raise exceptions:

### TLBR (TLB Read)

The `handleTLBR` method reads a TLB entry at the index specified in `cop0_index` and updates COP0 registers:

```
Entry Fields → COP0 Registers:
- VPN (Virtual Page Number) → cop0_entryhi[31:12]
- PFN (Physical Frame Number) → cop0_entrylo0[25:6]
- Page Mask → cop0_pagemask[24:13]
- Valid bit → cop0_entrylo0[1]
```

Raises `EXCEPTION_RESERVED_INSTRUCTION` if the TLB read fails.

### TLBWI (TLB Write Indexed)

The `handleTLBWI` method writes a TLB entry at the index specified in `cop0_index`, reading values from COP0 registers:

```
COP0 Registers → Entry Fields:
- cop0_entryhi[31:12] → VPN
- cop0_entrylo0[25:6] → PFN
- cop0_pagemask[24:13] → Page Mask
- cop0_entrylo0[1] → Valid bit
```

Raises `EXCEPTION_RESERVED_INSTRUCTION` if the TLB write fails.

### TLBWR (TLB Write Random)

The `handleTLBWR` method writes a TLB entry at a pseudo-random index between `cop0_wired` and the TLB size. It implements R5900 random register semantics, decrementing after each use.

Raises `EXCEPTION_RESERVED_INSTRUCTION` if the TLB write fails or if no TLB entries exist.

### TLBP (TLB Probe)

The `handleTLBP` method searches the TLB for an entry matching the VPN in `cop0_entryhi`:

- **Match Found**: Updates `cop0_index[5:0]` with matching entry index, clears `cop0_index[31]`
- **No Match**: Sets probe failure bit `cop0_index[31] = 1`

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:683-764](), [ps2xRuntime/include/ps2_runtime.h:385-389]()

## System Instruction Exceptions

### Breakpoint Exception

The `handleBreak` method is invoked when a BREAK instruction executes. It raises `EXCEPTION_BREAKPOINT`, allowing debuggers or monitors to intercept execution at specific points. The BREAK instruction is commonly used for software breakpoints and debugging support.

### Syscall Exception

Syscall exceptions are handled through a separate path documented in [System Services and Syscalls](#6.3). The `handleSyscall` method dispatches to the syscall subsystem rather than invoking the standard exception mechanism, as most syscalls complete without transferring control to guest exception handlers.

### Reserved Instruction Exception

The `EXCEPTION_RESERVED_INSTRUCTION` type is raised when:
- TLB operations fail (TLBR, TLBWI, TLBWR)
- Unimplemented coprocessor instructions are encountered
- Invalid instruction encodings are detected

This exception type is primarily used for operations that are partially implemented or require guest-side handling.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:673-681](), [ps2xRuntime/include/ps2_runtime.h:381-389]()

## Integration with Dispatch Loop

The exception mechanism integrates seamlessly with the runtime dispatch loop. After an exception occurs:

1. The `pc` register points to the exception vector
2. The dispatch loop fetches the function at the exception vector address
3. The guest exception handler executes
4. The exception handler typically:
   - Examines `cop0_cause` to determine exception type
   - Saves additional processor state if needed
   - Processes the exception condition
   - Restores state
   - Executes ERET to return to `cop0_epc`

The runtime does not directly implement ERET—this is handled by recompiled code that clears the EXL bit and updates the PC from `cop0_epc`.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:1151-1191]()

## Exception State Summary

| COP0 Register | Field | Exception Behavior |
|---------------|-------|--------------------|
| `cop0_epc` | Full 32-bit | Stores interrupted PC value |
| `cop0_cause` | Bits 2-6 | Stores exception code (0x02-0x0D) |
| `cop0_cause` | Bit 31 | Branch Delay flag (currently unused) |
| `cop0_status` | Bit 1 (EXL) | Set to 1, marks exception level active |
| `cop0_status` | Bit 22 (BEV) | Determines exception vector selection |
| `cop0_badvaddr` | Full 32-bit | Bad address (not yet implemented in runtime) |

The runtime maintains full COP0 state in the `R5900Context` structure, allowing guest code to examine and modify exception state as needed.

**Sources:** [ps2xRuntime/include/ps2_runtime.h:84-107](), [ps2xRuntime/src/lib/ps2_runtime.cpp:71-95]()

---

# Page: Graphics and Frame Rendering

# Graphics and Frame Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRuntime/CMakeLists.txt](ps2xRuntime/CMakeLists.txt)
- [ps2xRuntime/src/lib/ps2_runtime.cpp](ps2xRuntime/src/lib/ps2_runtime.cpp)

</details>



## Purpose and Scope

This document describes the graphics rendering subsystem of PS2Recomp, which extracts framebuffer data from emulated PS2 memory and displays it on the host platform using Raylib. The system emulates Graphics Synthesizer (GS) register behavior to locate and interpret framebuffer data, then uploads it as a texture to a resizable window.

For information about the PS2 memory subsystem that stores framebuffer data, see [Memory Management](#6.2). For details on the runtime execution model that drives the rendering loop, see [Runtime Core and R5900Context](#6.1).

---

## Graphics Synthesizer (GS) Emulation Overview

The PlayStation 2 Graphics Synthesizer is a dedicated GPU with its own video RAM (VRAM) and register interface. PS2Recomp emulates GS registers to track framebuffer configuration without implementing full GS rendering capabilities. Instead, the system extracts the final framebuffer from memory and displays it directly.

The emulation strategy focuses on:
- **Register tracking**: Capturing writes to GS configuration registers (DISPFB, DISPLAY)
- **Framebuffer location**: Using register values to determine where in memory the visible buffer resides
- **Direct display**: Bypassing actual PS2 rendering by uploading framebuffer contents as a host texture

This approach allows games to run without full GPU emulation while still producing visual output.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:174-240]()

---

## GS Register Structure

The `GSRegisters` structure within `PS2Memory` stores the configuration state of emulated GS registers:

| Register | Type | Purpose |
|----------|------|---------|
| `dispfb1` | `uint64_t` | Display framebuffer 1 configuration (FBP, FBW, PSM) |
| `display1` | `uint64_t` | Display output 1 configuration (DW, DH) |

These registers are populated when the guest program writes to memory-mapped GS register addresses. The runtime reads them to determine framebuffer properties.

### DISPFB1 Register Fields

The DISPFB1 register (bits 0-31 of the 64-bit value) encodes framebuffer parameters:

| Field | Bits | Description |
|-------|------|-------------|
| FBP | 0-8 | Frame Buffer Pointer (base address in units of 2048 bytes) |
| FBW | 9-14 | Frame Buffer Width (width in units of 64 pixels) |
| PSM | 15-19 | Pixel Storage Mode (pixel format) |

### DISPLAY1 Register Fields

The DISPLAY1 register encodes output resolution:

| Field | Bits | Description |
|-------|------|-------------|
| DW | 32-43 | Display Width minus 1 (in pixels) |
| DH | 44-54 | Display Height minus 1 (in pixels) |

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:177-188]()

---

## Framebuffer Extraction Pipeline

```mermaid
flowchart TD
    Start["UploadFrame() Called"] --> ReadRegs["Read GS Registers"]
    ReadRegs --> ExtractDispFB["Extract DISPFB1 Fields<br/>FBP, FBW, PSM"]
    ExtractDispFB --> ExtractDisplay["Extract DISPLAY1 Fields<br/>DW, DH"]
    
    ExtractDisplay --> ValidateDims["Validate Dimensions<br/>Default to 640x448 if zero"]
    ValidateDims --> CheckPSM{"PSM == 0<br/>(PSMCT32)?"}
    
    CheckPSM -->|No| GenMagenta["Generate Magenta<br/>Placeholder Image"]
    CheckPSM -->|Yes| CalcBase["Calculate Base Address<br/>baseBytes = FBP * 2048"]
    
    CalcBase --> CalcStride["Calculate Stride<br/>strideBytes = FBW * 64 * 4"]
    CalcStride --> AllocScratch["Allocate Scratch Buffer<br/>640x448x4 bytes"]
    
    AllocScratch --> CopyLoop["For each scanline y:"]
    CopyLoop --> CalcSrcOff["srcOff = baseBytes + y * strideBytes"]
    CalcSrcOff --> CheckVRAM{"srcOff + width*4<br/><= GS_VRAM_SIZE?"}
    
    CheckVRAM -->|Yes| CopyVRAM["Copy from GSVRAM<br/>to scratch buffer"]
    CheckVRAM -->|No| CopyRDRAM["Copy from RDRAM<br/>(masked) to scratch"]
    
    CopyVRAM --> NextLine{"More lines?"}
    CopyRDRAM --> NextLine
    NextLine -->|Yes| CopyLoop
    NextLine -->|No| UpdateTex["UpdateTexture()<br/>Upload to Raylib"]
    
    GenMagenta --> UpdateTexEnd["UpdateTexture()<br/>Upload placeholder"]
    UpdateTex --> End["Return"]
    UpdateTexEnd --> End
    
    style Start fill:#e1f5ff
    style UpdateTex fill:#e1ffe1
    style GenMagenta fill:#ffe1e1
```

**Diagram: Framebuffer Extraction Process**

The `UploadFrame` function implements the extraction pipeline:

1. **Register Reading**: Reads `dispfb1` and `display1` from `GSRegisters` via `rt->memory().gs()`
2. **Field Extraction**: Decodes FBP, FBW, PSM, DW, DH using bitwise operations
3. **Dimension Validation**: Defaults to 640×448 if registers contain zero or exceed limits
4. **Format Checking**: Only supports PSMCT32 (PSM=0); displays magenta for unsupported formats
5. **Address Calculation**: Computes base address (`fbp * 2048`) and stride (`fbw * 64 * 4`)
6. **Memory Copying**: For each scanline, copies from either GSVRAM or RDRAM (fallback)
7. **Texture Upload**: Calls Raylib's `UpdateTexture` to upload the scratch buffer

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:174-240]()

---

## Memory Source Selection

The framebuffer can reside in two memory regions:

```mermaid
graph TB
    CalcAddr["Calculate Source Address<br/>srcOff = baseBytes + y * strideBytes"]
    
    CalcAddr --> CheckBounds{"srcOff + copyW<br/><= PS2_GS_VRAM_SIZE?"}
    
    CheckBounds -->|Yes| UseVRAM["Use GS VRAM<br/>gsvram + srcIdx"]
    CheckBounds -->|No| UseRDRAM["Use RDRAM (wrapped)<br/>rdram + (srcOff & PS2_RAM_MASK)"]
    
    UseVRAM --> Memcpy["memcpy to scratch buffer"]
    UseRDRAM --> Memcpy
    
    Memcpy --> Done["Continue to next scanline"]
```

**Diagram: Memory Source Selection Logic**

The system first attempts to read from GS VRAM, which has a dedicated 4MB region (`PS2_GS_VRAM_SIZE`). If the calculated address exceeds VRAM bounds, it falls back to reading from main RDRAM with address wrapping. This handles games that may render to main memory or have framebuffers that span regions.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:220-237]()

---

## Pixel Format Support

Currently, PS2Recomp only supports **PSMCT32** (Pixel Storage Mode Color True 32-bit, PSM=0):

| PSM Value | Format | Support Status |
|-----------|--------|----------------|
| 0x00 | PSMCT32 (32-bit RGBA) | ✅ Supported |
| 0x02 | PSMCT16 (16-bit) | ❌ Unsupported (magenta placeholder) |
| 0x0A | PSMCT16S (16-bit swizzled) | ❌ Unsupported (magenta placeholder) |
| Others | Various formats | ❌ Unsupported (magenta placeholder) |

When an unsupported format is detected, the system generates a solid magenta (255, 0, 255) placeholder image to indicate the issue visually without crashing.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:203-210]()

---

## Raylib Integration

```mermaid
graph TB
    Init["initialize() Called"] --> SetFlags["SetConfigFlags()<br/>FLAG_WINDOW_RESIZABLE"]
    SetFlags --> InitWin["InitWindow()<br/>640x448, title"]
    InitWin --> SetFPS["SetTargetFPS(60)"]
    
    Run["run() Called"] --> GenBlank["GenImageColor()<br/>640x448, BLANK"]
    GenBlank --> LoadTex["LoadTextureFromImage()<br/>Create frameTex"]
    LoadTex --> UnloadImg["UnloadImage()<br/>Free image data"]
    
    UnloadImg --> GameLoop["Main Render Loop"]
    
    GameLoop --> Upload["UploadFrame()<br/>Extract from PS2 memory"]
    Upload --> BeginDraw["BeginDrawing()"]
    BeginDraw --> Clear["ClearBackground(BLACK)"]
    Clear --> DrawTex["DrawTexture(frameTex, 0, 0)"]
    DrawTex --> EndDraw["EndDrawing()"]
    
    EndDraw --> CheckClose{"WindowShouldClose()?"}
    CheckClose -->|No| CheckFinish{"Game thread<br/>finished?"}
    CheckClose -->|Yes| Cleanup
    
    CheckFinish -->|No| GameLoop
    CheckFinish -->|Yes| Cleanup["UnloadTexture()<br/>CloseWindow()"]
    
    style Init fill:#e1f5ff
    style GameLoop fill:#fff4e1
    style Upload fill:#e1ffe1
```

**Diagram: Raylib Lifecycle and Integration**

### Window Initialization

The `initialize` method creates the Raylib window with these settings:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Width | 640 | Default PS2 framebuffer width |
| Height | 448 | Default PS2 framebuffer height |
| Flags | `FLAG_WINDOW_RESIZABLE` | Allow user to resize window |
| Target FPS | 60 | Match PS2 NTSC refresh rate |

### Texture Management

The system maintains a single `Texture2D` object (`frameTex`) that persists across frames:

1. **Creation**: A blank 640×448 RGBA texture is allocated at startup
2. **Update**: `UpdateTexture` overwrites texture data with new framebuffer content each frame
3. **Rendering**: `DrawTexture` displays the texture at position (0, 0) with white tint
4. **Cleanup**: `UnloadTexture` frees GPU resources on shutdown

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:275-288](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1357-1360](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1422-1427](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1466-1467]()

---

## Main Rendering Loop

The `run` method implements the rendering loop on the main thread while CPU emulation runs on a separate thread:

```mermaid
sequenceDiagram
    participant Main as Main Thread<br/>(run)
    participant Game as Game Thread<br/>(dispatchLoop)
    participant Raylib
    participant Memory as PS2Memory
    
    Main->>Game: Start game thread
    Game->>Game: Execute recompiled functions
    
    loop Every frame (60 FPS)
        Main->>Main: Check tick counter
        
        alt tick % 120 == 0
            Main->>Game: Read debug PC/RA/SP/GP
            Main->>Main: Log active threads and state
        end
        
        alt tick % 600 == 0
            Main->>Memory: Read DMA/GIF/GS/VIF counters
            Main->>Main: Log hardware activity
        end
        
        Main->>Memory: UploadFrame(frameTex)
        Memory->>Memory: Extract framebuffer from VRAM/RDRAM
        Memory->>Raylib: UpdateTexture(scratch buffer)
        
        Main->>Raylib: BeginDrawing()
        Main->>Raylib: ClearBackground(BLACK)
        Main->>Raylib: DrawTexture(frameTex, 0, 0)
        Main->>Raylib: EndDrawing()
        
        Main->>Raylib: WindowShouldClose()?
        
        alt Window closed or game finished
            Main->>Main: Break loop
        end
    end
    
    Main->>Game: requestStop()
    Game->>Game: Exit dispatch loop
    Main->>Game: Join thread (2s timeout)
    Main->>Raylib: UnloadTexture()
    Main->>Raylib: CloseWindow()
```

**Diagram: Rendering Loop Sequence**

### Threading Model

The rendering system uses a two-thread architecture:

| Thread | Purpose | Implementation |
|--------|---------|----------------|
| Main Thread | Raylib rendering loop, window management | `run()` method |
| Game Thread | CPU emulation via `dispatchLoop` | Spawned thread in `run()` |

The threads communicate through atomic variables:
- `m_debugPc`, `m_debugRa`, `m_debugSp`, `m_debugGp`: CPU state snapshots
- `m_stopRequested`: Shutdown coordination
- `g_activeThreads`: Active worker thread counter
- `gameThreadFinished`: Game thread completion flag

### Diagnostics and Logging

The rendering loop periodically logs system state:

| Interval | Data Logged |
|----------|-------------|
| Every 120 frames (~2 seconds) | Active threads, PC, RA, SP, GP registers |
| Every 600 frames (~10 seconds) | DMA starts, GIF copies, GS writes, VIF writes |

This provides visibility into both CPU execution progress and hardware subsystem activity without overwhelming the console.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:1344-1476]()

---

## Framebuffer Constants

The system defines several constants for default framebuffer configuration:

| Constant | Value | Description |
|----------|-------|-------------|
| `FB_WIDTH` | 640 | Default framebuffer width (NTSC) |
| `FB_HEIGHT` | 448 | Default framebuffer height (NTSC) |
| `DEFAULT_FB_SIZE` | 1,146,880 | Width × Height × 4 bytes (RGBA32) |
| `DEFAULT_FB_ADDR` | Calculated | Default location at end of RAM minus size and padding |

The default framebuffer address is placed near the end of PS2's 32MB RAM to avoid conflicts with loaded ELF segments, leaving 64KB padding for safety.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:24-27]()

---

## Build Configuration

Raylib is integrated as a CMake dependency using `FetchContent`:

```cmake
FetchContent_Declare(
    raylib
    GIT_REPOSITORY "https://github.com/raysan5/raylib.git"
    GIT_TAG "5.5"
    GIT_PROGRESS TRUE
)
FetchContent_MakeAvailable(raylib)
```

The `ps2_runtime` static library links against Raylib, and example executables transitively receive the dependency. On Windows (MSVC), the build uses `/FORCE:MULTIPLE` to resolve symbol conflicts between WinAPI and Raylib (both define `CloseWindow`).

**Sources:** [ps2xRuntime/CMakeLists.txt:13-19](), [ps2xRuntime/CMakeLists.txt:54](), [ps2xRuntime/CMakeLists.txt:61-64]()

---

## Limitations and Future Work

Current graphics emulation limitations:

1. **Format Support**: Only PSMCT32 is implemented; other pixel formats display as magenta
2. **Field Rendering**: No support for interlaced field modes (only progressive)
3. **Multiple Framebuffers**: Only DISPFB1/DISPLAY1 are read; second framebuffer ignored
4. **Texture Uploads**: Direct GS texture uploads are not visualized
5. **Geometry Rendering**: No actual 3D rendering occurs; only final framebuffer extraction

These limitations reflect the project's static recompilation approach, which prioritizes execution correctness over full hardware emulation. Games that rely heavily on mid-frame updates or complex GS features may not render correctly.

**Sources:** [ps2xRuntime/src/lib/ps2_runtime.cpp:203-210]()

---

# Page: Build System and Testing

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [ps2xAnalyzer/CMakeLists.txt](ps2xAnalyzer/CMakeLists.txt)
- [ps2xTest/CMakeLists.txt](ps2xTest/CMakeLists.txt)
- [ps2xTest/src/main.cpp](ps2xTest/src/main.cpp)
- [ps2xTest/src/ps2_recompiler_tests.cpp](ps2xTest/src/ps2_recompiler_tests.cpp)

</details>



This document covers the CMake-based build system, CI/CD pipeline, and comprehensive testing infrastructure for PS2Recomp. The build system supports multiple platforms (Linux, Windows, ARM64) with automated testing and continuous integration.

Related pages: [ps2xAnalyzer: ELF Analysis and Configuration](#4), [ps2xRecomp: Static Recompilation System](#5), [ps2xRuntime: Execution Environment](#6).

## Build System Overview

PS2Recomp uses CMake 3.21+ with a multi-project structure. Each subsystem (`ps2xRecomp`, `ps2xRuntime`, `ps2xAnalyzer`, `ps2xTest`) has its own CMakeLists.txt. The build system enforces C++20 compliance and supports x86/x64 with SSE4.1 optimizations and ARM64 via sse2neon translation layer.

```mermaid
graph TB
    Root["CMakeLists.txt<br/>Root Project"] --> Recomp["ps2xRecomp/<br/>CMakeLists.txt"]
    Root --> Runtime["ps2xRuntime/<br/>CMakeLists.txt"]
    Root --> Analyzer["ps2xAnalyzer/<br/>CMakeLists.txt"]
    Root --> Test["ps2xTest/<br/>CMakeLists.txt"]
    
    Recomp --> RecompLib["ps2_recomp_lib<br/>(Static Library)"]
    Recomp --> RecompExe["ps2_recomp<br/>(Executable)"]
    
    Runtime --> RuntimeLib["ps2_runtime<br/>(Static Library)"]
    Runtime --> Runner["ps2EntryRunner<br/>(Executable)"]
    
    Analyzer --> AnalyzerLib["ps2_analyzer_lib<br/>(Static Library)"]
    Analyzer --> AnalyzerExe["ps2_analyzer<br/>(Executable)"]
    
    Test --> TestExe["ps2x_tests<br/>(Executable)"]
    
    RecompLib --> AnalyzerLib
    RecompLib --> TestExe
    AnalyzerLib --> TestExe
    RuntimeLib --> TestExe
```

**Project Structure and Build Targets**

The root CMakeLists.txt detects ARM64 platforms and configures sse2neon automatically. Each subsystem produces library and/or executable targets with appropriate linkage.

Sources: [CMakeLists.txt:1-52](), [ps2xTest/CMakeLists.txt:1-34](), [ps2xAnalyzer/CMakeLists.txt:1-35]()

## Dependencies Management

The project manages external dependencies through different mechanisms depending on the component requirements.

### External Library Dependencies

| Library | Version | Usage | Fetch Method |
|---------|---------|-------|--------------|
| raylib | 5.5 | Graphics and windowing for runtime | FetchContent from GitHub |
| fmt | Latest | String formatting for analyzer | find_package (system) |

The `ps2xRuntime` subsystem uses FetchContent to automatically download and build raylib:

```cmake
FetchContent_Declare(
    raylib
    GIT_REPOSITORY "https://github.com/raysan5/raylib.git"
    GIT_TAG "5.5"
    GIT_PROGRESS TRUE
)
```

### Internal Component Dependencies

```mermaid
graph LR
    A["ps2_recomp"] --> B["ps2_analyzer"]
    C["ps2_runtime"] --> D["ps2EntryRunner"]
    
    subgraph "ps2xRecomp Headers"
        E["include/"]
    end
    
    subgraph "ps2xRuntime Headers"  
        F["include/"]
    end
    
    E --> B
    F --> D
    
    G["raylib"] --> C
    G --> D
    H["fmt::fmt"] --> B
```

**Internal Dependencies Flow**

Sources: [ps2xRuntime/CMakeLists.txt:33-39](), [ps2xAnalyzer/CMakeLists.txt:13-21]()

## Build Targets and Components

### ps2xRuntime Build Targets

The runtime subsystem produces two primary build artifacts:

**ps2_runtime Static Library**:
- Source files: `ps2_memory.cpp`, `ps2_runtime.cpp`, `ps2_stubs.cpp`, `ps2_syscalls.cpp`
- Provides core runtime functionality for executing recompiled PS2 code
- Links privately with raylib for system services

**ps2EntryRunner Executable**:
- Source files: `register_functions.cpp`, `main.cpp`
- Main executable that loads and runs recompiled PS2 applications
- Links with both `ps2_runtime` library and raylib

### ps2xAnalyzer Build Targets

**ps2_analyzer Executable**:
- Sources discovered via `GLOB_RECURSE` pattern matching in `src/` directory
- Command-line tool for analyzing PS2 ELF binaries
- Links with `fmt::fmt` for output formatting and `ps2_recomp` for ELF parsing

```mermaid
graph TB
    subgraph "Build Targets"
        A["ps2_runtime.a"] --> B["ps2EntryRunner"]
        C["ps2_analyzer"] 
        D["ps2_recomp.a"] --> C
    end
    
    subgraph "Source Files"
        E["ps2_memory.cpp"] --> A
        F["ps2_runtime.cpp"] --> A  
        G["ps2_stubs.cpp"] --> A
        H["ps2_syscalls.cpp"] --> A
        I["register_functions.cpp"] --> B
        J["main.cpp"] --> B
        K["src/*.cpp (GLOB)"] --> C
    end
    
    subgraph "External Links"
        L["raylib"] --> A
        L --> B
        M["fmt::fmt"] --> C
    end
```

**Build Targets and Source Mapping**

Sources: [ps2xRuntime/CMakeLists.txt:21-31](), [ps2xAnalyzer/CMakeLists.txt:7-11]()

## Configuration Requirements

### Compiler Requirements

All subsystems enforce consistent compilation standards:

- **CMake Version**: 3.20 minimum required
- **C++ Standard**: C++20 with `CMAKE_CXX_STANDARD_REQUIRED ON`
- **Language Support**: C++ only (no C sources)

### Build Configuration Options

The build system configures external dependencies with specific options to minimize build scope:

```cmake
set(BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(BUILD_GAMES OFF CACHE BOOL "" FORCE)
```

These settings disable unnecessary raylib components during the FetchContent build process.

Sources: [ps2xRuntime/CMakeLists.txt:5-6](), [ps2xRuntime/CMakeLists.txt:10-11](), [ps2xAnalyzer/CMakeLists.txt:4-5]()

## Build Process Workflow

### Development Build Process

```mermaid
flowchart TD
    A["mkdir build && cd build"] --> B["cmake .."]
    B --> C["make/ninja build"]
    C --> D["FetchContent Downloads"]
    D --> E["raylib Build"]
    E --> F["ps2_runtime Library Build"]
    F --> G["ps2EntryRunner Executable"]
    
    B --> H["fmt Package Discovery"]
    H --> I["ps2_recomp Dependency"]
    I --> J["ps2_analyzer Executable"]
    
    subgraph "Parallel Build Paths"
        direction TB
        F --> G
        I --> J
    end
```

**Standard Build Workflow**

### Installation Targets

The build system provides installation rules for distributing built components:

**ps2xRuntime Installation**:
- Library files installed to `lib/` destination
- Header files from `include/` installed to system include path

**ps2xAnalyzer Installation**:
- Executable installed to `bin/` destination for command-line access

Sources: [ps2xRuntime/CMakeLists.txt:41-48](), [ps2xAnalyzer/CMakeLists.txt:23-25]()

## Build Artifacts and Output Structure

### Generated Build Artifacts

The build system is configured to avoid common build artifacts through `.gitignore` patterns:

| Artifact Type | Pattern | Description |
|---------------|---------|-------------|
| Build directories | `/bin/`, `/intermediate/`, `build/`, `out/` | Compiled binaries and intermediate files |
| IDE files | `.vs/`, `.vscode/` | Visual Studio and VSCode configuration |
| Executable files | `*.exe` | Windows executables |
| Linker artifacts | `*.ilk`, `*.exp` | Incremental link files and export files |
| Log files | `*.log`, `*.tlog` | Build and link logs |

Sources: [.gitignore:1-13]()

---

# Page: Build Configuration and Dependencies

# Build Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [ps2xAnalyzer/CMakeLists.txt](ps2xAnalyzer/CMakeLists.txt)
- [ps2xRuntime/CMakeLists.txt](ps2xRuntime/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the build system configuration for PS2Recomp, including CMake structure, external dependencies, and platform-specific compilation settings. It covers how the project is configured to build across multiple platforms (Linux, Windows, macOS) and architectures (x86/x64, ARM64), and how external libraries are integrated. For information about the CI/CD pipeline that builds these configurations, see [CI/CD Pipeline](#7.2). For details about the testing framework that validates builds, see [Testing Framework](#7.3).

---

## CMake Project Structure

PS2Recomp uses a hierarchical CMake configuration with a root project and four subprojects:

- **Root Project** (`PS2 Retro X`): Manages ARM64 detection and sse2neon integration
- **ps2xRecomp** (ps2_recomp_lib, ps2_recomp): Static recompiler library and executable
- **ps2xAnalyzer** (ps2_analyzer_lib, ps2_analyzer): ELF analysis library and executable
- **ps2xRuntime** (ps2_runtime, ps2EntryRunner): Execution runtime library and demo runner
- **ps2xTest** (ps2x_tests): Unit test executable

### CMake Requirements

The project requires CMake 3.20 or higher for most subprojects, with the root project requiring 3.21 [CMakeLists.txt:1]().

**Sources:** [CMakeLists.txt:1-7](), [ps2xRuntime/CMakeLists.txt:1-7](), [ps2xAnalyzer/CMakeLists.txt:1-5]()

### Build Target Dependency Graph

```mermaid
graph TB
    subgraph "External Libraries"
        ELFIO["ELFIO<br/>(header-only)"]
        Rabbitizer["Rabbitizer<br/>(submodule)"]
        toml11["toml11<br/>(header-only)"]
        fmt["fmt<br/>(library)"]
        raylib["raylib<br/>(FetchContent)"]
        sse2neon["sse2neon<br/>(FetchContent, ARM64 only)"]
    end
    
    subgraph "ps2xRecomp Targets"
        ps2_recomp_lib["ps2_recomp_lib<br/>(STATIC)"]
        ps2_recomp["ps2_recomp<br/>(EXECUTABLE)"]
    end
    
    subgraph "ps2xAnalyzer Targets"
        ps2_analyzer_lib["ps2_analyzer_lib<br/>(STATIC)"]
        ps2_analyzer["ps2_analyzer<br/>(EXECUTABLE)"]
    end
    
    subgraph "ps2xRuntime Targets"
        ps2_runtime["ps2_runtime<br/>(STATIC)"]
        ps2EntryRunner["ps2EntryRunner<br/>(EXECUTABLE)"]
    end
    
    subgraph "ps2xTest Targets"
        ps2x_tests["ps2x_tests<br/>(EXECUTABLE)"]
    end
    
    ELFIO --> ps2_recomp_lib
    ELFIO --> ps2_analyzer_lib
    Rabbitizer --> ps2_recomp_lib
    toml11 --> ps2_recomp_lib
    toml11 --> ps2_analyzer_lib
    fmt --> ps2_recomp_lib
    fmt --> ps2_analyzer_lib
    
    raylib --> ps2_runtime
    raylib --> ps2EntryRunner
    
    sse2neon -.->|ARM64 only| ps2_recomp_lib
    sse2neon -.->|ARM64 only| ps2_runtime
    
    ps2_recomp_lib --> ps2_recomp
    ps2_recomp_lib --> ps2_analyzer_lib
    ps2_analyzer_lib --> ps2_analyzer
    
    ps2_runtime --> ps2EntryRunner
    
    ps2_recomp_lib --> ps2x_tests
    ps2_analyzer_lib --> ps2x_tests
    ps2_runtime --> ps2x_tests
```

**Sources:** [CMakeLists.txt:46-51](), [ps2xAnalyzer/CMakeLists.txt:11-28](), [ps2xRuntime/CMakeLists.txt:21-59]()

---

## External Dependencies

### Dependency Acquisition Methods

PS2Recomp uses three methods to acquire external libraries:

| Dependency | Method | Version/Tag | Location |
|------------|--------|-------------|----------|
| ELFIO | Header-only (submodule) | N/A | `external/elfio` |
| Rabbitizer | Compiled (submodule) | N/A | `external/rabbitizer` |
| toml11 | Header-only (submodule) | N/A | `external/toml11` |
| fmt | Compiled (submodule) | N/A | `external/fmt` |
| raylib | FetchContent | 5.5 | Downloaded at configure time |
| sse2neon | FetchContent (ARM64 only) | v1.9.1 | Downloaded at configure time |

**Sources:** [ps2xRuntime/CMakeLists.txt:8-19](), [CMakeLists.txt:13-20](), [.github/workflows/build.yml:15-17]()

### ELFIO - ELF Parsing

ELFIO is a header-only C++ library for reading and generating ELF (Executable and Linkable Format) files. It is used by both the analyzer and recompiler to parse PS2 ELF binaries, extract sections, symbols, relocations, and program headers.

**Usage Locations:**
- `ElfAnalyzer` class for initial ELF structure analysis
- `PS2Recompiler` class for loading ELF data during recompilation
- `PS2Runtime` class for loading ELF files into guest memory

**Sources:** Documentation inference from architecture diagrams

### Rabbitizer - MIPS Disassembly

Rabbitizer provides MIPS instruction disassembly capabilities. It is integrated as a compiled submodule and used by the recompiler for initial instruction analysis before the custom R5900 decoder takes over.

**Usage Locations:**
- Initial instruction identification in `R5900Decoder`
- Validation and cross-checking of decoded instructions

**Sources:** Documentation inference from architecture diagrams

### toml11 - Configuration Parsing

toml11 is a header-only C++11 TOML parser used to read the `config.toml` file that drives the recompilation process. It parses stub definitions, skip lists, and patch specifications.

**Usage Locations:**
- `ElfAnalyzer` for generating initial TOML configuration
- `PS2Recompiler` for loading configuration before recompilation

**Sources:** Documentation inference from architecture diagrams

### fmt - String Formatting

fmt is a modern C++ formatting library that provides fast, type-safe string formatting. It is used extensively for generating C++ source code and logging.

**Usage Locations:**
- `CodeGenerator` for emitting C++ function implementations
- Configuration output in `ElfAnalyzer`
- Debug logging throughout the codebase

**Sources:** Documentation inference from architecture diagrams

### raylib - Graphics and Windowing

raylib is a simple, easy-to-use game programming library that provides windowing and graphics capabilities. It is acquired via CMake FetchContent and used exclusively by the runtime for display output.

**Configuration:**
```cmake
FetchContent_Declare(
    raylib
    GIT_REPOSITORY "https://github.com/raysan5/raylib.git"
    GIT_TAG "5.5"
    GIT_PROGRESS TRUE
)
```

The runtime disables raylib's example and game builds to reduce compilation time:
```cmake
set(BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(BUILD_GAMES OFF CACHE BOOL "" FORCE)
```

**Usage Locations:**
- `PS2Runtime` for window creation and frame presentation
- Graphics Synthesizer emulation for framebuffer display

**Sources:** [ps2xRuntime/CMakeLists.txt:8-19]()

### sse2neon - ARM64 SIMD Translation

sse2neon is a header-only library that translates x86 SSE intrinsics to ARM NEON instructions. It is conditionally included when building for ARM64 architectures (arm64, aarch64, ARM64).

**ARM64 Detection Logic:**
```cmake
if(CMAKE_SYSTEM_PROCESSOR MATCHES "arm64|aarch64|ARM64")
    FetchContent_Declare(
        sse2neon
        GIT_REPOSITORY https://github.com/DLTcollab/sse2neon.git
        GIT_TAG v1.9.1
        GIT_SHALLOW TRUE
    )
    include_directories(${sse2neon_SOURCE_DIR})
    add_compile_definitions(USE_SSE2NEON)
endif()
```

**Platform-Specific ARM64 Flags:**

| Platform | Compiler Flags | Note |
|----------|----------------|------|
| macOS ARM64 | Default | Optimal defaults used |
| Windows ARM64 (MSVC) | Default | Optimal defaults used |
| Linux ARM64 | `-march=armv8-a+fp+simd` | NEON explicitly enabled |
| Linux ARM64 (extended) | `-march=armv8-a+fp+simd+crypto+crc` | If compiler supports |

**Sources:** [CMakeLists.txt:9-43]()

---

## Platform-Specific Configuration

### Build Matrix

The CI/CD system validates builds across multiple platform and compiler combinations:

```mermaid
graph LR
    subgraph "Linux Builds"
        GCC["GCC<br/>-msse4.1"]
        Clang["Clang<br/>-msse4.1"]
    end
    
    subgraph "Windows Builds"
        MSVC["MSVC x64<br/>Default flags"]
    end
    
    subgraph "ARM64 Builds"
        macOS_ARM["macOS ARM64<br/>Default flags"]
        Linux_ARM["Linux ARM64<br/>-march=armv8-a+fp+simd"]
        Win_ARM["Windows ARM64<br/>Default flags"]
    end
    
    sse2neon_include["sse2neon header<br/>USE_SSE2NEON defined"]
    
    macOS_ARM --> sse2neon_include
    Linux_ARM --> sse2neon_include
    Win_ARM --> sse2neon_include
```

**Sources:** [.github/workflows/build.yml:6-11](), [.github/workflows/build.yml:41-49](), [CMakeLists.txt:9-43]()

### x86/x64: SSE4.1 Optimizations

On x86/x64 platforms, the build system explicitly enables SSE4.1 instructions for vector operations, which are critical for efficient R5900 emulation (the PS2's CPU has 128-bit vector registers).

**Linux Configuration:**
```bash
cmake -S . -B build -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_C_FLAGS=-msse4.1 \
  -DCMAKE_CXX_FLAGS=-msse4.1
```

These flags ensure the compiler can generate optimal code for:
- 128-bit GPR operations in `R5900Context`
- MMI (Multimedia Instructions) emulation
- VU0 vector register operations

**Sources:** [.github/workflows/build.yml:33]()

### ARM64: sse2neon Translation Layer

For ARM64 platforms, the build system automatically detects the architecture and includes sse2neon, which provides API-compatible translations of SSE intrinsics to NEON instructions.

**Detection and Setup Flow:**

```mermaid
flowchart TD
    Start["CMake Configure"] --> Detect{"CMAKE_SYSTEM_PROCESSOR<br/>matches ARM64?"}
    
    Detect -->|No| x86["Use native SSE4.1<br/>-msse4.1 flag"]
    
    Detect -->|Yes| FetchSSE2NEON["FetchContent: sse2neon v1.9.1"]
    FetchSSE2NEON --> AddInclude["include_directories(sse2neon_SOURCE_DIR)"]
    AddInclude --> AddDefine["add_compile_definitions(USE_SSE2NEON)"]
    
    AddDefine --> PlatformCheck{"Platform?"}
    
    PlatformCheck -->|"macOS"| macOS_Default["Use default flags<br/>(optimal)"]
    PlatformCheck -->|"Windows (MSVC)"| Win_Default["Use default flags<br/>(optimal)"]
    PlatformCheck -->|"Linux"| Linux_NEON["Add -march=armv8-a+fp+simd"]
    
    Linux_NEON --> CheckCrypto{"Compiler supports<br/>crypto+crc?"}
    CheckCrypto -->|Yes| AddCrypto["Add crypto+crc extensions"]
    CheckCrypto -->|No| SkipCrypto["Skip extensions"]
    
    AddCrypto --> Done["Configuration Complete"]
    SkipCrypto --> Done
    macOS_Default --> Done
    Win_Default --> Done
    x86 --> Done
```

**Code Implementation:**
```cmake
if(CMAKE_SYSTEM_PROCESSOR MATCHES "arm64|aarch64|ARM64")
    # Fetch sse2neon for SSE->NEON translation
    FetchContent_Declare(sse2neon ...)
    include_directories(${sse2neon_SOURCE_DIR})
    add_compile_definitions(USE_SSE2NEON)
    
    # Platform-specific ARM flags
    if(APPLE)
        # macOS ARM64 already optimal
    elseif(MSVC)
        # Windows ARM64 MSVC optimal
    else()
        # Linux ARM64 needs explicit NEON
        add_compile_options(-march=armv8-a+fp+simd)
        
        check_cxx_compiler_flag("-march=armv8-a+fp+simd+crypto+crc" ...)
        if(COMPILER_SUPPORTS_CRYPTO_CRC)
            set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -march=armv8-a+fp+simd+crypto+crc")
        endif()
    endif()
endif()
```

**Sources:** [CMakeLists.txt:9-43]()

### MSVC-Specific Settings

Windows builds with MSVC include several platform-specific configurations:

**ps2EntryRunner MSVC Settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `/FS` | Force Synchronous PDB Writes | Prevents PDB conflicts in parallel builds |
| `/FORCE:MULTIPLE` | Allow Multiple Symbol Definitions | Works around WinAPI vs raylib `CloseWindow` symbol clash |

**Implementation:**
```cmake
if(MSVC)
    target_compile_options(ps2EntryRunner PRIVATE /FS)
    target_link_options(ps2EntryRunner PRIVATE "/FORCE:MULTIPLE")
endif()
```

**Sources:** [ps2xRuntime/CMakeLists.txt:46-64]()

---

## Build Targets and Output

### Primary Build Targets

```mermaid
graph TB
    subgraph "Analyzer Artifacts"
        ps2_analyzer_exe["ps2_analyzer(.exe)<br/>Executable"]
        ps2_analyzer_lib_out["libps2_analyzer_lib.a<br/>Static Library"]
    end
    
    subgraph "Recompiler Artifacts"
        ps2_recomp_exe["ps2_recomp(.exe)<br/>Executable"]
        ps2_recomp_lib_out["libps2_recomp_lib.a<br/>Static Library"]
    end
    
    subgraph "Runtime Artifacts"
        ps2_runtime_lib_out["libps2_runtime.a<br/>Static Library"]
        ps2EntryRunner_exe["ps2EntryRunner(.exe)<br/>Demo Runner"]
    end
    
    subgraph "Test Artifacts"
        ps2x_tests_exe["ps2x_tests(.exe)<br/>Test Runner"]
    end
    
    subgraph "User Application Artifacts"
        generated_cpp["Generated C++ Files<br/>(4 files)"]
        user_exe["User Application<br/>(Final Executable)"]
    end
    
    ps2_recomp_exe --> generated_cpp
    generated_cpp --> user_exe
    ps2_runtime_lib_out --> user_exe
```

**Sources:** [.github/workflows/build.yml:74-80](), [.gitignore:16-20]()

### Generated Runtime Files

The recompiler generates four C++ files that are compiled with the runtime:

| File | Location | Purpose |
|------|----------|---------|
| `ps2_recompiled_functions.h` | `ps2xRuntime/include/` | Function declarations |
| `ps2_recompiled_functions.cpp` | `ps2xRuntime/src/runner/` | Function implementations |
| `ps2_recompiled_stubs.h` | `ps2xRuntime/include/` | Stub function declarations |
| `register_functions.cpp` | `ps2xRuntime/src/runner/` | Runtime registration code |

These files are listed in `.gitignore` because they are generated artifacts, not source code [.gitignore:16-19]().

**Sources:** [.gitignore:16-19]()

### Build Output Paths

**Linux Build Directory Structure:**
```
build/
├── ps2xAnalyzer/
│   └── ps2_analyzer
├── ps2xRecomp/
│   └── ps2_recomp
├── ps2xRuntime/
│   ├── libps2_runtime.a
│   └── ps2EntryRunner
└── ps2xTest/
    └── ps2x_tests
```

**Windows Build Directory Structure (Release):**
```
build/
├── ps2xAnalyzer/Release/
│   └── ps2_analyzer.exe
├── ps2xRecomp/Release/
│   └── ps2_recomp.exe
├── ps2xRuntime/Release/
│   ├── ps2_runtime.lib
│   └── ps2EntryRunner.exe
└── ps2xTest/Release/
    └── ps2x_tests.exe
```

**Sources:** [.github/workflows/build.yml:36-39](), [.github/workflows/build.yml:69-72](), [.github/workflows/build.yml:77-80]()

---

## Installation Targets

All subprojects define installation rules for library files and headers:

### ps2_analyzer_lib Installation

```cmake
install(TARGETS ps2_analyzer ps2_analyzer_lib
    RUNTIME DESTINATION bin      # Executables
    LIBRARY DESTINATION lib      # Shared libraries
    ARCHIVE DESTINATION lib      # Static libraries
)
```

### ps2_runtime Installation

```cmake
install(TARGETS ps2_runtime
    LIBRARY DESTINATION lib
    ARCHIVE DESTINATION lib
)

install(DIRECTORY include/
    DESTINATION include
)
```

These installation targets allow PS2Recomp components to be installed system-wide or packaged for distribution.

**Sources:** [ps2xAnalyzer/CMakeLists.txt:30-34](), [ps2xRuntime/CMakeLists.txt:66-73]()

---

## Build Workflow Summary

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CMake
    participant Git
    participant FetchContent
    participant Compiler
    participant Artifacts
    
    Dev->>Git: git clone --recursive
    Git->>Dev: Repository + submodules
    
    Dev->>CMake: cmake -S . -B build
    CMake->>CMake: Detect CMAKE_SYSTEM_PROCESSOR
    
    alt ARM64 Platform
        CMake->>FetchContent: Fetch sse2neon v1.9.1
        FetchContent->>CMake: sse2neon headers
        CMake->>CMake: Add USE_SSE2NEON define
        CMake->>CMake: Configure ARM flags
    else x86/x64 Platform
        CMake->>CMake: Add -msse4.1 flags
    end
    
    CMake->>FetchContent: Fetch raylib 5.5
    FetchContent->>CMake: raylib library
    
    CMake->>CMake: Configure all subprojects
    CMake->>Dev: Build files generated
    
    Dev->>Compiler: cmake --build build --config Release
    Compiler->>Compiler: Compile ps2_recomp_lib
    Compiler->>Compiler: Compile ps2_analyzer_lib
    Compiler->>Compiler: Compile ps2_runtime
    Compiler->>Compiler: Link executables
    
    Compiler->>Artifacts: Output binaries to build/
    Artifacts->>Dev: Build complete
    
    Dev->>Artifacts: ./build/ps2xTest/ps2x_tests
    Artifacts->>Dev: Test results
```

**Sources:** [.github/workflows/build.yml:14-39](), [.github/workflows/build.yml:52-72](), [CMakeLists.txt:1-51]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [ps2xAnalyzer/CMakeLists.txt](ps2xAnalyzer/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for PS2Recomp, implemented using GitHub Actions. The pipeline automates building, testing, and artifact generation across multiple platforms and compilers. 

For information about the build system configuration and dependencies, see [Build Configuration and Dependencies](#7.1). For details on the test suite executed by the pipeline, see [Testing Framework](#7.3).

## Workflow Overview

The CI/CD pipeline is defined in [.github/workflows/build.yml:1-81]() and implements a multi-platform, multi-compiler build strategy triggered on all push and pull request events.

```mermaid
graph TB
    Trigger["GitHub Event<br/>(push/pull_request)"]
    
    Trigger --> Workflow["build.yml workflow"]
    
    Workflow --> LinuxJob["linux-gcc-clang job"]
    Workflow --> WindowsJob["windows-msvc job"]
    
    LinuxJob --> GCCBuild["GCC Build<br/>ubuntu-latest"]
    LinuxJob --> ClangBuild["Clang Build<br/>ubuntu-latest"]
    
    GCCBuild --> GCCTest["Execute ps2x_tests"]
    ClangBuild --> ClangTest["Execute ps2x_tests"]
    
    WindowsJob --> MSVCBuild["MSVC x64 Build<br/>windows-latest"]
    MSVCBuild --> MSVCTest["Execute ps2x_tests.exe"]
    MSVCTest --> UploadArtifacts["Upload Artifacts<br/>ps2_analyzer.exe<br/>ps2_recomp.exe<br/>ps2x_tests.exe"]
    
    GCCTest --> Success["Build Success"]
    ClangTest --> Success
    UploadArtifacts --> Success
```

**Workflow Trigger Strategy**

The workflow executes on two event types defined in [.github/workflows/build.yml:3]():
- **Push events**: Validates all commits pushed to any branch
- **Pull request events**: Validates proposed changes before merge

This ensures all code entering the repository has been validated across multiple platforms and compilers.

Sources: [.github/workflows/build.yml:1-3]()

## Build Jobs

The workflow defines two parallel job groups, each targeting different platforms and compiler toolchains.

### Linux Build Matrix

The `linux-gcc-clang` job implements a compiler matrix strategy to validate compatibility with both GCC and Clang toolchains on Ubuntu.

```mermaid
graph TB
    MatrixDef["Matrix Strategy<br/>fail-fast: false<br/>compiler: [gcc, clang]"]
    
    MatrixDef --> GCCPath["GCC Build Path"]
    MatrixDef --> ClangPath["Clang Build Path"]
    
    GCCPath --> Checkout1["actions/checkout@v6<br/>submodules: recursive"]
    ClangPath --> Checkout2["actions/checkout@v6<br/>submodules: recursive"]
    
    Checkout1 --> InstallDeps1["Install Dependencies<br/>apt-get install:<br/>- ninja-build<br/>- libgl-dev<br/>- libx11-dev<br/>- libxrandr-dev<br/>- libxinerama-dev<br/>- libxcursor-dev<br/>- libxi-dev"]
    
    Checkout2 --> InstallDeps2["Install Dependencies<br/>(same as GCC)"]
    
    InstallDeps1 --> ConfigureGCC["Configure CMake<br/>CC=gcc CXX=g++<br/>-G Ninja<br/>-DCMAKE_BUILD_TYPE=Release<br/>-DCMAKE_C_FLAGS=-msse4.1<br/>-DCMAKE_CXX_FLAGS=-msse4.1"]
    
    InstallDeps2 --> ConfigureClang["Configure CMake<br/>CC=clang CXX=clang++<br/>-G Ninja<br/>-DCMAKE_BUILD_TYPE=Release<br/>-DCMAKE_C_FLAGS=-msse4.1<br/>-DCMAKE_CXX_FLAGS=-msse4.1"]
    
    ConfigureGCC --> BuildGCC["cmake --build build<br/>--config Release"]
    ConfigureClang --> BuildClang["cmake --build build<br/>--config Release"]
    
    BuildGCC --> TestGCC["./build/ps2xTest/ps2x_tests"]
    BuildClang --> TestClang["./build/ps2xTest/ps2x_tests"]
```

**Matrix Configuration**

The matrix strategy is defined in [.github/workflows/build.yml:6-10]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `fail-fast` | `false` | Continue other matrix jobs even if one fails |
| `compiler` | `[gcc, clang]` | Test both major Linux compiler toolchains |
| `runs-on` | `ubuntu-latest` | Execute on latest Ubuntu runner |

**Dependency Installation**

Linux builds require several system libraries for Raylib graphics support, installed via apt-get in [.github/workflows/build.yml:19-22]():

- `ninja-build`: Fast parallel build system
- `libgl-dev`: OpenGL development headers
- `libx11-dev`, `libxrandr-dev`, `libxinerama-dev`, `libxcursor-dev`, `libxi-dev`: X11 windowing system libraries

**Compiler Selection**

The workflow dynamically sets compiler environment variables based on the matrix parameter [.github/workflows/build.yml:24-33]():

```bash
if [ "${{ matrix.compiler }}" = "gcc" ]; then
  export CC=gcc
  export CXX=g++
else
  export CC=clang
  export CXX=clang++
fi
```

**SSE4.1 Optimization Flags**

Both GCC and Clang builds enable SSE4.1 SIMD instructions [.github/workflows/build.yml:33]():

```
-DCMAKE_C_FLAGS=-msse4.1 -DCMAKE_CXX_FLAGS=-msse4.1
```

These optimizations are critical for efficient R5900 vector operation emulation in the runtime component.

Sources: [.github/workflows/build.yml:6-39]()

### Windows Build

The `windows-msvc` job targets Windows x64 using Microsoft Visual C++ compiler.

```mermaid
flowchart TD
    WindowsJob["windows-msvc-x86_64 job"]
    
    WindowsJob --> Checkout["actions/checkout@v6<br/>submodules: recursive"]
    
    Checkout --> GetCMake["lukka/get-cmake@latest<br/>Ensure CMake available"]
    
    GetCMake --> SetupMSVC["TheMrMilchmann/setup-msvc-dev@v4<br/>arch: x64<br/>Setup MSVC toolchain"]
    
    SetupMSVC --> Configure["cmake -B build<br/>(uses default MSVC generator)"]
    
    Configure --> Build["cmake --build build<br/>--config Release"]
    
    Build --> Test[".\build\ps2xTest\Release\ps2x_tests.exe"]
    
    Test --> Upload["actions/upload-artifact@v6<br/>name: PS2Recomp - Windows<br/>paths:<br/>- build/ps2xAnalyzer/Release/*.exe<br/>- build/ps2xRecomp/Release/*.exe<br/>- build/ps2xTest/Release/*.exe"]
```

**Matrix Configuration**

The Windows job uses a simplified matrix for architecture specification [.github/workflows/build.yml:42-48]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `os` | `windows-latest` | Latest Windows Server runner |
| `arch` | `x64` | 64-bit architecture for MSVC setup |
| `target_arch` | `x86_64` | Target architecture identifier |

**Toolchain Setup**

Unlike Linux which uses system compilers, Windows requires explicit toolchain setup:

1. **CMake Installation** [.github/workflows/build.yml:57](): Uses `lukka/get-cmake` action to ensure CMake availability
2. **MSVC Environment** [.github/workflows/build.yml:59-61](): Uses `TheMrMilchmann/setup-msvc-dev` to configure x64 MSVC toolchain

**Build Process**

Windows builds follow a simplified configuration [.github/workflows/build.yml:63-67]():

```cmd
cmake -B build
cmake --build build --config Release
```

The CMake generator defaults to Visual Studio solution files on Windows, with Release configuration specified during the build phase rather than configuration phase.

**Artifact Upload**

The Windows job is the only job that uploads build artifacts [.github/workflows/build.yml:73-80]():

```yaml
- name: Upload artifact
  uses: actions/upload-artifact@v6
  with:
    name: PS2Recomp - Windows
    path: |
      build/ps2xAnalyzer/Release/*.exe
      build/ps2xRecomp/Release/*.exe
      build/ps2xTest/Release/*.exe
```

This creates a downloadable archive containing:
- `ps2_analyzer.exe`: ELF analysis tool
- `ps2_recomp.exe`: Static recompiler
- `ps2x_tests.exe`: Test suite executable

Sources: [.github/workflows/build.yml:41-81]()

## Testing Integration

All build jobs execute the `ps2x_tests` executable to validate functionality before reporting success.

```mermaid
graph LR
    BuildComplete["Build Complete"]
    
    BuildComplete --> LinuxTest["Linux Test Execution<br/>./build/ps2xTest/ps2x_tests"]
    BuildComplete --> WindowsTest["Windows Test Execution<br/>.\build\ps2xTest\Release\ps2x_tests.exe"]
    
    LinuxTest --> TestResults["Test Results"]
    WindowsTest --> TestResults
    
    TestResults -->|All Pass| Success["Job Success"]
    TestResults -->|Any Fail| Failure["Job Failure"]
```

**Test Execution Paths**

| Platform | Test Path | Definition |
|----------|-----------|------------|
| Linux (GCC/Clang) | `./build/ps2xTest/ps2x_tests` | [.github/workflows/build.yml:39]() |
| Windows (MSVC) | `.\build\ps2xTest\Release\ps2x_tests.exe` | [.github/workflows/build.yml:71-72]() |

The path difference reflects the build system conventions: Linux builds place executables directly in the build directory, while MSVC places them in configuration-specific subdirectories (`Release/`).

**Test Failure Handling**

If `ps2x_tests` exits with a non-zero status code:
1. The job step fails immediately
2. Subsequent steps (e.g., artifact upload) are skipped
3. The overall job reports failure
4. GitHub displays the failure in the pull request or commit status

The `fail-fast: false` matrix configuration [.github/workflows/build.yml:8]() ensures that a test failure in one compiler configuration doesn't prevent other matrix jobs from completing.

Sources: [.github/workflows/build.yml:38-39](), [.github/workflows/build.yml:69-72]()

## Platform-Specific Configuration

The CI/CD pipeline coordinates with the CMake build system to handle platform differences transparently.

### ARM64 Platform Support

While the GitHub Actions workflow currently tests x86_64 platforms only, the CMake configuration in [CMakeLists.txt:9-44]() provides ARM64 support through `sse2neon` translation:

```mermaid
graph TB
    CMakeDetect["CMake Platform Detection<br/>CMAKE_SYSTEM_PROCESSOR"]
    
    CMakeDetect -->|"arm64|aarch64|ARM64"| FetchSSE2NEON["FetchContent sse2neon<br/>v1.9.1 from GitHub"]
    CMakeDetect -->|x86_64| NativeSSE["Use native SSE4.1<br/>via -msse4.1"]
    
    FetchSSE2NEON --> IncludeDir["include_directories(sse2neon_SOURCE_DIR)<br/>add_compile_definitions(USE_SSE2NEON)"]
    
    IncludeDir --> DetectOS{Operating System}
    
    DetectOS -->|Apple| MacOSFlags["macOS ARM64<br/>Use default flags"]
    DetectOS -->|MSVC| WindowsFlags["Windows ARM64<br/>Use default flags"]
    DetectOS -->|Linux| LinuxFlags["Linux ARM64<br/>-march=armv8-a+fp+simd<br/>Optional: +crypto+crc"]
```

**Platform-Specific Build Flags**

| Platform | Configuration | CMake Lines |
|----------|---------------|-------------|
| x86_64 Linux | `-msse4.1` explicit flag | [.github/workflows/build.yml:33]() |
| ARM64 macOS | Default compiler flags | [CMakeLists.txt:25-27]() |
| ARM64 Windows | MSVC default flags | [CMakeLists.txt:28-30]() |
| ARM64 Linux | `-march=armv8-a+fp+simd` with optional crypto | [CMakeLists.txt:32-42]() |

### Submodule Initialization

All checkout steps specify recursive submodule initialization [.github/workflows/build.yml:15-17]():

```yaml
- uses: actions/checkout@v6
  with:
    submodules: recursive
```

This ensures external dependencies (ELFIO, Rabbitizer, toml11, Raylib) are fetched before the build begins.

Sources: [.github/workflows/build.yml:15-17](), [.github/workflows/build.yml:53-55](), [CMakeLists.txt:9-44]()

## Build Artifact Structure

The Windows job generates a distributable artifact package containing all user-facing executables.

```mermaid
graph TB
    BuildDir["build/ directory"]
    
    BuildDir --> AnalyzerDir["ps2xAnalyzer/Release/"]
    BuildDir --> RecompDir["ps2xRecomp/Release/"]
    BuildDir --> TestDir["ps2xTest/Release/"]
    
    AnalyzerDir --> AnalyzerExe["ps2_analyzer.exe"]
    RecompDir --> RecompExe["ps2_recomp.exe"]
    TestDir --> TestExe["ps2x_tests.exe"]
    
    AnalyzerExe --> Artifact["Artifact Archive<br/>PS2Recomp - Windows"]
    RecompExe --> Artifact
    TestExe --> Artifact
    
    Artifact --> Download["GitHub Actions<br/>Artifact Download"]
```

**Artifact Contents**

The uploaded artifact includes three executables that comprise the complete PS2Recomp toolchain:

| Executable | Purpose | Build Target |
|------------|---------|--------------|
| `ps2_analyzer.exe` | ELF analysis and configuration generation | `ps2_analyzer` in [ps2xAnalyzer/CMakeLists.txt:22-28]() |
| `ps2_recomp.exe` | Static recompilation to C++ | `ps2_recomp` (referenced by artifact path) |
| `ps2x_tests.exe` | Validation test suite | `ps2x_tests` (referenced by artifact path) |

Users can download this artifact from the GitHub Actions run page to obtain pre-built Windows binaries without requiring a local build environment.

Sources: [.github/workflows/build.yml:73-80]()

## Workflow Execution Summary

The complete CI/CD pipeline execution follows this sequence:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant LinGCC as linux-gcc-clang (gcc)
    participant LinClang as linux-gcc-clang (clang)
    participant Win as windows-msvc
    
    Dev->>GH: git push / create PR
    GH->>LinGCC: Trigger build job
    GH->>LinClang: Trigger build job
    GH->>Win: Trigger build job
    
    par Linux GCC Build
        LinGCC->>LinGCC: Checkout + submodules
        LinGCC->>LinGCC: Install apt dependencies
        LinGCC->>LinGCC: Configure (gcc, -msse4.1)
        LinGCC->>LinGCC: Build Release
        LinGCC->>LinGCC: Execute ps2x_tests
        LinGCC->>GH: Report success/failure
    and Linux Clang Build
        LinClang->>LinClang: Checkout + submodules
        LinClang->>LinClang: Install apt dependencies
        LinClang->>LinClang: Configure (clang, -msse4.1)
        LinClang->>LinClang: Build Release
        LinClang->>LinClang: Execute ps2x_tests
        LinClang->>GH: Report success/failure
    and Windows MSVC Build
        Win->>Win: Checkout + submodules
        Win->>Win: Setup CMake
        Win->>Win: Setup MSVC x64
        Win->>Win: Configure (MSVC)
        Win->>Win: Build Release
        Win->>Win: Execute ps2x_tests.exe
        Win->>Win: Upload artifacts
        Win->>GH: Report success/failure
    end
    
    GH->>Dev: Display build status + artifacts
```

**Execution Characteristics**

- **Parallel Execution**: All three build jobs (GCC, Clang, MSVC) run simultaneously on separate runners
- **Independent Failure**: `fail-fast: false` prevents one job failure from canceling others
- **Validation Gate**: Pull requests cannot merge unless all jobs succeed
- **Artifact Persistence**: Windows artifacts remain available for download for 90 days (GitHub default)

Sources: [.github/workflows/build.yml:1-81]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRecomp/src/lib/r5900_decoder.cpp](ps2xRecomp/src/lib/r5900_decoder.cpp)
- [ps2xTest/CMakeLists.txt](ps2xTest/CMakeLists.txt)
- [ps2xTest/src/code_generator_tests.cpp](ps2xTest/src/code_generator_tests.cpp)
- [ps2xTest/src/main.cpp](ps2xTest/src/main.cpp)
- [ps2xTest/src/ps2_recompiler_tests.cpp](ps2xTest/src/ps2_recompiler_tests.cpp)
- [ps2xTest/src/r5900_decoder_tests.cpp](ps2xTest/src/r5900_decoder_tests.cpp)

</details>



This document describes the comprehensive test infrastructure that validates the correctness of PS2Recomp's analysis, recompilation, and runtime components. The test suite ensures that instruction decoding, code generation, and system integration function correctly across all PS2-specific features.

For information about the build system that compiles the tests, see [Build Configuration and Dependencies](#7.1). For information about the CI/CD pipeline that executes tests automatically, see [CI/CD Pipeline](#7.2).

## Overview

The testing framework is implemented as a single executable (`ps2x_tests`) that validates all major subsystems through unit tests. Tests are organized by component and use a custom lightweight test framework called MiniTest to define and execute test cases.

**Test Executable Structure**

```mermaid
graph TB
    Main["main.cpp<br/>ps2x_tests entry point"]
    
    subgraph "Test Registration Functions"
        RegCG["register_code_generator_tests()"]
        RegDec["register_r5900_decoder_tests()"]
        RegEA["register_elf_analyzer_tests()"]
        RegRT["register_ps2_runtime_io_tests()"]
        RegRC["register_ps2_recompiler_tests()"]
    end
    
    subgraph "Test Implementations"
        CGTests["code_generator_tests.cpp<br/>~780 lines, 30+ test cases"]
        DecTests["r5900_decoder_tests.cpp<br/>~195 lines, 15+ test cases"]
        EATests["elf_analyzer_tests.cpp<br/>Analyzer validation"]
        RTTests["ps2_runtime_io_tests.cpp<br/>Runtime I/O validation"]
        RCTests["ps2_recompiler_tests.cpp<br/>~298 lines, 3+ test cases"]
    end
    
    subgraph "Component Libraries Under Test"
        RecompLib["ps2_recomp_lib<br/>CodeGenerator, R5900Decoder"]
        AnalyzerLib["ps2_analyzer_lib<br/>ElfAnalyzer"]
        RuntimeLib["ps2_runtime<br/>PS2Runtime, PS2Memory"]
    end
    
    MiniTest["MiniTest Framework<br/>Test runner and assertions"]
    
    Main --> RegCG
    Main --> RegDec
    Main --> RegEA
    Main --> RegRT
    Main --> RegRC
    Main --> MiniTest
    
    RegCG --> CGTests
    RegDec --> DecTests
    RegEA --> EATests
    RegRT --> RTTests
    RegRC --> RCTests
    
    CGTests --> RecompLib
    DecTests --> RecompLib
    EATests --> AnalyzerLib
    RTTests --> RuntimeLib
    RCTests --> RecompLib
```

Sources: [ps2xTest/src/main.cpp:1-18](), [ps2xTest/CMakeLists.txt:8-33]()

## MiniTest Framework

The test infrastructure uses a custom test framework that provides a simple, expressive API for defining test cases and making assertions. Tests are organized into named test cases with individual test runs.

**MiniTest API Structure**

| Function | Purpose |
|----------|---------|
| `MiniTest::Case(name, lambda)` | Defines a test case with multiple test runs |
| `TestCase::Run(name, lambda)` | Defines an individual test within a case |
| `TestCase::IsTrue(condition, message)` | Asserts that a condition is true |
| `TestCase::IsFalse(condition, message)` | Asserts that a condition is false |
| `TestCase::Equals(actual, expected, message)` | Asserts equality between values |
| `TestCase::IsNotNull(pointer, message)` | Asserts that a pointer is not null |
| `TestCase::IsNull(pointer, message)` | Asserts that a pointer is null |
| `MiniTest::Run()` | Executes all registered test cases |

**Test Execution Flow**

```mermaid
sequenceDiagram
    participant Main as main()
    participant Reg as Registration Functions
    participant Mini as MiniTest
    participant TC as TestCase
    participant Tests as Test Lambdas
    
    Main->>Reg: Call register_*_tests()
    Reg->>Mini: MiniTest::Case("ComponentName", lambda)
    Mini->>Mini: Store test case
    
    Main->>Mini: MiniTest::Run()
    
    loop For each registered test case
        Mini->>TC: Create TestCase instance
        Mini->>Tests: Execute test case lambda
        Tests->>TC: tc.Run("test name", lambda)
        TC->>Tests: Execute test lambda
        Tests->>TC: t.IsTrue/Equals/etc.
        TC->>TC: Record result
        TC->>Tests: Return to next test
        Tests->>TC: Continue with more runs
    end
    
    Mini->>Main: Return overall status
```

Sources: [ps2xTest/src/main.cpp:9-17](), [ps2xTest/src/code_generator_tests.cpp:111-780]()

## Code Generator Tests

The most comprehensive test suite validates the `CodeGenerator` class, which translates R5900 instructions into C++ code. These tests ensure that all instruction categories, control flow constructs, and special cases generate correct C++ output.

**Code Generator Test Categories**

```mermaid
graph TB
    CodeGenTests["CodeGenerator Test Suite<br/>code_generator_tests.cpp"]
    
    subgraph "Control Flow Tests"
        BranchTests["Internal Branch Handling<br/>label_* emission, goto generation"]
        ExtBranchTests["External Branch Handling<br/>ctx->pc assignment"]
        JumpTests["Jump Target Resolution<br/>Symbol-based calls"]
        DelaySlotTests["Delay Slot Labeling<br/>Branch target on delay slot"]
        JumpTableTests["Jump Table Switch Generation<br/>Renamed function support"]
    end
    
    subgraph "Function Call Tests"
        JALTests["JAL Instruction<br/>Call + fallthrough guard"]
        JALRTests["JALR Instruction<br/>Indirect call + PC recovery"]
        JRTests["JR Instruction<br/>Switch for return targets"]
        InternalJALTests["Internal JAL<br/>goto instead of call"]
    end
    
    subgraph "Branch Semantics Tests"
        BackwardBranchTests["Backward Branches<br/>Sign-extended offsets"]
        BranchLikelyTests["Branch-Likely<br/>Delay slot in taken path only"]
        JRSwitchTests["JR $31 Switch<br/>Internal return targets"]
        JRNonRATests["JR non-RA<br/>In-function jump targets"]
    end
    
    subgraph "Coprocessor Tests"
        COP0Tests["COP0 MFC0/MTC0<br/>cop0_status access"]
        COP1Tests["COP1 CFC1/CTC1<br/>fcr31 access"]
        COP2Tests["COP2 CFC2/CTC2<br/>vu0_status, vu0_itop"]
        VU0S1Tests["VU0 Special1<br/>fd/fs/ft field mapping"]
        VU0S2Tests["VU0 Special2<br/>rd/rt field mapping"]
    end
    
    subgraph "Edge Case Tests"
        ReservedIDTests["Reserved Identifier Sanitization<br/>ps2___ prefix"]
        VUMacroTests["VU0 Macro Completeness<br/>All S1/S2 enum coverage"]
        StubTargetTests["Stub Target Resolution<br/>Leading underscore aliases"]
    end
    
    CodeGenTests --> BranchTests
    CodeGenTests --> ExtBranchTests
    CodeGenTests --> JumpTests
    CodeGenTests --> DelaySlotTests
    CodeGenTests --> JumpTableTests
    CodeGenTests --> JALTests
    CodeGenTests --> JALRTests
    CodeGenTests --> JRTests
    CodeGenTests --> InternalJALTests
    CodeGenTests --> BackwardBranchTests
    CodeGenTests --> BranchLikelyTests
    CodeGenTests --> JRSwitchTests
    CodeGenTests --> JRNonRATests
    CodeGenTests --> COP0Tests
    CodeGenTests --> COP1Tests
    CodeGenTests --> COP2Tests
    CodeGenTests --> VU0S1Tests
    CodeGenTests --> VU0S2Tests
    CodeGenTests --> ReservedIDTests
    CodeGenTests --> VUMacroTests
    CodeGenTests --> StubTargetTests
```

Sources: [ps2xTest/src/code_generator_tests.cpp:111-780]()

### Internal Branch and Label Generation

Tests verify that branches within a function generate appropriate labels and `goto` statements. The generator must identify branch targets, emit labels at those addresses, and use `goto` to transfer control.

**Example Test: Internal Branch**

The test at [ps2xTest/src/code_generator_tests.cpp:115-143]() constructs a function with a branch targeting an instruction within the same function. It verifies:
- A label is emitted at the branch target (`label_100c:`)
- The branch generates a `goto label_100c;` statement
- Delay slots without incoming branches do not receive labels

**Example Test: Delay Slot as Branch Target**

The test at [ps2xTest/src/code_generator_tests.cpp:145-165]() handles the edge case where a branch targets its own delay slot (offset = 0). This verifies that delay slots can receive labels when they are branch targets.

Sources: [ps2xTest/src/code_generator_tests.cpp:115-165]()

### External Branch Handling

Branches to addresses outside the current function must set `ctx->pc` to the target address and return, allowing the dispatch loop to locate the target function.

**Example Test: External Branch**

The test at [ps2xTest/src/code_generator_tests.cpp:167-189]() creates a branch with a large offset that targets an address outside the function range. It verifies:
- Generated code contains `ctx->pc = 0x...` assignment
- No `goto` statement is generated
- Control returns to the dispatch loop

Sources: [ps2xTest/src/code_generator_tests.cpp:167-189]()

### Jump and Call Handling

Tests validate JAL, JALR, and JR instruction code generation, including link register handling, PC recovery after calls, and switch generation for dynamic jumps.

**JAL Instruction Semantics**

```mermaid
graph TB
    JAL["JAL Instruction at 0xA000<br/>Target: known_func at 0xB000"]
    
    SetRA["SET_GPR_U32(ctx, 31, 0xA008u);<br/>Link address = PC + 8"]
    SetPC["ctx->pc = 0xA004u;<br/>Delay slot address"]
    CapturePC["const uint32_t __entryPc = ctx->pc;<br/>Save PC before call"]
    DelaySlot["Execute delay slot<br/>at 0xA004"]
    Call["known_func(rdram, ctx, runtime);<br/>Direct function call"]
    Recover["if (ctx->pc == __entryPc)<br/>{ ctx->pc = 0xA008u; }<br/>Recover unchanged PC"]
    Guard["if (ctx->pc != 0xA008u)<br/>{ return; }<br/>Non-fallthrough guard"]
    
    JAL --> SetRA
    SetRA --> SetPC
    SetPC --> CapturePC
    CapturePC --> DelaySlot
    DelaySlot --> Call
    Call --> Recover
    Recover --> Guard
```

The test at [ps2xTest/src/code_generator_tests.cpp:530-566]() validates all aspects of JAL code generation:
- Link register (`$ra` = register 31) receives return address (PC + 8)
- Entry PC is captured before the call
- Called function can modify `ctx->pc` to implement tail calls
- If PC unchanged, it's set to the fallthrough address
- If PC changed, function returns to dispatch loop

**JALR Indirect Call**

The test at [ps2xTest/src/code_generator_tests.cpp:592-618]() validates JALR (register-indirect jump and link):
- Target address is read from source register: `uint32_t jumpTarget = GPR_U32(ctx, 4);`
- Link register is set to return address
- Function lookup: `auto targetFn = runtime->lookupFunction(jumpTarget);`
- Indirect call: `targetFn(rdram, ctx, runtime);`
- Same PC recovery and guard logic as JAL

**JR Return Address Switch**

The test at [ps2xTest/src/code_generator_tests.cpp:685-709]() validates that `JR $31` generates a switch statement for internal return addresses:
- When a function contains internal JAL instructions, return addresses are within the function
- JR $31 generates: `switch (jumpTarget) { case 0x1308u: goto label_1308; ... }`
- Allows intra-function calls without dispatch loop overhead

Sources: [ps2xTest/src/code_generator_tests.cpp:530-709]()

### Coprocessor Register Access

Tests ensure that COP0, COP1, and COP2 instructions correctly map to context structure fields.

**COP0 Register Mapping**

The test at [ps2xTest/src/code_generator_tests.cpp:310-338]() validates:
- `MFC0 $5, Status` generates: `SET_GPR_U32(ctx, 5, ctx->cop0_status)`
- `MTC0 $7, Status` generates: `ctx->cop0_status = GPR_U32(ctx, 7)`
- No fallback to "Unimplemented COP0 register" path

**COP1 Floating-Point Control Register**

The test at [ps2xTest/src/code_generator_tests.cpp:340-366]() validates:
- `CFC1 $4, FCR31` reads `ctx->fcr31`
- `CTC1 $4, FCR31` writes `ctx->fcr31 = GPR_U32(ctx, 4) & 0x0183FFFF` (with mask)

**COP2 VU0 Control Register**

The test at [ps2xTest/src/code_generator_tests.cpp:368-394]() validates:
- `CFC2 $2, VU0_STATUS` reads `ctx->vu0_status`
- `CTC2 $3, VU0_ITOP` writes `ctx->vu0_itop = GPR_U32(ctx, 3) & 0x3FF` (10-bit mask)

Sources: [ps2xTest/src/code_generator_tests.cpp:310-394]()

### VU0 Macro Instruction Field Mapping

VU0 macro instructions (COP2 with format >= 0x10) have non-standard register field encodings. Tests validate correct field extraction.

**VU0 Special1 Table Field Mapping**

| Field | Encoding | Purpose |
|-------|----------|---------|
| `fd` (destination) | `sa` field (bits 6-10) | VF register destination |
| `fs` (source 1) | `rd` field (bits 11-15) | VF register source 1 |
| `ft` (source 2) | `rt` field (bits 16-20) | VF register source 2 |
| Destination mask | `rs` field lower 4 bits | Component mask (xyzw) |

The test at [ps2xTest/src/code_generator_tests.cpp:450-467]() validates that VU0 Special1 instructions (e.g., VADD) extract:
- `fd` from `sa`, generating `ctx->vu0_vf[3]`
- `fs` from `rd`, generating `ctx->vu0_vf[11]`
- `ft` from `rt`, generating `ctx->vu0_vf[7]`
- `rs` is NOT used as a register index (it contains format + mask bits)

**VU0 Special2 Table Field Mapping**

| Field | Encoding | Purpose |
|-------|----------|---------|
| Destination | `rt` field | VF register destination |
| Source | `rd` field | VF register source |
| VI base (memory ops) | `rd` field | VI integer register for addressing |

The test at [ps2xTest/src/code_generator_tests.cpp:488-507]() validates VU0 Special2 vector operations use `rd` as source and `rt` as destination.

The test at [ps2xTest/src/code_generator_tests.cpp:509-528]() validates VU0 Special2 memory operations (VLQI) use `rd` as VI base register: `ctx->vi[14]`.

Sources: [ps2xTest/src/code_generator_tests.cpp:396-528]()

### Comprehensive VU0 Instruction Coverage

The test at [ps2xTest/src/code_generator_tests.cpp:396-448]() validates that all VU0 macro instruction enum values are handled:
- Reads enum definitions from `ps2xRecomp/include/ps2recomp/instructions.h`
- Parses all `VU0_S1_*` and `VU0_S2_*` enum values using regex
- Constructs synthetic instructions for each enum value
- Verifies no "Unhandled VU0 Special1/Special2" error messages appear

This ensures that as new VU0 instructions are added to the enum, they receive code generation support.

Sources: [ps2xTest/src/code_generator_tests.cpp:396-448]()

### Edge Cases and Sanitization

**Reserved Identifier Sanitization**

The test at [ps2xTest/src/code_generator_tests.cpp:275-308]() validates that C++ reserved identifiers are prefixed:
- Input symbol: `__is_pointer`
- Generated function name: `ps2___is_pointer`
- Function calls also use the sanitized name
- Prevents conflicts with compiler-reserved names

**Branch-Likely Delay Slot Semantics**

The test at [ps2xTest/src/code_generator_tests.cpp:649-683]() validates that likely branches (BEQL, BGEZL, etc.) only execute their delay slot when the branch is taken:
- Generates: `if (branch_taken_0x1200) { /* delay slot code */ }`
- Delay slot code is not executed on the fallthrough path
- Matches PS2 hardware semantics

**Stub Target Resolution with Underscore Aliases**

The test at [ps2xTest/src/code_generator_tests.cpp:770-777]() validates that `PS2Recompiler::resolveStubTarget` handles leading underscores:
- `_rand` resolves to `StubTarget::Stub` (via `rand` alias)
- `_GetThreadId` resolves to `StubTarget::Syscall` (via `GetThreadId` alias)
- Unknown names remain `StubTarget::Unknown`

Sources: [ps2xTest/src/code_generator_tests.cpp:275-308](), [ps2xTest/src/code_generator_tests.cpp:649-683](), [ps2xTest/src/code_generator_tests.cpp:770-777]()

## R5900 Decoder Tests

Tests validate that the `R5900Decoder` correctly decodes binary R5900 instructions into structured `Instruction` objects with all fields and flags properly set.

**R5900 Decoder Test Structure**

```mermaid
graph TB
    DecoderTests["R5900Decoder Test Suite<br/>r5900_decoder_tests.cpp"]
    
    subgraph "Jump Instruction Tests"
        JALTest["JAL Target and Flags<br/>isJump, isCall, hasDelaySlot"]
        JTest["J Target with PC Upper Bits<br/>26-bit target + PC[31:28]"]
        JRJALRTest["JR/JALR Dynamic Target<br/>Returns 0 for register-indirect"]
    end
    
    subgraph "Branch Instruction Tests"
        BEQTest["BEQ Target Computation<br/>PC + 4 + (offset << 2)"]
        NegOffsetTest["Negative Branch Offset<br/>Sign-extension validation"]
    end
    
    subgraph "Memory Instruction Tests"
        LoadStoreTest["Load/Store Flag Detection<br/>isLoad, isStore flags"]
        LLSCTest["LL/SC Special Handling<br/>modifiesControl flag"]
    end
    
    subgraph "Control Flow Classification"
        JRReturnTest["JR $ra as Return<br/>isReturn flag when rs=31"]
        JALRCallTest["JALR as Call<br/>isCall, modifiesGPR flags"]
        EretTest["ERET as Return<br/>isReturn without delay slot"]
    end
    
    subgraph "Coprocessor Tests"
        MMITest["MMI Instruction Flags<br/>isMMI, isMultimedia, mmiType"]
        COP2Test["COP2 VU Flags<br/>isVU, modifiesControl, usesQReg"]
        RegimmTest["REGIMM Branch-and-Link<br/>BGEZAL as call"]
    end
    
    DecoderTests --> JALTest
    DecoderTests --> JTest
    DecoderTests --> JRJALRTest
    DecoderTests --> BEQTest
    DecoderTests --> NegOffsetTest
    DecoderTests --> LoadStoreTest
    DecoderTests --> LLSCTest
    DecoderTests --> JRReturnTest
    DecoderTests --> JALRCallTest
    DecoderTests --> EretTest
    DecoderTests --> MMITest
    DecoderTests --> COP2Test
    DecoderTests --> RegimmTest
```

### Jump Target Computation

**JAL Target Decoding**

The test at [ps2xTest/src/r5900_decoder_tests.cpp:10-23]() encodes a JAL instruction at address 0x1000 targeting 0x00400000:
```
raw = (OPCODE_JAL << 26) | ((0x00400000 >> 2) & 0x03FFFFFF)
```
Validates:
- `inst.isJump = true`
- `inst.isCall = true`
- `inst.hasDelaySlot = true`
- `decoder.getJumpTarget(inst) = 0x00400000`

**J Target with PC Upper Bits**

The test at [ps2xTest/src/r5900_decoder_tests.cpp:25-37]() validates J instruction target computation:
```
target = ((PC + 4) & 0xF0000000) | (encoded_target << 2)
```
This matches the MIPS J instruction behavior where the upper 4 bits come from PC+4.

**Register-Indirect Jumps**

The test at [ps2xTest/src/r5900_decoder_tests.cpp:39-50]() validates that JR and JALR return 0 from `getJumpTarget()` because the target is in a register and cannot be determined statically.

Sources: [ps2xTest/src/r5900_decoder_tests.cpp:8-77]()

### Branch Target Computation

**Branch Target with Sign Extension**

The test at [ps2xTest/src/r5900_decoder_tests.cpp:52-65]() validates branch target computation:
```
target = inst.address + 4 + (sign_extend(offset) << 2)
```

The test at [ps2xTest/src/r5900_decoder_tests.cpp:67-77]() specifically validates negative offsets are sign-extended, allowing backward branches.

Sources: [ps2xTest/src/r5900_decoder_tests.cpp:52-77]()

### Instruction Classification

**Return Instruction Detection**

The test at [ps2xTest/src/r5900_decoder_tests.cpp:94-104]() validates that `JR $ra` (rs=31) sets:
- `inst.isJump = true`
- `inst.isReturn = true`
- `inst.hasDelaySlot = true`

The test at [ps2xTest/src/r5900_decoder_tests.cpp:184-194]() validates that ERET (COP0 exception return) sets:
- `inst.isReturn = true`
- `inst.hasDelaySlot = false` (unique to ERET)
- `inst.modificationInfo.modifiesControl = true`

**Call Instruction Detection**

The test at [ps2xTest/src/r5900_decoder_tests.cpp:106-118]() validates JALR with non-zero rd:
- `inst.isJump = true`
- `inst.isCall = true`
- `inst.modificationInfo.modifiesGPR = true`

The test at [ps2xTest/src/r5900_decoder_tests.cpp:152-166]() validates BGEZAL (branch-and-link):
- `inst.isBranch = true`
- `inst.isCall = true`
- `inst.modificationInfo.modifiesGPR = true` (for $ra)

Sources: [ps2xTest/src/r5900_decoder_tests.cpp:79-195]()

### Multimedia and Vector Instructions

**MMI Instruction Decoding**

The test at [ps2xTest/src/r5900_decoder_tests.cpp:120-132]() validates MMI opcode with PADDW:
- `inst.isMMI = true`
- `inst.isMultimedia = true`
- `inst.mmiType = 0` (for MMI0)
- `inst.mmiFunction = MMI0_PADDW` (extracted from sa field)

**VU0 Macro Instruction Decoding**

The test at [ps2xTest/src/r5900_decoder_tests.cpp:134-150]() validates COP2 VU macro instruction (VDIV):
- `inst.isVU = true`
- `inst.isMultimedia = true`
- `inst.modificationInfo.modifiesControl = true`
- `inst.vectorInfo.usesQReg = true` (VDIV writes Q register)
- `inst.vectorInfo.vectorField` extracted from encoding

**Load-Link/Store-Conditional**

The test at [ps2xTest/src/r5900_decoder_tests.cpp:168-182]() validates LL/SC atomic primitives:
- LL: `isLoad = true`, `modifiesControl = true` (LL bit)
- SC: `isStore = true`, `modifiesControl = true` (LL bit), `modifiesGPR = true` (success flag)

Sources: [ps2xTest/src/r5900_decoder_tests.cpp:120-195]()

## PS2 Recompiler Tests

Tests validate high-level recompiler logic, particularly the entry point discovery and function reslicing algorithms that split large functions into smaller entry point functions.

**Entry Point Discovery and Reslicing**

```mermaid
graph TB
    Container["Function 'container'<br/>0x1000-0x1018<br/>Contains all instructions"]
    
    Caller["Function 'caller'<br/>0x2000-0x2010<br/>Calls into container"]
    
    subgraph "Discovery Phase"
        JAL1["JAL 0x1008<br/>Creates entry at 0x1008"]
        J1["J 0x100C<br/>Creates entry at 0x100C"]
    end
    
    subgraph "Reslicing Phase"
        Split1["Split container at 0x1008<br/>New end: 0x100C"]
        Split2["Split container at 0x100C<br/>New end: 0x1018"]
    end
    
    subgraph "Result"
        Entry1000["container<br/>0x1000-0x1008"]
        Entry1008["entry_1008<br/>0x1008-0x100C"]
        Entry100C["entry_100c<br/>0x100C-0x1018"]
    end
    
    Container --> Caller
    Caller --> JAL1
    Caller --> J1
    JAL1 --> Split1
    J1 --> Split2
    Split1 --> Entry1000
    Split1 --> Entry1008
    Split2 --> Entry100C
```

### Additional Entry Point Discovery

The test at [ps2xTest/src/ps2_recompiler_tests.cpp:48-121]() validates `PS2Recompiler::DiscoverAdditionalEntryPoints`:

**Test Setup:**
- Section: `.text` at 0x1000-0x3000 (executable)
- Initial functions:
  - `container` at 0x1000-0x1018 (contains 6 instructions)
  - `caller` at 0x2000-0x2010
- Caller contains:
  - JAL 0x1008 (jumps to middle of container)
  - J 0x100C (jumps to middle of container)

**Validation:**
- Discovers 2 new entry points (0x1008 and 0x100C)
- Creates new Function entries at discovered addresses
- Sets `entry_1008->end = 0x100C` (stops at next discovered entry)
- Sets `entry_100c->end = 0x1018` (stops at container end)
- Slices instruction vectors accordingly

Sources: [ps2xTest/src/ps2_recompiler_tests.cpp:48-121]()

### Function Reslicing

The test at [ps2xTest/src/ps2_recompiler_tests.cpp:123-199]() validates `PS2Recompiler::ResliceEntryFunctions`:

**Test Setup:**
- Pre-existing entry functions:
  - `container` at 0x1000-0x1018
  - `entry_1008` at 0x1008-0x1018
  - `entry_100c` at 0x100C-0x1018
- All three initially have the same end address

**Validation:**
- Reslices earlier entries when later ones exist
- `entry_1008->end` becomes 0x100C (trimmed to next entry)
- `entry_100c->end` remains 0x1018
- Instruction slices are split correctly:
  - `entry_1008` slice contains 1 instruction (0x1008)
  - `entry_100c` slice contains 3 instructions (0x100C-0x1014)

The test at [ps2xTest/src/ps2_recompiler_tests.cpp:201-263]() validates reslicing works even when entries lack a containing parent function.

Sources: [ps2xTest/src/ps2_recompiler_tests.cpp:123-263]()

### Non-Executable Section Handling

The test at [ps2xTest/src/ps2_recompiler_tests.cpp:265-296]() validates that jumps to non-executable sections are ignored:

**Test Setup:**
- Sections:
  - `.text` at 0x1000-0x2000 (executable)
  - `.data` at 0x3000-0x4000 (non-executable)
- Function in data section: `data_container` at 0x3000-0x3010
- Caller contains J 0x3004 (jumps into data section)

**Validation:**
- Discovery returns 0 new entries
- No entry function created at 0x3004
- Prevents code generation for data regions

Sources: [ps2xTest/src/ps2_recompiler_tests.cpp:265-296]()

## Test Helper Utilities

The test suite provides helper functions to construct synthetic instructions and functions for testing without requiring full ELF parsing.

**Test Helper Function Map**

| Helper Function | Purpose | Parameters |
|----------------|---------|------------|
| `makeBranch(address, offset)` | Creates BEQ instruction | Address, target offset in words |
| `makeNop(address)` | Creates NOP (ADDIU $0, $0, 0) | Address |
| `makeJal(address, target)` | Creates JAL instruction | Address, absolute target |
| `makeJalr(address, rs, rd)` | Creates JALR instruction | Address, source reg, dest reg |
| `makeJr(address, rs)` | Creates JR instruction | Address, source reg |
| `makeNopLike(address)` | Creates ADDIU with rt=0 | Address |
| `makeAbsJump(address, target, opcode)` | Creates J or JAL | Address, target, opcode |
| `makeFunction(name, start, end)` | Creates Function object | Name, start addr, end addr |

**File Reading Utilities**

The test at [ps2xTest/src/code_generator_tests.cpp:38-51]() implements `readFileFromCandidates()` to locate test fixture files:
- Tries multiple candidate paths (build directory variations)
- Returns file contents as string
- Used to read `instructions.h` for enum validation

The test at [ps2xTest/src/code_generator_tests.cpp:53-64]() implements `parseEnumValues()` to extract enum definitions:
- Uses regex to find `PREFIX_NAME = 0xHEX` patterns
- Returns vector of parsed hex values
- Validates exhaustive coverage of VU0 instruction enums

**Debug Output Control**

The test at [ps2xTest/src/code_generator_tests.cpp:102-109]() implements `printGeneratedCode()`:
- Conditionally prints generated C++ code
- Controlled by `PRINT_GENERATED_CODE` compile definition
- Useful for debugging code generation issues

Sources: [ps2xTest/src/code_generator_tests.cpp:13-109](), [ps2xTest/src/ps2_recompiler_tests.cpp:11-42]()

## Build Configuration

The test executable is configured via CMake with dependencies on all component libraries.

**CMake Test Configuration**

```cmake
add_executable(ps2x_tests
    src/main.cpp
    src/code_generator_tests.cpp
    src/r5900_decoder_tests.cpp
    src/elf_analyzer_tests.cpp
    src/ps2_runtime_io_tests.cpp
    src/ps2_recompiler_tests.cpp
)

option(PRINT_GENERATED_CODE "Print generated code in tests" OFF)
if(PRINT_GENERATED_CODE)
    target_compile_definitions(ps2x_tests PRIVATE PRINT_GENERATED_CODE)
endif()

target_link_libraries(ps2x_tests PRIVATE
    ps2_recomp_lib
    ps2_analyzer_lib
    ps2_runtime
)
```

**Build Options**

| Option | Default | Purpose |
|--------|---------|---------|
| `PRINT_GENERATED_CODE` | OFF | Enables debug output in code generator tests |

**Include Directories**

The test executable includes headers from:
- `ps2xTest/include` - MiniTest framework
- `ps2xRecomp/include` - Recompiler interfaces
- `ps2xAnalyzer/include` - Analyzer interfaces
- `ps2xRuntime/include` - Runtime interfaces

Sources: [ps2xTest/CMakeLists.txt:1-34]()

## Test Execution

Tests are executed by running the `ps2x_tests` executable. The MiniTest framework registers all tests during static initialization, then executes them when `MiniTest::Run()` is called.

**Execution Output**

The test runner reports:
- Test case name
- Individual test names within each case
- Pass/fail status for each assertion
- Summary of total tests run and failures

The executable returns 0 on success (all tests pass) or non-zero on failure, making it suitable for CI/CD integration.

Sources: [ps2xTest/src/main.cpp:9-17]()