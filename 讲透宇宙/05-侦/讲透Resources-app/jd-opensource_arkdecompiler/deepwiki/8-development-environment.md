<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/arkdecompiler · page 8 Development Environment · fetched 2026-11-16 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [genlogs.sh](genlogs.sh)
- [run.sh](run.sh)

</details>



This document describes the development environment setup for arkdecompiler, including Docker-based containerization, OpenHarmony build system integration, and development workflow. The arkdecompiler requires a complex toolchain setup due to its integration with the OpenHarmony ecosystem and dependency on Panda runtime components.

For information about the actual build configuration and dependencies, see [Build System](#7). For testing and validation workflows, see [Testing and Examples](#9).

## Development Environment Overview

The arkdecompiler development environment is designed around a Docker-based approach that integrates with the OpenHarmony build ecosystem. The system requires specific versions of OpenHarmony components and applies patches to core runtime libraries to enable the xabc decompilation target.

```mermaid
graph TB
    subgraph "Host Development Machine"
        DOCKER["Docker Engine"]
        HOSTFS["Host Filesystem<br/>arkdecompiler source"]
    end
    
    subgraph "Docker Container Environment"
        UBUNTU["Ubuntu 20.04 Base"]
        DEPS["Development Dependencies<br/>python3, gcc, nodejs, repo"]
        
        subgraph "OpenHarmony Source Tree"
            OH_ROOT["harmonyos/<br/>Root Directory"]
            RUNTIME_CORE["arkcompiler/runtime_core/<br/>Panda Runtime"]
            PROTOBUF["third_party/protobuf/<br/>Protocol Buffers"]
            PREBUILTS["prebuilts/<br/>Build Tools"]
        end
        
        subgraph "arkdecompiler Integration"
            ARKDECOMP_SRC["arkdecompiler/<br/>Source Code"]
            PATCHES["patches/<br/>Runtime Patches"]
        end
        
        subgraph "Build Outputs"
            NINJA_BUILD["ninja Build System"]
            XABC_TARGET["xabc Executable<br/>Main Decompiler"]
            LIBS["Shared Libraries<br/>runtime_core, zlib"]
        end
    end
    
    DOCKER --> UBUNTU
    HOSTFS --> ARKDECOMP_SRC
    
    UBUNTU --> DEPS
    DEPS --> OH_ROOT
    
    OH_ROOT --> RUNTIME_CORE
    OH_ROOT --> PROTOBUF  
    OH_ROOT --> PREBUILTS
    
    ARKDECOMP_SRC --> PATCHES
    PATCHES --> RUNTIME_CORE
    PATCHES --> PROTOBUF
    
    RUNTIME_CORE --> NINJA_BUILD
    PROTOBUF --> NINJA_BUILD
    NINJA_BUILD --> XABC_TARGET
    NINJA_BUILD --> LIBS
```

Sources: [docker/Dockerfile:1-56]()

## Docker Environment Setup

The development environment uses a pre-configured Docker container that establishes all necessary dependencies and build tools. The container setup process involves multiple stages of dependency installation, source synchronization, and patch application.

### Base System Configuration

The Docker environment starts with Ubuntu 20.04 and installs core development dependencies:

| Component | Purpose | Package Names |
|-----------|---------|---------------|
| Python Runtime | Build scripts, automation | `python3`, `python3-pip` |
| C++ Toolchain | Native compilation | `gcc-multilib`, `g++-multilib` |
| Build Tools | Project management | `ruby`, `git-lfs`, `nodejs` |
| System Libraries | Runtime dependencies | `zlib1g-dev`, `libc++1` |

The environment configuration sets up essential paths and locale settings through environment variables defined in [docker/Dockerfile:4-9]().

### Repository Management

The development environment uses the `repo` tool for managing the complex OpenHarmony source tree. The repo configuration targets the `OpenHarmony-5.1.0-Release` branch specifically, as noted in [docker/Dockerfile:31-32](), because the master branch has removed some required header files.

```mermaid
graph LR
    subgraph "Repository Initialization"
        REPO_INIT["repo init<br/>OpenHarmony-5.1.0-Release"]
        REPO_SYNC["repo sync<br/>-c -j8 parallel"]
        LFS_PULL["git lfs pull<br/>Large File Support"]
        PREBUILTS["prebuilts_download.sh<br/>Binary Dependencies"]
    end
    
    subgraph "Source Integration"
        ARKDECOMP_CLONE["git clone<br/>arkdecompiler"]
        PATCH_APPLY["git apply<br/>Runtime Patches"]
    end
    
    REPO_INIT --> REPO_SYNC
    REPO_SYNC --> LFS_PULL  
    LFS_PULL --> PREBUILTS
    PREBUILTS --> ARKDECOMP_CLONE
    ARKDECOMP_CLONE --> PATCH_APPLY
```

Sources: [docker/Dockerfile:32-50]()

## Build System Integration

The arkdecompiler integrates into the OpenHarmony build system through patches that add the `xabc` target to the standard build configuration. This integration requires modifications to core components.

### Required Patches

Two critical patches must be applied to enable arkdecompiler functionality:

1. **Runtime Core Patch** - Modifies `arkcompiler/runtime_core` to include xabc in build targets
2. **Protobuf Patch** - Updates `third_party/protobuf` for compatibility

The patch application process is handled automatically during Docker setup as shown in [docker/Dockerfile:45-50]().

### Build Process

The build process uses the `ninja` build system integrated with OpenHarmony's build infrastructure:

```mermaid
graph TD
    subgraph "Build Execution"
        BUILD_CMD["ninja -w dupbuild=warn xabc -C out"]
        BUILD_OUT["out/ Directory<br/>Build Outputs"]
    end
    
    subgraph "Runtime Dependencies"
        RUNTIME_LIB["out/arkcompiler/runtime_core/<br/>Runtime Libraries"]
        ZLIB["out/thirdparty/zlib/<br/>Compression Library"]
    end
    
    subgraph "Executable"
        XABC_BIN["out/arkcompiler/common/xabc<br/>Main Decompiler Binary"]
    end
    
    BUILD_CMD --> BUILD_OUT
    BUILD_OUT --> RUNTIME_LIB
    BUILD_OUT --> ZLIB
    BUILD_OUT --> XABC_BIN
```

Sources: [run.sh:5-6]()

## Development Workflow Scripts

The development environment includes several automation scripts that streamline the development and testing process.

### Main Execution Script

The `run.sh` script orchestrates the complete build and execution workflow:

1. **Log Generation** - Calls `genlogs.sh` to create debugging logs
2. **Build Execution** - Runs ninja build for xabc target  
3. **Runtime Setup** - Configures `LD_LIBRARY_PATH` for shared libraries
4. **Execution** - Runs the xabc decompiler
5. **Cleanup** - Removes temporary bytecode files

The library path configuration in [run.sh:6]() ensures that the xabc executable can locate the required runtime libraries at execution time.

### Log Generation Workflow

The `genlogs.sh` script creates detailed logging output for development and debugging purposes:

```mermaid
graph LR
    subgraph "Input Processing"
        DEMO_TS["demo.ts<br/>TypeScript Source"]
    end
    
    subgraph "Log Generation Steps"
        ES2ABC_ASM["es2abc --dump-assembly<br/>Assembly Output"]
        ES2ABC_AST["es2abc --dump-ast<br/>AST Output"] 
        ARK_DISASM["ark_disasm demo.abc<br/>Disassembly Output"]
    end
    
    subgraph "Log Outputs"
        PA_RAW["demo.pa.raw<br/>Raw Assembly"]
        AST_LOG["demo.ast<br/>AST Structure"]
        PA_FILE["demo.pa<br/>Processed Assembly"]
    end
    
    DEMO_TS --> ES2ABC_ASM
    DEMO_TS --> ES2ABC_AST
    DEMO_TS --> ARK_DISASM
    
    ES2ABC_ASM --> PA_RAW
    ES2ABC_AST --> AST_LOG
    ARK_DISASM --> PA_FILE
```

Sources: [genlogs.sh:1-5]()

### Cleanup and Maintenance

The development workflow includes automated cleanup through the `removebc.py` script, which removes temporary bytecode artifacts after processing. This cleanup step is integrated into the main execution flow as shown in [run.sh:7]().

## Environment Variables and Configuration

The Docker environment establishes several critical configuration settings:

| Variable | Value | Purpose |
|----------|-------|---------|
| `DEBIAN_FRONTEND` | `noninteractive` | Automated package installation |
| `LANG` | `C.UTF-8` | UTF-8 locale support |
| `ROOT_PATH` | `/root` | Base working directory |
| `DIRECTORY_NAME` | `harmonyos` | OpenHarmony source directory |
| `PATH` | Extended with build tools | Include prebuilt tools in execution path |

The path configuration in [docker/Dockerfile:9]() ensures that OpenHarmony prebuilt tools are available during the build process.

Sources: [docker/Dockerfile:4-9](), [run.sh:1-7](), [genlogs.sh:1-5]()

---

