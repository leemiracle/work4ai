<!-- source: DeepWiki mcp.deepwiki.com · repo scala-native/scala-native · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/linux-setup-env/action.yml](.github/actions/linux-setup-env/action.yml)
- [.github/actions/macos-setup-env/action.yml](.github/actions/macos-setup-env/action.yml)
- [.github/actions/windows-setup-env/action.yml](.github/actions/windows-setup-env/action.yml)
- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/check-lint.yml](.github/workflows/check-lint.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/publishForScalaRelease.yml](.github/workflows/publishForScalaRelease.yml)
- [.github/workflows/run-jdk-compliance-tests.yml](.github/workflows/run-jdk-compliance-tests.yml)
- [.github/workflows/run-tests-linux-multiarch.yml](.github/workflows/run-tests-linux-multiarch.yml)
- [.github/workflows/run-tests-linux.yml](.github/workflows/run-tests-linux.yml)
- [.github/workflows/run-tests-macos.yml](.github/workflows/run-tests-macos.yml)
- [.github/workflows/run-tests-windows.yml](.github/workflows/run-tests-windows.yml)
- [build.sbt](build.sbt)
- [docs/changelog/0.5.x/0.5.0-RC2.md](docs/changelog/0.5.x/0.5.0-RC2.md)
- [docs/changelog/0.5.x/0.5.3.md](docs/changelog/0.5.x/0.5.3.md)
- [docs/changelog/0.5.x/0.5.5.md](docs/changelog/0.5.x/0.5.5.md)
- [docs/changelog/0.5.x/0.5.6.md](docs/changelog/0.5.x/0.5.6.md)
- [docs/changelog/0.5.x/0.5.7.md](docs/changelog/0.5.x/0.5.7.md)
- [docs/changelog/0.5.x/0.5.8.md](docs/changelog/0.5.x/0.5.8.md)
- [docs/changelog/0.5.x/0.5.9.md](docs/changelog/0.5.x/0.5.9.md)
- [docs/changelog/0.5.x/index.rst](docs/changelog/0.5.x/index.rst)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/lib/index.rst](docs/lib/index.rst)
- [javalib/src/main/scala/java/util/zip/Checksum.scala](javalib/src/main/scala/java/util/zip/Checksum.scala)
- [javalib/src/main/scala/java/util/zip/DataFormatException.scala](javalib/src/main/scala/java/util/zip/DataFormatException.scala)
- [javalib/src/main/scala/java/util/zip/ZipException.scala](javalib/src/main/scala/java/util/zip/ZipException.scala)
- [nir/src/main/scala/scala/scalanative/nir/Versions.scala](nir/src/main/scala/scala/scalanative/nir/Versions.scala)
- [project/Build.scala](project/Build.scala)
- [project/Commands.scala](project/Commands.scala)
- [project/Deps.scala](project/Deps.scala)
- [project/MultiScalaProject.scala](project/MultiScalaProject.scala)
- [project/MyScalaNativePlugin.scala](project/MyScalaNativePlugin.scala)
- [project/ScalaVersions.scala](project/ScalaVersions.scala)
- [project/Settings.scala](project/Settings.scala)
- [project/build.properties](project/build.properties)
- [project/build.sbt](project/build.sbt)
- [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala](sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala)
- [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala](sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala)
- [scala-partest/src/main/scala/scala/tools/partest/scalanative/PartestTask.scala](scala-partest/src/main/scala/scala/tools/partest/scalanative/PartestTask.scala)
- [scripts/changelog.scala](scripts/changelog.scala)
- [tools/src/main/scala/scala/scalanative/build/Build.scala](tools/src/main/scala/scala/scalanative/build/Build.scala)
- [tools/src/main/scala/scala/scalanative/build/Config.scala](tools/src/main/scala/scala/scalanative/build/Config.scala)
- [tools/src/main/scala/scala/scalanative/build/Discover.scala](tools/src/main/scala/scala/scalanative/build/Discover.scala)
- [tools/src/main/scala/scala/scalanative/build/LLVM.scala](tools/src/main/scala/scala/scalanative/build/LLVM.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala](tools/src/main/scala/scala/scalanative/build/NativeConfig.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeLib.scala](tools/src/main/scala/scala/scalanative/build/NativeLib.scala)
- [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala](tools/src/main/scala/scala/scalanative/build/ScalaNative.scala)
- [unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala](unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala)

