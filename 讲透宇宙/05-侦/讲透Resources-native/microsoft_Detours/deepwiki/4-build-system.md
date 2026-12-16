<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Detours · page 4 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/disas/Makefile](samples/disas/Makefile)
- [src/Makefile](src/Makefile)
- [system.mak](system.mak)
- [vc/Detours.sln](vc/Detours.sln)
- [vc/Detours.vcxproj](vc/Detours.vcxproj)

</details>



The Microsoft Detours build system provides a robust framework for compiling the Detours library and its sample applications across multiple processor architectures and configurations. This page documents the build system structure, configuration options, and build processes.

## Overview

The Detours build system is primarily makefile-based using Microsoft NMAKE, with additional Visual Studio project integration. It supports building for multiple target architectures (x86, x64, ARM, ARM64, ARM64EC) in both debug and release configurations.

Sources: [system.mak:1-147](), [src/Makefile:1-127]()

## Build System Architecture

The build system consists of hierarchically organized makefiles and supporting Visual Studio project files:

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        rootMake["Root Makefile"]
        vcProj["vc/Detours.vcxproj\n(Visual Studio Entry Point)"]
    end
    
    subgraph "Configuration Files"
        systemMak["system.mak\n(Processor/Environment Configuration)"]
        commonMak["samples/common.mak\n(Shared Sample Build Rules)"]
    end
    
    subgraph "Component Makefiles"
        srcMake["src/Makefile\n(Core Library Build)"]
        samplesMake["samples/Makefile\n(Samples Root)"]
        sampleMakes["Individual Sample Makefiles"]
    end
    
    rootMake --> systemMak
    rootMake --> srcMake
    rootMake --> samplesMake
    
    vcProj --> rootMake
    
    srcMake --> systemMak
    samplesMake --> systemMak
    samplesMake --> sampleMakes
    sampleMakes --> commonMak
    
    commonMak --> systemMak
```

The build system uses a two-tier configuration approach:
1. **Platform and environment configuration** in `system.mak`
2. **Component-specific build rules** in individual makefiles

Sources: [system.mak:1-147](), [src/Makefile:10-11](), [vc/Detours.vcxproj:148-267]()

## Build Configuration

### Target Processor Selection

The build system automatically detects and configures the appropriate target processor architecture based on environment variables:

```mermaid
flowchart TD
    start["Target Processor Selection"]
    
    check1{"DETOURS_TARGET_PROCESSOR\ndefined?"}
    check2{"VSCMD_ARG_TGT_ARCH\ndefined?"}
    check3{"PROCESSOR_ARCHITEW6432\ndefined?"}
    
    useVS["Use Visual Studio\nTarget Architecture"]
    useWOW64["Use X86\n(Running in WOW64)"]
    useProc["Use PROCESSOR_ARCHITECTURE"]
    
    normalize["Normalize to Uppercase"]
    
    mapWin32["Map WIN32 to X86"]
    mapAMD64["Map AMD64 to X64"]
    
    checkValid{"Is Valid\nProcessor?"}
    
    error["Error: Unknown\nProcessor"]
    
    finish["Processor Selected:\nX86, X64, IA64, ARM,\nARM64, or ARM64EC"]
    
    start --> check1
    check1 -->|Yes| normalize
    check1 -->|No| check2
    check2 -->|Yes| useVS --> normalize
    check2 -->|No| check3
    check3 -->|Yes| useWOW64 --> normalize
    check3 -->|No| useProc --> normalize
    
    normalize --> mapWin32 --> mapAMD64 --> checkValid
    
    checkValid -->|Yes| finish
    checkValid -->|No| error
