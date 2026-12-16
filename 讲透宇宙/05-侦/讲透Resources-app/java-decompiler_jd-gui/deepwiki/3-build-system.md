<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-gui · page 3 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/build.gradle](api/build.gradle)
- [app/build.gradle](app/build.gradle)
- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [services/build.gradle](services/build.gradle)

</details>



## Purpose and Scope

This document describes the build system for JD-GUI, explaining how the codebase is compiled, packaged, and distributed across multiple platforms (Windows, macOS, and Linux). It covers the Gradle configuration, module organization, JAR creation process, and platform-specific packaging strategies.

Sources: [build.gradle:11-19]()

## Module Structure

JD-GUI is organized as a multi-module Gradle project consisting of three main modules:

```mermaid
graph TD
    Root["JD-GUI Root Project"]
    API["api module (v1.0.0)"]
    Services["services module"]
    App["app module"]
    
    Root --> API
    Root --> Services
    Root --> App
    
    Services --> API["compile dependency"]
    App --> API["compile dependency"]
    App -.-> Services["runtime dependency"]
    
    Services -- "compile" --> JDCore["org.jd:jd-core:1.1.3"]
    Services -- "compile" --> ANTLR["org.antlr:antlr4-runtime:4.5"]
    Services -- "compile" --> ASM["org.ow2.asm:asm:7.1"]
    Services -- "compile" --> RSyntaxTextArea["com.fifesoft:rsyntaxtextarea:3.0.4"]
    
    App -- "provided" --> OrangeExtensions["com.yuvimasory:orange-extensions:1.3.0"]
```

Each module has a specific role:
- **api**: Defines the interfaces and core abstractions
- **app**: Contains the main application and UI components
- **services**: Implements the interfaces defined in api

Sources: [api/build.gradle:1-4](), [app/build.gradle:1-9](), [services/build.gradle:1-9]()

## Build Configuration

### Core Settings

The build system uses Gradle 5.2.1 configured with:

```
rootProject.version = '1.6.6'
rootProject.ext.set('jdCoreVersion', '1.1.3')
targetCompatibility = '1.8'
sourceCompatibility = '1.8'
```

These settings establish the application version, dependency versions, and Java compatibility requirements.

Sources: [build.gradle:17-20](), [gradle/wrapper/gradle-wrapper.properties:1-7]()

### Applied Plugins

The root project applies several plugins:
- `java`: Standard Java build capabilities
- `distribution`: Package distribution creation
- `edu.sc.seis.launch4j`: Windows executable creation
- `nebula.ospackage`: Linux package creation

Sources: [build.gradle:12-15]()

### Common Configuration

