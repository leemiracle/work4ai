<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64Recomp · page 5 Additional Tools · fetched 2026-11-16 -->

# Additional Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/main.cpp](src/main.cpp)

</details>



The N64Recomp ecosystem includes several specialized tools that complement the core recompilation engine. This page documents the purpose and functionality of these auxiliary tools, which extend the capabilities of the system beyond basic static recompilation.

For information about the core recompilation process, see [Core Recompilation Engine](#2).

## Overview of Additional Tools

The N64Recomp repository includes the following specialized tools:

- **RSPRecomp**: A dedicated recompiler for the Reality Signal Processor (RSP) microcode
- **RecompModTool**: A tool for creating N64 ROM modifications as distributable packages
- **OfflineModRecomp**: A tool for recompiling mod packages to C code
- **LiveRecomp**: A Just-In-Time (JIT) compiler for dynamic recompilation at runtime

These tools are designed to work independently yet integrate seamlessly with the core recompilation system.

### Tool Chain Architecture

```mermaid
flowchart TD
    subgraph "Input Sources"
        N64ROM["N64 ROM File"]
        ELF["ELF Binary"]
        RSPCode["RSP Microcode"]
        ModSource["Mod Source Code"]
    end

    subgraph "Core Tools"
        N64RecompCLI["N64RecompCLI
        (Main Recompiler)"]
        RSPRecomp["RSPRecomp
        (RSP Microcode Recompiler)"]
    end

    subgraph "Modding Tools"
        RecompModTool["RecompModTool
        (Mod Package Creator)"]
        OfflineModRecomp["OfflineModRecomp
        (Mod Recompiler)"]
    end

    subgraph "Runtime Tools"
        LiveRecomp["LiveRecomp
        (JIT Recompiler)"]
    end

    subgraph "Output Targets"
        CCode["C Source Code"]
        NRMFile[".nrm Mod Package"]
        RSPCCode["RSP C Source Code"]
        JITCode["JIT Native Code"]
    end

    N64ROM --> N64RecompCLI
    ELF --> N64RecompCLI
    ELF --> RecompModTool
    RSPCode --> RSPRecomp
    ModSource --> RecompModTool

    N64RecompCLI --> CCode
    RSPRecomp --> RSPCCode
    RecompModTool --> NRMFile
    NRMFile --> OfflineModRecomp
    OfflineModRecomp --> CCode
    CCode --> LiveRecomp
    LiveRecomp --> JITCode
```

Sources: [CMakeLists.txt:132-195]()

## RSP Recompiler (RSPRecomp)

The RSP Recompiler is a specialized tool designed to translate N64's Reality Signal Processor microcode into C code. The RSP is a vector processing unit within the N64 that handles audio processing, certain graphics tasks, and other specialized computations.

### Purpose and Functionality

RSPRecomp parses RSP microcode instructions and generates equivalent C code that can run on modern hardware. This allows for accurate emulation of the RSP's functionality without requiring a cycle-accurate emulation of the hardware itself.

### Implementation Details

The RSP recompiler is implemented as a standalone executable that uses the rabbitizer library for RSP instruction decoding, along with fmt and tomlplusplus for configuration and output formatting.

```mermaid
flowchart LR
    RSPMicrocode["RSP Microcode
    (Binary)"] --> RSPRecomp["RSPRecomp"]
    
    subgraph "RSPRecomp Internal Process"
        Parse["Parse RSP Instructions"]
        Analyze["Analyze Control Flow"]
        Generate["Generate C Code"]
    end
    
    RSPRecomp --> Parse
    Parse --> Analyze
    Analyze --> Generate
    
    Generate --> COutput["RSP C Implementation"]
    
    COutput --> Compile["C Compiler"]
    Compile --> Executable["Executable with
    RSP Functionality"]
```

Sources: [CMakeLists.txt:131-139]()

## Modding Tools

N64Recomp includes a set of tools designed specifically for creating and processing game modifications. These tools allow developers to create redistributable mod packages that can be applied to ROMs.

### RecompModTool

RecompModTool is responsible for creating mod packages in the `.nrm` format (N64Recomp Mod). It processes an ELF file containing the modified code and generates a mod package that can be distributed and applied to the target ROM.

#### Key Features

- Extracts modified functions and data from an ELF file
- Creates a binary symbol file that maps functions to their locations
- Packages the modifications in a portable format

```mermaid
flowchart LR
    ModSource["Mod Source Code"] --> Compile["Compile to ELF"]
    Compile --> ELF["ELF Binary"]
    
    ELF --> RecompModTool["RecompModTool"]
    
    subgraph "RecompModTool Process"
        ExtractSections["Extract Sections"]
        ProcessSymbols["Process Symbols"]
        PackageMod["Package Mod"]
    end
    
    RecompModTool --> ExtractSections
    ExtractSections --> ProcessSymbols
    ProcessSymbols --> PackageMod
    
    PackageMod --> NRMFile[".nrm Mod Package"]
```

Sources: [CMakeLists.txt:142-155](), [src/mod_symbols.cpp]()

### OfflineModRecomp

OfflineModRecomp takes a `.nrm` mod package and recompiles it to C code. This allows the mod to be statically integrated into a build, providing better performance than dynamic runtime patching.

#### Key Features

- Parses mod packages
- Recompiles modified functions to C code
- Integrates with the main recompilation engine

```mermaid
flowchart LR
    NRMFile[".nrm Mod Package"] --> OfflineModRecomp["OfflineModRecomp"]
    
    subgraph "OfflineModRecomp Process"
        ExtractMod["Extract Mod Content"]
        ProcessFunctions["Process Functions"]
        GenerateCode["Generate C Code"]
    end
    
    OfflineModRecomp --> ExtractMod
    ExtractMod --> ProcessFunctions
    ProcessFunctions --> GenerateCode
    
    GenerateCode --> CCode["C Source Code"]
    CCode --> Compile["C Compiler"]
    Compile --> ModLib["Compiled Mod Library"]
```

Sources: [CMakeLists.txt:157-166]()

## Live Recompiler (LiveRecomp)

LiveRecomp is a dynamic recompilation tool that uses Just-In-Time (JIT) compilation to translate N64 code directly to native machine code at runtime. It provides a higher-performance alternative to the static C code generation approach.

### Implementation

LiveRecomp uses the SLJIT (Simple Lightweight JIT) library to generate native code for the host platform. It extends the core recompilation process with a specialized generator that targets machine code rather than C code.

```mermaid
classDiagram
    class Generator {
        <<interface>>
        +process_binary_op()
        +process_unary_op()
        +process_store_op()
        +emit_function_start()
        +emit_function_end()
        +emit_goto()
    }
    
    class CGenerator {
        +emit_function_start()
        +emit_function_end()
        +emit_goto()
    }
    
    class LiveGenerator {
        -sljit_compiler* compiler
        +LiveGeneratorOutput finish()
    }
    
    Generator <|-- CGenerator
    Generator <|-- LiveGenerator
    
    class N64RecompEngine {
        +recompile_function()
    }
    
    N64RecompEngine --> Generator : uses
```

### JIT Compilation Process

```mermaid
flowchart TD
    N64Code["N64 MIPS Code"] --> Parser["Instruction Parser"]
    Parser --> Analysis["Instruction Analysis"]
    
    Analysis --> LiveGenerator["LiveGenerator"]
    
    subgraph "SLJIT Process"
        CompilerInit["Initialize SLJIT Compiler"]
        EmitCode["Emit Machine Code Instructions"]
        Optimize["Apply Optimizations"]
        Finalize["Finalize Code"]
    end
    
    LiveGenerator --> CompilerInit
    CompilerInit --> EmitCode
    EmitCode --> Optimize
    Optimize --> Finalize
    
    Finalize --> NativeCode["Executable Native Code"]
    NativeCode --> Execute["Direct Execution"]
```

Sources: [CMakeLists.txt:169-181](), [LiveRecomp/live_generator.cpp]()

## Integration and Workflows

These additional tools integrate with each other and the core N64Recomp system to enable various workflows for different use cases.

### Typical Workflows

| Workflow | Tools Used | Purpose |
| --- | --- | --- |
| ROM Recompilation | N64RecompCLI | Convert N64 ROM to C code for static compilation |
| RSP Translation | RSPRecomp | Translate RSP microcode to C for integration with emulators |
| Mod Creation | RecompModTool | Create distributable mod packages from source code |
| Mod Integration | OfflineModRecomp | Convert mods to C code for static integration |
| Dynamic Execution | LiveRecomp | Directly execute N64 code with JIT compilation |

### Complete Toolchain Flow

```mermaid
flowchart TD
    subgraph "Source Inputs"
        ROM["N64 ROM"]
        RSPCode["RSP Microcode"]
        ModCode["Mod Source Code"]
    end
    
    subgraph "Primary Tools"
        N64RecompCLI["N64RecompCLI"]
        RSPRecomp["RSPRecomp"]
        RecompModTool["RecompModTool"]
    end
    
    subgraph "Secondary Processing"
        LiveRecomp["LiveRecomp (JIT)"]
        OfflineModRecomp["OfflineModRecomp"]
    end
    
    subgraph "Build System"
        CCompiler["C Compiler"]
    end
    
    subgraph "Runtime"
        Executable["Executable Application"]
    end
    
    ROM --> N64RecompCLI
    RSPCode --> RSPRecomp
    ModCode --> RecompModTool
    
    N64RecompCLI --> CCode["Game C Code"]
    RSPRecomp --> RSPCCode["RSP C Code"]
    RecompModTool --> NRMFile[".nrm Mod Package"]
    
    CCode --> LiveRecomp
    CCode --> CCompiler
    RSPCCode --> CCompiler
    
    NRMFile --> OfflineModRecomp
    OfflineModRecomp --> ModCCode["Mod C Code"]
    ModCCode --> CCompiler
    
    LiveRecomp --> JITCode["JIT Native Code"]
    JITCode --> Executable
    
    CCompiler --> Executable
```

Sources: [src/main.cpp:269-1069](), [CMakeLists.txt:1-196]()

## Summary

The additional tools in the N64Recomp ecosystem extend the core recompilation capabilities in several important ways:

- **RSPRecomp** enables translation of specialized RSP microcode
- **RecompModTool** and **OfflineModRecomp** provide a complete modding pipeline
- **LiveRecomp** offers high-performance JIT execution

Each tool is designed with a specific purpose in mind but works as part of an integrated toolchain. This modular approach allows developers to use the appropriate tools for their specific needs while maintaining compatibility across the ecosystem.

---