```

The system supports the following target processors:
- X86 (32-bit)
- X64 (64-bit)
- IA64 (Itanium)
- ARM (32-bit)
- ARM64 (64-bit)
- ARM64EC (ARM64 Emulation Compatible)

Sources: [system.mak:10-105]()

### Build Directories Structure

The build system organizes output files into architecture and configuration-specific directories:

| Directory Pattern | Description |
|-------------------|-------------|
| `lib.{PROCESSOR}{CONFIG}` | Library output (.lib files) |
| `bin.{PROCESSOR}{CONFIG}` | Binary output (.exe, .dll files) |
| `obj.{PROCESSOR}{CONFIG}` | Object files (.obj) |
| `include` | Public header files |

For example, building for X64 in Debug configuration would produce:
- `lib.X64Debug/detours.lib`
- `bin.X64Debug/` (for sample applications)
- `obj.X64Debug/` (for intermediate files)

Sources: [system.mak:115-145]()

## Build Methods

### Building with NMAKE

The primary build method uses Microsoft NMAKE:

```
nmake [target]
```

Common targets include:
- `all` (default): Builds the library and headers
- `clean`: Removes build artifacts for the current processor
- `realclean`: Removes all build artifacts
- `test`: Builds and runs basic tests

To specify a target processor, set the `DETOURS_TARGET_PROCESSOR` environment variable:

```
set DETOURS_TARGET_PROCESSOR=X64
nmake
```

Sources: [src/Makefile:73-79](), [src/Makefile:83-89](), [src/Makefile:122-125]()

### Building with Visual Studio

The Visual Studio project file (`vc/Detours.sln`) provides an alternative build entry point:

1. Open `vc/Detours.sln` in Visual Studio
2. Select the desired configuration (DebugMDd or ReleaseMD) and platform
3. Build the solution

The Visual Studio project is configured as a makefile project type that invokes NMAKE with the appropriate target processor setting.

Sources: [vc/Detours.vcxproj:53-111](), [vc/Detours.vcxproj:148-267](), [vc/Detours.sln:1-48]()

## Build Process Flow

The build process follows these general steps:

```mermaid
flowchart TD
    start["nmake or Visual Studio Build"]
    
    config["1. Configure Build Environment\n- Target Processor\n- Debug/Release Mode\n- Output Directories"]
    
    dirs["2. Create Directory Structure\n- include\n- lib.{PROCESSOR}{CONFIG}\n- bin.{PROCESSOR}{CONFIG}\n- obj.{PROCESSOR}{CONFIG}"]
    
    compile["3. Compile Source Files\n- detours.cpp\n- modules.cpp\n- disasm.cpp\n- etc."]
    
    lib["4. Create Library\n- detours.lib"]
    
    headers["5. Copy Headers\n- detours.h\n- detver.h"]
    
    samples["6. Build Sample Applications\n(if requested)"]
    
    test["7. Run Tests\n(if requested)"]
    
    start --> config --> dirs --> compile --> lib --> headers
    headers --> samples --> test
```

Sources: [src/Makefile:73-79](), [src/Makefile:93-97](), [src/Makefile:102-109]()

## Compiler and Linker Configuration

The build system uses specific compiler and linker flags to ensure consistent behavior across builds:

| Category | Flags | Purpose |
|----------|-------|---------|
| **Compiler** | `/nologo /W4 /WX /we4777 /we4800 /Zi /MT /Gy /Gm- /Zl /Od` | Warning level 4, warnings as errors, debug info, static CRT |
| **Debug** | `/DDETOUR_DEBUG=1` | Enable debug features |
| **Release** | `/DDETOUR_DEBUG=0` | Disable debug features |
| **ARM64EC** | `/arm64EC` | Enable ARM64 Emulation Compatible build |
| **Linker** | `/lib /nologo` | Library creation flags |

Sources: [src/Makefile:18-39](), [src/Makefile:41-45]()

## Platform-Specific Considerations

The build system includes special handling for different processor architectures:

### Cross-Architecture Support

For certain processor combinations, the build system configures additional options to support cross-architecture execution:

```mermaid
flowchart TD
    start["Detect DETOURS_TARGET_PROCESSOR"]
    
    x64["X64"]
    ia64["IA64"]
    x86["X86"] 
    arm["ARM"]
    arm64["ARM64"]
    arm64ec["ARM64EC"]
    
    x64_opt["Set DETOURS_OPTION_PROCESSOR=X86\nSet DETOURS_OPTION_BITS=32"]
    ia64_opt["Set DETOURS_OPTION_PROCESSOR=X86\nSet DETOURS_OPTION_BITS=32"]
    x86_opt["Set DETOURS_OPTION_BITS=64"]
    
    start --> x64 --> x64_opt
    start --> ia64 --> ia64_opt
    start --> x86 --> x86_opt
    start --> arm
    start --> arm64
    start --> arm64ec
```

This enables scenarios like:
- 32-bit X86 code running on X64 processors
- 32-bit X86 code running on IA64 processors
- Potential 64-bit code on 32-bit X86 (preparation only)

Sources: [system.mak:72-105]()

## Sample Applications Build

Sample applications follow a common build pattern defined in `samples/common.mak`:

1. Include the common build settings
2. Define sample-specific libraries and flags
3. Specify the targets to build
4. Define rules for building each target

Each sample has its own makefile that can be built individually or as part of the full build.

Sources: [samples/disas/Makefile:1-76]()

## CI/CD Integration

The build system is designed to work with continuous integration pipelines, supporting automated builds across all supported architectures and configurations. Build options can be controlled through environment variables, making it easy to integrate with CI/CD systems.

Typical CI build matrix includes:
- All supported processors (X86, X64, ARM, ARM64, ARM64EC)
- Debug and Release configurations
- Test execution for validation

---

