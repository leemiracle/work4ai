<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [java/opendataloader-pdf-cli/pom.xml](java/opendataloader-pdf-cli/pom.xml)
- [java/opendataloader-pdf-core/pom.xml](java/opendataloader-pdf-core/pom.xml)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java)
- [node/opendataloader-pdf/src/cli.ts](node/opendataloader-pdf/src/cli.ts)
- [node/opendataloader-pdf/src/index.ts](node/opendataloader-pdf/src/index.ts)
- [python/opendataloader-pdf/.gitignore](python/opendataloader-pdf/.gitignore)
- [python/opendataloader-pdf/src/opendataloader_pdf/__init__.py](python/opendataloader-pdf/src/opendataloader_pdf/__init__.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py](python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py)

</details>



This document explains the multi-layered architecture of the opendataloader-pdf system, including the Java core implementation, language-specific wrappers, and deployment methods. The system follows a core-wrapper pattern where a Java library provides the fundamental PDF processing capabilities, while language-specific wrappers provide idiomatic interfaces for Python and Node.js ecosystems.

## System Overview

The opendataloader-pdf system implements a multi-layered architecture designed for cross-language compatibility and ease of deployment. The core PDF processing logic is implemented in Java, with wrapper layers providing native interfaces for Python and Node.js environments.

### Architecture Layers

```mermaid
graph TB
    subgraph "Language Interfaces"
        PythonAPI["Python API<br/>opendataloader_pdf.convert()"]
        NodeAPI["Node.js API<br/>convert(inputPaths, options)"]
        JavaAPI["Java API<br/>DocumentProcessor.processFile()"]
        CLIInterface["CLI Interface<br/>java -jar opendataloader-pdf-cli.jar"]
    end
    
    subgraph "Core Implementation"
        CoreLib["opendataloader-pdf-core<br/>org.opendataloader.pdf.processors.DocumentProcessor"]
        CLIMain["opendataloader-pdf-cli<br/>org.opendataloader.pdf.cli.CLIMain"]
    end
    
    subgraph "External Dependencies"
        VeraPDF["VeraPDF Libraries<br/>validation-model, wcag-algorithms"]
        CommonsCLI["Apache Commons CLI<br/>Command-line parsing"]
    end
    
    subgraph "Deployment Artifacts"
        CoreJAR["opendataloader-pdf-core.jar<br/>Library JAR"]
        CLIJAR["opendataloader-pdf-cli.jar<br/>Executable JAR"]
        PythonWheel["opendataloader-pdf<br/>Python package + embedded JAR"]
        NodePackage["@opendataloader/pdf<br/>Node.js package + JAR"]
    end
    
    JavaAPI --> CoreLib
    CLIInterface --> CLIMain
    CLIMain --> CoreLib
    PythonAPI --> CLIInterface
    NodeAPI --> CLIInterface
    
    CoreLib --> VeraPDF
    CLIMain --> CommonsCLI
    
    CoreLib --> CoreJAR
    CLIMain --> CLIJAR
    PythonAPI --> PythonWheel
    NodeAPI --> NodePackage
```

Sources: [java/opendataloader-pdf-core/pom.xml:37-63](), [java/opendataloader-pdf-cli/pom.xml:37-57](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:76-77](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89](), [node/opendataloader-pdf/src/index.ts:152-164]()

### Component Dependencies

The system's dependency structure follows a clear hierarchy where higher-level components depend on lower-level ones, with external libraries providing specialized PDF processing capabilities.

