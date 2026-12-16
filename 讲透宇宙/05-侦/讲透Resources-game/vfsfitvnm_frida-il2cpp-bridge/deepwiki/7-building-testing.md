<!-- source: DeepWiki mcp.deepwiki.com · repo vfsfitvnm/frida-il2cpp-bridge · page 7 Building & Testing · fetched 2026-11-16 -->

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

