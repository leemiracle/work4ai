<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/axmlprinter · page 1 AXMLPrinter Overview · fetched 2026-11-16 -->

# AXMLPrinter Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [axmlprinter.iml](axmlprinter.iml)
- [build.gradle](build.gradle)
- [src/main/java/diff/rednaga/AXMLPrinter.java](src/main/java/diff/rednaga/AXMLPrinter.java)

</details>



AXMLPrinter is a Java-based library and command-line tool designed to decode Android binary XML files into human-readable XML. It serves as a modern, heavily refactored successor to the original **Android4ME** `axmlprinter` project `[README.md:4-7]()`. 

The project provides a robust solution for developers and security researchers to inspect Android manifests and resource files, supporting both standard APK binary formats and the newer Protobuf-based formats used in Android App Bundles (AAB) `[README.md:11-13]()`.

### Key Features
*   **Dual Format Support**: Handles traditional AXML (Binary XML) and Protobuf formats `[README.md:11-13]()`.
*   **Automatic Detection**: Automatically identifies the input format via magic number inspection `[src/main/java/diff/rednaga/AXMLPrinter.java:99-113]()`.
*   **AXML Read/Write**: Supports full round-trip processing (read, modify, and write) for traditional AXML files `[README.md:15]()`.
*   **Protobuf Read-Only**: Provides decoding support for `.pb` manifest files found in App Bundles `[README.md:16]()`.

### Project History
The codebase represents a near 100% refactor of the original Android4ME library `[README.md:4-7]()`. The primary goals of the refactor were to improve testability, handle obfuscated or "mangled" AXML files (such as those produced by Qihoo Jiagu), and provide a more flexible API for non-CLI usage `[README.md:6-7, 84-88]()`.

---

### High-Level System Architecture

The entry point for the application is `diff.rednaga.AXMLPrinter` `[src/main/java/diff/rednaga/AXMLPrinter.java:34]()`. It orchestrates the flow from raw file input to format-specific resource handlers.

**AXMLPrinter Data Flow**
```mermaid
graph TD
    subgraph "CLI Entry Space"
        Main["AXMLPrinter.main()"]
    end

    subgraph "Format Detection"
        Header["Read 4-byte Magic"]
        AXML_MAGIC["0x00080003"]
        PB_MAGIC["0x0A... (Protobuf)"]
    end

    subgraph "Code Entity Space"
        AXMLRes["android.content.res.AXMLResource"]
        PBRes["android.content.res.ProtobufXMLResource"]
    end

    Main --> Header
    Header -- "Matches AXML_MAGIC" --> AXMLRes
    Header -- "Matches isProtobufFormat()" --> PBRes
    
    AXMLRes --> Out1["Readable XML / Binary Write"]
    PBRes --> Out2["Readable XML (Read-Only)"]
```
**Sources:** `[src/main/java/diff/rednaga/AXMLPrinter.java:58-127]()`, `[README.md:11-16]()`

---

### Core Components

The project is divided into two primary parsing engines, managed by the logic in the main class.

#### 1. Traditional AXML Engine
Handled by the `AXMLResource` class, this engine parses the chunk-based binary format used in standard APKs `[src/main/java/diff/rednaga/AXMLPrinter.java:104-106]()`. It supports complex features like out-of-order string pools and recovery of mangled tags `[README.md:84-88]()`.
*   For details on the parsing pipeline and chunk system, see [Core Architecture: Parsing Pipeline](#2).

#### 2. Protobuf Engine
Handled by the `ProtobufXMLResource` class, this engine utilizes Google Protocol Buffers to decode manifests from Android App Bundles `[src/main/java/diff/rednaga/AXMLPrinter.java:117-118]()`. This path is currently read-only `[README.md:16]()`.
*   For details on Protobuf handling, see [Protobuf XML Parsing Engine](#2.2).

---

### Infrastructure and Usage

AXMLPrinter uses Gradle for dependency management and builds, targeting Java 17+ for modern features and CI compatibility `[build.gradle:1-7]()`.

**Build and Execution Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Build["Compile & Package"]
        Run["Execute Tool"]
        Dep["Library Dependency"]
    end

    subgraph "Code Entity Space"
        Gradle["./gradlew jar"]
        JavaJar["java -jar axmlprinter.jar"]
        Maven["maven-publish / JitPack"]
    end

    Build -.-> Gradle
    Run -.-> JavaJar
    Dep -.-> Maven
```
**Sources:** `[README.md:20-34]()`, `[build.gradle:44-59]()`

#### Getting Started
Users can build the project using the Gradle wrapper and run it via the command line to print XML to the console or save it to a file.
*   For detailed build instructions and CLI flags, see [Getting Started: Installation and Usage](#1.1).

#### Project Layout
The source code is organized into two main packages: `android.content.res` (containing the core logic for resource handling) and `diff.rednaga` (containing the CLI entry point).
*   For a map of the file system and package responsibilities, see [Project Structure and Package Layout](#1.2).

---
**Sources:**
* `[README.md:4-16, 20-34, 84-88]()`
* `[src/main/java/diff/rednaga/AXMLPrinter.java:34, 58-127]()`
* `[build.gradle:1-7, 44-59]()`

---

