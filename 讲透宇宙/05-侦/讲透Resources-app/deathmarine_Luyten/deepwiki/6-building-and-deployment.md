<!-- source: DeepWiki mcp.deepwiki.com · repo deathmarine/Luyten · page 6 Building and Deployment · fetched 2026-11-16 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [pom.xml](pom.xml)

</details>



This document provides detailed information about the build system, packaging process, and deployment options for the Luyten decompiler. It covers how to build the application from source code using Maven and explains the cross-platform packaging mechanisms.

For information about dependencies and external libraries, see [Dependency Structure](#2.3). For platform-specific features, see [Platform-specific Features](#8).

## Overview of Build System

Luyten uses Maven as its build system to manage dependencies, compile the source code, and create deployable artifacts for multiple platforms. The build process is configured to produce platform-specific executables for Windows and macOS, as well as a cross-platform JAR file.

```mermaid
flowchart TD
    subgraph "Build Process"
        direction TB
        source["Source Code"]
        compile["Compilation"]
        package["Packaging"]
        artifacts["Build Artifacts"]
        
        source --> compile
        compile --> package
        package --> artifacts
    end
    
    subgraph "Artifacts"
        direction TB
        jar["JAR File
        luyten-{version}.jar"]
        exe["Windows Executable
        luyten-{version}.exe"]
        app["macOS Application Bundle
        Luyten.app"]
        zip["macOS ZIP Archive
        luyten-OSX-{version}.zip"]
    end
    
    artifacts --> jar
    artifacts --> exe
    artifacts --> app
    artifacts --> zip
```

Sources: [pom.xml:55-316](), [ReadMe.md:8-14]()

## Building from Source

### Prerequisites

To build Luyten from source, you need:

1. Java Development Kit (JDK) 7 or higher
2. Maven 3.x
3. Git (to clone the repository)

### Build Process

1. Clone the repository:
   ```
   git clone https://github.com/deathmarine/Luyten.git
   ```

2. Navigate to the project directory:
   ```
   cd Luyten
   ```

3. Build using Maven:
   ```
   mvn clean install
   ```

This will compile the code and create all deployment artifacts in the `target` directory.

Sources: [ReadMe.md:8-14](), [pom.xml:55-316]()

## Maven Configuration

The Maven configuration for Luyten is defined in the `pom.xml` file. Key settings include:

```mermaid
flowchart TB
    subgraph "Maven POM Structure"
        direction TB
        projectInfo["Project Information
        - GroupId: us.deathmarine
        - ArtifactId: luyten
        - Version: 0.7.0"]
        
        dependencies["Dependencies"]
        buildConfig["Build Configuration"]
        plugins["Build Plugins"]
        
        projectInfo --> dependencies
        projectInfo --> buildConfig
        buildConfig --> plugins
    end
    
    subgraph "Build Phases"
        direction LR
        compile["compile"]
        process["process-resources"]
        package["package"]
        
        compile --> process
        process --> package
    end
    
    plugins --> compile
    plugins --> process
    plugins --> package
```

Sources: [pom.xml:1-5](), [pom.xml:55-316]()

### Project Configuration

The project is configured with the following parameters:

| Parameter | Value |
|-----------|-------|
| Group ID | us.deathmarine |
| Artifact ID | luyten |
| Version | 0.7.0 |
| Source Directory | src |
| Java Version | 1.7 |

Sources: [pom.xml:1-5](), [pom.xml:56-57](), [pom.xml:96-99]()

### Maven Plugins

The build process uses several Maven plugins to handle different aspects of compilation and packaging:

| Plugin | Purpose |
|--------|---------|
| maven-compiler-plugin | Compiles Java source code with JDK 1.7 compatibility |
| maven-shade-plugin | Creates an uber JAR containing all dependencies |
| launch4j-maven-plugin | Creates a Windows executable (.exe) file |
| download-maven-plugin | Downloads universalJavaApplicationStub for macOS app support |
| maven-antrun-plugin | Builds the macOS application bundle (.app) |

Sources: [pom.xml:93-258]()

## Packaging Process

Luyten is packaged into several formats to support different platforms and distribution methods.

```mermaid
flowchart TD
    subgraph "Main Build"
        mavenCompile["Maven Compile Phase"] -->
        jarPackaging["JAR Packaging"]
    end
    
    jarPackaging --> uberJar["Uber JAR Creation
    (maven-shade-plugin)"]
    
    uberJar --> winExe["Windows EXE Creation
    (launch4j-maven-plugin)"]
    
    uberJar --> macDownload["Download macOS Application Stub
    (download-maven-plugin)"]
    
    macDownload --> macBundle["macOS App Bundle Creation
    (maven-antrun-plugin + jarbundler)"]
    
    macBundle --> macZip["macOS ZIP Archive Creation"]
```

Sources: [pom.xml:101-258]()

### JAR Packaging

The primary artifact is a Java Archive (JAR) file that contains all necessary dependencies (an "uber JAR"):

- The Maven Shade Plugin is used to create the JAR file with all dependencies embedded
- The main class is set to `us.deathmarine.luyten.Luyten`
- The JAR file is named `luyten-{version}.jar`

Sources: [pom.xml:101-121]()

### Windows Executable

For Windows users, a native executable (.exe) file is created:

- The Launch4j Maven plugin is used to wrap the JAR file into an executable
- Configuration includes:
  - Icon file (`luyten.ico`)
  - JRE requirements (versions 1.7.0 to 1.8.0)
  - Memory settings (128MB initial, 1024MB maximum heap)
  - Application metadata (version info, description, etc.)
- The exe file is named `luyten-{version}.exe`

Sources: [pom.xml:147-187]()

### macOS Application Bundle

For macOS users, a native application bundle (.app) is created:

```mermaid
flowchart TD
    subgraph "macOS App Bundle Creation"
        universalStub["Download universalJavaApplicationStub"] -->
        jarbundler["Create .app Bundle with JarBundler"]
        
        jarbundler --> bundleContents["Bundle Contents:
        - JAR file
        - Application stub
        - Icon file (luyten.icns)
        - Document type associations
        - Metadata"]
        
        bundleContents --> zipArchive["Create ZIP Archive"]
    end
    
    subgraph "Document Type Associations"
        classFile["Class File (.class)"]
        javaFile["Java File (.java)"]
        jarFile["JAR File (.jar)"]
        warFile["WAR File (.war)"]
        earFile["EAR File (.ear)"]
        zipFile["ZIP File (.zip)"]
    end
    
    bundleContents --- classFile
    bundleContents --- javaFile
    bundleContents --- jarFile
    bundleContents --- warFile
    bundleContents --- earFile
    bundleContents --- zipFile
```

The macOS packaging process:

1. Downloads the universalJavaApplicationStub for macOS compatibility
2. Uses JarBundler via the Maven Antrun plugin to create the .app package
3. Sets the main class to `us.deathmarine.luyten.LuytenOsx` (macOS-specific entry point)
4. Configures document type associations for various file types (.class, .java, .jar, etc.)
5. Creates a ZIP archive of the .app bundle for distribution

Sources: [pom.xml:188-258]()

## Dependency Management

Maven handles all dependency management for Luyten. The key dependencies are:

```mermaid
flowchart TD
    subgraph "Luyten Dependencies"
        procyon["Procyon Components
        - procyon-core (0.5.36)
        - procyon-expressions (0.5.36)
        - procyon-reflection (0.5.36)
        - procyon-compilertools (0.5.36)"]
        
        rsyntaxtextarea["RSyntaxTextArea
        (3.0.2)"]
        
        appleExt["AppleJavaExtensions
        (1.4)"]
        
        buildDeps["Build-time Dependencies
        - jarbundler-core (3.3.0)"]
    end
    
    procyon -->|"Decompilation Engine"| luyten
    rsyntaxtextarea -->|"Syntax Highlighting"| luyten
    appleExt -->|"macOS Integration"| luyten
    buildDeps -->|"macOS Packaging"| luyten
    
    luyten["Luyten Application"]
```

Sources: [pom.xml:6-44](), [pom.xml:251-257]()

### Main Runtime Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| procyon-core | 0.5.36 | Core functionality of the Procyon decompiler |
| procyon-expressions | 0.5.36 | Expression handling for the decompiler |
| procyon-reflection | 0.5.36 | Reflection support for the decompiler |
| procyon-compilertools | 0.5.36 | Compiler tools for bytecode analysis |
| RSyntaxTextArea | 3.0.2 | Syntax highlighting and text editing component |
| AppleJavaExtensions | 1.4 | Support for macOS-specific functionality |

Sources: [pom.xml:6-44]()

### Build-time Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| jarbundler-core | 3.3.0 | Creation of macOS application bundles |

Sources: [pom.xml:251-257]()

## Build Artifacts

The build process generates several artifacts for distribution:

| Artifact | Filename | Description |
|----------|----------|-------------|
| Library JAR | luyten-{version}-lib.jar | JAR containing only Luyten code (without dependencies) |
| Uber JAR | luyten-{version}.jar | Self-contained executable JAR with all dependencies |
| Windows Executable | luyten-{version}.exe | Native Windows executable |
| macOS App Bundle | Luyten.app | Native macOS application bundle |
| macOS Archive | luyten-OSX-{version}.zip | ZIP archive of the macOS application |

Sources: [pom.xml:57](), [pom.xml:112](), [pom.xml:160](), [pom.xml:223](), [pom.xml:241-246]()

## Java Version Compatibility

Luyten is built to be compatible with Java 7 and 8:

- Source and target compatibility is set to Java 7
- Windows executable targets JRE versions 1.7.0 to 1.8.0
- macOS application requires Java 7 or newer ("1.7+")

Sources: [pom.xml:96-99](), [pom.xml:168-169](), [pom.xml:231]()

---

