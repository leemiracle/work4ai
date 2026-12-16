<!-- source: DeepWiki mcp.deepwiki.com · repo hedge-dev/XenonRecomp · page 3 Core Recompilation Engine · fetched 2026-11-16 -->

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

