# Page: Overview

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

# Page: Build System

# Build System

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
- [javalib/src/main/scala/java/util/zip/Checksum.scala](javalib/src/main/scala/java/util/zip/Checksum.scala)
- [javalib/src/main/scala/java/util/zip/DataFormatException.scala](javalib/src/main/scala/java/util/zip/DataFormatException.scala)
- [javalib/src/main/scala/java/util/zip/ZipException.scala](javalib/src/main/scala/java/util/zip/ZipException.scala)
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
- [tools/src/main/scala/scala/scalanative/build/Build.scala](tools/src/main/scala/scala/scalanative/build/Build.scala)
- [tools/src/main/scala/scala/scalanative/build/Config.scala](tools/src/main/scala/scala/scalanative/build/Config.scala)
- [tools/src/main/scala/scala/scalanative/build/Discover.scala](tools/src/main/scala/scala/scalanative/build/Discover.scala)
- [tools/src/main/scala/scala/scalanative/build/LLVM.scala](tools/src/main/scala/scala/scalanative/build/LLVM.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala](tools/src/main/scala/scala/scalanative/build/NativeConfig.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeLib.scala](tools/src/main/scala/scala/scalanative/build/NativeLib.scala)
- [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala](tools/src/main/scala/scala/scalanative/build/ScalaNative.scala)
- [unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala](unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala)

</details>



The Scala Native build system is responsible for transforming Scala code into native executables. It integrates with SBT to provide a seamless development experience while managing the complete compilation pipeline from Scala source files to platform-specific binaries. This page describes how the build system is organized, configured, and used.

## Architecture Overview

The build system is designed as a layered architecture that separates the build tool integration (SBT) from the core compilation and linking logic.

```mermaid
flowchart TD
    subgraph "SBT Integration"
        SBTPlugin["ScalaNativePlugin"]
        SBTPluginInternal["ScalaNativePluginInternal"]
        SBTTasks["nativeLink, nativeLinkReleaseFast, etc."]
    end
    
    subgraph "Build Core"
        BuildClass["Build"]
        ScalaNativeClass["ScalaNative"]
        Config["Config/NativeConfig"]
        LLVM["LLVM Tools"]
        Discover["Discover"]
    end
    
    subgraph "External Tools"
        Clang["clang/clang++"]
        Linker["System Linker"]
    end
    
    SBTPlugin --> SBTPluginInternal
    SBTPluginInternal --> SBTTasks
    SBTTasks --> BuildClass
    
    BuildClass --> ScalaNativeClass
    BuildClass --> LLVM
    ScalaNativeClass --> LLVM
    
    Config --> BuildClass
    Discover --> Config
    
    LLVM --> Clang
    LLVM --> Linker
```

**Key Components:**

1. **SBT Integration Layer**: Provides SBT tasks and settings for Scala Native projects
2. **Build Core**: Contains the logic for the compilation pipeline
3. **Configuration**: Manages build and compiler settings
4. **External Tools**: LLVM toolchain and system linker used for compilation

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:50-508](), [tools/src/main/scala/scala/scalanative/build/Build.scala:19-301](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:18-313]()

## Build Pipeline

The Scala Native build pipeline transforms Scala code into native executables through a series of stages:

```mermaid
flowchart LR
    ScalaSource["Scala Source Files"] --> |"scalac + nscplugin"| NIR["Native IR (NIR)"]
    NIR --> |"Interflow"| OptimizedNIR["Optimized NIR"]
    OptimizedNIR --> |"Lower"| LLVMIR["LLVM IR"]
    LLVMIR --> |"clang"| ObjectFiles["Object Files (.o)"]
    ObjectFiles --> |"linker"| NativeBinary["Native Binary"]
    
    classpath["Classpath"] -.-> NIR
    NativeLib["Native Libraries"] -.-> ObjectFiles
```

This pipeline consists of the following stages:

1. **NIR Generation**: Scala code is compiled to Native Intermediate Representation (NIR) using the Scala compiler with the Scala Native compiler plugin
2. **Optimization**: The NIR is optimized using the Interflow optimizer
3. **Lowering**: The NIR is transformed into lower-level representation suitable for LLVM
4. **LLVM IR Generation**: The lowered NIR is transformed into LLVM IR
5. **Compilation**: LLVM IR is compiled to object files
6. **Linking**: Object files are linked together with native libraries to produce the final executable

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:100-133](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:32-72](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:41-176]()

## Build Configuration

The build system is configured through two main configuration classes:

1. **NativeConfig**: Controls compiler and linker settings
2. **Config**: Controls overall build settings

```mermaid
classDiagram
    class NativeConfig {
        +clang: Path
        +clangPP: Path
        +linkingOptions: Seq[String]
        +compileOptions: Seq[String]
        +targetTriple: Option[String]
        +gc: GC
        +lto: LTO
        +mode: Mode
        +buildTarget: BuildTarget
        +check: Boolean
        +optimize: Boolean
        +multithreading: Option[Boolean]
    }
    
    class Config {
        +baseDir: Path
        +testConfig: Boolean
        +workDir: Path
        +moduleName: String
        +baseName: String
        +artifactPath: Path
        +mainClass: Option[String]
        +classPath: Seq[Path]
        +sourcesClassPath: Seq[Path]
        +compilerConfig: NativeConfig
    }
    
    class GC {
        <<enumeration>>
        none
        boehm
        immix
        commix
    }
    
    class LTO {
        <<enumeration>>
        none
        thin
        full
    }
    
    class Mode {
        <<enumeration>>
        debug
        releaseFast
        releaseSize
        releaseFull
    }
    
    class BuildTarget {
        <<enumeration>>
        application
        libraryStatic
        libraryDynamic
    }
    
    Config --> NativeConfig
    NativeConfig --> GC
    NativeConfig --> LTO
    NativeConfig --> Mode
    NativeConfig --> BuildTarget
```

The **Config** object is constructed from SBT settings or directly from API calls, combining user-provided settings with defaults. The **NativeConfig** is primarily focused on compiler settings like:

- Paths to clang and clang++
- Compiler and linker options
- Garbage collector selection
- Compilation mode
- Optimization settings
- Target platform specifications

Sources: [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:7-808](), [tools/src/main/scala/scala/scalanative/build/Config.scala:7-336]()

## SBT Integration

The Scala Native SBT plugin provides tasks and settings for building Scala Native projects:

```mermaid
flowchart TD
    ScalaNativePlugin["ScalaNativePlugin"]
    ScalaNativePluginInternal["ScalaNativePluginInternal"]
    
    subgraph "SBT Tasks"
        nativeLink["nativeLink"]
        nativeLinkReleaseFast["nativeLinkReleaseFast"]
        nativeLinkReleaseFull["nativeLinkReleaseFull"]
        run["run"]
    end
    
    subgraph "SBT Settings"
        nativeConfig["nativeConfig"]
    end
    
    ScalaNativePlugin --> ScalaNativePluginInternal
    ScalaNativePluginInternal --> nativeLink
    ScalaNativePluginInternal --> nativeLinkReleaseFast
    ScalaNativePluginInternal --> nativeLinkReleaseFull
    ScalaNativePluginInternal --> run
    
    ScalaNativePluginInternal --> nativeConfig
```

The plugin provides the following key tasks and settings:

- **nativeLink**: Links the native executable
- **nativeLinkReleaseFast**: Links the native executable in release-fast mode
- **nativeLinkReleaseFull**: Links the native executable in release-full mode
- **run**: Runs the native executable
- **nativeConfig**: Configuration for the native build

These tasks are defined in the `ScalaNativePluginInternal` class and exposed through the `ScalaNativePlugin` class.

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala:1-61](), [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:177-346]()

## Build Implementation Details

The `Build` class in `scala.scalanative.build` is responsible for orchestrating the build process:

```mermaid
sequenceDiagram
    participant SBT as SBT Plugin
    participant Build as Build
    participant ScalaNative as ScalaNative
    participant LLVM as LLVM
    participant Clang as clang/linker
    
    SBT->>Build: buildCached()
    Build->>Build: checksum()
    alt no changes detected
        Build-->>SBT: cached binary
    else changes detected
        Build->>ScalaNative: link()
        ScalaNative-->>Build: linkerResult
        
        Build->>ScalaNative: optimize()
        ScalaNative-->>Build: optimizedResult
        
        Build->>ScalaNative: codegen()
        ScalaNative-->>Build: llvmIR
        
        Build->>LLVM: compile()
        LLVM->>Clang: compile
        Clang-->>LLVM: objectFiles
        LLVM-->>Build: objectFiles
        
        Build->>LLVM: link()
        LLVM->>Clang: link
        Clang-->>LLVM: binary
        LLVM-->>Build: binary
        
        Build-->>SBT: binary
    end
```

Key methods in the `Build` class:

- **buildCached**: Builds the project only if changes are detected
- **build**: Builds the project from scratch
- **compile**: Compiles generated IR and native libraries
- **link**: Links object files into a native binary
- **findAndCompileNativeLibraries**: Finds and compiles native libraries

The `ScalaNative` class provides methods for different stages of the compilation:

- **link**: Links the NIR code
- **optimize**: Optimizes the NIR code using Interflow
- **codegen**: Generates LLVM IR from NIR

The `LLVM` class provides methods for interacting with LLVM tools:

- **compile**: Compiles LLVM IR to object files
- **link**: Links object files into a binary

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:32-299](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:32-72](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:41-176]()

## Multi-Scala Version Support

Scala Native supports multiple Scala versions (2.12, 2.13, and 3.x) through a cross-versioning system:

```mermaid
flowchart TD
    ScalaVersions["ScalaVersions"]
    MultiScalaProject["MultiScalaProject"]
    
    subgraph "Cross-Versioning Support"
        scala212["scala212: 2.12.x"]
        scala213["scala213: 2.13.x"]
        scala3["scala3: 3.x"]
    end
    
    ScalaVersions --> scala212
    ScalaVersions --> scala213
    ScalaVersions --> scala3
    
    MultiScalaProject --> ScalaVersions
    
    scala212 --> crossScala212["crossScala212: 2.12.14-2.12.20"]
    scala213 --> crossScala213["crossScala213: 2.13.8-2.13.16"]
    scala3 --> crossScala3["crossScala3: 3.0.0-3.6.4"]
```

The `ScalaVersions` object in `project/ScalaVersions.scala` defines:
- The Scala versions supported by Scala Native
- The Scala versions used for publishing libraries
- Cross-Scala versions for testing and compatibility

The `MultiScalaProject` in `project/MultiScalaProject.scala` provides a mechanism to:
- Define projects that support multiple Scala versions
- Manage cross-compilation
- Handle version-specific dependencies and settings

Sources: [project/ScalaVersions.scala:1-79](), [project/MultiScalaProject.scala:1-207]()

## Build Environments and CI

Scala Native uses GitHub Actions for continuous integration, testing the build system across different operating systems and configurations:

```mermaid
flowchart LR
    subgraph "CI Workflows"
        LinuxTests["Linux Tests"]
        WindowsTests["Windows Tests"]
        MacOSTests["macOS Tests"]
        MultiarchTests["Multiarch Tests"]
    end
    
    subgraph "Test Configurations"
        ScalaVersions["Scala Versions: 2.12, 2.13, 3.x"]
        GC["GC: none, immix, commix, boehm"]
        BuildModes["Modes: debug, release-fast, release-size, release-full"]
        LTO["LTO: none, thin, full"]
    end
    
    LinuxTests --> ScalaVersions
    LinuxTests --> GC
    LinuxTests --> BuildModes
    LinuxTests --> LTO
    
    WindowsTests --> ScalaVersions
    WindowsTests --> GC
    WindowsTests --> BuildModes
    
    MacOSTests --> ScalaVersions
    MacOSTests --> GC
    MacOSTests --> BuildModes
    
    MultiarchTests --> |"linux-arm64, linux-x86"| ScalaVersions
```

The CI workflows test the build system on:
- Different operating systems (Linux, Windows, macOS)
- Different architectures (x86-64, ARM64, x86)
- Different Scala versions (2.12, 2.13, 3.x)
- Different garbage collectors (none, immix, commix, boehm)
- Different build modes (debug, release-fast, release-size, release-full)
- Different LTO settings (none, thin, full)

These tests ensure that the build system works correctly across various environments and configurations.

Sources: [.github/workflows/run-tests-linux.yml:1-206](), [.github/workflows/run-tests-windows.yml:1-177](), [.github/workflows/run-tests-macos.yml:1-175](), [.github/workflows/run-tests-linux-multiarch.yml:1-118]()

## Command-line Tool Discovery

The `Discover` class in `scala.scalanative.build` is responsible for finding external tools like clang and determining system-specific settings:

```mermaid
classDiagram
    class Discover {
        +mode(): Mode
        +optimize(): Boolean
        +LTO(): LTO
        +GC(): GC
        +clang(): Path
        +clangpp(): Path
        +compileOptions(): Seq[String]
        +linkingOptions(): Seq[String]
        +targetTriple(clang: Path): String
        -tryDiscover(binaryName: String, envPath: String): Try[Path]
        -discover(binaryName: String, envPath: Option[String]): Path
    }
```

The `Discover` class:
- Finds clang and clang++ binary paths
- Determines default compilation and linking options
- Detects the target architecture
- Reads environment variables for configuration

Key environment variables used:
- `SCALANATIVE_MODE`: Compilation mode
- `SCALANATIVE_OPTIMIZE`: Whether to enable optimization
- `SCALANATIVE_LTO`: LTO mode
- `SCALANATIVE_GC`: Garbage collector
- `LLVM_BIN`: Path to LLVM binaries
- `SCALANATIVE_INCLUDE_DIRS`: Additional include directories
- `SCALANATIVE_LIB_DIRS`: Additional library directories

Sources: [tools/src/main/scala/scala/scalanative/build/Discover.scala:14-313]()

## Command Reference

The `Commands` object in `project/Commands.scala` defines SBT commands for building and testing Scala Native:

| Command | Description |
|---------|-------------|
| `test-all` | Run all tests |
| `test-gc` | Test garbage collectors |
| `test-tools` | Test tooling |
| `test-runtime` | Test runtime |
| `test-mima` | Test binary compatibility |
| `test-scripted` | Run scripted tests |
| `publish-local-dev` | Publish local development version |
| `publish-release-for-version` | Publish release for a specific Scala version |

These commands are used for development and testing of Scala Native itself and can be run from SBT.

Sources: [project/Commands.scala:10-221]()

## Common Build Configurations

The following table shows common build configuration options and their defaults:

| Configuration | Default | Environment Variable | Description |
|---------------|---------|----------------------|-------------|
| Mode | `debug` | `SCALANATIVE_MODE` | Compilation mode (`debug`, `releaseFast`, `releaseSize`, `releaseFull`) |
| GC | `commix` | `SCALANATIVE_GC` | Garbage collector (`none`, `boehm`, `immix`, `commix`) |
| LTO | `none` | `SCALANATIVE_LTO` | Link Time Optimization (`none`, `thin`, `full`) |
| Optimize | `true` | `SCALANATIVE_OPTIMIZE` | Whether to optimize the intermediate code |
| Check | `false` | N/A | Whether to check NIR code for errors |
| LinkStubs | `true` | N/A | Whether to link stubs for unimplemented methods |
| Multithreading | `auto` | N/A | Whether to enable multithreading support |

These options can be configured through SBT settings or environment variables.

Sources: [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:7-808](), [tools/src/main/scala/scala/scalanative/build/Discover.scala:16-50]()

## SBT Plugin Implementation

The Scala Native SBT plugin is implemented in two main classes:

1. **ScalaNativePlugin**: The entry point for the SBT plugin, defines the plugin interface
2. **ScalaNativePluginInternal**: The implementation of the SBT plugin

The `ScalaNativePluginInternal` class defines:
- `scalaNativeDependencySettings`: Dependencies for Scala Native projects
- `scalaNativeBaseSettings`: Base settings for cross-version
- `scalaNativeGlobalSettings`: Global settings for Scala Native
- `scalaNativeConfigSettings`: Configuration settings for Scala Native
- `scalaNativeCompileSettings`: Compile settings for Scala Native
- `scalaNativeTestSettings`: Test settings for Scala Native
- `scalaNativeProjectSettings`: Project settings for Scala Native

The `nativeLinkImpl` method is the core method for linking Scala Native projects. It takes:
- The native configuration
- SBT logger
- Base directory
- Module name
- Main class
- Test configuration flag
- Classpath
- Sources classpath
- Native logger

It returns the path to the native binary.

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala:1-61](), [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:50-508]()

---

# Page: Project Structure and Version Management

# Project Structure and Version Management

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
- [javalib/src/main/scala/java/util/zip/Checksum.scala](javalib/src/main/scala/java/util/zip/Checksum.scala)
- [javalib/src/main/scala/java/util/zip/DataFormatException.scala](javalib/src/main/scala/java/util/zip/DataFormatException.scala)
- [javalib/src/main/scala/java/util/zip/ZipException.scala](javalib/src/main/scala/java/util/zip/ZipException.scala)
- [project/Build.scala](project/Build.scala)
- [project/Commands.scala](project/Commands.scala)
- [project/MultiScalaProject.scala](project/MultiScalaProject.scala)
- [project/ScalaVersions.scala](project/ScalaVersions.scala)
- [project/Settings.scala](project/Settings.scala)
- [project/build.properties](project/build.properties)
- [unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala](unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala)

</details>



Scala Native supports multiple Scala versions (2.12, 2.13, and 3.x) through a custom build system abstraction called `MultiScalaProject`. This page explains how the project is organized in the repository, how version definitions are managed, and how cross-compilation works across Scala versions.

## Repository Structure

The Scala Native repository is organized into logical components, each represented as a `MultiScalaProject` that compiles for multiple Scala versions:

```mermaid
graph TB
    subgraph "Compiler Plugins"
        nscPlugin["nscPlugin<br/>(Scala 2 & 3 compiler plugin)"]
        junitPlugin["junitPlugin<br/>(JUnit integration)"]
    end
    
    subgraph "Core Toolchain"
        nir["nir / nirJVM<br/>(Native IR definitions)"]
        util["util / utilJVM<br/>(Utilities)"]
        tools["tools / toolsJVM<br/>(Linker, optimizer, codegen)"]
    end
    
    subgraph "Standard Libraries"
        nativelib["nativelib<br/>(GC, arrays, intrinsics)"]
        clib["clib<br/>(C bindings)"]
        posixlib["posixlib<br/>(POSIX APIs)"]
        windowslib["windowslib<br/>(Windows APIs)"]
        javalib["javalib<br/>(java.* implementation)"]
        auxlib["auxlib<br/>(Auxiliary runtime)"]
        scalalib["scalalib / scala3lib<br/>(Scala stdlib patches)"]
    end
    
    subgraph "Testing Infrastructure"
        testInterface["testInterface<br/>(Test framework)"]
        testInterfaceSbtDefs["testInterfaceSbtDefs<br/>(SBT definitions)"]
        testRunner["testRunner<br/>(JVM test runner)"]
        junitRuntime["junitRuntime<br/>(JUnit runtime)"]
    end
    
    subgraph "SBT Plugin"
        sbtScalaNative["sbt-scala-native<br/>(Not cross-built)"]
    end
    
    nscPlugin -.-> nir
    tools -.-> nir
    tools -.-> util
    nativelib -.-> javalibintf
    posixlib -.-> nativelib
    posixlib -.-> clib
    windowslib -.-> nativelib
    windowslib -.-> clib
    javalib -.-> posixlib
    javalib -.-> windowslib
    auxlib -.-> nativelib
    scalalib -.-> auxlib
    sbtScalaNative -.-> toolsJVM
    testInterface -.-> javalib
    
    style nscPlugin fill:#f9f9f9
    style tools fill:#f9f9f9
    style javalib fill:#f9f9f9
```

Each box represents a logical component. Most components are built as `MultiScalaProject` (compiled for 2.12, 2.13, 3, and optionally 3-next), while `sbt-scala-native` is built only for Scala 2.12 (the version used by SBT).

**Projects are categorized into lists in Build.scala:**

| List | Purpose | Projects |
|------|---------|----------|
| `compilerPlugins` | Compiler integration | `nscPlugin`, `junitPlugin` |
| `publishedMultiScalaProjects` | All published artifacts | Plugins + toolchain + libraries + test infrastructure |
| `testMultiScalaProjects` | Test projects | `tests`, `testsExt`, `scalaPartest`, etc. |
| `noCrossProjects` | Non-cross-compiled | `sbtScalaNative`, `javalibintf` |

Sources: [project/Build.scala:30-61]()

## Version Management with ScalaVersions.scala

All Scala version definitions are centralized in `ScalaVersions.scala`. This file serves as the single source of truth for:

1. **Cross-compilation versions** - Full version numbers for compiler plugins
2. **Publishing versions** - Stable versions used for library artifacts
3. **Nightly versions** - Experimental Scala 3 nightlies

### Cross-Compilation Versions

The `crossScalaXXX` values define all patch versions that compiler plugins are cross-compiled for:

**Scala 2.12 versions (14-21):**
```
2.12.14, 2.12.15, 2.12.16, 2.12.17, 2.12.18, 2.12.19, 2.12.20, 2.12.21
```

**Scala 2.13 versions (8-18):**
```
2.13.8, 2.13.9, 2.13.10, 2.13.11, 2.13.12, 2.13.13, 2.13.14, 2.13.15, 2.13.16, 2.13.17, 2.13.18
```

**Scala 3 versions:**
```
3.1.2, 3.1.3, 3.2.0, 3.2.1, 3.2.2, 3.3.0-3.3.7 (LTS), 3.4.0-3.4.3, 3.5.0-3.5.2, 3.6.2-3.6.4, 3.7.0-3.7.4
```

Note: The system skips Scala 3.6.0 and 3.6.1 due to known issues.

Sources: [project/ScalaVersions.scala:21-34]()

### Publishing Versions

Libraries (nativelib, javalib, scalalib, etc.) are published with specific stable versions:

| Binary Version | Publish Version | Usage |
|----------------|-----------------|-------|
| `2.12` | Last in `crossScala212` (currently 2.12.21) | Latest stable 2.12.x |
| `2.13` | First in `crossScala213` (currently 2.13.8) | Minimum supported 2.13.x |
| `3` | Last in `crossScala3` (currently 3.7.4) | Latest stable 3.x |
| `3-publish` | `scala3PublishVersion` (3.1.3) | Artifact compatibility baseline |

The minimum 2.13 publish version ensures forward binary compatibility within the 2.13.x series. The Scala 3 publish version (3.1.3) is the minimum Scala 3 version guaranteed to work with published artifacts.

Sources: [project/ScalaVersions.scala:41-47]()

### RC and Nightly Versions

**Release Candidates** are tested in scheduled nightly CI to ensure compiler plugin compatibility with upcoming Scala releases:

```scala
lazy val scala3RCVersions = List("3.8.0-RC4")
```

**Nightly Snapshots** track the bleeding edge of Scala 3 development:

```scala
val scala3Nightly = "3.8.1-RC1-bin-20251229-e73ff2c-NIGHTLY"
```

These versions are used by the `v3Next` project variant to catch regressions early.

Sources: [project/ScalaVersions.scala:38-50]()

### Dynamic Version Extension

The `EXTRA_CROSS_SCALA_VERSION` environment variable allows dynamically adding a Scala version without modifying `ScalaVersions.scala`:

```scala
private def extraCrossScalaVersion(binVersionPrefix: String) = sys.env
  .get("EXTRA_CROSS_SCALA_VERSION")
  .filter(_.startsWith(binVersionPrefix))
```

This is used in the `publishForScalaRelease.yml` workflow to publish artifacts for newly released Scala versions.

Sources: [project/ScalaVersions.scala:71-73](), [.github/workflows/publishForScalaRelease.yml:59]()

## The MultiScalaProject Abstraction

`MultiScalaProject` is a custom SBT abstraction that represents a single logical component that must be compiled for multiple Scala versions. It internally manages a map of physical SBT `Project` instances, one per Scala binary version.

### MultiScalaProject Structure

**Core Components:**

```mermaid
graph TB
    subgraph "MultiScalaProject('nativelib')"
        name["name: String<br/>'nativelib'"]
        projects["projects: Map[String, Project]"]
        
        subgraph "Physical Projects"
            p212["'2.12' → nativelib2_12<br/>baseDir: nativelib/native/.2.12"]
            p213["'2.13' → nativelib2_13<br/>baseDir: nativelib/native/.2.13"]
            p3["'3' → nativelib3<br/>baseDir: nativelib/native/.3"]
            p3next["'3-next' → nativelib3_next<br/>baseDir: nativelib/native/.3-next"]
        end
    end
    
    projects --> p212
    projects --> p213
    projects --> p3
    projects --> p3next
```

**API Methods:**

| Method | Purpose | Example |
|--------|---------|---------|
| `v2_12`, `v2_13`, `v3`, `v3Next` | Direct access to version-specific projects | `nativelib.v2_12` |
| `forBinaryVersion(String)` | Programmatic access by version string | `nativelib.forBinaryVersion("2.13")` |
| `settings(SettingsDefinition*)` | Apply settings to all versions | `nativelib.settings(publishSettings(...))` |
| `dependsOn(MultiScalaProject*)` | Declare cross-version dependencies | `posixlib.dependsOn(nativelib, clib)` |
| `mapBinaryVersions(String => Project => Project)` | Apply version-specific transformations | See below |

Sources: [project/MultiScalaProject.scala:11-47]()

### Creating a MultiScalaProject

The `MultiScalaProject.apply` factory method constructs the version-specific projects:

```scala
def apply(
    name: String,
    base: Option[File] = None,
    additionalIDEScalaVersions: List[String] = Nil,
    platform: Platform = NoPlatform,
    idNoSuffix: Boolean = false,
    nameSuffix: Boolean = false
): MultiScalaProject
```

**Parameters:**
- `name`: Logical name (e.g., "nativelib")
- `base`: Base directory (defaults to `file(name)`)
- `platform`: `Native`, `JVM`, or `NoPlatform` - determines directory structure
- `idNoSuffix`/`nameSuffix`: Controls whether platform suffix is added to project ID/name

**Generated Project Structure:**

For `MultiScalaProject("nativelib", platform = Native)`:

```
nativelib/
├── src/
│   └── main/
│       ├── scala/          # Shared sources
│       ├── scala-2/        # Scala 2.x sources
│       ├── scala-2.12/     # Scala 2.12-specific sources
│       ├── scala-2.13/     # Scala 2.13-specific sources
│       ├── scala-2.13+/    # Scala 2.13+ sources
│       ├── scala-3/        # Scala 3-specific sources
│       └── resources/
└── native/
    ├── .2.12/              # SBT metadata for 2.12 project
    ├── .2.13/              # SBT metadata for 2.13 project
    ├── .3/                 # SBT metadata for 3 project
    └── .3-next/            # SBT metadata for 3-next project
```

The `sharedSourceDirs` logic automatically includes appropriate version-specific directories based on the project's Scala version.

Sources: [project/MultiScalaProject.scala:199-245](), [project/MultiScalaProject.scala:247-271]()

### Project ID Convention

Physical project IDs follow a naming pattern: `<name><binaryVersion>`, where the binary version is transformed:

| Binary Version | Suffix | Example |
|----------------|--------|---------|
| 2.12 | `2_12` | `nativelib2_12` |
| 2.13 | `2_13` | `nativelib2_13` |
| 3 | `3` | `nativelib3` |
| 3-next | `3_next` | `nativelib3_next` |

This allows SBT to distinguish the projects while making it clear they're versions of the same component.

Sources: [project/MultiScalaProject.scala:190-194](), [project/MultiScalaProject.scala:226]()

## Project Dependencies and Build Flow

### Declaring Dependencies

The `dependsOn` method on `MultiScalaProject` establishes version-matched dependencies. When you write:

```scala
lazy val posixlib = MultiScalaProject("posixlib")
  .dependsOn(nativelib, clib)
```

The system automatically creates these classpath dependencies:
- `posixlib2_12` → `nativelib2_12`, `clib2_12`
- `posixlib2_13` → `nativelib2_13`, `clib2_13`
- `posixlib3` → `nativelib3`, `clib3`
- `posixlib3_next` → `nativelib3_next`, `clib3_next`

**Implementation:**

The `dependsOn` method maps each dependency project to a `ClasspathDependency` for the corresponding version, then zips them together:

```scala
def dependsOn(deps: ScopedMultiScalaProject*): MultiScalaProject = {
  def classpathDependency(d: ScopedMultiScalaProject) =
    strictMapValues(d.project.projects)(
      ClasspathDependency(_, d.configuration)
    )

  val depsByVersion: Map[String, Seq[ClasspathDependency]] =
    strictMapValues(deps.flatMap(classpathDependency).groupBy(_._1))(
      _.map(_._2)
    )
  zipped(depsByVersion)(_.dependsOn(_: _*))
}
```

Sources: [project/Build.scala:416-419](), [project/MultiScalaProject.scala:55-82]()

### Dependency Graph Example

**Runtime Library Stack:**

```mermaid
graph TB
    nativelib["nativelib<br/>(GC, arrays, intrinsics)"]
    clib["clib<br/>(C standard library bindings)"]
    posixlib["posixlib<br/>(POSIX system calls)"]
    windowslib["windowslib<br/>(Windows API bindings)"]
    javalib["javalib<br/>(java.* implementation)"]
    auxlib["auxlib<br/>(Auxiliary runtime support)"]
    scalalib["scalalib/scala3lib<br/>(Scala stdlib patches)"]
    
    clib --> nativelib
    posixlib --> nativelib
    posixlib --> clib
    windowslib --> nativelib
    windowslib --> clib
    javalib --> posixlib
    javalib --> windowslib
    javalib --> clib
    auxlib --> nativelib
    auxlib --> clib
    scalalib --> auxlib
```

Each arrow represents a `.dependsOn(...)` call that creates version-matched dependencies across all Scala versions.

Sources: [project/Build.scala:396-414](), [project/Build.scala:428-440](), [project/Build.scala:460-468](), [project/Build.scala:470-601]()

### zippedSettings for Cross-Project References

Sometimes you need to reference other projects from within SBT settings. The `zippedSettings` method provides version-matched `LocalProject` references:

```scala
lazy val tools = MultiScalaProject("tools", ...)
  .zippedSettings(
    Seq("nscplugin", "javalib", "scalalib"),
    versionsProjectReplacement = scalalibProjectSelect
  ) {
    case Seq(nscPlugin, javalib, scalalib) =>
      toolsBuildInfoSettings(nscPlugin, javalib, scalalib)
  }
```

For each version of `tools`, this creates `LocalProject` references to the corresponding versions of `nscplugin`, `javalib`, and `scalalib`. The `versionsProjectReplacement` parameter allows substituting project names per version (e.g., using `scala3lib` instead of `scalalib` for Scala 3).

Sources: [project/Build.scala:222-228](), [project/MultiScalaProject.scala:108-123]()

## Version-Specific Customization

### mapBinaryVersions

The `mapBinaryVersions` method applies transformations to projects based on their Scala version:

```scala
def mapBinaryVersions(
    mapping: String => Project => Project
): MultiScalaProject = {
  copy(projects = projects.map {
    case (binVersion, project) => (binVersion, mapping(binVersion)(project))
  })
}
```

**Common Use Cases:**

1. **Version-specific settings** - Apply different compiler options, dependencies, or configurations
2. **Conditional features** - Enable/disable functionality based on Scala version
3. **API differences** - Handle breaking changes between Scala 2 and 3

Sources: [project/MultiScalaProject.scala:39-45]()

### Example: scalalib vs scala3lib

The `scalalib` project demonstrates complex version-specific handling. For Scala 2.x, it patches the `scala-library`, but for Scala 3, it becomes `scala3lib` and patches `scala3-library_3`:

```mermaid
graph LR
    subgraph "Scala 2.12"
        scalalib212["scalalib2_12"]
        stdlib212["scala-library 2.12.x"]
        scalalib212 -.patches.-> stdlib212
    end
    
    subgraph "Scala 2.13"
        scalalib213["scalalib2_13"]
        stdlib213["scala-library 2.13.x"]
        scalalib213 -.patches.-> stdlib213
    end
    
    subgraph "Scala 3"
        scala3lib3["scala3lib3<br/>(renamed from scalalib3)"]
        stdlib3["scala3-library 3.x"]
        scalalib213_dep["scalalib 2.13.8<br/>(for compatibility)"]
        scala3lib3 -.patches.-> stdlib3
        scala3lib3 --> scalalib213_dep
    end
```

**Implementation:**

```scala
lazy val scalalib: MultiScalaProject =
  MultiScalaProject("scalalib")
    .mapBinaryVersions {
      case "2.12" | "2.13" =>
        _.settings(
          scalacOptions += "-language:postfixOps",
          commonScalalibSettings("scala-library", shouldAddDependencyForVersion = usesSelfContainedStdlib(_))
        )
      case "3" | "3-next" =>
        _.settings(
          Compile / sources := {
            if (usesSelfContainedStdlib(scalaVersion.value)) (Compile / sources).value
            else Seq.empty[File]
          },
          scalacOptions += "-language:implicitConversions"
        )
    }
```

For Scala 3.8+, which uses self-contained stdlib, no sources are compiled (empty `Seq.empty[File]`). For earlier Scala 3 versions, it compiles adaptation sources.

Sources: [project/Build.scala:470-601](), [project/Build.scala:603-647]()

### Example: Disabling Docs for Specific Versions

Some projects disable documentation generation for specific Scala versions due to compiler bugs:

```scala
lazy val nir = MultiScalaProject("nir", ...)
  .mapBinaryVersions {
    case "2.12" => _.settings(disabledDocsSettings)
    case _      => identity
  }
```

This disables ScalaDoc generation for Scala 2.12 due to issues with literal constant handling in ScalaDoc.

Sources: [project/Build.scala:173-178](), [project/Build.scala:192-196]()

### Platform-Specific Projects

Some projects have both Native and JVM variants, using different platform suffixes:

```scala
lazy val nir = MultiScalaProject("nir", platform = MultiScalaProject.Native, idNoSuffix = true)
lazy val nirJVM = MultiScalaProject("nir", platform = MultiScalaProject.JVM)
```

This creates:
- `nir2_12`, `nir2_13`, `nir3` (Native, no suffix per `idNoSuffix = true`)
- `nirJVM2_12`, `nirJVM2_13`, `nirJVM3` (JVM, with suffix)

The Native and JVM variants share sources from `nir/src/` but compile to different directories (`nir/native/.X/` vs `nir/jvm/.X/`).

Sources: [project/Build.scala:173-184](), [project/Build.scala:186-197](), [project/MultiScalaProject.scala:158-171]()

## Cross-Version Testing

### CI Matrix Strategy

GitHub Actions workflows test all Scala versions across multiple platforms. The strategy matrix is defined in workflow files:

**Linux:**
```yaml
strategy:
  fail-fast: false
  matrix:
    scala: [2.12, 2.13, 3, 3-next]
```

**Windows and macOS:**
```yaml
strategy:
  fail-fast: false
  matrix:
    scala: [2.12, 2.13, 3]
```

Each job runs `test-runtime ${{ matrix.scala }}`, which invokes the custom test command for that version.

Sources: [.github/workflows/run-tests-linux.yml:77-79](), [.github/workflows/run-tests-windows.yml:22-23](), [.github/workflows/run-tests-macos.yml:22-23]()

### Custom Test Commands

The `Commands.scala` file defines SBT commands that operate across versions:

**test-runtime:**
```scala
lazy val testRuntime = projectVersionCommand("test-runtime") {
  case (version, state) =>
    val runs =
      List(sandbox)
        .map(_.forBinaryVersion(version).id)
        .map(id => s"$id/run")

    val tests = List(
      testsJVM,
      Build.tests,
      testsExtJVM,
      testsExt,
      junitTestOutputsJVM,
      junitTestOutputsNative,
      scalaPartestJunitTests
    ).map(_.forBinaryVersion(version).id)
      .map(id => s"$id/test")
    runs ::: tests ::: state
}
```

**Usage:**
```bash
sbt "test-runtime 2.13"  # Tests all runtime components for Scala 2.13
sbt "test-tools 3"       # Tests toolchain for Scala 3
sbt "test-gc 2.12"       # Tests all GC implementations for Scala 2.12
```

These commands use `forBinaryVersion` to select the appropriate physical project for the requested Scala version.

Sources: [project/Commands.scala:51-71](), [project/Commands.scala:31-49](), [project/Commands.scala:73-92]()

### Version-Specific Test Filtering

Tests can be conditionally enabled based on Scala version using SBT settings:

**Example from scalaPartest:**
```scala
lazy val scalaPartest = MultiScalaProject("scalaPartest", ...)
  .settings(
    shouldPartestSetting,
    Compile / sources := {
      if (!shouldPartest.value) Nil
      else (Compile / sources).value
    }
  )
```

The `shouldPartest` setting determines whether Scala partest infrastructure should be compiled based on the Scala version (it's not supported for Scala 3).

Sources: [project/Build.scala:855-916]()

## Publishing for Multiple Scala Versions

Scala Native's publishing system handles publishing artifacts for all supported Scala versions:

```scala
lazy val publishReleaseForVersion =
  projectVersionCommand("publish-release-for-version") {
    case (binVersion, state) =>
      val (scalaVersion, crossScalaVersions) = binVersion match {
        case "2.12" => ScalaVersions.scala212 -> ScalaVersions.crossScala212
        case "2.13" =>
          ScalaVersions.scala213PublishVersion -> ScalaVersions.crossScala213
        case "3" =>
          ScalaVersions.scala3PublishVersion -> ScalaVersions.crossScala3
        case _ => sys.error(s"Invalid Scala binary version: '$binVersion'")
      }
      val publishCommand = "publishSigned"
      val publishBaseVersion = s"++$scalaVersion; $publishCommand"
      val publishCrossVersions = crossScalaVersions
        .diff(scalaVersion :: Nil) // exclude already published base version
        .toList
        .map { crossVersion =>
          Build.crossPublishedMultiScalaProjects
            .map(_.forBinaryVersion(binVersion))
            .map(project => s"${project.id}/$publishCommand")
            .mkString(s"++ $crossVersion; all ", " ", "")
        }
      // ...
  }
```

For new Scala versions, the system can dynamically add support using the `EXTRA_CROSS_SCALA_VERSION` environment variable:

```scala
private def extraCrossScalaVersion(binVersionPrefix: String) = sys.env
  .get("EXTRA_CROSS_SCALA_VERSION")
  .filter(_.startsWith(binVersionPrefix))
```

The `publishForScalaRelease.yml` workflow shows how this is used:

```yaml
- name: Publish release 0.5.x
  env:
    MAVEN_USER: "${{ secrets.SONATYPE_USER }}"
    MAVEN_PASSWORD: "${{ secrets.SONATYPE_PASSWORD }}"
    PGP_PASSPHRASE: "${{ secrets.PGP_PASSWORD }}"
    EXTRA_CROSS_SCALA_VERSION: "${{ inputs.scala-version }}"
  run: >
    sbt '
      ++${{ inputs.scala-version }} -v; 
      nscplugin${{ env.project-version }}/publishSigned;
      junitPlugin${{ env.project-version }}/publishSigned;
      scalalib${{ env.project-version }}/publishSigned
    '
```

Sources: [project/Commands.scala:188-220](), [project/ScalaVersions.scala:68-70](), [.github/workflows/publishForScalaRelease.yml:52-67]()

## Conclusion

Scala Native's multi-Scala version support is a sophisticated system that ensures compatibility across a wide range of Scala versions. The `MultiScalaProject` architecture, combined with careful version management in `ScalaVersions.scala`, allows Scala Native to:

1. Support multiple Scala versions from a single codebase
2. Handle version-specific differences when necessary
3. Ensure that dependencies are correctly resolved for each Scala version
4. Test consistently across all supported versions
5. Publish artifacts that work with different Scala versions
6. Quickly adapt to new Scala releases

This system enables Scala Native to maintain broad compatibility within the Scala ecosystem while continuing to evolve and improve.

---

# Page: SBT Plugin and Native Configuration

# SBT Plugin and Native Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sbt](build.sbt)
- [project/Deps.scala](project/Deps.scala)
- [project/MyScalaNativePlugin.scala](project/MyScalaNativePlugin.scala)
- [project/build.sbt](project/build.sbt)
- [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala](sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala)
- [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala](sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala)
- [scala-partest/src/main/scala/scala/tools/partest/scalanative/PartestTask.scala](scala-partest/src/main/scala/scala/tools/partest/scalanative/PartestTask.scala)
- [tools/src/main/scala/scala/scalanative/build/Build.scala](tools/src/main/scala/scala/scalanative/build/Build.scala)
- [tools/src/main/scala/scala/scalanative/build/Config.scala](tools/src/main/scala/scala/scalanative/build/Config.scala)
- [tools/src/main/scala/scala/scalanative/build/Discover.scala](tools/src/main/scala/scala/scalanative/build/Discover.scala)
- [tools/src/main/scala/scala/scalanative/build/LLVM.scala](tools/src/main/scala/scala/scalanative/build/LLVM.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala](tools/src/main/scala/scala/scalanative/build/NativeConfig.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeLib.scala](tools/src/main/scala/scala/scalanative/build/NativeLib.scala)
- [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala](tools/src/main/scala/scala/scalanative/build/ScalaNative.scala)

</details>



## Purpose and Scope

This page documents the `sbt-scala-native` plugin and the `NativeConfig` settings system that control how Scala Native compiles and links applications. It covers:

- The SBT plugin architecture and settings injection
- The `NativeConfig` object and its configuration options (garbage collector, compilation mode, LTO, etc.)
- LLVM toolchain discovery and integration
- Build tasks (`nativeLink`, `nativeLinkReleaseFast`, `nativeLinkReleaseFull`)
- How configuration flows from SBT to the native toolchain

For information about project structure and multi-version support, see [Project Structure and Version Management](#2.1). For details about the compilation pipeline that uses these configurations, see [Compiler Pipeline](#3).

---

## Plugin Architecture

The `sbt-scala-native` plugin follows a delegation pattern where the public plugin interface delegates to an internal implementation. This separation keeps build logic in the `tools` module to enable reuse by other build tools like Mill and scala-cli.

### Plugin Entry Point

The main plugin is `ScalaNativePlugin`, an SBT `AutoPlugin` that requires `JvmPlugin` and automatically enables when applied to a project.

**Plugin Structure**

```mermaid
graph TB
    User["User build.sbt"]
    Plugin["ScalaNativePlugin<br/>(AutoPlugin)"]
    Internal["ScalaNativePluginInternal<br/>(object)"]
    GlobalSettings["scalaNativeGlobalSettings"]
    ProjectSettings["scalaNativeProjectSettings"]
    CompileSettings["scalaNativeCompileSettings"]
    TestSettings["scalaNativeTestSettings"]
    
    User -->|"enablePlugins(ScalaNativePlugin)"| Plugin
    Plugin -->|"delegates to"| Internal
    Internal --> GlobalSettings
    Internal --> ProjectSettings
    ProjectSettings --> CompileSettings
    ProjectSettings --> TestSettings
    
    GlobalSettings -->|"creates"| NativeConfigEmpty["nativeConfig := NativeConfig.empty"]
    GlobalSettings -->|"discovers"| Toolchain["clang, clang++, compile/link options"]
    
    CompileSettings -->|"defines"| NativeLink["nativeLink task"]
    CompileSettings -->|"defines"| Run["run task"]
    
    TestSettings -->|"defines"| TestFrameworks["loadedTestFrameworks"]
    TestSettings -->|"configures"| MainClass["mainClass := TestMain"]
```

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala:1-61](), [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:35-49]()

### Settings Hierarchy

Settings are injected at different scopes following a hierarchical call order:

| Order | Method | Scope | Purpose |
|-------|--------|-------|---------|
| 1 | `scalaNativeGlobalSettings` | `Global` | Initialize empty `nativeConfig`, discover toolchain |
| 2 | `scalaNativeProjectSettings` | Project | Add dependencies, configure cross-version |
| 3 | `scalaNativeBaseSettings` | Project | Set `crossVersion` to `ScalaNativeCrossVersion.binary` |
| 4 | `scalaNativeCompileSettings` | `Compile` config | Define `nativeLink`, `run`, `nativeLinkRelease*` tasks |
| 5 | `scalaNativeTestSettings` | `Test` config | Configure test framework loading, set `mainClass` |
| 6 | `scalaNativeConfigSettings` | Per-config | Called 6 times (3 Scala versions × 2 configs) |

The `scalaNativeConfigSettings` method is the workhorse, invoked separately for `Compile` and `Test` configurations for each Scala version in the build.

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:95-363]()

### Dependency Management

The plugin automatically adds Scala Native standard libraries and compiler plugin as dependencies:

```scala
// Standard libraries added automatically
libraryDependencies ++= Seq(
  "org.scala-native" %%% "nativelib" % nativeVersion,
  "org.scala-native" %%% "clib" % nativeVersion,
  "org.scala-native" %%% "posixlib" % nativeVersion,
  "org.scala-native" %%% "windowslib" % nativeVersion,
  "org.scala-native" %%% "javalib" % nativeVersion,
  "org.scala-native" %%% "auxlib" % nativeVersion,
  "org.scala-native" %%% "scalalib" % scalalibVersion, // or scala3lib for Scala 3
  "org.scala-native" %%% "test-interface" % nativeVersion % Test,
  compilerPlugin("org.scala-native" % "nscplugin" % nativeVersion cross CrossVersion.full)
)
```

The plugin also handles exclusion rules to prevent conflicts between Scala 2.13 and Scala 3 cross-published artifacts.

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:55-93]()

---

## NativeConfig Configuration Object

`NativeConfig` is an immutable configuration object that controls all aspects of native compilation. It is exposed as the `nativeConfig` SBT task key and can be modified using `withX` methods.

### Core Configuration Structure

```mermaid
graph TB
    subgraph "NativeConfig Object"
        Toolchain["Toolchain Paths<br/>clang, clangPP"]
        Options["Compilation Options<br/>compileOptions, linkingOptions<br/>cOptions, cppOptions"]
        GC["Garbage Collector<br/>gc: GC"]
        Mode["Compilation Mode<br/>mode: Mode"]
        LTO["Link-Time Optimization<br/>lto: LTO"]
        BuildTarget["Build Target<br/>buildTarget: BuildTarget"]
        Other["Other Settings<br/>optimize, check, dump<br/>multithreading, sanitizer"]
        Debugging["Source-Level Debugging<br/>sourceLevelDebuggingConfig"]
        Resources["Resource Embedding<br/>embedResources"]
    end
    
    NativeConfig --> Toolchain
    NativeConfig --> Options
    NativeConfig --> GC
    NativeConfig --> Mode
    NativeConfig --> LTO
    NativeConfig --> BuildTarget
    NativeConfig --> Other
    NativeConfig --> Debugging
    NativeConfig --> Resources
    
    GC --> GCImmix["Immix (default)"]
    GC --> GCCommix["Commix"]
    GC --> GCBoehm["Boehm"]
    GC --> GCNone["None"]
    
    Mode --> ModeDebug["Debug (O0)"]
    Mode --> ModeReleaseFast["ReleaseFast (O2)"]
    Mode --> ModeReleaseSize["ReleaseSize (Oz)"]
    Mode --> ModeReleaseFull["ReleaseFull (O3)"]
    
    LTO --> LTONone["None"]
    LTO --> LTOThin["Thin"]
    LTO --> LTOFull["Full"]
    
    BuildTarget --> Application["Application"]
    BuildTarget --> LibraryDynamic["LibraryDynamic"]
    BuildTarget --> LibraryStatic["LibraryStatic"]
```

Sources: [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:7-320]()

### Key Configuration Options

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `clang` | `Path` | Discovered | Path to `clang` executable |
| `clangPP` | `Path` | Discovered | Path to `clang++` executable |
| `gc` | `GC` | `GC.Immix` | Garbage collector implementation |
| `mode` | `Mode` | `Mode.Debug` | Compilation mode (optimization level) |
| `lto` | `LTO` | `LTO.None` | Link-time optimization strategy |
| `buildTarget` | `BuildTarget` | `Application` | Output type (executable, dynamic lib, static lib) |
| `optimize` | `Boolean` | `true` | Enable Interflow optimizer |
| `check` | `Boolean` | `false` | Check NIR well-formedness |
| `checkFatalWarnings` | `Boolean` | `false` | Treat NIR check warnings as errors |
| `multithreading` | `Option[Boolean]` | `None` (detect) | Enable multithreading support |
| `sanitizer` | `Option[Sanitizer]` | `None` | Enable address/thread sanitizer |
| `linkStubs` | `Boolean` | `false` | Link unimplemented stubs |
| `embedResources` | `Boolean` | `false` | Embed resources in binary |

Sources: [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:36-143]()

### Garbage Collector Options

The `gc` setting selects the memory management strategy:

**GC Implementations**

```mermaid
graph LR
    GC["GC sealed trait"]
    
    GC --> Immix["Immix<br/>Parallel, generational<br/>Mark-region collector"]
    GC --> Commix["Commix<br/>Concurrent variant<br/>of Immix"]
    GC --> Boehm["Boehm<br/>Conservative<br/>stop-the-world"]
    GC --> None["None<br/>No collection<br/>(grows indefinitely)"]
    
    Immix -.->|"links"| LibImmix["libimmix.a"]
    Commix -.->|"links"| LibCommix["libcommix.a"]
    Boehm -.->|"links"| LibGC["libgc.a"]
```

Each GC provides a `links` property that specifies required native libraries:

```scala
sealed abstract class GC(val name: String, val links: Seq[String])
object GC {
  case object Immix extends GC("immix", Seq("gc"))
  case object Commix extends GC("commix", Seq("gc"))
  case object Boehm extends GC("boehm", Seq("gc"))
  case object None extends GC("none", Seq.empty)
  val default: GC = Immix
}
```

Sources: [tools/src/main/scala/scala/scalanative/build/GC.scala]() (referenced in NativeConfig.scala)

### Compilation Mode

The `mode` setting controls optimization level and debug information:

| Mode | LLVM Opt | Use Case |
|------|----------|----------|
| `Debug` | `-O0` | Development, debugging |
| `ReleaseFast` | `-O2` | Fast compilation, good performance |
| `ReleaseSize` | `-Oz` | Minimize binary size |
| `ReleaseFull` | `-O3` | Maximum performance |

```scala
nativeConfig := nativeConfig.value
  .withMode(Mode.releaseFull)
  .withLTO(LTO.thin)
```

Sources: [tools/src/main/scala/scala/scalanative/build/Mode.scala]() (referenced in LLVM.scala:444-450)

### Link-Time Optimization (LTO)

LTO performs whole-program optimization during linking:

| LTO Mode | Description | Binary Size | Compile Time |
|----------|-------------|-------------|--------------|
| `None` | No LTO | Largest | Fastest |
| `Thin` | Parallel LTO with lightweight summaries | Medium | Medium |
| `Full` | Full single-threaded LTO | Smallest | Slowest |

LTO is passed to LLVM as `-flto=${lto.name}` during compilation and linking.

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:425-429]()

### Multithreading Configuration

The `multithreading` setting controls system thread support:

- `None` (default "detect"): Initially enables multithreading, but if reachability analysis finds no use of `Thread.start()`, the build re-links with multithreading disabled for better performance
- `Some(true)`: Always enable multithreading
- `Some(false)`: Never enable multithreading (may cause linking errors if code uses threads)

The detection logic is in the build pipeline:

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:204-238](), [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:74-111]()

### Configuration Example

```scala
// In build.sbt
nativeConfig ~= { c =>
  c.withGC(GC.commix)
   .withMode(Mode.releaseFast)
   .withLTO(LTO.thin)
   .withOptimize(true)
   .withCompileOptions(_ ++ Seq("-O2"))
   .withLinkingOptions(_ ++ Seq("-lpthread"))
   .withSourceLevelDebuggingConfig(_.enableAll)
   .withEmbedResources(true)
}
```

Sources: [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:180-320]()

---

## Toolchain Discovery and Integration

The `Discover` object locates LLVM toolchain components and determines platform-specific settings. It runs during `scalaNativeGlobalSettings` initialization.

### Discovery Process

```mermaid
graph TB
    Discover["Discover object"]
    
    Discover --> Clang["discover('clang', 'LLVM_BIN')<br/>Finds clang executable"]
    Discover --> ClangPP["discover('clang++', 'LLVM_BIN')<br/>Finds clang++ executable"]
    Discover --> LLVMConfig["llvmConfigCLI<br/>Finds llvm-config"]
    Discover --> EnvVars["Environment Variables<br/>SCALANATIVE_MODE, GC, LTO"]
    
    Clang --> CheckVersion["checkClangVersion()<br/>Minimum: LLVM 6"]
    ClangPP --> CheckVersion
    
    LLVMConfig --> CompileOpts["compileOptions()<br/>-I paths from llvm-config"]
    LLVMConfig --> LinkOpts["linkingOptions()<br/>-L paths from llvm-config"]
    
    EnvVars --> Mode["mode(): Mode"]
    EnvVars --> GC["GC(): GC"]
    EnvVars --> LTO["LTO(): LTO"]
    
    CompileOpts --> IncludeDirs["/usr/local/include<br/>/opt/local/include<br/>/opt/homebrew/include<br/>SCALANATIVE_INCLUDE_DIRS"]
    LinkOpts --> LibDirs["/usr/local/lib<br/>/opt/local/lib<br/>/opt/homebrew/lib<br/>SCALANATIVE_LIB_DIRS"]
```

Sources: [tools/src/main/scala/scala/scalanative/build/Discover.scala:1-319]()

### Discovery Methods

| Method | Purpose | Environment Variable Override |
|--------|---------|-------------------------------|
| `clang()` | Find clang binary | `LLVM_BIN` (directory) |
| `clangpp()` | Find clang++ binary | `LLVM_BIN` (directory) |
| `compileOptions()` | Determine include paths | `SCALANATIVE_INCLUDE_DIRS` |
| `linkingOptions()` | Determine library paths | `SCALANATIVE_LIB_DIRS` |
| `mode()` | Get compilation mode | `SCALANATIVE_MODE` |
| `GC()` | Get garbage collector | `SCALANATIVE_GC` |
| `LTO()` | Get LTO setting | `SCALANATIVE_LTO` |
| `optimize()` | Get optimization flag | `SCALANATIVE_OPTIMIZE` |

The discovery process uses the system `PATH` and falls back to well-known locations for macOS (Homebrew, MacPorts) and Linux.

Sources: [tools/src/main/scala/scala/scalanative/build/Discover.scala:18-110]()

### LLVM Version Detection

Discover checks that the LLVM version meets the minimum requirement (LLVM 6):

```scala
private def checkClangVersion(pathToClangBinary: Path): Unit = {
  val ClangInfo(majorVersion, version, _) = clangInfo(pathToClangBinary)
  
  if (majorVersion < clangMinVersion) {
    throw new BuildException(
      s"Minimum version of clang is '$clangMinVersion'. " +
      s"Discovered version '$version'. " +
      s"Please refer to ($docSetup)"
    )
  }
}
```

The version is parsed from `clang --version` output which varies between Apple LLVM and standard LLVM distributions.

Sources: [tools/src/main/scala/scala/scalanative/build/Discover.scala:162-176]()

---

## LLVM Compilation and Linking

The `LLVM` object orchestrates native code compilation and linking. It is invoked by the build pipeline after NIR code generation.

### Compilation Flow

```mermaid
graph TB
    IRFiles["LLVM IR Files<br/>.ll files"]
    CFiles["C Source Files<br/>.c files"]
    CppFiles["C++ Source Files<br/>.cpp files"]
    AsmFiles["Assembly Files<br/>.S files"]
    
    NativeLibs["Native Libraries<br/>from dependencies"]
    
    IRFiles --> Compile["LLVM.compile()<br/>per file"]
    CFiles --> Compile
    CppFiles --> Compile
    AsmFiles --> Compile
    NativeLibs --> FindAndCompile["findAndCompileNativeLibraries()"]
    
    Compile --> CompileFile["compileFile()<br/>Config + Analysis → Object"]
    FindAndCompile --> CompileFile
    
    CompileFile --> Clang["clang/clang++<br/>with flags"]
    
    Clang --> Flags["buildTargetCompileOpts +<br/>flto + sanitizer + target +<br/>langOptions + debugFlags +<br/>configFlags"]
    
    Flags --> Objects["Object Files<br/>.o files"]
    
    Objects --> Link["LLVM.link()<br/>Config + Analysis + Objects"]
    Link --> LinkCommand["prepareLinkCommand()<br/>or prepareArchiveCommand()"]
    
    LinkCommand --> Output["Native Binary<br/>executable, .so, .a"]
```

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:38-128](), [tools/src/main/scala/scala/scalanative/build/Build.scala:164-199]()

### Compilation Options

Compilation flags are assembled from multiple sources:

| Flag Category | Description | Example |
|---------------|-------------|---------|
| `buildTargetCompileOpts` | Options for build target type | `-fPIC` for libraries |
| `flto` | LTO flags | `-flto=thin` |
| `sanitizer` | Sanitizer flags | `-fsanitize=address` |
| `target` | Target triple | `-target x86_64-unknown-linux-gnu` |
| `langOptions` | Language-specific options | `-std=c++14` for C++, `-std=c11` for C |
| `debugFlags` | Debug information | `-gdwarf-4` |
| `configFlags` | User compile options | From `nativeConfig.compileOptions` |

**C vs C++ Compilation:**

- C files use `clang` with `-std=c11` (or user-specified)
- C++ files use `clang++` with `-std=c++14` on Windows, `-std=c++11` elsewhere
- Exception handling: `-fexceptions -funwind-tables` when exceptions are enabled

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:67-128](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:455-493]()

### Linking Process

The linking step combines all object files into the final binary:

```mermaid
graph TB
    Objects["Object Files<br/>from compilation"]
    Analysis["ReachabilityAnalysis.Result<br/>analysis.links"]
    Config["Config<br/>buildTarget, LTO, mode"]
    
    Objects --> Link["LLVM.link()"]
    Analysis --> Link
    Config --> Link
    
    Link --> CheckCache["needsLinking()?<br/>timestamp check"]
    CheckCache -->|"up to date"| Skip["Return existing binary"]
    CheckCache -->|"outdated"| Prepare["prepareLinkCommand()<br/>or prepareArchiveCommand()"]
    
    Prepare --> BuildTarget{"buildTarget?"}
    
    BuildTarget -->|"Application<br/>LibraryDynamic"| DynamicLink["prepareLinkCommand()"]
    BuildTarget -->|"LibraryStatic"| Archive["prepareArchiveCommand()"]
    
    DynamicLink --> ConfigFile["Write llvmLinkInfo<br/>config file"]
    ConfigFile --> Linker["clang/clang++<br/>@llvmLinkInfo"]
    
    Archive --> AR["llvm-ar or ar<br/>MRI script"]
    
    Linker --> Binary["Native Binary<br/>executable or .so/.dylib/.dll"]
    AR --> StaticLib["Static Library<br/>.a or .lib"]
    
    Binary --> Copy["copyOutput()<br/>to artifactPath"]
    StaticLib --> Copy
```

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:130-169](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:219-387]()

### Linking Options

Linking flags include:

| Flag Category | Description | Example |
|---------------|-------------|---------|
| `buildTargetLinkOpts` | Build target options | `-shared` for dynamic libraries |
| `flto` | LTO flags | `-flto=thin` |
| `debugFlags` | Debug info preservation | `-gdwarf-4` |
| `platformFlags` | Platform-specific flags | `-fuse-ld=lld` on Windows with LTO |
| `linkNameFlags` | Library name options | `-Wl,-soname,libfoo.so` on Linux |
| `sanitizer` | Sanitizer flags | `-fsanitize=address` |
| `target` | Target triple | `-target x86_64-unknown-linux-gnu` |
| `linkopts` | Library dependencies | `-lpthread -ldl -lgc` |

**Library Linking:**

The linker determines required libraries from:
- `analysis.links`: Libraries referenced in NIR code (via `@link` annotations)
- `config.gc.links`: GC-specific libraries (`"gc"` for most GCs)
- Platform libraries: `pthread`, `dl`, `m` on Unix; `dbghelp` on Windows

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:219-336]()

### Static Library Archiving

For `BuildTarget.LibraryStatic`, object files are archived using `llvm-ar` or `ar`:

1. **MRI Script Mode** (if `llvm-ar` available or Linux `ar`): Uses an MRI script file to create the archive:
   ```
   CREATE lib.a
   ADDMOD obj1.o
   ADDMOD obj2.o
   SAVE
   END
   ```

2. **Direct Mode**: Calls `ar rc lib.a obj1.o obj2.o ...`

Object files are staged with unique names to avoid conflicts.

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:338-387]()

---

## Build Tasks and Commands

The plugin defines several SBT tasks for building native binaries.

### Primary Build Tasks

```mermaid
graph TB
    subgraph "SBT Tasks"
        NativeLink["nativeLink<br/>Build with current mode"]
        ReleaseFast["nativeLinkReleaseFast<br/>Force Mode.releaseFast"]
        ReleaseFull["nativeLinkReleaseFull<br/>Force Mode.releaseFull"]
        Run["run<br/>Build and execute"]
    end
    
    NativeLink --> LinkImpl["nativeLinkImpl()"]
    ReleaseFast --> LinkImpl
    ReleaseFull --> LinkImpl
    Run --> NativeLink
    
    LinkImpl --> BuildConfig["Build.Config<br/>from nativeConfig"]
    LinkImpl --> BuildCached["Build.buildCachedAwait()"]
    
    BuildCached --> Checksum["Check build-checksum"]
    Checksum -->|"unchanged"| Skip["Skip build"]
    Checksum -->|"changed"| Pipeline["Full build pipeline"]
    
    Pipeline --> Link1["ScalaNative.link()"]
    Pipeline --> Optimize["ScalaNative.optimize()"]
    Pipeline --> Codegen["ScalaNative.codegen()"]
    Pipeline --> Compile["LLVM.compile()"]
    Pipeline --> Link2["LLVM.link()"]
    
    Link2 --> Artifact["Native Binary"]
    
    Run --> Execute["ProcessBuilder<br/>inheritIO()"]
```

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:137-299]()

### Task Definitions

**nativeLink**

The primary build task that produces a native binary:

```scala
nativeLink := Def.task {
  val sbtLogger = streams.value.log
  val nativeLogger = sbtLogger.toLogger
  val classpath = fullClasspath.value.map(_.data.toPath)
  val userConfig = nativeConfig.value
  
  nativeLinkImpl(
    nativeConfig = userConfig,
    classpath = classpath,
    sourcesClassPath = resolveSourcesClassPath(...),
    sbtLogger = sbtLogger,
    nativeLogger = nativeLogger,
    mainClass = selectMainClass.value,
    baseDir = crossTarget.value.toPath(),
    testConfig = testConfig,
    moduleName = moduleName.value
  )
}.tag(NativeTags.Link).value
```

The task is tagged with `NativeTags.Link` to allow concurrency control via SBT's `concurrentRestrictions`:

```scala
Global / concurrentRestrictions += Tags.limit(NativeTags.Link, 2)
```

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:239-265]()

**nativeLinkReleaseFast** and **nativeLinkReleaseFull**

These tasks override the mode setting:

```scala
nativeLinkReleaseFast := Def.task {
  nativeLinkImpl(
    nativeConfig = userConfig.withMode(Mode.releaseFast),
    // ... other params
  )
}.tag(NativeTags.Link).value

nativeLinkReleaseFull := Def.task {
  nativeLinkImpl(
    nativeConfig = userConfig.withMode(Mode.releaseFull),
    // ... other params
  )
}.tag(NativeTags.Link).value
```

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:185-238]()

**run**

The `run` task builds the binary and executes it:

```scala
run := {
  val env = (run / envVars).value.toSeq
  val logger = streams.value.log
  val binary = nativeLink.value.getAbsolutePath
  val args = binary +: spaceDelimited("<arg>").parsed
  
  logger.running(args)
  
  val exitCode = {
    val proc = new ProcessBuilder(args: _*).inheritIO()
    env.foreach((proc.environment.put _).tupled)
    proc.start().waitFor()
  }
  
  val message = 
    if (exitCode == 0) None
    else Some("Nonzero exit code: " + exitCode)
  
  message.foreach(sys.error)
}
```

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:274-293]()

### Build Implementation

The `nativeLinkImpl` method bridges SBT and the native toolchain:

```scala
private def nativeLinkImpl(
  nativeConfig: NativeConfig,
  sbtLogger: sbt.Logger,
  baseDir: Path,
  moduleName: String,
  mainClass: Option[String],
  testConfig: Boolean,
  classpath: Seq[Path],
  sourcesClassPath: Seq[Path],
  nativeLogger: build.Logger
): File = {
  val config = build.Config.empty
    .withLogger(nativeLogger)
    .withClassPath(classpath)
    .withSourcesClassPath(sourcesClassPath)
    .withBaseDir(baseDir)
    .withModuleName(moduleName)
    .withMainClass(mainClass)
    .withTestConfig(testConfig)
    .withCompilerConfig(nativeConfig)
  
  interceptBuildException {
    SharedScope { implicit sharedScope: Scope =>
      Build.buildCachedAwait(config).toFile()
    }
  }
}
```

**Key Points:**

1. Converts SBT settings to `build.Config`
2. Uses `SharedScope` to manage native resources across concurrent builds
3. Calls `Build.buildCachedAwait()` which skips rebuild if nothing changed
4. Wraps exceptions in `MessageOnlyException` for clean SBT error output

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:137-167]()

### Test Configuration

In the `Test` configuration, the plugin sets up test framework integration:

```scala
mainClass := Some("scala.scalanative.testinterface.TestMain")

nativeConfig ~= { _.withBuildTarget(build.BuildTarget.application) }

loadedTestFrameworks := {
  val frameworks = testFrameworks.value
  val frameworkNames = frameworks.map(_.implClassNames.toList).toList
  
  val testBinary = nativeLink.value
  val envVars = (test / Keys.envVars).value
  
  val config = TestAdapter.Config()
    .withBinaryFile(testBinary)
    .withEnvVars(envVars)
    .withLogger(logger)
  
  val adapter = newTestAdapter(config)
  val frameworkAdapters = adapter.loadFrameworks(frameworkNames)
  
  frameworks.zip(frameworkAdapters)
    .collect { case (tf, Some(adapter)) => (tf, adapter) }
    .toMap
}
```

The `TestAdapter` launches the test binary and communicates with it via the test interface protocol.

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:305-352]()

---

## Configuration Examples

### Basic Configuration

Minimal setup in `build.sbt`:

```scala
enablePlugins(ScalaNativePlugin)

// Use default settings (Debug mode, Immix GC, no LTO)
```

### Production Configuration

Optimized for performance:

```scala
nativeConfig := nativeConfig.value
  .withMode(Mode.releaseFull)
  .withLTO(LTO.thin)
  .withGC(GC.commix)
  .withOptimize(true)
```

### Size-Optimized Configuration

Minimize binary size:

```scala
nativeConfig := nativeConfig.value
  .withMode(Mode.releaseSize)
  .withLTO(LTO.full)
  .withGC(GC.none)  // No GC overhead
  .withOptimize(false)  // Skip optimizer
```

### Development Configuration

Fast builds with debugging:

```scala
nativeConfig := nativeConfig.value
  .withMode(Mode.debug)
  .withLTO(LTO.none)
  .withCheck(true)
  .withDump(true)
  .withSourceLevelDebuggingConfig(_.enableAll)
```

### Cross-Platform Configuration

Handle platform differences:

```scala
import scala.scalanative.build._

nativeConfig := {
  val base = nativeConfig.value
  if (scala.util.Properties.isWin)
    base.withLinkingOptions(_ ++ Seq("-lws2_32"))
  else if (scala.util.Properties.isMac)
    base.withCompileOptions(_ ++ Seq("-I/opt/homebrew/include"))
  else
    base.withCompileOptions(_ ++ Seq("-I/usr/local/include"))
}
```

### Library Configuration

Build a shared library:

```scala
nativeConfig := nativeConfig.value
  .withBuildTarget(BuildTarget.libraryDynamic)
  .withBaseName("mylib")
  .withMode(Mode.releaseFast)

// Produces libmylib.so on Linux, libmylib.dylib on macOS, mylib.dll on Windows
```

Sources: [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:180-320](), [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:109-167]()

---

# Page: CI/CD and Testing Matrix

# CI/CD and Testing Matrix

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
- [javalib/src/main/scala/java/util/zip/Checksum.scala](javalib/src/main/scala/java/util/zip/Checksum.scala)
- [javalib/src/main/scala/java/util/zip/DataFormatException.scala](javalib/src/main/scala/java/util/zip/DataFormatException.scala)
- [javalib/src/main/scala/java/util/zip/ZipException.scala](javalib/src/main/scala/java/util/zip/ZipException.scala)
- [project/Build.scala](project/Build.scala)
- [project/Commands.scala](project/Commands.scala)
- [project/MultiScalaProject.scala](project/MultiScalaProject.scala)
- [project/ScalaVersions.scala](project/ScalaVersions.scala)
- [project/Settings.scala](project/Settings.scala)
- [project/build.properties](project/build.properties)
- [unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala](unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala)

</details>



This page documents the GitHub Actions CI/CD workflows, test matrix strategy, and publishing pipeline for Scala Native. It covers how tests are organized across multiple dimensions (platforms, Scala versions, LLVM versions, build configurations) and how artifacts are published.

For information about the sbt build configuration and project structure, see [Project Structure and Version Management](#2.1). For details on native configuration options, see [SBT Plugin and Native Configuration](#2.2).

## Workflow Overview

Scala Native uses GitHub Actions for continuous integration, testing, and deployment. The CI system is organized into several workflows that run on different triggers:

```mermaid
graph TB
    subgraph "Triggers"
        PR[Pull Request]
        Schedule[Daily Schedule<br/>2 AM UTC]
        Push[Push to Tag<br/>v0.5.*]
        Manual[Workflow Dispatch]
    end
    
    subgraph "CI Workflows"
        Lint[check-lint.yml<br/>Code Formatting]
        Docs[build-docs.yml<br/>Documentation Build]
        Linux[run-tests-linux.yml<br/>Linux Tests]
        Windows[run-tests-windows.yml<br/>Windows Tests]
        MacOS[run-tests-macos.yml<br/>macOS Tests]
        MultiArch[run-tests-linux-multiarch.yml<br/>ARM64/x86 Tests]
        JDKComp[run-jdk-compliance-tests.yml<br/>JDK 9-25 Tests]
    end
    
    subgraph "Publishing"
        Publish[publish.yml<br/>Maven Central]
        ScalaRelease[publishForScalaRelease.yml<br/>RC Versions]
    end
    
    PR --> Lint
    PR --> Docs
    PR --> Linux
    PR --> Windows
    PR --> MacOS
    PR --> MultiArch
    PR --> JDKComp
    
    Schedule --> Linux
    Schedule --> Windows
    Schedule --> MacOS
    Schedule --> MultiArch
    Schedule --> Publish
    
    Push --> Publish
    Manual --> Publish
    Manual --> ScalaRelease
```

**Sources:** [.github/workflows/run-tests-linux.yml:1-274](), [.github/workflows/run-tests-windows.yml:1-177](), [.github/workflows/run-tests-macos.yml:1-178](), [.github/workflows/run-tests-linux-multiarch.yml:1-119](), [.github/workflows/run-jdk-compliance-tests.yml:1-76](), [.github/workflows/publish.yml:1-152](), [.github/workflows/publishForScalaRelease.yml:1-78](), [.github/workflows/check-lint.yml:1-12](), [.github/workflows/build-docs.yml:1-19]()

## Test Matrix Dimensions

Scala Native tests are executed across multiple dimensions to ensure comprehensive platform coverage:

### Test Matrix Configuration

| Dimension | Values | Notes |
|-----------|--------|-------|
| **Operating System** | `ubuntu-22.04`, `windows-2022`, `macos-15` | Primary platforms |
| **Scala Version** | `2.12`, `2.13`, `3`, `3-next` | Binary versions |
| **LLVM Version** | `14`, `15`, `16`, `17`, `18`, `19`, `20`, `latest` | Tested on schedule |
| **Build Mode** | `debug`, `release-fast`, `release-size`, `release-full` | Optimization levels |
| **LTO** | `none`, `thin`, `full` | Link-time optimization |
| **Garbage Collector** | `boehm`, `immix`, `commix`, `none` | Memory management |
| **Architecture** | `x86_64`, `ARM64`, `x86` (32-bit) | Multi-arch on Linux |

**Extended Test Matrix:** The full test matrix is primarily run on scheduled nightly builds. Pull requests can trigger extended tests by including `[test-extended]` in the PR body. Tests are skipped if the PR body contains `[skip ci]`.

**Sources:** [.github/workflows/run-tests-linux.yml:94-147](), [.github/workflows/run-tests-windows.yml:94-149](), [.github/workflows/run-tests-macos.yml:50-127](), [.github/workflows/run-tests-linux-multiarch.yml:16-26](), [.github/workflows/run-tests-linux.yml:204-227]()

### Test Job Structure

The following diagram shows how test jobs are organized and their dependencies:

```mermaid
graph TB
    subgraph "Initial Compilation"
        TestsTools["tests-tools<br/>Compile & Test Tools<br/>Matrix: Scala 2.12, 2.13, 3"]
    end
    
    subgraph "Standard Runtime Tests"
        TestRuntime["test-runtime<br/>Run Standard Test Suite<br/>Matrix: Scala 3, 2.13, 2.12, 3-next"]
        TestScripted["test-scripted<br/>Sbt Plugin Tests<br/>Matrix: Scala 3"]
        TestCrossCompile["test-scala-cross-build<br/>Cross-compilation Test<br/>Matrix: All Scala versions"]
    end
    
    subgraph "Extended Tests<br/>(Schedule or [test-extended])"
        TestRuntimeExt["test-runtime-ext<br/>Configuration Matrix<br/>Mode × LTO × GC"]
        TestRuntimeNoOpt["test-runtime-no-opt<br/>Optimization Disabled"]
        TestLLVM["test-llvm-versions<br/>LLVM 14-20"]
        TestMultiArch["test-multiarch<br/>ARM64, x86 (32-bit)"]
    end
    
    subgraph "Partest"
        TestPartest["test-scala-partests<br/>Scala Compiler Tests<br/>(Schedule or [test-partest])"]
    end
    
    TestsTools --> TestRuntime
    TestsTools --> TestRuntimeExt
    TestsTools --> TestScripted
    TestRuntime --> TestRuntimeExt
```

**Sources:** [.github/workflows/run-tests-linux.yml:17-93](), [.github/workflows/run-tests-linux.yml:94-147](), [.github/workflows/run-tests-linux.yml:151-177](), [.github/workflows/run-tests-linux.yml:180-203](), [.github/workflows/run-tests-linux.yml:204-227](), [.github/workflows/run-tests-linux.yml:228-273]()

## Custom Test Commands

The `Commands.scala` file defines high-level test commands that orchestrate complex test sequences:

### Command Definitions

```mermaid
graph LR
    subgraph "Test Commands (Commands.scala)"
        TestAll["test-all"]
        TestTools["test-tools"]
        TestRuntime["test-runtime"]
        TestGC["test-gc"]
        TestMima["test-mima"]
        TestScripted["test-scripted"]
    end
    
    subgraph "Executed Projects"
        NscPlugin["nscPlugin"]
        NIRJVM["nirJVM"]
        ToolsJVM["toolsJVM"]
        Tests["tests"]
        TestsExt["testsExt"]
        Sandbox["sandbox"]
        JUnitTests["junitTestOutputs"]
        Partest["scalaPartestJunitTests"]
    end
    
    TestAll --> TestTools
    TestAll --> TestMima
    TestAll --> TestRuntime
    TestAll --> TestScripted
    
    TestTools --> NscPlugin
    TestTools --> NIRJVM
    TestTools --> ToolsJVM
    TestTools --> TestMima
    
    TestRuntime --> Sandbox
    TestRuntime --> Tests
    TestRuntime --> TestsExt
    TestRuntime --> JUnitTests
    TestRuntime --> Partest
    
    TestGC --> Sandbox
    TestGC --> JUnitTests
```

**Sources:** [project/Commands.scala:11-231]()

### test-all Command

Executes the complete test suite in sequence:

1. **test-tools** - Compiles and tests the toolchain
2. **test-mima** - Validates binary compatibility
3. **test-runtime** - Runs the full runtime test suite
4. **test-scripted** - Tests the sbt plugin with scripted tests

**Sources:** [project/Commands.scala:23-28]()

### test-gc Command

Tests all garbage collector implementations by running a minimal test set (`sandbox/run`, `testInterface/test`, `junitTestOutputsNative/test`) with each GC:

- `GC.none` - No garbage collector
- `GC.immix` - Immix GC (default)
- `GC.commix` - Commix GC (concurrent)
- `GC.boehm` - Boehm-Demers-Weiser conservative GC

The command dynamically sets `nativeConfig` for each GC variant.

**Sources:** [project/Commands.scala:31-49]()

### test-runtime Command

Executes the main test suite:

1. `sandbox/run` - Quick smoke test
2. `testsJVM/test` - JVM reference tests
3. `tests/test` - Native unit tests
4. `testsExtJVM/test` - Extended JVM tests
5. `testsExt/test` - Extended native tests
6. `junitTestOutputsJVM/test` - JUnit integration tests (JVM)
7. `junitTestOutputsNative/test` - JUnit integration tests (Native)
8. `scalaPartestJunitTests/test` - Partest JUnit tests

**Sources:** [project/Commands.scala:51-71]()

### test-tools Command

Tests the compilation toolchain:

- `nscPlugin/test` - Compiler plugin tests
- `nirJVM/test` - NIR serialization/deserialization tests
- `toolsJVM/test` - Linker and code generation tests
- `testRunner/test` - Test runner infrastructure
- `testInterface/test` - Test framework interface
- `nir/test` - Native NIR tests
- `tools/test` - Native tools tests
- `test-mima <version>` - Binary compatibility checks

**Sources:** [project/Commands.scala:73-92]()

## Platform-Specific Workflows

### Linux Workflow (run-tests-linux.yml)

The primary testing platform with the most comprehensive coverage:

**Job: tests-tools**
- Matrix: Scala 2.12, 2.13, 3
- Executes: `test-tools` command
- Environment: `ENABLE_EXPERIMENTAL_COMPILER=true`
- Uses: `.github/actions/linux-setup-env`

**Job: test-runtime**
- Matrix: Scala 3, 2.13, 2.12, 3-next
- Executes: `test-gc` + `test-runtime` commands
- Timeout: 30 minutes (GC), 45 minutes (runtime)
- Environment: `SCALANATIVE_TEST_PREFETCH_DEBUG_INFO=1`

**Job: test-runtime-ext**
- Matrix dimensions:
  - Scala: 2.13, 3
  - Build mode: debug, release-fast, release-size
  - LTO: none, thin
  - GC: boehm, immix, commix
- Excludes combinations covered by basic tests
- Timeout: 45 minutes per configuration

**Job: test-llvm-versions**
- Matrix: LLVM 14, 15, 16, 17, 18, 19
- Tests compatibility across LLVM versions
- Sets `LLVM_BIN` environment variable

**Job: test-scala-partests**
- Scala 2.13 only (no Scala 3 partests)
- Runs Scala compiler conformance tests
- Uses `scala-cli` to validate denylist files
- Timeout: 300 minutes for full partest suite

**Sources:** [.github/workflows/run-tests-linux.yml:1-274](), [.github/actions/linux-setup-env/action.yml:1-51]()

### Windows Workflow (run-tests-windows.yml)

Windows-specific testing with vcpkg dependencies:

**Environment Setup:**
- Pagefile configuration: 4GB-12GB (required for None GC)
- LLVM installation via Chocolatey (versions 19.1.7, 20.1.4)
- vcpkg libraries: `bdwgc`, `zlib` (x64-windows-static)
- Environment variables: `SCALANATIVE_INCLUDE_DIRS`, `SCALANATIVE_LIB_DIRS`

**Job: test-runtime**
- Matrix: Scala 2.12, 2.13, 3
- Separate handling for None GC (minimal tests due to memory constraints)
- Standard tests: `test-runtime` command
- Reduced partest execution (3 tests only)

**Job: run-scripted-tests**
- Tests sbt plugin on Windows
- Scala 3 only

**Job: test-llvm-versions**
- LLVM 19.1.7, 20.1.4 (minimal LLVM 10 for Windows SDK)

**Special Considerations:**
- Git autocrlf must be disabled for scalalib patches
- None GC tests run subset only: `sandbox/run`, `testsExt/test`, limited partest

**Sources:** [.github/workflows/run-tests-windows.yml:1-177](), [.github/actions/windows-setup-env/action.yml:1-109]()

### macOS Workflow (run-tests-macos.yml)

macOS testing on Apple Silicon (macos-15):

**Environment Setup:**
- Homebrew LLVM installation
- Boehm GC via homebrew: `brew install bdw-gc`
- Custom linker configuration: `-fuse-ld=lld` (GitHub Actions requires lld)

**Job: test-runtime**
- Matrix: Scala 3, 2.13, 2.12
- Includes partest infrastructure tests (Scala 2.x only)
- Timeout: 45 minutes

**Job: test-runtime-ext**
- Extended matrix similar to Linux
- Custom `nativeConfig` with linking options
- Uses LLVM 19 for extended tests

**Job: test-llvm-versions**
- LLVM 14-20, latest (21)
- LLVM_BIN set via `brew --prefix llvm@<version>/bin`

**Sources:** [.github/workflows/run-tests-macos.yml:1-178](), [.github/actions/macos-setup-env/action.yml:1-50]()

### Multi-Architecture Linux (run-tests-linux-multiarch.yml)

Cross-compilation testing for ARM64 and x86 (32-bit):

**Docker-Based Testing:**
- Uses custom Docker images: `scala-native-testing:linux-arm64`, `scala-native-testing:linux-x86`
- Images defined in `ci-docker/Dockerfile` and `ci-docker/env/<arch>`
- Execution via `ci-docker/run-test-gha.sh`

**Native Configuration:**
- Sets `nativeConfig` with cross-compilation settings:
  - `targetTriple`: from `CROSS_TRIPLE` environment variable
  - `compileOptions`: `--sysroot`, `--gcc-toolchain`
  - `linkingOptions`: includes `-latomic`

**Test Matrix:**
- Architectures: linux-arm64, linux-x86
- Scala: 2.13 only (increased coverage while keeping job count low)

**Test Execution:**
1. `test-gc` - Validates GC compilation for architecture
2. `test-runtime` - Runs tests (testsExt temporarily excluded for x86 due to `__mulodi4` symbol issue)

**Docker Cache:**
- Path: `/tmp/docker-registry`
- Key includes architecture and Dockerfile hash

**Sources:** [.github/workflows/run-tests-linux-multiarch.yml:1-119]()

## JDK Compliance Testing

The `run-jdk-compliance-tests.yml` workflow validates Scala Native against newer JDK versions:

**Testing Strategy:**
- Default CI uses JDK 17
- Compliance tests run against JDK 25
- Executed on Unix (ubuntu-22.04, macos-15) and Windows

**Test Configuration:**
- Build mode: `release-fast`
- Timeout: 45 minutes
- Environment: `SCALANATIVE_TEST_PREFETCH_DEBUG_INFO=1`

**Purpose:**
Ensures forward compatibility as new Java versions are released. Tests features like `Process.onExit()`, `String.repeat()`, and other JDK-specific APIs.

**Sources:** [.github/workflows/run-jdk-compliance-tests.yml:1-76]()

## Publishing Pipeline

### Nightly and Release Publishing

The `publish.yml` workflow handles artifact publication to Maven Central:

```mermaid
graph TB
    subgraph "Triggers"
        Schedule["Nightly Schedule<br/>(00:00 UTC)"]
        TagPush["Tag Push<br/>(v0.5.*)"]
        Manual["Manual Dispatch"]
    end
    
    subgraph "Pre-Publish"
        LoadTag["load_tag<br/>Check for Changes"]
        CheckCompiles["check-compiles<br/>Compile All Modules"]
    end
    
    subgraph "Publish Jobs"
        Publish212["publish<br/>Scala 2.12<br/>JDK 8"]
        Publish213["publish<br/>Scala 2.13<br/>JDK 8"]
        Publish3["publish<br/>Scala 3<br/>JDK 17"]
    end
    
    subgraph "Post-Publish"
        SaveTag["save_tag<br/>Tag as last-published"]
        BuildDocs["build_docs<br/>Trigger RTD Build"]
        Dispatch["dispatch<br/>Notify Dependents"]
    end
    
    Schedule --> LoadTag
    TagPush --> LoadTag
    Manual --> LoadTag
    
    LoadTag -->|"skip=false"| CheckCompiles
    CheckCompiles --> Publish212
    CheckCompiles --> Publish213
    CheckCompiles --> Publish3
    
    Publish212 --> SaveTag
    Publish213 --> SaveTag
    Publish3 --> SaveTag
    
    SaveTag --> BuildDocs
    SaveTag --> Dispatch
```

**Sources:** [.github/workflows/publish.yml:1-152]()

### Publishing Process

**1. Change Detection (load_tag job)**
- Fetches `last-published` tag
- Compares with current SHA
- Skips publishing if no changes (for scheduled runs)

**2. Compilation Check (check-compiles job)**
- Compiles all modules with Scala 2.12.20, 2.13.16, 3.1.3
- Memory: `-J-Xmx7G`
- Uses verbose output: `sbt "-v"`

**3. Publishing (publish job)**
- Matrix strategy by Scala binary version
- JDK version varies by Scala version:
  - Scala 2.12, 2.13: JDK 8 (binary compatibility)
  - Scala 3: JDK 17 (required by Scala 3.8+)
- Sets up PGP signing from `PGP_SECRET` environment variable
- Executes: `publish-release-for-version <version>` command
- Credentials: `SONATYPE_USER`, `SONATYPE_PASSWORD`

**4. Tag Saving (save_tag job)**
- Updates `last-published` tag to current SHA
- Skipped for manual dispatches not on main branch

**5. Post-Publishing**
- Triggers Read the Docs build via API
- Dispatches to dependent projects (e.g., scala-native-cli)

**Sources:** [.github/workflows/publish.yml:14-152](), [project/Commands.scala:190-229]()

### Publish-Release-For-Version Command

The `publish-release-for-version` command orchestrates cross-version publishing:

**Implementation:**

1. Determines full version and cross versions based on binary version:
   - `2.12` → `scala212` + `crossScala212`
   - `2.13` → `scala213PublishVersion` + `crossScala213`
   - `3` → `scala3PublishVersion` + `crossScala3`

2. Publishes base version: `++<scalaVersion>; publishSigned`

3. Publishes cross versions for compiler plugins:
   - Only `scalalib`, `scala3lib`, and compiler plugins are cross-published
   - Command: `++ <crossVersion>; all <project>/publishSigned ...`

4. For release versions (non-SNAPSHOT): executes `sonaUpload`

**Sources:** [project/Commands.scala:190-229]()

### Publishing for Scala RC Versions

The `publishForScalaRelease.yml` workflow handles publishing for Scala release candidates:

**Trigger:** Manual dispatch with inputs:
- `scala-version`: Target Scala version (e.g., "3.8.0-RC4")
- `scala-native-version`: Scala Native tag to use

**Process:**
1. Checks out specified Scala Native tag
2. Sets `EXTRA_CROSS_SCALA_VERSION` environment variable
3. Publishes compiler plugins and scalalib for RC version
4. Runs `test-runtime` to validate the release

**Version-Specific Handling:**
- Scala Native 0.4.x: Manual cross version setup
- Scala Native 0.5.x: Uses `EXTRA_CROSS_SCALA_VERSION` from `ScalaVersions.scala`

**Sources:** [.github/workflows/publishForScalaRelease.yml:1-78](), [project/ScalaVersions.scala:71-81]()

## Environment Setup Actions

### Linux Setup (.github/actions/linux-setup-env)

**Inputs:**
- `scala-version`: Required
- `java-version`: Default 17
- `llvm-version`: Optional, explicit LLVM version

**Setup Steps:**
1. Coursier cache and setup (JVM, sbt)
2. Calculate project version for environment variable `project-version`
   - Scala 2.x: `2_12` or `2_13`
   - Scala 3-next: `3_next`
   - Scala 3: `3`
3. Install dependencies: `libgc-dev` (Boehm GC)
4. Optional: Install specific LLVM version via `llvm.sh` script

**Sources:** [.github/actions/linux-setup-env/action.yml:1-51]()

### Windows Setup (.github/actions/windows-setup-env)

**Inputs:**
- `scala-version`: Required
- `java-version`: Default 17
- `llvm-version`: Default "20.1.4"

**Outputs:**
- `vcpkg-dir`: Path to installed libraries

**Setup Steps:**
1. Coursier setup
2. Configure pagefile (4GB-12GB minimum/maximum)
3. Resolve environment variables (ProgramFiles, LocalAppData, UserProfile, VcpkgLibs)
4. Calculate `project-version` environment variable
5. Cache LLVM installation
6. Install LLVM via Chocolatey with retry logic (3 attempts, 5 second delay)
7. Add LLVM to PATH
8. Install libraries via vcpkg: `bdwgc`, `zlib` (x64-windows-static triplet)

**Sources:** [.github/actions/windows-setup-env/action.yml:1-109]()

### macOS Setup (.github/actions/macos-setup-env)

**Inputs:**
- `scala-version`: Required
- `java-version`: Default 17
- `llvm-version`: Optional
- `gc`: Optional, installs dependencies if "boehm"

**Setup Steps:**
1. Coursier setup
2. Calculate `project-version` environment variable
3. Optional: Install Boehm GC via homebrew if `gc=boehm`
4. Optional: Install LLVM toolchain
   - Install `lld` linker
   - Install specific or latest LLVM version

**Sources:** [.github/actions/macos-setup-env/action.yml:1-50]()

## Code Quality Workflows

### Lint Checking (check-lint.yml)

**Trigger:** Pull requests

**Execution:** `./scripts/check-lint.sh`

**Environment:** `CLANG_FORMAT_PATH=/usr/bin/clang-format-14`

**Validation:**
- Scala code formatting (scalafmt)
- C/C++ code formatting (clang-format)

**Sources:** [.github/workflows/check-lint.yml:1-12]()

### Documentation Build (build-docs.yml)

**Trigger:** Pull requests

**Steps:**
1. Checkout with full history (`fetch-depth: 0`) for last-updated dates
2. Setup Python 3.11
3. Install dependencies from `docs/requirements.txt`
4. Build documentation with Sphinx
   - Working directory: `docs/`
   - Strict mode: `SPHINXOPTS="-W"` (warnings as errors)
   - Output: HTML documentation

**Sources:** [.github/workflows/build-docs.yml:1-19]()

## Scala Version Configuration

The `ScalaVersions.scala` file is the single source of truth for all Scala versions:

### Version Definitions

```scala
val crossScala212 = crossScalaVersions("2.12", 14 to 21)
val crossScala213 = crossScalaVersions("2.13", 8 to 18)
val crossScala3 = List(
  extraCrossScalaVersion("3."),
  scala3RCVersions,
  crossScalaVersions("3.1", 2 to 3),
  crossScalaVersions("3.2", 0 to 2),
  crossScalaVersions("3.3", 0 to 7), // LTS
  // ... up to 3.7.4
)
```

**Key Versions:**
- `scala212`: Highest 2.12 patch (2.12.21)
- `scala213`: Highest 2.13 patch (2.13.18)
- `scala3`: Highest 3.x patch (3.7.4)
- `scala3Nightly`: "3.8.1-RC1-bin-20251229-e73ff2c-NIGHTLY"
- `scala3PublishVersion`: "3.1.3" (minimum Scala 3 for artifacts)
- `scala213PublishVersion`: First 2.13 version (2.13.8)

**RC Versions:**
- `scala3RCVersions`: List of upcoming releases ("3.8.0-RC4")
- Tested in nightly CI to check compiler plugin compatibility

**Extra Cross Versions:**
- `EXTRA_CROSS_SCALA_VERSION` environment variable allows testing arbitrary versions
- Used in `publishForScalaRelease.yml` workflow

**Binary Compatibility:**
CI runs with highest patch versions. Lower patch versions may not build from scratch due to binary compatibility assumptions.

**Sources:** [project/ScalaVersions.scala:1-83]()

## Test Organization in Build

The build system organizes tests into multiple categories:

### Multi-Scala Projects

**Published Projects (with tests):**
- `nscPlugin`, `junitPlugin` - Compiler plugins
- `nir`, `nirJVM` - NIR serialization
- `util`, `utilJVM` - Utilities
- `tools`, `toolsJVM` - Toolchain
- `nativelib`, `clib`, `posixlib`, `windowslib` - Platform libraries
- `auxlib`, `javalib`, `scalalib`, `scala3lib` - Standard libraries
- `testInterface`, `testInterfaceSbtDefs`, `testRunner` - Test infrastructure
- `junitRuntime` - JUnit support

**Test-Only Projects:**
- `javalibExtDummies` - Extended javalib stubs
- `testingCompiler`, `testingCompilerInterface` - Test compiler infrastructure
- `junitAsyncNative`, `junitAsyncJVM` - JUnit async support
- `junitTestOutputsJVM`, `junitTestOutputsNative` - JUnit test outputs
- `tests`, `testsJVM` - Main test suites
- `testsExt`, `testsExtJVM` - Extended test suites
- `sandbox` - Smoke test project
- `scalaPartest`, `scalaPartestRuntime`, `scalaPartestTests`, `scalaPartestJunitTests` - Partest integration
- `toolsBenchmarks` - Benchmarking

**No Cross-Build Projects:**
- `sbtScalaNative` - sbt plugin (Scala 2.12 only)
- `javalibintf` - Java interface (Java only)

**Sources:** [project/Build.scala:31-61]()

### Test Settings and Execution

**Common Test Settings:**
- Environment variables: `USER`, `HOME`, `SCALA_NATIVE_ENV_*`, `SCALA_NATIVE_USER_DIR`
- JVM options: `-Dfile.encoding=UTF-8` (for Windows)
- JUnit arguments: `-a` (show output), `-s` (verbose)
- Timeout configuration per job type

**Shared Test Sources:**
- Base directory: `unit-tests/shared/src/test/`
- Version-specific directories: `scala`, `scala-2.12+`, `scala-2.13+`, `scala-3.2`
- JDK-specific directories: `require-jdk<N>`, `require-scala<V>-jdk<N>`
- Denylist system for JVM-incompatible tests

**Test Interface:**
- Custom test framework implementation
- SBT integration via `testInterface` and `testInterfaceSbtDefs` projects
- Native test execution via `testRunner`

**Sources:** [project/Settings.scala:355-577](), [project/Build.scala:649-697]()

---

# Page: Compiler Pipeline

# Compiler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sbt](build.sbt)
- [junit-runtime/src/main/scala/org/junit/internal/InexactComparisonCriteria.scala](junit-runtime/src/main/scala/org/junit/internal/InexactComparisonCriteria.scala)
- [nir/src/main/scala/scala/scalanative/nir/Attrs.scala](nir/src/main/scala/scala/scalanative/nir/Attrs.scala)
- [nir/src/main/scala/scala/scalanative/nir/Ops.scala](nir/src/main/scala/scala/scalanative/nir/Ops.scala)
- [nir/src/main/scala/scala/scalanative/nir/Show.scala](nir/src/main/scala/scala/scalanative/nir/Show.scala)
- [nir/src/main/scala/scala/scalanative/nir/Transform.scala](nir/src/main/scala/scala/scalanative/nir/Transform.scala)
- [nir/src/main/scala/scala/scalanative/nir/Types.scala](nir/src/main/scala/scala/scalanative/nir/Types.scala)
- [nir/src/main/scala/scala/scalanative/nir/Vals.scala](nir/src/main/scala/scala/scalanative/nir/Vals.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala](nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirDefinitions.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirDefinitions.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExports.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExports.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenName.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenName.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenPhase.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenPhase.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenStat.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenStat.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenType.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenType.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativeOptions.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativeOptions.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativePlugin.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativePlugin.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNIR.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNIR.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNativeExports.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNativeExports.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenReflectiveInstantisation.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenReflectiveInstantisation.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirCodeGen.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirCodeGen.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirDefinitions.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirDefinitions.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenName.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenName.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenUtil.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenUtil.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirPositions.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirPositions.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/ScalaNativePlugin.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/ScalaNativePlugin.scala)
- [project/Deps.scala](project/Deps.scala)
- [project/MyScalaNativePlugin.scala](project/MyScalaNativePlugin.scala)
- [project/build.sbt](project/build.sbt)
- [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala](sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala)
- [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala](sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala)
- [scala-partest/src/main/scala/scala/tools/partest/scalanative/PartestTask.scala](scala-partest/src/main/scala/scala/tools/partest/scalanative/PartestTask.scala)
- [tools/src/main/scala/scala/scalanative/build/Build.scala](tools/src/main/scala/scala/scalanative/build/Build.scala)
- [tools/src/main/scala/scala/scalanative/build/Config.scala](tools/src/main/scala/scala/scalanative/build/Config.scala)
- [tools/src/main/scala/scala/scalanative/build/Discover.scala](tools/src/main/scala/scala/scalanative/build/Discover.scala)
- [tools/src/main/scala/scala/scalanative/build/LLVM.scala](tools/src/main/scala/scala/scalanative/build/LLVM.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala](tools/src/main/scala/scala/scalanative/build/NativeConfig.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeLib.scala](tools/src/main/scala/scala/scalanative/build/NativeLib.scala)
- [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala](tools/src/main/scala/scala/scalanative/build/ScalaNative.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Generate.scala](tools/src/main/scala/scala/scalanative/codegen/Generate.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Lower.scala](tools/src/main/scala/scala/scalanative/codegen/Lower.scala)
- [tools/src/main/scala/scala/scalanative/linker/Infos.scala](tools/src/main/scala/scala/scalanative/linker/Infos.scala)
- [tools/src/main/scala/scala/scalanative/linker/Reach.scala](tools/src/main/scala/scala/scalanative/linker/Reach.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/IssuesTest.scala](unit-tests/native/src/test/scala/scala/scalanative/IssuesTest.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/reflect/ReflectiveInstantiationTest.scala](unit-tests/native/src/test/scala/scala/scalanative/reflect/ReflectiveInstantiationTest.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/unsafe/StackallocTest.scala](unit-tests/native/src/test/scala/scala/scalanative/unsafe/StackallocTest.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/unsafe/ZoneTest.scala](unit-tests/native/src/test/scala/scala/scalanative/unsafe/ZoneTest.scala)

</details>



## Purpose and Scope

This document provides an overview of the complete Scala Native compilation pipeline, from Scala source code to native executables. It describes the major transformation phases, intermediate representations, and how the components interact to produce native binaries.

For detailed information about specific phases:
- NIR generation from Scala AST: see [3.1](#3.1)
- The NIR type system and serialization: see [3.2](#3.2)
- Reachability analysis and dead code elimination: see [3.3](#3.3)
- Runtime integration and lowering: see [3.4](#3.4)
- LLVM IR generation and native compilation: see [3.5](#3.5)
- Optimization passes: see [3.6](#3.6)

For build system configuration and orchestration: see [2](#2)

## Pipeline Overview

The Scala Native compilation pipeline consists of three major phases:

1. **Frontend (Scala → NIR)**: The `nscplugin` compiler plugin intercepts Scala compilation and generates Native Intermediate Representation (`.nir` files)
2. **Backend (NIR → LLVM IR)**: The `tools` module performs linking, optimization, lowering, and generates LLVM IR
3. **Native Compilation (LLVM IR → Binary)**: The LLVM toolchain compiles IR and native C/C++ sources to object files and links them into the final binary

The pipeline is designed to support incremental compilation through cached `.nir` files and reusable LLVM IR generation.

Sources: [build.sbt:1-48](), [tools/src/main/scala/scala/scalanative/build/Build.scala:1-357](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:1-227]()

## Complete Pipeline Architecture

```mermaid
graph TB
    subgraph "Phase 1: Frontend"
        ScalaSource["Scala Source Code<br/>.scala files"]
        ScalaCompiler["Scala Compiler<br/>scalac"]
        NscPlugin["nscplugin<br/>NirGenExpr, NirGenStat, NirGenType"]
        NIRFiles[".nir Files<br/>BinarySerializer"]
    end
    
    subgraph "Phase 2: NIR Backend"
        Deserialize["BinaryDeserializer<br/>Load .nir files"]
        Reach["Reach Analysis<br/>Dead code elimination"]
        Optimize["Interflow Optimizer<br/>Optional"]
        Lower["Lower Transform<br/>Runtime integration"]
        Generate["Generate Metadata<br/>RTTI, vtables, etc."]
        CodeGen["LLVM IR Generation<br/>CodeGen"]
    end
    
    subgraph "Phase 3: Native Toolchain"
        CompileIR["Compile LLVM IR<br/>clang -c *.ll → *.o"]
        CompileNative["Compile Native Sources<br/>clang -c *.c/*.cpp → *.o"]
        Link["Link Object Files<br/>clang++ *.o → binary"]
        Binary["Native Executable"]
    end
    
    ScalaSource --> ScalaCompiler
    ScalaCompiler --> NscPlugin
    NscPlugin --> NIRFiles
    
    NIRFiles --> Deserialize
    Deserialize --> Reach
    Reach --> Optimize
    Optimize --> Lower
    Lower --> Generate
    Generate --> CodeGen
    
    CodeGen --> CompileIR
    CompileIR --> Link
    CompileNative --> Link
    Link --> Binary
```

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:127-161](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:22-75]()

## Phase 1: Frontend - Scala to NIR

The `nscplugin` is a Scala compiler plugin that runs during the backend phase of Scala compilation. It transforms the Scala Abstract Syntax Tree (AST) into Native Intermediate Representation (NIR), which is then serialized to `.nir` files.

### Key Components

| Component | Purpose | Main Classes |
|-----------|---------|--------------|
| `NirGenStat` | Generates NIR definitions for classes, traits, modules, and methods | `nscplugin.NirGenStat` |
| `NirGenExpr` | Generates NIR instructions for expressions and control flow | `nscplugin.NirGenExpr` |
| `NirGenType` | Converts Scala types to NIR types | `nscplugin.NirGenType` |
| `BinarySerializer` | Serializes NIR to binary `.nir` files | `nir.serialization.BinarySerializer` |

The plugin generates one `.nir` file per Scala compilation unit, containing all definitions from that unit. These files use a multi-section binary format with interning for efficient storage and lazy deserialization.

**Process Flow:**
1. Scala compiler invokes `nscplugin` during backend phase
2. Plugin traverses AST and generates `nir.Defn` objects
3. Definitions are serialized to `.nir` files using `BinarySerializer`
4. `.nir` files are placed in the classpath for consumption by the linker

For detailed information: see [3.1](#3.1) and [3.2](#3.2)

Sources: [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala:1-800](), [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala:1-1500](), [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala:1-300]()

## Phase 2: NIR Backend Processing

The `tools` module processes NIR files to perform linking, optimization, and code generation. This phase operates under a closed-world assumption, meaning it has visibility into all reachable code.

### Reachability Analysis (Linking)

```mermaid
graph LR
    EntryPoints["Entry Points<br/>main, clinit, exports"]
    Loader["ClassLoader<br/>Load .nir from classpath"]
    Reach["Reach Analysis<br/>BFS traversal"]
    Linked["Linked Defns<br/>Closed world"]
    
    EntryPoints --> Reach
    Loader --> Reach
    Reach --> Linked
    
    Reach -->|"Marks reachable"| Methods["Methods"]
    Reach -->|"Resolves"| VirtualCalls["Virtual Calls"]
    Reach -->|"Tracks"| Allocations["Class Allocations"]
```

The `Reach` class performs a breadth-first traversal starting from entry points (e.g., `main` method, class initializers, exported methods). It:
- Loads `.nir` files on-demand using `BinaryDeserializer`
- Resolves method calls including virtual dispatch
- Tracks class allocations and builds type hierarchy information
- Eliminates dead code by only including reachable definitions
- Detects missing symbols and unsupported features

**Key outputs:**
- `ReachabilityAnalysis.Result` containing all reachable definitions
- Type hierarchy information (`infos` map)
- Dynamic method candidates (`dynsigs`, `dynimpls`)
- Service provider discovery results

For detailed information: see [3.3](#3.3)

Sources: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:1-800](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:34-50]()

### Optimization

If optimization is enabled (`config.compilerConfig.optimize == true`), the `Interflow` optimizer performs interprocedural analysis and optimization:
- Inline eligible methods
- Constant propagation and folding
- Dead code elimination at the NIR level
- Devirtualization of method calls

After optimization, the code is re-linked to update reachability information.

For detailed information: see [3.6](#3.6)

Sources: [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:52-74]()

### Lowering and Runtime Integration

The `Lower` transform converts high-level NIR operations into runtime-aware primitives:

| Transformation | Purpose |
|----------------|---------|
| Null checks | Insert `genGuardNotNull` before pointer dereferences |
| Bounds checks | Insert `genGuardInBounds` for array accesses |
| Virtual dispatch | Lower `Op.Method` to vtable lookups |
| Interface calls | Lower `Op.Dynmethod` to itable lookups |
| Field access | Convert to pointer arithmetic with struct layouts |
| Array operations | Lower to runtime allocation and access functions |
| Monitors | Insert `enterMonitor`/`exitMonitor` calls |
| Stack overflow checks | Add polling for recursive methods (Unix only) |
| GC yield points | Insert safepoints for garbage collection |

The lowering process also handles exception unwinding by generating slow-path blocks for error conditions (null pointer, division by zero, class cast, out of bounds, etc.).

For detailed information: see [3.4](#3.4)

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:1-1800]()

### Metadata Generation

The `Generate` phase produces runtime metadata and entry points:

```mermaid
graph TB
    Generate["Generate Phase"]
    
    Generate --> RTTI["Class RTTI<br/>ClassRtti structs"]
    Generate --> VTables["Virtual Tables<br/>Method pointers"]
    Generate --> ITables["Interface Tables<br/>Trait dispatch"]
    Generate --> ModuleArray["Module Array<br/>Static initialization"]
    Generate --> MainStub["Main Entry Point<br/>Initialization logic"]
    
    RTTI --> ClassId["classId: Int"]
    RTTI --> DynMap["dynmap: Ptr"]
    RTTI --> VTablePtr["vtable: Ptr"]
    RTTI --> ITableInfo["itables: Ptr + size"]
```

**Generated components:**
- **Class Metadata (`rtti`)**: Runtime type information structures for each class/trait containing class ID, vtable pointer, itable pointer, and dynamic method map
- **Module Array**: Array of all module instances for initialization
- **Main Stub**: Entry point that initializes runtime, calls static initializers, and invokes user's main method
- **Array Type IDs**: Mapping from array types to runtime IDs for GC scanning

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:1-500]()

### LLVM IR Generation

The `CodeGen` phase translates lowered NIR to LLVM IR:

1. Creates LLVM functions for each `nir.Defn.Define`
2. Translates NIR instructions to LLVM instructions
3. Generates debug metadata if source-level debugging is enabled
4. Produces multiple `.ll` files for parallel compilation

The generated LLVM IR includes:
- Function definitions with proper calling conventions
- Struct definitions for class layouts
- Global variables for static data
- Metadata for debugging and optimization

For detailed information: see [3.5](#3.5)

Sources: [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:207-225]()

## Phase 3: Native Compilation and Linking

The final phase uses the LLVM toolchain to compile IR and native sources to machine code.

### Compilation

```mermaid
graph LR
    LLVMFiles[".ll LLVM IR Files"]
    NativeSources["Native Sources<br/>.c, .cpp, .S files"]
    
    ClangIR["clang -c *.ll"]
    ClangNative["clang/clang++ -c *.c/*.cpp"]
    
    ObjectFiles[".o Object Files"]
    
    LLVMFiles --> ClangIR
    NativeSources --> ClangNative
    ClangIR --> ObjectFiles
    ClangNative --> ObjectFiles
```

The `LLVM.compile` function:
- Compiles each `.ll` file to `.o` using `clang`
- Compiles native C/C++ sources from `nativelib`, `clib`, `posixlib`, `windowslib`
- Applies platform-specific flags (optimization level, LTO, sanitizers, target triple)
- Uses incremental compilation (only recompiles if sources changed)

**Key flags:**
- Optimization: `-O0` (debug), `-O2` (fast), `-Oz` (size), `-O3` (full)
- LTO: `-flto=none|thin|full`
- Debug: `-gdwarf-4` (for source-level debugging)
- Platform: `-target` (for cross-compilation)

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:49-128]()

### Linking

The `LLVM.link` function links all object files into the final binary:

**Linker invocation:**
```
clang++ @config_file
```

Where the config file contains:
- All object file paths
- Library dependencies (`-l` flags)
- Linker options (`-Wl,...`)
- Build target flags (executable, static library, dynamic library)
- Output path

**Library dependencies:**
- Platform libraries: `pthread`, `dl`, `m` (Unix), `dbghelp` (Windows)
- GC libraries: Varies by GC type (Boehm, Immix, Commix)
- User-specified links from `@link` annotations

**Build targets:**
- `BuildTarget.Application`: Executable binary
- `BuildTarget.LibraryStatic`: Static library (`.a`)
- `BuildTarget.LibraryDynamic`: Dynamic library (`.so`, `.dylib`, `.dll`)

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:143-336]()

## Pipeline Entry Points and Configuration

### SBT Plugin Integration

The `ScalaNativePluginInternal` provides SBT tasks that trigger the pipeline:

| Task | Description | Implementation |
|------|-------------|----------------|
| `nativeLink` | Link with user-configured mode | Calls `Build.buildCachedAwait` |
| `nativeLinkReleaseFast` | Link in release-fast mode | Forces `Mode.releaseFast` |
| `nativeLinkReleaseFull` | Link in release-full mode | Forces `Mode.releaseFull` |
| `run` | Link and execute binary | Links then runs with `ProcessBuilder` |

**Configuration flow:**
1. User configures `nativeConfig` in `build.sbt`
2. SBT plugin resolves classpath and main class
3. Plugin invokes `Build.buildCached` with `Config` object
4. Pipeline executes and caches result based on checksum

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:137-264]()

### Build Configuration

The `Config` object encapsulates all pipeline settings:

```mermaid
graph TB
    Config["Config"]
    
    Config --> Compiler["compilerConfig<br/>NativeConfig"]
    Config --> Paths["Paths<br/>classPath, workDir, etc."]
    Config --> Entry["Entry Point<br/>mainClass, entries"]
    
    Compiler --> GC["gc: GC<br/>Boehm, Immix, Commix, None"]
    Compiler --> Mode["mode: Mode<br/>debug, release-*"]
    Compiler --> LTO["lto: LTO<br/>none, thin, full"]
    Compiler --> Opts["optimize: Boolean"]
    Compiler --> MT["multithreading: Option[Boolean]"]
```

**Key configuration options:**
- **Garbage Collector**: Determines memory management implementation
- **Mode**: Controls optimization level and debug information
- **LTO**: Link-time optimization strategy
- **Multithreading**: Enable/disable/auto-detect threading support
- **Build Target**: Executable, static library, or dynamic library

Sources: [tools/src/main/scala/scala/scalanative/build/Config.scala:1-200](), [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:1-300]()

### Build Orchestration

The `Build.build` function orchestrates the complete pipeline:

1. **Validate configuration** (`Validator.validate`)
2. **Link NIR** (`ScalaNative.link`)
   - Load entry points
   - Perform reachability analysis
   - Detect multithreading usage (may re-link if disabled)
3. **Optimize** (`ScalaNative.optimize`) - optional
4. **Generate LLVM IR** (`ScalaNative.codegen`)
5. **Compile** (`Build.compile`)
   - Compile generated IR files
   - Compile native libraries
6. **Link** (`Build.link`)
7. **Post-process** (`Build.postProcess`)
   - Run `dsymutil` for debug symbols (macOS)

The pipeline supports caching via `Build.buildCached` which computes a checksum of the configuration and classpath, skipping compilation if unchanged.

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:35-161](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:22-227]()

## Pipeline Data Flow

```mermaid
graph TB
    subgraph "Artifacts"
        SrcScala["Scala Sources<br/>.scala"]
        SrcNative["Native Sources<br/>.c, .cpp"]
        NIR[".nir Files<br/>Binary format"]
        LLVMIR[".ll Files<br/>LLVM IR"]
        ObjFiles[".o Files<br/>Object code"]
        Binary["Final Binary"]
    end
    
    subgraph "Pipeline Stages"
        Stage1["nscplugin<br/>Scala → NIR"]
        Stage2["tools/linker<br/>NIR → NIR"]
        Stage3["tools/codegen<br/>NIR → LLVM IR"]
        Stage4["clang<br/>IR/C/C++ → .o"]
        Stage5["clang++<br/>.o → binary"]
    end
    
    SrcScala --> Stage1
    Stage1 --> NIR
    NIR --> Stage2
    Stage2 -->|"Linked NIR"| Stage3
    Stage3 --> LLVMIR
    LLVMIR --> Stage4
    SrcNative --> Stage4
    Stage4 --> ObjFiles
    ObjFiles --> Stage5
    Stage5 --> Binary
```

**Key observations:**
- `.nir` files are the primary interchange format between frontend and backend
- The pipeline supports incremental compilation at multiple levels (`.nir` caching, `.o` caching)
- Native C/C++ sources are compiled in parallel with generated LLVM IR
- The closed-world assumption enables aggressive optimization and dead code elimination

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:127-200]()

---

# Page: Compiler Plugin and NIR Generation

# Compiler Plugin and NIR Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [junit-runtime/src/main/scala/org/junit/internal/InexactComparisonCriteria.scala](junit-runtime/src/main/scala/org/junit/internal/InexactComparisonCriteria.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirDefinitions.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirDefinitions.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExports.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExports.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenName.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenName.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenPhase.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenPhase.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenStat.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenStat.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenType.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenType.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativeOptions.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativeOptions.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativePlugin.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativePlugin.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNIR.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNIR.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNativeExports.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNativeExports.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenReflectiveInstantisation.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenReflectiveInstantisation.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirCodeGen.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirCodeGen.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirDefinitions.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirDefinitions.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenName.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenName.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenUtil.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenUtil.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirPositions.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirPositions.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/ScalaNativePlugin.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/ScalaNativePlugin.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/IssuesTest.scala](unit-tests/native/src/test/scala/scala/scalanative/IssuesTest.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/reflect/ReflectiveInstantiationTest.scala](unit-tests/native/src/test/scala/scala/scalanative/reflect/ReflectiveInstantiationTest.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/unsafe/StackallocTest.scala](unit-tests/native/src/test/scala/scala/scalanative/unsafe/StackallocTest.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/unsafe/ZoneTest.scala](unit-tests/native/src/test/scala/scala/scalanative/unsafe/ZoneTest.scala)

</details>



## Purpose and Scope

This document describes the **compiler plugin** (nscplugin) that transforms Scala source code into Native Intermediate Representation (NIR). The plugin integrates with both Scala 2 and Scala 3 compilers, intercepting the compilation pipeline after type-checking to generate `.nir` files containing serialized NIR definitions.

For information about the NIR format itself, see [Native Intermediate Representation (NIR)](#3.2). For information about subsequent compilation phases that process NIR, see [Reachability Analysis and Linking](#3.3), [NIR Lowering and Runtime Integration](#3.4), and [Code Generation and LLVM Backend](#3.5).

## Plugin Architecture

The Scala Native compiler plugin consists of multiple components organized as separate phases in the compiler pipeline. The plugin is implemented twice—once for Scala 2 and once for Scala 3—due to significant differences in compiler internals, but both produce identical NIR output.

### Plugin Entry Point

```mermaid
graph TB
    subgraph "Scala 3 Plugin"
        S3Plugin["ScalaNativePlugin"]
        PrepNative3["PrepNativeInterop"]
        PostInline3["PostInlineNativeInterop"]
        GenNIR3["GenNIR"]
    end
    
    subgraph "Scala 2 Plugin"
        S2Plugin["ScalaNativePlugin"]
        PrepNative2["PrepNativeInterop"]
        NirGenPhase["NirGenPhase"]
    end
    
    subgraph "Compiler Integration"
        S3Compiler["Dotty Compiler<br/>StandardPlugin"]
        S2Compiler["NSC Compiler<br/>Plugin"]
    end
    
    S3Plugin --> PrepNative3
    S3Plugin --> PostInline3
    S3Plugin --> GenNIR3
    
    S2Plugin --> PrepNative2
    S2Plugin --> NirGenPhase
    
    S3Compiler --> S3Plugin
    S2Compiler --> S2Plugin
    
    GenNIR3 --> NirCodeGen3["NirCodeGen<br/>(Scala 3)"]
    NirGenPhase --> NirCodeGen2["NirGenPhase<br/>(Scala 2)"]
```

**Scala 3 Plugin Phases:**
- `PrepNativeInterop` - Prepares native interop annotations and validates extern usage
- `PostInlineNativeInterop` - Post-processes inlining for native code
- `GenNIR` - Main NIR generation phase, runs after `MoveStatics` and before `GenBCode`

**Scala 2 Plugin Phases:**
- `PrepNativeInterop` - Prepares native interop, runs after `typer`
- `NirGenPhase` - Main NIR generation phase, runs after `mixin` and before `jvm`

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/ScalaNativePlugin.scala:1-58]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativePlugin.scala:1-74]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNIR.scala:1-27]()

### Plugin Configuration

The plugin accepts command-line options passed via `-P:scalanative:option`:

| Option | Description |
|--------|-------------|
| `genStaticForwardersForNonTopLevelObjects` | Generate static forwarders for nested objects (used for JDK class implementations) |
| `forceStrictFinalFields` | Treat all final fields as `@safePublish` |
| `positionRelativizationPaths` | Paths to strip from source positions for reproducible builds |

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/ScalaNativePlugin.scala:15-33]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNIR.scala:23-27]()

## NIR Generation Process

### Compilation Flow

```mermaid
graph TB
    CompUnit["CompilationUnit<br/>(Scala AST)"]
    CollectTypeDefs["Collect TypeDefs<br/>PackageDef → ClassDef"]
    
    subgraph "Per-Class Generation"
        GenClass["genClass(TypeDef)"]
        GenNormalClass["genNormalClass<br/>Classes, Traits, Modules"]
        GenStruct["genStruct<br/>@struct classes"]
        
        GenClassAttrs["genClassAttrs<br/>Annotations → nir.Attrs"]
        GenClassFields["genClassFields<br/>Fields → nir.Defn.Var"]
        GenMethods["genMethods<br/>Methods → nir.Defn.Define"]
        GenReflective["genReflectiveInstantiation"]
        GenMirror["genMirrorClass<br/>Static forwarders"]
    end
    
    GeneratedDefns["generatedDefns<br/>Buffer[nir.Defn]"]
    GroupByFile["Group by .nir file"]
    Serialize["serializeBinary<br/>Write .nir files"]
    
    CompUnit --> CollectTypeDefs
    CollectTypeDefs --> GenClass
    GenClass --> GenNormalClass
    GenClass --> GenStruct
    
    GenNormalClass --> GenClassAttrs
    GenNormalClass --> GenClassFields
    GenNormalClass --> GenMethods
    GenNormalClass --> GenReflective
    GenNormalClass --> GenMirror
    
    GenClassAttrs --> GeneratedDefns
    GenClassFields --> GeneratedDefns
    GenMethods --> GeneratedDefns
    GenReflective --> GeneratedDefns
    GenMirror --> GeneratedDefns
    
    GeneratedDefns --> GroupByFile
    GroupByFile --> Serialize
```

The NIR generation process operates on a per-compilation-unit basis:

1. **Collect TypeDefs**: Traverse the AST to extract all `ClassDef` nodes (classes, traits, objects)
2. **Generate Per Class**: For each class symbol, generate NIR definitions:
   - Class/Trait/Module definition (`nir.Defn.Class`, `nir.Defn.Trait`, `nir.Defn.Module`)
   - Field definitions (`nir.Defn.Var`)
   - Method definitions (`nir.Defn.Define` or `nir.Defn.Declare`)
   - Reflective instantiation support (if enabled)
   - Static forwarders for objects (if needed)
3. **Group and Serialize**: Group definitions by owning class, write to `.nir` files

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirCodeGen.scala:88-150]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala:39-68]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenPhase.scala:76-127]()

### Context Management

The code generator uses scoped variables to track compilation context:

| Scoped Variable | Type | Purpose |
|----------------|------|---------|
| `curClassSym` | `Symbol` | Current class being compiled |
| `curClassFresh` | `nir.Fresh` | Name generator for class-scoped names |
| `curMethodSym` | `Symbol` | Current method being compiled |
| `curMethodEnv` | `MethodEnv` | Symbol → nir.Val mapping for method locals |
| `curMethodInfo` | `CollectMethodInfo` | Mutable vars and labels in method |
| `curFresh` | `nir.Fresh` | Name generator for method-scoped names |
| `curScopeId` | `nir.ScopeId` | Current lexical scope for debug info |
| `curUnwindHandler` | `Option[nir.Local]` | Exception handler label |

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirCodeGen.scala:37-66]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenPhase.scala:34-59]()

## Core Generation Components

### NirGenStat - Definition Translation

`NirGenStat` translates Scala definitions (classes, methods, fields) into NIR definitions.

```mermaid
graph TB
    subgraph "Class Generation"
        ClassDef["ClassDef<br/>(Scala AST)"]
        GenClass["genClass()"]
        
        IsStruct{{"@struct?"}}
        GenNormal["genNormalClass()"]
        GenStructDef["genStruct()"]
        
        ClassDef --> GenClass
        GenClass --> IsStruct
        IsStruct -->|No| GenNormal
        IsStruct -->|Yes| GenStructDef
    end
    
    subgraph "Normal Class Components"
        ClassAttrs["genClassAttrs<br/>@extern, @link, @stub"]
        ClassDefn["nir.Defn.Class<br/>nir.Defn.Trait<br/>nir.Defn.Module"]
        FieldDefns["genClassFields<br/>→ nir.Defn.Var"]
        MethodDefns["genMethods<br/>→ nir.Defn.Define"]
    end
    
    subgraph "Method Generation"
        DefDef["DefDef"]
        GenMethod["genMethod()"]
        
        IsExtern{{"extern?"}}
        IsLinktime{{"@resolvedAtLinktime?"}}
        
        GenExtern["genExternMethod<br/>nir.Defn.Declare"]
        GenLinktime["genLinktimeResolved"]
        GenBody["genMethodBody<br/>→ nir.Inst seq"]
        
        DefDef --> GenMethod
        GenMethod --> IsExtern
        IsExtern -->|Yes| GenExtern
        IsExtern -->|No| IsLinktime
        IsLinktime -->|Yes| GenLinktime
        IsLinktime -->|No| GenBody
    end
    
    GenNormal --> ClassAttrs
    GenNormal --> ClassDefn
    GenNormal --> FieldDefns
    GenNormal --> MethodDefns
    
    MethodDefns --> GenMethod
```

**Key Operations:**

1. **Class Attributes** (`genClassAttrs`): Extract annotations to produce `nir.Attrs`:
   - `@extern` → `nir.Attr.Extern(blocking)`
   - `@link("name")` → `nir.Attr.Link("name")`
   - `@stub` → `nir.Attr.Stub`
   - `abstract` modifier → `nir.Attr.Abstract`

2. **Field Generation** (`genClassFields`): For each non-method term member:
   - Generate field name with scope (`Private` or `Public`)
   - Generate field type
   - Create `nir.Defn.Var` with attributes (volatile, final, safe-publish, alignment)
   - For static fields in enums, generate public getter method

3. **Method Generation** (`genMethod`):
   - **Extern methods**: Generate `nir.Defn.Declare` with extern signature
   - **Linktime-resolved**: Evaluate conditions at link-time, produce conditional NIR
   - **Regular methods**: Generate method body as sequence of `nir.Inst`
   - **Constructors**: Special handling for class and trait initialization

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala:39-231]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala:254-325]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenStat.scala:91-267]()

### NirGenExpr - Expression Translation

`NirGenExpr` translates Scala expressions into NIR instructions and values using an `ExprBuffer` that accumulates instructions.

```mermaid
graph TB
    subgraph "Expression Translation"
        Tree["Tree<br/>(Scala expression)"]
        GenExpr["genExpr(tree): nir.Val"]
        
        Dispatch{{"tree type"}}
        
        Literal["Literal<br/>→ genLiteral"]
        Apply["Apply<br/>→ genApply"]
        Select["Select<br/>→ genSelect"]
        Ident["Ident<br/>→ genIdent"]
        Block["Block<br/>→ genBlock"]
        If["If<br/>→ genIf"]
        Match["Match<br/>→ genMatch"]
        Try["Try<br/>→ genTry"]
        Closure["Closure<br/>→ genClosure"]
        ValDef["ValDef<br/>→ genValDef"]
        
        Tree --> GenExpr
        GenExpr --> Dispatch
        Dispatch --> Literal
        Dispatch --> Apply
        Dispatch --> Select
        Dispatch --> Ident
        Dispatch --> Block
        Dispatch --> If
        Dispatch --> Match
        Dispatch --> Try
        Dispatch --> Closure
        Dispatch --> ValDef
    end
    
    subgraph "ExprBuffer Operations"
        Buffer["ExprBuffer<br/>(FixupBuffer)"]
        Instructions["Seq[nir.Inst]"]
        
        Label["label()"]
        Let["let()"]
        Call["call()"]
        Branch["branch()"]
        Ret["ret()"]
        
        Buffer --> Label
        Buffer --> Let
        Buffer --> Call
        Buffer --> Branch
        Buffer --> Ret
        
        Label --> Instructions
        Let --> Instructions
        Call --> Instructions
        Branch --> Instructions
        Ret --> Instructions
    end
    
    GenExpr --> Buffer
```

**Key Expression Translations:**

1. **`genApply`** - Method calls and special operations:
   - **Primitives**: Delegate to `NirPrimitives` for arithmetic, comparisons, array operations
   - **Boxing/Unboxing**: Convert between primitive and boxed types
   - **Array allocation**: `newArray` → `buf.arrayalloc()`
   - **Method calls**: `genApplyMethod(sym, statically, qualifier, args)`
   - **Constructor calls**: `genApplyNew(app)`

2. **`genIf`** - Conditional expressions:
   - Generate three labels: `then`, `else`, `merge`
   - Evaluate condition, emit branch instruction
   - Generate code for both branches
   - Merge results with phi node (via label parameter)
   - **Linktime conditions**: Use `buf.branchLinktime()` for compile-time evaluation

3. **`genMatch`** - Pattern matching:
   - **Int matches**: Generate `nir.Inst.Switch` with case values
   - **Other types**: Generate if-else chain with equality checks
   - Extract case values and default case
   - Jump to merge label with result

4. **`genClosure`** - Lambda/Function translation:
   - Generate anonymous class extending appropriate `FunctionN` interface
   - Create fields for captured values (including `this` reference)
   - Generate constructor to initialize capture fields
   - Generate SAM method(s) that call original function with captured values
   - Allocate and initialize closure object

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala:54-149]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala:240-456]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala:479-526]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala:75-123]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala:816-983]()

### NirGenType - Type Translation

`NirGenType` maps Scala types to NIR types, handling primitive types, reference types, arrays, structs, and function pointers.

```mermaid
graph TB
    subgraph "Type Translation"
        ScalaType["Scala Type"]
        GenType["genType(tpe): nir.Type"]
        
        IsPrimitive{{"Primitive?"}}
        IsArray{{"Array?"}}
        IsStruct{{"@struct?"}}
        IsAnonymousStruct{{"CStructN?"}}
        IsFixedArray{{"CArray?"}}
        IsReference{{"Otherwise"}}
        
        ScalaType --> GenType
        GenType --> IsPrimitive
        IsPrimitive -->|Yes| PrimitiveMap["PrimitiveSymbolToNirTypes"]
        IsPrimitive -->|No| IsArray
        
        IsArray -->|Yes| ArrayType["nir.Type.Array(elemTy)"]
        IsArray -->|No| IsStruct
        
        IsStruct -->|Yes| StructType["genStruct<br/>nir.Type.StructValue"]
        IsStruct -->|No| IsAnonymousStruct
        
        IsAnonymousStruct -->|Yes| AnonStruct["genAnonymousStruct"]
        IsAnonymousStruct -->|No| IsFixedArray
        
        IsFixedArray -->|Yes| FixedArray["genFixedSizeArray<br/>nir.Type.ArrayValue"]
        IsFixedArray -->|No| IsReference
        
        IsReference --> RefType["nir.Type.Ref(name)"]
    end
    
    subgraph "Primitive Type Mapping"
        Char["Char → nir.Type.Char"]
        Bool["Boolean → nir.Type.Bool"]
        Byte["Byte → nir.Type.Byte"]
        Short["Short → nir.Type.Short"]
        Int["Int → nir.Type.Int"]
        Long["Long → nir.Type.Long"]
        Float["Float → nir.Type.Float"]
        Double["Double → nir.Type.Double"]
        Unit["Unit → nir.Type.Unit"]
        Ptr["Ptr → nir.Type.Ptr"]
        Size["Size → nir.Type.Size"]
        
        PrimitiveMap --> Char
        PrimitiveMap --> Bool
        PrimitiveMap --> Byte
        PrimitiveMap --> Short
        PrimitiveMap --> Int
        PrimitiveMap --> Long
        PrimitiveMap --> Float
        PrimitiveMap --> Double
        PrimitiveMap --> Unit
        PrimitiveMap --> Ptr
        PrimitiveMap --> Size
    end
```

**Special Type Handling:**

1. **Struct Types** (`@struct` annotation):
   - Fields are extracted from constructor parameters
   - Generates `nir.Type.StructValue(fieldTypes)`
   - Used for stack-allocated value types

2. **Anonymous Structs** (`CStruct0` through `CStruct22`):
   - Type arguments become struct fields
   - `CStruct3[Int, Ptr[Byte], Double]` → `StructValue(Int, Ptr, Double)`

3. **Fixed-Size Arrays** (`CArray[T, N]`):
   - `N` is a type-level natural number (`Nat._0` through `Nat.Digit9`)
   - Parse digit classes to compute array size
   - `CArray[Byte, Nat._5]` → `ArrayValue(Byte, 5)`

4. **Extern Types**:
   - Reference types are unboxed: `Integer` → `Int`
   - `CFuncPtr` types become `nir.Type.Ptr`

5. **Method Signatures**:
   - Include self parameter (unless static)
   - Map parameter types (with varargs support for extern)
   - Constructor return type is always `Unit`

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala:156-230]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala:241-299]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala:304-371]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenType.scala:84-210]()

### NirGenName - Name Mangling

`NirGenName` generates mangled names for types, methods, and fields that are used as global identifiers in NIR.

```mermaid
graph TB
    subgraph "Name Generation"
        Symbol["Scala Symbol"]
        GenName["genName(sym)"]
        
        IsType{{"isType?"}}
        IsMethod{{"isMethod?"}}
        IsField{{"Otherwise"}}
        
        Symbol --> GenName
        GenName --> IsType
        IsType -->|Yes| TypeName["genTypeName<br/>nir.Global.Top"]
        IsType -->|No| IsMethod
        IsMethod -->|Yes| MethodName["genMethodName<br/>nir.Global.Member"]
        IsMethod -->|No| IsField
        IsField --> FieldName["genFieldName<br/>nir.Global.Member"]
    end
    
    subgraph "Name Structure"
        GlobalTop["nir.Global.Top(id)<br/>e.g., 'java.lang.String'"]
        GlobalMember["nir.Global.Member(owner, sig)"]
        
        Signatures["nir.Sig variants"]
        SigMethod["Method(id, types, scope)"]
        SigCtor["Ctor(types)"]
        SigField["Field(id, scope)"]
        SigExtern["Extern(id)"]
        SigClinit["Clinit"]
        
        GlobalMember --> Signatures
        Signatures --> SigMethod
        Signatures --> SigCtor
        Signatures --> SigField
        Signatures --> SigExtern
        Signatures --> SigClinit
    end
    
    subgraph "Scope Encoding"
        Public["Public<br/>(exported)"]
        PublicStatic["PublicStatic<br/>(static method)"]
        Private["Private(owner)<br/>(not accessible)"]
        PrivateStatic["PrivateStatic(owner)"]
    end
    
    TypeName --> GlobalTop
    MethodName --> GlobalMember
    FieldName --> GlobalMember
    
    GlobalMember --> Public
    GlobalMember --> PublicStatic
    GlobalMember --> Private
    GlobalMember --> PrivateStatic
```

**Name Encoding Rules:**

1. **Type Names** (`genTypeName`):
   - Use Java class name format: `scala.collection.immutable.List`
   - Module classes get `$` suffix: `scala.Predef$`
   - Special handling: `scala.Any`, `scala.AnyRef` → `java.lang.Object`

2. **Method Names** (`genMethodName`):
   - Signature includes method name, parameter types, and return type
   - Scope indicates visibility (public, private) and static/instance
   - Special cases:
     - Constructors: `Ctor(paramTypes)`
     - Static initializers: `Clinit`
     - Extern methods: `Extern(nativeId)`

3. **Field Names** (`genFieldName`):
   - Mutable vars are never private (for setter/getter access)
   - Static fields use module class as owner
   - Extern fields use `Extern` signature

4. **Native ID** (`nativeIdOf`):
   - Use `@name` annotation if present
   - Otherwise use `javaSimpleName`
   - For accessors, strip `_=` suffix for setters

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenName.scala:20-102]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenName.scala:19-165]()

## Special Features

### Closure Translation

Scala Native does not use `LambdaMetaFactory` like the JVM. Instead, it generates explicit anonymous classes for closures:

```mermaid
graph TB
    subgraph "Closure Source"
        Lambda["(x: Int) => x + captured"]
        Captures["Captured Values:<br/>this, captured"]
    end
    
    subgraph "Generated Anonymous Class"
        AnonClass["class AnonFun$$Lambda$N"]
        Extends["extends Function1[Int, Int]"]
        
        CaptureFields["var capture0: EnclosingClass<br/>var capture1: Int"]
        Constructor["def init(c0, c1)<br/>store captures"]
        ApplyMethod["def apply(x: Int): Int<br/>c0.staticMethod(x, c1)"]
        
        AnonClass --> Extends
        AnonClass --> CaptureFields
        AnonClass --> Constructor
        AnonClass --> ApplyMethod
    end
    
    subgraph "Allocation"
        Alloc["classalloc(AnonFun$$Lambda$N)"]
        CallCtor["call constructor"]
        Result["Returns closure object"]
        
        Alloc --> CallCtor
        CallCtor --> Result
    end
    
    Lambda --> AnonClass
    Captures --> CaptureFields
    
    AnonClass --> Alloc
```

**Implementation:**
- `genClosure` in `NirGenExpr` creates a new class definition
- Captures are stored in fields named `capture0`, `capture1`, etc.
- Constructor initializes capture fields
- SAM (Single Abstract Method) delegates to original function
- Multiple SAM methods generated for bridging (generic specialization)

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala:240-456]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala:816-983]()

### Extern Method Handling

Methods marked with `@extern` are compiled as declarations without bodies, and special calling conventions apply:

```mermaid
graph TB
    subgraph "Extern Method Definition"
        DefDef["def foo(x: Int): Long"]
        ExternAnnot["@extern annotation"]
        ValidateRetType["checkExplicitReturnTypeAnnotation"]
        
        DefDef --> ExternAnnot
        ExternAnnot --> ValidateRetType
    end
    
    subgraph "Type Conversion"
        ScalaTypes["Scala Types"]
        GenExternType["genExternType()"]
        ExternTypes["Extern Types"]
        
        UnboxRef["Unbox references:<br/>Integer → Int"]
        CFuncPtr["CFuncPtr → Ptr"]
        
        ScalaTypes --> GenExternType
        GenExternType --> UnboxRef
        GenExternType --> CFuncPtr
        UnboxRef --> ExternTypes
        CFuncPtr --> ExternTypes
    end
    
    subgraph "NIR Output"
        Declare["nir.Defn.Declare"]
        ExternSig["nir.Sig.Extern(name)"]
        FunctionType["nir.Type.Function<br/>(extern types, retty)"]
        
        Declare --> ExternSig
        Declare --> FunctionType
    end
    
    ValidateRetType --> GenExternType
    ExternTypes --> FunctionType
```

**Extern Method Rules:**
1. Must have explicit return type annotation
2. Reference types are unboxed to primitives
3. Can use `@name` to specify native symbol
4. Can use `@link` to specify library
5. Body must be `extern` or empty
6. Parameters can be varargs (`*` suffix → `nir.Type.Vararg`)

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala:603-660]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala:144-154]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenType.scala:73-81]()

### Linktime Resolution

Methods marked with `@resolvedAtLinktime` are evaluated at link-time using the linker's condition evaluation:

```mermaid
graph TB
    subgraph "Linktime Property Types"
        Provided["Provided<br/>LinktimeInfo.prop"]
        Calculated["Calculated<br/>if-else expressions"]
    end
    
    subgraph "Provided Properties"
        PropSource["LinktimeInfo.isLinux<br/>LinktimeInfo.debugMode<br/>etc."]
        UnsafeResolved["body: resolved"]
        PropFunc["nir.Linktime.PropertyResolveFunction"]
        PropCall["call(propFunc, name)"]
        
        PropSource --> UnsafeResolved
        UnsafeResolved --> PropFunc
        PropFunc --> PropCall
    end
    
    subgraph "Calculated Properties"
        IfExpr["if (linktimeCondition) a else b"]
        BranchLinktime["buf.branchLinktime()"]
        Literal["Literal values only"]
        
        IfExpr --> BranchLinktime
        BranchLinktime --> Literal
    end
    
    subgraph "NIR Output"
        LinktimeAttr["nir.Attr.IsLinktimeResolved"]
        AlwaysInline["nir.Attr.AlwaysInline"]
        Body["Function body<br/>with linktime branches"]
        
        LinktimeAttr --> Body
        AlwaysInline --> Body
    end
    
    Provided --> PropCall
    Calculated --> BranchLinktime
    
    PropCall --> Body
    BranchLinktime --> Body
```

**Linktime Resolution Features:**
- Properties are resolved during linking, not runtime
- Enable platform-specific code paths without runtime overhead
- Must be inlined (marked `AlwaysInline`)
- Body can only contain literals and linktime conditions
- Used for: platform detection, debug mode, memory layout constants

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala:484-594]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala:486-526]()

### Exception Handling

The plugin translates Scala's try-catch-finally into NIR's unwind mechanism:

```mermaid
graph TB
    subgraph "Try-Catch-Finally AST"
        TryExpr["try { expr }"]
        Catches["catch { cases }"]
        Finally["finally { cleanup }"]
    end
    
    subgraph "NIR Translation"
        NormalLabel["normalLabel"]
        HandlerLabel["handlerLabel"]
        MergeLabel["mergeLabel"]
        
        ExprWithUnwind["expr instructions<br/>with unwind(handler)"]
        HandlerCode["handler receives<br/>exception value"]
        CatchDispatch["is(exceptionType)<br/>for each case"]
        FinallyClone["Clone finally block<br/>for each exit point"]
        
        NormalLabel --> ExprWithUnwind
        ExprWithUnwind -->|normal| MergeLabel
        ExprWithUnwind -->|exception| HandlerLabel
        
        HandlerLabel --> HandlerCode
        HandlerCode --> CatchDispatch
        CatchDispatch --> MergeLabel
    end
    
    subgraph "Unwind Handling"
        CurUnwindHandler["curUnwindHandler: Option[Local]"]
        UnwindNext["nir.Next.Unwind(exc, next)"]
        
        CurUnwindHandler --> UnwindNext
    end
    
    TryExpr --> NormalLabel
    Catches --> CatchDispatch
    Finally --> FinallyClone
```

**Exception Translation:**
1. Try block uses scoped `curUnwindHandler` pointing to handler label
2. All operations that can throw include unwind information
3. Handler receives exception as label parameter
4. Catch cases use `buf.is(exceptionType, exc)` for type testing
5. Finally block is duplicated at each exit point (normal and exceptional)

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala:832-975]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala:422-565]()

## Scala 2 vs Scala 3 Implementation

While both implementations produce identical NIR, they differ in how they interact with the compiler:

| Aspect | Scala 2 | Scala 3 |
|--------|---------|---------|
| Plugin Base Class | `scala.tools.nsc.plugins.Plugin` | `dotty.tools.dotc.plugins.StandardPlugin` |
| Phase Base Class | `scala.tools.nsc.plugins.PluginComponent` | `dotty.tools.dotc.plugins.PluginPhase` |
| AST Types | `global.Tree`, `global.Symbol` | `dotty.tools.dotc.ast.tpd.Tree`, `core.Symbols.Symbol` |
| Type System | `global.Type` | `core.Types.Type` |
| Name Handling | `global.Name` | `core.Names.Name` |
| Module Detection | `sym.isModule` | `sym.is(Module)` |
| Static Detection | `sym.isStaticMember` | `sym.is(JavaStatic)` or `sym.isScalaStatic` |
| Position API | `tree.pos: Position` | `tree.span: Span` |

**AST Differences:**

**Scala 2:**
- `LabelDef` for labeled blocks and loops
- `Function` for lambdas
- `ApplyDynamic` for dynamic method calls

**Scala 3:**
- `Labeled` with `Bind` for labeled blocks
- `Closure` for lambdas (explicit functional interface)
- No `ApplyDynamic` (handled earlier)
- Lazy val adaptation phase

**Symbol Extensions:**

Both implementations extend symbol APIs with Scala Native-specific checks:
- `isExtern`: Check for `@extern` annotation
- `isStruct`: Check for `@struct` annotation
- `isCFuncPtrClass`: Check if type inherits from `CFuncPtr`

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala:33-94]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenType.scala:13-59]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala:240-456]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala:816-983]()

## NIR File Organization

Generated NIR definitions are grouped by top-level class and written to `.nir` files:

```mermaid
graph LR
    subgraph "Compilation Unit"
        Class1["class Foo"]
        Class2["object Bar"]
        Class3["class Baz.Inner"]
    end
    
    subgraph "NIR Definitions"
        Foo["Foo definitions:<br/>Class, Fields, Methods"]
        Bar["Bar definitions:<br/>Module, Fields, Methods"]
        Baz["Baz definitions"]
        Inner["Baz$Inner definitions"]
    end
    
    subgraph "Output Files"
        FooNir["output/pkg/Foo.nir"]
        BarNir["output/pkg/Bar$.nir"]
        BazNir["output/pkg/Baz.nir"]
        InnerNir["output/pkg/Baz$Inner.nir"]
    end
    
    Class1 --> Foo
    Class2 --> Bar
    Class3 --> Baz
    Class3 --> Inner
    
    Foo --> FooNir
    Bar --> BarNir
    Baz --> BazNir
    Inner --> InnerNir
```

**File Naming:**
- Package structure mirrors directory structure
- File name is last component of fully-qualified class name
- Module classes include `$` suffix
- Inner classes use `$` separator: `Outer$Inner.nir`

**Case-Insensitive File Systems:**
- Mirror classes (static forwarders) skip generation if name conflicts
- Uses English locale for case comparison

**Sources:**
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirCodeGen.scala:102-148]()
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirCodeGen.scala:152-168]()
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenPhase.scala:109-161]()

---

# Page: Native Intermediate Representation (NIR)

# Native Intermediate Representation (NIR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [nir/src/main/scala/scala/scalanative/nir/Attrs.scala](nir/src/main/scala/scala/scalanative/nir/Attrs.scala)
- [nir/src/main/scala/scala/scalanative/nir/Ops.scala](nir/src/main/scala/scala/scalanative/nir/Ops.scala)
- [nir/src/main/scala/scala/scalanative/nir/Show.scala](nir/src/main/scala/scala/scalanative/nir/Show.scala)
- [nir/src/main/scala/scala/scalanative/nir/Transform.scala](nir/src/main/scala/scala/scalanative/nir/Transform.scala)
- [nir/src/main/scala/scala/scalanative/nir/Types.scala](nir/src/main/scala/scala/scalanative/nir/Types.scala)
- [nir/src/main/scala/scala/scalanative/nir/Vals.scala](nir/src/main/scala/scala/scalanative/nir/Vals.scala)
- [nir/src/main/scala/scala/scalanative/nir/Versions.scala](nir/src/main/scala/scala/scalanative/nir/Versions.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala](nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala)
- [scripts/changelog.scala](scripts/changelog.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Generate.scala](tools/src/main/scala/scala/scalanative/codegen/Generate.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Lower.scala](tools/src/main/scala/scala/scalanative/codegen/Lower.scala)
- [tools/src/main/scala/scala/scalanative/linker/Infos.scala](tools/src/main/scala/scala/scalanative/linker/Infos.scala)
- [tools/src/main/scala/scala/scalanative/linker/Reach.scala](tools/src/main/scala/scala/scalanative/linker/Reach.scala)

</details>



NIR (Native Intermediate Representation) is the core intermediate language used in Scala Native. It serves as a bridge between the Scala compiler frontend and the LLVM-based backend, enabling platform-independent representation of Scala programs with native-level constructs.

**Scope**: This page documents the NIR type system, serialization format, versioning strategy, and how NIR definitions flow through the compilation pipeline. For information about how NIR is generated from Scala AST, see [Compiler Plugin and NIR Generation](#3.1). For how NIR is processed by the linker and code generator, see [Reachability Analysis and Linking](#3.3) and [Code Generation and LLVM Backend](#3.5).

## NIR Type System

NIR provides a hierarchical type system that represents both high-level Scala constructs and low-level native operations.

### Definition Hierarchy

```mermaid
graph TB
    Defn["nir.Defn<br/>(Top-level Definition)"]
    
    Defn --> Var["Defn.Var<br/>Mutable Variable"]
    Defn --> Const["Defn.Const<br/>Constant"]
    Defn --> Declare["Defn.Declare<br/>External Declaration"]
    Defn --> Define["Defn.Define<br/>Method Implementation"]
    Defn --> Class["Defn.Class"]
    Defn --> Trait["Defn.Trait"]
    Defn --> Module["Defn.Module"]
    
    Define --> Insts["Seq[Inst]<br/>Instructions"]
    Define --> DebugInfo["DebugInfo<br/>Local Names & Scopes"]
    
    Var --> Val1["Val<br/>Initial Value"]
    Const --> Val2["Val<br/>Constant Value"]
    
    style Defn fill:#f9f9f9
    style Define fill:#f9f9f9
```

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Defns.scala](), [nir/src/main/scala/scala/scalanative/nir/Insts.scala]()

### Value and Type System

```mermaid
graph TB
    Val["nir.Val<br/>(Value)"]
    Type["nir.Type"]
    
    Val --> Local["Val.Local<br/>SSA Variable"]
    Val --> Global["Val.Global<br/>Global Reference"]
    Val --> Literals["Literals<br/>True, False, Null, Int, etc"]
    Val --> Aggregate["Aggregate Values<br/>StructValue, ArrayValue"]
    Val --> Special["Special<br/>Unit, String, ClassOf"]
    
    Type --> ValueKind["ValueKind<br/>Concrete Types"]
    Type --> RefKind["RefKind<br/>Reference Types"]
    Type --> SpecialKind["SpecialKind<br/>Second-class Types"]
    
    ValueKind --> Primitive["PrimitiveKind<br/>Bool, Int, Long, Float, etc"]
    ValueKind --> Ptr["Ptr"]
    ValueKind --> AggregateType["AggregateKind<br/>ArrayValue, StructValue"]
    
    RefKind --> RefType["Ref<br/>Class Reference"]
    RefKind --> Array["Array<br/>Array Reference"]
    RefKind --> Null["Null"]
    RefKind --> Unit["Unit"]
    
    SpecialKind --> Function["Function<br/>args, ret"]
    SpecialKind --> Var["Var<br/>Mutable Slot"]
    SpecialKind --> Vararg["Vararg"]
    
    style Val fill:#f9f9f9
    style Type fill:#f9f9f9
```

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Vals.scala](), [nir/src/main/scala/scala/scalanative/nir/Types.scala]()

### Instruction and Operation Hierarchy

```mermaid
graph TB
    Inst["nir.Inst<br/>(Instruction)"]
    Op["nir.Op<br/>(Operation)"]
    
    Inst --> Label["Inst.Label<br/>Block Label"]
    Inst --> Let["Inst.Let<br/>Assignment"]
    Inst --> CF["Control Flow<br/>Ret, Jump, If, Switch"]
    Inst --> Throw["Inst.Throw"]
    Inst --> Unreachable["Inst.Unreachable"]
    
    Let --> OpRef["op: Op"]
    Let --> Unwind["unwind: Next"]
    
    Op --> LowLevel["Low-Level Ops"]
    Op --> HighLevel["High-Level Ops"]
    
    LowLevel --> Call["Call"]
    LowLevel --> Memory["Memory Ops<br/>Load, Store, Elem"]
    LowLevel --> Arithmetic["Arithmetic<br/>Bin, Comp, Conv"]
    LowLevel --> Stackalloc["Stackalloc"]
    
    HighLevel --> ClassOps["Class Ops<br/>Classalloc, Fieldload, Fieldstore"]
    HighLevel --> MethodOps["Method Ops<br/>Method, Dynmethod"]
    HighLevel --> ArrayOps["Array Ops<br/>Arrayalloc, Arrayload, Arraystore"]
    HighLevel --> TypeOps["Type Ops<br/>As, Is, Box, Unbox"]
    HighLevel --> Module["Module"]
    
    style Inst fill:#f9f9f9
    style Op fill:#f9f9f9
```

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Insts.scala](), [nir/src/main/scala/scala/scalanative/nir/Ops.scala]()

## Core NIR Types

### Defn (Definition)

`nir.Defn` represents top-level definitions in a NIR file. Each definition has a `name` (of type `nir.Global`), `attrs` (of type `nir.Attrs`), and a `pos` (source position).

| Defn Type | Purpose | Key Fields |
|-----------|---------|------------|
| `Defn.Var` | Mutable global variable | `ty: Type`, `rhs: Val` |
| `Defn.Const` | Immutable global constant | `ty: Type`, `rhs: Val` |
| `Defn.Declare` | External function declaration | `ty: Type.Function` |
| `Defn.Define` | Method implementation | `ty: Type.Function`, `insts: Seq[Inst]`, `debugInfo: DebugInfo` |
| `Defn.Class` | Class metadata | `parent: Option[Global.Top]`, `traits: Seq[Global.Top]` |
| `Defn.Trait` | Trait metadata | `traits: Seq[Global.Top]` |
| `Defn.Module` | Module metadata | `parent: Option[Global.Top]`, `traits: Seq[Global.Top]` |

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Defns.scala:1-116]()

### Inst (Instruction)

Instructions represent basic blocks and operations within a method body. Each instruction is annotated with a `pos: SourcePosition` and `scopeId: ScopeId` (for debugging).

**Control Flow Instructions**:
- `Inst.Label(name: Local, params: Seq[Val.Local])` - Basic block entry point
- `Inst.Ret(value: Val)` - Return from function
- `Inst.Jump(next: Next)` - Unconditional jump
- `Inst.If(cond: Val, thenp: Next, elsep: Next)` - Conditional branch
- `Inst.Switch(scrut: Val, default: Next, cases: Seq[Next])` - Multi-way branch
- `Inst.Throw(value: Val, unwind: Next)` - Throw exception
- `Inst.Unreachable(unwind: Next)` - Unreachable code marker

**Assignment**:
- `Inst.Let(id: Local, op: Op, unwind: Next)` - SSA assignment with optional exception handler

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Insts.scala:1-80]()

### Op (Operation)

Operations represent computations that produce values. Operations are categorized into low-level (LLVM-like) and high-level (Scala-specific).

**Low-Level Operations**:

| Operation | Purpose | Result Type |
|-----------|---------|-------------|
| `Op.Call` | Function call | Function return type |
| `Op.Load` | Load from memory | Loaded type |
| `Op.Store` | Store to memory | `Type.Unit` |
| `Op.Elem` | GEP-like pointer arithmetic | `Type.Ptr` |
| `Op.Bin` | Binary arithmetic | Operand type |
| `Op.Comp` | Comparison | `Type.Bool` |
| `Op.Conv` | Type conversion | Target type |

**High-Level Operations**:

| Operation | Purpose | Result Type |
|-----------|---------|-------------|
| `Op.Classalloc` | Allocate class instance | `Type.Ref` (exact, non-null) |
| `Op.Fieldload` | Load object field | Field type |
| `Op.Fieldstore` | Store to object field | `Type.Unit` |
| `Op.Method` | Resolve virtual method | `Type.Ptr` |
| `Op.Dynmethod` | Resolve reflective method | `Type.Ptr` |
| `Op.Module` | Load module instance | `Type.Ref` (exact, non-null) |
| `Op.As` | Cast (checked at runtime) | Target type |
| `Op.Is` | Type test | `Type.Bool` |
| `Op.Box` | Box primitive | Boxed reference type |
| `Op.Unbox` | Unbox to primitive | Primitive type |
| `Op.Arrayalloc` | Allocate array | `Type.Array` |
| `Op.Arrayload` | Load array element | Element type |
| `Op.Arraystore` | Store array element | `Type.Unit` |
| `Op.Arraylength` | Get array length | `Type.Int` |

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Ops.scala:1-168]()

### Val (Value)

Values represent operands in NIR instructions. They can be literals, references, or SSA variables.

**Literal Values**:
- `Val.True`, `Val.False` - Boolean constants
- `Val.Null` - Null reference
- `Val.Zero(ty: Type)` - Zero value of any type
- `Val.Byte`, `Val.Short`, `Val.Int`, `Val.Long` - Integer literals
- `Val.Float`, `Val.Double` - Floating-point literals
- `Val.Char`, `Val.Size` - Character and size literals

**Reference Values**:
- `Val.Local(name: Local, ty: Type)` - SSA variable reference
- `Val.Global(name: Global, ty: Type)` - Global symbol reference

**Aggregate Values**:
- `Val.StructValue(values: Seq[Val])` - Struct literal
- `Val.ArrayValue(ty: Type, values: Seq[Val])` - Array literal
- `Val.ByteString(bytes: Array[Byte])` - Byte array literal

**Special Values**:
- `Val.Unit` - Unit value
- `Val.String(value: String)` - String literal (lowered to struct)
- `Val.ClassOf(name: Global.Top)` - Class object reference

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Vals.scala:1-300]()

### Type

NIR types represent both value types and reference types, with additional information about nullability and exactness.

**Value Types** (`Type.ValueKind`):
- Primitives: `Bool`, `Char`, `Byte`, `Short`, `Int`, `Long`, `Float`, `Double`, `Size`
- Pointer: `Ptr`
- Aggregates: `ArrayValue(ty, n)`, `StructValue(tys)`

**Reference Types** (`Type.RefKind`):
- `Type.Ref(name: Global.Top, exact: Boolean, nullable: Boolean)` - Class reference
- `Type.Array(ty: Type, nullable: Boolean)` - Array reference
- `Type.Null` - Null type
- `Type.Unit` - Unit type

**Special Types** (`Type.SpecialKind`):
- `Type.Function(args: Seq[Type], ret: Type)` - Function signature
- `Type.Var(ty: Type)` - Mutable variable slot
- `Type.Vararg` - Varargs marker
- `Type.Nothing` - Bottom type

**Type Properties**:
- `exact = true` indicates the type is precisely known (not a subtype)
- `nullable = true` indicates the reference may be null
- Type normalization removes these annotations for equivalence checking

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Types.scala:1-320]()

## Naming and Attributes

### Global Names

```mermaid
graph LR
    Global["nir.Global<br/>(Name)"]
    
    Global --> None["Global.None"]
    Global --> Top["Global.Top<br/>Package/Class Name<br/>e.g., 'java.lang.String'"]
    Global --> Member["Global.Member<br/>Class Member<br/>owner: Global.Top<br/>sig: Sig"]
    
    Member --> Sig["nir.Sig<br/>(Signature)"]
    
    Sig --> Field["Sig.Field<br/>Field Name"]
    Sig --> Ctor["Sig.Ctor<br/>Constructor"]
    Sig --> Method["Sig.Method<br/>Method(name, types)"]
    Sig --> Extern["Sig.Extern<br/>@extern binding"]
    Sig --> Generated["Sig.Generated<br/>Compiler-generated"]
    
    style Global fill:#f9f9f9
    style Sig fill:#f9f9f9
```

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Globals.scala](), [nir/src/main/scala/scala/scalanative/nir/Sigs.scala]()

### Attributes

`nir.Attrs` is a bitset-like structure containing attributes for definitions:

| Attribute Category | Values | Purpose |
|-------------------|--------|---------|
| Inline hints | `MayInline`, `InlineHint`, `NoInline`, `AlwaysInline` | Control inlining decisions |
| Optimization | `UnOpt`, `NoOpt`, `DidOpt`, `BailOpt(msg)` | Track optimization state |
| Linkage | `Extern(blocking)`, `Link(name)`, `LinkCppRuntime` | External bindings |
| Modifiers | `Abstract`, `Volatile`, `Final`, `SafePublish` | Scala modifiers |
| Special | `Dyn`, `Stub`, `LinktimeResolved`, `UsesIntrinsic` | Special semantics |
| Alignment | `Alignment(size, group)` | Memory alignment |

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Attrs.scala:1-200]()

## Binary Serialization Format

NIR files use a custom binary format (`.nir` extension) with multi-section layout for efficient serialization and lazy deserialization.

### File Structure

```mermaid
graph TB
    File[".nir File"]
    
    File --> Header["Header Section<br/>Magic: 0x2e4e4952<br/>Compat: 6<br/>Revision: 11<br/>Section Offsets"]
    
    File --> Sections["Data Sections"]
    
    Sections --> Offsets["Offsets Section<br/>Global → Defn Offset Map"]
    Sections --> Strings["Strings Section<br/>Interned Strings"]
    Sections --> Positions["Positions Section<br/>Source Locations"]
    Sections --> Globals["Globals Section<br/>Interned Global Names"]
    Sections --> Types["Types Section<br/>Interned Type References"]
    Sections --> Vals["Vals Section<br/>Interned Value References"]
    Sections --> Insts["Insts Section<br/>Instruction Sequences"]
    Sections --> Defns["Defns Section<br/>Definition Bodies"]
    
    style File fill:#f9f9f9
    style Header fill:#f9f9f9
```

**Sources**: [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala:15-661](), [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala:30-515]()

### Serialization Features

**Interning**: Common data structures (strings, types, values, globals) are stored once in dedicated sections and referenced by offset index. This reduces file size and enables efficient deserialization.

**LEB128 Encoding**: Variable-length integer encoding is used for all integers, reducing file size for common small values:
- Unsigned integers: `putLebUnsignedInt`, `getLebUnsignedInt`
- Signed integers: `putLebSignedInt`, `getLebSignedInt`

**Lazy Deserialization**: The deserializer uses a cache to load sections on-demand:

```
private val cache = new mutable.LongMap[Any]
private def in[T](start: Int)(getT: => T): T = {
  val target = start + getLebUnsignedInt()
  cache.getOrElseUpdate(target, {
    val pos = buffer.position()
    buffer.position(target)
    try getT
    finally buffer.position(pos)
  }).asInstanceOf[T]
}
```

**Sources**: [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala:74-87](), [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala:663-754]()

### Tag System

Each NIR construct is identified by a unique byte tag during serialization. Tags are organized by category:

| Category | Tag Range | Examples |
|----------|-----------|----------|
| Attributes | 1-35 | `MayInlineAttr=1`, `ExternAttr=12`, `FinalAttr=28` |
| Binary Ops | 1-18 | `IaddBin=1`, `ImulBin=5`, `AndBin=16` |
| Comparison Ops | 1-16 | `IeqComp=1`, `SgtComp=7`, `FeqComp=11` |
| Conversion Ops | 1-14 | `TruncConv=1`, `SextConv=3`, `BitcastConv=12` |
| Definitions | 1-7 | `VarDefn=1`, `DefineDefn=4`, `ClassDefn=6` |
| Instructions | 1-10 | `LabelInst=1`, `LetInst=2`, `RetInst=4` |
| Operations | 1-40 | `CallOp=1`, `LoadOp=2`, `ClassallocOp=15` |
| Types | 1-30 | `BoolType=3`, `IntType=6`, `RefType=27` |
| Values | 1-20 | `TrueVal=1`, `IntVal=8`, `LocalVal=15` |

**Sources**: [nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala:1-240]()

## Versioning and Compatibility

NIR uses a two-level versioning system to manage format evolution:

### Version Numbers

```scala
object Versions {
  final val magic: Int = 0x2e4e4952  // '.NIR' in hex
  final val compat: Int = 6          // Compatibility level (major)
  final val revision: Int = 11       // Revision (minor)
  final val current: String = "0.5.x" // Release version
}
```

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Versions.scala:4-29]()

### Compatibility Rules

| Version Type | Meaning | Compatibility |
|--------------|---------|---------------|
| `compat` (major) | Breaking format change | Forward-compatible only within same compat level |
| `revision` (minor) | Any format change | Incremented for all changes, breaking or not |
| `current` | Public release version | Maps to compat.revision for artifact publishing |

**Forward Compatibility**: NIR emitted by compiler version `X.Y` can be read by compiler version `X.Z` where `Z > Y`, but not the other way around.

**Binary Version Calculation**:
```
0.x.y → 0.x      (For 0.x releases)
x.y.z → x        (For x.y releases where x > 0)
```

This ensures proper dependency resolution in the Scala ecosystem.

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Versions.scala:8-58](), [docs/conf.py:51-73]()

### Version Evolution Example

```
1.1 → 1.1 → 1.2 → 2.3
```

- `1.1 → 1.1`: No format change
- `1.1 → 1.2`: Non-breaking format change (forward-compatible)
- `1.2 → 2.3`: Breaking format change (requires recompilation)

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Versions.scala:15-22]()

## NIR in the Compilation Pipeline

```mermaid
graph LR
    subgraph "Frontend"
        ScalaSource["Scala Source<br/>.scala files"]
        Compiler["Scala Compiler<br/>2.12/2.13/3.x"]
        Plugin["nscplugin<br/>NirGenExpr<br/>NirGenStat<br/>NirGenType"]
        NIRFiles[".nir Files<br/>Serialized NIR"]
    end
    
    subgraph "Backend"
        Deserialize["BinaryDeserializer<br/>Lazy loading<br/>Section cache"]
        Reach["Reachability Analysis<br/>Dead code elimination"]
        Lower["Lower Transform<br/>Op.Classalloc → alloc<br/>Op.Method → vtable lookup"]
        Optimize["Interflow Optimizer"]
        Generate["Generate<br/>RTTI, Module Array<br/>Main entrypoint"]
        CodeGen["LLVM IR Generation"]
    end
    
    ScalaSource --> Compiler
    Compiler --> Plugin
    Plugin -->|"Defn.Define<br/>Defn.Class<br/>Defn.Module"| NIRFiles
    
    NIRFiles --> Deserialize
    Deserialize -->|"Seq[Defn]"| Reach
    Reach -->|"Seq[Defn]"| Lower
    Lower -->|"Seq[Defn]"| Optimize
    Optimize -->|"Seq[Defn]"| Generate
    Generate -->|"Seq[Defn]"| CodeGen
    
    style Plugin fill:#f9f9f9
    style Deserialize fill:#f9f9f9
    style Lower fill:#f9f9f9
```

**Sources**: [nscplugin/src/main/scala/scala/scalanative/nscplugin/](), [tools/src/main/scala/scala/scalanative/linker/Reach.scala:1-50](), [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:1-50](), [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:1-50]()

### High-Level to Low-Level Lowering

The `Lower` transform converts high-level NIR operations to low-level primitives suitable for LLVM code generation:

| High-Level Operation | Lowered To | Example |
|---------------------|------------|---------|
| `Op.Classalloc` | GC allocation + RTTI initialization | `GC.alloc` + store type pointer |
| `Op.Fieldload` | `Op.Elem` + `Op.Load` | Struct field access via GEP |
| `Op.Fieldstore` | `Op.Elem` + `Op.Store` | Struct field write via GEP |
| `Op.Method` | RTTI lookup + virtual table access | Load vtable, index by signature |
| `Op.Dynmethod` | Interface table lookup | Load itable, hash lookup |
| `Op.Module` | Thread-safe module initialization | Load cached instance or initialize |
| `Op.Arrayalloc` | GC allocation + header initialization | `GC.alloc_array` + length field |
| `Op.Arrayload` | Bounds check + `Op.Load` | Guard + array element access |
| `Op.Arraystore` | Bounds check + `Op.Store` | Guard + array element write |
| `Op.As` | Type check + conditional throw | `Op.Is` + `ClassCastException` |

The lowering process also inserts runtime checks:
- Null pointer checks for `Op.Fieldload`, `Op.Method`, etc.
- Array bounds checks for `Op.Arrayload` and `Op.Arraystore`
- Division by zero checks for integer division
- Class cast checks for `Op.As`

**Sources**: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:12-1500]()

## Transformation and Traversal

NIR provides the `Transform` trait for implementing custom AST transformations:

```scala
trait Transform {
  def onDefns(assembly: Seq[Defn]): Seq[Defn]
  def onDefn(defn: Defn): Defn
  def onInsts(insts: Seq[Inst]): Seq[Inst]
  def onInst(inst: Inst): Inst
  def onOp(op: Op): Op
  def onVal(value: Val): Val
  def onType(ty: Type): Type
  def onNext(next: Next): Next
}
```

Example transformations in the codebase:
- **Lower**: Converts high-level operations to low-level primitives ([tools/src/main/scala/scala/scalanative/codegen/Lower.scala:19-1500]())
- **Dead Code Elimination**: Removes unreachable instructions ([interflow/src/main/scala/scala/scalanative/interflow/UseDef.scala]())
- **Type Normalization**: Strips nullability/exactness annotations ([nir/src/main/scala/scala/scalanative/nir/Types.scala:258-266]())

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Transform.scala:1-150]()

## Debug Information

NIR captures debug information for source-level debugging:

```scala
case class DebugInfo(
  localNames: LocalNames,                    // Local → Name mapping
  lexicalScopes: Seq[LexicalScope]          // Scope hierarchy
)

case class LexicalScope(
  id: ScopeId,
  parent: ScopeId,
  srcPosition: SourcePosition
)
```

Each `Inst.Let` and `Inst.Label` is annotated with:
- `pos: SourcePosition` - Source file, line, and column
- `scopeId: ScopeId` - Lexical scope identifier

This enables:
- Stack traces with source locations
- Source-level debuggers (via DWARF in LLVM)
- Better error reporting during compilation

**Sources**: [nir/src/main/scala/scala/scalanative/nir/Defns.scala:30-50](), [nir/src/main/scala/scala/scalanative/nir/Insts.scala:1-80]()

---

# Page: Reachability Analysis and Linking

# Reachability Analysis and Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nir/src/main/scala/scala/scalanative/nir/Attrs.scala](nir/src/main/scala/scala/scalanative/nir/Attrs.scala)
- [nir/src/main/scala/scala/scalanative/nir/Ops.scala](nir/src/main/scala/scala/scalanative/nir/Ops.scala)
- [nir/src/main/scala/scala/scalanative/nir/Show.scala](nir/src/main/scala/scala/scalanative/nir/Show.scala)
- [nir/src/main/scala/scala/scalanative/nir/Transform.scala](nir/src/main/scala/scala/scalanative/nir/Transform.scala)
- [nir/src/main/scala/scala/scalanative/nir/Types.scala](nir/src/main/scala/scala/scalanative/nir/Types.scala)
- [nir/src/main/scala/scala/scalanative/nir/Vals.scala](nir/src/main/scala/scala/scalanative/nir/Vals.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala](nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Generate.scala](tools/src/main/scala/scala/scalanative/codegen/Generate.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Lower.scala](tools/src/main/scala/scala/scalanative/codegen/Lower.scala)
- [tools/src/main/scala/scala/scalanative/linker/Infos.scala](tools/src/main/scala/scala/scalanative/linker/Infos.scala)
- [tools/src/main/scala/scala/scalanative/linker/Reach.scala](tools/src/main/scala/scala/scalanative/linker/Reach.scala)

</details>



## Purpose and Scope

This page documents the reachability analysis phase of the Scala Native compiler pipeline, which performs dead code elimination and builds the final set of definitions to be compiled. Starting from application entry points, the reachability analyzer traverses the dependency graph to determine which classes, methods, and fields are actually used, eliminating unreachable code. This phase also resolves virtual method dispatch tables, handles reflective instantiation, and prepares module initialization sequences.

For information about the NIR format being analyzed, see [Native Intermediate Representation (NIR)](#3.2). For the subsequent lowering of reachable NIR to runtime-aware primitives, see [NIR Lowering and Runtime Integration](#3.4).

## Overview

The reachability analysis process takes serialized NIR definitions (`.nir` files) as input and produces a `ReachabilityAnalysis.Result` containing only the code and metadata needed for the final binary. This phase is critical for:

- **Dead code elimination**: Removing unused classes, methods, and fields
- **Virtual dispatch resolution**: Building vtables and itables for method calls
- **Module initialization ordering**: Determining which static initializers must run
- **Export handling**: Identifying symbols visible to external code
- **Reflection support**: Processing `@EnableReflectiveInstantiation` annotations

**Main Components**

```mermaid
graph TB
    NIRFiles[".nir Files"]
    Loader["ClassLoader<br/>(loads NIR by top-level name)"]
    Reach["Reach<br/>(main analysis)"]
    Infos["Info Hierarchy<br/>Class, Trait, Method, Field"]
    Result["ReachabilityAnalysis.Result<br/>(reachable definitions)"]
    
    NIRFiles --> Loader
    Loader --> Reach
    Reach --> Infos
    Reach --> Result
    
    Entries["Entry Points<br/>(main, exported methods)"]
    Todo["Work Queue<br/>(symbols to process)"]
    Done["Completed Set<br/>(processed symbols)"]
    
    Entries --> Reach
    Reach --> Todo
    Reach --> Done
```

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:1-100]()

## Data Structures

### Info Hierarchy

The reachability analyzer builds a hierarchy of `Info` structures representing metadata about program elements:

```mermaid
graph TB
    Info["Info<br/>(base trait)"]
    
    ScopeInfo["ScopeInfo<br/>(classes and traits)"]
    MemberInfo["MemberInfo<br/>(methods and fields)"]
    Unavailable["Unavailable<br/>(missing symbols)"]
    
    Class["Class<br/>• parent: Option[Class]<br/>• traits: Seq[Trait]<br/>• allocated: Boolean<br/>• responds: Map[Sig, Member]"]
    Trait["Trait<br/>• traits: Seq[Trait]<br/>• implementors: Set[Class]<br/>• responds: Map[Sig, Member]"]
    
    Method["Method<br/>• owner: Info<br/>• ty: Type.Function<br/>• insts: Array[Inst]"]
    Field["Field<br/>• owner: Info<br/>• isConst: Boolean<br/>• ty: Type<br/>• init: Val"]
    
    Info --> ScopeInfo
    Info --> MemberInfo
    Info --> Unavailable
    
    ScopeInfo --> Class
    ScopeInfo --> Trait
    
    MemberInfo --> Method
    MemberInfo --> Field
```

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Infos.scala:8-230]()

### Reach State

The `Reach` class maintains several mutable collections tracking analysis progress:

| Collection | Type | Purpose |
|------------|------|---------|
| `loaded` | `Map[Global.Top, Map[Global, Defn]]` | Loaded NIR definitions by top-level scope |
| `enqueued` | `Set[Global]` | Symbols added to work queue |
| `todo` | `List[Global]` | Work queue of symbols to process |
| `done` | `Map[Global, Defn]` | Fully processed definitions |
| `infos` | `Map[Global, Info]` | Metadata for all discovered symbols |
| `unreachable` | `Map[Global, UnreachableSymbol]` | Missing or unavailable symbols |
| `dynsigs` | `Set[Sig]` | Dynamic method signatures (reflection) |
| `dynimpls` | `Set[Global.Member]` | Implementations of dynamic methods |
| `dyncandidates` | `Map[Sig, Set[Global.Member]]` | Potential dynamic method candidates |

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:9-41]()

## Loading NIR Definitions

### Binary Deserialization

NIR definitions are loaded from `.nir` files using the `BinaryDeserializer`, which implements a multi-section binary format with lazy loading and interning:

```mermaid
graph LR
    NIRFile[".nir File"]
    Prelude["Prelude<br/>(header + offsets)"]
    Sections["Sections<br/>• strings<br/>• positions<br/>• globals<br/>• types<br/>• vals<br/>• insts<br/>• defns"]
    Cache["Cache<br/>(interned values)"]
    Defns["Seq[Defn]"]
    
    NIRFile --> Prelude
    Prelude --> Sections
    Sections --> Cache
    Cache --> Defns
```

The deserializer uses LEB128 encoding for integers and maintains a cache to avoid duplicating common values like types and globals. Each definition is deserialized on-demand by its offset.

**Sources**: [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala:30-72]()

### ClassLoader and Lookup

The `ClassLoader` interface (provided by the build configuration) loads NIR by top-level name:

```scala
def load(global: Global.Top): Option[Seq[Defn]]
```

The `Reach.lookup` method coordinates loading and caching:

```mermaid
graph TB
    Lookup["lookup(global)"]
    Loaded{"loaded.contains<br/>(global.top)?"}
    LoadNIR["loader.load<br/>(global.top)"]
    AddScope["Add scope to<br/>loaded map"]
    GetDefn["Get definition<br/>from scope"]
    Missing["addMissing<br/>(global)"]
    
    Lookup --> Loaded
    Loaded -->|No| LoadNIR
    LoadNIR --> AddScope
    Loaded -->|Yes| GetDefn
    AddScope --> GetDefn
    GetDefn -->|Not found| Missing
    GetDefn -->|Found| Return["return Defn"]
```

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:129-156]()

## Reachability Analysis Algorithm

### Entry Points

Analysis begins from entry points, which include:

1. **Main method** (for applications): User-specified main class
2. **Exported methods**: Methods annotated with `@exported`
3. **Static initializers** (`<clinit>`): For classes with entry points
4. **Injected definitions**: Runtime-required symbols

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:53-69]()

### Work Queue Processing

The core algorithm uses a work queue pattern:

```mermaid
graph TB
    Start["Start with entries"]
    Process["process()"]
    TodoEmpty{"todo.isEmpty?"}
    GetNext["name = todo.head<br/>todo = todo.tail"]
    AlreadyDone{"done.contains<br/>(name)?"}
    ReachDefn["reachDefn(name)"]
    ProcessNext["Continue loop"]
    Complete["Complete"]
    
    Start --> Process
    Process --> TodoEmpty
    TodoEmpty -->|Yes| Complete
    TodoEmpty -->|No| GetNext
    GetNext --> AlreadyDone
    AlreadyDone -->|Yes| ProcessNext
    AlreadyDone -->|No| ReachDefn
    ReachDefn --> ProcessNext
    ProcessNext --> TodoEmpty
```

The `reachDefn` method processes a single definition, extracting all referenced symbols and adding them to the work queue.

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:158-196]()

### Definition Processing

Each definition type is processed differently:

```mermaid
graph LR
    Defn["Defn"]
    
    Var["Var<br/>• Create Field info<br/>• Reach type<br/>• Reach init value"]
    Const["Const<br/>• Create Field info<br/>• Reach type<br/>• Reach init value"]
    Declare["Declare<br/>• Create Method info<br/>• Reach type"]
    Define["Define<br/>• Create Method info<br/>• Reach type<br/>• Reach instructions"]
    Trait["Trait<br/>• Create Trait info<br/>• Register subtraits<br/>• Initialize responds map"]
    Class["Class<br/>• Create Class info<br/>• Register subclasses<br/>• Initialize responds map"]
    Module["Module<br/>• Create Class info (isModule=true)<br/>• Register subclasses"]
    
    Defn --> Var
    Defn --> Const
    Defn --> Declare
    Defn --> Define
    Defn --> Trait
    Defn --> Class
    Defn --> Module
```

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:212-679]()

### Instruction Traversal

For `Defn.Define` (method implementations), the analyzer traverses all instructions to find referenced symbols:

```mermaid
graph TB
    Insts["Instructions"]
    
    ReachInst["reachInst(inst)"]
    ReachOp["reachOp(op)"]
    ReachVal["reachVal(val)"]
    ReachType["reachType(ty)"]
    ReachGlobal["reachGlobal(global)"]
    
    Insts --> ReachInst
    ReachInst --> ReachOp
    ReachOp --> ReachVal
    ReachVal --> ReachType
    ReachVal --> ReachGlobal
    ReachType --> ReachGlobal
    
    AddToQueue["Add to todo queue"]
    ReachGlobal --> AddToQueue
```

**Key operations processed**:
- `Op.Call`: Reaches function pointer and arguments
- `Op.Classalloc`: Triggers class allocation, reaching constructor
- `Op.Method`/`Op.Dynmethod`: Records virtual/dynamic method call
- `Op.Module`: Reaches module loader
- `Op.Fieldload`/`Op.Fieldstore`: Reaches field definition
- `Op.As`/`Op.Is`: Reaches type for casting checks

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:730-865]()

## Class and Trait Hierarchy

### Linearization

Each `ScopeInfo` (class or trait) maintains a linearized sequence of all parent scopes, used for method resolution:

```scala
lazy val linearized: Seq[ScopeInfo] = {
  // Depth-first traversal: self, traits (reverse), parent
  // Then remove duplicates, keeping last occurrence
}
```

For example, given:
```
class C extends B with T1 with T2
class B extends A with T0
trait T1 extends T3
trait T2
```

Linearization of `C`: `[C, T2, T1, T3, B, T0, A, Object]`

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Infos.scala:29-56]()

### Subclass/Subtrait Registration

When a `Class` or `Trait` info is created, it registers itself with all parent scopes:

```mermaid
graph TB
    NewInfo["newInfo(info)"]
    
    RegisterTraits["For each parent trait:<br/>• Add to trait.subtraits<br/>• Add to trait.implementors<br/>(if Class)"]
    
    RegisterClasses["For each parent class:<br/>• Add to class.subclasses<br/>• Add to class.implementors"]
    
    InitResponds["Initialize responds map:<br/>• Copy parent.responds<br/>• Add own method overrides"]
    
    NewInfo --> RegisterTraits
    NewInfo --> RegisterClasses
    NewInfo --> InitResponds
```

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:337-426]()

## Virtual Method Resolution

### Responds Map

Each `Class` maintains a `responds` map from method signatures to implementations:

```scala
val responds: mutable.Map[Sig, Global.Member]
```

This map is initialized by:
1. Copying parent class's `responds` map
2. Adding/overriding entries for methods defined in this class
3. For traits, tracking default implementations

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Infos.scala:19-20](), [tools/src/main/scala/scala/scalanative/linker/Reach.scala:390-422]()

### Allocation and Method Resolution

When a class is allocated (via `Op.Classalloc`), all virtual method calls on that class become reachable:

```mermaid
graph TB
    Alloc["reachAllocation(cls)"]
    CheckAllocated{"cls.allocated?"}
    MarkAllocated["cls.allocated = true"]
    
    CollectCalls["Collect all calls:<br/>• cls.calls<br/>• parent.calls<br/>• trait.calls"]
    
    ForEachCall["For each sig in calls"]
    Resolve["Resolve sig:<br/>responds.get(sig) or<br/>defaultResponds.get(sig)"]
    ReachImpl["reachGlobal(impl)"]
    
    Alloc --> CheckAllocated
    CheckAllocated -->|Already allocated| Return["Increment allocations<br/>return"]
    CheckAllocated -->|First allocation| MarkAllocated
    MarkAllocated --> CollectCalls
    CollectCalls --> ForEachCall
    ForEachCall --> Resolve
    Resolve --> ReachImpl
```

Virtual method calls are recorded via `Op.Method`:

```scala
case Op.Method(obj, sig) =>
  val ScopeRef(scope) = obj.ty
  scope.calls += sig
```

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:428-489](), [tools/src/main/scala/scala/scalanative/linker/Reach.scala:736-748]()

### Trait Method Resolution (ITable)

Traits use interface tables (ITables) for method dispatch. The analyzer tracks:

```scala
class Trait {
  val implementors: mutable.SortedSet[Class] // Classes implementing this trait
  val subtraits: mutable.Set[Trait]          // Sub-traits
  val responds: mutable.Map[Sig, Member]     // Default implementations
}
```

When a trait method is called:
1. Find all allocated classes implementing the trait
2. For each class, resolve the method signature
3. Reach the resolved implementation

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Infos.scala:71-103]()

## Dynamic Method Handling

### Reflective Instantiation

Classes annotated with `@EnableReflectiveInstantiation` can be instantiated reflectively. The compiler plugin generates:
- A special signature for each reflective method
- Stubs that dispatch to actual implementations

During reachability:

```mermaid
graph TB
    DynSig["dynsigs: Set[Sig]<br/>(known dynamic signatures)"]
    Candidates["dyncandidates:<br/>Map[Sig, Set[Member]]<br/>(potential implementations)"]
    DynImpls["dynimpls: Set[Member]<br/>(reachable implementations)"]
    
    ClassAlloc["Class allocated"]
    CheckSig{"sig in dynsigs?"}
    AddCandidate["Add to candidates"]
    AddImpl["Add to dynimpls<br/>reachGlobal(impl)"]
    
    ClassAlloc --> CheckSig
    CheckSig -->|No| AddCandidate
    CheckSig -->|Yes| AddImpl
    
    AddCandidate --> Candidates
    AddImpl --> DynImpls
```

When a dynamic signature becomes known (e.g., through reflection API usage), all candidates are promoted to implementations and reached.

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:32-34](), [tools/src/main/scala/scala/scalanative/linker/Reach.scala:466-488]()

### Proxy Signatures

Reflective methods use proxy signatures:

```scala
val sig: Sig = methodSig.toProxy  // Converts to _proxy version
```

These are matched against implementations during allocation.

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:467-479]()

## Module Initialization and Exports

### Module Loading

Scala objects (modules) require special handling:

```scala
Op.Module(name) => reachGlobal(name.member(Sig.Generated("load")))
```

The `Generate` phase later creates module loader functions that:
1. Check if module already initialized
2. Allocate module instance if needed
3. Call module constructor
4. Store in global module array

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:748-750](), [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:194-335]()

### Static Initializers

Static initializers (`<clinit>`) are reached for:
1. Entry point classes
2. Classes with `@exported` methods (if not building an application)

```scala
def reachClinit(clsName: Global.Top): Unit = {
  reachGlobalNow(clsName)
  val clinit = clsName.member(Sig.Clinit)
  if (loaded(clsName).contains(clinit)) {
    reachGlobal(clinit)
  }
}
```

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:281-291]()

### Exported Symbols

Methods marked with `@exported` (or `@extern`) are reached as entry points:

```scala
def reachExported(name: Global.Top): Unit = {
  for {
    cls <- infos.get(name).collect { case info: ScopeInfo => info }
    defns <- loaded.get(cls.name)
    (name, defn) <- defns
  } if (isExported(defn)) {
    reachGlobal(name)
    exports += name
  }
}
```

Exported methods are included in the final `entries` list.

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:293-311]()

## Delayed Method Resolution

Some method resolutions are deferred until after the initial traversal:

```scala
private val delayedMethods = mutable.Set.empty[DelayedMethod]
```

Methods are delayed when:
- A trait method is called but no implementors have been allocated yet
- A class method is called but the class hasn't been allocated

After the main work queue empties, `processDelayed()` resolves or reports these:

```mermaid
graph TB
    ProcessDelayed["processDelayed()"]
    CheckEmpty{"delayedMethods<br/>.isEmpty?"}
    ForEach["For each delayed method"]
    
    CheckAlloc{"Owner or implementor<br/>allocated?"}
    Targets["targets = info.targets(sig)"]
    TargetsEmpty{"targets.isEmpty<br/>&& allocated?"}
    
    AddMissing["addMissing(symbol)"]
    ReachTargets["todo ++= targets"]
    Process["process()"]
    Recurse["processDelayed()<br/>(recursive)"]
    
    ProcessDelayed --> CheckEmpty
    CheckEmpty -->|Yes| Done["Done"]
    CheckEmpty -->|No| ForEach
    ForEach --> CheckAlloc
    CheckAlloc -->|No| AddMissing
    CheckAlloc -->|Yes| Targets
    Targets --> TargetsEmpty
    TargetsEmpty -->|Yes| AddMissing
    TargetsEmpty -->|No| ReachTargets
    ReachTargets --> Process
    Process --> Recurse
```

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:36-41](), [tools/src/main/scala/scala/scalanative/linker/Reach.scala:167-196]()

## Cleanup and Output

### Cleanup Phase

After reachability analysis completes, unreachable methods are removed from response maps:

```scala
def cleanup(): Unit = {
  infos.foreach {
    case (_, cls: Class) =>
      cls.responds.filterInPlace { (sig, name) =>
        done.contains(name)
      }
      cls.defaultResponds.filterInPlace { (sig, name) =>
        done.contains(name)
      }
    case _ => ()
  }
}
```

This ensures that vtables and itables only contain reachable methods.

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:102-127]()

### Result Structure

The analysis produces a `ReachabilityAnalysis.Result` containing:

```scala
class Result(
  val infos: Map[Global, Info],                // All reachable type metadata
  val entries: Seq[Global],                    // Entry points + exports
  val links: Seq[Attr.Link],                   // Native library links
  val linkCppRuntime: Boolean,                 // Whether to link C++ runtime
  val preprocessorDefinitions: Seq[Attr.Define], // -D defines
  val defns: Seq[Defn],                        // All reachable definitions
  val dynsigs: Seq[Sig],                       // Dynamic method signatures
  val dynimpls: Seq[Global.Member],            // Dynamic implementations
  val resolvedVals: Map[String, Val],          // Link-time resolved values
  val foundServiceProviders: FoundServiceProviders // ServiceLoader data
)
```

Or a `ReachabilityAnalysis.Failure` containing:

```scala
class Failure(
  val defns: Seq[Defn],                        // Definitions that were reached
  val unreachable: Seq[UnreachableSymbol],     // Missing/unavailable symbols
  val unsupportedFeatures: Seq[UnsupportedFeature], // Unsupported API usage
  val foundServiceProviders: FoundServiceProviders
)
```

**Sources**: [tools/src/main/scala/scala/scalanative/linker/Infos.scala:238-256](), [tools/src/main/scala/scala/scalanative/linker/Reach.scala:71-100]()

## Reachability Graph Example

Consider this simple program:

```scala
@main def myApp(): Unit = {
  val x = new MyClass(42)
  x.greet()
}

class MyClass(val n: Int) {
  def greet(): Unit = println(s"Hello $n")
  def unused(): Unit = println("Never called")
}
```

**Reachability flow**:

```mermaid
graph TB
    Entry["Entry: myApp$package$.main"]
    MyClassAlloc["Op.Classalloc: MyClass"]
    MyClassCtor["MyClass.<init>"]
    GreetCall["Op.Method: greet"]
    GreetImpl["MyClass.greet"]
    PrintlnCall["println"]
    StringOps["String operations"]
    
    Entry --> MyClassAlloc
    MyClassAlloc --> MyClassCtor
    Entry --> GreetCall
    GreetCall --> GreetImpl
    GreetImpl --> PrintlnCall
    GreetImpl --> StringOps
    
    UnusedMethod["MyClass.unused<br/>(NEVER REACHED)"]
    
    style UnusedMethod fill:#f9f9f9,stroke:#999,stroke-dasharray: 5 5
```

The `unused()` method is never reached and will not appear in the final binary.

**Sources**: Based on algorithm in [tools/src/main/scala/scala/scalanative/linker/Reach.scala:158-236]()

## Performance Considerations

The reachability analyzer uses several optimizations:

1. **Interned NIR values**: Types, globals, and other common values are cached during deserialization to reduce memory usage
2. **Lazy loading**: NIR files are only loaded when their top-level scope is first referenced
3. **Mutable collections**: Work queues and metadata maps use mutable collections to avoid allocation overhead
4. **Single-pass traversal**: Most definitions are processed exactly once
5. **Early exit on duplication**: `enqueued` set prevents re-adding symbols to the work queue

**Memory layout**: The main memory consumers are:
- `loaded`: Full NIR definitions for all referenced scopes
- `infos`: Metadata structures (much smaller than full definitions)
- `done`: Final reachable definitions (subset of `loaded`)

**Sources**: [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala:74-87](), [tools/src/main/scala/scala/scalanative/linker/Reach.scala:313-335]()

---

# Page: NIR Lowering and Runtime Integration

# NIR Lowering and Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nir/src/main/scala/scala/scalanative/nir/Attrs.scala](nir/src/main/scala/scala/scalanative/nir/Attrs.scala)
- [nir/src/main/scala/scala/scalanative/nir/Ops.scala](nir/src/main/scala/scala/scalanative/nir/Ops.scala)
- [nir/src/main/scala/scala/scalanative/nir/Show.scala](nir/src/main/scala/scala/scalanative/nir/Show.scala)
- [nir/src/main/scala/scala/scalanative/nir/Transform.scala](nir/src/main/scala/scala/scalanative/nir/Transform.scala)
- [nir/src/main/scala/scala/scalanative/nir/Types.scala](nir/src/main/scala/scala/scalanative/nir/Types.scala)
- [nir/src/main/scala/scala/scalanative/nir/Vals.scala](nir/src/main/scala/scala/scalanative/nir/Vals.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala](nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Generate.scala](tools/src/main/scala/scala/scalanative/codegen/Generate.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Lower.scala](tools/src/main/scala/scala/scalanative/codegen/Lower.scala)
- [tools/src/main/scala/scala/scalanative/linker/Infos.scala](tools/src/main/scala/scala/scalanative/linker/Infos.scala)
- [tools/src/main/scala/scala/scalanative/linker/Reach.scala](tools/src/main/scala/scala/scalanative/linker/Reach.scala)

</details>



## Purpose and Scope

This document describes the Lower transform in Scala Native, which converts high-level NIR operations into runtime-aware primitives. The Lower transform is implemented in [tools/src/main/scala/scala/scalanative/codegen/Lower.scala]() and serves as the bridge between the optimized NIR representation and the final code generation phase. This transformation is responsible for:

- Converting high-level operations (field access, method dispatch, array operations) to low-level memory operations
- Inserting runtime safety checks (null pointer, bounds checks, division by zero)
- Integrating with garbage collection (GC yield points, memory fences)
- Setting up exception handling (slow paths for runtime errors)
- Adding stack overflow protection for recursive methods

For the NIR format itself, see page 3.2, and for the code generation phase that follows lowering, see page 3.5.

## Overview of the Lower Transform

**Lower Transform Architecture**

```mermaid
flowchart TB
    InputNIR["Input: Optimized NIR<br/>(from Interflow)"] --> LowerApply["Lower.apply()"]
    
    LowerApply --> Impl["Lower.Impl"]
    
    Impl --> OnDefns["onDefns()"]
    OnDefns --> OnInsts["onInsts()"]
    
    OnInsts --> Phase1["Phase 1: Setup<br/>- Stack overflow checks<br/>- Exception handlers<br/>- Fresh name generation"]
    
    Phase1 --> Phase2["Phase 2: Transform<br/>- genLet() / genOp()<br/>- Convert high-level ops"]
    
    Phase2 --> Phase3["Phase 3: Guards<br/>- genGuardNotNull()<br/>- genGuardInBounds()"]
    
    Phase3 --> Phase4["Phase 4: Slow Paths<br/>- genNullPointerSlowPath()<br/>- genDivisionByZeroSlowPath()<br/>- genClassCastSlowPath()"]
    
    Phase4 --> DCE["Phase 5: Dead Code<br/>Elimination"]
    
    DCE --> OutputNIR["Output: Lowered NIR<br/>(to Generate phase)"]
    
    RuntimeIntegration["Runtime Integration"] -.-> Phase1
    RuntimeIntegration -.-> Phase2
    RuntimeIntegration -.-> Phase3
    
    GCThreading["GC & Threading<br/>- genGCYieldpoint()<br/>- Memory fences"] -.-> Phase2
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:12-331]()

## Lower Transform Implementation

The `Lower` object and its internal `Impl` class implement the complete lowering transformation. The implementation maintains several pieces of state throughout the transformation.

**Lower.Impl Class Structure**

```mermaid
classDiagram
    class Lower {
        +apply(defns: Seq[nir.Defn]): Seq[nir.Defn]
    }
    
    class Impl {
        -fresh: ScopedVar[nir.Fresh]
        -unwindHandler: ScopedVar[Option[nir.Local]]
        -currentDefn: ScopedVar[nir.Defn.Define]
        -currentDefnGraph: ScopedVar[Graph]
        -intrinsicMethods: ScopedVar[Map]
        -blockInfo: Map[Block, BlockInfo]
        -nullPointerSlowPath: Map
        -divisionByZeroSlowPath: Map
        -classCastSlowPath: Map
        -unreachableSlowPath: Map
        -outOfBoundsSlowPath: Map
        -noSuchMethodSlowPath: Map
        +onDefns(defns)
        +onInsts(insts)
        +genLet(buf, n, op)
        +genOp(buf, n, op)
        +genGuardNotNull(buf, obj)
        +genGuardInBounds(buf, idx, len)
        +genFieldElemOp(buf, obj, name)
        +genMethodOp(buf, n, op)
        +genDynmethodOp(buf, n, op)
        +genArrayallocOp(buf, n, op)
        +genClassallocOp(buf, n, op)
    }
    
    class BlockInfo {
        +nullGuardedVals: Set[nir.Val]
    }
    
    Lower --> Impl
    Impl --> BlockInfo
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:19-101]()

## Transformation Pipeline

The Lower transform processes each NIR definition through a series of stages:

### Stage 1: Definition Processing

The `onDefns()` method filters and processes definitions:

```mermaid
flowchart LR
    Input["Input Defns"] --> Filter{Filter Type}
    Filter -->|"Class/Module/Trait"| Skip["Skip"]
    Filter -->|"Declare (non-extern)"| Skip
    Filter -->|"Var (non-extern)"| Skip
    Filter -->|"Other"| Process["onDefn()"]
    Process --> Output["Lowered Defn"]
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:108-123]()

### Stage 2: Instruction Setup

For each `Defn.Define`, the `onInsts()` method sets up the instruction transformation environment:

1. **Stack Overflow Checks**: Added at method entry for recursive methods (Unix only)
2. **Exception Handler Labels**: Created for each unwind point
3. **Variable Initialization**: `Op.Var` converted to `Op.Stackalloc`
4. **Null Guards**: Added for `this` parameter if used

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:169-220]()

### Stage 3: High-Level to Runtime-Aware Transformations

The core of the Lower transform is in `genOp()`, which converts high-level NIR operations to runtime-aware primitives:

**Operation Transformation Mapping**

| High-Level NIR Operation | Lowered Form | Key Methods |
|--------------------------|--------------|-------------|
| `Op.Field` | Pointer to field (via `Op.Elem` with layout indices) | `genFieldElemOp()` |
| `Op.Fieldload` | Memory load with null check and memory fence | `genFieldloadOp()` |
| `Op.Fieldstore` | Memory store with null check and memory fence | `genFieldstoreOp()` |
| `Op.Method` | Virtual method lookup via vtable | `genMethodOp()` |
| `Op.Dynmethod` | Dynamic method lookup via itable | `genDynmethodOp()` |
| `Op.Module` | Module load with thread-safe initialization | `genModuleOp()` |
| `Op.Classalloc` | GC allocation with RTTI initialization | `genClassallocOp()` |
| `Op.Arrayalloc` | GC array allocation with bounds | `genArrayallocOp()` |
| `Op.Arrayload` | Bounds-checked array element load | `genArrayloadOp()` |
| `Op.Arraystore` | Bounds-checked array element store | `genArraystoreOp()` |
| `Op.Arraylength` | Extract length field from array header | `genArraylengthOp()` |
| `Op.Is` | Runtime type check via RTTI | `genIsOp()` |
| `Op.As` | Runtime type cast with check | `genAsOp()` |
| `Op.Box` | Box primitive to heap object | `genBoxOp()` |
| `Op.Unbox` | Unbox heap object to primitive | `genUnboxOp()` |

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:543-615]()

#### Field Access Lowering

Field operations are lowered to memory operations using layout information from `meta.layout()`:

```mermaid
flowchart TB
    FieldOp["Op.Fieldload(ty, obj, name)"]
    
    FieldOp --> GetLayout["meta.layout(cls)"]
    GetLayout --> GetIndex["layout.index(field)"]
    GetIndex --> GenElem["Op.Elem with field offset"]
    GenElem --> NullCheck["genGuardNotNull(obj)"]
    NullCheck --> Fence{Final Field?}
    Fence -->|Yes| AcquireFence["fence(Acquire)"]
    Fence -->|No| LoadOp["Op.Load(ty, elem)"]
    AcquireFence --> LoadOp
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:664-707]()

#### Method Dispatch Lowering

Virtual method calls are lowered to vtable lookups:

```mermaid
flowchart TB
    MethodOp["Op.Method(obj, sig)"]
    
    MethodOp --> GetRTTI["Load RTTI pointer from obj"]
    GetRTTI --> GetVTable["Extract vtable from RTTI<br/>(ClassRttiVtablePath)"]
    GetVTable --> GetIndex["Calculate method index<br/>from signature"]
    GetIndex --> LoadMethod["Load method pointer<br/>from vtable[index]"]
    LoadMethod --> Result["Val.Local with<br/>function pointer"]
```

For interface methods (`Op.Dynmethod`), the lowering uses itable lookup:

```mermaid
flowchart TB
    DynOp["Op.Dynmethod(obj, sig)"]
    
    DynOp --> GetRTTI["Load RTTI pointer"]
    GetRTTI --> GetITableSize["Load itable size<br/>(ClassRttiITableSizePath)"]
    GetITableSize --> FastPath{Fast itable?}
    
    FastPath -->|Yes| FastLookup["genItableFastLookup()<br/>Hash-based lookup"]
    FastPath -->|No| SlowPath["Binary search<br/>in itable"]
    
    FastLookup --> ExtractMethod["Extract method pointer<br/>from ITableEntry"]
    SlowPath --> ExtractMethod
    ExtractMethod --> Result["Function pointer"]
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:907-956]()

## Runtime Check Insertion

The Lower transform inserts runtime safety checks as guard conditions with fast and slow paths.

### Null Pointer Guards

The `genGuardNotNull()` method inserts null checks before dereferencing:

**Null Check Insertion Logic**

```mermaid
flowchart TB
    Start["genGuardNotNull(obj)"]
    Start --> CheckNullable{Type is<br/>non-nullable?}
    CheckNullable -->|Yes| Skip["Skip check"]
    CheckNullable -->|No| CheckGuarded{Already<br/>guarded?}
    
    CheckGuarded -->|Yes| Skip
    CheckGuarded -->|No| MarkGuarded["blockInfo.nullGuardedVals += obj"]
    
    MarkGuarded --> GenComp["comp(Ine, obj, Null)"]
    GenComp --> GenBranch["branch(cond, notNullL, isNullL)"]
    GenBranch --> FastPath["label(notNullL)<br/>Continue execution"]
    GenBranch --> SlowPath["Defer to<br/>nullPointerSlowPath"]
```

The null guard optimization tracks which values have already been checked in the current block and its predecessors, avoiding redundant checks. The `isNullGuarded()` method performs a recursive search through the control flow graph.

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:618-640](), [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:62-82]()

### Array Bounds Guards

The `genGuardInBounds()` method inserts bounds checks for array access:

```mermaid
flowchart TB
    Start["genGuardInBounds(idx, len)"]
    Start --> CheckGE["comp(Sge, idx, 0)"]
    CheckGE --> CheckLT["comp(Slt, idx, len)"]
    CheckLT --> And["bin(And, gt0, ltLen)"]
    And --> Branch["branch(inBounds,<br/>inBoundsL, outOfBoundsL)"]
    Branch --> FastPath["label(inBoundsL)<br/>Continue"]
    Branch --> SlowPath["Jump to<br/>outOfBoundsSlowPath<br/>with (idx, len)"]
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:642-662]()

### Division by Zero Guards

For division and modulo operations, guards are inserted in `genBinOp()`:

```mermaid
flowchart TB
    BinOp["Op.Bin(Sdiv/Udiv/Srem/Urem)"]
    BinOp --> CheckZero{Divisor is<br/>zero constant?}
    CheckZero -->|Yes| GenSlowPath["Jump to<br/>divisionByZeroSlowPath"]
    CheckZero -->|No| CheckNonZero{Divisor is<br/>non-zero constant?}
    CheckNonZero -->|Yes| GenOp["Generate operation<br/>without check"]
    CheckNonZero -->|No| InsertCheck["Insert runtime check:<br/>comp(Ine, divisor, 0)"]
    InsertCheck --> GenBranch["branch(notZero,<br/>normalL, zeroL)"]
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:1097-1171]()

### Type Cast Guards

Type casts (`Op.As`) are lowered with runtime type checks via `genAsOp()`:

```mermaid
flowchart TB
    AsOp["Op.As(ty, obj)"]
    AsOp --> CheckNull{obj == null?}
    CheckNull -->|Yes| ReturnNull["Return null"]
    CheckNull -->|No| GenIs["Generate Op.Is check"]
    GenIs --> Branch{Is check<br/>passes?}
    Branch -->|Yes| ReturnObj["Return obj"]
    Branch -->|No| SlowPath["Jump to<br/>classCastSlowPath<br/>with (fromTy, toTy)"]
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:1314-1376]()

## Exception Handling and Slow Paths

The Lower transform generates "slow path" labels for runtime exceptions. Each type of runtime check jumps to a shared slow path that throws the appropriate exception.

**Exception Slow Path Generation**

| Slow Path | Method | Runtime Function Called | Arguments |
|-----------|--------|-------------------------|-----------|
| Null Pointer | `genNullPointerSlowPath()` | `throwNullPointer` | `Null` |
| Division by Zero | `genDivisionByZeroSlowPath()` | `throwDivisionByZero` | `Null` |
| Class Cast | `genClassCastSlowPath()` | `throwClassCast` | `fromty, toty` |
| Out of Bounds | `genOutOfBoundsSlowPath()` | `throwOutOfBounds` | `idx, len` |
| Unreachable | `genUnreachableSlowPath()` | `throwUndefined` | `Null` |
| No Such Method | `genNoSuchMethodSlowPath()` | `throwNoSuchMethod` | `sig` |

Each slow path method follows a similar pattern:

```mermaid
flowchart LR
    SlowPathLabel["label(slowPath, params)"]
    SlowPathLabel --> CallThrow["call(throw*, args)"]
    CallThrow --> Unreachable["unreachable(Next.None)"]
```

The slow paths are cached per unwind handler to avoid duplicating exception handling code for the same exception type in the same exception scope.

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:371-497]()

## GC and Threading Integration

The Lower transform integrates with the garbage collector and threading system through several mechanisms.

### GC Yield Points

For cooperative garbage collection (Immix and Commix), the transform inserts yield points where the GC can safely pause execution:

**GC Yield Point Insertion**

```mermaid
flowchart TB
    CheckEnabled{GC is<br/>Immix/Commix<br/>+ multithreading?}
    CheckEnabled -->|No| Skip["Skip yield points"]
    CheckEnabled -->|Yes| CheckDefn{Method may<br/>contain loops?}
    
    CheckDefn -->|No| Skip
    CheckDefn -->|Yes| InsertYield["Insert yield points"]
    
    InsertYield --> MethodEntry["Before backward jumps<br/>(loop backedges)"]
    InsertYield --> BeforeReturn["Before method return"]
    
    MethodEntry --> GenCall["call(GCYield, Nil)"]
    BeforeReturn --> GenCall
```

The `shouldGenerateGCYieldPoints()` method determines if a method needs yield points based on:
- GC type (Immix or Commix only)
- Multithreading is enabled
- Method has loops (detected by backward jumps)
- Method is not a trivial accessor

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:865-905]()

### Memory Fences for Final Fields

When final field semantics are enabled, the Lower transform inserts memory fences to ensure proper publication:

**Final Field Memory Ordering**

```mermaid
flowchart TB
    FieldLoad["Op.Fieldload"]
    FieldLoad --> CheckFinal{Field is<br/>@final?}
    CheckFinal -->|No| NormalLoad["Op.Load(Unordered)"]
    CheckFinal -->|Yes| AcquireFence["fence(Acquire)"]
    AcquireFence --> NormalLoad
    
    FieldStore["Op.Fieldstore"]
    FieldStore --> CheckFinalStore{Field is<br/>@final?}
    CheckFinalStore -->|No| NormalStore["Op.Store(Unordered)"]
    CheckFinalStore -->|Yes| DeferToReturn["Release fence<br/>at constructor return"]
    
    CtorReturn["Inst.Ret in constructor<br/>with final fields"]
    CtorReturn --> ReleaseFence["fence(Release)"]
    ReleaseFence --> Return["ret value"]
```

The fence ordering ensures:
- **Acquire fence before reading**: Sees all writes that happened before the final field was set
- **Release fence after writing**: Ensures all final field writes are visible to other threads

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:694-703](), [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:245-257]()

### Volatile Field Memory Ordering

Volatile fields use `SeqCst` (sequentially consistent) memory ordering:

```mermaid
flowchart LR
    VolatileLoad["Volatile Fieldload"]
    VolatileLoad --> LoadSeqCst["Op.Load(ty, ptr,<br/>Some(SeqCst))"]
    
    VolatileStore["Volatile Fieldstore"]
    VolatileStore --> StoreSeqCst["Op.Store(ty, ptr, val,<br/>Some(SeqCst))"]
```

For boolean volatile fields, the load/store is converted to byte operations since LLVM doesn't support synchronization on booleans.

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:695-697](), [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:740-828]()

### Stack Overflow Protection

On Unix platforms, the Lower transform adds stack overflow checks to self-recursive methods:

**Stack Overflow Check Logic**

```mermaid
flowchart TB
    CheckPlatform{Platform is<br/>Windows?}
    CheckPlatform -->|Yes| SkipBuiltin["Use built-in<br/>mechanism"]
    CheckPlatform -->|No| CheckRecursive{Method is<br/>self-recursive?}
    
    CheckRecursive -->|No| Skip["Skip check"]
    CheckRecursive -->|Yes| CheckIgnore{In ignore<br/>list?}
    
    CheckIgnore -->|Yes| Skip
    CheckIgnore -->|No| InsertCheck["Insert check at<br/>method entry"]
    
    InsertCheck --> CallGuard["call(CheckStackOverflowGuards)"]
```

The ignore list excludes performance-critical methods in:
- `scala.scalanative.runtime.package`
- `scala.scalanative.runtime.monitor.*`
- `scala.scalanative.unsafe.*`
- Core classes like `Object`, `String`, `StringBuilder`

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:842-862](), [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:176-181]()

### Thread State Management for Extern Calls

When calling external (blocking) functions, the transform switches thread state to allow GC to proceed:

```mermaid
flowchart TB
    ExternCall["Call to extern<br/>blocking function"]
    ExternCall --> SetUnmanaged["call(GCSetMutatorThreadState, 1)<br/>Mark as unmanaged"]
    SetUnmanaged --> ActualCall["call(extern_function, args)"]
    ActualCall --> SetManaged["call(GCSetMutatorThreadState, 0)<br/>Mark as managed"]
    SetManaged --> Continue["Continue execution"]
```

This allows the GC to know which threads are in native code and won't interfere with GC operations.

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:1004-1060]()

## Code Generation

After lowering, the code generation phase produces the final structures needed for LLVM IR generation. This is implemented in the `Generate` class.

### Key Components of Code Generation

```mermaid
classDiagram
    class Generate {
        +apply(entry: Option[nir.Global.Top], defns: Seq[nir.Defn]): Seq[nir.Defn]
    }
    
    class Impl {
        -buf: UnrolledBuffer[nir.Defn]
        +generate(): Seq[nir.Defn]
        +genDefnsExcludingGenerated()
        +genInjects()
        +genClassMetadata()
        +genTraitMetadata()
        +genModuleAccessors()
        +genModuleArray()
        +genMain(entry: nir.Global.Top)
        +genLibraryInit()
    }
    
    Generate --> Impl
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:15-24]()

### Class and Trait Metadata Generation

The code generation process creates metadata for classes and traits that is needed at runtime:

```scala
def genClassMetadata(): Unit = {
  meta.classes.foreach { cls =>
    val rtti = meta.rtti(cls)
    val pos = cls.position
    buf += nir.Defn.Var(nir.Attrs.None, rtti.name, rtti.struct, rtti.value)(pos)
  }
}

def genTraitMetadata(): Unit = {
  meta.traits.foreach { trt =>
    val rtti = meta.rtti(trt)
    val pos = trt.position
    buf += nir.Defn.Var(nir.Attrs.None, rtti.name, rtti.struct, rtti.value)(pos)
  }
}
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:57-71]()

### Module Accessor Generation

For Scala objects (modules), the code generation creates accessor functions that handle initialization:

```mermaid
flowchart TB
    subgraph "Single-Threaded Module Load"
        S1["Check if module is initialized"] -->|"Yes"| S2["Return instance"]
        S1 -->|"No"| S3["Allocate instance"]
        S3 --> S4["Store instance in module slot"]
        S4 --> S5["Initialize instance (call constructor)"]
        S5 --> S6["Return instance"]
    end
    
    subgraph "Thread-Safe Module Load"
        M1["Call specialized C function"] --> M2["Handle synchronization"]
        M2 --> M3["Initialize if needed"]
        M3 --> M4["Return instance"]
    end
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:197-337]()

### Main and Library Entry Point Generation

The code generation creates the main entry point for the application:

```scala
def genMain(entry: nir.Global.Top): Unit = {
  validateMainEntry(entry)

  implicit val fresh = nir.Fresh()
  buf += nir.Defn.Define(
    nir.Attrs.None,
    MainName,
    MainSig,
    withExceptionHandler { unwindProvider =>
      // ... code that sets up arguments, initializes runtime,
      // calls Scala main method, and handles shutdown ...
    }
  )
}
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:158-195]()

It also generates a library initialization function for when Scala Native is used as a shared library:

```scala
def genLibraryInit(): Unit = {
  implicit val fresh: nir.Fresh = nir.Fresh()

  buf += nir.Defn.Define(
    nir.Attrs.None.withIsExtern(true),
    LibraryInitName,
    LibraryInitSig,
    withExceptionHandler { unwindProvider =>
      Seq(nir.Inst.Label(fresh(), Nil)) ++
        genGcInit(unwindProvider) ++
        genClassInitializersCalls(unwindProvider)
    }
  )
}
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:143-156]()

### Array Implementation and Management

The code generation process handles arrays by generating specialized array classes and operations:

```mermaid
classDiagram
    class Array~T~ {
        +length: Int
        +stride: Int
        +at(i: Int): Ptr[T]
        +atUnsafe(i: Int): Ptr[T]
        +apply(i: Int): T
        +update(i: Int, value: T): Unit
        +clone(): Array[T]
    }
    
    class BooleanArray {
        +stride: Int = 1
    }
    
    class IntArray {
        +stride: Int = 4
    }
    
    class ObjectArray {
        +stride: Int = sizeOf[RawPtr]
    }
    
    Array <|-- BooleanArray
    Array <|-- IntArray
    Array <|-- ObjectArray
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:37-71](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb:37-71]()

## Exception Handling and Runtime Support

The lowering and code generation process integrates closely with the runtime to handle exceptions, null checks, and other safety features.

### Runtime Exception Handlers

The runtime provides handlers for various exceptions:

```scala
@noinline
private[scalanative] def throwDivisionByZero(): Nothing =
  throw new java.lang.ArithmeticException("/ by zero")

@noinline
private[scalanative] def throwClassCast(from: RawPtr, to: RawPtr): Nothing = {
  val fromName = loadObject(
    elemRawPtr(from, castIntToRawSizeUnsigned(MemoryLayout.Rtti.NameOffset))
  )
  val toName = loadObject(
    elemRawPtr(to, castIntToRawSizeUnsigned(MemoryLayout.Rtti.NameOffset))
  )
  throw new java.lang.ClassCastException(
    s"$fromName cannot be cast to $toName"
  )
}
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:181-197]()

## End-to-End Process Flow

To summarize the entire process from NIR to native code:

```mermaid
flowchart TD
    OptimizedNIR["Optimized NIR"] --> Lower["Lower.apply()"]
    Lower --> |"Transform operations"| LoweredNIR["Lowered NIR"]
    LoweredNIR --> Generate["Generate.apply()"]
    Generate --> |"Generate metadata and accessors"| GeneratedNIR["Generated NIR"]
    GeneratedNIR --> LLVM["LLVM Compiler"]
    LLVM --> NativeBinary["Native Binary"]
    
    RuntimeSupport["Runtime Support\n(Exception handlers, GC, etc.)"] -.-> Lower
    RuntimeSupport -.-> Generate
    
    subgraph "Lower.scala"
        L1["Transform NIR operations"]
        L2["Add runtime checks"]
        L3["Add exception handling"]
        L4["Generate GC yield points"]
    end
    
    subgraph "Generate.scala"
        G1["Generate class/trait metadata"]
        G2["Generate module accessors"]
        G3["Generate main/library entry points"]
        G4["Generate array support"]
    end
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:11-18](), [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:15-28]()

## Conclusion

The NIR lowering and code generation phases are critical parts of the Scala Native compiler pipeline. They transform high-level NIR constructs into lower-level representations suitable for LLVM IR generation, add necessary runtime checks and exception handling, and generate metadata and accessors needed at runtime. This intricate process ensures that Scala code can be efficiently and safely executed as native machine code.

---

# Page: Code Generation and LLVM Backend

# Code Generation and LLVM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sbt](build.sbt)
- [nir/src/main/scala/scala/scalanative/nir/Attrs.scala](nir/src/main/scala/scala/scalanative/nir/Attrs.scala)
- [nir/src/main/scala/scala/scalanative/nir/Ops.scala](nir/src/main/scala/scala/scalanative/nir/Ops.scala)
- [nir/src/main/scala/scala/scalanative/nir/Show.scala](nir/src/main/scala/scala/scalanative/nir/Show.scala)
- [nir/src/main/scala/scala/scalanative/nir/Transform.scala](nir/src/main/scala/scala/scalanative/nir/Transform.scala)
- [nir/src/main/scala/scala/scalanative/nir/Types.scala](nir/src/main/scala/scala/scalanative/nir/Types.scala)
- [nir/src/main/scala/scala/scalanative/nir/Vals.scala](nir/src/main/scala/scala/scalanative/nir/Vals.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala](nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala)
- [project/Deps.scala](project/Deps.scala)
- [project/MyScalaNativePlugin.scala](project/MyScalaNativePlugin.scala)
- [project/build.sbt](project/build.sbt)
- [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala](sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala)
- [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala](sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala)
- [scala-partest/src/main/scala/scala/tools/partest/scalanative/PartestTask.scala](scala-partest/src/main/scala/scala/tools/partest/scalanative/PartestTask.scala)
- [tools/src/main/scala/scala/scalanative/build/Build.scala](tools/src/main/scala/scala/scalanative/build/Build.scala)
- [tools/src/main/scala/scala/scalanative/build/Config.scala](tools/src/main/scala/scala/scalanative/build/Config.scala)
- [tools/src/main/scala/scala/scalanative/build/Discover.scala](tools/src/main/scala/scala/scalanative/build/Discover.scala)
- [tools/src/main/scala/scala/scalanative/build/LLVM.scala](tools/src/main/scala/scala/scalanative/build/LLVM.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala](tools/src/main/scala/scala/scalanative/build/NativeConfig.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeLib.scala](tools/src/main/scala/scala/scalanative/build/NativeLib.scala)
- [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala](tools/src/main/scala/scala/scalanative/build/ScalaNative.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Generate.scala](tools/src/main/scala/scala/scalanative/codegen/Generate.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Lower.scala](tools/src/main/scala/scala/scalanative/codegen/Lower.scala)
- [tools/src/main/scala/scala/scalanative/linker/Infos.scala](tools/src/main/scala/scala/scalanative/linker/Infos.scala)
- [tools/src/main/scala/scala/scalanative/linker/Reach.scala](tools/src/main/scala/scala/scalanative/linker/Reach.scala)

</details>



## Purpose and Scope

This page documents the final stages of the Scala Native compilation pipeline: the **Generate** phase, which produces runtime metadata and entry points, the **CodeGen** phase, which transforms NIR into LLVM IR, and the **LLVM compilation and linking** process that produces the final native binary.

For information about NIR lowering and runtime integration that occurs before this phase, see [NIR Lowering and Runtime Integration](#3.4). For information about optimization that can occur between lowering and code generation, see [Optimization](#3.6).

The code generation pipeline operates on NIR definitions that have been linked, lowered, and optionally optimized. It produces LLVM IR files (`.ll`), compiles them to object files (`.o`), and links them with native libraries to create the final executable or library.

Sources: [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:207-225](), [tools/src/main/scala/scala/scalanative/build/Build.scala:127-161]()

## Pipeline Overview

```mermaid
graph LR
    subgraph "Input"
        LoweredNIR["Lowered NIR<br/>(Seq[nir.Defn])"]
    end
    
    subgraph "Generate Phase"
        GenMeta["Generate.apply()<br/>Runtime Metadata"]
        GenClass["genClassMetadata()<br/>Class RTTI"]
        GenTrait["genTraitMetadata()<br/>Trait RTTI"]
        GenModule["genModuleAccessors()<br/>Module Load Functions"]
        GenMain["genMain() or<br/>genLibraryInit()"]
    end
    
    subgraph "CodeGen Phase"
        CodeGenAPI["CodeGen(config, analysis)"]
        IRGenerators["IRGenerators<br/>(Seq[Future[Path]])"]
        LLVMIRFiles[".ll Files"]
    end
    
    subgraph "LLVM Compilation"
        CompileIR["LLVM.compile()<br/>IR -> Object Files"]
        CompileNative["findAndCompileNativeLibraries()<br/>C/C++ -> Object Files"]
        ObjectFiles[".o Files"]
    end
    
    subgraph "Native Linking"
        LinkCmd["LLVM.link()<br/>prepareLinkCommand()"]
        Clang["clang/clang++"]
        Binary["Native Binary<br/>(executable or library)"]
    end
    
    LoweredNIR --> GenMeta
    GenMeta --> GenClass
    GenMeta --> GenTrait
    GenMeta --> GenModule
    GenMeta --> GenMain
    
    GenMain --> CodeGenAPI
    CodeGenAPI --> IRGenerators
    IRGenerators --> LLVMIRFiles
    
    LLVMIRFiles --> CompileIR
    CompileNative --> ObjectFiles
    CompileIR --> ObjectFiles
    
    ObjectFiles --> LinkCmd
    LinkCmd --> Clang
    Clang --> Binary
```

**Pipeline Stages and Execution**

The code generation pipeline consists of three main stages executed in sequence:

| Stage | Entry Point | Output | Purpose |
|-------|-------------|--------|---------|
| **Generate** | `Generate.apply()` | Extended NIR with metadata | Inject runtime metadata, RTTI structures, module accessors, and entry points |
| **CodeGen** | `CodeGen(config, analysis)` | `Seq[Future[Path]]` (`.ll` files) | Transform NIR definitions into LLVM IR files |
| **Compile** | `LLVM.compile()` | `Seq[Path]` (`.o` files) | Compile LLVM IR and C/C++ sources to object files |
| **Link** | `LLVM.link()` | `Path` (binary) | Link all object files into final executable or library |

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:149-158](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:207-225]()

## Generate Phase: Runtime Metadata Injection

The `Generate` phase operates on the linked and lowered NIR definitions and injects additional definitions required by the runtime system. This phase is implemented in `codegen.Generate` and produces an extended set of NIR definitions that include runtime metadata structures.

**Generate Phase Flow**

```mermaid
graph TB
    Input["Input: Seq[nir.Defn]<br/>from Lower phase"]
    
    GenImpl["Generate.Impl<br/>(entry, defns)"]
    
    subgraph "Metadata Generation"
        ClassRTTI["genClassMetadata()<br/>Generate nir.Defn.Var<br/>for each Class"]
        TraitRTTI["genTraitMetadata()<br/>Generate nir.Defn.Var<br/>for each Trait"]
        ModArray["genModuleArray()<br/>Array of module instances"]
        ModSize["genModuleArraySize()<br/>Size constant"]
    end
    
    subgraph "Entry Point Generation"
        CheckTarget{"BuildTarget?"}
        GenMain["genMain(entryClass)<br/>MainName, MainSig<br/>Exception handler"]
        GenLib["genLibraryInit()<br/>LibraryInitName<br/>Exception handler"]
    end
    
    subgraph "Module Access"
        ModAcc["genModuleAccessors()<br/>For each allocated module"]
        SyncAcc["Synchronized load<br/>__scalanative_loadModule"]
        SimpleAcc["Simple load<br/>Direct access"]
        CheckMT{"Multithreading<br/>enabled?"}
    end
    
    subgraph "Additional Metadata"
        ScannableIds["genScanableTypesIds()<br/>GC type information"]
        WeakRef["genWeakRefUtils()<br/>WeakReference support"]
        ArrayIds["genArrayIds()<br/>Array type IDs"]
    end
    
    Output["Output: Extended<br/>Seq[nir.Defn]"]
    
    Input --> GenImpl
    GenImpl --> ClassRTTI
    GenImpl --> TraitRTTI
    GenImpl --> ModArray
    GenImpl --> ModSize
    
    GenImpl --> CheckTarget
    CheckTarget -->|Application| GenMain
    CheckTarget -->|Library| GenLib
    
    GenImpl --> ModAcc
    ModAcc --> CheckMT
    CheckMT -->|Yes| SyncAcc
    CheckMT -->|No| SimpleAcc
    
    GenImpl --> ScannableIds
    GenImpl --> WeakRef
    GenImpl --> ArrayIds
    
    ClassRTTI --> Output
    TraitRTTI --> Output
    ModArray --> Output
    ModSize --> Output
    GenMain --> Output
    GenLib --> Output
    SyncAcc --> Output
    SimpleAcc --> Output
    ScannableIds --> Output
    WeakRef --> Output
    ArrayIds --> Output
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:17-43]()

### Class and Trait RTTI Generation

The Generate phase creates Runtime Type Information (RTTI) structures for every reachable class and trait. These structures are used at runtime for type checks, virtual method dispatch, and reflection.

**RTTI Structure Types**

| RTTI Type | Name Pattern | Structure Contents | Generated By |
|-----------|-------------|-------------------|--------------|
| Class RTTI | `<className>.rtti` | Type info, vtable, itable, size | `genClassMetadata()` |
| Trait RTTI | `<traitName>.rtti` | Type info, itable entries | `genTraitMetadata()` |

Each RTTI structure is emitted as a `nir.Defn.Var` with:
- **Name**: `meta.rtti(scopeInfo).name` - the global name for the RTTI structure
- **Type**: `meta.rtti(scopeInfo).struct` - the struct layout from `meta.layouts`
- **Value**: `meta.rtti(scopeInfo).value` - the initialized struct value

The RTTI structures are accessed by lowered NIR operations (see page [NIR Lowering and Runtime Integration](#3.4)) for operations like `Op.Is`, `Op.As`, and virtual method dispatch.

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:54-68]()

### Module Accessor Generation

For each module (singleton object) that is allocated, the Generate phase creates accessor functions that lazily initialize the module instance. The implementation differs based on whether multithreading is enabled.

**Module Accessor Variants**

```mermaid
graph TB
    CheckConstant{"Is constant<br/>module?"}
    
    ConstantModule["Generate constant instance<br/>instanceName = name.member('instance')<br/>nir.Defn.Var with StructValue"]
    
    CheckMT{"Multithreading<br/>enabled?"}
    
    subgraph "Synchronized Module Load"
        SyncLoad["Generate load function<br/>loadName = name.member('load')"]
        CallLoadModule["Call __scalanative_loadModule<br/>(slot, init, size, moduleTyPtr)"]
        SlotInArray["slot = moduleArray[moduleId]"]
    end
    
    subgraph "Simple Module Load"
        SimpleLoad["Generate load function"]
        CheckNull["if (slot == null)"]
        AllocInit["alloc + init()"]
        StoreSlot["module[moduleId] = instance"]
    end
    
    CheckConstant -->|Yes| ConstantModule
    CheckConstant -->|No| CheckMT
    
    CheckMT -->|Yes| SyncLoad
    SyncLoad --> CallLoadModule
    CallLoadModule --> SlotInArray
    
    CheckMT -->|No| SimpleLoad
    SimpleLoad --> CheckNull
    CheckNull --> AllocInit
    AllocInit --> StoreSlot
```

**Key Code Entities**:
- `moduleArrayName` - global name for the array of module instances
- `__scalanative_loadModule` - extern function for thread-safe module loading
- Module load signature: `Type.Function(Seq.empty, clsTy)`
- Module initialization: `name.member(Sig.Ctor(Seq.empty))`

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:194-272]()

### Entry Point Generation

The Generate phase creates the appropriate entry point based on the build target configuration.

**Entry Point Types**

| Build Target | Entry Point | Signature | Purpose |
|--------------|-------------|-----------|---------|
| Application | `MainName` = `"main"` | `(Int, Ptr) => Int` | Standard C main function |
| Library | `LibraryInitName` | `() => Int` | Library initialization for dynamic loading |

Both entry points include exception handling that:
1. Wraps the body in an unwind handler
2. Calls GC initialization via `InitSig` and `Init`
3. Executes class initializers (`clinit` methods)
4. For applications: initializes runtime and calls the Scala main method
5. Catches exceptions and returns non-zero exit codes

**Main Function Structure**

```mermaid
graph TB
    MainEntry["main(argc: Int, argv: Ptr)<br/>MainName, MainSig"]
    
    ExHandler["withExceptionHandler<br/>Unwind handler setup"]
    
    GCInit["GC.init()<br/>InitSig, Init"]
    
    ClinitsLoop["Execute class initializers<br/>foreach clinit method"]
    
    RuntimeInit["RuntimeInit(rt, argc, argv)<br/>Parse command line args"]
    
    EntryMain["entryMainMethod<br/>(ObjectArray) => Unit"]
    
    Shutdown["RuntimeOnShutdown(rt)<br/>Cleanup"]
    
    ReturnZero["return 0"]
    
    ExCatch["Exception Handler<br/>Get UEH, execute<br/>return 1"]
    
    MainEntry --> ExHandler
    ExHandler --> GCInit
    GCInit --> ClinitsLoop
    ClinitsLoop --> RuntimeInit
    RuntimeInit --> EntryMain
    EntryMain --> Shutdown
    Shutdown --> ReturnZero
    
    ExHandler -.unwind.-> ExCatch
```

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:155-192](), [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:140-153]()

### Module Array and Type ID Arrays

The Generate phase creates several global arrays used by the runtime:

**Global Arrays Generated**

| Array | Name | Element Type | Purpose |
|-------|------|--------------|---------|
| Module Array | `moduleArrayName` | `Type.Ptr` | Array of module instance slots |
| Module Array Size | `moduleArraySizeName` | `Type.Int` | Number of modules |
| Scannable Type IDs | `scannableTypesIdsName` | `Type.Int` | GC-scannable type identifiers |
| Array Type IDs | `arrayIdsName` | Array of structs | Array type metadata for GC |

These arrays enable:
- Fast module instance lookup by index
- GC metadata for scanning object graphs
- Array type identification and handling

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:274-294](), [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:296-315](), [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:340-382]()

## LLVM IR Code Generation

After the Generate phase extends the NIR with runtime metadata, the CodeGen phase transforms the complete set of NIR definitions into LLVM IR. This phase is triggered by `ScalaNative.codegen()` and produces a sequence of LLVM IR files.

**CodeGen API Flow**

```mermaid
graph TB
    Entry["ScalaNative.codegen()<br/>(config, analysis)"]
    
    CreateCodeGen["CodeGen(config, analysis)<br/>Returns Future[IRGenerators]"]
    
    IRGenerators["IRGenerators =<br/>Seq[Future[Path]]<br/>One per LLVM IR file"]
    
    FutureSeq["Future.sequence()<br/>Wait for all IR files"]
    
    Paths["Seq[Path]<br/>.ll files in workDir"]
    
    LogResult["logger.info()<br/>'Produced N LLVM IR files'"]
    
    Entry --> CreateCodeGen
    CreateCodeGen --> IRGenerators
    IRGenerators --> FutureSeq
    FutureSeq --> Paths
    Paths --> LogResult
```

The `CodeGen` object (referenced but not shown in provided files) takes:
- **Input**: `Config` with compiler settings and `ReachabilityAnalysis.Result` with all reachable definitions
- **Output**: `Future[Seq[Future[Path]]]` - futures that resolve to paths of generated `.ll` files

When debug metadata is enabled (`config.compilerConfig.sourceLevelDebuggingConfig.enabled`), the IR files include DWARF metadata for source-level debugging support.

Sources: [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:207-225]()

### CodeGen Configuration

The code generation process is influenced by several configuration options:

**CodeGen Configuration Options**

| Config Property | Impact on CodeGen | Code Reference |
|-----------------|-------------------|----------------|
| `mode` | Optimization level passed to LLVM | `Config.mode` |
| `gc` | Garbage collector implementation linked | `Config.gc` |
| `lto` | Link-Time Optimization setting | `Config.compilerConfig.lto` |
| `sourceLevelDebuggingConfig` | DWARF debug metadata generation | `Config.compilerConfig.sourceLevelDebuggingConfig` |
| `targetTriple` | Target platform specification | `Config.compilerConfig.targetTriple` |

The `CodeGen.depends` sequence (referenced in `ScalaNative.scala:28`) defines additional NIR symbols that must be reachable for code generation to succeed.

Sources: [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:25-30](), [tools/src/main/scala/scala/scalanative/build/Config.scala:1-120]()

## LLVM Compilation: IR and Native Code to Object Files

The compilation stage takes LLVM IR files (`.ll`) and native C/C++ source files and compiles them to object files (`.o`) using the LLVM toolchain.

**Compilation Architecture**

```mermaid
graph TB
    subgraph "Input Files"
        LLVMIRFiles[".ll Files<br/>From CodeGen"]
        NativeLibs["Native Libraries<br/>C/C++ Sources"]
    end
    
    subgraph "Compilation Dispatch"
        BuildCompile["Build.compile()<br/>(config, analysis, irGenerators)"]
        CompileGenIR["Future.sequence<br/>LLVM.compile per .ll file"]
        CompileNative["findAndCompileNativeLibraries()<br/>Discover and compile native code"]
    end
    
    subgraph "LLVM Compilation - LLVM.compile()"
        CheckNeed{"needsCompiling()<br/>Compare timestamps"}
        CompileFile["compileFile()<br/>(srcPath, objPath)"]
        DetectType{"File<br/>extension?"}
        SelectCompiler["isCpp ? clangPP : clang"]
        BuildFlags["Build compilation flags<br/>langOptions + platformFlags<br/>+ configFlags + debugFlags"]
        InvokeClang["Process(compiler, flags)<br/>Execute compilation"]
    end
    
    subgraph "Output"
        ObjectFiles[".o Object Files"]
    end
    
    LLVMIRFiles --> BuildCompile
    NativeLibs --> BuildCompile
    
    BuildCompile --> CompileGenIR
    BuildCompile --> CompileNative
    
    CompileGenIR --> CheckNeed
    CompileNative --> CheckNeed
    
    CheckNeed -->|Out of date| CompileFile
    CheckNeed -->|Up to date| ObjectFiles
    
    CompileFile --> DetectType
    DetectType -->|.cpp| SelectCompiler
    DetectType -->|.c| SelectCompiler
    DetectType -->|.ll| SelectCompiler
    
    SelectCompiler --> BuildFlags
    BuildFlags --> InvokeClang
    InvokeClang --> ObjectFiles
```

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:163-188](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:49-128]()

### Compilation Flags and Options

The compilation process builds a complex set of flags based on file type, platform, and configuration:

**Compilation Flag Categories**

| Flag Category | Purpose | Example Flags | Code Location |
|---------------|---------|---------------|---------------|
| `buildTargetCompileOpts` | Build target specific flags | `-fPIC`, `--emit-static-lib` | `LLVM.scala:503-512` |
| `flto` | Link-Time Optimization | `-flto=thin`, `-flto=full` | `LLVM.scala:425-429` |
| `sanitizer` | Sanitizer instrumentation | `-fsanitize=address` | `LLVM.scala:431-436` |
| `target` | Target triple specification | `-target x86_64-linux-gnu` | `LLVM.scala:438-442` |
| `langOptions` | Language-specific options | `-std=c++14`, `-fexceptions` | `LLVM.scala:79-84` |
| `platformFlags` | Platform-specific flags | Windows MSYS extras | `LLVM.scala:84-87` |
| `debugFlags` | Debug metadata generation | `-gdwarf-4` | `LLVM.scala:103-108` |
| `configFlags` | Runtime configuration | `-DSCALANATIVE_MULTITHREADING_ENABLED` | `LLVM.scala:89-101` |
| `opt` | Optimization level | `-O0`, `-O2`, `-Oz`, `-O3` | `LLVM.scala:444-450` |

**Language-Specific Compilation Options**

```mermaid
graph TB
    FileType{"Input File<br/>Type"}
    
    LLVM_IR["LLVM IR File (.ll)<br/>llvmIrFeatures"]
    CPP["C++ File (.cpp)<br/>cppOptions"]
    C["C File (.c)<br/>cOptions"]
    
    subgraph "C++ Options"
        CppStd["Language standard<br/>-std=c++14 (Windows)<br/>-std=c++11 (Other)"]
        Exceptions["Exception handling<br/>-fexceptions -funwind-tables<br/>or -fno-exceptions -fno-rtti"]
        UseCppFlag{"usingCppExceptions or<br/>linkCppRuntime?"}
    end
    
    subgraph "C Options"
        CStd["Language standard<br/>-std=c11"]
        CExceptions["Exception support<br/>if C++ runtime needed"]
    end
    
    subgraph "LLVM IR Options"
        OpaquePtr["Opaque pointer support<br/>-mllvm flag if needed"]
    end
    
    FileType -->|.ll| LLVM_IR
    FileType -->|.cpp| CPP
    FileType -->|.c| C
    
    CPP --> CppStd
    CPP --> UseCppFlag
    UseCppFlag -->|Yes| Exceptions
    
    C --> CStd
    C --> CExceptions
    
    LLVM_IR --> OpaquePtr
```

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:455-501]()

### Incremental Compilation

The compilation system supports incremental compilation by checking file timestamps:

**Incremental Compilation Logic**

```mermaid
graph LR
    CompileRequest["LLVM.compile()<br/>(config, analysis, path)"]
    
    CalcPaths["inpath = path.abs<br/>outpath = inpath + '.o'"]
    
    NeedsCompiling{"needsCompiling()<br/>in.lastModified ><br/>out.lastModified<br/>OR userConfigChanged?"}
    
    ReturnExisting["Return existing<br/>objPath"]
    
    CompileFile["compileFile()<br/>Full compilation"]
    
    ReturnNew["Return new<br/>objPath"]
    
    CompileRequest --> CalcPaths
    CalcPaths --> NeedsCompiling
    NeedsCompiling -->|No| ReturnExisting
    NeedsCompiling -->|Yes| CompileFile
    CompileFile --> ReturnNew
```

The `needsCompiling()` check compares:
1. Source file modification time vs. object file modification time
2. Whether the user configuration hash has changed (via `Build.userConfigHasChanged()`)

This ensures recompilation when source changes or when compiler settings change (e.g., changing GC, optimization level, or sanitizer settings).

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:49-65](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:400-405](), [tools/src/main/scala/scala/scalanative/build/Build.scala:317-325]()

### Native Library Compilation

In addition to generated LLVM IR, the build system discovers and compiles native C/C++ code from dependencies:

**Native Library Discovery and Compilation**

```mermaid
graph TB
    FindLibs["NativeLib.findNativeLibs()<br/>Scan classpath for<br/>'scala-native' directories"]
    
    UnpackCode["unpackNativeCode()<br/>Extract to workDir"]
    
    ReadConfig["configureNativeLibrary()<br/>Read scala-native.properties"]
    
    FindSources["findNativePaths()<br/>Find .c, .cpp, .S files"]
    
    CompileEach["LLVM.compile()<br/>For each source file"]
    
    ObjectFiles["Collect .o files"]
    
    FindLibs --> UnpackCode
    UnpackCode --> ReadConfig
    ReadConfig --> FindSources
    FindSources --> CompileEach
    CompileEach --> ObjectFiles
```

Native libraries can specify custom compiler flags in their `scala-native.properties` file, which are merged with the default compilation options.

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:273-283](), [tools/src/main/scala/scala/scalanative/build/NativeLib.scala:39-80]()

## Native Linking: Object Files to Binary

The final stage links all compiled object files into the native binary. The linking process is handled by `LLVM.link()` and varies based on the build target (application, static library, or dynamic library).

**Linking Process Flow**

```mermaid
graph TB
    LinkEntry["LLVM.link()<br/>(config, analysis, objectsPaths)"]
    
    CheckNeed{"needsLinking()<br/>Compare timestamps"}
    
    SelectTarget{"BuildTarget?"}
    
    PrepareLink["prepareLinkCommand()<br/>Build link command"]
    PrepareArchive["prepareArchiveCommand()<br/>Build ar command"]
    
    subgraph "Link Command Construction"
        ConfigFile["Create llvmLinkInfo<br/>config file"]
        SelectLinker["isCppRequired ?<br/>clangPP : clang"]
        
        subgraph "Link Flags"
            TargetOpts["buildTargetLinkOpts<br/>-rdynamic, -soname"]
            LTOFlags["flto flags"]
            DebugFlags["Debug flags"]
            OutputPath["-o buildPath"]
            ObjectList["List all .o files"]
            LinkLibs["Library linking<br/>-lpthread -ldl -l..."]
        end
    end
    
    subgraph "Archive Command (Static Library)"
        UseMRI{"MRI script<br/>available?"}
        MRIScript["ar -M < script<br/>CREATE/ADDMOD/SAVE"]
        SimpleAr["ar rc lib.a *.o"]
    end
    
    ExecuteCmd["Execute command<br/>via Process"]
    
    CopyOutput["copyOutput()<br/>to artifactPath"]
    
    FinalBinary["Native Binary<br/>executable or library"]
    
    LinkEntry --> CheckNeed
    CheckNeed -->|Need relink| SelectTarget
    CheckNeed -->|Up to date| CopyOutput
    
    SelectTarget -->|Application or LibraryDynamic| PrepareLink
    SelectTarget -->|LibraryStatic| PrepareArchive
    
    PrepareLink --> ConfigFile
    ConfigFile --> SelectLinker
    SelectLinker --> TargetOpts
    TargetOpts --> LTOFlags
    LTOFlags --> DebugFlags
    DebugFlags --> OutputPath
    OutputPath --> ObjectList
    ObjectList --> LinkLibs
    
    PrepareArchive --> UseMRI
    UseMRI -->|Yes| MRIScript
    UseMRI -->|No| SimpleAr
    
    LinkLibs --> ExecuteCmd
    MRIScript --> ExecuteCmd
    SimpleAr --> ExecuteCmd
    
    ExecuteCmd --> CopyOutput
    CopyOutput --> FinalBinary
```

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:143-169](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:219-336](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:338-387]()

### Link Command Configuration

The linking command is constructed using a configuration file approach to handle long command lines, particularly on Windows:

**Link Configuration File Structure**

The `prepareLinkCommand()` method creates a config file at `workDir/llvmLinkInfo` containing:

| Section | Contents | Purpose |
|---------|----------|---------|
| Build Target Options | `-rdynamic`, `-soname`, `-dynamiclib`, `-shared` | Configure executable vs. library output |
| LTO Flags | `-flto=thin`, `-flto=full` | Link-Time Optimization settings |
| Debug Flags | `-gdwarf-4` | Debug metadata for debugging |
| Output Path | `-o <buildPath>` | Location of intermediate binary |
| Sanitizer Flags | `-fsanitize=<sanitizer>` | Sanitizer instrumentation |
| Target Triple | `-target <triple>` | Target platform specification |
| Object Files | Escaped paths to all `.o` files | All compiled code |
| Library Options | `-L<path>`, `-l<lib>`, `--as-needed` | System and native libraries |

For link-time optimization with `lld`, object files are wrapped in `--start-lib` / `--end-lib` to allow the linker to treat them as library archives and resolve symbols regardless of ordering.

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:293-336]()

### Library Dependencies and Linking

The linker resolves library dependencies from multiple sources:

**Library Dependency Resolution**

```mermaid
graph TB
    AnalyzeLinks["analysis.links<br/>from @link attributes"]
    
    GCLinks["config.gc.links<br/>GC-specific libraries"]
    
    PlatformLinks{"Platform?"}
    
    WindowsLinks["Windows:<br/>dbghelp"]
    
    BSDLinks["BSD:<br/>pthread"]
    
    UnixLinks["Unix/Linux:<br/>pthread, dl, m"]
    
    UserLinks["config.linkingOptions<br/>User-specified libraries"]
    
    AsNeeded["Add --as-needed<br/>for Unix/Linux"]
    
    FinalList["Final library list<br/>-l flags"]
    
    AnalyzeLinks --> FinalList
    GCLinks --> FinalList
    
    PlatformLinks -->|Windows| WindowsLinks
    PlatformLinks -->|OpenBSD/NetBSD| BSDLinks
    PlatformLinks -->|Other Unix| UnixLinks
    
    WindowsLinks --> FinalList
    BSDLinks --> FinalList
    UnixLinks --> AsNeeded
    AsNeeded --> FinalList
    
    UserLinks --> FinalList
```

**Platform-Specific Link Requirements**:

- **Windows**: `dbghelp` for stack unwinding (libunwind implementation)
- **Unix/Linux**: `pthread` for threading, `dl` for dynamic loading, `m` for math functions
- **BSD**: `pthread` only (dl and m are in libc)

The `--as-needed` flag (Unix/Linux only) prevents linking unused libraries. This is important for `libm` which may be inlined by LLVM in release builds.

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:224-250]()

### Static Library Creation

For static library targets (`BuildTarget.LibraryStatic`), the build system uses the `ar` archiver instead of the linker:

**Static Library Archive Methods**

| Method | Availability | Command | Usage |
|--------|-------------|---------|-------|
| **MRI Script** | `llvm-ar` or GNU `ar` on Linux | `ar -M < script` | Preferred method using MRI script language |
| **Direct Archive** | Standard `ar` | `ar rc lib.a *.o` | Fallback when MRI not available |

The MRI (Microsoft Librarian) script format allows more control:
```
CREATE <output.a>
ADDMOD <file1.o>
ADDMOD <file2.o>
...
SAVE
END
```

Files are staged with unique names to avoid conflicts when object files from different directories have the same base name.

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:338-387]()

### Dynamic Library Load Path Configuration

For dynamic library targets (`BuildTarget.LibraryDynamic`), the linker sets the library's load path to ensure portability:

**Library Name Configuration**

| Platform | Flag | Purpose |
|----------|------|---------|
| Linux | `-Wl,-soname,<name>` | Sets library's SONAME for runtime loading |
| macOS | `-Wl,-install_name,<name>` | Sets library's install name for dyld |

These flags ensure the generated library contains only its filename (not absolute path) in its metadata, making it portable across systems.

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:279-286]()

### Post-Processing: Debug Symbol Linking

After linking on macOS, when debug metadata is enabled, the build system runs `dsymutil` to link DWARF debug information:

**Debug Symbol Processing**

```mermaid
graph LR
    LinkedBinary["Native Binary<br/>(macOS)"]
    
    CheckPlatform{"Platform == macOS<br/>AND debug enabled?"}
    
    RunDsymutil["dsymutil <binary><br/>Link debug info"]
    
    DsymBundle["<binary>.dSYM<br/>Debug symbol bundle"]
    
    Skip["Skip processing"]
    
    LinkedBinary --> CheckPlatform
    CheckPlatform -->|Yes| RunDsymutil
    CheckPlatform -->|No| Skip
    RunDsymutil --> DsymBundle
```

The `dsymutil` tool creates a `.dSYM` bundle containing the DWARF debug information, which debuggers like LLDB can use for source-level debugging.

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:174-188](), [tools/src/main/scala/scala/scalanative/build/Build.scala:240-247]()

## Build Caching and Incremental Builds

The build system implements caching at multiple levels to avoid unnecessary recompilation:

**Build Cache Strategy**

```mermaid
graph TB
    BuildRequest["Build.build() or<br/>Build.buildCached()"]
    
    CheckCache{"buildCached?"}
    
    CheckArtifact{"Artifact exists<br/>AND checksum matches?"}
    
    CheckSum["checkSum(config)<br/>Hash of config + classpath"]
    
    SkipBuild["Return existing<br/>artifactPath"]
    
    FullBuild["Run full build<br/>pipeline"]
    
    UpdateChecksum["Write new checksum<br/>to build-checksum file"]
    
    UpdateUserConfig["Write userConfigHash<br/>to userConfigHash file"]
    
    BuildRequest --> CheckCache
    CheckCache -->|Yes| CheckArtifact
    CheckCache -->|No| FullBuild
    
    CheckArtifact -->|Match| SkipBuild
    CheckArtifact -->|Mismatch| FullBuild
    
    FullBuild --> UpdateChecksum
    FullBuild --> UpdateUserConfig
```

**Checksum Components**:

The `checkSum()` function hashes:
1. The entire `Config` object (compiler settings, paths, etc.)
2. Last modified times of all classpath entries
3. Last modified time of the existing artifact

This ensures rebuilds when:
- Configuration changes (GC, mode, LTO, etc.)
- Dependencies change (classpath jars updated)
- The artifact is manually deleted or modified

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:35-56](), [tools/src/main/scala/scala/scalanative/build/Build.scala:249-262](), [tools/src/main/scala/scala/scalanative/build/Build.scala:315-325]()

## Error Handling and Diagnostics

The code generation and compilation stages include comprehensive error handling and diagnostic output:

**Compilation Error Handling**

| Stage | Error Condition | Exception/Log | Code Location |
|-------|----------------|---------------|---------------|
| Compilation | Non-zero clang exit code | `BuildException("Failed to compile <path>")` | `LLVM.scala:123-125` |
| Linking | Non-zero linker exit code | `BuildException("Failed to link <path>")` | `LLVM.scala:164-166` |
| Generate | Entry point validation | Error message for invalid main class | `Generate.scala:384-424` |

**Logging and Progress**:

The build system provides detailed logging throughout the pipeline:
- Time measurements for each major stage using `logger.time()` and `logger.timeAsync()`
- Running command logging via `logger.running()` showing exact commands executed
- Error details including full command lines and exit codes
- Progress information like "Produced N LLVM IR files" and "Linking (gc, lto mode)"

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:120-125](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:207-225](), [tools/src/main/scala/scala/scalanative/build/Build.scala:195-199]()

## Configuration Options Summary

The code generation and compilation stages are influenced by numerous configuration options:

**Key Configuration Options**

| Config Path | Options | Impact |
|-------------|---------|--------|
| `config.mode` | `Debug`, `ReleaseFast`, `ReleaseSize`, `ReleaseFull` | LLVM optimization level: `-O0`, `-O2`, `-Oz`, `-O3` |
| `config.compilerConfig.gc` | `Boehm`, `Immix`, `Commix`, `None` | GC implementation linked, affects runtime behavior |
| `config.compilerConfig.lto` | `None`, `Thin`, `Full` | Link-Time Optimization level: no `-flto`, `-flto=thin`, `-flto=full` |
| `config.compilerConfig.buildTarget` | `Application`, `LibraryStatic`, `LibraryDynamic` | Linker output type |
| `config.compilerConfig.sanitizer` | `None`, `Some(Address)`, etc. | Sanitizer instrumentation flags |
| `config.compilerConfig.targetTriple` | Platform triple string | Cross-compilation target |
| `config.compilerConfig.sourceLevelDebuggingConfig.enabled` | `true`/`false` | DWARF debug metadata generation |
| `config.compilerConfig.multithreadingSupport` | `true`/`false` | Threading runtime features, synchronized module loading |
| `config.compileOptions` | Seq of flags | Additional C/C++ compiler flags |
| `config.linkingOptions` | Seq of flags | Additional linker flags |

Sources: [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:1-320](), [tools/src/main/scala/scala/scalanative/build/LLVM.scala:444-450]()

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nir/src/main/scala/scala/scalanative/nir/Attrs.scala](nir/src/main/scala/scala/scalanative/nir/Attrs.scala)
- [nir/src/main/scala/scala/scalanative/nir/Ops.scala](nir/src/main/scala/scala/scalanative/nir/Ops.scala)
- [nir/src/main/scala/scala/scalanative/nir/Show.scala](nir/src/main/scala/scala/scalanative/nir/Show.scala)
- [nir/src/main/scala/scala/scalanative/nir/Transform.scala](nir/src/main/scala/scala/scalanative/nir/Transform.scala)
- [nir/src/main/scala/scala/scalanative/nir/Types.scala](nir/src/main/scala/scala/scalanative/nir/Types.scala)
- [nir/src/main/scala/scala/scalanative/nir/Vals.scala](nir/src/main/scala/scala/scalanative/nir/Vals.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala](nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Generate.scala](tools/src/main/scala/scala/scalanative/codegen/Generate.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Lower.scala](tools/src/main/scala/scala/scalanative/codegen/Lower.scala)
- [tools/src/main/scala/scala/scalanative/linker/Infos.scala](tools/src/main/scala/scala/scalanative/linker/Infos.scala)
- [tools/src/main/scala/scala/scalanative/linker/Reach.scala](tools/src/main/scala/scala/scalanative/linker/Reach.scala)

</details>



This document describes the optimization system in Scala Native, specifically the Interflow optimizer. Interflow operates on Native Intermediate Representation (NIR) code to perform various optimizations before LLVM further processes the code.

## Overview

Interflow is a sophisticated interprocedural optimizer that analyzes and transforms NIR code through multiple optimization techniques. It performs constant folding, function inlining, virtual call specialization, and dead code elimination to produce more efficient code. It operates between NIR generation (covered in [NIR Code Generation](#3.2)) and the NIR lowering phase (covered in [NIR Lowering and Code Generation](#3.4)).

```mermaid
flowchart LR
    NIR["Native IR (NIR)"] --> Interflow
    
    subgraph "Interflow Optimizer"
        Eval["Eval - Constant Folding"]
        Inline["Inline - Function Inlining"]
        PolyInline["PolyInline - Virtual Call Specialization"]
        MergeProc["MergeProcessor - Control Flow Analysis"]
        Intrinsics["Intrinsics - Special Function Optimization"]
    end
    
    Interflow --> Eval
    Interflow --> Inline
    Interflow --> PolyInline
    Interflow --> MergeProc
    Interflow --> Intrinsics
    
    Eval --> OptNIR["Optimized NIR"]
    Inline --> OptNIR
    PolyInline --> OptNIR
    MergeProc --> OptNIR
    Intrinsics --> OptNIR
    
    OptNIR --> Lowering["NIR Lowering"]
```

Sources: [tools/src/main/scala/scala/scalanative/interflow/Interflow.scala:1-190]()

## Optimization Modes

Scala Native provides several optimization modes that control the aggressiveness of optimizations:

| Mode | Description | Inlining Behavior | Use Case |
|------|-------------|-------------------|----------|
| Debug | Minimal optimizations | Only inlines constructors and `@alwaysInline` methods | Development, debugging |
| ReleaseFast | Balanced optimizations | Inlines small functions, hints, and constructors | Reasonable performance with quick compile times |
| ReleaseSize | Size-focused optimizations | Only inlines small functions and constructors | Size-constrained environments |
| ReleaseFull | Most aggressive optimizations | Maximum inlining including virtual calls | Production deployment |

Sources: [tools/src/main/scala/scala/scalanative/interflow/Inline.scala:45-54]()

## Key Components

### Evaluation Engine (Eval)

The evaluation engine attempts to evaluate NIR operations at compile time rather than runtime. This component is responsible for constant folding and propagation.

```mermaid
flowchart TD
    Op["NIR Operation"] --> Eval["Eval Engine"]
    
    subgraph "Evaluation Capabilities"
        CF["Constant Folding (arithmetic, logic)"]
        VO["Virtual Object Operations"]
        FA["Field Access Optimization"]
        AA["Array Access Optimization"]
        TC["Type-based Calculations"]
    end
    
    Eval --> CF
    Eval --> VO
    Eval --> FA
    Eval --> AA
    Eval --> TC
    
    CF --> Result["Optimized Value/Operation"]
    VO --> Result
    FA --> Result
    AA --> Result
    TC --> Result
```

The evaluation engine can:
- Compute constant expressions (e.g., `1 + 2` → `3`)
- Track object field values during compilation
- Optimize array operations when indices and contents are known
- Eliminate unnecessary type conversions and checks
- Create virtual instances for optimization-time tracking

Sources: [tools/src/main/scala/scala/scalanative/interflow/Eval.scala:10-513]()

### Function Inlining (Inline)

The inlining component replaces function calls with the body of the called function, removing call overhead and enabling further optimizations.

```mermaid
flowchart TD
    Call["Method Call"] --> Decision["Inline Decision Logic"]
    
    subgraph "Decision Factors"
        Size["Function Size (<= smallFunctionSize)"]
        Attr["Inlining Attributes (@inline, @noinline)"]
        Ctor["Is Constructor"]
        Virtual["Has Virtual Arguments"]
        Limits["Size Limits (caller/callee)"]
        Depth["Inlining Depth"]
        Rec["Is Recursive"]
    end
    
    Decision --> Size
    Decision --> Attr
    Decision --> Ctor
    Decision --> Virtual
    Decision --> Limits
    Decision --> Depth
    Decision --> Rec
    
    Size --> Result["Inline or Keep Call"]
    Attr --> Result
    Ctor --> Result
    Virtual --> Result
    Limits --> Result
    Depth --> Result
    Rec --> Result
```

The inlining process considers:
- Function size (small functions are more likely to be inlined)
- User annotations (`@inline`, `@noinline`, `@alwaysInline`)
- Whether the function is a constructor (constructors are prioritized)
- Optimization mode settings
- Maximum caller/callee sizes and inline depth
- Whether the function is recursive (recursive functions aren't inlined)

Sources: [tools/src/main/scala/scala/scalanative/interflow/Inline.scala:8-250]()

### Polymorphic Call Specialization (PolyInline)

PolyInline optimizes virtual method calls by generating specialized code paths for each possible implementation when the number of potential target implementations is small.

```mermaid
flowchart TD
    VCall["Virtual Method Call"] --> Analysis["Target Analysis"]
    Analysis --> Count{"Few Implementations?"}
    
    Count -- "Yes (2-4)" --> Generate["Generate Specialized Dispatch"]
    Count -- "No (Many)" --> NoOpt["Standard Virtual Call"]
    
    Generate --> ImplA["Implementation A"]
    Generate --> ImplB["Implementation B"] 
    Generate --> ImplC["Implementation C"]
    
    ImplA --> Merge["Merge Results"]
    ImplB --> Merge
    ImplC --> Merge
    
    Merge --> Optimized["Optimized Call"]
    NoOpt --> Standard["Standard Virtual Call"]
```

This optimization:
- Identifies all possible implementations of a virtual method
- If there are only 2-4 implementations, generates specialized code paths
- Creates a class-based dispatch to select the correct implementation
- Enables further optimizations like inlining of the implementations

Sources: [tools/src/main/scala/scala/scalanative/interflow/PolyInline.scala:7-170]()

### Control Flow Analysis (MergeProcessor)

The MergeProcessor handles control flow, especially where different execution paths merge:

```mermaid
flowchart TD
    Blocks["Basic Blocks"] --> MP["MergeProcessor"]
    
    subgraph "MergeProcessor Activities"
        Phi["Phi Function Creation"]
        State["State Merging"]
        CFG["Control Flow Graph Analysis"]
        Loop["Loop Detection"]
        Stack["Stack Memory Management"]
    end
    
    MP --> Phi
    MP --> State
    MP --> CFG
    MP --> Loop
    MP --> Stack
    
    Phi --> Result["Optimized Control Flow"]
    State --> Result
    CFG --> Result
    Loop --> Result
    Stack --> Result
```

The MergeProcessor:
- Creates phi functions for variables with different values on different paths
- Merges program state consistently across different execution paths
- Handles cycles in the control flow graph
- Ensures proper stack memory management in loops
- Maintains debug information when enabled

Sources: [tools/src/main/scala/scala/scalanative/interflow/MergeProcessor.scala:9-614]()

### Built-in Function Optimization (Intrinsics)

The Intrinsics component provides optimized implementations for frequently used functions:

```mermaid
flowchart TD
    Call["Function Call"] --> Match["Match Known Function?"]
    
    Match -- "Yes" --> Categories["Intrinsic Categories"]
    Match -- "No" --> Standard["Standard Call"]
    
    subgraph "Categories"
        Array["Array Operations (length, access, update)"]
        Class["Class Operations (getClass, isAssignableFrom)"]
        Math["Math Operations (sin, cos, sqrt, pow)"]
        Boxing["Boxing/Unboxing Operations"]
        BitOps["Bit Operations (bitCount, reverseBytes)"]
    end
    
    Categories --> Array
    Categories --> Class
    Categories --> Math
    Categories --> Boxing
    Categories --> BitOps
    
    Array --> Optimized["Optimized Implementation"]
    Class --> Optimized
    Math --> Optimized
    Boxing --> Optimized
    BitOps --> Optimized
```

Intrinsics provide:
- Compile-time evaluation of known functions with constant arguments
- Direct lowering to efficient operations
- Specialized handling for core Java/Scala operations
- Elimination of unnecessary operations

Sources: [tools/src/main/scala/scala/scalanative/interflow/Intrinsics.scala:8-206]()

## Program State Representation

During optimization, Interflow maintains a sophisticated state representation that tracks values, objects, and operations:

```mermaid
classDiagram
    class State {
        +blockId: nir.Local
        +fresh: nir.Fresh
        +heap: Map[Addr, Instance]
        +locals: Map[nir.Local, nir.Val]
        +delayed: Map[nir.Op, nir.Val]
        +emitted: Map[nir.Op, nir.Val.Local]
        +emit: nir.InstructionBuilder
        +allocClass()
        +allocArray()
        +allocBox()
        +delay()
        +emit()
        +materialize()
    }
    
    class Instance {
        +ty: nir.Type
        +srcPosition: nir.SourcePosition
        +scopeId: nir.ScopeId
        +clone()
    }
    
    class VirtualInstance {
        +kind: Kind
        +cls: Class
        +values: Array[nir.Val]
        +zone: Option[nir.Val]
    }
    
    class DelayedInstance {
        +delayedOp: nir.Op
    }
    
    class EscapedInstance {
        +escapedValue: nir.Val
    }
    
    State --> "0..*" Instance : contains
    Instance <|-- VirtualInstance
    Instance <|-- DelayedInstance
    Instance <|-- EscapedInstance
```

The state includes:
- **Virtual instances**: Objects created and tracked during optimization
- **Delayed operations**: Operations that can't be fully evaluated at compile time
- **Escaped instances**: Objects that have escaped optimization scope
- **Local variables**: Current values of local variables
- **Emitted instructions**: Instructions generated during optimization

Sources: [tools/src/main/scala/scala/scalanative/interflow/State.scala:9-535](), [tools/src/main/scala/scala/scalanative/interflow/Instance.scala:1-74]()

## Optimization Process Flow

The overall optimization process follows this flow:

```mermaid
flowchart TD
    Entry["Entry Points"] --> Visit["Visit Reachable Methods"]
    
    Visit --> Method["Process Method"]
    
    subgraph "Method Optimization"
        State["Create Initial State"]
        Process["Process Basic Blocks"]
        Eval["Evaluate Instructions"]
        Inline["Inline Calls"]
        Merge["Merge Control Flow"]
        DCE["Dead Code Elimination"]
    end
    
    Method --> State
    State --> Process
    Process --> Eval
    Eval --> Inline
    Inline --> Merge
    Merge --> DCE
    
    DCE --> Next{"More Methods?"}
    Next -- "Yes" --> Method
    Next -- "No" --> Result["Optimized Program"]
```

1. Start from program entry points
2. Identify reachable methods to optimize
3. For each method:
   - Create initial program state
   - Process basic blocks
   - Evaluate instructions
   - Inline function calls where beneficial
   - Handle control flow merges
   - Apply dead code elimination
4. Produce optimized NIR code

Sources: [tools/src/main/scala/scala/scalanative/interflow/Visit.scala:8-206](), [tools/src/main/scala/scala/scalanative/interflow/Opt.scala:9-191]()

## Dead Code Elimination

The UseDef analysis identifies and removes unused code:

```mermaid
flowchart TD
    CFG["Control Flow Graph"] --> UseDef["Use-Definition Analysis"]
    
    subgraph "UseDef Process"
        Defs["Compute Definitions"]
        Uses["Compute Uses"]
        Mark["Mark Live Code"]
        Prune["Prune Dead Code"]
    end
    
    UseDef --> Defs
    Defs --> Uses
    Uses --> Mark
    Mark --> Prune
    
    Prune --> Optimized["Optimized CFG"]
```

The process works by:
1. Building a graph of definitions and uses
2. Starting from essential operations (those with side effects or that contribute to results)
3. Marking code as "live" if it's needed
4. Removing any code that wasn't marked as live

Sources: [tools/src/main/scala/scala/scalanative/interflow/UseDef.scala:8-174]()

## Exception Handling and Safety Mechanisms

Interflow includes mechanisms to handle optimization failures and ensure correctness:

1. **Bailout Mechanism**: If optimization becomes too complex or encounters unsupported features, it bails out and uses the original unoptimized method.

2. **Stack Memory Management**: Special handling for stack allocations, particularly in loops, to prevent stack overflow through insertion of stack save/restore operations.

3. **Debug Information Preservation**: When configured to preserve debug information, Interflow maintains local variable names and lexical scopes through transformations.

Sources: [tools/src/main/scala/scala/scalanative/interflow/MergePostProcessor.scala:8-226]()

## Performance Considerations

Several aspects of the optimizer affect performance:

1. **Optimization Mode Selection**: More aggressive modes provide better runtime performance but increase compilation time.

2. **Inlining Thresholds**: The `smallFunctionSize`, `maxCallerSize`, `maxCalleeSize`, and `maxInlineDepth` parameters control inlining decisions and affect both compilation and runtime performance.

3. **Pure Functions**: Functions without side effects (pure functions) can be more aggressively optimized.

4. **Virtual Calls**: Polymorphic method calls that can't be specialized remain a performance bottleneck.

Sources: [tools/src/main/scala/scala/scalanative/interflow/Inline.scala:10-15]()

## Summary

Interflow is a powerful optimizer that performs multiple optimization passes on NIR code:

1. **Constant folding and propagation** through the Eval engine
2. **Function inlining** based on function size and annotations
3. **Polymorphic call specialization** for virtual methods with few implementations
4. **Control flow optimization** with the MergeProcessor
5. **Built-in function optimization** via Intrinsics
6. **Dead code elimination** using use-definition analysis

The optimization level can be configured based on the needs of the application, trading off compilation time, code size, and runtime performance.

This optimization phase is a critical part of Scala Native's compilation pipeline, bridging the gap between high-level Scala code and efficient machine code generation.

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/lang/Math.scala](javalib/src/main/scala/java/lang/Math.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb)
- [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala](nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala](nativelib/src/main/scala/scala/scalanative/runtime/package.scala)
- [nir/src/main/scala/scala/scalanative/nir/Rt.scala](nir/src/main/scala/scala/scalanative/nir/Rt.scala)
- [unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala](unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala)
- [unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala](unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala)
- [unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala](unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala)
- [unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala](unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala)
- [unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala](unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala)

</details>



The Scala Native Runtime System provides the core infrastructure necessary for running compiled Scala code as native binaries. It manages essential operations such as memory allocation and garbage collection, threading, exception handling, and runtime type information. 

For information about how the runtime system integrates with the compilation process, see [Compiler Pipeline](#3).

## Architecture Overview

The runtime system serves as the foundation for all Scala Native applications, bridging compiled code and the underlying operating system.

```mermaid
classDiagram
    class Runtime {
        +getRuntime()
        +addShutdownHook()
        +exit()
    }
    
    class GC {
        +alloc()
        +collect()
        +init()
        +getInitHeapSize()
        +getMaxHeapSize()
        +getUsedHeapSize()
    }
    
    class Thread {
        +start()
        +run()
        +join()
        +interrupt()
    }
    
    class Throwable {
        +getMessage()
        +getStackTrace()
        +printStackTrace()
    }
    
    class Backtrace {
        +decodePosition()
    }
    
    Runtime --> GC
    Runtime --> Thread
    Throwable --> Backtrace
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/GC.scala](), [javalib/src/main/scala/java/lang/Throwables.scala]()

## Garbage Collection

Scala Native implements several garbage collectors that share a common interface. The garbage collector handles memory allocation, tracks object references, and reclaims memory when objects are no longer needed.

### GC Interface

All garbage collectors implement a common interface defined in the runtime system:

```mermaid
graph TD
    subgraph "GC Interface"
        init["scalanative_GC_init()"]
        alloc["scalanative_GC_alloc()"]
        collect["scalanative_GC_collect()"]
        heap["scalanative_GC_get_used_heapsize()"]
        roots["scalanative_GC_add_roots()"]
    end
    
    subgraph "GC Implementations"
        CommixGC["CommixGC"]
        ImmixGC["ImmixGC"]
        BoehmGC["BoehmGC"]
        NoneGC["NoneGC"]
    end
    
    init --> CommixGC
    init --> ImmixGC
    init --> BoehmGC
    init --> NoneGC
    
    alloc --> CommixGC
    alloc --> ImmixGC
    alloc --> BoehmGC
    alloc --> NoneGC
    
    collect --> CommixGC
    collect --> ImmixGC
    collect --> BoehmGC
    collect --> NoneGC
```

Sources: [nativelib/src/main/resources/scala-native/gc/shared/ScalaNativeGC.h](), [nativelib/src/main/scala/scala/scalanative/runtime/GC.scala]()

### Available Garbage Collectors

Scala Native provides four garbage collectors:

1. **Commix GC**: A concurrent mark-region garbage collector that supports multithreading.
2. **Immix GC**: A mark-region garbage collector optimized for single-threaded applications.
3. **Boehm GC**: A conservative garbage collector based on the Boehm-Demers-Weiser implementation.
4. **None GC**: A simple memory allocator that never frees memory (useful for short-lived programs).

The Commix and Immix collectors share similar design principles but Commix adds support for concurrent collection and multithreading.

Sources: [nativelib/src/main/resources/scala-native/gc/commix/CommixGC.c](), [nativelib/src/main/resources/scala-native/gc/immix/ImmixGC.c](), [nativelib/src/main/resources/scala-native/gc/boehm/gc.c](), [nativelib/src/main/resources/scala-native/gc/none/gc.c]()

### Memory Management

Each garbage collector implementation provides mechanisms for memory management:

```mermaid
graph TD
    subgraph "Memory Management"
        Heap["Heap"]
        Alloc["Allocator"]
        LargeAlloc["LargeAllocator"]
        MemMap["Memory Mapping"]
    end
    
    Heap --> Alloc
    Heap --> LargeAlloc
    Heap --> MemMap
    
    subgraph "Heap Operations"
        Init["Heap_Init()"]
        Collect["Heap_Collect()"]
        Grow["Heap_Grow()"]
        GetSize["Heap_getMemoryUsed()"]
    end
    
    Init --> Heap
    Collect --> Heap
    Grow --> Heap
    GetSize --> Heap
```

Sources: [nativelib/src/main/resources/scala-native/gc/commix/Heap.c](), [nativelib/src/main/resources/scala-native/gc/immix/Heap.c](), [nativelib/src/main/resources/scala-native/gc/shared/MemoryMap.c]()

Key memory management features:

- **Heap initialization**: Set up memory regions for allocation
- **Object allocation**: Allocate memory for objects, arrays, and other data structures
- **Collection**: Identify and reclaim memory from unreachable objects
- **Heap growth**: Expand heap size when needed (up to configurable limits)
- **Memory mapping**: Interact with the operating system to request memory

### Configuration

Garbage collector behavior can be configured through environment variables:

- `GC_INITIAL_HEAP_SIZE`: Sets the initial heap size
- `GC_MAXIMUM_HEAP_SIZE`: Sets the maximum heap size
- `GC_THREAD_HEAP_BLOCK_SIZE`: Sets the block size for thread-local allocations

Sources: [nativelib/src/main/resources/scala-native/gc/shared/Parsing.h](), [nativelib/src/main/resources/scala-native/gc/commix/Heap.c:94-135]()

## Threading Model

Scala Native supports multithreading with a cooperative model for garbage collection. This allows for efficient concurrent execution while ensuring memory safety.

```mermaid
graph TD
    subgraph "Thread Management"
        Create["Thread Creation"]
        State["Thread State"]
        Yield["Yield Points"]
        Sync["Synchronization"]
    end
    
    Create --> POSIX["pthread_create"]
    Create --> Windows["CreateThread"]
    
    State --> Managed["Managed State"]
    State --> Unmanaged["Unmanaged State"]
    
    Yield --> Check["Check for GC"]
    Yield --> Wait["Wait if needed"]
    
    Sync --> Mutex["Mutexes"]
    Sync --> Atomic["Atomic Operations"]
```

Sources: [nativelib/src/main/resources/scala-native/gc/shared/ScalaNativeGC.h:69-84](), [nativelib/src/main/scala/scala/scalanative/runtime/ffi.scala]()

### Thread States

Threads in Scala Native can operate in two states:

1. **Managed State**: The thread executes Scala Native code, periodically checking for garbage collection events.
2. **Unmanaged State**: The thread executes external code (C functions, system calls) that cannot modify the GC state.

When threads transition between states, they notify the garbage collector via `scalanative_GC_set_mutator_thread_state()`.

Sources: [nativelib/src/main/resources/scala-native/gc/shared/ScalaNativeGC.h:82-83]()

### Thread Creation

Thread creation is managed through GC-aware wrappers:

- For POSIX systems: `scalanative_GC_pthread_create()`
- For Windows: `scalanative_GC_CreateThread()`

These functions register the new thread with the garbage collector to ensure proper memory management.

Sources: [nativelib/src/main/resources/scala-native/gc/commix/CommixGC.c:136-184](), [nativelib/src/main/resources/scala-native/gc/immix/ImmixGC.c:127-170]()

### GC Threads

The garbage collector uses dedicated threads for collection tasks:

```mermaid
graph TD
    subgraph "GC Threads"
        Master["Master GC Thread"]
        Workers["Worker GC Threads"]
    end
    
    subgraph "Collection Phases"
        Mark["Mark Phase"]
        Nullify["Nullify Phase"]
        Sweep["Sweep Phase"]
    end
    
    Master --> Mark
    Master --> Nullify
    Master --> Sweep
    
    Workers --> Mark
    Workers --> Nullify
    Workers --> Sweep
```

Sources: [nativelib/src/main/resources/scala-native/gc/commix/GCThread.c](), [nativelib/src/main/resources/scala-native/gc/commix/Phase.c]()

## Exception Handling

Scala Native implements a Java-compatible exception model with full stack trace support.

### Exception Hierarchy

The exception system follows the Java standard hierarchy:

```mermaid
graph TD
    Throwable["Throwable"]
    
    Throwable --> Error["Error"]
    Throwable --> Exception["Exception"]
    
    Error --> VirtualMachineError["VirtualMachineError"]
    Error --> LinkageError["LinkageError"]
    Error --> ThreadDeath["ThreadDeath"]
    
    VirtualMachineError --> OutOfMemoryError["OutOfMemoryError"]
    VirtualMachineError --> StackOverflowError["StackOverflowError"]
    
    Exception --> RuntimeException["RuntimeException"]
    Exception --> IOException["IOException"]
    
    RuntimeException --> NullPointerException["NullPointerException"]
    RuntimeException --> IllegalArgumentException["IllegalArgumentException"]
```

Sources: [javalib/src/main/scala/java/lang/Throwables.scala]()

### Stack Trace Generation

The runtime provides detailed stack traces using debug information when available:

```mermaid
graph TD
    subgraph "Stack Trace Generation"
        Throw["Exception thrown"]
        Capture["Capture stack trace"]
        Decode["Decode positions"]
        Format["Format for display"]
    end
    
    Throw --> Capture
    Capture --> Decode
    Decode --> Format
    
    subgraph "Debug Information"
        DWARF["DWARF Debug Info"]
        ELF["ELF Parser (Linux)"]
        MachO["MachO Parser (macOS)"]
    end
    
    Decode --> DWARF
    DWARF --> ELF
    DWARF --> MachO
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Backtrace.scala](), [javalib/src/main/scala/java/lang/StackTraceElement.scala]()

The stack trace generation process works as follows:

1. When an exception is thrown, the runtime captures the current execution stack.
2. The `Backtrace` class decodes memory addresses to source locations using debug information.
3. For each stack frame, it extracts class name, method name, file name, and line number.
4. This information is formatted into `StackTraceElement` objects and made available through the exception's `getStackTrace()` method.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/unwind.scala]()

### Debug Information Support

The quality of stack traces depends on the available debug information:

- On Linux and macOS with debug symbols enabled, file names and line numbers are available.
- Without debug symbols, only method names are shown with "Unknown Source" as the location.

The runtime can read DWARF debug information from both ELF (Linux) and MachO (macOS) binary formats.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/dwarf/DWARF.scala](), [nativelib/src/main/scala/scala/scalanative/runtime/dwarf/ELF.scala](), [nativelib/src/main/scala/scala/scalanative/runtime/dwarf/macho.scala]()

## Module Initialization

Scala Native implements safe singleton initialization for modules (Scala objects). This ensures proper initialization order and handles errors during initialization.

```mermaid
graph TD
    subgraph "Module Loading"
        Check["Check if loaded"]
        Initialize["Initialize module"]
        Store["Store instance"]
        Error["Handle errors"]
    end
    
    Check -->|"Not loaded"| Initialize
    Check -->|"Already loaded"| Return["Return instance"]
    Initialize --> Store
    Initialize -->|"Exception thrown"| Error
    Store --> Return
    Error --> PropagateError["Propagate Error"]
```

Sources: [nativelib/src/main/resources/scala-native/module_load.c]()

The module initialization system:

1. Checks if the module is already initialized
2. If not, allocates memory for the instance
3. Calls the module constructor
4. Handles any exceptions during initialization
5. Makes the initialized module available to other code

This system ensures thread safety when multiple threads attempt to access a module simultaneously.

Sources: [scripted-tests/run/module-init-exception/src/main/scala/Test.scala]()

## Signal Handling

The runtime system implements signal handlers to provide useful diagnostics when fatal errors occur (segmentation faults, illegal instructions, etc.).

When a fatal signal is received, the runtime:

1. Captures the current stack trace
2. Formats the trace information
3. Outputs it to stderr
4. Exits with appropriate status code

Sources: [test-interface/src/main/scala/scala/scalanative/runtime/testinterface/signalhandling/SignalConfig.scala]()

## Summary

The Scala Native Runtime System provides essential services for executing Scala code natively:

1. **Garbage Collection**: Multiple GC implementations with a common interface
2. **Threading**: Support for multithreaded execution with GC integration
3. **Exception Handling**: Java-compatible exceptions with stack traces
4. **Module Initialization**: Thread-safe singleton initialization
5. **Signal Handling**: Useful diagnostics for fatal errors

These components work together to deliver a robust runtime environment for Scala Native applications, balancing performance with developer-friendly features like memory safety and detailed error information.

---

# Page: Core Runtime and Intrinsics

# Core Runtime and Intrinsics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/lang/Math.scala](javalib/src/main/scala/java/lang/Math.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb)
- [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala](nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala](nativelib/src/main/scala/scala/scalanative/runtime/package.scala)
- [nir/src/main/scala/scala/scalanative/nir/Rt.scala](nir/src/main/scala/scala/scalanative/nir/Rt.scala)
- [unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala](unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala)
- [unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala](unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala)
- [unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala](unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala)
- [unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala](unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala)
- [unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala](unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala)

</details>



## Purpose and Scope

This page documents the core runtime entrypoints and intrinsic functions that form the foundation of the Scala Native runtime system. The `scala.scalanative.runtime` package provides essential primitives that are called by generated code and higher-level runtime components. This includes program initialization, synchronization primitives, error handlers, and intrinsic functions that map directly to LLVM operations or native memory access.

For garbage collection and array memory layout, see [Memory Management and Arrays](#4.2). For threading implementations, see [Threading and Synchronization](#4.3). For exception stack trace generation, see [Exception Handling](#4.4). For how the compiler generates calls to these runtime functions, see [Code Generation and LLVM Backend](#3.5).

## Runtime Package Object

The `runtime` package object serves as the primary interface between generated code and the native runtime. It is implemented in [nativelib/src/main/scala/scala/scalanative/runtime/package.scala]().

### Initialization and Shutdown Flow

```mermaid
flowchart TD
    Start["Application Entry Point<br/>(Generated main)"]
    Init["runtime.init(argc, rawargv)"]
    SetupTLS["NativeThread.TLS.setupCurrentThreadInfo()"]
    SetupGuards["StackOverflowGuards.setup()"]
    CreateThread["Create java.lang.Thread for main"]
    ParseArgs["Parse command line arguments"]
    UserMain["Execute user main method"]
    Shutdown["runtime.onShutdown()"]
    DrainQueue["NativeExecutionContext.queue.helpComplete()"]
    CheckThreads{"Non-daemon threads<br/>running?"}
    Park["LockSupport.park()"]
    CloseGuards["StackOverflowGuards.close()"]
    Exit["Process exits"]

    Start --> Init
    Init --> SetupTLS
    SetupTLS --> SetupGuards
    SetupGuards --> CreateThread
    CreateThread --> ParseArgs
    ParseArgs --> UserMain
    UserMain --> Shutdown
    Shutdown --> DrainQueue
    DrainQueue --> CheckThreads
    CheckThreads -->|Yes| Park
    Park --> DrainQueue
    CheckThreads -->|No| CloseGuards
    CloseGuards --> Exit
```

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:57-89](), [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:94-130]()

The `runtime.init` function is called by generated code before the user's main method executes. It performs critical initialization:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `NativeThread.TLS.setupCurrentThreadInfo` | Initializes thread-local storage for the main thread, recording stack bottom |
| 2 | `StackOverflowGuards.setup` | Configures memory protection for stack overflow detection |
| 3 | `Thread.currentThread()` | Creates the main `java.lang.Thread` instance |
| 4 | Argument parsing | Converts C-style `argv` to Scala `Array[String]` |

The `runtime.onShutdown` function ensures graceful termination in multithreading mode by:
- Setting `shutdownThread` to identify which thread initiated shutdown
- Draining the `NativeExecutionContext` task queue
- Waiting for non-daemon threads to complete using `LockSupport.park()`
- Closing stack overflow guards

### Monitor Operations

The runtime provides synchronized block support through monitor operations called by generated code:

```scala
// Generated code pattern for synchronized blocks
runtime.enterMonitor(obj)
try {
  // synchronized block body
} finally {
  runtime.exitMonitor(obj)
}
```

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:23-36](), [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:38-52]()

These functions are marked `@alwaysinline` and conditionally compile to no-ops when multithreading is disabled:

| Function | Signature | Behavior (multithreading enabled) |
|----------|-----------|-----------------------------------|
| `enterMonitor` | `(obj: Object) => Unit` | Acquires monitor for object, creating `BasicMonitor` from lock word |
| `exitMonitor` | `(obj: Object) => Unit` | Releases monitor for object |
| `getMonitor` | `(obj: Object) => BasicMonitor` | Retrieves monitor from object's lock word offset |

The monitor is stored at `MemoryLayout.Object.LockWordOffset` within each object's memory layout.

### Error Throwing Functions

The runtime provides functions called by generated code when runtime errors occur. These are marked `@noinline` to reduce code size and simplify stack traces:

```mermaid
graph TD
    GenCode["Generated Code"]
    
    DivCheck{"Divisor == 0?"}
    ThrowDiv["throwDivisionByZero()"]
    
    NullCheck{"Object == null?"}
    ThrowNull["throwNullPointer()"]
    
    CastCheck{"Type check fails?"}
    ThrowCast["throwClassCast(from, to)"]
    
    BoundsCheck{"Index out of bounds?"}
    ThrowBounds["throwOutOfBounds(i, len)"]
    
    ReflCall{"Reflective method<br/>not found?"}
    ThrowNoMethod["throwNoSuchMethod(sig)"]
    
    StackGuard{"Stack guard<br/>triggered?"}
    ThrowStack["throwPendingStackOverflowError()"]
    
    GenCode --> DivCheck
    GenCode --> NullCheck
    GenCode --> CastCheck
    GenCode --> BoundsCheck
    GenCode --> ReflCall
    StackGuard --> ThrowStack
    
    DivCheck -->|Yes| ThrowDiv
    NullCheck -->|Yes| ThrowNull
    CastCheck -->|Yes| ThrowCast
    BoundsCheck -->|Yes| ThrowBounds
    ReflCall -->|Yes| ThrowNoMethod
```

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:183-231]()

| Function | Signature | Thrown Exception | Usage Context |
|----------|-----------|------------------|---------------|
| `throwDivisionByZero` | `() => Nothing` | `ArithmeticException` | Integer division/modulo by zero |
| `throwClassCast` | `(RawPtr, RawPtr) => Nothing` | `ClassCastException` | Failed type cast with RTTI names |
| `throwNullPointer` | `() => Nothing` | `NullPointerException` | Null dereference |
| `throwOutOfBounds` | `(Int, Int) => Nothing` | `ArrayIndexOutOfBoundsException` | Array access with invalid index |
| `throwNoSuchMethod` | `(String) => Nothing` | `NoSuchMethodException` | Reflective call resolution failure |
| `throwUndefined` | `() => Nothing` | `UndefinedBehaviorError` | Intrinsic stub invocation |
| `throwPendingStackOverflowError` | `() => Unit` | `StackOverflowError` | Stack overflow guard triggered (exported C function) |

The `throwPendingStackOverflowError` function is marked `@exported("scalanative_throwStackOverflowError")` for invocation from C signal handlers. It sets an `onCatchHandler` to reset stack guards when caught.

### Module Initialization

Scala Native implements thread-safe lazy initialization for singleton objects through two exported runtime functions:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: moduleSlot contains<br/>stack-allocated context
    
    Uninitialized --> Initializing: Thread A calls<br/>initializeModule
    
    Initializing --> Initialized: Constructor succeeds<br/>atomic_store(instance)
    Initializing --> Error: Constructor throws<br/>atomic_store(EIIE)
    
    Uninitialized --> Waiting: Thread B calls<br/>awaitForInitialization
    Waiting --> Waiting: cls.wait(1ms)<br/>spin count--
    Waiting --> Initialized: Load shows cls RTTI<br/>return instance
    Waiting --> Error: Load shows EIIE RTTI<br/>throw NCDFE
    Waiting --> TimeoutError: spin count == 0<br/>throw NCDFE
    
    Initialized --> [*]: Module ready
    Error --> [*]: Module unusable
    TimeoutError --> [*]: Deadlock detected
```

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:233-303]()

#### initializeModule

```scala
@exported("scalanative_initializeModule")
private[runtime] def initializeModule(
    ctor: CFuncPtr1[AnyRef, Unit],
    moduleInstance: AnyRef,
    moduleSlot: Ptr[AnyRef],
    cls: Class[_]
): AnyRef
```

Called by generated code to initialize a module (singleton object). The function:

1. Synchronizes on the module's `Class[_]` object
2. Invokes the constructor function pointer
3. Uses `atomic_store` with release semantics to publish the initialized instance
4. On exception, creates `ExceptionInInitializerError` and stores it instead
5. Returns the initialized module or re-throws the original error

#### waitForModuleInitialization

```scala
@exported("scalanative_awaitForInitialization")
private[runtime] def waitForModuleInitialization(
    moduleSlot: Ptr[AnyRef],
    cls: Class[_]
): AnyRef
```

Called when a thread finds a module is being initialized by another thread. The function:

1. Spins up to 32 times, using `atomic_load` with acquire semantics
2. Checks the RTTI of the loaded value:
   - If it matches `cls`, initialization succeeded → return instance
   - If it matches `ExceptionInInitializerError`, initialization failed → throw `NoClassDefFoundError`
   - Otherwise, still initializing → `cls.wait(1)` and continue
3. After exhausting spins, throws `NoClassDefFoundError` indicating potential deadlock

The use of atomic operations ensures proper memory ordering across threads without requiring locks during the common case of reading an already-initialized module.

## Intrinsics System

The `Intrinsics` object defines functions that are recognized by the compiler and replaced with efficient LLVM operations or inline assembly. These are never actually called—they serve as typed interfaces in Scala code that the compiler transforms during code generation.

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala]()

### Intrinsics Categories

```mermaid
graph TB
    subgraph "Stack Allocation"
        StackAllocT["stackalloc[T](): RawPtr"]
        StackAllocN["stackalloc[T](size: RawSize): RawPtr"]
    end
    
    subgraph "Unsigned Operations"
        DivUInt["divUInt(l: Int, r: Int): Int"]
        DivULong["divULong(l: Long, r: Long): Long"]
        RemUInt["remUInt(l: Int, r: Int): Int"]
        RemULong["remULong(l: Long, r: Long): Long"]
    end
    
    subgraph "Type Conversions"
        ByteToU["byteToUInt/byteToULong"]
        ShortToU["shortToUInt/shortToULong"]
        IntToU["intToULong"]
        UintToF["uintToFloat/ulongToFloat"]
        UintToD["uintToDouble/ulongToDouble"]
    end
    
    subgraph "Memory Operations"
        LoadOps["loadBoolean/loadByte/loadChar<br/>loadShort/loadInt/loadLong<br/>loadFloat/loadDouble<br/>loadRawPtr/loadObject"]
        StoreOps["storeBoolean/storeByte/storeChar<br/>storeShort/storeInt/storeLong<br/>storeFloat/storeDouble<br/>storeRawPtr/storeObject"]
        ElemPtr["elemRawPtr(ptr, offset): RawPtr"]
    end
    
    subgraph "Cast Operations"
        ObjCast["castObjectToRawPtr<br/>castRawPtrToObject"]
        IntFloat["castIntToFloat<br/>castFloatToInt"]
        LongDouble["castLongToDouble<br/>castDoubleToLong"]
        PtrInt["castRawPtrToInt/castIntToRawPtr<br/>castRawPtrToLong/castLongToRawPtr"]
        SizeCast["castRawSizeToInt/castIntToRawSize<br/>castRawSizeToLong/castLongToRawSize"]
    end
    
    subgraph "Type Information"
        SizeOf["sizeOf[T]: RawSize"]
        AlignOf["alignmentOf[T]: RawSize"]
        ClassField["classFieldRawPtr(obj, name): RawPtr"]
    end
    
    subgraph "Efficient Boxing"
        UnsignedOf["unsignedOf(Byte/Short/Int/Long/RawSize)"]
    end
    
    subgraph "High Precision Arithmetic"
        MultiplyH["multiplyHigh(x: Long, y: Long): Long"]
        UMultiplyH["unsignedMultiplyHigh(x: Long, y: Long): Long"]
    end
```

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:8-200]()

### Stack Allocation

```scala
def stackalloc[T](): RawPtr = intrinsic
def stackalloc[T](size: RawSize): RawPtr = intrinsic
```

These intrinsics allocate memory on the call stack with automatic deallocation. The single-element variant allocates `sizeOf[T]` bytes, while the sized variant allocates `sizeOf[T] * size` bytes. Stack-allocated memory is not garbage collected and becomes invalid when the function returns.

### Unsigned Arithmetic

Scala Native provides explicit unsigned operations since Scala primitives are signed:

| Intrinsic | Scala Equivalent | LLVM Operation |
|-----------|------------------|----------------|
| `divUInt(l, r)` | `l / r` (unsigned) | `udiv i32` |
| `divULong(l, r)` | `l / r` (unsigned) | `udiv i64` |
| `remUInt(l, r)` | `l % r` (unsigned) | `urem i32` |
| `remULong(l, r)` | `l % r` (unsigned) | `urem i64` |

### Type Conversions

Unsigned type conversions perform zero-extension rather than sign-extension:

```scala
// Sign extension (normal Scala)
val b: Byte = -1
val i: Int = b  // i = -1 (0xFFFFFFFF)

// Zero extension (intrinsic)
val b: Byte = -1
val i: Int = Intrinsics.byteToUInt(b)  // i = 255 (0x000000FF)
```

Conversions from unsigned to floating-point interpret the bit pattern as unsigned:

```scala
val u: Long = -1L  // 0xFFFFFFFFFFFFFFFF
val f: Double = Intrinsics.ulongToDouble(u)  // f = 18446744073709551615.0
```

### Memory Load and Store Operations

These intrinsics provide direct memory access without bounds checking or type safety:

```scala
// Loading from memory
val ptr: RawPtr = ...
val value: Int = Intrinsics.loadInt(ptr)

// Storing to memory
Intrinsics.storeInt(ptr, 42)

// Pointer arithmetic
val offset: RawSize = ...
val elementPtr: RawPtr = Intrinsics.elemRawPtr(ptr, offset)
```

The `loadObject` and `storeObject` intrinsics inform the garbage collector about object references, enabling proper tracing during collection.

### Cast Operations

Intrinsic casts reinterpret bit patterns without conversion:

```mermaid
graph LR
    subgraph "Reinterpretation Casts"
        IntFloat["Int ⟷ Float<br/>(32-bit reinterpret)"]
        LongDouble["Long ⟷ Double<br/>(64-bit reinterpret)"]
    end
    
    subgraph "Pointer Casts"
        ObjPtr["Object ⟷ RawPtr"]
        IntPtr["Int/Long ⟷ RawPtr"]
        SizePtr["RawSize ⟷ Int/Long"]
    end
    
    IntFloat --> BitPattern["Same bit pattern<br/>different type"]
    LongDouble --> BitPattern
    ObjPtr --> BitPattern
    IntPtr --> BitPattern
    SizePtr --> BitPattern
```

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:132-178]()

Example uses:
- `castIntToFloat`: IEEE 754 bit manipulation
- `castObjectToRawPtr`: Access object memory layout
- `castRawSizeToInt`: Platform-dependent size conversion

### Type Information Intrinsics

These intrinsics resolve type layout information at compile time:

| Intrinsic | Returns | Use Case |
|-----------|---------|----------|
| `sizeOf[T]` | `RawSize` | Memory allocation, buffer sizing |
| `alignmentOf[T]` | `RawSize` | Aligned memory allocation |
| `classFieldRawPtr(obj, "fieldName")` | `RawPtr` | Direct field access without reflection |

### Efficient Unsigned Boxing

The `unsignedOf` intrinsics enable zero-overhead conversion to unsigned types:

```scala
// Standard approach (creates intermediate objects)
val u: UInt = UInt(42)

// Intrinsic approach (direct box operation)
val u: UInt = Intrinsics.unsignedOf(42)
```

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:190-196]()

### High Precision Arithmetic

```scala
def multiplyHigh(x: Long, y: Long): Long = intrinsic
def unsignedMultiplyHigh(x: Long, y: Long): Long = intrinsic
```

These intrinsics compute the high 64 bits of a 128-bit multiplication result, essential for implementing `Math.multiplyHigh` and `Math.unsignedMultiplyHigh` (JDK 9+).

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:198-199](), [javalib/src/main/scala/java/lang/Math.scala:322-323](), [javalib/src/main/scala/java/lang/Math.scala:592-595]()

## LLVM Intrinsics Integration

While `scala.scalanative.runtime.Intrinsics` provides Scala-level intrinsics, the `scalanative.runtime.LLVMIntrinsics` object defines intrinsics that map directly to LLVM's intrinsic functions. These are used extensively in `java.lang.Math`.

### Math Operations Using LLVM Intrinsics

```mermaid
graph TD
    subgraph "Floating Point Operations"
        Abs["Math.abs(Double/Float)"]
        Sqrt["Math.sqrt"]
        Cos["Math.cos"]
        Sin["Math.sin"]
        Exp["Math.exp"]
        Log["Math.log"]
        Pow["Math.pow"]
        Ceil["Math.ceil"]
        Floor["Math.floor"]
        Rint["Math.rint"]
    end
    
    subgraph "LLVM Intrinsics"
        LLVMAbs["llvm.fabs.f64/f32"]
        LLVMSqrt["llvm.sqrt.f64"]
        LLVMCos["llvm.cos.f64"]
        LLVMSin["llvm.sin.f64"]
        LLVMExp["llvm.exp.f64"]
        LLVMLog["llvm.log.f64"]
        LLVMPow["llvm.pow.f64"]
        LLVMCeil["llvm.ceil.f64"]
        LLVMFloor["llvm.floor.f64"]
        LLVMRint["llvm.rint.f64"]
    end
    
    Abs --> LLVMAbs
    Sqrt --> LLVMSqrt
    Cos --> LLVMCos
    Sin --> LLVMSin
    Exp --> LLVMExp
    Log --> LLVMLog
    Pow --> LLVMPow
    Ceil --> LLVMCeil
    Floor --> LLVMFloor
    Rint --> LLVMRint
    
    subgraph "Overflow Detection"
        AddExact["Math.addExact"]
        SubExact["Math.subtractExact"]
        MulExact["Math.multiplyExact"]
    end
    
    subgraph "LLVM Overflow Intrinsics"
        LLVMSAdd["llvm.sadd.with.overflow"]
        LLVMSSub["llvm.ssub.with.overflow"]
        LLVMSMul["llvm.smul.with.overflow"]
    end
    
    AddExact --> LLVMSAdd
    SubExact --> LLVMSSub
    MulExact --> LLVMSMul
```

**Sources**: [javalib/src/main/scala/java/lang/Math.scala:16-20](), [javalib/src/main/scala/java/lang/Math.scala:47-57](), [javalib/src/main/scala/java/lang/Math.scala:304-317]()

### Overflow-Checked Arithmetic

LLVM provides intrinsics that return both the arithmetic result and an overflow flag:

```scala
@inline def addExact(a: Int, b: Int): Int = {
  val overflow = `llvm.sadd.with.overflow.i32`(a, b)
  if (overflow.flag) throw new ArithmeticException("Integer overflow")
  else overflow.value
}
```

The intrinsic returns a structure with two fields:
- `value`: The arithmetic result (wrapping on overflow)
- `flag`: Boolean indicating whether overflow occurred

**Sources**: [javalib/src/main/scala/java/lang/Math.scala:47-57](), [javalib/src/main/scala/java/lang/Math.scala:517-527]()

### Floating Point Special Cases

Some operations require additional logic beyond the LLVM intrinsic:

```scala
@inline def max(a: Double, b: Double): Double = {
  if (a.isNaN() || b.isNaN()) Double.NaN
  else {
    val mx = `llvm.maxnum.f64`(a, b)
    if ((a != b) || (mx != 0.0)) mx
    else {
      // Discriminate between +0.0 and -0.0
      if (Double.doubleToRawLongBits(a) == 0L) a
      else b
    }
  }
}
```

This handles:
- NaN propagation (not handled by `llvm.maxnum`)
- IEEE 754 signed zero semantics

**Sources**: [javalib/src/main/scala/java/lang/Math.scala:239-250](), [javalib/src/main/scala/java/lang/Math.scala:272-283]()

### Fused Multiply-Add

```scala
@alwaysinline def fma(a: Double, b: Double, c: Double): Double = 
  `llvm.fma.f64`(a, b, c)
```

The `llvm.fma` intrinsic computes `(a * b) + c` with a single rounding operation, providing higher precision than separate multiply and add operations.

**Sources**: [javalib/src/main/scala/java/lang/Math.scala:202-206]()

## Usage Patterns

### Generated Code Integration

The compiler generates calls to runtime functions in specific contexts:

| Generated Call | Source Pattern | Purpose |
|----------------|----------------|---------|
| `runtime.enterMonitor(obj)` | `obj.synchronized { ... }` | Acquire object monitor |
| `runtime.throwDivisionByZero()` | `x / 0` or `x % 0` | Division by zero check |
| `runtime.throwNullPointer()` | `obj.field` when `obj == null` | Null pointer dereference |
| `runtime.throwClassCast(from, to)` | `obj.asInstanceOf[T]` (failed) | Invalid type cast |
| `runtime.throwOutOfBounds(i, len)` | `arr(i)` when `i < 0 \|\| i >= len` | Array bounds violation |
| `runtime.initializeModule(...)` | First access to singleton object | Thread-safe lazy init |

### Array Implementation Usage

Arrays extensively use intrinsics for memory operations:

```scala
// In BooleanArray
@inline def apply(i: Int): Boolean = loadBoolean(atRaw(i))
@inline def update(i: Int, value: Boolean): Unit = storeBoolean(atRaw(i), value)

@inline def atRawUnsafe(i: Int): RawPtr = {
  val rawptr = castObjectToRawPtr(this)
  elemRawPtr(rawptr, MemoryLayout.Array.ValuesOffset + 1 * i)
}
```

This pattern:
1. Casts the array object to a raw pointer
2. Computes element address using `elemRawPtr` with stride
3. Loads/stores using type-specific intrinsics

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:183-190]()

### Pointer Arithmetic in Runtime

The runtime package object provides convenience wrappers:

```scala
@alwaysinline def fromRawPtr[T](rawptr: RawPtr): Ptr[T] =
  Boxes.boxToPtr(rawptr)

@alwaysinline def toRawPtr[T](ptr: Ptr[T]): RawPtr =
  Boxes.unboxToPtr(ptr)
```

These allow idiomatic pointer manipulation in runtime code while maintaining type safety at the Scala level.

**Sources**: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:147-163]()

---

# Page: Memory Management and Arrays

# Memory Management and Arrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/lang/Math.scala](javalib/src/main/scala/java/lang/Math.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb)
- [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala](nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala](nativelib/src/main/scala/scala/scalanative/runtime/package.scala)
- [nir/src/main/scala/scala/scalanative/nir/Rt.scala](nir/src/main/scala/scala/scalanative/nir/Rt.scala)
- [unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala](unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala)
- [unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala](unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala)
- [unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala](unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala)
- [unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala](unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala)
- [unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala](unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala)

</details>



This document describes the memory management system in Scala Native, including array types and their memory layout, garbage collector implementations, and allocation strategies. For information about the runtime system in general, see [Runtime System](#4).

## Overview

Scala Native's memory management system consists of two major components:

1. **Array Types and Memory Layout**: Scala Native provides specialized array types for each primitive type and objects, with a specific memory layout that enables efficient access and garbage collection.

2. **Garbage Collectors**: Multiple garbage collector implementations with different performance characteristics and memory management approaches. Users can select the appropriate garbage collector based on their application's needs.

The available garbage collectors are:

- **None GC**: A dummy collector that never frees memory (for testing and debugging)
- **Boehm GC**: A conservative mark-sweep collector
- **Immix GC**: A mark-region collector with efficient memory utilization
- **Commix GC**: A parallel mark-region collector with improved concurrency

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/GC.scala:1-164](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:1-903](), [nativelib/src/main/resources/scala-native/gc/shared/ScalaNativeGC.h:1-99]()

## Array Types and Memory Layout

Scala Native provides specialized array implementations for each primitive type and objects. All arrays share a common base class `Array[T]` but have type-specific implementations that optimize memory layout and access patterns.

### Array Type Hierarchy

The following array types are available:

| Array Type | Element Type | Stride (bytes per element) | Class Name |
|------------|--------------|----------------------------|------------|
| `BooleanArray` | `Boolean` | 1 | `scala.scalanative.runtime.BooleanArray` |
| `CharArray` | `Char` | 2 | `scala.scalanative.runtime.CharArray` |
| `ByteArray` | `Byte` | 1 | `scala.scalanative.runtime.ByteArray` |
| `ShortArray` | `Short` | 2 | `scala.scalanative.runtime.ShortArray` |
| `IntArray` | `Int` | 4 | `scala.scalanative.runtime.IntArray` |
| `LongArray` | `Long` | 8 | `scala.scalanative.runtime.LongArray` |
| `FloatArray` | `Float` | 4 | `scala.scalanative.runtime.FloatArray` |
| `DoubleArray` | `Double` | 8 | `scala.scalanative.runtime.DoubleArray` |
| `ObjectArray` | `Object` | 4/8 (pointer size) | `scala.scalanative.runtime.ObjectArray` |
| `BlobArray` | `Byte` | 1 | `scala.scalanative.runtime.BlobArray` |

**Diagram: Array Type Hierarchy**

```mermaid
classDiagram
    class Array_T {
        <<abstract>>
        +length: Int
        +stride: Int
        +at(i: Int): Ptr[T]
        +atRaw(i: Int): RawPtr
        +apply(i: Int): T
        +update(i: Int, value: T): Unit
        +clone(): Array[T]
    }
    
    class BooleanArray {
        +stride: Int = 1
        +apply(i: Int): Boolean
        +update(i: Int, value: Boolean)
    }
    
    class IntArray {
        +stride: Int = 4
        +apply(i: Int): Int
        +update(i: Int, value: Int)
    }
    
    class ObjectArray {
        +stride: Int = sizeof[RawPtr]
        +apply(i: Int): Object
        +update(i: Int, value: Object)
    }
    
    class BlobArray {
        +stride: Int = 1
        +scannableLimit: Int
        +apply(i: Int): Byte
        +update(i: Int, value: Byte)
    }
    
    Array_T <|-- BooleanArray
    Array_T <|-- IntArray
    Array_T <|-- ObjectArray
    Array_T <|-- BlobArray
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:37-72](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:172-204](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:456-488](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:740-772](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:811-864]()

### Memory Layout

Each array instance has a specific memory layout that consists of metadata followed by the array data:

**Diagram: Array Memory Layout**

```mermaid
graph TB
    subgraph ArrayObject["Array Object Memory Layout"]
        Header["Object Header<br/>(Class pointer)"]
        LockWord["Lock Word<br/>(MemoryLayout.Object.LockWordOffset)"]
        Length["Length<br/>(MemoryLayout.Array.LengthOffset)"]
        Stride["Stride<br/>(MemoryLayout.Array.StrideOffset)"]
        Values["Array Values<br/>(MemoryLayout.Array.ValuesOffset)<br/>stride * length bytes"]
    end
    
    Header --> LockWord
    LockWord --> Length
    Length --> Stride
    Stride --> Values
```

The memory layout constants define the offsets for each field:

- **LengthOffset**: Offset to the length field (number of elements)
- **StrideOffset**: Offset to the stride field (bytes per element)
- **ValuesOffset**: Offset to the start of the array data

Arrays use these offsets to compute element addresses:

```
element_address = array_base + MemoryLayout.Array.ValuesOffset + (index * stride)
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:42-46](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:176-186](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:325-328]()

### Array Allocation

Arrays are allocated using the `alloc` factory methods in the companion objects of each array type. The allocation process involves:

1. Check if length is negative (throw `NegativeArraySizeException`)
2. Call `GC.alloc_array(classOf[ArrayType], length, stride)`
3. Initialize array metadata (length, stride)
4. Return the array object

**Standard Allocation**

```scala
IntArray.alloc(length: Int): IntArray
```

Uses the garbage collector to allocate array memory. The GC tracks the array for collection.

**Zone Allocation**

```scala
IntArray.alloc(length: Int, zone: SafeZone): IntArray
```

Allocates the array in a `SafeZone` for deterministic deallocation. The array is freed when the zone is closed.

**Snapshot Allocation**

```scala
IntArray.snapshot(length: Int, data: RawPtr): IntArray
```

Creates a new array and copies data from a raw pointer. Useful for interop with C libraries.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:208-216](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:218-230](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:231-241]()

### Array Operations

**Element Access**

Arrays provide bounds-checked and unchecked element access:

- `apply(i: Int)`: Bounds-checked read
- `update(i: Int, value: T)`: Bounds-checked write
- `atRawUnsafe(i: Int)`: Unchecked raw pointer to element
- `at(i: Int)`: Bounds-checked pointer to element

The implementation uses intrinsics for low-level memory access:

```scala
def apply(i: Int): Int = loadInt(atRaw(i))
def update(i: Int, value: Int): Unit = storeInt(atRaw(i), value)
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:472](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:474](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:467-469]()

**Array Copy**

The `Array.copy` method provides efficient bulk copy operations between arrays:

```scala
Array.copy(from: Array[_], fromPos: Int, to: Array[_], toPos: Int, len: Int)
```

The implementation uses `ffi.memmove` for efficient memory copying, which handles overlapping regions correctly.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:95-118]()

**Array Cloning**

Each array type implements `clone()` to create a shallow copy:

1. Allocate a new array with the same length
2. Use `ffi.memcpy` to copy the data
3. For `BlobArray`, also copy the `scannableLimit`

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:192-204](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:851-863]()

### BlobArray: Conservatively Scanned Arrays

`BlobArray` is a special array type that differs from `ByteArray` in how it's scanned by the garbage collector. While both store bytes, `BlobArray` is conservatively scanned for potential object pointers.

**Key Features:**

- **Conservative Scanning**: The GC scans the array contents for potential object references
- **Scannable Limit**: Allows limiting how much of the array is scanned to improve GC performance
- **Use Case**: Storing data that may contain object pointers, such as serialized data or FFI buffers

**Scannable Limit API:**

```scala
val blob = BlobArray.alloc(1024)
blob.scannableLimit = 512  // Only scan first 512 bytes
blob.withScannableLimit(256)  // Fluent API
```

The scannable limit is stored in the stride field with a negative value to distinguish it from regular stride. This is an optimization that reuses the metadata field.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:811-831](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:868-877]()

## GC Interface

All garbage collectors in Scala Native implement a common interface defined in `GC.scala`. This interface provides methods for memory allocation, collection, and statistics.

### Key Interface Methods

| Method | Description |
|--------|-------------|
| `alloc` | Allocate memory for an object |
| `alloc_small` | Allocate memory for a small object |
| `alloc_large` | Allocate memory for a large object |
| `alloc_array` | Allocate memory for an array |
| `collect` | Perform garbage collection |
| `getInitHeapSize` | Get the initial heap size |
| `getMaxHeapSize` | Get the maximum heap size |
| `getUsedHeapSize` | Get the current used heap size |
| `setWeakReferencesCollectedCallback` | Set a callback for when weak references are collected |

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/GC.scala:12-39](), [nativelib/src/main/resources/scala-native/gc/shared/ScalaNativeGC.h:25-48]()

### Configuration

Garbage collectors can be configured through environment variables:

| Environment Variable | Description |
|----------------------|-------------|
| `GC_INITIAL_HEAP_SIZE` | Initial size of the heap |
| `GC_MAXIMUM_HEAP_SIZE` | Maximum size the heap can grow to |
| `GC_THREAD_HEAP_BLOCK_SIZE` | Block size for thread-local heaps (for multi-threaded GCs) |

Sources: [nativelib/src/main/resources/scala-native/gc/none/gc.c:43-51](), [nativelib/src/main/resources/scala-native/gc/immix/ImmixGC.c:91-100](), [nativelib/src/main/resources/scala-native/gc/commix/CommixGC.c:105-116]()

## GC Architecture

The diagram below shows the relationship between the GC interface and the various implementations:

```mermaid
classDiagram
    class GC {
        +alloc(info, size): RawPtr
        +alloc_small(info, size): RawPtr
        +alloc_large(info, size): RawPtr
        +alloc_array(info, length, stride): RawPtr
        +collect(): void
        +getInitHeapSize(): CSize
        +getMaxHeapSize(): CSize
        +getUsedHeapSize(): CSize
    }
    
    class BoehmGC {
        +alloc(info, size): RawPtr
        +collect(): void
        +Conservative garbage collection
    }
    
    class NoneGC {
        +alloc(info, size): RawPtr
        +collect(): void
        +Never frees memory
    }
    
    class ImmixGC {
        +alloc(info, size): RawPtr
        +collect(): void
        +Mark-region collection
    }
    
    class CommixGC {
        +alloc(info, size): RawPtr
        +collect(): void
        +Parallel mark-region collection
    }
    
    GC <|-- BoehmGC
    GC <|-- NoneGC
    GC <|-- ImmixGC
    GC <|-- CommixGC
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/GC.scala:12-39](), [nativelib/src/main/resources/scala-native/gc/shared/ScalaNativeGC.h:25-48]()

## Memory Layout

The region-based collectors (Immix and Commix) organize memory in a hierarchy of blocks and lines:

```mermaid
graph TD
    subgraph "Memory Hierarchy"
        Heap["Heap"] --> Blocks["Blocks (32KB each)"]
        Blocks --> Lines["Lines (128 bytes each)"]
        Lines --> Objects["Objects"]
    end
    
    subgraph "Metadata"
        BlockMeta["BlockMeta"] --- BlockState["Block State (Free/Used/Recycled)"]
        LineMeta["LineMeta"] --- LineState["Line State (Free/Used/Marked)"]
        Bytemap["Bytemap"] --- ObjectHeaders["Object Headers"]
    end
    
    Blocks -.- BlockMeta
    Lines -.- LineMeta
    Objects -.- Bytemap
```

Sources: [nativelib/src/main/resources/scala-native/gc/immix/Heap.h:1-54](), [nativelib/src/main/resources/scala-native/gc/commix/Heap.h:1-98]()

## Available Garbage Collectors

### None GC

The None GC is a dummy garbage collector that never frees memory. It simply allocates memory in chunks and continues to request more memory as needed.

**Characteristics:**
- Never reclaims memory
- Simple implementation
- Useful for debugging or when no garbage collection is needed
- Will eventually run out of memory for long-running applications

**Implementation:**
- Allocates memory in fixed-size chunks
- Implements the GC interface with minimal functionality
- The `collect()` method does nothing

Sources: [nativelib/src/main/resources/scala-native/gc/none/gc.c:1-187]()

### Boehm GC

The Boehm GC is a conservative garbage collector that can find all reachable objects without exact information about the location of pointers.

**Characteristics:**
- Conservative collector (may retain some non-reachable objects)
- Mature and well-tested implementation
- Simple integration with Scala Native
- Supports multi-threading

**Implementation:**
- Uses the Boehm-Demers-Weiser garbage collector library
- Distinguishes between pointer-containing objects and atomic objects
- Provides basic statistics about the heap

Sources: [nativelib/src/main/resources/scala-native/gc/boehm/gc.c:1-122]()

### Immix GC

The Immix GC is a mark-region collector that manages memory in blocks and lines, which allows for efficient memory reclamation.

**Characteristics:**
- Mark-region collection
- Efficient memory utilization
- Better performance than Boehm for many workloads
- Line-based granularity for efficient partial collection

**Key Components:**
1. **Heap**: Manages the overall memory layout
2. **Allocator**: Handles small object allocation
3. **LargeAllocator**: Manages large object allocation
4. **Marker**: Performs the marking phase
5. **Block/Line Management**: Tracks the state of memory regions

**Collection Phases:**
1. Mark roots
2. Mark all reachable objects
3. Nullify weak references
4. Recycle blocks and lines

```mermaid
graph LR
    subgraph "Immix GC Cycle"
        Start["Start Collection"] --> MarkRoots["Mark Roots"]
        MarkRoots --> MarkReachable["Mark Reachable Objects"]
        MarkReachable --> NullifyWeakRefs["Nullify Weak References"]
        NullifyWeakRefs --> Recycle["Recycle Memory"]
        Recycle --> End["End Collection"]
    end
```

Sources: [nativelib/src/main/resources/scala-native/gc/immix/ImmixGC.c:1-184](), [nativelib/src/main/resources/scala-native/gc/immix/Heap.c:1-364](), [nativelib/src/main/resources/scala-native/gc/immix/Heap.h:1-54]()

### Commix GC

The Commix GC extends the Immix approach with parallel collection capabilities, making it more suitable for multi-threaded applications.

**Characteristics:**
- Parallel mark-region collection
- Improved concurrency
- Efficient memory utilization
- Best performance for multi-threaded applications

**Key Components:**
1. **Heap**: Extended with multi-threading support
2. **GCThread**: Manages parallel collection tasks
3. **Phase**: Coordinates collection phases across threads
4. **Synchronizer**: Handles synchronization between mutator and collector threads
5. **Marker/Sweeper**: Parallel marking and sweeping

**Collection Phases:**
1. Start mark phase
2. Mark roots in parallel
3. Mark reachable objects in parallel
4. Nullify weak references
5. Sweep memory in parallel
6. Post-sweep processing

```mermaid
sequenceDiagram
    participant Mutator as "Mutator Thread"
    participant Master as "GC Master Thread"
    participant Workers as "GC Worker Threads"
    
    Mutator->>Master: Start Collection
    activate Master
    Master->>Workers: Wake Workers
    activate Workers
    
    Master->>Master: Mark Roots
    Workers->>Workers: Mark Objects
    Master->>Master: Wait for Mark Completion
    
    Master->>Workers: Start Nullify Phase
    Workers->>Workers: Nullify Weak References
    
    Master->>Workers: Start Sweep Phase
    Workers->>Workers: Sweep Memory Regions
    Master->>Master: Post-Sweep Processing
    
    deactivate Workers
    Master->>Mutator: Collection Complete
    deactivate Master
```

Sources: [nativelib/src/main/resources/scala-native/gc/commix/CommixGC.c:1-198](), [nativelib/src/main/resources/scala-native/gc/commix/Heap.c:1-385](), [nativelib/src/main/resources/scala-native/gc/commix/Phase.c:1-194](), [nativelib/src/main/resources/scala-native/gc/commix/GCThread.c:1-279]()

## Thread Support

All garbage collectors in Scala Native provide some level of thread support, but with different implementations:

| Garbage Collector | Thread Support |
|-------------------|----------------|
| None GC | Basic thread awareness |
| Boehm GC | Full support via `GC_THREADS` |
| Immix GC | Cooperative multi-threading |
| Commix GC | Parallel collection with dedicated GC threads |

The GC interface includes methods specifically for thread support:

- `pthread_create`/`CreateThread`: Thread creation wrappers for POSIX/Windows
- `setMutatorThreadState`: Notify GC of thread state changes
- `yield`: Allow GC to stop the world for collection

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/GC.scala:67-86](), [nativelib/src/main/scala/scala/scalanative/runtime/GC.scala:108-120](), [nativelib/src/main/resources/scala-native/gc/immix/ImmixGC.c:128-182](), [nativelib/src/main/resources/scala-native/gc/commix/CommixGC.c:136-195]()

## Memory Management

### Heap Growth Strategy

All collectors (except None GC) implement a strategy for growing the heap when needed:

1. Start with an initial heap size (`GC_INITIAL_HEAP_SIZE`)
2. Collect garbage when memory is low
3. If free memory after collection is below a threshold, grow the heap
4. Continue growing until maximum heap size (`GC_MAXIMUM_HEAP_SIZE`)

```mermaid
graph TD
    Start["Allocation Request"] --> Check{"Enough Space?"}
    Check -->|"Yes"| Allocate["Allocate Memory"]
    Check -->|"No"| Collect["Collect Garbage"]
    Collect --> CheckAfter{"Enough Space Now?"}
    CheckAfter -->|"Yes"| Allocate
    CheckAfter -->|"No"| CheckGrow{"Can Grow Heap?"}
    CheckGrow -->|"Yes"| Grow["Grow Heap"]
    CheckGrow -->|"No"| OOM["Out of Memory Error"]
    Grow --> Allocate
```

Sources: [nativelib/src/main/resources/scala-native/gc/immix/Heap.c:211-233](), [nativelib/src/main/resources/scala-native/gc/commix/Heap.c:280-334]()

### Memory Mapping

All collectors use a common memory mapping layer that handles platform-specific memory allocation:

- Uses `mmap` on Unix-like systems
- Uses `VirtualAlloc` on Windows
- Handles memory alignment requirements
- Provides commit/decommit functionality on Windows

Sources: [nativelib/src/main/resources/scala-native/gc/shared/MemoryMap.c:1-134](), [nativelib/src/main/resources/scala-native/gc/shared/MemoryMap.h:1-20]()

## Performance Considerations

Different garbage collectors have different performance characteristics:

| Garbage Collector | Throughput | Latency | Memory Usage | Suitability |
|-------------------|------------|---------|--------------|-------------|
| None GC | Highest | Lowest | Highest | Debugging, short-lived applications |
| Boehm GC | Medium | Medium | Medium | General-purpose applications |
| Immix GC | High | Low | Low | Memory-constrained environments |
| Commix GC | Highest | Low | Low | Multi-threaded applications |

### Statistics

All garbage collectors provide statistics through JMX-like interfaces:

- `getInitHeapSize()`: Initial heap size
- `getMaxHeapSize()`: Maximum heap size
- `getUsedHeapSize()`: Current used heap size
- `stats_collection_total()`: Total number of collections
- `stats_collection_duration_total()`: Total time spent in garbage collection

These statistics can be useful for tuning garbage collection parameters.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/GC.scala:39-51](), [nativelib/src/main/resources/scala-native/gc/immix/ImmixGC.c:91-110](), [nativelib/src/main/resources/scala-native/gc/commix/CommixGC.c:105-124]()

## Conclusion

Scala Native provides a range of garbage collectors to suit different application needs. The choice of garbage collector can significantly impact the performance and behavior of Scala Native applications. Understanding the characteristics and configuration options of each collector can help developers optimize their applications.

---

# Page: Threading and Synchronization

# Threading and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/io/FileDescriptor.scala](javalib/src/main/scala/java/io/FileDescriptor.scala)
- [javalib/src/main/scala/java/io/FileInputStream.scala](javalib/src/main/scala/java/io/FileInputStream.scala)
- [javalib/src/main/scala/java/io/FileOutputStream.scala](javalib/src/main/scala/java/io/FileOutputStream.scala)
- [javalib/src/main/scala/java/io/FileReader.scala](javalib/src/main/scala/java/io/FileReader.scala)
- [javalib/src/main/scala/java/io/RandomAccessFile.scala](javalib/src/main/scala/java/io/RandomAccessFile.scala)
- [javalib/src/main/scala/java/lang/Math.scala](javalib/src/main/scala/java/lang/Math.scala)
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala](javalib/src/main/scala/java/lang/impl/PosixThread.scala)
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala](javalib/src/main/scala/java/lang/impl/WindowsThread.scala)
- [javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala](javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala)
- [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala)
- [javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala](javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala)
- [javalib/src/main/scala/java/nio/file/WindowsException.scala](javalib/src/main/scala/java/nio/file/WindowsException.scala)
- [javalib/src/main/scala/java/util/WindowsHelperMethods.scala](javalib/src/main/scala/java/util/WindowsHelperMethods.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb)
- [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala](nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala](nativelib/src/main/scala/scala/scalanative/runtime/package.scala)
- [nir/src/main/scala/scala/scalanative/nir/Rt.scala](nir/src/main/scala/scala/scalanative/nir/Rt.scala)
- [posixlib/src/main/resources/scala-native/poll.c](posixlib/src/main/resources/scala-native/poll.c)
- [posixlib/src/main/scala/scala/scalanative/posix/poll.scala](posixlib/src/main/scala/scala/scalanative/posix/poll.scala)
- [tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala](tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala)
- [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala](unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala)
- [unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala](unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala)
- [unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala](unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala)
- [unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala](unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala)
- [unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala](unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala)
- [unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala](unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala)

</details>



This document describes Scala Native's threading and synchronization infrastructure, including the platform abstraction layer, monitor implementation, park/unpark mechanism, and thread lifecycle management. The system provides JVM-compatible threading primitives while bridging to native POSIX and Windows threading APIs.

For information about memory management in multithreaded contexts, see [Memory Management and Arrays](#4.2). For process-level operations, see [Process Management](#5.5).

## Thread Abstraction Architecture

Scala Native implements threading through a platform-abstraction pattern where `NativeThread` serves as the interface and platform-specific implementations (`PosixThread`, `WindowsThread`) provide the concrete behavior.

```mermaid
graph TB
    subgraph "Java API Layer"
        Thread["java.lang.Thread"]
        LockSupport["java.util.concurrent.locks.LockSupport"]
        Synchronized["synchronized blocks"]
    end
    
    subgraph "Runtime Package"
        PackageObj["runtime.package"]
        EnterMonitor["enterMonitor(obj)"]
        ExitMonitor["exitMonitor(obj)"]
        GetMonitor["getMonitor(obj)"]
        InitModule["initializeModule()"]
    end
    
    subgraph "NativeThread Abstraction"
        NativeThread["NativeThread trait"]
        Companion["NativeThread.Companion"]
        TLS["NativeThread.TLS"]
        Registry["NativeThread.Registry"]
    end
    
    subgraph "Platform Implementations"
        PosixThread["PosixThread"]
        WindowsThread["WindowsThread"]
    end
    
    subgraph "Monitor System"
        BasicMonitor["BasicMonitor"]
        LockWord["LockWord in object header"]
    end
    
    subgraph "Native APIs"
        PThreads["pthread_*<br/>pthread_mutex_t<br/>pthread_cond_t"]
        WinThreads["CreateThread<br/>SetEvent<br/>WaitForSingleObject"]
    end
    
    Thread --> NativeThread
    LockSupport --> NativeThread
    Synchronized --> EnterMonitor
    Synchronized --> ExitMonitor
    
    EnterMonitor --> GetMonitor
    ExitMonitor --> GetMonitor
    GetMonitor --> BasicMonitor
    BasicMonitor --> LockWord
    
    NativeThread --> Companion
    Companion --> PosixThread
    Companion --> WindowsThread
    
    PosixThread --> PThreads
    WindowsThread --> WinThreads
    
    NativeThread --> TLS
    NativeThread --> Registry
```

**Sources:**
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala:25-462]()
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala:18-194]()
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:23-52]()

### NativeThread Companion Pattern

The `NativeThread.Companion` trait defines the factory interface for creating platform-specific thread instances. Each platform provides its own companion object implementing this interface.

| Platform | Companion Object | Implementation Class | Stack Size Source |
|----------|-----------------|---------------------|-------------------|
| POSIX/Linux/macOS | `PosixThread` | `PosixThread` | `pthread_attr_getstacksize()` |
| Windows | `WindowsThread` | `WindowsThread` | `GetSystemInfo().allocationGranularity` |

The companion pattern is selected at link-time based on `LinktimeInfo.isWindows`:

```mermaid
graph LR
    ThreadCtor["new Thread(runnable, stackSize)"]
    CreateImpl["NativeThread.Companion.create()"]
    
    PosixCompanion["PosixThread.create()"]
    WindowsCompanion["WindowsThread.create()"]
    
    PosixImpl["PosixThread instance"]
    WindowsImpl["WindowsThread instance"]
    
    ThreadCtor --> CreateImpl
    CreateImpl -->|"isWindows = false"| PosixCompanion
    CreateImpl -->|"isWindows = true"| WindowsCompanion
    
    PosixCompanion --> PosixImpl
    WindowsCompanion --> WindowsImpl
```

**Sources:**
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala:380-435]()
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala:167-185]()

## Monitor Synchronization

Monitors provide synchronized access to objects, implementing JVM's `synchronized` keyword semantics. Each object has an associated lock word in its header that coordinates monitor operations.

### Monitor Structure

The monitor system consists of:

1. **LockWord**: Located at a fixed offset in the object header (`MemoryLayout.Object.LockWordOffset`)
2. **BasicMonitor**: Wraps the lock word pointer and provides enter/exit operations
3. **Runtime functions**: `enterMonitor()` and `exitMonitor()` called by generated code

```mermaid
graph TB
    subgraph "Object Memory Layout"
        ObjHeader["Object Header"]
        ClassPtr["Class* (RTTI)"]
        LockWordField["Lock Word"]
        Fields["Object Fields..."]
        
        ObjHeader --> ClassPtr
        ObjHeader --> LockWordField
        ObjHeader --> Fields
    end
    
    subgraph "Monitor Operations"
        Enter["enterMonitor(obj)"]
        Exit["exitMonitor(obj)"]
        Get["getMonitor(obj)"]
        
        Enter --> Get
        Exit --> Get
    end
    
    subgraph "BasicMonitor"
        Constructor["BasicMonitor(lockWordPtr)"]
        EnterOp["enter(obj)"]
        ExitOp["exit(obj)"]
        
        Constructor --> EnterOp
        Constructor --> ExitOp
    end
    
    Get --> Constructor
    Constructor -->|"reads pointer at"| LockWordField
    
    EnterOp -->|"acquires"| LockWordField
    ExitOp -->|"releases"| LockWordField
```

The lock word pointer is computed as:
```scala
elemRawPtr(
  castObjectToRawPtr(obj),
  castIntToRawSize(MemoryLayout.Object.LockWordOffset)
)
```

**Sources:**
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:23-52]()

### Monitor Operations

Monitor operations are guarded by `isMultithreadingEnabled` checks. When multithreading is disabled, monitor operations are no-ops:

```mermaid
graph TD
    SyncBlock["synchronized(obj) { ... }"]
    CheckMT{"isMultithreadingEnabled?"}
    
    EnterCall["enterMonitor(obj)"]
    ExitCall["exitMonitor(obj)"]
    
    GetMon["getMonitor(obj)"]
    BasicMon["new BasicMonitor(lockPtr)"]
    
    EnterImpl["monitor.enter(obj)"]
    ExitImpl["monitor.exit(obj)"]
    
    ThrowISE["throw IllegalStateException"]
    
    SyncBlock -->|"generated code"| CheckMT
    CheckMT -->|"true"| EnterCall
    CheckMT -->|"false"| SyncBlock
    
    EnterCall --> GetMon
    GetMon --> BasicMon
    BasicMon --> EnterImpl
    
    SyncBlock -->|"finally block"| ExitCall
    ExitCall --> GetMon
    
    GetMon -->|"if !isMultithreadingEnabled"| ThrowISE
```

The `@alwaysinline` annotation ensures zero overhead for the multithreading check at compile time when the flag is known.

**Sources:**
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:23-52]()

## Park and Unpark Operations

The park/unpark mechanism supports `java.util.concurrent.locks.LockSupport` operations. It allows threads to efficiently block and be woken by other threads.

### POSIX Implementation

POSIX threads use condition variables with two configurations:
- **Relative time condition** (index 0): Uses `CLOCK_MONOTONIC` on Linux/BSD, `CLOCK_REALTIME` on macOS
- **Absolute time condition** (index 1): Always uses `CLOCK_REALTIME`

```mermaid
graph TB
    subgraph "PosixThread State"
        Counter["counter: Int<br/>(volatile)"]
        CondIdx["conditionIdx: Int<br/>(volatile)"]
        Lock["pthread_mutex_t"]
        Cond0["pthread_cond_t[0]<br/>(relative time)"]
        Cond1["pthread_cond_t[1]<br/>(absolute time)"]
    end
    
    subgraph "park(time, isAbsolute)"
        CheckCounter{"counter > 0?"}
        FastReturn["return (fast-path)"]
        
        TryLock["pthread_mutex_trylock()"]
        CheckAgain{"counter > 0?"}
        ResetCounter["counter = 0"]
        
        SelectCond{"time == 0?"}
        UseRelative["conditionIdx = 0<br/>pthread_cond_wait()"]
        UseAbsolute["conditionIdx = 1<br/>pthread_cond_timedwait()"]
        
        Unlock["pthread_mutex_unlock()"]
    end
    
    subgraph "unpark()"
        AcquireLock["pthread_mutex_lock()"]
        SetCounter["counter = 1"]
        SaveIdx["idx = conditionIdx"]
        ReleaseLock["pthread_mutex_unlock()"]
        
        CheckIdx{"idx != ConditionUnset?"}
        Signal["pthread_cond_signal(idx)"]
    end
    
    CheckCounter -->|"yes"| FastReturn
    CheckCounter -->|"no"| TryLock
    
    TryLock --> CheckAgain
    CheckAgain -->|"yes"| ResetCounter
    CheckAgain -->|"no"| SelectCond
    
    SelectCond -->|"yes"| UseRelative
    SelectCond -->|"no"| UseAbsolute
    
    UseRelative --> Unlock
    UseAbsolute --> Unlock
    
    AcquireLock --> SetCounter
    SetCounter --> SaveIdx
    SaveIdx --> ReleaseLock
    ReleaseLock --> CheckIdx
    CheckIdx -->|"yes"| Signal
```

**Sources:**
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala:114-190]()
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala:380-408]()

### Windows Implementation

Windows threads use event objects for park/unpark synchronization:

```mermaid
graph TB
    subgraph "WindowsThread State"
        ParkEvent["parkEvent: Handle<br/>(manual-reset event)"]
        SleepEvent["sleepEvent: Handle<br/>(auto-reset event)"]
    end
    
    subgraph "park(time, isAbsolute)"
        CalcTime["Calculate timeout<br/>(0 = infinite,<br/>negative = return,<br/>absolute to relative)"]
        
        CheckInterrupt{"interrupted or<br/>event signaled?"}
        Reset1["ResetEvent(parkEvent)"]
        
        SetState["state = ParkedWaiting<br/>or ParkedWaitingTimed"]
        Wait["WaitForSingleObject(parkEvent, timeout)"]
        Reset2["ResetEvent(parkEvent)"]
        RestoreState["state = Running"]
    end
    
    subgraph "unpark()"
        SetEvt["SetEvent(parkEvent)"]
    end
    
    CalcTime --> CheckInterrupt
    CheckInterrupt -->|"yes"| Reset1
    CheckInterrupt -->|"no"| SetState
    
    SetState --> Wait
    Wait --> Reset2
    Reset2 --> RestoreState
```

The Windows implementation uses `WaitForSingleObject()` with millisecond precision, converting nanosecond timeouts to milliseconds.

**Sources:**
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala:32-137]()

## Thread Lifecycle

### Thread Creation and Initialization

Thread creation follows a multi-step process involving TLS setup, stack guard initialization, and platform-specific thread spawning.

```mermaid
graph TB
    subgraph "Thread Construction"
        NewThread["new Thread(runnable)"]
        CreateNative["NativeThread.Companion.create()"]
        AllocState["Allocate thread state<br/>(PosixThread: mutex + 2 conds<br/>WindowsThread: 2 events)"]
        SpawnThread["Spawn native thread"]
    end
    
    subgraph "Thread Routine Entry"
        ThreadRoutine["threadRoutine(args)"]
        SetupTLS["TLS.setupCurrentThreadInfo()"]
        SetupGuards["StackOverflowGuards.setup()"]
        SetState["state = Running"]
        Registry["Register in NativeThread.Registry"]
    end
    
    subgraph "User Code Execution"
        RunRunnable["runnable.run()"]
        CatchExceptions["Catch exceptions"]
        UncaughtHandler["UncaughtExceptionHandler"]
    end
    
    subgraph "Thread Termination"
        OnTermination["onTermination()"]
        Unregister["Unregister from Registry"]
        CleanupState["Destroy mutexes/events"]
        NotifyShutdown["Notify shutdown thread"]
    end
    
    NewThread --> CreateNative
    CreateNative --> AllocState
    AllocState --> SpawnThread
    
    SpawnThread --> ThreadRoutine
    ThreadRoutine --> SetupTLS
    SetupTLS --> SetupGuards
    SetupGuards --> SetState
    SetState --> Registry
    
    Registry --> RunRunnable
    RunRunnable --> CatchExceptions
    CatchExceptions --> UncaughtHandler
    
    UncaughtHandler --> OnTermination
    OnTermination --> Unregister
    Unregister --> CleanupState
    CleanupState --> NotifyShutdown
```

**Thread-Local Storage Setup**

The TLS setup captures critical stack information for each thread:

```scala
NativeThread.TLS.setupCurrentThreadInfo(
  stackBottom = Intrinsics.stackalloc[Byte](),
  isMainThread = true/false,
  stackSize = userDefined or 0 /* detect */
)
```

This information is used for:
- Stack overflow detection
- Garbage collection stack scanning
- Thread identification

**Sources:**
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:57-89]()
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala:45-92]()
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala:51-68]()

### Stack Size Calculation

Thread stack sizes are calculated using a consistent algorithm across platforms:

| Priority | Source | Notes |
|----------|--------|-------|
| 1 | User-specified `stackSize` | From `Thread` constructor |
| 2 | `Thread.getDefaultStackSize()` | Static configuration |
| 3 | OS default | Platform-specific query |
| Minimum | `Thread.MinStackSize` | Enforced lower bound |

The calculation is performed in `NativeThread.calculateStackSize()`.

**Sources:**
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala:34-37]()
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala:27-30]()
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala:425-435]()
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala:177-185]()

### Thread Registry and Shutdown Coordination

The `NativeThread.Registry` tracks all alive threads and coordinates graceful shutdown:

```mermaid
graph TB
    subgraph "Main Thread Shutdown"
        MainExit["main() returns"]
        OnShutdown["onShutdown()"]
        SetShutdownThread["shutdownThread = current"]
        Fence["atomic_thread_fence(seq_cst)"]
    end
    
    subgraph "Shutdown Loop"
        DrainQueue["NativeExecutionContext.queue.helpComplete()"]
        PollThreads{"pollNonDaemonThreads()"}
        CheckQueue{"queue.nonEmpty?"}
        
        Park["LockSupport.park()"]
        Unpark["Unparked by terminating thread"]
    end
    
    subgraph "Thread Termination"
        ThreadFinish["Thread finishes"]
        UnregFromReg["Unregister from Registry"]
        CheckShutdown{"shutdownThread != null?"}
        UnparkShutdown["LockSupport.unpark(shutdownThread)"]
    end
    
    subgraph "Final Cleanup"
        AllDone["All non-daemon threads finished"]
        QueueEmpty["Queue empty"]
        GuardsClose["StackOverflowGuards.close()"]
    end
    
    MainExit --> OnShutdown
    OnShutdown --> SetShutdownThread
    SetShutdownThread --> Fence
    Fence --> DrainQueue
    
    DrainQueue --> PollThreads
    PollThreads -->|"threads exist"| Park
    PollThreads -->|"no threads"| CheckQueue
    
    CheckQueue -->|"yes"| DrainQueue
    CheckQueue -->|"no"| AllDone
    
    Park --> Unpark
    Unpark --> DrainQueue
    
    ThreadFinish --> UnregFromReg
    UnregFromReg --> CheckShutdown
    CheckShutdown -->|"yes"| UnparkShutdown
    
    AllDone --> QueueEmpty
    QueueEmpty --> GuardsClose
```

The shutdown mechanism ensures that:
1. All non-daemon threads complete execution
2. All enqueued tasks in `NativeExecutionContext` are processed
3. Stack overflow guards are cleaned up

**Sources:**
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:91-130]()

## Sleep Operations

Sleep operations provide both interruptible and non-interruptible variants with different implementation strategies.

### POSIX Sleep

POSIX threads implement two sleep mechanisms:

**Interruptible Sleep** uses `poll()` on a pipe for sub-millisecond precision and immediate interrupt response:

```mermaid
graph TB
    subgraph "sleepInterruptible(millis)"
        CreatePipe["pipe(pipefd)"]
        SetEvent["sleepInterruptEvent = write_fd"]
        
        SetupPoll["Setup pollfd:<br/>fd = read_fd<br/>events = POLLIN"]
        
        Loop{"millis > 0?"}
        SetStateTimed["state = ParkedWaitingTimed"]
        PollCall["poll(pollfd, 1, timeout)"]
        RestoreState["state = Running"]
        
        CheckInterrupt{"Thread.interrupted()?"}
        ThrowInterrupted["throw InterruptedException"]
        
        UpdateRemaining["millis = deadline - now"]
        
        ClosePipe["close(pipefd)"]
    end
    
    subgraph "interrupt() Handler"
        Write["write(sleepInterruptEvent, 1)"]
        TriggerPoll["Poll returns immediately"]
    end
    
    CreatePipe --> SetEvent
    SetEvent --> SetupPoll
    SetupPoll --> Loop
    
    Loop -->|"yes"| SetStateTimed
    SetStateTimed --> PollCall
    PollCall --> RestoreState
    RestoreState --> CheckInterrupt
    
    CheckInterrupt -->|"yes"| ThrowInterrupted
    CheckInterrupt -->|"no"| UpdateRemaining
    UpdateRemaining --> Loop
    
    Loop -->|"no"| ClosePipe
    
    Write --> TriggerPoll
    TriggerPoll --> PollCall
```

**Non-interruptible Sleep** uses `nanosleep()` with EINTR retry:

```scala
@tailrec def doSleep(requestedTime: Ptr[timespec]): Unit = {
  val remaining = stackalloc[timespec]()
  val status = nanosleep(requestedTime, remaining)
  if (!thread.isInterrupted()) {
    if (status == -1 && errno == EINTR)
      doSleep(remaining)  // Retry with remaining time
  }
}
```

**Sources:**
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala:192-259]()

### Windows Sleep

Windows threads use event-based sleep with `WaitForSingleObject()`:

```mermaid
graph TB
    subgraph "sleep(millis)"
        CalcDeadline["deadline = now + millis"]
        Loop{"!interrupted &&<br/>remaining > 0?"}
        
        SetStateTimed["state = ParkedWaitingTimed"]
        WaitEvt["WaitForSingleObject(sleepEvent, millis)"]
        
        CheckStatus{"status == WAIT_TIMEOUT?"}
        CalcRemaining["remaining = deadline - now"]
        
        RestoreState["state = Running"]
        ResetEvt["ResetEvent(sleepEvent)"]
    end
    
    subgraph "interrupt() Handler"
        SetEvent["SetEvent(sleepEvent)"]
    end
    
    subgraph "sleepNanos(nanos)"
        ConvertMillis["millis = nanos / 1_000_000"]
        SleepMillis["sleep(millis) if millis > 0"]
        SpinNanos["while nanoTime < deadline:<br/>SwitchToThread() or onSpinWait()"]
    end
    
    CalcDeadline --> Loop
    Loop -->|"yes"| SetStateTimed
    SetStateTimed --> WaitEvt
    
    WaitEvt --> CheckStatus
    CheckStatus -->|"timeout"| RestoreState
    CheckStatus -->|"signaled"| CalcRemaining
    CalcRemaining --> Loop
    
    Loop -->|"no"| RestoreState
    RestoreState --> ResetEvt
    
    SetEvent --> WaitEvt
    
    ConvertMillis --> SleepMillis
    SleepMillis --> SpinNanos
```

For sub-millisecond sleep (`sleepNanos`), Windows uses a hybrid approach:
1. Sleep milliseconds using events
2. Spin the remaining nanoseconds using `SwitchToThread()` or `Thread.onSpinWait()`

**Sources:**
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala:139-164]()

## Module Initialization

Module (singleton object) initialization is thread-safe through atomic operations and synchronized blocks. This ensures that module constructors run exactly once even under concurrent access.

### Initialization Protocol

The initialization uses a three-state protocol stored in the module slot:

| State | Module Slot Contains | Meaning |
|-------|---------------------|---------|
| Uninitialized | Stack-allocated context pointer | Initialization in progress |
| Success | Fully initialized module instance | Ready to use |
| Failure | `ExceptionInInitializerError` instance | Constructor threw exception |

```mermaid
graph TB
    subgraph "initializeModule(ctor, instance, slot, cls)"
        Sync["cls.synchronized"]
        TryCtor["ctor(moduleInstance)"]
        SaveSuccess["atomic_store(slot, instance)"]
        ReturnInstance["return instance"]
        
        CatchError["catch Throwable"]
        WrapError["ExceptionInInitializerError(error)"]
        SaveError["atomic_store(slot, error)"]
        Rethrow["throw error"]
    end
    
    subgraph "waitForModuleInitialization(slot, cls)"
        SyncWait["cls.synchronized"]
        SpinLoop["Spin up to 32 times"]
        LoadSlot["atomic_load(slot)"]
        
        CheckRTTI{"RTTI == cls?"}
        ReturnModule["return module (success)"]
        
        CheckError{"RTTI == ExceptionInInitializerError?"}
        ThrowNoCDEF["throw NoClassDefFoundError"]
        
        Wait["cls.wait(1 ms)"]
        DecrementSpin["spins -= 1"]
        
        CheckSpins{"spins > 0?"}
        ThrowTimeout["throw NoClassDefFoundError<br/>(timeout)"]
    end
    
    Sync --> TryCtor
    TryCtor -->|"success"| SaveSuccess
    SaveSuccess --> ReturnInstance
    
    TryCtor -->|"exception"| CatchError
    CatchError --> WrapError
    WrapError --> SaveError
    SaveError --> Rethrow
    
    SyncWait --> SpinLoop
    SpinLoop --> LoadSlot
    LoadSlot --> CheckRTTI
    
    CheckRTTI -->|"yes"| ReturnModule
    CheckRTTI -->|"no"| CheckError
    
    CheckError -->|"yes"| ThrowNoCDEF
    CheckError -->|"no"| Wait
    
    Wait --> DecrementSpin
    DecrementSpin --> CheckSpins
    
    CheckSpins -->|"yes"| LoadSlot
    CheckSpins -->|"no"| ThrowTimeout
```

The synchronization uses the `Class` object as the lock, ensuring:
1. Only one thread executes the constructor
2. Other threads wait efficiently using `Object.wait()`
3. Failures are propagated as `NoClassDefFoundError` with the original exception as cause

**Generated Code Integration**

The compiler generates initialization checks for module access:

```scala
// Generated module access pattern
object MyModule {
  private var _instance: MyModule = _
  
  def apply(): MyModule = {
    if (_instance == null) {
      runtime.initializeModule(
        ctor = ptr_to_constructor,
        moduleInstance = stack_allocated_context,
        moduleSlot = &_instance,
        cls = classOf[MyModule]
      )
    }
    _instance
  }
}
```

**Sources:**
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:233-303]()

## Runtime Integration

### Thread-Local Storage (TLS)

TLS stores per-thread information accessible from any context without explicit passing:

| Field | Type | Purpose |
|-------|------|---------|
| `stackBottom` | `RawPtr` | Bottom of thread's stack (for GC) |
| `stackSize` | `Int` | Stack size in bytes |
| `isMainThread` | `Boolean` | Main thread flag |
| Thread instance | `Thread` | Java thread object reference |

TLS is set up in two locations:
1. Main thread: In `runtime.init()` before user code runs
2. New threads: In thread routine before executing `Runnable`

**Sources:**
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:61-65]()

### Stack Overflow Guards

Stack overflow guards protect against stack overruns using platform-specific mechanisms (e.g., `mprotect` on POSIX, guard pages on Windows):

```mermaid
graph LR
    Setup["StackOverflowGuards.setup(isMainThread)"]
    Signal["SIGSEGV / Exception"]
    Handler["Signal handler"]
    Throw["throwPendingStackOverflowError()"]
    Catch["Catch handler"]
    Reset["StackOverflowGuards.reset()"]
    
    Setup --> Signal
    Signal --> Handler
    Handler --> Throw
    Throw --> Catch
    Catch --> Reset
```

The guards are:
- Set up in `runtime.init()` for main thread
- Set up in thread routine for new threads
- Closed in `runtime.onShutdown()` for cleanup

**Sources:**
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:66-66]()
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:129-129]()
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:223-230]()

### Multithreading Configuration Impact

The `isMultithreadingEnabled` link-time flag significantly affects binary size and behavior:

| Configuration | Types | Members | Total Symbols |
|---------------|-------|---------|---------------|
| Default (MT disabled) | 635 (Scala 3) | 3,134 | 3,769 |
| Multithreading enabled | 1,084 (Scala 3) | 6,732 | 7,816 |
| **Increase** | **+449 (+71%)** | **+3,598 (+115%)** | **+4,047 (+107%)** |

This dramatic increase is due to:
- Threading primitives (mutexes, condition variables, events)
- Monitor implementation
- Thread registry and synchronization
- Platform-specific thread APIs
- Atomic operations and memory fences

**Sources:**
- [tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala:59-64]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/lang/Math.scala](javalib/src/main/scala/java/lang/Math.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb)
- [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala](nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala](nativelib/src/main/scala/scala/scalanative/runtime/package.scala)
- [nir/src/main/scala/scala/scalanative/nir/Rt.scala](nir/src/main/scala/scala/scalanative/nir/Rt.scala)
- [unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala](unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala)
- [unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala](unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala)
- [unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala](unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala)
- [unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala](unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala)
- [unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala](unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala)

</details>



This page documents exception handling in Scala Native, covering how exceptions are thrown, caught, and propagated; how stack traces are generated; and how the system integrates with Scala's exception semantics. For information about the runtime system in general, see [Runtime System](#4).

## Overview

Scala Native implements exception handling that follows the JVM exception model. The system consists of several layers:

1. **Runtime throw functions** - Low-level functions in `scala.scalanative.runtime.package` that the compiler calls to throw common exceptions
2. **Java exception hierarchy** - Standard `java.lang.Throwable` and subclasses
3. **Stack trace capture** - Native stack unwinding and DWARF debug information processing
4. **Exception propagation** - LLVM's exception handling mechanism (invoke/landingpad instructions)

```mermaid
flowchart TB
    subgraph "Exception Handling Architecture"
        direction TB
        CompilerGen["Compiler-Generated Code<br/>(NIR → LLVM)"]
        RuntimeThrow["Runtime Throw Functions<br/>runtime.throwDivisionByZero()<br/>runtime.throwNullPointer()<br/>runtime.throwOutOfBounds()"]
        JavaExceptions["Java Exception Classes<br/>ArithmeticException<br/>NullPointerException<br/>ArrayIndexOutOfBoundsException"]
        StackTrace["Stack Trace Capture<br/>Backtrace.captureStackTrace()"]
        Propagation["Exception Propagation<br/>LLVM invoke/landingpad"]
        
        CompilerGen --> RuntimeThrow
        RuntimeThrow --> JavaExceptions
        JavaExceptions --> StackTrace
        JavaExceptions --> Propagation
    end
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:182-231]()
</thinking>

## Runtime Exception Throwing Mechanisms

The compiler generates calls to runtime throw functions defined in `scala.scalanative.runtime.package` for common exception scenarios. These functions are marked `@noinline` to reduce code size and provide consistent stack traces.

### Exception Throw Functions

| Function | Exception Type | Generated By | Purpose |
|----------|---------------|--------------|---------|
| `throwDivisionByZero()` | `ArithmeticException` | Division/modulo operations | Integer division by zero |
| `throwClassCast(from, to)` | `ClassCastException` | `asInstanceOf` operations | Invalid type cast |
| `throwNullPointer()` | `NullPointerException` | Field/method access | Null reference dereference |
| `throwUndefined()` | `UndefinedBehaviorError` | Intrinsics | Unreachable code or unimplemented features |
| `throwOutOfBounds(i, length)` | `ArrayIndexOutOfBoundsException` | Array access | Array index out of range |
| `throwNoSuchMethod(sig)` | `NoSuchMethodException` | Reflective calls | Missing method on reflective instantiation |

```mermaid
flowchart LR
    subgraph "Compiler-Generated Exception Throws"
        direction TB
        DivByZero["Division by zero<br/>x / 0"] -->|"calls"| ThrowDiv["runtime.throwDivisionByZero()"]
        NullDeref["Null dereference<br/>obj.field"] -->|"calls"| ThrowNull["runtime.throwNullPointer()"]
        ArrayOOB["Array access<br/>arr(i)"] -->|"calls"| ThrowBounds["runtime.throwOutOfBounds(i, length)"]
        ClassCast["Type cast<br/>obj.asInstanceOf[T]"] -->|"calls"| ThrowCast["runtime.throwClassCast(from, to)"]
        
        ThrowDiv -->|"throws"| ArithEx["new ArithmeticException"]
        ThrowNull -->|"throws"| NullEx["new NullPointerException"]
        ThrowBounds -->|"throws"| BoundsEx["new ArrayIndexOutOfBoundsException"]
        ThrowCast -->|"throws"| CastEx["new ClassCastException"]
    end
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:182-221]()

### Array Bounds Checking

Array operations in Scala Native include bounds checking. The `Array` class and its subclasses (e.g., `IntArray`, `ObjectArray`) invoke `atRaw(i)` which checks bounds before accessing elements:

```scala
@inline def atRaw(i: Int): RawPtr =
  if (i < 0 || i >= length) {
    throwOutOfBounds(i, length)
  } else {
    atRawUnsafe(i)
  }
```

The `Array.copy()` method also performs comprehensive bounds checking on source and destination positions and lengths.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:176-181](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:95-118]()

### Arithmetic Exception Throwing

Mathematical operations that can overflow or produce undefined results throw exceptions. The `java.lang.Math` class includes several "exact" methods that throw `ArithmeticException` on overflow:

```scala
@inline def addExact(a: Int, b: Int): Int = {
  val overflow = `llvm.sadd.with.overflow.i32`(a, b)
  if (overflow.flag) throw new ArithmeticException("Integer overflow")
  else overflow.value
}
```

Similar methods exist for `subtractExact`, `multiplyExact`, `negateExact`, `absExact`, and `powExact`.

Sources: [javalib/src/main/scala/java/lang/Math.scala:47-57](), [javalib/src/main/scala/java/lang/Math.scala:304-317](), [javalib/src/main/scala/java/lang/Math.scala:402-424]()
</thinking>

## Exception Class Hierarchy

Scala Native implements the standard Java exception hierarchy with `java.lang.Throwable` as the root:

```mermaid
classDiagram
    class Throwable {
        +getMessage() String
        +getCause() Throwable
        +getStackTrace() StackTraceElement[]
        +printStackTrace() void
        +fillInStackTrace() Throwable
    }
    class Error {
    }
    class Exception {
    }
    class RuntimeException {
    }
    
    Throwable <|-- Error
    Throwable <|-- Exception
    Exception <|-- RuntimeException
    
    class "runtime.Throwable" {
        #stackTrace StackTraceElement[]
        +fillInStackTrace() Throwable
    }
    
    "runtime.Throwable" <|-- Throwable
    
    note for RuntimeException "Subclasses: NullPointerException,\nArrayIndexOutOfBoundsException,\nClassCastException, etc."
    note for Error "Subclasses: StackOverflowError,\nOutOfMemoryError, etc."
```

The base `Throwable` class extends `scala.scalanative.runtime.Throwable`, which provides native stack trace capture functionality. The constructor determines whether to capture the stack trace based on the `writableStackTrace` parameter.

Sources: [nir/src/main/scala/scala/scalanative/nir/Rt.scala:10]()
</thinking>

## Stack Trace Generation

Stack traces provide debugging information showing the sequence of method calls leading to an exception. The system captures stack traces using native stack unwinding and maps program counter addresses to source locations using DWARF debugging information.

### Stack Trace Capture Process

```mermaid
flowchart TD
    subgraph "Stack Trace Capture Pipeline"
        direction TB
        ThrowExc["Exception thrown"] --> FillStack["fillInStackTrace() called"]
        FillStack --> Unwind["unwind API walks stack frames"]
        Unwind --> CapturePCs["Program counters collected"]
        CapturePCs --> MapPositions["PCs mapped to source positions"]
        MapPositions --> CreateElements["StackTraceElement objects created"]
        
        subgraph "DWARF Processing"
            LoadBinary["Load binary executable"] --> DetectFormat["Detect format (ELF/MachO)"]
            DetectFormat --> ParseDebug["Parse .debug_* sections"]
            ParseDebug --> BuildMapping["Build PC → source mapping"]
        end
        
        MapPositions --> LoadBinary
    end
```

When an exception is created, if `writableStackTrace` is true, the runtime calls `fillInStackTrace()` which:

1. Uses the `unwind` API (typically libunwind) to walk the call stack
2. Collects program counter (PC) values for each stack frame
3. Stores these PCs in the `Throwable` object

Later, when `getStackTrace()` is called, the system:

1. Loads DWARF debugging information from the binary
2. Maps each PC to source file name, class name, method name, and line number
3. Creates `StackTraceElement` objects with this information

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:20]()

### StackTraceElement Structure

Each `StackTraceElement` contains:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `declaringClass` | `String` | Fully qualified class name | `"com.example.MyClass"` |
| `methodName` | `String` | Method or function name | `"processData"` |
| `fileName` | `String` | Source file name | `"MyClass.scala"` |
| `lineNumber` | `int` | Line number in source file | `42` |

The `toString()` method formats these as: `"com.example.MyClass.processData(MyClass.scala:42)"`.

Sources: [nir/src/main/scala/scala/scalanative/nir/Rt.scala:10]()

## Stack Overflow Detection

Stack overflow is detected using guard pages at stack boundaries. When a thread is created, guard pages are set up using `StackOverflowGuards.setup()`.

### Stack Overflow Error Handling

When a stack overflow occurs:

1. A SIGSEGV signal is raised by accessing the guard page
2. The signal handler calls `throwPendingStackOverflowError()`
3. A `StackOverflowError` is thrown with a special catch handler
4. When caught, the handler resets the stack guards using `StackOverflowGuards.reset()`

```mermaid
flowchart LR
    subgraph "Stack Overflow Handling"
        direction TB
        StackGrow["Stack grows beyond limit"] --> GuardAccess["Access guard page"]
        GuardAccess --> Signal["SIGSEGV signal"]
        Signal --> Handler["Signal handler"]
        Handler --> ThrowSO["throwPendingStackOverflowError()"]
        ThrowSO --> CreateError["new StackOverflowError()"]
        CreateError --> SetHandler["Set onCatchHandler"]
        SetHandler --> Throw["throw exception"]
        Throw --> Catch["Exception caught"]
        Catch --> ResetGuards["StackOverflowGuards.reset()"]
    end
```

The `onCatchHandler` callback in `runtime.Throwable` allows exceptions to execute code when caught, which is used to reset stack guards after catching `StackOverflowError`.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:225-231](), [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:305-317]()

## Module Initialization Exception Handling

Module initialization (singleton object construction) has special exception handling. The `initializeModule()` function handles exceptions during module construction:

```mermaid
flowchart TD
    subgraph "Module Initialization Exception Flow"
        direction TB
        Access["Module accessed"] --> CheckInit["Check initialization status"]
        CheckInit -->|"Not initialized"| Lock["Acquire class lock"]
        Lock --> CallCtor["Call constructor"]
        CallCtor -->|"Success"| SaveInstance["Save instance to slot"]
        CallCtor -->|"Exception"| WrapError["Wrap in ExceptionInInitializerError"]
        WrapError --> SaveError["Save error to slot"]
        SaveError --> Rethrow["Rethrow original exception"]
        
        CheckInit -->|"Already initialized"| Return["Return instance"]
        CheckInit -->|"Initialization failed"| ThrowNoCDEF["Throw NoClassDefFoundError"]
    end
```

If an exception occurs during module initialization:

1. The original exception is wrapped in `ExceptionInInitializerError`
2. The error is stored in the module slot (using atomic operations)
3. The original exception is re-thrown to the caller
4. Future attempts to access the module throw `NoClassDefFoundError` with the `ExceptionInInitializerError` as the cause

The `waitForModuleInitialization()` function handles threads that attempt to access a module while it's being initialized by another thread, using the class lock for synchronization.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:233-303]()

## Debugging Information Processing

To provide meaningful stack traces with source file and line information, Scala Native processes DWARF debugging information embedded in the binary executable.

### Binary Format Support

| Format | Platform | Debug Section Names | Notes |
|--------|----------|---------------------|-------|
| ELF | Linux | `.debug_info`, `.debug_abbrev`, `.debug_str` | Standard format, may be PIE |
| MachO | macOS | `__debug_info`, `__debug_abbrev`, `__debug_str` | May use separate dSYM files |
| PE/COFF | Windows | Limited support | Falls back to "Unknown Source" |

### DWARF Section Processing

```mermaid
flowchart TB
    subgraph "DWARF Debug Information Processing"
        direction TB
        Binary["Binary executable"] --> Detect["Detect format:<br/>ELF.open() or MachO.open()"]
        Detect --> FindSections["Locate debug sections"]
        FindSections --> ParseInfo[".debug_info: compilation units,<br/>function definitions"]
        FindSections --> ParseAbbrev[".debug_abbrev: abbreviation<br/>table for tag definitions"]
        FindSections --> ParseStr[".debug_str: string table for<br/>names and file paths"]
        
        ParseInfo --> BuildIndex["Build PC → position index"]
        ParseAbbrev --> BuildIndex
        ParseStr --> BuildIndex
        BuildIndex --> LookupPC["Backtrace.Position(pc)<br/>returns source position"]
    end
```

The `Backtrace` object provides the main interface for debug information processing. It lazily loads and parses the binary when the first stack trace is requested.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:20]()

### Position Independent Executable (PIE) Handling

On Linux, executables may be compiled as Position Independent Executables (PIE), which are loaded at a random base address. To correctly map program counters to source positions, the system:

1. Reads `/proc/self/maps` to find the base address of the text segment
2. Calculates the offset between the base address and the expected load address
3. Applies this offset when looking up program counter addresses in DWARF data

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:20]()

## Uncaught Exception Handling

When an exception is not caught by user code, the `Thread.UncaughtExceptionHandler` mechanism is used. The runtime provides `executeUncaughtExceptionHandler()` which safely invokes the handler:

```scala
private[scalanative] final def executeUncaughtExceptionHandler(
    handler: Thread.UncaughtExceptionHandler,
    thread: Thread,
    throwable: Throwable
): Unit = {
  try handler.uncaughtException(thread, throwable)
  catch {
    case ex: Throwable =>
      System.err.println(
        s"\nException: ${ex.getClass().getName()} thrown from " +
        s"the UncaughtExceptionHandler in thread \"${thread.getName()}\""
      )
  }
}
```

If the handler itself throws an exception, it is caught and printed to stderr to prevent cascading failures.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:132-145]()

## Performance and Size Considerations

Exception handling affects both binary size and runtime performance:

### Binary Size Impact

Including debug metadata significantly increases binary size because DWARF sections contain:
- Compilation unit information
- Function definitions and addresses
- Type information
- Line number mappings
- String tables for names and file paths

Approximate binary size impact:
- Base runtime symbols: ~600-700 types, ~3,000-4,000 members
- With debug metadata: +50-80% more symbols

### Runtime Performance

Stack trace capture has performance costs:
- **Stack unwinding**: Walking the call stack using libunwind
- **DWARF parsing**: Loading and parsing debug sections (done lazily on first use)
- **Symbol lookup**: Mapping program counters to source positions

For performance-critical applications, consider:
- Disabling stack traces for expected exceptions using `writableStackTrace = false`
- Using release builds without debug metadata when stack traces are not needed
- Catching exceptions closer to where they are thrown to avoid deep unwinding

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:1-320]()

<old_str>
## Multi-threaded Exception Handling

In multi-threaded applications, exceptions need to be handled properly across thread boundaries. Scala Native's exception handling works with the threading system to ensure consistent behavior.

### Module Initialization Exceptions

A special case of exception handling occurs during module initialization. If an exception is thrown during initialization of a singleton object, it is wrapped and propagated appropriately when the object is accessed:

```mermaid
flowchart TD
    subgraph "Module Initialization Exception Handling"
        direction TB
        A["Module is accessed"] --> B["Check if initialized"]
        B -->|"Not initialized"| C["Begin initialization"]
        C --> D["Exception occurs during initialization"]
        D --> E["Wrap in ExceptionInInitializerError"]
        E --> F["Propagate to accessing thread"]
        
        B -->|"Already initializing by same thread"| G["Circular dependency detected"]
        B -->|"Already initialized"| H["Return initialized module"]
        B -->|"Being initialized by different thread"| I["Wait for initialization"]
    end
```

The module loading system handles exceptions that occur during initialization, wrapping them appropriately and ensuring they're propagated to accessing threads.

Sources: [nativelib/src/main/resources/scala-native/module_load.c:62-104](), [scripted-tests/run/module-init-exception/src/main/scala/Test.scala:1-56]()

## Signal Handling and Stack Traces

Scala Native integrates exception handling with signal handling to provide stack traces for fatal signals like segmentation faults.

When a fatal signal occurs, a signal handler captures the stack trace and prints it before terminating the program. This provides valuable diagnostic information for crashes.

Sources: [test-interface/src/main/scala/scala/scalanative/runtime/testinterface/signalhandling/SignalConfig.scala:25-127](), [nativelib/src/main/scala/scala/scalanative/runtime/Throwables.scala:1-10]()
</str>
<new_str>

## Exception Class Hierarchy

Scala Native implements the standard Java exception hierarchy, with `java.lang.Throwable` as the base class for all exceptions and errors.

```mermaid
classDiagram
    class "Throwable" {
        +getMessage(): String
        +getCause(): Throwable
        +getStackTrace(): StackTraceElement[]
        +printStackTrace(): void
        +fillInStackTrace(): Throwable
    }
    class "Error" {
    }
    class "Exception" {
    }
    class "RuntimeException" {
    }
    
    Throwable <|-- Error
    Throwable <|-- Exception
    Exception <|-- RuntimeException
    
    class "NativeThrowable" {
        #stackTrace: StackTraceElement[]
        +fillInStackTrace(): Throwable
    }
    
    NativeThrowable <|-- Throwable
```

The `Throwable` class in Scala Native extends `scala.scalanative.runtime.Throwable` (aliased as `NativeThrowable`), which provides the native implementation for stack trace capturing. Standard Java exceptions like `RuntimeException`, `IllegalArgumentException`, `NullPointerException`, etc. are all implemented in the standard library.

Sources: [javalib/src/main/scala/java/lang/Throwables.scala:5-197](), [javalib/src/main/scala/java/lang/Throwables.scala:233-243](), [javalib/src/main/scala/java/lang/Throwables.scala:358-367](), [javalib/src/main/scala/java/lang/Throwables.scala:443-453]()

## Stack Trace Generation

Stack traces are a crucial part of exception handling, providing developers with information about where an exception occurred. Scala Native implements stack trace generation using a combination of native stack unwinding and DWARF debugging information.

```mermaid
flowchart TD
    subgraph "Stack Trace Generation Process"
        direction TB
        A["fillInStackTrace() called"] --> B["Native stack unwinding via libunwind"]
        B --> C["Program counters collected"]
        C --> D["PCs mapped to source positions"]
        D --> E["StackTraceElement objects created"]
        
        subgraph "Source Position Mapping"
            direction TB
            F["DWARF debugging info loaded"] --> G["Binary file parsed (ELF/MachO)"]
            G --> H["Debug sections extracted"]
            H --> I["Program counter lookup"]
            I --> J["Position information returned"]
        end
        
        D --> F
    end
```

When a `Throwable` is created, `fillInStackTrace()` is called to capture the current stack trace if `writableStackTrace` is enabled. The stack trace is captured using the `unwind` API to walk the stack frames. For each frame, the program counter (PC) is obtained and later mapped to a source position.

### Stack Trace Elements

Each element in a stack trace is represented by a `StackTraceElement` object, which contains:

- Class name
- Method name
- File name
- Line number

The `toString()` method of `StackTraceElement` formats these details into a readable string, such as `"ClassName.methodName(FileName:LineNumber)"`.

Sources: [javalib/src/main/scala/java/lang/StackTraceElement.scala:10-47](), [nativelib/src/main/scala/scala/scalanative/runtime/unwind.scala:1-36](), [javalib/src/main/scala/java/lang/Throwables.scala:51-55](), [javalib/src/main/scala/java/lang/Throwables.scala:120-170]()

## Debugging Information Processing

To provide meaningful stack traces with source file and line information, Scala Native uses DWARF debugging information contained in the binary executable.

### Binary File Format Support

Scala Native supports two main binary formats:

| Format | Platform | Key Characteristics |
|--------|----------|---------------------|
| ELF    | Linux    | Standard format for Linux executables, contains .debug_* sections |
| MachO  | macOS    | Standard format for macOS executables, uses dSYM files for debug info |

### DWARF Processing

The DWARF debugging format provides a standardized way to store debugging information. Scala Native implements parsers for DWARF information, which is used to map program counter addresses to source positions.

```mermaid
flowchart TD
    subgraph "DWARF Processing Pipeline"
        direction TB
        A["Binary file loaded"] --> B["Binary format detected (ELF/MachO)"]
        B --> C["Debug sections located"]
        C --> D["DWARF information parsed"]
        D --> E["Program counter to source position mapping created"]
        
        subgraph "Debug Sections"
            direction LR
            F[".debug_info/.debug_info"] --> G["Compilation units, functions"]
            H[".debug_abbrev/.debug_abbrev"] --> I["Abbreviation tables"]
            J[".debug_str/.debug_str"] --> K["String tables"]
        end
        
        C --> F
        C --> H
        C --> J
    end
```

The `Backtrace` class is responsible for loading and processing DWARF debugging information. It detects the binary format (ELF on Linux, MachO on macOS), locates the debug sections, and parses the DWARF information to create a mapping from program counter addresses to source positions.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Backtrace.scala:27-232](), [nativelib/src/main/scala/scala/scalanative/runtime/dwarf/DWARF.scala:8-652](), [nativelib/src/main/scala/scala/scalanative/runtime/dwarf/ELF.scala:1-143](), [nativelib/src/main/scala/scala/scalanative/runtime/dwarf/macho.scala:10-248]()

## Platform-Specific Considerations

Exception handling and stack trace generation have some platform-specific aspects in Scala Native:

### Linux

- Uses ELF binary format
- Supports Position Independent Executables (PIE)
- Maps addresses using /proc/self/maps for PIE

### macOS

- Uses MachO binary format
- Supports dSYM files for debugging information
- Handles the __PAGEZERO segment offset

### Windows

- Limited support for detailed stack traces
- Falls back to "Unknown Source" for file names

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Backtrace.scala:168-217](), [nativelib/src/main/scala/scala/scalanative/runtime/dwarf/PIE.scala:1-67](), [scripted-tests/run/backtrace/src/main/scala/Hello.scala:17-33]()

## Performance and Size Considerations

The exception handling mechanism in Scala Native affects both binary size and runtime performance:

### Binary Size Impact

Including debugging information significantly increases the size of the generated binaries. The `MinimalRequiredSymbolsTest` shows different symbol counts for binaries with and without debugging metadata:

| Configuration | Approximate Type Count | Approximate Member Count |
|---------------|------------------------|--------------------------|
| Default       | 600-700                | 3,000-4,000             |
| With Debug Metadata (macOS) | 980-1,000 | 6,200-6,900            |
| With Debug Metadata (Linux) | 1,030-1,090 | 7,000-7,200          |

### Runtime Performance

Stack trace generation incurs a runtime cost, especially when debugging information needs to be processed. For performance-critical applications, exceptions should be used judiciously.

Sources: [tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala:23-56](), [project/BinaryIncompatibilities.scala:48-52]()

## Multi-threaded Exception Handling

In multi-threaded applications, exceptions need to be handled properly across thread boundaries. Scala Native's exception handling works with the threading system to ensure consistent behavior.

### Module Initialization Exceptions

A special case of exception handling occurs during module initialization. If an exception is thrown during initialization of a singleton object, it is wrapped and propagated appropriately when the object is accessed:

```mermaid
flowchart TD
    subgraph "Module Initialization Exception Handling"
        direction TB
        A["Module is accessed"] --> B["Check if initialized"]
        B -->|"Not initialized"| C["Begin initialization"]
        C --> D["Exception occurs during initialization"]
        D --> E["Wrap in ExceptionInInitializerError"]
        E --> F["Propagate to accessing thread"]
        
        B -->|"Already initializing by same thread"| G["Circular dependency detected"]
        B -->|"Already initialized"| H["Return initialized module"]
        B -->|"Being initialized by different thread"| I["Wait for initialization"]
    end
```

The module loading system handles exceptions that occur during initialization, wrapping them appropriately and ensuring they're propagated to accessing threads.

Sources: [nativelib/src/main/resources/scala-native/module_load.c:62-104](), [scripted-tests/run/module-init-exception/src/main/scala/Test.scala:1-56]()

## Signal Handling and Stack Traces

Scala Native integrates exception handling with signal handling to provide stack traces for fatal signals like segmentation faults.

When a fatal signal occurs, a signal handler captures the stack trace and prints it before terminating the program. This provides valuable diagnostic information for crashes.

Sources: [test-interface/src/main/scala/scala/scalanative/runtime/testinterface/signalhandling/SignalConfig.scala:25-127](), [nativelib/src/main/scala/scala/scalanative/runtime/Throwables.scala:1-10]()

---

# Page: Java Standard Library Implementation

# Java Standard Library Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog/0.5.x/0.5.2.md](docs/changelog/0.5.x/0.5.2.md)
- [javalib/src/main/scala/java/io/File.scala](javalib/src/main/scala/java/io/File.scala)
- [javalib/src/main/scala/java/io/FileDescriptor.scala](javalib/src/main/scala/java/io/FileDescriptor.scala)
- [javalib/src/main/scala/java/io/FileInputStream.scala](javalib/src/main/scala/java/io/FileInputStream.scala)
- [javalib/src/main/scala/java/io/FileOutputStream.scala](javalib/src/main/scala/java/io/FileOutputStream.scala)
- [javalib/src/main/scala/java/io/FileReader.scala](javalib/src/main/scala/java/io/FileReader.scala)
- [javalib/src/main/scala/java/io/RandomAccessFile.scala](javalib/src/main/scala/java/io/RandomAccessFile.scala)
- [javalib/src/main/scala/java/lang/String.scala](javalib/src/main/scala/java/lang/String.scala)
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala](javalib/src/main/scala/java/lang/impl/PosixThread.scala)
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala](javalib/src/main/scala/java/lang/impl/WindowsThread.scala)
- [javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala](javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala)
- [javalib/src/main/scala/java/net/SocketImpl.scala](javalib/src/main/scala/java/net/SocketImpl.scala)
- [javalib/src/main/scala/java/net/SocketInputStream.scala](javalib/src/main/scala/java/net/SocketInputStream.scala)
- [javalib/src/main/scala/java/net/SocketOutputStream.scala](javalib/src/main/scala/java/net/SocketOutputStream.scala)
- [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala)
- [javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala](javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala)
- [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala](javalib/src/main/scala/java/nio/file/FileTreeWalker.scala)
- [javalib/src/main/scala/java/nio/file/Files.scala](javalib/src/main/scala/java/nio/file/Files.scala)
- [javalib/src/main/scala/java/nio/file/PosixException.scala](javalib/src/main/scala/java/nio/file/PosixException.scala)
- [javalib/src/main/scala/java/nio/file/WindowsException.scala](javalib/src/main/scala/java/nio/file/WindowsException.scala)
- [javalib/src/main/scala/java/util/WindowsHelperMethods.scala](javalib/src/main/scala/java/util/WindowsHelperMethods.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala](javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala)
- [posixlib/src/main/resources/scala-native/dirent.c](posixlib/src/main/resources/scala-native/dirent.c)
- [posixlib/src/main/resources/scala-native/poll.c](posixlib/src/main/resources/scala-native/poll.c)
- [posixlib/src/main/scala/scala/scalanative/posix/dirent.scala](posixlib/src/main/scala/scala/scalanative/posix/dirent.scala)
- [posixlib/src/main/scala/scala/scalanative/posix/poll.scala](posixlib/src/main/scala/scala/scalanative/posix/poll.scala)
- [tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala](tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala)
- [unit-tests/jvm/src/test/resources/DenylistedTests.txt](unit-tests/jvm/src/test/resources/DenylistedTests.txt)
- [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala](unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala)
- [unit-tests/shared/src/test/require-jdk11/org/scalanative/testsuite/javalib/lang/StringTestOnJDK11.scala](unit-tests/shared/src/test/require-jdk11/org/scalanative/testsuite/javalib/lang/StringTestOnJDK11.scala)
- [unit-tests/shared/src/test/require-jdk12/org/scalanative/testsuite/javalib/lang/StringTestOnJDK12.scala](unit-tests/shared/src/test/require-jdk12/org/scalanative/testsuite/javalib/lang/StringTestOnJDK12.scala)
- [unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/StringTestOnJDK15.scala](unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/StringTestOnJDK15.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/StringTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/StringTest.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/net/ServerSocketTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/net/ServerSocketTest.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesCopyTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesCopyTest.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesTest.scala)

</details>



This page describes how Scala Native implements Java's standard library, allowing Java code to run natively. The implementation includes core classes like String, primitive wrappers like Integer and Double, mathematical operations, I/O facilities, networking components and much more. This documentation focuses on the structure, patterns, and techniques used in the implementation.

For information about runtime features like garbage collection, exception handling, and threading, see [Runtime System](#4).

## Overview

The `javalib` module provides Scala Native implementations of `java.*` APIs, enabling Java code to run natively. These implementations are written in Scala and use Scala Native's interop layer to call native OS functions while maintaining Java semantics.

**javalib Architecture Overview**

```mermaid
flowchart TD
    JavaCode["Java/Scala Application Code"]
    
    subgraph javalib["javalib Module"]
        String["java.lang._String"]
        Integer["java.lang.Integer"]
        Math["java.lang.Math"]
        File["java.io.File"]
        FileDescriptor["java.io.FileDescriptor"]
        Files["java.nio.file.Files"]
        Socket["java.net.Socket"]
        ProcessBuilder["java.lang.ProcessBuilder"]
    end
    
    subgraph Platform["Platform Abstraction"]
        LinktimeInfo["scala.scalanative.meta.LinktimeInfo"]
        FileHelpers["scala.scalanative.nio.fs.FileHelpers"]
        ObjectHandle["scala.scalanative.javalib.io.ObjectHandle"]
    end
    
    subgraph Native["Native Bindings"]
        posixlib["posixlib\n(unistd, fcntl, dirent)"]
        windowslib["windowslib\n(Win32 APIs)"]
        libc["libc\n(stdio, string)"]
    end
    
    JavaCode --> String
    JavaCode --> File
    JavaCode --> Socket
    JavaCode --> ProcessBuilder
    
    String --> libc
    File --> LinktimeInfo
    FileDescriptor --> ObjectHandle
    Files --> FileHelpers
    Socket --> LinktimeInfo
    
    LinktimeInfo -->|isWindows check| windowslib
    LinktimeInfo -->|Unix path| posixlib
    FileHelpers --> posixlib
    FileHelpers --> windowslib
    ObjectHandle -->|Unifies fd/Handle| Native
```

Sources: [javalib/src/main/scala/java/lang/String.scala:1-50](), [javalib/src/main/scala/java/io/FileDescriptor.scala:1-119](), [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala:1-80](), [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:1-60]()

## Core Classes Implementation

Core Java classes are implemented as Scala classes that mirror the structure and behavior of their Java counterparts.

### String Implementation

The Java `String` class is implemented in Scala Native as `_String`. It uses an internal character array with offset and count fields, similar to earlier Java implementations.

```mermaid
classDiagram
    class "_String" {
        -value: Array[Char]
        -offset: int
        -count: int
        -cachedHashCode: int
        +charAt(int): char
        +compareTo(String): int
        +concat(String): String
        +equals(Object): boolean
        +hashCode(): int
        +length(): int
        +substring(int, int): String
        +toLowerCase(): String
        +toUpperCase(): String
    }
    
    class "CharSequence" {
        +charAt(int): char
        +length(): int
        +subSequence(int, int): CharSequence
        +toString(): String
    }
    
    class "Serializable" {
    }
    
    class "Comparable" {
        +compareTo(T): int
    }
    
    "CharSequence" <|-- "_String"
    "Serializable" <|-- "_String"
    "Comparable" <|-- "_String"
```

The String implementation includes:
- Various constructors for different string sources
- Unicode-aware case conversion with locale support
- Optimized hash code calculation with caching
- Special handling for string interning
- Modern string operations like `repeat()` and `formatted()`

Sources: [javalib/src/main/scala/java/lang/String.scala:22-1113]()

### Character Implementation

The `Character` class provides Unicode character handling including categorization, case conversion, and Unicode code point operations.

```mermaid
classDiagram
    class "Character" {
        -_value: char
        +charValue(): char
        +equals(Object): boolean
        +compareTo(Character): int
        +toString(): String
        +hashCode(): int
    }
    
    class "Comparable" {
        +compareTo(T): int
    }
    
    class "Serializable" {
    }
    
    "Comparable" <|-- "Character"
    "Serializable" <|-- "Character"
```

Key features of the Character implementation:
- Unicode character categorization (whitespace, letter, digit, etc.)
- Case conversion functions
- Support for UTF-16 surrogate pairs
- Code point operations (charCount, codePointAt, etc.)
- Character property tables for efficient lookups

Sources: [javalib/src/main/scala/java/lang/Character.scala:7-1118]()

## Primitive Wrapper Classes

Scala Native implements Java's primitive wrapper classes to enable object-oriented use of primitive types.

```mermaid
classDiagram
    class "Number" {
        +byteValue(): byte
        +shortValue(): short
        +intValue(): int
        +longValue(): long
        +floatValue(): float
        +doubleValue(): double
    }
    
    class "Comparable" {
        +compareTo(T): int
    }
    
    class "Integer" {
        -_value: int
        +TYPE: Class
        +MIN_VALUE: int
        +MAX_VALUE: int
        +parseInt(String): int
        +toString(int): String
        +valueOf(int): Integer
        +hashCode(): int
    }
    
    class "Long" {
        -_value: long
        +TYPE: Class
        +MIN_VALUE: long
        +MAX_VALUE: long
        +parseLong(String): long
        +toString(long): String
        +valueOf(long): Long
    }
    
    class "Double" {
        -_value: double
        +TYPE: Class
        +MIN_VALUE: double
        +MAX_VALUE: double
        +parseDouble(String): double
        +toString(double): String
        +valueOf(double): Double
        +isNaN(): boolean
        +isInfinite(): boolean
    }
    
    class "Float" {
        -_value: float
        +TYPE: Class
        +MIN_VALUE: float
        +MAX_VALUE: float
        +parseFloat(String): float
        +toString(float): String
        +valueOf(float): Float
        +isNaN(): boolean
        +isInfinite(): boolean
    }
    
    "Number" <|-- "Integer"
    "Number" <|-- "Long"
    "Number" <|-- "Float"
    "Number" <|-- "Double"
    
    "Comparable" <|-- "Integer"
    "Comparable" <|-- "Long"
    "Comparable" <|-- "Float"
    "Comparable" <|-- "Double"
```

Common implementation patterns across numeric wrapper classes:
- Internal `_value` field storing the primitive value
- Implementation of methods for parsing strings to primitives
- Formatting primitives as strings
- Value caching for commonly used values (e.g., small integers)
- Bitwise operations for integral types

Sources: [javalib/src/main/scala/java/lang/Integer.scala:7-609](), [javalib/src/main/scala/java/lang/Long.scala:7-620](), [javalib/src/main/scala/java/lang/Float.scala:11-410](), [javalib/src/main/scala/java/lang/Double.scala:12-440](), [javalib/src/main/scala/java/lang/Byte.scala:7-280](), [javalib/src/main/scala/java/lang/Short.scala:7-290]()

## Math Implementation

Java's `Math` class is implemented using a combination of LLVM intrinsics for performance and C library functions for complex operations.

```mermaid
flowchart TD
    subgraph "java.lang.Math"
        Basic["Basic Operations\n(abs, min, max)"]
        Trig["Trigonometric\n(sin, cos, tan)"]
        Exp["Exponential/Logarithmic\n(exp, log, pow)"]
        Round["Rounding\n(floor, ceil, round)"]
        Adv["Advanced\n(hypot, ulp, nextAfter)"]
    end
    
    Basic --> Intrinsics["LLVM Intrinsics"]
    Trig --> Intrinsics
    Exp --> Intrinsics
    Round --> Intrinsics
    
    Trig --> CLib["C Math Library\n(scalanative.libc.math)"]
    Exp --> CLib
    Adv --> CLib
    
    subgraph "Common LLVM Intrinsics"
        Sin["llvm.sin.f64"]
        Cos["llvm.cos.f64"]
        Sqrt["llvm.sqrt.f64"]
        Abs["llvm.fabs.f64"]
        Ceil["llvm.ceil.f64"]
        Floor["llvm.floor.f64"]
    end
```

Key aspects of the Math implementation:
- Direct use of LLVM intrinsics for operations like `sin`, `cos`, `sqrt`, and `abs`
- Use of C math library functions for operations not covered by LLVM intrinsics
- Method inlining with `@alwaysinline` annotation for better performance
- Special case handling for edge cases like NaN, infinity, and signed zero
- Exact arithmetic operations that throw on overflow (e.g., `addExact`, `multiplyExact`)

Sources: [javalib/src/main/scala/java/lang/Math.scala:11-516]()

## I/O and File Descriptors

The I/O system in Scala Native uses a unified abstraction for file descriptors across platforms while delegating to platform-specific APIs.

### FileDescriptor and ObjectHandle

`FileDescriptor` is the central abstraction for file handles. On Unix it wraps an `int` file descriptor, on Windows it wraps a `Handle`. The `ObjectHandle` class unifies these platform-specific types.

**FileDescriptor Architecture**

```mermaid
classDiagram
    class FileDescriptor {
        -fileHandle: AtomicObjectHandle
        -readOnly: Boolean
        +fd: Int
        +handle: Handle
        +valid(): Boolean
        +sync(): Unit
        +close(): Unit
    }
    
    class AtomicObjectHandle {
        -value: AtomicRef[ObjectHandle]
        +get(): ObjectHandle
        +close(): Unit
    }
    
    class ObjectHandle {
        -value: CVoidPtr|Int
        +asInt: Int
        +asHandle: Handle
        +valid(): Boolean
    }
    
    FileDescriptor --> AtomicObjectHandle
    AtomicObjectHandle --> ObjectHandle
    
    note for ObjectHandle "Unix: stores int fd\nWindows: stores Handle"
```

Standard streams are initialized at program start:
- `FileDescriptor.in`: stdin (Unix fd=0, Windows `GetStdHandle(STD_INPUT_HANDLE)`)
- `FileDescriptor.out`: stdout (Unix fd=1, Windows `GetStdHandle(STD_OUTPUT_HANDLE)`)
- `FileDescriptor.err`: stderr (Unix fd=2, Windows `GetStdHandle(STD_ERROR_HANDLE)`)

Sources: [javalib/src/main/scala/java/io/FileDescriptor.scala:18-119](), [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala:1-80]()

### FileInputStream and FileOutputStream

`FileInputStream` and `FileOutputStream` provide byte-level I/O. Both use a `FileChannelImpl` internally for the actual I/O operations.

**FileInputStream/FileOutputStream Implementation**

```mermaid
flowchart TD
    FileInputStream["java.io.FileInputStream"] --> FileChannelImpl
    FileOutputStream["java.io.FileOutputStream"] --> FileChannelImpl
    RandomAccessFile["java.io.RandomAccessFile"] --> FileChannelImpl
    
    FileChannelImpl["java.nio.channels.FileChannelImpl"]
    
    FileChannelImpl -->|Unix| unistd_read["unistd.read()"]
    FileChannelImpl -->|Unix| unistd_write["unistd.write()"]
    FileChannelImpl -->|Windows| ReadFile["ReadFile()"]
    FileChannelImpl -->|Windows| WriteFile["WriteFile()"]
    
    unistd_read --> fd["File Descriptor fd"]
    unistd_write --> fd
    ReadFile --> handle["File Handle"]
    WriteFile --> handle
```

Key implementation details:
- `FileInputStream` opens files read-only using `fcntl.open(O_RDONLY)` on Unix or `CreateFileW(FILE_GENERIC_READ)` on Windows
- `FileOutputStream` opens files for writing using `O_CREAT | O_WRONLY` flags or `CREATE_ALWAYS` disposition
- `RandomAccessFile` supports both reading and writing using `O_RDWR` or `FILE_GENERIC_READ | FILE_GENERIC_WRITE`
- All three use `FileChannelImpl` which handles platform-specific read/write operations

Sources: [javalib/src/main/scala/java/io/FileInputStream.scala:1-76](), [javalib/src/main/scala/java/io/FileOutputStream.scala:1-88](), [javalib/src/main/scala/java/io/RandomAccessFile.scala:1-304](), [javalib/src/main/scala/java/io/FileDescriptor.scala:89-118]()

### File Class

The `java.io.File` class provides high-level file system operations with platform-specific implementations.

**File Operations by Platform**

| Operation | Unix Implementation | Windows Implementation |
|-----------|---------------------|------------------------|
| `exists()` | `unistd.access(F_OK)` | `GetFileAttributesW()` |
| `canRead()` | `unistd.access(R_OK)` | `checkWindowsAccess(FILE_GENERIC_READ)` |
| `canWrite()` | `unistd.access(W_OK)` | `checkWindowsAccess(FILE_GENERIC_WRITE)` |
| `delete()` | `stdio.remove()` or `unistd.unlink()` | `DeleteFileW()` or `RemoveDirectoryW()` |
| `mkdir()` | `stat.mkdir()` | `CreateDirectoryW()` |
| `length()` | `stat.stat().st_size` | `GetFileSizeEx()` |
| `lastModified()` | `stat.stat().st_mtime` | `GetFileTime()` |

Sources: [javalib/src/main/scala/java/io/File.scala:44-700]()

## File System Operations

The `java.nio.file.Files` class provides advanced file system operations with platform-specific optimizations.

### File Creation and Deletion

File operations use platform-specific APIs but provide uniform Java semantics.

**Files.copy() Implementation Flow**

```mermaid
flowchart TD
    copy["Files.copy(source, target, options)"]
    
    copy --> checkExists["Check target exists"]
    checkExists -->|exists & !REPLACE_EXISTING| throw1["throw FileAlreadyExistsException"]
    checkExists -->|!exists or REPLACE_EXISTING| readAttrs["readAttributes(source)"]
    
    readAttrs --> isSymLink{"isSymbolicLink() &&\nNOFOLLOW_LINKS?"}
    isSymLink -->|yes| copySymLink["createSymbolicLink(target, readSymbolicLink(source))"]
    isSymLink -->|no| isDir{"isDirectory()?"}
    
    isDir -->|yes| createDir["createDirectory(target)"]
    isDir -->|no| copyFile["Copy file content"]
    
    copyFile -->|Unix| unixCopyFile["unixCopyFile():\nfcntl.open() with O_CREAT\nunistd.read/write loop"]
    copyFile -->|Windows| winCopyFile["newInputStream/newOutputStream"]
    
    unixCopyFile --> setCopyAttrs["Set COPY_ATTRIBUTES?"]
    winCopyFile --> setCopyAttrs
    setCopyAttrs -->|yes| setPerms["setPosixFilePermissions() or\nsetDosFileAttributes()"]
```

The Unix-specific `unixCopyFile()` method handles an important corner case: copying to files without write permission when `REPLACE_EXISTING` is set. It uses `fcntl.open()` with `O_TRUNC` or `unistd.unlink()` followed by recreation.

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:97-404]()

### Directory Operations

Directory listing and traversal use platform-specific directory APIs.

**Directory Listing Implementation**

```mermaid
flowchart TD
    list["Files.list(path)"]
    
    list -->|Unix| opendir["posixlist()\ndirent.opendir()"]
    list -->|Windows| findFirst["windowslist()\nFindFirstFileW()"]
    
    opendir --> readdir["Loop: dirent.readdir()"]
    findFirst --> findNext["Loop: FindNextFileW()"]
    
    readdir --> filter1["Filter out '.' and '..'"]
    findNext --> filter2["Filter out '.' and '..'"]
    
    filter1 --> stream1["Return Stream[Path]"]
    filter2 --> stream2["Return Stream[Path]"]
```

Key implementation aspects:
- Uses `posix.dirent.opendir()` and `readdir()` on Unix systems
- Uses `FindFirstFileW()` and `FindNextFileW()` on Windows
- Returns a lazy `Stream[Path]` that reads entries on demand
- Filters out "." and ".." entries automatically
- The `FileTreeWalker` class provides recursive directory traversal with depth limits

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:774-875](), [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:56-130](), [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:1-300]()

### Symbolic Links

Symbolic links are handled differently across platforms and require special care.

**Symbolic Link Operations**

| Method | Unix Implementation | Windows Implementation |
|--------|---------------------|------------------------|
| `createSymbolicLink()` | `unistd.symlink()` | `CreateSymbolicLinkW()` with flags |
| `readSymbolicLink()` | `unistd.readlink()` | `CreateFileW() + GetFinalPathNameByHandleW()` |
| `isSymbolicLink()` | `stat.lstat()` + `S_ISLNK` | `GetFileAttributesW()` + `FILE_ATTRIBUTE_REPARSE_POINT` |

Windows requires admin privileges or Developer Mode to create symbolic links. The implementation attempts unprivileged creation using `SYMBOLIC_LINK_FLAG_ALLOW_UNPRIVILEGED_CREATE` flag.

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:484-535]()

### Temporary Files and Directories

Temporary file creation uses platform-specific approaches to ensure unique names.

- Unix: Uses `stdlib.mkdtemp()` for directories with a template ending in "XXXXXX"
- Windows: Uses a loop with `createNewFile()` checking, generating random names
- Both implementations respect the `java.io.tmpdir` system property

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:570-617](), [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:171-287]()

## Networking

Socket implementations in Scala Native delegate to platform-specific APIs while maintaining Java's networking abstractions.

### Socket Implementation Hierarchy

```mermaid
classDiagram
    class SocketImpl {
        #fd: FileDescriptor
        #port: Int
        #address: InetAddress
        +create(streaming: Boolean)
        +connect(host: String, port: Int)
        +bind(host: InetAddress, port: Int)
        +listen(backlog: Int)
        +accept(s: SocketImpl)
    }
    
    class AbstractPlainSocketImpl {
        #timeout: Int
        #trafficClass: Int
        #tryPollOnConnect(timeout: Int)
        #tryPollOnAccept()
        #setSocketFdBlocking(fd, blocking)
    }
    
    class UnixPlainSocketImpl {
        +create(streaming: Boolean)
        #tryPollOnConnect(timeout: Int)
        #tryPollOnAccept()
        #setSocketFdBlocking(fd, blocking)
    }
    
    class WindowsPlainSocketImpl {
        +create(streaming: Boolean)
        #tryPollOnConnect(timeout: Int)
        #tryPollOnAccept()
        #setSocketFdBlocking(fd, blocking)
    }
    
    SocketImpl <|-- AbstractPlainSocketImpl
    AbstractPlainSocketImpl <|-- UnixPlainSocketImpl
    AbstractPlainSocketImpl <|-- WindowsPlainSocketImpl
```

Sources: [javalib/src/main/scala/java/net/SocketImpl.scala:1-80](), [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:16-167](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:12-134]()

### Platform-Specific Socket Operations

**Unix Socket Implementation**

On Unix, `UnixPlainSocketImpl` uses POSIX socket APIs:
- `socket.socket(AF_INET, SOCK_STREAM)` creates TCP sockets
- `fcntl.fcntl(fd, F_SETFL, O_NONBLOCK)` sets non-blocking mode for timeouts
- `poll.poll()` with `POLLIN | POLLOUT` events waits for connection completion
- `socket.accept()` accepts incoming connections

**Windows Socket Implementation**

On Windows, `WindowsPlainSocketImpl` uses Winsock2 APIs:
- `WSASocketW()` creates sockets with `WSA_FLAG_OVERLAPPED`
- `ioctlSocket(FIONBIO)` sets non-blocking mode
- `WSAPoll()` provides similar functionality to POSIX `poll()`
- `accept()` works similarly but with Windows handles

**Socket Timeout Handling**

Both implementations use polling for socket timeouts:

```mermaid
sequenceDiagram
    participant App as Application
    participant Socket as Socket
    participant Impl as PlainSocketImpl
    participant Poll as poll/WSAPoll
    participant OS as Operating System
    
    App->>Socket: connect(address, timeout)
    Socket->>Impl: setSocketFdBlocking(false)
    Socket->>Impl: connect(address)
    Impl->>OS: connect() [non-blocking]
    OS-->>Impl: EINPROGRESS/WSAEWOULDBLOCK
    Impl->>Poll: poll(fd, POLLIN|POLLOUT, timeout)
    Poll-->>Impl: events ready or timeout
    Impl->>Socket: connection result
    Socket->>App: return
```

Sources: [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:38-86](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:33-78]()

### Datagram Sockets

Datagram socket implementations follow a similar pattern:
- `UnixPlainDatagramSocketImpl` uses `socket.socket(AF_INET, SOCK_DGRAM)` and POSIX APIs
- `WindowsPlainDatagramSocketImpl` uses `WSASocketW()` with `SOCK_DGRAM`
- Both use polling for timeout-based operations like `receive()`

Sources: [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala:1-150](), [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala:1-104]()

## Process Management

The `ProcessBuilder` API allows spawning and controlling child processes with I/O redirection.

### Process Creation

Process creation differs significantly between Unix and Windows:

**Process Creation Flow**

```mermaid
flowchart TD
    pb["ProcessBuilder.start()"]
    
    pb -->|Unix| UnixFactory["UnixProcessFactory.apply()"]
    pb -->|Windows| WinFactory["WindowsProcessFactory.apply()"]
    
    UnixFactory --> createPipes1["Create pipes for stdin/stdout/stderr"]
    WinFactory --> createPipes2["Create pipes or use redirects"]
    
    createPipes1 --> fork["Fork strategy:\nposix_spawn() preferred\nfork() + execve() fallback"]
    createPipes2 --> createProcess["CreateProcessW()"]
    
    fork --> childProcess1["Child process running"]
    createProcess --> childProcess2["Child process running"]
    
    childProcess1 --> UnixProcess["UnixProcess"]
    childProcess2 --> WindowsProcess["WindowsProcess"]
```

Sources: [javalib/src/main/scala/java/lang/ProcessBuilder.scala:1-300]()

### Unix Process Implementation

On Unix systems, `posix_spawn()` is preferred over `fork()` for efficiency:

**Unix Process Spawning**

```mermaid
flowchart TD
    spawn["UnixProcessFactory"]
    
    spawn --> setupPipes["Setup pipes:\npipe() for stdin/stdout/stderr"]
    setupPipes --> checkSpawn{"posix_spawn\navailable?"}
    
    checkSpawn -->|yes| useSpawn["posix_spawn()"]
    checkSpawn -->|no| useFork["fork() + execve()"]
    
    useSpawn --> fileActions["posix_spawn_file_actions:\ndup2() to redirect I/O"]
    fileActions --> spawnCall["posix_spawn(path, argv, envp)"]
    
    useFork --> forkCall["fork()"]
    forkCall --> inChild["Child process:\ndup2() to redirect I/O\nexecve(path, argv, envp)"]
    
    spawnCall --> parentWait["Parent: waitpid(pid, WNOHANG)"]
    inChild --> parentWait
    
    parentWait --> result["Return Process object"]
```

Key aspects of Unix process implementation:
- `posix_spawn()` is more efficient than `fork()` as it avoids copying the parent's memory
- File descriptors are duplicated using `dup2()` to redirect stdin/stdout/stderr
- Environment variables are passed as a null-terminated array
- `waitpid()` with `WNOHANG` allows non-blocking process status checks

Sources: [javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala:1-400]()

### Windows Process Implementation

Windows uses `CreateProcessW()` to spawn processes:

**Windows Process Creation**

The implementation uses:
- `CreateProcessW()` with `STARTF_USESTDHANDLES` to redirect I/O
- Pipe handles are created with `CreatePipe()` and marked inheritable
- The child process receives handles through `STARTUPINFOW.stdInput/Output/Error`
- `WaitForSingleObject()` allows waiting for process completion

**Process Handle Management**

```mermaid
flowchart TD
    create["CreateProcessW()"]
    
    create --> handles["Process handles created:\n- hProcess (process object)\n- hThread (main thread)"]
    handles --> closeThread["CloseHandle(hThread)\n(not needed)"]
    closeThread --> returnProc["Return WindowsProcess\nwith hProcess"]
    
    returnProc --> wait["Process.waitFor()"]
    wait --> waitSingle["WaitForSingleObject(hProcess)"]
    waitSingle --> getExit["GetExitCodeProcess(hProcess)"]
    getExit --> cleanup["CloseHandle(hProcess)"]
```

Sources: [javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala:27-150]()

### I/O Redirection

Both platforms support three types of I/O redirection:
1. **PIPE**: Create a pipe for communication with the parent process
2. **INHERIT**: Use the parent's file descriptor/handle
3. **Redirect to file**: Open a file for reading/writing

The `ProcessBuilder.Redirect` class defines these options, and platform-specific factories translate them to native APIs.

Sources: [javalib/src/main/scala/java/lang/ProcessBuilder.scala:200-350](), [javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala:34-60]()

## Implementation Techniques

Several common techniques are used throughout the Java standard library implementation:

### Platform Detection

Code uses compile-time platform detection to select the appropriate implementation:

```scala
import scala.scalanative.meta.LinktimeInfo.isWindows

if (isWindows) {
  // Windows-specific implementation
} else {
  // POSIX implementation
}
```

### Native Interop

Native functions are called using Scala Native's interop layer:

```scala
import scala.scalanative.unsafe._
import scala.scalanative.posix.unistd

Zone.acquire { implicit z =>
  unistd.access(toCString(path), unistd.F_OK) == 0
}
```

### LLVM Intrinsics

Performance-critical operations use LLVM intrinsics:

```scala
import scalanative.runtime.LLVMIntrinsics

@alwaysinline def sin(a: scala.Double): scala.Double =
  LLVMIntrinsics.`llvm.sin.f64`(a)
```

### Memory Management

Scala Native uses Zone-based memory management for safe interop with native code:

```scala
Zone.acquire { implicit z =>
  val buffer = stackalloc[Byte](size)
  // Use buffer safely within this zone
}
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:7-125](), [scalalib/overrides-3/scala/runtime/LazyVals.scala.patch:1-30]()

## Limitations and Differences from JVM

The Java standard library implementation in Scala Native has some differences from the JVM version:

1. **Completeness**: Not all Java standard library classes are implemented
2. **Platform specificity**: Some APIs may have slightly different behavior on different platforms
3. **Performance characteristics**: Different performance trade-offs compared to the JVM
4. **String interning**: String interning is simplified compared to the JVM implementation
5. **Native resource management**: More explicit resource management in some cases

## Testing

The javalib implementation is extensively tested to ensure compatibility with Java semantics across platforms.

### Test Organization

```mermaid
flowchart TD
    TestSuite["javalib Test Suite"]
    
    TestSuite --> UnitTests["unit-tests/shared/\nPlatform-independent tests"]
    TestSuite --> NativeTests["unit-tests/native/\nPlatform-specific tests"]
    TestSuite --> JVMTests["unit-tests/jvm/\nJVM comparison tests"]
    
    UnitTests --> StringTest["StringTest.scala\nString operations"]
    UnitTests --> FilesTest["FilesTest.scala\nFile operations"]
    UnitTests --> SocketTest["ServerSocketTest.scala\nNetworking"]
    
    NativeTests --> PosixTest["posixlib tests\nDirect POSIX API tests"]
    
    JVMTests --> DenyList["DenylistedTests.txt\nKnown differences"]
```

### Test Coverage Areas

The test suite includes:

| Component | Test Files | Key Test Areas |
|-----------|-----------|----------------|
| **String** | `StringTest.scala`, `StringTestOnJDK11.scala`, `StringTestOnJDK15.scala` | Encoding, case conversion, substring operations, Unicode handling |
| **Files** | `FilesTest.scala`, `FilesCopyTest.scala` | File creation, copying, permissions, symbolic links, platform differences |
| **Networking** | `ServerSocketTest.scala`, `SocketTestHelpers.scala` | Socket operations, timeouts, platform-specific socket APIs |
| **Process** | Process tests in `javalib` | Process spawning, I/O redirection, exit codes |

### Platform Testing Strategy

The test suite runs across multiple platforms in CI:
- **Linux**: Tests POSIX API paths and Unix-specific features
- **macOS**: Tests both POSIX and macOS-specific quirks
- **Windows**: Tests Windows API paths and Windows-specific behavior

Tests use `Platform.isWindows` and similar flags to conditionally test platform-specific behavior or skip unsupported features.

### JVM Compatibility Testing

`unit-tests/jvm/` contains tests that run on both JVM and Scala Native. The `DenylistedTests.txt` file lists tests that have known differences between JVM and Scala Native behavior.

Common differences include:
- String encoding edge cases
- File system operation timing and ordering
- Platform-specific features unavailable on some systems
- Numeric precision in certain operations

Sources: [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/StringTest.scala:1-100](), [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesTest.scala:1-200](), [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesCopyTest.scala:1-100](), [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala:1-100](), [unit-tests/jvm/src/test/resources/DenylistedTests.txt:1-30]()

## Conclusion

The Java standard library implementation in Scala Native enables Java code to run on native platforms while maintaining Java semantics. It uses a combination of Scala implementation, native system calls, and LLVM intrinsics to provide good performance while ensuring compatibility with Java code.

---

# Page: Core Classes

# Core Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/lang/Math.scala](javalib/src/main/scala/java/lang/Math.scala)
- [javalib/src/main/scala/java/lang/String.scala](javalib/src/main/scala/java/lang/String.scala)
- [javalib/src/main/scala/java/net/SocketImpl.scala](javalib/src/main/scala/java/net/SocketImpl.scala)
- [javalib/src/main/scala/java/net/SocketInputStream.scala](javalib/src/main/scala/java/net/SocketInputStream.scala)
- [javalib/src/main/scala/java/net/SocketOutputStream.scala](javalib/src/main/scala/java/net/SocketOutputStream.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb)
- [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala](nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala](nativelib/src/main/scala/scala/scalanative/runtime/package.scala)
- [nir/src/main/scala/scala/scalanative/nir/Rt.scala](nir/src/main/scala/scala/scalanative/nir/Rt.scala)
- [unit-tests/jvm/src/test/resources/DenylistedTests.txt](unit-tests/jvm/src/test/resources/DenylistedTests.txt)
- [unit-tests/shared/src/test/require-jdk11/org/scalanative/testsuite/javalib/lang/StringTestOnJDK11.scala](unit-tests/shared/src/test/require-jdk11/org/scalanative/testsuite/javalib/lang/StringTestOnJDK11.scala)
- [unit-tests/shared/src/test/require-jdk12/org/scalanative/testsuite/javalib/lang/StringTestOnJDK12.scala](unit-tests/shared/src/test/require-jdk12/org/scalanative/testsuite/javalib/lang/StringTestOnJDK12.scala)
- [unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala](unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala)
- [unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/StringTestOnJDK15.scala](unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/StringTestOnJDK15.scala)
- [unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala](unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala)
- [unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala](unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala)
- [unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala](unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala)
- [unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala](unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/StringTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/StringTest.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/net/ServerSocketTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/net/ServerSocketTest.scala)

</details>



## Purpose and Scope

This document describes the implementation of fundamental Java classes in Scala Native's `javalib` module. These core classes form the foundation of the Java standard library port and include `java.lang.String`, `java.lang.Object`, `java.lang.Class`, `java.lang.Math`, and the primitive array types. These implementations differ from standard JVM implementations due to ahead-of-time compilation constraints and the need for direct native memory management.

For information about higher-level I/O operations, see [I/O and File Descriptors](#5.2). For file system operations, see [File System Operations](#5.3). For runtime memory management details, see [Memory Management and Arrays](#4.2).

## Core Classes Architecture

The core classes in Scala Native's javalib are implemented in Scala and compiled to native code through the NIR pipeline. They integrate closely with the runtime system and leverage native intrinsics for performance-critical operations.

```mermaid
graph TB
    subgraph "Java Core Classes"
        String["java.lang._String<br/>(String implementation)"]
        Object["java.lang.Object<br/>(base class)"]
        Class["java.lang.Class<br/>(type metadata)"]
        Math["java.lang.Math<br/>(mathematical operations)"]
    end
    
    subgraph "Native Runtime"
        RuntimePkg["scala.scalanative.runtime.package<br/>(enterMonitor, exitMonitor,<br/>throwXXX, initializeModule)"]
        Arrays["scala.scalanative.runtime.Arrays<br/>(BooleanArray, CharArray,<br/>ByteArray, IntArray, etc.)"]
        Intrinsics["scala.scalanative.runtime.Intrinsics<br/>(loadXXX, storeXXX,<br/>castXXX)"]
    end
    
    subgraph "LLVM Backend"
        LLVMIntrinsics["scalanative.runtime.LLVMIntrinsics<br/>(llvm.fabs.f64, llvm.cos.f64,<br/>llvm.sqrt.f64, etc.)"]
    end
    
    subgraph "Memory and GC"
        GC["GC.alloc, GC.alloc_array"]
        MemLayout["MemoryLayout.Object<br/>MemoryLayout.Array"]
    end
    
    String --> RuntimePkg
    String --> Arrays
    String --> Intrinsics
    
    Object --> RuntimePkg
    Class --> RuntimePkg
    
    Math --> LLVMIntrinsics
    Math --> Intrinsics
    
    Arrays --> GC
    Arrays --> MemLayout
    Arrays --> Intrinsics
    
    RuntimePkg --> Intrinsics
```

**Diagram: Core Classes and Runtime Integration**

The architecture follows several key principles:

1. **Direct Memory Access**: Core classes use `Intrinsics` for direct memory operations, bypassing indirection layers present in the JVM
2. **LLVM Integration**: Mathematical operations delegate to LLVM intrinsics for optimal code generation
3. **AOT Constraints**: All type information must be known at compile time; no runtime class loading
4. **GC Integration**: Object and array allocation integrates directly with the garbage collector

Sources: [javalib/src/main/scala/java/lang/String.scala](), [javalib/src/main/scala/java/lang/Math.scala](), [nativelib/src/main/scala/scala/scalanative/runtime/package.scala](), [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala]()

## String Implementation

The `java.lang.String` class is implemented as `_String` in [javalib/src/main/scala/java/lang/String.scala](). This implementation is one of the most heavily optimized classes due to its ubiquity in Java programs.

### Memory Layout and Internal Representation

```mermaid
graph LR
    subgraph "_String Object Layout"
        Header["Object Header<br/>(Class pointer, etc.)"]
        Value["value: Array[Char]<br/>(character data)"]
        Offset["offset: Int<br/>(start position)"]
        Count["count: Int<br/>(string length)"]
        Hash["cachedHashCode: Int<br/>(cached hash)"]
    end
    
    subgraph "NIR Metadata"
        StringName["Rt.StringName"]
        StringValueName["Rt.StringValueName"]
        StringOffsetName["Rt.StringOffsetName"]
        StringCountName["Rt.StringCountName"]
        StringCachedHashCodeName["Rt.StringCachedHashCodeName"]
    end
    
    Value -.metadata.-> StringValueName
    Offset -.metadata.-> StringOffsetName
    Count -.metadata.-> StringCountName
    Hash -.metadata.-> StringCachedHashCodeName
```

**Diagram: String Object Memory Layout**

The `_String` class stores character data in a `value: Array[Char]` field with `offset` and `count` to support substring operations without copying. This design is documented in NIR metadata at [nir/src/main/scala/scala/scalanative/nir/Rt.scala:53-63]():

| Field | Type | Purpose |
|-------|------|---------|
| `value` | `Array[Char]` | Backing character array, may be shared across substrings |
| `offset` | `Int` | Starting position within the backing array |
| `count` | `Int` | Number of characters in this string |
| `cachedHashCode` | `Int` | Cached result of `hashCode()` to avoid recomputation |

Sources: [javalib/src/main/scala/java/lang/String.scala:28-31](), [nir/src/main/scala/scala/scalanative/nir/Rt.scala:53-63]()

### Performance Optimizations

#### String Comparison Using memcmp

String equality checks use native `memcmp` for performance [javalib/src/main/scala/java/lang/String.scala:251-282]():

```scala
// Fast path: check reference equality
if (s eq this) true
// Fast path: check hash codes if cached
else if (thisHash != thatHash && thisHash != 0 && thatHash != 0) false
// Use native memcmp for actual comparison
else {
  val data1 = value.at(offset).asInstanceOf[Ptr[Byte]]
  val data2 = s.value.at(s.offset).asInstanceOf[Ptr[Byte]]
  memcmp(data1, data2, (count * 2).toUInt) == 0
}
```

The optimization:
1. Checks reference equality first (constant time)
2. Compares cached hash codes if available (constant time)
3. Uses native `memcmp` from libc for byte-level comparison (linear time, but highly optimized)

Sources: [javalib/src/main/scala/java/lang/String.scala:251-282]()

#### String Search Using memmem

String search operations use a custom `memmem` implementation for substring matching [javalib/src/main/scala/java/lang/String.scala:490-542]():

```scala
private def indexOfImpl(str: _String, beginIndex: Int, endIndex: Int): Int = {
  if (needleLen == 0) beginIndex
  else if (needleLen > (endIndex - beginIndex)) -1
  else {
    val haystackStartPtr = this.value.at(offset + beginIndex).asInstanceOf[Ptr[Byte]]
    val haystackEndPtr = haystackStartPtr + ((endIndex - beginIndex) * 2)
    
    var cursor = haystackStartPtr
    while (cursor.toLong < haystackEndPtr.toLong) {
      val foundAt = MemmemImpl.memmem(
        cursor,
        nHaystackBytesRemaining,
        str.value.at(str.offset),
        str.count * 2
      ).asInstanceOf[Ptr[Byte]]
      // ... handle odd boundary alignment ...
    }
  }
}
```

This approach searches at the byte level rather than character level, providing better performance for long strings.

Sources: [javalib/src/main/scala/java/lang/String.scala:490-542]()

#### Hash Code Computation and Caching

Hash codes are computed once and cached [javalib/src/main/scala/java/lang/String.scala:389-409]():

```scala
override def hashCode(): Int = {
  val currentHashCode = cachedHashCode
  if (currentHashCode == 0) {
    if (count == 0) 0
    else {
      val data = value.at(offset)
      var hash = 0
      var i = 0
      while (i < count) {
        hash = data(i) + ((hash << 5) - hash)
        i += 1
      }
      cachedHashCode = hash
      hash
    }
  } else currentHashCode
}
```

The compiler can intrinsify this method (as noted in comment at line 389) for even better performance in certain contexts.

Sources: [javalib/src/main/scala/java/lang/String.scala:389-409]()

### Case Conversion and Locale Support

String case conversion supports locale-specific rules for Lithuanian, Turkish, and Azeri languages [javalib/src/main/scala/java/lang/String.scala:922-1050]():

| Locale | Special Cases | Example |
|--------|--------------|---------|
| Lithuanian (`lt`) | Retains dot above `i` when followed by accents | `I` + combining accent → `i\u0307` + accent |
| Turkish/Azeri (`tr`/`az`) | Dotless `ı` and dotted `İ` | `i` → `İ` (uppercase), `I` → `ı` (lowercase) |
| Default (root) | Unicode default case mapping | Standard Unicode rules |

The implementation follows Unicode 13.0 specifications, using context-sensitive rules like `After_I`, `Before_Dot`, and `Final_Sigma`.

Sources: [javalib/src/main/scala/java/lang/String.scala:922-1050](), [javalib/src/main/scala/java/lang/String.scala:1110-1189]()

## Object and Class Implementation

The `java.lang.Object` base class and `java.lang.Class` type representation integrate with the runtime type system. While these implementations are not shown in the provided files, their integration points are visible in the runtime.

### Class Metadata Structure

Class metadata is defined in [nir/src/main/scala/scala/scalanative/nir/Rt.scala:40-51]():

```mermaid
graph TB
    subgraph "java.lang.Class Fields"
        Id["id: Int<br/>(unique type ID)"]
        InterfacesCount["interfacesCount: Int"]
        Interfaces["interfaces: Ptr<br/>(interface table)"]
        Name["name: String<br/>(class name)"]
        Size["size: RawSize<br/>(instance size)"]
        IdRangeUntil["idRangeUntil: Int<br/>(for type checks)"]
        RefFieldOffsets["refFieldOffsets: Ptr<br/>(GC metadata)"]
        ItablesCount["itablesCount: Int"]
        Itables["itables: Ptr<br/>(interface dispatch)"]
        SuperClass["superClass: Class<br/>(parent class)"]
    end
    
    subgraph "Runtime Type Checking"
        Reach["Reach Analysis<br/>(compile-time)"]
        TypeCheck["castObjectToRawPtr<br/>loadObject"]
    end
    
    Id --> Reach
    IdRangeUntil --> Reach
    Interfaces --> TypeCheck
    Itables --> TypeCheck
```

**Diagram: Class Metadata Structure**

Each field serves a specific purpose:

- `id` and `idRangeUntil`: Enable efficient range-based type checking
- `interfaces` and `itables`: Support interface dispatch
- `refFieldOffsets`: Inform the garbage collector which fields contain object references
- `size`: Used during object allocation

Sources: [nir/src/main/scala/scala/scalanative/nir/Rt.scala:40-51]()

### Object Lifecycle Operations

The runtime package provides core object operations [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:23-52]():

```mermaid
graph LR
    subgraph "Monitor Operations"
        EnterMonitor["enterMonitor(obj)<br/>package.scala:24-28"]
        ExitMonitor["exitMonitor(obj)<br/>package.scala:32-36"]
        GetMonitor["getMonitor(obj)<br/>package.scala:39-52"]
    end
    
    subgraph "Monitor Implementation"
        BasicMonitor["BasicMonitor<br/>(LockWord-based)"]
        LockWord["LockWord<br/>(in Object header)"]
    end
    
    subgraph "Module Initialization"
        InitModule["initializeModule<br/>package.scala:234-261"]
        WaitForInit["waitForModuleInitialization<br/>package.scala:264-303"]
    end
    
    EnterMonitor --> GetMonitor
    ExitMonitor --> GetMonitor
    GetMonitor --> BasicMonitor
    BasicMonitor --> LockWord
```

**Diagram: Object Lifecycle Operations**

These operations are called by generated code:
- `enterMonitor` / `exitMonitor`: Implement `synchronized` blocks
- `initializeModule`: Initialize singleton objects lazily and thread-safely
- `waitForModuleInitialization`: Ensure initialization completes before access

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:23-52](), [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:234-303]()

## Math Implementation

The `java.lang.Math` class delegates most operations to LLVM intrinsics for optimal code generation [javalib/src/main/scala/java/lang/Math.scala]().

### LLVM Intrinsic Integration

```mermaid
graph TB
    subgraph "java.lang.Math Methods"
        Abs["abs(double): double<br/>Math.scala:16-17"]
        Cos["cos(double): double<br/>Math.scala:145-146"]
        Sin["sin(double): double<br/>Math.scala:508-509"]
        Sqrt["sqrt(double): double<br/>Math.scala:514-515"]
        Pow["pow(double,double): double<br/>Math.scala:383-384"]
        Fma["fma(double,double,double)<br/>Math.scala:202-206"]
    end
    
    subgraph "LLVM Intrinsics"
        FabsF64["llvm.fabs.f64"]
        CosF64["llvm.cos.f64"]
        SinF64["llvm.sin.f64"]
        SqrtF64["llvm.sqrt.f64"]
        PowF64["llvm.pow.f64"]
        FmaF64["llvm.fma.f64"]
    end
    
    subgraph "libc Math"
        Acos["cmath.acos"]
        Asin["cmath.asin"]
        Atan["cmath.atan"]
        Cosh["cmath.cosh"]
    end
    
    Abs --> FabsF64
    Cos --> CosF64
    Sin --> SinF64
    Sqrt --> SqrtF64
    Pow --> PowF64
    Fma --> FmaF64
    
    Abs -.fallback.-> Acos
    Cos -.complex.-> Cosh
```

**Diagram: Math LLVM Intrinsic Delegation**

LLVM intrinsics are marked with `@alwaysinline` to ensure they inline directly:

| Java Method | LLVM Intrinsic | Notes |
|------------|----------------|-------|
| `abs(double)` | `llvm.fabs.f64` | Always inlined |
| `cos(double)` | `llvm.cos.f64` | Always inlined |
| `sin(double)` | `llvm.sin.f64` | Always inlined |
| `sqrt(double)` | `llvm.sqrt.f64` | Always inlined |
| `pow(double,double)` | `llvm.pow.f64` | Always inlined |
| `ceil(double)` | `llvm.ceil.f64` | Always inlined |
| `floor(double)` | `llvm.floor.f64` | Always inlined |
| `acos(double)` | `cmath.acos` | Delegates to libc |

Sources: [javalib/src/main/scala/java/lang/Math.scala:16-20](), [javalib/src/main/scala/java/lang/Math.scala:44-73]()

### Exact Arithmetic Operations

Math provides overflow-detecting operations that throw `ArithmeticException` on overflow [javalib/src/main/scala/java/lang/Math.scala:47-57]():

```scala
def addExact(a: Int, b: Int): Int = {
  val overflow = `llvm.sadd.with.overflow.i32`(a, b)
  if (overflow.flag) throw new ArithmeticException("Integer overflow")
  else overflow.value
}

def multiplyExact(a: Int, b: Int): Int = {
  val overflow = `llvm.smul.with.overflow.i32`(a, b)
  if (overflow.flag) throw new ArithmeticException("Integer overflow")
  else overflow.value
}
```

These use LLVM's overflow-detecting intrinsics:
- `llvm.sadd.with.overflow.i32` / `llvm.sadd.with.overflow.i64`
- `llvm.ssub.with.overflow.i32` / `llvm.ssub.with.overflow.i64`
- `llvm.smul.with.overflow.i32` / `llvm.smul.with.overflow.i64`
- `llvm.umul.with.overflow.i32` / `llvm.umul.with.overflow.i64` (unsigned, JDK 25+)

Sources: [javalib/src/main/scala/java/lang/Math.scala:47-57](), [javalib/src/main/scala/java/lang/Math.scala:304-317](), [javalib/src/main/scala/java/lang/Math.scala:567-589]()

### IEEE 754 Special Case Handling

Methods like `min`, `max`, and `round` carefully handle IEEE 754 special cases [javalib/src/main/scala/java/lang/Math.scala:238-296]():

```scala
def max(a: Double, b: Double): Double = {
  if (a.isNaN() || b.isNaN()) Double.NaN
  else {
    val mx = `llvm.maxnum.f64`(a, b)
    if ((a != b) || (mx != 0.0)) mx
    else {
      // Handle -0.0 vs +0.0: prefer +0.0
      if (Double.doubleToRawLongBits(a) == 0L) a
      else b
    }
  }
}
```

Special handling ensures:
- NaN propagation (if either input is NaN, return NaN)
- Sign preservation for zero (-0.0 vs +0.0)
- Correct behavior with infinities

Sources: [javalib/src/main/scala/java/lang/Math.scala:238-296]()

## Array Implementations

Scala Native provides specialized array classes for each primitive type and objects. These are implemented in [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala](), which is generated from a template.

### Array Type Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base"
        Array["Array[T]<br/>(sealed abstract)<br/>Arrays.scala:37-71"]
    end
    
    subgraph "Primitive Arrays"
        BooleanArray["BooleanArray<br/>stride: 1"]
        CharArray["CharArray<br/>stride: 2"]
        ByteArray["ByteArray<br/>stride: 1"]
        ShortArray["ShortArray<br/>stride: 2"]
        IntArray["IntArray<br/>stride: 4"]
        LongArray["LongArray<br/>stride: 8"]
        FloatArray["FloatArray<br/>stride: 4"]
        DoubleArray["DoubleArray<br/>stride: 8"]
    end
    
    subgraph "Reference Arrays"
        ObjectArray["ObjectArray<br/>stride: sizeof(RawPtr)"]
        BlobArray["BlobArray<br/>stride: 1<br/>(conservatively scanned)"]
    end
    
    Array --> BooleanArray
    Array --> CharArray
    Array --> ByteArray
    Array --> ShortArray
    Array --> IntArray
    Array --> LongArray
    Array --> FloatArray
    Array --> DoubleArray
    Array --> ObjectArray
    Array --> BlobArray
```

**Diagram: Array Type Hierarchy**

Each array type is a separate class with a specific stride (element size):

| Array Type | Stride | Purpose |
|-----------|--------|---------|
| `BooleanArray` | 1 byte | Boolean values (not bit-packed) |
| `CharArray` | 2 bytes | UTF-16 characters |
| `ByteArray` | 1 byte | 8-bit integers, not scanned by GC |
| `IntArray` | 4 bytes | 32-bit integers |
| `LongArray` | 8 bytes | 64-bit integers |
| `ObjectArray` | pointer size | Object references, scanned by GC |
| `BlobArray` | 1 byte | Byte array that may contain pointers, conservatively scanned |

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:37-71](), [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:172-809]()

### Memory Layout and Access

```mermaid
graph LR
    subgraph "Array Memory Layout"
        Header["Object Header<br/>(Class pointer)"]
        Length["length: Int<br/>MemoryLayout.Array.LengthOffset"]
        Stride["stride: Int<br/>MemoryLayout.Array.StrideOffset"]
        Values["values: T[length]<br/>MemoryLayout.Array.ValuesOffset"]
    end
    
    subgraph "Access Methods"
        AtRaw["atRaw(i): RawPtr<br/>(bounds checked)"]
        AtRawUnsafe["atRawUnsafe(i): RawPtr<br/>(no bounds check)"]
        Apply["apply(i): T"]
        Update["update(i, value)"]
    end
    
    Values --> AtRaw
    Values --> AtRawUnsafe
    AtRaw --> Apply
    AtRaw --> Update
```

**Diagram: Array Memory Layout and Access**

Array access methods [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:52-68]():

```scala
def atRaw(i: Int): RawPtr =
  if (i < 0 || i >= length) throwOutOfBounds(i, length)
  else atRawUnsafe(i)

def atRawUnsafe(i: Int): RawPtr = {
  val rawptr = castObjectToRawPtr(this)
  elemRawPtr(rawptr, MemoryLayout.Array.ValuesOffset + stride * i)
}
```

The `atRaw` method performs bounds checking, while `atRawUnsafe` skips it for performance. The generated code often uses `atRawUnsafe` when bounds are proven at compile time.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:52-68]()

### Array Allocation and Cloning

Arrays are allocated through `GC.alloc_array` [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:207-229]():

```scala
def alloc(length: Int): BooleanArray = {
  if (length < 0) throw new NegativeArraySizeException
  val arrcls = classOf[BooleanArray]
  val arr = GC.alloc_array(arrcls, length, 1)
  val array = castRawPtrToObject(arr).asInstanceOf[BooleanArray]
  array
}
```

Cloning uses `memcpy` for efficient copying [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:192-204]():

```scala
override def clone(): BooleanArray = {
  val arrcls = classOf[BooleanArray]
  val arr = GC.alloc_array(arrcls, length, 1)
  val src = castObjectToRawPtr(this)
  ffi.memcpy(
    elemRawPtr(arr, MemoryLayout.Array.ValuesOffset),
    elemRawPtr(src, MemoryLayout.Array.ValuesOffset),
    castIntToRawSizeUnsigned(1 * length)
  )
  castRawPtrToObject(arr).asInstanceOf[BooleanArray]
}
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:192-229]()

### BlobArray: Conservatively Scanned Byte Arrays

`BlobArray` is a special byte array type that may contain object pointers and is conservatively scanned by the GC [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:811-868]():

```scala
final class BlobArray private () extends Array[Byte] {
  @inline def scannableLimit: Int = -loadInt(limitPtr)
  @inline def scannableLimit_=(v: Int): Unit = {
    if(v < 0 || v > length) throwOutOfBounds(v, length)
    else setScannableLimitUnsafe(v)
  }
  @inline def setScannableLimitUnsafe(v: Int): Unit = storeInt(limitPtr, -v)
}
```

The `scannableLimit` field allows setting how many bytes the GC should scan:
- Stored as a negative value in the stride field
- Allows optimization when only a prefix contains pointers
- Used for interop scenarios where byte arrays contain mixed data

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala:811-868]()

## Runtime Intrinsics

The `Intrinsics` object provides low-level operations that map directly to LLVM instructions or inline assembly [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala]().

### Memory Access Intrinsics

```mermaid
graph TB
    subgraph "Load Operations"
        LoadBoolean["loadBoolean(ptr)<br/>Intrinsics.scala:60"]
        LoadChar["loadChar(ptr)<br/>Intrinsics.scala:63"]
        LoadInt["loadInt(ptr)<br/>Intrinsics.scala:72"]
        LoadObject["loadObject(ptr)<br/>Intrinsics.scala:90"]
    end
    
    subgraph "Store Operations"
        StoreBoolean["storeBoolean(ptr,value)<br/>Intrinsics.scala:93"]
        StoreChar["storeChar(ptr,value)<br/>Intrinsics.scala:98"]
        StoreInt["storeInt(ptr,value)<br/>Intrinsics.scala:106"]
        StoreObject["storeObject(ptr,value)<br/>Intrinsics.scala:122"]
    end
    
    subgraph "Pointer Arithmetic"
        ElemRawPtr["elemRawPtr(ptr,offset)<br/>Intrinsics.scala:125-130"]
    end
    
    subgraph "Type Conversions"
        CastObjToPtr["castObjectToRawPtr(obj)<br/>Intrinsics.scala:136"]
        CastPtrToObj["castRawPtrToObject(ptr)<br/>Intrinsics.scala:133"]
        CastIntToFloat["castIntToFloat(int)<br/>Intrinsics.scala:139"]
    end
```

**Diagram: Runtime Intrinsics Categories**

These intrinsics are recognized by the compiler and emit direct LLVM operations:

| Category | Examples | Purpose |
|----------|----------|---------|
| Load/Store | `loadInt`, `storeObject` | Direct memory access without bounds checking |
| Pointer Arithmetic | `elemRawPtr` | Compute derived pointers with offset |
| Casts | `castObjectToRawPtr`, `castIntToFloat` | Reinterpret bits without conversion |
| Unsigned Ops | `divUInt`, `remULong` | Unsigned arithmetic operations |
| Conversions | `byteToUInt`, `intToULong` | Zero-extend conversions |

All intrinsic methods have a stub implementation that throws or returns a sentinel, but are replaced during compilation:

```scala
def loadInt(rawptr: RawPtr): Int = intrinsic

private[runtime] def intrinsic: Nothing = throwUndefined()
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:59-200](), [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:20]()

### Unsigned Operations

Scala Native provides intrinsics for unsigned operations not available in standard Scala [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:20-57]():

```scala
def divUInt(l: Int, r: Int): Int = intrinsic
def divULong(l: Long, r: Long): Long = intrinsic
def remUInt(l: Int, r: Int): Int = intrinsic
def remULong(l: Long, r: Long): Long = intrinsic

def byteToUInt(b: Byte): Int = intrinsic
def byteToULong(b: Byte): Long = intrinsic
def shortToUInt(v: Short): Int = intrinsic
def shortToULong(v: Short): Long = intrinsic
```

These enable efficient unsigned arithmetic and are used throughout the standard library for operations requiring unsigned semantics.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:20-57]()

### Class Field Access

A special intrinsic resolves field offsets at compile time [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:180-182]():

```scala
def classFieldRawPtr[T <: AnyRef](obj: T, fieldName: String): RawPtr = intrinsic
```

This is used internally by the runtime to access object fields by name, enabling field offset resolution during NIR lowering rather than at runtime.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:180-182]()

## Exception and Error Handling

The runtime package provides methods for throwing standard exceptions, called by generated code [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:182-231]():

```mermaid
graph LR
    subgraph "Exception Throwing"
        ThrowDiv["throwDivisionByZero<br/>package.scala:183-185"]
        ThrowClassCast["throwClassCast<br/>package.scala:188-199"]
        ThrowNull["throwNullPointer<br/>package.scala:202-204"]
        ThrowUndef["throwUndefined<br/>package.scala:207-209"]
        ThrowOOB["throwOutOfBounds<br/>package.scala:212-215"]
        ThrowNoMethod["throwNoSuchMethod<br/>package.scala:219-221"]
        ThrowStackOverflow["throwPendingStackOverflowError<br/>package.scala:224-231"]
    end
    
    subgraph "Generated Code Calls"
        DivByZero["Division by zero check"]
        CastCheck["Type cast check"]
        NullCheck["Null pointer check"]
        ArrayAccess["Array bounds check"]
    end
    
    DivByZero --> ThrowDiv
    CastCheck --> ThrowClassCast
    NullCheck --> ThrowNull
    ArrayAccess --> ThrowOOB
```

**Diagram: Exception Throwing Paths**

Key characteristics:
- All marked `@noinline` to reduce code size
- Provide standardized error messages
- `throwClassCast` includes type name information from RTTI
- `throwStackOverflowError` is exported for signal handler integration

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/package.scala:182-231]()

---

# Page: I/O and File Descriptors

# I/O and File Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/io/FileDescriptor.scala](javalib/src/main/scala/java/io/FileDescriptor.scala)
- [javalib/src/main/scala/java/io/FileInputStream.scala](javalib/src/main/scala/java/io/FileInputStream.scala)
- [javalib/src/main/scala/java/io/FileOutputStream.scala](javalib/src/main/scala/java/io/FileOutputStream.scala)
- [javalib/src/main/scala/java/io/FileReader.scala](javalib/src/main/scala/java/io/FileReader.scala)
- [javalib/src/main/scala/java/io/RandomAccessFile.scala](javalib/src/main/scala/java/io/RandomAccessFile.scala)
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala](javalib/src/main/scala/java/lang/impl/PosixThread.scala)
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala](javalib/src/main/scala/java/lang/impl/WindowsThread.scala)
- [javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala](javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala)
- [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala)
- [javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala](javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala)
- [javalib/src/main/scala/java/nio/file/WindowsException.scala](javalib/src/main/scala/java/nio/file/WindowsException.scala)
- [javalib/src/main/scala/java/util/WindowsHelperMethods.scala](javalib/src/main/scala/java/util/WindowsHelperMethods.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala)
- [posixlib/src/main/resources/scala-native/poll.c](posixlib/src/main/resources/scala-native/poll.c)
- [posixlib/src/main/scala/scala/scalanative/posix/poll.scala](posixlib/src/main/scala/scala/scalanative/posix/poll.scala)
- [tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala](tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala)
- [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala](unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala)

</details>



## Purpose and Scope

This document explains Scala Native's implementation of file I/O abstractions in the Java standard library. It covers the platform-specific file descriptor abstraction, the unified `ObjectHandle` type that bridges Unix integer file descriptors and Windows pointer-based HANDLEs, and the Java API classes that use these abstractions (`FileDescriptor`, `FileInputStream`, `FileOutputStream`, `RandomAccessFile`). For file system operations like walking directories and managing paths, see [File System Operations](#5.3). For socket I/O, see [Networking](#5.4).

## Platform Abstraction Architecture

Scala Native applications must work on both Unix-like systems (Linux, macOS) and Windows, which use fundamentally different I/O handle representations:

- **Unix/POSIX**: File descriptors are small non-negative integers (type `int`). Values 0, 1, 2 are reserved for stdin, stdout, stderr.
- **Windows**: File handles are opaque pointers (type `HANDLE`, implemented as `Ptr[Byte]`). Special constants like `INVALID_HANDLE_VALUE` indicate invalid handles.

### ObjectHandle: Universal Handle Type

The `ObjectHandle` class provides a unified representation that can store both Unix file descriptors and Windows handles in a single `Long` value.

```mermaid
graph TB
    subgraph "Platform Specific"
        UnixFD["Unix File Descriptor<br/>int (4 bytes)"]
        WinHandle["Windows HANDLE<br/>Ptr[Byte] (8 bytes)"]
    end
    
    subgraph "Unified Abstraction"
        OH["ObjectHandle<br/>value: Long (8 bytes)"]
    end
    
    subgraph "Conversions"
        AsInt["asInt: Int<br/>value.toInt"]
        AsHandle["asHandle: Handle<br/>castLongToRawPtr(value)"]
    end
    
    subgraph "Validation"
        Valid["valid(): Boolean<br/>value != Invalid.value"]
        Close["close(): Unit<br/>Unix: unistd.close(asInt)<br/>Windows: CloseHandle(asHandle)"]
    end
    
    UnixFD -->|"ObjectHandle(fd: Int)"| OH
    WinHandle -->|"ObjectHandle(handle: Handle)"| OH
    OH --> AsInt
    OH --> AsHandle
    OH --> Valid
    OH --> Close
```

**Sources:** [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala:1-31]()

The `ObjectHandle` implementation stores the handle as a `Long` and provides platform-specific conversions:

- `asInt`: Extracts the Unix file descriptor by casting to `Int` [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala:12]()
- `asHandle`: Reconstructs the Windows `HANDLE` by casting the `Long` back to a raw pointer [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala:14-15]()
- `valid()`: Checks if the handle is not the platform-specific invalid value [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala:17]()
- `close()`: Performs platform-specific cleanup using linktime conditionals [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala:19-20]()

### AtomicObjectHandle: Thread-Safe Wrapper

`FileDescriptor` uses `AtomicObjectHandle` internally to ensure thread-safe access and updates to the underlying handle.

```mermaid
graph LR
    subgraph "AtomicObjectHandle"
        AtomicLong["value: AtomicLong"]
        Get["get(): ObjectHandle"]
        Valid["valid(): Boolean"]
        Release["release(): ObjectHandle<br/>getAndSet(Invalid)"]
        Close["close(): Unit<br/>release().close()"]
    end
    
    AtomicLong --> Get
    AtomicLong --> Valid
    AtomicLong --> Release
    Release --> Close
```

**Sources:** [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala:1-21]()

The atomic wrapper provides:
- `get()`: Safely reads the current handle value [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala:8]()
- `release()`: Atomically swaps the handle with `Invalid` and returns the previous value [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala:10-11]()
- `close()`: Releases and closes the handle in one operation [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala:12]()

## FileDescriptor Implementation

`FileDescriptor` is the Java API's representation of an open file or socket. It wraps an `AtomicObjectHandle` and provides platform-aware operations.

### Class Structure

```mermaid
graph TB
    subgraph "FileDescriptor Construction"
        PrimaryConstructor["FileDescriptor<br/>(fileHandle: AtomicObjectHandle,<br/>readOnly: Boolean)"]
        UnixConstructor["FileDescriptor<br/>(fd: Int, readOnly: Boolean)"]
        WindowsConstructor["FileDescriptor<br/>(handle: Handle, readOnly: Boolean)"]
    end
    
    subgraph "Internal State"
        FileHandle["fileHandle: AtomicObjectHandle"]
        ReadOnly["readOnly: Boolean"]
    end
    
    subgraph "Accessors"
        GetFD["fd: Int<br/>get().asInt"]
        GetHandle["handle: Handle<br/>get().asHandle"]
        Valid["valid(): Boolean<br/>fileHandle.get().valid()"]
    end
    
    subgraph "Operations"
        Sync["sync(): Unit<br/>Unix: fsync(fd)<br/>Windows: FlushFileBuffers(handle)"]
        Close["close(): Unit<br/>fileHandle.close()"]
    end
    
    UnixConstructor --> PrimaryConstructor
    WindowsConstructor --> PrimaryConstructor
    PrimaryConstructor --> FileHandle
    PrimaryConstructor --> ReadOnly
    
    FileHandle --> GetFD
    FileHandle --> GetHandle
    FileHandle --> Valid
    FileHandle --> Sync
    FileHandle --> Close
```

**Sources:** [javalib/src/main/scala/java/io/FileDescriptor.scala:18-65]()

Key implementation details:

| Method | Unix Implementation | Windows Implementation |
|--------|---------------------|------------------------|
| `fd` | Returns `fileHandle.get().asInt` | Returns `fileHandle.get().asInt` (value undefined on Windows) |
| `handle` | Returns `fileHandle.get().asHandle` (value undefined on Unix) | Returns `fileHandle.get().asHandle` |
| `valid()` | Checks if fd >= 0 | Checks if handle != `INVALID_HANDLE_VALUE` |
| `sync()` | Calls `unistd.fsync(fd)` | Calls `FlushFileBuffers(handle)` |
| `close()` | Calls `unistd.close(fd)` | Calls `CloseHandle(handle)` |

**Sources:** [javalib/src/main/scala/java/io/FileDescriptor.scala:43-63]()

### Standard I/O Descriptors

`FileDescriptor` provides three singleton instances for standard I/O streams:

```mermaid
graph LR
    subgraph "Unix Standard I/O"
        UnixStdin["STDIN_FILENO = 0"]
        UnixStdout["STDOUT_FILENO = 1"]
        UnixStderr["STDERR_FILENO = 2"]
    end
    
    subgraph "Windows Standard I/O"
        WinStdin["ConsoleApiExt.stdIn"]
        WinStdout["ConsoleApiExt.stdOut"]
        WinStderr["ConsoleApiExt.stdErr"]
    end
    
    subgraph "FileDescriptor Singletons"
        FDIn["FileDescriptor.in<br/>readOnly=true"]
        FDOut["FileDescriptor.out<br/>readOnly=false"]
        FDErr["FileDescriptor.err<br/>readOnly=false"]
    end
    
    UnixStdin -->|"if !isWindows"| FDIn
    WinStdin -->|"if isWindows"| FDIn
    UnixStdout -->|"if !isWindows"| FDOut
    WinStdout -->|"if isWindows"| FDOut
    UnixStderr -->|"if !isWindows"| FDErr
    WinStderr -->|"if isWindows"| FDErr
```

**Sources:** [javalib/src/main/scala/java/io/FileDescriptor.scala:71-87]()

These are constructed at initialization time using linktime conditionals to select the appropriate platform-specific values. All three are marked read-only=true for `in` and read-only=false for `out` and `err`.

### Opening Files

The `FileDescriptor.openReadOnly` method demonstrates platform-specific file opening:

```mermaid
graph TB
    OpenReadOnly["FileDescriptor.openReadOnly(file: File)"]
    
    subgraph "Unix Path"
        UnixOpen["fcntl.open(path, O_RDONLY, 0)"]
        UnixCheck["if fd == -1"]
        UnixFail["throw FileNotFoundException"]
        UnixCreate["new FileDescriptor(fd, readOnly=true)"]
    end
    
    subgraph "Windows Path"
        WinOpen["CreateFileW(path,<br/>FILE_GENERIC_READ,<br/>FILE_SHARE_READ | FILE_SHARE_WRITE,<br/>OPEN_EXISTING)"]
        WinCheck["if handle == INVALID_HANDLE_VALUE"]
        WinFail["throw FileNotFoundException"]
        WinCreate["new FileDescriptor(handle, readOnly=true)"]
    end
    
    OpenReadOnly --> UnixOpen
    OpenReadOnly --> WinOpen
    UnixOpen --> UnixCheck
    UnixCheck -->|"error"| UnixFail
    UnixCheck -->|"success"| UnixCreate
    WinOpen --> WinCheck
    WinCheck -->|"error"| WinFail
    WinCheck -->|"success"| WinCreate
```

**Sources:** [javalib/src/main/scala/java/io/FileDescriptor.scala:89-118]()

Platform-specific details:
- **Unix**: Uses `fcntl.open` with `O_RDONLY` flag [javalib/src/main/scala/java/io/FileDescriptor.scala:109]()
- **Windows**: Uses `CreateFileW` with:
  - `FILE_GENERIC_READ` access rights
  - `FILE_SHARE_READ | FILE_SHARE_WRITE` share mode (allows other processes to read/write)
  - `OPEN_EXISTING` disposition (fails if file doesn't exist)
  - [javalib/src/main/scala/java/io/FileDescriptor.scala:95-102]()

## Stream Classes Using FileDescriptor

### FileInputStream

`FileInputStream` provides sequential read access to files using a `FileDescriptor`.

```mermaid
graph TB
    subgraph "FileInputStream Construction"
        FromFD["FileInputStream(fd: FileDescriptor)"]
        FromFile["FileInputStream(file: File)"]
        FromString["FileInputStream(str: String)"]
    end
    
    subgraph "Internal Components"
        FD["fd: FileDescriptor"]
        Channel["channel: FileChannelImpl<br/>(openForReading=true,<br/>openForWriting=false)"]
    end
    
    subgraph "Read Operations"
        ReadByte["read(): Int<br/>Reads single byte"]
        ReadArray["read(buffer: Array[Byte]): Int"]
        ReadRange["read(buffer, offset, count): Int<br/>Delegates to channel.read()"]
    end
    
    subgraph "Other Operations"
        Available["available(): Int<br/>Delegates to channel"]
        Skip["skip(n: Long): Long<br/>Uses lseek (Unix)<br/>or SetFilePointerEx (Windows)"]
        Close["close(): Unit<br/>Closes channel"]
    end
    
    FromFile --> FromFD
    FromString --> FromFile
    FromFD --> FD
    FD --> Channel
    Channel --> ReadByte
    Channel --> ReadArray
    Channel --> ReadRange
    Channel --> Available
    Channel --> Skip
    Channel --> Close
```

**Sources:** [javalib/src/main/scala/java/io/FileInputStream.scala:1-76]()

Key implementation notes:
- All constructors ultimately create a `FileChannelImpl` that wraps the `FileDescriptor` [javalib/src/main/scala/java/io/FileInputStream.scala:20-27]()
- Read operations delegate to `FileChannelImpl.read()` [javalib/src/main/scala/java/io/FileInputStream.scala:54-55]()
- `skip()` uses platform-specific file positioning:
  - Unix: `lseek(fd, offset, SEEK_CUR)` [javalib/src/main/scala/java/io/FileInputStream.scala:70]()
  - Windows: `SetFilePointerEx(handle, offset, FILE_CURRENT)` [javalib/src/main/scala/java/io/FileInputStream.scala:63-67]()

### FileOutputStream

`FileOutputStream` provides sequential write access to files.

```mermaid
graph TB
    subgraph "FileOutputStream Construction"
        FromFD["FileOutputStream(fd: FileDescriptor)"]
        FromFileAppend["FileOutputStream(file: File, append: Boolean)"]
        FromFile["FileOutputStream(file: File)"]
        FromStringAppend["FileOutputStream(name: String, append: Boolean)"]
        FromString["FileOutputStream(name: String)"]
    end
    
    subgraph "File Opening"
        OpenUnix["Unix: fcntl.open<br/>flags=O_CREAT|O_WRONLY|O_TRUNC or O_APPEND<br/>mode=rw-rw-rw-"]
        OpenWindows["Windows: CreateFileW<br/>access=FILE_GENERIC_WRITE or FILE_APPEND_DATA<br/>disposition=CREATE_ALWAYS or OPEN_ALWAYS"]
    end
    
    subgraph "Internal State"
        FD["fd: FileDescriptor<br/>(readOnly=false)"]
        Channel["channel: FileChannelImpl<br/>(openForReading=false,<br/>openForWriting=true)"]
    end
    
    subgraph "Write Operations"
        WriteByte["write(b: Int)<br/>Writes single byte"]
        WriteArray["write(buffer: Array[Byte])"]
        WriteRange["write(buffer, offset, count)<br/>Delegates to channel.write()"]
    end
    
    FromFileAppend --> OpenUnix
    FromFileAppend --> OpenWindows
    OpenUnix --> FD
    OpenWindows --> FD
    FromFile --> FromFileAppend
    FromStringAppend --> FromFileAppend
    FromString --> FromFileAppend
    FromFD --> FD
    FD --> Channel
    Channel --> WriteByte
    Channel --> WriteArray
    Channel --> WriteRange
```

**Sources:** [javalib/src/main/scala/java/io/FileOutputStream.scala:1-88]()

Platform-specific file creation:
- **Unix**: 
  - Flags: `O_CREAT | O_WRONLY | (O_APPEND or O_TRUNC)` depending on append mode [javalib/src/main/scala/java/io/FileOutputStream.scala:79]()
  - Permissions: `S_IRUSR | S_IWUSR | S_IRGRP | S_IWGRP | S_IROTH | S_IWOTH` (0666) [javalib/src/main/scala/java/io/FileOutputStream.scala:80]()
- **Windows**:
  - Access: `FILE_GENERIC_WRITE` or `FILE_APPEND_DATA` [javalib/src/main/scala/java/io/FileOutputStream.scala:62]()
  - Disposition: `CREATE_ALWAYS` (always create new) or `OPEN_ALWAYS` (open or create) [javalib/src/main/scala/java/io/FileOutputStream.scala:65-67]()

### RandomAccessFile

`RandomAccessFile` provides random-access read/write operations with file positioning.

```mermaid
graph TB
    subgraph "RandomAccessFile Modes"
        ModeR["r - read only"]
        ModeRW["rw - read/write, no sync"]
        ModeRWS["rws - read/write, sync content and metadata"]
        ModeRWD["rwd - read/write, sync content only"]
    end
    
    subgraph "Construction"
        Constructor["RandomAccessFile(file: File, mode: String)"]
        OpenFile["Opens file with appropriate flags"]
        CreateFD["Creates FileDescriptor"]
        SetFlush["flush = (mode == rws or rwd)"]
    end
    
    subgraph "Internal Components"
        FD["fd: FileDescriptor"]
        InputWrapper["in: DataInputStream(FileInputStream(fd))"]
        OutputWrapper["out: DataOutputStream(FileOutputStream(fd))"]
        ChannelImpl["channel: FileChannelImpl<br/>(openForReading=true,<br/>openForWriting=mode.contains('w'))"]
    end
    
    subgraph "Operations"
        ReadOps["read(), readByte(), readInt(), etc.<br/>Delegates to in/DataInputStream"]
        WriteOps["write(), writeByte(), writeInt(), etc.<br/>Delegates to out/DataOutputStream"]
        SeekOps["seek(pos), getFilePointer()<br/>Uses channel.position()"]
        LengthOps["length(), setLength(len)<br/>Uses file stats and channel.truncate()"]
    end
    
    Constructor --> OpenFile
    OpenFile --> CreateFD
    Constructor --> SetFlush
    CreateFD --> FD
    FD --> InputWrapper
    FD --> OutputWrapper
    FD --> ChannelImpl
    InputWrapper --> ReadOps
    OutputWrapper --> WriteOps
    ChannelImpl --> SeekOps
    ChannelImpl --> LengthOps
    WriteOps -.maybeFlush.-> OutputWrapper
```

**Sources:** [javalib/src/main/scala/java/io/RandomAccessFile.scala:1-304]()

Key features:
- **Mode-specific opening**: Different flags/access rights based on mode string
  - Unix read-only: `O_RDONLY` [javalib/src/main/scala/java/io/RandomAccessFile.scala:255]()
  - Unix read-write: `O_RDWR | O_CREAT` [javalib/src/main/scala/java/io/RandomAccessFile.scala:256]()
  - Windows read-only: `FILE_GENERIC_READ`, `OPEN_EXISTING` [javalib/src/main/scala/java/io/RandomAccessFile.scala:272]()
  - Windows read-write: `FILE_GENERIC_READ | FILE_GENERIC_WRITE`, `OPEN_ALWAYS` [javalib/src/main/scala/java/io/RandomAccessFile.scala:274]()
- **Automatic sync**: When mode is "rws" or "rwd", each write operation calls `out.flush()` [javalib/src/main/scala/java/io/RandomAccessFile.scala:236-237](), [javalib/src/main/scala/java/io/RandomAccessFile.scala:298-302]()
- **Positioning**: Uses `FileChannelImpl.position(pos)` to seek [javalib/src/main/scala/java/io/RandomAccessFile.scala:148-149]()

## Thread Safety in FileDescriptor

The `AtomicObjectHandle` ensures that `FileDescriptor` operations are thread-safe:

| Operation | Thread Safety Mechanism |
|-----------|------------------------|
| Reading handle | `AtomicLong.get()` provides volatile read semantics |
| Closing | `getAndSet(Invalid)` atomically releases handle, ensuring single close |
| Validation checks | Reads through atomic get, sees up-to-date closed state |

**Sources:** [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala:1-21](), [javalib/src/main/scala/java/io/FileDescriptor.scala:40-64]()

The synchronized block in `sync()` guards against concurrent modifications during metadata sync operations [javalib/src/main/scala/java/io/FileDescriptor.scala:48-58]().

## FileDescriptor Usage in Networking

`FileDescriptor` is also used for socket handles in networking classes:

```mermaid
graph TB
    subgraph "Socket Classes Using FileDescriptor"
        UnixSocket["UnixPlainSocketImpl<br/>fd = FileDescriptor(socketFd)"]
        WindowsSocket["WindowsPlainSocketImpl<br/>fd = FileDescriptor(socketHandle)"]
        UnixDatagram["UnixPlainDatagramSocketImpl<br/>fd = FileDescriptor(socketFd)"]
        WindowsDatagram["WindowsPlainDatagramSocketImpl<br/>fd = FileDescriptor(socketHandle)"]
    end
    
    subgraph "Socket Creation"
        UnixCreate["socket(AF_INET, SOCK_STREAM, 0)<br/>Returns int fd"]
        WindowsCreate["WSASocketW(...)<br/>Returns Socket (ptr)"]
    end
    
    subgraph "Socket Operations"
        Poll["poll/WSAPoll on fd/handle"]
        SetBlocking["fcntl(fd, F_SETFL)<br/>or ioctlSocket(handle, FIONBIO)"]
    end
    
    UnixCreate --> UnixSocket
    UnixCreate --> UnixDatagram
    WindowsCreate --> WindowsSocket
    WindowsCreate --> WindowsDatagram
    
    UnixSocket --> Poll
    WindowsSocket --> Poll
    UnixSocket --> SetBlocking
    WindowsSocket --> SetBlocking
```

**Sources:** [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:27-36](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:17-31](), [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala:20-45](), [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala:18-49]()

Socket implementations create `FileDescriptor` instances wrapping either Unix socket file descriptors or Windows socket handles. They then use the same `fd.fd` or `fd.handle` accessors for platform-specific I/O operations like polling and setting socket options.

## Summary Table: Key Classes and Their Roles

| Class | Purpose | Platform Handling |
|-------|---------|------------------|
| `ObjectHandle` | Unified storage for both Unix fd and Windows Handle | Stores as `Long`, provides `asInt` and `asHandle` conversions |
| `AtomicObjectHandle` | Thread-safe wrapper for `ObjectHandle` | Uses `AtomicLong` for atomic read/write/swap |
| `FileDescriptor` | Java API for file/socket handles | Wraps `AtomicObjectHandle`, exposes `fd` and `handle` accessors |
| `FileInputStream` | Sequential read access | Delegates to `FileChannelImpl` |
| `FileOutputStream` | Sequential write access | Delegates to `FileChannelImpl` |
| `RandomAccessFile` | Random-access read/write | Uses internal `DataInputStream`/`DataOutputStream` and `FileChannelImpl` |

---

# Page: File System Operations

# File System Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog/0.5.x/0.5.2.md](docs/changelog/0.5.x/0.5.2.md)
- [javalib/src/main/scala/java/io/File.scala](javalib/src/main/scala/java/io/File.scala)
- [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala](javalib/src/main/scala/java/nio/file/FileTreeWalker.scala)
- [javalib/src/main/scala/java/nio/file/Files.scala](javalib/src/main/scala/java/nio/file/Files.scala)
- [javalib/src/main/scala/java/nio/file/PosixException.scala](javalib/src/main/scala/java/nio/file/PosixException.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala](javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala)
- [posixlib/src/main/resources/scala-native/dirent.c](posixlib/src/main/resources/scala-native/dirent.c)
- [posixlib/src/main/scala/scala/scalanative/posix/dirent.scala](posixlib/src/main/scala/scala/scalanative/posix/dirent.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesCopyTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesCopyTest.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesTest.scala)

</details>



The `java.nio.file.Files` class in Scala Native provides a comprehensive implementation of file system operations with platform-specific backends for Windows and POSIX-compliant systems (Unix, macOS). This implementation includes file and directory operations, symbolic link handling, directory tree traversal, and file attribute management.

## Overview

The Files implementation uses a platform abstraction strategy where high-level operations are implemented once in the `Files` class, with platform-specific code paths selected at runtime using the `isWindows` flag from `LinktimeInfo`.

### Files Implementation Architecture
```mermaid
flowchart TD
    A["java.nio.file.Files"] --> B{"isWindows?"}
    
    B -->|"Yes"| C["Windows Implementation"]
    B -->|"No"| D["POSIX Implementation"]
    
    C --> C1["scalanative.windows.FileApi"]
    C --> C2["scalanative.windows.WinBaseApi"]
    C --> C3["CreateFileW, ReadFile, WriteFile"]
    
    D --> D1["scalanative.posix.fcntl"]
    D --> D2["scalanative.posix.unistd"]
    D --> D3["scalanative.posix.dirent"]
    D --> D4["open, read, write, close"]
    
    A --> E["FileHelpers"]
    E --> B
    
    A --> F["FileTreeWalker"]
    F --> F1["WalkContext"]
    F1 --> B
```

Sources: [javalib/src/main/scala/java/nio/file/Files.scala](), [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala](), [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala]()

The architecture uses:
- **Files class**: Public API implementation with platform dispatch logic
- **FileHelpers**: Common utilities for creating files, listing directories, and temporary file operations
- **FileTreeWalker**: Engine for directory tree traversal used by `walk()`, `find()`, and `walkFileTree()`
- **Platform-specific bindings**: Windows API functions and POSIX system calls

## Core Files Operations

### Files Class Structure
```mermaid
classDiagram
    class Files {
        +copy(InputStream, Path, CopyOption[]) Long
        +copy(Path, OutputStream) Long
        +copy(Path, Path, CopyOption[]) Path
        +createFile(Path, FileAttribute[]*) Path
        +createDirectory(Path, FileAttribute[]*) Path
        +createDirectories(Path, FileAttribute[]*) Path
        +createSymbolicLink(Path, Path, FileAttribute[]*) Path
        +createTempFile(Path, String, String, FileAttribute[]*) Path
        +createTempDirectory(Path, String, FileAttribute[]*) Path
        +delete(Path) Unit
        +deleteIfExists(Path) Boolean
        +move(Path, Path, CopyOption[]) Path
        +list(Path) Stream[Path]
        +walk(Path, Int, FileVisitOption*) Stream[Path]
        +find(Path, Int, BiPredicate, FileVisitOption[]) Stream[Path]
        +readAllBytes(Path) Array[Byte]
        +write(Path, Array[Byte], OpenOption*) Path
        +isDirectory(Path, LinkOption*) Boolean
        +isRegularFile(Path, LinkOption*) Boolean
        +isSymbolicLink(Path) Boolean
        +readSymbolicLink(Path) Path
        +getAttribute(Path, String, LinkOption*) Object
        +setPosixFilePermissions(Path, Set[PosixFilePermission]) Path
    }
    
    class FileHelpers {
        +createNewFile(String, Boolean) Boolean
        +exists(String) Boolean
        +list[T](String, (String, FileType) => T, Boolean) Array[T]
        +createTempFile(String, String, File, Boolean, Boolean) File
        +createTempDirectoryUnixImpl(Path, String) Path
    }
    
    class FileTreeWalker {
        -start: Path
        -maxDepth: Int
        -followLinks: Boolean
        -matcher: BiPredicate
        -visitor: FileVisitor
        +stream() Stream[Path]
        +walk() Unit
    }
    
    Files --> FileHelpers : "delegates to"
    Files --> FileTreeWalker : "creates for traversal"
```

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:34-1814](), [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:33-287](), [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:474-650]()

## File Creation and Deletion

### Creating Files and Directories

The `Files.createFile()` method [javalib/src/main/scala/java/nio/file/Files.scala:432-439]() creates a new file by delegating to `FileHelpers.createNewFile()` [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:132-169]():

**POSIX Implementation** uses `fopen` with "w" mode:
```scala
fopen(toCString(path), c"w") match {
  case null => throw UnixException(path, posixErrno.errno)
  case fd => fclose(fd); exists(path)
}
```

**Windows Implementation** uses `CreateFileW`:
```scala
val handle = CreateFileW(
  toCWideStringUTF16LE(path),
  desiredAccess = FILE_GENERIC_WRITE,
  shareMode = FILE_SHARE_ALL,
  securityAttributes = null,
  creationDisposition = CREATE_ALWAYS,
  flagsAndAttributes = FILE_ATTRIBUTE_NORMAL,
  templateFile = null
)
```

The `Files.createDirectory()` method [javalib/src/main/scala/java/nio/file/Files.scala:417-430]() creates a single directory using platform-specific calls. `Files.createDirectories()` [javalib/src/main/scala/java/nio/file/Files.scala:406-415]() recursively creates parent directories as needed.

### Temporary Files and Directories

`Files.createTempFile()` [javalib/src/main/scala/java/nio/file/Files.scala:585-617]() and `Files.createTempDirectory()` [javalib/src/main/scala/java/nio/file/Files.scala:537-583]() use `FileHelpers` to generate unique names and create files/directories:

**POSIX Implementation**: The `createTempDirectoryUnixImpl()` method [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:171-216]() uses the POSIX `mkdtemp()` function to atomically create a directory with a unique name and default 700 permissions.

**Windows Implementation**: Uses a loop with `genTempIdent()` to generate random names until creation succeeds.

### Deleting Files

The `Files.delete()` method [javalib/src/main/scala/java/nio/file/Files.scala:640-648]() has separate implementations:

**POSIX Implementation** [javalib/src/main/scala/java/nio/file/Files.scala:631-638]():
```scala
if (stdio.remove(toCString(ps)) == -1) {
  val fixedErrno = if (errno == EEXIST) ENOTEMPTY else errno
  throw PosixException(ps, fixedErrno)
}
```

**Windows Implementation** [javalib/src/main/scala/java/nio/file/Files.scala:619-629]():
```scala
if (!path.toFile().delete()) {
  val targetFile = path.toFile()
  if (targetFile.isDirectory() && !targetFile.list().isEmpty) {
    throw new DirectoryNotEmptyException(targetFile.getAbsolutePath())
  } else {
    throw new IOException(s"Failed to remove $path")
  }
}
```

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:406-653](), [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:132-216]()

## Copying and Moving Files

### Copy Operations

The `Files.copy()` method has three overloads for different source/target combinations. The `copy(Path, Path, CopyOption[])` method [javalib/src/main/scala/java/nio/file/Files.scala:341-404]() handles file-to-file copying.

**POSIX-Specific Copy Implementation**: The `unixCopyFile()` method [javalib/src/main/scala/java/nio/file/Files.scala:103-339]() implements a robust copy using POSIX I/O operations:

1. Converts POSIX permissions to Unix mode bits [javalib/src/main/scala/java/nio/file/Files.scala:182-215]()
2. Opens target file with appropriate flags (O_TRUNC for replace, O_EXCL for no-replace) [javalib/src/main/scala/java/nio/file/Files.scala:217-255]()
3. Transfers data using buffered read/write loop [javalib/src/main/scala/java/nio/file/Files.scala:257-297]()

The implementation handles special cases like files without write permissions by unlinking and recreating them [javalib/src/main/scala/java/nio/file/Files.scala:234-248]().

**Copy Attributes**: When `COPY_ATTRIBUTES` option is specified [javalib/src/main/scala/java/nio/file/Files.scala:376-402](), the method copies:
- POSIX permissions (owner, group, permissions)
- DOS attributes (hidden, readonly, system, archive)
- File times (creation, modification, access)

### Move Operations

The `Files.move()` method [javalib/src/main/scala/java/nio/file/Files.scala:977-991]() delegates to `moveImpl()` [javalib/src/main/scala/java/nio/file/Files.scala:993-1044]():

**POSIX Implementation** uses `stdio.rename()`:
```scala
if (stdio.rename(sourceCString, targetCString) != 0) {
  throw UnixException(target.toString, errno)
}
```

**Windows Implementation** uses `MoveFileExW()` with flags:
```scala
val flags = 
  MOVEFILE_COPY_ALLOWED |      // Allow copying between volumes
  MOVEFILE_WRITE_THROUGH |     // Block until actually moved
  (if (replaceExisting) MOVEFILE_REPLACE_EXISTING else 0)
  
MoveFileExW(sourceCString, targetCString, flags)
```

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:40-404](), [javalib/src/main/scala/java/nio/file/Files.scala:977-1044]()

## Directory Listing and Traversal

### Directory Listing

The `Files.list()` method [javalib/src/main/scala/java/nio/file/Files.scala:908-928]() returns a lazy Stream of directory entries.

**POSIX Implementation**: The `posixList()` method [javalib/src/main/scala/java/nio/file/Files.scala:774-906]() creates a Stream backed by a Spliterator that:

1. Opens directory with `opendir()` [javalib/src/main/scala/java/nio/file/Files.scala:815-822]()
2. Lazily reads entries with `readdir()` [javalib/src/main/scala/java/nio/file/Files.scala:846-881]()
3. Filters out "." and ".." entries [javalib/src/main/scala/java/nio/file/Files.scala:859-878]()
4. Closes directory on stream close [javalib/src/main/scala/java/nio/file/Files.scala:890-901]()

The implementation never splits the spliterator [javalib/src/main/scala/java/nio/file/Files.scala:844]() to ensure thread-safe sequential access to the underlying `readdir()` buffer.

**Windows Implementation**: Uses `FileHelpers.list()` [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:97-126]() which calls `FindFirstFileW()` and `FindNextFileW()`.

### Directory Tree Traversal

The `Files.walk()` [javalib/src/main/scala/java/nio/file/Files.scala:1138-1154](), `Files.find()` [javalib/src/main/scala/java/nio/file/Files.scala:662-676](), and `Files.walkFileTree()` [javalib/src/main/scala/java/nio/file/Files.scala:1156-1213]() methods use the `FileTreeWalker` class.

#### FileTreeWalker Architecture
```mermaid
flowchart TD
    A["FileTreeWalker"] --> B["spliterator()"]
    B --> C["tryAdvance()"]
    C --> D["next()"]
    
    D --> E["WalkContext"]
    E --> E1["hasNext()"]
    E1 --> E2{"More entries?"}
    
    E2 -->|"Yes"| F["WalkContext.next()"]
    F --> F1["attrRetriever.retrieve()"]
    F1 --> G["WalkEntry"]
    
    E2 -->|"No, pop level"| H["popLevel()"]
    H --> H1["close stream"]
    H1 --> H2["postVisitDirectory()"]
    H2 --> E1
    
    G --> I["visit()"]
    I --> I1{"isDirectory?"}
    I1 -->|"Yes"| J["preVisitDirectory()"]
    J --> K["detectFileSystemLoop()"]
    K --> L["visitCurrentEntryAsDirectory()"]
    L --> L1["Files.list()"]
    L1 --> L2["Create WalkLevel"]
    L2 --> L3["Push to levelStack"]
    
    I1 -->|"No"| M["visitFile()"]
    
    style E fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:500-650]()

#### WalkContext State Machine

The `WalkContext` class [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:203-472]() maintains traversal state using:

- **levelStack**: Stack of `WalkLevel` objects representing directory hierarchy [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:255]()
- **currentLevel**: Current directory being processed [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:244]()
- **lastFileVisitResult**: Controls traversal flow based on FileVisitor return values [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:250]()

The `hasNext()` method [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:268-330]() implements the traversal logic:

```mermaid
stateDiagram-v2
    [*] --> CheckResult
    CheckResult --> HasNext: CONTINUE
    CheckResult --> SkipSiblings: SKIP_SIBLINGS
    CheckResult --> SkipSubtree: SKIP_SUBTREE
    CheckResult --> Terminate: TERMINATE
    
    HasNext --> ReturnTrue: currentIter.hasNext()
    HasNext --> PopLevel: !currentIter.hasNext()
    
    PopLevel --> CloseStream: depth > 0
    CloseStream --> PostVisit: depth > 0
    PostVisit --> CheckStack
    PopLevel --> CheckStack: depth == 0
    
    CheckStack --> UpdateLevel: !levelStack.isEmpty()
    CheckStack --> PoisonContext: levelStack.isEmpty()
    
    UpdateLevel --> CheckResult
    PoisonContext --> [*]
    
    SkipSiblings --> EmptyIterator
    EmptyIterator --> CheckResult
    
    SkipSubtree --> CheckResult
    
    Terminate --> PoisonContext
    
    ReturnTrue --> [*]
```

Sources: [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:203-472]()

#### File System Loop Detection

When following symbolic links, the `detectFileSystemLoop()` method [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:407-434]() checks if a directory has already been visited by comparing file keys or using `Files.isSameFile()`:

```scala
def isLoop(lvl: WalkLevel): Boolean = {
  if (currentLevel.depth == 0) false
  else if (fKey != null) fKey == lvl.attrs.fileKey()
  else Files.isSameFile(path, lvl.path)
}
```

Sources: [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:407-434]()

## Reading and Writing Files

### Reading Files

The `Files.readAllBytes()` method [javalib/src/main/scala/java/nio/file/Files.scala:1023-1034]() reads an entire file into a byte array using `newInputStream()`:

```scala
val in = newInputStream(path, Array.empty)
try {
  val out = new ByteArrayOutputStream()
  in.transferTo(out)
  out.toByteArray()
} finally in.close()
```

For line-based reading, `Files.lines()` [javalib/src/main/scala/java/nio/file/Files.scala:765-769]() returns a Stream backed by a BufferedReader.

### Writing Files

The `Files.write()` method [javalib/src/main/scala/java/nio/file/Files.scala:1213-1233]() writes bytes to a file:

```scala
val out = newOutputStream(path, options)
try {
  out.write(bytes)
} finally out.close()
```

### Stream-Based I/O

The `newInputStream()` [javalib/src/main/scala/java/nio/file/Files.scala:1100-1117]() and `newOutputStream()` [javalib/src/main/scala/java/nio/file/Files.scala:1118-1136]() methods create streams from paths by delegating to the filesystem provider, which uses platform-specific implementations through `FileInputStream` and `FileOutputStream`.

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:765-769](), [javalib/src/main/scala/java/nio/file/Files.scala:1023-1034](), [javalib/src/main/scala/java/nio/file/Files.scala:1100-1136](), [javalib/src/main/scala/java/nio/file/Files.scala:1213-1233]()

## File Attributes and Permissions

### File Attributes

`Files.readAttributes()` [javalib/src/main/scala/java/nio/file/Files.scala:924-936]() reads file attributes with platform-specific implementations:

- For POSIX: Uses `stat`
- For Windows: Uses functions like `GetFileAttributes` and `GetFileTime`

### File Permissions

Methods like `Files.setPosixFilePermissions()` and `File.setReadable()` set file permissions:

- For POSIX: Uses `chmod` with appropriate permission masks
- For Windows: Uses security descriptor manipulation with functions from the Windows API

For example, `File.setReadable()` [javalib/src/main/scala/java/io/File.scala:104-116]() has different implementations:

```scala
// For Windows
updatePermissionsWindows(FILE_GENERIC_READ, readable, ownerOnly)

// For POSIX
val mask = if (!ownerOnly) S_IRUSR | S_IRGRP | S_IROTH else S_IRUSR
updatePermissionsUnix(mask, readable)
```

## Symbolic Link Operations

### Creating Symbolic Links

The `Files.createSymbolicLink()` method [javalib/src/main/scala/java/nio/file/Files.scala:484-535]() creates symbolic links with platform-specific implementations:

**POSIX Implementation**:
```scala
val targetFilename = toCString(target.toString())
val linkFilename = toCString(link.toString())
unistd.symlink(targetFilename, linkFilename) == 0
```

**Windows Implementation**: Uses `CreateSymbolicLinkW()` with flags based on whether the target is a directory [javalib/src/main/scala/java/nio/file/Files.scala:491-524]():
```scala
val flags = 
  if (isDirectory(target, Array(LinkOption.NOFOLLOW_LINKS)))
    SYMBOLIC_LINK_FLAG_DIRECTORY
  else SYMBOLIC_LINK_FLAG_FILE

CreateSymbolicLinkW(
  symlinkFileName = linkFilename,
  targetFileName = targetFilename,
  flags = flags
)
```

On Windows, creating symbolic links requires admin privileges. The implementation attempts unprivileged creation if developer mode is enabled [javalib/src/main/scala/java/nio/file/Files.scala:507-519]().

### Reading Symbolic Links

The `Files.readSymbolicLink()` method [javalib/src/main/scala/java/nio/file/Files.scala:1035-1077]() resolves the target of a symbolic link.

**POSIX Implementation** uses `readlink()`:
```scala
val buffer = new Array[CChar](limits.PATH_MAX.toInt)
val size = unistd.readlink(
  toCString(path.toString()),
  buffer.at(0),
  limits.PATH_MAX
)
if (size < 0) throw UnixException(path.toString, errno)
val target = fromCString(buffer.at(0))
Paths.get(target, Array.empty)
```

**Windows Implementation** uses `GetFinalPathNameByHandleW()` [javalib/src/main/scala/java/nio/file/Files.scala:1056-1077]().

### Detecting Symbolic Links

The `Files.isSymbolicLink()` method [javalib/src/main/scala/java/nio/file/Files.scala:752-760]() checks if a path is a symbolic link by reading attributes with `LinkOption.NOFOLLOW_LINKS`:

```scala
val attrs = readAttributes(
  path,
  classOf[BasicFileAttributes],
  Array(LinkOption.NOFOLLOW_LINKS)
)
attrs != null && attrs.isSymbolicLink()
```

### Symbolic Links in Copy Operations

When copying with `LinkOption.NOFOLLOW_LINKS` [javalib/src/main/scala/java/nio/file/Files.scala:352-355](), the method creates a new symbolic link instead of copying the target:

```scala
if (attrs.isSymbolicLink() &&
    options.contains(LinkOption.NOFOLLOW_LINKS)) {
  if (targetExists) Files.delete(target)
  createSymbolicLink(target, readSymbolicLink(source), Array.empty)
}
```

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:341-404](), [javalib/src/main/scala/java/nio/file/Files.scala:484-535](), [javalib/src/main/scala/java/nio/file/Files.scala:752-760](), [javalib/src/main/scala/java/nio/file/Files.scala:1035-1077]()

## Platform-specific Considerations

### Windows Implementation

Windows-specific code uses functions from packages like `scalanative.windows.FileApi` and `scalanative.windows.WinBaseApi`:

- File operations: `CreateFile`, `ReadFile`, `WriteFile`, `CloseHandle`
- Directory operations: `FindFirstFile`, `FindNextFile`, `FindClose`
- File attributes: `GetFileAttributes`, `SetFileAttributes`
- Security: Security descriptor manipulation functions

### POSIX Implementation

POSIX-specific code uses functions from packages like `scalanative.posix.fcntl`, `scalanative.posix.unistd`, and `scalanative.posix.dirent`:

- File operations: `open`, `read`, `write`, `close`, `unlink`
- Directory operations: `opendir`, `readdir`, `closedir`
- File permissions: `chmod`
- Symbolic links: `symlink`, `readlink`

The `dirent.scala` [posixlib/src/main/scala/scala/scalanative/posix/dirent.scala]() file defines structures and functions for directory operations on POSIX systems, while its C implementation [posixlib/src/main/resources/scala-native/dirent.c]() provides the actual interfacing with the operating system.

### Cross-platform Strategy

The implementation uses the `isWindows` flag from `LinktimeInfo` to determine which code path to use:

```scala
if (isWindows) {
  // Windows-specific code
} else {
  // POSIX-specific code
}
```

This approach enables Scala Native to provide a consistent API across different platforms while handling platform-specific details internally.

Sources: [javalib/src/main/scala/java/nio/file/Files.scala](), [javalib/src/main/scala/java/io/File.scala](), [scala/scalanative/nio/fs/FileHelpers.scala]()

---

# Page: Networking

# Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/io/FileDescriptor.scala](javalib/src/main/scala/java/io/FileDescriptor.scala)
- [javalib/src/main/scala/java/io/FileInputStream.scala](javalib/src/main/scala/java/io/FileInputStream.scala)
- [javalib/src/main/scala/java/io/FileOutputStream.scala](javalib/src/main/scala/java/io/FileOutputStream.scala)
- [javalib/src/main/scala/java/io/FileReader.scala](javalib/src/main/scala/java/io/FileReader.scala)
- [javalib/src/main/scala/java/io/RandomAccessFile.scala](javalib/src/main/scala/java/io/RandomAccessFile.scala)
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala](javalib/src/main/scala/java/lang/impl/PosixThread.scala)
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala](javalib/src/main/scala/java/lang/impl/WindowsThread.scala)
- [javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala](javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala)
- [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala)
- [javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala](javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala)
- [javalib/src/main/scala/java/nio/file/WindowsException.scala](javalib/src/main/scala/java/nio/file/WindowsException.scala)
- [javalib/src/main/scala/java/util/WindowsHelperMethods.scala](javalib/src/main/scala/java/util/WindowsHelperMethods.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala)
- [posixlib/src/main/resources/scala-native/poll.c](posixlib/src/main/resources/scala-native/poll.c)
- [posixlib/src/main/scala/scala/scalanative/posix/poll.scala](posixlib/src/main/scala/scala/scalanative/posix/poll.scala)
- [tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala](tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala)
- [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala](unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala)

</details>



## Purpose and Scope

This document describes the implementation of Java networking APIs (`java.net.*`) in Scala Native. The networking layer provides socket-based communication (TCP and UDP) with platform-specific implementations for Unix-like systems and Windows. The implementation uses the `ObjectHandle` abstraction to unify Unix file descriptors (integers) and Windows socket handles (pointers), and relies on poll-based I/O for timeout and non-blocking operations.

For file descriptor management and the `ObjectHandle` abstraction, see [I/O and File Descriptors](#5.2). For process I/O redirection which also uses file descriptors, see [Process Management](#5.5).

## Socket Implementation Architecture

The networking implementation follows a class hierarchy where platform-agnostic base classes define the API contract, and platform-specific subclasses provide Unix or Windows implementations.

```mermaid
graph TB
    subgraph "Platform-Agnostic Base Classes"
        AbstractPlainSocketImpl["AbstractPlainSocketImpl<br/>(TCP sockets)"]
        AbstractPlainDatagramSocketImpl["AbstractPlainDatagramSocketImpl<br/>(UDP sockets)"]
    end
    
    subgraph "Unix Implementation"
        UnixPlainSocketImpl["UnixPlainSocketImpl"]
        UnixPlainDatagramSocketImpl["UnixPlainDatagramSocketImpl"]
        PosixSocket["posix.sys.socket.*<br/>socket(), connect(), bind()"]
        PosixPoll["posix.poll.poll()<br/>struct_pollfd"]
    end
    
    subgraph "Windows Implementation"
        WindowsPlainSocketImpl["WindowsPlainSocketImpl"]
        WindowsPlainDatagramSocketImpl["WindowsPlainDatagramSocketImpl"]
        WinSocket["WinSocketApi.*<br/>WSASocketW(), connect()"]
        WSAPoll["WinSocketApi.WSAPoll()<br/>WSAPollFd"]
    end
    
    subgraph "Common Abstractions"
        FileDescriptor["FileDescriptor<br/>(fd: Int or handle: Handle)"]
        ObjectHandle["ObjectHandle<br/>(value: Long)"]
    end
    
    AbstractPlainSocketImpl --> UnixPlainSocketImpl
    AbstractPlainSocketImpl --> WindowsPlainSocketImpl
    AbstractPlainDatagramSocketImpl --> UnixPlainDatagramSocketImpl
    AbstractPlainDatagramSocketImpl --> WindowsPlainDatagramSocketImpl
    
    UnixPlainSocketImpl --> PosixSocket
    UnixPlainSocketImpl --> PosixPoll
    UnixPlainSocketImpl --> FileDescriptor
    
    WindowsPlainSocketImpl --> WinSocket
    WindowsPlainSocketImpl --> WSAPoll
    WindowsPlainSocketImpl --> FileDescriptor
    
    UnixPlainDatagramSocketImpl --> PosixSocket
    UnixPlainDatagramSocketImpl --> PosixPoll
    
    WindowsPlainDatagramSocketImpl --> WinSocket
    WindowsPlainDatagramSocketImpl --> WSAPoll
    
    FileDescriptor --> ObjectHandle
```

**Sources:** [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:1-167](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:1-134](), [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala:1-125](), [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala:1-104]()

### Platform Abstraction Strategy

| Aspect | Unix Implementation | Windows Implementation |
|--------|-------------------|----------------------|
| Socket Handle Type | `Int` (file descriptor) | `Handle` (pointer to socket) |
| Socket Creation | `socket.socket(af, sockType, 0)` | `WSASocketW(af, sockType, protocol, ...)` |
| Poll Function | `poll(fds, nfds, timeout)` | `WSAPoll(fds, nfds, timeout)` |
| Poll FD Structure | `struct_pollfd` | `WSAPollFd` |
| Blocking Mode | `fcntl(fd, F_SETFL, O_NONBLOCK)` | `ioctlSocket(handle, FIONBIO, mode)` |
| Socket Closure | `unistd.close(fd)` | `closeSocket(handle)` |
| Error Reporting | `errno` | `WSAGetLastError()` |

**Sources:** [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:18-36](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:17-31](), [javalib/src/main/scala/java/io/FileDescriptor.scala:18-65]()

## Socket Creation and Initialization

### TCP Socket Creation

The `create()` method establishes a new socket. The Unix implementation directly calls POSIX `socket()`, while Windows uses `WSASocketW()` with additional flags for overlapped I/O.

**Unix TCP Socket Creation:**
```scala
// UnixPlainSocketImpl.scala:18-36
val af = if (SocketHelpers.getUseIPv4Stack()) socket.AF_INET else socket.AF_INET6
val sockType = if (streaming) socket.SOCK_STREAM else socket.SOCK_DGRAM
val sock = socket.socket(af, sockType, 0)
if (sock < 0) throw new IOException(...)
fd = new FileDescriptor(sock)
```

**Windows TCP Socket Creation:**
```scala
// WindowsPlainSocketImpl.scala:17-31
WinSocketApiOps.init()  // Initialize Winsock
val socket = WSASocketW(
  addressFamily = unixSocket.AF_INET,
  socketType = unixSocket.SOCK_STREAM,
  protocol = 0,
  protocolInfo = null,
  group = 0.toUInt,
  flags = WSA_FLAG_OVERLAPPED
)
if (socket == InvalidSocket) throw new IOException(...)
fd = new FileDescriptor(socket, readOnly = false)
```

**Sources:** [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:18-36](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:17-31]()

### UDP Socket Creation

UDP sockets use `SOCK_DGRAM` and enable broadcast by default using `setsockopt()` with `SO_BROADCAST`.

**Unix UDP Socket Creation:**
```scala
// UnixPlainDatagramSocketImpl.scala:20-44
val sock = posix.sys.socket.socket(af, posix.sys.socket.SOCK_DGRAM, 0)
val broadcastPrt = stackalloc[CInt]()
!broadcastPrt = 1
posix.sys.socket.setsockopt(
  sock,
  posix.sys.socket.SOL_SOCKET,
  posix.sys.socket.SO_BROADCAST,
  broadcastPrt.asInstanceOf[Ptr[Byte]],
  sizeof[CInt].toUInt
)
fd = new FileDescriptor(sock)
```

**Windows UDP Socket Creation:**
```scala
// WindowsPlainDatagramSocketImpl.scala:18-49
val socket = WSASocketW(
  addressFamily = unixSocket.AF_INET,
  socketType = unixSocket.SOCK_DGRAM,
  protocol = 0,
  protocolInfo = null,
  group = 0.toUInt,
  flags = WSA_FLAG_OVERLAPPED
)
// Similar broadcast setup with setsockopt
```

**Sources:** [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala:20-44](), [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala:18-49]()

## Connection Management with Poll-Based Timeouts

### Connect with Timeout

When connecting to a remote host with a timeout, the socket is temporarily set to non-blocking mode, the connect operation is initiated, and `poll()` (or `WSAPoll()` on Windows) waits for the connection to complete or time out.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Impl as "UnixPlainSocketImpl<br/>or WindowsPlainSocketImpl"
    participant Socket as "Socket FD/Handle"
    participant Poll as "poll() / WSAPoll()"
    
    App->>Impl: connect(address, timeout)
    Impl->>Socket: setSocketFdBlocking(fd, false)
    Impl->>Socket: connect(fd, address)
    Note over Socket: Returns EINPROGRESS<br/>or WSAEWOULDBLOCK
    Impl->>Poll: poll(fd, POLLIN|POLLOUT, timeout)
    
    alt Success
        Poll-->>Impl: POLLOUT set
        Impl->>Socket: setSocketFdBlocking(fd, true)
        Impl-->>App: Connected
    else Timeout
        Poll-->>Impl: 0 (timeout)
        Impl-->>App: SocketTimeoutException
    else Error
        Poll-->>Impl: POLLERR or POLLHUP
        Impl-->>App: ConnectException
    end
```

**Unix Implementation:**
[javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:38-86]()

The `tryPollOnConnect()` method handles timeouts with retry logic for interrupted system calls (`EINTR`):

```scala
// UnixPlainSocketImpl.scala:38-86
protected final def tryPollOnConnect(timeout: Int): Unit = {
  val hasTimeout = timeout > 0
  val deadline = if (hasTimeout) System.currentTimeMillis() + timeout else 0L
  val pollFd: Ptr[struct_pollfd] = stackalloc[struct_pollfd](nAlloc)
  
  pollFd.fd = fd.fd
  pollFd.events = (POLLIN | POLLOUT).toShort
  
  @tailrec def loop(remainingTimeout: Int): Unit = {
    val pollRes = poll(pollFd, nAlloc, remainingTimeout)
    val revents = pollFd.revents
    
    pollRes match {
      case err if err < 0 =>
        val errCode = errno
        if (errCode == EINTR && hasTimeout) {
          val remaining = deadline - System.currentTimeMillis()
          if (remaining > 0) loop(remaining.toInt)
          else failWithTimeout()
        } else throw new SocketException(...)
      case 0 => failWithTimeout()
      case _ => checkRevents(revents)
    }
  }
}
```

**Windows Implementation:**
[javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:33-78]()

Windows uses `WSAPoll()` with similar retry logic for `WSAEINTR`:

```scala
// WindowsPlainSocketImpl.scala:33-78
protected final def tryPollOnConnect(timeout: Int): Unit = {
  val pollFd: Ptr[WSAPollFd] = stackalloc[WSAPollFd](nAlloc)
  pollFd.socket = fd.handle
  pollFd.events = (POLLIN | POLLOUT).toShort
  
  @tailrec def loop(remainingTimeout: Int): Unit = {
    val pollRes = WSAPoll(pollFd, nAlloc, remainingTimeout)
    // Similar logic with WSAGetLastError() and WSAEINTR
  }
}
```

**Sources:** [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:38-86](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:33-78]()

### Accept with Timeout

The `accept()` operation on server sockets also uses polling to implement timeouts. The socket waits for incoming connections by polling for `POLLIN` events.

**Unix Accept Implementation:**
```scala
// UnixPlainSocketImpl.scala:88-123
protected def tryPollOnAccept(): Unit = {
  val pollFd: Ptr[struct_pollfd] = stackalloc[struct_pollfd](nAlloc)
  pollFd.fd = fd.fd
  pollFd.events = POLLIN.toShort
  
  val pollRes = poll(pollFd, nAlloc, timeout)
  val revents = pollFd.revents
  
  pollRes match {
    case err if err < 0 => throw new SocketException(...)
    case 0 => throw new SocketTimeoutException(...)
    case _ => checkReventsForAccept(revents)
  }
}
```

**Sources:** [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:88-123](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:80-116]()

## Non-Blocking Mode and File Descriptor Options

### Setting Blocking Mode on Unix

Unix sockets use `fcntl()` with `F_GETFL` and `F_SETFL` to manipulate the `O_NONBLOCK` flag:

```scala
// UnixPlainSocketImpl.scala:125-166
protected def setSocketFdBlocking(fd: FileDescriptor, blocking: Boolean): Unit = {
  updateSocketFdOpts(fd.fd) { oldOpts =>
    if (blocking) oldOpts & ~O_NONBLOCK
    else oldOpts | O_NONBLOCK
  }
}

private def updateSocketFdOpts(fdFd: Int)(mapping: CInt => CInt): Int = {
  val oldOpts = getSocketFdOpts(fdFd)
  setSocketFdOpts(fdFd, mapping(oldOpts))
  oldOpts
}

private def getSocketFdOpts(fdFd: Int): CInt = {
  val opts = fcntl(fdFd, F_GETFL, 0)
  if (opts == -1) throw new ConnectException(...)
  opts
}

private def setSocketFdOpts(fdFd: Int, opts: Int): Unit = {
  val ret = fcntl(fdFd, F_SETFL, opts)
  if (ret == -1) throw new ConnectException(...)
}
```

**Sources:** [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:125-166]()

### Setting Blocking Mode on Windows

Windows uses `ioctlSocket()` with the `FIONBIO` command to control blocking behavior:

```scala
// WindowsPlainSocketImpl.scala:118-131
protected def setSocketFdBlocking(fd: FileDescriptor, blocking: Boolean): Unit = {
  val mode = stackalloc[Int]()
  if (blocking) !mode = 0
  else !mode = 1
  if (ioctlSocket(fd.handle, FIONBIO, mode) != 0)
    throw new SocketException(...)
}
```

**Sources:** [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:118-131](), [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala:89-103]()

## Poll Structures and Event Handling

### Poll Structure Definitions

The `poll()` system call uses different structures on Unix and Windows:

**Unix `struct_pollfd`:**
```scala
// posix/poll.scala:16-20
type struct_pollfd = CStruct3[
  CInt,         // file descriptor
  pollEvent_t,  // requested events
  pollEvent_t   // returned events
]
```

**Windows `WSAPollFd`:**
```scala
// Windows uses similar structure with socket handle instead of fd
Ptr[WSAPollFd] with fields:
  socket: Handle    // socket handle
  events: Short     // requested events
  revents: Short    // returned events
```

**Sources:** [posixlib/src/main/scala/scala/scalanative/posix/poll.scala:16-20]()

### Poll Events

Poll events indicate socket readiness states. Both Unix and Windows support similar event flags, though Windows uses `WSAPoll()` constants:

| Event | Unix (poll.h) | Windows (Winsock2) | Description |
|-------|---------------|-------------------|-------------|
| Input Ready | `POLLIN` | `POLLIN` | Data available to read |
| Output Ready | `POLLOUT` | `POLLOUT` | Socket ready for writing |
| Error | `POLLERR` | `POLLERR` | Error condition |
| Hangup | `POLLHUP` | `POLLHUP` | Connection closed |
| Invalid Request | `POLLNVAL` | `POLLNVAL` | Invalid socket/fd |
| Priority Data | `POLLPRI` | `POLLPRI` | Urgent data |

**Connection Establishment Check:**
When connecting, implementations check for `POLLOUT` (success) vs `POLLERR`/`POLLHUP`/`POLLIN` (error conditions):

```scala
// UnixPlainSocketImpl.scala:68-80
if ((revents & POLLNVAL) != 0) {
  throw new ConnectException("invalid poll request")
} else if ((revents & (POLLIN | POLLHUP)) != 0) {
  throw new ConnectException("Connection refused")
} else if ((revents & POLLERR) != 0) {
  throw new ConnectException("poll POLLERR")
}
// else POLLOUT is set - connection succeeded
```

**Sources:** [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:68-80](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:64-72](), [posixlib/src/main/scala/scala/scalanative/posix/poll.scala:69-107]()

## Datagram (UDP) Socket Operations

UDP sockets inherit from `AbstractPlainDatagramSocketImpl` and implement connectionless communication patterns. The main difference from TCP sockets is the use of `sendto()` and `recvfrom()` for I/O, but they share the same poll-based timeout mechanism.

```mermaid
graph TB
    subgraph "UDP Socket Operations"
        Create["create()<br/>SOCK_DGRAM"]
        Broadcast["Enable SO_BROADCAST<br/>setsockopt()"]
        Bind["bind()<br/>to local port"]
        Send["send() / sendto()"]
        Receive["receive() / recvfrom()"]
        Poll["tryPoll('send'/'receive')<br/>with SO_TIMEOUT"]
    end
    
    subgraph "Polling for Timeouts"
        PollSetup["Setup pollfd<br/>events = POLLIN"]
        PollCall["poll() / WSAPoll()<br/>timeout from SO_TIMEOUT"]
        CheckResult["Check revents<br/>POLLIN, POLLERR, etc."]
    end
    
    Create --> Broadcast
    Broadcast --> Bind
    Bind --> Send
    Bind --> Receive
    
    Send --> Poll
    Receive --> Poll
    
    Poll --> PollSetup
    PollSetup --> PollCall
    PollCall --> CheckResult
```

**Sources:** [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala:20-44](), [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala:18-49]()

### UDP Poll Operations

Both Unix and Windows UDP implementations provide a `tryPoll()` method that's called before receive/send operations when timeouts are set:

**Unix UDP Polling:**
```scala
// UnixPlainDatagramSocketImpl.scala:46-81
protected def tryPoll(op: String): Unit = {
  val pollFd: Ptr[struct_pollfd] = stackalloc[struct_pollfd](nAlloc)
  pollFd.fd = fd.fd
  pollFd.events = POLLIN.toShort
  
  val pollRes = poll(pollFd, nAlloc, timeout)
  val revents = pollFd.revents
  
  pollRes match {
    case err if err < 0 => throw new SocketException(s"${op} failed, poll errno: $errno")
    case 0 => throw new SocketTimeoutException(s"${op} timed out, SO_TIMEOUT: ${timeout}")
    case _ => checkRevents(revents, op)
  }
}
```

**Windows UDP Polling:**
```scala
// WindowsPlainDatagramSocketImpl.scala:51-87
protected def tryPoll(op: String): Unit = {
  val pollFd: Ptr[WSAPollFd] = stackalloc[WSAPollFd](nAlloc)
  pollFd.socket = fd.handle
  pollFd.events = POLLIN.toShort
  
  val pollRes = WSAPoll(pollFd, nAlloc, timeout)
  // Similar error handling with WSAGetLastError()
}
```

**Sources:** [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala:46-81](), [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala:51-87]()

## FileDescriptor and ObjectHandle Integration

### FileDescriptor for Sockets

The `FileDescriptor` class holds either a Unix file descriptor (`Int`) or a Windows socket handle (`Handle`/`Ptr[Byte]`), wrapped in an `AtomicObjectHandle` for thread-safe access:

```scala
// FileDescriptor.scala:18-65
final class FileDescriptor private[java] (
  private val fileHandle: AtomicObjectHandle,
  readOnly: Boolean
) {
  private[java] def fd: Int = get().asInt        // Unix
  private[java] def handle: Handle = get().asHandle  // Windows
  
  @inline private[java] def get(): ObjectHandle = fileHandle.get()
  @alwaysinline def valid(): Boolean = get().valid()
  private[java] def close(): Unit = fileHandle.close()
}
```

**Sources:** [javalib/src/main/scala/java/io/FileDescriptor.scala:18-65]()

### ObjectHandle Abstraction

`ObjectHandle` provides a universal representation that stores both Unix integer file descriptors and Windows pointer handles as a single `Long` value:

```scala
// ObjectHandle.scala:11-31
class ObjectHandle(val value: Long) extends AnyVal {
  def asInt: Int = value.toInt
  def asHandle: Handle = 
    runtime.fromRawPtr[Byte](runtime.Intrinsics.castLongToRawPtr(value))
  
  def valid(): Boolean = value != ObjectHandle.Invalid.value
  
  def close(): Unit = if (valid())
    if (LinktimeInfo.isWindows) CloseHandle(asHandle) 
    else unistd.close(asInt)
}

object ObjectHandle {
  def apply(id: Int): ObjectHandle = new ObjectHandle(id.toLong)
  def apply(handle: Handle): ObjectHandle = new ObjectHandle(handle.toLong)
  
  val Invalid: ObjectHandle =
    if (LinktimeInfo.isWindows) ObjectHandle(INVALID_HANDLE_VALUE)
    else ObjectHandle(-1)
}
```

This abstraction allows socket implementations to work with a single `FileDescriptor` type regardless of platform, with platform-specific access via `.fd` (Unix) or `.handle` (Windows).

**Sources:** [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala:11-31](), [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala:7-20]()

## Test Infrastructure and Socket Helpers

The test suite provides utilities for creating and testing sockets across platforms:

### Socket Test Helpers

```mermaid
graph LR
    subgraph "Test Helpers"
        CreateSocket["createAndCheckUdpSocket(domain)<br/>AF_INET or AF_INET6"]
        GetLoopback["getUdpLoopbackSockets()<br/>Creates connected pair"]
        CheckIO["checkIoResult(v, label)<br/>Validates I/O operations"]
        PollReady["pollReadyToRecv(fd, timeout)<br/>Wait for input"]
        SetBlocking["setSocketBlocking(socket)<br/>fcntl or ioctlSocket"]
    end
    
    subgraph "Platform Detection"
        IsWindows["isWindows<br/>LinktimeInfo"]
        HasIPv6["hasLoopbackAddress()<br/>Check IPv6 availability"]
    end
    
    CreateSocket --> IsWindows
    GetLoopback --> CreateSocket
    PollReady --> IsWindows
    SetBlocking --> IsWindows
    HasIPv6 --> GetLoopback
```

**Sources:** [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala:28-348]()

### Platform-Specific Socket Creation in Tests

The test helpers demonstrate how to create sockets on both platforms:

```scala
// SocketTestHelpers.scala:44-61
def createAndCheckUdpSocket(domain: CInt): CInt = {
  if (isWindows) {
    val socket = WSASocketW(
      addressFamily = domain,
      socketType = SOCK_DGRAM,
      protocol = IPPROTO_UDP,
      protocolInfo = null,
      group = 0.toUInt,
      flags = WSA_FLAG_OVERLAPPED
    )
    assertNotEquals("socket create", InvalidSocket, socket)
    socket.toInt
  } else {
    val sock = socket(domain, SOCK_DGRAM, IPPROTO_UDP)
    assertNotEquals("socket create", -1, sock)
    sock
  }
}
```

**Sources:** [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala:44-61]()

### IPv6 Availability Detection

Tests use `hasLoopbackAddress()` to detect IPv6 support using `getaddrinfo()`:

```scala
// SocketTestHelpers.scala:217-288
def hasLoopbackAddress(family: CInt, socktype: CInt, protocol: CInt): Boolean = {
  if (isWindows) {
    true  // Assume available on Windows CI
  } else {
    val localhost = if (family == AF_INET) c"127.0.0.1" else c"::1"
    val hints = stackalloc[addrinfo]()
    hints.ai_family = family
    hints.ai_socktype = socktype
    hints.ai_protocol = protocol
    hints.ai_flags = AI_NUMERICHOST
    
    val resultPtr = stackalloc[Ptr[addrinfo]]()
    val status = getaddrinfo(localhost, null, hints, resultPtr)
    
    if (status == 0) freeaddrinfo(!resultPtr)
    status == 0  // Found if status is 0
  }
}
```

**Sources:** [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala:217-288]()

## Summary

The networking implementation in Scala Native provides:

1. **Unified API with Platform-Specific Backends**: Abstract base classes (`AbstractPlainSocketImpl`, `AbstractPlainDatagramSocketImpl`) define the contract, while platform-specific subclasses implement Unix and Windows socket operations.

2. **ObjectHandle Abstraction**: The `ObjectHandle` class stores both Unix file descriptors (integers) and Windows socket handles (pointers) as a single `Long` value, enabling unified socket management through `FileDescriptor`.

3. **Poll-Based Timeout Mechanism**: Both TCP and UDP operations use `poll()` (Unix) or `WSAPoll()` (Windows) to implement non-blocking I/O with timeouts. The implementation includes retry logic for interrupted system calls.

4. **Platform-Specific Socket Operations**:
   - Unix: Direct POSIX `socket()`, `connect()`, `bind()`, `poll()` calls with `fcntl()` for blocking mode
   - Windows: Winsock2 API with `WSASocketW()`, `WSAPoll()`, and `ioctlSocket()` for blocking mode

5. **Comprehensive Test Infrastructure**: Test helpers provide cross-platform socket creation, IPv6 detection, and validation utilities.

The implementation ensures Java networking code runs efficiently on both Unix-like systems and Windows while maintaining API compatibility with the Java standard library.

---

# Page: Process Management

# Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/resources/scala-native/lang/javalib_spawn.c](javalib/src/main/resources/scala-native/lang/javalib_spawn.c)
- [javalib/src/main/scala/java/lang/Process.scala](javalib/src/main/scala/java/lang/Process.scala)
- [javalib/src/main/scala/java/lang/ProcessBuilder.scala](javalib/src/main/scala/java/lang/ProcessBuilder.scala)
- [javalib/src/main/scala/java/lang/ProcessHandle.scala](javalib/src/main/scala/java/lang/ProcessHandle.scala)
- [javalib/src/main/scala/java/lang/process/GenericProcessInfo.scala](javalib/src/main/scala/java/lang/process/GenericProcessInfo.scala)
- [javalib/src/main/scala/java/lang/process/PipeIO.scala](javalib/src/main/scala/java/lang/process/PipeIO.scala)
- [javalib/src/main/scala/java/lang/process/UnixProcess.scala](javalib/src/main/scala/java/lang/process/UnixProcess.scala)
- [javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala](javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala)
- [posixlib/src/main/resources/scala-native/bsd/kevent.c](posixlib/src/main/resources/scala-native/bsd/kevent.c)
- [posixlib/src/main/scala/scala/scalanative/bsd/kevent.scala](posixlib/src/main/scala/scala/scalanative/bsd/kevent.scala)
- [unit-tests/native/src/test/scala/org/scalanative/testsuite/javalib/lang/ProcessInheritTest.scala](unit-tests/native/src/test/scala/org/scalanative/testsuite/javalib/lang/ProcessInheritTest.scala)
- [unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/ProcessTestOnJDK9.scala](unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/ProcessTestOnJDK9.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/ProcessTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/ProcessTest.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/ProcessUtils.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/ProcessUtils.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/RuntimeTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/RuntimeTest.scala)

</details>



## Purpose and Scope

This page documents the implementation of process creation and management in Scala Native's Java standard library. It covers the `ProcessBuilder` API for configuring and launching external processes, the platform-specific strategies for process creation (fork vs posix_spawn on Unix, CreateProcess on Windows), I/O redirection and pipe management, process lifecycle operations (waiting, destroying), and the JDK 9+ ProcessHandle API.

For general I/O operations on file descriptors, see [I/O and File Descriptors](#5.2). For network-related processes, see [Networking](#5.4).

---

## ProcessBuilder Configuration

The `ProcessBuilder` class provides the primary API for configuring and launching external processes. Users construct a `ProcessBuilder` with a command and optional arguments, configure environment variables, working directory, and I/O redirection, then call `start()` to create a `Process` instance.

### Configuration Options

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `command` | `List[String]` | Required | Executable and arguments |
| `environment` | `Map[String,String]` | Parent's env | Environment variables |
| `directory` | `File` | Current dir | Working directory |
| `redirectInput` | `Redirect` | `PIPE` | Stdin redirection |
| `redirectOutput` | `Redirect` | `PIPE` | Stdout redirection |
| `redirectError` | `Redirect` | `PIPE` | Stderr redirection |
| `redirectErrorStream` | `Boolean` | `false` | Merge stderr to stdout |

The `Redirect` type supports five modes defined in `ProcessBuilder.Redirect.Type`:

- **PIPE**: Create a pipe between parent and child (default)
- **INHERIT**: Child inherits parent's file descriptor
- **READ**: Read from a file (input only)
- **WRITE**: Write to a file, truncating if exists
- **APPEND**: Write to a file, appending if exists

Sources: [javalib/src/main/scala/java/lang/ProcessBuilder.scala:1-222]()

---

## Process Creation Architecture

```mermaid
graph TB
    PB["ProcessBuilder.start()"]
    GP["GenericProcess.apply()"]
    
    subgraph "Platform Detection"
        IsWin{"Platform.isWindows?"}
    end
    
    subgraph "Unix Path"
        UPF["UnixProcessFactory"]
        HasChdir{"hasFileActionsAddChdir()?"}
        Spawn["spawnChild()"]
        Fork["forkChild()"]
        IsCwd{"isCwd?"}
    end
    
    subgraph "Windows Path"
        WPF["WindowsProcessFactory"]
        WinSpawn["CreateProcess()"]
    end
    
    subgraph "Process Instances"
        UnixProc["UnixProcess"]
        WinProc["WindowsProcess"]
        Handle["UnixProcessHandle / WindowsProcessHandle"]
    end
    
    PB --> GP
    GP --> IsWin
    
    IsWin -->|"Unix/macOS"| UPF
    IsWin -->|"Windows"| WPF
    
    UPF --> IsCwd
    IsCwd -->|"true"| HasChdir
    IsCwd -->|"false"| HasChdir
    HasChdir -->|"true"| Spawn
    HasChdir -->|"false && !isCwd"| Fork
    
    Spawn --> UnixProc
    Fork --> UnixProc
    UnixProc --> Handle
    
    WPF --> WinSpawn
    WinSpawn --> WinProc
    WinProc --> Handle
```

**Process Creation Decision Flow**

The factory pattern routes process creation to platform-specific implementations. On Unix systems, the choice between `posix_spawn` and `fork` depends on OS capabilities and whether the working directory needs to change.

Sources: [javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala:17-259]()

---

## Unix Process Creation Strategies

### posix_spawn Strategy

The `spawnChild()` method uses the POSIX `posix_spawn()` system call, which is more efficient and safer than fork-exec on modern systems. This strategy is preferred when:

1. The OS supports `posix_spawn_file_actions_addchdir()` (or the `_np` variant)
2. OR the working directory does not need to change (`isCwd == true`)

**Key advantages:**
- No memory duplication (more efficient than fork)
- Safer in multi-threaded environments
- Supports file actions to set up child I/O before exec

The implementation uses `posix_spawn_file_actions_t` to configure:
- Working directory changes via `fileActionsAddChdir()`
- File descriptor redirections via `posix_spawn_file_actions_adddup2()`
- File openings via `posix_spawn_file_actions_addopen()`
- File closures via `posix_spawn_file_actions_addclose()`

```mermaid
graph TB
    Start["spawnChild()"]
    Init["posix_spawn_file_actions_init()"]
    
    subgraph "Setup File Actions"
        Chdir["fileActionsAddChdir()"]
        SetupIn["Setup stdin redirection"]
        SetupOut["Setup stdout redirection"]
        SetupErr["Setup stderr redirection"]
        ClosePipes["Close parent pipe ends"]
    end
    
    subgraph "Spawn Attempt"
        BinPath["Find binary in PATH"]
        TrySpawn["posix_spawn()"]
        Retry{"EAGAIN?"}
        Fallback{"ENOEXEC?"}
        ShellFallback["Spawn with /bin/sh -c"]
    end
    
    Success["Return UnixProcess"]
    Destroy["posix_spawn_file_actions_destroy()"]
    
    Start --> Init
    Init --> Chdir
    Chdir --> SetupIn
    SetupIn --> SetupOut
    SetupOut --> SetupErr
    SetupErr --> ClosePipes
    ClosePipes --> BinPath
    BinPath --> TrySpawn
    TrySpawn --> Retry
    Retry -->|"Yes, attempt<4"| TrySpawn
    Retry -->|"No"| Fallback
    Fallback -->|"Yes"| ShellFallback
    Fallback -->|"No"| Success
    ShellFallback --> Success
    Success --> Destroy
```

**posix_spawn Process Setup Flow**

The spawn strategy builds a file actions list before spawning, enabling the OS to atomically set up the child's execution environment.

Sources: [javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala:134-259](), [javalib/src/main/resources/scala-native/lang/javalib_spawn.c:1-110]()

### fork Strategy

The `forkChild()` method uses the traditional `fork()` + `execve()` approach when `posix_spawn_file_actions_addchdir()` is unavailable and the working directory must change. This primarily affects 32-bit systems and older OS versions.

**Known Issue (Issue #4619):**
The fork path has an intermittent defect where child processes may hang (zero CPU or high CPU loop) when the working directory is changed. This affects projects like os-lib, kyo, and scalafmt.

```mermaid
graph TB
    Start["forkChild()"]
    Pipes["Create pipes"]
    ForkCall["fork()"]
    IsChild{"pid == 0?"}
    
    subgraph "Child Process"
        SetupStdin["setupChildFDS(stdin)"]
        SetupStdout["setupChildFDS(stdout)"]
        SetupStderr["setupChildFDS(stderr)"]
        Chdir["chdir() if needed"]
        ClosePipes["Close pipe FDs"]
        FindBin["Find binary in PATH"]
        Execve["execve()"]
        ExecFail["exit(127)"]
    end
    
    subgraph "Parent Process"
        CreateHandle["Create UnixProcessHandle"]
        ReturnProc["Return UnixProcess"]
    end
    
    Start --> Pipes
    Pipes --> ForkCall
    ForkCall --> IsChild
    
    IsChild -->|"Yes (child)"| SetupStdin
    SetupStdin --> SetupStdout
    SetupStdout --> SetupStderr
    SetupStderr --> Chdir
    Chdir --> ClosePipes
    ClosePipes --> FindBin
    FindBin --> Execve
    Execve --> ExecFail
    
    IsChild -->|"No (parent)"| CreateHandle
    CreateHandle --> ReturnProc
```

**fork-exec Process Creation Flow**

In the fork path, the child process must manually set up its environment after forking but before calling exec. This is less efficient and more error-prone than posix_spawn.

Sources: [javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala:44-132]()

### Platform Support Detection

The `hasFileActionsAddChdir()` function in native code detects whether `posix_spawn_file_actions_addchdir()` is available at compile time:

| Platform | Support | Notes |
|----------|---------|-------|
| Linux glibc ≥ 2.29 | Yes (`_np` form) | Ubuntu 22.04+, RHEL 9+ |
| Linux 32-bit | No | Known limitation |
| macOS ≥ 11.1 | Yes (`_np` form) | Apple Silicon and Intel |
| macOS ≥ 26.0 | Yes (standard) | Future versions |
| NetBSD ≥ 11 | Possible | Untested |
| FreeBSD ≥ 13.1 | Possible | Untested |
| OpenBSD | No | Not available |
| musl libc | Possible | In git since 2019, not enabled |

Sources: [javalib/src/main/resources/scala-native/lang/javalib_spawn.c:11-79](), [javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala:17-23]()

---

## I/O Redirection and Pipe Management

### Pipe Creation

For each `Redirect.PIPE` configuration, the factory creates a bidirectional pipe using `unistd.pipe()`. The pipe file descriptors are arranged as:

- Input pipe: `[child_read, parent_write]`
- Output pipe: `[parent_read, child_write]`
- Error pipe: `[parent_read, child_write]`

After process creation, the parent closes its unused ends and wraps the remaining file descriptors in Java streams.

```mermaid
graph LR
    subgraph "Parent Process"
        ParentIn["OutputStream (write)"]
        ParentOut["InputStream (read)"]
        ParentErr["InputStream (read)"]
    end
    
    subgraph "Pipe File Descriptors"
        InPipe["infds[0,1]"]
        OutPipe["outfds[0,1]"]
        ErrPipe["errfds[0,1]"]
    end
    
    subgraph "Child Process"
        ChildStdin["stdin (fd 0)"]
        ChildStdout["stdout (fd 1)"]
        ChildStderr["stderr (fd 2)"]
    end
    
    ParentIn -->|"write to infds[1]"| InPipe
    InPipe -->|"read from infds[0]"| ChildStdin
    
    ChildStdout -->|"write to outfds[1]"| OutPipe
    OutPipe -->|"read from outfds[0]"| ParentOut
    
    ChildStderr -->|"write to errfds[1]"| ErrPipe
    ErrPipe -->|"read from errfds[0]"| ParentErr
```

**Process Pipe Architecture**

Each pipe connects one end in the parent to the corresponding standard stream in the child.

Sources: [javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala:272-295]()

### PipeIO Stream Implementation

The `PipeIO` class wraps pipe file descriptors in Java-compatible input/output streams. It implements a "drain" mechanism to handle the lifecycle of pipe data after child process termination.

**Key challenge:** When a child process exits, the OS closes its pipe ends and marks EOF in the pipe. However, the parent must:
1. Read all remaining data from the pipe before closing its end
2. Make that data available to callers even after the pipe FD is closed
3. Prevent data loss due to premature FD closure

The `drain()` method solves this by:
1. Checking if any data remains in the pipe using `available()`
2. Reading all available bytes into a `ByteArrayInputStream`
3. Switching the internal `src` reference from `FileInputStream` to `ByteArrayInputStream`
4. Closing the underlying `FileInputStream` and its OS file descriptor

```mermaid
stateDiagram-v2
    [*] --> FileInputStream: create PipeIO
    
    FileInputStream --> Reading: read()
    Reading --> FileInputStream: data available
    Reading --> EOF: pipe closed
    
    FileInputStream --> Draining: drain() called
    Draining --> CheckAvailable: available()
    
    CheckAvailable --> ByteArray: data > 0
    CheckAvailable --> NullInput: data == 0
    
    ByteArray --> Closed: close FD
    NullInput --> Closed: close FD
    
    EOF --> Closed: switchToNullInput()
    
    Closed --> [*]
```

**PipeIO State Transitions**

The stream transitions from reading the OS pipe to reading buffered data or null input after draining.

The implementation uses synchronized methods to prevent race conditions between concurrent reads and the drain operation. This ensures that:
- No thread reads while drain() is copying pipe data
- The `src` reference switch is atomic
- Data is not lost during the transition

Sources: [javalib/src/main/scala/java/lang/process/PipeIO.scala:1-177]()

---

## Process Lifecycle Management

### Process Creation and Handle Management

Each created process is represented by a `GenericProcess` instance that holds:
- A platform-specific handle (`UnixProcessHandle` or `WindowsProcessHandle`)
- Input/output/error streams
- Cached exit value once the process terminates

```mermaid
classDiagram
    class Process {
        <<abstract>>
        +destroy()
        +destroyForcibly() Process
        +exitValue() int
        +getInputStream() InputStream
        +getOutputStream() OutputStream
        +getErrorStream() InputStream
        +isAlive() boolean
        +waitFor() int
        +waitFor(timeout, unit) boolean
        +toHandle() ProcessHandle
        +onExit() CompletableFuture
        +pid() long
    }
    
    class GenericProcess {
        -handle: ProcessHandle
        -fdIn: FileDescriptor
        -fdOut: FileDescriptor
        -fdErr: FileDescriptor
        +destroy()
        +destroyForcibly()
        +exitValue()
        +waitFor()
    }
    
    class UnixProcess {
        +apply(handle, fds...) GenericProcess
        +waitpidNoECHILD(pid)
        +waitpidAndComplete(pid)
        +getExitCodeFromWaitStatus(wstatus) int
    }
    
    class UnixProcessHandle {
        -pid: pid_t
        -builder: ProcessBuilder
        -info: ProcessHandle.Info
        -exitValue: AtomicInteger
        +isAlive() boolean
        +destroy() boolean
        +onExit() CompletableFuture
    }
    
    Process <|-- GenericProcess
    UnixProcess ..> GenericProcess : creates
    GenericProcess --> UnixProcessHandle : uses
```

**Process Class Hierarchy**

The generic process implementation delegates to platform-specific handles for lifecycle operations.

Sources: [javalib/src/main/scala/java/lang/Process.scala:1-57](), [javalib/src/main/scala/java/lang/process/UnixProcess.scala:14-167]()

### Waiting for Process Completion

The `waitFor()` methods block until the child process exits and return the exit code. On Unix, this uses the `waitpid()` system call with retry logic for `EINTR` (interrupted system call).

**Two `waitFor` variants:**

1. **`waitFor()`** - Blocks indefinitely until process exits
2. **`waitFor(timeout, unit)`** - Blocks with timeout, returns `true` if exited, `false` if timeout

The timeout variant on Unix uses a busy-wait loop with `waitpid(WNOHANG)` because `waitpid()` does not natively support timeouts:

```scala
def waitpidAndComplete(pid, timeout, unit): Boolean = {
  val deadline = System.nanoTime() + unit.toNanos(timeout)
  
  @tailrec
  def iter(): Boolean = waitpidNoECHILD(pid) match {
    case Left(0) => // WNOHANG, not exited yet
      val remaining = deadline - System.nanoTime()
      if (remaining > 0) {
        Thread.sleep(Math.min(remaining, 100ms))
        iter()
      } else false
    case Right((pid, exitCode)) =>
      completeWith(pid)(exitCode)
      true
  }
  
  iter()
}
```

The function sleeps for up to 100ms between checks to avoid excessive CPU usage while still providing reasonable responsiveness.

**Exit Code Translation:**

On Unix, `waitpid()` returns a status word that encodes both normal exit codes and signal terminations. The `getExitCodeFromWaitStatus()` function extracts:

- Normal exit: `WEXITSTATUS(wstatus)` - the value passed to `exit()`
- Signal termination: `128 + WTERMSIG(wstatus)` - follows shell convention
- Other: `1` - catchall for unknown states

Sources: [javalib/src/main/scala/java/lang/process/UnixProcess.scala:47-94]()

### Process Destruction

Two destruction methods provide graceful and forceful termination:

| Method | Unix Signal | Windows | Exit Code |
|--------|-------------|---------|-----------|
| `destroy()` | SIGTERM (15) | TerminateProcess | 128+15 / 1 |
| `destroyForcibly()` | SIGKILL (9) | TerminateProcess | 128+9 / 1 |

On Unix, these signals cannot be caught or ignored (SIGKILL) or typically cause graceful shutdown (SIGTERM). The exit code follows the "excess 128" convention where signal termination returns `128 + signal_number`.

**Process Destruction Timing Considerations:**

Tests ensure the signal is delivered after the child has called `exec()` but before it exits naturally. The `processForDestruction()` helper uses `ping -c 2 -i 10` which:
1. Sends one packet immediately (produces output, indicating exec completed)
2. Waits 10 seconds before the second packet
3. Provides a wide window for signal delivery

Sources: [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/ProcessTest.scala:376-441]()

---

## ProcessHandle and Process Metadata

### ProcessHandle API (JDK 9+)

The `ProcessHandle` interface provides a handle to a process that can outlive the original `Process` object. It supports:

- Querying process state (`isAlive()`, `pid()`)
- Accessing process information (`info()`)
- Asynchronous completion notification (`onExit()`)
- Destroying the process (`destroy()`, `destroyForcibly()`)
- Querying relationships (`parent()`, `children()`, `descendants()`)

```mermaid
graph TB
    subgraph "Process Creation"
        PB["ProcessBuilder"]
        Proc["Process"]
        Handle["ProcessHandle"]
    end
    
    subgraph "ProcessHandle.Info"
        Cmd["command()"]
        Args["arguments()"]
        CmdLine["commandLine()"]
        User["user()"]
        Start["startInstant()"]
        CPU["totalCpuDuration()"]
    end
    
    subgraph "Lifecycle Operations"
        IsAlive["isAlive()"]
        OnExit["onExit()"]
        Destroy["destroy()"]
        DestroyF["destroyForcibly()"]
    end
    
    subgraph "Process Registry"
        Registry["ProcessRegistry"]
        CompletionMap["pid -> CompletableFuture"]
        Reaper["Background reaper thread"]
    end
    
    PB --> Proc
    Proc --> Handle
    Handle --> Cmd
    Handle --> Args
    Handle --> IsAlive
    Handle --> OnExit
    Handle --> Destroy
    
    OnExit --> Registry
    Registry --> CompletionMap
    Registry --> Reaper
    Reaper -.polls.-> IsAlive
    Reaper -.completes.-> CompletionMap
```

**ProcessHandle API and Registry Architecture**

Process handles can be obtained from `Process.toHandle()` or `ProcessHandle.of(pid)`. The registry manages asynchronous completion notifications.

Sources: [javalib/src/main/scala/java/lang/ProcessHandle.scala:1-60](), [javalib/src/main/scala/java/lang/process/GenericProcessInfo.scala:1-57]()

### Process Information

The `GenericProcessInfo` class captures process metadata at creation time:

- **Command**: The executable path or name (first element of command list)
- **Arguments**: Command-line arguments (remaining elements)
- **Command line**: Full command string with arguments
- **User**: The user running the parent process (`user.name` property)
- **Start instant**: Process creation timestamp
- **CPU duration**: Not implemented, returns empty Optional

This information is immutable and captured when the `ProcessBuilder` creates the `Process`, before the actual OS process is spawned. This avoids race conditions where process information might change or become unavailable if queried later.

Sources: [javalib/src/main/scala/java/lang/process/GenericProcessInfo.scala:1-57]()

### Asynchronous Completion with onExit()

The `onExit()` method returns a `CompletableFuture` that completes when the process exits. On Unix systems, this is implemented using:

1. **ProcessRegistry**: A thread-safe map of `pid -> List[CompletableFuture]`
2. **Reaper Thread**: Background thread that polls for process completion
3. **Event Notification**: macOS/BSD use `kqueue` with `EVFILT_PROC` for efficient notifications
4. **Fallback Polling**: Linux uses periodic `waitpid(WNOHANG)` checks

When `onExit()` is called:
1. A new `CompletableFuture` is created
2. The future is registered in the `ProcessRegistry` under the process PID
3. The reaper thread is notified (if using event-based polling)
4. When the process exits, the reaper completes all registered futures with the exit code

**Platform-specific completion strategies:**

- **macOS/BSD**: Uses `kqueue()` and `kevent()` with `EVFILT_PROC` filter and `NOTE_EXIT` flag
- **Linux**: Uses busy-wait with `waitpid(WNOHANG)` in a background thread
- **Windows**: Uses `WaitForSingleObject()` with timeout

Sources: [posixlib/src/main/scala/scala/scalanative/bsd/kevent.scala:1-85](), [posixlib/src/main/resources/scala-native/bsd/kevent.c:1-83]()

---

## Platform-Specific Implementation Details

### Unix Signal Handling and Exit Codes

Unix processes terminated by signals report exit codes following the "excess 128" convention:

```
exit_code = 128 + signal_number
```

Common signal exit codes:
- 137 = 128 + 9 (SIGKILL)
- 143 = 128 + 15 (SIGTERM)
- 130 = 128 + 2 (SIGINT, Ctrl-C)

The `waitpid()` status word is decoded using macros:
- `WIFEXITED(status)`: True if process exited normally
- `WEXITSTATUS(status)`: Extract exit code from normal termination
- `WIFSIGNALED(status)`: True if process was terminated by signal
- `WTERMSIG(status)`: Extract signal number that caused termination

### Error Handling and Retry Logic

Several Unix system calls require retry logic for the `EINTR` error code, which indicates the call was interrupted by a signal:

```scala
@tailrec
def retryEINTR(rc: => CInt): CInt = {
  val res = rc
  if (res == -1 && errno == EINTR) {
    if (Thread.currentThread().isInterrupted())
      throw new InterruptedException()
    retryEINTR(rc)
  } else res
}
```

This pattern is applied to:
- `waitpid()` - waiting for child process
- `dup2()` - duplicating file descriptors
- `fcntl.open()` - opening files for redirection

Additionally, `fork()` and `posix_spawn()` retry on `EAGAIN` (resource temporarily unavailable) with exponential backoff: 16ms, 32ms, 64ms, 128ms.

### Special Error Handling: ECHILD

The `waitpidNoECHILD()` function has special handling for the `ECHILD` error (no child processes):

```scala
def waitpidNoECHILD(pid, hang): Either[Int, (pid_t, Int)] = {
  val res = throwOnErrorRetryEINTR { e =>
    e != ECHILD  // Don't throw on ECHILD
  }(waitpid(pid, wstatus, options), "waitpid failed")
  
  if (res == 0) Left(0)        // WNOHANG, not exited
  else if (res == -1) Left(errno)  // ECHILD or other error
  else Right(res -> exitCode)  // Success
}
```

This accommodates race conditions where:
1. Process exits
2. Another thread reaps the process (via `waitpid()` or reaper thread)
3. This call attempts to wait on already-reaped process
4. OS returns `ECHILD` because process no longer exists in process table

The function treats `ECHILD` as a non-fatal condition, allowing the caller to determine if the exit code is already cached elsewhere.

Sources: [javalib/src/main/scala/java/lang/process/UnixProcess.scala:54-153]()

### Binary Path Resolution

When the command does not contain a `/` or start with `.`, the implementation searches the `PATH` environment variable:

```scala
def binaryPaths(environment, bin): Iterator[String] = {
  if (bin.indexOf('/') >= 0 || bin.startsWith(".")) {
    Iterator(bin)  // Absolute or relative path
  } else {
    val path = environment.get("PATH") match {
      case null => "/bin:/usr/bin:/usr/local/bin"
      case p    => p
    }
    path.split(File.pathSeparator).iterator.flatMap { absPath =>
      val f = if (absPath.isEmpty) new File(bin) 
              else new File(absPath, bin)
      if (f.canExecute()) Some(f.toString) else None
    }
  }
}
```

The implementation tries each executable path in order until one succeeds. If all fail with `ENOEXEC` (file is not executable), it falls back to `/bin/sh -c "command"` to support shell scripts without explicit shebang lines.

Sources: [javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala:389-406]()

---

## Testing and Known Issues

### Test Coverage

Process management has extensive test coverage including:

| Test Category | Test Count | Coverage |
|--------------|-----------|----------|
| Basic operations | 10+ | Command execution, I/O, exit codes |
| Redirection | 6+ | PIPE, INHERIT, FILE, DISCARD |
| Timing/waiting | 8+ | waitFor variants, timeouts, isAlive |
| Destruction | 2 | destroy(), destroyForcibly() |
| Concurrency | 1 | Concurrent pipe reading |
| JDK 9+ features | 6+ | ProcessHandle, onExit(), info() |
| Git integration | 6+ | Real-world git command execution |

Tests use helper scripts in `unit-tests/shared/src/test/resources/process/` for consistent, platform-independent test fixtures.

Sources: [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/ProcessTest.scala:1-1164](), [unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/ProcessTestOnJDK9.scala:1-185]()

### Known Issues

**Issue #4619: Fork path hangs with directory changes**

The `forkChild()` implementation has an intermittent defect where child processes hang when the working directory is changed. This affects:
- os-lib project (reproducible case)
- kyo project (Issue #4615)
- scalafmt (Issue #4481)

The root cause is under investigation (Issue #4620). The workaround is to ensure the system supports `posix_spawn_file_actions_addchdir()` so the spawn path is used instead.

**Issue #4023: Pipe draining complexity**

The `PipeIO` drain mechanism required synchronized methods to prevent data loss when processes exit. This complexity arises from the need to:
1. Keep pipe data available after child exit
2. Close OS file descriptors to prevent resource leaks
3. Handle concurrent reads during draining

The design successfully resolves these constraints but adds non-obvious synchronization requirements.

Sources: [javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala:25-42](), [javalib/src/main/scala/java/lang/process/PipeIO.scala:17-76]()

---

# Page: Development and Contribution

# Development and Contribution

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
- [.scalafmt.conf](.scalafmt.conf)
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
- [javalib/src/main/resources/scala-native/ifaddrs.c](javalib/src/main/resources/scala-native/ifaddrs.c)
- [javalib/src/main/resources/scala-native/netinet/unixIf.c](javalib/src/main/resources/scala-native/netinet/unixIf.c)
- [javalib/src/main/scala/java/util/zip/Checksum.scala](javalib/src/main/scala/java/util/zip/Checksum.scala)
- [javalib/src/main/scala/java/util/zip/DataFormatException.scala](javalib/src/main/scala/java/util/zip/DataFormatException.scala)
- [javalib/src/main/scala/java/util/zip/ZipException.scala](javalib/src/main/scala/java/util/zip/ZipException.scala)
- [nativelib/src/main/resources/scala-native/gc/immix_commix/CommonConstants.h](nativelib/src/main/resources/scala-native/gc/immix_commix/CommonConstants.h)
- [nativelib/src/main/resources/scala-native/gc/shared/MemoryInfo.h](nativelib/src/main/resources/scala-native/gc/shared/MemoryInfo.h)
- [nir/src/main/scala/scala/scalanative/nir/Versions.scala](nir/src/main/scala/scala/scalanative/nir/Versions.scala)
- [project/Build.scala](project/Build.scala)
- [project/Commands.scala](project/Commands.scala)
- [project/MultiScalaProject.scala](project/MultiScalaProject.scala)
- [project/ScalaVersions.scala](project/ScalaVersions.scala)
- [project/Settings.scala](project/Settings.scala)
- [project/build.properties](project/build.properties)
- [scalalib/overrides-2.12/scala/reflect/Manifest.scala.patch](scalalib/overrides-2.12/scala/reflect/Manifest.scala.patch)
- [scripts/changelog.scala](scripts/changelog.scala)
- [scripts/clangfmt](scripts/clangfmt)
- [scripts/scalafmt](scripts/scalafmt)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/scalalib/reflect/ClassTagTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/scalalib/reflect/ClassTagTest.scala)
- [unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala](unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala)

</details>



This page provides an overview for developers contributing to Scala Native. It covers local development setup, project structure, contribution workflow, and release processes. For detailed information on specific topics, see:

- [Testing Infrastructure](#6.1) - Test organization and execution
- [Code Style and Formatting](#6.2) - Formatting standards and tools
- [Documentation and Changelog Management](#6.3) - Documentation and release notes

## Getting Started

### Prerequisites

Contributing to Scala Native requires:

- **JDK**: Version 8 or later (version 17+ recommended). The build system detects the JDK version at runtime.
- **sbt**: Version 1.11.3 or later (defined in [project/build.properties:1]())
- **LLVM toolchain**: Version 14-20 supported (varies by platform)
- **Git**: For version control
- **Platform-specific dependencies**:
  - Linux: `libgc-dev` (Boehm GC)
  - macOS: `bdw-gc` (via Homebrew)
  - Windows: Dependencies managed via vcpkg

Sources: [project/build.properties:1](), [project/Settings.scala:42-54](), [.github/actions/linux-setup-env/action.yml:33-42]()

### Fork and Clone

1. Fork the repository at https://github.com/scala-native/scala-native
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/scala-native.git
   cd scala-native
   ```
3. Add upstream remote:
   ```bash
   git remote add upstream https://github.com/scala-native/scala-native.git
   ```

The repository uses Git hooks to enforce formatting checks. The `pre-push` hook is automatically installed on Unix systems via [project/Settings.scala:55-70]().

Sources: [project/Settings.scala:55-70]()

## Project Structure

### Build Organization

The Scala Native build is organized using a custom `MultiScalaProject` abstraction that creates separate sbt projects for each Scala binary version (2.12, 2.13, 3, 3-next).

**Diagram: Project Categories and Key Modules**

```mermaid
graph TB
    subgraph "Compiler Plugins"
        nscPlugin["nscPlugin<br/>Scala 2 & 3 compiler plugin"]
        junitPlugin["junitPlugin<br/>JUnit test integration"]
    end
    
    subgraph "Core Toolchain"
        nir["nir / nirJVM<br/>NIR type system"]
        util["util / utilJVM<br/>Utilities"]
        tools["tools / toolsJVM<br/>Linker, optimizer, codegen"]
    end
    
    subgraph "Runtime Libraries"
        nativelib["nativelib<br/>GC, arrays, intrinsics"]
        clib["clib<br/>C standard library"]
        posixlib["posixlib<br/>POSIX bindings"]
        windowslib["windowslib<br/>Windows bindings"]
        javalib["javalib<br/>java.* APIs"]
        scalalib["scalalib / scala3lib<br/>Scala stdlib"]
    end
    
    subgraph "Testing Infrastructure"
        testInterface["testInterface<br/>Test framework"]
        testRunner["testRunner<br/>Test execution"]
        tests["tests / testsExt<br/>Test suites"]
    end
    
    subgraph "Build & Publishing"
        sbtScalaNative["sbtScalaNative<br/>sbt plugin"]
    end
    
    nscPlugin --> nir
    tools --> nir
    tools --> util
    nativelib --> javalib
    posixlib --> nativelib
    windowslib --> nativelib
    javalib --> posixlib
    javalib --> windowslib
    scalalib --> javalib
    testInterface --> javalib
    tests --> testInterface
```

Sources: [project/Build.scala:31-61](), [project/MultiScalaProject.scala:11-137]()

### Multi-Scala Version Support

The build supports multiple Scala versions through the `MultiScalaProject` abstraction defined in [project/MultiScalaProject.scala](). Each logical project becomes 3-4 physical sbt projects:

- `projectName2_12` - Scala 2.12 version
- `projectName2_13` - Scala 2.13 version  
- `projectName3` - Scala 3 stable version
- `projectName3_next` - Scala 3 nightly (optional)

Supported versions are defined in [project/ScalaVersions.scala:19-82]():
- **Scala 2.12**: versions 2.12.14 through 2.12.21
- **Scala 2.13**: versions 2.13.8 through 2.13.18
- **Scala 3**: versions 3.1.2 through 3.7.4

Sources: [project/ScalaVersions.scala:19-82](), [project/MultiScalaProject.scala:11-137]()

## Local Development

### Building the Project

Use sbt to build Scala Native:

```bash
# Compile all sources for current Scala version
sbt compile

# Compile for specific Scala version
sbt ++2.13.18 compile

# Publish artifacts to local Ivy repository
sbt publishLocal
```

The build system defines custom commands in [project/Commands.scala]() for common development tasks.

**Diagram: Custom sbt Commands**

```mermaid
graph LR
    subgraph "Test Commands"
        testAll["test-all<br/>Full test suite"]
        testTools["test-tools<br/>Compiler & toolchain"]
        testRuntime["test-runtime<br/>Runtime tests"]
        testGC["test-gc<br/>All GC implementations"]
        testScripted["test-scripted<br/>sbt plugin tests"]
    end
    
    subgraph "Development Commands"
        publishLocalDev["publish-local-dev<br/>Publish for development"]
        publishRelease["publish-release-for-version<br/>Release artifacts"]
    end
    
    testAll --> testTools
    testAll --> testRuntime
    testAll --> testScripted
```

Sources: [project/Commands.scala:12-229]()

### Testing Locally

Run tests using the custom commands:

```bash
# Run all tests for Scala 3
sbt "test-all 3"

# Run toolchain tests only
sbt "test-tools 2.13"

# Run runtime tests with specific configuration
sbt "test-runtime 3"

# Test all GC implementations
sbt "test-gc 3"
```

The `test-gc` command compiles and runs the `sandbox` project with all GC implementations (none, immix, commix, boehm) to verify basic functionality.

For detailed testing information, see [Testing Infrastructure](#6.1).

Sources: [project/Commands.scala:23-92]()

### Code Formatting

Code formatting is enforced using:
- **ScalaFmt** for Scala code (configured in [.scalafmt.conf:1-92]())
- **ClangFormat** for C/C++ code (version 10+)

Format code using the provided scripts:

```bash
# Format all code
./scripts/scalafmt
./scripts/clangfmt

# Check formatting without modifying files
./scripts/scalafmt --test
./scripts/clangfmt --test
```

For complete formatting guidelines, see [Code Style and Formatting](#6.2).

Sources: [.scalafmt.conf:1-92](), [scripts/scalafmt:1-28](), [scripts/clangfmt:1-101]()

## Contribution Workflow

### Making Changes

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/my-contribution
   ```

2. **Make your changes** following the project structure and coding standards

3. **Format your code**:
   ```bash
   ./scripts/check-lint.sh
   ```

4. **Run tests locally**:
   ```bash
   sbt "test-all 3"
   ```

5. **Commit your changes** with descriptive commit messages

### Submitting a Pull Request

1. **Push to your fork**:
   ```bash
   git push origin feature/my-contribution
   ```

2. **Create a pull request** on GitHub with:
   - Clear description of changes
   - References to related issues
   - Test results

3. **CI Checks**: The following checks run automatically:
   - CLA verification ([.github/workflows/check-cla.yml]())
   - Code formatting ([.github/workflows/check-lint.yml]())
   - Documentation build ([.github/workflows/build-docs.yml]())
   - Test suite on Linux, macOS, Windows ([.github/workflows/run-tests-*.yml]())

4. **Address feedback** from code reviewers

### Contributor License Agreement

All contributors must sign the Scala CLA before contributions can be accepted. The CLA check runs automatically on pull requests.

Sources: [.github/workflows/check-cla.yml:1-9](), [.github/workflows/check-lint.yml:1-12](), [.github/workflows/build-docs.yml:1-19]()

## Release Process

### Version Management

Scala Native uses semantic versioning with two internal version numbers for the NIR format (defined in [nir/src/main/scala/scala/scalanative/nir/Versions.scala:24-26]()):

- **compat**: Breaking format changes (current: 6)
- **revision**: All format changes (current: 11)

The public release version follows the pattern `0.5.x` and is automatically extracted from Git tags for documentation builds via [docs/conf.py:32-71]().

**Diagram: Version Calculation**

```mermaid
graph LR
    GitTag["Git Tag<br/>last-published"] --> |"Extract commit"| CommitSHA["Commit SHA"]
    CommitSHA --> |"Get date"| CommitDate["Commit Date<br/>yyyyMMdd"]
    CommitDate --> |"Compute"| SnapshotVersion["Snapshot Version<br/>0.5.10-date-sha-SNAPSHOT"]
    
    ReleaseTag["Release Tag<br/>v0.5.x"] --> |"Trigger"| PublishWorkflow["publish.yml"]
```

Sources: [nir/src/main/scala/scala/scalanative/nir/Versions.scala:1-59](), [docs/conf.py:32-71]()

### Publishing Process

The publishing workflow in [.github/workflows/publish.yml]() is triggered by:
- **Release tags**: Tags matching `v0.5.*` trigger stable releases
- **Scheduled builds**: Daily at midnight UTC for snapshot releases
- **Manual dispatch**: On-demand releases

**Diagram: Publish Workflow Stages**

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>Tag, Schedule, Dispatch"] --> CheckChanges["load_tag job<br/>Check for changes"]
    CheckChanges --> |"Changes detected"| CheckCompiles["check-compiles job<br/>Compile all modules"]
    CheckChanges --> |"No changes"| Skip["Skip publication"]
    
    CheckCompiles --> Publish["publish job<br/>Per Scala version"]
    
    subgraph "Publish Matrix"
        Publish --> Scala212["Scala 2.12<br/>JDK 8"]
        Publish --> Scala213["Scala 2.13<br/>JDK 8"]
        Publish --> Scala3["Scala 3<br/>JDK 17"]
    end
    
    Scala212 --> SaveTag["save_tag job<br/>Update last-published"]
    Scala213 --> SaveTag
    Scala3 --> SaveTag
    
    SaveTag --> BuildDocs["build_docs job<br/>Trigger RTD"]
    SaveTag --> Dispatch["dispatch job<br/>Notify dependent projects"]
```

The `publish-release-for-version` command in [project/Commands.scala:190-229]() handles publishing for a specific Scala binary version. It:
1. Publishes the base Scala version using `publishSigned`
2. Cross-publishes compiler plugins for all supported minor versions
3. Uploads artifacts to Sonatype (for non-snapshot releases)

Sources: [.github/workflows/publish.yml:1-152](), [project/Commands.scala:190-229]()

### Changelog Generation

Release notes are generated using [scripts/changelog.scala:1-165](), which:
1. Queries Git for commits between two tags
2. Searches GitHub for merged PRs using the GitHub API
3. Generates contributor statistics
4. Outputs formatted markdown to `docs/changelog/0.5.x/VERSION.md`

The changelog script is executed manually before a release:

```bash
# Generate changelog from v0.5.8 to v0.5.9
scala-cli run scripts/changelog.scala -- v0.5.8 v0.5.9
```

For detailed documentation practices, see [Documentation and Changelog Management](#6.3).

Sources: [scripts/changelog.scala:1-165](), [docs/changelog/0.5.x/0.5.9.md:1-111]()

## Development Best Practices

### Testing Strategy

- **Run relevant tests locally** before pushing using `test-tools`, `test-runtime`, or `test-all`
- **Test across Scala versions** if changes affect the compiler plugin or standard library
- **Verify formatting** using `./scripts/check-lint.sh` before committing
- **Add regression tests** for bug fixes in the appropriate test suite

### Code Organization

- **Follow the MultiScalaProject pattern** when adding new modules
- **Separate platform-specific code** into `native/` and `jvm/` subdirectories
- **Use version-specific sources** in `scala-2.12/`, `scala-2.13/`, `scala-3/` when necessary
- **Document NIR changes** carefully as they may affect binary compatibility

### Pull Request Guidelines

- **Keep changes focused**: Address one feature or bug per PR
- **Provide context**: Reference related issues and explain the approach
- **Update documentation**: Include doc updates for API changes
- **Be responsive**: Address review feedback promptly

### Binary Compatibility

When making changes to published artifacts:
- Check MiMa compatibility using `sbt "test-mima 3"`
- NIR format changes require bumping `compat` (breaking) or `revision` (non-breaking)
- Runtime changes may require coordinated releases with dependent projects

Sources: [project/Settings.scala:237-254](), [project/Commands.scala:94-102]()

## Development Best Practices

When contributing to Scala Native, consider these best practices:

1. **Test thoroughly**: Add tests for new functionality and ensure existing tests pass
2. **Document your changes**: Update documentation for API changes and new features
3. **Follow the coding style**: Maintain consistency with the existing codebase
4. **Keep pull requests focused**: Address a single concern or feature per PR
5. **Be responsive**: Engage with reviewers and address feedback promptly

By following these guidelines, you'll help maintain the quality and stability of the Scala Native project while making the review process smoother for everyone involved.

---

# Page: Testing Infrastructure

# Testing Infrastructure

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
- [javalib/src/main/scala/java/io/FileDescriptor.scala](javalib/src/main/scala/java/io/FileDescriptor.scala)
- [javalib/src/main/scala/java/io/FileInputStream.scala](javalib/src/main/scala/java/io/FileInputStream.scala)
- [javalib/src/main/scala/java/io/FileOutputStream.scala](javalib/src/main/scala/java/io/FileOutputStream.scala)
- [javalib/src/main/scala/java/io/FileReader.scala](javalib/src/main/scala/java/io/FileReader.scala)
- [javalib/src/main/scala/java/io/RandomAccessFile.scala](javalib/src/main/scala/java/io/RandomAccessFile.scala)
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala](javalib/src/main/scala/java/lang/impl/PosixThread.scala)
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala](javalib/src/main/scala/java/lang/impl/WindowsThread.scala)
- [javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala](javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala)
- [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala)
- [javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala](javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala)
- [javalib/src/main/scala/java/nio/file/WindowsException.scala](javalib/src/main/scala/java/nio/file/WindowsException.scala)
- [javalib/src/main/scala/java/util/WindowsHelperMethods.scala](javalib/src/main/scala/java/util/WindowsHelperMethods.scala)
- [javalib/src/main/scala/java/util/zip/Checksum.scala](javalib/src/main/scala/java/util/zip/Checksum.scala)
- [javalib/src/main/scala/java/util/zip/DataFormatException.scala](javalib/src/main/scala/java/util/zip/DataFormatException.scala)
- [javalib/src/main/scala/java/util/zip/ZipException.scala](javalib/src/main/scala/java/util/zip/ZipException.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala)
- [posixlib/src/main/resources/scala-native/poll.c](posixlib/src/main/resources/scala-native/poll.c)
- [posixlib/src/main/scala/scala/scalanative/posix/poll.scala](posixlib/src/main/scala/scala/scalanative/posix/poll.scala)
- [project/Build.scala](project/Build.scala)
- [project/Commands.scala](project/Commands.scala)
- [project/MultiScalaProject.scala](project/MultiScalaProject.scala)
- [project/ScalaVersions.scala](project/ScalaVersions.scala)
- [project/Settings.scala](project/Settings.scala)
- [project/build.properties](project/build.properties)
- [tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala](tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala)
- [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala](unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala)
- [unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala](unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala)

</details>



## Purpose and Scope

This page documents the comprehensive testing infrastructure in Scala Native, including test project organization, custom test commands, CI/CD matrix testing strategy, and specialized test suites. The testing infrastructure ensures quality across multiple Scala versions, platforms, configurations, and runtime features.

For information about the build system that orchestrates test execution, see [Build System](#2). For details about CI/CD workflows, see [CI/CD and Testing Matrix](#2.3).

---

## Test Project Organization

Scala Native organizes tests into multiple projects, each serving a specific purpose and testing different aspects of the system.

```mermaid
graph TB
    subgraph "Unit Tests"
        tests["tests<br/>(Native Platform)"]
        testsJVM["testsJVM<br/>(JVM Platform)"]
        testsExt["testsExt<br/>(Extended Native)"]
        testsExtJVM["testsExtJVM<br/>(Extended JVM)"]
        sandbox["sandbox<br/>(Manual Testing)"]
    end
    
    subgraph "Test Infrastructure"
        testInterface["testInterface<br/>(Test Framework API)"]
        testInterfaceSbtDefs["testInterfaceSbtDefs<br/>(SBT Definitions)"]
        testRunner["testRunner<br/>(JVM Test Runner)"]
        testingCompiler["testingCompiler<br/>(Compiler for Tests)"]
        testingCompilerInterface["testingCompilerInterface<br/>(Java API)"]
    end
    
    subgraph "JUnit Support"
        junitPlugin["junitPlugin<br/>(Compiler Plugin)"]
        junitRuntime["junitRuntime<br/>(Runtime Support)"]
        junitTestOutputsNative["junitTestOutputsNative"]
        junitTestOutputsJVM["junitTestOutputsJVM"]
        junitAsyncNative["junitAsyncNative"]
        junitAsyncJVM["junitAsyncJVM"]
    end
    
    subgraph "Scala Compiler Tests"
        scalaPartest["scalaPartest<br/>(Framework)"]
        scalaPartestRuntime["scalaPartestRuntime"]
        scalaPartestTests["scalaPartestTests<br/>(Test Execution)"]
        scalaPartestJunitTests["scalaPartestJunitTests<br/>(JUnit Integration)"]
    end
    
    subgraph "Benchmarks & Validation"
        toolsBenchmarks["toolsBenchmarks<br/>(JMH Benchmarks)"]
        MinimalSymbolsTest["MinimalRequiredSymbolsTest<br/>(Size Validation)"]
    end
    
    tests --> testInterface
    tests --> junitRuntime
    testsJVM --> junitAsyncJVM
    testsExt --> tests
    testsExt --> junitRuntime
    testsExtJVM --> junitAsyncJVM
    
    junitTestOutputsNative --> junitRuntime
    junitTestOutputsNative --> junitAsyncNative
    junitTestOutputsJVM --> junitAsyncJVM
    
    scalaPartestTests --> scalaPartest
    scalaPartestJunitTests --> scalaPartestRuntime
    
    testRunner --> testInterface
    testInterface --> testInterfaceSbtDefs
```

**Test Project Purposes:**

| Project | Purpose | Platform |
|---------|---------|----------|
| `tests` / `testsJVM` | Core unit tests for standard library and runtime | Native / JVM |
| `testsExt` / `testsExtJVM` | Extended tests for advanced scenarios | Native / JVM |
| `sandbox` | Manual testing and quick experiments | Native |
| `junitTestOutputsNative` / `junitTestOutputsJVM` | JUnit framework integration tests | Native / JVM |
| `scalaPartestTests` | Scala compiler conformance tests | Native |
| `toolsBenchmarks` | Performance benchmarks for toolchain | JVM |

**Sources:** [project/Build.scala:31-61]()

---

## Test Source Organization

Tests are organized with shared sources between Native and JVM platforms, with platform-specific denylists.

```mermaid
graph LR
    subgraph "unit-tests Directory"
        shared["shared/src/test"]
        native["native/.{version}"]
        jvm["jvm/.{version}"]
        
        shared --> scala["scala/"]
        shared --> scala212[("scala-2.12+/")]
        shared --> scala213[("scala-2.13+/")]
        shared --> scala32[("scala-3.2/")]
        
        shared --> resources["resources/"]
        resources --> denylist["DenylistedTests.txt"]
    end
    
    scala --> native
    scala212 --> native
    scala213 --> native
    scala32 --> native
    
    scala --> jvm
    scala212 --> jvm
    scala213 --> jvm
    scala32 --> jvm
    
    denylist -.excludes.-> jvm
```

**Shared Test Sources:**
- `shared/src/test/scala/` - Tests shared between Native and JVM
- `shared/src/test/scala-2.12+/` - Tests for Scala 2.12 and above
- `shared/src/test/scala-2.13+/` - Tests for Scala 2.13 and above (including Scala 3)
- `shared/src/test/scala-3.2/` - Tests specific to Scala 3.2+

**JDK Version-Specific Tests:**
- `shared/src/test/require-scala{version}/` - Scala version specific tests
- `shared/src/test/require-jdk{version}/` - JDK version specific tests
- `shared/src/test/require-scala{version}-jdk{version}/` - Combined requirements

**Denylist Mechanism:**
- JVM platform uses `DenylistedTests.txt` to exclude tests that cannot run on the JVM
- Native platform includes all tests
- Denylist coherency is validated to ensure no orphaned entries

**Sources:** [project/Settings.scala:456-560]()

---

## Custom Test Commands

Scala Native provides high-level commands that orchestrate complex test sequences across multiple configurations.

```mermaid
graph TB
    testAll["test-all"]
    testTools["test-tools {version}"]
    testRuntime["test-runtime {version}"]
    testGC["test-gc {version}"]
    testScripted["test-scripted {version}"]
    testMima["test-mima {version}"]
    
    testAll --> testTools
    testAll --> testMima
    testAll --> testRuntime
    testAll --> testScripted
    
    testTools --> nscPluginTest["nscPlugin/test"]
    testTools --> nirJVMTest["nirJVM/test"]
    testTools --> toolsJVMTest["toolsJVM/test"]
    testTools --> testRunnerTest["testRunner/test"]
    testTools --> testInterfaceTest["testInterface/test"]
    testTools --> nirTest["nir/test"]
    testTools --> toolsTest["tools/test"]
    testTools --> testMima
    
    testRuntime --> sandboxRun["sandbox/run"]
    testRuntime --> testsJVMTest["testsJVM/test"]
    testRuntime --> testsTest["tests/test"]
    testRuntime --> testsExtJVMTest["testsExtJVM/test"]
    testRuntime --> testsExtTest["testsExt/test"]
    testRuntime --> junitTestOutputsJVMTest["junitTestOutputsJVM/test"]
    testRuntime --> junitTestOutputsNativeTest["junitTestOutputsNative/test"]
    testRuntime --> scalaPartestJunitTestsTest["scalaPartestJunitTests/test"]
    
    testGC --> gc_none["sandbox/run<br/>GC=none"]
    testGC --> gc_immix["sandbox/run<br/>GC=immix"]
    testGC --> gc_commix["sandbox/run<br/>GC=commix"]
    testGC --> gc_boehm["sandbox/run<br/>GC=boehm"]
    testGC --> gc_testInterface["testInterface/test<br/>all GCs"]
    testGC --> gc_junitOutputs["junitTestOutputsNative/test<br/>all GCs"]
    
    testScripted --> scriptedTests["sbtScalaNative/scripted<br/>scala3/* run/*"]
    
    testMima --> mimaReports["mimaReportBinaryIssues<br/>all published projects"]
```

**Command Descriptions:**

| Command | Purpose | Dependencies |
|---------|---------|--------------|
| `test-all` | Master test suite executing all test phases in sequence | test-tools → test-mima → test-runtime → test-scripted |
| `test-tools {version}` | Tests toolchain components (compiler plugin, NIR, tools) | Compiles and tests all core tooling |
| `test-runtime {version}` | Tests runtime libraries and standard library implementations | Runs sandbox, unit tests, JUnit tests, partest |
| `test-gc {version}` | Tests compilation and basic execution with all GC implementations | Runs sandbox and test infrastructure with each GC |
| `test-scripted {version}` | Tests sbt-scala-native plugin using scripted test framework | Publishes artifacts locally first |
| `test-mima {version}` | Validates binary compatibility using MiMa | Checks all published projects |

**Sources:** [project/Commands.scala:12-131]()

---

## CI/CD Test Matrix

The continuous integration system runs tests across a comprehensive matrix of configurations to ensure quality on all supported platforms and settings.

```mermaid
graph TB
    subgraph "Dimension 1: Scala Versions"
        scala212["Scala 2.12<br/>(2.12.14-21)"]
        scala213["Scala 2.13<br/>(2.13.8-18)"]
        scala3["Scala 3<br/>(3.1.2-3.7.4)"]
        scala3next["Scala 3-next<br/>(Nightly)"]
    end
    
    subgraph "Dimension 2: Platforms"
        linux["Linux<br/>(ubuntu-22.04)"]
        macos["macOS<br/>(macos-15)"]
        windows["Windows<br/>(windows-2022)"]
    end
    
    subgraph "Dimension 3: Architectures"
        x86_64["x86_64"]
        arm64["ARM64"]
        x86["x86 (32-bit)"]
    end
    
    subgraph "Dimension 4: Build Modes"
        debug["debug"]
        releaseFast["release-fast"]
        releaseSize["release-size"]
        releaseFull["release-full"]
    end
    
    subgraph "Dimension 5: GC Implementations"
        none["none"]
        immix["immix"]
        commix["commix"]
        boehm["boehm"]
    end
    
    subgraph "Dimension 6: LTO Settings"
        lto_none["none"]
        lto_thin["thin"]
        lto_full["full"]
    end
    
    subgraph "Dimension 7: LLVM Versions"
        llvm14["LLVM 14"]
        llvm15["LLVM 15"]
        llvm16["LLVM 16"]
        llvm17["LLVM 17"]
        llvm18["LLVM 18"]
        llvm19["LLVM 19"]
        llvm20["LLVM 20"]
    end
    
    subgraph "Dimension 8: JDK Versions"
        jdk8["JDK 8"]
        jdk17["JDK 17"]
        jdk25["JDK 25"]
    end
```

**Matrix Testing Strategy:**

The CI system uses different matrix strategies for different test phases:

**1. Basic Runtime Testing:**
- **Platforms:** Linux, macOS, Windows
- **Scala Versions:** 2.12, 2.13, 3, 3-next
- **Build Mode:** debug
- **GC:** immix (default)
- **LTO:** none
- **Purpose:** Fast feedback on PRs, tests core functionality

**2. Extended Runtime Testing:**
- **Platforms:** Linux, macOS, Windows
- **Scala Versions:** 2.13, 3
- **Build Modes:** debug, release-fast, release-size
- **GC:** boehm, immix, commix
- **LTO:** none, thin
- **Exclusions:** 
  - Basic configurations already covered in runtime tests
  - Slow combinations (release-fast + LTO none)
- **Purpose:** Comprehensive configuration coverage
- **Total Combinations:** ~36-48 per platform

**3. LLVM Version Testing:**
- **Platforms:** Linux, macOS, Windows
- **Scala Version:** 3 (latest stable)
- **LLVM Versions:**
  - Linux: 14, 15, 16, 17, 18, 19
  - macOS: 14, 15, 16, 17, 18, 19, 20, latest
  - Windows: 19.1.7, 20.1.4
- **Purpose:** Ensure compatibility with LLVM ecosystem

**4. Multi-Architecture Testing:**
- **Platform:** Linux (ubuntu-22.04)
- **Architectures:** linux-arm64, linux-x86 (32-bit)
- **Scala Version:** 2.13
- **Purpose:** Cross-compilation validation
- **Special Setup:** Docker containers with cross-compilation toolchains

**5. JDK Compliance Testing:**
- **Platforms:** Linux, macOS, Windows
- **Scala Version:** 3
- **JDK Version:** 25 (latest)
- **Purpose:** Forward compatibility with new Java features

**Sources:** [.github/workflows/run-tests-linux.yml:1-274](), [.github/workflows/run-tests-windows.yml:1-177](), [.github/workflows/run-tests-macos.yml:1-178](), [.github/workflows/run-jdk-compliance-tests.yml:1-76](), [.github/workflows/run-tests-linux-multiarch.yml:1-119]()

---

## CI Workflow Structure

The CI system is organized into distinct workflows that run tests under different conditions.

```mermaid
graph TB
    subgraph "PR Triggers"
        pr["Pull Request"]
        manual["workflow_dispatch"]
    end
    
    subgraph "Scheduled Triggers"
        nightly["Daily 2AM UTC"]
    end
    
    subgraph "Core Workflows"
        testsTools["tests-tools<br/>Compile & test toolchain"]
        testRuntime["test-runtime<br/>Basic configuration"]
        testRuntimeExt["test-runtime-ext<br/>Extended matrix"]
        testScripted["test-scripted<br/>sbt plugin"]
        testScalaCrossBuild["test-scala-cross-build<br/>All Scala versions"]
    end
    
    subgraph "Extended Workflows"
        testLLVMVersions["test-llvm-versions<br/>LLVM 14-20"]
        testScalaPartests["test-scala-partests<br/>Compiler conformance"]
        testRuntimeNoOpt["test-runtime-no-opt<br/>Unoptimized builds"]
        testMultiarch["test-multiarch<br/>ARM64, x86"]
        testJDKCompliance["test-jdk-compliance<br/>Latest JDK"]
    end
    
    pr --> testsTools
    pr --> testRuntime
    pr --> testScripted
    pr --> testScalaCrossBuild
    
    testsTools --> testRuntime
    testRuntime --> testRuntimeExt
    
    nightly --> testsTools
    nightly --> testRuntime
    nightly --> testRuntimeExt
    nightly --> testLLVMVersions
    nightly --> testScalaPartests
    nightly --> testRuntimeNoOpt
    nightly --> testMultiarch
    nightly --> testJDKCompliance
    
    manual --> testsTools
    manual --> testRuntime
```

**Workflow Execution Rules:**

**Pull Request Testing:**
- `tests-tools`: Always runs, blocks further tests if it fails
- `test-runtime`: Always runs (depends on tests-tools)
- `test-scripted`: Always runs
- `test-scala-cross-build`: Always runs
- Extended tests: Only with `[test-extended]` in PR body
- Partest: Only with `[test-partest]` in PR body

**Nightly/Scheduled Testing:**
- All workflows run automatically
- Provides comprehensive coverage
- Catches platform-specific regressions

**Test Ordering:**
1. **tests-tools** runs first - if toolchain is broken, no point testing runtime
2. **test-runtime** runs next - basic functionality validation
3. **test-runtime-ext** runs after basic tests pass - exhaustive configuration testing
4. Specialized tests (LLVM versions, partests, etc.) run in parallel with extended tests

**Sources:** [.github/workflows/run-tests-linux.yml:17-227](), [.github/workflows/run-tests-windows.yml:14-177]()

---

## Specialized Test Suites

### MinimalRequiredSymbolsTest

Validates that the runtime size stays within acceptable bounds by tracking the number of symbols included in minimal applications.

```mermaid
graph TB
    minimalApp["Minimal Application:<br/>object Test { def main(...) = () }"]
    
    minimalApp --> link["Linker:<br/>Reachability Analysis"]
    
    link --> countTypes["Count Types<br/>(Global.Top symbols)"]
    link --> countMembers["Count Members<br/>(Global.Member symbols)"]
    
    countTypes --> validate["Validate Against Limits"]
    countMembers --> validate
    
    validate --> scala212Limits["Scala 2.12:<br/>types=707, members=4291"]
    validate --> scala213Limits["Scala 2.13:<br/>types=609, members=3140"]
    validate --> scala3Limits["Scala 3:<br/>types=635, members=3134"]
    
    validate --> fail["Fail if exceeded"]
    validate --> pass["Pass if within limits"]
```

**Test Configurations:**

| Configuration | Types (2.12 / 2.13 / 3) | Members (2.12 / 2.13 / 3) |
|---------------|--------------------------|----------------------------|
| Default | 707 / 609 / 635 | 4291 / 3140 / 3134 |
| Debug Metadata | Same as default | Same as default |
| Debug Metadata (macOS) | 989 / 959 / 997 | 6954 / 6255 / 6214 |
| Debug Metadata (Linux) | 1052 / 1061 / 1103 | 7399 / 7147 / 7076 |
| Multithreading | 1007 / 1052 / 1084 | 6890 / 6816 / 6732 |

**Purpose:**
- Prevents runtime bloat
- Tracks symbol count as a proxy for binary size
- Ensures linker dead code elimination works effectively
- Different limits for different configurations (debug metadata adds many symbols)

**Note:** Currently marked as `@Ignore` - to be replaced with proper tracking/golden tests

**Sources:** [tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala:1-152]()

---

### Scala Partest Integration

Partest tests validate Scala Native's conformance to the Scala language specification by running the official Scala compiler test suite.

```mermaid
graph TB
    scalaRepo["Scala Source Repository<br/>(github.com/scala/scala)"]
    
    scalaRepo --> fetch["fetchScalaSource<br/>Clone & checkout tag"]
    
    fetch --> testFiles["Test Files<br/>(neg/, pos/, run/)"]
    
    testFiles --> denylist["DenylistedTests.txt<br/>(Platform-specific exclusions)"]
    
    denylist --> checkCoherency["Check Denylist Coherency<br/>(Validate all entries exist)"]
    
    checkCoherency --> selectTests["Select Tests<br/>(All or subset)"]
    
    selectTests --> framework["Partest Framework<br/>(scala.tools.partest.scalanative)"]
    
    framework --> neg["neg tests<br/>(Should not compile)"]
    framework --> pos["pos tests<br/>(Should compile)"]
    framework --> run["run tests<br/>(Should run & produce output)"]
    
    neg --> results["Test Results"]
    pos --> results
    run --> results
```

**Test Categories:**
- **neg tests:** Code that should fail to compile
- **pos tests:** Code that should successfully compile
- **run tests:** Code that should compile and produce specific output

**Denylist Management:**
- Platform-specific tests excluded via `DenylistedTests.txt`
- Script validates denylist entries against actual test files
- Prevents orphaned denylist entries
- Only Scala 2 versions have partest support (Scala 3 uses different testing approach)

**CI Strategy:**
- PR tests: Run 1 test of each kind (neg, pos, run) to verify infrastructure
- Nightly tests: Run full partest suite (~300+ tests, takes ~5 hours)
- Only runs with `[test-partest]` in PR body

**Sources:** [.github/workflows/run-tests-linux.yml:228-273](), [project/Build.scala:855-961]()

---

### Scripted Tests

Tests for the `sbt-scala-native` plugin using sbt's scripted test framework.

```mermaid
graph TB
    scriptedDir["scripted-tests/<br/>Test scenarios"]
    
    scriptedDir --> runTests["run/*<br/>(Compilation & execution)"]
    scriptedDir --> scala3Tests["scala3/*<br/>(Scala 3 specific)"]
    
    runTests --> publishLocal["Publish artifacts locally<br/>(All dependencies)"]
    scala3Tests --> publishLocal
    
    publishLocal --> nscPlugin["nscPlugin/publishLocal"]
    publishLocal --> junitPlugin["junitPlugin/publishLocal"]
    publishLocal --> nativelib["nativelib/publishLocal"]
    publishLocal --> clib["clib/publishLocal"]
    publishLocal --> posixlib["posixlib/publishLocal"]
    publishLocal --> windowslib["windowslib/publishLocal"]
    publishLocal --> javalib["javalib/publishLocal"]
    publishLocal --> auxlib["auxlib/publishLocal"]
    publishLocal --> scalalib["scalalib/publishLocal"]
    publishLocal --> scala3lib["scala3lib/publishLocal"]
    publishLocal --> testInterface["testInterface/publishLocal"]
    publishLocal --> junitRuntime["junitRuntime/publishLocal"]
    publishLocal --> toolsJVM["toolsJVM/publishLocal"]
    
    publishLocal --> executeScripted["Execute scripted tests"]
    
    executeScripted --> tmpEnv["Isolated test environment<br/>(sbt creates tmp dir per test)"]
    tmpEnv --> buildSbt["test/build.sbt<br/>(Uses published artifacts)"]
    tmpEnv --> testScript["test/test<br/>(Scripted commands)"]
    
    testScript --> result["Test passes/fails"]
```

**Special Considerations:**
- Each test runs in isolated temporary directory
- Cannot reference external sources from test builds
- Shared test helpers are synchronized during build (e.g., `SocketHelpers.scala`)
- Scala 3 support requires sbt 1.5.0+ (uses 1.5.8)
- scriptedLaunchOpts configured to pass Scala version to tests

**Example Test Structure:**
```
scripted-tests/
  run/
    java-net-socket/
      build.sbt          - Project configuration
      test               - Scripted test commands
      src/               - Test sources
      SocketHelpers.scala - Copied from javalib during build
```

**Sources:** [project/Build.scala:314-394](), [project/Commands.scala:104-131]()

---

## Test Infrastructure Components

### Test Framework Integration

Scala Native provides its own test framework integration that works with sbt's testing infrastructure.

```mermaid
graph TB
    subgraph "Test Framework API"
        testInterfaceSbtDefs["testInterfaceSbtDefs<br/>SBT Testing Interface<br/>(org.scalatools.testing)"]
        
        testInterface["testInterface<br/>Native Test Framework<br/>(scala.scalanative.testinterface)"]
    end
    
    subgraph "Test Runners"
        testRunner["testRunner<br/>JVM Test Runner<br/>(Executes native tests from JVM)"]
        
        nativeTestRunner["Native Test Runner<br/>(In-process test execution)"]
    end
    
    subgraph "Test Execution"
        sbtTest["sbt test command"]
        
        sbtTest --> fork["fork := true<br/>(Run in separate process)"]
        
        fork --> jvmRunner["JVM Runner Process"]
        
        jvmRunner --> compileNative["Compile test binary"]
        jvmRunner --> executeNative["Execute test binary"]
        
        executeNative --> nativeTestRunner
        nativeTestRunner --> testResults["Collect results"]
        testResults --> sbtTest
    end
    
    testInterfaceSbtDefs --> testInterface
    testInterfaceSbtDefs --> testRunner
    
    testInterface --> nativeTestRunner
    testRunner --> jvmRunner
```

**Components:**

| Component | Platform | Purpose |
|-----------|----------|---------|
| `testInterfaceSbtDefs` | Any | Standard sbt testing API definitions |
| `testInterface` | Native | Native implementation of test framework |
| `testRunner` | JVM | Orchestrates native test execution from sbt |
| Test binary | Native | Compiled test code that executes tests |

**Test Execution Flow:**
1. sbt invokes `testRunner` (JVM process)
2. `testRunner` compiles test sources to native binary
3. `testRunner` executes native binary
4. Native binary uses `testInterface` to run tests
5. Results passed back to sbt via standard test interface

**Common Test Sources:**
- `test-interface-common/src/main/scala` - Shared between Native and JVM
- `test-interface-common/src/test/scala` - Shared test utilities

**Sources:** [project/Build.scala:782-813](), [project/Settings.scala:562-576]()

---

### JUnit Integration

Scala Native provides comprehensive JUnit support through a compiler plugin and runtime.

```mermaid
graph TB
    subgraph "Compilation"
        scalaSource["Scala Test Source<br/>(with @Test annotations)"]
        
        junitPlugin["junitPlugin<br/>Compiler Plugin<br/>(Transforms @Test methods)"]
        
        scalaSource --> junitPlugin
        junitPlugin --> nir["NIR with JUnit metadata"]
    end
    
    subgraph "Linking & Runtime"
        nir --> linker["Linker<br/>(Includes JUnit metadata)"]
        
        linker --> junitRuntime["junitRuntime<br/>Test execution framework"]
        
        junitRuntime --> discovery["Test Discovery<br/>(Find @Test methods)"]
        junitRuntime --> execution["Test Execution<br/>(Run tests, collect results)"]
        junitRuntime --> reporting["Result Reporting<br/>(JUnit format)"]
    end
    
    subgraph "Test Projects"
        junitTestOutputsNative["junitTestOutputsNative<br/>(Tests plugin & runtime)"]
        junitTestOutputsJVM["junitTestOutputsJVM<br/>(JVM reference impl)"]
        
        junitAsyncNative["junitAsyncNative<br/>(Async test utilities)"]
        junitAsyncJVM["junitAsyncJVM<br/>(JVM async utilities)"]
    end
    
    discovery --> execution
    execution --> reporting
    
    junitRuntime --> junitTestOutputsNative
    junitAsyncNative --> junitTestOutputsNative
    junitAsyncJVM --> junitTestOutputsJVM
```

**Components:**

**Compiler Plugin (`junitPlugin`):**
- Transforms methods annotated with `@Test`, `@Before`, `@After`, etc.
- Generates metadata for test discovery
- Handles JUnit 4 annotations
- Cross-compiles for all Scala versions (2.12, 2.13, 3)

**Runtime (`junitRuntime`):**
- Discovers test classes and methods
- Executes tests in correct order (before/after/test)
- Handles test exceptions and assertions
- Reports results in JUnit format
- Integrates with `testInterface` for sbt

**Test Output Validation:**
- `junitTestOutputsNative` / `junitTestOutputsJVM` - Tests that compare Native and JVM JUnit behavior
- Both platforms should produce identical test results
- Validates that @Test, @Before, @After, @Ignore work correctly

**Async Support:**
- `junitAsyncNative` / `junitAsyncJVM` - Utilities for testing asynchronous code
- Not published as artifacts (`Compile/publishArtifact := false`)
- Used internally by test suites

**Sources:** [project/Build.scala:153-158](), [project/Build.scala:815-854]()

---

## Test Settings and Configuration

### Test-Specific Settings

```mermaid
graph TB
    subgraph "Common Test Settings"
        testsCommonSettings["testsCommonSettings"]
        
        testsCommonSettings --> deprecation["Disable fatal -deprecation"]
        testsCommonSettings --> warnings["Disable -Werror/-Xfatal-warnings<br/>(for Native & Scala 3)"]
        testsCommonSettings --> junitArgs["JUnit Arguments<br/>(-a -s for all/short output)"]
        testsCommonSettings --> envVars["Environment Variables<br/>(USER, HOME, encoding, etc.)"]
        testsCommonSettings --> javaOpts["Java Options<br/>(-Dfile.encoding=UTF-8)"]
    end
    
    subgraph "Native Test Config"
        nativeConfig["nativeConfig settings"]
        
        nativeConfig --> linkStubs["withLinkStubs(true)<br/>(Link even if missing symbols)"]
        nativeConfig --> embedResources["withEmbedResources(true)<br/>(Include test resources)"]
        nativeConfig --> checkFeatures["withCheckFeatures(false)<br/>(Skip feature checks for tests)"]
        nativeConfig --> serviceProviders["withServiceProviders<br/>(Configure SPI)"]
    end
    
    subgraph "Extended Test Settings"
        testsExtCommonSettings["testsExtCommonSettings"]
        
        testsExtCommonSettings --> extJunitArgs["JUnit Arguments<br/>(same as common)"]
    end
    
    subgraph "Shared Sources"
        sharedTestSource["sharedTestSource<br/>(withDenylist: Boolean)"]
        
        sharedTestSource --> denylistFile["DenylistedTests.txt<br/>(JVM only)"]
        sharedTestSource --> sharedDir["shared/src/test/scala"]
        sharedTestSource --> versionDirs["scala-2.12+/<br/>scala-2.13+/<br/>scala-3.2/"]
        sharedTestSource --> checkCoherency["checkDenylistCoherency"]
    end
```

**Key Settings:**

**testsCommonSettings:**
- Disables deprecation warnings that would fail tests
- Disables fatal warnings for Native (allows platform-specific warnings)
- Configures JUnit test framework options
- Sets environment variables required by tests (USER, HOME, encodings)
- Ensures UTF-8 encoding on all platforms (Windows defaults to Cp1250)

**Native-Specific Config:**
- `linkStubs` - Allows linking even with missing symbols (useful for tests)
- `embedResources` - Includes test resources in binary
- `checkFeatures` - Skips feature availability checks (threads, etc.)
- `serviceProviders` - Configures Java SPI for tests

**Shared Test Sources:**
- Tests are shared between Native and JVM platforms
- JVM uses denylist to exclude platform-specific tests
- Native includes all tests
- Version-specific directories for Scala 2.12+, 2.13+, 3.2+
- JDK version-specific test directories (require-jdk9, require-jdk17, etc.)

**Sources:** [project/Settings.scala:355-560]()

---

## Environment-Specific Configuration

### CI Environment Variables

The CI system uses environment variables to configure test execution:

| Variable | Values | Purpose |
|----------|--------|---------|
| `SCALANATIVE_MODE` | debug, release-fast, release-size, release-full | Build optimization mode |
| `SCALANATIVE_GC` | none, immix, commix, boehm | Garbage collector selection |
| `SCALANATIVE_LTO` | none, thin, full | Link-time optimization level |
| `SCALANATIVE_OPTIMIZE` | true, false | Enable/disable optimizer (Interflow) |
| `SCALANATIVE_TEST_PREFETCH_DEBUG_INFO` | 1 | Prefetch debug info for better error messages |
| `SCALANATIVE_CI_NO_DEBUG_SYMBOLS` | true | Disable debug symbols (Windows, saves memory) |
| `SCALANATIVE_TEST_DEBUG_SIGNALS` | 1 | Enable signal debugging |
| `ENABLE_EXPERIMENTAL_COMPILER` | true | Enable Scala 3-next testing |
| `LLVM_BIN` | /path/to/llvm/bin | Override default LLVM toolchain |

### Platform-Specific Setup

**Linux:**
- Install dependencies: `libgc-dev` (Boehm GC)
- Install specific LLVM versions via `llvm.sh` script
- Actions: [.github/actions/linux-setup-env/action.yml]()

**macOS:**
- Install dependencies via Homebrew: `brew install bdw-gc`
- Install LLVM: `brew install llvm@{version}` or `brew install lld`
- Use `lld` linker to avoid issues with default macOS `ld`
- Actions: [.github/actions/macos-setup-env/action.yml]()

**Windows:**
- Configure pagefile (4-12GB) to support None GC tests
- Install LLVM via Chocolatey with retries
- Install libraries via vcpkg: `bdwgc`, `zlib`
- Set include/lib directories: `SCALANATIVE_INCLUDE_DIRS`, `SCALANATIVE_LIB_DIRS`
- Actions: [.github/actions/windows-setup-env/action.yml]()

**Sources:** [.github/workflows/run-tests-linux.yml:85-92](), [.github/workflows/run-tests-windows.yml:33-71](), [.github/workflows/run-tests-macos.yml:32-41]()

---

## Summary

The Scala Native testing infrastructure provides comprehensive coverage through:

1. **Organized Test Projects** - Separate projects for unit tests, extended tests, JUnit, partest, and benchmarks
2. **Custom Commands** - High-level commands (`test-all`, `test-runtime`, `test-gc`) orchestrating complex test sequences
3. **Extensive CI Matrix** - Testing across 8 dimensions: Scala versions, platforms, architectures, build modes, GCs, LTO, LLVM versions, and JDKs
4. **Specialized Suites** - MinimalRequiredSymbolsTest for size validation, partest for Scala conformance, scripted for plugin testing
5. **Robust Infrastructure** - Test framework integration, JUnit support, shared sources with denylists, and environment-specific configuration

This multi-dimensional testing strategy ensures Scala Native works correctly across all supported configurations and catches regressions early.

---

# Page: Code Style and Formatting

# Code Style and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.scalafmt.conf](.scalafmt.conf)
- [javalib/src/main/resources/scala-native/ifaddrs.c](javalib/src/main/resources/scala-native/ifaddrs.c)
- [javalib/src/main/resources/scala-native/netinet/unixIf.c](javalib/src/main/resources/scala-native/netinet/unixIf.c)
- [nativelib/src/main/resources/scala-native/gc/immix_commix/CommonConstants.h](nativelib/src/main/resources/scala-native/gc/immix_commix/CommonConstants.h)
- [nativelib/src/main/resources/scala-native/gc/shared/MemoryInfo.h](nativelib/src/main/resources/scala-native/gc/shared/MemoryInfo.h)
- [scalalib/overrides-2.12/scala/reflect/Manifest.scala.patch](scalalib/overrides-2.12/scala/reflect/Manifest.scala.patch)
- [scripts/clangfmt](scripts/clangfmt)
- [scripts/scalafmt](scripts/scalafmt)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/scalalib/reflect/ClassTagTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/scalalib/reflect/ClassTagTest.scala)

</details>



This document describes the code formatting standards and tools used in the Scala Native codebase. It covers both Scala and C/C++ formatting configurations, the automation scripts that enforce these standards, and how to apply formatting in development workflows.

For information about testing infrastructure and quality assurance, see [Testing Infrastructure](#6.1). For documentation building and changelog generation, see [Documentation and Changelog Management](#6.3).

---

## Overview

The Scala Native project maintains consistent code style through automated formatting tools:

- **scalafmt** (version 3.10.3) for Scala code
- **clang-format** (version 10+) for C/C++ code

Both tools are configured to automatically reformat code to meet project standards, with enforcement in CI/CD pipelines to ensure all merged code is properly formatted.

**Formatting Philosophy**

```mermaid
graph TB
    subgraph "Formatting Tools"
        ScalaFmt["scalafmt 3.10.3"]
        ClangFmt["clang-format >= 10"]
    end
    
    subgraph "Configuration Files"
        ScalaFmtConf[".scalafmt.conf<br/>version, binPack, indent,<br/>newlines, rewrite rules"]
        ClangFmtConf[".clang-format<br/>(implicit via --style=file)"]
    end
    
    subgraph "Automation Scripts"
        ScalaFmtScript["scripts/scalafmt<br/>Coursier bootstrap,<br/>version management"]
        ClangFmtScript["scripts/clangfmt<br/>Version validation,<br/>path detection"]
    end
    
    subgraph "Source Code"
        ScalaSrc["Scala Sources<br/>*.scala"]
        CSrc["C/C++ Sources<br/>*.c, *.cpp, *.h, *.hpp"]
    end
    
    subgraph "Enforcement"
        LocalCheck["Local Development<br/>./scripts/scalafmt<br/>./scripts/clangfmt"]
        CICheck["CI Pipeline<br/>--test flag validates<br/>formatting"]
    end
    
    ScalaFmtConf --> ScalaFmtScript
    ClangFmtConf --> ClangFmtScript
    
    ScalaFmtScript --> ScalaFmt
    ClangFmtScript --> ClangFmt
    
    ScalaSrc --> ScalaFmt
    CSrc --> ClangFmt
    
    ScalaFmt --> LocalCheck
    ClangFmt --> LocalCheck
    
    LocalCheck --> CICheck
    
    style ScalaFmtConf fill:#f9f9f9
    style ClangFmtConf fill:#f9f9f9
```

Sources: [.scalafmt.conf:1-92](), [scripts/scalafmt:1-28](), [scripts/clangfmt:1-101]()

---

## Scala Formatting with scalafmt

### Configuration Structure

The `.scalafmt.conf` file defines formatting rules for all Scala code in the project. The configuration prioritizes default settings where possible, with selective overrides for project-specific needs.

**Key Configuration Sections**

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `version` | Lock scalafmt version | `3.10.3` |
| `binPack` | Import statement packing | `importSelectors = fold` |
| `indent` | Indentation rules | `ctrlSite = 4`, `infix.exemptScope = aloneEnclosed` |
| `newlines` | Line break behavior | `beforeCurlyLambdaParams = multilineWithCaseOnly` |
| `rewrite` | Code transformations | `Imports`, `SortModifiers` |
| `runner` | Runtime settings | `dialect = scala212`, `fatalWarnings = true` |
| `project` | File exclusions | Excludes `scalalib/overrides-*/**` |

Sources: [.scalafmt.conf:6-91]()

### File Override Rules

The configuration applies different dialect settings based on file patterns:

```mermaid
graph LR
    subgraph "File Patterns"
        DefaultFiles["Default Files<br/>dialect = scala212"]
        Scripts["scripts/*<br/>dialect = scala3"]
        Scala3Src["src/**/require-scala3*/**<br/>dialect = scala3"]
        Scala3Future["lang:scala-next<br/>dialect = scala3future"]
    end
    
    subgraph "scalafmt Runner"
        Runner["runner.dialect<br/>determines Scala parser"]
    end
    
    DefaultFiles --> Runner
    Scripts --> Runner
    Scala3Src --> Runner
    Scala3Future --> Runner
    
    style DefaultFiles fill:#f9f9f9
```

The `fileOverride` section uses glob patterns to apply different dialects:
- **Default**: Scala 2.12 for maximum compatibility
- **scripts/**: Scala 3 for build scripts
- **src/**/require-scala3*/**: Scala 3 for version-specific code
- **lang:scala-next**: Scala 3 future for nightly testing

Sources: [.scalafmt.conf:22-27]()

### Import Sorting and Grouping

The `rewrite.imports` configuration organizes imports into logical groups with ASCII sorting:

**Import Group Order**

1. `sbt.*` - sbt imports
2. `java.?.*`, `jdk.*` - Java standard library and JDK
3. `scala.*`, `dotty.*` - Scala standard library
4. `org.junit.*` - JUnit testing
5. `org.*`, `com.*` - Third-party libraries
6. `scala.scalanative.*`, `scalanative.*` - Scala Native code
7. `[a-z]+.*` - Other top-level packages

The configuration also:
- Folds import selectors to minimize line count
- Removes redundant import selectors
- Converts Unicode symbols to ASCII (`⇒` → `=>`, `→` → `->`, `←` → `<-`)

Sources: [.scalafmt.conf:54-81]()

### Project Exclusions

Specific paths are excluded from formatting:

- **scalalib/overrides-*/***: Override files maintain source compatibility with upstream Scala
- **nativelib/**/unsafe/Tag.scala**: File too large for formatter, uses `// format: off` directive

Sources: [.scalafmt.conf:44-51]()

### Docstring and Modifier Formatting

```scala
// Docstring style: AsteriskSpace
/**
 * Function description
 * @param x parameter description
 * @return return description
 */

// Modifier sorting: styleGuide preset
private final implicit def example
```

Sources: [.scalafmt.conf:18-20](), [.scalafmt.conf:80]()

---

## C/C++ Formatting with clang-format

### Version Requirements

The `scripts/clangfmt` script enforces a minimum clang-format version to ensure reproducible formatting across environments.

**Version Detection Flow**

```mermaid
graph TD
    Start["clangfmt script invoked"]
    CheckEnv{"CLANG_FORMAT_PATH<br/>environment variable set?"}
    UseEnv["Use $CLANG_FORMAT_PATH"]
    CheckPath["Check PATH for<br/>clang-format"]
    
    ValidateVersion["Extract version from<br/>--version output"]
    CheckMajor{"Major version >= 10?"}
    
    SetCmd["Set clang_format variable"]
    Error["Error: version mismatch<br/>Exit with instructions"]
    
    CheckMode{"--test flag provided?"}
    TestMode["opts = --dry-run<br/>err = --Werror"]
    FormatMode["opts = -i"]
    
    FindFiles["Find *.c, *.cpp, *.h, *.hpp<br/>Exclude target/ and .venv/"]
    RunFormat["Execute clang-format<br/>with opts and err flags"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| CheckPath
    
    UseEnv --> ValidateVersion
    CheckPath --> ValidateVersion
    
    ValidateVersion --> CheckMajor
    CheckMajor -->|Yes| SetCmd
    CheckMajor -->|No| Error
    
    SetCmd --> CheckMode
    CheckMode -->|Yes| TestMode
    CheckMode -->|No| FormatMode
    
    TestMode --> FindFiles
    FormatMode --> FindFiles
    
    FindFiles --> RunFormat
    
    style ValidateVersion fill:#f9f9f9
    style Error fill:#f9f9f9
```

The minimum version (`CLANG_FORMAT_VERSION=10`) aligns with the lowest LLVM version supported by Scala Native, ensuring formatting options are available across all supported toolchains.

Sources: [scripts/clangfmt:14-65]()

### File Discovery and Filtering

The script identifies C/C++ files using pattern matching and exclusions:

**File Pattern Matching**
- **Included**: Files matching `*.[ch]` or `*.[ch]pp`
- **Excluded paths**:
  - `target/scala*` - sbt build output
  - `.venv/` - Python virtual environments
  - `.scala-build/` - Scala CLI build directories

**Modified File Mode**

When `CHECK_MODIFIED_ONLY=1` environment variable is set:
```bash
git diff --name-only origin/main | grep -E '.*\.(c|h|cpp|hpp)$'
```
This mode formats only files changed from the main branch, optimizing CI checks for pull requests.

Sources: [scripts/clangfmt:89-100]()

### Test Mode vs Format Mode

The script operates in two modes:

| Mode | Flag | Options | Behavior |
|------|------|---------|----------|
| **Format** | (default) | `-i` | In-place file modification |
| **Test** | `--test` | `--dry-run --Werror` | Validation only, errors on formatting differences |

Test mode is used in CI pipelines to verify formatting without modifying files:
```bash
./scripts/clangfmt --test
```

Sources: [scripts/clangfmt:79-85]()

---

## Scalafmt Script and Bootstrapping

### Automatic Tool Installation

The `scripts/scalafmt` wrapper automates scalafmt installation and version management:

**Bootstrap Process**

```mermaid
graph TD
    Invoke["scripts/scalafmt invoked"]
    
    CheckCoursier{"Coursier CLI exists<br/>at scripts/.coursier?"}
    DownloadCoursier["Download from<br/>https://git.io/coursier-cli"]
    ChmodCoursier["chmod +x"]
    
    ExtractVersion["Extract version from<br/>.scalafmt.conf"]
    
    CheckScalafmt{"scalafmt jar exists<br/>at scripts/.scalafmt-VERSION?"}
    Bootstrap["Coursier bootstrap<br/>org.scalameta:scalafmt-cli_2.13:VERSION"]
    ChmodScalafmt["chmod +x"]
    
    CheckModified{"CHECK_MODIFIED_ONLY=1?"}
    
    ModifiedOnly["git diff --name-only main<br/>Filter *.scala files"]
    AllFiles["Format all files"]
    
    Execute["Execute scalafmt"]
    
    Invoke --> CheckCoursier
    CheckCoursier -->|No| DownloadCoursier
    CheckCoursier -->|Yes| ExtractVersion
    DownloadCoursier --> ChmodCoursier
    ChmodCoursier --> ExtractVersion
    
    ExtractVersion --> CheckScalafmt
    CheckScalafmt -->|No| Bootstrap
    CheckScalafmt -->|Yes| CheckModified
    Bootstrap --> ChmodScalafmt
    ChmodScalafmt --> CheckModified
    
    CheckModified -->|Yes| ModifiedOnly
    CheckModified -->|No| AllFiles
    
    ModifiedOnly --> Execute
    AllFiles --> Execute
    
    style Bootstrap fill:#f9f9f9
```

The version is extracted from `.scalafmt.conf` using:
```bash
VERSION=$(sed -nre "s#[[:space:]]*version[^0-9]+([0-9.]+)#\1#p" $HERE/../.scalafmt.conf)
```

Sources: [scripts/scalafmt:1-28]()

### Cached Binary Management

The script maintains cached binaries in the `scripts/` directory:
- **scripts/.coursier**: Coursier CLI tool
- **scripts/.scalafmt-3.10.3**: Version-specific scalafmt binary

When the version in `.scalafmt.conf` changes, a new binary is automatically bootstrapped. Old versions remain cached but unused.

Sources: [scripts/scalafmt:7-19]()

---

## Code Style Examples

### Scala Style Conventions

The following examples demonstrate key formatting rules applied by scalafmt:

**Indentation and Control Flow**
```scala
// Control site indentation: 4 spaces
if (condition)
    doSomething()
else
    doOther()

// Infix exemption for alone-enclosed
value
    .method1()
    .method2()
```

**Lambda Parameters**
```scala
// Multiline with case only
list.map { case x =>
  transform(x)
}

// Single-line remains compact
list.map(x => x * 2)
```

Sources: [.scalafmt.conf:29-42]()

**Modifier Ordering**

scalafmt reorders modifiers according to the Scala style guide:
```scala
// Before: implicit private final def example
// After:  private final implicit def example
```

Sources: [.scalafmt.conf:80]()

### C/C++ Style Examples

C/C++ code follows the `.clang-format` configuration (file format detection):

**Structure Definitions with Static Assertions**

```c
struct scalanative_ifaddrs {
    struct ifaddrs *ifa_next;     /* Next item in list */
    char *ifa_name;               /* Name of interface */
    unsigned int ifa_flags;       /* Flags from SIOCGIFFLAGS */
    struct sockaddr *ifa_addr;    /* Address of interface */
    struct sockaddr *ifa_netmask; /* Netmask of interface */
    void *ifa_data;
};

_Static_assert(sizeof(struct scalanative_ifaddrs) <= sizeof(struct ifaddrs),
               "unexpected size for ifaddrs");
```

Sources: [javalib/src/main/resources/scala-native/ifaddrs.c:37-58]()

**Platform-Specific Conditional Compilation**

```c
#if defined(_WIN32)
    // Windows implementation
    MEMORYSTATUSEX status;
    status.dwLength = sizeof(status);
    GlobalMemoryStatusEx(&status);
    return (size_t)status.ullAvailPhys;
#elif defined(__unix__) || defined(__unix)
    // Unix implementation
    long pages = sysconf(_SC_AVPHYS_PAGES);
    long page_size = sysconf(_SC_PAGESIZE);
    return (size_t)pages * (size_t)page_size;
#endif
```

Sources: [nativelib/src/main/resources/scala-native/gc/shared/MemoryInfo.h:114-120]()

**Macro Definitions**

```c
#define WORD_SIZE (sizeof(word_t))
#define ALLOCATION_ALIGNMENT_WORDS 2
#define ALLOCATION_ALIGNMENT (ALLOCATION_ALIGNMENT_WORDS * WORD_SIZE)
#define BLOCK_SIZE_BITS 15
#define LINE_SIZE_BITS 8
```

Sources: [nativelib/src/main/resources/scala-native/gc/immix_commix/CommonConstants.h:4-11]()

---

## CI/CD Integration and Enforcement

### Pre-merge Validation

Both formatting scripts support a `--test` mode that validates formatting without modifying files. CI pipelines use this mode to enforce formatting standards:

**Formatting Check Flow**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant CI as GitHub Actions CI
    participant ScalaFmt as scalafmt --test
    participant ClangFmt as clangfmt --test
    
    Dev->>Git: Push commit
    Git->>CI: Trigger workflow
    
    CI->>ScalaFmt: Run formatting check
    ScalaFmt-->>CI: Return status
    
    CI->>ClangFmt: Run formatting check
    ClangFmt-->>CI: Return status
    
    alt Formatting errors found
        CI->>Dev: Build fails with error message
        Dev->>Dev: Run ./scripts/scalafmt
        Dev->>Dev: Run ./scripts/clangfmt
        Dev->>Git: Push corrected commit
    else All checks pass
        CI->>Git: Approve for merge
    end
```

Sources: [scripts/scalafmt:1-28](), [scripts/clangfmt:79-100]()

### Error Messages and Resolution

When formatting issues are detected:

**scalafmt errors**
- Fatal warnings enabled via `runner.fatalWarnings = true`
- Exit code indicates formatting discrepancies
- Resolution: Run `./scripts/scalafmt` to auto-format

**clangfmt errors**
- `--Werror` flag treats formatting differences as errors
- Specific error message: "C/C++ code formatting changes detected, Run './scripts/clangfmt' to reformat."
- Resolution: Run `./scripts/clangfmt` to auto-format

Sources: [.scalafmt.conf:87](), [scripts/clangfmt:93-99]()

---

## Developer Workflow

### Local Formatting Commands

**Format all Scala code:**
```bash
./scripts/scalafmt
```

**Format all C/C++ code:**
```bash
./scripts/clangfmt
```

**Test formatting without changes:**
```bash
./scripts/scalafmt --test
./scripts/clangfmt --test
```

**Format only modified files (pull request workflow):**
```bash
CHECK_MODIFIED_ONLY=1 ./scripts/scalafmt
CHECK_MODIFIED_ONLY=1 ./scripts/clangfmt
```

Sources: [scripts/scalafmt:9-27](), [scripts/clangfmt:17-100]()

### IDE Integration

Developers can integrate scalafmt directly into their IDE:

**IntelliJ IDEA / Metals**
- Configure `.scalafmt.conf` as the formatting configuration
- Version 3.10.3 should match the project configuration
- Use "Reformat Code" action to apply scalafmt

**VS Code with Metals**
- Metals LSP automatically detects `.scalafmt.conf`
- Format on save can be enabled in settings

The script-based approach ensures consistency regardless of IDE configuration, as CI validation uses the same scripts.

Sources: [.scalafmt.conf:1-92]()

### Override Files and Special Cases

Some files maintain upstream compatibility and are excluded from formatting:

**Scala Standard Library Overrides**

Files in `scalalib/overrides-*/` preserve exact formatting from the Scala standard library to simplify diffing and merging upstream changes:

```scala
// Example: hashCode as def instead of val for Scala Native optimization
@transient @inline
override def hashCode = System.identityHashCode(this)
```

These overrides modify behavior (e.g., `@inline def` vs `val`) while maintaining source structure.

Sources: [.scalafmt.conf:47](), [scalalib/overrides-2.12/scala/reflect/Manifest.scala.patch:14-15]()

---

## Optimization Settings

### Performance Tuning

The `.scalafmt.conf` includes performance optimizations for large files:

**Optimizer Configuration**
```conf
runner {
  optimizer.maxVisitsPerToken = 20000
}
```

The default value of 10,000 causes warnings on large files like `NirGenExpr.scala`. Increasing to 20,000 eliminates these warnings while maintaining reasonable formatting time.

Sources: [.scalafmt.conf:88-90]()

### Git Integration

The `project.git = true` setting enables git-aware formatting:
- Respects `.gitignore` patterns
- Uses git to identify file boundaries
- Improves formatting consistency in multi-file refactorings

Sources: [.scalafmt.conf:45]()

---

## Summary

**Formatting Tool Chain**

| Component | Version | Purpose |
|-----------|---------|---------|
| scalafmt | 3.10.3 | Scala code formatting |
| clang-format | 10+ | C/C++ code formatting |
| Coursier | Latest | scalafmt bootstrapping |
| scripts/scalafmt | - | Version management, execution wrapper |
| scripts/clangfmt | - | Version validation, execution wrapper |

**Key Configuration Files**
- [.scalafmt.conf:1-92]() - Complete Scala formatting rules
- `.clang-format` (implicit) - C/C++ formatting rules
- [scripts/scalafmt:1-28]() - Scala formatting wrapper
- [scripts/clangfmt:1-101]() - C/C++ formatting wrapper

The formatting system ensures code consistency across the large multi-language Scala Native codebase while accommodating special cases like upstream override files and platform-specific C code.

---

# Page: Documentation and Changelog Management

# Documentation and Changelog Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [nir/src/main/scala/scala/scalanative/nir/Versions.scala](nir/src/main/scala/scala/scalanative/nir/Versions.scala)
- [scripts/changelog.scala](scripts/changelog.scala)

</details>



This page documents the infrastructure for maintaining Scala Native's documentation and automated changelog generation. It covers the Sphinx-based documentation build system, version management strategy, and the GitHub API-driven release note generation process.

For information about contributing documentation content, see the main documentation at [docs/index.rst:1-113](). For version management in the build system, see [Project Structure and Version Management](#2.1).

---

## Documentation Build System

Scala Native uses Sphinx to build its documentation from reStructuredText and Markdown sources. The build configuration dynamically injects version information from Git tags to maintain consistency between releases and snapshots.

### Build Configuration Architecture

```mermaid
graph TB
    subgraph "Source Files"
        RST["reStructuredText files<br/>docs/**/*.rst"]
        MD["Markdown files<br/>docs/**/*.md"]
        Static["Static assets<br/>docs/_static/*"]
    end
    
    subgraph "Build Configuration"
        ConfPy["conf.py<br/>Sphinx configuration"]
        GitRepo["Git Repository<br/>Tags, commits, history"]
        BuildInfo["ScalaNativeBuildInfo<br/>Generated version data"]
    end
    
    subgraph "Version Calculation"
        LastPublished["last-published tag"]
        VersionCalc["lastSnapshotVersion()<br/>Constructs snapshot string"]
        BinaryVer["binaryVersion()<br/>Computes binary version"]
    end
    
    subgraph "Sphinx Processing"
        Extensions["Extensions:<br/>myst_parser<br/>sphinx_last_updated_by_git<br/>sphinx_markdown_tables"]
        Theme["Custom Theme:<br/>sn_alabaster"]
        Builder["Sphinx Builder"]
    end
    
    subgraph "Output"
        HTML["HTML Documentation"]
        VersionInfo["Injected version strings:<br/>|release|<br/>|last_stable_release|"]
    end
    
    RST --> Builder
    MD --> Builder
    Static --> Builder
    
    ConfPy --> Builder
    GitRepo --> ConfPy
    BuildInfo --> ConfPy
    
    LastPublished --> VersionCalc
    VersionCalc --> ConfPy
    BinaryVer --> ConfPy
    
    Extensions --> Builder
    Theme --> Builder
    
    Builder --> HTML
    ConfPy --> VersionInfo
    VersionInfo --> HTML
```

**Diagram: Documentation Build Pipeline**

Sources: [docs/conf.py:1-404]()

### Sphinx Configuration Details

The Sphinx configuration is defined in [docs/conf.py:1-404]() and includes:

| Configuration Area | Settings | Purpose |
|-------------------|----------|---------|
| **Source Formats** | `.rst`, `.md`, `.txt` | Supports multiple documentation formats |
| **Extensions** | `myst_parser`, `sphinx_last_updated_by_git`, `sphinx_markdown_tables` | Enables Markdown parsing, Git-based timestamps, table support |
| **Theme** | `sn_alabaster` (custom) | Provides Scala Native branding |
| **Version Variables** | `version`, `release`, `last_stable_release` | Injected into all documentation pages |
| **Project Metadata** | `project`, `copyright`, `author` | Standard Sphinx metadata |

The configuration dynamically computes version strings at build time:

**Stable Release Version**: Hardcoded in [docs/conf.py:67]():
```python
last_stable_release = "0.5.9"
```

**Snapshot Version**: Calculated from Git tags in [docs/conf.py:32-39]():
```python
def lastSnapshotVersion():
    tagName = "last-published"
    date = tag_commit_date_utc(tagName)
    sha7 = tag_commit_sha(tagName)[:7]
    return f"{developed_version}-{date}-{sha7}-SNAPSHOT"
```

**Binary Version**: Short form used for artifact versioning [docs/conf.py:66]():
```python
version = u'0.5'
```

These values are exposed as RST substitutions via `rst_epilog` [docs/conf.py:76-78]() and can be referenced in documentation as `|last_stable_release|` and `|release|`.

Sources: [docs/conf.py:28-72](), [docs/conf.py:76-78]()

### Git Integration Functions

The documentation build system queries Git to extract version metadata:

```mermaid
graph LR
    subgraph "Git Commands"
        RevParse["git rev-parse<br/>Verify repository"]
        RevParseTag["git rev-parse tag^{commit}<br/>Get commit SHA"]
        LogFormat["git log -1 --format=%ct<br/>Get commit timestamp"]
    end
    
    subgraph "Python Helpers"
        EnsureRepo["_ensure_repo()<br/>Validates Git repo"]
        TagSHA["tag_commit_sha(tag)<br/>Returns full SHA"]
        TagDate["tag_commit_date_utc(tag)<br/>Returns yyyyMMdd"]
    end
    
    subgraph "Version Assembly"
        SnapVer["lastSnapshotVersion()<br/>Formats: version-date-sha-SNAPSHOT"]
    end
    
    RevParse --> EnsureRepo
    RevParseTag --> TagSHA
    LogFormat --> TagDate
    
    EnsureRepo --> SnapVer
    TagSHA --> SnapVer
    TagDate --> SnapVer
```

**Diagram: Git Integration for Version Extraction**

The `_git()` helper function [docs/conf.py:41-48]() executes Git commands and handles errors:
- Runs `subprocess.check_output()` with Git commands
- Strips and decodes output
- Raises `RuntimeError` with clear messages on failure

Key functions:
- `_ensure_repo()` [docs/conf.py:50-52](): Validates the current directory is a Git repository
- `tag_commit_sha(tag)` [docs/conf.py:54-57](): Returns the full SHA of the commit a tag points to
- `tag_commit_date_utc(tag)` [docs/conf.py:59-63](): Converts commit timestamp to `yyyyMMdd` format

Sources: [docs/conf.py:41-63]()

### Documentation Structure

The documentation is organized hierarchically:

```
docs/
├── index.rst                  # Main documentation index
├── conf.py                    # Sphinx configuration
├── user/                      # User-facing documentation
│   └── index.rst
├── lib/                       # Library documentation
│   ├── index.rst
│   ├── javalib.rst
│   ├── libc.rst
│   ├── posixlib.rst
│   └── communitylib.rst
├── contrib/                   # Contribution guidelines
│   └── index.rst
├── blog/                      # Blog posts and announcements
│   └── index.rst
├── changelog/                 # Version changelog
│   ├── index.rst
│   └── 0.5.x/
│       ├── index.rst
│       ├── 0.5.9.md
│       ├── 0.5.8.md
│       └── ...
├── faq.rst                    # Frequently asked questions
├── _static/                   # Static assets (images, CSS)
└── _templates/                # Custom Sphinx templates
```

The main index [docs/index.rst:1-113]() defines the top-level table of contents using the `toctree` directive [docs/index.rst:100-108]():
```rst
.. toctree::
  :maxdepth: 2

  user/index
  lib/index
  contrib/index
  blog/index
  changelog/index
  faq
```

Each section index file includes its own `toctree` for subsections. For example, the changelog index [docs/changelog/0.5.x/index.rst:1-22]() lists individual release notes.

Sources: [docs/index.rst:1-113](), [docs/lib/index.rst:1-13](), [docs/changelog/0.5.x/index.rst:1-22]()

---

## Version Management

Version information in Scala Native is managed through multiple layers to support both development snapshots and stable releases while maintaining compatibility guarantees.

### NIR Version System

The Native Intermediate Representation (NIR) has its own versioning scheme that is independent of public release versions. This ensures binary compatibility at the NIR level.

```mermaid
graph TB
    subgraph "NIR Version Components"
        Magic["magic: 0x2e4e4952<br/>('.NIR' in hex)"]
        Compat["compat: 6<br/>Breaking changes only"]
        Revision["revision: 11<br/>All format changes"]
    end
    
    subgraph "Public Versions"
        Current["current: ScalaNativeBuildInfo.version<br/>e.g., '0.5.9'"]
        BinaryVer["currentBinaryVersion<br/>e.g., '0.5'"]
    end
    
    subgraph "Compatibility Rules"
        Forward["Forward Compatible<br/>Newer compiler reads older NIR"]
        NotBackward["Not Backward Compatible<br/>Older compiler cannot read newer NIR"]
        Breaking["compat increment<br/>Requires full recompilation"]
    end
    
    Magic --> Compat
    Compat --> Revision
    Revision --> Current
    Current --> BinaryVer
    
    Compat --> Forward
    Compat --> NotBackward
    Compat --> Breaking
```

**Diagram: NIR Versioning Hierarchy**

The NIR version is defined in [nir/src/main/scala/scala/scalanative/nir/Versions.scala:4-59]():

- **`magic`** [line 6](): File format identifier `0x2e4e4952` (".NIR" in ASCII hex)
- **`compat`** [line 24](): Compatibility level, incremented for breaking changes (current: 6)
- **`revision`** [line 25](): Revision number, incremented for all changes (current: 11)

The versioning scheme supports forward compatibility within the same `compat` level [lines 8-22]():
> "NIR emitted via 1.1-compatible compiler should read without any changes in 1.2-based compiler, but not the other way around."

Sources: [nir/src/main/scala/scala/scalanative/nir/Versions.scala:4-27]()

### Binary Version Calculation

The `binaryVersion()` function [nir/src/main/scala/scala/scalanative/nir/Versions.scala:51-57]() computes the binary version string used for Maven artifact publication:

| Input Version | Binary Version | Rule |
|--------------|----------------|------|
| `0.5.0` | `0.5.0` | 0.x.0 with no suffix preserved |
| `0.5.3` | `0.5` | 0.x.y drops patch for x > 0 |
| `0.5.0-RC1` | `0.5.0-RC1` | 0.x.0 with suffix preserved |
| `1.0.0` | `1.0.0` | x.0.0 with no suffix preserved |
| `1.2.3` | `1` | x.y.z drops minor/patch for x >= 1 |

The implementation uses pattern matching on a regex [lines 32-49]():
```scala
private object FullVersion {
  final val FullVersionRE = """^(\d+)\.(\d+)\.(\d+)([-+].*)?$""".r
  
  def unapply(version: String): Option[(Int, Int, Int, Option[String])]
}
```

This calculation ensures:
- Pre-1.0 versions maintain minor version compatibility (`0.5.x` artifacts are compatible)
- Post-1.0 versions maintain major version compatibility (`1.x.y` artifacts are compatible)
- Pre-release suffixes are preserved for RC/alpha/beta versions

Sources: [nir/src/main/scala/scala/scalanative/nir/Versions.scala:32-58]()

### Version in Documentation

The Sphinx configuration accesses version information through:

1. **ScalaNativeBuildInfo**: Generated at build time with `current` version [nir/src/main/scala/scala/scalanative/nir/Versions.scala:29]()

2. **Hardcoded Versions**: In `conf.py` for stable releases [docs/conf.py:66-69]():
   - `version = u'0.5'` - Binary version
   - `last_stable_release = "0.5.9"` - Latest stable
   - `developed_version = "0.5.10"` - Next release

3. **Snapshot Calculation**: Dynamic generation from Git [docs/conf.py:32-39]()

These are made available to documentation through RST substitutions [docs/conf.py:76-78]():
```python
rst_epilog = f"""
.. |last_stable_release| replace:: {last_stable_release}
"""
```

This allows documentation to reference versions as `|last_stable_release|` which gets replaced during build. Example usage in [docs/index.rst:11]():
```rst
| Stable               | |last_stable_release|  |
```

Sources: [docs/conf.py:66-78](), [docs/index.rst:6-14]()

---

## Automated Changelog Generation

Scala Native uses a Scala CLI script to automatically generate release notes by querying the GitHub API for merged pull requests between version tags.

### Changelog Generation Workflow

```mermaid
graph TB
    subgraph "Inputs"
        FirstTag["firstTag argument<br/>e.g., 'v0.5.8'"]
        LastTag["lastTag argument<br/>e.g., 'v0.5.9'"]
        GitHubToken["GITHUB_TOKEN<br/>environment variable"]
    end
    
    subgraph "Git Queries"
        RevList["git rev-list firstTag...<br/>Count commits"]
        Shortlog["git shortlog -sn --no-merges<br/>Count contributors"]
        LogMain["git log firstTag.. --first-parent main<br/>Get merge commits"]
    end
    
    subgraph "GitHub API"
        SearchAPI["github.searchIssues()<br/>Query PRs by commit SHA"]
        PRData["Pull Request data:<br/>title, number, url, author"]
    end
    
    subgraph "Markdown Generation"
        Template["template() function<br/>Formats release notes"]
        OutputFile["docs/changelog/0.5.x/lastTag.md"]
    end
    
    FirstTag --> RevList
    FirstTag --> Shortlog
    FirstTag --> LogMain
    LastTag --> Template
    
    GitHubToken --> SearchAPI
    LogMain --> SearchAPI
    SearchAPI --> PRData
    
    RevList --> Template
    Shortlog --> Template
    PRData --> Template
    
    Template --> OutputFile
```

**Diagram: Changelog Generation Process Flow**

The script is implemented in [scripts/changelog.scala:1-164]() and executed with:
```bash
scala-cli scripts/changelog.scala -- v0.5.8 v0.5.9
```

Sources: [scripts/changelog.scala:1-96]()

### Script Implementation Details

#### Git Statistics Collection

The script collects three types of Git statistics:

**Commit Count** [scripts/changelog.scala:22-28]():
```scala
val commits = os.proc(List("git", "rev-list", s"${firstTag}..."))
  .call().out.trim().linesIterator.size
```

**Contributor List** [scripts/changelog.scala:30-38]():
```scala
val contributors = os.proc(
  List("git", "shortlog", "-sn", "--no-merges", s"${firstTag}..")
).call().out.trim().linesIterator.toList
```

**Merge Commits** [scripts/changelog.scala:40-54]():
```scala
val command = List(
  "git", "log", s"$firstTag..",
  "--first-parent", "main",
  "--pretty=format:%H"
)
val output = os.proc(command).call().out.trim()
```

The `--first-parent` flag ensures only merge commits to main are included, filtering out commits from feature branches.

Sources: [scripts/changelog.scala:21-54]()

#### GitHub API Integration

The script uses the `org.kohsuke:github-api` library [scripts/changelog.scala:2]() to query for pull requests:

```mermaid
graph LR
    subgraph "SHA Batching"
        Commits["List of commit SHAs"]
        Grouped["Groups of 5 SHAs<br/>Optimize API calls"]
        SearchQuery["SHA hash1 SHA hash2 ..."]
    end
    
    subgraph "API Query"
        Search["searchIssues()<br/>repo:scala-native/scala-native<br/>type:pr SHA ..."]
        Results["List of matching PRs<br/>sorted by closedAt"]
    end
    
    subgraph "Deduplication"
        FoundPRs["mutable.Set[Int]<br/>Track seen PR numbers"]
        FilterDups["Skip if already seen"]
    end
    
    subgraph "Formatting"
        PRFormat["Format as Markdown:<br/>- title [#num](url) ([author](profile))"]
        MergedPRs["ListBuffer of formatted strings"]
    end
    
    Commits --> Grouped
    Grouped --> SearchQuery
    SearchQuery --> Search
    Search --> Results
    Results --> FoundPRs
    FoundPRs --> FilterDups
    FilterDups --> PRFormat
    PRFormat --> MergedPRs
```

**Diagram: GitHub API Query and PR Processing**

The implementation [scripts/changelog.scala:60-81]():
- Groups commit SHAs into batches of 5 to reduce API calls
- Searches for PRs matching each batch: `"repo:scala-native/scala-native type:pr SHA ..."`
- Sorts results by `closedAt` date in reverse order (newest first)
- Deduplicates PRs (a single PR may appear in multiple searches)
- Formats each PR as a Markdown link with author attribution

Example formatted PR [scripts/changelog.scala:78-79]():
```scala
s"- ${pr.getTitle()} [#${pr.getNumber()}](${pr.getHtmlUrl()}) ([$login](https://github.com/$login))"
```

Sources: [scripts/changelog.scala:60-91]()

#### Release Notes Template

The `template()` function [scripts/changelog.scala:103-164]() generates a comprehensive Markdown file with:

| Section | Content | Purpose |
|---------|---------|---------|
| **Header** | Version and date | Release identification |
| **Supported Scala Versions** | Table of binary versions and full version ranges | Compatibility matrix |
| **Statistics Table** | Commits, PRs, contributors counts | Release metrics |
| **Contributors** | Output of `git shortlog` | Credit contributors |
| **Merged PRs** | Categorized list of pull requests | Detailed changelog |

The template uses hardcoded Scala version tables [scripts/changelog.scala:120-124]():
```scala
| Scala Binary Version | Supported Scala Versions |
| -------------------- | ------------------------ |
| 2.12 | 2.12.14 ... 2.12.20 |
| 2.13 | 2.13.8 ... 2.13.17 |
| 3    | 3.1.2 ... 3.1.3<br>3.2.0 ... 3.2.2<br>... |
```

The output file is written to [scripts/changelog.scala:93-95]():
```scala
val pathToReleaseNotes = 
  os.pwd / "docs" / "changelog" / "0.5.x" / s"$lastTag.md"
os.write.over(pathToReleaseNotes, releaseNotes)
```

Sources: [scripts/changelog.scala:103-164]()

### Changelog File Structure

Generated changelog files follow a consistent structure. Example from [docs/changelog/0.5.x/0.5.9.md:1-111]():

**File Header** [lines 1-31]():
- Version number and release date
- Supported Scala versions table
- Statistics table (commits, PRs, contributors)

**Contributors Section** [lines 33-51]():
- Git shortlog command for reproduction
- Contributor list with commit counts

**Merged PRs Section** [lines 53-111]():
- Full changelog link to GitHub compare view
- PRs grouped by category:
  - Toolchain
  - POSIX bindings
  - Scala Native runtime
  - Java Standard Library
  - Documentation
  - Misc

Each PR entry includes:
- Brief description
- PR number with link to GitHub
- Author username with link to profile

Example [docs/changelog/0.5.x/0.5.9.md:63-65]():
```markdown
- Introduce Int128 to the toolchain and intrinsic `Math.multipleHigh` functions
  [#4375](https://github.com/scala-native/scala-native/pull/4375)
  ([WojciechMazur](https://github.com/WojciechMazur))
```

Sources: [docs/changelog/0.5.x/0.5.9.md:1-111](), [docs/changelog/0.5.x/0.5.7.md:1-163](), [docs/changelog/0.5.x/0.5.6.md:1-118]()

### Manual Changelog Curation

While the script generates the initial changelog, maintainers manually:
1. **Categorize PRs** by component (Toolchain, Java Standard Library, etc.)
2. **Add release highlights** describing major features [docs/changelog/0.5.x/0.5.7.md:10-20]()
3. **Include breaking changes** warnings [docs/changelog/0.5.x/0.5.7.md:6-8]()
4. **Edit PR descriptions** for clarity and consistency
5. **Update the index** to include the new release [docs/changelog/0.5.x/index.rst:9]()

This semi-automated approach balances efficiency with quality, allowing scripts to handle the tedious work of collecting PRs while maintainers focus on presentation and narrative.

Sources: [docs/changelog/0.5.x/0.5.7.md:1-163](), [scripts/changelog.scala:103-164]()

---

## Integration with Release Process

The documentation and changelog systems integrate with the broader release workflow:

```mermaid
graph TB
    subgraph "Pre-Release"
        VersionBump["Update version in conf.py<br/>developed_version, last_stable_release"]
        RunScript["Execute changelog.scala<br/>Generate release notes"]
        EditChangelog["Manually edit changelog<br/>Add highlights, categorize"]
        UpdateIndex["Add new version to<br/>docs/changelog/0.5.x/index.rst"]
    end
    
    subgraph "Release"
        GitTag["Create Git tag<br/>e.g., v0.5.9"]
        LastPublished["Move last-published tag<br/>For snapshot versions"]
        TriggerCI["Trigger publish workflow<br/>GitHub Actions"]
    end
    
    subgraph "Documentation Update"
        BuildDocs["Sphinx builds docs<br/>Injects version info"]
        PublishDocs["Deploy to<br/>scala-native.readthedocs.io"]
    end
    
    VersionBump --> RunScript
    RunScript --> EditChangelog
    EditChangelog --> UpdateIndex
    UpdateIndex --> GitTag
    
    GitTag --> LastPublished
    GitTag --> TriggerCI
    
    TriggerCI --> BuildDocs
    BuildDocs --> PublishDocs
```

**Diagram: Documentation in Release Workflow**

Key integration points:

1. **Version Updates**: Before running the changelog script, maintainers update hardcoded versions in [docs/conf.py:67-69]()

2. **Git Tag Management**: 
   - The `last-published` tag is moved to mark the snapshot baseline
   - Release tags follow the format `v0.5.x` for stable releases

3. **CI/CD Triggers**: The publish workflow (referenced in the high-level architecture) builds and deploys documentation automatically

4. **Snapshot Versioning**: Between releases, documentation shows snapshot versions calculated from the `last-published` tag [docs/conf.py:32-39]()

This ensures that:
- Documentation always reflects the current development state
- Release notes are comprehensive and consistently formatted
- Version information is accurate across all documentation

Sources: [docs/conf.py:32-72](), [scripts/changelog.scala:1-96]()