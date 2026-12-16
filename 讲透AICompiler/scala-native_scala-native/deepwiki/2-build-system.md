<!-- source: DeepWiki mcp.deepwiki.com · repo scala-native/scala-native · page 2 Build System · fetched 2026-11-17 -->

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