Common configurations apply to all modules:
- Eclipse and IntelliJ IDEA integration
- Java 8 compatibility
- UTF-8 encoding
- Custom `provided` configuration (similar to Maven's provided scope)

Sources: [build.gradle:22-40]()

## Build and Packaging Process

The build process consists of several phases, from compilation to platform-specific package creation:

```mermaid
flowchart TD
    subgraph "Compilation"
        CompileModules["Compile all modules"] --> CollectOutput["Collect compiled output"]
    end
    
    subgraph "Packaging"
        CollectOutput --> MergeSPI["Merge SPI configuration files"]
        MergeSPI --> CreateJAR["Create single JAR with dependencies"]
        CreateJAR --> ProGuard["Minify with ProGuard"]
    end
    
    subgraph "Distribution"
        ProGuard --> CreateExe["Create Windows EXE"]
        ProGuard --> CreateDEB["Create Linux DEB"]
        ProGuard --> CreateRPM["Create Linux RPM"]
        ProGuard --> CreateMacApp["Create macOS App Bundle"]
    end
```

Sources: [build.gradle:50-100](), [build.gradle:102-109](), [build.gradle:112-185]()

### All-In-One JAR Creation

The build produces a single JAR file containing:

1. Compiled classes from all modules
2. Resources from all modules
3. External dependencies
4. Merged Service Provider Interface (SPI) configuration files

This JAR includes a manifest with:
- Main class: `org.jd.gui.App`
- Splash screen image
- JD-GUI and JD-Core version information

The build excludes unnecessary files like license files, duplicate properties, and unnecessary META-INF content.

Sources: [build.gradle:55-100]()

### SPI Configuration Merging

JD-GUI uses Java's Service Provider Interface (SPI) mechanism for extensibility. The build process:

1. Creates a temporary directory for merged SPI files
2. Copies and merges all SPI configuration files from all modules
3. Includes the merged files in the final JAR

This ensures proper integration of all service implementations across modules.

```mermaid
flowchart LR
    subgraph "Module SPI Files"
        SPI1["api/META-INF/services/*"]
        SPI2["app/META-INF/services/*"]
        SPI3["services/META-INF/services/*"]
    end
    
    subgraph "SPI Merging Process"
        TempDir["Temporary SPI directory"]
        MergeFiles["Merge files with same name"]
    end
    
    subgraph "Final JAR"
        MergedSPI["META-INF/services/*"]
    end
    
    SPI1 --> TempDir
    SPI2 --> TempDir
    SPI3 --> TempDir
    TempDir --> MergeFiles
    MergeFiles --> MergedSPI
```

Sources: [build.gradle:84-98]()

### ProGuard Minification

After creating the all-in-one JAR, ProGuard is used to:

1. Reduce JAR size by removing unused code
2. Optimize bytecode
3. Possibly obfuscate code (based on ProGuard configuration)

The ProGuard task depends on the JAR task and produces a minimized JAR file.

Sources: [build.gradle:102-109]()

## Cross-Platform Distribution

### Windows Executable

For Windows distribution, the build system:

1. Uses Launch4j to wrap the minified JAR as a Windows EXE
2. Configures application metadata (version, description, copyright)
3. Sets custom icon
4. Creates a distribution containing the EXE and documentation files

```mermaid
flowchart TD
    MinJAR["Minified JAR"] --> Launch4j["Launch4j Wrapper"]
    Launch4j --> WindowsEXE["jd-gui.exe"]
    WindowsEXE --> WindowsDist["Windows Distribution"]
    Documentation["LICENSE, NOTICE, README.md"] --> WindowsDist
```

Sources: [build.gradle:112-122](), [build.gradle:173-181]()

### Linux Packages

For Linux, the build system creates both DEB and RPM packages:

1. Configures package metadata (maintainer, description, etc.)
2. Sets installation directory (/opt/jd-gui)
3. Includes executable JAR, resources, and documentation
4. Adds post-install scripts for desktop integration
5. Adds pre-uninstall scripts for cleanup

```mermaid
flowchart TD
    MinJAR["Minified JAR"] --> OSPackage["Nebula OSPackage Plugin"]
    LinuxResources["Linux Resources"] --> OSPackage
    Documentation["LICENSE, NOTICE, README.md"] --> OSPackage
    
    OSPackage --> DEB["Debian Package (.deb)"]
    OSPackage --> RPM["RPM Package (.rpm)"]
    
    subgraph "Post-Install Actions"
        SymLink["Create symlink to JAR"]
        InstallIcon["Install icon with xdg-icon-resource"]
        InstallDesktop["Install desktop file with xdg-desktop-menu"]
    end
```

Sources: [build.gradle:124-150]()

### macOS App Bundle

For macOS, the build system:

1. Creates proper `.app` bundle structure
2. Configures Info.plist with application metadata
3. Includes universalJavaApplicationStub.sh for launching
4. Copies minified JAR to Resources/Java directory
5. Adds documentation files

```mermaid
flowchart TD
    MinJAR["Minified JAR"] --> AppBundle["JD-GUI.app Bundle"]
    InfoPlist["Info.plist (with version info)"] --> AppBundle
    UniversalStub["universalJavaApplicationStub.sh"] --> AppBundle
    Documentation["LICENSE, NOTICE, README.md"] --> MacDistribution["macOS Distribution"]
    AppBundle --> MacDistribution
```

Sources: [build.gradle:152-185]()

## Additional Build Features

### ANTLR Grammar Generation

The services module uses ANTLR for Java source code parsing. During the build:

1. ANTLR grammar files (`.g4`) are processed
2. Java parser code is generated in `src-generated/antlr/java`
3. Generated sources are included in compilation
4. IDE configurations are updated to include generated sources

```mermaid
flowchart LR
    GrammarFiles["ANTLR Grammar Files (.g4)"] --> ANTLR["ANTLR v4 Tool"]
    ANTLR --> GeneratedSources["Generated Java Sources"]
    GeneratedSources --> JavaCompilation["Java Compilation"]
    GeneratedSources --> IDEIntegration["IDE Integration"]
```

Sources: [services/build.gradle:13-67]()

### Gradle Wrapper

The project includes a Gradle Wrapper, allowing users to build the project without installing Gradle. The wrapper is configured to use Gradle 5.2.1 and is included in the repository.

Sources: [gradle/wrapper/gradle-wrapper.properties:1-7]()

## Build Tasks

The main build tasks include:

| Task Name | Description | Dependencies |
|-----------|-------------|--------------|
| `jar` | Creates all-in-one JAR | All module JARs |
| `proguard` | Minifies the JAR | `jar` |
| `createExe` | Creates Windows executable | `proguard` |
| `buildDeb` | Creates Debian package | `proguard` |
| `buildRpm` | Creates RPM package | `proguard` |
| `osxDistZip` | Creates macOS distribution ZIP | `proguard` |
| `windowsDistZip` | Creates Windows distribution ZIP | `createExe` |
| `build` | Main build task | `jar` + `proguard` |

The standard `build` task is configured to automatically run the `buildDeb` and `buildRpm` tasks when it completes.

Sources: [build.gradle:187-188]()

---

