<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [decompilation-test/src/org/benf/cfr/test/DecompilationTest.java](decompilation-test/src/org/benf/cfr/test/DecompilationTest.java)
- [decompilation-test/src/org/benf/cfr/test/DecompilationTestImplementation.java](decompilation-test/src/org/benf/cfr/test/DecompilationTestImplementation.java)
- [decompilation-test/test-data-expected-output/classes/TryTest1.10.expected.java](decompilation-test/test-data-expected-output/classes/TryTest1.10.expected.java)
- [decompilation-test/test-data-expected-output/classes/TypeArgTestCharIndex.8.expected.java](decompilation-test/test-data-expected-output/classes/TypeArgTestCharIndex.8.expected.java)
- [decompilation-test/test-specs/classes.xml](decompilation-test/test-specs/classes.xml)
- [pom.xml](pom.xml)
- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeTypeAnnotations.java](src/org/benf/cfr/reader/entities/attributes/AttributeTypeAnnotations.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/graph/AbstractGraphVisitorFI.java](src/org/benf/cfr/reader/util/graph/AbstractGraphVisitorFI.java)
- [src/org/benf/cfr/reader/util/graph/GraphVisitor.java](src/org/benf/cfr/reader/util/graph/GraphVisitor.java)
- [src/org/benf/cfr/reader/util/graph/GraphVisitorDFS.java](src/org/benf/cfr/reader/util/graph/GraphVisitorDFS.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)
- [src/org/benf/cfr/reader/util/output/SinkSummaryDumper.java](src/org/benf/cfr/reader/util/output/SinkSummaryDumper.java)

</details>



## Purpose and Scope

CFR (Class File Reader) is a Java decompiler that converts compiled Java bytecode (`.class` files) back into readable Java source code. This document provides a high-level overview of CFR's architecture, major components, and data flow. It serves as an entry point for understanding the codebase.

CFR is written in Java 6 to ensure maximum compatibility across environments while supporting modern Java features up to Java 14 and beyond [README.md:1-5]().

## What CFR Does

CFR analyzes Java class files and reconstructs human-readable Java source code. It handles:

- **Modern Java features**: Enums, generics, lambdas, records, switch expressions, and `instanceof` pattern matching [README.md:5-5]().
- **Complex control flow**: Loops, switch statements, and try-catch-finally blocks.
- **Type inference**: Reconstructs generic type information and handles type annotations [src/org/benf/cfr/reader/entities/attributes/AttributeTypeAnnotations.java:1-10]().
- **JAR files**: Processes individual classes or entire JAR archives, including Multi-Release JARs [src/org/benf/cfr/reader/util/MiscConstants.java:28-33]().
- **Obfuscated code**: Includes mapping support via `ObfuscationMapping` to handle renamed identifiers [src/org/benf/cfr/reader/state/DCCommonState.java:41-41]().

## Entry Points and Usage Modes

CFR provides two primary interfaces for interaction:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["Main.main()<br/>Command Line Entry"]
        API["PluginRunner<br/>Programmatic API"]
    end
    
    subgraph "Configuration"
        GetOptParser["GetOptParser<br/>Argument Parsing"]
        OptionsImpl["OptionsImpl<br/>Configuration Storage"]
    end
    
    subgraph "Core Processing"
        Driver["Driver<br/>doClass() / doJar()"]
        DCCommonState["DCCommonState<br/>Global State Management"]
    end
    
    subgraph "Input Sources"
        ClassFileSourceImpl["ClassFileSourceImpl<br/>Bytecode Loading"]
        Files["File System<br/>.class files"]
        Jars["JAR Archives<br/>.jar files"]
    end
    
    CLI --> GetOptParser
    GetOptParser --> OptionsImpl
    CLI --> Driver
    API --> OptionsImpl
    API --> Driver
    
    Driver --> DCCommonState
    DCCommonState --> ClassFileSourceImpl
    ClassFileSourceImpl --> Files
    ClassFileSourceImpl --> Jars
    
    OptionsImpl --> DCCommonState
