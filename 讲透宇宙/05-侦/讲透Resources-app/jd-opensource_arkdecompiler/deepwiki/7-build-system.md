<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/arkdecompiler · page 7 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.gn](BUILD.gn)
- [build.sh](build.sh)
- [patches/arkcompiler_runtime_core_a94c360.patch](patches/arkcompiler_runtime_core_a94c360.patch)
- [patches/third_party_protobuf_0e4c27.patch](patches/third_party_protobuf_0e4c27.patch)

</details>



This document covers the build configuration and compilation process for the arkdecompiler project. The build system is based on GN (Generate Ninja) and produces both a shared library and the main decompiler executable.

For information about the development environment setup, see [Development Environment](#8). For details about running and testing the built executables, see [Testing and Examples](#9).

## Overview

The arkdecompiler project uses the GN (Generate Ninja) build system, which is consistent with the broader arkcompiler ecosystem. The build produces two primary artifacts:

| Target | Type | Purpose |
|--------|------|---------|
| `libarkdecompiler` | Shared Library (.so) | Core decompilation functionality |
| `xabc` | Executable | Command-line decompiler tool |

The build system integrates deeply with the arkcompiler runtime core infrastructure, requiring several upstream patches to function correctly.

## Build Targets Architecture

```mermaid
graph TB
    subgraph "Build Outputs"
        LIBARK["libarkdecompiler.so<br/>Shared Library"]
        XABC["xabc<br/>Executable"]
    end
    
    subgraph "Source Files"
        DECOMPILER["decompiler.cpp"]
        XABC_MAIN["xabc.cpp"]
        ASTGEN["astgen.cpp"]
        ARKTS["arkts.cpp"]
        AST["ast.cpp"]
        LEXENV["lexicalenv.cpp"]
        LCA["lca.cpp"]
    end
    
    subgraph "Dependencies"
        ARKDISASM["arkdisassembler"]
        ARKASM["libarkassembler"]
        ARKOPT["libarkbytecodeopt"]
        ARKCOMP["libarkcompiler"]
        ARKBASE["libarkbase"]
        ARKFILE["libarkfile"]
        ES2PANDA["es2panda_lib"]
    end
    
    DECOMPILER --> LIBARK
    
    XABC_MAIN --> XABC
    ASTGEN --> XABC
    ARKTS --> XABC
    AST --> XABC
    LEXENV --> XABC
    LCA --> XABC
    
    ARKDISASM --> LIBARK
    ARKASM --> LIBARK
    ARKOPT --> LIBARK
    ARKCOMP --> LIBARK
    ARKBASE --> LIBARK
    ARKFILE --> LIBARK
    
    ARKDISASM --> XABC
    ARKASM --> XABC
    ARKOPT --> XABC
    ARKCOMP --> XABC
    ARKBASE --> XABC
    ARKFILE --> XABC
    ES2PANDA --> XABC
```

Sources: [BUILD.gn:5-37](), [BUILD.gn:39-80]()

## Build Configuration Details

### Shared Library Target: `libarkdecompiler`

The shared library target provides the core decompilation API and is configured as follows:

```gn
ohos_shared_library("libarkdecompiler") {
  stack_protector_ret = false
  sources = ["decompiler.cpp"]
  output_extension = "so"
  relative_install_dir = "ark"
  part_name = "runtime_core"
  subsystem_name = "arkcompiler"
}
```

Key configuration aspects:
- **Stack Protection**: Disabled (`stack_protector_ret = false`)
- **Installation**: Placed in `ark/` subdirectory
- **Integration**: Part of arkcompiler subsystem

Sources: [BUILD.gn:5-37]()

### Executable Target: `xabc`

The main decompiler executable includes multiple source files and extensive configuration:

| Source File | Purpose |
|-------------|---------|
| `xabc.cpp` | Main entry point and orchestration |
| `astgen.cpp` | IR to AST transformation |
| `arkts.cpp` | ArkTS code generation |
| `ast.cpp` | AST manipulation utilities |
| `lexicalenv.cpp` | Lexical environment management |
| `lca.cpp` | Lowest Common Ancestor analysis |

The executable requires additional configurations for protobuf and es2panda integration:

Sources: [BUILD.gn:39-80]()

## Dependency Graph

```mermaid
graph TD
    subgraph "arkdecompiler"
        XABC_TARGET["xabc executable"]
        LIB_TARGET["libarkdecompiler.so"]
    end
    
    subgraph "arkcompiler/runtime_core Dependencies"
        DISASM["disassembler:arkdisassembler"]
        ASM["assembler:libarkassembler"]
        OPT["bytecode_optimizer:libarkbytecodeopt"]
        COMP["compiler:libarkcompiler"]
        BASE["libpandabase:libarkbase"]
        FILE["libpandafile:libarkfile"]
    end
    
    subgraph "arkcompiler/ets_frontend Dependencies"
        ES2PANDA["es2panda:es2panda_lib"]
        MERGE_ABC["merge_abc:panda_assembly_proto_public_config"]
        PROTO_CPP["merge_abc:proto_file_cpp_config"]
    end
    
    subgraph "Third Party Dependencies"
        PROTOBUF["third_party/protobuf:protobuf_config"]
        LIBC["sdk_libc_secshared_dep"]
    end
    
    XABC_TARGET --> DISASM
    XABC_TARGET --> ASM
    XABC_TARGET --> OPT
    XABC_TARGET --> COMP
    XABC_TARGET --> BASE
    XABC_TARGET --> FILE
    XABC_TARGET --> ES2PANDA
    XABC_TARGET --> LIBC
    
    LIB_TARGET --> DISASM
    LIB_TARGET --> ASM
    LIB_TARGET --> OPT
    LIB_TARGET --> COMP
    LIB_TARGET --> BASE
    LIB_TARGET --> FILE
    LIB_TARGET --> LIBC
    
    ES2PANDA --> MERGE_ABC
    ES2PANDA --> PROTO_CPP
    ES2PANDA --> PROTOBUF
```

Sources: [BUILD.gn:20-27](), [BUILD.gn:67-76]()

## Build Process

### Quick Build Script

The project includes a simple build script for Linux x64 development:

```bash
../prebuilts/build-tools/linux-x86/bin/gn gen out --args='target_os="linux" target_cpu="x64" is_debug=false'
ninja -C out -w dupbuild=warn xabc
```

This script:
1. **Generates** ninja build files using GN with Linux x64 release configuration
2. **Compiles** the `xabc` target using ninja with duplicate build warnings suppressed

Sources: [build.sh:1-3]()

### Build Configuration Flow

```mermaid
graph LR
    subgraph "Input Configuration"
        GNI_FILES["*.gni Config Files"]
        BUILD_ARGS["Build Arguments<br/>target_os, target_cpu, is_debug"]
    end
    
    subgraph "GN Generation Phase"
        GN_PARSER["GN Parser"]
        BUILD_GN["BUILD.gn<br/>Target Definitions"]
        NINJA_GEN["Ninja File Generation"]
    end
    
    subgraph "Ninja Build Phase"
        NINJA_BUILD["ninja -C out"]
        COMPILE["C++ Compilation"]
        LINK["Linking Phase"]
    end
    
    subgraph "Output Artifacts"
        XABC_OUT["out/xabc"]
        LIB_OUT["out/libarkdecompiler.so"]
    end
    
    GNI_FILES --> GN_PARSER
    BUILD_ARGS --> GN_PARSER
    BUILD_GN --> GN_PARSER
    GN_PARSER --> NINJA_GEN
    NINJA_GEN --> NINJA_BUILD
    NINJA_BUILD --> COMPILE
    COMPILE --> LINK
    LINK --> XABC_OUT
    LINK --> LIB_OUT
```

Sources: [BUILD.gn:1-3](), [build.sh:1-3]()

## Required Patches

The build system requires patches to upstream dependencies to function correctly:

### Runtime Core Patch

The arkcompiler runtime core requires modifications for:
- **Visibility Changes**: Making `ark_config` visible to all targets
- **Build Group Addition**: Adding `xabc` to the build groups
- **Disassembler Access**: Making disassembler internals public

Key changes:
```diff
config("ark_config") {
  visibility = [
+   "*",
    "./*",
    "//arkcompiler/ets_frontend/*",
  ]
```

Sources: [patches/arkcompiler_runtime_core_a94c360.patch:1-50]()

### Protobuf Patch

The third-party protobuf library requires build system compatibility fixes:
- **Build Import Changes**: Modifying GN import paths
- **Version Script Removal**: Disabling problematic version scripts
- **Dependency Adjustments**: Removing incompatible external dependencies

Sources: [patches/third_party_protobuf_0e4c27.patch:1-100]()

## Configuration Options

### Compiler Configuration

The build system includes several commented-out C++ configuration options:

| Option | Purpose | Status |
|--------|---------|--------|
| `-std=c++17` | C++17 standard compliance | Available but commented |
| `-frtti` | Runtime type information | Available but commented |
| `-fno-rtti` | Disable RTTI (removed) | Commented out |

These options can be uncommented and customized based on specific build requirements.

### Build Variants

The build system supports different configurations through GN arguments:

| Argument | Options | Purpose |
|----------|---------|---------|
| `target_os` | `"linux"`, `"ohos"` | Target operating system |
| `target_cpu` | `"x64"`, `"arm64"` | Target CPU architecture |
| `is_debug` | `true`, `false` | Debug vs. release build |

Sources: [BUILD.gn:9-10](), [BUILD.gn:40-42](), [build.sh:1]()

---

