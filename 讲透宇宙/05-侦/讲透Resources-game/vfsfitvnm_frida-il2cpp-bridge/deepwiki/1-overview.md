<!-- source: DeepWiki mcp.deepwiki.com · repo vfsfitvnm/frida-il2cpp-bridge · page 1 Overview · fetched 2026-11-16 -->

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