```mermaid
graph TD
    subgraph "Application Layer"
        PythonWrapper["opendataloader_pdf.wrapper<br/>convert() function"]
        NodeWrapper["node/src/index.ts<br/>convert() function"]
        DirectCLI["Direct CLI Usage<br/>java -jar"]
    end
    
    subgraph "CLI Layer"
        CLIJar["opendataloader-pdf-cli.jar<br/>org.opendataloader.pdf.cli.CLIMain"]
    end
    
    subgraph "Core Library Layer"
        CoreAPI["opendataloader-pdf-core<br/>Config, DocumentProcessor"]
    end
    
    subgraph "Foundation Libraries"
        ValidationModel["org.verapdf.validation-model"]
        WCAGAlgs["org.verapdf.wcag-algorithms"]
        CommonsCLI["commons-cli"]
    end
    
    subgraph "External Repositories"
        MavenCentral["Maven Central<br/>Standard dependencies"]
    end
    
    PythonWrapper --> CLIJar
    NodeWrapper --> CLIJar
    DirectCLI --> CLIJar
    CLIJar --> CoreAPI
    CLIJar --> CommonsCLI
    CoreAPI --> ValidationModel
    CoreAPI --> WCAGAlgs
    CommonsCLI --> MavenCentral
```

Sources: [java/opendataloader-pdf-core/pom.xml:38-74](), [java/opendataloader-pdf-cli/pom.xml:38-46](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:8-9](), [node/opendataloader-pdf/src/index.ts:31-49]()

## Build and Packaging Architecture

The system uses a coordinated build pipeline across Maven, Hatch (Python), and pnpm (Node.js) to ensure the Java CLI artifact is correctly embedded in all distribution formats.

### Maven Module Structure

The Java components are organized as a multi-module Maven project with shared configuration and coordinated builds. For details, see [Java Core Library](#2.1).

| Module | Artifact ID | Purpose |
|--------|-------------|---------|
| Core | `opendataloader-pdf-core` | PDF processing library and semantic extraction logic [java/opendataloader-pdf-core/pom.xml:31]() |
| CLI | `opendataloader-pdf-cli` | Command-line interface and fat-JAR packaging [java/opendataloader-pdf-cli/pom.xml:31]() |

Sources: [java/opendataloader-pdf-core/pom.xml:31-35](), [java/opendataloader-pdf-cli/pom.xml:31-35](), [java/opendataloader-pdf-cli/pom.xml:66-133]()

### Cross-Language Packaging Strategy

Each language wrapper implements a build-time hook or setup script to copy the latest Java CLI JAR into its own package structure before distribution.

```mermaid
graph LR
    subgraph "Java Build"
        MavenBuild["mvn package<br/>maven-shade-plugin"]
        CLIJarOutput["opendataloader-pdf-cli.jar<br/>target/"]
    end
    
    subgraph "Python Build"
        BuildAll["scripts/build-all.sh"]
        PythonWheel["opendataloader-pdf.whl"]
    end
    
    subgraph "Node.js Build"
        PnpmBuild["pnpm run build"]
        NodeJarCopy["Copy to<br/>lib/"]
        NodePackage["@opendataloader/pdf"]
    end
    
    MavenBuild --> CLIJarOutput
    CLIJarOutput --> BuildAll
    BuildAll --> PythonWheel
    
    CLIJarOutput --> NodeJarCopy
    PnpmBuild --> NodeJarCopy
    NodeJarCopy --> NodePackage
```

Sources: [java/opendataloader-pdf-cli/pom.xml:106-110](), [node/opendataloader-pdf/src/index.ts:16-17](), [node/opendataloader-pdf/src/index.ts:31-37](), [.github/workflows/release.yml:67-68]()

## Language Wrappers

### Java Core Library
The foundational layer built on VeraPDF for semantic analysis and WCAG compliance. The `DocumentProcessor` class coordinates extraction and output generation [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:76-77](). It produces the `opendataloader-pdf-cli.jar` used by all other layers.
For details, see [Java Core Library](#2.1).

### Python Wrapper
A Python package that wraps the Java CLI using `subprocess`. It provides a `convert()` function [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79]() that maps Python keyword arguments to CLI flags. It replaces the deprecated `run()` function [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:16-56]().
For details, see [Python Wrapper](#2.2).

### Node.js Wrapper
A TypeScript-based wrapper providing an asynchronous `convert()` interface [node/opendataloader-pdf/src/index.ts:152-164](). It executes the bundled JAR using `child_process.spawn` [node/opendataloader-pdf/src/index.ts:51]() and manages Java's stdout/stderr streams.
For details, see [Node.js Wrapper](#2.3).

---