```
**Sources**: [src/org/benf/cfr/reader/Main.java:26-56](), [src/org/benf/cfr/reader/Driver.java:39-112](), [src/org/benf/cfr/reader/PluginRunner.java:25-130]()

| Interface | Entry Point | Use Case |
|-----------|-------------|----------|
| **Command Line** | `Main.main()` | Standalone tool for decompiling files/JARs. Parses arguments using `GetOptParser` [src/org/benf/cfr/reader/Main.java:26-37](). |
| **Programmatic API** | `PluginRunner` | Integration into IDEs or other Java applications. Supports custom `ClassFileSource` and `DumperFactory` [src/org/benf/cfr/reader/PluginRunner.java:36-38](). |

## High-Level Architecture

The system is organized into a pipeline that moves from raw bytes to structured Java statements.

```mermaid
graph TB
    subgraph "Input Layer"
        ClassFileSource["ClassFileSourceImpl<br/>Loads .class bytes"]
        DCState["DCCommonState<br/>Global context"]
        ClassFile["ClassFile<br/>Parsed structure"]
    end
    
    subgraph "Analysis Core"
        Driver["Driver<br/>Orchestrator"]
        
        Op01["Op01 Stage<br/>Raw instructions"]
        Op02["Op02 Stage<br/>Stack & Exceptions"]
        Op03["Op03 Stage<br/>SSA & Control Flow"]
        Op04["Op04 Stage<br/>Structured Blocks"]
    end
    
    subgraph "Supporting Systems"
        TypeSystem["JavaTypeInstance<br/>Type resolution"]
        Options["OptionsImpl<br/>User configuration"]
        Mapping["ObfuscationMapping<br/>Deobfuscation"]
    end
    
    subgraph "Output Layer"
        Dumper["Dumper<br/>Source generation"]
        DumperFactory["DumperFactory<br/>Sink management"]
    end
    
    ClassFileSource --> ClassFile
    ClassFile --> Driver
    
    Driver --> Op01
    Op01 --> Op02
    Op02 --> Op03
    Op03 --> Op04
    
    Op02 -.uses.-> TypeSystem
    Driver -.uses.-> Options
    Driver -.uses.-> Mapping
    
    Op04 --> Dumper
    Dumper --> DumperFactory
```
**Sources**: [src/org/benf/cfr/reader/Driver.java:52-112](), [src/org/benf/cfr/reader/state/DCCommonState.java:33-59](), [src/org/benf/cfr/reader/PluginRunner.java:66-109]()

## Core Transformation Pipeline

The heart of CFR is a four-stage transformation pipeline that progressively refines bytecode into structured Java source code.

### Transformation Stages

| Stage | Class | Key Responsibilities |
|-------|-------|---------------------|
| **Op01** | `Op01WithProcessedDataAndByteJumps` | Parse bytecode into `JVMInstr` objects and establish jump targets. |
| **Op02** | `Op02WithProcessedDataAndRefs` | JVM stack simulation, exception block insertion, and variable liveness analysis. |
| **Op03** | `Op03SimpleStatement` | Conversion to SSA (Static Single Assignment) form and identification of loops/conditionals. |
| **Op04** | `Op04StructuredStatement` | Building the final nested block hierarchy (`StructuredStatement`) for code generation. |

**Sources**: [src/org/benf/cfr/reader/Driver.java:83-96](), [src/org/benf/cfr/reader/state/TypeUsageCollectingDumper.java:1-20]()

## State Management and Configuration

CFR maintains global state through `DCCommonState`, which coordinates resources during the lifecycle of a decompilation task.

- **ClassFileSource**: An abstraction for retrieving class bytes, supporting local files, JARs, and even Java 9+ `jrt` modules [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:45-51]().
- **Options**: Configuration is managed via the `Options` interface. `MutableOptions` allows for runtime overrides of specific settings [src/org/benf/cfr/reader/util/getopt/MutableOptions.java:8-15]().
- **ObfuscationMapping**: Handles mapping between obfuscated names and original names, often used when integrating with external mapping files [src/org/benf/cfr/reader/state/DCCommonState.java:89-89]().

```mermaid
classDiagram
    class DCCommonState {
        -ClassCache classCache
        -ClassFileSource2 classFileSource
        -Options options
        -ObfuscationMapping obfuscationMapping
        +loadClassFileAtPath(path) ClassFile
        +explicitlyLoadJar(path, type) TreeMap
    }
    class ClassFileSourceImpl {
        +getClassFileContent(path) Pair
        +addJarContent(path, type) JarContent
    }
    class OptionsImpl {
        +getOption(param) T
    }
    DCCommonState --> ClassFileSourceImpl
    DCCommonState --> OptionsImpl
```
**Sources**: [src/org/benf/cfr/reader/state/DCCommonState.java:33-59](), [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:33-55](), [src/org/benf/cfr/reader/util/getopt/Options.java:3-10]()

## Output Generation

The output system uses `Dumper` objects to emit the final Java source. `DumperFactory` provides the necessary infrastructure to create top-level dumpers for classes, summary dumpers for JAR analysis, and exception dumpers for error reporting [src/org/benf/cfr/reader/util/output/DumperFactory.java:1-21]().

Key output components include:
- **TypeUsageInformation**: Tracks which types are used in a class to generate appropriate `import` statements [src/org/benf/cfr/reader/Driver.java:86-86]().
- **IllegalIdentifierDump**: Handles the sanitization of identifiers that are legal in bytecode but illegal in Java source (e.g., keywords or special characters) [src/org/benf/cfr/reader/Driver.java:57-57]().
- **SummaryDumper**: Provides a high-level report of the decompilation process, especially useful for bulk JAR processing [src/org/benf/cfr/reader/util/output/SummaryDumper.java:1-10]().

**Sources**: [src/org/benf/cfr/reader/Driver.java:52-112](), [src/org/benf/cfr/reader/PluginRunner.java:66-109]()

---

