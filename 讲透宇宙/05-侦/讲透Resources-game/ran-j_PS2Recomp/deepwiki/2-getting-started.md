<!-- source: DeepWiki mcp.deepwiki.com · repo ran-j/PS2Recomp · page 2 Getting Started · fetched 2026-11-16 -->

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