</details>



## Purpose and Scope

This page provides a high-level introduction to the Scala Native codebase architecture. Scala Native is an optimizing ahead-of-time (AOT) compiler and lightweight managed runtime that compiles Scala code directly to native executables via LLVM. This document explains the overall system structure, key components, and how they work together to transform Scala source code into native binaries.

For detailed information about specific subsystems, see:
- Build system configuration and multi-version support: [Build System](#2)
- Compilation stages (NIR generation, linking, optimization): [Compiler Pipeline](#3)
- Runtime libraries and memory management: [Runtime System](#4)
- Java standard library implementation: [Java Standard Library Implementation](#5)
- Testing infrastructure and contribution guidelines: [Development and Contribution](#6)

## What is Scala Native?

Scala Native is an LLVM-based compiler toolchain that enables Scala programs to run as standalone native executables without a JVM. The system provides:

- **Ahead-of-time compilation**: Scala → NIR → LLVM IR → native binary
- **Low-level primitives**: Direct access to pointers, structs, and C interop via `scala.scalanative.unsafe`
- **Managed runtime**: Pluggable garbage collectors (Immix, Commix, Boehm, None), threading support, and standard library implementations
- **Multi-platform support**: Linux, macOS, and Windows with cross-compilation capabilities
- **Build tool integration**: sbt plugin (`sbt-scala-native`) for seamless development workflow

**Sources**: [docs/index.rst:1-73](), [build.sbt:1-48](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:1-317]()

## System Architecture

The following diagram shows the complete compilation and execution pipeline, including the actual code modules and classes involved:

```mermaid
graph TB
    ScalaSrc["Scala Source Files"]
    CSrc["C/C++ Native Code<br/>(nativelib, posixlib, windowslib)"]
    
    subgraph "Frontend: Scala → NIR"
        ScalaCompiler["Scala Compiler<br/>(scalac 2.12/2.13/3.x)"]
        NscPlugin["nscplugin<br/>NirGenExpr, NirGenStat, NirGenType"]
        NIRFiles[".nir Files<br/>nir.Defn, nir.Inst"]
    end
    
    subgraph "Backend: tools module"
        BinDeser["BinaryDeserializer"]
        LinkModule["linker.Link<br/>linker.Reach"]
        Lower["Lower Transform"]
        Interflow["interflow.Interflow"]
        CodeGenModule["codegen.llvm.CodeGen"]
        LLVMIRFiles["LLVM IR Files (.ll)"]
    end
    
    subgraph "Native Toolchain"
        LLVMCompiler["LLVM.compile()<br/>build.LLVM"]
        Linker["LLVM.link()"]
        Binary["Native Executable"]
    end
    
    subgraph "Build Orchestration"
        SbtPlugin["sbt-scala-native<br/>ScalaNativePlugin"]
        BuildObj["build.Build<br/>build(), link()"]
        ConfigObj["build.Config<br/>build.NativeConfig"]
    end
    
    ScalaSrc --> ScalaCompiler
    ScalaCompiler --> NscPlugin
    NscPlugin --> NIRFiles
    
    NIRFiles --> BinDeser
    BinDeser --> LinkModule
    LinkModule --> Lower
    Lower --> Interflow
    Interflow --> CodeGenModule
    CodeGenModule --> LLVMIRFiles
    
    CSrc --> LLVMCompiler
    LLVMIRFiles --> LLVMCompiler
    LLVMCompiler --> Linker
    Linker --> Binary
    
    SbtPlugin --> BuildObj
    BuildObj --> ConfigObj
    ConfigObj --> LinkModule
    ConfigObj --> LLVMCompiler
```

**Sources**: [tools/src/main/scala/scala/scalanative/build/Build.scala:1-357](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:1-317](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:1-500](), [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala:1-61]()

## Key Components and Code Entities

The codebase is organized into distinct modules, each with specific responsibilities:

### Project Structure

```mermaid
graph TB
    subgraph "Compiler Integration"
        nscplugin["nscplugin/<br/>Compiler plugin for Scala 2 & 3"]
        junitPlugin["junit-plugin/<br/>JUnit test annotations"]
    end
    
    subgraph "Core Toolchain"
        nir["nir/<br/>NIR type system"]
        util["util/<br/>Utility classes"]
        tools["tools/<br/>Linker, optimizer, codegen"]
    end
    
    subgraph "Runtime Libraries"
        nativelib["nativelib/<br/>GC, arrays, intrinsics"]
        clib["clib/<br/>C standard library"]
        posixlib["posixlib/<br/>POSIX bindings"]
        windowslib["windowslib/<br/>Windows API bindings"]
        javalib["javalib/<br/>java.* implementation"]
        scalalib["scalalib/<br/>Scala 2 stdlib"]
        scala3lib["scala3lib/<br/>Scala 3 stdlib"]
        auxlib["auxlib/<br/>Native-specific utilities"]
    end
    
    subgraph "Build Tools"
        sbtPlugin["sbt-scala-native/<br/>sbt plugin"]
        testRunner["test-runner/<br/>Test execution"]
        testInterface["test-interface/<br/>Test framework API"]
    end
    
    subgraph "Testing"
        tests["unit-tests/<br/>Core test suite"]
        testsExt["unit-tests-ext/<br/>Extended tests"]
        scalaPartest["scala-partest/<br/>Scala compiler tests"]
    end
    
    nscplugin --> nir
    tools --> nir
    tools --> util
    sbtPlugin --> tools
    
    nativelib --> clib
    javalib --> posixlib
    javalib --> windowslib
    scalalib --> auxlib
    scala3lib --> scalalib
    
    testInterface --> nativelib
    tests --> testInterface
```

**Sources**: [build.sbt:1-48](), [project/Build.scala:1-900]()

### Core Module Responsibilities

| Module | Key Classes/Objects | Responsibility |
|--------|-------------------|----------------|
| **nscplugin** | `NirGenExpr`, `NirGenStat`, `NirGenType` | Transform Scala AST to NIR |
| **nir** | `nir.Defn`, `nir.Inst`, `nir.Type`, `nir.Val` | Native Intermediate Representation types |
| **tools** | `build.Build`, `linker.Link`, `linker.Reach`, `interflow.Interflow`, `codegen.llvm.CodeGen` | Linking, optimization, and code generation |
| **nativelib** | `runtime.package`, `runtime.GC`, `runtime.Arrays` | Core runtime, GC, array operations |
| **javalib** | `java.lang.*`, `java.io.*`, `java.nio.*` | Java standard library implementation |
| **sbt-scala-native** | `ScalaNativePlugin`, `ScalaNativePluginInternal` | sbt build integration |

**Sources**: [project/Build.scala:30-61](), [nir/src/main/scala/scala/scalanative/nir/Versions.scala:1-60](), [tools/src/main/scala/scala/scalanative/build/Build.scala:1-357]()

## Compilation Pipeline Detail

The following diagram shows the actual function calls and data flow through the compilation stages:

```mermaid
graph LR
    subgraph "Entry Point"
        SbtTask["sbt nativeLink"]
        PluginInternal["ScalaNativePluginInternal<br/>.nativeLinkImpl()"]
    end
    
    subgraph "Build Orchestration"
        BuildBuild["Build.build()<br/>(or Build.buildCached())"]
        BuildLink["ScalaNative.link()"]
        BuildOptimize["ScalaNative.optimize()"]
        BuildCodegen["ScalaNative.codegen()"]
        BuildCompile["Build.compile()"]
        BuildLinkFinal["Build.link()"]
    end
    
    subgraph "Linker Stage"
        LinkFn["linker.Link.apply()"]
        ReachFn["linker.Reach.apply()"]
        LowerFn["Lower.apply()"]
    end
    
    subgraph "Optimizer Stage"
        InterflowOpt["Interflow.optimize()"]
    end
    
    subgraph "Codegen Stage"
        CodeGenApply["CodeGen.apply()"]
        GenLLVMIR["Generate LLVM IR files"]
    end
    
    subgraph "Native Compilation"
        LLVMCompile["LLVM.compile()"]
        LLVMLinkBinary["LLVM.link()"]
    end
    
    SbtTask --> PluginInternal
    PluginInternal --> BuildBuild
    BuildBuild --> BuildLink
    BuildLink --> LinkFn
    LinkFn --> ReachFn
    ReachFn --> LowerFn
    
    BuildBuild --> BuildOptimize
    BuildOptimize --> InterflowOpt
    
    BuildBuild --> BuildCodegen
    BuildCodegen --> CodeGenApply
    CodeGenApply --> GenLLVMIR
    
    BuildBuild --> BuildCompile
    BuildCompile --> LLVMCompile
    
    BuildBuild --> BuildLinkFinal
    BuildLinkFinal --> LLVMLinkBinary
```

**Sources**: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:137-167](), [tools/src/main/scala/scala/scalanative/build/Build.scala:127-161](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:35-74]()

## Configuration System

The compilation process is controlled by two main configuration objects:

### build.Config

The `build.Config` trait ([tools/src/main/scala/scala/scalanative/build/Config.scala:1-200]()) defines the overall build configuration:

- `baseDir`, `workDir`: Working directories for build artifacts
- `moduleName`, `mainClass`: Project identification and entry point
- `classPath`, `sourcesClassPath`: Input classpath and source paths for debugging
- `compilerConfig`: Native-specific settings (see below)
- `logger`: Build logging interface

### build.NativeConfig

The `build.NativeConfig` trait ([tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:1-300]()) controls native compilation:

| Setting | Type | Purpose |
|---------|------|---------|
| `clang`, `clangPP` | `Path` | C/C++ compiler paths |
| `gc` | `GC` | Garbage collector (Immix, Commix, Boehm, None) |
| `mode` | `Mode` | Optimization mode (Debug, ReleaseFast, ReleaseSize, ReleaseFull) |
| `lto` | `LTO` | Link-time optimization (None, Thin, Full) |
| `linkStubs` | `Boolean` | Whether to link stub implementations |
| `multithreading` | `Option[Boolean]` | Threading support (None = auto-detect) |
| `targetTriple` | `Option[String]` | Cross-compilation target |
| `sanitizer` | `Option[Sanitizer]` | Runtime sanitizers |
| `sourceLevelDebuggingConfig` | Config | Debug symbol generation |

**Sources**: [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:1-300](), [tools/src/main/scala/scala/scalanative/build/Config.scala:1-200]()

## Multi-Version Build System

Scala Native supports multiple Scala versions (2.12, 2.13, 3.x) simultaneously. The build uses a `MultiScalaProject` abstraction:

```mermaid
graph TB
    subgraph "MultiScalaProject Abstraction"
        MSP["MultiScalaProject<br/>(e.g., 'nativelib')"]
        V212["nativelib2_12<br/>(Scala 2.12.x)"]
        V213["nativelib2_13<br/>(Scala 2.13.x)"]
        V3["nativelib3<br/>(Scala 3.x)"]
        V3Next["nativelib3_next<br/>(Scala nightly)"]
    end
    
    subgraph "Version Configuration"
        ScalaVersions["ScalaVersions.scala<br/>crossScala212: 2.12.14-21<br/>crossScala213: 2.13.8-18<br/>crossScala3: 3.1.2+"]
    end
    
    subgraph "CI Test Matrix"
        TestRuntime["test-runtime<br/>Scala: 2.12, 2.13, 3"]
        TestExtended["test-runtime-ext<br/>Mode × LTO × GC combinations"]
        TestScripted["test-scripted<br/>sbt plugin tests"]
    end
    
    ScalaVersions --> MSP
    MSP --> V212
    MSP --> V213
    MSP --> V3
    MSP --> V3Next
    
    V212 --> TestRuntime
    V213 --> TestRuntime
    V3 --> TestRuntime
    
    TestRuntime --> TestExtended
    TestExtended --> TestScripted
```

**Sources**: [project/ScalaVersions.scala:1-83](), [project/MultiScalaProject.scala:1-300](), [.github/workflows/run-tests-linux.yml:1-274]()

### Version Management

Key version constants are defined in [project/ScalaVersions.scala:1-83]():

- `scala212`: Latest Scala 2.12 (2.12.21)
- `scala213`: Latest Scala 2.13 (2.13.18) 
- `scala3`: Latest Scala 3 (3.7.4)
- `scala3Nightly`: Experimental nightly builds for early testing
- `crossScala212`, `crossScala213`, `crossScala3`: Full lists of supported patch versions

Each `MultiScalaProject` is expanded into 4 physical sbt projects (v2_12, v2_13, v3, v3Next), enabling parallel compilation and testing across Scala versions.

**Sources**: [project/ScalaVersions.scala:19-70](), [project/MultiScalaProject.scala:11-100]()

## Development Workflow

### Local Development

```mermaid
graph LR
    Developer["Developer"]
    SbtShell["sbt shell"]
    
    subgraph "Local Commands"
        TestLocal["test<br/>testOnly<br/>testQuick"]
        NativeLinkCmd["nativeLink<br/>Compile to binary"]
        PublishLocalCmd["publishLocal<br/>Install locally"]
    end
    
    subgraph "Test Commands"
        TestAll["test-all<br/>Full test suite"]
        TestTools["test-tools<br/>Toolchain tests"]
        TestRuntime["test-runtime {version}<br/>Runtime tests"]
        TestGC["test-gc {version}<br/>GC validation"]
    end
    
    Developer --> SbtShell
    SbtShell --> TestLocal
    SbtShell --> NativeLinkCmd
    SbtShell --> PublishLocalCmd
    SbtShell --> TestAll
    TestAll --> TestTools
    TestAll --> TestRuntime
    TestTools --> TestGC
```

**Sources**: [project/Commands.scala:1-230](), [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:239-299]()

### CI/CD Pipeline

The project uses GitHub Actions for comprehensive testing across platforms:

| Workflow | File | Purpose |
|----------|------|---------|
| **run-tests-linux** | `.github/workflows/run-tests-linux.yml` | Linux testing (x86_64, multiple LLVM versions) |
| **run-tests-macos** | `.github/workflows/run-tests-macos.yml` | macOS testing (x86_64, ARM64) |
| **run-tests-windows** | `.github/workflows/run-tests-windows.yml` | Windows testing (MSVC toolchain) |
| **run-tests-linux-multiarch** | `.github/workflows/run-tests-linux-multiarch.yml` | Cross-compilation (ARM64, x86) |
| **run-jdk-compliance-tests** | `.github/workflows/run-jdk-compliance-tests.yml` | JDK 9-25 compatibility |
| **publish** | `.github/workflows/publish.yml` | Release and snapshot publishing |

**Sources**: [.github/workflows/run-tests-linux.yml:1-274](), [.github/workflows/run-tests-macos.yml:1-178](), [.github/workflows/run-tests-windows.yml:1-177](), [.github/workflows/publish.yml:1-152]()

### Test Matrix Strategy

The CI runs tests across multiple dimensions:

- **Scala versions**: 2.12, 2.13, 3.x
- **Build modes**: Debug, ReleaseFast, ReleaseSize, ReleaseFull
- **GC implementations**: Immix, Commix, Boehm, None
- **LTO modes**: None, Thin, Full
- **LLVM versions**: 14-20+ (platform-dependent)
- **Platforms**: Linux (Ubuntu), macOS, Windows

This produces hundreds of test combinations to ensure comprehensive platform coverage.

**Sources**: [.github/workflows/run-tests-linux.yml:94-147](), [.github/workflows/run-tests-macos.yml:50-127]()

## NIR Format and Versioning

NIR (Native Intermediate Representation) is the central abstraction that decouples the Scala frontend from the native backend.

### NIR Version System

The NIR format uses two version numbers defined in [nir/src/main/scala/scala/scalanative/nir/Versions.scala:1-60]():

- **`compat`** (currently 6): Compatibility level for breaking format changes
- **`revision`** (currently 11): Incremented for all format changes

Version compatibility rules:
- Compilers can read NIR with the same `compat` but lower `revision` (forward compatibility)
- Compilers cannot read NIR with higher `compat` (requires recompilation)
- The `current` version (0.5.x) determines the `currentBinaryVersion` for artifact publishing

### NIR Binary Version Calculation

The `binaryVersion()` function ([nir/src/main/scala/scala/scalanative/nir/Versions.scala:51-58]()) computes artifact binary versions:

- `0.x.y` → `0.x` (pre-1.0 versions)
- `x.y.z` → `x` (post-1.0 versions)

This enables proper dependency resolution in the Scala ecosystem.

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Versions.scala:1-60]()

## Runtime and Standard Library

The runtime provides the foundation for executing Scala Native programs:

```mermaid
graph TB
    subgraph "Core Runtime"
        RuntimePkg["runtime.package<br/>init(), enterMonitor(), throw*"]
        GC["runtime.GC<br/>Immix, Commix, Boehm, None"]
        Arrays["runtime.Arrays<br/>IntArray, ObjectArray, etc."]
        Intrinsics["runtime.Intrinsics<br/>load*, store*, cast*"]
    end
    
    subgraph "Java Standard Library"
        JavaLang["java.lang<br/>Object, String, Thread"]
        JavaIO["java.io<br/>File, Stream classes"]
        JavaNIO["java.nio<br/>Files, Paths"]
        JavaNet["java.net<br/>Socket, URL"]
    end
    
    subgraph "Platform Abstraction"
        PosixLib["posixlib<br/>unistd, fcntl, dirent"]
        WindowsLib["windowslib<br/>Win32 APIs, Winsock"]
    end
    
    RuntimePkg --> GC
    RuntimePkg --> Arrays
    RuntimePkg --> Intrinsics
    
    JavaLang --> RuntimePkg
    JavaIO --> JavaLang
    JavaNIO --> JavaIO
    JavaNet --> JavaIO
    
    JavaIO --> PosixLib
    JavaIO --> WindowsLib
```

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala](), [javalib/src/main/scala/java/lang/](), [posixlib/src/main/scala/](), [windowslib/src/main/scala/]()

## Key Entry Points

For developers exploring the codebase, these are the main entry points:

| Entry Point | Location | Purpose |
|-------------|----------|---------|
| `Build.build()` | [tools/src/main/scala/scala/scalanative/build/Build.scala:127-161]() | Main build orchestration |
| `ScalaNative.link()` | [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:35-50]() | NIR linking stage |
| `LLVM.compile()` | [tools/src/main/scala/scala/scalanative/build/LLVM.scala:49-65]() | LLVM IR compilation |
| `LLVM.link()` | [tools/src/main/scala/scala/scalanative/build/LLVM.scala:143-169]() | Native binary linking |
| `NirGenExpr.genExpr()` | [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala]() | Scala expression → NIR |
| `ScalaNativePluginInternal.nativeLinkImpl()` | [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:137-167]() | sbt task implementation |

**Sources**: [tools/src/main/scala/scala/scalanative/build/Build.scala:1-357](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:1-500](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:1-317]()

## Documentation and Release Process

Documentation is built using Sphinx ([docs/conf.py:1-404]()) with version information dynamically injected from Git tags. The release process ([.github/workflows/publish.yml:1-152]()) includes:

1. Version bump and tag creation (e.g., `v0.5.9`)
2. Compilation and testing across all Scala versions
3. Publishing to Maven Central with PGP signatures
4. Automated changelog generation via [scripts/changelog.scala:1-100]()
5. Documentation site update trigger

**Sources**: [docs/conf.py:28-72](), [.github/workflows/publish.yml:45-93](), [scripts/changelog.scala:1-100]()

---

