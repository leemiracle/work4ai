# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides an introduction to frida-il2cpp-bridge, a comprehensive Frida module designed for runtime interaction with IL2CPP applications. It covers the project's core purpose, system architecture, and key components that enable dumping, tracing, and manipulation of Unity IL2CPP applications without requiring access to the `global-metadata.dat` file.

For detailed API documentation, see [API Reference](#5). For installation instructions, see [Installation & Setup](#2). For usage examples, see [Examples & Usage Patterns](#6).

## Project Purpose and Scope

frida-il2cpp-bridge is a dual-interface system consisting of a TypeScript/JavaScript Frida module and a Python command-line interface. The project enables runtime analysis and manipulation of Unity IL2CPP applications across multiple platforms and Unity versions.

**Core Capabilities:**
- **Dumping**: Extract IL2CPP metadata and generate C# code representations
- **Tracing**: Intercept and monitor method calls at runtime  
- **Hijacking**: Replace or modify method implementations dynamically
- **Cross-platform**: Support for Android, Linux, Windows, iOS, and macOS
- **Version compatibility**: Unity 5.3.0 through 6000.1.x

Sources: [package.json:4-13](), [README.md:6](), [README.md:12-15](), [README.md:21](), [README.md:25-26]()

## System Architecture Overview

The following diagram illustrates the high-level architecture and relationships between the major system components:

**System Architecture and Component Relationships**

```mermaid
graph TB
    subgraph "frida-il2cpp-bridge Core"
        TS_LIB["lib/ TypeScript Sources"]
        DIST_JS["dist/index.js Main Module"]
        DIST_DTS["dist/index.d.ts Type Definitions"]
    end
    
    subgraph "Python CLI Interface"
        CLI_MAIN["cli/main.py Entry Point"]
        CLI_SRC["cli/src/ Application Framework"]
    end
    
    subgraph "Build & Test System"
        UNITY_VERSIONS["unity/*/Makefile Version-specific builds"]
        COMMON_MK["unity/common.mk Shared build logic"]
        TEST_CS["test/GameAssembly.cs Test C# source"]
        BUILD_SO["build/*/GameAssembly.so Compiled IL2CPP libraries"]
    end
    
    subgraph "Test Infrastructure"
        TEST_AGENT["test/agent/ Frida test scripts"]
        TEST_MAIN["test/main.py Test orchestrator"]
        TEST_HOST["build/host Native test harness"]
    end
    
    subgraph "Runtime Environment"
        FRIDA_RUNTIME["Frida Runtime"]
        TARGET_APP["Unity IL2CPP Application"]
    end
    
    %% Build relationships
    TS_LIB --> DIST_JS
    TS_LIB --> DIST_DTS
    TEST_CS --> UNITY_VERSIONS
    UNITY_VERSIONS --> BUILD_SO
    COMMON_MK --> UNITY_VERSIONS
    
    %% Usage relationships
    CLI_MAIN --> DIST_JS
    CLI_SRC --> CLI_MAIN
    TEST_AGENT --> DIST_JS
    TEST_MAIN --> TEST_AGENT
    TEST_MAIN --> BUILD_SO
    
    %% Runtime relationships
    DIST_JS --> FRIDA_RUNTIME
    CLI_MAIN --> FRIDA_RUNTIME
    FRIDA_RUNTIME --> TARGET_APP
```

Sources: [package.json:20-24](), [package.json:34](), [README.md:28-40]()

## Core Components

### TypeScript/JavaScript Module

The primary module is built from TypeScript sources in `lib/` and compiled to `dist/index.js`. This module provides the core IL2CPP bridge functionality that integrates with Frida's runtime environment.

**Key Module Exports:**
| Component | Purpose |
|-----------|---------|
| `Il2Cpp.initialize()` | Runtime detection and IL2CPP setup |
| `Il2Cpp.domain` | Application domain access |
| `Il2Cpp.assemblies` | Loaded assembly enumeration |
| `Il2Cpp.classes` | Type definition access |
| `Il2Cpp.objects` | Runtime instance manipulation |

Sources: [package.json:20-24]()

### Python CLI Wrapper

The CLI provides a user-friendly interface to the core functionality, particularly for dumping operations. It wraps Frida execution and adds IL2CPP-specific command processing.

**CLI Features:**
- Application dumping with configurable C# output formats
- Multiple output styles: `none`, `stdout`, `flat`, `tree`
- Namespace and class organization options
- Constructor and type keyword handling

Sources: [package.json:34](), [README.md:30-71]()

### Multi-Version Test System

The project includes comprehensive testing across Unity versions using automatically downloaded Unity editors and IL2CPP toolchains.

**Test Components:**
- Version-specific Makefiles for Unity 5.3.5f1 through 6000.1.0f1
- Automated Unity editor download and extraction
- IL2CPP compilation pipeline (C# → C++ → native library)
- Frida-based test execution framework

Sources: [README.md:90-127]()

## Runtime Interaction Model

The following diagram shows how frida-il2cpp-bridge interacts with IL2CPP applications at runtime:

**Runtime IL2CPP Bridge Architecture**

```mermaid
graph TB
    subgraph "Frida Environment"
        FRIDA_CORE["Frida Core Dynamic instrumentation"]
        FRIDA_SCRIPT["Frida Script JavaScript execution context"]
    end
    
    subgraph "frida-il2cpp-bridge Module"
        IL2CPP_INIT["Il2Cpp.initialize() Runtime detection & setup"]
        IL2CPP_MODULE["Il2Cpp.module Native library interface"]
        IL2CPP_EXPORTS["Il2Cpp.exports Native function bindings"]
        
        subgraph "High-level API"
            IL2CPP_DOMAIN["Il2Cpp.domain Application domain"]
            IL2CPP_ASSEMBLY["Il2Cpp.assemblies Loaded assemblies"]
            IL2CPP_CLASSES["Il2Cpp.classes Type definitions"]
            IL2CPP_OBJECTS["Il2Cpp.objects Runtime instances"]
        end
        
        subgraph "Utilities"
            IL2CPP_STRING["Il2Cpp.string String manipulation"]
            IL2CPP_ARRAY["Il2Cpp.array Array operations"]
        end
    end
    
    subgraph "Target IL2CPP Application"
        GAME_ASSEMBLY["GameAssembly.dll/.so Compiled game code"]
        IL2CPP_RUNTIME["IL2CPP Runtime Metadata & GC"]
        UNITY_ENGINE["Unity Engine Runtime"]
    end
    
    subgraph "User Interface"
        CLI_APP["CLI Application frida-il2cpp-bridge dump"]
        CUSTOM_SCRIPT["Custom Frida Scripts Il2Cpp.perform(() => {...})"]
    end
    
    %% Module initialization flow
    FRIDA_CORE --> FRIDA_SCRIPT
    FRIDA_SCRIPT --> IL2CPP_INIT
    IL2CPP_INIT --> IL2CPP_MODULE
    IL2CPP_MODULE --> IL2CPP_EXPORTS
    
    %% High-level API access
    IL2CPP_EXPORTS --> IL2CPP_DOMAIN
    IL2CPP_EXPORTS --> IL2CPP_ASSEMBLY
    IL2CPP_EXPORTS --> IL2CPP_CLASSES
    IL2CPP_EXPORTS --> IL2CPP_OBJECTS
    IL2CPP_EXPORTS --> IL2CPP_STRING
    IL2CPP_EXPORTS --> IL2CPP_ARRAY
    
    %% Target application interaction
    IL2CPP_MODULE --> GAME_ASSEMBLY
    IL2CPP_RUNTIME --> GAME_ASSEMBLY
    UNITY_ENGINE --> IL2CPP_RUNTIME
    
    %% User interfaces
    CLI_APP --> FRIDA_SCRIPT
    CUSTOM_SCRIPT --> FRIDA_SCRIPT
    
    %% Runtime injection
    FRIDA_CORE -.-> UNITY_ENGINE
```

Sources: [README.md:12-15](), [package.json:4-5]()

## Development Workflow

The project uses a comprehensive build and test system supporting multiple Unity versions:

**Build and Test Pipeline**

```mermaid
graph TD
    subgraph "Development Commands"
        MAKE_TEST["make test"]
        MAKE_ASSEMBLIES["make assemblies"]
        NPM_SCRIPTS["npm scripts prepare, watch"]
    end
    
    subgraph "Core Module Build"
        TS_SOURCES["TypeScript Sources lib/, src/"]
        TSPC_COMPILER["tspc compiler with transformers"]
        DIST_OUTPUT["dist/ JS + declarations"]
    end
    
    subgraph "Unity IL2CPP Build"
        UNITY_DOWNLOAD["Unity Editor Download Automated via Makefile"]
        CS_SOURCE["test/GameAssembly.cs C# test code"]
        IL2CPP_COMPILE["IL2CPP Compilation C# → C++ → .so"]
        ASSEMBLY_OUTPUT["build/*/GameAssembly.so Version-specific targets"]
    end
    
    subgraph "Test Execution"
        TEST_AGENT_BUILD["test/agent/dist Compiled test agent"]
        HOST_BUILD["build/host Native test harness"]
        FRIDA_SESSION["Frida Session Agent injection"]
        TEST_RESULTS["Test Results Pass/Fail reporting"]
    end
    
    %% Build flow
    MAKE_TEST --> TS_SOURCES
    MAKE_TEST --> UNITY_DOWNLOAD
    MAKE_ASSEMBLIES --> UNITY_DOWNLOAD
    NPM_SCRIPTS --> TS_SOURCES
    
    TS_SOURCES --> TSPC_COMPILER
    TSPC_COMPILER --> DIST_OUTPUT
    
    UNITY_DOWNLOAD --> CS_SOURCE
    CS_SOURCE --> IL2CPP_COMPILE
    IL2CPP_COMPILE --> ASSEMBLY_OUTPUT
    
    %% Test execution
    DIST_OUTPUT --> TEST_AGENT_BUILD
    TEST_AGENT_BUILD --> FRIDA_SESSION
    HOST_BUILD --> FRIDA_SESSION
    ASSEMBLY_OUTPUT --> FRIDA_SESSION
    FRIDA_SESSION --> TEST_RESULTS
```

Sources: [package.json:28-31](), [README.md:100-127]()

## Platform and Version Support

frida-il2cpp-bridge provides extensive compatibility across Unity versions and platforms:

| Category | Support Details |
|----------|-----------------|
| **Unity Versions** | 5.3.0 - 6000.1.x (comprehensive testing from 5.3.5f1 to 6000.1.0f1) |
| **Platforms** | Android, Linux, Windows, iOS, macOS |
| **Testing Coverage** | Android and Linux (primary), other platforms supported but not extensively tested |
| **IL2CPP Toolchain** | Automatic Unity editor download and IL2CPP compilation |

The testing infrastructure automatically downloads Unity editors and builds IL2CPP assemblies for each supported version, ensuring compatibility across the supported range.

Sources: [README.md:19-26](), [README.md:100-113]()

---

# Page: Features & Capabilities

# Features & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document outlines the core features and capabilities of frida-il2cpp-bridge, covering both the JavaScript/TypeScript module interface and the Python CLI wrapper. It describes the runtime manipulation, introspection, and dumping capabilities available for IL2CPP applications.

For detailed API documentation of specific classes and methods, see [API Reference](#5). For practical usage examples, see [Examples & Usage Patterns](#6).

## Dual Interface Architecture

frida-il2cpp-bridge provides two distinct interfaces for different use cases: a JavaScript/TypeScript module for programmatic Frida scripting and a Python CLI wrapper for command-line operations.

### Core JavaScript/TypeScript Module Features

```mermaid
graph TB
    subgraph "frida-il2cpp-bridge Module"
        INIT["Il2Cpp.initialize()"]
        PERFORM["Il2Cpp.perform()"]
        
        subgraph "Runtime Introspection"
            DOMAIN["Il2Cpp.domain"]
            ASSEMBLIES["Il2Cpp.assemblies"]
            CLASSES["Il2Cpp.classes"]
        end
        
        subgraph "Object Manipulation"
            OBJECTS["Il2Cpp.objects"]
            BOXED["Il2Cpp.boxed"]
            STRING["Il2Cpp.string"]
            ARRAY["Il2Cpp.array"]
        end
        
        subgraph "Low-Level Access"
            MODULE["Il2Cpp.module"]
            EXPORTS["Il2Cpp.exports"]
            THREAD["Il2Cpp.Thread"]
        end
    end
    
    subgraph "Target Application"
        UNITY_APP["Unity IL2CPP Process"]
        GAME_ASSEMBLY["GameAssembly.dll/.so"]
        METADATA["Runtime Metadata"]
    end
    
    INIT --> MODULE
    INIT --> EXPORTS
    PERFORM --> DOMAIN
    PERFORM --> ASSEMBLIES
    PERFORM --> CLASSES
    
    MODULE --> GAME_ASSEMBLY
    EXPORTS --> METADATA
    DOMAIN --> UNITY_APP
```

**JavaScript Module Capabilities:**

| Feature Category | Capabilities | Primary Classes |
|------------------|-------------|----------------|
| **Runtime Detection** | Automatic IL2CPP module discovery and initialization | `Il2Cpp.initialize()`, `Il2Cpp.module` |
| **Assembly Introspection** | Enumerate and inspect loaded assemblies without global-metadata.dat | `Il2Cpp.domain`, `Il2Cpp.assemblies` |
| **Type System Access** | Full access to classes, methods, fields, and properties | `Il2Cpp.Class`, `Il2Cpp.Method`, `Il2Cpp.Field` |
| **Object Manipulation** | Create, modify, and inspect runtime objects | `Il2Cpp.Object`, `Il2Cpp.boxed` |
| **Method Interception** | Hook, trace, and replace method implementations | `Il2Cpp.Method.implementation`, `Il2Cpp.perform()` |
| **Memory Management** | Direct access to IL2CPP runtime structures | `Il2Cpp.exports`, native struct abstractions |

Sources: [package.json:4](), [README.md:12-15]()

### Python CLI Wrapper Features

```mermaid
graph TB
    subgraph "CLI Interface"
        CLI_MAIN["cli/main.py"]
        CLI_SRC["cli/src/"]
        
        subgraph "Dump Command"
            DUMP_CMD["dump subcommand"]
            CS_OUTPUT["--cs-output options"]
            FORMAT_OPTS["formatting options"]
        end
    end
    
    subgraph "Frida Integration"
        FRIDA_SCRIPT["Frida Script Context"]
        JS_MODULE["frida-il2cpp-bridge JS"]
    end
    
    subgraph "Output Generation"
        CS_FILES["C# Source Files"]
        DIR_STRUCTURE["Assembly Directory Structure"]
        METADATA_DUMP["Runtime Metadata Extraction"]
    end
    
    CLI_MAIN --> DUMP_CMD
    DUMP_CMD --> CS_OUTPUT
    DUMP_CMD --> FORMAT_OPTS
    
    CLI_MAIN --> FRIDA_SCRIPT
    FRIDA_SCRIPT --> JS_MODULE
    JS_MODULE --> METADATA_DUMP
    METADATA_DUMP --> CS_FILES
    METADATA_DUMP --> DIR_STRUCTURE
```

**CLI Capabilities:**

| Command | Function | Key Options |
|---------|----------|-------------|
| `dump` | Extract complete IL2CPP application structure to C# source code | `--cs-output {none,stdout,flat,tree}` |
| `--out-dir` | Specify output directory for dumps | Directory structure organization |
| `--no-namespaces` | Flatten namespace structure | Namespace handling control |
| `--flatten-nested-classes` | Control nested class output format | Class hierarchy formatting |
| `--enums-as-structs` | Enum representation options | Type representation control |
| `--actual-constructor-names` | Constructor naming control (`.ctor`, `.cctor`) | Method naming precision |

Sources: [package.json:33-34](), [README.md:30-71]()

## Runtime Manipulation Capabilities

### Method Interception and Replacement

frida-il2cpp-bridge provides comprehensive method interception capabilities without requiring original source code or global-metadata.dat files.

```mermaid
graph LR
    subgraph "Method Interception Flow"
        TARGET_METHOD["Il2Cpp.Method instance"]
        ORIGINAL_IMPL["method.implementation"]
        REPLACEMENT["custom NativeFunction"]
        INTERCEPTOR["method.intercept()"]
    end
    
    subgraph "Interception Types"
        TRACE["Trace calls"]
        MODIFY_ARGS["Modify arguments"]
        REPLACE_IMPL["Replace implementation"]
        BLOCK_CALLS["Block execution"]
    end
    
    TARGET_METHOD --> ORIGINAL_IMPL
    TARGET_METHOD --> INTERCEPTOR
    INTERCEPTOR --> TRACE
    INTERCEPTOR --> MODIFY_ARGS
    ORIGINAL_IMPL --> REPLACEMENT
    REPLACEMENT --> REPLACE_IMPL
    REPLACEMENT --> BLOCK_CALLS
```

**Interception Features:**
- **Tracing**: Monitor method calls with argument and return value logging
- **Argument Modification**: Modify method parameters before execution
- **Return Value Manipulation**: Alter return values after method execution
- **Implementation Replacement**: Replace entire method implementations with custom logic
- **Conditional Execution**: Block or redirect method calls based on runtime conditions

Sources: [README.md:13-14]()

### Object and Memory Manipulation

```mermaid
graph TB
    subgraph "Object System"
        IL2CPP_OBJECT["Il2Cpp.Object"]
        VALUE_TYPES["Il2Cpp.boxed"]
        STRINGS["Il2Cpp.string"]
        ARRAYS["Il2Cpp.array"]
    end
    
    subgraph "Memory Access"
        NATIVE_STRUCTS["NativeStruct abstractions"]
        DIRECT_MEMORY["Direct memory manipulation"]
        GC_INTEGRATION["Garbage collector integration"]
    end
    
    subgraph "Runtime Features"
        TYPE_INFLATION["Generic type inflation"]
        REFLECTION["Runtime reflection"]
        THREAD_SAFETY["Multi-threading support"]
    end
    
    IL2CPP_OBJECT --> VALUE_TYPES
    IL2CPP_OBJECT --> STRINGS
    IL2CPP_OBJECT --> ARRAYS
    
    NATIVE_STRUCTS --> DIRECT_MEMORY
    DIRECT_MEMORY --> GC_INTEGRATION
    
    TYPE_INFLATION --> REFLECTION
    REFLECTION --> THREAD_SAFETY
```

**Object Manipulation Features:**
- **Value Type Boxing**: Automatic boxing/unboxing for primitive types via `Il2Cpp.boxed`
- **String Operations**: Native C# string creation and manipulation through `Il2Cpp.string`
- **Array Handling**: Multi-dimensional array support with `Il2Cpp.array`
- **Generic Type Support**: Runtime generic type inflation and instantiation
- **Memory Safety**: Garbage collector-aware object manipulation

Sources: [README.md:14-15]()

## Cross-Platform and Unity Version Support

### Platform Compatibility Matrix

| Platform | Support Level | Notes |
|----------|---------------|-------|
| **Android** | Full Support | Primary testing platform |
| **Linux** | Full Support | Primary testing platform |  
| **Windows** | Supported | Limited testing |
| **iOS** | Supported | Limited testing |
| **macOS** | Supported | Limited testing |

### Unity Version Coverage

frida-il2cpp-bridge supports an extensive range of Unity versions through automated testing:

```mermaid
graph TB
    subgraph "Unity Version Support"
        RANGE["Unity 5.3.0 - 6000.1.x"]
        
        subgraph "Tested Versions"
            LEGACY["5.3.5f1"]
            STABLE["2019.x - 2023.x"]
            LATEST["6000.1.0f1"]
        end
        
        subgraph "IL2CPP Variations"
            OLD_RUNTIME["Legacy IL2CPP runtime"]
            MODERN_RUNTIME["Modern IL2CPP runtime"]
            METADATA_FORMATS["Multiple metadata formats"]
        end
    end
    
    RANGE --> LEGACY
    RANGE --> STABLE  
    RANGE --> LATEST
    
    LEGACY --> OLD_RUNTIME
    STABLE --> MODERN_RUNTIME
    LATEST --> METADATA_FORMATS
```

**Version Support Features:**
- **Automatic Runtime Detection**: Detects IL2CPP version and adapts API calls accordingly
- **Metadata Format Handling**: Supports different global-metadata.dat formats across Unity versions
- **Backward Compatibility**: Maintains support for legacy Unity 5.x IL2CPP implementations
- **Forward Compatibility**: Designed to handle new Unity releases with minimal changes

Sources: [README.md:19-26]()

## Metadata-Free Operation

A key differentiator of frida-il2cpp-bridge is its ability to operate without the `global-metadata.dat` file, which is typically required for IL2CPP reverse engineering.

```mermaid
graph LR
    subgraph "Traditional Approach"
        GLOBAL_METADATA["global-metadata.dat"]
        EXTERNAL_TOOLS["External IL2CPP tools"]
        STATIC_ANALYSIS["Static analysis only"]
    end
    
    subgraph "frida-il2cpp-bridge Approach"
        RUNTIME_EXTRACTION["Runtime metadata extraction"]
        LIVE_INTROSPECTION["Live application introspection"]
        DYNAMIC_ANALYSIS["Dynamic analysis capabilities"]
    end
    
    subgraph "Benefits"
        NO_FILE_REQUIRED["No external files needed"]
        RUNTIME_STATE["Access to runtime state"]
        LIVE_MODIFICATION["Live modification capabilities"]
    end
    
    GLOBAL_METADATA --> EXTERNAL_TOOLS
    EXTERNAL_TOOLS --> STATIC_ANALYSIS
    
    RUNTIME_EXTRACTION --> LIVE_INTROSPECTION
    LIVE_INTROSPECTION --> DYNAMIC_ANALYSIS
    
    RUNTIME_EXTRACTION --> NO_FILE_REQUIRED
    LIVE_INTROSPECTION --> RUNTIME_STATE
    DYNAMIC_ANALYSIS --> LIVE_MODIFICATION
```

**Metadata-Free Benefits:**
- **No File Dependencies**: Works with applications where global-metadata.dat is not accessible
- **Runtime Accuracy**: Accesses actual runtime state rather than static metadata
- **Live Updates**: Can observe and modify applications as they execute
- **Obfuscation Resistance**: Bypasses many anti-reverse engineering protections

Sources: [package.json:4](), [README.md:6](), [README.md:15]()

---

# Page: Supported Platforms & Unity Versions

# Supported Platforms & Unity Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [unity/2017.4.40f1/Makefile](unity/2017.4.40f1/Makefile)
- [unity/2018.3.0f1/Makefile](unity/2018.3.0f1/Makefile)
- [unity/2019.3.0f1/Makefile](unity/2019.3.0f1/Makefile)
- [unity/2021.2.0f1/Makefile](unity/2021.2.0f1/Makefile)
- [unity/5.3.5f1/Makefile](unity/5.3.5f1/Makefile)
- [unity/common.mk](unity/common.mk)

</details>



This page documents the platform compatibility and Unity version support for frida-il2cpp-bridge. The library supports Unity IL2CPP applications across multiple Unity versions and platforms through a comprehensive build and testing system.

For information about installation and setup, see [Installation & Setup](#2).

## Unity Version Compatibility

frida-il2cpp-bridge supports Unity applications compiled with IL2CPP across Unity versions **5.3.0** to **6000.1.x**. The library automatically adapts to different Unity versions through version-specific build configurations.

### Unity Version Support Matrix

| Unity Version | Build System | `IL2CPP` Tool | `UNITY_LINKER` Tool | `MSCORLIB` Path |
|---------------|-------------|---------------|-------------------|-----------------|
| 5.3.5f1       | `unity/5.3.5f1/Makefile` | `il2cpp.exe` | `UnusedBytecodeStripper.exe` | `mono/2.0/mscorlib.dll` |
| 2017.4.40f1   | `unity/2017.4.40f1/Makefile` | `il2cpp.exe` | `UnityLinker.exe` | `mono/2.0/mscorlib.dll` |
| 2018.3.0f1    | `unity/2018.3.0f1/Makefile` | `il2cpp.exe` | `UnityLinker.exe` | `mono/2.0/mscorlib.dll` |
| 2019.3.0f1    | `unity/2019.3.0f1/Makefile` | `il2cpp.exe` | `UnityLinker.exe` | `unityaot/mscorlib.dll` |
| 2021.2.0f1    | `unity/2021.2.0f1/Makefile` | `il2cpp` | `UnityLinker` | `unityaot-linux/mscorlib.dll` |

### Unity Build System Architecture

The build system uses version-specific `Makefile` configurations managed through `unity/common.mk`. Each Unity version has its own build directory structure and toolchain configuration.

```mermaid
flowchart TD
    subgraph "Unity Version Build System"
        CommonMk["unity/common.mk"]
        VER_GTE["VER_GTE(version1, version2)"]
        UNITY_VERSION["UNITY_VERSION := basename(THIS_DIR)"]
        BUILD_DIR["BUILD_DIR = ROOT_DIR/build/UNITY_VERSION"]
    end
    
    subgraph "Version-Specific Makefiles"
        Unity535["unity/5.3.5f1/Makefile"]
        Unity17440["unity/2017.4.40f1/Makefile"]
        Unity1830["unity/2018.3.0f1/Makefile"]
        Unity1930["unity/2019.3.0f1/Makefile"]
        Unity2120["unity/2021.2.0f1/Makefile"]
    end
    
    subgraph "Build Targets"
        ASSEMBLY_TARGET["ASSEMBLY_TARGET := BUILD_DIR/out/%.so"]
        CPP_TARGET["CPP_TARGET := BUILD_DIR/cpp/GENERATED_CPP_FILENAME.cpp"]
        LINKED_DLL_TARGET["LINKED_DLL_TARGET := BUILD_DIR/linked/%.dll"]
        DLL_TARGET["DLL_TARGET := BUILD_DIR/dll/%.dll"]
    end
    
    subgraph "Version-Specific Behavior"
        VersionCheck["VER_GTE(UNITY_VERSION, 2019.1.0f1)"]
        NewPattern["GENERATED_CPP_FILENAME := %"]
        OldPattern["GENERATED_CPP_FILENAME := Bulk_%_0"]
    end
    
    CommonMk --> VER_GTE
    CommonMk --> UNITY_VERSION
    CommonMk --> BUILD_DIR
    CommonMk --> ASSEMBLY_TARGET
    CommonMk --> CPP_TARGET
    CommonMk --> LINKED_DLL_TARGET
    CommonMk --> DLL_TARGET
    
    VER_GTE --> VersionCheck
    VersionCheck --> NewPattern
    VersionCheck --> OldPattern
    
    Unity535 --> CommonMk
    Unity17440 --> CommonMk
    Unity1830 --> CommonMk
    Unity1930 --> CommonMk
    Unity2120 --> CommonMk
```

Sources: [unity/common.mk:3](), [unity/common.mk:7-8](), [unity/common.mk:20-24](), [unity/common.mk:26-30](), [unity/5.3.5f1/Makefile](), [unity/2017.4.40f1/Makefile](), [unity/2018.3.0f1/Makefile](), [unity/2019.3.0f1/Makefile](), [unity/2021.2.0f1/Makefile]()

### Unity Changeset and Download System

Each Unity version is identified by a specific `UNITY_CHANGESET` in its Makefile. The build system automatically downloads Unity editors using these changesets through the `$(EDITOR_DIR)` target.

| Unity Version | `UNITY_CHANGESET` | Download URL Pattern |
|---------------|-------------------|----------------------|
| 2017.4.40f1   | `6e14067f8a9a`    | `netstorage.unity3d.com/unity/CHANGESET/LinuxEditorInstaller/Unity.tar.xz` |
| 2018.3.0f1    | `6e9a27477296`    | `netstorage.unity3d.com/unity/CHANGESET/LinuxEditorInstaller/Unity.tar.xz` |
| 2019.3.0f1    | `ffacea4b84e7`    | `netstorage.unity3d.com/unity/CHANGESET/LinuxEditorInstaller/Unity.tar.xz` |
| 2021.2.0f1    | `4bf1ec4b23c9`    | `netstorage.unity3d.com/unity/CHANGESET/LinuxEditorInstaller/Unity.tar.xz` |

```mermaid
flowchart TD
    subgraph "Unity Editor Download System"
        UNITY_CHANGESET["UNITY_CHANGESET variable"]
        EDITOR_DIR["$(EDITOR_DIR) target"]
        CURL["$(CURL) command"]
    end
    
    subgraph "Downloaded Unity Components"
        MONO_DIR["MONO_DIR = EDITOR_DIR/Data/Mono"]
        MONOBL_DIR["MONOBL_DIR = EDITOR_DIR/Data/MonoBleedingEdge"]
        IL2CPP_DIR["IL2CPP_DIR = EDITOR_DIR/Data/il2cpp"]
        LINKER_DESCRIPTORS_DIR["LINKER_DESCRIPTORS_DIR = IL2CPP_DIR/LinkerDescriptors"]
    end
    
    subgraph "Build Tools"
        MONO["MONO := MONOBL_DIR/bin/mono"]
        MCS["MCS := MONO MONOBL_DIR/lib/mono/4.5/mcs.exe"]
        IL2CPP_TOOL["IL2CPP := MONO IL2CPP_DIR/build/il2cpp.exe"]
        UNITY_LINKER_TOOL["UNITY_LINKER := MONO IL2CPP_DIR/build/UnityLinker.exe"]
    end
    
    UNITY_CHANGESET --> EDITOR_DIR
    EDITOR_DIR --> CURL
    CURL --> MONO_DIR
    CURL --> MONOBL_DIR
    CURL --> IL2CPP_DIR
    
    MONO_DIR --> MONO
    MONOBL_DIR --> MONO
    MONOBL_DIR --> MCS
    IL2CPP_DIR --> IL2CPP_TOOL
    IL2CPP_DIR --> UNITY_LINKER_TOOL
    IL2CPP_DIR --> LINKER_DESCRIPTORS_DIR
```

Sources: [unity/common.mk:57-78](), [unity/common.mk:11-18](), [unity/2017.4.40f1/Makefile:1](), [unity/2018.3.0f1/Makefile:1](), [unity/2019.3.0f1/Makefile:1](), [unity/2021.2.0f1/Makefile:1]()

### Unity IL2CPP Toolchain Evolution

The build system adapts to significant changes in Unity's IL2CPP toolchain across versions. Key differences include tool locations, .NET profiles, and compilation parameters.

#### Pre-2019 vs Post-2019 Toolchain Changes

| Component | Pre-2019 Versions | Post-2019 Versions |
|-----------|------------------|-------------------|
| `IL2CPP` Tool | `$(MONO) $(IL2CPP_DIR)/build/il2cpp.exe` | `$(IL2CPP_DIR)/build/deploy/il2cpp` |
| `UNITY_LINKER` | `$(MONO) $(IL2CPP_DIR)/build/UnityLinker.exe` | `$(IL2CPP_DIR)/build/deploy/UnityLinker` |
| .NET Profile | `net20` | `unityaot` / `unityaot-linux` |
| `MSCORLIB` | `mono/2.0/mscorlib.dll` | `unityaot/mscorlib.dll` |
| `GENERATED_CPP_FILENAME` | `Bulk_%_0` | `%` |

Sources: [unity/common.mk:20-24](), [unity/2018.3.0f1/Makefile:5-6](), [unity/2019.3.0f1/Makefile:5-6](), [unity/2021.2.0f1/Makefile:5-6]()

## Supported Platforms

frida-il2cpp-bridge supports multiple operating systems through Frida's cross-platform capabilities. Platform support is determined by both Frida's platform compatibility and the availability of Unity IL2CPP builds.

### Platform Support Matrix

| Platform | Testing Status | IL2CPP Availability | Notes |
|----------|----------------|-------------------|-------|
| Android  | Well tested    | ✓ Standard        | ARM64, ARM32 support |
| Linux    | Well tested    | ✓ Standard        | x64 build system tested |
| Windows  | Limited testing| ✓ Standard        | Expect platform-specific issues |
| iOS      | Limited testing| ✓ Standard        | Expect platform-specific issues |
| macOS    | Limited testing| ✓ Standard        | Expect platform-specific issues |

### Platform-Specific Build Configuration

The build system currently targets Linux x64 through the `ASSEMBLY_TARGET_CMD` in each Unity version's Makefile. Platform-specific configurations would require modifications to the `--platform` and `--architecture` parameters.

```mermaid
flowchart TD
    subgraph "Platform Support Architecture"
        FridaRuntime["Frida Runtime"]
        Il2CppBridge["frida-il2cpp-bridge Module"]
        TargetPlatform["Target IL2CPP Application"]
    end
    
    subgraph "Well-Tested Platforms"
        Android["Android"]
        Linux["Linux"]
    end
    
    subgraph "Limited Testing Platforms"
        Windows["Windows"]
        iOS["iOS"]
        macOS["macOS"]
    end
    
    subgraph "Build System Configuration"
        ASSEMBLY_TARGET_CMD["ASSEMBLY_TARGET_CMD"]
        Platform["--platform=Linux"]
        Architecture["--architecture=x64"]
        Configuration["--configuration=Release"]
    end
    
    FridaRuntime --> Il2CppBridge
    Il2CppBridge --> TargetPlatform
    
    Android --> FridaRuntime
    Linux --> FridaRuntime
    Windows --> FridaRuntime
    iOS --> FridaRuntime
    macOS --> FridaRuntime
    
    ASSEMBLY_TARGET_CMD --> Platform
    ASSEMBLY_TARGET_CMD --> Architecture
    ASSEMBLY_TARGET_CMD --> Configuration
```

Sources: [README.md:23-26](), [unity/2019.3.0f1/Makefile:12-21](), [unity/2021.2.0f1/Makefile:10-20]()

## Testing Infrastructure

The testing infrastructure builds IL2CPP assemblies for each supported Unity version and validates frida-il2cpp-bridge compatibility through automated testing.

### Build Targets and Test Pipeline

The build system defines several key targets in `unity/common.mk` that form the testing pipeline:

| Target | Purpose | Dependencies |
|---------|---------|-------------|
| `$(ASSEMBLY_TARGET)` | Final `.so` library | `$(CPP_TARGET)` |
| `$(CPP_TARGET)` | Generated C++ code | `$(LINKED_DLL_TARGET)` |
| `$(LINKED_DLL_TARGET)` | Linked .NET assembly | `$(DLL_TARGET)` |
| `$(DLL_TARGET)` | Compiled C# test code | `$(CS_SRC)` |

### Testing Commands

#### Build all Unity version assemblies:
```bash
make assemblies
```

#### Build specific Unity version:
```bash
make unity/2019.3.0f1/
```

#### Run complete test suite:
```bash
make test
```

### Build Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Test Source"
        CS_SRC["test/GameAssembly.cs"]
    end
    
    subgraph "Build Pipeline Targets"
        DLL_TARGET["build/UNITY_VERSION/dll/GameAssembly.dll"]
        LINKED_DLL_TARGET["build/UNITY_VERSION/linked/GameAssembly.dll"]
        CPP_TARGET["build/UNITY_VERSION/cpp/GENERATED_CPP_FILENAME.cpp"]
        ASSEMBLY_TARGET["build/UNITY_VERSION/out/GameAssembly.so"]
    end
    
    subgraph "Build Commands"
        DLL_TARGET_CMD["MCS -target:library -unsafe"]
        LINKED_DLL_TARGET_CMD["UNITY_LINKER --core-action=link"]
        CPP_TARGET_CMD["IL2CPP --convert-to-cpp"]
        ASSEMBLY_TARGET_CMD["IL2CPP --compile-cpp"]
    end
    
    subgraph "Unity Toolchain"
        MCS["MCS := MONO MONOBL_DIR/lib/mono/4.5/mcs.exe"]
        UNITY_LINKER["UNITY_LINKER := MONO IL2CPP_DIR/build/UnityLinker.exe"]
        IL2CPP["IL2CPP := MONO IL2CPP_DIR/build/il2cpp.exe"]
    end
    
    CS_SRC --> DLL_TARGET
    DLL_TARGET --> LINKED_DLL_TARGET
    LINKED_DLL_TARGET --> CPP_TARGET
    CPP_TARGET --> ASSEMBLY_TARGET
    
    DLL_TARGET_CMD --> DLL_TARGET
    LINKED_DLL_TARGET_CMD --> LINKED_DLL_TARGET
    CPP_TARGET_CMD --> CPP_TARGET
    ASSEMBLY_TARGET_CMD --> ASSEMBLY_TARGET
    
    MCS --> DLL_TARGET_CMD
    UNITY_LINKER --> LINKED_DLL_TARGET_CMD
    IL2CPP --> CPP_TARGET_CMD
    IL2CPP --> ASSEMBLY_TARGET_CMD
```

Sources: [unity/common.mk:26-30](), [unity/common.mk:35-52](), [unity/common.mk:80-86](), [unity/common.mk:88-89](), [README.md:107-127]()

## Conclusion

frida-il2cpp-bridge supports a wide range of Unity versions (5.3.0 - 6000.1.x) and multiple platforms (Android, Linux, Windows, iOS, macOS). However, testing is most thorough on Android and Linux with the specifically tested Unity versions listed above.

When using other platforms or Unity versions, additional testing may be necessary, and users might encounter platform-specific issues. Contributions to improve platform support and testing coverage are welcome.

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document covers the installation and initial setup of frida-il2cpp-bridge, including both the JavaScript module for programmatic use and the Python CLI for command-line operations. For detailed API usage, see [API Reference](#5). For build system and testing setup, see [Building & Testing](#7).

## Installation Overview

The frida-il2cpp-bridge package provides two primary interfaces: a JavaScript/TypeScript module for programmatic Frida script development and a Python CLI wrapper for command-line operations. The installation process differs depending on your intended usage.

```mermaid
graph TD
    subgraph "Installation Methods"
        NPM_INSTALL["npm install frida-il2cpp-bridge"]
        NPX_USAGE["npx frida-il2cpp-bridge"]
        DEV_INSTALL["git clone + make"]
    end
    
    subgraph "JavaScript Module Usage"
        JS_IMPORT["import Il2Cpp from 'frida-il2cpp-bridge'"]
        FRIDA_SCRIPT["Frida Script Development"]
        IL2CPP_API["Il2Cpp.perform(() => {...})"]
    end
    
    subgraph "CLI Usage"
        CLI_DUMP["frida-il2cpp-bridge dump"]
        CLI_HELP["frida-il2cpp-bridge --help"]
        PYTHON_WRAPPER["cli/main.py"]
    end
    
    subgraph "Development Setup"
        BUILD_SYSTEM["make dist, make test"]
        UNITY_VERSIONS["Unity Version Testing"]
        TEST_FRAMEWORK["test/agent/"]
    end
    
    NPM_INSTALL --> JS_IMPORT
    NPM_INSTALL --> NPX_USAGE
    JS_IMPORT --> FRIDA_SCRIPT
    FRIDA_SCRIPT --> IL2CPP_API
    NPX_USAGE --> CLI_DUMP
    NPX_USAGE --> CLI_HELP
    CLI_DUMP --> PYTHON_WRAPPER
    DEV_INSTALL --> BUILD_SYSTEM
    BUILD_SYSTEM --> UNITY_VERSIONS
    BUILD_SYSTEM --> TEST_FRAMEWORK
```

Sources: [package.json:1-53](), [README.md:28-41]()

## NPM Installation

### Basic Installation

Install frida-il2cpp-bridge as a dependency for your Frida project:

```bash
npm install frida-il2cpp-bridge
```

This installs the compiled JavaScript module and TypeScript definitions, making the package available for import in Frida scripts.

### Package Structure

The installed package includes the following key components:

| Component | Path | Purpose |
|-----------|------|---------|
| Main Module | `dist/index.js` | Compiled JavaScript entry point |
| Type Definitions | `dist/index.d.ts` | TypeScript declarations |
| CLI Wrapper | `cli/main.py` | Python command-line interface |
| CLI Source | `cli/src/` | Python application framework |

```mermaid
graph TB
    subgraph "NPM Package Contents"
        PACKAGE_JSON["package.json"]
        DIST_DIR["dist/"]
        CLI_DIR["cli/"]
    end
    
    subgraph "Compiled Output"
        INDEX_JS["dist/index.js"]
        INDEX_DTS["dist/index.d.ts"]
    end
    
    subgraph "CLI Components"
        MAIN_PY["cli/main.py"]
        CLI_SRC["cli/src/"]
    end
    
    subgraph "Package Configuration"
        EXPORTS["exports: ./dist/index.js"]
        MAIN["main: dist/index.js"]
        TYPES["types: dist/index.d.ts"]
        BIN["bin: cli/main.py"]
    end
    
    PACKAGE_JSON --> EXPORTS
    PACKAGE_JSON --> MAIN
    PACKAGE_JSON --> TYPES
    PACKAGE_JSON --> BIN
    DIST_DIR --> INDEX_JS
    DIST_DIR --> INDEX_DTS
    CLI_DIR --> MAIN_PY
    CLI_DIR --> CLI_SRC
```

Sources: [package.json:20-26](), [package.json:33-35]()

## CLI Setup and Usage

### CLI Installation Verification

The Python CLI is automatically available after npm installation. Verify the installation:

```bash
npx frida-il2cpp-bridge --help
```

or

```bash
npm exec frida-il2cpp-bridge -- --help
```

### CLI Command Structure

The CLI provides several subcommands for IL2CPP application analysis:

| Command | Purpose | Example |
|---------|---------|---------|
| `dump` | Extract IL2CPP metadata and generate C# code | `npx frida-il2cpp-bridge -f app dump` |
| `--help` | Show usage information | `npx frida-il2cpp-bridge --help` |

### Dump Command Options

The `dump` subcommand supports extensive customization for C# code generation:

```bash
npx frida-il2cpp-bridge dump --help
```

Key options include:

- `--out-dir OUT_DIR`: Output directory for dumps
- `--cs-output {none,stdout,flat,tree}`: C# output format
- `--no-namespaces`: Flatten namespace structure
- `--flatten-nested-classes`: Flatten class hierarchy
- `--indentation-size`: Code formatting control

Sources: [README.md:30-41](), [README.md:44-78](), [package.json:33-35]()

## Development Installation

### Prerequisites

For development and testing setup:

1. **Platform**: Linux is primarily supported for development
2. **Build Tools**: `clang` and `make` required
3. **Node.js**: For TypeScript compilation and npm scripts

### Development Setup

Clone and build the project:

```bash
git clone https://github.com/vfsfitvnm/frida-il2cpp-bridge.git
cd frida-il2cpp-bridge
make dist
```

### Build System Integration

The build system integrates several components:

```mermaid
graph TD
    subgraph "Development Workflow"
        GIT_CLONE["git clone"]
        MAKE_DIST["make dist"]
        NPM_SCRIPTS["npm scripts"]
    end
    
    subgraph "TypeScript Build"
        TS_SRC["lib/, src/"]
        TSPC["tspc compiler"]
        DIST_OUTPUT["dist/index.js, dist/index.d.ts"]
    end
    
    subgraph "NPM Script Integration"
        NPM_PREPARE["npm run prepare"]
        NPM_WATCH["npm run watch"]
        NPM_TEST["npm run test"]
    end
    
    subgraph "Build Outputs"
        JS_MODULE["JavaScript Module"]
        TYPE_DEFS["TypeScript Definitions"]
        CLI_READY["CLI Ready"]
    end
    
    GIT_CLONE --> MAKE_DIST
    MAKE_DIST --> TS_SRC
    TS_SRC --> TSPC
    TSPC --> DIST_OUTPUT
    NPM_PREPARE --> MAKE_DIST
    NPM_WATCH --> TSPC
    NPM_TEST --> MAKE_DIST
    DIST_OUTPUT --> JS_MODULE
    DIST_OUTPUT --> TYPE_DEFS
    DIST_OUTPUT --> CLI_READY
```

Sources: [package.json:28-32](), [README.md:102-128]()

## Platform Requirements

### Supported Platforms

frida-il2cpp-bridge supports multiple platforms with varying levels of testing:

| Platform | Support Level | Notes |
|----------|---------------|-------|
| Android | Fully Tested | Primary development platform |
| Linux | Fully Tested | Primary development platform |
| Windows | Supported | Limited testing |
| iOS | Supported | Limited testing |
| macOS | Supported | Limited testing |

### Unity Version Compatibility

The library supports Unity IL2CPP versions from **5.3.0** to **6000.1.x**, with automated testing across multiple versions.

Sources: [README.md:17-27]()

## Installation Verification

### JavaScript Module Verification

Create a test Frida script to verify the module installation:

```javascript
import Il2Cpp from "frida-il2cpp-bridge";

Il2Cpp.perform(() => {
    console.log("frida-il2cpp-bridge loaded successfully");
    console.log(`Unity version: ${Il2Cpp.unityVersion}`);
});
```

### CLI Verification

Test the CLI functionality:

```bash
# Show help to verify CLI installation
npx frida-il2cpp-bridge --help

# Test dump command help
npx frida-il2cpp-bridge dump --help
```

### Development Verification

For development installations, run the test suite:

```bash
make test
```

This command builds test assemblies and runs the complete test framework against available Unity versions.

Sources: [package.json:31](), [README.md:122-127]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/application.ts](lib/application.ts)
- [lib/boxed.ts](lib/boxed.ts)
- [lib/config.ts](lib/config.ts)
- [lib/exports.ts](lib/exports.ts)
- [lib/index.ts](lib/index.ts)
- [lib/module.ts](lib/module.ts)
- [lib/structs/assembly.ts](lib/structs/assembly.ts)
- [lib/structs/thread.ts](lib/structs/thread.ts)
- [lib/structs/type.ts](lib/structs/type.ts)

</details>



This document explains the core architectural components of frida-il2cpp-bridge, including module initialization, native function bindings, and the high-level abstraction layer. For information about specific API classes and their usage, see [API Reference](#5). For installation and setup procedures, see [Installation & Setup](#2).

## Overview

The frida-il2cpp-bridge architecture consists of four primary layers that work together to provide high-level access to IL2CPP runtime internals:

```mermaid
graph TB
    subgraph "High-Level API Layer"
        A[Il2Cpp.Assembly] 
        B[Il2Cpp.Thread]
        C[Il2Cpp.Type]
        D[Il2Cpp.Class]
        E[Il2Cpp.Object]
    end
    
    subgraph "Abstraction Support"
        F[Il2Cpp.boxed]
        G[Il2Cpp.application]
        H[Il2Cpp.$config]
    end
    
    subgraph "Native Exports Layer"
        I["Il2Cpp.exports"]
        J["NativeFunction bindings"]
    end
    
    subgraph "Module Foundation"
        K["Il2Cpp.module"]
        L["Il2Cpp.initialize()"]
    end
    
    subgraph "Target Runtime"
        M["GameAssembly.so/.dll"]
        N["IL2CPP Runtime"]
    end

    A --> I
    B --> I
    C --> I
    D --> I
    E --> I
    
    F --> I
    G --> I
    
    I --> J
    J --> K
    K --> L
    
    L --> M
    M --> N
    
    H -.-> K
    H -.-> I
```

**Core Architecture Components**

Sources: [lib/index.ts:1-48](), [lib/module.ts:1-104](), [lib/exports.ts:1-553]()

## Module System

The module system is responsible for locating and initializing the IL2CPP native library across different platforms. The `Il2Cpp.module` getter and `Il2Cpp.initialize()` function work together to establish the foundation for all other operations.

```mermaid
graph TB
    subgraph "Module Detection Flow"
        START["Il2Cpp.module access"]
        TRY["tryModule()"]
        EXPECTED["getExpectedModuleNames()"]
        FIND["Process.findModuleByName()"]
        OBSERVER["Process.attachModuleObserver()"]
        SUCCESS["Module found"]
        
        START --> TRY
        TRY --> EXPECTED
        EXPECTED --> FIND
        FIND --> |"Found"| SUCCESS
        FIND --> |"Not found"| OBSERVER
        OBSERVER --> SUCCESS
    end
    
    subgraph "Platform-Specific Names"
        ANDROID["libil2cpp.so"]
        LINUX["GameAssembly.so"] 
        WINDOWS["GameAssembly.dll"]
        IOS["UnityFramework"]
        MACOS["GameAssembly.dylib"]
    end
    
    subgraph "Initialization Flow"
        INIT_START["Il2Cpp.initialize()"]
        MODULE_READY["Module loaded"]
        CORLIB_CHECK["Il2Cpp.exports.getCorlib()"]
        INTERCEPT["Interceptor.attach(initialize)"]
        READY["IL2CPP Ready"]
        
        INIT_START --> MODULE_READY
        MODULE_READY --> CORLIB_CHECK
        CORLIB_CHECK --> |"NULL"| INTERCEPT
        CORLIB_CHECK --> |"Valid"| READY
        INTERCEPT --> READY
    end
    
    EXPECTED --> ANDROID
    EXPECTED --> LINUX
    EXPECTED --> WINDOWS
    EXPECTED --> IOS
    EXPECTED --> MACOS
    
    SUCCESS --> MODULE_READY
```

**Module Detection and Initialization**

The module detection process follows these steps:

| Platform | Primary Module Name | Fallback |
|----------|-------------------|----------|
| Android | `libil2cpp.so` | - |
| Linux | `GameAssembly.so` | - |
| Windows | `GameAssembly.dll` | - |
| iOS | `UnityFramework` | `GameAssembly.dylib` |
| macOS | `UnityFramework` | `GameAssembly.dylib` |

Sources: [lib/module.ts:88-103](), [lib/module.ts:35-76]()

## Native Exports Layer

The exports layer provides type-safe access to IL2CPP native functions through the `Il2Cpp.exports` object. Each export is dynamically resolved and wrapped in a `NativeFunction` with appropriate error handling.

```mermaid
graph TB
    subgraph "Export Resolution Process"
        EXPORT_ACCESS["Il2Cpp.exports.someFunction"]
        R_FUNCTION["r() helper function"]
        CONFIG_CHECK["Il2Cpp.$config.exports check"]
        MODULE_SEARCH["Il2Cpp.module.findExportByName()"]
        CMODULE_SEARCH["memorySnapshotExports fallback"]
        NATIVEFUNCTION["new NativeFunction()"]
        PROXY_WRAP["Proxy wrapper for error handling"]
    end
    
    subgraph "Key Export Categories"
        CLASS_EXPORTS["Class Operations"]
        OBJECT_EXPORTS["Object Operations"] 
        TYPE_EXPORTS["Type Operations"]
        GC_EXPORTS["Garbage Collection"]
        THREAD_EXPORTS["Thread Management"]
        MEMORY_EXPORTS["Memory Operations"]
    end
    
    EXPORT_ACCESS --> R_FUNCTION
    R_FUNCTION --> CONFIG_CHECK
    CONFIG_CHECK --> |"Not configured"| MODULE_SEARCH
    CONFIG_CHECK --> |"Configured"| NATIVEFUNCTION
    MODULE_SEARCH --> |"Not found"| CMODULE_SEARCH
    MODULE_SEARCH --> |"Found"| NATIVEFUNCTION
    CMODULE_SEARCH --> NATIVEFUNCTION
    NATIVEFUNCTION --> PROXY_WRAP
    
    PROXY_WRAP --> CLASS_EXPORTS
    PROXY_WRAP --> OBJECT_EXPORTS
    PROXY_WRAP --> TYPE_EXPORTS
    PROXY_WRAP --> GC_EXPORTS
    PROXY_WRAP --> THREAD_EXPORTS
    PROXY_WRAP --> MEMORY_EXPORTS
```

**Export Categories and Key Functions**

| Category | Key Exports | Purpose |
|----------|-------------|---------|
| Class Operations | `classFromName`, `classGetMethods`, `classGetFields` | Class introspection |
| Object Operations | `objectNew`, `objectGetClass`, `objectUnbox` | Object manipulation |
| Type Operations | `typeGetClass`, `typeEquals`, `typeGetName` | Type system access |
| Garbage Collection | `gcCollect`, `gcHandleNew`, `gcHandleFree` | Memory management |
| Thread Management | `threadAttach`, `threadDetach`, `threadGetCurrent` | Threading support |

The export resolution process includes fallback mechanisms and user-configurable overrides through `Il2Cpp.$config.exports`.

Sources: [lib/exports.ts:29-521](), [lib/exports.ts:529-550]()

## High-Level Abstractions

The high-level abstraction layer consists of classes that extend `NativeStruct` to provide object-oriented access to IL2CPP runtime structures. These classes use the exports layer internally while presenting a more convenient API.

```mermaid
graph TB
    subgraph "NativeStruct Hierarchy"
        NATIVESTRUCT["NativeStruct"]
        ASSEMBLY["Il2Cpp.Assembly"]
        THREAD["Il2Cpp.Thread"] 
        TYPE["Il2Cpp.Type"]
        CLASS["Il2Cpp.Class"]
        OBJECT["Il2Cpp.Object"]
        FIELD["Il2Cpp.Field"]
        METHOD["Il2Cpp.Method"]
    end
    
    subgraph "Key Relationships"
        ASSEMBLY_IMAGE["Assembly.image"]
        THREAD_OBJECT["Thread.object"]
        TYPE_CLASS["Type.class"]
        CLASS_METHODS["Class.methods"]
        CLASS_FIELDS["Class.fields"]
    end
    
    subgraph "Decorators and Utilities"
        LAZY["@lazy decorator"]
        RECYCLE["@recycle decorator"]  
        GETTER["getter() utility"]
    end
    
    NATIVESTRUCT --> ASSEMBLY
    NATIVESTRUCT --> THREAD
    NATIVESTRUCT --> TYPE
    NATIVESTRUCT --> CLASS
    NATIVESTRUCT --> OBJECT
    NATIVESTRUCT --> FIELD
    NATIVESTRUCT --> METHOD
    
    ASSEMBLY --> ASSEMBLY_IMAGE
    THREAD --> THREAD_OBJECT
    TYPE --> TYPE_CLASS
    CLASS --> CLASS_METHODS
    CLASS --> CLASS_FIELDS
    
    LAZY -.-> ASSEMBLY
    LAZY -.-> THREAD
    LAZY -.-> TYPE
    RECYCLE -.-> ASSEMBLY
    RECYCLE -.-> TYPE
    GETTER -.-> ASSEMBLY
```

**Assembly Class Architecture**

The `Il2Cpp.Assembly` class demonstrates the typical pattern used by high-level abstractions:

- **Native Handle**: Extends `NativeStruct` to wrap a native pointer
- **Lazy Properties**: Uses `@lazy` decorator for expensive computations
- **Export Integration**: Calls `Il2Cpp.exports` functions internally
- **Cross-References**: Provides access to related objects (`image`, `object`)

Sources: [lib/structs/assembly.ts:1-50](), [lib/structs/thread.ts:1-182](), [lib/structs/type.ts:1-176]()

## Supporting Systems

The architecture includes several supporting systems that provide utility functions, configuration options, and runtime helpers.

```mermaid
graph TB
    subgraph "Configuration System"
        CONFIG["Il2Cpp.$config"]
        MODULE_NAME["moduleName override"]
        UNITY_VERSION["unityVersion override"]
        EXPORT_OVERRIDES["exports overrides"]
    end
    
    subgraph "Boxing and Primitives"
        BOXED_FUNC["Il2Cpp.boxed()"]
        PRIMITIVE_MAPPING["Type mapping"]
        CORLIB_CLASSES["Corlib primitive classes"]
    end
    
    subgraph "Application Info"
        APP_OBJECT["Il2Cpp.application"]
        DATA_PATH["dataPath property"]
        IDENTIFIER["identifier property"] 
        VERSION["version property"]
        UNITY_VERSION_DETECT["unityVersion detection"]
    end
    
    CONFIG --> MODULE_NAME
    CONFIG --> UNITY_VERSION
    CONFIG --> EXPORT_OVERRIDES
    
    BOXED_FUNC --> PRIMITIVE_MAPPING
    PRIMITIVE_MAPPING --> CORLIB_CLASSES
    
    APP_OBJECT --> DATA_PATH
    APP_OBJECT --> IDENTIFIER
    APP_OBJECT --> VERSION
    APP_OBJECT --> UNITY_VERSION_DETECT
```

**Configuration Override Examples**

The configuration system allows users to override automatic detection:

```typescript
// Module name override
Il2Cpp.$config.moduleName = "CustomName.dylib";

// Export function override  
Il2Cpp.$config.exports = {
    il2cpp_class_get_parent: () => Memory.scanSync(...)[0].address
};

// Unity version override
Il2Cpp.$config.unityVersion = "2019.4.31f1";
```

**Boxing System**

The boxing system provides seamless conversion between JavaScript primitives and IL2CPP boxed objects:

| JavaScript Type | IL2CPP Class | Boxing Function |
|----------------|--------------|-----------------|
| `boolean` | `System.Boolean` | `Il2Cpp.boxed(true)` |
| `number` | `System.Int32` (default) | `Il2Cpp.boxed(42)` |
| `Int64` | `System.Int64` | `Il2Cpp.boxed(int64Value)` |
| `NativePointer` | `System.IntPtr` (default) | `Il2Cpp.boxed(ptr)` |

Sources: [lib/config.ts:1-19](), [lib/boxed.ts:1-43](), [lib/application.ts:1-128]()

---

# Page: Module Initialization

# Module Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/application.ts](lib/application.ts)
- [lib/boxed.ts](lib/boxed.ts)
- [lib/config.ts](lib/config.ts)
- [lib/index.ts](lib/index.ts)
- [lib/module.ts](lib/module.ts)

</details>



This document covers the module initialization system in frida-il2cpp-bridge, including the `Il2Cpp.initialize()` function, `Il2Cpp.module` detection, and platform-specific module loading. This is the foundational layer that establishes the connection between Frida and the target IL2CPP runtime.

For information about the native function exports that become available after initialization, see [Native Structure Abstractions](#3.2). For complete API documentation of the initialization functions, see [API Reference](#5).

## Initialization Overview

The module initialization system consists of two primary components that work together to establish runtime connectivity:

- **Module Detection**: Locates the IL2CPP native library across different platforms
- **Runtime Initialization**: Waits for the IL2CPP runtime to complete its internal initialization

### Initialization Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Init as "Il2Cpp.initialize()"
    participant ModObs as "Process.attachModuleObserver"
    participant IL2CPP as "IL2CPP Runtime"
    participant Exports as "Il2Cpp.exports"

    User->>Init: "Call Il2Cpp.initialize()"
    Init->>Init: "tryModule() - check if already loaded"
    
    alt Module not found
        Init->>ModObs: "Attach observer for expected module names"
        ModObs-->>Init: "Wait for module load event"
        IL2CPP->>ModObs: "Module loaded (GameAssembly.dll/so/dylib)"
        ModObs->>Init: "Module found, resolve promise"
    else Module already loaded
        Init->>Init: "Use existing module"
    end
    
    Init->>Init: "Set Il2Cpp.module property"
    Init->>Exports: "Check Il2Cpp.exports.getCorlib()"
    
    alt IL2CPP not initialized
        Exports-->>Init: "Returns NULL pointer"
        Init->>IL2CPP: "Attach interceptor to il2cpp_initialize"
        IL2CPP->>IL2CPP: "Complete il2cpp_init process"
        IL2CPP->>Init: "Trigger onLeave interceptor"
        Init->>User: "Return initialization complete"
    else IL2CPP already initialized
        Exports-->>Init: "Returns valid corlib pointer"
        Init->>User: "Return immediately"
    end
```

Sources: [lib/module.ts:35-76]()

## Platform-Specific Module Detection

The system automatically detects IL2CPP modules using platform-specific naming conventions. The `getExpectedModuleNames()` function provides the mapping between platforms and expected module names.

### Module Name Mapping

| Platform | Primary Module | Fallback Module |
|----------|---------------|-----------------|
| Android | `libil2cpp.so` | - |
| Linux | `GameAssembly.so` | - |
| Windows | `GameAssembly.dll` | - |
| iOS | `UnityFramework` | `GameAssembly.dylib` |
| macOS | `UnityFramework` | `GameAssembly.dylib` |

```mermaid
flowchart TD
    Config["Il2Cpp.$config.moduleName"] --> Override{{"Override set?"}}
    Override -->|Yes| UseOverride["Use configured name"]
    Override -->|No| Platform{{"Process.platform"}}
    
    Platform -->|"linux"| AndroidCheck{{"Android.apiLevel?"}}
    AndroidCheck -->|Yes| AndroidLib["libil2cpp.so"]
    AndroidCheck -->|No| LinuxLib["GameAssembly.so"]
    
    Platform -->|"windows"| WindowsLib["GameAssembly.dll"]
    Platform -->|"darwin"| DarwinLibs["UnityFramework + GameAssembly.dylib"]
    
    UseOverride --> TryFind["Process.findModuleByName()"]
    AndroidLib --> TryFind
    LinuxLib --> TryFind
    WindowsLib --> TryFind
    DarwinLibs --> TryFind
    
    TryFind --> Found{{"Module found?"}}
    Found -->|Yes| SetModule["Set Il2Cpp.module"]
    Found -->|No| DarwinFallback{{"Darwin platform?"}}
    DarwinFallback -->|Yes| SymbolLookup["DebugSymbol.fromName('il2cpp_init')"]
    DarwinFallback -->|No| WaitObserver["Process.attachModuleObserver()"]
    SymbolLookup --> SetModule
    WaitObserver --> SetModule
```

Sources: [lib/module.ts:88-103](), [lib/module.ts:78-86]()

## Configuration System

The initialization process can be customized through the `Il2Cpp.$config` object, which allows overriding automatic detection when needed.

### Configuration Options

```typescript
Il2Cpp.$config = {
    moduleName?: string;        // Override module name detection
    unityVersion?: string;      // Override Unity version detection  
    exports?: Record<string, () => NativePointer>; // Override export resolution
}
```

### Module Name Override Example

```typescript
// Override module name before initialization
Il2Cpp.$config.moduleName = "CustomGameAssembly.dll";

Il2Cpp.perform(() => {
    // Will use the custom module name instead of platform defaults
    console.log(Il2Cpp.module.name); // "CustomGameAssembly.dll"
});
```

Sources: [lib/config.ts:10-18](), [lib/module.ts:17-24]()

## Runtime Initialization Detection

After the native module is located, the system must wait for the IL2CPP runtime to complete its internal initialization. This is handled by monitoring the `il2cpp_get_corlib` export.

### IL2CPP Runtime State Detection

```mermaid
flowchart TD
    ModuleFound["IL2CPP module located"] --> CheckCorlib["Il2Cpp.exports.getCorlib()"]
    CheckCorlib --> NullCheck{{"Returns NULL?"}}
    
    NullCheck -->|No| Ready["IL2CPP ready for use"]
    NullCheck -->|Yes| AttachInterceptor["Interceptor.attach(Il2Cpp.exports.initialize)"]
    
    AttachInterceptor --> WaitInit["Wait for il2cpp_init completion"]
    WaitInit --> InitComplete["onLeave() callback triggered"]
    InitComplete --> DetachInterceptor["interceptor.detach()"]
    DetachInterceptor --> Ready
    
    Ready --> ReturnControl["Return control to user code"]
```

The system uses `il2cpp_get_corlib()` as a sentinel because it returns `NULL` when IL2CPP initialization is incomplete, and a valid pointer once the runtime is ready.

Sources: [lib/module.ts:60-76]()

## Module Access and Properties

Once initialization is complete, the IL2CPP module becomes available through the `Il2Cpp.module` property, which provides access to the native library containing IL2CPP exports.

### Module Property Implementation

The `Il2Cpp.module` property is implemented as a getter that either returns a cached module reference or attempts to locate it using the detection logic.

```typescript
// Getter implementation pattern
getter(Il2Cpp, "module", () => {
    return tryModule() ?? raise("Could not find IL2CPP module");
});
```

After successful initialization via `Il2Cpp.initialize()`, the module property is redefined as a static value to avoid repeated lookups:

```typescript
Reflect.defineProperty(Il2Cpp, "module", { value: module });
```

Sources: [lib/module.ts:26-29](), [lib/module.ts:58]()

## Error Handling and Diagnostics

The initialization system includes several diagnostic features to help troubleshoot module loading issues:

### Timeout Warning

When a module is not found within 10 seconds, the system logs a warning to help diagnose whether the target application is running properly.

### Platform Support Validation

The system validates that the current platform is supported and raises an error for unsupported platforms in the `getExpectedModuleNames()` function.

### Module Resolution Fallbacks

On Darwin platforms (iOS/macOS), if standard module name resolution fails, the system attempts to locate the module by finding the `il2cpp_init` symbol and using its containing module.

Sources: [lib/module.ts:41-43](), [lib/module.ts:102](), [lib/module.ts:83]()

---

# Page: Native Structure Abstractions

# Native Structure Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/exports.ts](lib/exports.ts)
- [lib/structs/assembly.ts](lib/structs/assembly.ts)
- [lib/structs/thread.ts](lib/structs/thread.ts)
- [lib/structs/type.ts](lib/structs/type.ts)

</details>



This document covers the native structure abstraction layer in frida-il2cpp-bridge, which provides high-level TypeScript/JavaScript interfaces for IL2CPP native structures and functions. This system bridges the gap between raw IL2CPP native functions and the user-friendly API through `Il2Cpp.exports` and `NativeStruct`-based classes.

For information about module initialization and runtime detection, see [Module Initialization](#3.1). For comprehensive API usage of these abstractions, see [API Reference](#5).

## Core Foundation: Il2Cpp.exports

The `Il2Cpp.exports` object serves as the fundamental layer that binds IL2CPP native functions into JavaScript-callable functions. This object contains over 100 native function bindings organized by functional categories.

```mermaid
graph TB
    EXPORTS["Il2Cpp.exports"]
    
    subgraph "Function Categories"
        CLASS_FUNCS["classFromName<br/>classGetParent<br/>classInitialize<br/>classIsAssignableFrom"]
        OBJECT_FUNCS["objectNew<br/>objectGetClass<br/>objectGetSize<br/>objectUnbox"]
        METHOD_FUNCS["methodGetName<br/>methodGetClass<br/>methodGetFlags<br/>methodIsGeneric"]
        FIELD_FUNCS["fieldGetName<br/>fieldGetType<br/>fieldGetOffset<br/>fieldSetStaticValue"]
        TYPE_FUNCS["typeGetClass<br/>typeGetName<br/>typeEquals<br/>typeGetTypeEnum"]
        ASSEMBLY_FUNCS["assemblyGetImage<br/>imageGetAssembly<br/>imageGetClass<br/>imageGetName"]
        THREAD_FUNCS["threadGetCurrent<br/>threadAttach<br/>threadDetach<br/>threadIsVm"]
        GC_FUNCS["gcCollect<br/>gcDisable<br/>gcEnable<br/>gcGetHeapSize"]
    end
    
    subgraph "Native IL2CPP Library"
        IL2CPP_LIB["GameAssembly.so/dll<br/>Native Functions"]
    end
    
    EXPORTS --> CLASS_FUNCS
    EXPORTS --> OBJECT_FUNCS  
    EXPORTS --> METHOD_FUNCS
    EXPORTS --> FIELD_FUNCS
    EXPORTS --> TYPE_FUNCS
    EXPORTS --> ASSEMBLY_FUNCS
    EXPORTS --> THREAD_FUNCS
    EXPORTS --> GC_FUNCS
    
    CLASS_FUNCS --> IL2CPP_LIB
    OBJECT_FUNCS --> IL2CPP_LIB
    METHOD_FUNCS --> IL2CPP_LIB
    FIELD_FUNCS --> IL2CPP_LIB
    TYPE_FUNCS --> IL2CPP_LIB
    ASSEMBLY_FUNCS --> IL2CPP_LIB
    THREAD_FUNCS --> IL2CPP_LIB
    GC_FUNCS --> IL2CPP_LIB
```

The exports are dynamically resolved through the `r()` function which handles export resolution, null checking, and error reporting when functions are unavailable or stripped.

Sources: [lib/exports.ts:29-521](), [lib/exports.ts:529-550]()

## NativeStruct Abstraction Pattern

The native structure abstractions follow a consistent pattern where each high-level class extends `NativeStruct` and uses `Il2Cpp.exports` functions to provide object-oriented interfaces.

```mermaid
graph TB
    NATIVESTRUCT["NativeStruct<br/>Base Class"]
    
    subgraph "Core Abstractions"
        ASSEMBLY["Il2Cpp.Assembly<br/>@recycle decorated"]
        THREAD["Il2Cpp.Thread<br/>Thread management"]  
        TYPE["Il2Cpp.Type<br/>@recycle decorated"]
        CLASS["Il2Cpp.Class<br/>Type definitions"]
        OBJECT["Il2Cpp.Object<br/>Runtime instances"]
        METHOD["Il2Cpp.Method<br/>Method metadata"]
        FIELD["Il2Cpp.Field<br/>Field metadata"]
    end
    
    subgraph "Functionality"
        LAZY_PROPS["@lazy properties<br/>Cached computation"]
        EXPORTS_USAGE["Il2Cpp.exports usage<br/>Native function calls"]
        OBJ_BRIDGE["Object bridging<br/>.object property"]
    end
    
    NATIVESTRUCT --> ASSEMBLY
    NATIVESTRUCT --> THREAD
    NATIVESTRUCT --> TYPE
    NATIVESTRUCT --> CLASS
    NATIVESTRUCT --> OBJECT
    NATIVESTRUCT --> METHOD
    NATIVESTRUCT --> FIELD
    
    ASSEMBLY --> LAZY_PROPS
    THREAD --> LAZY_PROPS
    TYPE --> LAZY_PROPS
    
    ASSEMBLY --> EXPORTS_USAGE
    THREAD --> EXPORTS_USAGE
    TYPE --> EXPORTS_USAGE
    
    ASSEMBLY --> OBJ_BRIDGE
    THREAD --> OBJ_BRIDGE
    TYPE --> OBJ_BRIDGE
```

Each abstraction implements:
- **Lazy Properties**: Using `@lazy` decorator for expensive computations
- **Native Function Integration**: Direct calls to `Il2Cpp.exports` functions
- **Object Bridging**: `.object` properties that provide managed object access
- **Memory Management**: Automatic cleanup and recycling where appropriate

Sources: [lib/structs/assembly.ts:1-3](), [lib/structs/thread.ts:1-2](), [lib/structs/type.ts:1-3]()

## Il2Cpp.Assembly Abstraction

The `Assembly` class provides access to loaded IL2CPP assemblies and their metadata through two primary approaches: direct native function calls and managed object method invocation.

| Property | Native Function | Fallback Method | Purpose |
|----------|----------------|-----------------|---------|
| `image` | `assemblyGetImage()` | Managed reflection | Get assembly image |
| `name` | Via `image.name` | - | Assembly name without .dll |
| `object` | - | Domain enumeration | Managed Assembly object |

```mermaid
graph LR
    ASSEMBLY_HANDLE["Assembly<br/>NativePointer"]
    
    subgraph "Assembly Properties"
        IMAGE["image: Il2Cpp.Image<br/>assemblyGetImage()"]
        NAME["name: string<br/>image.name.replace('.dll')"]
        OBJECT["object: Il2Cpp.Object<br/>Domain enumeration"]
    end
    
    subgraph "Fallback Logic"
        GETTYPE["GetType('<Module>')"]
        GETMODULE["get_Module()"]
        GETMODULES["GetModules(false)"]
    end
    
    ASSEMBLY_HANDLE --> IMAGE
    IMAGE --> NAME
    ASSEMBLY_HANDLE --> OBJECT
    
    IMAGE --> GETTYPE
    GETTYPE --> GETMODULE
    GETMODULE --> GETMODULES
```

The Assembly class implements sophisticated fallback logic when native functions are unavailable, particularly for Unity 5.3.8f1 compatibility where `GetModulesInternal` throws exceptions.

Sources: [lib/structs/assembly.ts:4-30](), [lib/structs/assembly.ts:32-48]()

## Il2Cpp.Thread Abstraction

The `Thread` class manages IL2CPP thread operations and provides both native thread properties and managed thread object access.

| Property | Implementation | Platform Handling |
|----------|---------------|-------------------|
| `id` | `internal.thread_id` + offset calculation | POSIX vs Windows |
| `managedId` | `object.get_ManagedThreadId()` | Cross-platform |
| `isFinalizer` | `!threadIsVm(this)` | Native function |
| `internal` | `object.internal_thread` fallback | Version compatibility |

```mermaid
graph TB
    THREAD_HANDLE["Thread<br/>NativePointer"]
    
    subgraph "Native Properties"
        THREAD_ID["id: number<br/>Platform-specific calculation"]
        IS_FINALIZER["isFinalizer: boolean<br/>!threadIsVm(this)"]
        STATIC_DATA["staticData: NativePointer<br/>internal.static_data"]
    end
    
    subgraph "Managed Properties"  
        MANAGED_ID["managedId: number<br/>object.get_ManagedThreadId()"]
        THREAD_OBJECT["object: Il2Cpp.Object<br/>new Il2Cpp.Object(this)"]
        INTERNAL_OBJ["internal: Il2Cpp.Object<br/>object.internal_thread"]
    end
    
    subgraph "Operations"
        DETACH["detach()<br/>threadDetach(this)"]
        SCHEDULE["schedule(block)<br/>SynchronizationContext.Post"]
    end
    
    THREAD_HANDLE --> THREAD_ID
    THREAD_HANDLE --> IS_FINALIZER
    THREAD_HANDLE --> STATIC_DATA
    THREAD_HANDLE --> MANAGED_ID
    THREAD_HANDLE --> THREAD_OBJECT
    THREAD_HANDLE --> INTERNAL_OBJ
    
    THREAD_HANDLE --> DETACH
    THREAD_HANDLE --> SCHEDULE
```

The Thread class implements platform-specific ID resolution and sophisticated scheduling through Unity's SynchronizationContext, with fallback to Frida's `Process.runOnThread`.

Sources: [lib/structs/thread.ts:3-27](), [lib/structs/thread.ts:78-117](), [lib/structs/thread.ts:133-181]()

## Il2Cpp.Type Abstraction

The `Type` class provides comprehensive type system integration with IL2CPP's type metadata and enum classification system.

```mermaid
graph TB
    TYPE_HANDLE["Type<br/>NativePointer"]
    
    subgraph "Type Classification"
        ENUM_VALUE["enumValue: number<br/>typeGetTypeEnum(this)"]
        TYPE_ENUM["Type.Enum<br/>Static enum mapping"]
        IS_PRIMITIVE["isPrimitive: boolean<br/>Switch on enumValue"]
        IS_BYREF["isByReference: boolean<br/>name.endsWith('&')"]
    end
    
    subgraph "Type Properties"
        TYPE_NAME["name: string<br/>typeGetName(this)"]
        TYPE_CLASS["class: Il2Cpp.Class<br/>typeGetClass(this)"]
        TYPE_OBJECT["object: Il2Cpp.Object<br/>typeGetObject(this)"]
        FRIDA_ALIAS["fridaAlias: NativeCallbackArgumentType<br/>Complex mapping logic"]
    end
    
    subgraph "Static Enum Values"
        PRIMITIVES["VOID, BOOLEAN, CHAR<br/>BYTE, SHORT, INT, LONG<br/>FLOAT, DOUBLE"]
        COMPLEX["VALUE_TYPE, OBJECT<br/>STRING, CLASS, ARRAY<br/>GENERIC_INSTANCE"]
        SPECIAL["VAR, MVAR<br/>POINTER, NINT, NUINT"]
    end
    
    TYPE_HANDLE --> ENUM_VALUE
    TYPE_HANDLE --> TYPE_NAME
    TYPE_HANDLE --> TYPE_CLASS
    TYPE_HANDLE --> TYPE_OBJECT
    TYPE_HANDLE --> FRIDA_ALIAS
    
    ENUM_VALUE --> TYPE_ENUM
    TYPE_ENUM --> PRIMITIVES
    TYPE_ENUM --> COMPLEX
    TYPE_ENUM --> SPECIAL
    
    ENUM_VALUE --> IS_PRIMITIVE
    TYPE_NAME --> IS_BYREF
```

The Type class features a sophisticated `Type.Enum` static property that maps IL2CPP type enumeration values to actual type instances, enabling type classification and Frida type alias generation.

Sources: [lib/structs/type.ts:5-44](), [lib/structs/type.ts:46-161](), [lib/structs/type.ts:53-107]()

## Integration and Usage Patterns

The native structure abstractions work together through consistent patterns:

### Export Function Resolution
All abstractions depend on `Il2Cpp.exports` functions being properly resolved during initialization. When exports are missing, the system provides detailed error messages and fallback mechanisms.

### Lazy Property Evaluation  
Properties decorated with `@lazy` are computed once and cached, reducing overhead for expensive operations like native function calls and object traversals.

### Object Bridging
Most native structures provide an `.object` property that bridges to their managed representation, enabling method invocation and field access through the IL2CPP object system.

### Memory Management
The `@recycle` decorator on classes like `Assembly` and `Type` enables object pooling to reduce garbage collection pressure during intensive operations.

Sources: [lib/exports.ts:529-550](), [lib/structs/assembly.ts:2](), [lib/structs/type.ts:2]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [cli/.npmignore](cli/.npmignore)
- [cli/src/__init__.py](cli/src/__init__.py)
- [cli/src/app.py](cli/src/app.py)
- [cli/src/utils/__init__.py](cli/src/utils/__init__.py)
- [cli/src/utils/app.py](cli/src/utils/app.py)
- [cli/tests/__init__.py](cli/tests/__init__.py)
- [package.json](package.json)

</details>



The Command-Line Interface (CLI) provides a Python wrapper around the core frida-il2cpp-bridge JavaScript module, offering convenient access to IL2CPP inspection and dumping functionality from the command line. The CLI extends Frida's standard tooling with IL2CPP-specific commands and options.

For information about the core JavaScript API that the CLI utilizes, see [Core Architecture](#3). For detailed API reference of the underlying IL2CPP bridge functionality, see [API Reference](#5).

## Architecture Overview

The CLI system is built as a Python application that wraps the core frida-il2cpp-bridge JavaScript module. It follows a command-based architecture where different operations (like `dump`) are implemented as separate command classes.

**CLI Application Architecture**

```mermaid
graph TB
    subgraph "Python CLI Layer"
        MAIN_PY["cli/main.py<br/>Entry Point"]
        APP_PY["FridaIl2CppBridgeApplication<br/>cli/src/app.py"]
        BASE_APP["Application<br/>cli/src/utils/app.py"]
        CMD_BASE["Command<br/>cli/src/utils/app.py"]
    end
    
    subgraph "Frida Integration"
        FRIDA_TOOLS["frida_tools.application<br/>ConsoleApplication"]
        FRIDA_SESSION["Frida Session<br/>Script Management"]
    end
    
    subgraph "Core Module Integration"
        DIST_INDEX["dist/index.js<br/>Main JS Module"]
        DIST_MAP["dist/index.js.map<br/>Source Maps"]
        AGENT_SRC["Command Agent Source<br/>Injected JavaScript"]
    end
    
    subgraph "Target Process"
        IL2CPP_APP["IL2CPP Application<br/>Unity Game/App"]
    end
    
    MAIN_PY --> APP_PY
    APP_PY --> BASE_APP
    BASE_APP --> FRIDA_TOOLS
    APP_PY --> CMD_BASE
    
    APP_PY --> FRIDA_SESSION
    FRIDA_SESSION --> DIST_INDEX
    FRIDA_SESSION --> DIST_MAP
    FRIDA_SESSION --> AGENT_SRC
    
    FRIDA_SESSION --> IL2CPP_APP
```

Sources: [cli/src/app.py:1-141](), [cli/src/utils/app.py:1-76](), [package.json:33-35]()

## Entry Point and Installation

The CLI is installed as an npm binary and can be invoked through npm's execution mechanisms. The entry point is defined in `package.json` and points to a Python script.

**CLI Entry Point Configuration**

```mermaid
graph LR
    NPM_BIN["package.json<br/>bin.frida-il2cpp-bridge"]
    MAIN_PY["cli/main.py<br/>Python Entry Point"]
    NPX_CMD["npx frida-il2cpp-bridge"]
    NPM_EXEC["npm exec frida-il2cpp-bridge"]
    
    NPM_BIN --> MAIN_PY
    NPX_CMD --> NPM_BIN
    NPM_EXEC --> NPM_BIN
```

The CLI can be invoked using either:
- `npx frida-il2cpp-bridge --help`
- `npm exec frida-il2cpp-bridge -- --help`

Sources: [package.json:33-35](), [README.md:30-40]()

## Command Architecture

The CLI uses a command pattern where different operations are implemented as separate command classes that inherit from `FridaIl2CppBridgeCommand`. Each command defines its own argument parser, agent source code, and message handlers.

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `Application` | Base application framework with argument parsing | [cli/src/utils/app.py:9-44]() |
| `Command` | Abstract base class for CLI commands | [cli/src/utils/app.py:45-76]() |
| `FridaIl2CppBridgeApplication` | Main CLI application extending Frida's ConsoleApplication | [cli/src/app.py:14-134]() |
| `FridaIl2CppBridgeCommand` | Base class for IL2CPP-specific commands | [cli/src/app.py:136-141]() |

**Command Registration and Execution Flow**

```mermaid
sequenceDiagram
    participant CLI as "CLI Entry Point"
    participant APP as "FridaIl2CppBridgeApplication"
    participant CMD as "Command Instance"
    participant FRIDA as "Frida Session"
    participant TARGET as "Target Process"
    
    CLI->>APP: Initialize with command classes
    APP->>APP: Parse arguments and options
    APP->>APP: Create Frida session
    APP->>CMD: Get agent_src property
    CMD->>APP: Return JavaScript code
    APP->>FRIDA: Create script with agent source
    FRIDA->>TARGET: Inject and execute script
    TARGET->>FRIDA: Send messages back
    FRIDA->>APP: Forward messages
    APP->>CMD: Call on_send() or on_exit()
    CMD->>APP: Process and output results
```

Sources: [cli/src/app.py:19-25](), [cli/src/app.py:63-86](), [cli/src/utils/app.py:17-23]()

## IL2CPP-Specific Options

The CLI provides several IL2CPP-specific command-line options that configure the underlying JavaScript module before execution.

| Option | Purpose | Implementation |
|--------|---------|----------------|
| `--unity-version` | Override Unity version detection | Sets `globalThis.IL2CPP_UNITY_VERSION` |
| `--module-name` | Override IL2CPP module name detection | Sets `globalThis.IL2CPP_MODULE_NAME` |
| `--script-prelude` | Execute custom JavaScript before command | Injects file contents into script |

These options are processed in the `_script_prelude()` method and injected as global variables into the JavaScript execution context.

Sources: [cli/src/app.py:42-58](), [cli/src/app.py:123-131]()

## Script Loading and Integration

The CLI loads the core frida-il2cpp-bridge JavaScript module and integrates it with command-specific agent code. The loading process includes source map registration for debugging support.

**Script Loading Process**

```mermaid
graph TD
    PRELUDE_START["_script_prelude() called"]
    LOAD_INDEX["Load dist/index.js<br/>Core module"]
    LOAD_SOURCEMAP["Load dist/index.js.map<br/>Debug information"]
    SET_GLOBALS["Set IL2CPP global variables<br/>Unity version, module name"]
    LOAD_CUSTOM["Load custom script prelude<br/>If --script-prelude specified"]
    GET_AGENT["Get command agent_src<br/>Command-specific JavaScript"]
    CREATE_SCRIPT["Create Frida script<br/>Prelude + Agent source"]
    INJECT_SCRIPT["Inject into target process"]
    
    PRELUDE_START --> LOAD_INDEX
    LOAD_INDEX --> LOAD_SOURCEMAP
    LOAD_SOURCEMAP --> SET_GLOBALS
    SET_GLOBALS --> LOAD_CUSTOM
    LOAD_CUSTOM --> GET_AGENT
    GET_AGENT --> CREATE_SCRIPT
    CREATE_SCRIPT --> INJECT_SCRIPT
```

The script loading combines several components:
1. The main frida-il2cpp-bridge module (`dist/index.js`)
2. Source map registration for debugging
3. Global variable configuration
4. Optional custom prelude script
5. Command-specific agent source code

Sources: [cli/src/app.py:114-133](), [cli/src/app.py:67-82]()

## Message Processing

The CLI processes messages sent from the injected JavaScript agent using a structured message format. Different message types trigger different behaviors in the application.

| Message Action | Purpose | Handler |
|----------------|---------|---------|
| `"init"` | IL2CPP module initialization complete | Updates status with module information |
| `"exit"` | Command execution finished | Calls command's `on_exit()` method |
| `None` | Regular command data | Calls command's `on_send()` method |

**Message Processing Flow**

```mermaid
graph TD
    SCRIPT_MSG["Script Message Received"]
    CHECK_TYPE{"Message Type?"}
    CHECK_ACTION{"Payload Action?"}
    
    INIT_HANDLER["Handle 'init'<br/>Update status with IL2CPP info"]
    EXIT_HANDLER["Handle 'exit'<br/>Call command.on_exit()"]
    SEND_HANDLER["Handle data<br/>Call command.on_send()"]
    ERROR_HANDLER["Handle error<br/>Log and exit"]
    
    SCRIPT_MSG --> CHECK_TYPE
    CHECK_TYPE -->|"send"| CHECK_ACTION
    CHECK_TYPE -->|"error"| ERROR_HANDLER
    
    CHECK_ACTION -->|"init"| INIT_HANDLER
    CHECK_ACTION -->|"exit"| EXIT_HANDLER
    CHECK_ACTION -->|None| SEND_HANDLER
    
    INIT_HANDLER --> |Continue| SEND_HANDLER
    EXIT_HANDLER --> |"Exit(0)"| SCRIPT_MSG
    ERROR_HANDLER --> |"Exit(1)"| SCRIPT_MSG
```

The initialization message includes important metadata about the target application:
- Application identifier and version
- Unity version detection results
- IL2CPP module loading time

Sources: [cli/src/app.py:94-112](), [cli/src/app.py:97-102]()

## Dump Command Example

The `dump` command serves as the primary example of CLI functionality, providing comprehensive IL2CPP application analysis and C# code generation. From the README, we can see it supports extensive customization options for output format and code style.

**Dump Command Options**

| Option Category | Options | Purpose |
|-----------------|---------|---------|
| Output Control | `--out-dir`, `--cs-output` | Control where and how output is generated |
| Code Style | `--no-namespaces`, `--flatten-nested-classes` | Customize C# code structure |
| Type Handling | `--enums-as-structs`, `--no-type-keywords` | Control type representation |
| Formatting | `--indentation-size`, `--actual-constructor-names` | Control code formatting |

Example usage from the README:
```bash
npm exec frida-il2cpp-bridge -- -f com.example.application dump --out-dir dumps
```

This command will:
1. Spawn the target application (`com.example.application`)
2. Initialize the IL2CPP bridge
3. Dump all assemblies and classes
4. Generate C# code representations
5. Save results to the specified directory

Sources: [README.md:44-77](), [README.md:82-88]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/exports.ts](lib/exports.ts)
- [lib/structs/assembly.ts](lib/structs/assembly.ts)
- [lib/structs/thread.ts](lib/structs/thread.ts)
- [lib/structs/type.ts](lib/structs/type.ts)
- [test/agent/src/index.ts](test/agent/src/index.ts)

</details>



This page provides comprehensive documentation for the frida-il2cpp-bridge API. It covers all the primary classes, methods, and interfaces available when using the library to interact with IL2CPP runtime applications. 

For detailed usage examples and patterns, see [Examples & Usage Patterns](#6). For information about the underlying IL2CPP type system internals, see [IL2CPP Type System Deep Dive](#8).

## Core API Architecture

The frida-il2cpp-bridge API is built around a hierarchical structure that mirrors the IL2CPP runtime organization. All interactions begin with `Il2Cpp.perform()` and flow through domain → assemblies → images → classes → members.

### API Entry Point and Structure

```mermaid
graph TD
    PERFORM["Il2Cpp.perform()"]
    DOMAIN["Il2Cpp.domain"]
    ASSEMBLIES["Il2Cpp.Assembly[]"]
    IMAGES["Il2Cpp.Image"]
    CLASSES["Il2Cpp.Class"]
    MEMBERS["Methods & Fields"]
    OBJECTS["Il2Cpp.Object"]
    
    PERFORM --> DOMAIN
    DOMAIN --> ASSEMBLIES
    ASSEMBLIES --> IMAGES
    IMAGES --> CLASSES
    CLASSES --> MEMBERS
    CLASSES --> OBJECTS
    
    CORLIB["Il2Cpp.corlib"]
    DOMAIN -.-> CORLIB
    
    THREADING["Il2Cpp.Thread"]
    CURRENT["Il2Cpp.currentThread"]
    MAIN["Il2Cpp.mainThread"]
    ATTACHED["Il2Cpp.attachedThreads"]
    
    PERFORM --> THREADING
    THREADING --> CURRENT
    THREADING --> MAIN
    THREADING --> ATTACHED
    
    UTILITIES["Utility Functions"]
    STRING_UTIL["Il2Cpp.string()"]
    ARRAY_UTIL["Il2Cpp.array()"]
    BOXED_UTIL["Il2Cpp.boxed()"]
    REF_UTIL["Il2Cpp.reference()"]
    
    PERFORM --> UTILITIES
    UTILITIES --> STRING_UTIL
    UTILITIES --> ARRAY_UTIL
    UTILITIES --> BOXED_UTIL
    UTILITIES --> REF_UTIL
```

**Sources:** [test/agent/src/index.ts:5-576](), [lib/structs/assembly.ts:1-51](), [lib/structs/thread.ts:133-182]()

### Native Exports Integration

The high-level API abstractions are built on top of native IL2CPP C function exports. This diagram shows how the main API classes correspond to underlying native functions:

```mermaid
graph LR
    subgraph "High-Level API"
        DOMAIN_API["Il2Cpp.Domain"]
        ASSEMBLY_API["Il2Cpp.Assembly"]
        IMAGE_API["Il2Cpp.Image"]
        CLASS_API["Il2Cpp.Class"]
        METHOD_API["Il2Cpp.Method"]
        FIELD_API["Il2Cpp.Field"]
        OBJECT_API["Il2Cpp.Object"]
        TYPE_API["Il2Cpp.Type"]
        THREAD_API["Il2Cpp.Thread"]
    end
    
    subgraph "Native Exports (Il2Cpp.exports)"
        DOMAIN_EXPORTS["domainGet<br/>domainGetAssemblies"]
        ASSEMBLY_EXPORTS["assemblyGetImage"]
        IMAGE_EXPORTS["imageGetAssembly<br/>imageGetClass<br/>imageGetClassCount"]
        CLASS_EXPORTS["classFromName<br/>classGetMethods<br/>classGetFields<br/>classGetParent"]
        METHOD_EXPORTS["methodGetName<br/>methodGetClass<br/>methodGetParameters"]
        FIELD_EXPORTS["fieldGetName<br/>fieldGetType<br/>fieldGetOffset"]
        OBJECT_EXPORTS["objectNew<br/>objectGetClass<br/>objectGetSize"]
        TYPE_EXPORTS["typeGetClass<br/>typeGetName<br/>typeEquals"]
        THREAD_EXPORTS["threadGetCurrent<br/>threadAttach<br/>threadDetach"]
    end
    
    DOMAIN_API --> DOMAIN_EXPORTS
    ASSEMBLY_API --> ASSEMBLY_EXPORTS
    IMAGE_API --> IMAGE_EXPORTS
    CLASS_API --> CLASS_EXPORTS
    METHOD_API --> METHOD_EXPORTS
    FIELD_API --> FIELD_EXPORTS
    OBJECT_API --> OBJECT_EXPORTS
    TYPE_API --> TYPE_EXPORTS
    THREAD_API --> THREAD_EXPORTS
```

**Sources:** [lib/exports.ts:29-521](), [lib/structs/assembly.ts:4-30](), [lib/structs/thread.ts:2-131](), [lib/structs/type.ts:46-175]()

## Core API Components

### Entry Point
- **`Il2Cpp.perform(callback)`** - The main entry point for all IL2CPP operations. Ensures proper runtime initialization and threading context.

### Runtime Metadata
- **`Il2Cpp.unityVersion`** - Detected Unity version string
- **`Il2Cpp.application`** - Application metadata (identifier, version)
- **`Il2Cpp.module`** - The loaded IL2CPP native module

### Domain and Assembly Management
For detailed coverage of domain and assembly operations, see [IL2CPP Domain & Assembly](#5.1).

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Il2Cpp.domain` | Application domain singleton | `.assemblies`, `.tryAssembly()`, `.assembly()` |
| `Il2Cpp.Assembly` | Loaded assembly wrapper | `.name`, `.image`, `.object` |
| `Il2Cpp.Image` | Assembly image (metadata) | `.classes`, `.tryClass()`, `.class()`, `.classCount` |
| `Il2Cpp.corlib` | Core library shortcut | Direct access to `mscorlib` image |

### Type System
For comprehensive type system documentation, see [Classes & Types](#5.2).

| Component | Purpose | Key Properties |
|-----------|---------|----------------|
| `Il2Cpp.Class` | Type definition | `.name`, `.namespace`, `.methods`, `.fields`, `.parent` |
| `Il2Cpp.Type` | Type metadata | `.class`, `.name`, `.isPrimitive`, `.isByReference` |
| `Il2Cpp.Type.Enum` | IL2CPP type enumeration | `VOID`, `BOOLEAN`, `INT`, `STRING`, `OBJECT`, etc. |

### Member Introspection
For complete member introspection coverage, see [Methods & Fields](#5.3).

| Component | Purpose | Key Operations |
|-----------|---------|----------------|
| `Il2Cpp.Method` | Method definition | `.invoke()`, `.overload()`, `.inflate()` |
| `Il2Cpp.Field` | Field definition | `.value` getter/setter, `.type`, `.isStatic` |
| `Il2Cpp.Parameter` | Method parameter | `.name`, `.type`, `.position` |

### Runtime Objects
For detailed object manipulation documentation, see [Objects & Instances](#5.4).

| Component | Purpose | Key Operations |
|-----------|---------|----------------|
| `Il2Cpp.Object` | Runtime instance | `.method()`, `.field()`, `.class`, `.base` |
| `Il2Cpp.ValueType` | Value type wrapper | `.box()`, `.unbox()` |

### Specialized Object Types
For array and string specific operations, see [Arrays & Strings](#5.5).

| Component | Purpose | Key Operations |
|-----------|---------|----------------|
| `Il2Cpp.String` | String objects | `.content`, `.length` |
| `Il2Cpp.Array<T>` | Array objects | `.get()`, `.set()`, `.length` |

### Threading Support
For complete threading documentation, see [Thread Management](#5.6).

| Component | Purpose | Key Properties |
|-----------|---------|----------------|
| `Il2Cpp.Thread` | Thread wrapper | `.id`, `.managedId`, `.schedule()` |
| `Il2Cpp.currentThread` | Current thread | Direct access to active thread |
| `Il2Cpp.attachedThreads` | All attached threads | Array of all IL2CPP threads |

## Utility Functions

### Object Creation
- **`Il2Cpp.string(content)`** - Creates IL2CPP string objects
- **`Il2Cpp.array<T>(elementClass, elements)`** - Creates typed arrays
- **`Il2Cpp.boxed(value, type?)`** - Boxes primitive values into objects
- **`Il2Cpp.reference(valueType)`** - Creates references to value types

### Common Usage Pattern

```typescript
Il2Cpp.perform(() => {
    // Access assemblies
    const gameAssembly = Il2Cpp.domain.assembly("GameAssembly");
    
    // Get classes
    const myClass = gameAssembly.image.class("MyNamespace.MyClass");
    
    // Create instances
    const instance = myClass.new();
    
    // Call methods
    const result = instance.method("MyMethod").invoke(arg1, arg2);
    
    // Access fields
    const fieldValue = instance.field("myField").value;
    instance.field("myField").value = newValue;
});
```

**Sources:** [test/agent/src/index.ts:5-8](), [test/agent/src/index.ts:22-43](), [test/agent/src/index.ts:264-282](), [test/agent/src/index.ts:284-293](), [test/agent/src/index.ts:308-346]()

---

# Page: IL2CPP Domain & Assembly

# IL2CPP Domain & Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/agent/src/index.ts](test/agent/src/index.ts)

</details>



This page documents the `Il2Cpp.Domain`, `Il2Cpp.Assembly`, and `Il2Cpp.Image` classes, which provide the foundational layer for accessing IL2CPP runtime metadata. These classes represent the hierarchical structure of IL2CPP applications: domains contain assemblies, assemblies contain images, and images contain classes.

For information about classes and types within assemblies, see [Classes & Types](#5.2). For object instantiation and manipulation, see [Objects & Instances](#5.4).

## IL2CPP Domain Structure

The IL2CPP domain represents the application domain containing all loaded assemblies. The frida-il2cpp-bridge provides access to the domain through `Il2Cpp.domain`, which serves as the entry point for assembly discovery and access.

```mermaid
graph TD
    Il2CppDomain["Il2Cpp.domain"] --> DomainHandle["handle: NativePointer"]
    Il2CppDomain --> DomainAssemblies["assemblies: Il2Cpp.Assembly[]"]  
    Il2CppDomain --> DomainObject["object: Il2Cpp.Object"]
    Il2CppDomain --> TryAssembly["tryAssembly(name): Il2Cpp.Assembly | null"]
    Il2CppDomain --> GetAssembly["assembly(name): Il2Cpp.Assembly"]
    
    DomainAssemblies --> Assembly1["mscorlib"]
    DomainAssemblies --> Assembly2["GameAssembly"] 
    DomainAssemblies --> Assembly3["other assemblies..."]
```

*Sources: [test/agent/src/index.ts:22-42]()*

### Domain Properties and Methods

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `handle` | `NativePointer` | Native handle to the IL2CPP domain structure |
| `assemblies` | `Il2Cpp.Assembly[]` | Array of all loaded assemblies |
| `object` | `Il2Cpp.Object` | Managed `System.AppDomain` object instance |
| `tryAssembly(name)` | `Il2Cpp.Assembly \| null` | Attempts to find assembly by name, returns null if not found |
| `assembly(name)` | `Il2Cpp.Assembly` | Gets assembly by name, throws if not found |

## Assembly and Image Relationship

Each `Il2Cpp.Assembly` contains an `Il2Cpp.Image` that holds the actual type metadata. The assembly represents the .NET assembly concept, while the image contains the classes and type definitions.

```mermaid
graph LR
    subgraph "Assembly Layer"
        Assembly["Il2Cpp.Assembly"] --> AssemblyName["name: string"]
        Assembly --> AssemblyImage["image: Il2Cpp.Image"]
        Assembly --> AssemblyObject["object: Il2Cpp.Object"]
    end
    
    subgraph "Image Layer"  
        Image["Il2Cpp.Image"] --> ImageName["name: string"]
        Image --> ImageAssembly["assembly: Il2Cpp.Assembly"]
        Image --> ImageClasses["classes: Il2Cpp.Class[]"]
        Image --> ImageClassCount["classCount: number"]
        Image --> TryClass["tryClass(name): Il2Cpp.Class | null"]
        Image --> GetClass["class(name): Il2Cpp.Class"]
    end
    
    AssemblyImage --> Image
    ImageAssembly --> Assembly
```

*Sources: [test/agent/src/index.ts:44-87]()*

### Assembly Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `string` | Assembly name (e.g., "mscorlib") |
| `image` | `Il2Cpp.Image` | Associated image containing type metadata |
| `object` | `Il2Cpp.Object` | Managed `System.Reflection.Assembly` object |

### Image Properties and Methods

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `name` | `string` | Image filename (e.g., "mscorlib.dll") |
| `assembly` | `Il2Cpp.Assembly` | Parent assembly |
| `classes` | `Il2Cpp.Class[]` | Array of all classes in the image |
| `classCount` | `number` | Total number of classes |
| `tryClass(name)` | `Il2Cpp.Class \| null` | Attempts to find class by name, returns null if not found |
| `class(name)` | `Il2Cpp.Class` | Gets class by name, throws if not found |

## Core Library Shorthand

The frida-il2cpp-bridge provides `Il2Cpp.corlib` as a convenient shorthand for accessing the core library image:

```mermaid
graph TD
    Il2CppCorlib["Il2Cpp.corlib"] --> CoreLibShorthand["Shorthand for Il2Cpp.domain.assembly('mscorlib').image"]
    CoreLibShorthand --> SystemString["class('System.String')"]
    CoreLibShorthand --> SystemObject["class('System.Object')"]
    CoreLibShorthand --> SystemInt32["class('System.Int32')"]
    CoreLibShorthand --> OtherCoreTypes["other core types..."]
```

*Sources: [test/agent/src/index.ts:56-58]()*

## Typical Usage Patterns

### Assembly Discovery and Access

The most common pattern is to access assemblies by name and then navigate to their classes:

```typescript
// Get assembly by name with error handling
const mscorlib = Il2Cpp.domain.tryAssembly("mscorlib");
if (mscorlib) {
    const stringClass = mscorlib.image.class("System.String");
}

// Direct access (throws if not found)
const gameAssembly = Il2Cpp.domain.assembly("GameAssembly");
const customClass = gameAssembly.image.class("MyCustomClass");

// Using corlib shorthand
const objectClass = Il2Cpp.corlib.class("System.Object");
```

### Assembly Enumeration

```typescript
// List all loaded assemblies
Il2Cpp.domain.assemblies.forEach(assembly => {
    console.log(`Assembly: ${assembly.name}`);
    console.log(`Classes: ${assembly.image.classCount}`);
});
```

*Sources: [test/agent/src/index.ts:26-28, 34-42, 75-82]()*

## Domain-Assembly-Image Hierarchy

The complete hierarchy shows how IL2CPP organizes runtime metadata:

```mermaid
graph TD
    subgraph "Il2Cpp Runtime"
        Domain["Il2Cpp.domain<br/>Application Domain"]
    end
    
    subgraph "Assembly Level"
        MscorlibAssembly["mscorlib Assembly"]
        GameAssembly["GameAssembly Assembly"]
        OtherAssemblies["Other Assemblies..."]
    end
    
    subgraph "Image Level"
        MscorlibImage["mscorlib.dll Image<br/>(Il2Cpp.corlib shorthand)"]
        GameImage["GameAssembly Image"]
        OtherImages["Other Images..."]
    end
    
    subgraph "Class Level"
        SystemClasses["System.String<br/>System.Object<br/>System.Int32<br/>..."]
        GameClasses["Custom Game Classes"]
        OtherClasses["Other Classes..."]
    end
    
    Domain --> MscorlibAssembly
    Domain --> GameAssembly
    Domain --> OtherAssemblies
    
    MscorlibAssembly --> MscorlibImage
    GameAssembly --> GameImage
    OtherAssemblies --> OtherImages
    
    MscorlibImage --> SystemClasses
    GameImage --> GameClasses
    OtherImages --> OtherClasses
```

This hierarchy enables systematic navigation from the application domain down to individual classes, providing the foundation for all IL2CPP runtime introspection and manipulation operations.

*Sources: [test/agent/src/index.ts:22-87]()*

---

# Page: Classes & Types

# Classes & Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/agent/src/index.ts](test/agent/src/index.ts)

</details>



This document covers the Il2Cpp.Class and Il2Cpp.Type systems within frida-il2cpp-bridge, which provide runtime access to IL2CPP class definitions and type information. These APIs enable introspection of class hierarchies, generic type inflation, and type relationship navigation.

For information about object instances and runtime manipulation, see [Objects & Instances](#5.4). For details on methods and fields belonging to classes, see [Methods & Fields](#5.3).

## Il2Cpp.Class Fundamentals

The `Il2Cpp.Class` represents an IL2CPP class definition and provides access to its metadata, relationships, and capabilities. Classes are obtained through images and can be used to create instances, inspect members, and navigate type hierarchies.

### Class Identification

Each class has identifying properties that locate it within the type system:

| Property | Description | Example |
|----------|-------------|---------|
| `name` | Simple class name without namespace | `"String"` |
| `namespace` | Namespace containing the class | `"System"` |
| `fullName` | Complete qualified name | `"System.String"` |
| `assemblyName` | Name of containing assembly | `"mscorlib"` |

```mermaid
graph TB
    subgraph "Assembly Structure"
        ASM["Il2Cpp.Assembly<br/>name: 'mscorlib'"]
        IMG["Il2Cpp.Image<br/>name: 'mscorlib.dll'"]
        CLS["Il2Cpp.Class<br/>fullName: 'System.String'"]
    end
    
    subgraph "Class Properties"
        NAME["name: 'String'"]
        NS["namespace: 'System'"]
        FULL["fullName: 'System.String'"]
        ASM_NAME["assemblyName: 'mscorlib'"]
    end
    
    ASM --> IMG
    IMG --> CLS
    CLS --> NAME
    CLS --> NS  
    CLS --> FULL
    CLS --> ASM_NAME
```

Sources: [test/agent/src/index.ts:110-125]()

### Class Type Properties

Classes expose boolean properties that identify their fundamental characteristics:

```mermaid
graph LR
    subgraph "Type Classification"
        CLS["Il2Cpp.Class"]
        
        ABSTRACT["isAbstract<br/>Interfaces, abstract classes"]
        ENUM["isEnum<br/>Enumeration types"]
        VALUE["isValueType<br/>Structs, primitives, enums"]
        GENERIC["isGeneric<br/>Generic type definitions"]
        INFLATED["isInflated<br/>Constructed generic types"]
        INTERFACE["isInterface<br/>Interface definitions"]
    end
    
    CLS --> ABSTRACT
    CLS --> ENUM
    CLS --> VALUE
    CLS --> GENERIC
    CLS --> INFLATED
    CLS --> INTERFACE
```

Sources: [test/agent/src/index.ts:155-198]()

## Il2Cpp.Type System

The `Il2Cpp.Type` represents type information and provides the bridge between classes and the IL2CPP type system. Each class has an associated type accessible through the `type` property.

### Type Enumeration Values

Types have enumeration values that classify their role in the type system, particularly important for generic parameters:

| Enum Value | Usage | Description |
|------------|-------|-------------|
| `Il2Cpp.Type.Enum.VAR` | Generic class parameters | `T` in `List<T>` |
| `Il2Cpp.Type.Enum.MVAR` | Generic method parameters | `T` in `Method<T>()` |

```mermaid
graph TB
    subgraph "Generic Parameter Classification"
        CLASS_GENERIC["Class Generic Parameter<br/>List&lt;T&gt;"]
        METHOD_GENERIC["Method Generic Parameter<br/>Method&lt;T&gt;()"]
        
        VAR["Type.Enum.VAR<br/>Class-level generics"]
        MVAR["Type.Enum.MVAR<br/>Method-level generics"]
    end
    
    CLASS_GENERIC --> VAR
    METHOD_GENERIC --> MVAR
```

Sources: [test/agent/src/index.ts:243-262]()

## Generic Type Handling

Generic types in IL2CPP require special handling through inflation to create concrete types from generic definitions.

### Generic Type Inflation

The `inflate()` method creates concrete generic types by providing type arguments:

```mermaid
graph LR
    subgraph "Generic Inflation Process"
        GENERIC_DEF["Generic Definition<br/>List&lt;T&gt;<br/>isGeneric: true<br/>isInflated: false"]
        
        INFLATE["inflate(Il2Cpp.Class)"]
        
        CONCRETE["Concrete Type<br/>List&lt;System.String&gt;<br/>isGeneric: false<br/>isInflated: true"]
        
        GENERIC_CLASS["genericClass<br/>points back to definition"]
    end
    
    GENERIC_DEF --> INFLATE
    INFLATE --> CONCRETE
    CONCRETE --> GENERIC_CLASS
    GENERIC_CLASS --> GENERIC_DEF
```

Sources: [test/agent/src/index.ts:179-191]()

### Generic Parameter Access

Generic type definitions expose their parameters through the `generics` array:

```mermaid
graph TB
    subgraph "Generic Structure"
        LIST_DEF["System.Collections.Generic.List&lt;T&gt;"]
        GENERICS["generics[0]"]
        TYPE_T["Il2Cpp.Type<br/>enumValue: VAR"]
        
        ACTION_DEF["System.Action&lt;T1,T2&gt;"]
        GEN_ARRAY["generics[]"]
        TYPE_T1["generics[0]: VAR"]
        TYPE_T2["generics[1]: VAR"]
    end
    
    LIST_DEF --> GENERICS
    GENERICS --> TYPE_T
    
    ACTION_DEF --> GEN_ARRAY
    GEN_ARRAY --> TYPE_T1
    GEN_ARRAY --> TYPE_T2
```

Sources: [test/agent/src/index.ts:244-251]()

## Class Relationships and Hierarchies

IL2CPP classes form complex relationship networks through inheritance, nesting, and type derivation.

### Inheritance Hierarchy

Classes maintain references to their position in the inheritance hierarchy:

```mermaid
graph TB
    subgraph "Inheritance Navigation"
        CHILD["Child Class"]
        PARENT["parent<br/>Direct base class"]
        GRANDPARENT["parent.parent<br/>Ancestor chain"]
        
        HIERARCHY["hierarchy()<br/>Iterator over ancestors"]
        
        BASE_TYPE["baseType<br/>Il2Cpp.Type of parent"]
        
        DECLARING["declaringClass<br/>For nested types"]
    end
    
    CHILD --> PARENT
    PARENT --> GRANDPARENT
    CHILD --> HIERARCHY
    CHILD --> BASE_TYPE
    CHILD --> DECLARING
```

Sources: [test/agent/src/index.ts:143-153](), [test/agent/src/index.ts:200-203](), [test/agent/src/index.ts:231-241]()

### Derived Type Creation

Classes can generate related types for arrays, pointers, and references:

```mermaid
graph LR
    subgraph "Type Derivation"
        BASE["Base Class<br/>System.Boolean"]
        
        ARRAY["arrayClass<br/>Boolean[]"]
        ARRAY2["arrayClass.arrayClass<br/>Boolean[][]"]
        
        POINTER["pointerClass<br/>Boolean*"]
        POINTER2["pointerClass.pointerClass<br/>Boolean**"]
        
        ELEMENT["elementClass<br/>Reverse operation"]
    end
    
    BASE --> ARRAY
    ARRAY --> ARRAY2
    BASE --> POINTER
    POINTER --> POINTER2
    ARRAY --> ELEMENT
    ELEMENT --> BASE
```

Sources: [test/agent/src/index.ts:205-229]()

## Size and Memory Layout

Classes provide information about their memory layout and size requirements:

| Property | Description | Usage |
|----------|-------------|-------|
| `actualInstanceSize` | Total size including header | Object allocation |
| `arrayElementSize` | Size per array element | Array indexing |

```mermaid
graph TB
    subgraph "Memory Layout Information"
        CLASS["Il2Cpp.Class"]
        
        INSTANCE_SIZE["actualInstanceSize<br/>Object header + fields"]
        ELEMENT_SIZE["arrayElementSize<br/>Size in arrays"]
        
        HEADER["Il2Cpp.Object.headerSize<br/>Base object overhead"]
        FIELD_SIZE["Field data size"]
    end
    
    CLASS --> INSTANCE_SIZE
    CLASS --> ELEMENT_SIZE
    INSTANCE_SIZE --> HEADER
    INSTANCE_SIZE --> FIELD_SIZE
```

Sources: [test/agent/src/index.ts:97-108]()

## Class Member Access

Classes provide access to their fields and methods through lookup operations:

### Member Discovery

```mermaid
graph TB
    subgraph "Member Access Patterns"
        CLASS["Il2Cpp.Class"]
        
        TRYFIELD["tryField(name)<br/>Safe lookup"]
        FIELD["field(name)<br/>Throws on failure"]
        
        TRYMETHOD["tryMethod(name, paramCount)<br/>Safe lookup"]
        METHOD["method(name)<br/>Throws on failure"]
        
        STATIC_ONLY["Static members only<br/>on class"]
        INSTANCE_ONLY["Instance members only<br/>on objects"]
    end
    
    CLASS --> TRYFIELD
    CLASS --> FIELD
    CLASS --> TRYMETHOD
    CLASS --> METHOD
    
    CLASS --> STATIC_ONLY
    CLASS --> INSTANCE_ONLY
```

Sources: [test/agent/src/index.ts:348-372]()

This page covered the fundamental class and type introspection capabilities. For working with instances of these classes, see [Objects & Instances](#5.4). For details on invoking methods and accessing fields, see [Methods & Fields](#5.3).

---

# Page: Methods & Fields

# Methods & Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/agent/src/index.ts](test/agent/src/index.ts)

</details>



This document covers the `Il2Cpp.Method` and `Il2Cpp.Field` APIs for runtime introspection and manipulation of IL2CPP method and field members. These APIs provide the core functionality for discovering, invoking, and accessing class members at runtime.

For information about class and type definitions, see [Classes & Types](#5.2). For object instance manipulation, see [Objects & Instances](#5.4).

## Method Resolution and Invocation

The frida-il2cpp-bridge provides comprehensive APIs for method discovery, resolution, and invocation with support for overloading, generics, and inheritance hierarchies.

### Method Lookup Flow

```mermaid
flowchart TD
    A["Il2Cpp.Class"] --> B[".method(name)"]
    A --> C[".tryMethod(name)"]
    
    B --> D["Il2Cpp.Method"]
    C --> E["Il2Cpp.Method | undefined"]
    
    D --> F[".overload(...)"]
    D --> G[".tryOverload(...)"]
    D --> H[".inflate(...)"]
    
    F --> I["Specific Method Overload"]
    G --> J["Method Overload | undefined"]
    H --> K["Generic Method Instance"]
    
    I --> L[".invoke(...)"]
    J --> L
    K --> L
    
    L --> M["Return Value"]
    
    N["Parent Class Lookup"] --> B
    N --> C
    
    O["Static/Instance Filter"] --> B
    O --> C
```

### Core Method APIs

The primary method resolution starts with `Il2Cpp.Class.method()` and `Il2Cpp.Class.tryMethod()`:

| Method | Description | Return Type | Throws on Not Found |
|--------|-------------|-------------|-------------------|
| `.method(name)` | Get method by name | `Il2Cpp.Method` | Yes |
| `.tryMethod(name)` | Try to get method by name | `Il2Cpp.Method \| undefined` | No |
| `.method(name, paramCount)` | Get method by name and parameter count | `Il2Cpp.Method` | Yes |
| `.tryMethod(name, paramCount)` | Try to get method with parameter count | `Il2Cpp.Method \| undefined` | No |

**Sources:** [test/agent/src/index.ts:358-372]()

### Method Overloading

Methods can be resolved to specific overloads using type signatures:

```maid
flowchart LR
    A["Il2Cpp.Method"] --> B[".overload(typeNames...)"]
    A --> C[".tryOverload(typeNames...)"]
    A --> D[".overload(classes...)"]
    A --> E[".tryOverload(classes...)"]
    
    B --> F["Specific Overload"]
    C --> G["Overload | undefined"]
    D --> F
    E --> G
    
    F --> H[".invoke(args...)"]
    G --> H
```

The overload resolution system:
- Searches for the most precise type match possible
- Supports both string type names and `Il2Cpp.Class` instances
- Considers inheritance relationships when matching parameters
- Does not cross static/instance boundaries

**Sources:** [test/agent/src/index.ts:526-575]()

### Generic Method Inflation

Generic methods can be inflated with specific type parameters:

```mermaid
flowchart TD
    A["Generic Method Definition"] --> B[".inflate(type1, type2, ...)"]
    B --> C["Method Generic Instance"]
    C --> D[".invoke(args...)"]
    
    E["Parent Class Lookup"] --> A
    F["Parameter Count Matching"] --> B
    
    G["Il2Cpp.Class instances"] --> B
    H["Type Parameter Validation"] --> B
```

The inflation process:
- Selects methods by generic parameter count
- Looks up methods in parent classes when needed
- Validates type parameter compatibility
- Creates concrete method instances from generic definitions

**Sources:** [test/agent/src/index.ts:501-524]()

## Field Resolution and Access

The field API provides runtime access to both static and instance fields with type-safe value operations.

### Field Access Flow

```mermaid
flowchart TD
    A["Il2Cpp.Class | Il2Cpp.Object"] --> B[".field(name)"]
    A --> C[".tryField(name)"]
    
    B --> D["Il2Cpp.Field"]
    C --> E["Il2Cpp.Field | undefined"]
    
    D --> F[".value (get)"]
    D --> G[".value = x (set)"]
    D --> H[".offset"]
    D --> I[".type"]
    D --> J[".isStatic"]
    
    F --> K["Field Value"]
    G --> L["Set Field Value"]
    H --> M["Field Offset"]
    I --> N["Il2Cpp.Type"]
    J --> O["boolean"]
    
    P["Hierarchy Lookup"] --> B
    P --> C
    Q["Static/Instance Filter"] --> B
    Q --> C
```

### Core Field APIs

Field resolution works similarly to methods but with value access capabilities:

| Method | Description | Return Type | Throws on Not Found |
|--------|-------------|-------------|-------------------|
| `.field(name)` | Get field by name | `Il2Cpp.Field` | Yes |
| `.tryField(name)` | Try to get field by name | `Il2Cpp.Field \| undefined` | No |

Field properties and operations:

| Property/Method | Description | Type |
|-----------------|-------------|------|
| `.value` | Get/set field value | `any` |
| `.offset` | Field offset in bytes | `number` |
| `.type` | Field type information | `Il2Cpp.Type` |
| `.isStatic` | Whether field is static | `boolean` |

**Sources:** [test/agent/src/index.ts:348-356](), [test/agent/src/index.ts:430-470]()

### Static vs Instance Field Access

The field lookup system automatically filters based on the context:

```mermaid
flowchart LR
    A["Il2Cpp.Class"] --> B["Static Fields Only"]
    C["Il2Cpp.Object"] --> D["Instance Fields Only"]
    
    B --> E[".field(name)"]
    D --> E
    
    E --> F["Il2Cpp.Field"]
    F --> G[".isStatic = true/false"]
    
    H["Parent Class Search"] --> E
    I["Field Type Validation"] --> E
```

When called on a class, field lookup returns only static fields. When called on an object instance, it returns only instance fields.

**Sources:** [test/agent/src/index.ts:348-356]()

## Value Type Field Handling

Special considerations apply when working with value type fields:

### Value Type Field Access Patterns

```mermaid
flowchart TD
    A["Value Type Object"] --> B["Boxed State"]
    A --> C["Unboxed State"]
    
    B --> D[".field(name).value"]
    C --> E[".field(name).value"]
    
    D --> F["Direct Value Access"]
    E --> G["Offset-based Access"]
    
    H["Struct Fields"] --> I[".unbox()"]
    I --> J["Direct Memory Access"]
    
    K["Enum Fields"] --> L["'value__' Field"]
    L --> M["Underlying Enum Value"]
```

Key behaviors for value types:
- Boxed structs provide direct field value access
- Unboxed structs require offset-based memory operations  
- Enum fields always include a `value__` field containing the underlying value
- Field offsets are relative to the object header for boxed types

**Sources:** [test/agent/src/index.ts:384-400](), [test/agent/src/index.ts:374-382]()

## Advanced Method and Field Operations

### Inheritance Hierarchy Traversal

Both method and field resolution automatically traverse class hierarchies:

```mermaid
flowchart TD
    A["Current Class"] --> B["Search Members"]
    B --> C{"Found?"}
    C -->|Yes| D["Return Member"]
    C -->|No| E["Parent Class"]
    E --> F{"Has Parent?"}
    F -->|Yes| G["Search Parent"]
    F -->|No| H["Not Found"]
    G --> I{"Found in Parent?"}
    I -->|Yes| D
    I -->|No| J["Next Parent"]
    J --> F
    
    K["Il2Cpp.Object"] --> A
    L["Il2Cpp.Class"] --> A
```

The hierarchy search ensures that inherited members are accessible from derived classes while respecting access modifiers and static/instance boundaries.

### Generic Method Parameter Validation

Generic method inflation includes sophisticated parameter validation:

```mermaid
flowchart LR
    A["Generic Method"] --> B["Parameter Count Check"]
    B --> C["Type Compatibility Check"]
    C --> D["Constraint Validation"]
    D --> E["Method Instance Creation"]
    
    F["Parent Class Methods"] --> A
    G["Overload Resolution"] --> A
    H["Type Parameter Mapping"] --> D
```

The system validates that:
- Generic parameter count matches the method definition  
- Type arguments satisfy generic constraints
- Method signatures remain compatible after inflation
- Parent class generic methods are properly resolved

**Sources:** [test/agent/src/index.ts:501-524]()

---

# Page: Objects & Instances

# Objects & Instances

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/application.ts](lib/application.ts)
- [lib/boxed.ts](lib/boxed.ts)
- [lib/config.ts](lib/config.ts)
- [lib/index.ts](lib/index.ts)
- [lib/module.ts](lib/module.ts)
- [test/agent/src/index.ts](test/agent/src/index.ts)

</details>



This document covers the `Il2Cpp.Object` class and related functionality for creating, manipulating, and inspecting runtime object instances in IL2CPP applications. This includes object instantiation, field and method access, boxing/unboxing of primitives, and navigation of object hierarchies.

For information about class definitions and type introspection, see [Classes & Types](#5.2). For array-specific object operations, see [Arrays & Strings](#5.5).

## Object Creation and Instantiation

The frida-il2cpp-bridge provides two primary mechanisms for creating object instances: `alloc()` for raw allocation and `new()` for full construction with constructor invocation.

### Object Creation Workflow

```mermaid
graph TD
    CLASS["Il2Cpp.Class"] --> ALLOC["class.alloc()"]
    CLASS --> NEW["class.new()"]
    
    ALLOC --> RAW_OBJ["Raw Il2Cpp.Object<br/>(uninitialized)"]
    NEW --> INIT_OBJ["Initialized Il2Cpp.Object<br/>(constructor called)"]
    
    RAW_OBJ --> CTOR["obj.method('.ctor').invoke()"]
    CTOR --> INIT_OBJ
    
    INIT_OBJ --> FIELD_ACCESS["obj.field()"]
    INIT_OBJ --> METHOD_ACCESS["obj.method()"]
    INIT_OBJ --> BASE_ACCESS["obj.base"]
```

**Object Allocation**
- `Il2Cpp.Class.alloc()`: Allocates memory for an object without calling constructors
- `Il2Cpp.Class.new()`: Allocates memory and calls the parameterless constructor
- Manual constructor invocation: `object.method(".ctor").invoke(...args)`

**Sources:** [test/agent/src/index.ts:297-305](), [test/agent/src/index.ts:385-389]()

## Object Field Access

Object instances provide dynamic field access through the `field()` and `tryField()` methods, supporting both instance and static field lookup.

### Field Access Diagram

```mermaid
graph TD
    OBJECT["Il2Cpp.Object"] --> TRY_FIELD["obj.tryField(name)"]
    OBJECT --> GET_FIELD["obj.field(name)"]
    
    TRY_FIELD --> NULL_RESULT["undefined | Il2Cpp.Field"]
    GET_FIELD --> FIELD_RESULT["Il2Cpp.Field"]
    GET_FIELD --> THROW_ERROR["throws error"]
    
    FIELD_RESULT --> GET_VALUE["field.value"]
    FIELD_RESULT --> SET_VALUE["field.value = newValue"]
    
    subgraph "Field Lookup Rules"
        STATIC_IGNORED["Static fields ignored<br/>on object instances"]
        HIERARCHY_SEARCH["Searches class hierarchy"]
    end
```

**Field Access API**
- `obj.tryField(name)`: Returns `Il2Cpp.Field | undefined`, safe lookup
- `obj.field(name)`: Returns `Il2Cpp.Field`, throws if not found
- Field lookup excludes static fields when called on object instances
- Searches the entire class hierarchy for field resolution

**Sources:** [test/agent/src/index.ts:348-356](), [test/agent/src/index.ts:430-469]()

## Object Method Invocation

Object method access follows similar patterns to field access, with additional support for method overloading and generic method inflation.

### Method Resolution Workflow

```mermaid
graph TD
    OBJECT["Il2Cpp.Object"] --> TRY_METHOD["obj.tryMethod(name, paramCount?)"]
    OBJECT --> GET_METHOD["obj.method(name, paramCount?)"]
    
    TRY_METHOD --> METHOD_OR_NULL["Il2Cpp.Method | undefined"]
    GET_METHOD --> METHOD_RESULT["Il2Cpp.Method"]
    GET_METHOD --> METHOD_ERROR["throws error"]
    
    METHOD_RESULT --> OVERLOAD["method.overload(...types)"]
    METHOD_RESULT --> INFLATE["method.inflate(...genericTypes)"]
    METHOD_RESULT --> INVOKE["method.invoke(...args)"]
    
    OVERLOAD --> PRECISE_METHOD["Most precise overload"]
    INFLATE --> GENERIC_METHOD["Generic method instance"]
    
    subgraph "Method Lookup Rules"
        STATIC_EXCLUDED["Static methods excluded<br/>on object instances"]
        PARENT_SEARCH["Searches parent classes"]
        OVERLOAD_RESOLUTION["Precise overload selection"]
    end
```

**Method Access API**
- `obj.tryMethod(name, parameterCount?)`: Safe method lookup
- `obj.method(name, parameterCount?)`: Method lookup with error throwing
- `method.overload(...typeNames)`: Select specific method overload
- `method.invoke(...args)`: Execute method with arguments

**Sources:** [test/agent/src/index.ts:358-372](), [test/agent/src/index.ts:526-575]()

## Boxing and Unboxing

The IL2CPP bridge provides comprehensive boxing/unboxing support for converting between primitive values and managed objects.

### Boxing Architecture

```mermaid
graph TD
    PRIMITIVES["Primitive Values<br/>(boolean, number, NativePointer)"] --> BOXED_FUNC["Il2Cpp.boxed(value, type?)"]
    
    BOXED_FUNC --> TYPE_MAPPING["Type Mapping<br/>int8→System.SByte<br/>uint32→System.UInt32<br/>intptr→System.IntPtr"]
    
    TYPE_MAPPING --> ALLOC_OBJECT["Il2Cpp.Object.alloc()"]
    ALLOC_OBJECT --> SET_FIELD["obj.field('m_value').value = primitive"]
    SET_FIELD --> BOXED_OBJECT["Boxed Il2Cpp.Object"]
    
    subgraph "Value Types"
        STRUCT["Struct Instance"] --> UNBOX["obj.unbox()"]
        UNBOX --> VALUE_TYPE["Il2Cpp.ValueType"]
        VALUE_TYPE --> BOX["valueType.box()"]
        BOX --> STRUCT
    end
    
    BOXED_OBJECT --> FIELD_ACCESS_BOXED["obj.field('m_value').value"]
```

**Boxing Functions**
- `Il2Cpp.boxed(value, type?)`: Create boxed primitive objects
- `Il2Cpp.Object.unbox()`: Extract value type from boxed object  
- `Il2Cpp.ValueType.box()`: Convert value type to boxed object

**Supported Primitive Types**
- Integer types: `int8`, `uint8`, `int16`, `uint16`, `int32`, `uint32`, `int64`, `uint64`
- Pointer types: `intptr`, `uintptr`
- Character type: `char`
- Boolean type: automatic detection

**Sources:** [lib/boxed.ts:1-43](), [test/agent/src/index.ts:308-346](), [test/agent/src/index.ts:419-428]()

## Value Types and Reference Types

The bridge handles both value types (structs, enums) and reference types with distinct APIs and behaviors.

### Value Type Operations

```mermaid
graph TD
    CLASS["Il2Cpp.Class<br/>(value type)"] --> ALLOC["class.alloc()"]
    ALLOC --> BOXED_STRUCT["Boxed Struct Object"]
    
    BOXED_STRUCT --> UNBOX["obj.unbox()"]
    UNBOX --> VALUE_TYPE["Il2Cpp.ValueType<br/>(unboxed)"]
    
    VALUE_TYPE --> FIELD_ACCESS["valueType.field().value"]
    VALUE_TYPE --> METHOD_CALL["valueType.method().invoke()"]
    VALUE_TYPE --> BOX_BACK["valueType.box()"]
    
    BOX_BACK --> BOXED_STRUCT
    
    subgraph "Enum Handling"
        ENUM_CLASS["Enum Class"] --> ENUM_FIELD["enumClass.field('EnumValue')"]
        ENUM_FIELD --> ENUM_VALUE["Enum ValueType"]
        ENUM_VALUE --> ENUM_BOX["enumValue.box()"]
    end
```

**Value Type Characteristics**
- Allocated objects are initially boxed representations
- `unbox()` extracts the actual value type for direct manipulation
- Value types support field access and method invocation when unboxed
- `box()` converts value type back to managed object reference

**Enum Support**
- Enum values accessed as `Il2Cpp.ValueType` instances
- Enum fields contain the underlying primitive value in `value__` field
- Boxing/unboxing preserves enum type information

**Sources:** [test/agent/src/index.ts:384-417](), [test/agent/src/index.ts:374-382](), [test/agent/src/index.ts:426-428]()

## Object Hierarchy Navigation

Objects provide navigation capabilities for traversing inheritance hierarchies and accessing base class implementations.

### Hierarchy Navigation

```mermaid
graph TD
    DERIVED_OBJ["Derived Class Object"] --> BASE_PROP["obj.base"]
    BASE_PROP --> BASE_OBJ["Base Class Object<br/>(same instance, different view)"]
    
    BASE_OBJ --> BASE_BASE["obj.base.base"]
    BASE_BASE --> GRANDPARENT["Grandparent Object"]
    
    GRANDPARENT --> ERROR["obj.base.base.base<br/>throws 'System.Object has no parent'"]
    
    subgraph "Same Instance"
        SAME_HANDLE["obj.handle === obj.base.handle<br/>(same memory location)"]
        DIFF_CLASS["obj.class !== obj.base.class<br/>(different type view)"]
    end
```

**Base Class Access**
- `obj.base`: Returns view of same object as base class type
- Preserves object identity (`handle` property unchanged)
- Changes class type information for method/field resolution
- Throws error when attempting to access base of `System.Object`

**Use Cases**
- Access overridden virtual method implementations
- Access base class fields hidden by derived class
- Navigate complex inheritance hierarchies

**Sources:** [test/agent/src/index.ts:295-306]()

## Object Memory Layout

Understanding object memory structure is crucial for advanced manipulation and debugging.

### Object Header Structure

```mermaid
graph TD
    OBJECT_PTR["Object Pointer"] --> HEADER["Object Header<br/>(Il2Cpp.Object.headerSize bytes)"]
    HEADER --> FIELD_DATA["Field Data<br/>(instance fields)"]
    
    subgraph "Header Contents"
        CLASS_PTR["Class Pointer"]
        GC_INFO["GC Information"]
        SYNC_BLOCK["Synchronization Block"]
    end
    
    subgraph "Size Calculations"
        ACTUAL_SIZE["class.actualInstanceSize<br/>(header + fields)"]
        HEADER_SIZE["Il2Cpp.Object.headerSize<br/>(platform dependent)"]
    end
```

**Memory Layout Properties**
- `Il2Cpp.Object.headerSize`: Size of object header in bytes
- `Il2Cpp.Class.actualInstanceSize`: Total object size including header
- Object handle points to beginning of object header
- Instance fields stored after header

**Sources:** [test/agent/src/index.ts:97-101]()

---

# Page: Arrays & Strings

# Arrays & Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/agent/src/index.ts](test/agent/src/index.ts)

</details>



This page documents the API for working with IL2CPP arrays and strings in frida-il2cpp-bridge. Both arrays and strings are fundamental data types in the IL2CPP runtime, and frida-il2cpp-bridge provides type-safe and convenient wrappers for manipulating these types. For information about general object manipulation, see [Objects & Instances](#5.4).

## Overview

The frida-il2cpp-bridge library provides specialized factory functions and wrapper classes for IL2CPP arrays and strings. The `Il2Cpp.string()` function creates `Il2Cpp.String` instances, while `Il2Cpp.array()` creates `Il2Cpp.Array<T>` instances with type safety.

**API Factory Functions and Classes**
```mermaid
graph TB
    subgraph "Factory Functions"
        SF["Il2Cpp.string(content)"]
        AF["Il2Cpp.array(elementClass, values)"]
    end
    
    subgraph "Wrapper Classes"
        SC["Il2Cpp.String"]
        AC["Il2Cpp.Array&lt;T&gt;"]
    end
    
    subgraph "Properties & Methods"
        SP["content: string<br/>length: number<br/>object: Il2Cpp.Object"]
        AM["get(index): T<br/>set(index, value): void<br/>object: Il2Cpp.Object"]
    end
    
    SF --> SC
    AF --> AC
    SC --> SP
    AC --> AM
```

Sources: [test/agent/src/index.ts:264-293]()

## String API

### Creating Strings

The `Il2Cpp.string()` factory function creates new IL2CPP string instances. The function takes a JavaScript string and returns an `Il2Cpp.String` wrapper that provides access to the underlying IL2CPP string object.

**String Creation Flow**
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Factory as "Il2Cpp.string()"
    participant Runtime as "IL2CPP Runtime"
    
    User->>Factory: "Il2Cpp.string('vfsfitvnm')"
    Factory->>Runtime: "il2cpp_string_new()"
    Runtime-->>Factory: "NativePointer"
    Factory-->>User: "Il2Cpp.String instance"
```

Sources: [test/agent/src/index.ts:264-282]()

### Il2Cpp.String Properties

The `Il2Cpp.String` class provides direct access to string data and metadata:

| Property | Type | Access | Description |
|----------|------|--------|-------------|
| `content` | string | Read/Write | The string's text content |
| `length` | number | Read | The string's length in characters |
| `object` | Il2Cpp.Object | Read | The underlying IL2CPP object |

The `content` property is mutable - setting it updates both the string content and automatically recalculates the `length`.

Sources: [test/agent/src/index.ts:264-282]()

### String Usage Examples

Test cases demonstrate string creation, reading, and modification:

```typescript
// Create string instance
const string = Il2Cpp.string("vfsfitvnm");

// Read string properties
assert(string.content).is("vfsfitvnm");
assert(string.length).is(9);

// Modify string content
string.content = "frida-il2cpp-bridge";
assert(string.content).is("frida-il2cpp-bridge");
assert(string.length).is(19);

// Access underlying IL2CPP object
assert(string.object.class).is(Il2Cpp.corlib.class("System.String"));
```

Sources: [test/agent/src/index.ts:264-282]()

## Array API

### Creating Arrays

The `Il2Cpp.array()` factory function creates IL2CPP arrays with a specified element type class and initial values. The function requires both the `Il2Cpp.Class` representing the element type and an array of initial values.

**Array Creation Parameters**
```mermaid
flowchart LR
    AF["Il2Cpp.array()"] --> EC["elementClass: Il2Cpp.Class"]
    AF --> IV["initialValues: T[]"]
    EC --> EX["Il2Cpp.corlib.class('System.Int32')"]
    IV --> VAL["[0, -1, 12, 3900, -2442, 99]"]
    AF --> AI["Il2Cpp.Array&lt;T&gt; instance"]
```

Sources: [test/agent/src/index.ts:284-293]()

### Type-Safe Array Creation

Arrays support TypeScript generics for compile-time type safety:

```typescript
// Type parameter ensures element type safety
const array = Il2Cpp.array<number>(
    Il2Cpp.corlib.class("System.Int32"), 
    [0, -1, 12, 3900, -2442, 99]
);
```

Sources: [test/agent/src/index.ts:284-293]()

### Il2Cpp.Array Methods

The `Il2Cpp.Array<T>` class provides indexed access to array elements:

| Method | Signature | Description |
|--------|-----------|-------------|
| `get` | `get(index: number): T` | Retrieves element at specified index |
| `set` | `set(index: number, value: T): void` | Sets element at specified index |

Sources: [test/agent/src/index.ts:284-293]()

### Array Usage Examples

Test cases demonstrate array creation, element access, and modification:

```typescript
// Create array with integer elements
const array = Il2Cpp.array<number>(
    Il2Cpp.corlib.class("System.Int32"), 
    [0, -1, 12, 3900, -2442, 99]
);

// Access array element
assert(array.get(4)).is(-2442);

// Modify array element
array.set(4, 2147483647);
assert(array.get(4)).is(2147483647);
```

Sources: [test/agent/src/index.ts:284-293]()

## IL2CPP Runtime Integration

Both `Il2Cpp.String` and `Il2Cpp.Array<T>` classes integrate with the broader IL2CPP type system through their `object` properties, providing access to the underlying `Il2Cpp.Object` instances.

**Runtime Object Access**
```mermaid
graph TB
    subgraph "Bridge Layer"
        SF["Il2Cpp.string()"]
        AF["Il2Cpp.array()"]
        SW["Il2Cpp.String"]
        AW["Il2Cpp.Array&lt;T&gt;"]
    end
    
    subgraph "IL2CPP Runtime"
        SO["System.String object"]
        AO["System.Array object"]
        SC["System.String class"]
        AC["Array element class"]
    end
    
    SF --> SW
    AF --> AW
    SW --> SO
    AW --> AO
    SO --> SC
    AO --> AC
```

### String Object Integration

The `Il2Cpp.String.object` property provides access to the underlying `System.String` object:

```typescript
const string = Il2Cpp.string("vfsfitvnm");
// Access System.String class
assert(string.object.class).is(Il2Cpp.corlib.class("System.String"));
```

### Array Object Integration  

Arrays integrate with the IL2CPP type system through their element type classes:

```typescript
const array = Il2Cpp.array<number>(
    Il2Cpp.corlib.class("System.Int32"), 
    [0, -1, 12, 3900, -2442, 99]
);
// Array contains System.Int32 elements
```

Sources: [test/agent/src/index.ts:264-293]()

## Common Use Cases

### String Manipulation

Strings are commonly used for:
- Accessing in-game text 
- Modifying UI elements
- Intercepting network messages
- Changing game behavior by modifying string constants

### Array Operations

Arrays are useful for:
- Accessing collections of game objects
- Modifying game state stored in arrays
- Intercepting and modifying network data buffers
- Altering game configuration stored in arrays

## Integration with frida-il2cpp-bridge APIs

Arrays and strings integrate seamlessly with other frida-il2cpp-bridge APIs for method invocation, field access, and object manipulation.

**API Integration Points**
```mermaid
graph LR
    subgraph "Factory Functions"
        SF["Il2Cpp.string()"]
        AF["Il2Cpp.array()"]
    end
    
    subgraph "Core APIs"
        CL["Il2Cpp.Class"]
        OB["Il2Cpp.Object"]
        MT["Il2Cpp.Method"]
        FD["Il2Cpp.Field"]
    end
    
    subgraph "Usage Contexts"
        MP["Method Parameters"]
        MR["Method Returns"]
        FV["Field Values"]
        OC["Object Creation"]
    end
    
    SF --> MP
    AF --> MP
    MT --> MR
    FD --> FV
    CL --> AF
    OB --> SF
    SF --> FV
    AF --> FV
```

### Method Parameter and Return Integration

Strings and arrays can be passed to and returned from IL2CPP methods:

```typescript
// String as method parameter
const DateTimeFormatInfo = Il2Cpp.corlib.class("System.Globalization.DateTimeFormatInfo");
const dayName = DateTimeFormatInfo.new()
    .method<Il2Cpp.String>("GetDayName")
    .invoke(Il2Cpp.corlib.class("System.DayOfWeek").field("Sunday").value);
```

### Field Value Integration

Both types can be stored in and retrieved from IL2CPP object fields:

```typescript
// String field access
const SystemBoolean = Il2Cpp.corlib.class("System.Boolean").initialize();
SystemBoolean.field("TrueString").value = Il2Cpp.string("VeryTrue");
assert(SystemBoolean.field<Il2Cpp.String>("TrueString").value.content).is("VeryTrue");
```

Sources: [test/agent/src/index.ts:264-293](), [test/agent/src/index.ts:430-470]()

## Performance Considerations

When working with arrays and strings in frida-il2cpp-bridge, consider:

1. String modifications require memory reallocation, which can be expensive for frequent operations
2. Large arrays should be accessed efficiently to minimize overhead
3. Array element access has some performance cost due to type conversion between JavaScript and IL2CPP

For high-performance operations, consider batching modifications and minimizing unnecessary conversions between JavaScript and IL2CPP types.

---

# Page: Thread Management

# Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/exports.ts](lib/exports.ts)
- [lib/structs/assembly.ts](lib/structs/assembly.ts)
- [lib/structs/thread.ts](lib/structs/thread.ts)
- [lib/structs/type.ts](lib/structs/type.ts)

</details>



This document covers the IL2CPP thread management system in frida-il2cpp-bridge, including thread identification, attachment/detachment operations, scheduling mechanisms, and cross-platform thread ID handling. The system provides access to both native and managed thread information within IL2CPP applications.

For information about general IL2CPP runtime objects, see [Objects & Instances](#5.4). For details about the underlying native exports system, see [Core Architecture](#3).

## Thread Class Architecture

The thread management system is built around the `Il2Cpp.Thread` class, which extends `NativeStruct` and provides comprehensive access to IL2CPP thread information and operations.

### Thread Class Overview

```mermaid
graph TB
    subgraph "Il2Cpp.Thread Class"
        Thread["Il2Cpp.Thread"]
        NativeStruct["NativeStruct"]
        
        subgraph "Core Properties"
            id["id: number"]
            managedId["managedId: number"]
            internal["internal: Il2Cpp.Object"]
            object["object: Il2Cpp.Object"]
            isFinalizer["isFinalizer: boolean"]
        end
        
        subgraph "Private Properties"
            staticData["staticData: NativePointer"]
            synchronizationContext["synchronizationContext: Il2Cpp.Object | null"]
        end
        
        subgraph "Methods"
            detach["detach(): void"]
            schedule["schedule<T>(block: () => T): Promise<T>"]
            tryLocalValue["tryLocalValue(klass: Il2Cpp.Class): Il2Cpp.Object | undefined"]
        end
    end
    
    Thread --> NativeStruct
    Thread --> id
    Thread --> managedId
    Thread --> internal
    Thread --> object
    Thread --> isFinalizer
    Thread --> staticData
    Thread --> synchronizationContext
    Thread --> detach
    Thread --> schedule
    Thread --> tryLocalValue
```

Sources: [lib/structs/thread.ts:1-131]()

### Thread Properties and Relationships

```mermaid
graph TB
    subgraph "Thread Identity System"
        ThreadHandle["Thread Handle<br/>(NativePointer)"]
        NativeId["Native Thread ID<br/>(OS-specific)"]
        ManagedId["Managed Thread ID<br/>(.NET runtime)"]
        
        subgraph "Thread Objects"
            ThreadObject["Thread Object<br/>(System.Threading.Thread)"]
            InternalThread["Internal Thread<br/>(System.Threading.InternalThread)"]
        end
        
        subgraph "Thread Data"
            StaticData["Static Data<br/>(thread-local storage)"]
            SyncContext["Synchronization Context<br/>(main thread only)"]
        end
    end
    
    ThreadHandle --> NativeId
    ThreadHandle --> ThreadObject
    ThreadObject --> InternalThread
    ThreadObject --> ManagedId
    InternalThread --> StaticData
    ThreadObject --> SyncContext
```

Sources: [lib/structs/thread.ts:3-76]()

## Thread Identification

The system provides multiple ways to identify threads, handling both native OS thread IDs and managed .NET thread IDs with cross-platform compatibility.

### Native Thread ID Resolution

The `id` property implements platform-specific logic to resolve native thread IDs:

| Platform | Implementation | Details |
|----------|---------------|---------|
| Windows | Direct access | Uses `thread_id` field directly |
| POSIX | Offset calculation | Scans for kernel thread ID offset |

The POSIX implementation performs a one-time offset calculation by comparing the current Frida thread ID with the IL2CPP thread structure to determine the correct memory offset for kernel thread IDs.

Sources: [lib/structs/thread.ts:4-27]()

### Managed Thread ID

The `managedId` property retrieves the .NET managed thread identifier through the `get_ManagedThreadId` method on the thread object. This ID is consistent with what .NET code would see when calling `Thread.CurrentThread.ManagedThreadId`.

Sources: [lib/structs/thread.ts:42-45]()

## Thread Management Operations

### Thread Attachment and Detachment

```mermaid
graph LR
    subgraph "Thread Lifecycle"
        Unattached["Unattached Thread"]
        Attached["Attached Thread"]
        Detached["Detached Thread"]
    end
    
    subgraph "IL2CPP Exports"
        threadAttach["il2cpp_thread_attach"]
        threadDetach["il2cpp_thread_detach"]
        threadGetCurrent["il2cpp_thread_current"]
    end
    
    Unattached -->|"threadAttach"| Attached
    Attached -->|"threadDetach"| Detached
    Attached -->|"threadGetCurrent"| threadGetCurrent
```

The `detach()` method removes the thread from the IL2CPP runtime, which is important for cleanup when threads are no longer needed by the IL2CPP application.

Sources: [lib/structs/thread.ts:78-81](), [lib/exports.ts:482-487]()

### Thread Enumeration

The system provides access to all attached threads through the `attachedThreads` property, which uses either the native `il2cpp_thread_get_all_attached_threads` export or falls back to memory scanning when the export is unavailable.

Sources: [lib/structs/thread.ts:133-164](), [lib/exports.ts:490-492]()

## Thread Scheduling System

The `schedule()` method provides a sophisticated mechanism for executing code on specific threads, with different strategies based on thread capabilities.

### Scheduling Strategy Selection

```mermaid
graph TD
    ScheduleCall["schedule(block)"]
    CheckSyncContext{"Has Synchronization<br/>Context?"}
    UseFridaRunOnThread["Process.runOnThread(threadId, block)"]
    CreateDelegate["Create SendOrPostCallback delegate"]
    PostToContext["Post delegate to synchronization context"]
    
    ScheduleCall --> CheckSyncContext
    CheckSyncContext -->|"No"| UseFridaRunOnThread
    CheckSyncContext -->|"Yes"| CreateDelegate
    CreateDelegate --> PostToContext
```

### Synchronization Context Handling

For threads with synchronization contexts (typically the main thread), the system:

1. Creates a `System.Threading.SendOrPostCallback` delegate
2. Posts the delegate to the synchronization context using the `Post` method
3. Implements cleanup logic to prevent crashes during script reloading

The cleanup mechanism replaces delegate function pointers with stable native function addresses to survive script reloads.

Sources: [lib/structs/thread.ts:83-117]()

## Static Thread Accessors

The system provides three key static accessors for common thread access patterns:

### Current Thread Access

```mermaid
graph TB
    subgraph "Thread Access Patterns"
        CurrentThread["Il2Cpp.currentThread<br/>(nullable)"]
        MainThread["Il2Cpp.mainThread<br/>(first attached)"]
        AttachedThreads["Il2Cpp.attachedThreads<br/>(array)"]
    end
    
    subgraph "Implementation Details"
        threadGetCurrent["il2cpp_thread_current()"]
        FirstAttached["attachedThreads[0]"]
        ThreadEnumeration["Memory scan or<br/>il2cpp_thread_get_all_attached_threads"]
    end
    
    CurrentThread --> threadGetCurrent
    MainThread --> FirstAttached
    AttachedThreads --> ThreadEnumeration
```

| Accessor | Type | Purpose |
|----------|------|---------|
| `currentThread` | `Il2Cpp.Thread \| null` | Currently executing thread |
| `mainThread` | `Il2Cpp.Thread` | Primary application thread |
| `attachedThreads` | `Il2Cpp.Thread[]` | All IL2CPP-attached threads |

Sources: [lib/structs/thread.ts:166-181]()

## Cross-Platform Thread ID Handling

The system handles platform differences in thread identification through dynamic offset calculation for POSIX systems.

### POSIX Thread ID Resolution Process

1. Get current Frida thread ID using `Process.getCurrentThreadId()`
2. Read the `thread_id` field from the current IL2CPP thread
3. Scan memory to find the offset where kernel thread ID matches Frida thread ID
4. Cache the offset for future thread ID lookups
5. Apply the offset to all subsequent thread ID requests

This approach ensures consistent thread identification across different POSIX platforms (Linux, macOS, etc.) where the thread structure layout may vary.

Sources: [lib/structs/thread.ts:10-26]()

## Thread-Local Value Access

The `tryLocalValue()` method provides access to thread-local storage by scanning the thread's static data area for objects matching a specified class type.

```mermaid
graph LR
    subgraph "Thread-Local Value Lookup"
        StaticData["Thread Static Data<br/>(16 pointer slots)"]
        ScanLoop["Scan each slot<br/>(0-15)"]
        ObjectCheck["Check object class<br/>inheritance"]
        ReturnMatch["Return matching object"]
    end
    
    StaticData --> ScanLoop
    ScanLoop --> ObjectCheck
    ObjectCheck --> ReturnMatch
```

This functionality is used internally by the synchronization context resolution system and can be used to access other thread-local values.

Sources: [lib/structs/thread.ts:119-131]()

---

# Page: Examples & Usage Patterns

# Examples & Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [example/index.ts](example/index.ts)
- [example/package.json](example/package.json)
- [example/tsconfig.json](example/tsconfig.json)
- [lib/utils/unity-version.ts](lib/utils/unity-version.ts)
- [tsconfig.json](tsconfig.json)
- [unity/6000.1.0f1/Makefile](unity/6000.1.0f1/Makefile)

</details>



This page demonstrates practical examples and common usage patterns for frida-il2cpp-bridge. It covers both the JavaScript/TypeScript module usage and the Python CLI interface, showing how to perform common tasks like IL2CPP application dumping, runtime introspection, and method manipulation.

For detailed API documentation, see [API Reference](#5). For CLI-specific documentation, see [Command-Line Interface](#4). For building and testing examples, see [Building & Testing](#7).

## Basic Usage Patterns

The frida-il2cpp-bridge library provides two primary interfaces: a JavaScript/TypeScript module for Frida scripts and a Python CLI wrapper for command-line operations.

### JavaScript Module Usage

The most basic usage pattern involves importing the library and using `Il2Cpp.perform()` to execute code within the IL2CPP runtime context:

```mermaid
graph LR
    A[FRIDA_SCRIPT] --> B["Il2Cpp.perform()"]
    B --> C[IL2CPP_RUNTIME]
    C --> D[UNITY_APPLICATION]
    
    B --> E["Il2Cpp.domain"]
    B --> F["Il2Cpp.assemblies"]
    B --> G["Il2Cpp.classes"]
    
    E --> H[APPLICATION_DOMAIN]
    F --> I[LOADED_ASSEMBLIES]
    G --> J[TYPE_DEFINITIONS]
```

**Basic Runtime Initialization**

The library automatically initializes when imported and provides access to the IL2CPP runtime through the global `Il2Cpp` object. The `Il2Cpp.perform()` function ensures proper threading context for IL2CPP operations.

**Sources:** [example/index.ts:1-5]()

### CLI Usage Patterns

The Python CLI wrapper provides a command-line interface for common operations without writing custom Frida scripts:

```mermaid
graph TD
    A[CLI_COMMAND] --> B[PYTHON_CLI_WRAPPER]
    B --> C[FRIDA_SCRIPT_GENERATION]
    C --> D[FRIDA_INJECTION]
    D --> E[TARGET_PROCESS]
    
    F["frida-il2cpp-bridge dump"] --> G[DUMP_OPERATION]
    H["frida-il2cpp-bridge trace"] --> I[TRACE_OPERATION]
    
    G --> J[CSHARP_CODE_GENERATION]
    I --> K[METHOD_CALL_LOGGING]
```

**Command Structure**

The CLI follows a consistent pattern: target specification, command, and options. Commands operate on Unity applications by injecting Frida scripts that use the core JavaScript module.

**Sources:** [example/package.json:14-16]()

## Dump Operation Examples

The dump functionality extracts IL2CPP metadata and reconstructs C# code from compiled Unity applications.

### Basic Dump Commands

```mermaid
graph LR
    A["frida-il2cpp-bridge -f process"] --> B[PROCESS_ATTACHMENT]
    B --> C[DUMP_COMMAND]
    C --> D[METADATA_EXTRACTION]
    D --> E[CSHARP_RECONSTRUCTION]
    E --> F[OUTPUT_DIRECTORY]
    
    G[DUMP_OPTIONS] --> C
    H["--out-dir"] --> G
    I["--no-type-keywords"] --> G
    J["--actual-constructor-names"] --> G
    K["--keep-implicit-base-classes"] --> G
```

**Unity Version Specific Examples**

Different Unity versions may require different dump options for optimal output:

| Unity Version | Recommended Options | Purpose |
|---------------|-------------------|---------|
| 5.3.5f1 | `--no-type-keywords --actual-constructor-names --keep-implicit-base-classes` | Legacy compatibility |
| 2019.3.0f1 | Default options | Standard modern Unity |
| 6000.1.0f1 | Default options | Latest Unity versions |

**Sources:** [example/package.json:14-16](), [unity/6000.1.0f1/Makefile:1-42]()

## Runtime Introspection Patterns

The JavaScript module provides comprehensive runtime introspection capabilities for analyzing and manipulating IL2CPP applications.

### Assembly and Type Discovery

```mermaid
graph TD
    A["Il2Cpp.domain"] --> B[APPLICATION_DOMAIN]
    B --> C["Il2Cpp.assemblies"]
    C --> D[ASSEMBLY_COLLECTION]
    D --> E[INDIVIDUAL_ASSEMBLIES]
    
    E --> F["assembly.classes"]
    F --> G[CLASS_COLLECTION]
    G --> H[TYPE_DEFINITIONS]
    
    H --> I["class.methods"]
    H --> J["class.fields"]
    H --> K["class.properties"]
    
    I --> L[METHOD_DEFINITIONS]
    J --> M[FIELD_DEFINITIONS]
    K --> N[PROPERTY_DEFINITIONS]
```

**Common Discovery Patterns**

The library provides structured access to IL2CPP metadata through a hierarchical API that mirrors the .NET type system structure.

### Object Manipulation Patterns

```mermaid
graph LR
    A[CSHARP_OBJECTS] --> B["Il2Cpp.objects"]
    B --> C[OBJECT_INSTANCES]
    
    D[PRIMITIVE_VALUES] --> E["Il2Cpp.boxed"]
    E --> F[BOXED_OBJECTS]
    
    G[STRING_VALUES] --> H["Il2Cpp.string"]
    H --> I[IL2CPP_STRINGS]
    
    J[ARRAY_VALUES] --> K["Il2Cpp.array"]
    K --> L[IL2CPP_ARRAYS]
    
    C --> M[RUNTIME_MANIPULATION]
    F --> M
    I --> M
    L --> M
```

**Value Type Handling**

The library provides specialized utilities for working with different IL2CPP value types, including automatic boxing for primitives and dedicated constructors for strings and arrays.

**Sources:** [lib/utils/unity-version.ts:1-31]()

## Build and Development Patterns

The example directory demonstrates common development workflows for using frida-il2cpp-bridge in custom applications.

### Example Project Structure

```mermaid
graph TD
    A[EXAMPLE_PROJECT] --> B["package.json"]
    B --> C[BUILD_SCRIPTS]
    B --> D[RUN_SCRIPTS]
    B --> E[DEPENDENCIES]
    
    C --> F["build:esbuild"]
    C --> G["build:frida-compile"]
    
    D --> H["run:host"]
    D --> I["dump:host"]
    
    E --> J["frida-il2cpp-bridge"]
    E --> K["esbuild"]
    E --> L["frida-compile"]
    
    M["index.ts"] --> N[TYPESCRIPT_SOURCE]
    N --> O[COMPILATION]
    O --> P["dist/index.js"]
    P --> Q[FRIDA_EXECUTION]
```

**Build Tool Integration**

The example project supports two build approaches: esbuild for modern bundling and frida-compile for traditional Frida script compilation. Both produce JavaScript output suitable for Frida execution.

### Development Workflow

```mermaid
graph LR
    A[TYPESCRIPT_DEVELOPMENT] --> B[BUILD_PROCESS]
    B --> C[FRIDA_INJECTION]
    C --> D[TARGET_TESTING]
    
    E[UNITY_VERSION_MATRIX] --> F[MULTI_VERSION_TESTING]
    F --> G[COMPATIBILITY_VALIDATION]
    
    H[WATCH_MODE] --> I[LIVE_DEVELOPMENT]
    I --> J[RAPID_ITERATION]
```

**Unity Version Testing**

The example configuration supports testing against multiple Unity versions to ensure compatibility across the supported version matrix.

**Sources:** [example/package.json:1-32](), [example/tsconfig.json:1-13](), [example/index.ts:1-5]()

## Common Integration Patterns

### TypeScript Configuration

The library works with modern TypeScript configurations and supports both Node.js and bundler module resolution strategies. The example project demonstrates essential compiler options for Frida compatibility.

### Frida Script Compilation

Two primary compilation approaches are supported:
- **esbuild**: Modern bundler with watch mode support
- **frida-compile**: Traditional Frida toolchain integration

### Multi-Version Support

The library automatically detects Unity versions and adapts behavior accordingly. The `UnityVersion` utility provides version detection and comparison functionality for version-specific logic.

**Sources:** [tsconfig.json:1-19](), [example/tsconfig.json:1-13](), [lib/utils/unity-version.ts:1-31]()

---

# Page: Dumping IL2CPP Applications

# Dumping IL2CPP Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/package.json](example/package.json)
- [lib/utils/unity-version.ts](lib/utils/unity-version.ts)
- [package.json](package.json)
- [unity/6000.1.0f1/Makefile](unity/6000.1.0f1/Makefile)

</details>



This page explains how to use frida-il2cpp-bridge to extract and dump information from IL2CPP applications at runtime. This capability enables you to reconstruct the structure and metadata of Unity applications without requiring access to the original `global-metadata.dat` file. For method interception and hooking functionality, see [Method Interception & Hooking](#6.2).

## Overview

IL2CPP is Unity's technology that converts .NET assemblies to C++ code at build time. The frida-il2cpp-bridge library allows you to extract comprehensive information about the internals of these applications, including:

- Classes, structures, and enums
- Methods and their parameters
- Fields and properties
- Type hierarchies and relationships
- Assembly references

The dumping capability is provided both through the library's API and a convenient command-line interface.

## The Dumping Process

The dumping process involves the Python CLI wrapper (`cli/main.py`) coordinating with the TypeScript module (`dist/index.js`) to extract IL2CPP metadata:

```mermaid
flowchart TD
    subgraph "CLI_Layer"
        CliMainPy["cli/main.py"] --> FridaCommand["frida command execution"]
        CliMainPy --> ArgumentParsing["--cs-output, --out-dir parsing"]
    end
    
    subgraph "Frida_Runtime"
        FridaCommand --> ScriptInjection["dist/index.js injection"]
        ScriptInjection --> Il2CppInitialize["Il2Cpp.initialize()"]
        Il2CppInitialize --> Il2CppModule["Il2Cpp.module detection"]
        Il2CppModule --> Il2CppDomain["Il2Cpp.domain access"]
        Il2CppDomain --> Il2CppAssemblies["Il2Cpp.assemblies enumeration"]
        Il2CppAssemblies --> Il2CppClasses["Il2Cpp.classes extraction"]
    end
    
    subgraph "Output_Generation"
        Il2CppClasses --> DataFormatting["C# code generation"]
        DataFormatting --> FileWriting["tree/flat/stdout output"]
        ArgumentParsing --> DataFormatting
    end
```

**Process Steps:**

1. **`cli/main.py` Execution**: Python CLI wrapper processes command-line arguments
2. **Frida Process Spawning**: CLI spawns frida with the compiled TypeScript module
3. **`Il2Cpp.initialize()`**: The injected script initializes IL2CPP bridge
4. **`Il2Cpp.module` Detection**: Locates GameAssembly.so or equivalent IL2CPP module
5. **`Il2Cpp.domain` Access**: Connects to the application domain runtime
6. **`Il2Cpp.assemblies` Enumeration**: Iterates through loaded assemblies like mscorlib
7. **`Il2Cpp.classes` Extraction**: Extracts class definitions, methods, and fields
8. **C# Code Generation**: Formats extracted data according to `--cs-output` option
9. **File System Output**: Writes results to `--out-dir` with chosen structure

Sources: [package.json:34](), [README.md:42-88]()

## Using the CLI for Dumping

The frida-il2cpp-bridge package provides a dedicated command-line interface for dumping IL2CPP applications. The CLI is automatically installed when you install the package.

### Basic Usage

```
npx frida-il2cpp-bridge [frida options] dump [dump options]
```

### Common Options

| Option | Description |
|--------|-------------|
| `--out-dir OUT_DIR` | Directory where dump files will be saved (defaults to current directory) |
| `--cs-output {none,stdout,flat,tree}` | Style of C# output (defaults to tree) |
| `--no-namespaces` | Don't emit namespace blocks, prepend namespace name in class declarations |
| `--flatten-nested-classes` | Write nested classes at the same level as their enclosing classes |
| `--keep-implicit-base-classes` | Include implicit base classes in declarations |
| `--enums-as-structs` | Write enum class declarations as structs |
| `--no-type-keywords` | Use fully qualified names for builtin types (e.g., `System.Int32` instead of `int`) |
| `--actual-constructor-names` | Use actual constructor names (e.g., `.ctor` and `.cctor`) |
| `--indentation-size SIZE` | Set indentation size (default: 4) |

For Unity version-specific options:
| Option | Description |
|--------|-------------|
| `--unity-version VERSION` | Specify Unity version if it can't be detected automatically |
| `--module-name NAME` | Specify IL2CPP module name if it can't be detected automatically |

Sources: [README.md:42-88](), [cli/src/app.py:42-58]()

## Architecture of the Dump Command

The dump command follows a client-server architecture where the CLI acts as a client and the injected script acts as a server within the target process:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "CLI" as C
    participant "Target Process" as T
    participant "IL2CPP Runtime" as R
    participant "Filesystem" as F
    
    U->>C: "Run dump command"
    C->>C: "Parse options"
    C->>T: "Inject script"
    Note over T: "Script initializes"
    T->>R: "Locate IL2CPP module"
    T->>C: "Report module loaded"
    
    loop For each assembly
        T->>R: "Request assembly data"
        R-->>T: "Return assembly info"
        T->>R: "Request class data"
        R-->>T: "Return class definitions"
        T->>C: "Report progress"
    end
    
    T->>C: "Send extracted data"
    C->>C: "Format according to options"
    C->>F: "Write dump files"
    C->>U: "Report completion"
```

Sources: [cli/src/app.py:94-113](), [README.md:82-88]()

## Output Formats and Structure

The `--cs-output` option controls how the C# code representation is generated:

- **none**: No C# output is generated
- **stdout**: C# is printed to the console
- **flat**: All C# is written to a single file (dump.cs)
- **tree**: A directory structure is created with one file per assembly

The dump structure reflects the original .NET organization:

```mermaid
graph TD
    subgraph "Directory Structure"
        OutputDir["Output Directory"]
        AppID["Application ID"]
        AppVersion["Application Version"]
        MscorlibDir["mscorlib Directory"]
        CustomAssembliesDir["Custom Assemblies Directories"]
        
        OutputDir --> AppID
        AppID --> AppVersion
        AppVersion --> MscorlibDir
        AppVersion --> CustomAssembliesDir
    end
    
    subgraph "File Content"
        ClassFile["Class Files (.cs)"]
        NamespaceBlocks["Namespace Blocks"]
        ClassDeclarations["Class Declarations"]
        MethodSignatures["Method Signatures"]
        FieldDeclarations["Field Declarations"]
    end
    
    CustomAssembliesDir --> ClassFile
    ClassFile --> NamespaceBlocks
    NamespaceBlocks --> ClassDeclarations
    ClassDeclarations --> MethodSignatures
    ClassDeclarations --> FieldDeclarations
```

Sources: [README.md:54-59]()

## Example Usage

### Basic Dump

To dump an Android application to a specific directory:

```bash
npx frida-il2cpp-bridge -f com.example.application dump --out-dir dumps
```

Expected output:

```
Spawning `com.example.application`...
IL2CPP module loaded in 1.13s (id=com.example.application, version=1.12.8, unity version=2019.3.0f1)
Dumping mscorlib: 2872 of 2872 classes
Dumping GameAssembly: 32 of 32 classes
Collected 2904 classes in 4.76s
Dump saved to dumps/com.example.application/1.12.8
```

### Unity 5.3.5 Specific Options

For older Unity versions like 5.3.5, certain formatting options may be necessary for better compatibility:

```bash
npx frida-il2cpp-bridge -f com.example.application dump --out-dir dumps --no-type-keywords --actual-constructor-names --keep-implicit-base-classes
```

Sources: [README.md:75-88](), [example/package.json:14-16]()

## Practical Tips

- For large applications, dumping can take considerable time. Use the progress indicators to monitor the process.
- The dumped code is a representation of the application structure, not the original source code. Method bodies will be empty.
- Generated code can be loaded into an IDE for easier navigation and analysis.
- If Unity version detection fails, use the `--unity-version` option to manually specify it.
- For custom IL2CPP modules, use the `--module-name` option to specify the correct module name.

## Integration with Development Workflow

The dumping capability can be integrated into development workflows:

```mermaid
graph LR
    subgraph "Analysis Workflow"
        Dump["Dump Application"] --> Inspect["Inspect Structure"]
        Inspect --> Identify["Identify Target Classes"]
        Identify --> Script["Create Frida Script"]
        Script --> Hook["Hook Methods"]
        Hook --> Monitor["Monitor/Modify Behavior"]
    end
```

Sources: [package.json:3-10]()

## Supported Platforms and Unity Versions

The dumping functionality works across multiple platforms and a wide range of Unity versions:

| Platform | Support Status |
|----------|---------------|
| Android | Fully Tested |
| Linux | Fully Tested |
| Windows | Supported but Limited Testing |
| iOS | Supported but Limited Testing |
| macOS | Supported but Limited Testing |

Unity versions from 5.3.0 to 6000.1.x are supported, with varying levels of compatibility depending on the specific version.

Sources: [README.md:19-26](), [unity-version.ts:1-31](), [unity/6000.1.0f1/Makefile:1-42]()

## Conclusion

Dumping IL2CPP applications with frida-il2cpp-bridge provides a powerful way to understand the structure and behavior of Unity applications without access to the source code or original metadata. The flexible CLI options allow you to customize the output for different use cases, making it a valuable tool for application analysis, debugging, and reverse engineering.

---

# Page: Runtime Introspection & Manipulation

# Runtime Introspection & Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [example/index.ts](example/index.ts)
- [example/tsconfig.json](example/tsconfig.json)
- [test/agent/src/index.ts](test/agent/src/index.ts)
- [tsconfig.json](tsconfig.json)

</details>



This page demonstrates practical examples of using frida-il2cpp-bridge for runtime analysis, method interception, and object manipulation within Unity IL2CPP applications. All runtime operations must be performed within the `Il2Cpp.perform()` callback to ensure proper IL2CPP runtime initialization.

For information about extracting IL2CPP metadata and generating C# code, see [Dumping IL2CPP Applications](#6.1). For comprehensive API documentation of individual classes and methods, see [API Reference](#5).

## Runtime Execution Context

All IL2CPP bridge operations must be executed within the `Il2Cpp.perform()` callback, which ensures the IL2CPP runtime is properly initialized and available for introspection.

```mermaid
graph TD
    subgraph "Frida Script Environment"
        SCRIPT["Frida Script Execution"]
        PERFORM["Il2Cpp.perform(() => {...})"]
    end
    
    subgraph "IL2CPP Runtime Context"
        INIT["IL2CPP Runtime Initialization"]
        DOMAIN["Il2Cpp.domain"]
        ASSEMBLIES["Il2Cpp.domain.assemblies"]
        CORLIB["Il2Cpp.corlib"]
    end
    
    subgraph "Runtime Operations"
        INTROSPECT["Class/Method/Field Introspection"]
        INVOKE["Method Invocation"]
        MANIPULATE["Object Manipulation"]
        CREATE["Object Creation"]
    end
    
    SCRIPT --> PERFORM
    PERFORM --> INIT
    INIT --> DOMAIN
    DOMAIN --> ASSEMBLIES
    DOMAIN --> CORLIB
    
    INIT --> INTROSPECT
    INIT --> INVOKE
    INIT --> MANIPULATE
    INIT --> CREATE
```

**Sources:** [test/agent/src/index.ts:5-8](), [example/index.ts:3-5]()

## Assembly and Type Discovery

The IL2CPP bridge provides multiple entry points for discovering assemblies and types at runtime:

| Entry Point | Purpose | Example Usage |
|-------------|---------|---------------|
| `Il2Cpp.domain.assemblies` | Access all loaded assemblies | Iterate through all assemblies |
| `Il2Cpp.domain.assembly(name)` | Get specific assembly by name | Access mscorlib, GameAssembly |
| `Il2Cpp.corlib` | Direct access to mscorlib | Access System.* classes |
| `assembly.image.classes` | Get all classes in assembly | Enumerate types |
| `image.class(name)` | Get specific class by name | Access System.String, custom types |

```mermaid
graph TB
    subgraph "Assembly Discovery Flow"
        DOMAIN["Il2Cpp.domain"]
        ASSEMBLIES["domain.assemblies[]"]
        SPECIFIC["domain.assembly(name)"]
        CORLIB["Il2Cpp.corlib"]
    end
    
    subgraph "Type Discovery Flow"
        IMAGE["assembly.image"]
        CLASSES["image.classes[]"]
        CLASS["image.class(name)"]
        TRYCLASS["image.tryClass(name)"]
    end
    
    subgraph "Runtime Examples"
        MSCORLIB["mscorlib assembly"]
        GAMEASM["GameAssembly assembly"]
        SYSSTRING["System.String class"]
        CUSTOM["Custom game classes"]
    end
    
    DOMAIN --> ASSEMBLIES
    DOMAIN --> SPECIFIC
    DOMAIN --> CORLIB
    
    ASSEMBLIES --> IMAGE
    SPECIFIC --> IMAGE
    CORLIB --> IMAGE
    
    IMAGE --> CLASSES
    IMAGE --> CLASS
    IMAGE --> TRYCLASS
    
    SPECIFIC --> MSCORLIB
    SPECIFIC --> GAMEASM
    CLASS --> SYSSTRING
    CLASS --> CUSTOM
```

**Sources:** [test/agent/src/index.ts:26-28](), [test/agent/src/index.ts:34-42](), [test/agent/src/index.ts:68-77]()

## Object Creation and Manipulation

The bridge supports multiple patterns for creating and manipulating IL2CPP objects:

### Class Instantiation
- `class.new()` - Create new instance of reference type
- `class.alloc()` - Allocate boxed value type instance
- `class.alloc().unbox()` - Get unboxed value type reference

### Field Access
- `object.field(name).value` - Get/set instance field values
- `class.field(name).value` - Get/set static field values
- `object.tryField(name)` - Safe field lookup returning undefined if not found

### Method Invocation
- `object.method(name).invoke(args...)` - Invoke instance methods
- `class.method(name).invoke(args...)` - Invoke static methods
- `method.overload(types...)` - Select specific method overload

```mermaid
graph LR
    subgraph "Object Creation Patterns"
        REFTYPE["Reference Types"]
        VALTYPE["Value Types"]
        NEWOBJ["class.new()"]
        ALLOCBOX["class.alloc()"]
        UNBOX["alloc().unbox()"]
    end
    
    subgraph "Field Operations"
        INSTFIELD["object.field(name)"]
        STATFIELD["class.field(name)"]
        GETVAL["field.value"]
        SETVAL["field.value = x"]
    end
    
    subgraph "Method Operations"
        INSTMETH["object.method(name)"]
        STATMETH["class.method(name)"]
        INVOKE["method.invoke(args)"]
        OVERLOAD["method.overload(types)"]
    end
    
    REFTYPE --> NEWOBJ
    VALTYPE --> ALLOCBOX
    ALLOCBOX --> UNBOX
    
    NEWOBJ --> INSTFIELD
    NEWOBJ --> INSTMETH
    
    INSTFIELD --> GETVAL
    INSTFIELD --> SETVAL
    
    INSTMETH --> INVOKE
    INSTMETH --> OVERLOAD
```

**Sources:** [test/agent/src/index.ts:296-306](), [test/agent/src/index.ts:430-470](), [test/agent/src/index.ts:526-575]()

## Practical Examples

### Basic Runtime Introspection

```typescript
Il2Cpp.perform(() => {
    // Access application domain and assemblies
    console.log(`Loaded assemblies: ${Il2Cpp.domain.assemblies.length}`);
    
    // Access specific assembly
    const mscorlib = Il2Cpp.domain.assembly("mscorlib");
    const gameAssembly = Il2Cpp.domain.assembly("GameAssembly");
    
    // Enumerate classes in assembly
    gameAssembly.image.classes.forEach(cls => {
        console.log(`Class: ${cls.fullName}`);
    });
    
    // Access specific class
    const stringClass = Il2Cpp.corlib.class("System.String");
    console.log(`String class size: ${stringClass.actualInstanceSize}`);
});
```

**Sources:** [test/agent/src/index.ts:79-87](), [test/agent/src/index.ts:97-101]()

### Object Creation and Field Access

```typescript
Il2Cpp.perform(() => {
    // Create value type instance
    const runtimeTypeHandle = Il2Cpp.corlib.class("System.RuntimeTypeHandle").alloc();
    runtimeTypeHandle.method(".ctor").invoke(ptr(0xdeadbeef));
    
    // Access field values
    const value = runtimeTypeHandle.field("value").value;
    console.log(`Field value: ${value}`);
    
    // Static field access
    const delimiter = Il2Cpp.corlib.class("System.Type").initialize().field("Delimiter");
    console.log(`Current delimiter: ${delimiter.value}`);
    delimiter.value = 48; // Modify static field
});
```

**Sources:** [test/agent/src/index.ts:385-389](), [test/agent/src/index.ts:437-449]()

### Method Invocation and Overloading

```typescript
Il2Cpp.perform(() => {
    // Basic method invocation
    const environment = Il2Cpp.corlib.class("System.Environment");
    const platform = environment.method("get_Platform").invoke();
    console.log(`Platform: ${platform.toString()}`);
    
    // Method overloading resolution
    const testClass = Il2Cpp.domain.assembly("GameAssembly").image.class("OverloadTest");
    const instance = testClass.new();
    
    // Select overload by parameter types
    const result = instance.method("A").overload("OverloadTest.Root").invoke(NULL);
    console.log(`Overload result: ${result}`);
});
```

**Sources:** [test/agent/src/index.ts:472-474](), [test/agent/src/index.ts:529-538]()

### Generic Type Manipulation

```typescript
Il2Cpp.perform(() => {
    // Inflate generic types
    const listGeneric = Il2Cpp.corlib.class("System.Collections.Generic.List`1");
    const stringListType = listGeneric.inflate(Il2Cpp.corlib.class("System.String"));
    
    // Create generic type instance
    const stringList = stringListType.new();
    
    // Access inflated method
    const addMethod = stringList.method("Add");
    addMethod.invoke(Il2Cpp.string("Hello World"));
});
```

**Sources:** [test/agent/src/index.ts:179-185](), [test/agent/src/index.ts:501-515]()

## String and Array Operations

The bridge provides specialized utilities for common IL2CPP object types:

### String Operations
- `Il2Cpp.string(content)` - Create IL2CPP string
- `string.content` - Get/set string content
- `string.length` - Get string length

### Array Operations  
- `Il2Cpp.array(elementType, elements)` - Create typed array
- `array.get(index)` - Get element at index
- `array.set(index, value)` - Set element at index

### Boxing Operations
- `Il2Cpp.boxed(value, type?)` - Box primitive values
- `object.unbox()` - Unbox value types
- `valueType.box()` - Box value type reference

```mermaid
graph TB
    subgraph "Utility Functions"
        STRINGUTIL["Il2Cpp.string(content)"]
        ARRAYUTIL["Il2Cpp.array(type, elements)"]
        BOXUTIL["Il2Cpp.boxed(value, type?)"]
    end
    
    subgraph "String Operations"
        STRCONTENT["string.content"]
        STRLEN["string.length"]
        STROBJ["string.object"]
    end
    
    subgraph "Array Operations"
        ARRGET["array.get(index)"]
        ARRSET["array.set(index, value)"]
        ARRLEN["array.length"]
    end
    
    subgraph "Boxing Operations"
        UNBOX["object.unbox()"]
        BOX["valueType.box()"]
        BOXEDVAL["boxed.field('m_value')"]
    end
    
    STRINGUTIL --> STRCONTENT
    STRINGUTIL --> STRLEN
    STRINGUTIL --> STROBJ
    
    ARRAYUTIL --> ARRGET
    ARRAYUTIL --> ARRSET
    ARRAYUTIL --> ARRLEN
    
    BOXUTIL --> UNBOX
    BOXUTIL --> BOX
    BOXUTIL --> BOXEDVAL
```

**Sources:** [test/agent/src/index.ts:264-282](), [test/agent/src/index.ts:284-293](), [test/agent/src/index.ts:308-346]()

## Advanced Runtime Scenarios

### Value Type Boxing/Unboxing

```typescript
Il2Cpp.perform(() => {
    // Create and manipulate boxed value types
    const boxedBool = Il2Cpp.boxed(false);
    console.log(`Boxed type: ${boxedBool.class.fullName}`);
    console.log(`Boxed value: ${boxedBool.field("m_value").value}`);
    
    // Unbox for direct manipulation
    const unboxed = boxedBool.unbox();
    unboxed.field("m_value").value = true;
    
    // Box/unbox chaining
    const chained = boxedBool.unbox().box().unbox().box();
});
```

**Sources:** [test/agent/src/index.ts:419-424]()

### Enum Value Handling

```typescript
Il2Cpp.perform(() => {
    // Access enum fields
    const dayOfWeek = Il2Cpp.corlib.class("System.DayOfWeek");
    const saturday = dayOfWeek.field("Saturday").value;
    
    // Use enum in method calls  
    const formatInfo = Il2Cpp.corlib.class("System.Globalization.DateTimeFormatInfo").new();
    const dayName = formatInfo.method("GetDayName").invoke(saturday);
    console.log(`Day name: ${dayName.content}`);
});
```

**Sources:** [test/agent/src/index.ts:391-393](), [test/agent/src/index.ts:476-481]()

### Reference Type Creation

```typescript
Il2Cpp.perform(() => {
    // Create references to value types for method calls
    const decimal = Il2Cpp.corlib.class("System.Decimal");
    const x = decimal.alloc().unbox();
    const y = decimal.alloc().unbox();
    
    x.method(".ctor").overload("System.Int32").invoke(-1234);
    y.method(".ctor").overload("System.Int32").invoke(777);
    
    // Create references for method parameters
    const xRef = Il2Cpp.reference(x);
    const yRef = Il2Cpp.reference(y);
    
    // Use references in method calls
    const compareMethod = decimal.method("FCallCompare");
    const result = compareMethod.invoke(xRef, yRef);
});
```

**Sources:** [test/agent/src/index.ts:483-499]()

---

# Page: Building & Testing

# Building & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [test/main.py](test/main.py)
- [unity/2017.4.40f1/Makefile](unity/2017.4.40f1/Makefile)
- [unity/2018.3.0f1/Makefile](unity/2018.3.0f1/Makefile)
- [unity/2019.3.0f1/Makefile](unity/2019.3.0f1/Makefile)
- [unity/2021.2.0f1/Makefile](unity/2021.2.0f1/Makefile)
- [unity/5.3.5f1/Makefile](unity/5.3.5f1/Makefile)
- [unity/common.mk](unity/common.mk)

</details>



This document covers the build system and testing infrastructure for frida-il2cpp-bridge. The project uses a sophisticated multi-stage build process that compiles TypeScript sources, builds IL2CPP assemblies across multiple Unity versions, and runs comprehensive tests using Frida's dynamic instrumentation capabilities.

For information about the CLI interface and dump functionality, see [Command-Line Interface](#4). For details about the test framework's assertion utilities and custom test architecture, see [Test Framework & Utilities](#7.2).

## Build System Overview

The frida-il2cpp-bridge build system is orchestrated by a root Makefile that coordinates TypeScript compilation, Unity version matrix building, and test execution. The system supports automated testing across multiple Unity versions ranging from 5.3.5f1 to 6000.1.0f1.

### Build Architecture Flow

```mermaid
graph TD
    DEV["Developer"]
    MAKE_ROOT["Makefile"]
    
    subgraph "TypeScript Compilation"
        TSPC_MAIN["tspc (main library)"]
        TSPC_AGENT["tspc -p test/agent"]
        DIST_OUT["dist/"]
        AGENT_DIST["test/agent/dist/"]
    end
    
    subgraph "Unity Build Matrix"
        UNITY_DIRS["unity/*/"]
        COMMON_MK["unity/common.mk"]
        VERSION_MK["unity/VERSION/Makefile"]
        DOWNLOAD["Unity Editor Download"]
        IL2CPP_BUILD["IL2CPP Compilation"]
        BUILD_OUT["build/*/out/GameAssembly.so"]
    end
    
    subgraph "Test Infrastructure"
        HOST_BUILD["build/host"]
        TEST_MAIN["test/main.py"]
        FRIDA_SESSION["Frida Test Session"]
    end
    
    DEV --> MAKE_ROOT
    MAKE_ROOT --> TSPC_MAIN
    MAKE_ROOT --> TSPC_AGENT
    MAKE_ROOT --> UNITY_DIRS
    MAKE_ROOT --> HOST_BUILD
    MAKE_ROOT --> TEST_MAIN
    
    TSPC_MAIN --> DIST_OUT
    TSPC_AGENT --> AGENT_DIST
    
    UNITY_DIRS --> COMMON_MK
    UNITY_DIRS --> VERSION_MK
    VERSION_MK --> DOWNLOAD
    DOWNLOAD --> IL2CPP_BUILD
    IL2CPP_BUILD --> BUILD_OUT
    
    DIST_OUT --> TEST_MAIN
    AGENT_DIST --> TEST_MAIN
    HOST_BUILD --> TEST_MAIN
    BUILD_OUT --> TEST_MAIN
    TEST_MAIN --> FRIDA_SESSION
```

Sources: [Makefile:1-36](), [unity/common.mk:1-104]()

## Core Build Targets

The build system provides several key targets accessible through the root Makefile:

| Target | Purpose | Dependencies |
|--------|---------|-------------|
| `dist` | Compile main TypeScript library | `node_modules`, TypeScript sources, `tsconfig.json` |
| `test` | Run complete test suite | `dist`, `test/agent/dist`, `build/host` |
| `assembly` | Build all Unity IL2CPP assemblies | Unity version directories |
| `clean` | Remove build artifacts | None |

### TypeScript Compilation Process

The build system uses `tspc` (TypeScript compiler with transformers) to compile both the main library and test agent:

```mermaid
graph LR
    TS_SRC["lib/ src/"]
    TS_CONFIG["tsconfig.json"]
    TSPC["tspc compiler"]
    DIST["dist/index.js + .d.ts"]
    
    AGENT_SRC["test/agent/src/"]
    AGENT_CONFIG["test/agent/tsconfig.json"]
    AGENT_DIST["test/agent/dist/"]
    
    TS_SRC --> TSPC
    TS_CONFIG --> TSPC
    TSPC --> DIST
    
    AGENT_SRC --> TSPC
    AGENT_CONFIG --> TSPC
    TSPC --> AGENT_DIST
```

The main library compilation is triggered by [Makefile:6-8]() and the test agent compilation by [Makefile:17-19]().

Sources: [Makefile:6-8](), [Makefile:17-19]()

## Unity Version Build Matrix

The project maintains support for multiple Unity versions through a systematic build matrix. Each Unity version has its own directory under `unity/` with version-specific build configurations.

### Unity Build Pipeline

```mermaid
graph TD
    CS_SRC["test/GameAssembly.cs"]
    
    subgraph "Per-Version Build"
        UNITY_DL["Unity Editor Download"]
        MCS_COMPILE["MCS Compilation"]
        DLL_OUT["build/VERSION/dll/GameAssembly.dll"]
        UNITY_LINKER["UnityLinker"]
        LINKED_DLL["build/VERSION/linked/GameAssembly.dll"]
        IL2CPP_CPP["IL2CPP C++ Generation"]  
        CPP_OUT["build/VERSION/cpp/GameAssembly.cpp"]
        IL2CPP_COMPILE["IL2CPP Native Compilation"]
        SO_OUT["build/VERSION/out/GameAssembly.so"]
    end
    
    CS_SRC --> MCS_COMPILE
    UNITY_DL --> MCS_COMPILE
    MCS_COMPILE --> DLL_OUT
    DLL_OUT --> UNITY_LINKER
    UNITY_LINKER --> LINKED_DLL
    LINKED_DLL --> IL2CPP_CPP
    IL2CPP_CPP --> CPP_OUT
    CPP_OUT --> IL2CPP_COMPILE
    IL2CPP_COMPILE --> SO_OUT
```

### Unity Version Configuration

Each Unity version follows the pattern defined in [unity/common.mk:26-53]():

- **DLL_TARGET**: `$(BUILD_DIR)/dll/%.dll` - Initial C# compilation
- **LINKED_DLL_TARGET**: `$(BUILD_DIR)/linked/%.dll` - After Unity linker processing  
- **CPP_TARGET**: `$(BUILD_DIR)/cpp/$(GENERATED_CPP_FILENAME).cpp` - Generated C++ code
- **ASSEMBLY_TARGET**: `$(BUILD_DIR)/out/%.so` - Final native shared library

The build process varies between Unity versions. For example:

- **Unity 5.3.5f1**: Uses `UnusedBytecodeStripper.exe` as linker [unity/5.3.5f1/Makefile:3]()
- **Unity 2018.3.0f1+**: Uses `UnityLinker.exe` [unity/2018.3.0f1/Makefile:5]()
- **Unity 2021.2.0f1+**: Uses native `UnityLinker` binary [unity/2021.2.0f1/Makefile:5]()

Sources: [unity/common.mk:26-53](), [unity/5.3.5f1/Makefile:3](), [unity/2018.3.0f1/Makefile:5](), [unity/2021.2.0f1/Makefile:5]()

## Test Framework Architecture

The test system uses a Python orchestrator that spawns Frida sessions to inject TypeScript test agents into native IL2CPP applications.

### Test Execution Flow

```mermaid
graph TD
    MAKE_TEST["make test"]
    TEST_MAIN["test/main.py TestRunner"]
    
    subgraph "Per Unity Version"
        HOST_SPAWN["frida.spawn(build/host)"]
        FRIDA_ATTACH["frida.attach(host)"]
        SCRIPT_CREATE["session.create_script()"]
        AGENT_INJECT["Agent Injection"]
        TEST_EXEC["Test Execution"]
        RESULTS["Test Results Collection"]
    end
    
    MAKE_TEST --> TEST_MAIN
    TEST_MAIN --> HOST_SPAWN
    HOST_SPAWN --> FRIDA_ATTACH
    FRIDA_ATTACH --> SCRIPT_CREATE
    SCRIPT_CREATE --> AGENT_INJECT
    AGENT_INJECT --> TEST_EXEC
    TEST_EXEC --> RESULTS
    
    subgraph "Test Assets"
        HOST_BIN["build/host"]
        AGENT_JS["test/agent/dist/index.js"]
        GAME_SO["build/VERSION/out/GameAssembly.so"]
    end
    
    HOST_BIN --> HOST_SPAWN
    AGENT_JS --> SCRIPT_CREATE
    GAME_SO --> HOST_SPAWN
```

### TestRunner Implementation

The `TestRunner` class in [test/main.py:11-56]() coordinates test execution:

- **Initialization**: Takes a `build_path` parameter pointing to a Unity version's build directory
- **Preparation**: Creates Frida session and injects the test agent script
- **Execution**: Runs tests with a 10-second timeout
- **Result Collection**: Aggregates passed/failed test results via Frida message passing

The test agent script is loaded from [test/main.py:12]() with Unity version and source map path substitutions [test/main.py:26-30]().

Sources: [test/main.py:11-56](), [test/main.py:12](), [test/main.py:26-30]()

## Build Process Details

### Native Host Application

The test system builds a simple native host application from [test/host.c]() that loads IL2CPP shared libraries:

```bash
gcc -o build/host test/host.c
```

This host is spawned by Frida and serves as the target process for IL2CPP library injection [test/main.py:19]().

### Unity Editor Management

The build system automatically downloads Unity editors for each supported version. The download process is handled in [unity/common.mk:57-78]():

1. **Download**: Uses `curl` to fetch Unity editor archives from `netstorage.unity3d.com`
2. **Extraction**: Extracts editors using `tar` 
3. **Support Libraries**: Downloads additional IL2CPP support libraries for Unity 2019.4.0f1+

Each Unity version defines its `UNITY_CHANGESET` for specific editor builds [unity/2019.3.0f1/Makefile:1]().

### Dependency Management

The build system manages dependencies through:

- **Node.js**: `npm i` installs TypeScript compilation dependencies [Makefile:10-12]()
- **Unity Mono**: Uses bundled Mono runtime for C# compilation [unity/common.mk:15-16]()
- **IL2CPP Tools**: Unity-provided IL2CPP compiler and linker tools

Sources: [test/main.py:19](), [unity/common.mk:57-78](), [unity/2019.3.0f1/Makefile:1](), [Makefile:10-12](), [unity/common.mk:15-16]()

## Running Tests

To execute the complete test suite:

```bash
make test
```

This command will:
1. Compile the main TypeScript library
2. Compile the TypeScript test agent  
3. Build the native host application
4. Execute tests across all available Unity versions
5. Report aggregated results

The test runner provides colored output showing pass/fail status for each Unity version and individual test cases [test/main.py:68-85]().

Sources: [test/main.py:68-85]()

---

# Page: Unity Version Test Matrix

# Testing Against Different Unity Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unity/2017.4.40f1/Makefile](unity/2017.4.40f1/Makefile)
- [unity/2018.3.0f1/Makefile](unity/2018.3.0f1/Makefile)
- [unity/2019.3.0f1/Makefile](unity/2019.3.0f1/Makefile)
- [unity/2021.2.0f1/Makefile](unity/2021.2.0f1/Makefile)
- [unity/5.3.5f1/Makefile](unity/5.3.5f1/Makefile)
- [unity/common.mk](unity/common.mk)

</details>



## Purpose and Scope

This document explains how frida-il2cpp-bridge is tested against various Unity versions to ensure compatibility across different IL2CPP implementations. The testing framework compiles the same C# test code with different Unity IL2CPP versions and verifies that the bridge correctly interacts with each version's unique implementation details.

For information about the test framework itself and how to write new tests, see [Test Framework](#7.2).

Sources: [Makefile:13-15](), [test/main.py:1-89]()

## Testing Architecture Overview

The testing architecture is designed to validate frida-il2cpp-bridge functionality across multiple Unity versions by compiling the same test code with different Unity IL2CPP compilers and executing tests against each generated binary.

```mermaid
flowchart TD
    subgraph "Test Preparation"
        CS["test/GameAssembly.cs"] --> |"Compile to DLL"| DLL["Unity Version DLL"]
        DLL --> |"Unity Linker"| LinkedDLL["Linked DLL"]
        LinkedDLL --> |"IL2CPP Convert"| CPP["Generated C++ Code"]
        CPP --> |"C++ Compile"| SO["GameAssembly.so"]
    end

    subgraph "Test Execution"
        Host["build/host Process"] --> |"Load"| SO
        TestRunner["test/main.py"] --> |"spawn"| Host
        TestRunner --> |"frida.attach"| Session["Frida Session"]
        Session --> |"create_script"| Agent["Test Agent"]
        Agent --> |"Test Cases"| Bridge["frida-il2cpp-bridge"]
        Bridge --> |"Interact"| SO
    end

    subgraph "Unity Versions" 
        Unity2017["2017.4.40f1"]
        Unity2018["2018.3.0f1"]
        Unity2019["2019.3.0f1"]
        Unity2021["2021.2.0f1"]
        Unity535["5.3.5f1"]
    end

    Unity2017 & Unity2018 & Unity2019 & Unity2021 & Unity535 --> CS
```

Sources: [Makefile:13-15](), [unity/common.mk:35-52](), [test/main.py:11-46]()

## Building Assemblies for Each Unity Version

The testing system builds the same C# code (`test/GameAssembly.cs`) with different Unity versions' IL2CPP compilers to generate version-specific native libraries.

### Build Process

```mermaid
flowchart LR
    subgraph "Test Build Flow"
        direction TB
        CS["test/GameAssembly.cs"] --> DLL["$(BUILD_DIR)/dll/GameAssembly.dll"]
        DLL --> LinkedDLL["$(BUILD_DIR)/linked/GameAssembly.dll"]
        LinkedDLL --> CPP["$(BUILD_DIR)/cpp/Generated C++ Code"]
        CPP --> SO["$(BUILD_DIR)/out/GameAssembly.so"]
    end

    subgraph "Unity Version-Specific Tools"
        MCS["Unity MCS Compiler"]
        Linker["Unity Linker/UnusedBytecodeStripper"]
        IL2CPP["IL2CPP Converter"]
        CppCompiler["C++ Compiler"]
    end

    MCS --> DLL
    Linker --> LinkedDLL
    IL2CPP --> CPP
    CppCompiler --> SO
```

Each Unity version has a dedicated Makefile that defines the specific tools and options for building the test assembly. The build process includes:

1. **C# Compilation**: The test code is compiled to a .NET DLL using the Unity MCS compiler
2. **Linking**: The DLL is processed with the Unity Linker to strip unnecessary code
3. **IL2CPP Conversion**: The linked DLL is converted to C++ code using IL2CPP
4. **C++ Compilation**: The generated C++ code is compiled to a native library

Sources: [unity/common.mk:35-52](), [unity/2019.3.0f1/Makefile:12-42](), [unity/2021.2.0f1/Makefile:10-41](), [unity/2018.3.0f1/Makefile:12-40](), [unity/2017.4.40f1/Makefile:12-38](), [unity/5.3.5f1/Makefile:10-37]()

### Version-Specific Configuration

Each Unity version requires specific configuration for the IL2CPP build process. The following table shows key differences between Unity versions:

| Unity Version | .NET Profile | Unity Linker | IL2CPP Parameters |
|---------------|-------------|--------------|-------------------|
| 5.3.5f1       | net20      | UnusedBytecodeStripper.exe | Basic parameters |
| 2017.4.40f1   | net20      | UnityLinker.exe | --disable-keep-facades |
| 2018.3.0f1    | net20      | UnityLinker.exe | --disable-keep-facades |
| 2019.3.0f1    | unityaot   | UnityLinker.exe | More advanced options |
| 2021.2.0f1    | unityaot-linux | UnityLinker (native) | Additional baselib support |

Sources: [unity/2019.3.0f1/Makefile:5-22](), [unity/2021.2.0f1/Makefile:5-20](), [unity/2018.3.0f1/Makefile:5-21](), [unity/2017.4.40f1/Makefile:5-21](), [unity/5.3.5f1/Makefile:3-19]()

## Unity Editor Download and Setup

The testing infrastructure automatically downloads the correct Unity Editor version for each target:

```mermaid
flowchart TD
    subgraph "Unity Editor Preparation"
        CheckEditor["Check if Editor exists"] -->|"Not found"| Download["Download Unity Editor"]
        Download --> Extract["Extract Editor"]
        Extract --> AdditionalSupport["Download IL2CPP Support if needed"]
        
        CheckEditor -->|"Found"| UseExisting["Use existing Editor"]
    end
```

The `common.mk` file automatically downloads the Unity Editor for the required version using the Unity changeset hash defined in each version's Makefile:

```
$(EDITOR_DIR):
	@ $(ECHO) downloading editor...
	@ $(CURL) https://netstorage.unity3d.com/unity/$(UNITY_CHANGESET)/LinuxEditorInstaller/Unity.tar.xz -O
	@ $(ECHO) extracting editor...
	@ tar -xf Unity.tar.xz
```

For Unity 2019.4.0f1 and later, additional IL2CPP support is downloaded:

```
ifeq "$(call VER_GTE,$(UNITY_VERSION),2019.4.0f1)" "YES"
	@ $(ECHO) downloading editor support...
	@ $(CURL) https://download.unity3d.com/download_unity/$(UNITY_CHANGESET)/LinuxEditorTargetInstaller/UnitySetup-Linux-IL2CPP-Support-for-Editor-$(UNITY_VERSION).tar.xz -o Support.tar.xz
```

Sources: [unity/common.mk:57-78](), [unity/2019.3.0f1/Makefile:1](), [unity/2021.2.0f1/Makefile:1](), [unity/2018.3.0f1/Makefile:1](), [unity/2017.4.40f1/Makefile:1]()

## Test Runner Implementation

The test runner (`test/main.py`) orchestrates the execution of tests against each Unity version:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant TestRunner as "TestRunner"
    participant Frida as "Frida"
    participant Host as "Host Process"
    participant Script as "Test Script"
    
    Main->>TestRunner: Create(build_path)
    TestRunner->>Frida: spawn(host, build_path)
    activate Host
    
    TestRunner->>TestRunner: prepare()
    TestRunner->>Frida: attach(host)
    Frida->>Host: Attach
    TestRunner->>Script: create_script(agent_code)
    TestRunner->>Script: on("message", on_message)
    TestRunner->>Script: load()
    
    TestRunner->>TestRunner: run()
    TestRunner->>Frida: resume(host)
    Script->>Host: Execute tests
    Host->>Script: Test results
    Script->>TestRunner: Messages with test outcomes
    
    TestRunner->>TestRunner: on_message()
    TestRunner->>TestRunner: Record passed/failed tests
    
    Script-->>TestRunner: Complete signal
    TestRunner->>TestRunner: stop()
    TestRunner->>Script: unload()
    TestRunner->>Frida: kill(host)
    deactivate Host
    
    TestRunner-->>Main: Results
    Main->>Main: Print summary
```

The `TestRunner` class:
1. Spawns a host process (`build/host`) for each Unity version
2. Attaches to the host with Frida
3. Loads the test agent script
4. Runs tests against the Unity-specific `GameAssembly.so`
5. Collects and reports test results

Sources: [test/main.py:11-87]()

## Test Agent Structure

The test agent is a JavaScript application that runs within the context of the host process and leverages frida-il2cpp-bridge to test functionality against each Unity version's IL2CPP implementation.

```mermaid
flowchart TD
    subgraph "Test Agent"
        Agent["Test Agent"] --> Bridge["frida-il2cpp-bridge"]
        Agent --> TestCases["Test Cases"]
        Agent --> Assert["Assertion Library"]
    end
    
    Bridge --> IL2CPP["GameAssembly.so IL2CPP Runtime"]
    
    subgraph "Host Process"
        IL2CPP
    end
    
    TestCases --> Results["Test Results"]
    Results --> TestRunner["Python Test Runner"]
```

The test agent is built using TypeScript and compiled to JavaScript:

```
test/agent/dist: node_modules $(shell find test/agent/src) test/agent/tsconfig.json
	@ npm exec tspc -- -p test/agent
```

When the agent runs, it substitutes the Unity version being tested:

```python
self.script = session.create_script(
    source=self.AGENT_PATH.read_text(encoding="utf-8")
    .replace("$UNITY_VERSION", self.unity_version)
    .replace(
        "$SOURCE_MAP_PATH",
        str(self.AGENT_PATH.with_name("index.js.map")),
    ),
    name=self.unity_version,
)
```

Sources: [Makefile:17-19](), [test/main.py:24-32]()

## Test Subject Definition

The `test/GameAssembly.cs` file defines the C# classes, structures, and interfaces that are used to test the frida-il2cpp-bridge functionality. It includes:

1. Basic classes and inheritance hierarchies
2. Method overloading cases
3. Generics implementation
4. Enums and structs
5. Static and instance fields
6. Interface implementations
7. Nested classes

This comprehensive test subject ensures that frida-il2cpp-bridge correctly handles all the aspects of IL2CPP compiled code across different Unity versions.

Sources: [test/GameAssembly.cs:1-331]()

## Adding Support for a New Unity Version

To add support for a new Unity version, follow these steps:

1. Create a new directory in the `unity` folder named after the Unity version (e.g., `unity/2022.3.0f1/`)
2. Create a `Makefile` in the new directory, using an existing version's Makefile as a template
3. Set the `UNITY_CHANGESET` variable to the changeset hash for the target Unity version
4. Adjust IL2CPP and Linker parameters as needed for the new version

The new version will automatically be included in the testing process when running `make test`.

Sources: [unity/common.mk:1-104](), [unity/2021.2.0f1/Makefile:1-42]()

## Supported Unity Versions

The project currently tests against the following Unity versions:

| Unity Version | IL2CPP Version | .NET Profile |
|---------------|----------------|-------------|
| 5.3.5f1       | Early IL2CPP   | net20       |
| 2017.4.40f1   | Legacy IL2CPP   | net20       |
| 2018.3.0f1    | Transitional IL2CPP | net20       |
| 2019.3.0f1    | Modern IL2CPP   | unityaot    |
| 2021.2.0f1    | Current IL2CPP  | unityaot-linux |

This range of versions ensures compatibility with Unity games released over a span of several years, covering major evolutions in the IL2CPP backend.

Sources: [unity/5.3.5f1/Makefile:1-50](), [unity/2017.4.40f1/Makefile:1-39](), [unity/2018.3.0f1/Makefile:1-41](), [unity/2019.3.0f1/Makefile:1-43](), [unity/2021.2.0f1/Makefile:1-42]()

---

# Page: Test Framework & Utilities

# Test Framework & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [test/agent/src/assert.ts](test/agent/src/assert.ts)
- [test/agent/src/index.ts](test/agent/src/index.ts)
- [test/main.py](test/main.py)

</details>



This document covers the custom test framework and assertion utilities used to validate frida-il2cpp-bridge functionality across multiple Unity versions. The framework consists of a TypeScript-based assertion library that runs within Frida scripts and a Python test orchestrator that manages test execution.

For information about the Unity version testing matrix and IL2CPP compilation pipeline, see [Unity Version Test Matrix](#7.1). For details about the overall building and testing process, see [Building & Testing](#7).

## Test Architecture Overview

The test framework employs a multi-process architecture where Python spawns native test targets, injects Frida agents containing TypeScript test code, and collects results through message passing.

```mermaid
graph TB
    subgraph "Python Test Runner"
        TestRunner["TestRunner"]
        main_py["main()"]
        on_message["on_message()"]
    end
    
    subgraph "Native Test Target"
        host_process["build/host"]
        game_assembly["GameAssembly.so"]
    end
    
    subgraph "Frida Agent"
        agent_index["test/agent/src/index.ts"]
        test_func["test()"]
        assert_lib["assert.ts"]
        Il2Cpp_perform["Il2Cpp.perform()"]
    end
    
    subgraph "Test Execution Flow"
        frida_spawn["frida.spawn()"]
        frida_attach["frida.attach()"]
        script_create["script.create()"]
        message_send["send()"]
    end
    
    TestRunner --> frida_spawn
    frida_spawn --> host_process
    host_process --> game_assembly
    TestRunner --> frida_attach
    frida_attach --> script_create
    script_create --> agent_index
    agent_index --> Il2Cpp_perform
    Il2Cpp_perform --> test_func
    test_func --> assert_lib
    assert_lib --> message_send
    message_send --> on_message
    on_message --> TestRunner
    
    main_py --> TestRunner
```

Sources: [test/main.py:11-56](), [test/agent/src/index.ts:1-577](), [test/agent/src/assert.ts:1-74]()

## Custom Assertion Framework

The test framework includes a custom assertion library implemented in TypeScript that provides fluent assertion syntax within the Frida context.

### Core Test Function

The `test()` function serves as the primary test case wrapper, handling exception capture and result reporting:

```typescript
function test(name: string, block: () => void)
```

Each test case executes within a try-catch block, sending success or failure messages back to the Python runner via Frida's `send()` mechanism.

### Assertion API

The `assert()` function provides a fluent interface for making assertions with two distinct return types:

- `ValueAssertion<T>` for direct value comparisons
- `CallbackAssertion` for exception testing

Key assertion methods include:
- `is(expected)` - Tests equality with special handling for arrays and NativePointer objects
- `not(unexpected)` - Tests inequality 
- `throws(expectedMessage)` - Tests that callbacks throw expected exceptions

The framework handles IL2CPP-specific types like `NativePointer` and `NativeStruct` through custom equality comparison logic in the `eq()` function.

Sources: [test/agent/src/assert.ts:1-14](), [test/agent/src/assert.ts:21-58](), [test/agent/src/assert.ts:69-71]()

## Test Execution Pipeline

The test execution follows a structured pipeline from Python orchestration to TypeScript assertion validation.

```mermaid
graph TB
    subgraph "Test Initialization"
        build_detection["Detect build directories"]
        TestRunner_init["TestRunner.__init__()"]
        frida_spawn_host["frida.spawn(host)"]
    end
    
    subgraph "Script Preparation"
        agent_read["Read agent/dist/index.js"]
        template_replace["Replace $UNITY_VERSION, $SOURCE_MAP_PATH"]
        script_create_session["session.create_script()"]
        script_load["script.load()"]
    end
    
    subgraph "Test Execution"
        frida_resume["frida.resume()"]
        Il2Cpp_perform_exec["Il2Cpp.perform() execution"]
        test_cases["Individual test() calls"]
        send_results["send() results"]
    end
    
    subgraph "Result Collection"
        on_message_handler["on_message handler"]
        passed_failed_sort["Sort passed/failed"]
        timeout_check["10 second timeout"]
        cleanup["script.unload(), frida.kill()"]
    end
    
    build_detection --> TestRunner_init
    TestRunner_init --> frida_spawn_host
    frida_spawn_host --> agent_read
    agent_read --> template_replace
    template_replace --> script_create_session
    script_create_session --> script_load
    script_load --> frida_resume
    frida_resume --> Il2Cpp_perform_exec
    Il2Cpp_perform_exec --> test_cases
    test_cases --> send_results
    send_results --> on_message_handler
    on_message_handler --> passed_failed_sort
    passed_failed_sort --> timeout_check
    timeout_check --> cleanup
```

Sources: [test/main.py:14-45](), [test/main.py:47-56](), [test/agent/src/index.ts:5-577]()

## Test Structure and Organization

The test suite is organized around comprehensive validation of Il2Cpp API functionality with over 100 individual test cases covering:

### Core API Testing
- Unity version detection and application metadata
- Domain and assembly enumeration
- Image and class introspection
- Type system validation

### Advanced Feature Testing  
- Generic type inflation and inheritance hierarchies
- Method overloading resolution
- Boxing/unboxing of value types and enums
- Array and string manipulation
- Field and method invocation

### Edge Case Validation
- Null handling and error conditions
- Static vs instance member disambiguation
- Complex type hierarchies and nested classes
- Memory management and object lifecycle

Each test follows the pattern:
```typescript
test("Test description", () => {
    assert(actual_value).is(expected_value);
    assert(() => error_condition()).throws("expected error message");
});
```

Sources: [test/agent/src/index.ts:6-575]()

## Message-Based Communication

The framework uses Frida's message passing system to communicate between the injected TypeScript agent and the Python test runner.

### Message Types

**Test Result Messages:**
```typescript
send({ name: string, exception?: string })
```

**Control Messages:**
```typescript
send({ action: "stop" })
```

The Python `on_message()` handler processes these messages to categorize results into `passed` and `failed` arrays, with automatic test completion triggered by the "stop" action.

### Timeout and Error Handling

The test runner implements a 10-second timeout mechanism using Python's `Semaphore` class, ensuring tests don't hang indefinitely. Failed assertions include stack traces for debugging.

Sources: [test/agent/src/assert.ts:4-6](), [test/agent/src/index.ts:576](), [test/main.py:37-40](), [test/main.py:47-55]()

## Build Integration

The test framework integrates with the project's Makefile-based build system:

| Target | Dependencies | Purpose |
|--------|-------------|---------|
| `test` | `dist`, `test/agent/dist`, `build/host` | Execute full test suite |
| `test/agent/dist` | TypeScript source files | Compile test agent |
| `build/host` | `test/host.c` | Build native test harness |

The test execution requires the main library (`dist`), compiled test agent (`test/agent/dist`), and native host executable (`build/host`) to be built before running.

Sources: [Makefile:14-23]()

---

# Page: IL2CPP Type System Deep Dive

# IL2CPP Type System Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/GameAssembly.cs](test/GameAssembly.cs)

</details>



This document explores the complexities of IL2CPP's type system through detailed analysis of real-world test cases and type hierarchies. The IL2CPP type system handles intricate scenarios including complex inheritance chains, generic type instantiation, method overload resolution, and nested type definitions.

Understanding these type system internals is crucial for advanced usage of frida-il2cpp-bridge, particularly when dealing with complex applications that use sophisticated .NET type patterns.

For basic API usage, see [Classes & Types](#5.2). For advanced generic handling, see [Generic Type Handling](#9.1).

## Complex Type Hierarchies in Practice

The [test/GameAssembly.cs]() file contains sophisticated type hierarchies that demonstrate IL2CPP's type system capabilities. These test cases reveal how IL2CPP handles real-world scenarios including deep inheritance chains, generic constraints, and complex method overload resolution.

### Test Case Overview

The test assembly defines multiple type hierarchy patterns:

| Pattern | Example Classes | Purpose |
|---------|----------------|---------|
| Basic Inheritance | `Class`, `Interface` | Basic class-interface relationship |
| Overload Resolution | `OverloadTest.Root` → `Child1` → `Child11` | Complex method dispatch |
| Generic Instantiation | `AbstractGenericClass<T,U>` variations | Generic type handling |
| Nested Types | `Class.InnerClass.InnerInnerClass` | Nested type resolution |
| Value Types | `Struct`, `EmptyStruct` | Struct handling |
| Enumerations | `Enum`, `LongEnum`, `EmptyEnum` | Enum type variations |

Sources:
- test/GameAssembly.cs:1-331

## Complex Inheritance Chains

The test assembly demonstrates sophisticated inheritance patterns that IL2CPP must handle correctly. The `OverloadTest` class family shows how method resolution works across inheritance hierarchies.

### OverloadTest Hierarchy Structure

```mermaid
classDiagram
    class "OverloadTest" {
        +int a
        +OverloadTest(int b)
        +int A(Child3 instance)
        +int A(Root instance)
        +int A(Child1 instance)
        +int A~T~(Child4~Child4~T~~ instance)
        +int A(Child41~Child1,Child2~ instance)
        +int B(Root a, Child1 b)
        +int B(Child1 a, Root b)
        +static int D(Child1 a)
        +int D(Root a)
    }
    
    class "OverloadTest.Nested" {
        +Nested(int b)
        +int A(Child2 instance)
        +new int C()
    }
    
    class "Root" {
    }
    
    class "Child1" {
    }
    
    class "Child11" {
    }
    
    class "Child2" {
    }
    
    class "Child3" {
    }
    
    class "Child31" {
    }
    
    class "Child311" {
    }
    
    class "Child4~T~" {
    }
    
    class "Child41~T,U~" {
    }
    
    "OverloadTest" <|-- "OverloadTest.Nested"
    "Root" <|-- "Child1"
    "Child1" <|-- "Child11"
    "Root" <|-- "Child2"
    "Root" <|-- "Child3"
    "Child3" <|-- "Child31"
    "Child31" <|-- "Child311"
    "Root" <|-- "Child4~T~"
    "Child4~T~" <|-- "Child41~T,U~"
```

This hierarchy tests IL2CPP's ability to resolve method overloads correctly when dealing with inheritance relationships, including scenarios where methods are overridden, hidden with `new`, or involve generic type parameters.

Sources:
- test/GameAssembly.cs:36-166

## Generic Type Instantiation Patterns

IL2CPP handles generic types through a sophisticated instantiation system. The test assembly demonstrates three distinct patterns of generic type usage that showcase different levels of type parameter resolution.

### Generic Instantiation Hierarchy

```mermaid
classDiagram
    class "AbstractGenericClass~T,U~" {
        <<abstract>>
    }
    
    class "PartiallyInflatedClass~T~" {
        +inherits AbstractGenericClass~T,String~
    }
    
    class "InflatedClass" {
        +inherits AbstractGenericClass~String,String~
    }
    
    "AbstractGenericClass~T,U~" <|-- "PartiallyInflatedClass~T~"
    "AbstractGenericClass~T,U~" <|-- "InflatedClass"
```

### Generic Type Resolution States

| Type | Generic Parameters | Resolution State | IL2CPP Behavior |
|------|-------------------|------------------|-----------------|
| `AbstractGenericClass<T,U>` | T, U unbound | Generic Definition | Creates template structure |
| `PartiallyInflatedClass<T>` | T unbound, U=String | Partially Inflated | Binds one parameter, keeps other generic |
| `InflatedClass` | T=String, U=String | Fully Inflated | Creates concrete type instance |

This pattern tests IL2CPP's ability to handle partial generic specialization, where some type parameters are bound while others remain generic.

Sources:
- test/GameAssembly.cs:168-181

## Method Inflation and Generic Resolution

The `MethodInflateTest` namespace demonstrates IL2CPP's method inflation system, where generic methods are specialized for specific type arguments. This process involves complex resolution logic for method overloads within generic class hierarchies.

### Method Inflation Test Hierarchy

```mermaid
classDiagram
    class "MethodInflateTest.Parent~ClassType~" {
        +static int A~T~()
        +static int A~T,U~()
        +static int B()
        +static int B~T~(T a)
        +static int B~T,U~()
        +static int C(ClassType a)
        +static int C~T~(T a)
        +static int C~T~(String a)
        +static int D(ClassType a)
    }
    
    class "MethodInflateTest.Child" {
        +static int A~T,U,V~()
        +inherits Parent~System.Object~
    }
    
    "MethodInflateTest.Parent~ClassType~" <|-- "MethodInflateTest.Child"
```

### Method Resolution Complexity

The test cases demonstrate several challenging scenarios:

| Method Pattern | Challenge | Example |
|---------------|-----------|---------|
| Generic Overloads | Multiple generic arities | `A<T>()` vs `A<T,U>()` vs `A<T,U,V>()` |
| Mixed Generic/Non-Generic | Generic and non-generic variants | `B()` vs `B<T>(T a)` vs `B<T,U>()` |
| Class Type Parameters | Methods using class generics | `C(ClassType a)` where `ClassType` is class parameter |
| Type Constraint Overloads | Same signature, different constraints | `C<T>(T a)` vs `C<T>(String a)` |

This complexity tests IL2CPP's ability to correctly resolve method calls when multiple generic and non-generic overloads exist within inherited generic classes.

Sources:
- test/GameAssembly.cs:286-330

## Nested Type Hierarchies

IL2CPP supports arbitrarily deep nested type definitions. The test assembly includes nested classes that demonstrate how IL2CPP handles type name resolution and member access across nested scopes.

### Nested Class Structure

```mermaid
classDiagram
    class "Class" {
        +static int sfield
        +int field
        +static Enum enumfield
        +void Method(bool* pointer, ref bool reference, bool[] array)
        +static void StaticGenericMethod~T,U~(T t, U u)
    }
    
    class "Class.InnerClass" {
    }
    
    class "Class.InnerClass.InnerInnerClass" {
    }
    
    "Class" +-- "Class.InnerClass"
    "Class.InnerClass" +-- "Class.InnerClass.InnerInnerClass"
```

### IL2CPP Test Classes

The test assembly includes specialized classes for testing IL2CPP bridge functionality:

```mermaid
classDiagram
    class "Il2CppClassTest" {
    }
    
    class "Il2CppClassTest.HierarchyTest" {
    }
    
    class "Il2CppClassTest.GenericsTest" {
        +inherits List~Int32~
    }
    
    class "Il2CppObjectTest" {
        +static int F
        +int G
        +static int A(int a)
        +int A(string a)
        +static int B()
        +static int C(int a)
        +int C()
    }
    
    class "Il2CppObjectTest.BaseTest" {
        +Il2CppObjectTest D()
    }
    
    class "Il2CppObjectTest.MemberLookupTest" {
        +new static int G
        +int H
        +new static void C()
        +static void D()
        +void D(int a)
    }
    
    "Il2CppClassTest" <|-- "Il2CppClassTest.HierarchyTest"
    "Il2CppClassTest" <|-- "Il2CppClassTest.GenericsTest"
    "Il2CppObjectTest" <|-- "Il2CppObjectTest.BaseTest"
    "Il2CppObjectTest" <|-- "Il2CppObjectTest.MemberLookupTest"
```

These specialized test classes validate frida-il2cpp-bridge's ability to correctly navigate nested type definitions and resolve member conflicts when methods or fields are hidden using the `new` keyword.

Sources:
- test/GameAssembly.cs:3-34, 193-259

## Value Type and Enumeration Handling

IL2CPP's type system includes sophisticated handling of value types and enumerations. The test assembly demonstrates various value type patterns that frida-il2cpp-bridge must handle correctly.

### Value Type Variations

```mermaid
classDiagram
    class "Struct" {
        <<struct>>
    }
    
    class "EmptyStruct" {
        <<struct>>
    }
    
    class "Enum" {
        <<enumeration>>
        First
        Second
        Third
    }
    
    class "LongEnum" {
        <<enumeration>>
        +underlying: ulong
        First
        Second
        Third
    }
    
    class "EmptyEnum" {
        <<enumeration>>
    }
```

### Enumeration Type Complexity

| Enumeration | Underlying Type | Usage Context | IL2CPP Considerations |
|-------------|----------------|---------------|---------------------|
| `Enum` | `int` (default) | Static field assignment | Default enum handling |
| `LongEnum` | `ulong` | Explicit underlying type | Size and alignment handling |
| `EmptyEnum` | `int` (default) | No defined values | Empty enum edge case |

The test demonstrates enum usage in static field initialization: `Class.enumfield = Enum.Second`, which tests IL2CPP's static constructor and enum value assignment mechanisms.

Sources:
- test/GameAssembly.cs:183-191, 261-278

## Complex Method Overload Resolution

The test assembly demonstrates challenging method overload scenarios that IL2CPP must resolve correctly. These cases test the type system's ability to handle complex parameter matching and inheritance relationships.

### Method Overload Resolution Flow

```mermaid
flowchart TD
    A["Method Call"] --> B["Find Declaring Type"]
    B --> C["Collect All Methods with Name"]
    C --> D["Filter by Parameter Count"]
    D --> E["Score Each Candidate"]
    E --> F["Check Inheritance Distance"]
    F --> G["Check Generic Constraints"]
    G --> H["Select Best Match"]
    H --> I["Invoke Selected Method"]
    
    subgraph "Scoring Criteria"
        J["Exact Type Match: Score 0"]
        K["Inheritance Match: Score > 0"]
        L["Generic Constraint: Score varies"]
        M["Boxing/Unboxing: Penalty"]
    end
    
    E --> J
    E --> K
    E --> L
    E --> M
```

### Complex Overload Test Cases

The `OverloadTest` class demonstrates several challenging scenarios:

| Method Group | Overload Challenge | Resolution Criteria |
|--------------|-------------------|-------------------|
| `A(...)` | Mixed inheritance and generics | `Child3` vs `Root` vs `Child1` vs `Child4<Root>` vs generic `Child4<Child4<T>>` |
| `B(...)` | Parameter order dependency | `B(Root, Child1)` vs `B(Child1, Root)` |
| `C(...)` | Optional parameters vs overloads | `C()` vs `C(int)` |
| `D(...)` | Static vs instance resolution | `static D(Child1)` vs `instance D(Root)` |
| `E(...)` | Deep inheritance chains | `E(Child11, Root)` vs `E(Root, Child1)` |

Sources:
- test/GameAssembly.cs:36-166

## Value Type Handling

IL2CPP treats value types (.NET structs) differently from reference types:

1. Value types are stored directly in the memory location, without an object header
2. When passed as parameters, they may be passed by value or by reference
3. When used as fields, they are embedded within the containing object's memory
4. Boxing occurs when value types need to be treated as reference types

frida-il2cpp-bridge handles these complexities by:

- Detecting when a type is a value type
- Properly handling memory layout differences
- Supporting boxing and unboxing operations
- Managing memory allocation for value type arrays

Sources:
- test/GameAssembly.cs:183-191

## Summary

Understanding IL2CPP internals is crucial for effectively using frida-il2cpp-bridge. The IL2CPP system creates native representations of .NET concepts, and the bridge provides JavaScript abstractions over these native structures.

By maintaining mappings between JavaScript objects and IL2CPP's native memory layout, frida-il2cpp-bridge enables powerful runtime analysis and manipulation capabilities for Unity applications.

For more information about advanced usage patterns such as generic type handling and value type operations, see [Generic Type Handling](#9.1) and [Value Type Boxing & Unboxing](#9.2).

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/exports.ts](lib/exports.ts)
- [lib/structs/assembly.ts](lib/structs/assembly.ts)
- [lib/structs/thread.ts](lib/structs/thread.ts)
- [lib/structs/type.ts](lib/structs/type.ts)
- [test/GameAssembly.cs](test/GameAssembly.cs)

</details>



This document covers advanced usage scenarios and internal implementation details of frida-il2cpp-bridge that go beyond basic API usage. It explores complex runtime manipulation techniques, internal architecture patterns, and sophisticated type system handling.

For basic API usage and examples, see [Examples & Usage Patterns](#6). For deep dives into specific type system mechanics, see [IL2CPP Type System Deep Dive](#8).

## Native Structure Abstractions

The frida-il2cpp-bridge architecture is built around a sophisticated native structure abstraction layer that provides high-level interfaces to IL2CPP runtime structures. These abstractions handle the complexity of different Unity versions and platform-specific implementations.

### NativeStruct Foundation

All core IL2CPP entities inherit from a `NativeStruct` base class that provides memory management and lazy initialization patterns. Key implementations include:

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `Il2Cpp.Assembly` | Assembly metadata access | Image resolution, object mapping |
| `Il2Cpp.Thread` | Thread management | Cross-platform ID resolution, scheduling |
| `Il2Cpp.Class` | Type definitions | Generic inflation, inheritance chains |
| `Il2Cpp.Method` | Method metadata | Parameter resolution, invocation |

### Assembly Resolution Strategy

The `Il2Cpp.Assembly` class demonstrates advanced runtime adaptation techniques for handling Unity version differences:

```mermaid
graph TD
    Assembly["Il2Cpp.Assembly"] --> ImageResolution["Image Resolution Strategy"]
    ImageResolution --> ExportAvailable{"il2cpp_assembly_get_image available?"}
    ExportAvailable -->|Yes| DirectExport["Direct Export Call"]
    ExportAvailable -->|No| FallbackStrategy["Fallback Strategy"]
    
    FallbackStrategy --> GetType["GetType('<Module>')"]
    GetType --> GetModule["get_Module()"]
    GetModule --> ExtractImpl["Extract _impl field"]
    
    DirectExport --> Image["Il2Cpp.Image"]
    ExtractImpl --> Image
    
    Image --> Name["Assembly Name Resolution"]
```

**Assembly Image Resolution Fallback Strategy**

Sources: [lib/structs/assembly.ts:6-29]()

### Thread Management Complexity

The `Il2Cpp.Thread` implementation handles significant platform-specific complexity:

```mermaid
graph TD
    ThreadId["Thread ID Resolution"] --> Platform{"Platform Check"}
    Platform -->|Windows| WindowsImpl["Direct thread_id field"]
    Platform -->|POSIX| PosixStrategy["POSIX Thread Strategy"]
    
    PosixStrategy --> CurrentThread["Get Current Thread"]
    CurrentThread --> FindOffset["Find Kernel ID Offset"]
    FindOffset --> OffsetCalculation["Offset-based ID Resolution"]
    
    WindowsImpl --> ThreadIdResult["Native Thread ID"]
    OffsetCalculation --> ThreadIdResult
    
    ThreadScheduling["Thread Scheduling"] --> SyncContext{"Synchronization Context Available?"}
    SyncContext -->|Yes| PostDelegate["Post Delegate"]
    SyncContext -->|No| RunOnThread["Process.runOnThread()"]
    
    PostDelegate --> ScriptBinding["Script Cleanup Binding"]
    ScriptBinding --> CallbackSafety["Callback Memory Safety"]
```

**Thread Management Architecture**

Sources: [lib/structs/thread.ts:4-26](), [lib/structs/thread.ts:84-116]()

## Export Resolution & Native Function Binding

The `Il2Cpp.exports` system provides a sophisticated native function resolution mechanism that handles Unity version differences, obfuscation, and missing exports gracefully.

### Export Resolution Hierarchy

```mermaid
graph TD
    ExportRequest["Export Function Request"] --> ConfigOverride{"Configuration Override?"}
    ConfigOverride -->|Yes| ConfigFunction["Il2Cpp.$config.exports[name]()"]
    ConfigOverride -->|No| ModuleSearch["Module.findExportByName()"]
    
    ModuleSearch --> MemorySnapshot["memorySnapshotExports[name]"]
    
    ConfigFunction --> FunctionCreation["NativeFunction Creation"]
    MemorySnapshot --> FunctionCreation
    
    FunctionCreation --> NullCheck{"Function Handle NULL?"}
    NullCheck -->|Yes| ProxyCreation["Error Proxy Creation"]
    NullCheck -->|No| ValidFunction["Valid NativeFunction"]
    
    ProxyCreation --> LazyError["Lazy Error on Invocation"]
    ValidFunction --> FunctionReady["Function Ready"]
```

**Export Resolution Strategy**

The proxy mechanism provides informative error messages for missing exports:

| Error Type | Cause | Resolution Strategy |
|------------|-------|-------------------|
| Unresolved Export | Function name not found | Check Unity version compatibility |
| NULL Handle | Export points to NULL | Library stripped/obfuscated |
| Missing Override | Custom export needed | Use `Il2Cpp.$config.exports` |

Sources: [lib/exports.ts:529-550]()

## Advanced Type System Operations

The IL2CPP type system requires sophisticated handling for complex scenarios involving generics, inheritance, and value types.

### Type Enumeration & Classification

The `Il2Cpp.Type.Enum` system provides runtime type classification:

```mermaid
graph TD
    TypeSystem["Il2Cpp.Type System"] --> EnumInit["Type.Enum Initialization"]
    EnumInit --> CoreTypes["Core Type Resolution"]
    CoreTypes --> GenericHandling["Generic Type Handling"]
    
    CoreTypes --> PrimitiveTypes["Primitive Types<br/>VOID, BOOLEAN, INT, etc."]
    CoreTypes --> ReferenceTypes["Reference Types<br/>OBJECT, STRING, CLASS"]
    CoreTypes --> ComplexTypes["Complex Types<br/>ARRAY, GENERIC_INSTANCE"]
    
    GenericHandling --> VarTypes["VAR/MVAR Resolution"]
    VarTypes --> ActionGeneric["System.Action`1 Analysis"]
    VarTypes --> ArrayGeneric["System.Array AsReadOnly Analysis"]
    
    TypeClassification["Type Classification"] --> FridaMapping["Frida Type Mapping"]
    FridaMapping --> ValueTypeFields["Value Type Field Analysis"]
    FridaMapping --> ReferenceCheck["By-Reference Check"]
```

**Type System Classification**

Sources: [lib/structs/type.ts:6-44](), [lib/structs/type.ts:54-106]()

### Complex Generic Resolution

The test scenarios in `GameAssembly.cs` demonstrate advanced generic handling requirements:

```mermaid
graph TD
    GenericInflation["Generic Type Inflation"] --> ClassGeneric["Class-Level Generics"]
    GenericInflation --> MethodGeneric["Method-Level Generics"]
    
    ClassGeneric --> ParentClass["Parent<ClassType>"]
    ParentClass --> ChildClass["Child : Parent<Object>"]
    
    MethodGeneric --> MethodOverloads["Generic Method Overloads"]
    MethodOverloads --> TypeConstraints["Type Constraint Resolution"]
    
    MethodOverloads --> SingleGeneric["A<T>()"]
    MethodOverloads --> DoubleGeneric["A<T,U>()"]
    MethodOverloads --> TripleGeneric["A<T,U,V>()"]
    
    TypeConstraints --> InflationStrategy["Method Inflation Strategy"]
    InflationStrategy --> ParameterMatching["Parameter Type Matching"]
```

**Generic Method Inflation Test Cases**

Sources: [test/GameAssembly.cs:286-330]()

## Memory Management & Performance Considerations

Advanced usage requires understanding memory management patterns and performance implications.

### Garbage Collection Integration

```mermaid
graph TD
    GCOperations["GC Operations"] --> Collection["Collection Control"]
    GCOperations --> Monitoring["Heap Monitoring"]
    GCOperations --> Handles["GC Handle Management"]
    
    Collection --> Disable["il2cpp_gc_disable"]
    Collection --> Enable["il2cpp_gc_enable"]
    Collection --> Collect["il2cpp_gc_collect"]
    Collection --> Incremental["il2cpp_gc_start_incremental_collection"]
    
    Monitoring --> HeapSize["il2cpp_gc_get_heap_size"]
    Monitoring --> UsedSize["il2cpp_gc_get_used_size"]
    Monitoring --> TimeSlice["il2cpp_gc_get_max_time_slice_ns"]
    
    Handles --> NewHandle["il2cpp_gchandle_new"]
    Handles --> WeakHandle["il2cpp_gchandle_new_weakref"]
    Handles --> FreeHandle["il2cpp_gchandle_free"]
    Handles --> GetTarget["il2cpp_gchandle_get_target"]
```

**Garbage Collection Integration Points**

Sources: [lib/exports.ts:230-296]()

### Memory Snapshot Analysis

The memory snapshot system provides advanced debugging capabilities:

| Function | Purpose | Usage Scenario |
|----------|---------|----------------|
| `il2cpp_capture_memory_snapshot` | Capture runtime state | Memory leak analysis |
| `il2cpp_memory_snapshot_get_classes` | Enumerate loaded classes | Type discovery |
| `il2cpp_memory_snapshot_get_objects` | Enumerate live objects | Object tracking |
| `il2cpp_free_captured_memory_snapshot` | Release snapshot memory | Resource cleanup |

Sources: [lib/exports.ts:346-360]()

## Runtime Manipulation Patterns

Advanced scenarios require sophisticated runtime manipulation techniques that go beyond simple method invocation.

### Complex Overload Resolution

The test framework demonstrates complex overload resolution scenarios:

```mermaid
graph TD
    OverloadResolution["Method Overload Resolution"] --> InheritanceChain["Inheritance Chain Analysis"]
    OverloadResolution --> GenericConstraints["Generic Constraint Matching"]
    OverloadResolution --> ParameterVariance["Parameter Variance Rules"]
    
    InheritanceChain --> RootClass["Root"]
    InheritanceChain --> Child1["Child1 : Root"]
    InheritanceChain --> Child11["Child11 : Child1"]
    InheritanceChain --> Child2["Child2 : Root"]
    InheritanceChain --> Child3["Child3 : Root"]
    
    GenericConstraints --> OpenGeneric["Child4<T> : Root"]
    GenericConstraints --> ClosedGeneric["Child4<Root>"]
    GenericConstraints --> MultiGeneric["Child41<T,U> : Child4<T>"]
    
    ParameterVariance --> StaticVsInstance["Static vs Instance Methods"]
    ParameterVariance --> NewKeyword["new Keyword Hiding"]
    ParameterVariance --> NestedClass["Nested Class Resolution"]
```

**Complex Overload Resolution Test Matrix**

Sources: [test/GameAssembly.cs:36-166]()

### Thread Synchronization & Scheduling

Advanced thread management requires understanding synchronization context integration:

```mermaid
graph TD
    ThreadOps["Thread Operations"] --> Attachment["Thread Attachment"]
    ThreadOps --> Scheduling["Callback Scheduling"]
    ThreadOps --> Synchronization["Object Synchronization"]
    
    Attachment --> AttachDomain["il2cpp_thread_attach"]
    Attachment --> DetachDomain["il2cpp_thread_detach"]
    
    Scheduling --> SyncContext["Synchronization Context"]
    SyncContext --> MainThread["Main Thread Context"]
    SyncContext --> BackgroundThread["Background Thread Context"]
    
    Synchronization --> Monitor["Monitor Operations"]
    Monitor --> Enter["il2cpp_monitor_enter"]
    Monitor --> Exit["il2cpp_monitor_exit"]
    Monitor --> Wait["il2cpp_monitor_wait"]
    Monitor --> Pulse["il2cpp_monitor_pulse"]
```

**Thread Management Integration**

Sources: [lib/exports.ts:482-500](), [lib/exports.ts:410-436]()

## Debugging & Troubleshooting Advanced Scenarios

Complex IL2CPP applications require sophisticated debugging approaches.

### Export Resolution Failures

Common export resolution issues and diagnostic approaches:

| Issue | Symptoms | Diagnostic Strategy |
|-------|----------|-------------------|
| Stripped Library | NULL export handles | Use `Il2Cpp.$config.exports` overrides |
| Obfuscated Names | Export not found | Memory scanning for patterns |
| Version Incompatibility | Runtime errors | Check Unity version matrix |
| Custom IL2CPP Build | Unexpected behavior | Hook internal functions |

### Memory Analysis Techniques

Advanced memory analysis requires understanding the interaction between Frida and IL2CPP memory management:

```mermaid
graph TD
    MemoryAnalysis["Memory Analysis"] --> LivenessAnalysis["Liveness Analysis"]
    MemoryAnalysis --> ObjectTracking["Object Tracking"]
    MemoryAnalysis --> LeakDetection["Leak Detection"]
    
    LivenessAnalysis --> AllocateStruct["il2cpp_unity_liveness_allocate_struct"]
    LivenessAnalysis --> CalculationBegin["il2cpp_unity_liveness_calculation_begin"]
    LivenessAnalysis --> FromStatics["il2cpp_unity_liveness_calculation_from_statics"]
    LivenessAnalysis --> CalculationEnd["il2cpp_unity_liveness_calculation_end"]
    
    ObjectTracking --> MemorySnapshot["Memory Snapshot Capture"]
    ObjectTracking --> ClassEnumeration["Class Enumeration"]
    ObjectTracking --> ObjectEnumeration["Object Enumeration"]
    
    LeakDetection --> HeapMonitoring["Heap Size Monitoring"]
    LeakDetection --> GCTrigger["Manual GC Triggering"]
    LeakDetection --> HandleTracking["GC Handle Tracking"]
```

**Advanced Memory Debugging Architecture**

Sources: [lib/exports.ts:322-344]()

---

# Page: Generic Type Handling

# Generic Type Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/GameAssembly.cs](test/GameAssembly.cs)
- [test/agent/src/index.ts](test/agent/src/index.ts)

</details>



This document covers how frida-il2cpp-bridge handles generic types in the IL2CPP runtime, including type detection, inflation (creating concrete types from generic definitions), parameter handling, and method inflation. Generic type handling is fundamental to working with modern C# code that extensively uses generic collections, methods, and classes.

For information about basic type system concepts, see [IL2CPP Type System Deep Dive](#8). For API usage of generic types, see [Classes & Types](#5.2).

## Core Generic Type Concepts

Generic type handling in frida-il2cpp-bridge operates on several key concepts that map directly to IL2CPP's internal type system:

| Concept | Description | IL2CPP Representation |
|---------|-------------|----------------------|
| **Generic Definition** | Template class like `List<T>` | `Il2Cpp.Class` with `isGeneric = true` |
| **Inflated Type** | Concrete type like `List<string>` | `Il2Cpp.Class` with `isInflated = true` |
| **Type Parameters** | `T`, `U` in generic definitions | `Il2Cpp.Generic` with `VAR`/`MVAR` types |
| **Type Arguments** | Concrete types used for inflation | Specific `Il2Cpp.Class` instances |

### Generic Type Detection

The system provides several properties to identify and work with generic types:

```typescript
// Detecting generic types
class.isGeneric     // true for generic definitions like List<T>
class.isInflated    // true for concrete types like List<string>
class.genericClass  // points to the generic definition for inflated types
```

**Generic Type Detection Flow:**

```mermaid
graph TD
    A["Il2Cpp.Class instance"] --> B{"isGeneric?"}
    B -->|"true"| C["Generic Definition<br/>(e.g., List&lt;T&gt;)"]
    B -->|"false"| D{"isInflated?"}
    D -->|"true"| E["Inflated Type<br/>(e.g., List&lt;string&gt;)"]
    D -->|"false"| F["Regular Type<br/>(e.g., string)"]
    
    C --> G["Can be inflated<br/>with type arguments"]
    E --> H["genericClass points<br/>to definition"]
    F --> I["No generic operations"]
    
    G --> J["class.inflate(arg1, arg2)"]
    H --> K["Access via<br/>class.genericClass"]
```

Sources: [test/agent/src/index.ts:174-191](), [test/agent/src/index.ts:127-137]()

## Type Inflation Process

Type inflation creates concrete generic types from generic definitions by supplying specific type arguments. This is handled through the `inflate()` method:

### Inflation API

```typescript
// Basic inflation
const ListOfString = Il2Cpp.corlib.class("System.Collections.Generic.List`1")
    .inflate(Il2Cpp.corlib.class("System.String"));

// Multi-parameter inflation  
const DictionaryOfStringInt = Il2Cpp.corlib.class("System.Collections.Generic.Dictionary`2")
    .inflate(
        Il2Cpp.corlib.class("System.String"),
        Il2Cpp.corlib.class("System.Int32")
    );
```

### Inflation Validation

The system performs strict validation during inflation:

| Validation | Error Condition | Example |
|------------|----------------|---------|
| **Parameter Count** | Wrong number of type arguments | `List<T>` with 2 arguments |
| **Generic Definition** | Inflating non-generic type | `string.inflate()` |
| **Type Compatibility** | Invalid type arguments | Using incompatible types |

**Type Inflation Architecture:**

```mermaid
graph LR
    subgraph "Generic Definition Space"
        GD["Generic Definition<br/>System.Collections.Generic.List`1"]
        GP["Generic Parameters<br/>T (VAR type)"]
        GD --> GP
    end
    
    subgraph "Inflation Process"
        INFLATE["Il2Cpp.Class.inflate()"]
        VALIDATE["Parameter Validation"]
        CREATE["Native Type Creation"]
        
        INFLATE --> VALIDATE
        VALIDATE --> CREATE
    end
    
    subgraph "Inflated Type Space"
        IT["Inflated Type<br/>List&lt;System.String&gt;"]
        GC["genericClass reference"]
        IT --> GC
    end
    
    GD --> INFLATE
    CREATE --> IT
    GC --> GD
```

Sources: [test/agent/src/index.ts:179-185](), [test/GameAssembly.cs:168-181]()

## Generic Parameters and Type Enums

Generic parameters are represented through the `Il2Cpp.Type.Enum` system, which distinguishes between class-level and method-level generic parameters:

### Parameter Types

| Enum Value | Usage | Description |
|------------|-------|-------------|
| `Il2Cpp.Type.Enum.VAR` | Class generics | Generic parameters in class definitions (`T` in `List<T>`) |
| `Il2Cpp.Type.Enum.MVAR` | Method generics | Generic parameters in method definitions (`T` in `Method<T>()`) |

### Parameter Detection Examples

```typescript
// Class-level generic parameters (VAR)
const ListT = Il2Cpp.corlib.class("System.Collections.Generic.List`1");
ListT.generics[0].type.enumValue === Il2Cpp.Type.Enum.VAR;

// Method-level generic parameters (MVAR)  
const AsReadOnly = Il2Cpp.corlib.class("System.Array").method("AsReadOnly");
AsReadOnly.generics[0].type.enumValue === Il2Cpp.Type.Enum.MVAR;
```

**Generic Parameter Classification:**

```mermaid
graph TD
    subgraph "Generic Context Detection"
        GP["Generic Parameter"] --> CT{"Context Type?"}
        CT -->|"Class"| VAR["Il2Cpp.Type.Enum.VAR<br/>Class-level parameter"]
        CT -->|"Method"| MVAR["Il2Cpp.Type.Enum.MVAR<br/>Method-level parameter"]
    end
    
    subgraph "Usage Examples"
        VAR --> VE["List&lt;T&gt; class parameter<br/>AbstractGenericClass&lt;T,U&gt;"]
        MVAR --> ME["Array.AsReadOnly&lt;T&gt;()<br/>Method&lt;T,U&gt;()"]
    end
    
    subgraph "Test Cases"
        VE --> VT["test: VAR enum assignment"]
        ME --> MT["test: MVAR enum assignment"]
    end
```

Sources: [test/agent/src/index.ts:243-262](), [test/GameAssembly.cs:22-25](), [test/GameAssembly.cs:287-323]()

## Generic Method Inflation

Method inflation extends generic handling to method-level generics, allowing creation of concrete methods from generic method definitions:

### Method Inflation API

```typescript
// Single generic parameter
const inflatedMethod = Test.method("A").inflate(TypeArgument);

// Multiple generic parameters  
const multiInflated = Test.method("B").inflate(TypeArg1, TypeArg2);

// Parameter count validation
Test.method("C").inflate(TypeArg1, TypeArg2); // throws if C has 1 parameter
```

### Method Selection During Inflation

The system uses parameter count to distinguish between overloaded generic methods:

| Method Signature | Generic Parameters | Selection Criteria |
|------------------|-------------------|-------------------|
| `A<T>()` | 1 | Selected by `.inflate(Type1)` |
| `A<T,U>()` | 2 | Selected by `.inflate(Type1, Type2)` |
| `B()` | 0 | Non-generic, no inflation |
| `B<T>(T)` | 1 | Selected by parameter count + inflation |

**Method Inflation Selection Process:**

```mermaid
graph TD
    subgraph "Method Resolution"
        MR["Method.inflate(args...)"] --> CC["Count Generic Parameters"]
        CC --> MS["Match Signature"]
        MS --> IV["Inflate & Validate"]
    end
    
    subgraph "Selection Logic"
        MS --> MC{"Multiple Candidates?"}
        MC -->|"Yes"| PC["Pick by Parameter Count"]
        MC -->|"No"| SC["Single Candidate"]
        PC --> IV
        SC --> IV
    end
    
    subgraph "Inheritance Lookup"
        IV --> IL{"Found in Class?"}
        IL -->|"No"| PL["Search Parent Classes"]
        IL -->|"Yes"| IM["Inflated Method"]
        PL --> IM
    end
    
    subgraph "Error Handling"
        IV --> ER{"Validation Failed?"}
        ER -->|"Yes"| TE["Throw Error:<br/>Wrong parameter count"]
        ER -->|"No"| IM
    end
```

Sources: [test/agent/src/index.ts:501-524](), [test/GameAssembly.cs:286-330]()

## Complex Generic Scenarios

### Inheritance with Generics

Generic inheritance creates complex type relationships that the system handles through several mechanisms:

```csharp
// Test hierarchy from GameAssembly.cs
abstract class AbstractGenericClass<T, U> { }
class PartiallyInflatedClass<T> : AbstractGenericClass<T, String> { }
class InflatedClass : AbstractGenericClass<String, String> { }
```

### Nested Generic Classes

Classes can be nested within generic classes, creating compound generic relationships:

```csharp
class Il2CppClassTest {
    class GenericsTest : System.Collections.Generic.List<System.Int32> { }
}
```

### Generic Class Properties

The system exposes several properties for navigating generic class relationships:

| Property | Purpose | Example Usage |
|----------|---------|---------------|
| `genericClass` | Access generic definition | `List<int>.genericClass → List<T>` |
| `parent` | Navigate inheritance | `GenericsTest.parent → Il2CppClassTest` |
| `hierarchy()` | Traverse class hierarchy | Iterate through inheritance chain |

**Complex Generic Relationships:**

```mermaid
graph TB
    subgraph "Generic Definitions"
        AGC["AbstractGenericClass&lt;T,U&gt;<br/>isGeneric=true"]
        LIST["List&lt;T&gt;<br/>isGeneric=true"]
    end
    
    subgraph "Partial Inflation"
        PIC["PartiallyInflatedClass&lt;T&gt;<br/>extends AbstractGenericClass&lt;T,String&gt;"]
        PIC --> AGC
    end
    
    subgraph "Full Inflation"
        IC["InflatedClass<br/>extends AbstractGenericClass&lt;String,String&gt;"]
        IC --> AGC
    end
    
    subgraph "Nested Generics"
        ICCT["Il2CppClassTest"]
        GT["GenericsTest<br/>extends List&lt;Int32&gt;"]
        GT --> LIST
        GT --> ICCT
    end
    
    subgraph "Runtime Relationships"
        PIC --> RPGC["parent.genericClass<br/>→ AbstractGenericClass&lt;T,U&gt;"]
        GT --> RGGC["genericClass<br/>→ List&lt;T&gt;"]
    end
```

Sources: [test/agent/src/index.ts:127-137](), [test/GameAssembly.cs:168-181](), [test/GameAssembly.cs:193-202]()

## Implementation Details

### Native Structure Integration

Generic type handling integrates with the native IL2CPP structures through the `NativeStruct` abstraction system:

- **Generic Classes**: Represented as `Il2Cpp.Class` instances with additional generic metadata
- **Type Parameters**: Stored as `Il2Cpp.Generic` structures with type enum values
- **Inflated Types**: Created through native IL2CPP runtime calls

### Performance Considerations

The system handles generic type operations efficiently by:

1. **Caching**: Inflated types are cached to avoid repeated native calls
2. **Lazy Evaluation**: Generic parameters are resolved only when accessed
3. **Validation**: Early parameter validation prevents costly native operations

### Error Handling

Generic type operations include comprehensive error handling:

| Error Type | Trigger | Message Pattern |
|------------|---------|-----------------|
| **Invalid Inflation** | Non-generic type | "cannot inflate class X as it has no generic parameters" |
| **Parameter Mismatch** | Wrong argument count | "needs N generic parameter(s), not M" |
| **Method Not Found** | Invalid generic method | "could not find inflatable signature with N parameter(s)" |

Sources: [test/agent/src/index.ts:179-185](), [test/agent/src/index.ts:513-514]()

---

# Page: Value Type Boxing & Unboxing

# Value Type Boxing & Unboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/application.ts](lib/application.ts)
- [lib/boxed.ts](lib/boxed.ts)
- [lib/config.ts](lib/config.ts)
- [lib/index.ts](lib/index.ts)
- [lib/module.ts](lib/module.ts)
- [test/agent/src/index.ts](test/agent/src/index.ts)

</details>



This document covers the IL2CPP value type boxing and unboxing system in frida-il2cpp-bridge, which provides mechanisms for converting between native JavaScript/Frida values and IL2CPP boxed objects, as well as handling struct and enum value types.

Boxing is the process of wrapping a value type in an object wrapper so it can be used where reference types are expected. Unboxing is the reverse process of extracting the value type from its object wrapper. For information about general object manipulation, see [Objects & Instances](#5.4).

## Core Boxing System

The `Il2Cpp.boxed()` function provides the primary interface for creating boxed primitive values from native JavaScript types. This function handles the mapping between JavaScript primitives and their corresponding IL2CPP System.* classes.

```mermaid
graph TB
    subgraph "JavaScript/Frida Values"
        JS_BOOL["boolean"]
        JS_NUM["number"]
        JS_INT64["Int64"]
        JS_UINT64["UInt64"]
        JS_PTR["NativePointer"]
    end
    
    subgraph "Il2Cpp.boxed() Function"
        BOXED_FUNC["Il2Cpp.boxed(value, type?)"]
        TYPE_MAP["Type Mapping Logic"]
        CLASS_LOOKUP["Il2Cpp.corlib.class()"]
        ALLOC["class.alloc()"]
        FIELD_SET["field.value = value"]
    end
    
    subgraph "IL2CPP Boxed Objects"
        SYS_BOOL["System.Boolean"]
        SYS_INT32["System.Int32"]
        SYS_INT64["System.Int64"]
        SYS_INTPTR["System.IntPtr"]
        SYS_OTHER["System.SByte, UInt16, etc."]
    end
    
    JS_BOOL --> BOXED_FUNC
    JS_NUM --> BOXED_FUNC
    JS_INT64 --> BOXED_FUNC
    JS_UINT64 --> BOXED_FUNC
    JS_PTR --> BOXED_FUNC
    
    BOXED_FUNC --> TYPE_MAP
    TYPE_MAP --> CLASS_LOOKUP
    CLASS_LOOKUP --> ALLOC
    ALLOC --> FIELD_SET
    
    FIELD_SET --> SYS_BOOL
    FIELD_SET --> SYS_INT32
    FIELD_SET --> SYS_INT64
    FIELD_SET --> SYS_INTPTR
    FIELD_SET --> SYS_OTHER
```

The type mapping system supports explicit type specification for numeric values to control the target IL2CPP class:

| Input Type | Optional Type Parameter | IL2CPP Class |
|------------|------------------------|--------------|
| `boolean` | N/A | `System.Boolean` |
| `number` | `"int8"` | `System.SByte` |
| `number` | `"uint8"` | `System.Byte` |
| `number` | `"int16"` | `System.Int16` |
| `number` | `"uint16"` | `System.UInt16` |
| `number` | `"int32"` (default) | `System.Int32` |
| `number` | `"uint32"` | `System.UInt32` |
| `number` | `"int64"` | `System.Int64` |
| `number` | `"uint64"` | `System.UInt64` |
| `number` | `"char"` | `System.Char` |
| `NativePointer` | `"intptr"` (default) | `System.IntPtr` |
| `NativePointer` | `"uintptr"` | `System.UIntPtr` |

Sources: [lib/boxed.ts:1-43](), [test/agent/src/index.ts:308-346]()

## Value Type Boxing and Unboxing Operations

Value types in IL2CPP can exist in two forms: as unboxed value types (structs) and as boxed reference types (objects). The system provides seamless conversion between these representations.

```mermaid
graph TB
    subgraph "Value Type Operations"
        STRUCT_ALLOC["Il2Cpp.Class.alloc()"]
        STRUCT_UNBOX["Il2Cpp.Object.unbox()"]
        STRUCT_BOX["Il2Cpp.ValueType.box()"]
        FIELD_ACCESS["Field Access Operations"]
        METHOD_INVOKE["Method Invocation"]
    end
    
    subgraph "Boxed Form (Object)"
        BOXED_STRUCT["Il2Cpp.Object"]
        BOXED_FIELDS["Object Fields"]
        BOXED_METHODS["Object Methods"]
    end
    
    subgraph "Unboxed Form (ValueType)"
        UNBOXED_STRUCT["Il2Cpp.ValueType"]
        UNBOXED_FIELDS["Direct Memory Fields"]
        UNBOXED_METHODS["Value Type Methods"]
    end
    
    STRUCT_ALLOC --> BOXED_STRUCT
    BOXED_STRUCT --> STRUCT_UNBOX
    STRUCT_UNBOX --> UNBOXED_STRUCT
    UNBOXED_STRUCT --> STRUCT_BOX
    STRUCT_BOX --> BOXED_STRUCT
    
    BOXED_STRUCT --> BOXED_FIELDS
    BOXED_STRUCT --> BOXED_METHODS
    UNBOXED_STRUCT --> UNBOXED_FIELDS
    UNBOXED_STRUCT --> UNBOXED_METHODS
    
    BOXED_FIELDS --> FIELD_ACCESS
    UNBOXED_FIELDS --> FIELD_ACCESS
    BOXED_METHODS --> METHOD_INVOKE
    UNBOXED_METHODS --> METHOD_INVOKE
```

The boxing/unboxing operations maintain data integrity across transformations. Multiple boxing/unboxing operations can be chained without data loss, as demonstrated in the test cases.

Sources: [test/agent/src/index.ts:384-424]()

## Enum Value Boxing

Enums in IL2CPP are special value types that have both static field definitions and instance `value__` fields containing the underlying primitive value. The boxing system handles enum values through both static field access and value boxing.

```mermaid
graph TB
    subgraph "Enum Class Structure"
        ENUM_CLASS["Il2Cpp.Class (Enum)"]
        STATIC_FIELDS["Static Enum Fields"]
        VALUE_FIELD["value__ Field"]
        BASE_TYPE["baseType Property"]
    end
    
    subgraph "Enum Operations"
        STATIC_ACCESS["class.field('EnumValue').value"]
        VALUE_BOXING["Il2Cpp.boxed(primitiveValue)"]
        FIELD_BOXING["enumValue.box()"]
        VALUE_EXTRACT["boxedEnum.field('value__').value"]
    end
    
    subgraph "Usage Contexts"
        METHOD_PARAM["Method Parameters"]
        FIELD_ASSIGN["Field Assignment"]
        COMPARISON["Value Comparison"]
    end
    
    ENUM_CLASS --> STATIC_FIELDS
    ENUM_CLASS --> VALUE_FIELD
    ENUM_CLASS --> BASE_TYPE
    
    STATIC_FIELDS --> STATIC_ACCESS
    VALUE_FIELD --> VALUE_BOXING
    STATIC_ACCESS --> FIELD_BOXING
    FIELD_BOXING --> VALUE_EXTRACT
    
    STATIC_ACCESS --> METHOD_PARAM
    VALUE_BOXING --> FIELD_ASSIGN
    VALUE_EXTRACT --> COMPARISON
```

The system ensures that enum base types match their `value__` field types, providing type safety for enum operations.

Sources: [test/agent/src/index.ts:374-382](), [test/agent/src/index.ts:391-393](), [test/agent/src/index.ts:426-428]()

## Reference Creation for Value Types

Value types can be passed by reference to methods using the `Il2Cpp.reference()` function. This creates a managed reference that points to the value type's memory location, enabling modification of the original value.

```mermaid
graph TB
    subgraph "Value Type Reference System"
        VALUETYPE["Il2Cpp.ValueType"]
        REF_CREATE["Il2Cpp.reference(valueType)"]
        REF_OBJECT["Il2Cpp.Reference"]
        NATIVE_PTR["Native Memory Pointer"]
    end
    
    subgraph "Reference Usage"
        METHOD_CALL["Method with ref/out parameters"]
        FIELD_OFFSET["Field Offset Calculation"]
        MEMORY_ACCESS["Direct Memory Operations"]
    end
    
    subgraph "Memory Layout"
        HEADER_OFFSET["Il2Cpp.Object.headerSize"]
        FIELD_OFFSET_VAL["field.offset"]
        ACTUAL_DATA["Value Type Data"]
    end
    
    VALUETYPE --> REF_CREATE
    REF_CREATE --> REF_OBJECT
    REF_OBJECT --> NATIVE_PTR
    
    REF_OBJECT --> METHOD_CALL
    NATIVE_PTR --> FIELD_OFFSET
    NATIVE_PTR --> MEMORY_ACCESS
    
    HEADER_OFFSET --> FIELD_OFFSET_VAL
    FIELD_OFFSET_VAL --> ACTUAL_DATA
    MEMORY_ACCESS --> ACTUAL_DATA
```

Reference creation accounts for IL2CPP's object header size when calculating field offsets, ensuring accurate memory access for value type fields.

Sources: [test/agent/src/index.ts:483-499]()

## Error Handling and Validation

The boxing system includes comprehensive error handling for invalid input values and type specifications:

### Input Validation Errors

- **Invalid Value Types**: Attempting to box unsupported JavaScript types (e.g., `bigint`, `string`) results in type-specific error messages
- **Unknown Type Names**: Specifying invalid type parameter strings triggers unknown type name errors
- **Type Mismatch**: Providing incompatible value/type combinations (e.g., `NativePointer` with `"int8"`) generates mismatch errors

### Field Resolution Errors

The system attempts to locate primitive value fields using multiple naming conventions:
1. `m_value` field (standard .NET convention)
2. `_pointer` field (alternative naming)
3. Fallback error if no suitable field is found

Sources: [lib/boxed.ts:36-42](), [test/agent/src/index.ts:337-346]()

## Implementation Architecture

The boxing system integrates with several core IL2CPP components:

```mermaid
graph TB
    subgraph "Core Dependencies"
        CORLIB["Il2Cpp.corlib"]
        CLASS_SYSTEM["Il2Cpp.Class"]
        OBJECT_SYSTEM["Il2Cpp.Object"]
        FIELD_SYSTEM["Il2Cpp.Field"]
    end
    
    subgraph "Boxing Implementation"
        TYPE_MAPPING["Type Name Mapping"]
        CLASS_LOOKUP["Class Resolution"]
        OBJECT_ALLOC["Object Allocation"]
        FIELD_ASSIGNMENT["Field Value Setting"]
    end
    
    subgraph "Value Type Extensions"
        VALUETYPE_CLASS["Il2Cpp.ValueType"]
        BOX_METHOD["box() Method"]
        UNBOX_METHOD["unbox() Method"]
        REF_FUNCTION["reference() Function"]
    end
    
    CORLIB --> CLASS_LOOKUP
    CLASS_SYSTEM --> OBJECT_ALLOC
    OBJECT_SYSTEM --> FIELD_ASSIGNMENT
    FIELD_SYSTEM --> FIELD_ASSIGNMENT
    
    TYPE_MAPPING --> CLASS_LOOKUP
    CLASS_LOOKUP --> OBJECT_ALLOC
    OBJECT_ALLOC --> FIELD_ASSIGNMENT
    
    OBJECT_SYSTEM --> VALUETYPE_CLASS
    VALUETYPE_CLASS --> BOX_METHOD
    VALUETYPE_CLASS --> UNBOX_METHOD
    OBJECT_SYSTEM --> REF_FUNCTION
```

The implementation leverages the existing IL2CPP infrastructure while providing specialized handling for value type semantics and memory management.

Sources: [lib/boxed.ts:1-43](), [lib/structs/value-type.ts](), [lib/structs/object.ts]()