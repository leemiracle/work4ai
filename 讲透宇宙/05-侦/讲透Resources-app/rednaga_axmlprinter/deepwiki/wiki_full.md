# Page: AXMLPrinter Overview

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

# Page: Getting Started: Installation and Usage

# Getting Started: Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [jitpack.yml](jitpack.yml)
- [src/main/java/diff/rednaga/AXMLPrinter.java](src/main/java/diff/rednaga/AXMLPrinter.java)
- [src/main/resources/axmlprinter.properties](src/main/resources/axmlprinter.properties)

</details>



This guide provides technical instructions for building, running, and integrating the AXMLPrinter library. AXMLPrinter is a specialized tool designed to decode and print Android binary XML files, supporting both the traditional AXML format found in APKs and the Protobuf-based format used in Android App Bundles (AAB) [README.md:11-13]().

## Building from Source

The project uses the Gradle build system. To compile the library and generate a runnable JAR file, use the following command:

```bash
./gradlew jar
```
[README.md:25-25]()

The resulting artifact will be located at `build/libs/axmlprinter-*.jar`.

### Build Artifact Data Flow
The following diagram illustrates the transformation from source code to the final executable JAR.

**Diagram: Build Process and Artifact Generation**
```mermaid
graph TD
    subgraph "Source_Space"
        A["src/main/java/diff/rednaga/AXMLPrinter.java"]
        B["src/main/resources/axmlprinter.properties"]
    end

    subgraph "Build_System"
        G["./gradlew jar"]
        P["processResources"]
    end

    subgraph "Output_Space"
        J["build/libs/axmlprinter-v.jar"]
    end

    A --> G
    B --> P
    P -- "Injects ${version}" --> J
    G --> J
```
**Sources:** [README.md:25-25](), [src/main/resources/axmlprinter.properties:1-1](), [src/main/java/diff/rednaga/AXMLPrinter.java:41-51]()

---

## Command Line Usage

The primary entry point for CLI usage is the `main` method in `diff.rednaga.AXMLPrinter` [src/main/java/diff/rednaga/AXMLPrinter.java:58-58]().

### Invocation Syntax
```bash
java -jar build/libs/axmlprinter-*.jar <target> [output]
```
[README.md:33-33]()

*   **`<target>`**: Path to the binary XML file (AXML or Protobuf) [README.md:37-37]().
*   **`[output]`**: (Optional) Destination path for the decoded AXML. This is only supported for traditional AXML formats; Protobuf is currently read-only [README.md:38-38](), [src/main/java/diff/rednaga/AXMLPrinter.java:115-116]().

### Format Auto-Detection Logic
The tool automatically determines the file type by inspecting the "magic number" at the start of the file stream [src/main/java/diff/rednaga/AXMLPrinter.java:99-102]().

1.  **AXML (Standard APK)**: Detected if the first 4 bytes match `0x00080003` (`AXML_MAGIC`) [src/main/java/diff/rednaga/AXMLPrinter.java:36-36]().
2.  **Protobuf (App Bundle)**: Detected via `ProtobufXMLResource.isProtobufFormat(header)`, which typically looks for the `0x0A` magic byte [src/main/java/diff/rednaga/AXMLPrinter.java:113-113](), [src/main/java/diff/rednaga/AXMLPrinter.java:126-126]().

**Diagram: CLI Execution and Format Dispatching**
```mermaid
graph TD
    CLI["AXMLPrinter.main(String[] args)"] --> CheckFile["File.exists()"]
    CheckFile --> ReadHeader["bufferedInputStream.mark(4)"]
    ReadHeader --> Magic["Detect Magic Number"]
    
    Magic -- "0x00080003" --> AXMLPath["android.content.res.AXMLResource"]
    Magic -- "0x0A..." --> ProtoPath["android.content.res.ProtobufXMLResource"]
    
    AXMLPath --> ARead["axmlResource.read()"]
    ARead --> APrint["axmlResource.print()"]
    APrint --> AWrite["axmlResource.write(fileOutputStream)"]
    
    ProtoPath --> PRead["new ProtobufXMLResource()"]
    PRead --> PPrint["protobufResource.print()"]
```
**Sources:** [src/main/java/diff/rednaga/AXMLPrinter.java:70-127](), [README.md:14-16]()

---

## Library Integration

AXMLPrinter can be used as a dependency in other Java/Kotlin projects. While it is not hosted on Maven Central, it is compatible with JitPack.

### JitPack Configuration
The project is configured to build on JitPack using JDK 17 [jitpack.yml:1-2]().

**Maven Dependency:**
```xml
<dependency>
    <groupId>com.github.rednaga</groupId>
    <artifactId>axmlprinter</artifactId>
    <version>TAG</version>
</dependency>
```

### Programmatic Usage
To use the library within your code, instantiate the appropriate resource class based on your target format.

#### For Traditional AXML:
1.  Initialize `android.content.res.AXMLResource` [src/main/java/diff/rednaga/AXMLPrinter.java:104-104]().
2.  Call `read(InputStream)` to parse the binary data [src/main/java/diff/rednaga/AXMLPrinter.java:105-105]().
3.  Use `print()` to output to standard out or `write(OutputStream)` to save the binary structure [src/main/java/diff/rednaga/AXMLPrinter.java:106-111]().

#### For Protobuf XML:
1.  Initialize `android.content.res.ProtobufXMLResource` with an `InputStream` [src/main/java/diff/rednaga/AXMLPrinter.java:117-117]().
2.  Call `print()` to output the decoded XML [src/main/java/diff/rednaga/AXMLPrinter.java:118-118]().

**Sources:** [src/main/java/diff/rednaga/AXMLPrinter.java:102-123](), [jitpack.yml:1-3]()

---

# Page: Project Structure and Package Layout

# Project Structure and Package Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [axmlprinter.iml](axmlprinter.iml)
- [build.gradle](build.gradle)
- [src/main/java/android/content/res/AXMLResource.java](src/main/java/android/content/res/AXMLResource.java)
- [src/main/java/diff/rednaga/AXMLPrinter.java](src/main/java/diff/rednaga/AXMLPrinter.java)
- [src/main/proto/Resources.proto](src/main/proto/Resources.proto)

</details>



This page details the organizational structure of the AXMLPrinter codebase, covering the Java package hierarchy, the integration of Protocol Buffers, and the Gradle source-set configuration that facilitates building and testing the utility.

## Module Organization and Source Sets

The project follows a standard Gradle-based Java structure. The source sets are defined in the `build.gradle` and `axmlprinter.iml` files to separate production logic from test suites and generated code.

| Source Path | Purpose | Key Contents |
|:---|:---|:---|
| `src/main/java` | Production Logic | Core AXML and Protobuf parsing logic. |
| `src/main/proto` | Schema Definitions | `Resources.proto` for Android App Bundle support. |
| `src/main/resources` | App Resources | Version properties and static assets. |
| `src/test/java` | Test Suites | Functional and Unit tests using JUnit 5. |
| `src/test/resources` | Test Fixtures | Binary AXML and Protobuf samples for integration testing. |

**Sources:** [build.gradle:1-83](), [axmlprinter.iml:7-14]()

## Java Package Hierarchy

The codebase is split into two primary top-level packages, reflecting the dual nature of the tool: maintaining compatibility with legacy Android internal structures and providing the main application entry point.

### 1. `diff.rednaga`
This package serves as the application layer. It contains the CLI entry point and high-level logic for format detection.

*   **`AXMLPrinter`**: The main class [src/main/java/diff/rednaga/AXMLPrinter.java:34](). It contains the `main` method [src/main/java/diff/rednaga/AXMLPrinter.java:58](), manages CLI arguments, and detects whether a file is traditional AXML (via `AXML_MAGIC` [src/main/java/diff/rednaga/AXMLPrinter.java:36]()) or Protobuf (via `isProtobufFormat` [src/main/java/diff/rednaga/AXMLPrinter.java:113]()).

### 2. `android.content.res`
This package contains the core parsing engines. It is named to mirror the Android Open Source Project (AOSP) internal structure for resource handling.

*   **`AXMLResource`**: The primary coordinator for binary AXML parsing [src/main/java/android/content/res/AXMLResource.java:44](). It orchestrates the reading of headers, string pools, and resource sections.
*   **`ProtobufXMLResource`**: Handles the newer Protobuf-encoded XML found in Android App Bundles [src/main/java/diff/rednaga/AXMLPrinter.java:19]().
*   **`android.content.res.chunk`**: A sub-package containing the "Chunk" architecture. This includes `ChunkType` enums, the `ChunkUtil` factory, and specific implementations for `StartTag`, `EndTag`, and `StringSection`.

### Package Interaction and Data Flow

The following diagram illustrates how the `diff.rednaga` package utilizes the `android.content.res` components based on the input file format.

**Format Detection and Routing**
```mermaid
graph TD
    A["AXMLPrinter.main()"] --> B{"Magic Number Check"}
    B -- "0x00080003" --> C["android.content.res.AXMLResource"]
    B -- "0x0A..." --> D["android.content.res.ProtobufXMLResource"]
    
    subgraph "AXML Parsing Path"
        C --> E["ChunkUtil.createChunk()"]
        E --> F["StringSection"]
        E --> G["ResourceSection"]
        E --> H["Tag Chunks (StartTag, EndTag)"]
    end
    
    subgraph "Protobuf Parsing Path"
        D --> I["com.android.aapt.Resources.XmlNode"]
    end
```
**Sources:** [src/main/java/diff/rednaga/AXMLPrinter.java:100-127](), [src/main/java/android/content/res/AXMLResource.java:88-136]()

## Protocol Buffers Integration

The project includes a `src/main/proto` directory containing `Resources.proto` [src/main/proto/Resources.proto:1](). This schema is a subset of the AAPT2 definitions used by Android.

*   **Code Generation**: The `com.google.protobuf` plugin [build.gradle:6]() compiles the proto file into Java classes under the `com.android.aapt` package [src/main/proto/Resources.proto:21]().
*   **Key Messages**: The `XmlNode` [src/main/proto/Resources.proto:222](), `XmlElement` [src/main/proto/Resources.proto:233](), and `XmlAttribute` [src/main/proto/Resources.proto:260]() messages are used by `ProtobufXMLResource` to traverse and print the XML structure.

**Code Entity Mapping: Protobuf to Java**
```mermaid
classDiagram
    class Resources_proto {
        <<schema>>
        XmlNode
        XmlElement
        XmlAttribute
    }
    class ProtobufXMLResource {
        +print()
        +isProtobufFormat(header)
    }
    class AXMLPrinter {
        +main(args)
    }

    AXMLPrinter ..> ProtobufXMLResource : instantiates if 0x0A
    ProtobufXMLResource ..> Resources_proto : parses binary to
```
**Sources:** [build.gradle:24-28](), [src/main/proto/Resources.proto:222-279](), [src/main/java/diff/rednaga/AXMLPrinter.java:113-118]()

## Build and Dependency Layout

The `build.gradle` file defines how these disparate parts (Java, Proto, Resources) are unified.

*   **Dependencies**: Includes `protobuf-java` for runtime parsing and `junit-jupiter` for testing [build.gradle:16-22]().
*   **Version Injection**: The `processResources` task [build.gradle:55-58]() expands the `version` property into `axmlprinter.properties`, which is then read by the `AXMLPrinter` static initializer [src/main/java/diff/rednaga/AXMLPrinter.java:41-51]().
*   **Testing Configuration**: The `test` task is configured with `--add-opens` flags [build.gradle:73-77]() to allow Mockito to access internal JDK modules, which is necessary for mocking certain stream-based behaviors in the parsing engine.

**Sources:** [build.gradle:1-83](), [src/main/java/diff/rednaga/AXMLPrinter.java:40-56]()

---

# Page: Core Architecture: Parsing Pipeline

# Core Architecture: Parsing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/android/content/res/AXMLResource.java](src/main/java/android/content/res/AXMLResource.java)
- [src/main/java/android/content/res/IntReader.java](src/main/java/android/content/res/IntReader.java)
- [src/main/java/android/content/res/ProtobufXMLResource.java](src/main/java/android/content/res/ProtobufXMLResource.java)
- [src/main/java/diff/rednaga/AXMLPrinter.java](src/main/java/diff/rednaga/AXMLPrinter.java)
- [src/test/java/android/content/res/TestChunkUtil.java](src/test/java/android/content/res/TestChunkUtil.java)
- [src/test/java/android/content/res/TestProtobufXMLResource.java](src/test/java/android/content/res/TestProtobufXMLResource.java)

</details>



The AXMLPrinter architecture is designed around a dual-path parsing pipeline that processes both traditional Android Binary XML (AXML) and the modern Protocol Buffers format used in Android App Bundles (AAB). The system utilizes a format-detection mechanism at the entry point to route the raw byte stream to the appropriate engine.

### Pipeline Overview

The entry point for the application is `diff.rednaga.AXMLPrinter` [diff/rednaga/AXMLPrinter.java:34-157](). It performs initial validation and format detection before delegating the parsing logic to specialized resource handlers.

#### Format Detection Logic
The system distinguishes between formats by inspecting the first 4 bytes of the input stream:
*   **AXML Magic**: `0x00080003` identifies traditional binary XML [diff/rednaga/AXMLPrinter.java:36]().
*   **Protobuf Signature**: Identified via `ProtobufXMLResource.isProtobufFormat(header)`, which checks for specific field/wire type markers (e.g., `0x0A` or `0x12`) [android/content/res/ProtobufXMLResource.java:113-124]().

### Data Flow Diagram

The following diagram illustrates the flow from a raw file to the final XML output, showing the association between system components and their implementation classes.

