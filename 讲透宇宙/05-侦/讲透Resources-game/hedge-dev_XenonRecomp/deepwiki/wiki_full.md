# Page: XenonRecomp Overview

# XenonRecomp Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)

</details>



This document provides a high-level introduction to the XenonRecomp system, which converts Xbox 360 executables (.xex files) into recompilable C++ code. It covers the system architecture, component relationships, and core recompilation pipeline.

For detailed build system configuration and dependencies, see [Project Structure and Setup](#2). For in-depth coverage of the recompilation engine internals, see [Core Recompilation Engine](#3). For XEX file format handling, see [XEX File Processing](#5).

## System Purpose

XenonRecomp enables static recompilation of Xbox 360 binaries by translating PowerPC assembly instructions into functionally equivalent C++ code. The system performs instruction-level translation without decompilation, preserving the original program semantics while allowing compilation for different target architectures.

The recompiler operates through a three-phase pipeline: configuration loading, static analysis, and code generation. It requires external runtime implementation to function correctly - XenonRecomp only handles the translation process.

## Component Architecture

The XenonRecomp system consists of three primary components orchestrated through a unified CMake build system:

```mermaid
graph TB
    subgraph "XenonRecomp-ALL Project"
        CMAKE["CMakeLists.txt<br/>Top-level orchestration"]
        CMAKE --> THIRDPARTY["thirdparty/<br/>External dependencies"]
        CMAKE --> XENONUTILS["XenonUtils<br/>Core utilities"]
        CMAKE --> XENONANALYSE["XenonAnalyse<br/>Analysis tools"] 
        CMAKE --> XENONRECOMP["XenonRecomp<br/>Recompilation engine"]
        CMAKE --> XENONTESTS["XenonTests<br/>Test suite"]
    end

    subgraph "Component Dependencies"
        THIRDPARTY --> XXHASH["xxHash<br/>Fast hashing"]
        THIRDPARTY --> FMT["fmt<br/>C++ formatting"]
        THIRDPARTY --> TOML["tomlplusplus<br/>TOML parsing"]
        THIRDPARTY --> MSPACK["libmspack<br/>MS compression"]
        THIRDPARTY --> SIMDE["simde<br/>SIMD intrinsics"]
        THIRDPARTY --> PPCDISASM["PowerPC Disassembler<br/>ppc-dis.c, ppc.h"]
    end

    XENONUTILS --> XENONANALYSE
    XENONUTILS --> XENONRECOMP
    XENONANALYSE --> XENONRECOMP
```

**Sources:** [CMakeLists.txt:16-30](), [README.md:1-7]()

| Component | Purpose | Key Responsibilities |
|-----------|---------|---------------------|
| **XenonUtils** | Core Xbox 360 utilities | XEX loading, patching, PowerPC context management |
| **XenonAnalyse** | Static analysis tools | Jump table detection, function boundary analysis |
| **XenonRecomp** | Recompilation engine | Instruction translation, C++ code generation |

## Data Flow Pipeline

The recompilation process follows a structured data flow from Xbox 360 binaries to C++ source code:

```mermaid
graph LR
    subgraph "Input Files"
        XEX["Xbox 360 Executable<br/>.xex file"]
        PATCH["Patch File<br/>.xexp file"]
        TOMLCONFIG["TOML Configuration<br/>recompiler_config"]
        PPCHEADER["ppc_context.h<br/>PowerPC definitions"]
    end

    subgraph "Processing Pipeline"
        XEXPATCH["XexPatcher::apply<br/>XEX patching"]
        XEXLOAD["Image::ParseImage<br/>XEX loading"]
        ANALYSE["XenonAnalyse<br/>Jump table detection"]
        RECOMP["XenonRecomp<br/>Core recompiler"]
        PPCDIS["ppc::Disassemble<br/>PowerPC disassembly"]
    end

    subgraph "Generated Outputs"
        HEADERS["C++ Headers<br/>ppc_config.h<br/>ppc_context.h<br/>ppc_recomp_shared.h"]
        CPPFILES["C++ Source Files<br/>ppc_recomp.*.cpp<br/>ppc_func_mapping.cpp"]
        JUMPTBLS["Jump Tables<br/>TOML Output"]
    end

    XEX --> XEXPATCH
    PATCH --> XEXPATCH
    XEXPATCH --> XEXLOAD
    XEXLOAD --> ANALYSE
    ANALYSE --> JUMPTBLS
    JUMPTBLS --> TOMLCONFIG
    TOMLCONFIG --> RECOMP
    PPCHEADER --> RECOMP
    XEXLOAD --> RECOMP
    PPCDIS --> RECOMP
    RECOMP --> HEADERS
    RECOMP --> CPPFILES
```

**Sources:** [README.md:86-108](), [README.md:241-248]()

## Core Recompilation Process

XenonRecomp implements a three-phase recompilation pipeline that transforms Xbox 360 binaries into compilable C++ code:

```mermaid
graph TD
    subgraph "Phase 1: LoadConfig"
        LOADCONF["Load TOML Config<br/>Configuration parsing"]
        LOADXEX["Load XEX File<br/>Binary parsing"]
        CHECKPATCH{"Patch File<br/>Available?"}
        APPLYPATCH["Apply XEX Patch<br/>XexPatcher::apply"]
        PARSEIMG["Parse to Image Object<br/>Image::ParseImage"]
    end

    subgraph "Phase 2: Analyse"
        GENREGSAVE["Generate Register Save/Restore<br/>restGpr14, saveFpr14, etc."]
        ADDUSERFUNC["Add User-Defined Functions<br/>config.functions"]
        PARSEPDATA["Parse .pdata Section<br/>Runtime function info"]
        SCANBRANCH["Scan Branch Instructions<br/>PPC_OP_B with PPC_BL"]
        ITERATIVEFUNC["Iterative Function Discovery<br/>Unknown code blocks"]
    end

    subgraph "Phase 3: Recompile"
        GENHEADERS["Generate Config Headers<br/>ppc_config.h, ppc_context.h"]
        GENFUNCMAP["Generate Function Mapping<br/>ppc_func_mapping.cpp"]
        RECOMPFUNCS["Recompile Each Function<br/>Instruction translation"]
        SPLITFILES["Split Output Files<br/>ppc_recomp.0.cpp, ppc_recomp.1.cpp"]
    end

    LOADCONF --> LOADXEX
    LOADXEX --> CHECKPATCH
    CHECKPATCH -->|Yes| APPLYPATCH
    CHECKPATCH -->|No| PARSEIMG
    APPLYPATCH --> PARSEIMG
    PARSEIMG --> GENREGSAVE
    GENREGSAVE --> ADDUSERFUNC
    ADDUSERFUNC --> PARSEPDATA
    PARSEPDATA --> SCANBRANCH
    SCANBRANCH --> ITERATIVEFUNC
    ITERATIVEFUNC --> GENHEADERS
    GENHEADERS --> GENFUNCMAP
    GENFUNCMAP --> RECOMPFUNCS
    RECOMPFUNCS --> SPLITFILES
```

**Sources:** [README.md:9-27](), [README.md:41-46]()

## Key Technical Features

### Instruction Translation
- Direct PowerPC to C++ instruction conversion without decompilation
- CPU state passed as argument to every PPC function via `ppc_context.h`
- Big-endian to little-endian handling for memory operations
- Vector register endianness management with full 16-byte reversal

### Function Resolution
- Perfect hash table for indirect function calls using 64-bit pointers
- Function addresses placed after valid XEX memory region in base pointer
- Export regions defined as macros in generated `ppc_config.h`

### Jump Table Support
- Static detection of jump tables through `mtctr r0` instruction patterns
- TOML-based jump table definitions for switch case generation
- Integration with XenonAnalyse for automated detection

### Optimization Options
- Link register optimization for non-exception code
- Local variable conversion for ABI-compliant registers (CTR, XER, CR, etc.)
- Register save/restore function elimination
- Executable size reduction up to 20MB with full optimizations enabled

**Sources:** [README.md:11-23](), [README.md:29-39](), [README.md:55-69]()

## Configuration System

XenonRecomp uses TOML configuration files to control the recompilation process:

| Configuration Section | Purpose |
|---------------------|---------|
| `[main]` | File paths, output directory, switch table references |
| `[optimizations]` | Performance optimization toggles |
| Register functions | Addresses for `restgprlr_14`, `savefpr_14`, etc. |
| `longjmp_address`, `setjmp_address` | Native function redirection |
| `functions = []` | Explicit function boundary definitions |
| `invalid_instructions = []` | Instruction skip patterns |
| `[[midasm_hook]]` | Mid-assembly hook insertion points |

**Sources:** [README.md:109-239]()

## Output Artifacts

The recompilation process generates several categories of C++ files:

| File Type | Purpose | Example Files |
|-----------|---------|---------------|
| **Configuration Headers** | System definitions and macros | `ppc_config.h`, `ppc_recomp_shared.h` |
| **Context Headers** | PowerPC CPU state structures | `ppc_context.h` |
| **Implementation Files** | Translated function code | `ppc_recomp.0.cpp`, `ppc_recomp.1.cpp` |
| **Function Mapping** | Address-to-function resolution | `ppc_func_mapping.cpp` |

Generated functions use weak linking for easy hooking:
- `PPC_FUNC(sub_XXXXXXXX)` - Main function entry point
- `PPC_FUNC_IMPL(__imp__sub_XXXXXXXX)` - Implementation function
- Mid-asm hooks inserted at specified instruction addresses

**Sources:** [README.md:71-84](), [README.md:207-237]()

---

# Page: Project Structure and Setup

# Project Structure and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This document outlines the organization of the XenonRecomp project, explains the build system configuration, and provides instructions for setting up the development environment. For information about the recompilation process itself, see [Recompilation System](#3).

## Project Organization

The XenonRecomp project is structured as a collection of specialized components that work together to provide Xbox 360 code recompilation capabilities:

```mermaid
graph TD
    subgraph "Project Structure"
        Root["Repository Root"]
        XR["XenonRecomp/"]
        XA["XenonAnalyse/"]
        XU["XenonUtils/"]
        XT["XenonTests/"]
        TP["thirdparty/"]
        
        Root --> XR
        Root --> XA
        Root --> XU
        Root --> XT
        Root --> TP
        
        subgraph "Third-Party Dependencies"
            TP --> xxHash["xxHash"]
            TP --> FMT["fmt"]
            TP --> TOML["tomlplusplus"]
            TP --> MSPACK["libmspack"]
            TP --> AES["tiny-AES-c"]
        end
    end
```

The project is divided into several key components:

- **XenonRecomp**: The core recompiler that transforms PowerPC instructions to C++
- **XenonAnalyse**: A tool for analyzing Xbox 360 executables to detect jump tables
- **XenonUtils**: Common utilities shared between components, particularly for XEX file handling
- **XenonTests**: Test suite for validating functionality (only included in top-level builds)
- **thirdparty**: External libraries and dependencies used by the project

Sources: [CMakeLists.txt:17-29](), [.gitmodules:1-15]()

## Build System

XenonRecomp uses CMake as its build system, providing cross-platform build support and dependency management.

```mermaid
graph TD
    subgraph "Build Process"
        CMake["CMake Configuration"]
        TP_Build["Third-party Libraries Build"]
        XU_Build["XenonUtils Build"]
        XA_Build["XenonAnalyse Build"]
        XR_Build["XenonRecomp Build"]
        Tests["XenonTests Build<br/>(Optional)"]
        
        CMake --> TP_Build
        TP_Build --> XU_Build
        XU_Build --> XA_Build
        XU_Build --> XR_Build
        XA_Build --> Tests
        XR_Build --> Tests
    end
```

### CMake Configuration

The project uses a multi-component CMake setup with the following key configurations:

- CMake minimum version: 3.20
- C++ standard: C++17
- Static library builds (no DLLs/shared objects)
- MSVC-specific optimizations including hot reload support
- Multi-threaded runtime libraries

The main CMakeLists.txt file defines the overall project structure, while each component has its own CMakeLists.txt file that defines specific build requirements.

Sources: [CMakeLists.txt:1-15]()

### Build Hierarchy

The build process follows a specific order to ensure dependencies are built first:

1. Third-party libraries are built first
2. XenonUtils is built next (as it's needed by other components)
3. XenonAnalyse and XenonRecomp are built in parallel
4. XenonTests is built only for top-level projects

Sources: [CMakeLists.txt:16-30]()

## Dependencies

XenonRecomp relies on several third-party libraries, managed as Git submodules:

| Library | Purpose | Location |
|---------|---------|----------|
| xxHash | Fast hashing algorithm | thirdparty/xxHash |
| fmt | Modern string formatting | thirdparty/fmt |
| tomlplusplus | TOML configuration parsing | thirdparty/tomlplusplus |
| libmspack | LZX decompression for XEX files | thirdparty/libmspack |
| tiny-AES-c | AES decryption for XEX files | thirdparty/tiny-AES-c |

These dependencies are automatically downloaded and built when building the project through Git submodules. To initialize and update the submodules, run:

```
git submodule update --init --recursive
```

Sources: [.gitmodules:1-15]()

## Cross-Platform Support

XenonRecomp is designed to work across different operating systems, with platform-specific implementations where necessary.

### Memory-Mapped File Implementation

The `MemoryMappedFile` class demonstrates this cross-platform approach:

```mermaid
graph TD
    subgraph "Memory-Mapped File Class"
        MMF["MemoryMappedFile"]
        
        subgraph "Windows Implementation"
            Win_Handle["fileHandle: HANDLE"]
            Win_Mapping["fileMappingHandle: HANDLE"]
            Win_View["fileView: LPVOID"]
            Win_Size["fileSize: LARGE_INTEGER"]
            
            Win_Open["open() - Uses:<br/>CreateFileW<br/>GetFileSizeEx<br/>CreateFileMappingW<br/>MapViewOfFile"]
            Win_Close["close() - Uses:<br/>UnmapViewOfFile<br/>CloseHandle"]
        end
        
        subgraph "POSIX Implementation"
            POSIX_Handle["fileHandle: int"]
            POSIX_View["fileView: void*"]
            POSIX_Size["fileSize: off_t"]
            
            POSIX_Open["open() - Uses:<br/>open<br/>lseek<br/>mmap"]
            POSIX_Close["close() - Uses:<br/>munmap<br/>close"]
        end
        
        MMF --> Win_Handle
        MMF --> Win_Mapping
        MMF --> Win_View
        MMF --> Win_Size
        MMF --> POSIX_Handle
        MMF --> POSIX_View
        MMF --> POSIX_Size
        
        MMF --> Win_Open
        MMF --> Win_Close
        MMF --> POSIX_Open
        MMF --> POSIX_Close
    end
```

The implementation uses preprocessor directives to select platform-specific code:
- On Windows, the Win32 API (`CreateFileW`, `CreateFileMappingW`, etc.) is used
- On POSIX systems (Linux, macOS, etc.), standard POSIX functions (`open`, `mmap`, etc.) are used

This approach provides a consistent interface for memory mapping files, which is important for efficiently processing large XEX files.

Sources: [XenonUtils/memory_mapped_file.h:1-33](), [XenonUtils/memory_mapped_file.cpp:1-170]()

## Development Environment Setup

### Prerequisites

To build and work with XenonRecomp, you'll need:

1. A C++17 compatible compiler:
   - Visual Studio 2019 or newer (Windows)
   - GCC 7+ or Clang 5+ (Linux/macOS)

2. CMake 3.20 or newer

3. Git (for managing submodules)

### Setup Steps

1. Clone the repository:
   ```
   git clone https://github.com/hedge-dev/XenonRecomp
   cd XenonRecomp
   ```

2. Initialize the submodules:
   ```
   git submodule update --init --recursive
   ```

3. Create a build directory:
   ```
   mkdir build
   cd build
   ```

4. Configure with CMake:
   ```
   cmake ..
   ```

5. Build the project:
   - On Windows with Visual Studio:
     ```
     cmake --build . --config Release
     ```
   - On Linux/macOS:
     ```
     cmake --build . -j$(nproc)
     ```

### Code Style

The project uses a consistent code style defined in the `.editorconfig` file:

- UTF-8 encoding
- 4-space indentation
- Unix-style line endings (LF)
- Files end with a newline

Sources: [.editorconfig:1-11]()

## Integration with Build Systems

XenonRecomp is designed to be easily integrated into other projects. You can include it as a subdirectory in your CMake project:

```cmake
add_subdirectory(path/to/XenonRecomp)
target_link_libraries(your_target XenonRecomp)
```

This will make the XenonRecomp libraries available to your project without building the tests.

Sources: [CMakeLists.txt:27-30]()

---

# Page: Core Recompilation Engine

# Core Recompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XenonRecomp/recompiler.cpp](XenonRecomp/recompiler.cpp)

</details>



The Core Recompilation Engine is the central component of XenonRecomp responsible for transforming Xbox 360 PowerPC executable code into equivalent C++ implementations. It operates through a three-phase pipeline: configuration loading, function analysis and discovery, and code generation. This system handles the complex task of translating PowerPC assembly instructions to functionally equivalent C++ code while maintaining execution semantics and handling platform-specific optimizations.

For configuration details and TOML-based settings, see [Configuration System](#3.1). For PowerPC disassembly implementation, see [PowerPC Disassembly System](#4). For XEX file processing, see [XEX File Processing](#5).

## Architecture Overview

The recompilation engine follows a well-defined three-phase architecture implemented in the `Recompiler` class:

**Three-Phase Recompilation Pipeline**
```mermaid
graph TB
    subgraph "LoadConfig Phase"
        CONFIG["LoadConfig()"]
        LOADXEX["Load XEX File"]
        PATCH["Apply XEX Patches"]
        PARSEIMG["Image::ParseImage()"]
        
        CONFIG --> LOADXEX
        LOADXEX --> PATCH
        PATCH --> PARSEIMG
    end
    
    subgraph "Analyse Phase"
        ANALYSE["Analyse()"]
        GENREGSAVE["Generate Register Save/Restore Functions"]
        ADDUSER["Add User-Defined Functions"] 
        PARSEPDATA["Parse .pdata Section"]
        SCANBRANCH["Scan Branch Instructions"]
        ITERATIVE["Iterative Function Discovery"]
        
        ANALYSE --> GENREGSAVE
        GENREGSAVE --> ADDUSER
        ADDUSER --> PARSEPDATA
        PARSEPDATA --> SCANBRANCH
        SCANBRANCH --> ITERATIVE
    end
    
    subgraph "Recompile Phase"
        RECOMPFN["Recompile(Function&)"]
        DISASM["ppc::Disassemble()"]
        INSTRSWITCH["Instruction Switch Statement"]
        GENCODE["Generate C++ Code"]
        
        RECOMPFN --> DISASM
        DISASM --> INSTRSWITCH
        INSTRSWITCH --> GENCODE
    end
    
    PARSEIMG --> GENREGSAVE
    ITERATIVE --> RECOMPFN
```

Sources: [XenonRecomp/recompiler.cpp:13-94](), [XenonRecomp/recompiler.cpp:96-255](), [XenonRecomp/recompiler.cpp:257-283]()

## LoadConfig Phase

The LoadConfig phase initializes the recompilation environment by loading configuration files, XEX executables, and applying any necessary patches.

**LoadConfig Phase Flow**
```mermaid
graph TD
    START["LoadConfig(configFilePath)"] --> LOADCONF["config.Load()"]
    LOADCONF --> CHECKPATCH{"Patch File Exists?"}
    CHECKPATCH -->|Yes| LOADPATCH["LoadFile(patchFilePath)"]
    CHECKPATCH -->|No| LOADXEX["LoadFile(filePath)"]
    LOADPATCH --> APPLYPATCH["XexPatcher::apply()"]
    APPLYPATCH --> SUCCESS{"Patch Success?"}
    SUCCESS -->|Yes| SAVEPATCH["Save Patched File"]
    SUCCESS -->|No| ERROR["Return false"]
    LOADXEX --> PARSEIMAGE["Image::ParseImage()"]
    SAVEPATCH --> PARSEIMAGE
    PARSEIMAGE --> COMPLETE["Return true"]
```

The implementation handles several key responsibilities:

### File Loading and Patching
The engine first attempts to load a pre-patched file if specified in `config.patchedFilePath`. If unavailable, it loads the original XEX file and applies patches using `XexPatcher::apply()`. The patching system supports various result states including `XexFileUnsupported`, `PatchIncompatible`, and `PatchFailed`.

### Image Parsing
After successful file loading and patching, the system calls `Image::ParseImage()` to create an in-memory representation of the executable, including section mapping, symbol tables, and metadata extraction.

Sources: [XenonRecomp/recompiler.cpp:13-94]()

## Analyse Phase

The Analyse phase discovers all functions within the executable through multiple complementary techniques, ensuring comprehensive coverage of executable code.

**Function Discovery Pipeline**
```mermaid
graph TD
    START["Analyse()"] --> REGSAVE["Generate Register Save/Restore Functions"]
    
    subgraph "Register Function Generation"
        REGSAVE --> GPR14["__restgprlr_14 through __restgprlr_31"]
        REGSAVE --> SAVEGPR["__savegprlr_14 through __savegprlr_31"] 
        REGSAVE --> FPR["__restfpr_14/__savefpr_14 variants"]
        REGSAVE --> VMX["__restvmx_14/__savevmx_14 variants"]
    end
    
    GPR14 --> USERFUNC["Add User-Defined Functions"]
    SAVEGPR --> USERFUNC
    FPR --> USERFUNC
    VMX --> USERFUNC
    
    USERFUNC --> PDATA["Parse .pdata Section"]
    PDATA --> RUNTIME["Extract IMAGE_CE_RUNTIME_FUNCTION"]
    RUNTIME --> BRANCH["Scan Branch Instructions"]
    BRANCH --> PPC_B["Find PPC_OP_B with PPC_BL"]
    PPC_B --> ITER["Iterative Discovery"]
    ITER --> ANALYZE["Function::Analyze()"]
    ANALYZE --> SORT["Sort Functions by Address"]
```

### Register Save/Restore Function Generation
The engine automatically generates standard PowerPC register save and restore functions based on configuration addresses. These include general-purpose registers (`restGpr14Address`, `saveGpr14Address`), floating-point registers (`restFpr14Address`, `saveFpr14Address`), and vector registers (`restVmx14Address`, `saveVmx14Address`, `restVmx64Address`, `saveVmx64Address`).

### Multi-Stage Function Discovery
1. **User-Defined Functions**: Functions explicitly listed in `config.functions` are added with specified addresses and sizes
2. **.pdata Section Parsing**: Runtime function information from the `.pdata` section provides function boundaries through `IMAGE_CE_RUNTIME_FUNCTION` structures
3. **Branch Instruction Scanning**: The engine scans all code sections for branch-and-link instructions (`PPC_OP_B` with `PPC_BL` set) to identify function calls
4. **Iterative Discovery**: Unknown code blocks are analyzed using `Function::Analyze()` to identify additional functions

Sources: [XenonRecomp/recompiler.cpp:96-255]()

## Recompile Phase

The Recompile phase generates C++ code for each discovered function through instruction-level translation and optimization.

**Instruction Translation Pipeline**
```mermaid
graph TD
    RECOMPFN["Recompile(Function& fn)"] --> SCANINSTR["Scan Instructions for Labels"]
    SCANINSTR --> GENHOOKS["Generate Mid-ASM Hook Declarations"] 
    GENHOOKS --> FUNCSTART["Generate Function Prologue"]
    FUNCSTART --> INSTRLOOP["Instruction Processing Loop"]
    
    subgraph "Per-Instruction Processing"
        INSTRLOOP --> CHECKLABEL{"Label Required?"}
        CHECKLABEL -->|Yes| GENLABEL["Generate loc_ADDRESS:"]
        CHECKLABEL -->|No| DISASM["ppc::Disassemble()"]
        GENLABEL --> DISASM
        
        DISASM --> CHECKHOOK1{"Mid-ASM Hook Before?"}
        CHECKHOOK1 -->|Yes| HOOK1["Execute printMidAsmHook()"]
        CHECKHOOK1 -->|No| SWITCH["Instruction Switch Statement"]
        HOOK1 --> SWITCH
        
        SWITCH --> REGACCESS["Register Access Helpers"]
        REGACCESS --> SWITCHTBL{"Switch Table?"}
        SWITCHTBL -->|Yes| GENSWITCH["Generate Switch Statement"]
        SWITCHTBL -->|No| GENCODE["Generate Instruction Code"]
        GENSWITCH --> CHECKHOOK2{"Mid-ASM Hook After?"}
        GENCODE --> CHECKHOOK2
        CHECKHOOK2 -->|Yes| HOOK2["Execute printMidAsmHook()"]
        CHECKHOOK2 -->|No| NEXTINSTR["Next Instruction"]
        HOOK2 --> NEXTINSTR
    end
    
    NEXTINSTR --> INSTRLOOP
    INSTRLOOP --> FUNCEND["Generate Function Epilogue"]
```

### Register Access System
The recompilation engine uses lambda functions to generate appropriate register access patterns based on configuration:

- `r(index)`: General-purpose register access (`ctx.r{index}` or local variable `r{index}`)
- `f(index)`: Floating-point register access (`ctx.f{index}` or local variable `f{index}`)  
- `v(index)`: Vector register access (`ctx.v{index}` or local variable `v{index}`)
- `cr(index)`: Condition register access (`ctx.cr{index}` or local variable `cr{index}`)
- `ctr()`, `xer()`: Special register access with optional local variable optimization

### Instruction Translation
Each PowerPC instruction is handled through a comprehensive switch statement covering 200+ instruction types. Examples include:

- **Arithmetic**: `PPC_INST_ADD`, `PPC_INST_ADDI`, `PPC_INST_MULLD`
- **Logical**: `PPC_INST_AND`, `PPC_INST_OR`, `PPC_INST_XOR`
- **Memory Access**: `PPC_INST_LWZ`, `PPC_INST_STW`, `PPC_INST_LVX`
- **Branching**: `PPC_INST_B`, `PPC_INST_BL`, `PPC_INST_BCTR`
- **Vector Operations**: `PPC_INST_VADDFP`, `PPC_INST_VMADDFP`, `PPC_INST_VPERM`

### Advanced Features
The engine supports several advanced recompilation features:

- **Switch Table Handling**: Automatic detection and generation of switch statements for indirect jumps
- **Mid-Assembly Hooks**: Custom function calls inserted before or after specific instructions
- **CSR State Management**: Tracking and optimization of floating-point control state
- **Memory-Mapped I/O**: Special handling for MMIO operations with `PPC_MM_STORE` macros

Sources: [XenonRecomp/recompiler.cpp:257-283](), [XenonRecomp/recompiler.cpp:285-501](), [XenonRecomp/recompiler.cpp:520-2283]()

## Code Generation and Output

The final stage generates multiple C++ files with appropriate headers and function mappings.

**Output Generation Process**
```mermaid
graph TD
    STARTGEN["Recompile(headerFilePath)"] --> GENCONFIG["Generate ppc_config.h"]
    GENCONFIG --> GENCONTEXT["Generate ppc_context.h"]
    GENCONTEXT --> GENSHARED["Generate ppc_recomp_shared.h"]
    GENSHARED --> GENMAPPING["Generate ppc_func_mapping.cpp"]
    GENMAPPING --> GENIMPLS["Generate ppc_recomp.*.cpp Files"]
    
    subgraph "Header Generation"
        GENCONFIG --> CONFIGDEFS["Configuration Defines"]
        GENCONFIG --> IMAGEBOUNDS["PPC_IMAGE_BASE/SIZE"]
        GENCONFIG --> CODEBOUNDS["PPC_CODE_BASE/SIZE"]
    end
    
    subgraph "Implementation Generation"  
        GENIMPLS --> SPLITFILES["Split Functions Across Files"]
        SPLITFILES --> LOCALVARS["Generate Local Variable Declarations"]
        LOCALVARS --> FUNCBODY["Generate Function Bodies"]
    end
    
    subgraph "Function Mapping"
        GENMAPPING --> MAPARRAY["PPCFuncMapping Array"]
        MAPARRAY --> ADDRMAP["Address to Function Mapping"]
    end
```

### Generated File Structure
The engine produces several key files:

1. **`ppc_config.h`**: Configuration defines and memory layout constants
2. **`ppc_context.h`**: PowerPC execution context structure  
3. **`ppc_recomp_shared.h`**: Function declarations and shared definitions
4. **`ppc_func_mapping.cpp`**: Address-to-function mapping table
5. **`ppc_recomp.*.cpp`**: Implementation files (split every 256 functions)

### Local Variable Optimization
The system tracks register usage throughout function recompilation and generates local variable declarations only for registers actually used, improving compilation performance and reducing memory overhead.

### File Splitting and Caching
Large executables are split across multiple `.cpp` files to improve build times. The system uses XXH3 hashing to detect file changes and avoid unnecessary recompilation.

Sources: [XenonRecomp/recompiler.cpp:2503-2620](), [XenonRecomp/recompiler.cpp:2622-2669]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [XenonRecomp/recompiler_config.cpp](XenonRecomp/recompiler_config.cpp)

</details>



The Configuration System manages TOML-based configuration files that control the recompilation process, optimization settings, and runtime function addresses. This system provides a declarative way to specify XEX file locations, enable optimizations, define function boundaries, and configure advanced features like mid-assembly hooks and switch table handling.

For information about switch table detection and analysis, see [Analysis Tools](#6). For details about the recompilation pipeline that uses this configuration, see [Core Recompilation Engine](#3).

## Configuration Architecture

The configuration system is built around the `RecompilerConfig` class which loads and validates TOML configuration files using the tomlplusplus library.

```mermaid
graph TD
    TOMLFILE["TOML Configuration File"] --> CONFIGLOAD["RecompilerConfig::Load()"]
    CONFIGLOAD --> PARSETOML["toml::parse_file()"]
    PARSETOML --> MAINSECT["[main] Section Processing"]
    PARSETOML --> MIDASMHOOKS["[[midasm_hook]] Processing"]
    PARSETOML --> SWITCHTABLES["Switch Table File Loading"]
    
    MAINSECT --> FILEPATHS["File Path Configuration"]
    MAINSECT --> OPTIMIZATIONS["Optimization Flags"]
    MAINSECT --> RUNTIMEFUNCS["Runtime Function Addresses"]
    MAINSECT --> FUNCBOUNDS["Function Boundaries"]
    MAINSECT --> INVALIDINSTR["Invalid Instructions"]
    
    SWITCHTABLES --> SWITCHTOML["Switch Table TOML Parse"]
    SWITCHTOML --> SWITCHDATA["RecompilerSwitchTable Objects"]
    
    MIDASMHOOKS --> HOOKDATA["RecompilerMidAsmHook Objects"]
    
    FILEPATHS --> RECOMPCONFIG["RecompilerConfig Instance"]
    OPTIMIZATIONS --> RECOMPCONFIG
    RUNTIMEFUNCS --> RECOMPCONFIG
    FUNCBOUNDS --> RECOMPCONFIG
    INVALIDINSTR --> RECOMPCONFIG
    SWITCHDATA --> RECOMPCONFIG
    HOOKDATA --> RECOMPCONFIG
```

Sources: [XenonRecomp/recompiler_config.cpp:1-137](), [README.md:111-239]()

## Configuration File Structure

The TOML configuration file follows a structured format with multiple sections that map directly to `RecompilerConfig` class members:

```mermaid
graph LR
    subgraph "TOML Structure"
        MAIN["[main]<br/>Core settings"]
        MIDASM["[[midasm_hook]]<br/>Hook definitions"]
        SWITCH["switch_table_file_path<br/>External TOML file"]
    end
    
    subgraph "RecompilerConfig Members"
        FILEPATH["filePath<br/>patchFilePath<br/>outDirectoryPath"]
        OPTFLAGS["skipLr, skipMsr<br/>ctrAsLocalVariable<br/>xerAsLocalVariable"]
        ADDRESSES["restGpr14Address<br/>saveGpr14Address<br/>longJmpAddress"]
        FUNCTIONS["functions<br/>std::unordered_map"]
        INVALID["invalidInstructions<br/>std::unordered_map"]
        HOOKS["midAsmHooks<br/>std::unordered_map"]
        SWITCHES["switchTables<br/>std::unordered_map"]
    end
    
    MAIN --> FILEPATH
    MAIN --> OPTFLAGS
    MAIN --> ADDRESSES
    MAIN --> FUNCTIONS
    MAIN --> INVALID
    MIDASM --> HOOKS
    SWITCH --> SWITCHES
```

Sources: [XenonRecomp/recompiler_config.cpp:12-94](), [README.md:109-129]()

## Main Configuration Section

The `[main]` section contains essential file paths and optimization settings loaded by `RecompilerConfig::Load()`:

| Property | Type | Purpose | RecompilerConfig Member |
|----------|------|---------|-------------------------|
| `file_path` | String | XEX file location | `filePath` |
| `patch_file_path` | String | XEXP patch file location | `patchFilePath` |
| `patched_file_path` | String | Output patched XEX location | `patchedFilePath` |
| `out_directory_path` | String | C++ output directory | `outDirectoryPath` |
| `switch_table_file_path` | String | Jump table definitions file | `switchTableFilePath` |

All paths are resolved relative to the configuration file directory, stored in `directoryPath`.

Sources: [XenonRecomp/recompiler_config.cpp:15-19](), [README.md:122-128]()

## Optimization Configuration

The configuration system supports multiple optimization flags that control code generation behavior:

```mermaid
graph TD
    OPTCONFIG["Optimization Configuration"] --> LINKREGISTER["skip_lr<br/>Skip link register handling"]
    OPTCONFIG --> MSR["skip_msr<br/>Skip MSR register handling"]
    OPTCONFIG --> LOCALVARS["Local Variable Optimizations"]
    
    LOCALVARS --> CTR["ctr_as_local<br/>Count register as local"]
    LOCALVARS --> XER["xer_as_local<br/>XER register as local"]
    LOCALVARS --> RESERVED["reserved_as_local<br/>Reserved register as local"]
    LOCALVARS --> CR["cr_as_local<br/>Condition registers as local"]
    LOCALVARS --> NONARG["non_argument_as_local<br/>Non-argument registers as local"]
    LOCALVARS --> NONVOL["non_volatile_as_local<br/>Non-volatile registers as local"]
    
    LINKREGISTER --> CONFIGLOAD["RecompilerConfig::Load()"]
    MSR --> CONFIGLOAD
    CTR --> CONFIGLOAD
    XER --> CONFIGLOAD
    RESERVED --> CONFIGLOAD
    CR --> CONFIGLOAD
    NONARG --> CONFIGLOAD
    NONVOL --> CONFIGLOAD
```

These flags are loaded as boolean values and stored in corresponding `RecompilerConfig` member variables like `skipLr`, `ctrAsLocalVariable`, and `nonVolatileRegistersAsLocalVariables`.

Sources: [XenonRecomp/recompiler_config.cpp:21-28](), [README.md:132-143]()

## Runtime Function Address Configuration

The configuration system manages addresses for essential runtime functions that must be correctly identified for proper recompilation:

| Function Type | TOML Property | RecompilerConfig Member | Validation |
|---------------|---------------|-------------------------|------------|
| Register Restore (GPR+LR) | `restgprlr_14_address` | `restGpr14Address` | Required (error if 0) |
| Register Save (GPR+LR) | `savegprlr_14_address` | `saveGpr14Address` | Required (error if 0) |
| FPR Restore | `restfpr_14_address` | `restFpr14Address` | Required (error if 0) |
| FPR Save | `savefpr_14_address` | `saveFpr14Address` | Required (error if 0) |
| VMX Restore (v14-v31) | `restvmx_14_address` | `restVmx14Address` | Required (error if 0) |
| VMX Save (v14-v31) | `savevmx_14_address` | `saveVmx14Address` | Required (error if 0) |
| VMX Restore (v64+) | `restvmx_64_address` | `restVmx64Address` | Required (error if 0) |
| VMX Save (v64+) | `savevmx_64_address` | `saveVmx64Address` | Required (error if 0) |
| longjmp Function | `longjmp_address` | `longJmpAddress` | Optional |
| setjmp Function | `setjmp_address` | `setJmpAddress` | Optional |

The configuration loader validates that all required runtime function addresses are specified and prints error messages for missing ones.

Sources: [XenonRecomp/recompiler_config.cpp:30-48](), [README.md:147-180]()

## Function Boundaries and Invalid Instructions

The configuration system allows explicit definition of function boundaries and invalid instruction ranges:

```mermaid
graph LR
    subgraph "TOML Arrays"
        FUNCARRAY["functions = [<br/>{address, size},<br/>{address, size}<br/>]"]
        INVALIDARRAY["invalid_instructions = [<br/>{data, size},<br/>{data, size}<br/>]"]
    end
    
    subgraph "RecompilerConfig Storage"
        FUNCMAP["functions<br/>std::unordered_map<br/><uint32_t, uint32_t>"]
        INVALIDMAP["invalidInstructions<br/>std::unordered_map<br/><uint32_t, uint32_t>"]
    end
    
    FUNCARRAY --> FUNCPROCESSING["Array Processing Loop"]
    INVALIDARRAY --> INVALIDPROCESSING["Array Processing Loop"]
    
    FUNCPROCESSING --> FUNCMAP
    INVALIDPROCESSING --> INVALIDMAP
```

Function boundaries are stored as address-to-size mappings, while invalid instructions are stored as data-to-size mappings for skipping specific byte patterns during recompilation.

Sources: [XenonRecomp/recompiler_config.cpp:50-70](), [README.md:184-205]()

## Mid-Assembly Hook System

Mid-assembly hooks allow insertion of custom function calls at specific instruction addresses during recompilation:

```mermaid
graph TD
    HOOKDEF["[[midasm_hook]]<br/>TOML Definition"] --> HOOKPROPS["Hook Properties"]
    
    HOOKPROPS --> NAME["name<br/>Function name"]
    HOOKPROPS --> ADDRESS["address<br/>Insertion point"]
    HOOKPROPS --> REGISTERS["registers[]<br/>Parameter registers"]
    HOOKPROPS --> BEHAVIOR["Hook Behavior"]
    
    BEHAVIOR --> RETURN["return<br/>Immediate return"]
    BEHAVIOR --> CONDITIONAL["return_on_true/false<br/>Conditional returns"]
    BEHAVIOR --> JUMP["jump_address<br/>Direct jumps"]
    BEHAVIOR --> CONDJUMP["jump_address_on_true/false<br/>Conditional jumps"]
    BEHAVIOR --> TIMING["after_instruction<br/>Placement timing"]
    
    HOOKPROPS --> VALIDATION["Validation Logic"]
    VALIDATION --> CONFLICTS["Check mutual exclusions"]
    VALIDATION --> HOOKMAPSTORE["midAsmHooks Storage<br/>std::unordered_map<uint32_t, RecompilerMidAsmHook>"]
```

The hook system includes validation logic to prevent conflicting configurations, such as mixing direct returns with conditional operations.

Sources: [XenonRecomp/recompiler_config.cpp:96-136](), [README.md:207-238]()

## Switch Table Integration

The configuration system integrates with external switch table definitions generated by XenonAnalyse:

```mermaid
graph LR
    MAINTOML["Main TOML Config"] --> SWITCHTABLEPATH["switch_table_file_path"]
    SWITCHTABLEPATH --> EXTERNALSWITCHTOML["External Switch Table<br/>TOML File"]
    
    EXTERNALSWITCHTOML --> SWITCHPARSER["toml::parse_file()<br/>Switch table parsing"]
    SWITCHPARSER --> SWITCHARRAY["switch[] array<br/>processing"]
    
    SWITCHARRAY --> SWITCHENTRY["Switch Table Entry"]
    SWITCHENTRY --> BASE["base<br/>Switch base address"]
    SWITCHENTRY --> REGISTER["r<br/>Register number"]
    SWITCHENTRY --> LABELS["labels[]<br/>Jump target addresses"]
    
    BASE --> SWITCHTABLEMAP["switchTables<br/>std::unordered_map<br/><uint32_t, RecompilerSwitchTable>"]
    REGISTER --> SWITCHTABLEMAP
    LABELS --> SWITCHTABLEMAP
```

The switch table data is loaded from separate TOML files and stored in `RecompilerSwitchTable` objects containing base addresses, register numbers, and label arrays.

Sources: [XenonRecomp/recompiler_config.cpp:72-93](), [README.md:117-128]()

## Configuration Loading Process

The `RecompilerConfig::Load()` method follows a structured loading and validation process:

```mermaid
flowchart TD
    START["RecompilerConfig::Load()"] --> EXTRACTDIR["Extract directory path<br/>from config file path"]
    EXTRACTDIR --> PARSETOML["toml::parse_file()<br/>Parse main config"]
    
    PARSETOML --> MAINCHECK{"[main] section<br/>exists?"}
    MAINCHECK -->|Yes| LOADMAIN["Load main section<br/>File paths, optimizations<br/>Runtime addresses"]
    MAINCHECK -->|No| SKIPMAIN["Skip main section"]
    
    LOADMAIN --> VALIDATEADDR["Validate runtime addresses<br/>Print errors for missing<br/>required addresses"]
    
    VALIDATEADDR --> LOADFUNCTIONS["Load functions array<br/>Store in functions map"]
    LOADFUNCTIONS --> LOADINVALID["Load invalid_instructions<br/>Store in invalidInstructions map"]
    
    LOADINVALID --> CHECKSWITCHTABLE{"switch_table_file_path<br/>specified?"}
    CHECKSWITCHTABLE -->|Yes| LOADSWITCHTABLE["Parse switch table TOML<br/>Load switch definitions"]
    CHECKSWITCHTABLE -->|No| SKIPSWITCHTABLE["Skip switch tables"]
    
    LOADSWITCHTABLE --> LOADHOOKS["Load [[midasm_hook]]<br/>arrays"]
    SKIPSWITCHTABLE --> LOADHOOKS
    SKIPMAIN --> LOADHOOKS
    
    LOADHOOKS --> VALIDATEHOOKS["Validate hook configurations<br/>Check mutual exclusions"]
    VALIDATEHOOKS --> END["Configuration loaded"]
```

Sources: [XenonRecomp/recompiler_config.cpp:3-137]()

---

# Page: Function Analysis and Discovery

# Function Analysis and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XenonRecomp/recompiler.cpp](XenonRecomp/recompiler.cpp)

</details>



This page documents the multi-stage function discovery process in XenonRecomp, which analyzes Xbox 360 code to identify function boundaries and prepare for recompilation. The system combines multiple complementary strategies including .pdata parsing, branch instruction analysis, and register save/restore function generation to achieve comprehensive function detection.

## Multi-Stage Function Discovery Process

The `Recompiler::Analyse()` method implements a systematic multi-stage approach to function discovery. Each stage targets different types of functions and code patterns to ensure comprehensive coverage of the Xbox 360 executable.

```mermaid
flowchart TD
    subgraph "Recompiler::Analyse() Multi-Stage Process"
        Start["Start Analysis"] --> RegFuncs["Stage 1: Generate Register Save/Restore Functions"]
        RegFuncs --> UserFuncs["Stage 2: Add User-Defined Functions"]
        UserFuncs --> PData["Stage 3: Parse .pdata Section"]
        PData --> BranchScan["Stage 4: Branch Instruction Scanning"]
        BranchScan --> IterativeDiscovery["Stage 5: Iterative Function Discovery"]
        IterativeDiscovery --> SortFunctions["Sort Functions by Address"]
        SortFunctions --> Complete["Analysis Complete"]
    end
    
    RegFuncs --> FunctionCollection["functions vector"]
    UserFuncs --> FunctionCollection
    PData --> FunctionCollection  
    BranchScan --> FunctionCollection
    IterativeDiscovery --> FunctionCollection
```

Sources: [XenonRecomp/recompiler.cpp:96-255]()
</thinking>

The process operates on the loaded `Image` object and populates the `functions` vector with discovered function boundaries, creating corresponding entries in `image.symbols` for each identified function.

## Stage 1: Register Save/Restore Function Generation

The first stage generates standard PowerPC register save/restore functions based on configuration addresses. These functions follow predictable patterns and are generated programmatically for registers 14-31 (GPR/FPR) and registers 14-31, 64-127 (VMX).

### Register Save/Restore Function Types

| Function Type | Address Config | Symbol Pattern | Size Formula |
|---------------|----------------|----------------|--------------|
| GPR Restore | `restGpr14Address` | `__restgprlr_{i}` | `(32-i)*4 + 12` |
| GPR Save | `saveGpr14Address` | `__savegprlr_{i}` | `(32-i)*4 + 8` |
| FPR Restore | `restFpr14Address` | `__restfpr_{i}` | `(32-i)*4 + 4` |
| FPR Save | `saveFpr14Address` | `__savefpr_{i}` | `(32-i)*4 + 4` |
| VMX Restore | `restVmx14Address`, `restVmx64Address` | `__restvmx_{i}` | `(32-i)*8 + 4` or `(128-i)*8 + 4` |
| VMX Save | `saveVmx14Address`, `saveVmx64Address` | `__savevmx_{i}` | `(32-i)*8 + 4` or `(128-i)*8 + 4` |

```mermaid
flowchart TB
    subgraph "Register Function Generation Loop"
        LoopStart["for i = 14 to 127"] --> CheckGPR["i < 32?"]
        CheckGPR -->|Yes| GenGPR["Generate GPR Functions<br>restgprlr/savegprlr"]
        CheckGPR -->|Yes| GenFPR["Generate FPR Functions<br>restfpr/savefpr"]
        CheckGPR -->|Yes| GenVMX14["Generate VMX 14-31<br>restvmx/savevmx"]
        
        CheckGPR -->|No| CheckVMX64["i >= 64?"]
        CheckVMX64 -->|Yes| GenVMX64["Generate VMX 64-127<br>restvmx/savevmx"]
        
        GenGPR --> AddToFunctions["functions.emplace_back()"]
        GenFPR --> AddToFunctions
        GenVMX14 --> AddToFunctions
        GenVMX64 --> AddToFunctions
        
        AddToFunctions --> AddSymbol["image.symbols.emplace()"]
        AddSymbol --> LoopStart
    end
```

Sources: [XenonRecomp/recompiler.cpp:98-169]()

## Stage 2: User-Defined Functions

Functions explicitly defined in the TOML configuration (`config.functions`) are processed. Each entry contains an address-size pair that gets added to the functions collection.

```mermaid
flowchart LR
    ConfigFunctions["config.functions<br>std::vector<std::pair<uint32_t, size_t>>"] --> Loop["for address, size"]
    Loop --> CreateFunc["functions.emplace_back(address, size)"]
    CreateFunc --> CreateSymbol["image.symbols.emplace<br>sub_{address:X}"]
```

Sources: [XenonRecomp/recompiler.cpp:171-175]()

## Stage 3: .pdata Section Analysis

The `.pdata` section contains `IMAGE_CE_RUNTIME_FUNCTION` structures that describe exception handling information and function boundaries. The system processes these entries to extract function locations and sizes.

### .pdata Processing Details

```mermaid
flowchart TB
    subgraph "PData Section Processing"
        FindPData["image.Find('.pdata')"] --> CalcCount["count = pdata.size / sizeof(IMAGE_CE_RUNTIME_FUNCTION)"]
        CalcCount --> CastPointer["pf = (IMAGE_CE_RUNTIME_FUNCTION*)pdata.data"]
        
        CastPointer --> LoopEntries["for i = 0 to count"]
        LoopEntries --> ByteSwap["ByteSwap(fn.BeginAddress, fn.Data)"]
        ByteSwap --> CheckExists["image.symbols.find(fn.BeginAddress)"]
        CheckExists -->|"Not Found"| CreateFunction["functions.emplace_back()"]
        CheckExists -->|"Found"| SkipEntry["Skip Entry"]
        
        CreateFunction --> SetBase["f.base = fn.BeginAddress"]
        SetBase --> SetSize["f.size = fn.FunctionLength * 4"]
        SetSize --> AddSymbol["image.symbols.emplace<br>sub_{base:X}"]
    end
```

The `IMAGE_CE_RUNTIME_FUNCTION` structure fields:
- `BeginAddress`: Function start address (byte-swapped from big-endian)
- `Data`: Contains `FunctionLength` in the lower bits
- `FunctionLength`: Function size in 32-bit instruction units

Sources: [XenonRecomp/recompiler.cpp:177-194]()

## Stage 4: Branch Instruction Analysis

The system scans all code sections for branch-with-link (`bl`) instructions to discover function call targets. This identifies functions that are called but may not appear in .pdata or configuration.

### Branch Instruction Scanning Process

```mermaid
flowchart TB
    subgraph "Branch Instruction Analysis"
        ScanSections["for section in image.sections"] --> CheckFlags["section.flags & SectionFlags_Code"]
        CheckFlags -->|Code Section| ScanInstructions["Scan 4-byte aligned instructions"]
        
        ScanInstructions --> ByteSwap["insn = ByteSwap(*(uint32_t*)data)"]
        ByteSwap --> CheckBranch["PPC_OP(insn) == PPC_OP_B && PPC_BL(insn)"]
        CheckBranch -->|BL Found| CalcTarget["address = base + offset + PPC_BI(insn)"]
        
        CalcTarget --> ValidateRange["address in section bounds?"]
        ValidateRange -->|Valid| CheckSymbol["image.symbols.find(address)"]
        CheckSymbol -->|"Not Found"| AnalyzeFunc["Function::Analyze()"]
        
        AnalyzeFunc --> CreateFunc["functions.emplace_back()"]
        CreateFunc --> AddSymbol["image.symbols.emplace<br>sub_{address:X}"]
        
        ValidateRange -->|Invalid| NextInstruction["data += 4"]
        CheckSymbol -->|Found| NextInstruction
        CheckBranch -->|No BL| NextInstruction
        NextInstruction --> ScanInstructions
    end
```

### PowerPC Branch Instruction Decoding

The system extracts branch targets using PowerPC instruction format macros:
- `PPC_OP(insn)`: Extract primary opcode (bits 0-5)
- `PPC_BL(insn)`: Check link bit (bit 31) 
- `PPC_BI(insn)`: Extract branch target offset (sign-extended)

Sources: [XenonRecomp/recompiler.cpp:196-222]()

## Stage 5: Iterative Function Discovery

The final stage performs iterative discovery by analyzing all remaining code that hasn't been identified as belonging to known functions. This catches functions missed by previous stages.

### Iterative Discovery Algorithm

```mermaid
flowchart TB
    subgraph "Iterative Function Discovery"
        StartScan["for section in image.sections"] --> CheckCodeSection["section.flags & SectionFlags_Code"]
        CheckCodeSection -->|Code| InitPointers["data = section.data<br>base = section.base"]
        
        InitPointers --> ScanLoop["while data < dataEnd"]
        ScanLoop --> CheckInvalid["config.invalidInstructions.find()"]
        CheckInvalid -->|Found| SkipInvalid["data += skip_bytes<br>base += skip_bytes"]
        
        CheckInvalid -->|Valid| CheckSymbol["fnSymbol = image.symbols.find(base)"]
        CheckSymbol -->|Found Function| SkipKnown["data += fnSymbol.size<br>base += fnSymbol.size"]
        CheckSymbol -->|Not Found| AnalyzeUnknown["Function::Analyze(data, remaining, base)"]
        
        AnalyzeUnknown --> CreateFunction["functions.emplace_back(fn)"]
        CreateFunction --> CreateSymbol["image.symbols.emplace<br>sub_{base:X}"]
        CreateSymbol --> AdvancePointer["data += fn.size<br>base += fn.size"]
        
        SkipInvalid --> ScanLoop
        SkipKnown --> ScanLoop
        AdvancePointer --> ScanLoop
    end
```

### Invalid Instruction Handling

The `config.invalidInstructions` map allows skipping known data embedded in code sections:
- Key: Invalid instruction bytes
- Value: Number of bytes to skip

This prevents the analyzer from treating embedded data as function code.

Sources: [XenonRecomp/recompiler.cpp:223-252]()

## Function::Analyze Implementation

The `Function::Analyze` static method performs detailed analysis of unknown code blocks to determine function boundaries. It takes raw code data and determines where a function logically ends by analyzing instruction patterns and control flow.

```mermaid
flowchart TB
    subgraph "Function::Analyze Static Method"
        Input["Function::Analyze(data, dataEnd-data, base)"] --> ScanInstructions["Scan Instructions Forward"]
        ScanInstructions --> AnalyzeFlow["Analyze Control Flow Patterns"]
        AnalyzeFlow --> DetectEnd["Detect Function End Points"]
        DetectEnd --> ReturnFunc["Return Function{base, size}"]
    end
    
    Input --> Parameters["Parameters:<br>uint8_t* data<br>size_t maxSize<br>uint32_t baseAddress"]
    ReturnFunc --> Result["Function Object with<br>Computed Boundaries"]
```

The method analyzes instruction sequences to identify natural function termination points such as:
- Return instructions (`blr`)
- Unconditional branches to external addresses
- Patterns indicating function epilogues

Sources: [XenonRecomp/recompiler.cpp:216, 245]()

## Function Collection and Sorting

After all discovery stages complete, the system performs final processing of the collected functions:

```mermaid
flowchart LR
    subgraph "Final Processing"
        AllStages["All 5 Discovery Stages"] --> FunctionsVector["functions vector<br>std::vector<Function>"]
        FunctionsVector --> SortCall["std::sort(functions.begin(), functions.end())"]
        SortCall --> Lambda["Lambda: lhs.base < rhs.base"]
        Lambda --> SortedFunctions["Sorted Functions by Address"]
        SortedFunctions --> RecompilePhase["Ready for Recompile Phase"]
    end
```

The sorting ensures functions are processed in address order during recompilation, which is important for:
- Generating consistent output files
- Proper handling of function-to-function relationships
- Debugging and analysis workflows

### Function Data Structure

Each `Function` object in the collection contains:

| Field | Type | Description |
|-------|------|-------------|
| `base` | `uint32_t` | Function start address |
| `size` | `size_t` | Function size in bytes |

Sources: [XenonRecomp/recompiler.cpp:254]()

## Function Symbol Management

Each identified function results in a symbol entry with:

1. A generated name (typically `sub_XXXXXX` where XXXXXX is the hexadecimal address)
2. The function's base address
3. The function's size
4. The symbol type (`Symbol_Function`)

These symbols are crucial for generating properly named C++ functions and establishing the connection between the original Xbox 360 code and the recompiled C++ code.

| Symbol Field | Description                              | Example         |
|--------------|------------------------------------------|-----------------|
| Name         | Function identifier                      | `sub_82000000`  |
| Address      | Function start address                   | `0x82000000`    |
| Size         | Function size in bytes                   | `64`            |
| Type         | Symbol type (always `Symbol_Function`)   | `Symbol_Function` |

Sources: [XenonRecomp/recompiler.cpp:107, 115, 123, 131, 139, 147, 174, 192, 217]()

## Recompilation Preparation

The function analysis and boundary detection phase is a prerequisite for the actual recompilation process. Once functions are identified and their boundaries are determined, the system can:

1. Generate appropriate C++ function declarations and implementations
2. Handle control flow correctly within and between functions
3. Maintain the semantic equivalence between the original Xbox 360 code and the recompiled C++ code

```mermaid
flowchart LR
    subgraph "Function Analysis to Recompilation"
        Analysis["Function Analysis"] --> Boundaries["Function Boundaries"]
        Boundaries --> Symbols["Symbol Generation"]
        Symbols --> Recompile["Function Recompilation"]
        Recompile --> CppOutput["C++ Output"]
    end
```

Sources: [XenonRecomp/recompiler.cpp:2285-2501]()

## Challenges and Edge Cases

Function boundary detection in binary code is inherently challenging due to:

1. Indirect jumps and function pointers
2. Data embedded within code sections
3. Compiler-specific patterns and optimizations
4. Hand-written assembly that may not follow standard patterns

The XenonRecomp system mitigates these challenges through multiple detection strategies and configuration options that allow manual specification of function boundaries when automatic detection fails.

## Integration with Switch Table Handling

Function analysis works closely with switch table detection (covered in [Switch Table Handling](#3.6)). During recompilation, detected switch tables influence control flow generation:

```mermaid
flowchart TB
    FuncAnalysis["Function Analysis"] --> FuncBoundaries["Function Boundaries"]
    SwitchAnalysis["Switch Table Analysis"] --> SwitchTables["Switch Tables"]
    
    FuncBoundaries --> Recompiler["Recompiler"]
    SwitchTables --> Recompiler
    
    Recompiler --> ControlFlow["Control Flow Generation"]
    ControlFlow --> CppOutput["C++ Function Output"]
```

Sources: [XenonRecomp/recompiler.cpp:610-635]()

The combination of accurate function boundary detection and switch table analysis enables the recompiler to generate C++ code that faithfully reproduces the control flow of the original Xbox 360 code.

---

# Page: Instruction Translation Pipeline

# Instruction Translation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XenonRecomp/pch.h](XenonRecomp/pch.h)
- [XenonRecomp/recompiler.cpp](XenonRecomp/recompiler.cpp)
- [XenonUtils/ppc_context.h](XenonUtils/ppc_context.h)

</details>



This document describes the instruction-level recompilation pipeline that translates individual PowerPC instructions into equivalent C++ code. The pipeline is implemented in the `Recompiler::Recompile` function and forms the core of the recompilation engine, converting each instruction through a switch statement architecture with register access helpers and C++ code generation patterns.

## Pipeline Overview

The instruction translation pipeline is centered around the `Recompiler::Recompile` function, which processes each PowerPC instruction through several stages: register access helper setup, mid-ASM hook processing, instruction switch statement dispatch, and C++ code generation.

### Recompiler::Recompile Function Signature

```mermaid
flowchart TD
    A[ppc_insn] --> B["Recompiler::Recompile"]
    C[Function] --> B
    D[uint32_t_base] --> B
    E[uint32_t_data] --> B
    F[switchTable] --> B
    G[localVariables] --> B
    H[csrState] --> B
    
    B --> I["Register Access Helpers"]
    I --> J["Mid-ASM Hook Processing"]
    J --> K["Instruction Switch Statement"]
    K --> L["C++ Code Generation"]
    L --> M["Generated C++ Code"]
    
    subgraph "Helper Functions"
        N["r() - GPR access"]
        O["f() - FPR access"] 
        P["v() - VR access"]
        Q["cr() - Condition register"]
        R["ctr(), xer(), temp()"]
    end
    
    I --> N
    I --> O
    I --> P
    I --> Q
    I --> R
```

Sources: [XenonRecomp/recompiler.cpp:257-265]()

## Register Access Helper System

The pipeline uses a set of lambda functions to generate appropriate C++ expressions for accessing PowerPC registers. These helpers determine whether registers should be accessed as local variables or through the context structure based on configuration flags.

### Register Access Helper Architecture

```mermaid
flowchart TD
    A["PowerPC Register Reference"] --> B{"Register Type?"}
    B -->|"r0-r31"| C["r() helper"]
    B -->|"f0-f31"| D["f() helper"]
    B -->|"v0-v127"| E["v() helper"]
    B -->|"cr0-cr7"| F["cr() helper"]
    B -->|"ctr"| G["ctr() helper"]
    B -->|"xer"| H["xer() helper"]
    
    C --> I{"Local Variable Config?"}
    I -->|"nonArgumentRegistersAsLocalVariables"| J["r3 → 'r3'"]
    I -->|"nonVolatileRegistersAsLocalVariables"| K["r14 → 'r14'"]
    I -->|"Default"| L["r3 → 'ctx.r3'"]
    
    D --> M{"FPR Local Config?"}
    M -->|"Local"| N["f14 → 'f14'"]
    M -->|"Context"| O["f14 → 'ctx.f14'"]
    
    J & K & L & N & O --> P["Generated C++ Expression"]
```

Sources: [XenonRecomp/recompiler.cpp:269-365]()

### Helper Function Implementation

The register access helpers are implemented as lambda functions within `Recompiler::Recompile`:

| Helper Function | Purpose | Configuration Dependencies |
|-----------------|---------|---------------------------|
| `r(size_t index)` | General purpose register access | `nonArgumentRegistersAsLocalVariables`, `nonVolatileRegistersAsLocalVariables` |
| `f(size_t index)` | Floating point register access | Same as GPR configuration |
| `v(size_t index)` | Vector register access | Special handling for v32-v63 and v64-v127 ranges |
| `cr(size_t index)` | Condition register access | `crRegistersAsLocalVariables` |
| `ctr()` | Count register access | `ctrAsLocalVariable` |
| `xer()` | XER register access | `xerAsLocalVariable` |
| `temp()`, `vTemp()`, `ea()` | Temporary variables | Always local variables |

Sources: [XenonRecomp/recompiler.cpp:269-365]()

## Switch Statement Architecture

The core of the translation pipeline is a massive switch statement that dispatches on `insn.opcode->id` to handle each PowerPC instruction type. The architecture handles instruction ID remapping, condition code updates, and specialized code generation patterns.

### Switch Statement Structure

```mermaid
flowchart TD
    A["insn.opcode->id"] --> B["Instruction ID Remapping"]
    B --> C["switch(id)"]
    
    C --> D["case PPC_INST_ADD"]
    C --> E["case PPC_INST_ADDI"] 
    C --> F["case PPC_INST_LWZ"]
    C --> G["case PPC_INST_STW"]
    C --> H["case PPC_INST_B"]
    C --> I["case PPC_INST_BL"]
    C --> J["case PPC_INST_FADD"]
    C --> K["case PPC_INST_LVX"]
    C --> L["... 200+ more cases"]
    
    D --> M["println arithmetic C++ code"]
    E --> N["println immediate arithmetic C++ code"]
    F --> O["println load C++ code"]
    G --> P["println store C++ code"]
    H --> Q["println branch C++ code"]
    I --> R["println call C++ code"]
    J --> S["println float arithmetic C++ code"]
    K --> T["println vector load C++ code"]
```

Sources: [XenonRecomp/recompiler.cpp:520-526](), [XenonRecomp/recompiler.cpp:526-2250]()

### Instruction ID Handling

The pipeline includes special handling for instructions that don't disassemble correctly:

```cpp
// Handling instructions that don't disassemble correctly for some reason here
if (id == PPC_INST_VUPKHSB128 && insn.operands[2] == 0x60) id = PPC_INST_VUPKHSH128;
else if (id == PPC_INST_VUPKLSB128 && insn.operands[2] == 0x60) id = PPC_INST_VUPKLSH128;
```

Sources: [XenonRecomp/recompiler.cpp:523-524]()

### Major Instruction Categories

| Category | Example Instructions | Line Range |
|----------|---------------------|------------|
| Arithmetic | `PPC_INST_ADD`, `PPC_INST_ADDI`, `PPC_INST_SUB` | 528-569 |
| Logical | `PPC_INST_AND`, `PPC_INST_OR`, `PPC_INST_XOR` | 571-591 |
| Load/Store | `PPC_INST_LWZ`, `PPC_INST_STW`, `PPC_INST_LBZ` | 1018-1233 |
| Branches | `PPC_INST_B`, `PPC_INST_BL`, `PPC_INST_BLR` | 597-740 |
| Floating Point | `PPC_INST_FADD`, `PPC_INST_FSUB`, `PPC_INST_FMUL` | 878-1016 |
| Vector | `PPC_INST_LVX`, `PPC_INST_STVX`, `PPC_INST_VADDFP` | 1136-2250 |

Sources: [XenonRecomp/recompiler.cpp:526-2250]()

## C++ Code Generation Patterns

The pipeline generates C++ code using consistent patterns through the `println` function. Each instruction case generates one or more C++ statements that implement the PowerPC instruction's semantics.

### Code Generation Architecture

```mermaid
flowchart TD
    A["println function"] --> B["Format C++ Statement"]
    B --> C["Register Access Substitution"] 
    C --> D["Operand Value Insertion"]
    D --> E["Generated C++ Line"]
    
    F["Instruction Handler"] --> G["Generate Operation Code"]
    G --> H["Handle Condition Updates"]
    H --> I["Handle Side Effects"]
    
    A --> F
    E --> J["Accumulated C++ Function"]
    
    subgraph "Common Patterns"
        K["r().u64 = r().u64 + r().u64 - Arithmetic"]
        L["PPC_LOAD_U32() - Memory Access"]  
        M["goto loc_ADDR - Control Flow"]
        N["printSetFlushMode() - FP Mode"]
    end
```

Sources: [XenonRecomp/recompiler.cpp:266](), [XenonRecomp/recompiler.cpp:528-2250]()

### Instruction Translation Examples

#### Arithmetic Instructions
```cpp
case PPC_INST_ADD:
    println("\t{}.u64 = {}.u64 + {}.u64;", r(insn.operands[0]), r(insn.operands[1]), r(insn.operands[2]));
    if (strchr(insn.opcode->name, '.'))
        println("\t{}.compare<int32_t>({}.s32, 0, {});", cr(0), r(insn.operands[0]), xer());
    break;
```

#### Memory Operations
```cpp
case PPC_INST_LWZ:
    print("\t{}.u64 = PPC_LOAD_U32(", r(insn.operands[0]));
    if (insn.operands[2] != 0)
        print("{}.u32 + ", r(insn.operands[2]));
    println("{});", int32_t(insn.operands[1]));
    break;
```

#### Control Flow
```cpp
case PPC_INST_B:
    if (insn.operands[0] < fn.base || insn.operands[0] >= fn.base + fn.size)
    {
        printFunctionCall(insn.operands[0]);
        println("\treturn;");
    }
    else
    {
        println("\tgoto loc_{:X};", insn.operands[0]);
    }
    break;
```

Sources: [XenonRecomp/recompiler.cpp:528-532](), [XenonRecomp/recompiler.cpp:1215-1220](), [XenonRecomp/recompiler.cpp:597-607]()

### Memory Access Macros

The pipeline generates calls to memory access macros defined in `ppc_context.h`:

| Macro | Purpose | Endianness Handling |
|-------|---------|-------------------|
| `PPC_LOAD_U8(x)` | 8-bit load | No conversion needed |
| `PPC_LOAD_U16(x)` | 16-bit load | `__builtin_bswap16` |
| `PPC_LOAD_U32(x)` | 32-bit load | `__builtin_bswap32` |
| `PPC_LOAD_U64(x)` | 64-bit load | `__builtin_bswap64` |
| `PPC_STORE_*` | Store operations | Corresponding byte swaps |
| `PPC_MM_*` | MMIO operations | Special handling for memory-mapped I/O |

Sources: [XenonUtils/ppc_context.h:34-102]()

## Advanced Pipeline Features

The instruction translation pipeline includes several advanced features for handling complex translation scenarios and optimizations.

### Mid-ASM Hook System

The pipeline supports injecting custom C++ code through mid-assembly hooks that can be executed before or after instruction translation.

```mermaid
flowchart TD
    A["Instruction Address"] --> B["config.midAsmHooks.find(base)"]
    B --> C{"Hook Found?"}
    C -->|"Yes"| D["Check beforeInstruction flag"]
    C -->|"No"| E["Process Instruction Normally"]
    
    D --> F{"Before Instruction?"}
    F -->|"Yes"| G["Execute Hook Before"]
    F -->|"No"| H["Process Instruction"]
    
    G --> H
    H --> I{"After Instruction?"}
    I -->|"Yes"| J["Execute Hook After"]
    I -->|"No"| K["Continue Pipeline"]
    
    J --> K
    
    subgraph "Hook Execution Types"
        L["Simple Call - hook(ctx, base)"]
        M["Boolean Return - Control Flow"]
        N["Jump to Address"]
        O["Return from Function"]
    end
```

Sources: [XenonRecomp/recompiler.cpp:436-515](), [XenonRecomp/recompiler.cpp:517-518]()

### CSR State Management

For floating-point instructions, the pipeline manages the Control and Status Register (CSR) state to ensure correct floating-point behavior:

```cpp
auto printSetFlushMode = [&](bool enable)
{
    auto newState = enable ? CSRState::VMX : CSRState::FPU;
    if (csrState != newState)
    {
        auto prefix = enable ? "enable" : "disable";
        auto suffix = csrState != CSRState::Unknown ? "Unconditional" : "";
        println("\tctx.fpscr.{}FlushMode{}();", prefix, suffix);
        csrState = newState;
    }
};
```

Sources: [XenonRecomp/recompiler.cpp:423-434]()

### Switch Table Translation

When the pipeline encounters a `BCTR` instruction with a known switch table, it generates a C++ switch statement:

```cpp
case PPC_INST_BCTR:
    if (switchTable != config.switchTables.end())
    {
        println("\tswitch ({}.u64) {{", r(switchTable->second.r));
        for (size_t i = 0; i < switchTable->second.labels.size(); i++)
        {
            println("\tcase {}:", i);
            auto label = switchTable->second.labels[i];
            if (label < fn.base || label >= fn.base + fn.size)
            {
                println("\t\t// ERROR: 0x{:X}", label);
                println("\t\treturn;");
            }
            else
            {
                println("\t\tgoto loc_{:X};", label);
            }
        }
        println("\tdefault:");
        println("\t\t__builtin_unreachable();");
        println("\t}}");
    }
```

Sources: [XenonRecomp/recompiler.cpp:609-633]()

### Special Function Call Handling

The pipeline has specialized handling for certain system functions:

| Function Type | Address Check | Generated Code |
|---------------|---------------|----------------|
| `longjmp` | `config.longJmpAddress` | `longjmp(*reinterpret_cast<jmp_buf*>(base + r3.u32), r4.s32)` |
| `setjmp` | `config.setJmpAddress` | Context save/restore with return value handling |
| Standard functions | Symbol table lookup | `functionName(ctx, base)` |
| Save/restore functions | Name pattern matching | Skip generation for local variable optimization |

Sources: [XenonRecomp/recompiler.cpp:372-405]()

### Local Variable Tracking

The pipeline tracks which registers are used as local variables to generate appropriate declarations:

```cpp
struct RecompilerLocalVariables
{
    std::array<bool, 32> r;
    std::array<bool, 32> f; 
    std::array<bool, 128> v;
    std::array<bool, 8> cr;
    bool ctr, xer, reserved, temp, vTemp, env, ea;
};
```

This tracking enables optimizations where frequently-used registers become local variables instead of context structure fields.

Sources: [XenonRecomp/recompiler.h:270-285]()

## Special Translation Features

### Switch Table Handling

When the recompiler identifies a computed branch through the count register (BCTR instruction), it can translate it to a C++ switch statement if a known switch table is available.

```mermaid
flowchart TD
    A["BCTR Instruction Detected"] --> B{"Switch Table Available?"}
    B -->|Yes| C["Generate Switch Statement"]
    B -->|No| D["Generate Indirect Function Call"]
    
    C --> E["Generate Case Entries for Each Target"]
    E --> F["Generate Jump for Each Case"]
    
    D --> G["Call Indirect Function Pointer"]
```

Sources: [XenonRecomp/recompiler.cpp:609-640]()

### Mid-Assembly Hooks

The recompiler supports injecting custom C++ code during translation through "mid-assembly hooks". These hooks can be inserted before or after specific instructions.

Sources: [XenonRecomp/recompiler.cpp:436-515]()

### Floating Point Mode Management

For floating-point instructions, the recompiler manages the floating-point mode to ensure correct behavior:

```
// Example of flush mode management:
printSetFlushMode(false);
println("\t{}.f64 = {}.f64 + {}.f64;", f(insn.operands[0]), f(insn.operands[1]), f(insn.operands[2]));
```

Sources: [XenonRecomp/recompiler.cpp:423-434](), [XenonRecomp/recompiler.cpp:873-1016]()

## Comprehensive Instruction Support

The recompiler supports a wide range of PowerPC instructions, including:

| Instruction Category | Examples | Notes |
|----------------------|----------|-------|
| Arithmetic | ADD, ADDI, SUB, NEG, MUL, DIV | Including variants with update of condition registers |
| Logical | AND, OR, XOR, NAND | Bit manipulation operations |
| Load/Store | LWZ, LBZ, STW, STB | Memory access operations |
| Branch/Jump | B, BL, BLR, BCTR | Control flow operations |
| Condition | CMP, CMPL | Comparison operations |
| Rotates/Shifts | RLWINM, SLD, SRD | Bit shifting operations |
| Floating Point | FADD, FSUB, FMUL | Arithmetic on floating point registers |
| Vector/SIMD | LVX, STVX, VADDFP | Operations on vector registers |
| System | MTSPR, MFSPR | Special register operations |

Sources: [XenonRecomp/recompiler.cpp:526-2250](), [thirdparty/disasm/ppc-inst.h:1-1846]()

## Translation Process Summary

The instruction translation process in XenonRecomp follows these key steps:

1. Decoding the raw PowerPC instruction to identify its type and operands
2. Determining the appropriate C++ representation based on instruction type
3. Generating register access expressions to reference PowerPC registers in C++
4. Creating C++ code that performs the equivalent operation
5. Handling special cases like condition code updates, overflow flags, and vector operations
6. Applying any mid-assembly hooks for custom code injection

This process is the heart of XenonRecomp, allowing it to transform Xbox 360 code into equivalent C++ code that can be compiled and executed on other platforms.

---

# Page: PowerPC Execution Context

# PowerPC Execution Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XenonRecomp/pch.h](XenonRecomp/pch.h)
- [XenonUtils/ppc_context.h](XenonUtils/ppc_context.h)

</details>



The PowerPC Execution Context system manages the complete CPU state representation for recompiled Xbox 360 PowerPC code. This includes all processor registers, memory access patterns, floating-point control, and platform-specific optimizations. The context serves as the bridge between the original PowerPC architecture and the host x86/ARM64 systems where the recompiled code executes.

For information about the instruction-level translation that uses this context, see [Instruction Translation Pipeline](#3.3). For configuration of register optimization strategies, see [Configuration System](#3.1).

## Register Architecture Overview

The PowerPC execution context implements a comprehensive register file that mirrors the Xbox 360's PowerPC architecture. The system uses conditional compilation to optimize register allocation based on usage patterns.

```mermaid
graph TB
    subgraph "PPCContext Structure"
        GPR["General Purpose Registers<br/>r0-r31<br/>PPCRegister"]
        FPR["Floating Point Registers<br/>f0-f31<br/>PPCRegister"]
        VR["Vector Registers<br/>v0-v127<br/>PPCVRegister"]
        SPR["Special Purpose Registers<br/>lr, ctr, xer<br/>Various types"]
        CR["Condition Registers<br/>cr0-cr7<br/>PPCCRRegister"]
        FPSCR["FP Status/Control<br/>fpscr<br/>PPCFPSCRRegister"]
    end
    
    subgraph "Conditional Compilation"
        NONVOL["PPC_CONFIG_NON_VOLATILE_AS_LOCAL<br/>Excludes r14-r31, f14-f31"]
        NONARG["PPC_CONFIG_NON_ARGUMENT_AS_LOCAL<br/>Excludes r0,r2,r11,r12,f0"]
        CTRLOC["PPC_CONFIG_CTR_AS_LOCAL<br/>Excludes ctr register"]
        XERLOC["PPC_CONFIG_XER_AS_LOCAL<br/>Excludes xer register"]
        CRLOC["PPC_CONFIG_CR_AS_LOCAL<br/>Excludes cr0-cr7"]
    end
    
    GPR -.-> NONVOL
    GPR -.-> NONARG
    FPR -.-> NONVOL
    FPR -.-> NONARG
    VR -.-> NONVOL
    VR -.-> NONARG
    SPR -.-> CTRLOC
    SPR -.-> XERLOC
    CR -.-> CRLOC
```

**Sources:** [XenonUtils/ppc_context.h:304-545]()

## Context Structure Layout

The `PPCContext` struct is carefully aligned and organized to optimize memory access patterns and cache locality. The structure uses 64-byte alignment to match cache line boundaries.

```mermaid
graph LR
    subgraph "PPCContext Memory Layout"
        subgraph "General Purpose Registers"
            R3["r3<br/>PPCRegister"]
            R0["r0*<br/>PPCRegister"]
            R1["r1<br/>PPCRegister"]
            R2["r2*<br/>PPCRegister"]
            RMORE["r4-r13<br/>PPCRegister[]"]
            R14TO31["r14-r31*<br/>PPCRegister[]"]
        end
        
        subgraph "Control Registers"
            LR["lr*<br/>uint64_t"]
            CTR["ctr*<br/>PPCRegister"]
            XER["xer*<br/>PPCXERRegister"]
            MSR["msr*<br/>uint32_t"]
            CR["cr0-cr7*<br/>PPCCRRegister[]"]
        end
        
        subgraph "Floating Point"
            FPSCR["fpscr<br/>PPCFPSCRRegister"]
            F0["f0*<br/>PPCRegister"]
            F1TO13["f1-f13<br/>PPCRegister[]"]
            F14TO31["f14-f31*<br/>PPCRegister[]"]
        end
        
        subgraph "Vector Registers"
            V0TO13["v0-v13<br/>PPCVRegister[]"]
            V14TO63["v14-v63*<br/>PPCVRegister[]"]
            V64TO127["v64-v127*<br/>PPCVRegister[]"]
        end
    end
```

*Note: Registers marked with * are conditionally compiled based on optimization flags*

**Sources:** [XenonUtils/ppc_context.h:304-545]()

## Register Type System

The execution context uses a union-based register system that allows efficient access to different data types within the same storage location.

| Register Type | Purpose | Size | Alignment | Data Types |
|---------------|---------|------|-----------|------------|
| `PPCRegister` | General purpose and FP registers | 8 bytes | Natural | s8, u8, s16, u16, s32, u32, s64, u64, f32, f64 |
| `PPCXERRegister` | Fixed-point exception register | 3 bytes | Natural | so, ov, ca flags |
| `PPCCRRegister` | Condition register fields | 4 bytes | Natural | lt, gt, eq, so/un flags |
| `PPCVRegister` | Vector registers | 16 bytes | 16-byte | Arrays of various integer and float types |
| `PPCFPSCRRegister` | Floating-point control | 4 bytes | Natural | Platform-specific CSR management |

**Sources:** [XenonUtils/ppc_context.h:126-302]()

## Memory Access System

The memory access system handles the endianness conversion between PowerPC (big-endian) and host architectures (typically little-endian), along with memory-mapped I/O considerations.

```mermaid
graph TD
    subgraph "Memory Access Macros"
        LOAD["Load Operations<br/>PPC_LOAD_U8/16/32/64"]
        STORE["Store Operations<br/>PPC_STORE_U8/16/32/64"]
        MMIO_LOAD["MMIO Load Operations<br/>PPC_MM_LOAD_U8/16/32/64"]
        MMIO_STORE["MMIO Store Operations<br/>PPC_MM_STORE_U8/16/32/64"]
    end
    
    subgraph "Implementation Details"
        BSWAP["Byte Swapping<br/>__builtin_bswap16/32/64"]
        VOLATILE["Volatile Access<br/>volatile uint8_t/16_t/32_t/64_t*"]
        BASE["Base Pointer<br/>uint8_t* base"]
    end
    
    subgraph "Memory Layout"
        SIZE["PPC_MEMORY_SIZE<br/>0x100000000ull"]
        IMGBASE["PPC_IMAGE_BASE"]
        IMGSIZE["PPC_IMAGE_SIZE"]
        CODEBASE["PPC_CODE_BASE"]
    end
    
    LOAD --> BSWAP
    STORE --> BSWAP
    LOAD --> VOLATILE
    STORE --> VOLATILE
    MMIO_LOAD -.-> LOAD
    MMIO_STORE -.-> STORE
    
    VOLATILE --> BASE
    BASE --> SIZE
```

**Sources:** [XenonUtils/ppc_context.h:34-114]()

## Function Call Interface

The execution context defines a standardized interface for calling recompiled functions and managing indirect function calls through a lookup table mechanism.

```mermaid
graph LR
    subgraph "Function Interface"
        TYPEDEF["PPCFunc typedef<br/>void(PPCContext&, uint8_t*)"]
        MAPPING["PPCFuncMapping struct<br/>guest/host address pairs"]
        MAPPINGS["PPCFuncMappings[]<br/>Global mapping table"]
    end
    
    subgraph "Call Mechanisms"
        DIRECT["PPC_CALL_FUNC<br/>Direct function call"]
        INDIRECT["PPC_CALL_INDIRECT_FUNC<br/>Lookup table call"]
        LOOKUP["PPC_LOOKUP_FUNC<br/>Address resolution"]
    end
    
    subgraph "Function Attributes"
        FUNC["PPC_FUNC<br/>Function signature macro"]
        IMPL["PPC_FUNC_IMPL<br/>Implementation macro"]
        EXTERN["PPC_EXTERN_FUNC<br/>External declaration"]
        WEAK["PPC_WEAK_FUNC<br/>Weak symbol definition"]
        PROLOGUE["PPC_FUNC_PROLOGUE<br/>Assumption hints"]
    end
    
    TYPEDEF --> DIRECT
    MAPPING --> LOOKUP
    MAPPINGS --> LOOKUP
    LOOKUP --> INDIRECT
    
    FUNC --> IMPL
    IMPL --> EXTERN
    EXTERN --> WEAK
    WEAK --> PROLOGUE
```

**Sources:** [XenonUtils/ppc_context.h:27-124]()

## Floating Point Control System

The floating-point control system provides platform-abstracted management of rounding modes and denormal handling, supporting both x86/x64 and ARM64 architectures.

```mermaid
graph TB
    subgraph "PPCFPSCRRegister Platform Abstraction"
        CSR["csr<br/>uint32_t platform CSR"]
        HOSTGUEST["HostToGuest[]<br/>Rounding mode mapping"]
        GUESTHOST["GuestToHost[]<br/>Rounding mode mapping"]
    end
    
    subgraph "x86/x64 Implementation"
        X86_ROUND["RoundMask = SIMDE_MM_ROUND_MASK<br/>RoundShift = 13"]
        X86_FLUSH["FlushMask = FLUSH_ZERO | DENORMALS_ZERO"]
        X86_GET["getcsr() -> simde_mm_getcsr()"]
        X86_SET["setcsr() -> simde_mm_setcsr()"]
    end
    
    subgraph "ARM64 Implementation"
        ARM_ROUND["RoundMask = 3 << 22<br/>RoundShift = 22"]
        ARM_FLUSH["FlushMask = FZ | FZ16"]
        ARM_GET["getcsr() -> mrs fpcr"]
        ARM_SET["setcsr() -> msr fpcr"]
    end
    
    subgraph "Operations"
        LOADHOST["loadFromHost()<br/>Read host FP state"]
        STOREGUEST["storeFromGuest()<br/>Apply guest FP state"]
        FLUSHON["enableFlushMode()<br/>Conditional flush enable"]
        FLUSHOFF["disableFlushMode()<br/>Conditional flush disable"]
    end
    
    CSR --> X86_GET
    CSR --> ARM_GET
    CSR --> X86_SET
    CSR --> ARM_SET
    
    HOSTGUEST --> LOADHOST
    GUESTHOST --> STOREGUEST
    X86_FLUSH --> FLUSHON
    ARM_FLUSH --> FLUSHON
```

**Sources:** [XenonUtils/ppc_context.h:214-302]()

## Vector Operations and Helpers

The context includes extensive support for PowerPC Altivec vector operations through SIMD intrinsics and lookup tables for complex operations like permutations and shifts.

```mermaid
graph TB
    subgraph "Vector Support Tables"
        MASKL["VectorMaskL[256]<br/>Left shift masks"]
        MASKR["VectorMaskR[256]<br/>Right shift masks"]
        SHIFTL["VectorShiftTableL[256]<br/>Left shift indices"]
        SHIFTR["VectorShiftTableR[256]<br/>Right shift indices"]
    end
    
    subgraph "SIMD Helper Functions"
        ADDSEPU32["simde_mm_adds_epu32<br/>Saturating add unsigned"]
        AVGEPI8["simde_mm_avg_epi8<br/>Average signed bytes"]
        AVGEPI16["simde_mm_avg_epi16<br/>Average signed words"]
        CVTEPU32PS["simde_mm_cvtepu32_ps_<br/>Convert unsigned to float"]
        PERMEPI8["simde_mm_perm_epi8_<br/>Permute bytes"]
        CMPGTEPU8["simde_mm_cmpgt_epu8<br/>Compare greater unsigned"]
        CMPGTEPU16["simde_mm_cmpgt_epu16<br/>Compare greater unsigned"]
        VCTSXS["simde_mm_vctsxs<br/>Convert float to signed saturated"]
        VSR["simde_mm_vsr<br/>Vector shift right"]
    end
    
    subgraph "Platform Extensions"
        RDTSC_X64["__rdtsc() x86/x64<br/>Time stamp counter"]
        RDTSC_ARM["__rdtsc() ARM64<br/>Virtual counter"]
    end
    
    MASKL --> PERMEPI8
    MASKR --> PERMEPI8
    SHIFTL --> VSR
    SHIFTR --> VSR
    
    ADDSEPU32 --> VCTSXS
    AVGEPI8 --> CMPGTEPU8
    AVGEPI16 --> CMPGTEPU16
```

**Sources:** [XenonUtils/ppc_context.h:547-703]()

## Platform-Specific Optimizations

The execution context implements several platform-specific optimizations to maximize performance on different host architectures.

| Optimization | x86/x64 Implementation | ARM64 Implementation | Purpose |
|--------------|----------------------|---------------------|---------|
| Rounding Control | SSE MXCSR manipulation | FPCR register access | Match PowerPC FP behavior |
| Denormal Handling | FLUSH_ZERO + DENORMALS_ZERO | FZ + FZ16 flags | Performance optimization |
| Vector Operations | SSE/AVX intrinsics via simde | NEON intrinsics via simde | Altivec emulation |
| Time Measurement | `rdtsc` instruction | `cntvct_el0` system register | Performance profiling |
| Memory Access | Volatile pointers + bswap | Volatile pointers + bswap | Endianness conversion |

The conditional compilation system allows excluding unused registers from the context structure, reducing memory footprint and improving cache performance for functions that don't require the full register set.

**Sources:** [XenonUtils/ppc_context.h:220-258](), [XenonUtils/ppc_context.h:691-701](), [XenonUtils/ppc_context.h:304-545]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XenonRecomp/recompiler.cpp](XenonRecomp/recompiler.cpp)
- [XenonRecomp/recompiler_config.cpp](XenonRecomp/recompiler_config.cpp)

</details>



## Overview

XenonRecomp provides several advanced features for customizing the PowerPC to C++ recompilation process beyond basic instruction translation. These features enable developers to optimize performance, handle complex control flow patterns, and implement specialized behaviors that require deeper integration with the recompilation system.

The major advanced features include:

- **Mid-Assembly Hooks**: Custom C++ code injection at specific addresses
- **Switch Table Handling**: Optimized translation of indirect branch patterns
- **Register Optimization**: Local variable allocation strategies for performance
- **CSR State Management**: VMX/FPU flush mode handling
- **MMIO Detection**: Special handling for memory-mapped I/O operations
- **Function Call Patterns**: Special handling for `longjmp`/`setjmp` and runtime functions

Sources: [XenonRecomp/recompiler.cpp:257-2764](), [XenonRecomp/recompiler_config.cpp:1-137]()

## Mid-Assembly Hooks

Mid-Assembly Hooks provide a mechanism to inject custom C++ code at specific addresses during recompilation. These hooks intercept execution flow and enable specialized handling without modifying the core recompiler.

### Hook Architecture

```mermaid
flowchart TD
    subgraph "Recompiler::Recompile"
        midAsmHook["midAsmHook = config.midAsmHooks.find(base)"]
        checkBefore{"!midAsmHook->second.afterInstruction?"}
        printMidAsmHook["printMidAsmHook()"]
        switchStatement["switch(insn.opcode->id)"]
        checkAfter{"midAsmHook != end() && afterInstruction?"}
        printMidAsmHookAfter["printMidAsmHook()"]
    end
    
    midAsmHook --> checkBefore
    checkBefore -->|"true"| printMidAsmHook
    checkBefore -->|"false"| switchStatement
    printMidAsmHook --> switchStatement
    switchStatement --> checkAfter
    checkAfter -->|"true"| printMidAsmHookAfter
    checkAfter -->|"false"| midAsmHook
```

### RecompilerMidAsmHook Structure

```mermaid
classDiagram
    class RecompilerMidAsmHook {
        string name
        vector~string~ registers
        bool ret
        bool returnOnTrue
        bool returnOnFalse
        uint32_t jumpAddress
        uint32_t jumpAddressOnTrue
        uint32_t jumpAddressOnFalse
        bool afterInstruction
    }

    class RecompilerConfig {
        unordered_map~uint32_t, RecompilerMidAsmHook~ midAsmHooks
    }

    RecompilerConfig "1" --> "*" RecompilerMidAsmHook : contains
```

Sources: [XenonRecomp/recompiler.cpp:436-518](), [XenonRecomp/recompiler_config.cpp:96-136]()

## Configuration

Mid-Assembly Hooks are defined in the TOML configuration file under the `midasm_hook` array. Each hook has the following attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `address` | uint32_t | The address in the original PowerPC code where the hook should be inserted |
| `name` | string | The name of the C++ function to call |
| `registers` | string[] | Array of register names to pass as parameters to the hook function |
| `return` | bool | If true, execution returns from the current function after the hook |
| `return_on_true` | bool | If the hook returns true, execution returns from the current function |
| `return_on_false` | bool | If the hook returns false, execution returns from the current function |
| `jump_address` | uint32_t | Address to jump to after executing the hook |
| `jump_address_on_true` | uint32_t | If the hook returns true, jump to this address |
| `jump_address_on_false` | uint32_t | If the hook returns false, jump to this address |
| `after_instruction` | bool | If true, the hook executes after the instruction; otherwise, before |

Example TOML configuration:

```toml
[[midasm_hook]]
address = 0x82010ABC
name = "MyHookFunction"
registers = ["r3", "r4", "ctr"]
return_on_true = true
jump_address_on_false = 0x82010B00
after_instruction = false
```

Sources: [XenonRecomp/recompiler_config.cpp:96-136]()

## Hook Execution Flow

When a mid-assembly hook is encountered during recompilation, the system injects code to call the specified C++ function with the requested registers as parameters. The execution flow depends on the configuration of the hook.

```mermaid
flowchart TD
    subgraph "Hook Execution"
        HookCall["Call Hook Function"]
        CheckReturnType{{"Return Type?"}}
        CheckReturnValue{{"Return Value?"}}
        DirectReturn["Return from Function"]
        DirectJump["Jump to Address"]
        Continue["Continue Execution"]
        ReturnTrue["Return from Function"]
        ReturnFalse["Return from Function"]
        JumpTrue["Jump to Address"]
        JumpFalse["Jump to Address"]
    end

    HookCall --> CheckReturnType
    
    CheckReturnType -->|"No return value"| CheckDirectFlow
    CheckDirectFlow{{"Direct Flow Control?"}}
    CheckDirectFlow -->|"ret=true"| DirectReturn
    CheckDirectFlow -->|"jumpAddress set"| DirectJump
    CheckDirectFlow -->|"no flow control"| Continue
    
    CheckReturnType -->|"Returns bool"| CheckReturnValue
    CheckReturnValue -->|"true"| CheckTrueAction
    CheckReturnValue -->|"false"| CheckFalseAction
    
    CheckTrueAction{{"True Action?"}}
    CheckTrueAction -->|"returnOnTrue=true"| ReturnTrue
    CheckTrueAction -->|"jumpAddressOnTrue set"| JumpTrue
    CheckTrueAction -->|"no action"| Continue
    
    CheckFalseAction{{"False Action?"}}
    CheckFalseAction -->|"returnOnFalse=true"| ReturnFalse
    CheckFalseAction -->|"jumpAddressOnFalse set"| JumpFalse
    CheckFalseAction -->|"no action"| Continue
```

Sources: [XenonRecomp/recompiler.cpp:438-515]()

## Code Generation

The recompiler generates C++ code for mid-assembly hooks based on their configuration. Here's how different hook types translate to C++ code:

### Basic Hook

For a basic hook without flow control:

```cpp
MyHookFunction(r3, r4, ctr);
```

### Hook with Direct Flow Control

For a hook with direct return:

```cpp
MyHookFunction(r3, r4, ctr);
return;
```

For a hook with direct jump:

```cpp
MyHookFunction(r3, r4, ctr);
goto loc_82010B00;
```

### Hook with Conditional Flow Control

For a hook with conditional flow control:

```cpp
if (MyHookFunction(r3, r4, ctr)) {
    return;  // Or jump
} else {
    return;  // Or jump
}
```

Sources: [XenonRecomp/recompiler.cpp:438-515]()

## Register Handling

Mid-Assembly Hooks can access various types of PowerPC registers as parameters:

```mermaid
flowchart LR
    subgraph "Register Types"
        direction TB
        GPR["General Purpose\nRegisters (r0-r31)"]
        FPR["Floating-Point\nRegisters (f0-f31)"]
        VR["Vector\nRegisters (v0-v127)"]
        CR["Condition\nRegisters (cr0-cr7)"]
        SPR["Special Purpose\nRegisters"]
    end
    
    SPR --> CTR["Count Register (ctr)"]
    SPR --> XER["XER Register"]
    SPR --> RSV["Reserved Register"]
    
    subgraph "Register Access"
        HookFunc["C++ Hook Function"]
    end
    
    GPR --> HookFunc
    FPR --> HookFunc
    VR --> HookFunc
    CR --> HookFunc
    CTR --> HookFunc
    XER --> HookFunc
    RSV --> HookFunc
```

The system identifies register types by their prefix in the configuration:

- `r0`-`r31`: General-purpose registers
- `f0`-`f31`: Floating-point registers
- `v0`-`v127`: Vector registers
- `cr0`-`cr7`: Condition registers
- `ctr`: Count register
- `xer`: XER register
- `reserved`: Reserved register

Sources: [XenonRecomp/recompiler.cpp:448-483]()

## Implementation Details

The Mid-Assembly Hook system is implemented in two main parts:

1. **Configuration Parsing**: Loads hook definitions from TOML configuration files
2. **Code Generation**: Generates appropriate C++ code during the recompilation process

### Configuration Parsing

The system parses the TOML configuration file to extract mid-assembly hook definitions and stores them in the `midAsmHooks` map within the `RecompilerConfig` class. Each hook is stored with its address as the key and the hook information as the value.

### Code Generation

During recompilation, when processing an instruction at an address that has a configured hook:

1. The system checks if the hook should be executed before or after the instruction
2. It generates code to call the hook function with the specified registers as parameters
3. It generates appropriate flow control code based on the hook's configuration

The `printMidAsmHook` function handles generating this code during the recompilation process.

Sources: [XenonRecomp/recompiler.cpp:438-515](), [XenonRecomp/recompiler_config.cpp:96-136]()

## Use Cases

Common use cases for Mid-Assembly Hooks include:

1. **Platform-specific optimizations**: Replacing complex PowerPC code with optimized C++
2. **API translations**: Converting platform-specific API calls to target platform equivalents
3. **Bug fixes**: Working around bugs in the original code
4. **Instrumentation**: Adding logging or debugging code at specific points
5. **Custom functionality**: Implementing features not present in the original code

## Implementation Considerations

When implementing Mid-Assembly Hook functions, consider the following:

1. **Register context**: The hook receives register values that match the recompiled code's context
2. **Side effects**: Changing register values within the hook will affect the recompiled code
3. **Flow control**: Be careful with return values and jumps to ensure correct execution flow
4. **Performance**: Hook functions are directly inlined into the recompiled code

By effectively using Mid-Assembly Hooks, developers can significantly enhance the recompilation process and address specific challenges that arise when porting PowerPC code to C++.

---

# Page: PowerPC Disassembly System

# PowerPC Disassembly System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [thirdparty/disasm/ppc-dis.c](thirdparty/disasm/ppc-dis.c)
- [thirdparty/disasm/ppc-inst.h](thirdparty/disasm/ppc-inst.h)

</details>



## Purpose and Scope

The PowerPC Disassembly System provides comprehensive instruction decoding capabilities for PowerPC architecture binaries within the XenonRecomp project. This system serves as a critical component in the recompilation pipeline, translating raw PowerPC instruction bytes into structured, analyzable data that the core recompiler can process and convert to target code.

The system handles the complete PowerPC instruction set including standard PowerPC instructions, AltiVec/VMX extensions, SPE (Signal Processing Engine) instructions, and Xbox 360-specific VMX128 extensions. For information about how this disassembly integrates with the broader recompilation process, see [Core Recompilation Engine](#3). For details about the generic disassembly interface, see [Generic Disassembly Interface](#4.1). For PowerPC-specific instruction format handling, see [PowerPC Instruction Decoding](#4.2).

## System Architecture

The PowerPC disassembly system follows a layered architecture that separates generic disassembly interfaces from PowerPC-specific implementation details.

```mermaid
graph TB
    subgraph "Recompiler Integration"
        RECOMP["XenonRecomp<br/>recompiler.cpp"]
        INSTLOOP["Instruction Loop<br/>Disassemble & Process"]
    end
    
    subgraph "PowerPC Disassembly Interface"
        PPCINTERFACE["ppc::Disassemble()<br/>Entry Point"]
        DISASM_INFO["disassemble_info<br/>Callback Structure"]
    end
    
    subgraph "PowerPC Implementation"
        PPC_DIS["print_insn_powerpc()<br/>thirdparty/disasm/ppc-dis.c"]
        OPCODE_TABLE["powerpc_opcodes[]<br/>Instruction Table"]
        OPERAND_TABLE["powerpc_operands[]<br/>Operand Definitions"]
    end
    
    subgraph "Instruction Data"
        PPC_INST_H["PPC_INST_*<br/>thirdparty/disasm/ppc-inst.h"]
        OPCODE_STRUCT["powerpc_opcode<br/>Instruction Format"]
        OPERAND_STRUCT["powerpc_operand<br/>Field Definitions"]
    end
    
    RECOMP --> INSTLOOP
    INSTLOOP --> PPCINTERFACE
    PPCINTERFACE --> DISASM_INFO
    DISASM_INFO --> PPC_DIS
    PPC_DIS --> OPCODE_TABLE
    PPC_DIS --> OPERAND_TABLE
    OPCODE_TABLE --> OPCODE_STRUCT
    OPERAND_TABLE --> OPERAND_STRUCT
    PPC_INST_H --> OPCODE_TABLE
```

**Sources:** [thirdparty/disasm/ppc-dis.c:1-100](), [thirdparty/disasm/ppc-inst.h:1-50]()

## Core Data Structures

The system is built around several key data structures that define instruction formats and operand handling.

### PowerPC Opcode Structure

```mermaid
graph LR
    subgraph "powerpc_opcode Structure"
        NAME["name<br/>Instruction Mnemonic"]
        OPCODE["opcode<br/>Binary Pattern"]
        MASK["mask<br/>Significant Bits"]
        FLAGS["flags<br/>Architecture Support"]
        OPERANDS["operands<br/>Operand Indices"]
    end
    
    subgraph "Supporting Tables"
        OPC_TABLE["powerpc_opcodes[]<br/>Complete Instruction Set"]
        OPERAND_TABLE["powerpc_operands[]<br/>Operand Definitions"]
        INST_CONSTANTS["PPC_INST_*<br/>Instruction IDs"]
    end
    
    NAME --> OPC_TABLE
    OPCODE --> OPC_TABLE
    MASK --> OPC_TABLE
    FLAGS --> OPC_TABLE
    OPERANDS --> OPERAND_TABLE
    INST_CONSTANTS --> OPC_TABLE
```

**Sources:** [thirdparty/disasm/ppc-dis.c:47-53](), [thirdparty/disasm/ppc-inst.h:1-1849]()

### PowerPC Operand System

The operand system defines how instruction fields are extracted and interpreted:

| Operand Type | Description | Examples |
|--------------|-------------|----------|
| `PPC_OPERAND_GPR` | General Purpose Register | `r0`, `r31` |
| `PPC_OPERAND_FPR` | Floating Point Register | `f0`, `f31` |
| `PPC_OPERAND_VR` | Vector Register | `v0`, `v31` |
| `PPC_OPERAND_CR` | Condition Register Field | `cr0`, `cr7` |
| `PPC_OPERAND_SIGNED` | Signed Immediate | Branch displacements |
| `PPC_OPERAND_RELATIVE` | PC-Relative Address | Branch targets |

**Sources:** [thirdparty/disasm/ppc-dis.c:150-198](), [thirdparty/disasm/ppc-dis.c:206-295]()

## Instruction Decoding Process

The instruction decoding follows a systematic approach to transform binary instruction words into structured information.

```mermaid
graph TD
    START["Raw Instruction Word<br/>(32-bit)"] --> LOOKUP["Opcode Table Lookup<br/>powerpc_opcodes[]"]
    LOOKUP --> MATCH{"Opcode Match<br/>(insn & mask) == opcode"}
    MATCH -->|No| NEXT["Try Next Entry"]
    NEXT --> LOOKUP
    MATCH -->|Yes| EXTRACT["Extract Operands<br/>Using operand definitions"]
    
    EXTRACT --> CHECKFLAGS{"Architecture Flags<br/>Compatible?"}
    CHECKFLAGS -->|No| NEXT
    CHECKFLAGS -->|Yes| DECODE["Decode Each Operand"]
    
    DECODE --> REGCHECK["Register Field<br/>Extraction"]
    DECODE --> IMMCHECK["Immediate Value<br/>Processing"]
    DECODE --> ADDRCHECK["Address Calculation<br/>Relative/Absolute"]
    
    REGCHECK --> FORMAT["Format Output"]
    IMMCHECK --> FORMAT
    ADDRCHECK --> FORMAT
    FORMAT --> RESULT["Formatted Instruction<br/>String"]
```

**Sources:** [thirdparty/disasm/ppc-dis.c:2850-3000]()

## Architecture Support Flags

The system supports multiple PowerPC variants through architecture flags:

```mermaid
graph LR
    subgraph "Architecture Variants"
        PPC_BASIC["PPC_OPCODE_PPC<br/>Standard PowerPC"]
        PPC_64["PPC_OPCODE_64<br/>64-bit Extensions"]
        PPC_ALTIVEC["PPC_OPCODE_ALTIVEC<br/>Vector Extensions"]
        PPC_VMX128["PPC_OPCODE_VMX_128<br/>Xbox 360 Extensions"]
        PPC_SPE["PPC_OPCODE_SPE<br/>Signal Processing"]
        PPC_POWER4["PPC_OPCODE_POWER4<br/>Power4 Specific"]
    end
    
    subgraph "Instruction Selection"
        OPCODE_ENTRY["powerpc_opcode.flags"]
        DIALECT["Dialect Parameter"]
        FILTER["Instruction Filtering"]
    end
    
    PPC_BASIC --> OPCODE_ENTRY
    PPC_64 --> OPCODE_ENTRY
    PPC_ALTIVEC --> OPCODE_ENTRY
    PPC_VMX128 --> OPCODE_ENTRY
    PPC_SPE --> OPCODE_ENTRY
    PPC_POWER4 --> OPCODE_ENTRY
    
    OPCODE_ENTRY --> FILTER
    DIALECT --> FILTER
    FILTER --> RESULT["Applicable Instructions"]
```

**Sources:** [thirdparty/disasm/ppc-dis.c:56-147]()

## Operand Extraction Functions

The system includes specialized functions for complex operand formats:

| Function | Purpose | Usage |
|----------|---------|-------|
| `insert_spr()` / `extract_spr()` | Special Purpose Register encoding | SPR numbers with bit flipping |
| `insert_fxm()` / `extract_fxm()` | Condition Register mask handling | `mtcrf` / `mfcr` instructions |
| `insert_bdm()` / `extract_bdm()` | Branch prediction hints | Negative branch prediction |
| `insert_sh6()` / `extract_sh6()` | 6-bit shift amounts | 64-bit rotate/shift operations |
| `insert_mb6()` / `extract_mb6()` | 6-bit mask boundaries | 64-bit rotate/mask operations |

**Sources:** [thirdparty/disasm/ppc-dis.c:355-399](), [thirdparty/disasm/ppc-dis.c:515-605]()

## Integration with Recompiler

The PowerPC disassembly system integrates directly with the recompilation pipeline:

```mermaid
graph TB
    subgraph "Recompilation Flow"
        FUNCTION["Function Analysis<br/>Function Discovery"]
        INSTADDR["Instruction Address<br/>Current PC"]
        RAWBYTES["Raw Instruction Bytes<br/>From XEX Image"]
    end
    
    subgraph "Disassembly Interface"
        DISASM_CALL["ppc::Disassemble()"]
        DISASM_INFO_STRUCT["disassemble_info<br/>Configuration"]
        PRINT_FUNC["print_insn_powerpc()"]
    end
    
    subgraph "Instruction Processing"
        DECODED_INST["Decoded Instruction"]
        OPERAND_VALUES["Extracted Operands"]
        INST_TYPE["Instruction Type"]
    end
    
    subgraph "Code Generation"
        SWITCH_GEN["Instruction Switch<br/>Generation"]
        CPP_CODE["C++ Code Output"]
    end
    
    FUNCTION --> INSTADDR
    INSTADDR --> RAWBYTES
    RAWBYTES --> DISASM_CALL
    DISASM_CALL --> DISASM_INFO_STRUCT
    DISASM_INFO_STRUCT --> PRINT_FUNC
    PRINT_FUNC --> DECODED_INST
    DECODED_INST --> OPERAND_VALUES
    DECODED_INST --> INST_TYPE
    OPERAND_VALUES --> SWITCH_GEN
    INST_TYPE --> SWITCH_GEN
    SWITCH_GEN --> CPP_CODE
```

**Sources:** [thirdparty/disasm/ppc-dis.c:2700-2900]()

## Instruction Categories

The system handles numerous instruction categories defined in the constant definitions:

### Vector Instructions (AltiVec/VMX)
- Standard VMX: `PPC_INST_VADDFP`, `PPC_INST_VMULFP`, `PPC_INST_VPERM`
- Xbox 360 VMX128: `PPC_INST_VADDFP128`, `PPC_INST_VPERM128`, `PPC_INST_LVX128`

### SPE (Signal Processing Engine)
- Arithmetic: `PPC_INST_EVADDW`, `PPC_INST_EVMULW`, `PPC_INST_EVDIVWS`
- Load/Store: `PPC_INST_EVLDD`, `PPC_INST_EVSTDD`, `PPC_INST_EVLDW`

### Standard PowerPC
- Integer: `PPC_INST_ADD`, `PPC_INST_SUBF`, `PPC_INST_MULLI`
- Floating Point: `PPC_INST_FADD`, `PPC_INST_FMUL`, `PPC_INST_FDIV`
- Branch: `PPC_INST_B`, `PPC_INST_BC`, `PPC_INST_BLR`

**Sources:** [thirdparty/disasm/ppc-inst.h:120-336](), [thirdparty/disasm/ppc-inst.h:560-695]()

## Error Handling and Validation

The disassembler includes comprehensive validation for instruction operands:

```mermaid
graph TD
    OPERAND["Operand Extraction"] --> VALIDATE["Validation Check"]
    VALIDATE --> REGRANGE{"Register Range<br/>Valid?"}
    VALIDATE --> IMMRANGE{"Immediate Range<br/>Valid?"}
    VALIDATE --> ARCHCOMPAT{"Architecture<br/>Compatible?"}
    
    REGRANGE -->|Invalid| ERROR["Mark Invalid<br/>*invalid = 1"]
    IMMRANGE -->|Invalid| ERROR
    ARCHCOMPAT -->|Invalid| ERROR
    
    REGRANGE -->|Valid| FORMAT["Format Operand"]
    IMMRANGE -->|Valid| FORMAT
    ARCHCOMPAT -->|Valid| FORMAT
    
    ERROR --> OUTPUT["Output with Warning"]
    FORMAT --> OUTPUT
```

**Sources:** [thirdparty/disasm/ppc-dis.c:916-1155](), [thirdparty/disasm/ppc-dis.c:1234-1258]()

---

# Page: Generic Disassembly Interface

# Instruction Formats and Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)

</details>



## Purpose and Scope

This document explains the PowerPC instruction formats and architecture support within the XenonRecomp system. It details how the PowerPC disassembler component identifies, decodes, and processes different instruction types across various PowerPC architecture variants, with particular focus on the Xbox 360's PowerPC implementation. For information about the overall PowerPC disassembler system, see [PowerPC Disassembler](#4).

## PowerPC Instruction Format Overview

PowerPC instructions use a fixed 32-bit encoding format. However, the bit fields within this format vary depending on the instruction type. The disassembler extracts the major opcode from the top 6 bits to determine the instruction category, and for certain instruction types, it further extracts an extended opcode.

### PowerPC Instruction Encoding

```mermaid
graph TD
    subgraph "32-bit Instruction Word"
        OP["Bits 0-5<br/>Major Opcode"] --> I["Instruction Type"]
        I --> D["D-form"]
        I --> X["X-form"]
        I --> XO["XO-form"]
        I --> B["B-form"]
        I --> Other["Other forms..."]
        
        XOP["Extended Opcode<br/>(varies by form)"] --> X
        XOP --> XO
    end
```

Sources: [thirdparty/disasm/ppc.h:4-8](), [thirdparty/disasm/ppc-dis.c:21-23]()

The basic instruction categorization is performed using these primary macros:

```mermaid
graph LR
    subgraph "Instruction Extraction"
        I["Instruction Word<br/>(32-bit)"] --> PPC_OP["PPC_OP()<br/>Extract bits 0-5"]
        I --> PPC_XOP["PPC_XOP()<br/>Extract extended opcode"]
        I --> PPC_BD["PPC_BD()<br/>Extract branch displacement"]
        I --> PPC_BI["PPC_BI()<br/>Extract branch immediate"]
    end
```

Sources: [thirdparty/disasm/ppc.h:5-17]()

## Instruction Form Types

PowerPC instructions are organized into distinct form types based on their operand encoding patterns. Each form has a specific bit layout for encoding opcodes and operands.

### Major Instruction Forms

```mermaid
graph TD
    subgraph "PowerPC Instruction Forms"
        root["Instruction Forms"] --> D["D-form<br/>opcode(6) + reg(5) + reg(5) + immediate(16)"]
        root --> X["X-form<br/>opcode(6) + reg(5) + reg(5) + reg(5) + xop(10) + rc(1)"]
        root --> XO["XO-form<br/>opcode(6) + reg(5) + reg(5) + reg(5) + OE(1) + xop(9) + rc(1)"]
        root --> B["B-form<br/>opcode(6) + BO(5) + BI(5) + displacement(14) + AA(1) + LK(1)"]
        root --> I["I-form<br/>opcode(6) + address(24) + AA(1) + LK(1)"]
        root --> XL["XL-form<br/>opcode(6) + fields(15) + xop(10) + LK(1)"]
        root --> M["M-form<br/>opcode(6) + reg(5) + reg(5) + shift/mask fields(15) + rc(1)"]
        root --> MD["MD-form<br/>64-bit shift operations"]
        root --> DS["DS-form<br/>opcode(6) + reg(5) + reg(5) + offset(14) + xop(2)"]
    end
```

Sources: [thirdparty/disasm/ppc-dis.c:52-54](), [thirdparty/disasm/ppc-dis.c:558-572]()

## Architecture Support Flags

The disassembler uses flags to indicate which PowerPC processor variants support each instruction. These flags are defined in the `powerpc_opcode` structure and determine instruction compatibility across different PowerPC implementations.

```mermaid
flowchart TD
    subgraph "Architecture Support Flags"
        PPC["PPC_OPCODE_PPC<br/>Standard PowerPC"] --- PPC601["PPC_OPCODE_601<br/>PowerPC 601"]
        PPC --- PPCCOMMON["PPC_OPCODE_COMMON<br/>Common to Power & PowerPC"]
        PPC --- PPC64["PPC_OPCODE_64<br/>64-bit only"]
        PPC --- PPC32["PPC_OPCODE_32<br/>32-bit only"]
        PPC --- ALTIVEC["PPC_OPCODE_ALTIVEC<br/>AltiVec Vector Unit"]
        PPC --- VMX128["PPC_OPCODE_VMX_128<br/>Xbox 360 VMX128 Extension"]

        POWER["PPC_OPCODE_POWER<br/>POWER Architecture"] --- PPCCOMMON
        POWER --- POWER2["PPC_OPCODE_POWER2<br/>POWER2 Architecture"]

        OtherFlags["Other Architecture Variants<br/>(BookE, Cell, etc.)"]
    end
```

Sources: [thirdparty/disasm/ppc-dis.c:58-146]()

The architecture flags play a crucial role in instruction validation. The most relevant flags for Xbox 360 support are:

| Flag | Value | Description |
|------|-------|-------------|
| PPC_OPCODE_PPC | 0x1 | PowerPC architecture |
| PPC_OPCODE_ALTIVEC | 0x200 | AltiVec Vector Unit |
| PPC_OPCODE_VMX_128 | 0x1000000 | VMX128 Vector Extension (Xbox 360) |
| PPC_OPCODE_64 | 0x10 | 64-bit architecture only |
| PPC_OPCODE_32 | 0x8 | 32-bit architecture only |

Sources: [thirdparty/disasm/ppc-dis.c:58-92]()

## Operand Handling

PowerPC operands are extracted from instructions based on their position and encoding. The `powerpc_operand` structure defines how to extract and interpret each operand type.

```mermaid
classDiagram
    class PowerPC_Operand {
        +unsigned int bitm    %% Bitmask for operand bits
        +int shift            %% Shift amount in instruction
        +insert() function    %% Optional insertion function
        +extract() function   %% Optional extraction function
        +unsigned long flags  %% Operand properties
    }
    
    PowerPC_Operand --> OperandTypes
    
    class OperandTypes {
        +PPC_OPERAND_SIGNED
        +PPC_OPERAND_GPR      %% General purpose register
        +PPC_OPERAND_FPR      %% Floating point register
        +PPC_OPERAND_VR       %% Vector register
        +PPC_OPERAND_RELATIVE %% Branch displacement
        +PPC_OPERAND_ABSOLUTE %% Absolute address
        +Others...
    }
```

Sources: [thirdparty/disasm/ppc-dis.c:150-198](), [thirdparty/disasm/ppc-dis.c:208-291]()

### Basic Operand Extraction

For simple operands, extraction follows this pattern:

```mermaid
flowchart LR
    I["Instruction Word"] --> MASK["Apply Bitmask<br/>(operand.bitm)"]
    MASK --> SHIFT["Apply Shift<br/>(operand.shift)"]
    SHIFT --> SIGN["Sign Extend<br/>(if PPC_OPERAND_SIGNED)"]
    SIGN --> VALUE["Operand Value"]
```

Sources: [thirdparty/disasm/ppc-dis.c:181-194]()

### Complex Operand Handling

For complex operands (like certain branch conditions or special registers), the disassembler uses specialized extraction functions. These handle cases where simple bit masking and shifting are insufficient.

```mermaid
flowchart TD
    subgraph "Operand Extraction Process"
        START["Extract Operand"] --> CHECK["Check for extract() function"]
        CHECK -->|"Present"| CUSTOM["Call custom extraction function"]
        CHECK -->|"Not present"| SIMPLE["Perform simple bit extraction:<br/>op = (i >> o->shift) & o->bitm"]
        SIMPLE --> CHECKSIGN["Check if signed operand"]
        CHECKSIGN -->|"Yes"| SIGNEXT["Perform sign extension"]
        CHECKSIGN -->|"No"| RETURN["Return operand value"]
        SIGNEXT --> RETURN
        CUSTOM --> RETURN
    end
```

Sources: [thirdparty/disasm/ppc-dis.c:181-194](), [thirdparty/disasm/ppc-dis.c:355-399]()

## Special Vector Extensions for Xbox 360

The Xbox 360's PowerPC processor includes VMX128, an extended version of AltiVec with 128-bit vector operations. These extensions are supported through special flags and operand handlers.

```mermaid
flowchart TD
    subgraph "VMX128 Support"
        VMX["VMX128 Instructions<br/>PPC_OPCODE_VMX_128"] --> OP["Special Opcodes<br/>(lvsl128, lvx128, etc.)"]
        VMX --> REG["Special Vector Register Handling<br/>(VD128, VA128, etc.)"]
        REG --> EXTRACT["Custom Extraction Functions<br/>extract_vds128, extract_va128, etc."]
    end
```

Sources: [thirdparty/disasm/ppc-dis.c:92](), [thirdparty/disasm/ppc-dis.c:391-398]()

### VMX128 Vector Register Operands

The VMX128 vector extensions use specific operand types for handling the 128-bit vector registers:

| Operand Type | Description | Extract Function |
|--------------|-------------|------------------|
| VD128/VS128 | 128-bit destination/source vector register | extract_vds128 |
| VA128 | 128-bit vector register (VA field) | extract_va128 |
| VB128 | 128-bit vector register (VB field) | extract_vb128 |

Sources: [thirdparty/disasm/ppc-dis.c:817-825]()

## Instruction Decoding Process

The entire instruction decoding process integrates all these components to identify, validate, and interpret PowerPC instructions.

```mermaid
flowchart TD
    INSTR["32-bit Instruction Word"] --> MAJOR["Extract Major Opcode<br/>PPC_OP()"]
    MAJOR --> LOOKUP["Look up in Opcode Table"]
    LOOKUP --> MATCH["Apply Mask and Match"]
    MATCH --> ARCH["Check Architecture Flags<br/>Valid for Current Architecture?"]
    ARCH -->|"Valid"| OPERANDS["Extract Operands"]
    ARCH -->|"Invalid"| NEXT["Try Next Opcode Entry"]
    NEXT --> MATCH
    OPERANDS --> ASSEMBLE["Assemble Final Instruction String"]
```

Sources: [thirdparty/disasm/ppc-dis.c]()

## Integration with XenonRecomp

In the XenonRecomp system, the PowerPC disassembler serves as the foundation for understanding and translating Xbox 360 code. It provides the necessary information about instruction types, operands, and architectural constraints that are essential for accurate recompilation to C++.

```mermaid
flowchart LR
    subgraph "XenonRecomp System"
        direction TB
        DISASM["PowerPC Disassembler"] --> ANALYZE["Instruction Analysis"]
        ANALYZE --> RECOMP["Recompilation to C++"]
        
        DISASM --> INSTR["Instruction Information"]
        INSTR --> FMT["Instruction Format"]
        INSTR --> OPERANDS["Operand Types"]
        INSTR --> ARCH["Architecture Constraints"]
        
        INSTR --> JUMPANALYSIS["Jump Table Analysis<br/>(XenonAnalyse)"]
    end
```

Sources: [thirdparty/disasm/ppc-dis.c](), [thirdparty/disasm/ppc.h]()

## Conclusion

The PowerPC instruction format and architecture support system provides a comprehensive framework for decoding a wide range of PowerPC instructions, with special support for the Xbox 360's VMX128 extensions. This system enables XenonRecomp to accurately interpret Xbox 360 binaries and transform them into equivalent C++ code.

---

# Page: PowerPC Instruction Decoding

# PowerPC Instruction Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thirdparty/disasm/ppc-dis.c](thirdparty/disasm/ppc-dis.c)
- [thirdparty/disasm/ppc-inst.h](thirdparty/disasm/ppc-inst.h)

</details>



This document covers the PowerPC-specific instruction decoding system, including opcode tables, operand handling mechanisms, instruction formats, and the core `powerpc_opcode`/`powerpc_operand` structures. This system provides the foundation for translating raw PowerPC instruction bytes into structured instruction information used by the recompiler.

For information about the generic disassembly interface that sits above this PowerPC-specific layer, see [Generic Disassembly Interface](#4.1).

## Core Data Structures

The PowerPC instruction decoding system is built around two fundamental structures that define how instructions and their operands are represented and processed.

### PowerPC Opcode Structure

The `powerpc_opcode` structure represents a single PowerPC instruction definition, containing all the information needed to identify and decode that instruction:

```mermaid
graph TD
    subgraph "powerpc_opcode Structure"
        NAME["name: const char*<br/>\"add\", \"lwz\", etc."]
        OPCODE["opcode: unsigned long<br/>Instruction bit pattern"]
        MASK["mask: unsigned long<br/>Bits that must match"]
        FLAGS["flags: unsigned long<br/>Processor support flags"]
        OPERANDS["operands: unsigned char[]<br/>Operand type indices"]
        INST_ID["PPC_INST_* constant<br/>Unique instruction ID"]
    end
    
    OPCODE_TABLE["powerpc_opcodes[]<br/>Global instruction table"] --> NAME
    OPCODE_TABLE --> OPCODE
    OPCODE_TABLE --> MASK
    OPCODE_TABLE --> FLAGS
    OPCODE_TABLE --> OPERANDS
    OPCODE_TABLE --> INST_ID
```

Sources: [thirdparty/disasm/ppc-dis.c:2120-2136]()

### PowerPC Operand Structure

The `powerpc_operand` structure defines how instruction operands are encoded within the 32-bit instruction word:

```mermaid
graph TD
    subgraph "powerpc_operand Structure"
        BITM["bitm: unsigned int<br/>Bitmask for operand bits"]
        SHIFT["shift: int<br/>Left shift amount<br/>(-1 for special handling)"]
        INSERT["insert: function pointer<br/>Custom insertion logic"]
        EXTRACT["extract: function pointer<br/>Custom extraction logic"]
        FLAGS["flags: unsigned long<br/>Operand type flags"]
    end
    
    OPERAND_TABLE["powerpc_operands[]<br/>Global operand table"] --> BITM
    OPERAND_TABLE --> SHIFT
    OPERAND_TABLE --> INSERT
    OPERAND_TABLE --> EXTRACT
    OPERAND_TABLE --> FLAGS
```

Sources: [thirdparty/disasm/ppc-dis.c:150-198](), [thirdparty/disasm/ppc-dis.c:411-914]()

## Instruction Format Encoding

PowerPC instructions use a structured encoding scheme where different bit fields represent the opcode and various operands. The decoding system uses masks and bit patterns to identify instructions.

### Opcode Matching Process

```mermaid
flowchart TD
    RAW_INST["Raw 32-bit Instruction<br/>0x7C632214"] --> SCAN_TABLE["Scan powerpc_opcodes[]<br/>In order"]
    
    SCAN_TABLE --> APPLY_MASK["Apply instruction mask<br/>(instruction & opcode.mask)"]
    APPLY_MASK --> COMPARE["Compare with opcode pattern<br/>(masked_inst == opcode.opcode)"]
    
    COMPARE -->|Match| CHECK_FLAGS["Check processor flags<br/>(flags & target_flags)"]
    COMPARE -->|No Match| NEXT_ENTRY["Try next opcode entry"]
    
    CHECK_FLAGS -->|Supported| MATCH_FOUND["Instruction match found"]
    CHECK_FLAGS -->|Not Supported| NEXT_ENTRY
    
    NEXT_ENTRY --> SCAN_TABLE
    
    MATCH_FOUND --> DECODE_OPERANDS["Decode operands using<br/>operand definitions"]
```

Sources: [thirdparty/disasm/ppc-dis.c:2120-2136](), [thirdparty/disasm/ppc-dis.c:47-53]()

### Instruction Format Examples

The opcode table defines instructions with their bit patterns and masks:

| Instruction | Opcode Pattern | Mask | Meaning |
|-------------|----------------|------|---------|
| `add` | `OP(31) \| XO(266,0,0)` | `XO_MASK` | Add register to register |
| `lwz` | `OP(32)` | `OP_MASK` | Load word and zero |
| `addi` | `OP(14)` | `OP_MASK` | Add immediate |

The mask determines which bits must match exactly, while unmasked bits can contain operand data.

Sources: [thirdparty/disasm/ppc-dis.c:2138-4000]()

## Operand Handling System

The operand system provides both standard bit-field extraction and custom handling for complex operand types.

### Standard Operand Processing

```mermaid
graph LR
    subgraph "Standard Operand Extraction"
        INSTRUCTION["32-bit Instruction"] --> SHIFT_RIGHT[">> operand.shift"]
        SHIFT_RIGHT --> APPLY_MASK["& operand.bitm"]
        APPLY_MASK --> SIGN_EXTEND["Sign extend if<br/>PPC_OPERAND_SIGNED"]
        SIGN_EXTEND --> VALUE["Final operand value"]
    end
    
    subgraph "Custom Operand Processing"
        INSTRUCTION2["32-bit Instruction"] --> CUSTOM_EXTRACT["operand.extract()<br/>function call"]
        CUSTOM_EXTRACT --> CUSTOM_VALUE["Custom processed value"]
    end
```

### Operand Type Categories

The system defines numerous operand types with specific handling requirements:

| Operand Type | Flags | Description |
|--------------|-------|-------------|
| `RA` | `PPC_OPERAND_GPR` | General purpose register A |
| `SI` | `PPC_OPERAND_SIGNED` | Signed immediate value |
| `BD` | `PPC_OPERAND_RELATIVE \| PPC_OPERAND_SIGNED` | Branch displacement |
| `SPR` | Special handling | Special purpose register (bit-flipped) |
| `FXM` | Custom functions | Field mask for CR operations |

Sources: [thirdparty/disasm/ppc-dis.c:413-911]()

### Custom Operand Functions

For complex operand types, the system provides custom insertion and extraction functions:

```mermaid
graph TD
    SPR_EXTRACT["extract_spr()"] --> BIT_FLIP["Flip lower 5 bits<br/>with upper 5 bits"]
    FXM_EXTRACT["extract_fxm()"] --> POWER4_CHECK["Check for Power4<br/>mfcr variants"]
    TBR_EXTRACT["extract_tbr()"] --> DEFAULT_TB["Default to TB register<br/>if value is 0"]
    
    BIT_FLIP --> SPR_VALUE["SPR number"]
    POWER4_CHECK --> FXM_VALUE["CR field mask"]
    DEFAULT_TB --> TBR_VALUE["Time base register"]
```

Sources: [thirdparty/disasm/ppc-dis.c:1515-1605](), [thirdparty/disasm/ppc-dis.c:1235-1258](), [thirdparty/disasm/ppc-dis.c:1583-1605]()

## Instruction Decoding Process

The complete instruction decoding process involves multiple steps to transform raw bytes into structured instruction information.

### Decoding Pipeline

```mermaid
flowchart TD
    INPUT["Raw Instruction Bytes<br/>0x7C632214"] --> LOOKUP["Table Lookup<br/>powerpc_opcodes[]"]
    
    LOOKUP --> OPCODE_MATCH["Find matching opcode<br/>using mask & pattern"]
    OPCODE_MATCH --> OPERAND_DECODE["Decode each operand<br/>using operand table"]
    
    OPERAND_DECODE --> REG_DECODE["Decode register operands<br/>RA, RB, RT fields"]
    OPERAND_DECODE --> IMM_DECODE["Decode immediate operands<br/>SI, UI fields"]
    OPERAND_DECODE --> SPECIAL_DECODE["Decode special operands<br/>SPR, CR fields"]
    
    REG_DECODE --> RESULT["Decoded Instruction<br/>{name, operands[], flags}"]
    IMM_DECODE --> RESULT
    SPECIAL_DECODE --> RESULT
```

### Processor Architecture Filtering

The system supports multiple PowerPC variants through architecture flags:

```mermaid
graph LR
    subgraph "Architecture Flags"
        PPC_OPCODE_PPC["PPC_OPCODE_PPC<br/>Base PowerPC"]
        PPC_OPCODE_POWER4["PPC_OPCODE_POWER4<br/>Power4 specific"]
        PPC_OPCODE_ALTIVEC["PPC_OPCODE_ALTIVEC<br/>Vector extensions"]
        PPC_OPCODE_VMX_128["PPC_OPCODE_VMX_128<br/>128-bit vector"]
        PPC_OPCODE_BOOKE["PPC_OPCODE_BOOKE<br/>BookE architecture"]
    end
    
    INSTRUCTION_FLAGS["Instruction flags"] --> ARCH_CHECK["Architecture Check<br/>(flags & target_arch)"]
    ARCH_CHECK -->|Match| DECODE["Decode instruction"]
    ARCH_CHECK -->|No Match| SKIP["Skip instruction"]
```

Sources: [thirdparty/disasm/ppc-dis.c:57-147]()

## Instruction Examples

### Simple Arithmetic Instruction

The `add` instruction demonstrates standard three-operand register encoding:

```
{ "add", XO(31,266,0,0), XO_MASK, PPCCOM, { RT, RA, RB } }
```

- **Opcode**: `XO(31,266,0,0)` = Primary opcode 31, extended opcode 266
- **Mask**: `XO_MASK` = Masks for XO-form instructions  
- **Flags**: `PPCCOM` = Common PowerPC instruction
- **Operands**: `RT, RA, RB` = Target, source A, source B registers

### Complex Vector Instruction

Vector instructions show more sophisticated operand handling:

```
{ "vaddfp", VX(4, 10), VX_MASK, PPCVEC, { VD, VA, VB } }
```

- **Opcode**: `VX(4, 10)` = Vector form, primary 4, extended 10
- **Operands**: `VD, VA, VB` = Vector destination and source registers

### Immediate Value Instruction

Instructions with immediate values use different operand types:

```
{ "addi", OP(14), OP_MASK, PPCCOM, { RT, RA0, SI } }
```

- **Operands**: `RT, RA0, SI` = Target register, source (or 0), signed immediate

Sources: [thirdparty/disasm/ppc-dis.c:2138-4000](), [thirdparty/disasm/ppc-inst.h:1-1849]()

---

# Page: XEX File Processing

# XEX File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XenonUtils/xex.cpp](XenonUtils/xex.cpp)
- [XenonUtils/xex.h](XenonUtils/xex.h)
- [XenonUtils/xex_patcher.cpp](XenonUtils/xex_patcher.cpp)
- [XenonUtils/xex_patcher.h](XenonUtils/xex_patcher.h)

</details>



## Purpose and Scope

The XEX File Processing system handles loading, parsing, decryption, decompression, and patching of Xbox 360 executable (XEX) files. This system converts XEX files into `Image` objects that can be analyzed and recompiled by the core recompilation engine. The system supports multiple compression formats, AES encryption, and delta patching capabilities.

For detailed information about specific aspects of XEX processing, see [XEX Loading and Parsing](#5.1), [XEX Patching System](#5.2), and [Encryption and Compression Handling](#5.3). For information about how processed XEX files are analyzed and recompiled, see [Core Recompilation Engine](#3).

## XEX File Format Overview

XEX files are the native executable format for Xbox 360 applications. The format includes multiple layers of processing including encryption, compression, and a PE (Portable Executable) structure embedded within. The system handles the complete pipeline from raw XEX bytes to a usable in-memory representation.

### Core XEX Structures

```mermaid
graph TB
    subgraph "XEX File Structure"
        XEX2HDR["Xex2Header<br/>Magic: XEX2<br/>Module Flags<br/>Security Offset"]
        OPTHDR["Xex2OptHeader[]<br/>Key-Value Pairs<br/>File Format Info<br/>Import Libraries"]
        SECINFO["Xex2SecurityInfo<br/>Image Size<br/>Load Address<br/>AES Key<br/>Page Descriptors"]
        ENCDATA["Encrypted/Compressed<br/>Payload Data"]
    end
    
    subgraph "Processed Image Structure"
        IMGOBJ["Image Object<br/>Base Address<br/>Entry Point<br/>Raw Data Buffer"]
        SECTIONS["Image Sections<br/>Code/Data Mapping<br/>Virtual Addresses<br/>Section Flags"]
        SYMBOLS["Symbol Table<br/>Import Thunks<br/>Export Functions<br/>Function Names"]
    end
    
    XEX2HDR --> OPTHDR
    OPTHDR --> SECINFO
    SECINFO --> ENCDATA
    ENCDATA --> IMGOBJ
    IMGOBJ --> SECTIONS
    IMGOBJ --> SYMBOLS
```

**XEX Processing Pipeline**

```mermaid
flowchart TD
    RAW["Raw XEX Bytes"] --> VALIDATE["Header Validation<br/>Xex2Header.magic<br/>Security Info Check"]
    VALIDATE --> PATCH{"Patch File<br/>Available?"}
    
    PATCH -->|Yes| XEXPATCH["XexPatcher::apply<br/>Delta Patch Application<br/>Key Validation"]
    PATCH -->|No| DECRYPT["Decryption Phase"]
    XEXPATCH --> DECRYPT
    
    DECRYPT --> AESCHECK{"AES Encrypted?<br/>XEX_ENCRYPTION_NORMAL"}
    AESCHECK -->|Yes| AESDEC["AES-CBC Decryption<br/>Xex2RetailKey<br/>Session Key Derivation"]
    AESCHECK -->|No| DECOMP["Decompression Phase"]
    AESDEC --> DECOMP
    
    DECOMP --> COMPCHECK{"Compression Type?"}
    COMPCHECK -->|"XEX_COMPRESSION_BASIC"| BASIC["Basic Decompression<br/>Xex2FileBasicCompressionBlock"]
    COMPCHECK -->|"XEX_COMPRESSION_NORMAL"| NORMAL["LZX Decompression<br/>lzxDecompress()<br/>Block Validation"]
    COMPCHECK -->|"XEX_COMPRESSION_NONE"| MAPPING["Section Mapping"]
    
    BASIC --> MAPPING
    NORMAL --> MAPPING
    
    MAPPING --> PESECT["PE Section Processing<br/>IMAGE_SECTION_HEADER<br/>Code/Data Classification"]
    PESECT --> IMPORTS["Import Resolution<br/>Xex2ImportLibrary<br/>Symbol Generation"]
    IMPORTS --> IMGOBJ["Image Object Creation<br/>Memory Layout<br/>Address Mapping"]
```

Sources: [XenonUtils/xex.h:87-95](), [XenonUtils/xex.cpp:127-350](), [XenonUtils/xex_patcher.cpp:225-534]()

## Key Components and Data Structures

### XEX Header Processing

The system uses a hierarchy of structures to parse XEX headers. The `Xex2Header` contains metadata about the file, while optional headers provide specific configuration information.

| Component | Structure | Purpose |
|-----------|-----------|---------|
| Main Header | `Xex2Header` | File identification, security offset, header count |
| Optional Headers | `Xex2OptHeader` | Key-value pairs for file format, imports, base address |
| Security Info | `Xex2SecurityInfo` | Image size, load address, encryption keys, page descriptors |
| File Format | `Xex2OptFileFormatInfo` | Compression and encryption type specification |

### Compression and Encryption Support

```mermaid
graph LR
    subgraph "Encryption Types"
        ENCNONE["XEX_ENCRYPTION_NONE<br/>No processing required"]
        ENCNORMAL["XEX_ENCRYPTION_NORMAL<br/>AES-CBC with retail key"]
    end
    
    subgraph "Compression Types"
        COMPNONE["XEX_COMPRESSION_NONE<br/>Raw data copy"]
        COMPBASIC["XEX_COMPRESSION_BASIC<br/>Block-based with zeros"]
        COMPNORMAL["XEX_COMPRESSION_NORMAL<br/>LZX algorithm"]
        COMPDELTA["XEX_COMPRESSION_DELTA<br/>Delta patch format"]
    end
    
    subgraph "Processing Functions"
        AESCTX["AES_ctx<br/>AES_init_ctx_iv<br/>AES_CBC_decrypt_buffer"]
        LZXDEC["lzxDecompress<br/>mspack_system<br/>lzxd_stream"]
        DELTAPATCH["lzxDeltaApplyPatch<br/>Xex2DeltaPatch"]
    end
    
    ENCNORMAL --> AESCTX
    COMPNORMAL --> LZXDEC
    COMPDELTA --> DELTAPATCH
```

Sources: [XenonUtils/xex.h:49-61](), [XenonUtils/xex.cpp:145-258](), [XenonUtils/xex_patcher.cpp:144-181]()

## Import Resolution and Symbol Generation

The XEX processing system handles import libraries and generates symbol tables for known system functions. This enables the recompilation engine to properly handle external function calls.

### Import Processing Flow

```mermaid
sequenceDiagram
    participant XEX as "Xex2LoadImage"
    participant IMP as "Import Headers"
    participant LIB as "Import Libraries" 
    participant SYM as "Symbol Table"
    participant THUNK as "Thunk Generation"
    
    XEX->>IMP: "getOptHeaderPtr(XEX_HEADER_IMPORT_LIBRARIES)"
    IMP->>LIB: "Parse Xex2ImportLibrary structures"
    LIB->>SYM: "Lookup in XamExports/XboxKernelExports"
    SYM->>THUNK: "Generate function thunks"
    THUNK->>XEX: "Update Image.symbols map"
    
    Note over XEX,THUNK: "Creates 16-byte thunk code:<br/>0x00000060, 0x00000060,<br/>0x00000060, 0x2000804E"
```

The system maintains export tables for known Xbox 360 system libraries:

| Library | Export Table | Function Count |
|---------|--------------|----------------|
| `xam.xex` | `XamExports` | Xbox Application Model functions |
| `xboxkrnl.exe` | `XboxKernelExports` | Xbox kernel functions |

Sources: [XenonUtils/xex.cpp:117-125](), [XenonUtils/xex.cpp:296-347]()

## Integration with Recompilation Pipeline

The XEX processing system integrates with the broader recompilation pipeline by producing `Image` objects that contain all necessary information for analysis and code generation.

```mermaid
graph TD
    subgraph "XEX Processing Output"
        IMGDATA["Image.data<br/>Raw executable bytes"]
        IMGBASE["Image.base<br/>Load address"]
        IMGENTRY["Image.entry_point<br/>Execution start"]
        IMGSECTIONS["Image sections<br/>Code/data mapping"]
        IMGSYMBOLS["Image.symbols<br/>Function addresses"]
    end
    
    subgraph "Recompilation Engine Input"
        LOADCONFIG["LoadConfig Phase<br/>Image::ParseImage"]
        ANALYSE["Analyse Phase<br/>Function discovery"]
        RECOMPILE["Recompile Phase<br/>Code generation"]
    end
    
    IMGDATA --> LOADCONFIG
    IMGBASE --> LOADCONFIG
    IMGENTRY --> LOADCONFIG
    IMGSECTIONS --> ANALYSE
    IMGSYMBOLS --> ANALYSE
    
    LOADCONFIG --> ANALYSE
    ANALYSE --> RECOMPILE
```

Sources: [XenonUtils/xex.cpp:260-294](), [XenonUtils/image.h]()

---

# Page: XEX Loading and Parsing

# XEX Loading and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XenonUtils/xex.cpp](XenonUtils/xex.cpp)
- [XenonUtils/xex.h](XenonUtils/xex.h)

</details>



This document covers the XEX (Xbox 360 Executable) file loading and parsing system within XenonUtils. It focuses on the core functionality for reading XEX file headers, parsing image data, and creating in-memory representations suitable for recompilation. For information about XEX encryption and compression handling, see [Encryption and Compression Handling](#5.3). For details about the XEX patching system, see [XEX Patching System](#5.2).

## XEX File Structure Overview

XEX files are the native executable format for Xbox 360, containing encrypted and compressed PowerPC code along with metadata. The loading system handles the complex structure through several key components.

### XEX File Structure Diagram

```mermaid
graph TD
    XEXFILE[XEXFile] --> XEX2HEADER["Xex2Header"]
    XEX2HEADER --> OPTHEADERS["Optional Headers[]"]
    XEX2HEADER --> SECURITY["Xex2SecurityInfo"]
    
    OPTHEADERS --> FILEFORMAT["Xex2OptFileFormatInfo"]
    OPTHEADERS --> IMPORTS["Xex2ImportHeader"]
    OPTHEADERS --> BASEADDR["XEX_HEADER_IMAGE_BASE_ADDRESS"]
    OPTHEADERS --> ENTRYPOINT["XEX_HEADER_ENTRY_POINT"]
    
    SECURITY --> IMAGESIZE["imageSize"]
    SECURITY --> LOADADDR["loadAddress"]
    SECURITY --> AESKEY["aesKey[16]"]
    
    FILEFORMAT --> ENCTYPE["encryptionType"]
    FILEFORMAT --> COMPTYPE["compressionType"]
    
    IMPORTS --> STRINGTABLE["String Table"]
    IMPORTS --> LIBRARIES["Xex2ImportLibrary[]"]
    LIBRARIES --> DESCRIPTORS["Xex2ImportDescriptor[]"]
    DESCRIPTORS --> THUNKS["Xex2ThunkData[]"]
```

Sources: [XenonUtils/xex.h:87-95](), [XenonUtils/xex.h:113-131](), [XenonUtils/xex.h:189-194]()

## Loading Pipeline

The XEX loading process follows a structured pipeline implemented in the `Xex2LoadImage` function. This function transforms raw XEX file bytes into an `Image` object ready for analysis and recompilation.

### XEX Loading Pipeline Diagram

```mermaid
graph TD
    RAWDATA["Raw XEX Data"] --> PARSEHEADER["Parse Xex2Header"]
    PARSEHEADER --> GETSECURITY["Get Xex2SecurityInfo"]
    GETSECURITY --> GETFILEFORMAT["Get Xex2OptFileFormatInfo"]
    
    GETFILEFORMAT --> CHECKENC{"`encryptionType == XEX_ENCRYPTION_NORMAL`"}
    CHECKENC -->|Yes| DECRYPT["Decrypt with AES"]
    CHECKENC -->|No| SKIPENC["Skip Encryption"]
    
    DECRYPT --> CHECKCOMP{"`compressionType`"}
    SKIPENC --> CHECKCOMP
    
    CHECKCOMP -->|XEX_COMPRESSION_NONE| COPYRAW["Copy Raw Data"]
    CHECKCOMP -->|XEX_COMPRESSION_BASIC| BASICDECOMP["Basic Decompression"]
    CHECKCOMP -->|XEX_COMPRESSION_NORMAL| NORMALDECOMP["LZX Decompression"]
    
    COPYRAW --> CREATEIMAGE["Create Image Object"]
    BASICDECOMP --> CREATEIMAGE
    NORMALDECOMP --> CREATEIMAGE
    
    CREATEIMAGE --> PARSEDOS["Parse IMAGE_DOS_HEADER"]
    PARSEDOS --> PARSENT["Parse IMAGE_NT_HEADERS32"]
    PARSENT --> MAPSECTIONS["Map Image Sections"]
    MAPSECTIONS --> PROCESSIMPORTS["Process Import Tables"]
    PROCESSIMPORTS --> RETURNIMAGE["Return Image"]
```

Sources: [XenonUtils/xex.cpp:127-350]()

## Header Parsing

The XEX header parsing system handles the complex nested structure of XEX files through several key data structures and parsing functions.

### Core Header Structures

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `Xex2Header` | Main XEX file header | `magic`, `moduleFlags`, `headerSize`, `securityOffset`, `headerCount` |
| `Xex2SecurityInfo` | Security and image metadata | `imageSize`, `loadAddress`, `aesKey`, `pageDescriptorCount` |
| `Xex2OptFileFormatInfo` | Encryption/compression info | `encryptionType`, `compressionType`, `infoSize` |

The optional header system uses the `getOptHeaderPtr` function to locate specific headers by their key values defined in `Xex2HeaderKeys`.

### Header Parsing Process

```mermaid
graph LR
    XEXDATA["XEX File Data"] --> XEX2HDR["Cast to Xex2Header"]
    XEX2HDR --> OPTHDR["Optional Headers Array"]
    OPTHDR --> GETOPT["getOptHeaderPtr()"]
    
    GETOPT --> SECURITY["Security Info"]
    GETOPT --> FILEFORMAT["File Format Info"]
    GETOPT --> BASEADDR["Base Address"]
    GETOPT --> ENTRYPOINT["Entry Point"]
    GETOPT --> IMPORTS["Import Libraries"]
    
    SECURITY --> SECOFFSET["data + securityOffset"]
    SECOFFSET --> SECINFO["Xex2SecurityInfo"]
```

Sources: [XenonUtils/xex.h:240-264](), [XenonUtils/xex.cpp:129-131]()

## Section Mapping

After decompression, the XEX loader maps the internal PE sections into the `Image` object. This process extracts the DOS header, NT headers, and section information from the decompressed data.

### Section Mapping Implementation

The section mapping process occurs in these steps:

1. **DOS Header Extraction**: Cast decompressed data to `IMAGE_DOS_HEADER` at offset 0
2. **NT Headers Location**: Use `e_lfanew` to locate `IMAGE_NT_HEADERS32`
3. **Section Enumeration**: Process each `IMAGE_SECTION_HEADER` in the section array
4. **Section Mapping**: Call `Image::Map()` for each section with appropriate flags

```mermaid
graph TD
    DECOMPDATA["Decompressed Data"] --> DOSHEADER["IMAGE_DOS_HEADER"]
    DOSHEADER --> ELFANEW["e_lfanew offset"]
    ELFANEW --> NTHEADERS["IMAGE_NT_HEADERS32"]
    NTHEADERS --> FILEHEADER["IMAGE_FILE_HEADER"]
    FILEHEADER --> NUMSECTIONS["NumberOfSections"]
    NTHEADERS --> SECTIONS["IMAGE_SECTION_HEADER[]"]
    
    SECTIONS --> SECTIONLOOP{"`for each section`"}
    SECTIONLOOP --> CHECKFLAGS["Check Characteristics"]
    CHECKFLAGS --> SETFLAGS["Set SectionFlags"]
    SETFLAGS --> IMAGEMAP["Image::Map()"]
    IMAGEMAP --> NEXTSECTION["Next Section"]
    NEXTSECTION --> SECTIONLOOP
```

Sources: [XenonUtils/xex.cpp:264-294]()

## Import Resolution

The XEX import system resolves external library dependencies through a structured import table format. The loader processes imports from known Xbox 360 system libraries like `xam.xex` and `xboxkrnl.exe`.

### Import Table Structure

The import resolution follows this hierarchy:

1. **Import Header** (`Xex2ImportHeader`): Contains overall import metadata
2. **String Table**: Library names stored as null-terminated strings
3. **Import Libraries** (`Xex2ImportLibrary`): Per-library import information  
4. **Import Descriptors** (`Xex2ImportDescriptor`): Individual import entries
5. **Thunk Data** (`Xex2ThunkData`): Import resolution data

### Import Processing Flow

```mermaid
graph TD
    IMPORTS["Xex2ImportHeader"] --> STRINGTBL["Parse String Table"]
    STRINGTBL --> LIBARRAY["Library Array"]
    LIBARRAY --> FOREACHLIB{"`for each library`"}
    
    FOREACHLIB --> CHECKNAME{"`Library Name`"}
    CHECKNAME -->|xam.xex| XAMEXPORTS["XamExports Map"]
    CHECKNAME -->|xboxkrnl.exe| KERNELEXPORTS["XboxKernelExports Map"]
    CHECKNAME -->|other| DUMMYEXPORTS["DummyExports Map"]
    
    XAMEXPORTS --> PROCESSIMPS["Process Import Descriptors"]
    KERNELEXPORTS --> PROCESSIMPS
    DUMMYEXPORTS --> PROCESSIMPS
    
    PROCESSIMPS --> FOREACHTHUNK{"`for each thunk`"}
    FOREACHTHUNK --> GETORDINAL["Extract Ordinal"]
    GETORDINAL --> LOOKUPNAME["Lookup Export Name"]
    LOOKUPNAME --> CREATESYMBOL["Create Symbol Entry"]
    CREATESYMBOL --> PATCHTHUNK["Patch Thunk Code"]
    PATCHTHUNK --> NEXTTHUNK["Next Thunk"]
    NEXTTHUNK --> FOREACHTHUNK
```

The import resolution creates symbol entries in the `Image::symbols` map and patches thunk locations with stub code (`0x00000060, 0x00000060, 0x00000060, 0x2000804E`).

Sources: [XenonUtils/xex.cpp:296-347](), [XenonUtils/xex.cpp:117-125]()

## Image Object Creation

The final result of XEX loading is an `Image` object that contains:

- **Raw Data**: Decompressed executable image in `image.data`
- **Base Address**: Load address from security info or base address header
- **Entry Point**: Program entry point from optional headers
- **Section Mappings**: Named sections with virtual addresses and flags
- **Symbol Table**: Import symbols with names and addresses

The `Image` object provides the foundation for subsequent analysis and recompilation phases in the XenonRecomp pipeline.

Sources: [XenonUtils/xex.cpp:260-261](), [XenonUtils/xex.cpp:267-277]()

---

# Page: XEX Patching System

# XEX Patching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XenonUtils/xex_patcher.cpp](XenonUtils/xex_patcher.cpp)
- [XenonUtils/xex_patcher.h](XenonUtils/xex_patcher.h)

</details>



## Purpose and Scope

The XEX Patching System provides functionality for applying differential patches to Xbox 360 executable files (`.xex`). This system handles the complex process of merging patch data with base XEX files, including validation, decryption, decompression, and delta patch application. For information about loading and parsing XEX files, see [XEX Loading and Parsing](#5.1). For details on XEX encryption and compression handling, see [Encryption and Compression Handling](#5.3).

## System Overview

The XEX Patching System operates through the `XexPatcher` class, which provides static methods for applying patches to XEX files. The system supports delta patches that contain only the differences between the original and updated executable, enabling efficient distribution of Xbox 360 game updates.

### XEX Patching Pipeline

```mermaid
flowchart TD
    BaseXEX["Base XEX File"] --> ValidateBase["Validate XEX2 Magic"]
    PatchFile["Patch XEX File"] --> ValidatePatch["Validate Patch File"]
    ValidateBase --> ValidateHeaders["Validate Headers & Compatibility"]
    ValidatePatch --> ValidateHeaders
    
    ValidateHeaders --> CreateTarget["Create Target Header"]
    CreateTarget --> DecryptKeys["Decrypt & Validate Keys"]
    DecryptKeys --> ProcessBase["Process Base XEX"]
    
    ProcessBase --> DecryptBase["Decrypt Base XEX"]
    DecryptBase --> DecompressBase["Decompress Base XEX"]
    DecompressBase --> ApplyDeltas["Apply Delta Patches"]
    
    ApplyDeltas --> ProcessPatch["Process Patch Data"]
    ProcessPatch --> DecryptPatch["Decrypt Patch Data"]
    DecryptPatch --> ApplyBlocks["Apply Compressed Blocks"]
    ApplyBlocks --> OutputXEX["Output Patched XEX"]
    
    ValidateHeaders -->|Invalid| ErrorInvalid["Result::PatchIncompatible"]
    DecryptKeys -->|Key Mismatch| ErrorIncompatible["Result::PatchIncompatible"]
    ApplyDeltas -->|LZX Error| ErrorFailed["Result::PatchFailed"]
```

Sources: [XenonUtils/xex_patcher.cpp:225-534]()

## Core Components

### XexPatcher Class

The `XexPatcher` class serves as the primary interface for patch operations, providing two main entry points for applying patches.

| Method | Purpose | Parameters |
|--------|---------|------------|
| `apply(bytes)` | Apply patch from memory buffers | Source XEX data, patch data, output buffer |
| `apply(paths)` | Apply patch from file paths | Base XEX path, patch path, output path |

### Result Enumeration

The system uses a comprehensive result enumeration to indicate the outcome of patch operations:

| Result Value | Description |
|--------------|-------------|
| `Success` | Patch applied successfully |
| `FileOpenFailed` | Failed to open input files |
| `XexFileInvalid` | Base XEX file is invalid |
| `PatchFileInvalid` | Patch file is invalid |
| `PatchIncompatible` | Patch incompatible with base XEX |
| `PatchFailed` | Patch application failed |

Sources: [XenonUtils/xex_patcher.h:21-37]()

### LZX Compression System

The patching system includes a custom LZX decompression implementation optimized for in-memory operations.

```mermaid
graph TD
    LZXData["LZX Compressed Data"] --> MemoryFile["mspack_memory_file"]
    WindowData["Reference Window Data"] --> LZXDecompressor["lzxd_stream"]
    MemoryFile --> LZXDecompressor
    LZXDecompressor --> DecompressedData["Decompressed Output"]
    
    subgraph "Memory File Operations"
        MemoryOpen["mspack_memory_open"]
        MemoryRead["mspack_memory_read"]
        MemoryWrite["mspack_memory_write"]
        MemoryClose["mspack_memory_close"]
    end
```

Sources: [XenonUtils/xex_patcher.cpp:27-181]()

## Delta Patch Application Process

### Delta Patch Structure

Delta patches consist of a series of operations that modify specific regions of the target executable.

```mermaid
graph LR
    DeltaPatch["Xex2DeltaPatch"] --> CompressedLength["compressedLength"]
    DeltaPatch --> UncompressedLength["uncompressedLength"]  
    DeltaPatch --> NewAddress["newAddress"]
    DeltaPatch --> OldAddress["oldAddress"]
    DeltaPatch --> PatchData["patchData[]"]
    
    CompressedLength --> ZeroOp["0: Zero Fill"]
    CompressedLength --> MoveOp["1: Move Data"]
    CompressedLength --> LZXOp["N: LZX Decompress"]
```

### Delta Application Algorithm

The delta patch application follows a specific algorithm for handling different patch operation types:

1. **Zero Fill Operation** (`compressedLength == 0`): Fill target region with zeros
2. **Move Operation** (`compressedLength == 1`): Copy data from old address to new address  
3. **LZX Decompress Operation** (`compressedLength > 1`): Decompress LZX data with reference window

Sources: [XenonUtils/xex_patcher.cpp:183-223]()

## Security and Validation

### Key Validation Process

The patching system performs extensive cryptographic validation to ensure patch authenticity and compatibility.

```mermaid
flowchart TD
    OriginalKey["Original XEX AES Key"] --> DecryptOrig["Decrypt with Xex2RetailKey"]
    PatchKey["Patch XEX AES Key"] --> DecryptPatch["Decrypt with New Key"]
    NewKey["New XEX AES Key"] --> DecryptNew["Decrypt with Xex2RetailKey"]
    ImageKeySource["Patch ImageKeySource"] --> DecryptImage["Decrypt with New Key"]
    
    DecryptOrig --> ValidateKeys["Compare Decrypted Keys"]
    DecryptImage --> ValidateKeys
    ValidateKeys -->|Match| ProceedPatch["Proceed with Patch"]
    ValidateKeys -->|Mismatch| RejectPatch["Result::PatchIncompatible"]
```

### Block Validation

Each compressed block undergoes SHA-1 hash validation before processing to ensure data integrity.

Sources: [XenonUtils/xex_patcher.cpp:322-353](), [XenonUtils/xex_patcher.cpp:503-518]()

## Compression Type Handling

The system supports multiple compression types used in XEX files:

| Compression Type | Constant | Handling Method |
|------------------|----------|-----------------|
| None | `XEX_COMPRESSION_NONE` | Direct copy |
| Basic | `XEX_COMPRESSION_BASIC` | In-place decompression with zero blocks |
| Normal | `XEX_COMPRESSION_NORMAL` | LZX decompression |
| Delta | `XEX_COMPRESSION_DELTA` | Delta patch application |

### Basic Compression Decompression

```mermaid
graph TD
    CompressedBlocks["Xex2FileBasicCompressionBlock[]"] --> ReverseIter["Reverse Iteration"]
    ReverseIter --> ProcessBlock["Process Block[i]"]
    ProcessBlock --> ZeroFill["Fill zeroSize bytes with 0"]
    ZeroFill --> DataCopy["Copy dataSize bytes"]
    DataCopy --> NextBlock["Next Block"]
    NextBlock --> ProcessBlock
```

Sources: [XenonUtils/xex_patcher.cpp:378-405](), [XenonUtils/xex_patcher.cpp:406-461]()

## Integration Points

### Memory Management

The system utilizes memory-mapped files for efficient handling of large XEX files and provides custom memory management for LZX operations through the `mspack_system` interface.

### Error Handling

The patching system provides detailed error reporting through the `Result` enumeration, allowing calling code to determine specific failure reasons and take appropriate action.

### Build System Integration

The XEX patching functionality integrates with the broader XenonRecomp build system through the XenonUtils component, providing patching capabilities to the main recompilation pipeline.

Sources: [XenonUtils/xex_patcher.cpp:535-568]()

---

# Page: Encryption and Compression Handling

# Encryption and Compression Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XenonUtils/xex.cpp](XenonUtils/xex.cpp)
- [XenonUtils/xex.h](XenonUtils/xex.h)
- [XenonUtils/xex_patcher.cpp](XenonUtils/xex_patcher.cpp)
- [XenonUtils/xex_patcher.h](XenonUtils/xex_patcher.h)

</details>



This document covers the encryption and compression mechanisms used in XEX (Xbox 360 Executable) file processing within the XenonRecomp system. The content specifically focuses on the cryptographic operations, compression algorithms, and data structures that enable secure loading and patching of Xbox 360 executables.

For information about XEX file structure and parsing, see [XEX Loading and Parsing](#5.1). For details about the patching workflow, see [XEX Patching System](#5.2).

## Encryption System Overview

The XenonRecomp system implements AES-based encryption handling for Xbox 360 executables using a retail key infrastructure. The encryption system supports two primary modes defined in the `Xex2EncryptionType` enumeration.

### Encryption Types and Key Management

```mermaid
graph TD
    XexFile["XEX File"] --> CheckEnc{"Encryption Type?"}
    CheckEnc -->|XEX_ENCRYPTION_NONE| NoDecrypt["No Decryption"]
    CheckEnc -->|XEX_ENCRYPTION_NORMAL| AESDecrypt["AES CBC Decryption"]
    
    AESDecrypt --> DecryptKey["Decrypt AES Key"]
    DecryptKey --> DecryptPayload["Decrypt Payload Data"]
    
    RetailKey["Xex2RetailKey"] --> DecryptKey
    BlankIV["AESBlankIV"] --> DecryptKey
    SecurityInfo["Xex2SecurityInfo.aesKey"] --> DecryptKey
    
    DecryptKey --> PlaintextKey["Decrypted Key"]
    PlaintextKey --> DecryptPayload
    DecryptPayload --> PlaintextData["Decrypted XEX Data"]
    
    NoDecrypt --> PlaintextData
```

The encryption process utilizes several key components:

| Component | Purpose | Location |
|-----------|---------|----------|
| `Xex2RetailKey` | Master decryption key for Xbox 360 retail XEX files | [XenonUtils/xex.h:5]() |
| `AESBlankIV` | Initialization vector for AES CBC operations | [XenonUtils/xex.h:6]() |
| `Xex2SecurityInfo.aesKey` | Per-executable encrypted key stored in XEX header | [XenonUtils/xex.h:125]() |
| `AES_ctx` | AES context structure from tiny-AES-c library | [XenonUtils/xex.cpp:148]() |

Sources: [XenonUtils/xex.h:5-6](), [XenonUtils/xex.h:49-53](), [XenonUtils/xex.h:125](), [XenonUtils/xex.cpp:145-158]()

### AES Decryption Implementation

The decryption process follows a two-stage approach where the executable's AES key is first decrypted using the retail key, then used to decrypt the actual payload data.

```mermaid
graph LR
    subgraph "Key Decryption Phase"
        EncKey["Encrypted AES Key"] --> AESCtx1["AES_init_ctx_iv"]
        RetailKey["Xex2RetailKey"] --> AESCtx1
        BlankIV1["AESBlankIV"] --> AESCtx1
        AESCtx1 --> Decrypt1["AES_CBC_decrypt_buffer"]
        Decrypt1 --> PlainKey["Decrypted Key"]
    end
    
    subgraph "Payload Decryption Phase"
        EncPayload["Encrypted Payload"] --> AESCtx2["AES_init_ctx_iv"]
        PlainKey --> AESCtx2
        BlankIV2["AESBlankIV"] --> AESCtx2
        AESCtx2 --> Decrypt2["AES_CBC_decrypt_buffer"]
        Decrypt2 --> PlainPayload["Decrypted Payload"]
    end
```

The implementation in `Xex2LoadImage` demonstrates this pattern at [XenonUtils/xex.cpp:147-158](), while the XEX patcher implements similar logic at [XenonUtils/xex_patcher.cpp:335-346]().

Sources: [XenonUtils/xex.cpp:147-158](), [XenonUtils/xex_patcher.cpp:335-346](), [XenonUtils/xex_patcher.cpp:367-371]()

## Compression System Overview

The compression system handles four distinct compression types defined in `Xex2CompressionType`, each with different algorithms and data structures.

### Compression Type Architecture

```mermaid
graph TD
    CompressedXEX["Compressed XEX Data"] --> CheckComp{"Compression Type?"}
    CheckComp -->|XEX_COMPRESSION_NONE| NoneHandler["No Decompression"]
    CheckComp -->|XEX_COMPRESSION_BASIC| BasicHandler["Basic Block Decompression"]
    CheckComp -->|XEX_COMPRESSION_NORMAL| NormalHandler["LZX Decompression"]
    CheckComp -->|XEX_COMPRESSION_DELTA| DeltaHandler["Delta Patch Application"]
    
    BasicHandler --> BasicBlocks["Xex2FileBasicCompressionBlock"]
    NormalHandler --> LZXDecomp["lzxDecompress"]
    DeltaHandler --> DeltaPatch["Xex2DeltaPatch"]
    
    BasicBlocks --> BasicResult["Decompressed Data"]
    LZXDecomp --> NormalResult["Decompressed Data"]
    DeltaPatch --> DeltaResult["Patched Data"]
    NoneHandler --> NoneResult["Original Data"]
    
    BasicResult --> FinalData["Final Image Data"]
    NormalResult --> FinalData
    DeltaResult --> FinalData
    NoneResult --> FinalData
```

Sources: [XenonUtils/xex.h:55-61](), [XenonUtils/xex.cpp:140](), [XenonUtils/xex.cpp:167-257]()

### Basic Compression Implementation

Basic compression uses a simple block-based approach with data blocks followed by zero-filled regions. The decompression process iterates through `Xex2FileBasicCompressionBlock` structures.

| Field | Purpose | Type |
|-------|---------|------|
| `dataSize` | Size of actual data in block | `be<uint32_t>` |
| `zeroSize` | Size of zero-filled region following data | `be<uint32_t>` |

The decompression algorithm at [XenonUtils/xex.cpp:172-196]() processes each block by copying the data portion and zero-filling the remainder.

Sources: [XenonUtils/xex.h:159-168](), [XenonUtils/xex.cpp:172-196]()

### LZX Compression Implementation

Normal compression employs the LZX algorithm with block-based validation using SHA-1 hashes. The process involves multiple phases:

```mermaid
graph TD
    CompressedBlocks["Xex2CompressedBlockInfo Blocks"] --> ValidateLoop["Block Validation Loop"]
    ValidateLoop --> SHA1Check["SHA-1 Hash Verification"]
    SHA1Check --> ExtractChunks["Extract Data Chunks"]
    ExtractChunks --> CompBuffer["Compressed Buffer"]
    CompBuffer --> LZXDecomp["lzxDecompress"]
    
    WindowSize["Window Size"] --> LZXDecomp
    LZXDecomp --> DecompData["Decompressed Image"]
    
    SHA1Check -->|Hash Mismatch| ErrorReturn["Return Empty Image"]
```

The implementation at [XenonUtils/xex.cpp:197-257]() demonstrates the complete LZX decompression pipeline including hash validation and chunk extraction.

Sources: [XenonUtils/xex.h:170-180](), [XenonUtils/xex.cpp:197-257](), [XenonUtils/xex_patcher.cpp:144-181]()

## Delta Compression and Patching

Delta compression is primarily used in the XEX patching system to apply incremental updates. The `Xex2DeltaPatch` structure defines patch operations that can zero memory, copy data, or apply LZX-compressed deltas.

### Delta Patch Structure and Operations

```mermaid
graph TD
    DeltaPatch["Xex2DeltaPatch"] --> CheckLength{"compressedLength?"}
    CheckLength -->|0| ZeroOp["Zero Memory Operation"]
    CheckLength -->|1| CopyOp["Copy Memory Operation"]
    CheckLength -->|>1| LZXOp["LZX Delta Operation"]
    
    ZeroOp --> ZeroMem["memset(newAddress, 0, uncompressedLength)"]
    CopyOp --> CopyMem["memcpy(newAddress, oldAddress, uncompressedLength)"]
    LZXOp --> LZXDelta["lzxDecompress with window data"]
    
    ZeroMem --> NextPatch["Process Next Patch"]
    CopyMem --> NextPatch
    LZXDelta --> NextPatch
```

The delta patch application logic at [XenonUtils/xex_patcher.cpp:183-223]() processes patch entries until encountering a terminator (all fields zero).

Sources: [XenonUtils/xex.h:133-140](), [XenonUtils/xex_patcher.cpp:183-223](), [XenonUtils/xex_patcher.cpp:524-527]()

## Integration with XEX Processing Pipeline

The encryption and compression systems integrate seamlessly with the broader XEX processing pipeline, handling both loading and patching scenarios.

### XEX Loading Integration

```mermaid
graph TD
    XEXData["Raw XEX Bytes"] --> ParseHeader["Parse Xex2Header"]
    ParseHeader --> GetFileFormat["Get Xex2OptFileFormatInfo"]
    GetFileFormat --> DecryptStage["Encryption Handling"]
    DecryptStage --> DecompressStage["Compression Handling"]
    DecompressStage --> ImageMapping["Image Section Mapping"]
    
    subgraph "DecryptStage"
        CheckEnc["Check encryptionType"] --> AESDecrypt["AES Decryption"]
    end
    
    subgraph "DecompressStage" 
        CheckComp["Check compressionType"] --> SelectAlgo["Select Algorithm"]
        SelectAlgo --> BasicDecomp["Basic/LZX/Delta"]
    end
```

Sources: [XenonUtils/xex.cpp:127-350](), [XenonUtils/xex.cpp:131](), [XenonUtils/xex.cpp:138-258]()

### XEX Patching Integration

The patching system handles encryption and compression for both the base XEX and the patch file, requiring coordinated decryption and delta application.

```mermaid
graph TD
    BaseXEX["Base XEX File"] --> ValidatePatch["Validate Patch Compatibility"]
    PatchXEX["Patch XEX File"] --> ValidatePatch
    ValidatePatch --> DecryptBase["Decrypt Base XEX"]
    ValidatePatch --> DecryptPatch["Decrypt Patch Data"]
    DecryptBase --> DecompressBase["Decompress Base XEX"]
    DecryptPatch --> ApplyDeltas["Apply Delta Patches"]
    DecompressBase --> ApplyDeltas
    ApplyDeltas --> PatchedXEX["Patched XEX Output"]
```

The complete patching workflow at [XenonUtils/xex_patcher.cpp:225-534]() demonstrates the coordination between encryption handling, compression processing, and delta patch application.

Sources: [XenonUtils/xex_patcher.cpp:225-534](), [XenonUtils/xex_patcher.cpp:367-405](), [XenonUtils/xex_patcher.cpp:477-494]()

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [README.md](README.md)

</details>



This section covers XenonAnalyse and related utilities that perform static analysis on Xbox 360 executable files. These tools are responsible for extracting structural information from XEX files, including jump table detection and function boundary identification, which are critical for successful recompilation.

For information about the core recompilation process that consumes the output from these analysis tools, see [Core Recompilation Engine](#3). For details about XEX file structure and parsing, see [XEX File Processing](#5).

## XenonAnalyse Overview

XenonAnalyse is a standalone command-line tool that performs static analysis on XEX files to extract information that cannot be easily determined during the recompilation process. The tool outputs its findings in TOML format, which can then be consumed by XenonRecomp during the configuration phase.

### Command Line Usage

```bash
XenonAnalyse [input XEX file path] [output jump table TOML file path]
```

The tool accepts a single XEX file as input and generates a TOML file containing all detected jump tables and function boundaries. This output file can be referenced in the main recompiler configuration.

**Analysis Pipeline Overview**

```mermaid
graph TD
    XEX[XEXFile] --> ANALYZE["XenonAnalyse"]
    ANALYZE --> JUMPTABLE["Jump Table Detection"]
    ANALYZE --> FUNCBOUND["Function Boundary Analysis"]
    JUMPTABLE --> JUMPTOML["Jump Tables TOML"]
    FUNCBOUND --> FUNCTOML["Function Definitions"]
    JUMPTOML --> RECOMPCONFIG["Recompiler Configuration"]
    FUNCTOML --> RECOMPCONFIG
    RECOMPCONFIG --> XENONRECOMP["XenonRecomp"]
    
    PDATASECT[".pdata Section"] --> FUNCBOUND
    BRANCHSCAN["Branch Link Scanning"] --> FUNCBOUND
    MTCTRPATTERN["mtctr r0 Pattern"] --> JUMPTABLE
```

Sources: [README.md:87-98](), [README.md:41-46]()

## Jump Table Detection

Jump tables are critical control flow structures that require special handling during recompilation. XenonAnalyse includes specialized logic for detecting these patterns through static analysis of PowerPC assembly code.

### Detection Algorithm

The jump table detection algorithm searches for predictable assembly patterns commonly generated by Xbox 360 compilers. The primary detection mechanism involves locating the `mtctr r0` instruction, which is almost always followed by a `bctr` instruction, with preceding instructions computing the jump address.

```mermaid
graph TD
    START["Start Analysis"] --> SCANTEXT["Scan .text Section"]
    SCANTEXT --> FINDMTCTR["Search for 'mtctr r0'"]
    FINDMTCTR --> CHECKNEXT["Check Next Instruction"]
    CHECKNEXT --> ISBCTR{"Is 'bctr'?"}
    ISBCTR -->|Yes| ANALYZEPREV["Analyze Previous Instructions"]
    ISBCTR -->|No| CONTINUE["Continue Scanning"]
    ANALYZEPREV --> COMPUTEADDR["Extract Address Computation"]
    COMPUTEADDR --> VALIDATETABLE["Validate Jump Table Structure"]
    VALIDATETABLE --> ADDTABLE["Add to Jump Table List"]
    ADDTABLE --> CONTINUE
    CONTINUE --> FINDMTCTR
    FINDMTCTR --> DONE["Generate TOML Output"]
```

### Game-Specific Variations

The current implementation includes specialized logic for detecting jump tables in Sonic Unleashed. However, variations in assembly patterns between different games (likely due to compiler updates) may require modifications to the detection logic. There is currently no fully generic solution for handling all possible jump table patterns.

### TOML Output Format

Detected jump tables are output in TOML format with the following structure:

```toml
switch_table_file_path = "SWA_switch_tables.toml"
```

The referenced TOML file contains detailed information about each detected jump table, allowing XenonRecomp to generate proper switch statements during code generation.

Sources: [README.md:33-40](), [README.md:126-128]()

## Function Boundary Analysis

Accurate function boundary detection is essential for proper code generation. XenonAnalyse employs a multi-stage approach to identify function start and end addresses using both metadata and static analysis techniques.

### Analysis Methods

**Primary Detection Methods**

```mermaid
graph TD
    XEXFILE["XEX File"] --> PDATACHECK["Check .pdata Section"]
    PDATACHECK --> HASSTACKSPACE{"Function Has Stack Space?"}
    HASSTACKSPACE -->|Yes| PDATAFUNC["Use .pdata Boundaries"]
    HASSTACKSPACE -->|No| STATICANALYSIS["Static Analysis Required"]
    
    STATICANALYSIS --> BRANCHSCAN["Scan for Branch Link Instructions"]
    BRANCHSCAN --> FUNCSTART["Identify Function Start"]
    FUNCSTART --> LENGTHANALYSIS["Determine Function Length"]
    LENGTHANALYSIS --> BOUNDARIES["Function Boundaries"]
    
    PDATAFUNC --> BOUNDARIES
    BOUNDARIES --> VALIDATION["Validate Boundaries"]
    VALIDATION --> OUTPUT["TOML Function Definitions"]
```

### .pdata Section Analysis

Functions that allocate stack space have their boundaries explicitly defined in the `.pdata` segment of the XEX file. This provides the most reliable method for determining function boundaries, as the metadata is generated by the compiler and contains precise start and end addresses.

### Static Analysis Fallback

For functions not found in the `.pdata` segment, the analyzer employs static analysis techniques:

1. **Function Start Detection**: Searches for branch link instructions that indicate function calls
2. **Length Determination**: Uses control flow analysis to determine where functions end
3. **Validation**: Verifies that detected boundaries don't overlap with known functions

### Limitations and Workarounds

The analyzer has known limitations with certain code patterns:

| Issue | Description | Workaround |
|-------|-------------|------------|
| Jump Table Functions | Functions containing jump tables appear as tail calls | Manual function definition in TOML |
| Complex Control Flow | Unusual branching patterns may confuse boundary detection | Explicit boundary specification |
| Compiler Variations | Different Xbox 360 SDK versions may use different patterns | Update detection logic per game |

```toml
functions = [
    { address = 0x824E7EF0, size = 0x98 },
    { address = 0x824E7F28, size = 0x60 },
]
```

Sources: [README.md:41-46](), [README.md:183-192]()

## Analysis Integration Pipeline

The analysis tools integrate with the broader XenonRecomp pipeline through a structured workflow that ensures all necessary metadata is available before recompilation begins.

### Workflow Integration

```mermaid
graph TD
    PATCH[["XEX Patcher<br/>(Optional)"]] --> PATCHEDXEX["Patched XEX File"]
    ORIGINALXEX["Original XEX File"] --> PATCHEDXEX
    PATCHEDXEX --> ANALYSE["XenonAnalyse"]
    
    ANALYSE --> JUMPTOML["switch_tables.toml"]
    ANALYSE --> FUNCDATA["Function Boundary Data"]
    
    JUMPTOML --> MAINCONFIG["Main Configuration TOML"]
    FUNCDATA --> MAINCONFIG
    USERCONFIG["Manual Configuration"] --> MAINCONFIG
    
    MAINCONFIG --> LOADCONFIG["LoadConfig Phase"]
    LOADCONFIG --> ANALYSEPHASE["Analyse Phase"]
    ANALYSEPHASE --> RECOMPILE["Recompile Phase"]
```

### Configuration Dependencies

The analysis tools produce configuration data that is consumed during multiple phases of recompilation:

| Analysis Output | Consumption Phase | Usage |
|-----------------|-------------------|--------|
| Jump Tables | Recompile Phase | Generate switch statements |
| Function Boundaries | Analyse Phase | Function discovery validation |
| Manual Overrides | LoadConfig Phase | Configuration validation |

### Error Handling and Validation

When analysis tools cannot automatically detect certain patterns, the system provides mechanisms for manual intervention:

```toml
# Manual function boundary override
functions = [
    { address = 0x824E7EF0, size = 0x98 }
]

# Jump table manual definition
[[switch_table]]
address = 0x82345678
entries = 8
```

Sources: [README.md:183-192](), [README.md:126-128]()

## Future Enhancements

The analysis system has several areas identified for improvement:

### Planned Improvements

1. **Generic Jump Table Detection**: Development of pattern-agnostic detection algorithms
2. **Enhanced Function Analysis**: Integration of jump table information into boundary detection
3. **Cross-Reference Analysis**: Using call graphs to improve function boundary accuracy
4. **Automated Pattern Learning**: Machine learning approaches for detecting compiler-specific patterns

### Extension Points

The modular design allows for additional analysis passes to be integrated:

- **Exception Handler Detection**: Identifying exception handling metadata
- **Virtual Function Analysis**: Detecting C++ virtual function patterns  
- **Data Structure Analysis**: Identifying complex data structures and layouts

Sources: [README.md:41-46](), [README.md:33-40]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)

</details>



This guide provides comprehensive technical information for developers who want to extend or modify the XenonRecomp system. It covers the architecture, development workflow, and common extension points of the codebase. For end-user documentation on using the tools, see [XenonRecomp Overview](#1).

## Development Environment Setup

### Prerequisites

To work on XenonRecomp, you'll need:

- CMake 3.20 or later
- Clang 18 or later (strongly recommended, other compilers are not officially supported)
- Git (for cloning the repository with submodules)
- A C++17 compatible development environment

### Building from Source

The project uses CMake as its build system with several submodules. To get started:

```bash
# Clone the repository with submodules
git clone --recursive https://github.com/hedge-dev/XenonRecomp.git
cd XenonRecomp

# Create and enter build directory
mkdir build
cd build

# Configure and build
cmake .. -DCMAKE_CXX_COMPILER=clang++ -DCMAKE_BUILD_TYPE=Release
cmake --build . --config Release
```

For Windows development, you can use the clang-cl toolset and open the project in Visual Studio's CMake integration.

```mermaid
graph TD
    subgraph "Build System Overview"
        CMake["CMake Build System"]
        VS["Visual Studio<br/>CMake Integration"]
        Clang["Clang 18+<br/>C++17 Support"]
        
        CMake --> VS
        Clang --> VS
        Clang --> CMake
    end
    
    subgraph "Build Outputs"
        XR["XenonRecomp<br/>Executable"]
        XA["XenonAnalyse<br/>Executable"]
        XU["XenonUtils<br/>Library"]
        XT["XenonTests<br/>Executable"]
    end
    
    CMake --> XR
    CMake --> XA
    CMake --> XU
    CMake --> XT
```

Sources: [CMakeLists.txt:1-31]()

## Project Architecture

XenonRecomp consists of three main components and a testing system:

```mermaid
graph TD
    subgraph "Components"
        XR["XenonRecomp<br/>Core Recompiler"]
        XA["XenonAnalyse<br/>Jump Table Analysis"]
        XU["XenonUtils<br/>Common Utilities"]
        XT["XenonTests<br/>Test Framework"]
    end
    
    subgraph "Dependencies"
        TOML["TOML++<br/>Configuration Parser"]
        PPC["PowerPC Disassembler"]
        AES["AES Decryption"]
        LZX["LZX Decompression"]
    end
    
    XU --> XR
    XU --> XA
    XU --> XT
    
    TOML --> XR
    PPC --> XR
    AES --> XU
    LZX --> XU
```

Sources: [CMakeLists.txt:1-31](), [README.md:1-261]()

### Directory Structure

- `/XenonRecomp/` - Core recompiler implementation
- `/XenonAnalyse/` - Jump table analysis tool
- `/XenonUtils/` - Common utilities for XEX processing
- `/XenonTests/` - Testing framework
- `/thirdparty/` - External dependencies

## Extending the Recompiler

### Adding Support for New PowerPC Instructions

The recompiler translates PowerPC instructions to equivalent C++ code. To add support for a new instruction:

1. Locate the PowerPC instruction handling code in [XenonRecomp/recompiler.cpp:526-2150]()
2. Add a new case for the instruction in the main switch statement
3. Implement the C++ equivalent using the register mapping helpers

Example structure for adding a new instruction:

```cpp
case PPC_INST_YOUR_NEW_INSTRUCTION:
    // Translate PowerPC instruction to C++ equivalent
    println("\t{}.operation({}.input1, {}.input2);", r(insn.operands[0]), r(insn.operands[1]), r(insn.operands[2]));
    
    // If instruction sets condition register flags, add that logic
    if (strchr(insn.opcode->name, '.'))
        println("\t{}.compare<type>({}.value, 0, {});", cr(0), r(insn.operands[0]), xer());
    break;
```

The recompiler provides several helper methods for common operations:

- `r(index)` - Access general purpose registers
- `f(index)` - Access floating-point registers
- `v(index)` - Access vector registers
- `cr(index)` - Access condition registers
- `ctr()` - Access the count register
- `xer()` - Access the XER register
- `println()` - Output code with formatting

Sources: [XenonRecomp/recompiler.cpp:526-2150]()

### Register Mapping System

The register mapping system translates PowerPC register accesses to C++ variables. Understanding this system is essential for adding new instructions.

```mermaid
flowchart LR
    subgraph "Register Mapping System"
        Insn["PowerPC<br/>Instruction"] --> RegMap["Register<br/>Mapper"]
        RegMap --> LocalVar["Local<br/>Variable"]
        RegMap --> CtxVar["Context<br/>Variable"]
        
        Config["TOML Config<br/>Optimization Settings"] --> RegMap
    end
    
    subgraph "Helper Methods"
        r["r(index)<br/>GPR Access"]
        f["f(index)<br/>FPR Access"]
        v["v(index)<br/>Vector Access"]
        cr["cr(index)<br/>CR Access"]
        ctr["ctr()<br/>CTR Access"]
        xer["xer()<br/>XER Access"]
    end
    
    RegMap --> r
    RegMap --> f
    RegMap --> v
    RegMap --> cr
    RegMap --> ctr
    RegMap --> xer
```

Sources: [XenonRecomp/recompiler.cpp:269-364]()

### Mid-Assembly Hooks

Mid-assembly hooks allow custom code to be injected during recompilation. To implement a new hook:

1. Add a hook definition to your TOML configuration file
2. Implement the hook function in your recompilation project
3. The recompiler will insert a call to your function at the specified address

The recompiler generates hook calls through the `printMidAsmHook()` method, which handles both conditional and unconditional hooks.

```mermaid
flowchart TD
    subgraph "Mid-Assembly Hook System"
        TOMLConfig["TOML Hook<br/>Configuration"] --> HookParser["Hook<br/>Parser"]
        HookParser --> HookMap["Hook<br/>Map"]
        Recompiler["Recompilation<br/>Process"] --> CheckHook{"Hook at<br/>Current Address?"}
        CheckHook -->|Yes| InsertHook["Insert Hook<br/>Function Call"]
        CheckHook -->|No| Continue["Continue<br/>Recompilation"]
        HookMap --> CheckHook
    end
    
    subgraph "Hook Types"
        Simple["Simple Hook<br/>Just Function Call"]
        Conditional["Conditional Hook<br/>Return/Jump Based on Result"]
        Return["Return Hook<br/>Return After Call"]
        Jump["Jump Hook<br/>Jump to Address After Call"]
    end
    
    InsertHook --> Simple
    InsertHook --> Conditional
    InsertHook --> Return
    InsertHook --> Jump
```

Sources: [XenonRecomp/recompiler.cpp:436-518](), [README.md:209-237]()

## Working with Jump Tables

Jump tables are a critical part of the recompilation process, as they allow switch statements to be correctly reconstructed. XenonAnalyse detects jump tables, and XenonRecomp uses this information to generate proper C++ switch statements.

### Jump Table Detection

XenonAnalyse looks for specific instruction patterns that indicate a jump table:

1. The `mtctr r0` instruction, typically followed by `bctr`
2. Instructions that compute the jump address from a table

To add support for new jump table patterns:

1. Analyze the assembly pattern in your target XEX file
2. Extend the jump table detection logic in XenonAnalyse
3. Generate a TOML configuration file with the detected tables

### Jump Table Recompilation

When XenonRecomp encounters a `bctr` instruction with an associated jump table, it generates a switch statement:

```mermaid
flowchart LR
    subgraph "Jump Table Recompilation"
        BCTR["BCTR<br/>Instruction"] --> Check{"Switch Table<br/>Available?"}
        Check -->|Yes| Switch["Generate<br/>Switch Statement"]
        Check -->|No| Indirect["Generate<br/>Indirect Call"]
        
        SwitchTable["TOML<br/>Switch Tables"] --> Check
    end
    
    subgraph "Switch Statement Generation"
        Labels["Extract<br/>Case Labels"]
        Cases["Generate<br/>Case Blocks"]
        Jumps["Insert<br/>Goto Statements"]
        Default["Add<br/>Default Case"]
    end
    
    Switch --> Labels
    Labels --> Cases
    Cases --> Jumps
    Cases --> Default
```

Sources: [XenonRecomp/recompiler.cpp:600-640](), [README.md:33-40]()

## Function Boundary Analysis

Function boundary analysis is essential for correctly separating code into functions. The recompiler uses several methods:

1. Parsing the `.pdata` segment for function information
2. Detecting branch link instructions for function calls
3. Static analysis of function endings
4. Manual function boundary definitions in the TOML configuration

To improve function boundary detection:

1. Analyze the `.pdata` segment structure in your target XEX
2. Identify patterns for function prologues and epilogues
3. Add custom function boundary definitions in the TOML file for problematic cases

```mermaid
flowchart TD
    subgraph "Function Boundary Detection"
        PData["Parse .pdata<br/>Segment"]
        BranchLink["Find Branch<br/>Link Instructions"]
        StaticAnalysis["Static<br/>Analysis"]
        Manual["Manual TOML<br/>Definitions"]
        
        PData --> Functions["Function<br/>List"]
        BranchLink --> Functions
        StaticAnalysis --> Functions
        Manual --> Functions
    end
    
    subgraph "Function Processing"
        Sort["Sort<br/>Functions"]
        Symbol["Create<br/>Symbols"]
        Output["Generate<br/>C++ Output"]
    end
    
    Functions --> Sort
    Sort --> Symbol
    Symbol --> Output
```

Sources: [XenonRecomp/recompiler.cpp:96-255](), [README.md:41-47]()

## Optimization Techniques

The recompiler supports several optimization techniques to improve the quality of the generated C++ code:

1. **Register Localization**: Converting PowerPC registers to local variables
2. **Link Register Skipping**: Avoiding unnecessary link register operations
3. **Condition Register Localization**: Converting condition registers to local variables
4. **Specialized Register Handling**: Special handling for non-volatile registers

To implement a new optimization:

1. Add a configuration option in the TOML parser
2. Modify the register mapping system to apply the optimization
3. Test the optimization with a small, controlled XEX file

```mermaid
flowchart LR
    subgraph "Optimization System"
        TOMLConfig["TOML<br/>Configuration"] --> OptParser["Optimization<br/>Parser"]
        OptParser --> OptFlags["Optimization<br/>Flags"]
        RegMapper["Register<br/>Mapper"] --> LocalVars["Local Variable<br/>Tracking"]
        OptFlags --> RegMapper
    end
    
    subgraph "Optimization Types"
        LRSkip["Link Register<br/>Skipping"]
        RegLocal["Register<br/>Localization"]
        CRLocal["Condition Register<br/>Localization"]
        NonVolatile["Non-Volatile<br/>Register Optimization"]
    end
    
    OptFlags --> LRSkip
    OptFlags --> RegLocal
    OptFlags --> CRLocal
    OptFlags --> NonVolatile
```

Sources: [XenonRecomp/recompiler.cpp:269-364](), [README.md:55-69]()

## Testing and Development Workflow

### Running Tests

XenonRecomp includes a testing framework that can verify the correctness of the recompilation process:

1. Build the Xenia PPC tests
2. Use XenonRecomp to recompile the tests
3. Run the tests through the XenonTests project

### Development Workflow

A typical development workflow:

1. Make changes to the codebase
2. Build the project
3. Test with a small XEX file
4. Run the XenonTests to verify correctness
5. Test with larger, more complex XEX files
6. Update documentation as needed

## Best Practices

### Working with Memory Access

The recompiler handles memory access carefully, ensuring proper endianness conversion for the big-endian Xbox 360. When implementing new instructions that access memory:

1. Use the `PPC_LOAD_*` and `PPC_STORE_*` macros for standard memory access
2. Explicitly handle endianness for special access patterns
3. Consider volatility for memory access to prevent unsafe compiler optimizations

### Vector Instruction Handling

Vector instructions require special attention due to endianness differences:

1. The recompiler reverses the entire 16-byte vector rather than individual elements
2. Instructions must account for this reversed order (e.g., using WZY instead of XYZ in dot products)
3. Use x86 intrinsics with appropriate shuffling for vector operations

### FPU vs. VMX State Management

The recompiler tracks the current floating-point state to handle denormal numbers correctly:

1. FPU expects denormalized numbers to remain unmodified
2. VMX instructions always flush denormals to zero
3. Use the `printSetFlushMode()` helper to manage state transitions

## Contributing Guidelines

1. Follow the established code style
2. Add tests for new functionality
3. Document changes thoroughly
4. Ensure backward compatibility with existing configurations
5. Test with various XEX files to ensure broad compatibility

## Conclusion

This developer guide provides the essential information needed to extend and modify the XenonRecomp system. By understanding the architecture and following the provided guidelines, you can effectively contribute to and build upon this PowerPC to C++ recompilation tool.