**Data Routing and Entity Mapping**
```mermaid
graph TD
    subgraph "Entry Point"
        [InputFile] --> ["AXMLPrinter.main()"]
    end

    subgraph "Format Detection"
        ["AXMLPrinter.main()"] -- "Read 4 Bytes" --> [MagicBytes]
        [MagicBytes] -- "0x00080003" --> [AXML_PATH]
        [MagicBytes] -- "0x0A/0x12" --> [PROTO_PATH]
    end

    subgraph "AXML Engine [Code Entity Space]"
        [AXML_PATH] --> ["AXMLResource.read()"]
        ["AXMLResource.read()"] --> ["IntReader"]
        ["IntReader"] --> ["ChunkUtil.createChunk()"]
        ["ChunkUtil.createChunk()"] --> ["ChunkImplementations"]
    end

    subgraph "Protobuf Engine [Code Entity Space]"
        [PROTO_PATH] --> ["ProtobufXMLResource.read()"]
        ["ProtobufXMLResource.read()"] --> ["com.android.aapt.Resources.XmlNode"]
    end

    subgraph "Output Generation"
        ["ChunkImplementations"] -- "toXML()" --> [XML_String]
        ["com.android.aapt.Resources.XmlNode"] -- "elementToXML()" --> [XML_String]
        [XML_String] --> ["System.out"]
    end
```
**Sources:** [diff/rednaga/AXMLPrinter.java:87-127](), [android/content/res/AXMLResource.java:88-136](), [android/content/res/ProtobufXMLResource.java:51-64]().

---

### AXML Binary Parsing Engine

The traditional parsing path is managed by `android.content.res.AXMLResource` [android/content/res/AXMLResource.java:44](). It treats the binary file as a sequence of discrete data "chunks."

*   **Byte Consumption**: The `IntReader` class provides low-level utility for reading little-endian integers and shorts from the `InputStream` [android/content/res/IntReader.java:30-143]().
*   **Chunk Factory**: `ChunkUtil` acts as a factory, identifying the `ChunkType` and instantiating the appropriate object (e.g., `StartTag`, `StringSection`) [android/content/res/chunk/ChunkUtil.java:13]().
*   **Resource Management**: The engine maintains a `StringSection` for string lookup and a `ResourceSection` for mapping resource IDs [android/content/res/AXMLResource.java:47-48]().

For a deep dive into the chunk lifecycle and tag recovery, see [AXML Binary Parsing Engine](#2.1).

**Sources:** [android/content/res/AXMLResource.java:88-126](), [android/content/res/IntReader.java:91-119]().

---

### Protobuf XML Parsing Engine

The Protobuf path is handled by `android.content.res.ProtobufXMLResource` [android/content/res/ProtobufXMLResource.java:38](). Unlike the AXML path, which is read/write, the Protobuf engine is currently **read-only** [diff/rednaga/AXMLPrinter.java:115-117]().

*   **Schema**: It utilizes generated classes from `Resources.proto`, specifically `XmlNode`, `XmlElement`, and `XmlAttribute` [android/content/res/ProtobufXMLResource.java:18-25]().
*   **Recursive Processing**: The XML structure is reconstructed by recursively traversing the `XmlNode` tree via `elementToXML` [android/content/res/ProtobufXMLResource.java:87-178]().
*   **Namespace Scoping**: Namespaces are managed using a `Stack<Map<String, String>>` to ensure correct prefix resolution across nested elements [android/content/res/ProtobufXMLResource.java:79-81]().

For details on the Protobuf schema and resource resolution, see [Protobuf XML Parsing Engine](#2.2).

**Sources:** [android/content/res/ProtobufXMLResource.java:56-61](), [android/content/res/ProtobufXMLResource.java:87-98]().

---

### Chunk Type System

The AXML format relies on a structured type system where every block of data implements a common interface.

*   **Contract**: Every chunk must implement `android.content.res.chunk.types.Chunk`, providing methods for `getSize()`, `toXML()`, and `toBytes()` [android/content/res/chunk/types/Chunk.java:24]().
*   **Base Classes**: Most chunks extend `GenericChunk`, which handles the standard 8-byte header (type and size) [android/content/res/chunk/types/GenericChunk.java:27]().

**AXML Parsing Sequence**
```mermaid
sequenceDiagram
    participant AR as AXMLResource
    participant CU as ChunkUtil
    participant IR as IntReader
    participant C as ConcreteChunk

    AR->>CU: createChunk(IntReader)
    CU->>IR: readInt() (Get Type)
    CU->>IR: readInt() (Get Size)
    CU->>C: new Instance()
    C->>IR: readRemainingBytes()
    C-->>AR: Return Chunk
    AR->>AR: Add to LinkedHashSet<Chunk>
```
**Sources:** [android/content/res/AXMLResource.java:95-119](), [android/content/res/chunk/ChunkUtil.java:29-82]().

For a full reference of magic numbers and chunk implementations, see [Chunk Type System](#2.3).

---

# Page: AXML Binary Parsing Engine

# AXML Binary Parsing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/android/content/res/AXMLResource.java](src/main/java/android/content/res/AXMLResource.java)
- [src/main/java/android/content/res/IntReader.java](src/main/java/android/content/res/IntReader.java)
- [src/main/java/android/content/res/chunk/ChunkUtil.java](src/main/java/android/content/res/chunk/ChunkUtil.java)
- [src/main/java/android/content/res/chunk/types/AXMLHeader.java](src/main/java/android/content/res/chunk/types/AXMLHeader.java)
- [src/test/java/android/content/res/TestChunkUtil.java](src/test/java/android/content/res/TestChunkUtil.java)

</details>



The AXML Binary Parsing Engine is the primary component responsible for processing Android Binary XML files. It implements a lifecycle that transitions from raw byte streams to a structured object model of "Chunks," which can then be manipulated, written back to binary, or serialized into human-readable XML.

## Overview of the Parsing Pipeline

The engine follows a linear consumption model where a byte stream is processed into a sequence of chunks. The `AXMLResource` class acts as the central coordinator for this lifecycle.

### AXML Parsing Data Flow
This diagram illustrates how the core classes interact to transform a binary stream into an `AXMLResource` model.

```mermaid
graph TD
    subgraph "Byte Stream Layer"
        Stream["InputStream"]
        Reader["IntReader"]
    end

    subgraph "Factory Layer"
        Util["ChunkUtil::createChunk"]
    end

    subgraph "Entity Space"
        AXML["AXMLResource"]
        H["AXMLHeader"]
        SS["StringSection"]
        RS["ResourceSection"]
        Tags["List&lt;Chunk&gt; (StartTag, EndTag, etc)"]
    end

    Stream --> Reader
    Reader --> Util
    Util --> H
    Util --> SS
    Util --> RS
    Util --> Tags
    
    H -.-> AXML
    SS -.-> AXML
    RS -.-> AXML
    Tags -.-> AXML
```
**Sources:** [src/main/java/android/content/res/AXMLResource.java:88-126](), [src/main/java/android/content/res/chunk/ChunkUtil.java:45-83]()

## Key Components

### IntReader: Byte-Stream Consumption
The `IntReader` is a specialized helper class used to read little-endian integers, shorts, and bytes from an `InputStream` [src/main/java/android/content/res/IntReader.java:30-40](). It maintains a `bytesRead` counter, which is critical for `AXMLResource` to determine if it has reached the end of the file as defined in the header [src/main/java/android/content/res/IntReader.java:140-143]().

### ChunkUtil: The Factory Pattern
`ChunkUtil` provides a static factory method `createChunk(IntReader)` that identifies the next chunk in the stream by reading its magic number (type) and dispatching it to the appropriate concrete class constructor [src/main/java/android/content/res/chunk/ChunkUtil.java:45-50]().

| Chunk Type | Implementation Class | Description |
| :--- | :--- | :--- |
| `0x00080003` | `AXMLHeader` | The file entry point containing the total file size [src/main/java/android/content/res/chunk/types/AXMLHeader.java:34](). |
| `0x001C0001` | `StringSection` | The global string pool used for all identifiers and values [src/main/java/android/content/res/chunk/ChunkUtil.java:53-54](). |
| `0x00080180` | `ResourceSection` | An array of resource IDs (e.g., `0x01010003`) [src/main/java/android/content/res/chunk/ChunkUtil.java:55-56](). |
| `0x00100102` | `StartTag` | Represents the beginning of an XML element and its attributes [src/main/java/android/content/res/chunk/ChunkUtil.java:60-61](). |
| `0x00100100` | `NameSpace` | Defines prefix-to-URI mappings for namespaces [src/main/java/android/content/res/chunk/ChunkUtil.java:57-59](). |

**Sources:** [src/main/java/android/content/res/chunk/ChunkUtil.java:50-73](), [src/main/java/android/content/res/chunk/types/AXMLHeader.java:34-38]()

## The AXMLResource Lifecycle

### 1. Read and Initialization
The `read(InputStream)` method iterates through the stream until the remaining bytes are exhausted. It populates three specific member variables (`header`, `stringSection`, `resourceSection`) and stores all other chunks (Tags and Namespaces) in a `LinkedHashSet<Chunk>` to preserve order [src/main/java/android/content/res/AXMLResource.java:88-126]().

### 2. Processing and Recovery
`AXMLResource` handles several edge cases during iteration:
- **Namespace Scoping:** As `START_NAMESPACE` chunks are encountered, they are added to a tracking list to resolve URI prefixes during XML printing [src/main/java/android/content/res/AXMLResource.java:180-182]().
- **Mangled-Tag Recovery:** Certain obfuscators (like Qihoo Jiagu) may mangle the names of tags. The `print()` method detects these via `StartTag.isMangled()` and invokes `fixMangle()` to restore the tag name using the `StringSection` [src/main/java/android/content/res/AXMLResource.java:186-189]().

### 3. XML Output Generation
The `print()` method iterates through the collected `chunks`. It maintains an `indents` counter to produce formatted XML.
- `AXMLHeader` prints the XML declaration: `<?xml version="1.0" encoding="utf-8"?>` [src/main/java/android/content/res/chunk/types/AXMLHeader.java:57-59]().
- `StartTag` and `EndTag` use the `stringSection` and `resourceSection` to resolve indices into actual strings and attribute names [src/main/java/android/content/res/AXMLResource.java:167-200]().

### 4. Binary Writing
The `write(OutputStream)` method reconstructs the binary file. It calculates the total size of all chunks, writes a new `AXMLHeader`, followed by the `stringSection`, `resourceSection`, and finally the sequence of tag chunks [src/main/java/android/content/res/AXMLResource.java:138-165]().

## System Interaction Diagram
This diagram maps the logical parsing steps to the specific code entities involved in the lifecycle.

```mermaid
sequenceDiagram
    participant App as CLI/Main
    participant AXML as AXMLResource
    participant CU as ChunkUtil
    participant R as IntReader
    participant C as ConcreteChunk

    App->>AXML: new AXMLResource(InputStream)
    AXML->>R: new IntReader(stream, false)
    loop until EOF
        AXML->>CU: createChunk(reader)
        CU->>R: readInt() (ChunkType)
        CU->>C: new ConcreteChunk(type, reader)
        C->>R: readHeader/Data
        CU-->>AXML: Chunk object
        AXML->>AXML: Store in chunks LinkedHashSet
    end
    App->>AXML: print()
    loop for each Chunk
        AXML->>C: toXML(stringSection, resourceSection, ...)
    end
```
**Sources:** [src/main/java/android/content/res/AXMLResource.java:57-63](), [src/main/java/android/content/res/AXMLResource.java:88-126](), [src/main/java/android/content/res/chunk/ChunkUtil.java:45-83]()

## Error Handling and Validation
- **Magic Number Validation:** `ChunkUtil.readChunkType` throws an `IOException` if it encounters an integer that does not match a known `ChunkType` [src/main/java/android/content/res/chunk/ChunkUtil.java:33-43]().
- **Size Verification:** After reading, `AXMLResource` compares the `IntReader.getBytesRead()` total against the size declared in the `AXMLHeader` to detect potential file corruption [src/main/java/android/content/res/AXMLResource.java:128-132]().

**Sources:**
- `android.content.res.IntReader`: [src/main/java/android/content/res/IntReader.java]()
- `android.content.res.AXMLResource`: [src/main/java/android/content/res/AXMLResource.java]()
- `android.content.res.chunk.ChunkUtil`: [src/main/java/android/content/res/chunk/ChunkUtil.java]()
- `android.content.res.chunk.types.AXMLHeader`: [src/main/java/android/content/res/chunk/types/AXMLHeader.java]()

---

# Page: Protobuf XML Parsing Engine

# Protobuf XML Parsing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/android/content/res/ProtobufXMLResource.java](src/main/java/android/content/res/ProtobufXMLResource.java)
- [src/main/proto/Resources.proto](src/main/proto/Resources.proto)
- [src/test/java/android/content/res/TestProtobufXMLResource.java](src/test/java/android/content/res/TestProtobufXMLResource.java)

</details>



The Protobuf XML Parsing Engine is a read-only path within AXMLPrinter designed specifically for handling Android XML files in Protocol Buffers format. This format is primarily used in Android App Bundles (AAB) for manifests and resource files [src/main/java/android/content/res/ProtobufXMLResource.java:33-34](). Unlike the traditional binary AXML format, which uses a chunk-based structure, this engine leverages the `Resources.proto` schema to deserialize structured data into a DOM-like tree of `XmlNode` objects [src/main/java/android/content/res/ProtobufXMLResource.java:40]().

### Format Detection and Initialization

The engine provides a static detection mechanism to distinguish Protobuf-encoded XML from traditional binary AXML or plain text. It inspects the first byte of the input stream for Protobuf field tags corresponding to the `XmlNode` message structure [src/test/java/android/content/res/TestProtobufXMLResource.java:24-35]().

| Magic Byte | Description | Protobuf Mapping |
| :--- | :--- | :--- |
| `0x0A` | Start of an Element | Field 1 (`element`), Wire Type 2 |
| `0x12` | Start of a Text Node | Field 2 (`text`), Wire Type 2 |

**Implementation Flow: Detection to Load**

The `ProtobufXMLResource` class manages the lifecycle of the parsing process, from stream consumption to XML string generation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Detect Format"]
        B["Parse Bytes"]
        C["Build Tree"]
    end

    subgraph "Code Entity Space"
        D["ProtobufXMLResource::isProtobufFormat"]
        E["XmlNode::parseFrom"]
        F["ProtobufXMLResource::rootNode"]
    end

    A --> D
    B --> E
    C --> F
    D -- "true" --> E
    E --> F
```
**Sources:** [src/main/java/android/content/res/ProtobufXMLResource.java:51-64](), [src/test/java/android/content/res/TestProtobufXMLResource.java:24-35]()

### Schema and Message Types

The engine is built upon the `Resources.proto` schema, which defines the structural representation of Android resources in a Protocol Buffer format [src/main/proto/Resources.proto:17-21]().

#### Key Message Types
*   **XmlNode**: A wrapper message using a `oneof` construct to contain either an `XmlElement` or a raw `string` text node [src/main/proto/Resources.proto:222-230]().
*   **XmlElement**: Represents an XML tag, containing a list of `XmlNamespace` declarations, a namespace URI, the tag name, a list of `XmlAttribute` messages, and a list of child `XmlNode` objects [src/main/proto/Resources.proto:233-248]().
*   **XmlAttribute**: Represents a key-value pair. It includes the `resource_id` (0xPPTTEEEE) and a `compiled_item` for typed data [src/main/proto/Resources.proto:260-279]().

**Data Relationship Diagram**

```mermaid
classDiagram
    class XmlNode {
        +oneof node
        +XmlElement element
        +String text
        +SourcePosition source
    }
    class XmlElement {
        +List~XmlNamespace~ namespace_declaration
        +String namespace_uri
        +String name
        +List~XmlAttribute~ attribute
        +List~XmlNode~ child
    }
    class XmlAttribute {
        +String namespace_uri
        +String name
        +String value
        +uint32 resource_id
        +Item compiled_item
    }
    XmlNode *-- XmlElement
    XmlElement *-- XmlAttribute
    XmlElement *-- XmlNode : children
```
**Sources:** [src/main/proto/Resources.proto:222-279]()

### XML Generation and Namespace Scoping

The conversion from Protobuf messages to a String representation is handled by `elementToXML` [src/main/java/android/content/res/ProtobufXMLResource.java:87](). This method performs a recursive depth-first traversal of the node tree.

#### Namespace Management
Namespaces are managed using a `Stack<Map<String, String>>` to track active scopes [src/main/java/android/content/res/ProtobufXMLResource.java:79-81]().
1.  **Push**: A new scope is pushed for every `XmlElement`, inheriting the parent's mappings [src/main/java/android/content/res/ProtobufXMLResource.java:97-98]().
2.  **Declare**: New `xmlns` declarations are appended to the tag only if the URI is not already present in the current scope [src/main/java/android/content/res/ProtobufXMLResource.java:109-124]().
3.  **Resolve**: The `getPrefix` helper resolves URIs to prefixes for both elements and attributes [src/main/java/android/content/res/ProtobufXMLResource.java:101-133]().
4.  **Pop**: The scope is popped once all children of the element are processed [src/main/java/android/content/res/ProtobufXMLResource.java:177]().

**Sources:** [src/main/java/android/content/res/ProtobufXMLResource.java:79-178]()

### Resource Resolution and Formatting

Attributes in Protobuf XML often contain "compiled" values rather than raw strings. The engine prioritizes these compiled items during reconstruction.

#### Resource-ID Resolution
If an attribute's `Item` is a `Reference`, the engine attempts to resolve the resource ID to a human-readable name [src/main/java/android/content/res/ProtobufXMLResource.java:192-200](). If a name is unavailable, it formats the ID as `@res/0xHEX` [src/main/java/android/content/res/ProtobufXMLResource.java:206]().

#### Primitive and Dimension Formatting
The `Item` message can contain a `Primitive` type [src/main/proto/Resources.proto:290](). The engine includes specialized logic for:
*   **Dimensions**: Converts `dimension_value` integers into string representations like `12dp` or `15sp` based on unit flags [src/test/java/android/content/res/TestProtobufXMLResource.java:129-133]().
*   **Fractions**: Formats values as percentages [src/main/proto/Resources.proto:129-130]().
*   **Colors**: Formats ARGB/RGB values into hexadecimal color strings [src/main/proto/Resources.proto:133-136]().

**Sources:** [src/main/java/android/content/res/ProtobufXMLResource.java:180-210](), [src/main/proto/Resources.proto:123-146](), [src/test/java/android/content/res/TestProtobufXMLResource.java:114-137]()

---

# Page: Chunk Type System

# Chunk Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/android/content/res/chunk/AttributeType.java](src/main/java/android/content/res/chunk/AttributeType.java)
- [src/main/java/android/content/res/chunk/ChunkType.java](src/main/java/android/content/res/chunk/ChunkType.java)
- [src/main/java/android/content/res/chunk/PoolItem.java](src/main/java/android/content/res/chunk/PoolItem.java)
- [src/main/java/android/content/res/chunk/sections/ChunkSection.java](src/main/java/android/content/res/chunk/sections/ChunkSection.java)
- [src/main/java/android/content/res/chunk/sections/GenericChunkSection.java](src/main/java/android/content/res/chunk/sections/GenericChunkSection.java)
- [src/main/java/android/content/res/chunk/types/Buffer.java](src/main/java/android/content/res/chunk/types/Buffer.java)
- [src/main/java/android/content/res/chunk/types/Chunk.java](src/main/java/android/content/res/chunk/types/Chunk.java)
- [src/main/java/android/content/res/chunk/types/GenericChunk.java](src/main/java/android/content/res/chunk/types/GenericChunk.java)

</details>



The Chunk Type System is the foundational data model for the Android Binary XML (AXML) format. Every component of an AXML file, from the global header to individual XML tags, is represented as a "Chunk." This system provides a unified interface for reading, writing, and transforming these binary structures into human-readable XML.

## Chunk Interface and Contract

The `Chunk` interface defines the core lifecycle and capabilities of any binary component within the AXML stream. All concrete implementations must adhere to this contract to ensure compatibility with the parsing pipeline.

### Core Contract Methods
*   `readHeader(IntReader reader)`: Responsible for consuming the specific header data for the chunk type [src/main/java/android/content/res/chunk/types/Chunk.java:39-39]().
*   `getChunkType()`: Returns the `ChunkType` enum associated with the instance [src/main/java/android/content/res/chunk/types/Chunk.java:44-44]().
*   `getSize()`: Returns the total size of the chunk in bytes [src/main/java/android/content/res/chunk/types/Chunk.java:49-49]().
*   `toXML(...)`: Generates a string representation of the chunk in XML format, utilizing provided `StringSection` and `ResourceSection` for lookups [src/main/java/android/content/res/chunk/types/Chunk.java:65-65]().
*   `toBytes()`: Serializes the chunk back into its binary representation [src/main/java/android/content/res/chunk/types/Chunk.java:72-72]().

### Chunk Abstraction Hierarchy
The system uses a tiered inheritance model to minimize boilerplate code for common binary structures.

**Chunk Logic Flow**
```mermaid
graph TD
    "Chunk[Interface]" --> "GenericChunk[Abstract]"
    "GenericChunk[Abstract]" --> "GenericChunkSection[Abstract]"
    "GenericChunk[Abstract]" --> "AXMLHeader"
    "GenericChunk[Abstract]" --> "StartTag"
    "GenericChunkSection[Abstract]" --> "StringSection"
    "GenericChunkSection[Abstract]" --> "ResourceSection"
    
    subgraph "Base Implementation"
        "GenericChunk[Abstract]"
    end

    subgraph "Section Implementation"
        "GenericChunkSection[Abstract]"
    end
```
Sources: [src/main/java/android/content/res/chunk/types/Chunk.java:31-74](), [src/main/java/android/content/res/chunk/types/GenericChunk.java:30-30](), [src/main/java/android/content/res/chunk/sections/GenericChunkSection.java:30-30]()

---

## Base Class Implementations

### GenericChunk
The `GenericChunk` class handles the common tasks required by nearly all AXML chunks. Upon instantiation, it automatically captures the chunk's start position and reads the 4-byte size field [src/main/java/android/content/res/chunk/types/GenericChunk.java:37-47](). It also provides a standard implementation for `toBytes()` that writes the 8-byte header (Type + Size) in Little Endian order [src/main/java/android/content/res/chunk/types/GenericChunk.java:92-97]().

### GenericChunkSection
For complex chunks that contain internal structures (like the String Pool or Resource ID map), `GenericChunkSection` extends `GenericChunk`. It introduces a two-phase reading process:
1.  **Header Read**: Handled by the `GenericChunk` constructor.
2.  **Section Read**: Invokes `readSection(IntReader reader)` to consume the body of the chunk [src/main/java/android/content/res/chunk/sections/GenericChunkSection.java:36-36]().
3.  **Padding Handling**: It ensures the `IntReader` is correctly aligned by skipping any remaining bytes defined by the chunk size [src/main/java/android/content/res/chunk/sections/GenericChunkSection.java:38-38]().

Sources: [src/main/java/android/content/res/chunk/types/GenericChunk.java:30-98](), [src/main/java/android/content/res/chunk/sections/GenericChunkSection.java:30-45]()

---

## Chunk Types and Magic Numbers

The `ChunkType` enum maps binary magic numbers (4-byte integers) to their logical chunk identities. These identifiers are used by the `ChunkUtil` factory to determine which class to instantiate during parsing.

| Enum Constant | Hex Magic Number | Description |
| :--- | :--- | :--- |
| `AXML_HEADER` | `0x00080003` | The main file header for binary XML. |
| `STRING_SECTION` | `0x001C0001` | The global string pool. |
| `RESOURCE_SECTION` | `0x00080180` | The resource ID mapping section. |
| `START_NAMESPACE` | `0x00100100` | Start of a namespace scope (e.g., xmlns:android). |
| `END_NAMESPACE` | `0x00100101` | End of a namespace scope. |
| `START_TAG` | `0x00100102` | Start of an XML element. |
| `END_TAG` | `0x00100103` | End of an XML element. |
| `TEXT_TAG` | `0x00100104` | Raw text content within an element. |
| `BUFFER` | `0x00000000` | Faked type used for padding or empty space [src/main/java/android/content/res/chunk/types/Buffer.java:58-59](). |

Sources: [src/main/java/android/content/res/chunk/ChunkType.java:23-89]()

---

## Attribute Type System

Attributes within a `START_TAG` chunk use a specific typing system to define how their 4-byte data field should be interpreted. The `AttributeType` enum defines these constants, which appear in the binary as part of the 20-byte attribute structure.

**Attribute Data Mapping**
```mermaid
graph LR
    "Attribute[BinaryStructure]" --> "TypeID[int]"
    "TypeID[int]" -- "0x03000008" --> "STRING[AttributeType]"
    "TypeID[int]" -- "0x10000008" --> "INT[AttributeType]"
    "TypeID[int]" -- "0x01000008" --> "RESOURCE[AttributeType]"
    "TypeID[int]" -- "0x12000008" --> "BOOLEAN[AttributeType]"
    "TypeID[int]" -- "0x05000008" --> "DIMEN[AttributeType]"
    "TypeID[int]" -- "0x04000008" --> "FLOAT[AttributeType]"
```

### Supported Attribute Types
*   **STRING**: Reference to an index in the `StringSection` [src/main/java/android/content/res/chunk/AttributeType.java:25-30]().
*   **INT / BOOLEAN / FLAGS**: Raw integer values or bitmasks [src/main/java/android/content/res/chunk/AttributeType.java:31-48]().
*   **RESOURCE**: Reference to an index in the `ResourceSection` [src/main/java/android/content/res/chunk/AttributeType.java:37-42]().
*   **DIMEN / FRACTION**: Complex units (e.g., "16dp") [src/main/java/android/content/res/chunk/AttributeType.java:55-66]().
*   **COLOR**: Hexadecimal color values [src/main/java/android/content/res/chunk/AttributeType.java:79-90]().

Sources: [src/main/java/android/content/res/chunk/AttributeType.java:23-94]()

---

## Supporting Structures

### PoolItem
Used primarily within the `StringSection`, the `PoolItem` is a simple POJO that pairs a string's raw data with its byte offset within the pool [src/main/java/android/content/res/chunk/PoolItem.java:23-30](). This allows the parser to maintain the original order of strings while providing easy lookup by index.

### Buffer Chunk
The `Buffer` class is a specialized implementation of `Chunk` used to handle null-padding or unrecognized empty space in the binary stream [src/main/java/android/content/res/chunk/types/Buffer.java:35-37](). It has a fixed size of 4 bytes and returns a zeroed-out byte array when serialized [src/main/java/android/content/res/chunk/types/Buffer.java:67-92]().

Sources: [src/main/java/android/content/res/chunk/PoolItem.java:23-43](), [src/main/java/android/content/res/chunk/types/Buffer.java:35-93]()

---

# Page: Chunk Types: Sections and Tags

# Chunk Types: Sections and Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/android/content/res/chunk/sections/ResourceSection.java](src/main/java/android/content/res/chunk/sections/ResourceSection.java)
- [src/main/java/android/content/res/chunk/sections/StringSection.java](src/main/java/android/content/res/chunk/sections/StringSection.java)
- [src/main/java/android/content/res/chunk/types/EndTag.java](src/main/java/android/content/res/chunk/types/EndTag.java)
- [src/main/java/android/content/res/chunk/types/StartTag.java](src/main/java/android/content/res/chunk/types/StartTag.java)

</details>



This page provides a high-level overview of the concrete chunk implementations within the AXML binary format. The AXML format is composed of a series of chunks, which are broadly categorized into **Global Sections** (metadata pools used for lookup) and **Tag Chunks** (the structural elements of the XML tree).

## Structural Overview

The relationship between the binary file and the code entities is defined by how `GenericChunk` is extended to handle specific data structures.

### Data Mapping: Binary Chunks to Code Entities
The following diagram maps the AXML binary structure to the corresponding Java classes responsible for their lifecycle.

"AXML Binary to Code Mapping"
```mermaid
graph TD
    subgraph "Binary Stream"
        B_Header["AXML Header"]
        B_StringPool["String Pool Chunk"]
        B_ResMap["Resource Map Chunk"]
        B_Tags["XML Tag Chunks"]
    end

    subgraph "Code Entity Space"
        C_Header["AXMLHeader"]
        C_StringSection["StringSection"]
        C_ResourceSection["ResourceSection"]
        C_TagBase["GenericChunk"]
        
        C_StartTag["StartTag"]
        C_EndTag["EndTag"]
        C_NS["NameSpace"]
    end

    B_Header --> C_Header
    B_StringPool --> C_StringSection
    B_ResMap --> C_ResourceSection
    B_Tags --> C_TagBase
    
    C_TagBase --> C_StartTag
    C_TagBase --> C_EndTag
    C_TagBase --> C_NS
```
Sources: [src/main/java/android/content/res/chunk/sections/StringSection.java:30-30](), [src/main/java/android/content/res/chunk/sections/ResourceSection.java:33-33](), [src/main/java/android/content/res/chunk/types/StartTag.java:35-35](), [src/main/java/android/content/res/chunk/types/EndTag.java:33-33]()

---

## Global Sections

Global sections appear at the beginning of the AXML file and provide a centralized repository of data that individual tags reference via integer indices. This deduplication is central to the AXML format's efficiency.

### String Pool Section
The `StringSection` handles the `RES_STRING_POOL_TYPE` chunk. It manages a pool of strings that can be encoded in either UTF-8 or UTF-16 [src/main/java/android/content/res/chunk/sections/StringSection.java:34-36](). It is responsible for:
*   **Decoding**: Reading strings based on offsets, including handling out-of-order offset tables [src/main/java/android/content/res/chunk/sections/StringSection.java:94-104]().
*   **Indexing**: Providing `getStringIndex` and `getString` methods for tags to resolve their names and attributes [src/main/java/android/content/res/chunk/sections/StringSection.java:142-171]().

### Resource Section
The `ResourceSection` handles the `RES_XML_RESOURCE_MAP_TYPE` chunk. It contains an array of 32-bit integers representing Android Resource IDs [src/main/java/android/content/res/chunk/sections/ResourceSection.java:36-36](). These IDs map to the attributes found in the `StartTag` chunks, allowing tools to resolve attribute names (like `android:name`) to their platform-defined IDs.

For details on implementation and pool item handling, see **[String Pool and Resource Sections](#3.1)**.

Sources: [src/main/java/android/content/res/chunk/sections/StringSection.java:16-171](), [src/main/java/android/content/res/chunk/sections/ResourceSection.java:16-82]()

---

## Tag Chunk Types

Tag chunks represent the actual XML elements and their hierarchy. Unlike sections, which are read in two phases, tag chunks are typically consumed sequentially to build the XML tree.

### XML Structure Chunks
The following classes represent the primary nodes of the XML document:
*   **`StartTag`**: Represents the opening of an XML element. It contains a list of `Attribute` objects and metadata such as the line number and namespace URI [src/main/java/android/content/res/chunk/types/StartTag.java:37-44]().
*   **`EndTag`**: Represents the closing of an XML element [src/main/java/android/content/res/chunk/types/EndTag.java:33-33]().
*   **`NameSpace`**: Handles both `START_NAMESPACE` and `END_NAMESPACE` chunks, defining the prefix and URI scope for elements.
*   **`TextTag`**: Represents raw text content between XML tags.

### Attributes
Attributes are not independent chunks but are 20-byte structures embedded within a `StartTag` [src/main/java/android/content/res/chunk/types/StartTag.java:81-81](). They contain references to the `StringSection` for their name and value, as well as typed data (e.g., integers, booleans, or dimensions).

### Tag Interaction and Layout
"Tag Chunk Data Flow"
```mermaid
graph LR
    subgraph "StartTag Processing"
        ST["StartTag.readHeader()"]
        ATTR["Attribute.read()"]
        MANGLE["fixMangle()"]
    end

    subgraph "Resource Resolution"
        SS["StringSection.getString()"]
        RS["ResourceSection.getResourceID()"]
    end

    ST --> ATTR
    ATTR --> SS
    ST --> MANGLE
    MANGLE --> SS
```

For details on attribute structures, mangled tag recovery (`fixMangle`), and namespace scoping, see **[Tag Chunk Types: StartTag, EndTag, NameSpace, TextTag](#3.2)**.

Sources: [src/main/java/android/content/res/chunk/types/StartTag.java:58-73](), [src/main/java/android/content/res/chunk/types/StartTag.java:110-125](), [src/main/java/android/content/res/chunk/types/EndTag.java:52-57]()

---

# Page: String Pool and Resource Sections

# String Pool and Resource Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/android/content/res/chunk/AttributeType.java](src/main/java/android/content/res/chunk/AttributeType.java)
- [src/main/java/android/content/res/chunk/ChunkType.java](src/main/java/android/content/res/chunk/ChunkType.java)
- [src/main/java/android/content/res/chunk/PoolItem.java](src/main/java/android/content/res/chunk/PoolItem.java)
- [src/main/java/android/content/res/chunk/sections/ChunkSection.java](src/main/java/android/content/res/chunk/sections/ChunkSection.java)
- [src/main/java/android/content/res/chunk/sections/ResourceSection.java](src/main/java/android/content/res/chunk/sections/ResourceSection.java)
- [src/main/java/android/content/res/chunk/sections/StringSection.java](src/main/java/android/content/res/chunk/sections/StringSection.java)

</details>



This page provides a detailed technical analysis of the `StringSection` and `ResourceSection` within the AXML format. These sections serve as centralized repositories for data—strings and resource IDs—which are subsequently referenced by index throughout the rest of the binary XML structure.

### StringSection

The `StringSection` (identified by `ChunkType.STRING_SECTION` or `0x001C0001`) is a specialized chunk that stores all string literals used in the XML, including tag names, attribute names, and attribute values. It supports both UTF-8 and UTF-16 encodings and handles potential obfuscation where string data might be stored out-of-order relative to their offset table.

#### Data Structure and Flags
The section begins with a header containing metadata about the pool:
*   **stringChunkCount**: Total number of strings in the pool [src/main/java/android/content/res/chunk/sections/StringSection.java:54]().
*   **styleChunkCount**: Total number of style spans (used for rich text) [src/main/java/android/content/res/chunk/sections/StringSection.java:55]().
*   **stringChunkFlags**: Flags indicating the encoding. Specifically, `UTF8_FLAG` (0x100) determines if the pool uses UTF-8 or UTF-16 [src/main/java/android/content/res/chunk/sections/StringSection.java:35,56]().

#### PoolItem and Out-of-Order Handling
Individual strings are managed via the `PoolItem` class, which pairs an integer offset with the actual string data [src/main/java/android/content/res/chunk/PoolItem.java:23-30](). 

A critical feature of the `StringSection` is its ability to handle "out-of-order" pools. While the offset table is usually sequential, some AXML generators (or obfuscators) may write string data in a different order than they appear in the offset array. The `readPool` method handles this by:
1.  Creating a list of indices [src/main/java/android/content/res/chunk/sections/StringSection.java:88-91]().
2.  Sorting those indices based on the values in the offset table [src/main/java/android/content/res/chunk/sections/StringSection.java:94]().
3.  Seeking through the `IntReader` to the `targetOffset` for each string [src/main/java/android/content/res/chunk/sections/StringSection.java:107-110]().
4.  Re-assigning the read strings back to their original logical index [src/main/java/android/content/res/chunk/sections/StringSection.java:137-139]().

#### Key Functions
| Function | Description |
| :--- | :--- |
| `getString(int index)` | Retrieves a string from the pool by its index [src/main/java/android/content/res/chunk/sections/StringSection.java:165-171](). |
| `getStringIndex(String string)` | Searches the pool for a string and returns its index, or -1 if not found [src/main/java/android/content/res/chunk/sections/StringSection.java:142-152](). |
| `putStringIndex(String string)` | Adds a string to the pool if it doesn't exist and returns the index [src/main/java/android/content/res/chunk/sections/StringSection.java:154-163](). |

**Sources:** [src/main/java/android/content/res/chunk/sections/StringSection.java:30-171](), [src/main/java/android/content/res/chunk/PoolItem.java:23-43](), [src/main/java/android/content/res/chunk/ChunkType.java:45-50]()

---

### ResourceSection

The `ResourceSection` (identified by `ChunkType.RESOURCE_SECTION` or `0x00080180`) contains an array of 32-bit integers representing Android resource IDs (e.g., `0x01010003` for `android:name`). 

#### Implementation
Unlike the String Pool, the Resource Section is a simple array of integers. Its size is derived from the chunk header, and it reads `(size / 4) - 2` integers (accounting for the 8-byte chunk header) [src/main/java/android/content/res/chunk/sections/ResourceSection.java:60-63]().

#### Mapping and Reference
These IDs correspond 1-to-1 with the strings in the `StringSection` that represent attribute names. If the `StringSection` has a string "name" at index 5, and that "name" refers to `android:name`, then the `ResourceSection` will have the ID `0x01010003` at index 5.

**Sources:** [src/main/java/android/content/res/chunk/sections/ResourceSection.java:33-82](), [src/main/java/android/content/res/chunk/ChunkType.java:51-56]()

---

### Data Flow and Reference Architecture

The following diagrams illustrate how these sections are structured and how they are referenced by other components like `StartTag` and `Attribute`.

#### Logic to Entity Mapping: String Management
This diagram shows how the natural concept of "String Management" maps to specific code entities in the `android.content.res.chunk` package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["String Storage"]
        B["Offset Management"]
        C["Encoding Logic"]
    end

    subgraph "Code Entity Space"
        A --> D["StringSection (Class)"]
        B --> E["PoolItem (Class)"]
        E --> F["itemOffset (Field)"]
        C --> G["UTF8_FLAG (Field)"]
        D --> H["readPool (Method)"]
    end
```
**Sources:** [src/main/java/android/content/res/chunk/sections/StringSection.java:30-46](), [src/main/java/android/content/res/chunk/PoolItem.java:23-26]()

#### Cross-Section Reference Flow
This diagram demonstrates how a `StartTag` chunk uses indices to resolve data from both the `StringSection` and `ResourceSection`.

```mermaid
flowchart LR
    subgraph "Tag Chunk Space"
        ST["StartTag Chunk"]
        ATTR["Attribute"]
    end

    subgraph "Section Space"
        SS["StringSection"]
        RS["ResourceSection"]
    end

    ST -- "nameIndex" --> SS
    ATTR -- "nameIndex" --> SS
    ATTR -- "nameIndex" --> RS
    
    SS -- "getString(index)" --> ResultString["'android:versionCode'"]
    RS -- "getResourceID(index)" --> ResultID["0x0101021b"]
```
**Sources:** [src/main/java/android/content/res/chunk/sections/StringSection.java:165-171](), [src/main/java/android/content/res/chunk/sections/ResourceSection.java:75-77]()

### Summary Table: Section Characteristics

| Feature | StringSection | ResourceSection |
| :--- | :--- | :--- |
| **Chunk Type** | `0x001C0001` | `0x00080180` |
| **Primary Data** | `ArrayList<PoolItem>` | `ArrayList<Integer>` |
| **Encoding** | UTF-8 or UTF-16 | 32-bit Little Endian Integers |
| **Access Method** | `getString(int index)` | `getResourceID(int index)` |
| **Purpose** | De-duplication of all text strings | Mapping attributes to Android IDs |

**Sources:** [src/main/java/android/content/res/chunk/sections/StringSection.java:30-63](), [src/main/java/android/content/res/chunk/sections/ResourceSection.java:33-77](), [src/main/java/android/content/res/chunk/ChunkType.java:45-56]()

---

# Page: Tag Chunk Types: StartTag, EndTag, NameSpace, TextTag

# Tag Chunk Types: StartTag, EndTag, NameSpace, TextTag

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/android/content/res/chunk/types/Attribute.java](src/main/java/android/content/res/chunk/types/Attribute.java)
- [src/main/java/android/content/res/chunk/types/EndTag.java](src/main/java/android/content/res/chunk/types/EndTag.java)
- [src/main/java/android/content/res/chunk/types/NameSpace.java](src/main/java/android/content/res/chunk/types/NameSpace.java)
- [src/main/java/android/content/res/chunk/types/StartTag.java](src/main/java/android/content/res/chunk/types/StartTag.java)
- [src/main/java/android/content/res/chunk/types/TextTag.java](src/main/java/android/content/res/chunk/types/TextTag.java)

</details>



This page details the concrete implementations of the AXML tag chunks. These chunks represent the logical structure of an Android XML document, including elements, attributes, namespaces, and text content. Each chunk type extends `GenericChunk` and implements the `Chunk` interface to handle binary reading, XML reconstruction, and binary serialization.

## Chunk Hierarchy and Data Flow

The tag chunks are processed sequentially after the `StringSection` and `ResourceSection` have been loaded. They rely on these sections to resolve integer indices into human-readable strings and resource IDs.

### Natural Language to Code Entity Mapping

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Element Start** | `StartTag` [src/main/java/android/content/res/chunk/types/StartTag.java:35-35]() | Represents `<tag ...>` and contains attributes. |
| **Element End** | `EndTag` [src/main/java/android/content/res/chunk/types/EndTag.java:33-33]() | Represents `</tag>`. |
| **Namespace Scope** | `NameSpace` [src/main/java/android/content/res/chunk/types/NameSpace.java:33-33]() | Handles `xmlns:prefix="uri"`. |
| **Raw Text** | `TextTag` [src/main/java/android/content/res/chunk/types/TextTag.java:33-33]() | Represents text content within elements. |
| **Metadata Pair** | `Attribute` [src/main/java/android/content/res/chunk/types/Attribute.java:34-34]() | Key-value pairs attached to `StartTag`. |

### Logic Flow for Tag Reconstruction

```mermaid
graph TD
    "IntReader" -->|"readHeader()"| "StartTag"
    "StartTag" -->|"new Attribute(reader)"| "Attribute"
    "StartTag" -->|"toXML()"| "StringSection"
    "Attribute" -->|"toXML()"| "NameSpaceList"
    "NameSpace" -->|"isStart()"| "XML Output"
    
    subgraph "Chunk Logic"
        "StartTag"
        "EndTag"
        "NameSpace"
        "TextTag"
    end
    
    subgraph "Support Entities"
        "Attribute"
        "AttributeType"
    end
```
**Sources:** [src/main/java/android/content/res/chunk/types/StartTag.java:67-73](), [src/main/java/android/content/res/chunk/types/Attribute.java:133-143](), [src/main/java/android/content/res/chunk/types/NameSpace.java:87-93]()

---

## StartTag and Mangled Tag Recovery

The `StartTag` is the most complex tag chunk, containing a variable number of `Attribute` objects. It also includes logic to detect and repair "mangled" manifests—a common obfuscation technique where the tag name index points to an empty string.

### Structure and Layout
A `StartTag` consists of a 36-byte static header (including the generic chunk header) followed by a dynamic array of 20-byte `Attribute` structures.

*   **Header Fields:** `lineNumber`, `commentIndex`, `namespaceUri`, `name`, `flags`, `attributeCount`, `classAttribute` [src/main/java/android/content/res/chunk/types/StartTag.java:59-65]().
*   **Attributes:** Stored in an `ArrayList<Attribute>` [src/main/java/android/content/res/chunk/types/StartTag.java:67-72]().

### Key Functions
*   **`fixMangle(StringSection)`**: If a tag name is empty, this function iterates through attributes. If it finds a `protectionLevel` attribute, it guesses the tag is `uses-permission` and updates the name index accordingly [src/main/java/android/content/res/chunk/types/StartTag.java:110-125]().
*   **`insertOrReplaceAttribute(Attribute)`**: Allows programmatic modification of the AXML by replacing an existing attribute with the same name index or adding a new one [src/main/java/android/content/res/chunk/types/StartTag.java:88-98]().
*   **`toBytes()`**: Reconstructs the binary representation, calculating total size based on `(9 * 4) + (attributeCount * 20)` [src/main/java/android/content/res/chunk/types/StartTag.java:80-82](), [src/main/java/android/content/res/chunk/types/StartTag.java:159-192]().

**Sources:** [src/main/java/android/content/res/chunk/types/StartTag.java:35-193]()

---

## Attribute Structure

The `Attribute` class represents a single XML attribute. Unlike other tags, it does not extend `GenericChunk` as it does not have its own chunk header; it is a sub-structure of `StartTag`.

### The 20-Byte Layout
Each attribute is exactly 20 bytes in the binary format:

| Offset | Field | Type | Description |
| :--- | :--- | :--- | :--- |
| 0 | `uri` | int | Index in StringPool for the namespace URI. |
| 4 | `name` | int | Index in StringPool for the attribute name. |
| 8 | `stringData` | int | Index in StringPool for the raw string value (if applicable). |
| 12 | `attributeType` | int | The type of data (matches `AttributeType` enum). |
| 16 | `data` | int | The actual value or resource ID. |

**Sources:** [src/main/java/android/content/res/chunk/types/Attribute.java:75-86](), [src/main/java/android/content/res/chunk/types/Attribute.java:197-206]()

### AttributeType Handling
The `toXML` method uses the `attributeType` to determine how to format the `data` field:
*   **`STRING`**: Resolves `stringData` index via `StringSection` [src/main/java/android/content/res/chunk/types/Attribute.java:149-150]().
*   **`RESOURCE`**: Formats as `@HEX_VALUE` [src/main/java/android/content/res/chunk/types/Attribute.java:153-155]().
*   **`BOOLEAN`**: Converts `-1` to `true` and `0` to `false` [src/main/java/android/content/res/chunk/types/Attribute.java:156-164]().
*   **`FLAGS`**: Specifically handles permission flags using `getProtectionString` [src/main/java/android/content/res/chunk/types/Attribute.java:165-167]().

---

## NameSpace Chunk

`NameSpace` chunks define the boundaries of XML namespaces. They come in two types defined by `ChunkType`: `START_NAMESPACE` and `END_NAMESPACE`.

*   **`isStart()`**: Returns true if the chunk type is `START_NAMESPACE` [src/main/java/android/content/res/chunk/types/NameSpace.java:60-62]().
*   **XML Output**: Only `START_NAMESPACE` chunks produce output in `toXML`, formatted as `xmlns:prefix="uri"` [src/main/java/android/content/res/chunk/types/NameSpace.java:87-93]().
*   **Fields**: Contains `prefix` and `uri` string indices [src/main/java/android/content/res/chunk/types/NameSpace.java:53-54]().

**Sources:** [src/main/java/android/content/res/chunk/types/NameSpace.java:33-118]()

---

## EndTag and TextTag

### EndTag
A simple chunk signaling the end of an element. It contains a `name` index and `namespaceUri` [src/main/java/android/content/res/chunk/types/EndTag.java:53-56](). Like `StartTag`, it includes `isMangled` detection to ensure consistency during reconstruction [src/main/java/android/content/res/chunk/types/EndTag.java:59-63]().

### TextTag
Used for CDATA or text nodes within XML elements. 
*   **Fields**: `name`, `rawValue`, and `typedValue` [src/main/java/android/content/res/chunk/types/TextTag.java:55-57]().
*   **`toXML()`**: Currently returns the string associated with the `name` index, indented to the appropriate level [src/main/java/android/content/res/chunk/types/TextTag.java:67-73]().

**Sources:** [src/main/java/android/content/res/chunk/types/EndTag.java:33-108](), [src/main/java/android/content/res/chunk/types/TextTag.java:33-100]()

---

## Technical Summary of Binary Layouts

```mermaid
classDiagram
    class GenericChunk {
        <<abstract>>
        #chunkType
        #headerSize
        #chunkSize
    }
    class StartTag {
        -lineNumber
        -attributeCount
        -attributes List~Attribute~
        +fixMangle()
    }
    class NameSpace {
        -prefix
        -uri
        +isStart()
    }
    class Attribute {
        -uri
        -name
        -attributeType
        -data
        +toXML()
    }
    GenericChunk <|-- StartTag
    GenericChunk <|-- NameSpace
    StartTag *-- Attribute
```
**Sources:** [src/main/java/android/content/res/chunk/types/StartTag.java:35-44](), [src/main/java/android/content/res/chunk/types/NameSpace.java:33-39](), [src/main/java/android/content/res/chunk/types/Attribute.java:46-51]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/android/content/res/TestAXMLResource.java](src/test/java/android/content/res/TestAXMLResource.java)
- [src/test/java/android/content/res/TestIntReader.java](src/test/java/android/content/res/TestIntReader.java)
- [src/test/java/android/content/res/TestIssue8.java](src/test/java/android/content/res/TestIssue8.java)
- [src/test/java/android/content/res/chunk/types/GenericChunkTest.java](src/test/java/android/content/res/chunk/types/GenericChunkTest.java)
- [src/test/resources/large_from_malware.xml](src/test/resources/large_from_malware.xml)
- [src/test/resources/qihoo_jiagu_issue8.xml](src/test/resources/qihoo_jiagu_issue8.xml)
- [src/test/resources/test.xml](src/test/resources/test.xml)

</details>



The AXMLPrinter test suite is designed to ensure the integrity of the Android Binary XML parsing and reconstruction pipeline. The strategy combines high-level functional tests using real-world binary fixtures with granular unit tests for individual chunk types and low-level byte utilities.

## Test Strategy Overview

The testing architecture is divided into three primary layers to ensure both broad coverage and specific component reliability.

| Layer | Purpose | Key Components |
| :--- | :--- | :--- |
| **Functional Tests** | End-to-end validation of the `AXMLResource` lifecycle (Read -> Print -> Write -> Re-read). | `TestAXMLResource`, `TestIssue8`, `TestProtobufXMLResource` |
| **Unit Tests** | Validation of individual `Chunk` implementations and the `IntReader` byte-stream logic. | `GenericChunkTest`, `AttributeTest`, `StringSectionTest` |
| **Resource Fixtures** | Binary `.xml` files representing various AXML formats and obfuscation techniques. | `test.xml`, `large_from_malware.xml`, `qihoo_jiagu_issue8.xml` |

### Code Coverage
Coverage is monitored via **JaCoCo**, ensuring that all logic paths within the chunk parsing and XML generation are exercised. The build system is configured to fail or alert if coverage metrics for core parsing logic drop below established thresholds.

---

## Functional and Integration Testing

Functional tests focus on the `AXMLResource` class, which acts as the primary entry point for the library. These tests verify that the library can handle legacy files, large malware-derived manifests, and modern Protobuf-encoded manifests used in Android App Bundles.

*   **Round-Trip Integrity**: Tests verify that attributes can be injected into a binary manifest and successfully written back to a file without corrupting the structure [src/test/java/android/content/res/TestAXMLResource.java:103-129]().
*   **XML Validation**: Output from `toXML()` is parsed using standard `DocumentBuilderFactory` to ensure the generated string is well-formed and contains expected Android namespace values [src/test/java/android/content/res/TestAXMLResource.java:62-80]().
*   **Edge Case Handling**: Specific tests address historical bugs, such as Qihoo Jiagu obfuscation tricks that previously broke parsing tools [src/test/java/android/content/res/TestIssue8.java:30-31]().

For detailed implementation details and a list of all test fixtures, see **[Functional and Integration Tests](#4.1)**.

---

## Chunk Unit Testing

Unit tests target the internal components of the AXML structure. Because many chunk types depend on the state of others (e.g., `StartTag` needs a `StringSection`), these tests utilize **Mockito** to isolate logic.

*   **Byte Accuracy**: Tests like `GenericChunkTest` verify that the `toBytes()` method correctly reconstructs the binary header and size fields [src/test/java/android/content/res/chunk/types/GenericChunkTest.java:79-93]().
*   **Byte Stream Logic**: `TestIntReader` ensures that the `IntReader` correctly handles both Big-Endian and Little-Endian data, which is critical for cross-platform reliability [src/test/java/android/content/res/TestIntReader.java:117-140]().
*   **Mocking Requirements**: Due to the package-private nature of some internal structures, these tests require specific JVM flags (`--add-opens`) to allow Mockito to interact with protected members.

For details on individual chunk test cases and mocking configurations, see **[Chunk Unit Tests](#4.2)**.

---

## Testing Architecture Diagram

The following diagram illustrates how the test suites interact with the core library entities.

### Test Entity Mapping
"The Testing Pipeline"
```mermaid
graph TD
    subgraph "Test Suite Space"
        T_AXML["TestAXMLResource"]
        T_Issue8["TestIssue8"]
        T_IntR["TestIntReader"]
        T_GenC["GenericChunkTest"]
    end

    subgraph "Code Entity Space"
        C_AXML["AXMLResource"]
        C_IntR["IntReader"]
        C_Chunk["GenericChunk"]
        C_Attr["Attribute"]
    end

    subgraph "Resource Space"
        R_Malware["large_from_malware.xml"]
        R_Qihoo["qihoo_jiagu_issue8.xml"]
    end

    T_AXML -- "validates" --> C_AXML
    T_AXML -- "consumes" --> R_Malware
    T_Issue8 -- "reproduces bug with" --> R_Qihoo
    T_IntR -- "mocks" --> C_IntR
    T_GenC -- "extends & tests" --> C_Chunk
    C_AXML -- "uses" --> C_IntR
    C_AXML -- "contains" --> C_Chunk
```
**Sources:** [src/test/java/android/content/res/TestAXMLResource.java:33-35](), [src/test/java/android/content/res/TestIssue8.java:30-32](), [src/test/java/android/content/res/TestIntReader.java:27-32](), [src/test/java/android/content/res/chunk/types/GenericChunkTest.java:39-43]()

---

## Test Execution and Tools

The project uses the JUnit 5 platform for execution. The relationship between the test classes and the underlying system components is mapped below:

### Component Testing Matrix

| Test Class | Target Component | Method Coverage |
| :--- | :--- | :--- |
| `TestIntReader` | `IntReader` | `readInt`, `readShort`, `skip`, `close` |
| `GenericChunkTest` | `GenericChunk` | `toBytes`, `getSize`, `readHeader` |
| `TestAXMLResource` | `AXMLResource` | `read`, `write`, `toXML`, `injectApplicationAttribute` |

### System Interaction Diagram
"Data Flow from Fixture to Assertion"
```mermaid
sequenceDiagram
    participant F as Test Fixture (AXML)
    participant R as IntReader
    participant C as Chunk (StartTag/Attribute)
    participant A as AXMLResource
    participant T as JUnit 5 Test

    T->>A: new AXMLResource(inputStream)
    A->>R: new IntReader(inputStream)
    A->>C: read(IntReader)
    C-->>A: Chunk Object
    A-->>T: AXMLResource Object
    T->>A: toXML()
    A-->>T: String (XML)
    T->>T: assertEquals(expected, actual)
```
**Sources:** [src/test/java/android/content/res/TestAXMLResource.java:53-59](), [src/test/java/android/content/res/TestIntReader.java:62-69](), [src/test/java/android/content/res/chunk/types/GenericChunkTest.java:68-77]()

---

**Next Steps:**
*   For details on functional test cases and resource files, see **[Functional and Integration Tests](#4.1)**.
*   For details on unit testing individual chunks with Mockito, see **[Chunk Unit Tests](#4.2)**.

---

# Page: Functional and Integration Tests

# Functional and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/android/content/res/IntReader.java](src/main/java/android/content/res/IntReader.java)
- [src/main/java/android/content/res/ProtobufXMLResource.java](src/main/java/android/content/res/ProtobufXMLResource.java)
- [src/test/java/android/content/res/TestAXMLResource.java](src/test/java/android/content/res/TestAXMLResource.java)
- [src/test/java/android/content/res/TestChunkUtil.java](src/test/java/android/content/res/TestChunkUtil.java)
- [src/test/java/android/content/res/TestIntReader.java](src/test/java/android/content/res/TestIntReader.java)
- [src/test/java/android/content/res/TestIssue8.java](src/test/java/android/content/res/TestIssue8.java)
- [src/test/java/android/content/res/TestProtobufXMLResource.java](src/test/java/android/content/res/TestProtobufXMLResource.java)
- [src/test/java/android/content/res/chunk/types/GenericChunkTest.java](src/test/java/android/content/res/chunk/types/GenericChunkTest.java)
- [src/test/resources/large_from_malware.xml](src/test/resources/large_from_malware.xml)
- [src/test/resources/qihoo_jiagu_issue8.xml](src/test/resources/qihoo_jiagu_issue8.xml)
- [src/test/resources/test.xml](src/test/resources/test.xml)
- [src/test/resources/test1.xml](src/test/resources/test1.xml)
- [src/test/resources/test2.xml](src/test/resources/test2.xml)
- [src/test/resources/test3.xml](src/test/resources/test3.xml)

</details>



The testing suite for AXMLPrinter ensures the reliability of the parsing pipeline across various Android Binary XML (AXML) versions, obfuscation techniques, and the modern Protobuf-based format used in Android App Bundles. These tests validate the full lifecycle of a resource: reading raw bytes, internal representation as chunks, XML reconstruction, and binary re-serialization.

## AXMLResource Integration Lifecycle

The `TestAXMLResource` class serves as the primary integration test for the standard AXML parsing path. It validates the `AXMLResource` class's ability to handle complex manifests, including those from malware samples designed to break standard tools.

### Key Test Scenarios
*   **Round-Trip Verification**: Tests the ability to read a binary file, modify it by injecting attributes, and write it back to a new binary file. The re-written file is then re-read to ensure data integrity [src/test/java/android/content/res/TestAXMLResource.java:103-129]().
*   **XML Reconstruction**: Validates that `toXML()` produces a valid, parsable XML string by using a `DocumentBuilderFactory` to verify structural correctness and attribute values like `package` and `versionCode` [src/test/java/android/content/res/TestAXMLResource.java:62-80]().
*   **Application Attribute Injection**: Specifically tests `injectApplicationAttribute(Attribute)`, ensuring that new metadata can be programmatically added to the `<application>` tag [src/test/java/android/content/res/TestAXMLResource.java:83-101]().

### Data Flow: Binary to XML Integration
The following diagram maps the test execution flow to the internal code entities.

**AXML Integration Test Flow**
```mermaid
graph TD
    subgraph "Test Space (TestAXMLResource)"
        A["large_from_malware.xml"] --> B["AXMLResource.read(InputStream)"]
        B --> C["AXMLResource.toXML()"]
        C --> D["DocumentBuilder.parse()"]
        D --> E["assertEquals(package, ...)"]
    end

    subgraph "Code Entity Space (android.content.res)"
        B --> F["IntReader"]
        F --> G["ChunkUtil.createChunk"]
        G --> H["StringSection"]
        G --> I["ResourceSection"]
        G --> J["StartTag / EndTag"]
        J --> K["Attribute"]
    end

    subgraph "Modification Space"
        L["Attribute(name, type, ...)"] --> M["AXMLResource.injectApplicationAttribute"]
        M --> N["AXMLResource.write(OutputStream)"]
    end
```
Sources: [src/test/java/android/content/res/TestAXMLResource.java:24-131](), [src/main/java/android/content/res/IntReader.java:30-44]()

## Specialized Integration Tests

### Qihoo Jiagu Obfuscation (TestIssue8)
`TestIssue8` targets a specific real-world edge case involving the Qihoo Jiagu protector. These manifests often contain mangled tags or unusual offsets intended to crash parsers. The test ensures that `AXMLResource` can successfully print and reconstruct XML from these obfuscated files [src/test/java/android/content/res/TestIssue8.java:24-117]().

### Protobuf XML Validation (TestProtobufXMLResource)
The `TestProtobufXMLResource` class validates the `ProtobufXMLResource` engine, which handles the AAB (Android App Bundle) format.

*   **Format Detection**: Tests `isProtobufFormat(byte[])` to ensure the engine correctly identifies Protobuf magic bytes (0x0A for elements, 0x12 for text) while rejecting standard AXML magic numbers [src/test/java/android/content/res/TestProtobufXMLResource.java:23-55]().
*   **Error Handling**: Validates that the parser throws `IllegalStateException` if `toXML()` is called before `read()`, and handles invalid/truncated Protobuf streams gracefully [src/test/java/android/content/res/TestProtobufXMLResource.java:58-108]().

## Low-Level Utility Tests

### IntReader Tests
`TestIntReader` uses Mockito to simulate byte streams and verify the endianness logic in `IntReader`.

| Function | Test Case | Coverage |
| :--- | :--- | :--- |
| `readInt(int)` | `testReadIntBigEndian` | Verifies `0x0A141E28` read as Big Endian [src/test/java/android/content/res/TestIntReader.java:117-126]() |
| `readInt(int)` | `testReadIntLittleEndian` | Verifies `0x0A141E28` read as Little Endian [src/test/java/android/content/res/TestIntReader.java:129-140]() |
| `skip(int)` | `testSkips` | Verifies the stream pointer advances correctly [src/test/java/android/content/res/TestIntReader.java:78-92]() |
| `close()` | `testClose` | Ensures the underlying `InputStream` is closed [src/test/java/android/content/res/TestIntReader.java:36-39]() |

### ChunkUtil Tests
`TestChunkUtil` validates the factory pattern used to instantiate chunks based on their `ChunkType`. It mocks `IntReader` to return specific type identifiers and verifies that the correct subclass (e.g., `StringSection`, `ResourceSection`, `StartTag`) is returned [src/test/java/android/content/res/TestChunkUtil.java:33-145]().

## Binary Test Fixtures
The project includes several binary AXML files in `src/test/resources` to cover historical and structural edge cases.

| File | Purpose | Key Characteristics |
| :--- | :--- | :--- |
| `test.xml` to `test3.xml` | Legacy Regression | Original Android4ME test files [src/test/java/android/content/res/TestAXMLResource.java:30](). |
| `large_from_malware.xml` | Stress Testing | Large manifest with deep nesting and unusual attribute counts [src/test/resources/large_from_malware.xml:1](). |
| `qihoo_jiagu_issue8.xml` | Obfuscation | Specifically targets Qihoo Jiagu protected manifests [src/test/resources/qihoo_jiagu_issue8.xml:1](). |

**Code to Fixture Mapping**
```mermaid
graph LR
    subgraph "Test Classes"
        T1["TestAXMLResource"]
        T2["TestIssue8"]
        T3["TestProtobufXMLResource"]
    end

    subgraph "Resources (src/test/resources)"
        R1["test.xml"]
        R2["large_from_malware.xml"]
        R3["qihoo_jiagu_issue8.xml"]
    end

    T1 --> R1
    T1 --> R2
    T2 --> R3
```

Sources: [src/test/java/android/content/res/TestAXMLResource.java:30-34](), [src/test/java/android/content/res/TestIssue8.java:30](), [src/test/java/android/content/res/TestProtobufXMLResource.java:23-42](), [src/test/java/android/content/res/TestIntReader.java:21-141](), [src/test/java/android/content/res/TestChunkUtil.java:27-146]().

---

# Page: Chunk Unit Tests

# Chunk Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [axmlprinter.iml](axmlprinter.iml)
- [build.gradle](build.gradle)
- [src/test/java/android/content/res/TestIssue8.java](src/test/java/android/content/res/TestIssue8.java)
- [src/test/java/android/content/res/chunk/sections/ResourceSectionTest.java](src/test/java/android/content/res/chunk/sections/ResourceSectionTest.java)
- [src/test/java/android/content/res/chunk/sections/StringSectionTest.java](src/test/java/android/content/res/chunk/sections/StringSectionTest.java)
- [src/test/java/android/content/res/chunk/types/AttributeTest.java](src/test/java/android/content/res/chunk/types/AttributeTest.java)
- [src/test/java/android/content/res/chunk/types/EndTagTest.java](src/test/java/android/content/res/chunk/types/EndTagTest.java)
- [src/test/java/android/content/res/chunk/types/GenericChunkTest.java](src/test/java/android/content/res/chunk/types/GenericChunkTest.java)
- [src/test/java/android/content/res/chunk/types/NameSpaceTest.java](src/test/java/android/content/res/chunk/types/NameSpaceTest.java)
- [src/test/java/android/content/res/chunk/types/StartTagTest.java](src/test/java/android/content/res/chunk/types/StartTagTest.java)
- [src/test/java/android/content/res/chunk/types/TextTagTest.java](src/test/java/android/content/res/chunk/types/TextTagTest.java)
- [src/test/resources/qihoo_jiagu_issue8.xml](src/test/resources/qihoo_jiagu_issue8.xml)

</details>



The AXMLPrinter project employs a granular testing strategy for its binary parsing engine, focusing on individual chunk types. These unit tests ensure that every component of the Android Binary XML (AXML) format—from headers and string pools to tags and attributes—can be correctly parsed from a byte stream and serialized back into an identical byte array.

## Testing Infrastructure

The unit tests are built using **JUnit 5** and **Mockito 5**. Because the binary parsing logic often involves internal Java APIs or requires deep reflection for mocking, specific JVM configurations are necessary.

### Mockito and JUnit 5 Setup
The project uses `mockito-core` to simulate the behavior of `IntReader`, allowing tests to provide controlled byte-level input to the chunk constructors without needing actual files [build.gradle:21-22]().

### JVM --add-opens Flags
To allow Mockito to mock classes and access internals on modern JDKs (JDK 17+), the build configuration explicitly opens several `java.base` packages to the JUnit platform [build.gradle:71-77]().

```groovy
test {
    useJUnitPlatform()
    jvmArgs(
        '--add-opens', 'java.base/java.lang=ALL-UNNAMED',
        '--add-opens', 'java.base/java.io=ALL-UNNAMED',
        '--add-opens', 'java.base/java.util=ALL-UNNAMED'
    )
}
```
**Sources:** [build.gradle:18-22](), [build.gradle:71-77]()

---

## Per-Chunk Unit Tests

The following classes provide coverage for the core AXML building blocks. Most tests follow a pattern of:
1. Mocking an `IntReader` to return specific integer/byte values.
2. Instantiating the chunk under test with the mocked reader.
3. Verifying the `toBytes()` output against a hardcoded `expected` byte array.

### Tag and Attribute Tests

| Test Class | Entity Tested | Key Verifications |
| :--- | :--- | :--- |
| `AttributeTest` | `Attribute` | Validates the 20-byte attribute structure: URI, name, data, type, and value [src/test/java/android/content/res/chunk/types/AttributeTest.java:45-61](). |
| `StartTagTest` | `StartTag` | Verifies the serialization of tag headers, including line numbers, namespace references, and attribute counts [src/test/java/android/content/res/chunk/types/StartTagTest.java:49-73](). |
| `EndTagTest` | `EndTag` | Ensures end tags correctly capture the name and namespace of the closing element [src/test/java/android/content/res/chunk/types/EndTagTest.java:49-67](). |
| `NameSpaceTest` | `NameSpace` | Validates both `START_NAMESPACE` and `END_NAMESPACE` chunk types, focusing on prefix and URI indices [src/test/java/android/content/res/chunk/types/NameSpaceTest.java:49-67](). |
| `TextTagTest` | `TextTag` | Verifies CDATA/Text chunks within the XML structure [src/test/java/android/content/res/chunk/types/TextTagTest.java:49-70](). |

**Sources:** [src/test/java/android/content/res/chunk/types/AttributeTest.java:31-41](), [src/test/java/android/content/res/chunk/types/StartTagTest.java:32-46](), [src/test/java/android/content/res/chunk/types/EndTagTest.java:32-46](), [src/test/java/android/content/res/chunk/types/NameSpaceTest.java:32-46](), [src/test/java/android/content/res/chunk/types/TextTagTest.java:32-46]()

### Section and Base Class Tests

#### GenericChunkTest
This test uses a local implementation `TestChunk` to verify the base `GenericChunk` logic. It ensures that the common header (Chunk Type and Size) is correctly calculated and prepended to any chunk's payload [src/test/java/android/content/res/chunk/types/GenericChunkTest.java:39-60]().

#### StringSectionTest
Tests the complex `StringSection` (String Pool). It mocks a pool containing strings like "diff" and "tim" and verifies the offsets, lengths, and padding in the resulting byte array [src/test/java/android/content/res/chunk/sections/StringSectionTest.java:23-53]().

#### ResourceSectionTest
Verifies the `ResourceSection`, which contains an array of resource IDs. The test confirms that even if the input reader reports a different size, the `ResourceSection` correctly recalculates its size based on the actual number of resource IDs added [src/test/java/android/content/res/chunk/sections/ResourceSectionTest.java:55-66]().

**Sources:** [src/test/java/android/content/res/chunk/types/GenericChunkTest.java:68-76](), [src/test/java/android/content/res/chunk/sections/StringSectionTest.java:23-53](), [src/test/java/android/content/res/chunk/sections/ResourceSectionTest.java:35-48]()

---

## Data Flow and Mocking Architecture

The unit tests bridge the gap between raw binary data and the Java objects representing AXML chunks.

### Test Entity Association
The following diagram maps the test classes to the specific code entities and data structures they validate.

**Diagram: Unit Test to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Test Space"
        AT["AttributeTest"]
        STT["StartTagTest"]
        GST["StringSectionTest"]
        GCT["GenericChunkTest"]
    end

    subgraph "Code Entity Space"
        A["Attribute"]
        ST["StartTag"]
        SS["StringSection"]
        GC["GenericChunk"]
    end

    subgraph "Data Structure Space"
        AB["20-byte Attribute Block"]
        TH["8-byte Chunk Header"]
        SP["String Pool + Offsets"]
    end

    AT -- "validates" --> A
    A -- "maps to" --> AB
    STT -- "validates" --> ST
    ST -- "extends" --> GC
    GCT -- "validates" --> GC
    GC -- "writes" --> TH
    GST -- "validates" --> SS
    SS -- "maps to" --> SP
```
**Sources:** [src/test/java/android/content/res/chunk/types/AttributeTest.java:31](), [src/test/java/android/content/res/chunk/types/StartTagTest.java:32](), [src/test/java/android/content/res/chunk/sections/StringSectionTest.java:15](), [src/test/java/android/content/res/chunk/types/GenericChunkTest.java:36]()

### Mocking Logic for Binary Reading
The tests utilize Mockito to simulate the `IntReader`. This allows testing the `toBytes()` symmetry by providing known inputs to the constructor.

**Diagram: Mockito Data Flow**
```mermaid
sequenceDiagram
    participant T as Unit Test
    participant M as Mock IntReader
    participant C as Chunk Object (e.g., Attribute)

    T->>M: when(readInt()).thenReturn(0x35, 0x60, ...)
    T->>C: new Attribute(mockReader)
    C->>M: readInt() (URI index)
    M-->>C: 0x35
    C->>M: readInt() (Name index)
    M-->>C: 0x60
    T->>C: toBytes()
    C-->>T: byte[] (serialized data)
    T->>T: assertArrayEquals(expected, actual)
```
**Sources:** [src/test/java/android/content/res/chunk/types/AttributeTest.java:36-41](), [src/test/java/android/content/res/chunk/types/AttributeTest.java:59-60]()

---

## Specialized Issue Testing: TestIssue8

`TestIssue8` serves as a functional unit test for complex, real-world edge cases. It specifically targets obfuscated manifests (e.g., Qihoo Jiagu) that utilize "weird tricks" to break standard parsing tools [src/test/java/android/content/res/TestIssue8.java:29-30]().

*   **Resource Validation:** Uses `qihoo_jiagu_issue8.xml` as a test fixture [src/test/java/android/content/res/TestIssue8.java:30]().
*   **XML Integrity:** Parses the generated XML via `DocumentBuilderFactory` to ensure the output is valid XML and contains expected attributes like `android:versionCode` [src/test/java/android/content/res/TestIssue8.java:53-62]().
*   **Injection Test:** Verifies that a new `Attribute` can be injected into the `ApplicationTag` of a complex manifest without corrupting the file structure [src/test/java/android/content/res/TestIssue8.java:70-87]().

**Sources:** [src/test/java/android/content/res/TestIssue8.java:24-117](), [src/test/resources/qihoo_jiagu_issue8.xml:1]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [axmlprinter.iml](axmlprinter.iml)
- [build.gradle](build.gradle)
- [jitpack.yml](jitpack.yml)

</details>



This page provides a high-level overview of the AXMLPrinter build infrastructure, including the Gradle-based build system and the GitHub Actions continuous integration pipeline. The project utilizes a modern Java 17 toolchain to manage dependencies, generate code from Protobuf definitions, and package the utility for distribution.

## Build Infrastructure Overview

The AXMLPrinter project is managed via the Gradle build tool, which orchestrates the compilation of Java source files, the generation of Protobuf classes, and the execution of the test suite. The build system is designed to produce a "fat-JAR" containing all necessary dependencies for standalone CLI usage.

### Build Components to Code Entity Map

The following diagram illustrates how high-level build requirements are mapped to specific Gradle configurations and tasks within the codebase.

**Build Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dependency Management"]
        B["Code Generation"]
        C["Artifact Packaging"]
        D["Test Coverage"]
    end

    subgraph "Code Entity Space"
        A1["build.gradle:15-22"]
        B1["com.google.protobuf plugin"]
        C1["tasks.jar"]
        D1["jacocoTestReport"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    A1 -->|"Defines"| P["protobuf-java"]
    A1 -->|"Defines"| J["JUnit 5 / Mockito"]
    B1 -->|"Generates from"| S["Resources.proto"]
    C1 -->|"Sets"| M["Main-Class: diff.rednaga.AXMLPrinter"]
```
Sources: [build.gradle:1-72](), [axmlprinter.iml:1-21]()

## Gradle Build Configuration

The `build.gradle` file is the central configuration point for the project. It leverages several key plugins to handle the specialized requirements of the AXMLPrinter, such as binary XML parsing and Protobuf support.

*   **Dependency Management**: The project relies on `protobuf-java` for App Bundle manifest parsing and `JUnit 5`/`Mockito` for the testing framework [build.gradle:15-22]().
*   **Protobuf Pipeline**: The `com.google.protobuf` plugin automates the compilation of `.proto` schema files into Java classes [build.gradle:6](), [build.gradle:24-28]().
*   **Artifact Assembly**: The `jar` task is customized to create an executable fat-JAR by merging runtime dependencies and setting `diff.rednaga.AXMLPrinter` as the entry point [build.gradle:44-53]().
*   **Resource Injection**: During the build, the project version is dynamically injected into application resources [build.gradle:55-58]().

For a detailed breakdown of the build file, dependency versions, and the Gradle wrapper, see **[Gradle Build Configuration](#5.1)**.

Sources: [build.gradle:1-83]()

## CI/CD Pipeline

The project uses GitHub Actions to ensure code quality and automate the build process. The workflow is triggered on every push or pull request targeting the `master` branch [.github/workflows/gradle.yml:10-14]().

### CI Pipeline Workflow

The following diagram maps the CI pipeline stages to the specific Gradle commands executed in the GitHub runner environment.

**CI/CD Execution Flow**
```mermaid
graph LR
    subgraph "CI Pipeline Stages"
        direction TB
        S1["Environment Setup"]
        S2["Verification"]
        S3["Distribution"]
    end

    subgraph "Code Commands (gradle.yml)"
        direction TB
        C1["./gradlew build"]
        C2["./gradlew test"]
        C3["./gradlew jacocoTestReport"]
        C4["./gradlew jar"]
    end

    S1 --> C1
    S2 --> C2
    S2 --> C3
    S3 --> C4
    C4 --> U["upload-artifact@v4"]
```
Sources: [.github/workflows/gradle.yml:23-50]()

### Distribution Mechanisms
*   **GitHub Artifacts**: Successful builds upload the compiled `axmlprinter-jar` as a workflow artifact [.github/workflows/gradle.yml:46-50]().
*   **JitPack Support**: The presence of `jitpack.yml` ensures compatibility with the JitPack package repository using Java 17 [jitpack.yml:1-3]().
*   **Maven Publishing**: The build includes a `publishing` block to facilitate deployment to Maven-style repositories [build.gradle:61-69]().

For details on the CI workflow steps, permissions, and caching strategies, see **[GitHub Actions CI Workflow](#5.2)**.

Sources: [.github/workflows/gradle.yml:1-50](), [jitpack.yml:1-3](), [build.gradle:61-69]()

---

# Page: Gradle Build Configuration

# Gradle Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [axmlprinter.iml](axmlprinter.iml)
- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)

</details>



This page provides a detailed technical breakdown of the AXMLPrinter build system. The project utilizes Gradle to manage its multi-path parsing dependencies, the Protobuf code-generation pipeline, and the assembly of the standalone executable JAR.

## Build Lifecycle and Plugins

The build is orchestrated through several key plugins that handle code generation, testing, and artifact distribution.

### Core Plugins
*   `java`: Standard Java compilation and testing support [build.gradle:2-2]().
*   `com.google.protobuf`: Manages the compilation of `.proto` schema files into Java source code [build.gradle:6-6]().
*   `jacoco`: Generates code coverage reports for the test suite [build.gradle:3-3]().
*   `maven-publish`: Configures the project for publication to Maven repositories [build.gradle:4-4]().

### Dependency Management
The project distinguishes between runtime requirements for AXML/Protobuf parsing and the testing framework.

| Scope | Dependency | Purpose |
| :--- | :--- | :--- |
| `implementation` | `protobuf-java:4.34.1` | Runtime support for parsing AAB-style Protobuf manifests [build.gradle:16-16](). |
| `testImplementation` | `junit-jupiter-api:6.1.0-M1` | JUnit 5 API for functional and unit tests [build.gradle:18-18](). |
| `testImplementation` | `mockito-core:5.23.0` | Mocking framework for chunk-level unit tests [build.gradle:21-21](). |

**Sources:** [build.gradle:1-22]()

---

## Protobuf Pipeline

AXMLPrinter supports the modern Android App Bundle (AAB) format by compiling the `Resources.proto` schema. The `com.google.protobuf` plugin automates the integration of `protoc` into the Gradle lifecycle.

### Configuration and Data Flow
The plugin ensures that generated Java classes are available to the `JavaCompile` tasks before the main source code is built.

Title: Protobuf Code Generation Pipeline
```mermaid
graph LR
    subgraph "Source Space"
        PROTO_FILE["Resources.proto"]
    end

    subgraph "Gradle Task Space"
        PROTOC["protoc (v4.34.1)"]
        GEN_JAVA["generateProto"]
        COMPILE["compileJava"]
    end

    subgraph "Entity Space"
        GEN_CLASS["XmlNode.class"]
        GEN_CLASS2["XmlElement.class"]
    end

    PROTO_FILE --> GEN_JAVA
    GEN_JAVA --> PROTOC
    PROTOC --> GEN_CLASS
    PROTOC --> GEN_CLASS2
    GEN_CLASS --> COMPILE
    GEN_CLASS2 --> COMPILE
```

**Sources:** [build.gradle:6-6](), [build.gradle:24-28]()

---

## Artifact Assembly (Fat-JAR)

The `jar` task is customized to produce a "fat-JAR" containing all dependencies, specifically `protobuf-java`. This allows the tool to be run as a standalone utility via `java -jar`.

### Task Implementation Details
*   **Main Class**: Set to `diff.rednaga.AXMLPrinter` in the manifest [build.gradle:46-46]().
*   **Dependency Inclusion**: The task iterates through the `runtimeClasspath` and extracts the contents of dependency JARs into the final artifact [build.gradle:49-51]().
*   **Resource Injection**: The `processResources` task uses a filter to inject the project `version` defined in `build.gradle` into resource files [build.gradle:55-58]().

Title: JAR Assembly and Version Injection
```mermaid
graph TD
    subgraph "Input Space"
        SRC["Compiled Classes"]
        DEPS["runtimeClasspath (Protobuf)"]
        VER["Project Version (2.0.1)"]
    end

    subgraph "Task: jar"
        MANIFEST["Set Main-Class: diff.rednaga.AXMLPrinter"]
        MERGE["zipTree(dependencies)"]
        EXPAND["processResources: expand('version')"]
    end

    subgraph "Output Space"
        FAT_JAR["axmlprinter-2.0.1.jar"]
    end

    SRC --> MERGE
    DEPS --> MERGE
    VER --> EXPAND
    MERGE --> FAT_JAR
    EXPAND --> FAT_JAR
    MANIFEST --> FAT_JAR
```

**Sources:** [build.gradle:9-9](), [build.gradle:44-59]()

---

## Test and Coverage Configuration

The build utilizes JUnit 5 (`JUnitPlatform`) and requires specific JVM arguments to facilitate deep reflection for Mockito.

### JUnit 5 and Reflection
Because some tests require mocking internal Java behaviors, the `test` task is configured with `--add-opens` flags to bypass modular encapsulation in modern JDKs:
*   `java.base/java.lang`
*   `java.base/java.io`
*   `java.base/java.util`

[build.gradle:71-77]()

### JaCoCo Integration
The `jacocoTestReport` task is configured to generate both HTML (for developer review) and XML (for CI integration) reports [build.gradle:36-42]().

**Sources:** [build.gradle:36-42](), [build.gradle:71-82]()

---

## Maven Publication

The project defines a `maven` publication to allow AXMLPrinter to be used as a library.

*   **Group ID**: Defaults to `github.diff.strazzere.rednaga` unless overridden by a project property [build.gradle:65-65]().
*   **Artifact ID**: Set to `axmlprinter` [build.gradle:66-66]().
*   **Components**: Publishes the standard Java component produced by the build [build.gradle:64-64]().

**Sources:** [build.gradle:61-69]()

---

## Gradle Wrapper

To ensure build reproducibility across different environments, the project includes the Gradle Wrapper. This pins the Gradle version to **9.4.1** [gradle/wrapper/gradle-wrapper.properties:3-3]().

### Wrapper Components
*   `gradlew` / `gradlew.bat`: Platform-specific shell scripts for invoking the build [gradlew:1-1](), [gradlew.bat:1-1]().
*   `gradle/wrapper/gradle-wrapper.jar`: The executable code that downloads the specified Gradle distribution if it is missing [gradle/wrapper/gradle-wrapper.jar:1-1]().
*   `gradle/wrapper/gradle-wrapper.properties`: Contains the `distributionUrl` and storage paths for the wrapper [gradle/wrapper/gradle-wrapper.properties:1-8]().

**Sources:** [gradle/wrapper/gradle-wrapper.properties:1-8](), [gradlew:1-90](), [gradlew.bat:1-95]()

---

# Page: GitHub Actions CI Workflow

# GitHub Actions CI Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [jitpack.yml](jitpack.yml)

</details>



The AXMLPrinter project utilizes GitHub Actions to automate the build, test, and packaging lifecycle. This ensures that every contribution to the codebase maintains the integrity of the parsing engines and satisfies the requirements of the project's Java 17 environment.

## Workflow Configuration and Triggers

The Continuous Integration (CI) pipeline is defined in `.github/workflows/gradle.yml`. It is designed to validate changes before they are merged into the stable branch and to provide immediate feedback on pull requests.

### Trigger Conditions
The workflow is configured to execute under the following conditions:
*   **Push**: Any commit pushed directly to the `master` branch `[.github/workflows/gradle.yml:11-12]()`.
*   **Pull Request**: Any pull request targeting the `master` branch `[.github/workflows/gradle.yml:13-14]()`.

### Security and Environment
The workflow runs on the `ubuntu-latest` virtual environment `[.github/workflows/gradle.yml:19]()`. It follows a principle of least privilege, explicitly setting the GitHub Token permissions to `contents: read` to prevent unauthorized modifications to the repository during the build process `[.github/workflows/gradle.yml:20-21]()`.

**Sources:**
* `[.github/workflows/gradle.yml:10-21]()`

## CI Pipeline Architecture

The pipeline consists of a single job named `build` that executes a sequence of steps. These steps transition from environment preparation to artifact generation.

### Workflow Execution Flow
The following diagram illustrates the transition from the GitHub trigger to the final artifact upload.

**CI Data Flow and Task Sequence**
```mermaid
graph TD
    subgraph "GitHub Environment"
        "trigger[Push/PR to master]" --> "runner[ubuntu-latest]"
    end

    subgraph "Setup Phase"
        "runner" --> "checkout[actions/checkout@v4]"
        "checkout" --> "jdk[setup-java: JDK 17 Temurin]"
        "jdk" --> "gradle_cache[setup-gradle Action]"
    end

    subgraph "Execution Phase (Gradle Wrapper)"
        "gradle_cache" --> "build_task[./gradlew build]"
        "build_task" --> "test_task[./gradlew test]"
        "test_task" --> "jacoco_task[./gradlew jacocoTestReport]"
        "jacoco_task" --> "jar_task[./gradlew jar]"
    end

    subgraph "Artifact Management"
        "jar_task" --> "upload[actions/upload-artifact@v4]"
        "upload" --> "artifact[axmlprinter-jar]"
    end
```
**Sources:**
* `[.github/workflows/gradle.yml:17-50]()`

## Detailed Step Implementation

### 1. Environment Setup
The pipeline initializes by checking out the source code and configuring the Java Runtime.
*   **JDK Setup**: Uses `actions/setup-java@v4` to install **JDK 17** (Temurin distribution) `[.github/workflows/gradle.yml:25-29]()`. This version matches the project's requirement for modern Java features and the `jitpack.yml` configuration `[jitpack.yml:1-2]()`.
*   **Gradle Setup**: Uses `gradle/actions/setup-gradle` to configure the environment and handle caching of dependencies and build outputs to improve execution speed `[.github/workflows/gradle.yml:31-32]()`.

### 2. Gradle Execution
The workflow invokes the Gradle Wrapper (`./gradlew`) for all build tasks to ensure consistency with the project's local development environment.
*   **Build**: Runs `./gradlew build` to compile the source code, including the generation of Protobuf classes from `.proto` definitions `[.github/workflows/gradle.yml:34-35]()`.
*   **Test**: Runs `./gradlew test` to execute the JUnit 5 functional and unit test suites `[.github/workflows/gradle.yml:37-38]()`.
*   **Coverage**: Runs `./gradlew jacocoTestReport` to generate code coverage metrics, facilitating the monitoring of test quality `[.github/workflows/gradle.yml:40-41]()`.
*   **Packaging**: Runs `./gradlew jar` to assemble the final executable JAR file `[.github/workflows/gradle.yml:43-44]()`.

### 3. Artifact Preservation
Upon successful completion of the build and test phases, the resulting JAR file is preserved as a GitHub Action artifact.
*   **Upload**: Uses `actions/upload-artifact@v4` `[.github/workflows/gradle.yml:46-47]()`.
*   **Artifact Name**: `axmlprinter-jar` `[.github/workflows/gradle.yml:49]()`.
*   **Source Path**: Collects all JAR files located in `build/libs/*.jar` `[.github/workflows/gradle.yml:50]()`.

**Sources:**
* `[.github/workflows/gradle.yml:24-50]()`
* `[jitpack.yml:1-2]()`

## Mapping Pipeline to Project Entities

The CI workflow acts as the orchestrator for the various components of the build system. The following diagram maps the GitHub Action steps to the specific Gradle tasks and project outputs they produce.

**Mapping Workflow Steps to Codebase Entities**
```mermaid
graph LR
    subgraph "GitHub Actions (gradle.yml)"
        "step_build[Build with Gradle Wrapper]"
        "step_test[Run tests]"
        "step_jar[Build JAR]"
    end

    subgraph "Gradle Tasks (build.gradle)"
        "task_build[:build]"
        "task_test[:test]"
        "task_jacoco[:jacocoTestReport]"
        "task_jar[:jar]"
    end

    subgraph "Project Outputs"
        "out_classes[Compiled Classes]"
        "out_reports[Coverage Reports]"
        "out_binary[axmlprinter.jar]"
    end

    "step_build" -- "invokes" --> "task_build"
    "step_test" -- "invokes" --> "task_test"
    "step_test" -- "followed by" --> "task_jacoco"
    "step_jar" -- "invokes" --> "task_jar"

    "task_build" -- "produces" --> "out_classes"
    "task_jacoco" -- "produces" --> "out_reports"
    "task_jar" -- "produces" --> "out_binary"
```

**Sources:**
* `[.github/workflows/gradle.yml:34-44]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/main/java/android/content/res/AXMLResource.java](src/main/java/android/content/res/AXMLResource.java)
- [src/main/java/android/content/res/IntReader.java](src/main/java/android/content/res/IntReader.java)
- [src/main/java/android/content/res/ProtobufXMLResource.java](src/main/java/android/content/res/ProtobufXMLResource.java)
- [src/main/java/android/content/res/chunk/AttributeType.java](src/main/java/android/content/res/chunk/AttributeType.java)
- [src/main/java/android/content/res/chunk/ChunkType.java](src/main/java/android/content/res/chunk/ChunkType.java)
- [src/main/java/android/content/res/chunk/ChunkUtil.java](src/main/java/android/content/res/chunk/ChunkUtil.java)
- [src/main/java/android/content/res/chunk/PoolItem.java](src/main/java/android/content/res/chunk/PoolItem.java)
- [src/main/java/android/content/res/chunk/sections/ChunkSection.java](src/main/java/android/content/res/chunk/sections/ChunkSection.java)
- [src/main/java/android/content/res/chunk/sections/StringSection.java](src/main/java/android/content/res/chunk/sections/StringSection.java)
- [src/main/java/android/content/res/chunk/types/StartTag.java](src/main/java/android/content/res/chunk/types/StartTag.java)
- [src/main/proto/Resources.proto](src/main/proto/Resources.proto)
- [src/test/java/android/content/res/TestChunkUtil.java](src/test/java/android/content/res/TestChunkUtil.java)
- [src/test/java/android/content/res/TestIssue8.java](src/test/java/android/content/res/TestIssue8.java)
- [src/test/java/android/content/res/TestProtobufXMLResource.java](src/test/java/android/content/res/TestProtobufXMLResource.java)
- [src/test/java/android/content/res/chunk/types/GenericChunkTest.java](src/test/java/android/content/res/chunk/types/GenericChunkTest.java)
- [src/test/resources/qihoo_jiagu_issue8.xml](src/test/resources/qihoo_jiagu_issue8.xml)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used in the `axmlprinter` project. It serves as a reference for onboarding engineers to understand the mapping between Android binary formats and the internal class structures.

## Core Concepts

### AXML (Android Binary XML)
The proprietary binary format used by Android to store XML files (like `AndroidManifest.xml`) within an APK. It is optimized for reading on mobile devices by replacing strings with numeric indices and using a chunk-based structure.
*   **Implementation**: Handled primarily by the `AXMLResource` class [src/main/java/android/content/res/AXMLResource.java:44-44]().
*   **Data Flow**: Raw bytes are consumed by `IntReader` [src/main/java/android/content/res/IntReader.java:30-30](), converted into `Chunk` objects by `ChunkUtil` [src/main/java/android/content/res/chunk/ChunkUtil.java:45-45](), and stored in a `LinkedHashSet` within `AXMLResource` [src/main/java/android/content/res/AXMLResource.java:50-50]().

### Protobuf XML
A modern alternative to AXML used in Android App Bundles (AAB). It uses Google's Protocol Buffers to serialize the XML structure.
*   **Implementation**: Handled by `ProtobufXMLResource` [src/main/java/android/content/res/ProtobufXMLResource.java:38-38]().
*   **Schema**: Defined in `Resources.proto` using message types like `XmlNode`, `XmlElement`, and `XmlAttribute` [src/main/java/android/content/res/ProtobufXMLResource.java:18-20]().

### Chunk
The fundamental building block of an AXML file. Every AXML file is a sequence of chunks, each starting with a type and a size.
*   **Base Class**: `GenericChunk` [src/main/java/android/content/res/chunk/types/GenericChunk.java:35-35]() (implements `Chunk` interface).
*   **Factory**: `ChunkUtil.createChunk(IntReader)` [src/main/java/android/content/res/chunk/ChunkUtil.java:45-45]().

### String Pool (StringSection)
A central table in AXML files containing all unique strings used in the document. Tags and attributes refer to these strings by their 0-based index.
*   **Implementation**: `StringSection` [src/main/java/android/content/res/chunk/sections/StringSection.java:30-30]().
*   **Storage**: Uses `PoolItem` to track string values and their byte offsets [src/main/java/android/content/res/chunk/sections/StringSection.java:45-46]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AAB** | Android App Bundle; uses Protobuf format for resources. | [README.md:13-13]() |
| **Attribute Type** | Enumeration of possible data types for XML attributes (e.g., INT, STRING, RESOURCE, BOOLEAN). | [src/main/java/android/content/res/chunk/AttributeType.java:23-23]() |
| **Big Endian / Little Endian** | Byte order. AXML typically uses Little Endian. | [src/main/java/android/content/res/IntReader.java:42-44]() |
| **Chunk Type** | A 4-byte magic number identifying the purpose of a chunk (e.g., `0x00080003` for AXML Header). | [src/main/java/android/content/res/chunk/ChunkType.java:18-18]() |
| **Mangled Tag** | A technique used by obfuscators where tag names are stripped (empty string in pool). The printer attempts to recover these by looking at attribute names. | [src/main/java/android/content/res/chunk/types/StartTag.java:110-125]() |
| **Resource ID** | A unique integer identifying an Android resource (e.g., `0x01010003` for `android:name`). | [src/main/java/android/content/res/chunk/sections/ResourceSection.java:20-20]() |

---

## Implementation Diagrams

### AXML Parsing Pipeline
This diagram shows how the system moves from raw bytes to a structured `AXMLResource` object.

**Binary Data to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language / File Space"
        A["Binary AndroidManifest.xml"]
    end

    subgraph "Code Entity Space"
        B["IntReader"]
        C["ChunkUtil.createChunk()"]
        D["AXMLResource.read()"]
        E["StringSection"]
        F["ResourceSection"]
        G["StartTag / EndTag"]
    end

    A -->|"InputStream"| B
    B -->|"readInt()"| C
    C -->|"new StringSection()"| E
    C -->|"new ResourceSection()"| F
    C -->|"new StartTag()"| G
    E -.->|"stored in"| D
    F -.->|"stored in"| D
    G -.->|"added to chunks List"| D
```
**Sources**: [src/main/java/android/content/res/AXMLResource.java:88-126](), [src/main/java/android/content/res/chunk/ChunkUtil.java:45-83](), [src/main/java/android/content/res/IntReader.java:80-82]()

### Chunk Class Hierarchy
This diagram illustrates the relationship between the base `Chunk` interface and the specialized implementations.

**System Structure**
```mermaid
classDiagram
    class Chunk {
        <<interface>>
        +getChunkType()
        +getSize()
        +readHeader(IntReader)
        +toXML(...)
        +toBytes()
    }
    class GenericChunk {
        <<abstract>>
        #chunkType
        #size
    }
    class GenericChunkSection {
        <<abstract>>
        +readSection(IntReader)
    }
    class StartTag {
        -attributes: List~Attribute~
        +fixMangle()
    }
    class StringSection {
        -stringChunkPool: List~PoolItem~
        +getString(index)
    }

    Chunk <|.. GenericChunk
    GenericChunk <|-- GenericChunkSection
    GenericChunk <|-- StartTag
    GenericChunk <|-- EndTag
    GenericChunk <|-- NameSpace
    GenericChunkSection <|-- StringSection
    GenericChunkSection <|-- ResourceSection
```
**Sources**: [src/main/java/android/content/res/chunk/types/GenericChunk.java:35-35](), [src/main/java/android/content/res/chunk/sections/GenericChunkSection.java:24-24](), [src/main/java/android/content/res/chunk/sections/StringSection.java:30-30](), [src/main/java/android/content/res/chunk/types/StartTag.java:35-35]()

---

## Key Functions Reference

### `ChunkUtil.createChunk(IntReader reader)`
The primary factory method that reads the `ChunkType` from the stream and instantiates the correct subclass (e.g., `StartTag`, `StringSection`).
*   **Source**: [src/main/java/android/content/res/chunk/ChunkUtil.java:45-83]()

### `AXMLResource.read(InputStream stream)`
The main entry point for parsing. It iterates through the input stream until it has consumed all chunks, populating the `header`, `stringSection`, and `resourceSection` fields.
*   **Source**: [src/main/java/android/content/res/AXMLResource.java:88-136]()

### `StartTag.fixMangle(StringSection stringSection)`
A recovery function for obfuscated AXML. If a tag name is empty, it scans attributes for known identifiers (like `protectionLevel`) to guess if the tag should be `uses-permission`.
*   **Source**: [src/main/java/android/content/res/chunk/types/StartTag.java:110-125]()

### `StringSection.readPool(ArrayList<PoolItem> pool, ...)`
Handles the complexities of reading the string table, including support for out-of-order string offsets and both UTF-8/UTF-16 encodings.
*   **Source**: [src/main/java/android/content/res/chunk/sections/StringSection.java:86-140]()

---
**Sources**:
*   [README.md:1-112]()
*   [src/main/java/android/content/res/AXMLResource.java:16-193]()
*   [src/main/java/android/content/res/IntReader.java:30-143]()
*   [src/main/java/android/content/res/chunk/ChunkUtil.java:30-84]()
*   [src/main/java/android/content/res/chunk/sections/StringSection.java:30-171]()
*   [src/main/java/android/content/res/chunk/types/StartTag.java:35-193]()
*   [src/main/java/android/content/res/ProtobufXMLResource.java:38-180]()